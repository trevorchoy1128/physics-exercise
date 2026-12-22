# A1 新題（批次 A1-b3）：固定點與定標、測溫性質線圖
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb

TOPICS = {
    'fix': {'zh': '固定點與定標', 'en': 'Fixed points and calibration'},
    'graph': {'zh': '測溫性質線圖', 'en': 'Graphs of thermometric property'},
}
T = 'fix'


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
    s = '%.*f' % (max(d, 0), v)
    return s.replace('-', '−') if s.startswith('-') else s


def dp(x, n=1):
    """固定小數位，負號用 −。"""
    s = '%.*f' % (n, x + (1e-9 if x >= 0 else -1e-9))
    if s.startswith('-'):
        s = '−' + s[1:]
        if float(s[1:]) == 0:
            s = s[1:]
    return s


def lin(a0, a100, x):
    return (x - a0) / (a100 - a0) * 100


def inv(a0, a100, th):
    return a0 + (a100 - a0) * th / 100


PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
FXL = r'$\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C'
FXR = r'$\theta=\dfrac{R-R_0}{R_{100}-R_0}\times100$ °C'


def pick(v, L):
    return v[L] if isinstance(v, dict) else v


# ---------------- 圖：溫度計加刻度記號 ----------------
def thermo(L, level, marks=(), dims=(), length=4.2, top_lab=None):
    """直立溫度計。marks=[(f, 標籤)] 在左邊畫記號；dims=[(f1, f2, 標籤)] 在右邊畫尺寸箭咀。
    f 是刻度部分的比例（與 level 相同），f=None 代表泡頂。"""
    jy = 0.15 * math.sin(math.acos(0.075 / 0.15))
    Y = lambda f: 0.16 if f is None else jy + 0.2 + f * (length - jy - 0.45)
    b = PIC + thermometer(0, 0, length=length, level=level)
    for f, lab in marks:
        b += r'\draw[line width=0.5pt] (-0.075,%.3f) -- (-0.32,%.3f); \node[left,inner sep=2pt] at (-0.32,%.3f) {%s};' % (Y(f), Y(f), Y(f), pick(lab, L))
    for i, (f1, f2, lab) in enumerate(dims):
        x = 0.62 + 1.3 * i
        b += r'\draw[gray] (0.2,%.3f) -- (%.3f,%.3f) (0.2,%.3f) -- (%.3f,%.3f);' % (Y(f1), x + 0.12, Y(f1), Y(f2), x + 0.12, Y(f2))
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,right,inner sep=2pt,fill=white] {%s};' % (x, Y(f1), x, Y(f2), pick(lab, L))
    if top_lab:
        b += r'\node[above,inner sep=2pt] at (0,%.3f) {%s};' % (length, pick(top_lab, L))
    return b + END


# ---------------- 圖：線圖（方格為正方形） ----------------
def graph(L, xr, yr, xlab, ylab, lines=(), curves=(), pts=(), guides=(), u=0.3, notes=(), dashed=()):
    """xr=(x0,x1,每小格,標數間距)，yr 同。每小格 u cm × u cm（正方形）。
    lines=[(xa,ya,xb,yb)]、curves=[[(x,y),...]]、pts=[(x,y,標籤,方位)]、guides=[(x,y)] 由點畫虛線到兩軸、
    notes=[(x,y,文字,方位)]（數據座標）、dashed=[(xa,ya,xb,yb)] 虛直線。"""
    x0, x1, xs, xl = xr
    y0, y1, ys, yl = yr
    X = lambda x: (x - x0) / xs * u
    Yc = lambda y: (y - y0) / ys * u
    W, H = X(x1), Yc(y1)
    b = PIC
    nx, ny = int(round((x1 - x0) / xs)), int(round((y1 - y0) / ys))
    kx, ky = int(round(xl / xs)), int(round(yl / ys))
    for i in range(nx + 1):
        b += r'\draw[%s] (%.3f,0) -- (%.3f,%.3f);' % ('gray!70,line width=0.4pt' if i % kx == 0 else 'gray!35,line width=0.2pt', i * u, i * u, H)
    for j in range(ny + 1):
        b += r'\draw[%s] (0,%.3f) -- (%.3f,%.3f);' % ('gray!70,line width=0.4pt' if j % ky == 0 else 'gray!35,line width=0.2pt', j * u, W, j * u)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.3f,0);' % (W + 0.45)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.3f);' % (H + 0.45)
    fmt = lambda v: ('%g' % round(v, 6)).replace('-', '−')
    both0 = (x0 == 0 and y0 == 0)
    for i in range(kx if both0 else 0, nx + 1, kx):
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%s};' % (i * u, fmt(x0 + i * xs))
    for j in range(ky if both0 else 0, ny + 1, ky):
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (j * u + (0.1 if j == 0 else 0), fmt(y0 + j * ys))
    if both0:
        b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    b += r'\node[right,inner sep=3pt] at (%.3f,0) {%s};' % (W + 0.45, pick(xlab, L))
    b += r'\node[above,inner sep=2pt] at (0,%.3f) {%s};' % (H + 0.45, pick(ylab, L))
    for (xa, ya, xb, yb) in lines:
        b += r'\draw[line width=1.1pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(xa), Yc(ya), X(xb), Yc(yb))
    for (xa, ya, xb, yb) in dashed:
        b += r'\draw[line width=0.8pt,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(xa), Yc(ya), X(xb), Yc(yb))
    for c in curves:
        b += r'\draw[line width=1.1pt] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (X(x), Yc(y)) for x, y in c)
    for (x, y) in guides:
        b += r'\draw[dashed,line width=0.6pt] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (X(x), X(x), Yc(y), Yc(y))
    for p in pts:
        x, y = p[0], p[1]
        b += r'\fill (%.3f,%.3f) circle (1.7pt);' % (X(x), Yc(y))
        if len(p) > 2 and p[2]:
            b += r'\node[%s,inner sep=2.5pt,fill=white,fill opacity=0.85,text opacity=1] at (%.3f,%.3f) {%s};' % (p[3] if len(p) > 3 else 'above left', X(x), Yc(y), pick(p[2], L))
    for (x, y, t, pos) in notes:
        b += r'\node[%s,inner sep=2pt,fill=white,fill opacity=0.85,text opacity=1] at (%.3f,%.3f) {%s};' % (pos, X(x), Yc(y), pick(t, L))
    return b + END


def table(L, rows, cw=1.5, hw=2.2):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    rh = 0.62
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, pick(h, L))
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, pick(v, L))
    return b + END


def beaker(L, content='water', coil=True, therm=True):
    """燒杯：電阻線圈（接電阻表）＋溫度計。content='water'/'ice'/'steam'。"""
    lab = {'zh': {'water': '水', 'ice': '熔化中的純冰', 'coil': '金屬線圈', 'th': '溫度計', 'om': '電阻表'},
           'en': {'water': 'water', 'ice': 'pure melting ice', 'coil': 'metal coil', 'th': 'thermometer', 'om': 'ohmmeter'}}[L]
    b = PIC
    b += r'\fill[gray!15] (0,0) rectangle (3.4,2.1);'
    if content == 'ice':
        for (x, y) in [(1.35, 0.3), (2.7, 0.3), (3.0, 0.9), (1.3, 1.05), (0.3, 1.5), (1.1, 1.75), (1.95, 1.4), (2.75, 1.8), (2.2, 0.95), (0.3, 0.85)]:
            b += r'\draw[fill=white] (%.2f,%.2f) rectangle ++(0.32,0.24);' % (x - 0.16, y - 0.12)
    b += r'\draw[line width=0.9pt] (0,2.6) -- (0,0) -- (3.4,0) -- (3.4,2.6);'
    b += r'\node[below,inner sep=3pt] at (1.7,0) {%s};' % lab[content]
    if coil:
        zz = ' -- '.join('(%.3f,%.3f)' % (1.75 + i * 0.09, 0.45 + (0.18 if i % 2 else 0)) for i in range(9))
        b += r'\draw[line width=0.8pt] %s;' % zz
        b += r'\draw (1.75,0.45) -- (1.75,3.2) -- (4.4,3.2); \draw (2.47,0.45) -- (2.47,2.95) -- (4.4,2.95);'
        b += r'\draw[thick] (4.95,3.07) circle (0.35); \node at (4.95,3.07) {$\Omega$};'
        b += r'\draw (4.4,3.2) -- (4.63,3.2) (4.4,2.95) -- (4.63,2.95);'
        b += r'\node[below,inner sep=2pt] at (4.95,2.7) {%s};' % lab['om']
        b += r'\draw[gray] (2.2,0.55) -- (3.9,0.9); \node[right,inner sep=2pt] at (3.9,0.9) {%s};' % lab['coil']
    if therm:
        b += r'\begin{scope}[shift={(0.75,0.4)}]' + thermometer(0, 0, length=3.0, level=0.3) + r'\end{scope}'
        b += r'\node[above,inner sep=2pt] at (0.75,3.4) {%s};' % lab['th']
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


Q = []

# =====================================================================
# 課題 fix：固定點與定標 —— MC
# =====================================================================
T = 'fix'

# F1 易：基本比例
a0, a1, x = 3.5, 23.5, 11.5
th = lin(a0, a1, x)
Q.append(mc(1,
    r'一支未有刻度的液柱溫度計，液柱長度 $L$ 由玻璃泡頂量起。玻璃泡放在熔化中的純冰時 $L=3.5$ cm；放在標準大氣壓下沸水上方的蒸汽中時 $L=23.5$ cm。把溫度計放進一杯暖水中，$L=11.5$ cm。暖水的溫度是多少？',
    r'An unmarked liquid-in-glass thermometer has its liquid column length $L$ measured from the top of the bulb. $L=3.5$ cm when the bulb is in pure melting ice and $L=23.5$ cm when it is in the steam above water boiling at standard atmospheric pressure. When the thermometer is put in a cup of warm water, $L=11.5$ cm. What is the temperature of the warm water?',
    dp(th, 0) + ' °C', [dp(x / (a1 - a0) * 100, 0) + ' °C', sf(x / a1 * 100, 3) + ' °C', dp((a1 - x) / (a1 - a0) * 100, 0) + ' °C'], 'A',
    r'%s $=\dfrac{11.5-3.5}{23.5-3.5}\times100=%s$ °C。B：忘記減 $L_0$；C：以 $\dfrac{L}{L_{100}}$ 計算；D：由 100 °C 一端量起，把兩個固定點對調。' % (FXL, dp(th, 0)),
    r'%s $=\dfrac{11.5-3.5}{23.5-3.5}\times100=%s$ °C. B: $L_0$ not subtracted; C: $\dfrac{L}{L_{100}}$ used; D: measured from the 100 °C end (fixed points swapped).' % (FXL, dp(th, 0))))
assert abs(th - 40) < 1e-9

# F2 易：由溫度反求長度
a0, a1, th = 2.0, 17.0, 60
x = inv(a0, a1, th)
Q.append(mc(1,
    r'一支液柱溫度計在冰點時液柱長 2.0 cm，在汽點時液柱長 17.0 cm（均由玻璃泡頂量起）。假設液柱長度隨溫度線性改變，在 60 °C 時液柱長多少？',
    r'The liquid column of a thermometer is 2.0 cm long at the ice point and 17.0 cm long at the steam point (both measured from the top of the bulb). Assuming the length varies linearly with temperature, how long is the column at 60 °C?',
    dp(x, 1) + ' cm', [dp(0.6 * (a1 - a0), 1) + ' cm', dp(0.6 * a1, 1) + ' cm', dp(0.6 * a1 + a0, 1) + ' cm'], 'C',
    r'$L=L_0+\dfrac{\theta}{100}(L_{100}-L_0)=2.0+0.60\times15.0=%s$ cm。A：漏了加 $L_0$；B：以 $0.60\times L_{100}$ 計算；D：$0.60\times L_{100}$ 再加 $L_0$。' % dp(x, 1),
    r'$L=L_0+\dfrac{\theta}{100}(L_{100}-L_0)=2.0+0.60\times15.0=%s$ cm. A: $L_0$ not added; B: $0.60\times L_{100}$ used; D: $0.60\times L_{100}$ plus $L_0$.' % dp(x, 1)))

# F3 易：電阻溫度計
r0, r1, r = 50.0, 69.5, 57.8
th = lin(r0, r1, r)
Q.append(mc(1,
    r'一個金屬電阻溫度計在冰點時電阻為 50.0 $\Omega$，在汽點時電阻為 69.5 $\Omega$。放在一盆水中時電阻為 57.8 $\Omega$。假設電阻隨溫度線性改變，水溫是多少？',
    r'A metal resistance thermometer has a resistance of 50.0 $\Omega$ at the ice point and 69.5 $\Omega$ at the steam point. Its resistance is 57.8 $\Omega$ when placed in a basin of water. Assuming the resistance varies linearly with temperature, what is the water temperature?',
    sf(th, 3) + ' °C', [sf(r / r1 * 100, 3) + ' °C', sf((r1 - r) / (r1 - r0) * 100, 3) + ' °C', sf((r - r0) / r0 * 100, 3) + ' °C'], 'B',
    r'%s $=\dfrac{57.8-50.0}{69.5-50.0}\times100=%s$ °C。A：以 $\dfrac{R}{R_{100}}$ 計算；C：兩個固定點對調；D：把 $R-R_0$ 除以 $R_0$。' % (FXR, sf(th, 3)),
    r'%s $=\dfrac{57.8-50.0}{69.5-50.0}\times100=%s$ °C. A: $\dfrac{R}{R_{100}}$ used; C: fixed points swapped; D: $R-R_0$ divided by $R_0$.' % (FXR, sf(th, 3))))

# F4 易：每 1 °C 的長度
d = 15.0
Q.append(mc(1,
    r'一支溫度計的毛細管管徑均勻，0 °C 刻度與 100 °C 刻度相距 15.0 cm。溫度每上升 1 °C，液柱伸長多少？',
    r'A thermometer has a capillary tube of uniform bore. The 0 °C and 100 °C marks are 15.0 cm apart. By how much does the liquid column lengthen for each 1 °C rise in temperature?',
    '0.15 cm', ['1.5 cm', '0.015 cm', '6.7 cm'], 'D',
    r'兩個固定點之間分成 100 等份：$\dfrac{15.0}{100}=0.15$ cm。A、B：小數點位置錯；C：把 $\dfrac{100}{15.0}$ 當作答案。',
    r'The interval between the fixed points is divided into 100 equal parts: $\dfrac{15.0}{100}=0.15$ cm. A, B: decimal point misplaced; C: $\dfrac{100}{15.0}$ taken as the answer.'))

# F5 中：自訂溫標 W
w0, w1, th = -40, 160, 25
wv = w0 + (w1 - w0) * th / 100
Q.append(mc(2,
    r'一支溫度計刻上自訂的 W 溫標：它在冰點的讀數為 $-40$ W，在汽點的讀數為 160 W，兩點之間刻度均勻。當溫度為 25 °C 時，讀數是多少？',
    r'A thermometer is marked with a home-made W scale. It reads $-40$ W at the ice point and 160 W at the steam point, with uniform divisions in between. What is its reading when the temperature is 25 °C?',
    dp(wv, 0) + ' W', [dp(160 * 0.25, 0) + ' W', dp(200 * 0.25 + 40, 0) + ' W', dp(25 - 40, 0) + ' W'], 'A',
    r'由冰點至汽點共 $160-(-40)=200$ W，所以讀數 $=-40+\dfrac{25}{100}\times200=%s$ W。B：以 160 W 作總分度；C：把 $-40$ 當作 $+40$；D：直接把 25 加上 $-40$。' % dp(wv, 0),
    r'From the ice point to the steam point there are $160-(-40)=200$ W, so the reading $=-40+\dfrac{25}{100}\times200=%s$ W. B: 160 W used as the full interval; C: $-40$ treated as $+40$; D: 25 simply added to $-40$.' % dp(wv, 0)))

# F6 中：工業 4–20 mA 探頭
i0, i1, i = 4.0, 20.0, 12.8
th = lin(i0, i1, i)
Q.append(mc(2,
    r'工廠的溫度探頭輸出電流 $I$：在冰點時 $I=4.0$ mA，在汽點時 $I=20.0$ mA，並隨溫度線性改變。某時 $I=12.8$ mA，溫度是多少？',
    r'A temperature probe in a factory gives an output current $I$. $I=4.0$ mA at the ice point and $I=20.0$ mA at the steam point, and $I$ varies linearly with temperature. At a certain moment $I=12.8$ mA. What is the temperature?',
    dp(th, 0) + ' °C', [dp(12.8 / 20 * 100, 0) + ' °C', dp(12.8 / 16 * 100, 0) + ' °C', dp((20 - 12.8) / 16 * 100, 0) + ' °C'], 'D',
    r'$\theta=\dfrac{12.8-4.0}{20.0-4.0}\times100=%s$ °C。A：以 $\dfrac{I}{I_{100}}$ 計算；B：忘記減 $I_0$；C：兩個固定點對調。' % dp(th, 0),
    r'$\theta=\dfrac{12.8-4.0}{20.0-4.0}\times100=%s$ °C. A: $\dfrac{I}{I_{100}}$ used; B: $I_0$ not subtracted; C: fixed points swapped.' % dp(th, 0)))

# F7 中：低於 0 °C
a0, a1, x = 4.0, 24.0, 2.8
th = lin(a0, a1, x)
Q.append(mc(2,
    r'一支液柱溫度計在冰點時液柱長 4.0 cm，在汽點時液柱長 24.0 cm。把它放進冰箱的冷凍格一段長時間後，液柱長 2.8 cm。冷凍格內的溫度是多少？',
    r'The liquid column of a thermometer is 4.0 cm long at the ice point and 24.0 cm long at the steam point. After the thermometer has been left in the freezer compartment of a refrigerator for a long time, the column is 2.8 cm long. What is the temperature in the freezer compartment?',
    dp(th, 0) + ' °C', [dp(-th, 0) + ' °C', dp(2.8 / 20 * 100, 0) + ' °C', dp(-2.8 / 20 * 100, 0) + ' °C'], 'B',
    r'$\theta=\dfrac{2.8-4.0}{24.0-4.0}\times100=%s$ °C。液柱比冰點時短，溫度必定低於 0 °C，所以 A、C 不合理；D：忘記減 $L_0$。' % dp(th, 0),
    r'$\theta=\dfrac{2.8-4.0}{24.0-4.0}\times100=%s$ °C. The column is shorter than at the ice point, so the temperature must be below 0 °C; A and C are impossible. D: $L_0$ not subtracted.' % dp(th, 0)))

# F8 中：高於 100 °C
a0, a1, x = 1.5, 13.5, 16.2
th = lin(a0, a1, x)
Q.append(mc(2,
    r'一支液柱溫度計在冰點及汽點時，液柱長度分別為 1.5 cm 及 13.5 cm。把它放進熱食油中，液柱長 16.2 cm。假設液柱長度隨溫度線性改變，食油的溫度是多少？',
    r'The liquid column of a thermometer is 1.5 cm long at the ice point and 13.5 cm long at the steam point. When it is put into hot cooking oil, the column is 16.2 cm long. Assuming the length varies linearly with temperature, what is the temperature of the oil?',
    sf(th, 3) + ' °C', [sf(16.2 / 13.5 * 100, 3) + ' °C', sf(16.2 / 12 * 100, 3) + ' °C', '100 °C'], 'C',
    r'$\theta=\dfrac{16.2-1.5}{13.5-1.5}\times100=%s$ °C。液柱比汽點時長，溫度高於 100 °C，比例式仍然適用。A：以 $\dfrac{L}{L_{100}}$ 計算；B：忘記減 $L_0$；D：誤以為溫度計最高只能讀 100 °C。' % sf(th, 3),
    r'$\theta=\dfrac{16.2-1.5}{13.5-1.5}\times100=%s$ °C. The column is longer than at the steam point, so the temperature is above 100 °C; the ratio still applies. A: $\dfrac{L}{L_{100}}$ used; B: $L_0$ not subtracted; D: wrongly assumes the thermometer cannot read above 100 °C.' % sf(th, 3)))

# F9 難：在高山上定上固定點
Q.append(mc(3,
    r'一名學生在高山上為一支未有刻度的溫度計定標。當地氣壓低於標準大氣壓，水在約 90 °C 便沸騰。他把蒸汽中的液柱位置刻作「100 °C」，而「0 °C」記號則刻得正確。之後把溫度計拿回海平面使用，在 0 °C 至 100 °C 之間，它的讀數會怎樣？',
    r'A student calibrates an unmarked thermometer on a high mountain, where the air pressure is below standard atmospheric pressure and water boils at about 90 °C. He marks the column position in the steam as "100 °C", while the "0 °C" mark is correct. The thermometer is then used at sea level. Between 0 °C and 100 °C, how do its readings compare with the actual temperatures?',
    ('讀數高於實際溫度', 'The readings are higher than the actual temperatures.'),
    [('讀數低於實際溫度', 'The readings are lower than the actual temperatures.'),
     ('讀數與實際溫度相同', 'The readings are the same as the actual temperatures.'),
     ('低於 50 °C 時讀數偏低，高於 50 °C 時讀數偏高', 'The readings are too low below 50 °C and too high above 50 °C.')], 'A',
    r'「100 °C」記號實際只對應約 90 °C，比正確位置低，0 °C 至「100 °C」之間的刻度被壓窄，每格代表的溫度小於 1 °C。液柱到達某位置時，刻度顯示的數值較大，所以讀數偏高（例如實際 90 °C 時讀「100 °C」）。',
    r'The "100 °C" mark actually corresponds to about 90 °C, so it is lower than the correct position. The divisions between 0 °C and "100 °C" are squeezed and each division represents less than 1 °C. For a given column position the scale shows a larger number, so the readings are too high (e.g. it reads "100 °C" at an actual 90 °C).'))

# F10 中：直尺讀數（圖）
p0, p1, p = 3.2, 21.2, 12.2
th = lin(p0, p1, p)
Q.append(mc(2,
    r'一名學生把一把米尺貼着一支未有刻度的溫度計，如下圖所示。液柱在冰點時頂端對着米尺的 3.2 cm，在汽點時對着 21.2 cm。把溫度計放進一杯湯中，液柱頂端對着 12.2 cm。湯的溫度是多少？',
    r'A student holds a metre rule alongside an unmarked thermometer as shown in the figure. At the ice point the top of the column is level with the 3.2 cm mark on the rule; at the steam point it is level with the 21.2 cm mark. When the thermometer is put in a bowl of soup, the top of the column is level with the 12.2 cm mark. What is the temperature of the soup?',
    dp(th, 0) + ' °C', [sf(12.2 / 21.2 * 100, 3) + ' °C', sf(12.2 / 18 * 100, 3) + ' °C', sf((12.2 - 3.2) / 21.2 * 100, 3) + ' °C'], 'C',
    r'米尺讀數之差才代表液柱伸長：$\theta=\dfrac{12.2-3.2}{21.2-3.2}\times100=%s$ °C。A：直接以 $\dfrac{12.2}{21.2}$ 計算；B：忘記減 3.2 cm；D：分母忘記減 3.2 cm。' % dp(th, 0),
    r'Only differences in the rule readings give the expansion of the column: $\theta=\dfrac{12.2-3.2}{21.2-3.2}\times100=%s$ °C. A: $\dfrac{12.2}{21.2}$ used; B: 3.2 cm not subtracted; D: 3.2 cm not subtracted in the denominator.' % dp(th, 0),
    **figs(thermo, 0.5, marks=[(0.1, {'zh': '3.2 cm（冰點）', 'en': '3.2 cm (ice point)'}), (0.9, {'zh': '21.2 cm（汽點）', 'en': '21.2 cm (steam point)'}), (0.5, {'zh': '12.2 cm（湯）', 'en': '12.2 cm (soup)'})])))

# F11 中：熱敏電阻（電阻下降）
r0, r1, r = 9.6, 1.6, 4.8
th = lin(r0, r1, r)
Q.append(mc(2,
    r'一個熱敏電阻器的電阻隨溫度上升而減小。它在冰點時電阻為 9.6 k$\Omega$，在汽點時為 1.6 k$\Omega$。假設電阻隨溫度線性改變，當電阻為 4.8 k$\Omega$ 時溫度是多少？',
    r'The resistance of a thermistor decreases as the temperature rises. Its resistance is 9.6 k$\Omega$ at the ice point and 1.6 k$\Omega$ at the steam point. Assuming the resistance varies linearly with temperature, what is the temperature when the resistance is 4.8 k$\Omega$?',
    dp(th, 0) + ' °C', [dp(4.8 / 9.6 * 100, 0) + ' °C', dp((4.8 - 1.6) / 8 * 100, 0) + ' °C', dp(-th, 0) + ' °C'], 'D',
    r'$\theta=\dfrac{R-R_0}{R_{100}-R_0}\times100=\dfrac{4.8-9.6}{1.6-9.6}\times100=%s$ °C。分子分母同為負數，比例式照用。A：以 $\dfrac{R}{R_0}$ 計算；B：由汽點量起，求得的是 $100-\theta$；C：分子或分母的次序倒轉，得出負值。' % dp(th, 0),
    r'$\theta=\dfrac{R-R_0}{R_{100}-R_0}\times100=\dfrac{4.8-9.6}{1.6-9.6}\times100=%s$ °C. Numerator and denominator are both negative; the ratio still works. A: $\dfrac{R}{R_0}$ used; B: measured from the steam point, giving $100-\theta$; C: the order in the numerator or denominator reversed, giving a negative value.' % dp(th, 0)))

# F12 中：由溫度反求電阻
r0, r1, th = 110.0, 152.0, 35
r = inv(r0, r1, th)
Q.append(mc(2,
    r'一個鎳電阻溫度計在冰點及汽點時的電阻分別為 110.0 $\Omega$ 及 152.0 $\Omega$。假設電阻隨溫度線性改變，在 35 °C 時電阻是多少？',
    r'A nickel resistance thermometer has resistances of 110.0 $\Omega$ and 152.0 $\Omega$ at the ice point and the steam point respectively. Assuming the resistance varies linearly with temperature, what is its resistance at 35 °C?',
    dp(r, 1) + r' $\Omega$', [dp(0.35 * 42, 1) + r' $\Omega$', dp(0.35 * 152, 1) + r' $\Omega$', dp(152 - 0.35 * 42, 1) + r' $\Omega$'], 'A',
    r'$R=R_0+\dfrac{\theta}{100}(R_{100}-R_0)=110.0+0.35\times42.0=%s$ $\Omega$。B：漏了加 $R_0$；C：以 $0.35R_{100}$ 計算；D：由汽點向下計算。' % dp(r, 1),
    r'$R=R_0+\dfrac{\theta}{100}(R_{100}-R_0)=110.0+0.35\times42.0=%s$ $\Omega$. B: $R_0$ not added; C: $0.35R_{100}$ used; D: counted down from the steam point.' % dp(r, 1)))

# F13 易：溫度改變時液柱移動距離
a0, a1 = 2.5, 22.5
dl = (a1 - a0) * (45 - 20) / 100
Q.append(mc(1,
    r'一支溫度計在冰點時液柱長 2.5 cm，在汽點時液柱長 22.5 cm。水溫由 20 °C 升至 45 °C，液柱伸長了多少？',
    r'The liquid column of a thermometer is 2.5 cm long at the ice point and 22.5 cm long at the steam point. The water temperature rises from 20 °C to 45 °C. By how much does the column lengthen?',
    dp(dl, 1) + ' cm', [dp(22.5 * 0.25, 2) + ' cm', dp(inv(a0, a1, 45), 1) + ' cm', dp(dl + a0, 1) + ' cm'], 'B',
    r'每 1 °C 對應 $\dfrac{22.5-2.5}{100}=0.20$ cm；溫度改變 25 °C，液柱伸長 $25\times0.20=%s$ cm。溫度「差」與 $L_0$ 無關。A：以 $L_{100}$ 計每度長度；C：45 °C 時的液柱長度；D：誤把 $L_0$ 加上。' % dp(dl, 1),
    r'Each 1 °C corresponds to $\dfrac{22.5-2.5}{100}=0.20$ cm. A change of 25 °C lengthens the column by $25\times0.20=%s$ cm. A temperature difference does not involve $L_0$. A: $L_{100}$ used for the length per degree; C: the column length at 45 °C; D: $L_0$ wrongly added.' % dp(dl, 1)))

# F14 中：判斷題
Q.append(mc(2,
    r'利用 $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C 由液柱長度 $L$ 求溫度。下列哪些敘述正確？\\(1) 這條式假設液柱長度隨溫度線性改變。\\(2) $L_0$ 一般不是零。\\(3) 若 $L$ 小於 $L_0$，由這條式求得的溫度是負數。',
    r'The temperature is found from the column length $L$ using $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C. Which of the following statements are correct?\\(1) The equation assumes that the column length varies linearly with temperature.\\(2) $L_0$ is generally not zero.\\(3) If $L$ is smaller than $L_0$, the temperature found from the equation is negative.',
    st('123'), [st('12'), st('13'), st('2')], 'C',
    r'(1) 對：兩點之間均分成 100 等份，即假設線性。(2) 對：冰點時液柱仍有一定長度，0 °C 只是刻度名稱。(3) 對：$L-L_0<0$ 而 $L_{100}-L_0>0$，所得溫度為負，即低於 0 °C。',
    r'(1) Correct: dividing the interval into 100 equal parts assumes linearity. (2) Correct: the column still has some length at the ice point; 0 °C is only the name of the mark. (3) Correct: $L-L_0<0$ while $L_{100}-L_0>0$, so the temperature is negative, i.e. below 0 °C.'))

# F15 難：量度起點弄錯
a0, a1 = 2.0, 18.0
lmeas = 7.2  # 學生由 0 °C 記號量起
th_wrong = lin(a0, a1, lmeas)
th_true = lmeas / (a1 - a0) * 100
Q.append(mc(3,
    r'一支溫度計的液柱長度由玻璃泡頂量起，$L_0=2.0$ cm，$L_{100}=18.0$ cm。量度一杯水時，一名學生錯誤地由 0 °C 記號（而不是由玻璃泡頂）量起，得 7.2 cm，再代入 $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C。他求得的溫度與實際溫度相差多少？',
    r'For a thermometer, the column length is measured from the top of the bulb: $L_0=2.0$ cm and $L_{100}=18.0$ cm. When measuring a cup of water, a student wrongly measures from the 0 °C mark (instead of from the top of the bulb) and gets 7.2 cm. He then substitutes it into $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C. By how much does his result differ from the actual temperature?',
    dp(th_true - th_wrong, 1) + ' °C', [dp(th_true, 1) + ' °C', dp(2.0 / 18 * 100, 1) + ' °C', dp(2.0, 1) + ' °C'], 'B',
    r'7.2 cm 已由 0 °C 記號量起，即 $L-L_0=7.2$ cm，實際溫度 $=\dfrac{7.2}{16.0}\times100=%s$ °C。學生再減 2.0 cm：$\dfrac{7.2-2.0}{16.0}\times100=%s$ °C，偏低 $\dfrac{2.0}{16.0}\times100=%s$ °C。A：實際溫度本身；C：以 $\dfrac{L_0}{L_{100}}$ 計算；D：把長度差當作溫度差。' % (dp(th_true, 1), dp(th_wrong, 1), dp(th_true - th_wrong, 1)),
    r'Since 7.2 cm is measured from the 0 °C mark, $L-L_0=7.2$ cm and the actual temperature $=\dfrac{7.2}{16.0}\times100=%s$ °C. The student subtracts 2.0 cm again: $\dfrac{7.2-2.0}{16.0}\times100=%s$ °C, which is too low by $\dfrac{2.0}{16.0}\times100=%s$ °C. A: the actual temperature itself; C: $\dfrac{L_0}{L_{100}}$ used; D: a length difference taken as a temperature difference.' % (dp(th_true, 1), dp(th_wrong, 1), dp(th_true - th_wrong, 1))))

# F16 中：37 °C 刻度與 100 °C 刻度的距離
d = 16.0
x = d * (100 - 37) / 100
Q.append(mc(2,
    r'一支溫度計的 0 °C 刻度與 100 °C 刻度相距 16.0 cm，刻度均勻。37 °C 刻度在 100 °C 刻度以下多遠？',
    r'On a thermometer with uniform divisions, the 0 °C and 100 °C marks are 16.0 cm apart. How far below the 100 °C mark is the 37 °C mark?',
    dp(x, 1) + ' cm', [dp(d * 0.37, 1) + ' cm', dp(37 / d, 1) + ' cm', dp(63 / d, 1) + ' cm'], 'A',
    r'由 37 °C 至 100 °C 相差 63 °C：$\dfrac{63}{100}\times16.0=%s$ cm。B：這是 37 °C 刻度在 0 °C 刻度以上的距離；C、D：把比例倒轉。' % dp(x, 1),
    r'From 37 °C to 100 °C is 63 °C: $\dfrac{63}{100}\times16.0=%s$ cm. B: this is the distance of the 37 °C mark above the 0 °C mark; C, D: ratio inverted.' % dp(x, 1)))

# F17 難：由兩個非固定點推算
t1, l1, t2, l2 = 20, 7.0, 50, 13.0
k = (l2 - l1) / (t2 - t1)
L0 = l1 - k * t1
L100 = L0 + 100 * k
Q.append(mc(3,
    r'一支液柱溫度計未有刻度。一名學生沒有冰和沸水，只用一支準確的溫度計作比較：20 °C 時液柱長 7.0 cm，50 °C 時液柱長 13.0 cm。假設液柱長度隨溫度線性改變，100 °C 時液柱長多少？',
    r'A liquid-in-glass thermometer is unmarked. A student has no ice or boiling water and compares it with an accurate thermometer instead: the column is 7.0 cm long at 20 °C and 13.0 cm long at 50 °C. Assuming the length varies linearly with temperature, how long is the column at 100 °C?',
    dp(L100, 1) + ' cm', [dp(13.0 * 2, 1) + ' cm', dp(7.0 * 5, 1) + ' cm', dp(13.0 + 50 * 6 / 50, 1) + ' cm'], 'D',
    r'每 1 °C 液柱伸長 $\dfrac{13.0-7.0}{50-20}=0.20$ cm，所以 $L_{100}=13.0+50\times0.20=%s$ cm（$L_0=%s$ cm）。A、B：誤以為 $L\propto\theta$；C：以 $\dfrac{6.0}{50}$ 作每度長度。' % (dp(L100, 1), dp(L0, 1)),
    r'The column lengthens by $\dfrac{13.0-7.0}{50-20}=0.20$ cm per °C, so $L_{100}=13.0+50\times0.20=%s$ cm ($L_0=%s$ cm). A, B: $L\propto\theta$ wrongly assumed; C: $\dfrac{6.0}{50}$ used as the length per degree.' % (dp(L100, 1), dp(L0, 1))))

# F18 中：定冰點時不必要的做法
Q.append(mc(2,
    r'一名學生為一支未有刻度的溫度計定出冰點。下列哪一項做法\textbf{不必要}？',
    r'A student finds the ice point of an unmarked thermometer. Which of the following practices is \textbf{not} necessary?',
    ('用本生燈把冰輕輕加熱，加快冰熔化', 'heating the ice gently with a Bunsen burner to make it melt faster'),
    [('使用不含鹽的純冰', 'using pure ice containing no salt'),
     ('令玻璃泡完全被熔化中的冰包圍', 'keeping the bulb completely surrounded by melting ice'),
     ('等液柱長度不再改變才記下位置', 'waiting until the column length stops changing before marking its position')], 'B',
    r'冰在室溫下自然會熔化，不必加熱；加熱反而可能令冰水混合物局部高於 0 °C。其餘三項都是準確定出冰點所必需的：純冰才在 0 °C 熔化、玻璃泡要與冰達至熱平衡、液柱穩定才代表已達熱平衡。',
    r'Ice melts by itself at room temperature, so heating is unnecessary and may even make parts of the mixture warmer than 0 °C. The other three are necessary: only pure ice melts at 0 °C, the bulb must reach thermal equilibrium with the ice, and a steady column shows that equilibrium has been reached.'))

# F19 中：由液柱伸長求溫度上升
a0, a1, dl = 2.0, 20.0, 4.5
dth = dl / (a1 - a0) * 100
Q.append(mc(2,
    r'一支溫度計在冰點及汽點時液柱長度分別為 2.0 cm 及 20.0 cm。一杯水加熱後，液柱伸長了 4.5 cm。水溫上升了多少？',
    r'The liquid column of a thermometer is 2.0 cm long at the ice point and 20.0 cm long at the steam point. After a cup of water is heated, the column lengthens by 4.5 cm. By how much has the water temperature risen?',
    dp(dth, 0) + ' °C', [dp((dl - a0) / 18 * 100, 1) + ' °C', dp(dl / 20 * 100, 1) + ' °C', dp(dl * 10, 0) + ' °C'], 'D',
    r'溫度上升 $=\dfrac{\Delta L}{L_{100}-L_0}\times100=\dfrac{4.5}{18.0}\times100=%s$ °C。伸長量是長度「差」，不用再減 $L_0$。A：多減了 $L_0$；B：除以 $L_{100}$；C：隨意以每 cm 10 °C 計算。' % dp(dth, 0),
    r'Temperature rise $=\dfrac{\Delta L}{L_{100}-L_0}\times100=\dfrac{4.5}{18.0}\times100=%s$ °C. The extension is already a difference, so $L_0$ should not be subtracted. A: $L_0$ subtracted again; B: divided by $L_{100}$; C: 10 °C per cm assumed arbitrarily.' % dp(dth, 0)))

# F20 難：電阻表有零點誤差
Q.append(mc(3,
    r'一名學生用電阻表為一個電阻溫度計定標並量度溫度。事後發現電阻表有零點誤差：每個讀數都比真實電阻高 0.5 $\Omega$。他在冰點、汽點及量度未知溫度時都用同一個電阻表，並以 $\theta=\dfrac{R-R_0}{R_{100}-R_0}\times100$ °C 計算。所得的未知溫度會怎樣？',
    r'A student uses an ohmmeter to calibrate a resistance thermometer and to measure a temperature. Later he finds that the ohmmeter has a zero error: every reading is 0.5 $\Omega$ higher than the true resistance. He uses the same ohmmeter at the ice point, at the steam point and for the unknown temperature, and calculates with $\theta=\dfrac{R-R_0}{R_{100}-R_0}\times100$ °C. How is the temperature obtained affected?',
    ('不受影響', 'It is not affected.'),
    [('偏高', 'It is too high.'), ('偏低', 'It is too low.'),
     ('高於 50 °C 時偏高，低於 50 °C 時偏低', 'It is too high above 50 °C and too low below 50 °C.')], 'A',
    r'三個讀數都多了 0.5 $\Omega$，相減時 $R-R_0$ 及 $R_{100}-R_0$ 都把 0.5 $\Omega$ 抵消，所以比值不變，求得的溫度不受影響。',
    r'All three readings are 0.5 $\Omega$ too high. In the differences $R-R_0$ and $R_{100}-R_0$ the 0.5 $\Omega$ cancels, so the ratio and hence the temperature are unaffected.'))

# F21 中：液柱是冰點時的兩倍
a0, a1 = 2.4, 18.4
th = lin(a0, a1, 2 * a0)
Q.append(mc(2,
    r'一支溫度計在冰點時液柱長 2.4 cm，在汽點時液柱長 18.4 cm。在甚麼溫度時，液柱長度是冰點時的兩倍？',
    r'The liquid column of a thermometer is 2.4 cm long at the ice point and 18.4 cm long at the steam point. At what temperature is the column twice as long as at the ice point?',
    dp(th, 0) + ' °C', [dp(4.8 / 18.4 * 100, 1) + ' °C', dp(4.8 / 16 * 100, 0) + ' °C', '200 °C'], 'C',
    r'$L=2\times2.4=4.8$ cm，$\theta=\dfrac{4.8-2.4}{18.4-2.4}\times100=%s$ °C。A：以 $\dfrac{L}{L_{100}}$ 計算；B：忘記減 $L_0$；D：誤以為長度加倍即溫度加倍。' % dp(th, 0),
    r'$L=2\times2.4=4.8$ cm, $\theta=\dfrac{4.8-2.4}{18.4-2.4}\times100=%s$ °C. A: $\dfrac{L}{L_{100}}$ used; B: $L_0$ not subtracted; D: doubling the length wrongly taken as doubling the temperature.' % dp(th, 0)))

# F22 易：50 °C 時液柱長度
a0, a1 = 5.0, 25.0
x = inv(a0, a1, 50)
Q.append(mc(1,
    r'一支液柱溫度計在冰點時液柱長 5.0 cm，在汽點時液柱長 25.0 cm。在 50 °C 時液柱長多少？',
    r'The liquid column of a thermometer is 5.0 cm long at the ice point and 25.0 cm long at the steam point. How long is the column at 50 °C?',
    dp(x, 1) + ' cm', [dp(25.0 / 2, 1) + ' cm', dp(20.0 / 2, 1) + ' cm', dp(20.0 / 2 + 25.0 / 2, 1) + ' cm'], 'D',
    r'$L=5.0+\dfrac{50}{100}\times(25.0-5.0)=%s$ cm，即兩個固定點正中間。A：$\dfrac{L_{100}}{2}$；B：漏了加 $L_0$；C：隨意相加。' % dp(x, 1),
    r'$L=5.0+\dfrac{50}{100}\times(25.0-5.0)=%s$ cm, i.e. midway between the fixed points. A: $\dfrac{L_{100}}{2}$; B: $L_0$ not added; C: arbitrary addition.' % dp(x, 1)))

# F23 難：0 °C 記號刻得太高
a0, a1, mk = 2.0, 20.0, 2.4
Lt = inv(a0, a1, 50)
rd = lin(mk, a1, Lt)
Q.append(mc(3,
    r'一支溫度計正確的 $L_0=2.0$ cm、$L_{100}=20.0$ cm。一名學生定冰點時，液柱仍在下降便刻下「0 °C」記號，該記號在 $L=2.4$ cm 處；「100 °C」記號則刻在正確位置，兩記號之間均分為 100 等份。用這支溫度計量度實際為 50 °C 的水，讀數是多少？',
    r'For a thermometer the correct values are $L_0=2.0$ cm and $L_{100}=20.0$ cm. When finding the ice point, a student marks "0 °C" while the column is still falling, so the mark is at $L=2.4$ cm. The "100 °C" mark is at the correct position, and the interval between the marks is divided into 100 equal parts. What is the reading when this thermometer measures water at an actual temperature of 50 °C?',
    sf(rd, 3) + ' °C', [sf(lin(a0, a1, Lt + 0.4), 3) + ' °C', '50.0 °C', sf(lin(a0, a1 - 0.4, Lt), 3) + ' °C'], 'B',
    r'實際 50 °C 時 $L=2.0+0.5\times18.0=11.0$ cm。讀數 $=\dfrac{11.0-2.4}{20.0-2.4}\times100=%s$ °C，偏低。A：把誤差加錯方向；C：誤以為兩個記號之間的刻度不受影響；D：把誤差當成在上固定點。' % sf(rd, 3),
    r'At an actual 50 °C, $L=2.0+0.5\times18.0=11.0$ cm. Reading $=\dfrac{11.0-2.4}{20.0-2.4}\times100=%s$ °C, which is too low. A: error applied in the wrong direction; C: assumes the scale is unaffected; D: error placed at the upper fixed point.' % sf(rd, 3)))

# F24 中：數字溫度計輸出電壓（反求）
v0, v1, th = 0.20, 1.20, 72
v = inv(v0, v1, th)
Q.append(mc(2,
    r'一個溫度感應器在冰點時輸出電壓 0.20 V，在汽點時輸出 1.20 V，並隨溫度線性改變。用它量度 72 °C 的熱茶時，輸出電壓是多少？',
    r'A temperature sensor gives an output voltage of 0.20 V at the ice point and 1.20 V at the steam point, and the voltage varies linearly with temperature. What is the output voltage when it measures hot tea at 72 °C?',
    dp(v, 2) + ' V', [dp(0.72, 2) + ' V', dp(0.72 * 1.20, 2) + ' V', dp(1.20 - 0.72, 2) + ' V'], 'A',
    r'$V=V_0+\dfrac{\theta}{100}(V_{100}-V_0)=0.20+0.72\times1.00=%s$ V。B：漏了加 $V_0$；C：以 $0.72V_{100}$ 計算；D：由汽點向下計算。' % dp(v, 2),
    r'$V=V_0+\dfrac{\theta}{100}(V_{100}-V_0)=0.20+0.72\times1.00=%s$ V. B: $V_0$ not added; C: $0.72V_{100}$ used; D: counted down from the steam point.' % dp(v, 2)))

# F25 易：L_100 的意思
Q.append(mc(1,
    r'在 $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C 中，$L_{100}$ 代表甚麼？',
    r'In $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C, what does $L_{100}$ represent?',
    ('標準大氣壓下，玻璃泡在純水沸騰時蒸汽中的液柱長度', 'the column length when the bulb is in the steam above pure water boiling at standard atmospheric pressure'),
    [('溫度計最高刻度的液柱長度', 'the column length at the highest mark of the thermometer'),
     ('0 °C 刻度與 100 °C 刻度之間的距離', 'the distance between the 0 °C and 100 °C marks'),
     ('液柱每升高 1 °C 的伸長量的 100 倍', '100 times the extension of the column per 1 °C rise')], 'C',
    r'$L_{100}$ 是上固定點（汽點）時的液柱長度，由與量度 $L$ 相同的起點量起。A：溫度計最高刻度可以高於 100 °C；B：那是 $L_{100}-L_0$；D：同樣等於 $L_{100}-L_0$。',
    r'$L_{100}$ is the column length at the upper fixed point (steam point), measured from the same reference as $L$. A: the highest mark may be above 100 °C; B: that is $L_{100}-L_0$; D: this also equals $L_{100}-L_0$.'))

# =====================================================================
# 課題 fix：結構題
# =====================================================================
ICE = {'zh': '冰點', 'en': 'ice point'}
STM = {'zh': '汽點', 'en': 'steam point'}

# FS1 易
a0, a1, x = 1.8, 19.8, 8.1
th = lin(a0, a1, x)
Q.append(sq(1,
    r'下圖顯示一支未有刻度的玻管液體溫度計。液柱長度 $L$ 由玻璃泡頂量起：在冰點時 $L=1.8$ cm，在汽點時 $L=19.8$ cm。',
    r'The figure shows an unmarked liquid-in-glass thermometer. The column length $L$ is measured from the top of the bulb: $L=1.8$ cm at the ice point and $L=19.8$ cm at the steam point.',
    [P(2, 3, r'甚麼是冰點？應怎樣用實驗得到冰點時的液柱長度？', r'What is the ice point? How should the column length at the ice point be obtained experimentally?',
       r'冰點是標準大氣壓下純冰熔化時的溫度（0 °C） \quad 1\\把玻璃泡完全埋在熔化中的純冰中，待液柱不再移動才記下長度 \quad 1',
       r'The ice point is the temperature of pure ice melting at standard atmospheric pressure (0 °C) \quad 1\\Bury the bulb completely in pure melting ice and record the length after the column stops moving \quad 1', '1+1'),
     P(2, 3, r'把溫度計放進一杯水中，$L=8.1$ cm。求水的溫度。', r'The thermometer is put in a cup of water and $L=8.1$ cm. Find the water temperature.',
       r'$\theta=\dfrac{8.1-1.8}{19.8-1.8}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3),
       r'$\theta=\dfrac{8.1-1.8}{19.8-1.8}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3), '1M+1A')],
    **figs(thermo, 0.4, marks=[(0.15, ICE), (0.92, STM)], dims=[(None, 0.15, '1.8 cm'), (None, 0.92, '19.8 cm')])))

# FS2 易：電阻溫度計數據表
r0, r1 = 75.0, 103.5
t1 = lin(r0, r1, 86.4)
rr = inv(r0, r1, 25)
t3 = lin(r0, r1, 70.2)
Q.append(sq(1,
    r'下表列出一個金屬電阻溫度計在兩個固定點的電阻。假設電阻隨溫度線性改變。',
    r'The table shows the resistance of a metal resistance thermometer at the two fixed points. Assume that the resistance varies linearly with temperature.',
    [P(2, 3, r'溫度計放在一杯熱水中，電阻為 86.4 $\Omega$。求水溫。', r'The thermometer is placed in a cup of hot water and its resistance is 86.4 $\Omega$. Find the water temperature.',
       r'$\theta=\dfrac{86.4-75.0}{103.5-75.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(t1, 3),
       r'$\theta=\dfrac{86.4-75.0}{103.5-75.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(t1, 3), '1M+1A'),
     P(2, 3, r'求溫度計在 25 °C 時的電阻。', r'Find the resistance of the thermometer at 25 °C.',
       r'$R=75.0+\dfrac{25}{100}\times(103.5-75.0)$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % sf(rr, 3),
       r'$R=75.0+\dfrac{25}{100}\times(103.5-75.0)$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % sf(rr, 3), '1M+1A'),
     P(2, 3, r'在另一次量度中，電阻為 70.2 $\Omega$。求該溫度，並說明這個結果的意思。', r'In another measurement the resistance is 70.2 $\Omega$. Find the temperature and state what the result means.',
       r'$\theta=\dfrac{70.2-75.0}{103.5-75.0}\times100=%s$ °C \quad 1A\\電阻低於冰點時的值，表示溫度低於 0 °C \quad 1' % sf(t3, 3),
       r'$\theta=\dfrac{70.2-75.0}{103.5-75.0}\times100=%s$ °C \quad 1A\\The resistance is below its ice-point value, so the temperature is below 0 °C \quad 1' % sf(t3, 3), '1A+1')],
    **figs(table, [({'zh': '', 'en': ''}, [ICE, STM]), (r'$R$ / $\Omega$', ['75.0', '103.5'])], cw=2.2, hw=1.8)))
assert sf(t1, 3) == '40.0'

# FS3 中：自製溫度計刻度
d, below = 14.0, 4.2
th = 100 - below / d * 100
Q.append(sq(2,
    r'一名學生自製一支溫度計，毛細管管徑均勻。他在溫度計上刻了「0 °C」及「100 °C」記號，兩者相距 14.0 cm，如下圖所示。',
    r'A student makes a thermometer with a capillary tube of uniform bore. He marks "0 °C" and "100 °C" on it, 14.0 cm apart, as shown in the figure.',
    [P(1, 2, r'他想在兩個記號之間每 10 °C 刻一條線。相鄰兩條線相距多遠？', r'He wants to draw a line for every 10 °C between the two marks. How far apart are adjacent lines?',
       r'$\dfrac{14.0}{10}=1.4$ cm \quad 1A', r'$\dfrac{14.0}{10}=1.4$ cm \quad 1A', '1A'),
     P(2, 3, r'把溫度計放進一杯茶中，液柱頂在「100 °C」記號以下 4.2 cm（見圖）。求茶的溫度。', r'The thermometer is put in a cup of tea and the top of the column is 4.2 cm below the "100 °C" mark (see the figure). Find the temperature of the tea.',
       r'$100-\dfrac{4.2}{14.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th, 0), r'$100-\dfrac{4.2}{14.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th, 0), '1M+1A'),
     P(1, 2, r'他想把刻度向下延伸至 $-20$ °C。$-20$ °C 記號應在「0 °C」記號以下多遠？', r'He wants to extend the scale down to $-20$ °C. How far below the "0 °C" mark should the $-20$ °C mark be?',
       r'$\dfrac{20}{100}\times14.0=2.8$ cm \quad 1A', r'$\dfrac{20}{100}\times14.0=2.8$ cm \quad 1A', '1A'),
     P(2, 3, r'刻「0 °C」記號時，為何要等液柱不再移動？', r'When marking "0 °C", why must he wait until the column stops moving?',
       r'液柱仍在移動表示溫度計（液體）尚未與熔化中的冰達至熱平衡 \quad 1\\此時刻下的記號不是 0 °C 的正確位置 \quad 1',
       r'A moving column shows that the thermometer (liquid) has not yet reached thermal equilibrium with the melting ice \quad 1\\A mark made then would not be at the correct 0 °C position \quad 1', '1+1')],
    **figs(thermo, 0.1 + 0.8 * th / 100, marks=[(0.1, '0 °C'), (0.9, '100 °C')], dims=[(0.1 + 0.8 * th / 100, 0.9, '4.2 cm'), (0.1, 0.9, '14.0 cm')])))
assert abs(th - 70) < 1e-9

# FS4 中：上固定點的做法
Q.append(sq(2,
    r'一名學生要為一支未有刻度的溫度計定出上固定點（100 °C）。',
    r'A student wants to find the upper fixed point (100 °C) of an unmarked thermometer.',
    [P(3, 4, r'描述他應如何做。', r'Describe how he should do it.',
       r'把溫度計的玻璃泡放在純水沸騰時水面上的蒸汽中 \quad 1\\在標準大氣壓下進行 \quad 1\\待液柱不再移動，才在液柱頂刻上記號 \quad 1',
       r'Place the bulb in the steam above pure water that is boiling \quad 1\\at standard atmospheric pressure \quad 1\\Mark the top of the column only after it stops moving \quad 1', '1+1+1'),
     P(2, 3, r'當日實驗室的氣壓略高於標準大氣壓。他刻下的「100 °C」記號會比正確位置高還是低？解釋你的答案。', r'On that day the air pressure in the laboratory is slightly higher than standard atmospheric pressure. Will his "100 °C" mark be higher or lower than the correct position? Explain your answer.',
       r'氣壓較高時水的沸點高於 100 °C，蒸汽溫度高於 100 °C \quad 1\\液柱較長，所以記號比正確位置高 \quad 1',
       r'At a higher pressure water boils above 100 °C, so the steam is hotter than 100 °C \quad 1\\The column is longer, so the mark is higher than the correct position \quad 1', '1+1'),
     P(1, 2, r'用這支溫度計量度實際為 50 °C 的水，讀數會偏高還是偏低？', r'When this thermometer measures water at an actual 50 °C, will the reading be too high or too low?',
       r'偏低（「100 °C」記號太高，每格代表多於 1 °C） \quad 1', r'Too low (the "100 °C" mark is too high, so each division represents more than 1 °C) \quad 1', '1')]))

# FS5 中：溫室的電壓感應器
v0, v1 = 0.35, 2.85
t1 = lin(v0, v1, 1.10)
va = inv(v0, v1, 40)
Q.append(sq(2,
    r'溫室用一個溫度感應器監察溫度。感應器的輸出電壓 $V$ 隨溫度線性改變，下表列出它在兩個固定點的輸出電壓。',
    r'A temperature sensor monitors the temperature in a greenhouse. Its output voltage $V$ varies linearly with temperature. The table shows the output voltages at the two fixed points.',
    [P(2, 3, r'某日中午，$V=1.10$ V。求溫室內的溫度。', r'At noon one day, $V=1.10$ V. Find the temperature in the greenhouse.',
       r'$\theta=\dfrac{1.10-0.35}{2.85-0.35}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(t1, 3), r'$\theta=\dfrac{1.10-0.35}{2.85-0.35}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(t1, 3), '1M+1A'),
     P(2, 3, r'當溫度高於 40 °C 時，警報器便會響起。警報器應設定在甚麼電壓響起？', r'An alarm sounds when the temperature exceeds 40 °C. At what voltage should the alarm be set to sound?',
       r'$V=0.35+\dfrac{40}{100}\times(2.85-0.35)$ \quad 1M\\$=%s$ V \quad 1A' % dp(va, 2), r'$V=0.35+\dfrac{40}{100}\times(2.85-0.35)$ \quad 1M\\$=%s$ V \quad 1A' % dp(va, 2), '1M+1A'),
     P(2, 3, r'事實上 $V$ 並非準確地隨溫度線性改變。解釋為何在 0 °C 及 100 °C 時由 $V$ 求得的溫度仍然準確，但在其他溫度則可能不準確。', r'In fact, $V$ does not vary exactly linearly with temperature. Explain why the temperatures found from $V$ are still accurate at 0 °C and 100 °C but may be inaccurate at other temperatures.',
       r'0 °C 及 100 °C 是定標時實際量度的兩點，在這兩點讀數必定正確 \quad 1\\其他溫度是假設線性而由兩點之間按比例推算的，若 $V$ 不是線性改變，推算值與實際溫度會有偏差 \quad 1',
       r'0 °C and 100 °C are the two points actually measured during calibration, so the readings there must be correct \quad 1\\Other temperatures are found by proportion assuming linearity; if $V$ is not linear, the calculated values differ from the actual temperatures \quad 1', '1+1')],
    **figs(table, [({'zh': '', 'en': ''}, [ICE, STM]), ('$V$ / V', ['0.35', '2.85'])], cw=2.2, hw=1.8)))
assert sf(t1, 3) == '30.0'

# FS6 中：熱敏電阻器
r0, r1, r = 15.0, 1.0, 8.0
th = lin(r0, r1, r)
Q.append(sq(2,
    r'一名學生想用一個熱敏電阻器製作溫度計。熱敏電阻器的電阻隨溫度上升而減小。下表列出它在兩個固定點的電阻。',
    r'A student wants to make a thermometer using a thermistor, whose resistance decreases as the temperature rises. The table shows its resistance at the two fixed points.',
    [P(2, 3, r'他的同學說：「電阻隨溫度上升而減小，所以不能用來量度溫度。」你是否同意？解釋你的答案。', r'A classmate says, "The resistance decreases as the temperature rises, so it cannot be used to measure temperature." Do you agree? Explain your answer.',
       r'不同意 \quad 1\\只要電阻隨溫度連續而明顯地改變，每個電阻值只對應一個溫度，便可作測溫性質；增加或減少都可以 \quad 1',
       r'Disagree \quad 1\\As long as the resistance changes continuously and noticeably with temperature, with each value corresponding to only one temperature, it can be a thermometric property; it may increase or decrease \quad 1', '1+1'),
     P(2, 3, r'假設電阻隨溫度線性改變，求電阻為 8.0 k$\Omega$ 時的溫度。', r'Assuming the resistance varies linearly with temperature, find the temperature when the resistance is 8.0 k$\Omega$.',
       r'$\theta=\dfrac{8.0-15.0}{1.0-15.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th, 0), r'$\theta=\dfrac{8.0-15.0}{1.0-15.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th, 0), '1M+1A'),
     P(1, 2, r'一支準確的溫度計顯示此時的實際溫度為 22 °C。為何 (b) 的答案與實際溫度相差很遠？', r'An accurate thermometer shows that the actual temperature at that moment is 22 °C. Why is the answer to (b) so different from the actual temperature?',
       r'熱敏電阻器的電阻並非隨溫度線性改變（低溫時下降得快得多），線性假設不成立 \quad 1',
       r'The resistance of the thermistor does not vary linearly with temperature (it falls much faster at low temperatures), so the linear assumption fails \quad 1', '1')],
    **figs(table, [({'zh': '', 'en': ''}, [ICE, STM]), (r'$R$ / k$\Omega$', ['15.0', '1.0'])], cw=2.2, hw=1.8)))

# FS7 難：在高山上定標
k = 0.18
a0 = 2.0
mark100 = a0 + 92 * k
Lr = inv(a0, mark100, 50)
tt = (Lr - a0) / k
Q.append(sq(3,
    r'一名學生在高山上為一支未有刻度的溫度計定標。當地的水在 92 °C 沸騰。他在熔化的純冰中正確地刻下「0 °C」，然後把沸水上方蒸汽中的液柱位置刻作「100 °C」，兩記號之間均分為 100 等份。已知這支溫度計的液柱每升高 1 °C 伸長 0.18 cm，冰點時液柱由玻璃泡頂量起長 2.0 cm。',
    r'A student calibrates an unmarked thermometer on a high mountain, where water boils at 92 °C. He correctly marks "0 °C" in pure melting ice, then marks the column position in the steam above the boiling water as "100 °C". The interval between the marks is divided into 100 equal parts. The column of this thermometer lengthens by 0.18 cm per °C rise, and at the ice point the column is 2.0 cm long measured from the top of the bulb.',
    [P(2, 3, r'解釋為何他的「100 °C」記號低於正確位置。', r'Explain why his "100 °C" mark is lower than the correct position.',
       r'高山上氣壓低於標準大氣壓，水在 92 °C（低於 100 °C）便沸騰 \quad 1\\蒸汽溫度較低，液柱較短，所以記號低於正確的 100 °C 位置 \quad 1',
       r'On the mountain the pressure is below standard atmospheric pressure, so water boils at 92 °C (below 100 °C) \quad 1\\The steam is cooler, the column is shorter, so the mark is below the correct 100 °C position \quad 1', '1+1'),
     P(3, 4, r'他回到海平面，用這支溫度計量度一杯水，讀數為「50 °C」。求水的實際溫度。', r'Back at sea level, he uses this thermometer to measure a cup of water and it reads "50 °C". Find the actual temperature of the water.',
       r'「100 °C」記號處 $L=2.0+92\times0.18=%s$ cm \quad 1M\\讀「50 °C」時 $L=2.0+0.5\times%s=%s$ cm \quad 1M\\實際溫度 $=\dfrac{%s-2.0}{0.18}=%s$ °C \quad 1A' % (dp(mark100, 2), dp(mark100 - a0, 2), dp(Lr, 2), dp(Lr, 2), sf(tt, 3)),
       r'At the "100 °C" mark, $L=2.0+92\times0.18=%s$ cm \quad 1M\\At a reading of "50 °C", $L=2.0+0.5\times%s=%s$ cm \quad 1M\\Actual temperature $=\dfrac{%s-2.0}{0.18}=%s$ °C \quad 1A' % (dp(mark100, 2), dp(mark100 - a0, 2), dp(Lr, 2), dp(Lr, 2), sf(tt, 3)), '1M+1M+1A'),
     P(1, 2, r'建議他在山上可以怎樣改善定標方法。', r'Suggest how he could improve the calibration on the mountain.',
       r'把蒸汽中的液柱位置刻作 92 °C（而不是 100 °C），再按比例刻其他刻度；或用一支準確的溫度計作比較 \quad 1',
       r'Mark the column position in the steam as 92 °C (not 100 °C) and mark the other divisions in proportion; or compare with an accurate thermometer \quad 1', '1')]))
assert sf(tt, 3) == '46.0'

# FS8 中：焗爐的電阻線
r0, r1, r = 20.0, 27.8, 45.0
th = lin(r0, r1, r)
Q.append(sq(2,
    r'一名學生用一個金屬線圈製作電阻溫度計，用來量度焗爐內的溫度。下圖顯示他量度線圈在冰點時電阻的裝置，所得電阻為 20.0 $\Omega$。他在汽點量得電阻為 27.8 $\Omega$。',
    r'A student makes a resistance thermometer from a metal coil to measure the temperature inside an oven. The figure shows the set-up used to measure the resistance of the coil at the ice point; the resistance obtained is 20.0 $\Omega$. At the steam point he obtains 27.8 $\Omega$.',
    [P(2, 3, r'在圖中的裝置，為何要使用純冰，並等電阻表讀數穩定才記錄？', r'In the set-up shown, why must pure ice be used, and why must he wait until the ohmmeter reading is steady before recording it?',
       r'純冰才在 0 °C 熔化（含雜質的冰熔點較低） \quad 1\\讀數穩定表示線圈已與熔化中的冰達至熱平衡 \quad 1',
       r'Only pure ice melts at 0 °C (impure ice melts at a lower temperature) \quad 1\\A steady reading shows that the coil has reached thermal equilibrium with the melting ice \quad 1', '1+1'),
     P(2, 3, r'在焗爐內，線圈的電阻為 45.0 $\Omega$。假設電阻隨溫度線性改變，求焗爐內的溫度。', r'In the oven, the resistance of the coil is 45.0 $\Omega$. Assuming the resistance varies linearly with temperature, find the temperature inside the oven.',
       r'$\theta=\dfrac{45.0-20.0}{27.8-20.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3), r'$\theta=\dfrac{45.0-20.0}{27.8-20.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3), '1M+1A'),
     P(2, 3, r'解釋為何 (b) 的答案可能不準確。', r'Explain why the answer to (b) may be inaccurate.',
       r'線性關係只由 0 °C 及 100 °C 兩點得出 \quad 1\\焗爐溫度遠高於 100 °C，要把直線延伸到兩點以外很遠；若電阻在高溫時並非線性改變，誤差便會很大 \quad 1',
       r'The linear relation is based only on the two points 0 °C and 100 °C \quad 1\\The oven temperature is far above 100 °C, so the line is extended far beyond these points; if the resistance is not linear at high temperatures, the error can be large \quad 1', '1+1')],
    **figs(beaker, 'ice', therm=False)))

# FS9 易：溫度計尺寸圖
l0, d, up = 3.0, 15.0, 6.0
th = up / d * 100
dl = 15 * d / 100
Q.append(sq(1,
    r'下圖顯示一支溫度計。0 °C 記號在玻璃泡頂以上 3.0 cm，0 °C 與 100 °C 記號相距 15.0 cm。把溫度計放進一盆水中，液柱頂在 0 °C 記號以上 6.0 cm。',
    r'The figure shows a thermometer. The 0 °C mark is 3.0 cm above the top of the bulb, and the 0 °C and 100 °C marks are 15.0 cm apart. When the thermometer is put in a basin of water, the top of the column is 6.0 cm above the 0 °C mark.',
    [P(2, 3, r'求水溫。', r'Find the water temperature.',
       r'$\theta=\dfrac{6.0}{15.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th, 0), r'$\theta=\dfrac{6.0}{15.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th, 0), '1M+1A'),
     P(2, 3, r'水溫再上升 15 °C，液柱再伸長多少？', r'The water temperature rises by a further 15 °C. By how much more does the column lengthen?',
       r'每 1 °C：$\dfrac{15.0}{100}=0.15$ cm \quad 1M\\$15\times0.15=%s$ cm \quad 1A' % sf(dl, 3), r'Per 1 °C: $\dfrac{15.0}{100}=0.15$ cm \quad 1M\\$15\times0.15=%s$ cm \quad 1A' % sf(dl, 3), '1M+1A')],
    **figs(thermo, 0.15 + 0.75 * 0.4, marks=[(0.15, '0 °C'), (0.9, '100 °C')], dims=[(None, 0.15, '3.0 cm'), (0.15, 0.45, '6.0 cm'), (0.15, 0.9, '15.0 cm')])))

# FS10 中：冰中讀數表
ts = [0, 1, 2, 3, 4, 5, 6]
Ls = ['5.6', '4.1', '3.4', '3.2', '3.2', '3.2', '3.2']
a0, a1, x = 3.2, 19.2, 7.0
th = lin(a0, a1, x)
thw = lin(4.1, a1, x)
Q.append(sq(2,
    r'一名學生把一支由室溫開始的未有刻度溫度計放進熔化中的純冰中，每分鐘記錄一次液柱長度 $L$（由玻璃泡頂量起），結果如下表。他其後在汽點量得 $L=19.2$ cm。',
    r'A student puts an unmarked thermometer, initially at room temperature, into pure melting ice and records the column length $L$ (measured from the top of the bulb) every minute. The results are shown in the table. Later he obtains $L=19.2$ cm at the steam point.',
    [P(2, 3, r'冰點時的液柱長度 $L_0$ 是多少？解釋你的選擇。', r'What is the column length $L_0$ at the ice point? Explain your choice.',
       r'$L_0=3.2$ cm \quad 1\\由第 3 分鐘起 $L$ 不再改變，表示溫度計已與熔化中的冰達至熱平衡 \quad 1',
       r'$L_0=3.2$ cm \quad 1\\From the 3rd minute $L$ stops changing, showing that the thermometer has reached thermal equilibrium with the melting ice \quad 1', '1+1'),
     P(2, 3, r'把溫度計放進一杯飲品中，$L=7.0$ cm。求飲品的溫度。', r'The thermometer is put into a drink and $L=7.0$ cm. Find the temperature of the drink.',
       r'$\theta=\dfrac{7.0-3.2}{19.2-3.2}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3), r'$\theta=\dfrac{7.0-3.2}{19.2-3.2}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3), '1M+1A'),
     P(2, 3, r'若他錯誤地以第 1 分鐘的讀數作為 $L_0$，(b) 中求得的溫度會是多少？這結果偏高還是偏低？', r'If he wrongly took the reading at the 1st minute as $L_0$, what temperature would he obtain in (b)? Is this too high or too low?',
       r'$\theta=\dfrac{7.0-4.1}{19.2-4.1}\times100=%s$ °C \quad 1A\\偏低 \quad 1' % sf(thw, 3),
       r'$\theta=\dfrac{7.0-4.1}{19.2-4.1}\times100=%s$ °C \quad 1A\\Too low \quad 1' % sf(thw, 3), '1A+1')],
    **figs(table, [({'zh': '時間 / min', 'en': 'time / min'}, [str(t) for t in ts]), ('$L$ / cm', Ls)], cw=1.05, hw=2.3)))

# FS11 易：自訂 N 溫標
n0, n1 = 10, 90
nv = n0 + (n1 - n0) * 40 / 100
tq = (2 - n0) / (n1 - n0) * 100
Q.append(sq(1,
    r'一支溫度計刻有自訂的 N 溫標：在冰點讀 10 N，在汽點讀 90 N，兩點之間刻度均勻。',
    r'A thermometer is marked with a home-made N scale. It reads 10 N at the ice point and 90 N at the steam point, with uniform divisions in between.',
    [P(2, 3, r'溫度為 40 °C 時，讀數是多少 N？', r'What is the reading in N when the temperature is 40 °C?',
       r'$10+\dfrac{40}{100}\times(90-10)$ \quad 1M\\$=%s$ N \quad 1A' % dp(nv, 0), r'$10+\dfrac{40}{100}\times(90-10)$ \quad 1M\\$=%s$ N \quad 1A' % dp(nv, 0), '1M+1A'),
     P(1, 2, r'溫度上升 25 °C，N 溫標的讀數改變多少？', r'When the temperature rises by 25 °C, by how much does the reading on the N scale change?',
       r'$25\times\dfrac{80}{100}=20$ N \quad 1A', r'$25\times\dfrac{80}{100}=20$ N \quad 1A', '1A'),
     P(2, 3, r'某時讀數為 2 N。求該溫度（以 °C 表示）。', r'At a certain moment the reading is 2 N. Find the temperature in °C.',
       r'$\theta=\dfrac{2-10}{90-10}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(tq, 0), r'$\theta=\dfrac{2-10}{90-10}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(tq, 0), '1M+1A')]))

# FS12 難：直尺有磨損
off = 0.5
t0, t1_, tl = 2.2, 20.2, 11.2
th_r = lin(t0 + off, t1_ + off, tl + off)
th_t = lin(t0, t1_, tl)
th_m = lin(t0, t1_, tl + off)
Q.append(sq(3,
    r'一名學生用一把一端磨損了的直尺量度液柱長度，每個讀數都比真實長度大 0.5 cm。他量得冰點、汽點及一杯水中的液柱長度分別為 2.7 cm、20.7 cm 及 11.7 cm。',
    r'A student uses a rule with a worn end to measure the column length of a thermometer, so every reading is 0.5 cm larger than the true length. He obtains column lengths of 2.7 cm, 20.7 cm and 11.7 cm at the ice point, at the steam point and in a cup of water respectively.',
    [P(2, 3, r'用他的讀數求水溫。', r'Use his readings to find the water temperature.',
       r'$\theta=\dfrac{11.7-2.7}{20.7-2.7}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th_r, 0), r'$\theta=\dfrac{11.7-2.7}{20.7-2.7}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th_r, 0), '1M+1A'),
     P(2, 3, r'用真實長度再計算一次，並解釋為何兩個答案相同。', r'Repeat the calculation using the true lengths, and explain why the two answers are the same.',
       r'$\dfrac{11.2-2.2}{20.2-2.2}\times100=%s$ °C \quad 1A\\算式只用長度差，三個讀數同樣多出 0.5 cm，相減時抵消 \quad 1' % dp(th_t, 0),
       r'$\dfrac{11.2-2.2}{20.2-2.2}\times100=%s$ °C \quad 1A\\The equation uses only differences in length; the extra 0.5 cm in all three readings cancels on subtraction \quad 1' % dp(th_t, 0), '1A+1'),
     P(2, 3, r'若他用一把準確的直尺量得冰點及汽點的長度，但用磨損了的直尺量度水中的液柱，求得的水溫是多少？', r'If he measured the lengths at the ice point and the steam point with an accurate rule, but used the worn rule for the column in the water, what water temperature would he obtain?',
       r'$\theta=\dfrac{11.7-2.2}{20.2-2.2}\times100$ \quad 1M\\$=%s$ °C（偏高） \quad 1A' % sf(th_m, 3),
       r'$\theta=\dfrac{11.7-2.2}{20.2-2.2}\times100$ \quad 1M\\$=%s$ °C (too high) \quad 1A' % sf(th_m, 3), '1M+1A')]))

# FS13 中：電阻溫度計定標（冰）
r0, r1, r = 52.0, 72.8, 60.3
th = lin(r0, r1, r)
Q.append(sq(2,
    r'一名學生用下圖的裝置為一個金屬線圈電阻溫度計定標。線圈在熔化中的純冰中的電阻為 52.0 $\Omega$，在汽點的電阻為 72.8 $\Omega$。',
    r'A student uses the set-up shown to calibrate a metal-coil resistance thermometer. The resistance of the coil is 52.0 $\Omega$ in pure melting ice and 72.8 $\Omega$ at the steam point.',
    [P(2, 3, r'描述他應怎樣量度線圈在汽點時的電阻。', r'Describe how he should measure the resistance of the coil at the steam point.',
       r'把線圈放在標準大氣壓下純水沸騰時的蒸汽中 \quad 1\\待電阻表讀數穩定才記錄 \quad 1',
       r'Place the coil in the steam above pure water boiling at standard atmospheric pressure \quad 1\\Record the ohmmeter reading only when it is steady \quad 1', '1+1'),
     P(2, 3, r'線圈放在一杯溫水中，電阻為 60.3 $\Omega$。求水溫。', r'The coil is placed in a cup of warm water and its resistance is 60.3 $\Omega$. Find the water temperature.',
       r'$\theta=\dfrac{60.3-52.0}{72.8-52.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3), r'$\theta=\dfrac{60.3-52.0}{72.8-52.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3), '1M+1A'),
     P(1, 2, r'放在同一杯水中的溫度計讀數為 41 °C。提出一個原因，解釋為何兩個結果不同。', r'The thermometer in the same cup of water reads 41 °C. Suggest one reason why the two results differ.',
       r'線圈的電阻並非準確地隨溫度線性改變／線圈未與水達至熱平衡（任何一項） \quad 1',
       r'The resistance of the coil does not vary exactly linearly with temperature / the coil has not reached thermal equilibrium with the water (any one) \quad 1', '1')],
    **figs(beaker, 'ice')))

# FS14 易：刻度距離
d = 18.0
dd = d * 0.5
th2 = 100 - 2.7 / d * 100
Q.append(sq(1,
    r'下圖顯示一支溫度計，它的 0 °C 與 100 °C 記號相距 18.0 cm，刻度均勻。',
    r'The figure shows a thermometer whose 0 °C and 100 °C marks are 18.0 cm apart, with uniform divisions.',
    [P(2, 3, r'求 25 °C 記號與 75 °C 記號之間的距離。', r'Find the distance between the 25 °C mark and the 75 °C mark.',
       r'$\dfrac{75-25}{100}\times18.0$ \quad 1M\\$=%s$ cm \quad 1A' % dp(dd, 1), r'$\dfrac{75-25}{100}\times18.0$ \quad 1M\\$=%s$ cm \quad 1A' % dp(dd, 1), '1M+1A'),
     P(2, 3, r'某時液柱頂在 100 °C 記號以下 2.7 cm。求溫度。', r'At a certain moment the top of the column is 2.7 cm below the 100 °C mark. Find the temperature.',
       r'$100-\dfrac{2.7}{18.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th2, 0), r'$100-\dfrac{2.7}{18.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % dp(th2, 0), '1M+1A')],
    **figs(thermo, 0.1 + 0.8 * th2 / 100, marks=[(0.1, '0 °C'), (0.9, '100 °C')], dims=[(0.1, 0.9, '18.0 cm')])))

# FS15 難：設計量程
tot = 24.0
per = tot / 120
L0b = 3.5
mk = L0b - 10 * per
Lf = L0b - 15 * per
Q.append(sq(3,
    r'一名學生要製作一支量程由 $-10$ °C 至 110 °C 的溫度計，毛細管管徑均勻。$-10$ °C 記號與 110 °C 記號相距 24.0 cm。在冰點時，液柱由玻璃泡頂量起長 3.5 cm。',
    r'A student wants to make a thermometer with a range from $-10$ °C to 110 °C, using a capillary tube of uniform bore. The $-10$ °C and 110 °C marks are 24.0 cm apart. At the ice point the column is 3.5 cm long, measured from the top of the bulb.',
    [P(1, 2, r'溫度每改變 1 °C，液柱長度改變多少？', r'By how much does the column length change for each 1 °C change in temperature?',
       r'$\dfrac{24.0}{110-(-10)}=%s$ cm \quad 1A' % dp(per, 2), r'$\dfrac{24.0}{110-(-10)}=%s$ cm \quad 1A' % dp(per, 2), '1A'),
     P(2, 3, r'$-10$ °C 記號及 100 °C 記號分別在玻璃泡頂以上多遠？', r'How far above the top of the bulb are the $-10$ °C mark and the 100 °C mark respectively?',
       r'$-10$ °C：$3.5-10\times0.20=%s$ cm \quad 1A\\100 °C：$3.5+100\times0.20=%s$ cm \quad 1A' % (dp(mk, 1), dp(L0b + 100 * per, 1)),
       r'$-10$ °C: $3.5-10\times0.20=%s$ cm \quad 1A\\100 °C: $3.5+100\times0.20=%s$ cm \quad 1A' % (dp(mk, 1), dp(L0b + 100 * per, 1)), '1A+1A'),
     P(2, 3, r'他把溫度計放進 $-15$ °C 的冷凍格中。這時液柱長度是多少？他能否讀出溫度？解釋你的答案。', r'He puts the thermometer into a freezer compartment at $-15$ °C. What is the column length then? Can he read the temperature? Explain your answer.',
       r'$L=3.5-15\times0.20=%s$ cm \quad 1A\\液柱頂低於 $-10$ °C 記號（%s cm），超出量程，不能讀數 \quad 1' % (dp(Lf, 1), dp(mk, 1)),
       r'$L=3.5-15\times0.20=%s$ cm \quad 1A\\The top of the column is below the $-10$ °C mark (%s cm), outside the range, so it cannot be read \quad 1' % (dp(Lf, 1), dp(mk, 1)), '1A+1')]))

# =====================================================================
# 課題 fix：短計算
# =====================================================================
a0, a1, x = 1.2, 16.2, 10.2
th = lin(a0, a1, x)
Q.append(s(1, 2, 3,
    r'一支液柱溫度計在冰點及汽點時的液柱長度分別為 1.2 cm 及 16.2 cm。把它放在一個魚缸的水中，液柱長 10.2 cm。求魚缸的水溫。',
    r'The liquid column of a thermometer is 1.2 cm long at the ice point and 16.2 cm long at the steam point. When it is placed in the water of a fish tank, the column is 10.2 cm long. Find the water temperature in the fish tank.',
    r'$\theta=\dfrac{10.2-1.2}{16.2-1.2}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3),
    r'$\theta=\dfrac{10.2-1.2}{16.2-1.2}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3)))

r0, r1 = 100.0, 139.0
r = inv(r0, r1, -20)
Q.append(s(1, 2, 3,
    r'一個鉑電阻溫度計在冰點及汽點時的電阻分別為 100.0 $\Omega$ 及 139.0 $\Omega$。假設電阻隨溫度線性改變，求它在 $-20$ °C 時的電阻。',
    r'A platinum resistance thermometer has resistances of 100.0 $\Omega$ and 139.0 $\Omega$ at the ice point and the steam point respectively. Assuming the resistance varies linearly with temperature, find its resistance at $-20$ °C.',
    r'$R=100.0+\dfrac{-20}{100}\times(139.0-100.0)$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % sf(r, 3),
    r'$R=100.0+\dfrac{-20}{100}\times(139.0-100.0)$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % sf(r, 3)))

p0, p1, p = 72.0, 98.4, 86.5
th = lin(p0, p1, p)
Q.append(s(1, 2, 3,
    r'一個定容氣體溫度計在冰點及汽點時，氣體壓強分別為 %s kPa 及 %s kPa。量度一盆溫水時壓強為 %s kPa。假設壓強隨溫度線性改變，求水溫。' % (dp(p0), dp(p1), dp(p)),
    r'For a constant-volume gas thermometer, the gas pressure is %s kPa at the ice point and %s kPa at the steam point. When it measures a basin of warm water, the pressure is %s kPa. Assuming the pressure varies linearly with temperature, find the water temperature.' % (dp(p0), dp(p1), dp(p)),
    r'$\theta=\dfrac{%s-%s}{%s-%s}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(p), dp(p0), dp(p1), dp(p0), sf(th, 3)),
    r'$\theta=\dfrac{%s-%s}{%s-%s}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(p), dp(p0), dp(p1), dp(p0), sf(th, 3))))

a0, a1 = 3.6, 21.6
x = inv(a0, a1, -15)
Q.append(s(2, 2, 3,
    r'一支液柱溫度計在冰點及汽點時的液柱長度分別為 3.6 cm 及 21.6 cm。求它在 $-15$ °C 時的液柱長度。',
    r'The liquid column of a thermometer is 3.6 cm long at the ice point and 21.6 cm long at the steam point. Find the column length at $-15$ °C.',
    r'每 1 °C：$\dfrac{21.6-3.6}{100}=0.18$ cm \quad 1M\\$L=3.6-15\times0.18=%s$ cm \quad 1A' % dp(x, 2),
    r'Per 1 °C: $\dfrac{21.6-3.6}{100}=0.18$ cm \quad 1M\\$L=3.6-15\times0.18=%s$ cm \quad 1A' % dp(x, 2)))

r0, r1, r = 4.20, 0.60, 3.12
th = lin(r0, r1, r)
Q.append(s(2, 2, 3,
    r'一個熱敏電阻器在冰點時電阻為 4.20 k$\Omega$，在汽點時為 0.60 k$\Omega$。假設電阻隨溫度線性改變，當電阻為 3.12 k$\Omega$ 時溫度是多少？',
    r'A thermistor has a resistance of 4.20 k$\Omega$ at the ice point and 0.60 k$\Omega$ at the steam point. Assuming the resistance varies linearly with temperature, what is the temperature when the resistance is 3.12 k$\Omega$?',
    r'$\theta=\dfrac{3.12-4.20}{0.60-4.20}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3),
    r'$\theta=\dfrac{3.12-4.20}{0.60-4.20}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(th, 3)))

th = 100 - 5.4 / 18.0 * 100
Q.append(s(2, 2, 3,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 18.0 cm，刻度均勻。把它放進一個熱水瓶的水中，液柱頂在 100 °C 記號以下 5.4 cm。求水溫。',
    r'On a thermometer with uniform divisions, the 0 °C and 100 °C marks are 18.0 cm apart. When it is put into the water in a vacuum flask, the top of the column is 5.4 cm below the 100 °C mark. Find the water temperature.',
    r'$5.4$ cm 相當於 $\dfrac{5.4}{18.0}\times100=30$ °C \quad 1M\\$\theta=100-30=%s$ °C \quad 1A' % dp(th, 0),
    r'$5.4$ cm corresponds to $\dfrac{5.4}{18.0}\times100=30$ °C \quad 1M\\$\theta=100-30=%s$ °C \quad 1A' % dp(th, 0)))

k, a0 = 0.24, 2.0
a1 = a0 + 100 * k
th = (14.0 - a0) / k
Q.append(s(2, 3, 4,
    r'一支溫度計的液柱在冰點時長 2.0 cm，溫度每上升 1 °C 液柱伸長 0.24 cm。(i) 求汽點時的液柱長度。(ii) 液柱長 14.0 cm 時，溫度是多少？',
    r'The column of a thermometer is 2.0 cm long at the ice point and lengthens by 0.24 cm for each 1 °C rise in temperature. (i) Find the column length at the steam point. (ii) What is the temperature when the column is 14.0 cm long?',
    r'(i) $L_{100}=2.0+100\times0.24=%s$ cm \quad 1A\\(ii) $\theta=\dfrac{14.0-2.0}{0.24}$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(a1, 1), dp(th, 0)),
    r'(i) $L_{100}=2.0+100\times0.24=%s$ cm \quad 1A\\(ii) $\theta=\dfrac{14.0-2.0}{0.24}$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(a1, 1), dp(th, 0))))

a0, a1 = 1.0, 21.0
dl = (a1 - a0) * (80 - 35) / 100
Q.append(s(1, 2, 3,
    r'一支溫度計在冰點及汽點時的液柱長度分別為 1.0 cm 及 21.0 cm。一杯水由 80 °C 冷卻至 35 °C，溫度計的液柱縮短了多少？',
    r'The column of a thermometer is 1.0 cm long at the ice point and 21.0 cm long at the steam point. A cup of water cools from 80 °C to 35 °C. By how much does the column of the thermometer shorten?',
    r'每 1 °C：$\dfrac{21.0-1.0}{100}=0.20$ cm \quad 1M\\縮短 $45\times0.20=%s$ cm \quad 1A' % dp(dl, 1),
    r'Per 1 °C: $\dfrac{21.0-1.0}{100}=0.20$ cm \quad 1M\\Shortens by $45\times0.20=%s$ cm \quad 1A' % dp(dl, 1)))

k, a0, a1 = 0.18, 2.0, 20.0
mk = a0 - 6 * k
Lt = a0 + 30 * k
rd = lin(mk, a1, Lt)
Q.append(s(3, 3, 4,
    r'一支溫度計正確的 $L_0=2.0$ cm、$L_{100}=20.0$ cm。一名學生錯誤地在 $-6$ °C 的鹽水冰中刻下「0 °C」記號，「100 °C」記號則正確，兩記號之間均分為 100 等份。用這支溫度計量度實際為 30 °C 的水，讀數是多少？',
    r'For a thermometer the correct values are $L_0=2.0$ cm and $L_{100}=20.0$ cm. A student wrongly marks "0 °C" in salty ice at $-6$ °C, while the "100 °C" mark is correct. The interval between the marks is divided into 100 equal parts. What is the reading when this thermometer measures water at an actual 30 °C?',
    r'每 1 °C 為 0.18 cm；「0 °C」記號在 $L=2.0-6\times0.18=%s$ cm；30 °C 時 $L=2.0+30\times0.18=%s$ cm \quad 1M\\讀數 $=\dfrac{%s-%s}{20.0-%s}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(mk, 2), dp(Lt, 1), dp(Lt, 1), dp(mk, 2), dp(mk, 2), sf(rd, 3)),
    r'0.18 cm per °C; the "0 °C" mark is at $L=2.0-6\times0.18=%s$ cm; at 30 °C, $L=2.0+30\times0.18=%s$ cm \quad 1M\\Reading $=\dfrac{%s-%s}{20.0-%s}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(mk, 2), dp(Lt, 1), dp(Lt, 1), dp(mk, 2), dp(mk, 2), sf(rd, 3))))

a0, a1, top = 4.5, 19.5, 21.0
k = (a1 - a0) / 100
tmax = (top - a0) / k
tmin = (0 - a0) / k
assert abs(tmax - 110) < 1e-9 and abs(tmin + 30) < 1e-9
Q.append(s(3, 3, 4,
    r'一支溫度計在冰點及汽點時的液柱長度（由玻璃泡頂量起）分別為 %s cm 及 %s cm。毛細管頂在玻璃泡頂以上 %s cm。假設液柱長度隨溫度線性改變，求這支溫度計理論上可量度的最高及最低溫度。' % (dp(a0), dp(a1), dp(top)),
    r'The column lengths of a thermometer (measured from the top of the bulb) are %s cm at the ice point and %s cm at the steam point. The top of the capillary tube is %s cm above the top of the bulb. Assuming the length varies linearly with temperature, find the highest and lowest temperatures that this thermometer can measure in theory.' % (dp(a0), dp(a1), dp(top)),
    r'每 1 °C 為 %s cm \quad 1M\\最高：$\dfrac{%s-%s}{%s}=%s$ °C \quad 1A\\最低（液柱退至泡頂，$L=0$）：$\dfrac{0-%s}{%s}=%s$ °C \quad 1A' % (dp(k, 2), dp(top), dp(a0), dp(k, 2), dp(tmax, 0), dp(a0), dp(k, 2), dp(tmin, 0)),
    r'%s cm per °C \quad 1M\\Highest: $\dfrac{%s-%s}{%s}=%s$ °C \quad 1A\\Lowest (column back to the top of the bulb, $L=0$): $\dfrac{0-%s}{%s}=%s$ °C \quad 1A' % (dp(k, 2), dp(top), dp(a0), dp(k, 2), dp(tmax, 0), dp(a0), dp(k, 2), dp(tmin, 0))))

# =====================================================================
# 課題 graph：測溫性質線圖 —— MC
# =====================================================================
T = 'graph'
TH = r'$\theta$ / °C'
LC = r'$L$ / cm'
RO = r'$R$ / $\Omega$'
TX = (0, 100, 5, 20)


def lfun(a0, a1):
    return lambda t: a0 + (a1 - a0) * t / 100


# G1 易：讀 L
f = lfun(4, 16)
Q.append(mc(1,
    r'下圖顯示一支液柱溫度計的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。在 50 °C 時液柱長多少？',
    r'The graph shows how the column length $L$ of a liquid-in-glass thermometer varies with temperature $\theta$. How long is the column at 50 °C?',
    dp(f(50), 1) + ' cm', ['8.0 cm', '6.0 cm', '12.0 cm'], 'B',
    r'由線圖：$L=4.0+\dfrac{50}{100}\times(16.0-4.0)=%s$ cm。A：$\dfrac{1}{2}L_{100}$；C：只計伸長量 $\dfrac{1}{2}\times12.0$，漏了截距；D：讀錯格數。' % dp(f(50), 1),
    r'From the graph: $L=4.0+\dfrac{50}{100}\times(16.0-4.0)=%s$ cm. A: $\frac{1}{2}L_{100}$; C: only the extension $\frac{1}{2}\times12.0$, intercept omitted; D: squares miscounted.' % dp(f(50), 1),
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, lines=[(0, 4, 100, 16)])))

# G2 易：斜率
Q.append(mc(1,
    r'下圖顯示一支溫度計的液柱長度 $L$ 與溫度 $\theta$ 的關係。線圖的斜率是多少？',
    r'The graph shows the relationship between the column length $L$ of a thermometer and the temperature $\theta$. What is the slope of the graph?',
    r'0.12 cm °C$^{-1}$', [r'0.14 cm °C$^{-1}$', r'8.3 cm °C$^{-1}$', r'0.012 cm °C$^{-1}$'], 'C',
    r'斜率 $=\dfrac{14.0-2.0}{100-0}=0.12$ cm °C$^{-1}$。A：以 $\dfrac{14.0}{100}$ 計算，漏了減截距；B：把比例倒轉；D：小數點錯。',
    r'Slope $=\dfrac{14.0-2.0}{100-0}=0.12$ cm °C$^{-1}$. A: $\dfrac{14.0}{100}$ used, intercept not subtracted; B: ratio inverted; D: decimal point error.',
    **figs(graph, TX, (0, 16, 1, 2), TH, LC, lines=[(0, 2, 100, 14)])))

# G3 易：由 R 讀 θ（縱軸不由零開始）
Q.append(mc(1,
    r'下圖顯示一個電阻溫度計的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。當 $R=125$ $\Omega$ 時，溫度是多少？',
    r'The graph shows how the resistance $R$ of a resistance thermometer varies with temperature $\theta$. What is the temperature when $R=125$ $\Omega$?',
    '50 °C', ['89 °C', '63 °C', '15 °C'], 'C',
    r'線圖：$R_0=110$ $\Omega$、$R_{100}=140$ $\Omega$，$\theta=\dfrac{125-110}{140-110}\times100=50$ °C。A：以 $\dfrac{R}{R_{100}}$ 計算；B：誤把縱軸起點 100 $\Omega$ 當作 $R_0$；D：把電阻差 15 $\Omega$ 當作溫度。',
    r'From the graph: $R_0=110$ $\Omega$, $R_{100}=140$ $\Omega$, $\theta=\dfrac{125-110}{140-110}\times100=50$ °C. A: $\dfrac{R}{R_{100}}$ used; B: the start of the vertical axis (100 $\Omega$) wrongly taken as $R_0$; D: the resistance difference 15 $\Omega$ taken as the temperature.',
    **figs(graph, TX, (100, 150, 2.5, 10), TH, RO, lines=[(0, 110, 100, 140)])))

# G4 中：斜率（縱軸由 80 開始）
Q.append(mc(2,
    r'下圖顯示一條金屬線的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。溫度每上升 1 °C，電阻增加多少？',
    r'The graph shows how the resistance $R$ of a metal wire varies with temperature $\theta$. By how much does the resistance increase for each 1 °C rise in temperature?',
    r'0.40 $\Omega$', [r'1.30 $\Omega$', r'0.50 $\Omega$', r'0.90 $\Omega$'], 'D',
    r'斜率 $=\dfrac{130-90}{100}=0.40$ $\Omega$ °C$^{-1}$。A：$\dfrac{R_{100}}{100}$；B：誤以縱軸起點 80 $\Omega$ 作 $R_0$；C：$\dfrac{R_0}{100}$。',
    r'Slope $=\dfrac{130-90}{100}=0.40$ $\Omega$ °C$^{-1}$. A: $\dfrac{R_{100}}{100}$; B: the axis start 80 $\Omega$ wrongly taken as $R_0$; C: $\dfrac{R_0}{100}$.',
    **figs(graph, TX, (80, 140, 2.5, 10), TH, RO, lines=[(0, 90, 100, 130)])))

# G5 中：外推求 L0
Q.append(mc(2,
    r'一名學生只在 20 °C 至 80 °C 之間量度一支溫度計的液柱長度 $L$，結果畫成下圖的直線。冰點時的液柱長度是多少？',
    r'A student measures the column length $L$ of a thermometer only between 20 °C and 80 °C, and the results give the straight line in the graph. What is the column length at the ice point?',
    '4.0 cm', ['6.0 cm', '0 cm', '5.0 cm'], 'A',
    r'斜率 $=\dfrac{12.0-6.0}{80-20}=0.10$ cm °C$^{-1}$，把直線延伸至 $\theta=0$：$L_0=6.0-20\times0.10=4.0$ cm。B：誤把線的起點當作冰點；C：誤以為直線通過原點；D：只延伸了一半。',
    r'Slope $=\dfrac{12.0-6.0}{80-20}=0.10$ cm °C$^{-1}$. Extending the line to $\theta=0$: $L_0=6.0-20\times0.10=4.0$ cm. B: the start of the line taken as the ice point; C: line wrongly assumed to pass through the origin; D: extrapolated only half way.',
    **figs(graph, TX, (0, 16, 1, 2), TH, LC, lines=[(20, 6, 80, 12)])))

# G6 中：兩支溫度計伸長之比
PQ = dict(lines=[(0, 2, 100, 18), (0, 4, 100, 12)], notes=[(100, 18, 'P', 'right'), (100, 12, 'Q', 'right')])
Q.append(mc(2,
    r'下圖顯示兩支溫度計 P 和 Q 的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。溫度由 20 °C 升至 70 °C 時，P 的液柱伸長量與 Q 的液柱伸長量之比是多少？',
    r'The graph shows how the column lengths $L$ of two thermometers P and Q vary with temperature $\theta$. When the temperature rises from 20 °C to 70 °C, what is the ratio of the extension of P to that of Q?',
    '2.0', ['1.5', '0.50', '1.4'], 'B',
    r'P 的斜率 $=\dfrac{16}{100}=0.16$、Q 的斜率 $=\dfrac{8}{100}=0.08$ cm °C$^{-1}$；同一溫度改變，伸長之比 $=\dfrac{0.16}{0.08}=2.0$。A：以 $\dfrac{L_{100}}{L_{100}}=\dfrac{18}{12}$ 計算；C：比例倒轉；D：以 70 °C 時的長度比較（$\dfrac{13.2}{9.6}$）。',
    r'Slope of P $=\dfrac{16}{100}=0.16$, slope of Q $=\dfrac{8}{100}=0.08$ cm °C$^{-1}$. For the same temperature change, ratio of extensions $=\dfrac{0.16}{0.08}=2.0$. A: $\dfrac{18}{12}$ (lengths at 100 °C); C: ratio inverted; D: lengths at 70 °C compared ($\dfrac{13.2}{9.6}$).',
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, **PQ)))

# G7 難：非線性 R（凹）—— 線性定標讀數偏高
cR = lambda t: 100 + 0.5 * t - 0.002 * t * t
rd = (cR(50) - 100) / 30 * 100
CUR = [[(t, cR(t)) for t in range(0, 101, 5)]]
Q.append(mc(3,
    r'下圖的實線顯示一條金屬線的電阻 $R$ 實際上怎樣隨溫度 $\theta$ 改變，虛線連接冰點及汽點的兩點。用這條金屬線製成的溫度計只在冰點及汽點定標，並假設 $R$ 隨溫度線性改變。當實際溫度為 50 °C 時，溫度計的讀數約是多少？',
    r'In the graph, the solid curve shows how the resistance $R$ of a metal wire actually varies with temperature $\theta$, and the dashed line joins the points at the ice point and the steam point. A thermometer made from this wire is calibrated only at the ice point and the steam point, assuming that $R$ varies linearly with temperature. When the actual temperature is 50 °C, what is the approximate reading of the thermometer?',
    sf(rd, 2) + ' °C', ['33 °C', '50 °C', '86 °C'], 'C',
    r'由實線，50 °C 時 $R=%s$ $\Omega$；按線性定標，讀數 $=\dfrac{120-100}{130-100}\times100\approx%s$ °C（偏高）。A：$100-67$；B：誤以為無誤差；D：以 $\dfrac{120}{140}$（縱軸頂）計算。' % (dp(cR(50), 0), sf(rd, 2)),
    r'From the curve, $R=%s$ $\Omega$ at 50 °C. With linear calibration, reading $=\dfrac{120-100}{130-100}\times100\approx%s$ °C (too high). A: $100-67$; B: no error assumed; D: $\dfrac{120}{140}$ (top of axis) used.' % (dp(cR(50), 0), sf(rd, 2)),
    **figs(graph, TX, (100, 140, 2, 10), TH, RO, curves=CUR, dashed=[(0, 100, 100, 130)])))

# G8 難：熱敏電阻器曲線判斷
TRM = [(0, 12.0), (10, 9.0), (20, 6.8), (30, 5.2), (40, 4.0), (50, 3.2), (60, 2.6), (70, 2.1), (80, 1.7), (90, 1.4), (100, 1.2)]
RK = r'$R$ / k$\Omega$'
Q.append(mc(3,
    r'下圖顯示一個熱敏電阻器的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。下列哪些敘述正確？\\(1) 在 0 °C 至 20 °C 之間，溫度每改變 1 °C，電阻的改變比在 80 °C 至 100 °C 之間的大。\\(2) 若只在冰點及汽點定標，並假設電阻隨溫度線性改變，則在 0 °C 至 100 °C 之間讀數會高於實際溫度。\\(3) 由於電阻隨溫度上升而減小，這熱敏電阻器不能作溫度計。',
    r'The graph shows how the resistance $R$ of a thermistor varies with temperature $\theta$. Which of the following statements are correct?\\(1) Between 0 °C and 20 °C, the change in resistance per 1 °C change in temperature is greater than that between 80 °C and 100 °C.\\(2) If it is calibrated only at the ice point and the steam point, assuming the resistance varies linearly with temperature, the readings between 0 °C and 100 °C will be higher than the actual temperatures.\\(3) Since the resistance decreases as the temperature rises, the thermistor cannot be used as a thermometer.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 對：曲線在低溫時較陡。(2) 對：連接兩個固定點的直線在曲線之上；實際溫度下的電阻比直線上同一溫度的值小，在直線上對應較高溫度，所以讀數偏高。(3) 錯：電阻隨溫度連續單調改變便可作測溫性質。',
    r'(1) Correct: the curve is steeper at low temperatures. (2) Correct: the straight line joining the fixed points lies above the curve; the actual resistance is smaller than the line value at the same temperature, which corresponds to a higher temperature on the line, so the readings are too high. (3) Wrong: a resistance that changes continuously and monotonically with temperature can serve as a thermometric property.',
    **figs(graph, TX, (0, 14, 1, 2), TH, RK, curves=[TRM], dashed=[(0, 12, 100, 1.2)])))

# G9 中：斜率單位
Q.append(mc(2,
    r'下圖顯示一支溫度計的液柱長度 $L$ 隨溫度 $\theta$ 改變的情況。下列哪一項是線圖的斜率？',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $\theta$. Which of the following is the slope of the graph?',
    r'0.15 cm °C$^{-1}$', [r'0.18 cm °C$^{-1}$', r'0.15 °C cm$^{-1}$', r'6.7 cm °C$^{-1}$'], 'D',
    r'斜率 $=\dfrac{\Delta L}{\Delta\theta}=\dfrac{18.0-3.0}{100}=0.15$ cm °C$^{-1}$。A：漏了減截距；B：數值對但單位倒轉；C：$\dfrac{\Delta\theta}{\Delta L}$ 的數值配錯單位。',
    r'Slope $=\dfrac{\Delta L}{\Delta\theta}=\dfrac{18.0-3.0}{100}=0.15$ cm °C$^{-1}$. A: intercept not subtracted; B: right number but inverted unit; C: the value of $\dfrac{\Delta\theta}{\Delta L}$ with the wrong unit.',
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, lines=[(0, 3, 100, 18)])))

# G10 易：截距的意思
Q.append(mc(1,
    r'一支液柱溫度計的液柱長度 $L$ 對溫度 $\theta$（°C）的線圖是一條直線。線圖在縱軸（$L$ 軸）上的截距代表甚麼？',
    r'The graph of the column length $L$ of a liquid-in-glass thermometer against temperature $\theta$ (in °C) is a straight line. What does the intercept of the graph on the vertical ($L$) axis represent?',
    ('冰點時的液柱長度', 'the column length at the ice point'),
    [('汽點時的液柱長度', 'the column length at the steam point'),
     ('溫度每上升 1 °C 液柱的伸長', 'the extension of the column per 1 °C rise'),
     ('液柱長度為零時的溫度', 'the temperature at which the column length is zero')], 'A',
    r'縱軸截距是 $\theta=0$ °C 時的 $L$，即冰點時的液柱長度 $L_0$。C 是斜率；D 是橫軸截距。',
    r'The vertical intercept is $L$ at $\theta=0$ °C, i.e. the column length $L_0$ at the ice point. C is the slope; D is the horizontal intercept.'))

# G11 中：負溫度
Q.append(mc(2,
    r'下圖顯示一支酒精溫度計的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。當 $L=1.5$ cm 時，溫度是多少？',
    r'The graph shows how the column length $L$ of an alcohol thermometer varies with temperature $\theta$. What is the temperature when $L=1.5$ cm?',
    '−10 °C', ['10 °C', '−5 °C', '−15 °C'], 'C',
    r'斜率 $=\dfrac{18-0}{100-(-20)}=0.15$ cm °C$^{-1}$，$L_0=3.0$ cm。$\theta=\dfrac{1.5-3.0}{0.15}=-10$ °C。A：漏了負號；B：讀錯每格代表的溫度；D：把 $L=0$ 時的 $-20$ °C 再減。',
    r'Slope $=\dfrac{18-0}{100-(-20)}=0.15$ cm °C$^{-1}$ and $L_0=3.0$ cm. $\theta=\dfrac{1.5-3.0}{0.15}=-10$ °C. A: sign omitted; B: misread the value of each square; D: miscounted from $-20$ °C.',
    **figs(graph, (-20, 100, 5, 20), (0, 20, 1, 4), TH, LC, lines=[(-20, 0, 100, 18)])))

# G12 中：兩個已知點
Q.append(mc(2,
    r'一名學生用一支準確的溫度計，在 20 °C 及 70 °C 時量得某溫度計的液柱長度，並在下圖畫出 A、B 兩點及經過它們的直線。當 $L=10.4$ cm 時，溫度是多少？',
    r'Using an accurate thermometer, a student measures the column length of a thermometer at 20 °C and 70 °C, plotting points A and B and the straight line through them, as shown. What is the temperature when $L=10.4$ cm?',
    '40 °C', ['56 °C', '69 °C', '35 °C'], 'B',
    r'斜率 $=\dfrac{14.9-7.4}{70-20}=0.15$ cm °C$^{-1}$；$\theta=20+\dfrac{10.4-7.4}{0.15}=40$ °C。A：$\dfrac{10.4}{14.9}\times80$；C：誤以為直線通過原點（$\dfrac{10.4}{0.15}$）；D：只算 $20+\dfrac{3.0}{0.2}$。',
    r'Slope $=\dfrac{14.9-7.4}{70-20}=0.15$ cm °C$^{-1}$; $\theta=20+\dfrac{10.4-7.4}{0.15}=40$ °C. A: $\dfrac{10.4}{14.9}\times80$; C: line wrongly assumed to pass through the origin ($\dfrac{10.4}{0.15}$); D: $20+\dfrac{3.0}{0.2}$.',
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, lines=[(0, 4.4, 100, 19.4)], pts=[(20, 7.4, 'A (20, 7.4)', 'below right'), (70, 14.9, 'B (70, 14.9)', 'above left')])))

# G13 難：熱敏電阻器線性假設
rd13 = lin(12.0, 1.2, 9.0)
Q.append(mc(3,
    r'下圖顯示一個熱敏電阻器的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。把它放在冰箱的冷藏格內，電阻為 9.0 k$\Omega$。若只用冰點及汽點的電阻，並假設電阻隨溫度線性改變，求得的溫度是多少？',
    r'The graph shows how the resistance $R$ of a thermistor varies with temperature $\theta$. When placed in the refrigerator compartment of a fridge, its resistance is 9.0 k$\Omega$. If only the resistances at the ice point and the steam point are used, assuming the resistance varies linearly with temperature, what temperature is obtained?',
    sf(rd13, 2) + ' °C', ['10 °C', '75 °C', '72 °C'], 'D',
    r'由線圖 $R_0=12.0$ k$\Omega$、$R_{100}=1.2$ k$\Omega$：$\theta=\dfrac{9.0-12.0}{1.2-12.0}\times100\approx%s$ °C（實際只是 10 °C）。A：由曲線讀出的實際溫度；B：$\dfrac{9.0}{12.0}\times100$；C：$100-28$。' % sf(rd13, 2),
    r'From the graph $R_0=12.0$ k$\Omega$ and $R_{100}=1.2$ k$\Omega$: $\theta=\dfrac{9.0-12.0}{1.2-12.0}\times100\approx%s$ °C (the actual value is only 10 °C). A: the actual temperature read from the curve; B: $\dfrac{9.0}{12.0}\times100$; C: $100-28$.' % sf(rd13, 2),
    **figs(graph, TX, (0, 14, 1, 2), TH, RK, curves=[TRM])))

# G14 中：兩線相交
Q.append(mc(2,
    r'下圖顯示兩支溫度計 P 和 Q 的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。在甚麼溫度時，兩支溫度計的液柱長度相同？',
    r'The graph shows how the column lengths $L$ of two thermometers P and Q vary with temperature $\theta$. At what temperature are the column lengths of the two thermometers equal?',
    '25 °C', ['6.0 °C', '50 °C', '0 °C'], 'A',
    r'兩線相交於 $(25, 6.0)$：P：$2+0.16\theta$，Q：$4+0.08\theta$，$2+0.16\theta=4+0.08\theta\Rightarrow\theta=25$ °C。B：把交點的 $L$ 值當作溫度；C、D：讀錯軸。',
    r'The lines intersect at $(25, 6.0)$: P: $2+0.16\theta$, Q: $4+0.08\theta$; $2+0.16\theta=4+0.08\theta\Rightarrow\theta=25$ °C. B: the $L$ value at the intersection taken as the temperature; C, D: axis misread.',
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, **PQ)))

# G15 易：讀 R（銅線）
f = lfun(20, 28)
Q.append(mc(1,
    r'下圖顯示一條銅線的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。在 75 °C 時銅線的電阻是多少？',
    r'The graph shows how the resistance $R$ of a copper wire varies with temperature $\theta$. What is the resistance of the wire at 75 °C?',
    dp(f(75), 1) + r' $\Omega$', [r'21.0 $\Omega$', r'6.0 $\Omega$', r'27.5 $\Omega$'], 'A',
    r'$R=20.0+\dfrac{75}{100}\times(28.0-20.0)=%s$ $\Omega$。B：$0.75\times28.0$；C：只有增加量；D：斜率讀成 0.1 $\Omega$ °C$^{-1}$。' % dp(f(75), 1),
    r'$R=20.0+\dfrac{75}{100}\times(28.0-20.0)=%s$ $\Omega$. B: $0.75\times28.0$; C: the increase only; D: slope misread as 0.1 $\Omega$ °C$^{-1}$.' % dp(f(75), 1),
    **figs(graph, TX, (18, 30, 0.5, 2), TH, RO, lines=[(0, 20, 100, 28)], u=0.27)))

# G16 易：ΔL → Δθ
Q.append(mc(1,
    r'下圖顯示一支溫度計的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。一杯水加熱後，液柱伸長了 3.0 cm。水溫上升了多少？',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $\theta$. After a cup of water is heated, the column lengthens by 3.0 cm. By how much has the water temperature risen?',
    '15 °C', ['14 °C', '10 °C', '30 °C'], 'B',
    r'斜率 $=\dfrac{21-1}{100}=0.20$ cm °C$^{-1}$；溫度上升 $=\dfrac{3.0}{0.20}=15$ °C。A：$\dfrac{3.0}{21}\times100$；C：$\dfrac{3.0-1.0}{20}\times100$，多減了截距；D：斜率當作 0.10。',
    r'Slope $=\dfrac{21-1}{100}=0.20$ cm °C$^{-1}$; temperature rise $=\dfrac{3.0}{0.20}=15$ °C. A: $\dfrac{3.0}{21}\times100$; C: $\dfrac{3.0-1.0}{20}\times100$, intercept wrongly subtracted; D: slope taken as 0.10.',
    **figs(graph, TX, (0, 24, 1, 4), TH, LC, lines=[(0, 1, 100, 21)])))

# G17 中：外推 R100
Q.append(mc(2,
    r'下圖顯示一個電阻溫度計在 0 °C 至 60 °C 之間的電阻 $R$。假設電阻繼續隨溫度線性改變，在 100 °C 時電阻是多少？',
    r'The graph shows the resistance $R$ of a resistance thermometer between 0 °C and 60 °C. Assuming the resistance continues to vary linearly with temperature, what is the resistance at 100 °C?',
    r'60 $\Omega$', [r'52 $\Omega$', r'87 $\Omega$', r'64 $\Omega$'], 'D',
    r'斜率 $=\dfrac{52-40}{60}=0.20$ $\Omega$ °C$^{-1}$；$R_{100}=40+100\times0.20=60$ $\Omega$。A：直線的終點；B：$\dfrac{52}{60}\times100$；C：誤以為 60 °C 至 100 °C 的增加與 0 °C 至 60 °C 的相同（12 $\Omega$）。',
    r'Slope $=\dfrac{52-40}{60}=0.20$ $\Omega$ °C$^{-1}$; $R_{100}=40+100\times0.20=60$ $\Omega$. A: the end of the line; B: $\dfrac{52}{60}\times100$; C: increase from 60 °C to 100 °C wrongly taken to equal that from 0 °C to 60 °C (12 $\Omega$).',
    **figs(graph, TX, (30, 70, 2, 10), TH, RO, lines=[(0, 40, 60, 52)])))

# G18 中：橫軸以 K 表示
Q.append(mc(2,
    r'下圖顯示一支溫度計的液柱長度 $L$ 怎樣隨溫度 $T$（以開爾文表示）改變。在 50 °C 時液柱長多少？',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $T$ in kelvins. How long is the column at 50 °C?',
    '10.5 cm', ['7.5 cm', '9.0 cm', '15.6 cm'], 'D',
    r'50 °C $=323$ K。斜率 $=\dfrac{18.0-3.0}{373-273}=0.15$ cm K$^{-1}$，$L=3.0+(323-273)\times0.15=10.5$ cm。A：漏了 $L_0$；B：誤以為 $L\propto\theta$（$\frac{1}{2}\times18.0$）；C：誤以為 $L\propto T$（$\dfrac{323}{373}\times18.0$）。',
    r'50 °C $=323$ K. Slope $=\dfrac{18.0-3.0}{373-273}=0.15$ cm K$^{-1}$, $L=3.0+(323-273)\times0.15=10.5$ cm. A: $L_0$ omitted; B: $L\propto\theta$ wrongly assumed ($\frac{1}{2}\times18.0$); C: $L\propto T$ wrongly assumed ($\dfrac{323}{373}\times18.0$).',
    **figs(graph, (273, 373, 5, 20), (0, 20, 1, 4), r'$T$ / K', LC, lines=[(273, 3, 373, 18)])))

# G19 中：縱軸不由零開始
f = lfun(4, 14)
Q.append(mc(2,
    r'下圖顯示一支溫度計的液柱長度 $L$ 隨溫度 $\theta$ 改變的情況。注意縱軸不是由零開始。在 30 °C 時液柱長多少？',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $\theta$. Note that the vertical axis does not start from zero. How long is the column at 30 °C?',
    dp(f(30), 1) + ' cm', ['5.0 cm', '4.2 cm', '3.0 cm'], 'C',
    r'$L_0=4.0$ cm、$L_{100}=14.0$ cm：$L=4.0+0.30\times10.0=%s$ cm。A：由縱軸起點（2 cm）數格，當作由零開始；B：$0.30\times14.0$；D：只計伸長量。' % dp(f(30), 1),
    r'$L_0=4.0$ cm, $L_{100}=14.0$ cm: $L=4.0+0.30\times10.0=%s$ cm. A: squares counted from the start of the axis (2 cm) as if it were zero; B: $0.30\times14.0$; D: the extension only.' % dp(f(30), 1),
    **figs(graph, TX, (2, 16, 0.5, 2), TH, LC, lines=[(0, 4, 100, 14)], u=0.25)))

# G20 中：數據點與最佳擬合直線
DP = [(0, 2.0), (20, 5.1), (40, 7.9), (60, 12.0), (80, 14.1), (100, 17.0)]
Q.append(mc(2,
    r'一名學生量度一支溫度計在不同溫度 $\theta$ 時的液柱長度 $L$，把數據點畫在下圖，並畫出最佳擬合直線。下列哪些敘述正確？\\(1) 點 X 是異常數據。\\(2) 線圖的斜率約為 0.15 cm °C$^{-1}$。\\(3) 由線圖可知 $L$ 與 $\theta$ 成正比。',
    r'A student measures the column length $L$ of a thermometer at different temperatures $\theta$, plots the data points as shown and draws the best-fit straight line. Which of the following statements are correct?\\(1) Point X is an anomalous result.\\(2) The slope of the graph is about 0.15 cm °C$^{-1}$.\\(3) The graph shows that $L$ is directly proportional to $\theta$.',
    st('12'), [st('1'), st('2'), st('123')], 'B',
    r'(1) 對：X 明顯偏離直線（60 °C 時直線上 $L=11.0$ cm）。(2) 對：斜率 $=\dfrac{17.0-2.0}{100}=0.15$ cm °C$^{-1}$。(3) 錯：直線不經原點（$L_0=2.0$ cm），所以 $L$ 與 $\theta$ 只是線性關係，不是正比。',
    r'(1) Correct: X lies clearly off the line (the line gives $L=11.0$ cm at 60 °C). (2) Correct: slope $=\dfrac{17.0-2.0}{100}=0.15$ cm °C$^{-1}$. (3) Wrong: the line does not pass through the origin ($L_0=2.0$ cm), so $L$ varies linearly with, but is not directly proportional to, $\theta$.',
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, lines=[(0, 2, 100, 17)], pts=[(x, y, 'X' if x == 60 else '', 'above left') for x, y in DP])))

# G21 難：凸曲線 —— 讀數 50 °C 時實際溫度
cL = lambda t: 2 + 0.1 * t + 0.0008 * t * t
tt21 = (-0.1 + math.sqrt(0.01 + 4 * 0.0008 * 9)) / (2 * 0.0008)
Q.append(mc(3,
    r'一支溫度計的毛細管管徑不均勻。下圖的實線顯示它的液柱長度 $L$ 怎樣隨實際溫度 $\theta$ 改變，虛線連接冰點及汽點的兩點。溫度計的刻度是把冰點與汽點記號之間均分為 100 等份而成的。當溫度計讀數為 50 °C 時，實際溫度約是多少？',
    r'A thermometer has a capillary tube of non-uniform bore. In the graph, the solid curve shows how its column length $L$ varies with the actual temperature $\theta$, and the dashed line joins the points at the ice point and the steam point. The scale was made by dividing the interval between the ice-point and steam-point marks into 100 equal parts. When the thermometer reads 50 °C, what is the approximate actual temperature?',
    sf(tt21, 2) + ' °C', ['50 °C', '39 °C', '45 °C'], 'C',
    r'讀數 50 °C 表示 $L$ 在兩記號正中間：$L=2+0.5\times18=11$ cm。由實線，$L=11$ cm 時實際溫度約 %s °C，所以讀數偏低。A：誤以為無誤差；B：把方向弄反（這是實際 50 °C 時的讀數）；D：隨意取中間值。' % sf(tt21, 2),
    r'A reading of 50 °C means $L$ is midway between the marks: $L=2+0.5\times18=11$ cm. From the curve, $L=11$ cm at an actual temperature of about %s °C, so the reading is too low. A: no error assumed; B: the reverse case (the reading at an actual 50 °C); D: an arbitrary midway value.' % sf(tt21, 2),
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, curves=[[(t, cL(t)) for t in range(0, 101, 5)]], dashed=[(0, 2, 100, 20)])))

# G22 中：橫縱軸對調
Q.append(mc(2,
    r'下圖以溫度 $\theta$ 為縱軸、液柱長度 $L$ 為橫軸。當 $L=9.0$ cm 時，溫度是多少？',
    r'In the graph, temperature $\theta$ is plotted on the vertical axis and column length $L$ on the horizontal axis. What is the temperature when $L=9.0$ cm?',
    '35 °C', ['41 °C', '45 °C', '65 °C'], 'A',
    r'由線圖，$L$ 由 2.0 cm（0 °C）增至 22.0 cm（100 °C），$\theta=\dfrac{9.0-2.0}{22.0-2.0}\times100=35$ °C。B：$\dfrac{9.0}{22.0}\times100$；C：$\dfrac{9.0}{20.0}\times100$；D：由 100 °C 一端計算。',
    r'From the graph, $L$ increases from 2.0 cm (0 °C) to 22.0 cm (100 °C): $\theta=\dfrac{9.0-2.0}{22.0-2.0}\times100=35$ °C. B: $\dfrac{9.0}{22.0}\times100$; C: $\dfrac{9.0}{20.0}\times100$; D: counted from the 100 °C end.',
    **figs(graph, (0, 24, 1, 4), (0, 100, 5, 20), LC, TH, lines=[(2, 0, 22, 100)])))

# G23 易：兩溫度之間伸長
Q.append(mc(1,
    r'下圖顯示一支溫度計的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。溫度由 20 °C 升至 60 °C 時，液柱伸長多少？',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $\theta$. When the temperature rises from 20 °C to 60 °C, by how much does the column lengthen?',
    '8.0 cm', ['14.0 cm', '6.0 cm', '10.0 cm'], 'B',
    r'由線圖，20 °C 時 $L=6.0$ cm，60 °C 時 $L=14.0$ cm，伸長 $14.0-6.0=8.0$ cm。A：60 °C 時的長度；C：20 °C 時的長度；D：再加上了截距 2.0 cm。',
    r'From the graph, $L=6.0$ cm at 20 °C and $L=14.0$ cm at 60 °C, so the extension is $14.0-6.0=8.0$ cm. A: the length at 60 °C; C: the length at 20 °C; D: the intercept 2.0 cm wrongly added.',
    **figs(graph, TX, (0, 24, 1, 4), TH, LC, lines=[(0, 2, 100, 22)])))

# G24 中：R = 1.5 R0（外推）
t24 = lin(40, 56, 60)
Q.append(mc(2,
    r'下圖顯示一個電阻溫度計的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。假設線圖可延伸至 100 °C 以上，在甚麼溫度時電阻是冰點時的 1.5 倍？',
    r'The graph shows how the resistance $R$ of a resistance thermometer varies with temperature $\theta$. Assuming the graph can be extended above 100 °C, at what temperature is the resistance 1.5 times its value at the ice point?',
    dp(t24, 0) + ' °C', ['50 °C', '150 °C', '107 °C'], 'C',
    r'$R_0=40$ $\Omega$，$1.5R_0=60$ $\Omega$。斜率 $=\dfrac{56-40}{100}=0.16$ $\Omega$ °C$^{-1}$，$\theta=\dfrac{60-40}{0.16}=%s$ °C。A：誤以為 1.5 倍即 50 °C；B：誤以為 $R\propto\theta$；D：$\dfrac{60}{56}\times100$。' % dp(t24, 0),
    r'$R_0=40$ $\Omega$, $1.5R_0=60$ $\Omega$. Slope $=\dfrac{56-40}{100}=0.16$ $\Omega$ °C$^{-1}$, $\theta=\dfrac{60-40}{0.16}=%s$ °C. A: 1.5 times wrongly taken as 50 °C; B: $R\propto\theta$ wrongly assumed; D: $\dfrac{60}{56}\times100$.' % dp(t24, 0),
    **figs(graph, TX, (30, 70, 2, 10), TH, RO, lines=[(0, 40, 100, 56)])))

# G25 難：誤以為 L 與 θ 成正比
wrong = 9.0 / 18.0 * 100
right = lin(3, 18, 9.0)
Q.append(mc(3,
    r'下圖顯示一支溫度計的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。一名學生只知道 $L_{100}=18.0$ cm，並誤以為 $L$ 與 $\theta$ 成正比。當 $L=9.0$ cm 時，他求得的溫度比實際溫度高多少？',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $\theta$. A student knows only that $L_{100}=18.0$ cm and wrongly assumes that $L$ is directly proportional to $\theta$. When $L=9.0$ cm, by how much is the temperature he obtains higher than the actual temperature?',
    dp(wrong - right, 0) + ' °C', ['50 °C', '40 °C', '17 °C'], 'D',
    r'學生：$\dfrac{9.0}{18.0}\times100=%s$ °C；實際（$L_0=3.0$ cm）：$\dfrac{9.0-3.0}{18.0-3.0}\times100=%s$ °C；相差 %s °C。A：學生的數值；B：實際溫度；C：$\dfrac{3.0}{18.0}\times100$。' % (dp(wrong, 0), dp(right, 0), dp(wrong - right, 0)),
    r'Student: $\dfrac{9.0}{18.0}\times100=%s$ °C; actual ($L_0=3.0$ cm): $\dfrac{9.0-3.0}{18.0-3.0}\times100=%s$ °C; difference %s °C. A: the student\'s value; B: the actual temperature; C: $\dfrac{3.0}{18.0}\times100$.' % (dp(wrong, 0), dp(right, 0), dp(wrong - right, 0)),
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, lines=[(0, 3, 100, 18)])))

# =====================================================================
# 課題 graph：結構題
# =====================================================================

# GS1 易
Q.append(sq(1,
    r'下圖顯示一支液柱溫度計的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。',
    r'The graph shows how the column length $L$ of a liquid-in-glass thermometer varies with temperature $\theta$.',
    [P(2, 2, r'由線圖寫出冰點及汽點時的液柱長度。', r'From the graph, write down the column lengths at the ice point and at the steam point.',
       r'$L_0=3.0$ cm \quad 1\\$L_{100}=15.0$ cm \quad 1', r'$L_0=3.0$ cm \quad 1\\$L_{100}=15.0$ cm \quad 1', '1+1'),
     P(2, 3, r'求線圖的斜率，並寫出單位。', r'Find the slope of the graph, with its unit.',
       r'斜率 $=\dfrac{15.0-3.0}{100-0}$ \quad 1M\\$=0.12$ cm °C$^{-1}$ \quad 1A', r'Slope $=\dfrac{15.0-3.0}{100-0}$ \quad 1M\\$=0.12$ cm °C$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'當 $L=10.2$ cm 時，溫度是多少？', r'What is the temperature when $L=10.2$ cm?',
       r'$\theta=\dfrac{10.2-3.0}{0.12}$ \quad 1M\\$=60$ °C \quad 1A', r'$\theta=\dfrac{10.2-3.0}{0.12}$ \quad 1M\\$=60$ °C \quad 1A', '1M+1A')],
    **figs(graph, TX, (0, 16, 1, 2), TH, LC, lines=[(0, 3, 100, 15)])))

# GS2 易
Q.append(sq(1,
    r'下圖顯示一個鉑電阻溫度計的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。',
    r'The graph shows how the resistance $R$ of a platinum resistance thermometer varies with temperature $\theta$.',
    [P(1, 2, r'由線圖寫出溫度計在冰點時的電阻。', r'From the graph, write down the resistance of the thermometer at the ice point.',
       r'$R_0=100$ $\Omega$ \quad 1', r'$R_0=100$ $\Omega$ \quad 1', '1'),
     P(2, 3, r'溫度計放在一杯湯中，電阻為 118 $\Omega$。求湯的溫度。', r'The thermometer is placed in a bowl of soup and its resistance is 118 $\Omega$. Find the temperature of the soup.',
       r'$\theta=\dfrac{118-100}{140-100}\times100$ \quad 1M\\$=45$ °C \quad 1A', r'$\theta=\dfrac{118-100}{140-100}\times100$ \quad 1M\\$=45$ °C \quad 1A', '1M+1A'),
     P(2, 3, r'求溫度計在 80 °C 時的電阻。', r'Find the resistance of the thermometer at 80 °C.',
       r'$R=100+0.80\times(140-100)$ \quad 1M\\$=132$ $\Omega$ \quad 1A', r'$R=100+0.80\times(140-100)$ \quad 1M\\$=132$ $\Omega$ \quad 1A', '1M+1A')],
    **figs(graph, TX, (100, 150, 2.5, 10), TH, RO, lines=[(0, 100, 100, 140)])))

# GS3 中：描繪線圖
TH3 = [0, 20, 40, 60, 80, 100]
L3 = [2.0 + 0.16 * t for t in TH3]
Q.append(sq(2,
    r'一名學生量度一支溫度計在不同溫度 $\theta$ 時的液柱長度 $L$，結果如下表。',
    r'A student measures the column length $L$ of a thermometer at different temperatures $\theta$. The results are shown in the table.',
    [P(2, 1, r'在下面的方格上畫出 $L$ 對 $\theta$ 的線圖。', r'On the grid below, plot a graph of $L$ against $\theta$.',
       r'正確描畫六個數據點 \quad 1\\畫出一條經過各點的直線 \quad 1', r'All six points correctly plotted \quad 1\\A straight line drawn through the points \quad 1', '1+1',
       **figs(graph, TX, (0, 20, 1, 4), TH, LC)),
     P(2, 3, r'求線圖的斜率。', r'Find the slope of the graph.',
       r'斜率 $=\dfrac{18.0-2.0}{100-0}$ \quad 1M\\$=0.16$ cm °C$^{-1}$ \quad 1A', r'Slope $=\dfrac{18.0-2.0}{100-0}$ \quad 1M\\$=0.16$ cm °C$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'利用線圖，求 $L=10.0$ cm 時的溫度。', r'Use the graph to find the temperature when $L=10.0$ cm.',
       r'$\theta=\dfrac{10.0-2.0}{0.16}$ \quad 1M\\$=50$ °C \quad 1A', r'$\theta=\dfrac{10.0-2.0}{0.16}$ \quad 1M\\$=50$ °C \quad 1A', '1M+1A')],
    **figs(table, [(TH, [str(t) for t in TH3]), (LC, [dp(x, 1) for x in L3])], cw=1.05, hw=1.6)))

# GS4 中：兩支溫度計
L4 = 4 + 0.08 * (13.2 - 2) / 0.16
Q.append(sq(2,
    r'下圖顯示兩支溫度計 P 和 Q 的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。',
    r'The graph shows how the column lengths $L$ of two thermometers P and Q vary with temperature $\theta$.',
    [P(2, 3, r'哪一支溫度計的液柱在溫度每改變 1 °C 時改變較多？用線圖的數據支持你的答案。', r'For which thermometer does the column change more for each 1 °C change in temperature? Support your answer with data from the graph.',
       r'P \quad 1\\P 的斜率 $=\dfrac{18-2}{100}=0.16$ cm °C$^{-1}$，大於 Q 的 $\dfrac{12-4}{100}=0.08$ cm °C$^{-1}$ \quad 1',
       r'P \quad 1\\Slope of P $=\dfrac{18-2}{100}=0.16$ cm °C$^{-1}$, greater than that of Q, $\dfrac{12-4}{100}=0.08$ cm °C$^{-1}$ \quad 1', '1+1'),
     P(1, 2, r'在甚麼溫度時，兩支溫度計的液柱長度相同？', r'At what temperature are the column lengths of the two thermometers equal?',
       r'25 °C \quad 1', r'25 °C \quad 1', '1'),
     P(2, 3, r'把兩支溫度計放進同一杯水中，P 的液柱長 13.2 cm。Q 的液柱長多少？', r'The two thermometers are put into the same cup of water. The column of P is 13.2 cm long. How long is the column of Q?',
       r'$\theta=\dfrac{13.2-2}{0.16}=70$ °C \quad 1M\\$L_Q=4+0.08\times70=%s$ cm \quad 1A' % dp(L4, 1),
       r'$\theta=\dfrac{13.2-2}{0.16}=70$ °C \quad 1M\\$L_Q=4+0.08\times70=%s$ cm \quad 1A' % dp(L4, 1), '1M+1A')],
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, **PQ)))

# GS5 中：縱軸不由零開始；焗爐
t5 = (96 - 50) / 0.2
Q.append(sq(2,
    r'下圖顯示一條鎳線的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。注意縱軸由 40 $\Omega$ 開始。',
    r'The graph shows how the resistance $R$ of a nickel wire varies with temperature $\theta$. Note that the vertical axis starts at 40 $\Omega$.',
    [P(1, 2, r'寫出鎳線在冰點時的電阻。', r'Write down the resistance of the wire at the ice point.',
       r'50 $\Omega$ \quad 1', r'50 $\Omega$ \quad 1', '1'),
     P(2, 3, r'求溫度每上升 1 °C 電阻的增加。', r'Find the increase in resistance for each 1 °C rise in temperature.',
       r'$\dfrac{70-50}{100}$ \quad 1M\\$=0.20$ $\Omega$ °C$^{-1}$ \quad 1A', r'$\dfrac{70-50}{100}$ \quad 1M\\$=0.20$ $\Omega$ °C$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'把鎳線放進焗爐中，電阻為 96 $\Omega$。假設線圖可延伸，求焗爐內的溫度。', r'The wire is placed in an oven and its resistance is 96 $\Omega$. Assuming the graph can be extended, find the temperature inside the oven.',
       r'$\theta=\dfrac{96-50}{0.20}$ \quad 1M\\$=%s$ °C \quad 1A' % dp(t5, 0), r'$\theta=\dfrac{96-50}{0.20}$ \quad 1M\\$=%s$ °C \quad 1A' % dp(t5, 0), '1M+1A'),
     P(1, 2, r'為何 (c) 的答案未必可靠？', r'Why may the answer to (c) be unreliable?',
       r'線圖只量度至 100 °C，延伸至遠高於 100 °C 時電阻未必仍隨溫度線性改變 \quad 1',
       r'The graph was measured only up to 100 °C; far above 100 °C the resistance may no longer vary linearly with temperature \quad 1', '1')],
    **figs(graph, TX, (40, 80, 2, 10), TH, RO, lines=[(0, 50, 100, 70)])))

# GS6 難：熱敏電阻器曲線
t6 = lin(12.0, 1.2, 4.0)
Q.append(sq(3,
    r'下圖顯示一個熱敏電阻器的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。',
    r'The graph shows how the resistance $R$ of a thermistor varies with temperature $\theta$.',
    [P(1, 2, r'熱敏電阻器放在一杯水中，電阻為 4.0 k$\Omega$。利用線圖求水溫。', r'The thermistor is placed in a cup of water and its resistance is 4.0 k$\Omega$. Use the graph to find the water temperature.',
       r'40 °C \quad 1', r'40 °C \quad 1', '1'),
     P(2, 3, r'若只用冰點及汽點的電阻，並假設電阻隨溫度線性改變，求得的水溫是多少？', r'If only the resistances at the ice point and the steam point are used, assuming the resistance varies linearly with temperature, what water temperature is obtained?',
       r'$\theta=\dfrac{4.0-12.0}{1.2-12.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(t6, 2), r'$\theta=\dfrac{4.0-12.0}{1.2-12.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(t6, 2), '1M+1A'),
     P(2, 3, r'解釋為何這熱敏電阻器較適合量度 10 °C 附近的溫度，而不是 90 °C 附近的溫度。', r'Explain why this thermistor is more suitable for measuring temperatures near 10 °C than near 90 °C.',
       r'曲線在 10 °C 附近較陡，在 90 °C 附近較平 \quad 1\\溫度每改變 1 °C，電阻在 10 °C 附近的改變較大，量度較靈敏、較準確 \quad 1',
       r'The curve is steeper near 10 °C and flatter near 90 °C \quad 1\\For each 1 °C change, the resistance changes more near 10 °C, so the measurement is more sensitive and accurate \quad 1', '1+1')],
    **figs(graph, TX, (0, 14, 1, 2), TH, RK, curves=[TRM])))

# GS7 中：外推
Q.append(sq(2,
    r'一名學生用一支準確的溫度計，只在 30 °C 至 60 °C 之間量度另一支溫度計的液柱長度 $L$，所得結果是下圖的直線。',
    r'Using an accurate thermometer, a student measures the column length $L$ of another thermometer only between 30 °C and 60 °C. The results give the straight line in the graph.',
    [P(1, 2, r'求線圖的斜率。', r'Find the slope of the graph.',
       r'$\dfrac{10.0-7.0}{60-30}=0.10$ cm °C$^{-1}$ \quad 1A', r'$\dfrac{10.0-7.0}{60-30}=0.10$ cm °C$^{-1}$ \quad 1A', '1A'),
     P(2, 3, r'把直線延伸，求冰點及汽點時的液柱長度。', r'By extending the line, find the column lengths at the ice point and at the steam point.',
       r'$L_0=7.0-30\times0.10=4.0$ cm \quad 1A\\$L_{100}=10.0+40\times0.10=14.0$ cm \quad 1A', r'$L_0=7.0-30\times0.10=4.0$ cm \quad 1A\\$L_{100}=10.0+40\times0.10=14.0$ cm \quad 1A', '1A+1A'),
     P(2, 3, r'當 $L=5.5$ cm 時，溫度是多少？', r'What is the temperature when $L=5.5$ cm?',
       r'$\theta=\dfrac{5.5-4.0}{14.0-4.0}\times100$ \quad 1M\\$=15$ °C \quad 1A', r'$\theta=\dfrac{5.5-4.0}{14.0-4.0}\times100$ \quad 1M\\$=15$ °C \quad 1A', '1M+1A'),
     P(1, 2, r'寫出 (b) 和 (c) 所作的假設。', r'State the assumption made in (b) and (c).',
       r'在 30 °C 至 60 °C 以外，$L$ 仍隨溫度線性改變 \quad 1', r'$L$ still varies linearly with temperature outside 30 °C to 60 °C \quad 1', '1')],
    **figs(graph, TX, (0, 16, 1, 2), TH, LC, lines=[(30, 7, 60, 10)], pts=[(30, 7), (60, 10)])))

# GS8 中：異常數據
D8 = [(0, 3.0), (20, 6.1), (40, 8.9), (60, 10.4), (80, 15.1), (100, 17.9)]
Q.append(sq(2,
    r'一名學生把一支溫度計和一支準確的溫度計放在一杯水中，把水慢慢加熱並攪拌，記錄不同溫度 $\theta$ 時的液柱長度 $L$，並把數據點畫在下圖。',
    r'A student places a thermometer and an accurate thermometer in a beaker of water. The water is heated slowly and stirred, and the column length $L$ is recorded at different temperatures $\theta$. The data points are plotted in the graph.',
    [P(2, 3, r'指出哪一個數據點是異常數據，並提出一個可能的原因。', r'Identify the anomalous data point and suggest a possible reason for it.',
       r'60 °C 的點（$L=10.4$ cm） \quad 1\\讀數時液柱仍在上升／溫度計未與水達至熱平衡／讀數時有視差（任何合理答案） \quad 1',
       r'The point at 60 °C ($L=10.4$ cm) \quad 1\\The reading was taken while the column was still rising / the thermometer had not reached thermal equilibrium with the water / parallax error (any reasonable answer) \quad 1', '1+1'),
     P(2, 3, r'在圖上畫出最佳擬合直線，並求它的斜率。', r'Draw the best-fit straight line on the graph and find its slope.',
       r'直線經過 (0, 3.0) 及 (100, 18.0)（不理會異常點） \quad 1\\斜率 $=\dfrac{18.0-3.0}{100}=0.15$ cm °C$^{-1}$（接受 0.14–0.16） \quad 1A',
       r'Line through (0, 3.0) and (100, 18.0) (ignoring the anomalous point) \quad 1\\Slope $=\dfrac{18.0-3.0}{100}=0.15$ cm °C$^{-1}$ (accept 0.14–0.16) \quad 1A', '1+1A'),
     P(1, 2, r'利用最佳擬合直線，求 $L=13.5$ cm 時的溫度。', r'Using the best-fit line, find the temperature when $L=13.5$ cm.',
       r'$\theta=\dfrac{13.5-3.0}{0.15}=70$ °C \quad 1A', r'$\theta=\dfrac{13.5-3.0}{0.15}=70$ °C \quad 1A', '1A')],
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, pts=D8)))

# GS9 易：銅線
Q.append(sq(1,
    r'下圖顯示一條銅線的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。注意縱軸由 14 $\Omega$ 開始。',
    r'The graph shows how the resistance $R$ of a copper wire varies with temperature $\theta$. Note that the vertical axis starts at 14 $\Omega$.',
    [P(1, 2, r'在 50 °C 時銅線的電阻是多少？', r'What is the resistance of the wire at 50 °C?',
       r'20.0 $\Omega$ \quad 1', r'20.0 $\Omega$ \quad 1', '1'),
     P(2, 3, r'溫度由 20 °C 升至 80 °C 時，電阻增加多少？', r'By how much does the resistance increase when the temperature rises from 20 °C to 80 °C?',
       r'每 1 °C 增加 $\dfrac{24-16}{100}=0.08$ $\Omega$ \quad 1M\\$60\times0.08=4.8$ $\Omega$ \quad 1A', r'Increase per 1 °C $=\dfrac{24-16}{100}=0.08$ $\Omega$ \quad 1M\\$60\times0.08=4.8$ $\Omega$ \quad 1A', '1M+1A'),
     P(2, 3, r'當電阻為 17.2 $\Omega$ 時，溫度是多少？', r'What is the temperature when the resistance is 17.2 $\Omega$?',
       r'$\theta=\dfrac{17.2-16.0}{0.08}$ \quad 1M\\$=15$ °C \quad 1A', r'$\theta=\dfrac{17.2-16.0}{0.08}$ \quad 1M\\$=15$ °C \quad 1A', '1M+1A')],
    **figs(graph, TX, (14, 26, 0.5, 2), TH, RO, lines=[(0, 16, 100, 24)], u=0.25)))

# GS10 難：凸曲線
cL2 = lambda t: 3 + 0.12 * t + 0.0006 * t * t
r10 = lin(3, 21, cL2(50))
Q.append(sq(3,
    r'一支溫度計的液柱長度 $L$ 並非準確地隨溫度線性改變。下圖的實線顯示 $L$ 怎樣隨實際溫度 $\theta$ 改變，虛線連接冰點及汽點的兩點。溫度計的刻度是把冰點與汽點記號之間均分為 100 等份而成的。',
    r'The column length $L$ of a thermometer does not vary exactly linearly with temperature. In the graph, the solid curve shows how $L$ varies with the actual temperature $\theta$, and the dashed line joins the points at the ice point and the steam point. The scale was made by dividing the interval between the ice-point and steam-point marks into 100 equal parts.',
    [P(1, 2, r'由線圖讀出實際溫度為 50 °C 時的液柱長度。', r'From the graph, read the column length at an actual temperature of 50 °C.',
       r'$L=%s$ cm \quad 1' % dp(cL2(50), 1), r'$L=%s$ cm \quad 1' % dp(cL2(50), 1), '1'),
     P(2, 3, r'求溫度計在實際溫度為 50 °C 時的讀數。', r'Find the reading of the thermometer at an actual temperature of 50 °C.',
       r'讀數 $=\dfrac{%s-3.0}{21.0-3.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(cL2(50), 1), sf(r10, 2)),
       r'Reading $=\dfrac{%s-3.0}{21.0-3.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(cL2(50), 1), sf(r10, 2)), '1M+1A'),
     P(1, 2, r'在哪些溫度時，這支溫度計的讀數必定正確？', r'At which temperatures must the reading of this thermometer be correct?',
       r'0 °C 及 100 °C（兩個固定點） \quad 1', r'0 °C and 100 °C (the two fixed points) \quad 1', '1'),
     P(2, 3, r'解釋為何在 0 °C 至 100 °C 之間，這支溫度計的讀數都低於實際溫度。', r'Explain why, between 0 °C and 100 °C, the readings of this thermometer are all lower than the actual temperatures.',
       r'在兩個固定點之間，實線（實際長度）在虛線之下 \quad 1\\同一實際溫度時液柱較短，而刻度按虛線（線性）刻出，較短的液柱對應較低的刻度，所以讀數偏低 \quad 1',
       r'Between the fixed points the curve (actual length) lies below the dashed line \quad 1\\At a given actual temperature the column is shorter; since the scale follows the dashed (linear) line, a shorter column corresponds to a lower mark, so the reading is too low \quad 1', '1+1')],
    **figs(graph, TX, (0, 24, 1, 4), TH, LC, curves=[[(t, cL2(t)) for t in range(0, 101, 5)]], dashed=[(0, 3, 100, 21)])))
assert abs(cL2(50) - 10.5) < 1e-9

# GS11 中：電壓感應器
va11 = 0.4 + 0.02 * 75
Q.append(sq(2,
    r'下圖顯示一個溫度感應器的輸出電壓 $V$ 怎樣隨溫度 $\theta$ 改變。',
    r'The graph shows how the output voltage $V$ of a temperature sensor varies with temperature $\theta$.',
    [P(1, 2, r'寫出感應器在冰點時的輸出電壓。', r'Write down the output voltage of the sensor at the ice point.',
       r'0.40 V \quad 1', r'0.40 V \quad 1', '1'),
     P(2, 3, r'求線圖的斜率。', r'Find the slope of the graph.',
       r'$\dfrac{2.40-0.40}{100}$ \quad 1M\\$=0.020$ V °C$^{-1}$ \quad 1A', r'$\dfrac{2.40-0.40}{100}$ \quad 1M\\$=0.020$ V °C$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'這感應器用來控制熱水爐：水溫達 75 °C 時便關掉加熱器。關掉加熱器時的輸出電壓應是多少？', r'The sensor controls a water heater: the heater is switched off when the water reaches 75 °C. What should the output voltage be when the heater is switched off?',
       r'$V=0.40+75\times0.020$ \quad 1M\\$=%s$ V \quad 1A' % dp(va11, 2), r'$V=0.40+75\times0.020$ \quad 1M\\$=%s$ V \quad 1A' % dp(va11, 2), '1M+1A')],
    **figs(graph, TX, (0, 2.8, 0.1, 0.4), TH, '$V$ / V', lines=[(0, 0.4, 100, 2.4)], u=0.25)))

# GS12 中：橫軸以 K 表示
Q.append(sq(2,
    r'下圖顯示一支溫度計的液柱長度 $L$ 怎樣隨溫度 $T$（以開爾文表示）改變。',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $T$ in kelvins.',
    [P(1, 2, r'寫出冰點時的液柱長度。', r'Write down the column length at the ice point.',
       r'2.0 cm（273 K 時） \quad 1', r'2.0 cm (at 273 K) \quad 1', '1'),
     P(2, 3, r'求 300 K 時的液柱長度。', r'Find the column length at 300 K.',
       r'斜率 $=\dfrac{22.0-2.0}{100}=0.20$ cm K$^{-1}$ \quad 1M\\$L=2.0+(300-273)\times0.20=%s$ cm \quad 1A' % dp(2 + 27 * 0.2, 1),
       r'Slope $=\dfrac{22.0-2.0}{100}=0.20$ cm K$^{-1}$ \quad 1M\\$L=2.0+(300-273)\times0.20=%s$ cm \quad 1A' % dp(2 + 27 * 0.2, 1), '1M+1A'),
     P(2, 3, r'當 $L=16.0$ cm 時，溫度是多少攝氏度？', r'What is the temperature in degrees Celsius when $L=16.0$ cm?',
       r'$T=273+\dfrac{16.0-2.0}{0.20}=343$ K \quad 1M\\$\theta=343-273=70$ °C \quad 1A', r'$T=273+\dfrac{16.0-2.0}{0.20}=343$ K \quad 1M\\$\theta=343-273=70$ °C \quad 1A', '1M+1A')],
    **figs(graph, (273, 373, 5, 20), (0, 24, 1, 4), r'$T$ / K', LC, lines=[(273, 2, 373, 22)])))

# GS13 易：酒精溫度計（負溫度）
Q.append(sq(1,
    r'下圖顯示一支酒精溫度計的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。',
    r'The graph shows how the column length $L$ of an alcohol thermometer varies with temperature $\theta$.',
    [P(1, 2, r'寫出 0 °C 時的液柱長度。', r'Write down the column length at 0 °C.',
       r'4.0 cm \quad 1', r'4.0 cm \quad 1', '1'),
     P(2, 3, r'當 $L=2.5$ cm 時，溫度是多少？', r'What is the temperature when $L=2.5$ cm?',
       r'斜率 $=\dfrac{16.0-1.0}{80-(-20)}=0.15$ cm °C$^{-1}$ \quad 1M\\$\theta=\dfrac{2.5-4.0}{0.15}=-10$ °C \quad 1A',
       r'Slope $=\dfrac{16.0-1.0}{80-(-20)}=0.15$ cm °C$^{-1}$ \quad 1M\\$\theta=\dfrac{2.5-4.0}{0.15}=-10$ °C \quad 1A', '1M+1A'),
     P(1, 2, r'溫度每上升 10 °C，液柱伸長多少？', r'By how much does the column lengthen for every 10 °C rise in temperature?',
       r'$10\times0.15=1.5$ cm \quad 1', r'$10\times0.15=1.5$ cm \quad 1', '1')],
    **figs(graph, (-20, 80, 5, 20), (0, 18, 1, 2), TH, LC, lines=[(-20, 1, 80, 16)], u=0.28)))

# GS14 難：誤以為 L 與 θ 成正比
Q.append(sq(3,
    r'下圖顯示一支溫度計的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。一名學生只量得 $L_{100}=20.0$ cm，並以 $\theta=\dfrac{L}{L_{100}}\times100$ °C 求溫度。',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $\theta$. A student measures only $L_{100}=20.0$ cm and finds temperatures using $\theta=\dfrac{L}{L_{100}}\times100$ °C.',
    [P(1, 2, r'利用線圖說明 $L$ 與 $\theta$ 不成正比。', r'Use the graph to show that $L$ is not directly proportional to $\theta$.',
       r'直線不經過原點（0 °C 時 $L=4.0$ cm） \quad 1', r'The line does not pass through the origin ($L=4.0$ cm at 0 °C) \quad 1', '1'),
     P(2, 3, r'當 $L=12.0$ cm 時，求學生所得的溫度及實際溫度。', r'When $L=12.0$ cm, find the temperature obtained by the student and the actual temperature.',
       r'學生：$\dfrac{12.0}{20.0}\times100=60$ °C \quad 1A\\實際：$\dfrac{12.0-4.0}{20.0-4.0}\times100=50$ °C \quad 1A',
       r'Student: $\dfrac{12.0}{20.0}\times100=60$ °C \quad 1A\\Actual: $\dfrac{12.0-4.0}{20.0-4.0}\times100=50$ °C \quad 1A', '1A+1A'),
     P(2, 3, r'學生所得的溫度比實際溫度高 15 °C。求實際溫度。', r'The temperature obtained by the student is 15 °C higher than the actual temperature. Find the actual temperature.',
       r'$5L-6.25(L-4.0)=15$ \quad 1M\\$L=8.0$ cm，實際溫度 $=\dfrac{8.0-4.0}{16.0}\times100=25$ °C \quad 1A',
       r'$5L-6.25(L-4.0)=15$ \quad 1M\\$L=8.0$ cm, actual temperature $=\dfrac{8.0-4.0}{16.0}\times100=25$ °C \quad 1A', '1M+1A'),
     P(1, 2, r'在 0 °C 至 100 °C 之間，學生的方法在甚麼溫度時才會得到正確結果？', r'Between 0 °C and 100 °C, at what temperature does the student\'s method give the correct result?',
       r'只有 100 °C \quad 1', r'Only at 100 °C \quad 1', '1')],
    **figs(graph, TX, (0, 24, 1, 4), TH, LC, lines=[(0, 4, 100, 20)])))
assert 5 * 8 - 6.25 * 4 == 15

# GS15 中：溫差電偶
t15 = 18.0 / 0.040
Q.append(sq(2,
    r'一個溫差電偶的冷接點保持在 0 °C。下圖顯示它的電動勢 $E$ 怎樣隨熱接點溫度 $\theta$ 改變。',
    r'The cold junction of a thermocouple is kept at 0 °C. The graph shows how its e.m.f. $E$ varies with the temperature $\theta$ of the hot junction.',
    [P(1, 2, r'求線圖的斜率。', r'Find the slope of the graph.',
       r'$\dfrac{4.0}{100}=0.040$ mV °C$^{-1}$ \quad 1A', r'$\dfrac{4.0}{100}=0.040$ mV °C$^{-1}$ \quad 1A', '1A'),
     P(1, 2, r'為何線圖經過原點？', r'Why does the graph pass through the origin?',
       r'熱接點在 0 °C 時與冷接點溫度相同，電動勢為零 \quad 1', r'At 0 °C the hot junction is at the same temperature as the cold junction, so the e.m.f. is zero \quad 1', '1'),
     P(2, 3, r'把熱接點放進一個窯爐中，$E=18.0$ mV。假設線圖可延伸，求窯爐內的溫度。', r'The hot junction is placed in a kiln and $E=18.0$ mV. Assuming the graph can be extended, find the temperature in the kiln.',
       r'$\theta=\dfrac{18.0}{0.040}$ \quad 1M\\$=%s$ °C \quad 1A' % dp(t15, 0), r'$\theta=\dfrac{18.0}{0.040}$ \quad 1M\\$=%s$ °C \quad 1A' % dp(t15, 0), '1M+1A'),
     P(1, 2, r'為何窯爐不用玻管液體溫度計量度溫度？', r'Why is a liquid-in-glass thermometer not used to measure the temperature of the kiln?',
       r'窯爐溫度超出液體溫度計的量程（液體會沸騰／玻璃可能軟化） \quad 1', r'The kiln temperature is beyond the range of a liquid-in-glass thermometer (the liquid would boil / the glass may soften) \quad 1', '1')],
    **figs(graph, TX, (0, 5, 0.25, 1), TH, '$E$ / mV', lines=[(0, 0, 100, 4)], u=0.28)))

# =====================================================================
# 課題 graph：短計算
# =====================================================================
Q.append(s(1, 2, 3,
    r'下圖顯示一支溫度計的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。求 60 °C 時的液柱長度。',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $\theta$. Find the column length at 60 °C.',
    r'$L=1.0+\dfrac{60}{100}\times(16.0-1.0)$ \quad 1M\\$=10.0$ cm \quad 1A', r'$L=1.0+\dfrac{60}{100}\times(16.0-1.0)$ \quad 1M\\$=10.0$ cm \quad 1A',
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, lines=[(0, 1, 100, 16)])))

Q.append(s(1, 2, 3,
    r'下圖顯示一個電阻溫度計的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。求線圖的斜率，並寫出單位。',
    r'The graph shows how the resistance $R$ of a resistance thermometer varies with temperature $\theta$. Find the slope of the graph, with its unit.',
    r'斜率 $=\dfrac{84-60}{100-0}$ \quad 1M\\$=0.24$ $\Omega$ °C$^{-1}$ \quad 1A', r'Slope $=\dfrac{84-60}{100-0}$ \quad 1M\\$=0.24$ $\Omega$ °C$^{-1}$ \quad 1A',
    **figs(graph, TX, (50, 90, 2, 10), TH, RO, lines=[(0, 60, 100, 84)])))

Q.append(s(1, 2, 3,
    r'下圖顯示一個電阻溫度計的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。當 $R=39$ $\Omega$ 時，溫度是多少？',
    r'The graph shows how the resistance $R$ of a resistance thermometer varies with temperature $\theta$. What is the temperature when $R=39$ $\Omega$?',
    r'$\theta=\dfrac{39-30}{45-30}\times100$ \quad 1M\\$=60$ °C \quad 1A', r'$\theta=\dfrac{39-30}{45-30}\times100$ \quad 1M\\$=60$ °C \quad 1A',
    **figs(graph, TX, (25, 50, 1, 5), TH, RO, lines=[(0, 30, 100, 45)], u=0.25)))

Q.append(s(2, 2, 3,
    r'一名學生只在 30 °C 至 90 °C 之間量度一支溫度計的液柱長度，結果如下圖的直線所示，A、B 兩點的座標已標出。求冰點時的液柱長度。',
    r'A student measures the column length of a thermometer only between 30 °C and 90 °C. The results are shown by the straight line in the graph, with the coordinates of points A and B marked. Find the column length at the ice point.',
    r'斜率 $=\dfrac{18.5-9.5}{90-30}=0.15$ cm °C$^{-1}$ \quad 1M\\$L_0=9.5-30\times0.15=5.0$ cm \quad 1A', r'Slope $=\dfrac{18.5-9.5}{90-30}=0.15$ cm °C$^{-1}$ \quad 1M\\$L_0=9.5-30\times0.15=5.0$ cm \quad 1A',
    **figs(graph, TX, (0, 20, 1, 4), TH, LC, lines=[(30, 9.5, 90, 18.5)], pts=[(30, 9.5, 'A (30, 9.5)', 'below right'), (90, 18.5, 'B (90, 18.5)', 'above left')])))

Q.append(s(2, 2, 3,
    r'下圖顯示一條金屬線的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。把它放進一杯水中加熱，電阻增加了 3.6 $\Omega$。水溫上升了多少？',
    r'The graph shows how the resistance $R$ of a metal wire varies with temperature $\theta$. The wire is placed in a cup of water which is then heated, and its resistance increases by 3.6 $\Omega$. By how much has the water temperature risen?',
    r'斜率 $=\dfrac{70-50}{100}=0.20$ $\Omega$ °C$^{-1}$ \quad 1M\\溫度上升 $=\dfrac{3.6}{0.20}=18$ °C \quad 1A', r'Slope $=\dfrac{70-50}{100}=0.20$ $\Omega$ °C$^{-1}$ \quad 1M\\Temperature rise $=\dfrac{3.6}{0.20}=18$ °C \quad 1A',
    **figs(graph, TX, (40, 80, 2, 10), TH, RO, lines=[(0, 50, 100, 70)])))

Q.append(s(2, 2, 3,
    r'下圖顯示一支溫度計的液柱長度 $L$ 隨溫度 $\theta$ 改變的情況，注意縱軸由 6 cm 開始。寫出冰點時的液柱長度，並求溫度每上升 1 °C 液柱的伸長。',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $\theta$. Note that the vertical axis starts at 6 cm. Write down the column length at the ice point and find the extension of the column per 1 °C rise in temperature.',
    r'$L_0=8.0$ cm \quad 1A\\$\dfrac{20.0-8.0}{100}=0.12$ cm °C$^{-1}$ \quad 1A', r'$L_0=8.0$ cm \quad 1A\\$\dfrac{20.0-8.0}{100}=0.12$ cm °C$^{-1}$ \quad 1A',
    **figs(graph, TX, (6, 22, 1, 2), TH, LC, lines=[(0, 8, 100, 20)])))

Q.append(s(2, 2, 3,
    r'下圖以溫度 $\theta$ 為縱軸、電阻 $R$ 為橫軸，顯示一個電阻溫度計的特性。當 $R=27.5$ $\Omega$ 時，溫度是多少？',
    r'The graph, with temperature $\theta$ on the vertical axis and resistance $R$ on the horizontal axis, shows the characteristic of a resistance thermometer. What is the temperature when $R=27.5$ $\Omega$?',
    r'由線圖 $R_0=20$ $\Omega$、$R_{100}=30$ $\Omega$；$\theta=\dfrac{27.5-20}{30-20}\times100$ \quad 1M\\$=75$ °C \quad 1A', r'From the graph $R_0=20$ $\Omega$, $R_{100}=30$ $\Omega$; $\theta=\dfrac{27.5-20}{30-20}\times100$ \quad 1M\\$=75$ °C \quad 1A',
    **figs(graph, (15, 35, 1, 5), (0, 100, 5, 20), RO, TH, lines=[(20, 0, 30, 100)])))

r8 = (cR(80) - 100) / 30 * 100
Q.append(s(3, 3, 4,
    r'下圖的實線顯示一條金屬線的電阻 $R$ 實際上怎樣隨溫度 $\theta$ 改變。用這條金屬線製成的溫度計只在冰點及汽點定標，並假設 $R$ 隨溫度線性改變。求實際溫度為 80 °C 時溫度計的讀數。',
    r'The solid curve in the graph shows how the resistance $R$ of a metal wire actually varies with temperature $\theta$. A thermometer made from this wire is calibrated only at the ice point and the steam point, assuming $R$ varies linearly with temperature. Find the reading of the thermometer when the actual temperature is 80 °C.',
    r'由線圖：$R_0=100$ $\Omega$、$R_{100}=130$ $\Omega$；80 °C 時 $R\approx%s$ $\Omega$ \quad 1A\\讀數 $=\dfrac{%s-100}{130-100}\times100$ \quad 1M\\$\approx%s$ °C（接受 90–92 °C） \quad 1A' % (dp(cR(80), 0), dp(cR(80), 0), sf(r8, 2)),
    r'From the graph: $R_0=100$ $\Omega$, $R_{100}=130$ $\Omega$; at 80 °C, $R\approx%s$ $\Omega$ \quad 1A\\Reading $=\dfrac{%s-100}{130-100}\times100$ \quad 1M\\$\approx%s$ °C (accept 90–92 °C) \quad 1A' % (dp(cR(80), 0), dp(cR(80), 0), sf(r8, 2)),
    **figs(graph, TX, (100, 140, 2, 10), TH, RO, curves=CUR)))

Q.append(s(1, 2, 3,
    r'下圖顯示兩支溫度計 X 和 Y 的液柱長度 $L$ 怎樣隨溫度 $\theta$ 改變。求兩支溫度計液柱長度相同時的溫度及該長度。',
    r'The graph shows how the column lengths $L$ of two thermometers X and Y vary with temperature $\theta$. Find the temperature at which the column lengths of the two thermometers are equal, and that length.',
    r'兩線相交於 $\theta=40$ °C \quad 1A\\$L=9.0$ cm \quad 1A', r'The lines intersect at $\theta=40$ °C \quad 1A\\$L=9.0$ cm \quad 1A',
    **figs(graph, TX, (0, 24, 1, 4), TH, LC, lines=[(0, 1, 100, 21), (0, 5, 100, 15)], notes=[(100, 21, 'X', 'right'), (100, 15, 'Y', 'right')])))

t10 = 4.0 / 0.12
Q.append(s(3, 3, 4,
    r'下圖顯示一支溫度計的液柱長度 $L$ 怎樣隨溫度 $T$（以開爾文表示）改變。在甚麼溫度時，液柱長度是冰點時的兩倍？分別以 °C 及 K 表示答案。',
    r'The graph shows how the column length $L$ of a thermometer varies with temperature $T$ in kelvins. At what temperature is the column twice as long as at the ice point? Give your answer in °C and in K.',
    r'$L_0=4.0$ cm（273 K），斜率 $=\dfrac{16.0-4.0}{100}=0.12$ cm K$^{-1}$ \quad 1M\\$L=8.0$ cm 時 $\theta=\dfrac{8.0-4.0}{0.12}=%s$ °C \quad 1A\\$T=273+%s=%s$ K \quad 1A' % (sf(t10, 2), sf(t10, 3), dp(273 + t10, 0)),
    r'$L_0=4.0$ cm (273 K), slope $=\dfrac{16.0-4.0}{100}=0.12$ cm K$^{-1}$ \quad 1M\\At $L=8.0$ cm, $\theta=\dfrac{8.0-4.0}{0.12}=%s$ °C \quad 1A\\$T=273+%s=%s$ K \quad 1A' % (sf(t10, 2), sf(t10, 3), dp(273 + t10, 0)),
    **figs(graph, (273, 373, 5, 20), (0, 20, 1, 4), r'$T$ / K', LC, lines=[(273, 4, 373, 16)])))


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
    n = Counter((q['topic'], q['kind']) for q in Q)
    assert n == Counter({('fix', 'MC'): 25, ('fix', 'SQ'): 15, ('fix', 'S'): 10,
                         ('graph', 'MC'): 25, ('graph', 'SQ'): 15, ('graph', 'S'): 10}), n
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 3, ans


_selfcheck()
