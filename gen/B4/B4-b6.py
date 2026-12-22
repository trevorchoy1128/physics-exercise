# B4 新題批次 B4-b6：滑輪（pulley）及斜面（incline）——以滑輪系統及斜面滑輪為主
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'pulley': {'zh': '滑輪', 'en': 'Pulleys'},
          'incline': {'zh': '斜面', 'en': 'Inclined planes'}}
T = 'pulley'
g = 9.81
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r' (Take $g=9.81$ m s$^{-2}$.)'
SMZ = '繩是不能伸長的輕繩，滑輪是光滑的輕滑輪。'
SME = 'The string is light and inextensible and the pulley is smooth and light. '


def S(d):
    return math.sin(math.radians(d))


def C(d):
    return math.cos(math.radians(d))


def Tn(d):
    return math.tan(math.radians(d))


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


def A(x, n=3):
    return sf(x, n) + r' m s$^{-2}$'


def sci(x, n=3):
    """科學記數法（不含 $），例如 5.54\\times10^{3}。"""
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    mm = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if mm >= 10:
        e += 1
        mm = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (mm, e)


def N(x, n=3):
    return sf(x, n) + ' N'


def KG(x, n=3):
    return sf(x, n) + ' kg'


def V(x, n=3):
    return sf(x, n) + r' m s$^{-1}$'


def M_(x, n=3):
    return sf(x, n) + ' m'


def SEC(x, n=3):
    return sf(x, n) + ' s'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'
WORD = {
    'zh': {'smooth': '光滑桌面', 'rough': '粗糙桌面', 'floor': '地面', 'sinc': '光滑斜面', 'rinc': '粗糙斜面',
           'sensor': '力感應器', 'trolley': '小車', 'hanger': '砝碼架', 'ceil': '天花板'},
    'en': {'smooth': 'smooth table', 'rough': 'rough table', 'floor': 'ground', 'sinc': 'smooth incline',
           'rinc': 'rough incline', 'sensor': 'force sensor', 'trolley': 'trolley', 'hanger': 'hanger',
           'ceil': 'ceiling'},
}


def hatch_line(x1, y1, x2, y2, down=True, step=0.25):
    """固定面（直線）及斜線（在線下方 / 右方）。"""
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    nx, ny = (uy, -ux) if down else (-uy, ux)
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)
    t = 0.12
    while t < L - 0.05:
        px, py = x1 + ux * t, y1 + uy * t
        s += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px + 0.15 * nx - 0.12 * ux, py + 0.15 * ny - 0.12 * uy)
        t += step
    return s


def ceiling(x1, x2, y):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.15, y, x, y + 0.15)
        x += 0.25
    return s


def pulley(cx, cy, r):
    return (r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.3f);' % (cx, cy, r) +
            r'\fill (%.3f,%.3f) circle (1.3pt);' % (cx, cy))


def blk(x1, y1, x2, y2, lab=None, fill='gray!15'):
    s = r'\filldraw[fill=%s,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x1, y1, x2, y2)
    if lab:
        s += r'\node at (%.3f,%.3f) {%s};' % ((x1 + x2) / 2, (y1 + y2) / 2, lab)
    return s


def dimv(x, y1, y2, lab, side='right'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)
    s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (side, x, (y1 + y2) / 2, lab)
    return s


def tabfig(L, blocks, hang, h=None, left=None, surf='smooth', F=None, sensor=False, ns=False):
    """水平桌面 + 桌邊滑輪。blocks: [(名, 質量文字)] 由左至右；hang: (名, 質量文字) 掛在右邊；
    left: 掛在左邊的 (名, 質量文字)；h: 右邊懸掛物離地高度文字；F: 作用在最左方塊、向左的力標籤。"""
    w = WORD[L]
    bw, bh, gap = 1.15, 0.7, 0.75
    n = len(blocks)
    x0 = 1.0 if left else 0.6
    W = x0 + n * bw + (n - 1) * gap + 1.1
    r = 0.28
    cy = bh / 2 - r
    b = PIC
    b += hatch_line(0, 0, W, 0)
    xs = []
    x = x0
    for i, (nm, mm) in enumerate(blocks):
        b += blk(x, 0, x + bw, bh, nm)
        if mm:
            b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x + bw / 2, bh, mm)
        xs.append(x)
        x += bw + gap
    for i in range(n - 1):
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xs[i] + bw, bh / 2, xs[i + 1], bh / 2)
    if sensor:
        b += r'\filldraw[fill=white,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xs[-1] + bw, bh / 2 - 0.13, xs[-1] + bw + 0.3, bh / 2 + 0.13)
        b += r'\node[above,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (xs[-1] + bw + 0.5, bh + 0.75, w['sensor'])
        b += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (xs[-1] + bw + 0.15, bh / 2 + 0.13, xs[-1] + bw + 0.5, bh + 0.75)
    # 右滑輪
    cx = W + 0.12
    xr = xs[-1] + bw + (0.3 if sensor else 0)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (W - 0.02, 0, cx, cy)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=90,end angle=0,radius=%.3f] -- (%.3f,%.3f);' % (
        xr, bh / 2, cx, bh / 2, r, cx + r, -1.3)
    b += pulley(cx, cy, r)
    hx = cx + r
    b += blk(hx - 0.33, -1.95, hx + 0.33, -1.3, hang[0])
    if hang[1]:
        b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (hx + 0.33, -1.62, hang[1])
    low = -1.95
    if h:
        yf = -3.15
        b += hatch_line(hx - 1.0, yf, hx + 1.0, yf)
        b += r'\draw[gray,dashed] (%.3f,-1.95) -- (%.3f,-1.95);' % (hx + 0.33, hx + 0.75)
        b += dimv(hx + 0.65, yf, -1.95, h)
        low = yf - 0.2
    if left:
        lcx = -0.12
        b += r'\draw[thick] (0.02,0) -- (%.3f,%.3f);' % (lcx, cy)
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=90,end angle=180,radius=%.3f] -- (%.3f,%.3f);' % (
            xs[0], bh / 2, lcx, bh / 2, r, lcx - r, -1.3)
        b += pulley(lcx, cy, r)
        lx = lcx - r
        b += blk(lx - 0.33, -1.95, lx + 0.33, -1.3, left[0])
        if left[1]:
            b += r'\node[left,inner sep=3pt] at (%.3f,%.3f) {%s};' % (lx - 0.33, -1.62, left[1])
    if F:
        b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[above,pos=0.6,inner sep=2pt] {%s};' % (xs[0], bh / 2, xs[0] - 0.9, bh / 2, F)
    if surf:
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,-0.2) {%s};' % (W / 2, w[surf])
    if ns:
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (W / 2, low - 0.3, '（圖不按比例）' if L == 'zh' else '(not to scale)')
    return b + END


def atwood(L, b1, b2, y1=-2.4, y2=-1.7, h=None, hside=1, hand=None, ns=False, mid=None, yfloor=None):
    """天花板下的定滑輪，兩邊懸掛。b1 左 (名, 質量)，b2 右；y1, y2 方塊頂部的 y；
    h：(文字) 該邊方塊底與地面的距離（hside=-1 左 / +1 右）；hand：右邊改為向下拉力標籤（b2 不用）。"""
    r = 0.5
    cy = -0.9
    b = PIC + ceiling(-1.4, 1.4, 0)
    b += r'\draw[thick] (0,0) -- (0,%.3f);' % cy
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=180,end angle=0,radius=%.3f] -- (%.3f,%.3f);' % (
        -r, y1, -r, cy, r, r, y2 if not hand else -2.3)
    b += pulley(0, cy, r)
    bw, bh = 0.72, 0.72
    b += blk(-r - bw / 2, y1 - bh, -r + bw / 2, y1, b1[0])
    if b1[1]:
        b += r'\node[left,inner sep=3pt] at (%.3f,%.3f) {%s};' % (-r - bw / 2, y1 - bh / 2, b1[1])
    low = min(y1, y2) - bh
    if hand:
        b += r'\draw[->,very thick] (%.3f,-2.3) -- (%.3f,-3.3) node[right,pos=0.5,inner sep=3pt] {%s};' % (r, r, hand)
        low = -3.3
    else:
        b += blk(r - bw / 2, y2 - bh, r + bw / 2, y2, b2[0])
        if b2[1]:
            b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (r + bw / 2, y2 - bh / 2, b2[1])
    if mid:
        b += mid
    if h:
        yb = (y1 if hside < 0 else y2) - bh
        yf = low - 1.1 if yb == low else yb - 1.1
        yf = min(yf, low - 0.6) if yfloor is None else yfloor
        b += hatch_line(-1.6, yf, 1.6, yf)
        xx = hside * (r + bw / 2 + 0.25)
        b += r'\draw[gray,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (hside * (r + bw / 2), yb, xx + hside * 0.15, yb)
        b += dimv(xx, yf, yb, h, 'right' if hside > 0 else 'left')
        low = yf
    if ns:
        b += r'\node[font=\footnotesize] at (0,%.3f) {%s};' % (low - 0.45, '（圖不按比例）' if L == 'zh' else '(not to scale)')
    return b + END


def incfig(L, theta, blkb, hang, alab=None, h=None, surf='sinc', Ln=4.6, s0=None, F=None):
    """斜面（向右上升）頂端有滑輪，方塊 blkb=(名,質量) 在斜面上，以平行於斜面的繩連到右邊懸掛的 hang=(名,質量)。"""
    w = WORD[L]
    B, H = Ln * C(theta), Ln * S(theta)
    r = 0.3
    ux, uy = C(theta), S(theta)
    nx, ny = -uy, ux
    cx, cy = B + 0.25 * ux, H + 0.25 * uy
    b = PIC
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f) -- (%.3f,0);' % (B, H, B)
    hx = cx + r
    bl, bhh = 1.05, 0.6
    s0 = s0 if s0 is not None else 0.42 * Ln - bl / 2
    b += (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\filldraw[fill=gray!15,draw=black,thick] (0,0) rectangle (%.3f,%.3f);'
          r'\node at (%.3f,%.3f) {%s};\end{scope}') % (s0 * ux, s0 * uy, theta, bl, bhh, bl / 2, bhh / 2, blkb[0])
    if blkb[1]:
        mx, my = s0 * ux + bhh * nx, s0 * uy + bhh * ny
        b += r'\node[anchor=south east,inner sep=2pt] at (%.3f,%.3f) {%s};' % (mx, my, blkb[1])
    p1x, p1y = (s0 + bl) * ux + r * nx, (s0 + bl) * uy + r * ny
    tx, ty = cx + r * nx, cy + r * ny
    ytop = cy - 1.0
    hw = 0.3
    ybot = ytop - 0.6
    yf = 0.0 if ybot > 0.45 else ybot - 0.9
    if yf < 0:
        b += hatch_line(-0.3, 0, B, 0)
        b += r'\draw[thick] (%.3f,0) -- (%.3f,%.3f);' % (B, B, yf)
        b += hatch_line(B, yf, hx + 1.3, yf)
    else:
        b += hatch_line(-0.3, 0, hx + 1.3, 0)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=%.2f,end angle=0,radius=%.3f] -- (%.3f,%.3f);' % (
        p1x, p1y, tx, ty, 90 + theta, r, hx, ytop)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (B, H, cx, cy)
    b += pulley(cx, cy, r)
    b += blk(hx - hw, ybot, hx + hw, ytop, hang[0])
    if hang[1]:
        b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (hx + hw, (ytop + ybot) / 2, hang[1])
    if h:
        b += r'\draw[gray,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (hx + hw, ybot, hx + hw + 0.45, ybot)
        b += dimv(hx + hw + 0.3, yf, ybot, h, 'right')
    if alab:
        b += r'\draw (0.8,0) arc[start angle=0,end angle=%.2f,radius=0.8];' % theta
        R_ = 1.15 if theta >= 25 else 1.45
        b += r'\node at (%.3f,%.3f) {%s};' % (R_ * C(theta / 2), R_ * S(theta / 2) + (0 if theta >= 25 else 0.05), alab)
    if F:
        b += F
    if surf:
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,-0.22) {%s};' % (B / 2, w[surf])
    return b + END


def wedge(L, a1, a2, b1, b2, Hh=2.4, labs=True, surf='sinc'):
    """兩面斜面的楔，頂點有滑輪；b1 在左斜面、b2 在右斜面。"""
    w = WORD[L]
    xl, xr = -Hh / Tn(a1), Hh / Tn(a2)
    r = 0.3
    b = PIC
    b += r'\draw[thick] (%.3f,0) -- (0,%.3f) -- (%.3f,0);' % (xl, Hh, xr)
    b += hatch_line(xl - 0.4, 0, xr + 0.4, 0)
    bl, bhh = 1.0, 0.6
    # 左斜面：由底向頂方向 u1
    u1 = (C(a1), S(a1)); n1 = (-S(a1), C(a1))
    s1 = 0.55  # 方塊頂端與頂點的距離（沿斜面）
    L1 = Hh / S(a1)
    st = L1 - s1 - bl
    b += (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\filldraw[fill=gray!15,draw=black,thick] (0,0) rectangle (%.3f,%.3f);'
          r'\node at (%.3f,%.3f) {%s};\end{scope}') % (xl + st * u1[0], st * u1[1], a1, bl, bhh, bl / 2, bhh / 2, b1[0])
    # 右斜面：由頂向底方向 u2
    u2 = (C(a2), -S(a2)); n2 = (S(a2), C(a2))
    s2 = 0.55
    q = (s2 * u2[0], Hh + s2 * u2[1])
    b += (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\filldraw[fill=gray!15,draw=black,thick] (0,0) rectangle (%.3f,%.3f);'
          r'\node at (%.3f,%.3f) {%s};\end{scope}') % (q[0], q[1], -a2, bl, bhh, bl / 2, bhh / 2, b2[0])
    p1 = (xl + (st + bl) * u1[0] + r * n1[0], (st + bl) * u1[1] + r * n1[1])
    t1 = (r * n1[0], Hh + r * n1[1])
    t2 = (r * n2[0], Hh + r * n2[1])
    p2 = (q[0] + r * n2[0], q[1] + r * n2[1])
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f] -- (%.3f,%.3f);' % (
        p1[0], p1[1], t1[0], t1[1], 90 + a1, 90 - a2, r, p2[0], p2[1])
    b += pulley(0, Hh, r)
    if labs:
        if b1[1]:
            c1 = (xl + (st + bl / 2) * u1[0] + (bhh + 0.3) * n1[0], (st + bl / 2) * u1[1] + (bhh + 0.3) * n1[1])
            b += r'\node at (%.3f,%.3f) {%s};' % (c1[0] - 0.25, c1[1], b1[1])
        if b2[1]:
            c2 = (q[0] + bl / 2 * u2[0] + (bhh + 0.3) * n2[0], q[1] + bl / 2 * u2[1] + (bhh + 0.3) * n2[1])
            b += r'\node at (%.3f,%.3f) {%s};' % (c2[0] + 0.25, c2[1], b2[1])
    b += r'\draw (%.3f,0) arc[start angle=0,end angle=%.2f,radius=0.7];' % (xl + 0.7, a1)
    b += r'\node at (%.3f,%.3f) {$%d^\circ$};' % (xl + 1.08 * C(a1 / 2), 1.08 * S(a1 / 2), a1)
    b += r'\draw (%.3f,0) arc[start angle=180,end angle=%.2f,radius=0.7];' % (xr - 0.7, 180 - a2)
    b += r'\node at (%.3f,%.3f) {$%d^\circ$};' % (xr - 1.08 * C(a2 / 2), 1.08 * S(a2 / 2), a2)
    if surf:
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,-0.22) {%s};' % ((xl + xr) / 2, '光滑楔' if L == 'zh' else 'smooth wedge')
    return b + END


def hzinc(L, theta, bA, bB, Hh=2.6, top=3.2, surf=True):
    """方塊 A 在光滑水平頂面，繩跨過角上的滑輪，連到在斜面（向右下）上的 B。"""
    r = 0.3
    xr = top + Hh / Tn(theta)
    b = PIC
    b += r'\draw[thick] (0,0) -- (0,%.3f) -- (%.3f,%.3f) -- (%.3f,0);' % (Hh, top, Hh, xr)
    b += hatch_line(-0.3, 0, xr + 0.4, 0)
    bw, bh = 1.1, 0.6
    xa = 0.6
    b += blk(xa, Hh, xa + bw, Hh + bh, bA[0])
    if bA[1]:
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xa + bw / 2, Hh + bh, bA[1])
    u2 = (C(theta), -S(theta)); n2 = (S(theta), C(theta))
    s2 = 0.9
    q = (top + s2 * u2[0], Hh + s2 * u2[1])
    b += (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\filldraw[fill=gray!15,draw=black,thick] (0,0) rectangle (%.3f,%.3f);'
          r'\node at (%.3f,%.3f) {%s};\end{scope}') % (q[0], q[1], -theta, 1.0, bh, 0.5, bh / 2, bB[0])
    if bB[1]:
        c2 = (q[0] + 0.5 * u2[0] + (bh + 0.32) * n2[0], q[1] + 0.5 * u2[1] + (bh + 0.32) * n2[1])
        b += r'\node at (%.3f,%.3f) {%s};' % (c2[0] + 0.3, c2[1], bB[1])
    t2 = (top + r * n2[0], Hh + r * n2[1])
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=90,end angle=%.2f,radius=%.3f] -- (%.3f,%.3f);' % (
        xa + bw, Hh + r, top, Hh + r, 90 - theta, r, q[0] + r * n2[0], q[1] + r * n2[1])
    b += pulley(top, Hh, r)
    b += r'\draw (%.3f,0) arc[start angle=180,end angle=%.2f,radius=0.7];' % (xr - 0.7, 180 - theta)
    b += r'\node at (%.3f,%.3f) {$%d^\circ$};' % (xr - 1.1 * C(theta / 2), 1.1 * S(theta / 2), theta)
    if surf:
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (
            top / 2, Hh - 0.05, '光滑表面' if L == 'zh' else 'smooth surfaces')
    return b + END


def table(rows, hw=2.6, cw=1.3, rh=0.62):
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


def vt_panel(pts, ylab='$v$', zero=True):
    """小 v-t 圖；pts: 折線點 (t, v)，座標 0..2.4 × -1..1.4。"""
    s = r'\draw[->] (0,0) -- (2.6,0) node[right,inner sep=1pt] {$t$};'
    s += r'\draw[->] (0,-1.0) -- (0,1.5) node[above,inner sep=1pt] {%s};' % ylab
    s += r'\node[below left,inner sep=1pt] at (0,0) {0};'
    s += r'\draw[very thick] ' + ' -- '.join('(%.2f,%.2f)' % p for p in pts) + ';'
    return s


def opt4(panels, sep=3.6, top=1.7):
    s = PIC
    for i, p in enumerate(panels):
        s += r'\begin{scope}[shift={(%.2f,0)}]%s\node[font=\sffamily\bfseries] at (-0.4,%.2f) {%s};\end{scope}' % (
            i * sep, p, top, 'ABCD'[i])
    return s + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
_R = random.Random(64)
LETTERS = list('ABCD' * 13)[:50]
_R.shuffle(LETTERS)
_LI = iter(LETTERS)


def nl():
    return next(_LI)


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    letter = letter or nl()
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


def pair(a, b):
    """兩欄選項（例如 加速度／張力）。"""
    return r'%s；%s' % (a, b)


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


Q = []
# =====================================================================
# MC 滑輪（33）
# =====================================================================
T = 'pulley'

# PM1 易：桌面滑輪求加速度
M, m = 0.90, 0.30
a = m * g / (M + m)
Q.append(mc(1,
    r'一輛 0.90 kg 的小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪，連接一個 0.30 kg 的懸掛重物，如圖所示。把系統由靜止釋放，小車的加速度是多少？' + GZ,
    r'A 0.90 kg trolley on a smooth horizontal table is connected to a hanging 0.30 kg mass by a light string passing over a smooth pulley at the edge of the table, as shown. The system is released from rest. What is the acceleration of the trolley?' + GE,
    A(a), [A(m * g / M), A(g), A(m / (M + m))],
    r'整體：$0.30\times9.81=(0.90+0.30)a$，$a=%s$ m s$^{-2}$。$%s$ 是只除以小車質量；$9.81$ 是當作自由下墜；$%s$ 是漏了 $g$。' % (sf(a), sf(m * g / M), sf(m / (M + m))),
    r'Whole system: $0.30\times9.81=(0.90+0.30)a$, $a=%s$ m s$^{-2}$. $%s$ divides by the trolley mass only; $9.81$ treats the mass as falling freely; $%s$ omits $g$.' % (sf(a), sf(m * g / M), sf(m / (M + m))),
    **figs(tabfig, [('', '0.90 kg')], ('', '0.30 kg'))))

# PM2 易：兩邊懸掛，張力範圍
m1, m2 = 4.0, 1.5
W1, W2 = sf(m1 * g), sf(m2 * g)
Ws = sf((m1 + m2) * g)
Q.append(mc(1,
    r'質量為 4.0 kg 和 1.5 kg 的兩個物體以一條輕繩跨過一個固定的光滑滑輪懸掛，然後由靜止釋放。以下哪項正確描述繩的張力 $T$？' + GZ,
    r'Two objects of masses 4.0 kg and 1.5 kg hang from the two ends of a light string passing over a fixed smooth pulley. They are released from rest. Which of the following correctly describes the tension $T$ in the string?' + GE,
    r'%s N $<T<$ %s N' % (W2, W1),
    [r'$T=%s$ N' % W2, r'$T=%s$ N' % W1, r'$T=%s$ N' % Ws],
    r'1.5 kg 的物體向上加速，所以 $T>1.5\times9.81=%s$ N；4.0 kg 的物體向下加速，所以 $T<4.0\times9.81=%s$ N。張力介乎兩個重量之間。%s N 是兩個重量之和。' % (W2, W1, Ws),
    r'The 1.5 kg object accelerates upwards, so $T>1.5\times9.81=%s$ N; the 4.0 kg object accelerates downwards, so $T<4.0\times9.81=%s$ N. The tension lies between the two weights. %s N is the sum of the weights.' % (W2, W1, Ws)))

# PM3 易：相同質量，推一下
m = 0.40
W = m * g
Q.append(mc(1,
    r'兩個 0.40 kg 的相同物體以一條輕繩跨過一個固定的光滑輕滑輪懸掛，靜止不動。一名學生把其中一個物體輕輕向下推一下然後放手。放手後，兩個物體怎樣運動？繩的張力是多少？' + GZ,
    r'Two identical 0.40 kg objects hang at rest from the two ends of a light string passing over a fixed smooth light pulley. A student gives one object a gentle push downwards and then lets go. After letting go, how do the objects move and what is the tension in the string?' + GE,
    (r'以勻速度運動；%s' % N(W), r'move at constant velocity; %s' % N(W)),
    [(r'減速至停下；%s' % N(W), r'slow down and stop; %s' % N(W)),
     (r'加速；大於 %s' % N(W), r'speed up; greater than %s' % N(W)),
     (r'以勻速度運動；%s' % N(2 * W), r'move at constant velocity; %s' % N(2 * W))],
    r'兩邊重量相等，放手後每個物體所受合力為零，按牛頓第一定律以勻速度繼續運動；張力等於每個物體的重量 $0.40\times9.81=%s$ N。%s N 是把兩個重量相加。' % (sf(W), sf(2 * W)),
    r'The weights are equal, so after letting go the net force on each object is zero and by Newton’s first law they move on at constant velocity; the tension equals the weight of each object, $0.40\times9.81=%s$ N. %s N adds the two weights.' % (sf(W), sf(2 * W))))

# PM4 易：勻速吊起
m = 25.0
W = m * g
Q.append(mc(1,
    r'一名工人用一條跨過固定光滑滑輪的輕繩，把一桶 25 kg 的灰泥以勻速度豎直吊起，他豎直向下拉繩的力為 $F$，如圖所示。$F$ 是多少？' + GZ,
    r'A worker raises a 25 kg bucket of mortar vertically at constant velocity using a light rope over a fixed smooth pulley. He pulls the rope vertically downwards with a force $F$, as shown. What is $F$?' + GE,
    N(W), [N(W / 2), '25.0 N', N(2 * W)],
    r'勻速度，合力為零：$F=T=mg=25\times9.81=%s$ N。定滑輪只改變力的方向，不會把力減半；25.0 N 漏了 $g$；%s N 是把重量加倍。' % (sf(W), sf(2 * W)),
    r'Constant velocity, so the net force is zero: $F=T=mg=25\times9.81=%s$ N. A fixed pulley only changes the direction of the force and does not halve it; 25.0 N omits $g$; %s N doubles the weight.' % (sf(W), sf(2 * W)),
    **figs(atwood, ('', '25 kg'), None, y1=-2.0, hand='$F$')))

# PM5 易：懸掛物向下加速時張力與重量
Q.append(mc(1,
    r'一個方塊放在光滑水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個重量為 $W$ 的懸掛物體。系統由靜止釋放後，懸掛物體向下加速。設繩的張力為 $T$，以下哪項正確？',
    r'A block on a smooth horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging object of weight $W$. After the system is released from rest, the hanging object accelerates downwards. If the tension in the string is $T$, which of the following is correct?',
    (r'$0<T<W$', r'$0<T<W$'), [(r'$T=0$', r'$T=0$'), (r'$T=W$', r'$T=W$'), (r'$T>W$', r'$T>W$')],
    r'懸掛物體向下加速，所受合力向下：$W-T=ma>0$，所以 $T<W$；繩拉着桌上的方塊一起加速，所以 $T>0$。',
    r'The hanging object accelerates downwards, so its net force is downwards: $W-T=ma>0$, hence $T<W$. The string pulls the block on the table along with it, so $T>0$.'))

# PM6 易：粗糙桌面靜止，求摩擦力
M, m = 2.0, 0.30
f = m * g
Q.append(mc(1,
    r'一個 2.0 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪，連接一個 0.30 kg 的懸掛物體，系統保持靜止。桌面施於方塊的摩擦力是多少？' + GZ,
    r'A 2.0 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging 0.30 kg object. The system stays at rest. What is the friction exerted by the table on the block?' + GE,
    N(f), ['0 N', N(M * g), N((M + m) * g)],
    r'懸掛物體靜止：$T=0.30\times9.81=%s$ N；方塊靜止：摩擦力 $=T=%s$ N。%s N 是方塊的重量，與水平摩擦力無關。' % (sf(f), sf(f), sf(M * g)),
    r'The hanging object is at rest: $T=0.30\times9.81=%s$ N; the block is at rest: friction $=T=%s$ N. %s N is the weight of the block, which is not the horizontal friction.' % (sf(f), sf(f), sf(M * g))))

# PM7 易：兩邊懸掛求加速度
m1, m2 = 1.5, 0.50
a = (m1 - m2) * g / (m1 + m2)
Q.append(mc(1,
    r'質量為 1.5 kg 和 0.50 kg 的兩個物體以輕繩跨過一個固定的光滑輕滑輪懸掛，如圖所示。由靜止釋放後，它們的加速度量值是多少？' + GZ,
    r'Two objects of masses 1.5 kg and 0.50 kg hang from a light string passing over a fixed smooth light pulley, as shown. What is the magnitude of their acceleration after they are released from rest?' + GE,
    A(a), [A(g), A((m1 - m2) * g / m1), A((m1 - m2) * g / 4)],
    r'整體：$(1.5-0.50)\times9.81=(1.5+0.50)a$，$a=%s$ m s$^{-2}$。$%s$ 是只除以 1.5 kg；9.81 是忽略了繩的張力，當作自由下墜；$%s$ 是錯把分母當作 4。' % (sf(a), sf((m1 - m2) * g / m1), sf((m1 - m2) * g / 4)),
    r'Whole system: $(1.5-0.50)\times9.81=(1.5+0.50)a$, $a=%s$ m s$^{-2}$. $%s$ divides by 1.5 kg only; 9.81 ignores the tension and treats the motion as free fall; $%s$ wrongly uses 4 as the denominator.' % (sf(a), sf((m1 - m2) * g / m1), sf((m1 - m2) * g / 4)),
    **figs(atwood, ('', '1.5 kg'), ('', '0.50 kg'), y1=-2.5, y2=-1.7)))

# PM8 易：已知加速度求張力
M, a = 4.0, 1.5
Tt = M * a
Q.append(mc(1,
    r'一個 4.0 kg 的方塊放在光滑水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個懸掛物體。系統釋放後，方塊的加速度為 1.5 m s$^{-2}$。繩的張力是多少？' + GZ,
    r'A 4.0 kg block on a smooth horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging object. After release, the acceleration of the block is 1.5 m s$^{-2}$. What is the tension in the string?' + GE,
    N(Tt, 2), [N(M * g), N(M * g + Tt), N(M * g - Tt)],
    r'方塊在水平方向只受張力：$T=Ma=4.0\times1.5=6.0$ N。方塊的重量是豎直的，由桌面的法向反作用力平衡，不影響水平方向的運動。',
    r'The only horizontal force on the block is the tension: $T=Ma=4.0\times1.5=6.0$ N. The weight of the block is vertical and is balanced by the normal reaction; it does not affect the horizontal motion.'))

# PM9 易：最小懸掛質量
fm = 6.0
mm = fm / g
Q.append(mc(1,
    r'一個方塊放在粗糙水平桌面上，方塊與桌面之間的最大摩擦力為 6.0 N。方塊以輕繩跨過桌邊的光滑滑輪連接一個懸掛的砝碼架。若要令方塊開始移動，砝碼架及砝碼的總質量最少要多於多少？' + GZ,
    r'A block rests on a rough horizontal table. The maximum friction between the block and the table is 6.0 N. The block is connected by a light string over a smooth pulley at the table edge to a hanger. What must the total mass of the hanger and slotted masses exceed for the block to start moving?' + GE,
    KG(mm), ['6.0 kg', KG(fm * g), KG(mm / 2)],
    r'剛要移動時 $T=mg=6.0$ N，$m=\dfrac{6.0}{9.81}=%s$ kg。6.0 kg 是把力當作質量；%s kg 是乘了 $g$ 而不是除以 $g$。' % (sf(mm), sf(fm * g)),
    r'On the point of moving, $T=mg=6.0$ N, so $m=\dfrac{6.0}{9.81}=%s$ kg. 6.0 kg confuses force with mass; %s kg multiplies by $g$ instead of dividing.' % (sf(mm), sf(fm * g))))

# PM10 易：按住 vs 放手
Q.append(mc(1,
    r'一個方塊放在光滑水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個質量為 $m$ 的懸掛物體。以下哪些陳述是正確的？\par (1) 用手按住方塊不動時，繩的張力等於 $mg$。\par (2) 放手後，繩的張力小於 $mg$。\par (3) 放手後，懸掛物體自由下墜，繩的張力為零。',
    r'A block on a smooth horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging object of mass $m$. Which of the following statements are correct?\par (1) When the block is held still by hand, the tension in the string equals $mg$.\par (2) After release, the tension in the string is less than $mg$.\par (3) After release, the hanging object falls freely and the tension is zero.',
    st('12'), [st('1'), st('13'), st('23')],
    r'(1) 對：懸掛物體靜止，$T=mg$。(2) 對：放手後懸掛物體向下加速，$mg-T=ma$，$T<mg$。(3) 錯：繩要拉着方塊加速，張力不為零，$a<g$。',
    r'(1) Correct: the hanging object is at rest, so $T=mg$. (2) Correct: after release the hanging object accelerates downwards, $mg-T=ma$, so $T<mg$. (3) Wrong: the string must pull the block to accelerate it, so the tension is not zero and $a<g$.'))

# ---------- 中 ----------
# PM11 中：同與不同
Q.append(mc(2,
    r'一個 2.0 kg 的方塊放在光滑水平桌面上，以輕繩跨過桌邊的光滑輕滑輪連接一個 0.50 kg 的懸掛物體。系統由靜止釋放後，以下哪些量對兩個物體來說是相同的？\par (1) 加速度的量值\par (2) 所受合力的量值\par (3) 繩施於物體的拉力的量值',
    r'A 2.0 kg block on a smooth horizontal table is connected by a light string over a smooth light pulley at the table edge to a hanging 0.50 kg object. After the system is released from rest, which of the following quantities are the same for the two objects?\par (1) magnitude of acceleration\par (2) magnitude of net force\par (3) magnitude of the pull of the string on the object',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 繩不能伸長，兩物體加速度量值相同。(2) 合力 $=ma$，質量不同，所以合力不同（2.0 kg 的方塊所受合力較大）。(3) 光滑輕滑輪兩邊的張力相同。',
    r'(1) The string is inextensible, so the accelerations have the same magnitude. (2) Net force $=ma$ and the masses differ, so the net forces differ (the 2.0 kg block has the larger net force). (3) The tension is the same on both sides of a smooth light pulley.'))

# PM12 中：桌面滑輪求張力
M, m = 1.2, 0.80
a = m * g / (M + m)
Tt = M * a
Q.append(mc(2,
    r'一個 1.2 kg 的方塊 X 放在光滑水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個 0.80 kg 的懸掛方塊 Y，如圖所示。系統由靜止釋放後，繩的張力是多少？' + GZ,
    r'A 1.2 kg block X on a smooth horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging 0.80 kg block Y, as shown. What is the tension in the string after the system is released from rest?' + GE,
    N(Tt), [N(m * g), N(m * a), N(M * g)],
    r'$a=\dfrac{0.80\times9.81}{1.2+0.80}=%s$ m s$^{-2}$；隔離 X：$T=1.2a=%s$ N。%s N 是 Y 的重量（當作靜止）；%s N 是錯用 Y 的質量乘 $a$。' % (sf(a), sf(Tt), sf(m * g), sf(m * a)),
    r'$a=\dfrac{0.80\times9.81}{1.2+0.80}=%s$ m s$^{-2}$; isolate X: $T=1.2a=%s$ N. %s N is the weight of Y (as if at rest); %s N wrongly multiplies the mass of Y by $a$.' % (sf(a), sf(Tt), sf(m * g), sf(m * a)),
    **figs(tabfig, [('X', '1.2 kg')], ('Y', '0.80 kg'))))

# PM13 中：粗糙桌面求加速度
M, m, f = 3.5, 1.5, 5.0
a = (m * g - f) / (M + m)
Q.append(mc(2,
    r'一個 3.5 kg 的方塊放在粗糙水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個 1.5 kg 的懸掛物體。方塊運動時受到 5.0 N 的摩擦力。系統由靜止釋放後的加速度是多少？' + GZ,
    r'A 3.5 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging 1.5 kg object. The block experiences a friction of 5.0 N when it moves. What is the acceleration of the system after it is released from rest?' + GE,
    A(a), [A(m * g / (M + m)), A((m * g + f) / (M + m)), A((m * g - f) / M)],
    r'整體：$1.5\times9.81-5.0=(3.5+1.5)a$，$a=%s$ m s$^{-2}$。%s 漏了摩擦力；%s 把摩擦力的方向弄錯；%s 只除以方塊的質量。' % (sf(a), sf(m * g / (M + m)), sf((m * g + f) / (M + m)), sf((m * g - f) / M)),
    r'Whole system: $1.5\times9.81-5.0=(3.5+1.5)a$, $a=%s$ m s$^{-2}$. %s ignores friction; %s takes the wrong direction for friction; %s divides by the mass of the block only.' % (sf(a), sf(m * g / (M + m)), sf((m * g + f) / (M + m)), sf((m * g - f) / M))))

# PM14 中：兩邊懸掛求張力
m1, m2 = 0.80, 0.40
Tt = 2 * m1 * m2 * g / (m1 + m2)
Q.append(mc(2,
    r'質量為 0.80 kg 和 0.40 kg 的兩個砝碼以一條輕繩跨過一個固定的光滑輕滑輪懸掛，然後由靜止釋放。繩的張力是多少？' + GZ,
    r'Two masses of 0.80 kg and 0.40 kg hang from a light string passing over a fixed smooth light pulley and are released from rest. What is the tension in the string?' + GE,
    N(Tt), [N(m2 * g), N(m1 * g), N((m1 + m2) * g / 2)],
    r'$a=\dfrac{(0.80-0.40)\times9.81}{1.2}=%s$ m s$^{-2}$；隔離 0.40 kg：$T=0.40(9.81+a)=%s$ N。張力介乎兩個重量 %s N 與 %s N 之間，但不是兩者的平均值 %s N。' % (
        sf((m1 - m2) * g / (m1 + m2)), sf(Tt), sf(m2 * g), sf(m1 * g), sf((m1 + m2) * g / 2)),
    r'$a=\dfrac{(0.80-0.40)\times9.81}{1.2}=%s$ m s$^{-2}$; isolate the 0.40 kg mass: $T=0.40(9.81+a)=%s$ N. The tension lies between the weights %s N and %s N but is not their average %s N.' % (
        sf((m1 - m2) * g / (m1 + m2)), sf(Tt), sf(m2 * g), sf(m1 * g), sf((m1 + m2) * g / 2))))

# PM15 中：兩邊懸掛加桌上方塊，求左繩張力
mP, mQ, mR = 1.0, 1.5, 2.5
a = (mR - mP) * g / (mP + mQ + mR)
T1 = mP * (g + a)
T2 = mR * (g - a)
Q.append(mc(2,
    r'方塊 Q（1.5 kg）放在光滑水平桌面上，兩邊各以輕繩跨過桌邊的光滑滑輪，連接懸掛着的方塊 P（1.0 kg）和 R（2.5 kg），如圖所示。系統由靜止釋放後，連接 P 和 Q 的繩的張力是多少？' + GZ,
    r'Block Q (1.5 kg) is on a smooth horizontal table. Each side of Q is connected by a light string over a smooth pulley at the table edge to a hanging block, P (1.0 kg) and R (2.5 kg), as shown. After the system is released from rest, what is the tension in the string joining P and Q?' + GE,
    N(T1), [N(mP * g), N(T2), N(mR * g)],
    r'$a=\dfrac{(2.5-1.0)\times9.81}{1.0+1.5+2.5}=%s$ m s$^{-2}$；P 向上加速：$T_1-1.0\times9.81=1.0a$，$T_1=%s$ N。%s N 是 R 那條繩的張力；9.81 N 是當作 P 靜止。' % (sf(a), sf(T1), sf(T2)),
    r'$a=\dfrac{(2.5-1.0)\times9.81}{1.0+1.5+2.5}=%s$ m s$^{-2}$; P accelerates upwards: $T_1-1.0\times9.81=1.0a$, $T_1=%s$ N. %s N is the tension in the string to R; 9.81 N assumes P is at rest.' % (sf(a), sf(T1), sf(T2)),
    **figs(tabfig, [('Q', '1.5 kg')], ('R', '2.5 kg'), left=('P', '1.0 kg'))))

# PM16 中：兩輛小車，求中間繩張力
m1, m2, mh = 0.80, 1.2, 0.50
a = mh * g / (m1 + m2 + mh)
T1 = m1 * a
Q.append(mc(2,
    r'兩輛小車 P（0.80 kg）和 Q（1.2 kg）以輕繩相連，放在光滑水平桌面上。Q 以另一條輕繩跨過桌邊的光滑滑輪，連接一個 0.50 kg 的懸掛重物 R，如圖所示。系統由靜止釋放後，連接 P 和 Q 的繩的張力是多少？' + GZ,
    r'Two trolleys P (0.80 kg) and Q (1.2 kg) on a smooth horizontal table are joined by a light string. Q is connected by another light string over a smooth pulley at the table edge to a hanging 0.50 kg mass R, as shown. After the system is released from rest, what is the tension in the string joining P and Q?' + GE,
    N(T1), [N(m2 * a), N((m1 + m2) * a), N(mh * g)],
    r'$a=\dfrac{0.50\times9.81}{0.80+1.2+0.50}=%s$ m s$^{-2}$；這條繩只拉 P：$T=0.80a=%s$ N。%s N 是錯用 Q 的質量；%s N 是跨過滑輪那條繩的張力。' % (sf(a), sf(T1), sf(m2 * a), sf((m1 + m2) * a)),
    r'$a=\dfrac{0.50\times9.81}{0.80+1.2+0.50}=%s$ m s$^{-2}$; this string pulls P only: $T=0.80a=%s$ N. %s N wrongly uses the mass of Q; %s N is the tension in the string over the pulley.' % (sf(a), sf(T1), sf(m2 * a), sf((m1 + m2) * a)),
    **figs(tabfig, [('P', '0.80 kg'), ('Q', '1.2 kg')], ('R', '0.50 kg'))))

# PM17 中：兩個質量都加倍
Q.append(mc(2,
    r'一輛小車放在光滑水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個懸掛重物。若把小車的質量和懸掛重物的質量都加倍，系統由靜止釋放後的加速度和繩的張力會怎樣改變？',
    r'A trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging mass. If the mass of the trolley and the hanging mass are both doubled, how do the acceleration of the system and the tension in the string change after release from rest?',
    ('加速度不變；張力加倍', 'acceleration unchanged; tension doubled'),
    [('加速度加倍；張力加倍', 'acceleration doubled; tension doubled'), ('加速度不變；張力不變', 'acceleration unchanged; tension unchanged'),
     ('加速度減半；張力加倍', 'acceleration halved; tension doubled')],
    r'$a=\dfrac{mg}{M+m}$：分子、分母都加倍，$a$ 不變。$T=Ma$：$M$ 加倍而 $a$ 不變，$T$ 加倍。',
    r'$a=\dfrac{mg}{M+m}$: numerator and denominator are both doubled, so $a$ is unchanged. $T=Ma$: $M$ is doubled and $a$ is unchanged, so $T$ is doubled.'))

# PM18 中：把砝碼由小車移到砝碼架
tot, dm = 1.5, 0.10
da = dm * g / tot
Q.append(mc(2,
    r'在一個實驗中，小車放在已補償摩擦的跑道上，以輕繩跨過光滑滑輪連接砝碼架。小車、砝碼架和所有有槽砝碼的總質量為 1.5 kg。把一個 0.10 kg 的有槽砝碼由小車移到砝碼架上，系統的加速度會增加多少？' + GZ,
    r'In an experiment, a trolley on a friction-compensated runway is connected by a light string over a smooth pulley to a hanger. The total mass of the trolley, the hanger and all the slotted masses is 1.5 kg. If a 0.10 kg slotted mass is moved from the trolley to the hanger, by how much does the acceleration of the system increase?' + GE,
    A(da), [A(dm * g), A(dm * g / tot / 10), A(2 * da)],
    r'總質量不變，懸掛的重量增加 $0.10\times9.81=0.981$ N：$\Delta a=\dfrac{0.981}{1.5}=%s$ m s$^{-2}$。0.981 是沒有除以總質量；%s 是以為小車減少的質量會抵消增加的拉力而多算一次。' % (sf(da), sf(2 * da)),
    r'The total mass is unchanged and the hanging weight increases by $0.10\times9.81=0.981$ N: $\Delta a=\dfrac{0.981}{1.5}=%s$ m s$^{-2}$. 0.981 does not divide by the total mass; %s double-counts the change.' % (sf(da), sf(2 * da))))

# PM19 中：兩邊懸掛，求下降時間
m1, m2, d = 1.6, 1.0, 0.80
a = (m1 - m2) * g / (m1 + m2)
t = math.sqrt(2 * d / a)
Q.append(mc(2,
    r'質量為 1.6 kg 和 1.0 kg 的兩個物體以輕繩跨過固定的光滑輕滑輪懸掛，由靜止釋放。1.6 kg 的物體下降 0.80 m 需時多少？' + GZ,
    r'Two objects of masses 1.6 kg and 1.0 kg hang from a light string over a fixed smooth light pulley and are released from rest. How long does it take for the 1.6 kg object to descend 0.80 m?' + GE,
    SEC(t), [SEC(math.sqrt(2 * d / g)), SEC(math.sqrt(d / a)), SEC(d / a)],
    r'$a=\dfrac{0.60\times9.81}{2.6}=%s$ m s$^{-2}$；$s=\frac12at^2$，$t=\sqrt{\dfrac{2(0.80)}{%s}}=%s$ s。%s s 是當作自由下墜；%s s 漏了 $\frac12$ 中的 2。' % (sf(a), sf(a), sf(t), sf(math.sqrt(2 * d / g)), sf(math.sqrt(d / a))),
    r'$a=\dfrac{0.60\times9.81}{2.6}=%s$ m s$^{-2}$; $s=\frac12at^2$, $t=\sqrt{\dfrac{2(0.80)}{%s}}=%s$ s. %s s assumes free fall; %s s drops the factor 2.' % (sf(a), sf(a), sf(t), sf(math.sqrt(2 * d / g)), sf(math.sqrt(d / a)))))

# PM20 中：用力拉繩吊起
m, F = 15.0, 160.0
a = (F - m * g) / m
Q.append(mc(2,
    r'一名工人站在地上，用一條跨過固定光滑滑輪的輕繩吊起一袋 15 kg 的磚塊。他以 160 N 的力豎直向下拉繩。磚塊向上的加速度是多少？' + GZ,
    r'A worker standing on the ground raises a 15 kg bag of bricks with a light rope over a fixed smooth pulley. He pulls the rope vertically downwards with a force of 160 N. What is the upward acceleration of the bricks?' + GE,
    A(a), [A(F / m), A((F + m * g) / m), A((F - m * g) / (2 * m))],
    r'磚塊：$T-mg=ma$，$160-15\times9.81=15a$，$a=%s$ m s$^{-2}$。%s 漏了重量；%s 把重量的方向弄錯；%s 錯把工人也算作要加速的質量。' % (sf(a), sf(F / m), sf((F + m * g) / m), sf((F - m * g) / (2 * m))),
    r'Bricks: $T-mg=ma$, $160-15\times9.81=15a$, $a=%s$ m s$^{-2}$. %s ignores the weight; %s takes the weight in the wrong direction; %s wrongly includes another 15 kg in the accelerated mass.' % (sf(a), sf(F / m), sf((F + m * g) / m), sf((F - m * g) / (2 * m)))))

# PM21 中：工人所受法向力
mw, mb = 65.0, 20.0
R = (mw - mb) * g
Q.append(mc(2,
    r'一名 65 kg 的工人站在地上，以一條跨過固定光滑滑輪的輕繩把一桶 20 kg 的水以勻速度吊起，他拉繩的方向豎直向下。地面施於工人的法向反作用力是多少？' + GZ,
    r'A 65 kg worker standing on the ground raises a 20 kg bucket of water at constant velocity with a light rope over a fixed smooth pulley. He pulls the rope vertically downwards. What is the normal reaction exerted by the ground on the worker?' + GE,
    N(R), [N(mw * g), N((mw + mb) * g), N(mb * g)],
    r'水桶勻速：$T=20\times9.81=196.2$ N。繩以 $T$ 向上拉工人：$R+T=65\times9.81$，$R=%s$ N。%s N 是工人的重量（漏了繩的拉力）；%s N 把繩的拉力方向弄錯。' % (sf(R), sf(mw * g), sf((mw + mb) * g)),
    r'Bucket at constant velocity: $T=20\times9.81=196.2$ N. The rope pulls the worker upwards with $T$: $R+T=65\times9.81$, $R=%s$ N. %s N is the worker’s weight (ignoring the rope); %s N takes the rope’s pull in the wrong direction.' % (sf(R), sf(mw * g), sf((mw + mb) * g))))

# PM22 中：粗糙桌面勻速
M, m = 2.0, 0.50
Q.append(mc(2,
    r'一個 2.0 kg 的方塊放在粗糙水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個 0.50 kg 的懸掛物體。把方塊推一下後，系統以勻速度運動。以下哪些陳述是正確的？' + GZ + r'\par (1) 方塊所受的摩擦力為 4.91 N。\par (2) 繩的張力等於懸掛物體的重量。\par (3) 方塊所受的合力為零。',
    r'A 2.0 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging 0.50 kg object. After the block is given a push, the system moves at constant velocity. Which of the following statements are correct?' + GE + r'\par (1) The friction on the block is 4.91 N.\par (2) The tension in the string equals the weight of the hanging object.\par (3) The net force on the block is zero.',
    st('123'), [st('12'), st('3'), st('23')],
    r'勻速度，兩個物體所受合力都是零 (3)。懸掛物體：$T=0.50\times9.81=4.91$ N (2)。方塊：摩擦力 $=T=4.91$ N (1)。',
    r'At constant velocity the net force on each object is zero (3). Hanging object: $T=0.50\times9.81=4.91$ N (2). Block: friction $=T=4.91$ N (1).'))

# PM23 中：符號式張力
Q.append(mc(2,
    r'一個質量為 $M$ 的方塊放在光滑水平桌面上，以輕繩跨過桌邊的光滑輕滑輪連接一個質量為 $m$ 的懸掛物體。系統由靜止釋放後，繩的張力是多少？（$g$ 為重力加速度）',
    r'A block of mass $M$ on a smooth horizontal table is connected by a light string over a smooth light pulley at the table edge to a hanging object of mass $m$. What is the tension in the string after the system is released from rest? ($g$ is the acceleration due to gravity.)',
    r'$\dfrac{Mmg}{M+m}$', [r'$mg$', r'$\dfrac{m^2g}{M+m}$', r'$\dfrac{Mmg}{M-m}$'],
    r'$a=\dfrac{mg}{M+m}$；隔離方塊：$T=Ma=\dfrac{Mmg}{M+m}$。$mg$ 是懸掛物體靜止時的張力；$\dfrac{m^2g}{M+m}$ 是錯用 $m\times a$。',
    r'$a=\dfrac{mg}{M+m}$; isolate the block: $T=Ma=\dfrac{Mmg}{M+m}$. $mg$ is the tension when the hanging object is at rest; $\dfrac{m^2g}{M+m}$ wrongly uses $m\times a$.'))

# PM24 中：3m 與 m
Q.append(mc(2,
    r'質量為 $3m$ 和 $m$ 的兩個物體以輕繩跨過固定的光滑輕滑輪懸掛，由靜止釋放。它們的加速度量值 $a$ 及繩的張力 $T$ 是多少？（$g$ 為重力加速度）',
    r'Two objects of masses $3m$ and $m$ hang from a light string over a fixed smooth light pulley and are released from rest. What are the magnitude of their acceleration $a$ and the tension $T$ in the string? ($g$ is the acceleration due to gravity.)',
    r'$a=\dfrac{g}{2}$，$T=\dfrac{3mg}{2}$', [r'$a=\dfrac{g}{2}$，$T=mg$', r'$a=\dfrac{2g}{3}$，$T=mg$', r'$a=\dfrac{2g}{3}$，$T=\dfrac{5mg}{3}$'],
    r'$a=\dfrac{(3m-m)g}{3m+m}=\dfrac{g}{2}$；隔離 $m$：$T-mg=m\cdot\dfrac{g}{2}$，$T=\dfrac{3mg}{2}$。$\dfrac{2g}{3}$ 是只除以 $3m$；$T=mg$ 是當作 $m$ 靜止。',
    r'$a=\dfrac{(3m-m)g}{3m+m}=\dfrac{g}{2}$; isolate $m$: $T-mg=m\cdot\dfrac{g}{2}$, $T=\dfrac{3mg}{2}$. $\dfrac{2g}{3}$ divides by $3m$ only; $T=mg$ assumes $m$ is at rest.'))

# PM25 中：用手托着較重的物體
m1, m2 = 2.0, 1.2
Tt = m2 * g
Fh = m1 * g - Tt
Q.append(mc(2,
    r'質量為 2.0 kg 的物體 A 和 1.2 kg 的物體 B 以輕繩跨過固定的光滑輕滑輪懸掛。一名學生用手在 A 下面托着 A，使兩個物體都靜止。手施於 A 的力是多少？' + GZ,
    r'Object A of mass 2.0 kg and object B of mass 1.2 kg hang from a light string over a fixed smooth light pulley. A student supports A from below by hand so that both objects are at rest. What force does the hand exert on A?' + GE,
    N(Fh), [N(m1 * g), N(Tt), N((m1 + m2) * g)],
    r'B 靜止：$T=1.2\times9.81=%s$ N。A 靜止：$F+T=2.0\times9.81$，$F=%s$ N。%s N 是 A 的全部重量（漏了繩的拉力）；%s N 是繩的張力。' % (sf(Tt), sf(Fh), sf(m1 * g), sf(Tt)),
    r'B at rest: $T=1.2\times9.81=%s$ N. A at rest: $F+T=2.0\times9.81$, $F=%s$ N. %s N is the whole weight of A (ignoring the string); %s N is the tension.' % (sf(Tt), sf(Fh), sf(m1 * g), sf(Tt)),
    **figs(atwood, ('A', '2.0 kg'), ('B', '1.2 kg'), y1=-2.3, y2=-1.7)))

# PM26 中：升降機與對重
mc_, mw = 800.0, 650.0
a = (mc_ - mw) * g / (mc_ + mw)
Q.append(mc(2,
    r'一部升降機的機廂（800 kg）以鋼纜跨過頂部一個固定的光滑輕滑輪連接一個 650 kg 的對重。在一次測試中，馬達和制動器都鬆開，系統由靜止開始運動。機廂的加速度量值是多少？（鋼纜可視為輕繩，忽略空氣阻力。）' + GZ,
    r'The car of a lift (800 kg) is connected to a 650 kg counterweight by a steel cable over a fixed smooth light pulley at the top. In a test, the motor and the brake are both released and the system starts to move from rest. What is the magnitude of the acceleration of the car? (Treat the cable as a light string and neglect air resistance.)' + GE,
    A(a), [A((mc_ - mw) * g / mc_), A((mc_ - mw) * g / mw), A(g)],
    r'$a=\dfrac{(800-650)\times9.81}{800+650}=%s$ m s$^{-2}$。%s 和 %s 只除以其中一個物體的質量；9.81 是當作自由下墜。' % (sf(a), sf((mc_ - mw) * g / mc_), sf((mc_ - mw) * g / mw)),
    r'$a=\dfrac{(800-650)\times9.81}{800+650}=%s$ m s$^{-2}$. %s and %s divide by the mass of one object only; 9.81 assumes free fall.' % (sf(a), sf((mc_ - mw) * g / mc_), sf((mc_ - mw) * g / mw))))

# PM27 中：加騎碼
m0, dm = 0.25, 0.050
a = dm * g / (2 * m0 + dm)
Q.append(mc(2,
    r'兩個各 0.25 kg 的圓柱以輕繩跨過固定的光滑輕滑輪懸掛，靜止不動。把一個 0.050 kg 的小騎碼放在其中一個圓柱上，然後放手。系統的加速度是多少？' + GZ,
    r'Two cylinders of 0.25 kg each hang at rest from a light string over a fixed smooth light pulley. A small 0.050 kg rider is placed on one cylinder and the system is released. What is the acceleration of the system?' + GE,
    A(a), [A(dm * g / (2 * m0)), A(dm * g / m0), A(dm * g / (m0 + dm))],
    r'合力只來自騎碼的重量 $0.050\times9.81$，要加速的總質量 $=0.25+0.25+0.050=0.55$ kg：$a=%s$ m s$^{-2}$。%s 漏了騎碼的質量；%s 和 %s 只計一邊的質量。' % (sf(a), sf(dm * g / (2 * m0)), sf(dm * g / m0), sf(dm * g / (m0 + dm))),
    r'The net force comes only from the rider’s weight $0.050\times9.81$; the total mass to accelerate is $0.25+0.25+0.050=0.55$ kg: $a=%s$ m s$^{-2}$. %s omits the rider’s mass; %s and %s count the mass on one side only.' % (sf(a), sf(dm * g / (2 * m0)), sf(dm * g / m0), sf(dm * g / (m0 + dm)))))

# ---------- 難 ----------
# PM28 難：由加速度求懸掛質量
M, a = 3.0, 2.0
m = M * a / (g - a)
Q.append(mc(3,
    r'一個 3.0 kg 的方塊放在光滑水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個懸掛物體。系統由靜止釋放後，方塊的加速度為 2.0 m s$^{-2}$。懸掛物體的質量是多少？' + GZ,
    r'A 3.0 kg block on a smooth horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging object. After release from rest, the acceleration of the block is 2.0 m s$^{-2}$. What is the mass of the hanging object?' + GE,
    KG(m), [KG(M * a / g), KG(M * a / (g + a)), KG(a / g)],
    r'方塊：$T=3.0\times2.0=6.0$ N。懸掛物體向下加速：$mg-6.0=m(2.0)$，$m=\dfrac{6.0}{9.81-2.0}=%s$ kg。%s kg 是當作 $T=mg$（漏了懸掛物體的加速度）；%s kg 把加速度方向弄錯。' % (sf(m), sf(M * a / g), sf(M * a / (g + a))),
    r'Block: $T=3.0\times2.0=6.0$ N. The hanging object accelerates downwards: $mg-6.0=m(2.0)$, $m=\dfrac{6.0}{9.81-2.0}=%s$ kg. %s kg assumes $T=mg$ (ignoring the acceleration of the hanging object); %s kg takes the wrong direction of acceleration.' % (sf(m), sf(M * a / g), sf(M * a / (g + a)))))

# PM29 難：繩對滑輪的合力
M, m = 2.0, 1.0
Tt = M * m * g / (M + m)
Fp = math.sqrt(2) * Tt
Q.append(mc(3,
    r'一個 2.0 kg 的方塊放在光滑水平桌面上，以輕繩跨過夾在桌邊的光滑輕滑輪，連接一個 1.0 kg 的懸掛物體。系統由靜止釋放後，繩施於滑輪的合力量值是多少？' + GZ,
    r'A 2.0 kg block on a smooth horizontal table is connected by a light string over a smooth light pulley clamped at the table edge to a hanging 1.0 kg object. After release from rest, what is the magnitude of the resultant force exerted by the string on the pulley?' + GE,
    N(Fp), [N(Tt), N(2 * Tt), N(m * g)],
    r'$T=\dfrac{2.0\times1.0\times9.81}{3.0}=%s$ N。繩以水平的 $T$ 和豎直的 $T$ 拉滑輪，兩力互相垂直：合力 $=\sqrt{T^2+T^2}=\sqrt2T=%s$ N。%s N 是把兩個力直接相加，忽略了方向。' % (sf(Tt), sf(Fp), sf(2 * Tt)),
    r'$T=\dfrac{2.0\times1.0\times9.81}{3.0}=%s$ N. The string pulls the pulley with a horizontal $T$ and a vertical $T$, which are perpendicular: resultant $=\sqrt{T^2+T^2}=\sqrt2T=%s$ N. %s N adds the two forces without considering direction.' % (sf(Tt), sf(Fp), sf(2 * Tt))))

# PM30 難：着地後再滑行距離
M, m, f, h = 2.0, 1.0, 2.0, 0.60
a1 = (m * g - f) / (M + m)
v2 = 2 * a1 * h
d2 = f / M
s2 = v2 / (2 * d2)
Q.append(mc(3,
    r'方塊 X（2.0 kg）放在粗糙水平桌面上，以輕繩跨過桌邊的光滑滑輪連接懸掛着的方塊 Y（1.0 kg）。Y 的底部離地面 0.60 m，如圖所示。X 運動時受到 2.0 N 的恆定摩擦力。系統由靜止釋放，Y 着地後停在地上。Y 着地後，X 再滑行多遠才停下？（X 不會碰到滑輪。）' + GZ,
    r'Block X (2.0 kg) on a rough horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging block Y (1.0 kg). The bottom of Y is 0.60 m above the ground, as shown. X experiences a constant friction of 2.0 N when it moves. The system is released from rest and Y stays on the ground after landing. How much further does X slide after Y lands before it stops? (X does not reach the pulley.)' + GE,
    M_(s2), [M_(h, 2), M_(s2 + h), M_(s2 / 2)],
    r'着地前：$a=\dfrac{9.81-2.0}{3.0}=%s$ m s$^{-2}$，$v^2=2(%s)(0.60)=%s$ m$^2$ s$^{-2}$。着地後繩變鬆，X 只受摩擦力：減速度 $=\dfrac{2.0}{2.0}=1.0$ m s$^{-2}$，$s=\dfrac{v^2}{2(1.0)}=%s$ m。%s m 是由開始計的總距離。' % (sf(a1), sf(a1), sf(v2), sf(s2), sf(s2 + h)),
    r'Before landing: $a=\dfrac{9.81-2.0}{3.0}=%s$ m s$^{-2}$, $v^2=2(%s)(0.60)=%s$ m$^2$ s$^{-2}$. After landing the string goes slack and X is acted on by friction only: deceleration $=\dfrac{2.0}{2.0}=1.0$ m s$^{-2}$, $s=\dfrac{v^2}{2(1.0)}=%s$ m. %s m is the total distance from the start.' % (sf(a1), sf(a1), sf(v2), sf(s2), sf(s2 + h)),
    **figs(tabfig, [('X', '2.0 kg')], ('Y', '1.0 kg'), h='0.60 m', surf='rough')))

# PM31 難：由速度求較重物體的質量
m, tt, vv = 0.50, 2.0, 3.0
a = vv / tt
Mh = m * (g + a) / (g - a)
Q.append(mc(3,
    r'兩個物體以輕繩跨過固定的光滑輕滑輪懸掛，較輕的一個質量為 0.50 kg。系統由靜止釋放，2.0 s 後兩個物體的速率為 3.0 m s$^{-1}$。較重的物體的質量是多少？' + GZ,
    r'Two objects hang from a light string over a fixed smooth light pulley. The lighter one has a mass of 0.50 kg. The system is released from rest and after 2.0 s the speed of the objects is 3.0 m s$^{-1}$. What is the mass of the heavier object?' + GE,
    KG(Mh), [KG(m * g / (g - a)), KG(m * (g + a) / g), KG(m * (g - a) / (g + a))],
    r'$a=\dfrac{3.0}{2.0}=1.5$ m s$^{-2}$。輕物：$T=0.50(9.81+1.5)$；重物：$Mg-T=M(1.5)$，$M=\dfrac{0.50(9.81+1.5)}{9.81-1.5}=%s$ kg。%s kg 漏了輕物的加速度；%s kg 把重物當作靜止（$Mg=T$）；%s kg 是把公式倒轉了（得出的質量比 0.50 kg 還小）。' % (sf(Mh), sf(m * g / (g - a)), sf(m * (g + a) / g), sf(m * (g - a) / (g + a))),
    r'$a=\dfrac{3.0}{2.0}=1.5$ m s$^{-2}$. Lighter object: $T=0.50(9.81+1.5)$; heavier object: $Mg-T=M(1.5)$, $M=\dfrac{0.50(9.81+1.5)}{9.81-1.5}=%s$ kg. %s kg ignores the acceleration of the lighter object; %s kg treats the heavier object as at rest ($Mg=T$); %s kg inverts the ratio (giving a mass less than 0.50 kg).' % (sf(Mh), sf(m * g / (g - a)), sf(m * (g + a) / g), sf(m * (g - a) / (g + a)))))

# PM32 難：v-t 圖（較輕物體）
_let = nl()
_good = vt_panel([(0, 0), (1.0, 0.85), (2.2, -0.77)])
_bad = [vt_panel([(0, 0), (1.0, 0.85), (2.3, 0.85)]), vt_panel([(0, 0), (1.0, 0.85), (1.9, 0), (2.3, 0)]),
        vt_panel([(0, 0), (1.0, 0.85), (1.6, 1.35)])]
_wz = ['較重物體着地後以勻速上升：誤以為不受力（其實仍受重量）', '速度減至零後便停留不動：忽略了物體其後會因重量而下落',
       '較重物體着地後仍繼續加速上升：誤以為繩仍然拉着它']
_we = ['rising at constant velocity after the landing: wrongly assumes no force acts (its weight still acts)',
       'staying at rest once $v$ reaches zero: ignores that the object then falls under its weight',
       'still speeding up after the landing: wrongly assumes the string still pulls it']
_ol = [l for l in 'ABCD' if l != _let]
_wz = '；'.join('%s：%s' % (l, w_) for l, w_ in zip(_ol, _wz)) + '。'
_we = '; '.join('%s: %s' % (l, w_) for l, w_ in zip(_ol, _we)) + '.'
_bad.insert('ABCD'.index(_let), _good)
Q.append({'kind': 'MC', 'diff': 3, 'topic': T,
          'zh': r'兩個質量不同的物體以輕繩跨過固定的光滑輕滑輪懸掛，由靜止釋放。一段時間後，較重的物體着地並停在地上；較輕的物體在着地前一直沒有碰到滑輪。取向上為正，以下哪幅線圖最能表示較輕的物體的速度 $v$ 隨時間 $t$ 的變化？（忽略空氣阻力）',
          'en': r'Two objects of different masses hang from a light string over a fixed smooth light pulley and are released from rest. After some time the heavier object hits the ground and stays there; the lighter object never reaches the pulley. Taking upwards as positive, which graph best shows how the velocity $v$ of the lighter object varies with time $t$? (Neglect air resistance.)',
          'fig': opt4(_bad), 'opts': ['A', 'B', 'C', 'D'], 'optfig': True, 'answer': _let,
          'why_zh': r'着地前：較輕的物體以小於 $g$ 的加速度向上加速，$v$ 均勻增加。着地後繩變鬆，較輕的物體只受重量，加速度為 $g$ 向下：$v$ 以較大的斜率（量值 $g$）均勻減少，到零後繼續變為負值（物體下落）。所以線圖先上升，再以更陡的斜率下降並穿過時間軸。' + _wz,
          'why_en': r'Before the landing the lighter object accelerates upwards with an acceleration less than $g$, so $v$ increases uniformly. After the landing the string goes slack and the lighter object is acted on by its weight only, so its acceleration is $g$ downwards: $v$ decreases uniformly with a steeper slope (magnitude $g$), passes zero and becomes negative (the object falls). So the graph rises, then falls with a steeper slope and crosses the time axis. ' + _we})

# PM33 難：由力感應器讀數求懸掛質量
M, Tt = 0.90, 2.0
a = Tt / M
m = Tt / (g - a)
Q.append(mc(3,
    r'一輛 0.90 kg 的小車（連力感應器）放在光滑水平跑道上，以輕繩跨過光滑滑輪連接一個懸掛的砝碼架。系統由靜止釋放後，力感應器量得繩的張力為 2.0 N。砝碼架及砝碼的總質量是多少？' + GZ,
    r'A 0.90 kg trolley (including a force sensor) on a smooth horizontal runway is connected by a light string over a smooth pulley to a hanging hanger. After the system is released from rest, the force sensor reads a tension of 2.0 N. What is the total mass of the hanger and slotted masses?' + GE,
    KG(m), [KG(Tt / g), KG(Tt / (g + a)), KG(2 * Tt / g)],
    r'小車：$a=\dfrac{2.0}{0.90}=%s$ m s$^{-2}$。砝碼架：$mg-2.0=ma$，$m=\dfrac{2.0}{9.81-%s}=%s$ kg。%s kg 是當作 $T=mg$；%s kg 把加速度方向弄錯。' % (sf(a), sf(a), sf(m), sf(Tt / g), sf(Tt / (g + a))),
    r'Trolley: $a=\dfrac{2.0}{0.90}=%s$ m s$^{-2}$. Hanger: $mg-2.0=ma$, $m=\dfrac{2.0}{9.81-%s}=%s$ kg. %s kg assumes $T=mg$; %s kg takes the wrong direction of acceleration.' % (sf(a), sf(a), sf(m), sf(Tt / g), sf(Tt / (g + a)))))

# =====================================================================
# MC 斜面（17）
# =====================================================================
T = 'incline'

# IM1 易：光滑斜面 + 懸掛物，靜止，求懸掛質量
M, th = 3.0, 30
m = M * S(th)
Q.append(mc(1,
    r'一個 3.0 kg 的方塊 P 放在一個與水平成 $30^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過斜面頂端的光滑滑輪，連接懸掛着的方塊 Q，如圖所示。系統保持靜止。Q 的質量是多少？',
    r'A 3.0 kg block P on a smooth plane inclined at $30^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top of the plane to a hanging block Q, as shown. The system stays at rest. What is the mass of Q?',
    KG(m, 2), ['3.0 kg', KG(M * C(th)), KG(M * Tn(th))],
    r'Q 靜止：$T=m_Qg$；P 沿斜面靜止：$T=3.0g\sin30^\circ$。所以 $m_Q=3.0\sin30^\circ=1.5$ kg。%s kg 是錯用 $\cos30^\circ$；3.0 kg 是以為整個重量都沿斜面。' % sf(M * C(th)),
    r'Q at rest: $T=m_Qg$; P at rest along the plane: $T=3.0g\sin30^\circ$. Hence $m_Q=3.0\sin30^\circ=1.5$ kg. %s kg wrongly uses $\cos30^\circ$; 3.0 kg assumes the whole weight acts along the plane.' % sf(M * C(th)),
    **figs(incfig, 30, ('P', '3.0 kg'), ('Q', ''), alab=r'$30^\circ$')))

# IM2 易：玩具車靜止，求張力
M, th = 4.0, 25
Tt = M * g * S(th)
Q.append(mc(1,
    r'一輛 4.0 kg 的玩具車放在一條與水平成 $25^\circ$ 的光滑斜板上，以一條與斜板平行的輕繩跨過頂端的光滑滑輪連接一個懸掛重物，玩具車保持靜止。繩的張力是多少？' + GZ,
    r'A 4.0 kg toy car on a smooth ramp inclined at $25^\circ$ to the horizontal is connected by a light string, parallel to the ramp, over a smooth pulley at the top to a hanging mass. The toy car stays at rest. What is the tension in the string?' + GE,
    N(Tt), [N(M * g * C(th)), N(M * g), N(M * g * Tn(th))],
    r'沿斜面：$T=mg\sin25^\circ=4.0\times9.81\times\sin25^\circ=%s$ N。%s N 是用了 $\cos$（那是垂直於斜面的分量）；%s N 是用了 $\tan$。' % (sf(Tt), sf(M * g * C(th)), sf(M * g * Tn(th))),
    r'Along the ramp: $T=mg\sin25^\circ=4.0\times9.81\times\sin25^\circ=%s$ N. %s N uses $\cos$ (the component perpendicular to the ramp); %s N uses $\tan$.' % (sf(Tt), sf(M * g * C(th)), sf(M * g * Tn(th)))))

# IM3 易：判斷題
Q.append(mc(1,
    r'一個質量為 $M$ 的方塊放在與水平成 $\theta$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個懸掛物體。系統由靜止釋放後，方塊沿斜面向上加速。以下哪些陳述是正確的？\par (1) 斜面施於方塊的法向反作用力等於 $Mg\cos\theta$。\par (2) 懸掛物體的加速度小於 $g$。\par (3) 繩的張力等於懸掛物體的重量。',
    r'A block of mass $M$ on a smooth plane inclined at $\theta$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging object. After the system is released from rest, the block accelerates up the plane. Which of the following statements are correct?\par (1) The normal reaction exerted by the plane on the block equals $Mg\cos\theta$.\par (2) The acceleration of the hanging object is less than $g$.\par (3) The tension in the string equals the weight of the hanging object.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 對：繩平行於斜面，垂直於斜面方向只有 $R$ 和 $Mg\cos\theta$，兩者平衡。(2) 對：繩向上拉懸掛物體，$a<g$。(3) 錯：懸掛物體向下加速，張力小於它的重量。',
    r'(1) Correct: the string is parallel to the plane, so perpendicular to the plane only $R$ and $Mg\cos\theta$ act and they balance. (2) Correct: the string pulls the hanging object upwards, so $a<g$. (3) Wrong: the hanging object accelerates downwards, so the tension is less than its weight.'))

# IM4 易：法向反作用力
M, th = 3.0, 35
R = M * g * C(th)
Q.append(mc(1,
    r'一個 3.0 kg 的方塊放在與水平成 $35^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個懸掛物體。斜面施於方塊的法向反作用力是多少？' + GZ,
    r'A 3.0 kg block on a smooth plane inclined at $35^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging object. What is the normal reaction exerted by the plane on the block?' + GE,
    N(R), [N(M * g * S(th)), N(M * g), N(M * g / C(th))],
    r'繩平行於斜面，不影響垂直於斜面的力：$R=mg\cos35^\circ=%s$ N。不論系統是否加速，答案都一樣。%s N 是重量沿斜面的分量。' % (sf(R), sf(M * g * S(th))),
    r'The string is parallel to the plane and does not affect the forces perpendicular to it: $R=mg\cos35^\circ=%s$ N, whether or not the system accelerates. %s N is the component of the weight along the plane.' % (sf(R), sf(M * g * S(th)))))

# IM5 易：剪斷繩後的加速度
th = 25
a = g * S(th)
Q.append(mc(1,
    r'一個方塊放在與水平成 $25^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪連接一個懸掛物體，系統靜止。把繩剪斷，剪斷後一刻方塊的加速度量值是多少？' + GZ,
    r'A block on a smooth plane inclined at $25^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging object, and the system is at rest. The string is cut. What is the magnitude of the acceleration of the block just after the string is cut?' + GE,
    A(a), [A(g * C(th)), A(g), '0'],
    r'剪斷後方塊沿斜面只受 $mg\sin25^\circ$：$a=g\sin25^\circ=%s$ m s$^{-2}$，與質量無關。%s 是錯用 $\cos$；9.81 是自由下墜的加速度。' % (sf(a), sf(g * C(th))),
    r'After the cut, the only force along the plane is $mg\sin25^\circ$: $a=g\sin25^\circ=%s$ m s$^{-2}$, independent of mass. %s wrongly uses $\cos$; 9.81 is the free-fall acceleration.' % (sf(a), sf(g * C(th)))))

# ---------- 中 ----------
# IM6 中：光滑斜面 + 懸掛物，求加速度
M, m, th = 2.0, 2.0, 30
a = (m * g - M * g * S(th)) / (M + m)
Q.append(mc(2,
    r'一個 2.0 kg 的方塊 P 放在與水平成 $30^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個 2.0 kg 的懸掛方塊 Q，如圖所示。系統由靜止釋放後的加速度是多少？' + GZ,
    r'A 2.0 kg block P on a smooth plane inclined at $30^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging 2.0 kg block Q, as shown. What is the acceleration of the system after release from rest?' + GE,
    A(a), [A(m * g / (M + m)), A((m * g + M * g * S(th)) / (M + m)), A((m * g - M * g * C(th)) / (M + m))],
    r'整體：$2.0g-2.0g\sin30^\circ=(2.0+2.0)a$，$a=%s$ m s$^{-2}$。%s 漏了 P 重量沿斜面的分量；%s 把該分量的方向弄錯；%s 錯用 $\cos30^\circ$。' % (sf(a), sf(m * g / (M + m)), sf((m * g + M * g * S(th)) / (M + m)), sf((m * g - M * g * C(th)) / (M + m))),
    r'Whole system: $2.0g-2.0g\sin30^\circ=(2.0+2.0)a$, $a=%s$ m s$^{-2}$. %s ignores the component of P’s weight along the plane; %s takes that component in the wrong direction; %s wrongly uses $\cos30^\circ$.' % (sf(a), sf(m * g / (M + m)), sf((m * g + M * g * S(th)) / (M + m)), sf((m * g - M * g * C(th)) / (M + m))),
    **figs(incfig, 30, ('P', '2.0 kg'), ('Q', '2.0 kg'), alab=r'$30^\circ$')))

# IM7 中：判斷運動方向
M, m, th = 5.0, 2.0, 40
dn = M * g * S(th)
a = (dn - m * g) / (M + m)
Q.append(mc(2,
    r'一個 5.0 kg 的方塊放在與水平成 $40^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個 2.0 kg 的懸掛物體。系統由靜止釋放後，方塊怎樣運動？' + GZ,
    r'A 5.0 kg block on a smooth plane inclined at $40^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging 2.0 kg object. How does the block move after the system is released from rest?' + GE,
    (r'沿斜面向下加速，$a=$ %s' % A(a), r'accelerates down the plane, $a=$ %s' % A(a)),
    [(r'沿斜面向上加速，$a=$ %s' % A(a), r'accelerates up the plane, $a=$ %s' % A(a)),
     (r'沿斜面向下加速，$a=$ %s' % A((dn - m * g) / M), r'accelerates down the plane, $a=$ %s' % A((dn - m * g) / M)),
     (r'沿斜面向上加速，$a=$ %s' % A(m * g / (M + m)), r'accelerates up the plane, $a=$ %s' % A(m * g / (M + m)))],
    r'比較沿斜面的力：$5.0g\sin40^\circ=%s$ N $>2.0g=19.6$ N，所以方塊沿斜面向下滑。$a=\dfrac{%s-19.62}{5.0+2.0}=%s$ m s$^{-2}$。%s 只除以方塊的質量。' % (sf(dn), sf(dn), sf(a), sf((dn - m * g) / M)),
    r'Compare the forces along the plane: $5.0g\sin40^\circ=%s$ N $>2.0g=19.6$ N, so the block slides down. $a=\dfrac{%s-19.62}{5.0+2.0}=%s$ m s$^{-2}$. %s divides by the block’s mass only.' % (sf(dn), sf(dn), sf(a), sf((dn - m * g) / M))))

# IM8 中：粗糙斜面 + 懸掛
M, m, th, f = 2.0, 1.5, 20, 3.0
a = (m * g - M * g * S(th) - f) / (M + m)
Q.append(mc(2,
    r'一個 2.0 kg 的方塊放在與水平成 $20^\circ$ 的粗糙斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個 1.5 kg 的懸掛物體。系統由靜止釋放後，方塊沿斜面向上運動，所受摩擦力為 3.0 N。系統的加速度是多少？' + GZ,
    r'A 2.0 kg block on a rough plane inclined at $20^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging 1.5 kg object. After release from rest, the block moves up the plane and experiences a friction of 3.0 N. What is the acceleration of the system?' + GE,
    A(a), [A((m * g - M * g * S(th)) / (M + m)), A((m * g - M * g * S(th) + f) / (M + m)), A((m * g - M * g * S(th) - f) / M)],
    r'方塊向上，摩擦力沿斜面向下：$1.5g-2.0g\sin20^\circ-3.0=3.5a$，$a=%s$ m s$^{-2}$。%s 漏了摩擦力；%s 把摩擦力方向弄錯；%s 只除以方塊的質量。' % (sf(a), sf((m * g - M * g * S(th)) / (M + m)), sf((m * g - M * g * S(th) + f) / (M + m)), sf((m * g - M * g * S(th) - f) / M)),
    r'The block moves up, so friction acts down the plane: $1.5g-2.0g\sin20^\circ-3.0=3.5a$, $a=%s$ m s$^{-2}$. %s ignores friction; %s takes friction in the wrong direction; %s divides by the block’s mass only.' % (sf(a), sf((m * g - M * g * S(th)) / (M + m)), sf((m * g - M * g * S(th) + f) / (M + m)), sf((m * g - M * g * S(th) - f) / M)),
    **figs(incfig, 20, ('', '2.0 kg'), ('', '1.5 kg'), alab=r'$20^\circ$', surf='rinc')))

# IM9 中：勻速向上，求摩擦力
M, m, th = 6.0, 4.0, 30
f = m * g - M * g * S(th)
Q.append(mc(2,
    r'一個 6.0 kg 的箱子放在與水平成 $30^\circ$ 的粗糙斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個 4.0 kg 的懸掛物體。箱子沿斜面以勻速度向上運動。斜面施於箱子的摩擦力是多少？' + GZ,
    r'A 6.0 kg box on a rough plane inclined at $30^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging 4.0 kg object. The box moves up the plane at constant velocity. What is the friction exerted by the plane on the box?' + GE,
    N(f), ['0 N', N(M * g * S(th)), N(m * g)],
    r'勻速度：$T=4.0g=39.24$ N；箱子沿斜面：$T=6.0g\sin30^\circ+f$，$f=39.24-29.43=%s$ N。%s N 是重量沿斜面的分量；%s N 是張力。' % (sf(f), sf(M * g * S(th)), sf(m * g)),
    r'Constant velocity: $T=4.0g=39.24$ N; along the plane for the box: $T=6.0g\sin30^\circ+f$, $f=39.24-29.43=%s$ N. %s N is the component of weight along the plane; %s N is the tension.' % (sf(f), sf(M * g * S(th)), sf(m * g))))

# IM10 中：沿光滑斜面滑下的時間
th, d = 20, 1.5
a = g * S(th)
t = math.sqrt(2 * d / a)
Q.append(mc(2,
    r'一個方塊在一個與水平成 $20^\circ$ 的光滑斜面頂部由靜止釋放，沿斜面滑下 1.5 m 到達底部。所需時間是多少？' + GZ,
    r'A block is released from rest at the top of a smooth plane inclined at $20^\circ$ to the horizontal and slides 1.5 m down the plane to the bottom. How long does it take?' + GE,
    SEC(t), [SEC(math.sqrt(2 * d / g)), SEC(math.sqrt(2 * d / (g * C(th)))), SEC(math.sqrt(d / a))],
    r'$a=g\sin20^\circ=%s$ m s$^{-2}$；$1.5=\frac12at^2$，$t=%s$ s。%s s 是當作自由下墜；%s s 錯用 $\cos20^\circ$；%s s 漏了 $\frac12$。' % (sf(a), sf(t), sf(math.sqrt(2 * d / g)), sf(math.sqrt(2 * d / (g * C(th)))), sf(math.sqrt(d / a))),
    r'$a=g\sin20^\circ=%s$ m s$^{-2}$; $1.5=\frac12at^2$, $t=%s$ s. %s s assumes free fall; %s s wrongly uses $\cos20^\circ$; %s s omits the $\frac12$.' % (sf(a), sf(t), sf(math.sqrt(2 * d / g)), sf(math.sqrt(2 * d / (g * C(th)))), sf(math.sqrt(d / a)))))

# IM11 中：沿粗糙斜面上滑的距離
m, th, f, u = 1.5, 12, 1.8, 2.5
dec = g * S(th) + f / m
sd = u ** 2 / (2 * dec)
Q.append(mc(2,
    r'一個 1.5 kg 的方塊以 2.5 m s$^{-1}$ 的初速沿一個與水平成 $12^\circ$ 的粗糙斜面向上滑，所受摩擦力為 1.8 N。方塊沿斜面向上滑行多遠才瞬時靜止？' + GZ,
    r'A 1.5 kg block slides up a rough plane inclined at $12^\circ$ to the horizontal with an initial speed of 2.5 m s$^{-1}$. The friction on it is 1.8 N. How far up the plane does the block slide before it momentarily stops?' + GE,
    M_(sd), [M_(u ** 2 / (2 * g * S(th))), M_(u ** 2 / (2 * (g * S(th) - f / m))), M_(u ** 2 / (2 * g))],
    r'向上滑時重量分量和摩擦力都沿斜面向下：減速度 $=9.81\sin12^\circ+\dfrac{1.8}{1.5}=%s$ m s$^{-2}$；$0=2.5^2-2(%s)s$，$s=%s$ m。%s m 漏了摩擦力；%s m 把摩擦力方向弄錯；%s m 是當作豎直上拋。' % (sf(dec), sf(dec), sf(sd), sf(u ** 2 / (2 * g * S(th))), sf(u ** 2 / (2 * (g * S(th) - f / m))), sf(u ** 2 / (2 * g))),
    r'Moving up, both the weight component and friction act down the plane: deceleration $=9.81\sin12^\circ+\dfrac{1.8}{1.5}=%s$ m s$^{-2}$; $0=2.5^2-2(%s)s$, $s=%s$ m. %s m ignores friction; %s m takes friction in the wrong direction; %s m treats the motion as vertical projection.' % (sf(dec), sf(dec), sf(sd), sf(u ** 2 / (2 * g * S(th))), sf(u ** 2 / (2 * (g * S(th) - f / m))), sf(u ** 2 / (2 * g)))))

# IM12 中：水平頂面 + 斜面
mA, mB, th = 1.0, 2.0, 35
a = mB * g * S(th) / (mA + mB)
Tt = mA * a
Q.append(mc(2,
    r'方塊 A（1.0 kg）放在光滑的水平頂面上，以輕繩跨過角上的光滑滑輪，連接放在與水平成 $35^\circ$ 的光滑斜面上的方塊 B（2.0 kg），如圖所示。系統由靜止釋放後，繩的張力是多少？' + GZ,
    r'Block A (1.0 kg) on a smooth horizontal top surface is connected by a light string over a smooth pulley at the corner to block B (2.0 kg) on a smooth plane inclined at $35^\circ$ to the horizontal, as shown. What is the tension in the string after the system is released from rest?' + GE,
    N(Tt), [N(mB * g * S(th)), N(mB * g * C(th)), N(mB * g * S(th) / 2)],
    r'整體：$2.0g\sin35^\circ=(1.0+2.0)a$，$a=%s$ m s$^{-2}$；隔離 A：$T=1.0a=%s$ N。%s N 是 B 重量沿斜面的分量（當作 B 靜止）；%s N 錯用 $\cos$。' % (sf(a), sf(Tt), sf(mB * g * S(th)), sf(mB * g * C(th))),
    r'Whole system: $2.0g\sin35^\circ=(1.0+2.0)a$, $a=%s$ m s$^{-2}$; isolate A: $T=1.0a=%s$ N. %s N is the component of B’s weight along the plane (as if B were at rest); %s N wrongly uses $\cos$.' % (sf(a), sf(Tt), sf(mB * g * S(th)), sf(mB * g * C(th))),
    **figs(hzinc, 35, ('A', '1.0 kg'), ('B', '2.0 kg'))))

# IM13 中：符號式
Q.append(mc(2,
    r'一個質量為 $m$ 的方塊放在與水平成 $\theta$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑輕滑輪，連接另一個質量同為 $m$ 的懸掛物體。系統由靜止釋放後的加速度量值是多少？（$g$ 為重力加速度）',
    r'A block of mass $m$ on a smooth plane inclined at $\theta$ to the horizontal is connected by a light string, parallel to the plane, over a smooth light pulley at the top to a hanging object also of mass $m$. What is the magnitude of the acceleration of the system after release from rest? ($g$ is the acceleration due to gravity.)',
    r'$\dfrac{g(1-\sin\theta)}{2}$', [r'$g(1-\sin\theta)$', r'$\dfrac{g(1-\cos\theta)}{2}$', r'$\dfrac{g(1+\sin\theta)}{2}$'],
    r'整體：$mg-mg\sin\theta=2ma$，$a=\dfrac{g(1-\sin\theta)}{2}$。$g(1-\sin\theta)$ 漏了總質量是 $2m$；$\cos\theta$ 是垂直於斜面的分量；$1+\sin\theta$ 把重量分量的方向弄錯。',
    r'Whole system: $mg-mg\sin\theta=2ma$, $a=\dfrac{g(1-\sin\theta)}{2}$. $g(1-\sin\theta)$ forgets that the total mass is $2m$; $\cos\theta$ gives the component perpendicular to the plane; $1+\sin\theta$ takes the weight component in the wrong direction.'))

# ---------- 難 ----------
# IM14 難：雙斜面楔
m1, m2, a1, a2 = 1.0, 1.0, 30, 60
a = (m2 * g * S(a2) - m1 * g * S(a1)) / (m1 + m2)
Q.append(mc(3,
    r'一個固定的楔有兩個光滑斜面，分別與水平成 $30^\circ$ 和 $60^\circ$。兩個各 1.0 kg 的方塊 A 和 B 放在兩個斜面上，以一條與斜面平行的輕繩跨過楔頂的光滑輕滑輪相連，如圖所示。系統由靜止釋放後的加速度量值是多少？' + GZ,
    r'A fixed wedge has two smooth faces inclined at $30^\circ$ and $60^\circ$ to the horizontal. Two blocks A and B, each of 1.0 kg, on the two faces are joined by a light string parallel to the faces passing over a smooth light pulley at the top of the wedge, as shown. What is the magnitude of the acceleration of the system after release from rest?' + GE,
    A(a), ['0', A(2 * a), A(g / 2)],
    r'沿繩方向：$1.0g\sin60^\circ-1.0g\sin30^\circ=(1.0+1.0)a$，$a=%s$ m s$^{-2}$，B 沿斜面向下。兩個方塊質量相同，但重量沿斜面的分量不同，所以不是 0；%s 漏了除以總質量 2.0 kg。' % (sf(a), sf(2 * a)),
    r'Along the string: $1.0g\sin60^\circ-1.0g\sin30^\circ=(1.0+1.0)a$, $a=%s$ m s$^{-2}$, with B moving down its face. The masses are equal but their weight components along the faces differ, so the answer is not 0; %s forgets to divide by the total mass 2.0 kg.' % (sf(a), sf(2 * a)),
    **figs(wedge, 30, 60, ('A', '1.0 kg'), ('B', '1.0 kg'))))

# IM15 難：所需的懸掛質量
M, th, a = 1.5, 25, 0.80
m = M * (g * S(th) + a) / (g - a)
Q.append(mc(3,
    r'一個 1.5 kg 的方塊放在與水平成 $25^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個懸掛物體。若要方塊由靜止開始以 0.80 m s$^{-2}$ 的加速度沿斜面向上運動，懸掛物體的質量應是多少？' + GZ,
    r'A 1.5 kg block on a smooth plane inclined at $25^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging object. For the block to accelerate up the plane from rest at 0.80 m s$^{-2}$, what should the mass of the hanging object be?' + GE,
    KG(m), [KG(M * (g * S(th) + a) / g), KG(M * S(th)), KG(M * g * S(th) / (g - a))],
    r'方塊：$T-1.5g\sin25^\circ=1.5(0.80)$，$T=%s$ N。懸掛物體：$mg-T=m(0.80)$，$m=\dfrac{%s}{9.81-0.80}=%s$ kg。%s kg 是當作 $T=mg$；%s kg 是只令系統平衡；%s kg 漏了方塊加速所需的力。' % (sf(M * (g * S(th) + a)), sf(M * (g * S(th) + a)), sf(m), sf(M * (g * S(th) + a) / g), sf(M * S(th)), sf(M * g * S(th) / (g - a))),
    r'Block: $T-1.5g\sin25^\circ=1.5(0.80)$, $T=%s$ N. Hanging object: $mg-T=m(0.80)$, $m=\dfrac{%s}{9.81-0.80}=%s$ kg. %s kg assumes $T=mg$; %s kg only balances the system; %s kg leaves out the force needed to accelerate the block.' % (sf(M * (g * S(th) + a)), sf(M * (g * S(th) + a)), sf(m), sf(M * (g * S(th) + a) / g), sf(M * S(th)), sf(M * g * S(th) / (g - a)))))

# IM16 難：粗糙斜面上靜止的最大懸掛質量
M, th, fm = 5.0, 30, 10.0
mmax = (M * g * S(th) + fm) / g
mmin = (M * g * S(th) - fm) / g
Q.append(mc(3,
    r'一個 5.0 kg 的方塊放在與水平成 $30^\circ$ 的粗糙斜面上，方塊與斜面之間的最大摩擦力為 10 N。方塊以一條與斜面平行的輕繩跨過頂端的光滑滑輪連接一個懸掛物體。若方塊要保持靜止，懸掛物體的質量最大是多少？' + GZ,
    r'A 5.0 kg block rests on a rough plane inclined at $30^\circ$ to the horizontal. The maximum friction between the block and the plane is 10 N. The block is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging object. For the block to stay at rest, what is the maximum mass of the hanging object?' + GE,
    KG(mmax), [KG(M * S(th), 2), KG(mmin), KG((M * g * C(th) + fm) / g)],
    r'懸掛物體最重時，方塊剛要向上滑，最大摩擦力沿斜面向下：$mg=5.0g\sin30^\circ+10$，$m=%s$ kg。%s kg 是方塊剛要向下滑時（摩擦力向上）的最小值；2.5 kg 是無摩擦時的值；%s kg 錯用 $\cos$。' % (sf(mmax), sf(mmin), sf((M * g * C(th) + fm) / g)),
    r'At the maximum hanging mass the block is about to slide up, so the maximum friction acts down the plane: $mg=5.0g\sin30^\circ+10$, $m=%s$ kg. %s kg is the minimum value, when the block is about to slide down (friction up the plane); 2.5 kg is the value without friction; %s kg wrongly uses $\cos$.' % (sf(mmax), sf(mmin), sf((M * g * C(th) + fm) / g))))

# IM17 難：斜面變陡
Q.append(mc(3,
    r'一個方塊放在光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑輕滑輪，連接一個較重的懸掛物體。系統由靜止釋放後，方塊沿斜面向上加速。若把斜面調得較陡（方塊仍沿斜面向上加速），系統的加速度量值和繩的張力會怎樣改變？',
    r'A block on a smooth plane is connected by a light string, parallel to the plane, over a smooth light pulley at the top to a heavier hanging object. After release from rest, the block accelerates up the plane. If the plane is made steeper (and the block still accelerates up the plane), how do the magnitude of the acceleration of the system and the tension in the string change?',
    ('加速度減少；張力增加', 'acceleration decreases; tension increases'),
    [('加速度減少；張力減少', 'acceleration decreases; tension decreases'),
     ('加速度增加；張力增加', 'acceleration increases; tension increases'),
     ('加速度減少；張力不變', 'acceleration decreases; tension unchanged')],
    r'$a=\dfrac{(m-M\sin\theta)g}{M+m}$：$\theta$ 增加，$\sin\theta$ 增加，$a$ 減少。懸掛物體：$T=m(g-a)$，$a$ 減少所以 $T$ 增加。',
    r'$a=\dfrac{(m-M\sin\theta)g}{M+m}$: as $\theta$ increases, $\sin\theta$ increases and $a$ decreases. Hanging object: $T=m(g-a)$, so as $a$ decreases $T$ increases.'))

# =====================================================================
# SQ 滑輪（20）
# =====================================================================
T = 'pulley'

# PS1 易
M, m = 0.75, 0.25
a = m * g / (M + m)
Tt = M * a
Q.append(sq(1,
    r'一輛 0.75 kg 的小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪，連接一個 0.25 kg 的砝碼，如圖所示。系統由靜止釋放。' + GZ,
    r'A 0.75 kg trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the table edge to a 0.25 kg mass, as shown. The system is released from rest.' + GE,
    [P(2, 2, r'寫出砝碼被釋放後所受的兩個力，並指出哪一個較大。', r'Name the two forces acting on the mass after release and state which one is larger.',
       r'重量（向下）及繩的張力（向上）(1)；重量較大，因為砝碼向下加速 (1)', r'Weight (downwards) and tension in the string (upwards) (1); the weight is larger because the mass accelerates downwards (1)', '1+1'),
     P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$0.25\times9.81=(0.75+0.25)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.25\times9.81=(0.75+0.25)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'$T=0.75a$ (1M) $=%s$ N (1A)' % sf(Tt), r'$T=0.75a$ (1M) $=%s$ N (1A)' % sf(Tt), '1M+1A')],
    **figs(tabfig, [('', '0.75 kg')], ('', '0.25 kg'))))

# PS2 易
m1, m2 = 0.90, 0.60
a = (m1 - m2) * g / (m1 + m2)
Tt = m2 * (g + a)
Q.append(sq(1,
    r'物體 A（0.90 kg）和 B（0.60 kg）以一條輕繩跨過固定的光滑輕滑輪懸掛，如圖所示。系統由靜止釋放。' + GZ,
    r'Objects A (0.90 kg) and B (0.60 kg) hang from a light string over a fixed smooth light pulley, as shown. The system is released from rest.' + GE,
    [P(2, 2, r'求 A 的加速度。', r'Find the acceleration of A.',
       r'$(0.90-0.60)\times9.81=(0.90+0.60)a$ (1M)；$a=%s$ m s$^{-2}$，向下 (1A)' % sf(a), r'$(0.90-0.60)\times9.81=(0.90+0.60)a$ (1M); $a=%s$ m s$^{-2}$ downwards (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'B：$T-0.60\times9.81=0.60a$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'B: $T-0.60\times9.81=0.60a$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A')],
    **figs(atwood, ('A', '0.90 kg'), ('B', '0.60 kg'), y1=-2.4, y2=-1.7)))

# PS3 易
m, F = 30.0, 330.0
W = m * g
a = (F - W) / m
Q.append(sq(1,
    r'一名工人用一條跨過固定光滑滑輪的輕繩把一個 30 kg 的木箱豎直吊起，他豎直向下拉繩的力為 $F$，如圖所示。' + GZ,
    r'A worker raises a 30 kg crate vertically with a light rope over a fixed smooth pulley. He pulls the rope vertically downwards with a force $F$, as shown.' + GE,
    [P(2, 2, r'若木箱以勻速度上升，求 $F$。', r'If the crate rises at constant velocity, find $F$.',
       r'合力為零：$F=T=mg$ (1M) $=%s$ N (1A)' % sf(W), r'Net force is zero: $F=T=mg$ (1M) $=%s$ N (1A)' % sf(W), '1M+1A'),
     P(2, 2, r'一名同學說：「木箱正在上升，所以繩的張力一定大於木箱的重量。」解釋為何這說法不正確。',
       r'A classmate says, ‘The crate is rising, so the tension in the rope must be greater than the weight of the crate.’ Explain why this statement is incorrect.',
       r'木箱以勻速度運動，加速度為零 (1)；按牛頓第一定律，合力為零，所以張力等於重量 (1)', r'The crate moves at constant velocity, so its acceleration is zero (1); by Newton’s first law the net force is zero, so the tension equals the weight (1)', '1+1'),
     P(2, 2, r'工人把 $F$ 增至 330 N。求木箱的加速度。', r'The worker increases $F$ to 330 N. Find the acceleration of the crate.',
       r'$330-%s=30a$ (1M)；$a=%s$ m s$^{-2}$，向上 (1A)' % (sf(W), sf(a)), r'$330-%s=30a$ (1M); $a=%s$ m s$^{-2}$ upwards (1A)' % (sf(W), sf(a)), '1M+1A')],
    **figs(atwood, ('', '30 kg'), None, y1=-2.0, hand='$F$')))

# PS4 易
M, m, fm = 1.8, 0.35, 5.5
f = m * g
mn = fm / g
Q.append(sq(1,
    r'一個 1.8 kg 的木塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪，連接一個載有砝碼的砝碼架，砝碼架和砝碼的總質量為 0.35 kg，如圖所示。系統保持靜止。' + GZ,
    r'A 1.8 kg wooden block on a rough horizontal table is connected by a light string over a smooth pulley at the table edge to a hanger carrying slotted masses. The total mass of the hanger and slotted masses is 0.35 kg, as shown. The system stays at rest.' + GE,
    [P(2, 2, r'求桌面施於木塊的摩擦力的量值。', r'Find the magnitude of the friction exerted by the table on the block.',
       r'$T=0.35\times9.81$ (1M)；摩擦力 $=T=%s$ N (1A)' % sf(f), r'$T=0.35\times9.81$ (1M); friction $=T=%s$ N (1A)' % sf(f), '1M+1A'),
     P(1, 2, r'摩擦力的方向是怎樣的？說明原因。', r'What is the direction of the friction? Give a reason.',
       r'向左（背離滑輪），因為繩把木塊拉向滑輪，摩擦力阻止這個運動趨勢 (1)', r'To the left (away from the pulley), because the string pulls the block towards the pulley and friction opposes this tendency to move (1)', '1'),
     P(2, 2, r'木塊與桌面之間的最大摩擦力為 5.5 N。最少要在砝碼架上再加多少質量，木塊才會開始移動？',
       r'The maximum friction between the block and the table is 5.5 N. What is the minimum extra mass that must be added to the hanger for the block to start moving?',
       r'總質量 $=\dfrac{5.5}{9.81}=%s$ kg (1M)；要再加 $%s-0.35=%s$ kg (1A)' % (sf(mn), sf(mn), sf(mn - m)),
       r'Total mass $=\dfrac{5.5}{9.81}=%s$ kg (1M); extra mass $=%s-0.35=%s$ kg (1A)' % (sf(mn), sf(mn), sf(mn - m)), '1M+1A')],
    **figs(tabfig, [('', '1.8 kg')], ('', '0.35 kg'), surf='rough')))

# PS5 易
M, m, h = 1.0, 0.20, 0.40
a = m * g / (M + m)
t = math.sqrt(2 * h / a)
Q.append(sq(1,
    r'小車 X（1.0 kg）放在光滑水平桌面上，以輕繩跨過桌邊的光滑滑輪連接砝碼 Y（0.20 kg）。Y 的底部離地面 0.40 m，如圖所示。系統由靜止釋放。桌面足夠長，X 不會碰到滑輪。' + GZ,
    r'Trolley X (1.0 kg) on a smooth horizontal table is connected by a light string over a smooth pulley at the table edge to a mass Y (0.20 kg). The bottom of Y is 0.40 m above the ground, as shown. The system is released from rest. The table is long enough that X does not reach the pulley.' + GE,
    [P(2, 2, r'求 X 的加速度。', r'Find the acceleration of X.',
       r'$0.20\times9.81=(1.0+0.20)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.20\times9.81=(1.0+0.20)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求 Y 着地所需的時間。', r'Find the time taken for Y to reach the ground.',
       r'$0.40=\frac12(%s)t^2$ (1M)；$t=%s$ s (1A)' % (sf(a), sf(t)), r'$0.40=\frac12(%s)t^2$ (1M); $t=%s$ s (1A)' % (sf(a), sf(t)), '1M+1A'),
     P(1, 2, r'描述 Y 着地後 X 的運動，並說明原因。', r'Describe the motion of X after Y reaches the ground and give a reason.',
       r'X 以勻速度繼續運動，因為繩變鬆，X 所受水平合力為零 (1)', r'X moves on at constant velocity because the string goes slack and there is no net horizontal force on X (1)', '1')],
    **figs(tabfig, [('X', '1.0 kg')], ('Y', '0.20 kg'), h='0.40 m')))

# PS6 易：實驗
m1, m2, d, t = 0.55, 0.45, 1.20, 1.62
am = 2 * d / t ** 2
at = (m1 - m2) * g / (m1 + m2)
Q.append(sq(1,
    r'一名學生用圖示裝置研究兩個懸掛物體的運動：質量為 0.55 kg 和 0.45 kg 的兩個圓柱以輕繩跨過一個固定的滑輪懸掛。他把 0.55 kg 的圓柱按住，然後放手。' + GZ,
    r'A student uses the set-up shown to study the motion of two hanging objects: two cylinders of masses 0.55 kg and 0.45 kg hang from a light string over a fixed pulley. He holds the 0.55 kg cylinder and then releases it.' + GE,
    [P(3, 4, r'只用米尺和秒錶，描述他怎樣量度 0.55 kg 圓柱的加速度。', r'Using only a metre rule and a stop-watch, describe how he can measure the acceleration of the 0.55 kg cylinder.',
       r'用米尺量度圓柱由靜止下降到地面的距離 $s$ (1)；用秒錶量度下降所需的時間 $t$，重複幾次取平均值 (1)；用 $s=\frac12at^2$，$a=\dfrac{2s}{t^2}$ (1)',
       r'Measure the distance $s$ the cylinder falls from rest to the ground with the metre rule (1); measure the time $t$ of the fall with the stop-watch and repeat to take an average (1); use $s=\frac12at^2$, $a=\dfrac{2s}{t^2}$ (1)', '1+1+1'),
     P(2, 2, r'圓柱由靜止下降 1.20 m，平均需時 1.62 s。求量得的加速度，並與理論值比較。', r'The cylinder falls 1.20 m from rest in an average time of 1.62 s. Find the measured acceleration and compare it with the theoretical value.',
       r'$a=\dfrac{2(1.20)}{1.62^2}=%s$ m s$^{-2}$ (1A)；理論值 $=\dfrac{0.10\times9.81}{1.00}=%s$ m s$^{-2}$，量得的值較小 (1A)' % (sf(am), sf(at)),
       r'$a=\dfrac{2(1.20)}{1.62^2}=%s$ m s$^{-2}$ (1A); theoretical value $=\dfrac{0.10\times9.81}{1.00}=%s$ m s$^{-2}$, so the measured value is smaller (1A)' % (sf(am), sf(at)), '1A+1A'),
     P(1, 2, r'提出一個量得的加速度較小的原因。', r'Suggest one reason why the measured acceleration is smaller.',
       r'滑輪軸有摩擦／空氣阻力／滑輪有質量（任何一項）(1)', r'Friction at the pulley axle / air resistance / the pulley is not light (any one) (1)', '1')],
    **figs(atwood, ('', '0.55 kg'), ('', '0.45 kg'), y1=-2.3, y2=-1.7)))

# ---------- 中 ----------
# PS7 中：數據表
ms = [0.05, 0.10, 0.15, 0.20]
gx = 9.65
avs = ['0.48', '0.97', '1.45', '1.93']
av = [float(x) for x in avs]
gest = av[-1] * 1.0 / ms[-1]
_rows_zh = [(r'懸掛質量 $m$ / kg', ['0.05', '0.10', '0.15', '0.20']), (r'加速度 $a$ / m s$^{-2}$', avs)]
_rows_en = [(r'hanging mass $m$ / kg', ['0.05', '0.10', '0.15', '0.20']), (r'acceleration $a$ / m s$^{-2}$', avs)]
Q.append(sq(2,
    r'一名學生把小車放在已補償摩擦的跑道上，以輕繩跨過光滑滑輪連接砝碼架。每次把有槽砝碼由小車移到砝碼架上，使懸掛質量 $m$ 改變，而小車、砝碼架和所有砝碼的總質量保持為 1.0 kg。下表是他的結果。',
    r'A student places a trolley on a friction-compensated runway and connects it by a light string over a smooth pulley to a hanger. Each time, he moves slotted masses from the trolley to the hanger so that the hanging mass $m$ changes, while the total mass of the trolley, hanger and all slotted masses stays at 1.0 kg. The table shows his results.',
    [P(2, 3, r'以 $m$ 及 $g$ 寫出 $a$ 的表達式，並解釋為何要保持總質量不變。', r'Write an expression for $a$ in terms of $m$ and $g$, and explain why the total mass is kept constant.',
       r'$a=\dfrac{mg}{1.0}$ (1)；總質量不變，$a$ 便只隨懸掛的重量（即合力）改變，$a$ 與 $m$ 成正比 (1)', r'$a=\dfrac{mg}{1.0}$ (1); with the total mass constant, $a$ changes only with the hanging weight (the net force), so $a$ is directly proportional to $m$ (1)', '1+1'),
     P(2, 2, r'用 $m=0.20$ kg 的結果估算 $g$ 的值。', r'Use the result for $m=0.20$ kg to estimate the value of $g$.',
       r'$g=\dfrac{a\times1.0}{m}=\dfrac{%s}{0.20}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (avs[-1], sf(gest)), r'$g=\dfrac{a\times1.0}{m}=\dfrac{%s}{0.20}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (avs[-1], sf(gest)), '1M+1A'),
     P(1, 2, r'估算值小於 9.81 m s$^{-2}$。提出一個可能的原因。', r'The estimate is smaller than 9.81 m s$^{-2}$. Suggest one possible reason.',
       r'滑輪有摩擦或有質量／摩擦補償不足／空氣阻力（任何一項）(1)', r'The pulley has friction or mass / friction is not fully compensated / air resistance (any one) (1)', '1')],
    fig_zh=table(_rows_zh, hw=3.6, cw=1.2), fig_en=table(_rows_en, hw=3.9, cw=1.2)))

# PS8 中：兩邊懸掛
mP, mQ, mR = 0.60, 1.4, 1.0
a = (mR - mP) * g / (mP + mQ + mR)
TP = mP * (g + a)
TR = mR * (g - a)
Q.append(sq(2,
    r'方塊 Q（1.4 kg）放在光滑水平桌面上，左右各以輕繩跨過桌邊的光滑滑輪，連接懸掛着的方塊 P（0.60 kg）和 R（1.0 kg），如圖所示。系統由靜止釋放。' + GZ,
    r'Block Q (1.4 kg) on a smooth horizontal table is connected on each side by a light string over a smooth pulley at the table edge to hanging blocks P (0.60 kg) and R (1.0 kg), as shown. The system is released from rest.' + GE,
    [P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$(1.0-0.60)\times9.81=(0.60+1.4+1.0)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$(1.0-0.60)\times9.81=(0.60+1.4+1.0)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(3, 3, r'求兩條繩的張力。', r'Find the tensions in the two strings.',
       r'P：$T_P-0.60g=0.60a$ (1M)，$T_P=%s$ N (1A)；R：$1.0g-T_R=1.0a$，$T_R=%s$ N (1A)' % (sf(TP), sf(TR)),
       r'P: $T_P-0.60g=0.60a$ (1M), $T_P=%s$ N (1A); R: $1.0g-T_R=1.0a$, $T_R=%s$ N (1A)' % (sf(TP), sf(TR)), '1M+1A+1A'),
     P(2, 2, r'若把 P 換成一個 1.0 kg 的方塊，再由靜止釋放，預測系統的運動並解釋。', r'If P is replaced by a 1.0 kg block and the system is released from rest again, predict the motion of the system and explain.',
       r'兩邊重量相等，系統所受合力為零 (1)；系統保持靜止 (1)', r'The weights on both sides are equal, so the net force on the system is zero (1); the system stays at rest (1)', '1+1')],
    **figs(tabfig, [('Q', '1.4 kg')], ('R', '1.0 kg'), left=('P', '0.60 kg'))))

# PS9 中：兩輛小車
m1, m2, mh = 0.50, 0.70, 0.30
a = mh * g / (m1 + m2 + mh)
T1, T2 = m1 * a, (m1 + m2) * a
Q.append(sq(2,
    r'兩輛小車 P（0.50 kg）和 Q（0.70 kg）以輕繩相連，放在光滑水平桌面上。Q 以另一條輕繩跨過桌邊的光滑滑輪，連接一個 0.30 kg 的砝碼 R，如圖所示。系統由靜止釋放。' + GZ,
    r'Two trolleys P (0.50 kg) and Q (0.70 kg) on a smooth horizontal table are joined by a light string. Q is connected by another light string over a smooth pulley at the table edge to a 0.30 kg mass R, as shown. The system is released from rest.' + GE,
    [P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$0.30\times9.81=(0.50+0.70+0.30)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.30\times9.81=(0.50+0.70+0.30)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求連接 P 和 Q 的繩的張力，以及跨過滑輪的繩的張力。', r'Find the tension in the string joining P and Q and the tension in the string over the pulley.',
       r'$T_1=0.50a=%s$ N (1A)；$T_2=(0.50+0.70)a=%s$ N (1A)' % (sf(T1), sf(T2)), r'$T_1=0.50a=%s$ N (1A); $T_2=(0.50+0.70)a=%s$ N (1A)' % (sf(T1), sf(T2)), '1A+1A'),
     P(1, 2, r'解釋為何跨過滑輪的繩的張力較大。', r'Explain why the tension in the string over the pulley is larger.',
       r'跨過滑輪的繩要令 P 和 Q 兩輛小車一起加速，而 P、Q 之間的繩只令 P 加速；加速度相同，質量較大便需要較大的力 (1)', r'The string over the pulley accelerates both P and Q, but the string between them accelerates P only; with the same acceleration, a larger mass needs a larger force (1)', '1')],
    **figs(tabfig, [('P', '0.50 kg'), ('Q', '0.70 kg')], ('R', '0.30 kg'))))

# PS10 中：粗糙桌面 + 着地
M, m, f, h = 2.4, 1.2, 4.0, 0.75
a = (m * g - f) / (M + m)
v = math.sqrt(2 * a * h)
d2 = f / M
s2 = v ** 2 / (2 * d2)
Q.append(sq(2,
    r'方塊 X（2.4 kg）放在粗糙水平桌面上，以輕繩跨過桌邊的光滑滑輪連接懸掛着的方塊 Y（1.2 kg）。Y 的底部離地面 0.75 m，如圖所示。X 運動時受到 4.0 N 的恆定摩擦力。系統由靜止釋放，Y 着地後停在地上，X 不會碰到滑輪。' + GZ,
    r'Block X (2.4 kg) on a rough horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging block Y (1.2 kg). The bottom of Y is 0.75 m above the ground, as shown. X experiences a constant friction of 4.0 N when it moves. The system is released from rest; Y stays on the ground after landing and X does not reach the pulley.' + GE,
    [P(2, 2, r'求 Y 着地前系統的加速度。', r'Find the acceleration of the system before Y lands.',
       r'$1.2\times9.81-4.0=(2.4+1.2)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$1.2\times9.81-4.0=(2.4+1.2)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求 Y 剛着地時的速率。', r'Find the speed of Y just before it lands.',
       r'$v^2=2(%s)(0.75)$ (1M)；$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), r'$v^2=2(%s)(0.75)$ (1M); $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), '1M+1A'),
     P(2, 3, r'求 Y 着地後 X 再滑行的距離。', r'Find the further distance X slides after Y lands.',
       r'繩變鬆，減速度 $=\dfrac{4.0}{2.4}=%s$ m s$^{-2}$ (1M)；$s=\dfrac{v^2}{2(%s)}=%s$ m (1A)' % (sf(d2), sf(d2), sf(s2)),
       r'The string goes slack; deceleration $=\dfrac{4.0}{2.4}=%s$ m s$^{-2}$ (1M); $s=\dfrac{v^2}{2(%s)}=%s$ m (1A)' % (sf(d2), sf(d2), sf(s2)), '1M+1A')],
    **figs(tabfig, [('X', '2.4 kg')], ('Y', '1.2 kg'), h='0.75 m', surf='rough')))

# PS11 中：舞台佈景與沙包
m1, m2, h = 14.0, 10.0, 1.2
a = (m1 - m2) * g / (m1 + m2)
Tt = m2 * (g + a)
t = math.sqrt(2 * h / a)
Q.append(sq(2,
    r'在一個舞台上，一塊 14 kg 的佈景板 A 和一個 10 kg 的沙包 B 以一條跨過固定光滑滑輪的輕繩相連。起初 A 被拉住，底部在舞台地面之上 1.2 m，如圖所示。工作人員放手後，A 由靜止開始下降。' + GZ,
    r'On a stage, a 14 kg scenery panel A and a 10 kg sandbag B are joined by a light rope over a fixed smooth pulley. At first A is held with its bottom 1.2 m above the stage floor, as shown. When the crew member lets go, A starts to descend from rest.' + GE,
    [P(2, 2, r'求 A 的加速度。', r'Find the acceleration of A.',
       r'$(14-10)\times9.81=(14+10)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$(14-10)\times9.81=(14+10)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the rope.',
       r'B：$T-10g=10a$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'B: $T-10g=10a$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A'),
     P(2, 2, r'求 A 到達舞台地面所需的時間。', r'Find the time taken for A to reach the stage floor.',
       r'$1.2=\frac12(%s)t^2$ (1M)；$t=%s$ s (1A)' % (sf(a), sf(t)), r'$1.2=\frac12(%s)t^2$ (1M); $t=%s$ s (1A)' % (sf(a), sf(t)), '1M+1A')],
    **figs(atwood, ('A', '14 kg'), ('B', '10 kg'), y1=-2.2, y2=-1.4, h='1.2 m', hside=-1, ns=True)))

# PS12 中：騎碼
m0, dm, d = 0.20, 0.020, 0.30
a = dm * g / (2 * m0 + dm)
v = math.sqrt(2 * a * d)
Q.append(sq(2,
    r'兩個各 0.20 kg 的圓柱 A 和 B 以輕繩跨過固定的光滑輕滑輪懸掛。把一個 0.020 kg 的騎碼放在 B 上，然後由靜止釋放。B 下降 0.30 m 後穿過一個固定的金屬環，騎碼被環截住並留在環上，B 則繼續穿過環。' + GZ,
    r'Two cylinders A and B, each of 0.20 kg, hang from a light string over a fixed smooth light pulley. A 0.020 kg rider is placed on B and the system is released from rest. After B has descended 0.30 m, it passes through a fixed metal ring, which catches the rider; B continues through the ring.' + GE,
    [P(2, 2, r'求騎碼被截住前系統的加速度。', r'Find the acceleration of the system before the rider is caught.',
       r'$0.020\times9.81=(0.20+0.20+0.020)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.020\times9.81=(0.20+0.20+0.020)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求騎碼被截住時 B 的速率。', r'Find the speed of B when the rider is caught.',
       r'$v^2=2(%s)(0.30)$ (1M)；$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), r'$v^2=2(%s)(0.30)$ (1M); $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), '1M+1A'),
     P(2, 2, r'描述騎碼被截住後 B 的運動，並解釋。', r'Describe the motion of B after the rider is caught and explain.',
       r'兩邊重量相等，合力為零 (1)；B 以 %s m s$^{-1}$ 的勻速度繼續下降 (1)' % sf(v), r'The weights on both sides are equal, so the net force is zero (1); B continues downwards at a constant velocity of %s m s$^{-1}$ (1)' % sf(v), '1+1')]))

# PS13 中：懸掛滑輪的鏈
m1, m2 = 3.0, 1.0
a = (m1 - m2) * g / (m1 + m2)
Tt = 2 * m1 * m2 * g / (m1 + m2)
Q.append(sq(2,
    r'一個光滑輕滑輪以一條短鏈掛在天花板下。物體 A（3.0 kg）和 B（1.0 kg）以一條跨過滑輪的輕繩懸掛，然後由靜止釋放。' + GZ,
    r'A smooth light pulley hangs from a ceiling by a short chain. Objects A (3.0 kg) and B (1.0 kg) hang from a light string passing over the pulley and are released from rest.' + GE,
    [P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'$a=\dfrac{(3.0-1.0)\times9.81}{4.0}=%s$ m s$^{-2}$ (1M)；$T=1.0(9.81+a)=%s$ N (1A)' % (sf(a), sf(Tt)), r'$a=\dfrac{(3.0-1.0)\times9.81}{4.0}=%s$ m s$^{-2}$ (1M); $T=1.0(9.81+a)=%s$ N (1A)' % (sf(a), sf(Tt)), '1M+1A'),
     P(2, 2, r'求鏈的張力。', r'Find the tension in the chain.',
       r'滑輪是輕的，鏈拉力平衡繩兩邊向下的拉力：$2T$ (1M) $=%s$ N (1A)' % sf(2 * Tt), r'The pulley is light, so the chain balances the two downward pulls of the string: $2T$ (1M) $=%s$ N (1A)' % sf(2 * Tt), '1M+1A'),
     P(2, 3, r'一名學生以為鏈的張力等於 A 和 B 的總重量 %s N。解釋為何鏈的張力較小。' % sf((m1 + m2) * g), r'A student thinks that the tension in the chain equals the total weight of A and B, %s N. Explain why the tension in the chain is smaller.' % sf((m1 + m2) * g),
       r'A 向下加速、B 向上加速，但 A 的質量較大，兩物體整體有向下的合力 (1)；所以向上的支持力 $2T$ 小於總重量 (1)', r'A accelerates downwards and B upwards, but A is heavier, so the two objects together have a net downward force (1); hence the upward support $2T$ is less than the total weight (1)', '1+1')],
    **figs(atwood, ('A', '3.0 kg'), ('B', '1.0 kg'), y1=-2.4, y2=-1.7)))

# PS14 中：站在磅上拉繩
mp, mb, a = 60.0, 15.0, 0.80
Tt = mb * (g + a)
R = mp * g - Tt
Q.append(sq(2,
    r'一名 60 kg 的人站在一個磅上，以一條跨過固定光滑滑輪的輕繩把一個 15 kg 的箱子吊起，他拉繩的方向豎直向下。箱子以 0.80 m s$^{-2}$ 的加速度上升。' + GZ,
    r'A 60 kg person stands on a weighing scale and raises a 15 kg box with a light rope over a fixed smooth pulley, pulling the rope vertically downwards. The box rises with an acceleration of 0.80 m s$^{-2}$.' + GE,
    [P(2, 2, r'求繩的張力。', r'Find the tension in the rope.',
       r'$T-15g=15(0.80)$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'$T-15g=15(0.80)$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A'),
     P(2, 2, r'求磅的讀數（即磅施於人的法向反作用力）。', r'Find the reading of the scale (the normal reaction exerted by the scale on the person).',
       r'人靜止：$R+T=60g$ (1M)；$R=%s$ N (1A)' % sf(R), r'The person is at rest: $R+T=60g$ (1M); $R=%s$ N (1A)' % sf(R), '1M+1A'),
     P(1, 2, r'解釋為何讀數小於這個人沒有拉繩時的讀數。', r'Explain why the reading is less than when the person is not pulling the rope.',
       r'繩以張力 $T$ 向上拉人，分擔了部分重量，所以磅施於人的力較小 (1)', r'The rope pulls the person upwards with tension $T$, supporting part of the weight, so the scale pushes on the person with a smaller force (1)', '1')]))

# PS15 難：力感應器數據
M = 0.50
Ws = [0.50, 1.0, 1.5]
Tv = [M * w / (M + w / g) for w in Ws]
W4 = 2.0
m4 = W4 / g
a4 = W4 / (M + m4)
T4 = M * a4
_r_zh = [(r'砝碼架總重量 $W$ / N', ['0.50', '1.0', '1.5', '2.0']), (r'張力 $T$ / N', [sf(x) for x in Tv] + ['?'])]
_r_en = [(r'total weight of hanger $W$ / N', ['0.50', '1.0', '1.5', '2.0']), (r'tension $T$ / N', [sf(x) for x in Tv] + ['?'])]
Q.append(sq(3,
    r'一名學生把一輛 0.50 kg 的小車（連力感應器）放在光滑水平跑道上，以輕繩跨過光滑滑輪連接砝碼架。力感應器量度小車加速時繩的張力 $T$。他改變砝碼架及砝碼的總重量 $W$，重複實驗，結果如下表。' + GZ,
    r'A student places a 0.50 kg trolley (including a force sensor) on a smooth horizontal runway and connects it by a light string over a smooth pulley to a hanger. The force sensor measures the tension $T$ in the string while the trolley accelerates. He changes the total weight $W$ of the hanger and slotted masses and repeats the experiment. The results are shown in the table.' + GE,
    [P(3, 4, r'計算 $W=2.0$ N 時 $T$ 的預期值。', r'Calculate the expected value of $T$ when $W=2.0$ N.',
       r'砝碼架質量 $=\dfrac{2.0}{9.81}=%s$ kg (1M)；$a=\dfrac{2.0}{0.50+%s}=%s$ m s$^{-2}$ (1M)；$T=0.50a=%s$ N (1A)' % (sf(m4), sf(m4), sf(a4), sf(T4)),
       r'Mass of hanger $=\dfrac{2.0}{9.81}=%s$ kg (1M); $a=\dfrac{2.0}{0.50+%s}=%s$ m s$^{-2}$ (1M); $T=0.50a=%s$ N (1A)' % (sf(m4), sf(m4), sf(a4), sf(T4)), '1M+1M+1A'),
     P(2, 2, r'解釋為何每次 $T$ 都小於 $W$。', r'Explain why $T$ is always less than $W$.',
       r'砝碼架向下加速 (1)，所以它所受的合力 $W-T$ 向下，$T<W$ (1)', r'The hanger accelerates downwards (1), so the net force on it, $W-T$, is downwards and $T<W$ (1)', '1+1'),
     P(2, 3, r'若把 $W$ 增至非常大，$T$ 會趨近哪一個值？解釋你的答案。', r'If $W$ is made very large, what value does $T$ approach? Explain your answer.',
       r'$W$ 很大時，系統加速度趨近 $g$ (1)；$T=0.50a$ 趨近 $0.50\times9.81=%s$ N (1)' % sf(M * g), r'When $W$ is very large, the acceleration of the system approaches $g$ (1); $T=0.50a$ approaches $0.50\times9.81=%s$ N (1)' % sf(M * g), '1+1')],
    fig_zh=table(_r_zh, hw=3.6, cw=1.15), fig_en=table(_r_en, hw=4.3, cw=1.15)))

# PS16 中：由加速度求摩擦力
M, m, a = 1.5, 0.50, 1.80
Tt = m * (g - a)
f = Tt - M * a
Q.append(sq(2,
    r'一輛 1.5 kg 的小車放在水平跑道上，以輕繩跨過光滑滑輪連接一個 0.50 kg 的砝碼架。系統由靜止釋放後，量得小車的加速度為 1.80 m s$^{-2}$。' + GZ,
    r'A 1.5 kg trolley on a horizontal runway is connected by a light string over a smooth pulley to a 0.50 kg hanger. After the system is released from rest, the acceleration of the trolley is measured to be 1.80 m s$^{-2}$.' + GE,
    [P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'砝碼架：$0.50g-T=0.50(1.80)$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'Hanger: $0.50g-T=0.50(1.80)$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A'),
     P(2, 2, r'求小車所受的摩擦力。', r'Find the friction acting on the trolley.',
       r'小車：$T-f=1.5(1.80)$ (1M)；$f=%s$ N (1A)' % sf(f), r'Trolley: $T-f=1.5(1.80)$ (1M); $f=%s$ N (1A)' % sf(f), '1M+1A'),
     P(2, 3, r'描述怎樣調整跑道以補償這個摩擦力。', r'Describe how the runway can be adjusted to compensate for this friction.',
       r'拆去砝碼架，把跑道沒有滑輪的一端稍為墊高 (1)；調校傾斜度，直至把小車輕推一下後，小車沿跑道以勻速度運動（例如紙帶上的點距相等）(1)',
       r'Remove the hanger and raise the end of the runway away from the pulley slightly (1); adjust the tilt until the trolley, after a gentle push, moves down the runway at constant velocity (e.g. equally spaced dots on the ticker tape) (1)', '1+1')]))

# PS17 難：重物着地後輕物再上升
m1, m2, h = 1.6, 1.0, 0.80
a = (m1 - m2) * g / (m1 + m2)
v = math.sqrt(2 * a * h)
up = v ** 2 / (2 * g)
Q.append(sq(3,
    r'物體 A（1.6 kg）和 B（1.0 kg）以輕繩跨過固定的光滑輕滑輪懸掛。起初 A 被按住，底部離地面 0.80 m，B 在地面上，繩拉緊，如圖所示。放手後 A 下降，着地後停在地上；B 不會碰到滑輪。忽略空氣阻力。' + GZ,
    r'Objects A (1.6 kg) and B (1.0 kg) hang from a light string over a fixed smooth light pulley. At first A is held with its bottom 0.80 m above the ground, B is on the ground and the string is taut, as shown. When released, A descends and stays on the ground after landing; B does not reach the pulley. Neglect air resistance.' + GE,
    [P(2, 2, r'求 A 着地前的加速度。', r'Find the acceleration of A before it lands.',
       r'$(1.6-1.0)\times9.81=(1.6+1.0)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$(1.6-1.0)\times9.81=(1.6+1.0)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求 A 剛着地時的速率。', r'Find the speed of A just before it lands.',
       r'$v^2=2(%s)(0.80)$ (1M)；$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), r'$v^2=2(%s)(0.80)$ (1M); $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), '1M+1A'),
     P(3, 4, r'求 B 離地面的最大高度。', r'Find the maximum height of B above the ground.',
       r'A 着地時 B 已上升 0.80 m；之後繩變鬆，B 以 $g$ 減速 (1M)；再上升 $\dfrac{v^2}{2g}=%s$ m (1M)；最大高度 $=0.80+%s=%s$ m (1A)' % (sf(up), sf(up), sf(h + up)),
       r'When A lands, B has risen 0.80 m; then the string goes slack and B decelerates at $g$ (1M); further rise $=\dfrac{v^2}{2g}=%s$ m (1M); maximum height $=0.80+%s=%s$ m (1A)' % (sf(up), sf(up), sf(h + up)), '1M+1M+1A')],
    **figs(atwood, ('A', '1.6 kg'), ('B', '1.0 kg'), y1=-1.6, y2=-3.0, h='0.80 m', hside=-1, ns=True, yfloor=-3.72)))

# PS18 難：兩邊懸掛 + 粗糙桌面
mP, mQ, mR, f = 0.50, 2.0, 1.5, 3.0
a = ((mR - mP) * g - f) / (mP + mQ + mR)
TP = mP * (g + a)
TR = mR * (g - a)
Q.append(sq(3,
    r'方塊 Q（2.0 kg）放在粗糙水平桌面上，左右各以輕繩跨過桌邊的光滑滑輪，連接懸掛着的方塊 P（0.50 kg）和 R（1.5 kg），如圖所示。Q 運動時受到 3.0 N 的摩擦力。系統由靜止釋放。' + GZ,
    r'Block Q (2.0 kg) on a rough horizontal table is connected on each side by a light string over a smooth pulley at the table edge to hanging blocks P (0.50 kg) and R (1.5 kg), as shown. Q experiences a friction of 3.0 N when it moves. The system is released from rest.' + GE,
    [P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$1.5g-0.50g-3.0=(0.50+2.0+1.5)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$1.5g-0.50g-3.0=(0.50+2.0+1.5)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 3, r'求兩條繩的張力。', r'Find the tensions in the two strings.',
       r'$T_P=0.50(g+a)=%s$ N (1A)；$T_R=1.5(g-a)=%s$ N (1A)' % (sf(TP), sf(TR)), r'$T_P=0.50(g+a)=%s$ N (1A); $T_R=1.5(g-a)=%s$ N (1A)' % (sf(TP), sf(TR)), '1A+1A'),
     P(2, 3, r'若 Q 與桌面之間的最大摩擦力為 12 N，系統由靜止釋放後會否移動？解釋你的答案。', r'If the maximum friction between Q and the table were 12 N, would the system move after release from rest? Explain your answer.',
       r'兩邊重量之差 $=1.0\times9.81=9.81$ N，小於最大摩擦力 12 N (1)；所以系統保持靜止（摩擦力只需 9.81 N）(1)', r'The difference in the hanging weights is $1.0\times9.81=9.81$ N, which is less than the maximum friction of 12 N (1); so the system stays at rest (friction only needs to be 9.81 N) (1)', '1+1')],
    **figs(tabfig, [('Q', '2.0 kg')], ('R', '1.5 kg'), left=('P', '0.50 kg'), surf='rough')))

# PS19 難：逆向求質量
mL, d, t = 0.40, 0.90, 1.2
a = 2 * d / t ** 2
Tt = mL * (g + a)
MH = Tt / (g - a)
Q.append(sq(3,
    r'兩個物體以輕繩跨過固定的光滑輕滑輪懸掛，較輕的物體質量為 0.40 kg。系統由靜止釋放，較重的物體在 1.2 s 內下降 0.90 m。' + GZ,
    r'Two objects hang from a light string over a fixed smooth light pulley. The lighter object has a mass of 0.40 kg. The system is released from rest and the heavier object descends 0.90 m in 1.2 s.' + GE,
    [P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$0.90=\frac12a(1.2)^2$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.90=\frac12a(1.2)^2$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'較輕物體：$T-0.40g=0.40a$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'Lighter object: $T-0.40g=0.40a$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A'),
     P(2, 2, r'求較重的物體的質量。', r'Find the mass of the heavier object.',
       r'$Mg-T=Ma$ (1M)；$M=\dfrac{T}{g-a}=%s$ kg (1A)' % sf(MH), r'$Mg-T=Ma$ (1M); $M=\dfrac{T}{g-a}=%s$ kg (1A)' % sf(MH), '1M+1A')]))


# PS20 中：v-t 圖吊起木箱
def vtlift(L):
    xs, ys = 0.55, 1.2   # 每 s、每 m/s 的長度
    b = PIC + r'\draw[->] (0,0) -- (%.2f,0) node[right] {$t$ / s};' % (8.2 * xs)
    b += r'\draw[->] (0,0) -- (0,%.2f) node[above] {$v$ / m s$^{-1}$};' % (2.0 * ys)
    pts = [(0, 0), (2.0, 1.5), (6.0, 1.5), (7.5, 0)]
    b += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (x * xs, y * ys) for x, y in pts) + ';'
    for tt in (2.0, 6.0, 7.5):
        b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,%.3f);' % (tt * xs, tt * xs, 1.5 * ys if tt < 7 else 0)
        b += r'\node[below] at (%.3f,0) {%s};' % (tt * xs, sf(tt, 2))
    b += r'\node[below left] at (0,0) {0};'
    b += r'\draw[dashed,gray] (0,%.3f) -- (%.3f,%.3f); \node[left] at (0,%.3f) {1.5};' % (1.5 * ys, 2.0 * xs, 1.5 * ys, 1.5 * ys)
    return b + END


m = 50.0
a1, a3 = 1.5 / 2.0, 1.5 / 1.5
T1, T2, T3 = m * (g + a1), m * g, m * (g - a3)
Q.append(sq(2,
    r'一部馬達以一條跨過固定光滑滑輪的輕鋼纜，把一個 50 kg 的木箱由地面豎直吊起。下圖顯示木箱的速度 $v$ 隨時間 $t$ 的變化。' + GZ,
    r'A motor raises a 50 kg crate vertically from the ground using a light steel cable over a fixed smooth pulley. The graph shows how the velocity $v$ of the crate varies with time $t$.' + GE,
    [P(2, 2, r'求首 2.0 s 內鋼纜的張力。', r'Find the tension in the cable during the first 2.0 s.',
       r'$a=\dfrac{1.5}{2.0}=0.75$ m s$^{-2}$；$T-50g=50(0.75)$ (1M)；$T=%s$ N (1A)' % sf(T1), r'$a=\dfrac{1.5}{2.0}=0.75$ m s$^{-2}$; $T-50g=50(0.75)$ (1M); $T=%s$ N (1A)' % sf(T1), '1M+1A'),
     P(1, 1, r'求 $t=2.0$ s 至 $t=6.0$ s 期間鋼纜的張力。', r'Find the tension in the cable from $t=2.0$ s to $t=6.0$ s.',
       r'勻速度，$T=50g=%s$ N (1A)' % sf(T2), r'Constant velocity, $T=50g=%s$ N (1A)' % sf(T2), '1A'),
     P(2, 2, r'求最後 1.5 s 內鋼纜的張力。', r'Find the tension in the cable during the last 1.5 s.',
       r'減速度 $=\dfrac{1.5}{1.5}=1.0$ m s$^{-2}$；$50g-T=50(1.0)$ (1M)；$T=%s$ N (1A)' % sf(T3), r'Deceleration $=\dfrac{1.5}{1.5}=1.0$ m s$^{-2}$; $50g-T=50(1.0)$ (1M); $T=%s$ N (1A)' % sf(T3), '1M+1A')],
    fig=vtlift('zh')))

# =====================================================================
# SQ 斜面（10）
# =====================================================================
T = 'incline'

# IS1 易
M, th = 2.5, 30
Tt = M * g * S(th)
mQ = M * S(th)
R = M * g * C(th)
Q.append(sq(1,
    r'一個 2.5 kg 的方塊 P 放在與水平成 $30^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接懸掛着的方塊 Q，如圖所示。系統保持靜止。' + GZ,
    r'A 2.5 kg block P on a smooth plane inclined at $30^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging block Q, as shown. The system stays at rest.' + GE,
    [P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'沿斜面：$T=2.5g\sin30^\circ$ (1M) $=%s$ N (1A)' % sf(Tt), r'Along the plane: $T=2.5g\sin30^\circ$ (1M) $=%s$ N (1A)' % sf(Tt), '1M+1A'),
     P(1, 2, r'求 Q 的質量。', r'Find the mass of Q.',
       r'$m_Qg=T$，$m_Q=%s$ kg (1A)' % sf(mQ), r'$m_Qg=T$, $m_Q=%s$ kg (1A)' % sf(mQ), '1A'),
     P(2, 2, r'求斜面施於 P 的法向反作用力。', r'Find the normal reaction exerted by the plane on P.',
       r'$R=2.5g\cos30^\circ$ (1M) $=%s$ N (1A)' % sf(R), r'$R=2.5g\cos30^\circ$ (1M) $=%s$ N (1A)' % sf(R), '1M+1A')],
    **figs(incfig, 30, ('P', '2.5 kg'), ('Q', ''), alab=r'$30^\circ$')))

# IS2 易：玩具車沿斜板滑下
th, d = 12, 0.80
a = g * S(th)
v = math.sqrt(2 * a * d)
Q.append(sq(1,
    r'一輛玩具車在一條與水平成 $12^\circ$ 的斜板頂部由靜止釋放，沿斜板滑下 0.80 m 到達底部。斜板的摩擦和空氣阻力可忽略。' + GZ,
    r'A toy car is released from rest at the top of a ramp inclined at $12^\circ$ to the horizontal and runs 0.80 m down the ramp to the bottom. Friction and air resistance are negligible.' + GE,
    [P(2, 2, r'求玩具車的加速度。', r'Find the acceleration of the toy car.',
       r'$ma=mg\sin12^\circ$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$ma=mg\sin12^\circ$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求玩具車到達底部時的速率。', r'Find the speed of the toy car at the bottom.',
       r'$v^2=2(%s)(0.80)$ (1M)；$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), r'$v^2=2(%s)(0.80)$ (1M); $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), '1M+1A'),
     P(2, 2, r'若改用一輛質量較大的同款玩具車，預測它的加速度，並解釋。', r'If a heavier toy car of the same design is used, predict its acceleration and explain.',
       r'加速度不變 (1)；$a=g\sin12^\circ$，沿斜面的力和質量按同一比例增加，$a$ 與質量無關 (1)', r'The acceleration is unchanged (1); $a=g\sin12^\circ$: the force along the ramp increases in the same proportion as the mass, so $a$ does not depend on mass (1)', '1+1')]))

# IS3 易
M, m, th = 1.5, 1.0, 20
a = (m * g - M * g * S(th)) / (M + m)
Tt = m * (g - a)
Q.append(sq(1,
    r'一個 1.5 kg 的方塊放在與水平成 $20^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個 1.0 kg 的懸掛物體，如圖所示。系統由靜止釋放。' + GZ,
    r'A 1.5 kg block on a smooth plane inclined at $20^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging 1.0 kg object, as shown. The system is released from rest.' + GE,
    [P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$1.0g-1.5g\sin20^\circ=(1.5+1.0)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$1.0g-1.5g\sin20^\circ=(1.5+1.0)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'懸掛物體：$1.0g-T=1.0a$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'Hanging object: $1.0g-T=1.0a$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A')],
    **figs(incfig, 20, ('', '1.5 kg'), ('', '1.0 kg'), alab=r'$20^\circ$')))

# ---------- 中 ----------
# IS4 中：粗糙斜面 + 着地速率
M, m, th, f, h = 3.0, 2.5, 25, 4.0, 1.0
a = (m * g - M * g * S(th) - f) / (M + m)
Tt = m * (g - a)
v = math.sqrt(2 * a * h)
Q.append(sq(2,
    r'方塊 P（3.0 kg）放在與水平成 $25^\circ$ 的粗糙斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接懸掛着的方塊 Q（2.5 kg）。Q 的底部離地面 1.0 m，如圖所示。P 運動時受到 4.0 N 的恆定摩擦力。系統由靜止釋放。' + GZ,
    r'Block P (3.0 kg) on a rough plane inclined at $25^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging block Q (2.5 kg). The bottom of Q is 1.0 m above the ground, as shown. P experiences a constant friction of 4.0 N when it moves. The system is released from rest.' + GE,
    [P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$2.5g-3.0g\sin25^\circ-4.0=(3.0+2.5)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$2.5g-3.0g\sin25^\circ-4.0=(3.0+2.5)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'Q：$2.5g-T=2.5a$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'Q: $2.5g-T=2.5a$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A'),
     P(2, 2, r'求 Q 剛着地時的速率。', r'Find the speed of Q just before it reaches the ground.',
       r'$v^2=2(%s)(1.0)$ (1M)；$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), r'$v^2=2(%s)(1.0)$ (1M); $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), '1M+1A')],
    **figs(incfig, 25, ('P', '3.0 kg'), ('Q', '2.5 kg'), alab=r'$25^\circ$', h='1.0 m', surf='rinc')))

# IS5 中：勻速下滑
M, m, th = 4.0, 1.2, 35
Tt = m * g
f = M * g * S(th) - Tt
an = f * 0 + (M * g * S(th) - f) / M
Q.append(sq(2,
    r'一個 4.0 kg 的箱子放在與水平成 $35^\circ$ 的粗糙斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個 1.2 kg 的懸掛物體，如圖所示。箱子沿斜面以勻速度向下滑，懸掛物體則以勻速度上升。' + GZ,
    r'A 4.0 kg box on a rough plane inclined at $35^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging 1.2 kg object, as shown. The box slides down the plane at constant velocity while the hanging object rises at constant velocity.' + GE,
    [P(1, 1, r'求繩的張力。', r'Find the tension in the string.',
       r'懸掛物體勻速：$T=1.2g=%s$ N (1A)' % sf(Tt), r'Hanging object at constant velocity: $T=1.2g=%s$ N (1A)' % sf(Tt), '1A'),
     P(3, 3, r'求斜面施於箱子的摩擦力的量值及方向。', r'Find the magnitude and direction of the friction exerted by the plane on the box.',
       r'沿斜面合力為零：$4.0g\sin35^\circ=T+f$ (1M)；$f=%s$ N (1A)；方向沿斜面向上（與運動方向相反）(1)' % sf(f),
       r'Net force along the plane is zero: $4.0g\sin35^\circ=T+f$ (1M); $f=%s$ N (1A); directed up the plane (opposite to the motion) (1)' % sf(f), '1M+1A+1'),
     P(2, 3, r'若箱子正在下滑時把繩剪斷，描述箱子之後的運動，並求它的加速度。（摩擦力不變）', r'If the string is cut while the box is sliding down, describe the subsequent motion of the box and find its acceleration. (The friction is unchanged.)',
       r'沿斜面向下的合力 $=4.0g\sin35^\circ-f=T$，箱子沿斜面向下加速 (1)；$a=\dfrac{1.2\times9.81}{4.0}=%s$ m s$^{-2}$ (1A)' % sf(an),
       r'The net force down the plane is $4.0g\sin35^\circ-f=T$, so the box accelerates down the plane (1); $a=\dfrac{1.2\times9.81}{4.0}=%s$ m s$^{-2}$ (1A)' % sf(an), '1+1A')],
    **figs(incfig, 35, ('', '4.0 kg'), ('', '1.2 kg'), alab=r'$35^\circ$', surf='rinc')))

# IS6 中：雙斜面楔
mA, mB, a1, a2 = 2.0, 1.5, 30, 50
FA, FB = mA * g * S(a1), mB * g * S(a2)
a = (FB - FA) / (mA + mB)
Tt = mA * (g * S(a1) + a)
Q.append(sq(2,
    r'一個固定的楔有兩個光滑斜面，分別與水平成 $30^\circ$ 和 $50^\circ$。方塊 A（2.0 kg）和 B（1.5 kg）放在兩個斜面上，以一條與斜面平行的輕繩跨過楔頂的光滑輕滑輪相連，如圖所示。系統由靜止釋放。' + GZ,
    r'A fixed wedge has two smooth faces inclined at $30^\circ$ and $50^\circ$ to the horizontal. Blocks A (2.0 kg) and B (1.5 kg) on the two faces are joined by a light string, parallel to the faces, over a smooth light pulley at the top of the wedge, as shown. The system is released from rest.' + GE,
    [P(2, 3, r'判斷 B 會沿斜面向上還是向下移動，並說明理由。', r'Determine whether B moves up or down its face, giving a reason.',
       r'沿斜面的重量分量：A：$2.0g\sin30^\circ=%s$ N；B：$1.5g\sin50^\circ=%s$ N (1)；B 的分量較大，B 沿斜面向下移動 (1)' % (sf(FA), sf(FB)),
       r'Weight components along the faces: A: $2.0g\sin30^\circ=%s$ N; B: $1.5g\sin50^\circ=%s$ N (1); B’s component is larger, so B moves down its face (1)' % (sf(FA), sf(FB)), '1+1'),
     P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$1.5g\sin50^\circ-2.0g\sin30^\circ=(2.0+1.5)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$1.5g\sin50^\circ-2.0g\sin30^\circ=(2.0+1.5)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'A：$T-2.0g\sin30^\circ=2.0a$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'A: $T-2.0g\sin30^\circ=2.0a$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A')],
    **figs(wedge, 30, 50, ('A', '2.0 kg'), ('B', '1.5 kg'))))

# IS7 中：雪橇模型
M, m, th = 1.2, 0.80, 18
a = (m * g - M * g * S(th)) / (M + m)
Tt = m * (g - a)
Q.append(sq(2,
    r'一個滑雪場拖索的模型中，一部 1.2 kg 的模型雪橇放在與水平成 $18^\circ$ 的光滑斜坡上，以一條與斜坡平行的輕繩跨過坡頂的光滑滑輪，連接一個 0.80 kg 的懸掛重物。系統由靜止釋放，雪橇沿斜坡向上加速。' + GZ,
    r'In a model of a ski tow, a 1.2 kg model sledge on a smooth slope inclined at $18^\circ$ to the horizontal is connected by a light string, parallel to the slope, over a smooth pulley at the top of the slope to a hanging 0.80 kg mass. The system is released from rest and the sledge accelerates up the slope.' + GE,
    [P(2, 2, r'求雪橇的加速度。', r'Find the acceleration of the sledge.',
       r'$0.80g-1.2g\sin18^\circ=(1.2+0.80)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.80g-1.2g\sin18^\circ=(1.2+0.80)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'重物：$0.80g-T=0.80a$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'Hanging mass: $0.80g-T=0.80a$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A'),
     P(2, 2, r'若把斜坡調得較陡，雪橇的加速度會怎樣改變？解釋你的答案。', r'If the slope is made steeper, how will the acceleration of the sledge change? Explain your answer.',
       r'加速度減少 (1)；雪橇重量沿斜坡的分量 $1.2g\sin\theta$ 增加，令系統所受的合力減少，而總質量不變 (1)', r'The acceleration decreases (1); the component of the sledge’s weight along the slope, $1.2g\sin\theta$, increases, so the net force on the system decreases while the total mass is unchanged (1)', '1+1')]))

# IS8 中：實驗求摩擦力
M, m, th = 0.60, 0.42, 25
f = m * g - M * g * S(th)
Q.append(sq(2,
    r'一名學生想找出一個木塊在粗糙斜板上滑動時所受的摩擦力。斜板與水平成 $25^\circ$。木塊以一條與斜板平行的輕繩跨過頂端的光滑滑輪連接砝碼架。他改變砝碼架上的砝碼，直至把木塊沿斜板向上輕推一下後，木塊以勻速度向上運動。' + GZ,
    r'A student wants to find the friction acting on a wooden block sliding on a rough ramp inclined at $25^\circ$ to the horizontal. The block is connected by a light string, parallel to the ramp, over a smooth pulley at the top to a hanger. He changes the slotted masses on the hanger until the block, after a gentle push up the ramp, moves up the ramp at constant velocity.' + GE,
    [P(2, 3, r'建議一個方法，判斷木塊是否以勻速度運動。', r'Suggest a method to check whether the block moves at constant velocity.',
       r'把紙帶連接木塊，穿過打點計時器 (1)；若紙帶上相鄰兩點的距離相等，便是勻速度 (1)（或：用兩個光閘量度木塊經過兩處的速率是否相同）',
       r'Attach a ticker tape to the block and pass it through a ticker-tape timer (1); if the spacing between adjacent dots is uniform, the velocity is constant (1) (or: use two light gates to check that the speeds at two positions are equal)', '1+1'),
     P(2, 2, r'木塊的質量為 0.60 kg，砝碼架及砝碼的總質量為 0.42 kg。求木塊所受的摩擦力。', r'The mass of the block is 0.60 kg and the total mass of the hanger and slotted masses is 0.42 kg. Find the friction acting on the block.',
       r'勻速度：$T=0.42g$；$T=0.60g\sin25^\circ+f$ (1M)；$f=%s$ N (1A)' % sf(f), r'Constant velocity: $T=0.42g$; $T=0.60g\sin25^\circ+f$ (1M); $f=%s$ N (1A)' % sf(f), '1M+1A'),
     P(1, 2, r'為何要先把木塊輕推一下？', r'Why is the block given a gentle push first?',
       r'開始移動所需克服的（靜）摩擦力較大；推一下令木塊先動起來，才能量度滑動時的摩擦力 (1)', r'The (static) friction to be overcome to start the block moving is larger; the push starts the block moving so that the friction during sliding can be measured (1)', '1')]))

# ---------- 難 ----------
# IS9 難：保持靜止的懸掛質量範圍
M, th, fm = 4.0, 30, 8.0
mn = (M * g * S(th) - fm) / g
mx = (M * g * S(th) + fm) / g
Q.append(sq(3,
    r'一個 4.0 kg 的方塊放在與水平成 $30^\circ$ 的粗糙斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個質量為 $m$ 的懸掛物體。方塊與斜面之間的最大摩擦力為 8.0 N。' + GZ,
    r'A 4.0 kg block on a rough plane inclined at $30^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging object of mass $m$. The maximum friction between the block and the plane is 8.0 N.' + GE,
    [P(2, 2, r'求令方塊保持靜止的 $m$ 的最小值。', r'Find the minimum value of $m$ for the block to stay at rest.',
       r'方塊剛要向下滑，摩擦力沿斜面向上：$mg+8.0=4.0g\sin30^\circ$ (1M)；$m=%s$ kg (1A)' % sf(mn), r'The block is about to slide down, so friction acts up the plane: $mg+8.0=4.0g\sin30^\circ$ (1M); $m=%s$ kg (1A)' % sf(mn), '1M+1A'),
     P(2, 2, r'求令方塊保持靜止的 $m$ 的最大值。', r'Find the maximum value of $m$ for the block to stay at rest.',
       r'方塊剛要向上滑，摩擦力沿斜面向下：$mg=4.0g\sin30^\circ+8.0$ (1M)；$m=%s$ kg (1A)' % sf(mx), r'The block is about to slide up, so friction acts down the plane: $mg=4.0g\sin30^\circ+8.0$ (1M); $m=%s$ kg (1A)' % sf(mx), '1M+1A'),
     P(2, 3, r'當 $m=2.0$ kg 時，求摩擦力的量值，並解釋它的方向。', r'When $m=2.0$ kg, find the magnitude of the friction and explain its direction.',
       r'$T=2.0g=19.62$ N，恰好等於 $4.0g\sin30^\circ=19.62$ N，所以摩擦力為零 (1)；方塊沒有滑動的趨勢，因此不需要摩擦力 (1)',
       r'$T=2.0g=19.62$ N, exactly equal to $4.0g\sin30^\circ=19.62$ N, so the friction is zero (1); the block has no tendency to slide, so no friction is needed (1)', '1+1')],
    **figs(incfig, 30, ('', '4.0 kg'), ('', '$m$'), alab=r'$30^\circ$', surf='rinc')))

# IS10 難：由位移及時間求懸掛質量
M, th, d, t = 1.2, 30, 0.60, 0.80
a = 2 * d / t ** 2
Tt = M * (g * S(th) + a)
m = Tt / (g - a)
Q.append(sq(3,
    r'一個 1.2 kg 的方塊放在與水平成 $30^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪，連接一個懸掛物體。系統由靜止釋放，方塊在 0.80 s 內沿斜面向上移動 0.60 m。' + GZ,
    r'A 1.2 kg block on a smooth plane inclined at $30^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging object. The system is released from rest and the block moves 0.60 m up the plane in 0.80 s.' + GE,
    [P(2, 2, r'求方塊的加速度。', r'Find the acceleration of the block.',
       r'$0.60=\frac12a(0.80)^2$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.60=\frac12a(0.80)^2$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'方塊：$T-1.2g\sin30^\circ=1.2a$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'Block: $T-1.2g\sin30^\circ=1.2a$ (1M); $T=%s$ N (1A)' % sf(Tt), '1M+1A'),
     P(2, 2, r'求懸掛物體的質量。', r'Find the mass of the hanging object.',
       r'$mg-T=ma$ (1M)；$m=\dfrac{T}{g-a}=%s$ kg (1A)' % sf(m), r'$mg-T=ma$ (1M); $m=\dfrac{T}{g-a}=%s$ kg (1A)' % sf(m), '1M+1A')]))

# =====================================================================
# S 滑輪（13）
# =====================================================================
T = 'pulley'

# SP1 易
m1, m2 = 1.8, 1.2
a = (m1 - m2) * g / (m1 + m2)
Q.append(s(1, 2, 3,
    r'質量為 1.8 kg 和 1.2 kg 的兩個物體以輕繩跨過固定的光滑輕滑輪懸掛，由靜止釋放。求它們的加速度量值。' + GZ,
    r'Two objects of masses 1.8 kg and 1.2 kg hang from a light string over a fixed smooth light pulley and are released from rest. Find the magnitude of their acceleration.' + GE,
    r'$(1.8-1.2)\times9.81=(1.8+1.2)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$(1.8-1.2)\times9.81=(1.8+1.2)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a)))

# SP2 易
m = 12.0
Q.append(s(1, 2, 3,
    r'一名學生以一條跨過固定光滑滑輪的輕繩，把一個 12 kg 的工具箱以勻速度豎直吊上平台。求他拉繩所需的力。' + GZ,
    r'A student uses a light rope over a fixed smooth pulley to raise a 12 kg toolbox vertically onto a platform at constant velocity. Find the force with which he pulls the rope.' + GE,
    r'勻速度，合力為零：$F=T=12\times9.81$ (1M) $=%s$ N (1A)' % sf(m * g), r'Constant velocity, net force zero: $F=T=12\times9.81$ (1M) $=%s$ N (1A)' % sf(m * g)))

# SP3 易
M, m = 0.60, 0.15
a = m * g / (M + m)
Q.append(s(1, 2, 3,
    r'一輛 0.60 kg 的小車放在光滑水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個 0.15 kg 的砝碼。系統由靜止釋放，求小車的加速度。' + GZ,
    r'A 0.60 kg trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the table edge to a 0.15 kg mass. The system is released from rest. Find the acceleration of the trolley.' + GE,
    r'$0.15\times9.81=(0.60+0.15)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.15\times9.81=(0.60+0.15)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a)))

# SP4 易
Tt, a = 0.96, 1.2
Q.append(s(1, 2, 3,
    r'一輛小車放在光滑水平桌面上，以輕繩跨過光滑滑輪連接一個懸掛的砝碼。系統釋放後，小車的加速度為 1.2 m s$^{-2}$，繩的張力為 0.96 N。求小車的質量。',
    r'A trolley on a smooth horizontal table is connected by a light string over a smooth pulley to a hanging mass. After release, the acceleration of the trolley is 1.2 m s$^{-2}$ and the tension in the string is 0.96 N. Find the mass of the trolley.',
    r'$T=Ma$ (1M)；$M=\dfrac{0.96}{1.2}=%s$ kg (1A)' % sf(Tt / a, 2), r'$T=Ma$ (1M); $M=\dfrac{0.96}{1.2}=%s$ kg (1A)' % sf(Tt / a, 2)))

# SP5 中
m1, m2 = 0.35, 0.25
Tt = 2 * m1 * m2 * g / (m1 + m2)
Q.append(s(2, 3, 4,
    r'質量為 0.35 kg 和 0.25 kg 的兩個砝碼以輕繩跨過固定的光滑輕滑輪懸掛，由靜止釋放。求繩的張力。' + GZ,
    r'Two masses of 0.35 kg and 0.25 kg hang from a light string over a fixed smooth light pulley and are released from rest. Find the tension in the string.' + GE,
    r'$a=\dfrac{(0.35-0.25)\times9.81}{0.60}=%s$ m s$^{-2}$ (1M)；$T-0.25g=0.25a$ (1M)；$T=%s$ N (1A)' % (sf((m1 - m2) * g / (m1 + m2)), sf(Tt)),
    r'$a=\dfrac{(0.35-0.25)\times9.81}{0.60}=%s$ m s$^{-2}$ (1M); $T-0.25g=0.25a$ (1M); $T=%s$ N (1A)' % (sf((m1 - m2) * g / (m1 + m2)), sf(Tt))))

# SP6 中
M, m, f = 0.80, 0.30, 1.5
a = (m * g - f) / (M + m)
Q.append(s(2, 2, 3,
    r'一個 0.80 kg 的木塊放在粗糙水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個 0.30 kg 的砝碼。木塊運動時受到 1.5 N 的摩擦力。求系統由靜止釋放後的加速度。' + GZ,
    r'A 0.80 kg wooden block on a rough horizontal table is connected by a light string over a smooth pulley at the table edge to a 0.30 kg mass. The block experiences a friction of 1.5 N when it moves. Find the acceleration of the system after release from rest.' + GE,
    r'$0.30\times9.81-1.5=(0.80+0.30)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$0.30\times9.81-1.5=(0.80+0.30)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a)))

# SP7 中
M, m, t = 1.2, 0.30, 0.50
a = m * g / (M + m)
d = 0.5 * a * t ** 2
Q.append(s(2, 3, 4,
    r'一輛 1.2 kg 的小車放在光滑水平桌面上，以輕繩跨過光滑滑輪連接一個 0.30 kg 的砝碼。系統由靜止釋放，求小車在首 0.50 s 內移動的距離。' + GZ,
    r'A 1.2 kg trolley on a smooth horizontal table is connected by a light string over a smooth pulley to a 0.30 kg mass. The system is released from rest. Find the distance moved by the trolley in the first 0.50 s.' + GE,
    r'$0.30\times9.81=1.5a$ (1M)，$a=%s$ m s$^{-2}$ (1A)；$s=\frac12(%s)(0.50)^2=%s$ m (1A)' % (sf(a), sf(a), sf(d)),
    r'$0.30\times9.81=1.5a$ (1M), $a=%s$ m s$^{-2}$ (1A); $s=\frac12(%s)(0.50)^2=%s$ m (1A)' % (sf(a), sf(a), sf(d))))

# SP8 中
m, F = 18.0, 200.0
a = (F - m * g) / m
Q.append(s(2, 2, 3,
    r'一名工人以一條跨過固定光滑滑輪的輕繩吊起一桶 18 kg 的油漆，他豎直向下拉繩的力為 200 N。求油漆桶的加速度。' + GZ,
    r'A worker raises an 18 kg tin of paint with a light rope over a fixed smooth pulley, pulling the rope vertically downwards with a force of 200 N. Find the acceleration of the tin.' + GE,
    r'$200-18\times9.81=18a$ (1M)；$a=%s$ m s$^{-2}$，向上 (1A)' % sf(a), r'$200-18\times9.81=18a$ (1M); $a=%s$ m s$^{-2}$ upwards (1A)' % sf(a)))

# SP9 中
m1, m2 = 650.0, 500.0
a = (m1 - m2) * g / (m1 + m2)
Tt = m2 * (g + a)
Q.append(s(2, 3, 4,
    r'一部貨物升降機的機廂（650 kg）以輕鋼纜跨過固定的光滑輕滑輪連接一個 500 kg 的對重。在一次測試中，馬達與機廂分離，系統由靜止開始運動。求鋼纜的張力。' + GZ,
    r'The car of a goods lift (650 kg) is connected to a 500 kg counterweight by a light steel cable over a fixed smooth light pulley. In a test, the motor is disconnected and the system starts to move from rest. Find the tension in the cable.' + GE,
    r'$a=\dfrac{(650-500)\times9.81}{1150}=%s$ m s$^{-2}$ (1M)；對重：$T-500g=500a$ (1M)；$T=%s$ N (1A)' % (sf(a), sci(Tt)),
    r'$a=\dfrac{(650-500)\times9.81}{1150}=%s$ m s$^{-2}$ (1M); counterweight: $T-500g=500a$ (1M); $T=%s$ N (1A)' % (sf(a), sci(Tt))))

# SP10 中
M1, a = 1.0, 2.0
m = M1 * (g - a) / (g + a)
Q.append(s(2, 3, 4,
    r'一個 1.0 kg 的物體和一個較輕的物體以輕繩跨過固定的光滑輕滑輪懸掛。由靜止釋放後，系統的加速度為 2.0 m s$^{-2}$。求較輕物體的質量。' + GZ,
    r'A 1.0 kg object and a lighter object hang from a light string over a fixed smooth light pulley. After release from rest, the acceleration of the system is 2.0 m s$^{-2}$. Find the mass of the lighter object.' + GE,
    r'1.0 kg 物體：$T=1.0(9.81-2.0)=7.81$ N (1M)；較輕物體：$T-mg=m(2.0)$ (1M)；$m=\dfrac{7.81}{11.81}=%s$ kg (1A)' % sf(m),
    r'1.0 kg object: $T=1.0(9.81-2.0)=7.81$ N (1M); lighter object: $T-mg=m(2.0)$ (1M); $m=\dfrac{7.81}{11.81}=%s$ kg (1A)' % sf(m)))

# SP11 難
m1, m2, h = 0.80, 0.60, 0.50
a = (m1 - m2) * g / (m1 + m2)
v = math.sqrt(2 * a * h)
Q.append(s(3, 3, 4,
    r'質量為 0.80 kg 和 0.60 kg 的兩個物體以輕繩跨過固定的光滑輕滑輪懸掛。0.80 kg 的物體起初靜止，底部離地面 0.50 m。放手後，求 0.80 kg 的物體剛着地時的速率。' + GZ,
    r'Two objects of masses 0.80 kg and 0.60 kg hang from a light string over a fixed smooth light pulley. The 0.80 kg object is initially at rest with its bottom 0.50 m above the ground. After release, find the speed of the 0.80 kg object just before it lands.' + GE,
    r'$a=\dfrac{0.20\times9.81}{1.40}=%s$ m s$^{-2}$ (1M)；$v^2=2(%s)(0.50)$ (1M)；$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(a), sf(v)),
    r'$a=\dfrac{0.20\times9.81}{1.40}=%s$ m s$^{-2}$ (1M); $v^2=2(%s)(0.50)$ (1M); $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(a), sf(v))))

# SP12 難
mP, mQ, mR = 0.40, 1.0, 0.80
a = (mR - mP) * g / (mP + mQ + mR)
TR = mR * (g - a)
Q.append(s(3, 3, 4,
    r'方塊 Q（1.0 kg）放在光滑水平桌面上，左右各以輕繩跨過桌邊的光滑滑輪，連接懸掛着的方塊 P（0.40 kg）和 R（0.80 kg）。系統由靜止釋放，求連接 Q 和 R 的繩的張力。' + GZ,
    r'Block Q (1.0 kg) on a smooth horizontal table is connected on each side by a light string over a smooth pulley at the table edge to hanging blocks P (0.40 kg) and R (0.80 kg). The system is released from rest. Find the tension in the string joining Q and R.' + GE,
    r'$(0.80-0.40)\times9.81=2.2a$ (1M)，$a=%s$ m s$^{-2}$；R：$0.80g-T=0.80a$ (1M)；$T=%s$ N (1A)' % (sf(a), sf(TR)),
    r'$(0.80-0.40)\times9.81=2.2a$ (1M), $a=%s$ m s$^{-2}$; R: $0.80g-T=0.80a$ (1M); $T=%s$ N (1A)' % (sf(a), sf(TR))))

# SP13 難
M, m, d, t = 2.0, 0.80, 0.50, 0.90
a = 2 * d / t ** 2
f = m * g - (M + m) * a
Q.append(s(3, 3, 4,
    r'一個 2.0 kg 的方塊放在粗糙水平桌面上，以輕繩跨過桌邊的光滑滑輪連接一個 0.80 kg 的懸掛物體。系統由靜止釋放，懸掛物體在 0.90 s 內下降 0.50 m。求方塊所受的摩擦力（假設摩擦力恆定）。' + GZ,
    r'A 2.0 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the table edge to a hanging 0.80 kg object. The system is released from rest and the hanging object descends 0.50 m in 0.90 s. Find the friction on the block (assume the friction is constant).' + GE,
    r'$0.50=\frac12a(0.90)^2$，$a=%s$ m s$^{-2}$ (1M)；$0.80g-f=(2.0+0.80)a$ (1M)；$f=%s$ N (1A)' % (sf(a), sf(f)),
    r'$0.50=\frac12a(0.90)^2$, $a=%s$ m s$^{-2}$ (1M); $0.80g-f=(2.0+0.80)a$ (1M); $f=%s$ N (1A)' % (sf(a), sf(f))))

# =====================================================================
# S 斜面（7）
# =====================================================================
T = 'incline'

# SI1 易
M, th = 6.0, 15
m = M * S(th)
Q.append(s(1, 2, 3,
    r'一個 6.0 kg 的方塊放在與水平成 $15^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪連接一個懸掛物體，系統靜止。求懸掛物體的質量。',
    r'A 6.0 kg block on a smooth plane inclined at $15^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging object, and the system is at rest. Find the mass of the hanging object.',
    r'$mg=6.0g\sin15^\circ$ (1M)；$m=%s$ kg (1A)' % sf(m), r'$mg=6.0g\sin15^\circ$ (1M); $m=%s$ kg (1A)' % sf(m)))

# SI2 易
M, th = 2.2, 40
R = M * g * C(th)
Q.append(s(1, 2, 3,
    r'一個 2.2 kg 的方塊放在與水平成 $40^\circ$ 的斜面上，以一條與斜面平行的繩拉着。求斜面施於方塊的法向反作用力。' + GZ,
    r'A 2.2 kg block on a plane inclined at $40^\circ$ to the horizontal is pulled by a string parallel to the plane. Find the normal reaction exerted by the plane on the block.' + GE,
    r'繩平行於斜面，垂直於斜面方向：$R=2.2g\cos40^\circ$ (1M) $=%s$ N (1A)' % sf(R), r'The string is parallel to the plane; perpendicular to the plane: $R=2.2g\cos40^\circ$ (1M) $=%s$ N (1A)' % sf(R)))

# SI3 中
M, m, th = 1.0, 1.2, 30
a = (m * g - M * g * S(th)) / (M + m)
Q.append(s(2, 2, 3,
    r'一個 1.0 kg 的方塊放在與水平成 $30^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪連接一個 1.2 kg 的懸掛物體。求系統由靜止釋放後的加速度。' + GZ,
    r'A 1.0 kg block on a smooth plane inclined at $30^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging 1.2 kg object. Find the acceleration of the system after release from rest.' + GE,
    r'$1.2g-1.0g\sin30^\circ=(1.0+1.2)a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$1.2g-1.0g\sin30^\circ=(1.0+1.2)a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a)))

# SI4 中
M, m, th = 3.0, 2.0, 45
a = (m * g - M * g * S(th)) / (M + m)
Tt = m * (g - a)
Q.append(s(2, 3, 4,
    r'一個 3.0 kg 的方塊放在與水平成 $45^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪連接一個 2.0 kg 的懸掛物體。系統由靜止釋放，求繩的張力。' + GZ,
    r'A 3.0 kg block on a smooth plane inclined at $45^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging 2.0 kg object. The system is released from rest. Find the tension in the string.' + GE,
    r'$3.0g\sin45^\circ=%s$ N $>2.0g$，方塊沿斜面向下滑；$a=\dfrac{3.0g\sin45^\circ-2.0g}{5.0}=%s$ m s$^{-2}$ (1M)；懸掛物體向上加速：$T-2.0g=2.0a$ (1M)；$T=%s$ N (1A)' % (sf(M * g * S(th)), sf(-a), sf(m * (g - a))),
    r'$3.0g\sin45^\circ=%s$ N $>2.0g$, so the block slides down the plane; $a=\dfrac{3.0g\sin45^\circ-2.0g}{5.0}=%s$ m s$^{-2}$ (1M); the hanging object accelerates upwards: $T-2.0g=2.0a$ (1M); $T=%s$ N (1A)' % (sf(M * g * S(th)), sf(-a), sf(m * (g - a)))))

# SI5 中
M, m, th = 5.0, 3.5, 20
f = m * g - M * g * S(th)
Q.append(s(2, 2, 3,
    r'一個 5.0 kg 的箱子放在與水平成 $20^\circ$ 的粗糙斜面上，以一條與斜面平行的輕繩跨過頂端的光滑滑輪連接一個 3.5 kg 的懸掛物體。箱子沿斜面以勻速度向上運動。求箱子所受的摩擦力。' + GZ,
    r'A 5.0 kg box on a rough plane inclined at $20^\circ$ to the horizontal is connected by a light string, parallel to the plane, over a smooth pulley at the top to a hanging 3.5 kg object. The box moves up the plane at constant velocity. Find the friction on the box.' + GE,
    r'勻速度：$T=3.5g$；$3.5g=5.0g\sin20^\circ+f$ (1M)；$f=%s$ N (1A)' % sf(f), r'Constant velocity: $T=3.5g$; $3.5g=5.0g\sin20^\circ+f$ (1M); $f=%s$ N (1A)' % sf(f)))

# SI6 中
m, th, f = 1.5, 28, 3.0
a = (m * g * S(th) - f) / m
Q.append(s(2, 2, 3,
    r'一個 1.5 kg 的方塊沿一個與水平成 $28^\circ$ 的粗糙斜面滑下，所受摩擦力為 3.0 N。求方塊的加速度。' + GZ,
    r'A 1.5 kg block slides down a rough plane inclined at $28^\circ$ to the horizontal. The friction on it is 3.0 N. Find the acceleration of the block.' + GE,
    r'$1.5g\sin28^\circ-3.0=1.5a$ (1M)；$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$1.5g\sin28^\circ-3.0=1.5a$ (1M); $a=%s$ m s$^{-2}$ (1A)' % sf(a)))

# SI7 難
mA, mB, a1, a2 = 3.0, 2.0, 25, 45
FA, FB = mA * g * S(a1), mB * g * S(a2)
a = (FB - FA) / (mA + mB)
Q.append(s(3, 3, 4,
    r'一個固定的楔有兩個光滑斜面，分別與水平成 $25^\circ$ 和 $45^\circ$。3.0 kg 的方塊 A 放在 $25^\circ$ 的斜面上，2.0 kg 的方塊 B 放在 $45^\circ$ 的斜面上，兩者以一條跨過楔頂光滑輕滑輪的輕繩相連，繩與斜面平行。系統由靜止釋放，求加速度的量值，並指出 A 的運動方向。' + GZ,
    r'A fixed wedge has two smooth faces inclined at $25^\circ$ and $45^\circ$ to the horizontal. A 3.0 kg block A is on the $25^\circ$ face and a 2.0 kg block B is on the $45^\circ$ face. They are joined by a light string, parallel to the faces, over a smooth light pulley at the top of the wedge. The system is released from rest. Find the magnitude of the acceleration and state the direction of motion of A.' + GE,
    r'A：$3.0g\sin25^\circ=%s$ N；B：$2.0g\sin45^\circ=%s$ N (1M)；$a=\dfrac{2.0g\sin45^\circ-3.0g\sin25^\circ}{5.0}$ (1M) $=%s$ m s$^{-2}$，A 沿斜面向上 (1A)' % (sf(FA), sf(FB), sf(a)),
    r'A: $3.0g\sin25^\circ=%s$ N; B: $2.0g\sin45^\circ=%s$ N (1M); $a=\dfrac{2.0g\sin45^\circ-3.0g\sin25^\circ}{5.0}$ (1M) $=%s$ m s$^{-2}$, A moves up its face (1A)' % (sf(FA), sf(FB), sf(a))))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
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
    assert k == {('pulley', 'MC'): 33, ('pulley', 'SQ'): 20, ('pulley', 'S'): 13,
                 ('incline', 'MC'): 17, ('incline', 'SQ'): 10, ('incline', 'S'): 7}, k
    d = Counter(q['diff'] for q in Q)
    assert abs(d[1] - 30) <= 3 and abs(d[2] - 50) <= 4 and abs(d[3] - 20) <= 3, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    sq_fig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert sq_fig >= 15, sq_fig
    # 數值抽查（獨立重算）
    assert sf(0.30 * 9.81 / 1.2) == '2.45'
    assert sf(2 * 0.32 * 9.81 / 1.2) == '5.23'
    assert sf((9.81 - 2.0) / 3.0 * 2 * 0.60 / 2.0) == '1.56'
    assert sf(2 * (9.81 * 0.5 + 1.0) / 8.81) == '1.34'
    assert sf(9.81 * (math.sin(math.radians(60)) - 0.5) / 2) == '1.80'


_selfcheck()
