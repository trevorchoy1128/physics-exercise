# B4 新題批次 B4-b5：連接體（conn）及滑輪（pulley）——兩步法，附隔離體圖
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'conn': {'zh': '連接體', 'en': 'Connected bodies'},
          'pulley': {'zh': '滑輪', 'en': 'Pulleys'}}
g = 9.81
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r' (Take $g=9.81$ m s$^{-2}$.)'
MS2 = r' m s$^{-2}$'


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
    return r'$%s\times10^{%d}$' % (m, e)


def N(x, n=3):
    return sf(x, n) + ' N'


def SN(x, n=3):
    return sci(x, n) + ' N'


def A(x, n=3):
    return sf(x, n) + MS2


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


def ceiling(x1, x2, y):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.15, y, x, y + 0.15)
        x += 0.25
    return s


def box(x1, y1, x2, y2, lab=None, fill='gray!15'):
    s = r'\filldraw[fill=%s,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x1, y1, x2, y2)
    if lab:
        s += r'\node[align=center,font=\footnotesize] at (%.3f,%.3f) {%s};' % ((x1 + x2) / 2, (y1 + y2) / 2, lab)
    return s


def harrow(x1, x2, y, lab=None, pos='above'):
    s = r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f)' % (x1, y, x2, y)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def varrow(x, y1, y2, lab=None, pos='right'):
    s = r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f)' % (x, y1, x, y2)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def spring_bal(x1, x2, y):
    """兩方塊之間的彈簧秤（水平）。"""
    m = (x1 + x2) / 2
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, m - 0.4, y, m + 0.4, y, x2, y)
    s += r'\filldraw[fill=white,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (m - 0.4, y - 0.14, m + 0.4, y + 0.14)
    s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (m - 0.25, y, m + 0.25, y)
    return s


def hblocks(blocks, joins=None, pull=None, push=None, left=None, w=1.3, h=1.0, gap=1.1, extra=''):
    """水平面上的一行方塊。blocks: [文字...]（左至右）；joins: 每個間隙 'r' 繩 / 't' 緊貼 / 's' 彈簧秤。
    pull=標籤：右方方塊被向右拉；push=標籤：左方方塊被由左向右推；left=標籤：最左方塊被向左拉。"""
    joins = joins or ['r'] * (len(blocks) - 1)
    xs = []
    x = 0.0
    for i, bl in enumerate(blocks):
        bw = bl[1] if isinstance(bl, tuple) else w
        xs.append((x, x + bw))
        x += bw
        if i < len(joins):
            x += 0 if joins[i] == 't' else (gap if joins[i] == 'r' else 1.6)
    x0 = -1.6 if (push or left) else -0.5
    x1 = xs[-1][1] + (1.8 if pull else 0.5)
    b = PIC + ground(x0, x1, 0)
    for i, bl in enumerate(blocks):
        lab = bl[0] if isinstance(bl, tuple) else bl
        b += box(xs[i][0], 0, xs[i][1], h, lab)
    for i, j in enumerate(joins):
        a, c = xs[i][1], xs[i + 1][0]
        if j == 'r':
            b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (a, h / 2, c, h / 2)
        elif j == 's':
            b += spring_bal(a, c, h / 2)
    if pull:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xs[-1][1], h / 2, xs[-1][1] + 0.25, h / 2)
        b += harrow(xs[-1][1] + 0.25, xs[-1][1] + 1.6, h / 2, pull)
    if push:
        b += harrow(-1.45, 0, h / 2, push)
    if left:
        b += r'\draw[thick] (0,%.3f) -- (-0.25,%.3f);' % (h / 2, h / 2)
        b += harrow(-0.25, -1.55, h / 2, left)
    return b + extra + END


def fbd(cx, cy, lab, forces, w=0.9, h=0.6):
    """隔離體圖：方塊中心 (cx,cy)。forces: [(方向 'R'/'L'/'U'/'D', 長度, 標籤, 'pull'/'push')]。"""
    s = box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, lab, 'gray!8')
    for f in forces:
        d, ln, fl = f[0], f[1], f[2]
        kind = f[3] if len(f) > 3 else 'pull'
        off = f[4] if len(f) > 4 else 0.0
        if d in 'RL':
            k = 1 if d == 'R' else -1
            y = cy + off
            if kind == 'pull':
                xa = cx + k * w / 2
                s += harrow(xa, xa + k * ln, y, fl)
            else:
                xb = cx - k * w / 2
                s += harrow(xb - k * ln, xb, y, fl)
        else:
            k = 1 if d == 'U' else -1
            x = cx + off
            if kind == 'pull':
                ya = cy + k * h / 2
                s += varrow(x, ya, ya + k * ln, fl)
            else:
                yb = cy - k * h / 2
                s += varrow(x, yb - k * ln, yb, fl)
    return s


def fbdfig(items):
    """items: [(cx, cy, lab, forces), ...] 組成一幅隔離體圖。"""
    return PIC + ''.join(fbd(*it) for it in items) + END


def opt4(panels, sep=3.9, top=0.95):
    s = PIC
    for i, p in enumerate(panels):
        s += r'\begin{scope}[shift={(%.2f,0)}]%s\node[font=\sffamily\bfseries] at (-1.55,%.2f) {%s};\end{scope}' % (
            i * sep, p, top, 'ABCD'[i])
    return s + END


def vhang(blocks, top_lab, w=1.6, h=1.0, gap=0.8, hook=True):
    """豎直吊着的一串方塊（由上至下），最上面以纜索向上拉。"""
    b = PIC
    y = 0.0
    ys = []
    for i, bl in enumerate(blocks):
        ys.append((y - h, y))
        y -= h + gap
    b += r'\draw[thick] (0,0) -- (0,1.0);'
    b += varrow(0, 1.0, 1.9, top_lab)
    for i, bl in enumerate(blocks):
        b += box(-w / 2, ys[i][0], w / 2, ys[i][1], bl)
        if i < len(blocks) - 1:
            b += r'\draw[thick] (0,%.3f) -- (0,%.3f);' % (ys[i][0], ys[i + 1][1])
    return b + END


def pulley_wheel(x, y, r=0.28):
    return (r'\filldraw[fill=white,draw=black,thick] (%.3f,%.3f) circle (%.3f);' % (x, y, r) +
            r'\fill (%.3f,%.3f) circle (1.3pt);' % (x, y))


def table_pulley(M, m, h=None, rough=False, Mw=1.5, cart2=None, hang_y=-1.3, extra='', join='r'):
    """桌面方塊 M 經桌邊滑輪連懸掛物 m。cart2：桌面上再多一個方塊（在 M 左邊，以繩連 M）。h：懸掛物離地高度標籤。"""
    r = 0.28
    px, py = 0.35, 0.35
    bh = 0.7
    sy = py + r  # 繩在滑輪頂的高度
    b = PIC
    x_left = -4.8 if cart2 else -3.4
    b += r'\draw[thick] (%.2f,0) -- (0,0);' % x_left
    b += r'\draw[thick] (%.2f,0) -- (%.2f,-0.25) -- (0,-0.25) -- (0,0);' % (x_left, x_left)
    b += r'\draw[thick] (%.2f,-0.25) -- (%.2f,-2.9) (-0.25,-0.25) -- (-0.25,-2.9);' % (x_left + 0.25, x_left + 0.25)
    if rough:
        xx = x_left + 0.1
        while xx < -0.1:
            b += r'\draw[thin,gray] (%.3f,0) -- (%.3f,-0.12);' % (xx, xx - 0.12)
            xx += 0.2
    b += r'\draw[thick] (-0.1,0) -- (%.3f,%.3f);' % (px, py)
    b += r'\draw[thick] (-0.1,-0.25) -- (%.3f,%.3f);' % (px, py)
    bx2 = -0.9
    bx1 = bx2 - Mw
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=90,end angle=0,radius=%.3f] -- (%.3f,%.3f);' % (
        bx2, sy, px, sy, r, px + r, hang_y)
    b += box(bx1, 0, bx2, sy + 0.25, M)
    if cart2:
        c2 = bx1 - 1.0 - 1.1
        b += box(c2, 0, c2 + 1.1, sy + 0.25, cart2)
        if join == 'r':
            b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (c2 + 1.1, sy, bx1, sy)
    b += pulley_wheel(px, py, r)
    hx = px + r
    b += box(hx - 0.6, hang_y - 0.9, hx + 0.6, hang_y, m)
    if h:
        fy = -2.9
        b += ground(hx - 1.0, hx + 1.9, fy)
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (hx + 0.65, hang_y - 0.9, hx + 1.35, hang_y - 0.9)
        b += r'\draw[<->] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,right,inner sep=2pt] {%s};' % (hx + 1.2, hang_y - 0.9, hx + 1.2, fy, h)
    return b + extra + END


def atwood(L, R, yL=-1.6, yR=-2.6, h=None, hside='R', rider=None, extra=''):
    """固定在天花板的滑輪，兩邊各掛一個物體。yL、yR：兩物體頂的 y。"""
    r = 0.7
    b = PIC + ceiling(-1.5, 1.5, 1.2)
    b += r'\draw[thick] (0,1.2) -- (0,0);'
    b += pulley_wheel(0, 0, r)
    b += r'\draw[thick] (%.3f,0) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (-r, -r, yL, r, r, yR)
    b += r'\draw[thick] (%.3f,0) arc[start angle=180,end angle=0,radius=%.3f];' % (-r, r)
    bw, bh = 1.25, 0.9
    b += box(-r - bw / 2, yL - bh, -r + bw / 2, yL, L)
    b += box(r - bw / 2, yR - bh, r + bw / 2, yR, R)
    if rider:
        side, lab = rider
        xc = -r if side == 'L' else r
        yt = yL if side == 'L' else yR
        b += box(xc - 0.3, yt, xc + 0.3, yt + 0.28, None, 'gray!45')
        k = -1 if side == 'L' else 1
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (xc + k * 0.3, yt + 0.14, xc + k * 0.85, yt + 0.5)
        b += r'\node[%s,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % ('left' if k < 0 else 'right', xc + k * 0.85, yt + 0.5, lab)
    if h:
        fy = min(yL, yR) - bh - 1.4
        b += ground(-2.1, 2.5, fy)
        xc = r if hside == 'R' else -r
        yb = (yR if hside == 'R' else yL) - bh
        k = 1 if hside == 'R' else -1
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (xc + k * 0.65, yb, xc + k * 1.3, yb)
        b += r'\draw[<->] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (
            xc + k * 1.15, yb, xc + k * 1.15, fy, 'right' if k > 0 else 'left', h)
    return b + extra + END


def twoside(P, Q, R, rough=False, yP=-1.2, yR=-1.2):
    """桌面中間方塊 Q，兩邊經滑輪各掛 P（左）、R（右）。"""
    r = 0.28
    bh = 0.7
    W = 2.6
    b = PIC
    b += r'\draw[thick] (%.2f,0) -- (%.2f,0) -- (%.2f,-0.25) -- (%.2f,-0.25) -- cycle;' % (-W, W, W, -W)
    b += r'\draw[thick] (%.2f,-0.25) -- (%.2f,-2.6) (%.2f,-0.25) -- (%.2f,-2.6);' % (-W + 0.25, -W + 0.25, W - 0.25, W - 0.25)
    if rough:
        xx = -W + 0.1
        while xx < W - 0.1:
            b += r'\draw[thin,gray] (%.3f,0) -- (%.3f,-0.12);' % (xx, xx - 0.12)
            xx += 0.2
    sy = 0.35 + r
    for k in (-1, 1):
        px = k * (W + 0.35)
        b += r'\draw[thick] (%.3f,0) -- (%.3f,0.35) (%.3f,-0.25) -- (%.3f,0.35);' % (k * (W - 0.1), px, k * (W - 0.1), px)
        b += pulley_wheel(px, 0.35, r)
        yb = yP if k < 0 else yR
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=90,end angle=%d,radius=%.3f] -- (%.3f,%.3f);' % (
            k * 0.75, sy, px, sy, 90 - 90 * k, r, px + k * r, yb)
        hx = px + k * r
        b += box(hx - 0.58, yb - 0.9, hx + 0.58, yb, P if k < 0 else R)
    b += box(-0.75, 0, 0.75, sy + 0.25, Q)
    return b + END


def stacked(top, bot, F=None, on='bot', side='R', tw=1.0, bw=3.0):
    """方塊 top 放在木板 bot 上，木板在水平地面上。F 作用在 bot 或 top。"""
    b = PIC + ground(-2.2, bw + 2.2, 0)
    bh, th = 0.45, 0.65
    b += box(0, 0, bw, bh, bot)
    tx = (bw - tw) / 2
    b += box(tx, bh, tx + tw, bh + th, top)
    if F:
        if on == 'bot':
            y, xr, xl = bh / 2, bw, 0
        else:
            y, xr, xl = bh + th / 2, tx + tw, tx
        if side == 'R':
            b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xr, y, xr + 0.2, y)
            b += harrow(xr + 0.2, xr + 1.5 if on == 'bot' else bw + 1.5, y, F)
        else:
            b += harrow(xl - 1.5 if on == 'bot' else -1.5, xl, y, F)
    return b + END


def train(n_w, loco_lab, wag_lab, F=None, w=1.05, h=0.6, gap=0.35, lw=1.5, labels=None):
    """右邊是機車，左邊拖着 n_w 卡車廂。"""
    b = PIC
    x = 0.0
    xs = []
    for i in range(n_w):
        xs.append(x)
        x += w + gap
    lx = x
    total = lx + lw
    b += r'\draw[thick] (-0.4,0) -- (%.3f,0);' % (total + (1.8 if F else 0.4))
    for i, x0 in enumerate(xs):
        lab = labels[i] if labels else wag_lab
        b += box(x0, 0.12, x0 + w, 0.12 + h, lab)
        b += r'\draw (%.3f,0.06) circle (0.06) (%.3f,0.06) circle (0.06);' % (x0 + 0.22, x0 + w - 0.22)
        nxt = x0 + w + gap
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0 + w, 0.12 + h / 2, nxt, 0.12 + h / 2)
    b += box(lx, 0.12, lx + lw, 0.12 + h + 0.2, loco_lab, 'gray!30')
    b += r'\draw (%.3f,0.06) circle (0.06) (%.3f,0.06) circle (0.06);' % (lx + 0.25, lx + lw - 0.25)
    if F:
        b += harrow(lx + lw + 0.1, lx + lw + 1.6, 0.12 + h / 2, F)
    return b + END


def tow(car, trailer, F=None, Fl=None, rl=None, ww=1.6, cw=2.0, h=0.75):
    """拖車：左邊拖卡 trailer，右邊汽車 car，以拖桿連接。Fl：汽車驅動力；rl=(拖卡阻力, 汽車阻力)。"""
    b = PIC + ground(-1.8, ww + 1.0 + cw + 2.0, 0)
    b += box(0, 0.18, ww, 0.18 + h, trailer)
    cx = ww + 1.0
    b += box(cx, 0.18, cx + cw, 0.18 + h, car, 'gray!30')
    for x in (0.3, ww - 0.3, cx + 0.35, cx + cw - 0.35):
        b += r'\filldraw[fill=white,draw=black] (%.3f,0.09) circle (0.09);' % x
    b += r'\draw[line width=1.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (ww, 0.18 + h / 2, cx, 0.18 + h / 2)
    if Fl:
        b += harrow(cx + cw + 0.1, cx + cw + 1.6, 0.18 + h / 2, Fl)
    if rl:
        if rl[0]:
            b += harrow(-0.1, -1.6, 0.18 + h / 2, rl[0])
        if rl[1]:
            b += harrow(cx + cw / 2 + 0.2, cx + cw / 2 - 0.9, 0.18 + h + 0.35, rl[1])
    return b + END


def vtgraph(t_end, v_end, tl, vl, xlab=r'$t$ / s', ylab=r'$v$ / m s$^{-1}$', segs=None):
    """簡單 v–t 圖：由 (0,0) 直線到 (t_end, v_end)；segs 可另給 [(t,v),...] 折線。"""
    W, H = 4.2, 2.6
    b = PIC + r'\draw[->] (0,0) -- (%.2f,0) node[right] {%s}; \draw[->] (0,0) -- (0,%.2f) node[above] {%s};' % (W + 0.4, xlab, H + 0.4, ylab)
    pts = segs or [(0, 0), (t_end, v_end)]
    tm = max(p[0] for p in pts)
    vm = max(p[1] for p in pts)
    X = lambda t: t / tm * W
    Y = lambda v: v / vm * H
    b += r'\draw[thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(t), Y(v)) for t, v in pts) + ';'
    for t, v in pts[1:]:
        b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (X(t), X(t), Y(v), Y(v))
        b += r'\node[below] at (%.3f,0) {%s};' % (X(t), tl.get(t, sf(t, 2)) if isinstance(tl, dict) else tl)
        b += r'\node[left] at (0,%.3f) {%s};' % (Y(v), vl.get(v, sf(v, 2)) if isinstance(vl, dict) else vl)
    b += r'\node[below left] at (0,0) {0};'
    return b + END


def table(rows, cw=1.45, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
_rng = random.Random(4505)
LETTERS = list('A' * 13 + 'B' * 13 + 'C' * 12 + 'D' * 12)
_rng.shuffle(LETTERS)
_li = [0]


def _o(v, lang):
    return v if not isinstance(v, tuple) else (v[0] if lang == 'zh' else v[1])


def mc(diff, topic, zh, en, correct, wrongs, why_zh, why_en, panels=None, **kw):
    """wrongs: [(選項, 中文成因, 英文成因), ...]；panels=(正確圖, [錯誤圖...]) 時選項為圖 A–D。"""
    letter = LETTERS[_li[0]]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    ws = list(wrongs)
    order = ws[:pos] + [None] + ws[pos:]
    rz, re_ = [], []
    for i, w_ in enumerate(order):
        if w_ is not None and (w_[1] or w_[2]):
            rz.append('%s：%s' % ('ABCD'[i], w_[1]))
            re_.append('%s: %s' % ('ABCD'[i], w_[2]))
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter}
    if panels:
        cp, wp = panels
        pl = list(wp)
        pl.insert(pos, cp)
        d['fig'] = opt4(pl)
        opts = ['A', 'B', 'C', 'D']
        d['opts'] = opts
        CHECK.append((opts, letter, letter))
    else:
        opts = [correct if w_ is None else w_[0] for w_ in order]
        if any(isinstance(o, tuple) for o in opts):
            d['opts_zh'] = [_o(o, 'zh') for o in opts]
            d['opts_en'] = [_o(o, 'en') for o in opts]
            CHECK.append((d['opts_zh'], _o(correct, 'zh'), letter))
            CHECK.append((d['opts_en'], _o(correct, 'en'), letter))
        else:
            d['opts'] = opts
            CHECK.append((opts, correct, letter))
    d['why_zh'] = why_zh + ('' if not rz else ' ' + '；'.join(rz) + '。')
    d['why_en'] = why_en + ('' if not re_ else ' ' + '; '.join(re_) + '.')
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


Q = []
# =====================================================================
# 連接體 MC（33）
# =====================================================================
T_ = 'conn'

# C-MC1 易：兩小車以繩連接，求加速度
mX, mY, F = 1.6, 2.4, 12.0
a = F / (mX + mY)
Q.append(mc(1, T_,
    r'兩輛小車 X（1.6 kg）和 Y（2.4 kg）以一條輕繩連接，放在光滑水平桌面上。一個 12 N 的水平力向右拉 Y，如圖所示。兩車的加速度是多少？',
    r'Two trolleys X (1.6 kg) and Y (2.4 kg) are connected by a light string and placed on a smooth horizontal bench. A horizontal force of 12 N pulls Y to the right, as shown. What is the acceleration of the trolleys?',
    A(a), [(A(F / mY), '只用了 Y 的質量', 'only the mass of Y used'),
           (A(F / mX), '只用了 X 的質量', 'only the mass of X used'),
           (A((mX + mY) / F), '把 $m/F$ 當作加速度', '$m/F$ taken as the acceleration')],
    r'把兩車當作一個系統，繩的張力是內力：$a=\dfrac{F}{m_X+m_Y}=\dfrac{12}{1.6+2.4}=%s$ m s$^{-2}$。' % sf(a),
    r'Treat both trolleys as one system; the tension is an internal force: $a=\dfrac{F}{m_X+m_Y}=\dfrac{12}{1.6+2.4}=%s$ m s$^{-2}$.' % sf(a),
    fig=hblocks([r'X\\1.6 kg', r'Y\\2.4 kg'], pull='12 N')))

# C-MC2 易：繩張力
mP, mQ, F = 3.0, 1.0, 16.0
a = F / (mP + mQ)
Tq = mQ * a
Q.append(mc(1, T_,
    r'方塊 P（3.0 kg）和 Q（1.0 kg）以一條輕繩連接，放在光滑水平面上。一個 16 N 的水平力向右拉 P，Q 在 P 後面被繩拖着，如圖所示。繩的張力是多少？',
    r'Blocks P (3.0 kg) and Q (1.0 kg) are connected by a light string on a smooth horizontal surface. A horizontal force of 16 N pulls P to the right and Q is towed behind P by the string, as shown. What is the tension in the string?',
    N(Tq), [(N(F), '以為繩把整個拉力傳給 Q', 'thinking the string passes the whole pull to Q'),
            (N(mP * a), '用了 P 的質量', 'mass of P used'),
            (N(F / 2), '以為兩個方塊平分拉力', 'thinking the pull is shared equally')],
    r'整體：$a=\dfrac{16}{3.0+1.0}=%s$ m s$^{-2}$。隔離 Q：只有繩的張力作用在 Q 的水平方向，$T=m_Qa=1.0\times%s=%s$ N。' % (sf(a), sf(a), sf(Tq)),
    r'Whole system: $a=\dfrac{16}{3.0+1.0}=%s$ m s$^{-2}$. Isolate Q: the only horizontal force on Q is the tension, $T=m_Qa=1.0\times%s=%s$ N.' % (sf(a), sf(a), sf(Tq)),
    fig=hblocks([r'Q\\1.0 kg', r'P\\3.0 kg'], pull='16 N')))

# C-MC3 易：推兩個緊貼方塊，求接觸力
mA, mB, F = 2.0, 4.0, 18.0
a = F / (mA + mB)
Cf = mB * a
Q.append(mc(1, T_,
    r'兩個緊貼的方塊 A（2.0 kg）和 B（4.0 kg）放在光滑水平地面上。一個 18 N 的水平力由左向右推 A，如圖所示。A 施於 B 的力是多少？',
    r'Two blocks A (2.0 kg) and B (4.0 kg) are in contact on a smooth horizontal floor. A horizontal force of 18 N pushes A from the left, as shown. What is the force exerted by A on B?',
    N(Cf), [(N(F), '以為推力原封不動傳到 B', 'thinking the whole push is passed on to B'),
            (N(mA * a), '用了 A 的質量', 'mass of A used'),
            (N(F / 2), '以為兩個方塊平分推力', 'thinking the push is shared equally')],
    r'整體：$a=\dfrac{18}{2.0+4.0}=%s$ m s$^{-2}$。隔離 B：只有 A 推 B 的力，$P=m_Ba=4.0\times%s=%s$ N。' % (sf(a), sf(a), sf(Cf)),
    r'Whole system: $a=\dfrac{18}{2.0+4.0}=%s$ m s$^{-2}$. Isolate B: the only horizontal force on B is the push from A, $P=m_Ba=4.0\times%s=%s$ N.' % (sf(a), sf(a), sf(Cf)),
    fig=hblocks([r'A\\2.0 kg', r'B\\4.0 kg'], joins=['t'], push='18 N')))

# C-MC4 易：判斷題（繩連接兩方塊）
Q.append(mc(1, T_,
    r'兩個質量不同的方塊以一條輕繩連接，放在光滑水平面上，一個水平力 $F$ 拉着前面的方塊，兩者一起加速。以下哪些陳述是正確的？\par (1) 兩個方塊的加速度相同。\par (2) 繩施於前面方塊的力與繩施於後面方塊的力大小相同。\par (3) 兩個方塊所受的合力相同。',
    r'Two blocks of different masses are connected by a light string on a smooth horizontal surface. A horizontal force $F$ pulls the front block and they accelerate together. Which of the following statements are correct?\par (1) The two blocks have the same acceleration.\par (2) The force exerted by the string on the front block has the same magnitude as that on the rear block.\par (3) The resultant forces on the two blocks are the same.',
    st('12'), [(st('1'), '忽略了輕繩兩端張力相同', 'ignoring that a light string has the same tension at both ends'),
               (st('13'), '漏選 (2)，又誤以為合力相同', 'missing (2) and wrongly taking the resultant forces as equal'),
               (st('123'), '誤以為 (3) 也對：合力 $=ma$，質量不同則合力不同', 'wrongly accepting (3): resultant force $=ma$, so different masses give different resultant forces')],
    r'繩不伸長，兩方塊一起運動，加速度相同，(1) 對。輕繩兩端的張力相同，(2) 對。合力 $=ma$，質量不同則合力不同，(3) 錯。',
    r'The string does not stretch, so the blocks move together with the same acceleration: (1) is correct. A light string has the same tension at both ends: (2) is correct. Resultant force $=ma$; different masses give different resultant forces: (3) is wrong.'))

# C-MC5 易：火車第一個連接器
mw, n, a = 1.5e4, 4, 0.40
Tc = n * mw * a
Q.append(mc(1, T_,
    r'一部機車拉着 4 卡相同的貨卡在水平路軌上以 0.40 m s$^{-2}$ 的加速度前進，每卡貨卡的質量為 $1.5\times10^4$ kg，阻力可忽略。機車與第一卡貨卡之間的連接器的張力是多少？',
    r'A locomotive pulls 4 identical wagons along a horizontal track with an acceleration of 0.40 m s$^{-2}$. Each wagon has a mass of $1.5\times10^4$ kg. Resistance is negligible. What is the tension in the coupling between the locomotive and the first wagon?',
    SN(Tc, 2), [(SN(mw * a, 2), '只計一卡貨卡', 'only one wagon counted'),
                (SN(3 * mw * a, 2), '漏計一卡貨卡', 'one wagon missed'),
                (SN(5 * mw * a, 2), '把機車當作一卡貨卡也計入', 'the locomotive counted as a fifth wagon')],
    r'隔離 4 卡貨卡（看作一個物體）：連接器是唯一的水平力，$T=4m a=4\times1.5\times10^4\times0.40=%s$ N。' % sci(Tc, 2).strip('$'),
    r'Isolate the 4 wagons as one body: the coupling force is the only horizontal force, $T=4ma=4\times1.5\times10^4\times0.40=%s$ N.' % sci(Tc, 2).strip('$'),
    **figs(lambda L: train(4, '機車' if L == 'zh' else 'locomotive', '貨卡' if L == 'zh' else 'wagon', lw=1.9))))

# C-MC6 易：選隔離體圖（後面方塊）
Q.append(mc(1, T_,
    r'兩個方塊 X 和 Y 以一條輕繩連接，放在光滑水平面上。一個水平力 $F$ 向右拉 X，Y 在 X 後面被拖着，兩者一起加速，如圖所示。以下哪一幅是 Y 的隔離體圖（只畫水平方向的力）？$T$ 代表繩的張力。',
    r'Two blocks X and Y are connected by a light string on a smooth horizontal surface. A horizontal force $F$ pulls X to the right and Y is towed behind X; they accelerate together, as shown. Which of the following is the free-body diagram of Y (horizontal forces only)? $T$ is the tension in the string.',
    None, [(None, '張力方向錯了：繩只會把 Y 拉向 X', 'wrong direction: the string can only pull Y towards X'),
           (None, '$F$ 只作用在 X 上，不是 Y', '$F$ acts on X, not on Y'),
           (None, '$F$ 不作用在 Y 上；而且繩向左拉的是 X', '$F$ does not act on Y; it is X that the string pulls to the left')],
    r'Y 只與繩接觸（水平方向），繩把 Y 向右拉向 X，所以只有一個向右的 $T$。',
    r'Horizontally Y is touched only by the string, which pulls Y to the right towards X, so there is a single rightward force $T$.',
    panels=(fbd(0, 0, 'Y', [('R', 1.0, '$T$')]),
            [fbd(0, 0, 'Y', [('L', 1.0, '$T$')]), fbd(0, 0, 'Y', [('R', 1.0, '$F$')]),
             fbd(0, 0, 'Y', [('R', 1.0, '$F$'), ('L', 0.7, '$T$')])])))
Q[-1]['fig'] = hblocks(['Y', 'X'], pull='$F$').replace(END, '') + r'\begin{scope}[shift={(0,-2.2)}]' + Q[-1]['fig'].replace(PIC, '').replace(END, '') + r'\end{scope}' + END

# C-MC7 中：有摩擦，兩方塊
mR, mF, F, fR, fF = 2.0, 3.0, 30.0, 5.0, 3.0
a = (F - fR - fF) / (mR + mF)
Tt = mR * a + fR
Q.append(mc(2, T_,
    r'方塊 P（2.0 kg）和 Q（3.0 kg）以一條輕繩連接，放在粗糙水平地面上。一個 30 N 的水平力向右拉 Q，P 在 Q 後面被繩拖着。P 和 Q 所受的摩擦力分別為 5.0 N 和 3.0 N。繩的張力是多少？',
    r'Blocks P (2.0 kg) and Q (3.0 kg) are connected by a light string on a rough horizontal floor. A horizontal force of 30 N pulls Q to the right and P is towed behind Q. The friction on P and Q is 5.0 N and 3.0 N respectively. What is the tension in the string?',
    N(Tt), [(N(mR * a), '漏了 P 所受的摩擦力', 'friction on P omitted'),
            (N(F * mR / (mR + mF)), '完全忽略摩擦力，按質量比分 30 N', 'friction ignored completely; 30 N shared by mass ratio'),
            (N(mR * a - fR), '把 P 的摩擦力方向弄錯', 'friction on P taken in the wrong direction')],
    r'整體：$a=\dfrac{30-5.0-3.0}{2.0+3.0}=%s$ m s$^{-2}$。隔離 P：$T-5.0=2.0\times%s$，$T=%s$ N。' % (sf(a), sf(a), sf(Tt)),
    r'Whole system: $a=\dfrac{30-5.0-3.0}{2.0+3.0}=%s$ m s$^{-2}$. Isolate P: $T-5.0=2.0\times%s$, $T=%s$ N.' % (sf(a), sf(a), sf(Tt)),
    fig=hblocks([r'P\\2.0 kg', r'Q\\3.0 kg'], pull='30 N')))

# C-MC8 中：汽車拖拖卡，有阻力
mc_, mt, Fd, rc, rt = 1200.0, 600.0, 3600.0, 500.0, 400.0
a = (Fd - rc - rt) / (mc_ + mt)
Tb = mt * a + rt
Q.append(mc(2, T_,
    r'一輛 1200 kg 的汽車以拖桿拖着一架 600 kg 的拖卡在水平路上加速。汽車的驅動力為 3600 N，汽車和拖卡所受的阻力分別為 500 N 和 400 N，如圖所示。拖桿施於拖卡的力是多少？',
    r'A car of mass 1200 kg tows a trailer of mass 600 kg with a tow bar along a level road. The driving force on the car is 3600 N; the resistive forces on the car and the trailer are 500 N and 400 N respectively, as shown. What is the force exerted by the tow bar on the trailer?',
    N(Tb), [(N(mt * a), '漏了拖卡所受的阻力', 'resistance on the trailer omitted'),
            (N(Fd / 3), '忽略阻力，以質量比分驅動力', 'resistance ignored; driving force shared by mass ratio'),
            (N(Fd - mc_ * a), '隔離汽車時漏了汽車的阻力', 'resistance on the car omitted when isolating the car')],
    r'整體：$a=\dfrac{3600-500-400}{1200+600}=%s$ m s$^{-2}$。隔離拖卡：$T-400=600\times%s$，$T=%s$ N。' % (sf(a), sf(a), sf(Tb, 4)),
    r'Whole system: $a=\dfrac{3600-500-400}{1200+600}=%s$ m s$^{-2}$. Isolate the trailer: $T-400=600\times%s$, $T=%s$ N.' % (sf(a), sf(a), sf(Tb, 4)),
    **figs(lambda L: tow('汽車' if L == 'zh' else 'car', '拖卡' if L == 'zh' else 'trailer', Fl='3600 N', rl=('400 N', '500 N')))))

# C-MC9 中：剎車時拖桿的力
mcar, mtr, Fb = 1000.0, 500.0, 5000.0
a = Fb / (mcar + mtr)
Ft = mtr * a
Q.append(mc(2, T_,
    r'一輛 1000 kg 的汽車以拖桿拖着一架 500 kg 的拖卡在水平路上行駛。司機剎車，路面施於汽車的剎車力為 5000 N。拖卡沒有剎車，其他阻力可忽略。剎車期間，拖桿施於拖卡的力的大小和方向是怎樣的？',
    r'A car of mass 1000 kg tows a trailer of mass 500 kg with a tow bar along a level road. The driver brakes and the braking force from the road on the car is 5000 N. The trailer has no brakes and other resistive forces are negligible. During braking, what are the magnitude and direction of the force exerted by the tow bar on the trailer?',
    ('%s N，向後' % sci(Ft), '%s N, backwards' % sci(Ft)),
    [(('%s N，向前' % sci(Ft), '%s N, forwards' % sci(Ft)), '方向錯了：拖卡在減速，所受的力必定向後', 'wrong direction: the trailer is decelerating so the force on it must be backwards'),
     (('5000 N，向後', '5000 N, backwards'), '以為剎車力全部作用在拖卡上', 'thinking the whole braking force acts on the trailer'),
     (('%s N，向後' % sci(mcar * a), '%s N, backwards' % sci(mcar * a)), '用了汽車的質量', 'mass of the car used')],
    r'整體減速度 $a=\dfrac{5000}{1000+500}=%s$ m s$^{-2}$。拖卡只受拖桿的水平力，$F=500\times%s=%s$ N，方向向後（拖桿推着拖卡，使它減速）。' % (sf(a), sf(a), sci(Ft).strip('$')),
    r'Deceleration of the system $a=\dfrac{5000}{1000+500}=%s$ m s$^{-2}$. The only horizontal force on the trailer comes from the tow bar: $F=500\times%s=%s$ N, directed backwards (the bar pushes back on the trailer to slow it down).' % (sf(a), sf(a), sci(Ft).strip('$'))))

# C-MC10 中：起重機吊兩個貨箱，加速上升
mX, mY, a = 50.0, 30.0, 0.80
Ty = mY * (g + a)
Q.append(mc(2, T_,
    r'起重機的鋼纜吊着貨箱 X（50 kg），X 下面以一條輕繩吊着貨箱 Y（30 kg），如圖所示。兩個貨箱以 0.80 m s$^{-2}$ 的加速度向上加速。連接 X 和 Y 的繩的張力是多少？' + GZ,
    r'The steel cable of a crane holds crate X (50 kg), and crate Y (30 kg) hangs below X on a light rope, as shown. The crates accelerate upwards at 0.80 m s$^{-2}$. What is the tension in the rope joining X and Y?' + GE,
    N(Ty), [(N(mY * g), '忽略了加速度', 'acceleration ignored'),
            (N(mY * a), '漏了 Y 的重量', 'weight of Y omitted'),
            (N((mX + mY) * (g + a)), '算了鋼纜的張力', 'tension in the cable found instead')],
    r'隔離 Y：$T-m_Yg=m_Ya$，$T=30\times(9.81+0.80)=%s$ N。' % sf(Ty),
    r'Isolate Y: $T-m_Yg=m_Ya$, $T=30\times(9.81+0.80)=%s$ N.' % sf(Ty),
    fig=vhang([r'X\\50 kg', r'Y\\30 kg'], '$T_{\\rm cable}$')))

# C-MC11 中：已知鋼纜拉力，求下方繩張力
mX, mY, Tcb = 60.0, 40.0, 1200.0
a = Tcb / (mX + mY) - g
Ty = mY * (g + a)
Q.append(mc(2, T_,
    r'一條鋼纜以 1200 N 的力豎直向上拉貨箱 X（60 kg），X 下面以一條輕繩吊着貨箱 Y（40 kg）。兩個貨箱一起向上加速。連接 X 和 Y 的繩的張力是多少？' + GZ,
    r'A cable pulls crate X (60 kg) vertically upwards with a force of 1200 N. Crate Y (40 kg) hangs below X on a light rope. The two crates accelerate upwards together. What is the tension in the rope joining X and Y?' + GE,
    N(Ty), [(N(mY * g), '忽略了加速度', 'acceleration ignored'),
            (N(Tcb * mX / (mX + mY)), '按質量比分時用了 X 的質量', 'mass of X used in the ratio'),
            (N(mY * a), '漏了 Y 的重量', 'weight of Y omitted')],
    r'整體：$a=\dfrac{1200-100\times9.81}{100}=%s$ m s$^{-2}$。隔離 Y：$T=40\times(9.81+%s)=%s$ N（即 $1200\times\dfrac{40}{100}$）。' % (sf(a), sf(a), sf(Ty)),
    r'Whole system: $a=\dfrac{1200-100\times9.81}{100}=%s$ m s$^{-2}$. Isolate Y: $T=40\times(9.81+%s)=%s$ N (i.e. $1200\times\dfrac{40}{100}$).' % (sf(a), sf(a), sf(Ty))))

# C-MC12 中：逆向求後面方塊的質量
F, mA, T = 20.0, 4.0, 8.0
a = (F - T) / mA
mB = T / a
Q.append(mc(2, T_,
    r'方塊 A（4.0 kg）和方塊 B 以一條輕繩連接，放在光滑水平面上。一個 20 N 的水平力拉着 A，B 在 A 後面被拖着。繩的張力為 8.0 N。B 的質量是多少？',
    r'Block A (4.0 kg) and block B are connected by a light string on a smooth horizontal surface. A horizontal force of 20 N pulls A and B is towed behind A. The tension in the string is 8.0 N. What is the mass of B?',
    sf(mB) + ' kg', [(sf(T / (F / mA)) + ' kg', '用 $F/m_A$ 當作加速度，漏了繩向後拉 A', '$F/m_A$ used as the acceleration, forgetting the string pulls A back'),
                     (sf(mA) + ' kg', '以為兩個方塊的質量必定相同', 'assuming the two blocks must have equal masses'),
                     (sf(F / a) + ' kg', '求了整個系統的質量', 'mass of the whole system found')],
    r'隔離 A：$20-8.0=4.0a$，$a=%s$ m s$^{-2}$。隔離 B：$8.0=m_B\times%s$，$m_B=%s$ kg。' % (sf(a), sf(a), sf(mB)),
    r'Isolate A: $20-8.0=4.0a$, $a=%s$ m s$^{-2}$. Isolate B: $8.0=m_B\times%s$, $m_B=%s$ kg.' % (sf(a), sf(a), sf(mB))))

# C-MC13 中：由另一邊推
mP, mQ, F = 5.0, 1.0, 12.0
c1 = mQ * F / (mP + mQ)
c2 = mP * F / (mP + mQ)
Q.append(mc(2, T_,
    r'兩個緊貼的方塊 P（5.0 kg）和 Q（1.0 kg）放在光滑水平地面上。一個 12 N 的水平力推 P 時，兩者之間的接觸力為 %s N。如果改為用 12 N 的水平力由另一邊推 Q，兩者之間的接觸力是多少？' % sf(c1, 2),
    r'Two blocks P (5.0 kg) and Q (1.0 kg) are in contact on a smooth horizontal floor. When a horizontal force of 12 N pushes P, the contact force between them is %s N. If instead a horizontal force of 12 N pushes Q from the other side, what is the contact force between them?' % sf(c1, 2),
    N(c2), [(N(c1), '以為接觸力不變', 'thinking the contact force is unchanged'),
            (N(F), '以為推力全部傳到另一個方塊', 'thinking the whole push is passed on'),
            (N(F / 2), '以為兩方塊平分推力', 'thinking the push is shared equally')],
    r'加速度不變：$a=\dfrac{12}{6.0}=%s$ m s$^{-2}$。現在被推動的是 P（在前面），$P$ 只受接觸力：$5.0\times%s=%s$ N。被推的一方愈重，接觸力愈大。' % (sf(F / 6), sf(F / 6), sf(c2)),
    r'The acceleration is unchanged: $a=\dfrac{12}{6.0}=%s$ m s$^{-2}$. Now P is in front and is driven only by the contact force: $5.0\times%s=%s$ N. The heavier the block being pushed along, the larger the contact force.' % (sf(F / 6), sf(F / 6), sf(c2))))

# C-MC14 中：三個緊貼方塊
m1, m2, m3, F = 2.0, 3.0, 5.0, 40.0
a = F / (m1 + m2 + m3)
c23 = m3 * a
c12 = (m2 + m3) * a
Q.append(mc(2, T_,
    r'三個緊貼的箱子 X（2.0 kg）、Y（3.0 kg）和 Z（5.0 kg）放在光滑水平地面上。一個 40 N 的水平力推 X，如圖所示。Y 施於 Z 的力是多少？',
    r'Three boxes X (2.0 kg), Y (3.0 kg) and Z (5.0 kg) are in contact on a smooth horizontal floor. A horizontal force of 40 N pushes X, as shown. What is the force exerted by Y on Z?',
    N(c23), [(N(m2 * a), '用了 Y 的質量', 'mass of Y used'),
             (N(c12), '求了 X 施於 Y 的力', 'the force of X on Y found instead'),
             (N(F - c12 + 0), '只用了 X 的質量（$m_Xa$）', 'only the mass of X used ($m_Xa$)')],
    r'整體：$a=\dfrac{40}{10}=%s$ m s$^{-2}$。隔離 Z：$P=5.0\times%s=%s$ N。' % (sf(a), sf(a), sf(c23)),
    r'Whole system: $a=\dfrac{40}{10}=%s$ m s$^{-2}$. Isolate Z: $P=5.0\times%s=%s$ N.' % (sf(a), sf(a), sf(c23)),
    fig=hblocks([r'X\\2.0 kg', r'Y\\3.0 kg', r'Z\\5.0 kg'], joins=['t', 't'], push='40 N')))

# C-MC15 中：繩的最大張力，求最大拉力
m1, m2, Tm = 0.80, 1.2, 6.0
amax = Tm / m1
Fmax = (m1 + m2) * amax
Q.append(mc(2, T_,
    r'兩輛玩具車 R（0.80 kg）和 S（1.2 kg）以一條棉線連接，放在光滑水平地面上。棉線的張力超過 6.0 N 便會斷。一個水平力拉 S，R 在後面被拖着。要棉線不斷，拉力最大是多少？',
    r'Two toy cars R (0.80 kg) and S (1.2 kg) are connected by a cotton thread on a smooth horizontal floor. The thread breaks if its tension exceeds 6.0 N. A horizontal force pulls S and R is towed behind. What is the maximum pulling force without breaking the thread?',
    N(Fmax), [(N(Tm), '以為拉力等於棉線張力', 'taking the pull equal to the thread tension'),
              (N(Tm / m2 * (m1 + m2)), '用了 S 的質量求最大加速度', 'mass of S used to find the maximum acceleration'),
              (N(Tm / m1 * m2), '只計 S 的質量', 'only the mass of S counted')],
    r'隔離 R：$6.0=0.80a$，$a_{\max}=%s$ m s$^{-2}$。整體：$F=(0.80+1.2)\times%s=%s$ N。' % (sf(amax), sf(amax), sf(Fmax)),
    r'Isolate R: $6.0=0.80a$, $a_{\max}=%s$ m s$^{-2}$. Whole system: $F=(0.80+1.2)\times%s=%s$ N.' % (sf(amax), sf(amax), sf(Fmax))))

# C-MC16 中：疊放，求摩擦力
mt, mb, F = 0.50, 1.5, 6.0
a = F / (mt + mb)
fr = mt * a
Q.append(mc(2, T_,
    r'一本 0.50 kg 的書放在一個 1.5 kg 的托盤上，托盤放在光滑水平桌面上。一個 6.0 N 的水平力拉托盤，書與托盤一起加速，沒有相對滑動，如圖所示。托盤施於書的摩擦力是多少？' + GZ,
    r'A book of mass 0.50 kg rests on a tray of mass 1.5 kg on a smooth horizontal table. A horizontal force of 6.0 N pulls the tray and the book accelerates with the tray without slipping, as shown. What is the friction exerted by the tray on the book?' + GE,
    N(fr), [(N(F), '以為書受整個拉力', 'thinking the whole pull acts on the book'),
             (N(mb * a), '用了托盤的質量', 'mass of the tray used'),
             (N(mt * g), '把書的重量當作摩擦力', 'weight of the book taken as the friction')],
    r'整體：$a=\dfrac{6.0}{2.0}=%s$ m s$^{-2}$。隔離書：水平方向只有摩擦力，$f=0.50\times%s=%s$ N。' % (sf(a), sf(a), sf(fr)),
    r'Whole system: $a=\dfrac{6.0}{2.0}=%s$ m s$^{-2}$. Isolate the book: the only horizontal force is friction, $f=0.50\times%s=%s$ N.' % (sf(a), sf(a), sf(fr)),
    **figs(lambda L: stacked('書' if L == 'zh' else 'book', '托盤' if L == 'zh' else 'tray', '6.0 N'))))

# C-MC17 中：彈簧秤在兩方塊之間，兩邊相反的力
mA, mB, F1, F2 = 1.5, 3.0, 6.0, 15.0
a = (F2 - F1) / (mA + mB)
rd = F1 + mA * a
Q.append(mc(2, T_,
    r'小車 A（1.5 kg）和小車 B（3.0 kg）以一個輕彈簧秤連接，放在光滑水平桌面上。一個 15 N 的水平力向右拉 B，同時一個 6.0 N 的水平力向左拉 A，如圖所示。彈簧秤的讀數是多少？',
    r'Trolley A (1.5 kg) and trolley B (3.0 kg) are connected by a light spring balance on a smooth horizontal bench. A horizontal force of 15 N pulls B to the right while a horizontal force of 6.0 N pulls A to the left, as shown. What is the reading of the spring balance?',
    N(rd), [(N(F2), '以為讀數等於較大的拉力', 'taking the reading as the larger pull'),
            (N(F1), '以為讀數等於較小的拉力', 'taking the reading as the smaller pull'),
            (N((F1 + F2) / 2), '取了兩力的平均值', 'average of the two forces taken')],
    r'整體：$a=\dfrac{15-6.0}{1.5+3.0}=%s$ m s$^{-2}$（向右）。隔離 A：$T-6.0=1.5\times%s$，$T=%s$ N。' % (sf(a), sf(a), sf(rd)),
    r'Whole system: $a=\dfrac{15-6.0}{1.5+3.0}=%s$ m s$^{-2}$ (to the right). Isolate A: $T-6.0=1.5\times%s$, $T=%s$ N.' % (sf(a), sf(a), sf(rd)),
    fig=hblocks([r'A\\1.5 kg', r'B\\3.0 kg'], joins=['s'], pull='15 N', left='6.0 N')))

# C-MC18 中：兩條輕繩（前面方塊被另一條繩拉）
mb, mr, F = 4.0, 1.0, 15.0
a = F / (mb + mr)
Tm = mb * a
Q.append(mc(2, T_,
    r'方塊 X（4.0 kg）和方塊 Y（1.0 kg）以一條輕繩連接，放在光滑水平面上，Y 在前面。另一條輕繩繫着 Y，以 15 N 的水平力向前拉，如圖所示。X 與 Y 之間的繩的張力是多少？',
    r'Block X (4.0 kg) and block Y (1.0 kg) are connected by a light string on a smooth horizontal surface, with Y in front. Another light string tied to Y is pulled forwards with a horizontal force of 15 N, as shown. What is the tension in the string between X and Y?',
    N(Tm), [(N(F), '以為兩條繩的張力相同，都等於 15 N', 'thinking both strings have the same tension of 15 N'),
            (N(mr * a), '用了 Y 的質量', 'mass of Y used'),
            (N(F / 2), '以為兩個方塊平分拉力', 'thinking the pull is shared equally')],
    r'整體：$a=\dfrac{15}{4.0+1.0}=%s$ m s$^{-2}$。隔離 X：水平方向只受 X 與 Y 之間的繩的拉力，$T=4.0\times%s=%s$ N。這條繩的張力小於 15 N，因為拉 Y 的繩還要使 Y 加速。' % (sf(a), sf(a), sf(Tm)),
    r'Whole system: $a=\dfrac{15}{4.0+1.0}=%s$ m s$^{-2}$. Isolate X: the only horizontal force on X is the pull of the string between X and Y, $T=4.0\times%s=%s$ N. This tension is less than 15 N because the string pulling Y must also accelerate Y.' % (sf(a), sf(a), sf(Tm)),
    fig=hblocks([r'X\\4.0 kg', r'Y\\1.0 kg'], pull='15 N')))

# C-MC19 難：由張力逆求摩擦力
mR, mF, F, T = 2.0, 3.0, 25.0, 11.0
# 兩方塊摩擦力相同 f：T - f = 2a ; F - T - f = 3a
a = ((F - T) - T) / (mF - mR)
f = T - mR * a
assert abs((F - T - f) - mF * a) < 1e-9 and f > 0
Q.append(mc(3, T_,
    r'方塊 P（2.0 kg）和 Q（3.0 kg）以一條輕繩連接，放在粗糙水平地面上。一個 25 N 的水平力拉 Q，P 在後面被繩拖着。每個方塊所受的摩擦力相同。若繩的張力為 11 N，每個方塊所受的摩擦力是多少？',
    r'Blocks P (2.0 kg) and Q (3.0 kg) are connected by a light string on a rough horizontal floor. A horizontal force of 25 N pulls Q and P is towed behind. Each block experiences the same friction. If the tension in the string is 11 N, what is the friction on each block?',
    N(f), [(N(2 * f), '求了兩個方塊所受的總摩擦力', 'total friction on both blocks found'),
           (N(T - mR * F / (mR + mF)), '用了沒有摩擦時的加速度 $25/5$', 'the frictionless acceleration $25/5$ used'),
           (N(a), '把加速度的數值當作摩擦力', 'the value of the acceleration taken as the friction')],
    r'隔離 P：$11-f=2.0a$；隔離 Q：$25-11-f=3.0a$。兩式相減：$a=%s$ m s$^{-2}$，代回得 $f=11-2.0\times%s=%s$ N。' % (sf(a), sf(a), sf(f)),
    r'Isolate P: $11-f=2.0a$; isolate Q: $25-11-f=3.0a$. Subtracting: $a=%s$ m s$^{-2}$; substituting back, $f=11-2.0\times%s=%s$ N.' % (sf(a), sf(a), sf(f))))

# C-MC20 中：升降機內的人
ml, mp, Tc = 800.0, 60.0, 9000.0
a = Tc / (ml + mp) - g
Rn = mp * (g + a)
Q.append(mc(2, T_,
    r'一名 60 kg 的乘客站在一部 800 kg 的升降機內。鋼纜以 9000 N 的力豎直向上拉升降機。升降機地板施於乘客的力是多少？' + GZ,
    r'A passenger of mass 60 kg stands in a lift of mass 800 kg. The cable pulls the lift vertically upwards with a force of 9000 N. What is the force exerted by the floor of the lift on the passenger?' + GE,
    N(Rn), [(N(mp * g), '以為地板的力等於乘客重量', 'taking the floor force equal to the weight'),
            (N(mp * a), '漏了乘客的重量', 'weight of the passenger omitted'),
            (N(Tc * mp / ml), '按質量比分時漏計乘客的質量', 'passenger’s mass left out of the total in the ratio')],
    r'整體：$a=\dfrac{9000-860\times9.81}{860}=%s$ m s$^{-2}$。隔離乘客：$R-60\times9.81=60\times%s$，$R=%s$ N。' % (sf(a), sf(a), sf(Rn)),
    r'Whole system: $a=\dfrac{9000-860\times9.81}{860}=%s$ m s$^{-2}$. Isolate the passenger: $R-60\times9.81=60\times%s$, $R=%s$ N.' % (sf(a), sf(a), sf(Rn))))

# C-MC21 易：判斷題（推兩個緊貼方塊）
Q.append(mc(1, T_,
    r'一個水平力 $F$ 推着方塊 X，X 推着前面的方塊 Y，兩者在光滑水平面上一起加速。以下哪些陳述是正確的？\par (1) X 施於 Y 的力小於 $F$。\par (2) X 施於 Y 的力與 Y 施於 X 的力大小相等、方向相反。\par (3) Y 所受的合力等於 X 施於 Y 的力。',
    r'A horizontal force $F$ pushes block X, which pushes block Y in front of it; they accelerate together on a smooth horizontal surface. Which of the following statements are correct?\par (1) The force of X on Y is smaller than $F$.\par (2) The force of X on Y and the force of Y on X are equal in magnitude and opposite in direction.\par (3) The resultant force on Y equals the force exerted by X on Y.',
    st('123'), [(st('12'), '漏了 (3)：Y 水平方向只受 X 的推力', 'missed (3): horizontally Y is acted on only by the push of X'),
                (st('13'), '漏了 (2)：這是一對作用力和反作用力', 'missed (2): they form an action–reaction pair'),
                (st('2'), '漏了 (1) 和 (3)', 'missed (1) and (3)')],
    r'(1)：$F$ 要同時使 X 和 Y 加速，Y 只需 $m_Ya$，所以接觸力 $<F$。(2)：牛頓第三定律。(3)：Y 在水平方向只受 X 的推力，這就是它的合力。三句都對。',
    r'(1): $F$ accelerates both X and Y while Y needs only $m_Ya$, so the contact force $<F$. (2): Newton’s third law. (3): horizontally Y is acted on only by the push of X, which is therefore its resultant force. All three are correct.'))

# C-MC22 中：拉力換邊，張力比
Q.append(mc(2, T_,
    r'方塊 X（質量 $m$）和方塊 Y（質量 $3m$）以一條輕繩連接，放在光滑水平面上。一個水平力 $F$ 拉 Y 時，繩的張力為 $T_1$。若改為以同一個力 $F$ 向相反方向拉 X，繩的張力為 $T_2$。$T_2:T_1$ 是多少？',
    r'Block X (mass $m$) and block Y (mass $3m$) are connected by a light string on a smooth horizontal surface. When a horizontal force $F$ pulls Y, the tension in the string is $T_1$. If instead the same force $F$ pulls X in the opposite direction, the tension is $T_2$. What is $T_2:T_1$?',
    '3 : 1', [('1 : 1', '以為張力與拉哪一個方塊無關', 'thinking the tension does not depend on which block is pulled'),
              ('1 : 3', '把比倒轉', 'ratio inverted'),
              ('4 : 1', '把整個系統的質量 $4m$ 當作被拖的質量', 'using the total mass $4m$ as the towed mass')],
    r'加速度都是 $a=\dfrac{F}{4m}$。拉 Y 時繩拖 X：$T_1=m\cdot\dfrac{F}{4m}=\dfrac{F}{4}$；拉 X 時繩拖 Y：$T_2=3m\cdot\dfrac{F}{4m}=\dfrac{3F}{4}$。所以 $T_2:T_1=3:1$。',
    r'In both cases $a=\dfrac{F}{4m}$. Pulling Y, the string tows X: $T_1=m\cdot\dfrac{F}{4m}=\dfrac{F}{4}$. Pulling X, the string tows Y: $T_2=3m\cdot\dfrac{F}{4m}=\dfrac{3F}{4}$. So $T_2:T_1=3:1$.'))

# C-MC23 中：貨車拖兩架拖卡
m1, m2, a, r = 400.0, 200.0, 0.50, 100.0
T1 = (m1 + m2) * a + 2 * r
Q.append(mc(2, T_,
    r'一架電動拖車以繩拖着兩架行李拖卡在水平地面上加速，第一架拖卡（400 kg）緊接拖車，第二架拖卡（200 kg）以另一條繩接在第一架後面。每架拖卡所受的阻力均為 100 N，加速度為 0.50 m s$^{-2}$。拖車與第一架拖卡之間的繩的張力是多少？',
    r'An electric tractor tows two baggage carts across level ground with ropes. The first cart (400 kg) is attached to the tractor and the second cart (200 kg) is attached behind the first by another rope. The resistive force on each cart is 100 N and the acceleration is 0.50 m s$^{-2}$. What is the tension in the rope between the tractor and the first cart?',
    N(T1), [(N((m1 + m2) * a), '漏了阻力', 'resistance omitted'),
            (N(m2 * a + r), '求了兩架拖卡之間的繩的張力', 'tension in the rope between the carts found'),
            (N((m1 + m2) * a + r), '只計一架拖卡的阻力', 'resistance on only one cart counted')],
    r'把兩架拖卡當作一個物體：$T-2\times100=(400+200)\times0.50$，$T=%s$ N。' % sf(T1),
    r'Treat the two carts as one body: $T-2\times100=(400+200)\times0.50$, $T=%s$ N.' % sf(T1)))

# C-MC24 易：拖船拖躉船
mb, rw, a = 2.0e4, 3000.0, 0.10
Tc = mb * a + rw
Q.append(mc(1, T_,
    r'一艘拖船以水平纜索拖着一艘 $2.0\times10^4$ kg 的躉船，躉船以 0.10 m s$^{-2}$ 的加速度前進，水施於躉船的阻力為 3000 N。纜索的張力是多少？',
    r'A tugboat tows a barge of mass $2.0\times10^4$ kg with a horizontal cable. The barge accelerates at 0.10 m s$^{-2}$ and the water resistance on the barge is 3000 N. What is the tension in the cable?',
    N(Tc), [(N(mb * a), '漏了水的阻力', 'water resistance omitted'),
            (N(rw), '以為張力只需抵消阻力', 'thinking the tension only balances the resistance'),
            (N(rw - mb * a), '把阻力方向弄錯', 'resistance taken in the wrong direction')],
    r'隔離躉船：$T-3000=2.0\times10^4\times0.10$，$T=%s$ N。' % sf(Tc),
    r'Isolate the barge: $T-3000=2.0\times10^4\times0.10$, $T=%s$ N.' % sf(Tc)))

# C-MC25 難：撤去拉力後繩是否鬆弛
mF, fF, mR, fR = 3.0, 9.0, 1.0, 1.0
aF, aR = fF / mF, fR / mR
aj = (fF + fR) / (mF + mR)
Tw = mR * aj - fR
Q.append(mc(3, T_,
    r'方塊 Q（3.0 kg）在前、方塊 P（1.0 kg）在後，以一條輕繩連接，在粗糙水平地面上被拉動。Q 和 P 所受的摩擦力分別為 9.0 N 和 1.0 N。突然撤去拉力，兩個方塊繼續向前滑動。滑動期間，繩的張力是多少？',
    r'Block Q (3.0 kg) in front and block P (1.0 kg) behind are connected by a light string and pulled along a rough horizontal floor. The friction on Q and on P is 9.0 N and 1.0 N respectively. The pulling force is suddenly removed and the blocks continue to slide forwards. What is the tension in the string while they slide?',
    '0 N', [(N(Tw), '假設繩仍然拉緊，用了整體減速度 $10/4$', 'assuming the string stays taut and using the joint deceleration $10/4$'),
            (N(fR), '把 P 所受的摩擦力當作張力', 'friction on P taken as the tension'),
            (N(fF - fR), '把兩個摩擦力相減', 'the two frictions subtracted')],
    r'各自滑動時：Q 的減速度 $=\dfrac{9.0}{3.0}=%s$ m s$^{-2}$，P 的減速度 $=\dfrac{1.0}{1.0}=%s$ m s$^{-2}$。前面的 Q 減速較快，P 會追近 Q，繩變得鬆弛，所以張力為零（繩只能拉，不能推）。' % (sf(aF), sf(aR)),
    r'Sliding separately: deceleration of Q $=\dfrac{9.0}{3.0}=%s$ m s$^{-2}$, of P $=\dfrac{1.0}{1.0}=%s$ m s$^{-2}$. Q in front slows down faster, so P closes the gap and the string goes slack: the tension is zero (a string can pull but not push).' % (sf(aF), sf(aR))))

# C-MC26 中：由 v-t 圖求加速度，再求連接器張力
v, t, mw = 6.0, 20.0, 2.0e4
a = v / t
Tl = mw * a
Q.append(mc(2, T_,
    r'一部機車拉着 3 卡相同的車廂由靜止開始沿水平路軌加速，每卡車廂的質量為 $2.0\times10^4$ kg，阻力可忽略。火車的速度–時間關係線如圖所示。第二卡與第三卡（最後一卡）車廂之間的連接器的張力是多少？',
    r'A locomotive pulls 3 identical carriages from rest along a horizontal track. Each carriage has a mass of $2.0\times10^4$ kg and resistance is negligible. The velocity–time graph of the train is shown. What is the tension in the coupling between the second and the third (last) carriage?',
    SN(Tl, 2), [(SN(2 * mw * a, 2), '計了兩卡車廂', 'two carriages counted'),
                (SN(3 * mw * a, 2), '求了機車與第一卡之間的連接器', 'the coupling at the locomotive found'),
                (SN(mw * v, 2), '用了速度而不是加速度', 'velocity used instead of acceleration')],
    r'斜率 $a=\dfrac{6.0}{20}=%s$ m s$^{-2}$。最後一卡只受該連接器的拉力：$T=2.0\times10^4\times%s=%s$ N。' % (sf(a, 2), sf(a, 2), sci(Tl, 2).strip('$')),
    r'Slope $a=\dfrac{6.0}{20}=%s$ m s$^{-2}$. The last carriage is pulled only by this coupling: $T=2.0\times10^4\times%s=%s$ N.' % (sf(a, 2), sf(a, 2), sci(Tl, 2).strip('$')),
    fig=vtgraph(20, 6.0, {20: '20'}, {6.0: '6.0'})))

# C-MC27 中：中間方塊的隔離體圖
Q.append(mc(2, T_,
    r'三個緊貼的方塊 X、Y 和 Z 放在光滑水平面上，一個水平力 $F$ 由左向右推 X，三者一起加速。$P_1$ 是 X 與 Y 之間的接觸力，$P_2$ 是 Y 與 Z 之間的接觸力。以下哪一幅是 Y 的隔離體圖（只畫水平方向的力，箭咀長度表示力的大小）？',
    r'Three blocks X, Y and Z are in contact on a smooth horizontal surface. A horizontal force $F$ pushes X from the left and they accelerate together. $P_1$ is the contact force between X and Y and $P_2$ is that between Y and Z. Which of the following is the free-body diagram of Y (horizontal forces only; arrow lengths show the sizes of the forces)?',
    None, [(None, '$P_2$ 方向錯了：Z 推 Y 的力向左', 'wrong direction of $P_2$: Z pushes Y to the left'),
           (None, '$P_1$ 應大於 $P_2$，Y 才會向右加速', '$P_1$ must be larger than $P_2$ for Y to accelerate to the right'),
           (None, '$F$ 不作用在 Y 上', '$F$ does not act on Y')],
    r'X 向右推 Y（$P_1$ 向右），Z 向左推 Y（$P_2$ 向左）。Y 向右加速，所以 $P_1>P_2$。',
    r'X pushes Y to the right ($P_1$ to the right) and Z pushes Y to the left ($P_2$ to the left). Y accelerates to the right, so $P_1>P_2$.',
    panels=(fbd(0, 0, 'Y', [('R', 1.0, '$P_1$', 'push'), ('L', 0.6, '$P_2$', 'push')]),
            [fbd(0, 0, 'Y', [('R', 1.0, '$P_1$', 'push'), ('R', 0.6, '$P_2$')]),
             fbd(0, 0, 'Y', [('R', 0.6, '$P_1$', 'push'), ('L', 1.0, '$P_2$', 'push')]),
             fbd(0, 0, 'Y', [('R', 1.0, '$F$', 'push'), ('L', 0.6, '$P_2$', 'push')])])))

# C-MC28 中：向下加速放下兩貨箱
mX, mY, a = 80.0, 50.0, 1.5
Ty = mY * (g - a)
Q.append(mc(2, T_,
    r'起重機以鋼纜放下貨箱 X（80 kg），X 下面以輕繩吊着貨箱 Y（50 kg）。兩個貨箱以 1.5 m s$^{-2}$ 的加速度向下加速。連接 X 和 Y 的繩的張力是多少？' + GZ,
    r'A crane lowers crate X (80 kg) on a steel cable, with crate Y (50 kg) hanging below X on a light rope. The crates accelerate downwards at 1.5 m s$^{-2}$. What is the tension in the rope joining X and Y?' + GE,
    N(Ty), [(N(mY * g), '忽略了加速度', 'acceleration ignored'),
            (N(mY * (g + a)), '把加速度方向弄錯', 'direction of the acceleration wrong'),
            (N(mY * a), '漏了 Y 的重量', 'weight of Y omitted')],
    r'取向下為正，隔離 Y：$m_Yg-T=m_Ya$，$T=50\times(9.81-1.5)=%s$ N。' % sf(Ty),
    r'Taking downwards as positive and isolating Y: $m_Yg-T=m_Ya$, $T=50\times(9.81-1.5)=%s$ N.' % sf(Ty)))

# C-MC29 中：手推車上的箱子
mbx, mtr, F, fw = 10.0, 15.0, 50.0, 10.0
a = (F - fw) / (mbx + mtr)
fb = mbx * a
Q.append(mc(2, T_,
    r'一個 10 kg 的箱子放在一架 15 kg 的手推車上。一名工人以 50 N 的水平力推手推車，地面施於手推車的阻力為 10 N，箱子與手推車一起加速，沒有相對滑動。手推車施於箱子的摩擦力是多少？',
    r'A box of mass 10 kg rests on a trolley of mass 15 kg. A worker pushes the trolley with a horizontal force of 50 N and the resistive force from the ground on the trolley is 10 N. The box accelerates with the trolley without slipping. What is the friction exerted by the trolley on the box?',
    N(fb), [(N(F * mbx / (mbx + mtr)), '漏了地面的阻力', 'resistance from the ground omitted'),
            (N(mtr * a), '用了手推車的質量', 'mass of the trolley used'),
            (N(F - fw), '以為箱子受整個淨力', 'thinking the whole net force acts on the box')],
    r'整體：$a=\dfrac{50-10}{10+15}=%s$ m s$^{-2}$。隔離箱子：水平方向只有摩擦力，$f=10\times%s=%s$ N。' % (sf(a), sf(a), sf(fb)),
    r'Whole system: $a=\dfrac{50-10}{10+15}=%s$ m s$^{-2}$. Isolate the box: the only horizontal force is friction, $f=10\times%s=%s$ N.' % (sf(a), sf(a), sf(fb))))

# C-MC30 難：疊放，最大推力而不滑動
mt, mb, fmax = 0.50, 2.0, 3.0
amax = fmax / mt
Fm = (mt + mb) * amax
Q.append(mc(3, T_,
    r'方塊 S（0.50 kg）放在木板 B（2.0 kg）上，木板放在光滑水平地面上。S 與 B 之間的摩擦力最大為 3.0 N。一個水平力拉 B。要 S 不在 B 上滑動，拉力最大是多少？',
    r'Block S (0.50 kg) rests on board B (2.0 kg), which lies on a smooth horizontal floor. The maximum friction between S and B is 3.0 N. A horizontal force pulls B. What is the maximum pulling force for which S does not slip on B?',
    N(Fm), [(N(fmax), '以為拉力不可超過最大摩擦力', 'thinking the pull cannot exceed the maximum friction'),
            (N(mb * amax), '只計木板的質量', 'only the mass of the board counted'),
            (N(fmax / mb * (mt + mb)), '用了木板的質量求最大加速度', 'mass of the board used to find the maximum acceleration')],
    r'S 只靠摩擦力加速：$a_{\max}=\dfrac{3.0}{0.50}=%s$ m s$^{-2}$。整體：$F=(0.50+2.0)\times%s=%s$ N。' % (sf(amax), sf(amax), sf(Fm)),
    r'S is accelerated only by friction: $a_{\max}=\dfrac{3.0}{0.50}=%s$ m s$^{-2}$. Whole system: $F=(0.50+2.0)\times%s=%s$ N.' % (sf(amax), sf(amax), sf(Fm)),
    fig=stacked('S', 'B', '$F$')))

# C-MC31 中：機車驅動力
ml, mw, n, a, rl, rw = 6.0e4, 2.5e4, 2, 0.20, 4000.0, 1500.0
Fd = (ml + n * mw) * a + rl + n * rw
Q.append(mc(2, T_,
    r'一部 $6.0\times10^4$ kg 的機車拉着 2 卡車廂在水平路軌上以 0.20 m s$^{-2}$ 的加速度前進，每卡車廂的質量為 $2.5\times10^4$ kg。機車所受的阻力為 4000 N，每卡車廂所受的阻力為 1500 N。機車的驅動力是多少？',
    r'A locomotive of mass $6.0\times10^4$ kg pulls 2 carriages along a horizontal track with an acceleration of 0.20 m s$^{-2}$. Each carriage has a mass of $2.5\times10^4$ kg. The resistive force on the locomotive is 4000 N and on each carriage is 1500 N. What is the driving force of the locomotive?',
    SN(Fd), [(SN((ml + n * mw) * a), '漏了阻力', 'resistance omitted'),
            (SN((ml + n * mw) * a + rl + rw), '只計一卡車廂的阻力', 'resistance on only one carriage counted'),
            (SN(n * mw * a + n * rw), '求了機車與第一卡之間的連接器張力', 'tension in the first coupling found instead')],
    r'把整列火車當作一個物體：$F-4000-2\times1500=(6.0\times10^4+2\times2.5\times10^4)\times0.20$，$F=%s$ N。' % sci(Fd).strip('$'),
    r'Treat the whole train as one body: $F-4000-2\times1500=(6.0\times10^4+2\times2.5\times10^4)\times0.20$, $F=%s$ N.' % sci(Fd).strip('$')))

# C-MC32 易：推力加倍，接觸力怎樣
Q.append(mc(1, T_,
    r'兩個緊貼的方塊放在光滑水平面上，一個水平力 $F$ 推着它們一起加速，兩者之間的接觸力為 $P$。若 $F$ 加倍，接觸力變成多少？',
    r'Two blocks in contact on a smooth horizontal surface are pushed together by a horizontal force $F$, and the contact force between them is $P$. If $F$ is doubled, what does the contact force become?',
    ('$2P$', '$2P$'), [(('$P$（不變）', '$P$ (unchanged)'), '以為接觸力只由質量決定', 'thinking the contact force depends only on the masses'),
                       (('$\\dfrac{P}{2}$', '$\\dfrac{P}{2}$'), '把關係弄反', 'relationship inverted'),
                       (('$4P$', '$4P$'), '以為與 $F^2$ 成正比', 'thinking it is proportional to $F^2$')],
    r'$a=\dfrac{F}{m_1+m_2}$ 加倍；前面方塊只受接觸力，$P=m_2a$ 也加倍。',
    r'$a=\dfrac{F}{m_1+m_2}$ doubles; the front block is driven only by the contact force, so $P=m_2a$ also doubles.'))

# C-MC33 難：三個方塊兩條繩，哪條先斷
m1, m2, m3, Tb = 1.0, 2.0, 4.0, 18.0
# 拉 m3（前），繩 Q 在 m2 與 m3 之間：T_Q = (m1+m2) a；繩 P 在 m1 與 m2 之間：T_P = m1 a
amax = Tb / (m1 + m2)
Fm = (m1 + m2 + m3) * amax
Q.append(mc(3, T_,
    r'三個方塊 X（1.0 kg）、Y（2.0 kg）和 Z（4.0 kg）以兩條相同的輕繩連接，放在光滑水平面上，一個水平力 $F$ 拉 Z，如圖所示。每條繩的張力超過 18 N 便會斷。要兩條繩都不斷，$F$ 最大是多少？',
    r'Three blocks X (1.0 kg), Y (2.0 kg) and Z (4.0 kg) are connected by two identical light strings on a smooth horizontal surface, and a horizontal force $F$ pulls Z, as shown. Each string breaks if its tension exceeds 18 N. What is the maximum value of $F$ for which neither string breaks?',
    N(Fm), [(N(Tb / m1 * (m1 + m2 + m3)), '用了 X 與 Y 之間的繩（張力較小的一條）', 'the string between X and Y (the one with the smaller tension) used'),
            (N(Tb), '以為 $F$ 等於繩的最大張力', 'taking $F$ equal to the breaking tension'),
            (N(Tb / m3 * (m1 + m2 + m3)), '以為 Y 與 Z 之間的繩拖動的是 Z', 'thinking the string between Y and Z tows Z')],
    r'Y 與 Z 之間的繩要拖動 X 和 Y（3.0 kg），張力較大，會先斷：$18=3.0a$，$a_{\max}=%s$ m s$^{-2}$。整體：$F=7.0\times%s=%s$ N。' % (sf(amax), sf(amax), sf(Fm)),
    r'The string between Y and Z tows X and Y (3.0 kg), so it has the larger tension and breaks first: $18=3.0a$, $a_{\max}=%s$ m s$^{-2}$. Whole system: $F=7.0\times%s=%s$ N.' % (sf(amax), sf(amax), sf(Fm)),
    fig=hblocks([r'X\\1.0 kg', r'Y\\2.0 kg', r'Z\\4.0 kg'], pull='$F$')))
# =====================================================================
# 連接體 SQ（20）
# =====================================================================
T_ = 'conn'

# C-SQ1 易
mX, mY, F = 1.5, 0.50, 8.0
a = F / (mX + mY)
Ty = mY * a
Q.append(sq(1, T_,
    r'小車 X（1.5 kg）和小車 Y（0.50 kg）以一條輕繩連接，放在光滑水平桌面上。一個 8.0 N 的水平力向右拉 X，Y 在 X 後面被拖着，如圖所示。',
    r'Trolley X (1.5 kg) and trolley Y (0.50 kg) are connected by a light string on a smooth horizontal bench. A horizontal force of 8.0 N pulls X to the right and Y is towed behind X, as shown.',
    [P(1, 3, r'畫出 Y 的隔離體圖，只須顯示水平方向的力。', r'Draw the free-body diagram of Y, showing the horizontal forces only.',
       r'只有一個向右（指向 X）的力：繩的張力 $T$。', r'A single force to the right (towards X): the tension $T$ in the string.', '1'),
     P(2, 2, r'求兩車的加速度。', r'Find the acceleration of the trolleys.',
       r'$a=\dfrac{8.0}{1.5+0.50}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{8.0}{1.5+0.50}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'隔離 Y：$T=m_Ya=0.50\times%s$ (1M) $=%s$ N (1A)' % (sf(a), sf(Ty)), r'Isolate Y: $T=m_Ya=0.50\times%s$ (1M) $=%s$ N (1A)' % (sf(a), sf(Ty)), '1M+1A')],
    fig=hblocks([r'Y\\0.50 kg', r'X\\1.5 kg'], pull='8.0 N')))

# C-SQ2 中：汽車拖露營車
mc_, mv, Fd, rc, rv = 1500.0, 750.0, 4500.0, 600.0, 300.0
a = (Fd - rc - rv) / (mc_ + mv)
Tb = mv * a + rv
Q.append(sq(2, T_,
    r'一輛 1500 kg 的汽車以拖桿拖着一輛 750 kg 的露營車在水平路上加速。汽車的驅動力為 4500 N，汽車和露營車所受的阻力分別為 600 N 和 300 N，如圖所示。',
    r'A car of mass 1500 kg tows a caravan of mass 750 kg with a tow bar along a level road. The driving force on the car is 4500 N; the resistive forces on the car and the caravan are 600 N and 300 N respectively, as shown.',
    [P(2, 2, r'求汽車的加速度。', r'Find the acceleration of the car.',
       r'$a=\dfrac{4500-600-300}{1500+750}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{4500-600-300}{1500+750}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求拖桿施於露營車的力。', r'Find the force exerted by the tow bar on the caravan.',
       r'隔離露營車：$T-300=750\times%s$ (1M)，$T=%s$ N (1A)' % (sf(a), sf(Tb)), r'Isolate the caravan: $T-300=750\times%s$ (1M), $T=%s$ N (1A)' % (sf(a), sf(Tb)), '1M+1A'),
     P(2, 3, r'其後汽車以勻速行駛，阻力不變。求這時拖桿施於露營車的力，並解釋你的答案。', r'Later the car travels at constant velocity with the same resistive forces. Find the force exerted by the tow bar on the caravan now and explain your answer.',
       r'勻速時露營車的加速度為零，合力為零 (1)，所以拖桿的力等於露營車的阻力 300 N (1)。', r'At constant velocity the acceleration of the caravan is zero, so the resultant force on it is zero (1); the tow-bar force equals the resistance on the caravan, 300 N (1).', '1+1')],
    **figs(lambda L: tow('汽車' if L == 'zh' else 'car', '露營車' if L == 'zh' else 'caravan', Fl='4500 N', rl=('300 N', '600 N')))))

# C-SQ3 中：三個箱子
mP, mQ, mR, F = 6.0, 4.0, 2.0, 36.0
a = F / (mP + mQ + mR)
cPQ = (mQ + mR) * a
cQR = mR * a
cRQ2 = (mP + mQ) * a
Q.append(sq(2, T_,
    r'三個緊貼的箱子 P（6.0 kg）、Q（4.0 kg）和 R（2.0 kg）放在光滑水平地面上。一個 36 N 的水平力由左向右推 P，如圖所示。',
    r'Three boxes P (6.0 kg), Q (4.0 kg) and R (2.0 kg) are in contact on a smooth horizontal floor. A horizontal force of 36 N pushes P from the left, as shown.',
    [P(1, 2, r'求箱子的加速度。', r'Find the acceleration of the boxes.',
       r'$a=\dfrac{36}{12}=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{36}{12}=%s$ m s$^{-2}$ (1A)' % sf(a), '1A'),
     P(2, 2, r'求 P 施於 Q 的力。', r'Find the force exerted by P on Q.',
       r'把 Q 和 R 當作一個物體：$F_{PQ}=(4.0+2.0)\times%s$ (1M) $=%s$ N (1A)' % (sf(a), sf(cPQ)), r'Treat Q and R as one body: $F_{PQ}=(4.0+2.0)\times%s$ (1M) $=%s$ N (1A)' % (sf(a), sf(cPQ)), '1M+1A'),
     P(1, 2, r'求 Q 施於 R 的力。', r'Find the force exerted by Q on R.',
       r'$F_{QR}=2.0\times%s=%s$ N (1A)' % (sf(a), sf(cQR)), r'$F_{QR}=2.0\times%s=%s$ N (1A)' % (sf(a), sf(cQR)), '1A'),
     P(2, 3, r'現在改為以 36 N 的水平力由右向左推 R。Q 與 R 之間的接觸力會比 (c) 的答案大還是小？試加以解釋。', r'Now a horizontal force of 36 N pushes R from the right instead. Will the contact force between Q and R be larger or smaller than your answer to (c)? Explain.',
       r'較大 (1)。加速度不變，但 R 現在要推動 P 和 Q（10 kg），接觸力 $=10\times%s=%s$ N (1)。' % (sf(a), sf(cRQ2)), r'Larger (1). The acceleration is unchanged but R now has to push P and Q (10 kg): contact force $=10\times%s=%s$ N (1).' % (sf(a), sf(cRQ2)), '1+1')],
    fig=hblocks([r'P\\6.0 kg', r'Q\\4.0 kg', r'R\\2.0 kg'], joins=['t', 't'], push='36 N')))

# C-SQ4 中：起重機三個階段
mX, mY, a1, a3 = 120.0, 80.0, 0.50, 0.50
T2 = mY * g
T1 = mY * (g + a1)
Tc3 = (mX + mY) * (g - a3)
Q.append(sq(2, T_,
    r'起重機的鋼纜吊着貨箱 X（120 kg），X 下面以一條輕繩吊着貨箱 Y（80 kg）。兩個貨箱由靜止開始向上運動，運動分為三個階段，如下表所示。' + GZ,
    r'The cable of a crane holds crate X (120 kg), and crate Y (80 kg) hangs below X on a light rope. The crates start from rest and move upwards in three stages, as shown in the table.' + GE,
    [P(1, 2, r'求階段 2 期間連接 X 和 Y 的繩的張力。', r'Find the tension in the rope joining X and Y during stage 2.',
       r'勻速，$T=80\times9.81=%s$ N (1A)' % sf(T2), r'Constant velocity: $T=80\times9.81=%s$ N (1A)' % sf(T2), '1A'),
     P(2, 2, r'求階段 1 期間連接 X 和 Y 的繩的張力。', r'Find the tension in the rope joining X and Y during stage 1.',
       r'$T-80\times9.81=80\times0.50$ (1M)，$T=%s$ N (1A)' % sf(T1), r'$T-80\times9.81=80\times0.50$ (1M), $T=%s$ N (1A)' % sf(T1), '1M+1A'),
     P(2, 2, r'求階段 3 期間鋼纜的張力。', r'Find the tension in the cable during stage 3.',
       r'向上運動但減速，加速度向下：$200\times9.81-T_c=200\times0.50$ (1M)，$T_c=%s$ N (1A)' % sf(Tc3), r'Moving up but slowing down, so the acceleration is downwards: $200\times9.81-T_c=200\times0.50$ (1M), $T_c=%s$ N (1A)' % sf(Tc3), '1M+1A')],
    fig_zh=table([('階段', ['1', '2', '3']), ('運動', ['向上加速', '勻速上升', '向上減速']), ('加速度大小 / m s$^{-2}$', ['0.50', '0', '0.50'])], cw=1.9, hw=3.6),
    fig_en=table([('stage', ['1', '2', '3']), ('motion', ['speeding up', 'steady', 'slowing down']), ('size of acceleration / m s$^{-2}$', ['0.50', '0', '0.50'])], cw=2.5, hw=4.6)))

# C-SQ5 難：繩的最大張力（有摩擦）及斷後的運動
mA, mB, fA, fB, Tb = 3.0, 2.0, 6.0, 4.0, 15.0
amax = (Tb - fA) / mA
Fm = Tb + fB + mB * amax
dA = fA / mA
Q.append(sq(3, T_,
    r'方塊 A（3.0 kg）和方塊 B（2.0 kg）以一條輕繩連接，放在粗糙水平地面上。一個水平力 $F$ 向右拉 B，A 在 B 後面被拖着。A 和 B 所受的摩擦力分別為 6.0 N 和 4.0 N。繩的張力超過 15 N 便會斷。',
    r'Block A (3.0 kg) and block B (2.0 kg) are connected by a light string on a rough horizontal floor. A horizontal force $F$ pulls B to the right and A is towed behind B. The friction on A and on B is 6.0 N and 4.0 N respectively. The string breaks if its tension exceeds 15 N.',
    [P(1, 3, r'畫出 A 的隔離體圖，只須顯示水平方向的力。', r'Draw the free-body diagram of A, showing the horizontal forces only.',
       r'向右的繩張力 $T$ 及向左的摩擦力 6.0 N（兩個都要正確）。', r'Tension $T$ to the right and friction 6.0 N to the left (both correct).', '1'),
     P(2, 2, r'證明兩方塊的加速度最大為 %s m s$^{-2}$，繩才不會斷。' % sf(amax), r'Show that the maximum acceleration of the blocks without breaking the string is %s m s$^{-2}$.' % sf(amax),
       r'隔離 A：$15-6.0=3.0a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(amax), r'Isolate A: $15-6.0=3.0a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(amax), '1M+1A'),
     P(2, 2, r'求 $F$ 的最大值。', r'Find the maximum value of $F$.',
       r'隔離 B：$F-15-4.0=2.0\times%s$ (1M)，$F=%s$ N (1A)' % (sf(amax), sf(Fm)), r'Isolate B: $F-15-4.0=2.0\times%s$ (1M), $F=%s$ N (1A)' % (sf(amax), sf(Fm)), '1M+1A'),
     P(2, 3, r'$F$ 稍為超過這個最大值，繩斷了。描述 A 其後的運動，並求其加速度。', r'$F$ slightly exceeds this maximum and the string breaks. Describe the subsequent motion of A and find its acceleration.',
       r'A 只受摩擦力，向右減速直至停下 (1)；減速度 $=\dfrac{6.0}{3.0}=%s$ m s$^{-2}$ (1)' % sf(dA), r'A is acted on by friction only and decelerates until it stops (1); deceleration $=\dfrac{6.0}{3.0}=%s$ m s$^{-2}$ (1)' % sf(dA), '1+1')],
    fig=hblocks([r'A\\3.0 kg', r'B\\2.0 kg'], pull='$F$')))

# C-SQ6 易：升降機內的磅
mp, mt, Tc = 50.0, 500.0, 5500.0
a = Tc / mt - g
Rd = mp * (g + a)
Q.append(sq(1, T_,
    r'一名 50 kg 的學生站在升降機內的磅上。升降機、磅和學生的總質量為 500 kg。鋼纜以 5500 N 的力豎直向上拉升降機。' + GZ,
    r'A student of mass 50 kg stands on a bathroom scale in a lift. The total mass of the lift, the scale and the student is 500 kg. The cable pulls the lift vertically upwards with a force of 5500 N.' + GE,
    [P(2, 2, r'求升降機的加速度。', r'Find the acceleration of the lift.',
       r'$5500-500\times9.81=500a$ (1M)，$a=%s$ m s$^{-2}$（向上）(1A)' % sf(a), r'$5500-500\times9.81=500a$ (1M), $a=%s$ m s$^{-2}$ (upwards) (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求磅的讀數（磅施於學生的力）。', r'Find the reading of the scale (the force exerted by the scale on the student).',
       r'隔離學生：$R-50\times9.81=50\times%s$ (1M)，$R=%s$ N (1A)' % (sf(a), sf(Rd)), r'Isolate the student: $R-50\times9.81=50\times%s$ (1M), $R=%s$ N (1A)' % (sf(a), sf(Rd)), '1M+1A'),
     P(1, 2, r'解釋為何讀數大於學生的重量。', r'Explain why the reading is greater than the weight of the student.',
       r'學生向上加速，所受的合力向上，所以磅的向上推力必須大於重量 (1)。', r'The student accelerates upwards, so the resultant force on the student is upwards; the upward push of the scale must exceed the weight (1).', '1')]))

# C-SQ7 中：火車
ml, mw, n, Fd, rl, rw = 8.0e4, 2.0e4, 5, 1.06e5, 6000.0, 2000.0
a = (Fd - rl - n * rw) / (ml + n * mw)
T1 = n * (mw * a + rw)
T5 = mw * a + rw
Q.append(sq(2, T_,
    r'一部 $8.0\times10^4$ kg 的機車拉着 5 卡相同的貨卡在水平路軌上加速，每卡貨卡的質量為 $2.0\times10^4$ kg。機車的驅動力為 $1.06\times10^5$ N。機車所受的阻力為 6000 N，每卡貨卡所受的阻力為 2000 N。',
    r'A locomotive of mass $8.0\times10^4$ kg pulls 5 identical wagons along a horizontal track. Each wagon has a mass of $2.0\times10^4$ kg. The driving force of the locomotive is $1.06\times10^5$ N. The resistive force on the locomotive is 6000 N and on each wagon is 2000 N.',
    [P(2, 2, r'求火車的加速度。', r'Find the acceleration of the train.',
       r'$a=\dfrac{1.06\times10^5-6000-5\times2000}{8.0\times10^4+5\times2.0\times10^4}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{1.06\times10^5-6000-5\times2000}{8.0\times10^4+5\times2.0\times10^4}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求機車與第一卡貨卡之間的連接器的張力。', r'Find the tension in the coupling between the locomotive and the first wagon.',
       r'隔離 5 卡貨卡：$T-5\times2000=5\times2.0\times10^4\times%s$ (1M)，$T=%s$ N (1A)' % (sf(a), sci(T1, 2).strip('$')), r'Isolate the 5 wagons: $T-5\times2000=5\times2.0\times10^4\times%s$ (1M), $T=%s$ N (1A)' % (sf(a), sci(T1, 2).strip('$')), '1M+1A'),
     P(1, 2, r'求第四卡與第五卡（最後一卡）貨卡之間的連接器的張力。', r'Find the tension in the coupling between the fourth and the fifth (last) wagon.',
       r'$T=2.0\times10^4\times%s+2000=%s$ N (1A)' % (sf(a), sci(T5, 2).strip('$')), r'$T=2.0\times10^4\times%s+2000=%s$ N (1A)' % (sf(a), sci(T5, 2).strip('$')), '1A'),
     P(1, 2, r'解釋為何第一個連接器的張力最大。', r'Explain why the tension in the first coupling is the largest.',
       r'第一個連接器要使後面全部 5 卡貨卡加速並克服它們的阻力，最後一個只需拉動一卡 (1)。', r'The first coupling has to accelerate all 5 wagons behind it and overcome their resistance, while the last one pulls only one wagon (1).', '1')],
    **figs(lambda L: train(5, '機車' if L == 'zh' else 'locomotive', '貨卡' if L == 'zh' else 'wagon', lw=1.9))))

# C-SQ8 中：實驗數據
mB = 0.60
Fs = [1.0, 2.0, 3.0, 4.0]
mA = 0.90
Ts = [f * mB / (mA + mB) for f in Fs]
a2 = Ts[1] / mB
Q.append(sq(2, T_,
    r'一名學生把小車 A 和小車 B（0.60 kg）以一個輕力感應器連接，放在已補償摩擦的跑道上。他用不同大小的水平力 $F$ 拉 A，B 在 A 後面被拖着，並記錄力感應器的讀數 $T$，結果如下表所示。',
    r'A student connects trolley A and trolley B (0.60 kg) with a light force sensor and places them on a friction-compensated runway. He pulls A with horizontal forces $F$ of different sizes, with B towed behind A, and records the reading $T$ of the force sensor. The results are shown in the table.',
    [P(2, 2, r'求 $F=2.0$ N 時小車的加速度。', r'Find the acceleration of the trolleys when $F=2.0$ N.',
       r'隔離 B：$a=\dfrac{T}{m_B}=\dfrac{%s}{0.60}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (sf(Ts[1]), sf(a2)), r'Isolate B: $a=\dfrac{T}{m_B}=\dfrac{%s}{0.60}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (sf(Ts[1]), sf(a2)), '1M+1A'),
     P(2, 3, r'求小車 A 的質量。', r'Find the mass of trolley A.',
       r'整體：$2.0=(m_A+0.60)\times%s$ (1M)，$m_A=%s$ kg (1A)（或用 $T/F=m_B/(m_A+m_B)=%s$）' % (sf(a2), sf(mA, 2), sf(Ts[1] / 2, 2)), r'Whole system: $2.0=(m_A+0.60)\times%s$ (1M), $m_A=%s$ kg (1A) (or use $T/F=m_B/(m_A+m_B)=%s$)' % (sf(a2), sf(mA, 2), sf(Ts[1] / 2, 2)), '1M+1A'),
     P(2, 3, r'描述怎樣用打點計時器量度小車的加速度。', r'Describe how the acceleration of the trolleys can be measured with a ticker-tape timer.',
       r'把紙帶穿過打點計時器並貼在小車上，小車加速時在紙帶上打點 (1)；在紙帶上每隔相同時間（例如每 5 個點間隔）量度距離，求出各段的平均速度，再由速度的轉變除以時間求加速度 (1)。', r'Attach a tape threaded through the ticker-tape timer to the trolley so that dots are printed as it accelerates (1); measure the lengths of sections of equal time interval (e.g. every 5 dot-spaces), find the average velocities and divide the change in velocity by the time to get the acceleration (1).', '1+1')],
    fig=table([(r'$F$ / N', [sf(f, 2) for f in Fs]), (r'$T$ / N', [sf(t) for t in Ts])])))

# C-SQ9 中：書在托盤上，最大摩擦
mt, mb, fmax, F1, F3 = 0.60, 1.4, 2.4, 5.0, 12.0
a1 = F1 / (mt + mb)
f1 = mt * a1
amax = fmax / mt
Fm = (mt + mb) * amax
Q.append(sq(2, T_,
    r'一本 0.60 kg 的書放在一個 1.4 kg 的托盤上，托盤放在光滑水平桌面上。書與托盤之間的摩擦力最大為 2.4 N。一個水平力 $F$ 拉托盤。',
    r'A book of mass 0.60 kg rests on a tray of mass 1.4 kg on a smooth horizontal table. The maximum friction between the book and the tray is 2.4 N. A horizontal force $F$ pulls the tray.',
    [P(3, 3, r'$F=5.0$ N 時，書與托盤一起運動。求它們的加速度及托盤施於書的摩擦力。', r'When $F=5.0$ N, the book moves with the tray. Find their acceleration and the friction exerted by the tray on the book.',
       r'$a=\dfrac{5.0}{2.0}$ (1M) $=%s$ m s$^{-2}$ (1A)；$f=0.60\times%s=%s$ N (1A)' % (sf(a1), sf(a1), sf(f1)), r'$a=\dfrac{5.0}{2.0}$ (1M) $=%s$ m s$^{-2}$ (1A); $f=0.60\times%s=%s$ N (1A)' % (sf(a1), sf(a1), sf(f1)), '1M+1A+1A'),
     P(2, 2, r'求書不會在托盤上滑動時 $F$ 的最大值。', r'Find the maximum value of $F$ for which the book does not slide on the tray.',
       r'$a_{\max}=\dfrac{2.4}{0.60}=%s$ m s$^{-2}$ (1M)；$F=2.0\times%s=%s$ N (1A)' % (sf(amax), sf(amax), sf(Fm)), r'$a_{\max}=\dfrac{2.4}{0.60}=%s$ m s$^{-2}$ (1M); $F=2.0\times%s=%s$ N (1A)' % (sf(amax), sf(amax), sf(Fm)), '1M+1A'),
     P(1, 2, r'若 $F=12$ N，書相對於托盤會怎樣運動？', r'If $F=12$ N, how does the book move relative to the tray?',
       r'書的加速度最多只有 %s m s$^{-2}$，小於托盤的加速度，所以書相對托盤向後滑 (1)。' % sf(amax), r'The acceleration of the book is at most %s m s$^{-2}$, less than that of the tray, so the book slides backwards relative to the tray (1).' % sf(amax), '1')],
    **figs(lambda L: stacked('書' if L == 'zh' else 'book', '托盤' if L == 'zh' else 'tray', '$F$'))))

# C-SQ10 難：剎車時拖桿受壓
mtk, mtr, u, sd = 3000.0, 1500.0, 20.0, 50.0
a = u ** 2 / (2 * sd)
Fb = (mtk + mtr) * a
Fbar = mtr * a
Q.append(sq(3, T_,
    r'一輛 3000 kg 的貨車以拖桿拖着一架 1500 kg 的拖卡，以 20 m s$^{-1}$ 在水平路上行駛。司機剎車，貨車和拖卡以勻減速在 50 m 內停下。拖卡沒有剎車，只有貨車受剎車力，其他阻力可忽略。',
    r'A lorry of mass 3000 kg tows a trailer of mass 1500 kg with a tow bar at 20 m s$^{-1}$ along a level road. The driver brakes and the lorry and trailer stop in 50 m with uniform deceleration. The trailer has no brakes; only the lorry experiences a braking force. Other resistive forces are negligible.',
    [P(2, 2, r'求減速度的大小。', r'Find the magnitude of the deceleration.',
       r'$0=20^2-2a(50)$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0=20^2-2a(50)$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(1, 2, r'求路面施於貨車的剎車力。', r'Find the braking force from the road on the lorry.',
       r'$F=(3000+1500)\times%s=%s$ N (1A)' % (sf(a), sci(Fb, 2).strip('$')), r'$F=(3000+1500)\times%s=%s$ N (1A)' % (sf(a), sci(Fb, 2).strip('$')), '1A'),
     P(3, 3, r'求剎車期間拖桿施於拖卡的力的大小和方向。拖桿受拉還是受壓？', r'Find the magnitude and direction of the force exerted by the tow bar on the trailer during braking. Is the tow bar in tension or in compression?',
       r'隔離拖卡：$F=1500\times%s$ (1M) $=%s$ N (1A)，方向向後；拖桿把拖卡向後推，所以受壓 (1)。' % (sf(a), sf(Fbar)), r'Isolate the trailer: $F=1500\times%s$ (1M) $=%s$ N (1A), directed backwards; the bar pushes the trailer backwards, so it is in compression (1).' % (sf(a), sf(Fbar)), '1M+1A+1'),
     P(1, 2, r'解釋為何重型拖卡通常都有自己的剎車。', r'Explain why heavy trailers usually have their own brakes.',
       r'否則拖卡要靠拖桿把它向後推來減速，拖桿受很大的壓力，而且貨車要提供全部剎車力 (1)。', r'Otherwise the trailer can only be slowed by the tow bar pushing back on it, putting a large compressive force on the bar, and the lorry must supply all the braking force (1).', '1')],
    **figs(lambda L: tow('貨車' if L == 'zh' else 'lorry', '拖卡' if L == 'zh' else 'trailer'))))

# C-SQ11 易：推兩個貨箱，畫隔離體圖
mA, mB, F = 25.0, 15.0, 75.0
a = F / (mA + mB)
Pc = mB * a
Q.append(sq(1, T_,
    r'一名工人以 75 N 的水平力推貨箱 A（25 kg），A 推着前面的貨箱 B（15 kg），兩者在光滑水平地面上一起加速，如圖所示。',
    r'A worker pushes crate A (25 kg) with a horizontal force of 75 N, and A pushes crate B (15 kg) in front of it. They accelerate together on a smooth horizontal floor, as shown.',
    [P(2, 4, r'分別畫出 A 和 B 的隔離體圖，只須顯示水平方向的力。以 $P$ 代表兩者之間的接觸力。', r'Draw the free-body diagrams of A and of B, showing the horizontal forces only. Let $P$ be the contact force between them.',
       r'A：75 N 向右、$P$ 向左 (1)；B：$P$ 向右 (1)。', r'A: 75 N to the right and $P$ to the left (1); B: $P$ to the right (1).', '1+1'),
     P(1, 2, r'求貨箱的加速度。', r'Find the acceleration of the crates.',
       r'$a=\dfrac{75}{40}=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{75}{40}=%s$ m s$^{-2}$ (1A)' % sf(a), '1A'),
     P(2, 2, r'求 $P$。', r'Find $P$.',
       r'隔離 B：$P=15\times%s$ (1M) $=%s$ N (1A)' % (sf(a), sf(Pc)), r'Isolate B: $P=15\times%s$ (1M) $=%s$ N (1A)' % (sf(a), sf(Pc)), '1M+1A')],
    fig=hblocks([r'A\\25 kg', r'B\\15 kg'], joins=['t'], push='75 N')))

# C-SQ12 中：拖船拖兩艘躉船
m1, m2, r1, r2, T1 = 3.0e4, 2.0e4, 2000.0, 1500.0, 1.2e4
a = (T1 - r1 - r2) / (m1 + m2)
T2 = m2 * a + r2
Q.append(sq(2, T_,
    r'一艘拖船以纜索拖着躉船 1（$3.0\times10^4$ kg），躉船 1 再以另一條纜索拖着躉船 2（$2.0\times10^4$ kg），三者排成一直線。水施於躉船 1 和躉船 2 的阻力分別為 2000 N 和 1500 N。拖船與躉船 1 之間的纜索的張力為 $1.2\times10^4$ N。',
    r'A tugboat tows barge 1 ($3.0\times10^4$ kg) with a cable, and barge 1 tows barge 2 ($2.0\times10^4$ kg) with another cable, all in a straight line. The water resistance on barge 1 and on barge 2 is 2000 N and 1500 N respectively. The tension in the cable between the tugboat and barge 1 is $1.2\times10^4$ N.',
    [P(2, 2, r'求躉船的加速度。', r'Find the acceleration of the barges.',
       r'把兩艘躉船當作一個物體：$1.2\times10^4-2000-1500=5.0\times10^4a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'Treat the two barges as one body: $1.2\times10^4-2000-1500=5.0\times10^4a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求兩艘躉船之間的纜索的張力。', r'Find the tension in the cable between the two barges.',
       r'隔離躉船 2：$T-1500=2.0\times10^4\times%s$ (1M)，$T=%s$ N (1A)' % (sf(a), sf(T2)), r'Isolate barge 2: $T-1500=2.0\times10^4\times%s$ (1M), $T=%s$ N (1A)' % (sf(a), sf(T2)), '1M+1A'),
     P(2, 3, r'拖船逐漸加大拉力。兩條纜索的強度相同，哪一條會先斷？試加以解釋。', r'The tugboat gradually increases its pull. The two cables have the same strength. Which cable will break first? Explain.',
       r'拖船與躉船 1 之間的纜索 (1)；它要拉動兩艘躉船並克服兩者的阻力，張力總是較大 (1)。', r'The cable between the tugboat and barge 1 (1); it must accelerate both barges and overcome both resistances, so its tension is always larger (1).', '1+1')]))

# C-SQ13 難：砝碼吊架
mh, ms, Fu, Fd = 0.10, 0.10, 5.0, 3.0
M = mh + 3 * ms
au = Fu / M - g
Nb = 3 * ms * (g + au)
Nm = 2 * ms * (g + au)
ad = g - Fd / M
Nt = ms * (g - ad)


def hanger_fig(F):
    b = PIC + r'\draw[thick] (0,0.86) -- (0,1.5);' + varrow(0, 1.5, 2.4, F)
    b += r'\draw[thick] (0,0.5) -- (0,-1.4);'
    b += r'\draw[thick] (0,0.5) arc[start angle=-90,end angle=180,radius=0.18];'
    b += r'\filldraw[fill=gray!40,draw=black] (-0.9,-1.6) rectangle (0.9,-1.4);'
    labs = ['Z', 'Y', 'X']
    for i in range(3):
        y0 = -1.4 + i * 0.4
        b += r'\filldraw[fill=gray!12,draw=black,thick] (-0.75,%.2f) rectangle (0.75,%.2f);' % (y0, y0 + 0.4)
        b += r'\node[font=\footnotesize] at (1.1,%.2f) {%s};' % (y0 + 0.2, labs[i])
    b += r'\draw[thick] (0,-1.4) -- (0,0.6);'
    return b + END


Q.append(sq(3, T_,
    r'一個 0.10 kg 的砝碼吊架上放着三個 0.10 kg 的槽碼 X、Y 和 Z（Z 在最下面），如圖所示。一名學生用一條繩豎直提起吊架。' + GZ,
    r'A slotted-mass hanger of mass 0.10 kg carries three slotted masses X, Y and Z of 0.10 kg each (Z at the bottom), as shown. A student lifts the hanger vertically with a string.' + GE,
    [P(2, 2, r'繩的拉力為 5.0 N。求吊架的加速度。', r'The pull of the string is 5.0 N. Find the acceleration of the hanger.',
       r'$5.0-0.40\times9.81=0.40a$ (1M)，$a=%s$ m s$^{-2}$（向上）(1A)' % sf(au), r'$5.0-0.40\times9.81=0.40a$ (1M), $a=%s$ m s$^{-2}$ (upwards) (1A)' % sf(au), '1M+1A'),
     P(2, 2, r'求吊架底座施於 Z 的力。', r'Find the force exerted by the base of the hanger on Z.',
       r'把三個槽碼當作一個物體：$R-0.30\times9.81=0.30\times%s$ (1M)，$R=%s$ N (1A)' % (sf(au), sf(Nb)), r'Treat the three slotted masses as one body: $R-0.30\times9.81=0.30\times%s$ (1M), $R=%s$ N (1A)' % (sf(au), sf(Nb)), '1M+1A'),
     P(1, 2, r'求 Z 施於 Y 的力。', r'Find the force exerted by Z on Y.',
       r'$0.20\times(9.81+%s)=%s$ N (1A)' % (sf(au), sf(Nm)), r'$0.20\times(9.81+%s)=%s$ N (1A)' % (sf(au), sf(Nm)), '1A'),
     P(2, 3, r'其後學生把繩的拉力減至 3.0 N。求這時 Y 施於 X 的力。', r'The student then reduces the pull of the string to 3.0 N. Find the force exerted by Y on X now.',
       r'$a=9.81-\dfrac{3.0}{0.40}=%s$ m s$^{-2}$（向下）(1M)；$0.10\times9.81-R=0.10\times%s$，$R=%s$ N (1A)' % (sf(ad), sf(ad), sf(Nt)), r'$a=9.81-\dfrac{3.0}{0.40}=%s$ m s$^{-2}$ (downwards) (1M); $0.10\times9.81-R=0.10\times%s$, $R=%s$ N (1A)' % (sf(ad), sf(ad), sf(Nt)), '1M+1A')],
    fig=hanger_fig('$F$')))

# C-SQ14 中：由加速度及張力求摩擦力
mR, mF, T, a, fF = 4.0, 2.0, 10.0, 1.5, 2.0
fR = T - mR * a
F = T + fF + mF * a
Q.append(sq(2, T_,
    r'方塊 P（4.0 kg）和方塊 Q（2.0 kg）以一條輕繩連接，放在粗糙水平地面上。一個水平力 $F$ 向右拉 Q，P 在 Q 後面被拖着。兩方塊的加速度為 1.5 m s$^{-2}$，繩的張力為 10 N。',
    r'Block P (4.0 kg) and block Q (2.0 kg) are connected by a light string on a rough horizontal floor. A horizontal force $F$ pulls Q to the right and P is towed behind Q. The acceleration of the blocks is 1.5 m s$^{-2}$ and the tension in the string is 10 N.',
    [P(1, 3, r'畫出 P 的隔離體圖，只須顯示水平方向的力。', r'Draw the free-body diagram of P, showing the horizontal forces only.',
       r'向右的張力 10 N 及向左的摩擦力 $f_P$（兩個都要正確）。', r'Tension 10 N to the right and friction $f_P$ to the left (both correct).', '1'),
     P(2, 2, r'求 P 所受的摩擦力。', r'Find the friction acting on P.',
       r'$10-f_P=4.0\times1.5$ (1M)，$f_P=%s$ N (1A)' % sf(fR, 2), r'$10-f_P=4.0\times1.5$ (1M), $f_P=%s$ N (1A)' % sf(fR, 2), '1M+1A'),
     P(2, 2, r'Q 所受的摩擦力為 2.0 N。求 $F$。', r'The friction acting on Q is 2.0 N. Find $F$.',
       r'$F-10-2.0=2.0\times1.5$ (1M)，$F=%s$ N (1A)' % sf(F), r'$F-10-2.0=2.0\times1.5$ (1M), $F=%s$ N (1A)' % sf(F), '1M+1A')],
    fig=hblocks([r'P\\4.0 kg', r'Q\\2.0 kg'], pull='$F$')))

# C-SQ15 難：拉哪一架雪橇繩才不斷（輕繩）
ms_, mr, F, Tb = 6.0, 2.0, 24.0, 15.0
a = F / (ms_ + mr)
Te = ms_ * a
Tm = mr * a
assert Te > Tb > Tm
Q.append(sq(3, T_,
    r'雪橇 P（6.0 kg）和雪橇 Q（2.0 kg）以一條輕繩連接，放在光滑冰面上。一個 24 N 的水平力向右拉 Q，P 在 Q 後面被拖着，如圖所示。',
    r'Sledge P (6.0 kg) and sledge Q (2.0 kg) are connected by a light rope on smooth ice. A horizontal force of 24 N pulls Q to the right and P is towed behind Q, as shown.',
    [P(1, 2, r'求雪橇的加速度。', r'Find the acceleration of the sledges.',
       r'$a=\dfrac{24}{6.0+2.0}=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{24}{6.0+2.0}=%s$ m s$^{-2}$ (1A)' % sf(a), '1A'),
     P(1, 2, r'求繩的張力。', r'Find the tension in the rope.',
       r'隔離 P：$T=6.0\times%s=%s$ N (1A)' % (sf(a), sf(Te)), r'Isolate P: $T=6.0\times%s=%s$ N (1A)' % (sf(a), sf(Te)), '1A'),
     P(2, 3, r'實際上這條繩的張力超過 15 N 便會斷，所以上述情況下繩會斷。若改為以同一個 24 N 的水平力向左拉 P（Q 在 P 後面被拖着），繩會否斷？試以計算支持你的答案。', r'In fact this rope breaks if its tension exceeds 15 N, so it would break in the situation above. If instead the same 24 N horizontal force pulls P to the left (with Q towed behind P), will the rope break? Support your answer with a calculation.',
       r'加速度不變；隔離 Q：$T=2.0\times%s=%s$ N (1M)，小於 15 N，繩不會斷 (1A)。' % (sf(a), sf(Tm)), r'The acceleration is unchanged; isolate Q: $T=2.0\times%s=%s$ N (1M), less than 15 N, so the rope does not break (1A).' % (sf(a), sf(Tm)), '1M+1A'),
     P(1, 2, r'解釋為何「輕繩」上各點的張力都相同。', r'Explain why the tension is the same at every point of a light rope.',
       r'輕繩質量可忽略，任何一段繩所受的合力 $=ma=0$，所以兩端的張力相等 (1)。', r'A light rope has negligible mass, so the resultant force on any section $=ma=0$ and the tensions at its two ends are equal (1).', '1')],
    fig=hblocks([r'P\\6.0 kg', r'Q\\2.0 kg'], pull='24 N')))

# C-SQ16 易：玩具火車
me, mc1, n, a = 0.60, 0.20, 3, 0.50
T1 = n * mc1 * a
T23 = mc1 * a
Fd = (me + n * mc1) * a
Q.append(sq(1, T_,
    r'一部 0.60 kg 的電動玩具火車頭拉着 3 卡相同的車卡在光滑水平路軌上以 0.50 m s$^{-2}$ 加速，每卡車卡的質量為 0.20 kg。',
    r'An electric toy engine of mass 0.60 kg pulls 3 identical carriages along a smooth horizontal track with an acceleration of 0.50 m s$^{-2}$. Each carriage has a mass of 0.20 kg.',
    [P(2, 2, r'求火車頭與第一卡車卡之間的連接器的張力。', r'Find the tension in the coupling between the engine and the first carriage.',
       r'$T=3\times0.20\times0.50$ (1M) $=%s$ N (1A)' % sf(T1), r'$T=3\times0.20\times0.50$ (1M) $=%s$ N (1A)' % sf(T1), '1M+1A'),
     P(1, 2, r'求第二卡與第三卡車卡之間的連接器的張力。', r'Find the tension in the coupling between the second and the third carriage.',
       r'$T=0.20\times0.50=%s$ N (1A)' % sf(T23), r'$T=0.20\times0.50=%s$ N (1A)' % sf(T23), '1A'),
     P(2, 2, r'求火車頭的驅動力。', r'Find the driving force of the engine.',
       r'$F=(0.60+3\times0.20)\times0.50$ (1M) $=%s$ N (1A)' % sf(Fd), r'$F=(0.60+3\times0.20)\times0.50$ (1M) $=%s$ N (1A)' % sf(Fd), '1M+1A')],
    **figs(lambda L: train(3, '火車頭' if L == 'zh' else 'engine', '車卡' if L == 'zh' else 'carriage', lw=1.5, w=1.4))))

# C-SQ17 中：有摩擦時由兩邊推
mA, mB, fA, fB, F = 8.0, 4.0, 16.0, 8.0, 48.0
a = (F - fA - fB) / (mA + mB)
c1 = mB * a + fB
c2 = mA * a + fA
Q.append(sq(2, T_,
    r'兩個緊貼的箱子 A（8.0 kg）和 B（4.0 kg）放在粗糙水平地面上，A 和 B 所受的摩擦力分別為 16 N 和 8.0 N。一個 48 N 的水平力由左向右推 A，如圖所示。',
    r'Two boxes A (8.0 kg) and B (4.0 kg) are in contact on a rough horizontal floor. The friction on A and on B is 16 N and 8.0 N respectively. A horizontal force of 48 N pushes A from the left, as shown.',
    [P(2, 2, r'求箱子的加速度。', r'Find the acceleration of the boxes.',
       r'$a=\dfrac{48-16-8.0}{8.0+4.0}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{48-16-8.0}{8.0+4.0}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求 A 施於 B 的力。', r'Find the force exerted by A on B.',
       r'隔離 B：$P-8.0=4.0\times%s$ (1M)，$P=%s$ N (1A)' % (sf(a), sf(c1)), r'Isolate B: $P-8.0=4.0\times%s$ (1M), $P=%s$ N (1A)' % (sf(a), sf(c1)), '1M+1A'),
     P(2, 2, r'若改為以 48 N 的水平力由右向左推 B（摩擦力大小不變），求兩箱之間的接觸力。', r'If instead a horizontal force of 48 N pushes B from the right (friction unchanged in size), find the contact force between the boxes.',
       r'加速度大小不變。隔離 A：$P-16=8.0\times%s$ (1M)，$P=%s$ N (1A)' % (sf(a), sf(c2)), r'The size of the acceleration is unchanged. Isolate A: $P-16=8.0\times%s$ (1M), $P=%s$ N (1A)' % (sf(a), sf(c2)), '1M+1A')],
    fig=hblocks([r'A\\8.0 kg', r'B\\4.0 kg'], joins=['t'], push='48 N')))

# C-SQ18 中：v-t 圖
mtk, mtr, v, t, rtr, rtk = 4000.0, 2000.0, 12.0, 15.0, 800.0, 1200.0
a = v / t
Tb = mtr * a + rtr
Fd = (mtk + mtr) * a + rtr + rtk
Q.append(sq(2, T_,
    r'一輛 4000 kg 的貨車以拖桿拖着一架 2000 kg 的拖卡，由靜止開始沿水平路加速，速度–時間關係線如圖所示。貨車和拖卡所受的阻力分別為 1200 N 和 800 N。',
    r'A lorry of mass 4000 kg tows a trailer of mass 2000 kg with a tow bar, starting from rest along a level road. The velocity–time graph is shown. The resistive forces on the lorry and the trailer are 1200 N and 800 N respectively.',
    [P(1, 2, r'由圖求加速度。', r'Find the acceleration from the graph.',
       r'$a=\dfrac{12}{15}=%s$ m s$^{-2}$ (1A)' % sf(a, 2), r'$a=\dfrac{12}{15}=%s$ m s$^{-2}$ (1A)' % sf(a, 2), '1A'),
     P(2, 2, r'求拖桿施於拖卡的力。', r'Find the force exerted by the tow bar on the trailer.',
       r'$T-800=2000\times%s$ (1M)，$T=%s$ N (1A)' % (sf(a, 2), sf(Tb)), r'$T-800=2000\times%s$ (1M), $T=%s$ N (1A)' % (sf(a, 2), sf(Tb)), '1M+1A'),
     P(2, 2, r'求貨車的驅動力。', r'Find the driving force of the lorry.',
       r'$F-1200-800=6000\times%s$ (1M)，$F=%s$ N (1A)' % (sf(a, 2), sf(Fd)), r'$F-1200-800=6000\times%s$ (1M), $F=%s$ N (1A)' % (sf(a, 2), sf(Fd)), '1M+1A')],
    fig=vtgraph(15, 12, {15: '15'}, {12: '12'})))

# C-SQ19 中：糾正錯誤觀念
mP, mQ, F = 3.0, 2.0, 10.0
a = F / (mP + mQ)
T = mP * a
Q.append(sq(2, T_,
    r'方塊 P（3.0 kg）和方塊 Q（2.0 kg）以一條輕繩連接，放在光滑水平面上。一個 10 N 的水平力向右拉 Q，P 在 Q 後面被拖着。一名學生說：「繩把 10 N 的力傳到 P，所以繩的張力是 10 N。」',
    r'Block P (3.0 kg) and block Q (2.0 kg) are connected by a light string on a smooth horizontal surface. A horizontal force of 10 N pulls Q to the right and P is towed behind Q. A student says, “The string passes the 10 N force on to P, so the tension in the string is 10 N.”',
    [P(1, 2, r'求兩方塊的加速度。', r'Find the acceleration of the blocks.',
       r'$a=\dfrac{10}{5.0}=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{10}{5.0}=%s$ m s$^{-2}$ (1A)' % sf(a), '1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'隔離 P：$T=3.0\times%s$ (1M) $=%s$ N (1A)' % (sf(a), sf(T)), r'Isolate P: $T=3.0\times%s$ (1M) $=%s$ N (1A)' % (sf(a), sf(T)), '1M+1A'),
     P(2, 3, r'參考 Q 的隔離體圖，解釋為何張力必定小於 10 N。', r'With reference to the free-body diagram of Q, explain why the tension must be less than 10 N.',
       r'Q 受 10 N 向右的拉力及繩向左的拉力 $T$ (1)；Q 向右加速，合力 $10-T=m_Qa>0$，所以 $T<10$ N (1)。', r'Q is acted on by the 10 N pull to the right and the string tension $T$ to the left (1); Q accelerates to the right, so $10-T=m_Qa>0$ and $T<10$ N (1).', '1+1'),
     P(1, 2, r'解釋為何把 P 和 Q 當作一個系統時，計算中不用理會繩的張力。', r'Explain why the tension can be ignored when P and Q are treated as one system.',
       r'繩施於 P 和 Q 的兩個拉力是系統內的力，大小相等、方向相反，互相抵消 (1)。', r'The pulls of the string on P and on Q are internal forces, equal in size and opposite in direction, so they cancel (1).', '1')],
    fig=hblocks([r'P\\3.0 kg', r'Q\\2.0 kg'], pull='10 N')))

# C-SQ20 難：力作用在上面的方塊
mX, mY, fmax, F1 = 1.0, 3.0, 2.4, 2.0
a1 = F1 / (mX + mY)
fY = mY * a1
aY = fmax / mY
Fm = (mX + mY) * aY
Fm2 = (mX + mY) * fmax / mX
Q.append(sq(3, T_,
    r'方塊 X（1.0 kg）放在木板 Y（3.0 kg）上，木板放在光滑水平地面上。X 與 Y 之間的摩擦力最大為 2.4 N。一個水平力 $F$ 向右拉 X，如圖所示。',
    r'Block X (1.0 kg) rests on board Y (3.0 kg), which lies on a smooth horizontal floor. The maximum friction between X and Y is 2.4 N. A horizontal force $F$ pulls X to the right, as shown.',
    [P(1, 3, r'畫出 Y 的隔離體圖，只須顯示水平方向的力。', r'Draw the free-body diagram of Y, showing the horizontal forces only.',
       r'只有一個向右的力：X 施於 Y 的摩擦力 (1)。', r'A single force to the right: the friction exerted by X on Y (1).', '1'),
     P(2, 2, r'$F=2.0$ N 時，X 和 Y 一起運動。求 X 施於 Y 的摩擦力。', r'When $F=2.0$ N, X and Y move together. Find the friction exerted by X on Y.',
       r'$a=\dfrac{2.0}{4.0}=%s$ m s$^{-2}$ (1M)；$f=3.0\times%s=%s$ N (1A)' % (sf(a1), sf(a1), sf(fY)), r'$a=\dfrac{2.0}{4.0}=%s$ m s$^{-2}$ (1M); $f=3.0\times%s=%s$ N (1A)' % (sf(a1), sf(a1), sf(fY)), '1M+1A'),
     P(2, 2, r'求兩者沒有相對滑動時 $F$ 的最大值。', r'Find the maximum value of $F$ for which there is no relative sliding.',
       r'Y 只靠摩擦力加速：$a_{\max}=\dfrac{2.4}{3.0}=%s$ m s$^{-2}$ (1M)；$F=4.0\times%s=%s$ N (1A)' % (sf(aY), sf(aY), sf(Fm)), r'Y is accelerated only by friction: $a_{\max}=\dfrac{2.4}{3.0}=%s$ m s$^{-2}$ (1M); $F=4.0\times%s=%s$ N (1A)' % (sf(aY), sf(aY), sf(Fm)), '1M+1A'),
     P(1, 3, r'若 $F$ 改為作用在 Y 上，$F$ 的最大值會較大還是較小？試加以解釋。', r'If $F$ acts on Y instead, will the maximum value of $F$ be larger or smaller? Explain.',
       r'較大：這時要靠摩擦力加速的是較輕的 X，$a_{\max}=\dfrac{2.4}{1.0}=2.4$ m s$^{-2}$，$F_{\max}=4.0\times2.4=%s$ N (1)。' % sf(Fm2), r'Larger: friction now has to accelerate only the lighter X, $a_{\max}=\dfrac{2.4}{1.0}=2.4$ m s$^{-2}$, $F_{\max}=4.0\times2.4=%s$ N (1).' % sf(Fm2), '1')],
    fig=stacked('X', 'Y', '$F$', on='top')))

# =====================================================================
# 連接體 S（13）
# =====================================================================
# C-S1 易
m1, m2, F = 12.0, 8.0, 30.0
a = F / (m1 + m2)
Q.append(s(1, T_, 2, 3,
    r'兩架雪橇（12 kg 和 8.0 kg）以一條輕繩連接，放在光滑冰面上。一個 30 N 的水平力拉前面的雪橇。求雪橇的加速度。',
    r'Two sledges (12 kg and 8.0 kg) are connected by a light rope on smooth ice. A horizontal force of 30 N pulls the front sledge. Find the acceleration of the sledges.',
    r'$a=\dfrac{30}{12+8.0}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{30}{12+8.0}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a)))

# C-S2 易
m1, m2, F = 6.0, 2.0, 16.0
a = F / (m1 + m2)
Pc = m2 * a
Q.append(s(1, T_, 2, 3,
    r'一個 16 N 的水平力推着一個 6.0 kg 的箱子，箱子推着前面一個 2.0 kg 的箱子，兩者在光滑水平地面上一起加速。求兩箱之間的接觸力。',
    r'A horizontal force of 16 N pushes a 6.0 kg box, which pushes a 2.0 kg box in front of it; they accelerate together on a smooth horizontal floor. Find the contact force between the boxes.',
    r'$a=\dfrac{16}{8.0}=%s$ m s$^{-2}$ (1M)；隔離 2.0 kg 箱子：$P=2.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(Pc)),
    r'$a=\dfrac{16}{8.0}=%s$ m s$^{-2}$ (1M); isolate the 2.0 kg box: $P=2.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(Pc))))

# C-S3 中
mv, mcar, a, rc = 2000.0, 1000.0, 0.60, 400.0
Tr = mcar * a + rc
Q.append(s(2, T_, 2, 3,
    r'一輛客貨車以拖繩拖着一輛 1000 kg 的壞車在水平路上以 0.60 m s$^{-2}$ 加速，壞車所受的阻力為 400 N。拖繩保持水平。求拖繩的張力。',
    r'A van tows a broken-down car of mass 1000 kg with a tow rope along a level road with an acceleration of 0.60 m s$^{-2}$. The resistive force on the car is 400 N and the rope is horizontal. Find the tension in the tow rope.',
    r'隔離壞車：$T-400=1000\times0.60$ (1M)，$T=%s$ N (1A)' % sf(Tr), r'Isolate the car: $T-400=1000\times0.60$ (1M), $T=%s$ N (1A)' % sf(Tr)))

# C-S4 中：逆向求拉力
mF, mR, T = 2.5, 1.5, 3.0
a = T / mR
F = (mF + mR) * a
Q.append(s(2, T_, 2, 3,
    r'方塊 A（2.5 kg）和方塊 B（1.5 kg）以一條輕繩連接，放在光滑水平面上。一個水平力拉 A，B 在 A 後面被拖着，繩的張力為 3.0 N。求拉力的大小。',
    r'Block A (2.5 kg) and block B (1.5 kg) are connected by a light string on a smooth horizontal surface. A horizontal force pulls A and B is towed behind A. The tension in the string is 3.0 N. Find the size of the pulling force.',
    r'隔離 B：$a=\dfrac{3.0}{1.5}=%s$ m s$^{-2}$ (1M)；整體：$F=4.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(F)),
    r'Isolate B: $a=\dfrac{3.0}{1.5}=%s$ m s$^{-2}$ (1M); whole system: $F=4.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(F))))

# C-S5 中：吊桶及工具箱
mb, mt, a = 8.0, 4.0, 1.2
Tu = (mb + mt) * (g + a)
Q.append(s(2, T_, 2, 3,
    r'一條繩豎直吊着一個 8.0 kg 的桶，桶下面以另一條繩吊着一個 4.0 kg 的工具箱。兩者以 1.2 m s$^{-2}$ 的加速度向上加速。求上面那條繩的張力。' + GZ,
    r'A rope holds an 8.0 kg bucket vertically, and a 4.0 kg toolbox hangs below the bucket on another rope. They accelerate upwards at 1.2 m s$^{-2}$. Find the tension in the upper rope.' + GE,
    r'$T-12\times9.81=12\times1.2$ (1M)，$T=%s$ N (1A)' % sf(Tu), r'$T-12\times9.81=12\times1.2$ (1M), $T=%s$ N (1A)' % sf(Tu)))

# C-S6 中：過山車
mcart, n, F, k = 150.0, 6, 1800.0, 3
a = F / (n * mcart)
P34 = k * mcart * a
Q.append(s(2, T_, 3, 3,
    r'一列遊樂場小火車由 6 卡相同的車卡組成，每卡質量為 150 kg。一條纜索以 1800 N 的水平力拉第一卡車卡，使小火車在水平路軌上加速，阻力可忽略。求第三卡與第四卡車卡之間的連接器的張力。',
    r'A small amusement-park train consists of 6 identical cars of mass 150 kg each. A cable pulls the first car with a horizontal force of 1800 N so that the train accelerates along a horizontal track; resistance is negligible. Find the tension in the coupling between the third and the fourth car.',
    r'$a=\dfrac{1800}{6\times150}=%s$ m s$^{-2}$ (1M)；連接器拉動後面 3 卡 (1M)：$T=3\times150\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(P34)),
    r'$a=\dfrac{1800}{6\times150}=%s$ m s$^{-2}$ (1M); the coupling pulls the last 3 cars (1M): $T=3\times150\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(P34))))

# C-S7 中：求後面方塊質量
F, mA, a = 30.0, 5.0, 2.0
T = F - mA * a
mB = T / a
Q.append(s(2, T_, 3, 3,
    r'方塊 A（5.0 kg）和方塊 B 以一條輕繩連接，放在光滑水平面上。一個 30 N 的水平力拉 A，B 在 A 後面被拖着，兩者的加速度為 2.0 m s$^{-2}$。求 B 的質量。',
    r'Block A (5.0 kg) and block B are connected by a light string on a smooth horizontal surface. A horizontal force of 30 N pulls A and B is towed behind A; their acceleration is 2.0 m s$^{-2}$. Find the mass of B.',
    r'隔離 A：$30-T=5.0\times2.0$ (1M)，$T=%s$ N (1A)；隔離 B：$m_B=\dfrac{%s}{2.0}=%s$ kg (1A)' % (sf(T, 2), sf(T, 2), sf(mB)),
    r'Isolate A: $30-T=5.0\times2.0$ (1M), $T=%s$ N (1A); isolate B: $m_B=\dfrac{%s}{2.0}=%s$ kg (1A)' % (sf(T, 2), sf(T, 2), sf(mB))))

# C-S8 中：拖繩最大張力
mt, rt, Tm = 800.0, 500.0, 2500.0
amax = (Tm - rt) / mt
Q.append(s(2, T_, 2, 3,
    r'一輛汽車以拖繩拖着一架 800 kg 的拖卡，拖卡所受的阻力為 500 N。拖繩的張力超過 2500 N 便會斷。求汽車的最大加速度。',
    r'A car tows a trailer of mass 800 kg with a tow rope. The resistive force on the trailer is 500 N. The rope breaks if its tension exceeds 2500 N. Find the maximum acceleration of the car.',
    r'隔離拖卡：$2500-500=800a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(amax), r'Isolate the trailer: $2500-500=800a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(amax)))

# C-S9 易：疊放
mb, mc2, F = 2.0, 6.0, 16.0
a = F / (mb + mc2)
fb = mb * a
Q.append(s(1, T_, 2, 3,
    r'一個 2.0 kg 的盒子放在一輛 6.0 kg 的小車上，小車放在光滑水平地面上。一個 16 N 的水平力拉小車，盒子與小車一起加速，沒有相對滑動。求小車施於盒子的摩擦力。',
    r'A 2.0 kg box rests on a 6.0 kg cart on a smooth horizontal floor. A horizontal force of 16 N pulls the cart and the box accelerates with the cart without slipping. Find the friction exerted by the cart on the box.',
    r'$a=\dfrac{16}{8.0}=%s$ m s$^{-2}$ (1M)；$f=2.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(fb)), r'$a=\dfrac{16}{8.0}=%s$ m s$^{-2}$ (1M); $f=2.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(fb))))

# C-S10 中：兩條繩的張力比
m1, m2, m3 = 2.0, 3.0, 5.0
ratio = m1 / (m1 + m2)
Q.append(s(2, T_, 2, 3,
    r'三個方塊 X（2.0 kg）、Y（3.0 kg）和 Z（5.0 kg）以兩條輕繩連接，放在光滑水平面上。一個水平力拉 Z，Y 和 X 依次在後面被拖着。求 X–Y 之間的繩的張力與 Y–Z 之間的繩的張力之比。',
    r'Three blocks X (2.0 kg), Y (3.0 kg) and Z (5.0 kg) are connected by two light strings on a smooth horizontal surface. A horizontal force pulls Z, with Y and then X towed behind. Find the ratio of the tension in the X–Y string to that in the Y–Z string.',
    r'X–Y 的繩拖動 X：$T_1=2.0a$；Y–Z 的繩拖動 X 和 Y：$T_2=5.0a$ (1M)；$T_1:T_2=2.0:5.0=%s$ (1A)' % sf(ratio, 2),
    r'The X–Y string tows X: $T_1=2.0a$; the Y–Z string tows X and Y: $T_2=5.0a$ (1M); $T_1:T_2=2.0:5.0=%s$ (1A)' % sf(ratio, 2)))

# C-S11 中：升降機向下加速，地板施於箱子的力
mbx, a = 50.0, 1.2
Rn = mbx * (g - a)
Q.append(s(2, T_, 2, 3,
    r'一個 50 kg 的箱子放在升降機的地板上。升降機以 1.2 m s$^{-2}$ 的加速度向下加速。求地板施於箱子的力。' + GZ,
    r'A 50 kg box rests on the floor of a lift. The lift accelerates downwards at 1.2 m s$^{-2}$. Find the force exerted by the floor on the box.' + GE,
    r'取向下為正：$50\times9.81-R=50\times1.2$ (1M)，$R=%s$ N (1A)' % sf(Rn), r'Taking downwards as positive: $50\times9.81-R=50\times1.2$ (1M), $R=%s$ N (1A)' % sf(Rn)))

# C-S12 難：兩者都有剎車
mcar, mtr, Bc, Bt = 1200.0, 400.0, 3000.0, 600.0
a = (Bc + Bt) / (mcar + mtr)
Fbar = mtr * a - Bt
Q.append(s(3, T_, 3, 4,
    r'一輛 1200 kg 的汽車以拖桿拖着一架 400 kg 的拖卡在水平路上行駛。剎車時，路面施於汽車的剎車力為 3000 N，施於拖卡的剎車力為 600 N，其他阻力可忽略。求剎車期間拖桿施於拖卡的力的大小和方向。',
    r'A car of mass 1200 kg tows a trailer of mass 400 kg with a tow bar along a level road. When braking, the braking force from the road on the car is 3000 N and on the trailer is 600 N. Other resistive forces are negligible. Find the magnitude and direction of the force exerted by the tow bar on the trailer during braking.',
    r'$a=\dfrac{3000+600}{1600}=%s$ m s$^{-2}$ (1M)；隔離拖卡：$600+F=400\times%s$ (1M)，$F=%s$ N，向後 (1A)' % (sf(a), sf(a), sf(Fbar)),
    r'$a=\dfrac{3000+600}{1600}=%s$ m s$^{-2}$ (1M); isolate the trailer: $600+F=400\times%s$ (1M), $F=%s$ N, backwards (1A)' % (sf(a), sf(a), sf(Fbar))))

# C-S13 難：推一排手推車
mt, n, F, r = 12.0, 4, 60.0, 3.0
a = (F - n * r) / (n * mt)
F12 = 3 * (mt * a + r)
Q.append(s(3, T_, 3, 4,
    r'一名職員以 60 N 的水平力推着一排 4 輛相同的購物手推車，每輛質量為 12 kg，每輛所受的阻力為 3.0 N。手推車在水平地面上一起加速。求第一輛（職員推着的一輛）施於第二輛的力。',
    r'A worker pushes a line of 4 identical shopping trolleys with a horizontal force of 60 N. Each trolley has a mass of 12 kg and experiences a resistive force of 3.0 N. The trolleys accelerate together on level ground. Find the force exerted by the first trolley (the one being pushed by the worker) on the second.',
    r'$a=\dfrac{60-4\times3.0}{4\times12}=%s$ m s$^{-2}$ (1M)；把後面 3 輛當作一個物體：$P-3\times3.0=3\times12\times%s$ (1M)，$P=%s$ N (1A)' % (sf(a), sf(a), sf(F12)),
    r'$a=\dfrac{60-4\times3.0}{4\times12}=%s$ m s$^{-2}$ (1M); treat the last 3 trolleys as one body: $P-3\times3.0=3\times12\times%s$ (1M), $P=%s$ N (1A)' % (sf(a), sf(a), sf(F12))))
# =====================================================================
# 滑輪 MC（17）
# =====================================================================
T_ = 'pulley'
SMZ = '（滑輪光滑而輕，繩輕而不可伸長）'
SME = ' (The pulley is smooth and light; the string is light and inextensible.)'

# P-MC1 易：桌面小車＋懸掛物，求 a
M, m = 1.8, 0.60
a = m * g / (M + m)
Q.append(mc(1, T_,
    r'一輛 1.8 kg 的小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.60 kg 的懸掛砝碼，如圖所示。把系統由靜止釋放，小車的加速度是多少？' + GZ,
    r'A 1.8 kg trolley on a smooth horizontal bench is connected by a light string passing over a smooth pulley at the edge of the bench to a hanging mass of 0.60 kg, as shown. The system is released from rest. What is the acceleration of the trolley?' + GE,
    A(a), [(A(g), '以為砝碼自由下墮', 'taking the hanging mass to fall freely'),
           (A(m * g / M), '只用了小車的質量', 'only the mass of the trolley used'),
           (A(M * g / (M + m)), '把兩個質量對調', 'the two masses interchanged')],
    r'整體：驅動系統的只有砝碼的重量，$a=\dfrac{mg}{M+m}=\dfrac{0.60\times9.81}{1.8+0.60}=%s$ m s$^{-2}$。' % sf(a),
    r'Whole system: only the weight of the hanging mass drives the system, $a=\dfrac{mg}{M+m}=\dfrac{0.60\times9.81}{1.8+0.60}=%s$ m s$^{-2}$.' % sf(a),
    fig=table_pulley(r'1.8 kg', r'0.60 kg')))

# P-MC2 易：桌面張力
M, m = 2.5, 0.50
a = m * g / (M + m)
T = M * a
Q.append(mc(1, T_,
    r'一個 2.5 kg 的方塊放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.50 kg 的懸掛物體。由靜止釋放後，繩的張力是多少？' + GZ,
    r'A 2.5 kg block on a smooth horizontal table is connected by a light string passing over a smooth pulley at the edge of the table to a hanging object of mass 0.50 kg. After release from rest, what is the tension in the string?' + GE,
    N(T), [(N(m * g), '以為張力等於懸掛物的重量', 'taking the tension equal to the weight of the hanging object'),
           (N(m * a), '用了懸掛物的質量乘 $a$，漏了它的重量', 'mass of the hanging object times $a$, weight omitted'),
           (N(M * g), '用了方塊的重量', 'weight of the block used')],
    r'$a=\dfrac{0.50\times9.81}{3.0}=%s$ m s$^{-2}$。隔離方塊：$T=2.5\times%s=%s$ N（小於 4.91 N，因為懸掛物在加速向下）。' % (sf(a), sf(a), sf(T)),
    r'$a=\dfrac{0.50\times9.81}{3.0}=%s$ m s$^{-2}$. Isolate the block: $T=2.5\times%s=%s$ N (less than 4.91 N because the hanging object accelerates downwards).' % (sf(a), sf(a), sf(T))))

# P-MC3 易：阿特伍德
m1, m2 = 0.70, 0.50
a = (m1 - m2) * g / (m1 + m2)
Q.append(mc(1, T_,
    r'0.70 kg 和 0.50 kg 的兩個物體以一條輕繩跨過一個固定的光滑輕滑輪懸掛。把系統由靜止釋放，物體的加速度是多少？' + GZ,
    r'Two objects of masses 0.70 kg and 0.50 kg hang from a light string passing over a fixed smooth light pulley. The system is released from rest. What is the acceleration of the objects?' + GE,
    A(a), [(A(g), '以為較重的物體自由下墮', 'taking the heavier object to fall freely'),
           (A((m1 - m2) * g / m1), '分母只用了較重物體的質量', 'only the heavier mass used in the denominator'),
           (A((m1 - m2) * g / m2), '分母只用了較輕物體的質量', 'only the lighter mass used in the denominator')],
    r'整體：淨力 $=(0.70-0.50)\times9.81$，$a=\dfrac{0.20\times9.81}{1.20}=%s$ m s$^{-2}$。' % sf(a),
    r'Whole system: net force $=(0.70-0.50)\times9.81$, $a=\dfrac{0.20\times9.81}{1.20}=%s$ m s$^{-2}$.' % sf(a),
    fig=atwood('0.70 kg', '0.50 kg', yL=-2.0, yR=-1.4)))

# P-MC4 易：判斷題
Q.append(mc(1, T_,
    r'兩個質量不同的物體以一條輕繩跨過一個固定的光滑輕滑輪懸掛，由靜止釋放後加速運動。以下哪些陳述是正確的？\par (1) 繩的張力小於較重物體的重量。\par (2) 滑輪兩邊的繩的張力相同。\par (3) 兩個物體的加速度等於 $g$。',
    r'Two objects of different masses hang from a light string passing over a fixed smooth light pulley and accelerate after release from rest. Which of the following statements are correct?\par (1) The tension in the string is less than the weight of the heavier object.\par (2) The tension is the same on both sides of the pulley.\par (3) The acceleration of the objects is $g$.',
    st('12'), [(st('1'), '漏了 (2)', 'missed (2)'),
               (st('2'), '漏了 (1)', 'missed (1)'),
               (st('123'), '誤以為加速度等於 $g$', 'wrongly taking the acceleration as $g$')],
    r'(1)：較重的物體向下加速，合力向下，所以 $T<$ 其重量。(2)：光滑輕滑輪不改變張力的大小。(3)：繩的張力向上拉兩個物體，加速度小於 $g$。',
    r'(1): the heavier object accelerates downwards, so the resultant force on it is downwards and $T<$ its weight. (2): a smooth light pulley does not change the size of the tension. (3): the tension pulls both objects upwards, so the acceleration is less than $g$.'))

# P-MC5 中：桌面有摩擦，求 a
M, m, f = 4.0, 1.5, 8.0
a = (m * g - f) / (M + m)
Q.append(mc(2, T_,
    r'一個 4.0 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 1.5 kg 的懸掛物體。方塊所受的摩擦力為 8.0 N。由靜止釋放後，方塊的加速度是多少？' + GZ,
    r'A 4.0 kg block on a rough horizontal table is connected by a light string passing over a smooth pulley at the edge of the table to a hanging object of mass 1.5 kg. The friction on the block is 8.0 N. After release from rest, what is the acceleration of the block?' + GE,
    A(a), [(A(m * g / (M + m)), '漏了摩擦力', 'friction omitted'),
           (A((m * g - f) / M), '分母只用了方塊的質量', 'only the mass of the block used in the denominator'),
           (A((m * g - f) / m), '分母只用了懸掛物的質量', 'only the hanging mass used in the denominator')],
    r'整體：$a=\dfrac{1.5\times9.81-8.0}{4.0+1.5}=%s$ m s$^{-2}$。' % sf(a),
    r'Whole system: $a=\dfrac{1.5\times9.81-8.0}{4.0+1.5}=%s$ m s$^{-2}$.' % sf(a),
    fig=table_pulley(r'4.0 kg', r'1.5 kg', rough=True)))

# P-MC6 中：最小懸掛質量
M, fmax = 5.0, 12.0
mmin = fmax / g
Q.append(mc(2, T_,
    r'一個 5.0 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個懸掛的砝碼盤。桌面施於方塊的摩擦力最大為 12 N。砝碼盤（連砝碼）的質量最少要大於多少，方塊才會開始移動？' + GZ,
    r'A 5.0 kg block on a rough horizontal table is connected by a light string passing over a smooth pulley at the edge of the table to a hanging scale pan. The maximum friction from the table on the block is 12 N. What is the minimum mass of the pan (with its masses) that must be exceeded for the block to start moving?' + GE,
    sf(mmin) + ' kg', [('12.0 kg', '把力的數值當作質量', 'the force value taken as a mass'),
                       (sf(fmax / M) + ' kg', '把摩擦力除以方塊質量', 'friction divided by the mass of the block'),
                       (sf(fmax / (M * g)) + ' kg', '多除了方塊的質量', 'divided by the mass of the block as well')],
    r'方塊剛要移動時，張力等於最大摩擦力，而盤仍然靜止，所以 $mg=12$ N，$m=\dfrac{12}{9.81}=%s$ kg。' % sf(mmin),
    r'Just before the block moves, the tension equals the maximum friction while the pan is still at rest, so $mg=12$ N and $m=\dfrac{12}{9.81}=%s$ kg.' % sf(mmin)))

# P-MC7 難：滑輪軸所受的力
m1, m2 = 2.0, 3.0
a = (m2 - m1) * g / (m1 + m2)
T = m1 * (g + a)
Q.append(mc(3, T_,
    r'2.0 kg 和 3.0 kg 的兩個物體以一條輕繩跨過一個光滑輕滑輪懸掛，滑輪以一條豎直的繩掛在天花板下。兩個物體在運動期間，天花板那條繩的張力是多少？' + GZ,
    r'Two objects of masses 2.0 kg and 3.0 kg hang from a light string over a smooth light pulley, which is suspended from the ceiling by a vertical cord. While the objects are moving, what is the tension in the cord holding the pulley?' + GE,
    N(2 * T), [(N((m1 + m2) * g), '以為等於兩個物體的總重量', 'taking it as the total weight of the objects'),
               (N(T), '只計滑輪一邊的張力', 'only one side of the string counted'),
               (N((m2 - m1) * g), '用了兩個重量之差', 'difference of the two weights used')],
    r'$a=\dfrac{1.0\times9.81}{5.0}=%s$ m s$^{-2}$，$T=2.0\times(9.81+%s)=%s$ N。滑輪受兩段繩向下拉，天花板的繩張力 $=2T=%s$ N，小於總重量 49.1 N，因為兩個物體在加速（較重的加速向下），並非處於平衡。' % (sf(a), sf(a), sf(T), sf(2 * T)),
    r'$a=\dfrac{1.0\times9.81}{5.0}=%s$ m s$^{-2}$, $T=2.0\times(9.81+%s)=%s$ N. Both sections of string pull the pulley down, so the cord tension $=2T=%s$ N, less than the total weight 49.1 N because the objects are accelerating (the heavier one downwards) and are not in equilibrium.' % (sf(a), sf(a), sf(T), sf(2 * T))))

# P-MC8 難：由加速度求未知質量
m1, a = 0.40, 2.0
M = m1 * (g + a) / (g - a)
Q.append(mc(3, T_,
    r'一個 0.40 kg 的物體和一個未知質量的物體 X 以一條輕繩跨過一個固定的光滑輕滑輪懸掛。由靜止釋放後，X 以 2.0 m s$^{-2}$ 的加速度向下加速。X 的質量是多少？' + GZ,
    r'An object of mass 0.40 kg and an object X of unknown mass hang from a light string passing over a fixed smooth light pulley. After release from rest, X accelerates downwards at 2.0 m s$^{-2}$. What is the mass of X?' + GE,
    sf(M) + ' kg', [(sf(m1 * (g - a) / (g + a)) + ' kg', '把加速度方向弄反', 'direction of the acceleration reversed'),
                    (sf(m1 * g / (g - a)) + ' kg', '求張力時漏了 0.40 kg 物體的加速度', 'acceleration of the 0.40 kg object omitted when finding the tension'),
                    (sf(m1 + m1 * a / g) + ' kg', '把 $a/g$ 當作質量的增加比例', '$a/g$ taken as the fractional increase in mass')],
    r'隔離 0.40 kg 物體：$T=0.40\times(9.81+2.0)=%s$ N。隔離 X：$M\times9.81-%s=M\times2.0$，$M=%s$ kg。' % (sf(m1 * (g + a)), sf(m1 * (g + a)), sf(M)),
    r'Isolate the 0.40 kg object: $T=0.40\times(9.81+2.0)=%s$ N. Isolate X: $M\times9.81-%s=M\times2.0$, $M=%s$ kg.' % (sf(m1 * (g + a)), sf(m1 * (g + a)), sf(M))))

# P-MC9 中：兩邊懸掛
mP, mQ, mR = 0.80, 1.5, 2.0
a = (mR - mP) * g / (mP + mQ + mR)
Q.append(mc(2, T_,
    r'方塊 Q（1.5 kg）放在光滑水平桌面上，兩邊各以輕繩跨過光滑滑輪連接懸掛着的物體 P（0.80 kg）和 R（2.0 kg），如圖所示。由靜止釋放後，Q 的加速度是多少？' + GZ,
    r'Block Q (1.5 kg) on a smooth horizontal table is connected on each side by a light string over a smooth pulley to hanging objects P (0.80 kg) and R (2.0 kg), as shown. After release from rest, what is the acceleration of Q?' + GE,
    A(a), [(A((mR + mP) * g / (mP + mQ + mR)), '把兩個重量相加', 'the two weights added'),
           (A((mR - mP) * g / mQ), '分母只用了 Q 的質量', 'only the mass of Q used in the denominator'),
           (A((mR - mP) * g / (mP + mR)), '漏了 Q 的質量', 'mass of Q omitted')],
    r'整體：淨力 $=(2.0-0.80)\times9.81$，總質量 $=4.3$ kg，$a=%s$ m s$^{-2}$。' % sf(a),
    r'Whole system: net force $=(2.0-0.80)\times9.81$, total mass $=4.3$ kg, $a=%s$ m s$^{-2}$.' % sf(a),
    fig=twoside(r'P\\0.80 kg', r'Q\\1.5 kg', r'R\\2.0 kg')))

# P-MC10 中：桌面兩輛小車＋懸掛物
mA, mB, m = 0.40, 0.60, 0.50
a = m * g / (mA + mB + m)
TAB = mA * a
Q.append(mc(2, T_,
    r'小車 A（0.40 kg）和小車 B（0.60 kg）以一條輕繩連接，放在光滑水平桌面上。B 再以另一條輕繩跨過桌邊的光滑滑輪連接一個 0.50 kg 的懸掛物體，如圖所示。由靜止釋放後，A 與 B 之間的繩的張力是多少？' + GZ,
    r'Trolley A (0.40 kg) and trolley B (0.60 kg) are connected by a light string on a smooth horizontal bench. B is connected by another light string over a smooth pulley at the edge of the bench to a hanging object of mass 0.50 kg, as shown. After release from rest, what is the tension in the string between A and B?' + GE,
    N(TAB), [(N(m * g), '以為張力等於懸掛物的重量', 'taking the tension equal to the weight of the hanging object'),
             (N(mB * a), '用了 B 的質量', 'mass of B used'),
             (N((mA + mB) * a), '求了跨過滑輪那條繩的張力', 'tension in the string over the pulley found instead')],
    r'整體：$a=\dfrac{0.50\times9.81}{0.40+0.60+0.50}=%s$ m s$^{-2}$。隔離 A：$T=0.40\times%s=%s$ N。' % (sf(a), sf(a), sf(TAB)),
    r'Whole system: $a=\dfrac{0.50\times9.81}{0.40+0.60+0.50}=%s$ m s$^{-2}$. Isolate A: $T=0.40\times%s=%s$ N.' % (sf(a), sf(a), sf(TAB)),
    fig=table_pulley(r'B\\0.60 kg', r'0.50 kg', cart2=r'A\\0.40 kg')))

# P-MC11 中：懸掛物着地時的速率
M, m, h = 1.0, 0.25, 0.50
a = m * g / (M + m)
v = math.sqrt(2 * a * h)
Q.append(mc(2, T_,
    r'一個 1.0 kg 的方塊放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.25 kg 的懸掛物體。懸掛物體底部離地面 0.50 m，如圖所示。把系統由靜止釋放，懸掛物體着地時的速率是多少？' + GZ,
    r'A 1.0 kg block on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging object of mass 0.25 kg. The bottom of the hanging object is 0.50 m above the floor, as shown. The system is released from rest. What is the speed of the hanging object when it reaches the floor?' + GE,
    sf(v) + r' m s$^{-1}$', [(sf(math.sqrt(2 * g * h)) + r' m s$^{-1}$', '以為懸掛物自由下墮', 'taking the hanging object to fall freely'),
                             (sf(math.sqrt(a * h)) + r' m s$^{-1}$', '漏了 $v^2=2as$ 中的 2', 'factor 2 in $v^2=2as$ omitted'),
                             (sf(2 * a * h) + r' m s$^{-1}$', '算了 $v^2$ 而沒有開方', '$v^2$ found without taking the square root')],
    r'$a=\dfrac{0.25\times9.81}{1.25}=%s$ m s$^{-2}$；$v^2=2as=2\times%s\times0.50$，$v=%s$ m s$^{-1}$。' % (sf(a), sf(a), sf(v)),
    r'$a=\dfrac{0.25\times9.81}{1.25}=%s$ m s$^{-2}$; $v^2=2as=2\times%s\times0.50$, $v=%s$ m s$^{-1}$.' % (sf(a), sf(a), sf(v)),
    fig=table_pulley(r'1.0 kg', r'0.25 kg', h='0.50 m')))

# P-MC12 易：懸掛物着地後方塊的運動
Q.append(mc(1, T_,
    r'一個方塊放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個懸掛物體。系統由靜止釋放，一段時間後懸掛物體着地並停下，方塊仍在桌面上。其後方塊怎樣運動？',
    r'A block on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging object. The system is released from rest; after some time the hanging object hits the floor and stops, while the block is still on the table. How does the block move afterwards?',
    ('以勻速繼續前進', 'It continues at constant velocity.'),
    [(('減速直至停下', 'It slows down and stops.'), '以為要有力才能保持運動', 'thinking a force is needed to keep it moving'),
     (('立即停下', 'It stops at once.'), '以為繩鬆了方塊便停下', 'thinking the block stops when the string goes slack'),
     (('繼續加速', 'It keeps accelerating.'), '以為加速度會保持', 'thinking the acceleration continues')],
    r'懸掛物着地後繩變鬆，張力為零。桌面光滑，方塊在水平方向不受力，由牛頓第一定律，它以着地時的速度勻速前進。',
    r'Once the hanging object lands, the string goes slack and the tension is zero. The table is smooth, so there is no horizontal force on the block; by Newton’s first law it continues at the speed it had at that moment.'))

# P-MC13 難：兩個質量都加倍
Q.append(mc(3, T_,
    r'一個方塊放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個懸掛物體。若方塊和懸掛物體的質量都加倍，以下哪些陳述是正確的？\par (1) 加速度不變。\par (2) 繩的張力不變。\par (3) 懸掛物體由靜止下降同一高度所需的時間不變。',
    r'A block on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging object. If the masses of the block and of the hanging object are both doubled, which of the following statements are correct?\par (1) The acceleration is unchanged.\par (2) The tension in the string is unchanged.\par (3) The time for the hanging object to fall through the same height from rest is unchanged.',
    st('13'), [(st('1'), '漏了 (3)：$a$ 不變則時間不變', 'missed (3): same $a$ gives the same time'),
               (st('12'), '漏選 (3)，又誤以為張力不變', 'missing (3) and wrongly taking the tension as unchanged'),
               (st('123'), '誤以為 (2) 也對：$T=Ma$，$M$ 加倍則張力加倍', 'wrongly accepting (2): $T=Ma$, so doubling $M$ doubles the tension')],
    r'$a=\dfrac{mg}{M+m}$，分子分母都加倍，$a$ 不變，(1) 對；由 $s=\frac12at^2$，時間不變，(3) 對。$T=Ma$，$M$ 加倍而 $a$ 不變，張力加倍，(2) 錯。',
    r'$a=\dfrac{mg}{M+m}$: numerator and denominator both double, so $a$ is unchanged, (1) correct; by $s=\frac12at^2$ the time is unchanged, (3) correct. $T=Ma$ with $M$ doubled and $a$ unchanged, so the tension doubles: (2) wrong.'))

# P-MC14 中：工人經滑輪放下沙包
m, T = 30.0, 260.0
a = g - T / m
Q.append(mc(2, T_,
    r'一名工人站在地上，用一條跨過固定光滑滑輪的繩放下一個 30 kg 的沙包。他以 260 N 的力拉着繩，沙包向下加速。沙包的加速度是多少？' + GZ,
    r'A worker standing on the ground lowers a 30 kg sandbag with a rope passing over a fixed smooth pulley. He holds the rope with a force of 260 N and the sandbag accelerates downwards. What is the acceleration of the sandbag?' + GE,
    A(a), [(A(T / m), '漏了沙包的重量', 'weight of the sandbag omitted'),
           (A(g + T / m), '把張力方向弄錯', 'direction of the tension wrong'),
           (A(g), '忽略了繩的拉力', 'pull of the rope ignored')],
    r'隔離沙包（取向下為正）：$30\times9.81-260=30a$，$a=%s$ m s$^{-2}$。' % sf(a),
    r'Isolate the sandbag (downwards positive): $30\times9.81-260=30a$, $a=%s$ m s$^{-2}$.' % sf(a)))

# P-MC15 難：騎碼施於物體的力
mm, mr = 0.40, 0.10
a = mr * g / (2 * mm + mr)
Nr = mr * (g - a)
Q.append(mc(3, T_,
    r'兩個 0.40 kg 的物體以一條輕繩跨過一個固定的光滑輕滑輪懸掛。把一個 0.10 kg 的小騎碼放在左邊物體的頂上，如圖所示，然後由靜止釋放。下降期間，左邊物體施於騎碼的力是多少？' + GZ,
    r'Two objects of mass 0.40 kg each hang from a light string over a fixed smooth light pulley. A small rider of mass 0.10 kg is placed on top of the left-hand object, as shown, and the system is released from rest. While it descends, what is the force exerted by the left-hand object on the rider?' + GE,
    N(Nr), [(N(mr * g), '以為等於騎碼的重量', 'taking it as the weight of the rider'),
             (N(mr * a), '漏了騎碼的重量，只算 $ma$', 'only $ma$ used, weight omitted'),
             (N(mr * (g + a)), '把加速度方向弄錯', 'direction of the acceleration wrong')],
    r'整體：$a=\dfrac{0.10\times9.81}{0.90}=%s$ m s$^{-2}$。隔離騎碼（向下為正）：$0.10\times9.81-R=0.10\times%s$，$R=%s$ N。' % (sf(a), sf(a), sf(Nr)),
    r'Whole system: $a=\dfrac{0.10\times9.81}{0.90}=%s$ m s$^{-2}$. Isolate the rider (downwards positive): $0.10\times9.81-R=0.10\times%s$, $R=%s$ N.' % (sf(a), sf(a), sf(Nr)),
    **figs(lambda L: atwood('0.40 kg', '0.40 kg', yL=-1.8, yR=-1.8, rider=('L', '0.10 kg')))))

# P-MC16 易：勻速時的摩擦力
m = 0.30
f = m * g
Q.append(mc(1, T_,
    r'一個方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.30 kg 的懸掛砝碼。輕推方塊後，方塊以勻速移動。桌面施於方塊的摩擦力是多少？' + GZ,
    r'A block on a rough horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging mass of 0.30 kg. After a gentle push, the block moves at constant velocity. What is the friction exerted by the table on the block?' + GE,
    N(f), [('0.300 N', '把質量當作力', 'mass used as force'),
           ('0 N', '以為勻速運動時沒有摩擦力', 'thinking there is no friction at constant velocity'),
           (N(f / 2), '以為砝碼的重量由繩和方塊平分', 'thinking the weight is shared between the string and the block')],
    r'勻速時兩個物體的合力均為零：$T=mg=0.30\times9.81$，$f=T=%s$ N。' % sf(f),
    r'At constant velocity the resultant force on each object is zero: $T=mg=0.30\times9.81$ and $f=T=%s$ N.' % sf(f)))

# P-MC17 中：較重物體的隔離體圖
Q.append(mc(2, T_,
    r'兩個質量不同的物體以一條輕繩跨過一個固定的光滑輕滑輪懸掛，由靜止釋放。以下哪一幅是較重物體下降時的隔離體圖？（$T$：繩的張力；$W$：重量；箭咀長度表示力的大小）',
    r'Two objects of different masses hang from a light string over a fixed smooth light pulley and are released from rest. Which of the following is the free-body diagram of the heavier object as it descends? ($T$: tension; $W$: weight; arrow lengths show the sizes of the forces)',
    None, [(None, '$T=W$ 表示合力為零，物體不會加速', '$T=W$ means zero resultant force, so no acceleration'),
           (None, '$T>W$ 時物體會向上加速', 'with $T>W$ the object would accelerate upwards'),
           (None, '漏了繩的張力', 'tension omitted')],
    r'較重的物體向下加速，合力向下，所以向上的張力 $T$ 小於向下的重量 $W$。',
    r'The heavier object accelerates downwards, so the resultant force is downwards: the upward tension $T$ is smaller than the downward weight $W$.',
    panels=(fbd(0, 0, '', [('U', 0.55, '$T$'), ('D', 1.0, '$W$')], w=0.6, h=0.6),
            [fbd(0, 0, '', [('U', 0.8, '$T$'), ('D', 0.8, '$W$')], w=0.6, h=0.6),
             fbd(0, 0, '', [('U', 1.0, '$T$'), ('D', 0.55, '$W$')], w=0.6, h=0.6),
             fbd(0, 0, '', [('D', 1.0, '$W$')], w=0.6, h=0.6)])))

# =====================================================================
# 滑輪 SQ（10）
# =====================================================================
# P-SQ1 易
M, m = 2.0, 0.50
a = m * g / (M + m)
T = M * a
Q.append(sq(1, T_,
    r'方塊 X（2.0 kg）放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接懸掛着的方塊 Y（0.50 kg），如圖所示。系統由靜止釋放。' + GZ,
    r'Block X (2.0 kg) on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging block Y (0.50 kg), as shown. The system is released from rest.' + GE,
    [P(2, 4, r'分別畫出 X 和 Y 的隔離體圖。', r'Draw the free-body diagrams of X and of Y.',
       r'X：向右的張力 $T$、向上的正向反作用力 $R$ 和向下的重量 (1)；Y：向上的張力 $T$ 和向下的重量 (1)。', r'X: tension $T$ towards the pulley, normal reaction $R$ upwards and weight downwards (1); Y: tension $T$ upwards and weight downwards (1).', '1+1'),
     P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$a=\dfrac{0.50\times9.81}{2.0+0.50}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{0.50\times9.81}{2.0+0.50}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(1, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'隔離 X：$T=2.0\times%s=%s$ N (1A)' % (sf(a), sf(T)), r'Isolate X: $T=2.0\times%s=%s$ N (1A)' % (sf(a), sf(T)), '1A')],
    fig=table_pulley(r'X\\2.0 kg', r'Y\\0.50 kg')))

# P-SQ2 中：阿特伍德，求着地時間
m1, m2, h = 1.2, 0.80, 1.0
a = (m1 - m2) * g / (m1 + m2)
T = m2 * (g + a)
t = math.sqrt(2 * h / a)
Q.append(sq(2, T_,
    r'物體 A（0.80 kg）和物體 B（1.2 kg）以一條輕繩跨過一個固定的光滑輕滑輪懸掛。B 的底部離地面 1.0 m，如圖所示。把系統由靜止釋放。' + GZ,
    r'Object A (0.80 kg) and object B (1.2 kg) hang from a light string over a fixed smooth light pulley. The bottom of B is 1.0 m above the floor, as shown. The system is released from rest.' + GE,
    [P(2, 2, r'求 B 的加速度。', r'Find the acceleration of B.',
       r'$a=\dfrac{(1.2-0.80)\times9.81}{2.0}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{(1.2-0.80)\times9.81}{2.0}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'隔離 A：$T-0.80\times9.81=0.80\times%s$ (1M)，$T=%s$ N (1A)' % (sf(a), sf(T)), r'Isolate A: $T-0.80\times9.81=0.80\times%s$ (1M), $T=%s$ N (1A)' % (sf(a), sf(T)), '1M+1A'),
     P(2, 2, r'求 B 着地所需的時間。', r'Find the time taken for B to reach the floor.',
       r'$1.0=\frac12\times%s\times t^2$ (1M)，$t=%s$ s (1A)' % (sf(a), sf(t)), r'$1.0=\frac12\times%s\times t^2$ (1M), $t=%s$ s (1A)' % (sf(a), sf(t)), '1M+1A')],
    fig=atwood(r'A\\0.80 kg', r'B\\1.2 kg', yL=-1.4, yR=-2.0, h='1.0 m')))

# P-SQ3 難：實驗數據求摩擦力
Mc, fr = 0.90, 0.40
ms = [0.10, 0.15, 0.20, 0.25]
acc = [(mm_ * g - fr) / (Mc + mm_) for mm_ in ms]
fr_calc = 0.20 * g - (Mc + 0.20) * float(sf(acc[2]))
a30 = (0.30 * g - fr) / (Mc + 0.30)
Q.append(sq(3, T_,
    r'一名學生把一輛 0.90 kg 的小車放在水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個懸掛的砝碼（質量 $m$）。小車在運動期間受一個不變的摩擦力。他改變 $m$，量度小車的加速度 $a$，結果如下表所示。' + GZ,
    r'A student places a 0.90 kg trolley on a horizontal bench and connects it by a light string over a smooth pulley at the edge of the bench to a hanging mass $m$. The trolley experiences a constant friction while moving. He varies $m$ and measures the acceleration $a$ of the trolley. The results are shown in the table.' + GE,
    [P(2, 3, r'利用 $m=0.20$ kg 的數據，求小車所受的摩擦力。', r'Using the data for $m=0.20$ kg, find the friction acting on the trolley.',
       r'整體：$0.20\times9.81-f=(0.90+0.20)\times%s$ (1M)，$f=%s$ N (1A)' % (sf(acc[2]), sf(fr_calc, 2)), r'Whole system: $0.20\times9.81-f=(0.90+0.20)\times%s$ (1M), $f=%s$ N (1A)' % (sf(acc[2]), sf(fr_calc, 2)), '1M+1A'),
     P(2, 3, r'預測 $m=0.30$ kg 時小車的加速度。', r'Predict the acceleration of the trolley when $m=0.30$ kg.',
       r'$a=\dfrac{0.30\times9.81-%s}{0.90+0.30}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (sf(fr, 2), sf(a30)), r'$a=\dfrac{0.30\times9.81-%s}{0.90+0.30}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (sf(fr, 2), sf(a30)), '1M+1A'),
     P(2, 3, r'由表可見，$m$ 由 0.10 kg 增至 0.20 kg（加倍）時，$a$ 增加超過一倍。試解釋。', r'The table shows that when $m$ is doubled from 0.10 kg to 0.20 kg, $a$ more than doubles. Explain.',
       r'淨力 $mg-f$ 中摩擦力 $f$ 不變，$m$ 加倍時淨力增加超過一倍 (1)；總質量只略為增加（1.00 kg 至 1.10 kg），所以 $a$ 增加超過一倍 (1)。', r'In the net force $mg-f$ the friction $f$ is constant, so doubling $m$ more than doubles the net force (1); the total mass increases only slightly (1.00 kg to 1.10 kg), so $a$ more than doubles (1).', '1+1')],
    fig=table([(r'$m$ / kg', [sf(x, 2) for x in ms]), (r'$a$ / m s$^{-2}$', [sf(x) for x in acc])])))

# P-SQ4 中：兩邊懸掛，桌面有摩擦
mP, mQ, mR, fQ = 1.0, 3.0, 2.5, 4.0
a = ((mR - mP) * g - fQ) / (mP + mQ + mR)
TR = mR * (g - a)
TP = mP * (g + a)
Q.append(sq(2, T_,
    r'方塊 Q（3.0 kg）放在粗糙水平桌面上，兩邊各以輕繩跨過光滑滑輪連接懸掛着的物體 P（1.0 kg）和 R（2.5 kg），如圖所示。Q 移動時所受的摩擦力為 4.0 N。系統由靜止釋放。' + GZ,
    r'Block Q (3.0 kg) on a rough horizontal table is connected on each side by a light string over a smooth pulley to hanging objects P (1.0 kg) and R (2.5 kg), as shown. The friction on Q when it moves is 4.0 N. The system is released from rest.' + GE,
    [P(2, 2, r'求 Q 的加速度。', r'Find the acceleration of Q.',
       r'整體：$a=\dfrac{(2.5-1.0)\times9.81-4.0}{1.0+3.0+2.5}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'Whole system: $a=\dfrac{(2.5-1.0)\times9.81-4.0}{1.0+3.0+2.5}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求連接 R 的繩的張力。', r'Find the tension in the string attached to R.',
       r'隔離 R：$2.5\times9.81-T_R=2.5\times%s$ (1M)，$T_R=%s$ N (1A)' % (sf(a), sf(TR)), r'Isolate R: $2.5\times9.81-T_R=2.5\times%s$ (1M), $T_R=%s$ N (1A)' % (sf(a), sf(TR)), '1M+1A'),
     P(1, 2, r'求連接 P 的繩的張力。', r'Find the tension in the string attached to P.',
       r'$T_P=1.0\times(9.81+%s)=%s$ N (1A)' % (sf(a), sf(TP)), r'$T_P=1.0\times(9.81+%s)=%s$ N (1A)' % (sf(a), sf(TP)), '1A')],
    fig=twoside(r'P\\1.0 kg', r'Q\\3.0 kg', r'R\\2.5 kg', rough=True)))

# P-SQ5 難：懸掛物着地後方塊在粗糙桌面滑行
M, m, f, h = 2.0, 1.0, 3.0, 0.60
a1 = (m * g - f) / (M + m)
v = math.sqrt(2 * a1 * h)
d2 = f / M
s2 = v ** 2 / (2 * d2)
Q.append(sq(3, T_,
    r'一個 2.0 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 1.0 kg 的懸掛物體。懸掛物體的底部離地面 0.60 m。方塊所受的摩擦力為 3.0 N。系統由靜止釋放，懸掛物體着地後不反彈。方塊一直留在桌面上。' + GZ,
    r'A 2.0 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging object of mass 1.0 kg. The bottom of the hanging object is 0.60 m above the floor. The friction on the block is 3.0 N. The system is released from rest and the hanging object does not rebound on landing. The block stays on the table throughout.' + GE,
    [P(2, 2, r'求懸掛物體着地前方塊的加速度。', r'Find the acceleration of the block before the hanging object lands.',
       r'$a=\dfrac{1.0\times9.81-3.0}{2.0+1.0}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a1), r'$a=\dfrac{1.0\times9.81-3.0}{2.0+1.0}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a1), '1M+1A'),
     P(2, 2, r'求懸掛物體着地時方塊的速率。', r'Find the speed of the block when the hanging object lands.',
       r'$v^2=2\times%s\times0.60$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % (sf(a1), sf(v)), r'$v^2=2\times%s\times0.60$ (1M), $v=%s$ m s$^{-1}$ (1A)' % (sf(a1), sf(v)), '1M+1A'),
     P(3, 3, r'求懸掛物體着地後方塊再滑行的距離。', r'Find the further distance the block slides after the hanging object lands.',
       r'繩鬆弛，方塊只受摩擦力：減速度 $=\dfrac{3.0}{2.0}=%s$ m s$^{-2}$ (1M)；$0=%s^2-2\times%s\times s$ (1M)，$s=%s$ m (1A)' % (sf(d2), sf(v), sf(d2), sf(s2)), r'The string goes slack and only friction acts: deceleration $=\dfrac{3.0}{2.0}=%s$ m s$^{-2}$ (1M); $0=%s^2-2\times%s\times s$ (1M), $s=%s$ m (1A)' % (sf(d2), sf(v), sf(d2), sf(s2)), '1M+1M+1A')],
    fig=table_pulley(r'2.0 kg', r'1.0 kg', h='0.60 m', rough=True)))

# P-SQ6 中：升降機平衡錘
mL, mC = 800.0, 950.0
a = (mC - mL) * g / (mL + mC)
T = mL * (g + a)
Q.append(sq(2, T_,
    r'升降機的機廂 L（800 kg）和平衡錘 C（950 kg）以一條鋼纜跨過機房內的滑輪連接，如圖所示。假設摩擦力可忽略，鋼纜很輕。某次維修時，摩打與滑輪分開，系統由靜止釋放。' + GZ,
    r'The car L (800 kg) of a lift and its counterweight C (950 kg) are connected by a cable passing over a pulley in the machine room, as shown. Assume friction is negligible and the cable is light. During maintenance the motor is disconnected from the pulley and the system is released from rest.' + GE,
    [P(2, 2, r'求機廂的加速度，並指出其方向。', r'Find the acceleration of the car and state its direction.',
       r'$a=\dfrac{(950-800)\times9.81}{800+950}$ (1M) $=%s$ m s$^{-2}$，向上 (1A)' % sf(a), r'$a=\dfrac{(950-800)\times9.81}{800+950}$ (1M) $=%s$ m s$^{-2}$, upwards (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求鋼纜的張力。', r'Find the tension in the cable.',
       r'隔離機廂：$T-800\times9.81=800\times%s$ (1M)，$T=%s$ N (1A)' % (sf(a), sci(T).strip('$')), r'Isolate the car: $T-800\times9.81=800\times%s$ (1M), $T=%s$ N (1A)' % (sf(a), sci(T).strip('$')), '1M+1A'),
     P(1, 2, r'解釋升降機為何要裝平衡錘。', r'Explain why a lift is fitted with a counterweight.',
       r'平衡錘的重量抵消了機廂大部分的重量，摩打只需提供兩者重量之差及加速所需的力，所需的力小得多 (1)。', r'The weight of the counterweight balances most of the weight of the car, so the motor only needs to supply the difference plus the force for acceleration, a much smaller force (1).', '1')],
    fig=atwood('L', 'C', yL=-1.6, yR=-2.4)))

# P-SQ7 中：找未知質量（實驗）
m1, h, t = 0.50, 0.80, 0.95
a = 2 * h / t ** 2
M = m1 * (g + a) / (g - a)
Q.append(sq(2, T_,
    r'一名學生想找出物體 X 的質量。她把 X 和一個 0.50 kg 的砝碼以一條輕繩跨過一個固定的滑輪懸掛，X 由靜止下降 0.80 m 所需的時間為 0.95 s。' + GZ,
    r'A student wants to find the mass of object X. She hangs X and a 0.50 kg mass from a light string over a fixed pulley. X falls 0.80 m from rest in 0.95 s.' + GE,
    [P(2, 2, r'求 X 的加速度。', r'Find the acceleration of X.',
       r'$0.80=\frac12a(0.95)^2$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.80=\frac12a(0.95)^2$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 3, r'假設滑輪光滑而輕，求 X 的質量。', r'Assuming the pulley is smooth and light, find the mass of X.',
       r'$T=0.50\times(9.81+%s)$；$M\times9.81-T=M\times%s$ (1M)，$M=%s$ kg (1A)' % (sf(a), sf(a), sf(M)), r'$T=0.50\times(9.81+%s)$; $M\times9.81-T=M\times%s$ (1M), $M=%s$ kg (1A)' % (sf(a), sf(a), sf(M)), '1M+1A'),
     P(1, 2, r'若滑輪實際上有摩擦，所求得的 X 的質量會偏大還是偏小？', r'If the pulley actually has friction, will the mass of X found be too large or too small?',
       r'偏小：摩擦令量得的加速度偏小，用無摩擦公式計算便低估 X 的質量 (1)。', r'Too small: friction makes the measured acceleration smaller, so the frictionless formula underestimates the mass of X (1).', '1')]))

# P-SQ8 易：相等質量加騎碼
mm, mr = 0.30, 0.050
a = mr * g / (2 * mm + mr)
T = mm * (g + a)
Q.append(sq(1, T_,
    r'兩個 0.30 kg 的物體以一條輕繩跨過一個固定的光滑輕滑輪懸掛。' + GZ,
    r'Two objects of mass 0.30 kg each hang from a light string over a fixed smooth light pulley.' + GE,
    [P(1, 2, r'兩物體靜止。解釋為何它們保持靜止。', r'The objects are at rest. Explain why they stay at rest.',
       r'兩邊的重量相等，每個物體所受的張力等於其重量，合力為零 (1)。', r'The weights on the two sides are equal; the tension on each object equals its weight, so the resultant force is zero (1).', '1'),
     P(2, 2, r'把一個 0.050 kg 的騎碼放在其中一個物體上。求系統的加速度。', r'A rider of mass 0.050 kg is placed on one of the objects. Find the acceleration of the system.',
       r'$a=\dfrac{0.050\times9.81}{0.30+0.30+0.050}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{0.050\times9.81}{0.30+0.30+0.050}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求這時繩的張力。', r'Find the tension in the string now.',
       r'隔離上升的物體：$T=0.30\times(9.81+%s)$ (1M) $=%s$ N (1A)' % (sf(a), sf(T)), r'Isolate the rising object: $T=0.30\times(9.81+%s)$ (1M) $=%s$ N (1A)' % (sf(a), sf(T)), '1M+1A')]))

# P-SQ9 難：繩施於滑輪的力
M, m = 3.0, 1.0
a = m * g / (M + m)
T = M * a
Fp = math.sqrt(2) * T
Q.append(sq(3, T_,
    r'一個 3.0 kg 的方塊放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 1.0 kg 的懸掛物體，如圖所示。系統由靜止釋放。' + GZ,
    r'A 3.0 kg block on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging object of mass 1.0 kg, as shown. The system is released from rest.' + GE,
    [P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'$a=\dfrac{1.0\times9.81}{4.0}=%s$ m s$^{-2}$ (1M)；$T=3.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(T)), r'$a=\dfrac{1.0\times9.81}{4.0}=%s$ m s$^{-2}$ (1M); $T=3.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(T)), '1M+1A'),
     P(3, 3, r'滑輪受到兩段繩的拉力：一段水平指向方塊，一段豎直向下。求繩施於滑輪的合力的大小和方向。', r'The pulley is pulled by the two sections of string: one horizontal towards the block and one vertically downwards. Find the magnitude and direction of the resultant force exerted by the string on the pulley.',
       r'兩個大小為 $T$ 的力互相垂直 (1M)；合力 $=\sqrt{2}\,T=%s$ N (1A)；方向為指向方塊一方、在水平下方 $45^\circ$ (1A)。' % sf(Fp), r'Two perpendicular forces each of size $T$ (1M); resultant $=\sqrt{2}\,T=%s$ N (1A), directed towards the block side at $45^\circ$ below the horizontal (1A).' % sf(Fp), '1M+1A+1A'),
     P(1, 2, r'解釋為何繩的張力小於懸掛物體的重量。', r'Explain why the tension is less than the weight of the hanging object.',
       r'懸掛物體向下加速，所受的合力向下，所以向上的張力小於其重量 (1)。', r'The hanging object accelerates downwards, so the resultant force on it is downwards and the upward tension is less than its weight (1).', '1')],
    fig=table_pulley(r'3.0 kg', r'1.0 kg')))

# P-SQ10 易：勻速後再加砝碼
M, m, dm = 2.0, 0.40, 0.20
f = m * g
a = ((m + dm) * g - f) / (M + m + dm)
Q.append(sq(1, T_,
    r'一個 2.0 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.40 kg 的懸掛砝碼盤。輕推方塊後，方塊以勻速移動。' + GZ,
    r'A 2.0 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging scale pan of mass 0.40 kg. After a gentle push, the block moves at constant velocity.' + GE,
    [P(2, 2, r'求桌面施於方塊的摩擦力。', r'Find the friction exerted by the table on the block.',
       r'勻速，合力為零：$f=T=0.40\times9.81$ (1M) $=%s$ N (1A)' % sf(f), r'Constant velocity, zero resultant force: $f=T=0.40\times9.81$ (1M) $=%s$ N (1A)' % sf(f), '1M+1A'),
     P(2, 2, r'在盤上再加一個 0.20 kg 的砝碼，摩擦力不變。求方塊的加速度。', r'A further 0.20 kg mass is added to the pan; the friction is unchanged. Find the acceleration of the block.',
       r'$a=\dfrac{0.60\times9.81-%s}{2.0+0.60}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (sf(f), sf(a)), r'$a=\dfrac{0.60\times9.81-%s}{2.0+0.60}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (sf(f), sf(a)), '1M+1A')]))

# =====================================================================
# 滑輪 S（7）
# =====================================================================
# P-S1 易
m1, m2 = 2.5, 1.5
a = (m1 - m2) * g / (m1 + m2)
Q.append(s(1, T_, 2, 3,
    r'2.5 kg 和 1.5 kg 的兩個物體以一條輕繩跨過一個固定的光滑輕滑輪懸掛，由靜止釋放。求物體的加速度。' + GZ,
    r'Two objects of masses 2.5 kg and 1.5 kg hang from a light string over a fixed smooth light pulley and are released from rest. Find the acceleration of the objects.' + GE,
    r'$a=\dfrac{(2.5-1.5)\times9.81}{2.5+1.5}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=\dfrac{(2.5-1.5)\times9.81}{2.5+1.5}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a)))

# P-S2 易
M, m = 4.0, 1.0
a = m * g / (M + m)
T = M * a
Q.append(s(1, T_, 2, 3,
    r'一個 4.0 kg 的方塊放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 1.0 kg 的懸掛物體。由靜止釋放後，求繩的張力。' + GZ,
    r'A 4.0 kg block on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging object of mass 1.0 kg. After release from rest, find the tension in the string.' + GE,
    r'$a=\dfrac{1.0\times9.81}{5.0}=%s$ m s$^{-2}$ (1M)；$T=4.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(T)), r'$a=\dfrac{1.0\times9.81}{5.0}=%s$ m s$^{-2}$ (1M); $T=4.0\times%s=%s$ N (1A)' % (sf(a), sf(a), sf(T))))

# P-S3 易：由加速度求摩擦力
M, m, a = 2.0, 1.0, 2.5
f = m * g - (M + m) * a
Q.append(s(1, T_, 2, 3,
    r'一個 2.0 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 1.0 kg 的懸掛物體。由靜止釋放後，方塊的加速度為 2.5 m s$^{-2}$。求方塊所受的摩擦力。' + GZ,
    r'A 2.0 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging object of mass 1.0 kg. After release from rest, the acceleration of the block is 2.5 m s$^{-2}$. Find the friction acting on the block.' + GE,
    r'整體：$1.0\times9.81-f=3.0\times2.5$ (1M)，$f=%s$ N (1A)' % sf(f), r'Whole system: $1.0\times9.81-f=3.0\times2.5$ (1M), $f=%s$ N (1A)' % sf(f)))

# P-S4 中：兩邊懸掛
mP, mQ, mR = 1.5, 2.0, 0.50
a = (mP - mR) * g / (mP + mQ + mR)
Q.append(s(2, T_, 2, 3,
    r'方塊 Q（2.0 kg）放在光滑水平桌面上，左邊以輕繩跨過光滑滑輪連接懸掛着的物體 P（1.5 kg），右邊以輕繩跨過另一個光滑滑輪連接懸掛着的物體 R（0.50 kg）。由靜止釋放後，求 Q 的加速度的大小和方向。' + GZ,
    r'Block Q (2.0 kg) on a smooth horizontal table is connected on its left by a light string over a smooth pulley to a hanging object P (1.5 kg), and on its right by a light string over another smooth pulley to a hanging object R (0.50 kg). After release from rest, find the magnitude and direction of the acceleration of Q.' + GE,
    r'$a=\dfrac{(1.5-0.50)\times9.81}{1.5+2.0+0.50}$ (1M) $=%s$ m s$^{-2}$，向左（向 P 一方）(1A)' % sf(a), r'$a=\dfrac{(1.5-0.50)\times9.81}{1.5+2.0+0.50}$ (1M) $=%s$ m s$^{-2}$, to the left (towards P) (1A)' % sf(a)))

# P-S5 中：天花板繩的張力
m1, m2 = 0.60, 0.40
a = (m1 - m2) * g / (m1 + m2)
T = m2 * (g + a)
Q.append(s(2, T_, 3, 4,
    r'0.60 kg 和 0.40 kg 的兩個物體以一條輕繩跨過一個光滑輕滑輪懸掛，滑輪以一條豎直的繩掛在天花板下。兩個物體在運動期間，求天花板那條繩的張力。' + GZ,
    r'Two objects of masses 0.60 kg and 0.40 kg hang from a light string over a smooth light pulley, which is suspended from the ceiling by a vertical cord. While the objects are moving, find the tension in the cord holding the pulley.' + GE,
    r'$a=\dfrac{0.20\times9.81}{1.0}=%s$ m s$^{-2}$ (1M)；$T=0.40\times(9.81+%s)=%s$ N (1M)；天花板的繩 $=2T=%s$ N (1A)' % (sf(a), sf(a), sf(T), sf(2 * T)),
    r'$a=\dfrac{0.20\times9.81}{1.0}=%s$ m s$^{-2}$ (1M); $T=0.40\times(9.81+%s)=%s$ N (1M); cord tension $=2T=%s$ N (1A)' % (sf(a), sf(a), sf(T), sf(2 * T))))

# P-S6 難：由阿特伍德機求 g
m1, m2, a = 0.52, 0.48, 0.39
gg = a * (m1 + m2) / (m1 - m2)
Q.append(s(3, T_, 3, 4,
    r'一名學生用 0.52 kg 和 0.48 kg 的兩個砝碼以輕繩跨過一個光滑輕滑輪懸掛，量得它們由靜止釋放後的加速度為 0.39 m s$^{-2}$。由此求重力加速度 $g$ 的值。',
    r'A student hangs masses of 0.52 kg and 0.48 kg from a light string over a smooth light pulley and measures their acceleration after release from rest as 0.39 m s$^{-2}$. Hence find the value of the acceleration due to gravity $g$.',
    r'整體：$(0.52-0.48)g=(0.52+0.48)\times0.39$ (1M+1M)，$g=%s$ m s$^{-2}$ (1A)' % sf(gg), r'Whole system: $(0.52-0.48)g=(0.52+0.48)\times0.39$ (1M+1M), $g=%s$ m s$^{-2}$ (1A)' % sf(gg)))

# P-S7 中：求時間
M, m, d = 0.80, 0.20, 0.60
a = m * g / (M + m)
t = math.sqrt(2 * d / a)
Q.append(s(2, T_, 3, 4,
    r'一輛 0.80 kg 的小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.20 kg 的懸掛砝碼。由靜止釋放，求小車移動 0.60 m 所需的時間。' + GZ,
    r'A 0.80 kg trolley on a smooth horizontal bench is connected by a light string over a smooth pulley at the edge of the bench to a hanging mass of 0.20 kg. Released from rest, find the time taken for the trolley to move 0.60 m.' + GE,
    r'$a=\dfrac{0.20\times9.81}{1.0}=%s$ m s$^{-2}$ (1M)；$0.60=\frac12\times%s\times t^2$ (1M)，$t=%s$ s (1A)' % (sf(a), sf(a), sf(t)),
    r'$a=\dfrac{0.20\times9.81}{1.0}=%s$ m s$^{-2}$ (1M); $0.60=\frac12\times%s\times t^2$ (1M), $t=%s$ s (1A)' % (sf(a), sf(a), sf(t))))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    k = Counter((q['topic'], q['kind']) for q in Q)
    assert k == {('conn', 'MC'): 33, ('conn', 'SQ'): 20, ('conn', 'S'): 13,
                 ('pulley', 'MC'): 17, ('pulley', 'SQ'): 10, ('pulley', 'S'): 7}, k
    d = Counter(q['diff'] for q in Q)
    assert abs(d[1] - 30) <= 3 and abs(d[2] - 50) <= 4 and abs(d[3] - 20) <= 3, d
    a_ = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a_.values()) - min(a_.values()) <= 3, a_
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and any(x in q for x in ('fig', 'fig_zh')))
    assert sqf >= 15, sqf
    # 數值抽查
    assert sf(0.6 * g / 2.4) == '2.45'
    assert sf(2.5 * 0.5 * g / 3.0) == '4.09'
    assert sf(0.4 * (g + 2.0) / (g - 2.0)) == '0.605'


_selfcheck()
