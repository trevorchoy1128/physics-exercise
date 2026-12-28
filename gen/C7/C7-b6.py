# C7 新題（批次 C7-b6）：聲波的干涉、可聽範圍與超聲波
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'interf': {'zh': '聲波的干涉', 'en': 'Interference of sound'},
    'range': {'zh': '可聽範圍與超聲波', 'en': 'Audible range and ultrasound'},
}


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
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def ms(v):
    return r'%s m s$^{-1}$' % v


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'gen': '訊號\\\\產生器', 'cro': '示波器', 'mic': '咪高峰', 'pos': '沿 XY 的位置 / m',
           'level': '咪高峰讀數', 'sea': '海水', 'bed': '海床', 'ship': '船', 'freq': '頻率 / Hz',
           'tb': '時基：%s', 'water': '水', 'tank': '水缸', 'sensor': '感應器'},
    'en': {'gen': 'signal\\\\generator', 'cro': 'CRO', 'mic': 'microphone', 'pos': 'position along XY / m',
           'level': 'microphone reading', 'sea': 'sea water', 'bed': 'sea bed', 'ship': 'ship', 'freq': 'frequency / Hz',
           'tb': 'time base: %s', 'water': 'water', 'tank': 'tank', 'sensor': 'sensor'},
}


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def dimv(x, y1, y2, lab=None, pos='right'):
    b = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x, y1, x, y2)
    if lab:
        b += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return b + ';'


def speaker(x, y, face='R', lab=None, labpos=None):
    """揚聲器符號，前緣在 x。"""
    s = 1 if face == 'R' else -1
    b = (r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - s * 0.55, y - 0.15, x - s * 0.3, y + 0.15) +
         r'\draw[thick,fill=white] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' %
         (x - s * 0.3, y - 0.15, x, y - 0.32, x, y + 0.32, x - s * 0.3, y + 0.15))
    if lab:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (labpos or 'above', x - s * 0.3, y + (0.32 if (labpos or 'above') == 'above' else -0.32), lab)
    return b


def genbox(L, x, y):
    return r'\draw[thick] (%.3f,%.3f) rectangle (%.3f,%.3f); \node[align=center,font=\footnotesize] at (%.3f,%.3f) {%s};' % (
        x - 0.65, y - 0.45, x + 0.65, y + 0.45, x, y, LAB[L]['gen'])


def mic(x, y):
    return r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.11); \draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x, y - 0.11, x, y - 0.4)


def spk(L, h=0.9, X=6.5, pts=(), paths=None, sep=None, dist=None, O=True, ylo=-2.0, yhi=2.2,
        lab=('S$_1$', 'S$_2$'), gen=True, walk=None):
    """兩揚聲器俯視圖。S1 在 (0,h)、S2 在 (0,-h)，面向右；直線 XY 在 x=X。
    pts=[(標籤, y)] 為 XY 上的點；paths=(y, 文字1, 文字2) 畫 S1P、S2P 並標距離；
    sep=兩揚聲器間距文字；dist=揚聲器至 XY 的距離文字；walk=箭咀表示沿 XY 行走。"""
    b = PIC
    b += speaker(0, h, 'R', lab[0], 'above') + speaker(0, -h, 'R', lab[1], 'below')
    if gen:
        b += genbox(L, -2.7, 0)
        b += r'\draw (-2.05,0.15) -- (-1.75,0.15) -- (-1.75,%.3f) -- (-0.55,%.3f);' % (h, h)
        b += r'\draw (-2.05,-0.15) -- (-1.75,-0.15) -- (-1.75,%.3f) -- (-0.55,%.3f);' % (-h, -h)
    if sep:
        b += dimv(-1.15, -h, h) + r'\node[right,inner sep=2pt] at (-1.1,0) {%s};' % sep
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f); \node[above] at (%.3f,%.3f) {X}; \node[below] at (%.3f,%.3f) {Y};' % (
        X, ylo, X, yhi, X, yhi, X, ylo)
    if O:
        b += r'\draw[densely dotted] (0.4,0) -- (%.3f,0); \fill (%.3f,0) circle (1.6pt); \node[right,inner sep=3pt] at (%.3f,0) {O};' % (X, X, X)
    for (pl, py) in pts:
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (X, py, X, py, pl)
    if paths:
        py, t1, t2 = paths
        b += r'\draw (0.05,%.3f) -- (%.3f,%.3f) node[pos=0.72,sloped,above,inner sep=2pt] {%s};' % (h, X, py, t1)
        b += r'\draw (0.05,%.3f) -- (%.3f,%.3f) node[pos=0.72,sloped,below,inner sep=2pt] {%s};' % (-h, X, py, t2)
    if walk:
        b += r'\draw[-{Stealth[length=2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (X + 0.75, walk[0], X + 0.75, walk[1])
    if dist:
        b += dimh(0, X, ylo - 0.55, dist)
    return b + END


def facing(L, Ltot, xm=None, lab_tot=None, lab_m=None):
    """兩揚聲器面對面，咪高峰 M 在兩者之間的連線上。"""
    W = 7.0
    b = PIC + speaker(0, 0, 'R', 'S$_1$', 'above') + speaker(W, 0, 'L', 'S$_2$', 'above')
    b += r'\draw[dashed] (0,0) -- (%.3f,0);' % W
    b += genbox(L, W / 2, -1.6)
    b += r'\draw (%.3f,-1.6) -- (-0.8,-1.6) -- (-0.8,0) -- (-0.55,0);' % (W / 2 - 0.65)
    b += r'\draw (%.3f,-1.6) -- (%.3f,-1.6) -- (%.3f,0) -- (%.3f,0);' % (W / 2 + 0.65, W + 0.8, W + 0.8, W + 0.55)
    if xm is not None:
        b += mic(xm, 0.11) + r'\node[above,inner sep=2pt] at (%.3f,0.25) {M};' % xm
    if lab_tot:
        b += dimh(0, W, 0.95, lab_tot, 'above')
    if lab_m and xm is not None:
        b += dimh(0, xm, -0.6, lab_m)
    return b + END


def collinear(L, x2=1.6, xp=6.5, sep=None, dp=None):
    """兩揚聲器在同一直線上，P 在 S2 前方的同一直線上。"""
    b = PIC + speaker(0, 0, 'R', 'S$_1$', 'above') + speaker(x2, 0, 'R', 'S$_2$', 'above')
    b += genbox(L, -0.3, -1.8)
    b += r'\draw (-0.95,-1.8) -- (-1.2,-1.8) -- (-1.2,0) -- (-0.55,0);'
    b += r'\draw (0.35,-1.8) -- (%.3f,-1.8) -- (%.3f,-0.15);' % (x2 - 0.42, x2 - 0.42)
    b += r'\draw[dashed] (%.3f,0) -- (%.3f,0); \fill (%.3f,0) circle (1.6pt); \node[above,inner sep=3pt] at (%.3f,0) {P};' % (x2 + 0.05, xp + 0.6, xp, xp)
    if sep:
        b += dimh(0, x2, 0.85, sep, 'above')
    if dp:
        b += dimh(x2, xp, -0.75, dp)
    return b + END


def graph(L, xs, ys, xmax, xstep, marks=(), ymax=1.0):
    """咪高峰讀數–位置線圖。xs: m；ys: 0–ymax。marks=[(x, 標籤)] 在橫軸上標記。"""
    W, H = 8.0, 3.0
    sx, sy = W / xmax, H / ymax
    b = PIC + r'\draw[-{Stealth[length=2.2mm]}] (0,0) -- (%.2f,0) node[below left,inner sep=2pt,yshift=-14pt] {%s};' % (W + 0.4, LAB[L]['pos'])
    b += r'\draw[-{Stealth[length=2.2mm]}] (0,0) -- (0,%.2f) node[above,inner sep=2pt] {%s};' % (H + 0.4, LAB[L]['level'])
    n = int(round(xmax / xstep))
    for i in range(n + 1):
        x = i * xstep * sx
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,inner sep=1pt,font=\footnotesize] {%s};' % (x, x, ('%g' % (i * xstep)))
        if i:
            b += r'\draw[gray!40,very thin] (%.3f,0) -- (%.3f,%.3f);' % (x, x, H)
    pts = ' -- '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in zip(xs, ys))
    b += r'\draw[thick] ' + pts + ';'
    for x, lab in marks:
        b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x * sx, H + 0.02, lab)
        b += r'\draw[densely dotted] (%.3f,0) -- (%.3f,%.3f);' % (x * sx, x * sx, H)
    return b + END


def cro(L, cycles, amp=2.0, nx=10, ny=8, tb=None, phase=0.0):
    """示波器屏幕：nx×ny 正方形格（每格 0.45 cm），正弦波在 nx 格內有 cycles 個周期，振幅 amp 格。"""
    g = 0.45
    W, H = nx * g, ny * g
    b = PIC + r'\draw[step=%.2f,gray!50,very thin] (0,0) grid (%.3f,%.3f); \draw[thick] (0,0) rectangle (%.3f,%.3f);' % (g, W, H, W, H)
    b += r'\draw[gray] (0,%.3f) -- (%.3f,%.3f);' % (H / 2, W, H / 2)
    N = 240
    pts = []
    for i in range(N + 1):
        x = W * i / N
        y = H / 2 + amp * g * math.sin(2 * math.pi * cycles * i / N + phase)
        pts.append('(%.3f,%.3f)' % (x, y))
    b += r'\draw[thick] ' + ' -- '.join(pts) + ';'
    if tb:
        b += r'\node[below,inner sep=3pt] at (%.3f,0) {%s};' % (W / 2, LAB[L]['tb'] % tb)
    return b + END


def fline(L, pts, regions=True):
    """頻率數線（對數刻度 10 Hz – 1 MHz）。pts=[(f, 標籤)]。"""
    s = 1.5
    X = lambda f: (math.log10(f) - 1) * s
    b = PIC + r'\draw[-{Stealth[length=2.2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (X(1e6) + 0.3, LAB[L]['freq'])
    for f, t in [(10, '10'), (100, '$10^{2}$'), (1e3, '$10^{3}$'), (1e4, '$10^{4}$'), (1e5, '$10^{5}$'), (1e6, '$10^{6}$')]:
        b += r'\draw (%.3f,0) -- (%.3f,-0.1) node[below,inner sep=1pt,font=\footnotesize] {%s};' % (X(f), X(f), t)
    for f in (20, 2e4):
        b += r'\draw[thick] (%.3f,-0.25) -- (%.3f,1.2);' % (X(f), X(f))
    b += r'\node[above,font=\footnotesize] at (%.3f,1.2) {20 Hz}; \node[above,font=\footnotesize] at (%.3f,1.2) {20 kHz};' % (X(20), X(2e4))
    for f, t in pts:
        b += r'\draw[-{Stealth[length=1.8mm]}] (%.3f,0.65) -- (%.3f,0.05); \node[above,inner sep=1pt] at (%.3f,0.65) {%s};' % (X(f), X(f), X(f), t)
    return b + END


def table(rows, hw=2.6, cw=1.5, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格（每行一個物理量）。"""
    ncol = len(rows[0][1]) + 1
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def sonar(L, dep):
    """船以超聲波量度海深（不按比例）。"""
    t = LAB[L]
    b = PIC + r'\fill[gray!12] (0,0) rectangle (7,-3.2); \draw (0,0) -- (7,0);'
    b += r'\draw[thick,fill=white] (2.2,0.0) -- (2.5,-0.35) -- (4.5,-0.35) -- (4.9,0.0) -- (4.9,0.25) -- (2.2,0.25) -- cycle;'
    b += r'\draw[thick,fill=white] (3.1,0.25) rectangle (4.0,0.65); \node[above] at (3.55,0.65) {%s};' % t['ship']
    b += r'\draw[thick] (0,-3.2) -- (7,-3.2);'
    for i in range(15):
        b += r'\draw (%.2f,-3.2) -- (%.2f,-3.45);' % (0.2 + i * 0.46, 0.0 + i * 0.46)
    b += r'\node[below right] at (0,-3.45) {%s};' % t['bed'] + r'\node[right] at (0.1,-0.5) {%s};' % t['sea']
    b += ray(3.3, -0.35, 3.3, -3.2) + ray(3.8, -3.2, 3.8, -0.35)
    b += dimv(5.6, -0.35, -3.2, dep)
    b += r'\draw[gray] (4.5,-0.35) -- (5.8,-0.35);'
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []


def mc(diff, topic, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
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


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def near(x, y, tol=1e-9):
    return abs(x - y) < tol * max(1, abs(y))


Q = []
IN, RG = 'interf', 'range'

# =====================================================================
# 干涉 MC（33 題）
# =====================================================================
# I-MC1 易：相干條件
Q.append(mc(1, IN,
    r'兩個揚聲器要在空曠的地方產生穩定的干涉圖樣（固定的大聲和細聲位置）。下列哪一個安排最合適？',
    r'Two loudspeakers are to produce a stable interference pattern (fixed positions of loud and soft sound) in an open area. Which of the following arrangements is the most suitable?',
    ('把兩個揚聲器連接到同一個訊號產生器', 'Connect both loudspeakers to the same signal generator'),
    [('把兩個揚聲器分別連接到兩個調校至相同音量的訊號產生器', 'Connect the loudspeakers to two signal generators set to the same volume'),
     ('令一個揚聲器發出的聲音比另一個響得多', 'Make one loudspeaker much louder than the other'),
     ('令兩個揚聲器發出頻率不同的聲音', 'Make the two loudspeakers emit sounds of different frequencies')], 'A',
    r'穩定的干涉需要相干波源：頻率相同、相位差恆定。接到同一個訊號產生器的兩個揚聲器同步振動，符合要求。B：兩個獨立的訊號產生器的頻率不會完全相同，相位差會不斷改變；C：響度不同只會令細聲位置不夠靜，並非產生干涉的條件；D：頻率不同便不相干。',
    r'A stable pattern needs coherent sources: same frequency and constant phase difference. Two loudspeakers driven by the same signal generator vibrate in step. B: two separate generators never have exactly the same frequency, so the phase difference keeps changing; C: unequal loudness only makes the soft positions less quiet and is not a condition for interference; D: different frequencies are not coherent.'))

# I-MC2 易：程差 = 3λ
lam = 0.40
d1, d2 = 5.30, 4.10
nd = (d1 - d2) / lam
assert near(nd, 3)
Q.append(mc(1, IN,
    r'兩個同相的揚聲器發出波長為 0.40 m 的聲音。P 點與兩個揚聲器的距離分別為 5.30 m 和 4.10 m。下列哪一項正確描述 P 點的聲音？',
    r'Two loudspeakers in phase emit sound of wavelength 0.40 m. Point P is 5.30 m and 4.10 m from the two loudspeakers. Which of the following correctly describes the sound at P?',
    ('大聲，因為程差是波長的 3 倍', 'Loud, because the path difference is 3 wavelengths'),
    [('細聲，因為程差是波長的 3 倍，3 是奇數', 'Soft, because the path difference is 3 wavelengths and 3 is odd'),
     ('細聲，因為兩個聲波走了不同的距離', 'Soft, because the two sound waves travel different distances'),
     ('大聲，因為程差是半波長的 3 倍', 'Loud, because the path difference is 3 half-wavelengths')], 'B',
    r'程差 $=5.30-4.10=1.20$ m $=\dfrac{1.20}{0.40}\lambda=3\lambda$，是波長的整數倍，兩波同相到達，發生相長干涉，所以大聲。A：整數倍波長不論奇偶都是相長干涉；C：程差不為零也可以是相長干涉；D：半波長的奇數倍（$1.5\lambda$）會是細聲，而且計算錯誤。',
    r'Path difference $=5.30-4.10=1.20$ m $=\dfrac{1.20}{0.40}\lambda=3\lambda$, a whole number of wavelengths, so the waves arrive in phase and interfere constructively: loud. A: any whole number of wavelengths (odd or even) gives constructive interference; C: a non-zero path difference can still give constructive interference; D: an odd number of half-wavelengths ($1.5\lambda$) would give a soft sound, and the working is wrong.'))

# I-MC3 易：程差以 λ 表示
v, f, dd = 330, 550, 0.90
lam = v / f
r = dd / lam
assert near(r, 1.5)
Q.append(mc(1, IN,
    r'兩個同相的揚聲器發出頻率為 550 Hz 的聲音。Q 點與兩個揚聲器的程差為 0.90 m。空氣中的聲速為 %s。以聲波波長 $\lambda$ 表示，Q 點的程差是多少？' % ms(330),
    r'Two loudspeakers in phase emit sound of frequency 550 Hz. The path difference at point Q from the two loudspeakers is 0.90 m. The speed of sound in air is %s. What is the path difference at Q in terms of the wavelength $\lambda$?' % ms(330),
    r'$1.5\lambda$', [r'$0.67\lambda$', r'$3\lambda$', r'$0.75\lambda$'], 'C',
    r'$\lambda=\dfrac{v}{f}=\dfrac{330}{550}=0.60$ m；程差 $=\dfrac{0.90}{0.60}\lambda=1.5\lambda$（Q 是細聲位置）。A：把比例倒轉（$0.60/0.90$）；B：以半波長 0.30 m 去除；D：把 $\lambda$ 錯算成 $1.2$ m。',
    r'$\lambda=\dfrac{v}{f}=\dfrac{330}{550}=0.60$ m; path difference $=\dfrac{0.90}{0.60}\lambda=1.5\lambda$ (Q is a soft position). A: ratio inverted ($0.60/0.90$); B: divided by the half-wavelength 0.30 m; D: $\lambda$ wrongly taken as $1.2$ m.'))

# I-MC4 易：表中哪一點大聲
pts = {'A': 0.25, 'B': 0.75, 'C': 1.00, 'D': 1.25}
lam = 0.50
loud = [k for k, x in pts.items() if near(x / lam, round(x / lam))]
assert loud == ['C']
Q.append(mc(1, IN,
    r'兩個同相的揚聲器發出波長為 0.50 m 的聲音。下表列出 A、B、C、D 四點與兩個揚聲器的程差。哪一點的聲音最大？',
    r'Two loudspeakers in phase emit sound of wavelength 0.50 m. The table shows the path differences of points A, B, C and D from the two loudspeakers. At which point is the sound loudest?',
    'C', ['A', 'B', 'D'], 'C',
    r'程差為波長整數倍的位置發生相長干涉：C 的程差 $1.00$ m $=2\lambda$，所以最大聲。A（$0.5\lambda$）、B（$1.5\lambda$）、D（$2.5\lambda$）都是半波長的奇數倍，是細聲位置。',
    r'Constructive interference occurs where the path difference is a whole number of wavelengths: at C it is $1.00$ m $=2\lambda$, so C is loudest. A ($0.5\lambda$), B ($1.5\lambda$) and D ($2.5\lambda$) are odd numbers of half-wavelengths, i.e. soft positions.',
    fig_zh=table([('點', ['A', 'B', 'C', 'D']), ('程差 / m', ['0.25', '0.75', '1.00', '1.25'])], hw=2.2, cw=1.2),
    fig_en=table([('point', ['A', 'B', 'C', 'D']), ('path difference / m', ['0.25', '0.75', '1.00', '1.25'])], hw=3.4, cw=1.2)))

# I-MC5 易：顯示哪種波的性質
Q.append(mc(1, IN,
    r'兩個揚聲器連接到同一個訊號產生器。一名學生在揚聲器前方沿一條直線慢慢行走，交替地聽到大聲和細聲。這現象顯示聲音的哪一種波動性質？',
    r'Two loudspeakers are connected to the same signal generator. A student walks slowly along a straight line in front of the loudspeakers and hears loud and soft sounds alternately. Which wave property of sound does this show?',
    ('干涉', 'interference'), [('反射', 'reflection'), ('折射', 'refraction'), ('衍射', 'diffraction')], 'D',
    r'兩個相干聲源發出的聲波疊加，在某些位置相長（大聲）、某些位置相消（細聲），這是干涉。反射、折射、衍射都不會令聲音沿直線出現有規律的大細交替。',
    r'Sound waves from two coherent sources superpose, interfering constructively (loud) at some positions and destructively (soft) at others: interference. Reflection, refraction and diffraction do not give a regular loud–soft pattern along a line.'))

# I-MC6 易：中垂線上頻率改變
Q.append(mc(1, IN,
    r'兩個同相的揚聲器發出頻率為 500 Hz 的聲音。M 點位於兩個揚聲器連線的中垂線上，M 點的聲音大聲。若把頻率調至 800 Hz（兩揚聲器仍然同相），M 點的聲音會怎樣？',
    r'Two loudspeakers in phase emit sound of frequency 500 Hz. Point M lies on the perpendicular bisector of the line joining the loudspeakers and the sound at M is loud. If the frequency is changed to 800 Hz (the loudspeakers are still in phase), what happens to the sound at M?',
    ('仍然大聲', 'It is still loud'),
    [('變成細聲', 'It becomes soft'), ('大聲、細聲不斷交替', 'It keeps changing between loud and soft'),
     ('變成介乎大聲與細聲之間', 'It becomes between loud and soft')], 'A',
    r'M 在中垂線上，與兩個揚聲器等距，程差為零。不論波長是多少，零程差都是相長干涉，所以 M 點仍然大聲（只是音調變高）。',
    r'M is on the perpendicular bisector, equidistant from both loudspeakers, so the path difference is zero. Zero path difference gives constructive interference for any wavelength, so M is still loud (only the pitch is higher).'))

# I-MC7 易：第 2 個大聲位置（O 不計）的程差
v, f = 336, 420
lam = v / f
assert near(lam, 0.8)
Q.append(mc(1, IN,
    r'兩個同相的揚聲器發出頻率為 420 Hz 的聲音，空氣中的聲速為 %s。O 點位於兩揚聲器連線的中垂線上。一名學生由 O 點沿一條與兩揚聲器連線平行的直線行走。在 O 點以外，他遇到的第 2 個大聲位置與兩個揚聲器的程差是多少？' % ms(336),
    r'Two loudspeakers in phase emit sound of frequency 420 Hz. The speed of sound in air is %s. Point O is on the perpendicular bisector of the line joining the loudspeakers. A student walks from O along a straight line parallel to the line joining the loudspeakers. Apart from O, what is the path difference from the two loudspeakers at the 2nd loud position he reaches?' % ms(336),
    '1.60 m', ['0.80 m', '1.20 m', '0.40 m'], 'B',
    r'$\lambda=\dfrac{336}{420}=0.80$ m。O 點程差為零；之後的大聲位置程差為 $\lambda$、$2\lambda$……，所以第 2 個是 $2\lambda=1.60$ m。A：把 O 當作第 1 個大聲位置；C：$1.5\lambda$ 是第 2 個細聲位置；D：$0.5\lambda$ 是第 1 個細聲位置。',
    r'$\lambda=\dfrac{336}{420}=0.80$ m. The path difference at O is zero; the later loud positions have $\lambda$, $2\lambda$, … so the 2nd one is $2\lambda=1.60$ m. A: O counted as the 1st loud position; C: $1.5\lambda$ is the 2nd soft position; D: $0.5\lambda$ is the 1st soft position.'))

# I-MC8 中：令大細位置更密
Q.append(mc(2, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 發出相同頻率的聲音。一名學生沿直線 XY 行走，聽到大聲和細聲交替出現（見下圖，不按比例）。下列哪些改變會令 XY 上相鄰大聲位置之間的距離減小？\\(1) 提高聲音的頻率\\(2) 把兩個揚聲器移得更遠離對方\\(3) 把直線 XY 移到離揚聲器較遠的地方',
    r'Two loudspeakers S$_1$ and S$_2$ in phase emit sound of the same frequency. A student walks along the straight line XY and hears loud and soft sounds alternately (see the figure, not to scale). Which of the following changes would decrease the distance between adjacent loud positions on XY?\\(1) increasing the frequency of the sound\\(2) moving the two loudspeakers farther apart\\(3) moving the line XY farther from the loudspeakers',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 頻率提高，波長變短，較短的距離已令程差改變一個波長，大聲位置較密。(2) 揚聲器相距愈遠，沿 XY 走同一距離時程差改變得愈多，大聲位置較密。(3) XY 離揚聲器愈遠，程差改變得愈慢，大聲位置相距較遠，所以 (3) 錯。（遠處時相鄰大聲位置距離約為 $\dfrac{\lambda D}{a}$。）',
    r'(1) A higher frequency gives a shorter wavelength, so a shorter distance changes the path difference by one wavelength: loud positions closer together. (2) With the loudspeakers farther apart, the path difference changes faster along XY: closer together. (3) With XY farther away, the path difference changes more slowly, so the loud positions are farther apart; (3) is wrong. (Far away, the spacing is about $\dfrac{\lambda D}{a}$.)',
    **figs(spk, walk=(0.3, 1.5))))

# I-MC9 易：細聲位置兩波的相位
Q.append(mc(1, IN,
    r'兩個同相的揚聲器發出相同頻率的聲音。在一個細聲位置，由兩個揚聲器傳來的聲波',
    r'Two loudspeakers in phase emit sound of the same frequency. At a soft position, the sound waves from the two loudspeakers',
    ('反相到達，一個波的密部與另一個波的疏部相遇', 'arrive in antiphase: a compression of one wave meets a rarefaction of the other'),
    [('同相到達，密部與密部相遇', 'arrive in phase: compression meets compression'),
     ('以不同的頻率到達', 'arrive with different frequencies'),
     ('以不同的速率到達', 'arrive with different speeds')], 'D',
    r'細聲位置的程差是半波長的奇數倍，兩波反相到達，密部遇上疏部，發生相消干涉。A 是大聲位置的情況；兩波的頻率及速率都相同，所以 B、C 錯。',
    r'At a soft position the path difference is an odd number of half-wavelengths, so the waves arrive in antiphase: compression meets rarefaction, giving destructive interference. A describes a loud position; both waves have the same frequency and speed, so B and C are wrong.'))

# I-MC10 中：細聲位置仍聽到聲音
Q.append(mc(2, IN,
    r'在兩個同相揚聲器的干涉實驗中，一名學生發現在細聲位置仍然聽到微弱的聲音。下列哪些可以解釋這現象？\\(1) 該點與兩個揚聲器的距離不同，兩個聲波到達時的振幅不相等。\\(2) 附近的牆壁反射了聲音到該點。\\(3) 兩個揚聲器發出的聲波在空氣中的速率不同。',
    r'In an interference experiment with two loudspeakers in phase, a student finds that a faint sound can still be heard at a soft position. Which of the following can explain this?\\(1) The point is at different distances from the two loudspeakers, so the two sound waves arrive with unequal amplitudes.\\(2) Nearby walls reflect sound to the point.\\(3) The sound waves from the two loudspeakers travel at different speeds in air.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 合成振幅 $=|A_1-A_2|$，振幅不相等便不能完全抵消。(2) 反射聲也會到達該點，不會被抵消。(3) 錯：同一介質中聲速相同。',
    r'(1) The resultant amplitude is $|A_1-A_2|$, which is not zero if the amplitudes differ. (2) Reflected sound also reaches the point and is not cancelled. (3) Wrong: sound travels at the same speed in the same medium.'))

# I-MC11 中：哪一個頻率令 P 大聲
v, dd = 330, 0.60
fs = {'275 Hz': 275, '550 Hz': 550, '825 Hz': 825, '1375 Hz': 1375}
ratios = {k: dd / (v / x) for k, x in fs.items()}
assert near(ratios['550 Hz'], 1) and near(ratios['275 Hz'], 0.5) and near(ratios['825 Hz'], 1.5) and near(ratios['1375 Hz'], 2.5)
Q.append(mc(2, IN,
    r'兩個同相的揚聲器發出相同頻率的聲音。P 點與兩個揚聲器的程差為 0.60 m，空氣中的聲速為 %s。揚聲器的頻率是下列哪一個時，P 點的聲音最大？' % ms(330),
    r'Two loudspeakers in phase emit sound of the same frequency. The path difference at point P from the two loudspeakers is 0.60 m. The speed of sound in air is %s. For which of the following frequencies is the sound at P loudest?' % ms(330),
    '550 Hz', ['275 Hz', '825 Hz', '1375 Hz'], 'B',
    r'大聲條件：程差 $=n\lambda$。550 Hz：$\lambda=\dfrac{330}{550}=0.60$ m，程差 $=\lambda$（相長）。275 Hz：$\lambda=1.20$ m，程差 $=0.5\lambda$；825 Hz：$\lambda=0.40$ m，程差 $=1.5\lambda$；1375 Hz：$\lambda=0.24$ m，程差 $=2.5\lambda$。這三個都是細聲。',
    r'Loud: path difference $=n\lambda$. 550 Hz: $\lambda=\dfrac{330}{550}=0.60$ m, path difference $=\lambda$ (constructive). 275 Hz: $\lambda=1.20$ m, $0.5\lambda$; 825 Hz: $\lambda=0.40$ m, $1.5\lambda$; 1375 Hz: $\lambda=0.24$ m, $2.5\lambda$. These three are all soft.'))
assert near(330 / 550, 0.6)

# I-MC12 易：示波器顯示細聲位置
Q.append(mc(1, IN,
    r'兩個同相的揚聲器發出 1.2 kHz 的聲音。一個連接到示波器的咪高峰先放在一個大聲位置，然後移到一個細聲位置（示波器設定不變）。與大聲位置相比，在細聲位置示波器上的波形',
    r'Two loudspeakers in phase emit sound of 1.2 kHz. A microphone connected to a CRO is first placed at a loud position and then moved to a soft position (CRO settings unchanged). Compared with the loud position, the trace at the soft position has',
    ('振幅較小，頻率相同', 'a smaller amplitude and the same frequency'),
    [('振幅相同，頻率較低', 'the same amplitude and a lower frequency'),
     ('振幅較小，頻率較低', 'a smaller amplitude and a lower frequency'),
     ('成為一條沒有起伏的直線（因為兩個聲波必定完全抵消）', 'become a flat line (as the two waves must cancel completely)')], 'A',
    r'干涉只改變合成振幅，不改變頻率：細聲位置振幅較小，頻率仍是 1.2 kHz。一般而言兩波振幅不完全相等，不會完全抵消，所以 D 錯。',
    r'Interference changes only the resultant amplitude, not the frequency: at a soft position the amplitude is smaller and the frequency is still 1.2 kHz. In general the two amplitudes are not exactly equal and do not cancel completely, so D is wrong.'))

# I-MC13 中：由圖中距離判斷 P 是第幾個大聲位置
v, f = 330, 1375
lam = v / f
d1, d2 = 6.45, 5.25
nn = (d1 - d2) / lam
assert near(lam, 0.24) and near(nn, 5)
Q.append(mc(2, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 發出頻率為 1375 Hz 的聲音，空氣中的聲速為 %s。O 點位於兩揚聲器連線的中垂線上。P 點與 S$_1$、S$_2$ 的距離如下圖所示（不按比例）。由 O 點沿 XY 走到 P 點，P 點是甚麼位置？' % ms(330),
    r'Two loudspeakers S$_1$ and S$_2$ in phase emit sound of frequency 1375 Hz. The speed of sound in air is %s. Point O is on the perpendicular bisector of the line joining the loudspeakers. The distances of point P from S$_1$ and S$_2$ are shown in the figure (not to scale). Going from O along XY to P, what is P?' % ms(330),
    ('O 點以外的第 5 個大聲位置', 'the 5th loud position apart from O'),
    [('O 點以外的第 5 個細聲位置', 'the 5th soft position apart from O'),
     ('O 點以外的第 10 個大聲位置', 'the 10th loud position apart from O'),
     ('O 點以外的第 4 個大聲位置', 'the 4th loud position apart from O')], 'A',
    r'$\lambda=\dfrac{330}{1375}=0.24$ m；程差 $=6.45-5.25=1.20$ m $=5\lambda$，所以 P 是 O 點以外的第 5 個大聲位置。B：$5\lambda$ 是整數倍，不是細聲；C：以半波長計算；D：把 O 當作第 1 個大聲位置。',
    r'$\lambda=\dfrac{330}{1375}=0.24$ m; path difference $=6.45-5.25=1.20$ m $=5\lambda$, so P is the 5th loud position apart from O. B: $5\lambda$ is a whole number of wavelengths, not soft; C: counted in half-wavelengths; D: O counted as the 1st loud position.',
    **figs(spk, pts=[('P', 1.5)], paths=(1.5, '5.25 m', '6.45 m'))))

# I-MC14 中：由第 4 個大聲位置求聲速
f, dd, n = 1560, 0.88, 4
lam = dd / n
v = f * lam
assert near(v, 343.2)
Q.append(mc(2, IN,
    r'一名學生用兩個同相、發出 1560 Hz 聲音的揚聲器量度聲速。她把咪高峰由中垂線上的一點開始沿直線移動，在 O 點以外的第 4 個大聲位置量得程差為 0.88 m。由此求得的聲速是多少？',
    r'A student measures the speed of sound using two loudspeakers in phase emitting sound of 1560 Hz. She moves a microphone along a straight line starting from a point on the perpendicular bisector, and at the 4th loud position (not counting the starting point) she measures a path difference of 0.88 m. What value of the speed of sound does she obtain?',
    sf(v, 3) + ' ' + ms('')[1:], [sf(f * dd / 3, 3) + ' ' + ms('')[1:], sf(f * dd / 3.5, 3) + ' ' + ms('')[1:], sf(f * dd / 8, 3) + ' ' + ms('')[1:]], 'D',
    r'第 4 個大聲位置程差 $=4\lambda$：$\lambda=\dfrac{0.88}{4}=0.22$ m，$v=f\lambda=1560\times0.22=%s$ m s$^{-1}$。A：當作 $3\lambda$（把起點算作第 1 個）；B：當作 $3.5\lambda$（細聲位置）；C：當作 $8\lambda$（以半波長計算）。' % sf(v, 3),
    r'The 4th loud position has path difference $4\lambda$: $\lambda=\dfrac{0.88}{4}=0.22$ m, $v=f\lambda=1560\times0.22=%s$ m s$^{-1}$. A: taken as $3\lambda$ (starting point counted as the 1st); B: taken as $3.5\lambda$ (a soft position); C: taken as $8\lambda$ (counted in half-wavelengths).' % sf(v, 3)))

# I-MC15 難：頻率由 250 Hz 增至 1250 Hz，P 點細聲多少次
v, dd = 336, 0.84
fsoft = [(2 * n - 1) * v / (2 * dd) for n in range(1, 10)]
cnt = len([x for x in fsoft if 250 < x < 1250])
floud = [n * v / dd for n in range(1, 10)]
cntl = len([x for x in floud if 250 < x < 1250])
assert cnt == 2 and cntl == 3
Q.append(mc(3, IN,
    r'兩個同相的揚聲器發出相同頻率的聲音，P 點與兩個揚聲器的程差為 0.84 m，空氣中的聲速為 %s。把揚聲器的頻率由 250 Hz 慢慢增加至 1250 Hz，期間 P 點的聲音會變成最細多少次？' % ms(336),
    r'Two loudspeakers in phase emit sound of the same frequency. The path difference at point P from the two loudspeakers is 0.84 m and the speed of sound in air is %s. The frequency is slowly increased from 250 Hz to 1250 Hz. How many times does the sound at P become softest during this process?' % ms(336),
    '2', ['3', '4', '5'], 'A',
    r'最細時程差 $=(n-\tfrac12)\lambda$，即 $f=\dfrac{(2n-1)v}{2\times0.84}=(2n-1)\times200$ Hz $=200,\,600,\,1000,\,1400,\ldots$ Hz。介乎 250 Hz 與 1250 Hz 的只有 600 Hz 和 1000 Hz，共 2 次。B：3 是最大聲的次數（400、800、1200 Hz）；C、D：把大聲和細聲一併計算或誤用 $f=nv/(2\times0.84)$。',
    r'Softest when path difference $=(n-\tfrac12)\lambda$, i.e. $f=\dfrac{(2n-1)v}{2\times0.84}=(2n-1)\times200$ Hz $=200,\,600,\,1000,\,1400,\ldots$ Hz. Only 600 Hz and 1000 Hz lie between 250 Hz and 1250 Hz: 2 times. B: 3 is the number of loudest positions (400, 800, 1200 Hz); C, D: loud and soft counted together, or $f=nv/(2\times0.84)$ wrongly used.'))

# I-MC16 中：反相揚聲器，程差 1.5λ
Q.append(mc(2, IN,
    r'兩個揚聲器連接到同一個訊號產生器，但其中一個揚聲器的兩條接線被對調，令兩者反相振動。R 點與兩個揚聲器的程差為 $1.5\lambda$（$\lambda$ 為聲波的波長）。R 點的聲音是',
    r'Two loudspeakers are connected to the same signal generator, but the two wires of one loudspeaker are interchanged so that they vibrate in antiphase. The path difference at point R from the two loudspeakers is $1.5\lambda$, where $\lambda$ is the wavelength of the sound. The sound at R is',
    ('大聲，因為兩個聲波同相到達', 'loud, because the two waves arrive in phase'),
    [('細聲，因為程差是半波長的奇數倍', 'soft, because the path difference is an odd number of half-wavelengths'),
     ('細聲，因為兩個揚聲器反相', 'soft, because the loudspeakers are in antiphase'),
     ('沒有固定的大細，因為反相的聲源不相干', 'not steady, because sources in antiphase are not coherent')], 'C',
    r'程差 $1.5\lambda$ 本身令兩波相差半個周期；兩個聲源又本來反相，再相差半個周期，合共一個周期，即同相到達，所以大聲。A 只適用於同相聲源；B 只考慮聲源；D：反相聲源的相位差恆定，仍然相干。',
    r'The path difference $1.5\lambda$ gives a phase lag of half a cycle; the sources are already in antiphase (another half cycle), giving one whole cycle in total, so the waves arrive in phase: loud. A applies only to sources in phase; B considers only the sources; D: sources in antiphase have a constant phase difference and are still coherent.'))

# I-MC17 難：面對面揚聲器，咪高峰沿連線移動
v, f = 344, 860
lam = v / f
assert near(lam, 0.4)
Q.append(mc(3, IN,
    r'如下圖所示，兩個面對面的揚聲器 S$_1$ 和 S$_2$ 連接到同一個訊號產生器，同相地發出 860 Hz 的聲音。咪高峰 M 沿兩揚聲器之間的連線移動。空氣中的聲速為 %s。相鄰兩個細聲位置相距多遠？' % ms(344),
    r'As shown in the figure, two loudspeakers S$_1$ and S$_2$ facing each other are connected to the same signal generator and emit sound of 860 Hz in phase. A microphone M is moved along the line between the loudspeakers. The speed of sound in air is %s. What is the distance between two adjacent soft positions?' % ms(344),
    '0.200 m', ['0.400 m', '0.100 m', '0.800 m'], 'A',
    r'$\lambda=\dfrac{344}{860}=0.400$ m。M 向 S$_2$ 移動 $x$ 時，與 S$_1$ 的距離增加 $x$，與 S$_2$ 的距離減少 $x$，程差改變 $2x$。程差每改變 $\lambda$ 便出現下一個細聲位置，所以 $2x=\lambda$，$x=\dfrac{\lambda}{2}=0.200$ m。B：以為移動 $\lambda$；C：$\dfrac{\lambda}{4}$；D：$2\lambda$。',
    r'$\lambda=\dfrac{344}{860}=0.400$ m. When M moves $x$ towards S$_2$, its distance from S$_1$ increases by $x$ and from S$_2$ decreases by $x$, so the path difference changes by $2x$. The next soft position occurs when the path difference changes by $\lambda$: $2x=\lambda$, $x=\dfrac{\lambda}{2}=0.200$ m. B: taken as $\lambda$; C: $\dfrac{\lambda}{4}$; D: $2\lambda$.',
    **figs(facing, 3.0, xm=3.0)))

# I-MC18 難：畢氏定理求程差，再求令 P 最細的最低頻率
a, D = 1.50, 4.00
v = 340
dS2 = D
dS1 = math.hypot(D, a)
dd = dS1 - dS2
fmin = v / (2 * dd)
dd3 = float(sf(dd, 3))
Q.append(mc(3, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 相距 1.50 m，直線 XY 與兩揚聲器的連線平行，相距 4.00 m。P 點在 XY 上，位於 S$_2$ 的正前方。空氣中的聲速為 %s。要令 P 點的聲音最細，揚聲器的最低頻率是多少？' % ms(340),
    r'Two loudspeakers S$_1$ and S$_2$ in phase are 1.50 m apart. The straight line XY is parallel to the line joining the loudspeakers and 4.00 m from it. Point P on XY is directly in front of S$_2$. The speed of sound in air is %s. What is the lowest frequency of the loudspeakers for which the sound at P is softest?' % ms(340),
    sf(fmin, 3) + ' Hz', [sf(v / dd, 3) + ' Hz', sf(v / (2 * 1.5), 3) + ' Hz', sf(v / (2 * (dS1 - 0)), 3) + ' Hz'], 'B',
    r'S$_2$P $=4.00$ m，S$_1$P $=\sqrt{4.00^2+1.50^2}=%s$ m，程差 $=%s$ m。最低頻率對應最長波長：程差 $=\dfrac{\lambda}{2}$，$\lambda=%s$ m，$f=\dfrac{340}{%s}=%s$ Hz。A：以程差 $=\lambda$ 計算（大聲）；C：把兩揚聲器的間距當作程差；D：把 S$_1$P 當作程差。' % (sf(dS1, 4), sf(dd, 3), sf(2 * dd, 3), sf(2 * dd, 3), sf(fmin, 3)),
    r'S$_2$P $=4.00$ m, S$_1$P $=\sqrt{4.00^2+1.50^2}=%s$ m, path difference $=%s$ m. The lowest frequency means the longest wavelength: path difference $=\dfrac{\lambda}{2}$, $\lambda=%s$ m, $f=\dfrac{340}{%s}=%s$ Hz. A: path difference $=\lambda$ used (loud); C: separation of the loudspeakers taken as the path difference; D: S$_1$P taken as the path difference.' % (sf(dS1, 4), sf(dd, 3), sf(2 * dd, 3), sf(2 * dd, 3), sf(fmin, 3)),
    **figs(spk, h=0.75, X=5.5, O=False, pts=[('P', -0.75)], sep='1.50 m', dist='4.00 m')))

# I-MC19 中：哪一個頻率令 P 最大聲（由兩距離）
v = 333
d1, d2 = 4.07, 3.62
dd = d1 - d2
f1 = v / dd
assert near(f1, 740)
opts = {370: 0.5, 740: 1.0, 1110: 1.5, 555: 0.75}
for k, r_ in opts.items():
    assert near(dd / (v / k), r_)
Q.append(mc(2, IN,
    r'兩個同相的揚聲器發出相同頻率的聲音。T 點與兩個揚聲器的距離分別為 4.07 m 和 3.62 m，空氣中的聲速為 %s。揚聲器的頻率是下列哪一個時，T 點的聲音最大？' % ms(333),
    r'Two loudspeakers in phase emit sound of the same frequency. Point T is 4.07 m and 3.62 m from the two loudspeakers. The speed of sound in air is %s. For which of the following frequencies is the sound at T loudest?' % ms(333),
    '740 Hz', ['370 Hz', '555 Hz', '1110 Hz'], 'C',
    r'程差 $=4.07-3.62=0.45$ m。740 Hz：$\lambda=\dfrac{333}{740}=0.45$ m，程差 $=\lambda$，相長干涉。370 Hz：程差 $=0.5\lambda$（最細）；555 Hz：程差 $=0.75\lambda$（介乎大細之間）；1110 Hz：程差 $=1.5\lambda$（最細）。',
    r'Path difference $=4.07-3.62=0.45$ m. 740 Hz: $\lambda=\dfrac{333}{740}=0.45$ m, path difference $=\lambda$: constructive. 370 Hz: $0.5\lambda$ (softest); 555 Hz: $0.75\lambda$ (between loud and soft); 1110 Hz: $1.5\lambda$ (softest).'))

# I-MC20 中：兩個訊號產生器
Q.append(mc(2, IN,
    r'兩個揚聲器分別連接到兩個獨立的訊號產生器，兩者都調校到「500 Hz」。一名學生在揚聲器前方慢慢行走。下列哪些描述正確？\\(1) 他不會在固定位置聽到最細的聲音。\\(2) 即使他站着不動，聲音的響度也可能時大時細地變化。\\(3) 兩個聲波的相位差保持不變。',
    r'Two loudspeakers are connected to two separate signal generators, both set to "500 Hz". A student walks slowly in front of the loudspeakers. Which of the following statements are correct?\\(1) He will not hear the softest sound at fixed positions.\\(2) Even when he stands still, the loudness may rise and fall.\\(3) The phase difference between the two sound waves remains constant.',
    st('12'), [st('1'), st('13'), st('23')], 'D',
    r'兩個獨立的訊號產生器頻率不會完全相同，相位差隨時間改變，兩聲源不相干，所以 (3) 錯，也沒有固定的大細位置 (1)。頻率稍有不同時，站在同一點也會聽到響度時大時細 (2)。',
    r'Two separate generators never have exactly the same frequency, so the phase difference changes with time and the sources are not coherent: (3) is wrong and there are no fixed loud and soft positions (1). With slightly different frequencies, the loudness at a fixed point rises and falls (2).'))

# I-MC21 中：頻率加倍後
Q.append(mc(2, IN,
    r'兩個同相的揚聲器發出相同頻率的聲音。O 點在兩揚聲器連線的中垂線上。一名學生由 O 點沿直線行走，在 P 點第一次聽到最細的聲音。若把頻率加倍，下列哪些描述正確？\\(1) P 點變成大聲。\\(2) O 點仍然大聲。\\(3) O 與 P 之間會有一個細聲位置。',
    r'Two loudspeakers in phase emit sound of the same frequency. Point O is on the perpendicular bisector of the line joining them. A student walks from O along a straight line and first hears the softest sound at P. If the frequency is doubled, which of the following statements are correct?\\(1) P becomes loud.\\(2) O is still loud.\\(3) There is a soft position between O and P.',
    st('123'), [st('12'), st('13'), st('2')], 'A',
    r'原本 P 的程差 $=\dfrac{\lambda}{2}$。頻率加倍，波長變為 $\lambda^{\prime}=\dfrac{\lambda}{2}$，P 的程差 $=\lambda^{\prime}$，所以變成大聲 (1)。O 的程差為零，永遠大聲 (2)。O 與 P 之間程差由 0 增至 $\lambda^{\prime}$，中途有一點程差 $=\dfrac{\lambda^{\prime}}{2}$，是細聲位置 (3)。',
    r'Originally the path difference at P is $\dfrac{\lambda}{2}$. Doubling the frequency gives $\lambda^{\prime}=\dfrac{\lambda}{2}$, so P now has path difference $\lambda^{\prime}$: loud (1). O has zero path difference and is always loud (2). Between O and P the path difference rises from 0 to $\lambda^{\prime}$, passing $\dfrac{\lambda^{\prime}}{2}$: a soft position (3).'))

# I-MC22 難：P 在兩揚聲器的延長線上
v, f, sep = 340, 800, 0.85
lam = v / f
assert near(sep / lam, 2)
Q.append(mc(3, IN,
    r'如下圖所示，兩個同相的揚聲器 S$_1$ 和 S$_2$ 放在同一直線上，面向同一方向，相距 0.85 m，發出頻率為 800 Hz 的聲音。空氣中的聲速為 %s。咪高峰由 P 點沿虛線慢慢移離揚聲器。咪高峰錄得的聲音會怎樣？' % ms(340),
    r'As shown in the figure, two loudspeakers S$_1$ and S$_2$ in phase are placed on the same straight line, facing the same direction, 0.85 m apart. They emit sound of frequency 800 Hz. The speed of sound in air is %s. A microphone is moved slowly away from the loudspeakers from P along the dashed line. What happens to the sound recorded by the microphone?' % ms(340),
    ('一直是相長干涉，只是因距離增加而漸漸變弱', 'It is constructive interference all the way, only becoming gradually weaker with distance'),
    [('大聲、細聲交替出現，相鄰大聲位置相距 0.425 m', 'Loud and soft alternate, with adjacent loud positions 0.425 m apart'),
     ('大聲、細聲交替出現，相鄰大聲位置相距 0.85 m', 'Loud and soft alternate, with adjacent loud positions 0.85 m apart'),
     ('一直是相消干涉', 'It is destructive interference all the way')], 'B',
    r'在虛線上任何一點，兩聲波的路程相差都等於兩揚聲器的間距 0.85 m，不隨位置改變。$\lambda=\dfrac{340}{800}=0.425$ m，程差 $=2\lambda$，所以整條虛線上都是相長干涉，不會出現大細交替；聲音只因離聲源較遠而減弱。A、C：誤以為程差隨位置改變；D：$2\lambda$ 是相長而非相消。',
    r'At any point on the dashed line, the path difference always equals the separation 0.85 m and does not change with position. $\lambda=\dfrac{340}{800}=0.425$ m, so the path difference is $2\lambda$: constructive everywhere on the line, with no alternation; the sound only weakens with distance. A, C: path difference wrongly thought to change with position; D: $2\lambda$ gives constructive, not destructive, interference.',
    **figs(collinear, sep='0.85 m')))

# I-MC23 難：長直線上的細聲位置數目
v, f, sep = 345, 1150, 1.00
lam = v / f
soft = [(n - 0.5) * lam for n in range(1, 20) if (n - 0.5) * lam < sep]
assert near(lam, 0.3) and len(soft) == 3
Q.append(mc(3, IN,
    r'兩個同相的揚聲器相距 1.00 m，發出頻率為 1150 Hz 的聲音，空氣中的聲速為 %s。一條很長的直線與兩揚聲器的連線平行，並位於揚聲器前方很遠處。這條直線上共有多少個細聲位置？（線上任何一點的程差都必定小於兩揚聲器的間距。）' % ms(345),
    r'Two loudspeakers in phase are 1.00 m apart and emit sound of frequency 1150 Hz. The speed of sound in air is %s. A very long straight line is parallel to the line joining the loudspeakers and lies far in front of them. How many soft positions are there on this line? (The path difference at any point on the line must be smaller than the separation of the loudspeakers.)' % ms(345),
    '6', ['3', '4', '7'], 'D',
    r'$\lambda=\dfrac{345}{1150}=0.30$ m。細聲位置程差 $=0.15,\,0.45,\,0.75,\,1.05,\ldots$ m，小於 1.00 m 的有 3 個。中垂線兩旁各有 3 個，共 6 個。A：只計一邊；B：誤計 $\dfrac{1.00}{0.30}\approx3.3$ 再進位；C：$\dfrac{2\times1.00}{0.30}\approx6.7$ 再進位。',
    r'$\lambda=\dfrac{345}{1150}=0.30$ m. Soft positions have path differences $0.15,\,0.45,\,0.75,\,1.05,\ldots$ m; 3 of these are below 1.00 m. There are 3 on each side of the perpendicular bisector: 6 in total. A: one side only; B: $\dfrac{1.00}{0.30}\approx3.3$ rounded up; C: $\dfrac{2\times1.00}{0.30}\approx6.7$ rounded up.'))

# I-MC24 中：細聲位置關掉一個揚聲器
Q.append(mc(2, IN,
    r'兩個同相的揚聲器發出相同頻率的聲音，咪高峰放在一個細聲位置 N。若把其中一個揚聲器關掉，咪高峰在 N 點錄得的聲音會怎樣？',
    r'Two loudspeakers in phase emit sound of the same frequency. A microphone is placed at a soft position N. If one of the loudspeakers is switched off, what happens to the sound recorded at N?',
    ('變得較大聲', 'It becomes louder'),
    [('變得較細聲', 'It becomes softer'), ('完全聽不到', 'It becomes completely silent'),
     ('響度不變', 'The loudness is unchanged')], 'C',
    r'在 N 點兩個聲波反相，互相抵消一大部分。關掉一個揚聲器後不再有相消干涉，N 點只收到一個聲波，振幅反而比兩波合成時大，所以較大聲。',
    r'At N the two waves arrive in antiphase and largely cancel. With one loudspeaker off there is no destructive interference; N receives a single wave whose amplitude is larger than the resultant before, so the sound is louder.'))

# I-MC25 中：能量
Q.append(mc(2, IN,
    r'兩個同相的揚聲器在空曠地方產生干涉圖樣。下列哪些關於細聲位置的描述正確？\\(1) 聲能沒有消失，只是重新分佈，大聲位置得到較多能量。\\(2) 兩個聲波經過細聲位置後繼續向前傳播。\\(3) 細聲位置的空氣粒子必定完全不振動。',
    r'Two loudspeakers in phase produce an interference pattern in an open area. Which of the following statements about the soft positions are correct?\\(1) Sound energy is not lost but redistributed; the loud positions receive more energy.\\(2) The two sound waves continue to travel forward after passing a soft position.\\(3) The air particles at a soft position must be completely at rest.',
    st('12'), [st('1'), st('2'), st('123')], 'B',
    r'(1) 干涉只令能量重新分佈，總能量守恆。(2) 波在相遇後各自繼續傳播，不受影響。(3) 錯：兩波振幅一般不相等，合成振幅 $|A_1-A_2|$ 不為零，粒子仍有微小振動。',
    r'(1) Interference only redistributes energy; total energy is conserved. (2) Waves pass through each other and carry on unaffected. (3) Wrong: the two amplitudes are generally unequal, so the resultant amplitude $|A_1-A_2|$ is not zero and the particles still vibrate slightly.'))

# I-MC26 中：P 為第一個細聲位置，由距離求頻率
v = 345
d1, d2 = 3.05, 2.80
dd = d1 - d2
lam = 2 * dd
f = v / lam
assert near(f, 690)
Q.append(mc(2, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 發出相同頻率的聲音。一名學生由 O 點沿 XY 行走，在 P 點第一次聽到最細的聲音。P 點與兩個揚聲器的距離如下圖所示（不按比例）。空氣中的聲速為 %s。聲音的頻率是多少？' % ms(345),
    r'Two loudspeakers S$_1$ and S$_2$ in phase emit sound of the same frequency. A student walks from O along XY and first hears the softest sound at P. The distances of P from the loudspeakers are shown in the figure (not to scale). The speed of sound in air is %s. What is the frequency of the sound?' % ms(345),
    '690 Hz', ['1380 Hz', '2760 Hz', '2070 Hz'], 'A',
    r'程差 $=3.05-2.80=0.25$ m。第一個細聲位置程差 $=\dfrac{\lambda}{2}$，所以 $\lambda=0.50$ m，$f=\dfrac{345}{0.50}=690$ Hz。B：以程差 $=\lambda$ 計算；C：以程差 $=2\lambda$ 計算；D：以程差 $=1.5\lambda$ 計算（第二個細聲位置）。',
    r'Path difference $=3.05-2.80=0.25$ m. At the first soft position it equals $\dfrac{\lambda}{2}$, so $\lambda=0.50$ m and $f=\dfrac{345}{0.50}=690$ Hz. B: path difference taken as $\lambda$; C: taken as $2\lambda$; D: taken as $1.5\lambda$ (the second soft position).',
    **figs(spk, pts=[('P', 1.3)], paths=(1.3, '2.80 m', '3.05 m'))))

# I-MC27 中：第 2 個細聲位置求波長
dd = 0.405
lam = dd / 1.5
assert near(lam, 0.27)
Q.append(mc(2, IN,
    r'兩個同相的揚聲器發出相同頻率的聲音。O 點在兩揚聲器連線的中垂線上。一個咪高峰由 O 點沿直線移動，在第 2 個細聲位置量得程差為 0.405 m。聲波的波長是多少？',
    r'Two loudspeakers in phase emit sound of the same frequency. Point O is on the perpendicular bisector of the line joining them. A microphone is moved from O along a straight line, and at the 2nd soft position the path difference is measured to be 0.405 m. What is the wavelength of the sound?',
    '0.270 m', ['0.203 m', '0.810 m', '0.162 m'], 'D',
    r'第 2 個細聲位置程差 $=1.5\lambda$：$\lambda=\dfrac{0.405}{1.5}=0.270$ m。A：當作 $2\lambda$；B：當作 $0.5\lambda$；C：當作 $2.5\lambda$。',
    r'The 2nd soft position has path difference $1.5\lambda$: $\lambda=\dfrac{0.405}{1.5}=0.270$ m. A: taken as $2\lambda$; B: taken as $0.5\lambda$; C: taken as $2.5\lambda$.'))

# I-MC28 難：把 S2 向後移
v, f = 330, 1100
lam = v / f
assert near(lam, 0.3)
Q.append(mc(3, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 發出 1100 Hz 的聲音，空氣中的聲速為 %s。咪高峰放在中垂線上的 M 點，錄得大聲。現把 S$_2$ 沿 S$_2$M 的方向慢慢向後移離 M（S$_1$ 不動）。S$_2$ 最少要向後移動多遠，M 點的聲音才會變成最細？' % ms(330),
    r'Two loudspeakers S$_1$ and S$_2$ in phase emit sound of 1100 Hz. The speed of sound in air is %s. A microphone at M on the perpendicular bisector records a loud sound. S$_2$ is now moved slowly backwards, directly away from M along the line S$_2$M (S$_1$ is not moved). What is the minimum distance S$_2$ must be moved for the sound at M to become softest?' % ms(330),
    '0.15 m', ['0.30 m', '0.075 m', '0.60 m'], 'C',
    r'$\lambda=\dfrac{330}{1100}=0.30$ m。S$_2$ 向後移 $x$，S$_2$M 增加 $x$，程差由 0 變成 $x$。程差 $=\dfrac{\lambda}{2}$ 時最細：$x=0.15$ m。A：以為要移動一個波長；B：$\dfrac{\lambda}{4}$（誤以為程差改變 $2x$，這只在咪高峰沿兩揚聲器連線移動時才成立）；D：$2\lambda$。',
    r'$\lambda=\dfrac{330}{1100}=0.30$ m. Moving S$_2$ back by $x$ increases S$_2$M by $x$, so the path difference changes from 0 to $x$. Softest when it equals $\dfrac{\lambda}{2}$: $x=0.15$ m. A: one wavelength assumed; B: $\dfrac{\lambda}{4}$ (path difference wrongly taken to change by $2x$, which applies only when the microphone moves along the line joining the loudspeakers); D: $2\lambda$.'))

# I-MC29 難：反相揚聲器，第一個大聲位置
v, f = 350, 875
lam = v / f
assert near(lam, 0.4)
Q.append(mc(3, IN,
    r'兩個揚聲器反相地發出 875 Hz 的聲音，空氣中的聲速為 %s。O 點在兩揚聲器連線的中垂線上。一名學生由 O 點沿一條與兩揚聲器連線平行的直線行走。下列哪一項正確？' % ms(350),
    r'Two loudspeakers emit sound of 875 Hz in antiphase. The speed of sound in air is %s. Point O is on the perpendicular bisector of the line joining the loudspeakers. A student walks from O along a straight line parallel to the line joining the loudspeakers. Which of the following is correct?' % ms(350),
    ('O 點細聲；他遇到的第一個大聲位置程差為 0.20 m', 'O is soft; the first loud position he reaches has a path difference of 0.20 m'),
    [('O 點大聲；他遇到的第一個細聲位置程差為 0.20 m', 'O is loud; the first soft position he reaches has a path difference of 0.20 m'),
     ('O 點細聲；他遇到的第一個大聲位置程差為 0.40 m', 'O is soft; the first loud position he reaches has a path difference of 0.40 m'),
     ('O 點大聲；他遇到的第一個細聲位置程差為 0.40 m', 'O is loud; the first soft position he reaches has a path difference of 0.40 m')], 'A',
    r'$\lambda=\dfrac{350}{875}=0.40$ m。聲源反相，O 點程差為零，兩波反相到達，所以 O 細聲。程差 $=\dfrac{\lambda}{2}=0.20$ m 時，再加上聲源本身相差半個周期，兩波同相到達，是第一個大聲位置。B、D 把聲源當作同相；C：程差 $=\lambda$ 的位置對反相聲源是細聲。',
    r'$\lambda=\dfrac{350}{875}=0.40$ m. The sources are in antiphase, so at O (zero path difference) the waves arrive in antiphase: soft. When the path difference is $\dfrac{\lambda}{2}=0.20$ m, together with the half-cycle between the sources, the waves arrive in phase: the first loud position. B, D treat the sources as in phase; C: a path difference of $\lambda$ gives a soft sound for sources in antiphase.'))

# I-MC30 中：遠處相鄰大聲位置距離 ∝ λ
s0, f0, f1 = 0.60, 1000, 1500
s1 = s0 * f0 / f1
Q.append(mc(2, IN,
    r'兩個同相的揚聲器發出 1000 Hz 的聲音。在遠離揚聲器的一條直線上（與兩揚聲器的連線平行），相鄰兩個大聲位置相距 0.60 m。若把頻率改為 1500 Hz，其他安排不變，相鄰大聲位置的距離約為多少？（可假設相鄰大聲位置的距離 $\approx\dfrac{\lambda D}{a}$，$D$ 為揚聲器至直線的距離，$a$ 為兩揚聲器的間距。）',
    r'Two loudspeakers in phase emit sound of 1000 Hz. On a straight line far from the loudspeakers (parallel to the line joining them), adjacent loud positions are 0.60 m apart. If the frequency is changed to 1500 Hz with everything else unchanged, what is the approximate distance between adjacent loud positions? (Assume the distance between adjacent loud positions $\approx\dfrac{\lambda D}{a}$, where $D$ is the distance from the loudspeakers to the line and $a$ is the separation of the loudspeakers.)',
    sf(s1, 2) + ' m', [sf(s0 * f1 / f0, 2) + ' m', sf(s0, 2) + ' m', sf(s0 * (f0 / f1) ** 2, 2) + ' m'], 'A',
    r'聲速不變，$\lambda\propto\dfrac{1}{f}$，所以距離 $\propto\dfrac{1}{f}$：$0.60\times\dfrac{1000}{1500}=%s$ m。B：比例倒轉；C：以為與頻率無關；D：誤用平方。' % sf(s1, 2),
    r'The speed is unchanged, so $\lambda\propto\dfrac{1}{f}$ and the spacing $\propto\dfrac{1}{f}$: $0.60\times\dfrac{1000}{1500}=%s$ m. B: ratio inverted; C: assumed independent of frequency; D: squared ratio used.' % sf(s1, 2)))

# I-MC31 中：相鄰兩個大聲位置的程差 → 聲速
f = 1500
p1, p2 = 1.38, 1.61
lam = p2 - p1
v = f * lam
assert near(v, 345)
Q.append(mc(2, IN,
    r'兩個同相的揚聲器發出 1500 Hz 的聲音。一名學生沿一條直線移動咪高峰，在兩個相鄰的大聲位置量得的程差分別為 1.38 m 和 1.61 m。由此求得的聲速是多少？',
    r'Two loudspeakers in phase emit sound of 1500 Hz. A student moves a microphone along a straight line and measures the path differences at two adjacent loud positions to be 1.38 m and 1.61 m. What value of the speed of sound is obtained?',
    sf(v, 3) + ' m s$^{-1}$', [sf(2 * v, 3) + ' m s$^{-1}$', sf(v / 2, 3) + ' m s$^{-1}$', sf(f * p2, 3) + ' m s$^{-1}$'], 'C',
    r'相鄰大聲位置的程差相差一個波長：$\lambda=1.61-1.38=0.23$ m，$v=f\lambda=1500\times0.23=%s$ m s$^{-1}$。A：當作相差半個波長；B：當作相差兩個波長；D：把 1.61 m 當作波長。' % sf(v, 3),
    r'Adjacent loud positions differ in path difference by one wavelength: $\lambda=1.61-1.38=0.23$ m, $v=f\lambda=1500\times0.23=%s$ m s$^{-1}$. A: taken as half a wavelength; B: taken as two wavelengths; D: 1.61 m taken as the wavelength.' % sf(v, 3)))

# I-MC32 易：O 點大聲的原因
Q.append(mc(1, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 發出相同頻率的聲音，O 點位於 S$_1$S$_2$ 的中垂線上。為甚麼 O 點的聲音大聲？',
    r'Two loudspeakers S$_1$ and S$_2$ in phase emit sound of the same frequency. Point O is on the perpendicular bisector of S$_1$S$_2$. Why is the sound at O loud?',
    ('兩個聲波走過相同的距離，同相到達 O 點', 'The two waves travel equal distances and arrive at O in phase'),
    [('O 點離兩個揚聲器最近', 'O is nearest to the two loudspeakers'),
     ('兩個聲波在 O 點反相相遇', 'The two waves meet at O in antiphase'),
     ('聲波在 O 點的頻率加倍', 'The frequency of the sound doubles at O')], 'B',
    r'O 與兩個揚聲器等距，程差為零，兩波同相到達，發生相長干涉。A：中垂線上任何一點都大聲，與遠近無關；C：反相會令聲音變細；D：干涉不改變頻率。',
    r'O is equidistant from the two loudspeakers, so the path difference is zero and the waves arrive in phase: constructive interference. A: every point on the bisector is loud, regardless of distance; C: antiphase would give a soft sound; D: interference does not change the frequency.'))

# I-MC33 易：為何在空曠地方做實驗
Q.append(mc(1, IN,
    r'做兩個揚聲器的聲波干涉實驗時，最好在空曠的操場而不是在細小的課室內進行。主要原因是甚麼？',
    r'An interference experiment using two loudspeakers is best done on an open playground rather than in a small classroom. What is the main reason?',
    ('減少牆壁反射的聲音，令大聲和細聲位置更清楚', 'To reduce sound reflected from walls so that the loud and soft positions are clearer'),
    [('令聲音在空氣中傳播得較快', 'To make sound travel faster in air'),
     ('令兩個揚聲器保持同相', 'To keep the two loudspeakers in phase'),
     ('令聲波的波長變長', 'To make the wavelength of the sound longer')], 'D',
    r'在室內，牆壁反射的聲音會與直接傳來的聲音疊加，令細聲位置不夠靜，干涉圖樣變得模糊。聲速、波長由空氣及頻率決定，揚聲器是否同相由訊號產生器決定，與地點無關。',
    r'Indoors, sound reflected from the walls superposes with the direct sound, so the soft positions are not quiet and the pattern is blurred. The speed and wavelength depend on the air and the frequency, and whether the loudspeakers are in phase depends on the signal generator, not on the location.'))

# =====================================================================
# 可聽範圍與超聲波 MC（17 題）
# =====================================================================
# R-MC1 易：可聽頻率
Q.append(mc(1, RG,
    r'下列哪一個頻率的聲音，一名聽覺正常的年輕人能夠聽到？',
    r'A young person with normal hearing can hear a sound of which of the following frequencies?',
    '8 kHz', ['12 Hz', '35 kHz', '2 MHz'], 'B',
    r'人耳可聽範圍約為 20 Hz 至 20 kHz。8 kHz 在範圍內。12 Hz 是次聲波；35 kHz 和 2 MHz 是超聲波。',
    r'The audible range is about 20 Hz to 20 kHz. 8 kHz lies within it. 12 Hz is infrasound; 35 kHz and 2 MHz are ultrasound.'))

# R-MC2 易：超聲波的定義
Q.append(mc(1, RG,
    r'「超聲波」是指',
    r'"Ultrasound" refers to',
    ('頻率高於人耳可聽上限（約 20 kHz）的聲波', 'sound waves with frequencies above the upper limit of human hearing (about 20 kHz)'),
    [('傳播速率比一般聲音快的聲波', 'sound waves that travel faster than ordinary sound'),
     ('振幅非常大的聲波', 'sound waves of very large amplitude'),
     ('頻率很高的電磁波', 'electromagnetic waves of very high frequency')], 'D',
    r'超聲波是頻率高於 20 kHz 的聲波（縱波）。在同一介質中它與一般聲音的速率相同；它與振幅無關；它不是電磁波。',
    r'Ultrasound is sound (a longitudinal wave) with frequency above 20 kHz. In the same medium it travels at the same speed as ordinary sound; it is not defined by amplitude; it is not an electromagnetic wave.'))

# R-MC3 易：50 kHz 在空氣中的波長
v, f = 344, 50e3
lam = v / f
Q.append(mc(1, RG,
    r'一個超聲波發射器在空氣中發出頻率為 50 kHz 的超聲波。空氣中的聲速為 %s。超聲波的波長是多少？' % ms(344),
    r'An ultrasonic transmitter emits ultrasound of frequency 50 kHz in air. The speed of sound in air is %s. What is the wavelength of the ultrasound?' % ms(344),
    sf(lam * 1e3, 3) + ' mm', [sf(lam * 1e2, 3) + ' mm', sf(lam * 1e4, 3) + ' mm', sf(f / v, 3) + ' mm'], 'C',
    r'$\lambda=\dfrac{v}{f}=\dfrac{344}{50\times10^{3}}=%s$ m $=%s$ mm。A、B：kHz 或 m 與 mm 的換算錯誤；D：把公式倒轉計算 $\dfrac{f}{v}$。' % (sci(lam, 3), sf(lam * 1e3, 3)),
    r'$\lambda=\dfrac{v}{f}=\dfrac{344}{50\times10^{3}}=%s$ m $=%s$ mm. A, B: errors converting kHz or m to mm; D: formula inverted ($\dfrac{f}{v}$).' % (sci(lam, 3), sf(lam * 1e3, 3))))

# R-MC4 易：不是超聲波的應用
Q.append(mc(1, RG,
    r'下列哪一項並非超聲波的應用？',
    r'Which of the following is NOT an application of ultrasound?',
    ('在機場檢查行李內的物件', 'checking the contents of luggage at an airport'),
    [('檢查孕婦腹中胎兒的情況', 'checking a fetus in the womb'),
     ('清洗眼鏡及首飾', 'cleaning spectacles and jewellery'),
     ('量度海水的深度', 'measuring the depth of the sea')], 'D',
    r'機場用 X 射線檢查行李（X 射線能穿過行李並形成影像）。胎兒檢查（超聲波掃描）、清洗眼鏡（超聲波清洗器）和量度海深（聲納）都是超聲波的應用。',
    r'Airports use X-rays to check luggage (X-rays pass through the bags and form an image). Checking a fetus (ultrasound scan), cleaning spectacles (ultrasonic cleaner) and measuring sea depth (sonar) are applications of ultrasound.'))

# R-MC5 易：頻率數線
Q.append(mc(1, RG,
    r'下圖的頻率數線上標示了三個聲音 P、Q、R 的頻率（對數刻度）。一名聽覺正常的年輕人能聽到哪一個／哪些聲音？',
    r'The frequency scale below (logarithmic) marks the frequencies of three sounds P, Q and R. Which of them can a young person with normal hearing hear?',
    st('2'), [st('1'), st('12'), st('23')], 'B',
    r'P（約 12 Hz）低於 20 Hz，是次聲波；Q（約 3 kHz）在 20 Hz 至 20 kHz 之間，能聽到；R（約 60 kHz）高於 20 kHz，是超聲波。',
    r'P (about 12 Hz) is below 20 Hz: infrasound. Q (about 3 kHz) lies between 20 Hz and 20 kHz: audible. R (about 60 kHz) is above 20 kHz: ultrasound.',
    **figs(fline, [(12, 'P'), (3e3, 'Q'), (6e4, 'R')])))

# R-MC6 中：超聲波的性質
Q.append(mc(2, RG,
    r'下列哪些關於超聲波的描述正確？\\(1) 它能在真空中傳播。\\(2) 它是縱波。\\(3) 它的頻率高於 20 kHz。',
    r'Which of the following statements about ultrasound are correct?\\(1) It can travel in a vacuum.\\(2) It is a longitudinal wave.\\(3) Its frequency is higher than 20 kHz.',
    st('23'), [st('2'), st('12'), st('123')], 'C',
    r'超聲波是聲波，是縱波 (2)，頻率高於 20 kHz (3)；聲波需要介質傳播，不能在真空中傳播，所以 (1) 錯。',
    r'Ultrasound is sound, a longitudinal wave (2), with frequency above 20 kHz (3). Sound needs a medium, so it cannot travel in a vacuum: (1) is wrong.'))

# R-MC7 中：醫學超聲波在軟組織中的波長
v, f = 1540, 3.5e6
lam = v / f
Q.append(mc(2, RG,
    r'一部醫學超聲波掃描器發出頻率為 3.5 MHz 的超聲波。超聲波在軟組織中的速率為 %s。超聲波在軟組織中的波長是多少？' % ms(1540),
    r'A medical ultrasound scanner emits ultrasound of frequency 3.5 MHz. The speed of ultrasound in soft tissue is %s. What is the wavelength of the ultrasound in soft tissue?' % ms(1540),
    sf(lam * 1e3, 3) + ' mm', [sf(lam * 1e4, 3) + ' mm', sf(340 / f * 1e3, 3) + ' mm', sf(lam * 1e2, 3) + ' mm'], 'A',
    r'$\lambda=\dfrac{1540}{3.5\times10^{6}}=%s$ m $=%s$ mm。B、D：MHz 或 mm 換算錯誤（差 10 倍）；C：誤用空氣中的聲速 340 m s$^{-1}$。' % (sci(lam, 3), sf(lam * 1e3, 3)),
    r'$\lambda=\dfrac{1540}{3.5\times10^{6}}=%s$ m $=%s$ mm. B, D: MHz or mm conversion error (a factor of 10); C: speed of sound in air 340 m s$^{-1}$ wrongly used.' % (sci(lam, 3), sf(lam * 1e3, 3))))

# R-MC8 中：頻率較高可顯示較細微結構
Q.append(mc(2, RG,
    r'醫學超聲波掃描中，使用頻率較高的超聲波可以顯示體內較細微的結構。主要原因是頻率較高的超聲波',
    r'In medical ultrasound scanning, ultrasound of a higher frequency can show finer structures in the body. The main reason is that higher-frequency ultrasound has',
    ('波長較短', 'a shorter wavelength'),
    [('在組織中的速率較高', 'a higher speed in tissue'), ('振幅較大', 'a larger amplitude'),
     ('較不容易被組織吸收', 'less absorption by tissue')], 'B',
    r'在同一組織中速率不變，$\lambda=\dfrac{v}{f}$，頻率較高則波長較短，能被較細小的結構反射，影像較清晰。A：速率由介質決定；C：振幅與頻率無關；D：事實上頻率較高的超聲波被吸收得較多。',
    r'In the same tissue the speed is fixed and $\lambda=\dfrac{v}{f}$, so a higher frequency means a shorter wavelength, which can be reflected by smaller structures, giving a sharper image. A: speed depends on the medium; C: amplitude is unrelated to frequency; D: in fact higher-frequency ultrasound is absorbed more.'))

# R-MC9 中：示波器讀超聲波頻率
cyc, tb = 2.5, 10e-6
T = 10 / cyc * tb
f = 1 / T
assert near(f, 25e3)
Q.append(mc(2, RG,
    r'一個超聲波接收器連接到示波器，屏幕上的波形如下圖所示。示波器的時基為 10 $\mu$s/div。所接收的超聲波的頻率是多少？',
    r'An ultrasonic receiver is connected to a CRO and the trace is shown below. The time base of the CRO is 10 $\mu$s/div. What is the frequency of the ultrasound received?',
    '25 kHz', ['2.5 kHz', '12.5 kHz', '250 kHz'], 'D',
    r'一個周期佔 $\dfrac{10}{2.5}=4$ 格，$T=4\times10\ \mu\text{s}=40\ \mu\text{s}$，$f=\dfrac{1}{40\times10^{-6}}=25$ kHz（高於 20 kHz，是超聲波）。A、C：把 $\mu$s 換算錯誤；B：把兩個周期（8 格）當作一個周期（$T=80\ \mu$s）。',
    r'One period covers $\dfrac{10}{2.5}=4$ divisions: $T=4\times10\ \mu\text{s}=40\ \mu\text{s}$, $f=\dfrac{1}{40\times10^{-6}}=25$ kHz (above 20 kHz: ultrasound). A, C: $\mu$s conversion errors; B: two periods (8 divisions) taken as one period ($T=80\ \mu$s).',
    **figs(cro, 2.5, tb=r'10 $\mu$s/div')))

# R-MC10 中：長者聽得到哪些波長
v, fup = 340, 10e3
ls = [0.020, 0.050, 2.0]
fsr = [v / x for x in ls]
ok = [20 <= x <= fup for x in fsr]
assert ok == [False, True, True]
Q.append(mc(2, RG,
    r'一名長者能聽到的最高頻率為 10 kHz（最低頻率仍為 20 Hz）。空氣中的聲速為 %s。他能聽到下列哪些在空氣中的波長的聲音？\\(1) 0.020 m\\(2) 0.050 m\\(3) 2.0 m' % ms(340),
    r'An elderly man can hear frequencies up to 10 kHz (the lowest audible frequency is still 20 Hz). The speed of sound in air is %s. He can hear sounds of which of the following wavelengths in air?\\(1) 0.020 m\\(2) 0.050 m\\(3) 2.0 m' % ms(340),
    st('23'), [st('1'), st('12'), st('3')], 'C',
    r'$f=\dfrac{v}{\lambda}$：(1) $\dfrac{340}{0.020}=17\,000$ Hz，高於 10 kHz，聽不到；(2) $\dfrac{340}{0.050}=6800$ Hz，聽到；(3) $\dfrac{340}{2.0}=170$ Hz，聽到。注意波長愈短，頻率愈高。',
    r'$f=\dfrac{v}{\lambda}$: (1) $\dfrac{340}{0.020}=17\,000$ Hz, above 10 kHz: not heard; (2) $\dfrac{340}{0.050}=6800$ Hz: heard; (3) $\dfrac{340}{2.0}=170$ Hz: heard. Note that a shorter wavelength means a higher frequency.'))

# R-MC11 中：蝙蝠超聲波波長
v, f = 343, 80e3
lam = v / f
Q.append(mc(2, RG,
    r'一隻蝙蝠發出頻率為 80 kHz 的超聲波來尋找昆蟲。空氣中的聲速為 %s。超聲波在空氣中的波長最接近多少？' % ms(343),
    r'A bat emits ultrasound of frequency 80 kHz to locate insects. The speed of sound in air is %s. What is the wavelength of the ultrasound in air, approximately?' % ms(343),
    sf(lam * 1e3, 3) + ' mm', [sf(lam * 1e4, 3) + ' mm', sf(lam * 1e2, 3) + ' mm', sf(v / 80, 3) + ' m'], 'B',
    r'$\lambda=\dfrac{343}{80\times10^{3}}=%s$ m $=%s$ mm。A、C：單位換算錯誤；D：漏了 kHz 的 $10^{3}$。' % (sci(lam, 3), sf(lam * 1e3, 3)),
    r'$\lambda=\dfrac{343}{80\times10^{3}}=%s$ m $=%s$ mm. A, C: unit conversion errors; D: the $10^{3}$ of kHz omitted.' % (sci(lam, 3), sf(lam * 1e3, 3))))

# R-MC12 中：大象的次聲波
v, f = 343, 14
lam = v / f
Q.append(mc(2, RG,
    r'大象可以用頻率約 14 Hz 的聲音互相溝通。空氣中的聲速為 %s。下列哪一項正確描述這聲音？' % ms(343),
    r'Elephants can communicate using sound of frequency about 14 Hz. The speed of sound in air is %s. Which of the following correctly describes this sound?' % ms(343),
    ('次聲波，在空氣中的波長約為 %s m' % sf(lam, 3), 'infrasound, with a wavelength of about %s m in air' % sf(lam, 3)),
    [('超聲波，在空氣中的波長約為 %s m' % sf(lam, 3), 'ultrasound, with a wavelength of about %s m in air' % sf(lam, 3)),
     ('次聲波，在空氣中的波長約為 %s m' % sf(f / v, 3), 'infrasound, with a wavelength of about %s m in air' % sf(f / v, 3)),
     ('可聽聲，在空氣中的波長約為 %s m' % sf(lam, 3), 'audible sound, with a wavelength of about %s m in air' % sf(lam, 3))], 'D',
    r'14 Hz 低於 20 Hz，是次聲波（人耳聽不到）。$\lambda=\dfrac{343}{14}=%s$ m。A：超聲波是高於 20 kHz；B：把公式倒轉；C：低於 20 Hz 不在可聽範圍內。' % sf(lam, 3),
    r'14 Hz is below 20 Hz: infrasound (inaudible to humans). $\lambda=\dfrac{343}{14}=%s$ m. A: ultrasound is above 20 kHz; B: formula inverted; C: below 20 Hz is outside the audible range.' % sf(lam, 3)))

# R-MC13 中：聲納用超聲波的原因
Q.append(mc(2, RG,
    r'漁船上的探魚器用超聲波而不用可聽聲來探測魚群。下列哪些是用超聲波的好處？\\(1) 超聲波的波長較短，發出時衍射較少，可集中成一窄束。\\(2) 超聲波的波長較短，較細小的物體（例如魚）也能把它有效地反射。\\(3) 超聲波在水中的速率比可聽聲快，回聲較快返回。',
    r'A fish finder on a fishing boat uses ultrasound rather than audible sound to detect fish. Which of the following are advantages of using ultrasound?\\(1) Ultrasound has a shorter wavelength, so it diffracts less when emitted and can be concentrated into a narrow beam.\\(2) Ultrasound has a shorter wavelength, so smaller objects (such as fish) can reflect it effectively.\\(3) Ultrasound travels faster than audible sound in water, so the echo returns sooner.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 波長遠小於發射器的大小，衍射少，聲束不擴散。(2) 物體要比波長大才能有效反射，波長短便能探測細小物體。(3) 錯：同一介質中不同頻率的聲波速率相同。',
    r'(1) With a wavelength much smaller than the transmitter, diffraction is small and the beam does not spread. (2) An object must be larger than the wavelength to reflect effectively, so a short wavelength detects small objects. (3) Wrong: sound of any frequency travels at the same speed in the same medium.'))

# R-MC14 易：超聲波清洗
Q.append(mc(1, RG,
    r'超聲波清洗器把眼鏡放在水中，然後向水發出超聲波。超聲波怎樣把眼鏡上的污垢清除？',
    r'In an ultrasonic cleaner, spectacles are placed in water and ultrasound is sent into the water. How does the ultrasound remove the dirt on the spectacles?',
    ('超聲波令水急速振動，把污垢震脫', 'The ultrasound makes the water vibrate rapidly and shakes the dirt off'),
    [('超聲波把水加熱至沸騰，把污垢煮掉', 'The ultrasound heats the water to boiling and boils the dirt off'),
     ('超聲波產生電磁輻射，把污垢分解', 'The ultrasound produces electromagnetic radiation that breaks down the dirt'),
     ('超聲波令眼鏡帶電，把污垢推開', 'The ultrasound charges the spectacles and repels the dirt')], 'A',
    r'超聲波是頻率很高的機械波，令水及眼鏡表面急速振動，把附在表面的污垢震脫。它不會把水煮沸，也不是電磁輻射，與電荷無關。',
    r'Ultrasound is a mechanical wave of very high frequency. It makes the water and the surface vibrate rapidly, shaking the dirt off. It does not boil the water, is not electromagnetic radiation and has nothing to do with charge.'))

# R-MC15 難：超聲波在空氣中的波長範圍
v = 340
lmax = v / 20e3
assert near(lmax, 0.017)
Q.append(mc(3, RG,
    r'空氣中的聲速為 %s。在空氣中傳播的超聲波，其波長必定' % ms(340),
    r'The speed of sound in air is %s. The wavelength of any ultrasound travelling in air must be' % ms(340),
    ('小於 17 mm', 'less than 17 mm'),
    [('大於 17 mm', 'greater than 17 mm'), ('小於 17 m', 'less than 17 m'), ('大於 17 m', 'greater than 17 m')], 'B',
    r'超聲波頻率 $f>20$ kHz。$\lambda=\dfrac{v}{f}$，$f$ 愈大 $\lambda$ 愈小，所以 $\lambda<\dfrac{340}{20\times10^{3}}=0.017$ m $=17$ mm。A：把 $\lambda$ 與 $f$ 的關係弄反；C、D：17 m 是 20 Hz 的波長，即次聲波的界線。',
    r'Ultrasound has $f>20$ kHz. Since $\lambda=\dfrac{v}{f}$, a larger $f$ gives a smaller $\lambda$, so $\lambda<\dfrac{340}{20\times10^{3}}=0.017$ m $=17$ mm. A: the relation between $\lambda$ and $f$ reversed; C, D: 17 m is the wavelength at 20 Hz, the boundary of infrasound.'))

# R-MC16 難：要分辨 0.50 mm 結構所需的最低頻率
v, dmin = 1540, 0.50e-3
fmin = v / dmin
Q.append(mc(3, RG,
    r'醫生想用超聲波掃描分辨大小約為 0.50 mm 的結構。假設超聲波在組織中的波長必須不大於結構的大小，而超聲波在組織中的速率為 %s。所用超聲波的頻率最少要多大？' % ms(1540),
    r'A doctor wants to resolve structures about 0.50 mm in size using an ultrasound scan. Assume that the wavelength in tissue must not be larger than the size of the structure, and the speed of ultrasound in tissue is %s. What is the minimum frequency of the ultrasound?' % ms(1540),
    sf(fmin / 1e6, 3) + ' MHz', [sf(340 / dmin / 1e6, 3) + ' MHz', sf(v / (2 * dmin) / 1e6, 3) + ' MHz', sf(2 * v / dmin / 1e6, 3) + ' MHz'], 'D',
    r'$\lambda\le0.50$ mm，$f=\dfrac{v}{\lambda}\ge\dfrac{1540}{0.50\times10^{-3}}=%s$ Hz $=%s$ MHz。A：誤用空氣中的聲速；B：以 $\lambda=1.0$ mm 計算；C：以 $\lambda=0.25$ mm 計算。' % (sci(fmin, 3), sf(fmin / 1e6, 3)),
    r'$\lambda\le0.50$ mm, so $f=\dfrac{v}{\lambda}\ge\dfrac{1540}{0.50\times10^{-3}}=%s$ Hz $=%s$ MHz. A: speed in air wrongly used; B: $\lambda=1.0$ mm used; C: $\lambda=0.25$ mm used.' % (sci(fmin, 3), sf(fmin / 1e6, 3))))

# R-MC17 難：脈衝長度
v, f, n = 1540, 5.0e6, 4
lam = v / f
Lp = n * lam
Q.append(mc(3, RG,
    r'一部超聲波掃描器發出頻率為 5.0 MHz 的短脈衝，每個脈衝包含 4 個完整的波。超聲波在軟組織中的速率為 %s。一個脈衝在軟組織中的長度是多少？' % ms(1540),
    r'An ultrasound scanner emits short pulses of frequency 5.0 MHz. Each pulse contains 4 complete waves. The speed of ultrasound in soft tissue is %s. What is the length of one pulse in soft tissue?' % ms(1540),
    sf(Lp * 1e3, 3) + ' mm', [sf(lam * 1e3, 3) + ' mm', sf(2 * lam * 1e3, 3) + ' mm', sf(8 * lam * 1e3, 3) + ' mm'], 'C',
    r'$\lambda=\dfrac{1540}{5.0\times10^{6}}=%s$ m $=%s$ mm；4 個波的長度 $=4\lambda=%s$ mm。A：只計一個波長；B：以 2 個波長計算；D：以 8 個波長計算（誤把來回距離計算在內）。' % (sci(lam, 3), sf(lam * 1e3, 3), sf(Lp * 1e3, 3)),
    r'$\lambda=\dfrac{1540}{5.0\times10^{6}}=%s$ m $=%s$ mm; the length of 4 waves $=4\lambda=%s$ mm. A: only one wavelength; B: 2 wavelengths; D: 8 wavelengths (a round trip wrongly included).' % (sci(lam, 3), sf(lam * 1e3, 3), sf(Lp * 1e3, 3))))

# =====================================================================
# 干涉 SQ（20 題）
# =====================================================================
# I-SQ1 易：O 大聲、P 第一個細聲
v = 335
d1, d2 = 3.40, 3.65
dd = d2 - d1
lam = 2 * dd
f = v / lam
assert near(f, 670)
Q.append(sq(1, IN,
    r'兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個訊號產生器，同相地發出單一頻率的聲音。O 點位於 S$_1$S$_2$ 的中垂線上。一名學生由 O 點沿直線 XY 行走，在 P 點第一次聽到最細的聲音。P 點與 S$_1$、S$_2$ 的距離如下圖所示（不按比例）。空氣中的聲速為 %s。' % ms(335),
    r'Two loudspeakers S$_1$ and S$_2$ are connected to the same signal generator and emit sound of a single frequency in phase. Point O is on the perpendicular bisector of S$_1$S$_2$. A student walks from O along the straight line XY and first hears the softest sound at P. The distances of P from S$_1$ and S$_2$ are shown in the figure (not to scale). The speed of sound in air is %s.' % ms(335),
    [P(2, 3, r'解釋為甚麼學生在 O 點聽到大聲。', r'Explain why the student hears a loud sound at O.',
       r'O 與 S$_1$、S$_2$ 等距，程差為零 (1)；兩個聲波同相到達，發生相長干涉 (1)。',
       r'O is equidistant from S$_1$ and S$_2$, so the path difference is zero (1); the two waves arrive in phase and interfere constructively (1).', '1+1'),
     P(2, 3, r'求聲波的波長。', r'Find the wavelength of the sound.',
       r'程差 $=3.65-3.40=0.25$ m $=\dfrac{\lambda}{2}$ (1M)；$\lambda=0.50$ m (1A)',
       r'Path difference $=3.65-3.40=0.25$ m $=\dfrac{\lambda}{2}$ (1M); $\lambda=0.50$ m (1A)', '1M+1A'),
     P(2, 3, r'求聲音的頻率。', r'Find the frequency of the sound.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{335}{0.50}$ (1M) $=670$ Hz (1A)',
       r'$f=\dfrac{v}{\lambda}=\dfrac{335}{0.50}$ (1M) $=670$ Hz (1A)', '1M+1A')],
    **figs(spk, pts=[('P', 1.2)], paths=(1.2, '3.40 m', '3.65 m'))))

# I-SQ2 中：咪高峰讀數線圖
h, D, v = 0.60, 5.0, 343
dA1, dA2 = 5.009, 5.220
ddA = dA2 - dA1
lam = 2 * ddA
f = v / lam
xs = [i * 0.02 for i in range(201)]


def _amp(x, lam_=lam):
    a1 = 1 / math.hypot(D, x - h)
    a2 = 0.8 / math.hypot(D, x + h)
    ph = 2 * math.pi * (math.hypot(D, x + h) - math.hypot(D, x - h)) / lam_
    return math.sqrt(a1 * a1 + a2 * a2 + 2 * a1 * a2 * math.cos(ph))


A0 = _amp(0)
ys = [_amp(x) / A0 for x in xs]
xA = min((x for x in xs if x < 1.5), key=lambda x: ys[xs.index(x)])
assert abs(xA - 0.9) < 0.05
Q.append(sq(2, IN,
    r'兩個揚聲器 S$_1$ 和 S$_2$ 相距 1.20 m，連接到同一個訊號產生器，同相地發出單一頻率的聲音。直線 XY 與 S$_1$S$_2$ 平行，相距 5.0 m（見下圖，不按比例）。把一個咪高峰由 O 點沿 XY 移動，所得的咪高峰讀數與位置（由 O 點量起）的關係線圖見 (a) 部的圖。A 是讀數第一次最低的位置，A 與 S$_1$、S$_2$ 的距離分別為 5.009 m 和 5.220 m。空氣中的聲速為 %s。' % ms(343),
    r'Two loudspeakers S$_1$ and S$_2$, 1.20 m apart, are connected to the same signal generator and emit sound of a single frequency in phase. The straight line XY is parallel to S$_1$S$_2$ and 5.0 m from it (see the figure, not to scale). A microphone is moved from O along XY. The graph of the microphone reading against position (measured from O) is shown in part (a). A is the first position of minimum reading; A is 5.009 m from S$_1$ and 5.220 m from S$_2$. The speed of sound in air is %s.' % ms(343),
    [P(2, 3, r'在 A 點，咪高峰的讀數不是零。提出兩個可能的原因。', r'The microphone reading at A is not zero. Suggest two possible reasons.',
       r'兩個聲波到達 A 點時振幅不相等（例如 A 與兩個揚聲器的距離不同，或兩個揚聲器不是一樣響），不能完全抵消 (1)；附近物件／地面反射的聲音也到達 A 點 (1)。',
       r'The two waves arrive at A with unequal amplitudes (e.g. A is at different distances from the loudspeakers, or the loudspeakers are not equally loud), so they do not cancel completely (1); sound reflected from nearby objects or the ground also reaches A (1).', '1+1',
       fig_zh=graph('zh', xs, ys, 4.0, 0.5, marks=[(xA, 'A')], ymax=1.1), fig_en=graph('en', xs, ys, 4.0, 0.5, marks=[(xA, 'A')], ymax=1.1)),
     P(3, 4, r'求聲音的波長及頻率。', r'Find the wavelength and the frequency of the sound.',
       r'程差 $=5.220-5.009=0.211$ m $=\dfrac{\lambda}{2}$ (1M)；$\lambda=%s$ m (1A)；$f=\dfrac{343}{%s}=%s$ Hz (1A)' % (sf(lam, 3), sf(lam, 3), sf(f, 3)),
       r'Path difference $=5.220-5.009=0.211$ m $=\dfrac{\lambda}{2}$ (1M); $\lambda=%s$ m (1A); $f=\dfrac{343}{%s}=%s$ Hz (1A)' % (sf(lam, 3), sf(lam, 3), sf(f, 3)), '1M+2A'),
     P(2, 3, r'若把聲音的頻率提高，其他安排不變，線圖中讀數最低的位置會怎樣改變？解釋你的答案。',
       r'If the frequency of the sound is increased with everything else unchanged, how will the positions of minimum reading on the graph change? Explain your answer.',
       r'讀數最低的位置會移近 O 點（相距較近）(1)。頻率提高，波長變短，在較接近 O 點的位置程差已等於 $\dfrac{\lambda}{2}$、$\dfrac{3\lambda}{2}$…… (1)',
       r'The positions of minimum reading move closer to O (closer together) (1). A higher frequency gives a shorter wavelength, so the path difference reaches $\dfrac{\lambda}{2}$, $\dfrac{3\lambda}{2}$, … nearer to O (1).', '1+1')],
    **figs(spk, h=0.75, sep='1.20 m', dist='5.0 m')))
assert sf(lam, 3) == '0.422'

# I-SQ3 中：用兩個揚聲器量度聲速
f, dd = 1200, 0.715
lam = dd / 2.5
v = f * lam
Q.append(sq(2, IN,
    r'一名學生想利用兩個揚聲器的聲波干涉量度空氣中的聲速。她有兩個相同的揚聲器、一個訊號產生器（可讀出頻率）、一個連接到示波器的咪高峰及一把長米尺。下圖顯示部分裝置（不按比例）。',
    r'A student wants to measure the speed of sound in air using the interference of sound from two loudspeakers. She has two identical loudspeakers, a signal generator (with frequency display), a microphone connected to a CRO and a long metre rule. The figure shows part of the set-up (not to scale).',
    [P(4, 6, r'描述她應怎樣進行實驗，以找出聲波的波長。', r'Describe how she should carry out the experiment to find the wavelength of the sound.',
       r'把兩個揚聲器接到同一個訊號產生器，在空曠地方發出已知頻率的聲音 (1)；把咪高峰由中垂線上的 O 點沿 XY 移動，觀察示波器上波形的振幅，找出振幅最小（細聲）的位置 (1)；量度該位置與兩個揚聲器的距離，求出程差 (1)；第 $n$ 個細聲位置的程差 $=(n-\tfrac12)\lambda$，由此求 $\lambda$（可在數個位置重複取平均）(1)。',
       r'Connect both loudspeakers to the same signal generator and emit sound of known frequency in an open area (1); move the microphone from O on the perpendicular bisector along XY, watching the amplitude of the trace on the CRO, and locate positions of minimum amplitude (soft) (1); measure the distances from such a position to the two loudspeakers to get the path difference (1); the $n$th soft position has path difference $(n-\tfrac12)\lambda$, giving $\lambda$ (repeat for several positions and average) (1).', '1+1+1+1'),
     P(2, 3, r'訊號產生器的頻率為 1200 Hz。她在第 3 個細聲位置量得程差為 0.715 m。求空氣中的聲速。',
       r'The frequency of the signal generator is 1200 Hz. At the 3rd soft position she measures a path difference of 0.715 m. Find the speed of sound in air.',
       r'$2.5\lambda=0.715$ m，$\lambda=0.286$ m (1M)；$v=f\lambda=1200\times0.286=%s$ m s$^{-1}$ (1A)' % sf(v, 3),
       r'$2.5\lambda=0.715$ m, $\lambda=0.286$ m (1M); $v=f\lambda=1200\times0.286=%s$ m s$^{-1}$ (1A)' % sf(v, 3), '1M+1A'),
     P(1, 2, r'提出一個可提高實驗準確度的方法。', r'Suggest one way to improve the accuracy of the experiment.',
       r'任何一項 (1)：在空曠地方進行，減少反射；量度較遠（較大 $n$）的細聲位置以減少百分誤差；在多個位置重複量度取平均；用示波器而不用耳朵判斷最細位置。',
       r'Any one (1): work in an open area to reduce reflections; use a soft position farther out (larger $n$) to reduce the percentage error; repeat at several positions and average; judge the minimum with the CRO instead of the ear.', '1')],
    **figs(spk, walk=(0.3, 1.5))))
assert sf(v, 3) == '343'

# I-SQ4 中：表：頻率與第一個細聲位置的程差
v = 344
fl = [500, 625, 800, 1000]
pd = [v / (2 * x) for x in fl]
pds = ['0.342', '0.276', '0.216', '0.171']  # 實驗數據（有少許誤差）
assert all(abs(float(a) - b) < 0.003 for a, b in zip(pds, pd))
vs = [2 * float(p) * x for p, x in zip(pds, fl)]
vav = sum(vs) / 4
f5 = 1250
pd5 = v / (2 * f5)
Q.append(sq(2, IN,
    r'兩個同相的揚聲器發出單一頻率的聲音。一名學生在揚聲器前沿一條直線移動咪高峰，找出 O 點（在中垂線上）以外的第一個細聲位置，並量度該處的程差。她用不同頻率重複實驗，結果如下表。',
    r'Two loudspeakers in phase emit sound of a single frequency. A student moves a microphone along a straight line in front of them, finds the first soft position apart from O (on the perpendicular bisector) and measures the path difference there. She repeats the experiment at different frequencies. The results are shown in the table.',
    [P(2, 3, r'解釋為甚麼第一個細聲位置的程差等於半個波長。', r'Explain why the path difference at the first soft position equals half a wavelength.',
       r'程差 $=\dfrac{\lambda}{2}$ 時，一個聲波比另一個多走半個波長，兩波反相到達（密部遇疏部）(1)，發生相消干涉；這是由 O（程差 0）起程差最先達到的相消條件 (1)。',
       r'When the path difference is $\dfrac{\lambda}{2}$, one wave travels half a wavelength farther, so the waves arrive in antiphase (compression meets rarefaction) (1) and interfere destructively; this is the first destructive condition reached as the path difference increases from 0 at O (1).', '1+1'),
     P(3, 4, r'利用表中數據求空氣中聲速的平均值。', r'Use the data in the table to find the mean value of the speed of sound in air.',
       r'$v=f\lambda=2f\times$程差 (1M)；各組：%s m s$^{-1}$ (1M)；平均值 $=%s$ m s$^{-1}$ (1A)' % ('、'.join(sf(x, 3) for x in vs), sf(vav, 3)),
       r'$v=f\lambda=2f\times$ path difference (1M); for each set: %s m s$^{-1}$ (1M); mean $=%s$ m s$^{-1}$ (1A)' % (', '.join(sf(x, 3) for x in vs), sf(vav, 3)), '2M+1A'),
     P(2, 3, r'預測頻率為 1250 Hz 時第一個細聲位置的程差。', r'Predict the path difference at the first soft position when the frequency is 1250 Hz.',
       r'程差 $=\dfrac{v}{2f}=\dfrac{%s}{2\times1250}$ (1M) $=%s$ m (1A)' % (sf(vav, 3), sf(float(sf(vav, 3)) / 2500, 3)),
       r'Path difference $=\dfrac{v}{2f}=\dfrac{%s}{2\times1250}$ (1M) $=%s$ m (1A)' % (sf(vav, 3), sf(float(sf(vav, 3)) / 2500, 3)), '1M+1A')],
    fig_zh=table([('頻率 / Hz', [str(x) for x in fl]), ('程差 / m', pds)], hw=2.4, cw=1.4),
    fig_en=table([('frequency / Hz', [str(x) for x in fl]), ('path difference / m', pds)], hw=3.4, cw=1.4)))
assert sf(vav, 3) == '344'

# I-SQ5 難：面對面揚聲器
v, f, Ltot = 343, 1029, 3.00
lam = v / f
x = 0.50
pdx = 2 * x
nsoft = len([k for k in range(1, 20) if (k - 0.5) * lam < pdx - 1e-9])
assert near(pdx / lam, 3) and nsoft == 3
Q.append(sq(3, IN,
    r'如下圖所示，兩個面對面的揚聲器 S$_1$ 和 S$_2$ 相距 3.00 m，連接到同一個訊號產生器，同相地發出 1029 Hz 的聲音。咪高峰 M 放在 S$_1$S$_2$ 連線的中點，然後沿連線移動。空氣中的聲速為 %s。' % ms(343),
    r'As shown in the figure, two loudspeakers S$_1$ and S$_2$ facing each other are 3.00 m apart. They are connected to the same signal generator and emit sound of 1029 Hz in phase. A microphone M is placed at the midpoint of S$_1$S$_2$ and then moved along the line. The speed of sound in air is %s.' % ms(343),
    [P(1, 2, r'在中點時咪高峰錄得大聲。解釋原因。', r'At the midpoint the microphone records a loud sound. Explain why.',
       r'中點與兩個揚聲器等距，程差為零，兩波同相到達，相長干涉 (1)。',
       r'The midpoint is equidistant from the two loudspeakers: zero path difference, the waves arrive in phase and interfere constructively (1).', '1'),
     P(2, 3, r'M 由中點向 S$_2$ 移動距離 $x$。證明程差為 $2x$，並由此說明相鄰兩個細聲位置相距 $\dfrac{\lambda}{2}$。',
       r'M moves a distance $x$ from the midpoint towards S$_2$. Show that the path difference is $2x$, and hence explain why adjacent soft positions are $\dfrac{\lambda}{2}$ apart.',
       r'MS$_1=1.50+x$，MS$_2=1.50-x$，程差 $=2x$ (1)；相鄰細聲位置的程差相差 $\lambda$，即 $2\Delta x=\lambda$，$\Delta x=\dfrac{\lambda}{2}$ (1)。',
       r'MS$_1=1.50+x$, MS$_2=1.50-x$, path difference $=2x$ (1); adjacent soft positions differ in path difference by $\lambda$, so $2\Delta x=\lambda$ and $\Delta x=\dfrac{\lambda}{2}$ (1).', '1+1'),
     P(3, 4, r'M 由中點向 S$_2$ 移動 0.50 m。求在這過程中咪高峰經過多少個細聲位置，並指出 M 最後所在位置是大聲還是細聲。',
       r'M is moved 0.50 m from the midpoint towards S$_2$. Find the number of soft positions the microphone passes, and state whether the sound at the final position of M is loud or soft.',
       r'$\lambda=\dfrac{343}{1029}=%s$ m (1M)；程差由 0 增至 $2\times0.50=1.00$ m $=3\lambda$ (1M)；經過程差 $0.5\lambda,\,1.5\lambda,\,2.5\lambda$ 共 3 個細聲位置，最後位置程差 $=3\lambda$，大聲 (1A)。' % sf(lam, 3),
       r'$\lambda=\dfrac{343}{1029}=%s$ m (1M); the path difference rises from 0 to $2\times0.50=1.00$ m $=3\lambda$ (1M); it passes $0.5\lambda,\,1.5\lambda,\,2.5\lambda$: 3 soft positions, and the final position ($3\lambda$) is loud (1A).' % sf(lam, 3), '2M+1A')],
    **figs(facing, 3.0, xm=3.5, lab_tot='3.00 m')))

# I-SQ6 中：反相揚聲器
v, f = 340, 1000
lam = v / f
Q.append(sq(2, IN,
    r'兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個訊號產生器，發出 1000 Hz 的聲音，但 S$_2$ 的兩條接線被對調，令兩個揚聲器反相振動。O 點位於 S$_1$S$_2$ 的中垂線上，P 是由 O 點沿 XY 行走時遇到的第一個大聲位置（見下圖，不按比例）。空氣中的聲速為 %s。' % ms(340),
    r'Two loudspeakers S$_1$ and S$_2$ are connected to the same signal generator and emit sound of 1000 Hz, but the two wires of S$_2$ are interchanged so that the loudspeakers vibrate in antiphase. Point O is on the perpendicular bisector of S$_1$S$_2$, and P is the first loud position reached when walking from O along XY (see the figure, not to scale). The speed of sound in air is %s.' % ms(340),
    [P(2, 3, r'O 點的聲音是大聲還是細聲？解釋你的答案。', r'Is the sound at O loud or soft? Explain your answer.',
       r'細聲 (1)。O 點程差為零，但兩個聲源反相，所以兩波反相到達，相消干涉 (1)。',
       r'Soft (1). The path difference at O is zero, but the sources are in antiphase, so the waves arrive in antiphase: destructive interference (1).', '1+1'),
     P(2, 3, r'求 P 點的程差。', r'Find the path difference at P.',
       r'$\lambda=\dfrac{340}{1000}=0.34$ m (1M)；程差 $=\dfrac{\lambda}{2}=0.17$ m (1A)',
       r'$\lambda=\dfrac{340}{1000}=0.34$ m (1M); path difference $=\dfrac{\lambda}{2}=0.17$ m (1A)', '1M+1A'),
     P(2, 3, r'把 S$_2$ 的接線改回正確後（兩揚聲器同相），P 點的聲音會怎樣？解釋你的答案。', r'After the wires of S$_2$ are reconnected correctly (loudspeakers in phase), what will the sound at P be? Explain your answer.',
       r'變成細聲 (1)。同相聲源時程差 $\dfrac{\lambda}{2}$ 令兩波反相到達，相消干涉 (1)。',
       r'It becomes soft (1). With sources in phase, a path difference of $\dfrac{\lambda}{2}$ makes the waves arrive in antiphase: destructive interference (1).', '1+1')],
    **figs(spk, pts=[('P', 1.1)])))

# I-SQ7 中：禮堂試音
v, f = 340, 250
lam = v / f
d1, d2 = 12.30, 12.98
dd = d2 - d1
assert near(dd / lam, 0.5)
Q.append(sq(2, IN,
    r'禮堂舞台上的兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個擴音器，同相地發出 250 Hz 的試音聲。座位 R 與 S$_1$、S$_2$ 的距離分別為 12.30 m 和 12.98 m（見下圖，不按比例）。空氣中的聲速為 %s。' % ms(340),
    r'Two loudspeakers S$_1$ and S$_2$ on the stage of a hall are connected to the same amplifier and emit a 250 Hz test tone in phase. Seat R is 12.30 m from S$_1$ and 12.98 m from S$_2$ (see the figure, not to scale). The speed of sound in air is %s.' % ms(340),
    [P(3, 4, r'證明坐在 R 的人聽到的試音聲很細。', r'Show that a person sitting at R hears the test tone as soft.',
       r'$\lambda=\dfrac{340}{250}=1.36$ m (1M)；程差 $=12.98-12.30=0.68$ m (1M) $=\dfrac{\lambda}{2}$，兩波反相到達，相消干涉，所以細聲 (1)。',
       r'$\lambda=\dfrac{340}{250}=1.36$ m (1M); path difference $=12.98-12.30=0.68$ m (1M) $=\dfrac{\lambda}{2}$, so the waves arrive in antiphase and interfere destructively: soft (1).', '2M+1'),
     P(2, 3, r'播放音樂時，坐在 R 的人卻不覺得音樂特別細聲。解釋原因。', r'When music is played, the person at R does not find the music particularly soft. Explain why.',
       r'音樂包含很多不同頻率的聲音，波長各不相同 (1)；R 點的程差只對某些頻率是半波長的奇數倍，其他頻率在 R 點並非相消 (1)。',
       r'Music contains many different frequencies with different wavelengths (1); the path difference at R is an odd number of half-wavelengths only for some of them, so the other frequencies are not cancelled at R (1).', '1+1'),
     P(1, 2, r'在不移動座位的情況下，提出一個方法令 R 點的 250 Hz 試音聲變得大聲。', r'Without moving the seat, suggest one way to make the 250 Hz test tone loud at R.',
       r'任何一項 (1)：把其中一個揚聲器的接線對調（令兩者反相）；把 S$_2$ 向 R 移近 0.68 m（或把 S$_1$ 移後 0.68 m），令程差變為零。',
       r'Any one (1): interchange the wires of one loudspeaker (making them antiphase); move S$_2$ 0.68 m nearer to R (or S$_1$ 0.68 m farther), making the path difference zero.', '1')],
    **figs(spk, O=False, pts=[('R', 1.3)], paths=(1.3, '12.30 m', '12.98 m'))))

# I-SQ8 中：固定點，改變頻率
v, dd = 336, 1.05
base = v / (2 * dd)
fs_soft = [(2 * n - 1) * base for n in range(1, 5)]
fs_loud = [n * v / dd for n in range(1, 4)]
assert near(base, 160)
Q.append(sq(2, IN,
    r'兩個同相的揚聲器連接到同一個訊號產生器。咪高峰放在 P 點，P 點與兩個揚聲器的程差為 1.05 m。空氣中的聲速為 %s。訊號產生器的頻率由很低開始慢慢增加。' % ms(336),
    r'Two loudspeakers in phase are connected to the same signal generator. A microphone is placed at P, where the path difference from the two loudspeakers is 1.05 m. The speed of sound in air is %s. The frequency of the signal generator is increased slowly from a very low value.' % ms(336),
    [P(2, 3, r'求令 P 點聲音最細的最低頻率。', r'Find the lowest frequency at which the sound at P is softest.',
       r'最長波長：$1.05=\dfrac{\lambda}{2}$，$\lambda=2.10$ m (1M)；$f=\dfrac{336}{2.10}=160$ Hz (1A)',
       r'Longest wavelength: $1.05=\dfrac{\lambda}{2}$, $\lambda=2.10$ m (1M); $f=\dfrac{336}{2.10}=160$ Hz (1A)', '1M+1A'),
     P(2, 3, r'求令 P 點聲音最細的第二低頻率。', r'Find the second lowest frequency at which the sound at P is softest.',
       r'$1.05=\dfrac{3\lambda}{2}$，$\lambda=0.70$ m (1M)；$f=\dfrac{336}{0.70}=480$ Hz (1A)',
       r'$1.05=\dfrac{3\lambda}{2}$, $\lambda=0.70$ m (1M); $f=\dfrac{336}{0.70}=480$ Hz (1A)', '1M+1A'),
     P(2, 3, r'在 (a) 和 (b) 的兩個頻率之間，有一個頻率令 P 點的聲音最大。求這個頻率，並解釋你的答案。',
       r'Between the two frequencies in (a) and (b), there is a frequency at which the sound at P is loudest. Find this frequency and explain your answer.',
       r'程差 $=\lambda$ 時相長干涉：$\lambda=1.05$ m (1)；$f=\dfrac{336}{1.05}=320$ Hz (1)',
       r'Constructive when the path difference $=\lambda$: $\lambda=1.05$ m (1); $f=\dfrac{336}{1.05}=320$ Hz (1)', '1+1')]))
assert near(fs_soft[1], 480) and near(fs_loud[0], 320)

# I-SQ9 難：畢氏定理
a, D, v, f = 2.50, 6.00, 340, 680
dS1 = D
dS2 = math.hypot(D, a)
dd = dS2 - dS1
lam = v / f
assert near(dd, 0.5) and near(dd / lam, 1)
Q.append(sq(3, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 相距 2.50 m。直線 XY 與 S$_1$S$_2$ 平行，相距 6.00 m。P 點在 XY 上，位於 S$_1$ 的正前方（見下圖，不按比例）。揚聲器發出 680 Hz 的聲音，空氣中的聲速為 %s。' % ms(340),
    r'Two loudspeakers S$_1$ and S$_2$ in phase are 2.50 m apart. The straight line XY is parallel to S$_1$S$_2$ and 6.00 m from it. Point P on XY is directly in front of S$_1$ (see the figure, not to scale). The loudspeakers emit sound of 680 Hz and the speed of sound in air is %s.' % ms(340),
    [P(2, 3, r'求 P 點與兩個揚聲器的程差。', r'Find the path difference at P from the two loudspeakers.',
       r'S$_2$P $=\sqrt{6.00^2+2.50^2}=%s$ m (1M)；程差 $=%s-6.00=%s$ m (1A)' % (sf(dS2, 3), sf(dS2, 3), sf(dd, 2)),
       r'S$_2$P $=\sqrt{6.00^2+2.50^2}=%s$ m (1M); path difference $=%s-6.00=%s$ m (1A)' % (sf(dS2, 3), sf(dS2, 3), sf(dd, 2)), '1M+1A'),
     P(3, 4, r'O 點位於 S$_1$S$_2$ 的中垂線上。由 O 點沿 XY 走到 P 點，P 點是甚麼位置？試以計算支持你的答案。',
       r'Point O is on the perpendicular bisector of S$_1$S$_2$. Going from O along XY to P, what is P? Support your answer with calculation.',
       r'$\lambda=\dfrac{340}{680}=%s$ m (1M)；程差 $=%s$ m $=\lambda$ (1M)；P 是 O 點以外的第一個大聲位置 (1A)。' % (sf(lam, 2), sf(dd, 2)),
       r'$\lambda=\dfrac{340}{680}=%s$ m (1M); path difference $=%s$ m $=\lambda$ (1M); P is the first loud position apart from O (1A).' % (sf(lam, 2), sf(dd, 2)), '2M+1A'),
     P(2, 3, r'若把頻率減半，P 點的聲音會怎樣？解釋你的答案。', r'If the frequency is halved, what will the sound at P be? Explain your answer.',
       r'波長加倍，P 點的程差變為 $\dfrac{\lambda^{\prime}}{2}$ (1)；兩波反相到達，P 點變成細聲 (1)。',
       r'The wavelength doubles, so the path difference at P becomes $\dfrac{\lambda^{\prime}}{2}$ (1); the waves arrive in antiphase and P becomes soft (1).', '1+1')],
    **figs(spk, h=0.8, X=5.5, pts=[('P', 0.8)], sep='2.50 m', dist='6.00 m')))

# I-SQ10 中：兩個訊號產生器
v, f = 343, 700
lam = v / f
Q.append(sq(2, IN,
    r'一名學生把兩個揚聲器分別連接到兩個獨立的訊號產生器，兩者都調校到 700 Hz。她在揚聲器前方行走，卻找不到固定的大聲和細聲位置。空氣中的聲速為 %s。' % ms(343),
    r'A student connects two loudspeakers to two separate signal generators, both set to 700 Hz. She walks in front of the loudspeakers but cannot find fixed positions of loud and soft sound. The speed of sound in air is %s.' % ms(343),
    [P(2, 3, r'解釋為甚麼她找不到固定的大聲和細聲位置。', r'Explain why she cannot find fixed positions of loud and soft sound.',
       r'兩個獨立的訊號產生器的頻率不會完全相同（相位亦不同步），兩個聲波的相位差不斷改變 (1)；兩個聲源不相干，相長和相消的位置不斷移動 (1)。',
       r'Two separate generators never have exactly the same frequency (nor are they in step), so the phase difference between the waves keeps changing (1); the sources are not coherent and the positions of constructive and destructive interference keep moving (1).', '1+1'),
     P(1, 2, r'她應怎樣改善裝置？', r'How should she improve the set-up?',
       r'把兩個揚聲器連接到同一個訊號產生器 (1)。', r'Connect both loudspeakers to the same signal generator (1).', '1'),
     P(2, 3, r'改善裝置後，求第一個細聲位置與兩個揚聲器的程差。', r'After the improvement, find the path difference from the two loudspeakers at the first soft position.',
       r'$\lambda=\dfrac{343}{700}=0.49$ m (1M)；程差 $=\dfrac{\lambda}{2}=%s$ m (1A)' % sf(lam / 2, 3),
       r'$\lambda=\dfrac{343}{700}=0.49$ m (1M); path difference $=\dfrac{\lambda}{2}=%s$ m (1A)' % sf(lam / 2, 3), '1M+1A')]))
assert near(lam, 0.49)

# I-SQ11 難：把 S2 向後移
v, f, mv = 345, 1250, 0.60
lam = v / f
ns = len([k for k in range(1, 20) if (k - 0.5) * lam <= mv])
assert near(lam, 0.276) and ns == 2
Q.append(sq(3, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 發出 1250 Hz 的聲音，空氣中的聲速為 %s。咪高峰放在 S$_1$S$_2$ 中垂線上的 M 點。現把 S$_2$ 沿 S$_2$M 的方向慢慢向後移離 M，共移動 0.60 m（S$_1$ 及 M 不動）。' % ms(345),
    r'Two loudspeakers S$_1$ and S$_2$ in phase emit sound of 1250 Hz. The speed of sound in air is %s. A microphone is placed at M on the perpendicular bisector of S$_1$S$_2$. S$_2$ is now moved slowly backwards, directly away from M along the line S$_2$M, through a total distance of 0.60 m (S$_1$ and M are not moved).' % ms(345),
    [P(2, 3, r'解釋為甚麼移動 S$_2$ 時，M 點的聲音會大細交替。', r'Explain why the sound at M alternates between loud and soft as S$_2$ is moved.',
       r'S$_2$ 向後移時 S$_2$M 增加，程差由零開始增加 (1)；程差每增加半個波長，M 點便在相長和相消干涉之間轉換 (1)。',
       r'As S$_2$ moves back, S$_2$M increases, so the path difference increases from zero (1); each increase of half a wavelength switches M between constructive and destructive interference (1).', '1+1'),
     P(3, 4, r'求在這過程中 M 點的聲音變成最細多少次。', r'Find the number of times the sound at M becomes softest during this process.',
       r'$\lambda=\dfrac{345}{1250}=0.276$ m (1M)；程差由 0 增至 0.60 m $\approx%s\lambda$ (1M)；經過 $0.5\lambda$ 和 $1.5\lambda$，共 2 次 (1A)。' % sf(mv / lam, 3),
       r'$\lambda=\dfrac{345}{1250}=0.276$ m (1M); the path difference rises from 0 to 0.60 m $\approx%s\lambda$ (1M); it passes $0.5\lambda$ and $1.5\lambda$: 2 times (1A).' % sf(mv / lam, 3), '2M+1A'),
     P(1, 2, r'S$_2$ 停下後，M 點的聲音是大聲、細聲，還是介乎兩者之間？', r'After S$_2$ stops, is the sound at M loud, soft, or between the two?',
       r'程差 $\approx%s\lambda$，既非整數倍亦非半波長的奇數倍，介乎兩者之間（較接近大聲）(1)。' % sf(mv / lam, 3),
       r'Path difference $\approx%s\lambda$, neither a whole number nor an odd number of half-wavelengths: between the two (closer to loud) (1).' % sf(mv / lam, 3), '1')]))

# I-SQ12 易：表：各點大聲或細聲
v, f = 330, 1100
lam = v / f
tbl = [('A', 4.00, 4.45), ('B', 3.62, 3.92), ('C', 5.10, 5.10), ('D', 4.80, 5.55), ('E', 2.90, 3.125)]
res = {k: (b - a) / lam for k, a, b in tbl}
assert near(res['A'], 1.5) and near(res['B'], 1) and near(res['C'], 0) and near(res['D'], 2.5) and near(res['E'], 0.75)
Q.append(sq(1, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 發出 1100 Hz 的聲音，空氣中的聲速為 %s。下表列出 A 至 E 五點與兩個揚聲器的距離。' % ms(330),
    r'Two loudspeakers S$_1$ and S$_2$ in phase emit sound of 1100 Hz. The speed of sound in air is %s. The table shows the distances of five points A to E from the two loudspeakers.' % ms(330),
    [P(1, 2, r'求聲波的波長。', r'Find the wavelength of the sound.',
       r'$\lambda=\dfrac{330}{1100}=0.30$ m (1)', r'$\lambda=\dfrac{330}{1100}=0.30$ m (1)', '1'),
     P(3, 4, r'在 A 至 E 中，哪些點的聲音大聲？哪些點細聲？試以程差支持你的答案。', r'Which of the points A to E are loud and which are soft? Support your answer with the path differences.',
       r'程差：A 0.45 m $=1.5\lambda$，B 0.30 m $=\lambda$，C 0，D 0.75 m $=2.5\lambda$，E 0.225 m $=0.75\lambda$ (1)；大聲：B、C (1)；細聲：A、D (1)。',
       r'Path differences: A 0.45 m $=1.5\lambda$, B 0.30 m $=\lambda$, C 0, D 0.75 m $=2.5\lambda$, E 0.225 m $=0.75\lambda$ (1); loud: B, C (1); soft: A, D (1).', '1+1+1'),
     P(2, 3, r'描述 E 點的聲音，並解釋你的答案。', r'Describe the sound at E and explain your answer.',
       r'E 點的程差 $=0.75\lambda$，既非波長的整數倍，亦非半波長的奇數倍 (1)；所以聲音介乎最大與最細之間 (1)。',
       r'At E the path difference is $0.75\lambda$, neither a whole number of wavelengths nor an odd number of half-wavelengths (1); so the sound is between the loudest and the softest (1).', '1+1')],
    fig_zh=table([('點', [x[0] for x in tbl]), ('與 S$_1$ 的距離 / m', ['%.2f' % x[1] if x[0] != 'E' else '2.900' for x in tbl]),
                  ('與 S$_2$ 的距離 / m', ['%.2f' % x[2] if x[0] != 'E' else '3.125' for x in tbl])], hw=3.4, cw=1.2),
    fig_en=table([('point', [x[0] for x in tbl]), ('distance from S$_1$ / m', ['%.2f' % x[1] if x[0] != 'E' else '2.900' for x in tbl]),
                  ('distance from S$_2$ / m', ['%.2f' % x[2] if x[0] != 'E' else '3.125' for x in tbl])], hw=4.0, cw=1.2)))

# I-SQ13 中：溫度改變聲速
f = 850
v1, v2 = 340, 352
l1, l2 = v1 / f, v2 / f
pq = 2.40
assert near(pq / l1, 6)
Q.append(sq(2, IN,
    r'兩個同相的揚聲器在戶外發出 850 Hz 的聲音。空氣中的聲速隨氣溫改變：早上氣溫為 15 °C，聲速為 %s；中午氣溫為 35 °C，聲速為 %s。' % (ms(340), ms(352)),
    r'Two loudspeakers in phase emit sound of 850 Hz outdoors. The speed of sound in air changes with temperature: in the morning at 15 °C it is %s; at noon at 35 °C it is %s.' % (ms(340), ms(352)),
    [P(2, 3, r'求早上第一個細聲位置與兩個揚聲器的程差。', r'Find the path difference from the two loudspeakers at the first soft position in the morning.',
       r'$\lambda=\dfrac{340}{850}=0.400$ m (1M)；程差 $=\dfrac{\lambda}{2}=0.200$ m (1A)',
       r'$\lambda=\dfrac{340}{850}=0.400$ m (1M); path difference $=\dfrac{\lambda}{2}=0.200$ m (1A)', '1M+1A'),
     P(2, 3, r'中午時，第一個細聲位置會移近還是移離中垂線？解釋你的答案。', r'At noon, will the first soft position move towards or away from the perpendicular bisector? Explain your answer.',
       r'移離中垂線 (1)。頻率不變，聲速增加令波長增加（$\lambda=\dfrac{352}{850}=%s$ m），需要較大的程差 $\dfrac{\lambda}{2}$，即離中垂線較遠的位置 (1)。' % sf(l2, 3),
       r'Away from the bisector (1). The frequency is unchanged and the higher speed gives a longer wavelength ($\lambda=\dfrac{352}{850}=%s$ m), so a larger path difference $\dfrac{\lambda}{2}$ is needed, i.e. a point farther from the bisector (1).' % sf(l2, 3), '1+1'),
     P(2, 3, r'Q 點的程差為 2.40 m。早上 Q 點大聲。解釋為甚麼中午時 Q 點不再是最大聲。', r'At point Q the path difference is 2.40 m. In the morning Q is loud. Explain why Q is no longer loudest at noon.',
       r'早上：$\dfrac{2.40}{0.400}=6$，程差 $=6\lambda$，相長 (1)；中午：$\dfrac{2.40}{%s}\approx%s$，程差不再是波長的整數倍，所以不是最大聲 (1)。' % (sf(l2, 3), sf(pq / l2, 3)),
       r'Morning: $\dfrac{2.40}{0.400}=6$, path difference $=6\lambda$: constructive (1); noon: $\dfrac{2.40}{%s}\approx%s$, no longer a whole number of wavelengths, so not loudest (1).' % (sf(l2, 3), sf(pq / l2, 3)), '1+1')]))

# I-SQ14 中：示波器
cyc, tbv = 4, 0.25e-3
T = 10 / cyc * tbv
f = 1 / T
v = 344
lam = v / f
assert near(f, 1600)
Q.append(sq(2, IN,
    r'兩個同相的揚聲器發出單一頻率的聲音。一個連接到示波器的咪高峰放在中垂線上的 O 點，示波器上的波形如下圖所示，時基為 0.25 ms/div。空氣中的聲速為 %s。' % ms(344),
    r'Two loudspeakers in phase emit sound of a single frequency. A microphone connected to a CRO is placed at O on the perpendicular bisector. The trace on the CRO is shown below; the time base is 0.25 ms/div. The speed of sound in air is %s.' % ms(344),
    [P(2, 3, r'求聲音的頻率。', r'Find the frequency of the sound.',
       r'一個周期佔 $\dfrac{10}{4}=2.5$ 格，$T=2.5\times0.25=0.625$ ms (1M)；$f=\dfrac{1}{0.625\times10^{-3}}=1600$ Hz (1A)',
       r'One period covers $\dfrac{10}{4}=2.5$ divisions, $T=2.5\times0.25=0.625$ ms (1M); $f=\dfrac{1}{0.625\times10^{-3}}=1600$ Hz (1A)', '1M+1A'),
     P(2, 3, r'把咪高峰由 O 點沿直線移到 P 點，P 是第一個細聲位置。求 P 點的程差。', r'The microphone is moved from O along a straight line to P, the first soft position. Find the path difference at P.',
       r'$\lambda=\dfrac{344}{1600}=0.215$ m (1M)；程差 $=\dfrac{\lambda}{2}=%s$ m (1A)' % sf(lam / 2, 3),
       r'$\lambda=\dfrac{344}{1600}=0.215$ m (1M); path difference $=\dfrac{\lambda}{2}=%s$ m (1A)' % sf(lam / 2, 3), '1M+1A'),
     P(2, 3, r'描述咪高峰在 P 點時示波器上的波形與 O 點的有何不同（示波器設定不變）。', r'Describe how the trace on the CRO with the microphone at P differs from that at O (CRO settings unchanged).',
       r'振幅較小（但一般不是零）(1)；周期／頻率相同，屏幕上仍有 4 個完整的波 (1)。',
       r'Smaller amplitude (but generally not zero) (1); the same period/frequency, still 4 complete waves on the screen (1).', '1+1')],
    **figs(cro, 4, amp=2.6, tb='0.25 ms/div')))
assert sf(lam / 2, 3) == '0.108'

# I-SQ15 易：「能量被消滅」的說法
Q.append(sq(1, IN,
    r'兩個同相的揚聲器在空曠地方發出相同頻率的聲音。一名學生在細聲位置幾乎聽不到聲音，他說：「在細聲位置，兩個聲波的能量互相消滅了。」',
    r'Two loudspeakers in phase emit sound of the same frequency in an open area. A student can hardly hear anything at a soft position. He says, "At the soft position, the energy of the two sound waves destroys each other."',
    [P(2, 3, r'描述在細聲位置兩個聲波怎樣疊加。', r'Describe how the two sound waves superpose at the soft position.',
       r'兩個聲波反相到達（一個的密部遇上另一個的疏部）(1)，位移互相抵消，合成振幅很小（相消干涉）(1)。',
       r'The waves arrive in antiphase (compression of one meets rarefaction of the other) (1); the displacements cancel and the resultant amplitude is small (destructive interference) (1).', '1+1'),
     P(2, 3, r'評論該學生的說法。', r'Comment on the student’s statement.',
       r'說法錯誤 (1)。能量沒有消失，只是重新分佈：細聲位置得到的能量少，大聲位置得到的能量多；兩個聲波經過後也繼續各自傳播 (1)。',
       r'The statement is wrong (1). Energy is not destroyed but redistributed: less energy reaches the soft positions and more reaches the loud positions; the waves also continue to travel on after meeting (1).', '1+1')]))

# I-SQ16 中：兩個超聲波發射器
v, f = 340, 40e3
lam = v / f
pdr = 21.25e-3
assert near(pdr / lam, 2.5)
Q.append(sq(2, IN,
    r'實驗室中，兩個超聲波發射器 T$_1$ 和 T$_2$ 連接到同一個訊號產生器，同相地發出 40 kHz 的超聲波。一個連接到示波器的超聲波接收器沿直線 XY 移動（見下圖，不按比例）。空氣中的聲速為 %s。' % ms(340),
    r'In a laboratory, two ultrasonic transmitters T$_1$ and T$_2$ are connected to the same signal generator and emit 40 kHz ultrasound in phase. An ultrasonic receiver connected to a CRO is moved along the straight line XY (see the figure, not to scale). The speed of sound in air is %s.' % ms(340),
    [P(1, 2, r'為甚麼實驗時聽不到發射器發出的聲音？', r'Why can the sound from the transmitters not be heard during the experiment?',
       r'40 kHz 高於人耳可聽範圍的上限 20 kHz（是超聲波）(1)。', r'40 kHz is above the upper limit of hearing, 20 kHz (it is ultrasound) (1).', '1'),
     P(1, 2, r'求超聲波的波長。', r'Find the wavelength of the ultrasound.',
       r'$\lambda=\dfrac{340}{40\times10^{3}}=8.5\times10^{-3}$ m $=8.5$ mm (1)', r'$\lambda=\dfrac{340}{40\times10^{3}}=8.5\times10^{-3}$ m $=8.5$ mm (1)', '1'),
     P(2, 3, r'R 點與 T$_1$、T$_2$ 的程差為 21.25 mm。示波器上的波形在 R 點振幅最大還是最小？解釋你的答案。',
       r'At point R the path difference from T$_1$ and T$_2$ is 21.25 mm. Is the amplitude of the trace on the CRO a maximum or a minimum at R? Explain your answer.',
       r'$\dfrac{21.25}{8.5}=2.5$，程差 $=2.5\lambda$（半波長的奇數倍）(1)；兩波反相到達，相消干涉，振幅最小 (1)。',
       r'$\dfrac{21.25}{8.5}=2.5$, path difference $=2.5\lambda$ (an odd number of half-wavelengths) (1); the waves arrive in antiphase: destructive interference, minimum amplitude (1).', '1+1'),
     P(1, 2, r'與用可聽聲相比，用超聲波進行這實驗有甚麼好處？', r'What is an advantage of using ultrasound instead of audible sound for this experiment?',
       r'任何一項 (1)：波長短，最大和最小的位置較接近，可在實驗桌上完成；聲音不會騷擾別人。',
       r'Any one (1): the short wavelength puts the maxima and minima close together, so the experiment fits on a bench; the sound does not disturb others.', '1')],
    **figs(spk, h=0.7, lab=('T$_1$', 'T$_2$'), walk=(0.3, 1.5))))

# I-SQ17 難：長直線上的細聲位置數目
sep, v, f = 1.40, 345, 900
lam = v / f
n1 = len([k for k in range(1, 30) if (k - 0.5) * lam < sep])
f2 = 200
lam2 = v / f2
n2 = len([k for k in range(1, 30) if (k - 0.5) * lam2 < sep])
assert n1 == 4 and n2 == 1
Q.append(sq(3, IN,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 相距 1.40 m，發出 900 Hz 的聲音。一條很長的直線 XY 與 S$_1$S$_2$ 平行，位於揚聲器前方（見下圖，不按比例）。空氣中的聲速為 %s。' % ms(345),
    r'Two loudspeakers S$_1$ and S$_2$ in phase are 1.40 m apart and emit sound of 900 Hz. A very long straight line XY is parallel to S$_1$S$_2$ and in front of the loudspeakers (see the figure, not to scale). The speed of sound in air is %s.' % ms(345),
    [P(2, 3, r'解釋為甚麼 XY 上任何一點的程差都小於 1.40 m。', r'Explain why the path difference at any point on XY is less than 1.40 m.',
       r'對 XY 上任何一點 P，S$_1$、S$_2$、P 構成三角形 (1)；三角形兩邊之差小於第三邊，所以 $|$S$_2$P$-$S$_1$P$|<$ S$_1$S$_2=1.40$ m (1)。',
       r'For any point P on XY, S$_1$, S$_2$ and P form a triangle (1); the difference of two sides is less than the third side, so $|$S$_2$P$-$S$_1$P$|<$ S$_1$S$_2=1.40$ m (1).', '1+1'),
     P(3, 4, r'求 XY 上細聲位置的總數。', r'Find the total number of soft positions on XY.',
       r'$\lambda=\dfrac{345}{900}=%s$ m (1M)；細聲位置程差 $=0.5\lambda,\,1.5\lambda,\,2.5\lambda,\,3.5\lambda=%s,\,%s,\,%s,\,%s$ m，都小於 1.40 m（$4.5\lambda=%s$ m 太大）(1M)；中垂線兩旁各 4 個，共 8 個 (1A)。' % (
           sf(lam, 3), sf(0.5 * lam, 3), sf(1.5 * lam, 3), sf(2.5 * lam, 3), sf(3.5 * lam, 3), sf(4.5 * lam, 3)),
       r'$\lambda=\dfrac{345}{900}=%s$ m (1M); soft positions have path differences $0.5\lambda,\,1.5\lambda,\,2.5\lambda,\,3.5\lambda=%s,\,%s,\,%s,\,%s$ m, all less than 1.40 m ($4.5\lambda=%s$ m is too large) (1M); 4 on each side of the bisector, 8 in total (1A).' % (
           sf(lam, 3), sf(0.5 * lam, 3), sf(1.5 * lam, 3), sf(2.5 * lam, 3), sf(3.5 * lam, 3), sf(4.5 * lam, 3)), '2M+1A'),
     P(2, 3, r'若把頻率降至 200 Hz，XY 上會有多少個細聲位置？', r'If the frequency is lowered to 200 Hz, how many soft positions will there be on XY?',
       r'$\lambda=\dfrac{345}{200}=%s$ m；$0.5\lambda=%s$ m $<1.40$ m，但 $1.5\lambda=%s$ m $>1.40$ m (1M)；共 2 個（兩旁各 1 個）(1A)。' % (sf(lam2, 3), sf(0.5 * lam2, 3), sf(1.5 * lam2, 3)),
       r'$\lambda=\dfrac{345}{200}=%s$ m; $0.5\lambda=%s$ m $<1.40$ m but $1.5\lambda=%s$ m $>1.40$ m (1M); 2 in total (1 on each side) (1A).' % (sf(lam2, 3), sf(0.5 * lam2, 3), sf(1.5 * lam2, 3)), '1M+1A')],
    **figs(spk, sep='1.40 m', O=True)))

# I-SQ18 難：行走速率與細聲間隔
a, D, vw, tt, v = 1.5, 12.0, 0.80, 2.5, 343
dy = vw * tt
lam = dy * a / D
f = v / lam
assert near(lam, 0.25)
Q.append(sq(3, IN,
    r'兩個同相的揚聲器相距 1.5 m，發出單一頻率的聲音。一名學生在距離揚聲器 12.0 m 的一條平行直線上，以 0.80 m s$^{-1}$ 的穩定速率在中垂線附近行走，每隔 2.5 s 聽到一次最細的聲音。空氣中的聲速為 %s。在這情況下，可假設相鄰細聲位置的距離 $\approx\dfrac{\lambda D}{a}$，$D$ 為揚聲器至直線的距離，$a$ 為兩揚聲器的間距。' % ms(343),
    r'Two loudspeakers in phase are 1.5 m apart and emit sound of a single frequency. A student walks near the perpendicular bisector at a steady speed of 0.80 m s$^{-1}$ along a parallel straight line 12.0 m from the loudspeakers, and hears the softest sound once every 2.5 s. The speed of sound in air is %s. In this situation, assume that the distance between adjacent soft positions $\approx\dfrac{\lambda D}{a}$, where $D$ is the distance from the loudspeakers to the line and $a$ is the separation of the loudspeakers.' % ms(343),
    [P(1, 2, r'求相鄰兩個細聲位置之間的距離。', r'Find the distance between two adjacent soft positions.',
       r'$0.80\times2.5=2.0$ m (1)', r'$0.80\times2.5=2.0$ m (1)', '1'),
     P(3, 4, r'求聲音的頻率。', r'Find the frequency of the sound.',
       r'$\lambda=\dfrac{a\times2.0}{D}=\dfrac{1.5\times2.0}{12.0}$ (1M) $=0.25$ m (1A)；$f=\dfrac{343}{0.25}=%s$ Hz (1A)' % sf(f, 3),
       r'$\lambda=\dfrac{a\times2.0}{D}=\dfrac{1.5\times2.0}{12.0}$ (1M) $=0.25$ m (1A); $f=\dfrac{343}{0.25}=%s$ Hz (1A)' % sf(f, 3), '1M+2A'),
     P(2, 3, r'若學生改為在距離揚聲器 6.0 m 的平行直線上以相同速率行走，他每隔多久聽到一次最細的聲音？', r'If the student instead walks at the same speed along a parallel line 6.0 m from the loudspeakers, how often does he hear the softest sound?',
       r'距離減半，相鄰細聲位置的距離減半至 1.0 m (1M)；時間 $=\dfrac{1.0}{0.80}=1.25$ s，即約每 1.3 s 一次 (1A)。',
       r'Halving $D$ halves the spacing to 1.0 m (1M); time $=\dfrac{1.0}{0.80}=1.25$ s, i.e. about once every 1.3 s (1A).', '1M+1A')]))

# I-SQ19 易：實驗設計
Q.append(sq(1, IN,
    r'一名學生用下圖的裝置（不按比例）示範聲波的干涉：兩個揚聲器 S$_1$ 和 S$_2$ 發出相同頻率的聲音，他沿直線 XY 行走，聽到大聲和細聲交替出現。',
    r'A student demonstrates the interference of sound using the set-up shown (not to scale): two loudspeakers S$_1$ and S$_2$ emit sound of the same frequency and he walks along the straight line XY, hearing loud and soft sounds alternately.',
    [P(1, 2, r'為甚麼兩個揚聲器要連接到同一個訊號產生器？', r'Why must both loudspeakers be connected to the same signal generator?',
       r'令兩個揚聲器發出頻率相同、相位差恆定的聲波（相干聲源）(1)。', r'So that they emit waves of the same frequency with a constant phase difference (coherent sources) (1).', '1'),
     P(1, 2, r'為甚麼實驗最好在空曠的地方進行？', r'Why is it best to carry out the experiment in an open area?',
       r'減少牆壁等反射的聲音干擾，令細聲位置更明顯 (1)。', r'To reduce reflected sound (e.g. from walls), so that the soft positions are more distinct (1).', '1'),
     P(1, 2, r'為甚麼用接上示波器的咪高峰比用耳朵判斷細聲位置更好？', r'Why is a microphone connected to a CRO better than the ear for locating the soft positions?',
       r'示波器上的振幅可直接比較，判斷較客觀準確（耳朵難以分辨響度的細微差別，而且兩耳位置不同）(1)。',
       r'The amplitude on the CRO can be compared directly and objectively (the ear cannot judge small changes in loudness well, and the two ears are at different positions) (1).', '1'),
     P(1, 2, r'為甚麼兩個揚聲器的音量應調校至差不多？', r'Why should the two loudspeakers be set to about the same loudness?',
       r'兩波振幅相近時，在細聲位置差不多完全抵消，大細的對比較明顯 (1)。', r'With similar amplitudes the waves nearly cancel at the soft positions, so the contrast between loud and soft is clearer (1).', '1')],
    **figs(spk, walk=(0.3, 1.5))))

# I-SQ20 中：同一直線上的揚聲器
sep, v = 0.51, 340
fl1 = v / sep
fs1 = v / (2 * sep)
Q.append(sq(2, IN,
    r'如下圖所示（不按比例），兩個同相的揚聲器 S$_1$ 和 S$_2$ 放在同一直線上，面向同一方向，相距 0.51 m。咪高峰放在 S$_2$ 前方同一直線上的 P 點。空氣中的聲速為 %s。' % ms(340),
    r'As shown in the figure (not to scale), two loudspeakers S$_1$ and S$_2$ in phase are placed on the same straight line, facing the same direction, 0.51 m apart. A microphone is placed at P on the same line in front of S$_2$. The speed of sound in air is %s.' % ms(340),
    [P(1, 2, r'證明不論 P 在直線上的甚麼位置，P 點的程差都等於 0.51 m。', r'Show that wherever P is on the line, the path difference at P equals 0.51 m.',
       r'S$_1$P $=$ S$_1$S$_2+$ S$_2$P，所以程差 $=$ S$_1$P $-$ S$_2$P $=$ S$_1$S$_2=0.51$ m，與 P 的位置無關 (1)。',
       r'S$_1$P $=$ S$_1$S$_2+$ S$_2$P, so the path difference $=$ S$_1$P $-$ S$_2$P $=$ S$_1$S$_2=0.51$ m, independent of the position of P (1).', '1'),
     P(2, 3, r'求令 P 點聲音最大的最低頻率。', r'Find the lowest frequency for which the sound at P is loudest.',
       r'最長波長 $\lambda=0.51$ m (1M)；$f=\dfrac{340}{0.51}=%s$ Hz (1A)' % sf(fl1, 3),
       r'Longest wavelength $\lambda=0.51$ m (1M); $f=\dfrac{340}{0.51}=%s$ Hz (1A)' % sf(fl1, 3), '1M+1A'),
     P(2, 3, r'求令 P 點聲音最細的最低頻率。', r'Find the lowest frequency for which the sound at P is softest.',
       r'$\dfrac{\lambda}{2}=0.51$ m，$\lambda=1.02$ m (1M)；$f=\dfrac{340}{1.02}=%s$ Hz (1A)' % sf(fs1, 3),
       r'$\dfrac{\lambda}{2}=0.51$ m, $\lambda=1.02$ m (1M); $f=\dfrac{340}{1.02}=%s$ Hz (1A)' % sf(fs1, 3), '1M+1A')],
    **figs(collinear, sep='0.51 m')))

# =====================================================================
# 干涉 S（13 題）
# =====================================================================
# I-S1 易
v, f, dd = 343, 686, 1.25
lam = v / f
assert near(dd / lam, 2.5)
Q.append(s(1, IN, 2, 3,
    r'兩個同相的揚聲器發出 686 Hz 的聲音，空氣中的聲速為 %s。K 點與兩個揚聲器的程差為 1.25 m。K 點的聲音是大聲還是細聲？試以計算支持你的答案。' % ms(343),
    r'Two loudspeakers in phase emit sound of 686 Hz. The speed of sound in air is %s. The path difference at point K from the two loudspeakers is 1.25 m. Is the sound at K loud or soft? Support your answer with calculation.' % ms(343),
    r'$\lambda=\dfrac{343}{686}=0.500$ m (1M)；程差 $=\dfrac{1.25}{0.500}\lambda=2.5\lambda$，是半波長的奇數倍，所以細聲 (1A)。',
    r'$\lambda=\dfrac{343}{686}=0.500$ m (1M); path difference $=\dfrac{1.25}{0.500}\lambda=2.5\lambda$, an odd number of half-wavelengths, so soft (1A).'))

# I-S2 易
v, dd = 344, 0.215
lam = 2 * dd
f = v / lam
assert near(f, 800)
Q.append(s(1, IN, 2, 3,
    r'兩個同相的揚聲器發出相同頻率的聲音。由中垂線開始沿直線行走，第一個細聲位置與兩個揚聲器的程差為 0.215 m。空氣中的聲速為 %s。求聲音的頻率。' % ms(344),
    r'Two loudspeakers in phase emit sound of the same frequency. Walking along a straight line from the perpendicular bisector, the first soft position has a path difference of 0.215 m from the two loudspeakers. The speed of sound in air is %s. Find the frequency of the sound.' % ms(344),
    r'$\dfrac{\lambda}{2}=0.215$ m，$\lambda=0.430$ m (1M)；$f=\dfrac{344}{0.430}=800$ Hz (1A)',
    r'$\dfrac{\lambda}{2}=0.215$ m, $\lambda=0.430$ m (1M); $f=\dfrac{344}{0.430}=800$ Hz (1A)'))

# I-S3 中
f, dd = 1010, 1.02
lam = dd / 3
v = f * lam
Q.append(s(2, IN, 2, 3,
    r'兩個同相的揚聲器發出 1010 Hz 的聲音。一名學生由中垂線上的 O 點開始沿直線移動咪高峰，在 O 點以外的第 3 個大聲位置量得程差為 1.02 m。求空氣中的聲速。',
    r'Two loudspeakers in phase emit sound of 1010 Hz. A student moves a microphone along a straight line starting from O on the perpendicular bisector. At the 3rd loud position apart from O, the path difference is 1.02 m. Find the speed of sound in air.',
    r'$3\lambda=1.02$ m，$\lambda=0.34$ m (1M)；$v=f\lambda=1010\times0.34=%s$ m s$^{-1}$ (1A)' % sf(v, 3),
    r'$3\lambda=1.02$ m, $\lambda=0.34$ m (1M); $v=f\lambda=1010\times0.34=%s$ m s$^{-1}$ (1A)' % sf(v, 3)))

# I-S4 易
v, f = 345, 500
d1, d2 = 8.38, 7.00
lam = v / f
assert near((d1 - d2) / lam, 2)
Q.append(s(1, IN, 2, 3,
    r'兩個同相的揚聲器發出 500 Hz 的聲音，空氣中的聲速為 %s。W 點與兩個揚聲器的距離分別為 8.38 m 和 7.00 m。W 點的聲音是大聲還是細聲？試以計算支持你的答案。' % ms(345),
    r'Two loudspeakers in phase emit sound of 500 Hz. The speed of sound in air is %s. Point W is 8.38 m and 7.00 m from the two loudspeakers. Is the sound at W loud or soft? Support your answer with calculation.' % ms(345),
    r'程差 $=8.38-7.00=1.38$ m；$\lambda=\dfrac{345}{500}=0.69$ m (1M)；程差 $=2\lambda$，是波長的整數倍，所以大聲 (1A)。',
    r'Path difference $=8.38-7.00=1.38$ m; $\lambda=\dfrac{345}{500}=0.69$ m (1M); path difference $=2\lambda$, a whole number of wavelengths, so loud (1A).'))

# I-S5 中
v, sp = 345, 0.125
lam = 2 * sp
f = v / lam
Q.append(s(2, IN, 2, 3,
    r'兩個面對面的揚聲器連接到同一個訊號產生器，同相地發出相同頻率的聲音。咪高峰沿兩個揚聲器之間的連線移動，量得相鄰兩個大聲位置相距 0.125 m。空氣中的聲速為 %s。求聲音的頻率。' % ms(345),
    r'Two loudspeakers facing each other are connected to the same signal generator and emit sound of the same frequency in phase. A microphone is moved along the line between them, and adjacent loud positions are found to be 0.125 m apart. The speed of sound in air is %s. Find the frequency of the sound.' % ms(345),
    r'沿連線移動 $x$ 時程差改變 $2x$，所以相鄰大聲位置相距 $\dfrac{\lambda}{2}$：$\lambda=0.250$ m (1M)；$f=\dfrac{345}{0.250}=%s$ Hz (1A)' % sf(f, 3),
    r'Moving $x$ along the line changes the path difference by $2x$, so adjacent loud positions are $\dfrac{\lambda}{2}$ apart: $\lambda=0.250$ m (1M); $f=\dfrac{345}{0.250}=%s$ Hz (1A)' % sf(f, 3)))

# I-S6 中
f = 1300
p1, p2 = 0.39, 0.65
lam = p2 - p1
v = f * lam
Q.append(s(2, IN, 2, 3,
    r'兩個同相的揚聲器發出 1300 Hz 的聲音。一名學生在兩個相鄰的細聲位置量得的程差分別為 0.39 m 和 0.65 m。求空氣中的聲速。',
    r'Two loudspeakers in phase emit sound of 1300 Hz. A student measures the path differences at two adjacent soft positions to be 0.39 m and 0.65 m. Find the speed of sound in air.',
    r'相鄰細聲位置程差相差 $\lambda$：$\lambda=0.65-0.39=0.26$ m (1M)；$v=1300\times0.26=%s$ m s$^{-1}$ (1A)' % sf(v, 3),
    r'Adjacent soft positions differ in path difference by $\lambda$: $\lambda=0.65-0.39=0.26$ m (1M); $v=1300\times0.26=%s$ m s$^{-1}$ (1A)' % sf(v, 3)))

# I-S7 難
a, D, v = 1.80, 3.00, 343
d2 = math.hypot(D, a)
dd = d2 - D
dd3 = float(sf(dd, 3))
fmin = v / (2 * dd3)
Q.append(s(3, IN, 3, 4,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 相距 1.80 m。P 點位於 S$_1$ 的正前方 3.00 m（S$_1$P 與 S$_1$S$_2$ 垂直）。空氣中的聲速為 %s。求令 P 點聲音最細的最低頻率。' % ms(343),
    r'Two loudspeakers S$_1$ and S$_2$ in phase are 1.80 m apart. Point P is 3.00 m directly in front of S$_1$ (S$_1$P is perpendicular to S$_1$S$_2$). The speed of sound in air is %s. Find the lowest frequency for which the sound at P is softest.' % ms(343),
    r'S$_2$P $=\sqrt{3.00^2+1.80^2}=%s$ m，程差 $=%s$ m (1M)；最低頻率時 $\dfrac{\lambda}{2}=%s$ m，$\lambda=%s$ m (1M)；$f=\dfrac{343}{%s}=%s$ Hz (1A)' % (sf(d2, 4), sf(dd, 3), sf(dd, 3), sf(2 * dd3, 3), sf(2 * dd3, 3), sf(fmin, 3)),
    r'S$_2$P $=\sqrt{3.00^2+1.80^2}=%s$ m, path difference $=%s$ m (1M); for the lowest frequency $\dfrac{\lambda}{2}=%s$ m, $\lambda=%s$ m (1M); $f=\dfrac{343}{%s}=%s$ Hz (1A)' % (sf(d2, 4), sf(dd, 3), sf(dd, 3), sf(2 * dd3, 3), sf(2 * dd3, 3), sf(fmin, 3))))

# I-S8 中
v, f = 345, 1250
lam = v / f
Q.append(s(2, IN, 2, 3,
    r'兩個揚聲器連接到同一個訊號產生器，但反相地發出 1250 Hz 的聲音。空氣中的聲速為 %s。由兩揚聲器連線的中垂線開始沿直線行走，第一個大聲位置與兩個揚聲器的程差是多少？' % ms(345),
    r'Two loudspeakers are connected to the same signal generator but emit sound of 1250 Hz in antiphase. The speed of sound in air is %s. Walking along a straight line from the perpendicular bisector of the line joining the loudspeakers, what is the path difference at the first loud position?' % ms(345),
    r'$\lambda=\dfrac{345}{1250}=0.276$ m (1M)；聲源反相，程差 $=\dfrac{\lambda}{2}$ 時兩波同相到達，所以程差 $=0.138$ m (1A)',
    r'$\lambda=\dfrac{345}{1250}=0.276$ m (1M); the sources are in antiphase, so the waves arrive in phase when the path difference is $\dfrac{\lambda}{2}$: $0.138$ m (1A)'))

# I-S9 中
v, dd = 341, 0.62
f = v / dd
assert near(f, 550)
Q.append(s(2, IN, 2, 3,
    r'兩個同相的揚聲器發出相同頻率的聲音，H 點與兩個揚聲器的程差為 0.62 m，空氣中的聲速為 %s。求令 H 點聲音最大的最低頻率。' % ms(341),
    r'Two loudspeakers in phase emit sound of the same frequency. The path difference at point H is 0.62 m and the speed of sound in air is %s. Find the lowest frequency for which the sound at H is loudest.' % ms(341),
    r'最長波長：程差 $=\lambda$，$\lambda=0.62$ m (1M)；$f=\dfrac{341}{0.62}=550$ Hz (1A)',
    r'Longest wavelength: path difference $=\lambda$, $\lambda=0.62$ m (1M); $f=\dfrac{341}{0.62}=550$ Hz (1A)'))

# I-S10 中：由 S2 後移距離求頻率
v, x10 = 342, 0.090
lam = 2 * x10
f10 = v / lam
assert sf(lam, 2) == '0.18' and sf(f10, 3) == '1900'
Q.append(s(2, IN, 2, 3,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 發出單一頻率的聲音，空氣中的聲速為 %s。咪高峰放在中垂線上的 N 點，錄得大聲。把 S$_2$ 沿 S$_2$N 的方向慢慢向後移離 N，當 S$_2$ 移動了 0.090 m 時，N 點的聲音第一次變成最細。求聲音的頻率。' % ms(342),
    r'Two loudspeakers S$_1$ and S$_2$ in phase emit sound of a single frequency. The speed of sound in air is %s. A microphone at N on the perpendicular bisector records a loud sound. S$_2$ is moved slowly backwards, directly away from N along S$_2$N. When S$_2$ has moved 0.090 m, the sound at N becomes softest for the first time. Find the frequency of the sound.' % ms(342),
    r'第一次最細時程差 $=\dfrac{\lambda}{2}=0.090$ m，$\lambda=%s$ m (1M)；$f=\dfrac{342}{%s}=%s$ Hz (1A)' % (sf(lam, 2), sf(lam, 2), sf(f10, 3)),
    r'Softest for the first time when the path difference $=\dfrac{\lambda}{2}=0.090$ m, so $\lambda=%s$ m (1M); $f=\dfrac{342}{%s}=%s$ Hz (1A)' % (sf(lam, 2), sf(lam, 2), sf(f10, 3))))

# I-S11 中
lam, dd = 0.32, 0.96
Q.append(s(2, IN, 2, 3,
    r'兩個同相的揚聲器發出波長為 0.32 m 的聲音。O 點在中垂線上，Z 點的程差為 0.96 m。一名學生由 O 點沿直線走到 Z 點。在 O 和 Z 之間（不包括 O 和 Z），他經過多少個大聲位置和多少個細聲位置？',
    r'Two loudspeakers in phase emit sound of wavelength 0.32 m. O is on the perpendicular bisector, and the path difference at point Z is 0.96 m. A student walks along a straight line from O to Z. Between O and Z (excluding O and Z), how many loud positions and how many soft positions does he pass?',
    r'Z 的程差 $=\dfrac{0.96}{0.32}\lambda=3\lambda$ (1M)；之間的大聲位置：$\lambda,\,2\lambda$，共 2 個；細聲位置：$0.5\lambda,\,1.5\lambda,\,2.5\lambda$，共 3 個 (1A)',
    r'At Z the path difference is $\dfrac{0.96}{0.32}\lambda=3\lambda$ (1M); loud positions in between: $\lambda,\,2\lambda$ (2); soft positions: $0.5\lambda,\,1.5\lambda,\,2.5\lambda$ (3) (1A)'))
assert near(dd / lam, 3)

# I-S12 易
v, f, dd = 344, 40e3, 4.3e-3
lam = v / f
assert near(dd / lam, 0.5)
Q.append(s(1, IN, 2, 3,
    r'兩個同相的超聲波發射器發出 40 kHz 的超聲波，空氣中的聲速為 %s。接收器所在位置的程差為 4.3 mm。接收器錄得的訊號最強還是最弱？試以計算支持你的答案。' % ms(344),
    r'Two ultrasonic transmitters in phase emit 40 kHz ultrasound. The speed of sound in air is %s. At the position of a receiver the path difference is 4.3 mm. Is the signal recorded by the receiver strongest or weakest? Support your answer with calculation.' % ms(344),
    r'$\lambda=\dfrac{344}{40\times10^{3}}=8.6\times10^{-3}$ m $=8.6$ mm (1M)；程差 $=\dfrac{\lambda}{2}$，兩波反相，訊號最弱 (1A)',
    r'$\lambda=\dfrac{344}{40\times10^{3}}=8.6\times10^{-3}$ m $=8.6$ mm (1M); path difference $=\dfrac{\lambda}{2}$, the waves are in antiphase: weakest signal (1A)'))

# I-S13 難
v, dd = 350, 0.70
fl = [n * v / dd for n in range(1, 10) if 300 < n * v / dd < 1400]
fs_ = [(2 * n - 1) * v / (2 * dd) for n in range(1, 10) if 300 < (2 * n - 1) * v / (2 * dd) < 1400]
assert [round(x) for x in fl] == [500, 1000] and [round(x) for x in fs_] == [750, 1250]
Q.append(s(3, IN, 3, 4,
    r'兩個同相的揚聲器發出相同頻率的聲音，U 點與兩個揚聲器的程差為 0.70 m，空氣中的聲速為 %s。把頻率由 300 Hz 慢慢增加至 1400 Hz。求令 U 點聲音最大的所有頻率。' % ms(350),
    r'Two loudspeakers in phase emit sound of the same frequency. The path difference at point U is 0.70 m and the speed of sound in air is %s. The frequency is increased slowly from 300 Hz to 1400 Hz. Find all the frequencies at which the sound at U is loudest.' % ms(350),
    r'最大聲：$0.70=n\lambda=\dfrac{n\times350}{f}$ (1M)；$f=500n$ Hz (1M)；在範圍內的是 500 Hz 和 1000 Hz (1A)',
    r'Loudest: $0.70=n\lambda=\dfrac{n\times350}{f}$ (1M); $f=500n$ Hz (1M); within the range: 500 Hz and 1000 Hz (1A)'))

# =====================================================================
# 可聽範圍與超聲波 SQ（10 題）
# =====================================================================


def tank(L, H='1.20 m'):
    t = LAB[L]
    b = PIC + r'\fill[gray!15] (0,0) rectangle (3.0,1.5); \draw[thick] (0,3.3) -- (0,0) -- (3.0,0) -- (3.0,3.3); \draw (0,1.5) -- (3.0,1.5);'
    b += r'\node at (1.5,0.75) {%s};' % t['water']
    b += r'\draw[thick] (-0.2,3.3) -- (3.2,3.3); \draw[thick,fill=white] (1.1,3.3) rectangle (1.9,3.0); \node[above] at (1.5,3.3) {%s};' % t['sensor']
    b += ray(1.3, 3.0, 1.3, 1.5) + ray(1.7, 1.5, 1.7, 3.0)
    b += dimv(3.6, 0, 3.0, H)
    b += r'\draw[gray] (1.9,3.0) -- (3.8,3.0) (3.0,0) -- (3.8,0);'
    return b + END


# R-SQ1 中：測試可聽上限
v, fu = 343, 16.5e3
lam = v / fu
Q.append(sq(2, RG,
    r'一名學生想找出自己能聽到的最高頻率。她有一個訊號產生器（可讀出頻率）及一個揚聲器。空氣中的聲速為 %s。' % ms(343),
    r'A student wants to find the highest frequency she can hear. She has a signal generator (with frequency display) and a loudspeaker. The speed of sound in air is %s.' % ms(343),
    [P(3, 5, r'描述她應怎樣進行實驗。', r'Describe how she should carry out the experiment.',
       r'把揚聲器接到訊號產生器，由一個可聽到的頻率（例如 5 kHz）開始 (1)；慢慢提高頻率，直至剛剛聽不到聲音，記下該頻率 (1)；重複數次（例如由高頻率往下調至剛好聽到）並取平均 (1)。',
       r'Connect the loudspeaker to the generator and start at an audible frequency (e.g. 5 kHz) (1); slowly increase the frequency until the sound just becomes inaudible and record that frequency (1); repeat several times (e.g. also decreasing from a high frequency until just audible) and take the average (1).', '1+1+1'),
     P(1, 2, r'為甚麼實驗時應保持訊號的振幅（音量）不變，並且不可太細？', r'Why should the amplitude (volume) of the signal be kept constant and not too small?',
       r'若聲音太細，她可能因為聲音不夠響而非頻率太高而聽不到，結果會偏低 (1)。',
       r'If the sound is too quiet, she may fail to hear it because it is not loud enough rather than because the frequency is too high, giving a result that is too low (1).', '1'),
     P(2, 3, r'她找到的最高頻率為 16.5 kHz。求這頻率的聲音在空氣中的波長。', r'She finds the highest frequency to be 16.5 kHz. Find the wavelength of this sound in air.',
       r'$\lambda=\dfrac{343}{16.5\times10^{3}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3)),
       r'$\lambda=\dfrac{343}{16.5\times10^{3}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3)), '1M+1A')]))

# R-SQ2 中：年齡與可聽上限
ages = [10, 20, 30, 40, 50, 60]
fus = ['19.5', '18.0', '16.0', '14.0', '12.0', '10.0']
v = 340
lam12 = v / 12e3
Q.append(sq(2, RG,
    r'下表顯示不同年齡人士一般能聽到的最高頻率。空氣中的聲速為 %s。' % ms(340),
    r'The table shows the typical highest frequency that people of different ages can hear. The speed of sound in air is %s.' % ms(340),
    [P(1, 2, r'描述表中最高可聽頻率與年齡的關係。', r'Describe the relationship between the highest audible frequency and age shown in the table.',
       r'年齡愈大，能聽到的最高頻率愈低（約每 10 年下降 2 kHz）(1)。', r'The older the person, the lower the highest audible frequency (falling by about 2 kHz every 10 years) (1).', '1'),
     P(2, 3, r'某手機鈴聲的頻率為 15 kHz。估計能聽到這鈴聲的人的最大年齡，並解釋你的答案。', r'A mobile phone ringtone has a frequency of 15 kHz. Estimate the greatest age of a person who can hear it, and explain your answer.',
       r'約 35 歲 (1)；15 kHz 介乎 30 歲（16.0 kHz）與 40 歲（14.0 kHz）的最高可聽頻率之間，年紀較大的人最高可聽頻率低於 15 kHz (1)。',
       r'About 35 years (1); 15 kHz lies between the limits at 30 (16.0 kHz) and 40 (14.0 kHz), and older people have limits below 15 kHz (1).', '1+1'),
     P(2, 3, r'求一名 50 歲人士能聽到的聲音在空氣中的最短波長。', r'Find the shortest wavelength in air of sound that a 50-year-old can hear.',
       r'最高頻率 12.0 kHz 對應最短波長 (1M)；$\lambda=\dfrac{340}{12.0\times10^{3}}=%s$ m $=%s$ mm (1A)' % (sci(lam12, 3), sf(lam12 * 1e3, 3)),
       r'The highest frequency 12.0 kHz gives the shortest wavelength (1M); $\lambda=\dfrac{340}{12.0\times10^{3}}=%s$ m $=%s$ mm (1A)' % (sci(lam12, 3), sf(lam12 * 1e3, 3)), '1M+1A')],
    fig_zh=table([('年齡 / 歲', [str(x) for x in ages]), ('最高頻率 / kHz', fus)], hw=2.8, cw=1.1),
    fig_en=table([('age / years', [str(x) for x in ages]), ('highest frequency / kHz', fus)], hw=4.0, cw=1.1)))

# R-SQ3 中：胎兒超聲波掃描
v, f, dep = 1540, 4.0e6, 0.060
lam = v / f
t = 2 * dep / v
Q.append(sq(2, RG,
    r'醫生用超聲波掃描檢查孕婦腹中的胎兒。探頭發出頻率為 4.0 MHz 的超聲波脈衝，超聲波在軟組織中的速率為 %s。' % ms(1540),
    r'A doctor uses an ultrasound scan to examine a fetus. The probe emits pulses of ultrasound of frequency 4.0 MHz. The speed of ultrasound in soft tissue is %s.' % ms(1540),
    [P(2, 3, r'為甚麼檢查胎兒時用超聲波而不用 X 射線？', r'Why is ultrasound rather than X-rays used to examine a fetus?',
       r'X 射線是高能量的電磁波，會損害胎兒的細胞 (1)；超聲波是聲波，在醫學使用的強度下對胎兒安全 (1)。',
       r'X-rays are high-energy electromagnetic waves that can damage the cells of the fetus (1); ultrasound is a sound wave and is safe for the fetus at the intensities used (1).', '1+1'),
     P(2, 3, r'求超聲波在軟組織中的波長。', r'Find the wavelength of the ultrasound in soft tissue.',
       r'$\lambda=\dfrac{1540}{4.0\times10^{6}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3)),
       r'$\lambda=\dfrac{1540}{4.0\times10^{6}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3)), '1M+1A'),
     P(2, 3, r'胎兒頭部的表面在探頭下 6.0 cm。發出脈衝後多久收到由該表面反射的回聲？', r'The surface of the fetus’s head is 6.0 cm below the probe. How long after a pulse is emitted is the echo from this surface received?',
       r'$t=\dfrac{2\times0.060}{1540}$ (1M) $=%s$ s (1A)' % sci(t, 3), r'$t=\dfrac{2\times0.060}{1540}$ (1M) $=%s$ s (1A)' % sci(t, 3), '1M+1A')]))

# R-SQ4 中：示波器讀超聲波
cyc, tbv, v = 3, 5e-6, 342
T = 10 / cyc * tbv
f = 1 / T
lam = v / f
assert near(f, 60e3)
Q.append(sq(2, RG,
    r'一個接收器收到某發射器發出的聲波，並把訊號顯示在示波器上，波形如下圖所示，時基為 5 $\mu$s/div。空氣中的聲速為 %s。' % ms(342),
    r'A receiver picks up sound from a transmitter and displays the signal on a CRO. The trace is shown below; the time base is 5 $\mu$s/div. The speed of sound in air is %s.' % ms(342),
    [P(2, 3, r'求聲波的頻率。', r'Find the frequency of the sound.',
       r'一個周期佔 $\dfrac{10}{3}$ 格，$T=\dfrac{10}{3}\times5=%s\ \mu$s (1M)；$f=\dfrac{1}{T}=6.0\times10^{4}$ Hz $=60$ kHz (1A)' % sf(T * 1e6, 3),
       r'One period covers $\dfrac{10}{3}$ divisions, $T=\dfrac{10}{3}\times5=%s\ \mu$s (1M); $f=\dfrac{1}{T}=6.0\times10^{4}$ Hz $=60$ kHz (1A)' % sf(T * 1e6, 3), '1M+1A'),
     P(1, 2, r'人能否聽到這聲波？解釋你的答案。', r'Can a person hear this sound? Explain your answer.',
       r'不能，60 kHz 高於 20 kHz，是超聲波 (1)。', r'No; 60 kHz is above 20 kHz, so it is ultrasound (1).', '1'),
     P(2, 3, r'求聲波在空氣中的波長。', r'Find the wavelength of the sound in air.',
       r'$\lambda=\dfrac{342}{60\times10^{3}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3)),
       r'$\lambda=\dfrac{342}{60\times10^{3}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3)), '1M+1A')],
    **figs(cro, 3, amp=2.2, tb=r'5 $\mu$s/div')))

# R-SQ5 難：探魚器
v, f, te, tf = 1500, 200e3, 0.064, 0.040
dep = v * te / 2
dfish = v * tf / 2
lam = v / f
Q.append(sq(3, RG,
    r'一艘漁船的探魚器垂直向下發出頻率為 200 kHz 的超聲波脈衝，並接收回聲（見下圖，不按比例）。由海床反射的回聲在發出脈衝後 0.064 s 收到。海水中的聲速為 %s。' % ms(1500),
    r'The fish finder of a fishing boat emits pulses of ultrasound of frequency 200 kHz vertically downwards and receives the echoes (see the figure, not to scale). The echo from the sea bed is received 0.064 s after a pulse is emitted. The speed of sound in sea water is %s.' % ms(1500),
    [P(2, 3, r'求海水的深度 $d$。', r'Find the depth $d$ of the sea water.',
       r'$d=\dfrac{vt}{2}=\dfrac{1500\times0.064}{2}$ (1M) $=%s$ m (1A)' % sf(dep, 2),
       r'$d=\dfrac{vt}{2}=\dfrac{1500\times0.064}{2}$ (1M) $=%s$ m (1A)' % sf(dep, 2), '1M+1A'),
     P(2, 3, r'某次除了海床的回聲外，在發出脈衝後 0.040 s 也收到一個較弱的回聲。解釋這回聲的來源，並求它來自海面下多深的位置。',
       r'On one occasion, besides the echo from the sea bed, a weaker echo is also received 0.040 s after the pulse is emitted. Explain the origin of this echo and find how deep below the surface it comes from.',
       r'回聲來自船下方的魚群（或其他物體），因為它比海床淺 (1)；深度 $=\dfrac{1500\times0.040}{2}=%s$ m (1)。' % sf(dfish, 2),
       r'The echo comes from a shoal of fish (or another object) below the boat, shallower than the sea bed (1); depth $=\dfrac{1500\times0.040}{2}=%s$ m (1).' % sf(dfish, 2), '1+1'),
     P(3, 4, r'求超聲波在海水中的波長，並解釋為甚麼探魚器要用這樣高的頻率。', r'Find the wavelength of the ultrasound in sea water, and explain why the fish finder uses such a high frequency.',
       r'$\lambda=\dfrac{1500}{200\times10^{3}}=7.5\times10^{-3}$ m $=7.5$ mm (1)；波長短，細小的物體（例如小魚）也能把超聲波有效反射 (1)；波長短，衍射少，聲束集中，可準確知道物體的位置 (1)。',
       r'$\lambda=\dfrac{1500}{200\times10^{3}}=7.5\times10^{-3}$ m $=7.5$ mm (1); the short wavelength allows small objects (e.g. small fish) to reflect the ultrasound effectively (1); the short wavelength means little diffraction, so the beam is narrow and the position of the object is known accurately (1).', '1+1+1')],
    **figs(sonar, '$d$')))
assert sf(dep, 2) == '48' and sf(dfish, 2) == '30'

# R-SQ6 易：超聲波清洗器
v, f = 1480, 40e3
lam = v / f
Q.append(sq(1, RG,
    r'一部超聲波清洗器向水發出頻率為 40 kHz 的超聲波，用來清洗首飾。水中的聲速為 %s。' % ms(1480),
    r'An ultrasonic cleaner sends ultrasound of frequency 40 kHz into water to clean jewellery. The speed of sound in water is %s.' % ms(1480),
    [P(2, 3, r'求超聲波在水中的波長。', r'Find the wavelength of the ultrasound in water.',
       r'$\lambda=\dfrac{1480}{40\times10^{3}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3)),
       r'$\lambda=\dfrac{1480}{40\times10^{3}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3)), '1M+1A'),
     P(1, 2, r'為甚麼使用者聽不到清洗器發出的超聲波？', r'Why can the user not hear the ultrasound from the cleaner?',
       r'40 kHz 高於人耳可聽範圍的上限 20 kHz (1)。', r'40 kHz is above the upper limit of human hearing, 20 kHz (1).', '1'),
     P(1, 2, r'簡單解釋清洗器怎樣把首飾上的污垢清除。', r'Briefly explain how the cleaner removes dirt from the jewellery.',
       r'超聲波令水及首飾表面以很高頻率急速振動，把附在表面的污垢震脫 (1)。', r'The ultrasound makes the water and the surface vibrate rapidly at a very high frequency, shaking the dirt off (1).', '1')]))

# R-SQ7 中：高頻鈴聲
v, f = 348, 17.4e3
lam = v / f
Q.append(sq(2, RG,
    r'某些手機鈴聲的頻率為 17.4 kHz，很多青少年聽得到，但大部分中年人聽不到。空氣中的聲速為 %s。' % ms(348),
    r'Some mobile phone ringtones have a frequency of 17.4 kHz. Many teenagers can hear them but most middle-aged adults cannot. The speed of sound in air is %s.' % ms(348),
    [P(2, 3, r'求這鈴聲在空氣中的波長。', r'Find the wavelength of this ringtone in air.',
       r'$\lambda=\dfrac{348}{17.4\times10^{3}}$ (1M) $=0.020$ m $=20$ mm (1A)', r'$\lambda=\dfrac{348}{17.4\times10^{3}}$ (1M) $=0.020$ m $=20$ mm (1A)', '1M+1A'),
     P(1, 2, r'解釋為甚麼青少年聽得到這鈴聲，但大部分中年人聽不到。', r'Explain why teenagers can hear this ringtone but most middle-aged adults cannot.',
       r'人能聽到的最高頻率隨年齡增加而下降；中年人的上限一般低於 17.4 kHz，青少年的則高於 17.4 kHz (1)。',
       r'The highest audible frequency decreases with age; for middle-aged adults it is usually below 17.4 kHz, while for teenagers it is above (1).', '1'),
     P(2, 3, r'若把鈴聲頻率提高至 22 kHz，青少年能否聽到？解釋你的答案。', r'If the frequency of the ringtone is raised to 22 kHz, can teenagers hear it? Explain your answer.',
       r'不能 (1)；22 kHz 高於人耳可聽範圍的上限 20 kHz，屬超聲波 (1)。', r'No (1); 22 kHz is above the upper limit of human hearing (20 kHz): it is ultrasound (1).', '1+1')]))
assert near(lam, 0.02)

# R-SQ8 難：蝙蝠
v, f, dI, tp = 342, 45e3, 1.71, 5e-3
lam = v / f
te = 2 * dI / v
dmax = v * tp / 2
Q.append(sq(3, RG,
    r'一隻蝙蝠發出頻率為 45 kHz 的超聲波脈衝，並利用回聲找出昆蟲的位置。空氣中的聲速為 %s。假設在聲波傳播期間蝙蝠和昆蟲都不動。' % ms(342),
    r'A bat emits pulses of ultrasound of frequency 45 kHz and uses the echoes to locate insects. The speed of sound in air is %s. Assume that the bat and the insect do not move while the sound travels.' % ms(342),
    [P(1, 2, r'求超聲波在空氣中的波長。', r'Find the wavelength of the ultrasound in air.',
       r'$\lambda=\dfrac{342}{45\times10^{3}}=%s$ m $=%s$ mm (1)' % (sci(lam, 3), sf(lam * 1e3, 3)),
       r'$\lambda=\dfrac{342}{45\times10^{3}}=%s$ m $=%s$ mm (1)' % (sci(lam, 3), sf(lam * 1e3, 3)), '1'),
     P(1, 2, r'為甚麼蝙蝠用超聲波而不用可聽聲來探測細小的昆蟲？', r'Why does the bat use ultrasound rather than audible sound to detect small insects?',
       r'超聲波波長短（只有數 mm），細小的昆蟲也能把它有效反射；可聽聲波長較長，小昆蟲不能有效反射 (1)。',
       r'Ultrasound has a short wavelength (a few mm), so small insects can reflect it effectively; audible sound has longer wavelengths and is not reflected well by small insects (1).', '1'),
     P(2, 3, r'昆蟲與蝙蝠相距 1.71 m。蝙蝠發出脈衝後多久收到回聲？', r'An insect is 1.71 m from the bat. How long after emitting a pulse does the bat receive the echo?',
       r'$t=\dfrac{2\times1.71}{342}$ (1M) $=0.0100$ s (1A)', r'$t=\dfrac{2\times1.71}{342}$ (1M) $=0.0100$ s (1A)', '1M+1A'),
     P(2, 3, r'蝙蝠逼近昆蟲時，每 5.0 ms 便發出一個脈衝。若每個回聲都要在下一個脈衝發出前返回，昆蟲與蝙蝠的距離最多是多少？',
       r'When closing in on an insect, the bat emits a pulse every 5.0 ms. If each echo must return before the next pulse is emitted, what is the maximum distance between the insect and the bat?',
       r'來回距離 $\le342\times5.0\times10^{-3}=1.71$ m (1M)；距離 $\le%s$ m (1A)' % sf(dmax, 3),
       r'Round trip $\le342\times5.0\times10^{-3}=1.71$ m (1M); distance $\le%s$ m (1A)' % sf(dmax, 3), '1M+1A')]))
assert near(te, 0.01)

# R-SQ9 易：頻率數線
v = 340
fR = 40e3
lamR = v / fR
Q.append(sq(1, RG,
    r'下圖的頻率數線（對數刻度）標示了四個聲音 P、Q、R、S 的頻率：P 為 15 Hz，Q 為 2 kHz，R 為 40 kHz，S 為 500 kHz。空氣中的聲速為 %s。' % ms(340),
    r'The frequency scale below (logarithmic) marks the frequencies of four sounds P, Q, R and S: P is 15 Hz, Q is 2 kHz, R is 40 kHz and S is 500 kHz. The speed of sound in air is %s.' % ms(340),
    [P(2, 3, r'哪些是超聲波？哪一個是人耳能聽到的？', r'Which of them are ultrasound? Which one can be heard by the human ear?',
       r'超聲波：R 和 S（高於 20 kHz）(1)；能聽到：Q（介乎 20 Hz 至 20 kHz）(1)。', r'Ultrasound: R and S (above 20 kHz) (1); audible: Q (between 20 Hz and 20 kHz) (1).', '1+1'),
     P(2, 3, r'求 R 在空氣中的波長。', r'Find the wavelength of R in air.',
       r'$\lambda=\dfrac{340}{40\times10^{3}}$ (1M) $=8.5\times10^{-3}$ m $=8.5$ mm (1A)', r'$\lambda=\dfrac{340}{40\times10^{3}}$ (1M) $=8.5\times10^{-3}$ m $=8.5$ mm (1A)', '1M+1A'),
     P(1, 2, r'一名學生說：「R 的頻率比 Q 高，所以 R 在空氣中傳播得較快。」評論這說法。', r'A student says, "R has a higher frequency than Q, so R travels faster in air." Comment on this statement.',
       r'說法錯誤：聲速由介質決定，在同一空氣中 R 和 Q 的速率相同，R 只是波長較短 (1)。', r'Wrong: the speed of sound depends on the medium; in the same air R and Q travel at the same speed, R just has a shorter wavelength (1).', '1')],
    **figs(fline, [(15, 'P'), (2e3, 'Q'), (4e4, 'R'), (5e5, 'S')])))
assert near(lamR, 8.5e-3)

# R-SQ10 中：水缸水位感應器
v, f, t_, Hs = 345, 50e3, 4.0e-3, 1.20
lam = v / f
dsurf = v * t_ / 2
depth = Hs - dsurf
Q.append(sq(2, RG,
    r'一個超聲波感應器裝在水缸頂部，垂直向下發出頻率為 50 kHz 的超聲波脈衝，並接收由水面反射的回聲（見下圖，不按比例）。感應器與缸底相距 1.20 m。空氣中的聲速為 %s。' % ms(345),
    r'An ultrasonic sensor is fitted at the top of a water tank. It emits pulses of ultrasound of frequency 50 kHz vertically downwards and receives the echoes from the water surface (see the figure, not to scale). The sensor is 1.20 m above the bottom of the tank. The speed of sound in air is %s.' % ms(345),
    [P(1, 2, r'求超聲波在空氣中的波長。', r'Find the wavelength of the ultrasound in air.',
       r'$\lambda=\dfrac{345}{50\times10^{3}}=%s$ m $=%s$ mm (1)' % (sci(lam, 2), sf(lam * 1e3, 2)),
       r'$\lambda=\dfrac{345}{50\times10^{3}}=%s$ m $=%s$ mm (1)' % (sci(lam, 2), sf(lam * 1e3, 2)), '1'),
     P(3, 4, r'某次發出脈衝後 4.0 ms 收到回聲。求缸內水的深度。', r'On one occasion the echo is received 4.0 ms after the pulse is emitted. Find the depth of water in the tank.',
       r'感應器至水面 $=\dfrac{345\times4.0\times10^{-3}}{2}$ (1M) $=%s$ m (1A)；水深 $=1.20-%s=%s$ m (1A)' % (sf(dsurf, 2), sf(dsurf, 2), sf(depth, 2)),
       r'Sensor to surface $=\dfrac{345\times4.0\times10^{-3}}{2}$ (1M) $=%s$ m (1A); water depth $=1.20-%s=%s$ m (1A)' % (sf(dsurf, 2), sf(dsurf, 2), sf(depth, 2)), '1M+2A'),
     P(1, 2, r'若氣溫上升（空氣中的聲速增加），但感應器仍以 %s 計算，所量得的水深會偏高還是偏低？' % ms(345),
       r'If the air temperature rises (so the speed of sound increases) but the sensor still calculates with %s, will the measured water depth be too high or too low?' % ms(345),
       r'聲速增加，同一距離的回聲時間較短，計算出的感應器至水面距離偏小，所以水深偏高 (1)。',
       r'With a higher speed the echo time for the same distance is shorter, so the calculated sensor-to-surface distance is too small and the water depth is too high (1).', '1')],
    **figs(tank)))
assert sf(dsurf, 2) == '0.69' and sf(depth, 2) == '0.51'

# =====================================================================
# 可聽範圍與超聲波 S（7 題）
# =====================================================================
# R-S1 易
v, f = 345, 30e3
lam = v / f
Q.append(s(1, RG, 2, 3,
    r'一個泊車感應器在空氣中發出頻率為 30 kHz 的超聲波。空氣中的聲速為 %s。求超聲波的波長。' % ms(345),
    r'A parking sensor emits ultrasound of frequency 30 kHz in air. The speed of sound in air is %s. Find the wavelength of the ultrasound.' % ms(345),
    r'$\lambda=\dfrac{v}{f}=\dfrac{345}{30\times10^{3}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3)),
    r'$\lambda=\dfrac{v}{f}=\dfrac{345}{30\times10^{3}}$ (1M) $=%s$ m $=%s$ mm (1A)' % (sci(lam, 3), sf(lam * 1e3, 3))))

# R-S2 中
v, lam = 1540, 1.5e-3
f = v / lam
Q.append(s(2, RG, 2, 3,
    r'某聲波在軟組織中的波長為 1.5 mm，速率為 %s。求它的頻率，並指出它是否超聲波。' % ms(1540),
    r'A sound wave in soft tissue has a wavelength of 1.5 mm and a speed of %s. Find its frequency and state whether it is ultrasound.' % ms(1540),
    r'$f=\dfrac{1540}{1.5\times10^{-3}}$ (1M) $=%s$ Hz，遠高於 20 kHz，是超聲波 (1A)' % sci(f, 3),
    r'$f=\dfrac{1540}{1.5\times10^{-3}}$ (1M) $=%s$ Hz, far above 20 kHz: ultrasound (1A)' % sci(f, 3)))

# R-S3 中
v = 340
lmax, lmin = v / 20, v / 20e3
Q.append(s(2, RG, 2, 3,
    r'人耳的可聽範圍為 20 Hz 至 20 kHz，空氣中的聲速為 %s。求人耳能聽到的聲音在空氣中的波長範圍。' % ms(340),
    r'The audible range of the human ear is 20 Hz to 20 kHz and the speed of sound in air is %s. Find the range of wavelengths in air of the sounds that the human ear can hear.' % ms(340),
    r'最長：$\dfrac{340}{20}=17$ m；最短：$\dfrac{340}{20\times10^{3}}=0.017$ m (1M)；範圍為 0.017 m（17 mm）至 17 m (1A)',
    r'Longest: $\dfrac{340}{20}=17$ m; shortest: $\dfrac{340}{20\times10^{3}}=0.017$ m (1M); the range is 0.017 m (17 mm) to 17 m (1A)'))
assert near(lmax, 17) and near(lmin, 0.017)

# R-S4 易
ndiv, tbv = 4, 5e-6
T = ndiv * tbv
f = 1 / T
assert near(f, 50e3)
Q.append(s(1, RG, 2, 3,
    r'示波器的時基設定為 5 $\mu$s/div，屏幕上某聲波訊號的一個完整周期佔 4 格。求聲波的頻率，並指出人耳能否聽到它。',
    r'The time base of a CRO is set at 5 $\mu$s/div. One complete cycle of a sound signal on the screen covers 4 divisions. Find the frequency of the sound and state whether the human ear can hear it.',
    r'$T=4\times5=20\ \mu$s，$f=\dfrac{1}{20\times10^{-6}}$ (1M) $=5.0\times10^{4}$ Hz $=50$ kHz，高於 20 kHz，聽不到（超聲波）(1A)',
    r'$T=4\times5=20\ \mu$s, $f=\dfrac{1}{20\times10^{-6}}$ (1M) $=5.0\times10^{4}$ Hz $=50$ kHz, above 20 kHz: cannot be heard (ultrasound) (1A)'))

# R-S5 易
f, vw, va = 40e3, 1500, 340
lw, la = vw / f, va / f
Q.append(s(1, RG, 2, 3,
    r'頻率為 40 kHz 的超聲波分別在水中（聲速 %s）和空氣中（聲速 %s）傳播。求它在水中和空氣中的波長。' % (ms(1500), ms(340)),
    r'Ultrasound of frequency 40 kHz travels in water (speed %s) and in air (speed %s). Find its wavelength in water and in air.' % (ms(1500), ms(340)),
    r'水中：$\lambda=\dfrac{1500}{40\times10^{3}}=%s$ m (1A)；空氣中：$\lambda=\dfrac{340}{40\times10^{3}}=%s$ m (1A)' % (sci(lw, 3), sci(la, 2)),
    r'In water: $\lambda=\dfrac{1500}{40\times10^{3}}=%s$ m (1A); in air: $\lambda=\dfrac{340}{40\times10^{3}}=%s$ m (1A)' % (sci(lw, 3), sci(la, 2))))

# R-S6 中
v, f, te = 1520, 50e3, 0.30
dep = v * te / 2
lam = v / f
Q.append(s(2, RG, 3, 4,
    r'一艘船的聲納向海床發出頻率為 50 kHz 的超聲波脈衝，0.30 s 後收到回聲。海水中的聲速為 %s。求 (i) 海水的深度；(ii) 超聲波在海水中的波長。' % ms(1520),
    r'The sonar of a ship sends a pulse of 50 kHz ultrasound towards the sea bed and receives the echo 0.30 s later. The speed of sound in sea water is %s. Find (i) the depth of the sea water; (ii) the wavelength of the ultrasound in sea water.' % ms(1520),
    r'(i) $d=\dfrac{1520\times0.30}{2}$ (1M) $=%s$ m (1A)；(ii) $\lambda=\dfrac{1520}{50\times10^{3}}=%s$ m（$%s$ mm）(1A)' % (sf(dep, 3), sf(lam, 3), sf(lam * 1e3, 3)),
    r'(i) $d=\dfrac{1520\times0.30}{2}$ (1M) $=%s$ m (1A); (ii) $\lambda=\dfrac{1520}{50\times10^{3}}=%s$ m ($%s$ mm) (1A)' % (sf(dep, 3), sf(lam, 3), sf(lam * 1e3, 3))))

# R-S7 難
v, dmin = 1580, 0.80e-3
fmin = v / dmin
choices = [1.5e6, 2.5e6, 5.0e6]
best = min(c for c in choices if c >= fmin)
assert best == 2.5e6
Q.append(s(3, RG, 3, 4,
    r'超聲波在肌肉組織中的速率為 %s。要分辨大小為 0.80 mm 的結構，超聲波在組織中的波長不可大於 0.80 mm。探頭可選用 1.5 MHz、2.5 MHz 或 5.0 MHz。若要在可行的頻率中選用最低的一個（頻率較低的超聲波可穿透得較深），應選哪一個？試以計算支持你的答案。' % ms(1580),
    r'The speed of ultrasound in muscle tissue is %s. To resolve a structure 0.80 mm in size, the wavelength in the tissue must not exceed 0.80 mm. The probe can operate at 1.5 MHz, 2.5 MHz or 5.0 MHz. If the lowest workable frequency is to be chosen (lower-frequency ultrasound penetrates deeper), which one should be chosen? Support your answer with calculation.' % ms(1580),
    r'所需最低頻率 $f=\dfrac{1580}{0.80\times10^{-3}}$ (1M) $=%s$ Hz $\approx%s$ MHz (1A)；1.5 MHz 的波長太長，所以選 2.5 MHz (1A)。' % (sci(fmin, 3), sf(fmin / 1e6, 3)),
    r'Minimum frequency $f=\dfrac{1580}{0.80\times10^{-3}}$ (1M) $=%s$ Hz $\approx%s$ MHz (1A); 1.5 MHz gives too long a wavelength, so choose 2.5 MHz (1A).' % (sci(fmin, 3), sf(fmin / 1e6, 3))))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    k = Counter((q['topic'], q['kind']) for q in Q)
    assert k == Counter({('interf', 'MC'): 33, ('interf', 'SQ'): 20, ('interf', 'S'): 13,
                         ('range', 'MC'): 17, ('range', 'SQ'): 10, ('range', 'S'): 7}), k
    for q in Q:
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], m)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = ' '.join(str(v) for v in q.values())
        assert '上題' not in txt
    d = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    return d, a


_selfcheck()
