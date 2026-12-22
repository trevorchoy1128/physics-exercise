# B3 新題（批次 B3-b3）：牛頓第二定律（F = ma，先求合力，包括反向的阻力）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'n2': {'zh': '牛頓第二定律', 'en': "Newton's second law"}}
T = 'n2'
G = 9.81


# ---------------- 數字格式 ----------------
def sf(x, n=2):
    """x 取 n 位有效數字（ROUND_HALF_UP，保留尾 0）。"""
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


def sci(x, n=2):
    """科學記數 a\\times10^{b}（不含 $），ROUND_HALF_UP。"""
    from decimal import Decimal, ROUND_HALF_UP
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def S(_t, **kw):
    """把 @名@ 換成數值。"""
    for k, v in kw.items():
        _t = _t.replace('@%s@' % k, str(v))
    assert '@' not in _t, _t
    return _t


U1 = r'm s$^{-1}$'
U2 = r'm s$^{-2}$'
M1 = r'\,\mathrm{m\,s^{-1}}'
M2 = r'\,\mathrm{m\,s^{-2}}'


def q2(x, n=2):
    return '%s %s' % (sf(x, n), U2)


def q1(x, n=2):
    return '%s %s' % (sf(x, n), U1)


def qN(x, n=2):
    return '%s N' % sf(x, n)


def qNs(x, n=2):
    return '$%s$ N' % sci(x, n)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>=Stealth]'
END = r'\end{tikzpicture}'


def tx(L, t):
    return t if isinstance(t, str) else (t[0] if L == 'zh' else t[1])


def ground(x0, x1, y=0.0, water=False):
    if water:
        return (r'\draw[thick] plot[domain=%.3f:%.3f,samples=120,smooth] (\x,{%.3f+0.05*sin(\x*720)});' % (x0, x1, y) +
                r'\draw[gray] plot[domain=%.3f:%.3f,samples=120,smooth] (\x,{%.3f+0.04*sin(\x*720+90)});' % (x0 + 0.1, x1 - 0.1, y - 0.22))
    b = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y, x1, y)
    x = x0 + 0.1
    while x < x1 - 0.1:
        b += r'\draw[gray] (%.3f,%.3f) -- ++(-0.15,-0.15);' % (x + 0.15, y)
        x += 0.3
    return b


# 各物體：(畫法, 半寬, 高, 力的預設高度)
def body(kind, lab=''):
    if kind == 'box':
        return (r'\draw[thick,fill=white] (-0.8,0) rectangle (0.8,1.0); \node at (0,0.5) {%s};' % lab, 0.8, 1.0, 0.5)
    if kind == 'puck':
        return (r'\draw[thick,fill=gray!30] (-0.45,0) rectangle (0.45,0.3); \node[above] at (0,0.3) {%s};' % lab, 0.45, 0.3, 0.15)
    if kind == 'car':
        b = (r'\draw[thick,fill=white] (-1.0,0.2) rectangle (1.0,0.75);'
             r'\draw[thick,fill=white] (-0.6,0.75) -- (-0.4,1.15) -- (0.35,1.15) -- (0.6,0.75);'
             r'\draw[thick,fill=white] (-0.6,0.2) circle (0.2) (0.6,0.2) circle (0.2);')
        b += r'\node[font=\footnotesize] at (0,0.47) {%s};' % lab
        return (b, 1.0, 1.15, 0.47)
    if kind == 'truck':
        b = (r'\draw[thick,fill=white] (-1.3,0.25) rectangle (0.6,1.25);'
             r'\draw[thick,fill=white] (0.6,0.25) -- (0.6,1.0) -- (1.0,1.0) -- (1.2,0.65) -- (1.2,0.25) -- cycle;'
             r'\draw[thick,fill=white] (-0.85,0.22) circle (0.22) (0.75,0.22) circle (0.22);')
        b += r'\node[font=\footnotesize] at (-0.35,0.75) {%s};' % lab
        return (b, 1.25, 1.25, 0.6)
    if kind == 'plane':
        b = (r'\draw[thick,fill=white] (-1.4,0.55) -- (1.1,0.55) to[out=0,in=-90] (1.45,0.8) to[out=90,in=0] (1.1,1.05) -- (-1.1,1.05) -- (-1.4,1.6) -- (-1.65,1.6) -- (-1.55,0.8) -- cycle;'
             r'\draw[thick,fill=white] (-0.3,0.75) -- (0.35,0.75) -- (-0.15,0.35) -- (-0.45,0.35) -- cycle;'
             r'\draw[thick] (0.6,0.55) -- (0.6,0.25) (-0.7,0.55) -- (-0.7,0.25); \draw[thick,fill=white] (0.6,0.14) circle (0.12) (-0.7,0.14) circle (0.12);')
        return (b, 1.65, 1.6, 0.8)
    if kind == 'cart':
        b = (r'\draw[thick,fill=white] (-0.7,0.2) rectangle (0.7,0.65);'
             r'\draw[thick,fill=white] (-0.42,0.12) circle (0.12) (0.42,0.12) circle (0.12);')
        b += r'\node[font=\footnotesize] at (0,0.42) {%s};' % lab
        return (b, 0.7, 0.65, 0.42)
    if kind == 'sled':
        b = (r'\draw[thick,fill=white] (-0.8,0.18) rectangle (0.8,0.6);'
             r'\draw[thick] (-0.9,0.03) -- (0.8,0.03) to[out=0,in=-90] (0.95,0.2);'
             r'\draw[thick] (-0.5,0.03) -- (-0.5,0.18) (0.5,0.03) -- (0.5,0.18);')
        b += r'\node[font=\footnotesize] at (0,0.39) {%s};' % lab
        return (b, 0.95, 0.6, 0.39)
    if kind == 'kayak':
        b = (r'\draw[thick,fill=white] (-1.25,0.3) -- (1.25,0.3) -- (0.85,-0.05) -- (-0.85,-0.05) -- cycle;'
             r'\draw[thick] (0,0.3) -- (0,0.72) (0,0.88) circle (0.14); \draw[thick] (-0.55,0.12) -- (0.55,0.95);')
        b += r'\node[font=\footnotesize] at (0.55,0.12) {%s};' % lab
        return (b, 1.15, 0.95, 0.18)
    if kind == 'boat':
        b = (r'\draw[thick,fill=white] (-1.1,0.5) -- (1.15,0.5) -- (0.8,-0.05) -- (-1.0,-0.05) -- cycle;'
             r'\draw[thick,fill=white] (-0.6,0.5) rectangle (0.2,0.85);')
        b += r'\node[font=\footnotesize] at (0,0.24) {%s};' % lab
        return (b, 1.05, 0.85, 0.24)
    raise ValueError(kind)


def hfig(L, kind, forces, lab='', vel=None, water=False, note=True, alen=1.5, W=None):
    """水平力圖。forces=[(方向 ±1, 標籤, y 或 None)]；標籤可為 (中, 英)。vel=(標籤, 方向)。"""
    b0, hw, h, yd = body(kind, lab)
    W = W or (hw + alen + 1.6)
    b = PIC + ground(-W, W, 0.0, water=water or kind in ('boat', 'kayak')) + b0
    for fc in forces:
        d, t, y = fc[:3]
        y = yd if y is None else y
        x0 = d * hw
        x1 = x0 + d * alen
        pos = 'right' if d > 0 else 'left'
        if y < 0.3:
            pos = 'above ' + pos
        if len(fc) > 3:
            pos = fc[3]
        b += r'\draw[very thick,->] (%.3f,%.3f) -- (%.3f,%.3f) node[%s,inner sep=2pt] {%s};' % (x0, y, x1, y, pos, tx(L, t))
    if vel:
        t, d = vel
        vy = max(h + 0.45, 1.1)
        b += r'\draw[thick,->] (%.3f,%.3f) -- (%.3f,%.3f) node[%s,inner sep=2pt] {%s};' % (-0.45 * d, vy, 0.45 * d, vy, 'right' if d > 0 else 'left', tx(L, t))
    b += END
    if note:
        nt = {'zh': '（圖中只顯示水平方向的力）', 'en': '(Only the horizontal forces are shown.)'}[L]
        b = b.replace(END, r'\node[font=\footnotesize] at (0,-0.55) {%s};' % nt + END)
    return b


def vfig(L, kind, up=(), down=(), lab='', vel=None):
    """豎直力圖。up/down=[標籤]。kind: 'rocket' / 'box' / 'man'。"""
    if kind == 'rocket':
        b = PIC + (r'\draw[thick,fill=white] (-0.3,-0.9) rectangle (0.3,0.6); \draw[thick,fill=white] (-0.3,0.6) -- (0,1.15) -- (0.3,0.6);'
                   r'\draw[thick,fill=white] (-0.3,-0.9) -- (-0.55,-1.15) -- (-0.3,-0.5); \draw[thick,fill=white] (0.3,-0.9) -- (0.55,-1.15) -- (0.3,-0.5);')
        top, bot, hw = 1.15, -0.9, 0.3
    elif kind == 'man':
        b = PIC + (r'\draw[thick] (0,0.75) circle (0.22); \draw[thick] (0,0.53) -- (0,-0.35) (-0.4,0.25) -- (0,0.35) -- (0.4,0.25) (0,-0.35) -- (-0.25,-0.9) (0,-0.35) -- (0.25,-0.9);')
        top, bot, hw = 0.97, -0.9, 0.4
    elif kind == 'balloon':
        b = PIC + (r'\draw[thick,fill=white] (0,0.45) circle (0.65); \draw[thick] (-0.35,-0.1) -- (-0.2,-0.6) (0.35,-0.1) -- (0.2,-0.6);'
                   r'\draw[thick,fill=white] (-0.25,-0.6) rectangle (0.25,-0.9);')
        top, bot, hw = 1.1, -0.9, 0.65
    else:
        b = PIC + r'\draw[thick,fill=white] (-0.7,-0.5) rectangle (0.7,0.5);'
        top, bot, hw = 0.5, -0.5, 0.7
    if lab:
        b += r'\node[right,inner sep=4pt] at (%.2f,0) {%s};' % (hw + 0.1, lab)
    n = len(up)
    for i, t in enumerate(up):
        x = 0 if n == 1 else (-0.18 + 0.36 * i)
        b += r'\draw[very thick,->] (%.2f,%.2f) -- (%.2f,%.2f) node[above,inner sep=2pt] {%s};' % (x, top, x, top + 1.2, tx(L, t))
    n = len(down)
    for i, t in enumerate(down):
        x = 0 if n == 1 else (-0.18 + 0.36 * i)
        lab_pos = 'below' if n == 1 else ('below left' if i == 0 else 'below right')
        b += r'\draw[very thick,->] (%.2f,%.2f) -- (%.2f,%.2f) node[%s,inner sep=2pt] {%s};' % (x, bot, x, bot - 1.2, lab_pos, tx(L, t))
    if vel:
        t, d = vel
        b += r'\draw[thick,->] (%.2f,%.2f) -- (%.2f,%.2f) node[%s,inner sep=2pt] {%s};' % (-hw - 1.0, -0.4 * d, -hw - 1.0, 0.4 * d, 'above' if d > 0 else 'below', tx(L, t))
    return b + END


def graph(L, xlab, ylab, xmax, ymax, xstep, ystep, lines=(), xt=1, yt=1, c=0.5, curves=(), marks=(), dots=(), sub=1):
    """方格線圖（方格正方形）。每 xstep / ystep 一格，邊長 c cm。xt / yt：每幾格標一個數字。
    lines=[[(x,y),...], ...]；curves=[TikZ plot 指令(資料座標)]；dots=[(x,y)] 數據點。"""
    nx, ny = int(round(xmax / xstep)), int(round(ymax / ystep))
    X = lambda x: x / xstep * c
    Y = lambda y: y / ystep * c
    W, H = nx * c, ny * c
    b = PIC
    b += r'\draw[gray!45,line width=0.3pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[thick,->] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.5, tx(L, xlab))
    b += r'\draw[thick,->] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.5, tx(L, ylab))
    b += r'\node[below left,inner sep=2pt] at (0,0) {0};'
    def _dp(inc):
        t = '%g' % round(inc, 6)
        return len(t.split('.')[1]) if '.' in t else 0
    dx, dy = _dp(xstep * xt), _dp(ystep * yt)
    for i in range(xt, nx + 1, xt):
        v = i * xstep
        b += r'\node[below,inner sep=3pt] at (%.3f,0) {%s};' % (X(v), '%.*f' % (dx, v))
    for j in range(yt, ny + 1, yt):
        v = j * ystep
        b += r'\node[left,inner sep=3pt] at (0,%.3f) {%s};' % (Y(v), '%.*f' % (dy, v))
    for ln in lines:
        b += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in ln) + ';'
    for cv in curves:
        b += cv(X, Y)
    for x, y in dots:
        b += r'\draw[thick] (%.3f,%.3f) +(-0.09,-0.09) -- +(0.09,0.09) +(-0.09,0.09) -- +(0.09,-0.09);' % (X(x), Y(y))
    for x, y, t, pos in marks:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), tx(L, t))
    return b + END


def table(rows, cw=1.5, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    if isinstance(cw, (int, float)):
        cw = [cw] * (ncol - 1)
    W = hw + sum(cw)
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    x = hw
    xs = []
    for c in range(ncol - 1):
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
        xs.append(x + cw[c] / 2)
        x += cw[c]
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (xs[c], y, v)
    return b + END


def tfig(zh_rows, en_rows, **k):
    return {'fig_zh': table(zh_rows, **k), 'fig_en': table(en_rows, **k)}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


VT = (('$v$ / m s$^{-1}$', '$v$ / m s$^{-1}$'), ('$t$ / s', '$t$ / s'))


def vtg(L, xmax, ymax, xstep, ystep, lines, **k):
    return graph(L, VT[1], VT[0], xmax, ymax, xstep, ystep, lines, **k)


def gates(L, gl=('光閘 X', 'light gate X'), gr=('光閘 Y', 'light gate Y'), dist=None):
    """氣墊導軌＋滑車＋兩個光閘＋力感應器。"""
    b = PIC + r'\draw[thick,fill=gray!15] (-0.5,-0.25) rectangle (9.0,0);'
    b += r'\node[below,font=\footnotesize] at (4.25,-0.3) {%s};' % tx(L, ('氣墊導軌', 'air track'))
    b += r'\draw[thick,fill=white] (0.3,0) -- (0.5,0.45) -- (1.7,0.45) -- (1.9,0) -- cycle;'
    b += r'\node[font=\footnotesize] at (1.1,0.75) {%s};' % tx(L, ('滑車', 'glider'))
    b += r'\draw[thick,fill=white] (2.1,0.1) rectangle (2.7,0.4); \draw (1.9,0.25) -- (2.1,0.25);'
    b += r'\draw (2.7,0.25) -- (3.3,0.25); \draw[very thick,->] (3.3,0.25) -- (3.9,0.25);'
    b += r'\node[above,font=\footnotesize,align=center] at (2.4,0.45) {%s};' % tx(L, ('力感應器', 'force\\\\sensor'))
    for x, t in ((5.0, gl), (7.6, gr)):
        b += r'\draw[thick] (%.2f,0) -- (%.2f,1.1) -- (%.2f,1.1) -- (%.2f,0);' % (x - 0.25, x - 0.25, x + 0.25, x + 0.25)
        b += r'\node[above,font=\footnotesize] at (%.2f,1.1) {%s};' % (x, tx(L, t))
    if dist:
        b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (5.0,-0.95) -- (7.6,-0.95) node[midway,below,inner sep=2pt] {%s};' % dist
        b += r'\draw[gray] (5.0,-0.3) -- (5.0,-1.05) (7.6,-0.3) -- (7.6,-1.05);'
    return b + END


def runway(L, sensor=True):
    """傾斜跑道（右端墊高以補償摩擦）上的小車，以力感應器沿跑道向下拉動；運動感應器量加速度。"""
    ang = math.degrees(math.atan(0.6 / 8.0))
    b = PIC + r'\draw[thick] (-0.3,0) -- (8.4,0); \draw[thick] (0,0) -- (8.0,0.6) -- (8.0,0);'
    b += r'\begin{scope}[shift={(4.0,0.3)},rotate=%.3f]' % ang
    b += r'\draw[thick,fill=white] (-0.6,0.24) rectangle (0.6,0.6); \draw[thick,fill=white] (-0.35,0.12) circle (0.12) (0.35,0.12) circle (0.12);'
    b += r'\draw[thick,fill=white] (-1.3,0.25) rectangle (-0.85,0.5); \draw (-0.85,0.37) -- (-0.6,0.37); \draw (-1.3,0.37) -- (-1.9,0.37);'
    b += r'\draw[very thick,->] (-1.9,0.37) -- (-2.7,0.37);'
    b += r'\end{scope}'
    b += r'\draw[thick,fill=white] (7.35,0.56) rectangle (7.65,0.95);'
    b += r'\node[font=\footnotesize,left] at (3.3,1.05) {%s};' % tx(L, ('力感應器', 'force sensor'))
    b += r'\node[font=\footnotesize] at (4.1,1.3) {%s};' % tx(L, ('小車', 'trolley'))
    b += r'\node[font=\footnotesize,left] at (1.25,0.42) {%s};' % tx(L, ('拉', 'pull'))
    b += r'\node[above,font=\footnotesize] at (7.5,0.95) {%s};' % tx(L, ('運動感應器', 'motion sensor'))
    b += r'\node[below,font=\footnotesize] at (4,-0.05) {%s};' % tx(L, ('跑道（一端墊高）', 'runway (one end raised)'))
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    assert len(opts) == 3
    opts.insert(pos, correct)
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


def sh(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# ======================= MC 易 =======================
# MC1
m, F, f = 12.0, 45.0, 9.0
a = (F - f) / m
Q.append(mc(1,
    S(r'一名顧客以 @F@ N 的水平力推動一輛 @m@ kg 的手推車，手推車在水平地面上加速前進，所受的摩擦力為 @f@ N。手推車的加速度是多少？', F=sf(F), m=sf(m), f=sf(f)),
    S(r'A shopper pushes a @m@ kg trolley with a horizontal force of @F@ N. The trolley accelerates along a horizontal floor and the friction acting on it is @f@ N. What is the acceleration of the trolley?', F=sf(F), m=sf(m), f=sf(f)),
    q2(a), [q2(F / m), q2((F + f) / m), q2(f / m)], 'A',
    S(r'合力 $=@F@-@f@=@n@$ N，$a=\dfrac{@n@}{@m@}=@a@@U@$。B：漏了摩擦力（$@F@\div@m@$）；C：把摩擦力加上去；D：只用摩擦力計算。', F=sf(F), f=sf(f), n=sf(F - f), m=sf(m), a=sf(a), U=M2),
    S(r'Net force $=@F@-@f@=@n@$ N, $a=\dfrac{@n@}{@m@}=@a@@U@$. B ignores friction ($@F@\div@m@$); C adds the friction; D uses the friction alone.', F=sf(F), f=sf(f), n=sf(F - f), m=sf(m), a=sf(a), U=M2),
    **figs(hfig, 'cart', [(1, '45 N', None), (-1, ('摩擦力 9.0 N', 'friction 9.0 N'), 0.1)], lab='12 kg')))

# MC2
Q.append(mc(1,
    r'牛頓 (N) 是力的單位。以下哪一項與 1 N 相等？',
    r'The newton (N) is the unit of force. Which of the following is equivalent to 1 N?',
    r'1 kg m s$^{-2}$', [r'1 kg m s$^{-1}$', r'1 kg s$^{-2}$', r'1 kg$^{-1}$ m s$^{-2}$'], 'B',
    r'由 $F=ma$，力的單位 $=$ kg $\times$ m s$^{-2}$。A 是質量乘速度的單位；C 漏了 m；D 把 kg 放錯在分母。',
    r'From $F=ma$, the unit of force is kg $\times$ m s$^{-2}$. A is the unit of mass $\times$ velocity; C misses the metre; D wrongly puts kg in the denominator.'))

# MC3
m, F, f = 25.0, 60.0, 15.0
a = (F - f) / m
Q.append(mc(1,
    S(r'一個小孩以一條水平的繩拉動雪橇，繩的張力為 @F@ N。雪橇的質量為 @m@ kg，雪地對雪橇的阻力為 @f@ N。雪橇的加速度是多少？', F=sf(F), m=sf(m), f=sf(f)),
    S(r'A child pulls a sledge with a horizontal rope. The tension in the rope is @F@ N. The sledge has a mass of @m@ kg and the resistance from the snow on the sledge is @f@ N. What is the acceleration of the sledge?', F=sf(F), m=sf(m), f=sf(f)),
    q2(a), [q2(F / m), q2((F + f) / m), q2(f / m)], 'C',
    S(r'合力 $=@F@-@f@=@n@$ N，$a=\dfrac{@n@}{@m@}=@a@@U@$。A 漏了阻力；B 把阻力加到拉力上；D 只用阻力。', F=sf(F), f=sf(f), n=sf(F - f), m=sf(m), a=sf(a), U=M2),
    S(r'Net force $=@F@-@f@=@n@$ N, $a=\dfrac{@n@}{@m@}=@a@@U@$. A ignores the resistance; B adds the resistance to the tension; D uses the resistance alone.', F=sf(F), f=sf(f), n=sf(F - f), m=sf(m), a=sf(a), U=M2)))

# MC4
m, f = 0.16, 0.24
a = f / m
Q.append(mc(1,
    S(r'一個 @m@ kg 的冰球在水平冰面上向右滑行。冰球只受一個水平力：@f@ N 的摩擦力。冰球的加速度是多少？', m=sf(m), f=sf(f)),
    S(r'An ice puck of mass @m@ kg slides to the right on horizontal ice. The only horizontal force on it is a friction of @f@ N. What is the acceleration of the puck?', m=sf(m), f=sf(f)),
    ('%s，向左' % q2(a), '%s to the left' % q2(a)),
    [('%s，向右' % q2(a), '%s to the right' % q2(a)), ('%s，向左' % q2(m / f), '%s to the left' % q2(m / f)),
     ('%s，向左' % q2(m * f), '%s to the left' % q2(m * f))], 'D',
    S(r'$a=\dfrac{F}{m}=\dfrac{@f@}{@m@}=@a@@U@$；摩擦力向左（與運動方向相反），所以加速度向左，冰球在減速。A 方向錯；B 把 $m\div F$；C 把 $m\times F$。', f=sf(f), m=sf(m), a=sf(a), U=M2),
    S(r'$a=\dfrac{F}{m}=\dfrac{@f@}{@m@}=@a@@U@$. Friction acts to the left (opposite to the motion), so the acceleration is to the left and the puck slows down. A has the wrong direction; B uses $m\div F$; C uses $m\times F$.', f=sf(f), m=sf(m), a=sf(a), U=M2)))

# MC5
m, F, f = 90.0, 135.0, 45.0
a = (F - f) / m
Q.append(mc(1,
    S(r'一艘獨木舟連划艇者的總質量為 @m@ kg。划艇者划槳時，獨木舟受 @F@ N 的向前推力，而水對獨木舟的阻力為 @f@ N。獨木舟的加速度是多少？', m=sf(m), F=sf(F, 3), f=sf(f)),
    S(r'A kayak and its paddler have a total mass of @m@ kg. When the paddler paddles, the kayak gets a forward force of @F@ N and the water resistance on it is @f@ N. What is the acceleration of the kayak?', m=sf(m), F=sf(F, 3), f=sf(f)),
    q2(a), [q2(F / m), q2((F + f) / m), q2(f / m)], 'A',
    S(r'合力 $=@F@-@f@=@n@$ N，$a=\dfrac{@n@}{@m@}=@a@@U@$。B 漏了阻力；C 把阻力加上；D 只用阻力。', F=sf(F, 3), f=sf(f), n=sf(F - f), m=sf(m), a=sf(a), U=M2),
    S(r'Net force $=@F@-@f@=@n@$ N, $a=\dfrac{@n@}{@m@}=@a@@U@$. B ignores the resistance; C adds it; D uses the resistance alone.', F=sf(F, 3), f=sf(f), n=sf(F - f), m=sf(m), a=sf(a), U=M2),
    **figs(hfig, 'kayak', [(1, ('推力 135 N', 'forward force 135 N'), None), (-1, ('阻力 45 N', 'resistance 45 N'), None)], lab='90 kg')))

# MC6
m, a = 1200.0, 2.5
Q.append(mc(1,
    S(r'一輛 @m@ kg 的汽車在水平直路上以 @a@ @U@ 加速。作用於汽車的合力是多少？', m=sf(m, 2), a=sf(a), U=U2),
    S(r'A car of mass @m@ kg accelerates at @a@ @U@ along a straight horizontal road. What is the net force acting on the car?', m=sf(m, 2), a=sf(a), U=U2),
    qN(m * a), [qN(m / a), qNs(m * G), qNs(a / m)], 'B',
    S(r'$F=ma=@m@\times@a@=@F@$ N。A 用了 $m\div a$；C 是汽車的重量 $mg$，不是合力；D 用了 $a\div m$。', m=sf(m, 2), a=sf(a), F=sf(m * a)),
    S(r'$F=ma=@m@\times@a@=@F@$ N. A uses $m\div a$; C is the weight $mg$ of the car, not the net force; D uses $a\div m$.', m=sf(m, 2), a=sf(a), F=sf(m * a))))

# MC7
Q.append(mc(1,
    r'物體 P 的質量為 $2m$，物體 Q 的質量為 $m$。兩物體各受相同的合力作用。P 的加速度與 Q 的加速度之比 $a_P : a_Q$ 是多少？',
    r'Object P has a mass of $2m$ and object Q has a mass of $m$. Each is acted on by the same net force. What is the ratio of the acceleration of P to that of Q, $a_P : a_Q$?',
    '1 : 2', ['2 : 1', '1 : 1', '1 : 4'], 'C',
    r'合力相同時 $a=\dfrac{F}{m}\propto\dfrac{1}{m}$，所以 $a_P : a_Q=\dfrac{1}{2m}:\dfrac{1}{m}=1:2$。A 把加速度當作與質量成正比；B 以為力相同加速度便相同；D 把比例平方了。',
    r'For the same net force, $a=\dfrac{F}{m}\propto\dfrac{1}{m}$, so $a_P : a_Q=\dfrac{1}{2m}:\dfrac{1}{m}=1:2$. A treats acceleration as proportional to mass; B thinks the same force gives the same acceleration; D squares the ratio.'))

# MC8
m, a, f = 0.40, 1.5, 0.20
F = m * a + f
Q.append(mc(1,
    S(r'一架 @m@ kg 的電動玩具車在水平地面上以 @a@ @U@ 加速，所受的總阻力為 @f@ N。玩具車的向前驅動力是多少？', m=sf(m), a=sf(a), f=sf(f), U=U2),
    S(r'An electric toy car of mass @m@ kg accelerates at @a@ @U@ on horizontal ground. The total resistance on it is @f@ N. What is the forward driving force on the toy car?', m=sf(m), a=sf(a), f=sf(f), U=U2),
    qN(F), [qN(m * a), qN(m * a - f), qN(m / a)], 'D',
    S(r'$F-f=ma$，$F=@m@\times@a@+@f@=@ma@+@f@=@F@$ N。A 只計 $ma$（那是合力）；B 把阻力減去；C 用了 $m\div a$。', m=sf(m), a=sf(a), f=sf(f), ma=sf(m * a), F=sf(F)),
    S(r'$F-f=ma$, $F=@m@\times@a@+@f@=@ma@+@f@=@F@$ N. A gives only $ma$ (the net force); B subtracts the resistance; C uses $m\div a$.', m=sf(m), a=sf(a), f=sf(f), ma=sf(m * a), F=sf(F))))

# MC9
F1, a1, F2 = 6.0, 2.0, 15.0
m = F1 / a1
Q.append(mc(1,
    S(r'一個物體受 @F1@ N 的合力時，加速度為 @a1@ @U@。若作用於同一物體的合力增至 @F2@ N，它的加速度是多少？', F1=sf(F1), a1=sf(a1), F2=sf(F2), U=U2),
    S(r'When a net force of @F1@ N acts on an object, its acceleration is @a1@ @U@. If the net force on the same object is increased to @F2@ N, what is its acceleration?', F1=sf(F1), a1=sf(a1), F2=sf(F2), U=U2),
    q2(F2 / m), [q2(F2 / a1), q2(a1), q2(F2 * a1)], 'A',
    S(r'質量 $m=\dfrac{@F1@}{@a1@}=@m@$ kg，$a=\dfrac{@F2@}{@m@}=@a@@U@$。B 把 $F\div a$ 當作新加速度；C 以為加速度不變；D 用了 $F\times a$。', F1=sf(F1), a1=sf(a1), m=sf(m), F2=sf(F2), a=sf(F2 / m), U=M2),
    S(r'Mass $m=\dfrac{@F1@}{@a1@}=@m@$ kg, $a=\dfrac{@F2@}{@m@}=@a@@U@$. B takes $F\div a$ as the new acceleration; C assumes the acceleration is unchanged; D uses $F\times a$.', F1=sf(F1), a1=sf(a1), m=sf(m), F2=sf(F2), a=sf(F2 / m), U=M2)))

# MC10
m, F = 0.25, 6.0
W_ = m * G
a = (F - W_) / m
Q.append(mc(1,
    S(r'一枚 @m@ kg 的煙花火箭豎直升空。在升空的一刻，向上的推力為 @F@ N，空氣阻力可略去不計。火箭在該刻的加速度是多少？（取 $g=9.81$ @U@）', m=sf(m), F=sf(F), U=U2),
    S(r'A firework rocket of mass @m@ kg is launched vertically. At the moment of lift-off, the upward thrust is @F@ N and air resistance is negligible. What is the acceleration of the rocket at that moment? (Take $g=9.81$ @U@.)', m=sf(m), F=sf(F), U=U2),
    q2(a), [q2(F / m), q2((F + W_) / m), q2(a / 10)], 'B',
    S(r'重量 $W=@m@\times9.81=@W@$ N，合力 $=@F@-@W@=@n@$ N，$a=\dfrac{@n@}{@m@}=@a@@U@$。A 漏了重量；C 把重量加上；D 小數點錯了一位。', m=sf(m), W=sf(W_, 3), F=sf(F), n=sf(F - W_, 3), a=sf(a), U=M2),
    S(r'Weight $W=@m@\times9.81=@W@$ N, net force $=@F@-@W@=@n@$ N, $a=\dfrac{@n@}{@m@}=@a@@U@$. A ignores the weight; C adds the weight; D is out by a factor of 10.', m=sf(m), W=sf(W_, 3), F=sf(F), n=sf(F - W_, 3), a=sf(a), U=M2),
    **figs(vfig, 'rocket', up=[('推力 6.0 N', 'thrust 6.0 N')], down=[('重量 $W$', 'weight $W$')], lab='0.25 kg')))

# MC11
Q.append(mc(1,
    r'一輛質量為 $m$ 的小車受合力 $F$ 作用，加速度為 $a$。以下哪一項改變會使小車的加速度變為 $\dfrac{a}{2}$？',
    r'A trolley of mass $m$ has an acceleration $a$ under a net force $F$. Which of the following changes would make the acceleration of the trolley become $\dfrac{a}{2}$?',
    (r'合力不變，質量變為 $2m$', r'keep the net force the same and make the mass $2m$'),
    [(r'質量不變，合力變為 $2F$', r'keep the mass the same and make the net force $2F$'),
     (r'合力不變，質量變為 $\dfrac{m}{2}$', r'keep the net force the same and make the mass $\dfrac{m}{2}$'),
     (r'合力變為 $2F$，質量變為 $2m$', r'make the net force $2F$ and the mass $2m$')], 'C',
    r'$a=\dfrac{F}{m}$。合力 $F$ 不變、質量變為 $2m$ 時 $a\to\dfrac{a}{2}$。A 使加速度加倍；B 使加速度加倍；D 中 $\dfrac{2F}{2m}=a$，加速度不變。',
    r'$a=\dfrac{F}{m}$. With $F$ unchanged and the mass $2m$, $a\to\dfrac{a}{2}$. A and B both double the acceleration; in D, $\dfrac{2F}{2m}=a$, so the acceleration is unchanged.'))

# MC12
m, a = 4.0e5, 0.30
Q.append(mc(1,
    S(r'一列總質量為 $@m@$ kg 的火車在平直路軌上以 @a@ @U@ 加速。作用於火車的合力是多少？', m=sci(m), a=sf(a), U=U2),
    S(r'A train of total mass $@m@$ kg accelerates at @a@ @U@ along a straight horizontal track. What is the net force on the train?', m=sci(m), a=sf(a), U=U2),
    qNs(m * a), [qNs(m / a), qNs(m * a / 10), qNs(a / m)], 'D',
    S(r'$F=ma=(@m@)\times@a@=@F@$ N。A 用了 $m\div a$；B 計算時錯了一個 10 的次方；C 用了 $a\div m$。', m=sci(m), a=sf(a), F=sci(m * a)),
    S(r'$F=ma=(@m@)\times@a@=@F@$ N. A uses $m\div a$; B is out by a power of ten; C uses $a\div m$.', m=sci(m), a=sf(a), F=sci(m * a))))

# MC13
m, F, f = 75.0, 180.0, 60.0
a = (F - f) / m
Q.append(mc(1,
    S(r'一名單車手連單車的總質量為 @m@ kg。他在水平路面上踏單車，向前的力為 @F@ N，而空氣阻力及路面摩擦的總阻力為 @f@ N。單車的加速度是多少？', m=sf(m), F=sf(F, 3), f=sf(f)),
    S(r'A cyclist and his bicycle have a total mass of @m@ kg. On a horizontal road, the forward force is @F@ N and the total resistance from air and the road is @f@ N. What is the acceleration of the bicycle?', m=sf(m), F=sf(F, 3), f=sf(f)),
    q2(a), [q2(F / m), q2((F + f) / m), q2(f / m)], 'A',
    S(r'合力 $=@F@-@f@=@n@$ N，$a=\dfrac{@n@}{@m@}=@a@@U@$。B 漏了阻力；C 把阻力加上；D 只用阻力。', F=sf(F, 3), f=sf(f), n=sf(F - f, 3), m=sf(m), a=sf(a), U=M2),
    S(r'Net force $=@F@-@f@=@n@$ N, $a=\dfrac{@n@}{@m@}=@a@@U@$. B ignores the resistance; C adds it; D uses the resistance alone.', F=sf(F, 3), f=sf(f), n=sf(F - f, 3), m=sf(m), a=sf(a), U=M2)))

# MC14
m, FR, FL = 2.0, 8.0, 14.0
a = (FL - FR) / m
Q.append(mc(1,
    S(r'一個 @m@ kg 的木塊在光滑水平面上，受兩個水平力作用，如圖所示。木塊的加速度是多少？', m=sf(m)),
    S(r'A wooden block of mass @m@ kg on a smooth horizontal surface is acted on by two horizontal forces, as shown. What is the acceleration of the block?', m=sf(m)),
    ('%s，向左' % q2(a), '%s to the left' % q2(a)),
    [('%s，向右' % q2(a), '%s to the right' % q2(a)), ('%s，向左' % q2((FL + FR) / m), '%s to the left' % q2((FL + FR) / m)),
     ('%s，向右' % q2(FL / m), '%s to the right' % q2(FL / m))], 'B',
    S(r'取向左為正，合力 $=@L@-@R@=@n@$ N（向左），$a=\dfrac{@n@}{@m@}=@a@@U@$，向左。A 方向錯；C 把兩力相加；D 只用其中一個力，方向亦錯。', L=sf(FL), R=sf(FR), n=sf(FL - FR), m=sf(m), a=sf(a), U=M2),
    S(r'Taking leftwards as positive, net force $=@L@-@R@=@n@$ N (to the left), $a=\dfrac{@n@}{@m@}=@a@@U@$ to the left. A has the wrong direction; C adds the two forces; D uses only one force and the wrong direction.', L=sf(FL), R=sf(FR), n=sf(FL - FR), m=sf(m), a=sf(a), U=M2),
    **figs(hfig, 'box', [(1, '8.0 N', None), (-1, '14 N', None)], lab='2.0 kg')))

# MC15
F, a = 40.0, 0.50
m = F / a
Q.append(mc(1,
    S(r'一個木箱受 @F@ N 的合力作用，以 @a@ @U@ 加速。木箱的質量是多少？', F=sf(F), a=sf(a), U=U2),
    S(r'A crate is acted on by a net force of @F@ N and accelerates at @a@ @U@. What is the mass of the crate?', F=sf(F), a=sf(a), U=U2),
    '%s kg' % sf(m), ['%s kg' % sf(F * a), '%s kg' % sf(a / F), '%s kg' % sf(F / G)], 'C',
    S(r'$m=\dfrac{F}{a}=\dfrac{@F@}{@a@}=@m@$ kg。A 用了 $F\times a$；B 用了 $a\div F$；D 把 @F@ N 當作重量，用了 $F\div g$。', F=sf(F), a=sf(a), m=sf(m)),
    S(r'$m=\dfrac{F}{a}=\dfrac{@F@}{@a@}=@m@$ kg. A uses $F\times a$; B uses $a\div F$; D treats @F@ N as a weight and uses $F\div g$.', F=sf(F), a=sf(a), m=sf(m))))

# ======================= MC 中 =======================
# MC16 巴士
m, v, t, f = 1.2e4, 15.0, 20.0, 2400.0
a = v / t
F = m * a + f
Q.append(mc(2,
    S(r'一輛質量為 $@m@$ kg 的巴士由靜止開始在水平直路上勻加速，20 s 後速率達 @v@ @U@。巴士所受的總阻力恆為 @f@ N。巴士的驅動力是多少？', m=sci(m), v=sf(v), U=U1, f=sf(f)),
    S(r'A bus of mass $@m@$ kg starts from rest and accelerates uniformly along a straight horizontal road, reaching @v@ @U@ after 20 s. The total resistance on the bus is constant at @f@ N. What is the driving force of the bus?', m=sci(m), v=sf(v), U=U1, f=sf(f)),
    qNs(F, 3), [qNs(m * a, 3), qNs(m * a - f, 3), qNs(m * v + f, 3)], 'D',
    S(r'$a=\dfrac{@v@-0}{20}=@a@@U@$；$F-@f@=ma=(@m@)(@a@)=@ma@$ N，$F=@F@$ N。A 漏了阻力；B 把阻力減去；C 忘記除以時間（用了 $mv$）。', v=sf(v), a=sf(a), U=M2, f=sf(f), m=sci(m), ma=sci(m * a, 3), F=sci(F, 3)),
    S(r'$a=\dfrac{@v@-0}{20}=@a@@U@$; $F-@f@=ma=(@m@)(@a@)=@ma@$ N, so $F=@F@$ N. A ignores the resistance; B subtracts it; C forgets to divide by the time (uses $mv$).', v=sf(v), a=sf(a), U=M2, f=sf(f), m=sci(m), ma=sci(m * a, 3), F=sci(F, 3))))

# MC17 子彈
m, u, s = 0.010, 300.0, 0.15
a = u ** 2 / (2 * s)
F = m * a
Q.append(mc(2,
    S(r'一粒質量為 @m@ kg 的子彈以 @u@ @U@ 水平射入一塊固定的木塊，在木塊內移動 @s@ m 後停下。假設木塊對子彈的阻力恆定，該阻力的量值是多少？', m=sf(m), u=sf(u, 3), U=U1, s=sf(s)),
    S(r'A bullet of mass @m@ kg travelling horizontally at @u@ @U@ enters a fixed wooden block and stops after moving @s@ m inside it. Assuming the resistive force from the block is constant, what is its magnitude?', m=sf(m), u=sf(u, 3), U=U1, s=sf(s)),
    qN(F), [qN(2 * F), qN(m * u / s), qN(m * u)], 'A',
    S(r'$v^2=u^2+2as$：$0=@u@^2+2a(@s@)$，$a=-@a@@U@$；$F=ma=@m@\times@a@=@F@$ N。B 漏了 $2as$ 中的 2；C 用了 $\dfrac{mu}{s}$；D 是 $mu$，不是力。', u=sf(u, 3), s=sf(s), a=sci(a), U=M2, m=sf(m), F=sf(F)),
    S(r'$v^2=u^2+2as$: $0=@u@^2+2a(@s@)$, $a=-@a@@U@$; $F=ma=@m@\times@a@=@F@$ N. B misses the 2 in $2as$; C uses $\dfrac{mu}{s}$; D is $mu$, which is not a force.', u=sf(u, 3), s=sf(s), a=sci(a), U=M2, m=sf(m), F=sf(F))))

# MC18 v-t 圖求拉力
m, f, v0, v1, t1 = 2.0, 1.5, 2.0, 8.0, 4.0
a = (v1 - v0) / t1
F = m * a + f
Q.append(mc(2,
    S(r'一個 @m@ kg 的木塊受一個水平拉力 $F$ 拉動，在粗糙水平地面上沿直線運動，所受的摩擦力恆為 @f@ N。圖示木塊的速度－時間線圖。$F$ 是多少？', m=sf(m), f=sf(f)),
    S(r'A block of mass @m@ kg is pulled by a horizontal force $F$ and moves in a straight line on a rough horizontal floor. The friction on it is constant at @f@ N. The figure shows the velocity–time graph of the block. What is $F$?', m=sf(m), f=sf(f)),
    qN(F), [qN(m * a), qN(m * v1 / t1 + f), qN(m * a - f)], 'B',
    S(r'斜率 $a=\dfrac{@v1@-@v0@}{@t@}=@a@@U@$；$F-@f@=@m@\times@a@$，$F=@F@$ N。A 只計合力 $ma$；C 用末速度除以時間（$8.0\div4.0$）作加速度；D 把摩擦力減去。', v1=sf(v1), v0=sf(v0), t=sf(t1), a=sf(a), U=M2, f=sf(f), m=sf(m), F=sf(F)),
    S(r'Slope $a=\dfrac{@v1@-@v0@}{@t@}=@a@@U@$; $F-@f@=@m@\times@a@$, $F=@F@$ N. A gives only the net force $ma$; C uses final velocity $\div$ time ($8.0\div4.0$) as the acceleration; D subtracts the friction.', v1=sf(v1), v0=sf(v0), t=sf(t1), a=sf(a), U=M2, f=sf(f), m=sf(m), F=sf(F)),
    **figs(vtg, 5, 10, 1, 2, [[(0, 2), (4, 8)]])))

# MC19 判斷：拉力加倍
Q.append(mc(2,
    r'一個質量為 $m$ 的木箱受水平拉力 $F$ 拉動，在粗糙水平地面上加速，摩擦力 $f$ 恆定（$f<F$）。現把拉力增至 $2F$，摩擦力不變。以下哪些敘述是正確的？\par (1) 作用於木箱的合力增至原來的兩倍以上。\par (2) 木箱的加速度增至原來的兩倍以上。\par (3) 木箱新的加速度等於 $\dfrac{2F}{m}$。',
    r'A crate of mass $m$ is pulled by a horizontal force $F$ and accelerates on a rough horizontal floor. The friction $f$ is constant ($f<F$). The pulling force is then increased to $2F$ while the friction is unchanged. Which of the following statements are correct?\par (1) The net force on the crate becomes more than twice its original value.\par (2) The acceleration of the crate becomes more than twice its original value.\par (3) The new acceleration of the crate is $\dfrac{2F}{m}$.',
    st('12'), [st('1'), st('3'), st('23')], 'C',
    r'原來合力 $F-f$，之後 $2F-f=2(F-f)+f>2(F-f)$，所以 (1) 對；$a=\dfrac{F_{\text{net}}}{m}$，$m$ 不變，(2) 亦對。(3) 錯：新加速度是 $\dfrac{2F-f}{m}$，不可漏去摩擦力。',
    r'Originally the net force is $F-f$; afterwards it is $2F-f=2(F-f)+f>2(F-f)$, so (1) is correct. Since $a=\dfrac{F_{\text{net}}}{m}$ with $m$ unchanged, (2) is also correct. (3) is wrong: the new acceleration is $\dfrac{2F-f}{m}$; the friction cannot be left out.'))

# MC20 水上電單車求阻力
m, F, a = 300.0, 900.0, 1.8
f = F - m * a
Q.append(mc(2,
    S(r'一架 @m@ kg 的水上電單車（連駕駛者）在平靜水面上沿直線行駛，引擎提供 @F@ N 的向前推力，電單車的加速度為 @a@ @U@。水對電單車的阻力是多少？', m=sf(m, 3), F=sf(F), a=sf(a), U=U2),
    S(r'A jet ski (with its rider) of mass @m@ kg moves in a straight line on calm water. The engine provides a forward force of @F@ N and the acceleration is @a@ @U@. What is the resistance of the water on the jet ski?', m=sf(m, 3), F=sf(F), a=sf(a), U=U2),
    qN(f), [qN(m * a), qN(F + m * a), qN(F / a)], 'D',
    S(r'$F-f=ma$：$@F@-f=@m@\times@a@=@ma@$，$f=@f@$ N。A 是合力 $ma$；B 把 $ma$ 加到推力上；C 用了 $F\div a$。', F=sf(F), m=sf(m, 3), a=sf(a), ma=sf(m * a), f=sf(f)),
    S(r'$F-f=ma$: $@F@-f=@m@\times@a@=@ma@$, $f=@f@$ N. A is the net force $ma$; B adds $ma$ to the forward force; C uses $F\div a$.', F=sf(F), m=sf(m, 3), a=sf(a), ma=sf(m * a), f=sf(f))))

# MC21 飛機起飛時間
m, F, f, v = 6.0e4, 2.4e5, 3.0e4, 70.0
a = (F - f) / m
t = v / a
Q.append(mc(2,
    S(r'一架質量為 $@m@$ kg 的飛機在水平跑道上由靜止開始起飛。引擎的推力為 $@F@$ N，總阻力為 $@f@$ N（兩者均假設恆定）。飛機的起飛速率為 @v@ @U@。飛機需時多久才達到起飛速率？', m=sci(m), F=sci(F), f=sci(f), v=sf(v), U=U1),
    S(r'An aeroplane of mass $@m@$ kg starts from rest on a horizontal runway. The thrust of the engines is $@F@$ N and the total resistance is $@f@$ N (both assumed constant). The take-off speed is @v@ @U@. How long does the aeroplane take to reach its take-off speed?', m=sci(m), F=sci(F), f=sci(f), v=sf(v), U=U1),
    '%s s' % sf(t), ['%s s' % sf(v / (F / m)), '%s s' % sf(v / ((F + f) / m)), '%s s' % sf(2 * t)], 'A',
    S(r'$a=\dfrac{@F@-@f@}{@m@}=@a@@U@$，$t=\dfrac{v-u}{a}=\dfrac{@v@}{@a@}=@t@$ s。B 漏了阻力（$a=4.0$ @U2@）；C 把阻力加到推力上；D 錯用了 $v=\dfrac{at}{2}$。', F=sci(F), f=sci(f), m=sci(m), a=sf(a), U=M2, v=sf(v), t=sf(t), U2=U2),
    S(r'$a=\dfrac{@F@-@f@}{@m@}=@a@@U@$, $t=\dfrac{v-u}{a}=\dfrac{@v@}{@a@}=@t@$ s. B ignores the resistance ($a=4.0$ @U2@); C adds the resistance to the thrust; D wrongly uses $v=\dfrac{at}{2}$.', F=sci(F), f=sci(f), m=sci(m), a=sf(a), U=M2, v=sf(v), t=sf(t), U2=U2)))

# MC22 貨車載貨
m0, a0, f0, dm, f1 = 4000.0, 1.5, 1200.0, 2000.0, 1800.0
F = m0 * a0 + f0
a1 = (F - f1) / (m0 + dm)
Q.append(mc(2,
    S(r'一輛空貨車的質量為 @m0@ kg，在水平直路上以 @a0@ @U@ 加速，所受的阻力為 @f0@ N。貨車載上 @dm@ kg 的貨物後，阻力增至 @f1@ N。若驅動力與之前相同，載貨後貨車的加速度是多少？', m0=sf(m0), a0=sf(a0), f0=sf(f0), dm=sf(dm), f1=sf(f1), U=U2),
    S(r'An empty lorry of mass @m0@ kg accelerates at @a0@ @U@ along a straight horizontal road, and the resistance on it is @f0@ N. After @dm@ kg of goods is loaded, the resistance increases to @f1@ N. If the driving force is the same as before, what is the acceleration of the loaded lorry?', m0=sf(m0), a0=sf(a0), f0=sf(f0), dm=sf(dm), f1=sf(f1), U=U2),
    q2(a1), [q2((F - f0) / (m0 + dm)), q2(F / (m0 + dm)), q2(a0)], 'B',
    S(r'驅動力 $F=@m0@\times@a0@+@f0@=@F@$ N。載貨後 $a=\dfrac{@F@-@f1@}{@m@}=@a@@U@$。A 沒有更新阻力；C 漏了阻力；D 以為加速度不變。', m0=sf(m0), a0=sf(a0), f0=sf(f0), F=sf(F), f1=sf(f1), m=sf(m0 + dm), a=sf(a1), U=M2),
    S(r'Driving force $F=@m0@\times@a0@+@f0@=@F@$ N. When loaded, $a=\dfrac{@F@-@f1@}{@m@}=@a@@U@$. A does not update the resistance; C ignores the resistance; D assumes the acceleration is unchanged.', m0=sf(m0), a0=sf(a0), f0=sf(f0), F=sf(F), f1=sf(f1), m=sf(m0 + dm), a=sf(a1), U=M2)))

# MC23 氣墊滑車
m, F, t = 0.25, 0.20, 2.0
a = F / m
s = 0.5 * a * t ** 2
Q.append(mc(2,
    S(r'一架 @m@ kg 的滑車放在水平的氣墊導軌上（摩擦可略去不計），由靜止開始受一個 @F@ N 的恆定水平力拉動。滑車在首 @t@ s 內移動的距離是多少？', m=sf(m), F=sf(F), t=sf(t)),
    S(r'A glider of mass @m@ kg on a horizontal air track (friction negligible) starts from rest and is pulled by a constant horizontal force of @F@ N. How far does the glider travel in the first @t@ s?', m=sf(m), F=sf(F), t=sf(t)),
    '%s m' % sf(s), ['%s m' % sf(a * t / 2), '%s m' % sf(a * t ** 2), '%s m' % sf(0.5 * (F * m) * t ** 2)], 'C',
    S(r'$a=\dfrac{@F@}{@m@}=@a@@U@$，$s=ut+\tfrac{1}{2}at^2=\tfrac{1}{2}(@a@)(@t@)^2=@s@$ m。A 忘記把 $t$ 平方；B 漏了 $\tfrac{1}{2}$；D 用了 $a=F\times m$。', F=sf(F), m=sf(m), a=sf(a), U=M2, t=sf(t), s=sf(s)),
    S(r'$a=\dfrac{@F@}{@m@}=@a@@U@$, $s=ut+\tfrac{1}{2}at^2=\tfrac{1}{2}(@a@)(@t@)^2=@s@$ m. A forgets to square $t$; B misses the $\tfrac{1}{2}$; D uses $a=F\times m$.', F=sf(F), m=sf(m), a=sf(a), U=M2, t=sf(t), s=sf(s))))

# MC24 降落傘張開
m, R = 80.0, 1200.0
W_ = m * G
a = (R - W_) / m
Q.append(mc(2,
    S(r'一名跳傘員連裝備的質量為 @m@ kg，正豎直下墜。他打開降落傘後的一刻，向上的空氣阻力為 @R@ N。他在該刻的加速度是多少？（取 $g=9.81$ @U@）', m=sf(m), R=sf(R), U=U2),
    S(r'A skydiver with his equipment has a mass of @m@ kg and is falling vertically. Just after he opens his parachute, the upward air resistance is @R@ N. What is his acceleration at that instant? (Take $g=9.81$ @U@.)', m=sf(m), R=sf(R), U=U2),
    ('%s，向上' % q2(a), '%s upwards' % q2(a)),
    [('%s，向上' % q2(R / m), '%s upwards' % q2(R / m)), ('%s，向下' % q2(a), '%s downwards' % q2(a)),
     ('%s，向上' % q2((R + W_) / m), '%s upwards' % q2((R + W_) / m))], 'D',
    S(r'$W=@m@\times9.81=@W@$ N。合力 $=@R@-@W@=@n@$ N（向上），$a=\dfrac{@n@}{@m@}=@a@@U@$，向上（他仍向下運動，但在減速）。A 漏了重量；B 方向錯；C 把重量加到阻力上。', m=sf(m), W=sf(W_, 3), R=sf(R), n=sf(R - W_, 3), a=sf(a), U=M2),
    S(r'$W=@m@\times9.81=@W@$ N. Net force $=@R@-@W@=@n@$ N (upwards), $a=\dfrac{@n@}{@m@}=@a@@U@$ upwards (he still moves down but is slowing down). A ignores the weight; B has the wrong direction; C adds the weight to the resistance.', m=sf(m), W=sf(W_, 3), R=sf(R), n=sf(R - W_, 3), a=sf(a), U=M2),
    **figs(vfig, 'man', up=[('空氣阻力 1200 N', 'air resistance 1200 N')], down=[('重量', 'weight')], lab='80 kg', vel=('$v$', -1))))

# MC25 拖車
m, a, f = 1500.0, 0.60, 500.0
T_ = m * a + f
Q.append(mc(2,
    S(r'一輛拖車以一條水平的繩拖動一輛 @m@ kg 的故障汽車，汽車在水平路面上以 @a@ @U@ 加速，所受的阻力為 @f@ N。繩對汽車的拉力是多少？', m=sf(m), a=sf(a), f=sf(f), U=U2),
    S(r'A tow truck pulls a broken-down car of mass @m@ kg with a horizontal rope. The car accelerates at @a@ @U@ on a horizontal road and the resistance on it is @f@ N. What is the pulling force of the rope on the car?', m=sf(m), a=sf(a), f=sf(f), U=U2),
    qN(T_), [qN(m * a), qN(m * a - f), qN(m / a)], 'A',
    S(r'$T-@f@=@m@\times@a@=@ma@$，$T=@T@$ N。B 只計合力；C 把阻力減去；D 用了 $m\div a$。', f=sf(f), m=sf(m), a=sf(a), ma=sf(m * a), T=sf(T_)),
    S(r'$T-@f@=@m@\times@a@=@ma@$, $T=@T@$ N. B gives only the net force; C subtracts the resistance; D uses $m\div a$.', f=sf(f), m=sf(m), a=sf(a), ma=sf(m * a), T=sf(T_)),
    **figs(hfig, 'car', [(1, ('拉力 $T$', 'pull $T$'), None), (-1, ('阻力 500 N', 'resistance 500 N'), None)], lab='1500 kg')))

# MC26 a-F 圖求質量
k = 0.80   # a = 0.8 F
Q.append(mc(2,
    r'在一個實驗中，一名學生用不同的合力 $F$ 拉動同一輛小車，並量度小車的加速度 $a$。圖示所得的 $a$–$F$ 線圖。小車的質量是多少？',
    r'In an experiment, a student pulls the same trolley with different net forces $F$ and measures its acceleration $a$. The figure shows the $a$–$F$ graph obtained. What is the mass of the trolley?',
    '%s kg' % sf(1 / k, 3), ['%s kg' % sf(k), '%s kg' % sf(0.5 * 0.4), '%s kg' % sf(2 / k, 3)], 'B',
    S(r'斜率 $=\dfrac{a}{F}=\dfrac{1}{m}=\dfrac{1.6}{2.0}=0.80$ kg$^{-1}$，$m=\dfrac{1}{0.80}=@m@$ kg。A 把斜率當作質量；C 用了 $F\times a$（$0.5\times0.4$）；D 讀數時把 $F$ 讀錯一倍。', m=sf(1 / k, 3)),
    S(r'Slope $=\dfrac{a}{F}=\dfrac{1}{m}=\dfrac{1.6}{2.0}=0.80$ kg$^{-1}$, $m=\dfrac{1}{0.80}=@m@$ kg. A takes the slope as the mass; C uses $F\times a$ ($0.5\times0.4$); D misreads $F$ by a factor of 2.', m=sf(1 / k, 3)),
    **figs(graph, '$F$ / N', ('$a$ / m s$^{-2}$', '$a$ / m s$^{-2}$'), 2.5, 2.0, 0.25, 0.20, [[(0, 0), (2.5, 2.0)]], xt=2, yt=2, dots=[(0.5, 0.4), (1.0, 0.8), (1.5, 1.2), (2.0, 1.6)])))

# MC27 a-F 圖有截距
f0, m = 0.30, 1.0
Fp, ap = 1.5, (1.5 - 0.30) / 1.0
Q.append(mc(2,
    r'一名學生在粗糙的水平跑道上拉動一輛小車（沒有補償摩擦），量度不同拉力 $F$ 下小車的加速度 $a$，所得的 $a$–$F$ 線圖如圖所示。假設摩擦力恆定，小車所受的摩擦力及小車的質量是多少？',
    r'A student pulls a trolley along a rough horizontal runway (friction not compensated) and measures its acceleration $a$ under different pulling forces $F$. The $a$–$F$ graph obtained is shown. Assuming the friction is constant, what are the friction on the trolley and the mass of the trolley?',
    ('摩擦力 0.30 N，質量 1.0 kg', 'friction 0.30 N, mass 1.0 kg'),
    [('摩擦力 0 N，質量 1.25 kg', 'friction 0 N, mass 1.25 kg'), ('摩擦力 0.30 N，質量 1.25 kg', 'friction 0.30 N, mass 1.25 kg'),
     ('摩擦力 0.30 N，質量 0.80 kg', 'friction 0.30 N, mass 0.80 kg')], 'C',
    r'線在 $F=0.30$ N 處與 $F$ 軸相交：拉力要超過 0.30 N 才有加速度，所以摩擦力 $=0.30$ N。$F-f=ma$：$1.5-0.30=m(1.2)$，$m=1.0$ kg（即斜率的倒數）。A、B 用 $m=\dfrac{F}{a}=\dfrac{1.5}{1.2}$，漏了摩擦力；D 把斜率 $\dfrac{1.2}{1.5}$ 當作質量。',
    r'The line cuts the $F$-axis at $F=0.30$ N: the pull must exceed 0.30 N before there is any acceleration, so the friction is 0.30 N. $F-f=ma$: $1.5-0.30=m(1.2)$, $m=1.0$ kg (the reciprocal of the slope). A and B use $m=\dfrac{F}{a}=\dfrac{1.5}{1.2}$, leaving out friction; D takes the slope $\dfrac{1.2}{1.5}$ as the mass.',
    **figs(graph, '$F$ / N', ('$a$ / m s$^{-2}$', '$a$ / m s$^{-2}$'), 2.0, 1.6, 0.1, 0.1, [[(0.3, 0), (1.9, 1.6)]], xt=5, yt=4, c=0.3, dots=[(0.6, 0.3), (1.0, 0.7), (1.5, 1.2)])))

# MC28 反向力使木箱停下
m, u, F, f = 5.0, 4.0, 10.0, 5.0
a = (F + f) / m
t = u / a
Q.append(mc(2,
    S(r'一個 @m@ kg 的木箱在粗糙水平地面上以 @u@ @U@ 向右滑行。由某一刻起，一個 @F@ N 向左的水平力作用於木箱，而木箱所受的摩擦力為 @f@ N。木箱需時多久才停下？', m=sf(m), u=sf(u), U=U1, F=sf(F), f=sf(f)),
    S(r'A crate of mass @m@ kg slides to the right at @u@ @U@ on a rough horizontal floor. From a certain instant, a horizontal force of @F@ N to the left acts on the crate, and the friction on it is @f@ N. How long does the crate take to stop?', m=sf(m), u=sf(u), U=U1, F=sf(F), f=sf(f)),
    '%s s' % sf(t), ['%s s' % sf(u / (F / m)), '%s s' % sf(u / ((F - f) / m)), '%s s' % sf(a / u)], 'D',
    S(r'木箱向右運動，摩擦力向左，與 @F@ N 同方向。合力 $=@F@+@f@=@n@$ N（向左），$a=\dfrac{@n@}{@m@}=@a@@U@$；$t=\dfrac{@u@}{@a@}=@t@$ s。A 漏了摩擦力；B 把摩擦力當作向右；C 把 $a\div u$。', F=sf(F), f=sf(f), n=sf(F + f), m=sf(m), a=sf(a), U=M2, u=sf(u), t=sf(t)),
    S(r'The crate moves right, so friction acts to the left, in the same direction as the @F@ N force. Net force $=@F@+@f@=@n@$ N (left), $a=\dfrac{@n@}{@m@}=@a@@U@$; $t=\dfrac{@u@}{@a@}=@t@$ s. A ignores friction; B takes friction as acting to the right; C uses $a\div u$.', F=sf(F), f=sf(f), n=sf(F + f), m=sf(m), a=sf(a), U=M2, u=sf(u), t=sf(t)),
    **figs(hfig, 'box', [(-1, '10 N', 0.8), (-1, ('摩擦力 5.0 N', 'friction 5.0 N'), 0.12)], lab='5.0 kg', vel=('4.0 m s$^{-1}$', 1))))

def curve_pts(fn, x0, x1, n=40):
    def f(X, Y):
        pts = ' '.join('(%.3f,%.3f)' % (X(x0 + (x1 - x0) * i / n), Y(fn(x0 + (x1 - x0) * i / n))) for i in range(n + 1))
        return r'\draw[very thick] plot[smooth] coordinates {%s};' % pts
    return f


# MC29 判斷：v-t 曲線
Q.append(mc(2,
    r'一輛汽車沿平直水平道路向前行駛，圖示它的速度－時間線圖。在圖示期間，以下哪些敘述是正確的？\par (1) 作用於汽車的合力正在減少。\par (2) 汽車的速率正在增加。\par (3) 作用於汽車的合力方向與汽車的運動方向相同。',
    r'A car travels forwards along a straight horizontal road. The figure shows its velocity–time graph. During the period shown, which of the following statements are correct?\par (1) The net force on the car is decreasing.\par (2) The speed of the car is increasing.\par (3) The net force on the car is in the same direction as its motion.',
    st('123'), [st('12'), st('2'), st('23')], 'A',
    r'線圖的 $v$ 一直增加，(2) 對；斜率（加速度）為正但逐漸減小，所以合力 $F=ma$ 與運動方向相同而且正在減少，(1)、(3) 都對。只選 (2) 或 (2)(3) 的人把「加速度減少」誤當作「速率減少」或忽略了合力的變化。',
    r'$v$ keeps increasing, so (2) is correct. The slope (acceleration) is positive but decreasing, so the net force $F=ma$ is in the direction of motion and is decreasing; (1) and (3) are correct. Choosing only (2) or (2)(3) confuses a decreasing acceleration with a decreasing speed, or overlooks the change in net force.',
    **figs(graph, ('$t$', '$t$'), ('$v$', '$v$'), 10, 8, 1, 1, xt=100, yt=100, c=0.35, curves=[curve_pts(lambda t: 7.5 * (1 - math.exp(-t / 3.0)), 0, 10)])))

# MC30 兩力求另一力
m, FR, a = 4.0, 30.0, 2.5
FL = FR + m * a
Q.append(mc(2,
    S(r'一個 @m@ kg 的物體放在光滑水平面上，受兩個水平力作用：@FR@ N 向右及 $F$ 向左。物體的加速度為 @a@ @U@，方向向左。$F$ 是多少？', m=sf(m), FR=sf(FR), a=sf(a), U=U2),
    S(r'An object of mass @m@ kg on a smooth horizontal surface is acted on by two horizontal forces: @FR@ N to the right and $F$ to the left. The acceleration of the object is @a@ @U@ to the left. What is $F$?', m=sf(m), FR=sf(FR), a=sf(a), U=U2),
    qN(FL), [qN(FR - m * a), qN(m * a), qN(FR + 2 * m * a)], 'B',
    S(r'取向左為正：$F-@FR@=@m@\times@a@=@ma@$，$F=@F@$ N。A 把加速度方向弄錯（以為向右）；C 只計合力；D 多加了一次 $ma$。', FR=sf(FR), m=sf(m), a=sf(a), ma=sf(m * a), F=sf(FL)),
    S(r'Taking leftwards as positive: $F-@FR@=@m@\times@a@=@ma@$, $F=@F@$ N. A takes the acceleration as being to the right; C gives only the net force; D adds $ma$ twice.', FR=sf(FR), m=sf(m), a=sf(a), ma=sf(m * a), F=sf(FL))))

# MC31 短跑起步
m, v, t, f = 60.0, 9.0, 2.0, 30.0
a = v / t
F = m * a + f
Q.append(mc(2,
    S(r'一名 @m@ kg 的短跑運動員由靜止起跑，在 @t@ s 內勻加速至 @v@ @U@。他所受的平均空氣阻力為 @f@ N。在這 @t@ s 內，地面對他的平均向前水平力是多少？', m=sf(m), v=sf(v), t=sf(t), f=sf(f), U=U1),
    S(r'A sprinter of mass @m@ kg starts from rest and accelerates uniformly to @v@ @U@ in @t@ s. The average air resistance on him is @f@ N. What is the average forward horizontal force from the ground on him during these @t@ s?', m=sf(m), v=sf(v), t=sf(t), f=sf(f), U=U1),
    qN(F, 2), [qN(m * a), qN(m * a - f), qN(m * v)], 'C',
    S(r'$a=\dfrac{@v@}{@t@}=@a@@U@$；$F-@f@=@m@\times@a@=@ma@$，$F=@F@$ N。A 漏了空氣阻力；B 把阻力減去；D 忘記除以時間。', v=sf(v), t=sf(t), a=sf(a), U=M2, f=sf(f), m=sf(m), ma=sf(m * a), F=sf(F, 2)),
    S(r'$a=\dfrac{@v@}{@t@}=@a@@U@$; $F-@f@=@m@\times@a@=@ma@$, $F=@F@$ N. A ignores the air resistance; B subtracts it; D forgets to divide by the time.', v=sf(v), t=sf(t), a=sf(a), U=M2, f=sf(f), m=sf(m), ma=sf(m * a), F=sf(F, 2))))

# MC32 加砝碼
m0, a0, a1 = 1.0, 6.0, 2.0
F = m0 * a0
M = F / a1 - m0
Q.append(mc(2,
    S(r'一個恆定的合力使一輛 @m0@ kg 的小車以 @a0@ @U@ 加速。小車上放了一些砝碼後，同一合力只能使它以 @a1@ @U@ 加速。放上的砝碼的總質量是多少？', m0=sf(m0), a0=sf(a0), a1=sf(a1), U=U2),
    S(r'A constant net force gives a @m0@ kg trolley an acceleration of @a0@ @U@. After some masses are placed on the trolley, the same net force gives it an acceleration of only @a1@ @U@. What is the total mass of the masses added?', m0=sf(m0), a0=sf(a0), a1=sf(a1), U=U2),
    '%s kg' % sf(M), ['%s kg' % sf(F / a1), '%s kg' % sf(a1 / a0), '%s kg' % sf(F / a1 + m0)], 'D',
    S(r'合力 $F=@m0@\times@a0@=@F@$ N。總質量 $=\dfrac{@F@}{@a1@}=@mt@$ kg，所以砝碼質量 $=@mt@-@m0@=@M@$ kg。A 是總質量；B 把加速度之比當作質量；C 把小車質量加了而不是減去。', m0=sf(m0), a0=sf(a0), F=sf(F), a1=sf(a1), mt=sf(F / a1), M=sf(M)),
    S(r'Net force $F=@m0@\times@a0@=@F@$ N. Total mass $=\dfrac{@F@}{@a1@}=@mt@$ kg, so the added mass $=@mt@-@m0@=@M@$ kg. A is the total mass; B uses the ratio of accelerations as a mass; C adds the trolley mass instead of subtracting it.', m0=sf(m0), a0=sf(a0), F=sf(F), a1=sf(a1), mt=sf(F / a1), M=sf(M))))

# MC33 氣墊船求阻力
m, u, v, s, F = 400.0, 2.0, 8.0, 50.0, 600.0
a = (v ** 2 - u ** 2) / (2 * s)
f = F - m * a
Q.append(mc(2,
    S(r'一艘 @m@ kg 的氣墊船在水平水面上沿直線行駛，推進器提供 @F@ N 的向前推力。氣墊船在 @s@ m 內由 @u@ @U@ 勻加速至 @v@ @U@。氣墊船所受的阻力是多少？', m=sf(m), F=sf(F), s=sf(s), u=sf(u), v=sf(v), U=U1),
    S(r'A hovercraft of mass @m@ kg moves in a straight line over horizontal water. Its propeller provides a forward force of @F@ N. It accelerates uniformly from @u@ @U@ to @v@ @U@ over @s@ m. What is the resistance on the hovercraft?', m=sf(m), F=sf(F), s=sf(s), u=sf(u), v=sf(v), U=U1),
    qN(f), [qN(m * a), qN(F + m * a), qN(F - m * v ** 2 / (2 * s))], 'A',
    S(r'$v^2=u^2+2as$：$@v@^2=@u@^2+2a(@s@)$，$a=@a@@U@$。$@F@-f=@m@\times@a@=@ma@$，$f=@f@$ N。B 是合力；C 把 $ma$ 加到推力上；D 漏了初速度 $u$。', v=sf(v), u=sf(u), s=sf(s), a=sf(a), U=M2, F=sf(F), m=sf(m), ma=sf(m * a), f=sf(f)),
    S(r'$v^2=u^2+2as$: $@v@^2=@u@^2+2a(@s@)$, $a=@a@@U@$. $@F@-f=@m@\times@a@=@ma@$, $f=@f@$ N. B is the net force; C adds $ma$ to the forward force; D leaves out the initial velocity $u$.', v=sf(v), u=sf(u), s=sf(s), a=sf(a), U=M2, F=sf(F), m=sf(m), ma=sf(m * a), f=sf(f))))

# MC35 網球
m, v, t = 0.058, 40.0, 5.0e-3
F = m * v / t
Q.append(mc(2,
    S(r'一個 @m@ kg 的網球由靜止被球拍擊出，球與球拍接觸 5.0 ms，離開球拍時的速率為 @v@ @U@。假設接觸期間網球作勻加速運動，球拍對網球的平均力是多少？（不計重力）', m=sf(m), v=sf(v), U=U1),
    S(r'A tennis ball of mass @m@ kg, initially at rest, is hit by a racket. The ball is in contact with the racket for 5.0 ms and leaves at @v@ @U@. Assuming uniform acceleration during contact, what is the average force of the racket on the ball? (Ignore gravity.)', m=sf(m), v=sf(v), U=U1),
    qN(F, 3), [qN(m * v / 5.0, 3), qN(m * v, 3), qNs(F * 1000, 3)], 'C',
    S(r'$a=\dfrac{@v@-0}{5.0\times10^{-3}}=@a@@U@$，$F=ma=@m@\times@a@=@F@$ N。A 沒有把 ms 轉為 s；B 忘記除以時間；D 把 ms 換算錯（乘了 $10^{-6}$）。', v=sf(v), a=sci(v / t), U=M2, m=sf(m), F=sf(F, 3)),
    S(r'$a=\dfrac{@v@-0}{5.0\times10^{-3}}=@a@@U@$, $F=ma=@m@\times@a@=@F@$ N. A does not convert ms to s; B forgets to divide by the time; D converts ms wrongly (uses $10^{-6}$).', v=sf(v), a=sci(v / t), U=M2, m=sf(m), F=sf(F, 3))))

# MC36 判斷：加速度向右
Q.append(mc(2,
    r'一輛小車沿一條水平直跑道運動，它的加速度向右。以下哪些敘述必定正確？\par (1) 小車正在向右運動。\par (2) 作用於小車的合力向右。\par (3) 小車的速率正在增加。',
    r'A trolley moves along a straight horizontal runway and its acceleration is to the right. Which of the following statements must be correct?\par (1) The trolley is moving to the right.\par (2) The net force on the trolley is to the right.\par (3) The speed of the trolley is increasing.',
    st('2'), [st('12'), st('23'), st('123')], 'D',
    r'由 $F=ma$，合力必定與加速度同方向，(2) 必定正確。小車可以正在向左運動而減速（加速度向右），所以 (1)、(3) 不一定正確。',
    r'From $F=ma$, the net force is always in the direction of the acceleration, so (2) must be correct. The trolley could be moving to the left and slowing down (acceleration to the right), so (1) and (3) are not necessarily correct.'))

# MC37 關掉引擎
m, F, f, u = 2.0e3, 6.0e3, 2.0e3, 6.0
t = u / (f / m)
Q.append(mc(2,
    S(r'一艘 $@m@$ kg 的小船在平靜水面上沿直線行駛，引擎的推力為 $@F@$ N，水的阻力為 $@f@$ N。當小船速率為 @u@ @U@ 時，引擎關掉。假設阻力保持不變，小船需時多久才停下？', m=sci(m), F=sci(F), f=sci(f), u=sf(u), U=U1),
    S(r'A boat of mass $@m@$ kg moves in a straight line on calm water. The engine thrust is $@F@$ N and the water resistance is $@f@$ N. When the speed of the boat is @u@ @U@, the engine is switched off. Assuming the resistance stays constant, how long does the boat take to stop?', m=sci(m), F=sci(F), f=sci(f), u=sf(u), U=U1),
    '%s s' % sf(t), ['%s s' % sf(u / ((F - f) / m)), '%s s' % sf(u / (F / m)), '%s s' % sf(u / ((F + f) / m))], 'A',
    S(r'引擎關掉後，水平方向只剩阻力：$a=-\dfrac{@f@}{@m@}=-1.0@U@$，$t=\dfrac{0-@u@}{-1.0}=@t@$ s。B 仍用開引擎時的合力；C 用了推力；D 把推力和阻力相加。', f=sci(f), m=sci(m), U=M2, u=sf(u), t=sf(t)),
    S(r'Once the engine is off, only the resistance acts horizontally: $a=-\dfrac{@f@}{@m@}=-1.0@U@$, $t=\dfrac{0-@u@}{-1.0}=@t@$ s. B still uses the net force with the engine on; C uses the thrust; D adds the thrust and the resistance.', f=sci(f), m=sci(m), U=M2, u=sf(u), t=sf(t))))

# MC38 石頭在水中下沉
m, U_ = 0.50, 3.0
W_ = m * G
a = (W_ - U_) / m
Q.append(mc(2,
    S(r'一塊 @m@ kg 的石頭在水中豎直下沉。某一刻，水對石頭的向上總力（包括水的阻力）為 @U@ N。石頭在該刻的加速度是多少？（取 $g=9.81$ @UU@）', m=sf(m), U=sf(U_), UU=U2),
    S(r'A stone of mass @m@ kg sinks vertically in water. At a certain instant, the total upward force from the water on the stone (including water resistance) is @U@ N. What is the acceleration of the stone at that instant? (Take $g=9.81$ @UU@.)', m=sf(m), U=sf(U_), UU=U2),
    ('%s，向下' % q2(a), '%s downwards' % q2(a)),
    [('%s，向上' % q2(U_ / m), '%s upwards' % q2(U_ / m)), ('%s，向下' % q2(G, 3), '%s downwards' % q2(G, 3)),
     ('%s，向下' % q2((W_ + U_) / m), '%s downwards' % q2((W_ + U_) / m))], 'B',
    S(r'$W=@m@\times9.81=@W@$ N。合力 $=@W@-@U@=@n@$ N（向下），$a=\dfrac{@n@}{@m@}=@a@@UU@$，向下。A 漏了重量；C 漏了水的向上力；D 把兩力相加。', m=sf(m), W=sf(W_, 3), U=sf(U_), n=sf(W_ - U_, 3), a=sf(a), UU=M2),
    S(r'$W=@m@\times9.81=@W@$ N. Net force $=@W@-@U@=@n@$ N (down), $a=\dfrac{@n@}{@m@}=@a@@UU@$ downwards. A ignores the weight; C ignores the upward force of the water; D adds the two forces.', m=sf(m), W=sf(W_, 3), U=sf(U_), n=sf(W_ - U_, 3), a=sf(a), UU=M2)))

# MC39 由靜止行駛的距離
m, F, f, t = 1000.0, 2500.0, 500.0, 5.0
a = (F - f) / m
s = 0.5 * a * t ** 2
Q.append(mc(2,
    S(r'一輛 @m@ kg 的汽車由靜止開始在水平直路上行駛，驅動力為 @F@ N，總阻力為 @f@ N。汽車在首 @t@ s 內行駛的距離是多少？', m=sf(m), F=sf(F), f=sf(f), t=sf(t)),
    S(r'A car of mass @m@ kg starts from rest on a straight horizontal road. The driving force is @F@ N and the total resistance is @f@ N. How far does the car travel in the first @t@ s?', m=sf(m), F=sf(F), f=sf(f), t=sf(t)),
    '%s m' % sf(s), ['%s m' % sf(0.5 * F / m * t ** 2), '%s m' % sf(a * t ** 2), '%s m' % sf(a * t)], 'C',
    S(r'$a=\dfrac{@F@-@f@}{@m@}=@a@@U@$，$s=\tfrac{1}{2}at^2=\tfrac{1}{2}(@a@)(@t@)^2=@s@$ m。A 漏了阻力；B 漏了 $\tfrac{1}{2}$；D 計算的是速度 $at$，不是位移。', F=sf(F), f=sf(f), m=sf(m), a=sf(a), U=M2, t=sf(t), s=sf(s)),
    S(r'$a=\dfrac{@F@-@f@}{@m@}=@a@@U@$, $s=\tfrac{1}{2}at^2=\tfrac{1}{2}(@a@)(@t@)^2=@s@$ m. A ignores the resistance; B misses the $\tfrac{1}{2}$; D calculates the velocity $at$, not the displacement.', F=sf(F), f=sf(f), m=sf(m), a=sf(a), U=M2, t=sf(t), s=sf(s))))

# MC40 由速度求質量
F, t, v = 12.0, 4.0, 6.0
a = v / t
m = F / a
Q.append(mc(2,
    S(r'一個物體原本靜止，受一個 @F@ N 的恆定合力作用 @t@ s 後，速率為 @v@ @U@。物體的質量是多少？', F=sf(F), t=sf(t), v=sf(v), U=U1),
    S(r'An object initially at rest is acted on by a constant net force of @F@ N for @t@ s, after which its speed is @v@ @U@. What is the mass of the object?', F=sf(F), t=sf(t), v=sf(v), U=U1),
    '%s kg' % sf(m), ['%s kg' % sf(F / v), '%s kg' % sf(F / t), '%s kg' % sf(a / F)], 'D',
    S(r'$a=\dfrac{@v@-0}{@t@}=@a@@U@$，$m=\dfrac{F}{a}=\dfrac{@F@}{@a@}=@m@$ kg。A 用了 $F\div v$；B 用了 $F\div t$；C 用了 $a\div F$。', v=sf(v), t=sf(t), a=sf(a), U=M2, F=sf(F), m=sf(m)),
    S(r'$a=\dfrac{@v@-0}{@t@}=@a@@U@$, $m=\dfrac{F}{a}=\dfrac{@F@}{@a@}=@m@$ kg. A uses $F\div v$; B uses $F\div t$; C uses $a\div F$.', v=sf(v), t=sf(t), a=sf(a), U=M2, F=sf(F), m=sf(m))))

# MC41 推力撤去後的減速度
m, F, f = 3.0, 15.0, 6.0
Q.append(mc(2,
    S(r'一名工人以 @F@ N 的水平力推動一個 @m@ kg 的箱子在粗糙水平地面上前進，箱子所受的摩擦力為 @f@ N。工人突然停止推動，箱子繼續向前滑行。此時箱子減速度的量值是多少？', F=sf(F), m=sf(m), f=sf(f)),
    S(r'A worker pushes a @m@ kg box along a rough horizontal floor with a horizontal force of @F@ N. The friction on the box is @f@ N. The worker suddenly stops pushing and the box slides on. What is the magnitude of the deceleration of the box now?', F=sf(F), m=sf(m), f=sf(f)),
    q2(f / m), [q2((F - f) / m), q2(F / m), q2((F + f) / m)], 'A',
    S(r'停止推動後，水平方向只剩摩擦力 @f@ N：$a=\dfrac{@f@}{@m@}=@a@@U@$。B 是推動時的加速度；C 用了推力；D 把推力和摩擦力相加。', f=sf(f), m=sf(m), a=sf(f / m), U=M2),
    S(r'After the pushing stops, only the friction of @f@ N acts horizontally: $a=\dfrac{@f@}{@m@}=@a@@U@$. B is the acceleration while being pushed; C uses the pushing force; D adds the push and the friction.', f=sf(f), m=sf(m), a=sf(f / m), U=M2)))

# ======================= MC 難 =======================
# H1 剎車距離
m, u, Fb, f = 1200.0, 20.0, 6000.0, 600.0
a = (Fb + f) / m
s = u ** 2 / (2 * a)
Q.append(mc(3,
    S(r'一輛 @m@ kg 的汽車以 @u@ @U@ 在水平直路上行駛。司機踩剎車，剎車產生 @Fb@ N 的恆定阻力，另外汽車還受 @f@ N 的空氣阻力（假設恆定）。汽車由開始剎車至停下行駛了多遠？', m=sf(m), u=sf(u), U=U1, Fb=sf(Fb), f=sf(f)),
    S(r'A car of mass @m@ kg travels at @u@ @U@ along a straight horizontal road. The driver brakes, and the brakes produce a constant retarding force of @Fb@ N. The car also experiences an air resistance of @f@ N (assumed constant). How far does the car travel from the moment of braking until it stops?', m=sf(m), u=sf(u), U=U1, Fb=sf(Fb), f=sf(f)),
    '%s m' % sf(s), ['%s m' % sf(u ** 2 / (2 * Fb / m)), '%s m' % sf(u ** 2 / (2 * (Fb - f) / m)), '%s m' % sf(u ** 2 / a)], 'B',
    S(r'兩個力都向後：$a=-\dfrac{@Fb@+@f@}{@m@}=-@a@@U@$。$0=@u@^2+2(-@a@)s$，$s=@s@$ m。A 漏了空氣阻力；C 把空氣阻力當作向前；D 漏了 $2as$ 的 2。', Fb=sf(Fb), f=sf(f), m=sf(m), a=sf(a), U=M2, u=sf(u), s=sf(s)),
    S(r'Both forces act backwards: $a=-\dfrac{@Fb@+@f@}{@m@}=-@a@@U@$. $0=@u@^2+2(-@a@)s$, $s=@s@$ m. A ignores air resistance; C takes air resistance as acting forwards; D misses the 2 in $2as$.', Fb=sf(Fb), f=sf(f), m=sf(m), a=sf(a), U=M2, u=sf(u), s=sf(s))))

# H2 兩次拉力求 m 及 f
F1, a1, F2, a2 = 20.0, 2.0, 32.0, 5.0
m = (F2 - F1) / (a2 - a1)
f = F1 - m * a1
Q.append(mc(3,
    S(r'一個木箱在粗糙水平地面上受水平拉力拉動，摩擦力恆定。拉力為 @F1@ N 時，木箱的加速度為 @a1@ @U@；拉力為 @F2@ N 時，加速度為 @a2@ @U@。木箱的質量及摩擦力是多少？', F1=sf(F1), a1=sf(a1), F2=sf(F2), a2=sf(a2), U=U2),
    S(r'A crate is pulled by a horizontal force along a rough horizontal floor, and the friction is constant. When the pull is @F1@ N, the acceleration of the crate is @a1@ @U@; when the pull is @F2@ N, the acceleration is @a2@ @U@. What are the mass of the crate and the friction?', F1=sf(F1), a1=sf(a1), F2=sf(F2), a2=sf(a2), U=U2),
    ('質量 %s kg，摩擦力 %s N' % (sf(m), sf(f)), 'mass %s kg, friction %s N' % (sf(m), sf(f))),
    [('質量 %s kg，摩擦力 0 N' % sf(F1 / a1), 'mass %s kg, friction 0 N' % sf(F1 / a1)),
     ('質量 %s kg，摩擦力 %s N' % (sf(m), sf(m * a1)), 'mass %s kg, friction %s N' % (sf(m), sf(m * a1))),
     ('質量 %s kg，摩擦力 %s N' % (sf(F2 / a2), sf(F1 - F2 / a2 * a1)), 'mass %s kg, friction %s N' % (sf(F2 / a2), sf(F1 - F2 / a2 * a1)))], 'B',
    S(r'$@F1@-f=2.0m$ 及 $@F2@-f=5.0m$。相減：$@dF@=3.0m$，$m=@m@$ kg；$f=@F1@-@m@\times2.0=@f@$ N。A 用 $\dfrac{F}{a}$ 而忽略摩擦力；C 把 $ma$ 當作摩擦力；D 用了 $\dfrac{@F2@}{@a2@}$ 作質量。', F1=sf(F1), F2=sf(F2), dF=sf(F2 - F1), m=sf(m), f=sf(f), a2=sf(a2)),
    S(r'$@F1@-f=2.0m$ and $@F2@-f=5.0m$. Subtracting: $@dF@=3.0m$, $m=@m@$ kg; $f=@F1@-@m@\times2.0=@f@$ N. A uses $\dfrac{F}{a}$, ignoring friction; C takes $ma$ as the friction; D uses $\dfrac{@F2@}{@a2@}$ as the mass.', F1=sf(F1), F2=sf(F2), dF=sf(F2 - F1), m=sf(m), f=sf(f), a2=sf(a2))))

# H3 判斷：沒有補償摩擦的 a-F 圖
Q.append(mc(3,
    r'一名學生在水平跑道上研究小車的加速度 $a$ 與拉力 $F$ 的關係，沒有補償摩擦。所得的 $a$–$F$ 線圖是一條直線，在 $F=F_0$ 處與 $F$ 軸相交，如圖所示。假設摩擦力恆定，以下哪些敘述是正確的？\par (1) 小車所受的摩擦力等於 $F_0$。\par (2) 直線的斜率等於 $\dfrac{1}{m}$，$m$ 為小車的質量。\par (3) 若把跑道一端墊高至恰好補償摩擦，新的直線會通過原點，而斜率不變。',
    r'A student investigates the relationship between the acceleration $a$ of a trolley and the pulling force $F$ on a horizontal runway, without compensating for friction. The $a$–$F$ graph obtained is a straight line which cuts the $F$-axis at $F=F_0$, as shown. Assuming the friction is constant, which of the following statements are correct?\par (1) The friction on the trolley equals $F_0$.\par (2) The slope of the line equals $\dfrac{1}{m}$, where $m$ is the mass of the trolley.\par (3) If one end of the runway is raised just enough to compensate for friction, the new line passes through the origin with the same slope.',
    st('123'), [st('1'), st('12'), st('13')], 'C',
    r'$F-F_0=ma$，即 $a=\dfrac{1}{m}F-\dfrac{F_0}{m}$：截距 $F_0$ 是摩擦力，(1) 對；斜率 $\dfrac{1}{m}$，(2) 對。補償摩擦後 $a=\dfrac{F}{m}$，直線通過原點，質量不變所以斜率不變，(3) 對。',
    r'$F-F_0=ma$, i.e. $a=\dfrac{1}{m}F-\dfrac{F_0}{m}$: the intercept $F_0$ is the friction, so (1) is correct; the slope is $\dfrac{1}{m}$, so (2) is correct. With friction compensated, $a=\dfrac{F}{m}$, a line through the origin; the mass is unchanged, so the slope is unchanged and (3) is correct.',
    **figs(graph, '$F$', '$a$', 8, 6, 1, 1, [[(2, 0), (8, 5.4)]], xt=100, yt=100, c=0.4, marks=[(2, 0, '$F_0$', 'below')])))

# H4 火車阻力增加
m, a1, f1, a2 = 5.0e5, 0.30, 5.0e4, 0.10
F = m * a1 + f1
f2 = F - m * a2
Q.append(mc(3,
    S(r'一列質量為 $@m@$ kg 的火車在平直路軌上行駛，機車的驅動力保持不變。當阻力為 $@f1@$ N 時，火車的加速度為 @a1@ @U@。後來火車速率增加，阻力隨之增加，加速度減至 @a2@ @U@。此時火車所受的阻力是多少？', m=sci(m), f1=sci(f1), a1=sf(a1), a2=sf(a2), U=U2),
    S(r'A train of mass $@m@$ kg moves along a straight horizontal track. The driving force of the locomotive stays constant. When the resistance is $@f1@$ N, the acceleration of the train is @a1@ @U@. Later the speed increases, the resistance increases, and the acceleration drops to @a2@ @U@. What is the resistance on the train now?', m=sci(m), f1=sci(f1), a1=sf(a1), a2=sf(a2), U=U2),
    qNs(f2), [qNs(f1), qNs(f1 * a2 / a1), qNs(m * a1 - m * a2)], 'D',
    S(r'驅動力 $F=(@m@)(@a1@)+@f1@=@F@$ N。之後 $@F@-f=(@m@)(@a2@)$，$f=@f2@$ N。A 以為阻力不變；B 以為阻力與加速度成正比；C 只計算了合力的減少。', m=sci(m), a1=sf(a1), f1=sci(f1), F=sci(F), a2=sf(a2), f2=sci(f2)),
    S(r'Driving force $F=(@m@)(@a1@)+@f1@=@F@$ N. Afterwards $@F@-f=(@m@)(@a2@)$, $f=@f2@$ N. A assumes the resistance is unchanged; B takes the resistance as proportional to the acceleration; C finds only the decrease in net force.', m=sci(m), a1=sf(a1), f1=sci(f1), F=sci(F), a2=sf(a2), f2=sci(f2))))

# H5 速度反向
m, u, F, t = 2.0, 6.0, 4.0, 5.0
a = -F / m
v = u + a * t
Q.append(mc(3,
    S(r'一個 @m@ kg 的物體在光滑水平面上以 @u@ @U@ 向右運動。由某一刻起，一個 @F@ N 向左的恆定水平力作用於物體。該力作用 @t@ s 後，物體的速度是多少？', m=sf(m), u=sf(u), U=U1, F=sf(F), t=sf(t)),
    S(r'An object of mass @m@ kg moves to the right at @u@ @U@ on a smooth horizontal surface. From a certain instant, a constant horizontal force of @F@ N to the left acts on it. What is the velocity of the object @t@ s after the force starts to act?', m=sf(m), u=sf(u), U=U1, F=sf(F), t=sf(t)),
    ('%s，向左' % q1(-v), '%s to the left' % q1(-v)),
    [('0（物體停下後保持靜止）', '0 (the object stops and stays at rest)'), ('%s，向右' % q1(-v), '%s to the right' % q1(-v)),
     ('%s，向右' % q1(u - a * t), '%s to the right' % q1(u - a * t))], 'A',
    S(r'取向右為正：$a=-\dfrac{@F@}{@m@}=-2.0@U@$，$v=u+at=@u@+(-2.0)(@t@)=-@v@$ @U1@，即向左 @v@ @U1@。力一直作用，物體停下後會向左加速，所以 B 錯；C 方向錯；D 把加速度當作向右。', F=sf(F), m=sf(m), U=M2, u=sf(u), t=sf(t), v=sf(-v), U1=U1),
    S(r'Taking rightwards as positive: $a=-\dfrac{@F@}{@m@}=-2.0@U@$, $v=u+at=@u@+(-2.0)(@t@)=-@v@$ @U1@, i.e. @v@ @U1@ to the left. The force keeps acting, so after stopping the object accelerates to the left; B is wrong. C has the wrong direction; D takes the acceleration as being to the right.', F=sf(F), m=sf(m), U=M2, u=sf(u), t=sf(t), v=sf(-v), U1=U1)))

# H6 模型火箭燃燒完
m, F, t = 0.80, 20.0, 2.0
W_ = m * G
a = (F - W_) / m
v = a * t
Q.append(mc(3,
    S(r'一枚 @m@ kg 的模型火箭由靜止豎直升空，引擎提供 @F@ N 的恆定推力，燃燒 @t@ s。不計空氣阻力及火箭質量的改變。引擎停止時火箭的速率是多少？（取 $g=9.81$ @U@）', m=sf(m), F=sf(F), t=sf(t), U=U2),
    S(r'A model rocket of mass @m@ kg is launched vertically from rest. Its engine provides a constant thrust of @F@ N for @t@ s. Ignore air resistance and any change in the mass of the rocket. What is the speed of the rocket when the engine stops? (Take $g=9.81$ @U@.)', m=sf(m), F=sf(F), t=sf(t), U=U2),
    q1(v), [q1(F / m * t), q1((F + W_) / m * t), q1(a)], 'B',
    S(r'$a=\dfrac{@F@-@m@\times9.81}{@m@}=\dfrac{@n@}{@m@}=@a@@U@$，$v=at=@a@\times@t@=@v@$ @U1@。A 漏了重量；C 把重量加到推力上；D 是加速度的數值，忘記乘時間。', F=sf(F), m=sf(m), n=sf(F - W_, 3), a=sf(a, 3), U=M2, t=sf(t), v=sf(v), U1=U1),
    S(r'$a=\dfrac{@F@-@m@\times9.81}{@m@}=\dfrac{@n@}{@m@}=@a@@U@$, $v=at=@a@\times@t@=@v@$ @U1@. A ignores the weight; C adds the weight to the thrust; D is the value of the acceleration, without multiplying by the time.', F=sf(F), m=sf(m), n=sf(F - W_, 3), a=sf(a, 3), U=M2, t=sf(t), v=sf(v), U1=U1)))

# H7 由滑行距離求摩擦，再求推動時加速度
m, u, s, P_ = 2.0, 5.0, 6.25, 10.0
dec = u ** 2 / (2 * s)
f = m * dec
a = (P_ - f) / m
Q.append(mc(3,
    S(r'一個 @m@ kg 的木塊以 @u@ @U@ 在粗糙水平地面上滑行，滑行 @s@ m 後停下。現以 @P@ N 的水平力在同一地面上由靜止推動該木塊。假設摩擦力恆定，木塊的加速度是多少？', m=sf(m), u=sf(u), U=U1, s=sf(s, 3), P=sf(P_)),
    S(r'A block of mass @m@ kg slides at @u@ @U@ on a rough horizontal floor and stops after @s@ m. The block is then pushed from rest on the same floor with a horizontal force of @P@ N. Assuming the friction is constant, what is the acceleration of the block?', m=sf(m), u=sf(u), U=U1, s=sf(s, 3), P=sf(P_)),
    q2(a), [q2(P_ / m), q2((P_ - m * u ** 2 / s) / m), q2((P_ + f) / m)], 'C',
    S(r'滑行時：$0=@u@^2-2a(@s@)$，減速度 $=@d@@U@$，摩擦力 $f=@m@\times@d@=@f@$ N。推動時 $a=\dfrac{@P@-@f@}{@m@}=@a@@U@$。A 漏了摩擦力；B 求減速度時漏了 2；D 把摩擦力加上。', u=sf(u), s=sf(s, 3), d=sf(dec), U=M2, m=sf(m), f=sf(f), P=sf(P_), a=sf(a)),
    S(r'While sliding: $0=@u@^2-2a(@s@)$, deceleration $=@d@@U@$, friction $f=@m@\times@d@=@f@$ N. When pushed, $a=\dfrac{@P@-@f@}{@m@}=@a@@U@$. A ignores friction; B misses the 2 when finding the deceleration; D adds the friction.', u=sf(u), s=sf(s, 3), d=sf(dec), U=M2, m=sf(m), f=sf(f), P=sf(P_), a=sf(a))))

# H8 兩物體黏在一起
aP, aQ = 6.0, 3.0
a = 1 / (1 / aP + 1 / aQ)
Q.append(mc(3,
    S(r'一個恆定的水平力 $F$ 單獨作用於放在光滑水平面上的物體 P 時，P 的加速度為 @aP@ @U@；同一力單獨作用於物體 Q 時，Q 的加速度為 @aQ@ @U@。現把 P 和 Q 黏在一起，再以同一力 $F$ 拉動。它們的加速度是多少？', aP=sf(aP), aQ=sf(aQ), U=U2),
    S(r'When a constant horizontal force $F$ acts on object P alone on a smooth horizontal surface, the acceleration of P is @aP@ @U@. When the same force acts on object Q alone, the acceleration of Q is @aQ@ @U@. P and Q are now stuck together and pulled by the same force $F$. What is their acceleration?', aP=sf(aP), aQ=sf(aQ), U=U2),
    q2(a), [q2((aP + aQ) / 2), q2(aP + aQ), q2(aP - aQ)], 'D',
    S(r'$m_P=\dfrac{F}{@aP@}$，$m_Q=\dfrac{F}{@aQ@}$，總質量 $=\dfrac{F}{@aP@}+\dfrac{F}{@aQ@}=\dfrac{F}{2.0}$，所以 $a=@a@@U@$。A 取了平均值；B 把加速度相加；C 把加速度相減——加速度不可以這樣直接加減，要先由 $F=ma$ 找質量。', aP=sf(aP), aQ=sf(aQ), a=sf(a), U=M2),
    S(r'$m_P=\dfrac{F}{@aP@}$, $m_Q=\dfrac{F}{@aQ@}$, total mass $=\dfrac{F}{@aP@}+\dfrac{F}{@aQ@}=\dfrac{F}{2.0}$, so $a=@a@@U@$. A takes the average; B adds the accelerations; C subtracts them. Accelerations cannot be combined like this; find the masses from $F=ma$ first.', aP=sf(aP), aQ=sf(aQ), a=sf(a), U=M2)))

# H9 驅動力之比（v-t 圖）
m, f, v1, t1 = 1000.0, 800.0, 20.0, 10.0
a = v1 / t1
F1 = m * a + f
F2 = f
Q.append(mc(3,
    S(r'一輛 @m@ kg 的汽車沿水平直路行駛，圖示它的速度－時間線圖。汽車所受的阻力恆為 @f@ N。在 $t=0$ 至 10 s 期間的驅動力與在 $t=10$ s 至 30 s 期間的驅動力之比是多少？', m=sf(m), f=sf(f)),
    S(r'A car of mass @m@ kg travels along a straight horizontal road. The figure shows its velocity–time graph. The resistance on the car is constant at @f@ N. What is the ratio of the driving force during $t=0$ to 10 s to the driving force during $t=10$ s to 30 s?', m=sf(m), f=sf(f)),
    '%s : 1' % sf(F1 / F2), ['%s : 1' % sf(m * a / F2), '1 : 1', '%s : 1' % sf((m * a + 2 * f) / F2)], 'B',
    S(r'0–10 s：$a=\dfrac{20}{10}=2.0@U@$，$F_1=@m@\times2.0+@f@=@F1@$ N。10–30 s：勻速，合力為零，$F_2=$ 阻力 $=@f@$ N。$F_1:F_2=@F1@:@f@=@r@:1$。A 第一段漏了阻力；C 以為兩段的驅動力相同；D 多加了一次阻力。', U=M2, m=sf(m), f=sf(f), F1=sf(F1), r=sf(F1 / F2)),
    S(r'0–10 s: $a=\dfrac{20}{10}=2.0@U@$, $F_1=@m@\times2.0+@f@=@F1@$ N. 10–30 s: constant velocity, net force zero, $F_2=$ resistance $=@f@$ N. $F_1:F_2=@F1@:@f@=@r@:1$. A ignores the resistance in the first stage; C assumes the same driving force; D adds the resistance twice.', U=M2, m=sf(m), f=sf(f), F1=sf(F1), r=sf(F1 / F2)),
    **figs(vtg, 30, 25, 5, 5, [[(0, 0), (10, 20), (30, 20)]], xt=2)))

# H10 阻力與速率成正比
m, F, k = 800.0, 2000.0, 200.0   # R = 200 v
v = 4.0
a = (F - k * v) / m
Q.append(mc(3,
    S(r'一艘 @m@ kg 的小艇在平靜水面上沿直線行駛，引擎提供 @F@ N 的恆定推力。水的阻力與小艇的速率成正比：速率為 2.0 @U1@ 時，阻力為 400 N。當小艇的速率為 @v@ @U1@ 時，它的加速度是多少？', m=sf(m), F=sf(F), v=sf(v), U1=U1),
    S(r'A boat of mass @m@ kg moves in a straight line on calm water. The engine provides a constant forward force of @F@ N. The water resistance is proportional to the speed of the boat: at 2.0 @U1@ the resistance is 400 N. What is the acceleration of the boat when its speed is @v@ @U1@?', m=sf(m), F=sf(F), v=sf(v), U1=U1),
    q2(a), [q2((F - 400) / m), q2(F / m), q2((F - 1600) / m)], 'A',
    S(r'速率加倍，阻力亦加倍：$R=800$ N。$a=\dfrac{@F@-800}{@m@}=@a@@U@$。B 沒有更新阻力（仍用 400 N）；C 漏了阻力；D 以為阻力與速率的平方成正比（1600 N）。', F=sf(F), m=sf(m), a=sf(a), U=M2),
    S(r'Doubling the speed doubles the resistance: $R=800$ N. $a=\dfrac{@F@-800}{@m@}=@a@@U@$. B does not update the resistance (still 400 N); C ignores the resistance; D treats the resistance as proportional to speed squared (1600 N).', F=sf(F), m=sf(m), a=sf(a), U=M2)))

# ======================= SQ 易 =======================
# SQ1
m, F, f = 6.0, 30.0, 12.0
a = (F - f) / m
Q.append(sq(1,
    S(r'一個 @m@ kg 的木箱受 @F@ N 的水平拉力，在粗糙水平地面上向右移動，木箱所受的摩擦力為 @f@ N，如圖所示。', m=sf(m), F=sf(F), f=sf(f)),
    S(r'A crate of mass @m@ kg is pulled to the right along a rough horizontal floor by a horizontal force of @F@ N. The friction on the crate is @f@ N, as shown.', m=sf(m), F=sf(F), f=sf(f)),
    [P(1, 2, r'求作用於木箱的合力。', r'Find the net force on the crate.',
       S(r'合力 $=@F@-@f@=@n@$ N（向右）', F=sf(F), f=sf(f), n=sf(F - f)), S(r'Net force $=@F@-@f@=@n@$ N (to the right)', F=sf(F), f=sf(f), n=sf(F - f)), '1A'),
     P(2, 2, r'求木箱的加速度。', r'Find the acceleration of the crate.',
       S(r'$a=\dfrac{F_{\text{net}}}{m}=\dfrac{@n@}{@m@}$ (1M) $=@a@@U@$，向右 (1A)', n=sf(F - f), m=sf(m), a=sf(a), U=M2),
       S(r'$a=\dfrac{F_{\text{net}}}{m}=\dfrac{@n@}{@m@}$ (1M) $=@a@@U@$ to the right (1A)', n=sf(F - f), m=sf(m), a=sf(a), U=M2), '1M+1A')],
    **figs(hfig, 'box', [(1, '30 N', None), (-1, ('摩擦力 12 N', 'friction 12 N'), 0.12)], lab='6.0 kg')))

# SQ2 狗拉雪橇
m, F, f, t = 50.0, 150.0, 40.0, 4.0
a = (F - f) / m
v = a * t
Q.append(sq(1,
    S(r'一組雪橇狗以一條水平的繩拉動雪橇，雪橇連乘客的總質量為 @m@ kg。繩的張力為 @F@ N，雪地對雪橇的阻力為 @f@ N。雪橇由靜止開始運動。', m=sf(m), F=sf(F, 3), f=sf(f)),
    S(r'A team of sledge dogs pulls a sledge with a horizontal rope. The sledge and its passenger have a total mass of @m@ kg. The tension in the rope is @F@ N and the resistance from the snow on the sledge is @f@ N. The sledge starts from rest.', m=sf(m), F=sf(F, 3), f=sf(f)),
    [P(2, 3, r'求雪橇的加速度。', r'Find the acceleration of the sledge.',
       S(r'$@F@-@f@=@m@a$ (1M)，$a=@a@@U@$ (1A)', F=sf(F, 3), f=sf(f), m=sf(m), a=sf(a), U=M2),
       S(r'$@F@-@f@=@m@a$ (1M), $a=@a@@U@$ (1A)', F=sf(F, 3), f=sf(f), m=sf(m), a=sf(a), U=M2), '1M+1A'),
     P(2, 3, S(r'求雪橇在 @t@ s 後的速率。', t=sf(t)), S(r'Find the speed of the sledge after @t@ s.', t=sf(t)),
       S(r'$v=u+at=0+@a@\times@t@$ (1M) $=@v@$ @U1@ (1A)', a=sf(a), t=sf(t), v=sf(v), U1=U1),
       S(r'$v=u+at=0+@a@\times@t@$ (1M) $=@v@$ @U1@ (1A)', a=sf(a), t=sf(t), v=sf(v), U1=U1), '1M+1A')],
    **figs(hfig, 'sled', [(1, ('張力 150 N', 'tension 150 N'), None), (-1, ('阻力 40 N', 'resistance 40 N'), 0.2)], lab='50 kg')))

# SQ3 汽車
m, F, f, a2 = 1000.0, 3200.0, 800.0, 3.0
a = (F - f) / m
F2 = m * a2 + f
Q.append(sq(1,
    S(r'一輛 @m@ kg 的汽車在水平直路上行駛。圖示作用於汽車的水平力：驅動力 @F@ N 及總阻力 @f@ N。', m=sf(m), F=sf(F), f=sf(f)),
    S(r'A car of mass @m@ kg travels along a straight horizontal road. The figure shows the horizontal forces on the car: a driving force of @F@ N and a total resistance of @f@ N.', m=sf(m), F=sf(F), f=sf(f)),
    [P(2, 3, r'求汽車的加速度。', r'Find the acceleration of the car.',
       S(r'$@F@-@f@=@m@a$ (1M)，$a=@a@@U@$ (1A)', F=sf(F), f=sf(f), m=sf(m), a=sf(a), U=M2),
       S(r'$@F@-@f@=@m@a$ (1M), $a=@a@@U@$ (1A)', F=sf(F), f=sf(f), m=sf(m), a=sf(a), U=M2), '1M+1A'),
     P(2, 3, S(r'司機想令汽車以 @a2@ @U@ 加速，而阻力不變。所需的驅動力是多少？', a2=sf(a2), U=U2),
       S(r'The driver wants the car to accelerate at @a2@ @U@ with the resistance unchanged. What driving force is needed?', a2=sf(a2), U=U2),
       S(r'$F-@f@=@m@\times@a2@$ (1M)，$F=@F2@$ N (1A)', f=sf(f), m=sf(m), a2=sf(a2), F2=sf(F2)),
       S(r'$F-@f@=@m@\times@a2@$ (1M), $F=@F2@$ N (1A)', f=sf(f), m=sf(m), a2=sf(a2), F2=sf(F2)), '1M+1A')],
    **figs(hfig, 'car', [(1, ('驅動力 3200 N', 'driving force 3200 N'), None), (-1, ('阻力 800 N', 'resistance 800 N'), None)], lab='1000 kg')))

# SQ4 電動滑板車
m, v, t, f = 90.0, 6.0, 4.0, 45.0
a = v / t
Fn = m * a
Q.append(sq(1,
    S(r'一名騎電動滑板車的人連滑板車的總質量為 @m@ kg，在水平直路上由靜止開始勻加速，@t@ s 後速率達 @v@ @U1@。', m=sf(m), t=sf(t), v=sf(v), U1=U1),
    S(r'A rider on an electric scooter has a total mass (with the scooter) of @m@ kg. Starting from rest on a straight horizontal road, the scooter accelerates uniformly and reaches @v@ @U1@ after @t@ s.', m=sf(m), t=sf(t), v=sf(v), U1=U1),
    [P(1, 2, r'求滑板車的加速度。', r'Find the acceleration of the scooter.',
       S(r'$a=\dfrac{@v@-0}{@t@}=@a@@U@$', v=sf(v), t=sf(t), a=sf(a), U=M2), S(r'$a=\dfrac{@v@-0}{@t@}=@a@@U@$', v=sf(v), t=sf(t), a=sf(a), U=M2), '1A'),
     P(1, 2, r'求作用於人和滑板車的合力。', r'Find the net force on the rider and scooter.',
       S(r'$F=ma=@m@\times@a@=@F@$ N', m=sf(m), a=sf(a), F=sf(Fn, 3)), S(r'$F=ma=@m@\times@a@=@F@$ N', m=sf(m), a=sf(a), F=sf(Fn, 3)), '1A'),
     P(2, 3, S(r'若總阻力為 @f@ N，求滑板車馬達提供的向前力。', f=sf(f)), S(r'If the total resistance is @f@ N, find the forward force provided by the motor of the scooter.', f=sf(f)),
       S(r'$F-@f@=@Fn@$ (1M)，$F=@F@$ N (1A)', f=sf(f), Fn=sf(Fn, 3), F=sf(Fn + f)),
       S(r'$F-@f@=@Fn@$ (1M), $F=@F@$ N (1A)', f=sf(f), Fn=sf(Fn, 3), F=sf(Fn + f)), '1M+1A')]))

# SQ5 數據表 F-a
Fs = [0.20, 0.40, 0.60, 0.80]
k = 1.25
as_ = [k * x for x in Fs]
m = 1 / k
Q.append(sq(1,
    r'一名學生在已補償摩擦的跑道上，用不同的合力 $F$ 拉動同一輛小車，量得小車的加速度 $a$ 如下表所示。',
    r'On a friction-compensated runway, a student pulls the same trolley with different net forces $F$ and measures its acceleration $a$, as shown in the table.',
    [P(1, 2, r'從數據寫出 $a$ 與 $F$ 的關係。', r'State the relationship between $a$ and $F$ shown by the data.',
       r'$a$ 與 $F$ 成正比（$F$ 加倍，$a$ 亦加倍）。', r'$a$ is directly proportional to $F$ ($a$ doubles when $F$ doubles).', '1A'),
     P(2, 3, r'求小車的質量。', r'Find the mass of the trolley.',
       S(r'$m=\dfrac{F}{a}=\dfrac{0.20}{0.25}$ (1M) $=@m@$ kg (1A)', m=sf(m)), S(r'$m=\dfrac{F}{a}=\dfrac{0.20}{0.25}$ (1M) $=@m@$ kg (1A)', m=sf(m)), '1M+1A'),
     P(1, 2, r'預測合力為 1.0 N 時小車的加速度。', r'Predict the acceleration of the trolley when the net force is 1.0 N.',
       S(r'$a=\dfrac{1.0}{@m@}=@a@@U@$', m=sf(m), a=sf(1.0 / m, 3), U=M2), S(r'$a=\dfrac{1.0}{@m@}=@a@@U@$', m=sf(m), a=sf(1.0 / m, 3), U=M2), '1A')],
    **tfig([(r'$F$ / N', [sf(x) for x in Fs]), (r'$a$ / m s$^{-2}$', ['%.2f' % x for x in as_])],
           [(r'$F$ / N', [sf(x) for x in Fs]), (r'$a$ / m s$^{-2}$', ['%.2f' % x for x in as_])])))

# SQ6 足球
m, F = 0.45, 180.0
a = F / m
Q.append(sq(1,
    S(r'一名球員踢一個 @m@ kg 的足球，腳對足球的平均水平力為 @F@ N。（不計其他力）', m=sf(m), F=sf(F, 3)),
    S(r'A player kicks a football of mass @m@ kg. The average horizontal force of the foot on the ball is @F@ N. (Ignore other forces.)', m=sf(m), F=sf(F, 3)),
    [P(2, 2, r'求足球在被踢期間的平均加速度。', r'Find the average acceleration of the ball while it is being kicked.',
       S(r'$a=\dfrac{F}{m}=\dfrac{@F@}{@m@}$ (1M) $=@a@@U@$ (1A)', F=sf(F, 3), m=sf(m), a=sf(a), U=M2),
       S(r'$a=\dfrac{F}{m}=\dfrac{@F@}{@m@}$ (1M) $=@a@@U@$ (1A)', F=sf(F, 3), m=sf(m), a=sf(a), U=M2), '1M+1A'),
     P(2, 3, r'另一個較重的球受相同的平均力。解釋為何它的加速度較小。', r'Another, heavier ball is acted on by the same average force. Explain why its acceleration is smaller.',
       r'由 $a=\dfrac{F}{m}$，合力相同時，加速度與質量成反比 (1)。較重的球質量較大（慣性較大），所以加速度較小 (1)。',
       r'From $a=\dfrac{F}{m}$, for the same net force the acceleration is inversely proportional to the mass (1). The heavier ball has a larger mass (greater inertia), so its acceleration is smaller (1).', '1+1')]))

# SQ7 手推車 v-t 圖
m, v1, t1, f = 15.0, 1.2, 2.0, 6.0
a = v1 / t1
Q.append(sq(1,
    S(r'一名顧客推動一輛 @m@ kg 的手推車，手推車由靜止開始沿水平地面直線前進。圖示手推車首 2.0 s 的速度－時間線圖。', m=sf(m)),
    S(r'A shopper pushes a trolley of mass @m@ kg, which starts from rest and moves in a straight line on a horizontal floor. The figure shows its velocity–time graph for the first 2.0 s.', m=sf(m)),
    [P(1, 2, r'從線圖求手推車的加速度。', r'Find the acceleration of the trolley from the graph.',
       S(r'$a=$ 斜率 $=\dfrac{@v@}{@t@}=@a@@U@$', v=sf(v1), t=sf(t1), a=sf(a), U=M2), S(r'$a=$ slope $=\dfrac{@v@}{@t@}=@a@@U@$', v=sf(v1), t=sf(t1), a=sf(a), U=M2), '1A'),
     P(2, 2, r'求作用於手推車的合力。', r'Find the net force on the trolley.',
       S(r'$F=ma=@m@\times@a@$ (1M) $=@F@$ N (1A)', m=sf(m), a=sf(a), F=sf(m * a)), S(r'$F=ma=@m@\times@a@$ (1M) $=@F@$ N (1A)', m=sf(m), a=sf(a), F=sf(m * a)), '1M+1A'),
     P(1, 2, S(r'手推車所受的摩擦力為 @f@ N。求顧客的推力。', f=sf(f)), S(r'The friction on the trolley is @f@ N. Find the pushing force of the shopper.', f=sf(f)),
       S(r'推力 $=@F@+@f@=@P@$ N', F=sf(m * a), f=sf(f), P=sf(m * a + f)), S(r'Push $=@F@+@f@=@P@$ N', F=sf(m * a), f=sf(f), P=sf(m * a + f)), '1A')],
    **figs(vtg, 2.0, 1.2, 0.2, 0.2, [[(0, 0), (2.0, 1.2)]], xt=2, yt=2)))

# SQ8 快艇
m, F, f = 250.0, 800.0, 300.0
a = (F - f) / m
Q.append(sq(1,
    S(r'一艘 @m@ kg 的快艇在平靜水面上沿直線行駛。圖示作用於快艇的水平力。', m=sf(m, 3)),
    S(r'A speedboat of mass @m@ kg moves in a straight line on calm water. The figure shows the horizontal forces acting on it.', m=sf(m, 3)),
    [P(2, 3, r'求快艇的加速度。', r'Find the acceleration of the speedboat.',
       S(r'$@F@-@f@=@m@a$ (1M)，$a=@a@@U@$ (1A)', F=sf(F), f=sf(f), m=sf(m, 3), a=sf(a), U=M2),
       S(r'$@F@-@f@=@m@a$ (1M), $a=@a@@U@$ (1A)', F=sf(F), f=sf(f), m=sf(m, 3), a=sf(a), U=M2), '1M+1A'),
     P(2, 3, S(r'駕駛者把引擎推力減至 @f@ N，此時水的阻力仍為 @f@ N。描述快艇其後的運動，並解釋你的答案。', f=sf(f)),
       S(r'The driver reduces the engine thrust to @f@ N while the water resistance is still @f@ N. Describe the subsequent motion of the speedboat and explain your answer.', f=sf(f)),
       r'推力與阻力相等，合力為零，所以加速度為零 (1)。快艇以當時的速度作勻速直線運動 (1)。',
       r'The thrust equals the resistance, so the net force and hence the acceleration are zero (1). The boat moves at a constant velocity (the velocity it had at that moment) (1).', '1+1')],
    **figs(hfig, 'boat', [(1, ('推力 800 N', 'thrust 800 N'), None), (-1, ('阻力 300 N', 'resistance 300 N'), None)], lab='250 kg')))

# SQ9 玩具火箭
m, F = 0.50, 12.0
W_ = m * G
a = (F - W_) / m
Q.append(sq(1,
    S(r'一枚 @m@ kg 的水火箭在發射的一刻獲得 @F@ N 的向上推力，如圖所示。不計空氣阻力。（取 $g=9.81$ @U@）', m=sf(m), F=sf(F), U=U2),
    S(r'At the moment of launch, a water rocket of mass @m@ kg gets an upward thrust of @F@ N, as shown. Ignore air resistance. (Take $g=9.81$ @U@.)', m=sf(m), F=sf(F), U=U2),
    [P(1, 2, r'求火箭的重量。', r'Find the weight of the rocket.',
       S(r'$W=mg=@m@\times9.81=@W@$ N', m=sf(m), W=sf(W_, 3)), S(r'$W=mg=@m@\times9.81=@W@$ N', m=sf(m), W=sf(W_, 3)), '1A'),
     P(1, 2, r'求作用於火箭的合力。', r'Find the net force on the rocket.',
       S(r'$@F@-@W@=@n@$ N（向上）', F=sf(F), W=sf(W_, 3), n=sf(F - W_, 3)), S(r'$@F@-@W@=@n@$ N (upwards)', F=sf(F), W=sf(W_, 3), n=sf(F - W_, 3)), '1A'),
     P(2, 2, r'求火箭在該刻的加速度。', r'Find the acceleration of the rocket at that moment.',
       S(r'$a=\dfrac{@n@}{@m@}$ (1M) $=@a@@U@$，向上 (1A)', n=sf(F - W_, 3), m=sf(m), a=sf(a, 3), U=M2),
       S(r'$a=\dfrac{@n@}{@m@}$ (1M) $=@a@@U@$ upwards (1A)', n=sf(F - W_, 3), m=sf(m), a=sf(a, 3), U=M2), '1M+1A')],
    **figs(vfig, 'rocket', up=[('推力 12 N', 'thrust 12 N')], down=[('重量 $W$', 'weight $W$')], lab='0.50 kg')))

# ======================= SQ 中 =======================
# SQ10 實驗：補償摩擦、a-F 圖
k = 2.0  # a = 2.0 F
Q.append(sq(2,
    r'一名學生用以下裝置研究小車的加速度 $a$ 與合力 $F$ 的關係。小車以力感應器拉動，運動感應器量度小車的加速度。跑道的一端已墊高。',
    r'A student uses the set-up below to investigate how the acceleration $a$ of a trolley depends on the net force $F$. The trolley is pulled with a force sensor and a motion sensor measures its acceleration. One end of the runway has been raised.',
    [P(2, 3, r'描述如何調整跑道的傾斜度以補償摩擦，並說明怎樣知道已補償摩擦。',
       r'Describe how the slope of the runway is adjusted to compensate for friction, and state how you know that friction has been compensated.',
       r'把跑道一端慢慢墊高，輕推小車（不拉動）(1)。當小車沿跑道以勻速向下移動（例如運動感應器顯示速度不變／加速度為零），摩擦便已補償 (1)。',
       r'Raise one end of the runway gradually and give the trolley a gentle push (without pulling it) (1). When the trolley moves down the runway at a constant velocity (e.g. the motion sensor shows constant velocity / zero acceleration), friction has been compensated (1).', '1+1'),
     P(1, 2, r'為甚麼實驗期間要保持小車的質量不變？', r'Why must the mass of the trolley be kept constant during the experiment?',
       r'$a$ 同時受 $F$ 和 $m$ 影響；要公平測試，只可改變 $F$ 一個變量。', r'$a$ depends on both $F$ and $m$; for a fair test only $F$ may be changed.', '1A'),
     P(2, 3, r'圖示所得的 $a$–$F$ 線圖。求小車的質量。', r'The figure shows the $a$–$F$ graph obtained. Find the mass of the trolley.',
       S(r'斜率 $=\dfrac{1.2}{0.60}=2.0$ kg$^{-1}=\dfrac{1}{m}$ (1M)，$m=@m@$ kg (1A)', m=sf(1 / k)),
       S(r'Slope $=\dfrac{1.2}{0.60}=2.0$ kg$^{-1}=\dfrac{1}{m}$ (1M), $m=@m@$ kg (1A)', m=sf(1 / k)), '1M+1A',
       **figs(graph, '$F$ / N', ('$a$ / m s$^{-2}$', '$a$ / m s$^{-2}$'), 0.8, 1.6, 0.1, 0.2, [[(0, 0), (0.8, 1.6)]], xt=2, yt=2, c=0.45,
              dots=[(0.2, 0.4), (0.4, 0.8), (0.6, 1.2)]))],
    **figs(runway)))

# SQ11 a-m 數據
F = 0.60
ms = [0.50, 0.75, 1.00, 1.50]
as_ = [F / x for x in ms]
Q.append(sq(2,
    r'在一個實驗中，一個恆定的合力拉動一輛小車，小車上放有不同數目的砝碼。下表列出小車（連砝碼）的總質量 $m$ 及量得的加速度 $a$。',
    r'In an experiment, a constant net force pulls a trolley carrying different numbers of masses. The table shows the total mass $m$ of the trolley (with the masses) and the measured acceleration $a$.',
    [P(2, 3, r'計算每組數據的 $m\times a$，並說明結果顯示甚麼。', r'Calculate $m\times a$ for each set of data and state what the results show.',
       r'每組 $m\times a=0.60$ N (1)，乘積不變，顯示合力不變時 $a$ 與 $m$ 成反比 (1)。',
       r'$m\times a=0.60$ N for every set (1); the product is constant, so for a constant net force $a$ is inversely proportional to $m$ (1).', '1+1'),
     P(1, 2, r'預測總質量為 2.4 kg 時小車的加速度。', r'Predict the acceleration when the total mass is 2.4 kg.',
       S(r'$a=\dfrac{0.60}{2.4}=@a@@U@$', a=sf(F / 2.4, 2), U=M2), S(r'$a=\dfrac{0.60}{2.4}=@a@@U@$', a=sf(F / 2.4, 2), U=M2), '1A'),
     P(2, 3, r'實驗前跑道已補償摩擦。若沒有補償摩擦，量得的加速度會怎樣？解釋你的答案。',
       r'The runway was friction-compensated before the experiment. If friction had not been compensated, how would the measured accelerations be affected? Explain your answer.',
       r'量得的加速度會較小 (1)。因為合力等於拉力減去摩擦力，小於 0.60 N，所以 $a=\dfrac{F-f}{m}$ 較小 (1)。',
       r'The measured accelerations would be smaller (1), because the net force would be the pull minus friction, less than 0.60 N, so $a=\dfrac{F-f}{m}$ is smaller (1).', '1+1')],
    **tfig([(r'$m$ / kg', [sf(x) for x in ms]), (r'$a$ / m s$^{-2}$', [sf(x) for x in as_])],
           [(r'$m$ / kg', [sf(x) for x in ms]), (r'$a$ / m s$^{-2}$', [sf(x) for x in as_])])))

# SQ12 汽車剎車 v-t 圖
m, u, t, dm = 1200.0, 25.0, 5.0, 300.0
a = u / t
Fb = m * a
s = 0.5 * u * t
t2 = u / (Fb / (m + dm))
Q.append(sq(2,
    S(r'一輛 @m@ kg 的汽車在水平直路上剎車，圖示汽車由開始剎車至停下的速度－時間線圖。', m=sf(m)),
    S(r'A car of mass @m@ kg brakes on a straight horizontal road. The figure shows its velocity–time graph from the start of braking until it stops.', m=sf(m)),
    [P(1, 2, r'求汽車的減速度。', r'Find the deceleration of the car.',
       S(r'減速度 $=\dfrac{@u@}{@t@}=@a@@U@$', u=sf(u), t=sf(t), a=sf(a), U=M2), S(r'Deceleration $=\dfrac{@u@}{@t@}=@a@@U@$', u=sf(u), t=sf(t), a=sf(a), U=M2), '1A'),
     P(2, 2, r'求作用於汽車的合力的量值。', r'Find the magnitude of the net force on the car.',
       S(r'$F=ma=@m@\times@a@$ (1M) $=@F@$ N (1A)', m=sf(m), a=sf(a), F=sf(Fb)), S(r'$F=ma=@m@\times@a@$ (1M) $=@F@$ N (1A)', m=sf(m), a=sf(a), F=sf(Fb)), '1M+1A'),
     P(2, 2, r'求剎車距離。', r'Find the braking distance.',
       S(r'距離 $=$ 線下面積 $=\tfrac{1}{2}\times@t@\times@u@$ (1M) $=@s@$ m (1A)', t=sf(t), u=sf(u), s=sf(s, 3)),
       S(r'Distance $=$ area under graph $=\tfrac{1}{2}\times@t@\times@u@$ (1M) $=@s@$ m (1A)', t=sf(t), u=sf(u), s=sf(s, 3)), '1M+1A'),
     P(2, 3, S(r'汽車多載了 @dm@ kg 的乘客和行李，以相同速率開始剎車，合力與 (b) 相同。求汽車停下所需的時間。', dm=sf(dm)),
       S(r'The car now carries an extra @dm@ kg of passengers and luggage. It starts braking at the same speed and the net force is the same as in (b). Find the time it takes to stop.', dm=sf(dm)),
       S(r'$a=\dfrac{@F@}{@M@}=@a2@@U@$ (1M)，$t=\dfrac{@u@}{@a2@}=@t2@$ s (1A)', F=sf(Fb), M=sf(m + dm), a2=sf(Fb / (m + dm)), U=M2, u=sf(u), t2=sf(t2, 3)),
       S(r'$a=\dfrac{@F@}{@M@}=@a2@@U@$ (1M), $t=\dfrac{@u@}{@a2@}=@t2@$ s (1A)', F=sf(Fb), M=sf(m + dm), a2=sf(Fb / (m + dm)), U=M2, u=sf(u), t2=sf(t2, 3)), '1M+1A')],
    **figs(vtg, 6, 30, 1, 5, [[(0, 25), (5, 0)]])))

# SQ13 飛機起飛
m, F, f, v = 7.5e4, 2.0e5, 5.0e4, 80.0
a = (F - f) / m
s = v ** 2 / (2 * a)
Q.append(sq(2,
    S(r'一架 $@m@$ kg 的飛機在水平跑道上由靜止開始起飛，引擎的總推力為 $@F@$ N，平均阻力為 $@f@$ N，如圖所示。飛機的起飛速率為 @v@ @U1@。', m=sci(m), F=sci(F), f=sci(f), v=sf(v), U1=U1),
    S(r'An aeroplane of mass $@m@$ kg starts from rest on a horizontal runway. The total thrust of the engines is $@F@$ N and the average resistance is $@f@$ N, as shown. The take-off speed is @v@ @U1@.', m=sci(m), F=sci(F), f=sci(f), v=sf(v), U1=U1),
    [P(2, 3, r'求飛機的平均加速度。', r'Find the average acceleration of the aeroplane.',
       S(r'$(@F@)-(@f@)=(@m@)a$ (1M)，$a=@a@@U@$ (1A)', F=sci(F), f=sci(f), m=sci(m), a=sf(a), U=M2),
       S(r'$(@F@)-(@f@)=(@m@)a$ (1M), $a=@a@@U@$ (1A)', F=sci(F), f=sci(f), m=sci(m), a=sf(a), U=M2), '1M+1A'),
     P(2, 3, r'求飛機達到起飛速率所需的最短跑道長度。', r'Find the minimum length of runway needed for the aeroplane to reach its take-off speed.',
       S(r'$v^2=u^2+2as$：$@v@^2=0+2(@a@)s$ (1M)，$s=@s@$ m (1A)', v=sf(v), a=sf(a), s=sf(s)),
       S(r'$v^2=u^2+2as$: $@v@^2=0+2(@a@)s$ (1M), $s=@s@$ m (1A)', v=sf(v), a=sf(a), s=sf(s)), '1M+1A'),
     P(2, 3, r'實際上，飛機愈快，所受的空氣阻力愈大。解釋這對飛機的加速度及所需跑道長度的影響。',
       r'In reality, the air resistance on the aeroplane increases as it goes faster. Explain how this affects the acceleration and the length of runway needed.',
       r'推力不變而阻力增加，合力減少，所以加速度隨速率增加而減少 (1)。平均加速度較小，所需的跑道會比 (b) 的答案長 (1)。',
       r'With the thrust constant and the resistance increasing, the net force decreases, so the acceleration decreases as the speed increases (1). The average acceleration is smaller, so a longer runway than the answer to (b) is needed (1).', '1+1')],
    **figs(hfig, 'plane', [(1, (r'推力 $2.0\times10^{5}$ N', r'thrust $2.0\times10^{5}$ N'), None), (-1, (r'阻力 $5.0\times10^{4}$ N', r'resistance $5.0\times10^{4}$ N'), None)], lab='', alen=1.3)))

# SQ14 單車 v-t：踏車後滑行
m, v1, t1, t2 = 80.0, 6.0, 8.0, 20.0
dec = v1 / (t2 - t1)
f = m * dec
a1 = v1 / t1
F = m * a1 + f
Q.append(sq(2,
    S(r'一名單車手（連單車共 @m@ kg）由靜止開始在水平直路上踏單車，8.0 s 後停止踏單車，讓單車滑行至停下。圖示單車的速度－時間線圖。假設阻力在整個過程中恆定。', m=sf(m)),
    S(r'A cyclist (total mass @m@ kg with the bicycle) starts from rest on a straight horizontal road. After 8.0 s she stops pedalling and lets the bicycle coast to rest. The figure shows the velocity–time graph. Assume the resistance is constant throughout.', m=sf(m)),
    [P(2, 3, r'利用 $t=8.0$ s 至 20 s 的一段，求作用於單車的阻力。', r'Using the part from $t=8.0$ s to 20 s, find the resistance on the bicycle.',
       S(r'減速度 $=\dfrac{@v@}{12}=@d@@U@$ (1M)；阻力 $=@m@\times@d@=@f@$ N (1A)', v=sf(v1), d=sf(dec), U=M2, m=sf(m), f=sf(f)),
       S(r'Deceleration $=\dfrac{@v@}{12}=@d@@U@$ (1M); resistance $=@m@\times@d@=@f@$ N (1A)', v=sf(v1), d=sf(dec), U=M2, m=sf(m), f=sf(f)), '1M+1A'),
     P(2, 3, r'求首 8.0 s 內單車手踏單車產生的向前力。', r'Find the forward force produced by pedalling during the first 8.0 s.',
       S(r'$a=\dfrac{@v@}{8.0}=@a@@U@$；$F-@f@=@m@\times@a@$ (1M)，$F=@F@$ N (1A)', v=sf(v1), a=sf(a1), U=M2, f=sf(f), m=sf(m), F=sf(F)),
       S(r'$a=\dfrac{@v@}{8.0}=@a@@U@$; $F-@f@=@m@\times@a@$ (1M), $F=@F@$ N (1A)', v=sf(v1), a=sf(a1), U=M2, f=sf(f), m=sf(m), F=sf(F)), '1M+1A'),
     P(1, 2, r'一名學生說：「停止踏單車後，單車沒有受力，所以會慢下來。」指出這句話的錯處。',
       r'A student says, "After the cyclist stops pedalling, no force acts on the bicycle, so it slows down." Point out what is wrong with this statement.',
       r'單車仍受向後的阻力，正是這個合力使單車減速（若真的沒有受力，單車會保持勻速）。', r'The bicycle still experiences a backward resistance; this net force causes the deceleration (with no force at all it would keep a constant velocity).', '1A')],
    **figs(vtg, 20, 8, 2, 1, [[(0, 0), (8, 6), (20, 0)]], xt=2, yt=2)))

# SQ15 冰壺
m, u, s, r = 19.0, 3.0, 30.0, 0.25
dec = u ** 2 / (2 * s)
f = m * dec
s2 = u ** 2 / (2 * dec * (1 - r))
Q.append(sq(2,
    S(r'一塊 @m@ kg 的冰壺以 @u@ @U1@ 在水平冰面上滑行，滑行 @s@ m 後停下。假設冰面對冰壺的摩擦力恆定。', m=sf(m), u=sf(u), U1=U1, s=sf(s)),
    S(r'A curling stone of mass @m@ kg slides on horizontal ice at @u@ @U1@ and stops after @s@ m. Assume the friction of the ice on the stone is constant.', m=sf(m), u=sf(u), U1=U1, s=sf(s)),
    [P(2, 3, r'求冰壺的減速度。', r'Find the deceleration of the stone.',
       S(r'$0=@u@^2-2a(@s@)$ (1M)，$a=@d@@U@$ (1A)', u=sf(u), s=sf(s), d=sf(dec), U=M2), S(r'$0=@u@^2-2a(@s@)$ (1M), $a=@d@@U@$ (1A)', u=sf(u), s=sf(s), d=sf(dec), U=M2), '1M+1A'),
     P(1, 2, r'求摩擦力。', r'Find the friction.',
       S(r'$f=ma=@m@\times@d@=@f@$ N', m=sf(m), d=sf(dec), f=sf(f)), S(r'$f=ma=@m@\times@d@=@f@$ N', m=sf(m), d=sf(dec), f=sf(f)), '1A'),
     P(2, 3, S(r'隊員在冰壺前面掃冰，使摩擦力減少 25%。若冰壺以相同速率開始滑行，預測它滑行多遠才停下。'),
       S(r'Team members sweep the ice in front of the stone, reducing the friction by 25%. If the stone starts at the same speed, predict how far it slides before stopping.'),
       S(r'新減速度 $=0.75\times@d@=@d2@@U@$ (1M)；$s=\dfrac{@u@^2}{2(@d2@)}=@s2@$ m (1A)', d=sf(dec), d2=sf(0.75 * dec, 3), U=M2, u=sf(u), s2=sf(s2)),
       S(r'New deceleration $=0.75\times@d@=@d2@@U@$ (1M); $s=\dfrac{@u@^2}{2(@d2@)}=@s2@$ m (1A)', d=sf(dec), d2=sf(0.75 * dec, 3), U=M2, u=sf(u), s2=sf(s2)), '1M+1A')]))

# SQ16 推動木箱再放手
m, P_, f, t = 4.0, 20.0, 8.0, 3.0
a = (P_ - f) / m
v = a * t
d2 = f / m
s2 = v ** 2 / (2 * d2)
Q.append(sq(2,
    S(r'一名工人以 @P@ N 的水平力推動一個 @m@ kg 的木箱，木箱由靜止開始在粗糙水平地面上移動，摩擦力恆為 @f@ N，如圖所示。推動 @t@ s 後，工人放手。', P=sf(P_), m=sf(m), f=sf(f), t=sf(t)),
    S(r'A worker pushes a @m@ kg crate with a horizontal force of @P@ N. The crate starts from rest on a rough horizontal floor and the friction is constant at @f@ N, as shown. After pushing for @t@ s, the worker lets go.', P=sf(P_), m=sf(m), f=sf(f), t=sf(t)),
    [P(2, 3, r'求推動期間木箱的加速度。', r'Find the acceleration of the crate while it is being pushed.',
       S(r'$@P@-@f@=@m@a$ (1M)，$a=@a@@U@$ (1A)', P=sf(P_), f=sf(f), m=sf(m), a=sf(a), U=M2), S(r'$@P@-@f@=@m@a$ (1M), $a=@a@@U@$ (1A)', P=sf(P_), f=sf(f), m=sf(m), a=sf(a), U=M2), '1M+1A'),
     P(1, 2, S(r'求工人放手時木箱的速率。'), S(r'Find the speed of the crate when the worker lets go.'),
       S(r'$v=at=@a@\times@t@=@v@$ @U1@', a=sf(a), t=sf(t), v=sf(v), U1=U1), S(r'$v=at=@a@\times@t@=@v@$ @U1@', a=sf(a), t=sf(t), v=sf(v), U1=U1), '1A'),
     P(2, 3, r'求放手後木箱再滑行多遠才停下。', r'Find how far the crate slides after the worker lets go.',
       S(r'減速度 $=\dfrac{@f@}{@m@}=@d@@U@$ (1M)；$s=\dfrac{@v@^2}{2(@d@)}=@s@$ m (1A)', f=sf(f), m=sf(m), d=sf(d2), U=M2, v=sf(v), s=sf(s2, 3)),
       S(r'Deceleration $=\dfrac{@f@}{@m@}=@d@@U@$ (1M); $s=\dfrac{@v@^2}{2(@d@)}=@s@$ m (1A)', f=sf(f), m=sf(m), d=sf(d2), U=M2, v=sf(v), s=sf(s2, 3)), '1M+1A')],
    **figs(hfig, 'box', [(1, ('推力 20 N', 'push 20 N'), None), (-1, ('摩擦力 8.0 N', 'friction 8.0 N'), 0.12)], lab='4.0 kg')))

# SQ17 冰球兩力，向左運動
m, FR, FL, u = 0.50, 5.0, 3.0, 4.0
a = (FR - FL) / m
t = u / a
Q.append(sq(2,
    S(r'一個 @m@ kg 的冰球在光滑水平冰面上以 @u@ @U1@ 向左滑行。由某一刻起，兩個水平力同時作用於冰球：@FR@ N 向右及 @FL@ N 向左，如圖所示。', m=sf(m), u=sf(u), U1=U1, FR=sf(FR), FL=sf(FL)),
    S(r'An ice puck of mass @m@ kg slides to the left at @u@ @U1@ on smooth horizontal ice. From a certain instant, two horizontal forces act on it at the same time: @FR@ N to the right and @FL@ N to the left, as shown.', m=sf(m), u=sf(u), U1=U1, FR=sf(FR), FL=sf(FL)),
    [P(2, 3, r'求冰球加速度的量值及方向。', r'Find the magnitude and direction of the acceleration of the puck.',
       S(r'合力 $=@R@-@L@=@n@$ N 向右 (1M)；$a=\dfrac{@n@}{@m@}=@a@@U@$，向右 (1A)', R=sf(FR), L=sf(FL), n=sf(FR - FL), m=sf(m), a=sf(a), U=M2),
       S(r'Net force $=@R@-@L@=@n@$ N to the right (1M); $a=\dfrac{@n@}{@m@}=@a@@U@$ to the right (1A)', R=sf(FR), L=sf(FL), n=sf(FR - FL), m=sf(m), a=sf(a), U=M2), '1M+1A'),
     P(1, 2, r'冰球需時多久才瞬時靜止？', r'How long does the puck take to come to rest momentarily?',
       S(r'$t=\dfrac{@u@}{@a@}=@t@$ s', u=sf(u), a=sf(a), t=sf(t)), S(r'$t=\dfrac{@u@}{@a@}=@t@$ s', u=sf(u), a=sf(a), t=sf(t)), '1A'),
     P(2, 3, r'若兩力一直作用，描述冰球在瞬時靜止之後的運動，並解釋你的答案。', r'If both forces keep acting, describe the motion of the puck after it comes to rest momentarily, and explain your answer.',
       S(r'合力仍向右，大小不變 (1)，所以冰球由靜止開始以 @a@ @U@ 向右作勻加速運動，速率不斷增加 (1)。', a=sf(a), U=U2),
       S(r'The net force is still to the right and unchanged (1), so the puck accelerates uniformly to the right from rest at @a@ @U@, its speed increasing (1).', a=sf(a), U=U2), '1+1')],
    **figs(hfig, 'puck', [(1, '5.0 N', None), (-1, '3.0 N', None)], lab='0.50 kg', vel=('4.0 m s$^{-1}$', -1))))

# SQ18 煙花火箭（豎直）
m, F, R, t = 1.2, 30.0, 3.0, 1.5
W_ = m * G
n = F - W_ - R
a = n / m
v = a * t
Q.append(sq(2,
    S(r'一枚 @m@ kg 的煙花火箭由靜止豎直升空。燃料燃燒期間，推力恆為 @F@ N，空氣阻力約為 @R@ N（假設恆定），如圖所示。燃料燃燒 @t@ s 後耗盡。不計火箭質量的改變。（取 $g=9.81$ @U@）', m=sf(m), F=sf(F), R=sf(R), t=sf(t), U=U2),
    S(r'A firework rocket of mass @m@ kg is launched vertically from rest. While the fuel burns, the thrust is constant at @F@ N and the air resistance is about @R@ N (assumed constant), as shown. The fuel runs out after @t@ s. Ignore any change in the mass of the rocket. (Take $g=9.81$ @U@.)', m=sf(m), F=sf(F), R=sf(R), t=sf(t), U=U2),
    [P(2, 3, r'求燃料燃燒期間作用於火箭的合力。', r'Find the net force on the rocket while the fuel burns.',
       S(r'$W=@m@\times9.81=@W@$ N (1M)；合力 $=@F@-@W@-@R@=@n@$ N（向上）(1A)', m=sf(m), W=sf(W_, 3), F=sf(F), R=sf(R), n=sf(n, 3)),
       S(r'$W=@m@\times9.81=@W@$ N (1M); net force $=@F@-@W@-@R@=@n@$ N (upwards) (1A)', m=sf(m), W=sf(W_, 3), F=sf(F), R=sf(R), n=sf(n, 3)), '1M+1A'),
     P(1, 2, r'求火箭的加速度。', r'Find the acceleration of the rocket.',
       S(r'$a=\dfrac{@n@}{@m@}=@a@@U@$', n=sf(n, 3), m=sf(m), a=sf(a, 3), U=M2), S(r'$a=\dfrac{@n@}{@m@}=@a@@U@$', n=sf(n, 3), m=sf(m), a=sf(a, 3), U=M2), '1A'),
     P(1, 2, r'求燃料耗盡時火箭的速率。', r'Find the speed of the rocket when the fuel runs out.',
       S(r'$v=at=@a@\times@t@=@v@$ @U1@', a=sf(a, 3), t=sf(t), v=sf(v, 3), U1=U1), S(r'$v=at=@a@\times@t@=@v@$ @U1@', a=sf(a, 3), t=sf(t), v=sf(v, 3), U1=U1), '1A'),
     P(2, 3, r'燃料耗盡後，火箭繼續上升一段時間。解釋為何在這段時間內，火箭減速度的量值大於 $g$。',
       r'After the fuel runs out, the rocket continues to rise for a while. Explain why the magnitude of its deceleration during this time is greater than $g$.',
       r'火箭向上運動時，重量和空氣阻力都向下 (1)。合力 $=mg+R>mg$，所以減速度 $=\dfrac{mg+R}{m}>g$ (1)。',
       r'While the rocket moves upwards, both the weight and the air resistance act downwards (1). Net force $=mg+R>mg$, so the deceleration $=\dfrac{mg+R}{m}>g$ (1).', '1+1')],
    **figs(vfig, 'rocket', up=[('推力 30 N', 'thrust 30 N')], down=[('重量', 'weight'), ('空氣阻力 3.0 N', 'air resistance 3.0 N')], lab='1.2 kg')))

# SQ19 拖車，繩斷
m, T_, f, v = 1400.0, 1200.0, 500.0, 10.0
a = (T_ - f) / m
t = v / a
d = f / m
s = v ** 2 / (2 * d)
Q.append(sq(2,
    S(r'一輛 @m@ kg 的故障汽車由靜止開始被一條水平的繩拖動，繩的拉力為 @T@ N，汽車所受的阻力恆為 @f@ N，如圖所示。', m=sf(m), T=sf(T_), f=sf(f)),
    S(r'A broken-down car of mass @m@ kg is towed from rest by a horizontal rope. The pull of the rope is @T@ N and the resistance on the car is constant at @f@ N, as shown.', m=sf(m), T=sf(T_), f=sf(f)),
    [P(2, 3, r'求汽車的加速度。', r'Find the acceleration of the car.',
       S(r'$@T@-@f@=@m@a$ (1M)，$a=@a@@U@$ (1A)', T=sf(T_), f=sf(f), m=sf(m), a=sf(a), U=M2), S(r'$@T@-@f@=@m@a$ (1M), $a=@a@@U@$ (1A)', T=sf(T_), f=sf(f), m=sf(m), a=sf(a), U=M2), '1M+1A'),
     P(1, 2, S(r'求汽車達到 @v@ @U1@ 所需的時間。', v=sf(v), U1=U1), S(r'Find the time taken for the car to reach @v@ @U1@.', v=sf(v), U1=U1),
       S(r'$t=\dfrac{@v@}{@a@}=@t@$ s', v=sf(v), a=sf(a), t=sf(t)), S(r'$t=\dfrac{@v@}{@a@}=@t@$ s', v=sf(v), a=sf(a), t=sf(t)), '1A'),
     P(3, 4, S(r'汽車速率為 @v@ @U1@ 時，繩子突然斷了。求汽車其後滑行至停下的距離。', v=sf(v), U1=U1),
       S(r'When the speed of the car is @v@ @U1@, the rope suddenly breaks. Find the distance the car then travels before it stops.', v=sf(v), U1=U1),
       S(r'繩斷後只剩阻力：減速度 $=\dfrac{@f@}{@m@}=@d@@U@$ (1M)；$0=@v@^2-2(@d@)s$ (1M)，$s=@s@$ m (1A)', f=sf(f), m=sf(m), d=sf(d, 3), U=M2, v=sf(v), s=sf(s)),
       S(r'After the rope breaks only the resistance acts: deceleration $=\dfrac{@f@}{@m@}=@d@@U@$ (1M); $0=@v@^2-2(@d@)s$ (1M), $s=@s@$ m (1A)', f=sf(f), m=sf(m), d=sf(d, 3), U=M2, v=sf(v), s=sf(s)), '2M+1A')],
    **figs(hfig, 'car', [(1, ('拉力 1200 N', 'pull 1200 N'), None), (-1, ('阻力 500 N', 'resistance 500 N'), None)], lab='1400 kg')))

# SQ20 貨車載貨
m0, Fm, f0, dm, f1 = 3000.0, 9000.0, 1500.0, 2000.0, 2000.0
a0 = (Fm - f0) / m0
a1 = (Fm - f1) / (m0 + dm)
Q.append(sq(2,
    S(r'一輛空貨車的質量為 @m0@ kg，引擎的最大驅動力為 @Fm@ N。空車行駛時阻力為 @f0@ N。', m0=sf(m0), Fm=sf(Fm), f0=sf(f0)),
    S(r'An empty lorry has a mass of @m0@ kg and the maximum driving force of its engine is @Fm@ N. When empty, the resistance on it is @f0@ N.', m0=sf(m0), Fm=sf(Fm), f0=sf(f0)),
    [P(2, 3, r'求空車在水平直路上的最大加速度。', r'Find the maximum acceleration of the empty lorry on a straight horizontal road.',
       S(r'$@Fm@-@f0@=@m0@a$ (1M)，$a=@a@@U@$ (1A)', Fm=sf(Fm), f0=sf(f0), m0=sf(m0), a=sf(a0), U=M2), S(r'$@Fm@-@f0@=@m0@a$ (1M), $a=@a@@U@$ (1A)', Fm=sf(Fm), f0=sf(f0), m0=sf(m0), a=sf(a0), U=M2), '1M+1A'),
     P(2, 3, S(r'貨車載上 @dm@ kg 的貨物後，阻力增至 @f1@ N。求它的最大加速度。', dm=sf(dm), f1=sf(f1)), S(r'After @dm@ kg of goods is loaded, the resistance increases to @f1@ N. Find the maximum acceleration now.', dm=sf(dm), f1=sf(f1)),
       S(r'$@Fm@-@f1@=(@m0@+@dm@)a$ (1M)，$a=@a@@U@$ (1A)', Fm=sf(Fm), f1=sf(f1), m0=sf(m0), dm=sf(dm), a=sf(a1), U=M2), S(r'$@Fm@-@f1@=(@m0@+@dm@)a$ (1M), $a=@a@@U@$ (1A)', Fm=sf(Fm), f1=sf(f1), m0=sf(m0), dm=sf(dm), a=sf(a1), U=M2), '1M+1A'),
     P(2, 3, r'以相同的剎車力由相同速率剎車，解釋為何載貨的貨車需要較長的距離才能停下。', r'Explain why, braking from the same speed with the same braking force, the loaded lorry needs a longer distance to stop.',
       r'載貨後質量較大，同一合力下，由 $a=\dfrac{F}{m}$ 減速度較小 (1)。由 $v^2=u^2+2as$，初速相同而減速度較小，停下所需距離較長 (1)。',
       r'The loaded lorry has a larger mass, so for the same net force its deceleration $a=\dfrac{F}{m}$ is smaller (1). From $v^2=u^2+2as$, with the same initial speed and a smaller deceleration, the stopping distance is longer (1).', '1+1')]))

# SQ21 氣墊導軌＋光閘
m, u, v, s, Fs = 0.40, 0.30, 0.70, 0.50, 0.20
a = (v ** 2 - u ** 2) / (2 * s)
Fn = m * a
Q.append(sq(2,
    S(r'一架 @m@ kg 的滑車在水平氣墊導軌上，由力感應器以恆定的水平力拉動，如圖所示。光閘 X 和 Y 相距 @s@ m，量得滑車經過 X 和 Y 時的速率分別為 @u@ @U1@ 及 @v@ @U1@。', m=sf(m), s=sf(s), u=sf(u), v=sf(v), U1=U1),
    S(r'A glider of mass @m@ kg on a horizontal air track is pulled by a constant horizontal force through a force sensor, as shown. Light gates X and Y are @s@ m apart. The speeds of the glider at X and Y are measured to be @u@ @U1@ and @v@ @U1@ respectively.', m=sf(m), s=sf(s), u=sf(u), v=sf(v), U1=U1),
    [P(2, 3, r'求滑車的加速度。', r'Find the acceleration of the glider.',
       S(r'$@v@^2=@u@^2+2a(@s@)$ (1M)，$a=@a@@U@$ (1A)', v=sf(v), u=sf(u), s=sf(s), a=sf(a), U=M2), S(r'$@v@^2=@u@^2+2a(@s@)$ (1M), $a=@a@@U@$ (1A)', v=sf(v), u=sf(u), s=sf(s), a=sf(a), U=M2), '1M+1A'),
     P(1, 2, r'求作用於滑車的合力。', r'Find the net force on the glider.',
       S(r'$F=ma=@m@\times@a@=@F@$ N', m=sf(m), a=sf(a), F=sf(Fn)), S(r'$F=ma=@m@\times@a@=@F@$ N', m=sf(m), a=sf(a), F=sf(Fn)), '1A'),
     P(2, 3, S(r'力感應器的讀數為 @Fs@ N。這與 (b) 的答案不同，提出一個可能的原因，並估計有關的力。', Fs=sf(Fs)),
       S(r'The reading of the force sensor is @Fs@ N, which differs from the answer to (b). Suggest a possible reason and estimate the force involved.', Fs=sf(Fs)),
       S(r'滑車仍受少量阻力（例如空氣阻力或導軌未完全水平／氣流不足造成的摩擦）(1)，約為 $@Fs@-@F@=@d@$ N (1)。', Fs=sf(Fs), F=sf(Fn), d=sf(Fs - Fn)),
       S(r'There is still a small resistive force on the glider (e.g. air resistance, or friction because the track is not perfectly level / the air supply is weak) (1), of about $@Fs@-@F@=@d@$ N (1).', Fs=sf(Fs), F=sf(Fn), d=sf(Fs - Fn)), '1+1')],
    **figs(gates, dist='0.50 m')))

# SQ22 短跑數據表
m, f = 65.0, 20.0
ts = [0, 0.5, 1.0, 1.5, 2.0]
vs = [4.0 * x for x in ts]
a = 4.0
F = m * a + f
m2 = 55.0
a2 = (F - f) / m2
Q.append(sq(2,
    S(r'一名 @m@ kg 的短跑運動員由靜止起跑。下表列出他在起跑後首 2.0 s 內的速率 $v$。他所受的平均空氣阻力為 @f@ N。', m=sf(m), f=sf(f)),
    S(r'A sprinter of mass @m@ kg starts from rest. The table shows his speed $v$ in the first 2.0 s after the start. The average air resistance on him is @f@ N.', m=sf(m), f=sf(f)),
    [P(2, 3, r'說明數據怎樣顯示他作勻加速運動，並求他的加速度。', r'State how the data show that his acceleration is uniform, and find his acceleration.',
       S(r'每 0.5 s 速率增加 2.0 @U1@，速率隨時間均勻增加 (1)；$a=\dfrac{8.0}{2.0}=@a@@U@$ (1A)', U1=U1, a=sf(a), U=M2),
       S(r'The speed increases by 2.0 @U1@ every 0.5 s, i.e. uniformly with time (1); $a=\dfrac{8.0}{2.0}=@a@@U@$ (1A)', U1=U1, a=sf(a), U=M2), '1+1A'),
     P(2, 3, r'求地面對他的平均向前水平力。', r'Find the average forward horizontal force from the ground on him.',
       S(r'$F-@f@=@m@\times@a@$ (1M)，$F=@F@$ N (1A)', f=sf(f), m=sf(m), a=sf(a), F=sf(F)), S(r'$F-@f@=@m@\times@a@$ (1M), $F=@F@$ N (1A)', f=sf(f), m=sf(m), a=sf(a), F=sf(F)), '1M+1A'),
     P(2, 3, S(r'另一名 @m2@ kg 的運動員起跑時得到相同的向前力，所受空氣阻力亦相同。求他的加速度。', m2=sf(m2)),
       S(r'Another sprinter of mass @m2@ kg gets the same forward force at the start and experiences the same air resistance. Find his acceleration.', m2=sf(m2)),
       S(r'$a=\dfrac{@F@-@f@}{@m2@}$ (1M) $=@a2@@U@$ (1A)', F=sf(F), f=sf(f), m2=sf(m2), a2=sf(a2), U=M2),
       S(r'$a=\dfrac{@F@-@f@}{@m2@}$ (1M) $=@a2@@U@$ (1A)', F=sf(F), f=sf(f), m2=sf(m2), a2=sf(a2), U=M2), '1M+1A')],
    **tfig([(r'$t$ / s', [sf(x, 2) if x else '0' for x in ts]), (r'$v$ / m s$^{-1}$', [sf(x, 2) if x else '0' for x in vs])],
           [(r'$t$ / s', [sf(x, 2) if x else '0' for x in ts]), (r'$v$ / m s$^{-1}$', [sf(x, 2) if x else '0' for x in vs])], cw=1.3)))

# SQ23 直線加速賽車放降落傘
m, u, D, f, v = 900.0, 90.0, 5400.0, 900.0, 20.0
dec = (D + f) / m
t = (u - v) / dec
Q.append(sq(2,
    S(r'一輛 @m@ kg 的直線加速賽車衝過終點後，以 @u@ @U1@ 在水平直路上放出減速降落傘。降落傘的後拉力為 @D@ N，其他阻力共 @f@ N，如圖所示。', m=sf(m), u=sf(u), U1=U1, D=sf(D), f=sf(f)),
    S(r'A drag-racing car of mass @m@ kg crosses the finish line and releases a braking parachute while travelling at @u@ @U1@ on a straight horizontal road. The backward pull of the parachute is @D@ N and the other resistive forces total @f@ N, as shown.', m=sf(m), u=sf(u), U1=U1, D=sf(D), f=sf(f)),
    [P(2, 3, r'求賽車在該刻的減速度。', r'Find the deceleration of the car at that instant.',
       S(r'合力 $=@D@+@f@=@n@$ N（向後）(1M)；$a=\dfrac{@n@}{@m@}=@d@@U@$ (1A)', D=sf(D), f=sf(f), n=sf(D + f), m=sf(m), d=sf(dec), U=M2),
       S(r'Net force $=@D@+@f@=@n@$ N (backwards) (1M); $a=\dfrac{@n@}{@m@}=@d@@U@$ (1A)', D=sf(D), f=sf(f), n=sf(D + f), m=sf(m), d=sf(dec), U=M2), '1M+1A'),
     P(2, 3, S(r'假設各力保持不變，求賽車減速至 @v@ @U1@ 所需的時間。', v=sf(v), U1=U1), S(r'Assuming the forces stay constant, find the time taken for the car to slow down to @v@ @U1@.', v=sf(v), U1=U1),
       S(r'$@v@=@u@-@d@t$ (1M)，$t=@t@$ s (1A)', v=sf(v), u=sf(u), d=sf(dec), t=sf(t)), S(r'$@v@=@u@-@d@t$ (1M), $t=@t@$ s (1A)', v=sf(v), u=sf(u), d=sf(dec), t=sf(t)), '1M+1A'),
     P(2, 3, r'實際上，降落傘的拉力隨賽車速率減少而減少。這對 (b) 的答案有甚麼影響？解釋你的答案。', r'In reality, the pull of the parachute decreases as the car slows down. How does this affect the answer to (b)? Explain your answer.',
       r'速率減少時合力減少，所以減速度逐漸變小 (1)。平均減速度小於 (a) 的值，所需時間會比 (b) 的答案長 (1)。',
       r'As the speed decreases the net force decreases, so the deceleration becomes smaller (1). The average deceleration is less than the value in (a), so the time needed is longer than the answer to (b) (1).', '1+1')],
    **figs(hfig, 'car', [(-1, ('降落傘的拉力 5400 N', 'parachute pull 5400 N'), 0.62, 'above left'), (-1, ('其他阻力 900 N', 'other resistance 900 N'), 0.3, 'left')], lab='900 kg', vel=('90 m s$^{-1}$', 1), alen=1.4, W=4.6)))

# SQ24 兩小車 a-F 圖
mP, mQ = 0.50, 1.5
Q.append(sq(2,
    r'一名學生在已補償摩擦的跑道上分別拉動小車 P 和 Q，量度不同合力 $F$ 下的加速度 $a$，所得的 $a$–$F$ 線圖如圖所示。',
    r'On a friction-compensated runway, a student pulls trolleys P and Q separately and measures their accelerations $a$ under different net forces $F$. The $a$–$F$ graphs obtained are shown.',
    [P(2, 3, r'哪一輛小車的質量較大？解釋你的答案。', r'Which trolley has the larger mass? Explain your answer.',
       r'Q (1)。相同的合力下 Q 的加速度較小（斜率 $\dfrac{1}{m}$ 較小），所以 Q 的質量較大 (1)。',
       r'Q (1). For the same net force Q has a smaller acceleration (its slope $\dfrac{1}{m}$ is smaller), so Q has the larger mass (1).', '1+1'),
     P(2, 3, r'求 P 和 Q 的質量。', r'Find the masses of P and Q.',
       S(r'$m_P=\dfrac{1.0}{2.0}=@P@$ kg (1A)；$m_Q=\dfrac{1.2}{0.80}=@Q@$ kg (1A)', P=sf(mP), Q=sf(mQ)),
       S(r'$m_P=\dfrac{1.0}{2.0}=@P@$ kg (1A); $m_Q=\dfrac{1.2}{0.80}=@Q@$ kg (1A)', P=sf(mP), Q=sf(mQ)), '1A+1A'),
     P(2, 3, r'把 Q 疊在 P 上一起拉動（兩車沒有相對移動）。求合力為 1.0 N 時它們的加速度。', r'Q is placed on top of P and they are pulled together (with no relative motion). Find their acceleration when the net force is 1.0 N.',
       S(r'總質量 $=@P@+@Q@=@M@$ kg (1M)；$a=\dfrac{1.0}{@M@}=@a@@U@$ (1A)', P=sf(mP), Q=sf(mQ), M=sf(mP + mQ), a=sf(1.0 / (mP + mQ)), U=M2),
       S(r'Total mass $=@P@+@Q@=@M@$ kg (1M); $a=\dfrac{1.0}{@M@}=@a@@U@$ (1A)', P=sf(mP), Q=sf(mQ), M=sf(mP + mQ), a=sf(1.0 / (mP + mQ)), U=M2), '1M+1A')],
    **figs(graph, '$F$ / N', ('$a$ / m s$^{-2}$', '$a$ / m s$^{-2}$'), 1.6, 3.2, 0.2, 0.4, [[(0, 0), (1.5, 3.0)], [(0, 0), (1.6, 1.6 / 1.5)]], xt=2, yt=1, c=0.45,
           marks=[(1.5, 3.0, 'P', 'above left'), (1.6, 1.6 / 1.5, 'Q', 'above')])))

# ======================= SQ 難 =======================
# SQ25 v-t 圖兩段，質量未知
F, v1, t1, t2 = 2100.0, 12.0, 8.0, 32.0
a1 = v1 / t1
a2 = v1 / (t2 - t1)
m = F / (a1 + a2)
f = m * a2
s = 0.5 * t2 * v1
Q.append(sq(3,
    S(r'一輛汽車由靜止開始在水平直路上行駛，首 8.0 s 的驅動力恆為 @F@ N；之後司機把引擎關掉，汽車滑行至停下。圖示汽車的速度－時間線圖。假設阻力在整個過程中恆定。', F=sf(F)),
    S(r'A car starts from rest on a straight horizontal road. For the first 8.0 s the driving force is constant at @F@ N; the driver then switches off the engine and the car coasts to rest. The figure shows its velocity–time graph. Assume the resistance is constant throughout.', F=sf(F)),
    [P(2, 3, r'求汽車在兩段運動中的加速度。', r'Find the acceleration of the car in each of the two stages.',
       S(r'0–8.0 s：$a_1=\dfrac{12}{8.0}=@a1@@U@$ (1A)；8.0–32 s：$a_2=\dfrac{0-12}{24}=-@a2@@U@$ (1A)', a1=sf(a1), a2=sf(a2), U=M2),
       S(r'0–8.0 s: $a_1=\dfrac{12}{8.0}=@a1@@U@$ (1A); 8.0–32 s: $a_2=\dfrac{0-12}{24}=-@a2@@U@$ (1A)', a1=sf(a1), a2=sf(a2), U=M2), '1A+1A'),
     P(2, 4, S(r'證明汽車的質量為 @m@ kg。', m=sf(m, 4)), S(r'Show that the mass of the car is @m@ kg.', m=sf(m, 4)),
       S(r'滑行時 $f=m(@a2@)$ (1M)；加速時 $@F@-f=m(@a1@)$，代入得 $@F@=m(@a1@+@a2@)=2.0m$，$m=@m@$ kg (1)', a2=sf(a2), a1=sf(a1), F=sf(F), m=sf(m, 4)),
       S(r'Coasting: $f=m(@a2@)$ (1M); accelerating: $@F@-f=m(@a1@)$, so $@F@=m(@a1@+@a2@)=2.0m$, $m=@m@$ kg (1)', a2=sf(a2), a1=sf(a1), F=sf(F), m=sf(m, 4)), '1M+1'),
     P(1, 2, r'求汽車所受的阻力。', r'Find the resistance on the car.',
       S(r'$f=@m@\times@a2@=@f@$ N', m=sf(m, 4), a2=sf(a2), f=sf(f, 3)), S(r'$f=@m@\times@a2@=@f@$ N', m=sf(m, 4), a2=sf(a2), f=sf(f, 3)), '1A'),
     P(2, 3, r'求汽車行駛的總距離。', r'Find the total distance travelled by the car.',
       S(r'距離 $=$ 線下面積 $=\tfrac{1}{2}\times32\times12$ (1M) $=@s@$ m (1A)', s=sf(s, 3)), S(r'Distance $=$ area under graph $=\tfrac{1}{2}\times32\times12$ (1M) $=@s@$ m (1A)', s=sf(s, 3)), '1M+1A')],
    **figs(vtg, 32, 14, 4, 2, [[(0, 0), (8, 12), (32, 0)]], xt=2, yt=2, c=0.4)))

# SQ26 數據表：沒有補償摩擦
Fs = [0.50, 1.00, 1.50, 2.00]
m, f0 = 1.0, 0.30
as_ = [(x - f0) / m for x in Fs]
Q.append(sq(3,
    r'一名學生在水平跑道上以不同的拉力 $F$ 拉動一輛小車，沒有補償摩擦。量得的加速度 $a$ 如下表所示。假設摩擦力恆定。',
    r'A student pulls a trolley along a horizontal runway with different forces $F$, without compensating for friction. The measured accelerations $a$ are shown in the table. Assume the friction is constant.',
    [P(2, 3, r'利用表中兩組數據，求小車的質量。', r'Using two sets of data in the table, find the mass of the trolley.',
       r'$F$ 每增加 0.50 N，$a$ 增加 0.50 m s$^{-2}$ (1M)；$m=\dfrac{\Delta F}{\Delta a}=\dfrac{0.50}{0.50}=1.0$ kg (1A)',
       r'Each 0.50 N increase in $F$ increases $a$ by 0.50 m s$^{-2}$ (1M); $m=\dfrac{\Delta F}{\Delta a}=\dfrac{0.50}{0.50}=1.0$ kg (1A)', '1M+1A'),
     P(2, 3, r'求小車所受的摩擦力。', r'Find the friction on the trolley.',
       r'$0.50-f=1.0\times0.20$ (1M)，$f=0.30$ N (1A)', r'$0.50-f=1.0\times0.20$ (1M), $f=0.30$ N (1A)', '1M+1A'),
     P(1, 2, r'預測拉力為 2.6 N 時小車的加速度。', r'Predict the acceleration of the trolley when the pull is 2.6 N.',
       S(r'$a=\dfrac{2.6-0.30}{1.0}=@a@@U@$', a=sf(2.6 - 0.30), U=M2), S(r'$a=\dfrac{2.6-0.30}{1.0}=@a@@U@$', a=sf(2.6 - 0.30), U=M2), '1A'),
     P(1, 2, r'一名同學用 $m=\dfrac{F}{a}=\dfrac{2.00}{1.70}$ 計算小車的質量。解釋為何這樣做不正確。', r'A classmate calculates the mass as $m=\dfrac{F}{a}=\dfrac{2.00}{1.70}$. Explain why this is incorrect.',
       r'$F=ma$ 中的 $F$ 是合力；拉力 2.00 N 未減去摩擦力，不是合力。', r'The $F$ in $F=ma$ is the net force; friction has not been subtracted from the 2.00 N pull, so the pull is not the net force.', '1A')],
    **tfig([(r'$F$ / N', ['%.2f' % x for x in Fs]), (r'$a$ / m s$^{-2}$', ['%.2f' % x for x in as_])],
           [(r'$F$ / N', ['%.2f' % x for x in Fs]), (r'$a$ / m s$^{-2}$', ['%.2f' % x for x in as_])])))

# SQ27 火車緊急剎車
m, u, Fb, f, s2 = 3.0e5, 25.0, 1.2e5, 3.0e4, 150.0
dec = (Fb + f) / m
s = u ** 2 / (2 * dec)
dec2 = u ** 2 / (2 * s2)
Fb2 = m * dec2 - f
Q.append(sq(3,
    S(r'一列質量為 $@m@$ kg 的火車以 @u@ @U1@ 在平直路軌上行駛。司機剎車，剎車力為 $@Fb@$ N，另外火車還受 $@f@$ N 的阻力。假設各力恆定。', m=sci(m), u=sf(u), U1=U1, Fb=sci(Fb), f=sci(f)),
    S(r'A train of mass $@m@$ kg travels at @u@ @U1@ along a straight horizontal track. The driver applies the brakes; the braking force is $@Fb@$ N and there is also a resistance of $@f@$ N on the train. Assume all forces are constant.', m=sci(m), u=sf(u), U1=U1, Fb=sci(Fb), f=sci(f)),
    [P(2, 3, r'求火車的減速度。', r'Find the deceleration of the train.',
       S(r'$(@Fb@)+(@f@)=(@m@)a$ (1M)，$a=@d@@U@$ (1A)', Fb=sci(Fb), f=sci(f), m=sci(m), d=sf(dec), U=M2), S(r'$(@Fb@)+(@f@)=(@m@)a$ (1M), $a=@d@@U@$ (1A)', Fb=sci(Fb), f=sci(f), m=sci(m), d=sf(dec), U=M2), '1M+1A'),
     P(2, 3, r'求火車的剎車距離。', r'Find the braking distance of the train.',
       S(r'$0=@u@^2-2(@d@)s$ (1M)，$s=@s@$ m (1A)', u=sf(u), d=sf(dec), s=sf(s, 3)), S(r'$0=@u@^2-2(@d@)s$ (1M), $s=@s@$ m (1A)', u=sf(u), d=sf(dec), s=sf(s, 3)), '1M+1A'),
     P(3, 4, S(r'若要火車由 @u@ @U1@ 在 @s2@ m 內停下，剎車力最少要多大？（阻力不變）', u=sf(u), U1=U1, s2=sf(s2, 3)),
       S(r'What is the minimum braking force needed for the train to stop from @u@ @U1@ within @s2@ m? (The resistance is unchanged.)', u=sf(u), U1=U1, s2=sf(s2, 3)),
       S(r'所需減速度 $=\dfrac{@u@^2}{2\times@s2@}=@d2@@U@$ (1M)；合力 $=(@m@)(@d2@)=@Fn@$ N (1M)；剎車力 $=@Fn@-@f@=@Fb2@$ N (1A)', u=sf(u), s2=sf(s2, 3), d2=sf(dec2, 3), U=M2, m=sci(m), Fn=sci(m * dec2, 3), f=sci(f), Fb2=sci(Fb2, 3)),
       S(r'Deceleration needed $=\dfrac{@u@^2}{2\times@s2@}=@d2@@U@$ (1M); net force $=(@m@)(@d2@)=@Fn@$ N (1M); braking force $=@Fn@-@f@=@Fb2@$ N (1A)', u=sf(u), s2=sf(s2, 3), d2=sf(dec2, 3), U=M2, m=sci(m), Fn=sci(m * dec2, 3), f=sci(f), Fb2=sci(Fb2, 3)), '2M+1A')]))

# SQ28 上拋球有空氣阻力
m, u, R = 0.20, 15.0, 0.40
W_ = m * G
d_up = (W_ + R) / m
h = u ** 2 / (2 * d_up)
a_dn = (W_ - R) / m
vb = math.sqrt(2 * a_dn * h)
Q.append(sq(3,
    S(r'一個 @m@ kg 的球以 @u@ @U1@ 被豎直向上拋出。假設球在運動期間所受的空氣阻力量值恆為 @R@ N。（取 $g=9.81$ @U@）', m=sf(m), u=sf(u), U1=U1, R=sf(R), U=U2),
    S(r'A ball of mass @m@ kg is thrown vertically upwards at @u@ @U1@. Assume the air resistance on the ball has a constant magnitude of @R@ N throughout its motion. (Take $g=9.81$ @U@.)', m=sf(m), u=sf(u), U1=U1, R=sf(R), U=U2),
    [P(2, 3, r'求球上升時減速度的量值。', r'Find the magnitude of the deceleration of the ball while it rises.',
       S(r'上升時重量和空氣阻力都向下：$@W@+@R@=@m@a$ (1M)，$a=@d@@U@$ (1A)', W=sf(W_, 3), R=sf(R), m=sf(m), d=sf(d_up, 3), U=M2),
       S(r'While rising, weight and air resistance both act downwards: $@W@+@R@=@m@a$ (1M), $a=@d@@U@$ (1A)', W=sf(W_, 3), R=sf(R), m=sf(m), d=sf(d_up, 3), U=M2), '1M+1A'),
     P(2, 3, r'求球達到的最大高度（由拋出點量起）。', r'Find the maximum height reached by the ball (measured from the point of projection).',
       S(r'$0=@u@^2-2(@d@)h$ (1M)，$h=@h@$ m (1A)', u=sf(u), d=sf(d_up, 3), h=sf(h, 3)), S(r'$0=@u@^2-2(@d@)h$ (1M), $h=@h@$ m (1A)', u=sf(u), d=sf(d_up, 3), h=sf(h, 3)), '1M+1A'),
     P(2, 3, r'求球下落時的加速度。', r'Find the acceleration of the ball while it falls.',
       S(r'下落時空氣阻力向上：$@W@-@R@=@m@a$ (1M)，$a=@a@@U@$，向下 (1A)', W=sf(W_, 3), R=sf(R), m=sf(m), a=sf(a_dn, 3), U=M2),
       S(r'While falling, the air resistance acts upwards: $@W@-@R@=@m@a$ (1M), $a=@a@@U@$ downwards (1A)', W=sf(W_, 3), R=sf(R), m=sf(m), a=sf(a_dn, 3), U=M2), '1M+1A'),
     P(1, 2, r'球回到拋出點時的速率是多少？', r'What is the speed of the ball when it returns to the point of projection?',
       S(r'$v=\sqrt{2(@a@)(@h@)}=@v@$ @U1@（小於 @u@ @U1@）', a=sf(a_dn, 3), h=sf(h, 3), v=sf(vb, 3), U1=U1, u=sf(u)),
       S(r'$v=\sqrt{2(@a@)(@h@)}=@v@$ @U1@ (less than @u@ @U1@)', a=sf(a_dn, 3), h=sf(h, 3), v=sf(vb, 3), U1=U1, u=sf(u)), '1A')]))

# SQ29 小艇阻力與速率成正比
m, F, k = 500.0, 1500.0, 300.0
v = 2.0
a = (F - k * v) / m
vmax = F / k
Q.append(sq(3,
    S(r'一艘 @m@ kg 的小艇在平靜水面上由靜止開始沿直線行駛，引擎的推力恆為 @F@ N。水的阻力 $R$ 與小艇的速率 $v$ 成正比：$R=300v$（$R$ 以 N 為單位，$v$ 以 @U1@ 為單位）。', m=sf(m), F=sf(F), U1=U1),
    S(r'A boat of mass @m@ kg starts from rest and moves in a straight line on calm water. The engine thrust is constant at @F@ N. The water resistance $R$ is proportional to the speed $v$ of the boat: $R=300v$ ($R$ in N, $v$ in @U1@).', m=sf(m), F=sf(F), U1=U1),
    [P(2, 3, S(r'求小艇速率為 @v@ @U1@ 時的加速度。', v=sf(v), U1=U1), S(r'Find the acceleration of the boat when its speed is @v@ @U1@.', v=sf(v), U1=U1),
       S(r'$R=300\times@v@=@R@$ N；$@F@-@R@=@m@a$ (1M)，$a=@a@@U@$ (1A)', v=sf(v), R=sf(k * v), F=sf(F), m=sf(m), a=sf(a), U=M2),
       S(r'$R=300\times@v@=@R@$ N; $@F@-@R@=@m@a$ (1M), $a=@a@@U@$ (1A)', v=sf(v), R=sf(k * v), F=sf(F), m=sf(m), a=sf(a), U=M2), '1M+1A'),
     P(2, 3, r'求小艇的最高速率。', r'Find the maximum speed of the boat.',
       S(r'最高速率時加速度為零，$R=F$ (1M)：$300v=@F@$，$v=@v@$ @U1@ (1A)', F=sf(F), v=sf(vmax), U1=U1),
       S(r'At maximum speed the acceleration is zero, so $R=F$ (1M): $300v=@F@$, $v=@v@$ @U1@ (1A)', F=sf(F), v=sf(vmax), U1=U1), '1M+1A'),
     P(2, 3, r'解釋為何小艇的速率增加時，它的加速度減少。', r'Explain why the acceleration of the boat decreases as its speed increases.',
       r'速率增加，阻力 $R$ 增加，而推力不變，所以合力 $F-R$ 減少 (1)。由 $a=\dfrac{F-R}{m}$，質量不變，加速度隨之減少 (1)。',
       r'As the speed increases, the resistance $R$ increases while the thrust is constant, so the net force $F-R$ decreases (1). From $a=\dfrac{F-R}{m}$ with constant mass, the acceleration decreases (1).', '1+1')],
    **figs(hfig, 'boat', [(1, ('推力 1500 N', 'thrust 1500 N'), None), (-1, ('阻力 $R$', 'resistance $R$'), None)], lab='500 kg')))

# SQ30 推故障車
m, f, p = 1100.0, 400.0, 350.0
a = (2 * p - f) / m
t = 2.0 / a
need = m * 0.80 + f
nmin = math.ceil(need / p)
Q.append(sq(3,
    S(r'一輛 @m@ kg 的汽車在水平路面上故障，需要人推動。汽車所受的阻力恆為 @f@ N。每人可以提供 @p@ N 的水平推力。', m=sf(m), f=sf(f), p=sf(p)),
    S(r'A car of mass @m@ kg has broken down on a horizontal road and has to be pushed. The resistance on the car is constant at @f@ N. Each person can provide a horizontal push of @p@ N.', m=sf(m), f=sf(f), p=sf(p)),
    [P(2, 3, r'兩人一起由靜止開始推動汽車。求汽車的加速度。', r'Two people push the car together from rest. Find the acceleration of the car.',
       S(r'$2\times@p@-@f@=@m@a$ (1M)，$a=@a@@U@$ (1A)', p=sf(p), f=sf(f), m=sf(m), a=sf(a), U=M2), S(r'$2\times@p@-@f@=@m@a$ (1M), $a=@a@@U@$ (1A)', p=sf(p), f=sf(f), m=sf(m), a=sf(a), U=M2), '1M+1A'),
     P(1, 2, S(r'求汽車由靜止達到 2.0 @U1@ 所需的時間。', U1=U1), S(r'Find the time taken for the car to reach 2.0 @U1@ from rest.', U1=U1),
       S(r'$t=\dfrac{2.0}{@a@}=@t@$ s', a=sf(a, 3), t=sf(t)), S(r'$t=\dfrac{2.0}{@a@}=@t@$ s', a=sf(a, 3), t=sf(t)), '1A'),
     P(2, 3, r'汽車行駛中，其中一人停止推動。描述汽車其後的運動，並解釋你的答案。', r'While the car is moving, one of the people stops pushing. Describe the subsequent motion of the car and explain your answer.',
       S(r'推力 @p@ N 小於阻力 @f@ N，合力向後 (1)，所以汽車減速（最後停下）(1)。', p=sf(p), f=sf(f)),
       S(r'The push of @p@ N is less than the resistance of @f@ N, so the net force is backwards (1) and the car slows down (and eventually stops) (1).', p=sf(p), f=sf(f)), '1+1'),
     P(2, 3, S(r'要令汽車的加速度最少為 0.80 @U@，最少需要多少人推動？', U=U2), S(r'What is the minimum number of people needed to give the car an acceleration of at least 0.80 @U@?', U=U2),
       S(r'所需推力 $=@m@\times0.80+@f@=@need@$ N (1M)；$\dfrac{@need@}{@p@}=@r@$，所以最少 @n@ 人 (1A)', m=sf(m), f=sf(f), need=sf(need, 3), p=sf(p), r=sf(need / p, 3), n=nmin),
       S(r'Push needed $=@m@\times0.80+@f@=@need@$ N (1M); $\dfrac{@need@}{@p@}=@r@$, so at least @n@ people (1A)', m=sf(m), f=sf(f), need=sf(need, 3), p=sf(p), r=sf(need / p, 3), n=nmin), '1M+1A')]))

# ======================= S 短計算 =======================
def s_simple(diff, marks, zh, en, azh, aen, lines=3):
    Q.append(sh(diff, marks, lines, zh, en, azh, aen))


# S1 輪椅
m, F = 120.0, 60.0
s_simple(1, 2, S(r'一架電動輪椅連乘客的總質量為 @m@ kg，在水平路面上受 @F@ N 的合力。求輪椅的加速度。', m=sf(m, 3), F=sf(F)),
         S(r'An electric wheelchair with its passenger has a total mass of @m@ kg. On a horizontal path the net force on it is @F@ N. Find the acceleration of the wheelchair.', m=sf(m, 3), F=sf(F)),
         S(r'$a=\dfrac{F}{m}=\dfrac{@F@}{@m@}$ (1M) $=@a@@U@$ (1A)', F=sf(F), m=sf(m, 3), a=sf(F / m), U=M2),
         S(r'$a=\dfrac{F}{m}=\dfrac{@F@}{@m@}$ (1M) $=@a@@U@$ (1A)', F=sf(F), m=sf(m, 3), a=sf(F / m), U=M2))

# S2 剪草機
m, F, f = 25.0, 70.0, 45.0
s_simple(1, 2, S(r'一名園丁以 @F@ N 的水平力推動一部 @m@ kg 的剪草機，剪草機所受的阻力為 @f@ N。求剪草機的加速度。', F=sf(F), m=sf(m), f=sf(f)),
         S(r'A gardener pushes a @m@ kg lawn mower with a horizontal force of @F@ N. The resistance on the mower is @f@ N. Find the acceleration of the mower.', F=sf(F), m=sf(m), f=sf(f)),
         S(r'$@F@-@f@=@m@a$ (1M)，$a=@a@@U@$ (1A)', F=sf(F), f=sf(f), m=sf(m), a=sf((F - f) / m), U=M2),
         S(r'$@F@-@f@=@m@a$ (1M), $a=@a@@U@$ (1A)', F=sf(F), f=sf(f), m=sf(m), a=sf((F - f) / m), U=M2))

# S3 送貨機械人
m, a = 40.0, 0.75
s_simple(1, 2, S(r'一部 @m@ kg 的送貨機械人在水平走廊上以 @a@ @U@ 加速。求作用於機械人的合力。', m=sf(m), a=sf(a), U=U2),
         S(r'A delivery robot of mass @m@ kg accelerates at @a@ @U@ along a horizontal corridor. Find the net force on the robot.', m=sf(m), a=sf(a), U=U2),
         S(r'$F=ma=@m@\times@a@$ (1M) $=@F@$ N (1A)', m=sf(m), a=sf(a), F=sf(m * a)),
         S(r'$F=ma=@m@\times@a@$ (1M) $=@F@$ N (1A)', m=sf(m), a=sf(a), F=sf(m * a)))

# S4 帆船
m, F, f = 1500.0, 2400.0, 900.0
s_simple(1, 2, S(r'一艘 @m@ kg 的帆船受 @F@ N 的向前風力，水的阻力為 @f@ N。求帆船的加速度。', m=sf(m), F=sf(F), f=sf(f)),
         S(r'A sailing boat of mass @m@ kg gets a forward force of @F@ N from the wind, and the water resistance is @f@ N. Find the acceleration of the boat.', m=sf(m), F=sf(F), f=sf(f)),
         S(r'$@F@-@f@=@m@a$ (1M)，$a=@a@@U@$ (1A)', F=sf(F), f=sf(f), m=sf(m), a=sf((F - f) / m), U=M2),
         S(r'$@F@-@f@=@m@a$ (1M), $a=@a@@U@$ (1A)', F=sf(F), f=sf(f), m=sf(m), a=sf((F - f) / m), U=M2))

# S5 求質量
F, a = 18.0, 4.5
s_simple(1, 2, S(r'一個 @F@ N 的合力使一個物體以 @a@ @U@ 加速。求物體的質量。', F=sf(F), a=sf(a), U=U2),
         S(r'A net force of @F@ N gives an object an acceleration of @a@ @U@. Find the mass of the object.', F=sf(F), a=sf(a), U=U2),
         S(r'$m=\dfrac{F}{a}=\dfrac{@F@}{@a@}$ (1M) $=@m@$ kg (1A)', F=sf(F), a=sf(a), m=sf(F / a)),
         S(r'$m=\dfrac{F}{a}=\dfrac{@F@}{@a@}$ (1M) $=@m@$ kg (1A)', F=sf(F), a=sf(a), m=sf(F / a)))

# S6 冰球減速
m, f = 0.17, 0.051
s_simple(1, 2, S(r'一個 @m@ kg 的冰球在水平冰面上滑行，水平方向只受 @f@ N 的摩擦力。求冰球減速度的量值。', m=sf(m), f=sf(f)),
         S(r'A puck of mass @m@ kg slides on horizontal ice. The only horizontal force on it is a friction of @f@ N. Find the magnitude of the deceleration of the puck.', m=sf(m), f=sf(f)),
         S(r'$a=\dfrac{@f@}{@m@}$ (1M) $=@a@@U@$ (1A)', f=sf(f), m=sf(m), a=sf(f / m), U=M2),
         S(r'$a=\dfrac{@f@}{@m@}$ (1M) $=@a@@U@$ (1A)', f=sf(f), m=sf(m), a=sf(f / m), U=M2))

# S7 電單車驅動力
m, v, t, f = 250.0, 20.0, 8.0, 200.0
a = v / t
s_simple(2, 3, S(r'一輛 @m@ kg 的電單車（連駕駛者）由靜止開始在水平直路上勻加速，@t@ s 後速率達 @v@ @U1@，所受的總阻力為 @f@ N。求電單車的驅動力。', m=sf(m, 3), t=sf(t), v=sf(v), U1=U1, f=sf(f)),
         S(r'A motorcycle (with its rider) of mass @m@ kg starts from rest and accelerates uniformly along a straight horizontal road, reaching @v@ @U1@ after @t@ s. The total resistance is @f@ N. Find the driving force of the motorcycle.', m=sf(m, 3), t=sf(t), v=sf(v), U1=U1, f=sf(f)),
         S(r'$a=\dfrac{@v@}{@t@}=@a@@U@$ (1M)；$F-@f@=@m@\times@a@$ (1M)；$F=@F@$ N (1A)', v=sf(v), t=sf(t), a=sf(a), U=M2, f=sf(f), m=sf(m, 3), F=sf(m * a + f)),
         S(r'$a=\dfrac{@v@}{@t@}=@a@@U@$ (1M); $F-@f@=@m@\times@a@$ (1M); $F=@F@$ N (1A)', v=sf(v), t=sf(t), a=sf(a), U=M2, f=sf(f), m=sf(m, 3), F=sf(m * a + f)), lines=4)

# S8 高爾夫球
m, v, t = 0.046, 60.0, 0.50e-3
a = v / t
s_simple(2, 2, S(r'一個 @m@ kg 的高爾夫球由靜止被球棒擊出，接觸時間為 0.50 ms，球離開球棒時的速率為 @v@ @U1@。假設接觸期間作勻加速運動，求球棒對球的平均力。', m=sf(m), v=sf(v), U1=U1),
         S(r'A golf ball of mass @m@ kg at rest is hit by a club. The contact time is 0.50 ms and the ball leaves the club at @v@ @U1@. Assuming uniform acceleration during contact, find the average force of the club on the ball.', m=sf(m), v=sf(v), U1=U1),
         S(r'$a=\dfrac{@v@}{0.50\times10^{-3}}=@a@@U@$ (1M)；$F=@m@\times(@a@)=@F@$ N (1A)', v=sf(v), a=sci(a), U=M2, m=sf(m), F=sf(m * a)),
         S(r'$a=\dfrac{@v@}{0.50\times10^{-3}}=@a@@U@$ (1M); $F=@m@\times(@a@)=@F@$ N (1A)', v=sf(v), a=sci(a), U=M2, m=sf(m), F=sf(m * a)))

# S9 保齡球
m, u, v, s = 7.0, 8.0, 7.0, 15.0
dec = (u ** 2 - v ** 2) / (2 * s)
s_simple(2, 3, S(r'一個 @m@ kg 的保齡球沿水平球道滾動，在 @s@ m 內速率由 @u@ @U1@ 均勻減至 @v@ @U1@。求作用於保齡球的平均阻力。', m=sf(m), s=sf(s), u=sf(u), v=sf(v), U1=U1),
         S(r'A bowling ball of mass @m@ kg rolls along a horizontal lane. Its speed decreases uniformly from @u@ @U1@ to @v@ @U1@ over @s@ m. Find the average resistive force on the ball.', m=sf(m), s=sf(s), u=sf(u), v=sf(v), U1=U1),
         S(r'$@v@^2=@u@^2-2a(@s@)$ (1M)，$a=@d@@U@$ (1A)；$f=@m@\times@d@=@f@$ N (1A)', v=sf(v), u=sf(u), s=sf(s), d=sf(dec), U=M2, m=sf(m), f=sf(m * dec)),
         S(r'$@v@^2=@u@^2-2a(@s@)$ (1M), $a=@d@@U@$ (1A); $f=@m@\times@d@=@f@$ N (1A)', v=sf(v), u=sf(u), s=sf(s), d=sf(dec), U=M2, m=sf(m), f=sf(m * dec)), lines=4)

# S10 獨木舟阻力
m, F, a = 70.0, 140.0, 1.2
s_simple(2, 2, S(r'一艘獨木舟連划艇者的總質量為 @m@ kg，划艇者產生 @F@ N 的向前力，獨木舟的加速度為 @a@ @U@。求水的阻力。', m=sf(m), F=sf(F, 3), a=sf(a), U=U2),
         S(r'A canoe with its paddler has a total mass of @m@ kg. The paddler produces a forward force of @F@ N and the acceleration of the canoe is @a@ @U@. Find the water resistance.', m=sf(m), F=sf(F, 3), a=sf(a), U=U2),
         S(r'$@F@-f=@m@\times@a@$ (1M)，$f=@f@$ N (1A)', F=sf(F, 3), m=sf(m), a=sf(a), f=sf(F - m * a)),
         S(r'$@F@-f=@m@\times@a@$ (1M), $f=@f@$ N (1A)', F=sf(F, 3), m=sf(m), a=sf(a), f=sf(F - m * a)))

# S11 貨車剎車時間
m, Fb, f, u = 8000.0, 2.4e4, 1600.0, 20.0
dec = (Fb + f) / m
s_simple(2, 3, S(r'一輛 @m@ kg 的貨車以 @u@ @U1@ 行駛時剎車。剎車力為 $@Fb@$ N，另外還有 @f@ N 的阻力。求貨車停下所需的時間。', m=sf(m), u=sf(u), U1=U1, Fb=sci(Fb), f=sf(f)),
         S(r'A lorry of mass @m@ kg brakes while travelling at @u@ @U1@. The braking force is $@Fb@$ N and there is also a resistance of @f@ N. Find the time the lorry takes to stop.', m=sf(m), u=sf(u), U1=U1, Fb=sci(Fb), f=sf(f)),
         S(r'合力 $=24000+@f@=@n@$ N (1M)；$a=\dfrac{@n@}{@m@}=@d@@U@$ (1M)；$t=\dfrac{@u@}{@d@}=@t@$ s (1A)', f=sf(f), n=sf(Fb + f, 3), m=sf(m), d=sf(dec), U=M2, u=sf(u), t=sf(u / dec)),
         S(r'Net force $=24000+@f@=@n@$ N (1M); $a=\dfrac{@n@}{@m@}=@d@@U@$ (1M); $t=\dfrac{@u@}{@d@}=@t@$ s (1A)', f=sf(f), n=sf(Fb + f, 3), m=sf(m), d=sf(dec), U=M2, u=sf(u), t=sf(u / dec)), lines=4)

# S12 氦氣球
m, U_ = 0.010, 0.15
W_ = m * G
a = (U_ - W_) / m
s_simple(2, 2, S(r'一個 @m@ kg 的氦氣球由靜止釋放，空氣對氣球的向上力為 @U@ N。剛釋放時空氣阻力可略去不計。求氣球剛釋放時的加速度。（取 $g=9.81$ @UU@）', m=sf(m), U=sf(U_), UU=U2),
         S(r'A helium balloon of mass @m@ kg is released from rest. The upward force of the air on the balloon is @U@ N. Air resistance is negligible just after release. Find the acceleration of the balloon just after release. (Take $g=9.81$ @UU@.)', m=sf(m), U=sf(U_), UU=U2),
         S(r'$@U@-@m@\times9.81=@m@a$ (1M)，$a=@a@@UU@$，向上 (1A)', U=sf(U_), m=sf(m), a=sf(a, 3), UU=M2),
         S(r'$@U@-@m@\times9.81=@m@a$ (1M), $a=@a@@UU@$ upwards (1A)', U=sf(U_), m=sf(m), a=sf(a, 3), UU=M2))

# S13 同一力不同質量
m1, a1, m2 = 3.0, 4.0, 5.0
s_simple(2, 2, S(r'一個合力使一個 @m1@ kg 的物體以 @a1@ @U@ 加速。同一合力作用於一個 @m2@ kg 的物體時，加速度是多少？', m1=sf(m1), a1=sf(a1), m2=sf(m2), U=U2),
         S(r'A net force gives an object of mass @m1@ kg an acceleration of @a1@ @U@. What is the acceleration when the same net force acts on an object of mass @m2@ kg?', m1=sf(m1), a1=sf(a1), m2=sf(m2), U=U2),
         S(r'$F=@m1@\times@a1@=@F@$ N (1M)；$a=\dfrac{@F@}{@m2@}=@a@@U@$ (1A)', m1=sf(m1), a1=sf(a1), F=sf(m1 * a1), m2=sf(m2), a=sf(m1 * a1 / m2), U=M2),
         S(r'$F=@m1@\times@a1@=@F@$ N (1M); $a=\dfrac{@F@}{@m2@}=@a@@U@$ (1A)', m1=sf(m1), a1=sf(a1), F=sf(m1 * a1), m2=sf(m2), a=sf(m1 * a1 / m2), U=M2))

# S14 火車行駛距離
m, F, f, t = 2.0e5, 6.0e4, 2.0e4, 20.0
a = (F - f) / m
s_simple(2, 3, S(r'一列 $@m@$ kg 的火車由靜止開始在平直路軌上行駛，驅動力為 $@F@$ N，阻力為 $@f@$ N。求火車在首 @t@ s 內行駛的距離。', m=sci(m), F=sci(F), f=sci(f), t=sf(t)),
         S(r'A train of mass $@m@$ kg starts from rest on a straight horizontal track. The driving force is $@F@$ N and the resistance is $@f@$ N. Find the distance travelled by the train in the first @t@ s.', m=sci(m), F=sci(F), f=sci(f), t=sf(t)),
         S(r'$a=\dfrac{(@F@)-(@f@)}{@m@}=@a@@U@$ (1M)；$s=\tfrac{1}{2}(@a@)(@t@)^2$ (1M) $=@s@$ m (1A)', F=sci(F), f=sci(f), m=sci(m), a=sf(a), U=M2, t=sf(t), s=sf(0.5 * a * t ** 2)),
         S(r'$a=\dfrac{(@F@)-(@f@)}{@m@}=@a@@U@$ (1M); $s=\tfrac{1}{2}(@a@)(@t@)^2$ (1M) $=@s@$ m (1A)', F=sci(F), f=sci(f), m=sci(m), a=sf(a), U=M2, t=sf(t), s=sf(0.5 * a * t ** 2)), lines=4)

# S15 模型船
m, a, f = 2.5, 0.80, 1.5
s_simple(2, 2, S(r'一艘 @m@ kg 的遙控模型船要以 @a@ @U@ 加速，水的阻力為 @f@ N。求所需的推力。', m=sf(m), a=sf(a), f=sf(f), U=U2),
         S(r'A remote-controlled model boat of mass @m@ kg is to accelerate at @a@ @U@. The water resistance is @f@ N. Find the thrust needed.', m=sf(m), a=sf(a), f=sf(f), U=U2),
         S(r'$F-@f@=@m@\times@a@$ (1M)，$F=@F@$ N (1A)', f=sf(f), m=sf(m), a=sf(a), F=sf(m * a + f)),
         S(r'$F-@f@=@m@\times@a@$ (1M), $F=@F@$ N (1A)', f=sf(f), m=sf(m), a=sf(a), F=sf(m * a + f)))

# S16 反向力使物體停下
m, u, F = 2.0, 3.0, 6.0
s_simple(2, 2, S(r'一個 @m@ kg 的物體在光滑水平面上以 @u@ @U1@ 向右運動。一個 @F@ N 向左的水平力開始作用於物體。求物體需時多久才瞬時靜止。', m=sf(m), u=sf(u), U1=U1, F=sf(F)),
         S(r'An object of mass @m@ kg moves to the right at @u@ @U1@ on a smooth horizontal surface. A horizontal force of @F@ N to the left starts to act on it. Find how long the object takes to come to rest momentarily.', m=sf(m), u=sf(u), U1=U1, F=sf(F)),
         S(r'$a=-\dfrac{@F@}{@m@}=-@a@@U@$ (1M)；$0=@u@-@a@t$，$t=@t@$ s (1A)', F=sf(F), m=sf(m), a=sf(F / m), U=M2, u=sf(u), t=sf(u / (F / m))),
         S(r'$a=-\dfrac{@F@}{@m@}=-@a@@U@$ (1M); $0=@u@-@a@t$, $t=@t@$ s (1A)', F=sf(F), m=sf(m), a=sf(F / m), U=M2, u=sf(u), t=sf(u / (F / m))))

# S17 兩次推力
F1, a1, F2, a2 = 18.0, 1.5, 33.0, 4.0
m = (F2 - F1) / (a2 - a1)
f = F1 - m * a1
s_simple(3, 3, S(r'一名工人以水平力推動一架載貨的手推車在水平地面上前進。推力為 @F1@ N 時加速度為 @a1@ @U@；推力為 @F2@ N 時加速度為 @a2@ @U@。假設手推車所受的阻力恆定，求手推車（連貨物）的質量及阻力。', F1=sf(F1), a1=sf(a1), F2=sf(F2), a2=sf(a2), U=U2),
         S(r'A worker pushes a loaded trolley horizontally along a level floor. With a push of @F1@ N its acceleration is @a1@ @U@; with a push of @F2@ N its acceleration is @a2@ @U@. Assuming the resistance on the trolley is constant, find the mass of the trolley (with its load) and the resistance.', F1=sf(F1), a1=sf(a1), F2=sf(F2), a2=sf(a2), U=U2),
         S(r'$@F1@-f=@a1@m$，$@F2@-f=@a2@m$ (1M)；相減：$@dF@=@da@m$，$m=@m@$ kg (1A)；$f=@F1@-@m@\times@a1@=@f@$ N (1A)', F1=sf(F1), F2=sf(F2), a1=sf(a1), a2=sf(a2), dF=sf(F2 - F1), da=sf(a2 - a1), m=sf(m), f=sf(f)),
         S(r'$@F1@-f=@a1@m$, $@F2@-f=@a2@m$ (1M); subtracting: $@dF@=@da@m$, $m=@m@$ kg (1A); $f=@F1@-@m@\times@a1@=@f@$ N (1A)', F1=sf(F1), F2=sf(F2), a1=sf(a1), a2=sf(a2), dF=sf(F2 - F1), da=sf(a2 - a1), m=sf(m), f=sf(f)), lines=5)

# S18 汽車停下距離求總阻力
m, u, s = 1300.0, 30.0, 45.0
dec = u ** 2 / (2 * s)
s_simple(3, 3, S(r'一輛 @m@ kg 的汽車以 @u@ @U1@ 行駛，司機緊急剎車後汽車勻減速，行駛 @s@ m 後停下。求作用於汽車的總阻力（包括剎車力）。', m=sf(m), u=sf(u), U1=U1, s=sf(s)),
         S(r'A car of mass @m@ kg travelling at @u@ @U1@ makes an emergency stop. It decelerates uniformly and stops after @s@ m. Find the total retarding force on the car (including the braking force).', m=sf(m), u=sf(u), U1=U1, s=sf(s)),
         S(r'$0=@u@^2-2a(@s@)$ (1M)，$a=@d@@U@$ (1A)；$F=@m@\times@d@=@F@$ N (1A)', u=sf(u), s=sf(s), d=sf(dec), U=M2, m=sf(m), F=sci(m * dec)),
         S(r'$0=@u@^2-2a(@s@)$ (1M), $a=@d@@U@$ (1A); $F=@m@\times@d@=@F@$ N (1A)', u=sf(u), s=sf(s), d=sf(dec), U=M2, m=sf(m), F=sci(m * dec)), lines=4)

# S19 熱氣球加速下降
m, a = 600.0, 0.50
L_ = m * (G - a)
s_simple(3, 3, S(r'一個總質量為 @m@ kg 的熱氣球正以 @a@ @U@ 的加速度向下加速。空氣阻力可略去不計。求空氣對熱氣球的向上升力。（取 $g=9.81$ @U@）', m=sf(m), a=sf(a), U=U2),
         S(r'A hot-air balloon of total mass @m@ kg is accelerating downwards at @a@ @U@. Air resistance is negligible. Find the upward lift of the air on the balloon. (Take $g=9.81$ @U@.)', m=sf(m), a=sf(a), U=U2),
         S(r'取向下為正：$mg-L=ma$ (1M)；$@m@\times9.81-L=@m@\times@a@$ (1M)；$L=@L@$ N (1A)', m=sf(m), a=sf(a), L=sf(L_, 3)),
         S(r'Taking downwards as positive: $mg-L=ma$ (1M); $@m@\times9.81-L=@m@\times@a@$ (1M); $L=@L@$ N (1A)', m=sf(m), a=sf(a), L=sf(L_, 3)), lines=4)

# S20 降落傘張開求空氣阻力
m, d = 90.0, 12.0
R = m * (G + d)
s_simple(3, 3, S(r'一名跳傘員連裝備的總質量為 @m@ kg。降落傘張開後的一刻，他仍向下運動，但以 @d@ @U@ 減速。求該刻作用於他的空氣阻力。（取 $g=9.81$ @U@）', m=sf(m), d=sf(d), U=U2),
         S(r'A skydiver with his equipment has a total mass of @m@ kg. Just after the parachute opens, he is still moving downwards but decelerating at @d@ @U@. Find the air resistance on him at that instant. (Take $g=9.81$ @U@.)', m=sf(m), d=sf(d), U=U2),
         S(r'加速度向上 @d@ @U@ (1M)；取向上為正：$R-@m@\times9.81=@m@\times@d@$ (1M)；$R=@R@$ N (1A)', d=sf(d), U=U2, m=sf(m), R=sf(R, 3)),
         S(r'The acceleration is @d@ @U@ upwards (1M); taking upwards as positive: $R-@m@\times9.81=@m@\times@d@$ (1M); $R=@R@$ N (1A)', d=sf(d), U=U2, m=sf(m), R=sf(R, 3)), lines=4)


# ======================= 自我檢查 =======================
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
            assert 2 <= len(q['parts']) <= 4
            m_ = sum(p['marks'] for p in q['parts']); assert 2 <= m_ <= 8, m_
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    from collections import Counter
    k = Counter((q['topic'], q['kind']) for q in Q)
    assert k == Counter({('n2', 'MC'): 50, ('n2', 'SQ'): 30, ('n2', 'S'): 20}), k
    d = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and d[1] == 30 and d[2] == 50 and d[3] == 20, d
    let = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(let.values()) - min(let.values()) <= 2, let


_selfcheck()

if __name__ == '__main__':
    from collections import Counter
    print(len(Q), Counter(q['diff'] for q in Q), Counter((q['kind'], q['diff']) for q in Q), Counter(q['answer'] for q in Q if q['kind'] == 'MC'),
          sum(1 for q in Q if 'fig' in q or 'fig_zh' in q or any('fig_zh' in p for p in q.get('parts', []))))
