# C5 新題（批次 C5-b5）：駐波的形成與計算、駐波的粒子運動
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'standing': {'zh': '駐波的形成與計算', 'en': 'Formation of stationary waves'},
          'sparticle': {'zh': '駐波的粒子運動', 'en': 'Particle motion in stationary waves'}}
T = 'standing'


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


def g(x):
    """整齊數字（最多 4 位有效數字，去掉多餘的 0）。"""
    s = sf(x, 4)
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return s


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>=Stealth]'
END = r'\end{tikzpicture}'
TX = {'zh': {'vib': '振動器', 'wall': '牆', 'w': '重物', 'pulley': '滑輪', 'sup': '固定點', 'dist': '位置',
             'disp': '位移', 'time': '時間', 'eq': '平衡位置', 'inc': '入射波', 'ref': '反射波', 'res': '合成波',
             'f': '頻率', 'n': '波腹數目', 'lam': '波長'},
      'en': {'vib': 'vibrator', 'wall': 'wall', 'w': 'weight', 'pulley': 'pulley', 'sup': 'fixed point', 'dist': 'position',
             'disp': 'displacement', 'time': 'time', 'eq': 'equilibrium position', 'inc': 'incident wave',
             'ref': 'reflected wave', 'res': 'resultant wave', 'f': 'frequency', 'n': 'number of antinodes',
             'lam': 'wavelength'}}


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y - 0.15, x1, -0.05 if y < 0 else 0.05, x2, y - 0.15, x2, -0.05 if y < 0 else 0.05))


def swave(L, n, ends='vw', c=None, pts=(), dim=None, Ltxt=None, ftxt=None, W=8.0, A=0.62, eqline=False, envelope=True):
    """弦上駐波。n：波腹數目。ends：'vw' 振動器–牆、'vp' 振動器–滑輪及重物、'ww' 兩固定點。
    c=None：實線及虛線畫兩個極端位置；c=數值：實線畫該刻形狀（位移 = c × 最大位移），灰虛線畫振動範圍。
    pts=[(u, 標籤)]，u 以「段」為單位（0 到 n）。dim=(u1, u2, 文字)。Ltxt：全長標示。"""
    t = TX[L]
    b = PIC
    X = lambda u: u * W / n
    Y = lambda u, k=1.0: k * A * math.sin(math.pi * u)
    m = 40 * n

    def curve(k, opt):
        cs = ' '.join('(%.3f,%.3f)' % (X(n * i / m), Y(n * i / m, k)) for i in range(m + 1))
        return r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, cs)
    if eqline:
        b += r'\draw[gray,densely dotted] (0,0) -- (%.2f,0);' % W
    if c is None:
        b += curve(1.0, 'thick') + curve(-1.0, 'thick,dashed')
    else:
        if envelope:
            b += curve(1.0, 'gray,densely dashed') + curve(-1.0, 'gray,densely dashed')
        b += curve(c, 'thick')
    # 左端
    if ends in ('vw', 'vp'):
        b += r'\draw[thick,fill=white] (-1.55,-0.4) rectangle (-0.15,0.4); \node[font=\footnotesize] at (-0.85,0) {%s};' % t['vib']
        b += r'\draw[thick] (-0.15,0) -- (0,0);'
        if ftxt:
            b += r'\node[above,font=\footnotesize] at (-0.85,0.42) {%s};' % ftxt
    else:
        b += r'\fill[pattern=north east lines] (-0.3,-0.9) rectangle (0,0.9); \draw[thick] (0,-0.9) -- (0,0.9);'
    # 右端
    if ends == 'vp':
        b += r'\draw[thick] (%.3f,-0.3) circle (0.3); \fill (%.3f,-0.3) circle (1pt);' % (W, W)
        b += r'\draw[thick] (%.3f,-0.3) -- (%.3f,-1.5);' % (W + 0.3, W + 0.3)
        b += r'\draw[thick,fill=gray!30] (%.3f,-1.5) rectangle (%.3f,-2.1); \node[right,font=\footnotesize] at (%.3f,-1.8) {%s};' % (W + 0.05, W + 0.55, W + 0.6, t['w'])
        b += r'\draw[thick] (%.3f,-0.3) -- (%.3f,-1.0); \fill[pattern=north east lines] (%.3f,-1.0) rectangle (%.3f,-1.2); \draw (%.3f,-1.0) -- (%.3f,-1.0);' % (W, W - 0.2, W - 0.6, W + 0.0, W - 0.6, W)
    else:
        b += r'\fill[pattern=north east lines] (%.3f,-0.9) rectangle (%.3f,0.9); \draw[thick] (%.3f,-0.9) -- (%.3f,0.9);' % (W, W + 0.3, W, W)
    for p in pts:
        u, lab = p[0], p[1]
        k = 1.0 if c is None else c
        y = Y(u, k)
        pos = p[2] if len(p) > 2 else ('above' if y >= 0 else 'below')
        b += r'\fill (%.3f,%.3f) circle (1.8pt) node[%s,inner sep=3pt] {%s};' % (X(u), y, pos, lab)
    low = -A - 0.45
    if ends == 'vp':
        low = min(low, -1.45)
    if dim:
        u1, u2, lab = dim
        b += dimh(X(u1), X(u2), low, lab)
        low -= 0.6
    if Ltxt:
        b += dimh(0, W, low, Ltxt)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def table(L, rows, cw=1.5, hw=2.6):
    """rows: [(標題 zh/en tuple 或 str, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    rh = 0.62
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
        if isinstance(h, tuple):
            h = h[0] if L == 'zh' else h[1]
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def lgraph(L, xs, ys, xmax, ymax, xstep, ystep, xlab, ylab, sq=0.5, nx=None, ny=None, line=True, dots=True, yfmt=None):
    """方格紙線圖（正方形方格，每格 sq cm）。xs, ys 數據點；xmax/ymax 軸上限；xstep/ystep 每大格（2 小格）數值。"""
    nx = nx or int(round(xmax / xstep * 2))
    ny = ny or int(round(ymax / ystep * 2))
    Wd, H = nx * sq, ny * sq
    sx, sy = Wd / xmax, H / ymax
    b = PIC
    b += r'\draw[gray!45,step=%.2f] (0,0) grid (%.2f,%.2f);' % (sq, Wd, H)
    b += r'\draw[gray!80,step=%.2f] (0,0) grid (%.2f,%.2f);' % (2 * sq, Wd, H)
    b += r'\draw[->,thick] (0,0) -- (%.2f,0) node[right] {%s};' % (Wd + 0.4, xlab)
    b += r'\draw[->,thick] (0,0) -- (0,%.2f) node[above] {%s};' % (H + 0.4, ylab)
    k = 0
    while k * xstep <= xmax + 1e-9:
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (k * xstep * sx, g(k * xstep))
        k += 1
    k = 1
    while k * ystep <= ymax + 1e-9:
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (k * ystep * sy, (yfmt % (k * ystep)) if yfmt else g(k * ystep))
        k += 1
    if line:
        m = ys[-1] / xs[-1]
        xe = min(xmax, ymax / m)
        b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (xe * sx, m * xe * sy)
    if dots:
        for x, y in zip(xs, ys):
            b += r'\draw[thick] (%.3f,%.3f) +(-0.09,-0.09) -- +(0.09,0.09) +(-0.09,0.09) -- +(0.09,-0.09);' % (x * sx, y * sy)
    return b + END


def dtpanels(L, fns, amp_lab=None, nT=1.5):
    """四幅位移–時間線圖（A–D）。fns: 4 個函數 f(t/T) → 位移 (−1..1)。"""
    t = TX[L]
    b = PIC
    w, h = 3.2, 0.55
    for i, fn in enumerate(fns):
        ox = (i % 2) * 4.6
        oy = -(i // 2) * 2.3
        b += r'\begin{scope}[shift={(%.2f,%.2f)}]' % (ox, oy)
        b += r'\node[font=\bfseries] at (-0.55,0.75) {%s};' % 'ABCD'[i]
        b += r'\draw[->] (0,0) -- (%.2f,0) node[right,font=\footnotesize] {$t$};' % (w + 0.25)
        b += r'\draw[->] (0,%.2f) -- (0,%.2f) node[above,font=\footnotesize] {%s};' % (-h - 0.2, h + 0.35, t['disp'])
        m = 60
        cs = ' '.join('(%.3f,%.3f)' % (w * j / m, h * fn(nT * j / m)) for j in range(m + 1))
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % cs
        for k in range(1, int(nT * 2) + 1):
            x = w * (k / 2) / nT
            b += r'\draw (%.3f,-0.05) -- (%.3f,0.05);' % (x, x)
        b += r'\node[below,font=\scriptsize] at (%.3f,-0.02) {$\frac{T}{2}$};' % (w * 0.5 / nT)
        b += r'\node[below,font=\scriptsize] at (%.3f,-0.02) {$T$};' % (w * 1.0 / nT)
        b += r'\end{scope}'
    return b + END


def twowave(L, lam, xmax, amp, s1, s2, xunit='m', yunit='cm', marks=(), show=('inc', 'ref'), W=8.0, A=0.8):
    """入射波（實線）及反射波（虛線）的位移–位置線圖。s1, s2：相位（以 λ 計的位移）。"""
    t = TX[L]
    sx = W / xmax
    b = PIC
    m = 160
    def cv(sh, opt):
        cs = ' '.join('(%.3f,%.3f)' % (W * i / m, A * math.sin(2 * math.pi * (xmax * i / m / lam - sh))) for i in range(m + 1))
        return r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, cs)
    b += r'\draw[->] (0,0) -- (%.2f,0) node[right] {%s / %s};' % (W + 0.3, t['dist'], xunit)
    b += r'\draw[->] (0,%.2f) -- (0,%.2f) node[above] {%s / %s};' % (-A - 0.4, A + 0.5, t['disp'], yunit)
    b += r'\draw (-0.08,%.3f) -- (0.08,%.3f) node[pos=0,left,font=\footnotesize] {%s};' % (A, A, sf(amp, 2))
    b += r'\draw (-0.08,%.3f) -- (0.08,%.3f) node[pos=0,left,font=\footnotesize] {$-$%s};' % (-A, -A, sf(amp, 2))
    b += r'\draw[gray!60,densely dotted] (0,%.3f) -- (%.2f,%.3f) (0,%.3f) -- (%.2f,%.3f);' % (A, W, A, -A, W, -A)
    b += cv(s1, 'thick') + cv(s2, 'thick,dashed')
    for x in marks:
        b += r'\draw (%.3f,-0.07) -- (%.3f,0.07); \draw[gray!70,densely dotted] (%.3f,0) -- (%.3f,%.3f); \node[below,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x * sx, x * sx, x * sx, x * sx, -A - 0.1, x * sx, -A - 0.1, '%.1f' % x)
    # 圖例
    b += r'\draw[thick] (%.2f,%.2f) -- ++(0.7,0) node[right,font=\footnotesize] {%s};' % (0.3, -A - 1.0, t['inc'] + ('（→）' if L == 'zh' else ' (→)'))
    b += r'\draw[thick,dashed] (%.2f,%.2f) -- ++(0.7,0) node[right,font=\footnotesize] {%s};' % (4.3, -A - 1.0, t['ref'] + ('（←）' if L == 'zh' else ' (←)'))
    return b + END


def twowave_sep(L, lam, xmax, amp, s1, s2, xunit='m', yunit='cm', marks=(), W=8.0, A=0.7, gap=3.3):
    """入射波（上圖，實線）及反射波（下圖，虛線）分開兩幅位移–位置線圖。s1, s2：相位（以 λ 計的位移）。"""
    t = TX[L]
    b = PIC
    m = 160
    sx = W / xmax
    for i, (sh, key, arr, opt) in enumerate(((s1, 'inc', '→', 'thick'), (s2, 'ref', '←', 'thick,dashed'))):
        b += r'\begin{scope}[shift={(0,%.2f)}]' % (-i * gap)
        b += r'\draw[->] (0,0) -- (%.2f,0) node[right] {%s / %s};' % (W + 0.3, t['dist'], xunit)
        b += r'\draw[->] (0,%.2f) -- (0,%.2f) node[above] {%s / %s};' % (-A - 0.3, A + 0.5, t['disp'], yunit)
        b += r'\draw (-0.08,%.3f) -- (0.08,%.3f) node[pos=0,left,font=\footnotesize] {%s};' % (A, A, sf(amp, 2))
        b += r'\draw (-0.08,%.3f) -- (0.08,%.3f) node[pos=0,left,font=\footnotesize] {$-$%s};' % (-A, -A, sf(amp, 2))
        b += r'\draw[gray!60,densely dotted] (0,%.3f) -- (%.2f,%.3f) (0,%.3f) -- (%.2f,%.3f);' % (A, W, A, -A, W, -A)
        cs = ' '.join('(%.3f,%.3f)' % (W * j / m, A * math.sin(2 * math.pi * (xmax * j / m / lam - sh))) for j in range(m + 1))
        b += r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, cs)
        for x in marks:
            b += r'\draw (%.3f,-0.07) -- (%.3f,0.07); \draw[gray!70,densely dotted] (%.3f,0) -- (%.3f,%.3f); \node[below,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x * sx, x * sx, x * sx, x * sx, -A - 0.1, x * sx, -A - 0.1, '%.1f' % x)
        b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (W / 2 + 0.6, A + 0.5, t[key] + (('（' + arr + '）') if L == 'zh' else (' (' + arr + ')')))
        b += r'\end{scope}'
    return b + END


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


def tc(zh, en):
    """選項中英。"""
    return (zh, en)


Q = []
VW = r'一條弦線的一端繫着振動器，另一端固定於牆壁。'
VWe = r'A string has one end attached to a vibrator and the other end fixed to a wall. '
VP = r'一條弦線的一端繫着振動器，另一端跨過滑輪並由重物拉緊。'
VPe = r'A string has one end attached to a vibrator; the other end passes over a pulley and is kept taut by a weight. '

# =====================================================================
# 駐波的形成與計算：MC（33）
# =====================================================================
T = 'standing'

# M1 易：形成駐波的條件
Q.append(mc(1,
    r'下列哪一項描述能在一條弦線上形成駐波的兩列波？',
    r'Which of the following describes two waves that can form a stationary wave on a string?',
    tc('頻率、波長及振幅相同，沿相反方向傳播的兩列波', 'Two waves of the same frequency, wavelength and amplitude, travelling in opposite directions'),
    [tc('頻率、波長及振幅相同，沿相同方向傳播的兩列波', 'Two waves of the same frequency, wavelength and amplitude, travelling in the same direction'),
     tc('頻率不同但振幅相同，沿相反方向傳播的兩列波', 'Two waves of different frequencies but the same amplitude, travelling in opposite directions'),
     tc('波長相同但波速不同，沿相反方向傳播的兩列波', 'Two waves of the same wavelength but different speeds, travelling in opposite directions')], 'A',
    r'駐波由兩列相同（頻率、波長、振幅相同）而沿相反方向傳播的行進波疊加而成。B：同方向傳播只會得出另一列行進波；C：頻率不同，波節位置不斷改變，不能形成穩定的駐波；D：同一弦線上兩列波的波速相同，波長相同而波速不同即頻率不同。',
    r'A stationary wave is formed by the superposition of two identical travelling waves (same frequency, wavelength and amplitude) moving in opposite directions. B: waves in the same direction give another travelling wave; C: with different frequencies the nodes keep shifting, so no steady stationary wave forms; D: waves on the same string have the same speed; the same wavelength with different speeds means different frequencies.'))

# M2 易：相鄰波節
dn = 0.18
Q.append(mc(1,
    r'一條繩上形成駐波，相鄰兩個波節相距 %s m。形成這駐波的行進波的波長是多少？' % g(dn),
    r'A stationary wave is formed on a rope. Adjacent nodes are %s m apart. What is the wavelength of the travelling waves that form this stationary wave?' % g(dn),
    sf(2 * dn, 2) + ' m', [sf(dn, 2) + ' m', sf(dn / 2, 2) + ' m', sf(4 * dn, 2) + ' m'], 'D',
    r'相鄰波節相距 $\dfrac{\lambda}{2}$，所以 $\lambda=2\times%s=%s$ m。A：把相鄰波節距離當作波長；B：誤以為相鄰波節相距 $2\lambda$；C：誤以為相鄰波節相距 $\dfrac{\lambda}{4}$。' % (g(dn), sf(2 * dn, 2)),
    r'Adjacent nodes are $\dfrac{\lambda}{2}$ apart, so $\lambda=2\times%s=%s$ m. A: node spacing taken as the wavelength; B: node spacing wrongly taken as $2\lambda$; C: node spacing wrongly taken as $\dfrac{\lambda}{4}$.' % (g(dn), sf(2 * dn, 2))))

# M3 易：由圖求 λ（3 個波腹）
Ls, n = 1.8, 3
lam = 2 * Ls / n
Q.append(mc(1,
    VW + r'弦線上形成如下圖所示的駐波（實線及虛線顯示弦線的兩個極端位置）。振動器與牆壁相距 %s m。弦線上的波的波長是多少？' % g(Ls),
    VWe + r'The stationary wave shown below is formed on the string (the solid and dashed lines show the two extreme positions of the string). The vibrator and the wall are %s m apart. What is the wavelength of the waves on the string?' % g(Ls),
    sf(lam, 2) + ' m', [sf(Ls / n, 2) + ' m', sf(Ls, 2) + ' m', sf(2 * Ls, 2) + ' m'], 'B',
    r'圖中有 3 個波腹（3 段），每段長 $\dfrac{\lambda}{2}$：$3\times\dfrac{\lambda}{2}=%s$，$\lambda=%s$ m。A：把每段的長度當作波長；C：把全長當作波長；D：把全長當作半個波長。' % (g(Ls), sf(lam, 2)),
    r'There are 3 antinodes (3 segments), each of length $\dfrac{\lambda}{2}$: $3\times\dfrac{\lambda}{2}=%s$, so $\lambda=%s$ m. A: length of one segment taken as the wavelength; C: whole length taken as the wavelength; D: whole length taken as half a wavelength.' % (g(Ls), sf(lam, 2)),
    **figs(swave, 3, 'vw', Ltxt='%s m' % g(Ls))))

# M4 易：波節與波腹的距離
dna = 4.5
Q.append(mc(1,
    r'一條弦線上形成駐波。一個波節與其相鄰的波腹相距 %s cm。弦線上的波的波長是多少？' % g(dna),
    r'A stationary wave is formed on a string. A node and its adjacent antinode are %s cm apart. What is the wavelength of the waves on the string?' % g(dna),
    sf(4 * dna, 2) + ' cm', [sf(2 * dna, 2) + ' cm', sf(dna, 2) + ' cm', sf(3 * dna, 3) + ' cm'], 'C',
    r'波節與相鄰波腹相距 $\dfrac{\lambda}{4}$，所以 $\lambda=4\times%s=%s$ cm。A：誤以為波節與相鄰波腹相距 $\dfrac{\lambda}{2}$；B：把該距離當作波長；D：乘以 3。' % (g(dna), sf(4 * dna, 2)),
    r'A node and its adjacent antinode are $\dfrac{\lambda}{4}$ apart, so $\lambda=4\times%s=%s$ cm. A: the distance wrongly taken as $\dfrac{\lambda}{2}$; B: the distance taken as the wavelength; D: multiplied by 3.' % (g(dna), sf(4 * dna, 2))))

# M5 易：數波節波腹
Q.append(mc(1,
    r'一條兩端固定的弦線上形成如下圖所示的駐波。弦線上共有多少個波節和波腹？（波節包括兩端）',
    r'The stationary wave shown below is formed on a string fixed at both ends. How many nodes and antinodes are there on the string? (The nodes include the two ends.)',
    tc('5 個波節、4 個波腹', '5 nodes, 4 antinodes'),
    [tc('4 個波節、4 個波腹', '4 nodes, 4 antinodes'), tc('4 個波節、5 個波腹', '4 nodes, 5 antinodes'), tc('3 個波節、4 個波腹', '3 nodes, 4 antinodes')], 'A',
    r'圖中有 4 段，每段中間是一個波腹，共 4 個波腹；波節在每段的兩端，包括弦線兩端共 $4+1=5$ 個。B：漏數一端的波節；C：把波節和波腹的數目倒轉；D：沒有把兩端計算為波節。',
    r'There are 4 segments with an antinode at the middle of each, so 4 antinodes. Nodes are at the ends of each segment: $4+1=5$ including both ends. B: one end node missed; C: numbers of nodes and antinodes swapped; D: the two ends not counted as nodes.',
    **figs(swave, 4, 'ww')))

# M6 易：最長波長
Ls = 0.90
Q.append(mc(1,
    r'一條長 %s m 的弦線，兩端固定。在這條弦線上形成的駐波，其波長最長可以是多少？' % sf(Ls, 2),
    r'A string of length %s m is fixed at both ends. What is the longest possible wavelength of a stationary wave formed on this string?' % sf(Ls, 2),
    sf(2 * Ls, 3) + ' m', [sf(Ls, 2) + ' m', sf(Ls / 2, 2) + ' m', sf(4 * Ls, 3) + ' m'], 'B',
    r'兩端都是波節，最簡單的駐波只有一個波腹（一段），即弦長 $=\dfrac{\lambda}{2}$，$\lambda=2\times%s=%s$ m。A：把弦長當作波長；C：把弦長當作 $2\lambda$；D：把弦長當作 $\dfrac{\lambda}{4}$。' % (sf(Ls, 2), sf(2 * Ls, 3)),
    r'Both ends are nodes. The simplest pattern has one antinode (one segment), so length $=\dfrac{\lambda}{2}$ and $\lambda=2\times%s=%s$ m. A: length taken as the wavelength; C: length taken as $2\lambda$; D: length taken as $\dfrac{\lambda}{4}$.' % (sf(Ls, 2), sf(2 * Ls, 3))))

# M7 易：第 1 至第 5 個波節
d15 = 2.4
lam = 2 * d15 / 4
Q.append(mc(1,
    r'一條長繩上形成駐波。由第 1 個波節至第 5 個波節的距離是 %s m。繩上的波的波長是多少？' % sf(d15, 2),
    r'A stationary wave is formed on a long rope. The distance from the 1st node to the 5th node is %s m. What is the wavelength of the waves on the rope?' % sf(d15, 2),
    sf(lam, 2) + ' m', [sf(2 * d15 / 5, 2) + ' m', sf(d15 / 4, 2) + ' m', sf(2 * d15 / 3, 2) + ' m'], 'A',
    r'第 1 至第 5 個波節之間有 4 個相鄰波節間距：$4\times\dfrac{\lambda}{2}=%s$，$\lambda=%s$ m。B：以為有 5 個間距；C：求得的是 $\dfrac{\lambda}{2}$；D：以為有 3 個間距。' % (sf(d15, 2), sf(lam, 2)),
    r'From the 1st to the 5th node there are 4 node-to-node spacings: $4\times\dfrac{\lambda}{2}=%s$, so $\lambda=%s$ m. B: 5 spacings assumed; C: this is $\dfrac{\lambda}{2}$; D: 3 spacings assumed.' % (sf(d15, 2), sf(lam, 2))))

# M8 中：判斷（兩端固定）
Q.append(mc(2,
    r'一條兩端固定的弦線上形成駐波。下列哪些敘述正確？\\(1) 弦線的兩端都是波節。\\(2) 波腹的數目等於駐波的段數。\\(3) 相鄰兩個波腹相距 $\dfrac{\lambda}{2}$（$\lambda$ 為波長）。',
    r'A stationary wave is formed on a string fixed at both ends. Which of the following statements are correct?\\(1) Both ends of the string are nodes.\\(2) The number of antinodes equals the number of segments of the stationary wave.\\(3) Adjacent antinodes are $\dfrac{\lambda}{2}$ apart ($\lambda$ is the wavelength).',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'(1) 固定端不能移動，所以是波節。(2) 每段（兩個相鄰波節之間）中間有一個波腹。(3) 相鄰波腹與相鄰波節一樣，相距 $\dfrac{\lambda}{2}$。三項都正確。',
    r'(1) The fixed ends cannot move, so they are nodes. (2) Each segment (between adjacent nodes) has one antinode at its middle. (3) Like adjacent nodes, adjacent antinodes are $\dfrac{\lambda}{2}$ apart. All three are correct.'))

# M9 中：由節距及波速求 f
dn, v = 0.32, 48
lam = 2 * dn
f = v / lam
Q.append(mc(2,
    r'一條弦線上的波速是 %s m s$^{-1}$。弦線上形成駐波時，相鄰兩個波節相距 %s m。振動器的頻率是多少？' % (g(v), g(dn)),
    r'The speed of waves on a string is %s m s$^{-1}$. When a stationary wave is formed, adjacent nodes are %s m apart. What is the frequency of the vibrator?' % (g(v), g(dn)),
    sf(f, 3) + ' Hz', [sf(v / dn, 3) + ' Hz', sf(v / (4 * dn), 3) + ' Hz', sf(v * dn, 3) + ' Hz'], 'C',
    r'$\lambda=2\times%s=%s$ m，$f=\dfrac{v}{\lambda}=\dfrac{%s}{%s}=%s$ Hz。A：把相鄰波節距離當作波長；B：把相鄰波節距離當作 $\dfrac{\lambda}{4}$；D：錯用 $f=v\lambda$。' % (g(dn), g(lam), g(v), g(lam), sf(f, 3)),
    r'$\lambda=2\times%s=%s$ m, $f=\dfrac{v}{\lambda}=\dfrac{%s}{%s}=%s$ Hz. A: node spacing taken as the wavelength; B: node spacing taken as $\dfrac{\lambda}{4}$; D: $f=v\lambda$ wrongly used.' % (g(dn), g(lam), g(v), g(lam), sf(f, 3))))
assert sf(f, 3) == '75.0'

# M10 中：稍微改變頻率
Q.append(mc(2,
    VW + r'把振動器調至某一頻率時，弦線上形成清晰的駐波。若把頻率稍為調高少許（弦線的張力不變），弦線上會出現甚麼情況？',
    VWe + r'At a certain frequency of the vibrator, a clear stationary wave is formed on the string. If the frequency is increased slightly (tension of the string unchanged), what happens on the string?',
    tc('清晰的駐波消失，弦線只作振幅很小而不規則的振動', 'The clear stationary wave disappears and the string vibrates irregularly with a very small amplitude'),
    [tc('駐波立即多出一個波腹', 'The stationary wave immediately gains one more antinode'),
     tc('駐波的圖樣不變，但波腹的振幅增大', 'The pattern is unchanged but the amplitude at the antinodes increases'),
     tc('波節沿弦線向牆壁緩慢移動，但波腹的數目不變', 'The nodes drift slowly towards the wall but the number of antinodes is unchanged')], 'D',
    r'弦線兩端都是波節，弦長必須是 $\dfrac{\lambda}{2}$ 的整數倍，只有某些特定頻率才能形成駐波。頻率稍為改變後，弦長不再是 $\dfrac{\lambda}{2}$ 的整數倍，入射波與反射波不能形成穩定的駐波。要頻率升至下一個特定值，才會出現多一個波腹的駐波（A 錯）。',
    r'Both ends are nodes, so the length must be a whole number of $\dfrac{\lambda}{2}$; only certain frequencies give stationary waves. After a slight change, the length is no longer a whole number of half-wavelengths, so the incident and reflected waves cannot form a steady stationary wave. Only at the next particular frequency does a pattern with one more antinode appear (A is wrong).'))

# M11 中：由圖求波速（4 個波腹）
Ls, n, f = 2.4, 4, 50
v = f * 2 * Ls / n
Q.append(mc(2,
    VW + r'振動器的頻率為 %d Hz 時，弦線上形成如下圖所示的駐波。振動器與牆壁相距 %s m。弦線上的波速是多少？' % (f, g(Ls)),
    VWe + r'When the frequency of the vibrator is %d Hz, the stationary wave shown below is formed on the string. The vibrator and the wall are %s m apart. What is the speed of the waves on the string?' % (f, g(Ls)),
    sf(v, 2) + r' m s$^{-1}$', [sf(f * Ls / n, 2) + r' m s$^{-1}$', sf(f * Ls, 3) + r' m s$^{-1}$', sf(f * 2 * Ls, 3) + r' m s$^{-1}$'], 'B',
    r'4 段：$4\times\dfrac{\lambda}{2}=%s$，$\lambda=%s$ m；$v=f\lambda=%d\times%s=%s$ m s$^{-1}$。A：用一段的長度 %s m 作波長；C：用全長作波長；D：把全長當作半個波長。' % (g(Ls), g(2 * Ls / n), f, g(2 * Ls / n), sf(v, 2), g(Ls / n)),
    r'4 segments: $4\times\dfrac{\lambda}{2}=%s$, $\lambda=%s$ m; $v=f\lambda=%d\times%s=%s$ m s$^{-1}$. A: one segment (%s m) used as the wavelength; C: whole length used as the wavelength; D: whole length taken as half a wavelength.' % (g(Ls), g(2 * Ls / n), f, g(2 * Ls / n), sf(v, 2), g(Ls / n)),
    **figs(swave, 4, 'vw', Ltxt='%s m' % g(Ls), ftxt='%d Hz' % f)))

# M12 中：哪一個頻率可以
f1 = 18
Q.append(mc(2,
    r'一條兩端固定的弦線上，能形成駐波的最低頻率是 %d Hz。下列哪一個頻率也能在這條弦線上形成駐波？（弦線的張力不變）' % f1,
    r'The lowest frequency that can form a stationary wave on a string fixed at both ends is %d Hz. Which of the following frequencies can also form a stationary wave on this string? (The tension is unchanged.)' % f1,
    '%d Hz' % (3 * f1), ['%d Hz' % (1.5 * f1), '%d Hz' % (2.5 * f1), '%d Hz' % (3.5 * f1)], 'C',
    r'能形成駐波的頻率是最低頻率的整數倍：%d Hz、%d Hz、%d Hz……。$%d=3\times%d$，所以可以。A、B、D 分別是 %d Hz 的 1.5、2.5、3.5 倍，不是整數倍。' % (f1, 2 * f1, 3 * f1, 3 * f1, f1, f1),
    r'Possible frequencies are whole-number multiples of the lowest frequency: %d Hz, %d Hz, %d Hz, ... $%d=3\times%d$, so it works. A, B and D are 1.5, 2.5 and 3.5 times %d Hz, not whole-number multiples.' % (f1, 2 * f1, 3 * f1, 3 * f1, f1, f1)))

# M13 中：相連兩個頻率求波腹數目
fa, fb = 132, 165
f1 = fb - fa
Q.append(mc(2,
    VW + r'把振動器的頻率由零逐漸調高，弦線在 %d Hz 時形成駐波，下一次形成駐波時頻率為 %d Hz（兩者之間沒有其他駐波）。在 %d Hz 時，駐波有多少個波腹？' % (fa, fb, fb),
    VWe + r'The frequency of the vibrator is increased gradually from zero. A stationary wave is formed at %d Hz, and the next one at %d Hz (no other stationary waves in between). How many antinodes does the stationary wave at %d Hz have?' % (fa, fb, fb),
    str(fb // f1), [str(fb // f1 - 1), str(fb // f1 + 1), str(fb // f1 - 2)], 'B',
    r'相連兩個駐波頻率之差等於最低頻率：$f_1=%d-%d=%d$ Hz。$\dfrac{%d}{%d}=%d$，所以有 %d 個波腹。A：%d 是 %d Hz 時的波腹數目；C、D：計算錯誤。' % (fb, fa, f1, fb, f1, fb // f1, fb // f1, fa // f1, fa),
    r'The difference between successive frequencies equals the lowest frequency: $f_1=%d-%d=%d$ Hz. $\dfrac{%d}{%d}=%d$, so there are %d antinodes. A: %d is the number at %d Hz; C, D: calculation errors.' % (fb, fa, f1, fb, f1, fb // f1, fb // f1, fa // f1, fa)))

# M14 中：移動支點改變弦長
L1, n1, L2 = 0.90, 3, 1.50
half = L1 / n1
n2 = L2 / half
assert abs(n2 - 5) < 1e-9
Q.append(mc(2,
    r'一條弦線的振動部分長 %s m，振動器以固定頻率振動，弦線上形成有 %d 個波腹的駐波。把支點移開，令振動部分的長度增至 %s m（波速及頻率不變），弦線上再次形成駐波。新的駐波有多少個波腹？' % (sf(L1, 2), n1, sf(L2, 3)),
    r'The vibrating part of a string is %s m long. A vibrator vibrates at a fixed frequency and a stationary wave with %d antinodes is formed. The support is moved so that the vibrating length increases to %s m (wave speed and frequency unchanged), and a stationary wave is formed again. How many antinodes does the new stationary wave have?' % (sf(L1, 2), n1, sf(L2, 3)),
    '5', ['2', '4', '6'], 'C',
    r'頻率及波速不變，波長不變。每段長 $\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ m；$\dfrac{%s}{%s}=5$，所以有 5 個波腹。A：誤以為弦長增加令段數減少；B、D：計算錯誤。' % (sf(L1, 2), n1, sf(half, 2), sf(L2, 3), sf(half, 2)),
    r'With frequency and speed unchanged, the wavelength is unchanged. Each segment is $\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ m; $\dfrac{%s}{%s}=5$, so there are 5 antinodes. A: a longer string wrongly thought to give fewer segments; B, D: calculation errors.' % (sf(L1, 2), n1, sf(half, 2), sf(L2, 3), sf(half, 2))))

# M15 中：滑輪裝置求頻率
Ls, v, n = 1.6, 32, 4
f = n * v / (2 * Ls)
Q.append(mc(2,
    VP + r'振動器與滑輪之間的弦線長 %s m，弦線上的波速為 %s m s$^{-1}$。弦線上形成如下圖所示的駐波。振動器的頻率是多少？' % (g(Ls), g(v)),
    VPe + r'The string between the vibrator and the pulley is %s m long and the wave speed on the string is %s m s$^{-1}$. The stationary wave shown below is formed. What is the frequency of the vibrator?' % (g(Ls), g(v)),
    sf(f, 2) + ' Hz', [sf(v / (2 * Ls), 2) + ' Hz', sf(n * v / Ls, 2) + ' Hz', sf(2 * v / (2 * Ls), 2) + ' Hz'], 'A',
    r'4 段：$\lambda=\dfrac{2\times%s}{4}=%s$ m；$f=\dfrac{v}{\lambda}=\dfrac{%s}{%s}=%s$ Hz。B：只有一段時的頻率；C：把每段長度當作波長；D：把 4 段當作 2 個 $\dfrac{\lambda}{2}$。' % (g(Ls), g(2 * Ls / n), g(v), g(2 * Ls / n), sf(f, 2)),
    r'4 segments: $\lambda=\dfrac{2\times%s}{4}=%s$ m; $f=\dfrac{v}{\lambda}=\dfrac{%s}{%s}=%s$ Hz. B: the frequency for one segment; C: one segment taken as the wavelength; D: the 4 segments counted as 2 half-wavelengths.' % (g(Ls), g(2 * Ls / n), g(v), g(2 * Ls / n), sf(f, 2)),
    **figs(swave, 4, 'vp', Ltxt='%s m' % g(Ls))))

# M16 中：判斷（形成）
Q.append(mc(2,
    VW + r'弦線上形成駐波。下列哪些敘述正確？\\(1) 弦線上的駐波由振動器發出的波及其在牆壁的反射波疊加而成。\\(2) 在波節，兩列波任何時刻都發生相消干涉。\\(3) 在波腹，合成位移任何時刻都是最大。',
    VWe + r'A stationary wave is formed on the string. Which of the following statements are correct?\\(1) The stationary wave is formed by the superposition of the wave from the vibrator and the wave reflected at the wall.\\(2) At a node, the two waves interfere destructively at all times.\\(3) At an antinode, the resultant displacement is a maximum at all times.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 正確。(2) 正確：在波節，兩列波的位移任何時刻都大小相等、方向相反，合成位移恆為零。(3) 錯：波腹的粒子以最大振幅上下振動，位移不斷改變，並會經過平衡位置（位移為零）。',
    r'(1) Correct. (2) Correct: at a node, the displacements of the two waves are always equal and opposite, so the resultant is always zero. (3) Wrong: a particle at an antinode oscillates with the largest amplitude; its displacement keeps changing and passes through zero.'))

# M17 中：波紋槽駐波求波速
span, nl, f = 7.5, 6, 12
lam = 2 * span / (nl - 1)
v = lam * f / 100
Q.append(mc(2,
    r'在波紋槽中，直線水波垂直射向一塊平直的障礙物，反射波與入射波形成駐波。一名學生量得 %d 條相連的節線（水面不動的直線）之間的總距離是 %s cm。水波的頻率是 %d Hz。水波的波速是多少？' % (nl, g(span), f),
    r'In a ripple tank, straight water waves are incident normally on a straight barrier, and the reflected and incident waves form a stationary wave. A student measures that the total distance across %d consecutive nodal lines (lines where the water surface stays still) is %s cm. The frequency of the water waves is %d Hz. What is the speed of the water waves?' % (nl, g(span), f),
    sf(v, 2) + r' m s$^{-1}$', [sf(v / 2, 2) + r' m s$^{-1}$', sf(2 * span / nl * f / 100, 2) + r' m s$^{-1}$', sf(2 * span / (nl - 2) * f / 100, 2) + r' m s$^{-1}$'], 'D',
    r'%d 條節線之間有 %d 個間距：$\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ cm，$\lambda=%s$ cm；$v=f\lambda=%d\times%s=%s$ cm s$^{-1}$ $=%s$ m s$^{-1}$。A：用 $\dfrac{\lambda}{2}$ 作波長；B：除以 %d；C：除以 %d。' % (nl, nl - 1, g(span), nl - 1, g(span / (nl - 1)), g(lam), f, g(lam), g(lam * f), sf(v, 2), nl, nl - 2),
    r'%d nodal lines have %d spacings: $\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ cm, $\lambda=%s$ cm; $v=f\lambda=%d\times%s=%s$ cm s$^{-1}$ $=%s$ m s$^{-1}$. A: $\dfrac{\lambda}{2}$ used as the wavelength; B: divided by %d; C: divided by %d.' % (nl, nl - 1, g(span), nl - 1, g(span / (nl - 1)), g(lam), f, g(lam), g(lam * f), sf(v, 2), nl, nl - 2)))

# M18 中：彈簧（縱向駐波）
dn, f = 0.40, 3.0
v = 2 * dn * f
Q.append(mc(2,
    r'一條長彈簧平放在光滑地面上，一端固定。一名學生沿彈簧的方向前後推拉另一端，頻率為 %s Hz，彈簧上形成縱向駐波。相鄰兩個波節（線圈不動的位置）相距 %s m。彈簧上的波速是多少？' % (sf(f, 2), sf(dn, 2)),
    r'A long spring lies on a smooth floor with one end fixed. A student pushes and pulls the other end along the spring at a frequency of %s Hz, and a longitudinal stationary wave is formed. Adjacent nodes (positions where the coils do not move) are %s m apart. What is the speed of the waves on the spring?' % (sf(f, 2), sf(dn, 2)),
    sf(v, 2) + r' m s$^{-1}$', [sf(dn * f, 2) + r' m s$^{-1}$', sf(2 * dn / f, 2) + r' m s$^{-1}$', sf(4 * dn * f, 2) + r' m s$^{-1}$'], 'A',
    r'$\lambda=2\times%s=%s$ m；$v=f\lambda=%s\times%s=%s$ m s$^{-1}$。B：把相鄰波節距離當作波長；C：錯用 $v=\dfrac{\lambda}{f}$；D：把相鄰波節距離當作 $\dfrac{\lambda}{4}$。縱波同樣可以形成駐波。' % (sf(dn, 2), sf(2 * dn, 2), sf(f, 2), sf(2 * dn, 2), sf(v, 2)),
    r'$\lambda=2\times%s=%s$ m; $v=f\lambda=%s\times%s=%s$ m s$^{-1}$. B: node spacing taken as the wavelength; C: $v=\dfrac{\lambda}{f}$ wrongly used; D: node spacing taken as $\dfrac{\lambda}{4}$. Longitudinal waves can also form stationary waves.' % (sf(dn, 2), sf(2 * dn, 2), sf(f, 2), sf(2 * dn, 2), sf(v, 2))))

# M19 中：f–n 線圖求波速
Ls = 1.25
ns = [1, 2, 3, 4, 5]
f1 = 24
fs = [f1 * k for k in ns]
v = 2 * Ls * f1
Q.append(mc(2,
    r'一條長 %s m 的弦線兩端固定。一名學生找出能在弦線上形成駐波的各個頻率 $f$，並記錄各駐波的波腹數目 $n$，繪出下圖。弦線上的波速是多少？' % g(Ls),
    r'A string of length %s m is fixed at both ends. A student finds the frequencies $f$ at which stationary waves are formed and records the number of antinodes $n$ of each, giving the graph below. What is the speed of the waves on the string?' % g(Ls),
    sf(v, 2) + r' m s$^{-1}$', [sf(Ls * f1, 2) + r' m s$^{-1}$', sf(4 * Ls * f1, 3) + r' m s$^{-1}$', sf(2 * Ls * f1 * 4, 3) + r' m s$^{-1}$'], 'C',
    r'線圖的斜率 $=\dfrac{%d}{5}=%d$ Hz，即 $n=1$ 時的頻率 $f_1$。此時 $\lambda=2\times%s=%s$ m，$v=f_1\lambda=%d\times%s=%s$ m s$^{-1}$。A：以弦長作波長；B：以 $4L$ 作波長；D：用了 $n=4$ 時的頻率卻配合 $n=1$ 時的波長。' % (fs[-1], f1, g(Ls), g(2 * Ls), f1, g(2 * Ls), sf(v, 2)),
    r'Slope $=\dfrac{%d}{5}=%d$ Hz, which is the frequency $f_1$ for $n=1$. Then $\lambda=2\times%s=%s$ m and $v=f_1\lambda=%d\times%s=%s$ m s$^{-1}$. A: string length used as the wavelength; B: $4L$ used as the wavelength; D: the frequency for $n=4$ combined with the wavelength for $n=1$.' % (fs[-1], f1, g(Ls), g(2 * Ls), f1, g(2 * Ls), sf(v, 2)),
    fig_zh=lgraph('zh', ns, fs, 6, 140, 1, 20, '$n$', '$f$ / Hz', nx=12, ny=14),
    fig_en=lgraph('en', ns, fs, 6, 140, 1, 20, '$n$', '$f$ / Hz', nx=12, ny=14)))

# M20 中：判斷哪些頻率可以
Ls, v = 1.2, 72
f1 = v / (2 * Ls)
Q.append(mc(2,
    r'一條長 %s m 的弦線兩端固定，弦線上的波速為 %d m s$^{-1}$。振動器以下列哪些頻率振動時，弦線上會形成駐波？\\(1) 45 Hz\\(2) 90 Hz\\(3) 120 Hz' % (g(Ls), v),
    r'A string of length %s m is fixed at both ends and the wave speed on it is %d m s$^{-1}$. At which of the following vibrator frequencies will a stationary wave be formed on the string?\\(1) 45 Hz\\(2) 90 Hz\\(3) 120 Hz' % (g(Ls), v),
    st('23'), [st('1'), st('2'), st('123')], 'C',
    r'最低頻率 $f_1=\dfrac{v}{2L}=\dfrac{%d}{2\times%s}=%s$ Hz。可形成駐波的頻率是 %s Hz 的整數倍：90 Hz $=3f_1$、120 Hz $=4f_1$ 都可以；45 Hz $=1.5f_1$ 不可以。' % (v, g(Ls), g(f1), g(f1)),
    r'Lowest frequency $f_1=\dfrac{v}{2L}=\dfrac{%d}{2\times%s}=%s$ Hz. Possible frequencies are whole-number multiples of %s Hz: 90 Hz $=3f_1$ and 120 Hz $=4f_1$ work; 45 Hz $=1.5f_1$ does not.' % (v, g(Ls), g(f1), g(f1))))
assert f1 == 30

# M21 難：波節至第 3 個波腹
XY = 50
lam = XY / 1.25
Q.append(mc(3,
    r'一條長繩上形成駐波。X 是一個波節，Y 是由 X 起向右數的第 3 個波腹，XY $=$ %d cm。繩上的波的波長是多少？' % XY,
    r'A stationary wave is formed on a long rope. X is a node and Y is the 3rd antinode counting from X towards the right. XY $=$ %d cm. What is the wavelength of the waves on the rope?' % XY,
    sf(lam, 2) + ' cm', [sf(XY / 1.5, 3) + ' cm', sf(XY / 2.5, 2) + ' cm', sf(XY, 2) + ' cm'], 'B',
    r'由波節到第 1 個波腹是 $\dfrac{\lambda}{4}$，之後每多一個波腹加 $\dfrac{\lambda}{2}$：XY $=\dfrac{\lambda}{4}+2\times\dfrac{\lambda}{2}=\dfrac{5\lambda}{4}=%d$ cm，$\lambda=%s$ cm。A：當作 $\dfrac{3\lambda}{2}$；C：當作 $\dfrac{5\lambda}{2}$（以為波節至波腹相距 $\dfrac{\lambda}{2}$）；D：當作 $\lambda$。' % (XY, sf(lam, 2)),
    r'From a node to the 1st antinode is $\dfrac{\lambda}{4}$; each further antinode adds $\dfrac{\lambda}{2}$: XY $=\dfrac{\lambda}{4}+2\times\dfrac{\lambda}{2}=\dfrac{5\lambda}{4}=%d$ cm, $\lambda=%s$ cm. A: taken as $\dfrac{3\lambda}{2}$; C: taken as $\dfrac{5\lambda}{2}$ (node-to-antinode wrongly taken as $\dfrac{\lambda}{2}$); D: taken as $\lambda$.' % (XY, sf(lam, 2))))

# M22 易：頻率加倍
Q.append(mc(1,
    r'一條弦線上形成駐波。若弦線上的波速不變，而振動器的頻率加倍，弦線上再次形成駐波，相鄰兩個波節的距離會怎樣？',
    r'A stationary wave is formed on a string. If the wave speed on the string is unchanged and the frequency of the vibrator is doubled, a stationary wave is formed again. How does the distance between adjacent nodes change?',
    tc('減至原來的一半', 'It becomes half'),
    [tc('加倍', 'It is doubled'), tc('不變', 'It is unchanged'), tc('減至原來的四分之一', 'It becomes one quarter')], 'A',
    r'$\lambda=\dfrac{v}{f}$：$v$ 不變，$f$ 加倍，$\lambda$ 減半；相鄰波節相距 $\dfrac{\lambda}{2}$，所以也減半。B：把 $\lambda$ 與 $f$ 的關係倒轉；C：誤以為波節位置由弦長決定而不變；D：誤以為 $\lambda\propto\dfrac{1}{f^2}$。',
    r'$\lambda=\dfrac{v}{f}$: with $v$ unchanged and $f$ doubled, $\lambda$ is halved; adjacent nodes are $\dfrac{\lambda}{2}$ apart, so this is also halved. B: relation between $\lambda$ and $f$ inverted; C: node positions wrongly thought fixed by the string length; D: $\lambda\propto\dfrac{1}{f^2}$ wrongly assumed.'))

# M23 難：重物增加，速率比
n1, n2 = 4, 3
Q.append(mc(3,
    VP + r'振動器的頻率保持不變，弦線上形成有 %d 個波腹的駐波。把重物的重量增加（重物愈重，弦線上的波速愈大），直至弦線上下一次形成駐波，此時駐波有 %d 個波腹。新的波速與原來波速之比是多少？' % (n1, n2),
    VPe + r'The frequency of the vibrator is kept constant and a stationary wave with %d antinodes is formed. The weight is increased (the heavier the weight, the larger the wave speed) until a stationary wave is formed again, now with %d antinodes. What is the ratio of the new wave speed to the original wave speed?' % (n1, n2),
    r'$\dfrac{4}{3}$', [r'$\dfrac{3}{4}$', r'$\dfrac{16}{9}$', r'$\dfrac{9}{16}$'], 'D',
    r'弦長 $L=n\times\dfrac{\lambda}{2}$ 不變：$4\times\dfrac{\lambda_1}{2}=3\times\dfrac{\lambda_2}{2}$，$\dfrac{\lambda_2}{\lambda_1}=\dfrac{4}{3}$。$f$ 不變，$v=f\lambda$，所以 $\dfrac{v_2}{v_1}=\dfrac{4}{3}$。A：比例倒轉（與重物愈重波速愈大不符）；B、C：誤以為波速與波腹數目的平方有關。' ,
    r'The length $L=n\times\dfrac{\lambda}{2}$ is unchanged: $4\times\dfrac{\lambda_1}{2}=3\times\dfrac{\lambda_2}{2}$, so $\dfrac{\lambda_2}{\lambda_1}=\dfrac{4}{3}$. With $f$ unchanged and $v=f\lambda$, $\dfrac{v_2}{v_1}=\dfrac{4}{3}$. A: ratio inverted (contradicts a larger speed with a heavier weight); B, C: speed wrongly related to the square of the number of antinodes.',
    **figs(swave, 4, 'vp')))

# M24 中：下一個較高頻率
Ls, n, f = 0.84, 3, 125
fn = f * (n + 1) / n
Q.append(mc(2,
    r'一條長 %s m 的弦線兩端固定。振動器以 %d Hz 振動時，弦線上形成有 %d 個波腹的駐波。把頻率逐漸調高，下一次形成駐波時，頻率是多少？（波速不變）' % (g(Ls), f, n),
    r'A string of length %s m is fixed at both ends. When the vibrator vibrates at %d Hz, a stationary wave with %d antinodes is formed. The frequency is gradually increased. At what frequency is the next stationary wave formed? (The wave speed is unchanged.)' % (g(Ls), f, n),
    sf(fn, 3) + ' Hz', [sf(2 * f, 3) + ' Hz', sf(f * (n + 2) / n, 3) + ' Hz', sf(f + f / (n + 1), 3) + ' Hz'], 'A',
    r'最低頻率 $f_1=\dfrac{%d}{%d}=%s$ Hz；下一個駐波有 %d 個波腹，頻率 $=%d\times%s=%s$ Hz。B：誤以為下一個頻率是原來的 2 倍；C：跳過了 %d 個波腹的情況；D：錯把 $f_1$ 當作 $\dfrac{%d}{%d}$。' % (f, n, sf(f / n, 3), n + 1, n + 1, sf(f / n, 3), sf(fn, 3), n + 1, f, n + 1),
    r'Lowest frequency $f_1=\dfrac{%d}{%d}=%s$ Hz; the next pattern has %d antinodes, at $%d\times%s=%s$ Hz. B: next frequency wrongly taken as double; C: the %d-antinode pattern skipped; D: $f_1$ wrongly taken as $\dfrac{%d}{%d}$.' % (f, n, sf(f / n, 3), n + 1, n + 1, sf(f / n, 3), sf(fn, 3), n + 1, f, n + 1)))

# M25 易：一段駐波求波速
Ls, f = 0.60, 220
v = 2 * Ls * f
Q.append(mc(1,
    r'一條弦線兩端固定，兩端之間長 %s m。弦線以最低的可能頻率 %d Hz 振動，形成只有一個波腹的駐波。弦線上的波速是多少？' % (sf(Ls, 2), f),
    r'A string is fixed at both ends, %s m apart. It vibrates at its lowest possible frequency of %d Hz, forming a stationary wave with only one antinode. What is the speed of the waves on the string?' % (sf(Ls, 2), f),
    sf(v, 3) + r' m s$^{-1}$', [sf(Ls * f, 3) + r' m s$^{-1}$', sf(4 * Ls * f, 3) + r' m s$^{-1}$', sf(f / Ls, 3) + r' m s$^{-1}$'], 'B',
    r'一個波腹：$L=\dfrac{\lambda}{2}$，$\lambda=%s$ m；$v=f\lambda=%d\times%s=%s$ m s$^{-1}$。A：以弦長作波長；C：把弦長當作 $\dfrac{\lambda}{4}$；D：錯用 $v=\dfrac{f}{L}$。' % (sf(2 * Ls, 2), f, sf(2 * Ls, 2), sf(v, 3)),
    r'One antinode: $L=\dfrac{\lambda}{2}$, $\lambda=%s$ m; $v=f\lambda=%d\times%s=%s$ m s$^{-1}$. A: length used as the wavelength; C: length taken as $\dfrac{\lambda}{4}$; D: $v=\dfrac{f}{L}$ wrongly used.' % (sf(2 * Ls, 2), f, sf(2 * Ls, 2), sf(v, 3))))

# M26 易：7 個波節
Ls, nn = 1.5, 7
lam = 2 * Ls / (nn - 1)
Q.append(mc(1,
    r'一條長 %s m、兩端固定的弦線上形成駐波，弦線上共有 %d 個波節（包括兩端）。弦線上的波的波長是多少？' % (g(Ls), nn),
    r'A stationary wave is formed on a string of length %s m fixed at both ends. There are %d nodes on the string (including both ends). What is the wavelength of the waves?' % (g(Ls), nn),
    sf(lam, 2) + ' m', [sf(2 * Ls / nn, 2) + ' m', sf(Ls / (nn - 1), 2) + ' m', sf(2 * Ls / (nn - 2), 2) + ' m'], 'D',
    r'%d 個波節之間有 %d 段：$%d\times\dfrac{\lambda}{2}=%s$，$\lambda=%s$ m。A：以為有 %d 段；B：求得的是 $\dfrac{\lambda}{2}$；C：以為有 %d 段。' % (nn, nn - 1, nn - 1, g(Ls), sf(lam, 2), nn, nn - 2),
    r'%d nodes enclose %d segments: $%d\times\dfrac{\lambda}{2}=%s$, $\lambda=%s$ m. A: %d segments assumed; B: this is $\dfrac{\lambda}{2}$; C: %d segments assumed.' % (nn, nn - 1, nn - 1, g(Ls), sf(lam, 2), nn, nn - 2)))

# M27 中：兩條弦線
Q.append(mc(2,
    r'弦線 X 和弦線 Y 都是兩端固定，Y 的長度是 X 的 1.5 倍。兩條弦線上的波速相同。兩條弦線由同一個振動器以相同頻率帶動，X 上形成有 2 個波腹的駐波，Y 上也形成駐波。Y 上的駐波有多少個波腹？',
    r'Strings X and Y are both fixed at both ends, and Y is 1.5 times as long as X. The wave speeds on the two strings are the same. Both are driven by the same vibrator at the same frequency. A stationary wave with 2 antinodes is formed on X, and a stationary wave is also formed on Y. How many antinodes does the stationary wave on Y have?',
    '3', ['1', '2', '4'], 'C',
    r'頻率及波速相同，波長相同，每段長 $\dfrac{\lambda}{2}$ 相同。X：$L_X=2\times\dfrac{\lambda}{2}$；Y：$L_Y=1.5L_X=3\times\dfrac{\lambda}{2}$，所以有 3 個波腹。A：誤以為較長的弦段數較少；B：誤以為段數不變；D：計算錯誤。',
    r'Same frequency and speed give the same wavelength, so each segment has the same length $\dfrac{\lambda}{2}$. X: $L_X=2\times\dfrac{\lambda}{2}$; Y: $L_Y=1.5L_X=3\times\dfrac{\lambda}{2}$, so 3 antinodes. A: a longer string wrongly thought to have fewer segments; B: number assumed unchanged; D: calculation error.'))

# M28 難：可移動支點，哪些長度
f, v = 50, 45
lam = v / f
Q.append(mc(3,
    r'一條弦線的一端繫着頻率為 %d Hz 的振動器，弦線跨過一個可移動的支撐，再跨過滑輪由重物拉緊。弦線上的波速為 %d m s$^{-1}$。振動器與支撐之間的弦線長度 $L$ 是下列哪些數值時，這段弦線上會形成駐波？\\(1) 0.90 m\\(2) 1.20 m\\(3) 1.35 m' % (f, v),
    r'One end of a string is attached to a vibrator of frequency %d Hz. The string passes over a movable support and then over a pulley, kept taut by a weight. The wave speed on the string is %d m s$^{-1}$. For which of the following lengths $L$ between the vibrator and the support will a stationary wave be formed on this part of the string?\\(1) 0.90 m\\(2) 1.20 m\\(3) 1.35 m' % (f, v),
    st('13'), [st('1'), st('3'), st('123')], 'B',
    r'$\lambda=\dfrac{v}{f}=\dfrac{%d}{%d}=%s$ m，$\dfrac{\lambda}{2}=%s$ m。$L$ 必須是 %s m 的整數倍：0.90 m（2 段）及 1.35 m（3 段）可以；1.20 m $\div$ %s $=%s$，不是整數，不可以。' % (v, f, sf(lam, 2), sf(lam / 2, 2), sf(lam / 2, 2), sf(lam / 2, 2), sf(1.2 / (lam / 2), 3)),
    r'$\lambda=\dfrac{v}{f}=\dfrac{%d}{%d}=%s$ m and $\dfrac{\lambda}{2}=%s$ m. $L$ must be a whole-number multiple of %s m: 0.90 m (2 segments) and 1.35 m (3 segments) work; 1.20 m $\div$ %s $=%s$ is not a whole number.' % (v, f, sf(lam, 2), sf(lam / 2, 2), sf(lam / 2, 2), sf(lam / 2, 2), sf(1.2 / (lam / 2), 3))))

# M29 中：兩列波疊加：振幅及節距
a0, f, lam = 1.5, 40, 0.60
Q.append(mc(2,
    r'兩列相同的行進波沿一條繩向相反方向傳播，形成駐波。每列波的振幅為 %s cm，頻率為 %d Hz，波長為 %s m。駐波波腹的振幅及相鄰波節的距離分別是多少？' % (g(a0), f, sf(lam, 2)),
    r'Two identical travelling waves move in opposite directions along a rope and form a stationary wave. Each wave has an amplitude of %s cm, a frequency of %d Hz and a wavelength of %s m. What are the amplitude at an antinode and the distance between adjacent nodes?' % (g(a0), f, sf(lam, 2)),
    tc('3.0 cm，0.30 m', '3.0 cm, 0.30 m'),
    [tc('1.5 cm，0.30 m', '1.5 cm, 0.30 m'), tc('3.0 cm，0.60 m', '3.0 cm, 0.60 m'), tc('1.5 cm，0.60 m', '1.5 cm, 0.60 m')], 'A',
    r'在波腹，兩列波任何時刻都同相，振幅相加：$2\times%s=%s$ cm。相鄰波節相距 $\dfrac{\lambda}{2}=%s$ m。B、D：誤以為波腹振幅等於每列波的振幅；C、D：把波長當作相鄰波節的距離。' % (g(a0), sf(2 * a0, 2), sf(lam / 2, 2)),
    r'At an antinode the two waves are always in phase, so the amplitudes add: $2\times%s=%s$ cm. Adjacent nodes are $\dfrac{\lambda}{2}=%s$ m apart. B, D: antinode amplitude wrongly taken as that of one wave; C, D: wavelength taken as the node spacing.' % (g(a0), sf(2 * a0, 2), sf(lam / 2, 2))))

# M30 中：頻率調低後的下一個駐波
Ls, n, f = 1.0, 3, 150
Q.append(mc(2,
    VW + r'振動器的頻率為 %d Hz 時，弦線上形成如下圖所示的駐波。把頻率由 %d Hz 逐漸調低，弦線下一次形成駐波時，頻率及波腹數目是多少？（波速不變）' % (f, f),
    VWe + r'When the frequency of the vibrator is %d Hz, the stationary wave shown below is formed. The frequency is gradually decreased from %d Hz. What are the frequency and the number of antinodes when the next stationary wave is formed? (The wave speed is unchanged.)' % (f, f),
    tc('100 Hz，2 個波腹', '100 Hz, 2 antinodes'),
    [tc('75 Hz，2 個波腹', '75 Hz, 2 antinodes'), tc('50 Hz，1 個波腹', '50 Hz, 1 antinode'), tc('100 Hz，4 個波腹', '100 Hz, 4 antinodes')], 'A',
    r'3 個波腹時 $f=3f_1=150$ Hz，$f_1=50$ Hz。調低頻率時，下一個駐波有 2 個波腹，$f=2\times50=100$ Hz。B：誤以為頻率減半；C：跳過了 2 個波腹的情況；D：頻率降低，波長增大，波腹數目應減少而非增加。',
    r'With 3 antinodes, $f=3f_1=150$ Hz, so $f_1=50$ Hz. On decreasing the frequency, the next pattern has 2 antinodes at $2\times50=100$ Hz. B: frequency wrongly halved; C: the 2-antinode pattern skipped; D: a lower frequency gives a longer wavelength, so fewer, not more, antinodes.',
    **figs(swave, 3, 'vw', ftxt='150 Hz')))

# M31 難：f 與 1.25f
Q.append(mc(3,
    r'一條兩端固定的弦線，在頻率 $f$ 及 $1.25f$ 時都能形成駐波，而兩者之間的頻率都不能形成駐波。在頻率 $f$ 時，駐波有多少個波腹？',
    r'A string fixed at both ends forms stationary waves at frequencies $f$ and $1.25f$, and at no frequency in between. How many antinodes does the stationary wave at frequency $f$ have?',
    '4', ['3', '5', '8'], 'B',
    r'設頻率 $f$ 時有 $n$ 個波腹，則 $f=nf_1$，下一個是 $(n+1)f_1$。$\dfrac{n+1}{n}=1.25$，$n=4$。C：5 是 $1.25f$ 時的波腹數目；A、D：計算錯誤。',
    r'Let there be $n$ antinodes at $f$, so $f=nf_1$ and the next frequency is $(n+1)f_1$. $\dfrac{n+1}{n}=1.25$ gives $n=4$. C: 5 is the number at $1.25f$; A, D: calculation errors.'))

# M32 難：數駐波圖樣
Ls, v, fa, fb = 1.5, 36, 20, 70
f1 = v / (2 * Ls)
cnt = [k for k in range(1, 20) if fa <= k * f1 <= fb]
Q.append(mc(3,
    VP + r'振動器與滑輪之間的弦線長 %s m，弦線上的波速為 %d m s$^{-1}$。把振動器的頻率由 %d Hz 逐漸調高至 %d Hz，期間弦線上共出現多少個不同的駐波圖樣？' % (g(Ls), v, fa, fb),
    VPe + r'The string between the vibrator and the pulley is %s m long and the wave speed on it is %d m s$^{-1}$. The frequency of the vibrator is gradually increased from %d Hz to %d Hz. How many different stationary wave patterns appear during this process?' % (g(Ls), v, fa, fb),
    str(len(cnt)), [str(len(cnt) + 1), str(len(cnt) - 1), str(len(cnt) + 2)], 'D',
    r'$f_1=\dfrac{v}{2L}=\dfrac{%d}{2\times%s}=%s$ Hz。在 %d Hz 至 %d Hz 之間的整數倍有 %s Hz，共 %d 個（%d 至 %d 個波腹）。A：把 %s Hz（$f_1$）也計算在內；B、C：數錯。' % (v, g(Ls), g(f1), fa, fb, '、'.join(g(k * f1) for k in cnt), len(cnt), cnt[0], cnt[-1], g(f1)),
    r'$f_1=\dfrac{v}{2L}=\dfrac{%d}{2\times%s}=%s$ Hz. The multiples between %d Hz and %d Hz are %s Hz: %d patterns (%d to %d antinodes). A: %s Hz ($f_1$) wrongly included; B, C: miscounted.' % (v, g(Ls), g(f1), fa, fb, ', '.join(g(k * f1) for k in cnt), len(cnt), cnt[0], cnt[-1], g(f1))))
assert len(cnt) == 4

# M33 難：兩個節距，頻率差
Ls, d1, d2, df = 1.2, 0.24, 0.30, 40
n1, n2 = Ls / d1, Ls / d2
f1 = df / (n1 - n2)
v = 2 * Ls * f1
Q.append(mc(3,
    r'一條長 %s m、兩端固定的弦線上，可以形成兩個駐波圖樣：一個的相鄰波節相距 %s m，另一個的相鄰波節相距 %s m。兩個圖樣的頻率相差 %d Hz。弦線上的波速是多少？' % (g(Ls), g(d1), g(d2), df),
    r'Two stationary wave patterns can be formed on a string of length %s m fixed at both ends: one with adjacent nodes %s m apart and the other with adjacent nodes %s m apart. Their frequencies differ by %d Hz. What is the speed of the waves on the string?' % (g(Ls), g(d1), g(d2), df),
    sf(v, 2) + r' m s$^{-1}$', [sf(v / 2, 2) + r' m s$^{-1}$', sf(2 * v, 3) + r' m s$^{-1}$', sf(df * (d2 - d1) * 2, 2) + r' m s$^{-1}$'], 'A',
    r'段數：$\dfrac{%s}{%s}=%d$ 及 $\dfrac{%s}{%s}=%d$，兩者相差 1 段，所以頻率差就是最低頻率 $f_1=%d$ Hz。$v=f_1\times2L=%d\times%s=%s$ m s$^{-1}$。B：以弦長作 $f_1$ 時的波長；C：以 $4L$ 作波長；D：錯用波長差乘以頻率差。' % (g(Ls), g(d1), n1, g(Ls), g(d2), n2, f1, f1, g(2 * Ls), sf(v, 2)),
    r'Numbers of segments: $\dfrac{%s}{%s}=%d$ and $\dfrac{%s}{%s}=%d$, differing by 1, so the frequency difference is the lowest frequency $f_1=%d$ Hz. $v=f_1\times2L=%d\times%s=%s$ m s$^{-1}$. B: string length used as the wavelength at $f_1$; C: $4L$ used as the wavelength; D: wavelength difference wrongly multiplied by the frequency difference.' % (g(Ls), g(d1), n1, g(Ls), g(d2), n2, f1, f1, g(2 * Ls), sf(v, 2))))

# =====================================================================
# 駐波的粒子運動：MC（17）
# =====================================================================
T = 'sparticle'

# P1 易：每秒經過平衡位置次數
f = 75
Q.append(mc(1,
    r'一條弦線上形成駐波，振動器的頻率為 %d Hz。弦線上一個位於波腹的粒子，每秒經過平衡位置多少次？' % f,
    r'A stationary wave is formed on a string and the frequency of the vibrator is %d Hz. How many times per second does a particle at an antinode pass through its equilibrium position?' % f,
    str(2 * f), [str(f), sf(f / 2, 3), str(4 * f)], 'C',
    r'駐波中各粒子以振動器的頻率振動，每秒振動 %d 次；每次完整振動經過平衡位置 2 次，所以每秒 $2\times%d=%d$ 次。A：只數了振動次數；B：除以 2；D：乘以 4。' % (f, f, 2 * f),
    r'Particles in a stationary wave vibrate at the vibrator frequency, i.e. %d oscillations per second. Each complete oscillation passes the equilibrium position twice, so $2\times%d=%d$ times per second. A: only the number of oscillations counted; B: divided by 2; D: multiplied by 4.' % (f, f, 2 * f)))

# P2 易：同一段粒子的相位
Q.append(mc(1,
    r'在駐波中，位於兩個相鄰波節之間的各個粒子，它們的振動有甚麼相位關係？',
    r'In a stationary wave, what is the phase relationship between the particles located between two adjacent nodes?',
    tc('全部同相', 'All in phase'),
    [tc('全部反相', 'All in antiphase'), tc('相位隨位置逐漸改變，與行進波一樣', 'The phase changes gradually with position, as in a travelling wave'),
     tc('靠近波腹的同相，靠近波節的反相', 'Those near the antinode are in phase; those near the nodes are in antiphase')], 'D',
    r'兩個相鄰波節之間的粒子同時向上、同時向下，同時到達最大位移，所以全部同相（只是振幅不同）。相位隨位置逐漸改變是行進波的特徵（B 錯）。相鄰兩段之間的粒子才是反相。',
    r'Particles between two adjacent nodes move up together and down together and reach maximum displacement at the same time, so they are all in phase (only their amplitudes differ). A gradual change of phase with position is a feature of travelling waves (B is wrong). Particles in adjacent segments are in antiphase.'))

# P3 易：判斷（波節）
Q.append(mc(1,
    r'下列有關駐波的敘述，哪些正確？\\(1) 位於波節的粒子任何時刻都靜止不動。\\(2) 同一個波節兩旁的粒子反相振動。\\(3) 位於波節的粒子振幅最大。',
    r'Which of the following statements about a stationary wave are correct?\\(1) A particle at a node is at rest at all times.\\(2) Particles on the two sides of the same node vibrate in antiphase.\\(3) A particle at a node has the largest amplitude.',
    st('12'), [st('1'), st('13'), st('23')], 'C',
    r'(1) 正確：波節的振幅為零。(2) 正確：波節兩旁屬於相鄰的兩段，相鄰兩段的粒子反相。(3) 錯：振幅最大的是波腹，波節的振幅為零。',
    r'(1) Correct: the amplitude at a node is zero. (2) Correct: the two sides of a node belong to adjacent segments, which vibrate in antiphase. (3) Wrong: the antinodes have the largest amplitude; the amplitude at a node is zero.'))

# P4 易：能量傳遞比較
Q.append(mc(1,
    r'下列哪一項正確比較行進波與駐波？',
    r'Which of the following correctly compares a travelling wave with a stationary wave?',
    tc('行進波：把能量沿傳播方向傳遞；駐波：不把能量沿波傳遞', 'Travelling wave: transfers energy along its direction of travel; stationary wave: does not transfer energy along the wave'),
    [tc('行進波：不把能量沿波傳遞；駐波：把能量沿波傳遞', 'Travelling wave: does not transfer energy along the wave; stationary wave: transfers energy along the wave'),
     tc('兩者都不把能量沿波傳遞', 'Neither transfers energy along the wave'),
     tc('兩者都把能量沿波傳遞', 'Both transfer energy along the wave')], 'D',
    r'行進波把能量由波源沿傳播方向傳遞出去。駐波的波形不前進，波節不振動，能量不能越過波節，所以能量只在各段內儲存及轉換，不沿波傳遞。',
    r'A travelling wave carries energy from the source along its direction of travel. In a stationary wave the waveform does not advance and the nodes do not move, so energy cannot pass the nodes; it is stored and converted within each segment and not transferred along the wave.'))

# P5 易：三個周期移動的距離
A0, nT = 2.5, 3
Q.append(mc(1,
    r'一條弦線上形成駐波，波腹粒子的振幅為 %s cm。在 %d 個周期內，一個波腹粒子共移動了多少距離？' % (g(A0), nT),
    r'A stationary wave is formed on a string and the amplitude at an antinode is %s cm. What is the total distance travelled by a particle at an antinode in %d periods?' % (g(A0), nT),
    sf(4 * A0 * nT, 2) + ' cm', [sf(2 * A0 * nT, 2) + ' cm', sf(A0 * nT, 2) + ' cm', '0'], 'A',
    r'一個周期內粒子由平衡位置→最高點→平衡位置→最低點→平衡位置，移動 $4A=%s$ cm；%d 個周期移動 $%d\times%s=%s$ cm。B：一個周期只算 $2A$；C：一個周期只算 $A$；D：把「位移」與「距離」混淆（%d 個周期後位移為零）。' % (g(4 * A0), nT, nT, g(4 * A0), sf(4 * A0 * nT, 2), nT),
    r'In one period the particle moves equilibrium → top → equilibrium → bottom → equilibrium, a distance of $4A=%s$ cm; in %d periods $%d\times%s=%s$ cm. B: only $2A$ per period; C: only $A$ per period; D: displacement confused with distance (the displacement is zero after %d periods).' % (g(4 * A0), nT, nT, g(4 * A0), sf(4 * A0 * nT, 2), nT)))

# P6 易：圖中哪兩粒子同相
Q.append(mc(1,
    r'一條兩端固定的弦線上形成駐波。下圖顯示弦線上所有粒子都處於最大位移的一刻，虛線顯示弦線的另一個極端位置。P、Q 和 R 是弦線上的粒子。哪兩個粒子同相振動？',
    r'A stationary wave is formed on a string fixed at both ends. The figure shows the instant when all particles are at maximum displacement; the dashed line shows the other extreme position. P, Q and R are particles on the string. Which two particles vibrate in phase?',
    tc('P 和 R', 'P and R'), [tc('P 和 Q', 'P and Q'), tc('Q 和 R', 'Q and R'), tc('三個粒子都不同相', 'No two of them are in phase')], 'C',
    r'P 在第 1 段、Q 在第 2 段、R 在第 3 段。相鄰兩段反相，所以 P 與 Q 反相、Q 與 R 反相，而 P 與 R 相隔兩段，同相。圖中 P 和 R 同在平衡位置上方（最大位移），Q 在下方。',
    r'P is in segment 1, Q in segment 2 and R in segment 3. Adjacent segments are in antiphase, so P and Q are in antiphase and so are Q and R, while P and R, two segments apart, are in phase. In the figure P and R are both above the equilibrium position (maximum displacement) and Q is below.',
    **figs(swave, 3, 'ww', pts=[(0.35, 'P'), (1.6, 'Q'), (2.5, 'R')])))

# P7 中：第一次成直線的時間
f = 20
Tp = 1 / f
Q.append(mc(2,
    r'一條弦線上形成頻率為 %d Hz 的駐波。在 $t=0$ 時，弦線上所有粒子都處於最大位移。弦線在甚麼時候第一次成一直線？' % f,
    r'A stationary wave of frequency %d Hz is formed on a string. At $t=0$, all particles on the string are at maximum displacement. When does the string first become a straight line?' % f,
    sf(Tp / 4 * 1e3, 3) + ' ms', [sf(Tp / 2 * 1e3, 2) + ' ms', sf(Tp * 1e3, 2) + ' ms', sf(Tp / 8 * 1e3, 3) + ' ms'], 'B',
    r'周期 $T=\dfrac{1}{%d}=%s$ s。粒子由最大位移回到平衡位置需時 $\dfrac{T}{4}=%s$ s $=%s$ ms，此時所有粒子同時在平衡位置，弦線成一直線。A：$\dfrac{T}{2}$ 時弦線在另一個極端位置；C：$T$ 時回到原來位置；D：$\dfrac{T}{8}$ 時粒子仍未到達平衡位置。' % (f, g(Tp), g(Tp / 4), sf(Tp / 4 * 1e3, 3)),
    r'Period $T=\dfrac{1}{%d}=%s$ s. A particle takes $\dfrac{T}{4}=%s$ s $=%s$ ms to go from maximum displacement to equilibrium; then all particles are at equilibrium together and the string is straight. A: at $\dfrac{T}{2}$ the string is at the other extreme; C: at $T$ it is back at the starting position; D: at $\dfrac{T}{8}$ the particles have not yet reached equilibrium.' % (f, g(Tp), g(Tp / 4), sf(Tp / 4 * 1e3, 3))))

# P8 中：位移–時間線圖（第 2 段的粒子）
fns = [lambda x: math.cos(2 * math.pi * x), lambda x: math.sin(2 * math.pi * x),
       lambda x: -math.cos(2 * math.pi * x), lambda x: -math.sin(2 * math.pi * x)]
Q.append(mc(2,
    r'一條兩端固定的弦線上形成周期為 $T$ 的駐波。圖 1 顯示弦線在 $t=0$ 時的形狀（實線），此時所有粒子都處於最大位移；虛線顯示弦線的另一個極端位置。Q 是第 2 段中的粒子。取向上的位移為正，圖 2 中哪一幅線圖顯示由 $t=0$ 起 Q 的位移隨時間的變化？',
    r'A stationary wave of period $T$ is formed on a string fixed at both ends. Figure 1 shows the shape of the string at $t=0$ (solid line), when all particles are at maximum displacement; the dashed line shows the other extreme position. Q is a particle in the 2nd segment. Taking upward displacement as positive, which graph in Figure 2 shows how the displacement of Q varies with time from $t=0$?',
    tc('C', 'C'), [tc('A', 'A'), tc('B', 'B'), tc('D', 'D')], 'C',
    r'在 $t=0$ 時，Q 位於平衡位置下方的最大位移（負的最大值），之後向上移動，$\dfrac{T}{4}$ 時經過平衡位置，$\dfrac{T}{2}$ 時到達正的最大位移。所以線圖由負的最大值開始，即 C。A 由正的最大值開始（第 1、3 段的粒子）；B、D 由零開始，表示 $t=0$ 時粒子在平衡位置，與圖不符。',
    r'At $t=0$, Q is at maximum displacement below equilibrium (negative maximum). It then moves up, passes equilibrium at $\dfrac{T}{4}$ and reaches the positive maximum at $\dfrac{T}{2}$. So the graph starts at the negative maximum: C. A starts at the positive maximum (particles in segments 1 and 3); B and D start at zero, meaning the particle is at equilibrium at $t=0$, which does not match the figure.',
    fig_zh=swave('zh', 3, 'ww', pts=[(1.5, 'Q')]), fig_en=swave('en', 3, 'ww', pts=[(1.5, 'Q')]),
))
# 第二幅圖放在選項題的 fig 後面：以 parts 形式不適用，改為把兩幅圖合併
_f1z, _f1e = Q[-1]['fig_zh'], Q[-1]['fig_en']
_f2z, _f2e = dtpanels('zh', fns), dtpanels('en', fns)


def _combine(a, b, ca, cb):
    """把兩幅 tikzpicture 上下合併（同一 tikzpicture 內用 scope）。"""
    ia = a[len(PIC):-len(END)]
    ib = b[len(PIC):-len(END)]
    return (PIC + r'\begin{scope}' + ia + r'\node[font=\footnotesize] at (4,-2.1) {%s};' % ca + r'\end{scope}'
            + r'\begin{scope}[shift={(0.6,-3.8)}]' + ib + r'\node[font=\footnotesize] at (4.0,-3.9) {%s};' % cb + r'\end{scope}' + END)


Q[-1]['fig_zh'] = _combine(_f1z, _f2z, '圖 1', '圖 2')
Q[-1]['fig_en'] = _combine(_f1e, _f2e, 'Figure 1', 'Figure 2')

# P9 中：某一刻的運動方向
Q.append(mc(2,
    r'下圖顯示一條兩端固定的弦線上的駐波在某一刻的形狀（實線），灰色虛線顯示弦線振動的範圍。在這一刻，粒子 P 正向上運動。粒子 Q 和 R 在這一刻的運動方向是怎樣的？',
    r'The figure shows the shape (solid line) of a stationary wave on a string fixed at both ends at a certain instant; the grey dashed lines show the range of vibration. At this instant particle P is moving upwards. What are the directions of motion of particles Q and R at this instant?',
    tc('Q 向上，R 向下', 'Q upwards, R downwards'),
    [tc('Q 向下，R 向上', 'Q downwards, R upwards'), tc('Q 和 R 都向上', 'Q and R both upwards'), tc('Q 和 R 都向下', 'Q and R both downwards')], 'D',
    r'P 和 Q 在同一段（第 1 段），同相，所以 Q 也向上。R 在相鄰的第 2 段，與 P 反相，所以 R 向下。不要用行進波「前面的粒子帶動後面的粒子」的方法判斷駐波粒子的運動。',
    r'P and Q are in the same (1st) segment and are in phase, so Q also moves up. R is in the adjacent (2nd) segment, in antiphase with P, so R moves down. Do not use the travelling-wave method of following the neighbouring particle for stationary waves.',
    **figs(swave, 2, 'ww', c=0.55, pts=[(0.25, 'P'), (0.7, 'Q'), (1.45, 'R')])))
Q[-1]['answer'] = 'A'
Q[-1]['opts_zh'] = ['Q 向上，R 向下', 'Q 向下，R 向上', 'Q 和 R 都向上', 'Q 和 R 都向下']
Q[-1]['opts_en'] = ['Q upwards, R downwards', 'Q downwards, R upwards', 'Q and R both upwards', 'Q and R both downwards']
CHECK[-2:] = [(Q[-1]['opts_zh'], 'Q 向上，R 向下', 'A'), (Q[-1]['opts_en'], 'Q upwards, R downwards', 'A')]

# P10 中：最大位移一刻判斷
Q.append(mc(2,
    r'一條弦線上形成駐波。在某一刻，弦線上所有粒子都處於最大位移。下列哪些有關這一刻的敘述正確？\\(1) 弦線上所有粒子都瞬時靜止。\\(2) 弦線上所有粒子都沒有動能。\\(3) 位於波節的粒子在平衡位置。',
    r'A stationary wave is formed on a string. At a certain instant, all particles on the string are at maximum displacement. Which of the following statements about this instant are correct?\\(1) All particles on the string are momentarily at rest.\\(2) No particle on the string has kinetic energy.\\(3) The particles at the nodes are at their equilibrium positions.',
    st('123'), [st('1'), st('13'), st('23')], 'D',
    r'(1)、(2) 正確：所有粒子同時到達最大位移，此刻速率都是零，沒有動能（能量全是彈性勢能）。(3) 正確：波節的粒子永遠在平衡位置。',
    r'(1), (2) Correct: all particles reach maximum displacement together, so they all have zero speed and no kinetic energy at this instant (all the energy is elastic potential energy). (3) Correct: particles at nodes always stay at their equilibrium positions.'))

# P11 中：比較行進波與駐波（判斷）
Q.append(mc(2,
    r'下列有關行進波和駐波的敘述，哪些正確？\\(1) 行進波上所有粒子的振幅相同。\\(2) 駐波上兩個相鄰波節之間的所有粒子振幅相同。\\(3) 兩種波的粒子都以波源的頻率振動。',
    r'Which of the following statements about travelling waves and stationary waves are correct?\\(1) All particles on a travelling wave have the same amplitude.\\(2) All particles between two adjacent nodes of a stationary wave have the same amplitude.\\(3) In both kinds of wave, the particles vibrate at the frequency of the source.',
    st('13'), [st('1'), st('12'), st('123')], 'B',
    r'(1) 正確（不計能量損失）。(2) 錯：駐波中振幅由波節的零增至波腹的最大值，同一段內各粒子振幅不同（但同相）。(3) 正確。',
    r'(1) Correct (ignoring energy loss). (2) Wrong: in a stationary wave the amplitude increases from zero at a node to a maximum at the antinode, so particles in the same segment have different amplitudes (though they are in phase). (3) Correct.'))

# P12 中：t = 1.25T 的形狀
Tp, t1 = 0.08, 0.10
Q.append(mc(2,
    r'一條弦線上形成周期為 %s s 的駐波。在 $t=0$ 時，弦線上所有粒子都處於最大位移。在 $t=%s$ s 時，弦線的形狀是怎樣的？' % (g(Tp), g(t1)),
    r'A stationary wave of period %s s is formed on a string. At $t=0$, all particles are at maximum displacement. What is the shape of the string at $t=%s$ s?' % (g(Tp), g(t1)),
    tc('成一直線', 'A straight line'),
    [tc('與 $t=0$ 時的形狀相同', 'The same as at $t=0$'), tc('與 $t=0$ 時的形狀上下倒轉', 'The shape at $t=0$ turned upside down'),
     tc('各粒子的位移是 $t=0$ 時的一半', 'Each displacement is half that at $t=0$')], 'C',
    r'$\dfrac{%s}{%s}=1.25$，即 $t=T+\dfrac{T}{4}$。經過一個周期回到 $t=0$ 時的形狀，再過 $\dfrac{T}{4}$ 所有粒子到達平衡位置，弦線成一直線。A：$t=T$ 時的形狀；B：$t=\dfrac{T}{2}$ 或 $\dfrac{3T}{2}$ 時的形狀；D：誤以為位移隨時間均勻減少。' % (g(t1), g(Tp)),
    r'$\dfrac{%s}{%s}=1.25$, i.e. $t=T+\dfrac{T}{4}$. After one period the string is back to its shape at $t=0$; a further $\dfrac{T}{4}$ brings all particles to equilibrium, so the string is straight. A: shape at $t=T$; B: shape at $t=\dfrac{T}{2}$ or $\dfrac{3T}{2}$; D: displacement wrongly assumed to decrease uniformly with time.' % (g(t1), g(Tp))))

# P13 中：半周期的平均速率
A0, f = 3.0, 25
v_av = 2 * A0 / 100 / (1 / f / 2)
Q.append(mc(2,
    r'一條弦線以 %d Hz 振動形成駐波，波腹粒子的振幅為 %s cm。一個波腹粒子由最高點移到最低點的平均速率是多少？' % (f, sf(A0, 2)),
    r'A string vibrates at %d Hz to form a stationary wave, and the amplitude at an antinode is %s cm. What is the average speed of a particle at an antinode as it moves from its highest point to its lowest point?' % (f, sf(A0, 2)),
    sf(v_av, 2) + r' m s$^{-1}$', [sf(v_av / 2, 2) + r' m s$^{-1}$', sf(v_av / 4, 3) + r' m s$^{-1}$', sf(v_av * 2, 2) + r' m s$^{-1}$'], 'D',
    r'最高點至最低點距離 $2A=%s$ cm $=%s$ m，需時半個周期 $\dfrac{1}{2\times%d}=%s$ s。平均速率 $=\dfrac{%s}{%s}=%s$ m s$^{-1}$。A：距離只用 $A$；B：用了一個周期；C：距離用 $4A$ 但時間用半周期。' % (g(2 * A0), g(2 * A0 / 100), f, g(1 / f / 2), g(2 * A0 / 100), g(1 / f / 2), sf(v_av, 2)),
    r'Highest to lowest point is $2A=%s$ cm $=%s$ m, taking half a period $\dfrac{1}{2\times%d}=%s$ s. Average speed $=\dfrac{%s}{%s}=%s$ m s$^{-1}$. A: only $A$ used as the distance; B: one full period used; C: $4A$ used as the distance with half a period.' % (g(2 * A0), g(2 * A0 / 100), f, g(1 / f / 2), g(2 * A0 / 100), g(1 / f / 2), sf(v_av, 2))))
Q[-1]['opts'] = [sf(v_av / 2, 2) + r' m s$^{-1}$', sf(v_av / 4, 3) + r' m s$^{-1}$', sf(v_av * 2, 2) + r' m s$^{-1}$', sf(v_av, 2) + r' m s$^{-1}$']
# 修正 why 中錯誤選項描述的對應（A：v/2、B：v/4、C：2v）
Q[-1]['why_zh'] = r'最高點至最低點距離 $2A=%s$ cm $=%s$ m，需時半個周期 $\dfrac{1}{2\times%d}=%s$ s。平均速率 $=\dfrac{%s}{%s}=%s$ m s$^{-1}$。A：距離只用 $A$；B：距離只用 $A$ 而時間用一個周期；C：距離用 $4A$ 但時間用半個周期。' % (g(2 * A0), g(2 * A0 / 100), f, g(1 / f / 2), g(2 * A0 / 100), g(1 / f / 2), sf(v_av, 2))
Q[-1]['why_en'] = r'Highest to lowest point is $2A=%s$ cm $=%s$ m, taking half a period $\dfrac{1}{2\times%d}=%s$ s. Average speed $=\dfrac{%s}{%s}=%s$ m s$^{-1}$. A: only $A$ used as the distance; B: distance $A$ with one full period; C: distance $4A$ with half a period.' % (g(2 * A0), g(2 * A0 / 100), f, g(1 / f / 2), g(2 * A0 / 100), g(1 / f / 2), sf(v_av, 2))
CHECK[-1] = (Q[-1]['opts'], sf(v_av, 2) + r' m s$^{-1}$', 'D')
assert sf(v_av, 2) == '3.0'

# P14 中：哪些粒子與 P 反相
Q.append(mc(2,
    VW + r'弦線上形成駐波。下圖顯示弦線上所有粒子都處於最大位移的一刻（實線），虛線顯示弦線的另一個極端位置。P、W、X、Y 和 Z 是弦線上的粒子。哪些粒子與 P 反相振動？',
    VWe + r'A stationary wave is formed. The figure shows the instant when all particles are at maximum displacement (solid line); the dashed line shows the other extreme position. P, W, X, Y and Z are particles on the string. Which particles vibrate in antiphase with P?',
    tc('只有 X 和 Z', 'X and Z only'),
    [tc('只有 W 和 Y', 'W and Y only'), tc('只有 X', 'X only'), tc('只有 W、X 和 Z', 'W, X and Z only')], 'C',
    r'P 和 W 在第 1 段；X 在第 2 段；Y 在第 3 段；Z 在第 4 段。相鄰兩段反相，所以第 2、4 段（X、Z）與 P 反相，第 1、3 段（W、Y）與 P 同相。A：把同相與反相倒轉；B：漏了 Z；D：W 與 P 在同一段，振幅雖不同但同相。',
    r'P and W are in segment 1, X in segment 2, Y in segment 3 and Z in segment 4. Adjacent segments are in antiphase, so segments 2 and 4 (X, Z) are in antiphase with P and segments 1 and 3 (W, Y) are in phase. A: in phase and antiphase swapped; B: Z missed; D: W is in the same segment as P, so it is in phase despite its different amplitude.',
    **figs(swave, 4, 'vw', pts=[(0.5, 'P'), (0.85, 'W'), (1.3, 'X'), (2.65, 'Y'), (3.5, 'Z')])))
Q[-1]['answer'] = 'A'
Q[-1]['opts_zh'] = ['只有 X 和 Z', '只有 W 和 Y', '只有 X', '只有 W、X 和 Z']
Q[-1]['opts_en'] = ['X and Z only', 'W and Y only', 'X only', 'W, X and Z only']
CHECK[-2:] = [(Q[-1]['opts_zh'], '只有 X 和 Z', 'A'), (Q[-1]['opts_en'], 'X and Z only', 'A')]
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('A：把同相與反相倒轉；B：漏了 Z；D：', 'B：把同相與反相倒轉；C：漏了 Z；D：')
Q[-1]['why_en'] = Q[-1]['why_en'].replace('A: in phase and antiphase swapped; B: Z missed; D:', 'B: in phase and antiphase swapped; C: Z missed; D:')

# P15 難：相距 0.75λ
Q.append(mc(3,
    r'在一列駐波中，粒子 X 位於一個波腹，粒子 Y 與 X 相距 $0.75\lambda$（$\lambda$ 為形成駐波的行進波的波長）。下列哪一項正確描述 Y？',
    r'In a stationary wave, particle X is at an antinode and particle Y is $0.75\lambda$ from X ($\lambda$ is the wavelength of the travelling waves forming the stationary wave). Which of the following correctly describes Y?',
    tc('Y 位於波節，永遠不動', 'Y is at a node and never moves'),
    [tc('Y 位於波腹，與 X 同相', 'Y is at an antinode, in phase with X'), tc('Y 位於波腹，與 X 反相', 'Y is at an antinode, in antiphase with X'),
     tc('Y 的振幅是 X 的四分之三', 'The amplitude of Y is three-quarters that of X')], 'B',
    r'由波腹起，每隔 $\dfrac{\lambda}{4}$ 交替出現波節和波腹：$\dfrac{\lambda}{4}$ 波節、$\dfrac{\lambda}{2}$ 波腹、$\dfrac{3\lambda}{4}$ 波節。所以 Y 在波節。A、C：誤用行進波的相位關係（行進波上相距 $0.75\lambda$ 的粒子相位差為 $\dfrac{3}{4}$ 周期）；D：振幅不與距離成正比。',
    r'Starting from an antinode, nodes and antinodes alternate every $\dfrac{\lambda}{4}$: node at $\dfrac{\lambda}{4}$, antinode at $\dfrac{\lambda}{2}$, node at $\dfrac{3\lambda}{4}$. So Y is at a node. A, C: phase ideas from travelling waves wrongly applied; D: the amplitude is not proportional to distance.'))
Q[-1]['answer'] = 'C'
Q[-1]['opts_zh'] = ['Y 位於波腹，與 X 同相', 'Y 位於波腹，與 X 反相', 'Y 位於波節，永遠不動', 'Y 的振幅是 X 的四分之三']
Q[-1]['opts_en'] = ['Y is at an antinode, in phase with X', 'Y is at an antinode, in antiphase with X', 'Y is at a node and never moves', 'The amplitude of Y is three-quarters that of X']
CHECK[-2:] = [(Q[-1]['opts_zh'], 'Y 位於波節，永遠不動', 'C'), (Q[-1]['opts_en'], 'Y is at a node and never moves', 'C')]
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('A、C：誤用行進波', 'A、B：誤用行進波')
Q[-1]['why_en'] = Q[-1]['why_en'].replace('A, C: phase ideas', 'A, B: phase ideas')

# P16 難：t = 3T/4 的速度
Q.append(mc(3,
    r'一條兩端固定的弦線上形成周期為 $T$ 的駐波。下圖顯示弦線在 $t=0$ 時的形狀（實線），此時所有粒子都處於最大位移；虛線顯示另一個極端位置。P 和 Q 分別是第 1 段和第 2 段的波腹粒子。在 $t=\dfrac{3T}{4}$ 時，P 和 Q 的運動是怎樣的？',
    r'A stationary wave of period $T$ is formed on a string fixed at both ends. The figure shows the shape of the string at $t=0$ (solid line), when all particles are at maximum displacement; the dashed line shows the other extreme position. P and Q are the particles at the antinodes of the 1st and 2nd segments respectively. How are P and Q moving at $t=\dfrac{3T}{4}$?',
    tc('P 以最大速率向上，Q 以最大速率向下', 'P moves upwards at maximum speed and Q moves downwards at maximum speed'),
    [tc('P 以最大速率向下，Q 以最大速率向上', 'P moves downwards at maximum speed and Q moves upwards at maximum speed'),
     tc('P 和 Q 都瞬時靜止', 'P and Q are both momentarily at rest'),
     tc('P 和 Q 都以最大速率向上', 'P and Q both move upwards at maximum speed')], 'D',
    r'$t=0$ 時 P 在最高點；$\dfrac{T}{4}$ 時向下經過平衡位置；$\dfrac{T}{2}$ 時在最低點；$\dfrac{3T}{4}$ 時向上經過平衡位置，速率最大。Q 與 P 反相，此時以最大速率向下。A：$\dfrac{T}{4}$ 時的情況；C：$\dfrac{T}{2}$ 時的情況；D：P、Q 在相鄰兩段，反相，不會同向運動。',
    r'At $t=0$, P is at its highest point; at $\dfrac{T}{4}$ it passes equilibrium moving down; at $\dfrac{T}{2}$ it is at its lowest point; at $\dfrac{3T}{4}$ it passes equilibrium moving up at maximum speed. Q is in antiphase with P, so it moves down at maximum speed. A: the situation at $\dfrac{T}{4}$; C: at $\dfrac{T}{2}$; D: P and Q are in adjacent segments and in antiphase, so they cannot move in the same direction.',
    **figs(swave, 3, 'ww', pts=[(0.5, 'P'), (1.5, 'Q')])))
Q[-1]['answer'] = 'B'
Q[-1]['opts_zh'] = ['P 以最大速率向下，Q 以最大速率向上', 'P 以最大速率向上，Q 以最大速率向下', 'P 和 Q 都瞬時靜止', 'P 和 Q 都以最大速率向上']
Q[-1]['opts_en'] = ['P moves downwards at maximum speed and Q moves upwards at maximum speed', 'P moves upwards at maximum speed and Q moves downwards at maximum speed', 'P and Q are both momentarily at rest', 'P and Q both move upwards at maximum speed']
CHECK[-2:] = [(Q[-1]['opts_zh'], 'P 以最大速率向上，Q 以最大速率向下', 'B'), (Q[-1]['opts_en'], 'P moves upwards at maximum speed and Q moves downwards at maximum speed', 'B')]

# P17 難：同一段兩粒子（判斷）
Q.append(mc(3,
    r'在一列駐波中，粒子 X 和 Y 位於同兩個相鄰波節之間，X 的振幅為 1.0 cm，Y 的振幅為 3.0 cm。下列哪些敘述正確？\\(1) X 和 Y 同時到達各自的最大位移。\\(2) X 和 Y 同時經過各自的平衡位置。\\(3) 在一個周期內，X 和 Y 移動的距離相同。',
    r'In a stationary wave, particles X and Y lie between the same two adjacent nodes. The amplitude of X is 1.0 cm and that of Y is 3.0 cm. Which of the following statements are correct?\\(1) X and Y reach their maximum displacements at the same time.\\(2) X and Y pass through their equilibrium positions at the same time.\\(3) X and Y travel the same distance in one period.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'X 和 Y 在同一段，同相，所以同時到達最大位移、同時經過平衡位置，(1)、(2) 正確。(3) 錯：一個周期內移動 $4A$，X 移動 4.0 cm，Y 移動 12.0 cm。',
    r'X and Y are in the same segment and in phase, so they reach maximum displacement together and pass equilibrium together: (1) and (2) are correct. (3) Wrong: in one period a particle travels $4A$, i.e. 4.0 cm for X and 12.0 cm for Y.'))

# =====================================================================
# 駐波的形成與計算：SQ（20）
# =====================================================================
T = 'standing'

# SQ1 易：圖 3 段，求 λ、v、波節數
Ls, n, f = 1.5, 3, 60
lam = 2 * Ls / n
v = f * lam
Q.append(sq(1,
    VW + r'振動器的頻率為 %d Hz 時，弦線上形成如下圖所示的駐波。振動器與牆壁相距 %s m（振動器的一端可視為波節）。' % (f, g(Ls)),
    VWe + r'When the frequency of the vibrator is %d Hz, the stationary wave shown below is formed on the string. The vibrator and the wall are %s m apart (the end at the vibrator can be taken as a node).' % (f, g(Ls)),
    [P(1, 1, r'弦線上共有多少個波節（包括兩端）？', r'How many nodes are there on the string (including both ends)?',
       r'4 個', r'4', '1A'),
     P(2, 2, r'求弦線上的波的波長。', r'Find the wavelength of the waves on the string.',
       r'$3\times\dfrac{\lambda}{2}=%s$（1M），$\lambda=%s$ m（1A）' % (g(Ls), sf(lam, 2)),
       r'$3\times\dfrac{\lambda}{2}=%s$ (1M), $\lambda=%s$ m (1A)' % (g(Ls), sf(lam, 2)), '1M+1A'),
     P(2, 2, r'求弦線上的波速。', r'Find the speed of the waves on the string.',
       r'$v=f\lambda=%d\times%s$（1M）$=%s$ m s$^{-1}$（1A）' % (f, sf(lam, 2), sf(v, 2)),
       r'$v=f\lambda=%d\times%s$ (1M) $=%s$ m s$^{-1}$ (1A)' % (f, sf(lam, 2), sf(v, 2)), '1M+1A')],
    **figs(swave, 3, 'vw', Ltxt='%s m' % g(Ls), ftxt='%d Hz' % f)))

# SQ2 易：解釋形成
Q.append(sq(1,
    VW + r'把振動器調至適當的頻率時，弦線上形成駐波。',
    VWe + r'When the vibrator is set to a suitable frequency, a stationary wave is formed on the string.',
    [P(2, 3, r'解釋弦線上的駐波是怎樣形成的。', r'Explain how the stationary wave on the string is formed.',
       r'振動器發出的波沿弦線傳到牆壁並被反射（1）；入射波與反射波沿相反方向傳播，互相疊加形成駐波（1）。',
       r'The wave from the vibrator travels along the string and is reflected at the wall (1); the incident and reflected waves travel in opposite directions and superpose to form the stationary wave (1).', '1+1'),
     P(2, 2, r'寫出形成駐波的兩列波必須具備的兩個條件。', r'State two conditions that the two waves forming a stationary wave must satisfy.',
       r'頻率（及波長）相同（1）；振幅相同（或相近）並沿相反方向傳播（1）。',
       r'Same frequency (and wavelength) (1); same (or similar) amplitude and travelling in opposite directions (1).', '1+1')]))

# SQ3 易：波紋槽
dn, f = 2.2, 15
lam = 2 * dn
v = lam * f
Q.append(sq(1,
    r'在波紋槽中，起波器產生直線水波，水波垂直射向一塊平直的障礙物後被反射。入射波與反射波在障礙物前形成駐波，水面上出現一些靜止不動的節線，相鄰兩條節線相距 %s cm。起波器的頻率為 %d Hz。' % (g(dn), f),
    r'In a ripple tank, a vibrator produces straight water waves which are incident normally on a straight barrier and reflected. The incident and reflected waves form a stationary wave in front of the barrier, and still nodal lines appear on the water surface. Adjacent nodal lines are %s cm apart. The frequency of the vibrator is %d Hz.' % (g(dn), f),
    [P(1, 1, r'求水波的波長。', r'Find the wavelength of the water waves.',
       r'$\lambda=2\times%s=%s$ cm（1A）' % (g(dn), g(lam)), r'$\lambda=2\times%s=%s$ cm (1A)' % (g(dn), g(lam)), '1A'),
     P(2, 2, r'求水波的波速，答案以 cm s$^{-1}$ 為單位。', r'Find the speed of the water waves in cm s$^{-1}$.',
       r'$v=f\lambda=%d\times%s$（1M）$=%s$ cm s$^{-1}$（1A）' % (f, g(lam), g(v)),
       r'$v=f\lambda=%d\times%s$ (1M) $=%s$ cm s$^{-1}$ (1A)' % (f, g(lam), g(v)), '1M+1A'),
     P(2, 2, r'把起波器的頻率調高，水深不變。相鄰節線的距離會怎樣改變？解釋你的答案。', r'The frequency of the vibrator is increased while the water depth is unchanged. How does the distance between adjacent nodal lines change? Explain your answer.',
       r'水深不變，波速不變；$f$ 增大，$\lambda=\dfrac{v}{f}$ 減小（1）。相鄰節線相距 $\dfrac{\lambda}{2}$，所以距離減小（1）。',
       r'Same depth, so the wave speed is unchanged; as $f$ increases, $\lambda=\dfrac{v}{f}$ decreases (1). Adjacent nodal lines are $\dfrac{\lambda}{2}$ apart, so the distance decreases (1).', '1+1')]))

# SQ4 易：彈簧（橫向）兩人
Ls, n, f = 5.0, 2, 1.2
lam = 2 * Ls / n
v = lam * f
Q.append(sq(1,
    r'一條長彈簧平放在光滑地面上，一名學生握住彈簧的一端不動，另一名學生以 %s Hz 的頻率左右擺動另一端，彈簧上形成有 %d 個波腹的橫向駐波。兩名學生相距 %s m（兩端可視為波節）。' % (g(f), n, sf(Ls, 2)),
    r'A long spring lies on a smooth floor. One student holds one end still, while another student moves the other end from side to side at a frequency of %s Hz. A transverse stationary wave with %d antinodes is formed on the spring. The students are %s m apart (both ends can be taken as nodes).' % (g(f), n, sf(Ls, 2)),
    [P(2, 2, r'求彈簧上的波的波長。', r'Find the wavelength of the waves on the spring.',
       r'$%d\times\dfrac{\lambda}{2}=%s$（1M），$\lambda=%s$ m（1A）' % (n, sf(Ls, 2), sf(lam, 2)),
       r'$%d\times\dfrac{\lambda}{2}=%s$ (1M), $\lambda=%s$ m (1A)' % (n, sf(Ls, 2), sf(lam, 2)), '1M+1A'),
     P(1, 1, r'求彈簧上的波速。', r'Find the speed of the waves on the spring.',
       r'$v=%s\times%s=%s$ m s$^{-1}$（1A）' % (g(f), sf(lam, 2), sf(v, 2)), r'$v=%s\times%s=%s$ m s$^{-1}$ (1A)' % (g(f), sf(lam, 2), sf(v, 2)), '1A'),
     P(2, 2, r'兩名學生的距離不變，彈簧上的波速亦不變。要形成有 3 個波腹的駐波，擺動的頻率應是多少？', r'The distance between the students and the wave speed are unchanged. What frequency is needed to form a stationary wave with 3 antinodes?',
       r'$\lambda^{\prime}=\dfrac{2\times%s}{3}=%s$ m（1M）；$f^{\prime}=\dfrac{%s}{%s}=%s$ Hz（1A）' % (sf(Ls, 2), sf(2 * Ls / 3, 3), sf(v, 2), sf(2 * Ls / 3, 3), sf(v / (2 * Ls / 3), 2)),
       r'$\lambda^{\prime}=\dfrac{2\times%s}{3}=%s$ m (1M); $f^{\prime}=\dfrac{%s}{%s}=%s$ Hz (1A)' % (sf(Ls, 2), sf(2 * Ls / 3, 3), sf(v, 2), sf(2 * Ls / 3, 3), sf(v / (2 * Ls / 3), 2)), '1M+1A')]))
assert sf(v / (2 * Ls / 3), 2) == '1.8'

# SQ5 中：數據表 f 與 n
Ls = 0.80
fs = [35, 70, 105, 140]
Q.append(sq(2,
    r'一條長 %s m 的弦線兩端固定。一名學生逐漸調高振動器的頻率，記錄弦線上形成駐波時的頻率 $f$ 及波腹數目 $n$，結果如下表所示。' % sf(Ls, 2),
    r'A string of length %s m is fixed at both ends. A student gradually increases the frequency of the vibrator and records the frequency $f$ and the number of antinodes $n$ whenever a stationary wave is formed. The results are shown in the table.' % sf(Ls, 2),
    [P(1, 1, r'寫出能在弦線上形成駐波的最低頻率。', r'State the lowest frequency that can form a stationary wave on the string.',
       r'35 Hz（1A）', r'35 Hz (1A)', '1A'),
     P(2, 2, r'求弦線上的波速。', r'Find the speed of the waves on the string.',
       r'$n=1$ 時 $\lambda=2\times%s=%s$ m（1M）；$v=35\times%s=%s$ m s$^{-1}$（1A）' % (sf(Ls, 2), sf(2 * Ls, 2), sf(2 * Ls, 2), sf(35 * 2 * Ls, 2)),
       r'For $n=1$, $\lambda=2\times%s=%s$ m (1M); $v=35\times%s=%s$ m s$^{-1}$ (1A)' % (sf(Ls, 2), sf(2 * Ls, 2), sf(2 * Ls, 2), sf(35 * 2 * Ls, 2)), '1M+1A'),
     P(2, 3, r'該學生說：「頻率為 87.5 Hz 時，弦線上也會形成駐波，因為 87.5 Hz 在 70 Hz 與 105 Hz 之間。」你是否同意？解釋你的答案。', r'The student says, ‘A stationary wave will also be formed at 87.5 Hz, because 87.5 Hz lies between 70 Hz and 105 Hz.’ Do you agree? Explain your answer.',
       r'不同意（1）。能形成駐波的頻率必須是 35 Hz 的整數倍；$\dfrac{87.5}{35}=2.5$ 不是整數（弦長不是 $\dfrac{\lambda}{2}$ 的整數倍），所以不能形成駐波（1）。',
       r'Disagree (1). The frequency must be a whole-number multiple of 35 Hz; $\dfrac{87.5}{35}=2.5$ is not a whole number (the length is not a whole number of $\dfrac{\lambda}{2}$), so no stationary wave forms (1).', '1+1')],
    fig_zh=table('zh', [('$n$', ['1', '2', '3', '4']), ('$f$ / Hz', [str(x) for x in fs])], hw=1.6),
    fig_en=table('en', [('$n$', ['1', '2', '3', '4']), ('$f$ / Hz', [str(x) for x in fs])], hw=1.6)))

# SQ6 中：滑輪，增加重物
Ls, f, n1, n2 = 1.2, 80, 4, 3
v1 = f * 2 * Ls / n1
v2 = f * 2 * Ls / n2
Q.append(sq(2,
    VP + r'振動器與滑輪之間的弦線長 %s m。振動器的頻率為 %d Hz 時，弦線上形成如下圖所示的駐波。' % (g(Ls), f),
    VPe + r'The string between the vibrator and the pulley is %s m long. When the frequency of the vibrator is %d Hz, the stationary wave shown below is formed.' % (g(Ls), f),
    [P(2, 2, r'求弦線上的波速。', r'Find the speed of the waves on the string.',
       r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m（1M）；$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (g(Ls), n1, sf(2 * Ls / n1, 2), f, sf(2 * Ls / n1, 2), sf(v1, 2)),
       r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m (1M); $v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (g(Ls), n1, sf(2 * Ls / n1, 2), f, sf(2 * Ls / n1, 2), sf(v1, 2)), '1M+1A'),
     P(2, 2, r'頻率保持不變，把重物加重，弦線上的波速因而增大。當弦線上再次形成駐波時，駐波有 %d 個波腹。求此時弦線上的波速。' % n2,
       r'The frequency is kept constant and the weight is increased, which increases the wave speed on the string. When a stationary wave is formed again, it has %d antinodes. Find the wave speed now.' % n2,
       r'$\lambda^{\prime}=\dfrac{2\times%s}{%d}=%s$ m（1M）；$v^{\prime}=%d\times%s=%s$ m s$^{-1}$（1A）' % (g(Ls), n2, sf(2 * Ls / n2, 2), f, sf(2 * Ls / n2, 2), sf(v2, 3)),
       r'$\lambda^{\prime}=\dfrac{2\times%s}{%d}=%s$ m (1M); $v^{\prime}=%d\times%s=%s$ m s$^{-1}$ (1A)' % (g(Ls), n2, sf(2 * Ls / n2, 2), f, sf(2 * Ls / n2, 2), sf(v2, 3)), '1M+1A'),
     P(2, 3, r'在加重的過程中，弦線上大部分時間都沒有清晰的駐波。解釋原因。', r'While the weight is being increased, there is no clear stationary wave on the string most of the time. Explain why.',
       r'波速改變令波長改變（1）；只有當弦長剛好是 $\dfrac{\lambda}{2}$ 的整數倍時才能形成駐波，其他時候入射波與反射波不能形成穩定的駐波（1）。',
       r'The change in wave speed changes the wavelength (1); a stationary wave forms only when the length is exactly a whole number of $\dfrac{\lambda}{2}$; at other times the incident and reflected waves cannot form a steady pattern (1).', '1+1')],
    **figs(swave, 4, 'vp', Ltxt='%s m' % g(Ls), ftxt='%d Hz' % f)))

# SQ7 中：f–n 線圖
Ls = 0.95
f1 = 40
ns = [1, 2, 3, 4, 5]
fs = [f1 * k for k in ns]
v = 2 * Ls * f1
Q.append(sq(2,
    r'一條長 %s m 的弦線兩端固定。一名學生量度弦線上形成駐波時振動器的頻率 $f$ 及駐波的波腹數目 $n$，並繪出下圖。' % g(Ls),
    r'A string of length %s m is fixed at both ends. A student measures the frequency $f$ of the vibrator and the number of antinodes $n$ whenever a stationary wave is formed, and plots the graph below.' % g(Ls),
    [P(2, 2, r'求線圖的斜率，並說明它的物理意義。', r'Find the slope of the graph and state its physical meaning.',
       r'斜率 $=\dfrac{%d}{5}=%d$ Hz（1A）；即只有一個波腹時的頻率（能形成駐波的最低頻率）（1）。' % (fs[-1], f1),
       r'Slope $=\dfrac{%d}{5}=%d$ Hz (1A); it is the frequency with one antinode (the lowest frequency forming a stationary wave) (1).' % (fs[-1], f1), '1A+1'),
     P(2, 2, r'求弦線上的波速。', r'Find the speed of the waves on the string.',
       r'$n=1$ 時 $\lambda=2\times%s=%s$ m（1M）；$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (g(Ls), g(2 * Ls), f1, g(2 * Ls), sf(v, 2)),
       r'For $n=1$, $\lambda=2\times%s=%s$ m (1M); $v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (g(Ls), g(2 * Ls), f1, g(2 * Ls), sf(v, 2)), '1M+1A'),
     P(1, 1, r'預測形成有 7 個波腹的駐波所需的頻率。', r'Predict the frequency needed to form a stationary wave with 7 antinodes.',
       r'$7\times%d=%d$ Hz（1A）' % (f1, 7 * f1), r'$7\times%d=%d$ Hz (1A)' % (f1, 7 * f1), '1A')],
    fig_zh=lgraph('zh', ns, fs, 6, 240, 1, 40, '$n$', '$f$ / Hz', nx=12, ny=12),
    fig_en=lgraph('en', ns, fs, 6, 240, 1, 40, '$n$', '$f$ / Hz', nx=12, ny=12)))

# SQ8 中：可移動支點，求長度
f, v = 100, 40
lam = v / f
Q.append(sq(2,
    r'一條弦線的一端繫着頻率固定為 %d Hz 的振動器，弦線跨過一個可移動的支撐後由重物拉緊。弦線上的波速為 %d m s$^{-1}$。移動支撐可以改變振動器與支撐之間的弦線長度 $L$（兩端都可視為波節）。' % (f, v),
    r'One end of a string is attached to a vibrator of fixed frequency %d Hz. The string passes over a movable support and is kept taut by a weight. The wave speed on the string is %d m s$^{-1}$. Moving the support changes the length $L$ between the vibrator and the support (both ends can be taken as nodes).' % (f, v),
    [P(1, 1, r'求弦線上的波的波長。', r'Find the wavelength of the waves on the string.',
       r'$\lambda=\dfrac{%d}{%d}=%s$ m（1A）' % (v, f, sf(lam, 2)), r'$\lambda=\dfrac{%d}{%d}=%s$ m (1A)' % (v, f, sf(lam, 2)), '1A'),
     P(1, 1, r'求能形成駐波的最短長度 $L$。', r'Find the shortest length $L$ that can form a stationary wave.',
       r'$L=\dfrac{\lambda}{2}=%s$ m（1A）' % sf(lam / 2, 2), r'$L=\dfrac{\lambda}{2}=%s$ m (1A)' % sf(lam / 2, 2), '1A'),
     P(2, 2, r'寫出 $L$ 在 0.50 m 至 1.00 m 之間（包括兩者）所有能形成駐波的數值。', r'List all values of $L$ between 0.50 m and 1.00 m (inclusive) that can form a stationary wave.',
       r'$L$ 是 0.20 m 的整數倍（1M）：0.60 m、0.80 m、1.00 m（1A）', r'$L$ is a whole-number multiple of 0.20 m (1M): 0.60 m, 0.80 m, 1.00 m (1A)', '1M+1A')]))

# SQ9 難：入射波與反射波疊加（圖）
lam, amp = 0.8, 1.5
Q.append(sq(3,
    r'一條繩上，一列入射波向右傳播，其反射波向左傳播，兩者的波長都是 %s m，振幅都是 %s cm。下圖分別顯示在 $t=0$ 時入射波（上圖）及反射波（下圖）的位移–位置關係線圖，此時兩列波的波形剛好相同。兩列波疊加形成駐波。' % (sf(lam, 1), g(amp)),
    r'On a rope, an incident wave travels to the right and its reflected wave travels to the left. Both have a wavelength of %s m and an amplitude of %s cm. The graphs show the displacement–position graphs of the incident wave (upper graph) and the reflected wave (lower graph) at $t=0$, when the two waveforms happen to be identical. The two waves superpose to form a stationary wave.' % (sf(lam, 1), g(amp)),
    [P(1, 1, r'寫出 $t=0$ 時在位置 0.2 m 的合成位移。', r'State the resultant displacement at position 0.2 m at $t=0$.',
       r'$1.5+1.5=3.0$ cm（1A）', r'$1.5+1.5=3.0$ cm (1A)', '1A'),
     P(2, 2, r'經過 $\dfrac{T}{4}$ 後（$T$ 為周期），兩列波各自向相反方向移動了 $\dfrac{\lambda}{4}$。求此時在位置 0.2 m 的合成位移，並解釋。', r'After $\dfrac{T}{4}$ ($T$ is the period), each wave has moved $\dfrac{\lambda}{4}$ in opposite directions. Find the resultant displacement at position 0.2 m now and explain.',
       r'入射波向右移動 0.2 m 後，原本在 0 處的零位移移到 0.2 m 處；反射波向左移動 0.2 m 後，原本在 0.4 m 處的零位移也移到 0.2 m 處，兩列波在 0.2 m 處的位移都是零（1）；合成位移 $=0$（此刻整條繩成一直線）（1A）。',
       r'After the incident wave moves 0.2 m to the right, the zero displacement originally at 0 reaches 0.2 m; after the reflected wave moves 0.2 m to the left, the zero displacement originally at 0.4 m also reaches 0.2 m. Both waves have zero displacement at 0.2 m (1); resultant $=0$ (the whole rope is straight at this instant) (1A).', '1+1A'),
     P(2, 2, r'寫出由 0 至 1.2 m 之間所有波節的位置。', r'State the positions of all the nodes from 0 to 1.2 m.',
       r'0、0.4 m、0.8 m、1.2 m（2A；錯一個扣 1 分）', r'0, 0.4 m, 0.8 m, 1.2 m (2A; $-1$ for each error)', '2A'),
     P(1, 2, r'在位置 0.2 m 的粒子的振幅是多少？', r'What is the amplitude of the particle at position 0.2 m?',
       r'3.0 cm（1A）', r'3.0 cm (1A)', '1A')],
    fig_zh=twowave_sep('zh', lam, 1.2, amp, 0, 0, marks=(0.2, 0.4, 0.6, 0.8, 1.0, 1.2)),
    fig_en=twowave_sep('en', lam, 1.2, amp, 0, 0, marks=(0.2, 0.4, 0.6, 0.8, 1.0, 1.2))))

# SQ10 中：2 段駐波，三個最低頻率
Ls, n, f = 0.70, 2, 45
f1 = f / n
v = 2 * Ls * f1
Q.append(sq(2,
    r'一條長 %s m 的弦線兩端固定。振動器以 %d Hz 振動時，弦線上形成如下圖所示的駐波。' % (sf(Ls, 2), f),
    r'A string of length %s m is fixed at both ends. When the vibrator vibrates at %d Hz, the stationary wave shown below is formed.' % (sf(Ls, 2), f),
    [P(2, 2, r'求弦線上的波速。', r'Find the speed of the waves on the string.',
       r'$\lambda=%s$ m（1M）；$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (sf(Ls, 2), f, sf(Ls, 2), sf(v, 3)),
       r'$\lambda=%s$ m (1M); $v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (sf(Ls, 2), f, sf(Ls, 2), sf(v, 3)), '1M+1A'),
     P(2, 2, r'寫出能在弦線上形成駐波的三個最低頻率。', r'State the three lowest frequencies that can form stationary waves on the string.',
       r'$f_1=%s$ Hz（1M）；%s Hz、%s Hz、%s Hz（1A）' % (g(f1), g(f1), g(2 * f1), g(3 * f1)),
       r'$f_1=%s$ Hz (1M); %s Hz, %s Hz, %s Hz (1A)' % (g(f1), g(f1), g(2 * f1), g(3 * f1)), '1M+1A'),
     P(2, 2, r'解釋為何振動器以 60 Hz 振動時，弦線上不會形成駐波。', r'Explain why no stationary wave is formed when the vibrator vibrates at 60 Hz.',
       r'$\lambda=\dfrac{%s}{60}=%s$ m，$\dfrac{\lambda}{2}=%s$ m（1）；$\dfrac{%s}{%s}$ 不是整數（或 60 不是 %s 的整數倍），弦長不是半波長的整數倍（1）。' % (sf(v, 3), sf(v / 60, 3), sf(v / 120, 3), sf(Ls, 2), sf(v / 120, 3), g(f1)),
       r'$\lambda=\dfrac{%s}{60}=%s$ m, $\dfrac{\lambda}{2}=%s$ m (1); $\dfrac{%s}{%s}$ is not a whole number (or 60 is not a multiple of %s), so the length is not a whole number of half-wavelengths (1).' % (sf(v, 3), sf(v / 60, 3), sf(v / 120, 3), sf(Ls, 2), sf(v / 120, 3), g(f1)), '1+1')],
    **figs(swave, 2, 'ww', Ltxt='%s m' % sf(Ls, 2))))

# SQ11 中：實驗步驟量度波速
Q.append(sq(2,
    r'一名學生利用訊號產生器、振動器、一條弦線、滑輪、重物及米尺量度弦線上的波速。弦線的一端繫着振動器，另一端跨過滑輪並由重物拉緊。',
    r'A student uses a signal generator, a vibrator, a string, a pulley, a weight and a metre rule to measure the wave speed on a string. One end of the string is attached to the vibrator; the other end passes over the pulley and is kept taut by the weight.',
    [P(3, 4, r'描述實驗步驟，以找出弦線上的波長。', r'Describe the procedure to find the wavelength of the waves on the string.',
       r'調校訊號產生器的頻率，直至弦線上出現清晰的駐波（1）；用米尺量度相隔多個波節的距離（例如第 1 至第 5 個波節）（1）；把距離除以間距數目得 $\dfrac{\lambda}{2}$，再乘以 2 得 $\lambda$（1）。',
       r'Adjust the frequency of the signal generator until a clear stationary wave appears (1); measure with the metre rule the distance across several nodes (e.g. 1st to 5th node) (1); divide by the number of spacings to get $\dfrac{\lambda}{2}$ and double it to get $\lambda$ (1).', '1+1+1'),
     P(1, 2, r'為何量度相隔多個波節的距離比只量度相鄰兩個波節的距離好？', r'Why is it better to measure the distance across several nodes rather than between two adjacent nodes?',
       r'減少量度的百分誤差（或令結果更準確）（1）。', r'It reduces the percentage error of the measurement (or gives a more accurate result) (1).', '1'),
     P(2, 2, r'頻率為 64 Hz 時，該學生量得第 1 至第 5 個波節相距 1.20 m。求弦線上的波速。', r'At 64 Hz, the student measures that the 1st and 5th nodes are 1.20 m apart. Find the wave speed on the string.',
       r'$\dfrac{\lambda}{2}=\dfrac{1.20}{4}=0.30$ m，$\lambda=0.60$ m（1M）；$v=64\times0.60=%s$ m s$^{-1}$（1A）' % sf(64 * 0.6, 3),
       r'$\dfrac{\lambda}{2}=\dfrac{1.20}{4}=0.30$ m, $\lambda=0.60$ m (1M); $v=64\times0.60=%s$ m s$^{-1}$ (1A)' % sf(64 * 0.6, 3), '1M+1A')]))

# SQ12 中：兩個振動器在兩端
f, v = 12, 9.6
lam = v / f
Q.append(sq(2,
    r'一條長繩平放在光滑地面上，兩名學生分別在繩的兩端以相同的頻率 %d Hz 及相同的振幅左右擺動，兩列波沿繩向相反方向傳播。繩上的波速為 %s m s$^{-1}$。' % (f, g(v)),
    r'A long rope lies on a smooth floor. Two students at its two ends move their ends from side to side at the same frequency of %d Hz and with the same amplitude, sending two waves in opposite directions. The wave speed on the rope is %s m s$^{-1}$.' % (f, g(v)),
    [P(1, 2, r'在兩名學生之間的繩上，會形成甚麼波？', r'What kind of wave is formed on the rope between the two students?',
       r'駐波（1）', r'A stationary wave (1)', '1'),
     P(2, 2, r'求相鄰兩個波節的距離。', r'Find the distance between adjacent nodes.',
       r'$\lambda=\dfrac{%s}{%d}=%s$ m（1M）；距離 $=\dfrac{\lambda}{2}=%s$ m（1A）' % (g(v), f, sf(lam, 2), sf(lam / 2, 2)),
       r'$\lambda=\dfrac{%s}{%d}=%s$ m (1M); distance $=\dfrac{\lambda}{2}=%s$ m (1A)' % (g(v), f, sf(lam, 2), sf(lam / 2, 2)), '1M+1A'),
     P(2, 3, r'若其中一名學生改以 15 Hz 擺動，繩上會否形成穩定的駐波？解釋你的答案。', r'If one student changes to 15 Hz, will a steady stationary wave be formed? Explain your answer.',
       r'不會（1）。兩列波的頻率不同，波節的位置不斷改變，不能形成穩定的駐波（1）。',
       r'No (1). The two waves have different frequencies, so the positions of zero displacement keep changing and no steady stationary wave forms (1).', '1+1')]))

# SQ13 中：3 段 54 Hz，L = 1.35 m
Ls, n, f = 1.35, 3, 54
f1 = f / n
Q.append(sq(2,
    VW + r'振動器與牆壁相距 %s m。振動器的頻率為 %d Hz 時，弦線上形成如下圖所示的駐波。弦線上的波速不變。' % (g(Ls), f),
    VWe + r'The vibrator and the wall are %s m apart. When the frequency of the vibrator is %d Hz, the stationary wave shown below is formed. The wave speed on the string is constant.' % (g(Ls), f),
    [P(1, 1, r'求能在弦線上形成駐波的最低頻率。', r'Find the lowest frequency that can form a stationary wave on the string.',
       r'$\dfrac{%d}{3}=%d$ Hz（1A）' % (f, f1), r'$\dfrac{%d}{3}=%d$ Hz (1A)' % (f, f1), '1A'),
     P(1, 1, r'求形成有 5 個波腹的駐波所需的頻率。', r'Find the frequency needed to form a stationary wave with 5 antinodes.',
       r'$5\times%d=%d$ Hz（1A）' % (f1, 5 * f1), r'$5\times%d=%d$ Hz (1A)' % (f1, 5 * f1), '1A'),
     P(2, 2, r'在 (b) 的情況下，求相鄰兩個波腹的距離及波速。', r'In the situation of (b), find the distance between adjacent antinodes and the wave speed.',
       r'相鄰波腹距離 $=\dfrac{%s}{5}=%s$ m（1A）；$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (g(Ls), sf(Ls / 5, 2), 5 * f1, sf(2 * Ls / 5, 2), sf(5 * f1 * 2 * Ls / 5, 3)),
       r'Adjacent antinodes are $\dfrac{%s}{5}=%s$ m apart (1A); $v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (g(Ls), sf(Ls / 5, 2), 5 * f1, sf(2 * Ls / 5, 2), sf(5 * f1 * 2 * Ls / 5, 3)), '1A+1A')],
    **figs(swave, 3, 'vw', Ltxt='%s m' % g(Ls), ftxt='%d Hz' % f)))

# SQ14 中：解釋兩端波節、特定頻率
Q.append(sq(2,
    r'一條兩端固定的弦線，只有在某些特定頻率下才能形成駐波。',
    r'A string fixed at both ends can form stationary waves only at certain particular frequencies.',
    [P(1, 2, r'解釋為何弦線的兩端必定是波節。', r'Explain why both ends of the string must be nodes.',
       r'兩端被固定，不能振動，位移永遠是零（1）。', r'The ends are fixed and cannot vibrate, so their displacement is always zero (1).', '1'),
     P(2, 3, r'由此解釋為何只有某些特定頻率才能形成駐波。', r'Hence explain why only certain frequencies can form stationary waves.',
       r'兩端都是波節，弦長必須是 $\dfrac{\lambda}{2}$ 的整數倍，即 $\lambda$ 只可取某些數值（1）；波速固定，$f=\dfrac{v}{\lambda}$，所以只有某些特定頻率可以（1）。',
       r'Both ends are nodes, so the length must be a whole number of $\dfrac{\lambda}{2}$, i.e. only certain $\lambda$ are allowed (1); with a fixed wave speed, $f=\dfrac{v}{\lambda}$, so only certain frequencies work (1).', '1+1'),
     P(2, 2, r'弦線長 0.50 m，波速為 30 m s$^{-1}$。求能形成駐波的最低兩個頻率。', r'The string is 0.50 m long and the wave speed is 30 m s$^{-1}$. Find the two lowest frequencies that form stationary waves.',
       r'$f_1=\dfrac{30}{2\times0.50}=30$ Hz（1A）；下一個 $=60$ Hz（1A）', r'$f_1=\dfrac{30}{2\times0.50}=30$ Hz (1A); the next is 60 Hz (1A)', '1A+1A')]))

# SQ15 難：相連頻率 96、120 Hz
Ls, fa, fb = 1.10, 96, 120
f1 = fb - fa
na = fa // f1
v = 2 * Ls * f1
Q.append(sq(3,
    r'一條長 %s m 的弦線兩端固定。一名學生把振動器的頻率逐漸調高，發現弦線在 %d Hz 及 %d Hz 時相繼形成駐波，兩者之間沒有其他駐波。' % (sf(Ls, 3), fa, fb),
    r'A string of length %s m is fixed at both ends. A student gradually increases the frequency of the vibrator and finds that stationary waves are formed successively at %d Hz and %d Hz, with none in between.' % (sf(Ls, 3), fa, fb),
    [P(1, 1, r'求能形成駐波的最低頻率。', r'Find the lowest frequency that forms a stationary wave.',
       r'$%d-%d=%d$ Hz（1A）' % (fb, fa, f1), r'$%d-%d=%d$ Hz (1A)' % (fb, fa, f1), '1A'),
     P(1, 1, r'頻率為 %d Hz 時，駐波有多少個波腹？' % fa, r'How many antinodes does the stationary wave at %d Hz have?' % fa,
       r'$\dfrac{%d}{%d}=%d$ 個（1A）' % (fa, f1, na), r'$\dfrac{%d}{%d}=%d$ (1A)' % (fa, f1, na), '1A'),
     P(2, 2, r'求弦線上的波速。', r'Find the wave speed on the string.',
       r'$f_1$ 時 $\lambda=2\times%s=%s$ m（1M）；$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (sf(Ls, 3), sf(2 * Ls, 3), f1, sf(2 * Ls, 3), sf(v, 3)),
       r'At $f_1$, $\lambda=2\times%s=%s$ m (1M); $v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (sf(Ls, 3), sf(2 * Ls, 3), f1, sf(2 * Ls, 3), sf(v, 3)), '1M+1A'),
     P(2, 2, r'求頻率為 %d Hz 時相鄰兩個波節的距離。' % fb, r'Find the distance between adjacent nodes at %d Hz.' % fb,
       r'波腹數目 $=\dfrac{%d}{%d}=%d$（1M）；距離 $=\dfrac{%s}{%d}=%s$ m（1A）' % (fb, f1, fb // f1, sf(Ls, 3), fb // f1, sf(Ls / (fb // f1), 3)),
       r'Number of antinodes $=\dfrac{%d}{%d}=%d$ (1M); distance $=\dfrac{%s}{%d}=%s$ m (1A)' % (fb, f1, fb // f1, sf(Ls, 3), fb // f1, sf(Ls / (fb // f1), 3)), '1M+1A')]))

# SQ16 難：6 段 → 4 段
Ls, f, n1, n2 = 1.6, 60, 6, 4
v1 = f * 2 * Ls / n1
v2 = f * 2 * Ls / n2
Q.append(sq(3,
    VP + r'振動器與滑輪之間的弦線長 %s m，振動器的頻率保持在 %d Hz。起初弦線上形成如下圖所示的駐波。之後把重物加重（重物愈重，波速愈大），弦線上的駐波先消失，然後陸續出現其他駐波圖樣。' % (g(Ls), f),
    VPe + r'The string between the vibrator and the pulley is %s m long, and the frequency is kept at %d Hz. At first the stationary wave shown below is formed. The weight is then increased (the heavier the weight, the larger the wave speed); the pattern disappears and other stationary wave patterns appear one after another.' % (g(Ls), f),
    [P(2, 2, r'求起初弦線上的波速。', r'Find the initial wave speed on the string.',
       r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m（1M）；$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (g(Ls), n1, sf(2 * Ls / n1, 3), f, sf(2 * Ls / n1, 3), sf(v1, 2)),
       r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m (1M); $v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (g(Ls), n1, sf(2 * Ls / n1, 3), f, sf(2 * Ls / n1, 3), sf(v1, 2)), '1M+1A'),
     P(1, 2, r'重物加重後，下一個出現的駐波有多少個波腹？', r'After the weight is increased, how many antinodes does the next stationary wave have?',
       r'5 個（波速增大，波長增大，段數減少 1）（1A）', r'5 (larger speed, longer wavelength, one fewer segment) (1A)', '1A'),
     P(2, 2, r'當駐波有 %d 個波腹時，求弦線上的波速。' % n2, r'Find the wave speed when the stationary wave has %d antinodes.' % n2,
       r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m（1M）；$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (g(Ls), n2, sf(2 * Ls / n2, 2), f, sf(2 * Ls / n2, 2), sf(v2, 2)),
       r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m (1M); $v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (g(Ls), n2, sf(2 * Ls / n2, 2), f, sf(2 * Ls / n2, 2), sf(v2, 2)), '1M+1A'),
     P(1, 2, r'要波速多大，弦線上才會形成只有 1 個波腹的駐波？', r'What wave speed is needed for a stationary wave with only 1 antinode?',
       r'$\lambda=%s$ m，$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (g(2 * Ls), f, g(2 * Ls), sf(f * 2 * Ls, 3)),
       r'$\lambda=%s$ m, $v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (g(2 * Ls), f, g(2 * Ls), sf(f * 2 * Ls, 3)), '1A')],
    **figs(swave, 6, 'vp', Ltxt='%s m' % g(Ls), ftxt='%d Hz' % f)))

# SQ17 難：波紋槽改變頻率
dn, f, f2 = 1.8, 12, 18
lam = 2 * dn
v = lam * f
Q.append(sq(3,
    r'在波紋槽中，直線水波垂直射向一塊平直的金屬障礙物，在障礙物前形成駐波。起波器的頻率為 %d Hz，相鄰兩條節線相距 %s cm。水深各處相同。' % (f, g(dn)),
    r'In a ripple tank, straight water waves are incident normally on a straight metal barrier and a stationary wave is formed in front of it. The frequency of the vibrator is %d Hz and adjacent nodal lines are %s cm apart. The water depth is uniform.' % (f, g(dn)),
    [P(2, 3, r'解釋為何水面上某些位置（節線）的水面不動。', r'Explain why the water surface stays still at certain positions (nodal lines).',
       r'在這些位置，入射波與反射波任何時刻都大小相等、方向相反（反相）（1）；發生相消干涉，合成位移恆為零（1）。',
       r'At these positions the incident and reflected waves are always equal and opposite (in antiphase) (1); they interfere destructively, so the resultant displacement is always zero (1).', '1+1'),
     P(2, 2, r'求水波的波速。', r'Find the speed of the water waves.',
       r'$\lambda=%s$ cm（1M）；$v=%d\times%s=%s$ cm s$^{-1}$（1A）' % (g(lam), f, g(lam), sf(v, 3)),
       r'$\lambda=%s$ cm (1M); $v=%d\times%s=%s$ cm s$^{-1}$ (1A)' % (g(lam), f, g(lam), sf(v, 3)), '1M+1A'),
     P(2, 2, r'起波器的頻率改為 %d Hz，水深不變。求相鄰兩條節線的新距離。' % f2, r'The frequency is changed to %d Hz with the water depth unchanged. Find the new distance between adjacent nodal lines.' % f2,
       r'$\lambda^{\prime}=\dfrac{%s}{%d}=%s$ cm（1M）；距離 $=%s$ cm（1A）' % (sf(v, 3), f2, sf(v / f2, 2), sf(v / f2 / 2, 2)),
       r'$\lambda^{\prime}=\dfrac{%s}{%d}=%s$ cm (1M); distance $=%s$ cm (1A)' % (sf(v, 3), f2, sf(v / f2, 2), sf(v / f2 / 2, 2)), '1M+1A')]))

# SQ18 難：數據表 L 與 n
f = 150
Ls_ = [0.40, 0.60, 0.80]
ns_ = [2, 3, 4]
half = 0.20
v = f * 2 * half
Q.append(sq(3,
    r'一條弦線的一端繫着頻率固定為 %d Hz 的振動器，弦線跨過一個可移動的支撐後由重物拉緊，波速不變。一名學生移動支撐，改變振動器與支撐之間的長度 $L$，記錄形成駐波時的 $L$ 及波腹數目 $n$，結果如下表所示。' % f,
    r'One end of a string is attached to a vibrator of fixed frequency %d Hz. The string passes over a movable support and is kept taut by a weight; the wave speed is constant. A student moves the support to change the length $L$ between the vibrator and the support, and records $L$ and the number of antinodes $n$ whenever a stationary wave is formed. The results are shown below.' % f,
    [P(2, 2, r'求弦線上的波的波長。', r'Find the wavelength of the waves on the string.',
       r'$\dfrac{\lambda}{2}=\dfrac{0.40}{2}=0.20$ m（1M）；$\lambda=0.40$ m（1A）', r'$\dfrac{\lambda}{2}=\dfrac{0.40}{2}=0.20$ m (1M); $\lambda=0.40$ m (1A)', '1M+1A'),
     P(1, 1, r'求弦線上的波速。', r'Find the wave speed on the string.',
       r'$v=%d\times0.40=%s$ m s$^{-1}$（1A）' % (f, g(v)), r'$v=%d\times0.40=%s$ m s$^{-1}$ (1A)' % (f, g(v)), '1A'),
     P(1, 1, r'預測形成有 5 個波腹的駐波時的 $L$。', r'Predict $L$ for a stationary wave with 5 antinodes.',
       r'$5\times0.20=1.00$ m（1A）', r'$5\times0.20=1.00$ m (1A)', '1A'),
     P(2, 3, r'解釋為何 $L=0.70$ m 時不會形成駐波。', r'Explain why no stationary wave is formed when $L=0.70$ m.',
       r'$\dfrac{0.70}{0.20}=3.5$（1）；$L$ 不是半波長的整數倍，兩端不能同時是波節（1）。',
       r'$\dfrac{0.70}{0.20}=3.5$ (1); $L$ is not a whole number of half-wavelengths, so both ends cannot be nodes (1).', '1+1')],
    fig_zh=table('zh', [('$L$ / m', ['0.40', '0.60', '0.80']), ('$n$', ['2', '3', '4'])], hw=1.6),
    fig_en=table('en', [('$L$ / m', ['0.40', '0.60', '0.80']), ('$n$', ['2', '3', '4'])], hw=1.6)))

# SQ19 難：λ–1/f 線圖
Ls = 0.75
v = 45
fs = [60, 90, 120, 150, 180]
inv = [1 / x for x in fs]
lams = [v / x for x in fs]
Q.append(sq(3,
    r'一條長 %s m 的弦線兩端固定。一名學生量度弦線上形成駐波時的頻率 $f$ 及相鄰兩個波節的距離 $d$，求得波長 $\lambda=2d$，並繪出 $\lambda$ 對 $\dfrac{1}{f}$ 的線圖，如下圖所示。' % g(Ls),
    r'A string of length %s m is fixed at both ends. A student measures the frequency $f$ and the distance $d$ between adjacent nodes whenever a stationary wave is formed, obtains the wavelength $\lambda=2d$, and plots $\lambda$ against $\dfrac{1}{f}$ as shown.' % g(Ls),
    [P(2, 2, r'利用線圖求弦線上的波速。', r'Use the graph to find the wave speed on the string.',
       r'斜率 $=\dfrac{0.75}{1/60}$（任何兩點，1M）$=%d$ m s$^{-1}$（1A）' % v,
       r'Slope $=\dfrac{0.75}{1/60}$ (any two points, 1M) $=%d$ m s$^{-1}$ (1A)' % v, '1M+1A'),
     P(2, 2, r'寫出能在這條弦線上形成駐波的最低頻率，並解釋。', r'State the lowest frequency that can form a stationary wave on this string, and explain.',
       r'最長波長 $=2L=1.50$ m（1）；$f=\dfrac{45}{1.50}=30$ Hz（1A）', r'Longest wavelength $=2L=1.50$ m (1); $f=\dfrac{45}{1.50}=30$ Hz (1A)', '1+1A'),
     P(2, 2, r'線圖上 $\dfrac{1}{f}=\dfrac{1}{90}$ s 的一點對應的駐波有多少個波腹？', r'How many antinodes does the stationary wave corresponding to the point $\dfrac{1}{f}=\dfrac{1}{90}$ s have?',
       r'$\lambda=\dfrac{45}{90}=0.50$ m（1M）；$\dfrac{0.75}{0.25}=3$ 個（1A）', r'$\lambda=\dfrac{45}{90}=0.50$ m (1M); $\dfrac{0.75}{0.25}=3$ (1A)', '1M+1A')],
    fig_zh=lgraph('zh', [x * 1000 for x in inv], lams, 20, 1.0, 4, 0.2, r'$\dfrac{1}{f}$ / $10^{-3}$ s', r'$\lambda$ / m', nx=10, ny=10, sq=0.6, yfmt='%.1f'),
    fig_en=lgraph('en', [x * 1000 for x in inv], lams, 20, 1.0, 4, 0.2, r'$\dfrac{1}{f}$ / $10^{-3}$ s', r'$\lambda$ / m', nx=10, ny=10, sq=0.6, yfmt='%.1f')))

# SQ20 中：弦 0.60 m, 90 m/s
Ls, v = 0.60, 90
f1 = v / (2 * Ls)
Q.append(sq(2,
    r'一條長 %s m 的弦線兩端固定，弦線上的波速為 %d m s$^{-1}$。' % (sf(Ls, 2), v),
    r'A string of length %s m is fixed at both ends. The wave speed on the string is %d m s$^{-1}$.' % (sf(Ls, 2), v),
    [P(2, 2, r'求能在弦線上形成駐波的最低頻率。', r'Find the lowest frequency that forms a stationary wave on the string.',
       r'$\lambda=2\times%s=%s$ m（1M）；$f=\dfrac{%d}{%s}=%s$ Hz（1A）' % (sf(Ls, 2), sf(2 * Ls, 2), v, sf(2 * Ls, 2), g(f1)),
       r'$\lambda=2\times%s=%s$ m (1M); $f=\dfrac{%d}{%s}=%s$ Hz (1A)' % (sf(Ls, 2), sf(2 * Ls, 2), v, sf(2 * Ls, 2), g(f1)), '1M+1A'),
     P(2, 3, r'振動器以 %s Hz 振動。描述弦線上駐波的形狀，並寫出波節（包括兩端）及波腹的數目。' % g(3 * f1), r'The vibrator vibrates at %s Hz. Describe the shape of the stationary wave and state the numbers of nodes (including both ends) and antinodes.' % g(3 * f1),
       r'$\dfrac{%s}{%s}=3$，弦線分成 3 段（1）；4 個波節、3 個波腹（1）' % (g(3 * f1), g(f1)),
       r'$\dfrac{%s}{%s}=3$, the string vibrates in 3 segments (1); 4 nodes and 3 antinodes (1)' % (g(3 * f1), g(f1)), '1+1'),
     P(1, 1, r'在 (b) 的情況下，求相鄰兩個波節的距離。', r'In the situation of (b), find the distance between adjacent nodes.',
       r'$\dfrac{%s}{3}=%s$ m（1A）' % (sf(Ls, 2), sf(Ls / 3, 2)), r'$\dfrac{%s}{3}=%s$ m (1A)' % (sf(Ls, 2), sf(Ls / 3, 2)), '1A')]))

# =====================================================================
# 駐波的粒子運動：SQ（10）
# =====================================================================
T = 'sparticle'

# PS1 易：比較行進波與駐波
Q.append(sq(1,
    r'一條長繩上可以產生行進波，也可以形成駐波。',
    r'Both travelling waves and stationary waves can be produced on a long rope.',
    [P(1, 2, r'比較兩種波上各粒子的振幅。', r'Compare the amplitudes of the particles in the two kinds of wave.',
       r'行進波：所有粒子振幅相同；駐波：振幅由波節的零至波腹的最大值，各處不同（1）。',
       r'Travelling wave: all particles have the same amplitude; stationary wave: amplitude varies from zero at nodes to a maximum at antinodes (1).', '1'),
     P(2, 3, r'比較兩種波上鄰近粒子的相位關係。', r'Compare the phase relationships of neighbouring particles in the two kinds of wave.',
       r'行進波：鄰近粒子的相位逐點不同（1）；駐波：相鄰兩個波節之間的粒子同相，相鄰兩段的粒子反相（1）。',
       r'Travelling wave: the phase changes from point to point (1); stationary wave: particles between two adjacent nodes are in phase, and those in adjacent segments are in antiphase (1).', '1+1'),
     P(1, 2, r'哪一種波會把能量沿繩傳遞？', r'Which kind of wave transfers energy along the rope?',
       r'行進波（1）', r'The travelling wave (1)', '1')]))

# PS2 中：三段弦線，P Q R
Tp = 0.04
Q.append(sq(2,
    r'一條兩端固定的弦線上形成周期為 %s s 的駐波。下圖顯示弦線在 $t=0$ 時的形狀（實線），此時所有粒子都處於最大位移；虛線顯示另一個極端位置。P、Q、R 是弦線上的粒子，波腹粒子的振幅為 2.0 cm，R 位於第 3 段的波腹。' % g(Tp),
    r'A stationary wave of period %s s is formed on a string fixed at both ends. The figure shows the shape of the string at $t=0$ (solid line), when all particles are at maximum displacement; the dashed line shows the other extreme position. P, Q and R are particles on the string. The amplitude at an antinode is 2.0 cm, and R is at the antinode of the 3rd segment.' % g(Tp),
    [P(2, 2, r'寫出 P 與 Q、P 與 R 的相位關係。', r'State the phase relationship between P and Q, and between P and R.',
       r'P 與 Q：反相（1）；P 與 R：同相（1）', r'P and Q: antiphase (1); P and R: in phase (1)', '1+1'),
     P(1, 2, r'描述弦線在 $t=0.01$ s 時的形狀。', r'Describe the shape of the string at $t=0.01$ s.',
       r'$0.01$ s $=\dfrac{T}{4}$，所有粒子在平衡位置，弦線成一直線（1）', r'$0.01$ s $=\dfrac{T}{4}$: all particles are at equilibrium and the string is straight (1)', '1'),
     P(2, 2, r'求 R 在 $t=0.02$ s 及 $t=0.05$ s 時的位移（取向上為正）。', r'Find the displacement of R at $t=0.02$ s and at $t=0.05$ s (upward positive).',
       r'$t=0.02$ s $=\dfrac{T}{2}$：$-2.0$ cm（1A）；$t=0.05$ s $=T+\dfrac{T}{4}$：0（1A）', r'$t=0.02$ s $=\dfrac{T}{2}$: $-2.0$ cm (1A); $t=0.05$ s $=T+\dfrac{T}{4}$: 0 (1A)', '1A+1A')],
    **figs(swave, 3, 'ww', pts=[(0.3, 'P'), (1.4, 'Q'), (2.5, 'R')])))

# PS3 中：某一刻的運動方向
Q.append(sq(2,
    VW + r'弦線上形成駐波。下圖顯示弦線在某一刻的形狀（實線），灰色虛線顯示弦線振動的範圍。在這一刻，粒子 P 正向下運動。',
    VWe + r'A stationary wave is formed. The figure shows the shape of the string at a certain instant (solid line); the grey dashed lines show the range of vibration. At this instant particle P is moving downwards.',
    [P(2, 2, r'寫出粒子 Q 和 R 在這一刻的運動方向。', r'State the directions of motion of particles Q and R at this instant.',
       r'Q：向上（1）；R：向下（1）', r'Q: upwards (1); R: downwards (1)', '1+1'),
     P(2, 3, r'一名學生說：「Q 右邊的粒子位置較低，所以 Q 會向下移動。」指出這說法的錯誤。', r'A student says, ‘The particle to the right of Q is lower, so Q will move downwards.’ Point out the mistake in this statement.',
       r'這是判斷行進波粒子運動的方法，不適用於駐波（1）；駐波中同一段的粒子同相，相鄰兩段的粒子反相；Q 與 P 在相鄰兩段，P 向下，所以 Q 向上（1）。',
       r'This method is for travelling waves and does not apply to stationary waves (1); in a stationary wave particles in the same segment are in phase and adjacent segments are in antiphase; Q and P are in adjacent segments and P moves down, so Q moves up (1).', '1+1'),
     P(1, 2, r'粒子 S 位於 P 與 Q 之間的波節。描述 S 的運動。', r'Particle S is at the node between P and Q. Describe the motion of S.',
       r'S 永遠靜止不動（1）', r'S is always at rest (1)', '1')],
    **figs(swave, 3, 'vw', c=-0.5, pts=[(0.4, 'P'), (1.6, 'Q', 'below'), (2.45, 'R'), (1.0, 'S', 'below right')])))

# PS4 中：粒子移動距離與波形
A0, f, lam = 4.0, 30, 0.50
Q.append(sq(2,
    r'一條繩上形成頻率為 %d Hz 的駐波，波腹粒子的振幅為 %s cm，形成駐波的行進波的波長為 %s m。' % (f, sf(A0, 2), sf(lam, 2)),
    r'A stationary wave of frequency %d Hz is formed on a rope. The amplitude at an antinode is %s cm, and the wavelength of the travelling waves forming it is %s m.' % (f, sf(A0, 2), sf(lam, 2)),
    [P(2, 2, r'求一個波腹粒子在 1 s 內移動的總距離。', r'Find the total distance travelled by a particle at an antinode in 1 s.',
       r'每個周期 $4A=%s$ cm（1M）；$%d\times%s=%s$ cm $=%s$ m（1A）' % (g(4 * A0), f, g(4 * A0), g(4 * A0 * f), sf(4 * A0 * f / 100, 2)),
       r'$4A=%s$ cm per period (1M); $%d\times%s=%s$ cm $=%s$ m (1A)' % (g(4 * A0), f, g(4 * A0), g(4 * A0 * f), sf(4 * A0 * f / 100, 2)), '1M+1A'),
     P(1, 1, r'一個波節粒子在 1 s 內移動了多少距離？', r'How far does a particle at a node travel in 1 s?',
       r'0（1A）', r'0 (1A)', '1A'),
     P(2, 3, r'形成駐波的行進波的波速是 %s m s$^{-1}$。駐波的波形是否以這速率沿繩移動？解釋你的答案。' % sf(f * lam, 2), r'The speed of the travelling waves forming the stationary wave is %s m s$^{-1}$. Does the waveform of the stationary wave move along the rope at this speed? Explain your answer.' % sf(f * lam, 2),
       r'不會（1）。波節和波腹的位置固定不變，波形不沿繩前進（1）。',
       r'No (1). The positions of the nodes and antinodes are fixed, so the waveform does not advance along the rope (1).', '1+1')]))

# PS5 中：位移–時間線圖（波腹粒子 X）
A0, Tp = 2.0, 0.2


def dtone(L, amp_txt, T_txt):
    t = TX[L]
    b = PIC
    w, h = 6.4, 0.9
    b += r'\draw[->] (0,0) -- (%.2f,0) node[right] {%s / s};' % (w + 0.3, t['time'])
    b += r'\draw[->] (0,%.2f) -- (0,%.2f) node[above] {%s / cm};' % (-h - 0.3, h + 0.45, t['disp'])
    m = 120
    cs = ' '.join('(%.3f,%.3f)' % (w * j / m, h * math.cos(2 * math.pi * 2 * j / m)) for j in range(m + 1))
    b += r'\draw[thick] plot[smooth] coordinates {%s};' % cs
    for k in range(1, 5):
        x = w * k / 4
        b += r'\draw (%.3f,-0.06) -- (%.3f,0.06); \node[below,font=\footnotesize] at (%.3f,-0.06) {%s};' % (x, x, x, g(Tp * k / 2))
    b += r'\draw (-0.08,%.2f) -- (0.08,%.2f) node[pos=0,left,font=\footnotesize] {%s};' % (h, h, amp_txt)
    b += r'\draw (-0.08,%.2f) -- (0.08,%.2f) node[pos=0,left,font=\footnotesize] {$-$%s};' % (-h, -h, amp_txt)
    b += r'\draw[gray,densely dotted] (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f);' % (h, w, h, -h, w, -h)
    return b + END


Q.append(sq(2,
    r'一條繩上形成駐波。下圖顯示繩上一個波腹粒子 X 的位移–時間關係線圖。',
    r'A stationary wave is formed on a rope. The graph shows the displacement–time graph of a particle X at an antinode.',
    [P(1, 1, r'求駐波的頻率。', r'Find the frequency of the stationary wave.',
       r'$T=%s$ s，$f=%s$ Hz（1A）' % (g(Tp), g(1 / Tp)), r'$T=%s$ s, $f=%s$ Hz (1A)' % (g(Tp), g(1 / Tp)), '1A'),
     P(2, 2, r'粒子 Y 是相鄰一段的波腹粒子。描述 Y 的位移–時間關係線圖與 X 的有何異同。', r'Particle Y is at the antinode of the adjacent segment. Describe how the displacement–time graph of Y compares with that of X.',
       r'周期（頻率）及振幅相同（1）；Y 與 X 反相，即線圖上下倒轉（$t=0$ 時由 $-2.0$ cm 開始）（1）。',
       r'Same period (frequency) and amplitude (1); Y is in antiphase with X, so the graph is inverted (starting at $-2.0$ cm at $t=0$) (1).', '1+1'),
     P(2, 2, r'粒子 Z 與 X 在同一段，但較接近波節。描述 Z 的位移–時間關係線圖與 X 的有何異同。', r'Particle Z is in the same segment as X but closer to a node. Describe how the displacement–time graph of Z compares with that of X.',
       r'周期相同，並且同相（同時到達最大位移）（1）；振幅較小（1）。',
       r'Same period and in phase (reaching maximum displacement at the same time) (1); smaller amplitude (1).', '1+1')],
    fig_zh=dtone('zh', '2.0', ''), fig_en=dtone('en', '2.0', '')))

# PS6 中：能量
Q.append(sq(2,
    VW + r'弦線上形成駐波。',
    VWe + r'A stationary wave is formed on the string.',
    [P(2, 3, r'解釋為何駐波不會把能量沿弦線由振動器傳到牆壁。', r'Explain why a stationary wave does not transfer energy along the string from the vibrator to the wall.',
       r'波節的粒子永遠靜止（1）；能量不能越過波節，只在每段內的粒子之間轉換（動能與勢能互相轉換）（1）。',
       r'Particles at the nodes are always at rest (1); energy cannot pass through the nodes and is only exchanged within each segment (between kinetic and potential energy) (1).', '1+1'),
     P(2, 3, r'描述在一個周期內，弦線上的能量形式如何改變。', r'Describe how the form of energy of the string changes within one period.',
       r'弦線位移最大時，所有粒子瞬時靜止，能量全是（彈性）勢能（1）；弦線成一直線時，粒子速率最大，能量全是動能，兩者不斷互相轉換（1）。',
       r'At maximum displacement all particles are momentarily at rest and the energy is all (elastic) potential energy (1); when the string is straight the particles move fastest and the energy is all kinetic; the two keep converting into each other (1).', '1+1')]))

# PS7 中：4 段，相位及最快粒子
Q.append(sq(2,
    r'一條兩端固定的弦線上形成駐波。下圖顯示弦線上所有粒子都處於最大位移的一刻（實線），虛線顯示另一個極端位置。A、B、C、D 是弦線上的粒子，其中 B 和 D 位於波腹。',
    r'A stationary wave is formed on a string fixed at both ends. The figure shows the instant when all particles are at maximum displacement (solid line); the dashed line shows the other extreme position. A, B, C and D are particles on the string; B and D are at antinodes.',
    [P(2, 2, r'哪些粒子與 A 同相？哪些與 A 反相？', r'Which particles are in phase with A? Which are in antiphase with A?',
       r'同相：B、D（1）；反相：C（1）', r'In phase: B, D (1); antiphase: C (1)', '1+1'),
     P(2, 2, r'四分之一個周期後，弦線成一直線。在這一刻，哪一個（些）粒子的速率最大？它（們）向哪個方向移動？', r'A quarter of a period later the string is straight. At this instant, which particle(s) move fastest, and in which direction(s)?',
       r'B 和 D（波腹）速率最大（1）；B 和 D 都向下移動（1）。',
       r'B and D (antinodes) move fastest (1); both B and D move downwards (1).', '1+1')],
    **figs(swave, 4, 'ww', pts=[(0.25, 'A'), (0.5, 'B'), (1.35, 'C'), (2.5, 'D')])))

# PS8 難：疊加說明波節不動
lam, amp = 1.2, 1.0
Q.append(sq(3,
    r'一列入射波沿繩向右傳播，其反射波向左傳播，兩者的波長都是 %s m，振幅都是 %s cm。下圖顯示某一刻兩列波的位移–位置關係線圖。兩列波疊加形成駐波。' % (sf(lam, 2), sf(amp, 2)),
    r'An incident wave travels to the right along a rope and its reflected wave travels to the left. Both have a wavelength of %s m and an amplitude of %s cm. The graph shows the displacement–position graphs of the two waves at a certain instant. The two waves superpose to form a stationary wave.' % (sf(lam, 2), sf(amp, 2)),
    [P(2, 2, r'寫出這一刻在位置 0.3 m 及 0.6 m 的合成位移。', r'State the resultant displacements at positions 0.3 m and 0.6 m at this instant.',
       r'0.3 m：$0+0=0$（1A）；0.6 m：$(-1.0)+1.0=0$（1A）', r'0.3 m: $0+0=0$ (1A); 0.6 m: $(-1.0)+1.0=0$ (1A)', '1A+1A'),
     P(1, 2, r'描述這一刻整條繩的形狀。', r'Describe the shape of the whole rope at this instant.',
       r'兩列波在各點的位移大小相等、方向相反，合成位移處處為零，繩成一直線（1）。', r'The two displacements are equal and opposite everywhere, so the resultant is zero everywhere and the rope is straight (1).', '1'),
     P(2, 3, r'位置 0.6 m 是一個波節。解釋為何這點任何時刻都不動。', r'Position 0.6 m is a node. Explain why this point never moves.',
       r'在這點，兩列波的位移任何時刻都大小相等、方向相反（兩列波在該點反相）（1）；合成位移恆為零，所以永遠不動（1）。',
       r'At this point the displacements of the two waves are always equal and opposite (the waves are in antiphase there) (1); the resultant is always zero, so the point never moves (1).', '1+1')],
    fig_zh=twowave('zh', lam, 1.2, amp, -0.25, 0.25, marks=(0.3, 0.6, 0.9, 1.2)),
    fig_en=twowave('en', lam, 1.2, amp, -0.25, 0.25, marks=(0.3, 0.6, 0.9, 1.2))))
# 檢查：y1 = sin(2π(x/λ+0.25)), y2 = sin(2π(x/λ−0.25)) → y1 + y2 = 0
for _x in (0.3, 0.6, 0.17):
    _y1 = math.sin(2 * math.pi * (_x / lam + 0.25)); _y2 = math.sin(2 * math.pi * (_x / lam - 0.25))
    assert abs(_y1 + _y2) < 1e-9
assert abs(math.sin(2 * math.pi * (0.3 / lam + 0.25))) < 1e-9 and abs(math.sin(2 * math.pi * (0.6 / lam + 0.25)) + 1) < 1e-9
# 駐波：y1+y2 = 2A sin(2πx/λ) cos(...)，波節在 x = 0, 0.6, 1.2 m
assert abs(math.sin(2 * math.pi * 0.6 / lam)) < 1e-9

# PS9 難：兩粒子的位移–時間線圖
def dttwo(L):
    t = TX[L]
    b = PIC
    w, h = 6.4, 1.0
    b += r'\draw[->] (0,0) -- (%.2f,0) node[right] {%s / s};' % (w + 0.3, t['time'])
    b += r'\draw[->] (0,%.2f) -- (0,%.2f) node[above] {%s / cm};' % (-h - 0.3, h + 0.45, t['disp'])
    m = 120
    c1 = ' '.join('(%.3f,%.3f)' % (w * j / m, h * math.sin(2 * math.pi * 2 * j / m)) for j in range(m + 1))
    c2 = ' '.join('(%.3f,%.3f)' % (w * j / m, -0.5 * h * math.sin(2 * math.pi * 2 * j / m)) for j in range(m + 1))
    b += r'\draw[thick] plot[smooth] coordinates {%s};' % c1 + r'\draw[thick,dashed] plot[smooth] coordinates {%s};' % c2
    for k in range(1, 5):
        x = w * k / 4
        b += r'\draw (%.3f,-0.06) -- (%.3f,0.06); \draw[gray!70,densely dotted] (%.3f,0) -- (%.3f,%.3f); \node[below,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, x, x, x, -h - 0.1, x, -h - 0.1, '%.2f' % (0.25 * k))
    for yy, s_ in ((h, '3.0'), (0.5 * h, '1.5'), (-0.5 * h, '$-$1.5'), (-h, '$-$3.0')):
        b += r'\draw (-0.08,%.2f) -- (0.08,%.2f) node[pos=0,left,font=\footnotesize] {%s};' % (yy, yy, s_)
    b += r'\draw[thick] (0.4,%.2f) -- ++(0.7,0) node[right,font=\footnotesize] {%s};' % (-h - 1.0, '粒子 A' if L == 'zh' else 'particle A')
    b += r'\draw[thick,dashed] (3.4,%.2f) -- ++(0.7,0) node[right,font=\footnotesize] {%s};' % (-h - 1.0, '粒子 B' if L == 'zh' else 'particle B')
    return b + END


Q.append(sq(3,
    r'下圖顯示同一條繩上兩個粒子 A 和 B 的位移–時間關係線圖。繩上的波的波長為 0.80 m。',
    r'The graph shows the displacement–time graphs of two particles A and B on the same rope. The wavelength of the waves on the rope is 0.80 m.',
    [P(1, 1, r'寫出 A 和 B 振動的周期及兩者的相位關係。', r'State the period of vibration of A and B and their phase relationship.',
       r'周期 0.50 s，A 與 B 反相（1A）', r'Period 0.50 s; A and B are in antiphase (1A)', '1A'),
     P(2, 3, r'一名學生認為繩上的波是行進波。解釋為何這不可能。', r'A student thinks the wave on the rope is a travelling wave. Explain why this is impossible.',
       r'行進波上所有粒子的振幅相同（1）；A 和 B 的振幅不同（3.0 cm 及 1.5 cm），所以是駐波（1）。',
       r'All particles on a travelling wave have the same amplitude (1); A and B have different amplitudes (3.0 cm and 1.5 cm), so it is a stationary wave (1).', '1+1'),
     P(2, 3, r'已知 A 位於波腹。解釋為何 A 和 B 之間的距離必定大於 0.20 m。', r'A is known to be at an antinode. Explain why the distance between A and B must be greater than 0.20 m.',
       r'B 與 A 反相，所以 B 與 A 不在同一段，兩者之間最少有一個波節；A 至最近的波節相距 $\dfrac{\lambda}{4}=\dfrac{0.80}{4}=0.20$ m（1）。B 的振幅不是零，不在波節上，所以 B 在該波節之外，A 和 B 相距多於 0.20 m（1）。',
       r'B is in antiphase with A, so it is not in the same segment and there is at least one node between them; A is $\dfrac{\lambda}{4}=\dfrac{0.80}{4}=0.20$ m from its nearest node (1). B has a non-zero amplitude, so it is not at a node and lies beyond that node; A and B are more than 0.20 m apart (1).', '1+1')],
    fig_zh=dttwo('zh'), fig_en=dttwo('en')))

# PS10 難：跳繩式 3 段
f, A0, tt = 2.4, 12, 5
Q.append(sq(3,
    r'一條長繩兩端固定，以 %s Hz 振動，形成有 3 個波腹的駐波，波腹粒子的振幅為 %d cm。在 $t=0$ 時，繩上所有粒子都處於最大位移。' % (g(f), A0),
    r'A long rope fixed at both ends vibrates at %s Hz, forming a stationary wave with 3 antinodes. The amplitude at an antinode is %d cm. At $t=0$, all particles are at maximum displacement.' % (g(f), A0),
    [P(2, 2, r'求繩第一次成一直線的時間。', r'Find the time when the rope first becomes straight.',
       r'$T=\dfrac{1}{%s}=%s$ s（1M）；$\dfrac{T}{4}=%s$ s（1A）' % (g(f), sf(1 / f, 3), sf(1 / f / 4, 3)),
       r'$T=\dfrac{1}{%s}=%s$ s (1M); $\dfrac{T}{4}=%s$ s (1A)' % (g(f), sf(1 / f, 3), sf(1 / f / 4, 3)), '1M+1A'),
     P(2, 2, r'求一個波腹粒子在首 %d s 內移動的總距離。' % tt, r'Find the total distance travelled by a particle at an antinode in the first %d s.' % tt,
       r'%d s 內振動 $%s\times%d=%d$ 次（1M）；距離 $=%d\times4\times%d=%d$ cm $=%s$ m（1A）' % (tt, g(f), tt, round(f * tt), round(f * tt), A0, round(f * tt) * 4 * A0, sf(round(f * tt) * 4 * A0 / 100, 3)),
       r'Number of oscillations in %d s $=%s\times%d=%d$ (1M); distance $=%d\times4\times%d=%d$ cm $=%s$ m (1A)' % (tt, g(f), tt, round(f * tt), round(f * tt), A0, round(f * tt) * 4 * A0, sf(round(f * tt) * 4 * A0 / 100, 3)), '1M+1A'),
     P(2, 3, r'在第 1 段及第 2 段的波腹粒子之間，任何時刻的鉛垂距離最大是多少？在哪些時刻出現？', r'What is the maximum vertical separation at any instant between the antinode particles of the 1st and 2nd segments? At what times does it occur?',
       r'兩者反相，最大距離 $=2\times%d=%d$ cm（1A）；在弦線位移最大時，即 $t=0$、$\dfrac{T}{2}$、$T$……（每隔 %s s）（1）。' % (A0, 2 * A0, sf(1 / f / 2, 3)),
       r'They are in antiphase, so the maximum separation is $2\times%d=%d$ cm (1A); it occurs when the rope is at maximum displacement, i.e. $t=0$, $\dfrac{T}{2}$, $T$, ... (every %s s) (1).' % (A0, 2 * A0, sf(1 / f / 2, 3)), '1A+1')]))
assert abs(f * tt - 12) < 1e-9

# =====================================================================
# 駐波的形成與計算：S（13）
# =====================================================================
T = 'standing'

# S1 易
dn, f = 0.15, 120
Q.append(s(1, 2, 3,
    r'一條弦線上形成駐波，振動器的頻率為 %d Hz，相鄰兩個波節相距 %s m。求弦線上的波速。' % (f, sf(dn, 2)),
    r'A stationary wave is formed on a string. The frequency of the vibrator is %d Hz and adjacent nodes are %s m apart. Find the wave speed on the string.' % (f, sf(dn, 2)),
    r'$\lambda=2\times%s=%s$ m（1M）\\$v=f\lambda=%d\times%s=%s$ m s$^{-1}$（1A）' % (sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(f * 2 * dn, 2)),
    r'$\lambda=2\times%s=%s$ m (1M)\\$v=f\lambda=%d\times%s=%s$ m s$^{-1}$ (1A)' % (sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(f * 2 * dn, 2))))

# S2 易
Ls, f1 = 0.75, 64
Q.append(s(1, 2, 3,
    r'一條長 %s m 的弦線兩端固定，形成只有一個波腹的駐波，頻率為 %d Hz。求弦線上的波速。' % (sf(Ls, 2), f1),
    r'A string of length %s m is fixed at both ends and forms a stationary wave with only one antinode at %d Hz. Find the wave speed on the string.' % (sf(Ls, 2), f1),
    r'$\lambda=2\times%s=%s$ m（1M）\\$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (sf(Ls, 2), sf(2 * Ls, 2), f1, sf(2 * Ls, 2), sf(f1 * 2 * Ls, 2)),
    r'$\lambda=2\times%s=%s$ m (1M)\\$v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (sf(Ls, 2), sf(2 * Ls, 2), f1, sf(2 * Ls, 2), sf(f1 * 2 * Ls, 2))))

# S3 易
Ls, n = 2.0, 5
Q.append(s(1, 2, 2,
    r'一條長 %s m、兩端固定的弦線上形成有 %d 個波腹的駐波。求弦線上的波的波長。' % (sf(Ls, 2), n),
    r'A stationary wave with %d antinodes is formed on a string of length %s m fixed at both ends. Find the wavelength of the waves on the string.' % (n, sf(Ls, 2)),
    r'$%d\times\dfrac{\lambda}{2}=%s$（1M）\\$\lambda=%s$ m（1A）' % (n, sf(Ls, 2), sf(2 * Ls / n, 2)),
    r'$%d\times\dfrac{\lambda}{2}=%s$ (1M)\\$\lambda=%s$ m (1A)' % (n, sf(Ls, 2), sf(2 * Ls / n, 2))))

# S4 易
dna, v = 6.0, 4.8
lam = 4 * dna / 100
Q.append(s(1, 2, 3,
    r'一條長彈簧上形成駐波，一個波節與相鄰的波腹相距 %s cm。彈簧上的波速為 %s m s$^{-1}$。求駐波的頻率。' % (sf(dna, 2), g(v)),
    r'A stationary wave is formed on a long spring. A node and its adjacent antinode are %s cm apart. The wave speed on the spring is %s m s$^{-1}$. Find the frequency of the stationary wave.' % (sf(dna, 2), g(v)),
    r'$\lambda=4\times%s=%s$ cm $=%s$ m（1M）\\$f=\dfrac{%s}{%s}=%s$ Hz（1A）' % (sf(dna, 2), g(lam * 100), g(lam), g(v), g(lam), sf(v / lam, 2)),
    r'$\lambda=4\times%s=%s$ cm $=%s$ m (1M)\\$f=\dfrac{%s}{%s}=%s$ Hz (1A)' % (sf(dna, 2), g(lam * 100), g(lam), g(v), g(lam), sf(v / lam, 2))))
assert sf(v / lam, 2) == '20'

# S5 易
v, f = 150, 250
Q.append(s(1, 2, 3,
    r'一條弦線上的波速為 %d m s$^{-1}$。振動器以 %d Hz 振動時，弦線上形成駐波。求相鄰兩個波節的距離。' % (v, f),
    r'The wave speed on a string is %d m s$^{-1}$. When the vibrator vibrates at %d Hz, a stationary wave is formed. Find the distance between adjacent nodes.' % (v, f),
    r'$\lambda=\dfrac{%d}{%d}=%s$ m（1M）\\距離 $=\dfrac{\lambda}{2}=%s$ m（1A）' % (v, f, sf(v / f, 2), sf(v / f / 2, 2)),
    r'$\lambda=\dfrac{%d}{%d}=%s$ m (1M)\\distance $=\dfrac{\lambda}{2}=%s$ m (1A)' % (v, f, sf(v / f, 2), sf(v / f / 2, 2))))

# S6 易
span, nl = 10.5, 8
Q.append(s(1, 2, 3,
    r'在波紋槽中，直線水波被一塊平直的障礙物反射，形成駐波。由第 1 條節線至第 %d 條節線的距離是 %s cm。求水波的波長。' % (nl, g(span)),
    r'In a ripple tank, straight water waves are reflected by a straight barrier and form a stationary wave. The distance from the 1st nodal line to the %dth nodal line is %s cm. Find the wavelength of the water waves.' % (nl, g(span)),
    r'%d 個間距：$\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ cm（1M）\\$\lambda=%s$ cm（1A）' % (nl - 1, g(span), nl - 1, g(span / (nl - 1)), g(2 * span / (nl - 1))),
    r'%d spacings: $\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ cm (1M)\\$\lambda=%s$ cm (1A)' % (nl - 1, g(span), nl - 1, g(span / (nl - 1)), g(2 * span / (nl - 1)))))

# S7 中
Ls, v, n = 1.8, 54, 4
Q.append(s(2, 2, 3,
    r'一條長 %s m 的弦線兩端固定，弦線上的波速為 %d m s$^{-1}$。要在弦線上形成有 %d 個波腹的駐波，振動器的頻率應是多少？' % (g(Ls), v, n),
    r'A string of length %s m is fixed at both ends and the wave speed on it is %d m s$^{-1}$. What frequency of the vibrator is needed to form a stationary wave with %d antinodes?' % (g(Ls), v, n),
    r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m（1M）\\$f=\dfrac{%d}{%s}=%s$ Hz（1A）' % (g(Ls), n, sf(2 * Ls / n, 2), v, sf(2 * Ls / n, 2), sf(v / (2 * Ls / n), 2)),
    r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m (1M)\\$f=\dfrac{%d}{%s}=%s$ Hz (1A)' % (g(Ls), n, sf(2 * Ls / n, 2), v, sf(2 * Ls / n, 2), sf(v / (2 * Ls / n), 2))))

# S8 中
Ls, fa, fb = 0.90, 75, 100
f1 = fb - fa
Q.append(s(2, 3, 4,
    r'一條長 %s m、兩端固定的弦線，在 %d Hz 及 %d Hz 時相繼形成駐波，兩者之間沒有其他駐波。求弦線上的波速。' % (sf(Ls, 2), fa, fb),
    r'A string of length %s m fixed at both ends forms stationary waves successively at %d Hz and %d Hz, with none in between. Find the wave speed on the string.' % (sf(Ls, 2), fa, fb),
    r'$f_1=%d-%d=%d$ Hz（1M）\\$f_1$ 時 $\lambda=2\times%s=%s$ m（1M）\\$v=%d\times%s=%s$ m s$^{-1}$（1A）' % (fb, fa, f1, sf(Ls, 2), sf(2 * Ls, 2), f1, sf(2 * Ls, 2), sf(f1 * 2 * Ls, 2)),
    r'$f_1=%d-%d=%d$ Hz (1M)\\at $f_1$, $\lambda=2\times%s=%s$ m (1M)\\$v=%d\times%s=%s$ m s$^{-1}$ (1A)' % (fb, fa, f1, sf(Ls, 2), sf(2 * Ls, 2), f1, sf(2 * Ls, 2), sf(f1 * 2 * Ls, 2))))

# S9 中
L1, n1, L2 = 1.2, 3, 2.0
Q.append(s(2, 2, 3,
    r'振動器以固定頻率帶動一條弦線，弦線的振動部分長 %s m 時形成有 %d 個波腹的駐波。把振動部分的長度改為 %s m（頻率及波速不變），弦線上再次形成駐波。新的駐波有多少個波腹？' % (g(L1), n1, sf(L2, 2)),
    r'A vibrator of fixed frequency drives a string. When the vibrating part is %s m long, a stationary wave with %d antinodes is formed. The vibrating length is changed to %s m (frequency and speed unchanged) and a stationary wave is formed again. How many antinodes does the new stationary wave have?' % (g(L1), n1, sf(L2, 2)),
    r'$\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ m（1M）\\$\dfrac{%s}{%s}=%d$ 個波腹（1A）' % (g(L1), n1, g(L1 / n1), sf(L2, 2), g(L1 / n1), round(L2 / (L1 / n1))),
    r'$\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ m (1M)\\$\dfrac{%s}{%s}=%d$ antinodes (1A)' % (g(L1), n1, g(L1 / n1), sf(L2, 2), g(L1 / n1), round(L2 / (L1 / n1)))))
assert abs(L2 / (L1 / n1) - 5) < 1e-9

# S10 中
n1, fa, n2 = 3, 84, 7
Q.append(s(2, 2, 3,
    r'一條兩端固定的弦線以 %d Hz 振動時，形成有 %d 個波腹的駐波。波速不變，要形成有 %d 個波腹的駐波，頻率應是多少？' % (fa, n1, n2),
    r'A string fixed at both ends forms a stationary wave with %d antinodes at %d Hz. With the wave speed unchanged, what frequency is needed for a stationary wave with %d antinodes?' % (n1, fa, n2),
    r'$f_1=\dfrac{%d}{%d}=%d$ Hz（1M）\\$f=%d\times%d=%d$ Hz（1A）' % (fa, n1, fa // n1, n2, fa // n1, n2 * fa // n1),
    r'$f_1=\dfrac{%d}{%d}=%d$ Hz (1M)\\$f=%d\times%d=%d$ Hz (1A)' % (fa, n1, fa // n1, n2, fa // n1, n2 * fa // n1)))

# S11 中
d14, f = 2.7, 1.5
lam = 2 * d14 / 3
Q.append(s(2, 3, 4,
    r'一條長彈簧上形成駐波，頻率為 %s Hz。由第 1 個波節至第 4 個波節的距離是 %s m。求彈簧上的波速。' % (g(f), g(d14)),
    r'A stationary wave of frequency %s Hz is formed on a long spring. The distance from the 1st node to the 4th node is %s m. Find the wave speed on the spring.' % (g(f), g(d14)),
    r'3 個間距：$3\times\dfrac{\lambda}{2}=%s$（1M）\\$\lambda=%s$ m（1A）\\$v=%s\times%s=%s$ m s$^{-1}$（1A）' % (g(d14), sf(lam, 2), g(f), sf(lam, 2), sf(f * lam, 2)),
    r'3 spacings: $3\times\dfrac{\lambda}{2}=%s$ (1M)\\$\lambda=%s$ m (1A)\\$v=%s\times%s=%s$ m s$^{-1}$ (1A)' % (g(d14), sf(lam, 2), g(f), sf(lam, 2), sf(f * lam, 2))))

# S12 中
Ls, v, fmax = 1.4, 42, 70
f1 = v / (2 * Ls)
lst = [g(k * f1) for k in range(1, 10) if k * f1 < fmax]
Q.append(s(2, 3, 4,
    r'一條長 %s m 的弦線兩端固定，弦線上的波速為 %d m s$^{-1}$。寫出所有低於 %d Hz 而能在弦線上形成駐波的頻率。' % (g(Ls), v, fmax),
    r'A string of length %s m is fixed at both ends and the wave speed on it is %d m s$^{-1}$. List all frequencies below %d Hz that can form stationary waves on the string.' % (g(Ls), v, fmax),
    r'$\lambda_{\max}=2\times%s=%s$ m（1M）\\$f_1=\dfrac{%d}{%s}=%s$ Hz（1A）\\%s Hz（1A）' % (g(Ls), g(2 * Ls), v, g(2 * Ls), g(f1), '、'.join(lst)),
    r'$\lambda_{\max}=2\times%s=%s$ m (1M)\\$f_1=\dfrac{%d}{%s}=%s$ Hz (1A)\\%s Hz (1A)' % (g(Ls), g(2 * Ls), v, g(2 * Ls), g(f1), ', '.join(lst))))
assert lst == ['15', '30', '45', '60']

# S13 難
Ls, df, na, nb = 1.0, 45, 4, 7
f1 = df / (nb - na)
Q.append(s(3, 3, 4,
    r'一條長 %s m、兩端固定的弦線上，有 %d 個波腹的駐波與有 %d 個波腹的駐波的頻率相差 %d Hz。求弦線上的波速。' % (sf(Ls, 2), na, nb, df),
    r'On a string of length %s m fixed at both ends, the frequencies of the stationary waves with %d antinodes and with %d antinodes differ by %d Hz. Find the wave speed on the string.' % (sf(Ls, 2), na, nb, df),
    r'$%df_1-%df_1=%d$（1M）\\$f_1=%s$ Hz（1A）\\$v=f_1\times2L=%s\times%s=%s$ m s$^{-1}$（1A）' % (nb, na, df, g(f1), g(f1), g(2 * Ls), sf(f1 * 2 * Ls, 2)),
    r'$%df_1-%df_1=%d$ (1M)\\$f_1=%s$ Hz (1A)\\$v=f_1\times2L=%s\times%s=%s$ m s$^{-1}$ (1A)' % (nb, na, df, g(f1), g(f1), g(2 * Ls), sf(f1 * 2 * Ls, 2))))

# =====================================================================
# 駐波的粒子運動：S（7）
# =====================================================================
T = 'sparticle'

# S14 易
A0, f = 1.8, 15
Q.append(s(1, 2, 3,
    r'一條弦線上形成頻率為 %d Hz 的駐波，波腹粒子的振幅為 %s cm。求一個波腹粒子在 1 s 內移動的總距離。' % (f, g(A0)),
    r'A stationary wave of frequency %d Hz is formed on a string, and the amplitude at an antinode is %s cm. Find the total distance travelled by a particle at an antinode in 1 s.' % (f, g(A0)),
    r'每個周期移動 $4A=%s$ cm（1M）\\1 s 內：$%d\times%s=%s$ cm（1A）' % (g(4 * A0), f, g(4 * A0), sf(4 * A0 * f, 3)),
    r'Distance per period $=4A=%s$ cm (1M)\\In 1 s: $%d\times%s=%s$ cm (1A)' % (g(4 * A0), f, g(4 * A0), sf(4 * A0 * f, 3))))

# S15 易
f = 40
Q.append(s(1, 2, 3,
    r'一條弦線上形成頻率為 %d Hz 的駐波。在某一刻，弦線上所有粒子都處於最大位移。求弦線由這一刻起第一次成一直線所需的時間。' % f,
    r'A stationary wave of frequency %d Hz is formed on a string. At a certain instant all particles are at maximum displacement. Find the time taken from this instant until the string first becomes straight.' % f,
    r'$T=\dfrac{1}{%d}=%s$ s（1M）\\$\dfrac{T}{4}=%s$ s（1A）' % (f, g(1 / f), sf(1 / f / 4, 3)),
    r'$T=\dfrac{1}{%d}=%s$ s (1M)\\$\dfrac{T}{4}=%s$ s (1A)' % (f, g(1 / f), sf(1 / f / 4, 3))))

# S16 易
H = 5.0
Q.append(s(1, 2, 3,
    r'兩列相同的行進波沿一條繩向相反方向傳播，形成駐波。在波腹，繩的最高位置與最低位置相距 %s cm。求每列行進波的振幅。' % sf(H, 2),
    r'Two identical travelling waves move in opposite directions along a rope and form a stationary wave. At an antinode, the highest and lowest positions of the rope are %s cm apart. Find the amplitude of each travelling wave.' % sf(H, 2),
    r'波腹振幅 $=\dfrac{%s}{2}=%s$ cm（1M）\\每列波的振幅 $=\dfrac{%s}{2}=%s$ cm（1A）' % (sf(H, 2), sf(H / 2, 2), sf(H / 2, 2), sf(H / 4, 3)),
    r'Antinode amplitude $=\dfrac{%s}{2}=%s$ cm (1M)\\Amplitude of each wave $=\dfrac{%s}{2}=%s$ cm (1A)' % (sf(H, 2), sf(H / 2, 2), sf(H / 2, 2), sf(H / 4, 3))))

# S17 中
nstr = 120
Q.append(s(2, 2, 3,
    r'一條弦線上形成駐波，弦線每秒成一直線 %d 次。求駐波的頻率。' % nstr,
    r'A stationary wave is formed on a string, and the string becomes straight %d times every second. Find the frequency of the stationary wave.' % nstr,
    r'每個周期弦線成一直線 2 次（1M）\\$f=\dfrac{%d}{2}=%d$ Hz（1A）' % (nstr, nstr // 2),
    r'The string is straight twice in each period (1M)\\$f=\dfrac{%d}{2}=%d$ Hz (1A)' % (nstr, nstr // 2)))

# S18 中
th, lam = 0.012, 0.60
f = 1 / (2 * th)
Q.append(s(2, 3, 4,
    r'一條繩上形成駐波，一個波腹粒子由最高點移到最低點需時 %s s。形成駐波的行進波的波長為 %s m。求行進波的波速。' % (g(th), sf(lam, 2)),
    r'A stationary wave is formed on a rope. A particle at an antinode takes %s s to move from its highest point to its lowest point. The wavelength of the travelling waves forming the stationary wave is %s m. Find the speed of the travelling waves.' % (g(th), sf(lam, 2)),
    r'$\dfrac{T}{2}=%s$ s，$T=%s$ s（1M）\\$f=\dfrac{1}{%s}=%s$ Hz（1A）\\$v=f\lambda=%s\times%s=%s$ m s$^{-1}$（1A）' % (g(th), g(2 * th), g(2 * th), sf(f, 3), sf(f, 3), sf(lam, 2), sf(f * lam, 3)),
    r'$\dfrac{T}{2}=%s$ s, $T=%s$ s (1M)\\$f=\dfrac{1}{%s}=%s$ Hz (1A)\\$v=f\lambda=%s\times%s=%s$ m s$^{-1}$ (1A)' % (g(th), g(2 * th), g(2 * th), sf(f, 3), sf(f, 3), sf(lam, 2), sf(f * lam, 3))))
assert sf(f * lam, 3) == '25.0'

# S19 中
f, A0, tt = 25, 2.0, 0.06
Q.append(s(2, 2, 3,
    r'一條弦線上形成頻率為 %d Hz 的駐波，波腹粒子的振幅為 %s cm。在 $t=0$ 時，一個波腹粒子 P 位於正的最大位移。求 P 在 $t=%s$ s 時的位移。' % (f, sf(A0, 2), g(tt)),
    r'A stationary wave of frequency %d Hz is formed on a string, and the amplitude at an antinode is %s cm. At $t=0$, a particle P at an antinode is at its positive maximum displacement. Find the displacement of P at $t=%s$ s.' % (f, sf(A0, 2), g(tt)),
    r'$T=%s$ s，$t=\dfrac{%s}{%s}T=1.5T$（1M）\\位移 $=-%s$ cm（1A）' % (g(1 / f), g(tt), g(1 / f), sf(A0, 2)),
    r'$T=%s$ s, $t=\dfrac{%s}{%s}T=1.5T$ (1M)\\displacement $=-%s$ cm (1A)' % (g(1 / f), g(tt), g(1 / f), sf(A0, 2))))
assert abs(tt * f - 1.5) < 1e-9

# S20 難
f, A0, tt = 50, 3.0, 0.03
Q.append(s(3, 3, 4,
    r'一條弦線上形成頻率為 %d Hz 的駐波，波腹粒子的振幅為 %s cm。X 和 Y 分別是相鄰兩段的波腹粒子。在 $t=0$ 時，X 位於正的最大位移。求在 $t=%s$ s 時 X 與 Y 之間的鉛垂距離。' % (f, sf(A0, 2), g(tt)),
    r'A stationary wave of frequency %d Hz is formed on a string, and the amplitude at an antinode is %s cm. X and Y are the antinode particles of two adjacent segments. At $t=0$, X is at its positive maximum displacement. Find the vertical separation between X and Y at $t=%s$ s.' % (f, sf(A0, 2), g(tt)),
    r'$T=%s$ s，$t=1.5T$：X 位於 $-%s$ cm（1M）\\Y 與 X 反相，位於 $+%s$ cm（1M）\\鉛垂距離 $=%s$ cm（1A）' % (g(1 / f), sf(A0, 2), sf(A0, 2), sf(2 * A0, 2)),
    r'$T=%s$ s, $t=1.5T$: X is at $-%s$ cm (1M)\\Y is in antiphase with X, at $+%s$ cm (1M)\\vertical separation $=%s$ cm (1A)' % (g(1 / f), sf(A0, 2), sf(A0, 2), sf(2 * A0, 2))))
assert abs(tt * f - 1.5) < 1e-9


# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    n = {'MC': 0, 'SQ': 0, 'S': 0}
    for q in Q:
        n[q['kind']] += 1
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
                    assert q[k]['ABCD'.index(q['answer'])]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k, v in q.items():
            if isinstance(v, str):
                assert '<br>' not in v
    for tp, want in (('standing', {'MC': 33, 'SQ': 20, 'S': 13}), ('sparticle', {'MC': 17, 'SQ': 10, 'S': 7})):
        got = {k: sum(1 for q in Q if q['topic'] == tp and q['kind'] == k) for k in want}
        assert got == want, (tp, got)
    from collections import Counter
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    return n


_N = _selfcheck()
if __name__ == '__main__':
    from collections import Counter
    print(_N, Counter(q['diff'] for q in Q), Counter(q['answer'] for q in Q if q['kind'] == 'MC'),
          sum(1 for q in Q if any(k.startswith('fig') for k in q) or any(any(k.startswith('fig') for k in p) for p in q.get('parts', []))))
