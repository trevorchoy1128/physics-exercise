# C4 新題批次 C4-b3：位移–距離圖與位移–時間圖（MC 50、SQ 30、S 20）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401
import math

TOPICS = {'graphs': {'zh': '位移–距離圖與位移–時間圖', 'en': 'Displacement–distance and displacement–time graphs'}}
T = 'graphs'
PI2 = 2 * math.pi
LAST = (0, 0)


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


def nf(x):
    """刻度／數據用的簡潔寫法（去掉多餘的 0）。"""
    s = '%.6f' % x
    s = s.rstrip('0').rstrip('.')
    if s in ('-0', ''):
        return '0'
    return '$-%s$' % s[1:] if s.startswith('-') else s


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AX = {'zh': {'x': '距離', 't': '時間', 'y': '位移', 'dir': '波的傳播方向'},
      'en': {'x': 'distance', 't': 'time', 'y': 'displacement', 'dir': 'direction of travel'}}


def sinf(A, per, ph=0.0, u0=0.0):
    """A sin(2π(u-u0)/per + ph)。"""
    return lambda u: A * math.sin(PI2 * (u - u0) / per + ph)


def core(L, hx, hu, vu, umax, vmax, gx, gy, curves, xt, yt, pts=(), arr=None, g=0.5, extra='', grid=True,
         xlab=None, ylab=None):
    """一幅位移線圖（不含 tikzpicture 外框）。hx：'x' 或 't'；hu、vu：單位；umax、vmax：數據範圍；
    gx、gy：方格代表的數據值（每格 g cm，正方形）；curves：[(f, style, (u0, u1))]；xt、yt：刻度值。"""
    X = lambda u: u / gx * g
    Y = lambda v: v / gy * g
    W, H = X(umax), Y(vmax)
    s = ''
    if grid:
        s += r'\draw[gray!45,line width=0.3pt,step=%.3f] (0,%.3f) grid (%.3f,%.3f);' % (g, -H, W, H)
    xl = xlab if xlab is not None else '%s / %s' % (AX[L][hx], hu)
    yl = ylab if ylab is not None else '%s / %s' % (AX[L]['y'], vu)
    s += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (W + 0.5, xl)
    s += r'\draw[thick,-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (-H - 0.3, H + 0.5, yl)
    for u in xt:
        s += r'\draw (%.3f,%.3f) -- ++(0,0.1); \node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (
            X(u), -H, X(u), -H, nf(u))
    for v in yt:
        s += r'\draw (0,%.3f) -- ++(-0.1,0); \node[left,inner sep=2pt,font=\footnotesize] at (-0.08,%.3f) {%s};' % (
            Y(v), Y(v), nf(v))
    if 0 not in xt:
        s += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {0};' % (-H if 0 in yt else 0)
    for f, st, dom in curves:
        u0, u1 = dom if dom else (0, umax)
        n = max(40, int((u1 - u0) / gx * 12))
        pp = ' -- '.join('(%.3f,%.3f)' % (X(u0 + (u1 - u0) * i / n), Y(f(u0 + (u1 - u0) * i / n))) for i in range(n + 1))
        s += r'\draw[%s] %s;' % (st, pp)
    for lab, u, v, pos in pts:
        s += r'\fill (%.3f,%.3f) circle (1.7pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (X(u), Y(v), pos, X(u), Y(v), lab)
    if arr:
        x1, x2 = (W - 2.6, W - 0.6) if arr == 'right' else (W - 0.6, W - 2.6)
        s += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, H + 0.45, x2, H + 0.45)
        s += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % ((x1 + x2) / 2, H + 0.5, AX[L]['dir'])
    global LAST
    LAST = (W, H)
    return s + extra


def wg(L, *a, **k):
    return PIC + core(L, *a, **k) + END


def wg2(L, A, B, caps=(('圖 1', 'Graph 1'), ('圖 2', 'Graph 2')), gap=0.7):
    """兩幅線圖上下排：A、B 為 (args, kwargs)，args 同 core() 除 L 外。"""
    i = 0 if L == 'zh' else 1
    s = PIC + core(L, *A[0], **A[1])
    W1, H1 = LAST
    s += r'\node[font=\bfseries] at (%.3f,%.3f) {%s};' % (W1 / 2, -H1 - 0.85, caps[0][i])
    W2, H2 = _dims(*B[0], **B[1])
    dy = -H1 - 1.3 - gap - H2 - 0.5
    s += r'\begin{scope}[shift={(0,%.3f)}]' % dy + core(L, *B[0], **B[1])
    s += r'\node[font=\bfseries] at (%.3f,%.3f) {%s};' % (W2 / 2, -H2 - 0.85, caps[1][i]) + r'\end{scope}'
    return s + END


def _dims(hx, hu, vu, umax, vmax, gx, gy, *a, g=0.5, **k):
    return umax / gx * g, vmax / gy * g


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def mini_core(fs, hx='t', umax=2.0, labels=None, styles=None):
    """四幅小線圖 A–D 的內容（無外框）。fs：四個函數 f(u)（位移範圍 ±1），u 由 0 至 umax。"""
    s = ''
    w, h = 3.0, 0.8
    xl = '$t$' if hx == 't' else '$x$'
    for k, f in enumerate(fs):
        x0, y0 = (k % 2) * 5.0, -(k // 2) * 2.9
        s += r'\begin{scope}[shift={(%.2f,%.2f)}]' % (x0, y0)
        s += r'\draw[thick,-{Stealth[length=1.6mm]}] (0,0) -- (%.2f,0) node[right,inner sep=1pt] {%s};' % (w + 0.3, xl)
        s += r'\draw[thick,-{Stealth[length=1.6mm]}] (0,%.2f) -- (0,%.2f) node[above,inner sep=1pt] {$y$};' % (-h - 0.2, h + 0.3)
        s += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
        for u, lab in (labels or []):
            X = u / umax * w
            s += r'\draw[gray,dashed,line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (X, -h, X, h)
            s += r'\node[below,inner sep=1.5pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (X, -h - 0.02, lab)
        pp = ' -- '.join('(%.3f,%.3f)' % (w * i / 90, h * f(umax * i / 90)) for i in range(91))
        s += r'\draw[very thick] %s;' % pp
        s += r'\node[font=\bfseries] at (-0.75,%.2f) {%s};' % (h, 'ABCD'[k])
        s += r'\end{scope}'
    return s


def mini4(L, fs, hx='t', umax=2.0, labels=None):
    return PIC + mini_core(fs, hx, umax, labels) + END


def combo(L, cargs, ckw, fs, hx='t', umax=2.0, labels=None):
    """上面一幅 core() 線圖，下面四幅選項小圖。"""
    s = PIC + core(L, *cargs, **ckw)
    W, H = LAST
    s += r'\begin{scope}[shift={(0.6,%.3f)}]' % (-H - 2.4) + mini_core(fs, hx, umax, labels) + r'\end{scope}'
    return s + END


def table(L, rows, hw=2.6, cw=1.15):
    """rows: [((中, 英), [值...]), ...]。"""
    i = 0 if L == 'zh' else 1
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h[i] if isinstance(h, tuple) else h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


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
    Q.append(d)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def G(*a, **k):
    """位移線圖（中英）。"""
    return figs(wg, *a, **k)


VE = r'm s$^{-1}$'
TH = 'very thick'


# ======================================================================
# MC（50 題）
# ======================================================================
DXZ, DXE = '位移–距離關係線圖', 'displacement–distance graph'
DTZ, DTE = '位移–時間關係線圖', 'displacement–time graph'

# M1 易：由位移–距離圖讀波長
lam, A = 0.60, 4
mc(1, r'一列橫波沿一條長繩傳播。下圖為該波在某一時刻的%s。該波的波長是多少？' % DXZ,
   r'A transverse wave travels along a long rope. The figure shows the %s of the wave at a certain instant. What is the wavelength of the wave?' % DXE,
   '0.60 m', ['0.30 m', '1.50 m', '0.15 m'], 'A',
   r'波長是相鄰兩個波峰之間的距離：波峰在 0.15 m 及 0.75 m，所以 $\lambda=0.75-0.15=0.60$ m。B：波峰至相鄰波谷的距離，只是半個波長；C：整幅圖的長度（共 2.5 個波長）；D：波峰至相鄰平衡位置的距離（四分之一波長）。',
   r'The wavelength is the distance between adjacent crests: crests at 0.15 m and 0.75 m, so $\lambda=0.75-0.15=0.60$ m. B: crest to adjacent trough is only half a wavelength; C: the whole length of the graph (2.5 wavelengths); D: crest to the adjacent equilibrium point (a quarter of a wavelength).',
   **G('x', 'm', 'cm', 1.5, 5, 0.075, 1, [(sinf(A, lam), TH, None)], [0.3, 0.6, 0.9, 1.2, 1.5], [-4, 4]))

# M2 易：由位移–時間圖讀周期
mc(1, r'水波經過時，水面上一個浮標上下振動。下圖為浮標的%s。水波的周期是多少？' % DTZ,
   r'A float on a water surface moves up and down as water waves pass. The figure shows the %s of the float. What is the period of the water waves?' % DTE,
   '0.8 s', ['0.4 s', '2.0 s', '1.25 s'], 'B',
   r'在位移–時間圖上，相鄰兩個波峰在時間軸上相距一個周期：波峰在 0.2 s 及 1.0 s，$T=0.8$ s。A：波峰至相鄰波谷，只是半個周期；C：整幅圖的時間（2.5 個周期）；D：是頻率的數值 $\frac{1}{0.8}=1.25$，單位是 Hz 而非 s。',
   r'On a displacement–time graph, adjacent crests are one period apart along the time axis: crests at 0.2 s and 1.0 s, so $T=0.8$ s. A: crest to adjacent trough is only half a period; C: the total time shown (2.5 periods); D: this is the value of the frequency $\frac{1}{0.8}=1.25$, in Hz, not s.',
   **G('t', 's', 'mm', 2.0, 6, 0.1, 1, [(sinf(5, 0.8), TH, None)], [0.4, 0.8, 1.2, 1.6, 2.0], [-5, 5]))

# M3 中：由位移–時間圖求頻率
mc(2, r'一列橫波沿繩傳播。下圖為繩上一粒子的%s。該波的頻率是多少？' % DTZ,
   r'A transverse wave travels along a string. The figure shows the %s of a particle on the string. What is the frequency of the wave?' % DTE,
   '2.0 Hz', ['0.50 Hz', '3.0 Hz', '4.0 Hz'], 'C',
   r'由圖，相鄰兩個波峰相距 0.50 s，即 $T=0.50$ s，$f=\dfrac{1}{T}=\dfrac{1}{0.50}=2.0$ Hz。A：把周期的數值當作頻率；B：數到圖中有 3 個完整波形便以為 $f=3$ Hz，但圖只顯示 1.5 s；D：把波峰至相鄰波谷的 0.25 s 當作周期。',
   r'From the graph, adjacent crests are 0.50 s apart, so $T=0.50$ s and $f=\dfrac{1}{T}=\dfrac{1}{0.50}=2.0$ Hz. A: the value of the period is taken as the frequency; B: 3 complete cycles are counted, but the graph lasts 1.5 s, not 1 s; D: crest to adjacent trough (0.25 s) is taken as the period.',
   **G('t', 's', 'cm', 1.5, 3, 0.0625, 1, [(sinf(2, 0.5), TH, None)], [0.25, 0.5, 0.75, 1.0, 1.25, 1.5], [-2, 2]))

# M4 易：讀振幅（位移軸單位 mm）
mc(1, r'下圖為一列水波在某一時刻的%s。該波的振幅是多少？' % DXZ,
   r'The figure shows the %s of a water wave at a certain instant. What is the amplitude of the wave?' % DXE,
   '6 mm', ['12 mm', '3 mm', '40 cm'], 'D',
   r'振幅是粒子離開平衡位置的最大位移，即由橫軸量至波峰：6 mm。A：由波谷量至波峰，是振幅的兩倍；B：把 6 mm 再除以 2；C：40 cm 是波長，不是振幅。',
   r'The amplitude is the maximum displacement from the equilibrium position, measured from the horizontal axis to a crest: 6 mm. A: trough to crest is twice the amplitude; B: 6 mm is wrongly halved again; C: 40 cm is the wavelength, not the amplitude.',
   **G('x', 'cm', 'mm', 100, 8, 5, 2, [(sinf(-6, 40), TH, None)], [20, 40, 60, 80, 100], [-6, -4, -2, 2, 4, 6]))

# M5 易：位移–時間圖的意義
mc(1, r'下列哪一項正確描述一列行進波的%s？' % DTZ,
   r'Which of the following correctly describes a %s of a travelling wave?' % DTE,
   ('它顯示同一粒子在不同時刻的位移。', 'It shows the displacement of one particle at different times.'),
   [('它顯示所有粒子在同一時刻的位移。', 'It shows the displacements of all the particles at one instant.'),
    ('它顯示波在某一時刻的形狀。', 'It shows the shape of the wave at an instant.'),
    ('圖上相鄰兩個波峰在橫軸上的距離是波長。', 'The separation of adjacent crests along the horizontal axis is the wavelength.')], 'A',
   r'位移–時間圖只追蹤\textbf{一個}粒子，顯示它的位移怎樣隨時間改變。B、C：描述的是位移–距離圖（波在某一刻的「快照」）；D：在位移–時間圖上，相鄰波峰相距一個周期，不是波長。',
   r'A displacement–time graph follows \textbf{one} particle and shows how its displacement changes with time. B, C describe a displacement–distance graph (a “snapshot” of the wave); D: on a displacement–time graph adjacent crests are one period apart, not one wavelength.')

# M6 易：兩種圖上相鄰波峰的橫向距離
mc(1, r'一名學生為同一列行進波畫了一幅%s和一幅%s。在兩幅圖上，相鄰兩個波峰在橫軸上的距離分別代表甚麼？' % (DXZ, DTZ),
   r'A student draws a %s and a %s for the same travelling wave. On each graph, what does the separation of two adjacent crests along the horizontal axis represent?' % (DXE, DTE),
   ('位移–距離圖：波長；位移–時間圖：周期', 'displacement–distance graph: wavelength; displacement–time graph: period'),
   [('位移–距離圖：周期；位移–時間圖：波長', 'displacement–distance graph: period; displacement–time graph: wavelength'),
    ('位移–距離圖：波長；位移–時間圖：頻率', 'displacement–distance graph: wavelength; displacement–time graph: frequency'),
    ('位移–距離圖：振幅；位移–時間圖：周期', 'displacement–distance graph: amplitude; displacement–time graph: period')], 'C',
   r'位移–距離圖的橫軸是距離，相鄰波峰相距一個波長；位移–時間圖的橫軸是時間，相鄰波峰相隔一個周期。A：兩者調亂；B：頻率是周期的倒數，不能直接在時間軸上量得；D：振幅是縱向的量。',
   r'The horizontal axis of a displacement–distance graph is distance, so adjacent crests are one wavelength apart; that of a displacement–time graph is time, so adjacent crests are one period apart. A: swapped; B: frequency is the reciprocal of the period and is not a length along the time axis; D: amplitude is measured vertically.')

# M7 易：兩點相距多少個波長
mc(1, r'下圖為一列沿繩傳播的橫波在某一時刻的%s。P 和 Q 是繩上兩個粒子。P 和 Q 的平衡位置相距多少個波長？' % DXZ,
   r'The figure shows the %s of a transverse wave on a string at a certain instant. P and Q are two particles on the string. How many wavelengths apart are the equilibrium positions of P and Q?' % DXE,
   '2.5', ['2', '3', '5'], 'B',
   r'由圖，$\lambda=0.4$ m（波峰在 0.1 m 及 0.5 m）。P 在 0.1 m、Q 在 1.1 m，相距 1.0 m，$\dfrac{1.0}{0.4}=2.5$ 個波長。A：只數了 P 之後的波峰數目；C：數了 P 至 Q 之間的波峰（連 P 共 3 個）；D：數的是半個波長的數目。',
   r'From the graph $\lambda=0.4$ m (crests at 0.1 m and 0.5 m). P is at 0.1 m and Q at 1.1 m, 1.0 m apart, i.e. $\dfrac{1.0}{0.4}=2.5$ wavelengths. A: only the crests after P are counted; C: the crests from P to Q (3 including P) are counted; D: the number of half-wavelengths is counted.',
   **G('x', 'm', 'cm', 1.2, 4, 0.05, 1, [(sinf(3, 0.4), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], [-3, 3],
       pts=[('P', 0.1, 3, 'above'), ('Q', 1.1, -3, 'below')]))

# M8 中：兩時刻相隔多少個周期
mc(2, r'下圖為一列橫波上某粒子的%s。粒子在時刻 X 和時刻 Y 的位置如圖所示。以周期 $T$ 表示，X 和 Y 相隔多少時間？' % DTZ,
   r'The figure shows the %s of a particle on a transverse wave. The particle is at the positions shown at instants X and Y. In terms of the period $T$, how long is the time interval between X and Y?' % DTE,
   '$1.5T$', ['$3T$', '$2T$', '$0.6T$'], 'D',
   r'由圖，相鄰兩個波峰相隔 0.4 s，$T=0.4$ s。X 在 0.1 s、Y 在 0.7 s，相隔 0.6 s $=\dfrac{0.6}{0.4}T=1.5T$。A：數的是半個周期的數目；B：數了 X 至 Y 之間的波峰數目；C：把以秒為單位的 0.6 直接當作周期數。',
   r'From the graph adjacent crests are 0.4 s apart, so $T=0.4$ s. X is at 0.1 s and Y at 0.7 s, 0.6 s apart $=\dfrac{0.6}{0.4}T=1.5T$. A: the number of half-periods is counted; B: the crests from X to Y are counted; C: 0.6 (in seconds) is taken directly as the number of periods.',
   **G('t', 's', 'cm', 1.0, 3, 0.05, 1, [(sinf(2, 0.4), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0], [-2, 2],
       pts=[('X', 0.1, 2, 'above'), ('Y', 0.7, -2, 'below')]))

# M9 易：學生把位移–時間圖當作位移–距離圖
mc(1, r'下圖為一列水波經過時，水面上一個浮標的%s。一名學生寫下以下三句：\par (1) 水波的周期是 0.5 s。\par (2) 水波的頻率是 2 Hz。\par (3) 水波的波長是 0.5 m。\par 哪些句子正確？' % DTZ,
   r'The figure shows the %s of a float on a water surface as water waves pass. A student writes the following three statements:\par (1) The period of the water waves is 0.5 s.\par (2) The frequency of the water waves is 2 Hz.\par (3) The wavelength of the water waves is 0.5 m.\par Which statements are correct?' % DTE,
   st('12'), [st('1'), st('13'), st('123')], 'A',
   r'橫軸是時間，相鄰波峰相隔 0.5 s 是周期，(1) 正確；$f=\frac{1}{0.5}=2$ Hz，(2) 正確。位移–時間圖不能顯示波長，0.5 是時間而不是距離，(3) 錯。',
   r'The horizontal axis is time, so the 0.5 s between adjacent crests is the period: (1) is correct; $f=\frac{1}{0.5}=2$ Hz: (2) is correct. A displacement–time graph does not show the wavelength; 0.5 is a time, not a distance, so (3) is wrong.',
   **G('t', 's', 'cm', 2.0, 4, 0.125, 1, [(sinf(3, 0.5), TH, None)], [0.5, 1.0, 1.5, 2.0], [-3, 3]))

# M10 中：數波形求波長（只有一個刻度）
mc(2, r'下圖為一列橫波在某一時刻的%s，圖中顯示由 0 至 0.50 m 的一段繩。該波的波長是多少？' % DXZ,
   r'The figure shows the %s of a transverse wave at a certain instant, for a section of rope from 0 to 0.50 m. What is the wavelength of the wave?' % DXE,
   '0.20 m', ['0.25 m', '0.10 m', '0.17 m'], 'C',
   r'0.50 m 內共有 2.5 個完整波形，$\lambda=\dfrac{0.50}{2.5}=0.20$ m（亦可數方格：一個波長佔 8 格，每格 0.025 m）。A：只數了 2 個波形；B：0.10 m 是半個波長；D：以為 3 個波峰代表 3 個波長。',
   r'There are 2.5 complete waves in 0.50 m, so $\lambda=\dfrac{0.50}{2.5}=0.20$ m (or count squares: one wavelength is 8 squares of 0.025 m). A: only 2 waves are counted; B: 0.10 m is half a wavelength; D: the 3 crests are taken as 3 wavelengths.',
   **G('x', 'm', 'cm', 0.5, 3, 0.025, 1, [(sinf(2, 0.2), TH, None)], [0.5], [-2, 2]))

# M11 中：由位移–時間圖及波長求波速
lam = 0.30
mc(2, r'一列波長為 0.30 m 的橫波沿繩傳播。下圖為繩上某粒子的%s。波速是多少？' % DTZ,
   r'A transverse wave of wavelength 0.30 m travels along a string. The figure shows the %s of a particle on the string. What is the wave speed?' % DTE,
   '1.5 %s' % VE, ['0.060 %s' % VE, '0.50 %s' % VE, '3.0 %s' % VE], 'D',
   r'0.60 s 內有 3 個完整振動，$T=0.20$ s，$f=5.0$ Hz；$v=f\lambda=5.0\times0.30=1.5$ %s。A：誤用 $v=\lambda T$；B：把整幅圖的 0.60 s 當作周期；C：把半個周期 0.10 s 當作周期。' % VE,
   r'There are 3 complete oscillations in 0.60 s, so $T=0.20$ s and $f=5.0$ Hz; $v=f\lambda=5.0\times0.30=1.5$ %s. A: $v=\lambda T$ is wrongly used; B: the whole 0.60 s is taken as the period; C: half a period (0.10 s) is taken as the period.' % VE,
   **G('t', 's', 'cm', 0.6, 3, 0.025, 1, [(sinf(-2, 0.2), TH, None)], [0.2, 0.4, 0.6], [-2, 2]))

# M12 中：兩幅圖合求波速
mc(2, r'圖 1 和圖 2 是同一列沿繩傳播的橫波的兩幅線圖。該波的波速是多少？',
   r'Graph 1 and Graph 2 are two graphs of the same transverse wave travelling along a string. What is the wave speed?',
   '4.0 %s' % VE, ['0.25 %s' % VE, '0.16 %s' % VE, '2.0 %s' % VE], 'A',
   r'圖 1 是位移–距離圖：$\lambda=0.8$ m；圖 2 是位移–時間圖：$T=0.2$ s。$v=\dfrac{\lambda}{T}=\dfrac{0.8}{0.2}=4.0$ %s。B：計算了 $\dfrac{T}{\lambda}$；C：計算了 $\lambda T$；D：把兩幅圖橫軸的全長相除 $\dfrac{1.2}{0.6}$。' % VE,
   r'Graph 1 is a displacement–distance graph: $\lambda=0.8$ m; Graph 2 is a displacement–time graph: $T=0.2$ s. $v=\dfrac{\lambda}{T}=\dfrac{0.8}{0.2}=4.0$ %s. B: $\dfrac{T}{\lambda}$ is calculated; C: $\lambda T$ is calculated; D: the full lengths of the two axes are divided, $\dfrac{1.2}{0.6}$.' % VE,
   **figs(wg2, (('x', 'm', 'cm', 1.2, 3, 0.1, 1, [(sinf(2, 0.8), TH, None)], [0.4, 0.8, 1.2], [-2, 2]), {}),
          (('t', 's', 'cm', 0.6, 3, 0.05, 1, [(sinf(2, 0.2, math.pi / 2), TH, None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [-2, 2]), {})))

# M13 中：距離軸以 cm 為單位
mc(2, r'一個頻率為 25 Hz 的振動器在繩上產生一列橫波。下圖為該波在某一時刻的%s。波速是多少？' % DXZ,
   r'A vibrator of frequency 25 Hz produces a transverse wave on a string. The figure shows the %s of the wave at a certain instant. What is the wave speed?' % DXE,
   '3.0 %s' % VE, ['300 %s' % VE, '0.48 %s' % VE, '2.1 %s' % VE], 'B',
   r'由圖，$\lambda=12$ cm $=0.12$ m；$v=f\lambda=25\times0.12=3.0$ %s。A：沒有把 cm 化為 m；C：計算了 $\dfrac{\lambda}{f}=\dfrac{12}{25}$；D：計算了 $\dfrac{f}{\lambda}=\dfrac{25}{12}$。' % VE,
   r'From the graph $\lambda=12$ cm $=0.12$ m; $v=f\lambda=25\times0.12=3.0$ %s. A: cm is not converted to m; C: $\dfrac{\lambda}{f}=\dfrac{12}{25}$ is calculated; D: $\dfrac{f}{\lambda}=\dfrac{25}{12}$ is calculated.' % VE,
   **G('x', 'cm', 'cm', 36, 3, 1.5, 1, [(sinf(2, 12, math.pi), TH, None)], [6, 12, 18, 24, 30, 36], [-2, 2]))

# M14 中：時間軸以 ms 為單位
mc(2, r'繩上一點被一個振動器推動而振動。下圖為該點的%s。振動的頻率是多少？' % DTZ,
   r'A point on a string is made to vibrate by a vibrator. The figure shows the %s of the point. What is the frequency of vibration?' % DTE,
   '250 Hz', ['0.25 Hz', '500 Hz', '83 Hz'], 'C',
   r'相鄰波峰相隔 4.0 ms，$T=4.0\times10^{-3}$ s，$f=\dfrac{1}{4.0\times10^{-3}}=250$ Hz。A：沒有把 ms 化為 s；B：把波峰至相鄰波谷的 2.0 ms 當作周期；D：把整幅圖的 12 ms 當作周期。',
   r'Adjacent crests are 4.0 ms apart, so $T=4.0\times10^{-3}$ s and $f=\dfrac{1}{4.0\times10^{-3}}=250$ Hz. A: ms is not converted to s; B: crest to adjacent trough (2.0 ms) is taken as the period; D: the whole 12 ms is taken as the period.',
   **G('t', 'ms', 'mm', 12, 2, 0.5, 0.5, [(sinf(1.5, 4.0), TH, None)], [2, 4, 6, 8, 10, 12], [-1.5, 1.5]))

# M15 中：由波長及波速求周期
mc(2, r'一列橫波以 2.0 %s 沿繩傳播。下圖為該波在某一時刻的%s。波的周期是多少？' % (VE, DXZ),
   r'A transverse wave travels along a rope at 2.0 %s. The figure shows the %s of the wave at a certain instant. What is the period of the wave?' % (VE, DXE),
   '0.25 s', ['4.0 s', '1.0 s', '0.125 s'], 'D',
   r'由圖，$\lambda=0.50$ m；$T=\dfrac{\lambda}{v}=\dfrac{0.50}{2.0}=0.25$ s。A：求出的是頻率的數值 $\dfrac{v}{\lambda}=4.0$；B：計算了 $\lambda v$；C：把波峰至相鄰波谷的 0.25 m 當作波長。',
   r'From the graph $\lambda=0.50$ m; $T=\dfrac{\lambda}{v}=\dfrac{0.50}{2.0}=0.25$ s. A: this is the value of the frequency $\dfrac{v}{\lambda}=4.0$; B: $\lambda v$ is calculated; C: crest to adjacent trough (0.25 m) is taken as the wavelength.',
   **G('x', 'm', 'cm', 1.25, 4, 0.0625, 1, [(sinf(3, 0.5, math.pi / 2), TH, None)], [0.25, 0.5, 0.75, 1.0, 1.25], [-3, 3]))

# M16 中：由位移–時間圖及波速求波長
mc(2, r'一列橫波以 6.0 %s 沿繩傳播。下圖為繩上某粒子的%s。波長是多少？' % (VE, DTZ),
   r'A transverse wave travels along a string at 6.0 %s. The figure shows the %s of a particle on the string. What is the wavelength?' % (VE, DTE),
   '0.24 m', ['150 m', '0.0067 m', '0.12 m'], 'B',
   r'由圖，$T=0.04$ s；$\lambda=vT=6.0\times0.04=0.24$ m。A：計算了 $\dfrac{v}{T}$；C：計算了 $\dfrac{T}{v}$；D：把波峰至相鄰波谷的 0.02 s 當作周期。',
   r'From the graph $T=0.04$ s; $\lambda=vT=6.0\times0.04=0.24$ m. A: $\dfrac{v}{T}$ is calculated; C: $\dfrac{T}{v}$ is calculated; D: crest to adjacent trough (0.02 s) is taken as the period.',
   **G('t', 's', 'cm', 0.12, 3, 0.005, 1, [(sinf(2, 0.04), TH, None)], [0.02, 0.04, 0.06, 0.08, 0.10, 0.12], [-2, 2]))

# M17 中：頻率加倍後兩幅圖的變化
mc(2, r'一名學生上下擺動一條長繩的一端，產生一列橫波。他把擺動的頻率加倍，振幅不變。與原來比較，下列哪些有關新的波的敘述正確？\par (1) 在位移–距離關係線圖上，相鄰兩個波峰的距離減半。\par (2) 在繩上一粒子的位移–時間關係線圖上，相鄰兩個波峰的時間間隔減半。\par (3) 在繩上一粒子的位移–時間關係線圖上，相鄰兩個波峰的時間間隔不變。',
   r'A student moves one end of a long rope up and down to produce a transverse wave. He doubles the frequency, keeping the amplitude unchanged. Compared with before, which of the following statements about the new wave are correct?\par (1) On the displacement–distance graph, the separation of adjacent crests is halved.\par (2) On the displacement–time graph of a particle on the rope, the time between adjacent crests is halved.\par (3) On the displacement–time graph of a particle on the rope, the time between adjacent crests is unchanged.',
   st('12'), [st('1'), st('2'), st('23')], 'C',
   r'波速由繩決定，不變。$f$ 加倍，$T=\frac{1}{f}$ 減半，(2) 正確、(3) 錯；$\lambda=\frac{v}{f}$ 減半，(1) 正確。',
   r'The wave speed depends on the rope and is unchanged. Doubling $f$ halves $T=\frac{1}{f}$: (2) is correct and (3) is wrong; $\lambda=\frac{v}{f}$ is halved: (1) is correct.')

# M18 中：波進入波速較慢的繩
mc(2, r'一列橫波由一條幼繩傳到一條粗繩，波在粗繩上的波速較慢。與在幼繩上比較，下列哪些有關粗繩上的波的敘述正確？\par (1) 頻率相同。\par (2) 在位移–距離關係線圖上，相鄰兩個波峰的距離較短。\par (3) 在粗繩上一粒子的位移–時間關係線圖上，相鄰兩個波峰的時間間隔較短。',
   r'A transverse wave passes from a thin rope into a thick rope, in which the wave speed is lower. Compared with the wave on the thin rope, which of the following statements about the wave on the thick rope are correct?\par (1) The frequency is the same.\par (2) On the displacement–distance graph, the separation of adjacent crests is shorter.\par (3) On the displacement–time graph of a particle on the thick rope, the time between adjacent crests is shorter.',
   st('12'), [st('1'), st('13'), st('23')], 'D',
   r'頻率由波源決定，不變，(1) 正確，所以周期亦不變，位移–時間圖上相鄰波峰的時間間隔相同，(3) 錯。$\lambda=\frac{v}{f}$，$v$ 較小，$\lambda$ 較短，(2) 正確。',
   r'The frequency is set by the source and is unchanged: (1) is correct; so the period is unchanged and the time between adjacent crests on the displacement–time graph is the same: (3) is wrong. $\lambda=\frac{v}{f}$ with a smaller $v$ gives a shorter $\lambda$: (2) is correct.')

# M19 中：一段時間內經過的完整波數
mc(2, r'下圖為一列水波經過時，水面上一片樹葉的%s。在 3.0 s 內有多少個完整的波經過樹葉？' % DTZ,
   r'The figure shows the %s of a leaf on a water surface as water waves pass. How many complete waves pass the leaf in 3.0 s?' % DTE,
   '5', ['1.8', '10', '3'], 'B',
   r'由圖，$T=0.6$ s，$f=\dfrac{1}{0.6}$ Hz；3.0 s 內經過 $\dfrac{3.0}{0.6}=5$ 個完整的波。A：計算了 $3.0\times0.6$；C：數的是半個波的數目；D：只數了圖中顯示的 3 個波形（圖只顯示 1.8 s）。',
   r'From the graph $T=0.6$ s; in 3.0 s, $\dfrac{3.0}{0.6}=5$ complete waves pass. A: $3.0\times0.6$ is calculated; C: half-waves are counted; D: only the 3 cycles shown are counted (the graph covers only 1.8 s).',
   **G('t', 's', 'cm', 1.8, 3, 0.075, 1, [(sinf(2, 0.6, math.pi / 2), TH, None)], [0.3, 0.6, 0.9, 1.2, 1.5, 1.8], [-2, 2]))

# M20 中：粒子在一段時間內走過的路程
mc(2, r'下圖為一列橫波上某粒子的%s。由 $t=0$ 至 $t=1.0$ s，粒子走過的總路程是多少？' % DTZ,
   r'The figure shows the %s of a particle on a transverse wave. What is the total distance travelled by the particle from $t=0$ to $t=1.0$ s?' % DTE,
   '15 cm', ['3 cm', '12 cm', '30 cm'], 'A',
   r'由圖，$A=3$ cm，$T=0.8$ s。每個周期走 $4A=12$ cm；1.0 s $=1.25T$，路程 $=1.25\times12=15$ cm（$5A$）。B：3 cm 是 $t=1.0$ s 時的位移，不是路程；C：只計了一個周期；D：把波峰至波谷的 6 cm 當作振幅。',
   r'From the graph $A=3$ cm and $T=0.8$ s. Each period the particle travels $4A=12$ cm; 1.0 s $=1.25T$, so the distance $=1.25\times12=15$ cm ($5A$). B: 3 cm is the displacement at $t=1.0$ s, not the distance; C: only one period is counted; D: the crest-to-trough height 6 cm is taken as the amplitude.',
   **G('t', 's', 'cm', 1.6, 4, 0.1, 1, [(sinf(3, 0.8), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6], [-3, 3]))

# M21 中：速度為零的時刻
mc(2, r'下圖為一列橫波上某粒子的%s。在下列哪些時刻，粒子的速度為零？\par (1) $t=0.1$ s \quad (2) $t=0.2$ s \quad (3) $t=0.3$ s' % DTZ,
   r'The figure shows the %s of a particle on a transverse wave. At which of the following instants is the velocity of the particle zero?\par (1) $t=0.1$ s \quad (2) $t=0.2$ s \quad (3) $t=0.3$ s' % DTE,
   st('13'), [st('2'), st('12'), st('123')], 'C',
   r'在 0.1 s 粒子在波峰、在 0.3 s 在波谷，位移最大，瞬時靜止，(1)、(3) 正確。在 0.2 s 粒子在平衡位置，速率最大，(2) 錯。',
   r'At 0.1 s the particle is at a crest and at 0.3 s at a trough: maximum displacement, momentarily at rest, so (1) and (3) are correct. At 0.2 s it is at the equilibrium position with maximum speed, so (2) is wrong.',
   **G('t', 's', 'cm', 0.8, 3, 0.05, 1, [(sinf(2, 0.4), TH, None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8], [-2, 2]))

# M22 易：某時刻的位置及運動方向
mc(1, r'下圖為一列橫波上某粒子的%s。取向上的位移為正。下列哪一項正確描述粒子在 $t=0.15$ s 的情況？' % DTZ,
   r'The figure shows the %s of a particle on a transverse wave. Upward displacement is taken as positive. Which of the following correctly describes the particle at $t=0.15$ s?' % DTE,
   ('在平衡位置，正向下運動', 'at the equilibrium position, moving downwards'),
   [('在平衡位置，正向上運動', 'at the equilibrium position, moving upwards'),
    ('在波谷，瞬時靜止', 'at a trough, momentarily at rest'),
    ('在波峰，瞬時靜止', 'at a crest, momentarily at rest')], 'D',
   r'在 $t=0.15$ s，曲線穿過時間軸，位移為零；之後位移變成負值，所以粒子正向下運動。A：方向相反；B：波谷在 0.30 s；C：波峰在 0 和 0.60 s。',
   r'At $t=0.15$ s the curve crosses the time axis, so the displacement is zero; afterwards the displacement becomes negative, so the particle is moving downwards. A: wrong direction; B: the trough is at 0.30 s; C: the crests are at 0 and 0.60 s.',
   **G('t', 's', 'cm', 1.2, 5, 0.05, 1, [(sinf(4, 0.6, math.pi / 2), TH, None)], [0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05, 1.2], [-4, 4]))

# M23 難：兩幅圖合判斷傳播方向
mc(3, r'圖 1 為一列沿繩傳播的橫波在 $t=0$ 的%s。圖 2 為繩上位於 $x=0$ 的粒子 O 由 $t=0$ 起的%s。取向上的位移為正。波向哪一方向傳播？' % (DXZ, DTZ),
   r'Graph 1 is the %s of a transverse wave on a string at $t=0$. Graph 2 is the %s of particle O at $x=0$ on the string, starting from $t=0$. Upward displacement is taken as positive. In which direction does the wave travel?' % (DXE, DTE),
   ('向右', 'to the right'),
   [('向左', 'to the left'), ('不能確定，因為兩幅圖顯示的是不同的物理量', 'cannot be determined, because the two graphs show different quantities'),
    ('不能確定，因為沒有提供波速', 'cannot be determined, because the wave speed is not given')], 'B',
   r'由圖 2，O 在 $t=0$ 位於平衡位置並開始向下運動。在圖 1 中，O 右邊的粒子位移為正、左邊的為負（在 $x=0$ 左邊延伸波形）。O 將跟隨「後面」粒子的位移，要向下即後面的粒子在下方，所以波由左邊傳來，向右傳播。兩幅圖合用便可判斷，不需要波速。',
   r'From Graph 2, O is at the equilibrium position at $t=0$ and starts moving downwards. In Graph 1, particles just to the right of O have positive displacement and those to the left (extend the waveform beyond $x=0$) negative. O follows the particle “behind” it; moving down means the particle behind is below, so the wave comes from the left and travels to the right. The two graphs together are enough; the wave speed is not needed.',
   **figs(wg2, (('x', 'm', 'cm', 1.6, 3, 0.1, 1, [(sinf(2, 0.8), TH, None)], [0.4, 0.8, 1.2, 1.6], [-2, 2]), {}),
          (('t', 's', 'cm', 0.8, 3, 0.05, 1, [(sinf(-2, 0.4), TH, None)], [0.2, 0.4, 0.6, 0.8], [-2, 2]), {}),
          caps=(('圖 1', 'Graph 1'), ('圖 2（粒子 O）', 'Graph 2 (particle O)'))))

# M24 難：由位移–距離圖選粒子的位移–時間圖（向左傳播）
mc(3, r'一列橫波沿繩向左傳播。上圖為該波在 $t=0$ 的%s，P 是繩上一粒子。取向上的位移為正。下列哪一幅線圖最能顯示 P 由 $t=0$ 起的位移 $y$ 隨時間 $t$ 的變化？' % DXZ,
   r'A transverse wave travels to the left along a string. The upper figure is the %s of the wave at $t=0$, and P is a particle on the string. Upward displacement is taken as positive. Which graph best shows how the displacement $y$ of P varies with time $t$ from $t=0$?' % DXE,
   'C', ['A', 'B', 'D'], 'C',
   r'$t=0$ 時 P 在平衡位置，所以 B、D（由最大位移開始）錯。波向左傳，P「後面」的粒子在 P 的右邊，位移為負，所以 P 下一刻向下運動，選 C。A：當作波向右傳播。',
   r'At $t=0$ P is at the equilibrium position, so B and D (starting from maximum displacement) are wrong. The wave travels to the left, so the particle “behind” P is on its right, where the displacement is negative; P moves downwards next, so C. A: the wave is taken as travelling to the right.',
   **figs(combo, ('x', 'm', 'cm', 1.2, 3, 0.05, 1, [(sinf(2, 0.6), TH, None)], [0.3, 0.6, 0.9, 1.2], [-2, 2]),
          {'pts': [('P', 0.3, 0, 'above right')], 'arr': 'left'},
          [sinf(1, 1), lambda u: math.cos(PI2 * u), sinf(-1, 1), lambda u: -math.cos(PI2 * u)]), optfig=True)

# M25 難：由粒子的位移–時間圖選位移–距離圖
mc(3, r'一列橫波以 3.0 %s 沿繩向右傳播。上圖為繩上位於 $x=0$ 的粒子 O 的%s，取向上的位移為正。下列哪一幅線圖最能顯示 $t=0$ 時繩由 $x=0$ 至 $x=1.2$ m 的形狀？（$x$ 以 m 為單位。）' % (VE, DTZ),
   r'A transverse wave travels to the right along a string at 3.0 %s. The upper figure is the %s of particle O at $x=0$, with upward displacement positive. Which graph best shows the shape of the string from $x=0$ to $x=1.2$ m at $t=0$? ($x$ is in m.)' % (VE, DTE),
   'D', ['A', 'B', 'C'], 'D',
   r'由上圖 $T=0.2$ s，$\lambda=vT=3.0\times0.2=0.6$ m，所以在 1.2 m 內有兩個完整波形，B、C（$\lambda=0.3$ m，誤用 $\frac{T}{2}$）錯。O 在 $t=0$ 位於平衡位置並將向上運動。波向右傳，O 的「後面」在 $x<0$；繩上 $x>0$ 的粒子重複 O 稍早的運動，O 在稍早之前位移為負，所以 $x$ 稍大於 0 的位移為負，選 D。A：波形上下倒轉。',
   r'From the upper graph $T=0.2$ s, so $\lambda=vT=3.0\times0.2=0.6$ m and there are two complete waves in 1.2 m; B and C ($\lambda=0.3$ m, using $\frac{T}{2}$) are wrong. At $t=0$ O is at equilibrium and about to move up. The wave travels right, so particles at $x>0$ repeat what O did a little earlier; just before $t=0$ O had negative displacement, so the string just beyond $x=0$ is below the axis: D. A is upside down.',
   **figs(combo, ('t', 's', 'cm', 0.6, 3, 0.025, 1, [(sinf(2, 0.2), TH, None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [-2, 2]),
          {'xlab': None},
          [sinf(1, 0.6), sinf(-1, 0.3), sinf(1, 0.3), sinf(-1, 0.6)], hx='x', umax=1.2,
          labels=[(0.6, '0.6'), (1.2, '1.2')]), optfig=True)

# M26 中：波形不由原點開始
mc(2, r'下圖為一列沿繩傳播的橫波在某一時刻的%s。該波的波長是多少？' % DXZ,
   r'The figure shows the %s of a transverse wave on a rope at a certain instant. What is the wavelength of the wave?' % DXE,
   '0.70 m', ['0.35 m', '0.90 m', '1.40 m'], 'A',
   r'相鄰兩個波谷在 0.2 m 和 0.9 m，$\lambda=0.9-0.2=0.70$ m（或由波峰 0.55 m 至 1.25 m）。B：波谷至相鄰波峰，只是半個波長；C：只讀了第二個波谷的位置，沒有減去第一個波谷的位置；D：兩個波長。',
   r'Adjacent troughs are at 0.2 m and 0.9 m, so $\lambda=0.9-0.2=0.70$ m (or crests at 0.55 m and 1.25 m). B: trough to adjacent crest is half a wavelength; C: only the position of the second trough is read, without subtracting that of the first; D: two wavelengths.',
   **G('x', 'm', 'cm', 1.6, 4, 0.1, 1, [(sinf(-3, 0.7, math.pi / 2, 0.2), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6], [-3, 3]))

# M27 易：單位換算
mc(1, r'下圖為一列橫波在某一時刻的%s。以 m 為單位，該波的振幅和波長分別是多少？' % DXZ,
   r'The figure shows the %s of a transverse wave at a certain instant. In metres, what are the amplitude and the wavelength of the wave?' % DXE,
   ('振幅 0.008 m，波長 0.24 m', 'amplitude 0.008 m, wavelength 0.24 m'),
   [('振幅 0.016 m，波長 0.24 m', 'amplitude 0.016 m, wavelength 0.24 m'),
    ('振幅 0.008 m，波長 0.12 m', 'amplitude 0.008 m, wavelength 0.12 m'),
    ('振幅 0.08 m，波長 2.4 m', 'amplitude 0.08 m, wavelength 2.4 m')], 'B',
   r'振幅 $=8$ mm $=0.008$ m；相鄰波峰相距 24 cm，波長 $=0.24$ m。A：振幅量了波峰至波谷；C：波長量了波峰至相鄰波谷；D：單位換算錯誤（1 mm $=0.001$ m，1 cm $=0.01$ m）。',
   r'Amplitude $=8$ mm $=0.008$ m; adjacent crests are 24 cm apart, so the wavelength $=0.24$ m. A: the amplitude is measured from crest to trough; C: the wavelength is measured from crest to adjacent trough; D: wrong unit conversion (1 mm $=0.001$ m, 1 cm $=0.01$ m).',
   **G('x', 'cm', 'mm', 72, 10, 3, 2, [(sinf(8, 24, 0, 3), TH, None)], [12, 24, 36, 48, 60, 72], [-8, -4, 4, 8]))

# M28 易：單憑位移–時間圖不能求得的量
mc(1, r'一名學生只得到一列行進波上某粒子的%s，沒有其他資料。他\textbf{不能}單憑這幅圖求得下列哪一個量？' % DTZ,
   r'A student has only the %s of a particle on a travelling wave, and no other information. Which of the following quantities can he \textbf{not} find from this graph alone?' % DTE,
   ('波長', 'wavelength'), [('周期', 'period'), ('頻率', 'frequency'), ('振幅', 'amplitude')], 'A',
   r'位移–時間圖的橫軸是時間，可讀出周期（因而求得頻率），縱軸可讀出振幅；但圖上沒有距離的資料，不能求得波長（還要知道波速，或另有位移–距離圖）。',
   r'The horizontal axis of a displacement–time graph is time, so the period (and hence the frequency) can be read, and the amplitude from the vertical axis; but there is no information about distance, so the wavelength cannot be found (the wave speed, or a displacement–distance graph, is also needed).')

# M29 易：縱波的位移–距離圖
mc(1, r'一列縱波沿一條長彈簧傳播。下圖為該波在某一時刻的%s，取向右的位移為正。該波的波長是多少？' % DXZ,
   r'A longitudinal wave travels along a long spring. The figure shows the %s of the wave at a certain instant, with displacement to the right taken as positive. What is the wavelength of the wave?' % DXE,
   '0.24 m', ['0.12 m', '0.48 m', '0.06 m'], 'C',
   r'縱波的位移–距離圖讀法與橫波相同：相鄰兩個「波峰」（最大正位移）相距一個波長，$\lambda=0.24$ m。A：只量了半個波長；B：整幅圖的長度（兩個波長）；D：四分之一波長。',
   r'A displacement–distance graph of a longitudinal wave is read in the same way: adjacent “crests” (maximum positive displacement) are one wavelength apart, $\lambda=0.24$ m. A: half a wavelength; B: the whole graph (two wavelengths); D: a quarter of a wavelength.',
   **G('x', 'm', 'mm', 0.48, 3, 0.02, 1, [(sinf(2, 0.24, math.pi), TH, None)], [0.06, 0.12, 0.18, 0.24, 0.30, 0.36, 0.42, 0.48], [-2, 2]))

# M30 中：只標出一個刻度
mc(2, r'下圖為一列橫波在某一時刻的%s。橫軸只標出 0.36 m 一個刻度，方格大小相同。該波的波長是多少？' % DXZ,
   r'The figure shows the %s of a transverse wave at a certain instant. Only one value, 0.36 m, is marked on the horizontal axis; all squares are the same size. What is the wavelength of the wave?' % DXE,
   '0.72 m', ['0.36 m', '0.18 m', '1.08 m'], 'D',
   r'0.36 m 是第一個波谷，由 $x=0$ 的波峰至這波谷是半個波長（6 格，每格 0.06 m）。$\lambda=2\times0.36=0.72$ m（12 格）。A：把波峰至波谷當作一個波長；B：四分之一波長；C：由 $x=0$ 至第二個波谷的距離（1.5 個波長）。',
   r'0.36 m is the first trough; from the crest at $x=0$ to this trough is half a wavelength (6 squares of 0.06 m). $\lambda=2\times0.36=0.72$ m (12 squares). A: crest to trough is taken as one wavelength; B: a quarter of a wavelength; C: from $x=0$ to the second trough (1.5 wavelengths).',
   **G('x', 'm', 'cm', 1.44, 3, 0.06, 1, [(sinf(2, 0.72, math.pi / 2), TH, None)], [0.36], [-2, 2]))

# M31 中：第一個波峰至第三個波谷
mc(2, r'下圖為繩上某粒子的%s，時間軸只標出粒子第一次到達波峰（0.05 s）及第三次到達波谷（0.55 s）的時刻。振動的頻率是多少？' % DTZ,
   r'The figure shows the %s of a particle on a string. The time axis marks only the instants when the particle first reaches a crest (0.05 s) and reaches a trough for the third time (0.55 s). What is the frequency of vibration?' % DTE,
   '5.0 Hz', ['2.0 Hz', '4.0 Hz', '6.0 Hz'], 'A',
   r'由第一個波峰至第三個波谷共 2.5 個周期：$2.5T=0.55-0.05=0.50$ s，$T=0.20$ s，$f=5.0$ Hz。B：把 0.50 s 當作周期；C：以為相隔 2 個周期；D：以為相隔 3 個周期。',
   r'From the first crest to the third trough is 2.5 periods: $2.5T=0.55-0.05=0.50$ s, so $T=0.20$ s and $f=5.0$ Hz. B: 0.50 s is taken as the period; C: 2 periods are assumed; D: 3 periods are assumed.',
   **G('t', 's', 'cm', 0.6, 3, 0.025, 1, [(sinf(2, 0.2), TH, None)], [0.05, 0.55], [-2, 2]))

# M32 中：由數據表求頻率
ts = [0.15 * i for i in range(8)]
ys = [3.0 * math.sin(PI2 * t_ / 0.6) for t_ in ts]
yv = [('0' if abs(y_) < 1e-9 else ('$%s$' % sf(y_, 2)).replace('$-', '$-')) for y_ in ys]
assert yv[1] == '$3.0$' and yv[3] == '$-3.0$'
mc(2, r'一名學生用感應器量度水面上一個浮標的位移 $y$（向上為正），結果如下表。浮標的振動頻率最接近多少？',
   r'A student uses a sensor to measure the displacement $y$ (upward positive) of a float on a water surface. The results are shown in the table. What is the closest value of the frequency of the float?',
   '1.7 Hz', ['0.60 Hz', '3.3 Hz', '6.7 Hz'], 'B',
   r'浮標在 $t=0.15$ s 及 0.75 s 到達最高點，$T=0.60$ s，$f=\dfrac{1}{0.60}=1.7$ Hz。A：把周期的數值當作頻率；C：把由最高點至最低點的 0.30 s 當作周期；D：把讀數之間的 0.15 s 當作周期。',
   r'The float is at its highest point at $t=0.15$ s and 0.75 s, so $T=0.60$ s and $f=\dfrac{1}{0.60}=1.7$ Hz. A: the value of the period is taken as the frequency; C: highest to lowest point (0.30 s) is taken as the period; D: the 0.15 s between readings is taken as the period.',
   **figs(table, [(('$t$ / s', '$t$ / s'), [nf(t_) for t_ in ts]), (('$y$ / cm', '$y$ / cm'), yv)], hw=1.6, cw=1.15))

# M33 中：同一繩上兩列波的頻率比
mc(2, r'兩條相同的繩，張力相同，各有一列橫波 X 和 Y 傳播。下圖為兩列波在某一時刻的%s（實線為 X，虛線為 Y）。X 和 Y 的頻率之比 $f_\mathrm{X}:f_\mathrm{Y}$ 是多少？' % DXZ,
   r'Two identical strings under the same tension carry transverse waves X and Y. The figure shows the %ss of the two waves at a certain instant (solid line: X; dashed line: Y). What is the ratio of their frequencies $f_\mathrm{X}:f_\mathrm{Y}$?' % DXE,
   '3 : 2', ['2 : 3', '1 : 1', '9 : 4'], 'C',
   r'兩繩相同，波速相同。由圖 $\lambda_\mathrm{X}=0.4$ m、$\lambda_\mathrm{Y}=0.6$ m。$f=\dfrac{v}{\lambda}$，$f_\mathrm{X}:f_\mathrm{Y}=\dfrac{1}{0.4}:\dfrac{1}{0.6}=3:2$。A：以為頻率與波長成正比；B：以為同一介質頻率相同（相同的是波速）；D：把比例平方了。',
   r'The strings are identical, so the wave speeds are equal. From the graph $\lambda_\mathrm{X}=0.4$ m and $\lambda_\mathrm{Y}=0.6$ m. $f=\dfrac{v}{\lambda}$, so $f_\mathrm{X}:f_\mathrm{Y}=\dfrac{1}{0.4}:\dfrac{1}{0.6}=3:2$. A: frequency is taken as proportional to wavelength; B: the frequency is wrongly thought to be fixed by the medium (it is the speed that is the same); D: the ratio is squared.',
   **G('x', 'm', 'cm', 1.2, 4, 0.05, 1, [(sinf(2, 0.4), TH, None), (sinf(3, 0.6), 'very thick,dashed', None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], [-3, -2, 2, 3]))

# M34 易：比較兩幅位移–時間圖
mc(1, r'下圖為兩列不同的波上粒子 X（實線）和粒子 Y（虛線）的%s。下列哪一項正確？' % DTZ,
   r'The figure shows the %ss of particle X (solid line) and particle Y (dashed line) on two different waves. Which of the following is correct?' % DTE,
   ('振幅較大的是 X；頻率較高的是 X', 'larger amplitude: X; higher frequency: X'),
   [('振幅較大的是 X；頻率較高的是 Y', 'larger amplitude: X; higher frequency: Y'),
    ('振幅較大的是 Y；頻率較高的是 X', 'larger amplitude: Y; higher frequency: X'),
    ('振幅較大的是 Y；頻率較高的是 Y', 'larger amplitude: Y; higher frequency: Y')], 'D',
   r'X 的振幅 4 cm，Y 的 2 cm。X 的周期 0.4 s，Y 的 0.8 s；周期較短，頻率較高，所以 X 的頻率較高。A：以為曲線「較疏」的頻率較高。',
   r'The amplitude of X is 4 cm and that of Y is 2 cm. The period of X is 0.4 s and that of Y is 0.8 s; a shorter period means a higher frequency, so X has the higher frequency. A: the more “spread out” curve is wrongly taken to have the higher frequency.',
   **G('t', 's', 'cm', 1.6, 5, 0.1, 1, [(sinf(4, 0.4), TH, None), (sinf(2, 0.8), 'very thick,dashed', None)], [0.4, 0.8, 1.2, 1.6], [-4, -2, 2, 4]))

# M35 中：波峰由 P 傳到 Q 所需時間
mc(2, r'一列橫波以 0.40 %s 沿繩向右傳播。下圖為該波在某一時刻的%s。此刻在 P 處的波峰要經過多少時間才傳到 Q？' % (VE, DXZ),
   r'A transverse wave travels to the right along a rope at 0.40 %s. The figure shows the %s of the wave at a certain instant. How long does it take for the crest now at P to reach Q?' % (VE, DXE),
   '1.75 s', ['2.0 s', '0.28 s', '1.0 s'], 'A',
   r'波峰以波速移動。P 在 0.1 m，Q 在 0.8 m，$t=\dfrac{0.8-0.1}{0.40}=1.75$ s。B：用了 Q 的位置 0.8 m 而沒有減去 P 的位置；C：計算了距離乘波速；D：$\dfrac{\lambda}{v}$ 是周期，即波傳播一個波長的時間。',
   r'The crest moves at the wave speed. P is at 0.1 m and Q at 0.8 m, so $t=\dfrac{0.8-0.1}{0.40}=1.75$ s. B: the position of Q (0.8 m) is used without subtracting that of P; C: distance times speed is calculated; D: $\dfrac{\lambda}{v}$ is the period, the time to travel one wavelength.',
   **G('x', 'm', 'cm', 1.2, 4, 0.05, 1, [(sinf(3, 0.4), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], [-3, 3],
       pts=[('P', 0.1, 3, 'above'), ('Q', 0.8, 0, 'below right')], arr='right'))

# M36 易：速率最大的時刻
mc(1, r'下圖為一列橫波上某粒子的%s。在下列哪一時刻，粒子的速率最大？' % DTZ,
   r'The figure shows the %s of a particle on a transverse wave. At which of the following instants is the speed of the particle greatest?' % DTE,
   '0.6 s', ['0.3 s', '0.9 s', '1.5 s'], 'B',
   r'粒子在平衡位置（位移為零）時速率最大。在 0.6 s 曲線穿過時間軸。0.3 s 和 1.5 s 在波峰、0.9 s 在波谷，粒子瞬時靜止。',
   r'A particle has its greatest speed at the equilibrium position (zero displacement). At 0.6 s the curve crosses the time axis. At 0.3 s and 1.5 s the particle is at a crest and at 0.9 s at a trough, where it is momentarily at rest.',
   **G('t', 's', 'cm', 1.8, 5, 0.075, 1, [(sinf(4, 1.2), TH, None)], [0.3, 0.6, 0.9, 1.2, 1.5, 1.8], [-4, 4]))

# M37 易：瞬時靜止的粒子
mc(1, r'下圖為一列沿繩傳播的橫波在某一時刻的%s。P、Q、R 是繩上的粒子。此刻哪些粒子瞬時靜止？\par (1) P \quad (2) Q \quad (3) R' % DXZ,
   r'The figure shows the %s of a transverse wave on a string at a certain instant. P, Q and R are particles on the string. Which particles are momentarily at rest at this instant?\par (1) P \quad (2) Q \quad (3) R' % DXE,
   st('13'), [st('2'), st('12'), st('23')], 'A',
   r'P 在波峰、R 在波谷，位移最大，瞬時靜止。Q 在平衡位置，此刻速率最大。',
   r'P is at a crest and R at a trough: maximum displacement, momentarily at rest. Q is at the equilibrium position and has its greatest speed at this instant.',
   **G('x', 'm', 'cm', 1.0, 4, 0.05, 1, [(sinf(3, 0.5), TH, None)], [0.25, 0.5, 0.75, 1.0], [-3, 3],
       pts=[('P', 0.125, 3, 'above'), ('Q', 0.5, 0, 'below right'), ('R', 0.875, -3, 'below')]))

# M38 中：圖以外的時刻
mc(2, r'下圖為一列橫波上某粒子由 $t=0$ 至 $t=0.8$ s 的%s，取向上的位移為正。粒子一直以相同的方式振動。下列哪一項正確描述粒子在 $t=1.0$ s 的情況？' % DTZ,
   r'The figure shows the %s of a particle on a transverse wave from $t=0$ to $t=0.8$ s, with upward displacement positive. The particle keeps vibrating in the same way. Which of the following correctly describes the particle at $t=1.0$ s?' % DTE,
   ('位移為零，正向下運動', 'zero displacement, moving downwards'),
   [('位移為零，正向上運動', 'zero displacement, moving upwards'), ('位移為 +5 cm，瞬時靜止', 'displacement +5 cm, momentarily at rest'),
    ('位移為 $-5$ cm，瞬時靜止', 'displacement $-5$ cm, momentarily at rest')], 'C',
   r'由圖 $T=0.8$ s。$t=1.0$ s 與 $t=1.0-0.8=0.2$ s 的情況相同：在 0.2 s 曲線向下穿過時間軸，位移為零並正向下運動。A：方向相反；B：是 $t=0$（或 0.8 s）的情況；D：是 $t=0.4$ s 的情況。',
   r'From the graph $T=0.8$ s. The state at $t=1.0$ s is the same as at $t=1.0-0.8=0.2$ s: there the curve crosses the time axis going down, so the displacement is zero and the particle moves downwards. A: wrong direction; B: the state at $t=0$ (or 0.8 s); D: the state at $t=0.4$ s.',
   **G('t', 's', 'cm', 0.8, 6, 0.05, 1, [(sinf(5, 0.8, math.pi / 2), TH, None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8], [-5, 5]))

# M39 難：兩粒子的位移–時間圖求波速
mc(3, r'一列橫波沿繩由 P 傳向 Q，P 和 Q 相距 0.12 m，且相距少於一個波長。下圖為 P（實線）和 Q（虛線）的%s。波速是多少？' % DTZ,
   r'A transverse wave travels along a string from P to Q. P and Q are 0.12 m apart, which is less than one wavelength. The figure shows the %ss of P (solid line) and Q (dashed line). What is the wave speed?' % DTE,
   '1.2 %s' % VE, ['0.30 %s' % VE, '0.40 %s' % VE, '0.60 %s' % VE], 'B',
   r'$T=0.4$ s。Q 的曲線比 P 遲 0.1 s $=\frac{T}{4}$ 到達波峰（波先到 P），所以 PQ $=\frac{\lambda}{4}$，$\lambda=0.48$ m，$v=\dfrac{\lambda}{T}=\dfrac{0.48}{0.4}=1.2$ %s。A：誤用 $\dfrac{\mathrm{PQ}}{T}$；C：以為 Q 落後 $\frac{3T}{4}$，即 PQ $=\frac{3\lambda}{4}$；D：以為 PQ $=\frac{\lambda}{2}$。' % VE,
   r'$T=0.4$ s. Q reaches its crest 0.1 s $=\frac{T}{4}$ after P (the wave reaches P first), so PQ $=\frac{\lambda}{4}$, $\lambda=0.48$ m and $v=\dfrac{\lambda}{T}=\dfrac{0.48}{0.4}=1.2$ %s. A: $\dfrac{\mathrm{PQ}}{T}$ is wrongly used; C: Q is taken to lag by $\frac{3T}{4}$, i.e. PQ $=\frac{3\lambda}{4}$; D: PQ is taken as $\frac{\lambda}{2}$.' % VE,
   **G('t', 's', 'cm', 0.8, 3, 0.05, 1, [(sinf(2, 0.4), TH, None), (sinf(2, 0.4, 0, 0.1), 'very thick,dashed', None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8], [-2, 2]))

# M40 難：兩個時刻的波形，向左傳播
mc(3, r'一列橫波沿繩向左傳播，周期大於 0.05 s。下圖實線為 $t=0$ 時的%s，虛線為 $t=0.05$ s 時的波形。波速是多少？' % DXZ,
   r'A transverse wave travels to the left along a rope, and its period is greater than 0.05 s. In the figure, the solid line is the %s at $t=0$ and the dashed line is the waveform at $t=0.05$ s. What is the wave speed?' % DXE,
   '12 %s' % VE, ['4.0 %s' % VE, '16 %s' % VE, '8.0 %s' % VE], 'A',
   r'$\lambda=0.8$ m。波向左傳，實線向左移多少才與虛線重合？實線在 0.2 m 的波峰，左邊最近的虛線波峰在 $-0.4$ m（即虛線在 0.4 m 的波峰減一個波長），向左移了 $\frac{3}{4}\lambda=0.6$ m（周期大於 0.05 s，所以少於一個波長）。$v=\dfrac{0.6}{0.05}=12$ %s。B：以為波形向右移了 0.2 m；C：以為移了一個波長；D：以為移了半個波長。' % VE,
   r'$\lambda=0.8$ m. The wave moves left; how far must the solid curve shift left to match the dashed one? The solid crest at 0.2 m matches the nearest dashed crest on its left, at $-0.4$ m (the dashed crest at 0.4 m minus one wavelength): a shift of $\frac{3}{4}\lambda=0.6$ m (less than one wavelength since the period exceeds 0.05 s). $v=\dfrac{0.6}{0.05}=12$ %s. B: the waveform is taken to move 0.2 m to the right; C: one wavelength is assumed; D: half a wavelength is assumed.' % VE,
   **G('x', 'm', 'cm', 1.6, 3, 0.1, 1, [(sinf(2, 0.8), TH, None), (sinf(2, 0.8, 0, 0.2), 'very thick,dashed', None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6], [-2, 2], arr='left'))

# M41 易：由最高點到最低點的時間
mc(1, r'下圖為水面上一個浮標的%s。浮標由最高點移到最低點需時多少？' % DTZ,
   r'The figure shows the %s of a float on a water surface. How long does the float take to move from its highest point to its lowest point?' % DTE,
   '0.25 s', ['0.50 s', '0.125 s', '1.0 s'], 'C',
   r'由圖 $T=0.50$ s；由最高點到最低點是半個周期，$\frac{0.50}{2}=0.25$ s。A：一個周期（回到最高點）；B：由最高點到平衡位置；D：兩個周期。',
   r'From the graph $T=0.50$ s; highest to lowest point is half a period, $\frac{0.50}{2}=0.25$ s. A: one period (back to the highest point); B: highest point to the equilibrium position; D: two periods.',
   **G('t', 's', 'cm', 1.5, 4, 0.0625, 1, [(sinf(3, 0.5, math.pi / 2), TH, None)], [0.25, 0.5, 0.75, 1.0, 1.25, 1.5], [-3, 3]))

# M42 中：距離軸以 cm 為單位，求頻率
mc(2, r'一列水波在水波槽中以 0.40 %s 傳播。下圖為水波在某一時刻的%s。水波的頻率是多少？' % (VE, DXZ),
   r'Water waves travel in a ripple tank at 0.40 %s. The figure shows the %s of the water waves at a certain instant. What is the frequency of the water waves?' % (VE, DXE),
   '5.0 Hz', ['0.050 Hz', '10 Hz', '3.2 Hz'], 'B',
   r'由圖 $\lambda=8$ cm $=0.08$ m，$f=\dfrac{v}{\lambda}=\dfrac{0.40}{0.08}=5.0$ Hz。A：波長沒有化為 m（$\frac{0.40}{8}$）；C：把半個波長 4 cm 當作波長；D：計算了 $8\times0.40$。',
   r'From the graph $\lambda=8$ cm $=0.08$ m, so $f=\dfrac{v}{\lambda}=\dfrac{0.40}{0.08}=5.0$ Hz. A: the wavelength is not converted to m ($\frac{0.40}{8}$); C: half a wavelength (4 cm) is taken as the wavelength; D: $8\times0.40$ is calculated.',
   **G('x', 'cm', 'mm', 24, 3, 1, 1, [(sinf(2, 8), TH, None)], [4, 8, 12, 16, 20, 24], [-2, 2]))

# M43 中：頻率加倍後的位移–時間圖
mc(2, r'下圖為一條長繩上某粒子的%s，繩的一端由振動器推動。若把振動器的頻率加倍而振幅不變，在新的位移–時間關係線圖上，相鄰兩個波峰的時間間隔和粒子的最大位移分別是多少？' % DTZ,
   r'The figure shows the %s of a particle on a long rope, one end of which is driven by a vibrator. If the frequency of the vibrator is doubled with the amplitude unchanged, what are the time between adjacent crests and the maximum displacement of the particle on the new displacement–time graph?' % DTE,
   ('0.2 s；2 cm', '0.2 s; 2 cm'), [('0.8 s；2 cm', '0.8 s; 2 cm'), ('0.4 s；4 cm', '0.4 s; 4 cm'), ('0.2 s；1 cm', '0.2 s; 1 cm')], 'C',
   r'原來 $T=0.4$ s、$A=2$ cm。頻率加倍，$T=\frac{0.4}{2}=0.2$ s；振幅不變，最大位移仍是 2 cm。A：頻率加倍誤以為周期加倍；B：周期不變而把振幅加倍；D：把振幅也減半。',
   r'Originally $T=0.4$ s and $A=2$ cm. Doubling the frequency gives $T=\frac{0.4}{2}=0.2$ s; the amplitude is unchanged, so the maximum displacement is still 2 cm. A: the period is wrongly doubled; B: the period is unchanged and the amplitude doubled; D: the amplitude is also halved.',
   **G('t', 's', 'cm', 1.2, 3, 0.05, 1, [(sinf(2, 0.4), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], [-2, 2]))

# M44 中：進入波速加倍的介質
mc(2, r'一個 10 Hz 的振動器在繩 X 上產生一列橫波，下圖為波在繩 X 上某一時刻的%s。波隨後傳到繩 Y，波在 Y 上的波速是在 X 上的兩倍。在 Y 上，波的波長和周期分別是多少？' % DXZ,
   r'A 10 Hz vibrator produces a transverse wave on string X. The figure shows the %s of the wave on X at a certain instant. The wave then passes into string Y, where the wave speed is twice that on X. On Y, what are the wavelength and the period of the wave?' % DXE,
   ('0.60 m；0.10 s', '0.60 m; 0.10 s'), [('0.30 m；0.05 s', '0.30 m; 0.05 s'), ('0.60 m；0.20 s', '0.60 m; 0.20 s'), ('0.15 m；0.10 s', '0.15 m; 0.10 s')], 'A',
   r'在 X 上 $\lambda=0.30$ m。頻率由振動器決定，在 Y 上仍是 10 Hz，$T=0.10$ s；$\lambda=\frac{v}{f}$，$v$ 加倍，$\lambda=0.60$ m。B：以為頻率加倍、波長不變；C：以為周期亦加倍；D：把波長減半。',
   r'On X, $\lambda=0.30$ m. The frequency is set by the vibrator and is still 10 Hz on Y, so $T=0.10$ s; $\lambda=\frac{v}{f}$ with $v$ doubled gives $\lambda=0.60$ m. B: the frequency is taken to double with the wavelength unchanged; C: the period is also doubled; D: the wavelength is halved.',
   **G('x', 'm', 'cm', 0.9, 3, 0.0375, 1, [(sinf(2, 0.3, math.pi / 2), TH, None)], [0.15, 0.3, 0.45, 0.6, 0.75, 0.9], [-2, 2]))

# M45 中：一個周期內波傳播的距離與浮標走的路程
mc(2, r'下圖為一列水波在某一時刻的%s。水面上有一個小浮標。在一個周期內，水波傳播的距離和浮標走過的路程分別是多少？' % DXZ,
   r'The figure shows the %s of a water wave at a certain instant. A small float is on the water surface. In one period, what are the distance travelled by the wave and the distance travelled by the float?' % DXE,
   ('0.5 m；8 cm', '0.5 m; 8 cm'), [('0.5 m；0', '0.5 m; 0'), ('0.5 m；4 cm', '0.5 m; 4 cm'), ('8 cm；0.5 m', '8 cm; 0.5 m')], 'D',
   r'由圖 $\lambda=0.5$ m、$A=2$ cm。一個周期內波傳播一個波長 0.5 m；浮標只上下振動，由平衡位置到波峰、回到平衡位置、到波谷、再回來，路程 $=4A=8$ cm。A：浮標的位移為零，但路程不為零；B：只計了波峰至波谷；C：把兩者調亂，以為浮標隨波前進。',
   r'From the graph $\lambda=0.5$ m and $A=2$ cm. In one period the wave travels one wavelength, 0.5 m; the float only moves up and down (equilibrium, crest, equilibrium, trough, back), a distance of $4A=8$ cm. A: the displacement of the float is zero, but not the distance; B: only crest to trough is counted; C: swapped, as if the float moved along with the wave.',
   **G('x', 'm', 'cm', 1.25, 3, 0.0625, 1, [(sinf(2, 0.5), TH, None)], [0.25, 0.5, 0.75, 1.0, 1.25], [-2, 2]))

# M46 難：由位移–時間圖找某一刻
mc(3, r'一列橫波沿繩向右傳播。圖 1 為該波在某一時刻 $t_0$ 的%s，P 是繩上一粒子。圖 2 為 P 由 $t=0$ 起的%s，取向上的位移為正。$t_0$ 可能是下列哪一個時刻？' % (DXZ, DTZ),
   r'A transverse wave travels to the right along a string. Graph 1 is the %s of the wave at an instant $t_0$, and P is a particle on the string. Graph 2 is the %s of P from $t=0$, with upward displacement positive. Which of the following could be $t_0$?' % (DXE, DTE),
   '0.4 s', ['0.1 s', '0.2 s', '0.3 s'], 'D',
   r'在圖 1，P 在平衡位置；波向右傳，P「後面」（左邊）的粒子在上方，所以 P 正向上運動。在圖 2，P 位移為零並向上運動的時刻是 0、0.4 s……，所以選 D。A：0.1 s 時 P 在波峰；B：0.2 s 時 P 位移為零但向下運動；C：0.3 s 時 P 在波谷。',
   r'In Graph 1 P is at the equilibrium position; the wave travels right, so the particle “behind” P (on its left) is above it and P is moving upwards. In Graph 2, P has zero displacement and moves upwards at 0, 0.4 s, …, so D. A: at 0.1 s P is at a crest; B: at 0.2 s P has zero displacement but moves downwards; C: at 0.3 s P is at a trough.',
   **figs(wg2, (('x', 'm', 'cm', 1.6, 3, 0.1, 1, [(sinf(2, 0.8), TH, None)], [0.4, 0.8, 1.2, 1.6], [-2, 2]),
                {'pts': [('P', 0.4, 0, 'above right')], 'arr': 'right'}),
          (('t', 's', 'cm', 0.8, 3, 0.05, 1, [(sinf(2, 0.4), TH, None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8], [-2, 2]), {}),
          caps=(('圖 1（時刻 $t_0$）', 'Graph 1 (instant $t_0$)'), ('圖 2（粒子 P）', 'Graph 2 (particle P)'))))

# M47 難：波傳播一段距離時粒子走的路程
mc(3, r'一列橫波以 5.0 %s 沿繩傳播。下圖為繩上某粒子的%s。在波傳播 3.0 m 的時間內，該粒子走過的路程是多少？' % (VE, DTZ),
   r'A transverse wave travels along a string at 5.0 %s. The figure shows the %s of a particle on the string. While the wave travels 3.0 m, what distance does the particle travel?' % (VE, DTE),
   '12 cm', ['3.0 m', '8 cm', '24 cm'], 'C',
   r'所需時間 $t=\dfrac{3.0}{5.0}=0.6$ s。由圖 $T=0.4$ s、$A=2$ cm，$0.6$ s $=1.5T$，路程 $=1.5\times4A=6A=12$ cm。A：粒子不會隨波前進 3.0 m；B：只計一個周期；D：把波峰至波谷的 4 cm 當作振幅。',
   r'Time needed $t=\dfrac{3.0}{5.0}=0.6$ s. From the graph $T=0.4$ s and $A=2$ cm; $0.6$ s $=1.5T$, so the distance $=1.5\times4A=6A=12$ cm. A: the particle does not travel 3.0 m with the wave; B: only one period is counted; D: crest to trough (4 cm) is taken as the amplitude.',
   **G('t', 's', 'cm', 0.8, 3, 0.05, 1, [(sinf(2, 0.4), TH, None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8], [-2, 2]))

# M48 難：向左傳播，T/4 後 R 的位移
mc(3, r'一列頻率為 2.5 Hz 的橫波沿繩向左傳播。下圖為該波在 $t=0$ 的%s，取向上的位移為正。R 是繩上一粒子。R 在 $t=0.1$ s 的位移是多少？' % DXZ,
   r'A transverse wave of frequency 2.5 Hz travels to the left along a rope. The figure shows the %s of the wave at $t=0$, with upward displacement positive. R is a particle on the rope. What is the displacement of R at $t=0.1$ s?' % DXE,
   '+3 cm', ['$-3$ cm', '0', '+1.5 cm'], 'B',
   r'$T=\frac{1}{2.5}=0.4$ s，0.1 s $=\frac{T}{4}$。波向左傳，R「後面」（右邊）的粒子在上方，R 正由平衡位置向上運動，經 $\frac{T}{4}$ 到達波峰，位移 $=+3$ cm。A：當作波向右傳；C：經過的是半個周期才回到平衡位置；D：以為位移隨時間均勻增加。',
   r'$T=\frac{1}{2.5}=0.4$ s, so 0.1 s $=\frac{T}{4}$. The wave travels left, so the particle “behind” R (on its right) is above it; R moves up from the equilibrium position and reaches the crest after $\frac{T}{4}$: displacement $=+3$ cm. A: the wave is taken as travelling right; C: it takes half a period to return to the equilibrium position; D: the displacement is wrongly assumed to increase uniformly with time.',
   **G('x', 'm', 'cm', 1.2, 4, 0.05, 1, [(sinf(3, 0.6), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], [-3, 3],
       pts=[('R', 0.6, 0, 'above left')], arr='left'))

# M49 難：反相的兩粒子，可能的波長
mc(3, r'一列橫波沿繩由 P 傳向 Q，P 和 Q 相距 0.9 m。下圖為 P（實線）和 Q（虛線）的%s。下列哪些可能是該波的波長？\par (1) 1.8 m \quad (2) 0.6 m \quad (3) 0.36 m' % DTZ,
   r'A transverse wave travels along a string from P to Q, which are 0.9 m apart. The figure shows the %ss of P (solid line) and Q (dashed line). Which of the following could be the wavelength of the wave?\par (1) 1.8 m \quad (2) 0.6 m \quad (3) 0.36 m' % DTE,
   st('123'), [st('1'), st('12'), st('13')], 'D',
   r'由圖，P 在波峰時 Q 在波谷，兩者反相，所以 PQ $=(n+\frac{1}{2})\lambda$（$n=0,1,2,\ldots$）。$\lambda=\dfrac{0.9}{n+0.5}=1.8$ m、0.6 m、0.36 m……，三個都可能。A：只考慮了 PQ $=\frac{\lambda}{2}$。',
   r'From the graph, Q is at a trough when P is at a crest: they are in antiphase, so PQ $=(n+\frac{1}{2})\lambda$ ($n=0,1,2,\ldots$). $\lambda=\dfrac{0.9}{n+0.5}=1.8$ m, 0.6 m, 0.36 m, …, so all three are possible. A: only PQ $=\frac{\lambda}{2}$ is considered.',
   **G('t', 's', 'cm', 1.0, 3, 0.0625, 1, [(sinf(2, 0.5), TH, None), (sinf(-2, 0.5), 'very thick,dashed', None)], [0.25, 0.5, 0.75, 1.0], [-2, 2]))
for _l in (1.8, 0.6, 0.36):
    assert abs((0.9 / _l - 0.5) - round(0.9 / _l - 0.5)) < 1e-9

# M50 難：只知第一個波谷的時刻
mc(3, r'圖 1 為一列沿繩傳播的橫波在某一時刻的%s。圖 2 為繩上某粒子由 $t=0$ 起的%s，時間軸只標出粒子第一次到達波谷的時刻 0.15 s。波速是多少？' % (DXZ, DTZ),
   r'Graph 1 is the %s of a transverse wave on a string at a certain instant. Graph 2 is the %s of a particle on the string from $t=0$; the time axis marks only the instant 0.15 s when the particle first reaches a trough. What is the wave speed?' % (DXE, DTE),
   '2.5 %s' % VE, ['3.3 %s' % VE, '1.7 %s' % VE, '1.25 %s' % VE], 'A',
   r'圖 1：$\lambda=0.5$ m。圖 2：粒子由平衡位置向上，經波峰、平衡位置才到波谷，0.15 s $=\frac{3}{4}T$，$T=0.20$ s。$v=\dfrac{0.5}{0.20}=2.5$ %s。B：把 0.15 s 當作周期；C：以為 0.15 s 是半個周期（$T=0.30$ s）；D：用了半個波長 0.25 m。' % VE,
   r'Graph 1: $\lambda=0.5$ m. Graph 2: the particle starts at equilibrium moving up, then passes the crest and equilibrium before reaching the trough, so 0.15 s $=\frac{3}{4}T$ and $T=0.20$ s. $v=\dfrac{0.5}{0.20}=2.5$ %s. B: 0.15 s is taken as the period; C: 0.15 s is taken as half a period ($T=0.30$ s); D: half a wavelength (0.25 m) is used.' % VE,
   **figs(wg2, (('x', 'm', 'cm', 1.0, 3, 0.05, 1, [(sinf(2, 0.5, math.pi / 2), TH, None)], [0.25, 0.5, 0.75, 1.0], [-2, 2]), {}),
          (('t', 's', 'cm', 0.4, 3, 0.025, 1, [(sinf(2, 0.2), TH, None)], [0.15], [-2, 2]), {})))


# ======================================================================
# SQ（30 題）
# ======================================================================
def EMPTY(L, hx, hu, vu, umax, vmax, gx, gy, xt, yt, **k):
    """空白坐標（供學生畫圖）。"""
    return wg(L, hx, hu, vu, umax, vmax, gx, gy, [], xt, yt, **k)


# SQ1 易：繩波的位移–距離圖
v1 = 3.0 * 1.2
sq(1, r'一名學生以 3.0 Hz 的頻率上下擺動一條長繩的一端，產生一列橫波。下圖為該波在某一時刻的%s。' % DXZ,
   r'A student moves one end of a long rope up and down at a frequency of 3.0 Hz, producing a transverse wave. The figure shows the %s of the wave at a certain instant.' % DXE,
   [P(1, 1, r'寫出該波的振幅。', r'Write down the amplitude of the wave.', r'5 cm', r'5 cm', '1A'),
    P(1, 1, r'寫出該波的波長。', r'Write down the wavelength of the wave.', r'1.2 m（相鄰兩個波峰的距離）', r'1.2 m (distance between adjacent crests)', '1A'),
    P(2, 2, r'求波速。', r'Find the wave speed.', r'$v=f\lambda=3.0\times1.2$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v1, 2), VE),
      r'$v=f\lambda=3.0\times1.2$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v1, 2), VE), '1M+1A')],
   **G('x', 'm', 'cm', 2.4, 6, 0.1, 1, [(sinf(5, 1.2, math.pi), TH, None)], [0.4, 0.8, 1.2, 1.6, 2.0, 2.4], [-5, 5]))

# SQ2 易：浮標的位移–時間圖；為何不能求波長
sq(1, r'海面上一個浮標隨海浪上下振動。下圖為浮標的%s。' % DTZ,
   r'A buoy on the sea moves up and down with the sea waves. The figure shows the %s of the buoy.' % DTE,
   [P(1, 1, r'寫出海浪的周期。', r'Write down the period of the sea waves.', r'1.6 s', r'1.6 s', '1A'),
    P(1, 1, r'求海浪的頻率。', r'Find the frequency of the sea waves.', r'$f=\dfrac{1}{1.6}=%s$ Hz' % sf(1 / 1.6, 2), r'$f=\dfrac{1}{1.6}=%s$ Hz' % sf(1 / 1.6, 2), '1A'),
    P(2, 2, r'一名學生想由這幅圖求海浪的波長。解釋為何不能單憑這幅圖求得波長。', r'A student wants to find the wavelength of the sea waves from this graph. Explain why the wavelength cannot be found from this graph alone.',
      r'這幅圖顯示\textbf{一個}浮標的位移隨\textbf{時間}的變化，橫軸是時間 \quad 1\\圖中沒有不同位置之間距離的資料，相鄰波峰相隔的是周期，不是波長（要知道波速或另有位移–距離圖） \quad 1',
      r'The graph shows how the displacement of \textbf{one} buoy changes with \textbf{time}; the horizontal axis is time \quad 1\\It gives no information about distances between positions; adjacent crests are one period apart, not one wavelength (the wave speed or a displacement–distance graph is needed) \quad 1', '1+1')],
   **G('t', 's', 'cm', 4.8, 15, 0.2, 3, [(sinf(12, 1.6), TH, None)], [0.8, 1.6, 2.4, 3.2, 4.0, 4.8], [-12, -6, 6, 12]))

# SQ3 易：分辨兩幅圖
sq(1, r'圖 1 和圖 2 是同一列沿繩傳播的橫波的兩幅線圖。',
   r'Graph 1 and Graph 2 are two graphs of the same transverse wave travelling along a string.',
   [P(1, 1, r'哪一幅是位移–時間關係線圖？說明你怎樣判斷。', r'Which one is the displacement–time graph? State how you can tell.',
      r'圖 1，因為它的橫軸是時間', r'Graph 1, because its horizontal axis is time', '1A'),
    P(2, 2, r'寫出該波的周期和波長。', r'Write down the period and the wavelength of the wave.',
      r'周期 $=0.25$ s（由圖 1） \quad 1A\\波長 $=0.5$ m（由圖 2） \quad 1A', r'Period $=0.25$ s (from Graph 1) \quad 1A\\Wavelength $=0.5$ m (from Graph 2) \quad 1A', '1A+1A'),
    P(2, 2, r'求波速。', r'Find the wave speed.', r'$v=\dfrac{\lambda}{T}=\dfrac{0.5}{0.25}$ \quad 1M\\$=2.0$ %s \quad 1A' % VE,
      r'$v=\dfrac{\lambda}{T}=\dfrac{0.5}{0.25}$ \quad 1M\\$=2.0$ %s \quad 1A' % VE, '1M+1A')],
   **figs(wg2, (('t', 's', 'cm', 1.0, 3, 0.05, 1, [(sinf(2, 0.25, math.pi / 2), TH, None)], [0.25, 0.5, 0.75, 1.0], [-2, 2]), {}),
          (('x', 'm', 'cm', 1.5, 3, 0.075, 1, [(sinf(2, 0.5), TH, None)], [0.5, 1.0, 1.5], [-2, 2]), {})))

# SQ4 易：彈簧上縱波的位移–距離圖
sq(1, r'一列縱波沿一條長彈簧傳播。下圖為該波在某一時刻的%s，取向右的位移為正。' % DXZ,
   r'A longitudinal wave travels along a long spring. The figure shows the %s of the wave at a certain instant, with displacement to the right taken as positive.' % DXE,
   [P(1, 1, r'寫出該波的振幅。', r'Write down the amplitude of the wave.', r'1.5 cm', r'1.5 cm', '1A'),
    P(1, 1, r'寫出該波的波長。', r'Write down the wavelength of the wave.', r'0.40 m', r'0.40 m', '1A'),
    P(1, 2, r'一名學生說：「圖中的橫軸表示各圈彈簧在這一刻的位置。」指出他的錯處。', r'A student says, “The horizontal axis shows the positions of the coils of the spring at this instant.” Point out his mistake.',
      r'橫軸表示各圈彈簧的\textbf{平衡位置}（未受擾動時的位置）；縱軸才是它們在這一刻偏離平衡位置的位移（沿彈簧方向）。',
      r'The horizontal axis shows the \textbf{equilibrium positions} (undisturbed positions) of the coils; the vertical axis gives their displacements from these positions (along the spring) at that instant.', '1'),
    P(2, 2, r'該波的頻率是 2.0 Hz。求波速。', r'The frequency of the wave is 2.0 Hz. Find the wave speed.',
      r'$v=f\lambda=2.0\times0.40$ \quad 1M\\$=0.80$ %s \quad 1A' % VE, r'$v=f\lambda=2.0\times0.40$ \quad 1M\\$=0.80$ %s \quad 1A' % VE, '1M+1A')],
   **G('x', 'm', 'cm', 1.2, 2, 0.05, 0.5, [(sinf(1.5, 0.4, math.pi), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], [-1.5, 1.5]))

# SQ5 易：數據表
ts5 = [0.2 * i for i in range(8)]
ys5 = [4.0 * math.sin(PI2 * t_ / 0.8) for t_ in ts5]
yv5 = ['0' if abs(y_) < 1e-9 else '$%s$' % sf(y_, 2) for y_ in ys5]
assert yv5[:4] == ['0', '$4.0$', '0', '$-4.0$']
sq(1, r'一名學生用感應器記錄水波經過時一個軟木塞的位移 $y$（向上為正），結果如下表。',
   r'A student uses a sensor to record the displacement $y$ (upward positive) of a cork as water waves pass. The results are shown in the table.',
   [P(1, 1, r'寫出水波的振幅。', r'Write down the amplitude of the water waves.', r'4.0 cm', r'4.0 cm', '1A'),
    P(1, 1, r'寫出水波的周期。', r'Write down the period of the water waves.', r'0.80 s（例如 $t=0.2$ s 及 1.0 s 都在最高點）', r'0.80 s (e.g. highest point at $t=0.2$ s and 1.0 s)', '1A'),
    P(1, 1, r'求水波的頻率。', r'Find the frequency of the water waves.', r'$f=\dfrac{1}{0.80}=1.25$ Hz', r'$f=\dfrac{1}{0.80}=1.25$ Hz', '1A'),
    P(1, 2, r'學生想求水波的波長。寫出他還需要量度的一個量。', r'The student wants to find the wavelength. State one more quantity he needs to measure.',
      r'波速（或水面上相鄰兩個波峰之間的距離）', r'The wave speed (or the distance between adjacent crests on the water surface)', '1')],
   **figs(table, [(('$t$ / s', '$t$ / s'), [nf(t_) for t_ in ts5]), (('$y$ / cm', '$y$ / cm'), yv5)], hw=1.6, cw=1.15))

# SQ6 易：由位移–時間圖判斷運動
sq(1, r'下圖為一列橫波上某粒子的%s，取向上的位移為正。' % DTZ,
   r'The figure shows the %s of a particle on a transverse wave, with upward displacement positive.' % DTE,
   [P(1, 1, r'寫出兩個粒子瞬時靜止的時刻。', r'Write down two instants at which the particle is momentarily at rest.',
      r'0.15 s、0.45 s、0.75 s、1.05 s 中任何兩個', r'Any two of 0.15 s, 0.45 s, 0.75 s, 1.05 s', '1A'),
    P(1, 1, r'寫出兩個粒子速率最大的時刻。', r'Write down two instants at which the particle has its greatest speed.',
      r'0、0.3 s、0.6 s、0.9 s、1.2 s 中任何兩個', r'Any two of 0, 0.3 s, 0.6 s, 0.9 s, 1.2 s', '1A'),
    P(2, 2, r'粒子在 $t=0.6$ s 正向上還是向下運動？解釋你的答案。', r'Is the particle moving upwards or downwards at $t=0.6$ s? Explain your answer.',
      r'向上 \quad 1A\\在 0.6 s 之後位移由零變成正值（曲線向上） \quad 1', r'Upwards \quad 1A\\Just after 0.6 s the displacement changes from zero to positive (the curve rises) \quad 1', '1A+1')],
   **G('t', 's', 'cm', 1.2, 4, 0.05, 1, [(sinf(3, 0.6), TH, None)], [0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05, 1.2], [-3, 3]))

# SQ7 易：學生的錯誤（無圖）
sq(1, r'水波經過時，一名學生記錄了水面上一個浮標的位移，並畫出浮標的位移–時間關係線圖。圖中相鄰兩個波峰在橫軸上相隔 0.40 s，最大位移為 5 cm。他寫道：「水波的波長是 0.40 m。」',
   r'As water waves pass, a student records the displacement of a float on the water surface and plots the displacement–time graph of the float. On the graph, adjacent crests are 0.40 s apart along the horizontal axis and the maximum displacement is 5 cm. He writes, “The wavelength of the water waves is 0.40 m.”',
   [P(1, 2, r'指出學生的錯處。', r'Point out the student’s mistake.',
      r'在位移–時間圖上，相鄰波峰相隔的 0.40 s 是\textbf{周期}，不是波長。', r'On a displacement–time graph, the 0.40 s between adjacent crests is the \textbf{period}, not the wavelength.', '1'),
    P(1, 1, r'求水波的頻率。', r'Find the frequency of the water waves.', r'$f=\dfrac{1}{0.40}=2.5$ Hz', r'$f=\dfrac{1}{0.40}=2.5$ Hz', '1A'),
    P(2, 2, r'水波的速率是 0.30 %s。求水波的波長。' % VE, r'The speed of the water waves is 0.30 %s. Find the wavelength of the water waves.' % VE,
      r'$\lambda=vT=0.30\times0.40$ \quad 1M\\$=0.12$ m \quad 1A', r'$\lambda=vT=0.30\times0.40$ \quad 1M\\$=0.12$ m \quad 1A', '1M+1A')])

# SQ8 易：水波槽，預測頻率加倍
sq(1, r'水波槽中的振動器以 8.0 Hz 的頻率產生直水波。下圖為水波在某一時刻的%s。' % DXZ,
   r'A vibrator in a ripple tank produces straight water waves at a frequency of 8.0 Hz. The figure shows the %s of the water waves at a certain instant.' % DXE,
   [P(1, 1, r'寫出水波的波長。', r'Write down the wavelength of the water waves.', r'3.0 cm', r'3.0 cm', '1A'),
    P(2, 2, r'求水波的速率。', r'Find the speed of the water waves.', r'$v=f\lambda=8.0\times0.030$ \quad 1M\\$=0.24$ %s \quad 1A' % VE,
      r'$v=f\lambda=8.0\times0.030$ \quad 1M\\$=0.24$ %s \quad 1A' % VE, '1M+1A'),
    P(2, 2, r'把振動器的頻率增至 16 Hz，水深不變。預測新的波長，並解釋你的答案。', r'The frequency of the vibrator is increased to 16 Hz with the water depth unchanged. Predict the new wavelength and explain your answer.',
      r'水深不變，波速不變 \quad 1\\$\lambda=\dfrac{v}{f}=\dfrac{0.24}{16}=0.015$ m $=1.5$ cm（減半） \quad 1A', r'Same depth, so the wave speed is unchanged \quad 1\\$\lambda=\dfrac{v}{f}=\dfrac{0.24}{16}=0.015$ m $=1.5$ cm (halved) \quad 1A', '1+1A')],
   **G('x', 'cm', 'mm', 9, 3, 0.375, 1, [(sinf(2, 3, math.pi / 2), TH, None)], [1.5, 3, 4.5, 6, 7.5, 9], [-2, 2]))

# SQ9 易：時間軸以 ms 為單位
sq(1, r'一條繩被一個振動器推動。下圖為繩上一點的%s。' % DTZ,
   r'A string is driven by a vibrator. The figure shows the %s of a point on the string.' % DTE,
   [P(1, 1, r'以 s 為單位，寫出振動的周期。', r'Write down the period of vibration in s.', r'$5.0\times10^{-3}$ s', r'$5.0\times10^{-3}$ s', '1A'),
    P(1, 1, r'求振動的頻率。', r'Find the frequency of vibration.', r'$f=\dfrac{1}{5.0\times10^{-3}}=200$ Hz', r'$f=\dfrac{1}{5.0\times10^{-3}}=200$ Hz', '1A'),
    P(1, 1, r'該點在 2.0 s 內完成多少次完整振動？', r'How many complete oscillations does the point make in 2.0 s?', r'$200\times2.0=400$ 次', r'$200\times2.0=400$', '1A')],
   **G('t', 'ms', 'mm', 15, 1.0, 0.625, 0.25, [(sinf(0.75, 5.0), TH, None)], [2.5, 5, 7.5, 10, 12.5, 15], [-0.75, 0.75]))

# SQ10 中：由位移–距離圖畫粒子的位移–時間圖
sq(2, r'一列橫波以 4.0 %s 沿繩向右傳播。下圖為該波在 $t=0$ 的%s，O 是位於 $x=0$ 的粒子。取向上的位移為正。' % (VE, DXZ),
   r'A transverse wave travels to the right along a string at 4.0 %s. The figure shows the %s of the wave at $t=0$; O is the particle at $x=0$. Upward displacement is taken as positive.' % (VE, DXE),
   [P(1, 1, r'寫出該波的波長。', r'Write down the wavelength of the wave.', r'0.8 m', r'0.8 m', '1A'),
    P(2, 2, r'求該波的周期。', r'Find the period of the wave.', r'$T=\dfrac{\lambda}{v}=\dfrac{0.8}{4.0}$ \quad 1M\\$=0.2$ s \quad 1A', r'$T=\dfrac{\lambda}{v}=\dfrac{0.8}{4.0}$ \quad 1M\\$=0.2$ s \quad 1A', '1M+1A'),
    dict(P(2, 0, r'在下面的坐標上，畫出粒子 O 由 $t=0$ 至 $t=0.4$ s 的位移–時間關係線圖。', r'On the axes below, sketch the displacement–time graph of particle O from $t=0$ to $t=0.4$ s.',
           r'由原點開始，先\textbf{向下}（波向右傳，O 後面的粒子在下方） \quad 1\\正弦形曲線，振幅 2 cm、周期 0.2 s（0.05 s 在 $-2$ cm，0.15 s 在 $+2$ cm），共兩個完整周期 \quad 1',
           r'Starts at the origin and goes \textbf{down} first (the wave travels right and the particle behind O is below it) \quad 1\\Sinusoidal, amplitude 2 cm, period 0.2 s ($-2$ cm at 0.05 s, $+2$ cm at 0.15 s), two complete cycles \quad 1', '1+1'),
         **figs(EMPTY, 't', 's', 'cm', 0.4, 3, 0.025, 1, [0.1, 0.2, 0.3, 0.4], [-2, 2]))],
   **G('x', 'm', 'cm', 1.6, 3, 0.1, 1, [(sinf(2, 0.8), TH, None)], [0.4, 0.8, 1.2, 1.6], [-2, 2], pts=[('O', 0, 0, 'below right')], arr='right'))

# SQ11 中：用錄影求周期及波長（實驗）
T11 = 15 / 50
v11 = 0.84 / T11
sq(2, r'一名學生想研究繩上的橫波。她在繩上綁了一條絲帶，並在繩後放了一把米尺，然後用每秒拍攝 50 格畫面的攝錄機拍下繩的運動。',
   r'A student wants to study a transverse wave on a rope. She ties a ribbon to the rope and places a metre rule behind it, then films the rope with a video camera that records 50 frames per second.',
   [P(2, 3, r'描述她怎樣利用錄影片段畫出該波的位移–距離關係線圖。', r'Describe how she can use the video to plot the displacement–distance graph of the wave.',
      r'選取\textbf{同一格}畫面（同一時刻） \quad 1\\以米尺量度繩上不同位置（距離）的粒子偏離平衡位置（繩靜止時的位置）的位移，以位移對距離作圖 \quad 1',
      r'Choose \textbf{one single frame} (one instant) \quad 1\\Using the metre rule, measure the displacement from the equilibrium position (the position of the rope at rest) of the rope at different distances along it, and plot displacement against distance \quad 1', '1+1'),
    P(2, 2, r'絲帶由最高點到下一次到達最高點，相隔 15 格畫面。求波的周期和頻率。', r'The ribbon goes from its highest point to its next highest point in 15 frames. Find the period and the frequency of the wave.',
      r'$T=\dfrac{15}{50}=%s$ s \quad 1A\\$f=\dfrac{1}{%s}=%s$ Hz \quad 1A' % (sf(T11, 2), sf(T11, 2), sf(1 / T11, 2)),
      r'$T=\dfrac{15}{50}=%s$ s \quad 1A\\$f=\dfrac{1}{%s}=%s$ Hz \quad 1A' % (sf(T11, 2), sf(T11, 2), sf(1 / T11, 2)), '1A+1A'),
    P(2, 2, r'在某一格畫面中，相鄰兩個波峰相距 0.84 m。求波速。', r'In one frame, adjacent crests are 0.84 m apart. Find the wave speed.',
      r'$v=\dfrac{\lambda}{T}=\dfrac{0.84}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(T11, 2), sf(v11, 2), VE),
      r'$v=\dfrac{\lambda}{T}=\dfrac{0.84}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(T11, 2), sf(v11, 2), VE), '1M+1A')])

# SQ12 中：粒子的路程與波傳播的距離
sq(2, r'下圖為一列橫波上某粒子的%s。該波的波速為 1.2 %s。' % (DTZ, VE),
   r'The figure shows the %s of a particle on a transverse wave. The wave speed is 1.2 %s.' % (DTE, VE),
   [P(2, 1, r'寫出該波的振幅和周期。', r'Write down the amplitude and the period of the wave.', r'振幅 3 cm \quad 1A\\周期 0.5 s \quad 1A', r'Amplitude 3 cm \quad 1A\\Period 0.5 s \quad 1A', '1A+1A'),
    P(2, 2, r'求粒子在 2.25 s 內走過的路程。', r'Find the distance travelled by the particle in 2.25 s.',
      r'$\dfrac{2.25}{0.5}=4.5$ 個周期，每周期 $4A=12$ cm \quad 1M\\路程 $=4.5\times12=54$ cm \quad 1A', r'$\dfrac{2.25}{0.5}=4.5$ periods, $4A=12$ cm per period \quad 1M\\Distance $=4.5\times12=54$ cm \quad 1A', '1M+1A'),
    P(2, 2, r'求波在同一段時間內傳播的距離，並解釋為何這距離與 (b) 的答案不同。', r'Find the distance travelled by the wave in the same time, and explain why it is different from the answer to (b).',
      r'$1.2\times2.25=2.7$ m \quad 1A\\粒子只在平衡位置附近來回振動，不會隨波前進；傳播的是波（能量／波形） \quad 1',
      r'$1.2\times2.25=2.7$ m \quad 1A\\The particle only vibrates about its equilibrium position and does not travel with the wave; it is the wave (energy/waveform) that travels \quad 1', '1A+1')],
   **G('t', 's', 'cm', 1.5, 4, 0.0625, 1, [(sinf(3, 0.5), TH, None)], [0.25, 0.5, 0.75, 1.0, 1.25, 1.5], [-3, 3]))

# SQ13 中：t = 0 的波形，求 P 稍後的位移
sq(2, r'一列周期為 0.4 s 的橫波沿繩向右傳播。下圖為該波在 $t=0$ 的%s，取向上的位移為正。P 和 Q 是繩上的粒子。' % DXZ,
   r'A transverse wave of period 0.4 s travels to the right along a rope. The figure shows the %s of the wave at $t=0$, with upward displacement positive. P and Q are particles on the rope.' % DXE,
   [P(2, 2, r'寫出波長，並求波速。', r'Write down the wavelength and find the wave speed.',
      r'$\lambda=0.6$ m \quad 1A\\$v=\dfrac{0.6}{0.4}=1.5$ %s \quad 1A' % VE, r'$\lambda=0.6$ m \quad 1A\\$v=\dfrac{0.6}{0.4}=1.5$ %s \quad 1A' % VE, '1A+1A'),
    P(1, 1, r'Q 在 $t=0$ 正向上還是向下運動？', r'Is Q moving upwards or downwards at $t=0$?', r'向上（Q 後面即左邊的粒子在上方）', r'Upwards (the particle behind Q, on its left, is above it)', '1A'),
    P(2, 2, r'寫出 P 在 $t=0.1$ s 和 $t=0.2$ s 的位移。', r'Write down the displacement of P at $t=0.1$ s and at $t=0.2$ s.',
      r'$t=0.1$ s $=\frac{T}{4}$：0 \quad 1A\\$t=0.2$ s $=\frac{T}{2}$：$-4$ cm \quad 1A', r'$t=0.1$ s $=\frac{T}{4}$: 0 \quad 1A\\$t=0.2$ s $=\frac{T}{2}$: $-4$ cm \quad 1A', '1A+1A')],
   **G('x', 'm', 'cm', 1.2, 5, 0.05, 1, [(sinf(4, 0.6), TH, None)], [0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05, 1.2], [-4, 4],
       pts=[('P', 0.15, 4, 'above'), ('Q', 0.3, 0, 'above right')], arr='right'))

# SQ14 中：波由一條繩傳到另一條繩
sq(2, r'一個 10 Hz 的振動器在繩 X 的左端產生一列橫波。繩 X 在 $x=0.6$ m 處接上繩 Y。下圖為某一時刻兩條繩的%s。' % DXZ,
   r'A 10 Hz vibrator at the left end of string X produces a transverse wave. String X is joined to string Y at $x=0.6$ m. The figure shows the %s of the two strings at a certain instant.' % DXE,
   [P(2, 1, r'寫出波在繩 X 和繩 Y 上的波長。', r'Write down the wavelengths of the wave on X and on Y.', r'X：0.2 m \quad 1A\\Y：0.3 m \quad 1A', r'X: 0.2 m \quad 1A\\Y: 0.3 m \quad 1A', '1A+1A'),
    P(2, 2, r'求波在兩條繩上的波速。', r'Find the wave speeds on the two strings.', r'$v=f\lambda$ \quad 1M\\X：$10\times0.2=2.0$ %s；Y：$10\times0.3=3.0$ %s \quad 1A' % (VE, VE),
      r'$v=f\lambda$ \quad 1M\\X: $10\times0.2=2.0$ %s; Y: $10\times0.3=3.0$ %s \quad 1A' % (VE, VE), '1M+1A'),
    P(2, 2, r'繩 X 上一粒子的位移–時間關係線圖與繩 Y 上一粒子的位移–時間關係線圖的周期是否相同？解釋你的答案。', r'Do the displacement–time graphs of a particle on X and a particle on Y have the same period? Explain your answer.',
      r'相同（都是 0.1 s） \quad 1A\\頻率由波源（振動器）決定，波進入另一條繩時頻率不變，周期亦不變 \quad 1',
      r'Yes (both 0.1 s) \quad 1A\\The frequency is set by the source (vibrator) and does not change when the wave enters another string, so the period is unchanged \quad 1', '1A+1')],
   **G('x', 'm', 'cm', 1.2, 3, 0.05, 1, [(sinf(2, 0.2), TH, (0, 0.6)), (sinf(2, 0.3, 0, 0.6), TH, (0.6, 1.2))], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], [-2, 2],
       extra=r'\draw[dashed] (6,-1.6) -- (6,1.75); \node[above left,font=\footnotesize] at (6,1.5) {X}; \node[above right,font=\footnotesize] at (6,1.5) {Y};'))

# SQ15 中：相片量波長，位移–時間圖求頻率
sq(2, r'一名學生在相片中量得水面上第 1 個波峰與第 5 個波峰相距 1.2 m。下圖為水面上一片樹葉的%s。' % DTZ,
   r'On a photograph, a student finds that the 1st and the 5th crests on a water surface are 1.2 m apart. The figure shows the %s of a leaf on the water surface.' % DTE,
   [P(1, 1, r'求水波的波長。', r'Find the wavelength of the water waves.', r'$\lambda=\dfrac{1.2}{4}=0.30$ m（第 1 至第 5 個波峰有 4 個波長）', r'$\lambda=\dfrac{1.2}{4}=0.30$ m (4 wavelengths between the 1st and 5th crests)', '1A'),
    P(2, 2, r'求水波的頻率。', r'Find the frequency of the water waves.', r'$T=0.75$ s \quad 1A\\$f=\dfrac{1}{0.75}=%s$ Hz \quad 1A' % sf(1 / 0.75, 2),
      r'$T=0.75$ s \quad 1A\\$f=\dfrac{1}{0.75}=%s$ Hz \quad 1A' % sf(1 / 0.75, 2), '1A+1A'),
    P(1, 1, r'求水波的速率。', r'Find the speed of the water waves.', r'$v=\dfrac{0.30}{0.75}=0.40$ %s' % VE, r'$v=\dfrac{0.30}{0.75}=0.40$ %s' % VE, '1A')],
   **G('t', 's', 'cm', 3.0, 3, 0.125, 1, [(sinf(2, 0.75, math.pi / 2), TH, None)], [0.75, 1.5, 2.25, 3.0], [-2, 2]))

# SQ16 中：揚聲器紙盆
lam16 = 340 * 2.5e-3
sq(2, r'揚聲器發聲時，紙盆上一點前後振動。下圖為該點的%s。' % DTZ,
   r'When a loudspeaker produces sound, a point on its cone vibrates back and forth. The figure shows the %s of the point.' % DTE,
   [P(2, 2, r'求聲波的頻率。', r'Find the frequency of the sound wave.', r'$T=2.5$ ms $=2.5\times10^{-3}$ s \quad 1A\\$f=\dfrac{1}{2.5\times10^{-3}}=400$ Hz \quad 1A',
      r'$T=2.5$ ms $=2.5\times10^{-3}$ s \quad 1A\\$f=\dfrac{1}{2.5\times10^{-3}}=400$ Hz \quad 1A', '1A+1A'),
    P(2, 2, r'聲波在空氣中的速率是 340 %s。求聲波在空氣中的波長。' % VE, r'The speed of sound in air is 340 %s. Find the wavelength of the sound in air.' % VE,
      r'$\lambda=\dfrac{v}{f}=\dfrac{340}{400}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam16, 2), r'$\lambda=\dfrac{v}{f}=\dfrac{340}{400}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam16, 2), '1M+1A'),
    P(1, 1, r'寫出該點振動的振幅。', r'Write down the amplitude of vibration of the point.', r'0.3 mm', r'0.3 mm', '1A'),
    P(1, 1, r'聲波是縱波。空氣粒子的振動方向與聲波的傳播方向有甚麼關係？', r'Sound is a longitudinal wave. How is the direction of vibration of the air particles related to the direction of travel of the sound?',
      r'互相平行（沿同一直線）', r'Parallel (along the same line)', '1')],
   **G('t', 'ms', 'mm', 7.5, 0.4, 0.3125, 0.1, [(sinf(0.3, 2.5), TH, None)], [1.25, 2.5, 3.75, 5, 6.25, 7.5], [-0.3, 0.3]))

# SQ17 難：兩個時刻的波形（向右傳播）
v17 = 0.05 / 0.02
f17 = v17 / 0.2
sq(3, r'一列橫波沿繩向右傳播，其周期大於 0.02 s。下圖實線為 $t=0$ 時的%s，虛線為 $t=0.02$ s 時的波形。' % DXZ,
   r'A transverse wave travels to the right along a rope, and its period is greater than 0.02 s. In the figure, the solid line is the %s at $t=0$ and the dashed line is the waveform at $t=0.02$ s.' % DXE,
   [P(1, 1, r'寫出該波的波長。', r'Write down the wavelength of the wave.', r'0.20 m', r'0.20 m', '1A'),
    P(1, 2, r'在這 0.02 s 內，波形移動了多少？說明為何不會是 0.25 m。', r'How far does the waveform move in these 0.02 s? Explain why it cannot be 0.25 m.',
      r'0.05 m（$\frac{\lambda}{4}$）；周期大於 0.02 s，所以波形移動少於一個波長，不會是 $0.05+0.20=0.25$ m。', r'0.05 m ($\frac{\lambda}{4}$); the period exceeds 0.02 s, so the waveform moves less than one wavelength, not $0.05+0.20=0.25$ m.', '1A'),
    P(1, 1, r'求波速。', r'Find the wave speed.', r'$v=\dfrac{0.05}{0.02}=%s$ %s' % (sf(v17, 2), VE), r'$v=\dfrac{0.05}{0.02}=%s$ %s' % (sf(v17, 2), VE), '1A'),
    P(2, 2, r'求該波的頻率。', r'Find the frequency of the wave.', r'$f=\dfrac{v}{\lambda}=\dfrac{%s}{0.20}$ \quad 1M\\$=%s$ Hz \quad 1A' % (sf(v17, 2), sf(f17, 3)),
      r'$f=\dfrac{v}{\lambda}=\dfrac{%s}{0.20}$ \quad 1M\\$=%s$ Hz \quad 1A' % (sf(v17, 2), sf(f17, 3)), '1M+1A')],
   **G('x', 'm', 'cm', 0.6, 3, 0.025, 1, [(sinf(2, 0.2), TH, None), (sinf(2, 0.2, 0, 0.05), 'very thick,dashed', None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [-2, 2], arr='right'))

# SQ18 中：橫軸名稱不見了
sq(2, r'一名學生在筆記中找到下圖，但圖的橫軸名稱不見了，只知道橫軸的單位是 m 或 s。',
   r'A student finds the graph below in her notes, but the label of the horizontal axis is missing. She only knows that the unit of the horizontal axis is either m or s.',
   [P(2, 2, r'若這是一幅位移–距離關係線圖（橫軸單位為 m），而波的頻率是 5.0 Hz，求波速。', r'If it is a displacement–distance graph (horizontal axis in m) and the frequency of the wave is 5.0 Hz, find the wave speed.',
      r'$\lambda=0.4$ m \quad 1A\\$v=5.0\times0.4=2.0$ %s \quad 1A' % VE, r'$\lambda=0.4$ m \quad 1A\\$v=5.0\times0.4=2.0$ %s \quad 1A' % VE, '1A+1A'),
    P(2, 2, r'若這是一幅位移–時間關係線圖（橫軸單位為 s），而波速是 2.0 %s，求波長。' % VE, r'If it is a displacement–time graph (horizontal axis in s) and the wave speed is 2.0 %s, find the wavelength.' % VE,
      r'$T=0.4$ s \quad 1A\\$\lambda=vT=2.0\times0.4=0.8$ m \quad 1A', r'$T=0.4$ s \quad 1A\\$\lambda=vT=2.0\times0.4=0.8$ m \quad 1A', '1A+1A'),
    P(1, 1, r'寫出一個無論是哪一種線圖都可從圖中讀出的量，並寫出它的值。', r'Name one quantity that can be read from the graph whichever kind of graph it is, and give its value.',
      r'振幅，3 cm', r'Amplitude, 3 cm', '1A')],
   **G('x', 'm', 'cm', 1.2, 4, 0.05, 1, [(sinf(3, 0.4), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], [-3, 3], xlab='?'))

# SQ19 中：向左傳播，判斷各點
sq(2, r'一列橫波沿繩向左傳播。下圖為該波在某一時刻的%s，取向上的位移為正。P、Q、R、S 是繩上的粒子。' % DXZ,
   r'A transverse wave travels to the left along a string. The figure shows the %s of the wave at a certain instant, with upward displacement positive. P, Q, R and S are particles on the string.' % DXE,
   [P(1, 1, r'以 m 為單位，寫出該波的振幅。', r'Write down the amplitude of the wave in m.', r'$5\times10^{-3}$ m', r'$5\times10^{-3}$ m', '1A'),
    P(1, 1, r'此刻哪些粒子瞬時靜止？', r'Which particles are momentarily at rest at this instant?', r'P 和 R', r'P and R', '1A'),
    P(2, 2, r'此刻哪一個粒子正向上運動？解釋你的答案。', r'Which particle is moving upwards at this instant? Explain your answer.',
      r'S \quad 1A\\波向左傳，S 後面（右邊）的粒子在上方，S 下一刻會上升（Q 後面的粒子在下方，Q 向下） \quad 1',
      r'S \quad 1A\\The wave travels left, so the particle behind S (on its right) is above it and S will rise next (the one behind Q is below, so Q moves down) \quad 1', '1A+1')],
   **G('x', 'cm', 'mm', 120, 6, 5, 1, [(sinf(5, 60), TH, None)], [20, 40, 60, 80, 100, 120], [-5, 5],
       pts=[('P', 15, 5, 'above'), ('Q', 30, 0, 'above right'), ('R', 45, -5, 'below'), ('S', 60, 0, 'below right')], arr='left'))

# SQ20 中：讀出某時刻的位置及方向
sq(2, r'下圖為一列橫波上粒子 P 的%s，取向上的位移為正。該波的波速為 0.25 %s。' % (DTZ, VE),
   r'The figure shows the %s of particle P on a transverse wave, with upward displacement positive. The wave speed is 0.25 %s.' % (DTE, VE),
   [P(1, 1, r'寫出該波的周期。', r'Write down the period of the wave.', r'0.8 s', r'0.8 s', '1A'),
    P(2, 2, r'P 在 $t=0.5$ s 時在平衡位置的上方還是下方？它正向上還是向下運動？', r'At $t=0.5$ s, is P above or below its equilibrium position? Is it moving upwards or downwards?',
      r'下方 \quad 1A\\向上（0.4 s 在波谷後，位移正在回升） \quad 1A', r'Below \quad 1A\\Upwards (after the trough at 0.4 s the displacement is rising) \quad 1A', '1A+1A'),
    P(2, 2, r'求該波的波長。', r'Find the wavelength of the wave.', r'$\lambda=vT=0.25\times0.8$ \quad 1M\\$=0.2$ m \quad 1A', r'$\lambda=vT=0.25\times0.8$ \quad 1M\\$=0.2$ m \quad 1A', '1M+1A')],
   **G('t', 's', 'cm', 1.6, 5, 0.1, 1, [(sinf(4, 0.8, math.pi / 2), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6], [-4, 4]))
assert 4 * math.cos(PI2 * 0.5 / 0.8) < 0 and -math.sin(PI2 * 0.5 / 0.8) > 0

# SQ21 中：數據表（不同位置的位移）
xs21 = [0.1 * i for i in range(8)]
ys21 = [2.0 * math.sin(PI2 * x_ / 0.4) for x_ in xs21]
yv21 = ['0' if abs(y_) < 1e-9 else '$%s$' % sf(y_, 2) for y_ in ys21]
assert yv21[:4] == ['0', '$2.0$', '0', '$-2.0$']
sq(2, r'一列橫波沿繩傳播。一名學生用相片量度某一時刻繩上不同位置的粒子的位移 $y$（向上為正），結果如下表，$x$ 是粒子的平衡位置與繩端的距離。',
   r'A transverse wave travels along a rope. Using a photograph, a student measures the displacement $y$ (upward positive) of particles at different positions on the rope at one instant. The results are shown in the table, where $x$ is the distance of the equilibrium position of a particle from the end of the rope.',
   [P(1, 1, r'表中的數據可畫成位移–距離關係線圖還是位移–時間關係線圖？', r'Can the data be plotted as a displacement–distance graph or a displacement–time graph?',
      r'位移–距離關係線圖（同一時刻、不同粒子）', r'A displacement–distance graph (one instant, different particles)', '1A'),
    P(2, 2, r'寫出該波的振幅和波長。', r'Write down the amplitude and the wavelength of the wave.', r'振幅 2.0 cm \quad 1A\\波長 0.4 m（$x=0.1$ m 與 0.5 m 都在波峰） \quad 1A',
      r'Amplitude 2.0 cm \quad 1A\\Wavelength 0.4 m (crests at $x=0.1$ m and 0.5 m) \quad 1A', '1A+1A'),
    P(2, 2, r'該波的頻率是 2.5 Hz。求波速。', r'The frequency of the wave is 2.5 Hz. Find the wave speed.', r'$v=f\lambda=2.5\times0.4$ \quad 1M\\$=1.0$ %s \quad 1A' % VE,
      r'$v=f\lambda=2.5\times0.4$ \quad 1M\\$=1.0$ %s \quad 1A' % VE, '1M+1A')],
   **figs(table, [(('$x$ / m', '$x$ / m'), [nf(x_) for x_ in xs21]), (('$y$ / cm', '$y$ / cm'), yv21)], hw=1.6, cw=1.15))

# SQ22 中：兩列波的位移–時間圖比較
sq(2, r'兩條相同的長繩上各有一列橫波。下圖為繩 1 上粒子 X（實線）和繩 2 上粒子 Y（虛線）的%s。' % DTZ,
   r'Two identical long ropes each carry a transverse wave. The figure shows the %ss of particle X on rope 1 (solid line) and particle Y on rope 2 (dashed line).' % DTE,
   [P(2, 2, r'求兩列波的頻率之比 $f_\mathrm{X}:f_\mathrm{Y}$。', r'Find the ratio of the frequencies $f_\mathrm{X}:f_\mathrm{Y}$ of the two waves.',
      r'$T_\mathrm{X}=0.2$ s，$T_\mathrm{Y}=0.3$ s \quad 1A\\$f_\mathrm{X}:f_\mathrm{Y}=\dfrac{1}{0.2}:\dfrac{1}{0.3}=3:2$ \quad 1A',
      r'$T_\mathrm{X}=0.2$ s, $T_\mathrm{Y}=0.3$ s \quad 1A\\$f_\mathrm{X}:f_\mathrm{Y}=\dfrac{1}{0.2}:\dfrac{1}{0.3}=3:2$ \quad 1A', '1A+1A'),
    P(2, 2, r'兩條繩相同，張力亦相同。求兩列波的波長之比 $\lambda_\mathrm{X}:\lambda_\mathrm{Y}$。', r'The ropes are identical and under the same tension. Find the ratio of the wavelengths $\lambda_\mathrm{X}:\lambda_\mathrm{Y}$.',
      r'波速相同 \quad 1\\$\lambda=\dfrac{v}{f}$，$\lambda_\mathrm{X}:\lambda_\mathrm{Y}=2:3$ \quad 1A', r'Same wave speed \quad 1\\$\lambda=\dfrac{v}{f}$, so $\lambda_\mathrm{X}:\lambda_\mathrm{Y}=2:3$ \quad 1A', '1+1A'),
    P(1, 1, r'哪一列波的振幅較大？', r'Which wave has the larger amplitude?', r'X 所在的波（3 cm，Y 為 2 cm）', r'The wave of X (3 cm; that of Y is 2 cm)', '1A')],
   **G('t', 's', 'cm', 1.2, 4, 0.05, 1, [(sinf(3, 0.2), TH, None), (sinf(2, 0.3), 'very thick,dashed', None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2], [-3, -2, 2, 3]))

# SQ23 中：預測振幅減半後兩幅圖的改變
sq(2, r'一個振動器在長繩上產生一列橫波。下圖為繩上某粒子的%s。' % DTZ,
   r'A vibrator produces a transverse wave on a long rope. The figure shows the %s of a particle on the rope.' % DTE,
   [P(1, 1, r'寫出該波的周期。', r'Write down the period of the wave.', r'0.6 s', r'0.6 s', '1A'),
    P(2, 2, r'把振動器的振幅減半，頻率不變。描述該粒子的位移–時間關係線圖有甚麼改變。', r'The amplitude of the vibrator is halved with the frequency unchanged. Describe how the displacement–time graph of the particle changes.',
      r'最大位移減半至 2 cm \quad 1\\周期不變（仍是 0.6 s） \quad 1', r'The maximum displacement is halved to 2 cm \quad 1\\The period is unchanged (still 0.6 s) \quad 1', '1+1'),
    P(2, 2, r'該波的位移–距離關係線圖又有甚麼改變？解釋你的答案。', r'How does the displacement–distance graph of the wave change? Explain your answer.',
      r'振幅減半，波長不變 \quad 1\\波速由繩決定，頻率不變，所以 $\lambda=\frac{v}{f}$ 不變 \quad 1', r'The amplitude is halved and the wavelength is unchanged \quad 1\\The wave speed depends on the rope and the frequency is unchanged, so $\lambda=\frac{v}{f}$ is unchanged \quad 1', '1+1')],
   **G('t', 's', 'cm', 1.8, 5, 0.075, 1, [(sinf(-4, 0.6), TH, None)], [0.3, 0.6, 0.9, 1.2, 1.5, 1.8], [-4, 4]))

# SQ24 中：海浪與小艇
v24 = 0.2 * 2.4
sq(2, r'下圖為海面上一列海浪在某一時刻的%s。一隻停泊的小艇隨海浪上下浮動，每分鐘完成 12 次完整的振動。' % DXZ,
   r'The figure shows the %s of sea waves at a certain instant. An anchored boat moves up and down with the waves, making 12 complete oscillations per minute.' % DXE,
   [P(1, 1, r'寫出海浪的波長。', r'Write down the wavelength of the sea waves.', r'2.4 m', r'2.4 m', '1A'),
    P(1, 1, r'求海浪的頻率。', r'Find the frequency of the sea waves.', r'$f=\dfrac{12}{60}=0.2$ Hz', r'$f=\dfrac{12}{60}=0.2$ Hz', '1A'),
    P(2, 2, r'求海浪的速率。', r'Find the speed of the sea waves.', r'$v=f\lambda=0.2\times2.4$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v24, 2), VE),
      r'$v=f\lambda=0.2\times2.4$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v24, 2), VE), '1M+1A'),
    P(1, 1, r'一個波峰要多少時間才傳播 20 m？', r'How long does a crest take to travel 20 m?', r'$t=\dfrac{20}{%s}=%s$ s' % (sf(v24, 2), sf(20 / v24, 2)),
      r'$t=\dfrac{20}{%s}=%s$ s' % (sf(v24, 2), sf(20 / v24, 2)), '1A')],
   **G('x', 'm', 'cm', 7.2, 40, 0.3, 10, [(sinf(30, 2.4, math.pi / 2, 0.6), TH, None)], [1.2, 2.4, 3.6, 4.8, 6.0, 7.2], [-30, 30]))

# SQ25 難：兩幅圖合判斷方向及其後的情況
sq(3, r'圖 1 為一列沿繩傳播的橫波在 $t=0$ 的%s，K 和 L 是繩上的粒子。圖 2 為 K 由 $t=0$ 起的%s。取向上的位移為正。' % (DXZ, DTZ),
   r'Graph 1 is the %s of a transverse wave on a string at $t=0$; K and L are particles on the string. Graph 2 is the %s of K from $t=0$. Upward displacement is taken as positive.' % (DXE, DTE),
   [P(2, 2, r'波向左還是向右傳播？解釋你的答案。', r'Does the wave travel to the left or to the right? Explain your answer.',
      r'由圖 2，K 在 $t=0$ 由平衡位置向上運動 \quad 1\\在圖 1，K 左邊的粒子在上方；K 跟隨它後面的粒子，所以波由左傳來，向右傳播 \quad 1A',
      r'From Graph 2, K moves upwards from the equilibrium position at $t=0$ \quad 1\\In Graph 1 the particle to the left of K is above it; K follows the particle behind it, so the wave comes from the left and travels to the right \quad 1A', '1+1A'),
    P(2, 2, r'求波速。', r'Find the wave speed.', r'$\lambda=0.8$ m，$T=0.4$ s \quad 1A\\$v=\dfrac{0.8}{0.4}=2.0$ %s \quad 1A' % VE,
      r'$\lambda=0.8$ m, $T=0.4$ s \quad 1A\\$v=\dfrac{0.8}{0.4}=2.0$ %s \quad 1A' % VE, '1A+1A'),
    P(2, 2, r'L 在 $t=0.1$ s 的位移是多少？此刻 L 正向哪一方向運動？', r'What is the displacement of L at $t=0.1$ s? In which direction is L moving at that instant?',
      r'$t=0.1$ s $=\frac{T}{4}$，L 由波峰回到平衡位置，位移為 0 \quad 1A\\正向下運動 \quad 1A', r'$t=0.1$ s $=\frac{T}{4}$: L moves from the crest back to equilibrium, displacement 0 \quad 1A\\Moving downwards \quad 1A', '1A+1A')],
   **figs(wg2, (('x', 'm', 'cm', 1.6, 3, 0.1, 1, [(sinf(2, 0.8), TH, None)], [0.4, 0.8, 1.2, 1.6], [-2, 2]),
                {'pts': [('L', 0.2, 2, 'above'), ('K', 0.4, 0, 'above right')]}),
          (('t', 's', 'cm', 0.8, 3, 0.05, 1, [(sinf(2, 0.4), TH, None)], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8], [-2, 2]), {}),
          caps=(('圖 1（$t=0$）', 'Graph 1 ($t=0$)'), ('圖 2（粒子 K）', 'Graph 2 (particle K)'))))

# SQ26 難：傳播方向未知的兩個波形
sq(3, r'下圖實線為一列橫波在 $t=0$ 的%s，虛線為 $t=0.1$ s 時的波形。已知該波的周期大於 0.1 s，但不知道波的傳播方向。' % DXZ,
   r'In the figure, the solid line is the %s of a transverse wave at $t=0$ and the dashed line is the waveform at $t=0.1$ s. The period of the wave is known to be greater than 0.1 s, but the direction of travel is unknown.' % DXE,
   [P(1, 1, r'寫出該波的波長。', r'Write down the wavelength of the wave.', r'0.6 m', r'0.6 m', '1A'),
    P(2, 2, r'若波向右傳播，求波速和頻率。', r'If the wave travels to the right, find the wave speed and the frequency.',
      r'向右移 0.15 m：$v=\dfrac{0.15}{0.1}=1.5$ %s \quad 1A\\$f=\dfrac{1.5}{0.6}=2.5$ Hz \quad 1A' % VE,
      r'Shift 0.15 m to the right: $v=\dfrac{0.15}{0.1}=1.5$ %s \quad 1A\\$f=\dfrac{1.5}{0.6}=2.5$ Hz \quad 1A' % VE, '1A+1A'),
    P(2, 2, r'若波向左傳播，求波速和頻率。', r'If the wave travels to the left, find the wave speed and the frequency.',
      r'向左移 $0.6-0.15=0.45$ m：$v=\dfrac{0.45}{0.1}=4.5$ %s \quad 1A\\$f=\dfrac{4.5}{0.6}=7.5$ Hz \quad 1A' % VE,
      r'Shift $0.6-0.15=0.45$ m to the left: $v=\dfrac{0.45}{0.1}=4.5$ %s \quad 1A\\$f=\dfrac{4.5}{0.6}=7.5$ Hz \quad 1A' % VE, '1A+1A'),
    P(1, 2, r'繩上某粒子的位移–時間關係線圖顯示它的周期是 0.4 s。波向哪一方向傳播？', r'The displacement–time graph of a particle on the rope shows that its period is 0.4 s. In which direction does the wave travel?',
      r'$f=\frac{1}{0.4}=2.5$ Hz，與 (b) 相符，所以向右', r'$f=\frac{1}{0.4}=2.5$ Hz, which agrees with (b), so to the right', '1A')],
   **G('x', 'm', 'cm', 1.2, 3, 0.05, 1, [(sinf(2, 0.6), TH, None), (sinf(2, 0.6, 0, 0.15), 'very thick,dashed', None)], [0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05, 1.2], [-2, 2]))

# SQ27 難：反相兩粒子求波長
sq(3, r'一列橫波沿繩由 P 傳向 Q，P 和 Q 相距 0.75 m。已知波長介乎 0.4 m 與 1.0 m 之間。下圖為 P（實線）和 Q（虛線）的%s。' % DTZ,
   r'A transverse wave travels along a string from P to Q, which are 0.75 m apart. The wavelength is known to be between 0.4 m and 1.0 m. The figure shows the %ss of P (solid line) and Q (dashed line).' % DTE,
   [P(1, 1, r'由圖寫出 P 和 Q 振動的相位關係。', r'From the graph, state the phase relationship between the vibrations of P and Q.', r'反相（P 在波峰時 Q 在波谷）', r'Antiphase (Q is at a trough when P is at a crest)', '1A'),
    P(2, 3, r'求該波的波長。', r'Find the wavelength of the wave.',
      r'$0.75=(n+\frac{1}{2})\lambda$ \quad 1M\\$n=0$：1.5 m；$n=1$：0.5 m；$n=2$：0.3 m；只有 $\lambda=0.5$ m 在範圍內 \quad 1A',
      r'$0.75=(n+\frac{1}{2})\lambda$ \quad 1M\\$n=0$: 1.5 m; $n=1$: 0.5 m; $n=2$: 0.3 m; only $\lambda=0.5$ m is in the range \quad 1A', '1M+1A'),
    P(2, 2, r'求波速。', r'Find the wave speed.', r'$T=0.25$ s \quad 1A\\$v=\dfrac{0.5}{0.25}=2.0$ %s \quad 1A' % VE, r'$T=0.25$ s \quad 1A\\$v=\dfrac{0.5}{0.25}=2.0$ %s \quad 1A' % VE, '1A+1A')],
   **G('t', 's', 'cm', 0.75, 4, 0.03125, 1, [(sinf(3, 0.25, math.pi / 2), TH, None), (sinf(-3, 0.25, math.pi / 2), 'very thick,dashed', None)], [0.125, 0.25, 0.375, 0.5, 0.625, 0.75], [-3, 3]))

# SQ28 難：粒子振動與波的傳播
sq(3, r'一列橫波以 1.6 %s 沿繩傳播。下圖為繩上某粒子的%s。' % (VE, DTZ),
   r'A transverse wave travels along a rope at 1.6 %s. The figure shows the %s of a particle on the rope.' % (VE, DTE),
   [P(2, 2, r'求該波的頻率和波長。', r'Find the frequency and the wavelength of the wave.', r'$f=\dfrac{1}{0.5}=2.0$ Hz \quad 1A\\$\lambda=\dfrac{1.6}{2.0}=0.8$ m \quad 1A',
      r'$f=\dfrac{1}{0.5}=2.0$ Hz \quad 1A\\$\lambda=\dfrac{1.6}{2.0}=0.8$ m \quad 1A', '1A+1A'),
    P(2, 2, r'在波傳播 2.0 m 的時間內，該粒子完成多少次振動？', r'While the wave travels 2.0 m, how many oscillations does the particle make?',
      r'$t=\dfrac{2.0}{1.6}=1.25$ s \quad 1M\\$\dfrac{1.25}{0.5}=2.5$ 次 \quad 1A', r'$t=\dfrac{2.0}{1.6}=1.25$ s \quad 1M\\$\dfrac{1.25}{0.5}=2.5$ oscillations \quad 1A', '1M+1A'),
    P(1, 1, r'求該粒子在這段時間內走過的路程。', r'Find the distance travelled by the particle in this time.', r'$2.5\times4\times4=40$ cm', r'$2.5\times4\times4=40$ cm', '1A'),
    P(1, 2, r'解釋為何 (c) 的答案與 2.0 m 不同。', r'Explain why the answer to (c) is different from 2.0 m.',
      r'粒子只在平衡位置上下振動，沒有隨波沿繩移動；2.0 m 是波（能量）傳播的距離。', r'The particle only vibrates up and down about its equilibrium position and does not move along the rope; 2.0 m is the distance travelled by the wave (energy).', '1')],
   **G('t', 's', 'cm', 1.5, 5, 0.0625, 1, [(sinf(-4, 0.5), TH, None)], [0.25, 0.5, 0.75, 1.0, 1.25, 1.5], [-4, 4]))

# SQ29 難：波源剛開始振動
sq(3, r'一條很長的繩原本靜止。在 $t=0$，繩的一端 R 開始上下振動，產生一列以 1.5 %s 向右傳播的橫波。下圖為 R 由 $t=0$ 起的%s，取向上的位移為正。' % (VE, DTZ),
   r'A very long rope is initially at rest. At $t=0$, end R of the rope starts to move up and down, producing a transverse wave travelling to the right at 1.5 %s. The figure shows the %s of R from $t=0$, with upward displacement positive.' % (VE, DTE),
   [P(1, 1, r'求該波的波長。', r'Find the wavelength of the wave.', r'$\lambda=vT=1.5\times0.4=0.6$ m', r'$\lambda=vT=1.5\times0.4=0.6$ m', '1A'),
    P(2, 2, r'在 $t=1.0$ s，波的前端離 R 多遠？此時繩上共有多少個完整的波？', r'At $t=1.0$ s, how far is the front of the wave from R? How many complete waves are on the rope at that instant?',
      r'$1.5\times1.0=1.5$ m \quad 1A\\$\dfrac{1.5}{0.6}=2.5$ 個 \quad 1A', r'$1.5\times1.0=1.5$ m \quad 1A\\$\dfrac{1.5}{0.6}=2.5$ waves \quad 1A', '1A+1A'),
    P(3, 3, r'在 $t=1.0$ s，(i) R 和 (ii) 剛被波到達的粒子（波的前端）各自的位移是多少？各正向哪一方向運動？', r'At $t=1.0$ s, what are the displacements of (i) R and (ii) the particle just reached by the wave (at the front), and in which direction is each moving?',
      r'(i) $1.0$ s $=2.5T$，R 在平衡位置（位移 0） \quad 1A\\R 正向下運動 \quad 1A\\(ii) 位移 0，正向上運動（每個粒子都重複 R 在 $t=0$ 時的運動） \quad 1A',
      r'(i) $1.0$ s $=2.5T$: R is at equilibrium (displacement 0) \quad 1A\\R is moving downwards \quad 1A\\(ii) Displacement 0, moving upwards (every particle repeats what R did at $t=0$) \quad 1A', '1A+1A+1A')],
   **G('t', 's', 'cm', 1.2, 4, 0.05, 1, [(sinf(3, 0.4), TH, None)], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], [-3, 3]))

# SQ30 中：用運動感應器得出位移–時間圖（實驗）
sq(2, r'一名學生想量度水波的速率。她把一個軟木塞放在水面上，並在相片中量得相鄰兩個波峰相距 0.90 m。',
   r'A student wants to measure the speed of water waves. She places a cork on the water surface, and from a photograph finds that adjacent crests are 0.90 m apart.',
   [P(2, 3, r'描述她怎樣利用一個運動感應器和數據記錄器得出軟木塞的位移–時間關係線圖。', r'Describe how she can use a motion sensor and a data-logger to obtain the displacement–time graph of the cork.',
      r'把運動感應器放在軟木塞正上方（垂直向下對準），連接數據記錄器 \quad 1\\水波經過時記錄軟木塞與感應器的距離隨時間的變化，由此得出軟木塞相對平衡位置的位移，並以位移對時間作圖 \quad 1',
      r'Place the motion sensor directly above the cork (pointing vertically down), connected to the data-logger \quad 1\\As waves pass, record how the distance between the cork and the sensor changes with time; convert to the displacement from the equilibrium position and plot displacement against time \quad 1', '1+1'),
    P(1, 1, r'她得出下圖。寫出水波的周期。', r'She obtains the graph below. Write down the period of the water waves.', r'1.2 s', r'1.2 s', '1A',
      ) | figs(wg, 't', 's', 'cm', 3.6, 3, 0.15, 1, [(sinf(2, 1.2), TH, None)], [0.6, 1.2, 1.8, 2.4, 3.0, 3.6], [-2, 2]),
    P(2, 2, r'求水波的速率。', r'Find the speed of the water waves.', r'$v=\dfrac{\lambda}{T}=\dfrac{0.90}{1.2}$ \quad 1M\\$=0.75$ %s \quad 1A' % VE,
      r'$v=\dfrac{\lambda}{T}=\dfrac{0.90}{1.2}$ \quad 1M\\$=0.75$ %s \quad 1A' % VE, '1M+1A')])


# ======================================================================
# S 短計算（20 題）
# ======================================================================
# S1 易
lam = 0.51 - 0.15
s(1, 2, 3, r'在一列橫波的位移–距離關係線圖上，兩個相鄰的波峰分別位於 $x=0.15$ m 和 $x=0.51$ m。該波的頻率是 12 Hz。求波速。',
  r'On the displacement–distance graph of a transverse wave, two adjacent crests are at $x=0.15$ m and $x=0.51$ m. The frequency of the wave is 12 Hz. Find the wave speed.',
  r'$\lambda=0.51-0.15=%s$ m \quad 1A\\$v=f\lambda=12\times%s=%s$ %s \quad 1A' % (sf(lam, 2), sf(lam, 2), sf(12 * lam, 3), VE),
  r'$\lambda=0.51-0.15=%s$ m \quad 1A\\$v=f\lambda=12\times%s=%s$ %s \quad 1A' % (sf(lam, 2), sf(lam, 2), sf(12 * lam, 3), VE))

# S2 易
T2 = 0.42 - 0.12
s(1, 2, 3, r'在繩上某粒子的位移–時間關係線圖上，粒子在 $t=0.12$ s 到達最高點，下一次在 $t=0.42$ s 再到達最高點。求波的頻率。',
  r'On the displacement–time graph of a particle on a string, the particle reaches its highest point at $t=0.12$ s and next reaches it again at $t=0.42$ s. Find the frequency of the wave.',
  r'$T=0.42-0.12=%s$ s \quad 1A\\$f=\dfrac{1}{%s}=%s$ Hz \quad 1A' % (sf(T2, 2), sf(T2, 2), sf(1 / T2, 2)),
  r'$T=0.42-0.12=%s$ s \quad 1A\\$f=\dfrac{1}{%s}=%s$ Hz \quad 1A' % (sf(T2, 2), sf(T2, 2), sf(1 / T2, 2)))

# S3 易
s(1, 2, 3, r'在一個浮標的位移–時間關係線圖上，由一個波峰到相鄰的波谷相隔 0.25 s。求水波的頻率。',
  r'On the displacement–time graph of a float, a crest and the adjacent trough are 0.25 s apart. Find the frequency of the water waves.',
  r'$T=2\times0.25=0.50$ s \quad 1A\\$f=\dfrac{1}{0.50}=2.0$ Hz \quad 1A', r'$T=2\times0.25=0.50$ s \quad 1A\\$f=\dfrac{1}{0.50}=2.0$ Hz \quad 1A')

# S4 易
s(1, 2, 3, r'在一列繩波的位移–距離關係線圖上，某一個波峰與其後第 3 個波峰相距 1.8 m。波的頻率是 4.0 Hz。求波速。',
  r'On the displacement–distance graph of a wave on a rope, a crest and the 3rd crest after it are 1.8 m apart. The frequency of the wave is 4.0 Hz. Find the wave speed.',
  r'相隔 3 個波長：$\lambda=\dfrac{1.8}{3}=0.60$ m \quad 1A\\$v=4.0\times0.60=2.4$ %s \quad 1A' % VE,
  r'3 wavelengths apart: $\lambda=\dfrac{1.8}{3}=0.60$ m \quad 1A\\$v=4.0\times0.60=2.4$ %s \quad 1A' % VE)

# S5 易
s(1, 2, 3, r'在一列橫波上某粒子的位移–時間關係線圖上，波峰與波谷的縱向距離是 18 mm。求該粒子在一個周期內走過的路程。',
  r'On the displacement–time graph of a particle on a transverse wave, the vertical distance between a crest and a trough is 18 mm. Find the distance travelled by the particle in one period.',
  r'$A=\dfrac{18}{2}=9$ mm \quad 1A\\路程 $=4A=36$ mm \quad 1A', r'$A=\dfrac{18}{2}=9$ mm \quad 1A\\Distance $=4A=36$ mm \quad 1A')

# S6 易
s(1, 2, 3, r'一列水波的位移–距離關係線圖顯示 40 cm 內剛好有 5 個完整的波。水波的頻率是 15 Hz。求水波的速率。',
  r'The displacement–distance graph of a water wave shows exactly 5 complete waves in 40 cm. The frequency of the water wave is 15 Hz. Find the speed of the water wave.',
  r'$\lambda=\dfrac{40}{5}=8$ cm $=0.08$ m \quad 1A\\$v=15\times0.08=1.2$ %s \quad 1A' % VE,
  r'$\lambda=\dfrac{40}{5}=8$ cm $=0.08$ m \quad 1A\\$v=15\times0.08=1.2$ %s \quad 1A' % VE)

# S7 中
T7 = 3.0 / 7.5
s(2, 2, 3, r'繩上某粒子的位移–時間關係線圖顯示，在 3.0 s 內共有 7.5 個完整振動。該波的波長是 0.24 m。求波速。',
  r'The displacement–time graph of a particle on a string shows 7.5 complete oscillations in 3.0 s. The wavelength of the wave is 0.24 m. Find the wave speed.',
  r'$T=\dfrac{3.0}{7.5}=%s$ s（或 $f=2.5$ Hz） \quad 1M\\$v=\dfrac{0.24}{%s}=%s$ %s \quad 1A' % (sf(T7, 2), sf(T7, 2), sf(0.24 / T7, 2), VE),
  r'$T=\dfrac{3.0}{7.5}=%s$ s (or $f=2.5$ Hz) \quad 1M\\$v=\dfrac{0.24}{%s}=%s$ %s \quad 1A' % (sf(T7, 2), sf(T7, 2), sf(0.24 / T7, 2), VE))

# S8 中
lam8 = 2 * (0.48 - 0.30)
s(2, 3, 4, r'在一列橫波的位移–距離關係線圖上，一個波峰位於 $x=0.30$ m，最接近它的波谷位於 $x=0.48$ m。波速是 1.8 %s。求該波的周期。' % VE,
  r'On the displacement–distance graph of a transverse wave, a crest is at $x=0.30$ m and the nearest trough to it is at $x=0.48$ m. The wave speed is 1.8 %s. Find the period of the wave.' % VE,
  r'$\dfrac{\lambda}{2}=0.48-0.30=0.18$ m \quad 1M\\$\lambda=%s$ m \quad 1A\\$T=\dfrac{%s}{1.8}=%s$ s \quad 1A' % (sf(lam8, 2), sf(lam8, 2), sf(lam8 / 1.8, 2)),
  r'$\dfrac{\lambda}{2}=0.48-0.30=0.18$ m \quad 1M\\$\lambda=%s$ m \quad 1A\\$T=\dfrac{%s}{1.8}=%s$ s \quad 1A' % (sf(lam8, 2), sf(lam8, 2), sf(lam8 / 1.8, 2)))

# S9 中
T9 = (14.0 - 2.0) / 3 * 1e-3
s(2, 3, 4, r'在繩上一點的位移–時間關係線圖上，該點在 $t=2.0$ ms 到達一個波峰，其後第 3 個波峰在 $t=14.0$ ms。繩上的波速是 60 %s。求波長。' % VE,
  r'On the displacement–time graph of a point on a string, the point reaches a crest at $t=2.0$ ms, and the 3rd crest after that is at $t=14.0$ ms. The wave speed on the string is 60 %s. Find the wavelength.' % VE,
  r'$3T=14.0-2.0=12.0$ ms \quad 1M\\$T=4.0$ ms $=4.0\times10^{-3}$ s \quad 1A\\$\lambda=vT=60\times4.0\times10^{-3}=%s$ m \quad 1A' % sf(60 * T9, 2),
  r'$3T=14.0-2.0=12.0$ ms \quad 1M\\$T=4.0$ ms $=4.0\times10^{-3}$ s \quad 1A\\$\lambda=vT=60\times4.0\times10^{-3}=%s$ m \quad 1A' % sf(60 * T9, 2))

# S10 中
s(2, 2, 3, r'一列橫波上某粒子的位移–時間關係線圖顯示振幅為 4 cm、周期為 0.5 s。粒子在 1.75 s 內走過的路程是多少？',
  r'The displacement–time graph of a particle on a transverse wave shows an amplitude of 4 cm and a period of 0.5 s. What distance does the particle travel in 1.75 s?',
  r'$\dfrac{1.75}{0.5}=3.5$ 個周期 \quad 1M\\路程 $=3.5\times4\times4=56$ cm \quad 1A', r'$\dfrac{1.75}{0.5}=3.5$ periods \quad 1M\\Distance $=3.5\times4\times4=56$ cm \quad 1A')

# S11 中
s(2, 3, 4, r'一列波長為 0.6 m 的橫波以 3.0 %s 沿繩向右傳播。在某一時刻的位移–距離關係線圖上，P（$x=0.2$ m）在波峰，Q 位於 $x=1.1$ m。(i) 求 P 處的波峰傳到 Q 所需的時間。(ii) 以周期表示這段時間。' % VE,
  r'A transverse wave of wavelength 0.6 m travels to the right along a rope at 3.0 %s. On the displacement–distance graph at a certain instant, P ($x=0.2$ m) is at a crest and Q is at $x=1.1$ m. (i) Find the time for the crest at P to reach Q. (ii) Express this time in terms of the period.' % VE,
  r'(i) $t=\dfrac{1.1-0.2}{3.0}=0.3$ s \quad 1M+1A\\(ii) $T=\dfrac{0.6}{3.0}=0.2$ s，$t=1.5T$ \quad 1A', r'(i) $t=\dfrac{1.1-0.2}{3.0}=0.3$ s \quad 1M+1A\\(ii) $T=\dfrac{0.6}{3.0}=0.2$ s, so $t=1.5T$ \quad 1A')

# S12 中
v12 = (0.72 / 3) / 0.08
s(2, 2, 3, r'繩上某粒子的位移–時間關係線圖顯示周期為 0.08 s；同一列波的位移–距離關係線圖顯示 3 個完整波佔 0.72 m。求波速。',
  r'The displacement–time graph of a particle on a string shows a period of 0.08 s; the displacement–distance graph of the same wave shows 3 complete waves occupying 0.72 m. Find the wave speed.',
  r'$\lambda=\dfrac{0.72}{3}=0.24$ m \quad 1M\\$v=\dfrac{0.24}{0.08}=%s$ %s \quad 1A' % (sf(v12, 2), VE),
  r'$\lambda=\dfrac{0.72}{3}=0.24$ m \quad 1M\\$v=\dfrac{0.24}{0.08}=%s$ %s \quad 1A' % (sf(v12, 2), VE))

# S13 中
s(2, 3, 4, r'一個 6.0 Hz 的振動器在繩上產生一列橫波，位移–距離關係線圖顯示波長為 0.50 m。把振動器的頻率改為 10 Hz（繩不變）。求新的波長。',
  r'A 6.0 Hz vibrator produces a transverse wave on a string; the displacement–distance graph shows a wavelength of 0.50 m. The frequency of the vibrator is changed to 10 Hz (same string). Find the new wavelength.',
  r'$v=6.0\times0.50=3.0$ %s \quad 1A\\波速不變（同一條繩） \quad 1M\\$\lambda=\dfrac{3.0}{10}=0.30$ m \quad 1A' % VE,
  r'$v=6.0\times0.50=3.0$ %s \quad 1A\\The speed is unchanged (same string) \quad 1M\\$\lambda=\dfrac{3.0}{10}=0.30$ m \quad 1A' % VE)

# S14 中
s(2, 2, 3, r'某一時刻，一名學生量度繩上平衡位置在 $x=0$、0.1 m、0.2 m、0.3 m、0.4 m 的粒子的位移，分別為 0、$+2$ cm、0、$-2$ cm、0。波的周期是 0.2 s。求波速。',
  r'At a certain instant, a student measures the displacements of the particles on a rope whose equilibrium positions are $x=0$, 0.1 m, 0.2 m, 0.3 m and 0.4 m. They are 0, $+2$ cm, 0, $-2$ cm and 0 respectively. The period of the wave is 0.2 s. Find the wave speed.',
  r'由數據，$\lambda=0.4$ m \quad 1A\\$v=\dfrac{0.4}{0.2}=2.0$ %s \quad 1A' % VE, r'From the data, $\lambda=0.4$ m \quad 1A\\$v=\dfrac{0.4}{0.2}=2.0$ %s \quad 1A' % VE)

# S15 中
s(2, 2, 3, r'一個軟木塞的位移–時間關係線圖由 $t=0$ 至 $t=1.2$ s，曲線在 $t=0$ 和 $t=1.2$ s 都在平衡位置，其間共有 3 個波峰和 3 個波谷。求水波的頻率。',
  r'The displacement–time graph of a cork runs from $t=0$ to $t=1.2$ s. The curve is at the equilibrium position at both $t=0$ and $t=1.2$ s, and there are 3 crests and 3 troughs in between. Find the frequency of the water waves.',
  r'共 3 個完整振動，$T=\dfrac{1.2}{3}=0.4$ s \quad 1M\\$f=\dfrac{1}{0.4}=2.5$ Hz \quad 1A', r'3 complete oscillations, $T=\dfrac{1.2}{3}=0.4$ s \quad 1M\\$f=\dfrac{1}{0.4}=2.5$ Hz \quad 1A')

# S16 中
s(2, 2, 3, r'兩條相同的繩上分別有橫波 X 和 Y。由位移–距離關係線圖得知 X 的波長為 0.8 m，Y 的波長為 0.5 m。X 的頻率是 5.0 Hz。求 Y 的頻率。',
  r'Two identical strings carry transverse waves X and Y. From their displacement–distance graphs, the wavelength of X is 0.8 m and that of Y is 0.5 m. The frequency of X is 5.0 Hz. Find the frequency of Y.',
  r'$v=5.0\times0.8=4.0$ %s（兩繩波速相同） \quad 1M\\$f_\mathrm{Y}=\dfrac{4.0}{0.5}=8.0$ Hz \quad 1A' % VE,
  r'$v=5.0\times0.8=4.0$ %s (same speed on both strings) \quad 1M\\$f_\mathrm{Y}=\dfrac{4.0}{0.5}=8.0$ Hz \quad 1A' % VE)

# S17 難
s(3, 3, 4, r'一列橫波沿繩向右傳播，波長為 0.60 m，周期大於 0.05 s。比較 $t=0$ 和 $t=0.05$ s 的位移–距離關係線圖，發現波形向右移了 0.15 m。求波的頻率。',
  r'A transverse wave of wavelength 0.60 m travels to the right along a rope, and its period is greater than 0.05 s. Comparing the displacement–distance graphs at $t=0$ and $t=0.05$ s, the waveform is found to have moved 0.15 m to the right. Find the frequency of the wave.',
  r'$v=\dfrac{0.15}{0.05}=3.0$ %s \quad 1M+1A\\$f=\dfrac{3.0}{0.60}=5.0$ Hz \quad 1A' % VE, r'$v=\dfrac{0.15}{0.05}=3.0$ %s \quad 1M+1A\\$f=\dfrac{3.0}{0.60}=5.0$ Hz \quad 1A' % VE)

# S18 難
s(3, 3, 4, r'一列橫波沿繩由 P 傳向 Q，P 和 Q 相距 0.20 m，且相距少於一個波長。在 P 和 Q 的位移–時間關係線圖上，Q 比 P 遲四分之一個周期到達波峰，周期為 0.16 s。求波速。',
  r'A transverse wave travels along a string from P to Q, which are 0.20 m apart (less than one wavelength). On the displacement–time graphs of P and Q, Q reaches its crest a quarter of a period after P, and the period is 0.16 s. Find the wave speed.',
  r'PQ $=\dfrac{\lambda}{4}$ \quad 1M\\$\lambda=0.80$ m \quad 1A\\$v=\dfrac{0.80}{0.16}=5.0$ %s \quad 1A' % VE,
  r'PQ $=\dfrac{\lambda}{4}$ \quad 1M\\$\lambda=0.80$ m \quad 1A\\$v=\dfrac{0.80}{0.16}=5.0$ %s \quad 1A' % VE)

# S19 難
t19 = 5.0 / 2.0
s(3, 3, 4, r'一列橫波的振幅為 3 cm、頻率為 4 Hz，以 2.0 %s 沿繩傳播。在波傳播 5.0 m 的時間內，繩上某粒子走過的路程是多少？' % VE,
  r'A transverse wave of amplitude 3 cm and frequency 4 Hz travels along a string at 2.0 %s. While the wave travels 5.0 m, what distance does a particle on the string travel?' % VE,
  r'$t=\dfrac{5.0}{2.0}=2.5$ s \quad 1A\\振動次數 $=4\times2.5=10$ \quad 1M\\路程 $=10\times4\times3=120$ cm $=1.2$ m \quad 1A',
  r'$t=\dfrac{5.0}{2.0}=2.5$ s \quad 1A\\Number of oscillations $=4\times2.5=10$ \quad 1M\\Distance $=10\times4\times3=120$ cm $=1.2$ m \quad 1A')

# S20 難
_c = [1.05 / (n_ + 0.5) for n_ in range(5)]
_ok = [l_ for l_ in _c if 0.5 <= l_ <= 1.0]
assert len(_ok) == 1 and abs(_ok[0] - 0.70) < 1e-9
s(3, 3, 4, r'繩上 P 和 Q 兩粒子相距 1.05 m。它們的位移–時間關係線圖顯示兩者一直反相。已知波長介乎 0.5 m 與 1.0 m 之間，頻率是 5.0 Hz。求波速。',
  r'Particles P and Q on a string are 1.05 m apart. Their displacement–time graphs show that they are always in antiphase. The wavelength is between 0.5 m and 1.0 m and the frequency is 5.0 Hz. Find the wave speed.',
  r'$1.05=(n+\frac{1}{2})\lambda$ \quad 1M\\$n=1$：$\lambda=0.70$ m（$n=0$ 得 2.1 m、$n=2$ 得 0.42 m，都不在範圍內） \quad 1A\\$v=5.0\times0.70=3.5$ %s \quad 1A' % VE,
  r'$1.05=(n+\frac{1}{2})\lambda$ \quad 1M\\$n=1$: $\lambda=0.70$ m ($n=0$ gives 2.1 m and $n=2$ gives 0.42 m, both outside the range) \quad 1A\\$v=5.0\times0.70=3.5$ %s \quad 1A' % VE)


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k_ in ('opts', 'opts_zh', 'opts_en'):
                if k_ in q:
                    assert len(set(q[k_])) == 4, q[k_]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4
            assert 2 <= sum(p_['marks'] for p_ in q['parts']) <= 8
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    diff = Counter(q['diff'] for q in Q)
    assert 25 <= diff[1] <= 35 and 45 <= diff[2] <= 55 and 15 <= diff[3] <= 25, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= ans[x] <= 15 for x in 'ABCD'), ans
    return kinds, diff, ans


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
    print('SQ with fig', sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q or any('fig_zh' in p_ for p_ in q['parts']))),
          'total fig', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))
