# B1 新題（批次 B1-b4）：量度、有效數字與誤差；標量與向量、物理量及單位
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'meas': {'zh': '量度、有效數字與誤差', 'en': 'Measurement, significant figures and errors'},
          'scalar': {'zh': '標量與向量、物理量及單位', 'en': 'Scalars, vectors and units'}}
T = 'meas'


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
    """科學記數：a\\times10^{b}（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if float(sf(m, n)) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def dp(x, k):
    """固定小數位。"""
    from decimal import Decimal, ROUND_HALF_UP
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP)
    return '%.*f' % (k, v)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def ruler(a, b, objs=(), u=1.3, worn=False, extra='', marbles=None, blocks=None):
    """有 mm 刻度的直尺（a 至 b cm）。objs: [(起, 止, 高)] 放在尺上方的物件（灰色長方形）。
    worn=True：尺的左端磨損，左端剛好在 a 處（鋸齒邊）。marbles=(起, 直徑, 數目)；blocks=[x...] 木塊內側位置。"""
    X = lambda c: (c - a) * u
    top = 1.0
    xl = X(a) if worn else X(a) - 0.3
    xr = X(b) + 0.8
    s = PIC
    if worn:
        zz = ' -- '.join('(%.3f,%.3f)' % (xl + (0.06 if i % 2 else 0.0), top - i * top / 8) for i in range(9))
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,0) -- %s;' % (xl, top, xr, top, xr, ' -- '.join(reversed(zz.split(' -- '))))
        s += r'\fill[gray!8] %s -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (zz, xr, xr, top)
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,0) -- (%.3f,0);' % (xl, top, xr, top, xr, xl)
        s += r'\draw[thick] %s;' % zz
    else:
        s += r'\draw[thick,fill=gray!8] (%.3f,0) rectangle (%.3f,%.3f);' % (xl, xr, top)
    k0 = int(math.ceil(a * 10 - 1e-9))
    k1 = int(math.floor(b * 10 + 1e-9))
    for k in range(k0, k1 + 1):
        L = 0.42 if k % 10 == 0 else (0.28 if k % 5 == 0 else 0.17)
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- ++(0,%.3f);' % (X(k / 10), top, -L)
        if k % 10 == 0:
            s += r'\node[font=\footnotesize,inner sep=1pt] at (%.3f,%.3f) {%d};' % (X(k / 10), top - 0.62, k // 10)
    s += r'\node[font=\footnotesize,inner sep=1pt] at (%.3f,%.3f) {cm};' % (X(b) + 0.48, 0.38)
    for (p, q, h) in objs:
        s += r'\draw[thick,fill=gray!30] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (X(p), top, X(q), top + h)
    if blocks:
        bl, br = blocks
        bh = max(1.1, (marbles[1] * u / 2 + 0.35) if marbles else 1.1)
        s += r'\draw[thick,fill=gray!55] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (X(bl) - 0.6, top, X(bl), top + bh)
        s += r'\draw[thick,fill=gray!55] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (X(br), top, X(br) + 0.6, top + bh)
    if marbles:
        m0, dd, n = marbles
        for i in range(n):
            c = X(m0 + (i + 0.5) * dd)
            s += r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.3f);' % (c, top + dd * u / 2, dd * u / 2 - 0.01)
    return s + extra + END


def stopwatch(txt, label=None):
    """數字秒錶顯示。"""
    s = PIC + r'\draw[thick,rounded corners=10pt] (0,0) rectangle (4.2,2.6);'
    s += r'\draw[thick,fill=gray!8] (0.4,0.7) rectangle (3.8,2.1);'
    s += r'\node[font=\Large\ttfamily] at (2.1,1.4) {%s};' % txt
    s += r'\draw[thick] (1.6,2.6) rectangle (2.6,2.85);'
    if label:
        s += r'\node[font=\footnotesize] at (2.1,0.35) {%s};' % label
    return s + END


def balance(txt, obj=None):
    """電子秤，顯示 txt（例如 '45.8 g'）。obj：秤盤上物件的文字（None 表示空秤盤）。"""
    s = PIC + r'\draw[thick,fill=gray!10] (0,0) -- (4.0,0) -- (3.7,1.2) -- (0.3,1.2) -- cycle;'
    s += r'\draw[thick,fill=white] (1.0,0.25) rectangle (3.0,0.85); \node[font=\ttfamily] at (2.0,0.55) {%s};' % txt
    s += r'\draw[thick] (2.0,1.2) -- (2.0,1.4); \draw[thick,fill=gray!40] (0.8,1.4) rectangle (3.2,1.52);'
    if obj:
        s += r'\draw[thick,fill=gray!25] (1.1,1.52) rectangle (2.9,2.4); \node[font=\footnotesize,align=center] at (2.0,1.96) {%s};' % obj
    return s + END


def cylinder(v, vmax=50, div=1, lab=10, H=5.0, stone=False, unit='cm$^3$'):
    """量筒：刻度 0–vmax，每小格 div，每 lab 寫數字；液面（彎月面底部）在 v。"""
    Y = lambda q: 0.4 + q / vmax * (H - 0.6)
    w = 1.3
    s = PIC
    yl = Y(v)
    s += r'\fill[gray!20] (0,0.05) -- (0,%.3f) .. controls (0.25,%.3f) and (0.4,%.3f) .. (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) -- (%.3f,0.05) -- cycle;' % (
        yl + 0.09, yl + 0.02, yl, w / 2, yl, w - 0.4, yl, w - 0.25, yl + 0.02, w, yl + 0.09, w)
    s += r'\draw[line width=0.5pt] (0,%.3f) .. controls (0.25,%.3f) and (0.4,%.3f) .. (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f);' % (
        yl + 0.09, yl + 0.02, yl, w / 2, yl, w - 0.4, yl, w - 0.25, yl + 0.02, w, yl + 0.09)
    if stone:
        s += r'\draw[thick,fill=gray!60] (0.35,0.12) .. controls (0.3,0.5) and (0.6,0.65) .. (0.85,0.5) .. controls (1.05,0.35) and (1.0,0.12) .. cycle;'
    s += r'\draw[thick] (0,%.3f) -- (0,0) -- (%.3f,0) -- (%.3f,%.3f);' % (H, w, w, H)
    s += r'\draw[thick] (-0.35,-0.15) rectangle (%.3f,0);' % (w + 0.35)
    n = int(round(vmax / div))
    for i in range(n + 1):
        q = i * div
        major = abs(q / lab - round(q / lab)) < 1e-9
        half = abs(q / (lab / 2) - round(q / (lab / 2))) < 1e-9
        L = 0.45 if major else (0.32 if half else 0.2)
        s += r'\draw[line width=0.4pt] (0,%.3f) -- ++(%.3f,0);' % (Y(q), L)
        if major and q > 0:
            s += r'\node[left,font=\footnotesize,inner sep=2pt] at (0,%.3f) {%g};' % (Y(q), q)
    s += r'\node[above,font=\footnotesize] at (%.3f,%.3f) {%s};' % (w / 2, H, unit)
    return s + END


def protractor(ang, R=3.0):
    """量角器（外圈由右至左 0–180，內圈由左至右 0–180），一條線沿 0° 線，另一條線在 ang。"""
    c0, s0 = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    s = PIC + r'\draw[thick,fill=gray!6] (%.2f,0) arc[start angle=0,end angle=180,radius=%.2f] -- cycle;' % (R, R)
    s += r'\draw[thick] (0,0) -- (%.2f,0);' % (R + 0.8)
    s += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % ((R + 0.8) * c0, (R + 0.8) * s0)
    for d in range(0, 181):
        c, sn = math.cos(math.radians(d)), math.sin(math.radians(d))
        L = 0.32 if d % 10 == 0 else (0.22 if d % 5 == 0 else 0.12)
        s += r'\draw[line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (R * c, R * sn, (R - L) * c, (R - L) * sn)
        if d % 10 == 0:
            yo = 0.2 if d in (0, 180) else 0.0
            s += r'\node[font=\tiny,inner sep=0.6pt,fill=gray!6] at (%.3f,%.3f) {%d};' % ((R - 0.5) * c, (R - 0.5) * sn + yo, d)
            if 0 < d < 180:
                s += r'\node[font=\tiny,inner sep=0.6pt,fill=gray!6,text=gray!60!black] at (%.3f,%.3f) {%d};' % ((R - 0.85) * c, (R - 0.85) * sn, 180 - d)
    s += r'\fill (0,0) circle (1.5pt);'
    return s + END


def thermo_fig(lo, hi, value, lab_zh=None):
    """figlib 溫度計，旁邊標 lo、中間值、hi（每小格 (hi-lo)/10）。"""
    x, y, length = 0.0, 0.0, 4.0
    r, w = 0.15, 0.075
    top = y + length
    a = math.degrees(math.acos(w / r))
    jy = y + r * math.sin(math.radians(a))
    level = (value - lo) / (hi - lo)
    s = PIC + thermometer(x, y, length=length, level=level)
    for i in (0, 5, 10):
        yy = jy + 0.2 + i * (top - jy - 0.45) / 10
        s += r'\node[right,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%g};' % (x + w + 0.12, yy, lo + i * (hi - lo) / 10)
    s += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {$^\circ$C};' % (x + w + 0.1, top + 0.05)
    return s + END


def table(rows, hw=2.4, cw=1.5, rh=0.62):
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
        b += r'\node[text height=1.6ex,text depth=0.3ex] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[text height=1.6ex,text depth=0.3ex] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def arrows(L):
    """兩個位移箭咀：P 向東 3 m，Q 向西 5 m（每格 1 m 的正方形格）。"""
    t = {'zh': ('東', '每小格代表 1 m'), 'en': ('east', 'each small square represents 1 m')}[L]
    s = PIC + r'\draw[gray!50,step=0.6] (0,0) grid (6.0,2.4);'
    s += r'\draw[very thick,-{Stealth[length=3mm]}] (0.6,1.8) -- (2.4,1.8) node[midway,above] {$\vec{P}$};'
    s += r'\draw[very thick,-{Stealth[length=3mm]}] (4.8,0.6) -- (1.8,0.6) node[midway,above] {$\vec{Q}$};'
    s += r'\draw[-{Stealth[length=2mm]}] (6.4,1.2) -- (7.3,1.2) node[right] {%s};' % t[0]
    s += r'\node[below,font=\footnotesize] at (3.0,0) {%s};' % t[1]
    return s + END



def pair(f1, f2, dx, cx=None, ly=-0.5):
    """兩幅圖並排（scope），下面標 (a)、(b)。cx：(a)(b) 標籤的 x 位置（相對各圖）。"""
    b1, b2 = f1[len(PIC):-len(END)], f2[len(PIC):-len(END)]
    cx = cx if cx is not None else dx / 2 - 0.4
    return (PIC + b1 + r'\begin{scope}[shift={(%.2f,0)}]' % dx + b2 + r'\end{scope}' +
            r'\node at (%.2f,%.2f) {(a)}; \node at (%.2f,%.2f) {(b)};' % (cx, ly, dx + cx, ly) + END)

# ---------------- helpers ----------------
CHECK = []
_rng = random.Random(1404)
_LET = list('ABCD' * 13)[:50]
_rng.shuffle(_LET)
_li = [0]


def nxt():
    x = _LET[_li[0]]
    _li[0] += 1
    return x


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    letter = letter or nxt()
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
# meas：MC（33）
# =====================================================================
T = 'meas'

# 1 易：直尺讀數（物件不由 0 開始）
p0, p1 = 1.00, 5.65
Lr = p1 - p0
Q.append(mc(1,
    r'用一把有 mm 刻度的直尺量度一塊橡皮的長度，如下圖所示。以下哪一項是橡皮長度最恰當的記錄？',
    r'The length of an eraser is measured with a ruler with mm graduations, as shown below. Which of the following is the most appropriate record of the length of the eraser?',
    dp(Lr, 2) + ' cm', [dp(Lr, 1) + ' cm', dp(Lr, 3) + ' cm', dp(p1, 2) + ' cm'],
    r'左端讀數 1.00 cm，右端讀數 5.65 cm（在兩條 mm 刻度線中間，估計到 0.05 cm）。長度 $=5.65-1.00=%s$ cm。%s cm 少了估計位；%s cm 多寫了一個無意義的位；%s cm 忘記減去左端讀數。' % (dp(Lr, 2), dp(Lr, 1), dp(Lr, 3), dp(p1, 2)),
    r'Left-end reading 1.00 cm, right-end reading 5.65 cm (halfway between two mm lines, estimated to 0.05 cm). Length $=5.65-1.00=%s$ cm. %s cm drops the estimated digit; %s cm adds a meaningless digit; %s cm forgets to subtract the left-end reading.' % (dp(Lr, 2), dp(Lr, 1), dp(Lr, 3), dp(p1, 2)),
    fig=ruler(0, 7, objs=[(p0, p1, 0.55)])))

# 2 易：秒錶顯示 分:秒
Q.append(mc(1,
    r'下圖顯示一個數字秒錶的讀數，格式為「分:秒」。所量得的時間是多少秒？',
    r'The figure shows the reading of a digital stop-watch in the format "minutes:seconds". What is the time measured in seconds?',
    '65.42 s', ['105.42 s', '1.0542 s', '6.542 s'],
    r'01:05.42 表示 1 分 5.42 秒 $=60+5.42=65.42$ s。105.42 s 是把「01」當作 100 s；另外兩個答案把讀數當作一個小數。',
    r'01:05.42 means 1 min 5.42 s $=60+5.42=65.42$ s. 105.42 s treats "01" as 100 s; the other two treat the display as a single decimal number.',
    fig=stopwatch('01:05.42')))

# 3 易：數有效數字
Q.append(mc(2,
    r'0.004 050 m 有多少位有效數字？',
    r'How many significant figures does 0.004 050 m have?',
    '4', ['3', '6', '7'],
    r'前面的 0（0.00）不計，中間的 0 及最後的 0 要計：4、0、5、0，共 4 位。3 位是漏計最後的 0；6、7 位是把前面的 0 也計算在內。',
    r'Leading zeros (0.00) do not count; the zero between 4 and 5 and the trailing zero do: 4, 0, 5, 0, i.e. 4 s.f. "3" omits the trailing zero; "6" and "7" wrongly count leading zeros.'))

# 4 易：科學記數法 3 s.f.
Q.append(mc(1,
    r'把 45 630 m 以科學記數法寫成 3 位有效數字。',
    r'Write 45 630 m in scientific notation to 3 significant figures.',
    r'$4.56\times10^{4}$ m', [r'$4.56\times10^{3}$ m', r'$4.563\times10^{4}$ m', r'$4.6\times10^{4}$ m'],
    r'45 630 取 3 位有效數字是 45 600 $=4.56\times10^{4}$ m。$10^{3}$ 是指數錯誤；4.563 有 4 位；4.6 只有 2 位。',
    r'45 630 to 3 s.f. is 45 600 $=4.56\times10^{4}$ m. $10^{3}$ has the wrong power; 4.563 has 4 s.f.; 4.6 has only 2 s.f.'))

# 5 中：立方體體積的有效數字
a5 = 2.30
V5 = a5 ** 3
Q.append(mc(2,
    r'一名學生量得一粒正立方體骰子的邊長是 2.30 cm。以下哪一項以最恰當的有效數字表示骰子的體積？',
    r'A student measures the side of a cubical die to be 2.30 cm. Which of the following gives the volume of the die to the most appropriate number of significant figures?',
    sf(V5, 3) + r' cm$^3$', ['%.3f' % V5 + r' cm$^3$', sf(V5, 2) + r' cm$^3$', sf(V5, 4) + r' cm$^3$'],
    r'$V=2.30^3=%s$ cm$^3$。數據有 3 位有效數字，答案也取 3 位：%s cm$^3$。其他選項的有效數字太多或太少。' % ('%.3f' % V5, sf(V5, 3)),
    r'$V=2.30^3=%s$ cm$^3$. The data have 3 s.f., so the answer is given to 3 s.f.: %s cm$^3$. The other options have too many or too few significant figures.' % ('%.3f' % V5, sf(V5, 3))))

# 6 易：零點誤差的類別
Q.append(mc(1,
    r'一個電子秤的秤盤上沒有放任何物件時，讀數是 0.3 g。這個誤差屬於',
    r'An electronic balance reads 0.3 g when nothing is placed on its pan. This error is',
    ('系統誤差，不能用多次量度取平均值來減少。', 'a systematic error, which cannot be reduced by taking the average of repeated readings.'),
    [('隨機誤差，可以用多次量度取平均值來減少。', 'a random error, which can be reduced by taking the average of repeated readings.'),
     ('隨機誤差，不能用多次量度取平均值來減少。', 'a random error, which cannot be reduced by taking the average of repeated readings.'),
     ('系統誤差，可以用多次量度取平均值來減少。', 'a systematic error, which can be reduced by taking the average of repeated readings.')],
    r'零點誤差令每一個讀數都偏大 0.3 g，方向及大小固定，是系統誤差。取平均值不能消除它，要把電子秤歸零或從讀數中減去 0.3 g。',
    r'A zero error makes every reading 0.3 g too large, always in the same direction by the same amount, so it is systematic. Averaging cannot remove it; the balance must be zeroed or 0.3 g subtracted from each reading.'))

# 7 中：負零點誤差（附圖）
z7, r7 = -0.2, 45.8
Q.append(mc(2,
    r'一個電子秤的秤盤上沒有物件時，顯示的讀數如圖 (a) 所示。把一個金屬塊放在秤盤上後，讀數如圖 (b) 所示。金屬塊的真正質量是多少？',
    r'With nothing on its pan, an electronic balance shows the reading in Figure (a). When a metal block is placed on the pan, the reading is as shown in Figure (b). What is the true mass of the metal block?',
    dp(r7 - z7, 1) + ' g', [dp(r7 + z7, 1) + ' g', dp(r7, 1) + ' g', dp(r7 - 2 * z7, 1) + ' g'],
    r'零點讀數是 $-0.2$ g，即每個讀數都偏小 0.2 g。真正質量 $=45.8-(-0.2)=%s$ g。%s g 是把正負號弄錯；%s g 沒有修正零點誤差；%s g 把修正值加了兩次。' % (dp(r7 - z7, 1), dp(r7 + z7, 1), dp(r7, 1), dp(r7 - 2 * z7, 1)),
    r'The zero reading is $-0.2$ g, so every reading is 0.2 g too small. True mass $=45.8-(-0.2)=%s$ g. %s g has the sign wrong; %s g ignores the zero error; %s g applies the correction twice.' % (dp(r7 - z7, 1), dp(r7 + z7, 1), dp(r7, 1), dp(r7 - 2 * z7, 1)),
    fig_zh=pair(balance('-0.2 g'), balance('45.8 g', '金屬塊'), 5.0, 2.0, -0.4),
    fig_en=pair(balance('-0.2 g'), balance('45.8 g', 'block'), 5.0, 2.0, -0.4)))

# 8 中：從上方讀量筒
Q.append(mc(2,
    r'一名學生讀取量筒內水的體積時，眼睛高於水面的彎月面底部，向下斜看。他的讀數會',
    r'When reading the volume of water in a measuring cylinder, a student’s eye is above the bottom of the meniscus and he looks down at an angle. His reading will be',
    ('偏大。', 'too large.'), [('偏小。', 'too small.'), ('正確，因為彎月面是平的。', 'correct, because the meniscus is flat.'), ('時而偏大時而偏小，視乎水的多少。', 'sometimes too large and sometimes too small, depending on the amount of water.')],
    r'刻度在量筒前面，彎月面在量筒中央。眼睛在上方向下斜看時，視線在比彎月面更高的位置穿過刻度，所以讀數偏大。這是視差，眼睛應與彎月面底部同一水平。',
    r'The scale is on the front of the cylinder while the meniscus is at its centre. Looking down from above, the line of sight crosses the scale at a point higher than the meniscus, so the reading is too large. This is parallax; the eye should be level with the bottom of the meniscus.'))

# 9 易：量筒讀數（附圖）
v9 = 34
Q.append(mc(1,
    r'下圖顯示量筒內的水。水的體積是多少？',
    r'The figure shows water in a measuring cylinder. What is the volume of the water?',
    r'34 cm$^3$', [r'32 cm$^3$', r'36 cm$^3$', r'17 cm$^3$'],
    r'每小格代表 2 cm$^3$（每 10 cm$^3$ 分 5 小格）。彎月面底部在 30 之上 2 小格，即 34 cm$^3$。17 cm$^3$ 是以為每小格 1 cm$^3$ 而只數小格；32、36 cm$^3$ 是數錯小格或讀彎月面邊緣。',
    r'Each small division is 2 cm$^3$ (5 divisions per 10 cm$^3$). The bottom of the meniscus is 2 divisions above 30, i.e. 34 cm$^3$. 17 cm$^3$ counts divisions as 1 cm$^3$ each; 32 and 36 cm$^3$ come from miscounting or reading the edge of the meniscus.',
    fig=cylinder(v9, vmax=50, div=2, lab=10)))

# 10 易：量角器（附圖）
a10 = 52
Q.append(mc(1,
    r'用量角器量度兩條直線之間的角，如下圖所示。其中一條線沿量角器的 0° 線。兩條線之間的角是多少？',
    r'A protractor is used to measure the angle between two straight lines, as shown. One line lies along the 0° line of the protractor. What is the angle between the two lines?',
    '%d°' % a10, ['%d°' % (180 - a10), '%d°' % (a10 - 2), '%d°' % (90 - a10)],
    r'由與 0° 線重合的一邊開始讀，用外圈刻度：%d°。%d° 是讀錯了內圈刻度；其他答案是數錯小格或用了 $90^\circ-%d^\circ$。' % (a10, 180 - a10, a10),
    r'Read from the scale that starts at 0° on the line along the base, i.e. the outer scale: %d°. %d° comes from reading the inner scale; the others come from miscounting divisions or using $90^\circ-%d^\circ$.' % (a10, 180 - a10, a10),
    fig=protractor(a10)))

# 11 中：剔除異常值求平均
d11 = [1.52, 1.48, 1.95, 1.50, 1.54]
good = [x for x in d11 if x != 1.95]
m11 = sum(good) / len(good)
mall = sum(d11) / len(d11)
Q.append(mc(2,
    r'一名學生五次量度一粒彈珠由斜面頂部滾到底部所需的時間，讀數如下：1.52 s、1.48 s、1.95 s、1.50 s、1.54 s。所需時間的最佳估計值是多少？',
    r'A student measures five times the time taken for a marble to roll from the top to the bottom of a slope. The readings are 1.52 s, 1.48 s, 1.95 s, 1.50 s and 1.54 s. What is the best estimate of the time taken?',
    dp(m11, 2) + ' s', [dp(mall, 2) + ' s', '1.95 s', dp(m11, 1) + ' s'],
    r'1.95 s 與其他讀數相差太遠，是異常讀數，應剔除。平均值 $=\dfrac{1.52+1.48+1.50+1.54}{4}=%s$ s。%s s 是把異常讀數也計算在內；%s s 有效數字不足。' % (dp(m11, 2), dp(mall, 2), dp(m11, 1)),
    r'1.95 s is far from the others; it is an anomalous reading and should be discarded. Mean $=\dfrac{1.52+1.48+1.50+1.54}{4}=%s$ s. %s s includes the anomalous reading; %s s has too few significant figures.' % (dp(m11, 2), dp(mall, 2), dp(m11, 1))))
assert dp(m11, 2) == '1.51'

# 12 中：百分誤差（量 20 次擺動）
t12, e12, n12 = 31.6, 0.2, 20
pe = e12 / t12 * 100
pe_wrong = e12 / (t12 / n12) * 100
Q.append(mc(2,
    r'一名學生用秒錶量得一個單擺擺動 20 次所需的時間是 31.6 s。若反應時間引致的估計誤差是 0.2 s，所量時間的百分誤差約是多少？',
    r'A student uses a stop-watch and finds that a pendulum takes 31.6 s for 20 oscillations. If the estimated error due to reaction time is 0.2 s, what is the approximate percentage error of the time measured?',
    sf(pe, 2) + r'\%', [sf(pe_wrong, 3) + r'\%', sf(pe * 10, 2) + r'\%', sf(pe / 10, 2) + r'\%'],
    r'百分誤差 $=\dfrac{0.2}{31.6}\times100\%%=%s\%%$。%s\%% 是錯誤地用一次擺動的時間 $31.6\div20$ 作分母；另外兩個答案是小數點位置錯。' % (sf(pe, 2), sf(pe_wrong, 3)),
    r'Percentage error $=\dfrac{0.2}{31.6}\times100\%%=%s\%%$. %s\%% wrongly uses the time for one oscillation, $31.6\div20$, as the denominator; the other two have the decimal point misplaced.' % (sf(pe, 2), sf(pe_wrong, 3))))

# 13 中：判斷：哪些減少隨機誤差影響
Q.append(mc(2,
    r'一名學生用秒錶量度一個單擺的週期。以下哪些做法可以減少隨機誤差對結果的影響？\\(1) 重複量度多次，然後取平均值\\(2) 開始前檢查秒錶是否歸零\\(3) 量度 20 次擺動所需的時間，再除以 20',
    r'A student uses a stop-watch to measure the period of a pendulum. Which of the following can reduce the effect of random errors on the result?\\(1) repeating the measurement several times and taking the average\\(2) checking that the stop-watch reads zero before starting\\(3) measuring the time for 20 oscillations and dividing by 20',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 取平均值令偏大及偏小的讀數互相抵消；(3) 反應時間引致的誤差分攤到 20 次擺動，百分誤差減至約 $\dfrac{1}{20}$。(2) 處理的是零點誤差，屬系統誤差。',
    r'(1) Averaging lets readings that are too large and too small cancel out; (3) the reaction-time error is shared among 20 oscillations, so the percentage error becomes about $\dfrac{1}{20}$. (2) deals with a zero error, which is systematic.'))

# 14 中：判斷：哪些是系統誤差
Q.append(mc(2,
    r'以下哪些情況會引致系統誤差？\\(1) 一把米尺的零端磨損了，學生仍由尺的末端開始量度\\(2) 一名學生每次按停秒錶的快慢都不同\\(3) 一支溫度計放在冰水混合物中時讀數是 1 °C',
    r'Which of the following would cause a systematic error?\\(1) The zero end of a metre rule is worn, but a student still measures from the end of the rule.\\(2) A student presses the stop button of a stop-watch at a different speed each time.\\(3) A thermometer reads 1 °C when placed in an ice-water mixture.',
    st('13'), [st('12'), st('23'), st('123')],
    r'(1) 每次讀數都偏大同一數值；(3) 每次讀數都偏高 1 °C：兩者都是系統誤差。(2) 反應時間每次不同，令讀數隨機地偏大或偏小，是隨機誤差。',
    r'(1) every reading is too large by the same amount; (3) every reading is 1 °C too high: both are systematic errors. (2) the reaction time varies, making readings randomly too large or too small, which is a random error.'))

# 15 中：精確 vs 準確
Q.append(mc(2,
    r'一條金屬棒的真正長度是 50.0 cm。一名學生量得四個讀數：48.6 cm、48.7 cm、48.6 cm、48.7 cm。以下哪一項最能描述這組讀數？',
    r'The true length of a metal rod is 50.0 cm. A student obtains four readings: 48.6 cm, 48.7 cm, 48.6 cm and 48.7 cm. Which of the following best describes this set of readings?',
    ('精確但不準確', 'precise but not accurate'),
    [('準確但不精確', 'accurate but not precise'), ('既精確又準確', 'both precise and accurate'), ('既不精確也不準確', 'neither precise nor accurate')],
    r'讀數彼此非常接近（相差只有 0.1 cm），所以精確；但全部都比真正值小約 1.4 cm，所以不準確，很可能有系統誤差。',
    r'The readings are very close to one another (within 0.1 cm), so they are precise; but all are about 1.4 cm below the true value, so they are not accurate. A systematic error is likely.'))

# 16 中：撲克牌厚度（附圖）
b0, b1, nc = 10.20, 11.76, 52
th = (b1 - b0) / nc
Q.append(mc(3,
    r'一名學生把一副 52 張相同的撲克牌疊起，放在一把有 mm 刻度的直尺旁，牌疊底部對準 10.20 cm，頂部對準 11.76 cm。每張撲克牌的厚度是多少？',
    r'A student stacks a pack of 52 identical playing cards beside a ruler with mm graduations. The bottom of the stack is at 10.20 cm and the top is at 11.76 cm. What is the thickness of each card?',
    sf(th * 10, 3) + ' mm', [sf(b1 / nc * 10, 3) + ' mm', sf(th, 3) + ' mm', sf(th * 100, 3) + ' mm'],
    r'牌疊高度 $=11.76-10.20=1.56$ cm $=15.6$ mm。每張厚度 $=\dfrac{15.6}{52}=%s$ mm。%s mm 是沒有減去底部讀數；%s mm 是以 cm 計的數值卻寫成 mm；%s mm 是換算錯了 10 倍。' % (sf(th * 10, 3), sf(b1 / nc * 10, 3), sf(th, 3), sf(th * 100, 3)),
    r'Height of stack $=11.76-10.20=1.56$ cm $=15.6$ mm. Thickness of each card $=\dfrac{15.6}{52}=%s$ mm. %s mm forgets to subtract the bottom reading; %s mm is the value in cm with the unit mm; %s mm is out by a factor of 10.' % (sf(th * 10, 3), sf(b1 / nc * 10, 3), sf(th, 3), sf(th * 100, 3))))

# 17 中：磨損直尺（附圖）
w0, w1 = 0.2, 8.47
Q.append(mc(2,
    r'一把直尺的左端磨損了，尺的末端在 0.2 cm 刻度的位置。一名學生把一支螺絲的一端對準尺的末端，另一端的讀數如圖所示。螺絲的真正長度是多少？',
    r'The left end of a ruler is worn, so that the end of the ruler is at the 0.2 cm mark. A student places one end of a screw at the end of the ruler and the other end reads as shown. What is the true length of the screw?',
    dp(w1 - w0, 2) + ' cm', [dp(w1 + w0, 2) + ' cm', dp(w1, 2) + ' cm', dp(w1 - w0, 1) + ' cm'],
    r'螺絲由 0.20 cm 延伸至 8.47 cm，長度 $=8.47-0.20=%s$ cm。%s cm 是把修正加了上去；%s cm 沒有修正；%s cm 少了估計位。' % (dp(w1 - w0, 2), dp(w1 + w0, 2), dp(w1, 2), dp(w1 - w0, 1)),
    r'The screw extends from 0.20 cm to 8.47 cm, so its length $=8.47-0.20=%s$ cm. %s cm adds the correction instead; %s cm ignores it; %s cm drops the estimated digit.' % (dp(w1 - w0, 2), dp(w1 + w0, 2), dp(w1, 2), dp(w1 - w0, 1)),
    fig=ruler(0.2, 9.4, objs=[(0.2, 8.47, 0.4)], u=1.0, worn=True)))

# 18 易：光閘的好處
Q.append(mc(1,
    r'量度一部快速移動的小車通過兩點所需的時間時，用光閘和計時器比用手按秒錶較好，主要原因是',
    r'When measuring the time taken for a fast-moving trolley to pass two points, a light gate with a timer is better than a hand-operated stop-watch mainly because',
    ('光閘自動計時，沒有人的反應時間所引致的誤差。', 'the light gate times automatically, so there is no error due to human reaction time.'),
    [('光閘令小車移動得較穩定。', 'the light gate makes the trolley move more steadily.'),
     ('光閘可以同時量度小車的質量。', 'the light gate can also measure the mass of the trolley.'),
     ('光閘可以減少直尺的零點誤差。', 'the light gate reduces the zero error of the ruler.')],
    r'時間很短時，人的反應時間（約 0.2 s）相對所量時間很大。光閘在光束被遮擋時自動開始及停止計時，消除了反應時間的誤差。',
    r'For a short time interval, human reaction time (about 0.2 s) is large compared with the time measured. A light gate starts and stops timing automatically when its beam is blocked, removing the reaction-time error.'))

# 19 易：四捨五入至 2 s.f.
Q.append(mc(2,
    r'把 0.009 649 s 寫成 2 位有效數字。',
    r'Write 0.009 649 s to 2 significant figures.',
    '0.0096 s', ['0.0097 s', '0.010 s', '0.00965 s'],
    r'首兩個有效數字是 9 和 6，下一個數字是 4（小於 5），不進位：0.0096 s。0.0097 s 是錯誤地先把 49 進位為 5 再進位；0.010 s 只取了 1 位後再補 0；0.00965 s 有 3 位。',
    r'The first two significant digits are 9 and 6; the next digit is 4 (less than 5), so do not round up: 0.0096 s. 0.0097 s comes from rounding twice (49 → 5 → up); 0.010 s keeps only 1 s.f.; 0.00965 s has 3 s.f.'))

# 20 中：長方體水缸體積的有效數字
l20, w20, h20 = 1.20, 0.85, 0.600
V20 = l20 * w20 * h20
Q.append(mc(2,
    r'一個長方體水缸的內部長度、闊度和高度分別量得 1.20 m、0.85 m 和 0.600 m。以下哪一項以最恰當的有效數字表示水缸的容積？',
    r'The inside length, width and height of a rectangular tank are measured to be 1.20 m, 0.85 m and 0.600 m. Which of the following gives the capacity of the tank to the most appropriate number of significant figures?',
    sf(V20, 2) + r' m$^3$', [sf(V20, 3) + r' m$^3$', sf(V20, 1) + r' m$^3$', sf(V20, 4) + r' m$^3$'],
    r'$V=1.20\times0.85\times0.600=%s$ m$^3$。數據中有效數字最少的是 0.85 m（2 位），所以答案取 2 位：%s m$^3$。' % ('%.4f' % V20, sf(V20, 2)),
    r'$V=1.20\times0.85\times0.600=%s$ m$^3$. The datum with the fewest significant figures is 0.85 m (2 s.f.), so the answer is given to 2 s.f.: %s m$^3$.' % ('%.4f' % V20, sf(V20, 2))))

# 21 難：零點誤差 + 平均
z21 = 0.5
r21 = [52.3, 52.5, 52.4, 52.6, 52.2]
m21 = sum(r21) / 5
Q.append(mc(3,
    r'一個電子秤沒有物件時的讀數是 0.5 g。一名學生用它量度同一個蘋果的質量五次，讀數如下：52.3 g、52.5 g、52.4 g、52.6 g、52.2 g。蘋果質量的最佳估計值是多少？',
    r'An electronic balance reads 0.5 g with nothing on it. A student uses it to measure the mass of the same apple five times, obtaining 52.3 g, 52.5 g, 52.4 g, 52.6 g and 52.2 g. What is the best estimate of the mass of the apple?',
    dp(m21 - z21, 1) + ' g', [dp(m21 + z21, 1) + ' g', dp(m21, 1) + ' g', dp(m21 - 2 * z21, 1) + ' g'],
    r'平均讀數 $=%s$ g（減少隨機誤差），再減去零點讀數 0.5 g（修正系統誤差）：$%s-0.5=%s$ g。%s g 是加上了 0.5 g；%s g 沒有修正零點誤差；%s g 減了兩次。' % (dp(m21, 1), dp(m21, 1), dp(m21 - z21, 1), dp(m21 + z21, 1), dp(m21, 1), dp(m21 - 2 * z21, 1)),
    r'Mean reading $=%s$ g (reducing random error); then subtract the zero reading 0.5 g (correcting the systematic error): $%s-0.5=%s$ g. %s g adds 0.5 g; %s g ignores the zero error; %s g subtracts it twice.' % (dp(m21, 1), dp(m21, 1), dp(m21 - z21, 1), dp(m21 + z21, 1), dp(m21, 1), dp(m21 - 2 * z21, 1))))

# 22 易：電子秤歸零鍵
Q.append(mc(1,
    r'一名學生把一個空燒杯放在電子秤上，然後按下「歸零」（tare）鍵，再把水倒進燒杯。這樣做的目的是',
    r'A student puts an empty beaker on an electronic balance, presses the "tare" (zero) button, and then pours water into the beaker. The purpose of doing this is',
    ('令電子秤直接顯示水的質量。', 'to let the balance show the mass of the water directly.'),
    [('令讀數更多位有效數字。', 'to give the reading more significant figures.'),
     ('減少水的蒸發。', 'to reduce evaporation of the water.'),
     ('令電子秤可以量度較重的物件。', 'to let the balance measure heavier objects.')],
    r'按下歸零鍵後，燒杯的質量被當作零，之後的讀數就是燒杯內水的質量。',
    r'After taring, the mass of the beaker is treated as zero, so later readings give the mass of the water in the beaker.'))

# 23 易：溫度計讀數（figlib）
v23 = 34
Q.append(mc(1,
    r'下圖顯示一支液體溫度計的一部分。溫度計的讀數是多少？',
    r'The figure shows part of a liquid-in-glass thermometer. What is the reading of the thermometer?',
    '%d °C' % v23, ['%d °C' % (v23 - 2), '%d °C' % (v23 + 3), '27 °C'],
    r'20 °C 至 30 °C 之間有 5 小格，每小格 2 °C。液柱頂在 30 °C 之上 2 小格：$30+2\times2=34$ °C。27 °C 是以為每小格 1 °C（$20+7$）；其他答案是數錯小格。',
    r'There are 5 small divisions between 20 °C and 30 °C, so each is 2 °C. The top of the liquid column is 2 divisions above 30 °C: $30+2\times2=34$ °C. 27 °C assumes 1 °C per division ($20+7$); the others come from miscounting.',
    fig=thermo_fig(20, 40, v23)))

# 24 易：夾萬夾子質量
Q.append(mc(1,
    r'一個電子秤只能讀至 0.1 g，一個萬字夾的質量約 0.4 g。要較準確地求得一個萬字夾的質量，以下哪一個做法最恰當？',
    r'An electronic balance reads only to 0.1 g, and a paper clip has a mass of about 0.4 g. Which of the following is the most suitable way to find the mass of one paper clip more accurately?',
    ('量度 100 個相同萬字夾的總質量，再除以 100。', 'Measure the total mass of 100 identical paper clips and divide by 100.'),
    [('把一個萬字夾放在秤上，量度一次。', 'Put one paper clip on the balance and measure once.'),
     ('把一個萬字夾放在燒杯內量度。', 'Put one paper clip in a beaker and measure.'),
     ('改用一個可量度 5 kg 的磅。', 'Use a scale that can measure up to 5 kg instead.')],
    r'0.1 g 的誤差相對 0.4 g 很大（約 25%）。量 100 個萬字夾的總質量（約 40 g），同樣的 0.1 g 誤差只佔約 0.25%，平均到每個萬字夾便準確得多。',
    r'An error of 0.1 g is large compared with 0.4 g (about 25%). The total mass of 100 clips is about 40 g, so the same 0.1 g error is only about 0.25%, and the mass per clip is far more accurate.'))

# 25 易：直尺側放
Q.append(mc(1,
    r'用直尺量度一張卡紙的長度時，應把直尺側放，令刻度緊貼卡紙。這樣做主要是為了',
    r'When measuring the length of a card with a ruler, the ruler should be placed on its edge so that the scale touches the card. This is mainly to',
    ('減少視差。', 'reduce parallax error.'),
    [('減少零點誤差。', 'reduce zero error.'), ('令直尺不容易移動。', 'stop the ruler from moving.'), ('增加讀數的有效數字。', 'increase the number of significant figures in the reading.')],
    r'直尺的刻度與物件之間有距離時，眼睛位置稍有不同，讀數便不同（視差）。刻度緊貼物件可減少視差。',
    r'If there is a gap between the scale and the object, a slightly different eye position gives a different reading (parallax). Having the scale touch the object reduces parallax error.'))

# 26 中：判斷：隨機 / 系統誤差的特性
Q.append(mc(2,
    r'以下哪些有關誤差的陳述是正確的？\\(1) 隨機誤差令讀數分佈在真正值的兩邊。\\(2) 系統誤差令所有讀數都向同一方向偏離真正值。\\(3) 重複量度並取平均值可以減少系統誤差。',
    r'Which of the following statements about errors are correct?\\(1) Random errors make readings scatter on both sides of the true value.\\(2) Systematic errors make all readings deviate from the true value in the same direction.\\(3) Repeating measurements and taking the average can reduce systematic errors.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1)、(2) 正確。(3) 錯：系統誤差令每個讀數都偏向同一方向，取平均值不能抵消，只能減少隨機誤差。',
    r'(1) and (2) are correct. (3) is wrong: a systematic error shifts every reading in the same direction, so averaging cannot cancel it; averaging only reduces random errors.'))

# 27 難：兩組讀數比較
A27 = [49.1, 49.2, 49.1, 49.2]
B27 = [50.4, 49.6, 50.3, 49.7]
mA, mB = sum(A27) / 4, sum(B27) / 4
Q.append(mc(3,
    r'一條木棒的真正長度是 50.0 cm。學生甲和學生乙各量度四次，讀數如下：\\甲：49.1 cm、49.2 cm、49.1 cm、49.2 cm\\乙：50.4 cm、49.6 cm、50.3 cm、49.7 cm\\以下哪些陳述是正確的？\\(1) 甲的讀數較乙的精確。\\(2) 乙的平均值較甲的準確。\\(3) 甲的量度很可能有系統誤差。',
    r'The true length of a wooden rod is 50.0 cm. Students X and Y each measure it four times:\\X: 49.1 cm, 49.2 cm, 49.1 cm, 49.2 cm\\Y: 50.4 cm, 49.6 cm, 50.3 cm, 49.7 cm\\Which of the following statements are correct?\\(1) X’s readings are more precise than Y’s.\\(2) Y’s mean is more accurate than X’s.\\(3) X’s measurement probably has a systematic error.',
    st('123'), [st('12'), st('13'), st('23')],
    r'甲的讀數只相差 0.1 cm，較乙的（相差 0.8 cm）精確，(1) 對。平均值：甲 $%s$ cm，乙 $%s$ cm，乙較接近 50.0 cm，(2) 對。甲每個讀數都偏小約 0.85 cm，很可能有系統誤差，(3) 對。' % (dp(mA, 2), dp(mB, 2)),
    r'X’s readings differ by only 0.1 cm, more precise than Y’s (spread 0.8 cm), so (1) is correct. Means: X $%s$ cm, Y $%s$ cm; Y’s is closer to 50.0 cm, so (2) is correct. Every reading of X is about 0.85 cm too small, suggesting a systematic error, so (3) is correct.' % (dp(mA, 2), dp(mB, 2))))
assert abs(mB - 50.0) < 1e-9

# 28 中：減少百分誤差的最佳方法
Q.append(mc(3,
    r'一名學生用秒錶量度一部玩具車走過 2.00 m 所需的時間，量得約 1.6 s。他的反應時間約為 0.2 s。以下哪一個改動最能減少所量時間的百分誤差？',
    r'A student uses a stop-watch to measure the time taken for a toy car to travel 2.00 m and obtains about 1.6 s. His reaction time is about 0.2 s. Which of the following changes would best reduce the percentage error of the time measured?',
    ('量度玩具車走過 8.00 m 所需的時間', 'measuring the time taken for the car to travel 8.00 m'),
    [('改用一個可讀至 0.001 s 的秒錶', 'using a stop-watch that reads to 0.001 s'),
     ('改用一把有 mm 刻度的捲尺量度 2.00 m', 'measuring the 2.00 m with a tape measure with mm graduations'),
     ('令玩具車行駛得較快', 'making the toy car move faster')],
    r'主要誤差來自 0.2 s 的反應時間。量度較長的距離，時間約為 6.4 s，0.2 s 只佔約 3%（原本約 13%）。秒錶讀數再精細也不能消除反應時間；車行得較快令時間更短，百分誤差更大。',
    r'The main error is the 0.2 s reaction time. Over a longer distance the time is about 6.4 s, so 0.2 s is only about 3% (instead of about 13%). A finer stop-watch cannot remove reaction time; a faster car gives a shorter time and a larger percentage error.'))

# 29 易：科學記數法的有效數字
Q.append(mc(1,
    r'$3.0\times10^{5}$ m 有多少位有效數字？',
    r'How many significant figures does $3.0\times10^{5}$ m have?',
    '2', ['1', '5', '6'],
    r'科學記數法中只看前面的數字 3.0，有 2 位有效數字；$10^{5}$ 不影響有效數字的數目。',
    r'In scientific notation only the number in front, 3.0, counts: 2 significant figures. The factor $10^{5}$ does not affect the number of significant figures.'))

# 30 中：兩木塊夾球量直徑（附圖）
k0, k1 = 2.50, 6.35
dd = k1 - k0
Q.append(mc(2,
    r'一名學生把一個球放在兩塊木塊之間，木塊緊貼着球，並把木塊和球放在一把有 mm 刻度的直尺上，如下圖所示。球的直徑是多少？',
    r'A student places a ball between two wooden blocks touching the ball, on a ruler with mm graduations, as shown. What is the diameter of the ball?',
    dp(dd, 2) + ' cm', [dp(dd, 1) + ' cm', dp(k1, 2) + ' cm', dp(dd + 1, 2) + ' cm'],
    r'兩塊木塊內側的讀數分別是 2.50 cm 和 6.35 cm。直徑 $=6.35-2.50=%s$ cm。%s cm 少了估計位；%s cm 沒有減去左邊讀數；%s cm 是讀錯了 cm 刻度。' % (dp(dd, 2), dp(dd, 1), dp(k1, 2), dp(dd + 1, 2)),
    r'The inner faces of the blocks are at 2.50 cm and 6.35 cm. Diameter $=6.35-2.50=%s$ cm. %s cm drops the estimated digit; %s cm forgets to subtract the left reading; %s cm misreads the cm scale.' % (dp(dd, 2), dp(dd, 1), dp(k1, 2), dp(dd + 1, 2)),
    fig=ruler(1, 8, blocks=(k0, k1), marbles=(k0, dd, 1))))

# 31 難：計數是準確的
m31, n31 = 104.6, 20
Q.append(mc(3,
    r'一名學生量得 20 粒相同的彈珠的總質量是 104.6 g。以下哪一項以最恰當的有效數字表示每粒彈珠的質量？',
    r'A student finds that the total mass of 20 identical marbles is 104.6 g. Which of the following gives the mass of one marble to the most appropriate number of significant figures?',
    '%.3f g' % (m31 / n31), [sf(m31 / n31, 2) + ' g', sf(m31 / n31, 1) + ' g', '%.4f g' % (m31 / n31)],
    r'$\dfrac{104.6}{20}=5.230$ g。「20 粒」是數出來的準確數目，不限制有效數字；量得的質量有 4 位有效數字，所以答案寫 %s g。%s g 是錯誤地以為 20 只有 2 位有效數字；%s g 是以為 20 只有 1 位有效數字；%s g 的有效數字比數據多。' % ('%.3f' % (m31 / n31), sf(m31 / n31, 2), sf(m31 / n31, 1), '%.4f' % (m31 / n31)),
    r'$\dfrac{104.6}{20}=5.230$ g. "20 marbles" is an exact count and does not limit the significant figures; the measured mass has 4 s.f., so the answer is %s g. %s g wrongly treats 20 as having only 2 s.f.; %s g treats 20 as having only 1 s.f.; %s g has more significant figures than the data.' % ('%.3f' % (m31 / n31), sf(m31 / n31, 2), sf(m31 / n31, 1), '%.4f' % (m31 / n31))))

# 32 難：比較百分誤差
cands = [('12.0 s', 12.0, 0.2, ('以手按秒錶量得', 'hand-timed with a stop-watch')),
         ('1.20 s', 1.20, 0.01, ('以光閘計時器量得', 'timed with a light gate')),
         ('45.0 cm', 45.0, 0.5, ('以只有 cm 刻度的捲尺量得', 'measured with a tape marked in cm only')),
         ('3.25 cm', 3.25, 0.05, ('以有 mm 刻度的直尺量得', 'measured with a ruler with mm graduations'))]
pes = [e / v * 100 for (_, v, e, _) in cands]
best = min(range(4), key=lambda i: pes[i])
assert best == 1
opt = lambda c: ('%s（%s，估計誤差 %s）' % (c[0], c[3][0], ('%g' % c[2]) + (' s' if 's' in c[0] else ' cm')),
                 '%s (%s, estimated error %s)' % (c[0], c[3][1], ('%g' % c[2]) + (' s' if 's' in c[0] else ' cm')))
others = [opt(cands[i]) for i in (0, 2, 3)]
Q.append(mc(3,
    r'以下哪一個量度的百分誤差最小？',
    r'Which of the following measurements has the smallest percentage error?',
    opt(cands[1]), others,
    r'百分誤差 = 估計誤差 ÷ 量得數值：12.0 s：%s\%%；1.20 s：%s\%%；45.0 cm：%s\%%；3.25 cm：%s\%%。最小的是 1.20 s（光閘）。量得的數值大不一定百分誤差小，要同時看估計誤差。' % tuple(sf(p, 2) for p in pes),
    r'Percentage error = estimated error ÷ measured value: 12.0 s: %s\%%; 1.20 s: %s\%%; 45.0 cm: %s\%%; 3.25 cm: %s\%%. The smallest is 1.20 s (light gate). A larger measured value does not necessarily mean a smaller percentage error; the estimated error matters too.' % tuple(sf(p, 2) for p in pes)))

# 33 易：秒錶讀數記錄
Q.append(mc(2,
    r'一個可讀至 0.01 s 的數字秒錶顯示 12.30。以下哪一項是最恰當的記錄？',
    r'A digital stop-watch reading to 0.01 s shows 12.30. Which of the following is the most appropriate record?',
    '12.30 s', ['12.3 s', '12.300 s', '12 s'],
    r'秒錶讀至 0.01 s，記錄應保留到小數點後兩位，最後的 0 也要寫：12.30 s。12.3 s 和 12 s 丟失了精確度；12.300 s 寫了秒錶沒有顯示的位。',
    r'The stop-watch reads to 0.01 s, so the record should keep two decimal places, including the final zero: 12.30 s. 12.3 s and 12 s lose precision; 12.300 s adds a digit the stop-watch does not show.'))

# =====================================================================
# meas：SQ（20）
# =====================================================================
# SQ1 易：直尺讀數（附圖）
e0, e1 = 2.00, 6.85
Q.append(sq(1,
    r'一名學生用一把有 mm 刻度的直尺量度一塊木塊的長度，如下圖所示。',
    r'A student measures the length of a wooden block with a ruler with mm graduations, as shown below.',
    [P(1, 1, r'寫出這把直尺的最小刻度。', r'State the smallest division of the ruler.',
       r'1 mm（0.1 cm）', r'1 mm (0.1 cm)', '1A'),
     P(2, 2, r'求木塊的長度，答案以 cm 為單位。', r'Find the length of the block in cm.',
       r'左端 2.00 cm，右端 6.85 cm \quad 1M\\長度 $=6.85-2.00=%s$ cm \quad 1A' % dp(e1 - e0, 2),
       r'Left end 2.00 cm, right end 6.85 cm \quad 1M\\Length $=6.85-2.00=%s$ cm \quad 1A' % dp(e1 - e0, 2), '1M+1A'),
     P(1, 2, r'讀數時，眼睛應放在甚麼位置？為甚麼？', r'Where should the eye be placed when taking a reading? Why?',
       r'眼睛應在木塊末端的正上方（視線與直尺垂直），以避免視差。\quad 1',
       r'The eye should be directly above the end of the block (line of sight perpendicular to the ruler) to avoid parallax error. \quad 1', '1')],
    fig=ruler(1, 8, objs=[(e0, e1, 0.6)])))

# SQ2 中：單擺 20 次擺動時間表
tr = [28.6, 28.9, 28.4, 31.2]
ok = tr[:3]
m2 = sum(ok) / 3
Q.append(sq(2,
    r'一名學生用秒錶量度一個單擺擺動 20 次所需的時間，四次的讀數記錄在下表。',
    r'A student uses a stop-watch to measure the time for 20 oscillations of a pendulum. The four readings are recorded in the table below.',
    [P(2, 2, r'哪一個讀數應該剔除？解釋你的答案。', r'Which reading should be discarded? Explain your answer.',
       r'31.2 s \quad 1A\\它與其他讀數相差太遠（約 2.5 s），是異常讀數（例如數錯擺動次數）。\quad 1',
       r'31.2 s \quad 1A\\It differs from the other readings by far too much (about 2.5 s); it is an anomalous reading (e.g. the oscillations were miscounted). \quad 1', '1A+1'),
     P(2, 2, r'求擺動 20 次所需時間的平均值。', r'Find the mean time for 20 oscillations.',
       r'平均值 $=\dfrac{28.6+28.9+28.4}{3}$ \quad 1M\\$=%s$ s \quad 1A' % dp(m2, 1),
       r'Mean $=\dfrac{28.6+28.9+28.4}{3}$ \quad 1M\\$=%s$ s \quad 1A' % dp(m2, 1), '1M+1A'),
     P(1, 1, r'求單擺的週期（擺動一次所需的時間）。', r'Find the period of the pendulum (time for one oscillation).',
       r'週期 $=\dfrac{%s}{20}=%s$ s \quad 1A' % (dp(m2, 1), sf(m2 / 20, 3)),
       r'Period $=\dfrac{%s}{20}=%s$ s \quad 1A' % (dp(m2, 1), sf(m2 / 20, 3)), '1A'),
     P(1, 2, r'解釋為何量度 20 次擺動而不是只量度 1 次擺動的時間。', r'Explain why the time for 20 oscillations, rather than 1 oscillation, is measured.',
       r'反應時間引致的誤差（約 0.2 s）分攤到 20 次擺動，百分誤差大大減少。\quad 1',
       r'The reaction-time error (about 0.2 s) is shared among 20 oscillations, so the percentage error is greatly reduced. \quad 1', '1')],
    fig_zh=table([('次數', ['1', '2', '3', '4']), ('20 次擺動的時間 / s', ['28.6', '28.9', '28.4', '31.2'])], hw=3.6, cw=1.2),
    fig_en=table([('trial', ['1', '2', '3', '4']), ('time for 20 oscillations / s', ['28.6', '28.9', '28.4', '31.2'])], hw=4.6, cw=1.2)))

# SQ3 中：排水法求石塊體積（兩個量筒圖）
vb, va = 32, 48
fig3 = pair(cylinder(vb, vmax=60, div=2, lab=10), cylinder(va, vmax=60, div=2, lab=10, stone=True), 3.2, 0.65, -0.6)
Q.append(sq(2,
    r'一名學生用排水法量度一塊小石的體積。圖 (a) 顯示放入小石前量筒內的水，圖 (b) 顯示放入小石後的情況。',
    r'A student uses the displacement method to measure the volume of a small stone. Figure (a) shows the water in a measuring cylinder before the stone is put in; Figure (b) shows the situation after the stone is put in.',
    [P(2, 2, r'寫出圖 (a) 及圖 (b) 中量筒的讀數。', r'Write down the readings of the measuring cylinder in Figure (a) and Figure (b).',
       r'(a) %d cm$^3$ \quad 1A\\(b) %d cm$^3$ \quad 1A' % (vb, va), r'(a) %d cm$^3$ \quad 1A\\(b) %d cm$^3$ \quad 1A' % (vb, va), '1A+1A'),
     P(1, 1, r'求小石的體積。', r'Find the volume of the stone.',
       r'$%d-%d=%d$ cm$^3$ \quad 1A' % (va, vb, va - vb), r'$%d-%d=%d$ cm$^3$ \quad 1A' % (va, vb, va - vb), '1A'),
     P(2, 3, r'寫出兩個做這個實驗時應注意的地方。', r'State two precautions that should be taken in this experiment.',
       r'任意兩項，每項 1 分：眼睛與彎月面底部同一水平；讀彎月面底部；小石要完全浸沒在水中；輕輕放入小石，避免水濺出；小石上不應附有氣泡。',
       r'Any two, 1 mark each: eye level with the bottom of the meniscus; read the bottom of the meniscus; the stone must be fully immersed; lower the stone gently so that no water splashes out; no air bubbles should stick to the stone.', '1+1')],
    fig=fig3))

# SQ4 中：電子秤零點誤差
z4, r4 = 0.6, 86.4
Q.append(sq(2,
    r'一名學生發現實驗室的電子秤在秤盤上沒有物件時讀數是 0.6 g。他沒有理會，直接用它量得一個燒杯的讀數為 86.4 g。',
    r'A student finds that a laboratory electronic balance reads 0.6 g with nothing on its pan. Ignoring this, he uses it to measure a beaker and obtains a reading of 86.4 g.',
    [P(1, 1, r'這個誤差屬於隨機誤差還是系統誤差？', r'Is this error a random error or a systematic error?',
       r'系統誤差（零點誤差）\quad 1A', r'Systematic error (zero error) \quad 1A', '1A'),
     P(1, 1, r'求燒杯的真正質量。', r'Find the true mass of the beaker.',
       r'$86.4-0.6=%s$ g \quad 1A' % dp(r4 - z4, 1), r'$86.4-0.6=%s$ g \quad 1A' % dp(r4 - z4, 1), '1A'),
     P(1, 1, r'在量度前，他可以怎樣做以避免這個誤差？', r'What could he do before measuring to avoid this error?',
       r'按歸零鍵，令空秤盤的讀數為 0.0 g。\quad 1', r'Press the zero (tare) button so that the empty pan reads 0.0 g. \quad 1', '1'),
     P(2, 2, r'他的同學說：「多量幾次再取平均值，就可以消除這個誤差。」你是否同意？解釋你的答案。',
       r'His classmate says, "Measuring several times and taking the average will remove this error." Do you agree? Explain your answer.',
       r'不同意。\quad 1\\每個讀數都偏大 0.6 g，取平均值後平均值仍偏大 0.6 g；取平均只能減少隨機誤差。\quad 1',
       r'No. \quad 1\\Every reading is 0.6 g too large, so the mean is still 0.6 g too large; averaging only reduces random errors. \quad 1', '1+1')]))

# SQ5 難：精確與準確（表）
X5 = [1.512, 1.511, 1.513, 1.512]
Y5 = [1.495, 1.506, 1.502, 1.497]
mX, mY = sum(X5) / 4, sum(Y5) / 4
Q.append(sq(3,
    r'一個門框的真正闊度是 1.500 m。學生 X 和學生 Y 用不同的捲尺各量度四次，讀數如下表。',
    r'The true width of a door frame is 1.500 m. Students X and Y each measure it four times with different tape measures. The readings are shown in the table.',
    [P(2, 2, r'分別求 X 和 Y 的讀數的平均值。', r'Find the mean of the readings of X and of Y.',
       r'X：$%s$ m \quad 1A\\Y：$%s$ m \quad 1A' % (dp(mX, 3), dp(mY, 3)), r'X: $%s$ m \quad 1A\\Y: $%s$ m \quad 1A' % (dp(mX, 3), dp(mY, 3)), '1A+1A'),
     P(2, 2, r'誰的讀數較精確？誰的平均值較準確？', r'Whose readings are more precise? Whose mean is more accurate?',
       r'X 的讀數較精確（讀數之間只相差 0.002 m）。\quad 1\\Y 的平均值較準確（較接近 1.500 m）。\quad 1',
       r'X’s readings are more precise (they differ by only 0.002 m). \quad 1\\Y’s mean is more accurate (closer to 1.500 m). \quad 1', '1+1'),
     P(2, 2, r'X 的量度很可能有哪一類誤差？提出一個可能的原因。', r'What type of error does X’s measurement probably have? Suggest one possible cause.',
       r'系統誤差 \quad 1\\例如捲尺末端的金屬片鬆脫／彎曲，或由捲尺的 1 cm 刻度開始量度卻沒有減去，令每個讀數都偏大。\quad 1',
       r'Systematic error \quad 1\\e.g. the metal tab at the end of the tape is loose/bent, or X started from the 1 cm mark without subtracting it, so every reading is too large. \quad 1', '1+1')],
    fig_zh=table([('學生', ['讀數 1', '讀數 2', '讀數 3', '讀數 4']), ('X / m', ['1.512', '1.511', '1.513', '1.512']), ('Y / m', ['1.495', '1.506', '1.502', '1.497'])], hw=1.6, cw=1.5),
    fig_en=table([('student', ['reading 1', 'reading 2', 'reading 3', 'reading 4']), ('X / m', ['1.512', '1.511', '1.513', '1.512']), ('Y / m', ['1.495', '1.506', '1.502', '1.497'])], hw=1.6, cw=1.8)))

# SQ6 中：步行速率（秒錶圖）
d6, t6 = 20.0, 14.36
v6 = d6 / t6
pe6 = 0.2 / t6 * 100
Q.append(sq(2,
    r'一名學生用秒錶量度同學步行 20.0 m 所需的時間。量度結束時秒錶的顯示如下圖所示（格式為「分:秒」）。',
    r'A student uses a stop-watch to time a classmate walking 20.0 m. The display of the stop-watch at the end is shown below (format "minutes:seconds").',
    [P(1, 1, r'寫出所量得的時間。', r'Write down the time measured.', r'14.36 s \quad 1A', r'14.36 s \quad 1A', '1A'),
     P(2, 2, r'求同學的平均速率，答案取 3 位有效數字。', r'Find the average speed of the classmate, to 3 significant figures.',
       r'平均速率 $=\dfrac{20.0}{14.36}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v6, 3),
       r'Average speed $=\dfrac{20.0}{14.36}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v6, 3), '1M+1A'),
     P(1, 1, r'若反應時間引致的估計誤差為 0.2 s，求所量時間的百分誤差。', r'If the estimated error due to reaction time is 0.2 s, find the percentage error of the time measured.',
       r'$\dfrac{0.2}{14.36}\times100\%%=%s\%%$ \quad 1A' % sf(pe6, 2), r'$\dfrac{0.2}{14.36}\times100\%%=%s\%%$ \quad 1A' % sf(pe6, 2), '1A'),
     P(2, 3, r'提出兩個改善這個實驗的方法。', r'Suggest two ways to improve this experiment.',
       r'任意兩項，每項 1 分：量度較長的距離（例如 50.0 m）；重複量度多次取平均值；由同一位同學計時，並在同學越過起點及終點線時才按錶；用光閘代替人手計時。',
       r'Any two, 1 mark each: use a longer distance (e.g. 50.0 m); repeat several times and take the average; time when the classmate crosses the start and finish lines; use light gates instead of hand timing.', '1+1')],
    fig=stopwatch('00:14.36')))

# SQ7 中：一行彈珠量直徑（附圖）
g0, nm, dm = 1.20, 6, 1.60
g1 = g0 + nm * dm
Q.append(sq(2,
    r'一名學生把 6 粒相同的彈珠排成一行，夾在兩塊木塊之間，放在一把有 mm 刻度的直尺上，如下圖所示。',
    r'A student puts 6 identical marbles in a row between two wooden blocks on a ruler with mm graduations, as shown below.',
    [P(2, 2, r'讀出兩塊木塊內側的位置，並求這行彈珠的總長度。', r'Read the positions of the inner faces of the two blocks and find the total length of the row of marbles.',
       r'1.20 cm 及 %s cm \quad 1A\\總長度 $=%s-1.20=%s$ cm \quad 1A' % (dp(g1, 2), dp(g1, 2), dp(g1 - g0, 2)),
       r'1.20 cm and %s cm \quad 1A\\Total length $=%s-1.20=%s$ cm \quad 1A' % (dp(g1, 2), dp(g1, 2), dp(g1 - g0, 2)), '1A+1A'),
     P(1, 1, r'求一粒彈珠的直徑。', r'Find the diameter of one marble.',
       r'$\dfrac{%s}{6}=%s$ cm \quad 1A' % (dp(g1 - g0, 2), dp(dm, 2)), r'$\dfrac{%s}{6}=%s$ cm \quad 1A' % (dp(g1 - g0, 2), dp(dm, 2)), '1A'),
     P(1, 2, r'解釋為何量度 6 粒彈珠而不是 1 粒。', r'Explain why 6 marbles, rather than 1, are measured.',
       r'讀數的誤差（約 0.05 cm）分攤到 6 粒彈珠，百分誤差較小。\quad 1',
       r'The reading error (about 0.05 cm) is shared among 6 marbles, so the percentage error is smaller. \quad 1', '1'),
     P(1, 2, r'用木塊夾着彈珠有甚麼好處？', r'What is the advantage of using the wooden blocks?',
       r'木塊的平面令彈珠兩端的位置可以準確地在直尺上讀出（彈珠的邊是曲面，難以直接對準刻度）。\quad 1',
       r'The flat faces of the blocks mark the ends of the row clearly on the scale (the curved edge of a marble is hard to line up with the scale). \quad 1', '1')],
    fig=ruler(0, 12, blocks=(g0, g1), marbles=(g0, dm, nm), u=0.95)))

# SQ8 易：溫度計讀數（figlib）
v8a, v8b = 24, 62
Q.append(sq(1,
    r'一名學生用液體溫度計量度一杯熱水在不同時間的溫度。圖 (a) 和圖 (b) 顯示溫度計在兩個時刻的讀數。',
    r'A student uses a liquid-in-glass thermometer to measure the temperature of a cup of water at different times. Figures (a) and (b) show the thermometer readings at two instants.',
    [P(2, 2, r'讀出圖 (a) 及圖 (b) 的溫度。', r'Read the temperatures in Figure (a) and Figure (b).',
       r'(a) %d °C \quad 1A\\(b) %d °C \quad 1A' % (v8a, v8b), r'(a) %d °C \quad 1A\\(b) %d °C \quad 1A' % (v8a, v8b), '1A+1A'),
     P(1, 1, r'求兩個讀數的差。', r'Find the difference between the two readings.', r'%d °C \quad 1A' % (v8b - v8a), r'%d °C \quad 1A' % (v8b - v8a), '1A'),
     P(2, 3, r'寫出兩個用溫度計量度水溫時應注意的地方。', r'State two precautions when measuring the temperature of water with a thermometer.',
       r'任意兩項，每項 1 分：讀數前先攪拌水；等液柱靜止才讀數；眼睛與液柱頂部同一水平；溫度計的玻璃泡要完全浸在水中而不碰到杯底。',
       r'Any two, 1 mark each: stir the water before reading; wait until the liquid column is steady; eye level with the top of the liquid column; the bulb must be fully immersed without touching the bottom of the cup.', '1+1')],
    fig=pair(thermo_fig(20, 30, v8a), thermo_fig(50, 70, v8b), 2.4, 0.0, -0.5)))

# SQ9 難：光閘 vs 秒錶（表）
r9 = [1.84, 1.62, 1.75, 1.69, 1.80]
m9 = sum(r9) / 5
Q.append(sq(3,
    r'一名學生用秒錶量度一個球由斜面上的 P 點滾到 Q 點所需的時間，PQ = 1.20 m。五次讀數如下表。',
    r'A student uses a stop-watch to measure the time taken for a ball to roll from P to Q on a slope, where PQ = 1.20 m. The five readings are shown in the table.',
    [P(2, 2, r'求所需時間的平均值，以及球由 P 至 Q 的平均速率。', r'Find the mean time and the average speed of the ball from P to Q.',
       r'平均時間 $=%s$ s \quad 1A\\平均速率 $=\dfrac{1.20}{%s}=%s$ m s$^{-1}$ \quad 1A' % (dp(m9, 2), dp(m9, 2), sf(1.20 / m9, 3)),
       r'Mean time $=%s$ s \quad 1A\\Average speed $=\dfrac{1.20}{%s}=%s$ m s$^{-1}$ \quad 1A' % (dp(m9, 2), dp(m9, 2), sf(1.20 / m9, 3)), '1A+1A'),
     P(2, 2, r'讀數之間相差達 0.22 s。指出造成這個差異的主要原因，並說明它屬於哪一類誤差。', r'The readings differ by up to 0.22 s. State the main cause of this and the type of error it belongs to.',
       r'按錶的反應時間每次不同 \quad 1\\屬隨機誤差 \quad 1', r'The reaction time in starting/stopping the watch varies each time \quad 1\\It is a random error \quad 1', '1+1'),
     P(2, 3, r'建議用光閘及計時器代替秒錶。解釋為何這樣可以得到較可靠的結果。', r'It is suggested that light gates and a timer be used instead of the stop-watch. Explain why this gives a more reliable result.',
       r'光閘在球遮擋光束時自動開始及停止計時，\quad 1\\沒有人的反應時間引致的誤差，而時間只約 1.7 s，反應時間（約 0.2 s）相對很大。\quad 1',
       r'The light gates start and stop the timer automatically when the ball blocks the beams, \quad 1\\so there is no reaction-time error, which is large (about 0.2 s) compared with a time of only about 1.7 s. \quad 1', '1+1')],
    fig_zh=table([('次數', ['1', '2', '3', '4', '5']), ('時間 / s', [dp(x, 2) for x in r9])], hw=1.8, cw=1.2),
    fig_en=table([('trial', ['1', '2', '3', '4', '5']), ('time / s', [dp(x, 2) for x in r9])], hw=1.8, cw=1.2)))

# SQ10 中：分類誤差
Q.append(sq(2,
    r'以下是一些實驗中出現的情況。',
    r'The following situations occur in some experiments.',
    [P(1, 1, r'一支溫度計的刻度印歪了，每個讀數都比真正溫度高 2 °C。這是隨機誤差還是系統誤差？', r'The scale of a thermometer is printed in the wrong position, so every reading is 2 °C higher than the true temperature. Is this a random error or a systematic error?',
       r'系統誤差 \quad 1A', r'Systematic error \quad 1A', '1A'),
     P(1, 1, r'量度一條橡皮筋的長度時，每次拉直的程度都稍有不同。這是隨機誤差還是系統誤差？', r'When measuring the length of a rubber band, it is straightened by a slightly different amount each time. Is this a random error or a systematic error?',
       r'隨機誤差 \quad 1A', r'Random error \quad 1A', '1A'),
     P(1, 1, r'一個秒錶比標準時鐘走得慢。這是隨機誤差還是系統誤差？', r'A stop-watch runs slower than a standard clock. Is this a random error or a systematic error?',
       r'系統誤差 \quad 1A', r'Systematic error \quad 1A', '1A'),
     P(2, 2, r'寫出一個減少隨機誤差的方法，並解釋為何這個方法不能減少系統誤差。', r'State one way to reduce random errors, and explain why this method cannot reduce systematic errors.',
       r'重複量度多次並取平均值。\quad 1\\系統誤差令每個讀數都向同一方向偏離，取平均後仍然存在。\quad 1',
       r'Repeat the measurement several times and take the average. \quad 1\\A systematic error shifts every reading in the same direction, so it remains after averaging. \quad 1', '1+1')]))

# SQ11 易：有效數字基本功
Q.append(sq(1,
    r'回答以下有關有效數字的問題。',
    r'Answer the following questions on significant figures.',
    [P(1, 1, r'0.0520 kg 有多少位有效數字？', r'How many significant figures does 0.0520 kg have?', r'3 \quad 1A', r'3 \quad 1A', '1A'),
     P(1, 1, r'把 0.000 384 0 m 以科學記數法寫出（保留原有的有效數字）。', r'Write 0.000 384 0 m in scientific notation (keeping the original significant figures).',
       r'$3.840\times10^{-4}$ m \quad 1A', r'$3.840\times10^{-4}$ m \quad 1A', '1A'),
     P(1, 1, r'把 2.465 s 寫成 3 位有效數字。', r'Write 2.465 s to 3 significant figures.', r'%s s \quad 1A' % sf(2.465, 3), r'%s s \quad 1A' % sf(2.465, 3), '1A'),
     P(1, 2, r'一名學生把一個量得的長度 1500 mm 改寫成 1.5 m。指出他的改寫有甚麼問題（假設 1500 mm 有 4 位有效數字）。',
       r'A student rewrites a measured length of 1500 mm as 1.5 m. Point out the problem (assume 1500 mm has 4 significant figures).',
       r'1.5 m 只有 2 位有效數字，丟失了精確度；應寫 1.500 m。\quad 1', r'1.5 m has only 2 s.f. and loses precision; it should be 1.500 m. \quad 1', '1')]))
assert sf(2.465, 3) == '2.47'

# SQ12 中：量角器（附圖）
a12 = 136
Q.append(sq(2,
    r'一名學生用量角器量度兩條直線之間的角 $\theta$，如下圖所示。其中一條線沿量角器的 0° 線。',
    r'A student uses a protractor to measure the angle $\theta$ between two straight lines, as shown. One line lies along the 0° line of the protractor.',
    [P(1, 1, r'寫出量角器的最小刻度。', r'State the smallest division of the protractor.', r'1° \quad 1A', r'1° \quad 1A', '1A'),
     P(1, 1, r'讀出角 $\theta$。', r'Read the angle $\theta$.', r'%d° \quad 1A' % a12, r'%d° \quad 1A' % a12, '1A'),
     P(1, 2, r'另一名學生讀得 %d°。指出他犯了甚麼錯誤。' % (180 - a12), r'Another student reads %d°. Point out his mistake.' % (180 - a12),
       r'他讀了錯誤的一圈刻度（應由與 0° 線重合的一邊開始讀）。\quad 1', r'He read the wrong scale (he should read the scale that starts at 0° on the base line). \quad 1', '1'),
     P(1, 2, r'量度前，量角器的中心點應放在甚麼位置？', r'Before measuring, where should the centre point of the protractor be placed?',
       r'放在兩條線的交點上，並令底線與其中一條線重合。\quad 1', r'At the point where the two lines meet, with the base line along one of the lines. \quad 1', '1')],
    fig=protractor(a12)))

# SQ13 中：紙條繞水管量圓周
nt, tot13 = 5, 47.1
C13 = tot13 / nt
D13 = C13 / math.pi
Q.append(sq(3,
    r'一名學生想量度一支水管的直徑。他把一條幼紙條緊密地繞水管 5 圈，在紙條重疊的位置刺一個小孔，然後拉直紙條，量得第一個孔至最後一個孔的距離是 47.1 cm（紙條上共有 6 個孔，相鄰兩孔相距一圈）。',
    r'A student wants to measure the diameter of a water pipe. He winds a thin paper strip tightly around the pipe 5 times and pricks a small hole through the overlapping paper, then straightens the strip. The distance from the first hole to the last hole is 47.1 cm (there are 6 holes, adjacent holes one turn apart).',
    [P(1, 1, r'求水管的圓周。', r'Find the circumference of the pipe.', r'$\dfrac{47.1}{5}=%s$ cm \quad 1A' % sf(C13, 3), r'$\dfrac{47.1}{5}=%s$ cm \quad 1A' % sf(C13, 3), '1A'),
     P(2, 2, r'求水管的直徑。', r'Find the diameter of the pipe.', r'$d=\dfrac{C}{\pi}=\dfrac{%s}{\pi}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(C13, 3), sf(D13, 3)),
       r'$d=\dfrac{C}{\pi}=\dfrac{%s}{\pi}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(C13, 3), sf(D13, 3)), '1M+1A'),
     P(1, 2, r'解釋為何繞 5 圈而不是 1 圈。', r'Explain why the strip is wound 5 times rather than once.',
       r'量度較長的長度，讀數誤差的百分比較小（誤差分攤到 5 圈）。\quad 1', r'A longer length is measured, so the percentage reading error is smaller (the error is shared among 5 turns). \quad 1', '1'),
     P(1, 2, r'寫出這個方法的一個誤差來源。', r'State one source of error in this method.',
       r'任意一項：紙條繞得不夠緊或斜繞；紙條有厚度；小孔的位置不準確。\quad 1', r'Any one: strip not wound tightly or wound at a slant; thickness of the strip; holes not pricked at exactly the overlap. \quad 1', '1')]))
assert sf(D13, 3) == '3.00'

# SQ14 難：人手計時的系統誤差
tm, ls, le = 12.42, 0.18, 0.10
tt = tm + ls - le
Q.append(sq(3,
    r'在一次 100 m 賽跑中，一名計時員以人手按秒錶，量得一名跑手的時間是 12.42 s。已知計時員看見起步訊號後平均遲了 0.18 s 才按下秒錶；而在跑手衝線時，他因為預計跑手到達，平均只遲了 0.10 s 便按停秒錶。',
    r'In a 100 m race, a timekeeper uses a hand-operated stop-watch and obtains a time of 12.42 s for a runner. On average, the timekeeper starts the watch 0.18 s after the starting signal; at the finish, because he anticipates the runner’s arrival, he stops the watch on average only 0.10 s late.',
    [P(2, 2, r'解釋為何秒錶的讀數比真正時間短。', r'Explain why the stop-watch reading is shorter than the true time.',
       r'開始計時遲了 0.18 s，令讀數少了 0.18 s；\quad 1\\停止計時遲了 0.10 s，令讀數多了 0.10 s；淨效果是讀數短了 0.08 s。\quad 1',
       r'Starting 0.18 s late makes the reading 0.18 s too short; \quad 1\\stopping 0.10 s late makes it 0.10 s too long; the net effect is a reading 0.08 s too short. \quad 1', '1+1'),
     P(1, 1, r'求跑手的真正時間。', r'Find the true time of the runner.',
       r'$12.42+0.18-0.10=%s$ s \quad 1A' % dp(tt, 2), r'$12.42+0.18-0.10=%s$ s \quad 1A' % dp(tt, 2), '1A'),
     P(2, 2, r'分別用秒錶讀數及真正時間計算跑手的平均速率（取 3 位有效數字）。', r'Calculate the average speed of the runner using the stop-watch reading and using the true time (to 3 s.f.).',
       r'秒錶讀數：$\dfrac{100}{12.42}=%s$ m s$^{-1}$ \quad 1A\\真正時間：$\dfrac{100}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(100 / tm, 3), dp(tt, 2), sf(100 / tt, 3)),
       r'Reading: $\dfrac{100}{12.42}=%s$ m s$^{-1}$ \quad 1A\\True time: $\dfrac{100}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(100 / tm, 3), dp(tt, 2), sf(100 / tt, 3)), '1A+1A'),
     P(1, 2, r'這個計時誤差主要屬於哪一類誤差？為甚麼正式比賽改用電子計時？', r'What type of error is this timing error mainly? Why are official races timed electronically?',
       r'系統誤差（每次都令讀數偏短）；電子計時沒有人的反應時間。\quad 1', r'Systematic error (the reading is always too short); electronic timing has no human reaction time. \quad 1', '1')]))
assert dp(tt, 2) == '12.50'

# SQ15 中：磨損直尺（附圖）
w15 = 7.36
Q.append(sq(2,
    r'一把直尺的左端磨損了，最左邊的位置只到 0.5 cm 刻度。一名學生把一支筆的一端對準尺的末端，量度筆的長度，如下圖所示。',
    r'The left end of a ruler is worn, so that its end is at the 0.5 cm mark. A student lines up one end of a pen with the end of the ruler to measure the length of the pen, as shown below.',
    [P(1, 1, r'讀出筆右端的讀數。', r'Read the position of the right end of the pen.', r'%s cm \quad 1A' % dp(w15, 2), r'%s cm \quad 1A' % dp(w15, 2), '1A'),
     P(1, 1, r'求筆的真正長度。', r'Find the true length of the pen.', r'$%s-0.50=%s$ cm \quad 1A' % (dp(w15, 2), dp(w15 - 0.5, 2)),
       r'$%s-0.50=%s$ cm \quad 1A' % (dp(w15, 2), dp(w15 - 0.5, 2)), '1A'),
     P(1, 1, r'若學生忘記修正，這個誤差屬於哪一類誤差？', r'If the student forgets to correct for this, what type of error is it?', r'系統誤差 \quad 1A', r'Systematic error \quad 1A', '1A'),
     P(1, 2, r'提出一個用這把直尺時避免這個誤差的方法。', r'Suggest one way to avoid this error when using this ruler.',
       r'由一條完整的刻度線（例如 1.00 cm）開始量度，再把兩端讀數相減。\quad 1', r'Start measuring from a complete graduation (e.g. 1.00 cm) and subtract the two end readings. \quad 1', '1')],
    fig=ruler(0.5, 8.5, objs=[(0.5, w15, 0.4)], u=1.0, worn=True)))

# SQ16 易：脈搏
nb, tb = 30, 24.6
Q.append(sq(2,
    r'一名學生用秒錶量度自己的脈搏，量得脈搏跳動 30 次需時 24.6 s。',
    r'A student uses a stop-watch to measure his pulse and finds that his pulse beats 30 times in 24.6 s.',
    [P(1, 1, r'求脈搏跳動一次所需的時間。', r'Find the time for one beat.', r'$\dfrac{24.6}{30}=%s$ s \quad 1A' % sf(tb / nb, 3), r'$\dfrac{24.6}{30}=%s$ s \quad 1A' % sf(tb / nb, 3), '1A'),
     P(2, 2, r'求他每分鐘的脈搏次數。', r'Find his pulse rate in beats per minute.', r'$\dfrac{60}{%s}$ \quad 1M\\$\approx%s$ 次 \quad 1A' % (sf(tb / nb, 3), sf(60 / (tb / nb), 2)),
       r'$\dfrac{60}{%s}$ \quad 1M\\$\approx%s$ beats per minute \quad 1A' % (sf(tb / nb, 3), sf(60 / (tb / nb), 2)), '1M+1A'),
     P(1, 2, r'解釋為何數 30 次跳動而不是只量 1 次跳動的時間。', r'Explain why 30 beats are counted instead of timing just 1 beat.',
       r'反應時間的誤差分攤到 30 次，百分誤差較小。\quad 1', r'The reaction-time error is shared among 30 beats, so the percentage error is smaller. \quad 1', '1')]))

# SQ17 中：記錄精確度（表）
r17 = ['1.236', '1.24', '1.239', '1.233', '1.238']
vals17 = [1.236, 1.239, 1.233, 1.238]
m17 = sum(vals17) / 4
Q.append(sq(2,
    r'一名學生用一把有 mm 刻度的米尺量度一張書桌的長度五次，記錄如下表（單位為 m）。',
    r'A student measures the length of a desk five times with a metre rule with mm graduations. The records are shown in the table (in m).',
    [P(2, 2, r'哪一個記錄的寫法不恰當？解釋你的答案。', r'Which record is not written appropriately? Explain your answer.',
       r'1.24 m \quad 1A\\米尺可讀至 1 mm（0.001 m），應寫至小數點後三位。\quad 1', r'1.24 m \quad 1A\\The metre rule reads to 1 mm (0.001 m), so it should be recorded to three decimal places. \quad 1', '1A+1'),
     P(2, 2, r'不計算該記錄，求書桌長度的平均值。', r'Excluding that record, find the mean length of the desk.',
       r'$\dfrac{1.236+1.239+1.233+1.238}{4}$ \quad 1M\\$=%s$ m \quad 1A' % dp(m17, 3), r'$\dfrac{1.236+1.239+1.233+1.238}{4}$ \quad 1M\\$=%s$ m \quad 1A' % dp(m17, 3), '1M+1A'),
     P(1, 2, r'為何五次讀數不完全相同？', r'Why are the five readings not exactly the same?',
       r'有隨機誤差，例如每次放尺的位置及眼睛位置略有不同。\quad 1', r'There are random errors, e.g. the position of the rule and of the eye differ slightly each time. \quad 1', '1')],
    fig_zh=table([('次數', ['1', '2', '3', '4', '5']), ('長度 / m', r17)], hw=1.8, cw=1.2),
    fig_en=table([('trial', ['1', '2', '3', '4', '5']), ('length / m', r17)], hw=1.8, cw=1.2)))
assert dp(m17, 3) == '1.237'

# SQ18 難：量一滴水的體積
v0, v1, nd = 10.0, 14.0, 80
vd = (v1 - v0) / nd
Q.append(sq(3,
    r'一名學生想量度由滴管滴出的一滴水的體積。他有一個量筒（最小刻度 0.2 cm$^3$）和一支滴管。',
    r'A student wants to measure the volume of one drop of water from a dropper. He has a measuring cylinder (smallest division 0.2 cm$^3$) and a dropper.',
    [P(2, 3, r'描述他應如何進行量度。', r'Describe how he should carry out the measurement.',
       r'先在量筒內放一些水並讀出體積；用滴管把很多滴（例如 80 滴）水滴進量筒，並數滴數。\quad 1\\再讀出體積，把體積的增加除以滴數。\quad 1',
       r'Put some water in the cylinder and read the volume; add many drops (e.g. 80) from the dropper, counting them. \quad 1\\Read the volume again and divide the increase by the number of drops. \quad 1', '1+1'),
     P(2, 2, r'量筒的讀數由 10.0 cm$^3$ 增至 14.0 cm$^3$，共滴了 80 滴。求一滴水的體積，答案以 m$^3$ 及科學記數法表示。',
       r'The reading rises from 10.0 cm$^3$ to 14.0 cm$^3$ after 80 drops. Find the volume of one drop in m$^3$, in scientific notation.',
       r'$\dfrac{14.0-10.0}{80}=%s$ cm$^3$ \quad 1M\\$=%s$ m$^3$ \quad 1A' % (sf(vd, 2), sci(vd * 1e-6, 2)),
       r'$\dfrac{14.0-10.0}{80}=%s$ cm$^3$ \quad 1M\\$=%s$ m$^3$ \quad 1A' % (sf(vd, 2), sci(vd * 1e-6, 2)), '1M+1A'),
     P(1, 2, r'解釋為何不能只滴一滴水來量度。', r'Explain why he cannot simply add one drop and measure.',
       r'一滴水的體積（約 0.05 cm$^3$）比量筒的最小刻度 0.2 cm$^3$ 還小，量筒不能分辨。\quad 1',
       r'One drop (about 0.05 cm$^3$) is smaller than the smallest division of 0.2 cm$^3$, so the cylinder cannot detect it. \quad 1', '1')]))

# SQ19 易：電子秤（兩個顯示圖）
mb, mw = 112.4, 187.9
Q.append(sq(1,
    r'一名學生用電子秤量度一個燒杯中水的質量。圖 (a) 顯示空燒杯的讀數，圖 (b) 顯示燒杯盛水後的讀數。',
    r'A student uses an electronic balance to find the mass of water in a beaker. Figure (a) shows the reading for the empty beaker and Figure (b) the reading after water is added.',
    [P(2, 2, r'求燒杯內水的質量。', r'Find the mass of water in the beaker.', r'$%s-%s$ \quad 1M\\$=%s$ g \quad 1A' % (dp(mw, 1), dp(mb, 1), dp(mw - mb, 1)),
       r'$%s-%s$ \quad 1M\\$=%s$ g \quad 1A' % (dp(mw, 1), dp(mb, 1), dp(mw - mb, 1)), '1M+1A'),
     P(1, 1, r'圖 (b) 的讀數有多少位有效數字？', r'How many significant figures does the reading in Figure (b) have?', r'4 \quad 1A', r'4 \quad 1A', '1A'),
     P(1, 2, r'把電子秤放在有風的窗邊使用，讀數會不斷跳動。這會引致哪一類誤差？', r'If the balance is used next to a windy window, the reading keeps fluctuating. What type of error does this cause?',
       r'隨機誤差 \quad 1', r'Random error \quad 1', '1')],
    fig_zh=pair(balance('112.4 g', '空燒杯'), balance('187.9 g', '燒杯+水'), 5.0, 2.0, -0.4),
    fig_en=pair(balance('112.4 g', 'beaker'), balance('187.9 g', r'beaker\\+ water'), 5.0, 2.0, -0.4)))

# SQ20 中：米尺分兩段量門高
h1, h2 = 100.0, 103.4
Q.append(sq(2,
    r'一名學生只有一把米尺，想量度一道門的高度。他先由地面量起 100.0 cm，在門框上用鉛筆畫一個記號，再由記號量至門頂，得 103.4 cm。',
    r'A student has only a metre rule and wants to measure the height of a door. He first measures 100.0 cm up from the floor and makes a pencil mark on the door frame, then measures from the mark to the top of the door and obtains 103.4 cm.',
    [P(1, 1, r'求門的高度，答案以 m 為單位。', r'Find the height of the door in m.', r'$100.0+103.4=203.4$ cm $=2.034$ m \quad 1A', r'$100.0+103.4=203.4$ cm $=2.034$ m \quad 1A', '1A'),
     P(1, 2, r'寫出這個方法的一個誤差來源。', r'State one source of error in this method.',
       r'任意一項：記號位置不準確／有闊度；米尺沒有保持豎直；兩段讀數各有讀數誤差，誤差會累積。\quad 1', r'Any one: the mark is inaccurate or has a width; the rule is not kept vertical; each section has a reading error, so errors add up. \quad 1', '1'),
     P(1, 2, r'建議一個較好的量度工具，並說明原因。', r'Suggest a better measuring instrument and give a reason.',
       r'捲尺（長於 2 m），可以一次過量度，不用分段及畫記號。\quad 1', r'A tape measure (longer than 2 m), which measures in one go without sections or marks. \quad 1', '1'),
     P(1, 2, r'量度時應怎樣確保米尺豎直？', r'How can he make sure the metre rule is vertical?',
       r'用直角三角尺（或鉛垂線）檢查米尺與地面垂直。\quad 1', r'Use a set square (or a plumb line) to check that the rule is perpendicular to the floor. \quad 1', '1')]))

# =====================================================================
# meas：S（13）
# =====================================================================
Q.append(s(1, 2, 3,
    r'一名學生把 25 張相同的卡紙疊起，量得總厚度是 6.0 mm。求每張卡紙的厚度。',
    r'A student stacks 25 identical cards and finds the total thickness to be 6.0 mm. Find the thickness of one card.',
    r'厚度 $=\dfrac{6.0}{25}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(6.0 / 25, 2), r'Thickness $=\dfrac{6.0}{25}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(6.0 / 25, 2)))

Q.append(s(1, 2, 3,
    r'一個掛在彈簧下的砝碼上下振動 15 次需時 18.6 s。求振動一次所需的時間。',
    r'A mass hanging from a spring makes 15 up-and-down oscillations in 18.6 s. Find the time for one oscillation.',
    r'$\dfrac{18.6}{15}$ \quad 1M\\$=%s$ s \quad 1A' % sf(18.6 / 15, 3), r'$\dfrac{18.6}{15}$ \quad 1M\\$=%s$ s \quad 1A' % sf(18.6 / 15, 3)))

Q.append(s(2, 2, 3,
    r'一個電子秤沒有物件時顯示 $-0.4$ g。把一袋米放在秤上，讀數是 120.3 g。求那袋米的真正質量。',
    r'An electronic balance shows $-0.4$ g with nothing on it. When a bag of rice is placed on it, the reading is 120.3 g. Find the true mass of the bag of rice.',
    r'真正質量 $=120.3-(-0.4)$ \quad 1M\\$=%s$ g \quad 1A' % dp(120.3 + 0.4, 1), r'True mass $=120.3-(-0.4)$ \quad 1M\\$=%s$ g \quad 1A' % dp(120.3 + 0.4, 1)))

r4s = [3.21, 3.18, 3.24, 3.62, 3.20]
m4s = (3.21 + 3.18 + 3.24 + 3.20) / 4
Q.append(s(2, 2, 3,
    r'一名學生五次量度一條銅線的長度，讀數為 3.21 cm、3.18 cm、3.24 cm、3.62 cm、3.20 cm。求長度的最佳估計值。',
    r'A student measures the length of a copper wire five times: 3.21 cm, 3.18 cm, 3.24 cm, 3.62 cm and 3.20 cm. Find the best estimate of the length.',
    r'剔除異常讀數 3.62 cm \quad 1M\\平均值 $=\dfrac{3.21+3.18+3.24+3.20}{4}=%s$ cm \quad 1A' % dp(m4s, 2),
    r'Discard the anomalous reading 3.62 cm \quad 1M\\Mean $=\dfrac{3.21+3.18+3.24+3.20}{4}=%s$ cm \quad 1A' % dp(m4s, 2)))
assert dp(m4s, 2) == '3.21'

Q.append(s(1, 2, 3,
    r'一名學生用秒錶量得一段時間是 8.0 s。若反應時間引致的估計誤差是 0.25 s，求百分誤差。',
    r'A student measures a time interval of 8.0 s with a stop-watch. If the estimated error due to reaction time is 0.25 s, find the percentage error.',
    r'$\dfrac{0.25}{8.0}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(0.25 / 8 * 100, 2), r'$\dfrac{0.25}{8.0}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(0.25 / 8 * 100, 2)))

tmin = 0.2 / 0.01
nmin = math.ceil(tmin / 1.6)
Q.append(s(3, 3, 4,
    r'一名學生的反應時間引致的計時誤差約為 0.2 s。他想量度一個週期約 1.6 s 的單擺，並要求所量時間的百分誤差不多於 1\%。他最少要量度多少次擺動所需的時間？',
    r'A student’s reaction time causes a timing error of about 0.2 s. He wants to time a pendulum of period about 1.6 s, with a percentage error of the measured time not more than 1\%. What is the minimum number of oscillations he should time?',
    r'所需時間 $\geq\dfrac{0.2}{1\%%}=%g$ s \quad 1M\\擺動次數 $\geq\dfrac{%g}{1.6}=%s$ \quad 1M\\最少 %d 次 \quad 1A' % (tmin, tmin, sf(tmin / 1.6, 3), nmin),
    r'Time needed $\geq\dfrac{0.2}{1\%%}=%g$ s \quad 1M\\Number of oscillations $\geq\dfrac{%g}{1.6}=%s$ \quad 1M\\At least %d \quad 1A' % (tmin, tmin, sf(tmin / 1.6, 3), nmin)))
assert nmin == 13

Q.append(s(2, 2, 3,
    r'量筒內原有 50.0 cm$^3$ 的水。放入 20 粒相同的玻璃珠後（全部浸沒），讀數變成 72.0 cm$^3$。求每粒玻璃珠的體積。',
    r'A measuring cylinder contains 50.0 cm$^3$ of water. After 20 identical glass beads are put in (all fully immersed), the reading becomes 72.0 cm$^3$. Find the volume of one bead.',
    r'$\dfrac{72.0-50.0}{20}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % dp(22.0 / 20, 2), r'$\dfrac{72.0-50.0}{20}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % dp(22.0 / 20, 2)))

Q.append(s(2, 2, 3,
    r'一支溫度計放在冰水混合物中時讀數是 1.5 °C（應為 0 °C）。假設這支溫度計每個讀數都偏高同一數值，當它讀得 64.0 °C 時，真正溫度是多少？',
    r'A thermometer reads 1.5 °C in an ice-water mixture (which should be 0 °C). Assuming every reading is too high by the same amount, what is the true temperature when it reads 64.0 °C?',
    r'每個讀數偏高 1.5 °C \quad 1M\\真正溫度 $=64.0-1.5=%s$ °C \quad 1A' % dp(62.5, 1), r'Every reading is 1.5 °C too high \quad 1M\\True temperature $=64.0-1.5=%s$ °C \quad 1A' % dp(62.5, 1)))

Q.append(s(2, 2, 3,
    r'一名學生量得一部遙控車用 6.2 s 走了 48.6 m。求遙控車的平均速率，答案以恰當的有效數字表示。',
    r'A student finds that a remote-controlled car travels 48.6 m in 6.2 s. Find its average speed to an appropriate number of significant figures.',
    r'$\dfrac{48.6}{6.2}=%s\ldots$ \quad 1M\\時間只有 2 位有效數字：$%s$ m s$^{-1}$ \quad 1A' % ('%.3f' % (48.6 / 6.2), sf(48.6 / 6.2, 2)),
    r'$\dfrac{48.6}{6.2}=%s\ldots$ \quad 1M\\The time has only 2 s.f.: $%s$ m s$^{-1}$ \quad 1A' % ('%.3f' % (48.6 / 6.2), sf(48.6 / 6.2, 2))))

C10 = 60.3 / 3
Q.append(s(3, 3, 4,
    r'一名學生用一條細繩緊密地繞一個圓柱形罐 3 圈，拉直後量得這段繩長 60.3 cm。求罐的直徑。',
    r'A student winds a thin string tightly around a cylindrical can 3 times. When straightened, this length of string measures 60.3 cm. Find the diameter of the can.',
    r'圓周 $=\dfrac{60.3}{3}=%s$ cm \quad 1M\\直徑 $=\dfrac{%s}{\pi}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(C10, 3), sf(C10, 3), sf(C10 / math.pi, 3)),
    r'Circumference $=\dfrac{60.3}{3}=%s$ cm \quad 1M\\Diameter $=\dfrac{%s}{\pi}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(C10, 3), sf(C10, 3), sf(C10 / math.pi, 3))))

A11 = 4.25 * 3.6
Q.append(s(2, 2, 3,
    r'一個房間的長度和闊度量得 4.25 m 和 3.6 m。求房間的面積，答案以恰當的有效數字表示。',
    r'The length and width of a room are measured as 4.25 m and 3.6 m. Find the area of the room to an appropriate number of significant figures.',
    r'$4.25\times3.6=%s$ m$^2$ \quad 1M\\3.6 只有 2 位有效數字：$%s$ m$^2$ \quad 1A' % ('%.1f' % A11, sf(A11, 2)),
    r'$4.25\times3.6=%s$ m$^2$ \quad 1M\\3.6 has only 2 s.f.: $%s$ m$^2$ \quad 1A' % ('%.1f' % A11, sf(A11, 2))))

Q.append(s(3, 2, 3,
    r'一個舊秒錶走得太快：真正經過 100.0 s 時，它顯示 102.0 s。用這個秒錶量得一段時間為 51.0 s，求真正的時間。',
    r'An old stop-watch runs fast: when 100.0 s has actually passed, it shows 102.0 s. A time interval measured with this stop-watch is 51.0 s. Find the true time.',
    r'真正時間 $=51.0\times\dfrac{100.0}{102.0}$ \quad 1M\\$=%s$ s \quad 1A' % sf(51.0 * 100 / 102, 3),
    r'True time $=51.0\times\dfrac{100.0}{102.0}$ \quad 1M\\$=%s$ s \quad 1A' % sf(51.0 * 100 / 102, 3)))
assert sf(51.0 * 100 / 102, 3) == '50.0'

Lmin = 0.05 / 0.005
Q.append(s(2, 2, 3,
    r'用一把直尺量度長度時，讀數的估計誤差是 0.05 cm。若要百分誤差不多於 0.5\%，量度的長度最少是多少？',
    r'When a length is measured with a ruler, the estimated reading error is 0.05 cm. For a percentage error of not more than 0.5\%, what is the minimum length to be measured?',
    r'$\dfrac{0.05}{L}\leq0.5\%%$ \quad 1M\\$L\geq%s$ cm \quad 1A' % sf(Lmin, 2), r'$\dfrac{0.05}{L}\leq0.5\%%$ \quad 1M\\$L\geq%s$ cm \quad 1A' % sf(Lmin, 2)))

# =====================================================================
# scalar：MC（17）
# =====================================================================
T = 'scalar'

Q.append(mc(1,
    r'以下哪一個物理量只有大小，沒有方向？', r'Which of the following physical quantities has magnitude only but no direction?',
    ('平均速率', 'average speed'), [('位移', 'displacement'), ('速度', 'velocity'), ('平均速度', 'average velocity')],
    r'只有大小、沒有方向的是標量。平均速率 $=$ 總距離 $\div$ 總時間，是標量；位移、速度和平均速度都有大小和方向，是向量。',
    r'A quantity with magnitude only is a scalar. Average speed $=$ total distance $\div$ total time, which is a scalar; displacement, velocity and average velocity all have magnitude and direction, so they are vectors.'))

Q.append(mc(1,
    r'以下哪一個單位是國際單位制（SI）的基本單位？', r'Which of the following units is an SI base unit?',
    ('開爾文（K）', 'kelvin (K)'), [('克（g）', 'gram (g)'), ('分鐘（min）', 'minute (min)'), ('厘米（cm）', 'centimetre (cm)')],
    r'開爾文是溫度的 SI 基本單位。質量的基本單位是 kg，不是 g；時間的基本單位是 s，min 不是 SI 單位；長度的基本單位是 m，cm 只是加了詞頭的倍數單位。',
    r'The kelvin is the SI base unit of temperature. The base unit of mass is kg, not g; the base unit of time is s, and min is not an SI unit; the base unit of length is m, and cm is only a multiple with a prefix.'))

Q.append(mc(1,
    r'4.7 μs 等於', r'4.7 μs is equal to',
    r'$4.7\times10^{-6}$ s', [r'$4.7\times10^{-3}$ s', r'$4.7\times10^{-9}$ s', r'$4.7\times10^{-5}$ s'],
    r'詞頭 μ（微）代表 $10^{-6}$。$10^{-3}$ 是 m（毫），$10^{-9}$ 是 n（納）。',
    r'The prefix μ (micro) means $10^{-6}$. $10^{-3}$ is m (milli) and $10^{-9}$ is n (nano).'))

Q.append(mc(2,
    r'一張郵票的面積是 36 cm$^2$。以 m$^2$ 為單位，郵票的面積是', r'The area of a stamp is 36 cm$^2$. In m$^2$, the area of the stamp is',
    r'$3.6\times10^{-3}$ m$^2$', [r'$3.6\times10^{-1}$ m$^2$', r'$3.6\times10^{-2}$ m$^2$', r'$3.6\times10^{-4}$ m$^2$'],
    r'1 cm$^2=(10^{-2}\text{ m})^2=10^{-4}$ m$^2$。$36\times10^{-4}=3.6\times10^{-3}$ m$^2$。$3.6\times10^{-1}$ m$^2$ 是只乘了 $10^{-2}$（忘記平方）；$3.6\times10^{-4}$ m$^2$ 是寫成科學記數法時指數錯了。',
    r'1 cm$^2=(10^{-2}\text{ m})^2=10^{-4}$ m$^2$, so $36\times10^{-4}=3.6\times10^{-3}$ m$^2$. $3.6\times10^{-1}$ m$^2$ uses only $10^{-2}$ (forgetting to square); $3.6\times10^{-4}$ m$^2$ has the wrong power after converting to scientific notation.'))

Q.append(mc(1,
    r'以下哪些陳述是正確的？\\(1) 標量只有大小。\\(2) 向量有大小和方向。\\(3)「向東 30 m s$^{-1}$」是一個標量。',
    r'Which of the following statements are correct?\\(1) A scalar has magnitude only.\\(2) A vector has both magnitude and direction.\\(3) "30 m s$^{-1}$ towards the east" is a scalar.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1)、(2) 是定義。(3)「向東 30 m s$^{-1}$」有方向，是速度，屬向量。',
    r'(1) and (2) are definitions. (3) "30 m s$^{-1}$ towards the east" has a direction; it is a velocity, which is a vector.'))

rho = 2.4
Q.append(mc(2,
    r'某種玻璃的密度是 2.4 g cm$^{-3}$。以 kg m$^{-3}$ 為單位，玻璃的密度是', r'The density of a type of glass is 2.4 g cm$^{-3}$. In kg m$^{-3}$, the density is',
    '2400 kg m$^{-3}$', [r'$2.4\times10^{-3}$ kg m$^{-3}$', r'$2.4\times10^{6}$ kg m$^{-3}$', '240 kg m$^{-3}$'],
    r'$2.4\text{ g cm}^{-3}=\dfrac{2.4\times10^{-3}\text{ kg}}{10^{-6}\text{ m}^3}=2400$ kg m$^{-3}$。$2.4\times10^{-3}$ 只換算了 g；$2.4\times10^{6}$ 只換算了 cm$^{3}$；240 是 10 的次方算錯。',
    r'$2.4\text{ g cm}^{-3}=\dfrac{2.4\times10^{-3}\text{ kg}}{10^{-6}\text{ m}^3}=2400$ kg m$^{-3}$. $2.4\times10^{-3}$ converts only g; $2.4\times10^{6}$ converts only cm$^{3}$; 240 has the power of 10 wrong.'))

Q.append(mc(1,
    r'1 m$^3$ 等於多少 cm$^3$？', r'How many cm$^3$ are there in 1 m$^3$?',
    r'$10^{6}$', [r'$10^{2}$', r'$10^{3}$', r'$10^{9}$'],
    r'1 m $=100$ cm，所以 1 m$^3=100^3=10^{6}$ cm$^3$。$10^{2}$ 忘記立方；$10^{3}$ 把 cm$^3$ 與 L 混淆（1 m$^3=10^3$ L）。',
    r'1 m $=100$ cm, so 1 m$^3=100^3=10^{6}$ cm$^3$. $10^{2}$ forgets to cube; $10^{3}$ confuses cm$^3$ with litres (1 m$^3=10^3$ L).'))

Q.append(mc(2,
    r'一物體移動的距離 $d$ 與時間 $t$ 的關係是 $d=kt^{2}$，其中 $d$ 以 m 為單位，$t$ 以 s 為單位，$k$ 是常數。$k$ 的單位是',
    r'The distance $d$ moved by an object is related to the time $t$ by $d=kt^{2}$, where $d$ is in m, $t$ is in s and $k$ is a constant. The unit of $k$ is',
    r'm s$^{-2}$', [r'm s$^{-1}$', r'm s$^{2}$', r'm$^{-1}$ s$^{2}$'],
    r'$k=\dfrac{d}{t^2}$，單位 $=\dfrac{\text{m}}{\text{s}^2}=$ m s$^{-2}$。m s$^{-1}$ 漏了平方；m s$^{2}$ 及 m$^{-1}$ s$^{2}$ 是把除法當作乘法或把分子分母倒轉。',
    r'$k=\dfrac{d}{t^2}$, unit $=\dfrac{\text{m}}{\text{s}^2}=$ m s$^{-2}$. m s$^{-1}$ omits the square; m s$^{2}$ and m$^{-1}$ s$^{2}$ multiply instead of divide or invert the fraction.'))

Q.append(mc(1,
    r'以下哪一組物理量都是標量？', r'Which pair of physical quantities are both scalars?',
    ('質量和溫度', 'mass and temperature'), [('位移和時間', 'displacement and time'), ('速率和速度', 'speed and velocity'), ('距離和位移', 'distance and displacement')],
    r'質量和溫度只有大小，都是標量。位移和速度是向量，所以其他三組都各有一個向量。',
    r'Mass and temperature have magnitude only, so both are scalars. Displacement and velocity are vectors, so each of the other pairs contains a vector.'))

Q.append(mc(2,
    r'0.000 52 km 等於', r'0.000 52 km is equal to',
    '520 mm', ['52 mm', '5.2 mm', '5200 mm'],
    r'1 km $=10^{3}$ m $=10^{6}$ mm。$0.00052\times10^{6}=520$ mm。其他答案是 $10$ 的次方算錯。',
    r'1 km $=10^{3}$ m $=10^{6}$ mm. $0.00052\times10^{6}=520$ mm. The other options have the power of 10 wrong.'))

Q.append(mc(2,
    r'在方程 $E=k\,m\,\theta$ 中，$E$ 是能量（單位 J），$m$ 是質量（單位 kg），$\theta$ 是溫度變化（單位 °C）。常數 $k$ 的單位是',
    r'In the equation $E=k\,m\,\theta$, $E$ is energy (in J), $m$ is mass (in kg) and $\theta$ is change in temperature (in °C). The unit of the constant $k$ is',
    r'J kg$^{-1}$ °C$^{-1}$', [r'J kg °C', r'J$^{-1}$ kg °C', r'kg °C J$^{-1}$ s$^{-1}$'],
    r'$k=\dfrac{E}{m\theta}$，單位 $=\dfrac{\text{J}}{\text{kg °C}}=$ J kg$^{-1}$ °C$^{-1}$。J kg °C 把除法當作乘法；J$^{-1}$ kg °C 把分子分母倒轉。',
    r'$k=\dfrac{E}{m\theta}$, unit $=\dfrac{\text{J}}{\text{kg °C}}=$ J kg$^{-1}$ °C$^{-1}$. J kg °C multiplies instead of divides; J$^{-1}$ kg °C inverts the fraction.'))

Q.append(mc(3,
    r'一物體的位置 $x$ 與時間 $t$ 的關係是 $x=a+bt+ct^{3}$，其中 $x$ 以 m 為單位，$t$ 以 s 為單位，$a$、$b$、$c$ 是常數。以下哪些陳述是正確的？\\(1) $a$ 的單位是 m。\\(2) $b$ 的單位是 m s$^{-1}$。\\(3) $c$ 的單位是 m s$^{-2}$。',
    r'The position $x$ of an object is related to time $t$ by $x=a+bt+ct^{3}$, where $x$ is in m, $t$ is in s, and $a$, $b$ and $c$ are constants. Which of the following statements are correct?\\(1) The unit of $a$ is m.\\(2) The unit of $b$ is m s$^{-1}$.\\(3) The unit of $c$ is m s$^{-2}$.',
    st('12'), [st('1'), st('13'), st('123')],
    r'每一項的單位都要與 $x$ 相同（m）：$a$ 為 m；$bt$ 為 m，故 $b$ 為 m s$^{-1}$；$ct^3$ 為 m，故 $c$ 為 m s$^{-3}$，不是 m s$^{-2}$，(3) 錯。',
    r'Every term must have the same unit as $x$ (m): $a$ is in m; $bt$ is in m, so $b$ is in m s$^{-1}$; $ct^3$ is in m, so $c$ is in m s$^{-3}$, not m s$^{-2}$. (3) is wrong.'))

Q.append(mc(2,
    r'地球與太陽的平均距離約為 $1.5\times10^{11}$ m。以 Gm 為單位，這個距離是', r'The mean distance between the Earth and the Sun is about $1.5\times10^{11}$ m. In Gm, this distance is',
    '150 Gm', ['1.5 Gm', '15 Gm', '1500 Gm'],
    r'1 Gm $=10^{9}$ m。$\dfrac{1.5\times10^{11}}{10^{9}}=150$ Gm。其他答案是把 G 當作 $10^{11}$、$10^{10}$ 或 $10^{8}$。',
    r'1 Gm $=10^{9}$ m. $\dfrac{1.5\times10^{11}}{10^{9}}=150$ Gm. The other options treat G as $10^{11}$, $10^{10}$ or $10^{8}$.'))

Q.append(mc(1,
    r'以下哪一個是導出單位？', r'Which of the following is a derived unit?',
    r'm s$^{-1}$', ['kg', 'K', 's'],
    r'm s$^{-1}$（速率的單位）由兩個基本單位 m 和 s 組成，是導出單位；kg、K、s 都是基本單位。',
    r'm s$^{-1}$ (the unit of speed) is formed from the base units m and s, so it is a derived unit; kg, K and s are base units.'))

Q.append(mc(2,
    r'汽車 X 以 20 m s$^{-1}$ 向北行駛，汽車 Y 以 20 m s$^{-1}$ 向南行駛。以下哪些陳述是正確的？\\(1) 兩車的速率相同。\\(2) 兩車的速度相同。\\(3) 兩車的速度的量值相同。',
    r'Car X travels north at 20 m s$^{-1}$ and car Y travels south at 20 m s$^{-1}$. Which of the following statements are correct?\\(1) The two cars have the same speed.\\(2) The two cars have the same velocity.\\(3) The velocities of the two cars have the same magnitude.',
    st('13'), [st('1'), st('12'), st('123')],
    r'速率只看大小，兩車都是 20 m s$^{-1}$，(1)、(3) 對。速度是向量，方向不同即速度不同，(2) 錯。',
    r'Speed is magnitude only; both are 20 m s$^{-1}$, so (1) and (3) are correct. Velocity is a vector; different directions mean different velocities, so (2) is wrong.'))

dl = 3.0e8 * 2.0e-9
Q.append(mc(2,
    r'光的速率是 $3.0\times10^{8}$ m s$^{-1}$。光在 2.0 ns 內走過的距離是', r'The speed of light is $3.0\times10^{8}$ m s$^{-1}$. The distance travelled by light in 2.0 ns is',
    sf(dl, 2) + ' m', [sf(dl * 10, 2) + ' m', sf(dl * 100, 2) + ' m', sf(dl / 10, 2) + ' m'],
    r'2.0 ns $=2.0\times10^{-9}$ s。距離 $=(3.0\times10^{8})(2.0\times10^{-9})=%s$ m。其他答案是 n 的次方或指數相乘時算錯。' % sf(dl, 2),
    r'2.0 ns $=2.0\times10^{-9}$ s. Distance $=(3.0\times10^{8})(2.0\times10^{-9})=%s$ m. The other options use the wrong power for n or multiply the powers wrongly.' % sf(dl, 2)))

Q.append(mc(3,
    r'以下哪些陳述是正確的？\\(1) 溫度可以是負數，例如 $-5$ °C，所以溫度是向量。\\(2) 取向右為正，位移 $-3$ m 表示向左 3 m。\\(3) 速率可以是負數。',
    r'Which of the following statements are correct?\\(1) Temperature can be negative, e.g. $-5$ °C, so temperature is a vector.\\(2) Taking rightwards as positive, a displacement of $-3$ m means 3 m to the left.\\(3) Speed can be negative.',
    st('2'), [st('12'), st('23'), st('123')],
    r'(1) 錯：$-5$ °C 的負號表示低於 0 °C，不表示方向，溫度是標量。(2) 對：一維向量的正負號表示方向。(3) 錯：速率是速度的大小，不能是負數。',
    r'(1) is wrong: the minus sign in $-5$ °C means below 0 °C, not a direction; temperature is a scalar. (2) is correct: in one dimension the sign of a vector shows its direction. (3) is wrong: speed is the magnitude of velocity and cannot be negative.'))

# =====================================================================
# scalar：SQ（10）
# =====================================================================
_e83 = 30
Q.append(sq(1,
    r'下表列出六個物理量。',
    r'The table lists six physical quantities.',
    [P(1, 1, r'寫出表中所有的標量。', r'Write down all the scalars in the table.', r'溫度、平均速率、體積、時間 \quad 1A', r'temperature, average speed, volume, time \quad 1A', '1A'),
     P(1, 1, r'寫出表中所有的向量。', r'Write down all the vectors in the table.', r'位移、平均速度 \quad 1A', r'displacement, average velocity \quad 1A', '1A'),
     P(2, 3, r'用一個例子說明距離和位移的分別。', r'Use an example to explain the difference between distance and displacement.',
       r'距離只有大小，位移有大小和方向（由起點指向終點）。\quad 1\\例：一個人向東走 %d m，再向西走 %d m，距離是 %d m，位移是零。\quad 1' % (_e83, _e83, 2 * _e83),
       r'Distance has magnitude only; displacement has magnitude and direction (from the starting point to the finishing point). \quad 1\\e.g. a person walks %d m east and then %d m west: the distance is %d m but the displacement is zero. \quad 1' % (_e83, _e83, 2 * _e83), '1+1')],
    fig_zh=table([('物理量', ['溫度', '位移', '平均速率']), ('物理量', ['體積', '平均速度', '時間'])], hw=1.8, cw=1.9),
    fig_en=table([('quantity', ['temperature', 'displacement', 'average speed']), ('quantity', ['volume', 'average velocity', 'time'])], hw=1.8, cw=3.0)))

Q.append(sq(2,
    r'把下列各量換算成所要求的單位，答案以科學記數法表示（如適用）。',
    r'Convert each of the following to the unit required, giving the answer in scientific notation where appropriate.',
    [P(1, 1, r'750 mm 換算成 m', r'750 mm to m', r'0.750 m（$7.50\times10^{-1}$ m）\quad 1A', r'0.750 m ($7.50\times10^{-1}$ m) \quad 1A', '1A'),
     P(1, 1, r'2.5 cm$^3$ 換算成 m$^3$', r'2.5 cm$^3$ to m$^3$', r'$2.5\times10^{-6}$ m$^3$ \quad 1A', r'$2.5\times10^{-6}$ m$^3$ \quad 1A', '1A'),
     P(1, 1, r'0.45 mm 換算成 μm', r'0.45 mm to μm', r'450 μm（$4.5\times10^{2}$ μm）\quad 1A', r'450 μm ($4.5\times10^{2}$ μm) \quad 1A', '1A'),
     P(1, 1, r'3.6 MJ 換算成 J', r'3.6 MJ to J', r'$3.6\times10^{6}$ J \quad 1A', r'$3.6\times10^{6}$ J \quad 1A', '1A')]))

Q.append(sq(2,
    r'下表列出一些國際單位制（SI）詞頭。',
    r'The table lists some SI prefixes.',
    [P(2, 2, r'寫出表中 (i) 至 (iv) 的內容。', r'Write down the entries (i) to (iv) in the table.',
       r'(i) $10^{6}$ \quad (ii) 微 \quad (iii) $10^{-9}$ \quad (iv) 吉\\全對 2 分，對兩至三項 1 分', r'(i) $10^{6}$ \quad (ii) micro \quad (iii) $10^{-9}$ \quad (iv) giga\\All correct 2 marks; two or three correct 1 mark', '2'),
     P(1, 1, r'把 6.8 ns 寫成以 s 為單位的科學記數法。', r'Write 6.8 ns in s in scientific notation.', r'$6.8\times10^{-9}$ s \quad 1A', r'$6.8\times10^{-9}$ s \quad 1A', '1A'),
     P(1, 1, r'把 0.035 GJ 換算成 MJ。', r'Convert 0.035 GJ to MJ.', r'35 MJ \quad 1A', r'35 MJ \quad 1A', '1A')],
    fig_zh=table([('詞頭', ['千', '兆', '(ii)', '納', '(iv)']), ('符號', ['k', 'M', 'μ', 'n', 'G']), ('數值', [r'$10^{3}$', '(i)', r'$10^{-6}$', '(iii)', r'$10^{9}$'])], hw=1.6, cw=1.3),
    fig_en=table([('prefix', ['kilo', 'mega', '(ii)', 'nano', '(iv)']), ('symbol', ['k', 'M', 'μ', 'n', 'G']), ('value', [r'$10^{3}$', '(i)', r'$10^{-6}$', '(iii)', r'$10^{9}$'])], hw=1.6, cw=1.3)))

Q.append(sq(3,
    r'一個圓柱體的半徑是 $r$、高度是 $h$（兩者都以 m 為單位）。一名學生記不起圓柱體體積 $V$ 的公式，寫了三個可能的式子：\\甲：$V=\pi r^{2}h$ \quad 乙：$V=2\pi rh$ \quad 丙：$V=\pi rh^{2}$',
    r'A cylinder has radius $r$ and height $h$ (both in m). A student cannot remember the formula for the volume $V$ of a cylinder and writes three possible expressions:\\X: $V=\pi r^{2}h$ \quad Y: $V=2\pi rh$ \quad Z: $V=\pi rh^{2}$',
    [P(1, 2, r'寫出體積的 SI 單位。', r'State the SI unit of volume.', r'm$^3$ \quad 1A', r'm$^3$ \quad 1A', '1A'),
     P(2, 2, r'用單位證明乙不可能正確。', r'Use units to show that Y cannot be correct.',
       r'$2\pi rh$ 的單位是 m $\times$ m $=$ m$^2$ \quad 1\\與體積的單位 m$^3$ 不同，所以乙不可能正確。\quad 1',
       r'The unit of $2\pi rh$ is m $\times$ m $=$ m$^2$ \quad 1\\which differs from the unit of volume, m$^3$, so Y cannot be correct. \quad 1', '1+1'),
     P(2, 3, r'甲和丙的單位都是 m$^3$。解釋為何單位檢查不能判斷甲和丙哪一個是正確的，並用一個方法判斷正確的式子。',
       r'Both X and Z have the unit m$^3$. Explain why a unit check cannot decide which of X and Z is correct, and use a method to decide the correct one.',
       r'單位正確只是必要條件，兩個式子單位相同時，單位檢查不能分辨它們。\quad 1\\例如想像一個扁圓柱（半徑 $r$ 大、高度 $h$ 小）：體積應約為底面積 $\pi r^{2}$ 乘高 $h$，所以甲正確。\quad 1',
       r'Correct units are only a necessary condition; when two expressions have the same unit, a unit check cannot tell them apart. \quad 1\\e.g. the volume should be the base area $\pi r^{2}$ times the height $h$ (consider a flat cylinder), so X is correct. \quad 1', '1+1')]))

R_E = 6.37e6
Cc = 2 * math.pi * R_E
tt5 = Cc / 250 / 3600
Q.append(sq(2,
    r'地球的半徑約為 $6.37\times10^{6}$ m。一架飛機以 250 m s$^{-1}$ 的速率沿赤道繞地球飛行一周（忽略飛行高度）。',
    r'The radius of the Earth is about $6.37\times10^{6}$ m. An aeroplane flies once round the Earth along the equator at a speed of 250 m s$^{-1}$ (ignore its height).',
    [P(2, 2, r'求赤道的周長，答案以 km 為單位並用科學記數法表示。', r'Find the circumference of the equator in km, in scientific notation.',
       r'$2\pi(6.37\times10^{6})=%s$ m \quad 1M\\$=%s$ km \quad 1A' % (sci(Cc, 3), sci(Cc / 1e3, 3)), r'$2\pi(6.37\times10^{6})=%s$ m \quad 1M\\$=%s$ km \quad 1A' % (sci(Cc, 3), sci(Cc / 1e3, 3)), '1M+1A'),
     P(2, 2, r'求飛機飛行一周所需的時間，答案以小時為單位。', r'Find the time taken to fly once round, in hours.',
       r'$t=\dfrac{%s}{250}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sci(Cc, 3), sci(Cc / 250, 3), sf(tt5, 3)), r'$t=\dfrac{%s}{250}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sci(Cc, 3), sci(Cc / 250, 3), sf(tt5, 3)), '1M+1A')]))

Q.append(sq(2,
    r'下圖中，$\vec{P}$ 和 $\vec{Q}$ 是兩個沿東西方向的位移。',
    r'In the figure, $\vec{P}$ and $\vec{Q}$ are two displacements along the east-west direction.',
    [P(1, 1, r'寫出 $\vec{P}$ 和 $\vec{Q}$ 的大小及方向。', r'State the magnitude and direction of $\vec{P}$ and of $\vec{Q}$.',
       r'$\vec{P}$：3 m 向東；$\vec{Q}$：5 m 向西 \quad 1A', r'$\vec{P}$: 3 m east; $\vec{Q}$: 5 m west \quad 1A', '1A'),
     P(2, 2, r'取向東為正，以正負號寫出 $\vec{P}$ 和 $\vec{Q}$，並指出哪一個位移較大。', r'Taking east as positive, write $\vec{P}$ and $\vec{Q}$ with signs, and state which displacement is larger in magnitude.',
       r'$\vec{P}=+3$ m，$\vec{Q}=-5$ m \quad 1A\\$\vec{Q}$ 的大小較大（5 m $>$ 3 m），負號只表示方向。\quad 1',
       r'$\vec{P}=+3$ m, $\vec{Q}=-5$ m \quad 1A\\$\vec{Q}$ is larger in magnitude (5 m $>$ 3 m); the minus sign only shows direction. \quad 1', '1A+1'),
     P(1, 2, r'一名學生說：「$-5$ °C 有負號，所以溫度也是向量。」指出他的錯誤。', r'A student says, "$-5$ °C has a minus sign, so temperature is also a vector." Point out his mistake.',
       r'溫度的負號表示低於 0 °C，不表示方向；溫度沒有方向，是標量。\quad 1', r'The minus sign of a temperature means below 0 °C, not a direction; temperature has no direction, so it is a scalar. \quad 1', '1')],
    **{'fig_zh': arrows('zh'), 'fig_en': arrows('en')}))

Q.append(sq(2,
    r'一物體沿直線移動，它與起點的距離 $d$（單位 m）與時間 $t$（單位 s）的關係是 $d=pt+qt^{2}$，其中 $p$ 和 $q$ 是常數。',
    r'An object moves along a straight line. Its distance $d$ (in m) from the starting point is related to the time $t$ (in s) by $d=pt+qt^{2}$, where $p$ and $q$ are constants.',
    [P(1, 1, r'寫出 $p$ 的單位。', r'State the unit of $p$.', r'm s$^{-1}$ \quad 1A', r'm s$^{-1}$ \quad 1A', '1A'),
     P(1, 1, r'寫出 $q$ 的單位。', r'State the unit of $q$.', r'm s$^{-2}$ \quad 1A', r'm s$^{-2}$ \quad 1A', '1A'),
     P(2, 2, r'若 $p=2.0$（SI 單位）、$q=0.50$（SI 單位），求 $t=4.0$ s 時的 $d$。', r'If $p=2.0$ and $q=0.50$ (SI units), find $d$ at $t=4.0$ s.',
       r'$d=2.0(4.0)+0.50(4.0)^{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(2.0 * 4 + 0.5 * 16, 2), r'$d=2.0(4.0)+0.50(4.0)^{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(2.0 * 4 + 0.5 * 16, 2), '1M+1A')]))

a8, rho8 = 2.00, 7.9
V8 = a8 ** 3 * 1e-6
rk = rho8 * 1000
Q.append(sq(3,
    r'一塊鋼正立方體的邊長是 2.00 cm，鋼的密度是 7.9 g cm$^{-3}$。',
    r'A steel cube has sides of 2.00 cm. The density of steel is 7.9 g cm$^{-3}$.',
    [P(1, 1, r'求正立方體的體積，答案以 m$^3$ 為單位。', r'Find the volume of the cube in m$^3$.', r'$(2.00\times10^{-2})^{3}=%s$ m$^3$ \quad 1A' % sci(V8, 3), r'$(2.00\times10^{-2})^{3}=%s$ m$^3$ \quad 1A' % sci(V8, 3), '1A'),
     P(2, 2, r'把鋼的密度換算成 kg m$^{-3}$。', r'Convert the density of steel to kg m$^{-3}$.',
       r'$7.9\times\dfrac{10^{-3}}{10^{-6}}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sci(rk, 2), r'$7.9\times\dfrac{10^{-3}}{10^{-6}}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sci(rk, 2), '1M+1A'),
     P(1, 1, r'求正立方體的質量，答案以 kg 為單位。', r'Find the mass of the cube in kg.', r'$(%s)(%s)=%s$ kg \quad 1A' % (sci(rk, 2), sci(V8, 3), sf(rk * V8, 2)),
       r'$(%s)(%s)=%s$ kg \quad 1A' % (sci(rk, 2), sci(V8, 3), sf(rk * V8, 2)), '1A')]))

Q.append(sq(1,
    r'國際單位制（SI）有七個基本單位。',
    r'The International System of Units (SI) has seven base units.',
    [P(2, 2, r'寫出長度、質量、時間和溫度的 SI 基本單位（名稱及符號）。', r'State the SI base units (name and symbol) of length, mass, time and temperature.',
       r'米 m；千克 kg；秒 s；開爾文 K \quad 全對 2 分，對兩至三項 1 分', r'metre m; kilogram kg; second s; kelvin K \quad all correct 2 marks; two or three correct 1 mark', '2'),
     P(1, 1, r'km h$^{-1}$ 是不是 SI 單位？寫出速率的 SI 單位。', r'Is km h$^{-1}$ an SI unit? State the SI unit of speed.',
       r'不是；m s$^{-1}$ \quad 1A', r'No; m s$^{-1}$ \quad 1A', '1A'),
     P(1, 2, r'為何科學家要使用一套統一的單位？', r'Why do scientists use one common system of units?',
       r'方便不同地方的人交流及比較量度結果，避免換算錯誤。\quad 1', r'So that results from different people/places can be communicated and compared easily, avoiding conversion mistakes. \quad 1', '1')]))

v10 = 18 / 3.6
Q.append(sq(2,
    r'下表是某天的天氣報告的一部分。',
    r'The table shows part of a weather report on a certain day.',
    [P(1, 1, r'表中哪一項是向量？', r'Which item in the table is a vector?', r'風（風速及風向）\quad 1A', r'wind (speed and direction) \quad 1A', '1A'),
     P(1, 1, r'「北風」指風由北面吹來。空氣向哪個方向移動？', r'"North wind" means the wind blows from the north. In which direction does the air move?', r'向南 \quad 1A', r'towards the south \quad 1A', '1A'),
     P(2, 2, r'把風速換算成 m s$^{-1}$。', r'Convert the wind speed to m s$^{-1}$.',
       r'$\dfrac{18\times1000}{3600}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v10, 2), r'$\dfrac{18\times1000}{3600}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v10, 2), '1M+1A')],
    fig_zh=table([('氣溫', ['18 °C']), ('相對濕度', ['75\\%']), ('雨量', ['3 mm']), ('風', ['北風 18 km h$^{-1}$'])], hw=2.2, cw=3.4),
    fig_en=table([('temperature', ['18 °C']), ('relative humidity', ['75\\%']), ('rainfall', ['3 mm']), ('wind', ['north wind 18 km h$^{-1}$'])], hw=3.0, cw=4.0)))

# =====================================================================
# scalar：S（7）
# =====================================================================
Q.append(s(1, 2, 2,
    r'把 0.065 kg 換算成 g。', r'Convert 0.065 kg to g.',
    r'$0.065\times1000$ \quad 1M\\$=65$ g \quad 1A', r'$0.065\times1000$ \quad 1M\\$=65$ g \quad 1A'))

Q.append(s(1, 2, 2,
    r'某種光的波長是 $5.4\times10^{-7}$ m。把它換算成 nm。', r'The wavelength of a light is $5.4\times10^{-7}$ m. Convert it to nm.',
    r'$\dfrac{5.4\times10^{-7}}{10^{-9}}$ \quad 1M\\$=540$ nm \quad 1A', r'$\dfrac{5.4\times10^{-7}}{10^{-9}}$ \quad 1M\\$=540$ nm \quad 1A'))

Q.append(s(2, 2, 3,
    r'一杯水的體積是 250 cm$^3$。把它換算成 m$^3$，答案以科學記數法表示。', r'A cup holds 250 cm$^3$ of water. Convert this to m$^3$ in scientific notation.',
    r'$250\times10^{-6}$ \quad 1M\\$=2.5\times10^{-4}$ m$^3$ \quad 1A', r'$250\times10^{-6}$ \quad 1M\\$=2.5\times10^{-4}$ m$^3$ \quad 1A'))

Q.append(s(2, 2, 3,
    r'一條電線的橫切面面積是 2.0 mm$^2$。把它換算成 m$^2$。', r'The cross-sectional area of a wire is 2.0 mm$^2$. Convert it to m$^2$.',
    r'1 mm$^2=(10^{-3})^{2}$ m$^2=10^{-6}$ m$^2$ \quad 1M\\$2.0\times10^{-6}$ m$^2$ \quad 1A', r'1 mm$^2=(10^{-3})^{2}$ m$^2=10^{-6}$ m$^2$ \quad 1M\\$2.0\times10^{-6}$ m$^2$ \quad 1A'))

Q.append(s(2, 2, 3,
    r'水的密度是 1000 kg m$^{-3}$，1 L $=1000$ cm$^3$。求 1.5 L 水的質量。', r'The density of water is 1000 kg m$^{-3}$ and 1 L $=1000$ cm$^3$. Find the mass of 1.5 L of water.',
    r'$V=1500$ cm$^3=1.5\times10^{-3}$ m$^3$ \quad 1M\\$m=1000\times1.5\times10^{-3}=1.5$ kg \quad 1A', r'$V=1500$ cm$^3=1.5\times10^{-3}$ m$^3$ \quad 1M\\$m=1000\times1.5\times10^{-3}=1.5$ kg \quad 1A'))

Q.append(s(3, 2, 3,
    r'在方程 $E=kv^{2}$ 中，$E$ 是能量（單位 J），$v$ 是速率（單位 m s$^{-1}$），$k$ 是常數。已知 1 J $=1$ kg m$^2$ s$^{-2}$，求 $k$ 的單位。',
    r'In the equation $E=kv^{2}$, $E$ is energy (in J), $v$ is speed (in m s$^{-1}$) and $k$ is a constant. Given that 1 J $=1$ kg m$^2$ s$^{-2}$, find the unit of $k$.',
    r'$k=\dfrac{E}{v^2}$，單位 $=\dfrac{\text{kg m}^2\text{ s}^{-2}}{\text{m}^2\text{ s}^{-2}}$ \quad 1M\\$=$ kg \quad 1A',
    r'$k=\dfrac{E}{v^2}$, unit $=\dfrac{\text{kg m}^2\text{ s}^{-2}}{\text{m}^2\text{ s}^{-2}}$ \quad 1M\\$=$ kg \quad 1A'))

ly = 3.0e8 * 365 * 24 * 3600
Q.append(s(3, 3, 3,
    r'光的速率是 $3.0\times10^{8}$ m s$^{-1}$。求光在一年（365 日）內走過的距離，答案以 m 為單位並用科學記數法表示。',
    r'The speed of light is $3.0\times10^{8}$ m s$^{-1}$. Find the distance travelled by light in one year (365 days), in m and in scientific notation.',
    r'1 年 $=365\times24\times3600=%s$ s \quad 1M\\距離 $=(3.0\times10^{8})(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sci(365 * 24 * 3600, 3), sci(365 * 24 * 3600, 3), sci(ly, 2)),
    r'1 year $=365\times24\times3600=%s$ s \quad 1M\\Distance $=(3.0\times10^{8})(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sci(365 * 24 * 3600, 3), sci(365 * 24 * 3600, 3), sci(ly, 2))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    n = {}
    for q in Q:
        n[(q['topic'], q['kind'])] = n.get((q['topic'], q['kind']), 0) + 1
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (m, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    assert n == {('meas', 'MC'): 33, ('meas', 'SQ'): 20, ('meas', 'S'): 13,
                 ('scalar', 'MC'): 17, ('scalar', 'SQ'): 10, ('scalar', 'S'): 7}, n
    dd = [q['diff'] for q in Q]
    return {k: dd.count(k) for k in (1, 2, 3)}, ''.join(q['answer'] for q in Q if q['kind'] == 'MC')


_STATS = _selfcheck()

if __name__ == '__main__':
    d, a = _STATS
    print('diff', d, 'MC ans', {k: a.count(k) for k in 'ABCD'})
