# B4 新題批次 B4-b4：斜面（incline）——有摩擦及無摩擦、上滑及下滑
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'incline': {'zh': '斜面', 'en': 'Inclined planes'}}
T = 'incline'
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



# ---------------- 斜面圖 ----------------
def _lab_at(x, y, ang, lab, d=0.32):
    return r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (x + d * C(ang), y + d * S(ang), lab)


def slope(theta, L=4.4, d=0.55, w=1.2, hh=0.6, blab=None, forces=(), vel=None, rope=False, hpush=None,
          alab=None, ground_=True, vpos=0.0, voff=0.35, extra='', hlab=None, llab=None, fill='gray!35', blk=True, scale_len=1.0):
    """斜面向右上升，角在 (0,0)。方塊底部中心在沿斜面 d*L 處。
    forces: (kind, label[, length]) ；kind：'W' 向下、'R' 垂直斜面向外、'up'/'down' 沿斜面（由方塊中心）、
    'fup'/'fdown' 摩擦（由接觸面中點）、'pull' 沿斜面向上（由前面）、'push' 沿斜面向上推（由後面）、
    ('ang', a) 與斜面成 a 角向上方（由前面）、'H' 水平推（由左面）。
    vel：'up' / 'down'，在方塊上方畫速度箭咀。"""
    h = L * Tn(theta)
    b = PIC + r'\filldraw[fill=gray!10,draw=black,thick] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (L, L, h)
    if ground_:
        b += ground(-0.5, L + 0.5, 0)
    ux, uy = C(theta), S(theta)
    nx, ny = -S(theta), C(theta)
    D = d * L / C(theta)
    px, py = D * ux, D * uy
    cx, cy = px + nx * hh / 2, py + ny * hh / 2
    if blk:
        b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\filldraw[fill=%s,draw=black,thick] (%.3f,0) rectangle (%.3f,%.3f);' % (
            px, py, theta, fill, -w / 2, w / 2, hh)
        if blab:
            b += r'\node[font=\footnotesize] at (0,%.3f) {%s};' % (hh / 2, blab)
        b += r'\end{scope}'
    lx = max(1.3, 0.62 / Tn(theta))
    if lx <= 1.31:
        b += arc(0, 0, 0, theta, 0.9, alab or dg(theta, 2), R=1.32)
    else:
        b += arc(0, 0, 0, theta, lx - 0.4, None)
        b += r'\node[anchor=west,inner sep=1pt] at (%.3f,%.3f) {%s};' % (lx - 0.36, (lx - 0.36) * Tn(theta) * 0.40, alab or dg(theta, 2))
    fx, fy = cx + ux * w / 2, cy + uy * w / 2      # 前面中點
    bx, by = cx - ux * w / 2, cy - uy * w / 2      # 後面中點
    for f in forces:
        kind, lab = f[0], f[1]
        ln = (f[2] if len(f) > 2 else 1.1) * scale_len
        if kind == 'W':
            b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (cx, cy, cx, cy - ln)
            b += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (cx, cy - ln + 0.12, lab)
        elif kind == 'R':
            ex, ey = cx + nx * ln, cy + ny * ln
            b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (cx, cy, ex, ey)
            b += _lab_at(ex, ey, theta + 90, lab, 0.28)
        elif kind in ('up', 'down'):
            sg = 1 if kind == 'up' else -1
            sx, sy = (fx, fy) if sg > 0 else (bx, by)
            ex, ey = sx + sg * ux * ln, sy + sg * uy * ln
            b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (sx, sy, ex, ey)
            b += _lab_at(ex, ey, theta if sg > 0 else theta + 180, lab, 0.3)
        elif kind in ('fup', 'fdown'):
            sg = 1 if kind == 'fup' else -1
            sx, sy = px + sg * ux * w / 2 + nx * 0.06, py + sg * uy * w / 2 + ny * 0.06
            ex, ey = sx + sg * ux * ln, sy + sg * uy * ln
            b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (sx, sy, ex, ey)
            b += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (ex - sg * ux * 0.15 + nx * 0.3, ey - sg * uy * 0.15 + ny * 0.3, lab)
        elif kind == 'pull':
            ex, ey = fx + ux * ln, fy + uy * ln
            b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (fx, fy, ex, ey)
            b += _lab_at(ex, ey, theta + 90, lab, 0.3)
        elif kind == 'push':
            sx, sy = bx - ux * ln, by - uy * ln
            b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (sx, sy, bx, by)
            b += _lab_at((sx + bx) / 2, (sy + by) / 2, theta + 90, lab, 0.3)
        elif kind == 'H':
            ex = bx - 0.02
            b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (ex - ln, by, ex, by)
            b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (ex - ln * 0.55, by, lab)
        elif isinstance(kind, tuple) and kind[0] == 'ang':
            a = theta + kind[1]
            ex, ey = fx + ln * C(a), fy + ln * S(a)
            b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (fx, fy, ex, ey)
            b += _lab_at(ex, ey, a, lab, 0.3)
            b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (fx, fy, fx + 1.0 * ux, fy + 1.0 * uy)
            b += arc(fx, fy, theta, a, 0.6, r'$%s^\circ$' % sf(kind[1], 2), R=0.95)
    if vel:
        sg = 1 if vel == 'up' else -1
        o = hh + voff
        mx, my = px + nx * o + ux * vpos, py + ny * o + uy * vpos
        b += r'\draw[->,thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (mx - sg * ux * 0.45, my - sg * uy * 0.45, mx + sg * ux * 0.45, my + sg * uy * 0.45)
        b += r'\node[inner sep=1pt] at (%.3f,%.3f) {$v$};' % (mx + nx * 0.25, my + ny * 0.25)
    if rope:
        tx, ty = (L - 0.25) , (L - 0.25) * Tn(theta)
        tx, ty = tx + nx * hh / 2, ty + ny * hh / 2
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (fx, fy, tx, ty)
        b += r'\draw[line width=1.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (L - 0.25 - nx * 0.05, (L - 0.25) * Tn(theta) - ny * 0.05, tx + nx * 0.12, ty + ny * 0.12)
        if rope is not True:
            b += _lab_at((fx + tx) / 2, (fy + ty) / 2, theta + 90, rope, 0.25)
    if hlab:
        b += r'\draw[<->] (%.3f,0) -- (%.3f,%.3f);' % (L + 0.35, L + 0.35, h)
        b += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (L + 0.35, h / 2, hlab)
    if llab:
        b += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (L / 2 - 0.45 * S(theta) + (0.0 if blk else 0), h / 2 + 0.45 * C(theta) - (0 if blk else 0), llab) if not blk else \
             r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (L * 0.55 + 0.35 * S(theta), L * 0.55 * Tn(theta) - 0.35 * C(theta) + 0.0, llab)
    return b + extra + END


def vt_axes(W=2.4, H=1.6, tl='$t$', vl='$v$', y0=None):
    y0 = H / 2 if y0 is None else y0
    s = r'\draw[->] (0,0) -- (0,%.2f) node[above,inner sep=1pt] {%s};' % (H + 0.2, vl)
    s += r'\draw[->] (0,%.2f) -- (%.2f,%.2f) node[right,inner sep=1pt] {%s};' % (y0, W + 0.2, y0, tl)
    s += r'\node[left,inner sep=1pt,font=\footnotesize] at (0,%.2f) {0};' % y0
    return s


def vt_panel(pts, W=2.4, H=1.6, y0=None):
    """pts：(t, v) 已縮放到 0..W、-..+ 的座標（v 相對 y0）。"""
    y0 = H / 2 if y0 is None else y0
    s = r'\begin{scope}[yshift=-%.2fcm]' % (H + 0.2) if False else ''
    s += vt_axes(W, H, y0=y0)
    s += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (t, y0 + v) for t, v in pts) + ';'
    return s


def opt4(panels, sep=3.4, top=2.0, lx=-0.35):
    s = PIC
    for i, p in enumerate(panels):
        s += r'\begin{scope}[shift={(%.2f,0)}]%s\node[font=\sffamily\bfseries] at (%.2f,%.2f) {%s};\end{scope}' % (
            i * sep, p, lx, top, 'ABCD'[i])
    return s + END


def graph(xs, ys, xl, yl, xt, yt, W=4.2, H=3.0, pts=None, line=None, gridstep=None):
    """簡單線圖：xs/ys 軸範圍 (min,max)，xt/yt 刻度列表。"""
    X = lambda x: (x - xs[0]) / (xs[1] - xs[0]) * W
    Y = lambda y: (y - ys[0]) / (ys[1] - ys[0]) * H
    s = PIC
    if gridstep:
        s += r'\draw[gray!40,thin] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (gridstep, W, H)
    s += r'\draw[->] (0,0) -- (%.2f,0) node[right,inner sep=2pt] {%s};' % (W + 0.3, xl)
    s += r'\draw[->] (0,0) -- (0,%.2f) node[above,inner sep=2pt] {%s};' % (H + 0.3, yl)
    for x in xt:
        s += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,inner sep=1pt,font=\footnotesize] {%s};' % (X(x), X(x), sf(x, 2) if not isinstance(x, str) else x)
    for y in yt:
        s += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,inner sep=1pt,font=\footnotesize] {%s};' % (Y(y), Y(y), y if isinstance(y, str) else ('%g' % y))
    if line:
        s += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(a), Y(c)) for a, c in line) + ';'
    if pts:
        for a, c in pts:
            s += r'\fill (%.3f,%.3f) circle (1.6pt);' % (X(a), Y(c))
    return s + END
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


def acc(x, n=3):
    return sf(x, n) + r' m s$^{-2}$'


def vel(x, n=3):
    return sf(x, n) + r' m s$^{-1}$'


def mtr(x, n=3):
    return sf(x, n) + ' m'


def sec(x, n=3):
    return sf(x, n) + ' s'


def mg_(m):
    return m * g


def rpanel(kind, W=2.3, H=1.5):
    s = r'\draw[->] (0,0) -- (0,%.2f) node[above,inner sep=1pt] {$R$};' % (H + 0.25)
    s += r'\draw[->] (0,0) -- (%.2f,0) node[right,inner sep=1pt] {$\theta$};' % (W + 0.25)
    s += r'\draw (%.2f,0) -- (%.2f,-0.07) node[below,inner sep=1pt,font=\footnotesize] {$90^\circ$};' % (W, W)
    s += r'\node[below left,inner sep=1pt,font=\footnotesize] at (0,0) {0};'
    if kind == 'cos':
        pts = [(W * a / 90, H * 0.85 * C(a)) for a in range(0, 91, 5)]
    elif kind == 'lin':
        pts = [(0, H * 0.85), (W, 0)]
    elif kind == 'sin':
        pts = [(W * a / 90, H * 0.85 * S(a)) for a in range(0, 91, 5)]
    else:
        pts = [(0, H * 0.6), (W, H * 0.6)]
    s += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % p for p in pts) + ';'
    return s


Q = []
# =====================================================================
# MC（50）
# =====================================================================
# ---------- 易（15） ----------
# MC1
m, th = 6.0, 18
W = m * g
Q.append(mc(1,
    r'一個 6.0 kg 的膠箱放在一塊與水平成 $18^\circ$ 的斜板上，如圖所示。箱子重量沿斜板方向的分量是多少？' + GZ,
    r'A 6.0 kg plastic box is placed on a board inclined at $18^\circ$ to the horizontal, as shown. What is the component of the weight of the box along the board?' + GE,
    N(W * S(th)), [N(W * C(th)), N(m * S(th)), N(W)], 'A',
    r'沿斜面分量 $=mg\sin18^\circ=6.0\times9.81\times\sin18^\circ=%s$ N。B：用了 $\cos18^\circ$（那是垂直於斜面的分量）；C：漏了 $g$；D：整個重量。' % sf(W * S(th)),
    r'Component along the incline $=mg\sin18^\circ=6.0\times9.81\times\sin18^\circ=%s$ N. B: $\cos18^\circ$ used (that is the component perpendicular to the incline); C: $g$ omitted; D: the whole weight.' % sf(W * S(th)),
    fig=slope(18, blab='6.0 kg', d=0.5)))

# MC2
m, th = 1.2, 15
W = m * g
Q.append(mc(1,
    r'一本 1.2 kg 的書靜止在一張與水平成 $15^\circ$ 的傾斜書桌面上。桌面施於書的法向反作用力是多少？' + GZ,
    r'A 1.2 kg book rests on a sloping desk top inclined at $15^\circ$ to the horizontal. What is the normal reaction exerted by the desk top on the book?' + GE,
    N(W * C(th)), [N(W * S(th)), N(W), N(W / C(th))], 'B',
    r'垂直於斜面方向沒有加速度：$R=mg\cos15^\circ=1.2\times9.81\times\cos15^\circ=%s$ N。A：用了 $\sin$；C：以為 $R$ 等於重量；D：$mg/\cos\theta$ 只適用於有水平推力的情況。' % sf(W * C(th)),
    r'There is no acceleration perpendicular to the incline: $R=mg\cos15^\circ=1.2\times9.81\times\cos15^\circ=%s$ N. A: $\sin$ used; C: $R$ taken to equal the weight; D: $mg/\cos\theta$ applies only when there is a horizontal push.' % sf(W * C(th))))

# MC3
th = 12
Q.append(mc(1,
    r'一架雪橇在一個與水平成 $12^\circ$ 的結冰斜坡上滑下。摩擦力及空氣阻力可略去不計。雪橇的加速度是多少？' + GZ,
    r'A sledge slides down an icy slope inclined at $12^\circ$ to the horizontal. Friction and air resistance are negligible. What is the acceleration of the sledge?' + GE,
    acc(g * S(th)), [acc(g * C(th)), acc(g), acc(g * Tn(th))], 'C',
    r'沿斜面的合力 $=mg\sin12^\circ$，所以 $a=g\sin12^\circ=%s$ m s$^{-2}$。A：用了 $\cos$；B：以為加速度等於 $g$；D：用了 $\tan$。' % sf(g * S(th)),
    r'The net force along the slope is $mg\sin12^\circ$, so $a=g\sin12^\circ=%s$ m s$^{-2}$. A: $\cos$ used; B: acceleration taken as $g$; D: $\tan$ used.' % sf(g * S(th))))

# MC4
Q.append(mc(1,
    r'兩個方塊 X 和 Y 的質量分別為 $m$ 和 $3m$，在同一個光滑斜面上由靜止釋放。X 和 Y 的加速度之比 $a_X:a_Y$ 是多少？',
    r'Two blocks X and Y of masses $m$ and $3m$ respectively are released from rest on the same smooth incline. What is the ratio of their accelerations $a_X:a_Y$?',
    '1 : 1', ['1 : 3', '3 : 1', '1 : 9'], 'D',
    r'$a=\dfrac{mg\sin\theta}{m}=g\sin\theta$，與質量無關，所以比為 1 : 1。A、B：誤以為加速度與質量成正比或反比；C：把比例平方。',
    r'$a=\dfrac{mg\sin\theta}{m}=g\sin\theta$, which is independent of mass, so the ratio is 1 : 1. A, B: acceleration wrongly taken to be proportional or inversely proportional to mass; C: ratio squared.'))

# MC5
Q.append(mc(1,
    r'一個木箱靜止在一條粗糙的斜道上。斜道施於木箱的摩擦力的方向是怎樣的？',
    r'A wooden crate rests on a rough ramp. What is the direction of the friction exerted by the ramp on the crate?',
    ('沿斜道向上', 'Up along the ramp'),
    [('沿斜道向下', 'Down along the ramp'), ('垂直於斜道向外', 'Perpendicular to the ramp, away from it'), ('豎直向上', 'Vertically upwards')], 'A',
    r'重量沿斜道的分量有令木箱向下滑的趨勢，靜摩擦力阻止這趨勢，所以沿斜道向上。C 是法向反作用力的方向；D 是斜道施於木箱的合力（法向力與摩擦力的合力）的方向。',
    r'The component of the weight along the ramp tends to make the crate slide down; static friction opposes this tendency, so it acts up along the ramp. C is the direction of the normal reaction; D is the direction of the total force from the ramp (normal reaction plus friction).'))

# MC6
Wt, th = 30.0, 25
Q.append(mc(1,
    r'一個重 30 N 的方塊靜止在一個與水平成 $25^\circ$ 的粗糙斜面上，如圖所示。方塊所受的摩擦力是多少？',
    r'A block of weight 30 N rests on a rough incline at $25^\circ$ to the horizontal, as shown. What is the friction acting on the block?',
    N(Wt * S(th)), [N(Wt * C(th)), '30 N', '0 N'], 'B',
    r'方塊靜止，沿斜面合力為零：$f=W\sin25^\circ=30\sin25^\circ=%s$ N。A：用了 $\cos$；C：以為摩擦力等於重量；D：以為靜止的物體不受摩擦力。' % sf(Wt * S(th)),
    r'The block is at rest, so the net force along the incline is zero: $f=W\sin25^\circ=30\sin25^\circ=%s$ N. A: $\cos$ used; C: friction taken to equal the weight; D: thinking a stationary object has no friction on it.' % sf(Wt * S(th)),
    fig=slope(25, forces=[('W', '30 N'), ('R', '$R$'), ('fup', '$f$', 0.9)], d=0.5)))

# MC7
Q.append(mc(1,
    r'一個方塊沿一個光滑斜面滑下。以下哪些陳述是正確的？\par (1) 方塊所受的合力沿斜面向下。\par (2) 斜面施於方塊的法向反作用力小於方塊的重量。\par (3) 方塊愈向下滑，加速度愈大。',
    r'A block slides down a smooth incline. Which of the following statements are correct?\par (1) The net force on the block acts down along the incline.\par (2) The normal reaction exerted by the incline on the block is smaller than the weight of the block.\par (3) The further the block slides, the greater its acceleration.',
    st('12'), [st('1'), st('13'), st('123')], 'C',
    r'(1) 垂直於斜面的力互相抵消，合力為 $mg\sin\theta$ 沿斜面向下，正確。(2) $R=mg\cos\theta<mg$，正確。(3) 合力不變，加速度 $g\sin\theta$ 不變（速度增加，加速度不變），錯誤。',
    r'(1) The forces perpendicular to the incline cancel, so the net force is $mg\sin\theta$ down the incline: correct. (2) $R=mg\cos\theta<mg$: correct. (3) The net force is constant, so the acceleration $g\sin\theta$ is constant (the velocity increases, not the acceleration): wrong.'))

# MC8
x = 20.0 / 50.0
Q.append(mc(1,
    r'一個重 50 N 的物體放在斜面上，它的重量沿斜面的分量是 20 N。斜面與水平所成的角是多少？',
    r'An object of weight 50 N is placed on an incline. The component of its weight along the incline is 20 N. What is the angle between the incline and the horizontal?',
    dg(deg(math.asin(x))), [dg(deg(math.acos(x))), dg(deg(math.atan(x))), dg(deg(math.atan(1 / x)))], 'D',
    r'$50\sin\theta=20$，$\theta=\sin^{-1}0.4=%s^\circ$。A：用了 $\cos^{-1}$；B：用了 $\tan^{-1}(20/50)$；C：用了 $\tan^{-1}(50/20)$。' % sf(deg(math.asin(x))),
    r'$50\sin\theta=20$, so $\theta=\sin^{-1}0.4=%s^\circ$. A: $\cos^{-1}$ used; B: $\tan^{-1}(20/50)$ used; C: $\tan^{-1}(50/20)$ used.' % sf(deg(math.asin(x)))))

# MC9
m, th = 12.0, 14
W = m * g
Q.append(mc(1,
    r'一個 12 kg 的郵包沿一條與水平成 $14^\circ$ 的粗糙滑槽以勻速度滑下，如圖所示。郵包所受的摩擦力是多少？' + GZ,
    r'A 12 kg parcel slides down a rough chute inclined at $14^\circ$ to the horizontal at constant velocity, as shown. What is the friction acting on the parcel?' + GE,
    N(W * S(th)), [N(W * C(th)), '0 N', N(W)], 'A',
    r'勻速度表示合力為零，沿滑槽方向：$f=mg\sin14^\circ=12\times9.81\times\sin14^\circ=%s$ N。B：用了 $\cos$；C：以為物體在動便不受摩擦力，或以為勻速不需要考慮摩擦；D：以為摩擦力等於重量。' % sf(W * S(th)),
    r'Constant velocity means zero net force. Along the chute: $f=mg\sin14^\circ=12\times9.81\times\sin14^\circ=%s$ N. B: $\cos$ used; C: thinking friction can be ignored at constant velocity; D: friction taken to equal the weight.' % sf(W * S(th)),
    fig=slope(14, blab='12 kg', vel='down', d=0.5)))

# MC10
Q.append(mc(1,
    r'一個方塊放在斜面上。斜面與水平成甚麼角時，方塊重量沿斜面的分量等於垂直於斜面的分量？',
    r'A block is placed on an incline. At what angle between the incline and the horizontal is the component of the weight along the incline equal to the component perpendicular to the incline?',
    r'$45^\circ$', [r'$30^\circ$', r'$60^\circ$', r'$90^\circ$'], 'B',
    r'$mg\sin\theta=mg\cos\theta$，即 $\tan\theta=1$，$\theta=45^\circ$。在 $30^\circ$ 時沿斜面分量較小；在 $60^\circ$ 時較大；在 $90^\circ$ 時垂直分量為零。',
    r'$mg\sin\theta=mg\cos\theta$ gives $\tan\theta=1$, so $\theta=45^\circ$. At $30^\circ$ the component along the incline is smaller; at $60^\circ$ it is larger; at $90^\circ$ the perpendicular component is zero.'))

# MC11
Q.append(mc(1,
    r'一個箱子靜止在粗糙斜面上。以下哪一項列出了作用在箱子上的全部力？（$W$：重量；$R$：法向反作用力；$f$：摩擦力）',
    r'A box rests on a rough incline. Which of the following lists all the forces acting on the box? ($W$: weight; $R$: normal reaction; $f$: friction)',
    ('$W$、$R$、$f$', '$W$, $R$, $f$'),
    [('只有 $W$、$R$', '$W$ and $R$ only'), ('$W$、$R$、一個沿斜面向下的「下滑力」', '$W$, $R$ and a “sliding force” down the incline'),
     ('$W$、$R$、$f$、一個沿斜面向下的「下滑力」', '$W$, $R$, $f$ and a “sliding force” down the incline')], 'C',
    r'只有三個力：重量、法向反作用力和摩擦力。「沿斜面向下的力」只是重量的分量 $W\sin\theta$，不是另一個力，不可重複計算（B、D 錯）。粗糙斜面上靜止的箱子必定受摩擦力（A 錯）。',
    r'There are only three forces: weight, normal reaction and friction. The “force down the incline” is just the component $W\sin\theta$ of the weight, not an extra force, so it must not be counted again (B, D wrong). A box at rest on a rough incline must have friction acting on it (A wrong).'))

# MC12
m, th = 4.0, 28
W = m * g
Q.append(mc(1,
    r'一個 4.0 kg 的方塊放在一個與水平成 $28^\circ$ 的光滑斜面上，由一條與斜面平行的繩拉住而保持靜止，如圖所示。繩的張力是多少？' + GZ,
    r'A 4.0 kg block on a smooth incline at $28^\circ$ to the horizontal is held at rest by a string parallel to the incline, as shown. What is the tension in the string?' + GE,
    N(W * S(th)), [N(W * C(th)), N(W), N(W * Tn(th))], 'D',
    r'沿斜面：$T=mg\sin28^\circ=4.0\times9.81\times\sin28^\circ=%s$ N。A：用了 $\cos$；B：以為張力等於重量；C：用了 $\tan$（水平推力才用 $\tan$）。' % sf(W * S(th)),
    r'Along the incline: $T=mg\sin28^\circ=4.0\times9.81\times\sin28^\circ=%s$ N. A: $\cos$ used; B: tension taken to equal the weight; C: $\tan$ used (that is for a horizontal push).' % sf(W * S(th)),
    fig=slope(28, blab='4.0 kg', rope='$T$', d=0.45)))

# MC13
Q.append(mc(1,
    r'在實驗中，一名學生把跑道的一端墊高，剛好補償了小車所受的摩擦力。然後他輕推小車一下，使它沿跑道向下運動。放手後，小車會怎樣運動？',
    r'In an experiment, a student raises one end of a runway so that the friction on a trolley is just compensated. He then gives the trolley a gentle push down the runway. How does the trolley move after it is released?',
    ('以勻速度運動', 'It moves at constant velocity.'),
    [('加速向下運動', 'It accelerates down the runway.'), ('減速，最後停下', 'It decelerates and finally stops.'), ('立即停下', 'It stops immediately.')], 'A',
    r'摩擦力剛好被重量沿跑道的分量抵消，合力為零，由牛頓第一定律，小車以勻速度運動（點紙帶上的點距相等）。B：以為重量分量大於摩擦力；C、D：忽略了重量分量。',
    r'Friction is exactly balanced by the component of the weight along the runway, so the net force is zero and by Newton’s first law the trolley moves at constant velocity (evenly spaced dots on the ticker tape). B: weight component wrongly taken to exceed friction; C, D: the weight component is ignored.'))

# MC14
Q.append(mc(1,
    r'一個方塊靜止在斜面上。斜面施於方塊的法向反作用力的方向是怎樣的？',
    r'A block rests on an incline. What is the direction of the normal reaction exerted by the incline on the block?',
    ('垂直於斜面向外', 'Perpendicular to the incline, away from it'),
    [('豎直向上', 'Vertically upwards'), ('沿斜面向上', 'Up along the incline'), ('水平', 'Horizontal')], 'B',
    r'法向反作用力總是垂直於接觸面。A：只有在水平面上才是豎直向上；C 是摩擦力可能的方向；D 錯。',
    r'The normal reaction is always perpendicular to the contact surface. A: it is vertical only on a horizontal surface; C is a possible direction of friction; D is wrong.'))

# MC15
th, t = 20, 3.0
Q.append(mc(1,
    r'一名滑雪者由靜止開始沿一個與水平成 $20^\circ$ 的斜坡滑下。摩擦力及空氣阻力可略去不計。3.0 s 後滑雪者的速率是多少？' + GZ,
    r'A skier starts from rest and slides down a slope inclined at $20^\circ$ to the horizontal. Friction and air resistance are negligible. What is the speed of the skier after 3.0 s?' + GE,
    vel(g * S(th) * t), [vel(g * C(th) * t), vel(g * t), vel(g * S(th) * t / 2)], 'C',
    r'$a=g\sin20^\circ=%s$ m s$^{-2}$，$v=at=%s$ m s$^{-1}$。A：用了 $\cos$；B：以為 $a=g$；D：多除了 2（誤用 $s=\frac12at^2$ 的形式）。' % (sf(g * S(th)), sf(g * S(th) * t)),
    r'$a=g\sin20^\circ=%s$ m s$^{-2}$, $v=at=%s$ m s$^{-1}$. A: $\cos$ used; B: $a=g$ assumed; D: wrongly divided by 2 (confusing with $s=\frac12at^2$).' % (sf(g * S(th)), sf(g * S(th) * t))))

# ---------- 中（25） ----------
# MC16
m, th, f = 5.0, 32, 12.0
a = (m * g * S(th) - f) / m
Q.append(mc(2,
    r'一個 5.0 kg 的方塊沿一個與水平成 $32^\circ$ 的粗糙斜面滑下，所受的摩擦力為 12 N，如圖所示。方塊的加速度是多少？' + GZ,
    r'A 5.0 kg block slides down a rough incline at $32^\circ$ to the horizontal. The friction on it is 12 N, as shown. What is the acceleration of the block?' + GE,
    acc(a), [acc((m * g * S(th) + f) / m), acc(g * S(th)), acc((m * g * C(th) - f) / m)], 'D',
    r'沿斜面：$mg\sin32^\circ-f=ma$，$a=\dfrac{5.0\times9.81\sin32^\circ-12}{5.0}=%s$ m s$^{-2}$。A：摩擦力方向弄錯（加上 $f$）；B：漏了摩擦力；C：用了 $\cos$。' % sf(a),
    r'Along the incline: $mg\sin32^\circ-f=ma$, so $a=\dfrac{5.0\times9.81\sin32^\circ-12}{5.0}=%s$ m s$^{-2}$. A: friction in the wrong direction (added); B: friction omitted; C: $\cos$ used.' % sf(a),
    fig=slope(32, blab='5.0 kg', vel='down', forces=[('fup', '12 N', 0.9)], d=0.55, vpos=-0.2)))

# MC17
m, th, f = 0.80, 15, 1.2
a = g * S(th) + f / m
Q.append(mc(2,
    r'一個 0.80 kg 的冰球被推上一條與水平成 $15^\circ$ 的粗糙斜道，離手後沿斜道向上滑，所受的摩擦力為 1.2 N。冰球向上滑時的減速度是多少？' + GZ,
    r'A 0.80 kg puck is pushed up a rough ramp at $15^\circ$ to the horizontal. After leaving the hand it slides up the ramp with a friction of 1.2 N acting on it. What is the deceleration of the puck while it slides up?' + GE,
    acc(a), [acc(g * S(th) - f / m), acc(g * S(th)), acc(g * C(th) + f / m)], 'A',
    r'向上滑時重量分量和摩擦力都沿斜道向下：$a=g\sin15^\circ+\dfrac{1.2}{0.80}=%s$ m s$^{-2}$。B：摩擦力方向弄錯；C：漏了摩擦力；D：用了 $\cos$。' % sf(a),
    r'While sliding up, both the weight component and friction act down the ramp: $a=g\sin15^\circ+\dfrac{1.2}{0.80}=%s$ m s$^{-2}$. B: friction in the wrong direction; C: friction omitted; D: $\cos$ used.' % sf(a)))

# MC18
m, th, f, a = 25.0, 10, 40.0, 0.60
F = m * a + m * g * S(th) + f
Q.append(mc(2,
    r'一條與斜道平行的繩把一個 25 kg 的木箱沿一條與水平成 $10^\circ$ 的粗糙斜道拉上，如圖所示。木箱受到 40 N 的摩擦力，加速度為 0.60 m s$^{-2}$。繩的拉力 $F$ 是多少？' + GZ,
    r'A rope parallel to a ramp pulls a 25 kg crate up a rough ramp at $10^\circ$ to the horizontal, as shown. The friction on the crate is 40 N and its acceleration is 0.60 m s$^{-2}$. What is the pulling force $F$ of the rope?' + GE,
    N(F), [N(F - f), N(F - m * a), N(m * a + m * g * S(th) - f)], 'B',
    r'$F-mg\sin10^\circ-f=ma$，$F=25\times0.60+25\times9.81\sin10^\circ+40=%s$ N。A：漏了摩擦力；C：漏了 $ma$（當作勻速）；D：摩擦力方向弄錯。' % sf(F),
    r'$F-mg\sin10^\circ-f=ma$, so $F=25\times0.60+25\times9.81\sin10^\circ+40=%s$ N. A: friction omitted; C: $ma$ omitted (treated as constant velocity); D: friction in the wrong direction.' % sf(F),
    fig=slope(10, blab='25 kg', forces=[('pull', '$F$', 1.0)], vel='up', d=0.45, vpos=-0.2, L=4.8)))

# MC19
m, th = 1.5, 40
W = m * g
Q.append(mc(2,
    r'一個 1.5 kg 的方塊放在一個與水平成 $40^\circ$ 的光滑斜面上，由一個水平力 $F$ 推住而保持靜止，如圖所示。斜面施於方塊的法向反作用力是多少？' + GZ,
    r'A 1.5 kg block on a smooth incline at $40^\circ$ to the horizontal is held at rest by a horizontal force $F$, as shown. What is the normal reaction exerted by the incline on the block?' + GE,
    N(W / C(th)), [N(W * C(th)), N(W), N(W * S(th))], 'C',
    r'沿斜面：$F\cos40^\circ=mg\sin40^\circ$，$F=mg\tan40^\circ$；垂直於斜面：$R=mg\cos40^\circ+F\sin40^\circ=\dfrac{mg}{\cos40^\circ}=%s$ N。A：漏了 $F$ 的垂直分量；B：以為 $R$ 等於重量；D：用錯分量。' % sf(W / C(th)),
    r'Along the incline: $F\cos40^\circ=mg\sin40^\circ$, so $F=mg\tan40^\circ$. Perpendicular: $R=mg\cos40^\circ+F\sin40^\circ=\dfrac{mg}{\cos40^\circ}=%s$ N. A: the perpendicular component of $F$ omitted; B: $R$ taken to equal the weight; D: wrong component.' % sf(W / C(th)),
    fig=slope(40, blab='1.5 kg', forces=[('H', '$F$', 1.2)], d=0.5, L=3.4)))

# MC20
x = 24.0 / 80.0
Q.append(mc(2,
    r'一個重 80 N 的物體沿一條粗糙斜道以勻速度滑下，所受的摩擦力為 24 N。斜道與水平所成的角是多少？',
    r'An object of weight 80 N slides down a rough ramp at constant velocity. The friction on it is 24 N. What is the angle between the ramp and the horizontal?',
    dg(deg(math.asin(x))), [dg(deg(math.acos(x))), dg(deg(math.atan(x))), dg(deg(math.atan(1 / x)))], 'D',
    r'勻速度：$80\sin\theta=24$，$\theta=\sin^{-1}0.3=%s^\circ$。A：用了 $\cos^{-1}$；B：用了 $\tan^{-1}$；C：用了 $\tan^{-1}(80/24)$。' % sf(deg(math.asin(x))),
    r'Constant velocity: $80\sin\theta=24$, so $\theta=\sin^{-1}0.3=%s^\circ$. A: $\cos^{-1}$ used; B: $\tan^{-1}$ used; C: $\tan^{-1}(80/24)$ used.' % sf(deg(math.asin(x)))))

# MC21
u, th = 5.0, 25
a = g * S(th)
Q.append(mc(2,
    r'一個方塊以 5.0 m s$^{-1}$ 的初速沿一個與水平成 $25^\circ$ 的光滑斜面向上滑。方塊沿斜面向上滑行多遠才瞬時靜止？' + GZ,
    r'A block is projected up a smooth incline at $25^\circ$ to the horizontal with an initial speed of 5.0 m s$^{-1}$. How far does the block travel up the incline before it comes to rest momentarily?' + GE,
    mtr(u ** 2 / (2 * a)), [mtr(u ** 2 / (2 * g * C(th))), mtr(u ** 2 / a), mtr(u / a)], 'A',
    r'減速度 $a=g\sin25^\circ=%s$ m s$^{-2}$；$0=u^2-2as$，$s=\dfrac{5.0^2}{2\times%s}=%s$ m。B：用了 $\cos$；C：漏了 2；D：算出的是時間 $u/a$（單位錯）。' % (sf(a), sf(a), sf(u ** 2 / (2 * a))),
    r'Deceleration $a=g\sin25^\circ=%s$ m s$^{-2}$; $0=u^2-2as$, so $s=\dfrac{5.0^2}{2\times%s}=%s$ m. B: $\cos$ used; C: the 2 omitted; D: that is the time $u/a$ (wrong quantity).' % (sf(a), sf(a), sf(u ** 2 / (2 * a)))))

# MC22
s_, th = 2.4, 35
a = g * S(th)
Q.append(mc(2,
    r'一個方塊在一個長 2.4 m、與水平成 $35^\circ$ 的光滑斜面頂端由靜止釋放。方塊滑到斜面底部需時多少？' + GZ,
    r'A block is released from rest at the top of a smooth incline of length 2.4 m inclined at $35^\circ$ to the horizontal. How long does the block take to reach the bottom?' + GE,
    sec(math.sqrt(2 * s_ / a)), [sec(math.sqrt(2 * s_ / (g * C(th)))), sec(math.sqrt(s_ / a)), sec(s_ / a)], 'B',
    r'$a=g\sin35^\circ=%s$ m s$^{-2}$；$s=\frac12at^2$，$t=\sqrt{\dfrac{2\times2.4}{%s}}=%s$ s。A：用了 $\cos$；C：漏了 2；D：誤用 $t=s/a$。' % (sf(a), sf(a), sf(math.sqrt(2 * s_ / a))),
    r'$a=g\sin35^\circ=%s$ m s$^{-2}$; $s=\frac12at^2$, so $t=\sqrt{\dfrac{2\times2.4}{%s}}=%s$ s. A: $\cos$ used; C: the 2 omitted; D: $t=s/a$ wrongly used.' % (sf(a), sf(a), sf(math.sqrt(2 * s_ / a)))))

# MC23
m, th, al = 3.0, 20, 25
F = m * g * S(th) / C(al)
Q.append(mc(2,
    r'一個力 $F$ 以與斜面成 $25^\circ$ 的方向拉一個 3.0 kg 的方塊，使它沿一個與水平成 $20^\circ$ 的光滑斜面以勻速度向上運動，如圖所示。$F$ 的大小是多少？' + GZ,
    r'A force $F$ at $25^\circ$ to the incline pulls a 3.0 kg block up a smooth incline at $20^\circ$ to the horizontal at constant velocity, as shown. What is the magnitude of $F$?' + GE,
    N(F), [N(m * g * S(th)), N(m * g * S(th) * C(al)), N(m * g * S(th) / S(al))], 'C',
    r'沿斜面合力為零：$F\cos25^\circ=mg\sin20^\circ$，$F=\dfrac{3.0\times9.81\sin20^\circ}{\cos25^\circ}=%s$ N。A：忽略 $F$ 的方向；B：乘了 $\cos25^\circ$ 而不是除；D：用了 $\sin25^\circ$。' % sf(F),
    r'Net force along the incline is zero: $F\cos25^\circ=mg\sin20^\circ$, so $F=\dfrac{3.0\times9.81\sin20^\circ}{\cos25^\circ}=%s$ N. A: the direction of $F$ ignored; B: multiplied by $\cos25^\circ$ instead of dividing; D: $\sin25^\circ$ used.' % sf(F),
    fig=slope(20, blab='3.0 kg', forces=[(('ang', 25), '$F$', 1.2)], d=0.42, vel='up', vpos=-0.3)))

# MC24
Q.append(mc(2,
    r'一個方塊靜止在粗糙斜面上，重量沿斜面的分量為 15 N。一名學生用一個與斜面平行、沿斜面向上的 10 N 推力推方塊，方塊仍然靜止，如圖所示。方塊所受的摩擦力是多少？',
    r'A block rests on a rough incline. The component of its weight along the incline is 15 N. A student pushes the block with a force of 10 N parallel to and up the incline, and the block remains at rest, as shown. What is the friction acting on the block?',
    ('5 N，沿斜面向上', '5 N, up the incline'),
    [('5 N，沿斜面向下', '5 N, down the incline'), ('25 N，沿斜面向上', '25 N, up the incline'), ('10 N，沿斜面向下', '10 N, down the incline')], 'D',
    r'沿斜面向上取正：$10+f-15=0$，$f=5$ N，沿斜面向上。A：方向弄錯；B：把兩個力相加；C：以為摩擦力與推力大小相等、方向相反。',
    r'Taking up the incline as positive: $10+f-15=0$, so $f=5$ N up the incline. A: wrong direction; B: the two forces added; C: friction wrongly taken as equal and opposite to the push.',
    fig=slope(24, forces=[('push', '10 N', 1.0)], d=0.55)))

# MC25
m, th = 9000.0, 4
W = m * g
Q.append(mc(2,
    r'一輛 9000 kg 的貨車拉上手掣，停在一條與水平成 $4^\circ$ 的斜路上。路面施於貨車的總摩擦力是多少？' + GZ,
    r'A 9000 kg lorry with its handbrake on is parked on a road inclined at $4^\circ$ to the horizontal. What is the total friction exerted by the road on the lorry?' + GE,
    N(W * S(th)), [N(W * C(th)), N(W), '0 N'], 'A',
    r'貨車靜止，沿斜路合力為零：$f=mg\sin4^\circ=9000\times9.81\times\sin4^\circ=%s$ N。B：用了 $\cos$；C：以為摩擦力等於重量；D：以為靜止的物體不受摩擦力。' % sf(W * S(th)),
    r'The lorry is at rest, so the net force along the road is zero: $f=mg\sin4^\circ=9000\times9.81\times\sin4^\circ=%s$ N. B: $\cos$ used; C: friction taken to equal the weight; D: thinking a stationary object has no friction.' % sf(W * S(th))))

# MC26
Q.append(mc(2,
    r'一個方塊在一個與水平成 $30^\circ$ 的光滑斜面上滑下。若把斜面的傾角改為 $60^\circ$，方塊的加速度變為原來的多少倍？',
    r'A block slides down a smooth incline at $30^\circ$ to the horizontal. If the angle of the incline is changed to $60^\circ$, by what factor does the acceleration of the block change?',
    sf(S(60) / S(30)), ['2.00', sf(S(30) / S(60)), '1.00'], 'B',
    r'$a=g\sin\theta$，$\dfrac{a_{60}}{a_{30}}=\dfrac{\sin60^\circ}{\sin30^\circ}=%s$。A：以為加速度與角度成正比；C：比例倒轉（例如用了 $\cos$）；D：以為加速度不變。' % sf(S(60) / S(30)),
    r'$a=g\sin\theta$, so $\dfrac{a_{60}}{a_{30}}=\dfrac{\sin60^\circ}{\sin30^\circ}=%s$. A: acceleration wrongly taken as proportional to the angle; C: ratio inverted (e.g. $\cos$ used); D: acceleration assumed unchanged.' % sf(S(60) / S(30))))

# MC27
hgt, Ls = 1.2, 4.0
a = g * hgt / Ls
tn = hgt / Ls
Q.append(mc(2,
    r'一塊光滑斜板長 4.0 m，高端比低端高 1.2 m，如圖所示。一個方塊沿斜板滑下，它的加速度是多少？' + GZ,
    r'A smooth inclined board is 4.0 m long and its upper end is 1.2 m higher than its lower end, as shown. What is the acceleration of a block sliding down the board?' + GE,
    acc(a), [acc(g * math.sqrt(1 - tn ** 2)), acc(g * S(deg(math.atan(tn)))), acc(g * Ls / hgt)], 'C',
    r'$\sin\theta=\dfrac{1.2}{4.0}=0.3$，$a=g\sin\theta=9.81\times0.3=%s$ m s$^{-2}$。A：算了 $g\cos\theta$；B：把 1.2/4.0 當作 $\tan\theta$（4.0 m 是斜邊，不是水平距離）；D：比例倒轉。' % sf(a),
    r'$\sin\theta=\dfrac{1.2}{4.0}=0.3$, so $a=g\sin\theta=9.81\times0.3=%s$ m s$^{-2}$. A: $g\cos\theta$ calculated; B: 1.2/4.0 taken as $\tan\theta$ (4.0 m is the slope length, not the horizontal distance); D: ratio inverted.' % sf(a),
    fig=slope(deg(math.asin(0.3)), blk=False, hlab='1.2 m', llab='4.0 m', alab=r'$\theta$', L=4.2, ground_=True)))

# MC28
tn = 0.60 / 3.0
thx = deg(math.atan(tn))
a = g * S(thx)
Q.append(mc(2,
    r'一條光滑滑道每向前（水平距離）3.0 m 便升高 0.60 m。一個方塊沿滑道滑下，它的加速度是多少？' + GZ,
    r'A smooth chute rises 0.60 m for every 3.0 m of horizontal distance. What is the acceleration of a block sliding down the chute?' + GE,
    acc(a), [acc(g * tn), acc(g * C(thx)), acc(g)], 'D',
    r'$\tan\theta=\dfrac{0.60}{3.0}=0.2$，$\theta=%s^\circ$；$a=g\sin\theta=%s$ m s$^{-2}$。A：把 0.2 當作 $\sin\theta$；B：用了 $\cos$；C：以為 $a=g$。' % (sf(thx), sf(a)),
    r'$\tan\theta=\dfrac{0.60}{3.0}=0.2$, so $\theta=%s^\circ$; $a=g\sin\theta=%s$ m s$^{-2}$. A: 0.2 taken as $\sin\theta$; B: $\cos$ used; C: $a=g$ assumed.' % (sf(thx), sf(a))))

# MC29
m, th, a = 2.0, 25, 1.5
f = m * g * S(th) - m * a
Q.append(mc(2,
    r'一個 2.0 kg 的方塊由靜止開始沿一個與水平成 $25^\circ$ 的粗糙斜面滑下，加速度為 1.5 m s$^{-2}$。方塊所受的摩擦力是多少？' + GZ,
    r'A 2.0 kg block starts from rest and slides down a rough incline at $25^\circ$ to the horizontal with an acceleration of 1.5 m s$^{-2}$. What is the friction on the block?' + GE,
    N(f), [N(m * g * S(th) + m * a), N(m * g * C(th) - m * a), N(m * a)], 'A',
    r'$mg\sin25^\circ-f=ma$，$f=2.0\times9.81\sin25^\circ-2.0\times1.5=%s$ N。B：把 $ma$ 加上；C：用了 $\cos$；D：把 $ma$ 當作摩擦力。' % sf(f),
    r'$mg\sin25^\circ-f=ma$, so $f=2.0\times9.81\sin25^\circ-2.0\times1.5=%s$ N. B: $ma$ added; C: $\cos$ used; D: $ma$ taken as the friction.' % sf(f)))

# MC30
m, th = 8.0, 12
W = m * g
Q.append(mc(2,
    r'一條傾斜的輸送帶與水平成 $12^\circ$，把一個 8.0 kg 的箱子以勻速度向上運送，箱子與輸送帶之間沒有相對滑動。輸送帶施於箱子的摩擦力是多少？' + GZ,
    r'An inclined conveyor belt at $12^\circ$ to the horizontal carries an 8.0 kg box upwards at constant velocity. The box does not slip on the belt. What is the friction exerted by the belt on the box?' + GE,
    (N(W * S(th)) + '，沿輸送帶向上', N(W * S(th)) + ', up the belt'),
    [(N(W * S(th)) + '，沿輸送帶向下', N(W * S(th)) + ', down the belt'), ('0 N', '0 N'),
     (N(W * C(th)) + '，沿輸送帶向上', N(W * C(th)) + ', up the belt')], 'B',
    r'箱子勻速運動，合力為零；重量沿輸送帶的分量 $mg\sin12^\circ$ 向下，所以摩擦力 $=%s$ N，沿輸送帶向上（摩擦力正是令箱子向上運動的力）。A：以為摩擦力總與運動方向相反；C：以為勻速便沒有摩擦力；D：用了 $\cos$。' % sf(W * S(th)),
    r'The box moves at constant velocity, so the net force is zero. The weight component $mg\sin12^\circ$ acts down the belt, so friction $=%s$ N up the belt (friction is what carries the box up). A: friction wrongly assumed always opposite to the motion; C: thinking there is no friction at constant velocity; D: $\cos$ used.' % sf(W * S(th))))

# MC31
m, th = 55.0, 4
W = m * g
Q.append(mc(2,
    r'一名滑板手連滑板的總質量為 55 kg，不用腳撐地，沿一條與水平成 $4^\circ$ 的斜路以勻速滑下。他所受的總阻力是多少？' + GZ,
    r'A skateboarder of total mass 55 kg (including the skateboard) rolls down a road inclined at $4^\circ$ to the horizontal at constant speed without pushing with his foot. What is the total resistive force on him?' + GE,
    N(W * S(th)), [N(W * C(th)), '0 N', N(m * S(th))], 'C',
    r'勻速：阻力 $=mg\sin4^\circ=55\times9.81\times\sin4^\circ=%s$ N。A：用了 $\cos$；B：以為勻速時沒有阻力；D：漏了 $g$。' % sf(W * S(th)),
    r'Constant speed: resistance $=mg\sin4^\circ=55\times9.81\times\sin4^\circ=%s$ N. A: $\cos$ used; B: thinking there is no resistance at constant speed; D: $g$ omitted.' % sf(W * S(th))))

# MC32
m, th, F = 2.0, 15, 4.0
a = g * S(th) + F / m
Q.append(mc(2,
    r'一個 2.0 kg 的方塊在一個與水平成 $15^\circ$ 的光滑斜面上，受一個與斜面平行、沿斜面向下的 4.0 N 的力作用。方塊的加速度是多少？' + GZ,
    r'A 2.0 kg block on a smooth incline at $15^\circ$ to the horizontal is acted on by a force of 4.0 N parallel to and down the incline. What is the acceleration of the block?' + GE,
    acc(a), [acc(g * S(th) - F / m), acc(g * S(th)), acc(F / m)], 'D',
    r'兩個力都沿斜面向下：$a=g\sin15^\circ+\dfrac{4.0}{2.0}=%s$ m s$^{-2}$。A：把 4.0 N 當作向上；B：漏了 4.0 N；C：漏了重量分量。' % sf(a),
    r'Both forces act down the incline: $a=g\sin15^\circ+\dfrac{4.0}{2.0}=%s$ m s$^{-2}$. A: the 4.0 N force taken as up the incline; B: the 4.0 N force omitted; C: the weight component omitted.' % sf(a)))

# MC33
m, th, F, al = 6.0, 30, 20.0, 30
R = m * g * C(th) - F * S(al)
Q.append(mc(2,
    r'一個 20 N 的力以與斜面成 $30^\circ$ 的方向拉一個 6.0 kg 的方塊，斜面與水平成 $30^\circ$，如圖所示。斜面施於方塊的法向反作用力是多少？' + GZ,
    r'A force of 20 N at $30^\circ$ to an incline pulls a 6.0 kg block. The incline makes $30^\circ$ with the horizontal, as shown. What is the normal reaction exerted by the incline on the block?' + GE,
    N(R), [N(m * g * C(th) + F * S(al)), N(m * g * C(th)), N(m * g - F * S(al))], 'A',
    r'垂直於斜面沒有加速度：$R+20\sin30^\circ=mg\cos30^\circ$，$R=6.0\times9.81\cos30^\circ-10=%s$ N。B：$F$ 的分量方向弄錯；C：漏了 $F$ 的分量；D：用了整個重量。' % sf(R),
    r'No acceleration perpendicular to the incline: $R+20\sin30^\circ=mg\cos30^\circ$, so $R=6.0\times9.81\cos30^\circ-10=%s$ N. B: component of $F$ in the wrong direction; C: component of $F$ omitted; D: the whole weight used.' % sf(R),
    fig=slope(30, blab='6.0 kg', forces=[(('ang', 30), '20 N', 1.2)], d=0.4, L=4.0)))

# MC34
Q.append(mc(2,
    r'一個方塊放在光滑斜面上，斜面與水平的角 $\theta$ 由 $0^\circ$ 增至 $90^\circ$。以下哪一幅線圖最能表示斜面施於方塊的法向反作用力 $R$ 隨 $\theta$ 的變化？',
    r'A block is placed on a smooth incline. The angle $\theta$ between the incline and the horizontal increases from $0^\circ$ to $90^\circ$. Which graph best shows how the normal reaction $R$ exerted by the incline on the block varies with $\theta$?',
    'B', ['A', 'C', 'D'], 'B',
    r'$R=mg\cos\theta$：$\theta=0^\circ$ 時 $R=mg$，$\theta=90^\circ$ 時 $R=0$，並按餘弦曲線變化（起初下降得慢，後來快）。A 是直線，不是餘弦；C 是 $mg\sin\theta$ 的形狀；D 表示 $R$ 不變。',
    r'$R=mg\cos\theta$: $R=mg$ at $\theta=0^\circ$ and $R=0$ at $\theta=90^\circ$, following a cosine curve (decreasing slowly at first, then faster). A is a straight line, not a cosine; C has the shape of $mg\sin\theta$; D shows $R$ constant.',
    fig=opt4([rpanel('lin'), rpanel('cos'), rpanel('sin'), rpanel('const')], sep=3.5, top=1.85, lx=-0.6)))

# MC35
s_, t = 0.90, 1.2
a = 2 * s_ / t ** 2
th1 = deg(math.asin(a / g))
Q.append(mc(2,
    r'一輛小車在一條摩擦力可略去不計的傾斜跑道上由靜止釋放，1.2 s 內沿跑道移動了 0.90 m。跑道與水平所成的角是多少？' + GZ,
    r'A trolley is released from rest on an inclined runway with negligible friction. It travels 0.90 m along the runway in 1.2 s. What is the angle between the runway and the horizontal?' + GE,
    dg(th1), [dg(deg(math.asin(s_ / t ** 2 / g))), dg(deg(math.acos(a / g))), dg(deg(math.asin(s_ / t / g)))], 'C',
    r'$s=\frac12at^2$，$a=\dfrac{2\times0.90}{1.2^2}=%s$ m s$^{-2}$；$\sin\theta=\dfrac{a}{g}$，$\theta=%s^\circ$。A：漏了 2（$a=s/t^2$）；B：用了 $\cos^{-1}$；D：誤用 $a=s/t$。' % (sf(a), sf(th1)),
    r'$s=\frac12at^2$ gives $a=\dfrac{2\times0.90}{1.2^2}=%s$ m s$^{-2}$; $\sin\theta=\dfrac{a}{g}$, so $\theta=%s^\circ$. A: the 2 omitted ($a=s/t^2$); B: $\cos^{-1}$ used; D: $a=s/t$ wrongly used.' % (sf(a), sf(th1))))

# MC36
m, th, f = 50.0, 15, 90.0
F = m * g * S(th) + f
Q.append(mc(2,
    r'一名工人用一個與斜台平行的力，把一個 50 kg 的木箱沿一個與水平成 $15^\circ$ 的粗糙斜台以勻速度推上。木箱受到 90 N 的摩擦力。推力是多少？' + GZ,
    r'A worker pushes a 50 kg crate up a rough ramp at $15^\circ$ to the horizontal at constant velocity with a force parallel to the ramp. The friction on the crate is 90 N. What is the pushing force?' + GE,
    N(F), [N(m * g * S(th) - f), N(m * g * C(th) + f), '90 N'], 'D',
    r'勻速，合力為零：$F=mg\sin15^\circ+f=50\times9.81\sin15^\circ+90=%s$ N。A：摩擦力方向弄錯；B：用了 $\cos$；C：漏了重量分量。' % sf(F),
    r'Constant velocity, so the net force is zero: $F=mg\sin15^\circ+f=50\times9.81\sin15^\circ+90=%s$ N. A: friction in the wrong direction; B: $\cos$ used; C: the weight component omitted.' % sf(F)))

# MC37
m, th, fmax = 2.0, 30, 12.0
Wc = m * g * S(th)
Q.append(mc(2,
    r'一個 2.0 kg 的方塊放在一個與水平成 $30^\circ$ 的粗糙斜面上。方塊與斜面之間的最大摩擦力為 12 N。把方塊由靜止放手後，以下哪一項正確？' + GZ,
    r'A 2.0 kg block is placed on a rough incline at $30^\circ$ to the horizontal. The maximum friction between the block and the incline is 12 N. Which of the following is correct after the block is released from rest?' + GE,
    ('方塊保持靜止，摩擦力為 ' + N(Wc), 'The block stays at rest and the friction is ' + N(Wc) + '.'),
    [('方塊保持靜止，摩擦力為 12 N', 'The block stays at rest and the friction is 12 N.'),
     ('方塊沿斜面滑下，因為重量沿斜面的分量不為零', 'The block slides down because the weight component along the incline is not zero.'),
     ('方塊保持靜止，摩擦力為 ' + N(m * g * C(th)), 'The block stays at rest and the friction is ' + N(m * g * C(th)) + '.')], 'A',
    r'重量沿斜面分量 $=2.0\times9.81\sin30^\circ=%s$ N，小於最大摩擦力 12 N，方塊保持靜止，靜摩擦力只需等於 %s N。B：靜摩擦力不一定等於最大值；C：忽略了摩擦力；D：用了 $\cos$。' % (sf(Wc), sf(Wc)),
    r'The weight component along the incline $=2.0\times9.81\sin30^\circ=%s$ N, which is less than the maximum friction of 12 N, so the block stays at rest and the static friction need only be %s N. B: static friction is not necessarily at its maximum; C: friction ignored; D: $\cos$ used.' % (sf(Wc), sf(Wc))))

# MC38
m, th, F = 0.50, 10, 3.0
a = (F - m * g * S(th)) / m
Q.append(mc(2,
    r'一部 0.50 kg 的玩具車在一條與水平成 $10^\circ$ 的斜板上向上行駛，摩打產生一個沿斜板向上的 3.0 N 推動力。摩擦力及空氣阻力可略去不計。玩具車的加速度是多少？' + GZ,
    r'A 0.50 kg toy car moves up a board inclined at $10^\circ$ to the horizontal. Its motor provides a driving force of 3.0 N up the board. Friction and air resistance are negligible. What is the acceleration of the toy car?' + GE,
    acc(a), [acc(F / m), acc((F + m * g * S(th)) / m), acc(g * S(th))], 'B',
    r'$F-mg\sin10^\circ=ma$，$a=\dfrac{3.0-0.50\times9.81\sin10^\circ}{0.50}=%s$ m s$^{-2}$。A：漏了重量分量；C：重量分量方向弄錯；D：只計了重量分量。' % sf(a),
    r'$F-mg\sin10^\circ=ma$, so $a=\dfrac{3.0-0.50\times9.81\sin10^\circ}{0.50}=%s$ m s$^{-2}$. A: weight component omitted; C: weight component in the wrong direction; D: only the weight component considered.' % sf(a)))

# MC39
m, th, r_ = 900.0, 8, 300.0
Tn_ = m * g * S(th) - r_
Q.append(mc(2,
    r'在船廠內，一艘放在拖架上的小艇以一條與滑道平行的鋼纜沿一條與水平成 $8^\circ$ 的下水滑道以勻速度放下。小艇和拖架的總質量為 900 kg，所受的總阻力為 300 N。鋼纜的張力是多少？' + GZ,
    r'In a boatyard, a small boat on a trailer is lowered down a slipway at $8^\circ$ to the horizontal at constant velocity by a steel cable parallel to the slipway. The total mass of the boat and trailer is 900 kg and the total resistive force is 300 N. What is the tension in the cable?' + GE,
    N(Tn_), [N(m * g * S(th) + r_), N(m * g * S(th)), N(m * g * C(th) - r_)], 'C',
    r'向下運動時阻力沿滑道向上；勻速：$T+300=mg\sin8^\circ$，$T=900\times9.81\sin8^\circ-300=%s$ N。A：阻力方向弄錯；B：漏了阻力；D：用了 $\cos$。' % sf(Tn_),
    r'Moving down, the resistance acts up the slipway. Constant velocity: $T+300=mg\sin8^\circ$, so $T=900\times9.81\sin8^\circ-300=%s$ N. A: resistance in the wrong direction; B: resistance omitted; D: $\cos$ used.' % sf(Tn_)))

# MC40
m, Wc, f = 2.0, 8.0, 6.0
Q.append(mc(2,
    r'一個 2.0 kg 的方塊沿粗糙斜面向上滑，到達最高點時瞬時靜止。方塊重量沿斜面的分量為 8.0 N，方塊與斜面之間的最大摩擦力為 6.0 N，滑動時的摩擦力亦為 6.0 N。方塊在最高點之後會怎樣？',
    r'A 2.0 kg block slides up a rough incline and comes to rest momentarily at its highest point. The component of its weight along the incline is 8.0 N. The maximum friction between the block and the incline is 6.0 N, and the friction while sliding is also 6.0 N. What happens to the block after the highest point?',
    ('以 1.0 m s$^{-2}$ 的加速度沿斜面滑下', 'It slides down with an acceleration of 1.0 m s$^{-2}$.'),
    [('以 7.0 m s$^{-2}$ 的加速度沿斜面滑下', 'It slides down with an acceleration of 7.0 m s$^{-2}$.'),
     ('保持靜止', 'It stays at rest.'),
     ('以 4.0 m s$^{-2}$ 的加速度沿斜面滑下', 'It slides down with an acceleration of 4.0 m s$^{-2}$.')], 'D',
    r'8.0 N 大於最大摩擦力 6.0 N，方塊會滑下；滑下時摩擦力沿斜面向上：$a=\dfrac{8.0-6.0}{2.0}=1.0$ m s$^{-2}$。A：用了向上滑時的情況（兩力相加）；B：以為速度為零便會停留；C：漏了摩擦力。',
    r'8.0 N exceeds the maximum friction of 6.0 N, so the block slides down. Sliding down, friction acts up the incline: $a=\dfrac{8.0-6.0}{2.0}=1.0$ m s$^{-2}$. A: the forces added as when sliding up; B: thinking zero velocity means it stays; C: friction omitted.'))

# ---------- 難（10） ----------
# MC41
th = 20
Q.append(mc(3,
    r'一個方塊在一個與水平成 $20^\circ$ 的粗糙斜面上，輕推一下後以勻速度滑下。若把方塊推一下，使它沿同一斜面向上滑，方塊向上滑時的減速度是多少？（假設滑動時摩擦力的大小不變）' + GZ,
    r'A block on a rough incline at $20^\circ$ to the horizontal slides down at constant velocity after a gentle push. If the block is instead pushed so that it slides up the same incline, what is its deceleration while sliding up? (Assume the magnitude of the friction while sliding is unchanged.)' + GE,
    acc(2 * g * S(th)), [acc(g * S(th)), '0 m s$^{-2}$', acc(g)], 'A',
    r'勻速滑下：$f=mg\sin20^\circ$。向上滑時 $f$ 和重量分量都沿斜面向下：$a=\dfrac{mg\sin20^\circ+f}{m}=2g\sin20^\circ=%s$ m s$^{-2}$。B：漏了摩擦力；C：以為向上滑也是勻速；D：以為 $a=g$。' % sf(2 * g * S(th)),
    r'Sliding down at constant velocity gives $f=mg\sin20^\circ$. Sliding up, both $f$ and the weight component act down the incline: $a=\dfrac{mg\sin20^\circ+f}{m}=2g\sin20^\circ=%s$ m s$^{-2}$. B: friction omitted; C: thinking it also moves up at constant velocity; D: $a=g$ assumed.' % sf(2 * g * S(th))))

# MC42
p_ok = vt_panel([(0, 0.7), (0.9, 0), (2.4, -0.45)])
p_smooth = vt_panel([(0, 0.7), (1.2, 0), (2.4, -0.7)])
p_stop = vt_panel([(0, 0.7), (0.9, 0), (2.4, 0)])
p_rev = vt_panel([(0, 0.7), (1.5, 0), (2.1, -0.45)])
Q.append(mc(3,
    r'一個方塊以某初速沿粗糙斜面向上滑，到達最高點後沿斜面滑回原處。滑動時摩擦力的大小不變。取沿斜面向上為正，以下哪一幅速度–時間線圖最能表示方塊的運動？',
    r'A block is projected up a rough incline. After reaching its highest point it slides back down to its starting point. The magnitude of the friction while sliding is constant. Taking up the incline as positive, which velocity–time graph best represents the motion of the block?',
    'B', ['A', 'C', 'D'], 'B',
    r'向上時重量分量與摩擦力同向，減速度 $g\sin\theta+f/m$ 較大（線較陡）；向下時兩者反向，加速度 $g\sin\theta-f/m$ 較小（線較平），而且回到原處時速率小於初速。A 是光滑斜面的情況；C 表示在最高點停下；D 的斜率大小倒轉了。',
    r'Going up, the weight component and friction act in the same direction, so the deceleration $g\sin\theta+f/m$ is larger (steeper line). Coming down they act in opposite directions, so the acceleration $g\sin\theta-f/m$ is smaller (gentler line), and the speed on returning is less than the initial speed. A is for a smooth incline; C shows the block stopping at the top; D has the gradients the wrong way round.',
    fig=opt4([p_smooth, p_ok, p_stop, p_rev], sep=3.5, top=1.85, lx=-0.6)))

# MC43
Q.append(mc(3,
    r'兩個光滑斜面 X 和 Y 的高度相同，X 與水平成 $30^\circ$，Y 與水平成 $60^\circ$。兩個相同的方塊分別在 X 和 Y 的頂端由靜止釋放，沿斜面滑到底部。以下哪些陳述是正確的？\par (1) 兩個方塊到達底部時的速率相同。\par (2) X 上的方塊需時較長。\par (3) X 上的方塊加速度較大。',
    r'Two smooth inclines X and Y have the same height. X makes $30^\circ$ and Y makes $60^\circ$ with the horizontal. Two identical blocks are released from rest at the tops of X and Y and slide to the bottom. Which of the following statements are correct?\par (1) The two blocks reach the bottom with the same speed.\par (2) The block on X takes a longer time.\par (3) The block on X has a greater acceleration.',
    st('12'), [st('1'), st('2'), st('23')], 'C',
    r'高度 $h$，斜面長 $s=h/\sin\theta$，$a=g\sin\theta$。$v^2=2as=2gh$，與角度無關，(1) 正確。$t=\sqrt{2s/a}=\dfrac{1}{\sin\theta}\sqrt{2h/g}$，角度小則時間長，(2) 正確。$a=g\sin\theta$，X 的加速度較小，(3) 錯。',
    r'For height $h$, the slope length is $s=h/\sin\theta$ and $a=g\sin\theta$. $v^2=2as=2gh$, independent of the angle, so (1) is correct. $t=\sqrt{2s/a}=\dfrac{1}{\sin\theta}\sqrt{2h/g}$, so the smaller angle takes longer: (2) is correct. $a=g\sin\theta$ is smaller on X, so (3) is wrong.'))

# MC44
m, th, u, Rg = 12000.0, 6, 25.0, 48000.0
a = g * S(th) + Rg / m
s_ = u ** 2 / (2 * a)
Q.append(mc(3,
    r'一輛 12000 kg 的貨車煞車失靈，以 25 m s$^{-1}$ 駛入一條與水平成 $6^\circ$ 的上斜避險車道。車道上的碎石對貨車施加 48000 N 的恆定阻力（與運動方向相反）。貨車沿車道駛上多遠才停下？' + GZ,
    r'A 12000 kg lorry with failed brakes enters an uphill escape lane inclined at $6^\circ$ to the horizontal at 25 m s$^{-1}$. The gravel exerts a constant resistive force of 48000 N on the lorry, opposite to its motion. How far up the lane does the lorry travel before it stops?' + GE,
    mtr(s_), [mtr(u ** 2 / (2 * (Rg / m - g * S(th)))), mtr(u ** 2 / (2 * Rg / m)), mtr(u ** 2 / a)], 'D',
    r'阻力和重量分量都沿車道向下：$a=g\sin6^\circ+\dfrac{48000}{12000}=%s$ m s$^{-2}$；$s=\dfrac{u^2}{2a}=\dfrac{25^2}{2\times%s}=%s$ m。A：重量分量方向弄錯；B：漏了重量分量；C：漏了 2。' % (sf(a), sf(a), sf(s_)),
    r'The resistance and the weight component both act down the lane: $a=g\sin6^\circ+\dfrac{48000}{12000}=%s$ m s$^{-2}$; $s=\dfrac{u^2}{2a}=\dfrac{25^2}{2\times%s}=%s$ m. A: weight component in the wrong direction; B: weight component omitted; C: the 2 omitted.' % (sf(a), sf(a), sf(s_))))

# MC45
m, th, u, f = 1.0, 20, 4.0, 1.5
a1 = g * S(th) + f / m
a2 = g * S(th) - f / m
v2 = u * math.sqrt(a2 / a1)
Q.append(mc(3,
    r'一個 1.0 kg 的方塊以 4.0 m s$^{-1}$ 的初速沿一個與水平成 $20^\circ$ 的粗糙斜面向上滑，然後滑回出發點。滑動時摩擦力恆為 1.5 N。方塊回到出發點時的速率是多少？' + GZ,
    r'A 1.0 kg block is projected up a rough incline at $20^\circ$ to the horizontal with an initial speed of 4.0 m s$^{-1}$. It then slides back to its starting point. The friction while sliding is always 1.5 N. What is the speed of the block when it returns to the starting point?' + GE,
    vel(v2), ['4.00 m s$^{-1}$', vel(u * a2 / a1), vel(u * math.sqrt(g * S(th) / a1))], 'A',
    r'向上：$a_1=g\sin20^\circ+1.5=%s$ m s$^{-2}$，$s=\dfrac{u^2}{2a_1}=%s$ m；向下：$a_2=g\sin20^\circ-1.5=%s$ m s$^{-2}$，$v=\sqrt{2a_2s}=%s$ m s$^{-1}$。B：當作光滑斜面；C：用了 $u\,a_2/a_1$（漏了開方）；D：下滑時漏了摩擦力。' % (sf(a1), sf(u ** 2 / (2 * a1)), sf(a2), sf(v2)),
    r'Up: $a_1=g\sin20^\circ+1.5=%s$ m s$^{-2}$, $s=\dfrac{u^2}{2a_1}=%s$ m; down: $a_2=g\sin20^\circ-1.5=%s$ m s$^{-2}$, $v=\sqrt{2a_2s}=%s$ m s$^{-1}$. B: treated as smooth; C: $u\,a_2/a_1$ used (square root missed); D: friction omitted on the way down.' % (sf(a1), sf(u ** 2 / (2 * a1)), sf(a2), sf(v2))))

# MC46
m, th, F = 2.0, 25, 20.0
a = (F * C(th) - m * g * S(th)) / m
Q.append(mc(3,
    r'一個 20 N 的水平力把一個 2.0 kg 的方塊沿一個與水平成 $25^\circ$ 的光滑斜面推上，如圖所示。方塊的加速度是多少？' + GZ,
    r'A horizontal force of 20 N pushes a 2.0 kg block up a smooth incline at $25^\circ$ to the horizontal, as shown. What is the acceleration of the block?' + GE,
    acc(a), [acc((F - m * g * S(th)) / m), acc(F * C(th) / m), acc((F * C(th) - m * g * C(th)) / m)], 'B',
    r'只有 $F$ 沿斜面的分量 $F\cos25^\circ$ 推方塊向上：$a=\dfrac{20\cos25^\circ-2.0\times9.81\sin25^\circ}{2.0}=%s$ m s$^{-2}$。A：沒有分解 $F$；C：漏了重量分量；D：重量分量用了 $\cos$。' % sf(a),
    r'Only the component of $F$ along the incline, $F\cos25^\circ$, pushes the block up: $a=\dfrac{20\cos25^\circ-2.0\times9.81\sin25^\circ}{2.0}=%s$ m s$^{-2}$. A: $F$ not resolved; C: weight component omitted; D: $\cos$ used for the weight component.' % sf(a),
    fig=slope(25, blab='2.0 kg', forces=[('H', '20 N', 1.2)], d=0.5, L=3.8, vel='up', vpos=0.4)))

# MC47
r_ = math.sqrt(S(20) / S(40))
Q.append(mc(3,
    r'一個方塊在一個長度固定的光滑斜面頂端由靜止釋放。斜面與水平成 $20^\circ$ 時，方塊滑到底部需時 $t$。若把傾角改為 $40^\circ$（斜面長度不變），所需時間是多少？',
    r'A block is released from rest at the top of a smooth incline of fixed length. When the incline makes $20^\circ$ with the horizontal, the block takes time $t$ to reach the bottom. If the angle is changed to $40^\circ$ (same length), what is the time taken?',
    sf(r_) + r'$\,t$', [sf(S(20) / S(40)) + r'$\,t$', r'$0.500\,t$', sf(math.sqrt(0.5)) + r'$\,t$'], 'C',
    r'$s=\frac12g\sin\theta\,t^2$，長度相同時 $t\propto\dfrac{1}{\sqrt{\sin\theta}}$：$\dfrac{t_{40}}{t}=\sqrt{\dfrac{\sin20^\circ}{\sin40^\circ}}=%s$。A：漏了開方；B：以為角度加倍時間減半；D：以為加速度與角度成正比。' % sf(r_),
    r'$s=\frac12g\sin\theta\,t^2$, so for the same length $t\propto\dfrac{1}{\sqrt{\sin\theta}}$: $\dfrac{t_{40}}{t}=\sqrt{\dfrac{\sin20^\circ}{\sin40^\circ}}=%s$. A: square root missed; B: thinking doubling the angle halves the time; D: acceleration wrongly taken as proportional to the angle.' % sf(r_)))

# MC48
m, F1, F2 = 1200.0, 3000.0, 1000.0
sth = (F1 + F2) / (2 * m * g)
thc = deg(math.asin(sth))
Q.append(mc(3,
    r'一輛 1200 kg 的汽車沿一條斜路以勻速駛上時，推動力為 3000 N（沿斜路向上）；以同一速率沿同一斜路勻速駛下時，需要 1000 N 的煞車力（沿斜路向上）。兩種情況下空氣阻力等阻力的大小相同。斜路與水平所成的角是多少？' + GZ,
    r'A 1200 kg car moves up a sloping road at constant speed with a driving force of 3000 N (up the slope). When moving down the same slope at the same constant speed, a braking force of 1000 N (up the slope) is needed. The resistive force (air resistance etc.) has the same magnitude in both cases. What is the angle between the road and the horizontal?' + GE,
    dg(thc), [dg(deg(math.asin(F1 / (m * g)))), dg(deg(math.asin((F1 + F2) / (m * g)))), dg(deg(math.asin(F2 / (m * g))))], 'D',
    r'設阻力為 $r$。向上：$3000=mg\sin\theta+r$；向下（阻力沿斜路向上）：$1000+r=mg\sin\theta$。相加：$mg\sin\theta=\dfrac{3000+1000}{2}=2000$ N，$\theta=\sin^{-1}\dfrac{2000}{1200\times9.81}=%s^\circ$（$r=1000$ N）。A：漏了阻力；B：相加後忘了除以 2；C：以為煞車力等於重量分量。' % sf(thc),
    r'Let the resistance be $r$. Up: $3000=mg\sin\theta+r$; down (resistance up the slope): $1000+r=mg\sin\theta$. Adding: $mg\sin\theta=\dfrac{3000+1000}{2}=2000$ N, so $\theta=\sin^{-1}\dfrac{2000}{1200\times9.81}=%s^\circ$ (and $r=1000$ N). A: resistance omitted; B: forgot to divide by 2 after adding; C: braking force taken as the weight component.' % sf(thc)))

# MC49
Q.append(mc(3,
    r'一個方塊靜止在粗糙斜面上。一個與斜面平行、沿斜面向上的力 $F$ 由零開始慢慢增大，直至方塊剛要向上滑動。在這過程中，以下哪些陳述是正確的？\par (1) 摩擦力的大小先減少，後增加。\par (2) 摩擦力的方向由沿斜面向上變為沿斜面向下。\par (3) 斜面施於方塊的法向反作用力保持不變。',
    r'A block rests on a rough incline. A force $F$ parallel to and up the incline is gradually increased from zero until the block is just about to slide up. During this process, which of the following statements are correct?\par (1) The magnitude of the friction first decreases and then increases.\par (2) The direction of the friction changes from up the incline to down the incline.\par (3) The normal reaction exerted by the incline on the block remains unchanged.',
    st('123'), [st('12'), st('3'), st('23')], 'A',
    r'起初 $f=mg\sin\theta-F$ 沿斜面向上，隨 $F$ 增大而減少；$F=mg\sin\theta$ 時 $f=0$；之後 $f=F-mg\sin\theta$ 沿斜面向下並增大，(1)、(2) 正確。$F$ 平行於斜面，沒有垂直分量，$R=mg\cos\theta$ 不變，(3) 正確。',
    r'At first $f=mg\sin\theta-F$ acts up the incline and decreases as $F$ increases; when $F=mg\sin\theta$, $f=0$; after that $f=F-mg\sin\theta$ acts down the incline and increases. So (1) and (2) are correct. $F$ is parallel to the incline and has no perpendicular component, so $R=mg\cos\theta$ is unchanged: (3) is correct.'))

# MC50
m, th, fmax = 4.0, 35, 9.0
Wc = m * g * S(th)
Q.append(mc(3,
    r'一個 4.0 kg 的方塊放在一個與水平成 $35^\circ$ 的粗糙斜面上，方塊與斜面之間的最大摩擦力為 9.0 N。要用一個與斜面平行、沿斜面向上的力 $F$ 令方塊保持靜止，$F$ 的最小值是多少？' + GZ,
    r'A 4.0 kg block is placed on a rough incline at $35^\circ$ to the horizontal. The maximum friction between the block and the incline is 9.0 N. A force $F$ parallel to and up the incline is used to keep the block at rest. What is the minimum value of $F$?' + GE,
    N(Wc - fmax), [N(Wc + fmax), N(Wc), '9.0 N'], 'B',
    r'$F$ 最小時方塊剛要滑下，最大摩擦力沿斜面向上：$F+9.0=mg\sin35^\circ$，$F=4.0\times9.81\sin35^\circ-9.0=%s$ N。A 是 $F$ 的最大值（剛要向上滑）；C：漏了摩擦力；D：把最大摩擦力當作答案。' % sf(Wc - fmax),
    r'At the minimum $F$ the block is just about to slide down, with maximum friction acting up the incline: $F+9.0=mg\sin35^\circ$, so $F=4.0\times9.81\sin35^\circ-9.0=%s$ N. A is the maximum value of $F$ (about to slide up); C: friction omitted; D: the maximum friction taken as the answer.' % sf(Wc - fmax),
    fig=slope(35, blab='4.0 kg', forces=[('pull', '$F$', 1.0)], d=0.45, L=3.6)))


def table(rows, hw=2.6, cw=1.3, rh=0.62):
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    Ht = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -Ht)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def vtg(pts, tr, vr, tt, vt, sx=1.6, sy=0.42, tl=r'$t$ / s', vl=r'$v$ / m s$^{-1}$', grid_=True, step=0.5):
    """v-t 線圖（可有負值）。tr=(0,tmax)，vr=(vmin,vmax)；sx、sy 每單位的長度（cm）。"""
    X = lambda t: t * sx
    Y = lambda v: v * sy
    s = PIC
    if grid_:
        # 正方形格：每格 0.5 cm（只畫在數據範圍內）
        s += r'\draw[gray!40,thin] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (Y(vr[0]), step, X(tr[1]), Y(vr[1]))
    s += r'\draw[->] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (X(tr[1]) + 0.4, tl)
    s += r'\draw[->] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (Y(vr[0]) - 0.1, Y(vr[1]) + 0.4, vl)
    for t in tt:
        s += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,inner sep=1pt,font=\footnotesize] {%s};' % (X(t), X(t), ('%g' % t))
    for v in vt:
        s += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,inner sep=1pt,font=\footnotesize] {%s};' % (Y(v), Y(v), ('%g' % v).replace('-', '$-$'))
    s += r'\node[below left,inner sep=1pt,font=\footnotesize] at (0,0) {0};'
    s += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(t), Y(v)) for t, v in pts) + ';'
    return s + END


# =====================================================================
# SQ（30）
# =====================================================================
# ---------- 易（9） ----------
# SQ1
m, th = 15.0, 20
W = m * g
Q.append(sq(1,
    r'在機場，一個 15 kg 的行李箱靜止在一條與水平成 $20^\circ$ 的粗糙斜道上，如圖所示。' + GZ,
    r'At an airport, a 15 kg suitcase rests on a rough ramp inclined at $20^\circ$ to the horizontal, as shown.' + GE,
    [P(2, 3, r'在圖上繪畫並標示作用在行李箱上的所有力。', r'Draw and label all the forces acting on the suitcase in the diagram.',
       r'重量 $W$ 豎直向下 (1)；法向反作用力 $R$ 垂直於斜道向外及摩擦力 $f$ 沿斜道向上 (1)', r'Weight $W$ vertically downwards (1); normal reaction $R$ perpendicular to the ramp and friction $f$ up the ramp (1)', '1+1'),
     P(2, 2, r'求行李箱所受的摩擦力。', r'Find the friction acting on the suitcase.',
       r'$f=mg\sin20^\circ$ (1M) $=15\times9.81\times\sin20^\circ=%s$ N (1A)' % sf(W * S(th)), r'$f=mg\sin20^\circ$ (1M) $=15\times9.81\times\sin20^\circ=%s$ N (1A)' % sf(W * S(th)), '1M+1A'),
     P(2, 2, r'求斜道施於行李箱的法向反作用力。', r'Find the normal reaction exerted by the ramp on the suitcase.',
       r'$R=mg\cos20^\circ$ (1M) $=%s$ N (1A)' % sf(W * C(th)), r'$R=mg\cos20^\circ$ (1M) $=%s$ N (1A)' % sf(W * C(th)), '1M+1A')],
    fig=slope(20, blab='15 kg', d=0.5)))

# SQ2
th, t = 10, 4.0
a = g * S(th)
Q.append(sq(1,
    r'一架雪橇由靜止開始沿一個與水平成 $10^\circ$ 的結冰斜坡滑下，如圖所示。摩擦力及空氣阻力可略去不計。' + GZ,
    r'A sledge starts from rest and slides down an icy slope inclined at $10^\circ$ to the horizontal, as shown. Friction and air resistance are negligible.' + GE,
    [P(2, 2, r'求雪橇的加速度。', r'Find the acceleration of the sledge.',
       r'$a=g\sin10^\circ$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=g\sin10^\circ$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(1, 2, r'求雪橇在 4.0 s 後的速率。', r'Find the speed of the sledge after 4.0 s.',
       r'$v=at=%s\times4.0=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(a * t)), r'$v=at=%s\times4.0=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(a * t)), '1A'),
     P(2, 2, r'求雪橇在首 4.0 s 內沿斜坡滑行的距離。', r'Find the distance travelled by the sledge along the slope in the first 4.0 s.',
       r'$s=\frac12at^2$ (1M) $=\frac12\times%s\times4.0^2=%s$ m (1A)' % (sf(a), sf(0.5 * a * t * t)), r'$s=\frac12at^2$ (1M) $=\frac12\times%s\times4.0^2=%s$ m (1A)' % (sf(a), sf(0.5 * a * t * t)), '1M+1A')],
    fig_zh=slope(10, blab='雪橇', d=0.35, L=5.0, vel='down', vpos=-0.2),
    fig_en=slope(10, blab='sledge', d=0.35, L=5.0, vel='down', vpos=-0.2)))

# SQ3
m, th = 1.8, 12
W = m * g
Q.append(sq(1,
    r'一部 1.8 kg 的手提電腦放在一個與水平成 $12^\circ$ 的電腦架上，靜止不動。電腦架表面有防滑膠墊。' + GZ,
    r'A 1.8 kg laptop rests on a laptop stand inclined at $12^\circ$ to the horizontal. The surface of the stand has a non-slip rubber pad.' + GE,
    [P(2, 2, r'求電腦重量沿電腦架表面的分量。', r'Find the component of the weight of the laptop along the surface of the stand.',
       r'$mg\sin12^\circ$ (1M) $=1.8\times9.81\times\sin12^\circ=%s$ N (1A)' % sf(W * S(th)), r'$mg\sin12^\circ$ (1M) $=1.8\times9.81\times\sin12^\circ=%s$ N (1A)' % sf(W * S(th)), '1M+1A'),
     P(1, 2, r'解釋為何電腦不會沿電腦架滑下。', r'Explain why the laptop does not slide down the stand.',
       r'膠墊施於電腦一個沿表面向上的摩擦力，大小等於 %s N，與重量的分量抵消，合力為零 (1)' % sf(W * S(th)), r'The pad exerts a friction on the laptop up the surface, equal to %s N, which balances the weight component, so the net force is zero (1)' % sf(W * S(th)), '1'),
     P(2, 2, r'若膠墊被移走，電腦架表面變得光滑。描述電腦的運動，並求它的加速度。', r'If the pad is removed, the surface of the stand becomes smooth. Describe the motion of the laptop and find its acceleration.',
       r'電腦沿表面向下作勻加速運動 (1)；$a=g\sin12^\circ=%s$ m s$^{-2}$ (1A)' % sf(g * S(th)), r'The laptop slides down the surface with uniform acceleration (1); $a=g\sin12^\circ=%s$ m s$^{-2}$ (1A)' % sf(g * S(th)), '1+1A')]))

# SQ4
m, th = 0.40, 15
W = m * g
Q.append(sq(1,
    r'一條與斜面平行的繩把一部 0.40 kg 的玩具車沿一個與水平成 $15^\circ$ 的光滑斜面以勻速拉上，如圖所示。' + GZ,
    r'A string parallel to an incline pulls a 0.40 kg toy car up a smooth incline at $15^\circ$ to the horizontal at constant speed, as shown.' + GE,
    [P(2, 2, r'求繩的張力 $T$。', r'Find the tension $T$ in the string.',
       r'勻速，合力為零：$T=mg\sin15^\circ$ (1M) $=%s$ N (1A)' % sf(W * S(th)), r'Constant speed, so the net force is zero: $T=mg\sin15^\circ$ (1M) $=%s$ N (1A)' % sf(W * S(th)), '1M+1A'),
     P(1, 2, r'求斜面施於玩具車的法向反作用力。', r'Find the normal reaction exerted by the incline on the toy car.',
       r'$R=mg\cos15^\circ=%s$ N (1A)' % sf(W * C(th)), r'$R=mg\cos15^\circ=%s$ N (1A)' % sf(W * C(th)), '1A'),
     P(2, 3, r'玩具車向上運動時，繩突然斷了。描述玩具車隨後的運動。', r'While the toy car is moving up, the string suddenly breaks. Describe the subsequent motion of the toy car.',
       r'玩具車繼續沿斜面向上運動，但以 $g\sin15^\circ$ 減速，直至瞬時靜止 (1)；然後以相同大小的加速度沿斜面向下加速滑下 (1)', r'The car continues to move up the incline but decelerates at $g\sin15^\circ$ until it stops momentarily (1); it then accelerates down the incline with an acceleration of the same magnitude (1)', '1+1')],
    fig=slope(15, rope='$T$', d=0.4, L=4.6, vel='up', vpos=-0.25)))

# SQ5
hgt, Ls, m, r_ = 0.50, 6.0, 90.0, 20.0
sth = hgt / Ls
thx = deg(math.asin(sth))
F = m * g * sth + r_
Q.append(sq(1,
    r'一條輪椅斜道長 6.0 m，高端比低端高 0.50 m，如圖所示（圖不按比例）。' + GZ,
    r'A wheelchair ramp is 6.0 m long and its upper end is 0.50 m higher than its lower end, as shown (not to scale).' + GE,
    [P(2, 2, r'求斜道與水平所成的角 $\theta$。', r'Find the angle $\theta$ between the ramp and the horizontal.',
       r'$\sin\theta=\dfrac{0.50}{6.0}$ (1M)，$\theta=%s^\circ$ (1A)' % sf(thx), r'$\sin\theta=\dfrac{0.50}{6.0}$ (1M), $\theta=%s^\circ$ (1A)' % sf(thx), '1M+1A'),
     P(2, 3, r'一名照顧者以一個與斜道平行的力，把輪椅連使用者（總質量 90 kg）沿斜道以勻速推上。輪椅所受的總阻力為 20 N。求推力。', r'A carer pushes a wheelchair with its user (total mass 90 kg) up the ramp at constant speed with a force parallel to the ramp. The total resistive force on the wheelchair is 20 N. Find the pushing force.',
       r'$F=mg\sin\theta+20$ (1M) $=90\times9.81\times\dfrac{0.50}{6.0}+20=%s$ N (1A)' % sf(F), r'$F=mg\sin\theta+20$ (1M) $=90\times9.81\times\dfrac{0.50}{6.0}+20=%s$ N (1A)' % sf(F), '1M+1A')],
    fig=slope(16, blk=False, hlab='0.50 m', llab='6.0 m', alab=r'$\theta$', L=4.2)))

# SQ6
th = 22
Q.append(sq(1,
    r'一個方塊在一個與水平成 $22^\circ$ 的光滑斜面上由靜止釋放。' + GZ,
    r'A block is released from rest on a smooth incline at $22^\circ$ to the horizontal.' + GE,
    [P(1, 2, r'求方塊的加速度。', r'Find the acceleration of the block.',
       r'$a=g\sin22^\circ=%s$ m s$^{-2}$ (1A)' % sf(g * S(th)), r'$a=g\sin22^\circ=%s$ m s$^{-2}$ (1A)' % sf(g * S(th)), '1A'),
     P(2, 3, r'一名學生認為較重的方塊會有較大的加速度。解釋為何這說法不正確。', r'A student thinks that a heavier block would have a greater acceleration. Explain why this is not correct.',
       r'較重的方塊所受沿斜面的力 $mg\sin\theta$ 較大 (1)；但質量亦按同一比例增加，$a=\dfrac{mg\sin\theta}{m}=g\sin\theta$ 與質量無關 (1)', r'A heavier block has a greater force along the incline, $mg\sin\theta$ (1), but its mass increases in the same proportion, so $a=\dfrac{mg\sin\theta}{m}=g\sin\theta$ is independent of mass (1)', '1+1'),
     P(1, 2, r'若把斜面調得較陡，方塊由靜止滑過相同距離所需的時間會增加、減少還是不變？', r'If the incline is made steeper, will the time for the block to slide the same distance from rest increase, decrease or remain unchanged?',
       r'減少（加速度 $g\sin\theta$ 增大）(1)', r'Decrease (the acceleration $g\sin\theta$ increases) (1)', '1')]))

# SQ7
def timer(lab, th=14, L=4.6, d=0.5, w=1.2, hh=0.6):
    D = d * L / C(th)
    fx = (D + w / 2) * C(th) - S(th) * hh / 2
    fy = (D + w / 2) * S(th) + C(th) * hh / 2
    xt = 4.05
    st_ = r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\filldraw[fill=white,draw=black,thick] (-0.3,0) rectangle (0.3,0.42);\end{scope}' % (xt, xt * Tn(th), th)
    tx, ty = xt - 0.3 * C(th) - S(th) * 0.21, xt * Tn(th) - 0.3 * S(th) + C(th) * 0.21
    st_ += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (fx, fy, tx, ty)
    st_ += r'\node[above,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xt - 0.1 * S(th), xt * Tn(th) + 0.45, lab)
    return st_


m, f = 1.2, 0.40
thx = deg(math.asin(f / (m * g)))
Q.append(sq(1,
    r'在研究牛頓第二定律的實驗中，一輛 1.2 kg 的小車在跑道上運動時受到 0.40 N 的摩擦力。一名學生把跑道的一端墊高至與水平成角 $\theta$，以補償摩擦力，並用打點計時器記錄小車的運動，如圖所示（圖不按比例）。' + GZ,
    r'In an experiment to study Newton’s second law, a 1.2 kg trolley on a runway experiences a friction of 0.40 N. A student raises one end of the runway to an angle $\theta$ to the horizontal to compensate for friction, and records the motion of the trolley with a ticker-tape timer, as shown (not to scale).' + GE,
    [P(2, 3, r'描述學生怎樣判斷摩擦力已剛好被補償。', r'Describe how the student can tell that friction has been just compensated.',
       r'輕推小車一下，讓它沿跑道向下運動 (1)；若紙帶上的點距相等（小車以勻速運動），摩擦力已被補償 (1)', r'Give the trolley a gentle push down the runway (1); if the dots on the tape are evenly spaced (the trolley moves at constant velocity), friction is compensated (1)', '1+1'),
     P(2, 2, r'求 $\theta$。', r'Find $\theta$.',
       r'$mg\sin\theta=0.40$ (1M)，$\theta=\sin^{-1}\dfrac{0.40}{1.2\times9.81}=%s^\circ$ (1A)' % sf(thx), r'$mg\sin\theta=0.40$ (1M), $\theta=\sin^{-1}\dfrac{0.40}{1.2\times9.81}=%s^\circ$ (1A)' % sf(thx), '1M+1A')],
    fig_zh=slope(14, blab='小車', alab=r'$\theta$', d=0.5, L=4.6, extra=timer('打點計時器')),
    fig_en=slope(14, blab='trolley', alab=r'$\theta$', d=0.5, L=4.6, extra=timer('ticker-tape timer'))))

# SQ8
m, th, r_, t = 60.0, 15, 40.0, 5.0
Fn = m * g * S(th) - r_
a = Fn / m
Q.append(sq(1,
    r'一名 60 kg 的滑雪者由靜止開始沿一個與水平成 $15^\circ$ 的斜坡滑下，所受的摩擦力和空氣阻力合共 40 N，如圖所示。' + GZ,
    r'A 60 kg skier starts from rest and slides down a slope inclined at $15^\circ$ to the horizontal. The friction and air resistance on the skier total 40 N, as shown.' + GE,
    [P(2, 2, r'求滑雪者沿斜坡所受的合力。', r'Find the net force on the skier along the slope.',
       r'$F=mg\sin15^\circ-40$ (1M) $=%s$ N (1A)' % sf(Fn), r'$F=mg\sin15^\circ-40$ (1M) $=%s$ N (1A)' % sf(Fn), '1M+1A'),
     P(1, 2, r'求滑雪者的加速度。', r'Find the acceleration of the skier.',
       r'$a=\dfrac{%s}{60}=%s$ m s$^{-2}$ (1A)' % (sf(Fn), sf(a)), r'$a=\dfrac{%s}{60}=%s$ m s$^{-2}$ (1A)' % (sf(Fn), sf(a)), '1A'),
     P(1, 2, r'求滑雪者在 5.0 s 後的速率。', r'Find the speed of the skier after 5.0 s.',
       r'$v=at=%s$ m s$^{-1}$ (1A)' % sf(a * t), r'$v=at=%s$ m s$^{-1}$ (1A)' % sf(a * t), '1A')],
    fig=slope(15, blab='60 kg', forces=[('fup', '40 N', 0.9)], vel='down', d=0.55, L=4.8, vpos=-0.2)))

# SQ9
m, th, fice = 1500.0, 7, 1200.0
W = m * g
Q.append(sq(1,
    r'一輛 1500 kg 的汽車拉上手掣，停在一條與水平成 $7^\circ$ 的斜路上。' + GZ,
    r'A 1500 kg car with its handbrake on is parked on a road inclined at $7^\circ$ to the horizontal.' + GE,
    [P(2, 2, r'求路面施於汽車的摩擦力。', r'Find the friction exerted by the road on the car.',
       r'$f=mg\sin7^\circ$ (1M) $=%s$ N (1A)' % sf(W * S(th)), r'$f=mg\sin7^\circ$ (1M) $=%s$ N (1A)' % sf(W * S(th)), '1M+1A'),
     P(1, 2, r'求路面施於汽車的法向反作用力。', r'Find the normal reaction exerted by the road on the car.',
       r'$R=mg\cos7^\circ=%s$ N (1A)' % sf(W * C(th)), r'$R=mg\cos7^\circ=%s$ N (1A)' % sf(W * C(th)), '1A'),
     P(2, 2, r'在某個結冰的日子，路面可施於汽車的最大摩擦力只有 1200 N。汽車能否保持靜止？解釋你的答案。', r'On an icy day, the maximum friction the road can exert on the car is only 1200 N. Can the car remain at rest? Explain your answer.',
       r'不能 (1)；保持靜止需要 %s N 的摩擦力，大於 1200 N，汽車會沿斜路滑下 (1)' % sf(W * S(th)), r'No (1); %s N of friction is needed to stay at rest, which is more than 1200 N, so the car slides down (1)' % sf(W * S(th)), '1+1')]))

# ---------- 中（15） ----------
# SQ10
u, th = 6.0, 18
a = g * S(th)
Q.append(sq(2,
    r'一個方塊以 6.0 m s$^{-1}$ 的初速沿一個與水平成 $18^\circ$ 的光滑斜面向上滑，如圖所示。斜面足夠長。' + GZ,
    r'A block is projected up a smooth incline at $18^\circ$ to the horizontal with an initial speed of 6.0 m s$^{-1}$, as shown. The incline is long enough.' + GE,
    [P(1, 2, r'求方塊的減速度。', r'Find the deceleration of the block.',
       r'$a=g\sin18^\circ=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=g\sin18^\circ=%s$ m s$^{-2}$ (1A)' % sf(a), '1A'),
     P(2, 2, r'求方塊瞬時靜止前所需的時間。', r'Find the time taken for the block to come to rest momentarily.',
       r'$0=6.0-%s t$ (1M)，$t=%s$ s (1A)' % (sf(a), sf(u / a)), r'$0=6.0-%s t$ (1M), $t=%s$ s (1A)' % (sf(a), sf(u / a)), '1M+1A'),
     P(2, 2, r'求方塊沿斜面向上滑行的最大距離。', r'Find the maximum distance travelled by the block up the incline.',
       r'$0=6.0^2-2(%s)s$ (1M)，$s=%s$ m (1A)' % (sf(a), sf(u * u / (2 * a))), r'$0=6.0^2-2(%s)s$ (1M), $s=%s$ m (1A)' % (sf(a), sf(u * u / (2 * a))), '1M+1A'),
     P(1, 2, r'方塊回到出發點時的速率是多少？', r'What is the speed of the block when it returns to its starting point?',
       r'6.0 m s$^{-1}$（光滑斜面上，向上和向下的加速度大小相同，距離亦相同）(1)', r'6.0 m s$^{-1}$ (on a smooth incline the accelerations up and down have the same magnitude over the same distance) (1)', '1')],
    fig=slope(18, d=0.25, L=5.0, vel='up', vpos=0.1)))

# SQ11
m, Ls, th, f = 3.0, 5.0, 28, 6.0
a = (m * g * S(th) - f) / m
v = math.sqrt(2 * a * Ls)
Q.append(sq(2,
    r'一個 3.0 kg 的箱子在一條長 5.0 m、與水平成 $28^\circ$ 的粗糙滑道頂端由靜止釋放，如圖所示。箱子滑下時受到 6.0 N 的恆定摩擦力。' + GZ,
    r'A 3.0 kg box is released from rest at the top of a rough chute 5.0 m long inclined at $28^\circ$ to the horizontal, as shown. A constant friction of 6.0 N acts on the box as it slides down.' + GE,
    [P(2, 2, r'求箱子的加速度。', r'Find the acceleration of the box.',
       r'$mg\sin28^\circ-6.0=3.0a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$mg\sin28^\circ-6.0=3.0a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求箱子到達滑道底部時的速率。', r'Find the speed of the box at the bottom of the chute.',
       r'$v^2=2as=2(%s)(5.0)$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), r'$v^2=2as=2(%s)(5.0)$ (1M), $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), '1M+1A'),
     P(2, 2, r'求箱子滑下滑道所需的時間。', r'Find the time taken for the box to slide down the chute.',
       r'$t=\dfrac{v}{a}$ (1M) $=%s$ s (1A)' % sf(v / a), r'$t=\dfrac{v}{a}$ (1M) $=%s$ s (1A)' % sf(v / a), '1M+1A')],
    fig=slope(28, blab='3.0 kg', forces=[('fup', '6.0 N', 0.9)], d=0.3, L=4.2, llab='5.0 m')))

# SQ12
m, th, al, Tq, f = 20.0, 12, 20, 90.0, 25.0
R = m * g * C(th) - Tq * S(al)
a = (Tq * C(al) - m * g * S(th) - f) / m
Q.append(sq(2,
    r'一名小童用一條繩把一架 20 kg 的雪橇沿一個與水平成 $12^\circ$ 的雪坡拉上。繩與雪坡成 $20^\circ$，張力為 90 N；雪橇受到 25 N 的摩擦力，如圖所示。' + GZ,
    r'A child uses a rope to pull a 20 kg sledge up a snowy slope inclined at $12^\circ$ to the horizontal. The rope makes $20^\circ$ with the slope and its tension is 90 N. The friction on the sledge is 25 N, as shown.' + GE,
    [P(2, 3, r'求雪坡施於雪橇的法向反作用力。', r'Find the normal reaction exerted by the slope on the sledge.',
       r'$R+90\sin20^\circ=mg\cos12^\circ$ (1M)，$R=%s$ N (1A)' % sf(R), r'$R+90\sin20^\circ=mg\cos12^\circ$ (1M), $R=%s$ N (1A)' % sf(R), '1M+1A'),
     P(3, 3, r'求雪橇的加速度。', r'Find the acceleration of the sledge.',
       r'沿雪坡：$90\cos20^\circ-mg\sin12^\circ-25=20a$ (1M+1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'Along the slope: $90\cos20^\circ-mg\sin12^\circ-25=20a$ (1M+1M), $a=%s$ m s$^{-2}$ (1A)' % sf(a), '2M+1A')],
    fig=slope(12, blab='20 kg', forces=[(('ang', 20), '90 N', 1.2), ('fdown', '25 N', 0.8)], d=0.45, L=5.0)))

# SQ13
m, th = 0.80, 22
W = m * g
F = W * Tn(th)
Q.append(sq(2,
    r'一個 0.80 kg 的方塊放在一個與水平成 $22^\circ$ 的光滑斜面上，由一個水平力 $F$ 推住而保持靜止，如圖所示。' + GZ,
    r'A 0.80 kg block on a smooth incline at $22^\circ$ to the horizontal is held at rest by a horizontal force $F$, as shown.' + GE,
    [P(2, 3, r'考慮沿斜面方向的力，求 $F$。', r'By considering the forces along the incline, find $F$.',
       r'$F\cos22^\circ=mg\sin22^\circ$ (1M)，$F=mg\tan22^\circ=%s$ N (1A)' % sf(F), r'$F\cos22^\circ=mg\sin22^\circ$ (1M), $F=mg\tan22^\circ=%s$ N (1A)' % sf(F), '1M+1A'),
     P(2, 3, r'求斜面施於方塊的法向反作用力。', r'Find the normal reaction exerted by the incline on the block.',
       r'$R=mg\cos22^\circ+F\sin22^\circ$ (1M) $=%s$ N (1A)' % sf(W * C(th) + F * S(th)), r'$R=mg\cos22^\circ+F\sin22^\circ$ (1M) $=%s$ N (1A)' % sf(W * C(th) + F * S(th)), '1M+1A'),
     P(1, 2, r'把 $F$ 突然移走。求方塊此後的加速度。', r'$F$ is suddenly removed. Find the acceleration of the block afterwards.',
       r'$a=g\sin22^\circ=%s$ m s$^{-2}$，沿斜面向下 (1A)' % sf(g * S(th)), r'$a=g\sin22^\circ=%s$ m s$^{-2}$ down the incline (1A)' % sf(g * S(th)), '1A')],
    fig=slope(22, blab='0.80 kg', forces=[('H', '$F$', 1.2)], d=0.5, L=4.0)))

# SQ14
Lt = 1.50
hs = [0.050, 0.100, 0.150, 0.200]
am = ['0.33', '0.65', '0.97', '1.30']
gest = 1.30 * Lt / 0.200
Q.append(sq(2,
    r'一名學生用氣墊導軌研究滑行器沿斜面的運動。導軌兩個支點之間沿導軌的距離為 1.50 m，學生在其中一個支點下墊起高度 $h$ 的木塊，並用光電門量度滑行器的加速度 $a$。結果如下表：',
    r'A student uses an air track to study the motion of a glider down an incline. The distance between the two supports, measured along the track, is 1.50 m. The student places blocks of height $h$ under one support and measures the acceleration $a$ of the glider with light gates. The results are shown in the table:',
    [P(2, 3, r'摩擦力可略去不計。證明 $a=\dfrac{gh}{1.50}$。', r'Friction is negligible. Show that $a=\dfrac{gh}{1.50}$.',
       r'$a=g\sin\theta$ (1)，而 $\sin\theta=\dfrac{h}{1.50}$，所以 $a=\dfrac{gh}{1.50}$ (1)', r'$a=g\sin\theta$ (1) and $\sin\theta=\dfrac{h}{1.50}$, so $a=\dfrac{gh}{1.50}$ (1)', '1+1'),
     P(2, 2, r'用 $h=0.200$ m 的數據估算 $g$。', r'Use the data for $h=0.200$ m to estimate $g$.',
       r'$g=\dfrac{1.50a}{h}=\dfrac{1.50\times1.30}{0.200}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(gest), r'$g=\dfrac{1.50a}{h}=\dfrac{1.50\times1.30}{0.200}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(gest), '1M+1A'),
     P(1, 2, r'為何這實驗用氣墊導軌，而不用普通的木跑道？', r'Why is an air track used in this experiment instead of an ordinary wooden runway?',
       r'氣墊令滑行器與導軌之間的摩擦力可略去不計，$a=g\sin\theta$ 才成立 (1)', r'The air cushion makes friction between the glider and the track negligible, so that $a=g\sin\theta$ holds (1)', '1')],
    fig_zh=table([('$h$ / m', ['%.3f' % x for x in hs]), ('$a$ / m s$^{-2}$', am)], hw=2.4, cw=1.2),
    fig_en=table([('$h$ / m', ['%.3f' % x for x in hs]), ('$a$ / m s$^{-2}$', am)], hw=2.4, cw=1.2)))

# SQ15
m, s_, k = 0.50, 1.50, 0.60   # k = f/m
ths = [10, 20]
ts = [math.sqrt(2 * s_ / (g * S(x) - k)) for x in ths]
tsr = [sf(x, 3) for x in ts]
a20 = 2 * s_ / float(tsr[1]) ** 2
f20 = m * (g * S(20) - a20)
t0 = math.sqrt(2 * s_ / (g * S(20)))
Q.append(sq(2,
    r'一名學生把一輛 0.50 kg 的小車在傾斜跑道上由靜止釋放，量度它沿跑道移動 1.50 m 所需的時間 $t$。在兩個不同的傾角 $\theta$ 下得到以下結果：' + GZ,
    r'A student releases a 0.50 kg trolley from rest on an inclined runway and measures the time $t$ it takes to travel 1.50 m along the runway. The results at two different angles $\theta$ are as follows:' + GE,
    [P(2, 2, r'求 $\theta=20^\circ$ 時小車的加速度。', r'Find the acceleration of the trolley when $\theta=20^\circ$.',
       r'$s=\frac12at^2$，$a=\dfrac{2\times1.50}{%s^2}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (tsr[1], sf(a20)), r'$s=\frac12at^2$, $a=\dfrac{2\times1.50}{%s^2}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (tsr[1], sf(a20)), '1M+1A'),
     P(2, 3, r'求 $\theta=20^\circ$ 時小車所受的摩擦力。', r'Find the friction on the trolley when $\theta=20^\circ$.',
       r'$mg\sin20^\circ-f=ma$ (1M)，$f=0.50(9.81\sin20^\circ-%s)=%s$ N (1A)' % (sf(a20), sf(f20)), r'$mg\sin20^\circ-f=ma$ (1M), $f=0.50(9.81\sin20^\circ-%s)=%s$ N (1A)' % (sf(a20), sf(f20)), '1M+1A'),
     P(2, 2, r'若摩擦力可略去不計，$\theta=20^\circ$ 時 $t$ 應是多少？', r'If friction were negligible, what would $t$ be when $\theta=20^\circ$?',
       r'$a=g\sin20^\circ$，$t=\sqrt{\dfrac{2\times1.50}{9.81\sin20^\circ}}$ (1M) $=%s$ s (1A)' % sf(t0), r'$a=g\sin20^\circ$, $t=\sqrt{\dfrac{2\times1.50}{9.81\sin20^\circ}}$ (1M) $=%s$ s (1A)' % sf(t0), '1M+1A')],
    fig=table([(r'$\theta$', [r'$10^\circ$', r'$20^\circ$']), ('$t$ / s', tsr)], hw=1.6, cw=1.4)))

# SQ16
m, th, aa = 12.0, 15, 0.80
W = m * g
f1 = W * S(th)
f2 = m * aa + W * S(th)
Q.append(sq(2,
    r'一條與水平成 $15^\circ$ 的輸送帶把一個 12 kg 的箱子以 0.50 m s$^{-1}$ 的勻速向上運送，箱子與輸送帶之間沒有相對滑動，如圖所示。' + GZ,
    r'A conveyor belt inclined at $15^\circ$ to the horizontal carries a 12 kg box upwards at a constant speed of 0.50 m s$^{-1}$. The box does not slip on the belt, as shown.' + GE,
    [P(2, 2, r'求輸送帶施於箱子的摩擦力的大小和方向。', r'Find the magnitude and direction of the friction exerted by the belt on the box.',
       r'$f=mg\sin15^\circ=%s$ N (1A)，沿輸送帶向上 (1)' % sf(f1), r'$f=mg\sin15^\circ=%s$ N (1A), up the belt (1)' % sf(f1), '1A+1'),
     P(1, 2, r'一名學生說：「摩擦力總是與運動方向相反，所以這摩擦力應沿輸送帶向下。」指出他的錯誤。', r'A student says, “Friction always opposes motion, so this friction should act down the belt.” Point out his mistake.',
       r'摩擦力是阻止兩個表面之間的相對運動（或相對運動的趨勢）；箱子有相對輸送帶向下滑的趨勢，所以摩擦力沿輸送帶向上 (1)', r'Friction opposes relative motion (or the tendency of relative motion) between the surfaces; the box tends to slip down relative to the belt, so friction acts up the belt (1)', '1'),
     P(2, 3, r'輸送帶開始以 0.80 m s$^{-2}$ 向上加速，箱子仍然沒有滑動。求此時的摩擦力。', r'The belt starts to accelerate upwards at 0.80 m s$^{-2}$ and the box still does not slip. Find the friction now.',
       r'$f-mg\sin15^\circ=ma$ (1M)，$f=12\times0.80+%s=%s$ N (1A)' % (sf(f1), sf(f2)), r'$f-mg\sin15^\circ=ma$ (1M), $f=12\times0.80+%s=%s$ N (1A)' % (sf(f1), sf(f2)), '1M+1A')],
    fig=slope(15, blab='12 kg', d=0.5, L=4.8, vel='up', vpos=-0.2)))

# SQ17
m, th, r_, t = 80.0, 5, 25.0, 10.0
a = (m * g * S(th) - r_) / m
v = a * t
ad = r_ / m
Q.append(sq(2,
    r'一名單車手不踏動腳踏，由靜止開始沿一條與水平成 $5^\circ$ 的斜路滑下。單車手連單車的總質量為 80 kg，所受的總阻力恆為 25 N。' + GZ,
    r'A cyclist, without pedalling, starts from rest and rolls down a road inclined at $5^\circ$ to the horizontal. The total mass of the cyclist and bicycle is 80 kg and the total resistive force is always 25 N.' + GE,
    [P(2, 2, r'求單車手的加速度。', r'Find the acceleration of the cyclist.',
       r'$mg\sin5^\circ-25=80a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$mg\sin5^\circ-25=80a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(1, 2, r'求 10 s 後的速率。', r'Find the speed after 10 s.',
       r'$v=at=%s$ m s$^{-1}$ (1A)' % sf(v), r'$v=at=%s$ m s$^{-1}$ (1A)' % sf(v), '1A'),
     P(2, 3, r'這時單車手到達水平路面，仍不踏動腳踏。求他在水平路面上停下所需的時間。', r'At this moment the cyclist reaches a level road and still does not pedal. Find the time he takes to stop on the level road.',
       r'減速度 $=\dfrac{25}{80}=%s$ m s$^{-2}$ (1M)；$t=\dfrac{%s}{%s}=%s$ s (1A)' % (sf(ad), sf(v), sf(ad), sf(v / ad)), r'Deceleration $=\dfrac{25}{80}=%s$ m s$^{-2}$ (1M); $t=\dfrac{%s}{%s}=%s$ s (1A)' % (sf(ad), sf(v), sf(ad), sf(v / ad)), '1M+1A')]))

# SQ18
Ls, th, dec = 12.0, 25, 3.0
a = g * S(th)
v = math.sqrt(2 * a * Ls)
Q.append(sq(2,
    r'一名小童坐在膠滑板上，由靜止開始沿一條長 12 m、與水平成 $25^\circ$ 的光滑雪坡滑下，然後滑上水平雪地，在雪地上以 3.0 m s$^{-2}$ 減速，如圖所示（圖不按比例）。' + GZ,
    r'A child sitting on a plastic sled starts from rest and slides down a smooth snow slope 12 m long inclined at $25^\circ$ to the horizontal. The sled then moves onto level snow, where it decelerates at 3.0 m s$^{-2}$, as shown (not to scale).' + GE,
    [P(3, 3, r'求滑板到達雪坡底部時的速率。', r'Find the speed of the sled at the bottom of the slope.',
       r'$a=g\sin25^\circ=%s$ m s$^{-2}$ (1M)；$v^2=2(%s)(12)$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(a), sf(v)), r'$a=g\sin25^\circ=%s$ m s$^{-2}$ (1M); $v^2=2(%s)(12)$ (1M), $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(a), sf(v)), '2M+1A'),
     P(2, 2, r'求滑板在水平雪地上滑行的距離。', r'Find the distance travelled by the sled on the level snow.',
       r'$0=v^2-2(3.0)s$ (1M)，$s=%s$ m (1A)' % sf(v * v / 6), r'$0=v^2-2(3.0)s$ (1M), $s=%s$ m (1A)' % sf(v * v / 6), '1M+1A')],
    fig=slope(25, blk=False, llab='12 m', L=3.2, ground_=False, extra=ground(-2.8, 3.7, 0))))


# SQ19
m, th, fmax, fs = 200.0, 30, 800.0, 700.0
W = m * g
Wc = W * S(th)
a = (Wc - fs) / m
Q.append(sq(2,
    r'一塊 200 kg 的石頭靜止在一個與水平成 $30^\circ$ 的山坡上。' + GZ,
    r'A 200 kg rock rests on a hillside inclined at $30^\circ$ to the horizontal.' + GE,
    [P(2, 2, r'求山坡施於石頭的摩擦力。', r'Find the friction exerted by the hillside on the rock.',
       r'$f=mg\sin30^\circ$ (1M) $=%s$ N (1A)' % sf(Wc), r'$f=mg\sin30^\circ$ (1M) $=%s$ N (1A)' % sf(Wc), '1M+1A'),
     P(3, 4, r'一場大雨後，山坡可施於石頭的最大摩擦力減至 800 N，石頭滑動時的摩擦力為 700 N。解釋石頭會否滑下；若會，求它的加速度。', r'After heavy rain, the maximum friction the hillside can exert on the rock falls to 800 N, and the friction while the rock slides is 700 N. Explain whether the rock will slide down. If it does, find its acceleration.',
       r'重量沿山坡的分量 %s N 大於 800 N，石頭會滑下 (1)；$%s-700=200a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % (sf(Wc), sf(Wc), sf(a)), r'The weight component along the hillside, %s N, exceeds 800 N, so the rock slides down (1); $%s-700=200a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % (sf(Wc), sf(Wc), sf(a)), '1+1M+1A')]))

# SQ20
m, th, fmax = 5.0, 25, 15.0
Wc = m * g * S(th)
F1, F2, fsl = 10.0, 40.0, 15.0
a2 = (F2 - Wc - fsl) / m
Q.append(sq(2,
    r'一個 5.0 kg 的方塊放在一個與水平成 $25^\circ$ 的粗糙斜面上。方塊與斜面之間的最大摩擦力為 15 N，方塊滑動時的摩擦力亦為 15 N。一個與斜面平行、沿斜面向上的推力 $P$ 作用在方塊上，如圖所示。' + GZ,
    r'A 5.0 kg block is placed on a rough incline at $25^\circ$ to the horizontal. The maximum friction between the block and the incline is 15 N, and the friction while the block slides is also 15 N. A push $P$ parallel to and up the incline acts on the block, as shown.' + GE,
    [P(1, 2, r'求方塊重量沿斜面的分量。', r'Find the component of the weight of the block along the incline.',
       r'$mg\sin25^\circ=%s$ N (1A)' % sf(Wc), r'$mg\sin25^\circ=%s$ N (1A)' % sf(Wc), '1A'),
     P(2, 2, r'當 $P=10$ N 時，方塊保持靜止。求摩擦力的大小和方向。', r'When $P=10$ N, the block remains at rest. Find the magnitude and direction of the friction.',
       r'$f=%s-10=%s$ N (1A)，沿斜面向上 (1)' % (sf(Wc), sf(Wc - F1)), r'$f=%s-10=%s$ N (1A), up the incline (1)' % (sf(Wc), sf(Wc - F1)), '1A+1'),
     P(3, 4, r'當 $P=40$ N 時，解釋方塊會沿斜面向上滑動，並求它的加速度。', r'When $P=40$ N, explain why the block slides up the incline and find its acceleration.',
       r'要保持靜止需要沿斜面向下的摩擦力 $40-%s=%s$ N，大於 15 N，所以方塊向上滑 (1)；$40-%s-15=5.0a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % (sf(Wc), sf(F2 - Wc), sf(Wc), sf(a2)),
       r'To stay at rest a friction of $40-%s=%s$ N down the incline would be needed, which exceeds 15 N, so the block slides up (1); $40-%s-15=5.0a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % (sf(Wc), sf(F2 - Wc), sf(Wc), sf(a2)), '1+1M+1A')],
    fig=slope(25, blab='5.0 kg', forces=[('push', '$P$', 1.0)], d=0.55, L=4.4)))

# SQ21
m, th, Fp, r_, s_ = 40.0, 8, 120.0, 30.0, 6.0
a = (Fp - m * g * S(th) - r_) / m
t = math.sqrt(2 * s_ / a)
v = a * t
ad = g * S(th) + r_ / m
s2 = v * v / (2 * ad)
Q.append(sq(2,
    r'一名工人以一個與斜道平行的 120 N 推力，把一部 40 kg 的手推車由靜止開始沿一條與水平成 $8^\circ$ 的斜道推上。手推車所受的總阻力恆為 30 N。' + GZ,
    r'A worker pushes a 40 kg trolley from rest up a ramp inclined at $8^\circ$ to the horizontal with a force of 120 N parallel to the ramp. The total resistive force on the trolley is always 30 N.' + GE,
    [P(2, 2, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
       r'$120-mg\sin8^\circ-30=40a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$120-mg\sin8^\circ-30=40a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求手推車沿斜道移動 6.0 m 時的速率。', r'Find the speed of the trolley when it has moved 6.0 m along the ramp.',
       r'$v^2=2(%s)(6.0)$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), r'$v^2=2(%s)(6.0)$ (1M), $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(v)), '1M+1A'),
     P(2, 3, r'這時工人放手。手推車還會沿斜道向上移動多遠？', r'At this moment the worker lets go. How much further does the trolley move up the ramp?',
       r'減速度 $=g\sin8^\circ+\dfrac{30}{40}=%s$ m s$^{-2}$ (1M)；$s=\dfrac{v^2}{2a}=%s$ m (1A)' % (sf(ad), sf(s2)), r'Deceleration $=g\sin8^\circ+\dfrac{30}{40}=%s$ m s$^{-2}$ (1M); $s=\dfrac{v^2}{2a}=%s$ m (1A)' % (sf(ad), sf(s2)), '1M+1A')]))

# SQ22
m, th, f = 1.5, 12, 4.0
W = m * g
a = g * S(th) + f / m
Q.append(sq(2,
    r'一個 1.5 kg 的方塊被推一下後，獨自沿一個與水平成 $12^\circ$ 的粗糙斜面向上滑，如圖所示。方塊滑動時的摩擦力為 4.0 N，方塊與斜面之間的最大摩擦力亦為 4.0 N。' + GZ,
    r'A 1.5 kg block is given a push and then slides up a rough incline at $12^\circ$ to the horizontal on its own, as shown. The friction while the block slides is 4.0 N, and the maximum friction between the block and the incline is also 4.0 N.' + GE,
    [P(2, 3, r'在方塊向上滑的時候，畫出並標示作用在方塊上的所有力。', r'Draw and label all the forces acting on the block while it slides up.',
       r'重量豎直向下、法向反作用力垂直於斜面向外 (1)；摩擦力沿斜面向下（沒有沿斜面向上的力）(1)', r'Weight vertically down and normal reaction perpendicular to the incline (1); friction down the incline (no force up the incline) (1)', '1+1'),
     P(2, 2, r'求方塊向上滑時的減速度。', r'Find the deceleration of the block while it slides up.',
       r'$a=g\sin12^\circ+\dfrac{4.0}{1.5}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), r'$a=g\sin12^\circ+\dfrac{4.0}{1.5}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'方塊到達最高點後保持靜止。解釋原因，並求這時的摩擦力。', r'The block stays at rest after reaching its highest point. Explain why and find the friction at that time.',
       r'重量沿斜面的分量 $mg\sin12^\circ=%s$ N 小於最大摩擦力 4.0 N (1)；摩擦力 $=%s$ N，沿斜面向上 (1A)' % (sf(W * S(th)), sf(W * S(th))), r'The weight component along the incline, $mg\sin12^\circ=%s$ N, is less than the maximum friction of 4.0 N (1); friction $=%s$ N up the incline (1A)' % (sf(W * S(th)), sf(W * S(th))), '1+1A')],
    fig=slope(12, blab='1.5 kg', d=0.4, L=5.0, vel='up', vpos=0.0)))

# SQ23
m, th, u, Fb = 1100.0, 6, 20.0, 6000.0
a = Fb / m - g * S(th)
s_ = u * u / (2 * a)
Q.append(sq(2,
    r'一輛 1100 kg 的汽車以 20 m s$^{-1}$ 沿一條與水平成 $6^\circ$ 的斜路向下行駛。司機煞車，路面施於汽車的總摩擦力為 6000 N（沿斜路向上）。其他阻力可略去不計。' + GZ,
    r'A 1100 kg car travels down a road inclined at $6^\circ$ to the horizontal at 20 m s$^{-1}$. The driver brakes and the total friction exerted by the road on the car is 6000 N (up the slope). Other resistive forces are negligible.' + GE,
    [P(2, 2, r'求汽車的減速度。', r'Find the deceleration of the car.',
       r'$6000-mg\sin6^\circ=1100a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(a), r'$6000-mg\sin6^\circ=1100a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(a), '1M+1A'),
     P(2, 2, r'求汽車的煞車距離。', r'Find the braking distance of the car.',
       r'$0=20^2-2(%s)s$ (1M)，$s=%s$ m (1A)' % (sf(a), sf(s_)), r'$0=20^2-2(%s)s$ (1M), $s=%s$ m (1A)' % (sf(a), sf(s_)), '1M+1A'),
     P(1, 2, r'解釋為何在相同的煞車摩擦力下，下斜時的煞車距離比在水平路面上的長。', r'Explain why, with the same braking friction, the braking distance downhill is longer than on a level road.',
       r'下斜時重量沿斜路的分量向下，抵消了部分摩擦力，減速度較小，所以煞車距離較長 (1)', r'Downhill, the component of the weight along the road acts down the slope and cancels part of the friction, so the deceleration is smaller and the braking distance is longer (1)', '1')]))

# SQ24
m, thr = 0.60, 10
aa = 1.20 / 0.80
ths = deg(math.asin(aa / g))
fr = m * (g * S(thr) - aa)
Q.append(sq(2,
    r'一輛 0.60 kg 的小車在一條傾斜跑道上由靜止釋放。用運動感應器得出的速度–時間線圖如圖所示。' + GZ,
    r'A 0.60 kg trolley is released from rest on an inclined runway. The velocity–time graph obtained with a motion sensor is shown.' + GE,
    [P(1, 2, r'由線圖求小車的加速度。', r'Find the acceleration of the trolley from the graph.',
       r'$a=\dfrac{1.20}{0.80}=%s$ m s$^{-2}$ (1A)' % sf(aa), r'$a=\dfrac{1.20}{0.80}=%s$ m s$^{-2}$ (1A)' % sf(aa), '1A'),
     P(2, 2, r'假設摩擦力可略去不計，求跑道與水平所成的角。', r'Assuming friction is negligible, find the angle between the runway and the horizontal.',
       r'$g\sin\theta=%s$ (1M)，$\theta=%s^\circ$ (1A)' % (sf(aa), sf(ths)), r'$g\sin\theta=%s$ (1M), $\theta=%s^\circ$ (1A)' % (sf(aa), sf(ths)), '1M+1A'),
     P(2, 3, r'實際量得跑道與水平成 $10^\circ$。求小車所受的摩擦力。', r'The actual angle of the runway is measured to be $10^\circ$. Find the friction on the trolley.',
       r'$mg\sin10^\circ-f=ma$ (1M)，$f=0.60(9.81\sin10^\circ-%s)=%s$ N (1A)' % (sf(aa), sf(fr)), r'$mg\sin10^\circ-f=ma$ (1M), $f=0.60(9.81\sin10^\circ-%s)=%s$ N (1A)' % (sf(aa), sf(fr)), '1M+1A')],
    fig=vtg([(0, 0), (0.8, 1.2)], (0, 1.0), (0, 1.5), [0.2, 0.4, 0.6, 0.8, 1.0], [0.3, 0.6, 0.9, 1.2, 1.5], sx=2.5, sy=5 / 3)))

# ---------- 難（6） ----------
# SQ25
m = 0.50
u, t1, t2, v2 = 6.0, 0.75, 2.25, -3.0
a1 = u / t1
a2 = -v2 / (t2 - t1)
gs = (a1 + a2) / 2
kf = (a1 - a2) / 2
thx = deg(math.asin(gs / g))
Q.append(sq(3,
    r'一個 0.50 kg 的方塊以 6.0 m s$^{-1}$ 的初速沿粗糙斜面向上滑，到達最高點後滑回出發點。取沿斜面向上為正，方塊的速度–時間線圖如圖所示。滑動時摩擦力的大小不變。' + GZ,
    r'A 0.50 kg block is projected up a rough incline with an initial speed of 6.0 m s$^{-1}$. After reaching its highest point it slides back to its starting point. Taking up the incline as positive, the velocity–time graph of the block is shown. The magnitude of the friction while sliding is constant.' + GE,
    [P(2, 2, r'由線圖求方塊向上滑和向下滑時的加速度大小 $a_1$ 和 $a_2$。', r'From the graph, find the magnitudes of the accelerations $a_1$ (sliding up) and $a_2$ (sliding down).',
       r'$a_1=\dfrac{6.0}{0.75}=%s$ m s$^{-2}$ (1A)；$a_2=\dfrac{3.0}{1.50}=%s$ m s$^{-2}$ (1A)' % (sf(a1), sf(a2)), r'$a_1=\dfrac{6.0}{0.75}=%s$ m s$^{-2}$ (1A); $a_2=\dfrac{3.0}{1.50}=%s$ m s$^{-2}$ (1A)' % (sf(a1), sf(a2)), '1A+1A'),
     P(3, 4, r'求摩擦力的大小及斜面與水平所成的角。', r'Find the magnitude of the friction and the angle between the incline and the horizontal.',
       r'$a_1=g\sin\theta+\dfrac{f}{m}$，$a_2=g\sin\theta-\dfrac{f}{m}$ (1M)；$f=\dfrac{m(a_1-a_2)}{2}=%s$ N (1A)；$g\sin\theta=\dfrac{a_1+a_2}{2}=%s$，$\theta=%s^\circ$ (1A)' % (sf(m * kf), sf(gs), sf(thx)),
       r'$a_1=g\sin\theta+\dfrac{f}{m}$, $a_2=g\sin\theta-\dfrac{f}{m}$ (1M); $f=\dfrac{m(a_1-a_2)}{2}=%s$ N (1A); $g\sin\theta=\dfrac{a_1+a_2}{2}=%s$, $\theta=%s^\circ$ (1A)' % (sf(m * kf), sf(gs), sf(thx)), '1M+1A+1A'),
     P(1, 2, r'求方塊沿斜面向上滑行的最大距離。', r'Find the maximum distance travelled by the block up the incline.',
       r'線下面積 $=\frac12\times6.0\times0.75=%s$ m (1A)' % sf(0.5 * u * t1), r'Area under the graph $=\frac12\times6.0\times0.75=%s$ m (1A)' % sf(0.5 * u * t1), '1A'),
     P(1, 2, r'解釋為何方塊回到出發點時的速率小於 6.0 m s$^{-1}$。', r'Explain why the speed of the block on returning to its starting point is less than 6.0 m s$^{-1}$.',
       r'向下滑時摩擦力與重量分量方向相反，加速度 $a_2$ 小於向上時的減速度 $a_1$，滑過相同距離後得到的速率較小 (1)', r'Sliding down, friction opposes the weight component, so $a_2$ is smaller than the deceleration $a_1$ going up; over the same distance the speed gained is smaller (1)', '1')],
    fig=vtg([(0, 6.0), (0.75, 0), (2.25, -3.0)], (0, 2.5), (-4, 7), [0.75, 1.5, 2.25], [-3, 3, 6], sx=2.0, sy=0.5, step=0.5)))

# SQ26
m, th, f = 30.0, 20, 60.0
W = m * g
Pp = (W * S(th) + f) / C(th)
R = W * C(th) + Pp * S(th)
Fpar = W * S(th) + f
Q.append(sq(3,
    r'一名工人以一個水平力 $P$ 把一個 30 kg 的木箱沿一條與水平成 $20^\circ$ 的粗糙斜台以勻速推上，如圖所示。木箱所受的摩擦力為 60 N。' + GZ,
    r'A worker pushes a 30 kg crate up a rough ramp inclined at $20^\circ$ to the horizontal at constant velocity with a horizontal force $P$, as shown. The friction on the crate is 60 N.' + GE,
    [P(2, 3, r'考慮沿斜台方向的力，求 $P$。', r'By considering the forces along the ramp, find $P$.',
       r'$P\cos20^\circ=mg\sin20^\circ+60$ (1M)，$P=%s$ N (1A)' % sf(Pp), r'$P\cos20^\circ=mg\sin20^\circ+60$ (1M), $P=%s$ N (1A)' % sf(Pp), '1M+1A'),
     P(2, 3, r'求斜台施於木箱的法向反作用力。', r'Find the normal reaction exerted by the ramp on the crate.',
       r'$R=mg\cos20^\circ+P\sin20^\circ$ (1M) $=%s$ N (1A)' % sf(R), r'$R=mg\cos20^\circ+P\sin20^\circ$ (1M) $=%s$ N (1A)' % sf(R), '1M+1A'),
     P(2, 3, r'若工人改用與斜台平行的力推木箱，以勻速推上，所需的力是多少？（假設摩擦力仍為 60 N）用答案說明為何用與斜台平行的力推較好。', r'If the worker instead pushes the crate with a force parallel to the ramp at constant velocity, what force is needed? (Assume the friction is still 60 N.) Use your answer to explain why pushing parallel to the ramp is better.',
       r'$F=mg\sin20^\circ+60=%s$ N (1A)；比 $P$ 小，因為水平推力有一部分（$P\sin20^\circ$）壓向斜台，對沿斜台推動沒有幫助 (1)' % sf(Fpar), r'$F=mg\sin20^\circ+60=%s$ N (1A); this is smaller than $P$ because part of the horizontal push ($P\sin20^\circ$) presses into the ramp and does not help to move the crate along it (1)' % sf(Fpar), '1A+1')],
    fig=slope(20, blab='30 kg', forces=[('H', '$P$', 1.2)], d=0.5, L=4.2, vel='up', vpos=0.45)))

# SQ27
m, th, u, f = 2.5, 35, 4.0, 4.0
a1 = g * S(th) + f / m
a2 = g * S(th) - f / m
t1 = u / a1
s1 = u * u / (2 * a1)
t2 = math.sqrt(2 * s1 / a2)
Q.append(sq(3,
    r'一個 2.5 kg 的方塊以 4.0 m s$^{-1}$ 的初速沿一個與水平成 $35^\circ$ 的粗糙斜面向上滑，到達最高點後滑回出發點。滑動時摩擦力恆為 4.0 N。' + GZ,
    r'A 2.5 kg block is projected up a rough incline at $35^\circ$ to the horizontal with an initial speed of 4.0 m s$^{-1}$. After reaching its highest point it slides back to its starting point. The friction while sliding is always 4.0 N.' + GE,
    [P(2, 2, r'求方塊向上滑時的減速度。', r'Find the deceleration of the block while sliding up.',
       r'$a_1=g\sin35^\circ+\dfrac{4.0}{2.5}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a1), r'$a_1=g\sin35^\circ+\dfrac{4.0}{2.5}$ (1M) $=%s$ m s$^{-2}$ (1A)' % sf(a1), '1M+1A'),
     P(1, 2, r'求方塊沿斜面向上滑行的距離。', r'Find the distance travelled by the block up the incline.',
       r'$s=\dfrac{4.0^2}{2(%s)}=%s$ m (1A)' % (sf(a1), sf(s1)), r'$s=\dfrac{4.0^2}{2(%s)}=%s$ m (1A)' % (sf(a1), sf(s1)), '1A'),
     P(3, 4, r'求方塊由出發至回到出發點所需的總時間。', r'Find the total time from projection until the block returns to its starting point.',
       r'向上：$t_1=\dfrac{4.0}{%s}=%s$ s (1M)；向下：$a_2=g\sin35^\circ-1.6=%s$ m s$^{-2}$，$t_2=\sqrt{\dfrac{2(%s)}{%s}}=%s$ s (1M)；總時間 $=%s$ s (1A)' % (sf(a1), sf(t1), sf(a2), sf(s1), sf(a2), sf(t2), sf(t1 + t2)),
       r'Up: $t_1=\dfrac{4.0}{%s}=%s$ s (1M); down: $a_2=g\sin35^\circ-1.6=%s$ m s$^{-2}$, $t_2=\sqrt{\dfrac{2(%s)}{%s}}=%s$ s (1M); total time $=%s$ s (1A)' % (sf(a1), sf(t1), sf(a2), sf(s1), sf(a2), sf(t2), sf(t1 + t2)), '2M+1A'),
     P(1, 2, r'向上滑和向下滑哪一段需時較長？簡單解釋。', r'Which takes longer, sliding up or sliding down? Explain briefly.',
       r'向下滑需時較長，因為距離相同而向下時的加速度較小 (1)', r'Sliding down takes longer, since the distance is the same but the acceleration is smaller on the way down (1)', '1')]))

# SQ28
F1, F2, th = 50.0, 10.0, 20
fr = (F1 + F2) / 2
Wc = (F1 - F2) / 2
mm = Wc / (g * S(th))
Q.append(sq(3,
    r'一個方塊放在一個與水平成 $20^\circ$ 的粗糙斜面上。要用一個與斜面平行的力把方塊沿斜面以勻速向上拉，需要 50 N；要把它沿斜面以勻速向下拉，需要一個與斜面平行、沿斜面向下的 10 N 的力。兩種情況下摩擦力的大小相同。' + GZ,
    r'A block is placed on a rough incline at $20^\circ$ to the horizontal. To pull the block up the incline at constant velocity, a force of 50 N parallel to the incline is needed. To pull it down the incline at constant velocity, a force of 10 N parallel to and down the incline is needed. The friction has the same magnitude in both cases.' + GE,
    [P(1, 2, r'指出兩種情況下摩擦力的方向。', r'State the direction of the friction in each case.',
       r'向上拉時摩擦力沿斜面向下；向下拉時沿斜面向上 (1)', r'Pulled up: friction down the incline; pulled down: friction up the incline (1)', '1'),
     P(2, 3, r'設摩擦力為 $f$，重量沿斜面的分量為 $W_\parallel$，寫出兩種情況下的力方程。', r'Let the friction be $f$ and the component of the weight along the incline be $W_\parallel$. Write down the force equations for the two cases.',
       r'$50=W_\parallel+f$ (1)；$10+W_\parallel=f$ (1)', r'$50=W_\parallel+f$ (1); $10+W_\parallel=f$ (1)', '1+1'),
     P(2, 3, r'求 $f$ 及方塊的質量。', r'Find $f$ and the mass of the block.',
       r'$f=\dfrac{50+10}{2}=%s$ N (1A)；$W_\parallel=%s$ N，$m=\dfrac{%s}{9.81\sin20^\circ}=%s$ kg (1A)' % (sf(fr, 2), sf(Wc, 2), sf(Wc, 2), sf(mm)),
       r'$f=\dfrac{50+10}{2}=%s$ N (1A); $W_\parallel=%s$ N, $m=\dfrac{%s}{9.81\sin20^\circ}=%s$ kg (1A)' % (sf(fr, 2), sf(Wc, 2), sf(Wc, 2), sf(mm)), '1A+1A')]))

# SQ29
m, th, Ls, f1, f2 = 2.0, 30, 3.0, 4.0, 6.0
a1 = g * S(th) - f1 / m
v = math.sqrt(2 * a1 * Ls)
a2 = f2 / m
s2 = v * v / (2 * a2)
Q.append(sq(3,
    r'一個 2.0 kg 的方塊在一條長 3.0 m、與水平成 $30^\circ$ 的粗糙斜面頂端由靜止釋放，滑到底部後滑上粗糙的水平地面，如圖所示（圖不按比例）。方塊在斜面上所受的摩擦力為 4.0 N，在水平地面上所受的摩擦力為 6.0 N。' + GZ,
    r'A 2.0 kg block is released from rest at the top of a rough incline 3.0 m long at $30^\circ$ to the horizontal. After reaching the bottom it slides onto rough horizontal ground, as shown (not to scale). The friction on the block is 4.0 N on the incline and 6.0 N on the horizontal ground.' + GE,
    [P(3, 3, r'求方塊到達斜面底部時的速率。', r'Find the speed of the block at the bottom of the incline.',
       r'$a=\dfrac{mg\sin30^\circ-4.0}{2.0}=%s$ m s$^{-2}$ (1M)；$v^2=2(%s)(3.0)$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % (sf(a1), sf(a1), sf(v)), r'$a=\dfrac{mg\sin30^\circ-4.0}{2.0}=%s$ m s$^{-2}$ (1M); $v^2=2(%s)(3.0)$ (1M), $v=%s$ m s$^{-1}$ (1A)' % (sf(a1), sf(a1), sf(v)), '2M+1A'),
     P(2, 2, r'求方塊在水平地面上滑行的距離。', r'Find the distance the block slides on the horizontal ground.',
       r'減速度 $=\dfrac{6.0}{2.0}=3.0$ m s$^{-2}$；$s=\dfrac{v^2}{2\times3.0}$ (1M) $=%s$ m (1A)' % sf(s2), r'Deceleration $=\dfrac{6.0}{2.0}=3.0$ m s$^{-2}$; $s=\dfrac{v^2}{2\times3.0}$ (1M) $=%s$ m (1A)' % sf(s2), '1M+1A'),
     P(1, 2, r'兩個表面的物料相同，但水平地面上的摩擦力較大。提出一個可能的原因。', r'The two surfaces are made of the same material, but the friction is larger on the horizontal ground. Suggest a possible reason.',
       r'在水平地面上法向反作用力 $mg$ 大於在斜面上的 $mg\cos30^\circ$，方塊壓向表面的力較大，所以摩擦力較大 (1)', r'On the horizontal ground the normal reaction $mg$ is greater than $mg\cos30^\circ$ on the incline; the block presses harder on the surface, so the friction is larger (1)', '1')],
    fig=slope(30, blab='2.0 kg', d=0.62, L=3.0, llab='3.0 m', ground_=False, extra=ground(-3.2, 3.5, 0))))

# SQ30
m = 0.50
rows_th = [10, 20]
rows_a = [1.10, 2.76]
s1_, s2_ = S(10), S(20)
gg = (rows_a[1] - rows_a[0]) / (s2_ - s1_)
kk = gg * s1_ - rows_a[0]
Q.append(sq(3,
    r'一名學生用運動感應器量度一輛 0.50 kg 的小車在傾斜跑道上由靜止滑下的加速度 $a$。跑道與水平成 $\theta$。小車所受的摩擦力 $f$ 在不同傾角下可視為不變。結果如下表：',
    r'A student uses a motion sensor to measure the acceleration $a$ of a 0.50 kg trolley sliding down an inclined runway from rest. The runway makes an angle $\theta$ with the horizontal. The friction $f$ on the trolley may be taken as the same at different angles. The results are shown in the table:',
    [P(1, 2, r'證明 $a=g\sin\theta-\dfrac{f}{m}$。', r'Show that $a=g\sin\theta-\dfrac{f}{m}$.',
       r'$mg\sin\theta-f=ma$，兩邊除以 $m$ 即得 (1)', r'$mg\sin\theta-f=ma$; dividing by $m$ gives the result (1)', '1'),
     P(3, 4, r'利用表中兩組數據，求 $g$ 的實驗值及 $f$。', r'Using the two sets of data in the table, find the experimental value of $g$ and $f$.',
       r'$1.10=g\sin10^\circ-\dfrac{f}{m}$，$2.76=g\sin20^\circ-\dfrac{f}{m}$ (1M)；相減：$g=\dfrac{2.76-1.10}{\sin20^\circ-\sin10^\circ}=%s$ m s$^{-2}$ (1A)；$\dfrac{f}{m}=%s$ m s$^{-2}$，$f=%s$ N (1A)' % (sf(gg), sf(kk), sf(m * kk, 2)),
       r'$1.10=g\sin10^\circ-\dfrac{f}{m}$, $2.76=g\sin20^\circ-\dfrac{f}{m}$ (1M); subtracting: $g=\dfrac{2.76-1.10}{\sin20^\circ-\sin10^\circ}=%s$ m s$^{-2}$ (1A); $\dfrac{f}{m}=%s$ m s$^{-2}$, $f=%s$ N (1A)' % (sf(gg), sf(kk), sf(m * kk, 2)), '1M+1A+1A'),
     P(1, 2, r'建議一個改善這實驗結果準確度的方法。', r'Suggest one way to improve the accuracy of the results of this experiment.',
       r'在更多不同傾角下量度 $a$，繪畫 $a$ 對 $\sin\theta$ 的線圖，由斜率求 $g$、由截距求 $f/m$（或每個傾角重複量度取平均）(1)', r'Measure $a$ at more angles and plot $a$ against $\sin\theta$; find $g$ from the slope and $f/m$ from the intercept (or repeat each measurement and take the average) (1)', '1')],
    fig=table([(r'$\theta$', [r'$10^\circ$', r'$20^\circ$']), (r'$a$ / m s$^{-2}$', ['1.10', '2.76'])], hw=2.2, cw=1.4)))

# =====================================================================
# S（20）
# =====================================================================
# ---------- 易（6） ----------
m, th = 7.5, 33
W = m * g
Q.append(s(1, 2, 2,
    r'一個 7.5 kg 的方塊靜止在一個與水平成 $33^\circ$ 的斜面上。求方塊重量垂直於斜面的分量。' + GZ,
    r'A 7.5 kg block rests on an incline at $33^\circ$ to the horizontal. Find the component of the weight of the block perpendicular to the incline.' + GE,
    r'$mg\cos33^\circ$ (1M) $=7.5\times9.81\times\cos33^\circ=%s$ N (1A)' % sf(W * C(th)),
    r'$mg\cos33^\circ$ (1M) $=7.5\times9.81\times\cos33^\circ=%s$ N (1A)' % sf(W * C(th))))

m, th = 0.30, 40
Q.append(s(1, 2, 2,
    r'一個 0.30 kg 的冰塊沿一個與水平成 $40^\circ$ 的光滑斜板滑下。求冰塊所受的合力及它的加速度。' + GZ,
    r'A 0.30 kg ice cube slides down a smooth board inclined at $40^\circ$ to the horizontal. Find the net force on the ice cube and its acceleration.' + GE,
    r'合力 $=mg\sin40^\circ=%s$ N (1A)；$a=g\sin40^\circ=%s$ m s$^{-2}$ (1A)' % (sf(m * g * S(th)), sf(g * S(th))),
    r'Net force $=mg\sin40^\circ=%s$ N (1A); $a=g\sin40^\circ=%s$ m s$^{-2}$ (1A)' % (sf(m * g * S(th)), sf(g * S(th)))))

m, th = 250.0, 18
Q.append(s(1, 2, 2,
    r'搬運工人用一條與斜台平行的繩拉住一部 250 kg 的鋼琴，使它靜止在一個與水平成 $18^\circ$ 的斜台上。斜台上的滾輪令摩擦力可略去不計。求繩的張力。' + GZ,
    r'Removal workers hold a 250 kg piano at rest on a ramp inclined at $18^\circ$ to the horizontal with a rope parallel to the ramp. Rollers on the ramp make friction negligible. Find the tension in the rope.' + GE,
    r'$T=mg\sin18^\circ$ (1M) $=%s$ N (1A)' % sf(m * g * S(th)),
    r'$T=mg\sin18^\circ$ (1M) $=%s$ N (1A)' % sf(m * g * S(th))))

a = 3.5
Q.append(s(1, 2, 2,
    r'一個方塊沿一個光滑斜面滑下，加速度為 3.5 m s$^{-2}$。求斜面與水平所成的角。' + GZ,
    r'A block slides down a smooth incline with an acceleration of 3.5 m s$^{-2}$. Find the angle between the incline and the horizontal.' + GE,
    r'$g\sin\theta=3.5$ (1M)，$\theta=\sin^{-1}\dfrac{3.5}{9.81}=%s^\circ$ (1A)' % sf(deg(math.asin(a / g))),
    r'$g\sin\theta=3.5$ (1M), $\theta=\sin^{-1}\dfrac{3.5}{9.81}=%s^\circ$ (1A)' % sf(deg(math.asin(a / g)))))

m, th = 70.0, 6
Q.append(s(1, 2, 2,
    r'一名單車手按着煞車，連單車靜止在一條與水平成 $6^\circ$ 的斜路上，總質量為 70 kg。求路面施於單車的總摩擦力。' + GZ,
    r'A cyclist holding the brakes stays at rest with his bicycle on a road inclined at $6^\circ$ to the horizontal. The total mass is 70 kg. Find the total friction exerted by the road on the bicycle.' + GE,
    r'$f=mg\sin6^\circ$ (1M) $=%s$ N (1A)' % sf(m * g * S(th)),
    r'$f=mg\sin6^\circ$ (1M) $=%s$ N (1A)' % sf(m * g * S(th))))

m, th = 3.0, 22
W = m * g
Q.append(s(1, 3, 3,
    r'一個 3.0 kg 的方塊沿一條與水平成 $22^\circ$ 的粗糙斜道以勻速度滑下。求方塊所受的摩擦力及法向反作用力。' + GZ,
    r'A 3.0 kg block slides down a rough ramp inclined at $22^\circ$ to the horizontal at constant velocity. Find the friction and the normal reaction on the block.' + GE,
    r'勻速，合力為零 (1)；$f=mg\sin22^\circ=%s$ N (1A)；$R=mg\cos22^\circ=%s$ N (1A)' % (sf(W * S(th)), sf(W * C(th))),
    r'Constant velocity, so the net force is zero (1); $f=mg\sin22^\circ=%s$ N (1A); $R=mg\cos22^\circ=%s$ N (1A)' % (sf(W * S(th)), sf(W * C(th)))))

# ---------- 中（10） ----------
m, th, f = 10.0, 35, 30.0
a = (m * g * S(th) - f) / m
Q.append(s(2, 2, 3,
    r'一個 10 kg 的郵包沿一條與水平成 $35^\circ$ 的粗糙滑槽滑下，所受的摩擦力為 30 N。求郵包的加速度。' + GZ,
    r'A 10 kg parcel slides down a rough chute inclined at $35^\circ$ to the horizontal. The friction on it is 30 N. Find the acceleration of the parcel.' + GE,
    r'$mg\sin35^\circ-30=10a$ (1M)，$a=%s$ m s$^{-2}$ (1A)' % sf(a),
    r'$mg\sin35^\circ-30=10a$ (1M), $a=%s$ m s$^{-2}$ (1A)' % sf(a)))

u, th = 3.0, 12
a = g * S(th)
Q.append(s(2, 3, 3,
    r'一部玩具車關掉摩打後，以 3.0 m s$^{-1}$ 的速率沿一條與水平成 $12^\circ$ 的斜板向上衝。摩擦力及空氣阻力可略去不計。求玩具車沿斜板向上走多遠才瞬時停下。' + GZ,
    r'A toy car with its motor switched off moves up a board inclined at $12^\circ$ to the horizontal with a speed of 3.0 m s$^{-1}$. Friction and air resistance are negligible. Find how far the car travels up the board before it stops momentarily.' + GE,
    r'$a=g\sin12^\circ=%s$ m s$^{-2}$ (1M)；$0=3.0^2-2(%s)s$ (1M)，$s=%s$ m (1A)' % (sf(a), sf(a), sf(u * u / (2 * a))),
    r'$a=g\sin12^\circ=%s$ m s$^{-2}$ (1M); $0=3.0^2-2(%s)s$ (1M), $s=%s$ m (1A)' % (sf(a), sf(a), sf(u * u / (2 * a)))))

Ls, th = 1.8, 20
a = g * S(th)
Q.append(s(2, 3, 3,
    r'一個方塊在一條長 1.8 m、與水平成 $20^\circ$ 的光滑斜面頂端由靜止釋放。求方塊到達底部時的速率。' + GZ,
    r'A block is released from rest at the top of a smooth incline 1.8 m long inclined at $20^\circ$ to the horizontal. Find the speed of the block at the bottom.' + GE,
    r'$a=g\sin20^\circ=%s$ m s$^{-2}$ (1M)；$v^2=2(%s)(1.8)$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(a), sf(math.sqrt(2 * a * Ls))),
    r'$a=g\sin20^\circ=%s$ m s$^{-2}$ (1M); $v^2=2(%s)(1.8)$ (1M), $v=%s$ m s$^{-1}$ (1A)' % (sf(a), sf(a), sf(math.sqrt(2 * a * Ls)))))

m, th, f, a = 40.0, 18, 70.0, 0.30
F = m * a + m * g * S(th) + f
Q.append(s(2, 3, 3,
    r'一條與斜道平行的繩把一個 40 kg 的木箱沿一條與水平成 $18^\circ$ 的粗糙斜道拉上，加速度為 0.30 m s$^{-2}$，木箱受到 70 N 的摩擦力。求繩的張力。' + GZ,
    r'A rope parallel to a ramp pulls a 40 kg crate up a rough ramp inclined at $18^\circ$ to the horizontal with an acceleration of 0.30 m s$^{-2}$. The friction on the crate is 70 N. Find the tension in the rope.' + GE,
    r'$T-mg\sin18^\circ-70=40\times0.30$ (1M+1M)，$T=%s$ N (1A)' % sf(F),
    r'$T-mg\sin18^\circ-70=40\times0.30$ (1M+1M), $T=%s$ N (1A)' % sf(F)))

hgt, Ls = 0.45, 3.0
a = g * hgt / Ls
Q.append(s(2, 3, 3,
    r'一條光滑滑道長 3.0 m，高端比低端高 0.45 m。一個方塊在高端由靜止釋放。求方塊滑到低端所需的時間。' + GZ,
    r'A smooth chute is 3.0 m long and its upper end is 0.45 m higher than its lower end. A block is released from rest at the upper end. Find the time it takes to reach the lower end.' + GE,
    r'$a=g\times\dfrac{0.45}{3.0}=%s$ m s$^{-2}$ (1M)；$3.0=\frac12(%s)t^2$ (1M)，$t=%s$ s (1A)' % (sf(a), sf(a), sf(math.sqrt(2 * Ls / a))),
    r'$a=g\times\dfrac{0.45}{3.0}=%s$ m s$^{-2}$ (1M); $3.0=\frac12(%s)t^2$ (1M), $t=%s$ s (1A)' % (sf(a), sf(a), sf(math.sqrt(2 * Ls / a)))))

m, th, s_, t = 1.5, 20, 3.0, 2.0
a = 2 * s_ / t ** 2
f = m * (g * S(th) - a)
Q.append(s(2, 3, 3,
    r'一個 1.5 kg 的方塊由靜止開始沿一個與水平成 $20^\circ$ 的粗糙斜面滑下，2.0 s 內滑了 3.0 m。求方塊所受的摩擦力。' + GZ,
    r'A 1.5 kg block starts from rest and slides down a rough incline at $20^\circ$ to the horizontal, travelling 3.0 m in 2.0 s. Find the friction on the block.' + GE,
    r'$3.0=\frac12a(2.0)^2$，$a=%s$ m s$^{-2}$ (1M)；$mg\sin20^\circ-f=ma$ (1M)，$f=%s$ N (1A)' % (sf(a), sf(f)),
    r'$3.0=\frac12a(2.0)^2$, $a=%s$ m s$^{-2}$ (1M); $mg\sin20^\circ-f=ma$ (1M), $f=%s$ N (1A)' % (sf(a), sf(f))))

m, th = 5.0, 15
Q.append(s(2, 2, 3,
    r'一個 5.0 kg 的方塊放在一個與水平成 $15^\circ$ 的光滑斜面上，由一個水平力 $F$ 推住而保持靜止。求 $F$。' + GZ,
    r'A 5.0 kg block on a smooth incline at $15^\circ$ to the horizontal is held at rest by a horizontal force $F$. Find $F$.' + GE,
    r'沿斜面：$F\cos15^\circ=mg\sin15^\circ$ (1M)，$F=mg\tan15^\circ=%s$ N (1A)' % sf(m * g * Tn(th)),
    r'Along the incline: $F\cos15^\circ=mg\sin15^\circ$ (1M), $F=mg\tan15^\circ=%s$ N (1A)' % sf(m * g * Tn(th))))

m, th, al = 8.0, 10, 15
T_ = m * g * S(th) / C(al)
Q.append(s(2, 2, 3,
    r'一條與雪坡成 $15^\circ$ 的繩把一架 8.0 kg 的雪橇沿一個與水平成 $10^\circ$ 的光滑雪坡以勻速拉上。求繩的張力。' + GZ,
    r'A rope at $15^\circ$ to a snow slope pulls an 8.0 kg sledge up a smooth slope inclined at $10^\circ$ to the horizontal at constant speed. Find the tension in the rope.' + GE,
    r'$T\cos15^\circ=mg\sin10^\circ$ (1M)，$T=%s$ N (1A)' % sf(T_),
    r'$T\cos15^\circ=mg\sin10^\circ$ (1M), $T=%s$ N (1A)' % sf(T_)))

m, th, a = 1.0, 6, 1.6
f = m * (a - g * S(th))
Q.append(s(2, 2, 3,
    r'一輛 1.0 kg 的小車被推上一條與水平成 $6^\circ$ 的斜道，離手後沿斜道向上運動時以 1.6 m s$^{-2}$ 減速。求小車所受的阻力。' + GZ,
    r'A 1.0 kg trolley is pushed up a ramp inclined at $6^\circ$ to the horizontal. After leaving the hand it moves up the ramp with a deceleration of 1.6 m s$^{-2}$. Find the resistive force on the trolley.' + GE,
    r'$mg\sin6^\circ+f=ma$ (1M)，$f=1.0(1.6-9.81\sin6^\circ)=%s$ N (1A)' % sf(f),
    r'$mg\sin6^\circ+f=ma$ (1M), $f=1.0(1.6-9.81\sin6^\circ)=%s$ N (1A)' % sf(f)))

m, th, F = 0.60, 30, 4.0
f = m * g * S(th) + F
Q.append(s(2, 2, 3,
    r'一個 0.60 kg 的方塊放在一個與水平成 $30^\circ$ 的粗糙斜面上。一個與斜面平行、沿斜面向下的 4.0 N 的力作用在方塊上，方塊仍然靜止。求摩擦力的大小和方向。' + GZ,
    r'A 0.60 kg block is placed on a rough incline at $30^\circ$ to the horizontal. A force of 4.0 N parallel to and down the incline acts on the block, and the block remains at rest. Find the magnitude and direction of the friction.' + GE,
    r'$f=mg\sin30^\circ+4.0$ (1M) $=%s$ N，沿斜面向上 (1A)' % sf(f),
    r'$f=mg\sin30^\circ+4.0$ (1M) $=%s$ N, up the incline (1A)' % sf(f)))

# ---------- 難（4） ----------
m, th, u, f = 0.50, 35, 3.0, 1.0
a = g * S(th) + f / m
Q.append(s(3, 3, 4,
    r'一個 0.50 kg 的方塊以 3.0 m s$^{-1}$ 的初速沿一個與水平成 $35^\circ$ 的粗糙斜面向上滑。方塊滑動時的摩擦力為 1.0 N，方塊與斜面之間的最大摩擦力亦為 1.0 N。求方塊向上滑行的時間，並判斷它到達最高點後會否滑下。' + GZ,
    r'A 0.50 kg block is projected up a rough incline at $35^\circ$ to the horizontal with an initial speed of 3.0 m s$^{-1}$. The friction while sliding is 1.0 N, and the maximum friction between the block and the incline is also 1.0 N. Find the time for which the block slides up, and decide whether it slides back down after reaching its highest point.' + GE,
    r'$a=g\sin35^\circ+\dfrac{1.0}{0.50}=%s$ m s$^{-2}$ (1M)；$t=\dfrac{3.0}{%s}=%s$ s (1A)；$mg\sin35^\circ=%s$ N $>1.0$ N，會滑下 (1)' % (sf(a), sf(a), sf(u / a), sf(m * g * S(th))),
    r'$a=g\sin35^\circ+\dfrac{1.0}{0.50}=%s$ m s$^{-2}$ (1M); $t=\dfrac{3.0}{%s}=%s$ s (1A); $mg\sin35^\circ=%s$ N $>1.0$ N, so it slides back down (1)' % (sf(a), sf(a), sf(u / a), sf(m * g * S(th)))))

hgt = 2.0
ta = math.sqrt(2 * (hgt / S(25)) / (g * S(25)))
tb = math.sqrt(2 * (hgt / S(50)) / (g * S(50)))
Q.append(s(3, 3, 4,
    r'兩個光滑斜面的高度都是 2.0 m，分別與水平成 $25^\circ$ 和 $50^\circ$。兩個方塊分別在頂端由靜止釋放。求兩個方塊滑到底部所需時間的差。' + GZ,
    r'Two smooth inclines both have a height of 2.0 m and make $25^\circ$ and $50^\circ$ with the horizontal respectively. A block is released from rest at the top of each. Find the difference between the times taken by the two blocks to reach the bottom.' + GE,
    r'斜面長 $s=\dfrac{2.0}{\sin\theta}$，$a=g\sin\theta$，$t=\sqrt{\dfrac{2s}{a}}$ (1M)；$t_{25}=%s$ s，$t_{50}=%s$ s (1M)；差 $=%s$ s (1A)' % (sf(ta), sf(tb), sf(ta - tb)),
    r'Slope length $s=\dfrac{2.0}{\sin\theta}$, $a=g\sin\theta$, $t=\sqrt{\dfrac{2s}{a}}$ (1M); $t_{25}=%s$ s, $t_{50}=%s$ s (1M); difference $=%s$ s (1A)' % (sf(ta), sf(tb), sf(ta - tb))))

m, th, f = 10.0, 15, 20.0
Pp = (m * g * S(th) + f) / C(th)
Q.append(s(3, 3, 4,
    r'一個水平力 $P$ 把一個 10 kg 的箱子沿一條與水平成 $15^\circ$ 的粗糙斜道以勻速推上，箱子受到 20 N 的摩擦力。求 $P$。' + GZ,
    r'A horizontal force $P$ pushes a 10 kg box up a rough ramp inclined at $15^\circ$ to the horizontal at constant velocity. The friction on the box is 20 N. Find $P$.' + GE,
    r'沿斜道：$P\cos15^\circ=mg\sin15^\circ+20$ (1M+1M)，$P=%s$ N (1A)' % sf(Pp),
    r'Along the ramp: $P\cos15^\circ=mg\sin15^\circ+20$ (1M+1M), $P=%s$ N (1A)' % sf(Pp)))

th, ad = 30, 2.5
au = 2 * g * S(th) - ad
Q.append(s(3, 3, 4,
    r'一個方塊在一個與水平成 $30^\circ$ 的粗糙斜面上由靜止釋放，以 2.5 m s$^{-2}$ 的加速度滑下。若把這方塊沿同一斜面向上推出，它向上滑時的減速度是多少？（滑動時摩擦力的大小不變）' + GZ,
    r'A block released from rest on a rough incline at $30^\circ$ to the horizontal slides down with an acceleration of 2.5 m s$^{-2}$. If the block is instead projected up the same incline, what is its deceleration while sliding up? (The magnitude of the friction while sliding is unchanged.)' + GE,
    r'向下：$\dfrac{f}{m}=g\sin30^\circ-2.5=%s$ m s$^{-2}$ (1M)；向上：$a=g\sin30^\circ+\dfrac{f}{m}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (sf(g * S(th) - ad), sf(au)),
    r'Down: $\dfrac{f}{m}=g\sin30^\circ-2.5=%s$ m s$^{-2}$ (1M); up: $a=g\sin30^\circ+\dfrac{f}{m}$ (1M) $=%s$ m s$^{-2}$ (1A)' % (sf(g * S(th) - ad), sf(au))))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        assert q['topic'] == T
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
    sqfig = sum(1 for q in Q if q['kind'] == 'SQ' and any(x in q for x in ('fig', 'fig_zh')))
    assert sqfig >= 15, sqfig
    # 數值抽查
    assert sf(6.0 * g * S(18)) == '18.2'
    assert sf(2 * g * S(20)) == '6.71'
    assert sf(2.505) == '2.51'


_selfcheck()

if __name__ == '__main__':
    from collections import Counter
    print(Counter(q['kind'] for q in Q), Counter(q['diff'] for q in Q),
          sorted(Counter(q['answer'] for q in Q if q['kind'] == 'MC').items()),
          sum(1 for q in Q if any(x in q for x in ('fig', 'fig_zh'))))
