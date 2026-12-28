# B6 新題批次 B6-b2：動能（ke）、機械能守恆（cons）
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'ke': {'zh': '動能', 'en': 'Kinetic energy'},
    'cons': {'zh': '機械能守恆', 'en': 'Conservation of mechanical energy'},
}

g = 9.81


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
    if d < 0:
        return '%d' % int(v)
    return '%.*f' % (d, v)


def sci(x, n=3):
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
ARW = r'-{Stealth[length=2.2mm]}'
DARW = r'{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}'


def hatch(x1, x2, y, down=True, step=0.25):
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    x = x1 + 0.05
    d = -0.15 if down else 0.15
    while x < x2:
        s += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x - 0.15, y + d)
        x += step
    return s


def dimv(x, y1, y2, lab, side='right'):
    return (r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (DARW, x, y1, x, y2, side, lab))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (DARW, x1, y, x2, y, pos, lab))


def track(pts, marks, hts=(), extra='', gx=None):
    """光滑軌道。pts：曲線座標；marks：[(索引, 標籤, 位置)]；hts：[(索引, 高度標籤, 量度線 x 偏移)]。"""
    xs = [p[0] for p in pts]
    x0, x1 = (gx or (min(xs) - 0.4, max(xs) + 0.4))
    b = PIC + hatch(x0, x1, 0)
    b += r'\draw[thick] plot[smooth,tension=0.55] coordinates {%s};' % ' '.join('(%.2f,%.2f)' % p for p in pts)
    for i, lab, pos in marks:
        x, y = pts[i]
        b += r'\fill (%.2f,%.2f) circle (1.8pt); \node[%s,inner sep=3pt] at (%.2f,%.2f) {%s};' % (x, y, pos, x, y, lab)
    for hh in hts:
        i, lab, dx = hh[:3]
        x, y = pts[i]
        side = hh[3] if len(hh) > 3 else ('right' if dx >= 0 else 'left')
        b += r'\draw[dashed,gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + dx, y)
        b += dimv(x + dx, 0, y, lab, side)
    return b + extra + END


def pend(theta, L=2.6, labs=('A', 'B'), h=None, ang=None, other=None, peg=None):
    """單擺：擺錘由 A（擺角 theta，在左）擺至最低點 B；other=(角度, 標籤) 在右邊另一點。"""
    t = math.radians(theta)
    ax, ay = -L * math.sin(t), -L * math.cos(t)
    b = PIC + hatch(-1.6, 1.6, 0, down=False)
    b += r'\draw[dashed,gray] (0,0) -- (0,%.3f);' % (-L)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (ax, ay)
    b += r'\filldraw[fill=gray!40] (%.3f,%.3f) circle (0.13); \node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (ax, ay, ax - 0.08, ay, labs[0])
    b += r'\draw[densely dotted] (%.3f,%.3f) circle (0.13); \node[below,inner sep=4pt] at (0,%.3f) {%s};' % (0, -L, -L - 0.08, labs[1])
    if ang:
        b += r'\draw (0,-0.7) arc[start angle=-90,end angle=%.2f,radius=0.7]; \node at (%.3f,%.3f) {%s};' % (
            -90 - theta, -0.95 * math.sin(t / 2), -0.95 * math.cos(t / 2), ang)
    if other:
        oa, ol = other
        o = math.radians(oa)
        ox, oy = L * math.sin(o), -L * math.cos(o)
        b += r'\draw[densely dashed] (0,0) -- (%.3f,%.3f); \draw[densely dotted] (%.3f,%.3f) circle (0.13); \node[above right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (
            ox, oy, ox, oy, ox + 0.08, oy + 0.08, ol)
    if h:
        xr = 1.25 if not other else L * math.sin(math.radians(other[0])) + 0.6
        b += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f) (0.13,%.3f) -- (%.3f,%.3f);' % (ax, ay, xr, ay, -L, xr, -L)
        b += dimv(xr, -L, ay, h)
    if peg:
        b += r'\fill (0,%.3f) circle (2pt); \node[above right,inner sep=2pt] at (0,%.3f) {%s};' % (-peg[0], -peg[0], peg[1])
    return b + END


def incline(theta, w=4.2, lab_s=None, lab_h=None, block=True, top='P', bot='Q'):
    t = math.radians(theta)
    hh = w * math.tan(t)
    b = PIC + hatch(-0.3, w + 0.5, 0)
    b += r'\draw[thick] (0,%.3f) -- (%.3f,0);' % (hh, w)
    b += r'\draw[thick] (0,0) -- (0,%.3f);' % hh
    b += r'\draw (%.3f,0) arc[start angle=180,end angle=%.2f,radius=0.75]; \node[left,inner sep=2pt] at (%.3f,0.18) {$%d^\circ$};' % (
        w - 0.75, 180 - theta, w - 0.8, theta)
    if block:
        b += r'\begin{scope}[shift={(0.35,%.3f)},rotate=%.2f] \filldraw[fill=gray!35,thick] (0,0) rectangle (0.55,0.38); \end{scope}' % (
            hh - 0.35 * math.tan(t), -theta)
    b += r'\node[above left,inner sep=2pt] at (0,%.3f) {%s}; \node[below,inner sep=3pt] at (%.3f,0) {%s};' % (hh, top, w, bot)
    if lab_s:
        b += r'\node[above right,inner sep=1pt] at (%.3f,%.3f) {%s};' % (w * 0.55 + 0.1, hh * 0.45 + 0.15, lab_s)
    if lab_h:
        b += dimv(-0.35, 0, hh, lab_h, 'left')
    return b + END


def pulley(L, lab1, lab2, h=None):
    t = {'zh': ('光滑桌面', '滑輪'), 'en': ('smooth table', 'pulley')}[L]
    b = PIC + r'\fill[gray!15] (0,0) rectangle (4.0,-0.25); \draw[thick] (0,0) -- (4.0,0) -- (4.0,-2.8);'
    b += r'\node[below,inner sep=3pt] at (1.6,-0.25) {%s};' % t[0]
    b += r'\filldraw[fill=gray!35,thick] (1.0,0) rectangle (2.0,0.6); \node at (1.5,0.3) {%s};' % lab1
    b += r'\draw[thick] (4.0,0) -- (4.25,0.3); \draw[thick] (4.25,0.3) circle (0.25); \fill (4.25,0.3) circle (1pt);'
    b += r'\node[above right,inner sep=1pt] at (4.4,0.5) {%s};' % t[1]
    b += r'\draw (2.0,0.55) -- (4.25,0.55);'
    b += r'\draw (4.5,0.3) -- (4.5,-1.2);'
    b += r'\filldraw[fill=gray!35,thick] (4.2,-1.2) rectangle (4.8,-1.8); \node at (4.5,-1.5) {%s};' % lab2
    if h:
        b += r'\draw[dashed,gray] (4.8,-1.8) -- (5.6,-1.8) (4.8,-2.8) -- (5.6,-2.8); \draw[thick] (4.3,-2.8) -- (5.6,-2.8);'
        b += dimv(5.45, -2.8, -1.8, h)
    return b + END


def graph(nx, ny, xstep, ystep, xlab, ylab, lines, u=0.5, xt=1, yt=1, dots=None, extra=''):
    """方格紙線圖。每格 u cm（正方形）；xstep、ystep：每格代表的數值；xt、yt：每隔幾格標刻度。
    lines：[[(x,y),...]]（數據座標）。"""
    X = lambda v: v / xstep * u
    Y = lambda v: v / ystep * u
    W, H = nx * u, ny * u
    b = PIC + r'\draw[gray!45,very thin,step=%.3f] (0,0) grid (%.3f,%.3f);' % (u, W, H)
    b += r'\draw[%s] (0,0) -- (%.3f,0); \draw[%s] (0,0) -- (0,%.3f);' % (ARW, W + 0.5, ARW, H + 0.5)
    b += r'\node[right] at (%.3f,0) {%s}; \node[above] at (0,%.3f) {%s};' % (W + 0.5, xlab, H + 0.5, ylab)
    for i in range(0, nx + 1, xt):
        if i:
            b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%s};' % (i * u, fmtn(i * xstep))
    for j in range(0, ny + 1, yt):
        if j:
            b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (j * u, fmtn(j * ystep))
    b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    for ln in lines:
        b += r'\draw[very thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in ln)
    return b + extra + END


def fmtn(v):
    if abs(v - round(v)) < 1e-9:
        return '%d' % round(v)
    return ('%.2f' % v).rstrip('0')


def table(rows, cw=1.5, hw=2.6, rh=0.62):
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


def car(L, v, d):
    t = {'zh': ('開始制動', '停下'), 'en': ('brakes applied', 'stops')}[L]
    def body(x):
        return (r'\filldraw[fill=gray!25,thick] (%.2f,0.25) -- (%.2f,0.75) -- (%.2f,0.75) -- (%.2f,1.15) -- (%.2f,1.15) -- (%.2f,0.75) -- (%.2f,0.75) -- (%.2f,0.25) -- cycle;'
                % (x, x, x + 0.3, x + 0.55, x + 1.25, x + 1.5, x + 1.8, x + 1.8) +
                r'\filldraw[fill=white,thick] (%.2f,0.25) circle (0.2) (%.2f,0.25) circle (0.2);' % (x + 0.4, x + 1.4))
    b = PIC + hatch(-0.3, 8.8, 0.05) + body(0) + body(6.5)
    b += r'\draw[%s,thick] (1.9,0.7) -- (3.0,0.7) node[right] {%s};' % (ARW, v)
    b += r'\draw[dashed] (1.8,0.05) -- (1.8,1.6) (8.3,0.05) -- (8.3,1.6);'
    b += dimh(1.8, 8.3, 1.45, d, 'above')
    b += r'\node[below,inner sep=4pt] at (0.9,0) {%s}; \node[below,inner sep=4pt] at (7.4,0) {%s};' % t
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('A' * 13 + 'B' * 13 + 'C' * 12 + 'D' * 12)
random.Random(62).shuffle(_LET)
_it = iter(_LET)


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = next(_it)
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    wl = [L for L in 'ABCD' if L != letter]
    why_zh = why_zh.replace('{W1}', wl[0]).replace('{W2}', wl[1]).replace('{W3}', wl[2])
    why_en = why_en.replace('{W1}', wl[0]).replace('{W2}', wl[1]).replace('{W3}', wl[2])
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


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def U(x, unit, n=3):
    return '%s %s' % (sf(x, n), unit)


Q = []
G = r'取 $g=9.81$ m s$^{-2}$。'
GE = r'Take $g=9.81$ m s$^{-2}$.'
NA = r'空氣阻力可略去不計。'
NAE = r'Neglect air resistance.'

# =====================================================================
# ke — MC (17)
# =====================================================================
T = 'ke'

# k1 易
m, v = 0.45, 18
KE = 0.5 * m * v * v
Q.append(mc(T, 1,
    r'一個質量為 0.45 kg 的足球以 18 %s 的速率飛行。足球的動能是多少？' % MS,
    r'A football of mass 0.45 kg flies at a speed of 18 %s. What is the kinetic energy of the football?' % MS,
    U(KE, 'J'), [U(m * v * v, 'J'), U(0.5 * m * v, 'J'), U(m * v, 'J')],
    r'$KE=\frac{1}{2}mv^2=\frac{1}{2}(0.45)(18)^2=%s$ J。{W1}：漏了 $\frac{1}{2}$；{W2}：速率沒有平方；{W3}：計算了 $mv$。' % sf(KE),
    r'$KE=\frac{1}{2}mv^2=\frac{1}{2}(0.45)(18)^2=%s$ J. {W1}: the $\frac{1}{2}$ is missed; {W2}: the speed is not squared; {W3}: $mv$ is calculated.' % sf(KE)))

# k2 易
Q.append(mc(T, 1,
    r'一輛單車的速率增至原來的 3 倍，質量不變。它的動能變為原來的多少倍？',
    r'The speed of a bicycle is increased to 3 times its original value while its mass is unchanged. By what factor does its kinetic energy change?',
    ('9 倍', '9 times'), [('3 倍', '3 times'), ('6 倍', '6 times'), (r'$\sqrt{3}$ 倍', r'$\sqrt{3}$ times')],
    r'$KE\propto v^2$，速率變 3 倍，動能變 $3^2=9$ 倍。誤以為 $KE\propto v$ 會得 3 倍；把 $\frac{1}{2}mv^2$ 中的 2 與 3 相乘會得 6 倍。',
    r'$KE\propto v^2$, so tripling the speed multiplies the KE by $3^2=9$. Taking $KE\propto v$ gives 3 times; multiplying 3 by the power 2 gives 6 times.'))

# k3 易
m, KE = 60, 540
v = math.sqrt(2 * KE / m)
Q.append(mc(T, 1,
    r'一名質量為 60 kg 的跑手的動能是 540 J。他的速率是多少？',
    r'A runner of mass 60 kg has a kinetic energy of 540 J. What is his speed?',
    U(v, MS), [U(math.sqrt(KE / m), MS), U(2 * KE / m, MS), U(KE / m, MS)],
    r'$v=\sqrt{\dfrac{2KE}{m}}=\sqrt{\dfrac{2(540)}{60}}=%s$ %s。{W1}：漏了 2；{W2}：沒有開方；{W3}：漏了 2 又沒有開方。' % (sf(v), MS),
    r'$v=\sqrt{\dfrac{2KE}{m}}=\sqrt{\dfrac{2(540)}{60}}=%s$ %s. {W1}: the factor 2 is missed; {W2}: the square root is not taken; {W3}: both mistakes.' % (sf(v), MS)))

# k4 易
Q.append(mc(T, 1,
    r'下列哪一項與焦耳（J）等同？',
    r'Which of the following is equivalent to the joule (J)?',
    r'kg m$^2$ s$^{-2}$', [r'kg m s$^{-2}$', r'kg m s$^{-1}$', r'kg m$^2$ s$^{-1}$'],
    r'由 $KE=\frac{1}{2}mv^2$，單位為 kg (m s$^{-1}$)$^2$ = kg m$^2$ s$^{-2}$。kg m s$^{-2}$ 是牛頓（力）的單位；kg m s$^{-1}$ 是質量乘速度的單位。',
    r'From $KE=\frac{1}{2}mv^2$, the unit is kg (m s$^{-1}$)$^2$ = kg m$^2$ s$^{-2}$. kg m s$^{-2}$ is the newton (unit of force); kg m s$^{-1}$ is the unit of mass times velocity.'))

# k5 易
Q.append(mc(T, 1,
    r'物體 X 的質量是物體 Y 的一半，而 X 的速率是 Y 的兩倍。X 的動能與 Y 的動能之比 $KE_X:KE_Y$ 是多少？',
    r'Object X has half the mass of object Y, and the speed of X is twice that of Y. What is the ratio of the kinetic energy of X to that of Y, $KE_X:KE_Y$?',
    '2 : 1', ['1 : 1', '4 : 1', '1 : 2'],
    r'$\dfrac{KE_X}{KE_Y}=\dfrac{m_X}{m_Y}\times\left(\dfrac{v_X}{v_Y}\right)^2=\dfrac{1}{2}\times2^2=2$。誤以為 $KE\propto v$ 會得 1 : 1；忽略質量會得 4 : 1。',
    r'$\dfrac{KE_X}{KE_Y}=\dfrac{m_X}{m_Y}\times\left(\dfrac{v_X}{v_Y}\right)^2=\dfrac{1}{2}\times2^2=2$. Taking $KE\propto v$ gives 1 : 1; ignoring the mass gives 4 : 1.'))

# k6 易
m, vk = 1200, 72
v = vk / 3.6
KE = 0.5 * m * v * v
Q.append(mc(T, 1,
    r'一輛質量為 1200 kg 的汽車以 72 km h$^{-1}$ 的速率行駛。汽車的動能是多少？',
    r'A car of mass 1200 kg travels at 72 km h$^{-1}$. What is the kinetic energy of the car?',
    r'$%s$ J' % sci(KE, 2), [r'$%s$ J' % sci(0.5 * m * vk ** 2), r'$%s$ J' % sci(0.5 * m * v, 2), r'$%s$ J' % sci(m * v * v, 2)],
    r'$v=\dfrac{72}{3.6}=20$ %s；$KE=\frac{1}{2}(1200)(20)^2=%s$ J。{W1}：沒有把 km h$^{-1}$ 換成 %s；{W2}：速率沒有平方；{W3}：漏了 $\frac{1}{2}$。' % (MS, sci(KE, 2), MS),
    r'$v=\dfrac{72}{3.6}=20$ %s; $KE=\frac{1}{2}(1200)(20)^2=%s$ J. {W1}: km h$^{-1}$ not converted to %s; {W2}: speed not squared; {W3}: the $\frac{1}{2}$ is missed.' % (MS, sci(KE, 2), MS)))

# k7 中
m, u, v = 0.20, 6.0, 2.0
W = 0.5 * m * (v * v - u * u)
Q.append(mc(T, 2,
    r'一個質量為 0.20 kg 的冰球在粗糙冰面上滑行，速率由 6.0 %s 減至 2.0 %s。在這期間摩擦力對冰球所作的功是多少？' % (MS, MS),
    r'An ice puck of mass 0.20 kg slides on rough ice and its speed decreases from 6.0 %s to 2.0 %s. What is the work done by friction on the puck during this time?' % (MS, MS),
    r'$-%s$ J' % sf(-W), [r'$-%s$ J' % sf(0.5 * m * (u - v) ** 2), r'$-%s$ J' % sf(-2 * W), r'$+%s$ J' % sf(-W)],
    r'功–能定理：摩擦力所作的功 = 動能改變 $=\frac{1}{2}(0.20)(2.0^2-6.0^2)=-%s$ J。{W1}：用了 $\frac{1}{2}m(u-v)^2$；{W2}：漏了 $\frac{1}{2}$；{W3}：摩擦力與運動方向相反，應作負功。' % sf(-W),
    r'Work–energy theorem: work done by friction = change in KE $=\frac{1}{2}(0.20)(2.0^2-6.0^2)=-%s$ J. {W1}: $\frac{1}{2}m(u-v)^2$ used; {W2}: the $\frac{1}{2}$ is missed; {W3}: friction opposes the motion and does negative work.' % sf(-W)))

# k8 中
F, m, d = 15, 3.0, 4.0
v = math.sqrt(2 * F * d / m)
Q.append(mc(T, 2,
    r'一個質量為 3.0 kg 的物體原本靜止在光滑水平面上。一個 15 N 的水平恆力推動它移動 4.0 m。物體的末速率是多少？',
    r'An object of mass 3.0 kg is initially at rest on a smooth horizontal surface. A constant horizontal force of 15 N pushes it through 4.0 m. What is the final speed of the object?',
    U(v, MS), [U(math.sqrt(F * d / m), MS), U(F * d / m, MS), U(math.sqrt(2 * F / m), MS)],
    r'$Fs=\frac{1}{2}mv^2$：$15\times4.0=\frac{1}{2}(3.0)v^2$，$v=%s$ %s。{W1}：漏了 $\frac{1}{2}$；{W2}：漏了 $\frac{1}{2}$ 又沒有開方；{W3}：漏乘距離。' % (sf(v), MS),
    r'$Fs=\frac{1}{2}mv^2$: $15\times4.0=\frac{1}{2}(3.0)v^2$, $v=%s$ %s. {W1}: the $\frac{1}{2}$ is missed; {W2}: the $\frac{1}{2}$ is missed and the square root is not taken; {W3}: distance not multiplied.' % (sf(v), MS)))

# k9 中
d1, v1, v2 = 25, 15, 25
d2 = d1 * (v2 / v1) ** 2
Q.append(mc(T, 2,
    r'一輛汽車以 15 %s 行駛時，制動後要 25 m 才停下。若汽車以 25 %s 行駛，並以相同的制動力制動，它要多少距離才停下？' % (MS, MS),
    r'A car travelling at 15 %s needs 25 m to stop after the brakes are applied. If the car travels at 25 %s and the same braking force is applied, what distance does it need to stop?' % (MS, MS),
    U(d2, 'm'), [U(d1 * v2 / v1, 'm'), U(d1 * v1 / v2, 'm'), U(d1 * (v2 / v1) ** 3, 'm')],
    r'制動力所作的功 = 動能損失：$Fd=\frac{1}{2}mv^2$，$d\propto v^2$。$d=25\times\left(\dfrac{25}{15}\right)^2=%s$ m。{W1}：誤以為 $d\propto v$；{W2}：比例倒轉；{W3}：用了立方。' % sf(d2),
    r'Work done by braking force = loss in KE: $Fd=\frac{1}{2}mv^2$, so $d\propto v^2$. $d=25\times\left(\dfrac{25}{15}\right)^2=%s$ m. {W1}: $d\propto v$ assumed; {W2}: ratio inverted; {W3}: cube used.' % sf(d2)))

# k10 中 KE–v^2 圖
mm = 2.5
Q.append(mc(T, 2,
    r'一名學生量度一架小車在不同速率 $v$ 時的動能 $KE$，並繪畫 $KE$ 對 $v^2$ 的線圖，如下所示。小車的質量是多少？',
    r'A student measures the kinetic energy $KE$ of a trolley at different speeds $v$ and plots a graph of $KE$ against $v^2$, as shown. What is the mass of the trolley?',
    '2.5 kg', ['1.25 kg', '0.80 kg', '0.40 kg'],
    r'$KE=\frac{1}{2}mv^2$，所以斜率 $=\frac{1}{2}m$。斜率 $=\dfrac{50}{40}=1.25$ kg，$m=2\times1.25=2.5$ kg。{W1}：把斜率當作質量；{W2}：用了 $\dfrac{40}{50}$；{W3}：用了 $\dfrac{1}{2.5}$。',
    r'$KE=\frac{1}{2}mv^2$, so slope $=\frac{1}{2}m$. Slope $=\dfrac{50}{40}=1.25$ kg, $m=2\times1.25=2.5$ kg. {W1}: slope taken as the mass; {W2}: $\dfrac{40}{50}$ used; {W3}: $\dfrac{1}{2.5}$ used.',
    fig=graph(8, 10, 5, 5, r'$v^2$ / m$^2$ s$^{-2}$', r'$KE$ / J', [[(0, 0), (40, 50)]], u=0.45, xt=2, yt=2)))

# k11 中
Q.append(mc(T, 2,
    r'物體 A 的質量為 $m$，速率為 $2v$；物體 B 的質量為 $2m$，速率為 $v$。下列哪一項正確？',
    r'Object A has mass $m$ and speed $2v$; object B has mass $2m$ and speed $v$. Which of the following is correct?',
    ('A 的動能是 B 的 2 倍', 'The KE of A is twice that of B'),
    [('A 和 B 的動能相等', 'A and B have equal KE'), ('B 的動能是 A 的 2 倍', 'The KE of B is twice that of A'), ('A 的動能是 B 的 4 倍', 'The KE of A is 4 times that of B')],
    r'$KE_A=\frac{1}{2}m(2v)^2=2mv^2$，$KE_B=\frac{1}{2}(2m)v^2=mv^2$，所以 $KE_A=2KE_B$。誤以為動能與 $m$ 和 $v$ 同樣成正比會得「相等」。',
    r'$KE_A=\frac{1}{2}m(2v)^2=2mv^2$, $KE_B=\frac{1}{2}(2m)v^2=mv^2$, so $KE_A=2KE_B$. Treating KE as proportional to both $m$ and $v$ alike gives "equal".'))

# k12 中
m, KE1 = 0.15, 30
v1 = math.sqrt(2 * KE1 / m)
v2 = math.sqrt(2 * 1.5 * KE1 / m)
Q.append(mc(T, 2,
    r'一個質量為 0.15 kg 的棒球的動能是 30 J。若它的動能增加 50\%，它的新速率是多少？',
    r'A baseball of mass 0.15 kg has a kinetic energy of 30 J. If its kinetic energy increases by 50\%, what is its new speed?',
    U(v2, MS), [U(1.5 * v1, MS), U(1.25 * v1, MS), U(math.sqrt(1.5 * KE1 / m), MS)],
    r'原速率 $v_1=\sqrt{\dfrac{2(30)}{0.15}}=%s$ %s。新動能 45 J：$v_2=\sqrt{\dfrac{2(45)}{0.15}}=%s$ %s（即 $\sqrt{1.5}v_1$）。{W1}：誤以為速率也增加 50\%%；{W2}：速率增加 25\%%；{W3}：漏了 2。' % (sf(v1), MS, sf(v2), MS),
    r'Original speed $v_1=\sqrt{\dfrac{2(30)}{0.15}}=%s$ %s. New KE 45 J: $v_2=\sqrt{\dfrac{2(45)}{0.15}}=%s$ %s (i.e. $\sqrt{1.5}v_1$). {W1}: speed also taken to increase by 50\%%; {W2}: speed increased by 25\%%; {W3}: the factor 2 is missed.' % (sf(v1), MS, sf(v2), MS)))

# k13 中 判斷
Q.append(mc(T, 2,
    r'下列哪些有關動能的敘述正確？\\(1) 物體的動能不可能是負數。\\(2) 一輛汽車以相同速率向北或向南行駛，它的動能不同。\\(3) 一輛汽車以恆定速率駛過彎路時，它的動能保持不變。',
    r'Which of the following statements about kinetic energy are correct?\\(1) The kinetic energy of an object can never be negative.\\(2) A car moving north has a different kinetic energy from the same car moving south at the same speed.\\(3) When a car goes round a bend at a constant speed, its kinetic energy remains unchanged.',
    st('13'), [st('12'), st('23'), st('123')],
    r'(1) $m>0$ 而 $v^2\geq0$，所以動能不會是負數。(2) 錯：動能是純量，只取決於速率，與方向無關。(3) 速率不變，動能不變（雖然速度方向改變）。',
    r'(1) $m>0$ and $v^2\geq0$, so KE is never negative. (2) Wrong: KE is a scalar that depends on speed only, not on direction. (3) The speed is constant, so KE is constant (although the direction of velocity changes).'))

# k14 中
F, f, d, m = 14, 5.0, 6.0, 2.5
v = math.sqrt(2 * (F - f) * d / m)
Q.append(mc(T, 2,
    r'一個質量為 2.5 kg 的箱子原本靜止在粗糙水平地面上。一個 14 N 的水平拉力使它移動 6.0 m，期間箱子受到 5.0 N 的恆定摩擦力。箱子的末速率是多少？',
    r'A box of mass 2.5 kg is initially at rest on a rough horizontal floor. A horizontal pull of 14 N moves it through 6.0 m, and a constant friction of 5.0 N acts on the box. What is the final speed of the box?',
    U(v, MS), [U(math.sqrt(2 * F * d / m), MS), U(math.sqrt(2 * (F + f) * d / m), MS), U(math.sqrt((F - f) * d / m), MS)],
    r'合力所作的功 = 動能改變：$(14-5.0)(6.0)=\frac{1}{2}(2.5)v^2$，$v=%s$ %s。{W1}：忽略摩擦力；{W2}：把摩擦力加在拉力上；{W3}：漏了 $\frac{1}{2}$。' % (sf(v), MS),
    r'Work done by net force = change in KE: $(14-5.0)(6.0)=\frac{1}{2}(2.5)v^2$, $v=%s$ %s. {W1}: friction ignored; {W2}: friction added to the pull; {W3}: the $\frac{1}{2}$ is missed.' % (sf(v), MS)))

# k15 難 子彈穿木板
v0, v1 = 400, 300
n = v0 ** 2 / (v0 ** 2 - v1 ** 2)
assert 2 < n < 3
Q.append(mc(T, 3,
    r'一顆子彈以 400 %s 的速率射穿一塊木板後，速率減至 300 %s。假設子彈在每塊相同的木板中受到相同的恆定阻力。若把多塊這樣的木板緊貼排列，子彈會在第幾塊木板內停下？' % (MS, MS),
    r'A bullet travelling at 400 %s passes through a wooden plank and its speed drops to 300 %s. Assume the bullet experiences the same constant resistive force in each identical plank. If many such planks are placed one right behind another, in which plank will the bullet stop?' % (MS, MS),
    ('第 3 塊', 'the 3rd plank'), [('第 2 塊', 'the 2nd plank'), ('第 4 塊', 'the 4th plank'), ('第 5 塊', 'the 5th plank')],
    r'每塊木板令子彈損失相同的動能，與 $v_0^2-v_1^2=400^2-300^2=70\,000$ 成正比；總動能與 $400^2=160\,000$ 成正比。$\dfrac{160\,000}{70\,000}=%s$，所以子彈穿過 2 塊後在第 3 塊內停下。選「第 4 塊」是誤以為每塊減少相同速率（100 %s）。' % (sf(n), MS),
    r'Each plank removes the same KE, proportional to $v_0^2-v_1^2=400^2-300^2=70\,000$; the total KE is proportional to $400^2=160\,000$. $\dfrac{160\,000}{70\,000}=%s$, so the bullet passes through 2 planks and stops in the 3rd. "The 4th plank" comes from assuming each plank removes the same speed (100 %s).' % (sf(n), MS)))

# k16 難 v-t 圖
m = 800
KE3 = 0.5 * m * 6 ** 2
Q.append(mc(T, 3,
    r'一輛質量為 800 kg 的汽車由靜止開始沿直路加速，其速度–時間線圖如下所示。在首 3.0 s 內，作用於汽車的合力所作的功是多少？',
    r'A car of mass 800 kg accelerates from rest along a straight road. Its velocity–time graph is shown. What is the work done by the net force on the car in the first 3.0 s?',
    r'$%s$ J' % sci(KE3), [r'$%s$ J' % sci(0.5 * m * 144), r'$%s$ J' % sci(0.25 * m * 144), r'$%s$ J' % sci(0.5 * m * 3 ** 2)],
    r'由線圖，$t=3.0$ s 時 $v=6.0$ %s。功 = 動能改變 $=\frac{1}{2}(800)(6.0)^2=%s$ J。{W1}：用了 6.0 s 時的速率 12 %s；{W2}：以為動能隨時間均勻增加，取一半；{W3}：把時間 3.0 當作速率。' % (MS, sci(KE3), MS),
    r'From the graph, $v=6.0$ %s at $t=3.0$ s. Work = change in KE $=\frac{1}{2}(800)(6.0)^2=%s$ J. {W1}: speed at 6.0 s (12 %s) used; {W2}: KE assumed to increase uniformly with time, so half taken; {W3}: the time 3.0 taken as the speed.' % (MS, sci(KE3), MS),
    fig=graph(6, 6, 1, 2, r'$t$ / s', r'$v$ / m s$^{-1}$', [[(0, 0), (6, 12)]], u=0.6)))

# k17 難
r = (36 - 16) / (16 - 4)
Q.append(mc(T, 3,
    r'一架小車的速率由 2.0 %s 增至 4.0 %s，所需的功為 $W_1$；再由 4.0 %s 增至 6.0 %s，所需的功為 $W_2$。$\dfrac{W_2}{W_1}$ 是多少？' % (MS, MS, MS, MS),
    r'The work needed to increase the speed of a trolley from 2.0 %s to 4.0 %s is $W_1$, and from 4.0 %s to 6.0 %s is $W_2$. What is $\dfrac{W_2}{W_1}$?' % (MS, MS, MS, MS),
    sf(r), ['1.00', '2.25', '3.00'],
    r'$W\propto v_2^2-v_1^2$：$\dfrac{W_2}{W_1}=\dfrac{6^2-4^2}{4^2-2^2}=\dfrac{20}{12}=%s$。1.00：誤以為速率增加相同所需的功也相同；2.25：用了 $(6/4)^2$；3.00：用了 $\dfrac{36}{12}$。' % sf(r),
    r'$W\propto v_2^2-v_1^2$: $\dfrac{W_2}{W_1}=\dfrac{6^2-4^2}{4^2-2^2}=\dfrac{20}{12}=%s$. 1.00: equal increases in speed wrongly assumed to need equal work; 2.25: $(6/4)^2$ used; 3.00: $\dfrac{36}{12}$ used.' % sf(r)))

# =====================================================================
# cons — MC (33)
# =====================================================================
T = 'cons'

# c1 易
h = 7.2
v = math.sqrt(2 * g * h)
Q.append(mc(T, 1,
    r'一個花盆由 7.2 m 高的窗台由靜止落下。%s花盆到達地面前一刻的速率是多少？%s' % (NA, G),
    r'A flower pot falls from rest from a window ledge 7.2 m high. %s What is the speed of the pot just before it reaches the ground? %s' % (NAE, GE),
    U(v, MS), [U(2 * g * h, MS), U(math.sqrt(g * h), MS), U(g * h, MS)],
    r'$mgh=\frac{1}{2}mv^2$，$v=\sqrt{2gh}=\sqrt{2(9.81)(7.2)}=%s$ %s。{W1}：沒有開方；{W2}：漏了 2；{W3}：漏了 2 又沒有開方。' % (sf(v), MS),
    r'$mgh=\frac{1}{2}mv^2$, $v=\sqrt{2gh}=\sqrt{2(9.81)(7.2)}=%s$ %s. {W1}: square root not taken; {W2}: the 2 is missed; {W3}: both mistakes.' % (sf(v), MS)))

# c2 易 單擺 概念
Q.append(mc(T, 1,
    r'一個單擺的擺錘在 A 點由靜止釋放，擺過最低點 B。%s下列哪一項描述擺錘在 B 點的能量？' % NA,
    r'The bob of a simple pendulum is released from rest at A and swings through its lowest point B. %s Which of the following describes the energy of the bob at B?' % NAE,
    ('動能最大，重力勢能最小', 'maximum KE, minimum gravitational PE'),
    [('動能最小，重力勢能最大', 'minimum KE, maximum gravitational PE'), ('動能和重力勢能都最大', 'both KE and gravitational PE are maximum'),
     ('動能為零，機械能最小', 'zero KE, minimum mechanical energy')],
    r'B 點最低，重力勢能最小；機械能守恆，所以失去的重力勢能全部變成動能，B 點動能最大。機械能在各點相同。',
    r'B is the lowest point, so the gravitational PE is minimum; mechanical energy is conserved, so the PE lost becomes KE and the KE is maximum at B. The mechanical energy is the same at all points.',
    fig=pend(35, ang=None)))

# c3 易 過山車
hP, hQ = 30, 12
v = math.sqrt(2 * g * (hP - hQ))
Q.append(mc(T, 1,
    r'一架過山車由 P 點由靜止開始沿光滑路軌滑下，如下圖所示（不按比例）。%s過山車到達 Q 點時的速率是多少？%s' % (NA, G),
    r'A roller-coaster car starts from rest at P and moves along a smooth track, as shown (not to scale). %s What is the speed of the car at Q? %s' % (NAE, GE),
    U(v, MS), [U(math.sqrt(2 * g * hP), MS), U(math.sqrt(2 * g * hQ), MS), U(math.sqrt(g * (hP - hQ)), MS)],
    r'高度下降 $30-12=18$ m：$v=\sqrt{2(9.81)(18)}=%s$ %s。{W1}：用了 P 的高度 30 m；{W2}：用了 Q 的高度 12 m；{W3}：漏了 2。' % (sf(v), MS),
    r'The drop in height is $30-12=18$ m: $v=\sqrt{2(9.81)(18)}=%s$ %s. {W1}: the height of P (30 m) used; {W2}: the height of Q (12 m) used; {W3}: the 2 is missed.' % (sf(v), MS),
    fig=track([(0, 3.0), (1.2, 2.2), (2.4, 0.5), (3.6, 1.0), (4.6, 1.2), (5.6, 0.6), (6.6, 0.3)],
              [(0, 'P', 'above'), (4, 'Q', 'above')], [(0, '30 m', -0.5), (4, '12 m', 0.0)])))

# c4 易
u = 14
H = u * u / (2 * g)
Q.append(mc(T, 1,
    r'一個球以 14 %s 的速率垂直向上拋出。%s球上升的最大高度是多少？%s' % (MS, NA, G),
    r'A ball is thrown vertically upwards at 14 %s. %s What is the maximum height reached by the ball? %s' % (MS, NAE, GE),
    U(H, 'm'), [U(u * u / g, 'm'), U(u / g, 'm'), U(u / (2 * g), 'm')],
    r'$\frac{1}{2}mu^2=mgH$，$H=\dfrac{u^2}{2g}=\dfrac{14^2}{2(9.81)}=%s$ m。{W1}：漏了 2；{W2}、{W3}：速率沒有平方。' % sf(H),
    r'$\frac{1}{2}mu^2=mgH$, $H=\dfrac{u^2}{2g}=\dfrac{14^2}{2(9.81)}=%s$ m. {W1}: the 2 is missed; {W2}, {W3}: speed not squared.' % sf(H)))

# c5 易 判斷
Q.append(mc(T, 1,
    r'質量為 1.0 kg 的木塊 X 和質量為 3.0 kg 的木塊 Y，分別在兩個光滑斜面的頂部由靜止滑下。兩斜面頂部的高度相同，但 Y 的斜面較陡。%s下列哪些敘述正確？\\(1) X 和 Y 到達斜面底部時的速率相同。\\(2) X 和 Y 到達斜面底部時的動能相同。\\(3) 因為 Y 的斜面較陡，Y 到達底部時的速率較大。' % NA,
    r'Block X of mass 1.0 kg and block Y of mass 3.0 kg slide from rest from the tops of two smooth inclines. The tops of the two inclines are at the same height, but the incline for Y is steeper. %s Which of the following statements are correct?\\(1) X and Y reach the bottom with the same speed.\\(2) X and Y reach the bottom with the same kinetic energy.\\(3) Y reaches the bottom with a greater speed because its incline is steeper.' % NAE,
    st('1'), [st('2'), st('12'), st('13')],
    r'$v=\sqrt{2gh}$ 只取決於垂直高度，與質量及斜面傾角無關，所以 (1) 正確、(3) 錯。動能 $=mgh$，Y 的質量較大，動能較大，(2) 錯。',
    r'$v=\sqrt{2gh}$ depends only on the vertical height, not on mass or the angle of the incline, so (1) is correct and (3) is wrong. KE $=mgh$, and Y has a larger mass, so it has more KE: (2) is wrong.'))

# c6 易
Q.append(mc(T, 1,
    r'一名跳水員由跳台躍下，落向水面。%s在下落期間，下列哪一項描述跳水員的能量轉換？' % NA,
    r'A diver jumps off a platform and falls towards the water. %s Which of the following describes the energy conversion of the diver during the fall?' % NAE,
    ('重力勢能轉換為動能，總機械能不變', 'gravitational PE is converted into KE; total mechanical energy is unchanged'),
    [('動能轉換為重力勢能，總機械能不變', 'KE is converted into gravitational PE; total mechanical energy is unchanged'),
     ('重力勢能轉換為動能，總機械能增加', 'gravitational PE is converted into KE; total mechanical energy increases'),
     ('重力勢能和動能都增加', 'both gravitational PE and KE increase')],
    r'下落時高度減少，重力勢能減少；速率增加，動能增加。沒有空氣阻力，減少的重力勢能等於增加的動能，總機械能守恆。',
    r'As the diver falls, height decreases so gravitational PE decreases; speed increases so KE increases. With no air resistance, the PE lost equals the KE gained and the total mechanical energy is conserved.'))

# c8 易
Q.append(mc(T, 1,
    r'一個球由地面上 12 m 高處由靜止落下。%s以地面為參考水平，球在離地面多高時的動能等於它的重力勢能？' % NA,
    r'A ball is dropped from rest from a height of 12 m above the ground. %s Taking the ground as the reference level, at what height above the ground is the kinetic energy of the ball equal to its gravitational potential energy?' % NAE,
    '6.0 m', ['3.0 m', '4.0 m', '8.0 m'],
    r'總機械能 $=mg(12)$。$KE=PE$ 時，$PE=\frac{1}{2}mg(12)=mg(6.0)$，所以 $h=6.0$ m。3.0 m 和 4.0 m 分別是 $KE=3PE$ 和 $KE=2PE$ 的高度；8.0 m 是 $PE=2KE$ 的高度。',
    r'Total ME $=mg(12)$. When $KE=PE$, $PE=\frac{1}{2}mg(12)=mg(6.0)$, so $h=6.0$ m. 3.0 m and 4.0 m are the heights where $KE=3PE$ and $KE=2PE$; 8.0 m is where $PE=2KE$.'))

# c9 易 單擺 h
h = 0.25
v = math.sqrt(2 * g * h)
Q.append(mc(T, 1,
    r'一個單擺的擺錘被拉至比最低點 B 高 0.25 m 的 A 點，然後由靜止釋放，如下圖所示。%s擺錘通過 B 點時的速率是多少？%s' % (NA, G),
    r'The bob of a simple pendulum is pulled to point A, 0.25 m above its lowest point B, and released from rest, as shown. %s What is the speed of the bob as it passes B? %s' % (NAE, GE),
    U(v, MS), [U(2 * g * h, MS), U(math.sqrt(g * h), MS), U(math.sqrt(g * h / 2), MS)],
    r'$v=\sqrt{2gh}=\sqrt{2(9.81)(0.25)}=%s$ %s。{W1}：沒有開方；{W2}：漏了 2；{W3}：把 $\frac{1}{2}$ 放錯位置。' % (sf(v), MS),
    r'$v=\sqrt{2gh}=\sqrt{2(9.81)(0.25)}=%s$ %s. {W1}: square root not taken; {W2}: the 2 is missed; {W3}: the $\frac{1}{2}$ put in the wrong place.' % (sf(v), MS),
    fig=pend(40, h='0.25 m')))

# c10 易
Q.append(mc(T, 1,
    r'一名滑雪者由靜止開始沿一條光滑雪坡滑下，垂直下降 $h$ 時的速率為 $v$。若他由另一條光滑雪坡的頂部由靜止滑下，垂直下降 $4h$，他的速率是多少？%s' % NA,
    r'A skier starts from rest and slides down a smooth slope. His speed is $v$ after a vertical drop of $h$. If he slides from rest from the top of another smooth slope with a vertical drop of $4h$, what is his speed? %s' % NAE,
    r'$2v$', [r'$\sqrt{2}v$', r'$4v$', r'$16v$'],
    r'$v=\sqrt{2gh}\propto\sqrt{h}$：高度變 4 倍，速率變 $\sqrt{4}=2$ 倍。{W2}：誤以為 $v\propto h$；{W3}：誤以為 $v\propto h^2$。',
    r'$v=\sqrt{2gh}\propto\sqrt{h}$: 4 times the height gives $\sqrt{4}=2$ times the speed. {W2}: $v\propto h$ assumed; {W3}: $v\propto h^2$ assumed.'))

# c7 中
m, u, h = 2.0, 3.0, 4.0
KE = 0.5 * m * u * u + m * g * h
Q.append(mc(T, 2,
    r'一個質量為 2.0 kg 的球在 4.0 m 高處以 3.0 %s 的速率被垂直向下拋出。%s球到達地面前一刻的動能是多少？%s' % (MS, NA, G),
    r'A ball of mass 2.0 kg is thrown vertically downwards at 3.0 %s from a height of 4.0 m. %s What is the kinetic energy of the ball just before it reaches the ground? %s' % (MS, NAE, GE),
    U(KE, 'J'), [U(m * g * h, 'J'), U(m * g * h - 0.5 * m * u * u, 'J'), U(m * u * u + m * g * h, 'J')],
    r'$KE=\frac{1}{2}mu^2+mgh=\frac{1}{2}(2.0)(3.0)^2+(2.0)(9.81)(4.0)=9.0+78.48=%s$ J。{W1}：漏了初動能；{W2}：把初動能減去；{W3}：初動能漏了 $\frac{1}{2}$。' % sf(KE),
    r'$KE=\frac{1}{2}mu^2+mgh=\frac{1}{2}(2.0)(3.0)^2+(2.0)(9.81)(4.0)=9.0+78.48=%s$ J. {W1}: initial KE omitted; {W2}: initial KE subtracted; {W3}: the $\frac{1}{2}$ in the initial KE missed.' % sf(KE)))

# c11 中
u, hA, hB = 5.0, 20, 8.0
v = math.sqrt(u * u + 2 * g * (hA - hB))
Q.append(mc(T, 2,
    r'一架過山車以 5.0 %s 的速率通過光滑路軌上的 A 點，A 點離地面 20 m。B 點離地面 8.0 m，如下圖所示（不按比例）。%s過山車到達 B 點時的速率是多少？%s' % (MS, NA, G),
    r'A roller-coaster car passes point A on a smooth track at 5.0 %s. A is 20 m above the ground and B is 8.0 m above the ground, as shown (not to scale). %s What is the speed of the car at B? %s' % (MS, NAE, GE),
    U(v, MS), [U(math.sqrt(2 * g * (hA - hB)), MS), U(u + math.sqrt(2 * g * (hA - hB)), MS), U(math.sqrt(u * u + 2 * g * hA), MS)],
    r'$\frac{1}{2}mv_B^2=\frac{1}{2}mv_A^2+mg(h_A-h_B)$：$v_B=\sqrt{5.0^2+2(9.81)(12)}=%s$ %s。{W1}：漏了初速率；{W2}：把速率直接相加；{W3}：用了 A 的全高 20 m。' % (sf(v), MS),
    r'$\frac{1}{2}mv_B^2=\frac{1}{2}mv_A^2+mg(h_A-h_B)$: $v_B=\sqrt{5.0^2+2(9.81)(12)}=%s$ %s. {W1}: initial speed ignored; {W2}: speeds added directly; {W3}: the full height of A (20 m) used.' % (sf(v), MS),
    fig=track([(0, 2.4), (1.0, 2.6), (2.2, 1.6), (3.4, 0.4), (4.6, 0.9), (5.6, 1.0), (6.6, 0.5)],
              [(1, 'A', 'above'), (5, 'B', 'above')], [(1, '20 m', -1.3), (5, '8.0 m', 1.3)], gx=(-1.9, 7.4))))

# c12 中
m, KE0, h = 0.50, 40, 5.0
KE = KE0 - m * g * h
Q.append(mc(T, 2,
    r'一個質量為 0.50 kg 的球由地面以 40 J 的動能垂直向上拋出。%s當球在地面上 5.0 m 高處時，它的動能是多少？%s' % (NA, G),
    r'A ball of mass 0.50 kg is thrown vertically upwards from the ground with a kinetic energy of 40 J. %s What is its kinetic energy when it is 5.0 m above the ground? %s' % (NAE, GE),
    U(KE, 'J'), [U(m * g * h, 'J'), U(KE0 + m * g * h, 'J'), U(KE0 - m * h, 'J')],
    r'$KE=40-mgh=40-(0.50)(9.81)(5.0)=40-24.5=%s$ J。{W1}：這是該處的重力勢能；{W2}：把重力勢能加上；{W3}：漏了 $g$。' % sf(KE),
    r'$KE=40-mgh=40-(0.50)(9.81)(5.0)=40-24.5=%s$ J. {W1}: this is the gravitational PE there; {W2}: PE added; {W3}: $g$ omitted.' % sf(KE)))

# c13 中 單擺角度
Lp, th = 1.2, 40
h = Lp * (1 - math.cos(math.radians(th)))
v = math.sqrt(2 * g * h)
vw1 = math.sqrt(2 * g * Lp * math.cos(math.radians(th)))
vw2 = math.sqrt(2 * g * Lp * (1 - math.sin(math.radians(th))))
vw3 = math.sqrt(2 * g * Lp)
Q.append(mc(T, 2,
    r'一個單擺的擺線長 1.2 m。擺錘被拉至擺線與鉛垂線成 $40^\circ$ 的 A 點，然後由靜止釋放，如下圖所示。%s擺錘通過最低點 B 時的速率是多少？%s' % (NA, G),
    r'A simple pendulum has a string of length 1.2 m. The bob is pulled to A, where the string makes $40^\circ$ with the vertical, and released from rest, as shown. %s What is the speed of the bob as it passes the lowest point B? %s' % (NAE, GE),
    U(v, MS), [U(vw1, MS), U(vw2, MS), U(vw3, MS)],
    r'下降高度 $h=L(1-\cos40^\circ)=1.2(1-\cos40^\circ)=%s$ m；$v=\sqrt{2gh}=%s$ %s。{W1}：用了 $h=L\cos40^\circ$；{W2}：用了 $h=L(1-\sin40^\circ)$；{W3}：用了 $h=L$。' % (sf(h), sf(v), MS),
    r'Drop in height $h=L(1-\cos40^\circ)=1.2(1-\cos40^\circ)=%s$ m; $v=\sqrt{2gh}=%s$ %s. {W1}: $h=L\cos40^\circ$ used; {W2}: $h=L(1-\sin40^\circ)$ used; {W3}: $h=L$ used.' % (sf(h), sf(v), MS),
    fig=pend(40, ang=r'$40^\circ$')))

# c14 中
h0, h1 = 0.50, 0.18
v = math.sqrt(2 * g * (h0 - h1))
Q.append(mc(T, 2,
    r'一個單擺的擺錘在比最低點高 0.50 m 的位置由靜止釋放。%s當擺錘在比最低點高 0.18 m 的位置時，它的速率是多少？%s' % (NA, G),
    r'The bob of a simple pendulum is released from rest at a position 0.50 m above its lowest point. %s What is the speed of the bob when it is 0.18 m above the lowest point? %s' % (NAE, GE),
    U(v, MS), [U(math.sqrt(2 * g * h0), MS), U(math.sqrt(2 * g * h1), MS), U(math.sqrt(2 * g * (h0 + h1)), MS)],
    r'下降高度 $=0.50-0.18=0.32$ m；$v=\sqrt{2(9.81)(0.32)}=%s$ %s。{W1}：用了 0.50 m（這是最低點的速率）；{W2}：用了 0.18 m；{W3}：把兩個高度相加。' % (sf(v), MS),
    r'Drop in height $=0.50-0.18=0.32$ m; $v=\sqrt{2(9.81)(0.32)}=%s$ %s. {W1}: 0.50 m used (speed at the lowest point); {W2}: 0.18 m used; {W3}: the two heights added.' % (sf(v), MS)))

# c15 中 線圖形狀
Q.append(mc(T, 2,
    r'一塊石頭由高處由靜止落下。%s下列哪一項最能描述石頭的動能 $KE$ 對它下落距離 $d$ 的線圖？' % NA,
    r'A stone is dropped from rest from a high place. %s Which of the following best describes the graph of the kinetic energy $KE$ of the stone against the distance $d$ it has fallen?' % NAE,
    ('一條穿過原點的直線，斜率等於石頭的重量', 'a straight line through the origin with slope equal to the weight of the stone'),
    [('一條穿過原點、向上彎的曲線（拋物線）', 'a curve through the origin bending upwards (a parabola)'),
     ('一條穿過原點的直線，斜率等於石頭的質量', 'a straight line through the origin with slope equal to the mass of the stone'),
     ('一條水平直線', 'a horizontal straight line')],
    r'失去的重力勢能等於得到的動能：$KE=mgd$，所以 $KE$ 與 $d$ 成正比，斜率 $=mg$（重量）。$KE$ 對時間 $t$ 的線圖才是拋物線；水平直線是總機械能的線圖。',
    r'PE lost equals KE gained: $KE=mgd$, so $KE$ is directly proportional to $d$ with slope $mg$ (the weight). The graph of $KE$ against time $t$ is a parabola; a horizontal line is the graph of total mechanical energy.'))

# c16 中 斜面
th, Ls = 30, 3.0
h = Ls * math.sin(math.radians(th))
v = math.sqrt(2 * g * h)
Q.append(mc(T, 2,
    r'一個木塊由光滑斜面頂部 P 由靜止滑下。斜面與水平成 $30^\circ$，PQ 沿斜面長 3.0 m，如下圖所示。%s木塊到達斜面底部 Q 時的速率是多少？%s' % (NA, G),
    r'A block slides from rest from the top P of a smooth incline. The incline makes $30^\circ$ with the horizontal and PQ is 3.0 m along the incline, as shown. %s What is the speed of the block when it reaches the bottom Q? %s' % (NAE, GE),
    U(v, MS), [U(math.sqrt(2 * g * Ls), MS), U(math.sqrt(2 * g * Ls * math.cos(math.radians(th))), MS), U(math.sqrt(g * h), MS)],
    r'垂直高度 $h=3.0\sin30^\circ=1.5$ m；$v=\sqrt{2(9.81)(1.5)}=%s$ %s。{W1}：把斜面長度當作高度；{W2}：用了 $\cos30^\circ$；{W3}：漏了 2。' % (sf(v), MS),
    r'Vertical height $h=3.0\sin30^\circ=1.5$ m; $v=\sqrt{2(9.81)(1.5)}=%s$ %s. {W1}: length of incline taken as the height; {W2}: $\cos30^\circ$ used; {W3}: the 2 is missed.' % (sf(v), MS),
    fig=incline(30, lab_s='3.0 m')))

# c17 中
u, h = 8.0, 1.5
v = math.sqrt(u * u + 2 * g * h)
Q.append(mc(T, 2,
    r'一名學生在地面上 1.5 m 高處把一個球以 8.0 %s 的速率垂直向上拋出。%s球落回地面前一刻的速率是多少？%s' % (MS, NA, G),
    r'A student throws a ball vertically upwards at 8.0 %s from a height of 1.5 m above the ground. %s What is the speed of the ball just before it hits the ground? %s' % (MS, NAE, GE),
    U(v, MS), [U(u, MS), U(math.sqrt(2 * g * h), MS), U(u + math.sqrt(2 * g * h), MS)],
    r'以拋出點與地面比較，機械能守恆：$\frac{1}{2}v^2=\frac{1}{2}(8.0)^2+(9.81)(1.5)$，$v=%s$ %s。向上的路程不影響結果，因為球回到拋出點時速率仍是 8.0 %s。{W1}：忽略 1.5 m 的高度；{W2}：漏了初速率；{W3}：把速率直接相加。' % (sf(v), MS, MS),
    r'Comparing the launch point with the ground: $\frac{1}{2}v^2=\frac{1}{2}(8.0)^2+(9.81)(1.5)$, $v=%s$ %s. The upward trip does not matter since the ball returns to the launch point at 8.0 %s. {W1}: the 1.5 m height ignored; {W2}: initial speed ignored; {W3}: speeds added directly.' % (sf(v), MS, MS)))

# c19 中 U 形滑道
h0, h1 = 3.2, 1.4
v = math.sqrt(2 * g * (h0 - h1))
Q.append(mc(T, 2,
    r'一名滑板手由 U 形滑道一邊的頂部 X 由靜止滑下，滑道光滑。X 在滑道最低點以上 3.2 m，另一邊的 Y 點在最低點以上 1.4 m，如下圖所示。%s滑板手到達 Y 點時的速率是多少？%s' % (NA, G),
    r'A skateboarder starts from rest at the top X of one side of a smooth U-shaped ramp. X is 3.2 m above the lowest point of the ramp and point Y on the other side is 1.4 m above the lowest point, as shown. %s What is the speed of the skateboarder at Y? %s' % (NAE, GE),
    U(v, MS), [U(math.sqrt(2 * g * h0), MS), U(math.sqrt(2 * g * h1), MS), U(math.sqrt(2 * g * (h0 + h1)), MS)],
    r'下降高度 $=3.2-1.4=1.8$ m；$v=\sqrt{2(9.81)(1.8)}=%s$ %s。{W1}：用了 3.2 m（這是最低點的速率）；{W2}：用了 1.4 m；{W3}：把兩個高度相加。' % (sf(v), MS),
    r'Drop in height $=3.2-1.4=1.8$ m; $v=\sqrt{2(9.81)(1.8)}=%s$ %s. {W1}: 3.2 m used (speed at the lowest point); {W2}: 1.4 m used; {W3}: the two heights added.' % (sf(v), MS),
    fig=track([(0, 2.6), (0.35, 1.5), (1.0, 0.45), (2.0, 0.0), (3.0, 0.45), (3.4, 0.9), (3.95, 2.6)],
              [(0, 'X', 'above right'), (5, 'Y', 'right')], [(0, '3.2 m', -0.6), (5, '1.4 m', 1.3)], gx=(-0.9, 5.5))))

# c20 中 判斷
Q.append(mc(T, 2,
    r'一個單擺來回擺動。%s下列哪些敘述正確？\\(1) 擺錘在各位置的機械能相同。\\(2) 擺錘在最低點的動能等於它由釋放點下降至最低點所失去的重力勢能。\\(3) 若換上較重的擺錘並在同一位置釋放，擺錘在另一邊會升得較高。' % NA,
    r'A simple pendulum swings to and fro. %s Which of the following statements are correct?\\(1) The mechanical energy of the bob is the same at all positions.\\(2) The KE of the bob at the lowest point equals the gravitational PE it loses in falling from the release point to the lowest point.\\(3) If a heavier bob is released from the same position, it rises higher on the other side.' % NAE,
    st('12'), [st('1'), st('13'), st('123')],
    r'(1)、(2) 由機械能守恆可得。(3) 錯：擺錘會升回與釋放點相同的高度，$mgh$ 兩邊的 $m$ 互相抵消，與質量無關。',
    r'(1) and (2) follow from the conservation of mechanical energy. (3) Wrong: the bob rises back to the same height as the release point; $m$ cancels on both sides, so it is independent of mass.'))

# c21 中 水滑梯
h0, h1 = 4.5, 0.5
v = math.sqrt(2 * g * (h0 - h1))
Q.append(mc(T, 2,
    r'一條光滑的水滑梯頂部在水面上 4.5 m，底部出口在水面上 0.5 m。一名小童由頂部由靜止滑下。%s小童離開出口時的速率是多少？%s' % (NA, G),
    r'The top of a smooth water slide is 4.5 m above the water surface and its exit at the bottom is 0.5 m above the water surface. A child slides from rest from the top. %s What is the speed of the child on leaving the exit? %s' % (NAE, GE),
    U(v, MS), [U(math.sqrt(2 * g * h0), MS), U(math.sqrt(2 * g * h1), MS), U(math.sqrt(g * (h0 - h1)), MS)],
    r'下降高度 $=4.5-0.5=4.0$ m；$v=\sqrt{2(9.81)(4.0)}=%s$ %s（與小童的質量無關）。{W1}：用了 4.5 m；{W2}：用了 0.5 m；{W3}：漏了 2。' % (sf(v), MS),
    r'Drop in height $=4.5-0.5=4.0$ m; $v=\sqrt{2(9.81)(4.0)}=%s$ %s (independent of the mass of the child). {W1}: 4.5 m used; {W2}: 0.5 m used; {W3}: the 2 is missed.' % (sf(v), MS)))

# c22 中
Q.append(mc(T, 2,
    r'球 A 由高度 $h$ 由靜止落下，球 B 由高度 $2h$ 由靜止落下。%s兩球到達地面時的速率之比 $v_B:v_A$ 是多少？' % NA,
    r'Ball A is dropped from rest from a height $h$ and ball B from a height $2h$. %s What is the ratio of their speeds on reaching the ground, $v_B:v_A$?' % NAE,
    r'$\sqrt{2}:1$', ['2 : 1', '4 : 1', r'$1:\sqrt{2}$'],
    r'$v=\sqrt{2gh}\propto\sqrt{h}$，所以 $v_B:v_A=\sqrt{2h}:\sqrt{h}=\sqrt{2}:1$。2 : 1：誤以為 $v\propto h$；4 : 1：誤以為 $v\propto h^2$；$1:\sqrt{2}$：比例倒轉。',
    r'$v=\sqrt{2gh}\propto\sqrt{h}$, so $v_B:v_A=\sqrt{2h}:\sqrt{h}=\sqrt{2}:1$. 2 : 1: $v\propto h$ assumed; 4 : 1: $v\propto h^2$ assumed; $1:\sqrt{2}$: ratio inverted.'))

# c23 中
v = 9.0
h = v * v / (2 * g)
Q.append(mc(T, 2,
    r'一架玩具車由一條光滑彎曲路軌上某點由靜止釋放，到達路軌底部時的速率為 9.0 %s。%s釋放點比路軌底部高多少？%s' % (MS, NA, G),
    r'A toy car is released from rest at a point on a smooth curved track and reaches the bottom of the track at 9.0 %s. %s How high is the release point above the bottom of the track? %s' % (MS, NAE, GE),
    U(h, 'm'), [U(v * v / g, 'm'), U(v / g, 'm'), U(v / (2 * g), 'm')],
    r'$h=\dfrac{v^2}{2g}=\dfrac{9.0^2}{2(9.81)}=%s$ m。{W1}：漏了 2；{W2}、{W3}：速率沒有平方。' % sf(h),
    r'$h=\dfrac{v^2}{2g}=\dfrac{9.0^2}{2(9.81)}=%s$ m. {W1}: the 2 is missed; {W2}, {W3}: speed not squared.' % sf(h)))

# c24 中
Q.append(mc(T, 2,
    r'一名學生站在大廈天台上，把三個相同的球以相同的速率分別向上、水平及向下拋出。%s比較三個球到達地面前一刻的速率，下列哪一項正確？' % NA,
    r'A student standing on the roof of a building throws three identical balls at the same speed, one upwards, one horizontally and one downwards. %s Which of the following is correct about the speeds of the balls just before they reach the ground?' % NAE,
    ('三個球的速率相同', 'The three balls have the same speed'),
    [('向上拋出的球速率最大', 'The ball thrown upwards has the greatest speed'), ('向下拋出的球速率最大', 'The ball thrown downwards has the greatest speed'),
     ('水平拋出的球速率最小', 'The ball thrown horizontally has the smallest speed')],
    r'三個球的初動能相同、下降的高度也相同，由機械能守恆，到達地面時的動能相同，所以速率相同（只是方向及所需時間不同）。動能是純量，與拋出方向無關。',
    r'The three balls have the same initial KE and fall through the same height. By conservation of mechanical energy, they reach the ground with the same KE, hence the same speed (only their directions and times differ). KE is a scalar and does not depend on the direction of throw.'))

# c25 中 判斷 過山車
Q.append(mc(T, 2,
    r'一架過山車在光滑路軌上的 P 點由靜止開始移動。P、Q、R、S 各點離地面的高度如下圖所示（不按比例）。%s下列哪些敘述正確？\\(1) 過山車在 R 點的速率小於在 Q 點的速率。\\(2) 過山車在 S 點的動能等於 $mg(25-4.0)$，其中 $m$ 是過山車的質量。\\(3) 路軌末端若有一個 26 m 高的山頂，過山車可以越過它。' % NA,
    r'A roller-coaster car starts from rest at point P on a smooth track. The heights of P, Q, R and S above the ground are shown (not to scale). %s Which of the following statements are correct?\\(1) The speed of the car at R is smaller than at Q.\\(2) The KE of the car at S equals $mg(25-4.0)$, where $m$ is the mass of the car.\\(3) If there were a hilltop 26 m high at the end of the track, the car could pass over it.' % NAE,
    st('12'), [st('2'), st('13'), st('123')],
    r'(1) R 比 Q 高，重力勢能較大，所以動能及速率較小。(2) 由 P 至 S 下降 21 m，$KE=mg(21)$。(3) 錯：由靜止開始，最高只能回到 25 m 高（P 的高度），不能越過 26 m 的山頂。',
    r'(1) R is higher than Q, so the PE is larger and the KE and speed are smaller. (2) From P to S the drop is 21 m, so $KE=mg(21)$. (3) Wrong: starting from rest, the car can only reach 25 m (the height of P), so it cannot pass a 26 m hilltop.',
    fig=track([(0, 2.5), (1.1, 1.8), (2.0, 1.0), (2.8, 1.25), (3.6, 1.8), (4.6, 0.95), (5.5, 0.4), (6.4, 0.6)],
              [(0, 'P', 'above'), (2, 'Q', 'above'), (4, 'R', 'above'), (6, 'S', 'above')],
              [(0, '25 m', -0.6), (2, '10 m', 0.0), (4, '18 m', 0.0), (6, '4.0 m', 0.0)])))

# c26 中
Q.append(mc(T, 2,
    r'一個球由高度 $H$ 由靜止落下。%s以地面為參考水平，當球下落了 $\dfrac{H}{4}$ 時，它的動能與重力勢能之比 $KE:PE$ 是多少？' % NA,
    r'A ball is dropped from rest from a height $H$. %s Taking the ground as the reference level, what is the ratio of its KE to its gravitational PE, $KE:PE$, when it has fallen through $\dfrac{H}{4}$?' % NAE,
    '1 : 3', ['1 : 4', '3 : 1', '1 : 2'],
    r'下落 $\frac{H}{4}$ 時，$KE=mg\frac{H}{4}$；此時高度為 $\frac{3H}{4}$，$PE=mg\frac{3H}{4}$。所以 $KE:PE=1:3$。1 : 4 是 $KE$ 與總機械能之比；3 : 1 是比例倒轉。',
    r'After falling $\frac{H}{4}$, $KE=mg\frac{H}{4}$; the height is then $\frac{3H}{4}$ so $PE=mg\frac{3H}{4}$. Hence $KE:PE=1:3$. 1 : 4 is the ratio of KE to total ME; 3 : 1 is the inverted ratio.'))

# c27 中 釘子
Q.append(mc(T, 2,
    r'一個單擺的擺錘在 A 點由靜止釋放。擺錘擺過最低點後，擺線碰到懸點正下方的一枚小釘 N，擺錘之後以 N 為中心繼續擺動，如下圖所示。%s擺錘在右邊能升到的最高位置與 A 點比較，下列哪一項正確？' % NA,
    r'The bob of a simple pendulum is released from rest at A. After the bob passes the lowest point, the string catches a small nail N directly below the point of suspension, and the bob continues to swing about N, as shown. %s Which of the following is correct about the highest position reached by the bob on the right compared with A?' % NAE,
    ('與 A 點等高', 'It is at the same height as A'),
    [('比 A 點高，因為擺動半徑較小', 'It is higher than A because the radius of swing is smaller'),
     ('比 A 點低，因為擺線碰到釘子時損失能量', 'It is lower than A because energy is lost when the string hits the nail'),
     ('取決於釘子的位置', 'It depends on the position of the nail')],
    r'釘子只改變擺錘運動的路徑，擺線的張力與運動方向垂直，不作功。機械能守恆，擺錘的動能全部變回重力勢能時，高度與 A 點相同，與釘子的位置無關。',
    r'The nail only changes the path of the bob; the tension in the string is perpendicular to the motion and does no work. With mechanical energy conserved, when all the KE has turned back into PE the bob is at the same height as A, whatever the position of the nail.',
    fig=pend(45, labs=('A', 'B'), peg=(1.3, 'N'))))

# c18 難
u = 12
h = 3 * u * u / (8 * g)
Q.append(mc(T, 3,
    r'一個球以 12 %s 的速率垂直向上拋出。%s球在拋出點以上多高時，它的速率是拋出速率的一半？%s' % (MS, NA, G),
    r'A ball is thrown vertically upwards at 12 %s. %s At what height above the point of projection is its speed half of the speed of projection? %s' % (MS, NAE, GE),
    U(h, 'm'), [U(u * u / (8 * g), 'm'), U(u * u / (4 * g), 'm'), U(u * u / (2 * g), 'm')],
    r'$\frac{1}{2}mu^2=\frac{1}{2}m\left(\frac{u}{2}\right)^2+mgh$，$h=\dfrac{3u^2}{8g}=\dfrac{3(12)^2}{8(9.81)}=%s$ m。{W1}：把 $\frac{1}{2}m(\frac{u}{2})^2$ 當作失去的動能；{W2}：誤以為在最大高度的一半處速率減半；{W3}：這是最大高度。' % sf(h),
    r'$\frac{1}{2}mu^2=\frac{1}{2}m\left(\frac{u}{2}\right)^2+mgh$, $h=\dfrac{3u^2}{8g}=\dfrac{3(12)^2}{8(9.81)}=%s$ m. {W1}: $\frac{1}{2}m(\frac{u}{2})^2$ taken as the KE lost; {W2}: speed wrongly assumed to be halved at half the maximum height; {W3}: this is the maximum height.' % sf(h)))

# c28 難
hB, vB = 15, 6.0
hA = hB + vB * vB / (2 * g)
Q.append(mc(T, 3,
    r'一架過山車在光滑路軌上的 A 點由靜止開始移動，之後越過離地面 15 m 高的山頂 B，如下圖所示（不按比例）。若要過山車通過 B 時的速率為 6.0 %s，A 點離地面的高度應是多少？%s%s' % (MS, NA, G),
    r'A roller-coaster car starts from rest at point A on a smooth track and then passes over a hilltop B, 15 m above the ground, as shown (not to scale). If the car is to pass B at 6.0 %s, what should be the height of A above the ground? %s %s' % (MS, NAE, GE),
    U(hA, 'm'), [U(hB + vB * vB / g, 'm'), U(hB + vB / (2 * g), 'm'), U(vB * vB / (2 * g), 'm')],
    r'$mgh_A=mgh_B+\frac{1}{2}mv_B^2$：$h_A=15+\dfrac{6.0^2}{2(9.81)}=15+1.83=%s$ m。{W1}：漏了 2；{W2}：速率沒有平方；{W3}：漏了 B 的高度。' % sf(hA),
    r'$mgh_A=mgh_B+\frac{1}{2}mv_B^2$: $h_A=15+\dfrac{6.0^2}{2(9.81)}=15+1.83=%s$ m. {W1}: the 2 is missed; {W2}: speed not squared; {W3}: the height of B omitted.' % sf(hA),
    fig=track([(0, 2.6), (0.9, 2.1), (1.9, 0.5), (2.9, 1.1), (3.6, 2.0), (4.3, 1.1), (5.3, 0.3)],
              [(0, 'A', 'above'), (4, 'B', 'above')], [(0, '?', -0.5), (4, '15 m', 1.9)], gx=(-1.0, 6.6))))

# c29 難 滑輪
m1, m2, h = 2.0, 1.0, 0.80
v = math.sqrt(2 * m2 * g * h / (m1 + m2))
Q.append(mc(T, 3,
    r'質量為 2.0 kg 的木塊 X 放在光滑水平桌面上，以輕繩跨過光滑滑輪與質量為 1.0 kg 的懸掛物體 Y 相連，如下圖所示。系統由靜止釋放，Y 下降了 0.80 m（未碰到地面）。%s此時 Y 的速率是多少？%s' % (NA, G),
    r'Block X of mass 2.0 kg rests on a smooth horizontal table. It is connected by a light string over a smooth pulley to a hanging object Y of mass 1.0 kg, as shown. The system is released from rest and Y falls through 0.80 m (without reaching the ground). %s What is the speed of Y at this moment? %s' % (NAE, GE),
    U(v, MS), [U(math.sqrt(2 * g * h), MS), U(math.sqrt(2 * m2 * g * h / m1), MS), U(math.sqrt(m2 * g * h / (m1 + m2)), MS)],
    r'Y 失去的重力勢能變成 X 和 Y 的動能（兩者速率相同）：$m_Ygh=\frac{1}{2}(m_X+m_Y)v^2$，$v=\sqrt{\dfrac{2(1.0)(9.81)(0.80)}{3.0}}=%s$ %s。{W1}：以為 Y 自由下落；{W2}：只計 X 的動能；{W3}：漏了 2。' % (sf(v), MS),
    r'The PE lost by Y becomes the KE of both X and Y (same speed): $m_Ygh=\frac{1}{2}(m_X+m_Y)v^2$, $v=\sqrt{\dfrac{2(1.0)(9.81)(0.80)}{3.0}}=%s$ %s. {W1}: Y assumed to fall freely; {W2}: only the KE of X counted; {W3}: the 2 is missed.' % (sf(v), MS),
    **figs(pulley, 'X', 'Y')))

# c30 難 弧形軌道接斜面
h0, th = 2.5, 25
d = h0 / math.sin(math.radians(th))
Q.append(mc(T, 3,
    r'一個小球由光滑彎曲路軌上離水平面 2.5 m 高的 P 點由靜止釋放，滾過水平部分後衝上一個與水平成 $25^\circ$ 的光滑斜面，如下圖所示。%s小球沿斜面向上滑行多遠才停下？' % NA,
    r'A small ball is released from rest at P, 2.5 m above the horizontal section of a smooth curved track. It passes along the horizontal section and then moves up a smooth incline at $25^\circ$ to the horizontal, as shown. %s How far up along the incline does the ball travel before stopping?' % NAE,
    U(d, 'm'), [U(h0 / math.cos(math.radians(th)), 'm'), U(h0 * math.sin(math.radians(th)), 'm'), '2.5 m'],
    r'小球在斜面上升至與 P 等高（2.5 m），沿斜面的距離 $s=\dfrac{2.5}{\sin25^\circ}=%s$ m。{W1}：用了 $\cos25^\circ$；{W2}：用 $\sin25^\circ$ 相乘；{W3}：把垂直高度當作沿斜面的距離。' % sf(d),
    r'The ball rises on the incline to the same height as P (2.5 m). The distance along the incline is $s=\dfrac{2.5}{\sin25^\circ}=%s$ m. {W1}: $\cos25^\circ$ used; {W2}: multiplied by $\sin25^\circ$; {W3}: vertical height taken as the distance along the incline.' % sf(d),
    fig=(PIC + hatch(-0.3, 7.4, 0) +
         r'\draw[thick] plot[smooth,tension=0.6] coordinates {(0,2.2) (0.5,1.0) (1.3,0.25) (2.3,0)} -- (4.2,0) -- (6.9,1.26);' +
         r'\fill (0,2.2) circle (1.8pt); \node[above,inner sep=3pt] at (0,2.2) {P};' +
         r'\draw[dashed,gray] (0,2.2) -- (-0.6,2.2);' + dimv(-0.55, 0, 2.2, '2.5 m', 'left') +
         r'\draw (5.0,0) arc[start angle=0,end angle=25,radius=0.8]; \node[right,inner sep=2pt] at (5.05,0.2) {$25^\circ$};' + END)))

# c31 難 單擺兩角
Lp = 0.90
dh = Lp * (math.cos(math.radians(30)) - math.cos(math.radians(60)))
v = math.sqrt(2 * g * dh)
Q.append(mc(T, 3,
    r'一個單擺的擺線長 0.90 m。擺錘在擺線與鉛垂線成 $60^\circ$ 時由靜止釋放。%s當擺線與鉛垂線成 $30^\circ$ 時，擺錘的速率是多少？%s' % (NA, G),
    r'A simple pendulum has a string of length 0.90 m. The bob is released from rest when the string makes $60^\circ$ with the vertical. %s What is the speed of the bob when the string makes $30^\circ$ with the vertical? %s' % (NAE, GE),
    U(v, MS), [U(math.sqrt(2 * g * Lp * (1 - math.cos(math.radians(60)))), MS), U(math.sqrt(2 * g * Lp * (1 - math.cos(math.radians(30)))), MS),
               U(math.sqrt(g * dh), MS)],
    r'下降高度 $=L(\cos30^\circ-\cos60^\circ)=0.90(0.866-0.500)=%s$ m；$v=\sqrt{2gh}=%s$ %s。{W1}：這是最低點的速率（用了 $L(1-\cos60^\circ)$）；{W2}：用了 $L(1-\cos30^\circ)$；{W3}：漏了 2。' % (sf(dh), sf(v), MS),
    r'Drop in height $=L(\cos30^\circ-\cos60^\circ)=0.90(0.866-0.500)=%s$ m; $v=\sqrt{2gh}=%s$ %s. {W1}: speed at the lowest point ($L(1-\cos60^\circ)$ used); {W2}: $L(1-\cos30^\circ)$ used; {W3}: the 2 is missed.' % (sf(dh), sf(v), MS)))

# c32 難 能否越過山頂
hP, vP, hQ = 12, 8.0, 15
v2 = vP * vP - 2 * g * (hQ - hP)
vQ = math.sqrt(v2)
hmax = hP + vP * vP / (2 * g)
vW = math.sqrt(vP * vP + 2 * g * (hQ - hP))
Q.append(mc(T, 3,
    r'一架過山車以 8.0 %s 的速率通過光滑路軌上離地面 12 m 的 P 點，前方的山頂 Q 離地面 15 m。%s下列哪一項正確？%s' % (MS, NA, G),
    r'A roller-coaster car passes point P on a smooth track, 12 m above the ground, at 8.0 %s. The hilltop Q ahead is 15 m above the ground. %s Which of the following is correct? %s' % (MS, NAE, GE),
    ('能越過 Q，在 Q 點的速率為 %s %s' % (sf(vQ), MS), 'It can pass Q, with a speed of %s %s at Q' % (sf(vQ), MS)),
    [('不能越過 Q，因為 Q 比 P 高', 'It cannot pass Q because Q is higher than P'),
     ('能越過 Q，在 Q 點的速率仍為 8.0 %s' % MS, 'It can pass Q, and its speed at Q is still 8.0 %s' % MS),
     ('能越過 Q，在 Q 點的速率為 %s %s' % (sf(vW), MS), 'It can pass Q, with a speed of %s %s at Q' % (sf(vW), MS))],
    r'過山車最高可升至 $12+\dfrac{8.0^2}{2(9.81)}=%s$ m，高於 15 m，所以能越過 Q。在 Q 點：$v^2=8.0^2-2(9.81)(15-12)$，$v=%s$ %s。比 P 高的點也可以到達，只要過山車在 P 點有足夠動能；「仍為 8.0 %s」忽略了上升時動能減少；%s %s 是把 3 m 高度差的重力勢能加到動能上（正負倒轉）。' % (sf(hmax), sf(vQ), MS, MS, sf(vW), MS),
    r'The car can rise to $12+\dfrac{8.0^2}{2(9.81)}=%s$ m, which is above 15 m, so it can pass Q. At Q: $v^2=8.0^2-2(9.81)(15-12)$, $v=%s$ %s. A point higher than P can be reached as long as the car has enough KE at P; “still 8.0 %s” ignores the loss of KE while rising; %s %s comes from adding the PE for the 3 m rise to the KE instead of subtracting it.' % (sf(hmax), sf(vQ), MS, MS, sf(vW), MS)))

# c33 難 求最大擺角
m, vB, Lp = 0.30, 2.8, 1.0
h = vB * vB / (2 * g)
th = math.degrees(math.acos(1 - h / Lp))
Q.append(mc(T, 3,
    r'一個單擺的擺線長 1.0 m，擺錘質量為 0.30 kg。擺錘以 2.8 %s 的速率通過最低點。%s擺線與鉛垂線所成的最大角度是多少？%s' % (MS, NA, G),
    r'A simple pendulum has a string of length 1.0 m and a bob of mass 0.30 kg. The bob passes the lowest point at 2.8 %s. %s What is the maximum angle between the string and the vertical? %s' % (MS, NAE, GE),
    r'$%s^\circ$' % sf(th), [r'$%s^\circ$' % sf(math.degrees(math.asin(h / Lp))), r'$%s^\circ$' % sf(math.degrees(math.acos(h / Lp))), r'$%s^\circ$' % sf(90 - th)],
    r'$h=\dfrac{v^2}{2g}=\dfrac{2.8^2}{2(9.81)}=%s$ m；$\cos\theta=\dfrac{L-h}{L}=1-%s$，$\theta=%s^\circ$。質量不影響結果。{W1}：用了 $\sin\theta=\dfrac{h}{L}$；{W2}：用了 $\cos\theta=\dfrac{h}{L}$；{W3}：求了擺線與水平的角度。' % (sf(h), sf(h), sf(th)),
    r'$h=\dfrac{v^2}{2g}=\dfrac{2.8^2}{2(9.81)}=%s$ m; $\cos\theta=\dfrac{L-h}{L}=1-%s$, $\theta=%s^\circ$. The mass does not matter. {W1}: $\sin\theta=\dfrac{h}{L}$ used; {W2}: $\cos\theta=\dfrac{h}{L}$ used; {W3}: the angle with the horizontal found.' % (sf(h), sf(h), sf(th)),
    fig=pend(50, ang=r'$\theta$')))

# =====================================================================
# ke — SQ (10)
# =====================================================================
T = 'ke'

# ksq1 易
m, v = 7.0, 5.0
KE = 0.5 * m * v * v
Q.append(sq(T, 1,
    r'一個質量為 7.0 kg 的保齡球以 5.0 %s 的速率沿球道滾動。' % MS,
    r'A bowling ball of mass 7.0 kg rolls along a lane at 5.0 %s.' % MS,
    [P(2, 2, r'計算保齡球的動能。', r'Calculate the kinetic energy of the bowling ball.',
       r'$KE=\frac{1}{2}mv^2=\frac{1}{2}(7.0)(5.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE),
       r'$KE=\frac{1}{2}mv^2=\frac{1}{2}(7.0)(5.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE), '1M+1A'),
     P(2, 3, r'另一個質量為 3.5 kg 的保齡球以 10 %s 滾動。一名學生說：「兩個球的質量與速率的乘積相同，所以動能也相同。」這說法是否正確？試加以解釋。' % MS,
       r'Another bowling ball of mass 3.5 kg rolls at 10 %s. A student says, "The product of mass and speed of the two balls is the same, so their kinetic energies are also the same." Is this correct? Explain.' % MS,
       r'不正確。 \quad 1\\$KE=\frac{1}{2}(3.5)(10)^2=%s$ J，是第一個球的 2 倍（$KE\propto v^2$，速率的影響較大）。 \quad 1' % sf(0.5 * 3.5 * 100),
       r'Not correct. \quad 1\\$KE=\frac{1}{2}(3.5)(10)^2=%s$ J, twice that of the first ball ($KE\propto v^2$, so speed has a larger effect). \quad 1' % sf(0.5 * 3.5 * 100), '1+1')]))

# ksq2 中 數據表
Fn, m = 1.6, 0.80
ss = [0.20, 0.40, 0.60, 0.80]
vs = [float(sf(math.sqrt(2 * Fn * x / m))) for x in ss]
kes = [0.5 * m * x * x for x in vs]
Fs = [k / x for k, x in zip(kes, ss)]
Q.append(sq(T, 2,
    r'一名學生用一條已補償摩擦的跑道研究功與動能的關係。質量為 0.80 kg 的小車由靜止開始，被一個恆力拉動，光閘量度小車移動不同距離 $s$ 後的速率 $v$，結果如下表所示。',
    r'A student uses a friction-compensated runway to study the relation between work and kinetic energy. A trolley of mass 0.80 kg starts from rest and is pulled by a constant force. A light gate measures the speed $v$ of the trolley after it has moved different distances $s$. The results are shown in the table.',
    [P(2, 3, r'計算小車在每個距離時的動能。', r'Calculate the kinetic energy of the trolley at each distance.',
       r'$KE=\frac{1}{2}(0.80)v^2$ \quad 1M\\依次為 %s J（約 0.32、0.64、0.96、1.28 J） \quad 1A' % '、'.join(sf(k) for k in kes),
       r'$KE=\frac{1}{2}(0.80)v^2$ \quad 1M\\In order: %s J (about 0.32, 0.64, 0.96, 1.28 J) \quad 1A' % ', '.join(sf(k) for k in kes), '1M+1A'),
     P(2, 3, r'由結果說明動能與 $s$ 的關係，並求作用於小車的合力。', r'From the results, state the relation between the kinetic energy and $s$, and find the net force acting on the trolley.',
       r'$KE$ 與 $s$ 成正比（$\dfrac{KE}{s}$ 為常數）。 \quad 1\\合力 $F=\dfrac{KE}{s}\approx%s$ N \quad 1A' % sf(sum(Fs) / 4, 2),
       r'$KE$ is directly proportional to $s$ ($\dfrac{KE}{s}$ is constant). \quad 1\\Net force $F=\dfrac{KE}{s}\approx%s$ N \quad 1A' % sf(sum(Fs) / 4, 2), '1+1A'),
     P(1, 2, r'解釋為何實驗要用已補償摩擦的跑道。', r'Explain why a friction-compensated runway is used in the experiment.',
       r'令拉力等於合力，拉力所作的功全部變成小車的動能。 \quad 1',
       r'So that the pulling force equals the net force and all the work done by it becomes the KE of the trolley. \quad 1', '1')],
    fig=table([('$s$ / m', ['%.2f' % x for x in ss]), (r'$v$ / m s$^{-1}$', [sf(x) for x in vs])])))

# ksq3 中 汽車制動（有圖）
m, v, d = 1500, 20, 32
KE = 0.5 * m * v * v
Fb = KE / d
d2 = d * (30 / 20) ** 2
Q.append(sq(T, 2,
    r'一輛質量為 1500 kg 的汽車以 20 %s 的速率在水平路面上行駛。司機制動後，汽車滑行 32 m 停下，如下圖所示。' % MS,
    r'A car of mass 1500 kg travels at 20 %s on a horizontal road. After the driver applies the brakes, the car travels 32 m before stopping, as shown.' % MS,
    [P(1, 2, r'計算汽車開始制動時的動能。', r'Calculate the kinetic energy of the car when the brakes are applied.',
       r'$KE=\frac{1}{2}(1500)(20)^2=%s$ J \quad 1A' % sci(KE),
       r'$KE=\frac{1}{2}(1500)(20)^2=%s$ J \quad 1A' % sci(KE), '1A'),
     P(2, 3, r'求平均制動力。', r'Find the average braking force.',
       r'$F\times32=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sci(KE), sci(Fb)),
       r'$F\times32=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sci(KE), sci(Fb)), '1M+1A'),
     P(2, 3, r'若汽車以 30 %s 行駛，並受相同的平均制動力，預測它的制動距離。' % MS,
       r'If the car travels at 30 %s and the same average braking force acts, predict its braking distance.' % MS,
       r'$d\propto v^2$（制動力不變） \quad 1M\\$d=32\times\left(\dfrac{30}{20}\right)^2=%s$ m \quad 1A' % sf(d2),
       r'$d\propto v^2$ (braking force unchanged) \quad 1M\\$d=32\times\left(\dfrac{30}{20}\right)^2=%s$ m \quad 1A' % sf(d2), '1M+1A')],
    **figs(car, r'20 m s$^{-1}$', '32 m')))

# ksq4 中 F–s 圖
m = 4.0
W = 6 * 3 + 0.5 * 6 * 2
v = math.sqrt(2 * W / m)
Q.append(sq(T, 2,
    r'一架質量為 4.0 kg 的小車原本靜止在光滑水平面上。一個水平合力 $F$ 作用於小車，$F$ 隨小車位移 $s$ 的變化如下圖所示。',
    r'A cart of mass 4.0 kg is initially at rest on a smooth horizontal surface. A horizontal net force $F$ acts on it. The variation of $F$ with the displacement $s$ of the cart is shown in the graph.',
    [P(2, 3, r'求 $F$ 在 $s=0$ 至 $s=5.0$ m 期間所作的功。', r'Find the work done by $F$ from $s=0$ to $s=5.0$ m.',
       r'功 = 線圖下的面積 \quad 1M\\$=6\times3.0+\frac{1}{2}(6)(2.0)=%s$ J \quad 1A' % sf(W, 2),
       r'Work = area under the graph \quad 1M\\$=6\times3.0+\frac{1}{2}(6)(2.0)=%s$ J \quad 1A' % sf(W, 2), '1M+1A'),
     P(2, 3, r'求小車在 $s=5.0$ m 時的速率。', r'Find the speed of the cart at $s=5.0$ m.',
       r'$%s=\frac{1}{2}(4.0)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(W, 2), sf(v), MS),
       r'$%s=\frac{1}{2}(4.0)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(W, 2), sf(v), MS), '1M+1A'),
     P(1, 2, r'一名學生說：「小車在 $s=3.0$ m 後減速，因為 $F$ 開始減小。」指出這說法的錯誤。',
       r'A student says, "The cart slows down after $s=3.0$ m because $F$ starts to decrease." Point out the mistake in this statement.',
       r'$F$ 雖然減小，但仍沿運動方向（正值），繼續作正功，小車仍在加速，直至 $s=5.0$ m。 \quad 1',
       r'Although $F$ decreases, it is still in the direction of motion (positive) and keeps doing positive work, so the cart is still speeding up until $s=5.0$ m. \quad 1', '1')],
    fig=graph(6, 4, 1, 2, r'$s$ / m', r'$F$ / N', [[(0, 6), (3, 6), (5, 0)]], u=0.6)))

# ksq5 中 鎚子
m, v, d = 0.50, 8.0, 0.020
KE = 0.5 * m * v * v
F = KE / d
d2 = d * (12 / 8) ** 2
Q.append(sq(T, 2,
    r'一個質量為 0.50 kg 的鎚頭以 8.0 %s 的速率擊中一口釘，鎚頭停下，釘被打入木塊 2.0 cm。假設鎚頭的動能全部用於把釘打入木塊。' % MS,
    r'A hammer head of mass 0.50 kg hits a nail at 8.0 %s and stops. The nail is driven 2.0 cm into a wooden block. Assume all the KE of the hammer head is used to drive the nail into the block.' % MS,
    [P(1, 2, r'計算鎚頭的動能。', r'Calculate the KE of the hammer head.',
       r'$KE=\frac{1}{2}(0.50)(8.0)^2=%s$ J \quad 1A' % sf(KE, 2), r'$KE=\frac{1}{2}(0.50)(8.0)^2=%s$ J \quad 1A' % sf(KE, 2), '1A'),
     P(2, 3, r'求木塊對釘的平均阻力。', r'Find the average resistive force of the block on the nail.',
       r'$F\times0.020=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(KE, 2), sf(F)),
       r'$F\times0.020=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(KE, 2), sf(F)), '1M+1A'),
     P(2, 3, r'若鎚頭以 12 %s 擊釘，阻力不變，釘會被打入多深？' % MS, r'If the hammer head hits the nail at 12 %s with the same resistive force, how deep will the nail go?' % MS,
       r'深度 $\propto v^2$：$2.0\times\left(\dfrac{12}{8.0}\right)^2$ \quad 1M\\$=%s$ cm \quad 1A' % sf(d2 * 100, 2),
       r'Depth $\propto v^2$: $2.0\times\left(\dfrac{12}{8.0}\right)^2$ \quad 1M\\$=%s$ cm \quad 1A' % sf(d2 * 100, 2), '1M+1A')]))

# ksq6 易
m, v = 65, 9.0
KE = 0.5 * m * v * v
Q.append(sq(T, 1,
    r'一名質量為 65 kg 的短跑運動員由靜止起跑，數秒後速率達 9.0 %s。' % MS,
    r'A sprinter of mass 65 kg starts from rest and reaches a speed of 9.0 %s after a few seconds.' % MS,
    [P(2, 2, r'計算運動員此時的動能。', r'Calculate the KE of the sprinter at this moment.',
       r'$KE=\frac{1}{2}(65)(9.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE), r'$KE=\frac{1}{2}(65)(9.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE), '1M+1A'),
     P(1, 2, r'在這段時間內，作用於運動員的合力所作的功是多少？', r'What is the work done by the net force on the sprinter during this time?',
       r'合力所作的功 = 動能改變 $=%s$ J \quad 1A' % sf(KE), r'Work done by net force = change in KE $=%s$ J \quad 1A' % sf(KE), '1A'),
     P(1, 2, r'運動員之後以相同速率折返向相反方向跑。他的動能有沒有改變？試加以解釋。',
       r'The sprinter then turns back and runs in the opposite direction at the same speed. Has his KE changed? Explain.',
       r'沒有改變，因為動能是純量，只取決於速率，與方向無關。 \quad 1', r'No, because KE is a scalar that depends only on speed, not direction. \quad 1', '1')]))

# ksq7 難
mA, mB = 2.0, 0.50
Q.append(sq(T, 3,
    r'兩架小車 A 和 B 的動能相同。A 的質量為 2.0 kg，B 的質量為 0.50 kg。',
    r'Two trolleys A and B have the same kinetic energy. The mass of A is 2.0 kg and that of B is 0.50 kg.',
    [P(2, 3, r'求 A 與 B 的速率之比 $v_A:v_B$。', r'Find the ratio of their speeds, $v_A:v_B$.',
       r'$\frac{1}{2}(2.0)v_A^2=\frac{1}{2}(0.50)v_B^2$ \quad 1M\\$v_A:v_B=1:2$ \quad 1A',
       r'$\frac{1}{2}(2.0)v_A^2=\frac{1}{2}(0.50)v_B^2$ \quad 1M\\$v_A:v_B=1:2$ \quad 1A', '1M+1A'),
     P(2, 3, r'兩車各受到相同的恆定摩擦力直至停下。比較兩車停下前所走的距離，並加以解釋。',
       r'Each trolley is acted on by the same constant friction until it stops. Compare the distances they travel before stopping. Explain.',
       r'摩擦力所作的功 = 動能損失：$fd=KE$。 \quad 1\\$f$ 和 $KE$ 都相同，所以兩車走的距離相同。 \quad 1',
       r'Work done by friction = KE lost: $fd=KE$. \quad 1\\Both $f$ and $KE$ are the same, so they travel the same distance. \quad 1', '1+1'),
     P(2, 3, r'若改為兩車的速率相同，並受到相同的恆定摩擦力，求 A 與 B 停下前所走距離之比。',
       r'If instead the two trolleys have the same speed and the same constant friction acts on each, find the ratio of the distances travelled by A and B before stopping.',
       r'$d=\dfrac{\frac{1}{2}mv^2}{f}\propto m$ \quad 1M\\$d_A:d_B=2.0:0.50=4:1$ \quad 1A',
       r'$d=\dfrac{\frac{1}{2}mv^2}{f}\propto m$ \quad 1M\\$d_A:d_B=2.0:0.50=4:1$ \quad 1A', '1M+1A')]))

# ksq8 中 網球
m, v, d = 0.060, 45, 0.30
KE = 0.5 * m * v * v
F = KE / d
Wt = m * g
Q.append(sq(T, 2,
    r'一名網球員發球時，球拍推動一個質量為 0.060 kg、原本靜止的網球，使它在 0.30 m 的距離內加速至 45 %s。%s' % (MS, G),
    r'When a tennis player serves, the racket pushes a tennis ball of mass 0.060 kg, initially at rest, and accelerates it to 45 %s over a distance of 0.30 m. %s' % (MS, GE),
    [P(1, 2, r'計算網球離開球拍時的動能。', r'Calculate the KE of the ball as it leaves the racket.',
       r'$KE=\frac{1}{2}(0.060)(45)^2=%s$ J \quad 1A' % sf(KE), r'$KE=\frac{1}{2}(0.060)(45)^2=%s$ J \quad 1A' % sf(KE), '1A'),
     P(2, 3, r'求球拍對網球的平均力（假設這力是作用於網球的唯一水平力）。', r'Find the average force of the racket on the ball (assume this is the only horizontal force on the ball).',
       r'$F(0.30)=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(KE), sf(F)), r'$F(0.30)=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(KE), sf(F)), '1M+1A'),
     P(1, 2, r'這平均力是網球重量的多少倍？', r'How many times the weight of the ball is this average force?',
       r'$\dfrac{%s}{0.060\times9.81}=%s$ 倍 \quad 1A' % (sf(F), sf(F / Wt)), r'$\dfrac{%s}{0.060\times9.81}=%s$ times \quad 1A' % (sf(F), sf(F / Wt)), '1A')]))

# ksq9 難 v–t 圖
m = 1200
KE10 = 0.5 * m * 15 ** 2
dbr = 0.5 * 5 * 15
Fbr = KE10 / dbr
Q.append(sq(T, 3,
    r'一輛質量為 1200 kg 的汽車沿直路行駛，其速度–時間線圖如下所示。',
    r'A car of mass 1200 kg moves along a straight road. Its velocity–time graph is shown.',
    [P(1, 2, r'求汽車在 $t=10$ s 時的動能。', r'Find the KE of the car at $t=10$ s.',
       r'$KE=\frac{1}{2}(1200)(15)^2=%s$ J \quad 1A' % sci(KE10), r'$KE=\frac{1}{2}(1200)(15)^2=%s$ J \quad 1A' % sci(KE10), '1A'),
     P(2, 3, r'寫出作用於汽車的合力在 (i) $t=0$ 至 10 s 及 (ii) $t=10$ 至 20 s 期間所作的功。',
       r'State the work done by the net force on the car during (i) $t=0$ to 10 s and (ii) $t=10$ to 20 s.',
       r'(i) $%s$ J（動能增加） \quad 1A\\(ii) 0（動能不變） \quad 1A' % sci(KE10), r'(i) $%s$ J (KE increases) \quad 1A\\(ii) 0 (KE unchanged) \quad 1A' % sci(KE10), '1A+1A'),
     P(3, 4, r'用功–能定理求 $t=20$ s 至 25 s 期間的平均合力。', r'Use the work–energy theorem to find the average net force during $t=20$ s to 25 s.',
       r'制動距離 = 線圖下面積 $=\frac{1}{2}(5)(15)=%s$ m \quad 1M\\$F\times%s=%s$ \quad 1M\\$F=%s$ N（與運動方向相反） \quad 1A' % (sf(dbr), sf(dbr), sci(KE10), sf(Fbr)),
       r'Braking distance = area under graph $=\frac{1}{2}(5)(15)=%s$ m \quad 1M\\$F\times%s=%s$ \quad 1M\\$F=%s$ N (opposite to the motion) \quad 1A' % (sf(dbr), sf(dbr), sci(KE10), sf(Fbr)), '1M+1M+1A')],
    fig=graph(10, 5, 2.5, 3, r'$t$ / s', r'$v$ / m s$^{-1}$', [[(0, 0), (10, 15), (20, 15), (25, 0)]], u=0.55, xt=2)))

# ksq10 易 數據表
veh = [('X', 800, 25), ('Y', 2000, 15), ('Z', 12000, 6.0)]
kv = [0.5 * a * b * b for _, a, b in veh]
Q.append(sq(T, 1,
    r'下表列出三輛車的質量及速率。',
    r'The table shows the masses and speeds of three vehicles.',
    [P(2, 3, r'計算每輛車的動能。', r'Calculate the KE of each vehicle.',
       r'$KE=\frac{1}{2}mv^2$ \quad 1M\\X：$%s$ J；Y：$%s$ J；Z：$%s$ J \quad 1A' % tuple(sci(k) for k in kv),
       r'$KE=\frac{1}{2}mv^2$ \quad 1M\\X: $%s$ J; Y: $%s$ J; Z: $%s$ J \quad 1A' % tuple(sci(k) for k in kv), '1M+1A'),
     P(1, 1, r'哪一輛車的動能最大？', r'Which vehicle has the largest KE?',
       r'X \quad 1A', r'X \quad 1A', '1A'),
     P(1, 2, r'若要增加一輛車的動能，把它的質量加倍與把它的速率加倍，哪一個方法所得的動能較大？試加以解釋。',
       r'To increase the KE of a vehicle, which gives a larger KE: doubling its mass or doubling its speed? Explain.',
       r'速率加倍：動能變 4 倍；質量加倍：動能只變 2 倍（$KE\propto mv^2$）。 \quad 1',
       r'Doubling the speed: KE becomes 4 times; doubling the mass: KE only doubles ($KE\propto mv^2$). \quad 1', '1')],
    fig_zh=table([('車輛', [x[0] for x in veh]), ('質量 / kg', [str(x[1]) for x in veh]), (r'速率 / m s$^{-1}$', [sf(x[2], 2) for x in veh])], cw=1.6),
    fig_en=table([('vehicle', [x[0] for x in veh]), ('mass / kg', [str(x[1]) for x in veh]), (r'speed / m s$^{-1}$', [sf(x[2], 2) for x in veh])], cw=1.6)))
assert kv[0] > kv[1] > kv[2]

# =====================================================================
# cons — SQ (20)
# =====================================================================
T = 'cons'

# csq1 易
m, h = 0.40, 15
dPE = m * g * h
v = math.sqrt(2 * g * h)
Q.append(sq(T, 1,
    r'一個質量為 0.40 kg 的球由離地面 15 m 高的露台由靜止落下。%s%s' % (NA, G),
    r'A ball of mass 0.40 kg is dropped from rest from a balcony 15 m above the ground. %s %s' % (NAE, GE),
    [P(1, 2, r'求球落到地面時所失去的重力勢能。', r'Find the gravitational PE lost by the ball when it reaches the ground.',
       r'$\Delta PE=mgh=(0.40)(9.81)(15)=%s$ J \quad 1A' % sf(dPE), r'$\Delta PE=mgh=(0.40)(9.81)(15)=%s$ J \quad 1A' % sf(dPE), '1A'),
     P(2, 3, r'求球到達地面前一刻的速率。', r'Find the speed of the ball just before it reaches the ground.',
       r'$%s=\frac{1}{2}(0.40)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(dPE), sf(v), MS), r'$%s=\frac{1}{2}(0.40)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(dPE), sf(v), MS), '1M+1A'),
     P(1, 2, r'若改用一個質量為 0.80 kg 的球，速率會怎樣？試加以解釋。', r'If a ball of mass 0.80 kg is used instead, how would the speed change? Explain.',
       r'不變。$mgh=\frac{1}{2}mv^2$，$m$ 互相抵消，$v=\sqrt{2gh}$ 與質量無關。 \quad 1',
       r'Unchanged. In $mgh=\frac{1}{2}mv^2$, $m$ cancels, so $v=\sqrt{2gh}$ is independent of mass. \quad 1', '1')]))

# csq2 易 單擺
m, h = 0.20, 0.35
PE = m * g * h
v = math.sqrt(2 * g * h)
Q.append(sq(T, 1,
    r'一個質量為 0.20 kg 的擺錘在 A 點由靜止釋放，A 點比最低點 B 高 0.35 m，擺錘擺至另一邊的 C 點後擺回，如下圖所示。%s%s' % (NA, G),
    r'A pendulum bob of mass 0.20 kg is released from rest at A, which is 0.35 m above the lowest point B. The bob swings to C on the other side and back, as shown. %s %s' % (NAE, GE),
    [P(1, 2, r'以 B 為參考水平，求擺錘在 A 點的重力勢能。', r'Taking B as the reference level, find the gravitational PE of the bob at A.',
       r'$PE=(0.20)(9.81)(0.35)=%s$ J \quad 1A' % sf(PE), r'$PE=(0.20)(9.81)(0.35)=%s$ J \quad 1A' % sf(PE), '1A'),
     P(2, 3, r'求擺錘通過 B 點時的速率。', r'Find the speed of the bob as it passes B.',
       r'$%s=\frac{1}{2}(0.20)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(PE), sf(v), MS), r'$%s=\frac{1}{2}(0.20)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(PE), sf(v), MS), '1M+1A'),
     P(2, 3, r'描述擺錘由 A 擺至 B 再擺至 C 期間的能量轉換，並寫出 C 點比 B 點高多少。',
       r'Describe the energy conversion as the bob swings from A to B and then to C, and state how high C is above B.',
       r'A 至 B：重力勢能轉換為動能；B 至 C：動能轉換回重力勢能。 \quad 1\\C 比 B 高 0.35 m（與 A 等高）。 \quad 1',
       r'A to B: gravitational PE is converted into KE; B to C: KE is converted back into gravitational PE. \quad 1\\C is 0.35 m above B (same height as A). \quad 1', '1+1')],
    fig=pend(38, labs=('A', 'B'), h='0.35 m', other=(38, 'C'))))

# csq3 中 過山車
hA, hC, hD, mm = 32, 20, 28, 600
vB = math.sqrt(2 * g * hA)
vC = math.sqrt(2 * g * (hA - hC))
Q.append(sq(T, 2,
    r'一架質量為 600 kg 的過山車由光滑路軌上的 A 點由靜止開始移動，經過最低點 B、C 點及山頂 D，各點離地面的高度如下圖所示（不按比例）。%s%s' % (NA, G),
    r'A roller-coaster car of mass 600 kg starts from rest at A on a smooth track and passes the lowest point B, point C and hilltop D. The heights of the points above the ground are shown (not to scale). %s %s' % (NAE, GE),
    [P(2, 3, r'求過山車在 B 點的速率。', r'Find the speed of the car at B.',
       r'$mg(32)=\frac{1}{2}mv_B^2$ \quad 1M\\$v_B=%s$ %s \quad 1A' % (sf(vB), MS), r'$mg(32)=\frac{1}{2}mv_B^2$ \quad 1M\\$v_B=%s$ %s \quad 1A' % (sf(vB), MS), '1M+1A'),
     P(2, 3, r'求過山車在 C 點的動能。', r'Find the KE of the car at C.',
       r'$KE_C=mg(32-20)=(600)(9.81)(12)$ \quad 1M\\$=%s$ J \quad 1A' % sci(mm * g * (hA - hC)),
       r'$KE_C=mg(32-20)=(600)(9.81)(12)$ \quad 1M\\$=%s$ J \quad 1A' % sci(mm * g * (hA - hC)), '1M+1A'),
     P(1, 2, r'解釋為何山頂 D 必須比 A 點低。', r'Explain why the hilltop D must be lower than A.',
       r'過山車由靜止開始，機械能守恆，最高只能升回 A 的高度（KE = 0）；D 要比 A 低，過山車才可越過 D。 \quad 1',
       r'The car starts from rest; with ME conserved it can at most rise back to the height of A (where KE = 0). D must be lower than A for the car to pass over it. \quad 1', '1')],
    fig=track([(0, 2.8), (0.8, 2.4), (1.8, 0.6), (2.6, 0.0), (3.5, 0.6), (4.2, 1.75), (5.0, 1.6), (5.8, 2.35), (6.6, 1.3), (7.4, 0.5)],
              [(0, 'A', 'above'), (3, 'B', 'above'), (5, 'C', 'left'), (7, 'D', 'above')],
              [(0, '32 m', -0.5), (5, '20 m', 0.0), (7, '28 m', 1.9)], gx=(-1.3, 8.6))))

# csq4 中 數據表 自由落體
ds = [0.20, 0.40, 0.60, 0.80, 1.00]
vv = [float(sf(math.sqrt(2 * g * x))) for x in ds]
v2s = [x * x for x in vv]
gs = sum(a / (2 * b) for a, b in zip(v2s, ds)) / 5
Q.append(sq(T, 2,
    r'一名學生讓一個鋼球由靜止落下，用光閘量度鋼球下落不同距離 $d$ 時的速率 $v$，結果如下表所示。空氣阻力可略去不計。',
    r'A student drops a steel ball from rest and uses a light gate to measure its speed $v$ after it has fallen different distances $d$. The results are shown in the table. Neglect air resistance.',
    [P(2, 3, r'由機械能守恆，寫出 $v^2$ 與 $d$ 的關係式。', r'Using the conservation of mechanical energy, write down the relation between $v^2$ and $d$.',
       r'$mgd=\frac{1}{2}mv^2$ \quad 1M\\$v^2=2gd$ \quad 1A', r'$mgd=\frac{1}{2}mv^2$ \quad 1M\\$v^2=2gd$ \quad 1A', '1M+1A'),
     P(2, 3, r'計算各次的 $v^2$，並由此求 $g$ 的值。', r'Calculate $v^2$ for each reading and hence find the value of $g$.',
       r'$v^2$：%s m$^2$ s$^{-2}$ \quad 1A\\$g=\dfrac{v^2}{2d}\approx%s$ %s \quad 1A' % ('、'.join(sf(x) for x in v2s), sf(gs, 2), MS2),
       r'$v^2$: %s m$^2$ s$^{-2}$ \quad 1A\\$g=\dfrac{v^2}{2d}\approx%s$ %s \quad 1A' % (', '.join(sf(x) for x in v2s), sf(gs, 2), MS2), '1A+1A'),
     P(1, 2, r'若改用一個同樣大小但較輕的塑膠球，實驗結果可能有甚麼分別？試加以解釋。', r'If a plastic ball of the same size but smaller mass is used instead, how might the results differ? Explain.',
       r'速率會較預期的小，因為空氣阻力對輕球的影響較大，部分機械能損失。 \quad 1',
       r'The speeds would be smaller than expected, since air resistance has a larger effect on the lighter ball and some mechanical energy is lost. \quad 1', '1')],
    fig=table([('$d$ / m', ['%.2f' % x for x in ds]), (r'$v$ / m s$^{-1}$', [sf(x) for x in vv])], cw=1.3)))

# csq5 中 跑道實驗
def runway(L):
    t = {'zh': ('小車', '光閘', '跑道'), 'en': ('trolley', 'light gate', 'runway')}[L]
    b = PIC + hatch(-0.6, 6.4, 0)
    b += r'\draw[thick] (0,1.8) -- (4.2,0.2) -- (6.0,0.2);'
    b += r'\draw[thick] (0,0) -- (0,1.8);'
    b += r'\begin{scope}[shift={(0.35,1.666)},rotate=-20.85] \filldraw[fill=gray!35,thick] (0,0.08) rectangle (0.75,0.42); \fill (0.18,0.04) circle (0.06) (0.57,0.04) circle (0.06); \end{scope}'
    b += r'\node[above,inner sep=4pt] at (0.75,2.0) {%s};' % t[0]
    b += r'\draw[thick] (4.9,0.2) -- (4.9,1.1) -- (5.3,1.1) -- (5.3,0.2); \node[above,inner sep=2pt] at (5.1,1.1) {%s};' % t[1]
    b += r'\node[below left,inner sep=2pt] at (2.6,0.75) {%s};' % t[2]
    b += dimv(-0.35, 0, 1.8, '$h$', 'left')
    return b + END


Q.append(sq(T, 2,
    r'一名學生想驗證機械能守恆。他把一架小車放在一條低摩擦跑道上離桌面高度 $h$ 的位置由靜止釋放，在跑道底部的水平部分用光閘量度小車的速率 $v$，如下圖所示。',
    r'A student wants to verify the conservation of mechanical energy. He releases a trolley from rest on a low-friction runway at a height $h$ above the bench and uses a light gate on the horizontal part at the bottom of the runway to measure the speed $v$ of the trolley, as shown.',
    [P(3, 4, r'描述實驗步驟，並說明怎樣由結果驗證機械能守恆。', r'Describe the procedure and explain how the results can verify the conservation of mechanical energy.',
       r'用米尺量度釋放點的垂直高度 $h$，由靜止釋放小車，記錄光閘量得的速率 $v$。 \quad 1\\改變 $h$，重複實驗（每個高度重複數次取平均）。 \quad 1\\繪畫 $v^2$ 對 $h$ 的線圖；若得一條穿過原點、斜率約為 $2g$ 的直線，即驗證 $mgh=\frac{1}{2}mv^2$。 \quad 1',
       r'Measure the vertical height $h$ of the release point with a metre rule, release the trolley from rest and record the speed $v$ from the light gate. \quad 1\\Repeat for different $h$ (several trials at each height and take the average). \quad 1\\Plot $v^2$ against $h$; a straight line through the origin with slope about $2g$ verifies $mgh=\frac{1}{2}mv^2$. \quad 1', '1+1+1'),
     P(2, 3, r'當 $h=0.20$ m 時，量得 $v=1.9$ %s。若把 $h$ 增至 0.80 m，預測 $v$ 的值。' % MS, r'When $h=0.20$ m, $v=1.9$ %s is measured. Predict the value of $v$ if $h$ is increased to 0.80 m.' % MS,
       r'$v\propto\sqrt{h}$ \quad 1M\\$v=1.9\times\sqrt{4}=3.8$ %s \quad 1A' % MS, r'$v\propto\sqrt{h}$ \quad 1M\\$v=1.9\times\sqrt{4}=3.8$ %s \quad 1A' % MS, '1M+1A')],
    **figs(runway)))

# csq6 中 滑雪
m, u, h0, h1 = 70, 3.0, 40, 15
vb = math.sqrt(u * u + 2 * g * h0)
v1 = math.sqrt(u * u + 2 * g * (h0 - h1))
Q.append(sq(T, 2,
    r'一名質量為 70 kg 的滑雪者以 3.0 %s 的速率通過雪坡頂部 P，P 比坡底 R 高 40 m。Q 是雪坡上比 R 高 15 m 的一點，如下圖所示（不按比例）。假設雪坡光滑。%s%s' % (MS, NA, G),
    r'A skier of mass 70 kg passes the top P of a slope at 3.0 %s. P is 40 m above the bottom R of the slope. Q is a point on the slope 15 m above R, as shown (not to scale). Assume the slope is smooth. %s %s' % (MS, NAE, GE),
    [P(2, 3, r'求滑雪者到達 R 時的速率。', r'Find the speed of the skier at R.',
       r'$\frac{1}{2}v_R^2=\frac{1}{2}(3.0)^2+(9.81)(40)$ \quad 1M\\$v_R=%s$ %s \quad 1A' % (sf(vb), MS),
       r'$\frac{1}{2}v_R^2=\frac{1}{2}(3.0)^2+(9.81)(40)$ \quad 1M\\$v_R=%s$ %s \quad 1A' % (sf(vb), MS), '1M+1A'),
     P(2, 3, r'求滑雪者通過 Q 時的速率。', r'Find the speed of the skier at Q.',
       r'$\frac{1}{2}v_Q^2=\frac{1}{2}(3.0)^2+(9.81)(40-15)$ \quad 1M\\$v_Q=%s$ %s \quad 1A' % (sf(v1), MS),
       r'$\frac{1}{2}v_Q^2=\frac{1}{2}(3.0)^2+(9.81)(40-15)$ \quad 1M\\$v_Q=%s$ %s \quad 1A' % (sf(v1), MS), '1M+1A'),
     P(2, 3, r'實際上滑雪者在 R 的速率比 (a) 的答案小。解釋原因，並說明損失的機械能變成了甚麼。',
       r'In reality the speed of the skier at R is smaller than the answer to (a). Explain why and state what the lost mechanical energy becomes.',
       r'雪坡的摩擦力及空氣阻力對滑雪者作負功，部分機械能損失。 \quad 1\\損失的機械能變成內能（熱）及聲能。 \quad 1',
       r'Friction from the slope and air resistance do negative work on the skier, so some mechanical energy is lost. \quad 1\\It becomes internal energy (heat) and sound. \quad 1', '1+1')],
    fig=track([(0, 2.6), (1.0, 2.2), (2.2, 1.5), (3.4, 0.98), (4.6, 0.3), (5.8, 0.0), (6.6, 0.0)],
              [(0, 'P', 'above'), (3, 'Q', 'above right'), (5, 'R', 'above')], [(0, '40 m', -0.5), (3, '15 m', 0.0, 'left')], gx=(-1.2, 7.0))))

# csq7 難 單擺加釘
Lp, h0, dpeg = 1.5, 0.45, 1.0
v = math.sqrt(2 * g * h0)
r = Lp - dpeg
cosb = 1 - h0 / r
beta = math.degrees(math.acos(cosb))
Q.append(sq(T, 3,
    r'一個單擺的擺線長 1.5 m。擺錘在比最低點 B 高 0.45 m 的 A 點由靜止釋放。在懸點正下方 1.0 m 處有一枚小釘 N，擺錘擺過 B 後，擺線碰到 N，擺錘之後以 N 為中心擺動，如下圖所示。%s%s' % (NA, G),
    r'A simple pendulum has a string of length 1.5 m. The bob is released from rest at A, 0.45 m above the lowest point B. A small nail N is 1.0 m directly below the point of suspension. After the bob passes B, the string catches N and the bob then swings about N, as shown. %s %s' % (NAE, GE),
    [P(2, 3, r'求擺錘通過 B 時的速率。', r'Find the speed of the bob at B.',
       r'$mg(0.45)=\frac{1}{2}mv^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS), r'$mg(0.45)=\frac{1}{2}mv^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS), '1M+1A'),
     P(2, 3, r'擺錘在右邊能升到比 B 高多少？解釋你的答案。', r'How high above B can the bob rise on the right? Explain your answer.',
       r'0.45 m（與 A 等高）。 \quad 1\\張力與運動方向垂直，不作功，機械能守恆，動能全部變回重力勢能。 \quad 1',
       r'0.45 m (the same height as A). \quad 1\\The tension is perpendicular to the motion and does no work; ME is conserved, so all the KE turns back into PE. \quad 1', '1+1'),
     P(2, 3, r'求擺錘在右邊最高點時，擺線（N 以下部分）與鉛垂線所成的角度。', r'Find the angle between the string (the part below N) and the vertical when the bob is at its highest point on the right.',
       r'以 N 為中心的半徑 $=1.5-1.0=0.50$ m；$\cos\beta=\dfrac{0.50-0.45}{0.50}$ \quad 1M\\$\beta=%s^\circ$ \quad 1A' % sf(beta),
       r'Radius about N $=1.5-1.0=0.50$ m; $\cos\beta=\dfrac{0.50-0.45}{0.50}$ \quad 1M\\$\beta=%s^\circ$ \quad 1A' % sf(beta), '1M+1A')],
    fig=pend(math.degrees(math.acos(1 - h0 / Lp)), L=2.7, h='0.45 m', peg=(2.7 * dpeg / Lp, 'N'))))

# csq8 易
m, u = 0.15, 16
KE = 0.5 * m * u * u
H = u * u / (2 * g)
Q.append(sq(T, 1,
    r'一名學生把一個質量為 0.15 kg 的球以 16 %s 的速率由手中垂直向上拋出。%s%s' % (MS, NA, G),
    r'A student throws a ball of mass 0.15 kg vertically upwards from his hand at 16 %s. %s %s' % (MS, NAE, GE),
    [P(1, 2, r'計算球離手時的動能。', r'Calculate the KE of the ball as it leaves the hand.',
       r'$KE=\frac{1}{2}(0.15)(16)^2=%s$ J \quad 1A' % sf(KE), r'$KE=\frac{1}{2}(0.15)(16)^2=%s$ J \quad 1A' % sf(KE), '1A'),
     P(2, 3, r'求球在手以上所能升到的最大高度。', r'Find the maximum height reached by the ball above the hand.',
       r'$%s=(0.15)(9.81)H$ \quad 1M\\$H=%s$ m \quad 1A' % (sf(KE), sf(H)), r'$%s=(0.15)(9.81)H$ \quad 1M\\$H=%s$ m \quad 1A' % (sf(KE), sf(H)), '1M+1A'),
     P(1, 2, r'球落回手中的速率是多少？試加以解釋。', r'What is the speed of the ball when it returns to the hand? Explain.',
       r'16 %s。回到同一高度，重力勢能相同，機械能守恆，所以動能及速率與拋出時相同。 \quad 1' % MS,
       r'16 %s. At the same height the PE is the same; with ME conserved, the KE and speed are the same as at launch. \quad 1' % MS, '1')]))

# csq9 中 PE–h 圖
m, H = 0.50, 8.0
PEt = m * g * H
KE3 = PEt - m * g * 3.0
Q.append(sq(T, 2,
    r'一個物體在離地面 8.0 m 高處由靜止落下。下圖顯示物體的重力勢能 $PE$（以地面為參考水平）對它離地面的高度 $h$ 的線圖。%s%s' % (NA, G),
    r'An object is dropped from rest at 8.0 m above the ground. The graph shows its gravitational PE (taking the ground as the reference level) against its height $h$ above the ground. %s %s' % (NAE, GE),
    [P(2, 3, r'由線圖求物體的質量。', r'Find the mass of the object from the graph.',
       r'斜率 $=mg=\dfrac{39.2}{8.0}=4.9$ N \quad 1M\\$m=\dfrac{4.9}{9.81}=0.50$ kg \quad 1A',
       r'Slope $=mg=\dfrac{39.2}{8.0}=4.9$ N \quad 1M\\$m=\dfrac{4.9}{9.81}=0.50$ kg \quad 1A', '1M+1A'),
     P(2, 3, r'求物體在 $h=3.0$ m 時的動能。', r'Find the KE of the object at $h=3.0$ m.',
       r'$KE=PE_{8.0}-PE_{3.0}=39.2-14.7$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE3), r'$KE=PE_{8.0}-PE_{3.0}=39.2-14.7$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE3), '1M+1A'),
     P(2, 3, r'描述在同一坐標軸上 (i) 動能對 $h$ 及 (ii) 總機械能對 $h$ 的線圖。', r'Describe, on the same axes, the graphs of (i) KE against $h$ and (ii) total mechanical energy against $h$.',
       r'(i) 一條直線，由 $h=0$ 時的 39.2 J 減至 $h=8.0$ m 時的 0。 \quad 1\\(ii) 一條在 39.2 J 的水平直線。 \quad 1',
       r'(i) A straight line falling from 39.2 J at $h=0$ to 0 at $h=8.0$ m. \quad 1\\(ii) A horizontal line at 39.2 J. \quad 1', '1+1')],
    fig=graph(8, 8, 1, 5, r'$h$ / m', r'$PE$ / J', [[(0, 0), (8, PEt)]], u=0.5, yt=2)))
assert sf(PEt) == '39.2'

# csq10 中 水滑梯
h0, u, h1, mm, vreal = 6.0, 1.0, 1.2, 30, 8.5
v = math.sqrt(u * u + 2 * g * (h0 - h1))
Q.append(sq(T, 2,
    r'一名質量為 30 kg 的小童以 1.0 %s 的速率由水滑梯頂部 X 開始滑下。X 在水面上 6.0 m，滑梯出口 Y 在水面上 1.2 m，如下圖所示。%s' % (MS, G),
    r'A child of mass 30 kg starts sliding down a water slide from its top X at 1.0 %s. X is 6.0 m above the water surface and the exit Y of the slide is 1.2 m above the water surface, as shown. %s' % (MS, GE),
    [P(2, 3, r'假設滑梯光滑及空氣阻力可略去不計，求小童到達 Y 時的速率。', r'Assuming the slide is smooth and air resistance is negligible, find the speed of the child at Y.',
       r'$\frac{1}{2}v^2=\frac{1}{2}(1.0)^2+(9.81)(6.0-1.2)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS),
       r'$\frac{1}{2}v^2=\frac{1}{2}(1.0)^2+(9.81)(6.0-1.2)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS), '1M+1A'),
     P(1, 2, r'一名成年人也由 X 以 1.0 %s 開始滑下。根據 (a) 的假設，他到達 Y 時的速率與小童比較如何？' % MS,
       r'An adult also starts sliding from X at 1.0 %s. Under the assumptions in (a), how does his speed at Y compare with that of the child?' % MS,
       r'相同，因為速率與質量無關。 \quad 1', r'The same, since the speed is independent of mass. \quad 1', '1'),
     P(2, 3, r'實際量得小童在 Y 的速率為 8.5 %s。求小童在滑梯上損失的機械能。' % MS, r'The measured speed of the child at Y is actually 8.5 %s. Find the mechanical energy lost by the child on the slide.' % MS,
       r'損失 $=\frac{1}{2}(30)(1.0)^2+(30)(9.81)(4.8)-\frac{1}{2}(30)(8.5)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(0.5 * mm * u * u + mm * g * (h0 - h1) - 0.5 * mm * vreal ** 2),
       r'Loss $=\frac{1}{2}(30)(1.0)^2+(30)(9.81)(4.8)-\frac{1}{2}(30)(8.5)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(0.5 * mm * u * u + mm * g * (h0 - h1) - 0.5 * mm * vreal ** 2), '1M+1A')],
    **figs(lambda L: (PIC + r'\fill[gray!15] (3.6,-0.6) rectangle (7.2,0); \draw (3.6,0) -- (7.2,0);' +
                      r'\node[below,inner sep=3pt] at (5.6,-0.05) {%s};' % ('水' if L == 'zh' else 'water') +
                      r'\draw[thick] plot[smooth,tension=0.6] coordinates {(0.3,3.2) (1.2,2.6) (2.4,1.3) (3.4,0.75) (4.2,0.65)};' +
                      r'\draw[thick] (0.3,3.2) -- (0.3,0);' + hatch(-0.6, 3.6, 0) +
                      r'\fill (0.3,3.2) circle (1.8pt); \node[above right,inner sep=2pt] at (0.3,3.2) {X};' +
                      r'\fill (4.2,0.65) circle (1.8pt); \node[above,inner sep=3pt] at (4.2,0.65) {Y};' +
                      r'\draw[dashed,gray] (0.3,3.2) -- (-0.5,3.2) (0.3,0) -- (-0.5,0) (0.3,0) -- (3.6,0) (4.2,0.65) -- (4.9,0.65);' +
                      dimv(-0.4, 0, 3.2, '6.0 m', 'left') + dimv(4.8, 0, 0.65, '1.2 m', 'right') + END))))

# csq11 中 鞦韆
Lp, th = 2.5, 50
h = Lp * (1 - math.cos(math.radians(th)))
vmax = math.sqrt(2 * g * h)
hh = 0.75 * h
th2 = math.degrees(math.acos(1 - hh / Lp))
Q.append(sq(T, 2,
    r'一名小童坐在鞦韆上，鞦韆繩長 2.5 m（由懸點量至小童的重心）。鞦韆被拉後至繩與鉛垂線成 $50^\circ$ 的 A 點，然後由靜止釋放，如下圖所示。把小童當作一個質點。%s%s' % (NA, G),
    r'A child sits on a swing whose ropes are 2.5 m long (measured from the pivot to the centre of gravity of the child). The swing is pulled back to A, where the ropes make $50^\circ$ with the vertical, and released from rest, as shown. Treat the child as a particle. %s %s' % (NAE, GE),
    [P(2, 3, r'求 A 點比最低點 B 高多少。', r'Find how high A is above the lowest point B.',
       r'$h=L(1-\cos50^\circ)=2.5(1-\cos50^\circ)$ \quad 1M\\$=%s$ m \quad 1A' % sf(h), r'$h=L(1-\cos50^\circ)=2.5(1-\cos50^\circ)$ \quad 1M\\$=%s$ m \quad 1A' % sf(h), '1M+1A'),
     P(2, 3, r'求小童的最大速率。', r'Find the maximum speed of the child.',
       r'最大速率在 B：$v=\sqrt{2(9.81)(%s)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(h), sf(vmax), MS), r'Maximum speed at B: $v=\sqrt{2(9.81)(%s)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(h), sf(vmax), MS), '1M+1A'),
     P(2, 3, r'小童在擺動期間，在繩與鉛垂線成多少度時，速率是最大速率的一半？', r'During the swing, at what angle between the ropes and the vertical is the speed of the child half of the maximum speed?',
       r'$KE$ 為最大值的 $\frac{1}{4}$，即已下降 $\frac{3}{4}h$：該點比 B 高 $\frac{3}{4}h=%s$ m \quad 1M\\$\cos\theta=1-\dfrac{%s}{2.5}$，$\theta=%s^\circ$ \quad 1A' % (sf(hh), sf(hh), sf(th2)),
       r'$KE$ is $\frac{1}{4}$ of its maximum, so the child has dropped $\frac{3}{4}h$: the point is $\frac{3}{4}h=%s$ m above B \quad 1M\\$\cos\theta=1-\dfrac{%s}{2.5}$, $\theta=%s^\circ$ \quad 1A' % (sf(hh), sf(hh), sf(th2)), '1M+1A')],
    fig=pend(50, ang=r'$50^\circ$')))

# csq12 中 弧形軌道 + 斜面
h0, t1, t2 = 1.6, 30, 20
v = math.sqrt(2 * g * h0)
d1 = h0 / math.sin(math.radians(t1))
d2 = h0 / math.sin(math.radians(t2))
Q.append(sq(T, 2,
    r'一個木塊由光滑彎曲路軌上的 P 點由靜止滑下，P 在水平部分以上 1.6 m。木塊滑過光滑水平部分後，衝上一個與水平成 $30^\circ$ 的光滑斜面，如下圖所示。%s%s' % (NA, G),
    r'A block slides from rest from point P on a smooth curved track, 1.6 m above the horizontal section. It slides along the smooth horizontal section and then up a smooth incline at $30^\circ$ to the horizontal, as shown. %s %s' % (NAE, GE),
    [P(2, 3, r'求木塊在水平部分的速率。', r'Find the speed of the block on the horizontal section.',
       r'$v=\sqrt{2(9.81)(1.6)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v), MS), r'$v=\sqrt{2(9.81)(1.6)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v), MS), '1M+1A'),
     P(2, 3, r'求木塊沿斜面上滑的最大距離。', r'Find the maximum distance travelled by the block up the incline.',
       r'木塊升至 1.6 m 高 \quad 1M\\$s=\dfrac{1.6}{\sin30^\circ}=%s$ m \quad 1A' % sf(d1, 2), r'The block rises to a height of 1.6 m \quad 1M\\$s=\dfrac{1.6}{\sin30^\circ}=%s$ m \quad 1A' % sf(d1, 2), '1M+1A'),
     P(2, 3, r'若把斜面的傾角改為 $20^\circ$，木塊上升的垂直高度及沿斜面滑行的距離會怎樣改變？', r'If the angle of the incline is changed to $20^\circ$, how would the vertical height reached and the distance along the incline change?',
       r'垂直高度不變（仍是 1.6 m）。 \quad 1\\距離增加至 $\dfrac{1.6}{\sin20^\circ}=%s$ m。 \quad 1' % sf(d2),
       r'The vertical height is unchanged (still 1.6 m). \quad 1\\The distance increases to $\dfrac{1.6}{\sin20^\circ}=%s$ m. \quad 1' % sf(d2), '1+1')],
    fig=(PIC + hatch(-0.3, 7.5, 0) +
         r'\draw[thick] plot[smooth,tension=0.6] coordinates {(0,1.9) (0.5,0.9) (1.3,0.22) (2.3,0)} -- (4.2,0) -- (6.9,1.559);' +
         r'\fill (0,1.9) circle (1.8pt); \node[above,inner sep=3pt] at (0,1.9) {P};' +
         r'\draw[dashed,gray] (0,1.9) -- (-0.6,1.9);' + dimv(-0.55, 0, 1.9, '1.6 m', 'left') +
         r'\draw (5.0,0) arc[start angle=0,end angle=30,radius=0.8]; \node[right,inner sep=2pt] at (5.05,0.22) {$30^\circ$};' + END)))

# csq13 難 最小起始速率
hA, hB, hC = 10, 16, 2.0
umin = math.sqrt(2 * g * (hB - hA))
uA = 12
vC = math.sqrt(uA * uA + 2 * g * (hA - hC))
vB = math.sqrt(uA * uA - 2 * g * (hB - hA))
Q.append(sq(T, 3,
    r'一架過山車在光滑路軌上的 A 點（離地面 10 m）被推動，之後要越過離地面 16 m 的山頂 B，再駛至離地面 2.0 m 的 C 點，如下圖所示（不按比例）。%s%s' % (NA, G),
    r'A roller-coaster car is launched at point A (10 m above the ground) on a smooth track. It then has to pass over hilltop B (16 m above the ground) and go on to point C (2.0 m above the ground), as shown (not to scale). %s %s' % (NAE, GE),
    [P(2, 3, r'求過山車在 A 點所需的最小速率，才能剛好到達 B。', r'Find the minimum speed the car needs at A to just reach B.',
       r'$\frac{1}{2}mu^2=mg(16-10)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(umin), MS), r'$\frac{1}{2}mu^2=mg(16-10)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(umin), MS), '1M+1A'),
     P(2, 3, r'過山車實際以 12 %s 通過 A。求它通過 B 時的速率。' % MS, r'The car actually passes A at 12 %s. Find its speed at B.' % MS,
       r'$v_B^2=12^2-2(9.81)(6)$ \quad 1M\\$v_B=%s$ %s \quad 1A' % (sf(vB), MS), r'$v_B^2=12^2-2(9.81)(6)$ \quad 1M\\$v_B=%s$ %s \quad 1A' % (sf(vB), MS), '1M+1A'),
     P(2, 3, r'求過山車到達 C 時的速率。一名學生說要先求出 B 點的速率才可計算，你是否同意？', r'Find the speed of the car at C. A student says the speed at B must be found first. Do you agree?',
       r'$v_C^2=12^2+2(9.81)(10-2.0)$，$v_C=%s$ %s \quad 1A\\不同意：機械能守恆只需比較 A、C 兩點的高度，與中間路徑無關。 \quad 1' % (sf(vC), MS),
       r'$v_C^2=12^2+2(9.81)(10-2.0)$, $v_C=%s$ %s \quad 1A\\Disagree: with ME conserved only the heights of A and C matter, not the path in between. \quad 1' % (sf(vC), MS), '1A+1')],
    fig=track([(0, 1.5), (0.8, 1.5), (1.8, 1.9), (2.6, 2.4), (3.4, 1.9), (4.4, 0.8), (5.4, 0.5), (6.2, 0.5)],
              [(0, 'A', 'above'), (3, 'B', 'above'), (6, 'C', 'above')], [(0, '10 m', -0.5), (3, '16 m', 0.0), (6, '2.0 m', 1.2)], gx=(-1.2, 7.4))))

# csq14 易 概念
Q.append(sq(T, 1,
    r'一個球由地面垂直向上拋出，升至最高點後落回地面。空氣阻力可略去不計。',
    r'A ball is thrown vertically upwards from the ground, rises to its highest point and falls back to the ground. Neglect air resistance.',
    [P(1, 2, r'寫出機械能守恆定律成立的條件。', r'State the condition under which the law of conservation of mechanical energy holds.',
       r'只有重力對物體作功（沒有摩擦力、空氣阻力等其他力作功）。 \quad 1', r'Only gravity does work on the object (no work done by friction, air resistance or other forces). \quad 1', '1'),
     P(2, 3, r'寫出球在 (i) 剛離地時、(ii) 最高點時具有的機械能形式（以地面為參考水平）。', r'State the form(s) of mechanical energy the ball has (i) just after leaving the ground and (ii) at the highest point (ground as reference level).',
       r'(i) 只有動能 \quad 1\\(ii) 只有重力勢能（速率為零） \quad 1', r'(i) KE only \quad 1\\(ii) gravitational PE only (speed is zero) \quad 1', '1+1'),
     P(1, 2, r'解釋為何球上升及下降時經過同一高度的速率相同。', r'Explain why the ball has the same speed at the same height on the way up and on the way down.',
       r'同一高度的重力勢能相同，總機械能不變，所以動能相同，速率相同。 \quad 1', r'At the same height the PE is the same and the total ME is constant, so the KE and hence the speed are the same. \quad 1', '1')]))

# csq15 中 跳水
m, h = 55, 10
v1 = math.sqrt(2 * g * h)
v5 = math.sqrt(2 * g * 5)
u = 2.0
v3 = math.sqrt(u * u + 2 * g * h)
Q.append(sq(T, 2,
    r'一名質量為 55 kg 的跳水員由離水面 10 m 高的跳台跳下。把跳水員當作一個質點。%s%s' % (NA, G),
    r'A diver of mass 55 kg dives from a platform 10 m above the water. Treat the diver as a particle. %s %s' % (NAE, GE),
    [P(2, 3, r'若跳水員由靜止落下，求他進入水面時的速率。', r'If the diver falls from rest, find his speed on entering the water.',
       r'$v=\sqrt{2(9.81)(10)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v1), MS), r'$v=\sqrt{2(9.81)(10)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v1), MS), '1M+1A'),
     P(1, 2, r'他在水面上 5.0 m 時的速率是多少？', r'What is his speed when he is 5.0 m above the water?',
       r'$v=\sqrt{2(9.81)(5.0)}=%s$ %s \quad 1A' % (sf(v5), MS), r'$v=\sqrt{2(9.81)(5.0)}=%s$ %s \quad 1A' % (sf(v5), MS), '1A'),
     P(2, 3, r'若跳水員以 2.0 %s 的速率由跳台向上躍起，求他進入水面時的速率。' % MS, r'If the diver jumps upwards from the platform at 2.0 %s, find his speed on entering the water.' % MS,
       r'$\frac{1}{2}v^2=\frac{1}{2}(2.0)^2+(9.81)(10)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v3), MS), r'$\frac{1}{2}v^2=\frac{1}{2}(2.0)^2+(9.81)(10)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v3), MS), '1M+1A')]))

# csq16 中 單擺光閘數據表
hs = [0.10, 0.20, 0.30]
vp = [math.sqrt(2 * g * x) for x in hs]
vm = [float(sf(0.97 * x)) for x in vp]
loss = 1 - (vm[2] / vp[2]) ** 2
Q.append(sq(T, 2,
    r'一名學生把單擺的擺錘由比最低點高 $h$ 處由靜止釋放，用最低點的光閘量度擺錘的速率 $v$，結果如下表所示。%s' % G,
    r'A student releases a pendulum bob from rest at a height $h$ above its lowest point and measures its speed $v$ at the lowest point with a light gate. The results are shown in the table. %s' % GE,
    [P(2, 3, r'假設機械能守恆，計算每個 $h$ 的預期速率。', r'Assuming mechanical energy is conserved, calculate the expected speed for each $h$.',
       r'$v=\sqrt{2gh}$ \quad 1M\\%s %s \quad 1A' % ('、'.join(sf(x) for x in vp), MS), r'$v=\sqrt{2gh}$ \quad 1M\\%s %s \quad 1A' % (', '.join(sf(x) for x in vp), MS), '1M+1A'),
     P(1, 2, r'量得的速率都比預期的小。提出一個原因。', r'The measured speeds are all smaller than expected. Suggest one reason.',
       r'空氣阻力（或懸點的摩擦）對擺錘作負功，部分機械能損失。 \quad 1', r'Air resistance (or friction at the pivot) does negative work on the bob, so some ME is lost. \quad 1', '1'),
     P(2, 3, r'就 $h=0.30$ m 一次，求損失的機械能佔原有機械能的百分率。', r'For $h=0.30$ m, find the percentage of the original mechanical energy that is lost.',
       r'百分率 $=1-\dfrac{\frac{1}{2}mv^2}{mgh}=1-\dfrac{%s^2}{2(9.81)(0.30)}$ \quad 1M\\$=%s\%%$ \quad 1A' % (sf(vm[2]), sf(loss * 100, 2)),
       r'Percentage $=1-\dfrac{\frac{1}{2}mv^2}{mgh}=1-\dfrac{%s^2}{2(9.81)(0.30)}$ \quad 1M\\$=%s\%%$ \quad 1A' % (sf(vm[2]), sf(loss * 100, 2)), '1M+1A')],
    fig=table([('$h$ / m', ['%.2f' % x for x in hs]), (r'$v$ / m s$^{-1}$', [sf(x) for x in vm])])))

# csq17 難 兩條路軌
def twotrack(L):
    b = PIC + hatch(-0.3, 6.6, -1.6)
    b += r'\draw[thick] (0,1.2) -- (6.0,1.2); \node[left] at (0,1.2) {X};'
    b += r'\draw[thick] plot[smooth,tension=0.6] coordinates {(0,0) (1.0,0) (2.0,-0.7) (3.0,-0.95) (4.0,-0.7) (5.0,0) (6.0,0)}; \node[left] at (0,0) {Y};'
    b += r'\fill (0,1.2) circle (1.8pt) (0,0) circle (1.8pt) (6,1.2) circle (1.8pt) (6,0) circle (1.8pt);'
    b += r'\node[above] at (0,1.25) {P$_1$}; \node[above] at (6,1.25) {Q$_1$}; \node[above] at (0,0.05) {P$_2$}; \node[above] at (6,0.05) {Q$_2$};'
    b += r'\draw[%s] (0.2,1.45) -- (1.0,1.45); \draw[%s] (0.2,0.25) -- (1.0,0.25);' % (ARW, ARW)
    return b + END


Q.append(sq(T, 3,
    r'兩條光滑路軌 X 和 Y 的水平長度相同。X 是水平直路軌；Y 中間有一段向下凹的部分，兩端與 X 平行，如下圖所示。兩個相同的小球同時分別由 P$_1$ 和 P$_2$ 以相同速率 $u$ 開始沿路軌向右移動。%s' % NA,
    r'Two smooth tracks X and Y have the same horizontal length. X is straight and horizontal; Y has a dip in the middle and its two ends are parallel to X, as shown. Two identical small balls start moving to the right at the same time from P$_1$ and P$_2$ with the same speed $u$. %s' % NAE,
    [P(2, 3, r'比較兩球到達 Q$_1$ 和 Q$_2$ 時的速率，並加以解釋。', r'Compare the speeds of the two balls on reaching Q$_1$ and Q$_2$. Explain.',
       r'相同（都是 $u$）。 \quad 1\\Q$_2$ 與 P$_2$ 等高，重力勢能相同，機械能守恆，所以動能相同。 \quad 1',
       r'The same (both $u$). \quad 1\\Q$_2$ is at the same height as P$_2$; the PE is the same and ME is conserved, so the KE is the same. \quad 1', '1+1'),
     P(2, 3, r'哪一個球先到達終點？試加以解釋。', r'Which ball reaches the end first? Explain.',
       r'Y 上的球先到達。 \quad 1\\球在凹部下降時，重力勢能轉為動能，速率大於 $u$；在凹部的水平速率也較大，所以平均速率較大，用時較短。 \quad 1',
       r'The ball on Y arrives first. \quad 1\\In the dip, PE is converted into KE so its speed is greater than $u$; its horizontal progress is faster on average, so it takes less time. \quad 1', '1+1'),
     P(1, 2, r'若 $u$ 很小，Y 上的球是否仍可到達 Q$_2$？解釋。', r'If $u$ is very small, can the ball on Y still reach Q$_2$? Explain.',
       r'可以。凹部最低點以後只需升回原來的高度，所需的能量就是在凹部得到的動能，球到 Q$_2$ 時速率仍是 $u$（$u>0$）。 \quad 1',
       r'Yes. After the lowest point it only needs to rise back to its original height, using exactly the KE gained in the dip, so it still reaches Q$_2$ at speed $u$ ($u>0$). \quad 1', '1')],
    **figs(twotrack)))

# csq18 易 懸崖 填表
m, H = 2.0, 45
hs = [45, 30, 15, 0]
rows_pe = [m * g * x for x in hs]
rows_ke = [m * g * (H - x) for x in hs]
Q.append(sq(T, 1,
    r'一塊質量為 2.0 kg 的石頭由離海面 45 m 的懸崖頂部由靜止落下。%s以海面為參考水平。%s' % (NA, G),
    r'A stone of mass 2.0 kg is dropped from rest from the top of a cliff 45 m above the sea. %s Take the sea surface as the reference level. %s' % (NAE, GE),
    [P(1, 2, r'求石頭在懸崖頂部的總機械能。', r'Find the total mechanical energy of the stone at the top of the cliff.',
       r'$mgh=(2.0)(9.81)(45)=%s$ J \quad 1A' % sf(m * g * H), r'$mgh=(2.0)(9.81)(45)=%s$ J \quad 1A' % sf(m * g * H), '1A'),
     P(2, 3, r'求石頭在離海面 30 m 及 15 m 時的重力勢能及動能。', r'Find the gravitational PE and KE of the stone when it is 30 m and 15 m above the sea.',
       r'30 m：$PE=%s$ J，$KE=%s$ J \quad 1A\\15 m：$PE=%s$ J，$KE=%s$ J \quad 1A' % (sf(rows_pe[1]), sf(rows_ke[1]), sf(rows_pe[2]), sf(rows_ke[2])),
       r'30 m: $PE=%s$ J, $KE=%s$ J \quad 1A\\15 m: $PE=%s$ J, $KE=%s$ J \quad 1A' % (sf(rows_pe[1]), sf(rows_ke[1]), sf(rows_pe[2]), sf(rows_ke[2])), '1A+1A'),
     P(1, 2, r'石頭到達海面時的動能是多少？', r'What is the KE of the stone when it reaches the sea?',
       r'$%s$ J（全部重力勢能轉為動能） \quad 1A' % sf(m * g * H), r'$%s$ J (all the PE converted into KE) \quad 1A' % sf(m * g * H), '1A')],
    **figs(lambda L: (PIC + r'\fill[gray!20] (0,0) rectangle (1.8,3.0); \draw[thick] (0,3.0) -- (1.8,3.0) -- (1.8,0);' +
                      r'\fill[gray!10] (1.8,-0.4) rectangle (4.6,0); \draw (1.8,0) -- (4.6,0); \node[below,inner sep=3pt] at (3.6,-0.02) {%s};' % ('海面' if L == 'zh' else 'sea') +
                      r'\filldraw[fill=gray!60] (2.1,3.12) circle (0.11);' +
                      r'\draw[dashed] (2.1,3.0) -- (2.1,0);' +
                      r'\draw[dotted] (2.1,2.0) -- (3.2,2.0) (2.1,1.0) -- (3.2,1.0);' +
                      r'\node[right,font=\footnotesize] at (3.2,2.0) {30 m}; \node[right,font=\footnotesize] at (3.2,1.0) {15 m};' +
                      dimv(4.3, 0, 3.0, '45 m', 'right') + r'\draw[dashed,gray] (2.25,3.0) -- (4.4,3.0);' + END))))

# csq19 中 撐竿跳
m, v = 60, 9.0
hrise = v * v / (2 * g)
Q.append(sq(T, 2,
    r'一名質量為 60 kg 的撐竿跳運動員以 9.0 %s 的速率助跑。%s' % (MS, G),
    r'A pole vaulter of mass 60 kg runs up at a speed of 9.0 %s. %s' % (MS, GE),
    [P(1, 2, r'計算運動員助跑時的動能。', r'Calculate the KE of the vaulter during the run-up.',
       r'$KE=\frac{1}{2}(60)(9.0)^2=%s$ J \quad 1A' % sf(0.5 * m * v * v), r'$KE=\frac{1}{2}(60)(9.0)^2=%s$ J \quad 1A' % sf(0.5 * m * v * v), '1A'),
     P(2, 3, r'假設動能全部轉為重力勢能，求運動員重心可升高的高度。', r'Assuming all the KE is converted into gravitational PE, find the height through which the centre of gravity of the vaulter can rise.',
       r'$mgh=\frac{1}{2}mv^2$ \quad 1M\\$h=\dfrac{9.0^2}{2(9.81)}=%s$ m \quad 1A' % sf(hrise), r'$mgh=\frac{1}{2}mv^2$ \quad 1M\\$h=\dfrac{9.0^2}{2(9.81)}=%s$ m \quad 1A' % sf(hrise), '1M+1A'),
     P(1, 2, r'運動員越過橫竿時仍在向前移動。解釋為何他的重心實際升高的高度會比 (b) 的答案小。', r'The vaulter is still moving forward when he clears the bar. Explain why the actual rise of his centre of gravity is smaller than the answer to (b).',
       r'越過橫竿時仍有動能（仍在移動），所以不是全部動能都轉為重力勢能（亦有部分能量損失）。 \quad 1',
       r'He still has KE when clearing the bar (still moving), so not all the KE is converted into PE (some energy is also lost). \quad 1', '1')]))

# csq20 難 四分一圓弧
R, mm = 0.80, 0.25
v = math.sqrt(2 * g * R)
hh = R - R / 4
Q.append(sq(T, 3,
    r'一個質量為 0.25 kg 的小木塊由一條光滑四分一圓弧路軌的頂端 P 由靜止滑下。圓弧的半徑為 0.80 m，底端 Q 與光滑水平面相接，如下圖所示。%s%s' % (NA, G),
    r'A small block of mass 0.25 kg slides from rest from the top P of a smooth quarter-circle track of radius 0.80 m. The bottom end Q joins a smooth horizontal surface, as shown. %s %s' % (NAE, GE),
    [P(2, 3, r'求木塊到達 Q 時的速率。', r'Find the speed of the block at Q.',
       r'$mgR=\frac{1}{2}mv^2$ \quad 1M\\$v=\sqrt{2(9.81)(0.80)}=%s$ %s \quad 1A' % (sf(v), MS), r'$mgR=\frac{1}{2}mv^2$ \quad 1M\\$v=\sqrt{2(9.81)(0.80)}=%s$ %s \quad 1A' % (sf(v), MS), '1M+1A'),
     P(2, 3, r'木塊在圓弧上某點的速率是它在 Q 點速率的一半。求該點離水平面的高度。', r'At a certain point on the arc, the speed of the block is half of its speed at Q. Find the height of this point above the horizontal surface.',
       r'動能為 Q 點的 $\frac{1}{4}$，所以已下降 $\frac{1}{4}(0.80)=0.20$ m \quad 1M\\高度 $=0.80-0.20=%s$ m \quad 1A' % sf(hh, 2),
       r'The KE is $\frac{1}{4}$ of that at Q, so the drop is $\frac{1}{4}(0.80)=0.20$ m \quad 1M\\Height $=0.80-0.20=%s$ m \quad 1A' % sf(hh, 2), '1M+1A'),
     P(2, 3, r'若改用一條形狀不同（例如較陡）的光滑路軌，頂端仍在 0.80 m 高，木塊到達底部的速率會否改變？試加以解釋。',
       r'If a smooth track of a different shape (e.g. steeper) is used, with its top still 0.80 m high, would the speed of the block at the bottom change? Explain.',
       r'不會改變。 \quad 1\\路軌光滑，法向反作用力與運動方向垂直，不作功；速率只取決於下降的垂直高度。 \quad 1',
       r'No. \quad 1\\The track is smooth and the normal reaction is perpendicular to the motion, doing no work; the speed depends only on the vertical drop. \quad 1', '1+1')],
    fig=(PIC + hatch(-0.4, 5.4, 0) +
         r'\draw[thick] (0,2.2) arc[start angle=180,end angle=270,radius=2.2] -- (5.0,0);' +
         r'\draw[dashed,gray] (2.2,2.2) -- (0,2.2); \draw[dashed,gray] (2.2,2.2) -- (2.2,0); \fill (2.2,2.2) circle (1pt);' +
         r'\node[above right,inner sep=1pt] at (1.0,2.2) {0.80 m};' +
         r'\fill (0,2.2) circle (1.8pt); \node[left,inner sep=3pt] at (0,2.2) {P}; \fill (2.2,0) circle (1.8pt); \node[below,inner sep=4pt] at (2.2,0) {Q};' +
         r'\filldraw[fill=gray!35] (0.0,2.2) rectangle (0.3,2.45);' + END)))

# =====================================================================
# ke — S (7)
# =====================================================================
T = 'ke'

m, v = 0.0050, 60
KE = 0.5 * m * v * v
Q.append(s(T, 1, 2, 3,
    r'一個質量為 5.0 g 的羽毛球以 60 %s 的速率飛行。求它的動能。' % MS,
    r'A shuttlecock of mass 5.0 g flies at 60 %s. Find its kinetic energy.' % MS,
    r'$m=5.0\times10^{-3}$ kg；$KE=\frac{1}{2}(5.0\times10^{-3})(60)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE, 2),
    r'$m=5.0\times10^{-3}$ kg; $KE=\frac{1}{2}(5.0\times10^{-3})(60)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE, 2)))

m, KE = 5000, 2.5e5
v = math.sqrt(2 * KE / m)
Q.append(s(T, 1, 2, 3,
    r'一輛質量為 5000 kg 的貨車的動能是 $2.5\times10^{5}$ J。求貨車的速率。',
    r'A lorry of mass 5000 kg has a kinetic energy of $2.5\times10^{5}$ J. Find the speed of the lorry.',
    r'$2.5\times10^{5}=\frac{1}{2}(5000)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS),
    r'$2.5\times10^{5}=\frac{1}{2}(5000)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS)))

m = 1100
dKE = 0.5 * m * (25 ** 2 - 15 ** 2)
Q.append(s(T, 2, 2, 3,
    r'一輛質量為 1100 kg 的汽車的速率由 54 km h$^{-1}$ 增至 90 km h$^{-1}$。求汽車動能的增加。',
    r'The speed of a car of mass 1100 kg increases from 54 km h$^{-1}$ to 90 km h$^{-1}$. Find the increase in the kinetic energy of the car.',
    r'$54$ km h$^{-1}=15$ %s，$90$ km h$^{-1}=25$ %s \quad 1M\\$\Delta KE=\frac{1}{2}(1100)(25^2-15^2)=%s$ J \quad 1A' % (MS, MS, sci(dKE, 2)),
    r'$54$ km h$^{-1}=15$ %s, $90$ km h$^{-1}=25$ %s \quad 1M\\$\Delta KE=\frac{1}{2}(1100)(25^2-15^2)=%s$ J \quad 1A' % (MS, MS, sci(dKE, 2))))

m, v, f = 3.0, 4.0, 6.0
d = 0.5 * m * v * v / f
Q.append(s(T, 2, 2, 3,
    r'一個質量為 3.0 kg 的木塊以 4.0 %s 的速率在水平地面上滑行，受到 6.0 N 的恆定摩擦力。求木塊停下前滑行的距離。' % MS,
    r'A block of mass 3.0 kg slides on a horizontal floor at 4.0 %s and experiences a constant friction of 6.0 N. Find the distance it slides before stopping.' % MS,
    r'$fd=\frac{1}{2}mv^2$：$6.0d=\frac{1}{2}(3.0)(4.0)^2$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d, 2),
    r'$fd=\frac{1}{2}mv^2$: $6.0d=\frac{1}{2}(3.0)(4.0)^2$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d, 2)))

m, v, d = 0.025, 70, 0.60
F = 0.5 * m * v * v / d
Q.append(s(T, 2, 2, 3,
    r'射箭時，弓弦在 0.60 m 的距離內推動一支質量為 0.025 kg、原本靜止的箭，箭離弦時的速率為 70 %s。求弓弦對箭的平均力。' % MS,
    r'In archery, the bowstring pushes an arrow of mass 0.025 kg, initially at rest, over a distance of 0.60 m. The arrow leaves the string at 70 %s. Find the average force of the string on the arrow.' % MS,
    r'$F(0.60)=\frac{1}{2}(0.025)(70)^2=%s$ J \quad 1M\\$F=%s$ N \quad 1A' % (sf(0.5 * m * v * v), sf(F)),
    r'$F(0.60)=\frac{1}{2}(0.025)(70)^2=%s$ J \quad 1M\\$F=%s$ N \quad 1A' % (sf(0.5 * m * v * v), sf(F))))

KE1, KE2, v1 = 18, 50, 3.0
m = 2 * KE1 / v1 ** 2
v2 = v1 * math.sqrt(KE2 / KE1)
Q.append(s(T, 2, 3, 4,
    r'一個物體以 3.0 %s 移動時的動能是 18 J。它加速後動能增至 50 J。求物體的質量及新速率。' % MS,
    r'An object moving at 3.0 %s has a kinetic energy of 18 J. After it speeds up, its kinetic energy becomes 50 J. Find the mass of the object and its new speed.' % MS,
    r'$18=\frac{1}{2}m(3.0)^2$ \quad 1M\\$m=%s$ kg \quad 1A\\$50=\frac{1}{2}(%s)v^2$，$v=%s$ %s \quad 1A' % (sf(m, 2), sf(m, 2), sf(v2, 2), MS),
    r'$18=\frac{1}{2}m(3.0)^2$ \quad 1M\\$m=%s$ kg \quad 1A\\$50=\frac{1}{2}(%s)v^2$, $v=%s$ %s \quad 1A' % (sf(m, 2), sf(m, 2), sf(v2, 2), MS)))

Q.append(s(T, 3, 2, 3,
    r'一輛汽車制動期間，動能減少了 36\%。求它的速率減少了百分之幾。',
    r'During braking, the kinetic energy of a car decreases by 36\%. By what percentage does its speed decrease?',
    r'$\dfrac{v^{\prime 2}}{v^2}=0.64$，$v^{\prime}=0.8v$ \quad 1M\\速率減少 20\% \quad 1A',
    r'$\dfrac{v^{\prime 2}}{v^2}=0.64$, $v^{\prime}=0.8v$ \quad 1M\\The speed decreases by 20\% \quad 1A'))

# =====================================================================
# cons — S (13)
# =====================================================================
T = 'cons'

m, h = 0.18, 2.5
KE = m * g * h
Q.append(s(T, 1, 2, 3,
    r'一個質量為 0.18 kg 的蘋果由離地面 2.5 m 的樹枝由靜止落下。%s求蘋果到達地面前一刻的動能。%s' % (NA, G),
    r'An apple of mass 0.18 kg falls from rest from a branch 2.5 m above the ground. %s Find the KE of the apple just before it reaches the ground. %s' % (NAE, GE),
    r'$KE=$ 失去的 $PE=mgh=(0.18)(9.81)(2.5)$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE),
    r'$KE=$ PE lost $=mgh=(0.18)(9.81)(2.5)$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE)))

h = 20
v = math.sqrt(2 * g * h)
Q.append(s(T, 1, 2, 3,
    r'一塊石頭由井口由靜止落下，下落 20 m 後到達水面。%s求石頭到達水面時的速率。%s' % (NA, G),
    r'A stone is dropped from rest at the top of a well and falls 20 m to the water surface. %s Find the speed of the stone on reaching the water. %s' % (NAE, GE),
    r'$mgh=\frac{1}{2}mv^2$ \quad 1M\\$v=\sqrt{2(9.81)(20)}=%s$ %s \quad 1A' % (sf(v), MS),
    r'$mgh=\frac{1}{2}mv^2$ \quad 1M\\$v=\sqrt{2(9.81)(20)}=%s$ %s \quad 1A' % (sf(v), MS)))

v = 3.0
h = v * v / (2 * g)
Q.append(s(T, 1, 2, 3,
    r'一個小球以 3.0 %s 的速率在一條光滑彎曲路軌的最低點向上滾。%s求小球所能升到的最大高度（相對於最低點）。%s' % (MS, NA, G),
    r'A small ball rolls up a smooth curved track from its lowest point at 3.0 %s. %s Find the maximum height the ball can reach (relative to the lowest point). %s' % (MS, NAE, GE),
    r'$\frac{1}{2}mv^2=mgh$ \quad 1M\\$h=\dfrac{3.0^2}{2(9.81)}=%s$ m \quad 1A' % sf(h),
    r'$\frac{1}{2}mv^2=mgh$ \quad 1M\\$h=\dfrac{3.0^2}{2(9.81)}=%s$ m \quad 1A' % sf(h)))

v = 1.5
h = v * v / (2 * g)
Q.append(s(T, 1, 2, 3,
    r'一個擺錘通過最低點時的速率為 1.5 %s。%s求擺錘最高可升至比最低點高多少。%s' % (MS, NA, G),
    r'A pendulum bob passes its lowest point at 1.5 %s. %s Find the maximum height above the lowest point that the bob can rise to. %s' % (MS, NAE, GE),
    r'$mgh=\frac{1}{2}mv^2$ \quad 1M\\$h=\dfrac{1.5^2}{2(9.81)}=%s$ m \quad 1A' % sf(h),
    r'$mgh=\frac{1}{2}mv^2$ \quad 1M\\$h=\dfrac{1.5^2}{2(9.81)}=%s$ m \quad 1A' % sf(h)))

u, h = 4.0, 6.0
v = math.sqrt(u * u + 2 * g * h)
Q.append(s(T, 2, 2, 3,
    r'一個球由離地面 6.0 m 高處以 4.0 %s 的速率被垂直向下拋出。%s求球到達地面前一刻的速率。%s' % (MS, NA, G),
    r'A ball is thrown vertically downwards at 4.0 %s from 6.0 m above the ground. %s Find the speed of the ball just before it reaches the ground. %s' % (MS, NAE, GE),
    r'$\frac{1}{2}v^2=\frac{1}{2}(4.0)^2+(9.81)(6.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS),
    r'$\frac{1}{2}v^2=\frac{1}{2}(4.0)^2+(9.81)(6.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS)))

u, h0 = 10, 2.0
H = h0 + u * u / (2 * g)
Q.append(s(T, 2, 2, 3,
    r'一名學生在離地面 2.0 m 高處把一個球以 10 %s 的速率垂直向上拋出。%s求球所能升到離地面的最大高度。%s' % (MS, NA, G),
    r'A student throws a ball vertically upwards at 10 %s from 2.0 m above the ground. %s Find the maximum height of the ball above the ground. %s' % (MS, NAE, GE),
    r'上升高度 $=\dfrac{10^2}{2(9.81)}=%s$ m \quad 1M\\離地面最大高度 $=2.0+%s=%s$ m \quad 1A' % (sf(u * u / (2 * g)), sf(u * u / (2 * g)), sf(H)),
    r'Rise $=\dfrac{10^2}{2(9.81)}=%s$ m \quad 1M\\Maximum height above ground $=2.0+%s=%s$ m \quad 1A' % (sf(u * u / (2 * g)), sf(u * u / (2 * g)), sf(H))))

Ls, th = 5.0, 20
h = Ls * math.sin(math.radians(th))
v = math.sqrt(2 * g * h)
Q.append(s(T, 2, 2, 3,
    r'一個木塊由一個光滑斜面頂部由靜止滑下。斜面長 5.0 m，與水平成 $20^\circ$。%s求木塊到達斜面底部時的速率。%s' % (NA, G),
    r'A block slides from rest from the top of a smooth incline 5.0 m long, inclined at $20^\circ$ to the horizontal. %s Find the speed of the block at the bottom of the incline. %s' % (NAE, GE),
    r'$h=5.0\sin20^\circ=%s$ m \quad 1M\\$v=\sqrt{2(9.81)(%s)}=%s$ %s \quad 1A' % (sf(h), sf(h), sf(v), MS),
    r'$h=5.0\sin20^\circ=%s$ m \quad 1M\\$v=\sqrt{2(9.81)(%s)}=%s$ %s \quad 1A' % (sf(h), sf(h), sf(v), MS)))

Lp, th = 0.80, 35
h = Lp * (1 - math.cos(math.radians(th)))
v = math.sqrt(2 * g * h)
Q.append(s(T, 2, 2, 3,
    r'一個單擺的擺線長 0.80 m，擺錘在擺線與鉛垂線成 $35^\circ$ 時由靜止釋放。%s求擺錘通過最低點時的速率。%s' % (NA, G),
    r'A simple pendulum has a string of length 0.80 m. The bob is released from rest when the string makes $35^\circ$ with the vertical. %s Find the speed of the bob at the lowest point. %s' % (NAE, GE),
    r'$h=0.80(1-\cos35^\circ)=%s$ m \quad 1M\\$v=\sqrt{2(9.81)(%s)}=%s$ %s \quad 1A' % (sf(h), sf(h), sf(v), MS),
    r'$h=0.80(1-\cos35^\circ)=%s$ m \quad 1M\\$v=\sqrt{2(9.81)(%s)}=%s$ %s \quad 1A' % (sf(h), sf(h), sf(v), MS)))

u, h0, h1 = 4.0, 18, 5.0
v = math.sqrt(u * u + 2 * g * (h0 - h1))
Q.append(s(T, 2, 2, 3,
    r'一架過山車以 4.0 %s 的速率通過離地面 18 m 的山頂，之後沿光滑路軌駛至離地面 5.0 m 的一點。%s求過山車在該點的速率。%s' % (MS, NA, G),
    r'A roller-coaster car passes over a hilltop 18 m above the ground at 4.0 %s, and then moves along a smooth track to a point 5.0 m above the ground. %s Find the speed of the car at that point. %s' % (MS, NAE, GE),
    r'$\frac{1}{2}v^2=\frac{1}{2}(4.0)^2+(9.81)(18-5.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS),
    r'$\frac{1}{2}v^2=\frac{1}{2}(4.0)^2+(9.81)(18-5.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS)))

u, h = 7.0, 1.6
v = math.sqrt(u * u - 2 * g * h)
Q.append(s(T, 2, 2, 3,
    r'一名滑板手以 7.0 %s 的速率通過光滑滑道的最低點，之後沿滑道上升。%s求他升至比最低點高 1.6 m 時的速率。%s' % (MS, NA, G),
    r'A skateboarder passes the lowest point of a smooth ramp at 7.0 %s and then moves up the ramp. %s Find his speed when he is 1.6 m above the lowest point. %s' % (MS, NAE, GE),
    r'$\frac{1}{2}v^2=\frac{1}{2}(7.0)^2-(9.81)(1.6)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS),
    r'$\frac{1}{2}v^2=\frac{1}{2}(7.0)^2-(9.81)(1.6)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS)))

m, KE0, KE1 = 0.60, 90, 30
h = (KE0 - KE1) / (m * g)
Q.append(s(T, 2, 2, 3,
    r'一個質量為 0.60 kg 的球由地面以 90 J 的動能垂直向上拋出。%s求球的動能減至 30 J 時離地面的高度。%s' % (NA, G),
    r'A ball of mass 0.60 kg is thrown vertically upwards from the ground with 90 J of KE. %s Find its height above the ground when its KE has decreased to 30 J. %s' % (NAE, GE),
    r'$mgh=90-30=60$ J \quad 1M\\$h=\dfrac{60}{(0.60)(9.81)}=%s$ m \quad 1A' % sf(h),
    r'$mgh=90-30=60$ J \quad 1M\\$h=\dfrac{60}{(0.60)(9.81)}=%s$ m \quad 1A' % sf(h)))

H = 9.0
h = H / 3
v = math.sqrt(2 * g * (H - h))
Q.append(s(T, 3, 3, 4,
    r'一個球由離地面 9.0 m 高處由靜止落下。%s以地面為參考水平，求球的動能等於重力勢能兩倍時離地面的高度，以及此時的速率。%s' % (NA, G),
    r'A ball is dropped from rest from 9.0 m above the ground. %s Taking the ground as the reference level, find the height of the ball above the ground when its KE is twice its gravitational PE, and its speed at that moment. %s' % (NAE, GE),
    r'$KE+PE=mg(9.0)$，$KE=2PE$，所以 $3mgh=mg(9.0)$ \quad 1M\\$h=%s$ m \quad 1A\\$v=\sqrt{2(9.81)(9.0-3.0)}=%s$ %s \quad 1A' % (sf(h, 2), sf(v), MS),
    r'$KE+PE=mg(9.0)$ and $KE=2PE$, so $3mgh=mg(9.0)$ \quad 1M\\$h=%s$ m \quad 1A\\$v=\sqrt{2(9.81)(9.0-3.0)}=%s$ %s \quad 1A' % (sf(h, 2), sf(v), MS)))

m1, m2, h = 1.5, 0.50, 0.60
v = math.sqrt(2 * m2 * g * h / (m1 + m2))
Q.append(s(T, 3, 3, 4,
    r'質量為 1.5 kg 的小車放在光滑水平桌面上，以輕繩跨過光滑滑輪與一個質量為 0.50 kg 的懸掛砝碼相連。系統由靜止釋放。%s求砝碼下降 0.60 m 時的速率。%s' % (NA, G),
    r'A trolley of mass 1.5 kg on a smooth horizontal table is connected by a light string over a smooth pulley to a hanging mass of 0.50 kg. The system is released from rest. %s Find the speed of the hanging mass when it has fallen 0.60 m. %s' % (NAE, GE),
    r'砝碼失去的 $PE=(0.50)(9.81)(0.60)=%s$ J \quad 1M\\$%s=\frac{1}{2}(1.5+0.50)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(m2 * g * h), sf(m2 * g * h), sf(v), MS),
    r'PE lost by the hanging mass $=(0.50)(9.81)(0.60)=%s$ J \quad 1M\\$%s=\frac{1}{2}(1.5+0.50)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(m2 * g * h), sf(m2 * g * h), sf(v), MS)))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('ke', 'MC'): 17, ('ke', 'SQ'): 10, ('ke', 'S'): 7,
                           ('cons', 'MC'): 33, ('cons', 'SQ'): 20, ('cons', 'S'): 13}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert not any('{W%d}' % k in q['why_zh'] + q['why_en'] for k in (1, 2, 3)), i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    # 重算關鍵數值
    assert sf(0.5 * 0.45 * 18 ** 2) == '72.9'
    assert sf(math.sqrt(2 * g * 7.2)) == '11.9'
    assert sf(math.sqrt(2 * g * 18)) == '18.8'
    assert sf(math.sqrt(25 + 2 * g * 12)) == '16.1'
    assert sf(12 + 64 / (2 * g)) == '15.3'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
