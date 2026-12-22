# B5 新題批次 B5-b5：斜桿、梯子與吊橋（slant）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'slant': {'zh': '斜桿、梯子與吊橋', 'en': 'Inclined rods, ladders and drawbridges'},
}
T = 'slant'

g = 9.81
D2R = math.pi / 180


def sind(a):
    return math.sin(a * D2R)


def cosd(a):
    return math.cos(a * D2R)


def tand(a):
    return math.tan(a * D2R)


def atand(x):
    return math.atan(x) / D2R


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
    """$a\\times10^{b}$（不含 $），四捨五入。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def N_(x, n=3):
    return sf(x, n) + ' N'


def NM(x, n=3):
    return sf(x, n) + ' N m'


def M_(x, n=3):
    return sf(x, n) + ' m'


def DG(x, n=3):
    return sf(x, n) + r'$^\circ$'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'


def fig(*parts):
    return PIC + ''.join(parts) + END


def pol(p, ang, r):
    return (p[0] + r * cosd(ang), p[1] + r * sind(ang))


def lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def ground(x1, x2, y=0.0):
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def wall(x, y1, y2, side='left'):
    """豎直牆；side='left' 斜線畫在牆左邊。"""
    k = -1 if side == 'left' else 1
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)
    y = y1 + 0.1
    while y <= y2 + 1e-9:
        s += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x + 0.15 * k, y - 0.15)
        y += 0.25
    return s


def bar(p, q, w='2.6pt'):
    return r'\draw[line width=%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (w, p[0], p[1], q[0], q[1])


def lad(p, q):
    """梯子：兩條邊框加橫檔。"""
    dx, dy = q[0] - p[0], q[1] - p[1]
    Ln = math.hypot(dx, dy)
    nx, ny = -dy / Ln * 0.1, dx / Ln * 0.1
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        p[0] + nx, p[1] + ny, q[0] + nx, q[1] + ny, p[0] - nx, p[1] - ny, q[0] - nx, q[1] - ny)
    k = 1
    while k * 0.4 < Ln - 0.15:
        t = k * 0.4 / Ln
        c = lerp(p, q, t)
        s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (c[0] + nx, c[1] + ny, c[0] - nx, c[1] - ny)
        k += 1
    return s


def line(p, q, opt='thick'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, p[0], p[1], q[0], q[1])


def hinge(p, lab=None, pos='below'):
    s = r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.09);' % p
    if lab:
        s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, p[0], p[1], lab)
    return s


def dot(p, lab=None, pos='below left'):
    s = r'\fill (%.3f,%.3f) circle (1.8pt);' % p
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, p[0], p[1], lab)
    return s


def txt(p, t, pos='above', extra=''):
    return r'\node[%s,inner sep=2pt%s] at (%.3f,%.3f) {%s};' % (pos, extra, p[0], p[1], t)


def force(p, ang, ln, lab=None, pos=None, into=False):
    """力箭咀。into=False：由 p 出發指向 ang；into=True：箭咀指向 p，箭尾在 p 的 ang 方向。"""
    q = pol(p, ang, ln)
    if pos is None:
        c, s_ = cosd(ang), sind(ang)
        if abs(s_) >= abs(c):
            pos = 'above' if s_ > 0 else 'below'
        else:
            pos = 'right' if c > 0 else 'left'
    if into:
        r = r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (q[0], q[1], p[0], p[1])
    else:
        r = r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (p[0], p[1], q[0], q[1])
    if lab:
        r += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, q[0], q[1], lab)
    return r


def angarc(c, a1, a2, r, lab, lr=None):
    lr = lr or r + 0.3
    am = (a1 + a2) / 2
    return (r'\draw (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (c[0] + r * cosd(a1), c[1] + r * sind(a1), a1, a2, r) +
            r'\node at (%.3f,%.3f) {%s};' % (c[0] + lr * cosd(am), c[1] + lr * sind(am), lab))


def rightang(c, a1, s=0.22):
    """直角記號：c 點，兩邊方向 a1 及 a1+90。"""
    p1 = pol(c, a1, s)
    p2 = pol(p1, a1 + 90, s)
    p3 = pol(c, a1 + 90, s)
    return r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (p1[0], p1[1], p2[0], p2[1], p3[0], p3[1])


def dim(p, q, lab, off=0.45, pos=None):
    """平行於 pq 的尺寸線，向左法線方向偏移 off（負數向右）。"""
    dx, dy = q[0] - p[0], q[1] - p[1]
    Ln = math.hypot(dx, dy)
    nx, ny = -dy / Ln, dx / Ln
    a = (p[0] + nx * off, p[1] + ny * off)
    b = (q[0] + nx * off, q[1] + ny * off)
    if pos is None:
        if abs(nx) > abs(ny):
            pos = 'left' if nx * off < 0 else 'right'
        else:
            pos = 'below' if ny * off < 0 else 'above'
    e = 0.12 if off > 0 else -0.12
    s = r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        p[0] + nx * 0.08 * (1 if off > 0 else -1), p[1] + ny * 0.08 * (1 if off > 0 else -1), a[0] + nx * e, a[1] + ny * e,
        q[0] + nx * 0.08 * (1 if off > 0 else -1), q[1] + ny * 0.08 * (1 if off > 0 else -1), b[0] + nx * e, b[1] + ny * e)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (
        a[0], a[1], b[0], b[1], pos, lab)
    return s


def hang(p, drop, lab, w=0.9, h=0.45):
    """由 p 點以繩掛一個重物（方盒），盒內寫 lab。"""
    s = r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (p[0], p[1], p[0], p[1] - drop)
    s += r'\filldraw[fill=gray!20,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (
        p[0] - w / 2, p[1] - drop, p[0] + w / 2, p[1] - drop - h)
    s += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (p[0], p[1] - drop - h / 2, lab)
    return s


def pulley(p):
    return r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.12);' % p


# ---- 梯子 ----
def ladder(th, Ld=4.0, A='A', B='B', alab=None, Llab=None, person=None, forces=(), xdim=None, hdim=None,
           top_load=None, foot_rope=None, wallgap=0.0):
    """梯腳 A 在原點，靠右邊的光滑牆。forces：'W','P','N','f' 的標籤 dict。person：(沿梯比例, 標籤)。"""
    Bp = pol((0, 0), th, Ld)
    xw = Bp[0] + wallgap
    s = ground(-1.3 if forces else -0.7, xw + 0.15, 0)
    s += wall(xw, 0, Bp[1] + 0.7, 'right')
    s += r'\begin{scope}\clip (-2,0) rectangle (%.3f,%.3f);' % (xw, Bp[1] + 1) + lad(pol((0, 0), th, -0.3), pol(Bp, th, 0.3)) + r'\end{scope}'
    s += txt((0, 0), A, 'below right', ',yshift=-1pt')
    s += txt(Bp, B, 'above left', ',yshift=2pt')
    if alab:
        s += angarc((0, 0), 0, th, 0.6, alab, 0.95)
    if Llab:
        s += dim((0, 0), Bp, Llab, 0.45)
    f = dict(forces)
    if 'W' in f:
        m = lerp((0, 0), Bp, 0.5)
        s += dot(m) + force(m, -90, 0.8, f['W'], 'right')
    if 'P' in f:
        s += force(Bp, 180, 1.0, f['P'], 'left')
    if 'N' in f:
        s += force((0, 0), 90, 1.0, f['N'], 'left')
    if 'f' in f:
        s += force((0, 0), 180, 1.0, f['f'], 'above', into=True)
    if person:
        t, lb = person[:2]
        m = lerp((0, 0), Bp, t)
        s += dot(m) + force(m, -90, 0.8, lb, person[2] if len(person) > 2 else 'below')
    if top_load:
        s += hang(pol(Bp, th + 180, 0.55), 0.35, top_load, 0.55, 0.36)
    if xdim:
        s += dim((0, -0.5), (xw, -0.5), xdim, -0.25)
    if hdim:
        s += dim((xw + 0.4, 0), (xw + 0.4, Bp[1]), hdim, -0.15)
    if foot_rope:
        s += line((0.02, 0.12), (xw, 0.12), 'thick')
        s += txt((xw * 0.8, 0.12), foot_rope, 'above')
    return s


# ---- 吊橋 ----
def bridge(alpha, Ld, A='A', C='C', mode='tower', phi=None, yD=None, phlab=None, alab=None, Llab=None, Wlab=None,
           car=None, Hlab=None, tower_extra=0.6, Tlab=None):
    """鉸鏈 A 在原點，左邊是城樓（豎直牆）。mode：'tower'（鏈連到城樓 D，給 phi 或 yD）、'h' 水平、'v' 豎直、'perp' 與橋垂直。"""
    Cp = pol((0, 0), alpha, Ld)
    s = ''
    if mode == 'tower':
        if yD is None:
            # 由 C 出發，與橋成 phi（向城樓方向上斜）
            dirang = 180 + alpha - phi
            tt = -Cp[0] / cosd(dirang)
            yD = Cp[1] + tt * sind(dirang)
        D = (0, yD)
        top = max(yD, Cp[1]) + tower_extra
    else:
        top = Cp[1] + tower_extra + 0.5
    s += ground(-1.2, 0, 0) + wall(0, 0, top, 'left')
    s += bar((0, 0), Cp, '3.2pt')
    s += hinge((0, 0)) + txt((0, 0), A, 'below right', ',yshift=-2pt')
    s += txt(Cp, C, 'below right' if alpha < 30 else 'right', ',yshift=-2pt' if alpha < 30 else '')
    if mode == 'tower':
        s += line(Cp, D, 'thick,densely dashed') if False else line(Cp, D, 'thick')
        s += dot(D) + txt(D, 'D', 'above right')
        if phlab:
            a_ch = math.degrees(math.atan2(D[1] - Cp[1], D[0] - Cp[0]))
            s += angarc(Cp, a_ch, 180 + alpha, 0.65, phlab, 1.0)
        if Tlab:
            m = lerp(Cp, D, 0.5)
            s += txt(m, Tlab, 'above right')
    elif mode == 'h':
        s += line(Cp, (0, Cp[1]))
        if Tlab:
            s += txt(lerp(Cp, (0, Cp[1]), 0.5), Tlab, 'above')
    elif mode == 'v':
        q = (Cp[0], Cp[1] + 1.6)
        s += line(Cp, q) + pulley(q)
        if Tlab:
            s += txt(lerp(Cp, q, 0.5), Tlab, 'right')
    elif mode == 'perp':
        q = pol(Cp, alpha + 90, 1.5)
        s += line(Cp, q) + pulley(q) + rightang(Cp, alpha + 90 + 90)
        if Tlab:
            s += txt(lerp(Cp, q, 0.6), Tlab, 'right')
    if alab:
        s += r'\draw[dashed,gray] (0,0) -- (%.3f,0);' % (Ld * 0.45)
        s += angarc((0, 0), 0, alpha, 0.75, alab, 1.1)
    if Llab:
        s += dim((0, 0), Cp, Llab, (-1.35 if Wlab else -0.45) if alpha == 0 else -0.5)
    if Wlab:
        m = lerp((0, 0), Cp, 0.5)
        s += dot(m) + force(m, -90, 0.8, Wlab, 'right')
    if car:
        t, lb = car
        m = lerp((0, 0), Cp, t)
        s += r'\filldraw[fill=gray!30,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (m[0] - 0.35, 0.06, m[0] + 0.35, 0.42)
        s += txt((m[0], 0.42), lb, 'above')
    if Hlab and mode == 'tower':
        s += dim((0, 0), (0, yD), Hlab, 0.55)
    return s


# ---- 牆上水平桿（招牌架） ----
def bracket(Ld, ta, phi=None, yD=None, phlab=None, loads=(), O='O', E='E', Llab=None, dims=(), Wlab=None,
            strut=False, rodW_t=0.5):
    """鉸鏈 O 在原點，牆在左。纜索由桿上 ta*Ld 處連到牆上 D（strut=True：撐桿由牆下方頂住）。loads：(比例, 文字)。"""
    Ep = (ta * Ld, 0)
    if yD is None:
        yD = Ep[0] * tand(phi) * (-1 if strut else 1)
    D = (0, yD)
    s = wall(0, min(-1.4, yD - 0.5), max(0.8, yD + 0.5), 'left')
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0,-0.07) rectangle (%.3f,0.07);' % Ld
    s += hinge((0, 0)) + txt((0, 0.08), O, 'above right')
    if strut:
        s += bar(D, Ep, '2.2pt') + hinge(D) + hinge(Ep)
    else:
        s += line(Ep, D) + dot(D)
    s += txt(D, 'D', 'below right' if strut else 'above right')
    if E:
        s += txt(Ep, E, 'above right' if not strut else 'above')
    if phlab:
        if strut:
            a_ch = math.degrees(math.atan2(D[1] - Ep[1], D[0] - Ep[0]))
            s += angarc(Ep, 180, a_ch + 360 if a_ch < 0 else a_ch, 0.6, phlab, 0.95)
        else:
            a_ch = math.degrees(math.atan2(D[1] - Ep[1], D[0] - Ep[0]))
            s += angarc(Ep, a_ch, 180, 0.6, phlab, 0.95)
    for t, lb in loads:
        s += hang((t * Ld, -0.07), 0.45, lb)
    if Wlab:
        m = (Ld * rodW_t, 0)
        s += dot(m) + force(m, -90, 0.8, Wlab, 'left')
    for d in dims:
        s += dim((d[0], d[3]), (d[1], d[3]), d[2], 0.0001 if len(d) < 5 else d[4], 'above' if len(d) < 6 else d[5])
    return s


def hdim(x1, x2, y, lab, pos='above'):
    return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y - 0.12, x1, y + 0.12, x2, y - 0.12, x2, y + 0.12) +
            r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab))


def vdim(x, y1, y2, lab, pos='right'):
    return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.12, y1, x + 0.12, y1, x - 0.12, y2, x + 0.12, y2) +
            r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x, y1, x, y2, pos, lab))


# ---- 斜桿（底部 O 以鉸鏈連地面） ----
def tilt(alpha, Ld, O='O', E='X', alab=None, Llab=None, base='ground', rodw='2.8pt', gl=-0.9, gr=None):
    """回傳 (圖碼, 頂端座標)。"""
    Ep = pol((0, 0), alpha, Ld)
    gr = gr if gr is not None else max(Ep[0], 0) + 0.8
    s = ''
    if base == 'ground':
        s += ground(gl, gr, 0)
    s += bar((0, 0), Ep, rodw) + hinge((0, 0)) + txt((0, 0), O, 'below right' if alpha < 90 else 'below left', ',yshift=-2pt')
    if E:
        s += txt(Ep, E, 'above right' if alpha < 80 else 'above left')
    if alab:
        s += angarc((0, 0), 0, alpha, 0.7, alab, 1.05)
    if Llab:
        s += dim((0, 0), Ep, Llab, 0.45)
    return s, Ep


def table(rows, cw=1.3, hw=2.8, rh=0.62):
    """rows: [(標題, [值...]), ...]。"""
    ncol = len(rows[0][1]) + 1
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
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


Q = []

# =====================================================================
# MC 50 題
# =====================================================================

# ---------- 梯子 ----------
# M1 易：梯子重量對梯腳的力矩
Lq, Wq, th = 4.4, 200, 55
M = Wq * Lq / 2 * cosd(th)
Q.append(mc(1,
    r'一把長 4.4 m、重 200 N 的均勻梯子 AB 靠在光滑的豎直牆上，梯腳 A 放在粗糙的水平地面上，梯子與地面成 55$^\circ$，如圖所示。梯子的重量對 A 的力矩是多少？',
    r'A uniform ladder AB of length 4.4 m and weight 200 N leans against a smooth vertical wall with its foot A on rough horizontal ground. The ladder makes 55$^\circ$ with the ground, as shown. What is the moment of the weight of the ladder about A?',
    NM(M), [NM(Wq * Lq / 2 * sind(th)), NM(Wq * Lq / 2), NM(Wq * Lq * cosd(th))], 'B',
    r'重量作用於中點，力臂是 A 至中點的水平距離 $=2.2\cos55^\circ$ m。力矩 $=200\times2.2\cos55^\circ=%s$ N m。%s N m：誤用 $\sin55^\circ$（那是中點的高度）；440 N m：把沿梯的距離當作力臂；%s N m：把重量放在梯頂 B。' % (sf(M), sf(Wq * Lq / 2 * sind(th)), sf(Wq * Lq * cosd(th))),
    r'The weight acts at the mid-point, so its moment arm is the horizontal distance from A to the mid-point, $2.2\cos55^\circ$ m. Moment $=200\times2.2\cos55^\circ=%s$ N m. %s N m: $\sin55^\circ$ used (that is the height of the mid-point); 440 N m: the distance along the ladder taken as the moment arm; %s N m: the weight placed at the top B.' % (sf(M), sf(Wq * Lq / 2 * sind(th)), sf(Wq * Lq * cosd(th))),
    fig=fig(ladder(th, 4.0, alab=r'55$^\circ$', Llab='4.4 m', forces={'W': '200 N'}))))

# M2 易：牆的作用力的力臂
Lq, th = 5.0, 70
Q.append(mc(1,
    r'一把長 5.0 m 的梯子 AB 靠在光滑的豎直牆上，與水平地面成 70$^\circ$。牆對梯頂 B 的作用力 $P$ 是水平的，如圖所示。$P$ 對梯腳 A 的力臂是多少？',
    r'A ladder AB of length 5.0 m leans against a smooth vertical wall, making 70$^\circ$ with the horizontal ground. The force $P$ exerted by the wall on the top B is horizontal, as shown. What is the moment arm of $P$ about the foot A?',
    M_(Lq * sind(th)), [M_(Lq * cosd(th)), M_(Lq, 2), M_(Lq / 2 * sind(th))], 'C',
    r'$P$ 是水平的，力臂是 A 至 $P$ 的作用線的垂直距離，即 B 的高度 $=5.0\sin70^\circ=%s$ m。%s m：誤用 $\cos70^\circ$（那是 A 至牆的距離）；5.0 m：用了梯長；%s m：誤把 $P$ 當作在中點。' % (sf(Lq * sind(th)), sf(Lq * cosd(th)), sf(Lq / 2 * sind(th))),
    r'$P$ is horizontal, so its moment arm is the perpendicular distance from A to its line of action, i.e. the height of B $=5.0\sin70^\circ=%s$ m. %s m: $\cos70^\circ$ used (that is the distance from A to the wall); 5.0 m: the ladder length used; %s m: $P$ wrongly taken to act at the mid-point.' % (sf(Lq * sind(th)), sf(Lq * cosd(th)), sf(Lq / 2 * sind(th))),
    fig=fig(ladder(th, 4.0, alab=r'70$^\circ$', Llab='5.0 m', forces={'P': '$P$'}))))

# M3 易：光滑牆的作用力方向
Q.append(mc(1,
    r'一把梯子靠在光滑的豎直牆上，梯腳放在粗糙的地面上。牆對梯頂的作用力是甚麼方向？',
    r'A ladder leans against a smooth vertical wall with its foot on rough ground. What is the direction of the force exerted by the wall on the top of the ladder?',
    ('水平，垂直於牆並離開牆', 'horizontal, perpendicular to the wall and away from it'),
    [('豎直向上', 'vertically upwards'),
     ('沿梯子向下', 'along the ladder, downwards'),
     ('與梯子垂直', 'perpendicular to the ladder')], 'A',
    r'牆是光滑的，不能提供摩擦力（沿牆的豎直力），只有垂直於牆面的法向力，所以作用力水平並離開牆。「豎直向上」是把牆當作粗糙；「與梯子垂直」是混淆了牆面與梯子的方向。',
    r'The wall is smooth, so it cannot exert friction (a vertical force along the wall); it only exerts a normal force perpendicular to its surface, i.e. horizontal and away from the wall. "Vertically upwards" treats the wall as rough; "perpendicular to the ladder" confuses the wall surface with the ladder.'))

# M4 易：為何對梯腳取力矩
Q.append(mc(1,
    r'計算靠在光滑牆上的梯子所受的力時，學生通常對梯腳取力矩。這樣做的主要原因是甚麼？',
    r'When finding the forces on a ladder leaning against a smooth wall, students usually take moments about the foot of the ladder. What is the main reason for this?',
    ('地面的法向力和摩擦力都穿過梯腳，對梯腳的力矩為零，方程中只餘一個未知力', 'the normal force and the friction from the ground both pass through the foot, so their moments are zero and only one unknown force is left'),
    [('梯子的重量作用於梯腳', 'the weight of the ladder acts at the foot'),
     ('牆的作用力對梯腳的力矩為零', 'the force from the wall has zero moment about the foot'),
     ('梯腳是梯子的重心', 'the foot is the centre of gravity of the ladder')], 'D',
    r'梯腳受地面兩個未知力（法向力 $N$ 及摩擦力 $f$），它們穿過梯腳，對梯腳沒有力矩，於是力矩方程只含牆的作用力一個未知量。重量作用於中點，不是梯腳；牆的作用力對梯腳有力矩（力臂是梯頂高度）。',
    r'The foot experiences two unknown forces from the ground (normal force $N$ and friction $f$). Both pass through the foot and have no moment about it, so the moment equation contains only one unknown, the wall force. The weight acts at the mid-point, not the foot; the wall force does have a moment about the foot (its arm is the height of the top).'))

# M5 中：求牆的作用力
Lq, Wq, th = 6.0, 240, 65
Pw = Wq / 2 / tand(th)
Q.append(mc(2,
    r'一把長 6.0 m、重 240 N 的均勻梯子靠在光滑的豎直牆上，梯腳放在粗糙的地面上，梯子與地面成 65$^\circ$。牆對梯子的作用力是多少？',
    r'A uniform ladder of length 6.0 m and weight 240 N leans against a smooth vertical wall with its foot on rough ground. The ladder makes 65$^\circ$ with the ground. What is the force exerted by the wall on the ladder?',
    N_(Pw), [N_(Wq / 2 * tand(th)), N_(Wq / tand(th)), N_(Wq / 2 / sind(th))], 'B',
    r'對梯腳取力矩：$P(6.0\sin65^\circ)=240(3.0\cos65^\circ)$，$P=\dfrac{120}{\tan65^\circ}=%s$ N。%s N：把 tan 倒轉了；%s N：把重量放在梯頂（漏了 $\frac12$）；%s N：重量的力臂漏了 $\cos65^\circ$（用了 3.0 m）。' % (sf(Pw), sf(Wq / 2 * tand(th)), sf(Wq / tand(th)), sf(Wq / 2 / sind(th))),
    r'Moments about the foot: $P(6.0\sin65^\circ)=240(3.0\cos65^\circ)$, $P=\dfrac{120}{\tan65^\circ}=%s$ N. %s N: tan inverted; %s N: the weight placed at the top (factor $\frac12$ missed); %s N: $\cos65^\circ$ omitted from the weight’s arm (3.0 m used).' % (sf(Pw), sf(Wq / 2 * tand(th)), sf(Wq / tand(th)), sf(Wq / 2 / sind(th))),
    fig=fig(ladder(th, 4.0, alab=r'65$^\circ$', Llab='6.0 m'))))

# M6 中：有人站在梯上，求摩擦力
Lq, Wq, th, w, dq = 5.0, 300, 60, 600, 3.0
Pw = (Wq * Lq / 2 * cosd(th) + w * dq * cosd(th)) / (Lq * sind(th))
Q.append(mc(2,
    r'一把長 5.0 m、重 300 N 的均勻梯子 AB 靠在光滑的豎直牆上，與粗糙的水平地面成 60$^\circ$。一名重 600 N 的工人站在梯上，與 A 沿梯子相距 3.0 m，如圖所示。地面對梯腳 A 的摩擦力是多少？',
    r'A uniform ladder AB of length 5.0 m and weight 300 N leans against a smooth vertical wall, making 60$^\circ$ with the rough horizontal ground. A worker of weight 600 N stands on the ladder 3.0 m from A measured along the ladder, as shown. What is the friction exerted by the ground on the foot A?',
    N_(Pw), [N_(Wq + w), N_(Wq * Lq / 2 * cosd(th) / (Lq * sind(th))), N_((Wq * Lq / 2 * sind(th) + w * dq * sind(th)) / (Lq * cosd(th)))], 'C',
    r'對 A 取力矩：$P(5.0\sin60^\circ)=300(2.5\cos60^\circ)+600(3.0\cos60^\circ)$，$P=%s$ N。水平方向合力為零，摩擦力 $f=P=%s$ N。900 N 是地面的法向力；%s N：漏了工人；%s N：sin 與 cos 對調。' % (sf(Pw), sf(Pw), sf(Wq * Lq / 2 * cosd(th) / (Lq * sind(th))), sf((Wq * Lq / 2 * sind(th) + w * dq * sind(th)) / (Lq * cosd(th)))),
    r'Moments about A: $P(5.0\sin60^\circ)=300(2.5\cos60^\circ)+600(3.0\cos60^\circ)$, $P=%s$ N. Horizontal forces balance, so friction $f=P=%s$ N. 900 N is the normal force from the ground; %s N: the worker omitted; %s N: sin and cos swapped.' % (sf(Pw), sf(Pw), sf(Wq * Lq / 2 * cosd(th) / (Lq * sind(th))), sf((Wq * Lq / 2 * sind(th) + w * dq * sind(th)) / (Lq * cosd(th)))),
    fig=fig(ladder(th, 4.0, alab=r'60$^\circ$', Llab='5.0 m', person=(0.6, '600 N')))))

# M7 易：地面的法向力
Q.append(mc(1,
    r'一把重 250 N 的均勻梯子靠在光滑的豎直牆上，梯腳放在粗糙的地面上。一名重 650 N 的人站在梯上。地面對梯腳的法向力是多少？',
    r'A uniform ladder of weight 250 N leans against a smooth vertical wall with its foot on rough ground. A man of weight 650 N stands on the ladder. What is the normal force exerted by the ground on the foot of the ladder?',
    ('900 N', '900 N'), [('650 N', '650 N'), ('450 N', '450 N'), ('須知道人在梯上的位置才能計算', 'it cannot be found without knowing where the man stands')], 'D',
    r'光滑的牆只提供水平力，所以豎直方向只有地面的法向力向上，與兩個重量平衡：$N=250+650=900$ N，與人站的位置無關。450 N 是誤把總重量平分給牆和地面。',
    r'The smooth wall exerts only a horizontal force, so vertically only the normal force from the ground acts upwards and balances both weights: $N=250+650=900$ N, whatever the man’s position. 450 N wrongly shares the total weight between the wall and the ground.'))

# M8 中：用尺寸計算（不給角度）
Wq, xq, hq = 200, 1.4, 4.8
Pw = Wq * (xq / 2) / hq
Q.append(mc(2,
    r'一把重 200 N 的均勻梯子 AB 靠在光滑的豎直牆上。梯腳 A 與牆相距 1.4 m，梯頂 B 離地 4.8 m，如圖所示。牆對梯子的作用力是多少？',
    r'A uniform ladder AB of weight 200 N leans against a smooth vertical wall. The foot A is 1.4 m from the wall and the top B is 4.8 m above the ground, as shown. What is the force exerted by the wall on the ladder?',
    N_(Pw), [N_(Wq * (hq / 2) / xq), N_(Wq * xq / hq), N_(Wq * (xq / 2) / 5.0)], 'A',
    r'重量的力臂是 A 至中點的水平距離 0.70 m，牆的作用力（水平）的力臂是 B 的高度 4.8 m：$P\times4.8=200\times0.70$，$P=%s$ N。%s N：兩個力臂對調；%s N：重量的力臂用了 1.4 m（漏了一半）；%s N：$P$ 的力臂誤用梯長 5.0 m。' % (sf(Pw), sf(Wq * (hq / 2) / xq), sf(Wq * xq / hq), sf(Wq * (xq / 2) / 5.0)),
    r'The moment arm of the weight is the horizontal distance from A to the mid-point, 0.70 m; that of the horizontal wall force is the height of B, 4.8 m: $P\times4.8=200\times0.70$, $P=%s$ N. %s N: the two arms swapped; %s N: 1.4 m used for the weight’s arm (half missed); %s N: the ladder length 5.0 m used as the arm of $P$.' % (sf(Pw), sf(Wq * (hq / 2) / xq), sf(Wq * xq / hq), sf(Wq * (xq / 2) / 5.0)),
    fig=fig(ladder(atand(hq / xq), 4.0, xdim='1.4 m', hdim='4.8 m'))))

# M9 中：工人向上爬，判斷
Q.append(mc(2,
    r'一名工人沿一把靠在光滑豎直牆上的梯子慢慢向上爬，梯子保持靜止。在他向上爬的過程中，下列哪些量會增加？' + r'\\' +
    r'(1) 牆對梯子的作用力' + r'\\' + r'(2) 地面對梯腳的摩擦力' + r'\\' + r'(3) 地面對梯腳的法向力',
    r'A worker climbs slowly up a ladder which leans against a smooth vertical wall. The ladder remains at rest. Which of the following quantities increase as he climbs up?' + r'\\' +
    r'(1) the force exerted by the wall on the ladder' + r'\\' + r'(2) the friction exerted by the ground on the foot' + r'\\' + r'(3) the normal force exerted by the ground on the foot',
    st('12'), [st('1'), st('23'), st('123')], 'B',
    r'(1) 對：工人重量對梯腳的力臂（水平距離）增加，牆的作用力須提供更大的力矩。(2) 對：水平方向 $f=P$，所以摩擦力亦增加。(3) 錯：法向力等於梯子和工人的總重量，不變。',
    r'(1) True: the moment arm (horizontal distance) of the worker’s weight about the foot increases, so the wall force must provide a larger moment. (2) True: horizontally $f=P$, so friction also increases. (3) False: the normal force equals the total weight of ladder and worker, which is unchanged.'))

# M10 中：梯子較陡
Q.append(mc(2,
    r'一把均勻梯子靠在光滑的豎直牆上，梯腳放在粗糙的地面上。若把梯子放得較陡（與地面所成的角度較大），下列哪些敘述正確？' + r'\\' +
    r'(1) 梯子重量對梯腳的力臂減少。' + r'\\' + r'(2) 牆的作用力對梯腳的力臂增加。' + r'\\' + r'(3) 梯腳所需的摩擦力減少。',
    r'A uniform ladder leans against a smooth vertical wall with its foot on rough ground. If the ladder is placed more steeply (at a larger angle to the ground), which of the following statements are correct?' + r'\\' +
    r'(1) The moment arm of the weight of the ladder about the foot decreases.' + r'\\' + r'(2) The moment arm of the wall force about the foot increases.' + r'\\' + r'(3) The friction needed at the foot decreases.',
    st('123'), [st('12'), st('13'), st('3')], 'D',
    r'設梯長 $L$、角度 $\theta$。(1) 重量的力臂 $\frac{L}{2}\cos\theta$ 隨 $\theta$ 增加而減少，對。(2) 牆的作用力的力臂 $L\sin\theta$ 增加，對。(3) $f=P=\dfrac{W}{2\tan\theta}$ 減少，對。',
    r'Let the ladder length be $L$ and the angle $\theta$. (1) The arm of the weight, $\frac{L}{2}\cos\theta$, decreases as $\theta$ increases: true. (2) The arm of the wall force, $L\sin\theta$, increases: true. (3) $f=P=\dfrac{W}{2\tan\theta}$ decreases: true.'))

# M11 難：最多可爬多遠
Lq, Wq, th, w, fm = 6.0, 200, 60, 700, 250
dq = (fm * Lq * sind(th) - Wq * Lq / 2 * cosd(th)) / (w * cosd(th))
d_sw = (fm * Lq * cosd(th) - Wq * Lq / 2 * sind(th)) / (w * sind(th))
d_noW = fm * Lq * sind(th) / (w * cosd(th))
Q.append(mc(3,
    r'一把長 6.0 m、重 200 N 的均勻梯子靠在光滑的豎直牆上，與地面成 60$^\circ$。地面對梯腳的摩擦力最大只可達 250 N。一名重 700 N 的人沿梯子向上爬。他沿梯子最多可爬離梯腳多遠，梯子才不會滑動？',
    r'A uniform ladder of length 6.0 m and weight 200 N leans against a smooth vertical wall at 60$^\circ$ to the ground. The friction on the foot of the ladder can be at most 250 N. A man of weight 700 N climbs up the ladder. How far along the ladder from the foot can he climb before the ladder slips?',
    M_(dq), [M_(d_sw), M_(d_noW), M_(dq * cosd(th))], 'A',
    r'將要滑動時 $P=f=250$ N。對梯腳取力矩：$250(6.0\sin60^\circ)=200(3.0\cos60^\circ)+700d\cos60^\circ$，$%s=300+350d$，$d=%s$ m。%s m：sin 與 cos 對調；%s m：漏了梯子的重量；%s m：求得的是水平距離 $d\cos60^\circ$，不是沿梯子的距離。' % (sf(fm * Lq * sind(th), 4), sf(dq), sf(d_sw), sf(d_noW), sf(dq * cosd(th))),
    r'On the point of slipping $P=f=250$ N. Moments about the foot: $250(6.0\sin60^\circ)=200(3.0\cos60^\circ)+700d\cos60^\circ$, $%s=300+350d$, $d=%s$ m. %s m: sin and cos swapped; %s m: the weight of the ladder omitted; %s m: the horizontal distance $d\cos60^\circ$ found instead of the distance along the ladder.' % (sf(fm * Lq * sind(th), 4), sf(dq), sf(d_sw), sf(d_noW), sf(dq * cosd(th)))))

# M12 難：地面作用力的合力
Wq, th = 150, 70
Pw = Wq / 2 / tand(th)
R = math.hypot(Wq, Pw)
Q.append(mc(3,
    r'一把重 150 N 的均勻梯子靠在光滑的豎直牆上，與粗糙的水平地面成 70$^\circ$。地面對梯腳的總作用力（法向力與摩擦力的合力）的大小是多少？',
    r'A uniform ladder of weight 150 N leans against a smooth vertical wall at 70$^\circ$ to the rough horizontal ground. What is the magnitude of the total force (resultant of the normal force and friction) exerted by the ground on the foot?',
    N_(R), [N_(Wq), N_(Wq + Pw), N_(Pw)], 'C',
    r'摩擦力 $f=P=\dfrac{150}{2\tan70^\circ}=%s$ N，法向力 $N=150$ N。合力 $=\sqrt{150^2+%s^2}=%s$ N。150 N 只是法向力；%s N 把兩個互相垂直的力直接相加；%s N 只是摩擦力。' % (sf(Pw), sf(Pw), sf(R), sf(Wq + Pw), sf(Pw)),
    r'Friction $f=P=\dfrac{150}{2\tan70^\circ}=%s$ N and normal force $N=150$ N. Resultant $=\sqrt{150^2+%s^2}=%s$ N. 150 N is only the normal force; %s N adds two perpendicular forces directly; %s N is only the friction.' % (sf(Pw), sf(Pw), sf(R), sf(Wq + Pw), sf(Pw)),
    fig=fig(ladder(th, 4.0, alab=r'70$^\circ$', forces={'W': '150 N'}))))

# M13 難：最小角度
Wq, fm = 400, 150
thm = atand(Wq / (2 * fm))
Q.append(mc(3,
    r'一把重 400 N 的均勻梯子靠在光滑的豎直牆上，梯腳放在地面上。地面對梯腳的摩擦力最大只可達 150 N。梯子與地面所成的角度最小是多少，梯子才不會滑動？',
    r'A uniform ladder of weight 400 N leans against a smooth vertical wall with its foot on the ground. The friction on the foot can be at most 150 N. What is the smallest angle between the ladder and the ground for which the ladder does not slip?',
    DG(thm), [DG(atand(2 * fm / Wq)), DG(atand(Wq / fm)), DG(atand(fm / Wq))], 'B',
    r'$f=P=\dfrac{W}{2\tan\theta}\le150$，所以 $\tan\theta\ge\dfrac{400}{2\times150}=1.33$，$\theta\ge%s^\circ$。%s$^\circ$：把 tan 倒轉了；%s$^\circ$：漏了 $\frac12$（重量當作在梯頂）；%s$^\circ$：兩個錯誤都有。' % (sf(thm), sf(atand(2 * fm / Wq)), sf(atand(Wq / fm)), sf(atand(fm / Wq))),
    r'$f=P=\dfrac{W}{2\tan\theta}\le150$, so $\tan\theta\ge\dfrac{400}{2\times150}=1.33$, $\theta\ge%s^\circ$. %s$^\circ$: tan inverted; %s$^\circ$: factor $\frac12$ missed (weight taken at the top); %s$^\circ$: both mistakes.' % (sf(thm), sf(atand(2 * fm / Wq)), sf(atand(Wq / fm)), sf(atand(fm / Wq)))))

# M14 易：梯子受多少個力
Q.append(mc(1,
    r'一把均勻梯子靠在光滑的豎直牆上，梯腳放在粗糙的水平地面上，梯子靜止，梯上沒有人。梯子共受多少個力？',
    r'A uniform ladder leans at rest against a smooth vertical wall with its foot on rough horizontal ground. Nobody is on the ladder. How many forces act on the ladder?',
    '4', ['2', '3', '5'], 'C',
    r'梯子受四個力：重量（中點，向下）、牆的法向力（水平）、地面的法向力（向上）及地面的摩擦力（水平，指向牆）。光滑的牆沒有摩擦力，所以不是 5 個。',
    r'Four forces: the weight (at the mid-point, downwards), the normal force from the wall (horizontal), the normal force from the ground (upwards) and the friction from the ground (horizontal, towards the wall). The smooth wall gives no friction, so the answer is not 5.'))

# M15 中：由牆的作用力求梯重
Pw, th = 85, 62
Wq = 2 * Pw * tand(th)
Q.append(mc(2,
    r'一把均勻梯子靠在光滑的豎直牆上，與地面成 62$^\circ$。量得牆對梯子的作用力是 85 N。梯子的重量是多少？',
    r'A uniform ladder leans against a smooth vertical wall at 62$^\circ$ to the ground. The force exerted by the wall on the ladder is found to be 85 N. What is the weight of the ladder?',
    N_(Wq), [N_(Pw * tand(th)), N_(2 * Pw / tand(th)), N_(2 * Pw, 3)], 'D',
    r'$P=\dfrac{W}{2\tan\theta}$，所以 $W=2P\tan62^\circ=2\times85\times\tan62^\circ=%s$ N。%s N：漏了 2；%s N：tan 倒轉；170 N：忽略了角度。' % (sf(Wq), sf(Pw * tand(th)), sf(2 * Pw / tand(th))),
    r'$P=\dfrac{W}{2\tan\theta}$, so $W=2P\tan62^\circ=2\times85\times\tan62^\circ=%s$ N. %s N: factor 2 missed; %s N: tan inverted; 170 N: the angle ignored.' % (sf(Wq), sf(Pw * tand(th)), sf(2 * Pw / tand(th)))))

# M16 難：光滑地面，梯腳以水平繩綁住
Lq, Wq, th, w, dq = 3.6, 160, 68, 550, 2.4
Tq = (Wq * Lq / 2 * cosd(th) + w * dq * cosd(th)) / (Lq * sind(th))
Q.append(mc(3,
    r'一把長 3.6 m、重 160 N 的均勻梯子靠在光滑的豎直牆上，梯腳放在光滑的地面上，並以一條水平繩綁在牆腳，令梯子與地面成 68$^\circ$，如圖所示。一名重 550 N 的人站在梯上，與梯腳沿梯子相距 2.4 m。繩的張力是多少？',
    r'A uniform ladder of length 3.6 m and weight 160 N leans against a smooth vertical wall with its foot on smooth ground. The foot is tied to the bottom of the wall by a horizontal rope so that the ladder makes 68$^\circ$ with the ground, as shown. A man of weight 550 N stands on the ladder 2.4 m from the foot measured along the ladder. What is the tension in the rope?',
    N_(Tq), [N_(w * dq * cosd(th) / (Lq * sind(th))), N_((Wq * Lq / 2 * cosd(th) + w * dq * cosd(th)) / Lq), N_(Wq + w)], 'A',
    r'地面光滑，繩的張力代替了摩擦力：$T=P$。對梯腳取力矩：$P(3.6\sin68^\circ)=160(1.8\cos68^\circ)+550(2.4\cos68^\circ)$，$T=P=%s$ N。%s N：漏了梯子的重量；%s N：$P$ 的力臂誤用梯長；710 N 是地面的法向力。' % (sf(Tq), sf(w * dq * cosd(th) / (Lq * sind(th))), sf((Wq * Lq / 2 * cosd(th) + w * dq * cosd(th)) / Lq)),
    r'The ground is smooth, so the rope tension replaces friction: $T=P$. Moments about the foot: $P(3.6\sin68^\circ)=160(1.8\cos68^\circ)+550(2.4\cos68^\circ)$, $T=P=%s$ N. %s N: the ladder’s weight omitted; %s N: the ladder length used as the arm of $P$; 710 N is the normal force from the ground.' % (sf(Tq), sf(w * dq * cosd(th) / (Lq * sind(th))), sf((Wq * Lq / 2 * cosd(th) + w * dq * cosd(th)) / Lq)),
    fig=fig(ladder(th, 4.0, alab=r'68$^\circ$', person=(2.4 / 3.6, '550 N'), foot_rope='$T$'))))

# M17 中：梯頂掛油漆桶
Lq, Wq, th, wb = 4.0, 180, 60, 90
Pw = (Wq * Lq / 2 + wb * Lq) * cosd(th) / (Lq * sind(th))
Q.append(mc(2,
    r'一把長 4.0 m、重 180 N 的均勻梯子靠在光滑的豎直牆上，與地面成 60$^\circ$。一桶重 90 N 的油漆掛在梯頂附近（可當作掛在梯頂）。牆對梯子的作用力是多少？',
    r'A uniform ladder of length 4.0 m and weight 180 N leans against a smooth vertical wall at 60$^\circ$ to the ground. A can of paint of weight 90 N hangs near the top of the ladder (take it as hanging at the top). What is the force exerted by the wall on the ladder?',
    N_(Pw), [N_(Wq / 2 / tand(th)), N_((Wq + wb) / 2 / tand(th)), N_((Wq / 2 + wb) * tand(th))], 'C',
    r'對梯腳取力矩：$P(4.0\sin60^\circ)=180(2.0\cos60^\circ)+90(4.0\cos60^\circ)$，$P=\dfrac{90+90}{\tan60^\circ}=%s$ N。%s N：漏了油漆桶；%s N：把油漆桶也當作在中點；%s N：tan 倒轉。' % (sf(Pw), sf(Wq / 2 / tand(th)), sf((Wq + wb) / 2 / tand(th)), sf((Wq / 2 + wb) * tand(th))),
    r'Moments about the foot: $P(4.0\sin60^\circ)=180(2.0\cos60^\circ)+90(4.0\cos60^\circ)$, $P=\dfrac{90+90}{\tan60^\circ}=%s$ N. %s N: the paint can omitted; %s N: the paint can also taken at the mid-point; %s N: tan inverted.' % (sf(Pw), sf(Wq / 2 / tand(th)), sf((Wq + wb) / 2 / tand(th)), sf((Wq / 2 + wb) * tand(th)))))

# M18 難：對梯頂取力矩的方程
Q.append(mc(3,
    r'一把長 $L$、重 $W$ 的均勻梯子靠在光滑的豎直牆上，與粗糙地面成 $\theta$。地面對梯腳的法向力為 $N$，摩擦力為 $f$。對梯頂取力矩，下列哪一條方程正確？',
    r'A uniform ladder of length $L$ and weight $W$ leans against a smooth vertical wall at $\theta$ to the rough ground. The normal force and friction on the foot are $N$ and $f$ respectively. Taking moments about the top of the ladder, which equation is correct?',
    r'$NL\cos\theta=W\dfrac{L}{2}\cos\theta+fL\sin\theta$',
    [r'$NL\sin\theta=W\dfrac{L}{2}\sin\theta+fL\cos\theta$', r'$NL\cos\theta+fL\sin\theta=W\dfrac{L}{2}\cos\theta$', r'$NL=W\dfrac{L}{2}+fL$'], 'B',
    r'對梯頂：$N$（向上）的力臂是梯頂至梯腳的水平距離 $L\cos\theta$，順時針（梯靠右邊的牆）；$W$ 的力臂 $\frac{L}{2}\cos\theta$，逆時針；$f$（指向牆）的力臂是梯頂高度 $L\sin\theta$，與 $W$ 同向。所以 $NL\cos\theta=W\frac{L}{2}\cos\theta+fL\sin\theta$。其他選項 sin/cos 對調、方向判斷錯或忽略了角度。',
    r'About the top: $N$ (upwards) has arm $L\cos\theta$ (horizontal distance to the foot); $W$ has arm $\frac{L}{2}\cos\theta$ and turns the other way; $f$ (towards the wall) has arm $L\sin\theta$ (height of the top) and turns in the same sense as $W$. Hence $NL\cos\theta=W\frac{L}{2}\cos\theta+fL\sin\theta$. The other options swap sin/cos, get a sense wrong, or ignore the angle.'))

# M19 易：已知水平距離，重量的力臂
Q.append(mc(1,
    r'一把長 4.0 m 的均勻梯子 AB 靠在光滑的豎直牆上，梯腳 A 與牆相距 1.2 m，如圖所示。梯子重量對 A 的力臂是多少？',
    r'A uniform ladder AB of length 4.0 m leans against a smooth vertical wall. The foot A is 1.2 m from the wall, as shown. What is the moment arm of the weight of the ladder about A?',
    '0.60 m', ['1.2 m', '2.0 m', M_(math.sqrt(4.0 ** 2 - 1.2 ** 2) / 2)], 'D',
    r'重量豎直向下作用於中點，力臂是 A 至中點的水平距離 $=\frac{1.2}{2}=0.60$ m。1.2 m 是 A 至牆的距離（梯頂的水平位置）；2.0 m 是沿梯子量到中點的距離；%s m 是中點的高度。' % sf(math.sqrt(4.0 ** 2 - 1.2 ** 2) / 2),
    r'The weight acts vertically at the mid-point, so its arm is the horizontal distance from A to the mid-point, $\frac{1.2}{2}=0.60$ m. 1.2 m is the distance from A to the wall; 2.0 m is the distance along the ladder to the mid-point; %s m is the height of the mid-point.' % sf(math.sqrt(4.0 ** 2 - 1.2 ** 2) / 2),
    fig=fig(ladder(math.degrees(math.acos(1.2 / 4.0)), 4.0, Llab='4.0 m', xdim='1.2 m'))))

# M20 難：最大可站人的重量（人在梯頂）
Lq, Wq, th, fm = 5.0, 200, 65, 220
wmax = (fm * Lq * sind(th) - Wq * Lq / 2 * cosd(th)) / (Lq * cosd(th))
Q.append(mc(3,
    r'一把長 5.0 m、重 200 N 的均勻梯子靠在光滑的豎直牆上，與地面成 65$^\circ$。地面對梯腳的摩擦力最大只可達 220 N。一個人站在梯頂附近（可當作站在梯頂）而梯子不滑動，這個人的重量最大是多少？',
    r'A uniform ladder of length 5.0 m and weight 200 N leans against a smooth vertical wall at 65$^\circ$ to the ground. The friction on the foot can be at most 220 N. What is the maximum weight of a person standing near the top (take it as at the top) without the ladder slipping?',
    N_(wmax), [N_(fm * tand(th)), N_(fm * tand(th) + Wq / 2), N_(fm * tand(th) - Wq)], 'B',
    r'對梯腳取力矩：$220(5.0\sin65^\circ)=200(2.5\cos65^\circ)+w(5.0\cos65^\circ)$，$w=220\tan65^\circ-100=%s$ N。%s N：漏了梯子的重量；%s N：把梯子重量的力矩加錯了方向；%s N：梯子重量沒有乘 $\frac12$。' % (sf(wmax), sf(fm * tand(th)), sf(fm * tand(th) + Wq / 2), sf(fm * tand(th) - Wq)),
    r'Moments about the foot: $220(5.0\sin65^\circ)=200(2.5\cos65^\circ)+w(5.0\cos65^\circ)$, $w=220\tan65^\circ-100=%s$ N. %s N: the ladder’s weight omitted; %s N: the moment of the ladder’s weight taken in the wrong sense; %s N: the ladder’s weight not multiplied by $\frac12$.' % (sf(wmax), sf(fm * tand(th)), sf(fm * tand(th) + Wq / 2), sf(fm * tand(th) - Wq))))

# ---------- 吊橋 ----------
# M21 易：鐵鏈張力的力臂
Lq, ph = 8.0, 30
Q.append(mc(1,
    r'一道長 8.0 m 的吊橋 AC 以鉸鏈連接於 A，保持水平。一條鐵鏈由橋端 C 連至城樓上的 D 點，鐵鏈與吊橋成 30$^\circ$，如圖所示。鐵鏈張力對 A 的力臂是多少？',
    r'A drawbridge AC of length 8.0 m is hinged at A and is held horizontal. A chain runs from the end C to point D on the tower, making 30$^\circ$ with the bridge, as shown. What is the moment arm of the tension in the chain about A?',
    M_(Lq * sind(ph), 2), [M_(Lq * cosd(ph)), M_(Lq, 2), M_(Lq / 2 * sind(ph), 2)], 'D',
    r'力臂是 A 至鐵鏈的垂直距離 $=8.0\sin30^\circ=%s$ m。%s m：誤用 cos；8.0 m：用了橋長（只有鐵鏈與橋垂直時才對）；%s m：把張力當作作用於中點。' % (sf(Lq * sind(ph), 2), sf(Lq * cosd(ph)), sf(Lq / 2 * sind(ph), 2)),
    r'The moment arm is the perpendicular distance from A to the chain $=8.0\sin30^\circ=%s$ m. %s m: cos used; 8.0 m: the bridge length (correct only if the chain were perpendicular to the bridge); %s m: tension taken at the mid-point.' % (sf(Lq * sind(ph), 2), sf(Lq * cosd(ph)), sf(Lq / 2 * sind(ph), 2)),
    fig=fig(bridge(0, 4.5, phi=ph, phlab=r'30$^\circ$', Llab='8.0 m'))))

# M22 中：水平吊橋求張力
Lq, Wq, ph = 6.0, 4500, 35
Tq = Wq / 2 / sind(ph)
Q.append(mc(2,
    r'一道長 6.0 m、重 4500 N 的均勻吊橋 AC 以鉸鏈連接於 A，保持水平。一條鐵鏈綁在橋端 C，與吊橋成 35$^\circ$，如圖所示。鐵鏈的張力是多少？',
    r'A uniform drawbridge AC of length 6.0 m and weight 4500 N is hinged at A and held horizontal. A chain is tied to the end C, making 35$^\circ$ with the bridge, as shown. What is the tension in the chain?',
    N_(Tq), [N_(Wq / 2 / cosd(ph)), N_(Wq / sind(ph)), '2250 N'], 'A',
    r'對 A 取力矩：$T(6.0\sin35^\circ)=4500\times3.0$，$T=\dfrac{2250}{\sin35^\circ}=%s$ N。%s N：誤用 cos；%s N：重量當作作用於 C；2250 N：忽略了鐵鏈的角度。' % (sf(Tq), sf(Wq / 2 / cosd(ph)), sf(Wq / sind(ph))),
    r'Moments about A: $T(6.0\sin35^\circ)=4500\times3.0$, $T=\dfrac{2250}{\sin35^\circ}=%s$ N. %s N: cos used; %s N: the weight taken at C; 2250 N: the angle of the chain ignored.' % (sf(Tq), sf(Wq / 2 / cosd(ph)), sf(Wq / sind(ph))),
    fig=fig(bridge(0, 4.5, phi=ph, phlab=r'35$^\circ$', Llab='6.0 m', Wlab='4500 N'))))

# M23 中：鐵鏈連到城樓上一點（用尺寸）
Lq, Hq, Wq = 5.0, 3.0, 3600
arm = Lq * Hq / math.hypot(Lq, Hq)
Tq = Wq * Lq / 2 / arm
Q.append(mc(2,
    r'一道長 5.0 m、重 3600 N 的均勻吊橋 AC 以鉸鏈連接於 A，保持水平。一條鐵鏈由橋端 C 連至 A 正上方 3.0 m 的 D 點，如圖所示。鐵鏈的張力是多少？',
    r'A uniform drawbridge AC of length 5.0 m and weight 3600 N is hinged at A and held horizontal. A chain runs from the end C to point D, 3.0 m directly above A, as shown. What is the tension in the chain?',
    N_(Tq), [N_(Wq * Lq / 2 / Hq), N_(Wq * Lq / 2 / math.hypot(Lq, Hq)), N_(Wq * Lq / arm)], 'C',
    r'鐵鏈長 $\sqrt{5.0^2+3.0^2}=%s$ m，A 至鐵鏈的垂直距離 $=\dfrac{5.0\times3.0}{%s}=%s$ m。$T\times%s=3600\times2.5$，$T=%s$ N。%s N：把 AD 當作力臂；%s N：把鐵鏈長度當作力臂；%s N：把重量當作作用於橋端 C。' % (sf(math.hypot(Lq, Hq)), sf(math.hypot(Lq, Hq)), sf(arm), sf(arm), sf(Tq), sf(Wq * Lq / 2 / Hq), sf(Wq * Lq / 2 / math.hypot(Lq, Hq)), sf(Wq * Lq / arm)),
    r'Chain length $=\sqrt{5.0^2+3.0^2}=%s$ m; perpendicular distance from A to the chain $=\dfrac{5.0\times3.0}{%s}=%s$ m. $T\times%s=3600\times2.5$, $T=%s$ N. %s N: AD taken as the moment arm; %s N: the chain length taken as the moment arm; %s N: the weight taken to act at the end C.' % (sf(math.hypot(Lq, Hq)), sf(math.hypot(Lq, Hq)), sf(arm), sf(arm), sf(Tq), sf(Wq * Lq / 2 / Hq), sf(Wq * Lq / 2 / math.hypot(Lq, Hq)), sf(Wq * Lq / arm)),
    fig=fig(bridge(0, 4.5, yD=2.7, Llab='5.0 m', Hlab='3.0 m'))))

# M24 中：吊橋升起，鐵鏈水平
Lq, Wq, al = 6.0, 4000, 40
Tq = Wq / (2 * tand(al))
Q.append(mc(2,
    r'一道長 6.0 m、重 4000 N 的均勻吊橋 AC 以鉸鏈連接於 A。吊橋被升起至與水平成 40$^\circ$，橋端 C 以一條水平的鐵鏈連至城樓，如圖所示。鐵鏈的張力是多少？',
    r'A uniform drawbridge AC of length 6.0 m and weight 4000 N is hinged at A. It is raised to 40$^\circ$ above the horizontal, and the end C is held by a horizontal chain attached to the tower, as shown. What is the tension in the chain?',
    N_(Tq), [N_(Wq * tand(al) / 2), N_(Wq / tand(al)), '2000 N'], 'B',
    r'對 A 取力矩：重量的力臂 $3.0\cos40^\circ$，水平鐵鏈的力臂是 C 的高度 $6.0\sin40^\circ$。$T(6.0\sin40^\circ)=4000(3.0\cos40^\circ)$，$T=\dfrac{2000}{\tan40^\circ}=%s$ N。%s N：tan 倒轉；%s N：漏了 $\frac12$；2000 N：忽略了角度。' % (sf(Tq), sf(Wq * tand(al) / 2), sf(Wq / tand(al))),
    r'Moments about A: arm of the weight $=3.0\cos40^\circ$, arm of the horizontal chain = height of C $=6.0\sin40^\circ$. $T(6.0\sin40^\circ)=4000(3.0\cos40^\circ)$, $T=\dfrac{2000}{\tan40^\circ}=%s$ N. %s N: tan inverted; %s N: factor $\frac12$ missed; 2000 N: the angle ignored.' % (sf(Tq), sf(Wq * tand(al) / 2), sf(Wq / tand(al))),
    fig=fig(bridge(al, 3.6, mode='h', alab=r'40$^\circ$'))))

# M25 中：鐵鏈豎直，升起時張力
Q.append(mc(2,
    r'一道均勻吊橋以鉸鏈連接於 A。橋端以一條經常保持豎直的鐵鏈慢慢拉起，如圖所示。在吊橋由水平升至 50$^\circ$ 的過程中，鐵鏈的張力如何改變？',
    r'A uniform drawbridge is hinged at A. Its end is slowly raised by a chain which is always kept vertical, as shown. How does the tension in the chain change as the bridge is raised from the horizontal to 50$^\circ$?',
    ('保持不變', 'it remains unchanged'), [('增加', 'it increases'), ('減少', 'it decreases'), ('先減少後增加', 'it first decreases and then increases')], 'A',
    r'設橋長 $L$、與水平成 $\theta$。重量的力臂 $\frac{L}{2}\cos\theta$，豎直鐵鏈的力臂 $L\cos\theta$。$TL\cos\theta=W\frac{L}{2}\cos\theta$，$T=\frac{W}{2}$，與 $\theta$ 無關，保持不變。',
    r'Let the bridge length be $L$ at angle $\theta$. Arm of the weight $=\frac{L}{2}\cos\theta$; arm of the vertical chain $=L\cos\theta$. $TL\cos\theta=W\frac{L}{2}\cos\theta$, so $T=\frac{W}{2}$, independent of $\theta$: unchanged.',
    fig=fig(bridge(30, 3.6, mode='v', alab=r'$\theta$', Tlab='$T$'))))

# M26 易：汽車駛向橋端
Q.append(mc(1,
    r'一道水平吊橋以鉸鏈連接於 A，橋端以一條斜鐵鏈連至城樓。一輛汽車由 A 慢慢駛向橋端，吊橋保持水平。鐵鏈的張力如何改變？',
    r'A horizontal drawbridge is hinged at A, and its end is held by a slanting chain attached to the tower. A car moves slowly from A towards the end of the bridge while the bridge stays horizontal. How does the tension in the chain change?',
    ('增加', 'it increases'), [('減少', 'it decreases'), ('保持不變', 'it remains unchanged'), ('先增加後減少', 'it first increases and then decreases')], 'A',
    r'汽車重量對 A 的力臂愈來愈大，順時針力矩增加；鐵鏈張力的力臂不變，所以張力必須增加才能平衡。',
    r'The moment arm of the car’s weight about A increases, so its moment increases. The arm of the chain tension is unchanged, so the tension must increase to keep balance.',
    fig=fig(bridge(0, 4.5, phi=30, car=(0.35, ''), Tlab=''))))

# M27 中：橋上有車
Lq, Wq, wc, dc, ph = 10.0, 8000, 12000, 3.0, 50
Tq = (Wq * Lq / 2 + wc * dc) / (Lq * sind(ph))
Q.append(mc(2,
    r'一道長 10.0 m、重 8000 N 的均勻吊橋以鉸鏈連接於 A，保持水平。一條鐵鏈綁在橋端，與吊橋成 50$^\circ$。一輛重 12000 N 的貨車停在橋上，與 A 相距 3.0 m。鐵鏈的張力是多少？',
    r'A uniform drawbridge of length 10.0 m and weight 8000 N is hinged at A and held horizontal. A chain is tied to the end, making 50$^\circ$ with the bridge. A truck of weight 12000 N stops on the bridge 3.0 m from A. What is the tension in the chain?',
    r'$%s$ N' % sci(Tq), [r'$%s$ N' % sci((Wq * Lq / 2 + wc * dc) / (Lq * cosd(ph))), r'$%s$ N' % sci((Wq * Lq / 2 + wc * dc) / Lq), r'$%s$ N' % sci(wc * dc / (Lq * sind(ph)))], 'C',
    r'對 A 取力矩：$T(10.0\sin50^\circ)=8000\times5.0+12000\times3.0=76000$，$T=%s$ N。$%s$ N：誤用 cos；$%s$ N：忽略鐵鏈角度；$%s$ N：漏了橋的重量。' % (sci(Tq), sci((Wq * Lq / 2 + wc * dc) / (Lq * cosd(ph))), sci((Wq * Lq / 2 + wc * dc) / Lq), sci(wc * dc / (Lq * sind(ph)))),
    r'Moments about A: $T(10.0\sin50^\circ)=8000\times5.0+12000\times3.0=76000$, $T=%s$ N. $%s$ N: cos used; $%s$ N: the chain angle ignored; $%s$ N: the bridge’s weight omitted.' % (sci(Tq), sci((Wq * Lq / 2 + wc * dc) / (Lq * cosd(ph))), sci((Wq * Lq / 2 + wc * dc) / Lq), sci(wc * dc / (Lq * sind(ph))))))

# M28 易：吊橋重量的力矩（kg）
mq, Lq = 600, 9.0
M = mq * g * Lq / 2
Q.append(mc(1,
    r'一道長 9.0 m、質量 600 kg 的均勻吊橋以鉸鏈連接於 A，保持水平。吊橋的重量對 A 的力矩是多少？（取 $g=9.81$ m s$^{-2}$）',
    r'A uniform drawbridge of length 9.0 m and mass 600 kg is hinged at A and held horizontal. What is the moment of the weight of the bridge about A? (Take $g=9.81$ m s$^{-2}$.)',
    r'$%s$ N m' % sci(M), [r'$%s$ N m' % sci(mq * Lq / 2), r'$%s$ N m' % sci(mq * g * Lq), r'$%s$ N m' % sci(mq * g / (Lq / 2))], 'D',
    r'重量 $=600\times9.81=5886$ N，作用於中點（離 A 4.5 m）。力矩 $=5886\times4.5=%s$ N m。$%s$ N m：漏乘 $g$；$%s$ N m：力臂用了全長；$%s$ N m：把重量除以距離。' % (sci(M), sci(mq * Lq / 2), sci(mq * g * Lq), sci(mq * g / (Lq / 2))),
    r'Weight $=600\times9.81=5886$ N, acting at the mid-point (4.5 m from A). Moment $=5886\times4.5=%s$ N m. $%s$ N m: $g$ omitted; $%s$ N m: full length used as the arm; $%s$ N m: weight divided by distance.' % (sci(M), sci(mq * Lq / 2), sci(mq * g * Lq), sci(mq * g / (Lq / 2)))))

# M29 難：鉸鏈作用力的豎直分量
Lq, Wq, ph = 7.0, 5600, 40
Tq = Wq / 2 / sind(ph)
Q.append(mc(3,
    r'一道長 7.0 m、重 5600 N 的均勻吊橋 AC 以鉸鏈連接於 A，保持水平。一條鐵鏈綁在橋端 C，與吊橋成 40$^\circ$，如圖所示。鉸鏈對吊橋的作用力的豎直分量是多少？',
    r'A uniform drawbridge AC of length 7.0 m and weight 5600 N is hinged at A and held horizontal. A chain is tied to the end C, making 40$^\circ$ with the bridge, as shown. What is the vertical component of the force exerted by the hinge on the bridge?',
    '2800 N', ['5600 N', '0', N_(Tq * cosd(ph))], 'B',
    r'對 A 取力矩：$T(7.0\sin40^\circ)=5600\times3.5$，$T\sin40^\circ=2800$ N。豎直方向：鉸鏈的豎直分量 $=5600-T\sin40^\circ=2800$ N（向上）。5600 N：忽略了鐵鏈承托的部分；0：以為鐵鏈承托全部重量；%s N 是鉸鏈作用力的水平分量 $T\cos40^\circ$。' % sf(Tq * cosd(ph)),
    r'Moments about A: $T(7.0\sin40^\circ)=5600\times3.5$, so $T\sin40^\circ=2800$ N. Vertically: hinge component $=5600-T\sin40^\circ=2800$ N (upwards). 5600 N: the chain’s support ignored; 0: the chain wrongly taken to support the whole weight; %s N is the horizontal component $T\cos40^\circ$.' % sf(Tq * cosd(ph)),
    fig=fig(bridge(0, 4.5, phi=ph, phlab=r'40$^\circ$', Llab='7.0 m', Wlab='5600 N'))))

# M30 中：吊橋升起，鐵鏈連城樓固定點，判斷
Q.append(mc(2,
    r'一道均勻吊橋 AC 以鉸鏈連接於 A。一條鐵鏈由橋端 C 連至城樓上 A 正上方的固定點 D，AD 等於橋長 AC。收短鐵鏈可把吊橋由水平慢慢升起，如圖所示。在吊橋升起的過程中，下列哪些敘述正確？' + r'\\' +
    r'(1) 吊橋重量對 A 的力矩減少。' + r'\\' + r'(2) 鐵鏈與吊橋的夾角增加。' + r'\\' + r'(3) 鐵鏈的張力減少。',
    r'A uniform drawbridge AC is hinged at A. A chain runs from the end C to a fixed point D on the tower directly above A, where AD is equal to the length of the bridge AC. The bridge is raised slowly from the horizontal by shortening the chain, as shown. As the bridge is being raised, which of the following statements are correct?' + r'\\' +
    r'(1) The moment of the bridge’s weight about A decreases.' + r'\\' + r'(2) The angle between the chain and the bridge increases.' + r'\\' + r'(3) The tension in the chain decreases.',
    st('123'), [st('1'), st('12'), st('13')], 'D',
    r'(1) 對：重量的力臂 $\frac{L}{2}\cos\theta$ 隨 $\theta$ 增加而減少。(2) 對：AD = AC，三角形 ACD 是等腰三角形，$\angle$CAD $=90^\circ-\theta$，所以鐵鏈與橋的夾角 $\phi=\frac{1}{2}[180^\circ-(90^\circ-\theta)]=45^\circ+\frac{\theta}{2}$，隨 $\theta$ 增加而增加。(3) 對：重量的力矩減少，而 $\phi$ 由 $45^\circ$ 增至不足 $90^\circ$，鐵鏈的力臂 $L\sin\phi$ 增加，所以張力減少。',
    r'(1) True: the arm of the weight, $\frac{L}{2}\cos\theta$, decreases as $\theta$ increases. (2) True: AD = AC, so triangle ACD is isosceles with $\angle$CAD $=90^\circ-\theta$; the angle between chain and bridge is $\phi=\frac{1}{2}[180^\circ-(90^\circ-\theta)]=45^\circ+\frac{\theta}{2}$, which increases with $\theta$. (3) True: the weight’s moment decreases, while $\phi$ increases from $45^\circ$ towards $90^\circ$, so the chain’s arm $L\sin\phi$ increases and the tension decreases.',
    fig=fig(bridge(25, 4.0, yD=4.0, alab=r'$\theta$'))))

# ---------- 招牌架（水平桿連牆） ----------
# M31 中：纜索連在桿中間
Lq, xa, ph, wl = 1.2, 0.80, 55, 180
Tq = wl * Lq / (xa * sind(ph))
Q.append(mc(2,
    r'一枝長 1.2 m 的水平輕桿 OB 以鉸鏈連接牆上的 O 點。一個重 180 N 的燈箱掛在桿的末端 B。一條纜索由桿上的 E 點（OE = 0.80 m）連至牆上的 D 點，與桿成 55$^\circ$，如圖所示。纜索的張力是多少？',
    r'A light horizontal rod OB of length 1.2 m is hinged to a wall at O. A light box of weight 180 N hangs from the end B. A cable runs from point E on the rod (OE = 0.80 m) to point D on the wall, making 55$^\circ$ with the rod, as shown. What is the tension in the cable?',
    N_(Tq), [N_(wl * Lq / (xa * cosd(ph))), N_(wl / sind(ph)), N_(wl * Lq / xa, 3)], 'A',
    r'對 O 取力矩：$T(0.80\sin55^\circ)=180\times1.2$，$T=%s$ N。%s N：誤用 cos；%s N：以為纜索綁在 B；%s N：忽略了纜索的角度。' % (sf(Tq), sf(wl * Lq / (xa * cosd(ph))), sf(wl / sind(ph)), sf(wl * Lq / xa)),
    r'Moments about O: $T(0.80\sin55^\circ)=180\times1.2$, $T=%s$ N. %s N: cos used; %s N: the cable taken as tied at B; %s N: the cable angle ignored.' % (sf(Tq), sf(wl * Lq / (xa * cosd(ph))), sf(wl / sind(ph)), sf(wl * Lq / xa)),
    fig=fig(bracket(3.6, 0.8 / 1.2, phi=ph, phlab=r'55$^\circ$', loads=[(1.0, '180 N')], E='E') + txt((3.6, 0.07), 'B', 'above right') +
            hdim(0, 2.4, -0.7, '0.80 m', 'below') + hdim(0, 3.6, -1.35, '1.2 m', 'below'))))

# M32 中：鉸鏈的水平分量
wl, ph = 120, 37
Tq = wl / sind(ph)
Q.append(mc(2,
    r'一枝水平輕桿以鉸鏈連接牆上的 O 點，一盞重 120 N 的燈掛在桿的末端。一條鋼線由桿的末端連至牆上，與桿成 37$^\circ$。鉸鏈對桿的作用力的水平分量是多少？',
    r'A light horizontal rod is hinged to a wall at O, and a lamp of weight 120 N hangs from its end. A steel wire runs from the end of the rod to the wall, making 37$^\circ$ with the rod. What is the horizontal component of the force exerted by the hinge on the rod?',
    N_(Tq * cosd(ph)), [N_(Tq), '120 N', N_(wl * tand(ph))], 'B',
    r'對 O 取力矩（力臂都含桿長 $L$）：$TL\sin37^\circ=120L$，$T=%s$ N。水平方向：鉸鏈的水平分量 $=T\cos37^\circ=%s$ N（指離牆）。%s N 是張力本身；120 N 是燈的重量；%s N：用了 $120\tan37^\circ$（tan 倒轉）。' % (sf(Tq), sf(Tq * cosd(ph)), sf(Tq), sf(wl * tand(ph))),
    r'Moments about O (both arms contain the rod length $L$): $TL\sin37^\circ=120L$, $T=%s$ N. Horizontally: hinge component $=T\cos37^\circ=%s$ N (away from the wall). %s N is the tension itself; 120 N is the lamp’s weight; %s N: $120\tan37^\circ$ used (tan inverted).' % (sf(Tq), sf(Tq * cosd(ph)), sf(Tq), sf(wl * tand(ph)))))

# M33 中：均勻桿＋招牌，纜索在末端
Lq, Wr, ws, xs, ph = 1.6, 50, 150, 1.2, 40
Tq = (Wr * Lq / 2 + ws * xs) / (Lq * sind(ph))
Q.append(mc(2,
    r'一枝長 1.6 m、重 50 N 的均勻水平桿以鉸鏈連接牆上的 O 點。一塊重 150 N 的招牌掛在離 O 1.2 m 處。一條纜索由桿的末端 E 連至牆上的 D 點，與桿成 40$^\circ$，如圖所示。纜索的張力是多少？',
    r'A uniform horizontal rod of length 1.6 m and weight 50 N is hinged to a wall at O. A sign of weight 150 N hangs 1.2 m from O. A cable runs from the end E of the rod to point D on the wall, making 40$^\circ$ with the rod, as shown. What is the tension in the cable?',
    N_(Tq), [N_(ws * xs / (Lq * sind(ph))), N_((Wr * Lq / 2 + ws * xs) / (Lq * cosd(ph))), N_((Wr * Lq + ws * xs) / (Lq * sind(ph)))], 'D',
    r'對 O 取力矩：$T(1.6\sin40^\circ)=50\times0.80+150\times1.2=220$，$T=%s$ N。%s N：漏了桿的重量；%s N：誤用 cos；%s N：桿的重量當作作用於末端。' % (sf(Tq), sf(ws * xs / (Lq * sind(ph))), sf((Wr * Lq / 2 + ws * xs) / (Lq * cosd(ph))), sf((Wr * Lq + ws * xs) / (Lq * sind(ph)))),
    r'Moments about O: $T(1.6\sin40^\circ)=50\times0.80+150\times1.2=220$, $T=%s$ N. %s N: the rod’s weight omitted; %s N: cos used; %s N: the rod’s weight taken at the end.' % (sf(Tq), sf(ws * xs / (Lq * sind(ph))), sf((Wr * Lq / 2 + ws * xs) / (Lq * cosd(ph))), sf((Wr * Lq + ws * xs) / (Lq * sind(ph)))),
    fig=fig(bracket(3.6, 1.0, phi=ph, phlab=r'40$^\circ$', loads=[(0.75, '150 N')], Wlab='50 N', rodW_t=0.5) +
            hdim(0, 2.7, -1.45, '1.2 m', 'below') + hdim(0, 3.6, -2.05, '1.6 m', 'below'))))

# M34 中：纜索連牆上一點，求力臂
Q.append(mc(2,
    r'一枝長 2.0 m 的水平桿 OE 以鉸鏈連接牆上的 O 點。一條纜索由 E 連至牆上 O 正上方 1.5 m 的 D 點，如圖所示。纜索張力對 O 的力臂是多少？',
    r'A horizontal rod OE of length 2.0 m is hinged to a wall at O. A cable runs from E to point D on the wall, 1.5 m directly above O, as shown. What is the moment arm of the cable tension about O?',
    '1.2 m', ['1.5 m', '2.0 m', '2.5 m'], 'C',
    r'纜索 DE 長 $\sqrt{2.0^2+1.5^2}=2.5$ m。由面積：$\frac12\times2.0\times1.5=\frac12\times2.5\times d$，$d=1.2$ m。1.5 m 是 OD；2.0 m 是 OE（張力不與桿垂直）；2.5 m 是纜索長度。',
    r'The cable DE has length $\sqrt{2.0^2+1.5^2}=2.5$ m. By area: $\frac12\times2.0\times1.5=\frac12\times2.5\times d$, so $d=1.2$ m. 1.5 m is OD; 2.0 m is OE (the tension is not perpendicular to the rod); 2.5 m is the cable length.',
    fig=fig(bracket(3.2, 1.0, yD=2.4) + hdim(0, 3.2, -0.6, '2.0 m', 'below') + vdim(-0.55, 0, 2.4, '1.5 m', 'left'))))

# M35 難：怎樣減少纜索張力
Q.append(mc(3,
    r'一枝水平輕桿以鉸鏈連接牆上，一個重物掛在桿的末端。一條纜索由桿的末端連至牆上 O 點正上方的 D 點。下列哪些改動可以減少纜索的張力？' + r'\\' +
    r'(1) 把 D 點移高一點' + r'\\' + r'(2) 把重物移近牆' + r'\\' + r'(3) 換一枝較長的桿，重物仍掛在末端，纜索仍連至原來的 D 點',
    r'A light horizontal rod is hinged to a wall, and a load hangs from its end. A cable runs from the end of the rod to point D on the wall directly above the hinge O. Which of the following changes would reduce the tension in the cable?' + r'\\' +
    r'(1) moving D higher up' + r'\\' + r'(2) moving the load closer to the wall' + r'\\' + r'(3) using a longer rod, with the load still at its end and the cable still fixed at the same D',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'設桿長 $L$、OD $=h$，纜索力臂 $=\dfrac{Lh}{\sqrt{L^2+h^2}}$，$T=\dfrac{W\sqrt{L^2+h^2}}{h}$（重物在末端）。(1) $h$ 增加，$T$ 減少，對。(2) 重物力矩減少而纜索力臂不變，$T$ 減少，對。(3) $L$ 增加，$\sqrt{L^2+h^2}$ 增加，$T$ 增加，錯。',
    r'Let the rod length be $L$ and OD $=h$. Arm of the cable $=\dfrac{Lh}{\sqrt{L^2+h^2}}$, so $T=\dfrac{W\sqrt{L^2+h^2}}{h}$ (load at the end). (1) Larger $h$ gives smaller $T$: true. (2) The load’s moment decreases while the cable’s arm is unchanged, so $T$ decreases: true. (3) Larger $L$ makes $\sqrt{L^2+h^2}$ larger, so $T$ increases: false.'))

# ---------- 柱、吊臂、斜桿 ----------
# M36 易：拉索對柱底的力矩
Hq, bt, Tq = 6.0, 30, 500
Q.append(mc(1,
    r'一枝豎直的旗杆底部 O 以鉸鏈連接地面。一條拉索綁在旗杆離地 6.0 m 處，拉索與旗杆成 30$^\circ$，張力為 500 N，如圖所示。拉索張力對 O 的力矩是多少？',
    r'A vertical flagpole is hinged to the ground at its base O. A guy rope is tied to the pole 6.0 m above the ground, making 30$^\circ$ with the pole. The tension is 500 N, as shown. What is the moment of the tension about O?',
    NM(Tq * Hq * sind(bt)), [NM(Tq * Hq * cosd(bt)), NM(Tq * Hq, 3), NM(Tq * Hq * sind(bt) / 2)], 'A',
    r'力臂 $=6.0\sin30^\circ=3.0$ m，力矩 $=500\times3.0=%s$ N m。%s N m：誤用 cos；3000 N m：以為拉索與旗杆垂直；750 N m：力臂多除了 2。' % (sf(Tq * Hq * sind(bt)), sf(Tq * Hq * cosd(bt))),
    r'Moment arm $=6.0\sin30^\circ=3.0$ m, moment $=500\times3.0=%s$ N m. %s N m: cos used; 3000 N m: the rope taken as perpendicular to the pole; 750 N m: the arm wrongly halved.' % (sf(Tq * Hq * sind(bt)), sf(Tq * Hq * cosd(bt))),
    fig=fig(*(lambda o: [o[0], line(o[1], (3.6 * tand(30), 0)), dot((3.6 * tand(30), 0)), angarc(o[1], -90, -60, 0.65, r'30$^\circ$', 1.0),
                         vdim(-0.6, 0, 3.6, '6.0 m', 'left'), txt(lerp(o[1], (3.6 * tand(30), 0), 0.55), '500 N', 'right')])(tilt(90, 3.6, E=None, gl=-1.2, gr=2.8)))))

# M37 中：風力＋拉索
Fw, Hw, ha, bt = 300, 4.0, 3.0, 35
Tq = Fw * Hw / (ha * sind(bt))
Q.append(mc(2,
    r'一枝豎直的柱底部 O 以鉸鏈連接地面。風對柱頂施加一個 300 N 的水平力，柱頂離地 4.0 m。一條拉索綁在柱上離地 3.0 m 處，另一端固定在地上，拉索與柱成 35$^\circ$，如圖所示。拉索的張力是多少？',
    r'A vertical post is hinged to the ground at its base O. The wind exerts a horizontal force of 300 N on the top of the post, 4.0 m above the ground. A guy rope is tied to the post 3.0 m above the ground and fixed to the ground, making 35$^\circ$ with the post, as shown. What is the tension in the rope?',
    N_(Tq), [N_(Fw * Hw / (ha * cosd(bt))), N_(Fw * Hw / (Hw * sind(bt))), N_(Fw * Hw / ha, 3)], 'C',
    r'對 O 取力矩：$T(3.0\sin35^\circ)=300\times4.0$，$T=%s$ N。%s N：誤用 cos；%s N：以為拉索綁在柱頂；400 N：忽略了拉索的角度。' % (sf(Tq), sf(Fw * Hw / (ha * cosd(bt))), sf(Fw * Hw / (Hw * sind(bt)))),
    r'Moments about O: $T(3.0\sin35^\circ)=300\times4.0$, $T=%s$ N. %s N: cos used; %s N: rope taken as tied at the top; 400 N: the rope angle ignored.' % (sf(Tq), sf(Fw * Hw / (ha * cosd(bt))), sf(Fw * Hw / (Hw * sind(bt)))),
    fig=fig(*(lambda o, a: [o[0], line(a, (a[1] * tand(35), 0)), dot((a[1] * tand(35), 0)), dot(a), angarc(a, -90, -55, 0.6, r'35$^\circ$', 0.95),
                            force(o[1], 180, 1.0, '300 N', 'above'), vdim(-1.9, 0, 3.6, '4.0 m', 'left'), vdim(-0.45, 0, 2.7, '3.0 m', 'left')])(tilt(90, 3.6, E=None, gl=-2.2, gr=2.6), (0, 2.7)))))

# M38 中：吊臂，水平纜索
Lq, al, wl = 8.0, 50, 6000
Tq = wl / tand(al)
Q.append(mc(2,
    r'一枝長 8.0 m 的輕吊臂 OX 底部以鉸鏈連接於 O，與水平成 50$^\circ$。一件重 6000 N 的貨物以豎直的繩掛在吊臂頂端 X。一條水平纜索由 X 連至右方的豎直桅杆，令吊臂保持靜止，如圖所示。纜索的張力是多少？',
    r'A light crane jib OX of length 8.0 m is hinged at its base O and makes 50$^\circ$ with the horizontal. A load of weight 6000 N hangs by a vertical rope from the top X. A horizontal cable from X to a vertical mast holds the jib at rest, as shown. What is the tension in the cable?',
    N_(Tq), [N_(wl * tand(al)), N_(wl * cosd(al)), '6000 N'], 'A',
    r'對 O 取力矩：貨物的力臂 $8.0\cos50^\circ$，水平纜索的力臂 $8.0\sin50^\circ$。$T(8.0\sin50^\circ)=6000(8.0\cos50^\circ)$，$T=\dfrac{6000}{\tan50^\circ}=%s$ N。%s N：tan 倒轉；%s N：只算了 $6000\cos50^\circ$；6000 N：忽略角度。' % (sf(Tq), sf(wl * tand(al)), sf(wl * cosd(al))),
    r'Moments about O: arm of the load $=8.0\cos50^\circ$, arm of the horizontal cable $=8.0\sin50^\circ$. $T(8.0\sin50^\circ)=6000(8.0\cos50^\circ)$, $T=\dfrac{6000}{\tan50^\circ}=%s$ N. %s N: tan inverted; %s N: only $6000\cos50^\circ$ worked out; 6000 N: angle ignored.' % (sf(Tq), sf(wl * tand(al)), sf(wl * cosd(al))),
    fig=fig(*(lambda o: [o[0], line(o[1], (o[1][0] + 1.3, o[1][1])), wall(o[1][0] + 1.3, 0, o[1][1] + 0.6, 'right'), hang(o[1], 0.8, '6000 N', 1.0, 0.45)])(tilt(50, 3.6, alab=r'50$^\circ$', Llab='8.0 m', gl=-0.8, gr=3.7)))))

# M39 中：斜桿頂端繩與桿垂直
Lq, Wq, al = 4.0, 300, 55
Tq = Wq / 2 * cosd(al)
Q.append(mc(2,
    r'一枝長 4.0 m、重 300 N 的均勻桿 OX 底部 O 以鉸鏈連接地面，與地面成 55$^\circ$。一條繩綁在頂端 X，繩與桿垂直，令桿保持靜止，如圖所示。繩的張力是多少？',
    r'A uniform rod OX of length 4.0 m and weight 300 N is hinged to the ground at O and makes 55$^\circ$ with the ground. A rope tied to the top X, perpendicular to the rod, holds the rod at rest, as shown. What is the tension in the rope?',
    N_(Tq), [N_(Wq / 2 * sind(al)), N_(Wq * cosd(al)), '150 N'], 'D',
    r'對 O 取力矩：繩與桿垂直，力臂 = 4.0 m；重量的力臂 $2.0\cos55^\circ$。$T\times4.0=300\times2.0\cos55^\circ$，$T=150\cos55^\circ=%s$ N。%s N：誤用 sin；%s N：漏了 $\frac12$；150 N：忽略了角度。' % (sf(Tq), sf(Wq / 2 * sind(al)), sf(Wq * cosd(al))),
    r'Moments about O: the rope is perpendicular to the rod, so its arm is 4.0 m; the weight’s arm is $2.0\cos55^\circ$. $T\times4.0=300\times2.0\cos55^\circ$, $T=150\cos55^\circ=%s$ N. %s N: sin used; %s N: factor $\frac12$ missed; 150 N: angle ignored.' % (sf(Tq), sf(Wq / 2 * sind(al)), sf(Wq * cosd(al))),
    fig=fig(*(lambda o: [o[0], line(o[1], pol(o[1], 145, 1.4)), rightang(o[1], 145), pulley(pol(o[1], 145, 1.4)),
                         txt(pol(o[1], 145, 0.8), '$T$', 'above right'), dot(lerp((0, 0), o[1], 0.5)), force(lerp((0, 0), o[1], 0.5), -90, 0.5, '300 N', 'right')])(tilt(55, 3.6, alab=r'55$^\circ$', Llab='4.0 m', gl=-1.4, gr=3.0)))))

# M40 易：豎直抬起木板
Wq, al = 200, 30
Q.append(mc(1,
    r'一塊重 200 N 的均勻木板 OX，一端 O 放在地上，一名工人在另一端 X 施加一個豎直向上的力 $F$，令木板保持靜止並與地面成 30$^\circ$，如圖所示。$F$ 是多少？',
    r'A uniform plank OX of weight 200 N has one end O on the ground. A worker applies a vertically upward force $F$ at the other end X so that the plank stays at rest at 30$^\circ$ to the ground, as shown. What is $F$?',
    '100 N', [N_(Wq / 2 * cosd(al)), N_(Wq / 2 / cosd(al)), '200 N'], 'C',
    r'對 O 取力矩，兩個力都是豎直的：$F(L\cos30^\circ)=200\left(\frac{L}{2}\cos30^\circ\right)$，$\cos30^\circ$ 相消，$F=100$ N。%s N 及 %s N：只在一邊乘或除了 $\cos30^\circ$；200 N：以為 $F$ 要支持整塊木板。' % (sf(Wq / 2 * cosd(al)), sf(Wq / 2 / cosd(al))),
    r'Moments about O, both forces vertical: $F(L\cos30^\circ)=200\left(\frac{L}{2}\cos30^\circ\right)$; $\cos30^\circ$ cancels, $F=100$ N. %s N and %s N: $\cos30^\circ$ applied to one side only; 200 N: $F$ wrongly taken to support the whole plank.' % (sf(Wq / 2 * cosd(al)), sf(Wq / 2 / cosd(al))),
    fig=fig(*(lambda o: [o[0], force(o[1], 90, 1.0, '$F$', 'above'), dot(lerp((0, 0), o[1], 0.5)), force(lerp((0, 0), o[1], 0.5), -90, 0.7, '200 N', 'right')])(tilt(30, 4.0, alab=r'30$^\circ$', gl=-0.8, gr=4.4)))))

# M41 中：與木板垂直的力抬起木板
Wq, al = 260, 40
Fq = Wq / 2 * cosd(al)
Q.append(mc(2,
    r'一塊重 260 N 的均勻木板 OX，一端 O 放在地上。一名工人在 X 端施加一個與木板垂直的力 $F$，令木板保持靜止並與地面成 40$^\circ$，如圖所示。$F$ 是多少？',
    r'A uniform plank OX of weight 260 N has its end O on the ground. A worker applies a force $F$ perpendicular to the plank at end X so that the plank stays at rest at 40$^\circ$ to the ground, as shown. What is $F$?',
    N_(Fq), ['130 N', N_(Wq / 2 * sind(al)), N_(Wq * cosd(al))], 'C',
    r'$F$ 與木板垂直，力臂 $=L$；重量的力臂 $\frac{L}{2}\cos40^\circ$。$FL=260\times\frac{L}{2}\cos40^\circ$，$F=130\cos40^\circ=%s$ N。130 N：忽略角度（那是豎直施力的答案）；%s N：誤用 sin；%s N：漏了 $\frac12$。' % (sf(Fq), sf(Wq / 2 * sind(al)), sf(Wq * cosd(al))),
    r'$F$ is perpendicular to the plank, so its arm is $L$; the weight’s arm is $\frac{L}{2}\cos40^\circ$. $FL=260\times\frac{L}{2}\cos40^\circ$, $F=130\cos40^\circ=%s$ N. 130 N: angle ignored (the answer for a vertical force); %s N: sin used; %s N: factor $\frac12$ missed.' % (sf(Fq), sf(Wq / 2 * sind(al)), sf(Wq * cosd(al))),
    fig=fig(*(lambda o: [o[0], force(o[1], 130, 1.1, '$F$', 'above'), rightang(o[1], 130), dot(lerp((0, 0), o[1], 0.5)),
                         force(lerp((0, 0), o[1], 0.5), -90, 0.6, '260 N', 'right')])(tilt(40, 3.8, alab=r'40$^\circ$', gl=-0.8, gr=3.8)))))

# M42 難：水平力拉住木板上端
Wq, al = 180, 35
Fq = Wq / 2 / tand(al)
Q.append(mc(3,
    r'一塊重 180 N 的均勻木板 OX，下端 O 放在粗糙的地上。一條水平的繩綁在上端 X，令木板保持靜止並與地面成 35$^\circ$，如圖所示。繩的張力是多少？',
    r'A uniform plank OX of weight 180 N has its lower end O on rough ground. A horizontal rope tied to the upper end X holds the plank at rest at 35$^\circ$ to the ground, as shown. What is the tension in the rope?',
    N_(Fq), [N_(Wq / 2 * tand(al)), N_(Wq / tand(al)), '90 N'], 'D',
    r'對 O 取力矩：水平繩的力臂是 X 的高度 $L\sin35^\circ$，重量的力臂 $\frac{L}{2}\cos35^\circ$。$T L\sin35^\circ=180\times\frac{L}{2}\cos35^\circ$，$T=\dfrac{90}{\tan35^\circ}=%s$ N。%s N：tan 倒轉；%s N：漏了 $\frac12$；90 N：忽略了角度。' % (sf(Fq), sf(Wq / 2 * tand(al)), sf(Wq / tand(al))),
    r'Moments about O: the arm of the horizontal rope is the height of X, $L\sin35^\circ$; the weight’s arm is $\frac{L}{2}\cos35^\circ$. $TL\sin35^\circ=180\times\frac{L}{2}\cos35^\circ$, $T=\dfrac{90}{\tan35^\circ}=%s$ N. %s N: tan inverted; %s N: factor $\frac12$ missed; 90 N: angle ignored.' % (sf(Fq), sf(Wq / 2 * tand(al)), sf(Wq / tand(al))),
    fig=fig(*(lambda o: [o[0], line(o[1], (o[1][0] + 1.2, o[1][1])), wall(o[1][0] + 1.2, 0, o[1][1] + 0.6, 'right'),
                         txt((o[1][0] + 0.8, o[1][1]), '$T$', 'above')])(tilt(35, 3.8, alab=r'35$^\circ$', gl=-0.8, gr=4.3)))))

# M43 中：三種施力方向比較
Q.append(mc(2,
    r'一塊均勻木板 OX 的 O 端放在地上，要在 X 端施力令木板靜止於與地面成 30$^\circ$ 的位置。$F_1$ 豎直向上，$F_2$ 與木板垂直，$F_3$ 水平（O 端有足夠摩擦力），如圖所示。三個力（各自單獨使用時）所需的大小按由小至大排列是',
    r'A uniform plank OX has end O on the ground. A force is applied at X to hold the plank at rest at 30$^\circ$ to the ground. $F_1$ is vertically upwards, $F_2$ is perpendicular to the plank and $F_3$ is horizontal (there is enough friction at O), as shown. Arrange the magnitudes of the forces needed (each used alone) in ascending order.',
    (r'$F_2$、$F_1$、$F_3$', r'$F_2$, $F_1$, $F_3$'), [(r'$F_1$、$F_2$、$F_3$', r'$F_1$, $F_2$, $F_3$'), (r'$F_3$、$F_1$、$F_2$', r'$F_3$, $F_1$, $F_2$'), (r'$F_1$、$F_3$、$F_2$', r'$F_1$, $F_3$, $F_2$')], 'A',
    r'設重量 $W$。$F_1=\frac{W}{2}=0.50W$；$F_2=\frac{W}{2}\cos30^\circ=%sW$（力臂最大，等於板長）；$F_3=\dfrac{W}{2\tan30^\circ}=%sW$（力臂只是 X 的高度）。所以 $F_2<F_1<F_3$。' % (sf(0.5 * cosd(30)), sf(0.5 / tand(30))),
    r'Let the weight be $W$. $F_1=\frac{W}{2}=0.50W$; $F_2=\frac{W}{2}\cos30^\circ=%sW$ (largest arm, equal to the plank length); $F_3=\dfrac{W}{2\tan30^\circ}=%sW$ (arm is only the height of X). Hence $F_2<F_1<F_3$.' % (sf(0.5 * cosd(30)), sf(0.5 / tand(30))),
    fig=fig(*(lambda o: [o[0], force(o[1], 90, 1.1, '$F_1$', 'above'), force(o[1], 120, 1.1, '$F_2$', 'above left'), rightang(o[1], 120),
                         force(o[1], 0, 1.1, '$F_3$', 'right')])(tilt(30, 3.8, alab=r'30$^\circ$', gl=-0.8, gr=4.8)))))

# M44 易：豎直力的力臂
Q.append(mc(1,
    r'一枝長 $L$ 的桿 OX 可繞 O 轉動，桿與水平成 $\theta$。一個豎直向下的力作用於 X。這個力對 O 的力臂是多少？',
    r'A rod OX of length $L$ can turn about O and makes an angle $\theta$ with the horizontal. A vertically downward force acts at X. What is the moment arm of this force about O?',
    r'$L\cos\theta$', [r'$L\sin\theta$', r'$L$', r'$L\tan\theta$'], 'B',
    r'豎直力的作用線與 O 的垂直距離就是 X 與 O 的水平距離 $L\cos\theta$。$L\sin\theta$ 是 X 的高度（水平力的力臂）；$L$ 只在力與桿垂直時才對。',
    r'The perpendicular distance from O to the line of a vertical force is the horizontal distance from O to X, $L\cos\theta$. $L\sin\theta$ is the height of X (the arm of a horizontal force); $L$ applies only if the force is perpendicular to the rod.'))

# M45 易：力與桿成角
Q.append(mc(1,
    r'一個力 $F$ 作用於桿 OX 的 X 端，OX $=d$，$F$ 與桿成 $\phi$，如圖所示。$F$ 對 O 的力矩是多少？',
    r'A force $F$ acts at end X of a rod OX, where OX $=d$. $F$ makes an angle $\phi$ with the rod, as shown. What is the moment of $F$ about O?',
    r'$Fd\sin\phi$', [r'$Fd\cos\phi$', r'$Fd$', r'$Fd\tan\phi$'], 'D',
    r'O 至 $F$ 的作用線的垂直距離 $=d\sin\phi$，所以力矩 $=Fd\sin\phi$。$Fd\cos\phi$ 是誤用了沿桿的分量；$Fd$ 只在 $\phi=90^\circ$ 時成立。',
    r'The perpendicular distance from O to the line of action of $F$ is $d\sin\phi$, so the moment is $Fd\sin\phi$. $Fd\cos\phi$ wrongly uses the component along the rod; $Fd$ holds only when $\phi=90^\circ$.',
    fig=fig(*(lambda o: [o[0], r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (o[1][0], o[1][1], pol(o[1], 25, 1.0)[0], pol(o[1], 25, 1.0)[1]),
                         force(o[1], 85, 1.2, '$F$', 'above'), angarc(o[1], 25, 85, 0.55, r'$\phi$', 0.85),
                         dim((0, 0), o[1], '$d$', -0.4), txt((0, 0), 'O', 'left', ',xshift=-2pt')])(tilt(25, 3.4, O='', E='X', base='none')))))

# M46 易：釣魚竿
Lq, al, wf = 2.4, 40, 15
M = wf * Lq * cosd(al)
Q.append(mc(1,
    r'一名釣魚者手持一枝長 2.4 m 的輕釣魚竿，釣魚竿與水平成 40$^\circ$。一條重 15 N 的魚以豎直的魚絲掛在竿尖。魚的重量對竿的後端（釣魚者的手）的力矩是多少？',
    r'An angler holds a light fishing rod of length 2.4 m at 40$^\circ$ to the horizontal. A fish of weight 15 N hangs from the tip on a vertical line. What is the moment of the fish’s weight about the rear end of the rod (the angler’s hand)?',
    NM(M), [NM(wf * Lq * sind(al)), NM(wf * Lq, 3), NM(wf * Lq / 2 * cosd(al))], 'C',
    r'力臂是竿尖與後端的水平距離 $2.4\cos40^\circ$ m，力矩 $=15\times2.4\cos40^\circ=%s$ N m。%s N m：誤用 sin；36.0 N m：用了竿長；%s N m：誤把魚的重量放在竿的中點。' % (sf(M), sf(wf * Lq * sind(al)), sf(wf * Lq / 2 * cosd(al))),
    r'The moment arm is the horizontal distance from the tip to the rear end, $2.4\cos40^\circ$ m. Moment $=15\times2.4\cos40^\circ=%s$ N m. %s N m: sin used; 36.0 N m: rod length used; %s N m: the fish’s weight wrongly placed at the middle of the rod.' % (sf(M), sf(wf * Lq * sind(al)), sf(wf * Lq / 2 * cosd(al)))))

# M47 中：梯子對梯腳的力矩方程
Q.append(mc(2,
    r'一把長 $L$、重 $W$ 的均勻梯子靠在光滑的豎直牆上，與地面成 $\theta$。牆對梯子的作用力為 $P$。對梯腳取力矩，下列哪一條方程正確？',
    r'A uniform ladder of length $L$ and weight $W$ leans against a smooth vertical wall at $\theta$ to the ground. The force exerted by the wall on the ladder is $P$. Taking moments about the foot, which equation is correct?',
    r'$PL\sin\theta=W\dfrac{L}{2}\cos\theta$', [r'$PL\cos\theta=W\dfrac{L}{2}\sin\theta$', r'$PL=W\dfrac{L}{2}$', r'$PL\sin\theta=WL\cos\theta$'], 'A',
    r'$P$ 水平，力臂是梯頂的高度 $L\sin\theta$；$W$ 豎直作用於中點，力臂是水平距離 $\frac{L}{2}\cos\theta$。第二項 sin 與 cos 對調；第三項忽略了角度；第四項把重量放在梯頂。',
    r'$P$ is horizontal, so its arm is the height of the top, $L\sin\theta$; $W$ acts vertically at the mid-point, so its arm is the horizontal distance $\frac{L}{2}\cos\theta$. The second option swaps sin and cos; the third ignores the angle; the fourth puts the weight at the top.'))

# M48 中：斜柱頂端掛燈，水平繩
Lq, Wr, wl, al = 3.0, 240, 150, 70
Tq = (Wr * Lq / 2 + wl * Lq) * cosd(al) / (Lq * sind(al))
Q.append(mc(2,
    r'一枝長 3.0 m、重 240 N 的均勻柱 OX 底部以鉸鏈連接地面，與地面成 70$^\circ$。一盞重 150 N 的燈掛在柱頂 X。一條水平繩由 X 連至牆，令柱保持靜止，如圖所示。繩的張力是多少？',
    r'A uniform pole OX of length 3.0 m and weight 240 N is hinged to the ground at O and makes 70$^\circ$ with the ground. A lamp of weight 150 N hangs from the top X. A horizontal rope from X to a wall holds the pole at rest, as shown. What is the tension in the rope?',
    N_(Tq), [N_(wl / tand(al)), N_((Wr + wl) / tand(al)), N_((Wr / 2 + wl) * tand(al))], 'B',
    r'對 O 取力矩：$T(3.0\sin70^\circ)=240(1.5\cos70^\circ)+150(3.0\cos70^\circ)$，$T=\dfrac{120+150}{\tan70^\circ}=%s$ N。%s N：漏了柱的重量；%s N：柱的重量當作作用於柱頂；%s N：tan 倒轉。' % (sf(Tq), sf(wl / tand(al)), sf((Wr + wl) / tand(al)), sf((Wr / 2 + wl) * tand(al))),
    r'Moments about O: $T(3.0\sin70^\circ)=240(1.5\cos70^\circ)+150(3.0\cos70^\circ)$, $T=\dfrac{120+150}{\tan70^\circ}=%s$ N. %s N: the pole’s weight omitted; %s N: the pole’s weight taken at the top; %s N: tan inverted.' % (sf(Tq), sf(wl / tand(al)), sf((Wr + wl) / tand(al)), sf((Wr / 2 + wl) * tand(al))),
    fig=fig(*(lambda o: [o[0], line(o[1], (o[1][0] - 1.3, o[1][1])), wall(o[1][0] - 1.3, 0, o[1][1] + 0.6, 'left'),
                         force(o[1], -90, 0.6, '150 N', 'right')])(tilt(70, 3.4, alab=r'70$^\circ$', gl=-1.6, gr=2.2)))))

# M49 中：前臂傾斜
Q.append(mc(2,
    r'一名學生手持一個重物，前臂可當作以手肘為轉軸的桿。二頭肌的拉力、前臂的重量及重物的重量都可當作豎直的力。若前臂由水平位置向上抬至與水平成 30$^\circ$ 並保持靜止，二頭肌所需的拉力會怎樣？',
    r'A student holds a load in her hand. The forearm can be treated as a rod pivoted at the elbow. The pull of the biceps, the weight of the forearm and the weight of the load can all be taken as vertical forces. If the forearm is raised from the horizontal to 30$^\circ$ above the horizontal and held still, what happens to the pull needed from the biceps?',
    ('保持不變', 'it remains unchanged'), [('增加', 'it increases'), ('減少', 'it decreases'), ('變為零', 'it becomes zero')], 'C',
    r'三個力都是豎直的，各自的力臂都由 $d$ 變為 $d\cos30^\circ$，力矩方程兩邊同乘 $\cos30^\circ$，可以相消，所以拉力不變。',
    r'All three forces are vertical, so every moment arm changes from $d$ to $d\cos30^\circ$. Both sides of the moment equation are multiplied by $\cos30^\circ$, which cancels, so the pull is unchanged.'))

# M50 難：吊橋升起，鐵鏈連城樓
Lq, Wq, al, ph = 6.0, 5000, 30, 70
Tq = Wq * Lq / 2 * cosd(al) / (Lq * sind(ph))
Q.append(mc(3,
    r'一道長 6.0 m、重 5000 N 的均勻吊橋 AC 以鉸鏈連接於 A。吊橋升起至與水平成 30$^\circ$ 時，由橋端 C 連至城樓 D 點的鐵鏈與吊橋成 70$^\circ$，如圖所示。鐵鏈的張力是多少？',
    r'A uniform drawbridge AC of length 6.0 m and weight 5000 N is hinged at A. When the bridge has been raised to 30$^\circ$ above the horizontal, the chain from the end C to point D on the tower makes 70$^\circ$ with the bridge, as shown. What is the tension in the chain?',
    N_(Tq), [N_(Wq / 2 / sind(ph)), N_(Wq / 2 * sind(al) / sind(ph)), N_(Wq * cosd(al) / sind(ph))], 'D',
    r'對 A 取力矩：重量的力臂 $3.0\cos30^\circ$，鐵鏈的力臂 $6.0\sin70^\circ$。$T(6.0\sin70^\circ)=5000(3.0\cos30^\circ)$，$T=%s$ N。%s N：漏了 $\cos30^\circ$（以為橋仍水平）；%s N：重量的力臂誤用 sin；%s N：重量當作作用於 C。' % (sf(Tq), sf(Wq / 2 / sind(ph)), sf(Wq / 2 * sind(al) / sind(ph)), sf(Wq * cosd(al) / sind(ph))),
    r'Moments about A: the weight’s arm is $3.0\cos30^\circ$ and the chain’s arm is $6.0\sin70^\circ$. $T(6.0\sin70^\circ)=5000(3.0\cos30^\circ)$, $T=%s$ N. %s N: $\cos30^\circ$ omitted (bridge treated as horizontal); %s N: sin used for the weight’s arm; %s N: the weight taken at C.' % (sf(Tq), sf(Wq / 2 / sind(ph)), sf(Wq / 2 * sind(al) / sind(ph)), sf(Wq * cosd(al) / sind(ph))),
    fig=fig(bridge(al, 3.0, phi=ph, phlab=r'70$^\circ$', alab=r'30$^\circ$'))))

# =====================================================================
# SQ 30 題
# =====================================================================

# SQ1 易：梯子基本
Lq, Wq, th = 4.0, 160, 60
M = Wq * Lq / 2 * cosd(th)
Pw = M / (Lq * sind(th))
Q.append(sq(1,
    r'一把長 4.0 m、重 160 N 的均勻梯子 AB 靠在光滑的豎直牆上，梯腳 A 放在粗糙的水平地面上，梯子與地面成 60$^\circ$，如圖所示。',
    r'A uniform ladder AB of length 4.0 m and weight 160 N leans against a smooth vertical wall with its foot A on rough horizontal ground. The ladder makes 60$^\circ$ with the ground, as shown.',
    [P(2, 3, r'寫出作用於梯子的四個力及各力的方向。', r'Name the four forces acting on the ladder and state the direction of each.',
       r'重量（中點，豎直向下）；牆的法向力（B，水平離開牆）；地面的法向力（A，豎直向上）；地面的摩擦力（A，水平指向牆）。全部正確 2，兩至三個正確 1', r'Weight (mid-point, vertically down); normal force from the wall (at B, horizontal, away from the wall); normal force from the ground (at A, vertically up); friction from the ground (at A, horizontal, towards the wall). All correct 2; two or three correct 1', '2'),
     P(2, 3, r'求梯子的重量對 A 的力矩。', r'Find the moment of the weight of the ladder about A.',
       r'力臂 $=2.0\cos60^\circ=1.0$ m (1M)；力矩 $=160\times1.0=%s$ N m (1A)' % sf(M), r'Arm $=2.0\cos60^\circ=1.0$ m (1M); moment $=160\times1.0=%s$ N m (1A)' % sf(M), '1M+1A'),
     P(2, 3, r'求牆對梯子的作用力。', r'Find the force exerted by the wall on the ladder.',
       r'$P(4.0\sin60^\circ)=160$ (1M)；$P=%s$ N (1A)' % sf(Pw), r'$P(4.0\sin60^\circ)=160$ (1M); $P=%s$ N (1A)' % sf(Pw), '1M+1A')],
    fig=fig(ladder(th, 4.0, alab=r'60$^\circ$', Llab='4.0 m'))))

# SQ2 易：水平吊橋
Lq, Wq, ph = 9.0, 7200, 35
M = Wq * Lq / 2
armq = Lq * sind(ph)
Tq = M / armq
Q.append(sq(1,
    r'一道長 9.0 m、重 7200 N 的均勻吊橋 AC 以鉸鏈連接於 A，保持水平。一條鐵鏈由橋端 C 連至城樓上的 D 點，鐵鏈與吊橋成 35$^\circ$，如圖所示。',
    r'A uniform drawbridge AC of length 9.0 m and weight 7200 N is hinged at A and held horizontal. A chain runs from the end C to point D on the tower, making 35$^\circ$ with the bridge, as shown.',
    [P(2, 2, r'求吊橋的重量對 A 的力矩。', r'Find the moment of the weight of the bridge about A.',
       r'$7200\times4.5$ (1M) $=%s$ N m (1A)' % sci(M), r'$7200\times4.5$ (1M) $=%s$ N m (1A)' % sci(M), '1M+1A'),
     P(1, 2, r'求鐵鏈張力對 A 的力臂。', r'Find the moment arm of the chain tension about A.',
       r'$9.0\sin35^\circ=%s$ m (1A)' % sf(armq), r'$9.0\sin35^\circ=%s$ m (1A)' % sf(armq), '1A'),
     P(2, 2, r'求鐵鏈的張力。', r'Find the tension in the chain.',
       r'$T\times%s=%s$ (1M)；$T=%s$ N (1A)' % (sf(armq), sci(M), sci(Tq)), r'$T\times%s=%s$ (1M); $T=%s$ N (1A)' % (sf(armq), sci(M), sci(Tq)), '1M+1A'),
     P(2, 3, r'若把 D 點移低，令鐵鏈與吊橋所成的角減小，解釋鐵鏈的張力會怎樣改變。', r'If D is moved lower so that the angle between the chain and the bridge decreases, explain how the tension in the chain changes.',
       r'鐵鏈的力臂 $L\sin\phi$ 減小 (1)；重量的力矩不變，所以張力增加 (1)', r'The arm of the chain, $L\sin\phi$, decreases (1); the moment of the weight is unchanged, so the tension increases (1)', '1+1')],
    fig=fig(bridge(0, 4.5, phi=ph, phlab=r'35$^\circ$', Llab='9.0 m'))))
assert (sci(M), sf(armq), sci(Tq)) == (r'3.24\times10^{4}', '5.16', r'6.28\times10^{3}'), (sci(M), sf(armq), sci(Tq))

# SQ3 易：燈籠架
Lq, wl, ph = 0.90, 110, 45
M = wl * Lq
Tq = M / (Lq * sind(ph))
Q.append(sq(1,
    r'一枝長 0.90 m 的水平輕桿 OE 以鉸鏈連接牆上的 O 點。一個重 110 N 的燈籠掛在 E 端。一條鋼線由 E 連至牆上的 D 點，與桿成 45$^\circ$，如圖所示。',
    r'A light horizontal rod OE of length 0.90 m is hinged to a wall at O. A lantern of weight 110 N hangs from end E. A steel wire runs from E to point D on the wall, making 45$^\circ$ with the rod, as shown.',
    [P(2, 2, r'求燈籠的重量對 O 的力矩。', r'Find the moment of the lantern’s weight about O.',
       r'$110\times0.90$ (1M) $=%s$ N m (1A)' % sf(M), r'$110\times0.90$ (1M) $=%s$ N m (1A)' % sf(M), '1M+1A'),
     P(2, 3, r'求鋼線的張力。', r'Find the tension in the wire.',
       r'$T(0.90\sin45^\circ)=%s$ (1M)；$T=%s$ N (1A)' % (sf(M), sf(Tq)), r'$T(0.90\sin45^\circ)=%s$ (1M); $T=%s$ N (1A)' % (sf(M), sf(Tq)), '1M+1A'),
     P(1, 2, r'鉸鏈對桿的作用力的水平分量指向牆還是離開牆？', r'Does the horizontal component of the force exerted by the hinge on the rod point towards or away from the wall?',
       r'離開牆（鋼線把桿拉向牆，鉸鏈的水平分量須與之平衡）(1)', r'Away from the wall (the wire pulls the rod towards the wall, so the hinge’s horizontal component must balance it) (1)', '1')],
    fig=fig(bracket(3.0, 1.0, phi=ph, phlab=r'45$^\circ$', loads=[(1.0, '110 N')]) + hdim(0, 3.0, -1.4, '0.90 m', 'below'))))

# SQ4 易：拉索與風
Hq, Fw, bt = 5.0, 240, 40
M = Fw * Hq
Tq = M / (Hq * sind(bt))
Q.append(sq(1,
    r'一枝高 5.0 m 的豎直柱，底部 O 以鉸鏈連接地面。風對柱頂施加一個 240 N 的水平力。一條拉索由柱頂連至地上的木樁，拉索與柱成 40$^\circ$，如圖所示。',
    r'A vertical post of height 5.0 m is hinged to the ground at its base O. The wind exerts a horizontal force of 240 N on the top of the post. A guy rope runs from the top to a peg in the ground, making 40$^\circ$ with the post, as shown.',
    [P(2, 2, r'求風力對 O 的力矩。', r'Find the moment of the wind force about O.',
       r'$240\times5.0$ (1M) $=%s$ N m (1A)' % sf(M, 4), r'$240\times5.0$ (1M) $=%s$ N m (1A)' % sf(M, 4), '1M+1A'),
     P(2, 3, r'求拉索的張力。', r'Find the tension in the rope.',
       r'$T(5.0\sin40^\circ)=1200$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T(5.0\sin40^\circ)=1200$ (1M); $T=%s$ N (1A)' % sf(Tq), '1M+1A'),
     P(2, 3, r'建議一個可以減少拉索張力的方法，並加以解釋。', r'Suggest one way to reduce the tension in the rope and explain.',
       r'把木樁放在離柱較遠的位置（增大拉索與柱的夾角）(1)；拉索的力臂 $5.0\sin\beta$ 增加，所需張力減少 (1)', r'Put the peg farther from the post (larger angle between rope and post) (1); the arm $5.0\sin\beta$ increases, so less tension is needed (1)', '1+1')],
    fig=fig(*(lambda o: [o[0], line(o[1], (3.6 * tand(40), 0)), dot((3.6 * tand(40), 0)), angarc(o[1], -90, -50, 0.6, r'40$^\circ$', 0.95),
                         force(o[1], 180, 1.0, '240 N', 'above'), vdim(-1.6, 0, 3.6, '5.0 m', 'left')])(tilt(90, 3.6, E=None, gl=-2.0, gr=3.4)))))

# SQ5 易：豎直抬起木板
Lq, Wq, al = 2.5, 150, 25
Q.append(sq(1,
    r'一塊長 2.5 m、重 150 N 的均勻木板 OX，O 端放在地上。一名工人在 X 端施加一個豎直向上的力 $F$，令木板靜止並與地面成 25$^\circ$，如圖所示。',
    r'A uniform plank OX of length 2.5 m and weight 150 N has end O on the ground. A worker applies a vertically upward force $F$ at end X so that the plank is at rest at 25$^\circ$ to the ground, as shown.',
    [P(2, 3, r'對 O 取力矩，求 $F$。', r'By taking moments about O, find $F$.',
       r'$F(2.5\cos25^\circ)=150(1.25\cos25^\circ)$ (1M)；$F=75$ N (1A)', r'$F(2.5\cos25^\circ)=150(1.25\cos25^\circ)$ (1M); $F=75$ N (1A)', '1M+1A'),
     P(2, 3, r'工人保持施力豎直，把木板慢慢抬高至 50$^\circ$。所需的力會怎樣？解釋你的答案。', r'Keeping his force vertical, the worker slowly raises the plank to 50$^\circ$. What happens to the force needed? Explain.',
       r'保持 75 N 不變 (1)；兩個力都是豎直的，力臂都乘以 $\cos\theta$，互相抵消 (1)', r'It stays at 75 N (1); both forces are vertical, so both arms contain $\cos\theta$, which cancels (1)', '1+1')],
    fig=fig(*(lambda o: [o[0], force(o[1], 90, 1.0, '$F$', 'above'), dot(lerp((0, 0), o[1], 0.5)), force(lerp((0, 0), o[1], 0.5), -90, 0.6, '150 N', 'right')])(tilt(25, 4.0, alab=r'25$^\circ$', Llab='2.5 m', gl=-0.8, gr=4.4)))))

# SQ6 易：吊臂
Lq, al, wl = 10.0, 60, 8000
M = wl * Lq * cosd(al)
Tq = M / (Lq * sind(al))
Q.append(sq(1,
    r'一枝長 10.0 m 的輕吊臂 OX 底部以鉸鏈連接於 O，與水平成 60$^\circ$。一件重 8000 N 的貨物以豎直的繩掛在 X。一條水平纜索由 X 連至桅杆，令吊臂靜止，如圖所示。',
    r'A light crane jib OX of length 10.0 m is hinged at O and makes 60$^\circ$ with the horizontal. A load of weight 8000 N hangs by a vertical rope from X. A horizontal cable from X to a mast holds the jib at rest, as shown.',
    [P(2, 2, r'求貨物的重量對 O 的力矩。', r'Find the moment of the load’s weight about O.',
       r'力臂 $=10.0\cos60^\circ=5.0$ m (1M)；力矩 $=%s$ N m (1A)' % sci(M), r'Arm $=10.0\cos60^\circ=5.0$ m (1M); moment $=%s$ N m (1A)' % sci(M), '1M+1A'),
     P(1, 2, r'求纜索張力對 O 的力臂。', r'Find the moment arm of the cable tension about O.',
       r'$10.0\sin60^\circ=%s$ m (1A)' % sf(Lq * sind(al)), r'$10.0\sin60^\circ=%s$ m (1A)' % sf(Lq * sind(al)), '1A'),
     P(2, 2, r'求纜索的張力。', r'Find the tension in the cable.',
       r'$T\times%s=%s$ (1M)；$T=%s$ N (1A)' % (sf(Lq * sind(al)), sci(M), sf(Tq)), r'$T\times%s=%s$ (1M); $T=%s$ N (1A)' % (sf(Lq * sind(al)), sci(M), sf(Tq)), '1M+1A')],
    fig=fig(*(lambda o: [o[0], line(o[1], (o[1][0] + 1.2, o[1][1])), wall(o[1][0] + 1.2, 0, o[1][1] + 0.6, 'right'), hang(o[1], 0.8, '8000 N', 1.0, 0.45)])(tilt(60, 3.8, alab=r'60$^\circ$', Llab='10.0 m', gl=-0.8, gr=3.3)))))

# SQ7 易：梯子尺寸
Wq, xq, hq, Lq = 120, 1.0, 2.4, 2.6
Pw = Wq * xq / 2 / hq
Q.append(sq(1,
    r'一把長 2.6 m、重 120 N 的均勻梯子 AB 靠在光滑的豎直牆上。梯腳 A 與牆相距 1.0 m，梯頂 B 離地 2.4 m，如圖所示。',
    r'A uniform ladder AB of length 2.6 m and weight 120 N leans against a smooth vertical wall. The foot A is 1.0 m from the wall and the top B is 2.4 m above the ground, as shown.',
    [P(1, 2, r'梯子的重量對 A 的力臂是多少？', r'What is the moment arm of the ladder’s weight about A?',
       r'0.50 m (1A)', r'0.50 m (1A)', '1A'),
     P(1, 2, r'牆對梯子的作用力對 A 的力臂是多少？', r'What is the moment arm of the wall’s force about A?',
       r'2.4 m (1A)', r'2.4 m (1A)', '1A'),
     P(2, 3, r'求牆對梯子的作用力。', r'Find the force exerted by the wall on the ladder.',
       r'$P\times2.4=120\times0.50$ (1M)；$P=%s$ N (1A)' % sf(Pw, 2), r'$P\times2.4=120\times0.50$ (1M); $P=%s$ N (1A)' % sf(Pw, 2), '1M+1A'),
     P(1, 2, r'地面對梯腳的摩擦力是多少？', r'What is the friction exerted by the ground on the foot?',
       r'%s N（水平方向合力為零，$f=P$）(1A)' % sf(Pw, 2), r'%s N (horizontal forces balance, $f=P$) (1A)' % sf(Pw, 2), '1A')],
    fig=fig(ladder(atand(hq / xq), 3.6, xdim='1.0 m', hdim='2.4 m', Llab='2.6 m'))))

# SQ8 易：釣魚竿
Lq, al, wf, dq = 3.0, 35, 20, 0.50
M = wf * Lq * cosd(al)
Fq = wf * Lq / dq
Q.append(sq(1,
    r'一枝長 3.0 m 的輕釣魚竿與水平成 35$^\circ$。釣魚者的一隻手握着竿的後端 R，另一隻手在離 R 0.50 m（沿竿量度）處向上托着竿。一條重 20 N 的魚以豎直的魚絲掛在竿尖。設所有力都是豎直的。',
    r'A light fishing rod of length 3.0 m makes 35$^\circ$ with the horizontal. The angler holds the rear end R with one hand and pushes up on the rod with the other hand 0.50 m from R (measured along the rod). A fish of weight 20 N hangs on a vertical line from the tip. Assume all forces are vertical.',
    [P(2, 3, r'求魚的重量對 R 的力矩。', r'Find the moment of the fish’s weight about R.',
       r'$20\times3.0\cos35^\circ$ (1M) $=%s$ N m (1A)' % sf(M), r'$20\times3.0\cos35^\circ$ (1M) $=%s$ N m (1A)' % sf(M), '1M+1A'),
     P(2, 3, r'求前面那隻手向上托的力。', r'Find the upward force exerted by the front hand.',
       r'$F(0.50\cos35^\circ)=%s$ (1M)；$F=%s$ N (1A)' % (sf(M), sf(Fq)), r'$F(0.50\cos35^\circ)=%s$ (1M); $F=%s$ N (1A)' % (sf(M), sf(Fq)), '1M+1A'),
     P(1, 2, r'解釋為何 (b) 的答案與竿的傾角無關。', r'Explain why the answer to (b) does not depend on the angle of the rod.',
       r'兩個力都是豎直的，力臂都含 $\cos35^\circ$，互相抵消。(1)', r'Both forces are vertical, so both arms contain $\cos35^\circ$, which cancels. (1)', '1')],
    fig=fig(*(lambda o: [o[0], force(pol((0, 0), 35, 0.5 / 3.0 * 4.2), 90, 0.8, '$F$', 'above'), r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (o[1][0], o[1][1], o[1][0], o[1][1] - 1.2),
                         r'\fill (%.3f,%.3f) ellipse (0.25 and 0.12);' % (o[1][0], o[1][1] - 1.32), txt((o[1][0] + 0.25, o[1][1] - 1.32), '20 N', 'right')])(tilt(35, 4.2, O='R', E=None, base='none', rodw='1.6pt', alab=r'35$^\circ$')))))

# SQ9 易：活門
Lq, Wq, al = 1.2, 90, 60
arm = Lq / 2 * cosd(al)
T1 = Wq * arm / Lq
Q.append(sq(1,
    r'一道長 1.2 m、重 90 N 的均勻活門 OX 以鉸鏈連接地板上的 O 點。一條繩綁在活門邊緣 X，繩與活門垂直，令活門靜止於與地板成 60$^\circ$ 的位置，如圖所示。',
    r'A uniform trapdoor OX of length 1.2 m and weight 90 N is hinged to the floor at O. A rope tied to the edge X, perpendicular to the trapdoor, holds it at rest at 60$^\circ$ to the floor, as shown.',
    [P(1, 2, r'求活門的重量對 O 的力臂。', r'Find the moment arm of the trapdoor’s weight about O.',
       r'$0.60\cos60^\circ=%s$ m (1A)' % sf(arm, 2), r'$0.60\cos60^\circ=%s$ m (1A)' % sf(arm, 2), '1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the rope.',
       r'$T\times1.2=90\times0.30$ (1M)；$T=%s$ N (1A)' % sf(T1), r'$T\times1.2=90\times0.30$ (1M); $T=%s$ N (1A)' % sf(T1), '1M+1A'),
     P(2, 3, r'若改為在 X 豎直向上拉，所需的拉力是多少？', r'If the rope at X is pulled vertically upwards instead, what pull is needed?',
       r'$F(1.2\cos60^\circ)=90(0.60\cos60^\circ)$ (1M)；$F=45$ N (1A)', r'$F(1.2\cos60^\circ)=90(0.60\cos60^\circ)$ (1M); $F=45$ N (1A)', '1M+1A')],
    fig=fig(*(lambda o: [o[0], line(o[1], pol(o[1], 150, 1.3)), pulley(pol(o[1], 150, 1.3)), rightang(o[1], 150), txt(pol(o[1], 150, 0.7), '$T$', 'above right')])(tilt(60, 3.2, alab=r'60$^\circ$', Llab='1.2 m', gl=-1.0, gr=2.4)))))

# SQ10 中：梯子有人
Lq, Wq, th, w, dq = 5.0, 200, 65, 700, 3.5
Pw = (Wq * Lq / 2 + w * dq) * cosd(th) / (Lq * sind(th))
R = math.hypot(Wq + w, Pw)
Q.append(sq(2,
    r'一把長 5.0 m、重 200 N 的均勻梯子 AB 靠在光滑的豎直牆上，與粗糙的水平地面成 65$^\circ$。一名重 700 N 的工人站在梯上，與 A 沿梯子相距 3.5 m，如圖所示。',
    r'A uniform ladder AB of length 5.0 m and weight 200 N leans against a smooth vertical wall at 65$^\circ$ to the rough horizontal ground. A worker of weight 700 N stands on the ladder 3.5 m from A measured along the ladder, as shown.',
    [P(3, 4, r'對 A 取力矩，求牆對梯子的作用力 $P$。', r'By taking moments about A, find the force $P$ exerted by the wall on the ladder.',
       r'$P(5.0\sin65^\circ)$ (1M) $=200(2.5\cos65^\circ)+700(3.5\cos65^\circ)$ (1M)；$P=%s$ N (1A)' % sf(Pw), r'$P(5.0\sin65^\circ)$ (1M) $=200(2.5\cos65^\circ)+700(3.5\cos65^\circ)$ (1M); $P=%s$ N (1A)' % sf(Pw), '1M+1M+1A'),
     P(2, 2, r'求地面對梯腳的摩擦力及法向力。', r'Find the friction and the normal force exerted by the ground on the foot.',
       r'摩擦力 $=%s$ N（指向牆）(1A)；法向力 $=900$ N (1A)' % sf(Pw), r'Friction $=%s$ N (towards the wall) (1A); normal force $=900$ N (1A)' % sf(Pw), '1A+1A'),
     P(2, 3, r'求地面對梯腳的總作用力的大小。', r'Find the magnitude of the total force exerted by the ground on the foot.',
       r'$\sqrt{900^2+%s^2}$ (1M) $=%s$ N (1A)' % (sf(Pw), sf(R)), r'$\sqrt{900^2+%s^2}$ (1M) $=%s$ N (1A)' % (sf(Pw), sf(R)), '1M+1A')],
    fig=fig(ladder(th, 4.0, alab=r'65$^\circ$', Llab='5.0 m', person=(0.7, '700 N')))))

# SQ11 中：最多可爬多遠
Lq, Wq, th, fm, w = 6.5, 260, 62, 300, 750
dq = (fm * Lq * sind(th) - Wq * Lq / 2 * cosd(th)) / (w * cosd(th))
Q.append(sq(2,
    r'一把長 6.5 m、重 260 N 的均勻梯子靠在光滑的豎直牆上，與地面成 62$^\circ$。地面對梯腳的摩擦力最大只可達 300 N。一名重 750 N 的工人沿梯子向上爬。',
    r'A uniform ladder of length 6.5 m and weight 260 N leans against a smooth vertical wall at 62$^\circ$ to the ground. The friction on the foot can be at most 300 N. A worker of weight 750 N climbs up the ladder.',
    [P(1, 2, r'梯子將要滑動時，牆對梯子的作用力是多少？', r'When the ladder is about to slip, what is the force exerted by the wall on the ladder?',
       r'300 N（等於最大摩擦力）(1A)', r'300 N (equal to the maximum friction) (1A)', '1A'),
     P(3, 4, r'求工人沿梯子最多可爬離梯腳多遠。', r'Find how far along the ladder from the foot the worker can climb.',
       r'$300(6.5\sin62^\circ)=260(3.25\cos62^\circ)+750d\cos62^\circ$ (1M+1M)；$d=%s$ m (1A)' % sf(dq), r'$300(6.5\sin62^\circ)=260(3.25\cos62^\circ)+750d\cos62^\circ$ (1M+1M); $d=%s$ m (1A)' % sf(dq), '1M+1M+1A'),
     P(2, 3, r'提出兩個方法，讓工人可以安全地爬到梯頂。', r'Suggest two ways to let the worker climb safely to the top.',
       r'任何兩項：把梯子放得較陡（角度較大）；在梯腳放防滑墊（增大最大摩擦力）；請人在梯腳頂住梯子；用繩把梯腳綁在牆腳。(1+1)', r'Any two: place the ladder more steeply; put a non-slip mat at the foot (larger maximum friction); ask someone to hold the foot; tie the foot to the bottom of the wall with a rope. (1+1)', '1+1')]))

# SQ12 中：光滑地面，繩綁梯腳
Lq, Wq, th, w, dq = 4.0, 150, 70, 600, 3.0
Tq = (Wq * Lq / 2 + w * dq) * cosd(th) / (Lq * sind(th))
Q.append(sq(2,
    r'一把長 4.0 m、重 150 N 的均勻梯子靠在光滑的豎直牆上，梯腳放在光滑的瓷磚地上，並以一條水平繩綁在牆腳，梯子與地面成 70$^\circ$。一名重 600 N 的油漆工人站在梯上，與梯腳沿梯子相距 3.0 m，如圖所示。',
    r'A uniform ladder of length 4.0 m and weight 150 N leans against a smooth vertical wall. Its foot rests on a smooth tiled floor and is tied to the bottom of the wall by a horizontal rope, so that the ladder makes 70$^\circ$ with the floor. A painter of weight 600 N stands on the ladder 3.0 m from the foot measured along the ladder, as shown.',
    [P(1, 2, r'解釋為何需要這條繩。', r'Explain why the rope is needed.',
       r'地面光滑，沒有摩擦力平衡牆的水平作用力，梯腳會滑開。(1)', r'The floor is smooth, so there is no friction to balance the horizontal force from the wall; the foot would slide out. (1)', '1'),
     P(3, 4, r'求繩的張力。', r'Find the tension in the rope.',
       r'對梯腳：$P(4.0\sin70^\circ)=150(2.0\cos70^\circ)+600(3.0\cos70^\circ)$ (1M+1M)；$T=P=%s$ N (1A)' % sf(Tq), r'About the foot: $P(4.0\sin70^\circ)=150(2.0\cos70^\circ)+600(3.0\cos70^\circ)$ (1M+1M); $T=P=%s$ N (1A)' % sf(Tq), '1M+1M+1A'),
     P(2, 3, r'工人再向上爬。繩的張力會怎樣？解釋你的答案。', r'The painter climbs higher. What happens to the tension in the rope? Explain.',
       r'增加 (1)；工人重量對梯腳的力臂增加，牆的作用力（等於張力）須增加 (1)', r'It increases (1); the arm of the painter’s weight about the foot increases, so the wall force (equal to the tension) must increase (1)', '1+1')],
    fig=fig(ladder(th, 4.0, alab=r'70$^\circ$', Llab='4.0 m', person=(0.75, '600 N'), foot_rope='$T$'))))

# SQ13 中：吊橋升起，鐵鏈連城樓
Lq, Wq, al, ph = 5.0, 4000, 40, 75
M = Wq * Lq / 2 * cosd(al)
Tq = M / (Lq * sind(ph))
yD0 = Lq * sind(al) + Lq * cosd(al) * tand(ph - al)  # D 的高度（同一固定點）
ph0 = atand(yD0 / Lq)  # 吊橋水平時鐵鏈與橋的夾角
T0 = Wq * Lq / 2 / (Lq * sind(ph0))
Q.append(sq(2,
    r'一道長 5.0 m、重 4000 N 的均勻吊橋 AC 以鉸鏈連接於 A。吊橋被升起至與水平成 40$^\circ$ 時，由橋端 C 連至城樓 D 點的鐵鏈與吊橋成 75$^\circ$，如圖所示。',
    r'A uniform drawbridge AC of length 5.0 m and weight 4000 N is hinged at A. When it has been raised to 40$^\circ$ above the horizontal, the chain from the end C to point D on the tower makes 75$^\circ$ with the bridge, as shown.',
    [P(2, 3, r'求吊橋的重量對 A 的力矩。', r'Find the moment of the bridge’s weight about A.',
       r'$4000\times2.5\cos40^\circ$ (1M) $=%s$ N m (1A)' % sf(M), r'$4000\times2.5\cos40^\circ$ (1M) $=%s$ N m (1A)' % sf(M), '1M+1A'),
     P(2, 3, r'求鐵鏈的張力。', r'Find the tension in the chain.',
       r'$T(5.0\sin75^\circ)=%s$ (1M)；$T=%s$ N (1A)' % (sf(M), sf(Tq)), r'$T(5.0\sin75^\circ)=%s$ (1M); $T=%s$ N (1A)' % (sf(M), sf(Tq)), '1M+1A'),
     P(2, 3, r'鐵鏈連於城樓上同一固定點 D。吊橋水平時，鐵鏈與橋成 %s$^\circ$，張力為 %s N。解釋為何吊橋升起後張力較小。' % (sf(ph0), sf(T0)), r'The chain is attached to the same fixed point D on the tower. When the bridge is horizontal the chain makes %s$^\circ$ with it and the tension is %s N. Explain why the tension is smaller after the bridge is raised.' % (sf(ph0), sf(T0)),
       r'升起後重量的力臂（$2.5\cos\theta$）減少 (1)；鐵鏈與橋的夾角增大，鐵鏈的力臂增加 (1)', r'After raising, the arm of the weight ($2.5\cos\theta$) decreases (1); the angle between chain and bridge increases, so the chain’s arm increases (1)', '1+1')],
    fig=fig(bridge(al, 3.0, phi=ph, phlab=r'75$^\circ$', alab=r'40$^\circ$'))))

# SQ14 中：吊橋上有車，鉸鏈作用力
Lq, Wq, ph, wc, dc = 8.0, 6000, 50, 9000, 2.0
Tq = (Wq * Lq / 2 + wc * dc) / (Lq * sind(ph))
H = Tq * cosd(ph)
V = Wq + wc - Tq * sind(ph)
Q.append(sq(2,
    r'一道長 8.0 m、重 6000 N 的均勻吊橋 AC 以鉸鏈連接於 A，保持水平。一條鐵鏈綁在橋端 C，與吊橋成 50$^\circ$。一輛重 9000 N 的汽車停在橋上，與 A 相距 2.0 m，如圖所示。',
    r'A uniform drawbridge AC of length 8.0 m and weight 6000 N is hinged at A and held horizontal. A chain is tied to the end C, making 50$^\circ$ with the bridge. A car of weight 9000 N stops on the bridge 2.0 m from A, as shown.',
    [P(3, 4, r'求鐵鏈的張力。', r'Find the tension in the chain.',
       r'$T(8.0\sin50^\circ)$ (1M) $=6000\times4.0+9000\times2.0$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T(8.0\sin50^\circ)$ (1M) $=6000\times4.0+9000\times2.0$ (1M); $T=%s$ N (1A)' % sf(Tq), '1M+1M+1A'),
     P(2, 2, r'求鉸鏈對吊橋的作用力的水平分量。', r'Find the horizontal component of the force exerted by the hinge on the bridge.',
       r'$T\cos50^\circ$ (1M) $=%s$ N（指離城樓）(1A)' % sf(H), r'$T\cos50^\circ$ (1M) $=%s$ N (away from the tower) (1A)' % sf(H), '1M+1A'),
     P(2, 2, r'求鉸鏈對吊橋的作用力的豎直分量。', r'Find the vertical component of the force exerted by the hinge on the bridge.',
       r'$15000-T\sin50^\circ$ (1M) $=%s$ N（向上）(1A)' % sf(V), r'$15000-T\sin50^\circ$ (1M) $=%s$ N (upwards) (1A)' % sf(V), '1M+1A')],
    fig=fig(bridge(0, 4.5, phi=ph, phlab=r'50$^\circ$', Llab='8.0 m', car=(0.25, '9000 N')))))

# SQ15 中：招牌架，纜索連牆（5-12-13）
Lq, Wr, ws, hq = 2.4, 80, 150, 1.0
DEq = math.hypot(Lq, hq)
arm = Lq * hq / DEq
Tq = (Wr * Lq / 2 + ws * Lq) / arm
H = Tq * Lq / DEq
Q.append(sq(2,
    r'一枝長 2.4 m、重 80 N 的均勻水平桿 OE 以鉸鏈連接牆上的 O 點。一塊重 150 N 的招牌掛在 E 端。一條纜索由 E 連至牆上 O 正上方 1.0 m 的 D 點，如圖所示。',
    r'A uniform horizontal rod OE of length 2.4 m and weight 80 N is hinged to a wall at O. A sign of weight 150 N hangs from end E. A cable runs from E to point D on the wall, 1.0 m directly above O, as shown.',
    [P(2, 3, r'求 O 至纜索 DE 的垂直距離。', r'Find the perpendicular distance from O to the cable DE.',
       r'DE $=\sqrt{2.4^2+1.0^2}=%s$ m (1M)；距離 $=\dfrac{2.4\times1.0}{2.6}=%s$ m (1A)' % (sf(DEq, 2), sf(arm)), r'DE $=\sqrt{2.4^2+1.0^2}=%s$ m (1M); distance $=\dfrac{2.4\times1.0}{2.6}=%s$ m (1A)' % (sf(DEq, 2), sf(arm)), '1M+1A'),
     P(2, 3, r'求纜索的張力。', r'Find the tension in the cable.',
       r'$T\times%s=80\times1.2+150\times2.4$ (1M)；$T=%s$ N (1A)' % (sf(arm), sf(Tq)), r'$T\times%s=80\times1.2+150\times2.4$ (1M); $T=%s$ N (1A)' % (sf(arm), sf(Tq)), '1M+1A'),
     P(2, 3, r'求鉸鏈對桿的作用力的水平分量，並註明方向。', r'Find the horizontal component of the force exerted by the hinge on the rod, stating its direction.',
       r'$T\times\dfrac{2.4}{2.6}$ (1M) $=%s$ N，離開牆 (1A)' % sf(H), r'$T\times\dfrac{2.4}{2.6}$ (1M) $=%s$ N, away from the wall (1A)' % sf(H), '1M+1A')],
    fig=fig(bracket(3.36, 1.0, yD=1.4, loads=[(1.0, '150 N')], Wlab='80 N') + hdim(0, 3.36, -1.75, '2.4 m', 'below') + vdim(-0.55, 0, 1.4, '1.0 m', 'left'))))
assert (sf(DEq, 2), sf(arm), sf(Tq), sf(H)) == ('2.6', '0.923', '494', '456'), (sf(DEq, 2), sf(arm), sf(Tq), sf(H))

# SQ16 中：斜伸出的旗杆
Lq, al, wf = 2.0, 30, 40
M = wf * Lq * cosd(al)
Tq = M / (Lq * sind(al))
Xp = pol((0, 0), 30, 3.4)
Q.append(sq(2,
    r'一枝長 2.0 m 的輕旗杆 OX 以鉸鏈連接牆上的 O 點，向上斜伸出，與水平成 30$^\circ$。一面重 40 N 的旗掛在 X 端（可當作作用於 X）。一條水平繩由 X 連至牆，令旗杆靜止，如圖所示。',
    r'A light flagpole OX of length 2.0 m is hinged to a wall at O and projects upwards at 30$^\circ$ to the horizontal. A flag of weight 40 N hangs from end X (take it as acting at X). A horizontal rope from X to the wall holds the pole at rest, as shown.',
    [P(2, 2, r'求旗的重量對 O 的力矩。', r'Find the moment of the flag’s weight about O.',
       r'$40\times2.0\cos30^\circ$ (1M) $=%s$ N m (1A)' % sf(M), r'$40\times2.0\cos30^\circ$ (1M) $=%s$ N m (1A)' % sf(M), '1M+1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the rope.',
       r'力臂 $=2.0\sin30^\circ=1.0$ m (1M)；$T=%s$ N (1A)' % sf(Tq), r'Arm $=2.0\sin30^\circ=1.0$ m (1M); $T=%s$ N (1A)' % sf(Tq), '1M+1A'),
     P(2, 3, r'求鉸鏈對旗杆的作用力的水平分量及豎直分量，並註明方向。', r'Find the horizontal and vertical components of the force exerted by the hinge on the pole, stating their directions.',
       r'水平：%s N，離開牆 (1A)；豎直：40 N，向上 (1A)' % sf(Tq), r'Horizontal: %s N, away from the wall (1A); vertical: 40 N, upwards (1A)' % sf(Tq), '1A+1A')],
    fig=fig(wall(0, -0.8, Xp[1] + 0.6, 'left'), bar((0, 0), Xp), hinge((0, 0)), txt((0, 0), 'O', 'below right', ',yshift=-2pt'), txt(Xp, 'X', 'above right'),
            line(Xp, (0, Xp[1])), r'\draw[dashed,gray] (0,0) -- (1.4,0);', angarc((0, 0), 0, 30, 0.75, r'30$^\circ$', 1.1),
            dim((0, 0), Xp, '2.0 m', 0.45), hang(Xp, 0.5, '40 N', 0.8, 0.42))))

# SQ17 中：桅杆、架空線與拉索
Hq, Wm, Fl, bt = 8.0, 1200, 500, 30
Tq = Fl * Hq / (Hq * sind(bt))
Tv = Tq * cosd(bt)
Q.append(sq(2,
    r'一枝高 8.0 m、重 1200 N 的豎直電線桿，底部 O 以鉸鏈連接地面。桿頂的架空電線對桿頂施加一個 500 N 的水平拉力。一條拉索由桿頂連至地上，在電線另一邊，與桿成 30$^\circ$，如圖所示。',
    r'A vertical utility pole of height 8.0 m and weight 1200 N is hinged to the ground at its base O. An overhead cable exerts a horizontal pull of 500 N on the top of the pole. A guy rope runs from the top to the ground on the other side, making 30$^\circ$ with the pole, as shown.',
    [P(2, 3, r'求拉索的張力。', r'Find the tension in the guy rope.',
       r'$T(8.0\sin30^\circ)=500\times8.0$ (1M)；$T=%s$ N (1A)' % sf(Tq, 4), r'$T(8.0\sin30^\circ)=500\times8.0$ (1M); $T=%s$ N (1A)' % sf(Tq, 4), '1M+1A'),
     P(2, 3, r'求地面對桿底的豎直作用力。', r'Find the vertical force exerted by the ground on the base of the pole.',
       r'拉索張力的豎直分量 $=1000\cos30^\circ=%s$ N（向下）(1M)；$N=1200+%s=%s$ N (1A)' % (sf(Tv), sf(Tv), sf(Wm + Tv)), r'Vertical component of the rope tension $=1000\cos30^\circ=%s$ N (downwards) (1M); $N=1200+%s=%s$ N (1A)' % (sf(Tv), sf(Tv), sf(Wm + Tv)), '1M+1A'),
     P(1, 2, r'證明地面對桿底沒有水平作用力。', r'Show that the ground exerts no horizontal force on the base of the pole.',
       r'拉索張力的水平分量 $=1000\sin30^\circ=500$ N，剛好與電線的拉力平衡。(1)', r'Horizontal component of the rope tension $=1000\sin30^\circ=500$ N, which exactly balances the cable’s pull. (1)', '1')],
    fig=fig(*(lambda o: [o[0], line(o[1], (-3.6 * tand(30), 0)), dot((-3.6 * tand(30), 0)), angarc(o[1], 240, 270, 0.7, r'30$^\circ$', 1.05),
                         force(o[1], 0, 1.0, '500 N', 'above'), vdim(1.0, 0, 3.6, '8.0 m', 'right')])(tilt(90, 3.6, E=None, gl=-2.6, gr=1.8)))))

# SQ18 中：水平繩拉住木板
Lq, Wq, al = 3.0, 240, 40
Tq = Wq / 2 / tand(al)
Q.append(sq(2,
    r'一塊長 3.0 m、重 240 N 的均勻木板 OX，下端 O 放在粗糙的地上，上端 X 以一條水平繩連至右方的牆，木板與地面成 40$^\circ$，如圖所示。',
    r'A uniform plank OX of length 3.0 m and weight 240 N has its lower end O on rough ground. The upper end X is tied by a horizontal rope to a wall on the right, and the plank makes 40$^\circ$ with the ground, as shown.',
    [P(2, 3, r'求繩的張力。', r'Find the tension in the rope.',
       r'$T(3.0\sin40^\circ)=240(1.5\cos40^\circ)$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T(3.0\sin40^\circ)=240(1.5\cos40^\circ)$ (1M); $T=%s$ N (1A)' % sf(Tq), '1M+1A'),
     P(2, 2, r'求地面對 O 端的摩擦力（註明方向）及法向力。', r'Find the friction (stating its direction) and the normal force exerted by the ground on end O.',
       r'摩擦力 %s N，向左 (1A)；法向力 240 N (1A)' % sf(Tq), r'Friction %s N, to the left (1A); normal force 240 N (1A)' % sf(Tq), '1A+1A'),
     P(2, 3, r'若把木板放得較陡，繩仍保持水平，繩的張力會怎樣？解釋你的答案。', r'If the plank is placed more steeply with the rope still horizontal, what happens to the tension? Explain.',
       r'減少 (1)；繩的力臂（X 的高度）增加而重量的力臂減少 (1)', r'It decreases (1); the rope’s arm (height of X) increases while the weight’s arm decreases (1)', '1+1')],
    fig=fig(*(lambda o: [o[0], line(o[1], (o[1][0] + 1.2, o[1][1])), wall(o[1][0] + 1.2, 0, o[1][1] + 0.6, 'right'), dot(lerp((0, 0), o[1], 0.5)),
                         force(lerp((0, 0), o[1], 0.5), -90, 0.6, '240 N', 'right')])(tilt(40, 3.8, alab=r'40$^\circ$', Llab='3.0 m', gl=-0.8, gr=4.1)))))

# SQ19 中：米尺梯子模型實驗
Wm = 1.20
angs = [40, 50, 60, 70]
Fs = [Wm / (2 * tand(a)) for a in angs]
Q.append(sq(2,
    r'一名學生用一把均勻米尺代表梯子。米尺靠在一塊光滑的豎直木板上，下端放在光滑的桌面上，並以一個水平的測力計（彈簧秤）拉住，測力計拉向木板。她改變米尺與桌面所成的角 $\theta$，記錄測力計的讀數 $F$，結果如下表。',
    r'A student uses a uniform metre rule as a model ladder. The rule leans against a smooth vertical board with its lower end on a smooth bench, held by a horizontal newton-meter pulling towards the board. She varies the angle $\theta$ between the rule and the bench and records the reading $F$, as shown in the table.',
    [P(2, 3, r'設米尺重 $W$，證明 $F=\dfrac{W}{2\tan\theta}$。', r'Let the weight of the rule be $W$. Show that $F=\dfrac{W}{2\tan\theta}$.',
       r'對下端取力矩：$P(L\sin\theta)=W\frac{L}{2}\cos\theta$ (1M)；水平方向 $F=P$，所以 $F=\dfrac{W}{2\tan\theta}$ (1)', r'Moments about the lower end: $P(L\sin\theta)=W\frac{L}{2}\cos\theta$ (1M); horizontally $F=P$, so $F=\dfrac{W}{2\tan\theta}$ (1)', '1M+1'),
     P(2, 3, r'用表中 $\theta=50^\circ$ 的數據估算米尺的重量。', r'Use the data for $\theta=50^\circ$ to estimate the weight of the rule.',
       r'$W=2F\tan50^\circ=2\times%s\times\tan50^\circ$ (1M) $=%s$ N (1A)' % (sf(Fs[1]), sf(2 * float(sf(Fs[1])) * tand(50))), r'$W=2F\tan50^\circ=2\times%s\times\tan50^\circ$ (1M) $=%s$ N (1A)' % (sf(Fs[1]), sf(2 * float(sf(Fs[1])) * tand(50))), '1M+1A'),
     P(2, 3, r'若以 $F$ 對 $\dfrac{1}{\tan\theta}$ 作圖，預測圖線的形狀，並說明如何由圖線求 $W$。', r'If $F$ is plotted against $\dfrac{1}{\tan\theta}$, predict the shape of the graph and state how $W$ can be found from it.',
       r'穿過原點的直線 (1)；斜率 $=\frac{W}{2}$，$W=2\times$ 斜率 (1)', r'A straight line through the origin (1); slope $=\frac{W}{2}$, so $W=2\times$ slope (1)', '1+1')],
    fig_zh=table([(r'$\theta$', [r'%d$^\circ$' % a for a in angs]), ('$F$ / N', [sf(f) for f in Fs])], cw=1.3, hw=1.6),
    fig_en=table([(r'$\theta$', [r'%d$^\circ$' % a for a in angs]), ('$F$ / N', [sf(f) for f in Fs])], cw=1.3, hw=1.6)))

# SQ20 中：梯子尺寸＋人
Lq, xq, hq, Wq, w, dq = 3.9, 1.5, 3.6, 180, 600, 2.6
xp = dq * xq / Lq
Pw = (Wq * xq / 2 + w * xp) / hq
Q.append(sq(2,
    r'一把長 3.9 m、重 180 N 的均勻梯子 AB 靠在光滑的豎直牆上。梯腳 A 與牆相距 1.5 m，梯頂 B 離地 3.6 m。一名重 600 N 的人站在梯上的 C 點，AC = 2.6 m（沿梯子量度），如圖所示。',
    r'A uniform ladder AB of length 3.9 m and weight 180 N leans against a smooth vertical wall. The foot A is 1.5 m from the wall and the top B is 3.6 m above the ground. A man of weight 600 N stands at point C on the ladder, where AC = 2.6 m (measured along the ladder), as shown.',
    [P(1, 2, r'求 C 與 A 的水平距離。', r'Find the horizontal distance between C and A.',
       r'$2.6\times\dfrac{1.5}{3.9}=%s$ m (1A)' % sf(xp, 2), r'$2.6\times\dfrac{1.5}{3.9}=%s$ m (1A)' % sf(xp, 2), '1A'),
     P(3, 4, r'求牆對梯子的作用力。', r'Find the force exerted by the wall on the ladder.',
       r'$P\times3.6$ (1M) $=180\times0.75+600\times1.0$ (1M)；$P=%s$ N (1A)' % sf(Pw), r'$P\times3.6$ (1M) $=180\times0.75+600\times1.0$ (1M); $P=%s$ N (1A)' % sf(Pw), '1M+1M+1A'),
     P(1, 2, r'地面對梯腳的摩擦力是多少？', r'What is the friction exerted by the ground on the foot?',
       r'%s N，指向牆 (1A)' % sf(Pw), r'%s N, towards the wall (1A)' % sf(Pw), '1A')],
    fig=fig(ladder(atand(hq / xq), 3.6, xdim='1.5 m', hdim='3.6 m', person=(2.6 / 3.9, 'C', 'below')))))

# SQ21 中：撐桿承托層架
xm, yd, Le, wl = 0.60, 0.80, 1.2, 150
ang = atand(yd / xm)
arm = xm * sind(ang)
Fs_ = wl * Le / arm
Hh = Fs_ * cosd(ang)
Q.append(sq(2,
    r'一枝長 1.2 m 的水平輕桿 OE 以鉸鏈連接牆上的 O 點，一個重 150 N 的花盆掛在 E 端。一枝輕撐桿 DM 由牆上 O 正下方 0.80 m 的 D 點頂住桿上的 M 點，OM = 0.60 m，如圖所示。',
    r'A light horizontal rod OE of length 1.2 m is hinged to a wall at O, and a flower pot of weight 150 N hangs from end E. A light strut DM pushes on the rod at point M from point D on the wall, 0.80 m directly below O. OM = 0.60 m, as shown.',
    [P(2, 3, r'求 O 至撐桿 DM 的作用線的垂直距離。', r'Find the perpendicular distance from O to the line of action of the strut DM.',
       r'DM $=\sqrt{0.60^2+0.80^2}=1.0$ m (1M)；距離 $=\dfrac{0.60\times0.80}{1.0}=%s$ m (1A)' % sf(arm, 2), r'DM $=\sqrt{0.60^2+0.80^2}=1.0$ m (1M); distance $=\dfrac{0.60\times0.80}{1.0}=%s$ m (1A)' % sf(arm, 2), '1M+1A'),
     P(2, 3, r'求撐桿對桿的作用力。', r'Find the force exerted by the strut on the rod.',
       r'$F\times0.48=150\times1.2$ (1M)；$F=%s$ N (1A)' % sf(Fs_), r'$F\times0.48=150\times1.2$ (1M); $F=%s$ N (1A)' % sf(Fs_), '1M+1A'),
     P(2, 3, r'求鉸鏈對桿的作用力的水平分量，並註明方向。', r'Find the horizontal component of the force exerted by the hinge on the rod, stating its direction.',
       r'撐桿的水平分量 $=%s\times\dfrac{0.60}{1.0}=%s$ N，離開牆 (1M)；鉸鏈的水平分量 $=%s$ N，指向牆 (1A)' % (sf(Fs_), sf(Hh), sf(Hh)), r'Horizontal component of the strut force $=%s\times\dfrac{0.60}{1.0}=%s$ N, away from the wall (1M); hinge component $=%s$ N, towards the wall (1A)' % (sf(Fs_), sf(Hh), sf(Hh)), '1M+1A')],
    fig=fig(bracket(3.0, 0.5, yD=-2.0, loads=[(1.0, '150 N')], strut=True, E='M') + txt((3.0, 0.07), 'E', 'above right') +
            hdim(0, 1.5, 0.55, '0.60 m', 'above') + vdim(-0.6, -2.0, 0, '0.80 m', 'left'))))

# SQ22 中：前臂傾斜
db, dw, dbl, Wf, Wb, al = 0.04, 0.15, 0.32, 16, 40, 30
Fb = (Wf * dw + Wb * dbl) / db
Q.append(sq(2,
    r'一名學生手持一個重 40 N 的球，前臂可當作以手肘 O 為轉軸的桿，與水平成 30$^\circ$。二頭肌對前臂施加一個豎直向上的力 $F$，作用點離 O 4.0 cm；前臂重 16 N，重心離 O 15 cm；球離 O 32 cm（全部沿前臂量度），如圖所示。',
    r'A student holds a ball of weight 40 N. Her forearm can be treated as a rod pivoted at the elbow O, at 30$^\circ$ to the horizontal. The biceps exerts a vertically upward force $F$ on the forearm 4.0 cm from O; the forearm weighs 16 N with its centre of gravity 15 cm from O; the ball is 32 cm from O (all measured along the forearm), as shown.',
    [P(3, 4, r'求 $F$。', r'Find $F$.',
       r'$F(0.040\cos30^\circ)$ (1M) $=16(0.15\cos30^\circ)+40(0.32\cos30^\circ)$ (1M)；$F=%s$ N (1A)' % sf(Fb), r'$F(0.040\cos30^\circ)$ (1M) $=16(0.15\cos30^\circ)+40(0.32\cos30^\circ)$ (1M); $F=%s$ N (1A)' % sf(Fb), '1M+1M+1A'),
     P(2, 3, r'該學生認為前臂水平時二頭肌要用較大的力。她說得對嗎？解釋你的答案。', r'The student thinks the biceps needs a larger force when the forearm is horizontal. Is she correct? Explain.',
       r'不對 (1)；所有力都是豎直的，力臂都乘以同一個 $\cos\theta$，互相抵消，$F$ 不變 (1)', r'No (1); all forces are vertical, so every arm is multiplied by the same $\cos\theta$, which cancels; $F$ is unchanged (1)', '1+1')],
    fig=fig(*(lambda o: [o[0], force(pol((0, 0), 30, 0.5), 90, 0.9, '$F$', 'above'), dot(pol((0, 0), 30, 1.875)),
                         force(pol((0, 0), 30, 1.875), -90, 0.7, '16 N', 'below'), r'\draw[fill=gray!25,thick] (%.3f,%.3f) circle (0.3);' % pol(o[1], 30, 0.3),
                         force(pol(o[1], 30, 0.3), -90, 1.0, '40 N', 'below')])(tilt(30, 4.0, O='O', E=None, base='none', alab=r'30$^\circ$')))))

# SQ23 中：車頭蓋撐桿
Lq, Wq, al, dp = 1.4, 180, 40, 0.90
M = Wq * Lq / 2 * cosd(al)
Fv = M / (dp * cosd(al))
Fp = M / dp
Q.append(sq(2,
    r'一塊長 1.4 m、重 180 N 的均勻汽車車頭蓋 OX 以鉸鏈連接於 O，被打開至與水平成 40$^\circ$。一枝豎直的撐桿由車身頂住車頭蓋上的 P 點，OP = 0.90 m（沿車頭蓋量度），如圖所示。',
    r'A uniform car bonnet OX of length 1.4 m and weight 180 N is hinged at O and opened to 40$^\circ$ above the horizontal. A vertical prop rod from the car body pushes on the bonnet at P, where OP = 0.90 m (measured along the bonnet), as shown.',
    [P(2, 3, r'求車頭蓋的重量對 O 的力矩。', r'Find the moment of the bonnet’s weight about O.',
       r'$180\times0.70\cos40^\circ$ (1M) $=%s$ N m (1A)' % sf(M), r'$180\times0.70\cos40^\circ$ (1M) $=%s$ N m (1A)' % sf(M), '1M+1A'),
     P(2, 3, r'求撐桿對車頭蓋的作用力。', r'Find the force exerted by the prop rod on the bonnet.',
       r'$F(0.90\cos40^\circ)=%s$ (1M)；$F=%s$ N (1A)' % (sf(M), sf(Fv)), r'$F(0.90\cos40^\circ)=%s$ (1M); $F=%s$ N (1A)' % (sf(M), sf(Fv)), '1M+1A'),
     P(2, 3, r'若撐桿改為與車頭蓋垂直（仍頂在 P），所需的力會較大還是較小？求這個力。', r'If the prop rod were perpendicular to the bonnet instead (still at P), would the force needed be larger or smaller? Find this force.',
       r'較小 (1)；$F\times0.90=%s$，$F=%s$ N (1A)' % (sf(M), sf(Fp)), r'Smaller (1); $F\times0.90=%s$, $F=%s$ N (1A)' % (sf(M), sf(Fp)), '1+1A')],
    fig=fig(*(lambda o, p: [o[0], line(p, (p[0], 0), 'line width=1.6pt'), dot(p, 'P', 'below right'), dim((0, 0), o[1], '1.4 m', 0.45)])(tilt(40, 3.5, alab=r'40$^\circ$', gl=-0.6, gr=3.2), pol((0, 0), 40, 3.5 * 0.9 / 1.4)))))

# SQ24 中：梯子上人的位置與摩擦力
Lq, Wq, th, w = 4.5, 180, 68, 650
f1 = (Wq * Lq / 2 + w * 1.0) / (Lq * tand(th))
f2 = (Wq * Lq / 2 + w * 4.0) / (Lq * tand(th))
Q.append(sq(2,
    r'一把長 4.5 m、重 180 N 的均勻梯子靠在光滑的豎直牆上，與粗糙的地面成 68$^\circ$。一名重 650 N 的人沿梯子向上爬。',
    r'A uniform ladder of length 4.5 m and weight 180 N leans against a smooth vertical wall at 68$^\circ$ to the rough ground. A man of weight 650 N climbs up the ladder.',
    [P(2, 3, r'當他離梯腳 1.0 m（沿梯子量度）時，求地面對梯腳的摩擦力。', r'When he is 1.0 m from the foot (along the ladder), find the friction on the foot.',
       r'$f(4.5\sin68^\circ)=180(2.25\cos68^\circ)+650(1.0\cos68^\circ)$ (1M)；$f=%s$ N (1A)' % sf(f1), r'$f(4.5\sin68^\circ)=180(2.25\cos68^\circ)+650(1.0\cos68^\circ)$ (1M); $f=%s$ N (1A)' % sf(f1), '1M+1A'),
     P(2, 3, r'當他離梯腳 4.0 m 時，求摩擦力。', r'When he is 4.0 m from the foot, find the friction.',
       r'$f(4.5\sin68^\circ)=180(2.25\cos68^\circ)+650(4.0\cos68^\circ)$ (1M)；$f=%s$ N (1A)' % sf(f2), r'$f(4.5\sin68^\circ)=180(2.25\cos68^\circ)+650(4.0\cos68^\circ)$ (1M); $f=%s$ N (1A)' % sf(f2), '1M+1A'),
     P(2, 3, r'由此解釋為何梯子較容易在人爬到高處時滑動。', r'Hence explain why a ladder is more likely to slip when the person is high up.',
       r'人愈高，所需的摩擦力愈大 (1)；所需摩擦力超過地面可提供的最大摩擦力時，梯子便會滑動 (1)', r'The higher the person, the larger the friction needed (1); when it exceeds the maximum friction the ground can provide, the ladder slips (1)', '1+1')]))

# SQ25 難：鐵鏈連城樓，鉸鏈作用力（3-4-5）
Lq, Hq, Wq = 6.0, 4.5, 4800
Lc = math.hypot(Lq, Hq)
arm = Lq * Hq / Lc
Tq = Wq * Lq / 2 / arm
Hh = Tq * Lq / Lc
Vv = Wq - Tq * Hq / Lc
Rh = math.hypot(Hh, Vv)
Q.append(sq(3,
    r'一道長 6.0 m、重 4800 N 的均勻吊橋 AC 以鉸鏈連接於 A，保持水平。一條鐵鏈由 C 連至城樓上 A 正上方 4.5 m 的 D 點，如圖所示。',
    r'A uniform drawbridge AC of length 6.0 m and weight 4800 N is hinged at A and held horizontal. A chain runs from C to point D on the tower, 4.5 m directly above A, as shown.',
    [P(2, 3, r'求 A 至鐵鏈 CD 的垂直距離。', r'Find the perpendicular distance from A to the chain CD.',
       r'CD $=\sqrt{6.0^2+4.5^2}=7.5$ m (1M)；距離 $=\dfrac{6.0\times4.5}{7.5}=%s$ m (1A)' % sf(arm, 2), r'CD $=\sqrt{6.0^2+4.5^2}=7.5$ m (1M); distance $=\dfrac{6.0\times4.5}{7.5}=%s$ m (1A)' % sf(arm, 2), '1M+1A'),
     P(2, 2, r'求鐵鏈的張力。', r'Find the tension in the chain.',
       r'$T\times3.6=4800\times3.0$ (1M)；$T=%s$ N (1A)' % sf(Tq, 4), r'$T\times3.6=4800\times3.0$ (1M); $T=%s$ N (1A)' % sf(Tq, 4), '1M+1A'),
     P(3, 4, r'求鉸鏈對吊橋的作用力的大小，並描述其方向。', r'Find the magnitude of the force exerted by the hinge on the bridge and describe its direction.',
       r'水平分量 $=4000\times\frac{6.0}{7.5}=%s$ N，豎直分量 $=4800-4000\times\frac{4.5}{7.5}=%s$ N (1M)；大小 $=\sqrt{%s^2+%s^2}=%s$ N (1A)；方向：離開城樓，向上與水平成 $%s^\circ$ (1A)' % (sf(Hh, 4), sf(Vv, 4), sf(Hh, 4), sf(Vv, 4), sf(Rh, 4), sf(atand(Vv / Hh))),
       r'Horizontal component $=4000\times\frac{6.0}{7.5}=%s$ N, vertical component $=4800-4000\times\frac{4.5}{7.5}=%s$ N (1M); magnitude $=\sqrt{%s^2+%s^2}=%s$ N (1A); direction: away from the tower, at $%s^\circ$ above the horizontal (1A)' % (sf(Hh, 4), sf(Vv, 4), sf(Hh, 4), sf(Vv, 4), sf(Rh, 4), sf(atand(Vv / Hh))), '1M+1A+1A')],
    fig=fig(bridge(0, 4.5, yD=3.375, Llab='6.0 m', Hlab='4.5 m', Wlab='4800 N'))))

# SQ26 難：最小角度
Lq, Wq, w, fm = 5.0, 200, 600, 350
th1 = atand((Wq / 2 + w) / fm)
th2 = atand((Wq / 2 + w / 2) / fm)
Q.append(sq(3,
    r'一把長 5.0 m、重 200 N 的均勻梯子靠在光滑的豎直牆上，與地面成 $\theta$。地面對梯腳的摩擦力最大只可達 350 N。一名重 600 N 的人站在梯頂附近（可當作站在梯頂）。',
    r'A uniform ladder of length 5.0 m and weight 200 N leans against a smooth vertical wall at $\theta$ to the ground. The friction on the foot can be at most 350 N. A man of weight 600 N stands near the top (take him as at the top).',
    [P(2, 3, r'證明牆對梯子的作用力 $P=\dfrac{700}{\tan\theta}$ N。', r'Show that the force exerted by the wall on the ladder is $P=\dfrac{700}{\tan\theta}$ N.',
       r'$P(5.0\sin\theta)=200(2.5\cos\theta)+600(5.0\cos\theta)$ (1M)；$P=\dfrac{100+600}{\tan\theta}=\dfrac{700}{\tan\theta}$ (1)', r'$P(5.0\sin\theta)=200(2.5\cos\theta)+600(5.0\cos\theta)$ (1M); $P=\dfrac{100+600}{\tan\theta}=\dfrac{700}{\tan\theta}$ (1)', '1M+1'),
     P(2, 3, r'求 $\theta$ 的最小值，梯子才不會滑動。', r'Find the minimum value of $\theta$ for the ladder not to slip.',
       r'$\dfrac{700}{\tan\theta}\le350$ (1M)；$\tan\theta\ge2$，$\theta\ge%s^\circ$ (1A)' % sf(th1), r'$\dfrac{700}{\tan\theta}\le350$ (1M); $\tan\theta\ge2$, $\theta\ge%s^\circ$ (1A)' % sf(th1), '1M+1A'),
     P(2, 3, r'若這人只站在梯子的中點，$\theta$ 的最小值是多少？', r'If the man stands only at the mid-point of the ladder, what is the minimum value of $\theta$?',
       r'$\tan\theta=\dfrac{100+300}{350}$ (1M)；$\theta=%s^\circ$ (1A)' % sf(th2), r'$\tan\theta=\dfrac{100+300}{350}$ (1M); $\theta=%s^\circ$ (1A)' % sf(th2), '1M+1A')]))

# SQ27 難：吊橋升起，等邊三角形
Lq, Wq = 6.0, 5000
T0 = Wq * 3.0 / (Lq * sind(45))
T30 = Wq * 3.0 * cosd(30) / (Lq * sind(60))
Q.append(sq(3,
    r'一道長 6.0 m、重 5000 N 的均勻吊橋 AC 以鉸鏈連接於 A。一條鐵鏈由橋端 C 連至城樓上 A 正上方 6.0 m 的固定點 D。收短鐵鏈可把吊橋升起。圖中顯示吊橋升至與水平成 30$^\circ$ 時的情況。',
    r'A uniform drawbridge AC of length 6.0 m and weight 5000 N is hinged at A. A chain runs from the end C to a fixed point D on the tower, 6.0 m directly above A. The bridge is raised by shortening the chain. The figure shows the bridge raised to 30$^\circ$ above the horizontal.',
    [P(2, 3, r'吊橋水平時，鐵鏈與吊橋成 45$^\circ$。求此時鐵鏈的張力。', r'When the bridge is horizontal, the chain makes 45$^\circ$ with it. Find the tension in the chain at this moment.',
       r'$T(6.0\sin45^\circ)=5000\times3.0$ (1M)；$T=%s$ N (1A)' % sf(T0), r'$T(6.0\sin45^\circ)=5000\times3.0$ (1M); $T=%s$ N (1A)' % sf(T0), '1M+1A'),
     P(2, 3, r'吊橋與水平成 30$^\circ$ 時，證明鐵鏈與吊橋成 60$^\circ$。', r'When the bridge is at 30$^\circ$ to the horizontal, show that the chain makes 60$^\circ$ with the bridge.',
       r'$\angle$DAC $=90^\circ-30^\circ=60^\circ$，且 AD = AC = 6.0 m (1)；所以三角形 ACD 是等邊三角形，$\angle$ACD $=60^\circ$ (1)', r'$\angle$DAC $=90^\circ-30^\circ=60^\circ$ and AD = AC = 6.0 m (1); so triangle ACD is equilateral and $\angle$ACD $=60^\circ$ (1)', '1+1'),
     P(2, 3, r'求吊橋與水平成 30$^\circ$ 時鐵鏈的張力。', r'Find the tension in the chain when the bridge is at 30$^\circ$ to the horizontal.',
       r'$T(6.0\sin60^\circ)=5000(3.0\cos30^\circ)$ (1M)；$T=%s$ N (1A)' % sf(T30, 4), r'$T(6.0\sin60^\circ)=5000(3.0\cos30^\circ)$ (1M); $T=%s$ N (1A)' % sf(T30, 4), '1M+1A'),
     P(2, 3, r'解釋為何吊橋升起後鐵鏈的張力會減少。', r'Explain why the tension in the chain decreases as the bridge is raised.',
       r'重量的力臂 $3.0\cos\theta$ 減少，重量的力矩減少 (1)；鐵鏈與橋的夾角增大，鐵鏈的力臂增加 (1)', r'The arm of the weight, $3.0\cos\theta$, decreases, so its moment decreases (1); the chain–bridge angle increases, so the chain’s arm increases (1)', '1+1')],
    fig=fig(bridge(30, 3.0, yD=3.0, alab=r'30$^\circ$', Hlab='6.0 m'))))

# SQ28 難：梯子會滑，加繩
Lq, Wq, th, w, fm = 5.0, 240, 60, 720, 120
Ptop = (Wq * Lq / 2 + w * Lq) * cosd(th) / (Lq * sind(th))
dq = (fm * Lq * sind(th) - Wq * Lq / 2 * cosd(th)) / (w * cosd(th))
Q.append(sq(3,
    r'一把長 5.0 m、重 240 N 的均勻梯子靠在光滑的豎直牆上，與地面成 60$^\circ$。地面對梯腳的摩擦力最大只可達 120 N。一名重 720 N 的技工想爬到梯頂。',
    r'A uniform ladder of length 5.0 m and weight 240 N leans against a smooth vertical wall at 60$^\circ$ to the ground. The friction on the foot can be at most 120 N. A technician of weight 720 N wants to reach the top of the ladder.',
    [P(2, 3, r'技工站在梯頂時，求牆對梯子的作用力。', r'Find the force exerted by the wall on the ladder when the technician is at the top.',
       r'$P(5.0\sin60^\circ)=240(2.5\cos60^\circ)+720(5.0\cos60^\circ)$ (1M)；$P=%s$ N (1A)' % sf(Ptop), r'$P(5.0\sin60^\circ)=240(2.5\cos60^\circ)+720(5.0\cos60^\circ)$ (1M); $P=%s$ N (1A)' % sf(Ptop), '1M+1A'),
     P(2, 3, r'沒有其他幫助下，技工沿梯子最多可爬多遠？', r'Without other help, how far along the ladder can the technician climb?',
       r'$120(5.0\sin60^\circ)=240(2.5\cos60^\circ)+720d\cos60^\circ$ (1M)；$d=%s$ m (1A)' % sf(dq), r'$120(5.0\sin60^\circ)=240(2.5\cos60^\circ)+720d\cos60^\circ$ (1M); $d=%s$ m (1A)' % sf(dq), '1M+1A'),
     P(2, 3, r'用一條水平繩把梯腳綁在牆腳。要讓技工安全站在梯頂，繩的張力最少要多大？', r'The foot is tied to the bottom of the wall by a horizontal rope. What is the minimum tension in the rope needed for the technician to stand safely at the top?',
       r'$T+120=%s$ (1M)；$T=%s$ N (1A)' % (sf(Ptop), sf(Ptop - fm)), r'$T+120=%s$ (1M); $T=%s$ N (1A)' % (sf(Ptop), sf(Ptop - fm)), '1M+1A')]))

# SQ29 難：招牌架，鉸鏈作用力大小與方向
Lq, Wr, wl, xl, ph = 1.4, 60, 140, 1.0, 50
Tq = (Wr * Lq / 2 + wl * xl) / (Lq * sind(ph))
Hh = Tq * cosd(ph)
Vv = Wr + wl - Tq * sind(ph)
Rh = math.hypot(Hh, Vv)
Q.append(sq(3,
    r'一枝長 1.4 m、重 60 N 的均勻水平桿 OE 以鉸鏈連接牆上的 O 點。一盞重 140 N 的燈掛在離 O 1.0 m 處。一條纜索由 E 連至牆上的 D 點，與桿成 50$^\circ$，如圖所示。',
    r'A uniform horizontal rod OE of length 1.4 m and weight 60 N is hinged to a wall at O. A lamp of weight 140 N hangs 1.0 m from O. A cable runs from E to point D on the wall, making 50$^\circ$ with the rod, as shown.',
    [P(2, 3, r'求纜索的張力。', r'Find the tension in the cable.',
       r'$T(1.4\sin50^\circ)=60\times0.70+140\times1.0$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T(1.4\sin50^\circ)=60\times0.70+140\times1.0$ (1M); $T=%s$ N (1A)' % sf(Tq), '1M+1A'),
     P(2, 3, r'求鉸鏈對桿的作用力的水平分量及豎直分量。', r'Find the horizontal and vertical components of the force exerted by the hinge on the rod.',
       r'水平：$T\cos50^\circ=%s$ N，離開牆 (1A)；豎直：$200-T\sin50^\circ=%s$ N，向上 (1A)' % (sf(Hh), sf(Vv)), r'Horizontal: $T\cos50^\circ=%s$ N, away from the wall (1A); vertical: $200-T\sin50^\circ=%s$ N, upwards (1A)' % (sf(Hh), sf(Vv)), '1A+1A'),
     P(3, 4, r'求鉸鏈作用力的大小及方向。', r'Find the magnitude and direction of the hinge force.',
       r'$\sqrt{%s^2+%s^2}$ (1M) $=%s$ N (1A)；離開牆，向上與水平成 $\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ (1A)' % (sf(Hh), sf(Vv), sf(Rh), sf(Vv), sf(Hh), sf(atand(Vv / Hh))),
       r'$\sqrt{%s^2+%s^2}$ (1M) $=%s$ N (1A); away from the wall at $\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ above the horizontal (1A)' % (sf(Hh), sf(Vv), sf(Rh), sf(Vv), sf(Hh), sf(atand(Vv / Hh))), '1M+1A+1A')],
    fig=fig(bracket(3.5, 1.0, phi=ph, phlab=r'50$^\circ$', loads=[(1.0 / 1.4, '140 N')], Wlab='60 N') +
            hdim(0, 2.5, -1.45, '1.0 m', 'below') + hdim(0, 3.5, -2.05, '1.4 m', 'below'))))

# SQ30 難：吊臂，斜纜索
Lq, al, wl, cb = 6.0, 55, 5000, 25
arm = Lq * sind(al - cb)
Tq = wl * Lq * cosd(al) / arm
Th = wl / tand(al)
Q.append(sq(3,
    r'一枝長 6.0 m 的輕吊臂 OX 底部以鉸鏈連接於 O，與水平成 55$^\circ$。一件重 5000 N 的貨物以豎直的繩掛在 X。一條纜索由 X 向後下方連至地上的絞車，纜索與水平成 25$^\circ$，如圖所示。',
    r'A light crane jib OX of length 6.0 m is hinged at O and makes 55$^\circ$ with the horizontal. A load of weight 5000 N hangs by a vertical rope from X. A cable runs from X backwards and downwards to a winch on the ground, making 25$^\circ$ with the horizontal, as shown.',
    [P(2, 3, r'求纜索與吊臂之間的夾角，並求纜索張力對 O 的力臂。', r'Find the angle between the cable and the jib, and the moment arm of the cable tension about O.',
       r'夾角 $=55^\circ-25^\circ=30^\circ$ (1)；力臂 $=6.0\sin30^\circ=%s$ m (1A)' % sf(arm, 2), r'Angle $=55^\circ-25^\circ=30^\circ$ (1); arm $=6.0\sin30^\circ=%s$ m (1A)' % sf(arm, 2), '1+1A'),
     P(2, 3, r'求纜索的張力。', r'Find the tension in the cable.',
       r'$T\times3.0=5000\times6.0\cos55^\circ$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T\times3.0=5000\times6.0\cos55^\circ$ (1M); $T=%s$ N (1A)' % sf(Tq), '1M+1A'),
     P(2, 3, r'若纜索改為水平連至吊臂後方的桅杆，張力會較大還是較小？求這張力。', r'If the cable were instead horizontal, attached to a mast behind the jib, would the tension be larger or smaller? Find this tension.',
       r'較小 (1)；$T(6.0\sin55^\circ)=5000(6.0\cos55^\circ)$，$T=%s$ N (1A)' % sf(Th), r'Smaller (1); $T(6.0\sin55^\circ)=5000(6.0\cos55^\circ)$, $T=%s$ N (1A)' % sf(Th), '1+1A')],
    fig=fig(*(lambda o: [o[0], line(o[1], (o[1][0] - o[1][1] / tand(25), 0)), dot((o[1][0] - o[1][1] / tand(25), 0)),
                         r'\draw[dashed,gray] (%.3f,0) -- (%.3f,0);' % (o[1][0] - o[1][1] / tand(25), o[1][0] - o[1][1] / tand(25) + 1.3),
                         angarc((o[1][0] - o[1][1] / tand(25), 0), 0, 25, 0.9, r'25$^\circ$', 1.3),
                         hang(o[1], 0.8, '5000 N', 1.0, 0.45)])(tilt(55, 3.6, alab=r'55$^\circ$', gl=-5.8, gr=3.2)))))

# =====================================================================
# S 20 題
# =====================================================================
# S1 易
Lq, Wq, th = 3.0, 120, 75
M = Wq * Lq / 2 * cosd(th)
Q.append(s(1, 2, 3,
    r'一把長 3.0 m、重 120 N 的均勻梯子靠在光滑的豎直牆上，與地面成 75$^\circ$。求梯子的重量對梯腳的力矩。',
    r'A uniform ladder of length 3.0 m and weight 120 N leans against a smooth vertical wall at 75$^\circ$ to the ground. Find the moment of the ladder’s weight about its foot.',
    r'力臂 $=1.5\cos75^\circ$ (1M)；力矩 $=120\times1.5\cos75^\circ=%s$ N m (1A)' % sf(M), r'Arm $=1.5\cos75^\circ$ (1M); moment $=120\times1.5\cos75^\circ=%s$ N m (1A)' % sf(M)))

# S2 易
Lq, ph = 7.5, 40
Q.append(s(1, 2, 3,
    r'一道長 7.5 m 的吊橋 AC 以鉸鏈連接於 A，保持水平。一條鐵鏈綁在橋端 C，與吊橋成 40$^\circ$，如圖所示。求鐵鏈張力對 A 的力臂。',
    r'A drawbridge AC of length 7.5 m is hinged at A and held horizontal. A chain tied to the end C makes 40$^\circ$ with the bridge, as shown. Find the moment arm of the chain tension about A.',
    r'力臂 $=7.5\sin40^\circ$ (1M) $=%s$ m (1A)' % sf(Lq * sind(ph)), r'Arm $=7.5\sin40^\circ$ (1M) $=%s$ m (1A)' % sf(Lq * sind(ph)),
    fig=fig(bridge(0, 4.5, phi=ph, phlab=r'40$^\circ$', Llab='7.5 m'))))

# S3 易
Lq, Wq, ph = 5.0, 3000, 60
Tq = Wq / 2 / sind(ph)
Q.append(s(1, 2, 3,
    r'一道長 5.0 m、重 3000 N 的均勻吊橋以鉸鏈連接於 A，保持水平。一條鐵鏈綁在橋端，與吊橋成 60$^\circ$。求鐵鏈的張力。',
    r'A uniform drawbridge of length 5.0 m and weight 3000 N is hinged at A and held horizontal. A chain tied to its end makes 60$^\circ$ with the bridge. Find the tension in the chain.',
    r'$T(5.0\sin60^\circ)=3000\times2.5$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T(5.0\sin60^\circ)=3000\times2.5$ (1M); $T=%s$ N (1A)' % sf(Tq)))

# S4 易
mq = 24
Fq = mq * g / 2
Q.append(s(1, 2, 3,
    r'一塊質量 24 kg 的均勻木板，一端放在地上，另一端以一個豎直向上的力抬起，木板靜止並與地面成 20$^\circ$。求這個力。（取 $g=9.81$ m s$^{-2}$）',
    r'A uniform plank of mass 24 kg has one end on the ground and the other end lifted by a vertically upward force, so that it rests at 20$^\circ$ to the ground. Find this force. (Take $g=9.81$ m s$^{-2}$.)',
    r'$F(L\cos20^\circ)=24\times9.81\times\frac{L}{2}\cos20^\circ$ (1M)；$F=%s$ N (1A)' % sf(Fq), r'$F(L\cos20^\circ)=24\times9.81\times\frac{L}{2}\cos20^\circ$ (1M); $F=%s$ N (1A)' % sf(Fq)))

# S5 易
Tq, hq, bt = 800, 4.5, 25
M = Tq * hq * sind(bt)
Q.append(s(1, 2, 3,
    r'一條拉索綁在一枝豎直桅杆離地 4.5 m 處，另一端固定在地上，拉索與桅杆成 25$^\circ$，張力為 800 N。求拉索張力對桅杆底部的力矩。',
    r'A guy rope is tied to a vertical mast 4.5 m above the ground and fixed to the ground, making 25$^\circ$ with the mast. The tension is 800 N. Find the moment of the tension about the base of the mast.',
    r'力臂 $=4.5\sin25^\circ$ (1M)；力矩 $=800\times4.5\sin25^\circ=%s$ N m (1A)' % sf(M), r'Arm $=4.5\sin25^\circ$ (1M); moment $=800\times4.5\sin25^\circ=%s$ N m (1A)' % sf(M)))

# S6 易
Q.append(s(1, 2, 3,
    r'一把重 170 N 的均勻梯子靠在光滑的豎直牆上，一名重 580 N 的人站在梯上。牆對梯子的作用力是 95 N。求地面對梯腳的法向力及摩擦力。',
    r'A uniform ladder of weight 170 N leans against a smooth vertical wall, and a man of weight 580 N stands on it. The force exerted by the wall on the ladder is 95 N. Find the normal force and the friction exerted by the ground on the foot.',
    r'法向力 $=170+580=750$ N (1A)；摩擦力 $=95$ N，指向牆 (1A)', r'Normal force $=170+580=750$ N (1A); friction $=95$ N, towards the wall (1A)'))

# S7 中
Lq, Wq, th = 3.5, 140, 58
Pw = Wq / 2 / tand(th)
Q.append(s(2, 2, 3,
    r'一把長 3.5 m、重 140 N 的均勻梯子靠在光滑的豎直牆上，與地面成 58$^\circ$。求牆對梯子的作用力。',
    r'A uniform ladder of length 3.5 m and weight 140 N leans against a smooth vertical wall at 58$^\circ$ to the ground. Find the force exerted by the wall on the ladder.',
    r'$P(3.5\sin58^\circ)=140(1.75\cos58^\circ)$ (1M)；$P=%s$ N (1A)' % sf(Pw), r'$P(3.5\sin58^\circ)=140(1.75\cos58^\circ)$ (1M); $P=%s$ N (1A)' % sf(Pw),
    fig=fig(ladder(th, 3.8, alab=r'58$^\circ$', Llab='3.5 m', forces={'W': '140 N', 'P': '$P$'}))))

# S8 中
Lq, Wq, th, w, dq = 4.0, 180, 66, 640, 2.5
Pw = (Wq * Lq / 2 + w * dq) / (Lq * tand(th))
Q.append(s(2, 3, 4,
    r'一把長 4.0 m、重 180 N 的均勻梯子靠在光滑的豎直牆上，與粗糙的地面成 66$^\circ$。一名重 640 N 的人站在梯上，離梯腳 2.5 m（沿梯子量度）。求地面對梯腳的摩擦力。',
    r'A uniform ladder of length 4.0 m and weight 180 N leans against a smooth vertical wall at 66$^\circ$ to the rough ground. A man of weight 640 N stands on it 2.5 m from the foot (along the ladder). Find the friction exerted by the ground on the foot.',
    r'$P(4.0\sin66^\circ)=180(2.0\cos66^\circ)+640(2.5\cos66^\circ)$ (1M+1M)；$f=P=%s$ N (1A)' % sf(Pw), r'$P(4.0\sin66^\circ)=180(2.0\cos66^\circ)+640(2.5\cos66^\circ)$ (1M+1M); $f=P=%s$ N (1A)' % sf(Pw),
    fig=fig(ladder(th, 4.0, alab=r'66$^\circ$', Llab='4.0 m', person=(2.5 / 4.0, '640 N')))))

# S9 中
Lq, wp, ph = 0.75, 60, 60
Tq = wp * Lq / (Lq / 2 * sind(ph))
Q.append(s(2, 2, 3,
    r'一枝長 0.75 m 的水平輕桿以鉸鏈連接牆上的 O 點，一個重 60 N 的花盆掛在桿的末端。一條鏈由桿的中點連至牆上，與桿成 60$^\circ$。求鏈的張力。',
    r'A light horizontal rod of length 0.75 m is hinged to a wall at O, and a flower pot of weight 60 N hangs from its end. A chain runs from the mid-point of the rod to the wall, making 60$^\circ$ with the rod. Find the tension in the chain.',
    r'$T(0.375\sin60^\circ)=60\times0.75$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T(0.375\sin60^\circ)=60\times0.75$ (1M); $T=%s$ N (1A)' % sf(Tq),
    fig=fig(bracket(3.0, 0.5, phi=ph, phlab=r'60$^\circ$', loads=[(1.0, '60 N')], E='M'))))

# S10 中
wl, ph = 75, 25
Tq = wl / sind(ph)
Q.append(s(2, 3, 4,
    r'一枝水平輕桿以鉸鏈連接牆上，一盞重 75 N 的燈掛在桿的末端。一條鋼線由桿的末端連至牆上，與桿成 25$^\circ$。求鋼線的張力，以及鉸鏈對桿的作用力的水平分量。',
    r'A light horizontal rod is hinged to a wall, and a lamp of weight 75 N hangs from its end. A steel wire runs from the end of the rod to the wall, making 25$^\circ$ with the rod. Find the tension in the wire and the horizontal component of the force exerted by the hinge on the rod.',
    r'$TL\sin25^\circ=75L$ (1M)；$T=%s$ N (1A)；水平分量 $=T\cos25^\circ=%s$ N (1A)' % (sf(Tq), sf(Tq * cosd(ph))), r'$TL\sin25^\circ=75L$ (1M); $T=%s$ N (1A); horizontal component $=T\cos25^\circ=%s$ N (1A)' % (sf(Tq), sf(Tq * cosd(ph)))))

# S11 中
Lq, al, mq = 12, 65, 900
Tq = mq * g / tand(al)
Q.append(s(2, 2, 3,
    r'一枝長 12 m 的輕吊臂底部以鉸鏈連接，與水平成 65$^\circ$。一件質量 900 kg 的貨物掛在吊臂頂端，一條水平纜索由頂端連至桅杆。求纜索的張力。（取 $g=9.81$ m s$^{-2}$）',
    r'A light crane jib of length 12 m is hinged at its base and makes 65$^\circ$ with the horizontal. A load of mass 900 kg hangs from the top, and a horizontal cable runs from the top to a mast. Find the tension in the cable. (Take $g=9.81$ m s$^{-2}$.)',
    r'$T(12\sin65^\circ)=900\times9.81\times12\cos65^\circ$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T(12\sin65^\circ)=900\times9.81\times12\cos65^\circ$ (1M); $T=%s$ N (1A)' % sf(Tq)))

# S12 中
Lq, Wq, al = 3.2, 210, 50
Fq = Wq / 2 * cosd(al)
Q.append(s(2, 2, 3,
    r'一塊長 3.2 m、重 210 N 的均勻木板一端放在地上，在另一端施加一個與木板垂直的力，令木板靜止並與地面成 50$^\circ$。求這個力。',
    r'A uniform plank of length 3.2 m and weight 210 N has one end on the ground. A force perpendicular to the plank is applied at the other end so that the plank rests at 50$^\circ$ to the ground. Find this force.',
    r'$F\times3.2=210\times1.6\cos50^\circ$ (1M)；$F=%s$ N (1A)' % sf(Fq), r'$F\times3.2=210\times1.6\cos50^\circ$ (1M); $F=%s$ N (1A)' % sf(Fq)))

# S13 中
Lq, Wq, al = 2.0, 90, 60
Tq = Wq / 2 / tand(al)
Q.append(s(2, 2, 3,
    r'一枝長 2.0 m、重 90 N 的均勻桿，下端放在粗糙的地上，上端以一條水平繩拉住，桿與地面成 60$^\circ$。求繩的張力。',
    r'A uniform pole of length 2.0 m and weight 90 N has its lower end on rough ground and its upper end held by a horizontal rope. The pole makes 60$^\circ$ with the ground. Find the tension in the rope.',
    r'$T(2.0\sin60^\circ)=90(1.0\cos60^\circ)$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T(2.0\sin60^\circ)=90(1.0\cos60^\circ)$ (1M); $T=%s$ N (1A)' % sf(Tq),
    fig=fig(*(lambda o: [o[0], line(o[1], (o[1][0] + 1.1, o[1][1])), wall(o[1][0] + 1.1, 0, o[1][1] + 0.6, 'right'), txt((o[1][0] + 0.75, o[1][1]), '$T$', 'above')])(tilt(60, 3.6, alab=r'60$^\circ$', Llab='2.0 m', gl=-0.8, gr=2.9)))))

# S14 中
Lq, Wq, al = 7.0, 5600, 25
Tq = Wq / 2 / tand(al)
Q.append(s(2, 2, 3,
    r'一道長 7.0 m、重 5600 N 的均勻吊橋以鉸鏈連接於 A，被升起至與水平成 25$^\circ$，橋端以一條水平的鐵鏈連至城樓。求鐵鏈的張力。',
    r'A uniform drawbridge of length 7.0 m and weight 5600 N is hinged at A and raised to 25$^\circ$ above the horizontal. Its end is held by a horizontal chain attached to the tower. Find the tension in the chain.',
    r'$T(7.0\sin25^\circ)=5600(3.5\cos25^\circ)$ (1M)；$T=%s$ N (1A)' % sci(Tq), r'$T(7.0\sin25^\circ)=5600(3.5\cos25^\circ)$ (1M); $T=%s$ N (1A)' % sci(Tq)))

# S15 中
Fw, Hw, ha, bt = 180, 6.0, 4.0, 28
Tq = Fw * Hw / (ha * sind(bt))
Q.append(s(2, 2, 3,
    r'風對一枝高 6.0 m 的豎直柱的頂端施加一個 180 N 的水平力，柱底以鉸鏈連接地面。一條拉索綁在柱上離地 4.0 m 處，與柱成 28$^\circ$。求拉索的張力。',
    r'The wind exerts a horizontal force of 180 N on the top of a vertical post 6.0 m tall, whose base is hinged to the ground. A guy rope is tied to the post 4.0 m above the ground, making 28$^\circ$ with the post. Find the tension in the rope.',
    r'$T(4.0\sin28^\circ)=180\times6.0$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T(4.0\sin28^\circ)=180\times6.0$ (1M); $T=%s$ N (1A)' % sf(Tq)))

# S16 中
xq, hq, Pw = 1.6, 5.4, 40
Wq = Pw * hq / (xq / 2)
Q.append(s(2, 2, 3,
    r'一把均勻梯子靠在光滑的豎直牆上，梯腳與牆相距 1.6 m，梯頂離地 5.4 m。牆對梯子的作用力是 40 N。求梯子的重量。',
    r'A uniform ladder leans against a smooth vertical wall. Its foot is 1.6 m from the wall and its top is 5.4 m above the ground. The force exerted by the wall on the ladder is 40 N. Find the weight of the ladder.',
    r'$40\times5.4=W\times0.80$ (1M)；$W=%s$ N (1A)' % sf(Wq), r'$40\times5.4=W\times0.80$ (1M); $W=%s$ N (1A)' % sf(Wq)))

# S17 難
Lq, Wq, th, fm, w = 4.8, 160, 70, 160, 560
dq = (fm * Lq * sind(th) - Wq * Lq / 2 * cosd(th)) / (w * cosd(th))
Q.append(s(3, 3, 4,
    r'一把長 4.8 m、重 160 N 的均勻梯子靠在光滑的豎直牆上，與地面成 70$^\circ$。地面對梯腳的摩擦力最大只可達 160 N。一名重 560 N 的人沿梯子向上爬。求他沿梯子最多可爬離梯腳多遠。',
    r'A uniform ladder of length 4.8 m and weight 160 N leans against a smooth vertical wall at 70$^\circ$ to the ground. The friction on the foot can be at most 160 N. A man of weight 560 N climbs up. Find how far along the ladder from the foot he can climb.',
    r'將要滑動時 $P=160$ N (1M)；$160(4.8\sin70^\circ)=160(2.4\cos70^\circ)+560d\cos70^\circ$ (1M)；$d=%s$ m (1A)' % sf(dq), r'About to slip: $P=160$ N (1M); $160(4.8\sin70^\circ)=160(2.4\cos70^\circ)+560d\cos70^\circ$ (1M); $d=%s$ m (1A)' % sf(dq)))

# S18 難
Lq, Hq, Wq = 4.0, 3.0, 2400
arm = Lq * Hq / math.hypot(Lq, Hq)
Tq = Wq * Lq / 2 / arm
Q.append(s(3, 3, 4,
    r'一道長 4.0 m、重 2400 N 的均勻吊橋 AC 以鉸鏈連接於 A，保持水平。一條鐵鏈由 C 連至 A 正上方 3.0 m 的 D 點。求鐵鏈的張力。',
    r'A uniform drawbridge AC of length 4.0 m and weight 2400 N is hinged at A and held horizontal. A chain runs from C to point D, 3.0 m directly above A. Find the tension in the chain.',
    r'CD $=5.0$ m，A 至 CD 的距離 $=\dfrac{4.0\times3.0}{5.0}=2.4$ m (1M)；$T\times2.4=2400\times2.0$ (1M)；$T=%s$ N (1A)' % sf(Tq, 4), r'CD $=5.0$ m, distance from A to CD $=\dfrac{4.0\times3.0}{5.0}=2.4$ m (1M); $T\times2.4=2400\times2.0$ (1M); $T=%s$ N (1A)' % sf(Tq, 4),
    fig=fig(bridge(0, 4.0, yD=3.0, Llab='4.0 m', Hlab='3.0 m'))))

# S19 難
Lq, Wq, wl, al = 2.5, 120, 80, 50
Tq = (Wq * Lq / 2 + wl * Lq) * cosd(al) / Lq
Q.append(s(3, 3, 4,
    r'一枝長 2.5 m、重 120 N 的均勻桿 OX 底部以鉸鏈連接地面，與地面成 50$^\circ$。一個重 80 N 的物體掛在頂端 X，一條與桿垂直的繩綁在 X 拉住桿。求繩的張力。',
    r'A uniform rod OX of length 2.5 m and weight 120 N is hinged to the ground at O and makes 50$^\circ$ with the ground. An object of weight 80 N hangs from the top X, and a rope tied to X, perpendicular to the rod, holds it. Find the tension in the rope.',
    r'$T\times2.5$ (1M) $=120(1.25\cos50^\circ)+80(2.5\cos50^\circ)$ (1M)；$T=%s$ N (1A)' % sf(Tq), r'$T\times2.5$ (1M) $=120(1.25\cos50^\circ)+80(2.5\cos50^\circ)$ (1M); $T=%s$ N (1A)' % sf(Tq)))

# S20 難
Wq, w, fm = 300, 500, 250
thm = atand((Wq / 2 + w / 2) / fm)
Q.append(s(3, 3, 4,
    r'一把重 300 N 的均勻梯子靠在光滑的豎直牆上，一名重 500 N 的人站在梯子的中點。地面對梯腳的摩擦力最大只可達 250 N。求梯子與地面所成的角最小是多少，梯子才不會滑動。',
    r'A uniform ladder of weight 300 N leans against a smooth vertical wall, and a man of weight 500 N stands at its mid-point. The friction on the foot can be at most 250 N. Find the smallest angle between the ladder and the ground for which the ladder does not slip.',
    r'$P(L\sin\theta)=(300+500)\frac{L}{2}\cos\theta$，$P=\dfrac{400}{\tan\theta}$ (1M)；$\dfrac{400}{\tan\theta}\le250$ (1M)；$\theta\ge%s^\circ$ (1A)' % sf(thm), r'$P(L\sin\theta)=(300+500)\frac{L}{2}\cos\theta$, $P=\dfrac{400}{\tan\theta}$ (1M); $\dfrac{400}{\tan\theta}\le250$ (1M); $\theta\ge%s^\circ$ (1A)' % sf(thm)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('slant', 'MC'): 50, ('slant', 'SQ'): 30, ('slant', 'S'): 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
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
    # 重算幾個關鍵數值
    assert sf(120 / tand(65)) == '56.0' and sf(2250 / sind(35)) == '3920'
    assert sf(6000 / tand(50)) == '5030' and sf(5000 * 6 * cosd(55) / 3.0) == '5740'
    assert sf(2500 * cosd(30) / sind(70)) == '2300' and sf(150 * 1.2 / 0.48) == '375'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
