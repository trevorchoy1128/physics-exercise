# C7 新題 批次 C7-b5：以位移圖與氣壓圖轉換及縱波粒子運動為主；另加聲音的本質
import math
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb

TOPICS = {
    'pressure': {'zh': '位移圖與氣壓圖', 'en': 'Displacement and pressure graphs'},
    'nature': {'zh': '聲音的本質', 'en': 'Nature of sound'},
}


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


def sci(x, n=3):
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


# ---------------- 波的模型 ----------------
# 位移 s(x) = A sin(2πx/λ + φ)，向右為正；dirn = +1 向右傳播，-1 向左傳播。
# 氣壓變化 ∝ -ds/dx；粒子速度 = -dirn·v·ds/dx。
def wstate(x, lam, ph=0.0, dirn=1):
    k = 2 * math.pi / lam
    s = math.sin(k * x + ph)
    g = math.cos(k * x + ph)  # ds/dx 的正負
    p = -g
    v = -dirn * g
    def lab(val, hi, lo, mid):
        if val > 0.99: return hi
        if val < -0.99: return lo
        if abs(val) < 0.01: return mid
        return '+' if val > 0 else '-'
    return {'s': lab(s, 'R', 'L', '0'), 'p': lab(p, 'C', 'Rf', 'N'), 'v': lab(v, 'R', 'L', '0')}


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'s': '位移 $s$', 'p': '氣壓變化', 'pos': '（向右為正）', 'posL': '（向左為正）', 'eq': '平衡位置', 'now': '某一刻的位置',
           'x': '$x$', 'dir': '傳播方向', 't': '$t$ / ms', 'pt': '氣壓變化', 'st': '位移',
           'jar': '鐘罩', 'pump': '接真空泵', 'bell': '電鈴', 'band': '橡皮圈', 'sp': '揚聲器', 'cone': '紙盆',
           'coil': '彈簧線圈', 'hand': '來回推拉'},
    'en': {'s': 'displacement $s$', 'p': 'pressure change', 'pos': '(rightward positive)', 'posL': '(leftward positive)',
           'eq': 'equilibrium positions', 'now': 'positions at an instant', 'x': '$x$', 'dir': 'direction of travel',
           't': '$t$ / ms', 'pt': 'pressure change', 'st': 'displacement',
           'jar': 'bell jar', 'pump': 'to vacuum pump', 'bell': 'electric bell', 'band': 'rubber bands', 'sp': 'loudspeaker',
           'cone': 'cone', 'coil': 'coils of spring', 'hand': 'pushed and pulled'},
}


def curve(fn, x0, x1, n=90):
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append('(%.3f,%.3f)' % (x, fn(x)))
    return ' '.join(pts)


def wgraph(L, kind='s', lam=0.8, ph=0.0, xmax=1.6, xt=0.2, pts=(), W=9.0, H=1.0, unit='m', posL=False,
           dashed=None, arrow=None, xfmt=None, ylab=None, tl=False):
    """位移–距離或氣壓變化–距離圖。pts=[(x, 'A'), ...]（數據單位）。dashed：另一相位（虛線）。arrow：+1/-1 傳播方向箭咀。"""
    t = LAB[L]
    k = W / xmax
    b = PIC
    yl = ylab or (t['s'] if kind == 's' else t['p'])
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,%.2f) -- (0,%.2f);' % (-H - 0.35, H + 0.45)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.2f,0);' % (W + 0.5)
    b += r'\node[above right,inner sep=1pt] at (0,%.2f) {%s};' % (H + 0.45, yl)
    if kind == 's':
        b += r'\node[above right,inner sep=1pt,font=\footnotesize] at (%.2f,%.2f) {%s};' % (2.75 if L == 'en' else 1.55, H + 0.47, t['posL'] if posL else t['pos'])
    b += r'\node[right] at (%.2f,0) {$x$ / %s};' % (W + 0.5, unit)
    b += r'\draw (0,%.2f) -- (-0.1,%.2f) node[left,font=\footnotesize] {$+$};' % (H, H)
    b += r'\draw (0,%.2f) -- (-0.1,%.2f) node[left,font=\footnotesize] {$-$};' % (-H, -H)
    b += r'\node[left,font=\footnotesize] at (-0.05,0) {0};'
    nt = int(round(xmax / xt))
    fmt = xfmt or ('%.1f' if xt >= 0.1 else '%.2f')
    for i in range(1, nt + 1):
        X = i * xt * k
        b += r'\draw (%.3f,0.08) -- (%.3f,-0.08);' % (X, X)
        b += r'\draw[gray!60,densely dotted] (%.3f,-0.1) -- (%.3f,%.2f);' % (X, X, -H - 0.5)
        b += r'\node[below,font=\scriptsize] at (%.3f,%.2f) {%s};' % (X, -H - 0.5, fmt % (i * xt))
    f = lambda X: H * math.sin(2 * math.pi * (X / k) / lam + ph)
    b += r'\draw[thick] plot[smooth] coordinates {%s};' % curve(f, 0, W)
    if dashed is not None:
        g = lambda X: H * math.sin(2 * math.pi * (X / k) / lam + dashed)
        b += r'\draw[thick,dashed] plot[smooth] coordinates {%s};' % curve(g, 0, W)
    for x, lb in pts:
        X = x * k
        Y = f(X)
        sl = math.cos(2 * math.pi * x / lam + ph)
        if Y > 0.3 * H:
            pos = 'above'
        elif Y < -0.3 * H:
            pos = 'below right'
        else:
            pos = 'above left' if sl > 0 else 'above right'
        b += r'\fill (%.3f,%.3f) circle (1.8pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (X, Y, pos, X, Y, lb)
    if arrow:
        x1, x2 = (W - 2.2, W - 0.4) if arrow > 0 else (W - 0.4, W - 2.2)
        b += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, H + 1.15, x2, H + 1.15)
        b += r'\node[left,font=\footnotesize] at (%.2f,%.2f) {%s};' % (W - 2.3, H + 1.15, t['dir'])
    return b + END


def tgraph(L, kind, T, ph=0.0, tmax=None, tt=None, H=0.9, W=8.0, tfmt='%.1f', ylab=None):
    """某一點的位移–時間或氣壓變化–時間圖（t 以 ms）。"""
    t = LAB[L]
    tmax = tmax or 2 * T
    tt = tt or T / 4
    k = W / tmax
    b = PIC
    yl = ylab or (t['st'] if kind == 's' else t['pt'])
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,%.2f) -- (0,%.2f);' % (-H - 0.35, H + 0.45)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.2f,0);' % (W + 0.5)
    b += r'\node[above right,inner sep=1pt] at (0,%.2f) {%s};' % (H + 0.45, yl)
    b += r'\node[right] at (%.2f,0) {%s};' % (W + 0.5, t['t'])
    b += r'\node[left,font=\footnotesize] at (-0.05,0) {0};'
    nt = int(round(tmax / tt))
    for i in range(1, nt + 1):
        X = i * tt * k
        b += r'\draw (%.3f,0.08) -- (%.3f,-0.08);' % (X, X)
        b += r'\draw[gray!60,densely dotted] (%.3f,-0.1) -- (%.3f,%.2f);' % (X, X, -H - 0.15)
        b += r'\node[below,font=\scriptsize] at (%.3f,%.2f) {%s};' % (X, -H - 0.15, tfmt % (i * tt))
    f = lambda X: H * math.sin(2 * math.pi * (X / k) / T + ph)
    b += r'\draw[thick] plot[smooth] coordinates {%s};' % curve(f, 0, W)
    return b + END


def four(L, kind, phs, lam=0.8, xmax=1.6, xt=0.4, W=4.6, H=0.7, posL=False):
    """四幅小圖，標 (1)–(4)，2×2 排列。"""
    t = LAB[L]
    b = PIC
    k = W / xmax
    yl = t['s'] if kind == 's' else t['p']
    for i, ph in enumerate(phs):
        ox, oy = (i % 2) * (W + 2.0), -(i // 2) * (2 * H + 1.9)
        b += r'\begin{scope}[shift={(%.2f,%.2f)}]' % (ox, oy)
        b += r'\node[font=\bfseries] at (-0.6,%.2f) {(%d)};' % (H + 0.35, i + 1)
        b += r'\draw[-{Stealth[length=1.6mm]}] (0,%.2f) -- (0,%.2f);' % (-H - 0.2, H + 0.35)
        b += r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (%.2f,0);' % (W + 0.3)
        b += r'\node[above right,inner sep=1pt,font=\footnotesize] at (0,%.2f) {%s};' % (H + 0.3, yl)
        b += r'\node[right,font=\footnotesize] at (%.2f,0) {$x$ / m};' % (W + 0.3)
        for j in range(1, int(round(xmax / xt)) + 1):
            X = j * xt * k
            b += r'\draw (%.3f,0.06) -- (%.3f,-0.06);' % (X, X)
            b += r'\node[below,font=\scriptsize] at (%.3f,%.2f) {%.1f};' % (X, -H - 0.05, j * xt)
            b += r'\draw[gray!60,densely dotted] (%.3f,-0.08) -- (%.3f,%.2f);' % (X, X, -H - 0.08)
        f = lambda X, ph=ph: H * math.sin(2 * math.pi * (X / k) / lam + ph)
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % curve(f, 0, W, 60)
        b += r'\end{scope}'
    return b + END


def prow(L, n, lam_n, A_n, ph=0.0, letters=None, dsp=0.62, arrow=None, every=1, note=None, hl=False):
    """粒子排列圖：上排平衡位置（空心），下排某一刻位置（實心）。lam_n、A_n 以粒子間距為單位。
    hl=True：字母所標的粒子在兩排都畫成黑色大點，其餘粒子畫成灰色小點。"""
    t = LAB[L]
    b = PIC
    yE, yN = 1.25, 0.0
    W = (n - 1) * dsp
    b += r'\node[left,font=\footnotesize] at (-0.25,%.2f) {%s};' % (yE, t['eq'])
    b += r'\node[left,font=\footnotesize] at (-0.25,%.2f) {%s};' % (yN, t['now'])
    for i in range(n):
        X = i * dsp
        sx = A_n * math.sin(2 * math.pi * i / lam_n + ph) * dsp
        if hl:
            if letters and i % every == 0:
                b += r'\draw[thick] (%.3f,%.2f) circle (2.6pt);' % (X, yE)
                b += r'\fill (%.3f,%.2f) circle (3.0pt);' % (X + sx, yN)
            else:
                b += r'\draw[gray!70] (%.3f,%.2f) circle (1.8pt);' % (X, yE)
                b += r'\fill[gray!55] (%.3f,%.2f) circle (1.8pt);' % (X + sx, yN)
        else:
            b += r'\draw[gray] (%.3f,%.2f) circle (2.2pt);' % (X, yE)
            b += r'\fill (%.3f,%.2f) circle (2.4pt);' % (X + sx, yN)
        b += r'\draw[gray!50,densely dotted] (%.3f,%.2f) -- (%.3f,%.2f);' % (X, yE - 0.1, X, yN + 0.35)
        if letters and i % every == 0:
            b += r'\node[above,font=\footnotesize] at (%.3f,%.2f) {%s};' % (X, yE + 0.06, letters[i // every])
    if arrow:
        b += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.2f,-0.6) -- (%.2f,-0.6) node[right,font=\footnotesize] {%s};' % (W - 2.6, W - 1.0, t['dir']) if arrow > 0 else \
             r'\draw[thick,-{Stealth[length=2.2mm]}] (%.2f,-0.6) -- (%.2f,-0.6) node[left,font=\footnotesize] {%s};' % (1.6, 0.0, t['dir'])
    if note:
        b += r'\node[below,font=\footnotesize] at (%.2f,%.2f) {%s};' % (W / 2, -0.95, note)
    return b + END


def spring(L, n, lam_n, A_n, ph=0.0, labels=None, dsp=0.42, ruler=None):
    """彈簧（slinky）側視圖：每個線圈畫成一個窄橢圓。ruler：(每格長度文字, 格數 tick 間距(線圈數))"""
    t = LAB[L]
    b = PIC
    xs = []
    for i in range(n):
        X = i * dsp + A_n * math.sin(2 * math.pi * i / lam_n + ph) * dsp
        xs.append(X)
        b += r'\draw[line width=0.7pt] (%.3f,0) ellipse (0.09 and 0.45);' % X
    b += r'\draw[line width=0.7pt] (%.3f,0.45) -- (%.3f,0.45) (%.3f,-0.45) -- (%.3f,-0.45);' % (xs[0], xs[-1], xs[0], xs[-1])
    b += r'\draw[thick,{Stealth[length=2mm]}-{Stealth[length=2mm]}] (-1.3,0) -- (-0.35,0); \node[left,font=\footnotesize] at (-1.35,0) {%s};' % t['hand']
    if labels:
        for i, lb in labels:
            b += r'\draw[-{Stealth[length=1.5mm]}] (%.3f,1.05) -- (%.3f,0.55); \node[above] at (%.3f,1.05) {%s};' % (xs[i], xs[i], xs[i], lb)
    if ruler:
        lab, step, nt = ruler
        W = (n - 1) * dsp
        b += r'\draw (0,-0.9) -- (%.3f,-0.9);' % (nt * step * dsp)
        for j in range(nt + 1):
            X = j * step * dsp
            b += r'\draw (%.3f,-0.9) -- (%.3f,-1.05) node[below,font=\scriptsize] {%s};' % (X, X, lab(j))
    return b + END


def table(rows, hw=2.6, cw=1.5, rh=0.62):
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


def belljar(L, extra=''):
    t = LAB[L]
    b = PIC
    b += r'\fill[gray!25] (-2.2,0) rectangle (2.2,-0.3); \draw (-2.2,0) rectangle (2.2,-0.3);'
    b += r'\draw[thick] (-1.5,0) -- (-1.5,2.4) arc[start angle=180,end angle=0,radius=1.5] -- (1.5,0);'
    b += r'\draw[thick,fill=white] (-0.2,3.9) rectangle (0.2,4.2);'
    b += r'\draw (-0.1,3.9) .. controls (-0.25,3.55) and (-0.15,3.3) .. (-0.35,3.0) (0.1,3.9) .. controls (0.25,3.55) and (0.15,3.3) .. (0.35,3.0);'
    b += r'\draw[thick,fill=gray!15] (-0.5,2.55) rectangle (0.5,3.0);'
    b += r'\draw[thick,fill=gray!40] (-0.55,1.55) arc[start angle=180,end angle=0,radius=0.55] -- cycle;'
    b += r'\draw[thick] (0.3,2.55) -- (0.6,1.95); \fill (0.62,1.9) circle (0.09);'
    b += r'\draw (-0.5,2.78) -- (-2.3,2.9) node[left,font=\footnotesize] {%s};' % t['bell']
    b += r'\draw (0.2,3.5) -- (2.3,3.6) node[right,font=\footnotesize] {%s};' % t['band']
    b += r'\draw (1.35,1.0) -- (2.3,1.0) node[right,font=\footnotesize] {%s};' % t['jar']
    b += r'\draw[thick] (0.9,-0.3) -- (0.9,-0.75) -- (3.2,-0.75); \draw[thick] (1.1,-0.3) -- (1.1,-0.55) -- (3.2,-0.55);'
    b += r'\node[right,font=\footnotesize] at (3.2,-0.65) {%s};' % t['pump']
    return b + extra + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []


def mc(T, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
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


def sts(corr, wrongs):
    return st(corr), [st(w) for w in wrongs]


def sq(T, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(T, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []
VS = r'm s$^{-1}$'


def st_at(x, lam, ph=0.0, dirn=1):
    return wstate(x, lam, ph, dirn)


# =====================================================================
# pressure 位移圖與氣壓圖：MC 33
# =====================================================================
T = 'pressure'
PI = math.pi

# PM1 易：s–x 圖找疏部中心
lam, ph = 0.8, 0.0
pts = [(0.2, 'P'), (0.4, 'Q'), (0.6, 'R'), (0.8, 'S')]
assert st_at(0.8, lam, ph)['p'] == 'Rf' and st_at(0.4, lam, ph)['p'] == 'C'
Q.append(mc(T, 1,
    r'下圖顯示一列聲波在空氣中傳播時，某一刻空氣粒子的位移–距離關係線圖（向右位移為正）。P、Q、R、S 是四粒空氣粒子的平衡位置。哪一點是疏部的中心？',
    r'The graph shows the displacement–distance graph of the air particles at an instant when a sound wave travels through air (rightward displacement is positive). P, Q, R and S are the equilibrium positions of four air particles. Which point is the centre of a rarefaction?',
    'S', ['P', 'Q', 'R'], 'D',
    r'S 左邊的粒子（如 R）向左位移，S 右邊的粒子向右位移，粒子都離開 S，所以 S 是疏部中心。Q 兩邊的粒子都向 Q 靠攏，Q 是密部中心；P 和 R 的位移最大，該處氣壓等於正常大氣壓。',
    r'Particles to the left of S (e.g. R) are displaced to the left and particles to the right of S are displaced to the right, so they move away from S: S is the centre of a rarefaction. Particles on both sides of Q move towards Q, so Q is the centre of a compression; P and R have maximum displacement, where the pressure equals normal atmospheric pressure.',
    **figs(wgraph, lam=lam, ph=ph, xmax=1.6, pts=pts)))

# PM2 易：疏部中心的氣壓
Q.append(mc(T, 1,
    r'一列聲波在空氣中傳播。疏部中心的氣壓與正常大氣壓比較，是怎樣的？',
    r'A sound wave travels through air. How does the pressure at the centre of a rarefaction compare with normal atmospheric pressure?',
    ('低於正常大氣壓', 'Lower than normal atmospheric pressure'),
    [('高於正常大氣壓', 'Higher than normal atmospheric pressure'),
     ('等於正常大氣壓', 'Equal to normal atmospheric pressure'),
     ('等於零', 'Equal to zero')], 'C',
    r'疏部是空氣粒子散開、密度最低的地方，氣壓最低，即低於正常大氣壓。D：氣壓圖上的「負值」只是低於正常大氣壓的氣壓變化，不是氣壓等於零。A 是密部；B 是位移最大之處。',
    r'A rarefaction is where the air particles are spread out and the density is lowest, so the pressure is lowest, i.e. below normal atmospheric pressure. D: a negative value on a pressure graph is only a pressure change below normal atmospheric pressure, not zero pressure. A describes a compression; B describes points of maximum displacement.'))

# PM3 易：密部中心至相鄰疏部中心
f, v = 850, 340
lam = v / f
Q.append(mc(T, 1,
    r'一列頻率為 850 Hz 的聲波在空氣中傳播，聲速為 340 %s。密部中心與相鄰疏部中心相距多少？' % VS,
    r'A sound wave of frequency 850 Hz travels in air. The speed of sound is 340 %s. What is the distance between the centre of a compression and the centre of the adjacent rarefaction?' % VS,
    sf(lam / 2, 2) + ' m', [sf(lam, 2) + ' m', sf(lam / 4, 2) + ' m', sf(2 * lam, 2) + ' m'], 'B',
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{850}=%s$ m。密部中心與相鄰疏部中心相距半個波長，即 %s m。A：當作一個波長；C：當作 $\dfrac{\lambda}{4}$（那是密部中心至位移最大處的距離）；D：當作 $2\lambda$。' % (sf(lam, 2), sf(lam / 2, 2)),
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{850}=%s$ m. A compression centre and the adjacent rarefaction centre are half a wavelength apart, i.e. %s m. A: taken as one wavelength; C: taken as $\dfrac{\lambda}{4}$ (the distance from a compression centre to a point of maximum displacement); D: taken as $2\lambda$.' % (sf(lam, 2), sf(lam / 2, 2))))

# PM4 易：定點氣壓變化的頻率
Q.append(mc(T, 1,
    r'一個揚聲器發出頻率為 500 Hz 的聲音。把一個細小的氣壓感應器放在揚聲器前方空氣中的一點。感應器所量得的氣壓每秒升降多少次（即氣壓變化的頻率是多少）？',
    r'A loudspeaker emits sound of frequency 500 Hz. A small pressure sensor is placed at a point in the air in front of the loudspeaker. How many times per second does the measured pressure rise and fall (i.e. what is the frequency of the pressure variation)?',
    '500 Hz', ['250 Hz', '1000 Hz', '2000 Hz'], 'B',
    r'每一個週期，該點會經過一個密部和一個疏部各一次，氣壓升降一次，所以氣壓變化的頻率等於聲波的頻率 500 Hz。C：誤以為密部和疏部各算一次振動；A、D 沒有根據。',
    r'In each period one compression and one rarefaction pass the point, so the pressure rises and falls once. The frequency of the pressure variation equals the frequency of the sound, 500 Hz. C: wrongly counting a compression and a rarefaction as two separate oscillations; A and D have no basis.'))

# PM5 中：疏部中心最大的物理量
Q.append(mc(T, 2,
    r'一列聲波在空氣中傳播。在疏部中心，以下哪一個物理量達到最大值？',
    r'A sound wave travels through air. At the centre of a rarefaction, which of the following quantities is at its maximum?',
    ('空氣粒子的速率', 'The speed of the air particles'),
    [('氣壓', 'Air pressure'), ('空氣的密度', 'Density of air'), ('空氣粒子位移的量值', 'The magnitude of the displacement of the air particles')], 'D',
    r'疏部中心的粒子位移為零，正經過平衡位置，所以速率最大。該處氣壓和密度都是最低（A、B 錯）；位移最大之處是密部與疏部之間的中點（C 錯）。',
    r'At the centre of a rarefaction the displacement is zero and the particles are passing through their equilibrium positions, so their speed is maximum. Both the pressure and the density are lowest there (A, B wrong); maximum displacement occurs midway between a compression and a rarefaction (C wrong).'))

# PM6 中：密部中心至位移最大處
d_cc = 0.50
Q.append(mc(T, 2,
    r'一列聲波在空氣中傳播，相鄰兩個密部中心相距 0.50 m。某一刻，在某個密部中心附近，空氣粒子位移最大的位置與該密部中心最少相距多少？',
    r'A sound wave travels through air and the centres of adjacent compressions are 0.50 m apart. At an instant, what is the minimum distance between the centre of a compression and a position where the displacement of the air particles is maximum?',
    sf(d_cc / 4, 3) + ' m', [sf(d_cc / 2, 2) + ' m', sf(d_cc, 2) + ' m', sf(d_cc / 8, 3) + ' m'], 'A',
    r'相鄰密部中心相距一個波長，$\lambda=0.50$ m。密部中心位移為零，位移最大的位置在密部與疏部之間的中點，即 $\dfrac{\lambda}{4}=%s$ m。B 是密部至疏部的距離；C 是一個波長；D 誤用 $\dfrac{\lambda}{8}$。' % sf(d_cc / 4, 3),
    r'Adjacent compression centres are one wavelength apart, $\lambda=0.50$ m. The displacement is zero at a compression centre; maximum displacement occurs midway between a compression and a rarefaction, i.e. $\dfrac{\lambda}{4}=%s$ m from it. B is the compression-to-rarefaction distance; C is one wavelength; D wrongly uses $\dfrac{\lambda}{8}$.' % sf(d_cc / 4, 3)))

# PM7 易：氣壓圖判斷句子
lam = 0.8
Q.append(mc(T, 1,
    r'下圖顯示一列聲波在某一刻的氣壓變化–距離關係線圖。K、M、N 是空氣中三點。以下哪些描述正確？\\ (1) K 處的空氣粒子位移為零。\\ (2) M 處的空氣粒子位移最大。\\ (3) N 是疏部的中心。',
    r'The graph shows the pressure change–distance graph of a sound wave at an instant. K, M and N are three points in the air. Which of the following statements are correct?\\ (1) The displacement of the air particle at K is zero.\\ (2) The displacement of the air particle at M is maximum.\\ (3) N is the centre of a rarefaction.',
    *sts('123', ['12', '13', '3']), 'A',
    r'K 的氣壓最高，是密部中心，位移為零，(1) 對。M 的氣壓等於正常大氣壓，位於密部與疏部之間，位移最大，(2) 對。N 的氣壓最低，是疏部中心，(3) 對。',
    r'The pressure at K is highest, so K is a compression centre where the displacement is zero: (1) is correct. The pressure at M equals normal atmospheric pressure; M is midway between a compression and a rarefaction where the displacement is maximum: (2) is correct. The pressure at N is lowest, so N is a rarefaction centre: (3) is correct.',
    **figs(wgraph, kind='p', lam=lam, ph=0.0, xmax=1.6, pts=[(0.2, 'K'), (0.4, 'M'), (0.6, 'N')])))

# PM8 中：粒子排列圖找疏部中心
LET = 'PQRSTUV'
ph = PI / 2
assert wstate(6, 8, ph)['p'] == 'Rf' and wstate(2, 8, ph)['p'] == 'C' and wstate(4, 8, ph)['s'] == 'L'
NOTE_ZH, NOTE_EN = '相鄰粒子的平衡位置相距 2 cm', 'adjacent equilibrium positions are 2 cm apart'
Q.append(mc(T, 2,
    r'一列聲波在空氣中傳播。下圖上排顯示一排空氣粒子的平衡位置，下排顯示同一排粒子在某一刻的位置。字母標示每隔兩粒粒子的平衡位置。此刻哪一個字母所標示的位置是疏部的中心？',
    r'A sound wave travels through air. The upper row of the figure shows the equilibrium positions of a row of air particles, and the lower row shows the positions of the same particles at an instant. The letters mark the equilibrium positions of every third particle. Which lettered position is the centre of a rarefaction at this instant?',
    'S', ['Q', 'R', 'U'], 'C',
    r'在 S 附近，S 左邊的粒子向左移、右邊的粒子向右移，粒子最疏，S 是疏部中心。Q 和 U 兩邊的粒子向它們靠攏，是密部中心；R 的粒子向左位移最大，該處氣壓正常。',
    r'Near S, particles to its left move left and particles to its right move right, so the particles are most spread out: S is a rarefaction centre. Particles on both sides of Q and U move towards them, so they are compression centres; the particle at R has maximum leftward displacement, where the pressure is normal.',
    fig_zh=prow('zh', 19, 12, 1.0, ph, LET, every=3, note=NOTE_ZH), fig_en=prow('en', 19, 12, 1.0, ph, LET, every=3, note=NOTE_EN)))

# PM9 中：由 s–x 圖讀波長求頻率
lam, v = 0.68, 340
f = v / lam
Q.append(mc(T, 2,
    r'下圖顯示一列聲波在空氣中傳播時，某一刻空氣粒子的位移–距離關係線圖（向右位移為正）。空氣中的聲速為 340 %s。聲波的頻率是多少？' % VS,
    r'The graph shows the displacement–distance graph of the air particles at an instant when a sound wave travels through air (rightward displacement is positive). The speed of sound in air is 340 %s. What is the frequency of the sound wave?' % VS,
    sf(f, 3) + ' Hz', [sf(v / (lam / 2), 3) + ' Hz', sf(v / (2 * lam), 3) + ' Hz', sf(v / (lam / 4), 3) + ' Hz'], 'A',
    r'由圖讀得一個完整波長 $\lambda=0.68$ m。$f=\dfrac{v}{\lambda}=\dfrac{340}{0.68}=%s$ Hz。B：把相鄰兩個位移為零的點的距離（0.34 m）當作波長；C：把 1.36 m 當作波長；D：把 0.17 m 當作波長。' % sf(f, 3),
    r'From the graph one complete wavelength is $\lambda=0.68$ m. $f=\dfrac{v}{\lambda}=\dfrac{340}{0.68}=%s$ Hz. B: the distance between adjacent zero-displacement points (0.34 m) taken as the wavelength; C: 1.36 m taken as the wavelength; D: 0.17 m taken as the wavelength.' % sf(f, 3),
    **figs(wgraph, lam=lam, ph=0.0, xmax=1.36, xt=0.17, xfmt='%.2f')))

# PM10 中：向右傳播，哪粒粒子以最大速率向左運動
lam, ph = 0.8, PI
pts = [(0.2, 'W'), (0.4, 'X'), (0.6, 'Y'), (0.8, 'Z')]
assert wstate(0.4, lam, ph, 1)['v'] == 'L' and wstate(0.8, lam, ph, 1)['v'] == 'R' and wstate(0.2, lam, ph)['v'] == '0'
Q.append(mc(T, 2,
    r'一列聲波在空氣中向右傳播。下圖顯示某一刻空氣粒子的位移–距離關係線圖（向右位移為正）。W、X、Y、Z 是四粒空氣粒子的平衡位置。此刻哪一粒粒子以最大速率向左運動？',
    r'A sound wave travels to the right through air. The graph shows the displacement–distance graph of the air particles at an instant (rightward displacement is positive). W, X, Y and Z are the equilibrium positions of four air particles. Which particle is moving to the left with the maximum speed at this instant?',
    'X', ['W', 'Z', 'Y'], 'B',
    r'把波形向右稍為移動，X 處的位移由零變為負值，所以 X 向左運動；它位移為零，速率最大。（X 是疏部中心：在向右傳播的波中，疏部中心的粒子向左運動。）Z 是密部中心，以最大速率向右運動；W 和 Y 位移最大，瞬時靜止。',
    r'Shift the waveform slightly to the right: the displacement at X changes from zero to negative, so X moves to the left; its displacement is zero, so its speed is maximum. (X is a rarefaction centre: for a wave travelling to the right, particles at a rarefaction centre move to the left.) Z is a compression centre, moving to the right at maximum speed; W and Y have maximum displacement and are momentarily at rest.',
    **figs(wgraph, lam=lam, ph=ph, xmax=1.6, pts=pts, arrow=1)))

# PM11 中：向左傳播，哪粒粒子以最大速率向右運動
lam, ph = 0.8, 0.0
pts = [(0.2, 'K'), (0.4, 'M'), (0.8, 'N'), (1.0, 'R')]
assert wstate(0.8, lam, ph, -1)['v'] == 'R' and wstate(0.4, lam, ph, -1)['v'] == 'L' and wstate(0.2, lam, ph, -1)['v'] == '0'
Q.append(mc(T, 2,
    r'一列聲波在空氣中向左傳播。下圖顯示某一刻空氣粒子的位移–距離關係線圖（向右位移為正）。K、M、N、R 是四粒空氣粒子的平衡位置。此刻哪一粒粒子以最大速率向右運動？',
    r'A sound wave travels to the left through air. The graph shows the displacement–distance graph of the air particles at an instant (rightward displacement is positive). K, M, N and R are the equilibrium positions of four air particles. Which particle is moving to the right with the maximum speed at this instant?',
    'N', ['K', 'M', 'R'], 'C',
    r'把波形向左稍為移動：N 處的位移由零變為正值，所以 N 以最大速率向右運動（N 是疏部中心，粒子運動方向與傳播方向相反）。M 處的位移由零變為負值，M 以最大速率向左運動。K 和 R 位移最大，瞬時靜止。若誤以為波向右傳播，便會選 M。',
    r'Shift the waveform slightly to the left: the displacement at N changes from zero to positive, so N moves to the right with maximum speed (N is a rarefaction centre, where particles move opposite to the direction of travel). At M the displacement changes from zero to negative, so M moves to the left at maximum speed. K and R have maximum displacement and are momentarily at rest. Taking the wave to travel to the right would give M.',
    **figs(wgraph, lam=lam, ph=ph, xmax=1.6, pts=pts, arrow=-1)))

# PM12 中：半個週期後
Q.append(mc(T, 2,
    r'一列週期為 $T$ 的聲波在空氣中傳播。某一刻，空氣中一點 X 正是一個密部的中心。經過 $\dfrac{T}{2}$ 後，X 處的情況是怎樣的？',
    r'A sound wave of period $T$ travels through air. At an instant, a point X in the air is at the centre of a compression. What is the situation at X after a time of $\dfrac{T}{2}$?',
    ('X 是疏部的中心', 'X is at the centre of a rarefaction'),
    [('X 仍是密部的中心', 'X is still at the centre of a compression'),
     ('X 處的氣壓等於正常大氣壓', 'The pressure at X equals normal atmospheric pressure'),
     ('原本在 X 的空氣粒子已隨波移到半個波長以外', 'The air particle originally at X has moved half a wavelength away with the wave')], 'D',
    r'半個週期內波前進 $\dfrac{\lambda}{2}$，原本在 X 左方（或右方）$\dfrac{\lambda}{2}$ 的疏部便來到 X，所以 X 成為疏部中心。A：一個週期後才會再是密部中心；B：經過 $\dfrac{T}{4}$ 時氣壓才是正常；C：空氣粒子只在平衡位置附近振動，不會隨波前進。',
    r'In half a period the wave advances $\dfrac{\lambda}{2}$, so the rarefaction that was $\dfrac{\lambda}{2}$ from X arrives at X: X becomes a rarefaction centre. A: X is a compression centre again only after one period; B: the pressure is normal after $\dfrac{T}{4}$; C: air particles only vibrate about their equilibrium positions and do not travel with the wave.'))

# PM13 難：位移最大後四分之一週期內的氣壓
Q.append(mc(T, 3,
    r'一列週期為 $T$ 的聲波在空氣中向右傳播。某一刻，空氣中一點 P 的空氣粒子正處於向右的最大位移。在其後 $\dfrac{T}{4}$ 內，P 處的氣壓怎樣變化？',
    r'A sound wave of period $T$ travels to the right through air. At an instant, the air particle at a point P is at its maximum displacement to the right. How does the pressure at P change during the next $\dfrac{T}{4}$?',
    ('由正常大氣壓下降至最低', 'It decreases from normal atmospheric pressure to the lowest value'),
    [('由正常大氣壓上升至最高', 'It increases from normal atmospheric pressure to the highest value'),
     ('由最高下降至正常大氣壓', 'It decreases from the highest value to normal atmospheric pressure'),
     ('一直保持正常大氣壓', 'It stays at normal atmospheric pressure')], 'A',
    r'位移最大時氣壓正常。之後粒子由右面的最大位移向左運動，經過 $\dfrac{T}{4}$ 回到平衡位置並以最大速率向左運動。在向右傳播的波中，粒子以最大速率向左（與傳播方向相反）運動之處是疏部中心，所以 P 處氣壓由正常下降至最低。（也可看成：原本位於 P 左方 $\dfrac{\lambda}{4}$ 的疏部，在 $\dfrac{T}{4}$ 內移到 P。）B：把方向弄反；C：起始時氣壓並非最高；D：位移改變時氣壓也會改變。',
    r'At maximum displacement the pressure is normal. The particle then moves left from its maximum rightward displacement, and after $\dfrac{T}{4}$ it passes its equilibrium position moving left at maximum speed. For a wave travelling to the right, particles moving left (opposite to the direction of travel) at maximum speed are at a rarefaction centre, so the pressure at P falls from normal to the lowest value. (Equivalently, the rarefaction $\dfrac{\lambda}{4}$ to the left of P reaches P.) B: direction reversed; C: the pressure is not highest at the start; D: the pressure changes as the displacement changes.'))

# PM14 中：由密部位置找向左位移最大處
xc, lam = 0.30, 0.80
Q.append(mc(T, 2,
    r'一列聲波的波長為 0.80 m。某一刻，在 $x=0.30$ m 處有一個密部的中心。在這密部右方，最接近它而空氣粒子向左位移最大的位置在哪裏？',
    r'A sound wave has a wavelength of 0.80 m. At an instant, there is a compression centre at $x=0.30$ m. To the right of this compression, where is the nearest position at which the air particles have maximum displacement to the left?',
    '$x=%s$ m' % sf(xc + lam / 4, 2), ['$x=%s$ m' % sf(xc + lam / 2, 2), '$x=%s$ m' % sf(xc - lam / 4, 2), '$x=%s$ m' % sf(xc + 3 * lam / 4, 2)], 'B',
    r'粒子向密部中心靠攏：密部右方的粒子向左位移，左方的粒子向右位移。位移最大處與密部中心相距 $\dfrac{\lambda}{4}=0.20$ m，所以在 $x=0.50$ m。A（0.70 m）是疏部中心；C（0.10 m）在密部左方，粒子向右位移最大；D（0.90 m）的粒子向右位移最大。',
    r'Particles move towards a compression centre: those to its right are displaced to the left, those to its left to the right. Maximum displacement is $\dfrac{\lambda}{4}=0.20$ m from the compression centre, i.e. at $x=0.50$ m. A (0.70 m) is a rarefaction centre; C (0.10 m) is to the left of the compression, where the displacement is maximum to the right; D (0.90 m) has maximum displacement to the right.'))

# PM15 易：空氣密度最高的位置
Q.append(mc(T, 1,
    r'一列聲波在空氣中傳播。某一刻，空氣的密度在哪裏最高？',
    r'A sound wave travels through air. At an instant, where is the density of air highest?',
    ('密部的中心', 'At the centre of a compression'),
    [('疏部的中心', 'At the centre of a rarefaction'), ('空氣粒子位移最大的地方', 'Where the displacement of the air particles is maximum'),
     ('空氣粒子瞬時靜止的地方', 'Where the air particles are momentarily at rest')], 'C',
    r'密部是空氣粒子最擠迫的地方，密度和氣壓都最高。A 是密度最低處；B、D 是同一些位置（位移最大的粒子瞬時靜止），該處的密度和氣壓正常。',
    r'A compression is where the air particles are most crowded, so both density and pressure are highest there. A is where density is lowest; B and D describe the same positions (particles at maximum displacement are momentarily at rest), where density and pressure are normal.'))

# PM16 難：揚聲器紙盆在最前位置
Q.append(mc(T, 3,
    r'一個揚聲器的紙盆以單一頻率前後振動，在前方空氣中產生聲波。某一刻，紙盆到達最前（向外）的位置並瞬時靜止。此刻緊貼紙盆前方的空氣是怎樣的？',
    r'The cone of a loudspeaker vibrates back and forth at a single frequency, producing a sound wave in the air in front of it. At an instant, the cone reaches its most forward (outward) position and is momentarily at rest. What is the air just in front of the cone like at this instant?',
    ('氣壓等於正常大氣壓', 'Its pressure equals normal atmospheric pressure'),
    [('它是密部的中心', 'It is at the centre of a compression'), ('它是疏部的中心', 'It is at the centre of a rarefaction'),
     ('它的氣壓最低', 'Its pressure is lowest')], 'D',
    r'緊貼紙盆的空氣隨紙盆運動，此刻向前位移最大並瞬時靜止。位移最大之處氣壓等於正常大氣壓。密部中心出現在紙盆以最大速率向前推的時候（即紙盆經過平衡位置向前時），A 錯；疏部中心出現在紙盆以最大速率向後時，B、C 錯。',
    r'The air in contact with the cone moves with it, so it now has maximum forward displacement and is momentarily at rest. Where displacement is maximum the pressure is normal. A compression centre is produced when the cone moves forward at maximum speed (passing its equilibrium position), so A is wrong; a rarefaction centre is produced when it moves backward at maximum speed, so B and C are wrong.'))

# PM17 中：向左為正的位移圖
lam = 0.8
pts = [(0.2, 'P'), (0.4, 'Q'), (0.6, 'R'), (0.8, 'S')]
assert wstate(0.8, lam, PI)['p'] == 'C' and wstate(0.4, lam, PI)['p'] == 'Rf'
Q.append(mc(T, 2,
    r'下圖顯示一列聲波某一刻空氣粒子的位移–距離關係線圖。注意：這幅圖取\textbf{向左}的位移為正。P、Q、R、S 是四粒空氣粒子的平衡位置。哪一點是密部的中心？',
    r'The graph shows the displacement–distance graph of the air particles of a sound wave at an instant. Note: this graph takes \textbf{leftward} displacement as positive. P, Q, R and S are the equilibrium positions of four air particles. Which point is the centre of a compression?',
    'S', ['Q', 'P', 'R'], 'B',
    r'向左為正：R 的位移為負，即向右；S 右邊（約 1.0 m）的位移為正，即向左。兩邊粒子都向 S 靠攏，所以 S 是密部中心。Q 兩邊的粒子離開 Q，Q 是疏部中心；若忘記「向左為正」便會誤選 Q。P、R 位移最大，氣壓正常。',
    r'Leftward is positive: R has negative displacement, i.e. to the right; to the right of S (about 1.0 m) the displacement is positive, i.e. to the left. Particles on both sides move towards S, so S is a compression centre. Particles on both sides of Q move away from Q, so Q is a rarefaction centre; forgetting the leftward-positive convention gives Q. P and R have maximum displacement and normal pressure.',
    **figs(wgraph, lam=lam, ph=0.0, xmax=1.6, pts=pts, posL=True)))

# PM18 中：相距半個波長的兩粒粒子
Q.append(mc(T, 2,
    r'一列聲波在空氣中傳播。X 和 Y 是兩粒空氣粒子，它們的平衡位置在傳播方向上相距半個波長。以下哪些描述正確？\\ (1) X 和 Y 的位移大小一直相等而方向相反。\\ (2) 當 X 處於密部中心時，Y 處於疏部中心。\\ (3) X 和 Y 一直向同一方向運動。',
    r'A sound wave travels through air. X and Y are two air particles whose equilibrium positions are half a wavelength apart along the direction of travel. Which of the following statements are correct?\\ (1) The displacements of X and Y are always equal in magnitude and opposite in direction.\\ (2) When X is at a compression centre, Y is at a rarefaction centre.\\ (3) X and Y always move in the same direction.',
    *sts('12', ['13', '23', '123']), 'A',
    r'相距半個波長的兩點反相：位移大小相等方向相反，(1) 對；密部與相鄰疏部相距半個波長，(2) 對；反相的粒子運動方向相反，(3) 錯。',
    r'Two points half a wavelength apart are in antiphase: their displacements are equal and opposite, so (1) is correct; a compression and the adjacent rarefaction are half a wavelength apart, so (2) is correct; particles in antiphase move in opposite directions, so (3) is wrong.'))

# PM19 中：由氣壓圖判斷粒子運動
lam, php = 0.8, PI / 2
phs_ = php + PI / 2
pts = [(0.2, 'W'), (0.4, 'X'), (0.8, 'Y'), (1.0, 'Z')]
assert wstate(0.4, lam, phs_, 1)['v'] == 'L' and wstate(0.4, lam, phs_)['p'] == 'Rf' and wstate(0.8, lam, phs_, 1)['v'] == 'R'
assert wstate(0.2, lam, phs_)['v'] == '0' and wstate(1.0, lam, phs_)['v'] == '0'
Q.append(mc(T, 2,
    r'一列聲波在空氣中向右傳播。下圖顯示某一刻的氣壓變化–距離關係線圖。W、X、Y、Z 是空氣中四點。此刻哪一點的空氣粒子以最大速率向左運動？',
    r'A sound wave travels to the right through air. The graph shows the pressure change–distance graph at an instant. W, X, Y and Z are four points in the air. At which point is the air particle moving to the left with the maximum speed at this instant?',
    'X', ['W', 'Y', 'Z'], 'C',
    r'X 的氣壓最低，是疏部中心，粒子位移為零而速率最大。在向右傳播的波中，疏部中心的粒子向左（與傳播方向相反）運動。Y 是密部中心，粒子以最大速率向右運動；W、Z 的氣壓正常，粒子位移最大，瞬時靜止。',
    r'X has the lowest pressure, so it is a rarefaction centre where the displacement is zero and the speed is maximum. For a wave travelling to the right, particles at a rarefaction centre move to the left (opposite to the direction of travel). Y is a compression centre where the particle moves right at maximum speed; at W and Z the pressure is normal, the displacement is maximum and the particles are momentarily at rest.',
    **figs(wgraph, kind='p', lam=lam, ph=php, xmax=1.6, pts=pts, arrow=1)))

# PM20 難：由氣壓圖找向右位移最大的點
lam, php = 0.8, 0.0
phs_ = php + PI / 2
pts = [(0.2, 'K'), (0.4, 'M'), (0.6, 'N'), (0.8, 'R')]
assert wstate(0.8, lam, phs_)['s'] == 'R' and wstate(0.4, lam, phs_)['s'] == 'L'
Q.append(mc(T, 3,
    r'下圖顯示一列聲波某一刻的氣壓變化–距離關係線圖。K、M、N、R 是空氣中四點。此刻哪一點的空氣粒子向右的位移最大？',
    r'The graph shows the pressure change–distance graph of a sound wave at an instant. K, M, N and R are four points in the air. At which point does the air particle have the maximum displacement to the right at this instant?',
    'R', ['K', 'M', 'N'], 'D',
    r'位移最大之處氣壓正常，所以只可能是 M 或 R。粒子向密部中心靠攏：R 的右方（1.0 m）是密部中心，所以 R 的粒子向右位移最大；M 的密部中心在左方（0.2 m），M 的粒子向左位移最大。K 是密部中心、N 是疏部中心，位移都是零。',
    r'Maximum displacement occurs where the pressure is normal, so the answer is M or R. Particles are displaced towards a compression centre: the compression centre is to the right of R (at 1.0 m), so the particle at R has maximum displacement to the right; the compression centre is to the left of M (at 0.2 m), so the particle at M has maximum displacement to the left. K (compression centre) and N (rarefaction centre) have zero displacement.',
    **figs(wgraph, kind='p', lam=lam, ph=php, xmax=1.6, pts=pts)))

# PM21 中：密部與疏部先後經過一點的時間
f = 400
T_ = 1 / f
Q.append(mc(T, 2,
    r'一列頻率為 400 Hz 的聲波在空氣中傳播。一個密部的中心剛經過空氣中一點 P。再過多久，下一個疏部的中心會經過 P？',
    r'A sound wave of frequency 400 Hz travels through air. The centre of a compression has just passed a point P in the air. How long after this does the centre of the next rarefaction pass P?',
    sf(T_ / 2 * 1e3, 3) + ' ms', [sf(T_ * 1e3, 2) + ' ms', sf(T_ / 4 * 1e3, 3) + ' ms', sf(2 * T_ * 1e3, 2) + ' ms'], 'A',
    r'週期 $T=\dfrac{1}{400}=2.5$ ms。密部中心與下一個疏部中心相距 $\dfrac{\lambda}{2}$，波要用 $\dfrac{T}{2}=1.25$ ms 才前進 $\dfrac{\lambda}{2}$。B 是一個週期（下一個密部）；C 是 $\dfrac{T}{4}$（氣壓回復正常的時間）；D 是 $2T$。',
    r'Period $T=\dfrac{1}{400}=2.5$ ms. The next rarefaction centre is $\dfrac{\lambda}{2}$ behind the compression centre, and the wave takes $\dfrac{T}{2}=1.25$ ms to advance $\dfrac{\lambda}{2}$. B is one period (the next compression); C is $\dfrac{T}{4}$ (when the pressure returns to normal); D is $2T$.'))

# PM22 中：由 s–x 圖讀出密部位置
lam = 0.6
assert wstate(0.3, lam)['p'] == 'C' and wstate(0.9, lam)['p'] == 'C' and wstate(0.6, lam)['p'] == 'Rf' and wstate(0.15, lam)['s'] == 'R'
Q.append(mc(T, 2,
    r'下圖顯示一列聲波某一刻空氣粒子的位移–距離關係線圖（向右位移為正）。在 $x=0$ 至 $x=1.20$ m 之間，密部的中心位於哪裏？',
    r'The graph shows the displacement–distance graph of the air particles of a sound wave at an instant (rightward displacement is positive). Between $x=0$ and $x=1.20$ m, where are the centres of the compressions?',
    ('0.30 m 及 0.90 m', '0.30 m and 0.90 m'),
    [('0.60 m 及 1.20 m', '0.60 m and 1.20 m'), ('0.15 m 及 0.75 m', '0.15 m and 0.75 m'), ('0.45 m 及 1.05 m', '0.45 m and 1.05 m')], 'B',
    r'密部中心的位移為零，而且兩邊粒子向它靠攏：左邊位移向右（正）、右邊位移向左（負），即線圖由正值下降穿過零的點：0.30 m 及 0.90 m。A：線圖由負值上升穿過零的點是疏部中心；C、D 是位移最大之處，氣壓正常。',
    r'A compression centre has zero displacement with particles on both sides moving towards it: displaced right (positive) on the left and left (negative) on the right, i.e. where the graph crosses zero going downwards: 0.30 m and 0.90 m. A: where the graph crosses zero going upwards are rarefaction centres; C and D are points of maximum displacement, where the pressure is normal.',
    **figs(wgraph, lam=lam, ph=0.0, xmax=1.2, xt=0.15, xfmt='%.2f')))

# PM23 難：由密部移動求頻率
x0, x1, dt, lam = 0.25, 0.42, 0.50e-3, 0.68
v = (x1 - x0) / dt
f = v / lam
Q.append(mc(T, 3,
    r'一列聲波在空氣中向右傳播，相鄰兩個密部中心相距 0.68 m。在 $t=0$，一個密部中心位於 $x=0.25$ m；在 $t=0.50$ ms，這個密部中心移到 $x=0.42$ m。聲波的頻率是多少？',
    r'A sound wave travels to the right through air, and adjacent compression centres are 0.68 m apart. At $t=0$ a compression centre is at $x=0.25$ m; at $t=0.50$ ms this compression centre has moved to $x=0.42$ m. What is the frequency of the sound wave?',
    sf(f, 3) + ' Hz', [sf(v / 0.17, 3) + ' Hz', sf(1 / (2 * dt), 3) + ' Hz', sf(v / (2 * lam), 3) + ' Hz'], 'C',
    r'聲速 $v=\dfrac{0.42-0.25}{0.50\times10^{-3}}=%s$ %s；$\lambda=0.68$ m，$f=\dfrac{v}{\lambda}=%s$ Hz。（密部在 0.50 ms 內移動了 $\dfrac{\lambda}{4}$，所以 $T=2.0$ ms。）A：把 0.17 m 當作波長；B：誤把 0.50 ms 當作半個週期；D：把相鄰密部的距離當作半個波長。' % (sf(v, 3), VS, sf(f, 3)),
    r'Speed $v=\dfrac{0.42-0.25}{0.50\times10^{-3}}=%s$ %s; $\lambda=0.68$ m, $f=\dfrac{v}{\lambda}=%s$ Hz. (The compression moves $\dfrac{\lambda}{4}$ in 0.50 ms, so $T=2.0$ ms.) A: 0.17 m taken as the wavelength; B: 0.50 ms wrongly taken as half a period; D: the compression spacing taken as half a wavelength.' % (sf(v, 3), VS, sf(f, 3))))

# PM24 中：粒子排列圖讀位移
ph = 0.0
assert wstate(6, 8, ph)['s'] == 'L'
Q.append(mc(T, 2,
    r'一列聲波在空氣中傳播。下圖上排顯示一排空氣粒子的平衡位置，下排顯示同一排粒子在某一刻的位置。字母標示每隔兩粒粒子的平衡位置；字母所標的粒子在兩排都以黑色大點表示，其餘粒子以灰色小點表示。此刻在 S 的粒子的位移是多少？',
    r'A sound wave travels through air. The upper row of the figure shows the equilibrium positions of a row of air particles, and the lower row shows the positions of the same particles at an instant. The letters mark the equilibrium positions of every third particle; the lettered particles are drawn as large black dots in both rows and the other particles as small grey dots. What is the displacement of the particle at S at this instant?',
    ('2 cm，向左', '2 cm to the left'),
    [('2 cm，向右', '2 cm to the right'), ('4 cm，向左', '4 cm to the left'), ('零', 'Zero')], 'D',
    r'S 的粒子（黑色大點）此刻在 S 左方相鄰粒子的平衡位置上，即向左移了一個粒子間距 2 cm。（S 正下方附近的灰點是 S 右方相鄰的粒子，不是 S 的粒子。）A：方向弄錯；B：把位移誤讀為兩個粒子間距；C：S 不是密部或疏部的中心，位移不是零。',
    r'The particle from S (large black dot) is now at the equilibrium position of its left-hand neighbour, i.e. it has moved one spacing, 2 cm, to the left. (The grey dot almost directly below S is its right-hand neighbour, not the particle from S.) A: wrong direction; B: the displacement misread as two spacings; C: S is not a compression or rarefaction centre, so its displacement is not zero.',
    fig_zh=prow('zh', 19, 12, 1.0, ph, LET, every=3, note=NOTE_ZH, hl=True), fig_en=prow('en', 19, 12, 1.0, ph, LET, every=3, note=NOTE_EN, hl=True)))

# PM25 易：頻率加倍
Q.append(mc(T, 1,
    r'一個揚聲器發出的聲音在空氣中傳播，密部中心與相鄰疏部中心相距 0.40 m。若把聲音的頻率加倍（聲速不變），密部中心與相鄰疏部中心相距多少？',
    r'The sound from a loudspeaker travels through air, and the centre of a compression is 0.40 m from the centre of the adjacent rarefaction. If the frequency of the sound is doubled (speed of sound unchanged), what is the distance between a compression centre and the adjacent rarefaction centre?',
    '0.20 m', ['0.40 m', '0.80 m', '0.10 m'], 'A',
    r'$\lambda=\dfrac{v}{f}$，頻率加倍，波長減半，所有距離都減半：$\dfrac{0.40}{2}=0.20$ m。B：以為距離不變；C：把關係弄反；D：減至四分之一。',
    r'$\lambda=\dfrac{v}{f}$: doubling the frequency halves the wavelength, so all such distances are halved: $\dfrac{0.40}{2}=0.20$ m. B: distance unchanged; C: relation reversed; D: reduced to a quarter.'))

# PM26 易：位移最大的粒子
Q.append(mc(T, 1,
    r'一列聲波在空氣中傳播。某一刻，一粒空氣粒子處於最大位移。此刻該粒子的速率及該處的氣壓分別是怎樣的？',
    r'A sound wave travels through air. At an instant, an air particle is at its maximum displacement. What are the speed of the particle and the pressure at its position at this instant?',
    ('速率為零；氣壓等於正常大氣壓', 'Speed zero; pressure equal to normal atmospheric pressure'),
    [('速率最大；氣壓等於正常大氣壓', 'Speed maximum; pressure equal to normal atmospheric pressure'),
     ('速率為零；氣壓最高', 'Speed zero; pressure highest'),
     ('速率最大；氣壓最高', 'Speed maximum; pressure highest')], 'B',
    r'粒子在最大位移處瞬時靜止，速率為零。該處位於密部與疏部之間的中點，氣壓等於正常大氣壓。C、D：氣壓最高的是密部中心，那裏的位移為零、速率最大。',
    r'At maximum displacement the particle is momentarily at rest, so its speed is zero. The point is midway between a compression and a rarefaction, where the pressure is normal. C, D: the pressure is highest at a compression centre, where the displacement is zero and the speed is maximum.'))

# PM27 中：向左傳播，疏部中心的粒子
Q.append(mc(T, 2,
    r'一列聲波在空氣中向左傳播。此刻在疏部中心的空氣粒子是怎樣運動的？',
    r'A sound wave travels to the left through air. How is the air particle at the centre of a rarefaction moving at this instant?',
    ('以最大速率向右運動', 'Moving to the right at maximum speed'),
    [('以最大速率向左運動', 'Moving to the left at maximum speed'), ('瞬時靜止', 'Momentarily at rest'),
     ('以一半的最大速率向右運動', 'Moving to the right at half the maximum speed')], 'C',
    r'疏部中心的位移為零，速率最大。在疏部中心，粒子的運動方向與波的傳播方向相反；波向左傳播，所以粒子向右運動。A 是密部中心的情況；B 是位移最大的粒子；D 沒有根據。',
    r'At a rarefaction centre the displacement is zero and the speed is maximum. There the particles move opposite to the direction of travel; the wave travels left, so the particle moves right. A describes a compression centre; B describes particles at maximum displacement; D has no basis.'))

# PM28 易：由密部距離求頻率
lam, v = 0.85, 340
Q.append(mc(T, 1,
    r'一列聲波在空氣中傳播，相鄰兩個密部中心相距 0.85 m。空氣中的聲速為 340 %s。聲波的頻率是多少？' % VS,
    r'A sound wave travels through air and adjacent compression centres are 0.85 m apart. The speed of sound in air is 340 %s. What is the frequency of the sound wave?' % VS,
    sf(v / lam, 3) + ' Hz', [sf(v / lam / 2, 3) + ' Hz', sf(2 * v / lam, 3) + ' Hz', sf(v * lam, 3) + ' Hz'], 'D',
    r'相鄰密部中心相距一個波長，$f=\dfrac{v}{\lambda}=\dfrac{340}{0.85}=%s$ Hz。A：把 0.85 m 當作半個波長（即 $\lambda=1.70$ m）；B：把 0.85 m 當作兩個波長（即 $\lambda=0.425$ m）；C：誤用 $v\lambda$。' % sf(v / lam, 3),
    r'Adjacent compression centres are one wavelength apart: $f=\dfrac{v}{\lambda}=\dfrac{340}{0.85}=%s$ Hz. A: 0.85 m taken as half a wavelength (i.e. $\lambda=1.70$ m); B: 0.85 m taken as two wavelengths (i.e. $\lambda=0.425$ m); C: $v\lambda$ used.' % sf(v / lam, 3)))

# PM29 中：粒子排列圖，哪粒瞬時靜止
ph = 0.0
assert wstate(2, 8, ph)['v'] == '0' and wstate(4, 8, ph)['p'] == 'C' and wstate(0, 8, ph)['p'] == 'Rf' and wstate(8, 8, ph)['p'] == 'Rf'
Q.append(mc(T, 2,
    r'一列聲波在空氣中向右傳播。下圖上排顯示一排空氣粒子的平衡位置，下排顯示同一排粒子在某一刻的位置。字母標示每隔兩粒粒子的平衡位置。此刻在哪一個字母位置的粒子瞬時靜止？',
    r'A sound wave travels to the right through air. The upper row of the figure shows the equilibrium positions of a row of air particles, and the lower row shows the positions of the same particles at an instant. The letters mark the equilibrium positions of every third particle. The particle at which lettered position is momentarily at rest at this instant?',
    'Q', ['P', 'R', 'T'], 'A',
    r'瞬時靜止的粒子位移最大。Q 的粒子向右移了一個間距（最大位移），所以瞬時靜止。P 和 T 是疏部中心、R 是密部中心，那裏的粒子位移為零而速率最大。',
    r'A particle that is momentarily at rest has maximum displacement. The particle from Q has moved one spacing to the right (maximum displacement), so it is momentarily at rest. P and T are rarefaction centres and R is a compression centre, where the displacement is zero and the speed is maximum.',
    fig_zh=prow('zh', 19, 12, 1.0, ph, LET, every=3, arrow=1, note=NOTE_ZH), fig_en=prow('en', 19, 12, 1.0, ph, LET, every=3, arrow=1, note=NOTE_EN)))

# PM30 難：兩個時刻的位移圖
lam = 0.8
assert wstate(0.4, lam, 0.0, 1)['p'] == 'C' and wstate(0.4, lam, 0.0, 1)['v'] == 'R'
Q.append(mc(T, 3,
    r'下圖的實線顯示一列聲波在 $t=0$ 時空氣粒子的位移–距離關係線圖（向右位移為正），虛線顯示 0.30 ms 後的線圖。已知 0.30 ms 少於半個週期。在 $t=0$，$x=0.40$ m 處是密部還是疏部的中心？該處的空氣粒子正向哪方運動？',
    r'In the graph, the solid curve shows the displacement–distance graph of the air particles of a sound wave at $t=0$ (rightward displacement is positive), and the dashed curve shows the graph 0.30 ms later. It is known that 0.30 ms is less than half a period. At $t=0$, is $x=0.40$ m the centre of a compression or a rarefaction? In which direction is the air particle there moving?',
    ('密部；向右', 'Compression; to the right'),
    [('密部；向左', 'Compression; to the left'), ('疏部；向右', 'Rarefaction; to the right'), ('疏部；向左', 'Rarefaction; to the left')], 'B',
    r'虛線是實線向右移了一點，所以波向右傳播。在 $x=0.40$ m，左邊粒子向右位移、右邊粒子向左位移，是密部中心。由圖可見該點的位移由零變為正值（虛線在該處高於零），即粒子向右運動；密部中心的粒子與傳播方向同向運動，亦吻合。',
    r'The dashed curve is the solid curve shifted slightly to the right, so the wave travels to the right. At $x=0.40$ m, particles on the left are displaced right and those on the right are displaced left, so it is a compression centre. The displacement there changes from zero to positive (the dashed curve is above zero there), so the particle moves right; this agrees with the rule that particles at a compression centre move in the direction of travel.',
    **figs(wgraph, lam=lam, ph=0.0, xmax=1.6, dashed=-PI / 4)))

# PM31 中：由位移–時間圖求密部至疏部距離
T_ms, v = 2.0, 340
f = 1 / (T_ms * 1e-3)
lam = v / f
Q.append(mc(T, 2,
    r'一列聲波在空氣中傳播，聲速為 340 %s。下圖顯示空氣中某一粒空氣粒子的位移–時間關係線圖。密部中心與相鄰疏部中心相距多少？' % VS,
    r'A sound wave travels through air at 340 %s. The graph shows the displacement–time graph of an air particle. What is the distance between the centre of a compression and the centre of the adjacent rarefaction?' % VS,
    sf(lam / 2, 2) + ' m', [sf(lam, 2) + ' m', sf(lam / 4, 2) + ' m', sf(2 * lam, 3) + ' m'], 'C',
    r'由圖得週期 $T=2.0$ ms，$f=500$ Hz，$\lambda=\dfrac{340}{500}=%s$ m。密部中心至相鄰疏部中心 $=\dfrac{\lambda}{2}=%s$ m。A：一個波長；B：$\dfrac{\lambda}{4}$；D：把整幅圖的 4.0 ms 當作週期，得出 1.36 m 並當作答案。' % (sf(lam, 2), sf(lam / 2, 2)),
    r'From the graph, $T=2.0$ ms, $f=500$ Hz and $\lambda=\dfrac{340}{500}=%s$ m. Compression centre to adjacent rarefaction centre $=\dfrac{\lambda}{2}=%s$ m. A: one wavelength; B: $\dfrac{\lambda}{4}$; D: the whole 4.0 ms of the graph taken as the period, giving 1.36 m.' % (sf(lam, 2), sf(lam / 2, 2)),
    **figs(tgraph, 's', 2.0)))

# PM32 中：由氣壓–時間圖找位移最大時刻
Q.append(mc(T, 2,
    r'一個細小的氣壓感應器放在聲波經過的空氣中一點 P。下圖顯示 P 處的氣壓變化–時間關係線圖。在以下哪一個時刻，P 處的空氣粒子的位移最大？',
    r'A small pressure sensor is placed at a point P in the air through which a sound wave passes. The graph shows the pressure change–time graph at P. At which of the following instants is the displacement of the air particle at P maximum?',
    '$t=1.0$ ms', ['$t=0.5$ ms', '$t=1.5$ ms', '$t=2.5$ ms'], 'D',
    r'位移最大時，粒子位於密部與疏部之間，氣壓等於正常大氣壓，即氣壓變化為零。在選項中只有 $t=1.0$ ms 的氣壓變化為零。$t=0.5$ ms 及 2.5 ms 是密部中心經過 P（氣壓最高），$t=1.5$ ms 是疏部中心經過 P（氣壓最低），這些時刻粒子位移都是零。',
    r'At maximum displacement the particle is midway between a compression and a rarefaction, where the pressure is normal, i.e. the pressure change is zero. Among the options, only $t=1.0$ ms has zero pressure change. At $t=0.5$ ms and 2.5 ms a compression centre passes P (highest pressure); at $t=1.5$ ms a rarefaction centre passes P (lowest pressure); the displacement is zero at these instants.',
    **figs(tgraph, 'p', 2.0)))

# PM33 難：相距 λ/4 的兩粒粒子
Q.append(mc(T, 3,
    r'一列聲波在空氣中向右傳播。P 和 Q 是兩粒空氣粒子，Q 的平衡位置在 P 的平衡位置右方 $\dfrac{\lambda}{4}$（$\lambda$ 為波長）。某一刻，P 正處於密部的中心。以下哪些描述此刻的 Q 是正確的？\\ (1) Q 向左的位移最大。\\ (2) Q 處的氣壓等於正常大氣壓。\\ (3) Q 瞬時靜止。',
    r'A sound wave travels to the right through air. P and Q are two air particles; the equilibrium position of Q is $\dfrac{\lambda}{4}$ to the right of that of P ($\lambda$ is the wavelength). At an instant, P is at the centre of a compression. Which of the following statements about Q at this instant are correct?\\ (1) Q has maximum displacement to the left.\\ (2) The pressure at Q equals normal atmospheric pressure.\\ (3) Q is momentarily at rest.',
    *sts('123', ['12', '2', '13']), 'A',
    r'密部中心右方的粒子向左位移（向密部靠攏），距密部中心 $\dfrac{\lambda}{4}$ 的粒子位移最大，(1) 對。位移最大之處氣壓正常，(2) 對；粒子在最大位移處瞬時靜止，(3) 對。',
    r'Particles to the right of a compression centre are displaced to the left (towards the compression); the particle $\dfrac{\lambda}{4}$ from the centre has maximum displacement, so (1) is correct. At maximum displacement the pressure is normal, so (2) is correct, and the particle is momentarily at rest, so (3) is correct.'))

# =====================================================================
# pressure SQ 20
# =====================================================================
# PSQ1 易：s–x 圖辨認
lam, v = 1.0, 340
pts = [(0.25, 'P'), (0.5, 'Q'), (0.75, 'R'), (1.0, 'S'), (1.25, 'T')]
assert wstate(0.5, lam)['p'] == 'C' and wstate(1.0, lam)['p'] == 'Rf'
Q.append(sq(T, 1,
    r'一列聲波在空氣中傳播。下圖顯示某一刻空氣粒子的位移–距離關係線圖（向右位移為正）。P、Q、R、S、T 是五粒空氣粒子的平衡位置。空氣中的聲速為 340 %s。' % VS,
    r'A sound wave travels through air. The graph shows the displacement–distance graph of the air particles at an instant (rightward displacement is positive). P, Q, R, S and T are the equilibrium positions of five air particles. The speed of sound in air is 340 %s.' % VS,
    [P(1, 1, r'哪一點是密部的中心？', r'Which point is the centre of a compression?',
       r'Q', r'Q', '1A'),
     P(1, 1, r'哪一點是疏部的中心？', r'Which point is the centre of a rarefaction?',
       r'S', r'S', '1A'),
     P(1, 1, r'在哪些點，氣壓等於正常大氣壓？', r'At which points is the pressure equal to normal atmospheric pressure?',
       r'P、R、T（位移最大之處）', r'P, R and T (points of maximum displacement)', '1A'),
     P(2, 2, r'求聲波的頻率。', r'Find the frequency of the sound wave.',
       r'由圖，$\lambda=1.0$ m \quad 1M\\ $f=\dfrac{v}{\lambda}=\dfrac{340}{1.0}=%s$ Hz \quad 1A' % sf(v / lam, 3),
       r'From the graph, $\lambda=1.0$ m \quad 1M\\ $f=\dfrac{v}{\lambda}=\dfrac{340}{1.0}=%s$ Hz \quad 1A' % sf(v / lam, 3), '1M+1A')],
    **figs(wgraph, lam=lam, ph=0.0, xmax=2.0, xt=0.25, xfmt='%.2f', pts=pts)))

# PSQ2 易：粒子排列圖
ph = PI
assert [j for j in range(7) if wstate(3 * j, 12, ph)['p'] == 'C'] == [0, 4]
lam_cm = 12 * 1.5
f = 340 / (lam_cm / 100)
NZ2, NE2 = '相鄰粒子的平衡位置相距 1.5 cm', 'adjacent equilibrium positions are 1.5 cm apart'
Q.append(sq(T, 1,
    r'一列聲波在空氣中傳播。下圖上排顯示一排空氣粒子的平衡位置，下排顯示同一排粒子在某一刻的位置。字母標示每隔兩粒粒子的平衡位置。空氣中的聲速為 340 %s。' % VS,
    r'A sound wave travels through air. The upper row of the figure shows the equilibrium positions of a row of air particles, and the lower row shows their positions at an instant. The letters mark the equilibrium positions of every third particle. The speed of sound in air is 340 %s.' % VS,
    [P(1, 1, r'寫出聲波的振幅。', r'State the amplitude of the sound wave.',
       r'1.5 cm', r'1.5 cm', '1A'),
     P(1, 1, r'寫出聲波的波長。', r'State the wavelength of the sound wave.',
       r'18 cm（P 至 T 的距離）', r'18 cm (distance from P to T)', '1A'),
     P(1, 1, r'寫出圖中所有密部中心的字母。', r'Write down the letters of all the compression centres in the figure.',
       r'P、T', r'P and T', '1A'),
     P(2, 2, r'求聲波的頻率。', r'Find the frequency of the sound wave.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.18}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sf(f, 3),
       r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.18}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sf(f, 3), '1M+1A')],
    fig_zh=prow('zh', 19, 12, 1.0, ph, LET, every=3, note=NZ2), fig_en=prow('en', 19, 12, 1.0, ph, LET, every=3, note=NE2)))

# PSQ3 中：氣壓圖轉位移圖
lam, v = 1.2, 340
php = 0.0
phs_ = php + PI / 2
assert wstate(0.3, lam, phs_)['p'] == 'C' and wstate(0.9, lam, phs_)['p'] == 'Rf' and wstate(0.0, lam, phs_)['s'] == 'R' and wstate(0.6, lam, phs_)['s'] == 'L'
Q.append(sq(T, 2,
    r'一列聲波在空氣中傳播，聲速為 340 %s。下圖顯示某一刻的氣壓變化–距離關係線圖。' % VS,
    r'A sound wave travels through air at 340 %s. The graph shows the pressure change–distance graph at an instant.' % VS,
    [P(2, 2, r'求聲波的頻率。', r'Find the frequency of the sound wave.',
       r'$\lambda=1.2$ m \quad 1M\\ $f=\dfrac{340}{1.2}=%s$ Hz \quad 1A' % sf(v / lam, 3),
       r'$\lambda=1.2$ m \quad 1M\\ $f=\dfrac{340}{1.2}=%s$ Hz \quad 1A' % sf(v / lam, 3), '1M+1A'),
     P(2, 2, r'在 $x=0$ 至 $x=2.4$ m 之間，寫出空氣粒子位移為零的所有位置。',
       r'Between $x=0$ and $x=2.4$ m, write down all the positions where the displacement of the air particles is zero.',
       r'密部中心 0.3 m、1.5 m \quad 1\\ 疏部中心 0.9 m、2.1 m \quad 1',
       r'Compression centres 0.3 m and 1.5 m \quad 1\\ Rarefaction centres 0.9 m and 2.1 m \quad 1', '1+1'),
     P(2, 3, r'描述同一刻空氣粒子的位移–距離關係線圖（向右位移為正）：寫出向右位移最大及向左位移最大的位置。',
       r'Describe the displacement–distance graph of the air particles at the same instant (rightward displacement positive): state the positions of maximum rightward displacement and maximum leftward displacement.',
       r'粒子向密部中心靠攏。向右位移最大：$x=0$、1.2 m、2.4 m（右方是密部）\quad 1\\ 向左位移最大：$x=0.6$ m、1.8 m（左方是密部）\quad 1',
       r'Particles are displaced towards compression centres. Maximum rightward displacement: $x=0$, 1.2 m, 2.4 m (compression to the right) \quad 1\\ Maximum leftward displacement: $x=0.6$ m, 1.8 m (compression to the left) \quad 1', '1+1')],
    **figs(wgraph, kind='p', lam=lam, ph=php, xmax=2.4, xt=0.3)))

# PSQ4 中：氣壓感應器的 p–t 圖
T_ms, v = 4.0, 340
f = 1000 / T_ms
lam = v / f
Q.append(sq(T, 2,
    r'一個揚聲器發出單一頻率的聲音。一個細小的氣壓感應器放在揚聲器前方空氣中的一點 X，下圖顯示 X 處的氣壓變化–時間關係線圖。空氣中的聲速為 340 %s。' % VS,
    r'A loudspeaker emits sound of a single frequency. A small pressure sensor is placed at a point X in the air in front of the loudspeaker. The graph shows the pressure change–time graph at X. The speed of sound in air is 340 %s.' % VS,
    [P(2, 2, r'求聲音的頻率。', r'Find the frequency of the sound.',
       r'$T=4.0$ ms \quad 1M\\ $f=\dfrac{1}{4.0\times10^{-3}}=%s$ Hz \quad 1A' % sf(f, 3),
       r'$T=4.0$ ms \quad 1M\\ $f=\dfrac{1}{4.0\times10^{-3}}=%s$ Hz \quad 1A' % sf(f, 3), '1M+1A'),
     P(2, 2, r'求密部中心與相鄰疏部中心之間的距離。', r'Find the distance between a compression centre and the adjacent rarefaction centre.',
       r'$\lambda=\dfrac{340}{%s}=%s$ m \quad 1M\\ 距離 $=\dfrac{\lambda}{2}=%s$ m \quad 1A' % (sf(f, 3), sf(lam, 3), sf(lam / 2, 3)),
       r'$\lambda=\dfrac{340}{%s}=%s$ m \quad 1M\\ Distance $=\dfrac{\lambda}{2}=%s$ m \quad 1A' % (sf(f, 3), sf(lam, 3), sf(lam / 2, 3)), '1M+1A'),
     P(2, 2, r'在 $t=0$ 至 $t=4.0$ ms 之間，X 處的空氣粒子在哪些時刻位移最大？解釋你的答案。',
       r'Between $t=0$ and $t=4.0$ ms, at which instants is the displacement of the air particle at X maximum? Explain your answer.',
       r'位移最大時粒子在密部與疏部之間，氣壓等於正常大氣壓（氣壓變化為零）\quad 1\\ 即 $t=0$、2.0 ms、4.0 ms \quad 1',
       r'At maximum displacement the particle is midway between a compression and a rarefaction, where the pressure is normal (zero pressure change) \quad 1\\ i.e. $t=0$, 2.0 ms and 4.0 ms \quad 1', '1+1')],
    **figs(tgraph, 'p', T_ms, tt=1.0)))

# PSQ5 中：揚聲器紙盆
f, v = 680, 340
lam = v / f
Q.append(sq(T, 2,
    r'一個揚聲器的紙盆以 680 Hz 的頻率前後振動，在前方空氣中產生聲波。空氣中的聲速為 340 %s。' % VS,
    r'The cone of a loudspeaker vibrates back and forth at 680 Hz, producing a sound wave in the air in front of it. The speed of sound in air is 340 %s.' % VS,
    [P(2, 3, r'解釋紙盆的振動怎樣在空氣中產生密部和疏部。', r'Explain how the vibration of the cone produces compressions and rarefactions in the air.',
       r'紙盆向前推時，把前方的空氣粒子推近，形成密部 \quad 1\\ 紙盆向後退時，前方的空氣粒子散開，形成疏部 \quad 1',
       r'When the cone moves forward it pushes the air particles in front closer together, forming a compression \quad 1\\ When the cone moves backward the air particles in front spread out, forming a rarefaction \quad 1', '1+1'),
     P(2, 2, r'某一刻，紙盆正經過平衡位置並以最大速率向前運動。此刻緊貼紙盆前方的空氣是密部中心、疏部中心，還是氣壓正常？解釋你的答案。',
       r'At an instant, the cone is passing through its equilibrium position, moving forward at maximum speed. Is the air just in front of the cone at a compression centre, at a rarefaction centre, or at normal pressure? Explain your answer.',
       r'密部中心 \quad 1\\ 緊貼紙盆的空氣粒子位移為零，並以最大速率沿傳播方向（向前）運動，這是密部中心的特徵 \quad 1',
       r'Compression centre \quad 1\\ The air particles next to the cone have zero displacement and move at maximum speed in the direction of travel (forward), which is the case at a compression centre \quad 1', '1+1'),
     P(2, 2, r'在 (b) 的一刻，與紙盆最接近的疏部中心離紙盆多遠？', r'At the instant in (b), how far from the cone is the nearest rarefaction centre?',
       r'$\lambda=\dfrac{340}{680}=%s$ m \quad 1M\\ 距離 $=\dfrac{\lambda}{2}=%s$ m \quad 1A' % (sf(lam, 2), sf(lam / 2, 2)),
       r'$\lambda=\dfrac{340}{680}=%s$ m \quad 1M\\ Distance $=\dfrac{\lambda}{2}=%s$ m \quad 1A' % (sf(lam, 2), sf(lam / 2, 2)), '1M+1A')]))

# PSQ6 中：向右傳播，四點的氣壓及運動
lam, ph = 1.0, PI
pts = [(0.25, 'W'), (0.5, 'X'), (0.75, 'Y'), (1.0, 'Z')]
S6 = [wstate(x, lam, ph, 1) for x, _ in pts]
assert [q_['p'] for q_ in S6] == ['N', 'Rf', 'N', 'C'] and S6[1]['v'] == 'L' and S6[3]['v'] == 'R'
Q.append(sq(T, 2,
    r'一列聲波在空氣中向右傳播。下圖顯示某一刻空氣粒子的位移–距離關係線圖（向右位移為正）。W、X、Y、Z 是四粒空氣粒子的平衡位置。',
    r'A sound wave travels to the right through air. The graph shows the displacement–distance graph of the air particles at an instant (rightward displacement is positive). W, X, Y and Z are the equilibrium positions of four air particles.',
    [P(2, 2, r'以「最高」、「最低」或「正常」描述 W、X、Y、Z 四點此刻的氣壓。',
       r'Describe the pressure at each of W, X, Y and Z at this instant as "highest", "lowest" or "normal".',
       r'W：正常；X：最低；Y：正常；Z：最高 \quad 全對 2，對兩至三個 1',
       r'W: normal; X: lowest; Y: normal; Z: highest \quad all correct 2, two or three correct 1', '2'),
     P(2, 2, r'X 和 Z 的粒子此刻分別向哪方運動？', r'In which directions are the particles at X and Z moving at this instant?',
       r'X：向左 \quad 1\\ Z：向右 \quad 1', r'X: to the left \quad 1\\ Z: to the right \quad 1', '1+1'),
     P(1, 2, r'解釋為何此刻 Y 的粒子瞬時靜止。', r'Explain why the particle at Y is momentarily at rest at this instant.',
       r'Y 的粒子處於（向右的）最大位移，正在改變運動方向，所以瞬時靜止 \quad 1',
       r'The particle at Y is at its maximum (rightward) displacement and is about to reverse its direction, so it is momentarily at rest \quad 1', '1')],
    **figs(wgraph, lam=lam, ph=ph, xmax=2.0, xt=0.25, xfmt='%.2f', pts=pts, arrow=1)))

# PSQ7 難：兩個時刻的位移圖
lam, dx, dt = 0.68, 0.17, 0.50e-3
v = dx / dt
f = v / lam
assert wstate(0.34, lam)['p'] == 'C' and wstate(0.34, lam, 0, 1)['v'] == 'R'
Q.append(sq(T, 3,
    r'下圖的實線顯示一列聲波在 $t=0$ 時空氣粒子的位移–距離關係線圖（向右位移為正），虛線顯示 $t=0.50$ ms 時的線圖。已知 0.50 ms 少於半個週期。',
    r'In the graph, the solid curve shows the displacement–distance graph of the air particles of a sound wave at $t=0$ (rightward displacement is positive), and the dashed curve shows the graph at $t=0.50$ ms. It is known that 0.50 ms is less than half a period.',
    [P(2, 2, r'這列聲波向哪方傳播？解釋你的答案。', r'In which direction does the sound wave travel? Explain your answer.',
       r'向右 \quad 1\\ 在少於半個週期內，波形只移動了少於 $\dfrac{\lambda}{2}$；虛線是實線向右移了 0.17 m（$\dfrac{\lambda}{4}$）\quad 1',
       r'To the right \quad 1\\ In less than half a period the waveform moves less than $\dfrac{\lambda}{2}$; the dashed curve is the solid curve shifted 0.17 m ($\dfrac{\lambda}{4}$) to the right \quad 1', '1+1'),
     P(2, 2, r'求聲速。', r'Find the speed of sound.',
       r'$v=\dfrac{0.17}{0.50\times10^{-3}}$ \quad 1M\\ $=%s$ %s \quad 1A' % (sf(v, 3), VS),
       r'$v=\dfrac{0.17}{0.50\times10^{-3}}$ \quad 1M\\ $=%s$ %s \quad 1A' % (sf(v, 3), VS), '1M+1A'),
     P(2, 2, r'求聲波的頻率。', r'Find the frequency of the sound wave.',
       r'$\lambda=0.68$ m \quad 1M\\ $f=\dfrac{%s}{0.68}=%s$ Hz \quad 1A' % (sf(v, 3), sf(f, 3)),
       r'$\lambda=0.68$ m \quad 1M\\ $f=\dfrac{%s}{0.68}=%s$ Hz \quad 1A' % (sf(v, 3), sf(f, 3)), '1M+1A'),
     P(1, 2, r'在 $t=0$，$x=0.34$ m 處的空氣粒子向哪方運動？', r'At $t=0$, in which direction is the air particle at $x=0.34$ m moving?',
       r'向右（該處是密部中心，粒子沿傳播方向運動；虛線在該處高於零亦可證明）\quad 1',
       r'To the right (it is a compression centre, where particles move in the direction of travel; the dashed curve is above zero there) \quad 1', '1')],
    **figs(wgraph, lam=lam, ph=0.0, xmax=1.36, xt=0.17, xfmt='%.2f', dashed=-PI / 2)))

# PSQ8 中：向左傳播
lam, ph = 0.8, PI / 2
pts = [(0.2, 'K'), (0.4, 'M'), (0.6, 'N'), (0.8, 'R')]
assert wstate(0.2, lam, ph, -1)['v'] == 'L' and wstate(0.6, lam, ph, -1)['v'] == 'R' and wstate(0.2, lam, ph)['p'] == 'C'
Q.append(sq(T, 2,
    r'一列週期為 $T$ 的聲波在空氣中向左傳播。下圖顯示某一刻空氣粒子的位移–距離關係線圖（向右位移為正）。K、M、N、R 是四粒空氣粒子的平衡位置。',
    r'A sound wave of period $T$ travels to the left through air. The graph shows the displacement–distance graph of the air particles at an instant (rightward displacement is positive). K, M, N and R are the equilibrium positions of four air particles.',
    [P(2, 2, r'此刻 K 和 N 的粒子分別向哪方運動？', r'In which directions are the particles at K and N moving at this instant?',
       r'K：向左 \quad 1\\ N：向右 \quad 1', r'K: to the left \quad 1\\ N: to the right \quad 1', '1+1'),
     P(1, 1, r'K、M、N、R 之中，哪一點是密部的中心？', r'Which of K, M, N and R is the centre of a compression?',
       r'K', r'K', '1A'),
     P(2, 2, r'經過 $\dfrac{T}{4}$ 後，原本在 K 的密部中心移到哪裏？', r'After a time of $\dfrac{T}{4}$, where has the compression centre originally at K moved to?',
       r'波在 $\dfrac{T}{4}$ 內前進 $\dfrac{\lambda}{4}=0.2$ m \quad 1M\\ 向左移到 $x=0$ \quad 1A',
       r'The wave advances $\dfrac{\lambda}{4}=0.2$ m in $\dfrac{T}{4}$ \quad 1M\\ It moves left to $x=0$ \quad 1A', '1M+1A')],
    **figs(wgraph, lam=lam, ph=ph, xmax=1.6, pts=pts, arrow=-1)))

# PSQ9 難：某粒子的位移–時間圖
T_ms, v = 4.0, 340
f = 1000 / T_ms
lam = v / f
Q.append(sq(T, 3,
    r'一列聲波在空氣中向右傳播，聲速為 340 %s。下圖顯示空氣中一點 P 的空氣粒子的位移–時間關係線圖（向右位移為正）。' % VS,
    r'A sound wave travels to the right through air at 340 %s. The graph shows the displacement–time graph of the air particle at a point P (rightward displacement is positive).' % VS,
    [P(2, 2, r'求聲波的波長。', r'Find the wavelength of the sound wave.',
       r'$f=\dfrac{1}{4.0\times10^{-3}}=250$ Hz \quad 1M\\ $\lambda=\dfrac{340}{250}=%s$ m \quad 1A' % sf(lam, 3),
       r'$f=\dfrac{1}{4.0\times10^{-3}}=250$ Hz \quad 1M\\ $\lambda=\dfrac{340}{250}=%s$ m \quad 1A' % sf(lam, 3), '1M+1A'),
     P(2, 2, r'在 $t=0$，P 是密部中心、疏部中心，還是氣壓正常？解釋你的答案。',
       r'At $t=0$, is P at a compression centre, at a rarefaction centre, or at normal pressure? Explain your answer.',
       r'在 $t=0$，P 的位移為零，並以最大速率向右（正方向）運動 \quad 1\\ 波向右傳播，粒子沿傳播方向運動之處是密部中心 \quad 1',
       r'At $t=0$ the displacement of P is zero and it is moving to the right (positive direction) at maximum speed \quad 1\\ The wave travels to the right; where particles move in the direction of travel is a compression centre \quad 1', '1+1'),
     P(1, 1, r'在 $t=1.0$ ms，P 處的氣壓是怎樣的？', r'What is the pressure at P at $t=1.0$ ms?',
       r'等於正常大氣壓（位移最大）\quad 1', r'Equal to normal atmospheric pressure (maximum displacement) \quad 1', '1'),
     P(1, 1, r'寫出 P 第一次成為疏部中心的時刻。', r'State the first instant at which P is at a rarefaction centre.',
       r'$t=2.0$ ms（位移為零並向左運動）\quad 1', r'$t=2.0$ ms (zero displacement, moving left) \quad 1', '1')],
    **figs(tgraph, 's', T_ms, tt=1.0)))

# PSQ10 中：彈簧上的縱波
fs = 2.0
lam_cm = 30.0
Q.append(sq(T, 2,
    r'一名學生把一條長彈簧平放在光滑的桌上，在一端沿彈簧方向以 2.0 Hz 的頻率來回推拉，產生一列向右傳播的波。下圖顯示某一刻彈簧的情況，下方的尺以 cm 為單位。',
    r'A student lays a long spring on a smooth bench and pushes and pulls one end back and forth along the spring at a frequency of 2.0 Hz, producing a wave travelling to the right. The figure shows the spring at an instant; the scale below is in cm.',
    [P(2, 2, r'這列波是橫波還是縱波？解釋你的答案。', r'Is this wave transverse or longitudinal? Explain your answer.',
       r'縱波 \quad 1\\ 線圈的振動方向與波的傳播方向平行 \quad 1',
       r'Longitudinal \quad 1\\ The coils vibrate parallel to the direction of travel of the wave \quad 1', '1+1'),
     P(2, 2, r'由圖求這列波的波長。', r'Find the wavelength of the wave from the figure.',
       r'相鄰兩個密部中心約在 15 cm 及 45 cm \quad 1M\\ $\lambda=30$ cm \quad 1A',
       r'Adjacent compression centres are at about 15 cm and 45 cm \quad 1M\\ $\lambda=30$ cm \quad 1A', '1M+1A'),
     P(2, 2, r'求這列波的速率。', r'Find the speed of the wave.',
       r'$v=f\lambda=(2.0)(0.30)$ \quad 1M\\ $=%s$ %s \quad 1A' % (sf(fs * lam_cm / 100, 2), VS),
       r'$v=f\lambda=(2.0)(0.30)$ \quad 1M\\ $=%s$ %s \quad 1A' % (sf(fs * lam_cm / 100, 2), VS), '1M+1A')],
    fig_zh=spring('zh', 25, 12, 1.2, 0.0, ruler=(lambda j: '%d' % (10 * j) if j < 6 else '60 cm', 4, 6)),
    fig_en=spring('en', 25, 12, 1.2, 0.0, ruler=(lambda j: '%d' % (10 * j) if j < 6 else '60 cm', 4, 6))))

# PSQ11 中：評論說法
f, v = 1000, 340
lam = v / f
Q.append(sq(T, 2,
    r'一列頻率為 1000 Hz 的聲波在空氣中傳播，聲速為 340 %s。一名學生說：「空氣粒子位移最大的地方，氣壓也最高。」' % VS,
    r'A sound wave of frequency 1000 Hz travels through air at 340 %s. A student says, "Where the displacement of the air particles is maximum, the pressure is also highest."' % VS,
    [P(2, 3, r'這名學生的說法是否正確？解釋你的答案。', r'Is the student correct? Explain your answer.',
       r'不正確 \quad 1\\ 位移最大處兩邊的粒子向同一方向位移，粒子間的距離接近正常，所以氣壓正常 \quad 1',
       r'No \quad 1\\ At a point of maximum displacement the particles on both sides are displaced in the same direction, so their separation is about normal and the pressure is normal \quad 1', '1+1'),
     P(1, 1, r'氣壓最高的地方，空氣粒子的位移是多少？', r'Where the pressure is highest, what is the displacement of the air particles?',
       r'零（密部中心）\quad 1', r'Zero (compression centre) \quad 1', '1'),
     P(2, 2, r'求氣壓最高的位置與最接近的位移最大位置之間的距離。', r'Find the distance between a position of highest pressure and the nearest position of maximum displacement.',
       r'$\lambda=\dfrac{340}{1000}=0.34$ m \quad 1M\\ 距離 $=\dfrac{\lambda}{4}=%s$ m \quad 1A' % sf(lam / 4, 3),
       r'$\lambda=\dfrac{340}{1000}=0.34$ m \quad 1M\\ Distance $=\dfrac{\lambda}{4}=%s$ m \quad 1A' % sf(lam / 4, 3), '1M+1A')]))

# PSQ12 易：密部疏部與氣壓圖
lam, php = 0.8, PI
pts = [(0.2, 'J'), (0.4, 'K'), (0.6, 'M'), (0.8, 'N')]
assert wstate(0.2, lam, php + PI / 2)['p'] == 'Rf' and wstate(0.6, lam, php + PI / 2)['p'] == 'C'
Q.append(sq(T, 1,
    r'下圖顯示一列聲波在空氣中傳播時，某一刻的氣壓變化–距離關係線圖。J、K、M、N 是空氣中四點。',
    r'The graph shows the pressure change–distance graph at an instant when a sound wave travels through air. J, K, M and N are four points in the air.',
    [P(2, 3, r'以空氣粒子的分佈和氣壓，解釋「密部」和「疏部」的意思。', r'Explain the meanings of "compression" and "rarefaction" in terms of the distribution of air particles and the pressure.',
       r'密部：空氣粒子較擠迫，氣壓高於正常大氣壓 \quad 1\\ 疏部：空氣粒子較疏散，氣壓低於正常大氣壓 \quad 1',
       r'Compression: air particles closer together, pressure above normal atmospheric pressure \quad 1\\ Rarefaction: air particles further apart, pressure below normal atmospheric pressure \quad 1', '1+1'),
     P(2, 2, r'J、K、M、N 之中，哪一點是密部的中心？哪一點是疏部的中心？', r'Which of J, K, M and N is the centre of a compression? Which is the centre of a rarefaction?',
       r'密部中心：M \quad 1\\ 疏部中心：J \quad 1', r'Compression centre: M \quad 1\\ Rarefaction centre: J \quad 1', '1+1')],
    **figs(wgraph, kind='p', lam=lam, ph=php, xmax=1.6, pts=pts)))

# PSQ13 易：計算題
f, v = 425, 340
lam = v / f
Q.append(sq(T, 1,
    r'一個音叉發出頻率為 425 Hz 的聲音，聲音在空氣中以 340 %s 傳播。' % VS,
    r'A tuning fork emits sound of frequency 425 Hz, which travels through air at 340 %s.' % VS,
    [P(2, 2, r'求聲波的波長。', r'Find the wavelength of the sound wave.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{340}{425}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(lam, 2),
       r'$\lambda=\dfrac{v}{f}=\dfrac{340}{425}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(lam, 2), '1M+1A'),
     P(1, 1, r'寫出密部中心與相鄰疏部中心之間的距離。', r'State the distance between a compression centre and the adjacent rarefaction centre.',
       r'%s m' % sf(lam / 2, 2), r'%s m' % sf(lam / 2, 2), '1A'),
     P(2, 2, r'空氣中一點 P 此刻是密部的中心。最少要再過多久，P 才成為疏部的中心？', r'A point P in the air is now at a compression centre. What is the minimum time before P is at a rarefaction centre?',
       r'$t=\dfrac{T}{2}=\dfrac{1}{2(425)}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(1 / 850, 3),
       r'$t=\dfrac{T}{2}=\dfrac{1}{2(425)}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(1 / 850, 3), '1M+1A')]))

# PSQ14 中：粒子排列，向左傳播
ph = 0.0
assert [j for j in range(7) if wstate(3 * j, 12, ph, -1)['v'] == 'R'] == [0, 4]
assert [j for j in range(7) if wstate(3 * j, 12, ph)['v'] == '0'] == [1, 3, 5]
Q.append(sq(T, 2,
    r'一列聲波在空氣中向左傳播。下圖上排顯示一排空氣粒子的平衡位置，下排顯示同一排粒子在某一刻的位置。字母標示每隔兩粒粒子的平衡位置。',
    r'A sound wave travels to the left through air. The upper row of the figure shows the equilibrium positions of a row of air particles, and the lower row shows their positions at an instant. The letters mark the equilibrium positions of every third particle.',
    [P(1, 1, r'寫出所有疏部中心的字母。', r'Write down the letters of all the rarefaction centres.',
       r'P、T', r'P and T', '1A'),
     P(2, 2, r'寫出此刻以最大速率向右運動的粒子的字母，並解釋你的答案。', r'Write down the letters of the particles moving to the right at maximum speed at this instant, and explain your answer.',
       r'P、T \quad 1\\ 它們是疏部中心，位移為零而速率最大；在疏部中心，粒子的運動方向與傳播方向（向左）相反 \quad 1',
       r'P and T \quad 1\\ They are rarefaction centres, with zero displacement and maximum speed; there particles move opposite to the direction of travel (left) \quad 1', '1+1'),
     P(1, 1, r'寫出此刻瞬時靜止的粒子的字母。', r'Write down the letters of the particles that are momentarily at rest.',
       r'Q、S、U', r'Q, S and U', '1A')],
    fig_zh=prow('zh', 19, 12, 1.0, ph, LET, every=3, arrow=-1), fig_en=prow('en', 19, 12, 1.0, ph, LET, every=3, arrow=-1)))

# PSQ15 易：相距半個波長的兩點
f, v, d = 500, 340, 0.34
lam = v / f
Q.append(sq(T, 1,
    r'一個揚聲器發出頻率為 500 Hz 的聲音，聲速為 340 %s。P 和 Q 是揚聲器前方同一直線上的兩點，相距 0.34 m。' % VS,
    r'A loudspeaker emits sound of frequency 500 Hz; the speed of sound is 340 %s. P and Q are two points on the same straight line in front of the loudspeaker, 0.34 m apart.' % VS,
    [P(2, 2, r'求聲波的波長。', r'Find the wavelength of the sound wave.',
       r'$\lambda=\dfrac{340}{500}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(lam, 2), r'$\lambda=\dfrac{340}{500}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(lam, 2), '1M+1A'),
     P(2, 2, r'某一刻 P 是密部的中心。此刻 Q 處的情況是怎樣的？解釋你的答案。', r'At an instant P is at a compression centre. What is the situation at Q at this instant? Explain your answer.',
       r'Q 是疏部的中心 \quad 1\\ PQ $=0.34$ m $=\dfrac{\lambda}{2}$，密部中心與相鄰疏部中心相距半個波長 \quad 1',
       r'Q is at a rarefaction centre \quad 1\\ PQ $=0.34$ m $=\dfrac{\lambda}{2}$, and a compression centre and the adjacent rarefaction centre are half a wavelength apart \quad 1', '1+1')]))

# PSQ16 難：向左為正的位移圖
lam = 0.8
pts = [(0.2, 'P'), (0.4, 'Q'), (0.8, 'R'), (1.0, 'S')]
assert wstate(0.8, lam, PI)['p'] == 'C' and wstate(0.4, lam, PI, 1)['v'] == 'L'
Q.append(sq(T, 3,
    r'一列聲波在空氣中向右傳播。下圖顯示某一刻空氣粒子的位移–距離關係線圖，但這幅圖取\textbf{向左}的位移為正。P、Q、R、S 是四粒空氣粒子的平衡位置。',
    r'A sound wave travels to the right through air. The graph shows the displacement–distance graph of the air particles at an instant, but this graph takes \textbf{leftward} displacement as positive. P, Q, R and S are the equilibrium positions of four air particles.',
    [P(2, 2, r'P、Q、R、S 之中，哪一點是密部的中心？解釋你的答案。', r'Which of P, Q, R and S is the centre of a compression? Explain your answer.',
       r'R \quad 1\\ R 左邊的粒子位移為負即向右，右邊的粒子位移為正即向左，粒子都向 R 靠攏 \quad 1',
       r'R \quad 1\\ Particles to the left of R have negative displacement, i.e. to the right; those to the right have positive displacement, i.e. to the left; so particles move towards R \quad 1', '1+1'),
     P(2, 3, r'描述同一刻的氣壓變化–距離關係線圖：寫出 $x=0$ 至 $x=1.6$ m 之間氣壓最高和最低的位置。',
       r'Describe the pressure change–distance graph at the same instant: state the positions of highest and lowest pressure between $x=0$ and $x=1.6$ m.',
       r'最高（密部中心）：$x=0$、0.8 m、1.6 m \quad 1\\ 最低（疏部中心）：$x=0.4$ m、1.2 m \quad 1',
       r'Highest (compression centres): $x=0$, 0.8 m and 1.6 m \quad 1\\ Lowest (rarefaction centres): $x=0.4$ m and 1.2 m \quad 1', '1+1'),
     P(1, 1, r'此刻 Q 的粒子向哪方運動？', r'In which direction is the particle at Q moving at this instant?',
       r'向左（Q 是疏部中心，粒子運動方向與傳播方向相反）\quad 1', r'To the left (Q is a rarefaction centre, where particles move opposite to the direction of travel) \quad 1', '1')],
    **figs(wgraph, lam=lam, ph=0.0, xmax=1.6, pts=pts, posL=True, arrow=1)))

# PSQ17 中：位移數據表
xs = list(range(0, 90, 10))
svals = [2.0 * math.sin(2 * math.pi * x / 80) for x in xs]
srow = [sf(v_, 2) if abs(v_) > 1e-9 else '0' for v_ in svals]
srow = [x.replace('-', '$-$') for x in srow]
lam, v = 0.80, 340
Q.append(sq(T, 2,
    r'一列聲波在空氣中傳播。下表列出某一刻，平衡位置在距離 $x$ 處的空氣粒子的位移 $s$（向右為正）。空氣中的聲速為 340 %s。' % VS,
    r'A sound wave travels through air. The table lists, at an instant, the displacement $s$ (rightward positive) of the air particles whose equilibrium positions are at distance $x$. The speed of sound in air is 340 %s.' % VS,
    [P(2, 2, r'寫出聲波的振幅和波長。', r'State the amplitude and the wavelength of the sound wave.',
       r'振幅 $=2.0$ $\mu$m \quad 1\\ 波長 $=80$ cm $=0.80$ m \quad 1', r'Amplitude $=2.0$ $\mu$m \quad 1\\ Wavelength $=80$ cm $=0.80$ m \quad 1', '1+1'),
     P(2, 2, r'在 $x=0$ 至 $x=80$ cm 之間，密部的中心在哪裏？解釋你的答案。', r'Between $x=0$ and $x=80$ cm, where is the centre of a compression? Explain your answer.',
       r'$x=40$ cm \quad 1\\ 該處位移為零，左邊的粒子向右位移、右邊的粒子向左位移，都向該處靠攏 \quad 1',
       r'$x=40$ cm \quad 1\\ The displacement there is zero, and particles on the left are displaced right while those on the right are displaced left, all towards it \quad 1', '1+1'),
     P(2, 2, r'求聲波的頻率。', r'Find the frequency of the sound wave.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.80}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sf(v / lam, 3),
       r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.80}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sf(v / lam, 3), '1M+1A')],
    fig_zh=table([('$x$ / cm', [str(x) for x in xs]), (r'$s$ / $\mu$m', srow)], hw=1.6, cw=1.0),
    fig_en=table([('$x$ / cm', [str(x) for x in xs]), (r'$s$ / $\mu$m', srow)], hw=1.6, cw=1.0)))

# PSQ18 難：四分之一週期後
f, v, x0 = 550, 330, 0.20
lam = v / f
Tp = 1 / f
Q.append(sq(T, 3,
    r'一列頻率為 550 Hz 的聲波在空氣中向右傳播，聲速為 330 %s。在 $t=0$，一個密部的中心位於 $x=0.20$ m。' % VS,
    r'A sound wave of frequency 550 Hz travels to the right through air at 330 %s. At $t=0$, a compression centre is at $x=0.20$ m.' % VS,
    [P(1, 1, r'求聲波的週期 $T$。', r'Find the period $T$ of the sound wave.',
       r'$T=\dfrac{1}{550}=%s$ s \quad 1A' % sci(Tp, 3), r'$T=\dfrac{1}{550}=%s$ s \quad 1A' % sci(Tp, 3), '1A'),
     P(2, 2, r'在 $t=\dfrac{T}{4}$，這個密部的中心在哪裏？', r'At $t=\dfrac{T}{4}$, where is this compression centre?',
       r'$\lambda=\dfrac{330}{550}=0.60$ m，密部前進 $\dfrac{\lambda}{4}=0.15$ m \quad 1M\\ $x=0.35$ m \quad 1A',
       r'$\lambda=\dfrac{330}{550}=0.60$ m; the compression advances $\dfrac{\lambda}{4}=0.15$ m \quad 1M\\ $x=0.35$ m \quad 1A', '1M+1A'),
     P(2, 3, r'描述平衡位置在 $x=0.20$ m 的空氣粒子在 $t=\dfrac{T}{4}$ 時的位移和該處的氣壓。解釋你的答案。',
       r'Describe the displacement of the air particle with equilibrium position at $x=0.20$ m, and the pressure there, at $t=\dfrac{T}{4}$. Explain your answer.',
       r'在 $t=0$ 它在密部中心，以最大速率向右運動；經過 $\dfrac{T}{4}$ 到達向右的最大位移 \quad 1\\ 該處氣壓等於正常大氣壓（與密部中心相距 $\dfrac{\lambda}{4}$）\quad 1',
       r'At $t=0$ it is at a compression centre moving right at maximum speed; after $\dfrac{T}{4}$ it reaches maximum displacement to the right \quad 1\\ The pressure there is normal (it is $\dfrac{\lambda}{4}$ from the compression centre) \quad 1', '1+1')]))

# PSQ19 難：評論「密部粒子靜止」
f = 256
Q.append(sq(T, 3,
    r'一個音叉發出頻率為 256 Hz 的聲音，聲音在空氣中向右傳播。一名學生說：「密部是空氣粒子擠在一起的地方，所以密部中心的粒子一定是靜止的。」',
    r'A tuning fork emits sound of frequency 256 Hz, which travels to the right through air. A student says, "A compression is where air particles crowd together, so the particle at a compression centre must be at rest."',
    [P(2, 3, r'這名學生的說法是否正確？解釋你的答案。', r'Is the student correct? Explain your answer.',
       r'不正確 \quad 1\\ 密部中心的粒子位移為零，正經過平衡位置，速率最大（並向右，即沿傳播方向運動）\quad 1',
       r'No \quad 1\\ The particle at a compression centre has zero displacement and is passing through its equilibrium position, so its speed is maximum (moving right, in the direction of travel) \quad 1', '1+1'),
     P(2, 2, r'某一刻，一粒空氣粒子正處於密部中心。它最少要再過多久才到達最大位移？', r'At an instant an air particle is at a compression centre. What is the minimum time for it to reach its maximum displacement?',
       r'$t=\dfrac{T}{4}=\dfrac{1}{4(256)}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(1 / (4 * f), 3),
       r'$t=\dfrac{T}{4}=\dfrac{1}{4(256)}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(1 / (4 * f), 3), '1M+1A')]))

# PSQ20 中：兩點氣壓一高一低
d, v = 0.50, 340
fmin = v / (2 * d)
Q.append(sq(T, 2,
    r'一個揚聲器發出單一頻率的聲音。X 和 Y 是揚聲器前方同一直線上的兩點，相距 0.50 m。某一刻，X 處的氣壓最高而 Y 處的氣壓最低。空氣中的聲速為 340 %s。' % VS,
    r'A loudspeaker emits sound of a single frequency. X and Y are two points on the same straight line in front of the loudspeaker, 0.50 m apart. At an instant, the pressure at X is highest and the pressure at Y is lowest. The speed of sound in air is 340 %s.' % VS,
    [P(2, 3, r'解釋為何 XY 必定是半個波長的奇數倍。', r'Explain why XY must be an odd number of half wavelengths.',
       r'X 是密部中心，Y 是疏部中心 \quad 1\\ 密部中心與疏部中心相距 $\dfrac{\lambda}{2}$、$\dfrac{3\lambda}{2}$、$\dfrac{5\lambda}{2}$……\quad 1',
       r'X is a compression centre and Y is a rarefaction centre \quad 1\\ A compression centre and a rarefaction centre are $\dfrac{\lambda}{2}$, $\dfrac{3\lambda}{2}$, $\dfrac{5\lambda}{2}$, ... apart \quad 1', '1+1'),
     P(2, 2, r'求這聲音的最低可能頻率。', r'Find the lowest possible frequency of the sound.',
       r'最長波長：$\dfrac{\lambda}{2}=0.50$ m，$\lambda=1.0$ m \quad 1M\\ $f=\dfrac{340}{1.0}=%s$ Hz \quad 1A' % sf(fmin, 3),
       r'Longest wavelength: $\dfrac{\lambda}{2}=0.50$ m, $\lambda=1.0$ m \quad 1M\\ $f=\dfrac{340}{1.0}=%s$ Hz \quad 1A' % sf(fmin, 3), '1M+1A'),
     P(2, 2, r'在 (b) 的頻率下，此刻 X 和 Y 的中點 M 處的氣壓及空氣粒子的位移是怎樣的？', r'At the frequency in (b), what are the pressure and the displacement of the air particle at the midpoint M of XY at this instant?',
       r'氣壓等於正常大氣壓 \quad 1\\ 位移最大（向 X 的方向）\quad 1',
       r'Pressure equal to normal atmospheric pressure \quad 1\\ Displacement maximum (towards X) \quad 1', '1+1')]))

# =====================================================================
# pressure S 13
# =====================================================================
# S1 易
d, v = 0.25, 340
Q.append(s(T, 1, 2, 3,
    r'一列聲波在空氣中傳播，聲速為 340 %s。密部中心與相鄰疏部中心相距 0.25 m。求聲波的頻率。' % VS,
    r'A sound wave travels through air at 340 %s. A compression centre is 0.25 m from the adjacent rarefaction centre. Find the frequency of the sound wave.' % VS,
    r'$\lambda=2\times0.25=0.50$ m \quad 1M\\ $f=\dfrac{340}{0.50}=%s$ Hz \quad 1A' % sf(v / 0.5, 3),
    r'$\lambda=2\times0.25=0.50$ m \quad 1M\\ $f=\dfrac{340}{0.50}=%s$ Hz \quad 1A' % sf(v / 0.5, 3)))

# S2 易
f, v = 850, 340
lam = v / f
Q.append(s(T, 1, 2, 3,
    r'一個揚聲器在空氣中發出頻率為 850 Hz 的聲音，聲速為 340 %s。某一刻，一個密部中心與最接近它而氣壓等於正常大氣壓的位置相距多少？' % VS,
    r'A loudspeaker emits sound of frequency 850 Hz in air, where the speed of sound is 340 %s. At an instant, how far is a compression centre from the nearest position where the pressure equals normal atmospheric pressure?' % VS,
    r'$\lambda=\dfrac{340}{850}=0.40$ m \quad 1M\\ 距離 $=\dfrac{\lambda}{4}=%s$ m \quad 1A' % sf(lam / 4, 2),
    r'$\lambda=\dfrac{340}{850}=0.40$ m \quad 1M\\ Distance $=\dfrac{\lambda}{4}=%s$ m \quad 1A' % sf(lam / 4, 2)))

# S3 中
Tp, v = 1.6e-3, 344
Q.append(s(T, 2, 2, 3,
    r'一個氣壓感應器顯示，空氣中某點的氣壓每 1.6 ms 重複一次相同的變化。空氣中的聲速為 344 %s。求這聲波的波長。' % VS,
    r'A pressure sensor shows that the pressure at a point in the air repeats the same variation every 1.6 ms. The speed of sound in air is 344 %s. Find the wavelength of the sound wave.' % VS,
    r'$T=1.6$ ms，$\lambda=vT=(344)(1.6\times10^{-3})$ \quad 1M\\ $=%s$ m \quad 1A' % sf(v * Tp, 3),
    r'$T=1.6$ ms, $\lambda=vT=(344)(1.6\times10^{-3})$ \quad 1M\\ $=%s$ m \quad 1A' % sf(v * Tp, 3)))

# S4 易
x0, lam = 0.20, 0.64
Q.append(s(T, 1, 2, 3,
    r'一列聲波的波長為 0.64 m。某一刻，在 $x=0.20$ m 處有一個密部中心。在 $x=0$ 至 $x=1.0$ m 之間，寫出這一刻 (a) 疏部中心的位置；(b) 另一個密部中心的位置。',
    r'A sound wave has a wavelength of 0.64 m. At an instant there is a compression centre at $x=0.20$ m. Between $x=0$ and $x=1.0$ m, state at this instant (a) the position of the rarefaction centre; (b) the position of the other compression centre.',
    r'(a) $x=0.20+0.32=%s$ m \quad 1A\\ (b) $x=0.20+0.64=%s$ m \quad 1A' % (sf(x0 + lam / 2, 2), sf(x0 + lam, 2)),
    r'(a) $x=0.20+0.32=%s$ m \quad 1A\\ (b) $x=0.20+0.64=%s$ m \quad 1A' % (sf(x0 + lam / 2, 2), sf(x0 + lam, 2))))

# S5 易
f = 256
Q.append(s(T, 1, 2, 3,
    r'一列頻率為 256 Hz 的聲波在空氣中傳播。一個密部中心剛經過空氣中一點。求下一個疏部中心經過該點所需的時間。',
    r'A sound wave of frequency 256 Hz travels through air. A compression centre has just passed a point in the air. Find the time until the next rarefaction centre passes that point.',
    r'$t=\dfrac{T}{2}=\dfrac{1}{2(256)}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(1 / 512, 3),
    r'$t=\dfrac{T}{2}=\dfrac{1}{2(256)}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(1 / 512, 3)))

# S6 中
dx, dt, lam = 1.36, 4.0e-3, 0.68
v = dx / dt
Q.append(s(T, 2, 3, 4,
    r'一列聲波在管道內的空氣中傳播。一個密部中心在 4.0 ms 內前進了 1.36 m，相鄰兩個密部中心相距 0.68 m。求聲波的頻率。',
    r'A sound wave travels through the air in a pipe. A compression centre advances 1.36 m in 4.0 ms, and adjacent compression centres are 0.68 m apart. Find the frequency of the sound wave.',
    r'$v=\dfrac{1.36}{4.0\times10^{-3}}=%s$ %s \quad 1M\\ $\lambda=0.68$ m，$f=\dfrac{v}{\lambda}$ \quad 1M\\ $=%s$ Hz \quad 1A' % (sf(v, 3), VS, sf(v / lam, 3)),
    r'$v=\dfrac{1.36}{4.0\times10^{-3}}=%s$ %s \quad 1M\\ $\lambda=0.68$ m, $f=\dfrac{v}{\lambda}$ \quad 1M\\ $=%s$ Hz \quad 1A' % (sf(v, 3), VS, sf(v / lam, 3))))

# S7 中
f = 500
Q.append(s(T, 2, 2, 3,
    r'一列頻率為 500 Hz 的聲波在空氣中向右傳播。在 $t=0$，空氣中一點 P 是密部的中心。P 處的空氣粒子最早在甚麼時刻到達向右的最大位移？',
    r'A sound wave of frequency 500 Hz travels to the right through air. At $t=0$, a point P in the air is at a compression centre. At what earliest time does the air particle at P reach its maximum displacement to the right?',
    r'密部中心的粒子以最大速率向右（沿傳播方向）運動，再過 $\dfrac{T}{4}$ 到達向右最大位移 \quad 1M\\ $t=\dfrac{1}{4(500)}=%s$ ms \quad 1A' % sf(1e3 / 2000, 2),
    r'At a compression centre the particle moves right (in the direction of travel) at maximum speed, reaching maximum rightward displacement after $\dfrac{T}{4}$ \quad 1M\\ $t=\dfrac{1}{4(500)}=%s$ ms \quad 1A' % sf(1e3 / 2000, 2)))

# S8 中
d, dt, f = 0.85, 2.5e-3, 800
v = d / dt
Q.append(s(T, 2, 3, 4,
    r'兩個氣壓感應器放在揚聲器前方同一直線上，相距 0.85 m。揚聲器發出 800 Hz 的聲音。一個密部中心經過第一個感應器後 2.5 ms 才經過第二個感應器。求聲波的波長。',
    r'Two pressure sensors are placed 0.85 m apart on the same straight line in front of a loudspeaker emitting sound of 800 Hz. A compression centre passes the second sensor 2.5 ms after passing the first one. Find the wavelength of the sound wave.',
    r'$v=\dfrac{0.85}{2.5\times10^{-3}}$ \quad 1M\\ $=%s$ %s \quad 1A\\ $\lambda=\dfrac{v}{f}=\dfrac{%s}{800}=%s$ m \quad 1A' % (sf(v, 3), VS, sf(v, 3), sf(v / f, 3)),
    r'$v=\dfrac{0.85}{2.5\times10^{-3}}$ \quad 1M\\ $=%s$ %s \quad 1A\\ $\lambda=\dfrac{v}{f}=\dfrac{%s}{800}=%s$ m \quad 1A' % (sf(v, 3), VS, sf(v, 3), sf(v / f, 3))))

# S9 中
v, d = 1480, 0.37
Q.append(s(T, 2, 2, 3,
    r'一列聲波在水中傳播，聲速為 1480 %s。水中密部中心與相鄰疏部中心相距 0.37 m。求聲波的頻率。' % VS,
    r'A sound wave travels in water at 1480 %s. In the water, a compression centre is 0.37 m from the adjacent rarefaction centre. Find the frequency of the sound wave.' % VS,
    r'$\lambda=2(0.37)=0.74$ m \quad 1M\\ $f=\dfrac{1480}{0.74}=%s$ Hz \quad 1A' % sf(v / 0.74, 3),
    r'$\lambda=2(0.37)=0.74$ m \quad 1M\\ $f=\dfrac{1480}{0.74}=%s$ Hz \quad 1A' % sf(v / 0.74, 3)))

# S10 難
xr, xl, v = 0.15, 0.55, 340
lam = 2 * (xl - xr)
xc = (xr + xl) / 2
assert wstate(xc, lam, 2 * PI * (-xr) / lam + PI / 2)['p'] == 'C'
Q.append(s(T, 3, 3, 4,
    r'一列聲波在空氣中傳播。某一刻，在 $x=0.15$ m 處的空氣粒子向右位移最大，而在它右方最接近而向左位移最大的粒子在 $x=0.55$ m。空氣中的聲速為 340 %s。求 (a) 這一刻在 0.15 m 與 0.55 m 之間的密部中心位置；(b) 聲波的頻率。' % VS,
    r'A sound wave travels through air. At an instant, the air particle at $x=0.15$ m has maximum displacement to the right, and the nearest particle to its right with maximum displacement to the left is at $x=0.55$ m. The speed of sound in air is 340 %s. Find (a) the position of the compression centre between 0.15 m and 0.55 m at this instant; (b) the frequency of the sound wave.' % VS,
    r'(a) 兩粒粒子都向中點靠攏，密部中心在 $x=%s$ m \quad 1A\\ (b) $\dfrac{\lambda}{2}=0.55-0.15=0.40$ m，$\lambda=%s$ m \quad 1M\\ $f=\dfrac{340}{%s}=%s$ Hz \quad 1A' % (sf(xc, 2), sf(lam, 2), sf(lam, 2), sf(v / lam, 3)),
    r'(a) Both particles are displaced towards the midpoint, so the compression centre is at $x=%s$ m \quad 1A\\ (b) $\dfrac{\lambda}{2}=0.55-0.15=0.40$ m, $\lambda=%s$ m \quad 1M\\ $f=\dfrac{340}{%s}=%s$ Hz \quad 1A' % (sf(xc, 2), sf(lam, 2), sf(lam, 2), sf(v / lam, 3))))

# S11 難
f = 250
Tp = 1 / f
Q.append(s(T, 3, 3, 4,
    r'一列頻率為 250 Hz 的聲波在空氣中向右傳播。在 $t=0$，空氣中一點 P 的空氣粒子處於向右的最大位移。在 $t=0$ 之後，P 最早在甚麼時刻成為密部的中心？',
    r'A sound wave of frequency 250 Hz travels to the right through air. At $t=0$ the air particle at a point P is at its maximum displacement to the right. After $t=0$, at what earliest time is P at a compression centre?',
    r'$T=\dfrac{1}{250}=4.0$ ms \quad 1M\\ 粒子先向左運動，在 $\dfrac{T}{4}$ 時以最大速率向左（逆傳播方向）經過平衡位置，那時是疏部中心；在 $\dfrac{3T}{4}$ 時以最大速率向右經過平衡位置，才是密部中心 \quad 1M\\ $t=\dfrac{3T}{4}=%s$ ms \quad 1A' % sf(0.75 * Tp * 1e3, 2),
    r'$T=\dfrac{1}{250}=4.0$ ms \quad 1M\\ The particle first moves left; at $\dfrac{T}{4}$ it passes equilibrium moving left (against the direction of travel) at maximum speed, which is a rarefaction centre; at $\dfrac{3T}{4}$ it passes equilibrium moving right at maximum speed, which is a compression centre \quad 1M\\ $t=\dfrac{3T}{4}=%s$ ms \quad 1A' % sf(0.75 * Tp * 1e3, 2)))

# S12 易
f, v = 1700, 340
Q.append(s(T, 1, 2, 3,
    r'一個哨子發出頻率為 1700 Hz 的聲音，在空氣中以 340 %s 傳播。求相鄰兩個疏部中心之間的距離。' % VS,
    r'A whistle emits sound of frequency 1700 Hz, which travels through air at 340 %s. Find the distance between adjacent rarefaction centres.' % VS,
    r'相鄰疏部中心相距一個波長 \quad 1M\\ $\lambda=\dfrac{340}{1700}=%s$ m \quad 1A' % sf(v / f, 2),
    r'Adjacent rarefaction centres are one wavelength apart \quad 1M\\ $\lambda=\dfrac{340}{1700}=%s$ m \quad 1A' % sf(v / f, 2)))

# S13 中
d, f, v = 3.4, 1000, 340
t = d / v
Q.append(s(T, 2, 2, 3,
    r'一個揚聲器發出頻率為 1000 Hz 的聲音，聲速為 340 %s。揚聲器剛發出一個密部，聽者在 3.4 m 外。在這密部到達聽者之前，揚聲器再發出了多少個密部？' % VS,
    r'A loudspeaker emits sound of frequency 1000 Hz; the speed of sound is 340 %s. The loudspeaker has just produced a compression, and a listener is 3.4 m away. How many more compressions does the loudspeaker produce before this compression reaches the listener?' % VS,
    r'$t=\dfrac{3.4}{340}=0.010$ s \quad 1M\\ 每秒發出 1000 個密部：$1000\times0.010=%d$ 個 \quad 1A' % round(f * t),
    r'$t=\dfrac{3.4}{340}=0.010$ s \quad 1M\\ 1000 compressions are produced per second: $1000\times0.010=%d$ \quad 1A' % round(f * t)))


# ---------------- 聲音的本質：圖 ----------------
def phone(L):
    """紙杯電話。"""
    zh = L == 'zh'
    b = PIC
    b += r'\draw[thick,fill=gray!15] (0,-0.45) -- (0.9,-0.25) -- (0.9,0.25) -- (0,0.45) -- cycle;'
    b += r'\draw[thick,fill=gray!15] (8.0,-0.45) -- (7.1,-0.25) -- (7.1,0.25) -- (8.0,0.45) -- cycle;'
    b += r'\draw[thick] (0.9,0) -- (7.1,0);'
    b += r'\node[below,font=\footnotesize] at (0.45,-0.55) {%s};' % ('紙杯 X' if zh else 'paper cup X')
    b += r'\node[below,font=\footnotesize] at (7.55,-0.55) {%s};' % ('紙杯 Y' if zh else 'paper cup Y')
    b += r'\node[above,font=\footnotesize] at (4.0,0.05) {%s};' % ('拉緊的繩' if zh else 'taut string')
    b += dimh_(0.9, 7.1, -1.2, '15 m')
    return b + END


def dimh_(x1, x2, y, lab):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below,inner sep=2pt] {%s};' % (x1, y, x2, y, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.3) (%.3f,%.3f) -- ++(0,0.3);' % (x1, y - 0.15, x2, y - 0.15))


def forkball(L):
    """振動中的音叉輕觸用線懸掛的乒乓球。"""
    zh = L == 'zh'
    b = PIC
    b += r'\draw[thick] (0,0) -- (0,1.0);'
    b += r'\draw[thick] (-0.3,1.0) -- (-0.3,3.2) (0.3,1.0) -- (0.3,3.2) (-0.3,1.0) arc[start angle=180,end angle=360,radius=0.3];'
    b += r'\draw[gray] (-0.45,2.6) -- (-0.45,3.1) (0.45,2.6) -- (0.45,3.1);'
    b += r'\draw[thick] (1.9,4.2) -- (0.78,2.92); \draw[thick,fill=white] (0.6,2.7) circle (0.28);'
    b += r'\draw[thick] (1.4,4.2) -- (2.5,4.2);'
    b += r'\node[left,font=\footnotesize] at (-0.4,1.8) {%s};' % ('音叉' if zh else 'tuning fork')
    b += r'\node[right,font=\footnotesize] at (0.95,2.6) {%s};' % ('乒乓球' if zh else 'table-tennis ball')
    b += r'\node[right,font=\footnotesize] at (1.75,3.55) {%s};' % ('線' if zh else 'thread')
    return b + END


# =====================================================================
# nature 聲音的本質：MC 17
# =====================================================================
T = 'nature'

# NM1 易
Q.append(mc(T, 1,
    r'以下哪一項是所有聲音的來源？',
    r'Which of the following is the source of all sounds?',
    ('振動的物體', 'Vibrating objects'),
    [('發熱的物體', 'Hot objects'), ('帶電的物體', 'Charged objects'), ('發光的物體', 'Objects that emit light')], 'B',
    r'聲音由物體振動產生，例如結他弦、聲帶、揚聲器紙盆的振動。發熱、帶電或發光的物體不一定發出聲音。',
    r'Sound is produced by vibrating objects, e.g. a guitar string, the vocal cords or a loudspeaker cone. Hot, charged or luminous objects do not necessarily produce sound.'))

# NM2 易
Q.append(mc(T, 1,
    r'聲音不能在以下哪一處傳播？',
    r'Sound cannot travel through which of the following?',
    ('真空', 'A vacuum'),
    [('海水', 'Sea water'), ('鋼', 'Steel'), ('二氧化碳氣體', 'Carbon dioxide gas')], 'C',
    r'聲音要靠介質的粒子把振動一個傳一個地傳下去，所以需要介質。固體、液體、氣體都可以傳聲，真空沒有粒子，不能傳聲。',
    r'Sound is passed on by the particles of a medium, so it needs a medium. Solids, liquids and gases can all carry sound; a vacuum has no particles and cannot.'))

# NM3 易
Q.append(mc(T, 1,
    r'以下哪一項正確比較聲音在鋼、水和空氣中的速率？',
    r'Which of the following correctly compares the speed of sound in steel, water and air?',
    ('鋼 $>$ 水 $>$ 空氣', 'steel $>$ water $>$ air'),
    [('空氣 $>$ 水 $>$ 鋼', 'air $>$ water $>$ steel'), ('水 $>$ 鋼 $>$ 空氣', 'water $>$ steel $>$ air'),
     ('三者相同', 'The speeds are the same')], 'D',
    r'一般來說，聲音在固體中最快、液體次之、氣體最慢：鋼約 5000 %s、水約 1500 %s、空氣約 340 %s。' % (VS, VS, VS),
    r'In general sound travels fastest in solids, slower in liquids and slowest in gases: steel about 5000 %s, water about 1500 %s, air about 340 %s.' % (VS, VS, VS)))

# NM4 中
Q.append(mc(T, 2,
    r'一列聲波由空氣進入水中。以下哪一項正確描述聲波的頻率、速率和波長的改變？',
    r'A sound wave passes from air into water. Which of the following correctly describes the changes in its frequency, speed and wavelength?',
    ('頻率不變；速率增加；波長增加', 'Frequency unchanged; speed increases; wavelength increases'),
    [('頻率增加；速率增加；波長不變', 'Frequency increases; speed increases; wavelength unchanged'),
     ('頻率不變；速率減少；波長減少', 'Frequency unchanged; speed decreases; wavelength decreases'),
     ('頻率不變；速率增加；波長減少', 'Frequency unchanged; speed increases; wavelength decreases')], 'B',
    r'頻率由聲源決定，進入另一介質時不變。聲音在水中比在空氣中快；$\lambda=\dfrac{v}{f}$，$f$ 不變而 $v$ 增加，所以波長增加。A：誤以為頻率會變；C：把速率的比較弄反；D：波長與速率的關係弄反。',
    r'The frequency is fixed by the source and does not change in a new medium. Sound is faster in water than in air; with $\lambda=\dfrac{v}{f}$, $f$ unchanged and $v$ larger, the wavelength increases. A: frequency wrongly thought to change; C: speeds compared the wrong way; D: the relation between wavelength and speed reversed.'))

# NM5 中
f, vw, va = 500, 1500, 340
Q.append(mc(T, 2,
    r'潛水員在水中聽到一艘船發出頻率為 500 Hz 的聲音。聲音在水中的速率為 1500 %s。這聲音在水中的波長是多少？' % VS,
    r'A diver in water hears a sound of frequency 500 Hz from a boat. The speed of sound in water is 1500 %s. What is the wavelength of this sound in water?' % VS,
    sf(vw / f, 2) + ' m', [sf(va / f, 2) + ' m', sf(f / vw, 2) + ' m', r'$%s$ m' % sci(vw * f, 2)], 'C',
    r'$\lambda=\dfrac{v}{f}=\dfrac{1500}{500}=3.0$ m。A：用了空氣中的聲速；B：誤用 $\dfrac{f}{v}$；D：誤用 $vf$。',
    r'$\lambda=\dfrac{v}{f}=\dfrac{1500}{500}=3.0$ m. A: speed in air used; B: $\dfrac{f}{v}$ used; D: $vf$ used.'))

# NM6 中：鐘罩實驗判斷
Q.append(mc(T, 2,
    r'下圖顯示一個用橡皮圈懸掛在鐘罩內的電鈴。電鈴持續響鬧，同時用真空泵把鐘罩內的空氣慢慢抽走。以下哪些描述正確？\\ (1) 鈴聲變得愈來愈微弱。\\ (2) 一直都可以看見鈴錘在敲打，表示光可以在真空中傳播。\\ (3) 鈴聲變弱，是因為抽氣後鈴錘的振動變慢了。',
    r'The figure shows an electric bell hung by rubber bands inside a bell jar. The bell keeps ringing while the air in the jar is slowly pumped out by a vacuum pump. Which of the following statements are correct?\\ (1) The sound of the bell becomes fainter and fainter.\\ (2) The hammer can be seen striking all the time, showing that light can travel through a vacuum.\\ (3) The sound becomes fainter because the hammer vibrates more slowly after the air is pumped out.',
    *sts('12', ['13', '23', '123']), 'A',
    r'空氣減少，傳聲的介質減少，聽到的鈴聲變弱，(1) 對。看得見鈴錘，表示光可在（近乎）真空中傳播，(2) 對。鈴錘照常振動，聲音變弱是因為缺少介質傳聲，(3) 錯。',
    r'As the air is removed there is less medium to carry the sound, so the sound becomes fainter: (1) is correct. The hammer can still be seen, so light travels through the (near) vacuum: (2) is correct. The hammer vibrates as before; the sound is fainter because there is little medium to carry it, so (3) is wrong.',
    **figs(belljar)))

# NM7 中：欄杆兩聲
d, vs_, va = 1020, 5100, 340
dt = d / va - d / vs_
Q.append(mc(T, 2,
    r'一名學生用鎚敲打一條長 1020 m 的鋼欄杆的一端。另一名學生把耳朵貼在欄杆另一端，先後聽到兩下敲擊聲。聲音在鋼和空氣中的速率分別為 5100 %s 和 340 %s。兩下聲音相隔多久？' % (VS, VS),
    r'A student strikes one end of a 1020 m long steel railing with a hammer. Another student with an ear against the other end hears two knocks, one after the other. The speeds of sound in steel and in air are 5100 %s and 340 %s respectively. What is the time interval between the two sounds?' % (VS, VS),
    sf(dt, 2) + ' s', [sf(d / va, 2) + ' s', sf(d / va + d / vs_, 2) + ' s', sf(d / vs_, 2) + ' s'], 'D',
    r'經空氣：$t_1=\dfrac{1020}{340}=3.0$ s；經鋼：$t_2=\dfrac{1020}{5100}=0.20$ s。相隔 $3.0-0.20=%s$ s。A 只計空氣；B 把兩個時間相加；C 只計鋼。' % sf(dt, 2),
    r'Through air: $t_1=\dfrac{1020}{340}=3.0$ s; through steel: $t_2=\dfrac{1020}{5100}=0.20$ s. Interval $=3.0-0.20=%s$ s. A: air only; B: the two times added; C: steel only.' % sf(dt, 2)))

# NM8 難：由時間差求距離
dt, vs_, va = 2.5, 5000, 340
d = dt / (1 / va - 1 / vs_)
Q.append(mc(T, 3,
    r'一名工人在一條長鋼管的一端敲了一下。另一名站在鋼管另一端的工人先後聽到兩下聲音，相隔 2.5 s。聲音在鋼和空氣中的速率分別為 5000 %s 和 340 %s。鋼管長多少？' % (VS, VS),
    r'A worker strikes one end of a long steel pipe once. Another worker at the other end hears two sounds, 2.5 s apart. The speeds of sound in steel and in air are 5000 %s and 340 %s respectively. How long is the pipe?' % (VS, VS),
    sf(d, 3) + ' m', [sf(340 * 2.5, 3) + ' m', sf(2.5 * (5000 - 340), 3) + ' m', sf(2.5 / (1 / 340 + 1 / 5000), 3) + ' m'], 'B',
    r'$\dfrac{d}{340}-\dfrac{d}{5000}=2.5$，$d=\dfrac{2.5}{\frac{1}{340}-\frac{1}{5000}}=%s$ m。A：忽略了經鋼傳來的聲音所需的時間；C：誤把速率相減再乘時間；D：把兩個時間相加而不是相減。' % sf(d, 3),
    r'$\dfrac{d}{340}-\dfrac{d}{5000}=2.5$, $d=\dfrac{2.5}{\frac{1}{340}-\frac{1}{5000}}=%s$ m. A: the travel time through steel ignored; C: speeds subtracted and multiplied by the time; D: the two times added instead of subtracted.' % sf(d, 3)))

# NM9 易：縱波
Q.append(mc(T, 1,
    r'聲波在空氣中傳播時，空氣粒子怎樣運動？',
    r'How do the air particles move when a sound wave travels through air?',
    ('在平衡位置附近，沿波的傳播方向來回振動', 'They vibrate back and forth about their equilibrium positions along the direction of travel of the wave'),
    [('在平衡位置附近，垂直於波的傳播方向上下振動', 'They vibrate up and down about their equilibrium positions, perpendicular to the direction of travel'),
     ('隨聲波一起由聲源移到聽者', 'They move with the sound wave from the source to the listener'),
     ('保持靜止，只有能量在傳播', 'They stay at rest and only energy travels')], 'C',
    r'聲波是縱波：粒子在平衡位置附近振動，振動方向與傳播方向平行。A 描述橫波；B：粒子不會隨波前進；D：粒子要振動才能把能量傳下去。',
    r'Sound is a longitudinal wave: particles vibrate about their equilibrium positions, parallel to the direction of travel. A describes a transverse wave; B: particles do not travel with the wave; D: particles must vibrate to pass the energy on.'))

# NM10 中：判斷
Q.append(mc(T, 2,
    r'以下哪些關於聲音的描述正確？\\ (1) 聲音可以在木材中傳播。\\ (2) 聲波把能量由聲源傳到聽者。\\ (3) 聲源附近的空氣粒子會移到聽者的耳朵。',
    r'Which of the following statements about sound are correct?\\ (1) Sound can travel through wood.\\ (2) A sound wave transfers energy from the source to the listener.\\ (3) The air particles near the source move to the ear of the listener.',
    *sts('12', ['2', '13', '123']), 'A',
    r'固體可以傳聲，(1) 對；波傳遞的是能量，(2) 對；空氣粒子只在平衡位置附近振動，不會由聲源移到耳朵，(3) 錯。',
    r'Solids can carry sound, so (1) is correct; waves transfer energy, so (2) is correct; air particles only vibrate about their equilibrium positions and do not move from the source to the ear, so (3) is wrong.'))

# NM11 易：耳貼路軌
Q.append(mc(T, 1,
    r'在電影中，有人把耳朵貼在路軌上，比站着更早聽到遠處駛來的火車。最主要的原因是甚麼？',
    r'In films, a person puts an ear against a railway track and hears a distant train earlier than when standing up. What is the main reason?',
    ('聲音在鋼軌中傳播得比在空氣中快', 'Sound travels faster in the steel rail than in air'),
    [('聲音在鋼軌中的頻率較高', 'Sound has a higher frequency in the steel rail'), ('鋼軌把聲音放大了', 'The rail amplifies the sound'),
     ('空氣會阻擋聲音傳播', 'Air blocks the sound')], 'D',
    r'聲音在固體中的速率比在空氣中大得多，所以經鋼軌傳來的聲音較早到達。A：頻率由聲源決定，不因介質改變；B：鋼軌不會放大聲音；C：空氣可以傳聲，只是較慢。',
    r'Sound travels much faster in solids than in air, so the sound through the rail arrives earlier. A: frequency is set by the source and does not depend on the medium; B: the rail does not amplify sound; C: air carries sound, only more slowly.'))

# NM12 易：音叉與乒乓球
Q.append(mc(T, 1,
    r'一支正在發聲的音叉輕觸一個用線懸掛的乒乓球，乒乓球被彈開。這個實驗主要顯示甚麼？',
    r'A sounding tuning fork lightly touches a table-tennis ball hanging on a thread, and the ball is knocked away. What does this experiment mainly show?',
    ('發聲的物體在振動', 'A sounding object is vibrating'),
    [('聲音需要介質才能傳播', 'Sound needs a medium to travel'), ('聲音在固體中傳播得較快', 'Sound travels faster in solids'),
     ('聲波是縱波', 'Sound waves are longitudinal')], 'B',
    r'音叉臂的振動很細小，肉眼不易看見；乒乓球被彈開，顯示發聲的音叉正在振動。實驗沒有比較不同介質，也沒有顯示粒子振動方向，所以 A、C、D 都不是這實驗顯示的結論。',
    r'The vibration of the prongs is too small to see easily; the ball being knocked away shows that the sounding fork is vibrating. The experiment does not compare media or show the direction of particle vibration, so A, C and D are not shown.',
    **figs(forkball)))

# NM13 中：波長比
vw, va = 1500, 340
Q.append(mc(T, 2,
    r'同一個聲源發出的聲音，分別在空氣和水中傳播。聲音在空氣和水中的速率分別為 340 %s 和 1500 %s。聲音在水中的波長是在空氣中的多少倍？' % (VS, VS),
    r'Sound from the same source travels in air and in water. The speeds of sound in air and in water are 340 %s and 1500 %s respectively. The wavelength in water is how many times that in air?' % (VS, VS),
    sf(vw / va, 3), [sf(va / vw, 3), '1', sf((vw / va) ** 2, 3)], 'C',
    r'頻率相同，$\lambda\propto v$：水中波長是空氣中的 $\dfrac{1500}{340}=%s$ 倍。A：比例倒轉；B：以為波長不變（不變的是頻率）；D：誤把比例平方。' % sf(vw / va, 3),
    r'The frequency is the same, so $\lambda\propto v$: the wavelength in water is $\dfrac{1500}{340}=%s$ times that in air. A: ratio inverted; B: wavelength thought unchanged (it is the frequency that is unchanged); D: ratio wrongly squared.' % sf(vw / va, 3)))

# NM14 中：笛子
Q.append(mc(T, 2,
    r'吹奏笛子時，主要是哪一部分振動而發出聲音？',
    r'When a flute is played, which part mainly vibrates to produce the sound?',
    ('笛管內的空氣柱', 'The air column inside the flute'),
    [('笛子的管身', 'The body of the flute'), ('吹奏者的手指', 'The player’s fingers'), ('吹奏者的聲帶', 'The player’s vocal cords')], 'C',
    r'笛子是管樂器，吹氣令管內的空氣柱振動而發聲。管身振動很小；手指只是按孔改變空氣柱的長度；吹奏時不是用聲帶發聲。',
    r'A flute is a wind instrument: blowing makes the air column inside vibrate and produce sound. The body vibrates very little; the fingers only cover holes to change the length of the air column; the vocal cords are not used.'))

# NM15 難：光與聲比較
Q.append(mc(T, 3,
    r'以下哪些關於光波和聲波的描述正確？\\ (1) 兩者都可以傳遞能量。\\ (2) 兩者都可以在真空中傳播。\\ (3) 光波是橫波，聲波是縱波。',
    r'Which of the following statements about light waves and sound waves are correct?\\ (1) Both can transfer energy.\\ (2) Both can travel through a vacuum.\\ (3) Light waves are transverse while sound waves are longitudinal.',
    *sts('13', ['12', '123', '3']), 'A',
    r'所有波都傳遞能量，(1) 對；聲波需要介質，不能在真空中傳播，(2) 錯；光是電磁波，屬橫波，聲波是縱波，(3) 對。',
    r'All waves transfer energy, so (1) is correct; sound needs a medium and cannot travel through a vacuum, so (2) is wrong; light is an electromagnetic (transverse) wave while sound is longitudinal, so (3) is correct.'))

# NM16 易：雷聲
t, va = 3.0, 340
Q.append(mc(T, 1,
    r'看見閃電後 3.0 s 聽到雷聲。空氣中的聲速為 340 %s，光傳播所需的時間可以忽略。閃電大約在多遠的地方？' % VS,
    r'Thunder is heard 3.0 s after the lightning is seen. The speed of sound in air is 340 %s, and the time taken by light can be ignored. About how far away is the lightning?' % VS,
    sf(va * t, 3) + ' m', [sf(va * t / 2, 3) + ' m', sf(va / t, 3) + ' m', r'$%s$ m' % sci(3e8 * t, 2)], 'D',
    r'$d=vt=(340)(3.0)=%s$ m。A：誤以為聲音要來回（雷聲不是回聲）；B：誤用 $\dfrac{v}{t}$；C：用了光速。' % sf(va * t, 3),
    r'$d=vt=(340)(3.0)=%s$ m. A: wrongly halved as if it were an echo; B: $\dfrac{v}{t}$ used; C: the speed of light used.' % sf(va * t, 3)))

# NM17 難：由水中的波長求空氣中的波長
lw, va, vw = 1.20, 340, 1500
f17 = vw / lw
la = lw * va / vw
assert sf(f17, 3) == '1250' and sf(la, 3) == '0.272'
Q.append(mc(T, 3,
    r'泳池底的一個防水揚聲器發出的聲音，在水中的波長為 1.20 m。部分聲音傳出水面，被池邊的觀眾聽到。聲音在水和空氣中的速率分別為 1500 %s 和 340 %s。這聲音在空氣中的波長是多少？' % (VS, VS),
    r'Sound from a waterproof loudspeaker at the bottom of a swimming pool has a wavelength of 1.20 m in the water. Some of the sound passes out of the water and is heard by spectators beside the pool. The speeds of sound in water and in air are 1500 %s and 340 %s respectively. What is the wavelength of this sound in air?' % (VS, VS),
    sf(la, 3) + ' m', [sf(lw * vw / va, 3) + ' m', '1.20 m', sf(la / 2, 3) + ' m'], 'B',
    r'頻率不變：$f=\dfrac{1500}{1.20}=%s$ Hz。空氣中：$\lambda=\dfrac{340}{%s}=%s$ m。A：把速率比例倒轉；C：以為波長不變；D：計算後誤除以 2。' % (sf(f17, 3), sf(f17, 3), sf(la, 3)),
    r'The frequency is unchanged: $f=\dfrac{1500}{1.20}=%s$ Hz. In air: $\lambda=\dfrac{340}{%s}=%s$ m. A: speed ratio inverted; C: wavelength thought unchanged; D: wrongly divided by 2.' % (sf(f17, 3), sf(f17, 3), sf(la, 3))))

# =====================================================================
# nature SQ 10
# =====================================================================
# NSQ1 易：鐘罩實驗
Q.append(sq(T, 1,
    r'下圖顯示一個用橡皮圈懸掛在鐘罩內的電鈴。電鈴持續響鬧，同時用真空泵把鐘罩內的空氣慢慢抽走。',
    r'The figure shows an electric bell hung by rubber bands inside a bell jar. The bell keeps ringing while the air inside is slowly pumped out by a vacuum pump.',
    [P(1, 1, r'抽氣時，聽到的鈴聲有甚麼變化？', r'How does the sound of the bell heard change as the air is pumped out?',
       r'鈴聲愈來愈微弱 \quad 1', r'It becomes fainter and fainter \quad 1', '1'),
     P(2, 2, r'解釋 (a) 的觀察。', r'Explain the observation in (a).',
       r'聲音要靠介質（空氣）的粒子傳播 \quad 1\\ 鐘罩內的空氣愈來愈少，能把振動傳出的粒子愈來愈少 \quad 1',
       r'Sound needs the particles of a medium (air) to travel \quad 1\\ There is less and less air in the jar, so fewer particles pass on the vibration \quad 1', '1+1'),
     P(1, 2, r'為甚麼電鈴要用橡皮圈懸掛，而不是直接固定在鐘罩上？', r'Why is the bell hung by rubber bands instead of being fixed directly to the jar?',
       r'減少聲音經固體（鐘罩及底座）傳到外面，確保聽到的聲音主要經鐘罩內的空氣傳出 \quad 1',
       r'To reduce sound travelling out through solids (the jar and the base), so the sound heard mainly comes through the air in the jar \quad 1', '1'),
     P(1, 1, r'抽氣後仍然看見鈴錘在敲打。這說明了甚麼？', r'The hammer can still be seen striking after the air is pumped out. What does this show?',
       r'光可以在真空中傳播 \quad 1', r'Light can travel through a vacuum \quad 1', '1')],
    **figs(belljar)))

# NSQ2 中：鋼欄杆
d, vs_, va = 680, 5100, 340
ta, ts = d / va, d / vs_
Q.append(sq(T, 2,
    r'一名學生用鎚敲打一條長 680 m 的鋼欄杆的一端。另一名學生站在欄杆另一端，耳朵貼着欄杆，先後聽到兩下敲擊聲。聲音在鋼和空氣中的速率分別為 5100 %s 和 340 %s。' % (VS, VS),
    r'A student strikes one end of a 680 m long steel railing with a hammer. Another student at the other end, with an ear against the railing, hears two knocks one after the other. The speeds of sound in steel and in air are 5100 %s and 340 %s respectively.' % (VS, VS),
    [P(2, 2, r'解釋為何聽到兩下聲音，並指出哪一下先到。', r'Explain why two sounds are heard, and state which arrives first.',
       r'聲音同時經鋼欄杆及空氣傳到耳朵 \quad 1\\ 聲音在鋼中較快，經欄杆傳來的先到 \quad 1',
       r'The sound travels to the ear both through the steel railing and through the air \quad 1\\ Sound is faster in steel, so the sound through the railing arrives first \quad 1', '1+1'),
     P(2, 2, r'分別求聲音經鋼和經空氣傳到另一端所需的時間。', r'Find the times taken for the sound to reach the other end through the steel and through the air.',
       r'經鋼：$\dfrac{680}{5100}=%s$ s \quad 1A\\ 經空氣：$\dfrac{680}{340}=%s$ s \quad 1A' % (sf(ts, 3), sf(ta, 3)),
       r'Through steel: $\dfrac{680}{5100}=%s$ s \quad 1A\\ Through air: $\dfrac{680}{340}=%s$ s \quad 1A' % (sf(ts, 3), sf(ta, 3)), '1A+1A'),
     P(1, 1, r'兩下聲音相隔多久？', r'What is the time interval between the two sounds?',
       r'$%s-%s=%s$ s \quad 1A' % (sf(ta, 3), sf(ts, 3), sf(ta - ts, 3)), r'$%s-%s=%s$ s \quad 1A' % (sf(ta, 3), sf(ts, 3), sf(ta - ts, 3)), '1A')]))

# NSQ3 中：不同介質中的聲速表
data = [('空氣', 'air', 340), ('水', 'water', 1500), ('木', 'wood', 3800), ('鋼', 'steel', 5100)]
f = 1000
Q.append(sq(T, 2,
    r'下表列出聲音在四種介質中的速率。一個聲源發出頻率為 1000 Hz 的聲音，聲音先後經過這些介質。',
    r'The table lists the speed of sound in four media. A source emits sound of frequency 1000 Hz, which passes through these media in turn.',
    [P(1, 2, r'從表中數據，比較聲音在氣體、液體和固體中的速率。', r'From the table, compare the speed of sound in gases, liquids and solids.',
       r'固體最快，液體次之，氣體最慢 \quad 1', r'Fastest in solids, then liquids, slowest in gases \quad 1', '1'),
     P(2, 2, r'求聲音在水中和在鋼中的波長。', r'Find the wavelength of the sound in water and in steel.',
       r'水：$\dfrac{1500}{1000}=1.5$ m \quad 1A\\ 鋼：$\dfrac{5100}{1000}=5.1$ m \quad 1A',
       r'Water: $\dfrac{1500}{1000}=1.5$ m \quad 1A\\ Steel: $\dfrac{5100}{1000}=5.1$ m \quad 1A', '1A+1A'),
     P(1, 2, r'在 (b) 中，你假設了聲音在各介質中的頻率都是 1000 Hz。為甚麼這假設是合理的？', r'In (b) you assumed that the frequency is 1000 Hz in every medium. Why is this assumption reasonable?',
       r'頻率由聲源決定，聲音進入另一介質時頻率不變 \quad 1', r'The frequency is determined by the source and does not change when sound enters another medium \quad 1', '1'),
     P(1, 2, r'為甚麼聲音不能在真空中傳播？', r'Why can sound not travel through a vacuum?',
       r'真空中沒有粒子可以振動並把振動傳下去 \quad 1', r'There are no particles in a vacuum to vibrate and pass on the vibration \quad 1', '1')],
    fig_zh=table([('介質', [d_[0] for d_ in data]), ('聲速 / m s$^{-1}$', [str(d_[2]) for d_ in data])], hw=2.8, cw=1.5),
    fig_en=table([('medium', [d_[1] for d_ in data]), ('speed / m s$^{-1}$', [str(d_[2]) for d_ in data])], hw=2.8, cw=1.5)))

# NSQ4 中：彈簧上的縱波
Q.append(sq(T, 2,
    r'一名學生在一條長彈簧的一端，沿彈簧方向不斷來回推拉，模擬聲波的傳播。下圖顯示某一刻彈簧的情況，P 和 Q 是彈簧上兩處。',
    r'A student repeatedly pushes and pulls one end of a long spring along its length to model a sound wave. The figure shows the spring at an instant; P and Q are two regions of the spring.',
    [P(2, 2, r'寫出 P 和 Q 兩處的名稱。', r'Name the regions P and Q.',
       r'P：密部 \quad 1\\ Q：疏部 \quad 1', r'P: compression \quad 1\\ Q: rarefaction \quad 1', '1+1'),
     P(1, 1, r'彈簧的線圈沿甚麼方向振動？', r'In what direction do the coils of the spring vibrate?',
       r'沿彈簧（與波的傳播方向平行）來回振動 \quad 1', r'Back and forth along the spring (parallel to the direction of travel) \quad 1', '1'),
     P(2, 2, r'一名同學說：「密部沿彈簧向前移動，所以線圈也隨波移到彈簧的另一端。」這說法是否正確？解釋你的答案。',
       r'A classmate says, "The compressions move along the spring, so the coils also travel with the wave to the other end of the spring." Is this correct? Explain your answer.',
       r'不正確 \quad 1\\ 每個線圈只在其平衡位置附近振動，向前移動的是波形（密部和疏部）及能量 \quad 1',
       r'No \quad 1\\ Each coil only vibrates about its equilibrium position; it is the waveform (compressions and rarefactions) and the energy that travel along \quad 1', '1+1')],
    fig_zh=spring('zh', 25, 12, 1.2, 0.0, labels=[(6, 'P'), (12, 'Q')]),
    fig_en=spring('en', 25, 12, 1.2, 0.0, labels=[(6, 'P'), (12, 'Q')])))

# NSQ5 易：音叉與乒乓球
Q.append(sq(T, 1,
    r'敲擊一支音叉使它發聲，然後把音叉臂輕觸一個用線懸掛的乒乓球，如下圖所示。',
    r'A tuning fork is struck to make it sound, and one prong is then brought to touch lightly a table-tennis ball hanging on a thread, as shown.',
    [P(1, 1, r'描述乒乓球的情況。', r'Describe what happens to the ball.',
       r'乒乓球被彈開（不斷彈跳）\quad 1', r'The ball is knocked away (bounces repeatedly) \quad 1', '1'),
     P(1, 1, r'這個實驗顯示了甚麼？', r'What does this experiment show?',
       r'發聲的物體（音叉）在振動 \quad 1', r'A sounding object (the fork) is vibrating \quad 1', '1'),
     P(1, 1, r'用手握緊音叉臂後，聲音立即停止。解釋原因。', r'The sound stops immediately when the prongs are gripped by hand. Explain why.',
       r'手令音叉臂停止振動，沒有振動便沒有聲音 \quad 1', r'The hand stops the prongs vibrating; with no vibration there is no sound \quad 1', '1'),
     P(2, 3, r'描述音叉發出的聲音怎樣經空氣傳到附近學生的耳朵。', r'Describe how the sound from the fork travels through the air to the ear of a nearby student.',
       r'音叉臂推動旁邊的空氣粒子振動，粒子再推動鄰近的粒子，振動一個傳一個 \quad 1\\ 空氣粒子只在平衡位置附近振動，傳到耳朵的是能量（形成密部和疏部的縱波）\quad 1',
       r'The prongs make the neighbouring air particles vibrate, and these push the next particles, passing on the vibration \quad 1\\ The air particles only vibrate about their equilibrium positions; it is energy (a longitudinal wave of compressions and rarefactions) that reaches the ear \quad 1', '1+1')],
    **figs(forkball)))

# NSQ6 中：月球上的太空人
dEM, c = 3.84e8, 3.0e8
Q.append(sq(T, 2,
    r'兩名太空人在月球表面工作。月球表面幾乎是真空。',
    r'Two astronauts are working on the surface of the Moon, where there is almost a vacuum.',
    [P(1, 2, r'即使兩人相距只有數米，也不能直接聽到對方叫喊。解釋原因。', r'Even when only a few metres apart, they cannot hear each other shout directly. Explain why.',
       r'聲音需要介質傳播，月球表面幾乎沒有空氣 \quad 1', r'Sound needs a medium, and there is almost no air on the Moon’s surface \quad 1', '1'),
     P(1, 2, r'兩人把頭盔互相貼着，便可以聽到對方的聲音。解釋原因。', r'When they press their helmets together, they can hear each other. Explain why.',
       r'聲音可以經頭盔（固體）及頭盔內的空氣傳播 \quad 1', r'Sound can travel through the helmets (solids) and the air inside them \quad 1', '1'),
     P(1, 1, r'他們平時用無線電通訊。為甚麼無線電波可以在月球表面傳播？', r'They normally communicate by radio. Why can radio waves travel on the Moon’s surface?',
       r'無線電波是電磁波，不需要介質，可在真空中傳播 \quad 1', r'Radio waves are electromagnetic waves, which need no medium and can travel through a vacuum \quad 1', '1'),
     P(2, 2, r'月球與地球相距 $3.84\times10^{8}$ m。求無線電信號由月球傳到地球所需的時間。（無線電波的速率為 $3.0\times10^{8}$ %s）' % VS,
       r'The Moon is $3.84\times10^{8}$ m from the Earth. Find the time for a radio signal to travel from the Moon to the Earth. (Speed of radio waves $=3.0\times10^{8}$ %s)' % VS,
       r'$t=\dfrac{3.84\times10^{8}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(dEM / c, 3),
       r'$t=\dfrac{3.84\times10^{8}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(dEM / c, 3), '1M+1A')]))

# NSQ7 難：紙杯電話
L_, vstr, va = 15, 1200, 340
tstr, ta = L_ / vstr, L_ / va
Q.append(sq(T, 3,
    r'兩名學生用一條拉緊的繩連接兩個紙杯，做成「紙杯電話」，兩個紙杯相距 15 m，如下圖所示。一名學生對紙杯 X 說話，另一名學生用紙杯 Y 聽。聲音在這條繩中的速率為 1200 %s，在空氣中為 340 %s。' % (VS, VS),
    r'Two students connect two paper cups with a taut string to make a "string telephone". The cups are 15 m apart, as shown. One student speaks into cup X and the other listens with cup Y. The speed of sound in the string is 1200 %s and in air is 340 %s.' % (VS, VS),
    [P(2, 3, r'描述說話的聲音怎樣由紙杯 X 傳到紙杯 Y。', r'Describe how the sound of the voice travels from cup X to cup Y.',
       r'聲音令杯 X 的杯底振動，杯底帶動繩振動 \quad 1\\ 振動沿繩傳到杯 Y，杯 Y 的杯底振動，推動杯內空氣把聲音傳到耳朵 \quad 1',
       r'The sound makes the base of cup X vibrate, which makes the string vibrate \quad 1\\ The vibration travels along the string to cup Y, whose base vibrates and makes the air inside pass the sound to the ear \quad 1', '1+1'),
     P(1, 2, r'若繩是鬆弛的，便聽不清楚。提出一個原因。', r'If the string is slack, the sound cannot be heard clearly. Suggest a reason.',
       r'鬆弛的繩不能有效地把振動傳下去（振動的能量大多損失）\quad 1', r'A slack string cannot pass on the vibration effectively (most of the vibrational energy is lost) \quad 1', '1'),
     P(2, 3, r'經繩傳來的聲音，比經空氣直接傳來的早多少到達？', r'How much earlier does the sound through the string arrive than the sound travelling directly through the air?',
       r'經繩：$t=\dfrac{15}{1200}=%s$ s；經空氣：$t=\dfrac{15}{340}=%s$ s \quad 1M\\ 早 $%s$ s \quad 1A' % (sf(tstr, 3), sf(ta, 3), sf(ta - tstr, 3)),
       r'Through string: $t=\dfrac{15}{1200}=%s$ s; through air: $t=\dfrac{15}{340}=%s$ s \quad 1M\\ Earlier by $%s$ s \quad 1A' % (sf(tstr, 3), sf(ta, 3), sf(ta - tstr, 3)), '1M+1A')],
    **figs(phone)))

# NSQ8 中：禮炮
t, va, c = 2.6, 340, 3.0e8
d = va * t
assert sf(d, 3) == '884' and sci(d / c, 2) == r'2.9\times10^{-6}'
Q.append(sq(T, 2,
    r'在一個慶典中，遠處山坡上的禮炮發射。一名學生看見炮口的閃光後 2.6 s 才聽到炮聲。空氣中的聲速為 340 %s，光速為 $3.0\times10^{8}$ %s。' % (VS, VS),
    r'At a celebration, a salute gun is fired on a distant hillside. A student hears the bang 2.6 s after seeing the flash from the gun. The speed of sound in air is 340 %s and the speed of light is $3.0\times10^{8}$ %s.' % (VS, VS),
    [P(1, 1, r'為甚麼先看見閃光才聽到炮聲？', r'Why is the flash seen before the bang is heard?',
       r'光速遠大於聲速 \quad 1', r'Light travels much faster than sound \quad 1', '1'),
     P(2, 2, r'估計禮炮與學生的距離。', r'Estimate the distance between the salute gun and the student.',
       r'$d=vt=(340)(2.6)$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d, 3), r'$d=vt=(340)(2.6)$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d, 3), '1M+1A'),
     P(2, 2, r'求光走過這段距離所需的時間，並解釋為何在 (b) 中可以忽略它。', r'Find the time for light to travel this distance, and explain why it can be ignored in (b).',
       r'$t=\dfrac{%s}{3.0\times10^{8}}=%s$ s \quad 1A\\ 這時間遠小於 2.6 s，可以忽略 \quad 1' % (sf(d, 3), sci(d / c, 2)),
       r'$t=\dfrac{%s}{3.0\times10^{8}}=%s$ s \quad 1A\\ This is much smaller than 2.6 s, so it can be ignored \quad 1' % (sf(d, 3), sci(d / c, 2)), '1A+1')]))

# NSQ9 難：水中及空氣中聽到爆炸聲
dt, vw, va = 1.2, 1500, 340
d = dt / (1 / va - 1 / vw)
Q.append(sq(T, 3,
    r'一名泳客浮在湖面，一隻耳朵在水中，另一隻耳朵在空氣中。遠處湖邊的爆石工程發出一下巨響，他先後聽到兩下聲音，相隔 1.2 s。聲音在水和空氣中的速率分別為 1500 %s 和 340 %s。假設聲音經水和經空氣傳來的距離相同。' % (VS, VS),
    r'A swimmer floats on a lake with one ear in the water and the other in the air. A blast at a quarry on the far shore makes a loud bang, and he hears two sounds 1.2 s apart. The speeds of sound in water and in air are 1500 %s and 340 %s respectively. Assume the sound travels the same distance through water and through air.' % (VS, VS),
    [P(1, 2, r'哪一下聲音較早到達？解釋你的答案。', r'Which sound arrives first? Explain your answer.',
       r'經水傳來的聲音先到，因為聲音在水中較快 \quad 1', r'The sound through the water arrives first, because sound is faster in water \quad 1', '1'),
     P(3, 4, r'求爆石地點與泳客的距離。', r'Find the distance between the blast and the swimmer.',
       r'$\dfrac{d}{340}-\dfrac{d}{1500}=1.2$ \quad 1M\\ $d\left(\dfrac{1}{340}-\dfrac{1}{1500}\right)=1.2$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(d, 3),
       r'$\dfrac{d}{340}-\dfrac{d}{1500}=1.2$ \quad 1M\\ $d\left(\dfrac{1}{340}-\dfrac{1}{1500}\right)=1.2$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(d, 3), '1M+1M+1A'),
     P(1, 1, r'兩下聲音的音調是否相同？解釋你的答案。', r'Do the two sounds have the same pitch? Explain your answer.',
       r'相同；頻率由聲源決定，經不同介質傳播時頻率不變 \quad 1', r'Yes; the frequency is set by the source and does not change in different media \quad 1', '1')]))

# NSQ10 中：水中敲石
f, va, vw = 5000, 340, 1500
assert sf(vw / f, 2) == '0.30' and sf(va / f, 2) == '0.068'
Q.append(sq(T, 2,
    r'一名潛水員在水中把兩塊石頭互相敲擊，發出頻率為 5000 Hz 的聲音。部分聲音傳出水面，被附近小艇上的人聽到。聲音在水和空氣中的速率分別為 1500 %s 和 340 %s。' % (VS, VS),
    r'A diver knocks two stones together under water, producing a sound of frequency 5000 Hz. Some of the sound passes out of the water and is heard by a person in a small boat nearby. The speeds of sound in water and in air are 1500 %s and 340 %s respectively.' % (VS, VS),
    [P(2, 2, r'分別求這聲音在水中和在空氣中的波長。', r'Find the wavelength of this sound in water and in air.',
       r'水：$\dfrac{1500}{5000}=%s$ m \quad 1A\\ 空氣：$\dfrac{340}{5000}=%s$ m \quad 1A' % (sf(vw / f, 2), sf(va / f, 2)),
       r'Water: $\dfrac{1500}{5000}=%s$ m \quad 1A\\ Air: $\dfrac{340}{5000}=%s$ m \quad 1A' % (sf(vw / f, 2), sf(va / f, 2)), '1A+1A'),
     P(1, 2, r'小艇上的人聽到的聲音，頻率是多少？解釋你的答案。', r'What is the frequency of the sound heard by the person in the boat? Explain your answer.',
       r'5000 Hz；頻率由聲源決定，由水進入空氣時不變 \quad 1', r'5000 Hz; the frequency is set by the source and does not change when the sound passes from water into air \quad 1', '1'),
     P(2, 2, r'聲音在空氣中傳播時，空氣粒子怎樣運動？', r'How do the air particles move when the sound travels through the air?',
       r'在平衡位置附近來回振動 \quad 1\\ 振動方向與傳播方向平行（縱波），空氣粒子不會隨波前進 \quad 1',
       r'They vibrate back and forth about their equilibrium positions \quad 1\\ parallel to the direction of travel (longitudinal wave); they do not travel with the wave \quad 1', '1+1')]))

# =====================================================================
# nature S 7
# =====================================================================
# NS1 易
f, v = 2000, 5100
Q.append(s(T, 1, 2, 3,
    r'敲打一條鋼軌，產生頻率為 2000 Hz 的聲音在鋼軌中傳播。聲音在鋼中的速率為 5100 %s。求這聲音在鋼軌中的波長。' % VS,
    r'Striking a steel rail produces sound of frequency 2000 Hz in the rail. The speed of sound in steel is 5100 %s. Find the wavelength of this sound in the rail.' % VS,
    r'$\lambda=\dfrac{v}{f}=\dfrac{5100}{2000}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(v / f, 3),
    r'$\lambda=\dfrac{v}{f}=\dfrac{5100}{2000}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(v / f, 3)))

# NS2 中：注滿水的鋼水管，聽到三下聲音
d, vs_, vw_, va = 612, 5100, 1500, 340
t_s, t_w, t_a = d / vs_, d / vw_, d / va
assert sf(t_s, 3) == '0.120' and sf(t_w, 3) == '0.408' and sf(t_a, 3) == '1.80'
assert sf(t_w - t_s, 3) == '0.288' and sf(t_a - t_w, 3) == '1.39'
Q.append(s(T, 2, 3, 4,
    r'一條長 612 m 的鋼水管注滿了水。一名工人敲打水管的一端一下，在另一端的人先後聽到三下聲音，分別經鋼管、經管內的水和經空氣傳來。聲音在鋼、水和空氣中的速率分別為 5100 %s、1500 %s 和 340 %s。求第一下與第二下聲音相隔的時間，以及第二下與第三下聲音相隔的時間。' % (VS, VS, VS),
    r'A steel water pipe 612 m long is filled with water. A worker strikes one end of the pipe once, and a person at the other end hears three sounds, which travel through the steel, through the water in the pipe and through the air. The speeds of sound in steel, water and air are 5100 %s, 1500 %s and 340 %s respectively. Find the time interval between the first and second sounds, and that between the second and third sounds.' % (VS, VS, VS),
    r'經鋼：$\dfrac{612}{5100}=%s$ s；經水：$\dfrac{612}{1500}=%s$ s；經空氣：$\dfrac{612}{340}=%s$ s \quad 1M\\ 第一與第二下相隔 $%s$ s \quad 1A\\ 第二與第三下相隔 $%s$ s \quad 1A' % (sf(t_s, 3), sf(t_w, 3), sf(t_a, 3), sf(t_w - t_s, 3), sf(t_a - t_w, 3)),
    r'Through steel: $\dfrac{612}{5100}=%s$ s; through water: $\dfrac{612}{1500}=%s$ s; through air: $\dfrac{612}{340}=%s$ s \quad 1M\\ Interval between the first and second sounds $=%s$ s \quad 1A\\ Interval between the second and third sounds $=%s$ s \quad 1A' % (sf(t_s, 3), sf(t_w, 3), sf(t_a, 3), sf(t_w - t_s, 3), sf(t_a - t_w, 3))))

# NS3 易
t, va = 2.5, 340
Q.append(s(T, 1, 2, 3,
    r'一名學生看見遠處煙花爆開後 2.5 s 才聽到爆炸聲。空氣中的聲速為 340 %s，光傳播的時間可以忽略。求煙花與學生的距離。' % VS,
    r'A student hears the bang of a firework 2.5 s after seeing it burst in the distance. The speed of sound in air is 340 %s, and the travel time of light can be ignored. Find the distance between the firework and the student.' % VS,
    r'$d=vt=(340)(2.5)$ \quad 1M\\ $=%s$ m \quad 1A' % sf(va * t, 3),
    r'$d=vt=(340)(2.5)$ \quad 1M\\ $=%s$ m \quad 1A' % sf(va * t, 3)))

# NS4 中
L_, t, f = 1.8, 0.36e-3, 2500
v = L_ / t
Q.append(s(T, 2, 3, 4,
    r'一條長 1.8 m 的金屬棒的一端被輕敲，聲音脈衝用了 0.36 ms 傳到另一端。若在棒中傳播頻率為 2500 Hz 的聲音，它的波長是多少？',
    r'One end of a 1.8 m long metal rod is tapped, and the sound pulse takes 0.36 ms to reach the other end. If a sound of frequency 2500 Hz travels in the rod, what is its wavelength?',
    r'$v=\dfrac{1.8}{0.36\times10^{-3}}$ \quad 1M\\ $=%s$ %s \quad 1A\\ $\lambda=\dfrac{%s}{2500}=%s$ m \quad 1A' % (sf(v, 3), VS, sf(v, 3), sf(v / f, 3)),
    r'$v=\dfrac{1.8}{0.36\times10^{-3}}$ \quad 1M\\ $=%s$ %s \quad 1A\\ $\lambda=\dfrac{%s}{2500}=%s$ m \quad 1A' % (sf(v, 3), VS, sf(v, 3), sf(v / f, 3))))

# NS5 中
la, va, vw = 0.85, 340, 1500
f = va / la
Q.append(s(T, 2, 2, 3,
    r'一個聲音在空氣中的波長為 0.85 m。聲音傳入水中。聲音在空氣和水中的速率分別為 340 %s 和 1500 %s。求這聲音在水中的波長。' % (VS, VS),
    r'A sound has a wavelength of 0.85 m in air. The sound passes into water. The speeds of sound in air and in water are 340 %s and 1500 %s respectively. Find the wavelength of this sound in water.' % (VS, VS),
    r'$f=\dfrac{340}{0.85}=%s$ Hz（頻率不變）\quad 1M\\ $\lambda=\dfrac{1500}{%s}=%s$ m \quad 1A' % (sf(f, 3), sf(f, 3), sf(vw / f, 3)),
    r'$f=\dfrac{340}{0.85}=%s$ Hz (frequency unchanged) \quad 1M\\ $\lambda=\dfrac{1500}{%s}=%s$ m \quad 1A' % (sf(f, 3), sf(f, 3), sf(vw / f, 3))))

# NS6 難
dt, vw, va = 1.6, 1480, 340
d = dt / (1 / va - 1 / vw)
Q.append(s(T, 3, 3, 4,
    r'一艘船在海上鳴笛一下。一名潛水員浮在水面，頭部一半在水中，先後聽到經海水和經空氣傳來的笛聲，相隔 1.6 s。聲音在海水和空氣中的速率分別為 1480 %s 和 340 %s。求船與潛水員的距離。' % (VS, VS),
    r'A ship sounds its horn once. A diver floating at the surface, with his head half in the water, hears the horn through the sea water and then through the air, 1.6 s apart. The speeds of sound in sea water and in air are 1480 %s and 340 %s respectively. Find the distance between the ship and the diver.' % (VS, VS),
    r'$\dfrac{d}{340}-\dfrac{d}{1480}=1.6$ \quad 1M+1M\\ $d=%s$ m \quad 1A' % sf(d, 3),
    r'$\dfrac{d}{340}-\dfrac{d}{1480}=1.6$ \quad 1M+1M\\ $d=%s$ m \quad 1A' % sf(d, 3)))

# NS7 難
L_, dt, va = 1200, 3.2, 340
ta = L_ / va
tp = ta - dt
vp = L_ / tp
Q.append(s(T, 3, 3, 4,
    r'在一條長 1.2 km 的金屬管的一端敲一下。在另一端，經金屬管傳來的聲音比經空氣傳來的早 3.2 s 到達。空氣中的聲速為 340 %s。求聲音在這金屬管中的速率。' % VS,
    r'One end of a 1.2 km long metal pipe is struck once. At the other end, the sound through the pipe arrives 3.2 s earlier than the sound through the air. The speed of sound in air is 340 %s. Find the speed of sound in this metal pipe.' % VS,
    r'經空氣：$t=\dfrac{1200}{340}=%s$ s \quad 1M\\ 經金屬管：$t=%s-3.2=%s$ s \quad 1M\\ $v=\dfrac{1200}{%s}=%s$ %s \quad 1A' % (sf(ta, 3), sf(ta, 3), sf(tp, 3), sf(tp, 3), sci(vp, 3), VS),
    r'Through air: $t=\dfrac{1200}{340}=%s$ s \quad 1M\\ Through the pipe: $t=%s-3.2=%s$ s \quad 1M\\ $v=\dfrac{1200}{%s}=%s$ %s \quad 1A' % (sf(ta, 3), sf(ta, 3), sf(tp, 3), sf(tp, 3), sci(vp, 3), VS)))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('pressure', 'MC'): 33, ('pressure', 'SQ'): 20, ('pressure', 'S'): 13,
            ('nature', 'MC'): 17, ('nature', 'SQ'): 10, ('nature', 'S'): 7}
    assert dict(kinds) == want, kinds
    assert len(Q) == 100
    diff = Counter(q['diff'] for q in Q)
    assert 25 <= diff[1] <= 35 and 45 <= diff[2] <= 55 and 15 <= diff[3] <= 25, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 2, ans
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '<br' not in q[k]
    nfig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q['parts'])))
    return diff, ans, nfig


_DIFF, _ANS, _NFIG = _selfcheck()
if __name__ == '__main__':
    from collections import Counter
    print('題數', len(Q), '難度', dict(_DIFF), 'MC 答案', dict(_ANS), 'SQ 有圖', _NFIG,
          '有圖題', sum(1 for q in Q if q.get('fig_zh') or q.get('fig') or any(p.get('fig_zh') for p in q.get('parts', []))))
