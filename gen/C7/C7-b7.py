# C7 新題：批次 C7-b7（示波器讀數、聲波的干涉、聲速與回聲）— 綜合題及難題：實驗設計、數據分析、逆向推算
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次未用溫度計／燈泡）

TOPICS = {'cro': {'zh': '示波器讀數', 'en': 'Reading a CRO'},
          'interf': {'zh': '聲波的干涉', 'en': 'Interference of sound'},
          'echo': {'zh': '聲速與回聲', 'en': 'Speed of sound and echoes'}}
T = 'cro'
V = 340.0
VS = r'空氣中聲速 $=340$ m s$^{-1}$'
VSE = r'speed of sound in air $=340$ m s$^{-1}$'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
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
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def arr(x1, y1, x2, y2, opt='thick'):
    """箭咀在線中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt,fill=white] {%s};'
            % (x1, y, x2, y, pos, lab))


def dimv(x, y1, y2, lab, pos='left'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, pos, lab))


def cro(L, traces=(), tb=None, yg=None, u=0.5, labels=(), note=None):
    """示波器屏幕：10 格 × 8 格（正方形格）。
    traces: dict(k='sin', p=周期(格), a=振幅(格), ph=相位(度), x0, x1, st=樣式)；
            dict(k='sq', p, a)；dict(k='pulse', at=[(位置格, 高度格)], w=寬度格)。
    labels: [(x格, y格, 文字)]。"""
    W, H = 10 * u, 8 * u
    b = PIC
    b += r'\draw[gray!50,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (-H / 2, u, W, H / 2)
    b += r'\draw[gray!70!black,line width=0.45pt] (0,0) -- (%.3f,0) (%.3f,%.3f) -- (%.3f,%.3f);' % (W, W / 2, -H / 2, W / 2, H / 2)
    for i in range(51):
        b += r'\draw[gray!70!black,line width=0.35pt] (%.3f,-0.05) -- (%.3f,0.05);' % (i * u / 5, i * u / 5)
    for i in range(41):
        b += r'\draw[gray!70!black,line width=0.35pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (W / 2 - 0.05, -H / 2 + i * u / 5, W / 2 + 0.05, -H / 2 + i * u / 5)
    b += r'\begin{scope}\clip (0,%.3f) rectangle (%.3f,%.3f);' % (-H / 2, W, H / 2)
    for t in traces:
        st = t.get('st', 'line width=1.1pt')
        x0, x1 = t.get('x0', 0), t.get('x1', 10)
        if t['k'] == 'sin':
            b += (r'\draw[%s,domain=%.3f:%.3f,samples=241,variable=\t] plot ({\t*%.3f},{%.4f*sin(360*\t/%.5f+%.2f)});'
                  % (st, x0, x1, u, t['a'] * u, t['p'], t.get('ph', 0)))
        elif t['k'] == 'sq':
            p, a = t['p'], t['a']
            pts, x, hi = [], x0, True
            pts.append((x0, a))
            while x < x1 - 1e-9:
                xn = min(x + p / 2, x1)
                y = a if hi else -a
                pts.append((xn, y))
                if xn < x1 - 1e-9:
                    pts.append((xn, -y))
                hi = not hi
                x = xn
            b += r'\draw[%s] ' % st + ' -- '.join('(%.3f,%.3f)' % (px * u, py * u) for px, py in pts) + ';'
        elif t['k'] == 'pulse':
            w = t.get('w', 0.18)
            expr = '+'.join('%.3f*exp(-((\\t-%.3f)/%.3f)^2)' % (h * u, xx, w) for xx, h in t['at'])
            b += r'\draw[%s,domain=0:10,samples=601,variable=\t] plot ({\t*%.3f},{%s});' % (st, u, expr)
    b += r'\end{scope}'
    b += r'\draw[line width=0.9pt] (0,%.3f) rectangle (%.3f,%.3f);' % (-H / 2, W, H / 2)
    for x, y, s in labels:
        b += r'\node[fill=white,inner sep=1.2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x * u, y * u, s)
    txt = []
    if tb:
        txt.append(('時基：%s' if L == 'zh' else 'time base: %s') % tb)
    if yg:
        txt.append(('Y 增益：%s' if L == 'zh' else 'Y-gain: %s') % yg)
    if txt:
        b += r'\node[below,font=\footnotesize] at (%.3f,%.3f) {%s};' % (W / 2, -H / 2 - 0.08, r'\quad '.join(txt))
    if note:
        b += r'\node[below,font=\footnotesize] at (%.3f,%.3f) {%s};' % (W / 2, -H / 2 - (0.5 if txt else 0.08), note)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tabfig(L, rows, first_w=None):
    """rows: [(標題中, 標題英, [值...]), ...]，每列一行。"""
    n = len(rows[0][2])
    s = r'{\renewcommand{\arraystretch}{1.35}\begin{tabular}{|c|' + 'c|' * n + r'}\hline '
    for zh, en, vals in rows:
        s += (zh if L == 'zh' else en) + ' & ' + ' & '.join(vals) + r' \\\hline '
    s += r'\end{tabular}}'
    return PIC + r'\node at (0,0) {%s};' % s + END


def speaker(x, y, face='right', lab=None, lpos='left'):
    """揚聲器（盒 + 紙盆）。"""
    s = 1 if face == 'right' else -1
    b = r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - s * 0.28, y - 0.17, x, y + 0.17)
    b += r'\draw[thick,fill=gray!25] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
        x, y - 0.17, x + s * 0.26, y - 0.36, x + s * 0.26, y + 0.36, x, y + 0.17)
    if lab:
        if lpos in ('left', 'right'):
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (lpos, x - s * 0.28, y, lab)
        else:
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (lpos, x, y + (0.36 if lpos == 'above' else -0.36), lab)
    return b


SPK = {'zh': {'spk': '揚聲器', 'gen': '訊號產生器', 'mic': '咪高峰', 'top': '頂視圖（不按比例）', 'wall': '牆', 'cliff': '懸崖'},
       'en': {'spk': 'loudspeaker', 'gen': 'signal generator', 'mic': 'microphone', 'top': 'top view (not to scale)', 'wall': 'wall', 'cliff': 'cliff'}}


def spkfig(L, a=None, D=None, s=0.85, xl=6.0, P=None, XY=True, O=True, pts=(), d1=None, d2=None, cap=True):
    """兩個揚聲器（頂視）。P=(標籤, y)；pts=[(標籤, y)] 只畫點；d1、d2 為 S1P、S2P 的標籤。"""
    t = SPK[L]
    b = PIC
    if a:
        b += speaker(0, s, lab='S$_1$', lpos='above') + speaker(0, -s, lab='S$_2$', lpos='below')
        b += r'\draw[gray] (-0.32,%.3f) -- (-1.05,%.3f) (-0.32,%.3f) -- (-1.05,%.3f);' % (s, s, -s, -s)
        b += dimv(-0.95, -s, s, a, 'left')
    else:
        b += speaker(0, s, lab='S$_1$') + speaker(0, -s, lab='S$_2$')
    if XY:
        b += r'\draw[dashed] (%.3f,-2.1) -- (%.3f,2.1); \node[above] at (%.3f,2.1) {X}; \node[below] at (%.3f,-2.1) {Y};' % (xl, xl, xl, xl)
    if O:
        b += r'\draw[densely dotted,gray] (0.26,0) -- (%.3f,0); \fill (%.3f,0) circle (1.6pt); \node[right,inner sep=3pt] at (%.3f,0) {O};' % (xl, xl, xl)
    if P:
        lab, py = P
        b += r'\draw (0.26,%.3f) -- (%.3f,%.3f) node[pos=0.55,sloped,above,inner sep=1.5pt] {%s};' % (s, xl, py, d1 or '')
        b += r'\draw (0.26,%.3f) -- (%.3f,%.3f) node[pos=0.55,sloped,below,inner sep=1.5pt] {%s};' % (-s, xl, py, d2 or '')
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (xl, py, xl, py, lab)
    for lab, py in pts:
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (xl, py, xl, py, lab)
    if D:
        b += r'\draw[gray] (0,-1.7) -- (0,-2.95) (%.3f,-2.55) -- (%.3f,-2.95);' % (xl, xl)
        b += dimh(0, xl, -2.85, D)
    if cap:
        b += r'\node[below,font=\footnotesize] at (%.3f,%.3f) {%s};' % (xl / 2, -3.15 if D else -2.4, t['top'])
    return b + END


def graph(L, xs, ys, xlab, ylab, xmax, ymax, xst, yst, c=0.5, line=None, curve=None, pts=True, xfmt='%g', yfmt='%g', minor=2):
    """方格紙線圖：每個主格 xst（x）、yst（y），主格邊長 c cm（正方形）。line=(x0,y0,x1,y1)；curve=TikZ 表達式（\\x 單位為物理值）。"""
    nx, ny = int(round(xmax / xst)), int(round(ymax / yst))
    W, H = nx * c, ny * c
    b = PIC
    b += r'\draw[gray!30,line width=0.2pt] (0,0) grid[step=%.4f] (%.3f,%.3f);' % (c / minor, W, H)
    b += r'\draw[gray!60,line width=0.35pt] (0,0) grid[step=%.4f] (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[below left,inner sep=2pt,yshift=-12pt] {%s};' % (W + 0.4, xlab)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (H + 0.4, ylab)
    for i in range(nx + 1):
        if i % 2 == 0 or nx <= 8:
            b += r'\node[below,font=\footnotesize,inner sep=2pt] at (%.3f,0) {%s};' % (i * c, xfmt % (i * xst))
    for j in range(1, ny + 1):
        if j % 2 == 0 or ny <= 8:
            b += r'\node[left,font=\footnotesize,inner sep=2pt] at (0,%.3f) {%s};' % (j * c, yfmt % (j * yst))
    sx, sy = c / xst, c / yst
    if curve:
        b += r'\draw[thick,domain=0:%.4f,samples=241,variable=\x] plot ({\x*%.5f},{(%s)*%.5f});' % (xmax, sx, curve, sy)
    if line:
        x0, y0, x1, y1 = line
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0 * sx, y0 * sy, x1 * sx, y1 * sy)
    if pts:
        for x, y in zip(xs, ys):
            X, Y = x * sx, y * sy
            b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- ++(0.1,0.1) (%.3f,%.3f) -- ++(0.1,-0.1);' % (X - 0.05, Y - 0.05, X - 0.05, Y + 0.05)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en}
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
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 示波器讀數 cro：MC 17、SQ 10、S 7
# =====================================================================
T = 'cro'

# M1 易：由圖讀頻率（0.2 ms/div）
p, tbv = 2.5, 0.2e-3
Tp = p * tbv
f = 1 / Tp
Q.append(mc(1,
    r'一個訊號產生器接到示波器，屏幕上的波形如下圖所示。該訊號的頻率是多少？',
    r'A signal generator is connected to a CRO. The trace on the screen is shown below. What is the frequency of the signal?',
    sf(f, 2) + ' Hz', [sf(2 * f, 2) + ' Hz', sf(1 / tbv, 2) + ' Hz', sf(1 / (p * 1e-3), 2) + ' Hz'], 'A',
    r'一個完整波佔 2.5 格：$T=2.5\times0.2=0.5$ ms，$f=\dfrac{1}{T}=%s$ Hz。B：把半個波（1.25 格）當作周期；C：以 1 格（0.2 ms）當作周期；D：漏乘時基，把 2.5 格當作 2.5 ms。' % sf(f, 2),
    r'One complete wave occupies 2.5 div: $T=2.5\times0.2=0.5$ ms, $f=\dfrac{1}{T}=%s$ Hz. B: half a wave (1.25 div) taken as the period; C: 1 div (0.2 ms) taken as the period; D: the time base is ignored and 2.5 div is taken as 2.5 ms.' % sf(f, 2),
    **figs(cro, [dict(k='sin', p=2.5, a=2)], tb='0.2 ms/div', yg='1 V/div')))
assert sf(f, 2) == '2000'

# M2 易：由圖讀峰值電壓（0.5 V/div）
a, yg = 2.5, 0.5
Q.append(mc(1,
    r'一個交流訊號輸入示波器，屏幕上的波形如下圖所示。該訊號的峰值電壓是多少？',
    r'An a.c. signal is fed into a CRO. The trace on the screen is shown below. What is the peak voltage of the signal?',
    sf(a * yg, 3) + ' V', [sf(2 * a * yg, 2) + ' V', sf(a / yg, 2) + ' V', sf(a * yg / 2, 3) + ' V'], 'C',
    r'波峰在中線上方 2.5 格：峰值電壓 $=2.5\times0.5=%s$ V。A：讀了波峰至波谷（5 格）；B：把格數除以 Y 增益；D：把峰值再除以 2。' % sf(a * yg, 3),
    r'The crest is 2.5 div above the centre line: peak voltage $=2.5\times0.5=%s$ V. A: the crest-to-trough height (5 div) is used; B: the number of divisions is divided by the Y-gain; D: the peak value is halved again.' % sf(a * yg, 3),
    **figs(cro, [dict(k='sin', p=4, a=2.5)], tb='1 ms/div', yg='0.5 V/div')))

# M3 易：判斷調校
Q.append(mc(1,
    r'一名學生把一個訊號輸入示波器，發現波形太高，波峰和波谷都超出屏幕，而且屏幕上只見大約半個波。在不改變訊號的情況下，下列哪些調校可令屏幕顯示整個波形，並最少有兩個完整波？\\(1) 增大 Y 增益的數值（V/div）\\(2) 減小時基的數值（ms/div）\\(3) 增大時基的數值（ms/div）',
    r'A student feeds a signal into a CRO. The trace is too tall: both the crests and the troughs go beyond the screen, and only about half a wave is seen. Without changing the signal, which of the following adjustments can make the whole waveform appear on the screen with at least two complete waves?\\(1) increasing the Y-gain value (V/div)\\(2) decreasing the time-base value (ms/div)\\(3) increasing the time-base value (ms/div)',
    st('13'), [st('12'), st('3'), st('123')], 'B',
    r'增大 Y 增益的數值，每格代表較大電壓，波形變矮，可放回屏幕內。增大時基的數值，屏幕代表較長時間，顯示的完整波數目增加；減小時基只會令波數更少，所以 (2) 錯。',
    r'A larger Y-gain value means each division represents a larger voltage, so the trace becomes shorter and fits on the screen. A larger time-base value means the screen represents a longer time, so more complete waves are shown; decreasing the time base gives even fewer waves, so (2) is wrong.'))

# M4 易：屏幕上的波數
f, tbv = 250, 1e-3
n = 10 * tbv * f
Q.append(mc(1,
    r'一個 250 Hz 的訊號輸入示波器，時基設定為 1 ms/div。屏幕闊 10 格。屏幕上會顯示多少個周期的波形？',
    r'A 250 Hz signal is fed into a CRO with the time base set at 1 ms/div. The screen is 10 div wide. How many cycles of the wave are shown on the screen?',
    sf(n, 2), ['4', '0.4', '25'], 'D',
    r'周期 $T=\dfrac{1}{250}=4$ ms；屏幕代表 $10\times1=10$ ms，波數 $=\dfrac{10}{4}=%s$。A：把 4 ms 誤作波數；B：把 $\dfrac{4}{10}$ 倒轉；C：把 250 除以 10。' % sf(n, 2),
    r'Period $T=\dfrac{1}{250}=4$ ms; the screen represents $10\times1=10$ ms, so the number of waves $=\dfrac{10}{4}=%s$. A: 4 ms is taken as the number of waves; B: the ratio is inverted; C: 250 is divided by 10.' % sf(n, 2)))
assert abs(n - 2.5) < 1e-9

# M5 易：μs/div 換算
p, tbv = 4, 50e-6
f = 1 / (p * tbv)
Q.append(mc(1,
    r'一個超聲波接收器接到示波器，時基設定為 50 $\mu$s/div。屏幕上一個完整波佔 4 格。超聲波的頻率是多少？',
    r'An ultrasound receiver is connected to a CRO with the time base set at 50 $\mu$s/div. One complete wave occupies 4 div on the screen. What is the frequency of the ultrasound?',
    sf(f, 2) + ' Hz', ['5.0 Hz', '200 Hz', '20000 Hz'], 'A',
    r'$T=4\times50\ \mu\text{s}=200\ \mu\text{s}=2.0\times10^{-4}$ s，$f=\dfrac{1}{T}=%s$ Hz（5.0 kHz）。B：把 $\mu$s 當作 ms；C：把周期 200 當作頻率；D：以 1 格（50 $\mu$s）當作周期。' % sf(f, 2),
    r'$T=4\times50\ \mu\text{s}=200\ \mu\text{s}=2.0\times10^{-4}$ s, $f=\dfrac{1}{T}=%s$ Hz (5.0 kHz). B: $\mu$s is treated as ms; C: the period 200 is taken as the frequency; D: one division (50 $\mu$s) is taken as the period.' % sf(f, 2)))
assert sf(f, 2) == '5000'

# M6 中：逆向求時基
f, nw = 1000, 4
tb = nw / f / 10
Q.append(mc(2,
    r'一個 1000 Hz 的訊號輸入示波器，屏幕闊 10 格。時基要設定為多少，屏幕上才剛好顯示 4 個完整波？',
    r'A 1000 Hz signal is fed into a CRO whose screen is 10 div wide. What should the time base be set at so that exactly 4 complete waves are shown on the screen?',
    sf(tb * 1e3, 2) + ' ms/div', ['2.5 ms/div', '0.10 ms/div', '4.0 ms/div'], 'B',
    r'4 個完整波歷時 $4T=4\times1$ ms $=4$ ms，分佈於 10 格：時基 $=\dfrac{4}{10}=%s$ ms/div。A：把 $\dfrac{10}{4}$ 倒轉；C：只把 1 個波（1 ms）分佈於 10 格；D：以 4 ms 當作每格時間。' % sf(tb * 1e3, 2),
    r'4 complete waves last $4T=4\times1$ ms $=4$ ms over 10 div: time base $=\dfrac{4}{10}=%s$ ms/div. A: the ratio is inverted; C: only one wave (1 ms) spread over 10 div; D: 4 ms is taken as the time per division.' % sf(tb * 1e3, 2)))

# M7 中：兩個波形的判斷
fP, fQ = 1 / (4 * 0.5e-3), 1 / (2.5 * 0.5e-3)
Q.append(mc(2,
    r'兩個訊號 P（實線）和 Q（虛線）以相同設定先後顯示在示波器上，如下圖所示。其後兩個訊號先後輸入同一個揚聲器。下列哪些描述正確？\\(1) Q 的頻率是 800 Hz。\\(2) P 的峰值電壓是 3 V。\\(3) 揚聲器播放 Q 時，聲音較高音而且較響。',
    r'Two signals P (solid line) and Q (dashed line) are displayed in turn on a CRO with the same settings, as shown below. The two signals are then fed in turn into the same loudspeaker. Which of the following statements are correct?\\(1) The frequency of Q is 800 Hz.\\(2) The peak voltage of P is 3 V.\\(3) When the loudspeaker plays Q, the sound is higher in pitch and louder.',
    st('12'), [st('1'), st('13'), st('123')], 'C',
    r'P：$T=4\times0.5=2$ ms，$f=%s$ Hz，峰值 $=3\times1=3$ V。Q：$T=2.5\times0.5=1.25$ ms，$f=%s$ Hz，峰值 2 V。Q 頻率較高（較高音）但振幅較小（較輕），所以 (3) 錯。' % (sf(fP, 3), sf(fQ, 3)),
    r'P: $T=4\times0.5=2$ ms, $f=%s$ Hz, peak $=3\times1=3$ V. Q: $T=2.5\times0.5=1.25$ ms, $f=%s$ Hz, peak 2 V. Q has a higher frequency (higher pitch) but a smaller amplitude (softer), so (3) is wrong.' % (sf(fP, 3), sf(fQ, 3)),
    **figs(cro, [dict(k='sin', p=4, a=3), dict(k='sin', p=2.5, a=2, st='line width=1.1pt,dashed')], tb='0.5 ms/div', yg='1 V/div',
           labels=[(0.95, 3.45, 'P'), (2.0, -2.6, 'Q')])))
assert abs(fQ - 800) < 1e-9

# M8 中：同時改變訊號及設定
n0, a0 = 2, 2
n1 = n0 * 1.5 * 2
a1 = a0 * 2 * 1 / 4
Q.append(mc(2,
    r'一個訊號輸入示波器，時基為 1 ms/div，Y 增益為 1 V/div，屏幕（闊 10 格）上顯示 2 個完整波，波峰在中線上方 2 格。其後訊號的頻率變為原來的 1.5 倍、峰值電壓變為原來的 2 倍；同時一名學生把時基調至 2 ms/div、Y 增益調至 4 V/div。新的波形是怎樣的？',
    r'A signal is fed into a CRO with the time base at 1 ms/div and the Y-gain at 1 V/div. The screen (10 div wide) shows 2 complete waves, with the crests 2 div above the centre line. The frequency of the signal then becomes 1.5 times and the peak voltage becomes 2 times the original. At the same time, a student changes the time base to 2 ms/div and the Y-gain to 4 V/div. What is the new trace like?',
    ('6 個完整波，波峰在中線上方 1 格', '6 complete waves, crests 1 div above the centre line'),
    [('1.5 個完整波，波峰在中線上方 1 格', '1.5 complete waves, crests 1 div above the centre line'),
     ('6 個完整波，波峰在中線上方 4 格', '6 complete waves, crests 4 div above the centre line'),
     ('1.5 個完整波，波峰在中線上方 4 格', '1.5 complete waves, crests 4 div above the centre line')], 'D',
    r'波數 $\propto f\times$時基：$2\times1.5\times2=%d$。波峰格數 $\propto\dfrac{V_0}{\text{Y 增益}}$：$2\times2\times\dfrac{1}{4}=%d$ 格。A、C：時基加倍誤以為波數減半；B、C：漏計 Y 增益的改變。' % (n1, a1),
    r'Number of waves $\propto f\times$time base: $2\times1.5\times2=%d$. Crest height $\propto\dfrac{V_0}{\text{Y-gain}}$: $2\times2\times\dfrac{1}{4}=%d$ div. A, C: doubling the time base wrongly taken to halve the number of waves; B, C: the change of Y-gain is ignored.' % (n1, a1)))
assert n1 == 6 and a1 == 1

# M9 中：選最合適的 Y 增益
V0 = 0.75
Q.append(mc(2,
    r'一個峰值電壓為 0.75 V 的訊號輸入示波器。屏幕高 8 格（中線上下各 4 格）。Y 增益可選 0.1 V/div、0.2 V/div、0.5 V/div 或 1 V/div。要使整個波形留在屏幕內而又盡量高，應選哪一個 Y 增益？',
    r'A signal of peak voltage 0.75 V is fed into a CRO. The screen is 8 div high (4 div above and 4 div below the centre line). The Y-gain can be set at 0.1 V/div, 0.2 V/div, 0.5 V/div or 1 V/div. Which Y-gain should be chosen so that the whole waveform stays on the screen and is as tall as possible?',
    '0.2 V/div', ['0.1 V/div', '0.5 V/div', '1 V/div'], 'A',
    r'所需格數 $=\dfrac{0.75}{\text{Y 增益}}$：0.1 V/div 要 7.5 格，超過 4 格；0.2 V/div 要 %s 格，可以；0.5 V/div 只有 1.5 格、1 V/div 只有 0.75 格，波形較矮。' % sf(V0 / 0.2, 3),
    r'Divisions needed $=\dfrac{0.75}{\text{Y-gain}}$: 0.1 V/div needs 7.5 div, more than 4 div; 0.2 V/div needs %s div, which fits; 0.5 V/div gives only 1.5 div and 1 V/div only 0.75 div, shorter traces.' % sf(V0 / 0.2, 3)))

# M10 中：量度周期的準確度
Q.append(mc(2,
    r'一名學生用示波器量度一個訊號的周期。下列哪些做法可提高量度的準確度？\\(1) 量度數個完整波所佔的總格數，再除以波數\\(2) 調校時基，使屏幕上只顯示一至兩個完整波，令每個波佔較多格數\\(3) 增大 Y 增益的數值，使波形變矮',
    r'A student measures the period of a signal with a CRO. Which of the following can improve the accuracy of the measurement?\\(1) measuring the total number of divisions occupied by several complete waves and dividing by the number of waves\\(2) adjusting the time base so that only one or two complete waves are shown, so that each wave occupies more divisions\\(3) increasing the Y-gain value so that the trace becomes shorter',
    st('12'), [st('1'), st('2'), st('123')], 'B',
    r'(1) 量度較長的水平距離，讀數的百分誤差較小。(2) 每個波佔較多格，讀數相對誤差較小。(3) Y 增益只影響高度，與周期的讀數無關。',
    r'(1) A longer horizontal length is measured, so the percentage error is smaller. (2) Each wave occupies more divisions, so the relative reading error is smaller. (3) The Y-gain only affects the height, not the reading of the period.'))

# M11 中：逆向求時基（已知頻率）
f, p = 400, 5
tb = 1 / f / p
Q.append(mc(2,
    r'一個 400 Hz 的訊號輸入示波器，屏幕上一個完整波佔 5 格。時基的設定是多少？',
    r'A 400 Hz signal is fed into a CRO. One complete wave occupies 5 div on the screen. What is the time-base setting?',
    sf(tb * 1e3, 2) + ' ms/div', ['2.0 ms/div', '12.5 ms/div', '0.20 ms/div'], 'C',
    r'$T=\dfrac{1}{400}=2.5$ ms，時基 $=\dfrac{2.5}{5}=%s$ ms/div。A：格數除以周期 $\dfrac{5}{2.5}$；B：$2.5\times5$；D：$\dfrac{1}{5}$ 當作 ms。' % sf(tb * 1e3, 2),
    r'$T=\dfrac{1}{400}=2.5$ ms, time base $=\dfrac{2.5}{5}=%s$ ms/div. A: divisions divided by the period, $\dfrac{5}{2.5}$; B: $2.5\times5$; D: $\dfrac{1}{5}$ taken in ms.' % sf(tb * 1e3, 2)))

# M12 中：方波
p, tbv = 3, 2e-3
f = 1 / (p * tbv)
Q.append(mc(2,
    r'一個方波訊號輸入示波器，屏幕上的波形如下圖所示。該訊號的頻率約是多少？',
    r'A square-wave signal is fed into a CRO. The trace on the screen is shown below. What is the frequency of the signal, approximately?',
    sf(f, 3) + ' Hz', [sf(2 * f, 3) + ' Hz', sf(3 * f, 3) + ' Hz', sf(f / 2, 3) + ' Hz'], 'D',
    r'一個完整周期包括一段高電壓及一段低電壓，共 3 格：$T=3\times2=6$ ms，$f=\dfrac{1}{6\times10^{-3}}=%s$ Hz。A：只計高電壓一段（1.5 格）；B：以 1 格當作周期；C：以 6 格當作周期。' % sf(f, 3),
    r'One complete cycle includes one high part and one low part, 3 div in total: $T=3\times2=6$ ms, $f=\dfrac{1}{6\times10^{-3}}=%s$ Hz. A: only the high part (1.5 div) is counted; B: 1 div taken as the period; C: 6 div taken as the period.' % sf(f, 3),
    **figs(cro, [dict(k='sq', p=3, a=2)], tb='2 ms/div', yg='1 V/div')))

# M13 中：由示波器求聲波波長
p, tbv = 4, 0.5e-3
f = 1 / (p * tbv)
lam = V / f
Q.append(mc(2,
    r'一個咪高峰把揚聲器發出的聲音輸入示波器，時基為 0.5 ms/div，屏幕上一個完整波佔 4 格。聲音在空氣中的波長是多少？（%s）' % VS,
    r'A microphone feeds the sound from a loudspeaker into a CRO. The time base is 0.5 ms/div and one complete wave occupies 4 div. What is the wavelength of the sound in air? (%s)' % VSE,
    sf(lam, 2) + ' m', [sf(2 * lam, 3) + ' m', sf(lam / 4, 2) + ' m', sf(lam * 4, 3) + ' m'], 'A',
    r'$T=4\times0.5=2$ ms，$f=500$ Hz，$\lambda=\dfrac{v}{f}=\dfrac{340}{500}=%s$ m。B：把半個波當作周期（f=250 Hz）；C：$f=2000$ Hz（以 1 格作周期）；D：再乘 4。' % sf(lam, 2),
    r'$T=4\times0.5=2$ ms, $f=500$ Hz, $\lambda=\dfrac{v}{f}=\dfrac{340}{500}=%s$ m. B: half a wave taken as the period ($f=250$ Hz); C: $f=2000$ Hz (1 div taken as the period); D: multiplied by 4 again.' % sf(lam, 2)))

# M14 中：不同 Y 增益比較峰值
VP, VQ = 3 * 0.5, 2 * 2
Q.append(mc(2,
    r'訊號 P 在示波器上顯示時，Y 增益為 0.5 V/div，波峰在中線上方 3 格。訊號 Q 顯示時，Y 增益為 2 V/div，波峰在中線上方 2 格。P 與 Q 的峰值電壓之比是多少？',
    r'When signal P is displayed on a CRO with the Y-gain at 0.5 V/div, its crests are 3 div above the centre line. When signal Q is displayed with the Y-gain at 2 V/div, its crests are 2 div above the centre line. What is the ratio of the peak voltage of P to that of Q?',
    '3 : 8', ['3 : 2', '8 : 3', '6 : 1'], 'B',
    r'$V_P=3\times0.5=%s$ V，$V_Q=2\times2=%s$ V，$V_P:V_Q=1.5:4=3:8$。A：只比較格數；C：比例倒轉；D：以格數除以 Y 增益。' % (sf(VP, 2), sf(VQ, 2)),
    r'$V_P=3\times0.5=%s$ V, $V_Q=2\times2=%s$ V, so $V_P:V_Q=1.5:4=3:8$. A: only the numbers of divisions are compared; C: the ratio is inverted; D: divisions divided by the Y-gain.' % (sf(VP, 2), sf(VQ, 2))))

# M15 難：兩個訊號的頻率比
fA = 4 / (10 * 1e-3)
fB = 2 / (10 * 0.2e-3)
r = fB / fA
Q.append(mc(3,
    r'訊號 A 輸入示波器，時基為 1 ms/div，屏幕（闊 10 格）上顯示 4 個完整波。訊號 B 輸入同一示波器，時基為 0.2 ms/div，屏幕上顯示 2 個完整波。B 的頻率是 A 的頻率的多少倍？',
    r'Signal A is fed into a CRO with the time base at 1 ms/div, and the screen (10 div wide) shows 4 complete waves. Signal B is fed into the same CRO with the time base at 0.2 ms/div, and the screen shows 2 complete waves. The frequency of B is how many times that of A?',
    sf(r, 2), ['0.50', '0.10', '10'], 'C',
    r'$f_A=\dfrac{4}{10\times1\text{ ms}}=%s$ Hz；$f_B=\dfrac{2}{10\times0.2\text{ ms}}=%s$ Hz；$\dfrac{f_B}{f_A}=%s$。A：只比較波數 $\dfrac{2}{4}$；B：$\dfrac{2}{4}\times\dfrac{0.2}{1}$，時基比例用反了；D：只比較時基 $\dfrac{1}{0.2}\times2$。' % (sf(fA, 3), sf(fB, 4), sf(r, 2)),
    r'$f_A=\dfrac{4}{10\times1\text{ ms}}=%s$ Hz; $f_B=\dfrac{2}{10\times0.2\text{ ms}}=%s$ Hz; $\dfrac{f_B}{f_A}=%s$. A: only the numbers of waves $\dfrac{2}{4}$ are compared; B: the time-base ratio is used the wrong way; D: $\dfrac{1}{0.2}\times2$.' % (sf(fA, 3), sf(fB, 4), sf(r, 2))))
assert abs(r - 2.5) < 1e-9

# M16 難：哪些改變令波形不變
Q.append(mc(3,
    r'一個峰值電壓為 $V_0$、頻率為 $f$ 的訊號在示波器上顯示，每個完整波佔 4 格，波峰在中線上方 2 格。下列哪些改變會令屏幕上的波形與原來完全相同？\\(1) $V_0$ 加倍，同時 Y 增益的數值加倍\\(2) $f$ 加倍，同時時基的數值減半\\(3) $f$ 加倍，同時時基的數值加倍',
    r'A signal of peak voltage $V_0$ and frequency $f$ is displayed on a CRO. Each complete wave occupies 4 div and the crests are 2 div above the centre line. Which of the following changes would give a trace exactly the same as the original one?\\(1) doubling $V_0$ and doubling the Y-gain value at the same time\\(2) doubling $f$ and halving the time-base value at the same time\\(3) doubling $f$ and doubling the time-base value at the same time',
    st('12'), [st('1'), st('2'), st('13')], 'D',
    r'高度格數 $=\dfrac{V_0}{\text{Y 增益}}$，(1) 不變。每波格數 $=\dfrac{T}{\text{時基}}=\dfrac{1}{f\times\text{時基}}$：(2) $f\times$時基不變，所以每波仍佔 4 格；(3) $f\times$時基變為 4 倍，每波只佔 1 格。',
    r'Height in div $=\dfrac{V_0}{\text{Y-gain}}$, unchanged in (1). Divisions per wave $=\dfrac{T}{\text{time base}}=\dfrac{1}{f\times\text{time base}}$: in (2) $f\times$time base is unchanged, so each wave still occupies 4 div; in (3) it becomes 4 times, so each wave occupies only 1 div.'))

# M17 難：逆向推算時基
n1, n2, df = 2, 5, 150
f1 = df * n1 / (n2 - n1)
tb = n1 / f1 / 10
Q.append(mc(3,
    r'一個訊號輸入示波器，屏幕（闊 10 格）上剛好顯示 2 個完整波。保持示波器的設定不變，把訊號的頻率增加 150 Hz 後，屏幕上剛好顯示 5 個完整波。時基的設定是多少？',
    r'A signal is fed into a CRO and the screen (10 div wide) shows exactly 2 complete waves. With the CRO settings unchanged, the frequency of the signal is increased by 150 Hz and the screen then shows exactly 5 complete waves. What is the time-base setting?',
    sf(tb * 1e3, 2) + ' ms/div', ['0.50 ms/div', '10 ms/div', '1.0 ms/div'], 'A',
    r'波數 $\propto f$：$\dfrac{f}{f+150}=\dfrac{2}{5}$，$f=%s$ Hz。2 個波歷時 $\dfrac{2}{100}=20$ ms，時基 $=\dfrac{20}{10}=%s$ ms/div。B：用 $\dfrac{10}{20}$；C：把 20 ms 除以波數 2；D：只計 1 個波（10 ms）再除以 10 格。' % (sf(f1, 3), sf(tb * 1e3, 2)),
    r'The number of waves $\propto f$: $\dfrac{f}{f+150}=\dfrac{2}{5}$, so $f=%s$ Hz. Two waves last $\dfrac{2}{100}=20$ ms, so the time base $=\dfrac{20}{10}=%s$ ms/div. B: $\dfrac{10}{20}$ is used; C: 20 ms divided by the number of waves 2; D: only one wave (10 ms) is spread over 10 div.' % (sf(f1, 3), sf(tb * 1e3, 2))))
assert abs(f1 - 100) < 1e-9

# ---------------- SQ ----------------
# CS1 易
p, a, tbv, yg = 4, 1.5, 0.5e-3, 2
Tp = p * tbv
Q.append(sq(1,
    r'一個訊號產生器接到示波器，屏幕上的波形如下圖所示。',
    r'A signal generator is connected to a CRO. The trace on the screen is shown below.',
    [P(1, 2, r'求訊號的周期。', r'Find the period of the signal.',
       r'$T=4\times0.5=%s$ ms \quad 1A' % sf(Tp * 1e3, 2), r'$T=4\times0.5=%s$ ms \quad 1A' % sf(Tp * 1e3, 2), '1A'),
     P(2, 2, r'求訊號的頻率。', r'Find the frequency of the signal.',
       r'$f=\dfrac{1}{2.0\times10^{-3}}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(1 / Tp, 3), r'$f=\dfrac{1}{2.0\times10^{-3}}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(1 / Tp, 3), '1M+1A'),
     P(1, 2, r'求訊號的峰值電壓。', r'Find the peak voltage of the signal.',
       r'$1.5\times2=%s$ V \quad 1A' % sf(a * yg, 2), r'$1.5\times2=%s$ V \quad 1A' % sf(a * yg, 2), '1A')],
    **figs(cro, [dict(k='sin', p=p, a=a)], tb='0.5 ms/div', yg='2 V/div')))

# CS2 易：比較兩個音叉
n1, n2, tbv = 5, 8, 1e-3
f1, f2 = n1 / (10 * tbv), n2 / (10 * tbv)
Q.append(sq(1,
    r'一名學生把咪高峰接到示波器，先後在咪高峰前敲擊音叉 X 和音叉 Y。屏幕闊 10 格，時基為 1 ms/div。敲擊 X 時屏幕顯示 5 個完整波；敲擊 Y 時顯示 8 個完整波。',
    r'A student connects a microphone to a CRO and strikes tuning forks X and Y in turn in front of the microphone. The screen is 10 div wide and the time base is 1 ms/div. With X, the screen shows 5 complete waves; with Y, it shows 8 complete waves.',
    [P(1, 2, r'比較兩個音叉時，示波器的哪一個設定必須保持不變？', r'When the two tuning forks are compared, which setting of the CRO must be kept unchanged?',
       r'時基 \quad 1', r'The time base \quad 1', '1'),
     P(2, 3, r'求兩個音叉的頻率。', r'Find the frequencies of the two tuning forks.',
       r'屏幕代表 10 ms：$f_X=\dfrac{5}{0.010}=%s$ Hz \quad 1A\\$f_Y=\dfrac{8}{0.010}=%s$ Hz \quad 1A' % (sf(f1, 3), sf(f2, 3)),
       r'The screen represents 10 ms: $f_X=\dfrac{5}{0.010}=%s$ Hz \quad 1A\\$f_Y=\dfrac{8}{0.010}=%s$ Hz \quad 1A' % (sf(f1, 3), sf(f2, 3)), '1A+1A'),
     P(1, 2, r'哪一個音叉發出的聲音音調較高？', r'Which tuning fork gives a sound of higher pitch?',
       r'Y（頻率較高） \quad 1', r'Y (higher frequency) \quad 1', '1')]))

# CS3 中：實驗設計 + 數據
nw, L, tbv = 3, 7.2, 0.5e-3
Tp = L / nw * tbv
f = 1 / Tp
Q.append(sq(2,
    r'一名學生要用示波器準確量度一個訊號產生器輸出訊號的頻率。下圖顯示他調校後屏幕上的波形，時基為 0.5 ms/div。',
    r'A student wants to measure accurately the frequency of the output of a signal generator with a CRO. The figure shows the trace after his adjustment. The time base is 0.5 ms/div.',
    [P(2, 3, r'他量得 3 個完整波共佔 7.2 格。求訊號的頻率。', r'He finds that 3 complete waves occupy 7.2 div in total. Find the frequency of the signal.',
       r'$T=\dfrac{7.2}{3}\times0.5=%s$ ms \quad 1M\\$f=\dfrac{1}{T}=%s$ Hz \quad 1A' % (sf(Tp * 1e3, 2), sf(f, 3)),
       r'$T=\dfrac{7.2}{3}\times0.5=%s$ ms \quad 1M\\$f=\dfrac{1}{T}=%s$ Hz \quad 1A' % (sf(Tp * 1e3, 2), sf(f, 3)), '1M+1A'),
     P(2, 3, r'解釋為何量度 3 個完整波的長度，比只量度 1 個完整波準確。', r'Explain why measuring the length of 3 complete waves is more accurate than measuring only 1 complete wave.',
       r'每次讀數的誤差大致相同（約 0.1 格） \quad 1\\量度的長度較長，百分誤差較小 \quad 1',
       r'The reading error is about the same each time (about 0.1 div) \quad 1\\The measured length is longer, so the percentage error is smaller \quad 1', '1+1'),
     P(1, 2, r'若時基改為 1 ms/div，屏幕（闊 10 格）上會顯示多少個周期的波形？', r'If the time base is changed to 1 ms/div, how many cycles of the wave will be shown on the screen (10 div wide)?',
       r'$\dfrac{10\times1}{%s}=%s$ 個 \quad 1A' % (sf(Tp * 1e3, 2), sf(10e-3 / Tp, 3)),
       r'$\dfrac{10\times1}{%s}=%s$ cycles \quad 1A' % (sf(Tp * 1e3, 2), sf(10e-3 / Tp, 3)), '1A')],
    **figs(cro, [dict(k='sin', p=L / nw, a=2.5, ph=0)], tb='0.5 ms/div', yg='1 V/div')))
assert sf(f, 3) == '833'

# CS4 中：預測新波形及調校
p, a, tbv, yg = 5, 2, 0.2e-3, 0.5
f0, V0 = 1 / (p * tbv), a * yg
p1, a1 = p / 1.5, a * 0.5
Q.append(sq(2,
    r'一個訊號輸入示波器，屏幕上的波形如下圖所示。',
    r'A signal is fed into a CRO. The trace on the screen is shown below.',
    [P(2, 3, r'求訊號的頻率及峰值電壓。', r'Find the frequency and the peak voltage of the signal.',
       r'$f=\dfrac{1}{5\times0.2\times10^{-3}}=%s$ Hz \quad 1A\\峰值電壓 $=2\times0.5=%s$ V \quad 1A' % (sf(f0, 3), sf(V0, 2)),
       r'$f=\dfrac{1}{5\times0.2\times10^{-3}}=%s$ Hz \quad 1A\\Peak voltage $=2\times0.5=%s$ V \quad 1A' % (sf(f0, 3), sf(V0, 2)), '1A+1A'),
     P(2, 3, r'訊號的頻率變為 1500 Hz，峰值電壓減半，示波器的設定不變。描述新波形：每個完整波佔多少格？波峰在中線上方多少格？',
       r'The frequency of the signal becomes 1500 Hz and the peak voltage is halved, with the CRO settings unchanged. Describe the new trace: how many divisions does each complete wave occupy, and how far above the centre line are the crests?',
       r'每波 $=\dfrac{1/1500}{0.2\times10^{-3}}=%s$ 格 \quad 1A\\波峰在中線上方 %s 格 \quad 1A' % (sf(p1, 3), sf(a1, 2)),
       r'Each wave $=\dfrac{1/1500}{0.2\times10^{-3}}=%s$ div \quad 1A\\Crests %s div above the centre line \quad 1A' % (sf(p1, 3), sf(a1, 2)), '1A+1A'),
     P(1, 2, r'(b) 之後，要令波峰回到中線上方 2 格，Y 增益應調至多少？', r'After the change in (b), what should the Y-gain be set at so that the crests return to 2 div above the centre line?',
       r'$\dfrac{0.5}{2}=0.25$ V/div \quad 1A', r'$\dfrac{0.5}{2}=0.25$ V/div \quad 1A', '1A')],
    **figs(cro, [dict(k='sin', p=p, a=a)], tb='0.2 ms/div', yg='0.5 V/div')))
assert sf(f0, 3) == '1000'

# CS5 中：校準訊號產生器（數據表）
tbv = 0.2e-3
dial = [500, 1000, 2000]
k = 1.04
ndiv = [1 / (k * d * tbv) for d in dial]
nd_s = [sf(x, 3) for x in ndiv]
fa = [1 / (float(x) * tbv) for x in nd_s]
err = (fa[1] - 1000) / 1000 * 100
Q.append(sq(2,
    r'一名學生懷疑訊號產生器的頻率刻度不準確。他把訊號產生器接到示波器（時基 0.2 ms/div），把刻度調至不同數值，量度每個完整波在屏幕上所佔的格數，結果如下表。',
    r'A student suspects that the frequency scale of a signal generator is inaccurate. He connects it to a CRO (time base 0.2 ms/div), sets the scale to different values and measures the number of divisions occupied by one complete wave. The results are shown in the table.',
    [P(2, 3, r'求刻度為 1000 Hz 時訊號的真正頻率。', r'Find the actual frequency of the signal when the scale reads 1000 Hz.',
       r'$T=%s\times0.2=%s$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % (nd_s[1], sf(float(nd_s[1]) * 0.2, 3), sf(fa[1], 3)),
       r'$T=%s\times0.2=%s$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % (nd_s[1], sf(float(nd_s[1]) * 0.2, 3), sf(fa[1], 3)), '1M+1A'),
     P(1, 2, r'刻度讀數比真正頻率偏高還是偏低？相差約百分之幾？', r'Is the scale reading higher or lower than the actual frequency? By about what percentage?',
       r'偏低，約 %s\%%（接受 4\%%） \quad 1A' % sf(err, 2), r'Lower, by about %s\%% (accept 4\%%) \quad 1A' % sf(err, 2), '1A'),
     P(2, 3, r'解釋為何 2000 Hz 一行的結果最不準確，並建議如何改善。', r'Explain why the result for 2000 Hz is the least accurate, and suggest how to improve it.',
       r'一個波只佔約 2.4 格，讀數誤差佔的百分比最大 \quad 1\\把時基調至較小數值（例如 0.1 ms/div），或量度數個完整波的總長度 \quad 1',
       r'One wave occupies only about 2.4 div, so the reading error is the largest percentage \quad 1\\Use a smaller time-base value (e.g. 0.1 ms/div), or measure the total length of several complete waves \quad 1', '1+1')],
    **figs(tabfig, [('刻度讀數 / Hz', 'Scale reading / Hz', [str(x) for x in dial]),
                    ('每個完整波的格數', 'Divisions per complete wave', nd_s)])))
assert nd_s == ['9.62', '4.81', '2.40']

# CS6 中：超聲波接收器
p, tbv = 2.5, 10e-6
f = 1 / (p * tbv)
lam = V / f
Q.append(sq(2,
    r'一個超聲波發射器發出連續的超聲波，接收器接到示波器，屏幕上的波形如下圖所示。',
    r'An ultrasound transmitter emits continuous ultrasound. A receiver is connected to a CRO and the trace is shown below.',
    [P(2, 3, r'求超聲波的頻率。', r'Find the frequency of the ultrasound.',
       r'$T=2.5\times10\ \mu\text{s}=25\ \mu\text{s}$ \quad 1M\\$f=\dfrac{1}{25\times10^{-6}}=%s$ Hz \quad 1A' % sf(f, 2),
       r'$T=2.5\times10\ \mu\text{s}=25\ \mu\text{s}$ \quad 1M\\$f=\dfrac{1}{25\times10^{-6}}=%s$ Hz \quad 1A' % sf(f, 2), '1M+1A'),
     P(2, 3, r'求超聲波在空氣中的波長。（%s）' % VS, r'Find the wavelength of the ultrasound in air. (%s)' % VSE,
       r'$\lambda=\dfrac{340}{%s}$ \quad 1M\\$=%s$ m（%s mm） \quad 1A' % (sf(f, 2), sci(lam, 2), sf(lam * 1e3, 2)),
       r'$\lambda=\dfrac{340}{%s}$ \quad 1M\\$=%s$ m (%s mm) \quad 1A' % (sf(f, 2), sci(lam, 2), sf(lam * 1e3, 2)), '1M+1A'),
     P(1, 2, r'人耳能否聽到這個聲音？解釋你的答案。', r'Can this sound be heard by the human ear? Explain your answer.',
       r'不能，頻率高於 20 kHz（人耳可聽範圍上限） \quad 1', r'No, its frequency is higher than 20 kHz, the upper limit of human hearing \quad 1', '1')],
    **figs(cro, [dict(k='sin', p=p, a=2)], tb=r'10 $\mu$s/div', yg='50 mV/div')))
assert sf(f, 2) == '40000'

# CS7 中：樂器波形（非正弦；單簧管以奇次諧波為主）
_CK = 2.8 / max(1.9 * math.sin(math.radians(72 * x / 1000)) + 0.7 * math.sin(math.radians(216 * x / 1000)) + 0.35 * math.sin(math.radians(360 * x / 1000 + 40)) for x in range(10001))
p, tbv, peak, yg = 5, 0.2e-3, 2.8, 5
f = 1 / (p * tbv)
Q.append(sq(2,
    r'一支單簧管奏出一個樂音，咪高峰把聲音輸入示波器，屏幕上的波形如下圖所示（Y 增益 5 mV/div），波形的最高點在中線上方 2.8 格。',
    r'A clarinet plays a note. A microphone feeds the sound into a CRO and the trace is shown below (Y-gain 5 mV/div). The highest point of the trace is 2.8 div above the centre line.',
    [P(2, 3, r'求這個樂音的頻率。', r'Find the frequency of the note.',
       r'波形每 5 格重複一次：$T=5\times0.2=1.0$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % sf(f, 3),
       r'The waveform repeats every 5 div: $T=5\times0.2=1.0$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % sf(f, 3), '1M+1A'),
     P(1, 2, r'求咪高峰輸出的最大電壓。', r'Find the maximum output voltage of the microphone.',
       r'$2.8\times5=%s$ mV \quad 1A' % sf(peak * yg, 2), r'$2.8\times5=%s$ mV \quad 1A' % sf(peak * yg, 2), '1A'),
     P(2, 3, r'一個音叉發出同一音符，以相同設定顯示時，波形是一條正弦曲線。從示波器波形比較兩個聲音的音調及音品。', r'A tuning fork gives the same note. With the same settings, its trace is a sine curve. Compare the pitch and the quality of the two sounds from the traces.',
       r'兩者周期相同，所以音調相同 \quad 1\\波形不同，所以音品不同 \quad 1', r'Same period, so the same pitch \quad 1\\Different waveforms, so different qualities \quad 1', '1+1')],
    fig_zh=cro('zh', [], tb='0.2 ms/div', yg='5 mV/div').replace(r'\end{scope}', (r'\draw[line width=1.1pt,domain=0:10,samples=401,variable=\t] plot ({\t*0.5},{0.5*%.4f*(1.9*sin(72*\t)+0.7*sin(216*\t)+0.35*sin(360*\t+40))});\end{scope}') % _CK, 1),
    fig_en=cro('en', [], tb='0.2 ms/div', yg='5 mV/div').replace(r'\end{scope}', (r'\draw[line width=1.1pt,domain=0:10,samples=401,variable=\t] plot ({\t*0.5},{0.5*%.4f*(1.9*sin(72*\t)+0.7*sin(216*\t)+0.35*sin(360*\t+40))});\end{scope}') % _CK, 1)))
_mx = max(_CK * (1.9 * math.sin(math.radians(72 * x / 1000)) + 0.7 * math.sin(math.radians(216 * x / 1000)) + 0.35 * math.sin(math.radians(360 * x / 1000 + 40))) for x in range(10001))
assert abs(_mx - peak) < 0.1, _mx

# CS8 難：選時基及 Y 增益
f, V0 = 3200, 7.0
tbs = [0.05e-3, 0.1e-3, 0.2e-3, 0.5e-3]
nws = [10 * t * f for t in tbs]
Tp = 1 / f
Q.append(sq(3,
    r'一名學生要在示波器上顯示一個頻率為 3.2 kHz、峰值電壓為 7.0 V 的訊號。屏幕闊 10 格、高 8 格（中線上下各 4 格）。時基可選 0.05、0.1、0.2 或 0.5 ms/div；Y 增益可選 0.5、1、2 或 5 V/div。她希望屏幕顯示 2 至 5 個完整波，而波形要盡量高但不超出屏幕。',
    r'A student wants to display a signal of frequency 3.2 kHz and peak voltage 7.0 V on a CRO. The screen is 10 div wide and 8 div high (4 div above and below the centre line). The time base can be set at 0.05, 0.1, 0.2 or 0.5 ms/div, and the Y-gain at 0.5, 1, 2 or 5 V/div. She wants 2 to 5 complete waves on the screen, and the trace to be as tall as possible without going off the screen.',
    [P(2, 3, r'她應選哪一個時基？以計算支持你的答案。', r'Which time base should she choose? Support your answer with calculations.',
       r'波數 $=10\times\text{時基}\times f$：0.05 ms/div 得 %s 個，0.1 ms/div 得 %s 個，0.2 ms/div 得 %s 個 \quad 1M\\選 0.1 ms/div \quad 1A' % (sf(nws[0], 2), sf(nws[1], 2), sf(nws[2], 2)),
       r'Number of waves $=10\times\text{time base}\times f$: 0.05 ms/div gives %s, 0.1 ms/div gives %s, 0.2 ms/div gives %s \quad 1M\\Choose 0.1 ms/div \quad 1A' % (sf(nws[0], 2), sf(nws[1], 2), sf(nws[2], 2)), '1M+1A'),
     P(2, 3, r'她應選哪一個 Y 增益？解釋你的答案。', r'Which Y-gain should she choose? Explain your answer.',
       r'1 V/div 時波峰在 7 格，超出屏幕 \quad 1\\選 2 V/div，波峰在 3.5 格 \quad 1A',
       r'With 1 V/div the crests would be at 7 div, off the screen \quad 1\\Choose 2 V/div, crests at 3.5 div \quad 1A', '1+1A'),
     P(1, 2, r'用 (a) 和 (b) 的設定，每個完整波在屏幕上佔多少格？', r'With the settings in (a) and (b), how many divisions does each complete wave occupy?',
       r'$\dfrac{1/3200}{0.1\times10^{-3}}=%s$ 格 \quad 1A' % sf(Tp / 0.1e-3, 3), r'$\dfrac{1/3200}{0.1\times10^{-3}}=%s$ div \quad 1A' % sf(Tp / 0.1e-3, 3), '1A')]))
assert sf(Tp / 0.1e-3, 3) == '3.13'

# CS9 難：兩個波形比較、波長比
fPp, fQp = 1 / (4 * 0.25e-3), 1 / (2.5 * 0.25e-3)
Q.append(sq(3,
    r'訊號 P（實線）和 Q（虛線）以相同設定先後顯示在示波器上，如下圖所示。兩個訊號先後輸入同一個揚聲器發聲。',
    r'Signals P (solid line) and Q (dashed line) are displayed in turn on a CRO with the same settings, as shown below. The two signals are fed in turn into the same loudspeaker.',
    [P(2, 3, r'求 P 和 Q 的頻率。', r'Find the frequencies of P and Q.',
       r'$f_P=\dfrac{1}{4\times0.25\times10^{-3}}=%s$ Hz \quad 1A\\$f_Q=\dfrac{1}{2.5\times0.25\times10^{-3}}=%s$ Hz \quad 1A' % (sf(fPp, 4), sf(fQp, 4)),
       r'$f_P=\dfrac{1}{4\times0.25\times10^{-3}}=%s$ Hz \quad 1A\\$f_Q=\dfrac{1}{2.5\times0.25\times10^{-3}}=%s$ Hz \quad 1A' % (sf(fPp, 4), sf(fQp, 4)), '1A+1A'),
     P(2, 3, r'揚聲器播放哪一個訊號時聲音較響？哪一個較高音？解釋你的答案。', r'Which signal gives a louder sound, and which gives a higher pitch? Explain your answer.',
       r'Q 較響，因為振幅較大（3 格對 2 格） \quad 1\\Q 較高音，因為頻率較高 \quad 1',
       r'Q is louder because its amplitude is larger (3 div vs 2 div) \quad 1\\Q has a higher pitch because its frequency is higher \quad 1', '1+1'),
     P(2, 3, r'一名學生說：「P 的波形較闊，所以 P 在空氣中的波長是 Q 的 1.6 倍。」他的結論是否正確？解釋你的答案。', r'A student says, "The waves of P look wider, so the wavelength of P in air is 1.6 times that of Q." Is his conclusion correct? Explain your answer.',
       r'正確：示波器的水平軸代表時間，不是距離 \quad 1\\聲速相同，$\lambda\propto\dfrac{1}{f}$，$\dfrac{\lambda_P}{\lambda_Q}=\dfrac{%s}{%s}=%s$ \quad 1' % (sf(fQp, 4), sf(fPp, 4), sf(fQp / fPp, 2)),
       r'Correct: the horizontal axis of the CRO represents time, not distance \quad 1\\The speed is the same, so $\lambda\propto\dfrac{1}{f}$, $\dfrac{\lambda_P}{\lambda_Q}=\dfrac{%s}{%s}=%s$ \quad 1' % (sf(fQp, 4), sf(fPp, 4), sf(fQp / fPp, 2)), '1+1')],
    **figs(cro, [dict(k='sin', p=4, a=2), dict(k='sin', p=2.5, a=3, st='line width=1.1pt,dashed')], tb='0.25 ms/div', yg='0.2 V/div',
           labels=[(9.0, 2.6, 'P'), (1.9, -3.55, 'Q')])))
assert abs(fQp / fPp - 1.6) < 1e-9

# CS10 難：逆向調校使波形相同
f0, V0, tb0, yg0 = 500, 1.5, 0.4e-3, 0.5
p0, a0 = 1 / f0 / tb0, V0 / yg0
f1, V1 = 1250, 0.6
tb1 = 1 / f1 / p0
yg1 = V1 / a0
Q.append(sq(3,
    r'一個頻率 500 Hz、峰值電壓 1.5 V 的訊號輸入示波器，時基為 0.4 ms/div，Y 增益為 0.5 V/div。',
    r'A signal of frequency 500 Hz and peak voltage 1.5 V is fed into a CRO. The time base is 0.4 ms/div and the Y-gain is 0.5 V/div.',
    [P(2, 3, r'求每個完整波所佔的格數，以及波峰在中線上方的格數。', r'Find the number of divisions occupied by one complete wave, and the height of the crests above the centre line in divisions.',
       r'$\dfrac{1/500}{0.4\times10^{-3}}=%s$ 格 \quad 1A\\$\dfrac{1.5}{0.5}=%s$ 格 \quad 1A' % (sf(p0, 3), sf(a0, 2)),
       r'$\dfrac{1/500}{0.4\times10^{-3}}=%s$ div \quad 1A\\$\dfrac{1.5}{0.5}=%s$ div \quad 1A' % (sf(p0, 3), sf(a0, 2)), '1A+1A'),
     P(3, 4, r'訊號改為 1250 Hz、峰值電壓 0.6 V。要使屏幕上的波形與原來完全相同，時基和 Y 增益應各調至多少？', r'The signal is changed to 1250 Hz with a peak voltage of 0.6 V. What should the time base and the Y-gain be set at so that the trace is exactly the same as before?',
       r'每波仍佔 %s 格：時基 $=\dfrac{1/1250}{%s}$ \quad 1M\\$=%s$ ms/div \quad 1A\\Y 增益 $=\dfrac{0.6}{3}=%s$ V/div \quad 1A' % (sf(p0, 3), sf(p0, 3), sf(tb1 * 1e3, 2), sf(yg1, 2)),
       r'Each wave still occupies %s div: time base $=\dfrac{1/1250}{%s}$ \quad 1M\\$=%s$ ms/div \quad 1A\\Y-gain $=\dfrac{0.6}{3}=%s$ V/div \quad 1A' % (sf(p0, 3), sf(p0, 3), sf(tb1 * 1e3, 2), sf(yg1, 2)), '1M+1A+1A'),
     P(1, 2, r'只看屏幕上的波形，能否知道訊號是否改變了？解釋你的答案。', r'By looking at the trace alone, can one tell whether the signal has been changed? Explain your answer.',
       r'不能；必須知道時基及 Y 增益的設定才可求出頻率和電壓 \quad 1', r'No; the time-base and Y-gain settings must be known to find the frequency and the voltage \quad 1', '1')]))
assert sf(tb1 * 1e3, 2) == '0.16' and sf(yg1, 2) == '0.20' and abs(p0 - 5) < 1e-9

# ---------------- S ----------------
p, tbv = 3.5, 2e-3
f = 1 / (p * tbv)
Q.append(s(1, 2, 3,
    r'一個訊號輸入示波器，時基為 2 ms/div，一個完整波佔 3.5 格。求訊號的頻率。',
    r'A signal is fed into a CRO with the time base at 2 ms/div. One complete wave occupies 3.5 div. Find the frequency of the signal.',
    r'$T=3.5\times2=7.0$ ms \quad 1M\\$f=\dfrac{1}{7.0\times10^{-3}}=%s$ Hz \quad 1A' % sf(f, 3),
    r'$T=3.5\times2=7.0$ ms \quad 1M\\$f=\dfrac{1}{7.0\times10^{-3}}=%s$ Hz \quad 1A' % sf(f, 3)))

h, yg = 5.6, 0.2
Q.append(s(1, 2, 3,
    r'一個交流訊號在示波器上顯示，由波峰至波谷的高度為 5.6 格，Y 增益為 0.2 V/div。求訊號的峰值電壓。',
    r'An a.c. signal is displayed on a CRO. The height from crest to trough is 5.6 div and the Y-gain is 0.2 V/div. Find the peak voltage of the signal.',
    r'振幅 $=\dfrac{5.6}{2}=2.8$ 格 \quad 1M\\峰值電壓 $=2.8\times0.2=%s$ V \quad 1A' % sf(h / 2 * yg, 2),
    r'Amplitude $=\dfrac{5.6}{2}=2.8$ div \quad 1M\\Peak voltage $=2.8\times0.2=%s$ V \quad 1A' % sf(h / 2 * yg, 2)))

f, tbv = 800, 0.25e-3
n = 1 / f / tbv
Q.append(s(1, 2, 3,
    r'一個 800 Hz 的訊號輸入示波器，時基為 0.25 ms/div。每個完整波在屏幕上佔多少格？',
    r'An 800 Hz signal is fed into a CRO with the time base at 0.25 ms/div. How many divisions does each complete wave occupy on the screen?',
    r'$T=\dfrac{1}{800}=1.25$ ms \quad 1M\\格數 $=\dfrac{1.25}{0.25}=%s$ 格 \quad 1A' % sf(n, 2),
    r'$T=\dfrac{1}{800}=1.25$ ms \quad 1M\\Divisions $=\dfrac{1.25}{0.25}=%s$ div \quad 1A' % sf(n, 2)))
assert abs(n - 5) < 1e-9

nw, tbv, vw = 2.5, 0.5e-3, 1500
f = nw / (10 * tbv)
lam = vw / f
Q.append(s(2, 3, 4,
    r'一個水底揚聲器發出聲音，水中的咪高峰把聲音輸入示波器。時基為 0.5 ms/div，屏幕（闊 10 格）上剛好顯示 2.5 個周期的波形。求聲音在水中的波長。（水中聲速 $=1500$ m s$^{-1}$）',
    r'An underwater loudspeaker emits sound and an underwater microphone feeds it into a CRO. The time base is 0.5 ms/div and the screen (10 div wide) shows exactly 2.5 cycles of the wave. Find the wavelength of the sound in water. (Speed of sound in water $=1500$ m s$^{-1}$)',
    r'$T=\dfrac{10\times0.5}{2.5}=2.0$ ms，$f=%s$ Hz \quad 1M+1A\\$\lambda=\dfrac{1500}{%s}=%s$ m \quad 1A' % (sf(f, 3), sf(f, 3), sf(lam, 2)),
    r'$T=\dfrac{10\times0.5}{2.5}=2.0$ ms, $f=%s$ Hz \quad 1M+1A\\$\lambda=\dfrac{1500}{%s}=%s$ m \quad 1A' % (sf(f, 3), sf(f, 3), sf(lam, 2))))
assert sf(lam, 2) == '3.0'

V0, h = 1.5, 6
yg = V0 / (h / 2)
Q.append(s(2, 2, 3,
    r'一個峰值電壓為 1.5 V 的訊號在示波器上顯示，由波峰至波谷的高度為 6 格。求 Y 增益的設定。',
    r'A signal of peak voltage 1.5 V is displayed on a CRO. The height from crest to trough is 6 div. Find the Y-gain setting.',
    r'振幅 $=3$ 格 \quad 1M\\Y 增益 $=\dfrac{1.5}{3}=%s$ V/div \quad 1A' % sf(yg, 2),
    r'Amplitude $=3$ div \quad 1M\\Y-gain $=\dfrac{1.5}{3}=%s$ V/div \quad 1A' % sf(yg, 2)))

p0 = 2
p1 = p0 / 2 * (1 / 0.2)
Q.append(s(2, 2, 3,
    r'一個訊號在示波器上顯示，時基為 1 ms/div，每個完整波佔 2 格。若訊號的頻率加倍，同時時基調至 0.2 ms/div，每個完整波佔多少格？',
    r'A signal is displayed on a CRO with the time base at 1 ms/div, and each complete wave occupies 2 div. If the frequency of the signal is doubled and the time base is changed to 0.2 ms/div, how many divisions does each complete wave occupy?',
    r'新周期 $=\dfrac{2\times1}{2}=1$ ms \quad 1M\\格數 $=\dfrac{1}{0.2}=%s$ 格 \quad 1A' % sf(p1, 2),
    r'New period $=\dfrac{2\times1}{2}=1$ ms \quad 1M\\Divisions $=\dfrac{1}{0.2}=%s$ div \quad 1A' % sf(p1, 2)))
assert abs(p1 - 5) < 1e-9

f0 = 4 / (10 * 0.5e-3)
f1 = f0 + 1200
tb1 = 4 / f1 / 10
Q.append(s(3, 3, 4,
    r'一個訊號輸入示波器，時基為 0.5 ms/div，屏幕（闊 10 格）上顯示 4 個完整波。訊號的頻率其後增加 1200 Hz。時基要調至多少，屏幕上才再次剛好顯示 4 個完整波？',
    r'A signal is fed into a CRO with the time base at 0.5 ms/div, and the screen (10 div wide) shows 4 complete waves. The frequency of the signal is then increased by 1200 Hz. What should the time base be changed to so that the screen again shows exactly 4 complete waves?',
    r'原頻率 $f=\dfrac{4}{10\times0.5\times10^{-3}}=%s$ Hz \quad 1A\\新頻率 $=%s$ Hz，4 個波歷時 $\dfrac{4}{%s}=%s$ ms \quad 1M\\時基 $=%s$ ms/div \quad 1A' % (sf(f0, 3), sf(f1, 4), sf(f1, 4), sf(4 / f1 * 1e3, 2), sf(tb1 * 1e3, 2)),
    r'Original frequency $f=\dfrac{4}{10\times0.5\times10^{-3}}=%s$ Hz \quad 1A\\New frequency $=%s$ Hz; 4 waves last $\dfrac{4}{%s}=%s$ ms \quad 1M\\Time base $=%s$ ms/div \quad 1A' % (sf(f0, 3), sf(f1, 4), sf(f1, 4), sf(4 / f1 * 1e3, 2), sf(tb1 * 1e3, 2))))
assert sf(tb1 * 1e3, 2) == '0.20'

# =====================================================================
# 聲波的干涉 interf：MC 17、SQ 10、S 7
# =====================================================================
T = 'interf'
SAME = r'兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個訊號產生器，同相地發出相同頻率的聲音。'
SAMEE = r'Two loudspeakers S$_1$ and S$_2$ are connected to the same signal generator and emit sound of the same frequency in phase.'


def facing(L, D='2.0 m'):
    """兩個揚聲器面對面，學生沿連線行走。"""
    b = PIC + speaker(0, 0, 'right', 'S$_1$') + speaker(6, 0, 'left', 'S$_2$', 'right')
    b += r'\draw[dashed] (0.3,0) -- (5.7,0); \fill (3,0) circle (1.6pt); \node[below,inner sep=3pt] at (3,0) {M};'
    b += r'\draw[thick] (3.8,0.85) circle (0.13); \draw[thick] (3.8,0.72) -- (3.8,0.35) (3.8,0.35) -- (3.65,0.08) (3.8,0.35) -- (3.95,0.08) (3.6,0.6) -- (4.0,0.6);'
    b += arr(4.2, 0.55, 5.0, 0.55, 'thick')
    b += r'\draw[gray] (0,-0.45) -- (0,-1.05) (6,-0.45) -- (6,-1.05);' + dimh(0, 6, -0.95, D)
    b += r'\node[below,font=\footnotesize] at (3,-1.3) {%s};' % SPK[L]['top']
    return b + END


# I1 易：由圖判斷大聲／細聲
f = 400
lam = V / f
d1, d2 = 3.40, 4.25
k = (d2 - d1) / lam
Q.append(mc(1,
    SAME + r'下圖顯示 P 點與兩個揚聲器的距離。聲音的頻率為 400 Hz。P 點的程差是多少？P 點發生哪一種干涉？（%s）' % VS,
    SAMEE + r' The figure shows the distances of point P from the two loudspeakers. The frequency of the sound is 400 Hz. What is the path difference at P, and what type of interference occurs at P? (%s)' % VSE,
    (r'$\lambda$，相長干涉', r'$\lambda$, constructive interference'),
    [(r'$\dfrac{\lambda}{2}$，相消干涉', r'$\dfrac{\lambda}{2}$, destructive interference'),
     (r'$2\lambda$，相長干涉', r'$2\lambda$, constructive interference'),
     (r'$\dfrac{3\lambda}{2}$，相消干涉', r'$\dfrac{3\lambda}{2}$, destructive interference')], 'A',
    r'$\lambda=\dfrac{340}{400}=%s$ m；程差 $=4.25-3.40=0.85$ m $=\lambda$，所以是相長干涉（大聲）。B：誤把 0.85 m 當作半個波長。' % sf(lam, 2),
    r'$\lambda=\dfrac{340}{400}=%s$ m; path difference $=4.25-3.40=0.85$ m $=\lambda$, so constructive interference (loud). B: 0.85 m mistaken as half a wavelength.' % sf(lam, 2),
    **figs(spkfig, P=('P', 1.5), O=False, XY=False, d1='3.40 m', d2='4.25 m', xl=5.5)))
assert abs(k - 1) < 1e-9

# I2 易
Q.append(mc(1,
    r'做兩個揚聲器的聲波干涉實驗時，兩個揚聲器要連接到同一個訊號產生器。主要原因是甚麼？',
    r'In an experiment on the interference of sound from two loudspeakers, the two loudspeakers are connected to the same signal generator. What is the main reason?',
    ('使兩個揚聲器成為相干波源（頻率相同、相位差恆定）', 'to make the two loudspeakers coherent sources (same frequency, constant phase difference)'),
    [('使兩個揚聲器發出的聲音一樣響', 'to make the sounds from the two loudspeakers equally loud'),
     ('使聲音的波長較短，條紋較密', 'to make the wavelength shorter so that the pattern is denser'),
     ('使兩個聲波在空氣中的速率相同', 'to make the two sound waves travel at the same speed in air')], 'B',
    r'穩定的干涉圖樣需要相干波源：頻率相同而相位差恆定。同一訊號產生器可保證這一點。聲速只由介質決定（D 錯）；響度相同並非必要條件（A 錯）。',
    r'A steady interference pattern needs coherent sources: the same frequency and a constant phase difference. The same signal generator ensures this. The speed of sound depends only on the medium (D is wrong); equal loudness is not a necessary condition (A is wrong).'))

# I3 易：第一個細聲位置的程差
f = 850
lam = V / f
Q.append(mc(1,
    SAME + r'聲音的頻率為 850 Hz。一名學生由兩揚聲器的中垂線上的 O 點出發，沿與兩揚聲器連線平行的直線行走。他第一次聽到最細聲時，該處的程差是多少？（%s）' % VS,
    SAMEE + r' The frequency is 850 Hz. A student starts from point O on the perpendicular bisector of the two loudspeakers and walks along a line parallel to the line joining them. What is the path difference where he first hears the softest sound? (%s)' % VSE,
    sf(lam / 2, 2) + ' m', [sf(lam, 2) + ' m', sf(lam / 4, 2) + ' m', sf(2 * lam, 2) + ' m'], 'C',
    r'$\lambda=\dfrac{340}{850}=%s$ m；第一個相消位置程差 $=\dfrac{\lambda}{2}=%s$ m。A：程差 $=\lambda$ 是第一個大聲位置；B、D：用錯倍數。' % (sf(lam, 2), sf(lam / 2, 2)),
    r'$\lambda=\dfrac{340}{850}=%s$ m; the first destructive position has path difference $\dfrac{\lambda}{2}=%s$ m. A: a path difference of $\lambda$ gives the first loud position; B, D: wrong multiples.' % (sf(lam, 2), sf(lam / 2, 2))))

# I4 易
Q.append(mc(1,
    r'學生在兩個同相揚聲器前方行走，聽到聲音大、細交替。這個現象顯示下列哪些結論？\\(1) 聲音具有波動性質。\\(2) 聲波是縱波。\\(3) 在細聲的位置，聲能被消滅了。',
    r'A student walks in front of two in-phase loudspeakers and hears loud and soft sounds alternately. Which of the following conclusions does this show?\\(1) Sound has wave properties.\\(2) Sound waves are longitudinal.\\(3) At the soft positions, sound energy is destroyed.',
    st('1'), [st('12'), st('13'), st('123')], 'D',
    r'干涉是波的特性，所以 (1) 正確。橫波和縱波都可以干涉，所以不能證明 (2)。能量沒有消滅，只是重新分佈到相長干涉的位置，所以 (3) 錯。',
    r'Interference is a property of waves, so (1) is correct. Both transverse and longitudinal waves can interfere, so (2) is not shown. Energy is not destroyed; it is redistributed to the constructive positions, so (3) is wrong.'))

# I5 易
Q.append(mc(1,
    r'兩個揚聲器的聲波干涉實驗最好在空曠的操場進行，而不是在細小的課室內進行。主要原因是甚麼？',
    r'An experiment on the interference of sound from two loudspeakers is best carried out on an open playground rather than in a small classroom. What is the main reason?',
    ('減少牆壁反射的聲音，以免干擾干涉圖樣', 'to reduce the sound reflected from walls, which would disturb the interference pattern'),
    [('空曠地方的聲速較大', 'the speed of sound is larger in open space'),
     ('空曠地方聲音的頻率較穩定', 'the frequency of the sound is more stable in open space'),
     ('空曠地方聲音的波長較長，較易量度', 'the wavelength is longer in open space and easier to measure')], 'A',
    r'課室牆壁的反射聲會與兩個揚聲器的聲波疊加，令大聲和細聲的位置不清楚。聲速、頻率和波長都與在室內或室外無關。',
    r'Sound reflected from the classroom walls superposes with the sound from the two loudspeakers, making the loud and soft positions unclear. The speed, frequency and wavelength do not depend on being indoors or outdoors.'))

# I6 中：第 3 個細聲位置逆向求頻率
pd = 1.02
lam = pd / 2.5
f = V / lam
Q.append(mc(2,
    SAME + r'一名學生由中垂線上的 O 點沿直線行走，在 R 點第三次聽到最細聲（O 點不計算在內）。R 點的程差為 1.02 m。聲音的頻率是多少？（%s）' % VS,
    SAMEE + r' A student walks along a straight line from point O on the perpendicular bisector, and at point R he hears the softest sound for the third time. The path difference at R is 1.02 m. What is the frequency of the sound? (%s)' % VSE,
    sf(f, 3) + ' Hz', [sf(V / (pd / 3), 4) + ' Hz', sf(V / (pd / 1.5), 3) + ' Hz', sf(V / (pd / 0.5), 3) + ' Hz'], 'B',
    r'第 3 個細聲位置：程差 $=2.5\lambda=1.02$ m，$\lambda=%s$ m，$f=\dfrac{340}{%s}=%s$ Hz。A：用 $3\lambda$；C：用 $1.5\lambda$（第 2 個）；D：用 $0.5\lambda$（第 1 個）。' % (sf(lam, 3), sf(lam, 3), sf(f, 3)),
    r'Third soft position: path difference $=2.5\lambda=1.02$ m, $\lambda=%s$ m, $f=\dfrac{340}{%s}=%s$ Hz. A: $3\lambda$ used; C: $1.5\lambda$ (the 2nd) used; D: $0.5\lambda$ (the 1st) used.' % (sf(lam, 3), sf(lam, 3), sf(f, 3))))
assert sf(f, 3) == '833'

# I7 中：改變頻率
pd, f0, f1 = 0.68, 500, 750
k1 = pd / (V / f1)
Q.append(mc(2,
    SAME + r'X 點的程差為 0.68 m。頻率為 500 Hz 時，X 點聽到大聲。若頻率改為 750 Hz，X 點的聲音會怎樣？（%s）' % VS,
    SAMEE + r' The path difference at point X is 0.68 m. At 500 Hz, a loud sound is heard at X. If the frequency is changed to 750 Hz, what happens to the sound at X? (%s)' % VSE,
    (r'變為細聲，因為程差變為 $1.5\lambda$', r'It becomes soft, because the path difference becomes $1.5\lambda$'),
    [('仍是大聲，因為程差沒有改變', 'It is still loud, because the path difference is unchanged'),
     (r'仍是大聲，因為程差變為 $2\lambda$', r'It is still loud, because the path difference becomes $2\lambda$'),
     (r'變為細聲，因為程差變為 $0.5\lambda$', r'It becomes soft, because the path difference becomes $0.5\lambda$')], 'C',
    r'750 Hz 時 $\lambda=\dfrac{340}{750}=%s$ m，$\dfrac{0.68}{%s}=%s$，程差為 $1.5\lambda$，相消干涉。A：程差（以米計）雖不變，但以波長計已改變。' % (sf(V / f1, 3), sf(V / f1, 3), sf(k1, 2)),
    r'At 750 Hz, $\lambda=\dfrac{340}{750}=%s$ m and $\dfrac{0.68}{%s}=%s$, so the path difference is $1.5\lambda$: destructive. A: the path difference in metres is unchanged, but in wavelengths it has changed.' % (sf(V / f1, 3), sf(V / f1, 3), sf(k1, 2))))
assert abs(k1 - 1.5) < 1e-9

# I8 中：反相
Q.append(mc(2,
    r'兩個揚聲器連接到同一個訊號產生器，但其中一個的接線對調，所以兩者反相（相位差 $180^\circ$）發出相同頻率的聲音。下列哪些描述正確？\\(1) 在兩揚聲器的中垂線上聽到細聲。\\(2) 程差為 $\dfrac{\lambda}{2}$ 的位置聽到大聲。\\(3) 沿與兩揚聲器連線平行的直線上，相鄰兩個大聲位置的距離與同相時大致相同。',
    r'Two loudspeakers are connected to the same signal generator, but the connections of one of them are reversed, so they emit sound of the same frequency in antiphase (phase difference $180^\circ$). Which of the following statements are correct?\\(1) A soft sound is heard on the perpendicular bisector of the loudspeakers.\\(2) A loud sound is heard where the path difference is $\dfrac{\lambda}{2}$.\\(3) Along a line parallel to the line joining the loudspeakers, the distance between adjacent loud positions is about the same as when they are in phase.',
    st('123'), [st('1'), st('12'), st('13')], 'D',
    r'反相時，大聲和細聲的條件對調：程差 0 處（中垂線）相消，程差 $\dfrac{\lambda}{2}$ 處相長。整個圖樣只是移動了約半個間距，相鄰大聲位置的距離大致不變。',
    r'In antiphase the conditions for loud and soft are swapped: zero path difference (perpendicular bisector) gives destructive interference, and $\dfrac{\lambda}{2}$ gives constructive interference. The pattern is only shifted by about half a spacing, so the distance between adjacent loud positions is about the same.'))

# I9 中：聲速增加
Q.append(mc(2,
    SAME + r'一名學生沿與兩揚聲器連線平行的直線 XY 行走，量度相鄰兩個大聲位置的距離。在較熱的日子，空氣中的聲速較大。若訊號頻率及裝置不變，這個距離會怎樣？',
    SAMEE + r' A student walks along a line XY parallel to the line joining the loudspeakers and measures the distance between adjacent loud positions. On a hotter day, the speed of sound in air is larger. If the frequency and the set-up are unchanged, how does this distance change?',
    ('增加，因為波長較長', 'It increases, because the wavelength is longer'),
    [('減少，因為波長較短', 'It decreases, because the wavelength is shorter'),
     ('不變，因為頻率不變', 'It is unchanged, because the frequency is unchanged'),
     ('減少，因為聲波傳到 XY 所需時間較短', 'It decreases, because the sound takes a shorter time to reach XY')], 'A',
    r'$\lambda=\dfrac{v}{f}$，$v$ 增大而 $f$ 不變，$\lambda$ 增大；大聲位置的距離 $\propto\lambda$，所以增加。C：忽略了波長的改變。',
    r'$\lambda=\dfrac{v}{f}$: $v$ increases with $f$ unchanged, so $\lambda$ increases; the spacing of loud positions $\propto\lambda$, so it increases. C ignores the change in wavelength.'))

# I10 中：Δy = λD/a
f, a, D = 680, 1.5, 6.0
lam = V / f
dy = lam * D / a
Q.append(mc(2,
    SAME + r'兩個揚聲器相距 1.5 m，頻率為 680 Hz。直線 XY 與兩揚聲器的連線平行，相距 6.0 m。假設可用 $\Delta y=\dfrac{\lambda D}{a}$ 作近似計算，沿 XY 相鄰兩個大聲位置的距離約是多少？（%s）' % VS,
    SAMEE + r' The loudspeakers are 1.5 m apart and the frequency is 680 Hz. A line XY is parallel to the line joining the loudspeakers and 6.0 m from it. Assuming that $\Delta y=\dfrac{\lambda D}{a}$ can be used as an approximation, what is the approximate distance between adjacent loud positions along XY? (%s)' % VSE,
    sf(dy, 2) + ' m', [sf(dy / 2, 2) + ' m', sf(lam * a / D, 3) + ' m', sf(dy * 2, 2) + ' m'], 'B',
    r'$\lambda=\dfrac{340}{680}=0.50$ m；$\Delta y\approx\dfrac{\lambda D}{a}=\dfrac{0.50\times6.0}{1.5}=%s$ m（$D$ 只是 $a$ 的 4 倍，所以只是近似值）。A：誤把大聲與細聲位置的距離當作答案；C：$D$ 與 $a$ 對調；D：多乘 2。' % sf(dy, 2),
    r'$\lambda=\dfrac{340}{680}=0.50$ m; $\Delta y\approx\dfrac{\lambda D}{a}=\dfrac{0.50\times6.0}{1.5}=%s$ m ($D$ is only 4 times $a$, so this is only an approximation). A: the distance between a loud and an adjacent soft position; C: $D$ and $a$ swapped; D: an extra factor of 2.' % sf(dy, 2)))

# I11 中：令大聲位置距離增加
Q.append(mc(2,
    SAME + r'一名學生沿與兩揚聲器連線平行的直線行走。下列哪些改變會令相鄰兩個大聲位置的距離增加？\\(1) 提高聲音的頻率\\(2) 把兩個揚聲器移近一點\\(3) 沿離揚聲器較遠的一條平行線行走',
    SAMEE + r' A student walks along a line parallel to the line joining the loudspeakers. Which of the following changes would increase the distance between adjacent loud positions?\\(1) increasing the frequency of the sound\\(2) moving the two loudspeakers closer together\\(3) walking along a parallel line farther from the loudspeakers',
    st('23'), [st('2'), st('12'), st('123')], 'C',
    r'$\Delta y=\dfrac{\lambda D}{a}$。(1) 頻率提高，$\lambda$ 減小，$\Delta y$ 減小。(2) $a$ 減小，$\Delta y$ 增加。(3) $D$ 增加，$\Delta y$ 增加。',
    r'$\Delta y=\dfrac{\lambda D}{a}$. (1) A higher frequency gives a smaller $\lambda$, so $\Delta y$ decreases. (2) A smaller $a$ increases $\Delta y$. (3) A larger $D$ increases $\Delta y$.'))

# I12 中：把 S2 向後移
f, dsh = 680, 0.25
lam = V / f
Q.append(mc(2,
    SAME + r'頻率為 680 Hz，O 點在兩揚聲器的中垂線上，聽到大聲。若把 S$_2$ 沿 S$_2$O 方向向後（遠離 O）移 0.25 m，O 點的聲音會怎樣？（%s）' % VS,
    SAMEE + r' The frequency is 680 Hz. Point O is on the perpendicular bisector of the loudspeakers and a loud sound is heard there. If S$_2$ is moved back (away from O) by 0.25 m along the direction S$_2$O, what happens to the sound at O? (%s)' % VSE,
    (r'變為細聲，因為程差變為 $\dfrac{\lambda}{2}$', r'It becomes soft, because the path difference becomes $\dfrac{\lambda}{2}$'),
    [('仍是大聲，因為 O 仍在中垂線上', 'It is still loud, because O is still on the perpendicular bisector'),
     (r'仍是大聲，因為程差變為 $\lambda$', r'It is still loud, because the path difference becomes $\lambda$'),
     (r'變為細聲，因為程差變為 $\dfrac{\lambda}{4}$', r'It becomes soft, because the path difference becomes $\dfrac{\lambda}{4}$')], 'D',
    r'$\lambda=\dfrac{340}{680}=0.50$ m。S$_2$O 增加 0.25 m，程差 $=0.25$ m $=\dfrac{\lambda}{2}$，相消干涉。A：O 與兩個揚聲器的距離已不再相等。',
    r'$\lambda=\dfrac{340}{680}=0.50$ m. S$_2$O increases by 0.25 m, so the path difference $=0.25$ m $=\dfrac{\lambda}{2}$: destructive. A: O is no longer equidistant from the loudspeakers.'))
assert abs(dsh / lam - 0.5) < 1e-9

# I13 中：由第 2 個細聲位置求聲速
f, pd = 1700, 0.30
v = f * pd / 1.5
Q.append(mc(2,
    SAME + r'頻率為 1700 Hz。一名學生由中垂線上的 O 點沿直線移動咪高峰，在第二個最細聲的位置量得程差為 0.30 m。由此求得的聲速是多少？',
    SAMEE + r' The frequency is 1700 Hz. A student moves a microphone along a straight line from point O on the perpendicular bisector. At the second softest position, the path difference is measured to be 0.30 m. What is the speed of sound obtained?',
    sf(v, 3) + r' m s$^{-1}$', [sf(f * pd, 3) + r' m s$^{-1}$', sf(f * pd * 2, 4) + r' m s$^{-1}$', sf(f * pd / 3, 3) + r' m s$^{-1}$'], 'A',
    r'第 2 個細聲位置程差 $=1.5\lambda=0.30$ m，$\lambda=0.20$ m，$v=f\lambda=1700\times0.20=%s$ m s$^{-1}$。B：以 0.30 m 為 $\lambda$；C：以 0.30 m 為 $\dfrac{\lambda}{2}$；D：以 0.30 m 為 $3\lambda$。' % sf(v, 3),
    r'Second soft position: path difference $=1.5\lambda=0.30$ m, so $\lambda=0.20$ m and $v=f\lambda=1700\times0.20=%s$ m s$^{-1}$. B: 0.30 m taken as $\lambda$; C: 0.30 m taken as $\dfrac{\lambda}{2}$; D: 0.30 m taken as $3\lambda$.' % sf(v, 3)))

# I14 中：哪些頻率令該點細聲
pd = 1.7
ks = [pd / (V / ff) for ff in (300, 500, 800)]
Q.append(mc(2,
    SAME + r'Y 點的程差為 1.7 m。訊號產生器的頻率先後設定為下列數值，哪些頻率會令 Y 點聽到細聲？（%s）\\(1) 300 Hz\\(2) 500 Hz\\(3) 800 Hz' % VS,
    SAMEE + r' The path difference at point Y is 1.7 m. The signal generator is set in turn at the following frequencies. At which frequencies is a soft sound heard at Y? (%s)\\(1) 300 Hz\\(2) 500 Hz\\(3) 800 Hz' % VSE,
    st('12'), [st('1'), st('3'), st('123')], 'B',
    r'程差以波長計 $=\dfrac{1.7f}{340}$：300 Hz 得 %s、500 Hz 得 %s（半波長的奇數倍，細聲）；800 Hz 得 %s（整數倍，大聲）。' % (sf(ks[0], 2), sf(ks[1], 2), sf(ks[2], 2)),
    r'Path difference in wavelengths $=\dfrac{1.7f}{340}$: 300 Hz gives %s and 500 Hz gives %s (odd multiples of a half wavelength: soft); 800 Hz gives %s (a whole number: loud).' % (sf(ks[0], 2), sf(ks[1], 2), sf(ks[2], 2))))
assert abs(ks[0] - 1.5) < 1e-9 and abs(ks[1] - 2.5) < 1e-9 and abs(ks[2] - 4) < 1e-9

# I15 難：途經多少個細聲位置
f, pd = 1000, 1.36
k = pd / (V / f)
nq = int(k + 0.5)
Q.append(mc(3,
    SAME + r'頻率為 1000 Hz。一名學生由中垂線上的 O 點出發，沿與兩揚聲器連線平行的直線走到 R 點，R 點的程差為 1.36 m。由 O 走到 R 的途中（R 點本身除外），他經過多少個細聲位置？（%s）' % VS,
    SAMEE + r' The frequency is 1000 Hz. A student starts from point O on the perpendicular bisector and walks along a line parallel to the line joining the loudspeakers to point R, where the path difference is 1.36 m. How many soft positions does he pass on the way from O to R (excluding R itself)? (%s)' % VSE,
    str(nq), ['8', '3', '5'], 'C',
    r'$\lambda=0.34$ m，R 點程差 $=4\lambda$（大聲）。細聲位置程差為 $0.5\lambda$、$1.5\lambda$、$2.5\lambda$、$3.5\lambda$，共 4 個。A：把大聲和細聲位置一併計算；B、D：漏計或多計一個。',
    r'$\lambda=0.34$ m, so the path difference at R is $4\lambda$ (loud). Soft positions have path differences $0.5\lambda$, $1.5\lambda$, $2.5\lambda$, $3.5\lambda$: 4 in total. A: loud and soft positions counted together; B, D: one too few or too many.'))
assert abs(k - 4) < 1e-9 and nq == 4

# I16 難：移動 S2 逆向求頻率
dm, nmin = 0.75, 3
lam = dm / nmin
f = V / lam
Q.append(mc(3,
    SAME + r'咪高峰放在 P 點，起初錄得最大的聲音。一名學生把 S$_2$ 沿 S$_2$P 方向慢慢向後（遠離 P）移動 0.75 m，期間 P 點的聲音經過 3 次最細，移動完畢時 P 點再次錄得最大的聲音。聲音的頻率是多少？（%s）' % VS,
    SAMEE + r' A microphone at point P first records the loudest sound. A student slowly moves S$_2$ back (away from P) along the direction S$_2$P by 0.75 m. During this, the sound at P becomes softest 3 times, and at the end the sound at P is loudest again. What is the frequency of the sound? (%s)' % VSE,
    sf(f, 4) + ' Hz', [sf(V / dm, 3) + ' Hz', sf(2 * f, 4) + ' Hz', sf(V / (dm / 2), 3) + ' Hz'], 'D',
    r'每經過一次最細再回到最大，程差改變 $\lambda$；共經過 3 次最細，S$_2$P 增加 $3\lambda=0.75$ m，$\lambda=0.25$ m，$f=\dfrac{340}{0.25}=%s$ Hz。A：以 0.75 m 為 $\lambda$；B：以 0.75 m 為 $6\lambda$，波長減半；C：以 0.75 m 為 $2\lambda$。' % sf(f, 4),
    r'Each soft-then-loud cycle changes the path difference by $\lambda$. With 3 minima, S$_2$P increases by $3\lambda=0.75$ m, so $\lambda=0.25$ m and $f=\dfrac{340}{0.25}=%s$ Hz. A: 0.75 m taken as $\lambda$; B: 0.75 m taken as $6\lambda$, halving the wavelength; C: 0.75 m taken as $2\lambda$.' % sf(f, 4)))

# I17 難：頻率逐漸增加
pd = 0.51
f1 = V / (2 * pd)
f2 = 3 * f1
Q.append(mc(3,
    SAME + r'Z 點的程差為 0.51 m。把訊號產生器的頻率由很低的數值慢慢增加，Z 點在頻率為 %s Hz 時第一次聽到最細聲。頻率再增加，Z 點在哪個頻率第二次聽到最細聲？' % sf(f1, 3),
    SAMEE + r' The path difference at point Z is 0.51 m. The frequency of the signal generator is slowly increased from a very low value. The sound at Z is softest for the first time at %s Hz. At what frequency will the sound at Z be softest for the second time?' % sf(f1, 3),
    sf(f2, 4) + ' Hz', [sf(2 * f1, 3) + ' Hz', sf(1.5 * f1, 3) + ' Hz', sf(4 * f1, 4) + ' Hz'], 'A',
    r'第一次細聲：$0.51=\dfrac{\lambda_1}{2}$；第二次細聲：$0.51=\dfrac{3\lambda_2}{2}$，$\lambda_2=\dfrac{\lambda_1}{3}$，$f_2=3f_1=%s$ Hz。B：$2f_1$ 時程差 $=\lambda$，是大聲；C、D：倍數錯誤。' % sf(f2, 4),
    r'First minimum: $0.51=\dfrac{\lambda_1}{2}$; second minimum: $0.51=\dfrac{3\lambda_2}{2}$, so $\lambda_2=\dfrac{\lambda_1}{3}$ and $f_2=3f_1=%s$ Hz. B: at $2f_1$ the path difference is $\lambda$, which is loud; C, D: wrong multiples.' % sf(f2, 4)))
assert sf(f2, 4) == '1000'

# ---------------- SQ ----------------
# IS1 易
f, d1, d2 = 500, 4.30, 5.32
lam = V / f
pd = d2 - d1
Q.append(sq(1,
    SAME + r'聲音的頻率為 500 Hz。下圖顯示 P 點與兩個揚聲器的距離。（%s）' % VS,
    SAMEE + r' The frequency of the sound is 500 Hz. The figure shows the distances of point P from the two loudspeakers. (%s)' % VSE,
    [P(2, 2, r'求聲音的波長。', r'Find the wavelength of the sound.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{340}{500}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2), r'$\lambda=\dfrac{v}{f}=\dfrac{340}{500}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2), '1M+1A'),
     P(2, 2, r'求 P 點的程差，並以波長表示。', r'Find the path difference at P and express it in terms of the wavelength.',
       r'程差 $=5.32-4.30=%s$ m \quad 1A\\$=\dfrac{%s}{%s}\lambda=%s\lambda$ \quad 1A' % (sf(pd, 3), sf(pd, 3), sf(lam, 2), sf(pd / lam, 2)),
       r'Path difference $=5.32-4.30=%s$ m \quad 1A\\$=\dfrac{%s}{%s}\lambda=%s\lambda$ \quad 1A' % (sf(pd, 3), sf(pd, 3), sf(lam, 2), sf(pd / lam, 2)), '1A+1A'),
     P(2, 3, r'在 P 點聽到大聲還是細聲？解釋你的答案。', r'Is a loud or a soft sound heard at P? Explain your answer.',
       r'程差是半波長的奇數倍，兩列聲波反相到達 P \quad 1\\發生相消干涉，聽到細聲 \quad 1',
       r'The path difference is an odd number of half wavelengths, so the two waves arrive at P in antiphase \quad 1\\Destructive interference occurs, so a soft sound is heard \quad 1', '1+1')],
    **figs(spkfig, P=('P', 1.4), O=False, XY=False, d1='4.30 m', d2='5.32 m', xl=5.5)))
assert abs(pd / lam - 1.5) < 1e-9

# IS2 易
Q.append(sq(1,
    r'一名學生想示範聲波的干涉。她有兩個相同的揚聲器、一個訊號產生器及連接線。',
    r'A student wants to demonstrate the interference of sound. She has two identical loudspeakers, a signal generator and connecting wires.',
    [P(2, 3, r'描述她應如何安排儀器，以及應怎樣觀察干涉現象。', r'Describe how she should arrange the apparatus and how she should observe the interference.',
       r'把兩個揚聲器並排相隔約 1 m，連接到同一個訊號產生器（同相） \quad 1\\在揚聲器前方數米，沿與兩揚聲器連線平行的直線慢慢行走，留意聲音大、細交替 \quad 1',
       r'Place the two loudspeakers side by side about 1 m apart and connect them to the same signal generator (in phase) \quad 1\\Walk slowly along a line parallel to the line joining the loudspeakers a few metres in front, listening for alternate loud and soft sounds \quad 1', '1+1'),
     P(1, 2, r'在兩揚聲器的中垂線上，她會聽到大聲還是細聲？', r'Is a loud or a soft sound heard on the perpendicular bisector of the loudspeakers?',
       r'大聲（程差為零，相長干涉） \quad 1', r'Loud (zero path difference, constructive interference) \quad 1', '1'),
     P(2, 3, r'她發覺在細聲的位置仍可聽到微弱的聲音。提出兩個可能的原因。', r'She finds that a faint sound can still be heard at the soft positions. Suggest two possible reasons.',
       r'兩列聲波到達該處時振幅不相等（與兩揚聲器的距離不同） \quad 1\\附近的牆壁或地面反射聲音 \quad 1',
       r'The two waves arriving there have unequal amplitudes (different distances from the loudspeakers) \quad 1\\Sound is reflected from nearby walls or the ground \quad 1', '1+1')]))

# IS3 中：由第一個細聲位置求聲速（用程差直接計算）
a, D, f, w = 1.50, 5.00, 680, 1.70
yA = w / 2
AS1 = math.hypot(D, yA - a / 2)
AS2 = math.hypot(D, yA + a / 2)
pdA = AS2 - AS1
lam = 2 * pdA
v = f * lam
Q.append(sq(2,
    SAME + r'兩個揚聲器相距 1.50 m，頻率為 680 Hz。直線 XY 與兩揚聲器的連線平行，相距 5.00 m，O 點在中垂線上。一名學生在 O 點兩旁各找出第一個最細聲的位置 A 和 B，量得 AB $=1.70$ m（A 在 S$_1$ 的一方，A、B 與 O 的距離相等）。',
    SAMEE + r' The loudspeakers are 1.50 m apart and the frequency is 680 Hz. Line XY is parallel to the line joining the loudspeakers and 5.00 m from it; O is on the perpendicular bisector. On each side of O, a student finds the first softest position, A and B, and measures AB $=1.70$ m (A is on the side of S$_1$, and A and B are equidistant from O).',
    [P(2, 3, r'A 點的程差是多少（以波長 $\lambda$ 表示）？解釋為何 A 點聽到最細聲。', r'What is the path difference at A in terms of the wavelength $\lambda$? Explain why the softest sound is heard at A.',
       r'程差 $=\dfrac{\lambda}{2}$（第一個相消位置） \quad 1\\兩列聲波以反相到達 A，發生相消干涉 \quad 1',
       r'Path difference $=\dfrac{\lambda}{2}$ (the first destructive position) \quad 1\\The two waves arrive at A in antiphase, so destructive interference occurs \quad 1', '1+1'),
     P(2, 3, r'求 AS$_1$ 和 AS$_2$，從而求聲音的波長。', r'Find AS$_1$ and AS$_2$, and hence the wavelength of the sound.',
       r'OA $=0.85$ m：AS$_1=\sqrt{5.00^2+0.10^2}=%s$ m，AS$_2=\sqrt{5.00^2+1.60^2}=%s$ m \quad 1M\\程差 $=%s$ m $=\dfrac{\lambda}{2}$，$\lambda=%s$ m（接受 0.50 m） \quad 1A' % (sf(AS1, 4), sf(AS2, 4), sf(pdA, 3), sf(lam, 3)),
       r'OA $=0.85$ m: AS$_1=\sqrt{5.00^2+0.10^2}=%s$ m, AS$_2=\sqrt{5.00^2+1.60^2}=%s$ m \quad 1M\\Path difference $=%s$ m $=\dfrac{\lambda}{2}$, so $\lambda=%s$ m (accept 0.50 m) \quad 1A' % (sf(AS1, 4), sf(AS2, 4), sf(pdA, 3), sf(lam, 3)), '1M+1A'),
     P(1, 2, r'求空氣中的聲速。', r'Find the speed of sound in air.',
       r'$v=f\lambda=680\times%s=%s$ m s$^{-1}$（接受 338–340） \quad 1A' % (sf(lam, 3), sf(v, 3)), r'$v=f\lambda=680\times%s=%s$ m s$^{-1}$ (accept 338–340) \quad 1A' % (sf(lam, 3), sf(v, 3)), '1A')],
    **figs(spkfig, a='1.50 m', D='5.00 m', pts=[('A', 0.95), ('B', -0.95)], xl=5.5)))
assert sf(v, 3) == '338' and sf(lam, 3) == '0.498'

# IS4 中：振幅–位置線圖（用程差直接計算）
a, D, x1 = 1.0, 4.0, 1.2
P1S1 = math.hypot(D, x1 - a / 2)
P1S2 = math.hypot(D, x1 + a / 2)
lam = P1S2 - P1S1
f = V / lam
_cv = r'sqrt(2.0^2+1.6^2+2*2.0*1.6*cos(360*(sqrt(16+(\x+0.5)*(\x+0.5))-sqrt(16+(\x-0.5)*(\x-0.5)))/%.5f))' % lam
Q.append(sq(2,
    SAME + r'兩個揚聲器相距 1.0 m。一個接到示波器的咪高峰由中垂線上的 O 點出發，沿一條與兩揚聲器連線平行、相距 4.0 m 的直線向 S$_1$ 的一方移動。下圖顯示示波器波形的振幅與咪高峰離 O 點距離 $x$ 的關係。（%s）' % VS,
    SAMEE + r' The loudspeakers are 1.0 m apart. A microphone connected to a CRO starts from point O on the perpendicular bisector and moves towards the side of S$_1$ along a line parallel to the line joining the loudspeakers, 4.0 m from it. The graph shows how the amplitude of the trace varies with the distance $x$ of the microphone from O. (%s)' % VSE,
    [P(1, 2, r'由線圖讀出 O 點以外第一個大聲位置與 O 點的距離。', r'From the graph, read the distance from O of the first loud position other than O.',
       r'1.2 m \quad 1A', r'1.2 m \quad 1A', '1A'),
     P(3, 4, r'求該大聲位置與 S$_1$ 及 S$_2$ 的距離，從而求聲音的波長及頻率。', r'Find the distances of this loud position from S$_1$ and S$_2$, and hence the wavelength and the frequency of the sound.',
       r'與 S$_1$：$\sqrt{4.0^2+0.7^2}=%s$ m；與 S$_2$：$\sqrt{4.0^2+1.7^2}=%s$ m \quad 1M\\第一個大聲位置程差 $=\lambda=%s$ m \quad 1A\\$f=\dfrac{340}{%s}=%s$ Hz \quad 1A' % (sf(P1S1, 4), sf(P1S2, 4), sf(lam, 3), sf(lam, 3), sf(f, 3)),
       r'From S$_1$: $\sqrt{4.0^2+0.7^2}=%s$ m; from S$_2$: $\sqrt{4.0^2+1.7^2}=%s$ m \quad 1M\\At the first loud position, path difference $=\lambda=%s$ m \quad 1A\\$f=\dfrac{340}{%s}=%s$ Hz \quad 1A' % (sf(P1S1, 4), sf(P1S2, 4), sf(lam, 3), sf(lam, 3), sf(f, 3)), '1M+1A+1A'),
     P(2, 3, r'解釋為何在振幅最小的位置（約 $x=0.6$ m）振幅不是零。', r'Explain why the amplitude at the position of minimum amplitude (about $x=0.6$ m) is not zero.',
       r'該處兩列聲波反相到達，但與兩揚聲器的距離不同，振幅不相等 \quad 1\\兩者不能完全抵消（或有反射聲） \quad 1',
       r'The two waves arrive in antiphase there, but the distances from the loudspeakers differ, so the amplitudes are unequal \quad 1\\They cannot cancel completely (or there is reflected sound) \quad 1', '1+1')],
    **figs(graph, [], [], r'$x$ / m', r'amplitude / div', 3.0, 4.0, 0.2, 0.5, c=0.5,
           curve=_cv, pts=False, xfmt='%.1f', yfmt='%.1f')))
Q[-1]['fig_zh'] = graph('zh', [], [], r'$x$ / m', r'振幅 / 格', 3.0, 4.0, 0.2, 0.5, c=0.5,
                        curve=_cv, pts=False, xfmt='%.1f', yfmt='%.1f')
assert sf(f, 3) == '1190' and sf(lam, 3) == '0.285'

# IS5 中：反相
f, pd = 500, 0.34
lam = V / f
Q.append(sq(2,
    r'兩個揚聲器連接到同一個訊號產生器，發出 500 Hz 的聲音。一名學生把其中一個揚聲器的兩條接線對調。（%s）' % VS,
    r'Two loudspeakers are connected to the same signal generator and emit 500 Hz sound. A student reverses the two connecting wires of one loudspeaker. (%s)' % VSE,
    [P(1, 2, r'接線對調後，兩個揚聲器發出的聲波有甚麼相位關係？', r'After the wires are reversed, what is the phase relationship between the sound waves from the two loudspeakers?',
       r'反相（相位差 $180^\circ$） \quad 1', r'In antiphase (phase difference $180^\circ$) \quad 1', '1'),
     P(2, 3, r'在兩揚聲器的中垂線上會聽到大聲還是細聲？解釋你的答案。', r'Is a loud or a soft sound heard on the perpendicular bisector? Explain your answer.',
       r'程差為零，兩列聲波仍以反相到達 \quad 1\\相消干涉，細聲 \quad 1', r'The path difference is zero, so the waves still arrive in antiphase \quad 1\\Destructive interference: soft \quad 1', '1+1'),
     P(2, 3, r'某點的程差為 0.34 m。接線對調前和對調後，該點各聽到大聲還是細聲？', r'At a point the path difference is 0.34 m. Is a loud or a soft sound heard there before and after the wires are reversed?',
       r'$\lambda=\dfrac{340}{500}=%s$ m，程差 $=\dfrac{\lambda}{2}$ \quad 1\\對調前細聲，對調後大聲 \quad 1' % sf(lam, 2),
       r'$\lambda=\dfrac{340}{500}=%s$ m, path difference $=\dfrac{\lambda}{2}$ \quad 1\\Soft before, loud after \quad 1' % sf(lam, 2), '1+1')]))

# IS6 中：直角幾何
a, xP, f = 1.20, 1.60, 850
S2P = math.hypot(a, xP)
pd = S2P - xP
lam = V / f
fmin = V / (2 * pd)
Q.append(sq(2,
    SAME + r'兩個揚聲器相距 1.20 m，P 點在 S$_1$ 正前方 1.60 m 處（S$_1$P 垂直於 S$_1$S$_2$），如下圖所示。（%s）' % VS,
    SAMEE + r' The loudspeakers are 1.20 m apart. Point P is 1.60 m directly in front of S$_1$ (S$_1$P is perpendicular to S$_1$S$_2$), as shown. (%s)' % VSE,
    [P(2, 3, r'求 S$_2$P 及 P 點的程差。', r'Find S$_2$P and the path difference at P.',
       r'S$_2$P $=\sqrt{1.20^2+1.60^2}=%s$ m \quad 1A\\程差 $=%s-1.60=%s$ m \quad 1A' % (sf(S2P, 3), sf(S2P, 3), sf(pd, 2)),
       r'S$_2$P $=\sqrt{1.20^2+1.60^2}=%s$ m \quad 1A\\Path difference $=%s-1.60=%s$ m \quad 1A' % (sf(S2P, 3), sf(S2P, 3), sf(pd, 2)), '1A+1A'),
     P(2, 3, r'頻率為 850 Hz。P 點聽到大聲還是細聲？以計算支持你的答案。', r'The frequency is 850 Hz. Is a loud or a soft sound heard at P? Support your answer with calculations.',
       r'$\lambda=\dfrac{340}{850}=%s$ m，程差 $=\lambda$ \quad 1M\\相長干涉，大聲 \quad 1A' % sf(lam, 2),
       r'$\lambda=\dfrac{340}{850}=%s$ m, path difference $=\lambda$ \quad 1M\\Constructive interference: loud \quad 1A' % sf(lam, 2), '1M+1A'),
     P(2, 3, r'求令 P 點聽到細聲的最低頻率。', r'Find the lowest frequency that gives a soft sound at P.',
       r'最低頻率對應最長波長：$\dfrac{\lambda}{2}=0.40$ m，$\lambda=0.80$ m \quad 1M\\$f=\dfrac{340}{0.80}=%s$ Hz \quad 1A' % sf(fmin, 3),
       r'The lowest frequency corresponds to the longest wavelength: $\dfrac{\lambda}{2}=0.40$ m, $\lambda=0.80$ m \quad 1M\\$f=\dfrac{340}{0.80}=%s$ Hz \quad 1A' % sf(fmin, 3), '1M+1A')],
    **figs(spkfig, a='1.20 m', P=('P', 0.85), O=False, XY=False, d1='1.60 m', xl=4.2, cap=True)))
assert abs(S2P - 2.0) < 1e-9 and sf(fmin, 3) == '425'

# IS7 中：氣溫改變
pd, f0, v0, v1 = 0.825, 1000, 330, 350
k0 = pd / (v0 / f0)
k1 = pd / (v1 / f0)
fn = 2.5 * v1 / pd
Q.append(sq(2,
    SAME + r'頻率為 1000 Hz，W 點的程差為 0.825 m。某天早上空氣中的聲速為 330 m s$^{-1}$。',
    SAMEE + r' The frequency is 1000 Hz and the path difference at point W is 0.825 m. One morning the speed of sound in air is 330 m s$^{-1}$.',
    [P(2, 3, r'證明早上 W 點聽到細聲。', r'Show that a soft sound is heard at W in the morning.',
       r'$\lambda=\dfrac{330}{1000}=0.330$ m \quad 1M\\程差 $=\dfrac{0.825}{0.330}\lambda=%s\lambda$，半波長的奇數倍，所以細聲 \quad 1' % sf(k0, 2),
       r'$\lambda=\dfrac{330}{1000}=0.330$ m \quad 1M\\Path difference $=\dfrac{0.825}{0.330}\lambda=%s\lambda$, an odd number of half wavelengths, so soft \quad 1' % sf(k0, 2), '1M+1'),
     P(2, 3, r'中午氣溫較高，聲速增至 350 m s$^{-1}$。W 點仍然是細聲位置嗎？以計算支持你的答案。', r'At noon the air is warmer and the speed of sound rises to 350 m s$^{-1}$. Is W still a soft position? Support your answer with calculations.',
       r'$\lambda=0.350$ m，程差 $=%s\lambda$ \quad 1M\\不是半波長的奇數倍，所以 W 不再是細聲位置 \quad 1' % sf(k1, 3),
       r'$\lambda=0.350$ m, path difference $=%s\lambda$ \quad 1M\\Not an odd number of half wavelengths, so W is no longer a soft position \quad 1' % sf(k1, 3), '1M+1'),
     P(2, 3, r'中午時，要令 W 點再次成為程差 $2.5\lambda$ 的細聲位置，頻率應調至多少？', r'At noon, what frequency should be used so that W is again a soft position with a path difference of $2.5\lambda$?',
       r'$\lambda=\dfrac{0.825}{2.5}=0.330$ m \quad 1M\\$f=\dfrac{350}{0.330}=%s$ Hz \quad 1A' % sf(fn, 3),
       r'$\lambda=\dfrac{0.825}{2.5}=0.330$ m \quad 1M\\$f=\dfrac{350}{0.330}=%s$ Hz \quad 1A' % sf(fn, 3), '1M+1A')]))
assert abs(k0 - 2.5) < 1e-9 and sf(fn, 3) == '1060'

# IS8 難：移動揚聲器量度聲速（數據表）
f = 1650
sv = [0.10, 0.31, 0.52, 0.72]
lam = (sv[-1] - sv[0]) / 3
v = f * lam
Q.append(sq(3,
    r'一名學生用以下方法量度聲速：兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個訊號產生器，同相地發出 1650 Hz 的聲音，咪高峰放在前方的 P 點。S$_1$ 固定不動；她把 S$_2$ 沿 S$_2$P 方向慢慢向後（遠離 P）移動，並記錄 P 點聲音最細時 S$_2$ 移動的距離 $s$。起初（$s=0$）P 點與兩揚聲器的距離相等。結果如下表。',
    r'A student measures the speed of sound as follows. Two loudspeakers S$_1$ and S$_2$ are connected to the same signal generator and emit 1650 Hz sound in phase. A microphone is placed at point P in front of them. S$_1$ is fixed; she slowly moves S$_2$ back (away from P) along the direction S$_2$P and records the distance $s$ moved by S$_2$ each time the sound at P is softest. At first ($s=0$), P is equidistant from the two loudspeakers. The results are shown in the table.',
    [P(2, 3, r'解釋為何相鄰兩個最細聲位置之間，S$_2$ 移動的距離等於一個波長。', r'Explain why S$_2$ moves a distance of one wavelength between successive softest positions.',
       r'S$_2$ 向後移 $s$，P 點的程差增加 $s$ \quad 1\\程差每增加 $\lambda$，P 點才再次出現相消干涉 \quad 1',
       r'When S$_2$ moves back by $s$, the path difference at P increases by $s$ \quad 1\\Destructive interference recurs at P each time the path difference increases by $\lambda$ \quad 1', '1+1'),
     P(2, 3, r'利用第一個和最後一個讀數，求聲音的波長。', r'Using the first and the last readings, find the wavelength of the sound.',
       r'$3\lambda=0.72-0.10=0.62$ m \quad 1M\\$\lambda=%s$ m \quad 1A' % sf(lam, 3), r'$3\lambda=0.72-0.10=0.62$ m \quad 1M\\$\lambda=%s$ m \quad 1A' % sf(lam, 3), '1M+1A'),
     P(1, 2, r'求聲速。', r'Find the speed of sound.',
       r'$v=1650\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(lam, 3), sf(v, 3)), r'$v=1650\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(lam, 3), sf(v, 3)), '1A'),
     P(1, 2, r'第一個讀數 0.10 m 約等於多少個波長？這與理論是否相符？', r'The first reading 0.10 m is about how many wavelengths? Does this agree with theory?',
       r'約 $0.5\lambda$；相符，第一個相消位置程差為 $\dfrac{\lambda}{2}$ \quad 1', r'About $0.5\lambda$; yes, the first destructive position has a path difference of $\dfrac{\lambda}{2}$ \quad 1', '1')],
    **figs(tabfig, [('第幾次最細聲', 'Softest position no.', ['1', '2', '3', '4']),
                    ('$s$ / m', '$s$ / m', ['%.2f' % x for x in sv])])))
assert sf(v, 3) == '341'

# IS9 難：面對面揚聲器
f, Dsp = 500, 2.0
lam = V / f
xs = [(n + 0.5) * lam / 2 for n in range(10) if (n + 0.5) * lam < Dsp]
Q.append(sq(3,
    r'兩個揚聲器 S$_1$ 和 S$_2$ 相距 2.0 m，面對面放置，連接到同一個訊號產生器，同相地發出 500 Hz 的聲音。M 是 S$_1$S$_2$ 的中點。一名學生沿 S$_1$S$_2$ 由 M 向 S$_2$ 行走，如下圖所示。（%s）' % VS,
    r'Two loudspeakers S$_1$ and S$_2$, 2.0 m apart, face each other and are connected to the same signal generator, emitting 500 Hz sound in phase. M is the mid-point of S$_1$S$_2$. A student walks along S$_1$S$_2$ from M towards S$_2$, as shown. (%s)' % VSE,
    [P(2, 3, r'學生在 M 點右方 $x$ 處。證明該處的程差為 $2x$。', r'The student is at a distance $x$ to the right of M. Show that the path difference there is $2x$.',
       r'與 S$_1$ 的距離 $=1.0+x$，與 S$_2$ 的距離 $=1.0-x$ \quad 1\\程差 $=(1.0+x)-(1.0-x)=2x$ \quad 1',
       r'Distance from S$_1$ $=1.0+x$, distance from S$_2$ $=1.0-x$ \quad 1\\Path difference $=(1.0+x)-(1.0-x)=2x$ \quad 1', '1+1'),
     P(2, 3, r'求學生第一次聽到最細聲時與 M 的距離。', r'Find the distance from M at which the student first hears the softest sound.',
       r'$\lambda=\dfrac{340}{500}=%s$ m；$2x=\dfrac{\lambda}{2}$ \quad 1M\\$x=%s$ m \quad 1A' % (sf(lam, 2), sf(xs[0], 2)),
       r'$\lambda=\dfrac{340}{500}=%s$ m; $2x=\dfrac{\lambda}{2}$ \quad 1M\\$x=%s$ m \quad 1A' % (sf(lam, 2), sf(xs[0], 2)), '1M+1A'),
     P(2, 3, r'在 S$_1$ 與 S$_2$ 之間（不包括揚聲器本身）共有多少個最細聲的位置？', r'How many softest positions are there between S$_1$ and S$_2$ (excluding the loudspeakers themselves)?',
       r'程差 $2x$ 介乎 $-2.0$ m 與 $2.0$ m；細聲時 $|2x|=0.34$、$1.02$、$1.70$ m \quad 1M\\M 兩旁各 3 個，共 %d 個 \quad 1A' % (2 * len(xs)),
       r'The path difference $2x$ lies between $-2.0$ m and $2.0$ m; soft positions at $|2x|=0.34$, $1.02$, $1.70$ m \quad 1M\\3 on each side of M, %d in total \quad 1A' % (2 * len(xs)), '1M+1A')],
    **figs(facing)))
assert len(xs) == 3 and sf(xs[0], 2) == '0.17'

# IS10 難：示波器振幅與疊加
Q.append(sq(3,
    SAME + r'P 點和 Q 點在直線 XY 上：P 點是大聲位置（程差 $\lambda$），Q 點是細聲位置（程差 $\dfrac{\lambda}{2}$）。一個接到示波器的咪高峰用來量度聲音的振幅（以示波器波形的振幅表示，單位為格）。只開 S$_1$ 時，P 點和 Q 點的振幅都是 2.0 格；只開 S$_2$ 時，振幅也都是 2.0 格。',
    SAMEE + r' Points P and Q are on line XY: P is a loud position (path difference $\lambda$) and Q is a soft position (path difference $\dfrac{\lambda}{2}$). A microphone connected to a CRO measures the amplitude of the sound (as the amplitude of the trace, in div). With only S$_1$ on, the amplitude at both P and Q is 2.0 div; with only S$_2$ on, it is also 2.0 div at both points.',
    [P(2, 2, r'兩個揚聲器同時開啟。預測 P 點和 Q 點的振幅。', r'Both loudspeakers are switched on. Predict the amplitudes at P and Q.',
       r'P：$2.0+2.0=4.0$ 格 \quad 1A\\Q：$2.0-2.0=0$ \quad 1A', r'P: $2.0+2.0=4.0$ div \quad 1A\\Q: $2.0-2.0=0$ \quad 1A', '1A+1A'),
     P(2, 2, r'S$_2$ 換成一個較細聲的揚聲器，只開它時 P、Q 兩點的振幅都是 1.2 格。兩個揚聲器同時開啟時，P 點和 Q 點的振幅各是多少？', r'S$_2$ is replaced by a quieter loudspeaker, giving an amplitude of 1.2 div at both P and Q when it alone is on. With both loudspeakers on, what are the amplitudes at P and Q?',
       r'P：$2.0+1.2=3.2$ 格 \quad 1A\\Q：$2.0-1.2=0.8$ 格 \quad 1A', r'P: $2.0+1.2=3.2$ div \quad 1A\\Q: $2.0-1.2=0.8$ div \quad 1A', '1A+1A'),
     P(1, 2, r'利用 (b) 解釋為何實際實驗中細聲位置通常不是完全寂靜。', r'Use (b) to explain why soft positions in real experiments are usually not completely silent.',
       r'到達細聲位置的兩列聲波振幅通常不相等，相消後仍有剩餘振幅 \quad 1', r'The two waves arriving at a soft position usually have unequal amplitudes, so some amplitude remains after cancellation \quad 1', '1'),
     P(1, 2, r'把 (a) 的裝置中 S$_2$ 的接線對調（反相），兩個揚聲器同時開啟，P 點的振幅是多少？', r'In the set-up of (a), the connections of S$_2$ are reversed (antiphase) and both loudspeakers are on. What is the amplitude at P?',
       r'0（P 點變為相消干涉） \quad 1A', r'0 (destructive interference at P) \quad 1A', '1A')],
    **figs(spkfig, pts=[('P', 1.55), ('Q', 0.78)], xl=5.5)))

# ---------------- S ----------------
f, pd = 500, 1.02
lam = V / f
Q.append(s(1, 2, 3,
    SAME + r'頻率為 500 Hz，某點的程差為 1.02 m。判斷該點聽到大聲還是細聲。（%s）' % VS,
    SAMEE + r' The frequency is 500 Hz and the path difference at a point is 1.02 m. Determine whether a loud or a soft sound is heard there. (%s)' % VSE,
    r'$\lambda=\dfrac{340}{500}=%s$ m \quad 1M\\程差 $=\dfrac{1.02}{%s}\lambda=%s\lambda$，細聲 \quad 1A' % (sf(lam, 2), sf(lam, 2), sf(pd / lam, 2)),
    r'$\lambda=\dfrac{340}{500}=%s$ m \quad 1M\\Path difference $=\dfrac{1.02}{%s}\lambda=%s\lambda$: soft \quad 1A' % (sf(lam, 2), sf(lam, 2), sf(pd / lam, 2))))

pd = 0.25
f = V / (2 * pd)
Q.append(s(1, 2, 3,
    SAME + r'一名學生由中垂線出發沿直線行走，在第一個最細聲的位置量得程差為 0.25 m。求聲音的頻率。（%s）' % VS,
    SAMEE + r' A student walks along a straight line from the perpendicular bisector. At the first softest position, the path difference is 0.25 m. Find the frequency of the sound. (%s)' % VSE,
    r'$\dfrac{\lambda}{2}=0.25$ m，$\lambda=0.50$ m \quad 1M\\$f=\dfrac{340}{0.50}=%s$ Hz \quad 1A' % sf(f, 3),
    r'$\dfrac{\lambda}{2}=0.25$ m, $\lambda=0.50$ m \quad 1M\\$f=\dfrac{340}{0.50}=%s$ Hz \quad 1A' % sf(f, 3)))

f = 1250
lam = V / f
Q.append(s(1, 2, 3,
    SAME + r'頻率為 1250 Hz。求中垂線旁第二個大聲位置（中垂線上的大聲位置不計算在內）的程差。（%s）' % VS,
    SAMEE + r' The frequency is 1250 Hz. Find the path difference at the second loud position beside the perpendicular bisector (not counting the loud position on the bisector). (%s)' % VSE,
    r'$\lambda=\dfrac{340}{1250}=%s$ m \quad 1M\\程差 $=2\lambda=%s$ m \quad 1A' % (sf(lam, 3), sf(2 * lam, 3)),
    r'$\lambda=\dfrac{340}{1250}=%s$ m \quad 1M\\Path difference $=2\lambda=%s$ m \quad 1A' % (sf(lam, 3), sf(2 * lam, 3))))

f, a, D = 1700, 0.80, 4.0
lam = V / f
dy = lam * D / a
Q.append(s(2, 2, 3,
    SAME + r'兩個揚聲器相距 0.80 m，頻率為 1700 Hz。假設可用 $\Delta y=\dfrac{\lambda D}{a}$ 作近似計算，求在與兩揚聲器連線平行、相距 4.0 m 的直線上，相鄰兩個大聲位置的距離（約值）。（%s）' % VS,
    SAMEE + r' The loudspeakers are 0.80 m apart and the frequency is 1700 Hz. Assuming that $\Delta y=\dfrac{\lambda D}{a}$ can be used as an approximation, find the approximate distance between adjacent loud positions on a line parallel to the line joining the loudspeakers and 4.0 m from it. (%s)' % VSE,
    r'$\lambda=\dfrac{340}{1700}=0.20$ m \quad 1M\\$\Delta y\approx\dfrac{\lambda D}{a}=\dfrac{0.20\times4.0}{0.80}=%s$ m \quad 1A' % sf(dy, 2),
    r'$\lambda=\dfrac{340}{1700}=0.20$ m \quad 1M\\$\Delta y\approx\dfrac{\lambda D}{a}=\dfrac{0.20\times4.0}{0.80}=%s$ m \quad 1A' % sf(dy, 2)))

d1, d2 = 5.10, 5.95
lam = 2 * (d2 - d1)
f = V / lam
Q.append(s(2, 2, 3,
    SAME + r'R 點與 S$_1$、S$_2$ 的距離分別為 5.10 m 和 5.95 m。R 點是中垂線旁的第一個最細聲位置。求聲音的頻率。（%s）' % VS,
    SAMEE + r' Point R is 5.10 m from S$_1$ and 5.95 m from S$_2$. R is the first softest position beside the perpendicular bisector. Find the frequency of the sound. (%s)' % VSE,
    r'程差 $=0.85$ m $=\dfrac{\lambda}{2}$，$\lambda=%s$ m \quad 1M\\$f=\dfrac{340}{%s}=%s$ Hz \quad 1A' % (sf(lam, 3), sf(lam, 3), sf(f, 3)),
    r'Path difference $=0.85$ m $=\dfrac{\lambda}{2}$, so $\lambda=%s$ m \quad 1M\\$f=\dfrac{340}{%s}=%s$ Hz \quad 1A' % (sf(lam, 3), sf(lam, 3), sf(f, 3))))
assert sf(f, 3) == '200'

pd = 0.60
fa_, fb_ = V / (2 * pd), V / (2 * pd / 3)
Q.append(s(2, 3, 4,
    SAME + r'某點的程差為 0.60 m。求令該點聽到細聲的最低兩個頻率。（%s）' % VS,
    SAMEE + r' The path difference at a point is 0.60 m. Find the two lowest frequencies that give a soft sound there. (%s)' % VSE,
    r'細聲：$0.60=\dfrac{\lambda}{2}$ 或 $\dfrac{3\lambda}{2}$ \quad 1M\\$\lambda=1.20$ m，$f=%s$ Hz \quad 1A\\$\lambda=0.40$ m，$f=%s$ Hz \quad 1A' % (sf(fa_, 3), sf(fb_, 3)),
    r'Soft: $0.60=\dfrac{\lambda}{2}$ or $\dfrac{3\lambda}{2}$ \quad 1M\\$\lambda=1.20$ m, $f=%s$ Hz \quad 1A\\$\lambda=0.40$ m, $f=%s$ Hz \quad 1A' % (sf(fa_, 3), sf(fb_, 3))))
assert sf(fa_, 3) == '283' and sf(fb_, 3) == '850'

dm = 0.17
lam = 2 * dm
f = V / lam
Q.append(s(3, 3, 4,
    SAME + r'P 點起初聽到大聲（程差為零）。把 S$_2$ 沿 S$_2$P 方向向後（遠離 P）移動，移動 0.17 m 時 P 點第一次變為最細聲。求聲音的頻率，並求 S$_2$ 須再向後移多少，P 點才再次聽到最大聲。（%s）' % VS,
    SAMEE + r' At first a loud sound is heard at point P (zero path difference). S$_2$ is moved back (away from P) along the direction S$_2$P. When it has moved 0.17 m, the sound at P becomes softest for the first time. Find the frequency of the sound, and how much farther S$_2$ must be moved back for the sound at P to be loudest again. (%s)' % VSE,
    r'$\dfrac{\lambda}{2}=0.17$ m，$\lambda=0.34$ m \quad 1M\\$f=\dfrac{340}{0.34}=%s$ Hz \quad 1A\\再移 $\dfrac{\lambda}{2}=0.17$ m \quad 1A' % sf(f, 4),
    r'$\dfrac{\lambda}{2}=0.17$ m, $\lambda=0.34$ m \quad 1M\\$f=\dfrac{340}{0.34}=%s$ Hz \quad 1A\\A further $\dfrac{\lambda}{2}=0.17$ m \quad 1A' % sf(f, 4)))

# =====================================================================
# 聲速與回聲 echo：MC 16、SQ 10、S 6
# =====================================================================
T = 'echo'


def person(x, y=0):
    """簡單人像（(x,y) 為腳底）。"""
    return (r'\draw[thick] (%.3f,%.3f) circle (0.14);' % (x, y + 1.06) +
            r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
                x, y + 0.92, x, y + 0.42, x, y + 0.42, x - 0.17, y, x, y + 0.42, x + 0.17, y, x - 0.22, y + 0.72, x + 0.22, y + 0.72))


def hatchwall(x, y0, y1, side='right', w=0.3):
    s = 1 if side == 'right' else -1
    b = r'\draw[line width=1.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y0, x, y1)
    yy = y0 + 0.05
    while yy < y1 - 0.15:
        b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, yy, x + s * w, yy + 0.2)
        yy += 0.2
    return b


def wallfig(L, d):
    b = PIC + r'\draw (-0.6,0) -- (6.4,0);' + person(0) + hatchwall(6, 0, 1.9)
    b += r'\node[above] at (6.15,1.9) {%s};' % SPK[L]['wall']
    b += r'\draw[gray] (0,-0.1) -- (0,-0.55) (6,-0.1) -- (6,-0.55);' + dimh(0, 6, -0.45, d)
    return b + END


def cliffs(L, dX, dXY):
    t = SPK[L]
    xp = 8 * float(dX.split()[0]) / float(dXY.split()[0])
    b = PIC + r'\draw (0,0) -- (8,0);' + hatchwall(0, 0, 2.0, 'left') + hatchwall(8, 0, 2.0)
    b += r'\node[above] at (-0.15,2.0) {%s X}; \node[above] at (8.15,2.0) {%s Y};' % (t['cliff'], t['cliff'])
    b += person(xp)
    b += r'\draw[gray] (0,-0.1) -- (0,-1.15) (%.3f,-0.1) -- (%.3f,-0.6) (8,-0.1) -- (8,-1.15);' % (xp, xp)
    b += dimh(0, xp, -0.45, dX) + dimh(0, 8, -1.05, dXY)
    b += r'\node[font=\footnotesize] at (4,-1.8) {%s};' % ('不按比例' if L == 'zh' else 'not to scale')
    return b + END


def shipfig(L, v):
    t = SPK[L]
    b = PIC + r'\fill[gray!15] (-0.5,-0.6) rectangle (7.0,0); \draw (-0.5,0) -- (7.0,0);'
    b += r'\draw[thick,fill=white] (0.2,0.0) -- (0.4,-0.3) -- (2.0,-0.3) -- (2.3,0.25) -- (0.0,0.25) -- cycle;'
    b += r'\draw[thick,fill=white] (0.7,0.25) rectangle (1.5,0.7);'
    b += arr(2.5, 0.95, 3.7, 0.95, 'thick') + r'\node[above] at (3.1,1.0) {%s};' % v
    b += r'\draw[line width=1.4pt] (7.0,-0.6) -- (7.0,2.3);'
    yy = -0.55
    while yy < 2.15:
        b += r'\draw[line width=0.4pt] (7.0,%.3f) -- (7.3,%.3f);' % (yy, yy + 0.2)
        yy += 0.2
    b += r'\node[above] at (7.15,2.3) {%s};' % t['cliff']
    b += r'\node[font=\footnotesize] at (3.3,-0.95) {%s};' % ('不按比例' if L == 'zh' else 'not to scale')
    return b + END


# E1 易
d = 289
t = 2 * d / V
Q.append(mc(1,
    r'一名學生站在一幅懸崖前 289 m 處大叫。他大叫後多久聽到回聲？（%s）' % VS,
    r'A student stands 289 m in front of a cliff and shouts. How long after shouting does he hear the echo? (%s)' % VSE,
    sf(t, 2) + ' s', [sf(t / 2, 2) + ' s', sf(2 * t, 2) + ' s', sf(V / d, 3) + ' s'], 'A',
    r'聲音來回共走 $2\times289=578$ m，$t=\dfrac{578}{340}=%s$ s。B：忘記來回；C：多乘 2；D：把 $\dfrac{340}{289}$ 當作時間。' % sf(t, 2),
    r'The sound travels $2\times289=578$ m there and back, so $t=\dfrac{578}{340}=%s$ s. B: the return trip is forgotten; C: an extra factor of 2; D: $\dfrac{340}{289}$ taken as the time.' % sf(t, 2)))

# E2 易
t, vw = 0.36, 1500
dep = vw * t / 2
Q.append(mc(1,
    r'一艘船向海床發出聲納脈衝，0.36 s 後收到回聲。海水中的聲速為 1500 m s$^{-1}$。海水有多深？',
    r'A ship sends a sonar pulse towards the seabed and receives the echo 0.36 s later. The speed of sound in sea water is 1500 m s$^{-1}$. How deep is the water?',
    sf(dep, 3) + ' m', [sf(2 * dep, 3) + ' m', sf(dep / 2, 3) + ' m', sf(V * t / 2, 3) + ' m'], 'B',
    r'深度 $=\dfrac{vt}{2}=\dfrac{1500\times0.36}{2}=%s$ m。A：忘記除以 2；C：多除一次 2；D：誤用空氣中的聲速。' % sf(dep, 3),
    r'Depth $=\dfrac{vt}{2}=\dfrac{1500\times0.36}{2}=%s$ m. A: not divided by 2; C: divided by 2 twice; D: the speed in air is used.' % sf(dep, 3)))

# E3 易：兩個咪高峰
dd, tt = 1.20, 3.5e-3
v = dd / tt
Q.append(mc(1,
    r'兩個咪高峰 A 和 B 相距 1.20 m，分別接到電子計時器的「開始」和「停止」端。一名學生在 A 的外側（A、B 和聲源在同一直線上）敲擊兩塊木塊，計時器讀數為 3.5 ms。求得的聲速是多少？',
    r'Two microphones A and B, 1.20 m apart, are connected to the "start" and "stop" terminals of an electronic timer. A student claps two wooden blocks beyond A (A, B and the source in a straight line). The timer reads 3.5 ms. What is the speed of sound obtained?',
    sf(v, 3) + r' m s$^{-1}$', [sf(2 * v, 3) + r' m s$^{-1}$', sf(v / 2, 3) + r' m s$^{-1}$', sf(dd / 3.5, 3) + r' m s$^{-1}$'], 'C',
    r'聲音由 A 傳到 B 用了 3.5 ms：$v=\dfrac{1.20}{3.5\times10^{-3}}=%s$ m s$^{-1}$。A：誤以為是回聲而把距離加倍；B：把距離除以 2；D：沒有把 ms 換成 s。' % sf(v, 3),
    r'The sound takes 3.5 ms to travel from A to B: $v=\dfrac{1.20}{3.5\times10^{-3}}=%s$ m s$^{-1}$. A: distance doubled as if it were an echo; B: distance halved; D: ms not converted to s.' % sf(v, 3)))

# E4 易
Q.append(mc(1,
    r'一名學生站在牆前 20 m 處拍手，用秒錶量度拍手至聽到回聲的時間，從而求聲速。這個方法的主要問題是甚麼？',
    r'A student stands 20 m in front of a wall, claps, and uses a stopwatch to time the interval between the clap and the echo in order to find the speed of sound. What is the main problem with this method?',
    ('要量度的時間太短，與人的反應時間相若', 'The time to be measured is too short and is comparable to human reaction time'),
    [('聲音被牆壁反射後速率減慢', 'The sound slows down after reflection by the wall'),
     ('回聲的頻率比原來的聲音低', 'The echo has a lower frequency than the original sound'),
     ('聲音來回的距離不相等', 'The distances travelled by the sound there and back are unequal')], 'D',
    r'回聲時間只有 $\dfrac{40}{340}\approx0.12$ s，與反應時間（約 0.2 s）相若，百分誤差很大。反射不會改變聲速或頻率。',
    r'The echo time is only $\dfrac{40}{340}\approx0.12$ s, comparable to reaction time (about 0.2 s), so the percentage error is very large. Reflection does not change the speed or the frequency.'))

# E5 易：雷聲
t = 5.0
d = V * t
Q.append(mc(1,
    r'一名學生看見閃電後 5.0 s 聽到雷聲。閃電發生的地方離他約多遠？（%s；光的傳播時間可忽略不計）' % VS,
    r'A student hears thunder 5.0 s after seeing a lightning flash. About how far away is the lightning? (%s; the travel time of light is negligible)' % VSE,
    sf(d, 3) + ' m', [sf(d / 2, 3) + ' m', sf(2 * d, 3) + ' m', sf(V / t, 3) + ' m'], 'A',
    r'雷聲只走單程：$d=vt=340\times5.0=%s$ m。B：誤當作回聲而除以 2；C：多乘 2；D：$\dfrac{340}{5.0}$。' % sf(d, 3),
    r'The thunder travels one way only: $d=vt=340\times5.0=%s$ m. B: halved as if it were an echo; C: an extra factor of 2; D: $\dfrac{340}{5.0}$.' % sf(d, 3)))

# E6 中：汽車遠離懸崖
u, t = 15, 2.0
d0 = (V * t - u * t) / 2
Q.append(mc(2,
    r'一輛汽車以 15 m s$^{-1}$ 沿直路駛離一幅懸崖。司機響號，2.0 s 後聽到由懸崖反射的回聲。響號時汽車與懸崖相距多遠？（%s）' % VS,
    r'A car moves away from a cliff along a straight road at 15 m s$^{-1}$. The driver sounds the horn and hears the echo from the cliff 2.0 s later. How far was the car from the cliff when the horn was sounded? (%s)' % VSE,
    sf(d0, 3) + ' m', [sf(V * t / 2, 3) + ' m', sf((V * t + u * t) / 2, 3) + ' m', sf(V * t, 3) + ' m'], 'B',
    r'聲音走的距離 $=d+(d+15\times2.0)=340\times2.0$，$2d+30=680$，$d=%s$ m。A：忽略汽車的移動；C：把汽車當作駛向懸崖；D：沒有除以 2。' % sf(d0, 3),
    r'Distance travelled by the sound $=d+(d+15\times2.0)=340\times2.0$, so $2d+30=680$ and $d=%s$ m. A: the motion of the car is ignored; C: the car is treated as moving towards the cliff; D: not divided by 2.' % sf(d0, 3)))
assert d0 == 325

# E7 中：與回聲同步拍手
dw, n, tt = 50, 21, 6.0
iv = tt / (n - 1)
v = 2 * dw / iv
Q.append(mc(2,
    r'一名學生站在牆前 50 m 處拍手，調節節奏使每下拍手剛好與上一下拍手的回聲同時發生。另一名學生量得由第 1 下至第 21 下拍手共歷時 6.0 s。求得的聲速是多少？',
    r'A student stands 50 m in front of a wall and claps, adjusting the rhythm so that each clap coincides with the echo of the previous clap. Another student finds that the time from the 1st clap to the 21st clap is 6.0 s. What is the speed of sound obtained?',
    sf(v, 3) + r' m s$^{-1}$', [sf(2 * dw / (tt / 21), 3) + r' m s$^{-1}$', sf(2 * dw / (tt / 19), 3) + r' m s$^{-1}$', sf(dw / iv, 3) + r' m s$^{-1}$'], 'C',
    r'21 下拍手有 20 個間隔：每個間隔 $=\dfrac{6.0}{20}=0.30$ s，等於回聲時間。$v=\dfrac{2\times50}{0.30}=%s$ m s$^{-1}$。A：除以 21；B：除以 19；D：忘記來回。' % sf(v, 3),
    r'21 claps give 20 intervals: each interval $=\dfrac{6.0}{20}=0.30$ s, equal to the echo time. $v=\dfrac{2\times50}{0.30}=%s$ m s$^{-1}$. A: divided by 21; B: divided by 19; D: the return trip is forgotten.' % sf(v, 3)))

# E8 中：超聲波掃描（示波器脈衝）
x0, x1, tbv, vb = 1.0, 6.2, 10e-6, 1540
tt = (x1 - x0) * tbv
dep = vb * tt / 2
Q.append(mc(2,
    r'醫學超聲波掃描器向人體發出一個脈衝。示波器顯示發出的脈衝及由一個器官表面反射的回聲，如下圖所示。人體軟組織中的聲速為 1540 m s$^{-1}$。器官表面在皮膚下多深？',
    r'A medical ultrasound scanner sends a pulse into the body. A CRO displays the transmitted pulse and the echo from the surface of an organ, as shown. The speed of sound in soft tissue is 1540 m s$^{-1}$. How deep below the skin is the surface of the organ?',
    sf(dep * 100, 2) + ' cm', [sf(2 * dep * 100, 2) + ' cm', sf(V * tt / 2 * 100, 2) + ' cm', sf(dep * 1000, 2) + ' cm'], 'D',
    r'時間 $=(6.2-1.0)\times10=52\ \mu\text{s}$；深度 $=\dfrac{1540\times52\times10^{-6}}{2}=%s$ m $=%s$ cm。A：沒有除以 2；B：誤用空氣中的聲速；C：單位換算錯誤。' % (sf(dep, 2), sf(dep * 100, 2)),
    r'Time $=(6.2-1.0)\times10=52\ \mu\text{s}$; depth $=\dfrac{1540\times52\times10^{-6}}{2}=%s$ m $=%s$ cm. A: not divided by 2; B: the speed in air is used; C: wrong unit conversion.' % (sf(dep, 2), sf(dep * 100, 2)),
    **figs(cro, [dict(k='pulse', at=[(x0, 3.0), (x1, 1.6)])], tb=r'10 $\mu$s/div')))
assert sf(dep * 100, 2) == '4.0'

# E9 難：兩幅懸崖的第三個回聲
t1, t2 = 1.2, 2.0
t3 = t1 + t2
Q.append(mc(3,
    r'一名學生站在兩幅平行懸崖之間（不在正中）開了一槍，1.2 s 後聽到第一個回聲，2.0 s 後聽到第二個回聲。他會在開槍後多久聽到第三個回聲（聲音先後被兩幅懸崖各反射一次）？',
    r'A student standing between two parallel cliffs (not at the middle) fires a gun. He hears the first echo 1.2 s later and the second echo 2.0 s later. How long after firing will he hear the third echo (the sound reflected once by each cliff)?',
    sf(t3, 2) + ' s', ['2.8 s', '4.0 s', '2.4 s'], 'A',
    r'設他與兩幅懸崖的距離為 $d_1$、$d_2$：$\dfrac{2d_1}{v}=1.2$ s，$\dfrac{2d_2}{v}=2.0$ s。第三個回聲的路程 $=2d_1+2d_2$，時間 $=1.2+2.0=%s$ s。B：$2.0+0.8$；C：$2\times2.0$；D：$2\times1.2$。' % sf(t3, 2),
    r'Let his distances from the cliffs be $d_1$ and $d_2$: $\dfrac{2d_1}{v}=1.2$ s and $\dfrac{2d_2}{v}=2.0$ s. The third echo travels $2d_1+2d_2$, so the time $=1.2+2.0=%s$ s. B: $2.0+0.8$; C: $2\times2.0$; D: $2\times1.2$.' % sf(t3, 2)))

# E10 中：魚群與海床
tf, tb_, vw = 0.12, 0.40, 1500
h = vw * (tb_ - tf) / 2
Q.append(mc(2,
    r'一艘漁船的聲納向下發出脈衝，0.12 s 後收到由魚群反射的回聲，0.40 s 後收到由海床反射的回聲。海水中的聲速為 1500 m s$^{-1}$。魚群在海床上方多高？',
    r'The sonar of a fishing boat sends a pulse downwards. It receives an echo from a shoal of fish 0.12 s later and an echo from the seabed 0.40 s later. The speed of sound in sea water is 1500 m s$^{-1}$. How high above the seabed is the shoal?',
    sf(h, 3) + ' m', [sf(2 * h, 3) + ' m', sf(h / 2, 3) + ' m', sf(V * (tb_ - tf) / 2, 3) + ' m'], 'B',
    r'魚群深 $\dfrac{1500\times0.12}{2}=90$ m，海床深 $\dfrac{1500\times0.40}{2}=300$ m，相差 %s m。A：沒有除以 2；C：多除一次 2；D：誤用空氣中的聲速。' % sf(h, 3),
    r'Fish depth $=\dfrac{1500\times0.12}{2}=90$ m, seabed depth $=\dfrac{1500\times0.40}{2}=300$ m, difference %s m. A: not divided by 2; C: divided by 2 twice; D: the speed in air is used.' % sf(h, 3)))

# E11 中：誤差分析
Q.append(mc(2,
    r'一名學生用回聲法量度聲速：她量度自己與牆的距離 $d$，再用秒錶量度拍手至聽到回聲的時間 $t$，用 $v=\dfrac{2d}{t}$ 計算。她得出的聲速比真正數值大。下列哪些可能是原因？\\(1) 量得的距離 $d$ 比真正距離長\\(2) 她拍手後遲了按下秒錶開始計時，但聽到回聲時立即停表\\(3) 她拍手時立即開始計時，但聽到回聲後遲了停表',
    r'A student measures the speed of sound by the echo method. She measures her distance $d$ from a wall and uses a stopwatch to time the interval $t$ between a clap and its echo, then calculates $v=\dfrac{2d}{t}$. Her value is larger than the true value. Which of the following may be the reasons?\\(1) the measured distance $d$ is longer than the true distance\\(2) she starts the stopwatch late after the clap but stops it at once when the echo is heard\\(3) she starts the stopwatch at once when clapping but stops it late after hearing the echo',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'$v=\dfrac{2d}{t}$：$d$ 偏大或 $t$ 偏小都會令 $v$ 偏大。(1) $d$ 偏大；(2) 遲了開始，$t$ 偏小；(3) 遲了停表，$t$ 偏大，$v$ 偏小。',
    r'$v=\dfrac{2d}{t}$: a larger $d$ or a smaller $t$ gives a larger $v$. (1) $d$ too large; (2) a late start gives $t$ too small; (3) a late stop gives $t$ too large, so $v$ too small.'))

# E12 中：兩個咪高峰的相位法
f, dm = 1700, 0.20
v = f * dm
Q.append(mc(2,
    r'一個揚聲器發出 1.70 kHz 的聲音。兩個咪高峰 A 和 B 與揚聲器在同一直線上，分別接到雙線示波器，起初兩條波形同相。把 B 慢慢移離揚聲器，移動 0.20 m 時兩條波形第一次再次同相。求聲速。',
    r'A loudspeaker emits sound of 1.70 kHz. Two microphones A and B, in line with the loudspeaker, are connected to a double-beam CRO, and at first the two traces are in phase. B is moved slowly away from the loudspeaker, and after it has moved 0.20 m the traces are in phase again for the first time. Find the speed of sound.',
    sf(v, 3) + r' m s$^{-1}$', [sf(2 * v, 3) + r' m s$^{-1}$', sf(v / 2, 3) + r' m s$^{-1}$', sf(f / dm, 2) + r' m s$^{-1}$'], 'D',
    r'兩條波形再次同相時，B 移動了一個波長：$\lambda=0.20$ m，$v=f\lambda=1700\times0.20=%s$ m s$^{-1}$。A：以 0.20 m 為 $\dfrac{\lambda}{2}$；B：以 0.20 m 為 $2\lambda$；C：$\dfrac{f}{\lambda}$。' % sf(v, 3),
    r'When the traces are in phase again, B has moved one wavelength: $\lambda=0.20$ m, $v=f\lambda=1700\times0.20=%s$ m s$^{-1}$. A: 0.20 m taken as $\dfrac{\lambda}{2}$; B: 0.20 m taken as $2\lambda$; C: $\dfrac{f}{\lambda}$.' % sf(v, 3)))

# E13 中：海豚
t, vw = 20e-3, 1500
d = vw * t / 2
Q.append(mc(2,
    r'一條海豚在水中發出超聲波，20 ms 後收到由一條魚反射的回聲。水中的聲速為 1500 m s$^{-1}$。海豚與魚相距多遠？',
    r'A dolphin emits ultrasound in water and receives the echo from a fish 20 ms later. The speed of sound in water is 1500 m s$^{-1}$. How far is the fish from the dolphin?',
    sf(d, 2) + ' m', [sf(2 * d, 2) + ' m', sf(V * t / 2, 2) + ' m', sf(d / 2, 2) + ' m'], 'A',
    r'$d=\dfrac{1500\times20\times10^{-3}}{2}=%s$ m。B：沒有除以 2；C：誤用空氣中的聲速；D：多除一次 2。' % sf(d, 2),
    r'$d=\dfrac{1500\times20\times10^{-3}}{2}=%s$ m. B: not divided by 2; C: the speed in air is used; D: divided by 2 twice.' % sf(d, 2)))

# E14 難：未知聲速及距離
ta, tb2, dm = 1.60, 1.10, 85.0
v = 2 * dm / (ta - tb2)
d0 = v * ta / 2
Q.append(mc(3,
    r'一名學生面向懸崖拍手，1.60 s 後聽到回聲。他向懸崖走近 85.0 m 後再拍手，1.10 s 後聽到回聲。起初他與懸崖相距多遠？',
    r'A student facing a cliff claps and hears the echo 1.60 s later. After walking 85.0 m towards the cliff, he claps again and hears the echo 1.10 s later. How far from the cliff was he at first?',
    sf(d0, 3) + ' m', [sf(2 * d0, 3) + ' m', sf(v * tb2 / 2, 3) + ' m', sf(dm / (ta - tb2) * (ta / 2), 3) + ' m'], 'B',
    r'回聲時間減少 0.50 s 是因為來回路程減少 $2\times85.0=170$ m：$v=\dfrac{170}{0.50}=%s$ m s$^{-1}$。起初距離 $=\dfrac{340\times1.60}{2}=%s$ m。A：沒有除以 2；C：用了第二次的時間；D：求 $v$ 時忘記來回。' % (sf(v, 3), sf(d0, 3)),
    r'The echo time drops by 0.50 s because the round trip is shorter by $2\times85.0=170$ m: $v=\dfrac{170}{0.50}=%s$ m s$^{-1}$. Initial distance $=\dfrac{340\times1.60}{2}=%s$ m. A: not divided by 2; C: the second time is used; D: the round trip is forgotten when finding $v$.' % (sf(v, 3), sf(d0, 3))))
assert sf(d0, 3) == '272'

# E15 難：鋼軌與空氣
vs, dt = 5200, 0.80
Lr = dt / (1 / V - 1 / vs)
Q.append(mc(3,
    r'一名工人在一條長直鋼軌的一端敲擊鋼軌。站在另一端的人先後聽到兩下聲音（一下經鋼軌傳來，一下經空氣傳來），相隔 0.80 s。鋼中的聲速為 5200 m s$^{-1}$。鋼軌約有多長？（%s）' % VS,
    r'A worker strikes one end of a long straight steel rail. A person at the other end hears two sounds (one through the rail and one through the air) 0.80 s apart. The speed of sound in steel is 5200 m s$^{-1}$. What is the approximate length of the rail? (%s)' % VSE,
    sf(Lr, 3) + ' m', [sf(V * dt, 3) + ' m', sf(dt / (1 / V + 1 / vs), 3) + ' m', sf(vs * dt, 3) + ' m'], 'C',
    r'$\dfrac{L}{340}-\dfrac{L}{5200}=0.80$，$L=%s$ m。A：忽略經鋼軌傳來的時間；B：把兩個時間相加；D：$5200\times0.80$。' % sf(Lr, 3),
    r'$\dfrac{L}{340}-\dfrac{L}{5200}=0.80$, so $L=%s$ m. A: the time through the rail is ignored; B: the two times are added; D: $5200\times0.80$.' % sf(Lr, 3)))

# E16 中：船駛向懸崖，聽到回聲時的距離
u, t = 10, 4.0
d0 = (V * t + u * t) / 2
d1 = d0 - u * t
Q.append(mc(2,
    r'一艘船以 10 m s$^{-1}$ 駛向一幅懸崖。船響號，4.0 s 後船上的人聽到回聲。聽到回聲時，船與懸崖相距多遠？（%s）' % VS,
    r'A ship moves towards a cliff at 10 m s$^{-1}$. It sounds its horn, and people on the ship hear the echo 4.0 s later. How far is the ship from the cliff when the echo is heard? (%s)' % VSE,
    sf(d1, 3) + ' m', [sf(V * t / 2, 3) + ' m', sf(d0, 3) + ' m', sf(V * t / 2 - u * t, 3) + ' m'], 'D',
    r'響號時距離 $d_0$：$2d_0-10\times4.0=340\times4.0$，$d_0=%s$ m；聽到回聲時距離 $=%s-40=%s$ m。A：忽略船的移動；B：這是響號時的距離；C：忽略船的移動後再減 40 m。' % (sf(d0, 3), sf(d0, 3), sf(d1, 3)),
    r'Distance at the horn $d_0$: $2d_0-10\times4.0=340\times4.0$, so $d_0=%s$ m; when the echo is heard the distance is $%s-40=%s$ m. A: the ship’s motion is ignored; B: this is the distance when the horn sounds; C: motion ignored, then 40 m subtracted.' % (sf(d0, 3), sf(d0, 3), sf(d1, 3))))
assert d1 == 660

# ---------------- SQ ----------------
# ES1 易
d, t = 136, 0.80
v = 2 * d / t
Q.append(sq(1,
    r'一名學生站在一幅大牆前 136 m 處拍手（如下圖），另一名學生用秒錶量得由拍手至聽到回聲歷時 0.80 s。',
    r'A student stands 136 m in front of a large wall and claps (see the figure). Another student uses a stopwatch and finds that the time between the clap and its echo is 0.80 s.',
    [P(2, 3, r'求空氣中的聲速。', r'Find the speed of sound in air.',
       r'$v=\dfrac{2\times136}{0.80}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), r'$v=\dfrac{2\times136}{0.80}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), '1M+1A'),
     P(1, 2, r'解釋為何學生要站在離牆頗遠的地方。', r'Explain why the student stands quite far from the wall.',
       r'回聲時間較長，反應時間引起的百分誤差較小 \quad 1', r'The echo time is longer, so the percentage error due to reaction time is smaller \quad 1', '1'),
     P(1, 2, r'建議一個改善這實驗準確度的方法。', r'Suggest one way to improve the accuracy of this experiment.',
       r'重複量度多次取平均值／與回聲同步連續拍手，量度多個間隔的總時間（任答一項） \quad 1',
       r'Repeat several times and take the average / clap continuously in time with the echoes and time many intervals (any one) \quad 1', '1')],
    **figs(wallfig, '136 m')))

# ES2 易：聲納
dep, vw, dep2 = 600, 1500, 750
t = 2 * dep / vw
Q.append(sq(1,
    r'一艘測量船用聲納量度海水深度。船底的儀器向海床發出超聲波脈衝，並接收回聲。海水中的聲速為 1500 m s$^{-1}$。',
    r'A survey ship measures the depth of the sea with sonar. A device under the ship sends ultrasound pulses to the seabed and receives the echoes. The speed of sound in sea water is 1500 m s$^{-1}$.',
    [P(2, 3, r'某處的海水深 600 m。求發出脈衝至收到回聲所需的時間。', r'At one place the sea is 600 m deep. Find the time between sending a pulse and receiving its echo.',
       r'$t=\dfrac{2\times600}{1500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2), r'$t=\dfrac{2\times600}{1500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2), '1M+1A'),
     P(1, 2, r'船駛到另一處，回聲時間變為 1.0 s。該處海水有多深？', r'At another place the echo time becomes 1.0 s. How deep is the sea there?',
       r'$\dfrac{1500\times1.0}{2}=%s$ m \quad 1A' % sf(dep2, 3), r'$\dfrac{1500\times1.0}{2}=%s$ m \quad 1A' % sf(dep2, 3), '1A'),
     P(1, 2, r'為何每次發出的脈衝要很短？', r'Why must each pulse be very short?',
       r'使發出的脈衝與回聲可以清楚分開，以準確量度時間 \quad 1', r'So that the pulse and its echo can be clearly separated and the time measured accurately \quad 1', '1')]))

# ES3 中：兩個咪高峰數據（線圖）
dd = [0.40, 0.80, 1.20, 1.60, 2.00]
tt = [1.38, 2.52, 3.71, 4.85, 6.03]
t0, t1 = 0.20, 0.20 + 2.0 / 343 * 1000
v = 2.0 / ((t1 - t0) * 1e-3)
Q.append(sq(2,
    r'一名學生用兩個咪高峰 A、B 及電子計時器量度聲速（聲音到達 A 時開始計時，到達 B 時停止）。她改變 A 與 B 的距離 $d$，記錄計時器讀數 $t$，並畫出下圖的 $t$–$d$ 線圖及最佳擬合直線。',
    r'A student measures the speed of sound with two microphones A and B and an electronic timer (timing starts when the sound reaches A and stops when it reaches B). She varies the distance $d$ between A and B, records the timer reading $t$, and plots the $t$–$d$ graph with the line of best fit shown below.',
    [P(1, 2, r'實驗中，聲源、A 和 B 應怎樣放置？', r'How should the sound source, A and B be arranged in the experiment?',
       r'三者在同一直線上，聲源在 A 的外側 \quad 1', r'All three in a straight line, with the source beyond A \quad 1', '1'),
     P(3, 4, r'利用線圖的斜率求聲速。', r'Use the slope of the graph to find the speed of sound.',
       r'斜率 $=\dfrac{%s-0.20}{2.0-0}=%s$ ms m$^{-1}$ \quad 1M\\$v=\dfrac{1}{\text{斜率}}=\dfrac{1}{%s\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$（接受 335–350） \quad 1A' % (sf(t1, 3), sf((t1 - t0) / 2, 3), sf((t1 - t0) / 2, 3), sf(v, 3)),
       r'Slope $=\dfrac{%s-0.20}{2.0-0}=%s$ ms m$^{-1}$ \quad 1M\\$v=\dfrac{1}{\text{slope}}=\dfrac{1}{%s\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ (accept 335–350) \quad 1A' % (sf(t1, 3), sf((t1 - t0) / 2, 3), sf((t1 - t0) / 2, 3), sf(v, 3)), '1M+1M+1A'),
     P(2, 3, r'直線不經過原點。提出一個可能原因，並解釋為何用斜率求聲速可以減少這個誤差的影響。', r'The line does not pass through the origin. Suggest a possible reason, and explain why using the slope reduces the effect of this error.',
       r'計時器（或咪高峰 B）觸發有固定的延遲，每個讀數都多了約 0.2 ms \quad 1\\固定的誤差只令直線平移，不影響斜率 \quad 1',
       r'The timer (or microphone B) has a constant triggering delay, adding about 0.2 ms to every reading \quad 1\\A constant error only shifts the line and does not change its slope \quad 1', '1+1')],
    **figs(graph, dd, tt, r'$d$ / m', r'$t$ / ms', 2.0, 7.0, 0.2, 0.5, c=0.42, line=(0, t0, 2.0, t1), xfmt='%.1f', yfmt='%.1f')))
assert sf(v, 3) == '343'

# ES4 中：同步拍手
dw, n, tt_ = 80, 31, 14.4
iv = tt_ / (n - 1)
v = 2 * dw / iv
Q.append(sq(2,
    r'一名學生站在一幅大牆前 80 m 處拍手，調節節奏使每下拍手剛好與上一下拍手的回聲同時發生。另一名學生量得由第 1 下至第 31 下拍手共歷時 14.4 s。',
    r'A student stands 80 m in front of a large wall and claps, adjusting the rhythm so that each clap coincides with the echo of the previous clap. Another student finds that the time from the 1st clap to the 31st clap is 14.4 s.',
    [P(1, 2, r'解釋為何相鄰兩下拍手的時間間隔等於聲音來回牆壁所需的時間。', r'Explain why the time interval between successive claps equals the time for the sound to travel to the wall and back.',
       r'每下拍手與上一下的回聲同時發生，即上一下的聲音剛好在這段間隔內來回一次 \quad 1', r'Each clap coincides with the echo of the previous one, so the previous sound makes exactly one round trip in one interval \quad 1', '1'),
     P(2, 3, r'求聲速。', r'Find the speed of sound.',
       r'間隔 $=\dfrac{14.4}{30}=%s$ s \quad 1M\\$v=\dfrac{2\times80}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(iv, 2), sf(iv, 2), sf(v, 3)),
       r'Interval $=\dfrac{14.4}{30}=%s$ s \quad 1M\\$v=\dfrac{2\times80}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(iv, 2), sf(iv, 2), sf(v, 3)), '1M+1A'),
     P(1, 2, r'為何量度 30 個間隔的總時間，而不只量度一個間隔？', r'Why is the total time of 30 intervals measured instead of a single interval?',
       r'總時間較長，反應時間引起的百分誤差較小 \quad 1', r'The total time is longer, so the percentage error due to reaction time is smaller \quad 1', '1'),
     P(1, 2, r'若學生站在離牆只有 10 m 處，這方法為何難以進行？', r'Why would this method be difficult if the student stood only 10 m from the wall?',
       r'間隔只有約 0.06 s，不可能拍得這麼快／回聲與拍手聲難以分辨 \quad 1', r'The interval would be only about 0.06 s, too short to clap so fast / the echo could not be distinguished from the clap \quad 1', '1')]))
assert sf(v, 3) == '333'

# ES5 中：鋁塊內的裂縫（示波器脈衝）
xa, xf, xb, tbv, val = 0.5, 3.0, 6.5, 5e-6, 6300
tb_ = (xb - xa) * tbv
th = val * tb_ / 2
tf = (xf - xa) * tbv
dfl = val * tf / 2
Q.append(sq(2,
    r'工程師用超聲波檢查一塊鋁塊內有沒有裂縫。探頭貼着鋁塊頂面發出超聲波脈衝，並接收回聲。示波器的波形如下圖所示：第一個脈衝是發出的脈衝，最右的脈衝是由鋁塊底面反射的回聲，中間的脈衝是由一條裂縫反射的回聲。鋁中的聲速為 6300 m s$^{-1}$。',
    r'An engineer uses ultrasound to check whether there is a crack inside an aluminium block. A probe on the top surface sends ultrasound pulses and receives the echoes. The CRO trace is shown below: the first pulse is the transmitted pulse, the rightmost pulse is the echo from the bottom face of the block, and the middle pulse is the echo from a crack. The speed of sound in aluminium is 6300 m s$^{-1}$.',
    [P(1, 2, r'求發出脈衝與底面回聲之間的時間。', r'Find the time between the transmitted pulse and the echo from the bottom face.',
       r'$(6.5-0.5)\times5=%s\ \mu\text{s}$ \quad 1A' % sf(tb_ * 1e6, 2), r'$(6.5-0.5)\times5=%s\ \mu\text{s}$ \quad 1A' % sf(tb_ * 1e6, 2), '1A'),
     P(2, 3, r'求鋁塊的厚度。', r'Find the thickness of the aluminium block.',
       r'厚度 $=\dfrac{6300\times30\times10^{-6}}{2}$ \quad 1M\\$=%s$ m（%s mm） \quad 1A' % (sf(th, 3), sf(th * 1000, 3)),
       r'Thickness $=\dfrac{6300\times30\times10^{-6}}{2}$ \quad 1M\\$=%s$ m (%s mm) \quad 1A' % (sf(th, 3), sf(th * 1000, 3)), '1M+1A'),
     P(2, 3, r'求裂縫在頂面下多深。', r'Find the depth of the crack below the top surface.',
       r'時間 $=(3.0-0.5)\times5=12.5\ \mu\text{s}$ \quad 1M\\深度 $=\dfrac{6300\times12.5\times10^{-6}}{2}=%s$ mm \quad 1A' % sf(dfl * 1000, 3),
       r'Time $=(3.0-0.5)\times5=12.5\ \mu\text{s}$ \quad 1M\\Depth $=\dfrac{6300\times12.5\times10^{-6}}{2}=%s$ mm \quad 1A' % sf(dfl * 1000, 3), '1M+1A')],
    **figs(cro, [dict(k='pulse', at=[(xa, 3.2), (xf, 1.0), (xb, 1.8)])], tb=r'5 $\mu$s/div')))
assert sf(th * 1000, 3) == '94.5' and sf(dfl * 1000, 3) == '39.4'

# ES6 中：泊車感應器
t, Tgap = 2.0e-3, 50e-3
d = V * t / 2
dmax = V * Tgap / 2
Q.append(sq(2,
    r'汽車的泊車感應器向後發出超聲波脈衝，並接收由障礙物反射的回聲。（%s）' % VS,
    r'The parking sensor of a car sends ultrasound pulses backwards and receives echoes from obstacles. (%s)' % VSE,
    [P(2, 3, r'某次回聲在發出脈衝後 2.0 ms 收到。求障礙物與感應器的距離。', r'An echo is received 2.0 ms after a pulse is sent. Find the distance between the obstacle and the sensor.',
       r'$d=\dfrac{340\times2.0\times10^{-3}}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2), r'$d=\dfrac{340\times2.0\times10^{-3}}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2), '1M+1A'),
     P(2, 3, r'感應器每隔 50 ms 發出一個脈衝，而每個回聲必須在下一個脈衝發出前收到。求感應器可量度的最大距離。', r'The sensor sends a pulse every 50 ms, and each echo must be received before the next pulse is sent. Find the maximum distance the sensor can measure.',
       r'回聲時間最多 50 ms \quad 1M\\$d_\text{max}=\dfrac{340\times0.050}{2}=%s$ m \quad 1A' % sf(dmax, 2),
       r'The echo time is at most 50 ms \quad 1M\\$d_\text{max}=\dfrac{340\times0.050}{2}=%s$ m \quad 1A' % sf(dmax, 2), '1M+1A'),
     P(1, 2, r'寫出用超聲波而不用可聽聲的一個好處。', r'State one advantage of using ultrasound instead of audible sound.',
       r'人聽不到，不會造成滋擾／波長短，衍射較少，方向性較好（任答一項） \quad 1', r'Cannot be heard, so it causes no nuisance / short wavelength, less diffraction, more directional (any one) \quad 1', '1')]))

# ES7 中：兩幅懸崖之間
dX, dXY = 255, 680
tX, tY = 2 * dX / V, 2 * (dXY - dX) / V
tm = dXY / V
Q.append(sq(2,
    r'一名學生站在兩幅平行懸崖 X 和 Y 之間拍手，如下圖所示（不按比例）。（%s）' % VS,
    r'A student stands between two parallel cliffs X and Y and claps, as shown (not to scale). (%s)' % VSE,
    [P(2, 3, r'求他聽到由 X 和由 Y 反射的回聲的時間。', r'Find the times at which he hears the echoes from X and from Y.',
       r'由 X：$\dfrac{2\times255}{340}=%s$ s \quad 1A\\由 Y：$\dfrac{2\times425}{340}=%s$ s \quad 1A' % (sf(tX, 2), sf(tY, 2)),
       r'From X: $\dfrac{2\times255}{340}=%s$ s \quad 1A\\From Y: $\dfrac{2\times425}{340}=%s$ s \quad 1A' % (sf(tX, 2), sf(tY, 2)), '1A+1A'),
     P(2, 3, r'他應站在哪裏，才會同時聽到兩個回聲？求這時聽到回聲的時間。', r'Where should he stand to hear the two echoes at the same time? Find the time at which he then hears them.',
       r'兩幅懸崖的正中（距 X 340 m） \quad 1\\$t=\dfrac{2\times340}{340}=%s$ s \quad 1A' % sf(tm, 2),
       r'At the mid-point between the cliffs (340 m from X) \quad 1\\$t=\dfrac{2\times340}{340}=%s$ s \quad 1A' % sf(tm, 2), '1+1A'),
     P(1, 2, r'解釋為何他其後還會聽到較弱的回聲。', r'Explain why he hears further, fainter echoes later.',
       r'聲音在兩幅懸崖之間多次反射；每次反射及傳播都損失能量，所以較弱 \quad 1', r'The sound is reflected back and forth between the cliffs; energy is lost on each reflection and as it spreads, so the echoes are fainter \quad 1', '1')],
    **figs(cliffs, '255 m', '680 m')))

# ES8 難：石礦場爆炸
vr, dt = 3000, 2.0
d = dt / (1 / V - 1 / vr)
Q.append(sq(3,
    r'石礦場進行爆破。附近一部感應器先後偵測到經地下岩石傳來的震動及經空氣傳來的聲音，兩者相隔 2.0 s。岩石中的聲速為 3000 m s$^{-1}$。（%s）' % VS,
    r'A blast is carried out at a quarry. A nearby sensor detects first the vibration through the underground rock and then the sound through the air, 2.0 s apart. The speed of sound in the rock is 3000 m s$^{-1}$. (%s)' % VSE,
    [P(1, 2, r'哪一個先到達感應器？為甚麼？', r'Which arrives at the sensor first? Why?',
       r'經岩石傳來的震動，因為聲音在固體中傳播得較快 \quad 1', r'The vibration through the rock, because sound travels faster in solids \quad 1', '1'),
     P(3, 4, r'求爆破地點與感應器的距離。', r'Find the distance between the blast and the sensor.',
       r'$\dfrac{d}{340}-\dfrac{d}{3000}=2.0$ \quad 1M\\$d\left(\dfrac{1}{340}-\dfrac{1}{3000}\right)=2.0$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d, 3),
       r'$\dfrac{d}{340}-\dfrac{d}{3000}=2.0$ \quad 1M\\$d\left(\dfrac{1}{340}-\dfrac{1}{3000}\right)=2.0$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d, 3), '1M+1M+1A'),
     P(1, 2, r'經空氣傳來的聲音在爆破後多久到達感應器？', r'How long after the blast does the sound through the air reach the sensor?',
       r'$\dfrac{%s}{340}=%s$ s \quad 1A' % (sf(d, 3), sf(d / V, 3)), r'$\dfrac{%s}{340}=%s$ s \quad 1A' % (sf(d, 3), sf(d / V, 3)), '1A')]))
assert sf(d, 3) == '767'

# ES9 難：船駛向懸崖
u, t = 15, 3.0
d0 = (V * t + u * t) / 2
d1 = d0 - u * t
dw = V * t / 2
err = (dw - d0) / d0 * 100
Q.append(sq(3,
    r'一艘船在霧中以 15 m s$^{-1}$ 駛向一幅懸崖（如下圖）。船響號，3.0 s 後船上的人聽到回聲。（%s）' % VS,
    r'In fog, a ship moves towards a cliff at 15 m s$^{-1}$ (see the figure). It sounds its horn, and people on the ship hear the echo 3.0 s later. (%s)' % VSE,
    [P(3, 4, r'求響號時船與懸崖的距離。', r'Find the distance between the ship and the cliff when the horn is sounded.',
       r'聲音路程 $=d_0+(d_0-15\times3.0)$ \quad 1M\\$2d_0-45=340\times3.0$ \quad 1M\\$d_0=%s$ m \quad 1A' % sf(d0, 3),
       r'Distance travelled by the sound $=d_0+(d_0-15\times3.0)$ \quad 1M\\$2d_0-45=340\times3.0$ \quad 1M\\$d_0=%s$ m \quad 1A' % sf(d0, 3), '1M+1M+1A'),
     P(1, 2, r'求聽到回聲時船與懸崖的距離。', r'Find the distance between the ship and the cliff when the echo is heard.',
       r'$%s-45=%s$ m \quad 1A' % (sf(d0, 3), sf(d1, 3)), r'$%s-45=%s$ m \quad 1A' % (sf(d0, 3), sf(d1, 3)), '1A'),
     P(2, 3, r'船員忽略了船的移動，用 $\dfrac{vt}{2}$ 計算響號時的距離。求他的答案，以及與 (a) 的百分差。', r'A crew member ignores the motion of the ship and uses $\dfrac{vt}{2}$ to calculate the distance when the horn is sounded. Find his answer and its percentage difference from (a).',
       r'$\dfrac{340\times3.0}{2}=%s$ m \quad 1A\\百分差 $=\dfrac{%s-%s}{%s}\times100\%%=%s\%%$（偏低約 %s\%%） \quad 1A' % (sf(dw, 3), sf(dw, 3), sf(d0, 4), sf(d0, 4), sf(err, 2), sf(-err, 2)),
       r'$\dfrac{340\times3.0}{2}=%s$ m \quad 1A\\Percentage difference $=\dfrac{%s-%s}{%s}\times100\%%=%s\%%$ (about %s\%% too small) \quad 1A' % (sf(dw, 3), sf(dw, 3), sf(d0, 4), sf(d0, 4), sf(err, 2), sf(-err, 2)), '1A+1A')],
    **figs(shipfig, r'15 m s$^{-1}$')))
assert sf(d0, 3) == '533' and sf(d1, 3) == '488'

# ES10 難：長管回聲（示波器）
Lp, xa, xb, tbv = 17.0, 0.5, 5.5, 20e-3
t1 = (xb - xa) * tbv
v1 = 2 * Lp / t1
t2 = 4.8 * tbv
v2 = 2 * Lp / t2
Q.append(sq(3,
    r'一條長 17.0 m 的直管一端封閉。一名學生在開口端發出一下短促的聲音，放在開口端的咪高峰把聲音及由封閉端反射的回聲輸入示波器，波形如下圖所示。',
    r'A straight pipe 17.0 m long is closed at one end. A student makes a short sharp sound at the open end. A microphone at the open end feeds the sound and the echo from the closed end into a CRO. The trace is shown below.',
    [P(2, 3, r'求管內空氣中的聲速。', r'Find the speed of sound in the air in the pipe.',
       r'$t=(5.5-0.5)\times20=%s$ ms \quad 1M\\$v=\dfrac{2\times17.0}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(t1 * 1e3, 3), sf(t1, 2), sf(v1, 3)),
       r'$t=(5.5-0.5)\times20=%s$ ms \quad 1M\\$v=\dfrac{2\times17.0}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(t1 * 1e3, 3), sf(t1, 2), sf(v1, 3)), '1M+1A'),
     P(2, 3, r'在較熱的一天重做實驗，兩個脈衝相隔 4.8 格（設定不變）。求這天的聲速，並說明氣溫對聲速的影響。', r'The experiment is repeated on a hotter day, and the two pulses are 4.8 div apart (same settings). Find the speed of sound on that day and state the effect of air temperature on the speed of sound.',
       r'$v=\dfrac{34.0}{4.8\times0.020}=%s$ m s$^{-1}$ \quad 1A\\氣溫較高，聲速較大 \quad 1' % sf(v2, 3),
       r'$v=\dfrac{34.0}{4.8\times0.020}=%s$ m s$^{-1}$ \quad 1A\\The higher the air temperature, the higher the speed of sound \quad 1' % sf(v2, 3), '1A+1'),
     P(2, 3, r'讀取脈衝位置的誤差約為 $\pm0.1$ 格。解釋為何用較長的管可令結果較準確。', r'The uncertainty in reading each pulse position is about $\pm0.1$ div. Explain why using a longer pipe gives a more accurate result.',
       r'回聲時間較長，兩個脈衝相隔較多格 \quad 1\\讀數誤差（$\pm0.1$ 格）佔的百分比較小 \quad 1',
       r'The echo time is longer, so the pulses are more divisions apart \quad 1\\The reading error ($\pm0.1$ div) is a smaller percentage \quad 1', '1+1')],
    **figs(cro, [dict(k='pulse', at=[(xa, 3.0), (xb, 1.8)], w=0.15)], tb='20 ms/div')))
assert sf(v1, 3) == '340' and sf(v2, 3) == '354'

# ---------------- S ----------------
t = 2.4
d = V * t / 2
Q.append(s(1, 2, 3,
    r'一名行山人士向懸崖大叫，2.4 s 後聽到回聲。求他與懸崖的距離。（%s）' % VS,
    r'A hiker shouts towards a cliff and hears the echo 2.4 s later. Find his distance from the cliff. (%s)' % VSE,
    r'$2d=340\times2.4$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d, 3), r'$2d=340\times2.4$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d, 3)))

d = 4.25
t = 2 * d / V
Q.append(s(1, 2, 3,
    r'一隻蝙蝠向前方 4.25 m 處的一隻飛蛾發出超聲波脈衝。蝙蝠在發出脈衝後多久收到回聲？（設兩者靜止；%s）' % VS,
    r'A bat sends an ultrasound pulse towards a moth 4.25 m in front of it. How long after sending the pulse does the bat receive the echo? (Assume both are stationary; %s)' % VSE,
    r'$t=\dfrac{2\times4.25}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2), r'$t=\dfrac{2\times4.25}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2)))

dd, tt = 6.00, 4.0e-3
v = dd / tt
Q.append(s(1, 2, 3,
    r'兩個水底咪高峰放在湖水中，相距 6.00 m，與水中的聲源在同一直線上，接到電子計時器。聲音由第一個咪高峰傳到第二個咪高峰歷時 4.0 ms。求聲音在水中的速率。',
    r'Two underwater microphones are placed in a lake, 6.00 m apart and in line with an underwater sound source, and are connected to an electronic timer. The sound takes 4.0 ms to travel from the first microphone to the second. Find the speed of sound in water.',
    r'$v=\dfrac{6.00}{4.0\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), r'$v=\dfrac{6.00}{4.0\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3)))

dt, vb = 20e-6, 1540
w = vb * dt / 2
Q.append(s(2, 2, 3,
    r'超聲波掃描胎兒頭部時，由頭骨前面及後面反射的兩個回聲相隔 20 $\mu$s。若超聲波在頭部內的速率為 1540 m s$^{-1}$，求頭部的闊度（以 cm 表示）。',
    r'In an ultrasound scan of a fetus’s head, the echoes from the front and the back of the skull are 20 $\mu$s apart. Taking the speed of ultrasound in the head as 1540 m s$^{-1}$, find the width of the head in cm.',
    r'闊度 $=\dfrac{1540\times20\times10^{-6}}{2}$ \quad 1M\\$=%s$ m $=%s$ cm \quad 1A' % (sf(w, 3), sf(w * 100, 3)),
    r'Width $=\dfrac{1540\times20\times10^{-6}}{2}$ \quad 1M\\$=%s$ m $=%s$ cm \quad 1A' % (sf(w, 3), sf(w * 100, 3))))

t0, dm = 0.50, 51
t1 = t0 + 2 * dm / V
Q.append(s(2, 2, 3,
    r'一名學生在牆前拍手，0.50 s 後聽到回聲。他向後退 51 m（遠離牆）再拍手，這次多久後聽到回聲？（%s）' % VS,
    r'A student claps in front of a wall and hears the echo 0.50 s later. He moves back 51 m (away from the wall) and claps again. How long after this clap does he hear the echo? (%s)' % VSE,
    r'來回路程增加 $2\times51=102$ m，時間增加 $\dfrac{102}{340}=0.30$ s \quad 1M\\$t=0.50+0.30=%s$ s \quad 1A' % sf(t1, 2),
    r'The round trip increases by $2\times51=102$ m, so the time increases by $\dfrac{102}{340}=0.30$ s \quad 1M\\$t=0.50+0.30=%s$ s \quad 1A' % sf(t1, 2)))

dg, treal = 60, 7.50
dl = dg / V
trec = treal - dl
Q.append(s(2, 3, 4,
    r'在 60 m 賽跑中，計時員站在終點，聽到起點的槍聲才開始計時（光的傳播時間可忽略不計）。一名運動員真正用了 7.50 s 跑畢全程。計時員記錄的時間是多少？（%s）' % VS,
    r'In a 60 m race, the timekeeper at the finishing line starts the stopwatch on hearing the starting gun (the travel time of light is negligible). An athlete actually takes 7.50 s to finish. What time does the timekeeper record? (%s)' % VSE,
    r'槍聲傳到終點需時 $\dfrac{60}{340}=%s$ s \quad 1M\\計時員遲了這段時間開始計時 \quad 1M\\記錄時間 $=7.50-%s=%s$ s \quad 1A' % (sf(dl, 3), sf(dl, 3), sf(trec, 3)),
    r'The gunshot takes $\dfrac{60}{340}=%s$ s to reach the finish \quad 1M\\The timekeeper starts late by this time \quad 1M\\Recorded time $=7.50-%s=%s$ s \quad 1A' % (sf(dl, 3), sf(dl, 3), sf(trec, 3))))
assert sf(trec, 3) == '7.32'


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    want = {('cro', 'MC'): 17, ('cro', 'SQ'): 10, ('cro', 'S'): 7,
            ('interf', 'MC'): 17, ('interf', 'SQ'): 10, ('interf', 'S'): 7,
            ('echo', 'MC'): 16, ('echo', 'SQ'): 10, ('echo', 'S'): 6}
    assert dict(cnt) == want, cnt
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        txt = repr(q)
        assert '<br' not in txt, i
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, (i, q[k])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, (i, sum(p['marks'] for p in q['parts']))
        else:
            assert 2 <= q['marks'] <= 3, i
    d = Counter(q['diff'] for q in Q)
    assert 26 <= d[1] <= 34 and 45 <= d[2] <= 55 and 16 <= d[3] <= 24, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= a[x] <= 15 for x in 'ABCD'), a
    for tp in TOPICS:
        sqs = [q for q in Q if q['topic'] == tp and q['kind'] == 'SQ']
        assert sum(1 for q in sqs if q.get('fig') or q.get('fig_zh')) * 2 >= len(sqs), tp
    figs_ = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs_)


_RESULT = _selfcheck()
if __name__ == '__main__':
    print(_RESULT)
