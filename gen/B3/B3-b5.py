# B3 新題批次 B3-b5：摩擦力與終端速度（fric）、隔離體圖（fbd）
# 重點：摩擦力、空氣阻力及終端速度圖像。不用斜面分量（B4）、不用能量（B6）。
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到）

TOPICS = {
    'fric': {'zh': '摩擦力與終端速度', 'en': 'Friction and terminal velocity'},
    'fbd': {'zh': '隔離體圖', 'en': 'Free-body diagrams'},
}

g = 9.81
G = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'
A2 = r'm s$^{-2}$'
MS = r'm s$^{-1}$'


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
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def N(x, n=3):
    return (r'$%s$ N' % sci(x, n)) if abs(x) >= 1e4 else '%s N' % sf(x, n)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'


def ground(x1, x2, y=0.0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def box(x1, y1, x2, y2, lab=None, fill='gray!15'):
    s = r'\filldraw[fill=%s,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x1, y1, x2, y2)
    if lab:
        s += r'\node at (%.3f,%.3f) {%s};' % ((x1 + x2) / 2, (y1 + y2) / 2, lab)
    return s


def arr(x, y, dx, dy, lab=None, pos=None, thick='very thick', mid=False):
    if pos is None:
        if abs(dy) >= abs(dx):
            pos = 'above' if dy > 0 else 'below'
        else:
            pos = 'right' if dx > 0 else 'left'
    s = r'\draw[->,%s] (%.3f,%.3f) -- (%.3f,%.3f)' % (thick, x, y, x + dx, y + dy)
    if lab:
        s += r' node[%s%s,inner sep=2pt] {%s}' % ('midway,' if mid else '', pos, lab)
    return s + ';'


def motion(x, y, L, length=1.0, txt=None, left=False):
    """運動方向箭咀（細線）。"""
    t = txt or {'zh': '運動方向', 'en': 'direction of motion'}[L]
    dx = -length if left else length
    return (r'\draw[->,thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + dx, y) +
            r'\node[above,inner sep=1pt,font=\footnotesize] at (%.2f,%.2f) {%s};' % (x + dx / 2, y + 0.12, t))


def fbd(forces, w=0.7, h=0.55, lab=None, x0=0.0, y0=0.0):
    """隔離體圖：forces = [(方向 u/d/l/r, 長度, 標籤, 沿邊偏移)]。箭咀由方塊邊緣出發。"""
    s = box(x0 - w / 2, y0 - h / 2, x0 + w / 2, y0 + h / 2, lab)
    for f in forces:
        d, ln, lb = f[0], f[1], f[2]
        off = f[3] if len(f) > 3 else 0.0
        if d == 'u':
            s += arr(x0 + off, y0 + h / 2, 0, ln, lb)
        elif d == 'd':
            s += arr(x0 + off, y0 - h / 2, 0, -ln, lb)
        elif d == 'r':
            s += arr(x0 + w / 2, y0 + off, ln, 0, lb)
        else:
            s += arr(x0 - w / 2, y0 + off, -ln, 0, lb)
    return s


def opt4(panels, sep=3.6, top=1.7, lx=-1.2):
    s = PIC
    for i, p in enumerate(panels):
        s += r'\begin{scope}[shift={(%.2f,0)}]%s\node[font=\sffamily\bfseries] at (%.2f,%.2f) {%s};\end{scope}' % (
            i * sep, p, lx, top, 'ABCD'[i])
    return s + END


def stick(x, y, h=1.6):
    """簡單人形（站立），(x,y) 雙腳中點。"""
    hip, sh, r = y + 0.45 * h, y + 0.78 * h, 0.1 * h
    s = r'\draw[thick] (%.3f,%.3f) circle (%.3f);' % (x, sh + r + 0.02, r)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, sh, x, hip)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, hip, x - 0.15 * h, y, x, hip, x + 0.15 * h, y)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, sh - 0.05, x - 0.2 * h, hip, x, sh - 0.05, x + 0.2 * h, hip)
    return s


def table(rows, cw=1.3, hw=2.6, rh=0.62):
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


def expo(vT, tau, t0, t1, v0=0.0, n=40):
    """v = vT + (v0 - vT) e^{-(t-t0)/tau}，t 由 t0 至 t1。"""
    return [(t0 + (t1 - t0) * i / n, vT + (v0 - vT) * math.exp(-((t1 - t0) * i / n) / tau)) for i in range(n + 1)]


def rise(vT, t0, t1, v0=0.0, n=50):
    """空氣阻力與 v^2 成正比、由 v0 (< vT) 向下加速：v = vT tanh(g(t-t0)/vT + atanh(v0/vT))。t=t0 時斜率不大於 g。"""
    k = math.atanh(v0 / vT)
    return [(t0 + (t1 - t0) * i / n, vT * math.tanh(g * (t1 - t0) * i / n / vT + k)) for i in range(n + 1)]


def graph(xmax, dx, ymax, dy, xlab, ylab, curves=(), kx=1, ky=1, c=0.4, pts=(), dash=(), hl=(), ytl=None, xtl=None):
    """方格線圖（方格正方形）。dx, dy：每格數值；kx, ky：每幾格標刻度。
    curves：[[(x,y),...]]；pts：[(x,y,標籤,錨位)]；dash：[(x,y)] 由 x 軸畫虛線到點；hl：[(y, 標籤)] 水平虛線。"""
    X = lambda v: v / dx * c
    Y = lambda v: v / dy * c
    W, H = X(xmax), Y(ymax)
    b = PIC
    b += r'\draw[gray!40,step=%.3f] (0,0) grid (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[->] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.45, ylab)
    b += r'\draw[->] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.45, xlab)
    nx, ny = int(round(xmax / dx)), int(round(ymax / dy))
    for i in range(kx, nx + 1, kx):
        lab = (xtl or (lambda v: '%g' % v))(i * dx)
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%s};' % (X(i * dx), lab)
    for j in range(ky, ny + 1, ky):
        lab = (ytl or (lambda v: '%g' % v))(j * dy)
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (Y(j * dy), lab)
    b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    for pts_ in curves:
        b += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(p[0]), Y(p[1])) for p in pts_) + ';'
    for (x, y) in dash:
        b += r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f);' % (X(x), X(x), Y(y))
    for (y, lab) in hl:
        b += r'\draw[dashed] (0,%.3f) -- (%.3f,%.3f);' % (Y(y), W, Y(y))
        if lab:
            b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (W, Y(y), lab)
    for p in pts:
        x, y, lab, anc = p
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(x), Y(y), anc, X(x), Y(y), lab)
    return b + END


def gp(curves, xl='$t$', yl='$v$', hl=None, W=2.3, H=1.7, dashed=()):
    """選項用小線圖（無刻度）；curves 用 0–1 的相對座標。hl=(y, 標籤) 水平虛線。"""
    x0, y0 = -0.9, -0.6
    s = r'\draw[->] (%.2f,%.2f) -- (%.2f,%.2f) node[right,inner sep=1pt] {%s};' % (x0, y0, x0 + W + 0.25, y0, xl)
    s += r'\draw[->] (%.2f,%.2f) -- (%.2f,%.2f) node[above,inner sep=1pt] {%s};' % (x0, y0, x0, y0 + H + 0.2, yl)
    s += r'\node[below left,inner sep=1pt,font=\footnotesize] at (%.2f,%.2f) {0};' % (x0, y0)
    for cv in curves:
        s += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (x0 + u * W, y0 + v * H) for u, v in cv) + ';'
    if hl:
        s += r'\draw[dashed] (%.2f,%.3f) -- (%.2f,%.3f);' % (x0, y0 + hl[0] * H, x0 + W, y0 + hl[0] * H)
        s += r'\node[left,inner sep=1pt,font=\footnotesize] at (%.2f,%.3f) {%s};' % (x0, y0 + hl[0] * H, hl[1])
    return s


def nexp(v0, v1, k=4.0, u0=0.0, u1=1.0, n=30):
    """相對座標：由 (u0, v0) 指數趨近 v1。"""
    return [(u0 + (u1 - u0) * i / n, v1 + (v0 - v1) * math.exp(-k * i / n)) for i in range(n + 1)]


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('A' * 13 + 'B' * 13 + 'C' * 12 + 'D' * 12)
random.Random(3505).shuffle(_LET)
_it = iter(_LET)


def nxt():
    return next(_it)


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = nxt()
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    assert len(opts) == 3
    opts.insert(pos, correct)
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


def mcfig(topic, diff, zh, en, correct_panel, wrong_panels, why_zh, why_en, sep=3.6, top=1.7, lx=-1.2, pre=None, **kw):
    """選項是圖。why_zh / why_en 是 function(答案字母, 錯誤選項字母 list（按 wrong_panels 次序）)。"""
    letter = nxt()
    pos = 'ABCD'.index(letter)
    pan = list(wrong_panels)
    assert len(pan) == 3
    pan.insert(pos, correct_panel)
    wl = [L for L in 'ABCD' if L != letter]
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'opts': ['A', 'B', 'C', 'D'], 'optfig': True,
         'why_zh': why_zh(letter, wl), 'why_en': why_en(letter, wl)}
    if pre:
        d['fig_zh'] = opt4([p('zh') if callable(p) else p for p in pan], sep, top, lx)
        d['fig_en'] = opt4([p('en') if callable(p) else p for p in pan], sep, top, lx)
    elif any(callable(p) for p in pan):
        d['fig_zh'] = opt4([p('zh') if callable(p) else p for p in pan], sep, top, lx)
        d['fig_en'] = opt4([p('en') if callable(p) else p for p in pan], sep, top, lx)
    else:
        d['fig'] = opt4(pan, sep, top, lx)
    d.update(kw)
    CHECK.append((d['opts'], letter, letter))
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


Q = []
LEG = r'圖中 $W$：重量，$R$：正向反作用力，$f$：摩擦力，$D$：空氣阻力。'
LEGE = r'In the diagrams, $W$: weight, $R$: normal reaction, $f$: friction, $D$: air resistance.'
VT = r'$v$ / m s$^{-1}$'
TS = r'$t$ / s'

# =====================================================================
# fric — MC (33)
# =====================================================================
T = 'fric'

# m1 易：書滑行後停下，摩擦力方向
Q.append(mc(T, 1,
    r'一名學生把一本書在水平桌面上向右推了一下，然後放手。書向右滑行一段距離後停下。書在滑行期間（放手後）所受的摩擦力是怎樣的？',
    r'A student gives a book a push to the right on a horizontal desk and then lets go. The book slides to the right for some distance and then stops. What is the friction acting on the book while it slides (after it is released)?',
    ('向左，與書的運動方向相反', 'to the left, opposite to the motion of the book'),
    [('向右，與書的運動方向相同', 'to the right, in the direction of motion of the book'),
     ('向右，因為手的推力仍然作用於書', 'to the right, because the push of the hand still acts on the book'),
     ('沒有摩擦力，書停下是因為推力用完了', 'there is no friction; the book stops because the push is used up')],
    r'摩擦力阻礙兩個表面之間的相對運動。書向右滑行，所以桌面對書的摩擦力向左，使書減速至停下。放手後手已不再施力，「推力用完」是錯誤觀念；書停下正是因為有向左的摩擦力。',
    r'Friction opposes the relative motion between two surfaces. The book slides to the right, so the friction from the desk on it is to the left, slowing it down to rest. Once released, the hand exerts no force; the idea that "the push is used up" is a misconception: the book stops because of the friction to the left.'))

# m2 中：走路及汽車驅動輪的摩擦力方向
Q.append(mc(T, 2,
    r'下列哪些有關摩擦力方向的描述是正確的？\\(1) 一個人在水平地面上向前步行時，地面對他後腳鞋底的摩擦力向前。\\(2) 一部汽車在水平路面上向前加速時，路面對驅動輪的摩擦力向前。\\(3) 摩擦力的方向必定與物體的運動方向相反。',
    r'Which of the following statements about the direction of friction are correct?\\(1) When a person walks forwards on level ground, the friction of the ground on the sole of his back foot is forwards.\\(2) When a car accelerates forwards on a level road, the friction of the road on the driving wheels is forwards.\\(3) The direction of friction must be opposite to the direction of motion of the object.',
    st('12'), [st('1'), st('23'), st('123')],
    r'步行時腳向後蹬地，鞋底有向後滑的趨勢，所以地面對鞋底的摩擦力向前，推人前進，(1) 正確。驅動輪轉動時輪底向後推路面，路面對輪的摩擦力向前，(2) 正確。摩擦力阻礙的是接觸面之間的「相對運動」（或其趨勢），不一定與物體整體的運動方向相反，(1)、(2) 就是例子，所以 (3) 錯。',
    r'When walking, the foot pushes backwards on the ground and the sole tends to slip backwards, so the friction on the sole is forwards and pushes the person forwards: (1) is correct. A turning driving wheel pushes the road backwards at its bottom, so the friction of the road on the wheel is forwards: (2) is correct. Friction opposes the relative motion (or its tendency) between the surfaces, not necessarily the motion of the object as a whole, as (1) and (2) show, so (3) is wrong.'))

# m3 易：箱子不動，靜摩擦力等於推力
Q.append(mc(T, 1,
    r'一名學生以 18 N 的水平力向右推一個放在粗糙水平地面上的大箱子，箱子保持靜止。地面對箱子的摩擦力是多少？',
    r'A student pushes a large box on a rough horizontal floor to the right with a horizontal force of 18 N. The box stays at rest. What is the friction of the floor on the box?',
    ('18 N，向左', '18 N, to the left'),
    [('0 N', '0 N'), ('18 N，向右', '18 N, to the right'), ('大於 18 N，向左', 'more than 18 N, to the left')],
    r'箱子靜止，合力為零，所以靜摩擦力與推力大小相等、方向相反：18 N 向左。箱子沒有移動不代表沒有摩擦力；若摩擦力大於 18 N，箱子會向左加速，不會靜止。',
    r'The box is at rest, so the net force is zero: the static friction is equal and opposite to the push, 18 N to the left. No motion does not mean no friction; if the friction were larger than 18 N, the box would accelerate to the left.'))

# m4 中：最大靜摩擦力 40 N，推 30 N
Q.append(mc(T, 2,
    r'一個木箱放在粗糙的水平地面上，木箱與地面之間的最大靜摩擦力為 40 N。一名工人以 30 N 的水平力推木箱。木箱所受的摩擦力是多少？',
    r'A crate rests on a rough horizontal floor. The maximum static friction between the crate and the floor is 40 N. A worker pushes the crate with a horizontal force of 30 N. What is the friction on the crate?',
    '30 N', ['40 N', '10 N', '0 N'],
    r'30 N 小於最大靜摩擦力 40 N，木箱不會移動，靜摩擦力剛好平衡推力：30 N。40 N 只是靜摩擦力可達到的最大值，不是此刻的數值；10 N 是把兩者相減，誤以為木箱受 10 N 合力。',
    r'30 N is less than the maximum static friction of 40 N, so the crate does not move and the static friction just balances the push: 30 N. 40 N is only the largest value static friction can reach, not its value now; 10 N wrongly subtracts the two as if a net force acted.'))

# m5 中：推力 40 N、動摩擦力 25 N、10 kg
F5, f5, m5 = 40.0, 25.0, 10.0
a5 = (F5 - f5) / m5
Q.append(mc(T, 2,
    r'一名學生以 40 N 的水平力推一個質量為 10 kg 的箱子，箱子在粗糙的水平地面上滑動，所受的摩擦力為 25 N。箱子的加速度是多少？',
    r'A student pushes a box of mass 10 kg with a horizontal force of 40 N. The box slides on a rough horizontal floor and the friction on it is 25 N. What is the acceleration of the box?',
    sf(a5, 2) + ' ' + A2, [sf(F5 / m5, 2) + ' ' + A2, sf((F5 + f5) / m5, 2) + ' ' + A2, sf(f5 / m5, 2) + ' ' + A2],
    r'合力 $=40-25=15$ N，$a=\dfrac{15}{10}=%s$ %s。%s：漏了摩擦力；%s：把摩擦力加上去；%s：只用了摩擦力。' % (sf(a5, 2), A2, sf(F5 / m5, 2), sf((F5 + f5) / m5, 2), sf(f5 / m5, 2)),
    r'Net force $=40-25=15$ N, $a=\dfrac{15}{10}=%s$ %s. %s: friction ignored; %s: friction added; %s: friction alone used.' % (sf(a5, 2), A2, sf(F5 / m5, 2), sf((F5 + f5) / m5, 2), sf(f5 / m5, 2))))

# m6 中：滑行距離
u6, m6, f6 = 6.0, 2.5, 5.0
a6 = f6 / m6
s6 = u6 ** 2 / (2 * a6)
Q.append(mc(T, 2,
    r'一個質量為 2.5 kg 的木塊以 6.0 %s 的初速在粗糙的水平地面上滑行，所受的摩擦力恆為 5.0 N。木塊滑行多遠才停下？' % MS,
    r'A wooden block of mass 2.5 kg slides on a rough horizontal floor with an initial speed of 6.0 %s. The friction on it is constant at 5.0 N. How far does the block slide before it stops?' % MS,
    sf(s6, 2) + ' m', [sf(u6 ** 2 / a6, 2) + ' m', sf(u6 / a6, 2) + ' m', sf(u6 ** 2 / (2 * f6), 2) + ' m'],
    r'減速度 $a=\dfrac{5.0}{2.5}=%s$ %s；$v^2=u^2-2as \Rightarrow 0=6.0^2-2(%s)s$，$s=%s$ m。%s m：漏了公式中的 2；%s m：算了停下所需的時間（s），不是距離；%s m：把摩擦力 5.0 N 當作減速度。' % (sf(a6, 2), A2, sf(a6, 2), sf(s6, 2), sf(u6 ** 2 / a6, 2), sf(u6 / a6, 2), sf(u6 ** 2 / (2 * f6), 2)),
    r'Deceleration $a=\dfrac{5.0}{2.5}=%s$ %s; $v^2=u^2-2as \Rightarrow 0=6.0^2-2(%s)s$, $s=%s$ m. %s m: the 2 in the equation missed; %s m: the stopping time (in s) found instead of the distance; %s m: the friction 5.0 N used as the deceleration.' % (sf(a6, 2), A2, sf(a6, 2), sf(s6, 2), sf(u6 ** 2 / a6, 2), sf(u6 / a6, 2), sf(u6 ** 2 / (2 * f6), 2))))

# m7 中：汽車剎車
m7, u7, t7 = 1400.0, 18.0, 3.0
F7 = m7 * u7 / t7
Q.append(mc(T, 2,
    r'一部質量為 1400 kg 的汽車以 18 %s 在水平路面上行駛。司機剎車後，汽車在 3.0 s 內均勻減速至靜止。路面對汽車的平均摩擦力（剎車力）是多少？（空氣阻力不計）' % MS,
    r'A car of mass 1400 kg travels at 18 %s on a level road. After the driver brakes, the car decelerates uniformly to rest in 3.0 s. What is the average friction (braking force) of the road on the car? (Neglect air resistance.)' % MS,
    N(F7), [N(m7 * u7), N(m7 * u7 / (2 * t7)), N(m7 * g)],
    r'$a=\dfrac{18}{3.0}=6.0$ %s，$f=ma=1400\times6.0=%s$ N。%s：用了 $mv$，漏除時間；%s：多除了 2；%s：誤用汽車的重量。' % (A2, sf(F7), N(m7 * u7), N(m7 * u7 / (2 * t7)), N(m7 * g)),
    r'$a=\dfrac{18}{3.0}=6.0$ %s, $f=ma=1400\times6.0=%s$ N. %s: $mv$ used without dividing by the time; %s: wrongly divided by 2; %s: the weight of the car used.' % (A2, sf(F7), N(m7 * u7), N(m7 * u7 / (2 * t7)), N(m7 * g))))

# m8 易：空氣阻力與形狀、截面面積
Q.append(mc(T, 1,
    r'下列哪些有關空氣阻力的描述是正確的？\\(1) 跳傘員張開降落傘後，在同一速率下所受的空氣阻力大增。\\(2) 以相同速率下墜時，一張攤平的紙比同一張揉成一團的紙所受的空氣阻力大。\\(3) 物體以終端速度下墜時，所受的空氣阻力為零。',
    r'Which of the following statements about air resistance are correct?\\(1) When a skydiver opens the parachute, the air resistance on him at the same speed increases greatly.\\(2) Falling at the same speed, a flat sheet of paper experiences a larger air resistance than the same sheet crumpled into a ball.\\(3) When an object falls at terminal velocity, the air resistance on it is zero.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1)、(2) 正確：空氣阻力與物體的形狀及截面面積有關，降落傘張開後及攤平的紙的截面面積較大，空氣阻力較大。(3) 錯：以終端速度下墜時合力為零，空氣阻力等於重量，並不是零。',
    r'(1) and (2) are correct: air resistance depends on the shape and cross-sectional area of the object; the open parachute and the flat sheet have larger cross-sectional areas, so the air resistance is larger. (3) is wrong: at terminal velocity the net force is zero, so the air resistance equals the weight; it is not zero.'))

# m9 難：以大於終端速度的速率向下拋出
vt9 = 0.45
p_ok = gp([nexp(0.85, vt9, 4.5)], hl=(vt9, '$v_T$'))
p_w1 = gp([nexp(0.0, vt9, 4.5)], hl=(vt9, '$v_T$'))
p_w2 = gp([nexp(0.85, 0.98, 3.0)], hl=(vt9, '$v_T$'))
p_w3 = gp([[(0, 0.85), (1.0, 0.0)]], hl=(vt9, '$v_T$'))
Q.append(mcfig(T, 3,
    r'一個小膠球在空氣中下墜時的終端速度為 $v_T$。一名學生從高樓頂部把膠球以大於 $v_T$ 的速率豎直向下拋出。空氣阻力隨速率增加。下列哪一個速度–時間線圖最能代表膠球拋出後的運動？（向下為正）',
    r'A small plastic ball has a terminal velocity $v_T$ when falling through air. A student throws the ball vertically downwards from the top of a tall building with a speed greater than $v_T$. Air resistance increases with speed. Which velocity–time graph best represents the motion of the ball after it is thrown? (Take downwards as positive.)',
    p_ok, [p_w1, p_w2, p_w3],
    lambda a, wl: r'起初速率大於 $v_T$，空氣阻力大於重量，合力向上，膠球減速；速率減少令空氣阻力減少，減速度亦減少，速度逐漸趨近 $v_T$（線的斜率逐漸變為零）。答案 %s。%s 由零開始，忽略了初速；%s 表示膠球繼續加速，但此時空氣阻力大於重量；%s 表示膠球均勻減速至停下，但速率降至 $v_T$ 時合力已為零，不會再減速。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'At first the speed is greater than $v_T$, so the air resistance is greater than the weight: the net force is upwards and the ball slows down. As the speed decreases, the air resistance and hence the deceleration decrease, and the velocity approaches $v_T$ (the slope gradually becomes zero). Answer %s. %s starts from zero, ignoring the initial speed; %s shows the ball speeding up, but the air resistance exceeds the weight; %s shows uniform deceleration to rest, but once the speed falls to $v_T$ the net force is zero and the ball no longer slows down.' % (a, wl[0], wl[1], wl[2])))

# m10 易：0.60 kg 籃球、阻力 2.5 N 的加速度
m10, D10 = 0.60, 2.5
a10 = (m10 * g - D10) / m10
Q.append(mc(T, 1,
    r'一個質量為 %s kg 的籃球從高處豎直落下。某一刻籃球所受的空氣阻力為 %s N。此刻籃球的加速度是多少？' % (sf(m10, 2), sf(D10, 2)) + G,
    r'A basketball of mass %s kg is dropped vertically from a height. At a certain instant the air resistance on it is %s N. What is the acceleration of the basketball at this instant? ' % (sf(m10, 2), sf(D10, 2)) + GE,
    (sf(a10) + ' %s，向下' % A2, sf(a10) + ' %s downwards' % A2),
    [('9.81 %s，向下' % A2, '9.81 %s downwards' % A2), ('%s %s，向上' % (sf(D10 / m10), A2), '%s %s upwards' % (sf(D10 / m10), A2)),
     ('%s %s，向下' % (sf((m10 * g + D10) / m10), A2), '%s %s downwards' % (sf((m10 * g + D10) / m10), A2))],
    r'$W=%s\times9.81=%s$ N；合力 $=%s-%s=%s$ N（向下）；$a=\dfrac{%s}{%s}=%s$ %s。9.81：漏了空氣阻力；%s：只用了空氣阻力；%s：把空氣阻力當作向下的力。' % (sf(m10, 2), sf(m10 * g, 4), sf(m10 * g, 4), sf(D10, 2), sf(m10 * g - D10, 4), sf(m10 * g - D10, 4), sf(m10, 2), sf(a10), A2, sf(D10 / m10), sf((m10 * g + D10) / m10)),
    r'$W=%s\times9.81=%s$ N; net force $=%s-%s=%s$ N (downwards); $a=\dfrac{%s}{%s}=%s$ %s. 9.81: air resistance ignored; %s: air resistance alone used; %s: air resistance taken as a downward force.' % (sf(m10, 2), sf(m10 * g, 4), sf(m10 * g, 4), sf(D10, 2), sf(m10 * g - D10, 4), sf(m10 * g - D10, 4), sf(m10, 2), sf(a10), A2, sf(D10 / m10), sf((m10 * g + D10) / m10))))

# m11 中：質量不同、降落傘相同
Q.append(mc(T, 2,
    r'跳傘員 P 和 Q 使用大小和形狀相同的降落傘，P（連裝備）的質量比 Q 大。兩人打開降落傘後最終都以終端速度下降。空氣阻力只取決於速率及降落傘的形狀和大小。下列哪一項是正確的？',
    r'Skydivers P and Q use parachutes of the same size and shape. P (with equipment) has a larger mass than Q. After opening their parachutes, both finally fall at terminal velocity. Air resistance depends only on the speed and the shape and size of the parachute. Which of the following is correct?',
    ('P 的終端速度較大，因為要較大的空氣阻力才能平衡 P 較大的重量。', 'P has a larger terminal velocity, because a larger air resistance is needed to balance its larger weight.'),
    [('兩人的終端速度相同，因為降落傘相同。', 'Both have the same terminal velocity because the parachutes are the same.'),
     ('Q 的終端速度較大，因為 Q 的質量較小，較容易加速。', 'Q has a larger terminal velocity, because its smaller mass is easier to accelerate.'),
     ('P 的終端速度較小，因為 P 的慣性較大。', 'P has a smaller terminal velocity, because P has a larger inertia.')],
    r'以終端速度下降時，空氣阻力等於重量。P 的重量較大，要較大的空氣阻力才達至平衡；空氣阻力隨速率增加，所以 P 要達到較高的速率，終端速度較大。降落傘相同只表示同一速率下空氣阻力相同，不表示終端速度相同。',
    r'At terminal velocity, the air resistance equals the weight. P is heavier, so a larger air resistance is needed for balance; since air resistance increases with speed, P must reach a higher speed: its terminal velocity is larger. The same parachute only means equal air resistance at the same speed, not equal terminal velocities.'))

# m12 難：阻力與速率成正比，在一半終端速度時的加速度
a12 = g / 2
Q.append(mc(T, 3,
    r'一粒小鋼珠在一種油中由靜止豎直下沉。鋼珠所受的阻力與它的速率成正比，最終以終端速度 $v_T$ 下沉（只考慮鋼珠的重量及油的阻力）。當鋼珠的速率是 $\dfrac{1}{2}v_T$ 時，它的加速度是多少？' + G,
    r'A small steel ball sinks vertically from rest in an oil. The resistive force on it is directly proportional to its speed, and it finally sinks at a terminal velocity $v_T$ (consider only the weight of the ball and the resistance of the oil). What is the acceleration of the ball when its speed is $\dfrac{1}{2}v_T$? ' + GE,
    sf(a12) + ' ' + A2, ['9.81 ' + A2, sf(g / 4) + ' ' + A2, sf(3 * g / 4) + ' ' + A2],
    r'在 $v_T$ 時阻力 $=W=mg$；阻力 $\propto v$，在 $\dfrac{1}{2}v_T$ 時阻力 $=\dfrac{1}{2}mg$。合力 $=mg-\dfrac{1}{2}mg=\dfrac{1}{2}mg$，$a=\dfrac{1}{2}g=%s$ %s。9.81：漏了阻力；%s：把阻力當作與 $v^2$ 成正比（$\dfrac{1}{4}mg$），再誤把阻力除以 $m$ 當作加速度；%s：是阻力與 $v^2$ 成正比時的答案。' % (sf(a12), A2, sf(g / 4), sf(3 * g / 4)),
    r'At $v_T$, resistance $=W=mg$; since resistance $\propto v$, at $\dfrac{1}{2}v_T$ it is $\dfrac{1}{2}mg$. Net force $=mg-\dfrac{1}{2}mg=\dfrac{1}{2}mg$, so $a=\dfrac{1}{2}g=%s$ %s. 9.81: resistance ignored; %s: resistance taken as proportional to $v^2$ ($\dfrac{1}{4}mg$), and then resistance divided by $m$ wrongly taken as the acceleration; %s: the answer if resistance were proportional to $v^2$.' % (sf(a12), A2, sf(g / 4), sf(3 * g / 4))))

# m14 中：打開降落傘後的瞬間
Q.append(mc(T, 2,
    r'一名跳傘員以終端速度豎直下降，然後打開降落傘。下列哪些是打開降落傘後瞬間的正確描述？\\(1) 空氣阻力大於他的重量。\\(2) 他開始向上運動。\\(3) 他的加速度向上。',
    r'A skydiver is falling vertically at terminal velocity and then opens his parachute. Which of the following correctly describe the moment just after the parachute opens?\\(1) The air resistance is greater than his weight.\\(2) He starts to move upwards.\\(3) His acceleration is upwards.',
    st('13'), [st('1'), st('12'), st('123')],
    r'打開降落傘後，同一速率下空氣阻力大增，大於重量，(1) 正確；合力向上，所以加速度向上，(3) 正確。但他仍然向下運動，只是速率減少（向下減速），(2) 錯。',
    r'After the parachute opens, the air resistance at the same speed becomes much larger than the weight: (1) is correct. The net force is upwards, so the acceleration is upwards: (3) is correct. He is still moving downwards, only slowing down, so (2) is wrong.'))


# m15 中：v–t 圖各階段
def vt15():
    c1 = rise(50, 0, 20)
    c2 = expo(6, 1.1, 20, 32, v0=c1[-1][1])
    return graph(32, 2, 60, 5, TS, VT, [c1, c2], kx=2, ky=2, c=0.38,
                 pts=[(4, 50 * math.tanh(4 * g / 50), 'P', 'above left'), (16, 50, 'Q', 'above'),
                      (21, 6 + 44 * math.exp(-1 / 1.1), 'R', 'right'), (28, 6, 'S', 'above')])


Q.append(mc(T, 2,
    r'一名跳傘員由靜止跳出直升機，在 $t=20$ s 打開降落傘。下圖是他的速度–時間線圖（向下為正）。在 P、Q、R、S 哪一點，作用於他的空氣阻力大於他的重量？',
    r'A skydiver jumps from a hovering helicopter at rest and opens his parachute at $t=20$ s. The figure shows his velocity–time graph (downwards positive). At which of the points P, Q, R and S is the air resistance on him greater than his weight?',
    ('R', 'R'), [('P', 'P'), ('Q', 'Q'), ('S', 'S')],
    r'空氣阻力大於重量時，合力向上，跳傘員向下減速，線的斜率為負：只有 R（開傘後速率下降）。P 速率增加，空氣阻力小於重量；Q、S 以終端速度下降，空氣阻力等於重量。',
    r'When the air resistance exceeds the weight, the net force is upwards and the skydiver slows down: the slope is negative. Only R (after the parachute opens, the speed falls). At P the speed increases, so the air resistance is less than the weight; at Q and S he falls at terminal velocity and the air resistance equals the weight.',
    fig=vt15()))

# m16 中：推動力不變，汽車加速
Q.append(mc(T, 2,
    r'一部汽車在水平路面上由靜止開始行駛，路面對汽車的推動力保持不變。在汽車加速的過程中，下列哪些描述是正確的？\\(1) 空氣阻力增加。\\(2) 加速度減少。\\(3) 作用於汽車的合力增加。',
    r'A car starts from rest on a level road. The driving force from the road on the car stays constant. Which of the following statements about the car while it is speeding up are correct?\\(1) The air resistance increases.\\(2) The acceleration decreases.\\(3) The net force on the car increases.',
    st('12'), [st('1'), st('13'), st('123')],
    r'速率增加，空氣阻力增加，(1) 正確。合力 = 推動力 − 阻力，推動力不變而阻力增加，合力減少，(3) 錯；由 $F=ma$，加速度減少，(2) 正確。當阻力增至等於推動力時，汽車達到最高速率。',
    r'As the speed increases, the air resistance increases: (1) is correct. Net force = driving force − resistance; the driving force is constant and the resistance increases, so the net force decreases: (3) is wrong. By $F=ma$, the acceleration decreases: (2) is correct. When the resistance has risen to equal the driving force, the car reaches its maximum speed.'))

# m17 難：單車手最高速率，D = 0.30 v^2
k17, F17 = 0.30, 150.0
v17 = math.sqrt(F17 / k17)
Q.append(mc(T, 3,
    r'一名單車手在水平路面上踏單車，地面對單車的最大推動力為 150 N。單車手和單車所受的總阻力 $D$（以 N 計）與速率 $v$（以 %s 計）的關係為 $D=0.30v^2$。單車手在這條路上可達到的最高速率是多少？' % MS,
    r'A cyclist rides on a level road. The maximum driving force of the ground on the bicycle is 150 N. The total resistive force $D$ (in N) on the cyclist and the bicycle is related to the speed $v$ (in %s) by $D=0.30v^2$. What is the maximum speed the cyclist can reach on this road?' % MS,
    sf(v17) + ' ' + MS, ['500 ' + MS, sf(math.sqrt(F17 * k17)) + ' ' + MS, sf(v17 / 2) + ' ' + MS],
    r'最高速率時合力為零（不能再加速）：$0.30v^2=150$，$v^2=500$，$v=%s$ %s。500：漏開方；%s：把 150 乘 0.30 後開方；%s：多除了 2。' % (sf(v17), MS, sf(math.sqrt(F17 * k17)), sf(v17 / 2)),
    r'At maximum speed the net force is zero (no further acceleration): $0.30v^2=150$, $v^2=500$, $v=%s$ %s. 500: square root not taken; %s: 150 multiplied by 0.30 before the square root; %s: wrongly halved.' % (sf(v17), MS, sf(math.sqrt(F17 * k17)), sf(v17 / 2))))

# m18 難：有空氣阻力的上拋
Q.append(mc(T, 3,
    r'一個球被豎直向上拋出，然後落回拋出點。球受到空氣阻力。下列哪些描述是正確的？\\(1) 在最高點時，球的加速度等於 $g$。\\(2) 球上升時，加速度的量值大於 $g$。\\(3) 球下降時，加速度的量值小於 $g$。',
    r'A ball is thrown vertically upwards and then falls back to the point of projection. Air resistance acts on the ball. Which of the following statements are correct?\\(1) At the highest point, the acceleration of the ball equals $g$.\\(2) While the ball rises, the magnitude of its acceleration is greater than $g$.\\(3) While the ball falls, the magnitude of its acceleration is less than $g$.',
    st('123'), [st('1'), st('23'), st('12')],
    r'上升時重量和空氣阻力都向下，合力大於 $mg$，加速度大於 $g$，(2) 正確。在最高點球瞬時靜止，沒有空氣阻力，只受重量，加速度 $=g$，(1) 正確。下降時空氣阻力向上，合力小於 $mg$，加速度小於 $g$，(3) 正確。',
    r'While rising, both the weight and the air resistance act downwards, so the net force exceeds $mg$ and the acceleration exceeds $g$: (2) is correct. At the highest point the ball is momentarily at rest, so there is no air resistance and only the weight acts: acceleration $=g$, (1) is correct. While falling, the air resistance is upwards, so the net force is less than $mg$ and the acceleration is less than $g$: (3) is correct.'))

# m19 易：真空管中的羽毛和硬幣
Q.append(mc(T, 1,
    r'一根長玻璃管內放有一根羽毛和一枚硬幣。把管內的空氣抽走後，把管倒轉，使羽毛和硬幣同時由靜止下墜。下列哪一項是正確的？',
    r'A long glass tube contains a feather and a coin. The air in the tube is pumped out and the tube is then turned upside down, so that the feather and the coin start falling from rest at the same time. Which of the following is correct?',
    ('兩者同時到達管底，因為沒有空氣阻力，兩者的加速度都是 $g$。', 'Both reach the bottom together, because there is no air resistance and both accelerate at $g$.'),
    [('硬幣先到達管底，因為硬幣較重。', 'The coin reaches the bottom first because it is heavier.'),
     ('羽毛先到達管底，因為羽毛的慣性較小。', 'The feather reaches the bottom first because its inertia is smaller.'),
     ('兩者都不會下墜，因為真空中沒有重量。', 'Neither falls, because there is no weight in a vacuum.')],
    r'抽走空氣後沒有空氣阻力，兩者只受重量，加速度都等於 $g$，所以同時到達管底。重量與空氣無關，真空中仍然有重量。在有空氣時羽毛的空氣阻力相對重量很大，才會落得慢。',
    r'With the air removed there is no air resistance; both are acted on only by their weights and accelerate at $g$, so they reach the bottom together. Weight does not depend on air; it still acts in a vacuum. In air, the feather falls slowly because its air resistance is large compared with its weight.'))

# m20 中：影響摩擦力的因素
Q.append(mc(T, 2,
    r'一個木箱在水平地面上被推動，以勻速滑行。下列哪些改變會令木箱所受的摩擦力增加？\\(1) 在木箱內加入書本。\\(2) 把木箱推到一塊較粗糙的地毯上。\\(3) 在木箱底部與地面之間加上潤滑油。',
    r'A wooden crate is pushed so that it slides on a horizontal floor at a constant velocity. Which of the following changes would increase the friction on the crate?\\(1) adding books into the crate\\(2) pushing the crate onto a rougher carpet\\(3) adding lubricating oil between the bottom of the crate and the floor',
    st('12'), [st('1'), st('2'), st('123')],
    r'摩擦力取決於兩個接觸面的性質及把兩者壓在一起的力（正向反作用力）。(1) 加入書本令木箱較重，地面對木箱的正向反作用力增加，摩擦力增加；(2) 地毯較粗糙，摩擦力增加；(3) 潤滑油令表面較順滑，摩擦力減少。',
    r'Friction depends on the nature of the two surfaces and on how hard they are pressed together (the normal reaction). (1) Adding books makes the crate heavier, so the normal reaction and hence the friction increase; (2) a rougher carpet increases friction; (3) lubricating oil makes the surfaces smoother and reduces friction.'))

# m21 易：增加摩擦力的例子
Q.append(mc(T, 1,
    r'下列哪一項是為了增加摩擦力而設計的？',
    r'Which of the following is designed to increase friction?',
    ('在浴室地板鋪上表面有坑紋的防滑地墊', 'putting anti-slip mats with grooved surfaces on a bathroom floor'),
    [('在單車鏈上加潤滑油', 'oiling a bicycle chain'), ('在車軸上安裝滾珠軸承', 'fitting ball bearings in an axle'),
     ('在雪橇底部塗上蠟', 'waxing the bottom of a sledge')],
    r'有坑紋的防滑地墊令鞋底與地面的摩擦力增加，防止滑倒。潤滑油、滾珠軸承和塗蠟都是為了減少摩擦力。',
    r'Grooved anti-slip mats increase the friction between the soles and the floor and prevent slipping. Oil, ball bearings and wax are all used to reduce friction.'))

# m22 中：補償摩擦力的跑道
Q.append(mc(T, 2,
    r'在研究 $F=ma$ 的實驗中，一名學生把跑道的一端墊高，以補償作用於小車的摩擦力。怎樣才知道摩擦力已被補償？',
    r'In an experiment to study $F=ma$, a student raises one end of a runway to compensate for the friction acting on a trolley. How can the student tell that the friction has been compensated?',
    ('把小車輕輕推一下，紙帶上的點距離均等（小車以勻速下行）。', 'After the trolley is given a gentle push, the dots on the ticker tape are evenly spaced (the trolley moves down at constant velocity).'),
    [('小車放在跑道上，不用推也會自己向下加速。', 'The trolley, placed on the runway, accelerates down by itself without any push.'),
     ('把小車輕輕推一下，紙帶上的點距離逐漸增加。', 'After a gentle push, the spacing of the dots on the ticker tape gradually increases.'),
     ('把小車輕輕推一下，小車很快便停下。', 'After a gentle push, the trolley soon stops.')],
    r'摩擦力被補償時，作用於小車的合力為零，小車被輕推後應以勻速運動，紙帶上的點距離均等。點距逐漸增加或小車自行加速，表示跑道太斜（補償過度）；小車很快停下，表示摩擦力仍未被完全補償。',
    r'When friction is compensated, the net force on the trolley is zero, so after a gentle push it moves at constant velocity and the dots are evenly spaced. Increasing spacing or the trolley accelerating by itself means the runway is too steep (over-compensated); the trolley soon stopping means friction is not yet fully compensated.'))

# m23 難：摩擦力–施力線圖
q_ok = gp([[(0, 0), (0.5, 0.78), (0.5, 0.62), (1.0, 0.62)]], xl='$F$', yl='$f$')
q_w1 = gp([[(0, 0), (1.0, 0.95)]], xl='$F$', yl='$f$')
q_w2 = gp([[(0, 0.62), (1.0, 0.62)]], xl='$F$', yl='$f$')
q_w3 = gp([[(0, 0), (0.5, 0.78), (0.5, 0.0), (1.0, 0.0)]], xl='$F$', yl='$f$')
Q.append(mcfig(T, 3,
    r'一個木箱靜止放在粗糙的水平地面上。一名學生用一個水平力 $F$ 拉木箱，並由零開始慢慢增加 $F$，木箱起初不動，後來開始滑動。已知木箱與地面之間的最大靜摩擦力略大於木箱滑動時的摩擦力。下列哪一個線圖最能表示木箱所受的摩擦力 $f$ 與 $F$ 的關係？',
    r'A crate rests on a rough horizontal floor. A student pulls it with a horizontal force $F$, increasing $F$ slowly from zero. The crate does not move at first and later starts to slide. The maximum static friction between the crate and the floor is slightly larger than the friction when the crate slides. Which graph best shows how the friction $f$ on the crate varies with $F$?',
    q_ok, [q_w1, q_w2, q_w3],
    lambda a, wl: r'木箱未動時靜摩擦力與 $F$ 相等，$f$ 隨 $F$ 沿一條通過原點的直線上升；當 $F$ 超過最大靜摩擦力，木箱開始滑動，摩擦力降至一個略小而大致不變的數值。答案 %s。%s 表示 $f$ 一直等於 $F$，木箱永遠不會滑動；%s 表示 $F$ 很小時已有固定的摩擦力，但木箱靜止時摩擦力只會剛好平衡 $F$；%s 表示木箱滑動後沒有摩擦力。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'While the crate is at rest, the static friction equals $F$, so $f$ rises with $F$ along a straight line through the origin. When $F$ exceeds the maximum static friction, the crate starts to slide and the friction drops to a slightly smaller, roughly constant value. Answer %s. %s shows $f$ always equal to $F$, so the crate would never slide; %s shows a fixed friction even when $F$ is small, but static friction only just balances $F$; %s shows no friction once the crate slides.' % (a, wl[0], wl[1], wl[2])))

# m24 中：冰球減速
m24, u24, v24, t24 = 0.17, 6.0, 4.0, 2.0
f24 = m24 * (u24 - v24) / t24
Q.append(mc(T, 2,
    r'一個質量為 0.17 kg 的冰球在水平冰面上滑行，速率在 2.0 s 內由 6.0 %s 均勻減至 4.0 %s。冰面對冰球的摩擦力是多少？（空氣阻力不計）' % (MS, MS),
    r'An ice hockey puck of mass 0.17 kg slides on horizontal ice. Its speed decreases uniformly from 6.0 %s to 4.0 %s in 2.0 s. What is the friction of the ice on the puck? (Neglect air resistance.)' % (MS, MS),
    sf(f24, 2) + ' N', [sf(m24 * (u24 - v24), 2) + ' N', sf(m24 * u24 / t24, 2) + ' N', sf((u24 - v24) / t24, 2) + ' N'],
    r'$a=\dfrac{6.0-4.0}{2.0}=1.0$ %s，$f=ma=0.17\times1.0=%s$ N。%s N：漏除時間；%s N：用了初速除以時間；%s N：把減速度當作力。' % (A2, sf(f24, 2), sf(m24 * (u24 - v24), 2), sf(m24 * u24 / t24, 2), sf((u24 - v24) / t24, 2)),
    r'$a=\dfrac{6.0-4.0}{2.0}=1.0$ %s, $f=ma=0.17\times1.0=%s$ N. %s N: not divided by the time; %s N: the initial speed divided by the time; %s N: the deceleration taken as the force.' % (A2, sf(f24, 2), sf(m24 * (u24 - v24), 2), sf(m24 * u24 / t24, 2), sf((u24 - v24) / t24, 2))))

# m25 中：油中鋼珠的終端速度（數據表）
d25 = 0.100
t25 = [0.62, 0.48, 0.45, 0.45, 0.45]
v25 = d25 / 0.45
Q.append(mc(T, 2,
    r'一粒鋼珠在一枝盛滿油的長量筒中由靜止下沉。量筒上每隔 10.0 cm 有一個記號，一名學生記錄鋼珠經過相鄰記號所需的時間，結果如下表。鋼珠的終端速度是多少？',
    r'A steel ball sinks from rest in a tall measuring cylinder filled with oil. Marks are made on the cylinder every 10.0 cm, and a student records the time taken by the ball to pass between neighbouring marks, as shown in the table. What is the terminal velocity of the ball?',
    sf(v25) + ' ' + MS, [sf(d25 / 0.62) + ' ' + MS, sf(d25 * 5 / sum(t25)) + ' ' + MS, sf(0.45 / 0.10) + ' ' + MS],
    r'最後三段所需時間相同（0.45 s），鋼珠已達終端速度：$v=\dfrac{0.100}{0.45}=%s$ %s。%s：用了第一段的時間，那時鋼珠仍在加速；%s：用了全程的平均速率；%s：把時間除以距離。' % (sf(v25), MS, sf(d25 / 0.62), sf(d25 * 5 / sum(t25)), sf(0.45 / 0.10)),
    r'The last three intervals take the same time (0.45 s), so the ball has reached terminal velocity: $v=\dfrac{0.100}{0.45}=%s$ %s. %s: the first interval used, when the ball was still accelerating; %s: the average speed for the whole distance; %s: time divided by distance.' % (sf(v25), MS, sf(d25 / 0.62), sf(d25 * 5 / sum(t25)), sf(0.45 / 0.10)),
    **tfig([('區段', ['1', '2', '3', '4', '5']), ('時間 / s', ['%.2f' % x for x in t25])],
           [('interval', ['1', '2', '3', '4', '5']), ('time / s', ['%.2f' % x for x in t25])], cw=1.1, hw=2.0)))

# m26 中：大雨點與小雨點
Q.append(mc(T, 2,
    r'形狀相似的大雨點和小雨點由高空落下，最終都以終端速度下降。大雨點的終端速度較大。下列哪一項是最好的解釋？',
    r'A large raindrop and a small raindrop of similar shape fall from a great height, and both finally fall at terminal velocity. The large raindrop has a larger terminal velocity. Which of the following is the best explanation?',
    ('大雨點的重量較大，需要較高的速率，空氣阻力才能增至與重量相等。', 'The large raindrop is heavier, so it needs a higher speed before the air resistance rises to equal its weight.'),
    [('大雨點所受的空氣阻力較小。', 'The air resistance on the large raindrop is smaller.'),
     ('大雨點下墜時的加速度一直大於 $g$。', 'The acceleration of the large raindrop is always greater than $g$.'),
     ('小雨點達到終端速度後，所受的空氣阻力大於它的重量。', 'After reaching terminal velocity, the air resistance on the small raindrop is greater than its weight.')],
    r'終端速度時空氣阻力等於重量。大雨點較重，要較大的空氣阻力才達至平衡，而空氣阻力隨速率增加，所以終端速度較大。加速度不會大於 $g$（空氣阻力向上）；終端速度時空氣阻力等於重量，不會大於重量。',
    r'At terminal velocity the air resistance equals the weight. The large raindrop is heavier, so a larger air resistance is needed for balance; since air resistance increases with speed, its terminal velocity is larger. The acceleration can never exceed $g$ (air resistance acts upwards), and at terminal velocity the air resistance equals, not exceeds, the weight.'))

# m27 中：兩個終端速度下的空氣阻力
m27 = 80.0
W27 = m27 * g
Q.append(mc(T, 2,
    r'一名質量為 80 kg 的跳傘員（連裝備）在打開降落傘前以 55 %s 的終端速度下降，打開降落傘後以 5.0 %s 的終端速度下降。比較兩個階段他所受的空氣阻力，下列哪一項是正確的？' % (MS, MS) + G,
    r'A skydiver of mass 80 kg (with equipment) falls at a terminal velocity of 55 %s before opening his parachute, and at a terminal velocity of 5.0 %s after opening it. Which of the following correctly compares the air resistance on him in the two stages? ' % (MS, MS) + GE,
    ('兩者都是 %s N' % sf(W27), 'both are %s N' % sf(W27)),
    [('以 55 %s 下降時較大' % MS, 'larger when falling at 55 %s' % MS), ('以 5.0 %s 下降時較大' % MS, 'larger when falling at 5.0 %s' % MS),
     ('兩者都是零', 'both are zero')],
    r'兩個階段都以終端速度（勻速）下降，合力為零，空氣阻力都等於重量 $80\times9.81=%s$ N。速率不同，是因為降落傘改變了空氣阻力與速率的關係，不是因為終端速度時的空氣阻力不同。合力為零不等於空氣阻力為零。' % sf(W27),
    r'In both stages he falls at terminal (constant) velocity, so the net force is zero and the air resistance equals his weight, $80\times9.81=%s$ N. The speeds differ because the parachute changes how air resistance depends on speed, not because the air resistance at terminal velocity differs. Zero net force does not mean zero air resistance.' % sf(W27)))


# m28 易：終端速度階段的位移（面積）
def vt28():
    c1 = rise(40, 0, 12) + [(20, 40)]
    return graph(20, 1, 50, 5, TS, VT, [c1], kx=2, ky=2, c=0.38, dash=[(12, 40)])


Q.append(mc(T, 1,
    r'一個物資箱由靜止從飛機投下，豎直下墜。下圖是它的速度–時間線圖：物資箱由 $t=12$ s 起以 40 %s 的終端速度下降。物資箱由 $t=12$ s 至 $t=20$ s 下墜了多少距離？' % MS,
    r'A supply box is dropped from rest from an aircraft and falls vertically. The figure shows its velocity–time graph: from $t=12$ s the box falls at a terminal velocity of 40 %s. How far does the box fall from $t=12$ s to $t=20$ s?' % MS,
    '320 m', ['800 m', '160 m', '480 m'],
    r'該段速度不變，距離 = 線下面積 $=40\times(20-12)=320$ m。800 m：用了 $40\times20$；160 m：誤當三角形面積；480 m：用了 $40\times12$。',
    r'The velocity is constant in this stage, so distance = area under the graph $=40\times(20-12)=320$ m. 800 m: $40\times20$ used; 160 m: treated as a triangle; 480 m: $40\times12$ used.',
    fig=vt28()))

# m29 中：貨車關掉引擎後滑行
Q.append(mc(T, 2,
    r'一部貨車在水平路面上行駛，司機關掉引擎（沒有剎車），讓貨車滑行。假設貨車所受的阻力主要是空氣阻力。在貨車減速期間，它的減速度怎樣改變？為甚麼？',
    r'A lorry travels on a level road. The driver switches off the engine (without braking) and lets the lorry coast. Assume that the resistive force on the lorry is mainly air resistance. While the lorry slows down, how does its deceleration change, and why?',
    ('減速度逐漸減少，因為速率減少令空氣阻力減少。', 'The deceleration decreases gradually, because the air resistance decreases as the speed decreases.'),
    [('減速度保持不變，因為貨車的質量不變。', 'The deceleration stays constant, because the mass of the lorry does not change.'),
     ('減速度逐漸增加，因為貨車愈來愈慢。', 'The deceleration increases gradually, because the lorry gets slower and slower.'),
     ('減速度為零，因為沒有推動力。', 'The deceleration is zero, because there is no driving force.')],
    r'關掉引擎後，水平方向的合力就是阻力，$a=\dfrac{D}{m}$。速率減少，空氣阻力減少，所以減速度逐漸減少（$v$–$t$ 圖的斜率愈來愈平）。沒有推動力不代表沒有減速度，正是阻力令貨車減速。',
    r'With the engine off, the net horizontal force is the resistance, so $a=\dfrac{D}{m}$. As the speed falls, the air resistance falls, so the deceleration decreases gradually (the $v$–$t$ graph becomes less steep). No driving force does not mean no deceleration: the resistance slows the lorry down.'))

# m30 易：氣墊船
Q.append(mc(T, 1,
    r'氣墊船行駛時，船底噴出的空氣在船底與水面（或地面）之間形成一層氣墊。這樣設計的主要目的是甚麼？',
    r'When a hovercraft moves, air blown out under it forms a cushion of air between the craft and the water (or ground). What is the main purpose of this design?',
    ('減少船與水面（或地面）之間的摩擦力', 'to reduce the friction between the craft and the water (or ground)'),
    [('增加船的重量', 'to increase the weight of the craft'), ('增加船與水面之間的摩擦力，使船更穩定', 'to increase the friction between the craft and the water so that it is more stable'),
     ('令船不受空氣阻力', 'to remove the air resistance on the craft')],
    r'氣墊把船身與水面（或地面）分開，兩個表面不直接接觸，大大減少摩擦力，船只需較小的推動力就能前進。重量不變；船在空氣中前進仍然受空氣阻力。',
    r'The air cushion separates the craft from the water (or ground), so the two surfaces do not touch and the friction is greatly reduced; a smaller driving force is enough to move the craft. Its weight is unchanged, and it still experiences air resistance as it moves through air.'))

# m31 難：最大靜摩擦力 30 N、動摩擦力 24 N
Q.append(mc(T, 3,
    r'一個箱子放在粗糙的水平地面上。箱子與地面之間的最大靜摩擦力為 30 N，箱子滑動時所受的摩擦力為 24 N。下列哪些描述是正確的？\\(1) 若箱子原本靜止，以 27 N 的水平力推它，箱子保持靜止。\\(2) 若箱子原本正在滑動，以 27 N 的水平力沿運動方向推它，箱子會加速。\\(3) 若箱子原本正在滑動，以 20 N 的水平力沿運動方向推它，箱子以勻速滑動。',
    r'A box rests on a rough horizontal floor. The maximum static friction between the box and the floor is 30 N, and the friction on the box when it slides is 24 N. Which of the following statements are correct?\\(1) If the box is initially at rest and is pushed with a horizontal force of 27 N, it stays at rest.\\(2) If the box is already sliding and is pushed with a horizontal force of 27 N along its direction of motion, it accelerates.\\(3) If the box is already sliding and is pushed with a horizontal force of 20 N along its direction of motion, it slides at a constant velocity.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 27 N < 30 N，靜摩擦力可平衡推力，箱子保持靜止，正確。(2) 滑動時摩擦力為 24 N，合力 $=27-24=3$ N 沿運動方向，箱子加速，正確。(3) 合力 $=20-24=-4$ N，與運動方向相反，箱子減速，不是勻速，錯。',
    r'(1) 27 N < 30 N, so the static friction can balance the push and the box stays at rest: correct. (2) When sliding, the friction is 24 N; the net force $=27-24=3$ N along the motion, so it accelerates: correct. (3) The net force $=20-24=-4$ N, opposite to the motion, so the box slows down, not at constant velocity: wrong.'))

# m32 易：降落傘的作用
Q.append(mc(T, 1,
    r'跳傘員打開降落傘，最終能以較低的速率安全着陸。降落傘的作用是甚麼？',
    r'A skydiver opens a parachute so that he can finally land safely at a lower speed. What does the parachute do?',
    ('在同一速率下大大增加空氣阻力，使終端速度降低。', 'It greatly increases the air resistance at the same speed, so that the terminal velocity is lowered.'),
    [('減少跳傘員的重量。', 'It reduces the weight of the skydiver.'), ('減少跳傘員的質量。', 'It reduces the mass of the skydiver.'),
     ('令跳傘員不再受重量作用。', 'It stops the weight acting on the skydiver.')],
    r'降落傘面積大，在同一速率下空氣阻力大得多，空氣阻力只需較低的速率便等於重量，所以終端速度較低。跳傘員的質量和重量都不變。',
    r'The parachute has a large area, so the air resistance is much larger at the same speed; the air resistance equals the weight at a much lower speed, so the terminal velocity is lower. The mass and weight of the skydiver do not change.'))

# m33 中：空氣阻力–時間線圖
r_ok = gp([nexp(0.0, 0.78, 4.0)], yl='$D$', hl=(0.78, '$W$'))
r_w1 = gp([[(0, 0.78), (1.0, 0.78)]], yl='$D$', hl=(0.78, '$W$'))
r_w2 = gp([[(0, 0.0), (1.0, 1.0)]], yl='$D$', hl=(0.78, '$W$'))
r_w3 = gp([nexp(0.78, 0.0, 4.0)], yl='$D$', hl=(0.78, '$W$'))
Q.append(mcfig(T, 2,
    r'一個重量為 $W$ 的球由靜止在空氣中豎直下墜，最終達到終端速度。空氣阻力隨速率增加。下列哪一個線圖最能表示球所受的空氣阻力 $D$ 隨時間 $t$ 的變化？',
    r'A ball of weight $W$ falls vertically from rest through air and finally reaches terminal velocity. Air resistance increases with speed. Which graph best shows how the air resistance $D$ on the ball varies with time $t$?',
    r_ok, [r_w1, r_w2, r_w3],
    lambda a, wl: r'起初速率為零，$D=0$；速率增加，$D$ 增加，但增加得愈來愈慢（加速度減少），最後 $D$ 趨近 $W$，此時球以終端速度下降。答案 %s。%s 表示一開始已有等於 $W$ 的阻力；%s 表示 $D$ 不斷增加並超過 $W$，但 $D=W$ 時球已不再加速；%s 表示 $D$ 由 $W$ 減至零，方向相反。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'At first the speed is zero, so $D=0$. As the speed increases, $D$ increases, but more and more slowly (the acceleration decreases), and finally $D$ approaches $W$, when the ball falls at terminal velocity. Answer %s. %s shows a resistance equal to $W$ from the start; %s shows $D$ increasing without limit beyond $W$, but once $D=W$ the ball stops accelerating; %s shows $D$ falling from $W$ to zero, the reverse.' % (a, wl[0], wl[1], wl[2])))

# m34 難：質量加倍，D ∝ v^2
Q.append(mc(T, 3,
    r'一個紙製模型降落傘在空氣中下墜時，所受的空氣阻力與速率的二次方成正比。在模型上加上一些膠泥，使模型的總質量變為原來的 2 倍（形狀不變）。模型新的終端速度是原來的多少倍？',
    r'A paper model parachute falls through air, and the air resistance on it is directly proportional to the square of its speed. Some plasticine is added so that the total mass of the model becomes 2 times the original (the shape is unchanged). The new terminal velocity is how many times the original?',
    (r'$\sqrt{2}$ 倍', r'$\sqrt{2}$ times'), [('1 倍（不變）', '1 time (unchanged)'), ('2 倍', '2 times'), ('4 倍', '4 times')],
    r'終端速度時 $kv_T^2=mg$，$v_T=\sqrt{\dfrac{mg}{k}}\propto\sqrt{m}$。質量變為 2 倍，$v_T$ 變為 $\sqrt{2}\approx%s$ 倍。2 倍：誤以為 $v_T\propto m$；4 倍：把關係倒轉成 $m\propto\sqrt{v}$；不變：誤以為形狀相同終端速度就相同。' % sf(math.sqrt(2)),
    r'At terminal velocity $kv_T^2=mg$, so $v_T=\sqrt{\dfrac{mg}{k}}\propto\sqrt{m}$. Doubling the mass makes $v_T$ $\sqrt{2}\approx%s$ times as large. 2 times: $v_T\propto m$ wrongly assumed; 4 times: the relation inverted; unchanged: same shape wrongly taken to mean same terminal velocity.' % sf(math.sqrt(2))))

# =====================================================================
# fbd — MC (17)
# =====================================================================
T = 'fbd'


def _p(forces, lab=None, h=0.55):
    return fbd(forces, lab=lab, h=h)


# F1 中：剛打開降落傘
c = _p([('u', 1.1, '$D$'), ('d', 0.6, '$W$')])
w = [_p([('u', 0.8, '$D$'), ('d', 0.8, '$W$')]), _p([('u', 0.5, '$D$'), ('d', 1.0, '$W$')]),
     _p([('d', 0.8, '$W$', -0.18), ('d', 0.8, '$D$', 0.18)])]
Q.append(mcfig(T, 2,
    r'一名跳傘員以終端速度豎直下降，然後打開降落傘。下列哪一個隔離體圖最能表示打開降落傘後瞬間作用於跳傘員（連降落傘）的力？（以方塊代表跳傘員連降落傘，箭咀長度代表力的大小）' + LEG,
    r'A skydiver falls vertically at terminal velocity and then opens his parachute. Which free-body diagram best shows the forces acting on the skydiver (with the parachute) just after the parachute opens? (The skydiver with the parachute is represented by a block; arrow lengths represent the sizes of the forces.) ' + LEGE,
    c, w,
    lambda a, wl: r'開傘後瞬間速率仍然很高，而降落傘令空氣阻力大增，$D>W$，合力向上，跳傘員向下減速。答案 %s。%s 的 $D=W$，是以終端速度下降時的情況；%s 的 $D<W$，是開傘前仍在加速時的情況；%s 把空氣阻力畫成向下，但跳傘員向下運動，空氣阻力應向上。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'Just after opening, the speed is still high and the parachute makes the air resistance much larger: $D>W$, the net force is upwards and the skydiver slows down. Answer %s. %s has $D=W$, the situation at terminal velocity; %s has $D<W$, the situation while still accelerating before opening; %s draws the air resistance downwards, but the skydiver moves down, so the air resistance is upwards.' % (a, wl[0], wl[1], wl[2])))

# F2 易：放手後箱子滑行減速
c = _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$f$')])
w = [_p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$f$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$f$'), ('r', 0.8, '$F$')])]
Q.append(mcfig(T, 1,
    r'一名學生把一個箱子在粗糙的水平地面上向右推，然後放手，箱子繼續向右滑行並逐漸減速。下列哪一個隔離體圖正確顯示放手後作用於箱子的力？（$F$ 表示一個向前的力）' + LEG,
    r'A student pushes a box to the right on a rough horizontal floor and then lets go. The box continues to slide to the right and gradually slows down. Which free-body diagram correctly shows the forces acting on the box after it is released? ($F$ denotes a forward force.) ' + LEGE,
    c, w,
    lambda a, wl: r'放手後手不再施力。箱子受重量 $W$、正向反作用力 $R$ 及摩擦力 $f$；箱子向右滑，摩擦力向左，令箱子減速。答案 %s。%s 的摩擦力方向錯；%s 漏了摩擦力，箱子不會減速；%s 多了向前的力，放手後已沒有推力。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'After release the hand exerts no force. The box has its weight $W$, the normal reaction $R$ and friction $f$; it slides to the right, so friction is to the left and slows it down. Answer %s. %s has friction in the wrong direction; %s misses friction, so the box would not slow down; %s adds a forward force, but there is no push after release.' % (a, wl[0], wl[1], wl[2])))

# F3 難：上拋球在最高點
c = _p([('d', 0.9, '$W$')])
w = [_p([('u', 0.5, '$D$'), ('d', 0.9, '$W$')]), _p([('d', 0.9, '$W$', -0.18), ('d', 0.5, '$D$', 0.18)]),
     _p([('u', 0.9, '$F$'), ('d', 0.9, '$W$')])]
Q.append(mcfig(T, 3,
    r'一個球被豎直向上拋出，球在運動時受空氣阻力。下列哪一個隔離體圖正確顯示球在最高點時作用於它的力？（$F$ 表示一個向上的力）' + LEG,
    r'A ball is thrown vertically upwards; air resistance acts on it while it moves. Which free-body diagram correctly shows the forces acting on the ball at its highest point? ($F$ denotes an upward force.) ' + LEGE,
    c, w,
    lambda a, wl: r'在最高點球瞬時靜止，相對空氣沒有運動，所以沒有空氣阻力；手的推力在離手後已不存在。球只受重量 $W$。答案 %s。%s 和 %s 都多了空氣阻力（在最高點速率為零）；%s 多了一個向上的力，誤以為球「被拋上去的力」仍然存在。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'At the highest point the ball is momentarily at rest and not moving relative to the air, so there is no air resistance; the push of the hand no longer acts after release. Only the weight $W$ acts. Answer %s. %s and %s add air resistance (the speed is zero at the top); %s adds an upward force, wrongly thinking the "force of the throw" is still there.' % (a, wl[0], wl[1], wl[2])))

# F4 中：上拋球正在上升
c = _p([('d', 0.9, '$W$', -0.18), ('d', 0.5, '$D$', 0.18)])
w = [_p([('u', 0.5, '$D$'), ('d', 0.9, '$W$')]), _p([('u', 0.9, '$F$'), ('d', 0.9, '$W$')]),
     _p([('u', 0.9, '$F$'), ('d', 0.9, '$W$', -0.18), ('d', 0.5, '$D$', 0.18)])]
Q.append(mcfig(T, 2,
    r'一個羽毛球被豎直向上擊出，正在上升。下列哪一個隔離體圖正確顯示此時作用於羽毛球的力？（$F$ 表示一個向上的力）' + LEG,
    r'A shuttlecock is hit vertically upwards and is now rising. Which free-body diagram correctly shows the forces acting on the shuttlecock at this moment? ($F$ denotes an upward force.) ' + LEGE,
    c, w,
    lambda a, wl: r'羽毛球離開球拍後只受重量 $W$（向下）及空氣阻力 $D$。它向上運動，空氣阻力與運動方向相反，向下。答案 %s。%s 的空氣阻力方向錯；%s 和 %s 多了向上的力，離開球拍後已沒有向上的推力，羽毛球向上運動是因為它原本已有向上的速度（慣性）。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'After leaving the racket the shuttlecock has only its weight $W$ (down) and air resistance $D$. It moves upwards, so the air resistance, opposing the motion, is downwards. Answer %s. %s has the air resistance in the wrong direction; %s and %s add an upward force, but there is no upward push after it leaves the racket: it moves up because it already has an upward velocity (inertia).' % (a, wl[0], wl[1], wl[2])))

# F5 易：羽毛球以終端速度下降
c = _p([('u', 0.8, '$D$'), ('d', 0.8, '$W$')])
w = [_p([('u', 1.1, '$D$'), ('d', 0.6, '$W$')]), _p([('d', 0.8, '$W$')]), _p([('u', 0.45, '$D$'), ('d', 1.0, '$W$')])]
Q.append(mcfig(T, 1,
    r'一個羽毛球以終端速度豎直下降。下列哪一個隔離體圖最能表示作用於羽毛球的力？（箭咀長度代表力的大小）' + LEG,
    r'A shuttlecock falls vertically at terminal velocity. Which free-body diagram best shows the forces acting on it? (Arrow lengths represent the sizes of the forces.) ' + LEGE,
    c, w,
    lambda a, wl: r'以終端速度下降即勻速運動，合力為零，所以向上的空氣阻力等於重量，兩個箭咀長度相同。答案 %s。%s 的 $D>W$，羽毛球會減速；%s 漏了空氣阻力；%s 的 $D<W$，羽毛球仍在加速。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'Falling at terminal velocity means constant velocity, so the net force is zero: the upward air resistance equals the weight and the two arrows are equal in length. Answer %s. %s has $D>W$, so it would slow down; %s misses the air resistance; %s has $D<W$, so it would still be speeding up.' % (a, wl[0], wl[1], wl[2])))


# F6 中：貨車剎車時車上的箱子
c = _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$f$')])
w = [_p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$f$')]), _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$f$'), ('r', 0.8, '$F$')])]
Q.append(mcfig(T, 2,
    r'一個箱子放在貨車粗糙的水平載貨台上。貨車在水平路面上向右行駛，司機剎車使貨車減速，箱子沒有相對載貨台滑動。下列哪一個隔離體圖正確顯示此時作用於箱子的力？（$F$ 表示一個向右的力）' + LEG,
    r'A box rests on the rough horizontal loading platform of a lorry. The lorry moves to the right on a level road, and the driver brakes so that the lorry slows down. The box does not slide relative to the platform. Which free-body diagram correctly shows the forces acting on the box at this moment? ($F$ denotes a force to the right.) ' + LEGE,
    c, w,
    lambda a, wl: r'箱子與貨車一起向右減速，加速度向左，所以箱子所受的合力向左。水平方向只有載貨台對箱子的摩擦力，因此摩擦力向左（若沒有它，箱子會因慣性向前滑）。答案 %s。%s 的摩擦力方向錯；%s 漏了摩擦力，箱子不能與貨車一起減速；%s 多了一個「向前的力」，沒有物體對箱子施這個力。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'The box slows down with the lorry, so its acceleration, and hence the net force on it, is to the left. The only horizontal force is the friction from the platform, so friction is to the left (without it the box would slide forwards because of its inertia). Answer %s. %s has friction in the wrong direction; %s misses friction, so the box could not slow down with the lorry; %s adds a "forward force" that nothing exerts on the box.' % (a, wl[0], wl[1], wl[2])))


# F7 難：A 疊在 B 上，F 拉 B，一起加速
def f7scene(L):
    t = {'zh': '光滑水平面', 'en': 'smooth horizontal surface'}[L]
    b = r'\begin{scope}[shift={(3.4,3.3)}]' + ground(-0.4, 4.4)
    b += box(0.6, 0, 3.0, 0.7, 'B') + box(1.2, 0.7, 2.4, 1.3, 'A', 'gray!35')
    b += arr(3.0, 0.35, 1.1, 0, '$F$', 'above', mid=True)
    b += r'\node[below,font=\footnotesize] at (2.0,-0.25) {%s};' % t
    return b + r'\end{scope}'


c = _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$f$')])
w = [_p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$f$')]), _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$F$', 0.22), ('r', 0.6, '$f$', -0.22)], h=0.85)]
q = mcfig(T, 3,
    r'木塊 A 放在木塊 B 上，B 放在光滑的水平面上，A 與 B 之間的表面是粗糙的。一個水平力 $F$ 向右拉 B，A 和 B 一起向右加速，A 沒有相對 B 滑動，如下圖上方所示。下列哪一個隔離體圖（下圖 A–D）正確顯示作用於木塊 A 的力？' + LEG,
    r'Block A is placed on block B, which rests on a smooth horizontal surface; the surface between A and B is rough. A horizontal force $F$ pulls B to the right, and A and B accelerate to the right together without A slipping on B, as shown in the upper part of the figure. Which free-body diagram (A–D in the figure) correctly shows the forces acting on block A? ' + LEGE,
    c, w,
    lambda a, wl: r'A 向右加速，所受的合力向右。$F$ 作用於 B，不作用於 A；A 在水平方向只受 B 對它的摩擦力，所以摩擦力向右（B 被拉向右，A 有相對 B 向左滑的趨勢）。答案 %s。%s 的摩擦力方向錯，A 會向左加速；%s 漏了摩擦力，A 不能加速；%s 把作用於 B 的 $F$ 畫在 A 上。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'A accelerates to the right, so the net force on it is to the right. $F$ acts on B, not on A; the only horizontal force on A is the friction from B, so it is to the right (B is pulled right and A tends to slip to the left relative to B). Answer %s. %s has friction in the wrong direction, so A would accelerate to the left; %s misses friction, so A could not accelerate; %s puts the force $F$, which acts on B, on A.' % (a, wl[0], wl[1], wl[2]))
fg = q.pop('fig')
q['fig_zh'] = fg.replace(END, f7scene('zh') + END)
q['fig_en'] = fg.replace(END, f7scene('en') + END)
Q.append(q)

# F8 易：雪橇的隔離體圖不應有的力
Q.append(mc(T, 1,
    r'一名小孩用一條水平的繩拉着一架雪橇，雪橇在水平雪地上滑行。下列哪一個力不應出現在雪橇的隔離體圖中？',
    r'A child pulls a sledge with a horizontal rope, and the sledge slides on level snow. Which of the following forces should NOT appear in the free-body diagram of the sledge?',
    ('雪橇對雪地向下的壓力', 'the downward push of the sledge on the snow'),
    [('雪地對雪橇的摩擦力', 'the friction of the snow on the sledge'), ('繩對雪橇的拉力', 'the pull of the rope on the sledge'),
     ('地球對雪橇的引力', 'the gravitational pull of the Earth on the sledge')],
    r'隔離體圖只畫作用在雪橇上的力。「雪橇對雪地的壓力」是雪橇施於雪地的力，作用在雪地上，不應畫出。其餘三個都是其他物體對雪橇的力。',
    r'A free-body diagram shows only the forces acting on the sledge. "The push of the sledge on the snow" is a force exerted by the sledge on the snow; it acts on the snow and must not be drawn. The other three are forces exerted on the sledge by other objects.'))


# F9 易：由隔離體圖求加速度（膠箱）
P9, f9 = 26.0, 8.0


def f9fig():
    b = PIC + fbd([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 1.2, '%s N' % sf(P9, 2)), ('l', 0.45, '%s N' % sf(f9, 2))], w=0.9, h=0.6)
    return b + END


m9 = 4.0
a9 = (P9 - f9) / m9
Q.append(mc(T, 1,
    r'一名工人用水平的繩拉動一個膠箱在粗糙水平地面上前進。下圖是膠箱（質量 %s kg）的隔離體圖：%s N 是繩向右的拉力，%s N 是地面對膠箱的摩擦力，$R$ 和 $W$ 大小相等。膠箱的加速度是多少？' % (sf(m9, 2), sf(P9, 2), sf(f9, 2)),
    r'A worker pulls a plastic box along a rough horizontal floor with a horizontal rope. The figure shows the free-body diagram of the box (mass %s kg): %s N is the pull of the rope to the right, %s N is the friction of the floor on the box, and $R$ and $W$ are equal in size. What is the acceleration of the box?' % (sf(m9, 2), sf(P9, 2), sf(f9, 2)),
    (sf(a9, 2) + ' %s，向右' % A2, sf(a9, 2) + ' %s to the right' % A2),
    [(sf(P9 / m9, 2) + ' %s，向右' % A2, sf(P9 / m9, 2) + ' %s to the right' % A2), (sf((P9 + f9) / m9, 2) + ' %s，向右' % A2, sf((P9 + f9) / m9, 2) + ' %s to the right' % A2),
     (sf(f9 / m9, 2) + ' %s，向左' % A2, sf(f9 / m9, 2) + ' %s to the left' % A2)],
    r'豎直方向 $R=W$，合力 $=%s-%s=%s$ N 向右，$a=\dfrac{%s}{%s}=%s$ %s 向右。%s：漏了摩擦力；%s：把兩個力相加；%s 向左：只用了摩擦力，且方向錯。' % (sf(P9, 2), sf(f9, 2), sf(P9 - f9, 2), sf(P9 - f9, 2), sf(m9, 2), sf(a9, 2), A2, sf(P9 / m9, 2), sf((P9 + f9) / m9, 2), sf(f9 / m9, 2)),
    r'Vertically $R=W$; net force $=%s-%s=%s$ N to the right, $a=\dfrac{%s}{%s}=%s$ %s to the right. %s: friction ignored; %s: the two forces added; %s to the left: friction alone used, in the wrong direction.' % (sf(P9, 2), sf(f9, 2), sf(P9 - f9, 2), sf(P9 - f9, 2), sf(m9, 2), sf(a9, 2), A2, sf(P9 / m9, 2), sf((P9 + f9) / m9, 2), sf(f9 / m9, 2)),
    fig=f9fig()))

# F10 中：單車手停止踏單車滑行
Q.append(mc(T, 2,
    r'一名單車手在水平路面上停止踏單車，讓單車向前滑行並逐漸減速。把單車手和單車當作一個物體。下列哪一項列出作用於這個物體的所有力？',
    r'A cyclist stops pedalling on a level road and lets the bicycle coast forwards, gradually slowing down. Treat the cyclist and the bicycle as one object. Which of the following lists all the forces acting on this object?',
    ('重量、地面的正向反作用力、空氣阻力、地面的摩擦力（向後）', 'weight, normal reaction of the ground, air resistance, friction of the ground (backwards)'),
    [('重量、地面的正向反作用力、空氣阻力、向前的推動力', 'weight, normal reaction of the ground, air resistance, a forward driving force'),
     ('重量、空氣阻力、地面的摩擦力（向後）', 'weight, air resistance, friction of the ground (backwards)'),
     ('重量、地面的正向反作用力、向前的慣性力', 'weight, normal reaction of the ground, a forward force of inertia')],
    r'停止踏單車後已沒有向前的推動力；豎直方向有重量和地面的正向反作用力，水平方向只有向後的空氣阻力和摩擦力，所以單車減速。慣性是物體的性質，不是力；漏了正向反作用力的選項亦不完整。',
    r'After pedalling stops there is no forward driving force. Vertically there are the weight and the normal reaction of the ground; horizontally there are only the backward air resistance and friction, so the bicycle slows down. Inertia is a property of the object, not a force; the option missing the normal reaction is incomplete.'))

# F11 易：連降落傘以勻速下降，力的數目
Q.append(mc(T, 1,
    r'一名跳傘員連降落傘（當作一個物體）以勻速豎直下降。作用於這個物體的力共有多少個？',
    r'A skydiver together with his parachute (treated as one object) falls vertically at a constant speed. How many forces act on this object?',
    '2', ['1', '3', '4'],
    r'只有兩個力：重量（向下）和空氣阻力（向上），兩者大小相等，所以勻速下降。降落傘的繩是物體內部的部分，把兩者當作一個物體時不用畫出繩的張力。',
    r'Only two forces: the weight (down) and the air resistance (up), equal in size, so the object falls at constant speed. The cords of the parachute are inside the object; when the skydiver and parachute are treated as one object, their tension is not drawn.'))

# F13 中：停泊的汽車
Q.append(mc(T, 2,
    r'一部汽車拉上手掣，靜止停泊在水平路面上，沒有任何水平的力推或拉它。下列哪一項列出作用於汽車的所有力？',
    r'A car with its handbrake on is parked at rest on a level road. No horizontal force pushes or pulls it. Which of the following lists all the forces acting on the car?',
    ('重量及路面的正向反作用力', 'weight and the normal reaction of the road'),
    [('重量、路面的正向反作用力及向後的摩擦力', 'weight, the normal reaction of the road and a backward friction'),
     ('重量、路面的正向反作用力及手掣施加的力', 'weight, the normal reaction of the road and the force of the handbrake'),
     ('只有路面的正向反作用力', 'only the normal reaction of the road')],
    r'汽車在水平路面上靜止，沒有水平的力令它有滑動的趨勢，所以路面對汽車沒有摩擦力；只有重量和正向反作用力，兩者平衡。手掣是汽車內部的部件，它的力不是外力。',
    r'The car is at rest on a level road and no horizontal force gives it any tendency to slide, so the road exerts no friction on it; only the weight and the normal reaction act, and they balance. The handbrake is part of the car, so its force is not an external force.'))

# F14 中：雨點終端速度的隔離體圖判斷
Q.append(mc(T, 2,
    r'一名學生為一顆以終端速度豎直下降的雨點畫隔離體圖。下列哪些做法是正確的？\\(1) 畫出重量和空氣阻力，兩個箭咀長度相同。\\(2) 畫出雨點對空氣向下的推力。\\(3) 每個箭咀都由雨點出發，並標示力的名稱。',
    r'A student draws a free-body diagram for a raindrop falling vertically at terminal velocity. Which of the following are correct?\\(1) Draw the weight and the air resistance with arrows of equal length.\\(2) Draw the downward push of the raindrop on the air.\\(3) Draw every arrow starting from the raindrop and label the name of each force.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 正確：終端速度時合力為零，空氣阻力等於重量。(2) 錯：這是雨點施於空氣的力，作用於空氣，不應畫在雨點的隔離體圖上。(3) 正確：這是畫隔離體圖的基本要求。',
    r'(1) Correct: at terminal velocity the net force is zero and the air resistance equals the weight. (2) Wrong: this force is exerted by the raindrop on the air and acts on the air, so it does not belong in the raindrop’s diagram. (3) Correct: this is a basic rule for free-body diagrams.'))


# F15 易：下墜石頭的合力
def f15fig():
    return PIC + fbd([('u', 0.45, '5.0 N'), ('d', 1.1, '$W$')], w=0.8, h=0.6) + END


m15 = 2.0
F15 = m15 * g - 5.0
Q.append(mc(T, 1,
    r'一塊質量為 2.0 kg 的石頭在空氣中豎直下墜。下圖是某一刻石頭的隔離體圖，$W$ 為重量，5.0 N 為空氣阻力。此刻作用於石頭的合力是多少？' + G,
    r'A stone of mass 2.0 kg falls vertically through air. The figure shows its free-body diagram at a certain instant: $W$ is the weight and 5.0 N is the air resistance. What is the net force on the stone at this instant? ' + GE,
    (sf(F15) + ' N，向下', sf(F15) + ' N downwards'),
    [(sf(m15 * g) + ' N，向下', sf(m15 * g) + ' N downwards'), (sf(m15 * g + 5.0) + ' N，向下', sf(m15 * g + 5.0) + ' N downwards'),
     ('5.0 N，向上', '5.0 N upwards')],
    r'$W=2.0\times9.81=%s$ N；合力 $=%s-5.0=%s$ N，向下。%s N：漏了空氣阻力；%s N：把兩個力相加；5.0 N 向上：只取了空氣阻力。' % (sf(m15 * g), sf(m15 * g), sf(F15), sf(m15 * g), sf(m15 * g + 5.0)),
    r'$W=2.0\times9.81=%s$ N; net force $=%s-5.0=%s$ N downwards. %s N: air resistance ignored; %s N: the two forces added; 5.0 N upwards: air resistance alone taken.' % (sf(m15 * g), sf(m15 * g), sf(F15), sf(m15 * g), sf(m15 * g + 5.0)),
    fig=f15fig()))

# F16 中：無人機以勻速下降
m16, D16 = 1.5, 1.2
L16 = m16 * g - D16
Q.append(mc(T, 2,
    r'一部質量為 1.5 kg 的無人機以勻速豎直下降，所受的空氣阻力為 1.2 N。螺旋槳對無人機的升力是多少？' + G,
    r'A drone of mass 1.5 kg descends vertically at a constant speed. The air resistance on it is 1.2 N. What is the lift of the propellers on the drone? ' + GE,
    sf(L16) + ' N', [sf(m16 * g + D16) + ' N', sf(m16 * g) + ' N', '1.2 N'],
    r'向下運動，空氣阻力向上。勻速，合力為零：$L+1.2=1.5\times9.81$，$L=%s$ N。%s N：把空氣阻力當作向下（上升時的情況）；%s N：漏了空氣阻力；1.2 N：只取了空氣阻力。' % (sf(L16), sf(m16 * g + D16), sf(m16 * g)),
    r'It moves down, so the air resistance is upwards. Constant velocity, so the net force is zero: $L+1.2=1.5\times9.81$, $L=%s$ N. %s N: air resistance taken as downwards (the case when rising); %s N: air resistance ignored; 1.2 N: air resistance alone.' % (sf(L16), sf(m16 * g + D16), sf(m16 * g))))


# F17 中：學生畫的汽車隔離體圖
def f17fig():
    b = PIC + fbd([('u', 0.8, '$R$', -0.2), ('d', 0.8, '$W$', -0.2), ('d', 0.8, '$P$', 0.25), ('r', 1.0, '$F$'), ('l', 1.0, '$D$')], w=1.0, h=0.6)
    return b + END


Q.append(mc(T, 2,
    r'一部汽車在水平路面上以勻速向右行駛。一名學生畫了下圖作為汽車的隔離體圖：$W$ 是重量，$R$ 是路面的正向反作用力，$F$ 是路面對汽車的推動力，$D$ 是總阻力，$P$ 是汽車對路面的壓力。下列哪些描述是正確的？\\(1) $P$ 不應畫在這個隔離體圖上。\\(2) $F$ 和 $D$ 的箭咀長度應相同。\\(3) $R$ 應大於 $W$，汽車才能保持在路面上。',
    r'A car moves to the right at a constant velocity on a level road. A student draws the figure as its free-body diagram: $W$ is the weight, $R$ is the normal reaction of the road, $F$ is the driving force of the road on the car, $D$ is the total resistive force and $P$ is the push of the car on the road. Which of the following statements are correct?\\(1) $P$ should not be drawn in this free-body diagram.\\(2) The arrows for $F$ and $D$ should be of the same length.\\(3) $R$ should be greater than $W$ to keep the car on the road.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 正確：$P$ 是汽車施於路面的力，作用在路面上。(2) 正確：勻速時合力為零，$F=D$。(3) 錯：汽車在豎直方向沒有加速度，$R=W$。',
    r'(1) Correct: $P$ is exerted by the car on the road and acts on the road. (2) Correct: at constant velocity the net force is zero, so $F=D$. (3) Wrong: the car has no vertical acceleration, so $R=W$.',
    fig=f17fig()))

# F18 難：玩具車拉拖卡加速
c = _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 1.1, '$T$'), ('l', 0.5, '$f$')])
w = [_p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$T$'), ('l', 0.8, '$f$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.5, '$T$'), ('l', 1.1, '$f$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$T$', 0.22), ('r', 0.8, '$F$', -0.22), ('l', 0.5, '$f$')], h=0.85)]
Q.append(mcfig(T, 3,
    r'一部電動玩具車以一條水平的繩拉着一部拖卡，兩者在粗糙的水平地面上一起向右加速。下列哪一個隔離體圖最能表示作用於拖卡的力？（$T$：繩的張力；$F$：玩具車的推動力；箭咀長度代表力的大小）' + LEG,
    r'An electric toy car pulls a trailer with a horizontal string, and they accelerate to the right together on a rough horizontal floor. Which free-body diagram best shows the forces acting on the trailer? ($T$: tension in the string; $F$: driving force of the toy car; arrow lengths represent the sizes of the forces.) ' + LEGE,
    c, w,
    lambda a, wl: r'拖卡向右加速，合力向右，所以繩的張力 $T$ 大於摩擦力 $f$。玩具車的推動力 $F$ 是地面作用於玩具車的力，不作用於拖卡。答案 %s。%s 的 $T=f$，是勻速時的情況；%s 的 $T<f$，拖卡會減速；%s 把作用於玩具車的 $F$ 畫在拖卡上。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'The trailer accelerates to the right, so the net force is to the right and the tension $T$ is greater than the friction $f$. The driving force $F$ is exerted by the floor on the toy car, not on the trailer. Answer %s. %s has $T=f$, the constant-velocity case; %s has $T<f$, so the trailer would slow down; %s puts $F$, which acts on the toy car, on the trailer.' % (a, wl[0], wl[1], wl[2])))

# =====================================================================
# 圖：場景
# =====================================================================
def wheels(x1, x2, y, r=0.15):
    return r'\draw[thick,fill=white] (%.2f,%.2f) circle (%.2f) (%.2f,%.2f) circle (%.2f);' % (x1, y + r, r, x2, y + r, r)


def worker_box(L, flab='$P$', mass=None, x0=0.0):
    """一名工人向右推地上的箱子。"""
    b = PIC + ground(-1.2, 4.6)
    b += stick(-0.3, 0.0, 1.6)
    b += r'\draw[thick] (-0.3,1.17) -- (0.9,1.0);'
    b += box(0.9, 0, 2.5, 1.2, mass)
    b += arr(0.0, 1.55, 0.85, 0, flab, 'above', thick='thick')
    return b + END


def lorry(L, lab=None):
    t = {'zh': ('載貨台', '運動方向'), 'en': ('loading platform', 'direction of motion')}[L]
    b = PIC + r'\draw[thick] (-0.5,0) -- (7.2,0);'
    b += r'\draw[thick,fill=gray!10] (0,0.35) rectangle (4.6,0.75);'
    b += r'\draw[thick,fill=gray!25] (4.6,0.35) -- (4.6,2.0) -- (5.7,2.0) -- (6.3,1.2) -- (6.3,0.35) -- cycle;'
    b += r'\draw[thick,fill=white] (5.0,1.25) rectangle (5.75,1.8);'
    b += wheels(1.0, 5.4, 0.0, 0.2) + r'\draw[thick,fill=white] (3.2,0.2) circle (0.2);'
    b += box(1.6, 0.75, 2.8, 1.65, lab)
    b += r'\node[below,font=\footnotesize] at (0.8,0.3) {}; \draw (0.4,0.55) -- (-0.2,1.3) node[above,font=\footnotesize] {%s};' % t[0]
    b += r'\draw[->,thick] (5.0,2.5) -- (6.4,2.5) node[midway,above,font=\footnotesize] {%s};' % t[1]
    return b + END


def runway(L):
    t = {'zh': ('打點計時器', '紙帶', '小車', '跑道', '木塊'), 'en': ('ticker-tape timer', 'ticker tape', 'trolley', 'runway', 'wooden block')}[L]
    ang = math.atan2(0.55, 7.0)
    b = PIC + ground(-0.3, 7.6)
    b += r'\draw[thick] (0,0.55) -- (7.0,0) -- (7.0,0.12) -- (0,0.67) -- cycle;'
    b += r'\draw[thick,fill=gray!30] (-0.1,0) rectangle (0.5,0.55);'
    b += r'\node[below,font=\footnotesize] at (0.2,-0.2) {%s};' % t[4]
    b += r'\begin{scope}[shift={(0.3,0.66)},rotate=%.3f]\draw[thick,fill=white] (0,0) rectangle (0.7,0.45);\end{scope}' % (-math.degrees(ang))
    b += r'\node[above,font=\footnotesize] at (0.4,1.15) {%s};' % t[0]
    x = 3.6
    yb = 0.67 - 0.55 * x / 7.0
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.3f]\draw[thick,fill=gray!15] (0,0.1) rectangle (1.3,0.6);' % (x, yb, -math.degrees(ang))
    b += r'\draw[thick,fill=white] (0.25,0.08) circle (0.08) (1.05,0.08) circle (0.08);\end{scope}'
    b += r'\draw (1.0,%.3f) -- (%.3f,%.3f);' % (0.67 - 0.55 * 1.0 / 7 + 0.15, x, yb + 0.33)
    b += r'\node[above,font=\footnotesize] at (4.3,%.3f) {%s};' % (yb + 0.75, t[2])
    b += r'\draw (2.3,%.3f) -- (2.6,1.5) node[above,font=\footnotesize] {%s};' % (0.67 - 0.55 * 2.3 / 7 + 0.1, t[1])
    b += r'\draw (6.2,%.3f) -- (6.6,0.9) node[above,font=\footnotesize] {%s};' % (0.67 - 0.55 * 6.2 / 7 - 0.05, t[3])
    return b + END


def parachutist(L):
    t = {'zh': ('降落傘', '繩', '跳傘員'), 'en': ('parachute', 'cords', 'skydiver')}[L]
    b = PIC + r'\draw[thick,fill=gray!20] (-1.4,3.0) arc[start angle=180,end angle=0,radius=1.4] -- cycle;'
    b += r'\draw (-1.4,3.0) -- (-0.15,1.75) (1.4,3.0) -- (0.15,1.75) (-0.5,3.0) -- (-0.08,1.75) (0.5,3.0) -- (0.08,1.75);'
    b += stick(0, 0.2, 1.6)
    b += r'\node[right,font=\footnotesize] at (1.5,3.6) {%s};' % t[0]
    b += r'\draw (1.0,2.4) -- (1.6,2.4) node[right,font=\footnotesize] {%s};' % t[1]
    b += r'\draw (0.35,1.0) -- (1.6,1.0) node[right,font=\footnotesize] {%s};' % t[2]
    return b + END


def fancart(L):
    t = {'zh': ('風扇', '小車', '粗糙水平地面', '空氣'), 'en': ('fan', 'trolley', 'rough horizontal floor', 'air')}[L]
    b = PIC + ground(-0.5, 5.0)
    b += r'\draw[thick,fill=gray!15] (1.0,0.3) rectangle (3.4,0.9);' + wheels(1.4, 3.0, 0.0)
    b += r'\draw[thick] (1.5,0.9) -- (1.5,1.45); \draw[thick,fill=white] (1.35,1.0) rectangle (1.65,1.9);'
    b += r'\draw[thick] (1.35,1.45) -- (1.05,1.95) (1.35,1.45) -- (1.05,0.95);'
    b += r'\draw[->,thin] (0.95,1.45) -- (0.1,1.45) node[midway,above,font=\footnotesize] {%s};' % t[3]
    b += r'\node[above,font=\footnotesize] at (1.5,1.95) {%s};' % t[0]
    b += r'\node at (2.4,0.6) {%s};' % t[1]
    b += r'\node[below,font=\footnotesize] at (2.4,-0.22) {%s};' % t[2]
    return b + END


def trailer(L):
    t = {'zh': ('玩具車', '拖卡', '繩', '運動方向'), 'en': ('toy car', 'trailer', 'string', 'direction of motion')}[L]
    b = PIC + ground(-0.3, 6.6)
    b += r'\draw[thick,fill=gray!10] (0,0.3) rectangle (1.8,0.9);' + wheels(0.35, 1.45, 0.0)
    b += r'\node at (0.9,0.6) {%s};' % t[1]
    b += r'\draw[thick] (1.8,0.6) -- (3.6,0.6); \node[above,font=\footnotesize] at (2.7,0.6) {%s};' % t[2]
    b += r'\draw[thick,fill=gray!30] (3.6,0.3) rectangle (5.6,1.0);' + wheels(3.95, 5.25, 0.0)
    b += r'\node at (4.6,0.65) {%s};' % t[0]
    b += r'\draw[->,thick] (4.4,1.5) -- (5.8,1.5) node[midway,above,font=\footnotesize] {%s};' % t[3]
    return b + END


def stackAB(L, F='$F$'):
    t = {'zh': '光滑水平面', 'en': 'smooth horizontal surface'}[L]
    b = PIC + ground(-0.4, 4.6)
    b += box(0.6, 0, 3.0, 0.7, 'B') + box(1.2, 0.7, 2.4, 1.3, 'A', 'gray!35')
    b += arr(3.0, 0.35, 1.2, 0, F, 'above', mid=True)
    b += r'\node[below,font=\footnotesize] at (2.0,-0.25) {%s};' % t
    return b + END


# =====================================================================
# fric — SQ (20)
# =====================================================================
T = 'fric'

# SQ-f1 中：彈簧秤拉箱子（數據表）
rows_zh = [('彈簧秤讀數 / N', ['箱子的情況']), ('4.0', ['靜止']), ('8.0', ['靜止']), ('12.0', ['靜止']), ('15.0', ['剛開始滑動']), ('13.0', ['以勻速滑動'])]
rows_en = [('reading / N', ['state of the box']), ('4.0', ['at rest']), ('8.0', ['at rest']), ('12.0', ['at rest']), ('15.0', ['just starts to slide']), ('13.0', ['slides at constant velocity'])]
m1s, F1s = 5.0, 16.0
a1s = (F1s - 13.0) / m1s
Q.append(sq(T, 2,
    r'一名學生用一個水平的彈簧秤拉一個放在粗糙水平地面上、質量為 5.0 kg 的箱子，並慢慢增加拉力。下表記錄了彈簧秤讀數和箱子的情況。',
    r'A student pulls a box of mass 5.0 kg on a rough horizontal floor with a horizontal spring balance, slowly increasing the pull. The table records the readings of the spring balance and the state of the box.',
    [P(2, 2, r'彈簧秤讀數為 8.0 N 時，箱子所受的摩擦力是多少？解釋你的答案。', r'What is the friction on the box when the reading is 8.0 N? Explain your answer.',
       r'8.0 N（方向與拉力相反）\quad 1A\\箱子靜止，合力為零，靜摩擦力與拉力平衡。\quad 1', r'8.0 N (opposite to the pull) \quad 1A\\The box is at rest, so the net force is zero and the static friction balances the pull. \quad 1', '1A+1'),
     P(1, 1, r'箱子與地面之間的最大靜摩擦力是多少？', r'What is the maximum static friction between the box and the floor?',
       r'15.0 N \quad 1A', r'15.0 N \quad 1A', '1A'),
     P(2, 2, r'箱子以勻速滑動時，所受的摩擦力是多少？解釋你的答案。', r'What is the friction on the box when it slides at constant velocity? Explain your answer.',
       r'13.0 N \quad 1A\\勻速時合力為零，摩擦力等於拉力。\quad 1', r'13.0 N \quad 1A\\At constant velocity the net force is zero, so friction equals the pull. \quad 1', '1A+1'),
     P(2, 2, r'箱子正在滑動時，學生把拉力增至 16.0 N。求箱子的加速度。', r'While the box is sliding, the student increases the pull to 16.0 N. Find the acceleration of the box.',
       r'$a=\dfrac{16.0-13.0}{5.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a1s, 2), A2), r'$a=\dfrac{16.0-13.0}{5.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a1s, 2), A2), '1M+1A')],
    **tfig(rows_zh, rows_en, cw=4.4, hw=2.8)))

# SQ-f2 中：雪橇 v–t 圖
m2s = 12.0
a2a, a2b = 4.0 / 4.0, 4.0 / 8.0
f2s = m2s * a2b
F2s = f2s + m2s * a2a
Q.append(sq(T, 2,
    r'一名小孩用一條水平的繩拉一架質量為 12 kg 的雪橇，雪橇由靜止開始在水平雪地上前進。在 $t=4.0$ s 時小孩放開繩，雪橇滑行至停下。下圖是雪橇的速度–時間線圖。假設雪橇所受的摩擦力恆定，空氣阻力不計。',
    r'A child pulls a sledge of mass 12 kg with a horizontal rope, so that it starts from rest on level snow. At $t=4.0$ s the child lets go of the rope and the sledge slides to a stop. The figure shows the velocity–time graph of the sledge. Assume that the friction on the sledge is constant and air resistance is negligible.',
    [P(2, 2, r'求雪橇所受的摩擦力。', r'Find the friction on the sledge.',
       r'放手後減速度 $=\dfrac{4.0}{12-4.0}=0.50$ %s \quad 1M\\$f=12\times0.50=%s$ N \quad 1A' % (A2, sf(f2s, 2)),
       r'Deceleration after release $=\dfrac{4.0}{12-4.0}=0.50$ %s \quad 1M\\$f=12\times0.50=%s$ N \quad 1A' % (A2, sf(f2s, 2)), '1M+1A'),
     P(2, 2, r'求繩的拉力。', r'Find the pull of the rope.',
       r'首 4.0 s：$a=\dfrac{4.0}{4.0}=1.0$ %s \quad 1M\\$T-%s=12\times1.0\Rightarrow T=%s$ N \quad 1A' % (A2, sf(f2s, 2), sf(F2s, 2)),
       r'First 4.0 s: $a=\dfrac{4.0}{4.0}=1.0$ %s \quad 1M\\$T-%s=12\times1.0\Rightarrow T=%s$ N \quad 1A' % (A2, sf(f2s, 2), sf(F2s, 2)), '1M+1A'),
     P(2, 2, r'求雪橇由開始至停下所走的總距離。', r'Find the total distance travelled by the sledge from the start until it stops.',
       r'距離 = 線下面積 $=\dfrac{1}{2}\times12\times4.0$ \quad 1M\\$=24$ m \quad 1A', r'Distance = area under the graph $=\dfrac{1}{2}\times12\times4.0$ \quad 1M\\$=24$ m \quad 1A', '1M+1A')],
    fig=graph(14, 1, 5, 0.5, TS, VT, [[(0, 0), (4, 4), (12, 0)]], kx=2, ky=2, c=0.4)))

# SQ-f3 難：跳傘員 v–t 圖（開傘前後）
m3s = 80.0
tau3 = 50 / g
c3a = rise(50, 0, 30)
c3b = expo(6, 1.3, 30, 40, v0=c3a[-1][1])
D3 = 1500.0
a3s = (D3 - m3s * g) / m3s
Q.append(sq(T, 3,
    r'一名質量為 80 kg 的跳傘員（連裝備）由靜止從一個靜止的熱氣球豎直跳下，在 $t=30$ s 打開降落傘。下圖是他的速度–時間線圖（向下為正）。' + G,
    r'A skydiver of mass 80 kg (with equipment) jumps vertically from rest from a stationary hot-air balloon and opens his parachute at $t=30$ s. The figure shows his velocity–time graph (downwards positive). ' + GE,
    [P(2, 2, r'線圖在 $t=0$ 時的斜率約為多少？解釋為甚麼。', r'What is the approximate slope of the graph at $t=0$? Explain why.',
       r'約 9.81 %s（$=g$）\quad 1A\\$t=0$ 時速率為零，沒有空氣阻力，只受重量。\quad 1' % A2, r'About 9.81 %s ($=g$) \quad 1A\\At $t=0$ the speed is zero, so there is no air resistance and only the weight acts. \quad 1' % A2, '1A+1'),
     P(1, 1, r'求 $t=20$ s 時作用於跳傘員的空氣阻力。', r'Find the air resistance on the skydiver at $t=20$ s.',
       r'以終端速度下降，$D=W=80\times9.81=%s$ N \quad 1A' % sf(m3s * g), r'At terminal velocity, $D=W=80\times9.81=%s$ N \quad 1A' % sf(m3s * g), '1A'),
     P(3, 4, r'解釋為何跳傘員在 $t=30$ s 後速率下降，及後來為何再以勻速下降。', r'Explain why the speed of the skydiver decreases after $t=30$ s, and why he later falls at a constant speed again.',
       r'打開降落傘後，空氣阻力突然增加至大於重量，合力向上，所以減速。\quad 1\\速率減少，空氣阻力隨之減少。\quad 1\\當空氣阻力減至等於重量，合力為零，以新的（較低的）終端速度勻速下降。\quad 1',
       r'When the parachute opens, the air resistance suddenly becomes greater than the weight, so the net force is upwards and he slows down. \quad 1\\As the speed decreases, the air resistance decreases. \quad 1\\When the air resistance has fallen to equal the weight, the net force is zero and he falls at a new (lower) terminal velocity. \quad 1', '1+1+1'),
     P(2, 2, r'在打開降落傘後的某一刻，空氣阻力為 1500 N。求此刻跳傘員的加速度（寫出方向）。', r'At an instant after the parachute opens, the air resistance is 1500 N. Find the acceleration of the skydiver at this instant (state its direction).',
       r'$a=\dfrac{1500-80\times9.81}{80}$ \quad 1M\\$=%s$ %s，向上 \quad 1A' % (sf(a3s), A2), r'$a=\dfrac{1500-80\times9.81}{80}$ \quad 1M\\$=%s$ %s upwards \quad 1A' % (sf(a3s), A2), '1M+1A')],
    fig=graph(40, 2, 60, 5, TS, VT, [c3a, c3b], kx=2, ky=2, c=0.34)))

# SQ-f4 難：汽車阻力隨速率增加（數據表）
m4s, F4s = 1200.0, 2400.0
v4 = [0, 10, 20, 30, 40]
D4 = [300 + 2.0 * v * v for v in v4]
a4s = (F4s - D4[2]) / m4s
Q.append(sq(T, 3,
    r'一部質量為 1200 kg 的汽車在水平路面上由靜止開始行駛，路面對汽車的推動力保持在 2400 N。下表列出汽車在不同速率時所受的總阻力。',
    r'A car of mass 1200 kg starts from rest on a level road. The driving force of the road on the car stays at 2400 N. The table shows the total resistive force on the car at different speeds.',
    [P(2, 2, r'求汽車速率為 20 %s 時的加速度。' % MS, r'Find the acceleration of the car when its speed is 20 %s.' % MS,
       r'$a=\dfrac{2400-1100}{1200}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a4s), A2), r'$a=\dfrac{2400-1100}{1200}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a4s), A2), '1M+1A'),
     P(2, 3, r'解釋為何汽車的加速度隨速率增加而減少。', r'Explain why the acceleration of the car decreases as its speed increases.',
       r'速率增加，總阻力（空氣阻力）增加。\quad 1\\推動力不變，合力減少，由 $F=ma$，加速度減少。\quad 1', r'As the speed increases, the total resistive force (air resistance) increases. \quad 1\\The driving force is constant, so the net force decreases and, by $F=ma$, the acceleration decreases. \quad 1', '1+1'),
     P(2, 3, r'汽車的最高速率介乎表中哪兩個速率之間？解釋你的答案。', r'Between which two speeds in the table does the maximum speed of the car lie? Explain your answer.',
       r'介乎 30 %s 與 40 %s 之間 \quad 1A\\最高速率時阻力等於推動力 2400 N，而 2400 N 介乎 2100 N 與 3500 N 之間。\quad 1' % (MS, MS),
       r'Between 30 %s and 40 %s \quad 1A\\At maximum speed the resistance equals the driving force of 2400 N, which lies between 2100 N and 3500 N. \quad 1' % (MS, MS), '1A+1')],
    **tfig([('速率 / %s' % MS, ['%d' % v for v in v4]), ('總阻力 / N', ['%d' % d for d in D4])],
           [('speed / %s' % MS, ['%d' % v for v in v4]), ('total resistance / N', ['%d' % d for d in D4])], cw=1.2, hw=3.4)))

# SQ-f5 中：油中鋼珠（數據表）
t5 = [0.40, 0.28, 0.25, 0.25, 0.25]
v5 = 0.050 / 0.25
Q.append(sq(T, 2,
    r'一名學生把一粒鋼珠放進一枝盛滿甘油的長量筒，鋼珠由液面由靜止下沉。量筒上每隔 5.0 cm 有一個記號，學生用秒錶量度鋼珠經過相鄰兩個記號所需的時間，結果如下表。',
    r'A student releases a steel ball from rest at the surface of glycerine in a tall measuring cylinder. Marks are made on the cylinder every 5.0 cm, and the student uses a stopwatch to measure the time taken by the ball to travel between neighbouring marks. The results are shown in the table.',
    [P(2, 2, r'根據表中數據，描述鋼珠的運動。', r'Using the data, describe the motion of the ball.',
       r'首兩段時間減少，鋼珠在加速。\quad 1\\由第 3 段起時間不變，鋼珠以勻速（終端速度）下沉。\quad 1', r'The times for the first two intervals decrease, so the ball is speeding up. \quad 1\\From interval 3 on the time is constant, so the ball sinks at a constant (terminal) velocity. \quad 1', '1+1'),
     P(2, 2, r'求鋼珠的終端速度。', r'Find the terminal velocity of the ball.',
       r'$v=\dfrac{0.050}{0.25}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v5), MS), r'$v=\dfrac{0.050}{0.25}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v5), MS), '1M+1A'),
     P(2, 3, r'以作用於鋼珠的力，解釋為何鋼珠的速率最終保持不變。', r'In terms of the forces acting on the ball, explain why its speed finally becomes constant.',
       r'甘油對鋼珠的阻力隨速率增加。\quad 1\\當阻力增至與（向下的）重量平衡，合力為零，鋼珠以勻速下沉。\quad 1', r'The resistive force of the glycerine on the ball increases with speed. \quad 1\\When it has increased to balance the (downward) weight, the net force is zero and the ball sinks at constant velocity. \quad 1', '1+1')],
    **tfig([('區段', ['1', '2', '3', '4', '5']), ('時間 / s', ['%.2f' % x for x in t5])],
           [('interval', ['1', '2', '3', '4', '5']), ('time / s', ['%.2f' % x for x in t5])], cw=1.1, hw=2.0)))

# SQ-f6 難：紙杯模（數據表）
n6 = [1, 2, 3, 4]
t6 = [1.00, 0.71, 0.58, 0.50]
v6 = [1.00 / t for t in t6]
r6 = [v * v / n for v, n in zip(v6, n6)]
Q.append(sq(T, 3,
    r'一名學生把 $n$ 個相同的紙杯模疊在一起，由離地 2.0 m 處由靜止釋放。紙杯模很快便達到終端速度。學生量度紙杯模落下最後 1.00 m 所需的時間 $t$，結果如下表。紙杯模的形狀不變，只有重量隨 $n$ 改變。',
    r'A student stacks $n$ identical paper cake cases together and releases them from rest 2.0 m above the floor. The cases reach terminal velocity very quickly. The student measures the time $t$ for the cases to fall the last 1.00 m. The results are shown in the table. The shape of the stack is unchanged; only its weight changes with $n$.',
    [P(1, 2, r'為何學生只量度最後 1.00 m 所需的時間？', r'Why does the student time only the last 1.00 m of the fall?',
       r'確保紙杯模已達到終端速度（以勻速下墜），才可用 $v=\dfrac{距離}{時間}$。\quad 1', r'To make sure the cases have reached terminal velocity (falling at constant speed), so that $v=\dfrac{\text{distance}}{\text{time}}$ can be used. \quad 1', '1'),
     P(2, 2, r'求 $n=1$、2、3、4 時的終端速度 $v$。', r'Find the terminal velocity $v$ for $n=1$, 2, 3 and 4.',
       r'$v=\dfrac{1.00}{t}$ \quad 1M\\%s %s \quad 1A' % ('、'.join(sf(v) for v in v6), MS), r'$v=\dfrac{1.00}{t}$ \quad 1M\\%s %s \quad 1A' % (', '.join(sf(v) for v in v6), MS), '1M+1A'),
     P(2, 3, r'以計算說明 $v^2$ 與 $n$ 成正比。', r'Show by calculation that $v^2$ is directly proportional to $n$.',
       r'$\dfrac{v^2}{n}$ 分別為 %s \quad 1M\\比值大致不變，所以 $v^2\propto n$。\quad 1A' % '、'.join(sf(x) for x in r6), r'$\dfrac{v^2}{n}$ $=$ %s respectively \quad 1M\\The ratio is roughly constant, so $v^2\propto n$. \quad 1A' % ', '.join(sf(x) for x in r6), '1M+1A'),
     P(2, 3, r'由此推斷紙杯模所受的空氣阻力與速率的關係。解釋你的推論。', r'Hence deduce how the air resistance on the cases depends on their speed. Explain your deduction.',
       r'終端速度時空氣阻力等於重量，而重量 $\propto n$，所以終端速度時的空氣阻力 $\propto n$。\quad 1\\又 $v^2\propto n$，所以空氣阻力 $\propto v^2$。\quad 1', r'At terminal velocity the air resistance equals the weight, which is proportional to $n$, so the air resistance at terminal velocity $\propto n$. \quad 1\\Since $v^2\propto n$, the air resistance $\propto v^2$. \quad 1', '1+1')],
    **tfig([('$n$', ['%d' % n for n in n6]), ('$t$ / s', ['%.2f' % t for t in t6])],
           [('$n$', ['%d' % n for n in n6]), ('$t$ / s', ['%.2f' % t for t in t6])], cw=1.2, hw=1.6)))

# SQ-f7 中：貨車剎車
m7s, u7s, f7s = 8000.0, 20.0, 32000.0
a7s = f7s / m7s
s7s = u7s ** 2 / (2 * a7s)
s7w = u7s ** 2 / (2 * a7s / 2)
Q.append(sq(T, 2,
    r'一部質量為 8000 kg 的貨車以 20 %s 在水平路面上行駛。司機剎車，路面對貨車的摩擦力恆為 $3.2\times10^{4}$ N（其他阻力不計）。' % MS,
    r'A lorry of mass 8000 kg travels at 20 %s on a level road. The driver brakes, and the friction of the road on the lorry is constant at $3.2\times10^{4}$ N (neglect other resistive forces).' % MS,
    [P(2, 2, r'求貨車的減速度。', r'Find the deceleration of the lorry.',
       r'$a=\dfrac{3.2\times10^{4}}{8000}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a7s, 2), A2), r'$a=\dfrac{3.2\times10^{4}}{8000}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a7s, 2), A2), '1M+1A'),
     P(2, 2, r'求貨車剎車後走了多遠才停下。', r'Find the distance travelled by the lorry after braking until it stops.',
       r'$0=20^2-2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(a7s, 2), sf(s7s, 2)), r'$0=20^2-2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(a7s, 2), sf(s7s, 2)), '1M+1A'),
     P(2, 3, r'在濕滑的路面上，摩擦力只有原來的一半。若貨車同樣以 20 %s 剎車，停下所需的距離是多少？' % MS, r'On a wet road the friction is only half of the original. If the lorry brakes from 20 %s again, what is the stopping distance?' % MS,
       r'減速度 $=%s$ %s \quad 1M\\$s=\dfrac{20^2}{2(%s)}=%s$ m（是原來的 2 倍）\quad 1A' % (sf(a7s / 2, 2), A2, sf(a7s / 2, 2), sf(s7w, 3)),
       r'Deceleration $=%s$ %s \quad 1M\\$s=\dfrac{20^2}{2(%s)}=%s$ m (twice the original) \quad 1A' % (sf(a7s / 2, 2), A2, sf(a7s / 2, 2), sf(s7w, 3)), '1M+1A')]))

# SQ-f8 易：在冰上步行
Q.append(sq(T, 1,
    r'一個人在水平地面上向前步行。',
    r'A person walks forwards on level ground.',
    [P(1, 1, r'寫出地面對他後腳鞋底的摩擦力的方向。', r'State the direction of the friction of the ground on the sole of his back foot.',
       r'向前 \quad 1A', r'Forwards \quad 1A', '1A'),
     P(2, 3, r'解釋為何在光滑的冰面上很難向前步行。', r'Explain why it is difficult to walk forwards on smooth ice.',
       r'步行要靠地面對鞋底向前的摩擦力推人前進。\quad 1\\冰面與鞋底之間的摩擦力很小，腳向後蹬時會滑開，得不到足夠的向前力。\quad 1', r'Walking relies on the forward friction of the ground on the sole to push the person forwards. \quad 1\\The friction between ice and the sole is very small, so the foot slips when pushing backwards and there is not enough forward force. \quad 1', '1+1'),
     P(2, 2, r'提出一個令人在結冰的路上較容易步行的方法，並解釋。', r'Suggest one way to make walking on an icy path easier, and explain.',
       r'例如在路面撒沙／穿有深坑紋或釘的鞋 \quad 1\\令表面較粗糙，增加鞋底與路面之間的摩擦力。\quad 1', r'e.g. spreading sand on the path / wearing shoes with deep treads or spikes \quad 1\\This makes the surface rougher and increases the friction between the sole and the path. \quad 1', '1+1')]))

# SQ-f9 中：補償摩擦力的跑道
a9s = 0.50 / 1.0
Q.append(sq(T, 2,
    r'一名學生用下圖的裝置研究小車的加速度與合力的關係。他先把跑道的一端墊高，以補償作用於小車的摩擦力。',
    r'A student uses the set-up shown to study how the acceleration of a trolley depends on the net force. He first raises one end of the runway to compensate for the friction acting on the trolley.',
    [P(2, 3, r'描述怎樣調校跑道，使摩擦力得到補償。', r'Describe how the runway should be adjusted so that friction is compensated.',
       r'慢慢墊高（或降低）跑道的一端，每次把小車輕輕推一下。\quad 1\\直至紙帶上的點距離均等，即小車以勻速下行。\quad 1', r'Raise (or lower) one end of the runway gradually, giving the trolley a gentle push each time. \quad 1\\Until the dots on the ticker tape are evenly spaced, i.e. the trolley moves down at constant velocity. \quad 1', '1+1'),
     P(1, 2, r'為何要補償摩擦力？', r'Why should friction be compensated?',
       r'使施於小車的拉力等於小車所受的合力。\quad 1', r'So that the applied pull on the trolley equals the net force on it. \quad 1', '1'),
     P(2, 2, r'補償摩擦力後，學生以 0.50 N 的水平拉力沿跑道拉一部 1.0 kg 的小車。小車的加速度應是多少？', r'After friction is compensated, the student pulls a 1.0 kg trolley along the runway with a force of 0.50 N. What should the acceleration of the trolley be?',
       r'合力 $=0.50$ N \quad 1M\\$a=\dfrac{0.50}{1.0}=%s$ %s \quad 1A' % (sf(a9s, 2), A2), r'Net force $=0.50$ N \quad 1M\\$a=\dfrac{0.50}{1.0}=%s$ %s \quad 1A' % (sf(a9s, 2), A2), '1M+1A'),
     P(1, 2, r'若跑道墊得太高，量得的加速度會比 (c) 的答案大還是小？', r'If the runway is raised too high, will the measured acceleration be larger or smaller than the answer in (c)?',
       r'較大（跑道太斜，小車的合力大於拉力）\quad 1', r'Larger (the runway is too steep, so the net force on the trolley exceeds the pull) \quad 1', '1')],
    **figs(runway)))

# SQ-f10 難：冰雹 D = kv^2
m10s, k10 = 0.0040, 4.0e-5
W10 = m10s * g
vT10 = math.sqrt(W10 / k10)
D10b = k10 * 20 ** 2
a10s = (W10 - D10b) / m10s
Q.append(sq(T, 3,
    r'一粒質量為 4.0 g 的冰雹由靜止從雲中豎直落下。冰雹所受的空氣阻力 $D$（以 N 計）與速率 $v$（以 %s 計）的關係為 $D=4.0\times10^{-5}v^2$。' % MS + G,
    r'A hailstone of mass 4.0 g falls vertically from rest from a cloud. The air resistance $D$ (in N) on it is related to its speed $v$ (in %s) by $D=4.0\times10^{-5}v^2$. ' % MS + GE,
    [P(1, 1, r'冰雹以終端速度下降時，所受的空氣阻力是多少？', r'What is the air resistance on the hailstone when it falls at terminal velocity?',
       r'$D=W=0.0040\times9.81=%s$ N \quad 1A' % sf(W10), r'$D=W=0.0040\times9.81=%s$ N \quad 1A' % sf(W10), '1A'),
     P(2, 2, r'求冰雹的終端速度。', r'Find the terminal velocity of the hailstone.',
       r'$4.0\times10^{-5}v_T^2=%s$ \quad 1M\\$v_T=%s$ %s \quad 1A' % (sf(W10), sf(vT10), MS), r'$4.0\times10^{-5}v_T^2=%s$ \quad 1M\\$v_T=%s$ %s \quad 1A' % (sf(W10), sf(vT10), MS), '1M+1A'),
     P(2, 3, r'求冰雹速率為 20 %s 時的加速度。' % MS, r'Find the acceleration of the hailstone when its speed is 20 %s.' % MS,
       r'$D=4.0\times10^{-5}\times20^2=%s$ N \quad 1M\\$a=\dfrac{%s-%s}{0.0040}=%s$ %s \quad 1A' % (sf(D10b, 2), sf(W10), sf(D10b, 2), sf(a10s), A2),
       r'$D=4.0\times10^{-5}\times20^2=%s$ N \quad 1M\\$a=\dfrac{%s-%s}{0.0040}=%s$ %s \quad 1A' % (sf(D10b, 2), sf(W10), sf(D10b, 2), sf(a10s), A2), '1M+1A')]))

# SQ-f11 易：玩具降落傘 v–t 圖
m11s = 0.050
c11 = rise(2.5, 0, 2.0)
Q.append(sq(T, 1,
    r'一個質量為 0.050 kg 的玩具降落傘由靜止豎直落下。下圖是它的速度–時間線圖（向下為正）。' + G,
    r'A toy parachute of mass 0.050 kg falls vertically from rest. The figure shows its velocity–time graph (downwards positive). ' + GE,
    [P(1, 1, r'寫出玩具降落傘的終端速度。', r'State the terminal velocity of the toy parachute.',
       r'2.5 %s \quad 1A' % MS, r'2.5 %s \quad 1A' % MS, '1A'),
     P(2, 2, r'求玩具降落傘以終端速度下降時所受的空氣阻力。', r'Find the air resistance on the toy parachute when it falls at terminal velocity.',
       r'合力為零，$D=W$ \quad 1M\\$=0.050\times9.81=%s$ N \quad 1A' % sf(m11s * g), r'Net force is zero, $D=W$ \quad 1M\\$=0.050\times9.81=%s$ N \quad 1A' % sf(m11s * g), '1M+1A'),
     P(1, 2, r'描述玩具降落傘由 $t=0$ 至 $t=1.0$ s 期間的加速度怎樣改變。', r'Describe how the acceleration of the toy parachute changes from $t=0$ to $t=1.0$ s.',
       r'加速度逐漸減少至零（線的斜率愈來愈小）。\quad 1', r'The acceleration decreases gradually to zero (the slope becomes smaller and smaller). \quad 1', '1')],
    fig=graph(2.0, 0.1, 3.0, 0.25, TS, VT, [c11], kx=2, ky=2, c=0.36, ytl=lambda v: '%.1f' % v, xtl=lambda v: '%.1f' % v)))

# SQ-f12 中：單車手停止踏單車（切線）
m12s = 75.0


def _coast(v0=10.0, T_=30.0, n=600):
    pts, v, dt = [(0, v0)], v0, T_ / n
    for i in range(n):
        v -= (5 + 0.25 * v * v) / m12s * dt
        if (i + 1) % 20 == 0:
            pts.append(((i + 1) * dt, v))
    return pts


c12 = _coast()
D12 = 5 + 0.25 * 10 ** 2
a12s = 10 / 25
q = sq(T, 2,
    r'一名單車手在水平路面上以 10 %s 的勻速踏單車，然後在 $t=0$ 停止踏單車，讓單車滑行。單車手連單車的總質量為 75 kg。下圖是 $t=0$ 後的速度–時間線圖，虛線是線圖在 $t=0$ 時的切線，它通過 $(0,\ 10)$ 和 $(25,\ 0)$。' % MS,
    r'A cyclist rides at a constant speed of 10 %s on a level road and stops pedalling at $t=0$, letting the bicycle coast. The total mass of the cyclist and the bicycle is 75 kg. The figure shows the velocity–time graph after $t=0$; the dashed line is the tangent to the graph at $t=0$, passing through $(0,\ 10)$ and $(25,\ 0)$.' % MS,
    [P(2, 3, r'解釋為何線圖的斜率愈來愈平。', r'Explain why the graph becomes less and less steep.',
       r'單車減速，空氣阻力隨速率減少而減少。\quad 1\\作用於單車的合力（總阻力）減少，所以減速度減少。\quad 1', r'As the bicycle slows down, the air resistance decreases with speed. \quad 1\\The net force (total resistance) on it decreases, so the deceleration decreases. \quad 1', '1+1'),
     P(2, 2, r'求 $t=0$ 時作用於單車手連單車的總阻力。', r'Find the total resistive force on the cyclist and the bicycle at $t=0$.',
       r'減速度 $=\dfrac{10}{25}=%s$ %s \quad 1M\\$D=75\times%s=%s$ N \quad 1A' % (sf(a12s, 2), A2, sf(a12s, 2), sf(D12, 2)), r'Deceleration $=\dfrac{10}{25}=%s$ %s \quad 1M\\$D=75\times%s=%s$ N \quad 1A' % (sf(a12s, 2), A2, sf(a12s, 2), sf(D12, 2)), '1M+1A'),
     P(2, 2, r'單車手停止踏單車之前，地面對單車的推動力是多少？解釋你的答案。', r'Before the cyclist stopped pedalling, what was the driving force of the ground on the bicycle? Explain your answer.',
       r'%s N \quad 1A\\之前以 10 %s 勻速行駛，合力為零，推動力等於該速率下的總阻力。\quad 1' % (sf(D12, 2), MS), r'%s N \quad 1A\\He was moving at a constant 10 %s, so the net force was zero and the driving force equalled the total resistance at that speed. \quad 1' % (sf(D12, 2), MS), '1A+1')])
g12 = graph(30, 2, 12, 1, TS, VT, [c12], kx=2, ky=2, c=0.36)
g12 = g12.replace(END, r'\draw[dashed,thick] (0,%.3f) -- (%.3f,0);' % (10 / 1 * 0.36, 25 / 2 * 0.36) + END)
q['fig'] = g12
Q.append(q)

# SQ-f13 中：兩本書
m13s, f13s = 1.2, 4.8
a13s = (12 - 2 * f13s) / (2 * m13s)
Q.append(sq(T, 2,
    r'一名學生以 4.8 N 的水平力推一本質量為 1.2 kg 的書，書在水平桌面上以勻速滑行。已知書與桌面之間的摩擦力與桌面對書的正向反作用力成正比。',
    r'A student pushes a book of mass 1.2 kg with a horizontal force of 4.8 N, and the book slides at a constant velocity on a horizontal desk. The friction between the book and the desk is directly proportional to the normal reaction of the desk on the book.',
    [P(1, 1, r'書所受的摩擦力是多少？', r'What is the friction on the book?',
       r'4.8 N \quad 1A', r'4.8 N \quad 1A', '1A'),
     P(2, 2, r'把一本相同的書疊在上面，兩本書一起滑行。要令它們以勻速滑行，推力應是多少？', r'An identical book is placed on top and the two books slide together. What push is needed to keep them sliding at a constant velocity?',
       r'正向反作用力加倍，摩擦力 $=2\times4.8=%s$ N \quad 1M\\推力 $=%s$ N \quad 1A' % (sf(2 * f13s, 2), sf(2 * f13s, 2)), r'The normal reaction doubles, so friction $=2\times4.8=%s$ N \quad 1M\\Push $=%s$ N \quad 1A' % (sf(2 * f13s, 2), sf(2 * f13s, 2)), '1M+1A'),
     P(2, 2, r'若學生以 12 N 的水平力推這兩本書，求它們的加速度。', r'If the student pushes the two books with a horizontal force of 12 N, find their acceleration.',
       r'$a=\dfrac{12-%s}{2.4}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(2 * f13s, 2), sf(a13s, 2), A2), r'$a=\dfrac{12-%s}{2.4}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(2 * f13s, 2), sf(a13s, 2), A2), '1M+1A')]))

# SQ-f14 難：最大靜摩擦力與動摩擦力
m14s = 50.0
a14s = (130 - 100) / m14s
Q.append(sq(T, 3,
    r'一個質量為 50 kg 的木箱放在粗糙的水平地面上，一名工人用水平力 $P$ 向右推木箱，如下圖所示。木箱與地面之間的最大靜摩擦力為 120 N，木箱滑動時的摩擦力為 100 N。',
    r'A crate of mass 50 kg rests on a rough horizontal floor. A worker pushes it to the right with a horizontal force $P$, as shown. The maximum static friction between the crate and the floor is 120 N, and the friction when the crate slides is 100 N.',
    [P(1, 1, r'$P=80$ N 時木箱保持靜止。木箱所受的摩擦力是多少？', r'When $P=80$ N the crate stays at rest. What is the friction on the crate?',
       r'80 N（向左）\quad 1A', r'80 N (to the left) \quad 1A', '1A'),
     P(2, 2, r'$P$ 增至 130 N，木箱開始滑動。求木箱的加速度。', r'$P$ is increased to 130 N and the crate starts to slide. Find its acceleration.',
       r'$a=\dfrac{130-100}{50}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a14s, 2), A2), r'$a=\dfrac{130-100}{50}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a14s, 2), A2), '1M+1A'),
     P(2, 2, r'木箱滑動後，工人把 $P$ 減至 100 N。描述木箱其後的運動，並解釋。', r'After the crate is sliding, the worker reduces $P$ to 100 N. Describe the subsequent motion of the crate and explain.',
       r'以勻速（當時的速度）滑動 \quad 1\\推力等於滑動摩擦力，合力為零。\quad 1', r'It slides at a constant velocity (its velocity at that moment) \quad 1\\The push equals the sliding friction, so the net force is zero. \quad 1', '1+1'),
     P(2, 3, r'其後工人把 $P$ 再減至 90 N 並保持不變。木箱會怎樣？木箱停下後所受的摩擦力是多少？', r'The worker then reduces $P$ to 90 N and keeps it constant. What happens to the crate? What is the friction on it after it stops?',
       r'合力 $=90-100=-10$ N，木箱減速至停下 \quad 1\\停下後 90 N < 120 N，木箱保持靜止，靜摩擦力 $=90$ N \quad 1', r'Net force $=90-100=-10$ N, so the crate slows down to rest \quad 1\\After it stops, 90 N < 120 N, so it stays at rest and the static friction $=90$ N \quad 1', '1+1')],
    **figs(worker_box, '$P$', '50 kg')))

# SQ-f15 易：月球上的羽毛和鎚子
Q.append(sq(T, 1,
    r'一名太空人在月球表面（沒有空氣）把一根羽毛和一個鎚子在同一高度同時由靜止放手。',
    r'An astronaut on the surface of the Moon (where there is no air) releases a feather and a hammer from rest at the same height at the same time.',
    [P(2, 2, r'它們哪一個先着地？解釋你的答案。', r'Which one reaches the ground first? Explain your answer.',
       r'同時着地 \quad 1\\沒有空氣阻力，兩者只受重量，加速度相同（等於月球的重力加速度）。\quad 1', r'They land at the same time \quad 1\\There is no air resistance; both are acted on only by their weights and have the same acceleration (the acceleration due to gravity on the Moon). \quad 1', '1+1'),
     P(2, 3, r'在地球上做同一個實驗，羽毛會很快以一個很小的終端速度下降。以作用於羽毛的力解釋這個現象。', r'When the same experiment is done on the Earth, the feather soon falls at a very small terminal velocity. Explain this in terms of the forces acting on the feather.',
       r'羽毛很輕而面積大，空氣阻力隨速率增加，在很小的速率下已增至等於羽毛的重量。\quad 1\\此時合力為零，羽毛以勻速（終端速度）下降。\quad 1', r'The feather is very light with a large area; air resistance increases with speed and becomes equal to its weight at a very low speed. \quad 1\\The net force is then zero, so the feather falls at constant (terminal) velocity. \quad 1', '1+1')]))

# SQ-f16 中：上拋球有空氣阻力
m16s, D16s = 0.15, 0.30
au = (m16s * g + D16s) / m16s
ad = (m16s * g - D16s) / m16s
Q.append(sq(T, 2,
    r'一個質量為 0.15 kg 的球被豎直向上拋出，然後落回拋出點。球在上升途中以 8.0 %s 運動時，所受的空氣阻力為 0.30 N；球在下降途中以 8.0 %s 運動時，空氣阻力亦為 0.30 N。' % (MS, MS) + G,
    r'A ball of mass 0.15 kg is thrown vertically upwards and falls back to the point of projection. When the ball moves at 8.0 %s on its way up, the air resistance on it is 0.30 N; when it moves at 8.0 %s on its way down, the air resistance is also 0.30 N. ' % (MS, MS) + GE,
    [P(2, 2, r'求球在上升途中速率為 8.0 %s 時的加速度。' % MS, r'Find the acceleration of the ball when it moves at 8.0 %s on its way up.' % MS,
       r'$a=\dfrac{0.15\times9.81+0.30}{0.15}$ \quad 1M\\$=%s$ %s，向下 \quad 1A' % (sf(au), A2), r'$a=\dfrac{0.15\times9.81+0.30}{0.15}$ \quad 1M\\$=%s$ %s downwards \quad 1A' % (sf(au), A2), '1M+1A'),
     P(2, 2, r'求球在下降途中速率為 8.0 %s 時的加速度。' % MS, r'Find the acceleration of the ball when it moves at 8.0 %s on its way down.' % MS,
       r'$a=\dfrac{0.15\times9.81-0.30}{0.15}$ \quad 1M\\$=%s$ %s，向下 \quad 1A' % (sf(ad), A2), r'$a=\dfrac{0.15\times9.81-0.30}{0.15}$ \quad 1M\\$=%s$ %s downwards \quad 1A' % (sf(ad), A2), '1M+1A'),
     P(2, 3, r'球上升所需的時間比下降所需的時間長還是短？解釋你的答案。', r'Is the time taken for the ball to rise longer or shorter than the time taken to fall back? Explain your answer.',
       r'較短 \quad 1\\上升和下降的距離相同，上升時空氣阻力與重量同向，加速度（減速度）較大；下降時加速度較小，所以下降較慢、所需時間較長。\quad 1',
       r'Shorter \quad 1\\The distances up and down are equal. On the way up, air resistance acts in the same direction as the weight, so the deceleration is larger; on the way down the acceleration is smaller, so the fall is slower and takes longer. \quad 1', '1+1')]))

# SQ-f17 中：雨點 v–t 圖及切線
m17s = 4.0e-5
vT17 = 8.0
tau17 = vT17 / g
c17 = expo(vT17, tau17, 0, 4.0)
tX = tau17 * math.log(2)
aX = 4.9
DX = m17s * (g - aX)
q = sq(T, 2,
    r'一顆質量為 $4.0\times10^{-5}$ kg 的雨點由靜止豎直落下。下圖是它的速度–時間線圖（向下為正），虛線是線圖在 X 點的切線，切線的斜率為 4.9 %s。' % A2 + G,
    r'A raindrop of mass $4.0\times10^{-5}$ kg falls vertically from rest. The figure shows its velocity–time graph (downwards positive); the dashed line is the tangent to the graph at point X, and its slope is 4.9 %s. ' % A2 + GE,
    [P(2, 3, r'解釋為何線圖的斜率隨時間減少。', r'Explain why the slope of the graph decreases with time.',
       r'雨點速率增加，空氣阻力增加。\quad 1\\合力（重量 − 空氣阻力）減少，所以加速度（斜率）減少。\quad 1', r'As the speed of the raindrop increases, the air resistance increases. \quad 1\\The net force (weight − air resistance) decreases, so the acceleration (slope) decreases. \quad 1', '1+1'),
     P(2, 2, r'求雨點在 X 點時所受的空氣阻力。', r'Find the air resistance on the raindrop at X.',
       r'$mg-D=ma$ \quad 1M\\$D=4.0\times10^{-5}(9.81-4.9)=%s$ N \quad 1A' % sci(DX), r'$mg-D=ma$ \quad 1M\\$D=4.0\times10^{-5}(9.81-4.9)=%s$ N \quad 1A' % sci(DX), '1M+1A'),
     P(1, 1, r'寫出雨點以終端速度下降時所受的空氣阻力。', r'State the air resistance on the raindrop when it falls at terminal velocity.',
       r'$D=mg=%s$ N \quad 1A' % sci(m17s * g), r'$D=mg=%s$ N \quad 1A' % sci(m17s * g), '1A')])
g17 = graph(4.0, 0.2, 10, 1, TS, VT, [c17], kx=2, ky=2, c=0.38, pts=[(tX, vT17 / 2, 'X', 'below right')], xtl=lambda v: '%.1f' % v)
X_ = lambda v: v / 0.2 * 0.38
Y_ = lambda v: v / 1 * 0.38
t_a, t_b = 0.05, 1.25
g17 = g17.replace(END, r'\draw[dashed,thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X_(t_a), Y_(4 + aX * (t_a - tX)), X_(t_b), Y_(4 + aX * (t_b - tX))) + END)
q['fig'] = g17
Q.append(q)

# SQ-f18 中：貨車上的箱子
m18s, fmax18 = 40.0, 180.0
Q.append(sq(T, 2,
    r'一個質量為 40 kg 的箱子放在貨車粗糙的水平載貨台上，如下圖所示。箱子與載貨台之間的最大靜摩擦力為 180 N。',
    r'A box of mass 40 kg rests on the rough horizontal loading platform of a lorry, as shown. The maximum static friction between the box and the platform is 180 N.',
    [P(2, 2, r'貨車以 2.0 %s 向前加速，箱子沒有相對載貨台滑動。求箱子所受的摩擦力，並寫出它的方向。' % A2, r'The lorry accelerates forwards at 2.0 %s and the box does not slide on the platform. Find the friction on the box and state its direction.' % A2,
       r'$f=ma=40\times2.0$ \quad 1M\\$=80$ N，向前 \quad 1A', r'$f=ma=40\times2.0$ \quad 1M\\$=80$ N, forwards \quad 1A', '1M+1A'),
     P(2, 2, r'求貨車的最大加速度，使箱子不會在載貨台上滑動。', r'Find the maximum acceleration of the lorry for which the box does not slide on the platform.',
       r'$a_{\max}=\dfrac{180}{40}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(fmax18 / m18s, 2), A2), r'$a_{\max}=\dfrac{180}{40}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(fmax18 / m18s, 2), A2), '1M+1A'),
     P(2, 3, r'若貨車的加速度大於 (b) 的答案，箱子相對貨車會怎樣運動？解釋你的答案。', r'If the acceleration of the lorry is greater than the answer in (b), how will the box move relative to the lorry? Explain your answer.',
       r'箱子相對貨車向後滑。\quad 1\\摩擦力最多只有 180 N，不足以令箱子的加速度與貨車相同。\quad 1', r'The box slides backwards relative to the lorry. \quad 1\\Friction can be at most 180 N, which is not enough to give the box the same acceleration as the lorry. \quad 1', '1+1')],
    **figs(lorry, '40 kg')))

# SQ-f19 中：改變姿勢的跳傘員
c19a = rise(50, 0, 20)
c19b = rise(80, 20, 40, v0=c19a[-1][1])
Q.append(sq(T, 2,
    r'一名跳傘員由靜止跳出飛機，起初張開四肢下墜。在 $t=20$ s 時他改為頭向下、收起四肢的姿勢（降落傘仍未打開）。下圖是他的速度–時間線圖（向下為正）。',
    r'A skydiver jumps from an aircraft from rest and at first falls with arms and legs spread out. At $t=20$ s he changes to a head-down position with arms and legs pulled in (the parachute is still not open). The figure shows his velocity–time graph (downwards positive).',
    [P(1, 1, r'寫出他在 $t=15$ s 時所受的空氣阻力與重量的關係。', r'State the relation between the air resistance on him and his weight at $t=15$ s.',
       r'空氣阻力等於重量 \quad 1', r'The air resistance equals his weight \quad 1', '1'),
     P(2, 3, r'解釋為何他在 $t=20$ s 後再次加速。', r'Explain why he speeds up again after $t=20$ s.',
       r'改變姿勢後迎風面積減少，同一速率下空氣阻力減少，小於重量。\quad 1\\合力向下，所以他向下加速。\quad 1', r'With the new position his area facing the air is smaller, so at the same speed the air resistance is smaller, less than his weight. \quad 1\\The net force is downwards, so he accelerates downwards. \quad 1', '1+1'),
     P(2, 3, r'解釋為何他最後以較高的終端速度下降。', r'Explain why he finally falls at a higher terminal velocity.',
       r'速率增加，空氣阻力再次增加。\quad 1\\在較高的速率下空氣阻力才增至等於重量，所以新的終端速度較高。\quad 1', r'As the speed increases, the air resistance increases again. \quad 1\\It becomes equal to the weight only at a higher speed, so the new terminal velocity is higher. \quad 1', '1+1')],
    fig=graph(40, 2, 90, 10, TS, VT, [c19a, c19b], kx=2, ky=2, c=0.34)))

# SQ-f20 易：兩個大小相同、質量不同的球
mX, mY = 0.40, 0.20
cX = rise(30, 0, 20)
cY = rise(21.2, 0, 20)
g20 = graph(20, 1, 35, 2.5, TS, VT, [cX, cY], kx=2, ky=2, c=0.34,
            pts=[(16, 30, 'X', 'above'), (16, 21.2, 'Y', 'above')])
Q.append(sq(T, 1,
    r'兩個大小和形狀相同的球，質量分別為 0.20 kg 和 0.40 kg，在高處同時由靜止釋放。下圖的線 X 和線 Y 是兩個球的速度–時間線圖（向下為正）。兩個球在同一速率下所受的空氣阻力相同。' + G,
    r'Two balls of the same size and shape, of masses 0.20 kg and 0.40 kg, are released from rest at the same time from a great height. Lines X and Y in the figure are their velocity–time graphs (downwards positive). At the same speed, the two balls experience the same air resistance. ' + GE,
    [P(2, 2, r'哪一條線代表 0.40 kg 的球？解釋你的答案。', r'Which line represents the 0.40 kg ball? Explain your answer.',
       r'X \quad 1\\較重的球要較大的空氣阻力才能平衡重量，所以要較高的速率，終端速度較大。\quad 1', r'X \quad 1\\The heavier ball needs a larger air resistance to balance its weight, so a higher speed is needed and its terminal velocity is larger. \quad 1', '1+1'),
     P(2, 2, r'求 0.40 kg 的球以終端速度下降時所受的空氣阻力。', r'Find the air resistance on the 0.40 kg ball when it falls at terminal velocity.',
       r'$D=W$ \quad 1M\\$=0.40\times9.81=%s$ N \quad 1A' % sf(mX * g), r'$D=W$ \quad 1M\\$=0.40\times9.81=%s$ N \quad 1A' % sf(mX * g), '1M+1A')],
    fig=g20))

# =====================================================================
# fbd — SQ (10)
# =====================================================================
T = 'fbd'

# SQ-b1 中：跳傘員三個階段
m1b, D1b = 70.0, 1200.0
c1a = rise(45, 0, 25)
c1b = expo(5, 1.2, 25, 36, v0=c1a[-1][1])
vP = 45 * math.tanh(3 * g / 45)
vR = 5 + (c1a[-1][1] - 5) * math.exp(-1.0 / 1.2)
F1b = D1b - m1b * g
Q.append(sq(T, 2,
    r'一名質量為 70 kg 的跳傘員（連裝備）由靜止跳出直升機，在 $t=25$ s 打開降落傘。下圖是他的速度–時間線圖（向下為正），P、Q、R 是線上三點。' + G,
    r'A skydiver of mass 70 kg (with equipment) jumps from rest from a helicopter and opens his parachute at $t=25$ s. The figure shows his velocity–time graph (downwards positive); P, Q and R are three points on the graph. ' + GE,
    [P(3, 4, r'分別描述跳傘員在 P、Q、R 時的隔離體圖（寫出作用於他的力及它們的相對大小）。', r'Describe the free-body diagram of the skydiver at each of P, Q and R (state the forces acting on him and their relative sizes).',
       r'三點都只受重量 $W$（向下）及空氣阻力 $D$（向上）。\\P：$D<W$ \quad 1\\Q：$D=W$ \quad 1\\R：$D>W$ \quad 1', r'At all three points only the weight $W$ (down) and air resistance $D$ (up) act.\\P: $D<W$ \quad 1\\Q: $D=W$ \quad 1\\R: $D>W$ \quad 1', '1+1+1'),
     P(2, 2, r'在 R 時空氣阻力為 1200 N。求此刻作用於跳傘員的合力（寫出方向）。', r'At R the air resistance is 1200 N. Find the net force on the skydiver at this instant (state its direction).',
       r'合力 $=1200-70\times9.81$ \quad 1M\\$=%s$ N，向上 \quad 1A' % sf(F1b), r'Net force $=1200-70\times9.81$ \quad 1M\\$=%s$ N upwards \quad 1A' % sf(F1b), '1M+1A')],
    fig=graph(36, 2, 50, 5, TS, VT, [c1a, c1b], kx=2, ky=2, c=0.36,
              pts=[(3, vP, 'P', 'left'), (16, 45, 'Q', 'above'), (26, vR, 'R', 'right')])))

# SQ-b2 中：推箱子加速
m2b, P2b, a2b_ = 8.0, 50.0, 2.5
f2b = P2b - m2b * a2b_
Q.append(sq(T, 2,
    r'一名工人用 50 N 的水平力推一個質量為 8.0 kg 的箱子，箱子在粗糙的水平地面上以 2.5 %s 向右加速，如下圖所示。' % A2 + G,
    r'A worker pushes a box of mass 8.0 kg with a horizontal force of 50 N, and the box accelerates to the right at 2.5 %s on a rough horizontal floor, as shown. ' % A2 + GE,
    [P(2, 4, r'畫出箱子的隔離體圖，標示所有作用於箱子的力。', r'Draw the free-body diagram of the box, labelling all the forces acting on it.',
       r'重量（向下）、正向反作用力（向上）\quad 1\\推力 50 N（向右）、摩擦力（向左，箭咀比推力短）\quad 1', r'Weight (down), normal reaction (up) \quad 1\\Push 50 N (right), friction (left, shorter arrow than the push) \quad 1', '1+1'),
     P(2, 2, r'求箱子所受的摩擦力。', r'Find the friction on the box.',
       r'$50-f=8.0\times2.5$ \quad 1M\\$f=%s$ N \quad 1A' % sf(f2b, 2), r'$50-f=8.0\times2.5$ \quad 1M\\$f=%s$ N \quad 1A' % sf(f2b, 2), '1M+1A'),
     P(1, 1, r'求地面對箱子的正向反作用力。', r'Find the normal reaction of the floor on the box.',
       r'$R=W=8.0\times9.81=%s$ N \quad 1A' % sf(m2b * g), r'$R=W=8.0\times9.81=%s$ N \quad 1A' % sf(m2b * g), '1A')],
    **figs(worker_box, '50 N', '8.0 kg')))

# SQ-b3 難：A 疊在 B 上，F 拉 B
mA3, mB3, F3b = 2.0, 3.0, 15.0
a3b = F3b / (mA3 + mB3)
fA3 = mA3 * a3b
Q.append(sq(T, 3,
    r'木塊 A（質量 2.0 kg）放在木塊 B（質量 3.0 kg）上，B 放在光滑的水平面上，A 與 B 之間的表面是粗糙的。一個 15 N 的水平力向右拉 B，A 和 B 一起加速，A 沒有相對 B 滑動，如下圖所示。',
    r'Block A (mass 2.0 kg) is placed on block B (mass 3.0 kg), which rests on a smooth horizontal surface; the surface between A and B is rough. A horizontal force of 15 N pulls B to the right, and A and B accelerate together without A slipping on B, as shown.',
    [P(2, 3, r'畫出木塊 A 的隔離體圖。', r'Draw the free-body diagram of block A.',
       r'重量（向下）、B 對 A 的正向反作用力（向上）\quad 1\\B 對 A 的摩擦力（向右）\quad 1', r'Weight (down), normal reaction of B on A (up) \quad 1\\Friction of B on A (to the right) \quad 1', '1+1'),
     P(1, 2, r'求兩個木塊的加速度。', r'Find the acceleration of the blocks.',
       r'$a=\dfrac{15}{2.0+3.0}=%s$ %s \quad 1A' % (sf(a3b, 2), A2), r'$a=\dfrac{15}{2.0+3.0}=%s$ %s \quad 1A' % (sf(a3b, 2), A2), '1A'),
     P(2, 2, r'求作用於 A 的摩擦力。', r'Find the friction acting on A.',
       r'$f=m_Aa=2.0\times%s$ \quad 1M\\$=%s$ N（向右）\quad 1A' % (sf(a3b, 2), sf(fA3, 2)), r'$f=m_Aa=2.0\times%s$ \quad 1M\\$=%s$ N (to the right) \quad 1A' % (sf(a3b, 2), sf(fA3, 2)), '1M+1A'),
     P(2, 3, r'寫出作用於 B 的水平力，並以此驗證 B 的加速度。', r'State the horizontal forces acting on B, and use them to check the acceleration of B.',
       r'15 N 向右；A 對 B 的摩擦力 %s N 向左 \quad 1\\$a=\dfrac{15-%s}{3.0}=%s$ %s，與 (b) 相同 \quad 1' % (sf(fA3, 2), sf(fA3, 2), sf((F3b - fA3) / mB3, 2), A2),
       r'15 N to the right; friction of A on B, %s N to the left \quad 1\\$a=\dfrac{15-%s}{3.0}=%s$ %s, the same as in (b) \quad 1' % (sf(fA3, 2), sf(fA3, 2), sf((F3b - fA3) / mB3, 2), A2), '1+1')],
    **figs(stackAB, '15 N')))

# SQ-b4 中：上拋球上升及下降時的隔離體圖
m4b, D4b = 0.25, 0.80
Q.append(sq(T, 2,
    r'一個質量為 %s kg 的排球被豎直向上擊出，到達最高點後落下。在上升途中的某一刻和下降途中的某一刻，排球所受的空氣阻力都是 %s N。' % (sf(m4b, 2), sf(D4b, 2)) + G,
    r'A volleyball of mass %s kg is hit vertically upwards; it reaches the highest point and then falls. At an instant on the way up and at an instant on the way down, the air resistance on the volleyball is %s N in each case. ' % (sf(m4b, 2), sf(D4b, 2)) + GE,
    [P(2, 4, r'分別畫出排球在這兩刻的隔離體圖。', r'Draw the free-body diagrams of the volleyball at these two instants.',
       r'上升：重量向下、空氣阻力向下 \quad 1\\下降：重量向下、空氣阻力向上（比重量小）\quad 1', r'Rising: weight down, air resistance down \quad 1\\Falling: weight down, air resistance up (smaller than the weight) \quad 1', '1+1'),
     P(2, 2, r'分別求排球在這兩刻所受的合力。', r'Find the net force on the volleyball at each of these two instants.',
       r'上升：$%s\times9.81+%s=%s$ N 向下 \quad 1A\\下降：$%s\times9.81-%s=%s$ N 向下 \quad 1A' % (sf(m4b, 2), sf(D4b, 2), sf(m4b * g + D4b), sf(m4b, 2), sf(D4b, 2), sf(m4b * g - D4b)),
       r'Rising: $%s\times9.81+%s=%s$ N downwards \quad 1A\\Falling: $%s\times9.81-%s=%s$ N downwards \quad 1A' % (sf(m4b, 2), sf(D4b, 2), sf(m4b * g + D4b), sf(m4b, 2), sf(D4b, 2), sf(m4b * g - D4b)), '1A+1A')]))


# SQ-b5 易：學生畫錯的隔離體圖
def wrong5():
    return PIC + fbd([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.9, '$F$', 0.14), ('r', 0.6, '$f$', -0.16)], w=0.8, h=0.7) + END


Q.append(sq(T, 1,
    r'一個冰球在粗糙的水平地面上向右滑行並逐漸減速。一名學生畫了下圖作為冰球的隔離體圖，他把 $F$ 稱為「令冰球向前運動的力」，$f$ 是摩擦力。',
    r'An ice hockey puck slides to the right on a rough horizontal floor and gradually slows down. A student draws the figure as the free-body diagram of the puck. He calls $F$ "the force that keeps the puck moving forwards", and $f$ is the friction.',
    [P(2, 3, r'指出這個隔離體圖的兩個錯處。', r'Point out two mistakes in this free-body diagram.',
       r'不應有 $F$：冰球離手後沒有物體向前推它（冰球繼續運動是因為慣性）。\quad 1\\摩擦力的方向應向左（與運動方向相反）。\quad 1', r'$F$ should not be there: nothing pushes the puck forwards after release (it keeps moving because of inertia). \quad 1\\Friction should be to the left (opposite to the motion). \quad 1', '1+1'),
     P(1, 2, r'寫出正確的隔離體圖應包括的力。', r'State the forces that the correct free-body diagram should include.',
       r'重量（向下）、正向反作用力（向上）、摩擦力（向左）\quad 1', r'Weight (down), normal reaction (up), friction (to the left) \quad 1', '1')],
    fig=wrong5()))

# SQ-b6 中：汽車剎車
m6b, f6b, D6b = 1000.0, 6000.0, 400.0
a6b = (f6b + D6b) / m6b
Q.append(sq(T, 2,
    r'一部質量為 1000 kg 的汽車在水平路面上向右行駛，司機剎車。某一刻路面對汽車的摩擦力（剎車力）為 6000 N，空氣阻力為 400 N。',
    r'A car of mass 1000 kg moves to the right on a level road and the driver brakes. At a certain instant the friction (braking force) of the road on the car is 6000 N and the air resistance is 400 N.',
    [P(2, 3, r'寫出此刻作用於汽車的所有力及其方向（即描述汽車的隔離體圖）。', r'State all the forces acting on the car at this instant and their directions (i.e. describe its free-body diagram).',
       r'重量（向下）、路面的正向反作用力（向上）\quad 1\\摩擦力 6000 N（向左）、空氣阻力 400 N（向左）\quad 1', r'Weight (down), normal reaction of the road (up) \quad 1\\Friction 6000 N (to the left), air resistance 400 N (to the left) \quad 1', '1+1'),
     P(2, 2, r'求此刻汽車的減速度。', r'Find the deceleration of the car at this instant.',
       r'$a=\dfrac{6000+400}{1000}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a6b, 2), A2), r'$a=\dfrac{6000+400}{1000}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a6b, 2), A2), '1M+1A')]))

# SQ-b7 難：跳傘員與降落傘
mp7, mc7, D7 = 75.0, 5.0, 1200.0
T7 = mp7 * g
Dt7 = (mp7 + mc7) * g
a7b = (D7 - Dt7) / (mp7 + mc7)
Q.append(sq(T, 3,
    r'一名質量為 75 kg 的跳傘員以降落傘的繩吊在一個質量為 5.0 kg 的降落傘下，如下圖所示。設空氣阻力只作用於降落傘，作用於跳傘員身上的空氣阻力可略去不計。他們起初以終端速度豎直下降。' + G,
    r'A skydiver of mass 75 kg hangs by cords below a parachute of mass 5.0 kg, as shown. Assume that air resistance acts only on the parachute; the air resistance on the skydiver’s body is negligible. At first they fall vertically at terminal velocity. ' + GE,
    [P(2, 3, r'寫出作用於跳傘員的力，並求繩對跳傘員的總拉力。', r'State the forces acting on the skydiver, and find the total pull of the cords on him.',
       r'重量（向下）及繩的拉力 $T$（向上）\quad 1\\勻速，$T=W=75\times9.81=%s$ N \quad 1A' % sf(T7), r'Weight (down) and the pull $T$ of the cords (up) \quad 1\\Constant velocity, $T=W=75\times9.81=%s$ N \quad 1A' % sf(T7), '1+1A'),
     P(2, 3, r'畫出降落傘的隔離體圖，並求作用於降落傘的空氣阻力。', r'Draw the free-body diagram of the parachute, and find the air resistance on it.',
       r'降落傘：空氣阻力 $D$（向上）；重量及繩的拉力 $T$（向下）\quad 1\\$D=5.0\times9.81+%s=%s$ N \quad 1A' % (sf(T7), sf(Dt7)), r'Parachute: air resistance $D$ (up); weight and the pull $T$ of the cords (down) \quad 1\\$D=5.0\times9.81+%s=%s$ N \quad 1A' % (sf(T7), sf(Dt7)), '1+1A'),
     P(2, 2, r'降落傘張得更大後的某一刻，空氣阻力增至 1200 N。求此刻整體的加速度（寫出方向）。', r'At an instant after the parachute opens out further, the air resistance increases to 1200 N. Find the acceleration of the whole system at this instant (state its direction).',
       r'$a=\dfrac{1200-80\times9.81}{80}$ \quad 1M\\$=%s$ %s，向上 \quad 1A' % (sf(a7b), A2), r'$a=\dfrac{1200-80\times9.81}{80}$ \quad 1M\\$=%s$ %s upwards \quad 1A' % (sf(a7b), A2), '1M+1A')],
    **figs(parachutist)))

# SQ-b8 易：風扇小車
m8b, F8b, f8b = 0.60, 2.0, 0.50
a8b = (F8b - f8b) / m8b
Q.append(sq(T, 1,
    r'一部質量為 0.60 kg 的小車上裝有一把風扇，風扇把空氣向後推，空氣對小車產生 2.0 N 向前（向右）的推力。小車在粗糙的水平地面上由靜止開始運動，所受的摩擦力為 0.50 N，如下圖所示。',
    r'A trolley of mass 0.60 kg carries a fan that pushes air backwards, so that the air exerts a forward (rightward) thrust of 2.0 N on the trolley. The trolley starts from rest on a rough horizontal floor and the friction on it is 0.50 N, as shown.',
    [P(2, 3, r'畫出小車的隔離體圖，標示所有作用於小車的力。', r'Draw the free-body diagram of the trolley, labelling all the forces acting on it.',
       r'重量（向下）、正向反作用力（向上）\quad 1\\推力 2.0 N（向右）、摩擦力 0.50 N（向左）\quad 1', r'Weight (down), normal reaction (up) \quad 1\\Thrust 2.0 N (right), friction 0.50 N (left) \quad 1', '1+1'),
     P(2, 2, r'求小車的加速度。', r'Find the acceleration of the trolley.',
       r'$a=\dfrac{2.0-0.50}{0.60}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a8b, 2), A2), r'$a=\dfrac{2.0-0.50}{0.60}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a8b, 2), A2), '1M+1A')],
    **figs(fancart)))

# SQ-b9 中：玩具車拉拖卡
m9b, f9b, a9b = 0.40, 0.30, 0.50
T9b = f9b + m9b * a9b
Q.append(sq(T, 2,
    r'一部電動玩具車以一條水平的繩拉着一部質量為 0.40 kg 的拖卡，兩者在水平地面上以 0.50 %s 向右加速，如下圖所示。拖卡所受的摩擦力為 0.30 N。' % A2,
    r'An electric toy car pulls a trailer of mass 0.40 kg with a horizontal string, and they accelerate to the right at 0.50 %s on a horizontal floor, as shown. The friction on the trailer is 0.30 N.' % A2,
    [P(2, 3, r'畫出拖卡的隔離體圖。', r'Draw the free-body diagram of the trailer.',
       r'重量（向下）、正向反作用力（向上）\quad 1\\繩的張力（向右，較長）、摩擦力（向左，較短）\quad 1', r'Weight (down), normal reaction (up) \quad 1\\Tension in the string (right, longer), friction (left, shorter) \quad 1', '1+1'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'$T-0.30=0.40\times0.50$ \quad 1M\\$T=%s$ N \quad 1A' % sf(T9b, 2), r'$T-0.30=0.40\times0.50$ \quad 1M\\$T=%s$ N \quad 1A' % sf(T9b, 2), '1M+1A'),
     P(2, 2, r'若繩突然斷了，求拖卡其後的加速度（寫出方向）。', r'If the string suddenly breaks, find the subsequent acceleration of the trailer (state its direction).',
       r'只有摩擦力：$a=\dfrac{0.30}{0.40}$ \quad 1M\\$=%s$ %s，向左（拖卡減速）\quad 1A' % (sf(f9b / m9b, 2), A2), r'Only friction acts: $a=\dfrac{0.30}{0.40}$ \quad 1M\\$=%s$ %s to the left (the trailer slows down) \quad 1A' % (sf(f9b / m9b, 2), A2), '1M+1A')],
    **figs(trailer)))

# SQ-b10 易：冰球由冰面滑到地面
Q.append(sq(T, 1,
    r'一個冰球在光滑的水平冰面上向右滑行（空氣阻力不計），然後滑到一塊粗糙的水平地面上。',
    r'A puck slides to the right on smooth horizontal ice (neglect air resistance) and then slides onto a rough horizontal floor.',
    [P(2, 3, r'寫出冰球在冰面上時所受的力，並解釋為何它以勻速滑行。', r'State the forces acting on the puck while it is on the ice, and explain why it slides at constant velocity.',
       r'只有重量和正向反作用力（大小相等）\quad 1\\合力為零，由牛頓第一定律，冰球保持勻速運動。\quad 1', r'Only the weight and the normal reaction (equal in size) \quad 1\\The net force is zero, so by Newton’s first law the puck keeps moving at constant velocity. \quad 1', '1+1'),
     P(2, 3, r'冰球滑到粗糙地面後，它的隔離體圖有甚麼改變？這對冰球的運動有甚麼影響？', r'After the puck slides onto the rough floor, how does its free-body diagram change? What is the effect on its motion?',
       r'多了一個向左的摩擦力 \quad 1\\合力向左，冰球減速（最後停下）。\quad 1', r'An extra friction force to the left is added \quad 1\\The net force is to the left, so the puck slows down (and finally stops). \quad 1', '1+1')]))

# =====================================================================
# fric — S (13)
# =====================================================================
T = 'fric'


def S(diff, marks, lines, zh, en, az, ae, **kw):
    Q.append(s(T, diff, marks, lines, zh, en, az, ae, **kw))


S(1, 2, 2, r'一名學生以 25 N 的水平力推一個放在粗糙水平地面上的櫃，櫃保持靜止。求櫃所受的摩擦力及合力。',
  r'A student pushes a cabinet on a rough horizontal floor with a horizontal force of 25 N. The cabinet stays at rest. Find the friction on the cabinet and the net force on it.',
  r'摩擦力 $=25$ N，方向與推力相反 \quad 1A\\合力 $=0$ \quad 1A', r'Friction $=25$ N, opposite to the push \quad 1A\\Net force $=0$ \quad 1A')

ms2, Ds2 = 0.30, 1.2
S(1, 2, 3, r'一個質量為 0.30 kg 的球在空氣中豎直下墜，某一刻所受的空氣阻力為 1.2 N。求此刻球的加速度。' + G,
  r'A ball of mass 0.30 kg falls vertically through air. At a certain instant the air resistance on it is 1.2 N. Find its acceleration at this instant. ' + GE,
  r'$a=\dfrac{0.30\times9.81-1.2}{0.30}$ \quad 1M\\$=%s$ %s（向下）\quad 1A' % (sf((ms2 * g - Ds2) / ms2), A2), r'$a=\dfrac{0.30\times9.81-1.2}{0.30}$ \quad 1M\\$=%s$ %s (downwards) \quad 1A' % (sf((ms2 * g - Ds2) / ms2), A2))

ms3, Ds3 = 72.0, 500.0
S(2, 2, 3, r'一名質量為 72 kg 的跳傘員在打開降落傘前豎直下墜。某一刻他所受的空氣阻力為 500 N。求此刻他的加速度。' + G,
  r'A skydiver of mass 72 kg falls vertically before opening his parachute. At a certain instant the air resistance on him is 500 N. Find his acceleration at this instant. ' + GE,
  r'$a=\dfrac{72\times9.81-500}{72}$ \quad 1M\\$=%s$ %s（向下）\quad 1A' % (sf((ms3 * g - Ds3) / ms3), A2), r'$a=\dfrac{72\times9.81-500}{72}$ \quad 1M\\$=%s$ %s (downwards) \quad 1A' % (sf((ms3 * g - Ds3) / ms3), A2))

S(2, 2, 3, r'一部質量為 1500 kg 的汽車以 25 %s 在水平路面上行駛，剎車後在 5.0 s 內均勻減速至靜止。求路面對汽車的剎車摩擦力（空氣阻力不計）。' % MS,
  r'A car of mass 1500 kg travels at 25 %s on a level road. After braking, it decelerates uniformly to rest in 5.0 s. Find the braking friction of the road on the car (neglect air resistance).' % MS,
  r'$a=\dfrac{25}{5.0}=5.0$ %s \quad 1M\\$f=1500\times5.0=7500$ N \quad 1A' % A2, r'$a=\dfrac{25}{5.0}=5.0$ %s \quad 1M\\$f=1500\times5.0=7500$ N \quad 1A' % A2)

ms5, fs5, us5 = 0.16, 0.080, 5.0
as5 = fs5 / ms5
ss5 = us5 ** 2 / (2 * as5)
S(3, 3, 4, r'一個質量為 0.16 kg 的冰球以 5.0 %s 的初速在水平冰面上滑行，所受的摩擦力恆為 0.080 N。求冰球滑行多遠才停下（空氣阻力不計）。' % MS,
  r'A puck of mass 0.16 kg slides on horizontal ice with an initial speed of 5.0 %s. The friction on it is constant at 0.080 N. Find how far the puck slides before it stops (neglect air resistance).' % MS,
  r'減速度 $=\dfrac{0.080}{0.16}=%s$ %s \quad 1M\\$0=5.0^2-2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(as5, 2), A2, sf(as5, 2), sf(ss5, 2)),
  r'Deceleration $=\dfrac{0.080}{0.16}=%s$ %s \quad 1M\\$0=5.0^2-2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(as5, 2), A2, sf(as5, 2), sf(ss5, 2)))

S(1, 2, 3, r'一名工人以 60 N 的水平力推一個質量為 12 kg 的箱子，箱子在粗糙的水平地面上滑動，所受的摩擦力為 45 N。求箱子的加速度。',
  r'A worker pushes a box of mass 12 kg with a horizontal force of 60 N. The box slides on a rough horizontal floor and the friction on it is 45 N. Find the acceleration of the box.',
  r'$a=\dfrac{60-45}{12}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(15 / 12), A2), r'$a=\dfrac{60-45}{12}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(15 / 12), A2))

ms7, k7 = 70.0, 0.25
S(2, 2, 3, r'一名質量為 70 kg 的跳傘員在打開降落傘前豎直下墜。他所受的空氣阻力 $D$（以 N 計）與速率 $v$（以 %s 計）的關係為 $D=0.25v^2$。求他的終端速度。' % MS + G,
  r'A skydiver of mass 70 kg falls vertically before opening his parachute. The air resistance $D$ (in N) on him is related to his speed $v$ (in %s) by $D=0.25v^2$. Find his terminal velocity. ' % MS + GE,
  r'$0.25v_T^2=70\times9.81$ \quad 1M\\$v_T=%s$ %s \quad 1A' % (sf(math.sqrt(ms7 * g / k7)), MS), r'$0.25v_T^2=70\times9.81$ \quad 1M\\$v_T=%s$ %s \quad 1A' % (sf(math.sqrt(ms7 * g / k7)), MS))

S(1, 2, 2, r'一部質量為 2000 kg 的貨車在水平路面上關掉引擎滑行，某一刻的減速度為 0.40 %s。求此刻作用於貨車的總阻力。' % A2,
  r'A lorry of mass 2000 kg coasts with its engine off on a level road. At a certain instant its deceleration is 0.40 %s. Find the total resistive force on the lorry at this instant.' % A2,
  r'$D=ma=2000\times0.40$ \quad 1M\\$=800$ N \quad 1A', r'$D=ma=2000\times0.40$ \quad 1M\\$=800$ N \quad 1A')

S(2, 2, 3, r'一個質量為 2.0 kg 的書包放在汽車的水平座位上，書包與座位之間的最大靜摩擦力為 8.0 N。汽車剎車時，減速度最大可以是多少，書包才不會在座位上滑動？',
  r'A school bag of mass 2.0 kg rests on the horizontal seat of a car. The maximum static friction between the bag and the seat is 8.0 N. When the car brakes, what is the maximum deceleration for which the bag does not slide on the seat?',
  r'令書包減速的只有摩擦力：$a_{\max}=\dfrac{8.0}{2.0}$ \quad 1M\\$=4.0$ %s \quad 1A' % A2, r'Only friction decelerates the bag: $a_{\max}=\dfrac{8.0}{2.0}$ \quad 1M\\$=4.0$ %s \quad 1A' % A2)

ms10, us10, ss10 = 0.50, 3.0, 1.5
as10 = us10 ** 2 / (2 * ss10)
S(2, 3, 4, r'一個質量為 0.50 kg 的木塊以 3.0 %s 的初速在水平桌面上滑行，滑行 1.5 m 後停下。假設摩擦力恆定，求木塊所受的摩擦力。' % MS,
  r'A wooden block of mass 0.50 kg slides on a horizontal table with an initial speed of 3.0 %s and stops after sliding 1.5 m. Assuming the friction is constant, find the friction on the block.' % MS,
  r'$0=3.0^2-2a(1.5)$ \quad 1M\\$a=%s$ %s \quad 1A\\$f=0.50\times%s=%s$ N \quad 1A' % (sf(as10, 2), A2, sf(as10, 2), sf(ms10 * as10, 2)),
  r'$0=3.0^2-2a(1.5)$ \quad 1M\\$a=%s$ %s \quad 1A\\$f=0.50\times%s=%s$ N \quad 1A' % (sf(as10, 2), A2, sf(as10, 2), sf(ms10 * as10, 2)))

ms11, Ds11 = 0.060, 0.12
S(2, 2, 3, r'一個質量為 0.060 kg 的網球被豎直向上擊出。在上升途中的某一刻，網球所受的空氣阻力為 0.12 N。求此刻網球的加速度。' + G,
  r'A tennis ball of mass 0.060 kg is hit vertically upwards. At an instant on its way up, the air resistance on it is 0.12 N. Find the acceleration of the ball at this instant. ' + GE,
  r'重量和空氣阻力都向下：$a=\dfrac{0.060\times9.81+0.12}{0.060}$ \quad 1M\\$=%s$ %s（向下）\quad 1A' % (sf((ms11 * g + Ds11) / ms11), A2),
  r'Weight and air resistance both act downwards: $a=\dfrac{0.060\times9.81+0.12}{0.060}$ \quad 1M\\$=%s$ %s (downwards) \quad 1A' % (sf((ms11 * g + Ds11) / ms11), A2))

S(1, 2, 3, r'一個質量為 3.0 kg 的木箱在水平地面上滑行，速率在 2.0 s 內由 12 %s 均勻減至 8.0 %s。求木箱所受的摩擦力（空氣阻力不計）。' % (MS, MS),
  r'A crate of mass 3.0 kg slides on a horizontal floor. Its speed decreases uniformly from 12 %s to 8.0 %s in 2.0 s. Find the friction on the crate (neglect air resistance).' % (MS, MS),
  r'$a=\dfrac{12-8.0}{2.0}=2.0$ %s \quad 1M\\$f=3.0\times2.0=6.0$ N \quad 1A' % A2, r'$a=\dfrac{12-8.0}{2.0}=2.0$ %s \quad 1M\\$f=3.0\times2.0=6.0$ N \quad 1A' % A2)

ms13, Ds13 = 90.0, 1500.0
as13 = (Ds13 - ms13 * g) / ms13
S(3, 3, 4, r'一名質量為 90 kg 的跳傘員（連裝備）正豎直下降。打開降落傘後的某一刻，他所受的空氣阻力為 1500 N。求此刻他的加速度，並說明他的速率正在增加還是減少。' + G,
  r'A skydiver of mass 90 kg (with equipment) is falling vertically. At an instant after the parachute opens, the air resistance on him is 1500 N. Find his acceleration at this instant, and state whether his speed is increasing or decreasing. ' + GE,
  r'合力 $=1500-90\times9.81=%s$ N（向上）\quad 1M\\$a=%s$ %s，向上 \quad 1A\\加速度與運動方向（向下）相反，速率正在減少。\quad 1' % (sf(Ds13 - ms13 * g), sf(as13), A2),
  r'Net force $=1500-90\times9.81=%s$ N (upwards) \quad 1M\\$a=%s$ %s upwards \quad 1A\\The acceleration is opposite to the motion (downwards), so his speed is decreasing. \quad 1' % (sf(Ds13 - ms13 * g), sf(as13), A2))

# =====================================================================
# fbd — S (7)
# =====================================================================
T = 'fbd'

S(1, 2, 3, r'一名小孩用一條水平的繩以 80 N 的力拉一架質量為 20 kg 的雪橇，雪橇在水平雪地上所受的摩擦力為 50 N。寫出作用於雪橇的水平力，並求雪橇的加速度。',
  r'A child pulls a sledge of mass 20 kg with a horizontal rope with a force of 80 N. The friction of the snow on the sledge is 50 N. State the horizontal forces acting on the sledge and find its acceleration.',
  r'繩的拉力 80 N（向前）、摩擦力 50 N（向後）；$a=\dfrac{80-50}{20}$ \quad 1M\\$=1.5$ %s \quad 1A' % A2,
  r'Pull of the rope 80 N (forwards), friction 50 N (backwards); $a=\dfrac{80-50}{20}$ \quad 1M\\$=1.5$ %s \quad 1A' % A2)


def ft2():
    return PIC + fbd([('u', 0.8, '$R$'), ('d', 0.8, '49.1 N'), ('r', 0.9, '36 N'), ('l', 0.9, '$f$')], w=0.9, h=0.6) + END


S(1, 2, 3, r'下圖是一個在粗糙水平地面上以勻速向右移動的箱子的隔離體圖：36 N 是水平拉力，49.1 N 是箱子的重量，$f$ 是摩擦力，$R$ 是正向反作用力。求 $f$ 及箱子的質量。' + G,
  r'The figure is the free-body diagram of a box moving to the right at constant velocity on a rough horizontal floor: 36 N is a horizontal pull, 49.1 N is the weight of the box, $f$ is the friction and $R$ is the normal reaction. Find $f$ and the mass of the box. ' + GE,
  r'勻速，$f=36$ N \quad 1A\\$m=\dfrac{49.1}{9.81}=%s$ kg \quad 1A' % sf(49.1 / g, 2), r'Constant velocity, so $f=36$ N \quad 1A\\$m=\dfrac{49.1}{9.81}=%s$ kg \quad 1A' % sf(49.1 / g, 2), fig=ft2())

md3, ad3, Dd3 = 2.0, 1.0, 1.0
Ld3 = md3 * g + md3 * ad3 - Dd3
S(2, 3, 4, r'一部質量為 2.0 kg 的無人機正豎直下降，並以 1.0 %s 的減速度減速。它所受的空氣阻力為 1.0 N。寫出作用於無人機的力，並求螺旋槳對它的升力。' % A2 + G,
  r'A drone of mass 2.0 kg is descending vertically and slowing down with a deceleration of 1.0 %s. The air resistance on it is 1.0 N. State the forces acting on the drone and find the lift of the propellers on it. ' % A2 + GE,
  r'重量（向下）、升力 $L$ 及空氣阻力（都向上）\quad 1\\向下減速，加速度向上：$L+1.0-2.0\times9.81=2.0\times1.0$ \quad 1M\\$L=%s$ N \quad 1A' % sf(Ld3),
  r'Weight (down); lift $L$ and air resistance (both up) \quad 1\\Slowing while moving down, so the acceleration is upwards: $L+1.0-2.0\times9.81=2.0\times1.0$ \quad 1M\\$L=%s$ N \quad 1A' % sf(Ld3))

md4, Dd4 = 1.5, 3.0
S(1, 2, 3, r'一塊質量為 1.5 kg 的石頭在空氣中豎直下墜，某一刻所受的空氣阻力為 3.0 N。寫出作用於石頭的力，並求此刻的合力。' + G,
  r'A stone of mass 1.5 kg falls vertically through air. At a certain instant the air resistance on it is 3.0 N. State the forces acting on the stone and find the net force at this instant. ' + GE,
  r'重量（向下）、空氣阻力 3.0 N（向上）\quad 1\\合力 $=1.5\times9.81-3.0=%s$ N，向下 \quad 1A' % sf(md4 * g - Dd4),
  r'Weight (down), air resistance 3.0 N (up) \quad 1\\Net force $=1.5\times9.81-3.0=%s$ N downwards \quad 1A' % sf(md4 * g - Dd4))

mA5, mB5, F5d = 1.5, 4.5, 24.0
a5d = F5d / (mA5 + mB5)
S(2, 3, 4, r'木塊 A（質量 1.5 kg）放在木塊 B（質量 4.5 kg）上，B 放在光滑的水平面上。一個 24 N 的水平力拉 B，A 和 B 一起加速，A 沒有相對 B 滑動。求作用於 A 的摩擦力。',
  r'Block A (mass 1.5 kg) is placed on block B (mass 4.5 kg), which rests on a smooth horizontal surface. A horizontal force of 24 N pulls B, and A and B accelerate together without A slipping on B. Find the friction acting on A.',
  r'$a=\dfrac{24}{1.5+4.5}=%s$ %s \quad 1M+1A\\A 的水平力只有摩擦力：$f=1.5\times%s=%s$ N \quad 1A' % (sf(a5d, 2), A2, sf(a5d, 2), sf(mA5 * a5d, 2)),
  r'$a=\dfrac{24}{1.5+4.5}=%s$ %s \quad 1M+1A\\The only horizontal force on A is friction: $f=1.5\times%s=%s$ N \quad 1A' % (sf(a5d, 2), A2, sf(a5d, 2), sf(mA5 * a5d, 2)))

mt6, Dt6, at6 = 300.0, 450.0, 1.5
S(2, 2, 3, r'一部汽車以一條水平的拖桿拉着一部質量為 300 kg 的拖車，拖車所受的總阻力為 450 N，兩者以 1.5 %s 向前加速。求拖桿對拖車的拉力。' % A2,
  r'A car pulls a trailer of mass 300 kg with a horizontal tow bar. The total resistive force on the trailer is 450 N, and they accelerate forwards at 1.5 %s. Find the pull of the tow bar on the trailer.' % A2,
  r'$T-450=300\times1.5$ \quad 1M\\$T=%s$ N \quad 1A' % sf(450 + mt6 * at6, 2), r'$T-450=300\times1.5$ \quad 1M\\$T=%s$ N \quad 1A' % sf(450 + mt6 * at6, 2))

mp7s, a7s_ = 70.0, 2.0
T7s = mp7s * g + mp7s * a7s_
S(3, 3, 4, r'一名質量為 70 kg 的跳傘員吊在降落傘下豎直下降，正以 2.0 %s 的減速度減速。作用於跳傘員身上的空氣阻力可略去不計。寫出作用於跳傘員的力，並求降落傘的繩對他的總拉力。' % A2 + G,
  r'A skydiver of mass 70 kg hangs below a parachute and falls vertically, slowing down with a deceleration of 2.0 %s. The air resistance on the skydiver’s body is negligible. State the forces acting on the skydiver and find the total pull of the parachute cords on him. ' % A2 + GE,
  r'重量（向下）、繩的拉力 $T$（向上）\quad 1\\向下減速，加速度向上：$T-70\times9.81=70\times2.0$ \quad 1M\\$T=%s$ N \quad 1A' % sf(T7s),
  r'Weight (down), pull $T$ of the cords (up) \quad 1\\Slowing while moving down, so the acceleration is upwards: $T-70\times9.81=70\times2.0$ \quad 1M\\$T=%s$ N \quad 1A' % sf(T7s))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('fric', 'MC'): 33, ('fric', 'SQ'): 20, ('fric', 'S'): 13,
                           ('fbd', 'MC'): 17, ('fbd', 'SQ'): 10, ('fbd', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            assert q['answer'] in 'ABCD'
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    # 重算關鍵數值
    assert sf(a5, 2) == '1.5' and sf(s6, 2) == '9.0' and sf(F7) == '8400' and sf(a10) == '5.64'
    assert sf(v17) == '22.4' and sf(f24, 2) == '0.17' and sf(v25) == '0.222' and sf(W27) == '785'
    assert sf(L16) == '13.5' and sf(F15) == '14.6' and sf(a3s) == '8.94' and sf(vT10) == '31.3'
    assert sf(a10s) == '5.81' and sf(D12, 2) == '30' and sf(F1b) == '513' and sf(a7b) == '5.19'
    assert sf(Ld3) == '20.6' and sf(T7s) == '827' and sf(as13) == '6.86' and sf(ss5, 2) == '25'
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
