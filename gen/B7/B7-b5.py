# B7 新題（批次 B7-b5）：動量守恆、彈性與非彈性碰撞 —— 以判斷彈性碰撞及動能損失計算為主
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'cons': {'zh': '動量守恆', 'en': 'Conservation of momentum'},
          'coll': {'zh': '彈性與非彈性碰撞', 'en': 'Elastic and inelastic collisions'}}
T = 'cons'
G = 9.81


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
    from decimal import Decimal, ROUND_HALF_UP
    if x == 0:
        return '0'
    neg = x < 0
    x = abs(float('%.12g' % x))
    e = math.floor(math.log10(x))
    d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if v >= Decimal(10) ** (e + 1):
        d -= 1
        v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return ('-' if neg else '') + '%.*f' % (max(d, 0), v)


def sci(x, n=3):
    """科學記數 a\\times10^{b}（不含 $），四捨五入。"""
    from decimal import Decimal, ROUND_HALF_UP
    neg = x < 0
    x = abs(x)
    e = math.floor(math.log10(x))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s%s\times10^{%d}' % ('-' if neg else '', m, e)


def ok(a, b, tol=1e-6):
    assert abs(a - b) <= tol * max(1, abs(b)), (a, b)


def KE(m, v):
    return 0.5 * m * v * v


MS = r'm s$^{-1}$'
GG = r'取 $g=9.81$ m s$^{-2}$。'
GE = r'Take $g=9.81$ m s$^{-2}$.'
NOF = ('摩擦力可略去不計。', 'Friction is negligible.')


def tr(L, x):
    return (x[0] if L == 'zh' else x[1]) if isinstance(x, tuple) else x


# ---------------- 圖：共用 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
SQ = 0.5   # 方格邊長（cm），方格必為正方形
AR = r'-{Stealth[length=2.4mm]}'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def ground(x1, x2, y, kind='plain'):
    """地面：plain 光滑面（粗線＋短斜線）；rough 粗糙面（加點）；air 氣軌。"""
    if kind == 'air':
        s = r'\draw[thick,fill=gray!20] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x1, y - 0.28, x2, y)
        for i in range(int((x2 - x1) / 0.5)):
            s += r'\fill (%.2f,%.2f) circle (0.6pt);' % (x1 + 0.25 + i * 0.5, y - 0.14)
        return s
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    n = int((x2 - x1) / 0.25)
    for i in range(n):
        x = x1 + 0.15 + i * 0.25
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
    if kind == 'rough':
        s += r'\draw[line width=1.4pt,densely dotted] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y + 0.03, x2, y + 0.03)
    return s


def body(L, it, y0):
    """畫一件物體。it: x, kind(cart/block/glider/ball), t（內文字）, m（上方質量）, v（速度文字）, d（+1/-1/0）, rest, spring。"""
    x = it['x']
    k = it.get('kind', 'cart')
    w = it.get('w', 1.4)
    s = ''
    if k == 'cart':
        yb, h = y0 + 0.18, 0.55
        s += r'\draw[thick,fill=gray!15] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x - w / 2, yb, x + w / 2, yb + h)
        s += r'\draw[thick,fill=white] (%.2f,%.2f) circle (0.09) (%.2f,%.2f) circle (0.09);' % (x - w / 2 + 0.28, y0 + 0.09, x + w / 2 - 0.28, y0 + 0.09)
        top = yb + h
    elif k == 'glider':
        yb, h = y0 + 0.04, 0.45
        s += r'\draw[thick,fill=gray!15] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (
            x - w / 2, yb, x + w / 2, yb, x + w / 2 - 0.15, yb + h, x - w / 2 + 0.15, yb + h)
        top = yb + h
    elif k == 'ball':
        r = it.get('r', 0.35)
        yb, h = y0, 2 * r
        s += r'\draw[thick,fill=gray!15] (%.2f,%.2f) circle (%.2f);' % (x, y0 + r, r)
        top = y0 + 2 * r
    else:  # block
        yb, h = y0, it.get('h', 0.7)
        s += r'\draw[thick,fill=gray!15] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x - w / 2, yb, x + w / 2, yb + h)
        top = yb + h
    if it.get('t'):
        s += r'\node at (%.2f,%.2f) {%s};' % (x, yb + h / 2, tr(L, it['t']))
    sp = it.get('spring')
    if sp:
        xe = x + sp * w / 2
        ym = yb + h / 2
        pts = [(xe, ym)]
        for i in range(1, 8):
            pts.append((xe + sp * 0.07 * i, ym + (0.13 if i % 2 else -0.13)))
        pts.append((xe + sp * 0.62, ym))
        s += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % p for p in pts)
        s += r'\draw[very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xe + sp * 0.62, ym - 0.18, xe + sp * 0.62, ym + 0.18)
    yy = top + 0.05
    if it.get('m'):
        s += r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x, yy, tr(L, it['m']))
        yy += 0.45
    d = it.get('d', 0)
    if it.get('v') and d:
        y = yy + 0.2
        s += r'\draw[line width=1.1pt,%s] (%.2f,%.2f) -- (%.2f,%.2f);' % (AR, x - d * 0.6, y, x + d * 0.6, y)
        s += r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x, y + 0.05, tr(L, it['v']))
    elif it.get('rest'):
        s += r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x, yy, tr(L, ('靜止', 'at rest')))
    return s


ROWLAB = {'b': ('碰撞前', 'Before'), 'a': ('碰撞後', 'After')}


def scene(L, rows, x1=0.0, x2=8.0, gk='plain', gap=2.4, east=False):
    """rows: [(行標籤 key 或 (zh,en) 或 None, [物體…])]，由上至下。"""
    b = PIC
    n = len(rows)
    for i, (lab, items) in enumerate(rows):
        y0 = (n - 1 - i) * gap
        b += ground(x1, x2, y0, gk)
        for it in items:
            b += body(L, it, y0)
        if gk == 'rough':
            b += r'\node[below left,inner sep=3pt] at (%.2f,%.2f) {%s};' % (x2, y0 - 0.15, tr(L, ('粗糙地面', 'rough floor')))
        if lab:
            lab = ROWLAB.get(lab, lab)
            b += r'\node[left,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x1 - 0.1, y0 + 0.4, tr(L, lab))
    if east:
        y = (n - 1) * gap + 2.0
        b += r'\draw[thick,%s] (%.2f,%.2f) -- (%.2f,%.2f) node[right,inner sep=2pt] {%s};' % (AR, x2 - 0.6, y, x2 + 0.1, y, tr(L, ('東', 'east')))
    return b + END


def sfig(rows, **k):
    return figs(scene, rows, **k)


# ---------------- 圖：方格線圖 ----------------
def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def graph(L, xmax, ymin, ymax, xs, ys, lines=(), xlab='', ylab='', xl=1, yl=1, labs=(), sc=SQ):
    """方格線圖。xs、ys：每格代表的數值；xl、yl：每幾格標一個數字。lines：[(pts, 樣式)]；labs：[(x, y, 文字, anchor)]。"""
    X = lambda v: v / xs * sc
    Y = lambda v: v / ys * sc
    nx, nt, nb = int(round(xmax / xs)), int(round(ymax / ys)), int(round(-ymin / ys))
    W, Yt, Yb = nx * sc, nt * sc, -nb * sc
    b = PIC + r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (Yb, sc, W, Yt)
    b += r'\draw[thick,%s] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (AR, W + 0.5, tr(L, xlab))
    b += r'\draw[thick,%s] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (AR, Yb, Yt + 0.5, tr(L, ylab))
    dec = lambda st: len(g(st).split('.')[1]) if '.' in g(st) else 0
    dx, dy = dec(xs * xl), dec(ys * yl)
    for j in range(-nb, nt + 1):
        if j != 0 and j % yl == 0:
            b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {$%s$};' % (j * sc, '%.*f' % (dy, j * ys))
    for i in range(1, nx + 1):
        if i % xl == 0:
            b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {$%s$};' % (i * sc, Yb if nb else 0, '%.*f' % (dx, i * xs))
    b += r'\node[below left,inner sep=1.5pt,font=\footnotesize] at (0,0) {0};' if nb == 0 else r'\node[left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    for pts, sty in lines:
        b += r'\draw[%s] %s;' % (sty, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y, t, anc in labs:
        b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (anc, X(x), Y(y), tr(L, t))
    return b + END


def gfig(*a, **k):
    return figs(graph, *a, **k)


# ---------------- 圖：表格 ----------------
def table(L, rows, cw=1.5, hw=2.8, rh=0.62):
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, tr(L, h))
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, tr(L, v))
    return b + END


def tfig(rows, **k):
    return figs(table, rows, **k)


# ---------------- 圖：衝擊擺 ----------------
def pendulum(L, ulab, mlab, Mlab, hlab='$h$', ang=38):
    """以兩條平行繩懸掛的木塊；子彈水平射入；虛線為升起後位置。"""
    lw = 2.8
    px1, px2, py = 4.0, 5.2, 4.2
    bw, bh = 1.4, 0.8
    b = PIC + r'\fill[gray!25] (3.4,%.2f) rectangle (7.6,%.2f); \draw[thick] (3.4,%.2f) -- (7.6,%.2f);' % (py, py + 0.18, py, py)
    yb = py - lw - bh
    b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (px1, py, px1, py - lw, px2, py, px2, py - lw)
    xc = (px1 + px2) / 2
    b += r'\draw[thick,fill=gray!15] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (xc - bw / 2, yb, xc + bw / 2, yb + bh)
    b += r'\node at (%.2f,%.2f) {%s};' % (xc, yb + bh / 2, tr(L, Mlab))
    r = math.radians(ang)
    dx, dy = lw * math.sin(r), lw * (1 - math.cos(r))
    b += r'\draw[dashed] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (px1, py, px1 + dx, py - lw + dy, px2, py, px2 + dx, py - lw + dy)
    b += r'\draw[dashed] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (xc + dx - bw / 2, yb + dy, xc + dx + bw / 2, yb + dy + bh)
    # 子彈
    yy = yb + bh / 2
    b += r'\fill (1.2,%.2f) rectangle (1.6,%.2f); \fill (1.6,%.2f) -- (1.75,%.2f) -- (1.6,%.2f) -- cycle;' % (yy - 0.06, yy + 0.06, yy - 0.06, yy, yy + 0.06)
    b += r'\node[below,inner sep=3pt] at (1.45,%.2f) {%s};' % (yy - 0.06, tr(L, mlab))
    b += r'\draw[line width=1.1pt,%s] (1.9,%.2f) -- (3.0,%.2f); \node[above,inner sep=2pt] at (2.45,%.2f) {%s};' % (AR, yy + 0.25, yy + 0.25, yy + 0.3, tr(L, ulab))
    # h
    xr = xc + dx + bw / 2 + 0.45
    b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (xc + bw / 2 + 0.1, yb, xr + 0.2, yb, xc + dx + bw / 2 + 0.1, yb + dy, xr + 0.2, yb + dy)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,right,inner sep=3pt] {%s};' % (xr, yb, xr, yb + dy, hlab)
    return b + END


# ---------------- 圖：球落地反彈 ----------------
def bounce(L, h1, h2, l1, l2, sc=1.6):
    """左：球由 h1 落下；右：反彈至 h2（虛線）。"""
    b = PIC + ground(0, 5.0, 0)
    y1, y2 = h1 * sc, h2 * sc
    r = 0.22
    b += r'\draw[thick,fill=gray!15] (1.2,%.2f) circle (%.2f);' % (y1 + r, r)
    b += r'\draw[thick,dashed] (3.6,%.2f) circle (%.2f);' % (y2 + r, r)
    b += r'\draw[thick,dashed] (1.2,%.2f) -- (1.2,0.05);' % (y1 - 0.05)
    b += r'\draw[thick,%s] (1.2,%.2f) -- (1.2,%.2f);' % (AR, y1 * 0.75, y1 * 0.4)
    b += r'\draw[thick,dashed] (3.6,0.05) -- (3.6,%.2f);' % (y2 - 0.05)
    b += r'\draw[thick,%s] (3.6,%.2f) -- (3.6,%.2f);' % (AR, y2 * 0.2, y2 * 0.6)
    b += r'\node[below,inner sep=3pt] at (1.2,-0.15) {%s}; \node[below,inner sep=3pt] at (3.6,-0.15) {%s};' % (tr(L, ('落下', 'falling')), tr(L, ('反彈', 'rebounding')))
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.4,0) -- (0.4,%.2f) node[midway,left,inner sep=3pt] {%s};' % (y1, l1)
    b += r'\draw[gray] (0.3,%.2f) -- (1.0,%.2f);' % (y1, y1)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (4.4,0) -- (4.4,%.2f) node[midway,right,inner sep=3pt] {%s};' % (y2, l2)
    b += r'\draw[gray] (3.85,%.2f) -- (4.5,%.2f);' % (y2, y2)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
Q = []
COR = {}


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
    COR[id(d)] = correct
    return d


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}


def mst(diff, zh, en, cor, wrong, letter, why_zh, why_en, **kw):
    return mc(diff, zh, en, ST[cor], [ST[w] for w in wrong], letter, why_zh, why_en, **kw)


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def v(x, n=2):
    """速度選項：'x m s^-1'。"""
    return sf(x, n) + ' ' + MS


# =====================================================================
# 動量守恆 cons —— MC 17
# =====================================================================
T = 'cons'

# C1 易：站在滑板上接藥球
M, m, u = 40.0, 2.0, 5.0
vv = m * u / (M + m)
mc(1, r'一名學生靜止站在滑板上，學生和滑板的總質量為 40 kg。他接住一個以 5.0 %s 水平飛來、質量為 2.0 kg 的藥球。地面的摩擦力可略去不計。接球後學生的速率是多少？' % MS,
   r'A student stands at rest on a skateboard. The total mass of the student and the skateboard is 40 kg. He catches a medicine ball of mass 2.0 kg which is moving horizontally at 5.0 %s. Friction from the ground is negligible. What is the speed of the student just after catching the ball?' % MS,
   v(vv), [v(m * u / M), v(math.sqrt(2 * KE(m, u) / (M + m))), v(vv / 2)], 'B',
   r'$(2.0)(5.0)=(40+2.0)v$，$v=%s$ %s。A：漏了藥球的質量（只除以 40 kg）；C：誤用動能守恆；D：無故除以 2。' % (sf(vv, 2), MS),
   r'$(2.0)(5.0)=(40+2.0)v$, $v=%s$ %s. A: the mass of the ball is left out (dividing by 40 kg only); C: kinetic energy is wrongly taken as conserved; D: wrongly divided by 2.' % (sf(vv, 2), MS))
ok(vv, 10 / 42)

# C2 易：判斷總動量守恆的情況
mst(1, r'在下列哪些情況中，指定系統的總動量守恆？\\(1) 系統：在光滑路軌上相撞後黏在一起的兩架小車\\(2) 系統：在粗糙水平地面上滑行並逐漸停下的一個木箱\\(3) 系統：在光滑冰面上互相推開的兩名溜冰者',
    r'In which of the following cases is the total momentum of the stated system conserved?\\(1) System: two trolleys which collide and stick together on a smooth track\\(2) System: a wooden box which slides on a rough horizontal floor and gradually stops\\(3) System: two skaters who push each other apart on smooth ice',
    '13', ['1', '12', '123'], 'D',
    r'(1)、(3)：系統不受水平外力，總動量守恆。(2)：地面對木箱的摩擦力是外力，木箱的動量減少，所以不守恆。',
    r'(1) and (3): no horizontal external force acts on the system, so the total momentum is conserved. (2): friction from the floor is an external force on the box, so its momentum decreases and is not conserved.')

# C3 易：追尾後扣在一起
m1, u1, m2, u2 = 1200.0, 18.0, 1500.0, 9.0
vv = (m1 * u1 + m2 * u2) / (m1 + m2)
mc(1, r'在一條筆直的水平路上，一架質量為 1200 kg、以 18 %s 行駛的汽車從後撞向前面一架質量為 1500 kg、以 9.0 %s 同向行駛的汽車，兩車碰撞後扣在一起。碰撞期間路面的摩擦力可略去不計。剛碰撞後兩車的速率是多少？' % (MS, MS),
   r'On a straight horizontal road, a car of mass 1200 kg moving at 18 %s crashes into the back of a car of mass 1500 kg moving at 9.0 %s in the same direction. The two cars lock together after the collision. Friction from the road during the collision is negligible. What is the speed of the cars just after the collision?' % (MS, MS),
   v(vv), [v((m1 * u1 - m2 * u2) / (m1 + m2)), v((u1 + u2) / 2, 3), v(m1 * u1 / (m1 + m2))], 'A',
   r'$(1200)(18)+(1500)(9.0)=(2700)v$，$v=%s$ %s。B：把兩車當作相向而行（動量相減）；C：只把兩個速率平均；D：漏了前車原有的動量。' % (sf(vv, 2), MS),
   r'$(1200)(18)+(1500)(9.0)=(2700)v$, $v=%s$ %s. B: the cars are wrongly treated as moving towards each other (momenta subtracted); C: the two speeds are simply averaged; D: the initial momentum of the front car is left out.' % (sf(vv, 2), MS))
ok(vv, 13)

# C4 中：子彈射穿木塊
mb, u, vb, Mk = 0.020, 400.0, 150.0, 1.0
V = mb * (u - vb) / Mk
mc(2, r'一顆質量為 0.020 kg 的子彈以 400 %s 水平射入一塊靜止在光滑水平桌面上、質量為 1.0 kg 的木塊，並以 150 %s 從木塊另一面穿出。子彈穿出後木塊的速率是多少？' % (MS, MS),
   r'A bullet of mass 0.020 kg moving horizontally at 400 %s enters a wooden block of mass 1.0 kg which is at rest on a smooth horizontal table. The bullet comes out from the other side of the block at 150 %s. What is the speed of the block after the bullet has come out?' % (MS, MS),
   v(V), [v(mb * u / (mb + Mk)), v(mb * (u + vb) / Mk), v(mb * vb / Mk)], 'C',
   r'$(0.020)(400)=(0.020)(150)+(1.0)V$，$V=\dfrac{0.020(400-150)}{1.0}=%s$ %s。A：誤以為子彈留在木塊內；B：把子彈的末速度當作反方向；D：只用了子彈穿出後的動量。' % (sf(V, 2), MS),
   r'$(0.020)(400)=(0.020)(150)+(1.0)V$, $V=\dfrac{0.020(400-150)}{1.0}=%s$ %s. A: the bullet is wrongly assumed to stay inside the block; B: the final velocity of the bullet is taken in the opposite direction; D: only the momentum of the bullet after leaving the block is used.' % (sf(V, 2), MS))
ok(V, 5.0)

# C5 中：v–t 圖求質量比
lines = [([(0, 0.60), (0.4, 0.60), (0.5, 0.30), (1.0, 0.30)], 'very thick'),
         ([(0, 0.10), (0.4, 0.10), (0.5, 0.35), (1.0, 0.35)], 'very thick,dashed')]
mc(2, r'在一條水平氣軌上，滑車 X 從後追撞同向運動的滑車 Y。下圖顯示兩架滑車的速度 $v$ 隨時間 $t$ 的變化（X：實線；Y：虛線）。摩擦力可略去不計。X 的質量與 Y 的質量之比 $m_X:m_Y$ 是多少？',
   r'On a horizontal air track, glider X catches up with and collides with glider Y, which is moving in the same direction. The graph shows the variation of the velocity $v$ of the gliders with time $t$ (X: solid line; Y: dashed line). Friction is negligible. What is the ratio of the mass of X to the mass of Y, $m_X:m_Y$?',
   '5 : 6', ['6 : 5', '2 : 1', '1 : 2'], 'A',
   r'X 失去的動量 = Y 得到的動量：$m_X(0.60-0.30)=m_Y(0.35-0.10)$，$m_X:m_Y=0.25:0.30=5:6$。B：比例倒轉；C、D：用末速度或初速度之比（$0.60:0.30$ 或 $0.30:0.60$），沒有用速度的改變。',
   r'Momentum lost by X = momentum gained by Y: $m_X(0.60-0.30)=m_Y(0.35-0.10)$, so $m_X:m_Y=0.25:0.30=5:6$. B: ratio inverted; C, D: the ratio of the speeds $0.60:0.30$ or $0.30:0.60$ is used instead of the changes in velocity.',
   **gfig(1.0, 0, 0.7, 0.1, 0.1, lines, xlab='$t$ / s', ylab='$v$ / %s' % MS, xl=2, yl=1,
          labs=[(0.75, 0.30, 'X', 'below'), (0.75, 0.35, 'Y', 'above'), (0.2, 0.60, 'X', 'above'), (0.2, 0.10, 'Y', 'above')]))

# C6 中：雪落入敞篷貨車卡
M, u, mw = 4500.0, 2.0, 1500.0
vv = M * u / (M + mw)
mc(2, r'一卡質量為 4500 kg 的敞篷貨車卡以 2.0 %s 在光滑水平路軌上滑行。大雪豎直落下，一段時間後車卡內積聚了 1500 kg 的雪。此時車卡的速率是多少？' % MS,
   r'An open railway wagon of mass 4500 kg coasts at 2.0 %s along a smooth horizontal track. Heavy snow falls vertically, and after some time 1500 kg of snow has collected in the wagon. What is the speed of the wagon now?' % MS,
   v(vv), [v(u), v(u * (M + mw) / M, 3), v(u * math.sqrt(M / (M + mw)))], 'B',
   r'雪豎直落下，水平方向動量為零。水平方向總動量守恆：$(4500)(2.0)=(6000)v$，$v=%s$ %s。A：以為速率不變；C：比例倒轉；D：誤用動能守恆。' % (sf(vv, 2), MS),
   r'The snow falls vertically and has no horizontal momentum. Horizontal momentum is conserved: $(4500)(2.0)=(6000)v$, $v=%s$ %s. A: the speed is wrongly thought to be unchanged; C: ratio inverted; D: kinetic energy is wrongly taken as conserved.' % (sf(vv, 2), MS))
ok(vv, 1.5)

# C7 易：大人與小童在冰上相撞
mst(1, r'一名大人和一名小童在光滑的冰面上相撞。大人的質量比小童大。在碰撞期間，以下哪些陳述是正確的？\\(1) 兩人所受的衝擊力量值相等。\\(2) 兩人速度改變的量值相等。\\(3) 兩人動量改變的量值相等。',
    r'An adult and a child collide on smooth ice. The adult has a larger mass than the child. During the collision, which of the following statements is/are correct?\\(1) The impact forces on the two persons have equal magnitudes.\\(2) The changes in velocity of the two persons have equal magnitudes.\\(3) The changes in momentum of the two persons have equal magnitudes.',
    '13', ['1', '2', '23'], 'C',
    r'(1)：作用力與反作用力大小相等。(3)：力相同、作用時間相同，衝量相同，動量改變的量值相等。(2)：$\Delta v=\dfrac{\Delta p}{m}$，小童質量較小，速度改變較大。',
    r'(1): action and reaction are equal in magnitude. (3): same force acting for the same time gives the same impulse, so the changes in momentum have equal magnitudes. (2): $\Delta v=\dfrac{\Delta p}{m}$; the child has a smaller mass, so a larger change in velocity.')

# C8 中：相向扣在一起，求方向
m1, u1, m2, u2 = 800.0, 12.0, 1200.0, -10.0
vv = (m1 * u1 + m2 * u2) / (m1 + m2)
mc(2, r'一架質量為 800 kg 的小型貨車以 12 %s 向東行駛，與一架以 10 %s 向西行駛、質量為 1200 kg 的汽車迎頭相撞。碰撞後兩車扣在一起。碰撞期間路面的摩擦力可略去不計。剛碰撞後兩車的速度是多少？' % (MS, MS),
   r'A van of mass 800 kg travelling east at 12 %s collides head-on with a car of mass 1200 kg travelling west at 10 %s. The two vehicles lock together after the collision. Friction from the road during the collision is negligible. What is the velocity of the vehicles just after the collision?' % (MS, MS),
   (v(-vv) + '，向西', v(-vv) + ', west'),
   [(v(-vv) + '，向東', v(-vv) + ', east'), (v(10.8, 3) + '，向東', v(10.8, 3) + ', east'), (v(10.8, 3) + '，向西', v(10.8, 3) + ', west')], 'D',
   r'取向東為正：$(800)(12)+(1200)(-10)=(2000)v$，$v=%s$ %s，負號表示向西。A：忽略負號的意義；B、C：漏了負號，把兩車動量相加得 $\dfrac{9600+12000}{2000}=10.8$ %s。' % (sf(vv, 2), MS, MS),
   r'Taking east as positive: $(800)(12)+(1200)(-10)=(2000)v$, $v=%s$ %s; the negative sign means west. A: the meaning of the negative sign is ignored; B, C: the negative sign is missed and the momenta are added, giving $\dfrac{9600+12000}{2000}=10.8$ %s.' % (sf(vv, 2), MS, MS))
ok(vv, -1.2)

# C9 中：三卡車卡先後掛接
mc(2, r'在一條光滑的水平路軌上，車卡 A 以 3.0 %s 撞向靜止的車卡 B 並掛接在一起，然後兩卡再撞向靜止的車卡 C 並掛接在一起。A 和 B 的質量各為 $m$，C 的質量為 $2m$。三卡最後的速率是多少？' % MS,
   r'On a smooth horizontal track, wagon A moving at 3.0 %s hits a stationary wagon B and couples with it. The two wagons then hit a stationary wagon C and couple with it. A and B each have mass $m$, and C has mass $2m$. What is the final speed of the three wagons?' % MS,
   v(0.75), [v(1.5), v(1.0), v(0.5)], 'A',
   r'整個過程總動量守恆：$m(3.0)=(m+m+2m)v$，$v=0.75$ %s。B：只計第一次掛接；C：誤把 C 的質量當作 $m$；D：誤把總質量當作 $6m$。' % MS,
   r'Total momentum is conserved throughout: $m(3.0)=(m+m+2m)v$, $v=0.75$ %s. B: only the first coupling is considered; C: the mass of C is wrongly taken as $m$; D: the total mass is wrongly taken as $6m$.' % MS)

# C10 易：跑步跳上雪橇
mc(1, r'一名質量為 45 kg 的小童在冰面上以 4.0 %s 水平跑向一架靜止的雪橇，並跳上雪橇，雪橇的質量為 15 kg。冰面的摩擦力可略去不計。之後小童和雪橇的速率是多少？' % MS,
   r'A child of mass 45 kg runs horizontally on ice at 4.0 %s and jumps onto a stationary sledge of mass 15 kg. Friction from the ice is negligible. What is the speed of the child and the sledge afterwards?' % MS,
   v(3.0), [v(4.0), v(180 / 15.0), v(1.0)], 'B',
   r'$(45)(4.0)=(45+15)v$，$v=3.0$ %s。A：以為速率不變；C：只除以雪橇的質量；D：用了雪橇佔總質量的比例 $\dfrac{15}{60}\times4.0$。' % MS,
   r'$(45)(4.0)=(45+15)v$, $v=3.0$ %s. A: the speed is wrongly thought to be unchanged; C: divided by the mass of the sledge only; D: the fraction $\dfrac{15}{60}\times4.0$ is used.' % MS)
ok(45 * 4.0 / 60, 3.0)

# C11 中：由共同速度求未知質量
mA, uA, vc = 0.40, 3.0, 1.2
mB = mA * uA / vc - mA
mc(2, r'在氣墊桌上，一個質量為 0.40 kg 的圓盤 A 以 3.0 %s 撞向靜止的圓盤 B。兩個圓盤上有魔術貼，碰撞後黏在一起以 1.2 %s 運動。B 的質量是多少？' % (MS, MS),
   r'On an air table, a puck A of mass 0.40 kg moving at 3.0 %s hits a stationary puck B. Both pucks have Velcro on them, and they stick together after the collision, moving at 1.2 %s. What is the mass of B?' % (MS, MS),
   sf(mB, 2) + ' kg', [sf(mA * uA / vc, 2) + ' kg', '0.40 kg', sf(mA * vc / uA, 2) + ' kg'], 'D',
   r'$(0.40)(3.0)=(0.40+m_B)(1.2)$，$0.40+m_B=1.0$，$m_B=%s$ kg。A：求得總質量後忘記減去 A 的質量；B：以為兩個圓盤質量相同；C：比例倒轉。' % sf(mB, 2),
   r'$(0.40)(3.0)=(0.40+m_B)(1.2)$, so $0.40+m_B=1.0$ and $m_B=%s$ kg. A: the total mass is found but the mass of A is not subtracted; B: the pucks are wrongly assumed to have equal masses; C: ratio inverted.' % sf(mB, 2))
ok(mB, 0.6)

# C12 難：接球後擲回
Mb, mq, u = 40.0, 1.0, 10.0
V = (mq * u + mq * u) / Mb
mc(3, r'一名質量為 40 kg 的男孩靜止站在光滑的冰面上。他接住一個以 10 %s 水平飛來、質量為 1.0 kg 的球，隨即把球以 10 %s（相對地面）沿原路擲回。之後男孩的速率是多少？' % (MS, MS),
   r'A boy of mass 40 kg stands at rest on smooth ice. He catches a ball of mass 1.0 kg moving horizontally at 10 %s and immediately throws it back along its original path at 10 %s (relative to the ground). What is the speed of the boy afterwards?' % (MS, MS),
   v(V), [v(mq * u / (Mb + mq)), v(mq * u / Mb), '0 ' + MS], 'C',
   r'取球原來的方向為正。整個過程：$(1.0)(10)=(1.0)(-10)+40V$，$V=\dfrac{20}{40}=%s$ %s。A：只計接球（$\dfrac{10}{41}$）；B：只計擲球一個動作；D：誤以為球速率不變便沒有動量轉移。' % (sf(V, 2), MS),
   r'Take the original direction of the ball as positive. For the whole process: $(1.0)(10)=(1.0)(-10)+40V$, $V=\dfrac{20}{40}=%s$ %s. A: only the catch is considered ($\dfrac{10}{41}$); B: only one action (the throw) is considered; D: it is wrongly thought that no momentum is transferred because the speed of the ball is unchanged.' % (sf(V, 2), MS))

# C13 中：x–t 圖求質量比
lines = [([(0, 0), (0.4, 0.60), (0.8, 0.80), (1.2, 1.00)], 'very thick'),
         ([(0, 0.60), (0.4, 0.60)], 'very thick,dashed')]
mc(2, r'在一條水平氣軌上，滑車 P 撞向靜止的滑車 Q，碰撞後兩車黏在一起。下圖顯示兩車的位移 $x$ 隨時間 $t$ 的變化（P：實線；Q：虛線；碰撞後兩車以同一條實線表示）。Q 的質量與 P 的質量之比 $m_Q:m_P$ 是多少？',
   r'On a horizontal air track, glider P hits a stationary glider Q and they stick together. The graph shows the variation of the displacement $x$ of the gliders with time $t$ (P: solid line; Q: dashed line; after the collision both gliders are represented by the same solid line). What is the ratio of the mass of Q to the mass of P, $m_Q:m_P$?',
   '2 : 1', ['1 : 2', '3 : 1', '1 : 3'], 'A',
   r'碰撞前 P 的速度 $=\dfrac{0.60}{0.4}=1.5$ %s；碰撞後 $=\dfrac{1.00-0.60}{0.8}=0.50$ %s。$m_P(1.5)=(m_P+m_Q)(0.50)$，$m_Q=2m_P$。B：比例倒轉；C：誤把 $\dfrac{1.5}{0.50}=3$ 當作 Q 與 P 的質量比（應是總質量與 P 的比）；D：C 的倒數。' % (MS, MS),
   r'Before the collision, velocity of P $=\dfrac{0.60}{0.4}=1.5$ %s; after the collision $=\dfrac{1.00-0.60}{0.8}=0.50$ %s. $m_P(1.5)=(m_P+m_Q)(0.50)$, so $m_Q=2m_P$. B: ratio inverted; C: $\dfrac{1.5}{0.50}=3$ is wrongly taken as $m_Q:m_P$ (it is the ratio of total mass to $m_P$); D: the reciprocal of C.' % (MS, MS),
   **gfig(1.2, 0, 1.1, 0.1, 0.1, lines, xlab='$t$ / s', ylab='$x$ / m', xl=2, yl=2,
          labs=[(0.25, 0.42, 'P', 'above left'), (0.2, 0.60, 'Q', 'above'), (1.0, 0.90, 'P + Q', 'above left')]))

# C14 易：蘋果下落
mc(1, r'一個蘋果由樹上落下，下落期間蘋果的動量不斷增加。以下哪項最能解釋這現象？',
   r'An apple falls from a tree. Its momentum keeps increasing as it falls. Which of the following best explains this?',
   ('蘋果受重力（外力）作用，所以蘋果本身的動量不守恆；蘋果和地球組成的系統總動量才守恆。', 'The weight of the apple (an external force) acts on it, so the momentum of the apple alone is not conserved; the total momentum of the apple–Earth system is conserved.'),
   [('動量守恆定律只適用於碰撞，不適用於下落的物體。', 'The law of conservation of momentum applies only to collisions, not to falling objects.'),
    ('蘋果的動能增加，所以動量守恆定律不成立。', 'The kinetic energy of the apple increases, so the law of conservation of momentum does not hold.'),
    ('蘋果的質量很小，所以其動量改變可略去不計。', 'The mass of the apple is very small, so its change in momentum is negligible.')], 'B',
   r'動量守恆的條件是系統不受外力。若只考慮蘋果，重力是外力，動量增加；若把地球也計入系統，重力變成內力，地球以極小的速率向上移動，總動量守恆。',
   r'Momentum is conserved only when no external force acts on the system. For the apple alone, its weight is an external force, so its momentum increases. If the Earth is included, gravity becomes an internal force; the Earth moves up with a tiny speed and the total momentum is conserved.')

# C15 中：為何撞車時可用動量守恆
mc(2, r'兩架汽車在路上相撞。路面對汽車有摩擦力，但在計算剛碰撞後的速度時，仍可假設兩車的總動量守恆。以下哪項是最合理的原因？',
   r'Two cars collide on a road. Friction from the road acts on the cars, but in finding the velocities just after the collision it can still be assumed that the total momentum of the cars is conserved. Which of the following is the most reasonable reason?',
   ('碰撞時間極短，而撞擊力遠大於摩擦力，所以摩擦力在碰撞期間的衝量很小。', 'The collision time is very short and the impact forces are much larger than friction, so the impulse of friction during the collision is very small.'),
   [('摩擦力是內力。', 'Friction is an internal force.'),
    ('兩車的撞擊力大小相等、方向相反，所以摩擦力互相抵消。', 'The impact forces on the two cars are equal and opposite, so the friction forces cancel out.'),
    ('碰撞是非彈性的，所以摩擦力不影響動量。', 'The collision is inelastic, so friction does not affect the momentum.')], 'D',
   r'摩擦力由路面施加，是外力；但衝量 = 力 × 時間，碰撞時間極短，摩擦力又遠小於撞擊力，所以總動量的改變可略去不計。A：路面不屬於系統，摩擦力是外力；B：撞擊力是內力，與摩擦力無關；C：動量是否守恆與碰撞是否彈性無關。',
   r'Friction is exerted by the road, so it is an external force. However, impulse = force × time; the collision time is very short and friction is much smaller than the impact forces, so the change in total momentum is negligible. A: the road is not part of the system, so friction is external; B: the impact forces are internal and have nothing to do with friction; C: whether momentum is conserved does not depend on whether the collision is elastic.')

# C16 難：由抱住後速度求追撞者原速度
mX, mY, uY, vc = 60.0, 50.0, 2.0, 3.5
uX = ((mX + mY) * vc - mY * uY) / mX
mc(3, r'在光滑的冰面上，質量為 60 kg 的溜冰者 X 從後追上以 2.0 %s 同向滑行、質量為 50 kg 的溜冰者 Y，並抱住 Y。之後兩人一起以 3.5 %s 滑行。剛追上 Y 前，X 的速率是多少？' % (MS, MS),
   r'On smooth ice, skater X of mass 60 kg catches up with skater Y of mass 50 kg, who is gliding in the same direction at 2.0 %s, and holds Y. The two skaters then glide together at 3.5 %s. What was the speed of X just before catching Y?' % (MS, MS),
   v(uX, 3), [v((mX + mY) * vc / mX, 3), v(((mX + mY) * vc + mY * uY) / mX, 3), v(((mX + mY) * vc - mY * uY) / (mX + mY), 3)], 'C',
   r'$60u_X+(50)(2.0)=(110)(3.5)$，$u_X=\dfrac{385-100}{60}=%s$ %s。A：漏了 Y 原有的動量；B：把 Y 當作相向滑行；D：除以總質量而不是 X 的質量。' % (sf(uX, 3), MS),
   r'$60u_X+(50)(2.0)=(110)(3.5)$, $u_X=\dfrac{385-100}{60}=%s$ %s. A: the initial momentum of Y is left out; B: Y is wrongly taken as moving towards X; D: divided by the total mass instead of the mass of X.' % (sf(uX, 3), MS))
ok(uX, 4.75)

# C17 易：小狗跳上浮板
mc(1, r'一隻質量為 12 kg 的小狗以 3.0 %s 水平跑向泳池邊，跳上一塊浮在水面上、靜止、質量為 3.0 kg 的浮板。水的阻力可略去不計。之後小狗和浮板的速率是多少？' % MS,
   r'A dog of mass 12 kg runs horizontally at 3.0 %s and jumps onto a stationary floating board of mass 3.0 kg in a swimming pool. Water resistance is negligible. What is the speed of the dog and the board afterwards?' % MS,
   v(2.4), [v(3.0), v(12.0), v(0.6)], 'A',
   r'$(12)(3.0)=(12+3.0)v$，$v=2.4$ %s。B：以為速率不變；C：只除以浮板的質量；D：用了浮板佔總質量的比例 $\dfrac{3.0}{15}\times3.0$。' % MS,
   r'$(12)(3.0)=(12+3.0)v$, $v=2.4$ %s. B: the speed is wrongly thought to be unchanged; C: divided by the mass of the board only; D: the fraction $\dfrac{3.0}{15}\times3.0$ is used.' % MS)

# =====================================================================
# 動量守恆 cons —— SQ 10
# =====================================================================
# CS1 中：兩車相向，求 X 末速度及衝量
mX, uX, mY, uY, vY = 0.50, 0.80, 0.30, -0.40, 0.70
vX = (mX * uX + mY * uY - mY * vY) / mX
IY = mY * (vY - uY)
ok(vX, 0.14)
sq(2, r'兩架小車 X 和 Y 在一條光滑的水平路軌上相向而行並相撞。圖 1 顯示兩車在碰撞前的速度和碰撞後 Y 的速度。取向右為正。',
   r'Two trolleys X and Y move towards each other on a smooth horizontal track and collide. Figure 1 shows the velocities of the trolleys before the collision and the velocity of Y after the collision. Take rightwards as positive.',
   [P(1, 2, r'寫出動量守恆定律成立的條件。', r'State the condition for the law of conservation of momentum to hold.',
      r'系統不受外力（或所受的合外力為零） \quad 1', r'No external force acts on the system (or the net external force is zero). \quad 1', '1'),
    P(2, 3, r'求碰撞後 X 的速度。', r'Find the velocity of X after the collision.',
      r'$(0.50)(0.80)+(0.30)(-0.40)=0.50v_X+(0.30)(0.70)$ \quad 1M\\$v_X=+%s$ %s（向右） \quad 1A' % (sf(vX, 2), MS),
      r'$(0.50)(0.80)+(0.30)(-0.40)=0.50v_X+(0.30)(0.70)$ \quad 1M\\$v_X=+%s$ %s (to the right) \quad 1A' % (sf(vX, 2), MS), '1M+1A'),
    P(2, 3, r'求 Y 在碰撞期間所受的衝量，並寫出 X 所受衝量的量值和方向。', r'Find the impulse on Y during the collision, and state the magnitude and direction of the impulse on X.',
      r'Y：$0.30[0.70-(-0.40)]=+%s$ N s（向右） \quad 1A\\X 所受衝量：%s N s，向左 \quad 1A' % (sf(IY, 2), sf(IY, 2)),
      r'Y: $0.30[0.70-(-0.40)]=+%s$ N s (to the right) \quad 1A\\Impulse on X: %s N s, to the left \quad 1A' % (sf(IY, 2), sf(IY, 2)), '1A+1A')],
   cap_zh='圖 1', cap_en='Figure 1',
   **sfig([('b', [dict(x=1.6, t='X', m='0.50 kg', v='0.80 ' + MS, d=1), dict(x=5.6, t='Y', m='0.30 kg', v='0.40 ' + MS, d=-1)]),
           ('a', [dict(x=1.6, t='X', m='0.50 kg'), dict(x=5.6, t='Y', m='0.30 kg', v='0.70 ' + MS, d=1)])], x1=0.3, x2=7.3))

# CS2 中：紙帶實驗數據表，驗證動量守恆
runs = [(0.50, 0.50, 0.62, 0.30), (0.50, 1.00, 0.60, 0.19), (1.00, 0.50, 0.45, 0.29)]
pb = [a * u for a, b_, u, w in runs]
pa = [(a + b_) * w for a, b_, u, w in runs]
sq(2, r'一名學生用小車 A 撞向靜止的小車 B，碰撞後兩車黏在一起。他用紙帶和打點計時器量度 A 碰撞前的速率 $u$ 及兩車碰撞後的共同速率 $v$，結果如下表所示。',
   r'A student lets trolley A collide with a stationary trolley B. The trolleys stick together after the collision. Using ticker tapes and a ticker-tape timer, he measures the speed $u$ of A before the collision and the common speed $v$ of the trolleys after the collision. The results are shown in the table.',
   [P(2, 4, r'計算每次實驗中碰撞前和碰撞後的總動量。', r'Calculate the total momentum before and after the collision in each trial.',
      r'碰撞前：%s、%s、%s kg m %s \quad 1A\\碰撞後：%s、%s、%s kg m %s \quad 1A' % (
          sf(pb[0], 2), sf(pb[1], 2), sf(pb[2], 2), 's$^{-1}$', sf(pa[0], 3), sf(pa[1], 3), sf(pa[2], 3), 's$^{-1}$'),
      r'Before: %s, %s, %s kg m %s \quad 1A\\After: %s, %s, %s kg m %s \quad 1A' % (
          sf(pb[0], 2), sf(pb[1], 2), sf(pb[2], 2), 's$^{-1}$', sf(pa[0], 3), sf(pa[1], 3), sf(pa[2], 3), 's$^{-1}$'), '1A+1A'),
    P(1, 2, r'這些結果是否支持動量守恆定律？試加以說明。', r'Do the results support the law of conservation of momentum? Explain briefly.',
      r'支持：每次實驗中碰撞前後的總動量大致相等（相差不多於 5\%） \quad 1', r'Yes. In each trial the total momentum before and after the collision is about the same (differing by not more than 5\%). \quad 1', '1'),
    P(2, 3, r'在每次實驗中，碰撞後的總動量都略小於碰撞前的。提出一個可能原因，並建議如何改善實驗。', r'In every trial, the total momentum after the collision is slightly smaller than that before. Suggest a possible reason and how the experiment could be improved.',
      r'摩擦力（外力）令小車減速 \quad 1\\把跑道一端墊高以補償摩擦作用（令小車在跑道上以勻速運動） \quad 1',
      r'Friction (an external force) slows down the trolleys. \quad 1\\Raise one end of the runway to compensate for friction (so that a trolley moves along it at constant velocity). \quad 1', '1+1')],
   cap_zh='表 1', cap_en='Table 1',
   **tfig([(('實驗', 'Trial'), ['1', '2', '3']),
           (('A 的質量 / kg', 'mass of A / kg'), ['0.50', '0.50', '1.00']),
           (('B 的質量 / kg', 'mass of B / kg'), ['0.50', '1.00', '0.50']),
           (('$u$ / %s' % MS, '$u$ / %s' % MS), ['0.62', '0.60', '0.45']),
           (('$v$ / %s' % MS, '$v$ / %s' % MS), ['0.30', '0.19', '0.29'])], cw=1.4, hw=3.0))

# CS3 中：三架滑車先後黏合
m0, u = 0.20, 0.90
v1, v2 = u / 2, u / 3
dpA = m0 * (v2 - u)
sq(2, r'三架相同的滑車 A、B 和 C 放在一條水平氣軌上，每架質量為 0.20 kg，B 和 C 原本靜止，如圖 1 所示。A 以 0.90 %s 撞向 B 並與 B 黏在一起，然後兩車再撞向 C 並與 C 黏在一起。摩擦力可略去不計。' % MS,
   r'Three identical gliders A, B and C, each of mass 0.20 kg, are on a horizontal air track. B and C are initially at rest, as shown in Figure 1. A moves at 0.90 %s, hits B and sticks to it. The two gliders then hit C and stick to it. Friction is negligible.' % MS,
   [P(1, 2, r'求 A 和 B 黏在一起後的速率。', r'Find the speed of A and B after they stick together.',
      r'$(0.20)(0.90)=(0.40)v_1$，$v_1=%s$ %s \quad 1A' % (sf(v1, 2), MS), r'$(0.20)(0.90)=(0.40)v_1$, $v_1=%s$ %s \quad 1A' % (sf(v1, 2), MS), '1A'),
    P(2, 3, r'求三架滑車最後的速率。', r'Find the final speed of the three gliders.',
      r'$(0.40)(%s)=(0.60)v_2$ \quad 1M\\$v_2=%s$ %s \quad 1A' % (sf(v1, 2), sf(v2, 2), MS),
      r'$(0.40)(%s)=(0.60)v_2$ \quad 1M\\$v_2=%s$ %s \quad 1A' % (sf(v1, 2), sf(v2, 2), MS), '1M+1A'),
    P(2, 3, r'求在整個過程中 A 的動量改變。', r'Find the change in momentum of A in the whole process.',
      r'$\Delta p=0.20(%s-0.90)$ \quad 1M\\$=%s$ kg m s$^{-1}$（即量值 %s kg m s$^{-1}$，與 A 原來的運動方向相反） \quad 1A' % (sf(v2, 2), sf(dpA, 2), sf(-dpA, 2)),
      r'$\Delta p=0.20(%s-0.90)$ \quad 1M\\$=%s$ kg m s$^{-1}$ (magnitude %s kg m s$^{-1}$, opposite to the original direction of motion of A) \quad 1A' % (sf(v2, 2), sf(dpA, 2), sf(-dpA, 2)), '1M+1A')],
   cap_zh='圖 1', cap_en='Figure 1',
   **sfig([(None, [dict(x=1.2, kind='glider', t='A', m='0.20 kg', v='0.90 ' + MS, d=1), dict(x=4.2, kind='glider', t='B', m='0.20 kg', rest=True),
                   dict(x=6.6, kind='glider', t='C', m='0.20 kg', rest=True)])], x1=0.0, x2=7.8, gk='air'))

# CS4 中：冰球員迎頭相撞
m1, u1, m2, u2 = 80.0, 6.0, 90.0, -5.0
vc = (m1 * u1 + m2 * u2) / (m1 + m2)
dp1, dp2 = m1 * (vc - u1), m2 * (vc - u2)
sq(2, r'在一場冰球比賽中，質量為 80 kg 的球員 P 以 6.0 %s 向東滑行，與以 5.0 %s 向西滑行、質量為 90 kg 的球員 Q 迎頭相撞。相撞後兩人抱在一起。' % (MS, MS),
   r'In an ice hockey match, player P of mass 80 kg gliding east at 6.0 %s collides head-on with player Q of mass 90 kg gliding west at 5.0 %s. After the collision the two players hold on to each other.' % (MS, MS),
   [P(2, 3, r'求剛相撞後兩人的速度。', r'Find the velocity of the players just after the collision.',
      r'取向東為正：$(80)(6.0)+(90)(-5.0)=(170)v$ \quad 1M\\$v=%s$ %s，向東 \quad 1A' % (sf(vc, 2), MS),
      r'Taking east as positive: $(80)(6.0)+(90)(-5.0)=(170)v$ \quad 1M\\$v=%s$ %s, east \quad 1A' % (sf(vc, 2), MS), '1M+1A'),
    P(1, 2, r'冰面對球員有微小的摩擦力。解釋為何仍可用動量守恆定律計算 (a) 的答案。', r'There is a small frictional force from the ice on the players. Explain why the law of conservation of momentum can still be used in (a).',
      r'摩擦力很小而碰撞時間很短，摩擦力的衝量可略去不計 \quad 1', r'Friction is small and the collision time is short, so the impulse of friction is negligible. \quad 1', '1'),
    P(2, 3, r'計算碰撞期間 P 和 Q 各自的動量改變，並就結果作評論。', r'Calculate the change in momentum of each of P and Q during the collision, and comment on the results.',
      r'P：$80(%s-6.0)=%s$ kg m s$^{-1}$；Q：$90[%s-(-5.0)]=+%s$ kg m s$^{-1}$ \quad 1A\\兩者大小相等、方向相反（總動量不變） \quad 1' % (sf(vc, 3), sf(dp1, 3), sf(vc, 3), sf(dp2, 3)),
      r'P: $80(%s-6.0)=%s$ kg m s$^{-1}$; Q: $90[%s-(-5.0)]=+%s$ kg m s$^{-1}$ \quad 1A\\They are equal in magnitude and opposite in direction (the total momentum is unchanged). \quad 1' % (sf(vc, 3), sf(dp1, 3), sf(vc, 3), sf(dp2, 3)), '1A+1')])
ok(dp1, -dp2)

# CS5 中：v–t 圖，求 Q 的質量
mP = 0.20
lines = [([(0, 0.50), (0.30, 0.50), (0.40, -0.10), (0.80, -0.10)], 'very thick'),
         ([(0, 0), (0.30, 0), (0.40, 0.30), (0.80, 0.30)], 'very thick,dashed')]
dpP = mP * (-0.10 - 0.50)
mQ = -dpP / 0.30
ok(mQ, 0.40)
sq(2, r'在一條水平氣軌上，質量為 0.20 kg 的滑車 P 撞向靜止的滑車 Q。圖 1 顯示兩車的速度 $v$ 隨時間 $t$ 的變化（P：實線；Q：虛線）。取 P 原來的運動方向為正。摩擦力可略去不計。',
   r'On a horizontal air track, glider P of mass 0.20 kg hits a stationary glider Q. Figure 1 shows the variation of the velocity $v$ of the gliders with time $t$ (P: solid line; Q: dashed line). Take the original direction of motion of P as positive. Friction is negligible.',
   [P(2, 3, r'求 P 在碰撞中的動量改變。', r'Find the change in momentum of P in the collision.',
      r'$\Delta p_P=0.20(-0.10-0.50)$ \quad 1M\\$=%s$ kg m s$^{-1}$ \quad 1A' % sf(dpP, 2), r'$\Delta p_P=0.20(-0.10-0.50)$ \quad 1M\\$=%s$ kg m s$^{-1}$ \quad 1A' % sf(dpP, 2), '1M+1A'),
    P(2, 3, r'由此求 Q 的質量。', r'Hence find the mass of Q.',
      r'Q 得到的動量 $=+0.12$ kg m s$^{-1}$ $=m_Q(0.30-0)$ \quad 1M\\$m_Q=%s$ kg \quad 1A' % sf(mQ, 2),
      r'Momentum gained by Q $=+0.12$ kg m s$^{-1}$ $=m_Q(0.30-0)$ \quad 1M\\$m_Q=%s$ kg \quad 1A' % sf(mQ, 2), '1M+1A'),
    P(1, 2, r'P 在碰撞後的運動方向如何？用圖 1 解釋。', r'In which direction does P move after the collision? Explain using Figure 1.',
      r'與原來方向相反（反彈），因碰撞後 P 的速度為負值 \quad 1', r'Opposite to its original direction (it rebounds), because its velocity becomes negative after the collision. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1',
   **gfig(0.8, -0.2, 0.6, 0.1, 0.1, lines, xlab='$t$ / s', ylab='$v$ / %s' % MS, xl=2, yl=1,
          labs=[(0.15, 0.50, 'P', 'above'), (0.15, 0.0, 'Q', 'above'), (0.65, -0.10, 'P', 'below'), (0.65, 0.30, 'Q', 'above')]))

# CS6 難：鉛球落入沙車，再有第二個球從後射入
M, u, m = 3.0, 2.0, 1.0
v1 = M * u / (M + m)
v2 = ((M + m) * v1 + m * 6.0) / (M + 2 * m)
ok(v1, 1.5); ok(v2, 2.4)
sq(3, r'一架裝滿沙的小車（總質量 3.0 kg）以 2.0 %s 在光滑的水平路軌上運動。一個質量為 1.0 kg 的鉛球以 4.0 %s 豎直落入沙中，並留在沙內。' % (MS, MS),
   r'A trolley filled with sand (total mass 3.0 kg) moves at 2.0 %s along a smooth horizontal track. A lead ball of mass 1.0 kg falls vertically into the sand at 4.0 %s and stays in it.' % (MS, MS),
   [P(2, 3, r'求鉛球落入沙中後小車的速率。', r'Find the speed of the trolley after the ball has landed in the sand.',
      r'水平方向：$(3.0)(2.0)=(3.0+1.0)v_1$ \quad 1M\\$v_1=%s$ %s \quad 1A' % (sf(v1, 2), MS),
      r'Horizontally: $(3.0)(2.0)=(3.0+1.0)v_1$ \quad 1M\\$v_1=%s$ %s \quad 1A' % (sf(v1, 2), MS), '1M+1A'),
    P(1, 2, r'解釋為何鉛球和小車的豎直方向總動量不守恆。', r'Explain why the total vertical momentum of the ball and the trolley is not conserved.',
      r'路軌對小車有豎直向上的力（外力），令鉛球的豎直動量變為零 \quad 1', r'The track exerts an upward (external) force on the trolley, which reduces the vertical momentum of the ball to zero. \quad 1', '1'),
    P(2, 3, r'之後另一個質量為 1.0 kg 的鉛球以 6.0 %s 從小車後面沿運動方向水平射入沙中，並留在沙內。求小車最後的速率。' % MS,
      r'Another lead ball of mass 1.0 kg is then fired horizontally into the sand from behind at 6.0 %s, in the direction of motion of the trolley, and stays in it. Find the final speed of the trolley.' % MS,
      r'$(4.0)(%s)+(1.0)(6.0)=(5.0)v_2$ \quad 1M\\$v_2=%s$ %s \quad 1A' % (sf(v1, 2), sf(v2, 2), MS),
      r'$(4.0)(%s)+(1.0)(6.0)=(5.0)v_2$ \quad 1M\\$v_2=%s$ %s \quad 1A' % (sf(v1, 2), sf(v2, 2), MS), '1M+1A')])

# CS7 難：x–t 圖，兩圓盤相向黏合
mA = 0.30
uA, uB, vc = 2.0, -1.0, 0.25
mB = (mA * uA - mA * vc) / (vc - uB)
ok(mB, 0.42)
lines = [([(0, 0), (0.3, 0.60)], 'very thick'), ([(0, 0.90), (0.3, 0.60)], 'very thick,dashed'), ([(0.3, 0.60), (0.9, 0.75)], 'very thick')]
sq(3, r'在氣墊桌上，圓盤 A 和 B 沿同一直線相向運動並相撞，碰撞後黏在一起。圖 1 顯示兩個圓盤的位置 $x$ 隨時間 $t$ 的變化（A：實線；B：虛線；碰撞後以同一條實線表示）。A 的質量為 0.30 kg。取向右（$x$ 增加的方向）為正。',
   r'On an air table, pucks A and B move towards each other along the same straight line, collide and stick together. Figure 1 shows the variation of the position $x$ of the pucks with time $t$ (A: solid line; B: dashed line; after the collision both are represented by the same solid line). The mass of A is 0.30 kg. Take rightwards (the direction of increasing $x$) as positive.',
   [P(3, 4, r'由圖 1 求 (i) 碰撞前 A 的速度，(ii) 碰撞前 B 的速度，(iii) 碰撞後兩圓盤的速度。', r'From Figure 1, find (i) the velocity of A before the collision, (ii) the velocity of B before the collision, (iii) the velocity of the pucks after the collision.',
      r'(i) $\dfrac{0.60}{0.30}=+2.0$ %s \quad 1A\\(ii) $\dfrac{0.60-0.90}{0.30}=-1.0$ %s \quad 1A\\(iii) $\dfrac{0.75-0.60}{0.60}=+0.25$ %s \quad 1A' % (MS, MS, MS),
      r'(i) $\dfrac{0.60}{0.30}=+2.0$ %s \quad 1A\\(ii) $\dfrac{0.60-0.90}{0.30}=-1.0$ %s \quad 1A\\(iii) $\dfrac{0.75-0.60}{0.60}=+0.25$ %s \quad 1A' % (MS, MS, MS), '3A'),
    P(2, 3, r'求 B 的質量。', r'Find the mass of B.',
      r'$(0.30)(2.0)+m_B(-1.0)=(0.30+m_B)(0.25)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB, 2),
      r'$(0.30)(2.0)+m_B(-1.0)=(0.30+m_B)(0.25)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB, 2), '1M+1A'),
    P(1, 2, r'圖 1 的哪一個特徵顯示兩個圓盤在碰撞後黏在一起？', r'Which feature of Figure 1 shows that the pucks stick together after the collision?',
      r'碰撞後只有一條直線（兩圓盤位置相同，以相同速度運動） \quad 1', r'After the collision there is only one straight line (the pucks have the same position and move with the same velocity). \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1',
   **gfig(0.9, 0, 1.0, 0.1, 0.1, lines, xlab='$t$ / s', ylab='$x$ / m', xl=2, yl=2,
          labs=[(0.12, 0.30, 'A', 'above left'), (0.12, 0.85, 'B', 'above right'), (0.75, 0.66, 'A + B', 'below')]))

# CS8 易：太空人抓住工具箱
sq(1, r'在太空站外，一名太空人（連太空衣）質量為 90 kg，以 0.50 %s 相對太空站移向一個靜止漂浮、質量為 10 kg 的工具箱，並抓住它。' % MS,
   r'Outside a space station, an astronaut of mass 90 kg (including the spacesuit) moves at 0.50 %s relative to the station towards a stationary floating toolbox of mass 10 kg and grabs it.' % MS,
   [P(1, 2, r'寫出動量守恆定律。', r'State the law of conservation of momentum.',
      r'若系統不受外力（合外力為零），系統的總動量保持不變 \quad 1', r'If no external force acts on a system (net external force is zero), the total momentum of the system remains constant. \quad 1', '1'),
    P(2, 3, r'求太空人抓住工具箱後的速率。', r'Find the speed of the astronaut after grabbing the toolbox.',
      r'$(90)(0.50)=(90+10)v$ \quad 1M\\$v=0.45$ %s \quad 1A' % MS, r'$(90)(0.50)=(90+10)v$ \quad 1M\\$v=0.45$ %s \quad 1A' % MS, '1M+1A')])

# CS9 難：粗糙地面上的碰撞後滑行
mP_, uP, mQ_, f = 2.0, 3.0, 1.0, 4.5
vc = mP_ * uP / (mP_ + mQ_)
d = KE(mP_ + mQ_, vc) / f
ok(vc, 2.0)
sq(3, r'方塊 P（質量 2.0 kg）在粗糙的水平地面上滑行，以 3.0 %s 撞向靜止的方塊 Q（質量 1.0 kg），如圖 1 所示。碰撞時間極短，碰撞後兩個方塊黏在一起滑行，最後停下。兩個方塊所受的總摩擦力為 4.5 N。' % MS,
   r'Block P (mass 2.0 kg) slides on a rough horizontal floor and hits a stationary block Q (mass 1.0 kg) at 3.0 %s, as shown in Figure 1. The collision time is very short. After the collision the blocks stick together, slide and finally stop. The total frictional force on the blocks is 4.5 N.' % MS,
   [P(2, 3, r'求剛碰撞後兩個方塊的速率。', r'Find the speed of the blocks just after the collision.',
      r'$(2.0)(3.0)=(2.0+1.0)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vc, 2), MS), r'$(2.0)(3.0)=(2.0+1.0)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vc, 2), MS), '1M+1A'),
    P(1, 2, r'地面有摩擦力。解釋為何 (a) 中仍可用動量守恆定律。', r'There is friction from the floor. Explain why the law of conservation of momentum can still be used in (a).',
      r'碰撞時間極短，摩擦力的衝量可略去不計（摩擦力遠小於撞擊力） \quad 1', r'The collision time is very short, so the impulse of friction is negligible (friction is much smaller than the impact force). \quad 1', '1'),
    P(2, 3, r'求兩個方塊在碰撞後滑行的距離。', r'Find the distance the blocks slide after the collision.',
      r'$\dfrac{1}{2}(3.0)(%s)^2=4.5d$ \quad 1M\\$d=%s$ m \quad 1A' % (sf(vc, 2), sf(d, 3)),
      r'$\dfrac{1}{2}(3.0)(%s)^2=4.5d$ \quad 1M\\$d=%s$ m \quad 1A' % (sf(vc, 2), sf(d, 3)), '1M+1A')],
   cap_zh='圖 1', cap_en='Figure 1',
   **sfig([(None, [dict(x=1.5, kind='block', t='P', m='2.0 kg', v='3.0 ' + MS, d=1), dict(x=5.0, kind='block', w=1.0, t='Q', m='1.0 kg', rest=True)])],
          x1=0.0, x2=7.0, gk='rough'))

# CS10 易：火車卡同向／相向掛接
mA, uA, mB, uB = 1.2e4, 2.5, 8.0e3, 1.0
va = (mA * uA + mB * uB) / (mA + mB)
vb = (mA * uA - mB * uB) / (mA + mB)
ok(va, 1.9); ok(vb, 1.1)
sq(1, r'在一條光滑的水平路軌上，質量為 $1.2\times10^{4}$ kg 的車卡 A 以 2.5 %s 行駛，撞向質量為 $8.0\times10^{3}$ kg 的車卡 B 並與它掛接在一起。' % MS,
   r'On a smooth horizontal track, wagon A of mass $1.2\times10^{4}$ kg moving at 2.5 %s hits wagon B of mass $8.0\times10^{3}$ kg and couples with it.' % MS,
   [P(2, 3, r'若 B 原本以 1.0 %s 與 A 同向行駛，求掛接後兩卡的速率。' % MS, r'If B was originally moving at 1.0 %s in the same direction as A, find the speed of the wagons after coupling.' % MS,
      r'$(1.2\times10^{4})(2.5)+(8.0\times10^{3})(1.0)=(2.0\times10^{4})v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(va, 2), MS),
      r'$(1.2\times10^{4})(2.5)+(8.0\times10^{3})(1.0)=(2.0\times10^{4})v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(va, 2), MS), '1M+1A'),
    P(2, 3, r'若 B 原本以 1.0 %s 向 A 駛來，求掛接後兩卡的速度。' % MS, r'If B was originally moving towards A at 1.0 %s, find the velocity of the wagons after coupling.' % MS,
      r'取 A 的方向為正：$(1.2\times10^{4})(2.5)+(8.0\times10^{3})(-1.0)=(2.0\times10^{4})v$ \quad 1M\\$v=%s$ %s，沿 A 原來的方向 \quad 1A' % (sf(vb, 2), MS),
      r'Taking the direction of A as positive: $(1.2\times10^{4})(2.5)+(8.0\times10^{3})(-1.0)=(2.0\times10^{4})v$ \quad 1M\\$v=%s$ %s, in the original direction of A \quad 1A' % (sf(vb, 2), MS), '1M+1A')])

# =====================================================================
# 動量守恆 cons —— S 7
# =====================================================================
s(1, 2, 3, r'一團質量為 0.050 kg 的泥膠以 4.0 %s 水平撞向一塊靜止在光滑桌面上、質量為 0.15 kg 的木塊，並黏在木塊上。求之後木塊的速率。' % MS,
  r'A lump of plasticine of mass 0.050 kg moving horizontally at 4.0 %s hits a wooden block of mass 0.15 kg at rest on a smooth table and sticks to it. Find the speed of the block afterwards.' % MS,
  r'$(0.050)(4.0)=(0.050+0.15)v$ \quad 1M\\$v=1.0$ %s \quad 1A' % MS, r'$(0.050)(4.0)=(0.050+0.15)v$ \quad 1M\\$v=1.0$ %s \quad 1A' % MS)

s(1, 2, 3, r'一艘質量為 180 kg 的小艇靜止浮在平靜的水面上。岸上的工人把一個質量為 20 kg 的箱子以 3.0 %s 水平拋到艇上，箱子落在艇上後沒有滑動。水的阻力可略去不計。求之後小艇的速率。' % MS,
  r'A boat of mass 180 kg floats at rest on calm water. A worker on the shore throws a box of mass 20 kg horizontally onto the boat at 3.0 %s. The box does not slide after landing on the boat. Water resistance is negligible. Find the speed of the boat afterwards.' % MS,
  r'水平方向：$(20)(3.0)=(180+20)v$ \quad 1M\\$v=0.30$ %s \quad 1A' % MS, r'Horizontally: $(20)(3.0)=(180+20)v$ \quad 1M\\$v=0.30$ %s \quad 1A' % MS)

u = (0.5 * 6.0 + 1.5 * 2.0) / 1.5
ok(u, 4.0)
s(2, 2, 3, r'在光滑的水平面上，質量為 1.5 kg 的球 A 撞向質量為 0.50 kg 的靜止球 B。碰撞後 A 以 2.0 %s、B 以 6.0 %s 沿 A 原來的方向運動。求 A 碰撞前的速率。' % (MS, MS),
  r'On a smooth horizontal surface, ball A of mass 1.5 kg hits a stationary ball B of mass 0.50 kg. After the collision, A moves at 2.0 %s and B moves at 6.0 %s, both in the original direction of A. Find the speed of A before the collision.' % (MS, MS),
  r'$1.5u=(1.5)(2.0)+(0.50)(6.0)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u, 2), MS), r'$1.5u=(1.5)(2.0)+(0.50)(6.0)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u, 2), MS))

vv = (4.0e4 * 1.5 - 2.0e4 * 0.6) / 6.0e4
ok(vv, 0.8)
s(2, 2, 3, r'在一條光滑的水平路軌上，質量為 $4.0\times10^{4}$ kg 的機車以 1.5 %s 駛向一卡以 0.60 %s 迎面駛來、質量為 $2.0\times10^{4}$ kg 的車卡，兩者相撞後掛接在一起。求掛接後的速度。' % (MS, MS),
  r'On a smooth horizontal track, a locomotive of mass $4.0\times10^{4}$ kg moving at 1.5 %s meets a wagon of mass $2.0\times10^{4}$ kg coming towards it at 0.60 %s. They collide and couple together. Find their velocity after coupling.' % (MS, MS),
  r'取機車的方向為正：$(4.0\times10^{4})(1.5)+(2.0\times10^{4})(-0.60)=(6.0\times10^{4})v$ \quad 1M\\$v=%s$ %s，沿機車原來的方向 \quad 1A' % (sf(vv, 2), MS),
  r'Taking the direction of the locomotive as positive: $(4.0\times10^{4})(1.5)+(2.0\times10^{4})(-0.60)=(6.0\times10^{4})v$ \quad 1M\\$v=%s$ %s, in the original direction of the locomotive \quad 1A' % (sf(vv, 2), MS))

vB = (3.0 * 4.0 + 2.0 * 1.0 - 3.0 * 2.2) / 2.0
ok(vB, 3.7)
s(2, 2, 3, r'在光滑的冰面上，質量為 3.0 kg 的冰壺 X 以 4.0 %s 從後撞向以 1.0 %s 同向滑行、質量為 2.0 kg 的冰壺 Y。碰撞後 X 以 2.2 %s 沿原方向滑行。求碰撞後 Y 的速率。' % (MS, MS, MS),
  r'On smooth ice, stone X of mass 3.0 kg sliding at 4.0 %s hits from behind stone Y of mass 2.0 kg, which is sliding in the same direction at 1.0 %s. After the collision X slides on in the same direction at 2.2 %s. Find the speed of Y after the collision.' % (MS, MS, MS),
  r'$(3.0)(4.0)+(2.0)(1.0)=(3.0)(2.2)+2.0v_Y$ \quad 1M\\$v_Y=%s$ %s \quad 1A' % (sf(vB, 2), MS), r'$(3.0)(4.0)+(2.0)(1.0)=(3.0)(2.2)+2.0v_Y$ \quad 1M\\$v_Y=%s$ %s \quad 1A' % (sf(vB, 2), MS))

vb1 = (3.0 * 2.0 - 3.0 * 1.0) / 1.0
vf = 1.0 * vb1 / 3.0
ok(vb1, 3.0); ok(vf, 1.0)
s(3, 3, 4, r'在光滑的水平面上，質量為 3.0 kg 的圓盤 A 以 2.0 %s 撞向質量為 1.0 kg 的靜止圓盤 B，碰撞後 A 以 1.0 %s 沿原方向運動。B 其後撞向質量為 2.0 kg 的靜止圓盤 C，並與 C 黏在一起。求 B 和 C 最後的速率。' % (MS, MS),
  r'On a smooth horizontal surface, puck A of mass 3.0 kg moving at 2.0 %s hits a stationary puck B of mass 1.0 kg. After the collision A moves on in the same direction at 1.0 %s. B then hits a stationary puck C of mass 2.0 kg and sticks to it. Find the final speed of B and C.' % (MS, MS),
  r'$(3.0)(2.0)=(3.0)(1.0)+(1.0)v_B$，$v_B=%s$ %s \quad 1M+1A\\$(1.0)(%s)=(1.0+2.0)v$，$v=%s$ %s \quad 1A' % (sf(vb1, 2), MS, sf(vb1, 2), sf(vf, 2), MS),
  r'$(3.0)(2.0)=(3.0)(1.0)+(1.0)v_B$, $v_B=%s$ %s \quad 1M+1A\\$(1.0)(%s)=(1.0+2.0)v$, $v=%s$ %s \quad 1A' % (sf(vb1, 2), MS, sf(vb1, 2), sf(vf, 2), MS))

mx = 0.25 * 0.80 / 0.32 - 0.25
ok(mx, 0.375)
s(2, 2, 3, r'在一條水平氣軌上，質量為 0.25 kg 的滑車以 0.80 %s 撞向一架靜止的滑車，兩車黏在一起以 0.32 %s 運動。求靜止滑車的質量。' % (MS, MS),
  r'On a horizontal air track, a glider of mass 0.25 kg moving at 0.80 %s hits a stationary glider. The two gliders stick together and move at 0.32 %s. Find the mass of the stationary glider.' % (MS, MS),
  r'$(0.25)(0.80)=(0.25+m)(0.32)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(mx, 3), r'$(0.25)(0.80)=(0.25+m)(0.32)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(mx, 3))


# =====================================================================
# 彈性與非彈性碰撞 coll —— MC 33
# =====================================================================
T = 'coll'

# K1 易：彈性碰撞的定義
mc(1, r'兩件物體在不受外力的情況下相撞。下列哪一個物理量在彈性碰撞中守恆，但在非彈性碰撞中不守恆？',
   r'Two objects collide with no external force acting on them. Which of the following quantities is conserved in an elastic collision but NOT in an inelastic collision?',
   ('兩件物體的總動能', 'the total kinetic energy of the objects'),
   [('兩件物體的總動量', 'the total momentum of the objects'), ('兩件物體的總能量', 'the total energy of the objects'), ('每件物體的速率', 'the speed of each object')], 'C',
   r'彈性碰撞的定義是總動能守恆。總動量在兩種碰撞中都守恆；總能量（包括內能、聲能等）也必定守恆；每件物體的速率一般都會改變。',
   r'An elastic collision is defined as one in which the total kinetic energy is conserved. The total momentum is conserved in both types of collision; the total energy (including internal energy, sound energy, etc.) is always conserved; the speed of each object generally changes.')

# K2 易：撞車損失的動能去向
mst(1, r'兩架汽車相撞後扣在一起，總動能減少了。減少了的動能可能轉變成下列哪些形式的能量？\\(1) 汽車零件的內能（溫度上升）\\(2) 聲能\\(3) 令車身變形所作的功',
    r'Two cars collide and lock together, and their total kinetic energy decreases. Into which of the following forms of energy may the lost kinetic energy be converted?\\(1) internal energy of the car parts (rise in temperature)\\(2) sound energy\\(3) work done in deforming the car bodies',
    '123', ['12', '13', '23'], 'A',
   r'非彈性碰撞中損失的動能會變成內能（零件變熱）、聲能（撞擊聲），以及用來令車身永久變形，三項都可能。',
   r'In an inelastic collision the lost kinetic energy becomes internal energy (parts get hot), sound energy (the noise of the crash), and is used to deform the car bodies permanently. All three are possible.')

# K3 易：黏在一起，損失的動能
m1, u, m2 = 0.30, 6.0, 0.70
vc = m1 * u / (m1 + m2)
K0, K1 = KE(m1, u), KE(m1 + m2, vc)
mc(1, r'在光滑的水平面上，一團質量為 0.30 kg 的泥膠以 6.0 %s 撞向一個質量為 0.70 kg 的靜止木塊，並黏在木塊上。碰撞中損失的動能是多少？' % MS,
   r'On a smooth horizontal surface, a lump of putty of mass 0.30 kg moving at 6.0 %s hits a stationary block of mass 0.70 kg and sticks to it. How much kinetic energy is lost in the collision?' % MS,
   sf(K0 - K1, 2) + ' J', [sf(K1, 2) + ' J', sf(K0, 2) + ' J', '0'], 'D',
   r'$v=\dfrac{(0.30)(6.0)}{1.0}=%s$ %s。碰撞前 KE $=\dfrac{1}{2}(0.30)(6.0)^2=%s$ J，碰撞後 KE $=\dfrac{1}{2}(1.0)(%s)^2=%s$ J，損失 $%s$ J。A：碰撞後的動能；B：碰撞前的動能；C：誤以為動量守恆便沒有動能損失。' % (sf(vc, 2), MS, sf(K0, 2), sf(vc, 2), sf(K1, 2), sf(K0 - K1, 2)),
   r'$v=\dfrac{(0.30)(6.0)}{1.0}=%s$ %s. KE before $=\dfrac{1}{2}(0.30)(6.0)^2=%s$ J, KE after $=\dfrac{1}{2}(1.0)(%s)^2=%s$ J, loss $=%s$ J. A: the KE after the collision; B: the KE before; C: it is wrongly thought that conserved momentum means no loss of KE.' % (sf(vc, 2), MS, sf(K0, 2), sf(vc, 2), sf(K1, 2), sf(K0 - K1, 2)))
ok(K0 - K1, 3.78)

# K4 中：彈珠碰撞，判斷類別
mA, mB, u, vA, vB = 0.030, 0.010, 2.0, 1.0, 3.0
ok(mA * u, mA * vA + mB * vB)
K0, K1 = KE(mA, u), KE(mA, vA) + KE(mB, vB)
ok(K0, K1)
mc(2, r'在光滑的水平面上，質量為 0.030 kg 的彈珠 A 以 2.0 %s 撞向質量為 0.010 kg 的靜止彈珠 B。碰撞後 A 以 1.0 %s、B 以 3.0 %s 沿 A 原來的方向運動。下列哪項正確描述這次碰撞？' % (MS, MS, MS),
   r'On a smooth horizontal surface, marble A of mass 0.030 kg moving at 2.0 %s hits a stationary marble B of mass 0.010 kg. After the collision, A moves at 1.0 %s and B at 3.0 %s, both in the original direction of A. Which of the following correctly describes this collision?' % (MS, MS, MS),
   ('彈性碰撞，因為總動能保持 0.060 J', 'elastic, because the total kinetic energy remains 0.060 J'),
   [('非彈性碰撞，因為 A 損失了 0.045 J 動能', 'inelastic, because A loses 0.045 J of kinetic energy'),
    ('非彈性碰撞，因為 A 的速率減少了', 'inelastic, because the speed of A decreases'),
    ('不能判斷，因為總動量不守恆', 'cannot be determined, because the total momentum is not conserved')], 'B',
   r'總動量：$0.030(2.0)=0.060=0.030(1.0)+0.010(3.0)$，守恆。總動能：碰撞前 $\dfrac{1}{2}(0.030)(2.0)^2=0.060$ J；碰撞後 $\dfrac{1}{2}(0.030)(1.0)^2+\dfrac{1}{2}(0.010)(3.0)^2=0.015+0.045=0.060$ J，總動能不變，是彈性碰撞。A、C：只看一件物體的動能或速率，沒有考慮 B 得到的動能。',
   r'Total momentum: $0.030(2.0)=0.060=0.030(1.0)+0.010(3.0)$, conserved. Total KE: before $\dfrac{1}{2}(0.030)(2.0)^2=0.060$ J; after $\dfrac{1}{2}(0.030)(1.0)^2+\dfrac{1}{2}(0.010)(3.0)^2=0.015+0.045=0.060$ J. The total KE is unchanged, so the collision is elastic. A, C: only one object is considered; the KE gained by B is ignored.')

# K5 中：相同質量黏合，損失百分比
mc(2, r'在一條水平氣軌上，一架滑車撞向一架相同的靜止滑車，碰撞後兩車黏在一起。摩擦力可略去不計。碰撞中損失了原有動能的百分之幾？',
   r'On a horizontal air track, a glider hits an identical stationary glider and they stick together. Friction is negligible. What percentage of the original kinetic energy is lost in the collision?',
   '50%', ['25%', '75%', '0%'], 'C',
   r'$mu=2mv$，$v=\dfrac{u}{2}$。碰撞後 KE $=\dfrac{1}{2}(2m)\left(\dfrac{u}{2}\right)^2=\dfrac{1}{4}mu^2$，即原有 $\dfrac{1}{2}mu^2$ 的一半，損失 50\%。A：誤以為速率減半時動能剩 75\%；B：誤以為動能變為原來的 $\dfrac{1}{4}$（漏了質量加倍）；D：誤以為動量守恆便沒有動能損失。',
   r'$mu=2mv$, $v=\dfrac{u}{2}$. KE after $=\dfrac{1}{2}(2m)\left(\dfrac{u}{2}\right)^2=\dfrac{1}{4}mu^2$, which is half of the original $\dfrac{1}{2}mu^2$, so 50\% is lost. A: it is wrongly thought that 75\% remains; B: the KE is wrongly taken as $\dfrac{1}{4}$ of the original (the doubled mass is forgotten); D: it is wrongly thought that conserved momentum means no loss of KE.')

# K6 難：m 撞 3m（靜止）黏合
mc(3, r'一架質量為 $m$ 的玩具車以速率 $u$ 撞向一架質量為 $3m$ 的靜止玩具車，碰撞後兩車扣在一起。摩擦力可略去不計。碰撞中損失的動能佔原有動能的百分之幾？',
   r'A toy car of mass $m$ moving at speed $u$ hits a stationary toy car of mass $3m$, and the two cars lock together. Friction is negligible. What percentage of the original kinetic energy is lost in the collision?',
   '75%', ['25%', '50%', '94%'], 'A',
   r'$mu=4mv$，$v=\dfrac{u}{4}$。碰撞後 KE $=\dfrac{1}{2}(4m)\left(\dfrac{u}{4}\right)^2=\dfrac{1}{4}\left(\dfrac{1}{2}mu^2\right)$，剩 25\%，損失 75\%。B：把剩下的百分比當作損失；C：只套用相同質量的結果；D：漏了質量變為 $4m$，以為動能剩 $\left(\dfrac{1}{4}\right)^2\approx6\%$。',
   r'$mu=4mv$, $v=\dfrac{u}{4}$. KE after $=\dfrac{1}{2}(4m)\left(\dfrac{u}{4}\right)^2=\dfrac{1}{4}\left(\dfrac{1}{2}mu^2\right)$, so 25\% remains and 75\% is lost. B: the remaining percentage is taken as the loss; C: the result for equal masses is used; D: the mass $4m$ is forgotten, so the KE is wrongly thought to drop to $\left(\dfrac{1}{4}\right)^2\approx6\%$.')

# K7 難：哪一組碰撞後速度可能
opts = [('A：$+3.0$ %s，B：$+1.5$ %s' % (MS, MS), 'A: $+3.0$ %s, B: $+1.5$ %s' % (MS, MS)),
        ('A：$-4.0$ %s，B：$+5.0$ %s' % (MS, MS), 'A: $-4.0$ %s, B: $+5.0$ %s' % (MS, MS)),
        ('A：$0$，B：$+2.0$ %s' % MS, 'A: $0$, B: $+2.0$ %s' % MS)]
mc(3, r'在光滑的水平面上，質量為 1.0 kg 的球 A 以 6.0 %s 撞向質量為 2.0 kg 的靜止球 B。取 A 原來的運動方向為正。下列哪一組可能是剛碰撞後 A 和 B 的速度？' % MS,
   r'On a smooth horizontal surface, ball A of mass 1.0 kg moving at 6.0 %s hits a stationary ball B of mass 2.0 kg. Take the original direction of motion of A as positive. Which of the following could be the velocities of A and B just after the collision?' % MS,
   ('A：$-2.0$ %s，B：$+4.0$ %s' % (MS, MS), 'A: $-2.0$ %s, B: $+4.0$ %s' % (MS, MS)), opts, 'D',
   r'碰撞前：$p=6.0$ kg m s$^{-1}$，KE $=18$ J。D：$p=-2.0+8.0=6.0$，KE $=2.0+16=18$ J，可能（彈性碰撞）。A：$p=3.0+3.0=6.0$，但 A 在 B 後面而速度較大，即 A 要穿過 B，不可能；B：$p=-4.0+10=6.0$，但 KE $=8.0+25=33$ J $>18$ J，不可能；C：$p=4.0\neq6.0$，動量不守恆。',
   r'Before: $p=6.0$ kg m s$^{-1}$, KE $=18$ J. D: $p=-2.0+8.0=6.0$, KE $=2.0+16=18$ J, possible (an elastic collision). A: $p=3.0+3.0=6.0$, but A is behind B and moves faster, so A would have to pass through B, impossible; B: $p=-4.0+10=6.0$, but KE $=8.0+25=33$ J $>18$ J, impossible; C: $p=4.0\neq6.0$, momentum not conserved.')

# K8 易：完全非彈性碰撞
mst(1, r'兩件物體在光滑的水平面上發生完全非彈性碰撞（碰撞後黏在一起）。以下哪些陳述必定正確？\\(1) 碰撞後兩件物體以相同的速度運動。\\(2) 碰撞後兩件物體的總動能為零。\\(3) 兩件物體的總動量守恆。',
    r'Two objects have a completely inelastic collision (they stick together) on a smooth horizontal surface. Which of the following statements must be correct?\\(1) The two objects move with the same velocity after the collision.\\(2) The total kinetic energy of the objects after the collision is zero.\\(3) The total momentum of the objects is conserved.',
    '13', ['1', '2', '23'], 'B',
   r'(1)：黏在一起即以共同速度運動。(3)：沒有外力，總動量守恆。(2)：除非總動量為零（例如質量和速率相同、相向而撞），否則黏合後仍會運動，總動能不為零。',
   r'(1): sticking together means moving with a common velocity. (3): no external force, so the total momentum is conserved. (2): unless the total momentum is zero (e.g. equal masses colliding head-on at equal speeds), the combined body still moves, so its KE is not zero.')

# K9 中：撞擊後彈簧釋放，動能增加
mc(2, r'小車 X 前端有一條被壓縮並鎖住的彈簧。X 撞向靜止的小車 Y 時，鎖扣鬆開，彈簧伸展。量度發現碰撞後兩車的總動能比碰撞前大，而總動量不變。以下哪項最能解釋這結果？',
   r'Trolley X carries a compressed spring which is locked at its front end. When X hits a stationary trolley Y, the lock is released and the spring extends. Measurements show that the total kinetic energy of the trolleys after the collision is larger than before, while the total momentum is unchanged. Which of the following best explains this?',
   ('彈簧儲存的能量轉變成小車的動能。', 'The energy stored in the spring is converted into kinetic energy of the trolleys.'),
   [('這次碰撞是彈性碰撞，所以總動能增加。', 'The collision is elastic, so the total kinetic energy increases.'),
    ('彈簧對兩車的力是外力，所以總動能增加。', 'The forces of the spring on the trolleys are external forces, so the total kinetic energy increases.'),
    ('量度一定有錯誤，因為碰撞後總動能不可能增加。', 'The measurements must be wrong, because the total kinetic energy can never increase after a collision.')], 'A',
   r'彈簧的力是兩車之間的內力，總動量仍守恆。被壓縮的彈簧儲有能量，鬆開後轉變成動能，所以總動能可以增加（類似爆炸）。B：彈性碰撞的總動能不變，不會增加；C：彈簧屬於系統，是內力；D：若有儲存的能量釋放，總動能可以增加。',
   r'The spring force is an internal force between the trolleys, so the total momentum is still conserved. The compressed spring stores energy, which is converted into kinetic energy when released, so the total KE can increase (like an explosion). B: in an elastic collision the total KE stays the same; it does not increase; C: the spring is part of the system, so its forces are internal; D: the total KE can increase if stored energy is released.')

# K10 中：反彈高度求動能損失百分比
h1, h2 = 1.80, 1.35
f = 1 - h2 / h1
fs = 1 - math.sqrt(h2 / h1)
mc(2, r'一個球從硬地面上方 1.80 m 處由靜止釋放，撞地後反彈至 1.35 m 高。空氣阻力可略去不計。球在撞地時損失了原有動能的百分之幾？',
   r'A ball is released from rest 1.80 m above a hard floor. After hitting the floor it rebounds to a height of 1.35 m. Air resistance is negligible. What percentage of its kinetic energy does the ball lose in hitting the floor?',
   '%s%%' % sf(f * 100, 2), ['%s%%' % sf((1 - f) * 100, 2), '%s%%' % sf(fs * 100, 2), '%s%%' % sf((1 - fs) * 100, 2)], 'C',
   r'剛撞地前 KE $=mgh_1$，剛反彈後 KE $=mgh_2$。損失的比例 $=\dfrac{h_1-h_2}{h_1}=\dfrac{1.80-1.35}{1.80}=%s\%%$。A：剩下的比例；B：速率減少的百分比（速率比 $=\sqrt{0.75}=0.87$）；D：速率剩下的百分比。' % sf(f * 100, 2),
   r'KE just before impact $=mgh_1$; KE just after rebound $=mgh_2$. Fraction lost $=\dfrac{h_1-h_2}{h_1}=\dfrac{1.80-1.35}{1.80}=%s\%%$. A: the fraction remaining; B: the percentage decrease in speed (speed ratio $=\sqrt{0.75}=0.87$); D: the percentage of speed remaining.' % sf(f * 100, 2))

# K11 中：桌球正碰（彈性）
mc(2, r'在桌球枱上，母球以 2.0 %s 正面撞向一個靜止的、質量相同的目標球。假設這是一次彈性碰撞，而球枱的摩擦力可略去不計。剛碰撞後兩個球的速度是多少？' % MS,
   r'On a snooker table, the cue ball moving at 2.0 %s hits head-on a stationary object ball of the same mass. Assume the collision is elastic and friction from the table is negligible. What are the velocities of the two balls just after the collision?' % MS,
   ('母球：0；目標球：2.0 %s，沿母球原來的方向' % MS, 'cue ball: 0; object ball: 2.0 %s in the original direction of the cue ball' % MS),
   [('兩球都以 1.0 %s 沿母球原來的方向運動' % MS, 'both balls move at 1.0 %s in the original direction of the cue ball' % MS),
    ('母球以 2.0 %s 反彈；目標球：0' % MS, 'cue ball rebounds at 2.0 %s; object ball: 0' % MS),
    ('母球以 1.0 %s 反彈；目標球：1.0 %s，沿母球原來的方向' % (MS, MS), 'cue ball rebounds at 1.0 %s; object ball: 1.0 %s in the original direction of the cue ball' % (MS, MS))], 'C',
   r'C：$p$ 和 KE 都與碰撞前相同（$p=2.0m$，KE $=2.0m$），符合彈性碰撞。A：動量守恆但 KE 只剩一半，是非彈性（黏合）；B：$p=-2.0m$，動量不守恆；D：$p=0$，動量不守恆。',
   r'C: both $p$ and KE equal their values before the collision ($p=2.0m$, KE $=2.0m$), as required for an elastic collision. A: momentum is conserved but only half the KE remains, so it is inelastic (like sticking together); B: $p=-2.0m$, momentum not conserved; D: $p=0$, momentum not conserved.')

# K12 中：相向黏合，損失動能
m1, u1, m2, u2 = 1.5, 4.0, 0.5, -2.0
vc = (m1 * u1 + m2 * u2) / (m1 + m2)
L = KE(m1, u1) + KE(m2, u2) - KE(m1 + m2, vc)
vw = (m1 * u1 - m2 * u2) / (m1 + m2)
Lw = KE(m1, u1) + KE(m2, u2) - KE(m1 + m2, vw)
mc(2, r'在光滑的水平面上，質量為 1.5 kg 的方塊以 4.0 %s 向右運動，與以 2.0 %s 向左運動、質量為 0.50 kg 的方塊迎頭相撞，碰撞後兩者黏在一起。碰撞中損失的動能是多少？' % (MS, MS),
   r'On a smooth horizontal surface, a block of mass 1.5 kg moving to the right at 4.0 %s collides head-on with a block of mass 0.50 kg moving to the left at 2.0 %s. The blocks stick together after the collision. How much kinetic energy is lost in the collision?' % (MS, MS),
   sf(L, 3) + ' J', [sf(Lw, 2) + ' J', '13 J', sf(KE(m1 + m2, vc), 3) + ' J'], 'D',
   r'取向右為正：$v=\dfrac{(1.5)(4.0)+(0.50)(-2.0)}{2.0}=%s$ %s。碰撞前 KE $=12+1.0=13$ J；碰撞後 KE $=\dfrac{1}{2}(2.0)(%s)^2=%s$ J；損失 $%s$ J。A：把兩塊當作同向運動（$v=3.5$ %s）；B：碰撞前的總動能；C：碰撞後的動能。' % (sf(vc, 2), MS, sf(vc, 2), sf(KE(m1 + m2, vc), 3), sf(L, 3), MS),
   r'Taking rightwards as positive: $v=\dfrac{(1.5)(4.0)+(0.50)(-2.0)}{2.0}=%s$ %s. KE before $=12+1.0=13$ J; KE after $=\dfrac{1}{2}(2.0)(%s)^2=%s$ J; loss $=%s$ J. A: the blocks are wrongly taken as moving in the same direction ($v=3.5$ %s); B: the total KE before; C: the KE after.' % (sf(vc, 2), MS, sf(vc, 2), sf(KE(m1 + m2, vc), 3), sf(L, 3), MS))
ok(L, 6.75)

# K13 難：追尾黏合，損失動能
m1, u1, m2, u2 = 1000.0, 20.0, 1500.0, 15.0
vc = (m1 * u1 + m2 * u2) / (m1 + m2)
K0 = KE(m1, u1) + KE(m2, u2)
L = K0 - KE(m1 + m2, vc)
L2 = KE(m1, u1) - KE(m1 + m2, m1 * u1 / (m1 + m2))
mc(3, r'在一條筆直的水平路上，一架質量為 1000 kg、以 20 %s 行駛的汽車從後撞向一架質量為 1500 kg、以 15 %s 同向行駛的汽車，兩車扣在一起。碰撞期間的摩擦力可略去不計。碰撞中損失的動能是多少？' % (MS, MS),
   r'On a straight horizontal road, a car of mass 1000 kg moving at 20 %s crashes into the back of a car of mass 1500 kg moving at 15 %s in the same direction, and the two cars lock together. Friction during the collision is negligible. How much kinetic energy is lost in the collision?' % (MS, MS),
   sf(L / 1000, 2) + ' kJ', [sf(L2 / 1000, 3) + ' kJ', sf(KE(m1 + m2, vc) / 1000, 3) + ' kJ', sf(K0 / 1000, 3) + ' kJ'], 'A',
   r'$v=\dfrac{(1000)(20)+(1500)(15)}{2500}=%s$ %s。碰撞前 KE $=200+168.75=368.75$ kJ；碰撞後 KE $=\dfrac{1}{2}(2500)(%s)^2=361.25$ kJ；損失 $%s$ kJ。B：誤把前車當作靜止；C：碰撞後的動能；D：碰撞前的總動能。' % (sf(vc, 2), MS, sf(vc, 2), sf(L / 1000, 2)),
   r'$v=\dfrac{(1000)(20)+(1500)(15)}{2500}=%s$ %s. KE before $=200+168.75=368.75$ kJ; KE after $=\dfrac{1}{2}(2500)(%s)^2=361.25$ kJ; loss $=%s$ kJ. B: the front car is wrongly taken as stationary; C: the KE after; D: the total KE before.' % (sf(vc, 2), MS, sf(vc, 2), sf(L / 1000, 2)))
ok(L, 7500)

# K14 中：彈性碰撞前後的動能（已簡化：不討論接觸期間的動能變化）
mc(2, r'兩個彈性很好的橡膠球在光滑的水平面上發生彈性碰撞。以下哪項陳述正確？',
   r'Two very elastic rubber balls have an elastic collision on a smooth horizontal surface. Which of the following statements is correct?',
   ('碰撞後兩球的總動能與碰撞前相同', 'The total kinetic energy of the balls after the collision is the same as before'),
   [('每個球碰撞後的動能必定與碰撞前相同', 'The kinetic energy of each ball after the collision must be the same as before'),
    ('因為兩球在碰撞時被壓扁，所以碰撞後兩球的總動能必定比碰撞前小', 'Since the balls are squashed during the collision, the total kinetic energy after the collision must be smaller than before'),
    ('碰撞後兩球的總動量比碰撞前大', 'The total momentum of the balls after the collision is larger than before')], 'C',
   r'彈性碰撞的定義是碰撞前後的總動能相同。A：動能可以由一個球轉移到另一個球，每個球的動能一般會改變（例如靜止的球被撞後得到動能）；B：彈性很好的球被壓扁後會完全回復原狀，碰撞後總動能沒有損失；D：沒有外力，總動量守恆。',
   r'By definition, the total KE is the same before and after an elastic collision. A: KE can be transferred from one ball to the other, so the KE of each ball generally changes (e.g. a stationary ball gains KE when hit); B: very elastic balls fully regain their shapes after being squashed, so no KE is lost; D: there is no external force, so the total momentum is conserved.')

# K15 易：最接近彈性的碰撞
mc(1, r'下列哪一種碰撞最接近彈性碰撞？', r'Which of the following collisions is closest to an elastic collision?',
   ('容器內兩粒氣體分子互相碰撞', 'two gas molecules colliding with each other in a container'),
   [('一團濕泥撞向牆壁並黏在牆上', 'a lump of wet clay hitting a wall and sticking to it'),
    ('兩架汽車相撞後扣在一起', 'two cars colliding and locking together'),
    ('一顆子彈射入木塊並留在木塊內', 'a bullet hitting a wooden block and staying inside it')], 'B',
   r'氣體分子之間的碰撞可視為彈性碰撞（分子的總動能不變，所以氣體溫度不會因碰撞而改變）。其餘三項的物體都黏在一起，是完全非彈性碰撞，損失的動能最多。',
   r'Collisions between gas molecules can be treated as elastic (the total KE of the molecules is unchanged, so the temperature of the gas does not change because of the collisions). In the other three cases the objects stick together, which is completely inelastic with the greatest loss of KE.')

# K16 中：氣軌碰撞，損失百分比
mA, u, mB, vA, vB = 0.50, 0.60, 0.25, 0.30, 0.60
ok(mA * u, mA * vA + mB * vB)
K0, K1 = KE(mA, u), KE(mA, vA) + KE(mB, vB)
f = (K0 - K1) / K0
mc(2, r'在一條水平氣軌上，質量為 0.50 kg 的滑車 A 以 0.60 %s 撞向質量為 0.25 kg 的靜止滑車 B。碰撞後 A 以 0.30 %s、B 以 0.60 %s 沿 A 原來的方向運動。碰撞中損失了原有動能的百分之幾？' % (MS, MS, MS),
   r'On a horizontal air track, glider A of mass 0.50 kg moving at 0.60 %s hits a stationary glider B of mass 0.25 kg. After the collision A moves at 0.30 %s and B at 0.60 %s, both in the original direction of A. What percentage of the original kinetic energy is lost in the collision?' % (MS, MS, MS),
   '%s%%' % sf(f * 100, 2), ['%s%%' % sf((1 - f) * 100, 2), '0%', '50%'], 'D',
   r'碰撞前 KE $=\dfrac{1}{2}(0.50)(0.60)^2=0.090$ J；碰撞後 KE $=\dfrac{1}{2}(0.50)(0.30)^2+\dfrac{1}{2}(0.25)(0.60)^2=0.0225+0.045=0.0675$ J。損失 $\dfrac{0.0225}{0.090}=%s\%%$。A：剩下的百分比；B：誤以為 B 的速率與 A 原來的相同便是彈性碰撞；C：只計 A 的速率減半。' % sf(f * 100, 2),
   r'KE before $=\dfrac{1}{2}(0.50)(0.60)^2=0.090$ J; KE after $=\dfrac{1}{2}(0.50)(0.30)^2+\dfrac{1}{2}(0.25)(0.60)^2=0.0225+0.045=0.0675$ J. Loss $=\dfrac{0.0225}{0.090}=%s\%%$. A: the percentage remaining; B: it is wrongly thought to be elastic because B moves at the original speed of A; C: only the halving of the speed of A is considered.' % sf(f * 100, 2))

# K17 難：相同的球相向彈性碰撞
mc(3, r'兩個相同的鋼球 P 和 Q 在光滑的水平面上沿同一直線相向而行，P 的速率為 3.0 %s，Q 的速率為 1.0 %s，兩球發生彈性正碰。取 P 原來的運動方向為正。下列哪一組是剛碰撞後 P 和 Q 的速度？' % (MS, MS),
   r'Two identical steel balls P and Q move towards each other along the same straight line on a smooth horizontal surface. The speed of P is 3.0 %s and that of Q is 1.0 %s. They have an elastic head-on collision. Take the original direction of motion of P as positive. Which of the following gives the velocities of P and Q just after the collision?' % (MS, MS),
   ('P：$-1.0$ %s，Q：$+3.0$ %s' % (MS, MS), 'P: $-1.0$ %s, Q: $+3.0$ %s' % (MS, MS)),
   [('P：$-3.0$ %s，Q：$+1.0$ %s' % (MS, MS), 'P: $-3.0$ %s, Q: $+1.0$ %s' % (MS, MS)),
    ('P：$+1.0$ %s，Q：$+1.0$ %s' % (MS, MS), 'P: $+1.0$ %s, Q: $+1.0$ %s' % (MS, MS)),
    ('P：$0$，Q：$+2.0$ %s' % MS, 'P: $0$, Q: $+2.0$ %s' % MS)], 'A',
   r'設每球質量為 $m$。碰撞前 $p=3.0m-1.0m=2.0m$，KE $=\dfrac{1}{2}m(9.0+1.0)=5.0m$。A：$p=-1.0m+3.0m=2.0m$，KE $=5.0m$，兩者守恆，正確（兩球交換速度）。B：$p=-2.0m$，動量不守恆；C：動量守恆但 KE $=1.0m$，是非彈性（黏合）；D：動量守恆但 KE $=2.0m$，也是非彈性。',
   r'Let each ball have mass $m$. Before: $p=3.0m-1.0m=2.0m$, KE $=\dfrac{1}{2}m(9.0+1.0)=5.0m$. A: $p=-1.0m+3.0m=2.0m$ and KE $=5.0m$, both conserved, correct (the balls exchange velocities). B: $p=-2.0m$, momentum not conserved; C: momentum conserved but KE $=1.0m$, inelastic (sticking together); D: momentum conserved but KE $=2.0m$, also inelastic.')

# K18 易：非彈性碰撞中守恆的量
mst(1, r'兩件物體在不受外力的情況下發生非彈性碰撞。以下哪些量在碰撞前後保持不變？\\(1) 總動量\\(2) 總能量\\(3) 總動能',
    r'Two objects have an inelastic collision with no external force acting. Which of the following quantities remain(s) unchanged before and after the collision?\\(1) total momentum\\(2) total energy\\(3) total kinetic energy',
    '12', ['1', '13', '123'], 'C',
   r'(1)：沒有外力，總動量守恆。(2)：能量守恆定律在任何情況下都成立，損失的動能只是轉變成內能、聲能等。(3)：非彈性碰撞的總動能減少。',
   r'(1): no external force, so the total momentum is conserved. (2): energy is always conserved; the lost KE is only converted into internal energy, sound, etc. (3): in an inelastic collision the total KE decreases.')

# K19 中：兩團泥膠相向黏合
m1, u1, m2, u2 = 0.30, 5.0, 0.20, -5.0
vc = (m1 * u1 + m2 * u2) / (m1 + m2)
K0 = KE(m1, u1) + KE(m2, u2)
L = K0 - KE(m1 + m2, vc)
mc(2, r'兩團泥膠在半空中沿同一水平直線相向飛行並迎頭相撞，碰撞後黏在一起。一團質量為 0.30 kg，另一團質量為 0.20 kg，碰撞前速率都是 5.0 %s。碰撞時間極短，碰撞期間重力的影響可略去不計。碰撞中損失的動能是多少？' % MS,
   r'Two lumps of putty fly towards each other along the same horizontal line in mid-air, collide head-on and stick together. One lump has mass 0.30 kg and the other 0.20 kg; both have speed 5.0 %s before the collision. The collision time is very short, and the effect of gravity during the collision is negligible. How much kinetic energy is lost in the collision?' % MS,
   sf(L, 2) + ' J', [sf(K0, 3) + ' J', sf(KE(m1 + m2, vc), 2) + ' J', sf(KE(m1, u1) - KE(m2, u2), 2) + ' J'], 'B',
   r'$v=\dfrac{(0.30)(5.0)+(0.20)(-5.0)}{0.50}=%s$ %s。碰撞前 KE $=3.75+2.5=6.25$ J；碰撞後 KE $=\dfrac{1}{2}(0.50)(%s)^2=%s$ J；損失 $%s$ J。A：碰撞前的總動能；C：碰撞後的動能；D：把兩團的動能相減。' % (sf(vc, 2), MS, sf(vc, 2), sf(KE(m1 + m2, vc), 2), sf(L, 2)),
   r'$v=\dfrac{(0.30)(5.0)+(0.20)(-5.0)}{0.50}=%s$ %s. KE before $=3.75+2.5=6.25$ J; KE after $=\dfrac{1}{2}(0.50)(%s)^2=%s$ J; loss $=%s$ J. A: the total KE before; C: the KE after; D: the two KEs are subtracted.' % (sf(vc, 2), MS, sf(vc, 2), sf(KE(m1 + m2, vc), 2), sf(L, 2)))
ok(L, 6.0)

# K20 易：必定是非彈性碰撞
mc(1, r'兩件物體在光滑的水平面上相撞。下列哪一種情況必定是非彈性碰撞？',
   r'Two objects collide on a smooth horizontal surface. In which of the following cases must the collision be inelastic?',
   ('兩件物體碰撞後黏在一起運動', 'The objects stick together and move after the collision'),
   [('其中一件物體碰撞後停下', 'One of the objects stops after the collision'),
    ('兩件物體碰撞後沿相反方向運動', 'The objects move in opposite directions after the collision'),
    ('兩件物體碰撞後的總動量與碰撞前相同', 'The total momentum after the collision is the same as before')], 'D',
   r'黏在一起的碰撞必定損失動能（完全非彈性）。A：例如相同質量的球彈性正碰，撞擊的球會停下，但仍是彈性碰撞；B：彈性碰撞中物體也可能沿相反方向運動；C：任何沒有外力的碰撞總動量都守恆，不能用來判斷。',
   r'A collision in which the objects stick together must lose KE (completely inelastic). A: e.g. in an elastic head-on collision between equal masses the moving ball stops, yet the collision is elastic; B: objects can also move in opposite directions after an elastic collision; C: the total momentum is conserved in every collision with no external force, so this tells nothing.')

# K21 難：衝擊擺，求升起的高度
mb, u, Mk = 0.015, 240.0, 2.985
vc = mb * u / (mb + Mk)
h = vc ** 2 / (2 * G)
hw = KE(mb, u) / ((mb + Mk) * G)
mc(3, r'一顆質量為 0.015 kg 的子彈以 240 %s 水平射入一個以繩懸掛、質量為 2.985 kg 的靜止沙袋，並留在沙袋內，沙袋隨即擺動升起，如下圖所示。空氣阻力可略去不計。%s沙袋升起的最大高度 $h$ 是多少？' % (MS, GG),
   r'A bullet of mass 0.015 kg moving horizontally at 240 %s hits a stationary sandbag of mass 2.985 kg hanging on strings and stays inside it. The sandbag then swings up, as shown in the figure. Air resistance is negligible. %s What is the maximum height $h$ risen by the sandbag?' % (MS, GE),
   sf(h, 3) + ' m', [sf(2 * h, 3) + ' m', sf(hw, 3) + ' m', sf(h / 2, 3) + ' m'], 'B',
   r'碰撞：$(0.015)(240)=(3.00)v$，$v=%s$ %s。上升：$\dfrac{1}{2}(3.00)v^2=(3.00)(9.81)h$，$h=\dfrac{v^2}{2g}=%s$ m。A：漏了 $\dfrac{1}{2}$；C：誤以為子彈的動能全部變成勢能（碰撞中大部分動能已損失）；D：多除了 2。' % (sf(vc, 2), MS, sf(h, 3)),
   r'Collision: $(0.015)(240)=(3.00)v$, $v=%s$ %s. Rising: $\dfrac{1}{2}(3.00)v^2=(3.00)(9.81)h$, $h=\dfrac{v^2}{2g}=%s$ m. A: the $\dfrac{1}{2}$ is missed; C: all the KE of the bullet is wrongly taken to become PE (most of it is lost in the collision); D: wrongly divided by 2 again.' % (sf(vc, 2), MS, sf(h, 3)),
   **figs(pendulum, ('240 %s' % MS, '240 %s' % MS), ('0.015 kg', '0.015 kg'), ('2.985 kg', '2.985 kg')))

# K22 中：衝擊擺，判斷題
mst(2, r'一顆子彈射入一個以繩懸掛的靜止木塊並留在木塊內，木塊隨即擺動升起。空氣阻力可略去不計。以下哪些陳述是正確的？\\(1) 在子彈射入木塊的短暫期間，子彈和木塊的總動量守恆。\\(2) 在子彈射入木塊的短暫期間，子彈和木塊的總動能守恆。\\(3) 在木塊擺動升起期間，木塊（連子彈）的動能和勢能之和保持不變。',
    r'A bullet is fired into a stationary wooden block hanging on strings and stays inside it. The block then swings up. Air resistance is negligible. Which of the following statements is/are correct?\\(1) During the short time when the bullet enters the block, the total momentum of the bullet and the block is conserved.\\(2) During the short time when the bullet enters the block, the total kinetic energy of the bullet and the block is conserved.\\(3) While the block swings up, the sum of the kinetic and potential energies of the block (with the bullet) remains unchanged.',
    '13', ['12', '2', '123'], 'C',
   r'(1)：射入時間極短，水平方向沒有外力，總動量守恆。(2)：子彈留在木塊內，是完全非彈性碰撞，大部分動能變成內能等。(3)：擺動期間只有重力作功（繩的拉力與運動方向垂直），機械能守恆。',
   r'(1): the impact is very short and there is no horizontal external force, so the total momentum is conserved. (2): the bullet stays in the block, a completely inelastic collision; most of the KE becomes internal energy, etc. (3): during the swing only gravity does work (the tension is perpendicular to the motion), so mechanical energy is conserved.')

# K23 中：數據表，哪一次是彈性碰撞
mA, mB, u = 0.40, 0.20, 0.90
trials = [(0.50, 0.80), (0.60, 0.60), (0.30, 1.20), (0.10, 1.60)]
for a_, b_ in trials:
    ok(mA * u, mA * a_ + mB * b_)
K0 = KE(mA, u)
Ks = [KE(mA, a_) + KE(mB, b_) for a_, b_ in trials]
assert abs(Ks[2] - K0) < 1e-12 and Ks[0] < K0 and Ks[1] < K0 and Ks[3] > K0
mc(2, r'在一條水平氣軌上，質量為 0.40 kg 的滑車 A 以 0.90 %s 撞向質量為 0.20 kg 的靜止滑車 B。實驗做了四次，每次用不同的緩衝物料，量得碰撞後兩車的速度如下表（都沿 A 原來的方向）。哪一次是彈性碰撞？' % MS,
   r'On a horizontal air track, glider A of mass 0.40 kg moving at 0.90 %s hits a stationary glider B of mass 0.20 kg. The experiment is done four times with a different buffer material each time. The velocities of the gliders after the collision are shown in the table (all in the original direction of A). In which trial is the collision elastic?' % MS,
   ('實驗 3', 'Trial 3'), [('實驗 1', 'Trial 1'), ('實驗 2', 'Trial 2'), ('實驗 4', 'Trial 4')], 'C',
   r'碰撞前 KE $=\dfrac{1}{2}(0.40)(0.90)^2=0.162$ J。四次的總動量都是 0.36 kg m s$^{-1}$（守恆）。碰撞後總動能：實驗 1：%s J；實驗 2：%s J；實驗 3：%s J；實驗 4：%s J。只有實驗 3 的總動能不變。實驗 1、2 損失動能（實驗 2 兩車速度相同，即黏在一起）；實驗 4 的總動能比碰撞前大，在沒有能量來源下不可能。' % tuple(sf(k, 3) for k in Ks),
   r'KE before $=\dfrac{1}{2}(0.40)(0.90)^2=0.162$ J. The total momentum is 0.36 kg m s$^{-1}$ in all four trials (conserved). Total KE after: Trial 1: %s J; Trial 2: %s J; Trial 3: %s J; Trial 4: %s J. Only in Trial 3 is the total KE unchanged. Trials 1 and 2 lose KE (in Trial 2 the gliders have the same velocity, i.e. they stick together); in Trial 4 the total KE is larger than before, impossible without an energy source.' % tuple(sf(k, 3) for k in Ks),
   **tfig([(('實驗', 'Trial'), ['1', '2', '3', '4']),
           (('A 碰撞後的速度 / %s' % MS, 'velocity of A after / %s' % MS), ['0.50', '0.60', '0.30', '0.10']),
           (('B 碰撞後的速度 / %s' % MS, 'velocity of B after / %s' % MS), ['0.80', '0.60', '1.20', '1.60'])], cw=1.2, hw=5.0))

# K24 中：何時損失動能最多
mc(2, r'兩件物體以指定的初速度在光滑的水平面上相撞。在下列哪一種情況下，碰撞中損失的動能最多？',
   r'Two objects with given initial velocities collide on a smooth horizontal surface. In which of the following cases is the loss of kinetic energy in the collision the greatest?',
   ('兩件物體碰撞後黏在一起', 'The objects stick together after the collision'),
   [('兩件物體發生彈性碰撞', 'The objects have an elastic collision'),
    ('兩件物體碰撞後以相同的速率反彈', 'The objects rebound with equal speeds after the collision'),
    ('較重的物體碰撞後停下', 'The heavier object stops after the collision')], 'D',
   r'總動量守恆，所以碰撞後兩物不可能都停下（除非總動量為零）。當兩物以共同速度運動（黏在一起）時，在總動量不變的條件下總動能最小，所以損失最多。A：彈性碰撞沒有損失動能；B、C：不一定是損失最多的情況。',
   r'The total momentum is conserved, so the objects cannot both stop (unless the total momentum is zero). When they move with a common velocity (stick together), the total KE is the smallest possible for that total momentum, so the loss is the greatest. A: no KE is lost in an elastic collision; B, C: these are not necessarily the cases of greatest loss.')

# K25 易：相同小車，一停一走
m, u = 0.80, 2.5
K = KE(m, u)
mc(1, r'在光滑的水平路軌上，質量為 0.80 kg 的小車 A 以 2.5 %s 撞向一架相同的靜止小車 B。碰撞後 A 停下，B 以 2.5 %s 運動。下列哪項正確？' % (MS, MS),
   r'On a smooth horizontal track, trolley A of mass 0.80 kg moving at 2.5 %s hits an identical stationary trolley B. After the collision A stops and B moves at 2.5 %s. Which of the following is correct?' % (MS, MS),
   ('彈性碰撞；總動能保持 %s J' % sf(K, 2), 'elastic; the total kinetic energy remains %s J' % sf(K, 2)),
   [('非彈性碰撞；A 損失了 %s J 動能' % sf(K, 2), 'inelastic; A loses %s J of kinetic energy' % sf(K, 2)),
    ('彈性碰撞；總動能保持 %s J' % sf(m * u * u, 2), 'elastic; the total kinetic energy remains %s J' % sf(m * u * u, 2)),
    ('非彈性碰撞；總動量減少了', 'inelastic; the total momentum decreases')], 'C',
   r'碰撞前 KE $=\dfrac{1}{2}(0.80)(2.5)^2=%s$ J；碰撞後 KE $=0+\dfrac{1}{2}(0.80)(2.5)^2=%s$ J，總動能不變，是彈性碰撞。A：只看 A，忽略 B 得到的動能；B：漏了 $\dfrac{1}{2}$；D：總動量 $0.80\times2.5=2.0$ kg m s$^{-1}$ 不變。' % (sf(K, 2), sf(K, 2)),
   r'KE before $=\dfrac{1}{2}(0.80)(2.5)^2=%s$ J; KE after $=0+\dfrac{1}{2}(0.80)(2.5)^2=%s$ J. The total KE is unchanged, so the collision is elastic. A: only A is considered; the KE gained by B is ignored; B: the $\dfrac{1}{2}$ is missed; D: the total momentum $0.80\times2.5=2.0$ kg m s$^{-1}$ is unchanged.' % (sf(K, 2), sf(K, 2)))

# K26 中：圖示碰撞，求損失的動能
mA, u, mB, vA, vB = 0.30, 0.50, 0.20, 0.20, 0.45
ok(mA * u, mA * vA + mB * vB)
K0, K1 = KE(mA, u), KE(mA, vA) + KE(mB, vB)
L = K0 - K1
mc(2, r'在一條水平氣軌上，滑車 A 撞向靜止的滑車 B。下圖顯示兩車在碰撞前後的質量和速度。摩擦力可略去不計。碰撞中損失的動能是多少？',
   r'On a horizontal air track, glider A hits a stationary glider B. The figure shows the masses and velocities of the gliders before and after the collision. Friction is negligible. How much kinetic energy is lost in the collision?',
   sf(L, 3) + ' J', [sf(K1, 3) + ' J', sf(KE(mA, u - vA), 3) + ' J', sf(K0, 3) + ' J'], 'B',
   r'碰撞前 KE $=\dfrac{1}{2}(0.30)(0.50)^2=%s$ J；碰撞後 KE $=\dfrac{1}{2}(0.30)(0.20)^2+\dfrac{1}{2}(0.20)(0.45)^2=%s$ J；損失 $%s$ J。A：碰撞後的動能；C：誤用速度改變計算 $\dfrac{1}{2}(0.30)(0.50-0.20)^2$；D：碰撞前的動能。' % (sf(K0, 3), sf(K1, 3), sf(L, 3)),
   r'KE before $=\dfrac{1}{2}(0.30)(0.50)^2=%s$ J; KE after $=\dfrac{1}{2}(0.30)(0.20)^2+\dfrac{1}{2}(0.20)(0.45)^2=%s$ J; loss $=%s$ J. A: the KE after; C: the change in velocity is wrongly used, $\dfrac{1}{2}(0.30)(0.50-0.20)^2$; D: the KE before.' % (sf(K0, 3), sf(K1, 3), sf(L, 3)),
   **sfig([('b', [dict(x=1.6, kind='glider', t='A', m='0.30 kg', v='0.50 ' + MS, d=1), dict(x=5.4, kind='glider', t='B', m='0.20 kg', rest=True)]),
           ('a', [dict(x=1.6, kind='glider', t='A', m='0.30 kg', v='0.20 ' + MS, d=1), dict(x=5.4, kind='glider', t='B', m='0.20 kg', v='0.45 ' + MS, d=1)])],
          x1=0.3, x2=7.3, gk='air'))

# K27 難：已知彈性碰撞及 A 反彈速率，求 B 的質量
mA, u, vA = 0.20, 3.0, -1.0
pB = mA * u - mA * vA
KB = KE(mA, u) - KE(mA, vA)
vB = 2 * KB / pB
mB = pB / vB
ok(mB, 0.40); ok(vB, 2.0)
mc(3, r'在光滑的水平面上，質量為 0.20 kg 的圓盤 A 以 3.0 %s 撞向靜止的圓盤 B，發生彈性正碰。碰撞後 A 以 1.0 %s 沿原路反彈。B 的質量是多少？' % (MS, MS),
   r'On a smooth horizontal surface, puck A of mass 0.20 kg moving at 3.0 %s has an elastic head-on collision with a stationary puck B. After the collision A rebounds along its original path at 1.0 %s. What is the mass of B?' % (MS, MS),
   sf(mB, 2) + ' kg', ['0.20 kg', '0.80 kg', '0.10 kg'], 'D',
   r'動量：$0.20(3.0)=0.20(-1.0)+m_Bv_B$，$m_Bv_B=0.80$。動能：$\dfrac{1}{2}(0.20)(3.0)^2=\dfrac{1}{2}(0.20)(1.0)^2+\dfrac{1}{2}m_Bv_B^2$，$m_Bv_B^2=1.6$。相除得 $v_B=2.0$ %s，$m_B=0.40$ kg。A：誤以為 B 與 A 質量相同（但相同質量的彈性正碰中 A 會停下，不會反彈）；B：誤把 $m_Bv_B=0.80$ 當作質量（以為 $v_B=1.0$ %s）；C：漏了反彈的負號，得 $m_Bv_B=0.40$、$v_B=4.0$ %s、$m_B=0.10$ kg。' % (MS, MS, MS),
   r'Momentum: $0.20(3.0)=0.20(-1.0)+m_Bv_B$, so $m_Bv_B=0.80$. KE: $\dfrac{1}{2}(0.20)(3.0)^2=\dfrac{1}{2}(0.20)(1.0)^2+\dfrac{1}{2}m_Bv_B^2$, so $m_Bv_B^2=1.6$. Dividing gives $v_B=2.0$ %s and $m_B=0.40$ kg. A: B is wrongly assumed to have the same mass as A (but in an elastic head-on collision between equal masses A would stop, not rebound); B: $m_Bv_B=0.80$ is wrongly taken as the mass (as if $v_B=1.0$ %s); C: the negative sign for the rebound is missed, giving $m_Bv_B=0.40$, $v_B=4.0$ %s and $m_B=0.10$ kg.' % (MS, MS, MS))

# K28 易：排球撞地損失的動能
m, u1, u2 = 0.27, 8.0, 6.0
L = KE(m, u1) - KE(m, u2)
mc(1, r'一個質量為 0.27 kg 的排球以 8.0 %s 豎直撞向地面，然後以 6.0 %s 豎直反彈。排球在撞擊中損失的動能是多少？' % (MS, MS),
   r'A volleyball of mass 0.27 kg hits the floor vertically at 8.0 %s and rebounds vertically at 6.0 %s. How much kinetic energy does the volleyball lose in the impact?' % (MS, MS),
   sf(L, 3) + ' J', [sf(KE(m, u1 - u2), 3) + ' J', sf(KE(m, u1), 3) + ' J', sf(KE(m, u1 + u2), 3) + ' J'], 'A',
   r'損失 $=\dfrac{1}{2}(0.27)(8.0^2-6.0^2)=%s$ J。B：誤用 $\dfrac{1}{2}m(u-v)^2$；C：碰撞前的動能；D：誤用速度改變的量值 $\dfrac{1}{2}m(8.0+6.0)^2$（動能是純量，與方向無關）。' % sf(L, 3),
   r'Loss $=\dfrac{1}{2}(0.27)(8.0^2-6.0^2)=%s$ J. B: $\dfrac{1}{2}m(u-v)^2$ is wrongly used; C: the KE before; D: the magnitude of the change in velocity is wrongly used, $\dfrac{1}{2}m(8.0+6.0)^2$ (KE is a scalar and does not depend on direction).' % sf(L, 3))

# K29 易：彈性碰撞的判斷題
mst(1, r'兩件物體在不受外力的情況下發生彈性碰撞。以下哪些陳述必定正確？\\(1) 碰撞前後兩件物體的總動能相同。\\(2) 碰撞前後每件物體的動能都保持不變。\\(3) 碰撞前後兩件物體的總動量相同。',
    r'Two objects have an elastic collision with no external force acting. Which of the following statements must be correct?\\(1) The total kinetic energy of the objects is the same before and after the collision.\\(2) The kinetic energy of each object is unchanged by the collision.\\(3) The total momentum of the objects is the same before and after the collision.',
    '13', ['1', '12', '123'], 'B',
   r'(1)：彈性碰撞的定義。(3)：沒有外力，總動量守恆。(2)：一般而言動能會由一件物體轉移到另一件，例如靜止的物體被撞後得到動能。',
   r'(1): the definition of an elastic collision. (3): no external force, so the total momentum is conserved. (2): in general KE is transferred from one object to the other, e.g. a stationary object gains KE when hit.')

# K30 難：子彈射入固定木塊，溫度上升
m, u, c = 0.010, 300.0, 130.0
dT = 0.5 * KE(m, u) / (m * c)
mc(3, r'一顆質量為 0.010 kg 的鉛子彈以 300 %s 射入一塊固定的木塊並停下。假設損失的動能全部變成內能，其中一半被子彈吸收。鉛的比熱容為 130 J kg$^{-1}$ $^\circ$C$^{-1}$。子彈的溫度上升多少？' % MS,
   r'A lead bullet of mass 0.010 kg moving at 300 %s hits a fixed wooden block and stops. Assume that all the kinetic energy lost becomes internal energy, and half of it is absorbed by the bullet. The specific heat capacity of lead is 130 J kg$^{-1}$ $^\circ$C$^{-1}$. What is the rise in temperature of the bullet?' % MS,
   sf(dT, 3) + r' $^\circ$C', [sf(2 * dT, 3) + r' $^\circ$C', sf(dT / 2, 3) + r' $^\circ$C', sf(0.5 * m * u / (m * c), 3) + r' $^\circ$C'], 'C',
   r'KE $=\dfrac{1}{2}(0.010)(300)^2=450$ J；子彈吸收 225 J。$225=(0.010)(130)\Delta T$，$\Delta T=%s$ $^\circ$C。A：把 450 J 全部計入子彈；B：多除了 2；D：誤用動量 $mu$ 代替動能。' % sf(dT, 3),
   r'KE $=\dfrac{1}{2}(0.010)(300)^2=450$ J; the bullet absorbs 225 J. $225=(0.010)(130)\Delta T$, $\Delta T=%s$ $^\circ$C. A: all 450 J is taken to go into the bullet; B: wrongly divided by 2 again; D: the momentum $mu$ is wrongly used instead of the KE.' % sf(dT, 3))
ok(dT, 225 / 1.3)

# K31 難：由損失的動能求被撞車的質量
m1, u, L = 1200.0, 10.0, 24000.0
K0 = KE(m1, u)
Mt = (m1 * u) ** 2 / (2 * (K0 - L))
M2 = Mt - m1
ok(M2, 800)
mc(3, r'一架質量為 1200 kg 的汽車以 10 %s 撞向一架靜止的汽車，兩車扣在一起。碰撞期間路面的摩擦力可略去不計。碰撞中損失了 24 kJ 動能。被撞汽車的質量是多少？' % MS,
   r'A car of mass 1200 kg moving at 10 %s crashes into a stationary car and the two cars lock together. Friction from the road during the collision is negligible. 24 kJ of kinetic energy is lost in the collision. What is the mass of the stationary car?' % MS,
   sf(M2, 2) + ' kg', [sf(Mt, 2) + ' kg', sf(m1 * K0 / L - m1, 2) + ' kg', sf(m1 * L / K0, 2) + ' kg'], 'D',
   r'碰撞前 KE $=\dfrac{1}{2}(1200)(10)^2=60$ kJ，碰撞後 KE $=36$ kJ。總動量 $=1.2\times10^{4}$ kg m s$^{-1}$，碰撞後 KE $=\dfrac{p^2}{2(1200+M)}=36000$，$1200+M=2000$，$M=800$ kg。A：忘記減去 1200 kg；B：誤把損失比例 $\dfrac{24}{60}$ 當作 $\dfrac{1200}{1200+M}$；C：誤以為 $M=0.4\times1200$。',
   r'KE before $=\dfrac{1}{2}(1200)(10)^2=60$ kJ, KE after $=36$ kJ. Total momentum $=1.2\times10^{4}$ kg m s$^{-1}$, and KE after $=\dfrac{p^2}{2(1200+M)}=36000$, so $1200+M=2000$ and $M=800$ kg. A: 1200 kg is not subtracted; B: the fraction lost $\dfrac{24}{60}$ is wrongly equated to $\dfrac{1200}{1200+M}$; C: $M$ is wrongly taken as $0.4\times1200$.')

# K32 中：x–t 圖判斷碰撞類別（質量相同）
lines = [([(0, 0), (1.0, 0.40), (2.0, 0.40)], 'very thick'), ([(0, 0.40), (1.0, 0.40), (2.0, 0.80)], 'very thick,dashed')]
mc(2, r'在一條水平氣軌上，滑車 P 撞向一架相同的靜止滑車 Q。下圖顯示兩車的位移 $x$ 隨時間 $t$ 的變化（P：實線；Q：虛線）。下列哪項正確描述這次碰撞？',
   r'On a horizontal air track, glider P hits an identical stationary glider Q. The graph shows the variation of the displacement $x$ of the gliders with time $t$ (P: solid line; Q: dashed line). Which of the following correctly describes the collision?',
   ('彈性碰撞：P 停下，Q 以 P 原來的速度運動', 'elastic: P stops and Q moves with the original velocity of P'),
   [('非彈性碰撞：P 停下，失去了全部動能', 'inelastic: P stops and loses all its kinetic energy'),
    ('非彈性碰撞：兩車黏在一起運動', 'inelastic: the gliders stick together and move'),
    ('彈性碰撞：兩車以相同速度運動', 'elastic: the gliders move with the same velocity')], 'A',
   r'由圖：碰撞前 P 的速度 $=\dfrac{0.40}{1.0}=0.40$ %s；碰撞後 P 的線水平（停下），Q 的速度 $=\dfrac{0.80-0.40}{1.0}=0.40$ %s。兩車質量相同，總動量和總動能都不變，是彈性碰撞。B：P 的動能轉移給 Q，沒有損失；C、D：碰撞後兩條線並不重疊，兩車沒有以相同速度運動。' % (MS, MS),
   r'From the graph: before the collision, velocity of P $=\dfrac{0.40}{1.0}=0.40$ %s; after it, the line of P is horizontal (P stops) and velocity of Q $=\dfrac{0.80-0.40}{1.0}=0.40$ %s. With equal masses, both the total momentum and the total KE are unchanged, so the collision is elastic. B: the KE of P is transferred to Q, not lost; C, D: the lines do not coincide after the collision, so the gliders do not move with the same velocity.' % (MS, MS),
   **gfig(2.0, 0, 0.9, 0.2, 0.1, lines, xlab='$t$ / s', ylab='$x$ / m', xl=2, yl=2,
          labs=[(0.5, 0.20, 'P', 'above left'), (0.5, 0.40, 'Q', 'above'), (1.6, 0.40, 'P', 'below'), (1.6, 0.64, 'Q', 'above left')]))

# K33 易：相同質量、相同速率相向黏合
mc(1, r'兩架相同的碰碰車以相同的速率相向而行，迎頭相撞後扣在一起。地面的摩擦力可略去不計。碰撞中損失了原有總動能的百分之幾？',
   r'Two identical dodgem cars move towards each other at the same speed, collide head-on and lock together. Friction from the ground is negligible. What percentage of the original total kinetic energy is lost in the collision?',
   '100%', ['0%', '25%', '50%'], 'B',
   r'碰撞前總動量 $=mu+m(-u)=0$，所以碰撞後兩車靜止，總動能為零，全部動能（100\%）損失。A：誤以為動量守恆便沒有動能損失；C、D：套用了其中一車靜止時的結果。',
   r'Total momentum before $=mu+m(-u)=0$, so the cars are at rest after the collision. The total KE becomes zero, so all (100\%) of the KE is lost. A: it is wrongly thought that conserved momentum means no loss of KE; C, D: results for a collision with one car at rest are used.')


# =====================================================================
# 彈性與非彈性碰撞 coll —— SQ 20
# =====================================================================
T = 'coll'

# KS1 中：相向碰撞，求 vY 及判斷類別
mX, uX, mY, uY, vX = 1.2, 0.50, 0.80, -0.30, -0.10
vY = (mX * uX + mY * uY - mX * vX) / mY
K0 = KE(mX, uX) + KE(mY, uY)
K1 = KE(mX, vX) + KE(mY, vY)
ok(vY, 0.60)
sq(2, r'兩架小車 X 和 Y 在一條光滑的水平路軌上相向而行並相撞。圖 1 顯示兩車碰撞前的速度及碰撞後 X 的速度。取向右為正。',
   r'Two trolleys X and Y move towards each other on a smooth horizontal track and collide. Figure 1 shows the velocities of the trolleys before the collision and the velocity of X after the collision. Take rightwards as positive.',
   [P(2, 3, r'求碰撞後 Y 的速度。', r'Find the velocity of Y after the collision.',
      r'$(1.2)(0.50)+(0.80)(-0.30)=(1.2)(-0.10)+0.80v_Y$ \quad 1M\\$v_Y=+%s$ %s（向右） \quad 1A' % (sf(vY, 2), MS),
      r'$(1.2)(0.50)+(0.80)(-0.30)=(1.2)(-0.10)+0.80v_Y$ \quad 1M\\$v_Y=+%s$ %s (to the right) \quad 1A' % (sf(vY, 2), MS), '1M+1A'),
    P(3, 4, r'判斷這次碰撞是否彈性碰撞。寫出計算。', r'Determine whether the collision is elastic. Show your working.',
      r'碰撞前 KE $=\dfrac{1}{2}(1.2)(0.50)^2+\dfrac{1}{2}(0.80)(0.30)^2=%s$ J \quad 1M\\碰撞後 KE $=\dfrac{1}{2}(1.2)(0.10)^2+\dfrac{1}{2}(0.80)(%s)^2=%s$ J \quad 1A\\總動能減少，所以是非彈性碰撞 \quad 1' % (sf(K0, 3), sf(vY, 2), sf(K1, 3)),
      r'KE before $=\dfrac{1}{2}(1.2)(0.50)^2+\dfrac{1}{2}(0.80)(0.30)^2=%s$ J \quad 1M\\KE after $=\dfrac{1}{2}(1.2)(0.10)^2+\dfrac{1}{2}(0.80)(%s)^2=%s$ J \quad 1A\\The total KE decreases, so the collision is inelastic. \quad 1' % (sf(K0, 3), sf(vY, 2), sf(K1, 3)), '1M+1A+1')],
   cap_zh='圖 1', cap_en='Figure 1',
   **sfig([('b', [dict(x=1.6, t='X', m='1.2 kg', v='0.50 ' + MS, d=1), dict(x=5.6, t='Y', m='0.80 kg', v='0.30 ' + MS, d=-1)]),
           ('a', [dict(x=1.6, t='X', m='1.2 kg', v='0.10 ' + MS, d=-1), dict(x=5.6, t='Y', m='0.80 kg')])], x1=0.3, x2=7.3))

# KS2 中：三種緩衝物料，數據表
mA = mB = 0.20
runs = [('彈簧片', 'spring buffer', 0.50, 0.00, 0.49), ('魔術貼', 'Velcro', 0.50, 0.25, 0.25), ('橡膠片', 'rubber pad', 0.60, 0.10, 0.50)]
for r in runs:
    ok(mA * r[2], mA * r[3] + mB * r[4], 0.03)
Kb = [KE(mA, r[2]) for r in runs]
Ka = [KE(mA, r[3]) + KE(mB, r[4]) for r in runs]
sq(2, r'在一條水平氣軌上，質量為 0.20 kg 的滑車 A 撞向一架相同的靜止滑車 B。兩車之間每次裝上不同的緩衝物料，用光電門量得 A 碰撞前的速率 $u$ 及兩車碰撞後的速率 $v_A$、$v_B$（都沿 A 原來的方向），結果如表 1 所示。',
   r'On a horizontal air track, glider A of mass 0.20 kg hits an identical stationary glider B. A different buffer material is fitted between the gliders each time. Light gates are used to measure the speed $u$ of A before the collision and the speeds $v_A$ and $v_B$ of the gliders after the collision (all in the original direction of A). The results are shown in Table 1.',
   [P(3, 5, r'計算每次實驗中碰撞前和碰撞後的總動能。', r'Calculate the total kinetic energy before and after the collision in each trial.',
      r'碰撞前：%s J、%s J、%s J \quad 1A\\碰撞後：%s J、%s J、%s J \quad 2A（每錯一個扣 1 分）' % (sf(Kb[0], 3), sf(Kb[1], 3), sf(Kb[2], 3), sf(Ka[0], 3), sf(Ka[1], 3), sf(Ka[2], 3)),
      r'Before: %s J, %s J, %s J \quad 1A\\After: %s J, %s J, %s J \quad 2A (deduct 1 mark for each mistake)' % (sf(Kb[0], 3), sf(Kb[1], 3), sf(Kb[2], 3), sf(Ka[0], 3), sf(Ka[1], 3), sf(Ka[2], 3)), '3A'),
    P(1, 2, r'哪一種物料令碰撞最接近彈性碰撞？', r'Which material makes the collision closest to elastic?',
      r'彈簧片（碰撞後總動能幾乎不變） \quad 1', r'The spring buffer (the total KE is almost unchanged). \quad 1', '1'),
    P(2, 3, r'用魔術貼時，損失了原有動能的百分之幾？損失的動能主要變成甚麼形式的能量？', r'With Velcro, what percentage of the original KE is lost? Into what form of energy is the lost KE mainly converted?',
      r'$\dfrac{%s-%s}{%s}=%s\%%$ \quad 1A\\主要變成內能（及聲能） \quad 1' % (sf(Kb[1], 3), sf(Ka[1], 3), sf(Kb[1], 3), sf((Kb[1] - Ka[1]) / Kb[1] * 100, 2)),
      r'$\dfrac{%s-%s}{%s}=%s\%%$ \quad 1A\\Mainly internal energy (and sound). \quad 1' % (sf(Kb[1], 3), sf(Ka[1], 3), sf(Kb[1], 3), sf((Kb[1] - Ka[1]) / Kb[1] * 100, 2)), '1A+1')],
   cap_zh='表 1', cap_en='Table 1',
   **tfig([(('物料', 'material'), [(r[0], r[1]) for r in runs]),
           (('$u$ / %s' % MS, '$u$ / %s' % MS), ['%.2f' % r[2] for r in runs]),
           (('$v_A$ / %s' % MS, '$v_A$ / %s' % MS), ['%.2f' % r[3] for r in runs]),
           (('$v_B$ / %s' % MS, '$v_B$ / %s' % MS), ['%.2f' % r[4] for r in runs])], cw=2.4, hw=2.6))

# KS3 難：衝擊擺求彈丸速率
mp, Mk, h = 0.0050, 0.495, 0.046
vb = math.sqrt(2 * G * h)
up = vb * (mp + Mk) / mp
K0, K1 = KE(mp, up), KE(mp + Mk, vb)
sq(3, r'圖 1 顯示用來量度氣槍彈丸速率的裝置。一顆質量為 0.0050 kg 的彈丸水平射入一個以兩條平行繩懸掛、質量為 0.495 kg 的靜止木塊，並留在木塊內。木塊隨即擺動，最多升起 4.6 cm。空氣阻力可略去不計。%s' % GG,
   r'Figure 1 shows a set-up for measuring the speed of an air-gun pellet. A pellet of mass 0.0050 kg is fired horizontally into a stationary wooden block of mass 0.495 kg hanging on two parallel strings and stays in it. The block then swings and rises by at most 4.6 cm. Air resistance is negligible. %s' % GE,
   [P(2, 3, r'求木塊（連彈丸）剛被射中後的速率。', r'Find the speed of the block (with the pellet) just after the impact.',
      r'$\dfrac{1}{2}Mv^2=Mgh$，$v=\sqrt{2(9.81)(0.046)}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vb, 3), MS),
      r'$\dfrac{1}{2}Mv^2=Mgh$, $v=\sqrt{2(9.81)(0.046)}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vb, 3), MS), '1M+1A'),
    P(2, 3, r'求彈丸射入木塊前的速率。', r'Find the speed of the pellet before it enters the block.',
      r'$(0.0050)u=(0.500)(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vb, 3), sf(up, 3), MS),
      r'$(0.0050)u=(0.500)(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vb, 3), sf(up, 3), MS), '1M+1A'),
    P(2, 3, r'求在射入過程中損失了原有動能的百分之幾。', r'Find the percentage of the original KE lost during the impact.',
      r'碰撞前 KE $=\dfrac{1}{2}(0.0050)(%s)^2=%s$ J；碰撞後 KE $=\dfrac{1}{2}(0.500)(%s)^2=%s$ J \quad 1M\\損失 $%s\%%$ \quad 1A' % (sf(up, 3), sf(K0, 3), sf(vb, 3), sf(K1, 3), sf((K0 - K1) / K0 * 100, 3)),
      r'KE before $=\dfrac{1}{2}(0.0050)(%s)^2=%s$ J; KE after $=\dfrac{1}{2}(0.500)(%s)^2=%s$ J \quad 1M\\Loss $=%s\%%$ \quad 1A' % (sf(up, 3), sf(K0, 3), sf(vb, 3), sf(K1, 3), sf((K0 - K1) / K0 * 100, 3)), '1M+1A'),
    P(1, 2, r'一名學生想直接用「彈丸的動能 = 木塊升起後增加的勢能」求彈丸的速率。指出他的錯誤。', r'A student tries to find the speed of the pellet directly using "KE of pellet = gain in PE of the block". Point out his mistake.',
      r'射入是非彈性碰撞，大部分動能變成內能等，彈丸的動能並非全部變成勢能 \quad 1', r'The impact is an inelastic collision; most of the KE becomes internal energy, etc., so not all the KE of the pellet becomes PE. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1',
   **figs(pendulum, ('$u$', '$u$'), ('0.0050 kg', '0.0050 kg'), ('0.495 kg', '0.495 kg'), hlab='4.6 cm'))

# KS4 中：桌球正碰
m, u, vA = 0.17, 1.6, 0.20
vB = u - vA
K0, K1 = KE(m, u), KE(m, vA) + KE(m, vB)
sq(2, r'在桌球枱上，質量為 0.17 kg 的母球以 1.6 %s 正面撞向一個質量相同的靜止目標球。剛碰撞後母球以 0.20 %s 沿原方向運動。球枱的摩擦力在碰撞期間可略去不計。' % (MS, MS),
   r'On a snooker table, the cue ball of mass 0.17 kg moving at 1.6 %s hits head-on a stationary object ball of the same mass. Just after the collision the cue ball moves on in the same direction at 0.20 %s. Friction from the table during the collision is negligible.' % (MS, MS),
   [P(2, 3, r'求剛碰撞後目標球的速率。', r'Find the speed of the object ball just after the collision.',
      r'$(0.17)(1.6)=(0.17)(0.20)+(0.17)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vB, 2), MS), r'$(0.17)(1.6)=(0.17)(0.20)+(0.17)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vB, 2), MS), '1M+1A'),
    P(2, 3, r'求碰撞中損失的動能。', r'Find the kinetic energy lost in the collision.',
      r'$\dfrac{1}{2}(0.17)(1.6)^2-\left[\dfrac{1}{2}(0.17)(0.20)^2+\dfrac{1}{2}(0.17)(%s)^2\right]$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vB, 2), sf(K0 - K1, 3)),
      r'$\dfrac{1}{2}(0.17)(1.6)^2-\left[\dfrac{1}{2}(0.17)(0.20)^2+\dfrac{1}{2}(0.17)(%s)^2\right]$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vB, 2), sf(K0 - K1, 3)), '1M+1A'),
    P(1, 2, r'若碰撞是彈性的，剛碰撞後母球的速率會是多少？', r'If the collision were elastic, what would the speed of the cue ball be just after the collision?',
      r'0（母球停下，目標球以 1.6 %s 運動） \quad 1' % MS, r'0 (the cue ball stops and the object ball moves at 1.6 %s) \quad 1' % MS, '1')])
ok(K0 - K1, 0.0476)

# KS5 難：貨車與私家車迎頭相撞，再滑行
m1, u1, m2, u2, f = 2000.0, 15.0, 1000.0, -20.0, 1.5e4
vc = (m1 * u1 + m2 * u2) / (m1 + m2)
K0 = KE(m1, u1) + KE(m2, u2)
K1 = KE(m1 + m2, vc)
d = K1 / f
sq(3, r'一架質量為 2000 kg 的貨車以 15 %s 向東行駛，與一架以 20 %s 向西行駛、質量為 1000 kg 的私家車迎頭相撞，兩車扣在一起，如圖 1 所示。碰撞期間路面的摩擦力可略去不計。' % (MS, MS),
   r'A van of mass 2000 kg travelling east at 15 %s collides head-on with a car of mass 1000 kg travelling west at 20 %s. The two vehicles lock together, as shown in Figure 1. Friction from the road during the collision is negligible.' % (MS, MS),
   [P(2, 3, r'求剛碰撞後兩車的速度。', r'Find the velocity of the vehicles just after the collision.',
      r'取向東為正：$(2000)(15)+(1000)(-20)=(3000)v$ \quad 1M\\$v=%s$ %s，向東 \quad 1A' % (sf(vc, 3), MS),
      r'Taking east as positive: $(2000)(15)+(1000)(-20)=(3000)v$ \quad 1M\\$v=%s$ %s, east \quad 1A' % (sf(vc, 3), MS), '1M+1A'),
    P(2, 3, r'求碰撞中損失的動能。', r'Find the kinetic energy lost in the collision.',
      r'碰撞前 KE $=\dfrac{1}{2}(2000)(15)^2+\dfrac{1}{2}(1000)(20)^2=%s$ J；碰撞後 KE $=\dfrac{1}{2}(3000)(%s)^2=%s$ J \quad 1M\\損失 $=%s$ J \quad 1A' % (sci(K0, 3), sf(vc, 3), sci(K1, 3), sci(K0 - K1, 3)),
      r'KE before $=\dfrac{1}{2}(2000)(15)^2+\dfrac{1}{2}(1000)(20)^2=%s$ J; KE after $=\dfrac{1}{2}(3000)(%s)^2=%s$ J \quad 1M\\Loss $=%s$ J \quad 1A' % (sci(K0, 3), sf(vc, 3), sci(K1, 3), sci(K0 - K1, 3)), '1M+1A'),
    P(2, 3, r'碰撞後兩車在路面上滑行，所受的摩擦力為 $1.5\times10^{4}$ N。求兩車滑行的距離。', r'After the collision the wreckage skids along the road. The frictional force on it is $1.5\times10^{4}$ N. Find the distance it skids.',
      r'$%s=(1.5\times10^{4})d$ \quad 1M\\$d=%s$ m \quad 1A' % (sci(K1, 3), sf(d, 3)), r'$%s=(1.5\times10^{4})d$ \quad 1M\\$d=%s$ m \quad 1A' % (sci(K1, 3), sf(d, 3)), '1M+1A')],
   cap_zh='圖 1', cap_en='Figure 1',
   **sfig([('b', [dict(x=1.7, t=('貨車', 'van'), w=1.8, m='2000 kg', v='15 ' + MS, d=1), dict(x=5.6, t=('私家車', 'car'), w=1.8, m='1000 kg', v='20 ' + MS, d=-1)])],
          x1=0.3, x2=7.3, east=True))

# KS6 中：v–t 圖，求質量、判斷類別、平均力
mP = 0.30
lines = [([(0, 0.60), (0.40, 0.60), (0.50, 0.20), (0.90, 0.20)], 'very thick'),
         ([(0, 0), (0.40, 0), (0.50, 0.40), (0.90, 0.40)], 'very thick,dashed')]
mQ = mP * (0.60 - 0.20) / 0.40
K0, K1 = KE(mP, 0.60), KE(mP, 0.20) + KE(mQ, 0.40)
F = mQ * 0.40 / 0.10
sq(2, r'在一條水平氣軌上，質量為 0.30 kg 的滑車 P 撞向靜止的滑車 Q。圖 1 顯示兩車的速度 $v$ 隨時間 $t$ 的變化（P：實線；Q：虛線）。摩擦力可略去不計。',
   r'On a horizontal air track, glider P of mass 0.30 kg hits a stationary glider Q. Figure 1 shows the variation of the velocity $v$ of the gliders with time $t$ (P: solid line; Q: dashed line). Friction is negligible.',
   [P(2, 3, r'求 Q 的質量。', r'Find the mass of Q.',
      r'$(0.30)(0.60-0.20)=m_Q(0.40-0)$ \quad 1M\\$m_Q=%s$ kg \quad 1A' % sf(mQ, 2), r'$(0.30)(0.60-0.20)=m_Q(0.40-0)$ \quad 1M\\$m_Q=%s$ kg \quad 1A' % sf(mQ, 2), '1M+1A'),
    P(2, 3, r'判斷這次碰撞是否彈性碰撞。', r'Determine whether the collision is elastic.',
      r'碰撞前 KE $=%s$ J；碰撞後 KE $=\dfrac{1}{2}(0.30)(0.20)^2+\dfrac{1}{2}(%s)(0.40)^2=%s$ J \quad 1M\\總動能減少，是非彈性碰撞 \quad 1A' % (sf(K0, 3), sf(mQ, 2), sf(K1, 3)),
      r'KE before $=%s$ J; KE after $=\dfrac{1}{2}(0.30)(0.20)^2+\dfrac{1}{2}(%s)(0.40)^2=%s$ J \quad 1M\\The total KE decreases, so the collision is inelastic. \quad 1A' % (sf(K0, 3), sf(mQ, 2), sf(K1, 3)), '1M+1A'),
    P(2, 3, r'由圖 1 讀出碰撞所需的時間，並求 Q 在碰撞期間所受的平均力。', r'Read from Figure 1 the duration of the collision, and find the average force on Q during the collision.',
      r'碰撞時間 $=0.50-0.40=0.10$ s \quad 1A\\$F=\dfrac{(%s)(0.40)}{0.10}=%s$ N \quad 1A' % (sf(mQ, 2), sf(F, 2)),
      r'Duration $=0.50-0.40=0.10$ s \quad 1A\\$F=\dfrac{(%s)(0.40)}{0.10}=%s$ N \quad 1A' % (sf(mQ, 2), sf(F, 2)), '1A+1A')],
   cap_zh='圖 1', cap_en='Figure 1',
   **gfig(0.9, 0, 0.7, 0.1, 0.1, lines, xlab='$t$ / s', ylab='$v$ / %s' % MS, xl=2, yl=1,
          labs=[(0.2, 0.60, 'P', 'above'), (0.2, 0.0, 'Q', 'above'), (0.75, 0.20, 'P', 'above'), (0.75, 0.40, 'Q', 'above')]))
ok(mQ, 0.30)

# KS7 易：兩球黏合
m1, u, m2 = 0.40, 5.0, 0.60
vc = m1 * u / (m1 + m2)
L = KE(m1, u) - KE(m1 + m2, vc)
sq(1, r'在光滑的水平面上，一個質量為 0.40 kg 的泥膠球以 5.0 %s 撞向一個質量為 0.60 kg 的靜止泥膠球，碰撞後兩球黏在一起。' % MS,
   r'On a smooth horizontal surface, a plasticine ball of mass 0.40 kg moving at 5.0 %s hits a stationary plasticine ball of mass 0.60 kg. The balls stick together after the collision.' % MS,
   [P(2, 3, r'求碰撞後兩球的速率。', r'Find the speed of the balls after the collision.',
      r'$(0.40)(5.0)=(1.0)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vc, 2), MS), r'$(0.40)(5.0)=(1.0)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vc, 2), MS), '1M+1A'),
    P(2, 3, r'求碰撞中損失的動能。', r'Find the kinetic energy lost in the collision.',
      r'$\dfrac{1}{2}(0.40)(5.0)^2-\dfrac{1}{2}(1.0)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vc, 2), sf(L, 2)),
      r'$\dfrac{1}{2}(0.40)(5.0)^2-\dfrac{1}{2}(1.0)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vc, 2), sf(L, 2)), '1M+1A')])
ok(L, 3.0)

# KS8 難：證明相同質量彈性正碰會交換速度
sq(3, r'在光滑的水平面上，一個質量為 $m$ 的球 A 以速率 $u$ 撞向一個相同的靜止球 B，發生彈性正碰。設碰撞後 A 和 B 的速度分別為 $v_A$ 和 $v_B$（取 A 原來的方向為正）。',
   r'On a smooth horizontal surface, ball A of mass $m$ moving at speed $u$ has an elastic head-on collision with an identical stationary ball B. Let the velocities of A and B after the collision be $v_A$ and $v_B$ respectively (taking the original direction of A as positive).',
   [P(1, 2, r'利用動量守恆，寫出 $v_A$、$v_B$ 和 $u$ 的關係。', r'Using conservation of momentum, write down a relation between $v_A$, $v_B$ and $u$.',
      r'$mu=mv_A+mv_B$，即 $v_A+v_B=u$ \quad 1', r'$mu=mv_A+mv_B$, i.e. $v_A+v_B=u$ \quad 1', '1'),
    P(1, 2, r'利用「碰撞是彈性的」，寫出另一條關係式。', r'Using the fact that the collision is elastic, write down another relation.',
      r'$\dfrac{1}{2}mu^2=\dfrac{1}{2}mv_A^2+\dfrac{1}{2}mv_B^2$，即 $v_A^2+v_B^2=u^2$ \quad 1', r'$\dfrac{1}{2}mu^2=\dfrac{1}{2}mv_A^2+\dfrac{1}{2}mv_B^2$, i.e. $v_A^2+v_B^2=u^2$ \quad 1', '1'),
    P(2, 4, r'由此證明碰撞後 A 停下，而 B 以速率 $u$ 運動。', r'Hence show that A stops and B moves at speed $u$ after the collision.',
      r'$(v_A+v_B)^2=u^2$，所以 $v_A^2+2v_Av_B+v_B^2=v_A^2+v_B^2$，得 $v_Av_B=0$ \quad 1M\\$v_B=0$ 即 A 要穿過 B，不可能，所以 $v_A=0$、$v_B=u$ \quad 1',
      r'$(v_A+v_B)^2=u^2$, so $v_A^2+2v_Av_B+v_B^2=v_A^2+v_B^2$, giving $v_Av_B=0$ \quad 1M\\$v_B=0$ would mean A passes through B, impossible; so $v_A=0$ and $v_B=u$ \quad 1', '1M+1'),
    P(1, 2, r'牛頓擺由一排互相接觸、相同的鋼球組成。拉起一端的一個球放手，它撞向其餘的球後停下，另一端的一個球被彈出。利用 (c) 的結果解釋這現象。', r'A Newton’s cradle consists of a row of identical steel balls touching one another. When one ball at an end is pulled aside and released, it stops after hitting the others, and one ball at the other end is knocked out. Explain this using the result of (c).',
      r'鋼球之間的碰撞近乎彈性，每次碰撞中撞擊的球停下，速度傳給下一個相同的球，最後傳到另一端的球 \quad 1',
      r'The collisions between the steel balls are nearly elastic. In each collision the moving ball stops and passes its velocity to the next identical ball, until it reaches the ball at the other end. \quad 1', '1')])

# KS9 中：網球落下反彈
m, h1, h2 = 0.058, 1.60, 0.90
v1, v2 = math.sqrt(2 * G * h1), math.sqrt(2 * G * h2)
f = (h1 - h2) / h1
sq(2, r'一個質量為 0.058 kg 的網球從硬地面上方 1.60 m 處由靜止釋放，撞地後反彈至 0.90 m 高，如圖 1 所示。空氣阻力可略去不計。%s' % GG,
   r'A tennis ball of mass 0.058 kg is released from rest 1.60 m above a hard floor. After hitting the floor it rebounds to a height of 0.90 m, as shown in Figure 1. Air resistance is negligible. %s' % GE,
   [P(2, 3, r'求網球剛撞地前及剛反彈後的速率。', r'Find the speed of the ball just before it hits the floor and just after it rebounds.',
      r'剛撞地前：$v_1=\sqrt{2(9.81)(1.60)}=%s$ %s \quad 1A\\剛反彈後：$v_2=\sqrt{2(9.81)(0.90)}=%s$ %s \quad 1A' % (sf(v1, 3), MS, sf(v2, 3), MS),
      r'Just before: $v_1=\sqrt{2(9.81)(1.60)}=%s$ %s \quad 1A\\Just after: $v_2=\sqrt{2(9.81)(0.90)}=%s$ %s \quad 1A' % (sf(v1, 3), MS, sf(v2, 3), MS), '1A+1A'),
    P(2, 3, r'求網球在撞地時損失了原有動能的百分之幾。', r'Find the percentage of its kinetic energy that the ball loses on hitting the floor.',
      r'$\dfrac{mg(1.60)-mg(0.90)}{mg(1.60)}$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(f * 100, 3), r'$\dfrac{mg(1.60)-mg(0.90)}{mg(1.60)}$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(f * 100, 3), '1M+1A'),
    P(1, 2, r'若每次撞地都損失相同百分比的動能，網球第二次反彈的高度是多少？', r'If the ball loses the same percentage of its KE in every bounce, how high will it rise after the second bounce?',
      r'$0.90\times\dfrac{0.90}{1.60}=%s$ m \quad 1A' % sf(0.9 * 0.9 / 1.6, 3), r'$0.90\times\dfrac{0.90}{1.60}=%s$ m \quad 1A' % sf(0.9 * 0.9 / 1.6, 3), '1A')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(bounce, 1.60, 0.90, '1.60 m', '0.90 m'))

# KS10 易：兩架相同汽車相向撞擊測試
m, u = 1000.0, 15.0
sq(1, r'在一次撞擊測試中，兩架相同的汽車（每架質量 1000 kg）以 15 %s 的速率相向行駛並迎頭相撞，兩車扣在一起，如圖 1 所示。碰撞期間路面的摩擦力可略去不計。' % MS,
   r'In a crash test, two identical cars (each of mass 1000 kg) travel towards each other at 15 %s, collide head-on and lock together, as shown in Figure 1. Friction from the road during the collision is negligible.' % MS,
   [P(1, 2, r'兩車碰撞前的總動量是多少？', r'What is the total momentum of the cars before the collision?',
      r'$(1000)(15)+(1000)(-15)=0$ \quad 1A', r'$(1000)(15)+(1000)(-15)=0$ \quad 1A', '1A'),
    P(1, 2, r'剛碰撞後兩車的速度是多少？', r'What is the velocity of the cars just after the collision?', r'0（兩車靜止） \quad 1A', r'0 (the cars are at rest) \quad 1A', '1A'),
    P(2, 3, r'求碰撞中損失的動能。', r'Find the kinetic energy lost in the collision.',
      r'$2\times\dfrac{1}{2}(1000)(15)^2$ \quad 1M\\$=%s$ J \quad 1A' % sci(2 * KE(m, u), 3), r'$2\times\dfrac{1}{2}(1000)(15)^2$ \quad 1M\\$=%s$ J \quad 1A' % sci(2 * KE(m, u), 3), '1M+1A'),
    P(1, 2, r'損失的動能主要變成了甚麼？寫出兩項。', r'What does the lost kinetic energy mainly become? Give two.',
      r'令車身變形所作的功、內能、聲能（任何兩項） \quad 1', r'Work done in deforming the car bodies, internal energy, sound energy (any two). \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1',
   **sfig([(None, [dict(x=1.6, t='P', w=1.6, m='1000 kg', v='15 ' + MS, d=1), dict(x=5.4, t='Q', w=1.6, m='1000 kg', v='15 ' + MS, d=-1)])], x1=0.0, x2=7.0))

# KS11 難：檢查一個不可能的結果，並求彈性碰撞結果
mA, u, mB = 0.60, 6.0, 0.20
vA1, vB1 = 2.0, 12.0
ok(mA * u, mA * vA1 + mB * vB1)
K0, Kc = KE(mA, u), KE(mA, vA1) + KE(mB, vB1)
vAe, vBe = u * (mA - mB) / (mA + mB), u * 2 * mA / (mA + mB)
ok(K0, KE(mA, vAe) + KE(mB, vBe))
sq(3, r'在光滑的水平面上，質量為 0.60 kg 的鋼球 A 以 6.0 %s 撞向質量為 0.20 kg 的靜止鋼球 B。一名學生聲稱碰撞後 A 以 2.0 %s、B 以 12 %s 沿 A 原來的方向運動。' % (MS, MS, MS),
   r'On a smooth horizontal surface, steel ball A of mass 0.60 kg moving at 6.0 %s hits a stationary steel ball B of mass 0.20 kg. A student claims that after the collision A moves at 2.0 %s and B at 12 %s, both in the original direction of A.' % (MS, MS, MS),
   [P(1, 2, r'證明學生的結果符合動量守恆。', r'Show that the student’s result satisfies conservation of momentum.',
      r'碰撞前 $(0.60)(6.0)=3.6$；碰撞後 $(0.60)(2.0)+(0.20)(12)=3.6$ kg m s$^{-1}$ \quad 1', r'Before: $(0.60)(6.0)=3.6$; after: $(0.60)(2.0)+(0.20)(12)=3.6$ kg m s$^{-1}$ \quad 1', '1'),
    P(2, 3, r'解釋為何學生的結果不可能出現。', r'Explain why the student’s result is impossible.',
      r'碰撞前 KE $=%s$ J；碰撞後 KE $=%s$ J \quad 1M\\總動能增加，但沒有能量來源，不可能 \quad 1' % (sf(K0, 3), sf(Kc, 3)),
      r'KE before $=%s$ J; KE after $=%s$ J \quad 1M\\The total KE would increase without any energy source, which is impossible. \quad 1' % (sf(K0, 3), sf(Kc, 3)), '1M+1'),
    P(2, 3, r'若碰撞是彈性的，碰撞後 A 以 %s %s 沿原方向運動。求 B 的速率，並證明總動能守恆。' % (sf(vAe, 2), MS), r'If the collision is elastic, A moves on at %s %s after the collision. Find the speed of B and show that the total KE is conserved.' % (sf(vAe, 2), MS),
      r'$(0.60)(6.0)=(0.60)(%s)+0.20v_B$，$v_B=%s$ %s \quad 1A\\KE $=\dfrac{1}{2}(0.60)(%s)^2+\dfrac{1}{2}(0.20)(%s)^2=%s$ J $=$ 碰撞前 KE \quad 1' % (sf(vAe, 2), sf(vBe, 2), MS, sf(vAe, 2), sf(vBe, 2), sf(K0, 3)),
      r'$(0.60)(6.0)=(0.60)(%s)+0.20v_B$, $v_B=%s$ %s \quad 1A\\KE $=\dfrac{1}{2}(0.60)(%s)^2+\dfrac{1}{2}(0.20)(%s)^2=%s$ J $=$ KE before \quad 1' % (sf(vAe, 2), sf(vBe, 2), MS, sf(vAe, 2), sf(vBe, 2), sf(K0, 3)), '1A+1')])

# KS12 中：不同球的反彈高度數據表
hs = [('橡膠球', 'rubber ball', 0.80), ('網球', 'tennis ball', 0.55), ('泥膠球', 'plasticine ball', 0.00), ('鋼球（落在鋼板上）', 'steel ball (on steel plate)', 0.95)]
vt = math.sqrt(2 * G * 0.55)
sq(2, r'一名學生把四個不同的球分別從硬地面上方 1.00 m 處由靜止釋放，記錄它們第一次反彈的最大高度，結果如表 1 所示。空氣阻力可略去不計。%s' % GG,
   r'A student releases four different balls from rest, one at a time, 1.00 m above a hard surface and records the maximum height of the first rebound of each. The results are shown in Table 1. Air resistance is negligible. %s' % GE,
   [P(1, 2, r'哪一個球與地面的碰撞最接近彈性碰撞？', r'Which ball has a collision with the surface closest to elastic?',
      r'鋼球（反彈高度最接近 1.00 m） \quad 1', r'The steel ball (its rebound height is closest to 1.00 m). \quad 1', '1'),
    P(2, 3, r'求網球在撞地時損失了原有動能的百分之幾。', r'Find the percentage of its KE that the tennis ball loses on hitting the surface.',
      r'$\dfrac{mg(1.00)-mg(0.55)}{mg(1.00)}$ \quad 1M\\$=45\%$ \quad 1A', r'$\dfrac{mg(1.00)-mg(0.55)}{mg(1.00)}$ \quad 1M\\$=45\%$ \quad 1A', '1M+1A'),
    P(2, 3, r'求網球剛反彈後的速率。', r'Find the speed of the tennis ball just after it rebounds.',
      r'$\dfrac{1}{2}mv^2=mg(0.55)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vt, 3), MS), r'$\dfrac{1}{2}mv^2=mg(0.55)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vt, 3), MS), '1M+1A'),
    P(1, 2, r'泥膠球撞地後沒有反彈。它撞地時損失的動能變成了甚麼？', r'The plasticine ball does not rebound. What does the KE it loses on hitting the surface become?',
      r'令泥膠球變形所作的功、內能及聲能（全部動能損失，是完全非彈性） \quad 1', r'Work done in deforming the ball, internal energy and sound (all KE is lost; completely inelastic). \quad 1', '1')],
   cap_zh='表 1', cap_en='Table 1',
   **tfig([(('球', 'ball'), [('反彈高度 / m', 'rebound height / m')])] + [((r[0], r[1]), ['%.2f' % r[2]]) for r in hs], cw=3.4, hw=4.6))

# KS13 中：箭射穿蘋果
ma, u, mp, w = 0.030, 60.0, 0.20, 50.0
V = ma * (u - w) / mp
L = KE(ma, u) - KE(ma, w) - KE(mp, V)
sq(2, r'一枝質量為 0.030 kg 的箭以 60 %s 水平射向一個用細繩豎直懸掛、質量為 0.20 kg 的靜止蘋果，並以 50 %s 從蘋果另一面穿出。' % (MS, MS),
   r'An arrow of mass 0.030 kg moving horizontally at 60 %s hits a stationary apple of mass 0.20 kg hanging vertically on a thin string, and comes out from the other side of the apple at 50 %s.' % (MS, MS),
   [P(2, 3, r'求剛被射穿後蘋果的速率。', r'Find the speed of the apple just after the arrow has passed through it.',
      r'$(0.030)(60)=(0.030)(50)+0.20V$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V, 2), MS), r'$(0.030)(60)=(0.030)(50)+0.20V$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V, 2), MS), '1M+1A'),
    P(2, 3, r'求在這過程中損失的動能。', r'Find the kinetic energy lost in the process.',
      r'$\dfrac{1}{2}(0.030)(60)^2-\dfrac{1}{2}(0.030)(50)^2-\dfrac{1}{2}(0.20)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(V, 2), sf(L, 3)),
      r'$\dfrac{1}{2}(0.030)(60)^2-\dfrac{1}{2}(0.030)(50)^2-\dfrac{1}{2}(0.20)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(V, 2), sf(L, 3)), '1M+1A'),
    P(1, 2, r'細繩對蘋果有拉力。解釋為何仍可在水平方向應用動量守恆定律。', r'The string exerts a tension on the apple. Explain why conservation of momentum can still be applied in the horizontal direction.',
      r'拉力是豎直的，在水平方向沒有分量（水平方向沒有外力） \quad 1', r'The tension is vertical and has no horizontal component (there is no horizontal external force). \quad 1', '1')])
ok(L, 16.275)

# KS14 難：彈性碰撞後 B 撞向邊欄
mA, u, mB = 0.10, 2.0, 0.30
vA, vB = -1.0, 1.0
ok(mA * u, mA * vA + mB * vB); ok(KE(mA, u), KE(mA, vA) + KE(mB, vB))
LB = KE(mB, 1.0) - KE(mB, 0.80)
sq(3, r'在氣墊桌上，質量為 0.10 kg 的圓盤 A 以 2.0 %s 向右撞向質量為 0.30 kg 的靜止圓盤 B。碰撞後 A 以 1.0 %s 向左運動，B 以 1.0 %s 向右運動，如圖 1 所示。摩擦力可略去不計。' % (MS, MS, MS),
   r'On an air table, puck A of mass 0.10 kg moving to the right at 2.0 %s hits a stationary puck B of mass 0.30 kg. After the collision A moves to the left at 1.0 %s and B moves to the right at 1.0 %s, as shown in Figure 1. Friction is negligible.' % (MS, MS, MS),
   [P(3, 4, r'證明在這次碰撞中總動量守恆，並判斷碰撞是否彈性的。', r'Show that the total momentum is conserved in the collision, and determine whether the collision is elastic.',
      r'取向右為正：碰撞前 $p=0.20$；碰撞後 $p=(0.10)(-1.0)+(0.30)(1.0)=0.20$ kg m s$^{-1}$ \quad 1\\碰撞前 KE $=0.20$ J；碰撞後 KE $=0.050+0.15=0.20$ J \quad 1M\\總動能不變，是彈性碰撞 \quad 1',
      r'Taking rightwards as positive: before, $p=0.20$; after, $p=(0.10)(-1.0)+(0.30)(1.0)=0.20$ kg m s$^{-1}$ \quad 1\\KE before $=0.20$ J; KE after $=0.050+0.15=0.20$ J \quad 1M\\The total KE is unchanged, so the collision is elastic. \quad 1', '1+1M+1'),
    P(2, 3, r'B 之後撞向桌邊的邊欄，以 0.80 %s 沿原路反彈。求 B 在撞邊欄時損失的動能。' % MS, r'B then hits the cushion at the edge of the table and rebounds along its original path at 0.80 %s. Find the KE lost by B in hitting the cushion.' % MS,
      r'$\dfrac{1}{2}(0.30)(1.0^2-0.80^2)$ \quad 1M\\$=%s$ J \quad 1A' % sf(LB, 2), r'$\dfrac{1}{2}(0.30)(1.0^2-0.80^2)$ \quad 1M\\$=%s$ J \quad 1A' % sf(LB, 2), '1M+1A'),
    P(1, 2, r'B 反彈後會否再追上 A？解釋你的答案。', r'Will B catch up with A again after rebounding? Explain your answer.',
      r'不會：兩者都向左運動，而 B 的速率（0.80 %s）小於 A 的速率（1.0 %s） \quad 1' % (MS, MS), r'No. Both move to the left, but B is slower (0.80 %s) than A (1.0 %s). \quad 1' % (MS, MS), '1')],
   cap_zh='圖 1', cap_en='Figure 1',
   **sfig([('b', [dict(x=1.6, kind='block', w=1.0, h=0.5, t='A', m='0.10 kg', v='2.0 ' + MS, d=1), dict(x=5.4, kind='block', w=1.2, h=0.5, t='B', m='0.30 kg', rest=True)]),
           ('a', [dict(x=1.6, kind='block', w=1.0, h=0.5, t='A', m='0.10 kg', v='1.0 ' + MS, d=-1), dict(x=5.4, kind='block', w=1.2, h=0.5, t='B', m='0.30 kg', v='1.0 ' + MS, d=1)])],
          x1=0.3, x2=7.3, gk='air'))

# KS15 中：碰碰車追撞
m1, u1, m2, u2, v1 = 150.0, 2.0, 200.0, 0.5, 0.8
v2 = (m1 * u1 + m2 * u2 - m1 * v1) / m2
K0, K1 = KE(m1, u1) + KE(m2, u2), KE(m1, v1) + KE(m2, v2)
ok(v2, 1.4)
sq(2, r'在遊樂場內，質量為 150 kg（連司機）的碰碰車 X 以 2.0 %s 從後撞向以 0.50 %s 同向行駛、質量為 200 kg（連司機）的碰碰車 Y，如圖 1 所示。碰撞後 X 以 0.80 %s 沿原方向行駛。地面的摩擦力在碰撞期間可略去不計。' % (MS, MS, MS),
   r'In an amusement park, dodgem X of mass 150 kg (with driver) moving at 2.0 %s hits from behind dodgem Y of mass 200 kg (with driver), which is moving in the same direction at 0.50 %s, as shown in Figure 1. After the collision X moves on in the same direction at 0.80 %s. Friction from the floor during the collision is negligible.' % (MS, MS, MS),
   [P(2, 3, r'求碰撞後 Y 的速率。', r'Find the speed of Y after the collision.',
      r'$(150)(2.0)+(200)(0.50)=(150)(0.80)+200v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v2, 2), MS), r'$(150)(2.0)+(200)(0.50)=(150)(0.80)+200v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v2, 2), MS), '1M+1A'),
    P(2, 3, r'求碰撞中損失的動能。', r'Find the kinetic energy lost in the collision.',
      r'碰撞前 KE $=%s$ J；碰撞後 KE $=%s$ J \quad 1M\\損失 $=%s$ J \quad 1A' % (sf(K0, 3), sf(K1, 3), sf(K0 - K1, 2)),
      r'KE before $=%s$ J; KE after $=%s$ J \quad 1M\\Loss $=%s$ J \quad 1A' % (sf(K0, 3), sf(K1, 3), sf(K0 - K1, 2)), '1M+1A'),
    P(2, 3, r'碰碰車四周裝有厚橡膠圈。解釋橡膠圈如何減少司機在碰撞中所受的撞擊力。', r'Each dodgem has a thick rubber ring around it. Explain how the rubber ring reduces the impact force on the drivers in a collision.',
      r'橡膠圈被壓縮，延長了碰撞時間 \quad 1\\動量改變相同，$F=\dfrac{\Delta p}{\Delta t}$，所以撞擊力較小 \quad 1', r'The rubber ring is compressed, lengthening the collision time. \quad 1\\For the same change in momentum, $F=\dfrac{\Delta p}{\Delta t}$ is smaller. \quad 1', '1+1')],
   cap_zh='圖 1', cap_en='Figure 1',
   **sfig([('b', [dict(x=1.6, t='X', m='150 kg', v='2.0 ' + MS, d=1), dict(x=5.4, t='Y', m='200 kg', v='0.50 ' + MS, d=1)])], x1=0.3, x2=7.3))

# KS16 易：兩團泥膠相向黏合後停下
m, u = 0.050, 4.0
sq(1, r'兩團相同的泥膠，每團質量 0.050 kg，在光滑的水平面上以 4.0 %s 的速率相向而行，迎頭相撞後黏在一起。' % MS,
   r'Two identical lumps of plasticine, each of mass 0.050 kg, move towards each other at 4.0 %s on a smooth horizontal surface. They collide head-on and stick together.' % MS,
   [P(1, 2, r'碰撞後泥膠的速度是多少？', r'What is the velocity of the plasticine after the collision?', r'0（碰撞前總動量為零） \quad 1A', r'0 (the total momentum before is zero) \quad 1A', '1A'),
    P(2, 3, r'求碰撞中損失的動能。', r'Find the kinetic energy lost in the collision.',
      r'$2\times\dfrac{1}{2}(0.050)(4.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(2 * KE(m, u), 2), r'$2\times\dfrac{1}{2}(0.050)(4.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(2 * KE(m, u), 2), '1M+1A'),
    P(1, 2, r'碰撞後泥膠會稍微變暖。解釋原因。', r'The plasticine becomes slightly warmer after the collision. Explain why.',
      r'損失的動能部分變成泥膠的內能 \quad 1', r'Part of the lost KE becomes internal energy of the plasticine. \quad 1', '1')])

# KS17 難：由損失的動能求初速
mA, mB, L = 3.0, 2.0, 12.0
k = 0.5 * mA * mB / (mA + mB)
u = math.sqrt(L / k)
ok(k, 0.6)
sq(3, r'在光滑的水平面上，質量為 3.0 kg 的方塊 A 以速率 $u$ 撞向質量為 2.0 kg 的靜止方塊 B，碰撞後兩者黏在一起。碰撞中損失了 12 J 動能。',
   r'On a smooth horizontal surface, block A of mass 3.0 kg moving at speed $u$ hits a stationary block B of mass 2.0 kg, and the blocks stick together. 12 J of kinetic energy is lost in the collision.',
   [P(1, 2, r'以 $u$ 表示碰撞後兩個方塊的速率 $v$。', r'Express the speed $v$ of the blocks after the collision in terms of $u$.',
      r'$3.0u=5.0v$，$v=0.6u$ \quad 1', r'$3.0u=5.0v$, $v=0.6u$ \quad 1', '1'),
    P(2, 3, r'證明碰撞中損失的動能為 $0.6u^2$（以 J 計）。', r'Show that the kinetic energy lost in the collision is $0.6u^2$ (in J).',
      r'損失 $=\dfrac{1}{2}(3.0)u^2-\dfrac{1}{2}(5.0)(0.6u)^2$ \quad 1M\\$=1.5u^2-0.9u^2=0.6u^2$ \quad 1', r'Loss $=\dfrac{1}{2}(3.0)u^2-\dfrac{1}{2}(5.0)(0.6u)^2$ \quad 1M\\$=1.5u^2-0.9u^2=0.6u^2$ \quad 1', '1M+1'),
    P(1, 2, r'求 $u$。', r'Find $u$.', r'$0.6u^2=12$，$u=%s$ %s \quad 1A' % (sf(u, 3), MS), r'$0.6u^2=12$, $u=%s$ %s \quad 1A' % (sf(u, 3), MS), '1A'),
    P(1, 2, r'若 B 的質量較大而其他條件不變，損失的動能佔原有動能的比例會增加還是減少？', r'If B had a larger mass with everything else unchanged, would the fraction of the original KE lost increase or decrease?',
      r'增加（損失比例 $=\dfrac{m_B}{m_A+m_B}$） \quad 1', r'Increase (fraction lost $=\dfrac{m_B}{m_A+m_B}$). \quad 1', '1')])

# KS18 中：x–t 圖，判斷彈性
mP, mQ = 0.40, 0.10
lines = [([(0, 0), (1.0, 0.50), (2.0, 0.80)], 'very thick'), ([(0, 0.50), (1.0, 0.50), (2.0, 1.30)], 'very thick,dashed')]
uP, vP, vQ = 0.50, 0.30, 0.80
ok(mP * uP, mP * vP + mQ * vQ); ok(KE(mP, uP), KE(mP, vP) + KE(mQ, vQ))
sq(2, r'在一條水平氣軌上，質量為 0.40 kg 的滑車 P 撞向質量為 0.10 kg 的靜止滑車 Q。圖 1 顯示兩車的位移 $x$ 隨時間 $t$ 的變化（P：實線；Q：虛線）。摩擦力可略去不計。',
   r'On a horizontal air track, glider P of mass 0.40 kg hits a stationary glider Q of mass 0.10 kg. Figure 1 shows the variation of the displacement $x$ of the gliders with time $t$ (P: solid line; Q: dashed line). Friction is negligible.',
   [P(3, 4, r'由圖 1 求 (i) 碰撞前 P 的速率，(ii) 碰撞後 P 的速率，(iii) 碰撞後 Q 的速率。', r'From Figure 1, find (i) the speed of P before the collision, (ii) the speed of P after the collision, (iii) the speed of Q after the collision.',
      r'(i) $\dfrac{0.50}{1.0}=0.50$ %s \quad 1A\\(ii) $\dfrac{0.80-0.50}{1.0}=0.30$ %s \quad 1A\\(iii) $\dfrac{1.30-0.50}{1.0}=0.80$ %s \quad 1A' % (MS, MS, MS),
      r'(i) $\dfrac{0.50}{1.0}=0.50$ %s \quad 1A\\(ii) $\dfrac{0.80-0.50}{1.0}=0.30$ %s \quad 1A\\(iii) $\dfrac{1.30-0.50}{1.0}=0.80$ %s \quad 1A' % (MS, MS, MS), '3A'),
    P(1, 2, r'證明總動量守恆。', r'Show that the total momentum is conserved.',
      r'碰撞前 $(0.40)(0.50)=0.20$；碰撞後 $(0.40)(0.30)+(0.10)(0.80)=0.20$ kg m s$^{-1}$ \quad 1', r'Before: $(0.40)(0.50)=0.20$; after: $(0.40)(0.30)+(0.10)(0.80)=0.20$ kg m s$^{-1}$ \quad 1', '1'),
    P(2, 3, r'判斷這次碰撞是否彈性碰撞。', r'Determine whether the collision is elastic.',
      r'碰撞前 KE $=\dfrac{1}{2}(0.40)(0.50)^2=0.050$ J；碰撞後 KE $=0.018+0.032=0.050$ J \quad 1M\\總動能不變，是彈性碰撞 \quad 1A',
      r'KE before $=\dfrac{1}{2}(0.40)(0.50)^2=0.050$ J; KE after $=0.018+0.032=0.050$ J \quad 1M\\The total KE is unchanged, so the collision is elastic. \quad 1A', '1M+1A')],
   cap_zh='圖 1', cap_en='Figure 1',
   **gfig(2.0, 0, 1.4, 0.2, 0.1, lines, xlab='$t$ / s', ylab='$x$ / m', xl=2, yl=2,
          labs=[(0.5, 0.25, 'P', 'above left'), (0.5, 0.50, 'Q', 'above'), (1.6, 0.68, 'P', 'below right'), (1.6, 0.98, 'Q', 'above left')]))

# KS19 中：彈簧緩衝碰撞，最大壓縮時
m, u = 1.0, 2.0
vc = u / 2
Ep = KE(m, u) - KE(2 * m, vc)
sq(2, r'小車 A 前端裝有一條彈簧。A（質量 1.0 kg）在光滑的水平路軌上以 2.0 %s 撞向一架相同的靜止小車 B，如圖 1 所示。彈簧被壓縮到最短的一刻，兩車以相同的速度運動。' % MS,
   r'Trolley A has a spring fixed to its front. A (mass 1.0 kg) moves at 2.0 %s on a smooth horizontal track towards an identical stationary trolley B, as shown in Figure 1. At the instant when the spring is most compressed, the two trolleys move with the same velocity.' % MS,
   [P(2, 3, r'求彈簧被壓縮到最短時兩車的速率。', r'Find the speed of the trolleys when the spring is most compressed.',
      r'$(1.0)(2.0)=(2.0)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vc, 2), MS), r'$(1.0)(2.0)=(2.0)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vc, 2), MS), '1M+1A'),
    P(2, 3, r'求此刻彈簧所儲存的能量。', r'Find the energy stored in the spring at this instant.',
      r'$\dfrac{1}{2}(1.0)(2.0)^2-\dfrac{1}{2}(2.0)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vc, 2), sf(Ep, 2)), r'$\dfrac{1}{2}(1.0)(2.0)^2-\dfrac{1}{2}(2.0)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vc, 2), sf(Ep, 2)), '1M+1A'),
    P(1, 2, r'若這是一次彈性碰撞，描述兩車分開後的運動。', r'If this is an elastic collision, describe the motion of the trolleys after they separate.',
      r'A 停下，B 以 2.0 %s 沿 A 原來的方向運動 \quad 1' % MS, r'A stops and B moves at 2.0 %s in the original direction of A. \quad 1' % MS, '1')],
   cap_zh='圖 1', cap_en='Figure 1',
   **sfig([(None, [dict(x=1.5, t='A', m='1.0 kg', v='2.0 ' + MS, d=1, spring=1), dict(x=5.4, t='B', m='1.0 kg', rest=True)])], x1=0.3, x2=7.0))

# KS20 易：追尾後由共同速度反推
m1, m2, vc = 1500.0, 1000.0, 6.0
u = (m1 + m2) * vc / m1
L = KE(m1, u) - KE(m1 + m2, vc)
sq(1, r'一架質量為 1500 kg 的汽車 A 從後撞向一架停在路上、質量為 1000 kg 的汽車 B，兩車扣在一起。調查人員估計兩車剛碰撞後的速率為 6.0 %s。碰撞期間路面的摩擦力可略去不計。' % MS,
   r'A car A of mass 1500 kg crashes into the back of a car B of mass 1000 kg that is stopped on the road, and the two cars lock together. Investigators estimate that the speed of the cars just after the collision was 6.0 %s. Friction from the road during the collision is negligible.' % MS,
   [P(2, 3, r'求碰撞前 A 的速率。', r'Find the speed of A before the collision.',
      r'$1500u=(2500)(6.0)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u, 2), MS), r'$1500u=(2500)(6.0)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u, 2), MS), '1M+1A'),
    P(2, 3, r'求碰撞中損失的動能。', r'Find the kinetic energy lost in the collision.',
      r'$\dfrac{1}{2}(1500)(%s)^2-\dfrac{1}{2}(2500)(6.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(u, 2), sci(L, 2)),
      r'$\dfrac{1}{2}(1500)(%s)^2-\dfrac{1}{2}(2500)(6.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(u, 2), sci(L, 2)), '1M+1A')])
ok(L, 30000)

# =====================================================================
# 彈性與非彈性碰撞 coll —— S 13
# =====================================================================
s(1, 2, 3, r'在光滑的水平路軌上，質量為 4.0 kg 的小車以 2.0 %s 撞向一架相同的靜止小車，兩車黏在一起。求碰撞中損失的動能。' % MS,
  r'On a smooth horizontal track, a trolley of mass 4.0 kg moving at 2.0 %s hits an identical stationary trolley and they stick together. Find the kinetic energy lost in the collision.' % MS,
  r'$v=1.0$ %s \quad 1M\\損失 $=\dfrac{1}{2}(4.0)(2.0)^2-\dfrac{1}{2}(8.0)(1.0)^2=4.0$ J \quad 1A' % MS,
  r'$v=1.0$ %s \quad 1M\\Loss $=\dfrac{1}{2}(4.0)(2.0)^2-\dfrac{1}{2}(8.0)(1.0)^2=4.0$ J \quad 1A' % MS)

ok(0.10 * 5.0, 0.10 * -1.0 + 0.40 * 1.5)
s(1, 2, 3, r'在光滑的水平面上，質量為 0.10 kg 的球以 5.0 %s 撞向質量為 0.40 kg 的靜止球。碰撞後 0.10 kg 的球以 1.0 %s 反彈，0.40 kg 的球以 1.5 %s 向前運動。判斷這次碰撞是否彈性碰撞。' % (MS, MS, MS),
  r'On a smooth horizontal surface, a ball of mass 0.10 kg moving at 5.0 %s hits a stationary ball of mass 0.40 kg. After the collision the 0.10 kg ball rebounds at 1.0 %s and the 0.40 kg ball moves forward at 1.5 %s. Determine whether the collision is elastic.' % (MS, MS, MS),
  r'碰撞前 KE $=\dfrac{1}{2}(0.10)(5.0)^2=1.25$ J；碰撞後 KE $=\dfrac{1}{2}(0.10)(1.0)^2+\dfrac{1}{2}(0.40)(1.5)^2=0.50$ J \quad 1M\\總動能減少，是非彈性碰撞 \quad 1A',
  r'KE before $=\dfrac{1}{2}(0.10)(5.0)^2=1.25$ J; KE after $=\dfrac{1}{2}(0.10)(1.0)^2+\dfrac{1}{2}(0.40)(1.5)^2=0.50$ J \quad 1M\\The total KE decreases, so the collision is inelastic. \quad 1A')

s(2, 2, 3, r'一個球以 7.0 %s 豎直撞向地面，然後以 4.9 %s 豎直反彈。求球在撞擊中損失了原有動能的百分之幾。' % (MS, MS),
  r'A ball hits the floor vertically at 7.0 %s and rebounds vertically at 4.9 %s. Find the percentage of its kinetic energy that the ball loses in the impact.' % (MS, MS),
  r'$\dfrac{\frac{1}{2}m(7.0^2-4.9^2)}{\frac{1}{2}m(7.0)^2}$ \quad 1M\\$=%s\%%$ \quad 1A' % sf((49 - 4.9 ** 2) / 49 * 100, 2),
  r'$\dfrac{\frac{1}{2}m(7.0^2-4.9^2)}{\frac{1}{2}m(7.0)^2}$ \quad 1M\\$=%s\%%$ \quad 1A' % sf((49 - 4.9 ** 2) / 49 * 100, 2))

vB = (0.60 * 4.0 - 0.60 * 2.5) / 0.20
L = KE(0.60, 4.0) - KE(0.60, 2.5) - KE(0.20, vB)
ok(vB, 4.5); ok(L, 0.9)
s(2, 3, 4, r'在光滑的水平面上，質量為 0.60 kg 的圓盤 A 以 4.0 %s 撞向質量為 0.20 kg 的靜止圓盤 B。碰撞後 A 以 2.5 %s 沿原方向運動。求碰撞後 B 的速率及碰撞中損失的動能。' % (MS, MS),
  r'On a smooth horizontal surface, puck A of mass 0.60 kg moving at 4.0 %s hits a stationary puck B of mass 0.20 kg. After the collision A moves on in the same direction at 2.5 %s. Find the speed of B after the collision and the kinetic energy lost in the collision.' % (MS, MS),
  r'$(0.60)(4.0)=(0.60)(2.5)+0.20v_B$，$v_B=%s$ %s \quad 1M+1A\\損失 $=\dfrac{1}{2}(0.60)(4.0)^2-\dfrac{1}{2}(0.60)(2.5)^2-\dfrac{1}{2}(0.20)(4.5)^2=%s$ J \quad 1A' % (sf(vB, 2), MS, sf(L, 2)),
  r'$(0.60)(4.0)=(0.60)(2.5)+0.20v_B$, $v_B=%s$ %s \quad 1M+1A\\Loss $=\dfrac{1}{2}(0.60)(4.0)^2-\dfrac{1}{2}(0.60)(2.5)^2-\dfrac{1}{2}(0.20)(4.5)^2=%s$ J \quad 1A' % (sf(vB, 2), MS, sf(L, 2)))

vc = (4.0 * 2.0 - 1.0 * 5.0) / 5.0
L = KE(4.0, 2.0) + KE(1.0, 5.0) - KE(5.0, vc)
ok(vc, 0.60); ok(L, 19.6)
s(2, 3, 4, r'在光滑的水平面上，一架質量為 4.0 kg 的玩具車以 2.0 %s 向右行駛，與以 5.0 %s 向左行駛、質量為 1.0 kg 的另一架玩具車迎頭相撞，碰撞後兩車扣在一起。求碰撞中損失的動能。' % (MS, MS),
  r'On a smooth horizontal surface, a toy car of mass 4.0 kg moving to the right at 2.0 %s collides head-on with another toy car of mass 1.0 kg moving to the left at 5.0 %s. The cars lock together. Find the kinetic energy lost in the collision.' % (MS, MS),
  r'取向右為正：$(4.0)(2.0)+(1.0)(-5.0)=5.0v$，$v=%s$ %s \quad 1M\\碰撞前 KE $=8.0+12.5=20.5$ J，碰撞後 KE $=\dfrac{1}{2}(5.0)(%s)^2=%s$ J \quad 1M\\損失 $=%s$ J \quad 1A' % (sf(vc, 2), MS, sf(vc, 2), sf(KE(5.0, vc), 2), sf(L, 3)),
  r'Taking rightwards as positive: $(4.0)(2.0)+(1.0)(-5.0)=5.0v$, $v=%s$ %s \quad 1M\\KE before $=8.0+12.5=20.5$ J, KE after $=\dfrac{1}{2}(5.0)(%s)^2=%s$ J \quad 1M\\Loss $=%s$ J \quad 1A' % (sf(vc, 2), MS, sf(vc, 2), sf(KE(5.0, vc), 2), sf(L, 3)))

dT = 2 * KE(0.20, 6.0) / (0.40 * 130)
s(2, 3, 4, r'兩塊相同的鉛塊，每塊質量 0.20 kg，在光滑的水平面上以 6.0 %s 的速率相向而行，迎頭相撞後黏在一起並停下。假設損失的動能全部變成鉛塊的內能。鉛的比熱容為 130 J kg$^{-1}$ $^\circ$C$^{-1}$。求鉛塊的溫度上升。' % MS,
  r'Two identical lead blocks, each of mass 0.20 kg, move towards each other at 6.0 %s on a smooth horizontal surface. They collide head-on, stick together and stop. Assume that all the kinetic energy lost becomes internal energy of the lead. The specific heat capacity of lead is 130 J kg$^{-1}$ $^\circ$C$^{-1}$. Find the rise in temperature of the lead.' % MS,
  r'損失的動能 $=2\times\dfrac{1}{2}(0.20)(6.0)^2=7.2$ J \quad 1M\\$7.2=(0.40)(130)\Delta T$ \quad 1M\\$\Delta T=%s$ $^\circ$C \quad 1A' % sf(dT, 3),
  r'KE lost $=2\times\dfrac{1}{2}(0.20)(6.0)^2=7.2$ J \quad 1M\\$7.2=(0.40)(130)\Delta T$ \quad 1M\\$\Delta T=%s$ $^\circ$C \quad 1A' % sf(dT, 3))

vb = math.sqrt(2 * G * 0.20)
ud = vb * 0.40 / 0.020
s(3, 3, 4, r'一枝質量為 0.020 kg 的飛鏢水平射入一個以繩懸掛、質量為 0.380 kg 的靜止木塊，並留在木塊內。木塊隨即擺動，最多升起 0.20 m。空氣阻力可略去不計。%s求飛鏢射入木塊前的速率。' % GG,
  r'A dart of mass 0.020 kg is fired horizontally into a stationary wooden block of mass 0.380 kg hanging on strings and stays in it. The block then swings and rises by at most 0.20 m. Air resistance is negligible. %s Find the speed of the dart before it enters the block.' % GE,
  r'$v=\sqrt{2(9.81)(0.20)}=%s$ %s \quad 1M\\$(0.020)u=(0.400)(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vb, 3), MS, sf(vb, 3), sf(ud, 3), MS),
  r'$v=\sqrt{2(9.81)(0.20)}=%s$ %s \quad 1M\\$(0.020)u=(0.400)(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vb, 3), MS, sf(vb, 3), sf(ud, 3), MS))

vc = 900 * 12.0 / 2100
L = KE(900, 12.0) - KE(2100, vc)
s(2, 3, 4, r'一架質量為 900 kg 的汽車以 12 %s 從後撞向一架靜止、質量為 1200 kg 的汽車，兩車扣在一起。碰撞期間路面的摩擦力可略去不計。求碰撞中損失的動能。' % MS,
  r'A car of mass 900 kg moving at 12 %s crashes into the back of a stationary car of mass 1200 kg, and the two cars lock together. Friction from the road during the collision is negligible. Find the kinetic energy lost in the collision.' % MS,
  r'$(900)(12)=(2100)v$，$v=%s$ %s \quad 1M\\碰撞前 KE $=%s$ J，碰撞後 KE $=%s$ J \quad 1M\\損失 $=%s$ J \quad 1A' % (sf(vc, 3), MS, sci(KE(900, 12.0), 3), sci(KE(2100, vc), 3), sci(L, 3)),
  r'$(900)(12)=(2100)v$, $v=%s$ %s \quad 1M\\KE before $=%s$ J, KE after $=%s$ J \quad 1M\\Loss $=%s$ J \quad 1A' % (sf(vc, 3), MS, sci(KE(900, 12.0), 3), sci(KE(2100, vc), 3), sci(L, 3)))

m1, u, m2 = 0.60, 0.75, 0.15
vc = m1 * u / (m1 + m2)
L = KE(m1, u) - KE(m1 + m2, vc)
ok(vc, 0.60); ok(L, 0.03375)
s(1, 2, 3, r'在一條水平氣軌上，質量為 0.60 kg 的滑車以 0.75 %s 撞向質量為 0.15 kg 的靜止滑車，兩車黏在一起以 %s %s 運動。求碰撞中損失的動能。' % (MS, sf(vc, 2), MS),
  r'On a horizontal air track, a glider of mass 0.60 kg moving at 0.75 %s hits a stationary glider of mass 0.15 kg. The gliders stick together and move at %s %s. Find the kinetic energy lost in the collision.' % (MS, sf(vc, 2), MS),
  r'$\dfrac{1}{2}(0.60)(0.75)^2-\dfrac{1}{2}(0.75)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vc, 2), sf(L, 3)), r'$\dfrac{1}{2}(0.60)(0.75)^2-\dfrac{1}{2}(0.75)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vc, 2), sf(L, 3)))

mA, u, vA = 0.40, 2.5, 1.5
pB, KB = mA * (u - vA), KE(mA, u) - KE(mA, vA)
vB = 2 * KB / pB
mB = pB / vB
ok(vB, 4.0); ok(mB, 0.10)
s(3, 3, 4, r'在光滑的水平面上，質量為 0.40 kg 的球 A 以 2.5 %s 撞向一個靜止的球 B，發生彈性正碰。碰撞後 A 以 1.5 %s 沿原方向運動。求碰撞後 B 的速率及 B 的質量。' % (MS, MS),
  r'On a smooth horizontal surface, ball A of mass 0.40 kg moving at 2.5 %s has an elastic head-on collision with a stationary ball B. After the collision A moves on in the same direction at 1.5 %s. Find the speed of B after the collision and the mass of B.' % (MS, MS),
  r'動量：$m_Bv_B=0.40(2.5-1.5)=0.40$ \quad 1M\\動能：$\dfrac{1}{2}m_Bv_B^2=\dfrac{1}{2}(0.40)(2.5^2-1.5^2)=0.80$ J \quad 1M\\$v_B=\dfrac{2(0.80)}{0.40}=%s$ %s，$m_B=%s$ kg \quad 1A' % (sf(vB, 2), MS, sf(mB, 2)),
  r'Momentum: $m_Bv_B=0.40(2.5-1.5)=0.40$ \quad 1M\\KE: $\dfrac{1}{2}m_Bv_B^2=\dfrac{1}{2}(0.40)(2.5^2-1.5^2)=0.80$ J \quad 1M\\$v_B=\dfrac{2(0.80)}{0.40}=%s$ %s, $m_B=%s$ kg \quad 1A' % (sf(vB, 2), MS, sf(mB, 2)))

L = KE(0.45, 12.0) - KE(0.45, 9.0)
s(1, 2, 3, r'一個質量為 0.45 kg 的手球以 12 %s 垂直撞向一幅牆，然後以 9.0 %s 沿原路反彈。求手球在撞擊中損失的動能。' % (MS, MS),
  r'A handball of mass 0.45 kg hits a wall at right angles at 12 %s and rebounds along its original path at 9.0 %s. Find the kinetic energy lost by the ball in the impact.' % (MS, MS),
  r'$\dfrac{1}{2}(0.45)(12^2-9.0^2)$ \quad 1M\\$=%s$ J \quad 1A' % sf(L, 3), r'$\dfrac{1}{2}(0.45)(12^2-9.0^2)$ \quad 1M\\$=%s$ J \quad 1A' % sf(L, 3))

vc = 0.50 * 8.0 / 2.0
d = KE(2.0, vc) / 2.0
ok(d, 2.0)
s(2, 3, 4, r'一團質量為 0.50 kg 的泥膠以 8.0 %s 水平撞向一塊靜止在粗糙水平地面上、質量為 1.5 kg 的木塊，並黏在木塊上。碰撞時間極短。之後木塊滑行時所受的摩擦力為 2.0 N。求木塊滑行的距離。' % MS,
  r'A lump of plasticine of mass 0.50 kg moving horizontally at 8.0 %s hits a wooden block of mass 1.5 kg at rest on a rough horizontal floor and sticks to it. The collision time is very short. The frictional force on the block as it slides afterwards is 2.0 N. Find the distance the block slides.' % MS,
  r'$(0.50)(8.0)=(2.0)v$，$v=%s$ %s \quad 1M\\$\dfrac{1}{2}(2.0)(%s)^2=2.0d$ \quad 1M\\$d=%s$ m \quad 1A' % (sf(vc, 2), MS, sf(vc, 2), sf(d, 2)),
  r'$(0.50)(8.0)=(2.0)v$, $v=%s$ %s \quad 1M\\$\dfrac{1}{2}(2.0)(%s)^2=2.0d$ \quad 1M\\$d=%s$ m \quad 1A' % (sf(vc, 2), MS, sf(vc, 2), sf(d, 2)))

m1, u1, m2, u2 = 2.0e4, 3.0, 1.0e4, 1.5
vc = (m1 * u1 + m2 * u2) / (m1 + m2)
L = KE(m1, u1) + KE(m2, u2) - KE(m1 + m2, vc)
ok(vc, 2.5); ok(L, 7500)
s(2, 3, 4, r'在一條光滑的水平路軌上，質量為 $2.0\times10^{4}$ kg 的車卡以 3.0 %s 從後撞向以 1.5 %s 同向行駛、質量為 $1.0\times10^{4}$ kg 的車卡，兩卡掛接在一起。求碰撞中損失的動能。' % (MS, MS),
  r'On a smooth horizontal track, a wagon of mass $2.0\times10^{4}$ kg moving at 3.0 %s runs into the back of a wagon of mass $1.0\times10^{4}$ kg moving in the same direction at 1.5 %s, and the wagons couple together. Find the kinetic energy lost in the collision.' % (MS, MS),
  r'$(2.0\times10^{4})(3.0)+(1.0\times10^{4})(1.5)=(3.0\times10^{4})v$，$v=%s$ %s \quad 1M\\碰撞前 KE $=%s$ J，碰撞後 KE $=%s$ J \quad 1M\\損失 $=%s$ J \quad 1A' % (sf(vc, 2), MS, sci(KE(m1, u1) + KE(m2, u2), 4), sci(KE(m1 + m2, vc), 4), sci(L, 2)),
  r'$(2.0\times10^{4})(3.0)+(1.0\times10^{4})(1.5)=(3.0\times10^{4})v$, $v=%s$ %s \quad 1M\\KE before $=%s$ J, KE after $=%s$ J \quad 1M\\Loss $=%s$ J \quad 1A' % (sf(vc, 2), MS, sci(KE(m1, u1) + KE(m2, u2), 4), sci(KE(m1 + m2, vc), 4), sci(L, 2)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if id(q) in COR:
            c = COR[id(q)]
            i = 'ABCD'.index(q['answer'])
            if 'opts' in q:
                assert q['opts'][i] == c, (q['opts'], c)
            else:
                assert q['opts_zh'][i] == (c[0] if isinstance(c, tuple) else c) and q['opts_en'][i] == (c[1] if isinstance(c, tuple) else c)
    n = Counter()
    for q in Q:
        n[(q['topic'], q['kind'])] += 1
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    want = {'coll': (33, 20, 13), 'cons': (17, 10, 7)}
    for t, (a, b, c) in want.items():
        assert (n[(t, 'MC')], n[(t, 'SQ')], n[(t, 'S')]) == (a, b, c), (t, n)
    assert len(Q) == 100
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    return d, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_SC = _selfcheck()
