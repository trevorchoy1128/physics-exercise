# B4 新題批次 B4-b3：三力平衡（equil）——懸掛物體、繩張力、閉合三角形
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'equil': {'zh': '三力平衡', 'en': 'Equilibrium of three forces'}}
T = 'equil'
g = 9.81
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r' (Take $g=9.81$ m s$^{-2}$.)'
NSZ = '（圖不按比例）'
NSE = ' (not to scale)'


def S(d):
    return math.sin(math.radians(d))


def C(d):
    return math.cos(math.radians(d))


def Tn(d):
    return math.tan(math.radians(d))


def deg(x):
    return math.degrees(x)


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
    return sf(x, n) + ' N'


def dg(x, n=3):
    return r'$%s^\circ$' % sf(x, n)


def two(W, a, b):
    """結點 O 掛重 W；左繩與水平成 a、右繩與水平成 b。回傳 (T左, T右)。"""
    return W * C(b) / S(a + b), W * C(a) / S(a + b)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'


def ceiling(x1, x2, y):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.15, y, x, y + 0.15)
        x += 0.25
    return s


def ground(x1, x2, y=0.0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def wall(x, y1, y2, side='right'):
    """豎直牆，斜線在 side 一邊。"""
    k = 1 if side == 'right' else -1
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y1, x, y2)
    y = y1 + 0.1
    while y <= y2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + 0.15 * k, y - 0.15)
        y += 0.25
    return s


def hatch(x1, y1, x2, y2, side=-1, step=0.25):
    """斜面（直線）及斜線；side=-1 斜線在線的右手邊（沿 1→2 方向看）。"""
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    nx, ny = -uy * side * -1, ux * side * -1
    nx, ny = (uy, -ux) if side < 0 else (-uy, ux)
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)
    t = 0.12
    while t < L - 0.05:
        px, py = x1 + ux * t, y1 + uy * t
        s += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px + 0.15 * nx - 0.1 * ux, py + 0.15 * ny - 0.1 * uy)
        t += step
    return s


def arc(cx, cy, a1, a2, r, lab=None, R=None, lpos=None):
    s = r'\draw (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (
        cx + r * C(a1), cy + r * S(a1), a1, a2, r)
    if lab:
        if lpos:
            s += r'\node at (%.3f,%.3f) {%s};' % (lpos[0], lpos[1], lab)
        else:
            R = R or r + 0.36
            m = (a1 + a2) / 2
            s += r'\node at (%.3f,%.3f) {%s};' % (cx + R * C(m), cy + R * S(m), lab)
    return s


def arrow(x, y, ang, ln, lab=None, pos=None, thick='very thick'):
    x2, y2 = x + ln * C(ang), y + ln * S(ang)
    s = r'\draw[->,%s] (%.3f,%.3f) -- (%.3f,%.3f)' % (thick, x, y, x2, y2)
    if lab:
        if pos is None:
            c, sn = C(ang), S(ang)
            if abs(sn) > 0.7:
                pos = 'above' if sn > 0 else 'below'
            elif abs(c) > 0.7:
                pos = 'right' if c > 0 else 'left'
            else:
                pos = ('above ' if sn > 0 else 'below ') + ('right' if c > 0 else 'left')
        s += r' node[%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def box(x1, y1, x2, y2, lab=None, fill='gray!15'):
    s = r'\filldraw[fill=%s,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x1, y1, x2, y2)
    if lab:
        s += r'\node at (%.3f,%.3f) {%s};' % ((x1 + x2) / 2, (y1 + y2) / 2, lab)
    return s


def strlab(x1, y1, x2, y2, lab, side, off=0.32):
    """在線段中點外側放標籤；side=+1 放在 x 較大的一邊。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    L = math.hypot(x2 - x1, y2 - y1)
    nx, ny = -(y2 - y1) / L, (x2 - x1) / L
    if nx * side < 0 or (abs(nx) < 1e-6 and ny < 0):
        nx, ny = -nx, -ny
    return r'\node at (%.3f,%.3f) {%s};' % (mx + off * nx, my + off * ny, lab)


def hang(strs, load=None, H=2.0, O_lab=True, forces=(), load_h=0.6, extra='', balance=False):
    """結點 O 在 (0,0)。strs: dict(a=與水平角, side=±1, kind='c'天花板/'w'牆, lab, alab, ref='h'/'v', len)。"""
    b = PIC
    cx = []
    wallx = None
    for s in strs:
        a, side = s['a'], s['side']
        kind = s.get('kind', 'c')
        phi = a if side > 0 else 180 - a
        L = H / S(a) if kind == 'c' else s.get('len', 2.2)
        ax, ay = L * C(phi), L * S(phi)
        b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (ax, ay)
        if balance:
            mx, my = 0.5 * ax, 0.5 * ay
            b += (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\filldraw[fill=white,draw=black] (-0.35,-0.13) rectangle (0.35,0.13);'
                  r'\draw (-0.2,0) -- (0.2,0);\end{scope}') % (mx, my, phi)
            if s.get('lab'):
                b += strlab(0, 0, ax, ay, s['lab'], side, 0.5)
        elif s.get('lab'):
            b += strlab(0, 0, ax, ay, s['lab'], side, s.get('off', 0.32))
        if kind == 'c':
            cx.append(ax)
            if s.get('alab') and s.get('ref', 'h') == 'h':
                if side > 0:
                    b += arc(ax, ay, 180, 180 + a, s.get('r', 0.55), s['alab'], R=s.get('R'))
                else:
                    b += arc(ax, ay, -a, 0, s.get('r', 0.55), s['alab'], R=s.get('R'))
        else:
            wallx = ax
            b += wall(ax, ay - 0.9, H, 'right' if side > 0 else 'left')
            if s.get('alab') and s.get('ref', 'h') == 'h':
                rr = s.get('r', 0.9)
                b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (ax, ay, ax - side * (rr + 0.5), ay)
                if side > 0:
                    b += arc(ax, ay, 180, 180 + a, rr, None)
                    b += r'\node[anchor=east] at (%.3f,%.3f) {%s};' % (ax - rr - 0.05, ay - rr * S(a / 2), s['alab'])
                else:
                    b += arc(ax, ay, -a, 0, rr, None)
                    b += r'\node[anchor=west] at (%.3f,%.3f) {%s};' % (ax + rr + 0.05, ay - rr * S(a / 2), s['alab'])
        if s.get('alab') and s.get('ref') == 'v':
            b += r'\draw[dashed] (0,0) -- (0,1.3);'
            a1, a2 = (phi, 90) if side > 0 else (90, phi)
            b += arc(0, 0, a1, a2, s.get('r', 0.7), s['alab'], R=s.get('R'))
    if cx:
        lo, hi = min(cx + [0]) - 0.6, max(cx + [0]) + 0.6
        if wallx is not None:
            if wallx > 0:
                hi = wallx
            else:
                lo = wallx
        b += ceiling(lo, hi, H)
    b += r'\fill (0,0) circle (1.5pt);'
    if O_lab:
        b += r'\node[left,inner sep=3pt] at (0,0.05) {O};' if not any(s['side'] < 0 and s['a'] < 20 for s in strs) else r'\node[above,inner sep=3pt] at (0,0) {O};'
    if load is not None:
        b += r'\draw[thick] (0,0) -- (0,-0.45);'
        b += box(-0.5, -0.45 - load_h, 0.5, -0.45, load)
    for f in forces:
        b += arrow(0, 0, *f)
    return b + extra + END


def pend(theta, F=None, Tlab='$T$', alab=None, bob=None, W=None, L=2.4, Fpos=None, Flen=1.2):
    """擺：懸點 (0,0)，擺錘偏向右，繩與豎直成 theta。F=(方向角, 標籤)。"""
    bx, by = L * S(theta), -L * C(theta)
    b = PIC + ceiling(-1.0, bx + 1.0, 0)
    b += r'\draw[dashed] (0,0) -- (0,%.3f);' % (-L * 0.95)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (bx, by)
    b += strlab(0, 0, bx, by, Tlab, 1)
    b += arc(0, 0, 270, 270 + theta, 0.8, alab or dg(theta, 2), R=1.18)
    b += r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) circle (0.16);' % (bx, by)
    if bob:
        b += r'\node[below left,inner sep=3pt] at (%.3f,%.3f) {%s};' % (bx - 0.05, by - 0.05, bob)
    if F:
        ang, lab = F[0], F[1]
        x0, y0 = bx + 0.16 * C(ang), by + 0.16 * S(ang)
        b += arrow(x0, y0, ang, Flen, lab, Fpos)
        if len(F) > 2 and F[2]:
            b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (bx, by, bx + 1.3, by)
            b += arc(bx, by, 0, ang, 0.95, F[2], R=1.35)
    if W:
        b += arrow(bx, by - 0.16, -90, 0.9, W)
    return b + END


def vgroove(a1, a2, r=0.72, lab=None, labs=('', ''), Lw=2.3):
    """球放在 V 形槽：左面與水平成 a1、右面成 a2。"""
    p1 = (-r * S(a1), -r * C(a1))
    p2 = (r * S(a2), -r * C(a2))
    # 左線：p1 + t(-cos a1, sin a1)；右線：p2 + u(cos a2, sin a2)；求交點
    d1 = (-C(a1), S(a1))
    d2 = (C(a2), S(a2))
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    rx, ry = p2[0] - p1[0], p2[1] - p1[1]
    t = (rx * (-d2[1]) - ry * (-d2[0])) / det
    vx, vy = p1[0] + t * d1[0], p1[1] + t * d1[1]
    b = PIC
    lx, ly = vx - Lw * C(a1), vy + Lw * S(a1)
    rx2, ry2 = vx + Lw * C(a2), vy + Lw * S(a2)
    b += hatch(lx, ly, vx, vy, side=-1) + hatch(vx, vy, rx2, ry2, side=-1)
    b += r'\filldraw[fill=gray!25,draw=black,thick] (0,0) circle (%.3f);' % r
    if lab:
        b += r'\node[font=\footnotesize] at (0,0) {%s};' % lab
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (vx - 1.9, vy, vx + 1.9, vy)
    b += arc(vx, vy, 180 - a1, 180, 1.3, dg(a1, 2), R=1.72)
    b += arc(vx, vy, 0, a2, 1.3, dg(a2, 2), R=1.72)
    return b + END


def inc_wall(theta, lab=None, r=0.55, L=4.0):
    """球放在光滑斜面上，靠着右邊光滑豎直牆。斜面向右下傾斜。"""
    h = L * Tn(theta)
    b = PIC
    b += r'\filldraw[fill=gray!10,draw=black,thick] (%.3f,0) -- (%.3f,%.3f) -- (0,0) -- cycle;' % (-L, -L, h)
    b += wall(0, 0, 2.2, 'right')
    yc = r / C(theta) - r * Tn(theta)
    yc = (r + r * S(theta)) / C(theta) - r * Tn(theta)
    # 球心 (-r, yc)：到斜面 x tanθ + y = 0 的距離為 r
    yc = r / C(theta) + r * Tn(theta)
    b += r'\filldraw[fill=gray!35,draw=black,thick] (%.3f,%.3f) circle (%.3f);' % (-r, yc, r)
    if lab:
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (-r, yc, lab)
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (-L, h, -L + 1.5, h)
    b += arc(-L, h, -theta, 0, 1.1, dg(theta, 2), R=1.5)
    return b + END


def inc_force(theta, Flab='$F$', blab=None, L=4.2):
    """光滑斜面（向右上升），方塊被水平力 F 推着靜止。"""
    h = L * Tn(theta)
    b = PIC + r'\filldraw[fill=gray!10,draw=black,thick] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (L, L, h)
    b += ground(-0.6, L + 0.4, 0)
    d = 0.55 * L / C(theta)
    px, py = d * C(theta), d * S(theta)
    w, hh = 1.05, 0.62
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\filldraw[fill=gray!35,draw=black,thick] (%.3f,0) rectangle (%.3f,%.3f);' % (px, py, theta, -w / 2, w / 2, hh)
    if blab:
        b += r'\node[font=\footnotesize] at (0,%.3f) {%s};' % (hh / 2, blab)
    b += r'\end{scope}'
    # 方塊中心
    cxx, cyy = px - hh / 2 * S(theta), py + hh / 2 * C(theta)
    # 水平力由左面推入：箭咀終點在方塊左邊緣
    ex = cxx - (w / 2) / C(theta) * 0.95
    if Flab:
        b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,inner sep=2pt] {%s};' % (ex - 1.3, cyy, ex, cyy, Flab)
    b += arc(0, 0, 0, theta, 0.9, dg(theta, 2), R=1.3)
    return b + END


def bracket(L_, theta, load, rodlab='', chainlab='', rl=2.6):
    """牆上支架：水平輕桿 + 斜鏈，鏈與桿成 theta；吊籃掛在桿端。"""
    h = rl * Tn(theta)
    t = {'zh': ('輕桿', '鏈'), 'en': ('light rod', 'chain')}[L_]
    b = PIC + wall(0, -1.6, h + 0.5, 'left')
    b += r'\draw[line width=2.2pt] (0,0) -- (%.3f,0);' % rl
    b += r'\draw[thick] (0,%.3f) -- (%.3f,0);' % (h, rl)
    b += r'\fill (%.3f,0) circle (1.6pt); \node[above right,inner sep=2pt] at (%.3f,0) {P};' % (rl, rl)
    b += r'\node[below,inner sep=3pt] at (%.3f,0) {%s};' % (rl * 0.42, t[0] + rodlab)
    b += strlab(0, h, rl, 0, t[1] + chainlab, 1, 0.5)
    b += arc(rl, 0, 180 - theta, 180, 0.7, dg(theta, 2), R=1.08)
    b += r'\draw[thick] (%.3f,0) -- (%.3f,-0.5);' % (rl, rl)
    b += r'\filldraw[fill=gray!20,draw=black,thick] (%.3f,-0.5) -- (%.3f,-0.5) -- (%.3f,-1.15) -- (%.3f,-1.15) -- cycle;' % (
        rl - 0.7, rl + 0.7, rl + 0.5, rl - 0.5)
    b += r'\node at (%.3f,-0.82) {%s};' % (rl, load)
    return b + END


def midrope(theta, load, half=3.0, lab='', post=1.8, person=False):
    """兩柱之間的繩，中點掛重物，兩段與水平成 theta（對稱）。小角度會放大來畫（圖不按比例）。"""
    th = max(theta, 14)
    sag = half * Tn(th)
    top = post + sag * 0.6
    b = PIC + ground(-half - 0.6, half + 0.6, 0)
    b += r'\draw[line width=2pt] (%.3f,0) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (-half, -half, top, half, half, top)
    my = top - sag
    b += r'\draw[thick] (%.3f,%.3f) -- (0,%.3f) -- (%.3f,%.3f);' % (-half, top, my, half, top)
    rr = 1.5
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (-rr - 0.2, my, rr + 0.2, my)
    b += arc(0, my, 180 - th, 180, rr, None) + arc(0, my, 0, th, rr, None)
    b += r'\node[anchor=south east,inner sep=1pt] at (%.3f,%.3f) {%s};' % (-rr - 0.02, my + 0.03, dg(theta, 2))
    b += r'\node[anchor=south west,inner sep=1pt] at (%.3f,%.3f) {%s};' % (rr + 0.02, my + 0.03, dg(theta, 2))
    b += r'\fill (0,%.3f) circle (1.5pt);' % my
    b += r'\draw[thick] (0,%.3f) -- (0,%.3f);' % (my, my - 0.4)
    b += box(-0.45, my - 0.95, 0.45, my - 0.4, load)
    return b + END


def washline(L_, d, l, dh, load, sc=1.0, alab=False):
    """兩柱高度不同的晾衣繩，光滑衣架停在平衡位置（兩邊角相等）。左柱較高 dh。"""
    th = deg(math.acos(d / l))
    l1 = (l + dh / S(th)) / 2
    x0 = -d / 2
    hy0 = 1.5
    hl = hy0 / sc + l1 * S(th)
    hr = hl - dh
    hx = x0 + l1 * C(th)
    k = sc
    X = lambda x: k * x
    hy = k * (hl - l1 * S(th))
    t = {'zh': ('柱', '衣架'), 'en': ('pole', 'hanger')}[L_]
    b = PIC + ground(X(x0) - 0.6, X(d / 2) + 0.6, 0)
    b += r'\draw[line width=2pt] (%.3f,0) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (X(x0), X(x0), k * hl, X(d / 2), X(d / 2), k * hr)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x0), k * hl, X(hx), hy, X(d / 2), k * hr)
    b += r'\draw[thick] (%.3f,%.3f) arc[start angle=90,end angle=-150,radius=0.09];' % (X(hx), hy + 0.0)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(hx), hy - 0.18, X(hx), hy - 0.3)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (X(hx), hy - 0.3, X(hx) - 0.5, hy - 0.62, X(hx) + 0.5, hy - 0.62)
    b += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(hx), hy - 0.62, load)
    b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s A};' % (X(x0), k * hl, t[0])
    b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s B};' % (X(d / 2), k * hr, t[0])
    if alab:
        for sd in (-1, 1):
            b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(hx), hy, X(hx) + sd * 1.0, hy)
        b += arc(X(hx), hy, 180 - th, 180, 0.7, r'$\theta$', R=0.98) + arc(X(hx), hy, 0, th, 0.7, r'$\theta$', R=0.98)
    return b + END, th, l1, hx - x0


def topview_car(L_, theta, Flab='$F$'):
    t = {'zh': ('樹', '汽車', '俯視圖'), 'en': ('tree', 'car', 'top view')}[L_]
    th = max(theta, 14)
    hw = 3.0
    dy = hw * Tn(th)
    b = PIC + r'\filldraw[fill=gray!30,draw=black,thick] (%.3f,0) circle (0.3);' % (-hw - 0.3)
    b += r'\node[above,inner sep=4pt] at (%.3f,0.3) {%s};' % (-hw - 0.3, t[0])
    b += box(hw, -0.45, hw + 1.4, 0.45, t[1], 'gray!20')
    b += r'\draw[dashed] (%.3f,0) -- (%.3f,0);' % (-hw, hw)
    b += r'\draw[thick] (%.3f,0) -- (0,%.3f) -- (%.3f,0);' % (-hw, -dy, hw)
    b += r'\fill (0,%.3f) circle (1.5pt);\node[below left,inner sep=3pt] at (0,%.3f) {M};' % (-dy, -dy)
    b += arrow(0, -dy, -90, 1.1, Flab, 'right')
    rr = 1.5
    b += arc(-hw, 0, -th, 0, rr, None) + r'\node[anchor=west,inner sep=1pt] at (%.3f,%.3f) {%s};' % (-hw + rr + 0.04, -rr * S(th / 2), dg(theta, 2))
    b += arc(hw, 0, 180, 180 + th, rr, None) + r'\node[anchor=east,inner sep=1pt] at (%.3f,%.3f) {%s};' % (hw - rr - 0.04, -rr * S(th / 2), dg(theta, 2))
    b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (0, -dy - 1.6, '（' + t[2] + '）' if L_ == 'zh' else '(' + t[2] + ')')
    return b + END


def boat(L_, theta, Tl='$T$', cur=None, wind=None):
    """俯視圖：岸在上方；船被一條繩繫於岸上的柱，繩與岸成 theta；水流沿岸向右，風把船推離岸。"""
    t = {'zh': ('河岸', '柱', '水流', '風', '俯視圖'), 'en': ('river bank', 'post', 'current', 'wind', 'top view')}[L_]
    Lr = 3.0
    px, py = -Lr * C(theta), Lr * S(theta)
    b = PIC + r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (px - 1.2, py, 2.2, py)
    x = px - 1.1
    while x < 2.2:
        b += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, py, x + 0.15, py + 0.15)
        x += 0.25
    b += r'\node[above,inner sep=4pt] at (1.2,%.3f) {%s};' % (py + 0.1, t[0])
    b += r'\filldraw[fill=black] (%.3f,%.3f) circle (0.08); \node[below left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (px, py, px, py, t[1])
    b += r'\filldraw[fill=gray!20,draw=black,thick] (0,0) ellipse (0.75 and 0.3);'
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (px, py)
    b += strlab(0, 0, px, py, Tl, -1)
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px + 1.6, py)
    b += arc(px, py, -theta, 0, 1.25, None) + r'\node[anchor=west] at (%.3f,%.3f) {%s};' % (px + 1.3, py - 0.2, dg(theta, 2))
    if cur:
        b += arrow(0.78, 0, 0, 1.2, cur, 'above')
    if wind:
        b += arrow(0, -0.32, -90, 1.0, wind, 'right')
    b += r'\node[font=\footnotesize] at (0,-2.05) {%s};' % ('（' + t[4] + '）' if L_ == 'zh' else '(' + t[4] + ')')
    b += r'\draw[->,thin] (-2.6,-1.1) -- (-1.6,-1.1); \node[below,font=\footnotesize] at (-2.1,-1.1) {%s};' % t[2]
    return b + END


def glider(theta, labs=('$L$', '$D$', '$W$'), body=True, alab=None):
    """滑翔機沿與水平成 theta 的直線向右下滑翔（勻速）。"""
    b = PIC
    lab_th = theta
    theta = max(theta, 12)
    c, sn = C(theta), S(theta)
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (-2.6 * c, 2.6 * sn, 2.45 * c, -2.45 * sn)
    px, py = 1.3 * c, -1.3 * sn
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px + 1.15, py)
    b += arc(px, py, -theta, 0, 1.1, None)
    b += r'\node[anchor=west,inner sep=1pt] at (%.3f,%.3f) {%s};' % (px + 1.2, py - 1.1 * S(theta / 2), alab or dg(lab_th, 2))
    # v 箭咀：與路徑平行，在路徑上方
    o = 0.45
    b += r'\draw[->,thin] (%.3f,%.3f) -- (%.3f,%.3f) node[above right,inner sep=1pt,font=\footnotesize] {$v$};' % (
        1.3 * c + o * sn, -1.3 * sn + o * c, 2.3 * c + o * sn, -2.3 * sn + o * c)
    if body:
        b += r'\begin{scope}[rotate=%.2f]\filldraw[fill=gray!30,draw=black,thick] (0,0) ellipse (0.75 and 0.13);' % (-theta)
        b += r'\draw[thick] (-0.75,0) -- (-0.95,0.32) -- (-0.62,0.05);\end{scope}'
    b += arrow(0, 0.1, 90 - theta, 1.6, labs[0])
    b += arrow(-0.75 * c, 0.75 * sn, 180 - theta, 1.0, labs[1], 'above')
    b += arrow(0, -0.13, -90, 1.5, labs[2])
    return b + END


def grid(nx, ny, O, vecs, u=0.6):
    """方格紙（正方形格）：vecs = [(dx, dy, 標籤, 位置)]，由 O 出發。"""
    b = PIC + r'\draw[gray!55,thin] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (u, nx * u, ny * u)
    ox, oy = O[0] * u, O[1] * u
    for v in vecs:
        b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[%s,inner sep=2pt] {%s};' % (
            ox, oy, ox + v[0] * u, oy + v[1] * u, v[3], v[2])
    b += r'\fill (%.3f,%.3f) circle (1.8pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {O};' % (ox, oy, 'below left', ox, oy)
    return b + END


def tri_panel(rev, labs=('$F_1$', '$F_2$', '$F_3$')):
    """三角形的三條邊畫成向量；rev = 要反向的邊的集合（0,1,2）。"""
    P = [(0, 0), (2.2, 0), (0.7, 1.6)]
    s = ''
    pos = ['below', 'above right', 'above left']
    for i in range(3):
        a, bq = P[i], P[(i + 1) % 3]
        if i in rev:
            a, bq = bq, a
        s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (a[0], a[1], bq[0], bq[1])
        mx, my = (P[i][0] + P[(i + 1) % 3][0]) / 2, (P[i][1] + P[(i + 1) % 3][1]) / 2
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos[i], mx, my, labs[i])
    return s


def opt4(panels, sep=3.4, top=2.0):
    s = PIC
    for i, p in enumerate(panels):
        s += r'\begin{scope}[shift={(%.2f,0)}]%s\node[font=\sffamily\bfseries] at (-0.35,%.2f) {%s};\end{scope}' % (
            i * sep, p, top, 'ABCD'[i])
    return s + END


def climber(L_, theta, H=3.2):
    """攀石者雙腳撐着光滑豎直牆，繩與牆成 theta。視作質點 P。"""
    t = {'zh': ('牆', '攀石者'), 'en': ('wall', 'climber')}[L_]
    Lr = 2.4
    px, py = Lr * S(theta), H - Lr * C(theta)
    b = PIC + wall(0, -0.3, H + 0.3, 'left')
    b += r'\draw[thick] (0,%.3f) -- (%.3f,%.3f);' % (H, px, py)
    b += r'\fill (0,%.3f) circle (1.5pt);' % H
    b += r'\draw[dashed] (0,%.3f) -- (0,%.3f);' % (H, H - 1.2)
    b += arc(0, H, 270, 270 + theta, 1.0, None)
    b += r'\node[anchor=west,inner sep=2pt] at (%.3f,%.3f) {%s};' % (1.0 * S(theta) + 0.05, H - 1.0 * C(theta) - 0.12, dg(theta, 2))
    # 人：身體由繩端向外，腳撐牆
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (0,%.3f);' % (px, py, px * 0.55, py - 0.35, py - 0.45)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px + 0.55, py + 0.3)
    b += r'\draw[thick] (%.3f,%.3f) circle (0.15);' % (px + 0.68, py + 0.38)
    b += r'\fill (%.3f,%.3f) circle (2pt); \node[below right,inner sep=2pt] at (%.3f,%.3f) {P};' % (px, py, px, py)
    b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (px + 0.85, py + 0.38, t[1])
    return b + END


def slings(theta, load, Tlab='$T$', h=2.3, cable=True):
    w = h * Tn(theta)
    b = PIC
    if cable:
        b += r'\draw[thick] (0,%.3f) -- (0,%.3f);' % (h, h + 0.9)
    b += r'\draw[thick] (0,%.3f) -- (%.3f,0) (0,%.3f) -- (%.3f,0);' % (h, -w, h, w)
    b += r'\filldraw[fill=white,draw=black,thick] (0,%.3f) circle (0.09);' % h
    b += r'\draw[dashed] (0,%.3f) -- (0,0.15);' % (h - 0.1)
    b += arc(0, h, 270, 270 + theta, 1.0, None) + arc(0, h, 270 - theta, 270, 1.0, None)
    b += r'\node at (%.3f,%.3f) {%s};' % (0.34, h - 1.42, dg(theta, 2))
    b += r'\node at (%.3f,%.3f) {%s};' % (-0.34, h - 1.42, dg(theta, 2))
    b += strlab(0, h, w, 0, Tlab, 1) + strlab(0, h, -w, 0, Tlab, -1)
    b += box(-w - 0.3, -1.1, w + 0.3, 0, load)
    return b + END


def floor_rope(theta, load, Flab='$F$'):
    b = PIC + ground(-1.0, 4.4, 0)
    b += box(0, 0, 1.4, 0.9, load)
    x0, y0 = 1.4, 0.6
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y0, x0 + 2.4 * C(theta), y0 + 2.4 * S(theta))
    b += arrow(x0 + 1.4 * C(theta), y0 + 1.4 * S(theta), theta, 0.01, None)
    b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x0 + 1.9 * C(theta), y0 + 1.9 * S(theta), Flab)
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y0, x0 + 1.6, y0)
    b += arc(x0, y0, 0, theta, 1.0, dg(theta, 2), R=1.4)
    return b + END


def forcetable(L_, dirs, labs):
    """俯視圖：三個彈簧秤以繩連到小環 O，水平放在桌上。dirs 為方向角。"""
    t = {'zh': '俯視圖', 'en': 'top view'}[L_]
    b = PIC
    for a, lab in zip(dirs, labs):
        x1, y1 = 0.25 * C(a), 0.25 * S(a)
        x2, y2 = 2.4 * C(a), 2.4 * S(a)
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)
        mx, my = 1.45 * C(a), 1.45 * S(a)
        b += (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\filldraw[fill=white,draw=black] (-0.45,-0.15) rectangle (0.45,0.15);'
              r'\draw (-0.3,0) -- (0.3,0);\end{scope}') % (mx, my, a)
        b += r'\filldraw[fill=black] (%.3f,%.3f) circle (0.07);' % (x2, y2)
        b += r'\node at (%.3f,%.3f) {%s};' % (2.4 * C(a) + 0.45 * C(a), 2.4 * S(a) + 0.45 * S(a), lab)
    b += r'\draw[thick] (0,0) circle (0.25); \node at (0,0) {\footnotesize O};'
    b += r'\node[font=\footnotesize] at (0,-1.9) {%s};' % ('（' + t + '）' if L_ == 'zh' else '(' + t + ')')
    return b + END


def tent(L_, theta, Flab, H=2.4):
    t = {'zh': ('營柱', '營繩', '營釘', '帳幕的拉力'), 'en': ('pole', 'guy rope', 'peg', 'pull of tent')}[L_]
    xr = H / Tn(theta)
    b = PIC + ground(-2.6, xr + 0.6, 0)
    b += r'\draw[line width=2.2pt] (0,0) -- (0,%.3f);' % H
    b += r'\node[left,inner sep=3pt] at (0,%.3f) {%s};' % (H * 0.4, t[0])
    b += r'\draw[thick] (0,%.3f) -- (%.3f,0);' % (H, xr)
    b += r'\fill (%.3f,0) circle (1.8pt); \node[below,inner sep=3pt] at (%.3f,-0.15) {%s};' % (xr, xr, t[2])
    b += strlab(0, H, xr, 0, t[1], 1, 0.75)
    b += arc(xr, 0, 180 - theta, 180, 0.7, dg(theta, 2), R=1.08)
    b += r'\fill (0,%.3f) circle (1.8pt); \node[above right,inner sep=2pt] at (0,%.3f) {P};' % (H, H)
    b += r'\draw[->,very thick] (0,%.3f) -- (-2.3,%.3f) node[above,inner sep=3pt,pos=0.55] {%s};' % (H, H, Flab)
    b += r'\node[below,inner sep=2pt,font=\footnotesize] at (-1.25,%.3f) {%s};' % (H - 0.05, t[3])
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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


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


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []
# =====================================================================
# MC（50）
# =====================================================================
# MC1 易：兩力互相垂直，求第三力大小
F1, F2 = 8.0, 15.0
F3 = math.hypot(F1, F2)
Q.append(mc(1,
    r'三個共點力作用在一個靜止的物體上，物體保持平衡。其中一個力是 8.0 N 向西，另一個力是 15 N 向南。第三個力的大小是多少？',
    r'Three concurrent forces act on a stationary object which remains in equilibrium. One force is 8.0 N due west and another is 15 N due south. What is the magnitude of the third force?',
    N(F3, 2), [N(F1 + F2, 2), N(F2 - F1, 2), N(F2, 2)], 'C',
    r'第三力與另外兩力的合力大小相等、方向相反：$F=\sqrt{8.0^2+15^2}=%s$ N。A：把兩力直接相加；B：相減；D：只取較大的力。' % sf(F3, 2),
    r'The third force is equal in size and opposite in direction to the resultant of the other two: $F=\sqrt{8.0^2+15^2}=%s$ N. A: forces simply added; B: subtracted; D: only the larger force taken.' % sf(F3, 2)))

# MC2 易：哪組力可以平衡
Q.append(mc(1,
    r'以下哪一組共點力（大小）可以令一個物體處於平衡？',
    r'Which of the following sets of concurrent forces (magnitudes) can keep an object in equilibrium?',
    '5 N, 7 N, 11 N', ['2 N, 3 N, 6 N', '4 N, 5 N, 10 N', '3 N, 3 N, 7 N'], 'D',
    r'三力平衡時，任何一力必須等於其餘兩力合力的大小，即在 $|F_1-F_2|$ 至 $F_1+F_2$ 之間。5 N 和 7 N 的合力可由 2 N 至 12 N，包括 11 N。其他三組中，最大的力大於另外兩力之和（$6>5$、$10>9$、$7>6$），不能組成閉合三角形。',
    r'For three forces in equilibrium, each force must equal the magnitude of the resultant of the other two, i.e. lie between $|F_1-F_2|$ and $F_1+F_2$. The resultant of 5 N and 7 N ranges from 2 N to 12 N, which includes 11 N. In the other sets the largest force exceeds the sum of the other two ($6>5$, $10>9$, $7>6$), so no closed triangle can be formed.'))

# MC3 易：升降機內勻速上升的吊燈
m = 1.5
W = m * g
Q.append(mc(1,
    r'一盞 1.5 kg 的燈以一條豎直輕繩掛在升降機的天花板下。升降機以勻速向上運動。繩的張力是多少？' + GZ,
    r'A 1.5 kg lamp hangs from the ceiling of a lift by a vertical light string. The lift moves upwards at constant velocity. What is the tension in the string?' + GE,
    N(W), ['1.50 N', '0 N', N(2 * W)], 'A',
    r'勻速運動時加速度為零，合力為零，所以 $T=mg=1.5\times9.81=%s$ N。B：把質量當作力；C：誤以為運動中的物體不受張力；D：誤以為向上運動需要額外的力。' % sf(W),
    r'At constant velocity the acceleration is zero, so the net force is zero and $T=mg=1.5\times9.81=%s$ N. B: mass used as force; C: thinking a moving object needs no tension; D: thinking upward motion needs an extra force.' % sf(W)))

# MC4 易：對稱懸掛的花籃
W, a = 36.0, 35
Tt = W / (2 * S(a))
Q.append(mc(1,
    r'一個重 36 N 的花籃以兩條相同的鏈對稱地掛在橫樑下，每條鏈與水平成 $35^\circ$，如圖所示。每條鏈的張力是多少？',
    r'A flower basket of weight 36 N hangs symmetrically from a beam by two identical chains, each making $35^\circ$ with the horizontal, as shown. What is the tension in each chain?',
    N(Tt), [N(W / (2 * C(a))), N(W / 2), N(W / S(a))], 'B',
    r'豎直方向：$2T\sin35^\circ=36$，$T=%s$ N。A：用了 $\cos35^\circ$（角是與水平所成的）；C：以為每條鏈分擔一半重量而忽略角度；D：漏了「2」。' % sf(Tt),
    r'Vertically: $2T\sin35^\circ=36$, so $T=%s$ N. A: $\cos35^\circ$ used (the angle is with the horizontal); C: each chain taken to carry half the weight, ignoring the angle; D: the factor 2 omitted.' % sf(Tt),
    fig=hang([dict(a=35, side=-1, lab='$T$', alab=r'$35^\circ$'), dict(a=35, side=1, lab='$T$', alab=r'$35^\circ$')], '36 N', H=1.6)))

# MC5 易：判斷題
Q.append(mc(1,
    r'一個物體在三個共點力作用下以勻速度沿直線運動。以下哪些陳述必定正確？\par (1) 物體所受的合力為零。\par (2) 物體必定處於靜止狀態。\par (3) 把三個力首尾相接，可組成一個閉合三角形。',
    r'An object moves in a straight line at constant velocity under the action of three concurrent forces. Which of the following statements must be correct?\par (1) The resultant force on the object is zero.\par (2) The object must be at rest.\par (3) The three forces, drawn head to tail, form a closed triangle.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'勻速度即加速度為零，由牛頓第一定律，合力為零，三個力首尾相接成閉合三角形，(1)、(3) 正確。平衡不一定靜止，勻速運動也是平衡，(2) 錯。',
    r'Constant velocity means zero acceleration, so by Newton’s first law the resultant force is zero and the three forces form a closed triangle: (1) and (3) are correct. Equilibrium does not require the object to be at rest; uniform motion is also equilibrium, so (2) is wrong.'))

# MC6 易：哪一個向量圖表示平衡（選項為圖）
Q.append(mc(1,
    r'下列各圖把作用在同一物體上的三個力 $F_1$、$F_2$ 和 $F_3$ 畫成向量。哪一幅圖表示該物體處於平衡？',
    r'In each diagram below, three forces $F_1$, $F_2$ and $F_3$ acting on the same object are drawn as vectors. Which diagram shows that the object is in equilibrium?',
    'D', ['A', 'B', 'C'], 'D',
    r'平衡時三個力首尾相接（一個力的箭咀接下一個力的箭尾），沿三角形同一方向繞一圈回到起點。只有 D 的三個箭咀方向循環一致；A、B、C 都有一個力的方向相反，表示合力不為零。',
    r'In equilibrium the three forces are joined head to tail and go round the triangle in the same sense, returning to the starting point. Only in D do the arrows follow one another round the triangle; in A, B and C one force points the wrong way, so the resultant is not zero.',
    fig=opt4([tri_panel({1}), tri_panel({0}), tri_panel({2}), tri_panel(set())])))

# MC7 易：牆上支架的鏈張力
W, th = 40.0, 50
Tc = W / S(th)
Q.append(mc(1,
    r'一個重 40 N 的吊籃掛在牆上支架的 P 點。支架由一支水平輕桿及一條與桿成 $50^\circ$ 的鏈組成，如圖所示。鏈的張力是多少？',
    r'A hanging basket of weight 40 N hangs from point P of a wall bracket. The bracket consists of a horizontal light rod and a chain making $50^\circ$ with the rod, as shown. What is the tension in the chain?',
    N(Tc), [N(W / C(th)), N(W * S(th)), N(W * Tn(th))], 'A',
    r'在 P 點只有鏈的張力有豎直分量（桿是水平的）：$T\sin50^\circ=40$，$T=%s$ N。B：用了 $\cos50^\circ$；C：把 $\sin$ 乘了而不是除；D：用了 $\tan50^\circ$。' % sf(Tc),
    r'At P only the chain tension has a vertical component (the rod is horizontal): $T\sin50^\circ=40$, $T=%s$ N. B: $\cos50^\circ$ used; C: multiplied by $\sin$ instead of dividing; D: $\tan50^\circ$ used.' % sf(Tc),
    **figs(bracket, 50, '40 N')))

# MC8 易：方格紙上兩力，求第三力大小
v1, v2 = (4, 2), (-1, 3)
R = (v1[0] + v2[0], v1[1] + v2[1])
F3 = math.hypot(*R)
Q.append(mc(1,
    r'兩個力 $F_1$ 和 $F_2$ 作用在 O 點，畫在方格紙上，每小格的邊長代表 1 N，如圖所示。要使 O 點處於平衡，需要再加一個力。這個力的大小是多少？',
    r'Two forces $F_1$ and $F_2$ act at point O and are drawn on square grid paper; the side of each small square represents 1 N, as shown. A third force is needed to keep O in equilibrium. What is the magnitude of this force?',
    N(F3), [N(math.hypot(*v1) + math.hypot(*v2)), '8.00 N', N(math.hypot(v1[0] - v2[0], v1[1] - v2[1]))], 'B',
    r'$F_1+F_2=(4-1,\ 2+3)=(3,\ 5)$，大小 $\sqrt{3^2+5^2}=%s$ N；所需的力與它大小相等、方向相反。A：把兩力的大小直接相加；C：把分量 3 和 5 相加；D：用了 $F_1-F_2$。' % sf(F3),
    r'$F_1+F_2=(4-1,\ 2+3)=(3,\ 5)$, magnitude $\sqrt{3^2+5^2}=%s$ N; the required force has the same magnitude in the opposite direction. A: magnitudes simply added; C: components 3 and 5 added; D: $F_1-F_2$ used.' % sf(F3),
    fig=grid(9, 7, (3, 2), [(4, 2, '$F_1$', 'right'), (-1, 3, '$F_2$', 'above')])))

# MC9 易：彈簧秤互相垂直
a1, a2 = 2.4, 1.0
Wk = math.hypot(a1, a2)
Q.append(mc(1,
    r'一名學生用兩個彈簧秤以兩條繩拉着繩結 O，O 下面以第三條繩掛着一個砝碼，系統靜止。兩條繩互相垂直，彈簧秤的讀數分別為 2.4 N 和 1.0 N。砝碼的重量是多少？',
    r'A student uses two spring balances to pull a knot O with two strings, and a weight hangs from O by a third string. The system is at rest. The two strings are perpendicular to each other and the balances read 2.4 N and 1.0 N. What is the weight?',
    N(Wk, 2), [N(a1 + a2, 2), N(a1 - a2, 2), N(math.sqrt(a1 ** 2 - a2 ** 2), 2)], 'A',
    r'兩個拉力互相垂直，它們的合力與重量平衡：$W=\sqrt{2.4^2+1.0^2}=%s$ N。B：直接相加；C：相減；D：用了 $\sqrt{2.4^2-1.0^2}$。' % sf(Wk, 2),
    r'The two pulls are perpendicular and their resultant balances the weight: $W=\sqrt{2.4^2+1.0^2}=%s$ N. B: added; C: subtracted; D: $\sqrt{2.4^2-1.0^2}$ used.' % sf(Wk, 2)))

# MC10 易：走鋼線
W, th = 600.0, 8
Tt = W / (2 * S(th))
Q.append(mc(1,
    r'一名重 600 N 的雜技員靜止地站在鋼線的中點，鋼線的兩段各與水平成 $8.0^\circ$，如圖所示（圖不按比例）。鋼線的張力約是多少？',
    r'An acrobat of weight 600 N stands at rest at the midpoint of a tightrope. Each half of the rope makes $8.0^\circ$ with the horizontal, as shown (not to scale). What is the approximate tension in the rope?',
    N(Tt), [N(W / (2 * C(th))), N(W / S(th)), '300 N'], 'C',
    r'$2T\sin8.0^\circ=600$，$T=%s$ N，遠大於雜技員的重量。A：用了 $\cos$；B：漏了「2」；D：以為每段分擔一半重量。' % sf(Tt),
    r'$2T\sin8.0^\circ=600$, $T=%s$ N, much larger than the weight of the acrobat. A: $\cos$ used; B: factor 2 omitted; D: each half taken to carry half the weight.' % sf(Tt),
    fig=midrope(8, '600 N')))

# MC11 易：為何繩不能水平
Q.append(mc(1,
    r'一條繩繫於兩柱之間，中點掛着一個重物。無論把繩拉得多緊，繩都不能完全水平。以下哪一項是最好的解釋？',
    r'A rope is tied between two posts and a load hangs from its midpoint. No matter how tightly the rope is pulled, it cannot be perfectly horizontal. Which of the following is the best explanation?',
    ('水平的繩的張力沒有豎直分量，不能與重物的重量平衡', 'A horizontal rope has no vertical component of tension to balance the weight of the load'),
    [('繩的張力不能大於重物的重量', 'The tension in the rope cannot be greater than the weight of the load'),
     ('兩段繩的張力大小必定不同', 'The tensions in the two halves of the rope must be different'),
     ('繩本身的重量令繩下垂', 'The weight of the rope itself makes it sag')], 'D',
    r'重物的重量只能由張力的豎直分量 $2T\sin\theta$ 平衡。若 $\theta=0$，豎直分量為零，不論 $T$ 多大都不能平衡。A 錯：張力可遠大於重量；B 錯：對稱時兩段張力相同；C：題目討論的是掛着重物的情況，即使繩無重量也不能水平。',
    r'The weight can only be balanced by the vertical components of tension, $2T\sin\theta$. If $\theta=0$ this is zero however large $T$ is. A is wrong: the tension can be much larger than the weight; B is wrong: by symmetry the tensions are equal; C: even a weightless rope could not be horizontal with a load on it.'))

# MC12 易：攀石者
m, th = 70.0, 15
W = m * g
Tr = W / C(th)
Q.append(mc(1,
    r'一名 70 kg 的攀石者雙腳撐着一幅光滑的豎直牆，以一條繩吊着，保持靜止。繩與牆成 $15^\circ$，如圖所示。把攀石者視作在 P 點的質點，牆施於他的力是水平的。繩的張力是多少？' + GZ,
    r'A 70 kg climber hangs at rest on a rope with his feet pressing against a smooth vertical wall. The rope makes $15^\circ$ with the wall, as shown. Treat the climber as a particle at P; the force from the wall on him is horizontal. What is the tension in the rope?' + GE,
    N(Tr), [N(W * C(th)), N(W), N(W / S(th))], 'B',
    r'牆的力是水平的，所以只有張力的豎直分量平衡重量：$T\cos15^\circ=mg=%s$ N，$T=%s$ N。A：乘了 $\cos$；C：忽略了角度；D：用了 $\sin$（角是與豎直牆所成的）。' % (sf(W), sf(Tr)),
    r'The wall force is horizontal, so only the vertical component of tension balances the weight: $T\cos15^\circ=mg=%s$ N, $T=%s$ N. A: multiplied by $\cos$; C: angle ignored; D: $\sin$ used (the angle is with the vertical wall).' % (sf(W), sf(Tr)),
    **figs(climber, 15)))

# MC13 易：吊鈎兩條吊索
W, th = 1200.0, 25
Ts = W / (2 * C(th))
Q.append(mc(1,
    r'起重機的吊鈎以兩條相同的吊索吊起一個重 1200 N 的木箱，木箱靜止。每條吊索與豎直成 $25^\circ$，如圖所示。每條吊索的張力是多少？',
    r'The hook of a crane holds a crate of weight 1200 N at rest using two identical slings. Each sling makes $25^\circ$ with the vertical, as shown. What is the tension in each sling?',
    N(Ts), [N(W / (2 * S(th))), '600 N', N(W / C(th))], 'A',
    r'$2T\cos25^\circ=1200$，$T=%s$ N。B：用了 $\sin$（角是與豎直所成的）；C：忽略角度；D：漏了「2」。' % sf(Ts),
    r'$2T\cos25^\circ=1200$, $T=%s$ N. B: $\sin$ used (the angle is with the vertical); C: angle ignored; D: factor 2 omitted.' % sf(Ts),
    fig=slings(25, '1200 N')))

# MC14 易：繫泊的船（俯視）
Cf, Wf = 150.0, 80.0
Tb = math.hypot(Cf, Wf)
Q.append(mc(1,
    r'一艘小船以一條水平繩繫於河岸上的柱，保持靜止。水流施於船的力為 150 N（沿河岸方向），風施於船的力為 80 N（垂直於河岸，把船推離岸）。其他水平力可略去不計。繩的張力是多少？',
    r'A small boat is tied to a post on the river bank by a horizontal rope and stays at rest. The current exerts a force of 150 N on the boat (parallel to the bank) and the wind exerts a force of 80 N (perpendicular to the bank, pushing the boat away from it). Other horizontal forces are negligible. What is the tension in the rope?',
    N(Tb, 3), [N(Cf + Wf, 3), N(Cf - Wf, 2), N(Cf, 3)], 'D',
    r'繩的張力與另外兩力的合力平衡：$T=\sqrt{150^2+80^2}=%s$ N。A：直接相加；B：相減；C：只考慮水流的力。' % sf(Tb),
    r'The tension balances the resultant of the other two forces: $T=\sqrt{150^2+80^2}=%s$ N. A: added; B: subtracted; C: only the current considered.' % sf(Tb)))

# MC15 易：拿走一個力
Q.append(mc(1,
    r'三個共點力 $F_1$、$F_2$ 和 $F_3$ 作用在一個物體上，物體處於平衡。若突然移除 $F_1$，在那一刻物體所受的合力是怎樣的？',
    r'Three concurrent forces $F_1$, $F_2$ and $F_3$ act on an object which is in equilibrium. If $F_1$ is suddenly removed, what is the resultant force on the object at that instant?',
    ('大小等於 $F_1$，方向與 $F_1$ 相反', 'Equal in magnitude to $F_1$ and opposite to $F_1$ in direction'),
    [('零', 'Zero'), ('大小等於 $F_1$，方向與 $F_1$ 相同', 'Equal in magnitude to $F_1$ and in the same direction as $F_1$'),
     ('大小等於 $F_2+F_3$ 的大小之和', 'Equal to the sum of the magnitudes of $F_2$ and $F_3$')], 'C',
    r'平衡時 $F_2$ 和 $F_3$ 的合力與 $F_1$ 大小相等、方向相反。移除 $F_1$ 後，剩下的合力就是 $F_2+F_3$，即與 $F_1$ 方向相反。B：剩下的兩力仍在，合力不為零；D：力要用向量相加。',
    r'In equilibrium the resultant of $F_2$ and $F_3$ is equal and opposite to $F_1$. Once $F_1$ is removed the resultant is $F_2+F_3$, i.e. opposite to $F_1$. B: the other two forces still act; D: forces must be added as vectors.'))

# ---------- 中 ----------
# MC16 中：兩條不同角度的鋼纜（招牌）
W, a, b = 80.0, 40, 20
TP, TQ = two(W, a, b)
Q.append(mc(2,
    r'一個重 80 N 的招牌以兩條鋼纜 P 和 Q 掛在天花板下，兩條鋼纜在 O 點相接。P 與天花板成 $40^\circ$，Q 與天花板成 $20^\circ$，如圖所示。P 的張力是多少？',
    r'A sign of weight 80 N hangs from a ceiling by two cables P and Q which meet at point O. P makes $40^\circ$ and Q makes $20^\circ$ with the ceiling, as shown. What is the tension in P?',
    N(TP), [N(TQ), N(W / (2 * S(a))), N(W * S(b) / S(a + b))], 'D',
    r'水平：$T_P\cos40^\circ=T_Q\cos20^\circ$；豎直：$T_P\sin40^\circ+T_Q\sin20^\circ=80$。解得 $T_P=\dfrac{80\cos20^\circ}{\sin60^\circ}=%s$ N，$T_Q=%s$ N。A：求了 Q 的張力（即把兩個角對調）；B：當作對稱懸掛；C：分子用了 $\sin20^\circ$。' % (sf(TP), sf(TQ)),
    r'Horizontally: $T_P\cos40^\circ=T_Q\cos20^\circ$; vertically: $T_P\sin40^\circ+T_Q\sin20^\circ=80$. Solving, $T_P=\dfrac{80\cos20^\circ}{\sin60^\circ}=%s$ N and $T_Q=%s$ N. A: tension in Q (i.e. angles swapped); B: treated as symmetric; C: $\sin20^\circ$ in the numerator.' % (sf(TP), sf(TQ)),
    fig=hang([dict(a=40, side=-1, lab='P', alab=r'$40^\circ$'), dict(a=20, side=1, lab='Q', alab=r'$20^\circ$', r=0.75)], '80 N', H=1.6)))

# MC17 中：燈籠兩條繩 60° 與 20°，求 20° 那條
m, a, b = 2.5, 60, 20
W = m * g
TL, TR = two(W, a, b)
Q.append(mc(2,
    r'一個 2.5 kg 的燈籠以兩條輕繩掛着，左繩與水平成 $60^\circ$，右繩與水平成 $20^\circ$，如圖所示。右繩的張力是多少？' + GZ,
    r'A 2.5 kg lantern is supported by two light strings. The left string makes $60^\circ$ and the right string makes $20^\circ$ with the horizontal, as shown. What is the tension in the right string?' + GE,
    N(TR), [N(TL), N(W * S(b) / S(a + b)), N(W / (2 * S(b)))], 'B',
    r'$T_R=\dfrac{W\cos60^\circ}{\sin(60^\circ+20^\circ)}=\dfrac{%s\times\cos60^\circ}{\sin80^\circ}=%s$ N（較斜的繩張力較大：$T_L=%s$ N）。A：求了左繩；C：分子用了 $\sin20^\circ$；D：當作對稱懸掛。' % (sf(W), sf(TR), sf(TL)),
    r'$T_R=\dfrac{W\cos60^\circ}{\sin(60^\circ+20^\circ)}=\dfrac{%s\times\cos60^\circ}{\sin80^\circ}=%s$ N (the steeper string has the larger tension: $T_L=%s$ N). A: left string; C: $\sin20^\circ$ in the numerator; D: treated as symmetric.' % (sf(W), sf(TR), sf(TL)),
    fig=hang([dict(a=60, side=-1, alab=r'$60^\circ$'), dict(a=20, side=1, alab=r'$20^\circ$', r=0.9)], '2.5 kg', H=1.5)))

# MC18 中：一條水平繩 + 一條斜繩（雀鳥餵食器）
m, th = 1.8, 55
W = m * g
Th = W / Tn(th)
Q.append(mc(2,
    r'一個 1.8 kg 的雀鳥餵食器以兩條輕繩掛着：一條水平地連到牆上，另一條與天花板成 $55^\circ$，如圖所示。水平繩的張力是多少？' + GZ,
    r'A 1.8 kg bird feeder is supported by two light strings: one is horizontal and tied to a wall, the other makes $55^\circ$ with the ceiling, as shown. What is the tension in the horizontal string?' + GE,
    N(Th), [N(W * Tn(th)), N(W / S(th)), N(W * C(th))], 'C',
    r'斜繩：$T\sin55^\circ=W$，$T=%s$ N；水平：$T_h=T\cos55^\circ=\dfrac{W}{\tan55^\circ}=%s$ N。A：乘了 $\tan$；B：求了斜繩的張力；D：用 $W\cos55^\circ$。' % (sf(W / S(th)), sf(Th)),
    r'Inclined string: $T\sin55^\circ=W$, $T=%s$ N; horizontally $T_h=T\cos55^\circ=\dfrac{W}{\tan55^\circ}=%s$ N. A: multiplied by $\tan$; B: tension in the inclined string; D: $W\cos55^\circ$ used.' % (sf(W / S(th)), sf(Th)),
    fig=hang([dict(a=55, side=-1, alab=r'$55^\circ$'), dict(a=0.0001, side=1, kind='w', len=2.0)], '1.8 kg', H=1.8)))

# MC19 中：水平力拉開，求重量
F, th = 6.0, 35
Wb = F / Tn(th)
Q.append(mc(2,
    r'一個小球以輕繩掛在天花板下。一個 6.0 N 的水平力 $F$ 把小球拉向一旁，小球靜止時繩與豎直成 $35^\circ$，如圖所示。小球的重量是多少？',
    r'A small ball hangs from a ceiling by a light string. A horizontal force $F$ of 6.0 N pulls the ball aside, and when the ball is at rest the string makes $35^\circ$ with the vertical, as shown. What is the weight of the ball?',
    N(Wb), [N(F * Tn(th)), N(F / S(th)), N(F * C(th))], 'A',
    r'$T\sin35^\circ=F$，$T\cos35^\circ=W$，所以 $\tan35^\circ=\dfrac{F}{W}$，$W=\dfrac{6.0}{\tan35^\circ}=%s$ N。B：$F\tan35^\circ$（把比例倒轉）；C：求了張力 $T$；D：$F\cos35^\circ$。' % sf(Wb),
    r'$T\sin35^\circ=F$ and $T\cos35^\circ=W$, so $\tan35^\circ=\dfrac{F}{W}$ and $W=\dfrac{6.0}{\tan35^\circ}=%s$ N. B: $F\tan35^\circ$ (ratio inverted); C: the tension $T$; D: $F\cos35^\circ$.' % sf(Wb),
    fig=pend(35, (0, '$F$ = 6.0 N'))))

# MC20 中：V 形槽（對稱）
W, a = 5.0, 40
Nn = W / (2 * C(a))
Q.append(mc(2,
    r'一個重 5.0 N 的光滑圓柱放在一個 V 形槽內，槽的兩個面都與水平成 $40^\circ$，如圖所示（側視圖）。每個面施於圓柱的法向反作用力是多少？',
    r'A smooth cylinder of weight 5.0 N rests in a V-shaped groove. Both faces of the groove make $40^\circ$ with the horizontal, as shown (side view). What is the normal reaction exerted by each face on the cylinder?',
    N(Nn), [N(W / (2 * S(a))), '2.50 N', N(W * C(a) / 2)], 'D',
    r'法向反作用力垂直於面，與豎直成 $40^\circ$。豎直方向：$2R\cos40^\circ=5.0$，$R=%s$ N。A：以為法向力與豎直成 $50^\circ$；B：忽略角度；C：乘了 $\cos$ 而不是除。' % sf(Nn),
    r'Each normal reaction is perpendicular to its face, so it makes $40^\circ$ with the vertical. Vertically: $2R\cos40^\circ=5.0$, $R=%s$ N. A: normal force taken as $50^\circ$ to the vertical; B: angle ignored; C: multiplied by $\cos$ instead of dividing.' % sf(Nn),
    fig=vgroove(40, 40)))

# MC21 中：球在光滑斜面上靠牆
W, th = 12.0, 30
Nw = W * Tn(th)
Q.append(mc(2,
    r'一個重 12 N 的光滑球放在一個與水平成 $30^\circ$ 的光滑斜面上，並靠着一幅光滑的豎直牆，保持靜止，如圖所示。牆施於球的力是多少？',
    r'A smooth ball of weight 12 N rests on a smooth plane inclined at $30^\circ$ to the horizontal and against a smooth vertical wall, as shown. What is the force exerted by the wall on the ball?',
    N(Nw), [N(W * S(th), 2), N(W / C(th)), N(W / Tn(th))], 'B',
    r'球受重量 $W$（向下）、牆的水平力 $N$、斜面的法向力 $R$（與豎直成 $30^\circ$）。豎直：$R\cos30^\circ=W$；水平：$R\sin30^\circ=N$。所以 $N=W\tan30^\circ=%s$ N。A：$W\sin30^\circ$；C：求了斜面的力 $R$；D：$W/\tan30^\circ$。' % sf(Nw),
    r'Forces on the ball: weight $W$ (down), horizontal wall force $N$, normal force $R$ from the plane ($30^\circ$ to the vertical). Vertically $R\cos30^\circ=W$; horizontally $R\sin30^\circ=N$. So $N=W\tan30^\circ=%s$ N. A: $W\sin30^\circ$; C: the plane’s force $R$; D: $W/\tan30^\circ$.' % sf(Nw),
    fig=inc_wall(30, '12 N')))

# MC22 中：光滑斜面 + 水平力
W, th = 20.0, 30
Fh = W * Tn(th)
Q.append(mc(2,
    r'一個重 20 N 的方塊被一個水平力 $F$ 推着，靜止在一個與水平成 $30^\circ$ 的光滑斜面上，如圖所示。$F$ 的大小是多少？',
    r'A block of weight 20 N is held at rest on a smooth plane inclined at $30^\circ$ to the horizontal by a horizontal force $F$, as shown. What is the magnitude of $F$?',
    N(Fh), ['10.0 N', N(W * C(th)), N(W / C(th))], 'C',
    r'沿斜面方向：$F\cos30^\circ=W\sin30^\circ$，$F=W\tan30^\circ=%s$ N。A：$W\sin30^\circ$（把 $F$ 當作與斜面平行）；B：$W\cos30^\circ$；D：$W/\cos30^\circ$ 是斜面施的法向力。' % sf(Fh),
    r'Along the plane: $F\cos30^\circ=W\sin30^\circ$, so $F=W\tan30^\circ=%s$ N. A: $W\sin30^\circ$ ($F$ treated as parallel to the plane); B: $W\cos30^\circ$; D: $W/\cos30^\circ$ is the normal force from the plane.' % sf(Fh),
    fig=inc_force(30, '$F$', '20 N')))

# MC23 中：滑翔機勻速滑翔，求阻力
W, th = 3.0e3, 12
D = W * S(th)
Q.append(mc(2,
    r'一架重 $3.0\times10^{3}$ N 的滑翔機沿一條與水平成 $12^\circ$ 的直線以勻速度向下滑翔。滑翔機受三個力：重量 $W$、垂直於運動方向的升力 $L$ 及與運動方向相反的空氣阻力 $D$，如圖所示。$D$ 的大小是多少？',
    r'A glider of weight $3.0\times10^{3}$ N glides downwards at constant velocity along a straight line at $12^\circ$ to the horizontal. Three forces act on it: weight $W$, lift $L$ perpendicular to the direction of motion and air resistance $D$ opposite to the direction of motion, as shown. What is the magnitude of $D$?',
    N(D), [N(W * C(th)), N(W * Tn(th)), r'$%s$ N' % sci(W / S(th))], 'A',
    r'沿運動方向合力為零：$D=W\sin12^\circ=%s$ N。B：$W\cos12^\circ$ 是升力；C：用了 $\tan$；D：除了 $\sin$。' % sf(D),
    r'Along the direction of motion the net force is zero: $D=W\sin12^\circ=%s$ N. B: $W\cos12^\circ$ is the lift; C: $\tan$ used; D: divided by $\sin$.' % sf(D),
    fig=glider(12)))

# MC24 中：判斷題（吊環運動員張開手臂）
Q.append(mc(2,
    r'一名體操運動員靜止地吊在兩個吊環上，兩條吊環繩對稱地與豎直成相同角度。他慢慢把兩臂向外張開，使兩條繩與豎直所成的角增大，並再次保持靜止。以下哪些陳述正確？\par (1) 每條繩的張力增加。\par (2) 兩條繩張力的合力不變。\par (3) 每條繩張力的豎直分量不變。',
    r'A gymnast hangs at rest from two rings. The two ring ropes make equal angles with the vertical on either side. He slowly spreads his arms so that the angle each rope makes with the vertical increases, and he is again at rest. Which of the following statements are correct?\par (1) The tension in each rope increases.\par (2) The resultant of the two tensions is unchanged.\par (3) The vertical component of tension in each rope is unchanged.',
    st('123'), [st('1'), st('12'), st('23')], 'D',
    r'兩條繩張力的合力必須與重量平衡，所以 (2) 對；每條繩的豎直分量 $T\cos\theta=W/2$ 不變，(3) 對；$\theta$ 增大，$\cos\theta$ 減小，所以 $T$ 增加，(1) 對。',
    r'The resultant of the two tensions must balance the weight, so (2) is correct; the vertical component of each, $T\cos\theta=W/2$, is unchanged, so (3) is correct; as $\theta$ increases $\cos\theta$ decreases, so $T$ increases and (1) is correct.'))

# MC25 中：側拉繩救車
F, th = 500.0, 6
Tm = F / (2 * S(th))
Q.append(mc(2,
    r'一輛陷在泥中的汽車以一條拉緊的繩繫於一棵樹。一名學生在繩的中點 M 以垂直於繩原來方向的力 $F=500$ N 拉繩，M 靜止時繩的兩段各與原來的直線成 $6.0^\circ$，如圖所示（俯視圖，不按比例）。繩的張力是多少？',
    r'A car stuck in mud is tied to a tree by a taut rope. A student pulls the midpoint M of the rope with a force $F=500$ N perpendicular to the original line of the rope. When M is at rest each half of the rope makes $6.0^\circ$ with the original line, as shown (top view, not to scale). What is the tension in the rope?',
    N(Tm), ['500 N', N(F / S(th)), '250 N'], 'B',
    r'在 M 點：$2T\sin6.0^\circ=500$，$T=%s$ N，比 $F$ 大得多。A：以為張力等於拉力 $F$；C：漏了「2」；D：以為每段分擔一半。' % sf(Tm),
    r'At M: $2T\sin6.0^\circ=500$, $T=%s$ N, much larger than $F$. A: tension taken to equal $F$; C: factor 2 omitted; D: each half taken to carry half of $F$.' % sf(Tm),
    **figs(topview_car, 6)))

# MC26 中：5-12-13 兩力夾角
Q.append(mc(2,
    r'三個大小分別為 5.0 N、12 N 和 13 N 的共點力作用在一個物體上，物體處於平衡。5.0 N 和 12 N 兩個力之間的夾角是多少？',
    r'Three concurrent forces of magnitudes 5.0 N, 12 N and 13 N act on an object, which is in equilibrium. What is the angle between the 5.0 N and the 12 N forces?',
    r'$90^\circ$', [dg(deg(math.atan(5 / 12))), dg(deg(math.atan(12 / 5))), dg(180 - deg(math.atan(5 / 12)))], 'A',
    r'5.0 N 和 12 N 的合力必須是 13 N。因為 $5.0^2+12^2=13^2$，兩力互相垂直，夾角為 $90^\circ$。B、C：是 13 N 的合力與其中一力所成的角；D：是 12 N 與 13 N 兩力之間的夾角。',
    r'The resultant of the 5.0 N and 12 N forces must be 13 N. Since $5.0^2+12^2=13^2$ the two forces are perpendicular, so the angle is $90^\circ$. B, C: angles between the 13 N resultant and one force; D: the angle between the 12 N and 13 N forces.'))

# MC27 中：力桌（兩力 120°）
p, q, ang = 5.0, 8.0, 120
Rx, Ry = p + q * C(ang), q * S(ang)
Rr = math.hypot(Rx, Ry)
Q.append(mc(2,
    r'三個彈簧秤放在水平桌上，以三條繩拉着一個小環 O，O 靜止。彈簧秤 X 的讀數為 5.0 N，彈簧秤 Y 的讀數為 8.0 N，兩條繩之間的夾角為 $120^\circ$。彈簧秤 Z 的讀數是多少？（摩擦可略去不計。）',
    r'Three spring balances lie on a horizontal table and pull a small ring O with three strings. O is at rest. Balance X reads 5.0 N and balance Y reads 8.0 N, and the angle between their strings is $120^\circ$. What is the reading of balance Z? (Friction is negligible.)',
    N(Rr, 2), ['13 N', '3.0 N', N(math.hypot(p, q))], 'C',
    r'取 X 的方向為 $x$ 軸：合力分量 $(5.0+8.0\cos120^\circ,\ 8.0\sin120^\circ)=(1.0,\ %s)$，大小 $=%s$ N。A：直接相加；B：相減；D：當作兩力互相垂直。' % (sf(Ry), sf(Rr, 2)),
    r'Take X along the $x$-axis: resultant components $(5.0+8.0\cos120^\circ,\ 8.0\sin120^\circ)=(1.0,\ %s)$, magnitude $=%s$ N. A: added; B: subtracted; D: forces taken as perpendicular.' % (sf(Ry), sf(Rr, 2))))

# MC28 中：攀石者，由張力求角
m, Tg = 65.0, 680.0
W = m * g
th = deg(math.acos(W / Tg))
Q.append(mc(2,
    r'一名 65 kg 的攀石者雙腳撐着光滑的豎直牆，以繩吊着保持靜止。牆施於他的力是水平的，繩的張力為 680 N。繩與牆所成的角是多少？' + GZ,
    r'A 65 kg climber hangs at rest on a rope with his feet against a smooth vertical wall. The force from the wall on him is horizontal and the tension in the rope is 680 N. What is the angle between the rope and the wall?' + GE,
    dg(th), [dg(90 - th), dg(deg(math.atan(W / Tg))), dg(deg(math.acos(m * 10 / Tg)))], 'D',
    r'$T\cos\theta=mg$：$\cos\theta=\dfrac{%s}{680}$，$\theta=%s^\circ$。A：求了繩與水平所成的角；B：用了 $\tan\theta=mg/T$；C：取了 $g=10$ m s$^{-2}$。' % (sf(W), sf(th)),
    r'$T\cos\theta=mg$: $\cos\theta=\dfrac{%s}{680}$, $\theta=%s^\circ$. A: angle with the horizontal; B: $\tan\theta=mg/T$ used; C: $g=10$ m s$^{-2}$ used.' % (sf(W), sf(th))))

# MC29 中：水平線拉燈，求角
m, F = 3.0, 12.0
W = m * g
th = deg(math.atan(F / W))
Q.append(mc(2,
    r'一盞 3.0 kg 的燈以一條輕繩掛在天花板下。一條水平細線以 12 N 的力把燈拉向一旁，燈靜止。繩與豎直所成的角是多少？' + GZ,
    r'A 3.0 kg lamp hangs from a ceiling by a light cord. A horizontal thread pulls the lamp aside with a force of 12 N and the lamp is at rest. What is the angle between the cord and the vertical?' + GE,
    dg(th), [dg(deg(math.asin(F / W))), dg(90 - th), dg(deg(math.atan(F / m)))], 'B',
    r'$\tan\theta=\dfrac{F}{W}=\dfrac{12}{%s}$，$\theta=%s^\circ$。A：用了 $\sin\theta=F/W$（$W$ 不是張力）；C：與水平所成的角；D：用質量代替重量。' % (sf(W), sf(th)),
    r'$\tan\theta=\dfrac{F}{W}=\dfrac{12}{%s}$, $\theta=%s^\circ$. A: $\sin\theta=F/W$ used ($W$ is not the tension); C: angle with the horizontal; D: mass used instead of weight.' % (sf(W), sf(th))))

# MC30 中：街燈掛在兩幢大廈之間（不對稱）
W, a, b = 150.0, 12, 18
TL, TR = two(W, a, b)
Q.append(mc(2,
    r'一盞重 150 N 的街燈以兩條鋼纜掛在兩幢大廈之間，左纜與水平成 $12^\circ$，右纜與水平成 $18^\circ$，如圖所示。左纜的張力是多少？',
    r'A street lamp of weight 150 N is hung between two buildings by two cables. The left cable makes $12^\circ$ and the right cable makes $18^\circ$ with the horizontal, as shown. What is the tension in the left cable?',
    N(TL), [N(TR), N(W / (2 * S(b))), N(W / (2 * S(a)))], 'A',
    r'$T_L=\dfrac{W\cos18^\circ}{\sin30^\circ}=%s$ N，$T_R=\dfrac{W\cos12^\circ}{\sin30^\circ}=%s$ N。B：求了右纜（兩角對調）；C、D：當作對稱懸掛，只用其中一個角。' % (sf(TL), sf(TR)),
    r'$T_L=\dfrac{W\cos18^\circ}{\sin30^\circ}=%s$ N and $T_R=\dfrac{W\cos12^\circ}{\sin30^\circ}=%s$ N. B: right cable (angles swapped); C, D: treated as symmetric using only one of the angles.' % (sf(TL), sf(TR)),
    fig=hang([dict(a=12, side=-1, kind='w', len=3.2, alab=r'$12^\circ$', r=1.4), dict(a=18, side=1, kind='w', len=2.6, alab=r'$18^\circ$', r=1.1)], '150 N', H=1.6, O_lab=False)))

# MC31 中：閉合三角形的意義
Q.append(mc(2,
    r'作用在一個物體上的三個力 $P$、$Q$ 和 $R$ 按比例首尾相接畫成下圖。以下哪項正確？',
    r'Three forces $P$, $Q$ and $R$ acting on an object are drawn to scale head to tail as shown. Which of the following is correct?',
    ('物體所受的合力為零', 'The resultant force on the object is zero'),
    [('$R$ 是 $P$ 和 $Q$ 的合力', '$R$ is the resultant of $P$ and $Q$'),
     ('物體沿 $R$ 的方向加速', 'The object accelerates in the direction of $R$'),
     ('$P$ 和 $R$ 的合力與 $Q$ 相同', 'The resultant of $P$ and $R$ is the same as $Q$')], 'C',
    r'三個力首尾相接組成閉合三角形，表示 $P+Q+R=0$，合力為零。$P$ 和 $Q$ 的合力與 $R$ 大小相等但方向相反，所以 A、D 錯；合力為零，物體不會加速，B 錯。',
    r'The three forces form a closed triangle head to tail, so $P+Q+R=0$ and the resultant is zero. The resultant of $P$ and $Q$ is equal in size but opposite in direction to $R$, so A and D are wrong; with zero resultant the object does not accelerate, so B is wrong.',
    fig=PIC + tri_panel(set(), ('$P$', '$Q$', '$R$')) + END))

# MC32 中：判斷題（水平力逐漸增大）
Q.append(mc(2,
    r'一個重 $W$ 的擺錘以輕繩掛着。一個水平力 $F$ 由零開始慢慢增大，擺錘每一刻都可視為處於平衡。以下哪些陳述正確？\par (1) 繩的張力隨 $F$ 增大而增加。\par (2) 繩的張力可以小於 $W$。\par (3) 繩的張力的豎直分量一直等於 $W$。',
    r'A pendulum bob of weight $W$ hangs on a light string. A horizontal force $F$ is slowly increased from zero, and the bob can be regarded as in equilibrium at every instant. Which of the following statements are correct?\par (1) The tension in the string increases as $F$ increases.\par (2) The tension in the string can be smaller than $W$.\par (3) The vertical component of the tension is always equal to $W$.',
    st('13'), [st('1'), st('23'), st('123')], 'B',
    r'平衡時 $T\cos\theta=W$，所以 (3) 對；$T=\sqrt{W^2+F^2}$，$F$ 增大時 $T$ 增加，(1) 對；$T\ge W$，不可小於 $W$，(2) 錯。',
    r'In equilibrium $T\cos\theta=W$, so (3) is correct; $T=\sqrt{W^2+F^2}$ increases with $F$, so (1) is correct; $T\ge W$ and can never be smaller than $W$, so (2) is wrong.'))

# MC33 中：兩個彈簧秤與豎直成不同角
TPv, a, b = 4.0, 30, 45
TQv = TPv * S(a) / S(b)
Wv = TPv * C(a) + TQv * C(b)
Q.append(mc(2,
    r'一個砝碼以兩個彈簧秤 P 和 Q 掛着，靜止。P 與豎直成 $30^\circ$，讀數為 4.0 N；Q 與豎直成 $45^\circ$，如圖所示。Q 的讀數是多少？',
    r'A weight is held at rest by two spring balances P and Q. P makes $30^\circ$ with the vertical and reads 4.0 N; Q makes $45^\circ$ with the vertical, as shown. What is the reading of Q?',
    N(TQv), ['4.00 N', N(TPv * C(a) / C(b)), N(TPv * S(b) / S(a))], 'A',
    r'水平分量相等：$4.0\sin30^\circ=T_Q\sin45^\circ$，$T_Q=%s$ N。B：以為兩秤讀數相同；C：用了豎直分量相等；D：把比例倒轉。' % sf(TQv),
    r'Horizontal components are equal: $4.0\sin30^\circ=T_Q\sin45^\circ$, so $T_Q=%s$ N. B: readings assumed equal; C: vertical components equated; D: ratio inverted.' % sf(TQv),
    fig=hang([dict(a=60, side=-1, lab='P', alab=r'$30^\circ$', ref='v', r=0.8, R=1.25), dict(a=45, side=1, lab='Q', alab=r'$45^\circ$', ref='v', r=0.6, R=1.0)], '', H=2.9, balance=True)))

# MC34 中：已知斜繩張力求重量
T1, th = 30.0, 50
Wd = T1 * S(th)
Q.append(mc(2,
    r'一個物體以兩條輕繩掛着，靜止：一條繩水平，另一條繩與水平成 $50^\circ$，張力為 30 N。物體的重量是多少？',
    r'An object is held at rest by two light strings: one is horizontal and the other makes $50^\circ$ with the horizontal and has a tension of 30 N. What is the weight of the object?',
    N(Wd), [N(T1 * C(th)), N(T1 / S(th)), N(T1 * Tn(th))], 'D',
    r'水平繩沒有豎直分量，所以 $W=30\sin50^\circ=%s$ N。A：$30\cos50^\circ$ 是水平繩的張力；B：除了 $\sin$；C：用了 $\tan$。' % sf(Wd),
    r'The horizontal string has no vertical component, so $W=30\sin50^\circ=%s$ N. A: $30\cos50^\circ$ is the tension in the horizontal string; B: divided by $\sin$; C: $\tan$ used.' % sf(Wd)))

# MC35 中：方格紙，第三力的大小與方向
v1, v2 = (5, 1), (-2, 3)
Rv = (v1[0] + v2[0], v1[1] + v2[1])
ang = deg(math.atan2(Rv[1], Rv[0]))
Q.append(mc(2,
    r'兩個力 $F_1$ 和 $F_2$ 作用在 O 點，畫在方格紙上，每小格的邊長代表 1 N，如圖所示。要使 O 點平衡所需的第三個力是怎樣的？',
    r'Two forces $F_1$ and $F_2$ act at point O and are drawn on square grid paper; the side of each small square represents 1 N, as shown. What is the third force needed to keep O in equilibrium?',
    (r'5.0 N，指向左下方，與水平成 $%s^\circ$' % sf(ang, 3), r'5.0 N, pointing down to the left at $%s^\circ$ to the horizontal' % sf(ang, 3)),
    [(r'5.0 N，指向右上方，與水平成 $%s^\circ$' % sf(ang, 3), r'5.0 N, pointing up to the right at $%s^\circ$ to the horizontal' % sf(ang, 3)),
     (r'5.0 N，指向左下方，與水平成 $%s^\circ$' % sf(90 - ang, 3), r'5.0 N, pointing down to the left at $%s^\circ$ to the horizontal' % sf(90 - ang, 3)),
     (r'8.7 N，指向左下方，與水平成 $%s^\circ$' % sf(ang, 3), r'8.7 N, pointing down to the left at $%s^\circ$ to the horizontal' % sf(ang, 3))], 'B',
    r'$F_1+F_2=(5-2,\ 1+3)=(3,\ 4)$，大小 5.0 N，與水平成 $\tan^{-1}\dfrac{4}{3}=%s^\circ$ 指向右上。所需的力大小相同、方向相反，即指向左下。A：是合力本身；C：角度用了 $\tan^{-1}\dfrac{3}{4}$；D：把兩力的大小相加（$5.10+3.61$）。' % sf(ang, 3),
    r'$F_1+F_2=(5-2,\ 1+3)=(3,\ 4)$, magnitude 5.0 N at $\tan^{-1}\dfrac{4}{3}=%s^\circ$ above the horizontal, pointing up to the right. The required force is equal and opposite, i.e. down to the left. A: the resultant itself; C: $\tan^{-1}\dfrac{3}{4}$ used; D: magnitudes added ($5.10+3.61$).' % sf(ang, 3),
    fig=grid(9, 5, (3, 1), [(5, 1, '$F_1$', 'right'), (-2, 3, '$F_2$', 'above')])))
assert abs(math.hypot(*v1) + math.hypot(*v2) - 8.71) < 0.01

# MC36 中：書靜止在粗糙斜面
m, th = 1.2, 25
W = m * g
Q.append(mc(2,
    r'一本 1.2 kg 的書靜止在一塊與水平成 $25^\circ$ 的粗糙木板上。木板施於書的總力（法向反作用力與摩擦力的合力）的大小是多少？' + GZ,
    r'A 1.2 kg book rests on a rough board inclined at $25^\circ$ to the horizontal. What is the magnitude of the total force exerted by the board on the book (the resultant of the normal reaction and friction)?' + GE,
    N(W), [N(W * C(th)), N(W * S(th)), N(W * (C(th) + S(th)))], 'C',
    r'書只受兩個「施力者」：地球（重量 $W$）和木板。三力（$W$、$R$、$f$）平衡，所以 $R$ 與 $f$ 的合力與 $W$ 大小相等、方向豎直向上：$%s$ N。A：只是法向反作用力；B：只是摩擦力；D：把兩個分量直接相加。' % sf(W),
    r'The book is acted on by the Earth (weight $W$) and the board. The three forces ($W$, $R$, $f$) are in equilibrium, so the resultant of $R$ and $f$ is equal to $W$ and points vertically upwards: $%s$ N. A: normal reaction only; B: friction only; D: the two components simply added.' % sf(W)))

# MC37 中：兩人以繩抬水桶
W, ang = 150.0, 50
Tb = W / (2 * C(ang / 2))
Q.append(mc(2,
    r'兩名學生各用一條繩抬起一個重 150 N 的水桶，並使它靜止。兩條繩繫於水桶手柄的同一點，兩繩之間的夾角為 $50^\circ$，且對稱於豎直線。每條繩的張力是多少？',
    r'Two students each use a rope to hold a bucket of weight 150 N at rest. Both ropes are tied to the same point on the handle, the angle between them is $50^\circ$, and they are symmetric about the vertical. What is the tension in each rope?',
    N(Tb), ['75.0 N', N(W / (2 * C(ang))), N(W / (2 * S(ang / 2)))], 'A',
    r'每條繩與豎直成 $25^\circ$：$2T\cos25^\circ=150$，$T=%s$ N。B：忽略角度；C：誤用 $50^\circ$ 作為每條繩與豎直的角；D：用了 $\sin25^\circ$。' % sf(Tb),
    r'Each rope makes $25^\circ$ with the vertical: $2T\cos25^\circ=150$, $T=%s$ N. B: angle ignored; C: $50^\circ$ wrongly taken as each rope’s angle to the vertical; D: $\sin25^\circ$ used.' % sf(Tb)))

# MC38 中：箱子靜止在粗糙地面，斜拉
m, F, th = 20.0, 50.0, 30
W = m * g
R = W - F * S(th)
Q.append(mc(2,
    r'一個 20 kg 的箱子放在粗糙的水平地面上。一條繩以 50 N 的力斜向上拉箱子，繩與水平成 $30^\circ$，箱子仍然靜止，如圖所示。地面施於箱子的法向反作用力是多少？' + GZ,
    r'A 20 kg box rests on a rough horizontal floor. A rope pulls the box with a force of 50 N at $30^\circ$ above the horizontal, and the box remains at rest, as shown. What is the normal reaction exerted by the floor on the box?' + GE,
    N(R), [N(W), N(W + F * S(th)), N(W - F * C(th))], 'B',
    r'豎直：$R+50\sin30^\circ=mg$，$R=%s-25=%s$ N。A：忽略拉力的豎直分量；C：把豎直分量加了；D：減了水平分量。' % (sf(W), sf(R)),
    r'Vertically: $R+50\sin30^\circ=mg$, $R=%s-25=%s$ N. A: vertical component of the pull ignored; C: vertical component added; D: horizontal component subtracted.' % (sf(W), sf(R)),
    fig=floor_rope(30, '20 kg', '50 N')))

# MC39 中：支架的桿對 P 的力
Tch, th = 60.0, 35
Fr = Tch * C(th)
Q.append(mc(2,
    r'一個吊籃掛在牆上支架的 P 點。支架由一支水平輕桿及一條與桿成 $35^\circ$ 的鏈組成，鏈的張力為 60 N。輕桿施於 P 點的力是怎樣的？',
    r'A basket hangs from point P of a wall bracket made of a horizontal light rod and a chain at $35^\circ$ to the rod. The tension in the chain is 60 N. What is the force exerted by the rod on point P?',
    ('%s，把 P 推離牆' % N(Fr), '%s, pushing P away from the wall' % N(Fr)),
    [('%s，把 P 拉向牆' % N(Fr), '%s, pulling P towards the wall' % N(Fr)),
     ('%s，把 P 推離牆' % N(Tch * S(th)), '%s, pushing P away from the wall' % N(Tch * S(th))),
     ('%s，把 P 推離牆' % N(Tch / C(th)), '%s, pushing P away from the wall' % N(Tch / C(th)))], 'D',
    r'鏈把 P 拉向牆（水平分量 $60\cos35^\circ=%s$ N），所以桿必須以同樣大小的力把 P 推離牆（桿受壓）。A：方向錯；B：$60\sin35^\circ$ 是吊籃的重量；C：除了 $\cos$。' % sf(Fr),
    r'The chain pulls P towards the wall (horizontal component $60\cos35^\circ=%s$ N), so the rod must push P away from the wall with an equal force (the rod is in compression). A: wrong direction; B: $60\sin35^\circ$ is the weight of the basket; C: divided by $\cos$.' % sf(Fr)))

# MC40 中：怎樣減少鏈的張力
Q.append(mc(2,
    r'一盞吊燈以一條鏈掛着，鏈的兩端繫於天花板上兩個固定的掛鈎，吊燈掛在鏈的中點並靜止。以下哪一項改變會令鏈的張力減少？',
    r'A ceiling lamp hangs at the midpoint of a chain whose two ends are attached to two fixed hooks on the ceiling. The lamp is at rest. Which of the following changes would reduce the tension in the chain?',
    ('改用一條較長的鏈（掛鈎位置不變）', 'Using a longer chain (hooks unchanged)'),
    [('把兩個掛鈎移得較遠', 'Moving the two hooks farther apart'),
     ('改掛一盞較重的吊燈', 'Hanging a heavier lamp'),
     ('改用一條同樣長但較粗的輕鏈', 'Using a thicker light chain of the same length')], 'C',
    r'$T=\dfrac{W}{2\sin\theta}$（$\theta$ 為鏈與水平的角）。鏈較長時鏈較陡，$\theta$ 增大，$T$ 減少。A：$\theta$ 減小，$T$ 增加；B：$W$ 增大，$T$ 增加；D：角度不變，$T$ 不變。',
    r'$T=\dfrac{W}{2\sin\theta}$ ($\theta$ = angle of the chain with the horizontal). A longer chain hangs more steeply, so $\theta$ increases and $T$ decreases. A: $\theta$ decreases, $T$ increases; B: $W$ increases, $T$ increases; D: angle unchanged, $T$ unchanged.'))

# ---------- 難 ----------
# MC41 難：斜向上的拉力
W, th, ph = 4.0, 30, 20
Fq = W / (C(ph) / Tn(th) + S(ph))
Tq = Fq * C(ph) / S(th)
Q.append(mc(3,
    r'一個重 4.0 N 的小球以輕繩掛在天花板下。一個力 $F$ 以與水平成 $20^\circ$ 的方向斜向上拉小球，小球靜止時繩與豎直成 $30^\circ$，如圖所示。$F$ 的大小是多少？',
    r'A small ball of weight 4.0 N hangs from a ceiling by a light string. A force $F$ pulls the ball at $20^\circ$ above the horizontal, and when the ball is at rest the string makes $30^\circ$ with the vertical, as shown. What is the magnitude of $F$?',
    N(Fq), [N(W * Tn(th)), N(W / (C(ph) / Tn(th) - S(ph))), N(W * Tn(th) / C(ph))], 'A',
    r'水平：$F\cos20^\circ=T\sin30^\circ$；豎直：$T\cos30^\circ+F\sin20^\circ=4.0$。由第一式 $T=\dfrac{F\cos20^\circ}{\sin30^\circ}$，代入得 $F\left(\dfrac{\cos20^\circ}{\tan30^\circ}+\sin20^\circ\right)=4.0$，$F=%s$ N（$T=%s$ N）。B：當作 $F$ 是水平的；C：$F\sin20^\circ$ 的符號錯了；D：只用水平方程並把 $T$ 當作 $W/\cos30^\circ$，忽略了 $F$ 的豎直分量。' % (sf(Fq), sf(Tq)),
    r'Horizontally: $F\cos20^\circ=T\sin30^\circ$; vertically: $T\cos30^\circ+F\sin20^\circ=4.0$. From the first, $T=\dfrac{F\cos20^\circ}{\sin30^\circ}$; substituting, $F\left(\dfrac{\cos20^\circ}{\tan30^\circ}+\sin20^\circ\right)=4.0$, $F=%s$ N ($T=%s$ N). B: $F$ treated as horizontal; C: wrong sign for $F\sin20^\circ$; D: $T$ taken as $W/\cos30^\circ$, ignoring the vertical component of $F$.' % (sf(Fq), sf(Tq)),
    fig=pend(30, (20, '$F$', r'$20^\circ$'), Flen=1.4)))

# MC42 難：光滑衣架在高低不同的晾衣繩上
Q.append(mc(3,
    r'一條輕晾衣繩的兩端繫於兩支高度不同的柱的頂部。一個掛着衣服的光滑衣架掛在繩上，滑到某位置後靜止。以下哪些陳述正確？\par (1) 衣架兩邊的繩的張力相同。\par (2) 衣架兩邊的繩與水平所成的角相同。\par (3) 衣架停在兩柱水平距離的中點。',
    r'The two ends of a light clothes line are tied to the tops of two poles of different heights. A smooth hanger carrying clothes is hung on the line; it slides and comes to rest. Which of the following statements are correct?\par (1) The tensions in the line on the two sides of the hanger are the same.\par (2) The two sides of the line make the same angle with the horizontal.\par (3) The hanger comes to rest at the horizontal midpoint between the poles.',
    st('12'), [st('1'), st('2'), st('123')], 'B',
    r'衣架光滑，同一條繩跨過衣架，所以兩邊張力相同，(1) 對。水平方向 $T\cos\theta_1=T\cos\theta_2$，所以 $\theta_1=\theta_2$，(2) 對。兩柱高度不同，衣架會停在較低柱的一邊，不在中點，(3) 錯。',
    r'The hanger is smooth and the same line passes over it, so the tensions on both sides are equal: (1) is correct. Horizontally $T\cos\theta_1=T\cos\theta_2$, so $\theta_1=\theta_2$: (2) is correct. With poles of different heights the hanger stops nearer the lower pole, not at the midpoint: (3) is wrong.'))

# MC43 難：晾衣繩長度與兩柱距離
d, l, W = 4.0, 5.0, 30.0
cth = d / l
sth = math.sqrt(1 - cth ** 2)
Tw = W / (2 * sth)
fw = washline('zh', d, l, 0.8, '30 N', 0.9)
Q.append(mc(3,
    r'兩支柱相距 4.0 m，一條長 5.0 m 的輕晾衣繩繫於兩柱頂部（兩柱高度不同）。一件重 30 N 的衣服以光滑衣架掛在繩上，靜止，如圖所示。繩的張力是多少？',
    r'Two poles are 4.0 m apart. A light clothes line of length 5.0 m is tied to their tops (the poles have different heights). A coat of weight 30 N hangs on the line by a smooth hanger and is at rest, as shown. What is the tension in the line?',
    N(Tw), [N(W / (2 * cth)), '15.0 N', '50.0 N'], 'C',
    r'兩邊張力相同、角度相同。設兩段長 $l_1$、$l_2$：$(l_1+l_2)\cos\theta=4.0$，所以 $\cos\theta=\dfrac{4.0}{5.0}$，$\sin\theta=0.60$。$2T\sin\theta=30$，$T=%s$ N。A：用了 $\cos\theta$；B：忽略角度；D：漏了「2」。' % sf(Tw),
    r'Both sides have the same tension and the same angle. With segment lengths $l_1$, $l_2$: $(l_1+l_2)\cos\theta=4.0$, so $\cos\theta=\dfrac{4.0}{5.0}$ and $\sin\theta=0.60$. $2T\sin\theta=30$, $T=%s$ N. A: $\cos\theta$ used; B: angle ignored; D: factor 2 omitted.' % sf(Tw),
    fig_zh=fw[0], fig_en=washline('en', d, l, 0.8, '30 N', 0.9)[0]))

# MC44 難：最大負載
a, b, Tmax = 30, 60, 50.0
k1, k2 = C(b) / S(a + b), C(a) / S(a + b)
Wmax = Tmax / max(k1, k2)
Q.append(mc(3,
    r'一個物體以兩條輕繩掛在天花板下，兩繩分別與水平成 $30^\circ$ 和 $60^\circ$。每條繩可承受的最大張力為 50 N。物體的重量最大可以是多少？',
    r'An object hangs from a ceiling by two light strings making $30^\circ$ and $60^\circ$ with the horizontal. Each string can withstand a maximum tension of 50 N. What is the maximum weight of the object?',
    N(Wmax), ['100 N', '50.0 N', N(Tmax * math.sqrt(3))], 'D',
    r'兩繩互相垂直：與水平成 $60^\circ$ 的繩 $T=W\cos30^\circ=0.866W$，另一條 $T=W\sin30^\circ=0.5W$。陡的那條先達 50 N：$W=\dfrac{50}{0.866}=%s$ N。A：用了較斜的繩（$0.5W=50$）；B：以為 $W$ 不能超過一條繩的承受力；C：$50\times\sqrt3$。' % sf(Wmax),
    r'The strings are perpendicular: the $60^\circ$ string has $T=W\cos30^\circ=0.866W$ and the other $T=W\sin30^\circ=0.5W$. The steeper one reaches 50 N first: $W=\dfrac{50}{0.866}=%s$ N. A: the shallower string used ($0.5W=50$); B: $W$ assumed not to exceed one string’s limit; C: $50\times\sqrt3$.' % sf(Wmax)))

# MC45 難：滑翔機已知 W 和 D 求 L
W, D = 3000.0, 250.0
Lf = math.sqrt(W ** 2 - D ** 2)
Q.append(mc(3,
    r'一架重 3000 N 的滑翔機以勻速度沿直線向下滑翔，受重量、升力 $L$（垂直於運動方向）及空氣阻力 $D$（與運動方向相反）作用。若 $D=250$ N，升力 $L$ 的大小是多少？',
    r'A glider of weight 3000 N glides downwards in a straight line at constant velocity under its weight, lift $L$ (perpendicular to the direction of motion) and air resistance $D$ (opposite to the motion). If $D=250$ N, what is the magnitude of the lift $L$?',
    N(Lf, 3), ['3250 N', '2750 N', N(math.sqrt(W ** 2 + D ** 2), 3)], 'B',
    r'$L$ 與 $D$ 互相垂直，兩者的合力與重量平衡（閉合直角三角形，$W$ 為斜邊）：$L=\sqrt{3000^2-250^2}=%s$ N。A：直接相加；C：直接相減；D：把 $W$ 當作直角邊。' % sf(Lf, 3),
    r'$L$ and $D$ are perpendicular and their resultant balances the weight (a closed right-angled triangle with $W$ as the hypotenuse): $L=\sqrt{3000^2-250^2}=%s$ N. A: added; C: subtracted; D: $W$ taken as a shorter side.' % sf(Lf, 3)))

# MC46 難：不對稱 V 形槽
W, a1, a2 = 10.0, 30, 60
N1 = W * S(a2) / S(a1 + a2)
N2 = W * S(a1) / S(a1 + a2)
Q.append(mc(3,
    r'一個重 10 N 的光滑球放在一個 V 形槽內，槽的左面與水平成 $30^\circ$，右面與水平成 $60^\circ$，如圖所示。右面施於球的法向反作用力是多少？',
    r'A smooth ball of weight 10 N rests in a V-shaped groove. The left face makes $30^\circ$ and the right face makes $60^\circ$ with the horizontal, as shown. What is the normal reaction exerted by the right face on the ball?',
    N(N2), [N(N1), '10.0 N', N(W / (2 * C(30)))], 'A',
    r'左面的法向力與豎直成 $30^\circ$，右面的與豎直成 $60^\circ$，兩者夾角 $90^\circ$。水平：$R_1\sin30^\circ=R_2\sin60^\circ$；豎直：$R_1\cos30^\circ+R_2\cos60^\circ=10$。解得 $R_1=%s$ N，$R_2=%s$ N。B：求了左面；C：以為法向力等於重量；D：當作對稱槽。' % (sf(N1), sf(N2)),
    r'The left normal force makes $30^\circ$ with the vertical and the right one $60^\circ$; they are perpendicular. Horizontally $R_1\sin30^\circ=R_2\sin60^\circ$; vertically $R_1\cos30^\circ+R_2\cos60^\circ=10$. So $R_1=%s$ N and $R_2=%s$ N. B: left face; C: normal force taken as the weight; D: treated as symmetric.' % (sf(N1), sf(N2)),
    fig=vgroove(30, 60, lab='10 N')))

# MC47 難：21 N 與 29 N 之間的夾角
a12 = 180 - deg(math.atan(20 / 21))
Q.append(mc(3,
    r'三個大小分別為 20 N、21 N 和 29 N 的共點力作用在一個物體上，物體處於平衡。21 N 和 29 N 兩個力之間的夾角（兩個力的箭尾放在一起量度）是多少？',
    r'Three concurrent forces of magnitudes 20 N, 21 N and 29 N act on an object, which is in equilibrium. What is the angle between the 21 N and the 29 N forces (measured with the two forces drawn tail to tail)?',
    dg(a12), [dg(180 - a12), dg(deg(math.atan(21 / 20))), dg(180 - deg(math.atan(21 / 20)))], 'C',
    r'$20^2+21^2=29^2$，所以 20 N 與 21 N 互相垂直。它們的合力 29 N 與 21 N 成 $\tan^{-1}\dfrac{20}{21}=%s^\circ$；第三力與此合力方向相反，所以與 21 N 的夾角為 $180^\circ-%s^\circ=%s^\circ$。A：閉合三角形的內角，不是兩力的夾角；B、D：用了 20 N 那個力的角。' % (sf(180 - a12), sf(180 - a12), sf(a12)),
    r'$20^2+21^2=29^2$, so the 20 N and 21 N forces are perpendicular. Their 29 N resultant makes $\tan^{-1}\dfrac{20}{21}=%s^\circ$ with the 21 N force; the third force is opposite to this resultant, so the angle with the 21 N force is $180^\circ-%s^\circ=%s^\circ$. A: an interior angle of the closed triangle, not the angle between the forces; B, D: the angle of the 20 N force used.' % (sf(180 - a12), sf(180 - a12), sf(a12))))

# MC48 難：勻速拉箱子，地面的總力
m, F, th = 15.0, 60.0, 35
W = m * g
f = F * C(th)
R = W - F * S(th)
Ct = math.hypot(f, R)
Q.append(mc(3,
    r'一個 15 kg 的箱子被一條與水平成 $35^\circ$ 的繩以 60 N 的力拉着，沿粗糙的水平地面以勻速度移動。地面施於箱子的總力（法向反作用力與摩擦力的合力）的大小是多少？' + GZ,
    r'A 15 kg box is pulled by a rope at $35^\circ$ above the horizontal with a force of 60 N and moves at constant velocity along a rough horizontal floor. What is the magnitude of the total force exerted by the floor on the box (the resultant of the normal reaction and friction)?' + GE,
    N(Ct), [N(W), N(R), N(math.hypot(W, f))], 'B',
    r'摩擦力 $f=60\cos35^\circ=%s$ N；法向反作用力 $R=mg-60\sin35^\circ=%s$ N。總力 $=\sqrt{f^2+R^2}=%s$ N（它與重量及拉力組成閉合三角形）。A：以為等於重量；C：只取法向反作用力；D：用了 $mg$ 代替 $R$。' % (sf(f), sf(R), sf(Ct)),
    r'Friction $f=60\cos35^\circ=%s$ N; normal reaction $R=mg-60\sin35^\circ=%s$ N. Total force $=\sqrt{f^2+R^2}=%s$ N (it forms a closed triangle with the weight and the pull). A: taken to equal the weight; C: normal reaction only; D: $mg$ used instead of $R$.' % (sf(f), sf(R), sf(Ct))))

# MC49 難：已知一條繩張力，求重量
TP, a, b = 40.0, 50, 25
TQ = TP * C(a) / C(b)
Wq = TP * S(a) + TQ * S(b)
Q.append(mc(3,
    r'一盞燈以兩條輕繩 P 和 Q 掛在天花板下，靜止。P 與水平成 $50^\circ$，張力為 40 N；Q 與水平成 $25^\circ$。燈的重量是多少？',
    r'A lamp hangs at rest from a ceiling by two light strings P and Q. P makes $50^\circ$ with the horizontal and has a tension of 40 N; Q makes $25^\circ$ with the horizontal. What is the weight of the lamp?',
    N(Wq), [N(TP * S(a)), N(TP * (S(a) + S(b))), N(TQ)], 'A',
    r'水平：$T_Q=\dfrac{40\cos50^\circ}{\cos25^\circ}=%s$ N；豎直：$W=40\sin50^\circ+%s\sin25^\circ=%s$ N。B：漏了 Q 的豎直分量；C：以為兩繩張力相同；D：是 Q 的張力。' % (sf(TQ), sf(TQ), sf(Wq)),
    r'Horizontally: $T_Q=\dfrac{40\cos50^\circ}{\cos25^\circ}=%s$ N; vertically: $W=40\sin50^\circ+%s\sin25^\circ=%s$ N. B: vertical component of Q omitted; C: tensions assumed equal; D: tension in Q.' % (sf(TQ), sf(TQ), sf(Wq))))

# MC50 難：球在斜面靠牆，由兩個力求重量
Nw, Ni = 9.0, 15.0
Wb = math.sqrt(Ni ** 2 - Nw ** 2)
Q.append(mc(3,
    r'一個光滑球放在一個光滑斜面上，並靠着一幅光滑的豎直牆，保持靜止。牆施於球的力為 9.0 N，斜面施於球的法向反作用力為 15 N。球的重量是多少？',
    r'A smooth ball rests on a smooth inclined plane and against a smooth vertical wall. The wall exerts a force of 9.0 N on the ball and the plane exerts a normal reaction of 15 N. What is the weight of the ball?',
    N(Wb, 2), ['24 N', '6.0 N', N(math.hypot(Nw, Ni))], 'D',
    r'牆的力水平、重量豎直，兩者互相垂直；斜面的法向力與它們的合力平衡，是閉合直角三角形的斜邊：$W=\sqrt{15^2-9.0^2}=%s$ N。A：相加；B：相減；C：把 15 N 當作直角邊。' % sf(Wb, 2),
    r'The wall force is horizontal and the weight is vertical, so they are perpendicular; the normal reaction from the plane balances their resultant and is the hypotenuse of the closed right-angled triangle: $W=\sqrt{15^2-9.0^2}=%s$ N. A: added; B: subtracted; C: 15 N taken as a shorter side.' % sf(Wb, 2)))

# =====================================================================
# SQ（30）
# =====================================================================
def tbl(L_, rows_zh, rows_en, **k):
    return table(rows_zh if L_ == 'zh' else rows_en, **k)


# SQ1 易：對稱懸掛的盆栽
m, th = 3.0, 40
W = m * g
T1 = W / (2 * S(th))
Q.append(sq(1,
    r'一個 3.0 kg 的盆栽以兩條相同的輕鏈掛在橫樑下，兩條鏈在小環 O 相接，各與水平成 $40^\circ$，盆栽靜止，如圖所示。' + GZ,
    r'A 3.0 kg flower pot hangs from a beam by two identical light chains which meet at a small ring O. Each chain makes $40^\circ$ with the horizontal and the pot is at rest, as shown.' + GE,
    [P(2, 3, r'寫出作用在小環 O 上的三個力及各力的方向。', r'State the three forces acting on ring O and the direction of each.',
       r'盆栽的重量（經吊繩）豎直向下 (1)；兩條鏈的張力，各沿鏈的方向指向橫樑 (1)。',
       r'The weight of the pot (through the string), vertically downwards (1); the tensions of the two chains, each along its chain towards the beam (1).', '1+1'),
     P(2, 3, r'求每條鏈的張力。', r'Find the tension in each chain.',
       r'$2T\sin40^\circ=3.0\times9.81$ (1M)，$T=%s$ N (1A)' % sf(T1),
       r'$2T\sin40^\circ=3.0\times9.81$ (1M), $T=%s$ N (1A)' % sf(T1), '1M+1A'),
     P(2, 3, r'若改用較長的鏈，使每條鏈與水平成 $60^\circ$，每條鏈的張力會增加、減少還是不變？解釋你的答案。',
       r'If longer chains are used so that each makes $60^\circ$ with the horizontal, will the tension in each chain increase, decrease or remain unchanged? Explain your answer.',
       r'減少 (1)。$2T\sin\theta=W$ 不變，$\theta$ 增大時 $\sin\theta$ 增大，所以 $T$ 減少（新張力 $=%s$ N）(1)。' % sf(W / (2 * S(60))),
       r'Decrease (1). $2T\sin\theta=W$ is fixed; as $\theta$ increases $\sin\theta$ increases, so $T$ decreases (new tension $=%s$ N) (1).' % sf(W / (2 * S(60))), '1+1')],
    fig=hang([dict(a=40, side=-1, alab=r'$40^\circ$'), dict(a=40, side=1, alab=r'$40^\circ$')], '3.0 kg', H=1.6)))

# SQ2 易：力桌
x, y = 3.6, 1.5
z = math.hypot(x, y)
angz = 180 + deg(math.atan(y / x))
Q.append(sq(1,
    r'三個彈簧秤 X、Y 和 Z 放在光滑的水平桌上，以三條水平的繩拉着一個小環 O，O 靜止，如圖所示（俯視圖）。X 和 Y 的繩互相垂直，X 的讀數為 3.6 N，Y 的讀數為 1.5 N。',
    r'Three spring balances X, Y and Z lie on a smooth horizontal table and pull a small ring O with three horizontal strings. O is at rest, as shown (top view). The strings of X and Y are perpendicular; X reads 3.6 N and Y reads 1.5 N.',
    [P(2, 3, r'求 Z 的讀數。', r'Find the reading of Z.',
       r'$F_Z=\sqrt{3.6^2+1.5^2}$ (1M) $=%s$ N (1A)' % sf(z, 2), r'$F_Z=\sqrt{3.6^2+1.5^2}$ (1M) $=%s$ N (1A)' % sf(z, 2), '1M+1A'),
     P(2, 3, r'求 Z 的繩與 X 的繩之間的夾角。', r'Find the angle between the string of Z and the string of X.',
       r'X 與 Y 的合力與 X 成 $\tan^{-1}\dfrac{1.5}{3.6}=%s^\circ$ (1M)；Z 與此合力方向相反，所以夾角 $=180^\circ-%s^\circ=%s^\circ$ (1A)' % (sf(angz - 180), sf(angz - 180), sf(360 - angz)),
       r'The resultant of X and Y makes $\tan^{-1}\dfrac{1.5}{3.6}=%s^\circ$ with X (1M); Z is opposite to it, so the angle $=180^\circ-%s^\circ=%s^\circ$ (1A)' % (sf(angz - 180), sf(angz - 180), sf(360 - angz)), '1M+1A'),
     P(1, 2, r'寫出一項實驗時應注意的事項。', r'State one precaution in this experiment.',
       r'任何一項：彈簧秤使用前要校零／繩要與桌面平行／小環和繩不應碰到桌上的其他物件 (1)',
       r'Any one: zero the spring balances before use / keep the strings parallel to the table / the ring and strings should not touch other objects (1)', '1')],
    **figs(forcetable, [0, 90, angz], ['X', 'Y', 'Z'])))

# SQ3 易：牆上支架
m, th = 5.0, 40
W = m * g
Tc = W / S(th)
Fr = Tc * C(th)
Q.append(sq(1,
    r'一個 5.0 kg 的花盆掛在牆上支架的 P 點。支架由一支水平輕桿及一條與桿成 $40^\circ$ 的鏈組成，如圖所示。' + GZ,
    r'A 5.0 kg flower pot hangs from point P of a wall bracket made of a horizontal light rod and a chain making $40^\circ$ with the rod, as shown.' + GE,
    [P(1, 2, r'求花盆的重量。', r'Find the weight of the flower pot.', r'$W=5.0\times9.81=%s$ N (1A)' % sf(W), r'$W=5.0\times9.81=%s$ N (1A)' % sf(W), '1A'),
     P(2, 3, r'求鏈的張力。', r'Find the tension in the chain.', r'$T\sin40^\circ=%s$ (1M)，$T=%s$ N (1A)' % (sf(W), sf(Tc)),
       r'$T\sin40^\circ=%s$ (1M), $T=%s$ N (1A)' % (sf(W), sf(Tc)), '1M+1A'),
     P(2, 3, r'求輕桿施於 P 點的力的大小，並說明它是把 P 推離牆還是拉向牆。', r'Find the magnitude of the force exerted by the rod on P and state whether it pushes P away from the wall or pulls P towards the wall.',
       r'$F=T\cos40^\circ=%s$ N (1A)；把 P 推離牆 (1)' % sf(Fr), r'$F=T\cos40^\circ=%s$ N (1A); it pushes P away from the wall (1)' % sf(Fr), '1A+1')],
    **figs(bracket, 40, '5.0 kg')))

# SQ4 易：起重機吊索
m, th = 500.0, 30
W = m * g
Ts = W / (2 * C(th))
Q.append(sq(1,
    r'起重機以兩條相同的吊索吊着一個 500 kg 的貨箱，貨箱靜止。兩條吊索繫於同一個吊鈎上，各與豎直成 $30^\circ$，如圖所示。吊鈎及吊索的質量可略去不計。' + GZ,
    r'A crane holds a 500 kg crate at rest using two identical slings attached to the same hook. Each sling makes $30^\circ$ with the vertical, as shown. The masses of the hook and slings are negligible.' + GE,
    [P(1, 2, r'求貨箱的重量。', r'Find the weight of the crate.', r'$W=500\times9.81=%s$ N (1A)' % sf(W), r'$W=500\times9.81=%s$ N (1A)' % sf(W), '1A'),
     P(2, 3, r'求每條吊索的張力。', r'Find the tension in each sling.', r'$2T\cos30^\circ=%s$ (1M)，$T=%s$ N (1A)' % (sf(W), sf(Ts)),
       r'$2T\cos30^\circ=%s$ (1M), $T=%s$ N (1A)' % (sf(W), sf(Ts)), '1M+1A'),
     P(1, 2, r'吊鈎上方的鋼纜的張力是多少？', r'What is the tension in the crane cable above the hook?', r'$%s$ N（等於貨箱的重量）(1A)' % sf(W),
       r'$%s$ N (equal to the weight of the crate) (1A)' % sf(W), '1A'),
     P(2, 3, r'解釋為何改用較長的吊索（吊鈎高度可調）可以減少每條吊索的張力。', r'Explain why using longer slings (the hook height being adjustable) can reduce the tension in each sling.',
       r'吊索較長時與豎直所成的角較小 (1)；$2T\cos\theta=W$，$\cos\theta$ 較大，所以 $T$ 較小 (1)。',
       r'With longer slings the angle with the vertical is smaller (1); since $2T\cos\theta=W$, a larger $\cos\theta$ gives a smaller $T$ (1).', '1+1')],
    fig=slings(30, '500 kg')))

# SQ5 易：營柱與營繩
F, th = 120.0, 50
Tg = F / C(th)
Pc = Tg * S(th)
Q.append(sq(1,
    r'一支豎直的輕營柱頂部 P 受三個力：帳幕布以 120 N 的水平力把 P 拉向左方；一條營繩把 P 拉向右下方的營釘，營繩與水平地面成 $50^\circ$；營柱施於 P 的力是豎直的。P 處於平衡，如圖所示。',
    r'The top P of a light vertical tent pole is acted on by three forces: the tent fabric pulls P horizontally to the left with a force of 120 N; a guy rope pulls P down to the right towards a peg and makes $50^\circ$ with the horizontal ground; the force from the pole on P is vertical. P is in equilibrium, as shown.',
    [P(2, 3, r'求營繩的張力。', r'Find the tension in the guy rope.', r'水平：$T\cos50^\circ=120$ (1M)，$T=%s$ N (1A)' % sf(Tg),
       r'Horizontally: $T\cos50^\circ=120$ (1M), $T=%s$ N (1A)' % sf(Tg), '1M+1A'),
     P(2, 3, r'求營柱施於 P 的力的大小，並說明它的方向。', r'Find the magnitude of the force exerted by the pole on P and state its direction.',
       r'$T\sin50^\circ=%s$ N (1A)，豎直向上（營柱受壓）(1)' % sf(Pc), r'$T\sin50^\circ=%s$ N (1A), vertically upwards (the pole is in compression) (1)' % sf(Pc), '1A+1'),
     P(1, 2, r'若把營釘移離營柱較遠，使營繩與地面成 $35^\circ$（帳幕的拉力不變），營繩的張力會增加還是減少？', r'If the peg is moved farther from the pole so that the guy rope makes $35^\circ$ with the ground (the pull of the tent unchanged), will the tension in the guy rope increase or decrease?',
       r'減少（$T=\dfrac{120}{\cos35^\circ}=%s$ N）(1)' % sf(F / C(35)), r'Decrease ($T=\dfrac{120}{\cos35^\circ}=%s$ N) (1)' % sf(F / C(35)), '1')],
    **figs(tent, 50, '120 N')))

# SQ6 易：水平線拉燈
m, F = 1.6, 6.0
W = m * g
Tl = math.hypot(W, F)
th = deg(math.atan(F / W))
Q.append(sq(1,
    r'一盞 1.6 kg 的燈以輕繩掛在天花板下。一個 6.0 N 的水平力把燈拉向一旁，燈靜止時繩與豎直成 $\theta$，如圖所示。' + GZ,
    r'A 1.6 kg lamp hangs from a ceiling by a light cord. A horizontal force of 6.0 N pulls the lamp aside, and when the lamp is at rest the cord makes an angle $\theta$ with the vertical, as shown.' + GE,
    [P(2, 3, r'求繩的張力。', r'Find the tension in the cord.', r'$T=\sqrt{(1.6\times9.81)^2+6.0^2}$ (1M) $=%s$ N (1A)' % sf(Tl),
       r'$T=\sqrt{(1.6\times9.81)^2+6.0^2}$ (1M) $=%s$ N (1A)' % sf(Tl), '1M+1A'),
     P(2, 3, r'求 $\theta$。', r'Find $\theta$.', r'$\tan\theta=\dfrac{6.0}{%s}$ (1M)，$\theta=%s^\circ$ (1A)' % (sf(W), sf(th)),
       r'$\tan\theta=\dfrac{6.0}{%s}$ (1M), $\theta=%s^\circ$ (1A)' % (sf(W), sf(th)), '1M+1A')],
    fig=pend(25, (0, '6.0 N'), alab=r'$\theta$', bob='1.6 kg')))

# SQ7 易：驗證三力平衡的實驗
Pp, Qq, Wd = 3.2, 2.4, 4.0
Q.append(sq(1,
    r'一名學生把一張白紙釘在豎直的木板上，用兩個彈簧秤 P 和 Q 以兩條繩拉着繩結 O，O 下面以第三條繩掛着一個重物，系統靜止。學生量得 P 和 Q 的繩互相垂直，並記錄了下表的數據。',
    r'A student pins a sheet of white paper on a vertical board. Two spring balances P and Q pull a knot O with two strings, and a weight hangs from O by a third string. The system is at rest. The student finds that the strings of P and Q are perpendicular and records the data in the table.',
    [P(2, 3, r'描述學生怎樣在白紙上記錄三個力的方向。', r'Describe how the student records the directions of the three forces on the paper.',
       r'在白紙上標出 O 點的位置 (1)；在每條繩下面標出另一點（或沿繩畫線），把它與 O 連起來，即為該力的方向 (1)。',
       r'Mark the position of O on the paper (1); mark another point under each string (or draw along it) and join it to O to give the direction of that force (1).', '1+1'),
     P(2, 3, r'利用表中數據，說明三個力是否處於平衡。', r'Using the data in the table, show whether the three forces are in equilibrium.',
       r'P 和 Q 的合力 $=\sqrt{3.2^2+2.4^2}=4.0$ N (1M)，等於重物的重量（且方向相反），所以三力平衡 (1)。',
       r'Resultant of P and Q $=\sqrt{3.2^2+2.4^2}=4.0$ N (1M), equal to the weight (and opposite), so the forces are in equilibrium (1).', '1M+1'),
     P(1, 2, r'寫出一個可能的誤差來源。', r'State one possible source of error.',
       r'任何一項：彈簧秤未校零／繩與木板摩擦／彈簧秤本身的重量／方向標記不準確 (1)',
       r'Any one: balances not zeroed / friction between strings and board / weight of the balances themselves / inaccurate marking of directions (1)', '1')],
    **figs(tbl, [('力', ['P', 'Q', '重物']), ('大小 / N', ['3.2', '2.4', '4.0'])],
           [('force', ['P', 'Q', 'weight']), ('magnitude / N', ['3.2', '2.4', '4.0'])], hw=2.4, cw=1.5)))

# SQ8 易：走鋼線
m, th = 55.0, 6
W = m * g
Tt = W / (2 * S(th))
Q.append(sq(1,
    r'一名 55 kg 的雜技員靜止地站在鋼線的中點，鋼線的兩段各與水平成 $6.0^\circ$，如圖所示（圖不按比例）。' + GZ,
    r'A 55 kg acrobat stands at rest at the midpoint of a tightrope. Each half of the rope makes $6.0^\circ$ with the horizontal, as shown (not to scale).' + GE,
    [P(2, 3, r'求鋼線的張力。', r'Find the tension in the rope.', r'$2T\sin6.0^\circ=55\times9.81$ (1M)，$T=%s$ N (1A)' % sf(Tt),
       r'$2T\sin6.0^\circ=55\times9.81$ (1M), $T=%s$ N (1A)' % sf(Tt), '1M+1A'),
     P(2, 3, r'解釋為何鋼線的張力遠大於雜技員的重量。', r'Explain why the tension in the rope is much larger than the weight of the acrobat.',
       r'只有張力的豎直分量 $T\sin\theta$ 支持重量 (1)；$\theta$ 很小，$\sin\theta$ 很小，所以 $T$ 必須很大 (1)。',
       r'Only the vertical components $T\sin\theta$ support the weight (1); $\theta$ is small so $\sin\theta$ is small, and $T$ must be large (1).', '1+1')],
    fig=midrope(6, '55 kg')))

# SQ9 易：繫泊的船
Cf, th = 240.0, 30
Tb = Cf / C(th)
Fw = Tb * S(th)
Q.append(sq(1,
    r'一艘小船以一條水平繩繫於河岸上的柱，保持靜止。繩與河岸成 $30^\circ$。水流施於船的力為 240 N，方向與河岸平行；風施於船的力 $F$ 垂直於河岸，把船推離岸，如圖所示（俯視圖）。其他水平力可略去不計。',
    r'A small boat is tied to a post on the river bank by a horizontal rope and stays at rest. The rope makes $30^\circ$ with the bank. The current exerts a force of 240 N on the boat parallel to the bank, and the wind exerts a force $F$ perpendicular to the bank, pushing the boat away from it, as shown (top view). Other horizontal forces are negligible.',
    [P(2, 3, r'求繩的張力 $T$。', r'Find the tension $T$ in the rope.', r'$T\cos30^\circ=240$ (1M)，$T=%s$ N (1A)' % sf(Tb),
       r'$T\cos30^\circ=240$ (1M), $T=%s$ N (1A)' % sf(Tb), '1M+1A'),
     P(2, 3, r'求 $F$。', r'Find $F$.', r'$F=T\sin30^\circ$ (1M) $=%s$ N (1A)' % sf(Fw), r'$F=T\sin30^\circ$ (1M) $=%s$ N (1A)' % sf(Fw), '1M+1A')],
    **figs(boat, 30, '$T$', '240 N', '$F$')))

# ---------- 中 ----------
# SQ10 中：招牌兩條鋼纜
m, a, b = 12.0, 35, 60
W = m * g
TP, TQ = two(W, a, b)
Q.append(sq(2,
    r'一個 12 kg 的招牌以兩條鋼纜 P 和 Q 掛在天花板下，兩條鋼纜在 O 點相接。P 與天花板成 $35^\circ$，Q 與天花板成 $60^\circ$，招牌靜止，如圖所示。' + GZ,
    r'A 12 kg sign hangs from a ceiling by two cables P and Q which meet at point O. P makes $35^\circ$ and Q makes $60^\circ$ with the ceiling, and the sign is at rest, as shown.' + GE,
    [P(1, 2, r'寫出 O 點在水平方向的力平衡方程。', r'Write down the equation for the balance of horizontal forces at O.',
       r'$T_P\cos35^\circ=T_Q\cos60^\circ$ (1)', r'$T_P\cos35^\circ=T_Q\cos60^\circ$ (1)', '1'),
     P(4, 5, r'求 $T_P$ 和 $T_Q$。', r'Find $T_P$ and $T_Q$.',
       r'豎直：$T_P\sin35^\circ+T_Q\sin60^\circ=12\times9.81=%s$ (1M)；代入 $T_Q=\dfrac{T_P\cos35^\circ}{\cos60^\circ}$ (1M)；$T_P=%s$ N (1A)；$T_Q=%s$ N (1A)' % (sf(W), sf(TP), sf(TQ)),
       r'Vertically: $T_P\sin35^\circ+T_Q\sin60^\circ=12\times9.81=%s$ (1M); substitute $T_Q=\dfrac{T_P\cos35^\circ}{\cos60^\circ}$ (1M); $T_P=%s$ N (1A); $T_Q=%s$ N (1A)' % (sf(W), sf(TP), sf(TQ)), '2M+2A'),
     P(1, 2, r'若招牌的重量逐漸增加，哪一條鋼纜會先斷？假設兩條鋼纜相同。', r'If the weight of the sign is gradually increased, which cable will break first? Assume the two cables are identical.',
       r'Q，因為它的張力較大 (1)', r'Q, because its tension is larger (1)', '1')],
    fig=hang([dict(a=35, side=-1, lab='P', alab=r'$35^\circ$', r=0.7), dict(a=60, side=1, lab='Q', alab=r'$60^\circ$')], '12 kg', H=1.7)))

# SQ11 中：方格紙作圖（閉合三角形）
Wv, Fv = 24.0, 10.0
Tv = math.hypot(Wv, Fv)
thv = deg(math.atan(Fv / Wv))
Q.append(sq(2,
    r'一個重 24 N 的物體以繩掛在結點 O 下。一條水平繩以 10 N 的力向右拉 O，另一條繩斜向上拉 O，O 靜止。下圖在正方形方格上按比例畫出重量 $W$ 和水平拉力 $F$，每小格的邊長代表 2 N。',
    r'An object of weight 24 N hangs from a knot O. A horizontal string pulls O to the right with a force of 10 N and a third string pulls O upwards at an angle. O is at rest. The figure shows the weight $W$ and the horizontal pull $F$ drawn to scale on a square grid, where the side of each small square represents 2 N.',
    [P(2, 3, r'在圖上完成力的閉合三角形，並由此求斜繩的張力 $T$。', r'Complete the closed triangle of forces on the figure and hence find the tension $T$ in the inclined string.',
       r'把 $F$ 的箭尾接到 $W$ 的箭咀，$T$ 由 $F$ 的箭咀指回 $W$ 的箭尾 (1)；量得 13 格，$T=%s$ N (1A)' % sf(Tv, 2),
       r'Place the tail of $F$ at the head of $W$; $T$ goes from the head of $F$ back to the tail of $W$ (1); it measures 13 squares, so $T=%s$ N (1A)' % sf(Tv, 2), '1+1A'),
     P(2, 3, r'求斜繩與豎直所成的角，並說明斜繩指向哪一邊（左上或右上）。', r'Find the angle between the inclined string and the vertical, and state whether it points up to the left or up to the right.',
       r'$\tan\theta=\dfrac{10}{24}$，$\theta=%s^\circ$ (1A)；指向左上 (1)' % sf(thv), r'$\tan\theta=\dfrac{10}{24}$, $\theta=%s^\circ$ (1A); up to the left (1)' % sf(thv), '1A+1'),
     P(1, 2, r'解釋為何代表三個力的向量必須組成閉合三角形。', r'Explain why the vectors representing the three forces must form a closed triangle.',
       r'O 處於平衡，合力為零，所以三個力首尾相接後回到起點 (1)。', r'O is in equilibrium so the resultant force is zero; drawn head to tail the forces return to the starting point (1).', '1')],
    fig=grid(9, 14, (2, 13), [(0, -12, '$W$', 'left'), (5, 0, '$F$', 'above')], u=0.4)))

# SQ12 中：光滑斜面 + 水平力
m, th = 8.0, 25
W = m * g
Fh = W * Tn(th)
Rn = W / C(th)
Q.append(sq(2,
    r'一個 8.0 kg 的方塊被一個水平力 $F$ 推着，靜止在一個與水平成 $25^\circ$ 的光滑斜面上，如圖所示。' + GZ,
    r'An 8.0 kg block is held at rest on a smooth plane inclined at $25^\circ$ to the horizontal by a horizontal force $F$, as shown.' + GE,
    [P(2, 3, r'寫出作用在方塊上的三個力及其方向。', r'State the three forces acting on the block and their directions.',
       r'重量，豎直向下；$F$，水平指向斜面 (1)；法向反作用力 $R$，垂直於斜面向外 (1)',
       r'Weight, vertically downwards; $F$, horizontal towards the plane (1); normal reaction $R$, perpendicular to the plane, outwards (1)', '1+1'),
     P(2, 3, r'求 $F$。', r'Find $F$.', r'沿斜面：$F\cos25^\circ=W\sin25^\circ$ (1M)，$F=%s$ N (1A)' % sf(Fh),
       r'Along the plane: $F\cos25^\circ=W\sin25^\circ$ (1M), $F=%s$ N (1A)' % sf(Fh), '1M+1A'),
     P(2, 3, r'求斜面施於方塊的法向反作用力。', r'Find the normal reaction exerted by the plane on the block.',
       r'豎直：$R\cos25^\circ=W$ (1M)，$R=%s$ N (1A)' % sf(Rn), r'Vertically: $R\cos25^\circ=W$ (1M), $R=%s$ N (1A)' % sf(Rn), '1M+1A')],
    fig=inc_force(25, '$F$', '8.0 kg')))

# SQ13 中：V 形托架上的鋼管
m, a = 200.0, 35
W = m * g
Nn = W / (2 * C(a))
Q.append(sq(2,
    r'一條 200 kg 的光滑鋼管放在一個 V 形托架上，托架的兩個面都與水平成 $35^\circ$，如圖所示（側視圖）。' + GZ,
    r'A smooth 200 kg steel pipe rests on a V-shaped cradle whose two faces both make $35^\circ$ with the horizontal, as shown (side view).' + GE,
    [P(1, 2, r'每個面施於鋼管的法向反作用力與豎直成多少度？', r'What angle does the normal reaction from each face make with the vertical?',
       r'$35^\circ$（法向力垂直於面）(1)', r'$35^\circ$ (the normal force is perpendicular to the face) (1)', '1'),
     P(3, 4, r'求每個面施於鋼管的法向反作用力。', r'Find the normal reaction exerted by each face on the pipe.',
       r'水平分量互相抵消，兩力大小相同 (1M)；$2R\cos35^\circ=200\times9.81$ (1M)；$R=%s$ N (1A)' % sf(Nn),
       r'The horizontal components cancel, so the two forces are equal (1M); $2R\cos35^\circ=200\times9.81$ (1M); $R=%s$ N (1A)' % sf(Nn), '2M+1A'),
     P(2, 3, r'若改用兩個面較平（與水平成 $20^\circ$）的托架，法向反作用力會怎樣改變？解釋你的答案。',
       r'If a cradle with flatter faces (at $20^\circ$ to the horizontal) is used, how will the normal reactions change? Explain your answer.',
       r'減少 (1)。$2R\cos\theta=W$，$\theta$ 較小時 $\cos\theta$ 較大，$R$ 較小（$%s$ N）(1)。' % sf(W / (2 * C(20))),
       r'Decrease (1). $2R\cos\theta=W$; a smaller $\theta$ gives a larger $\cos\theta$ and a smaller $R$ ($%s$ N) (1).' % sf(W / (2 * C(20))), '1+1')],
    fig=vgroove(35, 35, lab='200 kg')))

# SQ14 中：滑翔機
m, th = 350.0, 6
W = m * g
D = W * S(th)
Lf = W * C(th)
Q.append(sq(2,
    r'一架總質量 350 kg 的滑翔機沿一條與水平成 $6.0^\circ$ 的直線以勻速度向下滑翔。滑翔機受重量 $W$、垂直於運動方向的升力 $L$ 及與運動方向相反的空氣阻力 $D$ 作用，如圖所示（圖不按比例）。' + GZ,
    r'A glider of total mass 350 kg glides downwards at constant velocity along a straight line at $6.0^\circ$ to the horizontal. It is acted on by its weight $W$, lift $L$ perpendicular to the direction of motion and air resistance $D$ opposite to the motion, as shown (not to scale).' + GE,
    [P(1, 2, r'解釋為何作用在滑翔機上的合力為零。', r'Explain why the net force on the glider is zero.',
       r'滑翔機以勻速度運動，加速度為零，由牛頓第一定律合力為零 (1)。', r'It moves at constant velocity, so its acceleration is zero and by Newton’s first law the net force is zero (1).', '1'),
     P(2, 3, r'求 $D$。', r'Find $D$.', r'沿運動方向：$D=W\sin6.0^\circ$ (1M) $=%s$ N (1A)' % sf(D),
       r'Along the motion: $D=W\sin6.0^\circ$ (1M) $=%s$ N (1A)' % sf(D), '1M+1A'),
     P(2, 3, r'求 $L$。', r'Find $L$.', r'垂直於運動方向：$L=W\cos6.0^\circ$ (1M) $=%s$ N (1A)' % sf(Lf),
       r'Perpendicular to the motion: $L=W\cos6.0^\circ$ (1M) $=%s$ N (1A)' % sf(Lf), '1M+1A')],
    fig=glider(6)))

# SQ15 中：球在光滑斜面靠牆
m, th = 2.0, 35
W = m * g
Nw = W * Tn(th)
Ri = W / C(th)
Q.append(sq(2,
    r'一個 2.0 kg 的光滑球放在一個與水平成 $35^\circ$ 的光滑斜面上，並靠着一幅光滑的豎直牆，保持靜止，如圖所示。' + GZ,
    r'A smooth 2.0 kg ball rests on a smooth plane inclined at $35^\circ$ to the horizontal and against a smooth vertical wall, as shown.' + GE,
    [P(2, 3, r'寫出作用在球上的三個力及其方向。', r'State the three forces acting on the ball and their directions.',
       r'重量，豎直向下；牆的力，水平離開牆 (1)；斜面的法向反作用力，垂直於斜面（與豎直成 $35^\circ$）(1)',
       r'Weight, vertically downwards; force from the wall, horizontal away from the wall (1); normal reaction from the plane, perpendicular to the plane ($35^\circ$ to the vertical) (1)', '1+1'),
     P(3, 4, r'求牆施於球的力及斜面施於球的力。', r'Find the force exerted by the wall and the force exerted by the plane on the ball.',
       r'$R\cos35^\circ=W$ (1M)，$R=%s$ N (1A)；$N=R\sin35^\circ=%s$ N (1A)' % (sf(Ri), sf(Nw)),
       r'$R\cos35^\circ=W$ (1M), $R=%s$ N (1A); $N=R\sin35^\circ=%s$ N (1A)' % (sf(Ri), sf(Nw)), '1M+2A')],
    fig=inc_wall(35, '2.0 kg')))

# SQ16 中：側拉繩救車
F, th = 600.0, 5
Tm = F / (2 * S(th))
Q.append(sq(2,
    r'一輛陷在泥中的汽車以一條拉緊的繩繫於一棵樹。一名學生在繩的中點 M 以垂直於繩原來方向的力 $F=600$ N 拉繩。M 靜止時，繩的兩段各與原來的直線成 $5.0^\circ$，如圖所示（俯視圖，不按比例）。',
    r'A car stuck in mud is tied to a tree by a taut rope. A student pulls the midpoint M of the rope with a force $F=600$ N perpendicular to the original line of the rope. When M is at rest, each half of the rope makes $5.0^\circ$ with the original line, as shown (top view, not to scale).',
    [P(2, 3, r'求繩的張力。', r'Find the tension in the rope.', r'$2T\sin5.0^\circ=600$ (1M)，$T=%s$ N (1A)' % sf(Tm),
       r'$2T\sin5.0^\circ=600$ (1M), $T=%s$ N (1A)' % sf(Tm), '1M+1A'),
     P(2, 3, r'有人說：「用這方法，一個人可以用很小的力把汽車拉出來。」用物理解釋這說法。', r'Someone says, "With this method, a person can pull the car out with a small force." Explain this statement using physics.',
       r'繩的兩段只以張力的分量 $2T\sin\theta$ 平衡 $F$ (1)；$\theta$ 很小，所以 $T$ 遠大於 $F$，繩以很大的力拉汽車 (1)。',
       r'The force $F$ is balanced only by the components $2T\sin\theta$ (1); since $\theta$ is small, $T$ is much larger than $F$, so the rope pulls the car with a large force (1).', '1+1')],
    **figs(topview_car, 5)))

# SQ17 中：擺錘數據表
m = 0.50
W = m * g
Fs = [1.0, 2.0, 3.0, 4.0]
ths = [deg(math.atan(f / W)) for f in Fs]
T4 = math.hypot(W, 4.0)
Q.append(sq(2,
    r'一名學生以一個 0.50 kg 的擺錘做實驗：用一個水平力 $F$ 把擺錘拉開，量度擺錘靜止時繩與豎直所成的角 $\theta$。結果如下表（其中一格未填）。' + GZ,
    r'A student uses a 0.50 kg pendulum bob: a horizontal force $F$ pulls the bob aside and the angle $\theta$ between the string and the vertical is measured when the bob is at rest. The results are shown in the table (one entry is missing).' + GE,
    [P(2, 3, r'證明 $\tan\theta=\dfrac{F}{W}$，其中 $W$ 為擺錘的重量。', r'Show that $\tan\theta=\dfrac{F}{W}$, where $W$ is the weight of the bob.',
       r'水平：$T\sin\theta=F$；豎直：$T\cos\theta=W$ (1)；兩式相除得 $\tan\theta=\dfrac{F}{W}$ (1)',
       r'Horizontally $T\sin\theta=F$; vertically $T\cos\theta=W$ (1); dividing gives $\tan\theta=\dfrac{F}{W}$ (1)', '1+1'),
     P(2, 3, r'求表中未填的 $\theta$。', r'Find the missing value of $\theta$ in the table.',
       r'$\tan\theta=\dfrac{3.0}{%s}$ (1M)，$\theta=%s^\circ$ (1A)' % (sf(W), sf(ths[2])), r'$\tan\theta=\dfrac{3.0}{%s}$ (1M), $\theta=%s^\circ$ (1A)' % (sf(W), sf(ths[2])), '1M+1A'),
     P(2, 3, r'求 $F=4.0$ N 時繩的張力。', r'Find the tension in the string when $F=4.0$ N.',
       r'$T=\sqrt{%s^2+4.0^2}$ (1M) $=%s$ N (1A)' % (sf(W), sf(T4)), r'$T=\sqrt{%s^2+4.0^2}$ (1M) $=%s$ N (1A)' % (sf(W), sf(T4)), '1M+1A')],
    **figs(tbl, [('$F$ / N', ['1.0', '2.0', '3.0', '4.0']), (r'$\theta$', [dg(ths[0]), dg(ths[1]), '?', dg(ths[3])])],
           [('$F$ / N', ['1.0', '2.0', '3.0', '4.0']), (r'$\theta$', [dg(ths[0]), dg(ths[1]), '?', dg(ths[3])])], hw=1.4, cw=1.3)))

# SQ18 中：街燈（不對稱）
m, a, b = 20.0, 15, 25
W = m * g
TL, TR = two(W, a, b)
Q.append(sq(2,
    r'一盞 20 kg 的街燈以兩條鋼纜掛在兩幢大廈之間，左纜與水平成 $15^\circ$，右纜與水平成 $25^\circ$，街燈靜止，如圖所示。' + GZ,
    r'A 20 kg street lamp is hung between two buildings by two cables. The left cable makes $15^\circ$ and the right cable makes $25^\circ$ with the horizontal, and the lamp is at rest, as shown.' + GE,
    [P(1, 2, r'解釋為何兩條鋼纜張力的水平分量大小相等。', r'Explain why the horizontal components of the tensions in the two cables are equal in magnitude.',
       r'只有兩條鋼纜的張力有水平分量，而合力為零，所以兩者大小相等、方向相反 (1)。',
       r'Only the two tensions have horizontal components and the net force is zero, so they are equal and opposite (1).', '1'),
     P(4, 5, r'求兩條鋼纜的張力。', r'Find the tensions in the two cables.',
       r'$T_L\cos15^\circ=T_R\cos25^\circ$ (1M)；$T_L\sin15^\circ+T_R\sin25^\circ=%s$ (1M)；$T_L=%s$ N (1A)；$T_R=%s$ N (1A)' % (sf(W), sf(TL), sf(TR)),
       r'$T_L\cos15^\circ=T_R\cos25^\circ$ (1M); $T_L\sin15^\circ+T_R\sin25^\circ=%s$ (1M); $T_L=%s$ N (1A); $T_R=%s$ N (1A)' % (sf(W), sf(TL), sf(TR)), '2M+2A')],
    fig=hang([dict(a=15, side=-1, kind='w', len=3.0, alab=r'$15^\circ$', r=1.3, lab='$T_L$'), dict(a=25, side=1, kind='w', len=2.4, alab=r'$25^\circ$', r=1.0, lab='$T_R$')], '20 kg', H=1.7, O_lab=False)))

# SQ19 中：書在粗糙斜面上
m, th = 1.5, 20
W = m * g
fr = W * S(th)
Rn = W * C(th)
Q.append(sq(2,
    r'一本 1.5 kg 的書靜止在一塊與水平成 $20^\circ$ 的粗糙木板上，如圖所示。' + GZ,
    r'A 1.5 kg book rests on a rough board inclined at $20^\circ$ to the horizontal, as shown.' + GE,
    [P(2, 3, r'求木板施於書的摩擦力。', r'Find the friction exerted by the board on the book.', r'$f=mg\sin20^\circ$ (1M) $=%s$ N (1A)' % sf(fr),
       r'$f=mg\sin20^\circ$ (1M) $=%s$ N (1A)' % sf(fr), '1M+1A'),
     P(2, 3, r'求木板施於書的法向反作用力。', r'Find the normal reaction exerted by the board on the book.', r'$R=mg\cos20^\circ$ (1M) $=%s$ N (1A)' % sf(Rn),
       r'$R=mg\cos20^\circ$ (1M) $=%s$ N (1A)' % sf(Rn), '1M+1A'),
     P(2, 3, r'木板施於書的總力（$R$ 與摩擦力的合力）的大小和方向是怎樣的？', r'What are the magnitude and direction of the total force exerted by the board on the book (the resultant of $R$ and friction)?',
       r'$%s$ N (1A)，豎直向上 (1)（與重量平衡）' % sf(W), r'$%s$ N (1A), vertically upwards (1) (it balances the weight)' % sf(W), '1A+1')],
    fig=inc_force(20, None, '1.5 kg')))

# SQ20 中：餵食器（已知斜繩張力）
T1, th = 25.0, 60
Wd = T1 * S(th)
Th = T1 * C(th)
Q.append(sq(2,
    r'一個雀鳥餵食器以兩條輕繩掛着，靜止：一條繩水平地連到牆上，另一條繩與天花板成 $60^\circ$，其張力為 25 N，如圖所示。' + GZ,
    r'A bird feeder is held at rest by two light strings: one is horizontal and tied to a wall, the other makes $60^\circ$ with the ceiling and has a tension of 25 N, as shown.' + GE,
    [P(2, 3, r'求餵食器的重量。', r'Find the weight of the feeder.', r'$W=25\sin60^\circ$ (1M) $=%s$ N (1A)' % sf(Wd),
       r'$W=25\sin60^\circ$ (1M) $=%s$ N (1A)' % sf(Wd), '1M+1A'),
     P(2, 3, r'求水平繩的張力。', r'Find the tension in the horizontal string.', r'$T_h=25\cos60^\circ$ (1M) $=%s$ N (1A)' % sf(Th),
       r'$T_h=25\cos60^\circ$ (1M) $=%s$ N (1A)' % sf(Th), '1M+1A'),
     P(1, 2, r'求餵食器的質量。', r'Find the mass of the feeder.', r'$m=\dfrac{%s}{9.81}=%s$ kg (1A)' % (sf(Wd), sf(Wd / g)),
       r'$m=\dfrac{%s}{9.81}=%s$ kg (1A)' % (sf(Wd), sf(Wd / g)), '1A')],
    fig=hang([dict(a=60, side=-1, alab=r'$60^\circ$', lab='25 N', off=0.6), dict(a=0.0001, side=1, kind='w', len=2.0)], '', H=1.9)))

# SQ21 中：吊環
m, a1, a2 = 55.0, 10, 35
W = m * g
T1 = W / (2 * C(a1))
T2 = W / (2 * C(a2))
Q.append(sq(2,
    r'一名 55 kg 的體操運動員靜止地吊在兩個吊環上，兩條吊環繩對稱，各與豎直成 $10^\circ$。' + GZ,
    r'A 55 kg gymnast hangs at rest from two rings. The two ring ropes are symmetric, each making $10^\circ$ with the vertical.' + GE,
    [P(2, 3, r'求每條繩的張力。', r'Find the tension in each rope.', r'$2T\cos10^\circ=55\times9.81$ (1M)，$T=%s$ N (1A)' % sf(T1),
       r'$2T\cos10^\circ=55\times9.81$ (1M), $T=%s$ N (1A)' % sf(T1), '1M+1A'),
     P(2, 3, r'他把兩臂張開，使每條繩與豎直成 $35^\circ$，並再次靜止。求每條繩的新張力。', r'He spreads his arms so that each rope makes $35^\circ$ with the vertical and is again at rest. Find the new tension in each rope.',
       r'$2T\cos35^\circ=55\times9.81$ (1M)，$T=%s$ N (1A)' % sf(T2), r'$2T\cos35^\circ=55\times9.81$ (1M), $T=%s$ N (1A)' % sf(T2), '1M+1A'),
     P(1, 2, r'兩條繩的張力的合力在兩種情況下是否相同？解釋你的答案。', r'Is the resultant of the two tensions the same in both cases? Explain your answer.',
       r'相同，兩種情況下合力都要與他的重量平衡（$%s$ N 向上）(1)。' % sf(W), r'Yes; in both cases the resultant must balance his weight ($%s$ N upwards) (1).' % sf(W), '1')]))

# SQ22 中：靜止的箱子被斜拉
m, F, th = 25.0, 80.0, 30
W = m * g
f = F * C(th)
R = W - F * S(th)
Ct = math.hypot(f, R)
Q.append(sq(2,
    r'一個 25 kg 的箱子放在粗糙的水平地面上。一條繩以 80 N 的力斜向上拉箱子，繩與水平成 $30^\circ$，箱子仍然靜止，如圖所示。' + GZ,
    r'A 25 kg box rests on a rough horizontal floor. A rope pulls the box with a force of 80 N at $30^\circ$ above the horizontal, and the box remains at rest, as shown.' + GE,
    [P(2, 3, r'求地面施於箱子的摩擦力。', r'Find the friction exerted by the floor on the box.', r'$f=80\cos30^\circ$ (1M) $=%s$ N (1A)' % sf(f),
       r'$f=80\cos30^\circ$ (1M) $=%s$ N (1A)' % sf(f), '1M+1A'),
     P(2, 3, r'求地面施於箱子的法向反作用力。', r'Find the normal reaction exerted by the floor on the box.', r'$R=mg-80\sin30^\circ$ (1M) $=%s$ N (1A)' % sf(R),
       r'$R=mg-80\sin30^\circ$ (1M) $=%s$ N (1A)' % sf(R), '1M+1A'),
     P(2, 3, r'求地面施於箱子的總力的大小。', r'Find the magnitude of the total force exerted by the floor on the box.', r'$\sqrt{%s^2+%s^2}$ (1M) $=%s$ N (1A)' % (sf(f), sf(R), sf(Ct)),
       r'$\sqrt{%s^2+%s^2}$ (1M) $=%s$ N (1A)' % (sf(f), sf(R), sf(Ct)), '1M+1A')],
    fig=floor_rope(30, '25 kg', '80 N')))

# SQ23 中：兩艘拖船頂住水流
F = 3.0e4
Ts = F / (2 * C(25))
T1 = F * S(40) / S(65)
T2 = F * S(25) / S(65)
Q.append(sq(2,
    r'一艘貨輪停在河中，水流施於貨輪的力為 $3.0\times10^{4}$ N，方向向下游。兩艘拖船各以一條水平纜索繫於貨輪的同一點，向上游拉，使貨輪靜止。其他水平力可略去不計。',
    r'A cargo ship is in a river and the current exerts a force of $3.0\times10^{4}$ N on it, directed downstream. Two tugboats, each with a horizontal cable attached to the same point of the ship, pull upstream so that the ship stays at rest. Other horizontal forces are negligible.',
    [P(2, 3, r'若兩條纜索分別在上游方向的兩邊，各與上游方向成 $25^\circ$，求每條纜索的張力。', r'If the two cables are on either side of the upstream direction, each at $25^\circ$ to it, find the tension in each cable.',
       r'$2T\cos25^\circ=3.0\times10^{4}$ (1M)，$T=%s$ N (1A)' % sci(Ts),
       r'$2T\cos25^\circ=3.0\times10^{4}$ (1M), $T=%s$ N (1A)' % sci(Ts), '1M+1A'),
     P(4, 5, r'後來一艘拖船移位，它的纜索改為與上游方向成 $40^\circ$，另一條仍成 $25^\circ$（在另一邊），貨輪仍然靜止。求兩條纜索的張力。',
       r'Later one tug moves so that its cable makes $40^\circ$ with the upstream direction, while the other cable remains at $25^\circ$ (on the other side). The ship is still at rest. Find the tensions in the two cables.',
       r'垂直於水流：$T_1\sin25^\circ=T_2\sin40^\circ$ (1M)；沿水流：$T_1\cos25^\circ+T_2\cos40^\circ=3.0\times10^{4}$ (1M)；$T_1=%s$ N（$25^\circ$ 那條）(1A)；$T_2=%s$ N（$40^\circ$ 那條）(1A)' % (sci(T1), sci(T2)),
       r'Perpendicular to the current: $T_1\sin25^\circ=T_2\sin40^\circ$ (1M); along the current: $T_1\cos25^\circ+T_2\cos40^\circ=3.0\times10^{4}$ (1M); $T_1=%s$ N (the $25^\circ$ cable) (1A); $T_2=%s$ N (the $40^\circ$ cable) (1A)' % (sci(T1), sci(T2)), '2M+2A')]))

# SQ24 中：兩個彈簧秤
TPv, a, b = 6.0, 30, 50
TQv = TPv * S(a) / S(b)
Wv = TPv * C(a) + TQv * C(b)
Q.append(sq(2,
    r'一個重物以兩個彈簧秤 P 和 Q 掛着，靜止。P 與豎直成 $30^\circ$，讀數為 6.0 N；Q 與豎直成 $50^\circ$，如圖所示。彈簧秤的重量可略去不計。',
    r'A weight is held at rest by two spring balances P and Q. P makes $30^\circ$ with the vertical and reads 6.0 N; Q makes $50^\circ$ with the vertical, as shown. The weights of the balances are negligible.',
    [P(2, 3, r'求 Q 的讀數。', r'Find the reading of Q.', r'$6.0\sin30^\circ=T_Q\sin50^\circ$ (1M)，$T_Q=%s$ N (1A)' % sf(TQv),
       r'$6.0\sin30^\circ=T_Q\sin50^\circ$ (1M), $T_Q=%s$ N (1A)' % sf(TQv), '1M+1A'),
     P(2, 3, r'求重物的重量。', r'Find the weight.', r'$W=6.0\cos30^\circ+%s\cos50^\circ$ (1M) $=%s$ N (1A)' % (sf(TQv), sf(Wv)),
       r'$W=6.0\cos30^\circ+%s\cos50^\circ$ (1M) $=%s$ N (1A)' % (sf(TQv), sf(Wv)), '1M+1A')],
    fig=hang([dict(a=60, side=-1, lab='P', alab=r'$30^\circ$', ref='v', r=0.8, R=1.25), dict(a=40, side=1, lab='Q', alab=r'$50^\circ$', ref='v', r=0.6, R=0.95)], '', H=2.9, balance=True)))

# ---------- 難 ----------
# SQ25 難：晾衣繩（兩柱高度不同）
d, l, m = 3.0, 3.6, 2.0
W = m * g
fw, thw, l1, xh = washline('zh', d, l, 0.3, '2.0 kg', 1.0, True)
Tw = W / (2 * S(thw))
l_new = 3.2
thn = deg(math.acos(d / l_new))
Q.append(sq(3,
    r'兩支高度不同的柱相距 3.0 m，一條長 3.6 m 的輕晾衣繩繫於兩柱頂部。一件 2.0 kg 的衣服以光滑衣架掛在繩上，靜止，繩的兩段與水平所成的角均為 $\theta$，如圖所示。' + GZ,
    r'Two poles of different heights are 3.0 m apart. A light clothes line of length 3.6 m is tied to their tops. A 2.0 kg coat hangs on the line by a smooth hanger and is at rest; both parts of the line make an angle $\theta$ with the horizontal, as shown.' + GE,
    [P(2, 3, r'解釋為何繩的兩段與水平所成的角相同。', r'Explain why the two parts of the line make the same angle with the horizontal.',
       r'衣架光滑，所以繩兩段的張力相同 (1)；水平方向 $T\cos\theta_1=T\cos\theta_2$，所以 $\theta_1=\theta_2$ (1)。',
       r'The hanger is smooth so the tension is the same in both parts (1); horizontally $T\cos\theta_1=T\cos\theta_2$, so $\theta_1=\theta_2$ (1).', '1+1'),
     P(2, 3, r'求 $\theta$。', r'Find $\theta$.', r'$(l_1+l_2)\cos\theta=3.0$，即 $3.6\cos\theta=3.0$ (1M)；$\theta=%s^\circ$ (1A)' % sf(thw),
       r'$(l_1+l_2)\cos\theta=3.0$, i.e. $3.6\cos\theta=3.0$ (1M); $\theta=%s^\circ$ (1A)' % sf(thw), '1M+1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the line.', r'$2T\sin\theta=2.0\times9.81$ (1M)，$T=%s$ N (1A)' % sf(Tw),
       r'$2T\sin\theta=2.0\times9.81$ (1M), $T=%s$ N (1A)' % sf(Tw), '1M+1A'),
     P(1, 2, r'若改用一條長 3.2 m 的繩，繩的張力會增加還是減少？', r'If a line of length 3.2 m is used instead, will the tension increase or decrease?',
       r'增加（$\theta$ 變為 $%s^\circ$，$\sin\theta$ 較小）(1)' % sf(thn), r'Increase ($\theta$ becomes $%s^\circ$, so $\sin\theta$ is smaller) (1)' % sf(thn), '1')],
    fig_zh=fw, fig_en=washline('en', d, l, 0.3, '2.0 kg', 1.0, True)[0]))

# SQ26 難：最大負載
a, b, Tmax = 40, 70, 120.0
kA, kB = C(b) / S(a + b), C(a) / S(a + b)
Wm = Tmax / max(kA, kB)
Q.append(sq(3,
    r'一個物體以兩條輕繩 A 和 B 掛在天花板下，A 與天花板成 $40^\circ$，B 與天花板成 $70^\circ$，如圖所示。每條繩的張力超過 120 N 便會斷。',
    r'An object hangs from a ceiling by two light strings A and B. A makes $40^\circ$ and B makes $70^\circ$ with the ceiling, as shown. Each string breaks if its tension exceeds 120 N.',
    [P(3, 4, r'以物體的重量 $W$ 表示 $T_A$ 和 $T_B$。', r'Express $T_A$ and $T_B$ in terms of the weight $W$ of the object.',
       r'$T_A\cos40^\circ=T_B\cos70^\circ$；$T_A\sin40^\circ+T_B\sin70^\circ=W$ (1M)；$T_A=\dfrac{W\cos70^\circ}{\sin110^\circ}=%sW$ (1A)；$T_B=\dfrac{W\cos40^\circ}{\sin110^\circ}=%sW$ (1A)' % (sf(kA), sf(kB)),
       r'$T_A\cos40^\circ=T_B\cos70^\circ$; $T_A\sin40^\circ+T_B\sin70^\circ=W$ (1M); $T_A=\dfrac{W\cos70^\circ}{\sin110^\circ}=%sW$ (1A); $T_B=\dfrac{W\cos40^\circ}{\sin110^\circ}=%sW$ (1A)' % (sf(kA), sf(kB)), '1M+2A'),
     P(2, 3, r'求物體重量的最大值。', r'Find the maximum weight of the object.', r'$%sW=120$ (1M)，$W=%s$ N (1A)' % (sf(kB), sf(Wm)),
       r'$%sW=120$ (1M), $W=%s$ N (1A)' % (sf(kB), sf(Wm)), '1M+1A'),
     P(1, 2, r'當重量超過這個值時，哪一條繩先斷？', r'When the weight exceeds this value, which string breaks first?',
       r'B（較陡的繩，張力較大）(1)', r'B (the steeper string, which has the larger tension) (1)', '1')],
    fig=hang([dict(a=40, side=-1, lab='A', alab=r'$40^\circ$'), dict(a=70, side=1, lab='B', alab=r'$70^\circ$')], '', H=1.9)))

# SQ27 難：斜向上的力拉擺錘
m, th, ph = 0.30, 40, 25
W = m * g
Fq = W / (C(ph) / Tn(th) + S(ph))
Tq = Fq * C(ph) / S(th)
Q.append(sq(3,
    r'一個 0.30 kg 的擺錘以輕繩掛在天花板下。一個與水平成 $25^\circ$ 的力 $F$ 斜向上拉擺錘，擺錘靜止時繩與豎直成 $40^\circ$，如圖所示。' + GZ,
    r'A 0.30 kg pendulum bob hangs from a ceiling by a light string. A force $F$ at $25^\circ$ above the horizontal pulls the bob, and when the bob is at rest the string makes $40^\circ$ with the vertical, as shown.' + GE,
    [P(2, 3, r'寫出擺錘在水平方向和豎直方向的力平衡方程。', r'Write down the equations for the balance of forces on the bob in the horizontal and vertical directions.',
       r'水平：$F\cos25^\circ=T\sin40^\circ$ (1)；豎直：$T\cos40^\circ+F\sin25^\circ=0.30\times9.81$ (1)',
       r'Horizontal: $F\cos25^\circ=T\sin40^\circ$ (1); vertical: $T\cos40^\circ+F\sin25^\circ=0.30\times9.81$ (1)', '1+1'),
     P(4, 5, r'求 $F$ 和繩的張力 $T$。', r'Find $F$ and the tension $T$ in the string.',
       r'$T=\dfrac{F\cos25^\circ}{\sin40^\circ}$ (1M)；代入：$F\left(\dfrac{\cos25^\circ}{\tan40^\circ}+\sin25^\circ\right)=%s$ (1M)；$F=%s$ N (1A)；$T=%s$ N (1A)' % (sf(W), sf(Fq), sf(Tq)),
       r'$T=\dfrac{F\cos25^\circ}{\sin40^\circ}$ (1M); substituting: $F\left(\dfrac{\cos25^\circ}{\tan40^\circ}+\sin25^\circ\right)=%s$ (1M); $F=%s$ N (1A); $T=%s$ N (1A)' % (sf(W), sf(Fq), sf(Tq)), '2M+2A')],
    fig=pend(40, (25, '$F$', r'$25^\circ$'), bob='0.30 kg', Flen=1.4)))

# SQ28 難：不對稱 V 形槽
m, a1, a2 = 3.0, 30, 50
W = m * g
R1 = W * S(a2) / S(a1 + a2)
R2 = W * S(a1) / S(a1 + a2)
Q.append(sq(3,
    r'一個 3.0 kg 的光滑球放在一個 V 形槽內，槽的左面與水平成 $30^\circ$，右面與水平成 $50^\circ$，如圖所示。設左面和右面施於球的法向反作用力分別為 $R_1$ 和 $R_2$。' + GZ,
    r'A smooth 3.0 kg ball rests in a V-shaped groove. The left face makes $30^\circ$ and the right face makes $50^\circ$ with the horizontal, as shown. Let the normal reactions from the left and right faces be $R_1$ and $R_2$.' + GE,
    [P(1, 2, r'寫出 $R_1$ 和 $R_2$ 各與豎直所成的角。', r'State the angle that each of $R_1$ and $R_2$ makes with the vertical.',
       r'$R_1$：$30^\circ$；$R_2$：$50^\circ$ (1)', r'$R_1$: $30^\circ$; $R_2$: $50^\circ$ (1)', '1'),
     P(2, 3, r'寫出水平和豎直方向的力平衡方程。', r'Write down the equations for the balance of forces in the horizontal and vertical directions.',
       r'$R_1\sin30^\circ=R_2\sin50^\circ$ (1)；$R_1\cos30^\circ+R_2\cos50^\circ=%s$ (1)' % sf(W),
       r'$R_1\sin30^\circ=R_2\sin50^\circ$ (1); $R_1\cos30^\circ+R_2\cos50^\circ=%s$ (1)' % sf(W), '1+1'),
     P(3, 4, r'求 $R_1$ 和 $R_2$。', r'Find $R_1$ and $R_2$.',
       r'代入 $R_1=\dfrac{R_2\sin50^\circ}{\sin30^\circ}$ (1M)；$R_2=%s$ N (1A)；$R_1=%s$ N (1A)' % (sf(R2), sf(R1)),
       r'Substitute $R_1=\dfrac{R_2\sin50^\circ}{\sin30^\circ}$ (1M); $R_2=%s$ N (1A); $R_1=%s$ N (1A)' % (sf(R2), sf(R1)), '1M+2A')],
    fig=vgroove(30, 50, lab='3.0 kg')))

# SQ29 難：逐漸增大水平力
W, Tb = 20.0, 29.0
Fm = math.sqrt(Tb ** 2 - W ** 2)
thm = deg(math.atan(Fm / W))
Q.append(sq(3,
    r'一個重 20 N 的物體以一條輕繩掛在天花板下。一個水平力 $F$ 由零開始慢慢增大，物體每一刻都可視為處於平衡，繩與豎直成 $\theta$。繩的張力超過 29 N 便會斷。',
    r'An object of weight 20 N hangs from a ceiling by a light string. A horizontal force $F$ is slowly increased from zero; the object can be regarded as in equilibrium at every instant, with the string at an angle $\theta$ to the vertical. The string breaks if its tension exceeds 29 N.',
    [P(2, 3, r'證明繩的張力 $T=\sqrt{W^2+F^2}$。', r'Show that the tension in the string is $T=\sqrt{W^2+F^2}$.',
       r'$T\sin\theta=F$，$T\cos\theta=W$ (1)；平方相加：$T^2(\sin^2\theta+\cos^2\theta)=F^2+W^2$，$T=\sqrt{W^2+F^2}$ (1)',
       r'$T\sin\theta=F$, $T\cos\theta=W$ (1); squaring and adding: $T^2(\sin^2\theta+\cos^2\theta)=F^2+W^2$, $T=\sqrt{W^2+F^2}$ (1)', '1+1'),
     P(2, 3, r'求繩斷之前 $F$ 的最大值。', r'Find the maximum value of $F$ before the string breaks.', r'$F=\sqrt{29^2-20^2}$ (1M) $=%s$ N (1A)' % sf(Fm, 2),
       r'$F=\sqrt{29^2-20^2}$ (1M) $=%s$ N (1A)' % sf(Fm, 2), '1M+1A'),
     P(1, 2, r'求此時的 $\theta$。', r'Find $\theta$ at that moment.', r'$\tan\theta=\dfrac{21}{20}$，$\theta=%s^\circ$ (1A)' % sf(thm),
       r'$\tan\theta=\dfrac{21}{20}$, $\theta=%s^\circ$ (1A)' % sf(thm), '1A'),
     P(2, 3, r'有學生說：「只要繩夠堅固，把 $F$ 增大至足夠大，繩便可以變成水平。」這說法是否正確？解釋你的答案。',
       r'A student says, "If the string is strong enough, increasing $F$ sufficiently will make the string horizontal." Is this statement correct? Explain your answer.',
       r'不正確 (1)。張力的豎直分量必須一直等於 $W$；繩水平時豎直分量為零，不能與重量平衡（$\theta$ 只會趨近 $90^\circ$）(1)。',
       r'Incorrect (1). The vertical component of the tension must always equal $W$; a horizontal string has no vertical component and cannot balance the weight ($\theta$ only approaches $90^\circ$) (1).', '1+1')]))

# SQ30 難：勻速拉箱子，地面總力
m, F, th = 18.0, 70.0, 30
W = m * g
f = F * C(th)
R = W - F * S(th)
Ct = math.hypot(f, R)
phi = deg(math.atan(f / R))
Q.append(sq(3,
    r'一個 18 kg 的箱子被一條與水平成 $30^\circ$ 的繩以 70 N 的力拉着，沿粗糙的水平地面以勻速度移動，如圖所示。' + GZ,
    r'An 18 kg box is pulled by a rope at $30^\circ$ above the horizontal with a force of 70 N and moves at constant velocity along a rough horizontal floor, as shown.' + GE,
    [P(3, 4, r'求地面施於箱子的摩擦力和法向反作用力。', r'Find the friction and the normal reaction exerted by the floor on the box.',
       r'勻速：合力為零 (1M)；$f=70\cos30^\circ=%s$ N (1A)；$R=18\times9.81-70\sin30^\circ=%s$ N (1A)' % (sf(f), sf(R)),
       r'Constant velocity: net force zero (1M); $f=70\cos30^\circ=%s$ N (1A); $R=18\times9.81-70\sin30^\circ=%s$ N (1A)' % (sf(f), sf(R)), '1M+2A'),
     P(3, 4, r'把摩擦力和法向反作用力合成為地面施於箱子的單一個力 $C$。求 $C$ 的大小及它與豎直所成的角。這樣，箱子可視為只受三個力，這三個力有甚麼關係？',
       r'Combine the friction and the normal reaction into a single force $C$ exerted by the floor on the box. Find the magnitude of $C$ and the angle it makes with the vertical. The box can then be regarded as acted on by only three forces; how are these three forces related?',
       r'$C=\sqrt{%s^2+%s^2}=%s$ N (1A)；$\tan\phi=\dfrac{%s}{%s}$，$\phi=%s^\circ$（向後傾斜）(1A)；$C$、重量和拉力首尾相接組成閉合三角形（合力為零）(1)' % (sf(f), sf(R), sf(Ct), sf(f), sf(R), sf(phi)),
       r'$C=\sqrt{%s^2+%s^2}=%s$ N (1A); $\tan\phi=\dfrac{%s}{%s}$, $\phi=%s^\circ$ (tilted backwards) (1A); $C$, the weight and the pull form a closed triangle head to tail (zero resultant) (1)' % (sf(f), sf(R), sf(Ct), sf(f), sf(R), sf(phi)), '2A+1')],
    fig=floor_rope(30, '18 kg', '70 N')))

# =====================================================================
# S 短計算（20）
# =====================================================================
# S1 易
m, th = 4.0, 20
W = m * g
T1 = W / (2 * C(th))
Q.append(s(1, 2, 3,
    r'一盞 4.0 kg 的吊燈以兩條相同的鏈對稱地掛着，每條鏈與豎直成 $20^\circ$，吊燈靜止。求每條鏈的張力。' + GZ,
    r'A 4.0 kg ceiling lamp is supported symmetrically by two identical chains, each making $20^\circ$ with the vertical. The lamp is at rest. Find the tension in each chain.' + GE,
    r'$2T\cos20^\circ=4.0\times9.81$ (1M)；$T=%s$ N (1A)' % sf(T1), r'$2T\cos20^\circ=4.0\times9.81$ (1M); $T=%s$ N (1A)' % sf(T1)))

# S2 易
F3 = math.hypot(16.0, 12.0)
an = deg(math.atan(12 / 16))
Q.append(s(1, 3, 4,
    r'三個共點力作用在一個物體上，物體處於平衡。其中兩個力是 16 N 向東及 12 N 向北。求第三個力的大小和方向。',
    r'Three concurrent forces act on an object which is in equilibrium. Two of the forces are 16 N due east and 12 N due north. Find the magnitude and direction of the third force.',
    r'第三力與兩力的合力大小相等、方向相反 (1M)；大小 $=\sqrt{16^2+12^2}=%s$ N (1A)；方向：指向西南，與西方成 $\tan^{-1}\dfrac{12}{16}=%s^\circ$（偏南）(1A)' % (sf(F3, 2), sf(an)),
    r'The third force is equal and opposite to the resultant of the two (1M); magnitude $=\sqrt{16^2+12^2}=%s$ N (1A); direction: towards the south-west, at $\tan^{-1}\dfrac{12}{16}=%s^\circ$ south of west (1A)' % (sf(F3, 2), sf(an))))

# S3 易
W, th = 3.0, 20
Fh = W * Tn(th)
Q.append(s(1, 2, 3,
    r'一個重 3.0 N 的擺錘以輕繩掛着。一個水平力 $F$ 把擺錘拉開，使繩與豎直成 $20^\circ$ 並保持靜止。求 $F$。',
    r'A pendulum bob of weight 3.0 N hangs on a light string. A horizontal force $F$ pulls the bob aside so that the string makes $20^\circ$ with the vertical and the bob is at rest. Find $F$.',
    r'$\tan20^\circ=\dfrac{F}{W}$ (1M)；$F=3.0\tan20^\circ=%s$ N (1A)' % sf(Fh), r'$\tan20^\circ=\dfrac{F}{W}$ (1M); $F=3.0\tan20^\circ=%s$ N (1A)' % sf(Fh)))

# S4 易
W, th = 60.0, 45
Tc = W / S(th)
Q.append(s(1, 2, 3,
    r'一個重 60 N 的吊籃掛在牆上支架的末端 P。支架由一支水平輕桿及一條與桿成 $45^\circ$ 的鏈組成。求鏈的張力。',
    r'A basket of weight 60 N hangs from the end P of a wall bracket made of a horizontal light rod and a chain at $45^\circ$ to the rod. Find the tension in the chain.',
    r'$T\sin45^\circ=60$ (1M)；$T=%s$ N (1A)' % sf(Tc), r'$T\sin45^\circ=60$ (1M); $T=%s$ N (1A)' % sf(Tc)))

# S5 易
m, th = 50.0, 10
W = m * g
Tt = W / (2 * S(th))
Q.append(s(1, 2, 3,
    r'一名 50 kg 的雜技員靜止地站在繩的中點，繩的兩段各與水平成 $10^\circ$。求繩的張力。' + GZ,
    r'A 50 kg acrobat stands at rest at the midpoint of a rope. Each half of the rope makes $10^\circ$ with the horizontal. Find the tension in the rope.' + GE,
    r'$2T\sin10^\circ=50\times9.81$ (1M)；$T=%s$ N (1A)' % sf(Tt), r'$2T\sin10^\circ=50\times9.81$ (1M); $T=%s$ N (1A)' % sf(Tt)))

# S6 易
W, th = 50.0, 20
Fh = W * Tn(th)
Q.append(s(1, 2, 3,
    r'一個重 50 N 的方塊被一個水平力 $F$ 推着，靜止在一個與水平成 $20^\circ$ 的光滑斜面上。求 $F$。',
    r'A block of weight 50 N is held at rest on a smooth plane inclined at $20^\circ$ to the horizontal by a horizontal force $F$. Find $F$.',
    r'沿斜面：$F\cos20^\circ=50\sin20^\circ$ (1M)；$F=50\tan20^\circ=%s$ N (1A)' % sf(Fh), r'Along the plane: $F\cos20^\circ=50\sin20^\circ$ (1M); $F=50\tan20^\circ=%s$ N (1A)' % sf(Fh)))

# ---------- 中 ----------
# S7
W, a, b = 200.0, 50, 30
T50, T30 = two(W, a, b)
Q.append(s(2, 3, 4,
    r'一個重 200 N 的物體以兩條輕繩掛在天花板下，左繩與天花板成 $50^\circ$，右繩與天花板成 $30^\circ$，物體靜止。求兩條繩的張力。',
    r'An object of weight 200 N hangs at rest from a ceiling by two light strings. The left string makes $50^\circ$ and the right string makes $30^\circ$ with the ceiling. Find the tensions in the two strings.',
    r'$T_1\cos50^\circ=T_2\cos30^\circ$；$T_1\sin50^\circ+T_2\sin30^\circ=200$ (1M)；左繩 $T_1=%s$ N (1A)；右繩 $T_2=%s$ N (1A)' % (sf(T50), sf(T30)),
    r'$T_1\cos50^\circ=T_2\cos30^\circ$; $T_1\sin50^\circ+T_2\sin30^\circ=200$ (1M); left string $T_1=%s$ N (1A); right string $T_2=%s$ N (1A)' % (sf(T50), sf(T30))))

# S8
m, th = 0.80, 65
W = m * g
Ti = W / S(th)
Th = W / Tn(th)
Q.append(s(2, 3, 4,
    r'一個 0.80 kg 的小燈籠以兩條輕繩掛着，靜止：一條繩水平地連到牆上，另一條繩與天花板成 $65^\circ$。求兩條繩的張力。' + GZ,
    r'A 0.80 kg small lantern is held at rest by two light strings: one is horizontal and tied to a wall, the other makes $65^\circ$ with the ceiling. Find the tensions in the two strings.' + GE,
    r'斜繩：$T\sin65^\circ=0.80\times9.81$ (1M)，$T=%s$ N (1A)；水平繩：$T\cos65^\circ=%s$ N (1A)' % (sf(Ti), sf(Th)),
    r'Inclined string: $T\sin65^\circ=0.80\times9.81$ (1M), $T=%s$ N (1A); horizontal string: $T\cos65^\circ=%s$ N (1A)' % (sf(Ti), sf(Th))))

# S9
m, th = 1.2, 25
W = m * g
Tr = W / C(th)
Nw = W * Tn(th)
Q.append(s(2, 3, 4,
    r'一個 1.2 kg 的球以一條繩掛在一幅光滑的豎直牆上，球靠着牆靜止，繩與牆成 $25^\circ$。求繩的張力及牆施於球的力。' + GZ,
    r'A 1.2 kg ball hangs by a string against a smooth vertical wall and is at rest. The string makes $25^\circ$ with the wall. Find the tension in the string and the force exerted by the wall on the ball.' + GE,
    r'$T\cos25^\circ=1.2\times9.81$ (1M)，$T=%s$ N (1A)；$N=T\sin25^\circ=%s$ N (1A)' % (sf(Tr), sf(Nw)),
    r'$T\cos25^\circ=1.2\times9.81$ (1M), $T=%s$ N (1A); $N=T\sin25^\circ=%s$ N (1A)' % (sf(Tr), sf(Nw))))

# S10
m, a = 4.0, 30
W = m * g
Nn = W / (2 * C(a))
Q.append(s(2, 2, 3,
    r'一個 4.0 kg 的光滑圓柱放在一個 V 形槽內，槽的兩個面都與水平成 $30^\circ$。求每個面施於圓柱的法向反作用力。' + GZ,
    r'A smooth 4.0 kg cylinder rests in a V-shaped groove whose two faces both make $30^\circ$ with the horizontal. Find the normal reaction exerted by each face on the cylinder.' + GE,
    r'每個法向力與豎直成 $30^\circ$：$2R\cos30^\circ=4.0\times9.81$ (1M)；$R=%s$ N (1A)' % sf(Nn),
    r'Each normal force makes $30^\circ$ with the vertical: $2R\cos30^\circ=4.0\times9.81$ (1M); $R=%s$ N (1A)' % sf(Nn)))

# S11
W, th = 0.050, 10
Lf = W * C(th)
D = W * S(th)
Q.append(s(2, 3, 4,
    r'一架重 0.050 N 的紙飛機沿一條與水平成 $10^\circ$ 的直線以勻速度向下滑翔，受重量、垂直於運動方向的升力 $L$ 及與運動方向相反的空氣阻力 $D$ 作用。求 $L$ 和 $D$。',
    r'A paper plane of weight 0.050 N glides downwards at constant velocity along a straight line at $10^\circ$ to the horizontal. It is acted on by its weight, a lift $L$ perpendicular to the motion and air resistance $D$ opposite to the motion. Find $L$ and $D$.',
    r'合力為零 (1M)；$L=0.050\cos10^\circ=%s$ N (1A)；$D=0.050\sin10^\circ=%s$ N (1A)' % (sf(Lf), sci(D)),
    r'Net force is zero (1M); $L=0.050\cos10^\circ=%s$ N (1A); $D=0.050\sin10^\circ=%s$ N (1A)' % (sf(Lf), sci(D))))

# S12
F, ang = 5.0, 60
F3 = 2 * F * C(ang / 2)
Q.append(s(2, 2, 3,
    r'一個小環在水平桌上受三條水平繩拉着而靜止。其中兩條繩的拉力都是 5.0 N，兩繩之間的夾角為 $60^\circ$。求第三條繩的拉力。',
    r'A small ring on a horizontal table is held at rest by three horizontal strings. Two of the strings each pull with 5.0 N and the angle between them is $60^\circ$. Find the pull of the third string.',
    r'兩力的合力沿角平分線：$2\times5.0\cos30^\circ$ (1M) $=%s$ N (1A)' % sf(F3), r'The resultant of the two lies along the bisector: $2\times5.0\cos30^\circ$ (1M) $=%s$ N (1A)' % sf(F3)))

# S13
m, th = 0.80, 30
W = m * g
fr, Rn = W * S(th), W * C(th)
Q.append(s(2, 3, 4,
    r'一個 0.80 kg 的筆盒靜止在一個與水平成 $30^\circ$ 的粗糙斜面上。求斜面施於筆盒的摩擦力和法向反作用力。' + GZ,
    r'A 0.80 kg pencil case rests on a rough plane inclined at $30^\circ$ to the horizontal. Find the friction and the normal reaction exerted by the plane on the pencil case.' + GE,
    r'沿斜面：$f=mg\sin30^\circ$ (1M) $=%s$ N (1A)；垂直於斜面：$R=mg\cos30^\circ=%s$ N (1A)' % (sf(fr), sf(Rn)),
    r'Along the plane: $f=mg\sin30^\circ$ (1M) $=%s$ N (1A); perpendicular to the plane: $R=mg\cos30^\circ=%s$ N (1A)' % (sf(fr), sf(Rn))))

# S14
Tt, th = 3000.0, 20
mm = 2 * Tt * C(th) / g
Q.append(s(2, 3, 4,
    r'起重機的吊鈎以兩條吊索吊着一件靜止的貨物，每條吊索的張力為 3000 N，各與豎直成 $20^\circ$。求貨物的質量。' + GZ,
    r'The hook of a crane holds a load at rest by two slings. Each sling has a tension of 3000 N and makes $20^\circ$ with the vertical. Find the mass of the load.' + GE,
    r'$W=2\times3000\cos20^\circ$ (1M) $=%s$ N (1A)；$m=\dfrac{W}{9.81}=%s$ kg (1A)' % (sf(2 * Tt * C(th)), sf(mm)),
    r'$W=2\times3000\cos20^\circ$ (1M) $=%s$ N (1A); $m=\dfrac{W}{9.81}=%s$ kg (1A)' % (sf(2 * Tt * C(th)), sf(mm))))

# S15
m, F, th = 10.0, 40.0, 25
W = m * g
R = W - F * S(th)
f = F * C(th)
Q.append(s(2, 3, 4,
    r'一個 10 kg 的箱子靜止在粗糙的水平地面上，一條繩以 40 N 的力拉它，繩與水平成 $25^\circ$（斜向上）。求地面施於箱子的法向反作用力和摩擦力。' + GZ,
    r'A 10 kg box rests on a rough horizontal floor. A rope pulls it with a force of 40 N at $25^\circ$ above the horizontal. Find the normal reaction and the friction exerted by the floor on the box.' + GE,
    r'豎直：$R+40\sin25^\circ=10\times9.81$ (1M)，$R=%s$ N (1A)；水平：$f=40\cos25^\circ=%s$ N (1A)' % (sf(R), sf(f)),
    r'Vertically: $R+40\sin25^\circ=10\times9.81$ (1M), $R=%s$ N (1A); horizontally: $f=40\cos25^\circ=%s$ N (1A)' % (sf(R), sf(f))))

# S16
Tb, th = 500.0, 30
Cf, Fw = Tb * C(th), Tb * S(th)
Q.append(s(2, 2, 3,
    r'一艘小船以一條水平繩繫於河岸的柱，保持靜止，繩的張力為 500 N，與河岸成 $30^\circ$。船另外只受兩個水平力：水流的力（平行於河岸）和風力（垂直於河岸）。求這兩個力的大小。',
    r'A small boat is tied to a post on the river bank by a horizontal rope and stays at rest. The tension in the rope is 500 N and the rope makes $30^\circ$ with the bank. The only other horizontal forces on the boat are the current force (parallel to the bank) and the wind force (perpendicular to the bank). Find the magnitudes of these two forces.',
    r'水流的力 $=500\cos30^\circ=%s$ N (1A)；風力 $=500\sin30^\circ=%s$ N (1A)' % (sf(Cf), sf(Fw)),
    r'Current force $=500\cos30^\circ=%s$ N (1A); wind force $=500\sin30^\circ=%s$ N (1A)' % (sf(Cf), sf(Fw))))

# ---------- 難 ----------
# S17
d, l, W = 2.4, 3.0, 18.0
cth = d / l
sth = math.sqrt(1 - cth ** 2)
Tw = W / (2 * sth)
Q.append(s(3, 3, 4,
    r'兩支高度不同的柱相距 2.4 m，一條長 3.0 m 的輕繩繫於兩柱頂部。一個重 18 N 的物體以光滑的掛鈎掛在繩上，靜止。求繩的張力。',
    r'Two poles of different heights are 2.4 m apart. A light rope of length 3.0 m is tied to their tops. An object of weight 18 N hangs on the rope by a smooth hook and is at rest. Find the tension in the rope.',
    r'掛鈎光滑，兩段張力及與水平的角相同：$3.0\cos\theta=2.4$ (1M)，$\sin\theta=%s$；$2T\sin\theta=18$ (1M)；$T=%s$ N (1A)' % (sf(sth, 2), sf(Tw, 2)),
    r'The hook is smooth, so both parts have the same tension and the same angle: $3.0\cos\theta=2.4$ (1M), $\sin\theta=%s$; $2T\sin\theta=18$ (1M); $T=%s$ N (1A)' % (sf(sth, 2), sf(Tw, 2))))

# S18
a, b, Tmax = 45, 30, 80.0
k45, k30 = C(b) / S(a + b), C(a) / S(a + b)
Wm = Tmax / max(k45, k30)
Q.append(s(3, 3, 4,
    r'一個物體以兩條輕繩掛在天花板下，兩條繩分別與天花板成 $45^\circ$ 和 $30^\circ$。每條繩可承受的最大張力為 80 N。求物體重量的最大值。',
    r'An object hangs from a ceiling by two light strings making $45^\circ$ and $30^\circ$ with the ceiling. Each string can withstand a maximum tension of 80 N. Find the maximum weight of the object.',
    r'$T_{45}=\dfrac{W\cos30^\circ}{\sin75^\circ}=%sW$，$T_{30}=\dfrac{W\cos45^\circ}{\sin75^\circ}=%sW$ (1M)；$45^\circ$ 的繩張力較大，先達 80 N (1M)；$W=\dfrac{80}{%s}=%s$ N (1A)' % (sf(k45), sf(k30), sf(k45), sf(Wm)),
    r'$T_{45}=\dfrac{W\cos30^\circ}{\sin75^\circ}=%sW$, $T_{30}=\dfrac{W\cos45^\circ}{\sin75^\circ}=%sW$ (1M); the $45^\circ$ string has the larger tension and reaches 80 N first (1M); $W=\dfrac{80}{%s}=%s$ N (1A)' % (sf(k45), sf(k30), sf(k45), sf(Wm))))

# S19
W, th, ph = 5.0, 30, 10
Fd = W / (C(ph) / Tn(th) - S(ph))
Td = Fd * C(ph) / S(th)
Q.append(s(3, 3, 5,
    r'一個重 5.0 N 的擺錘以輕繩掛在天花板下。一個力 $F$ 以與水平成 $10^\circ$ 的方向斜向下拉擺錘，擺錘靜止時繩與豎直成 $30^\circ$。求 $F$。',
    r'A pendulum bob of weight 5.0 N hangs from a ceiling by a light string. A force $F$ pulls the bob at $10^\circ$ below the horizontal, and when the bob is at rest the string makes $30^\circ$ with the vertical. Find $F$.',
    r'水平：$F\cos10^\circ=T\sin30^\circ$；豎直：$T\cos30^\circ=5.0+F\sin10^\circ$ (1M)；消去 $T$：$F\left(\dfrac{\cos10^\circ}{\tan30^\circ}-\sin10^\circ\right)=5.0$ (1M)；$F=%s$ N (1A)' % sf(Fd),
    r'Horizontal: $F\cos10^\circ=T\sin30^\circ$; vertical: $T\cos30^\circ=5.0+F\sin10^\circ$ (1M); eliminating $T$: $F\left(\dfrac{\cos10^\circ}{\tan30^\circ}-\sin10^\circ\right)=5.0$ (1M); $F=%s$ N (1A)' % sf(Fd)))

# S20
W, D = 4000.0, 300.0
Lf = math.sqrt(W ** 2 - D ** 2)
thg = deg(math.asin(D / W))
Q.append(s(3, 3, 4,
    r'一架重 4000 N 的滑翔機以勻速度沿直線向下滑翔，受重量、升力 $L$（垂直於運動方向）及空氣阻力 $D=300$ N（與運動方向相反）作用。求 $L$ 及滑翔路徑與水平所成的角。',
    r'A glider of weight 4000 N glides downwards in a straight line at constant velocity under its weight, lift $L$ (perpendicular to the motion) and air resistance $D=300$ N (opposite to the motion). Find $L$ and the angle between the glide path and the horizontal.',
    r'$L$ 與 $D$ 互相垂直，合力等於 $W$：$L=\sqrt{4000^2-300^2}$ (1M) $=%s$ N (1A)；$D=W\sin\theta$，$\theta=\sin^{-1}\dfrac{300}{4000}=%s^\circ$ (1A)' % (sf(Lf), sf(thg)),
    r'$L$ and $D$ are perpendicular and their resultant equals $W$: $L=\sqrt{4000^2-300^2}$ (1M) $=%s$ N (1A); $D=W\sin\theta$, $\theta=\sin^{-1}\dfrac{300}{4000}=%s^\circ$ (1A)' % (sf(Lf), sf(thg))))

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
    k = Counter(q['kind'] for q in Q)
    assert k == {'MC': 50, 'SQ': 30, 'S': 20}, k
    d = Counter(q['diff'] for q in Q)
    assert abs(d[1] - 30) <= 3 and abs(d[2] - 50) <= 4 and abs(d[3] - 20) <= 3, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    # 數值抽查
    assert sf(two(80.0, 40, 20)[0]) == '86.8'
    assert sf(4.0 / (C(20) / Tn(30) + S(20))) == '2.03'


_selfcheck()
