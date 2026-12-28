# C2 新題（批次 C2-b4）：全內反射條件、臨界角。MC 50、SQ 30、S 20
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {
    'tir': {'zh': '全內反射條件', 'en': 'Conditions for total internal reflection'},
    'crit': {'zh': '臨界角', 'en': 'Critical angle'},
}
T = 'tir'

R_ = math.radians; D_ = math.degrees
def asind(x): return D_(math.asin(x))
def sind(a): return math.sin(R_(a))
def cosd(a): return math.cos(R_(a))
def tand(a): return math.tan(R_(a))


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


def dg(a, n=3):
    """角度文字。"""
    return '$' + sf(a, n) + r'^\circ$'


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if float(sf(m, n)) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def ag(x):
    """角度數值文字：整數不加小數。"""
    return '%d' % round(x) if abs(x - round(x)) < 1e-9 else sf(x, 3)


def crit(n1, n2=1.0):
    return asind(n2 / n1)


# =====================================================================
# 圖 helper
# =====================================================================
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
def tz(b): return PIC + b + END


def P2(cx, cy, ang, r):
    return cx + r * cosd(ang), cy + r * sind(ang)


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def rayp(p, q, opt='thick'):
    return ray(p[0], p[1], q[0], q[1], opt)


def arc(cx, cy, a1, a2, r, lab=None, lr=None, opt=''):
    s = r'\draw[%s] (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % ((opt,) + P2(cx, cy, a1, r) + (a1, a2, r))
    if lab:
        m = (a1 + a2) / 2
        lr = lr or r + 0.32
        s += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (P2(cx, cy, m, lr) + (lab,))
    return s


MED = {
    'air': ('空氣', 'air'), 'glass': ('玻璃', 'glass'), 'water': ('水', 'water'), 'perspex': ('亞克力', 'acrylic'),
    'oil': ('油', 'oil'), 'X': ('介質 X', 'medium X'), 'Y': ('介質 Y', 'medium Y'), 'liquid': ('液體', 'liquid'),
    'core': ('纖芯', 'core'), 'clad': ('包層', 'cladding'), 'plastic': ('塑膠', 'plastic'), 'gem': ('寶石', 'gemstone'),
    'P': ('介質 P', 'medium P'), 'Q': ('介質 Q', 'medium Q'), 'quartz': ('石英', 'quartz'), 'sapph': ('藍寶石', 'sapphire'),
}


def bnd(L, top='air', bot='glass', i=50, mode='tir', r=None, ilab=None, rlab=None, weak=True, show_refl=True,
        paths=None, W=2.9, Lr=2.3, Olab='O', shade=True, extra=''):
    """水平界面，入射光線在下方（光密）介質射向 O。
    mode: 'refr'（折射 r）、'crit'（折射光線沿界面）、'tir'（全內反射）、'none'（只畫入射光線）。
    paths: [(角度(由 O 量起的方向角), 標籤)] 畫候選光路。"""
    li = 0 if L == 'zh' else 1
    b = ''
    if shade:
        b += r'\fill[gray!15] (%.2f,-2.45) rectangle (%.2f,0);' % (-W, W)
    b += r'\draw[thick] (%.2f,0) -- (%.2f,0);' % (-W, W)
    b += r'\draw[dashed] (0,-2.45) -- (0,2.25);'
    b += r'\node[anchor=north west,inner sep=2pt] at (%.2f,1.95) {%s};' % (-W, MED[top][li])
    b += r'\node[anchor=south west,inner sep=2pt] at (%.2f,-2.4) {%s};' % (-W, MED[bot][li])
    st = P2(0, 0, 270 - i, Lr)
    b += rayp(st, (0, 0))
    b += r'\fill (0,0) circle (1.4pt); \node[above left,inner sep=2pt] at (0,0) {%s};' % Olab if Olab else ''
    if ilab is not False:
        b += arc(0, 0, 270 - i, 270, 0.75, ilab if ilab else '$%s^\\circ$' % ag(i), lr=1.12)
    if mode == 'refr':
        b += rayp((0, 0), P2(0, 0, 90 - r, Lr))
        if rlab is not False:
            b += arc(0, 0, 90 - r, 90, 0.75, rlab if rlab else '$%s^\\circ$' % ag(r), lr=1.12)
        if show_refl:
            b += rayp((0, 0), P2(0, 0, 270 + i, Lr * 0.85), 'thin' if weak else 'thick')
    elif mode == 'crit':
        b += ray(0, 0.0, W - 0.15, 0.0, 'thick')
        if show_refl:
            b += rayp((0, 0), P2(0, 0, 270 + i, Lr), 'thick')
    elif mode == 'tir':
        b += rayp((0, 0), P2(0, 0, 270 + i, Lr))
    if paths:
        for ang, lab in paths:
            if abs(ang) < 1e-6:
                e = (W - 0.15, 0)
                b += ray(0, 0, e[0], e[1])
                b += r'\node[above,inner sep=2pt] at (%.3f,0) {%s};' % (W - 0.35, lab)
            else:
                e = P2(0, 0, ang, Lr)
                b += rayp((0, 0), e)
                b += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (P2(0, 0, ang, Lr + 0.3) + (lab,))
    return tz(b + extra)


def semi(L, i, mode='none', R=2.2, mat='glass', rlab=None, ilab=None, eye=False, r=None, Lout=1.1, extra=''):
    """半圓形玻璃塊：平面在上（y=0），光線沿半徑由下方射向圓心 O。"""
    li = 0 if L == 'zh' else 1
    b = r'\fill[gray!15] (%.2f,0) arc[start angle=180,end angle=360,radius=%.2f] -- cycle;' % (-R, R)
    b += r'\draw[thick] (%.2f,0) arc[start angle=180,end angle=360,radius=%.2f] -- cycle;' % (-R, R)
    b += r'\draw[dashed] (0,%.2f) -- (0,2.1);' % (-R - 0.3)
    b += r'\node[anchor=north east,inner sep=2pt] at (%.2f,-0.08) {%s};' % (R - 0.15, MED[mat][li])
    b += r'\node[anchor=south west,inner sep=2pt] at (%.2f,1.75) {%s};' % (-R - 0.3, MED['air'][li])
    st = P2(0, 0, 270 - i, R + Lout)
    b += rayp(st, (0, 0))
    b += r'\fill (0,0) circle (1.4pt); \node[above left,inner sep=2pt] at (0,0) {O};'
    if ilab is not False:
        b += arc(0, 0, 270 - i, 270, 0.7, ilab if ilab else '$%s^\\circ$' % ag(i), lr=1.05)
    if mode in ('crit', 'tir', 'refr'):
        b += rayp((0, 0), P2(0, 0, 270 + i, R + Lout), 'thick' if mode != 'refr' else 'thin')
    if mode == 'crit':
        b += ray(0, 0, R + 0.9, 0)
    if mode == 'refr':
        b += rayp((0, 0), P2(0, 0, 90 - r, 2.0))
        if rlab is not False:
            b += arc(0, 0, 90 - r, 90, 0.7, rlab if rlab else '$%s^\\circ$' % ag(r), lr=1.05)
    return tz(b + extra)


def panel(b, x, y, lab):
    return r'\begin{scope}[shift={(%.2f,%.2f)}]%s\node[font=\bfseries] at (-2.2,1.75) {%s};\end{scope}' % (x, y, b, lab)


def mini(i, kind, top='air', bot='glass', L='zh', r=None):
    """細小界面圖（給四圖選項用），不含 tikzpicture。
    kind 字母：R 反射（粗）、r 弱反射、S 沿界面、T 折射（折射角 r）、W 錯誤反射（角 r）。"""
    li = 0 if L == 'zh' else 1
    W = 1.9
    b = r'\fill[gray!15] (%.2f,-1.9) rectangle (%.2f,0);' % (-W, W)
    b += r'\draw[thick] (%.2f,0) -- (%.2f,0); \draw[dashed] (0,-1.9) -- (0,1.5);' % (-W, W)
    b += r'\node[anchor=south west,inner sep=1pt,font=\footnotesize] at (%.2f,0.05) {%s};' % (-W, MED[top][li])
    b += r'\node[anchor=north west,inner sep=1pt,font=\footnotesize] at (%.2f,-0.05) {%s};' % (-W, MED[bot][li])
    Lr = 1.9 if i < 50 else 2.0
    Lo = 1.55
    b += rayp(P2(0, 0, 270 - i, Lr), (0, 0))
    b += arc(0, 0, 270 - i, 270, 0.4, None)
    m = 270 - i / 2
    b += r'\node[inner sep=0pt,font=\footnotesize] at (%.3f,%.3f) {$%s^\circ$};' % (P2(0, 0, m, 0.68) + (ag(i),))
    for k in kind:
        if k == 'R':
            b += rayp((0, 0), P2(0, 0, 270 + i, Lo))
        elif k == 'r':
            b += rayp((0, 0), P2(0, 0, 270 + i, Lo), 'thin')
        elif k == 'S':
            b += ray(0, 0, W - 0.1, 0)
        elif k == 'T':
            b += rayp((0, 0), P2(0, 0, 90 - r, Lo))
        elif k == 'W':
            b += rayp((0, 0), P2(0, 0, 270 + r, Lo))
    return b


def four(L, items, dx=4.6, dy=3.9):
    """items: 4 個 mini() 字串，排成 2×2，標 A–D。"""
    b = ''
    for k, it in enumerate(items):
        x, y = (k % 2) * dx, -(k // 2) * dy
        b += panel(it, x, y, 'ABCD'[k])
    return tz(b)


def fibre(L, theta, nb=3, lab='$\\theta$', clad=True, Lx=8.0, h=0.55, extra=''):
    """直光纖：纖芯 |y|<h，包層 h<|y|<h+0.38。光線由左端中線起，在纖芯內以入射角 theta 反射 nb 次。"""
    li = 0 if L == 'zh' else 1
    H = h + 0.38
    b = ''
    if clad:
        b += r'\fill[gray!30] (0,%.2f) rectangle (%.2f,%.2f); \fill[gray!30] (0,%.2f) rectangle (%.2f,%.2f);' % (h, Lx, H, -H, Lx, -h)
        b += r'\draw (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f);' % (H, Lx, H, -H, Lx, -H)
    b += r'\fill[gray!6] (0,%.2f) rectangle (%.2f,%.2f);' % (-h, Lx, h)
    b += r'\draw[thick] (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f);' % (h, Lx, h, -h, Lx, -h)
    b += r'\draw (0,%.2f) -- (0,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (-H, H, Lx, -H, Lx, H)
    dxs = 2 * h * tand(theta)
    x0 = 0.0 if nb else 1.5
    pts = [(x0, 0.0), (x0 + h * tand(theta), h)]
    for k in range(nb - 1):
        pts.append((pts[-1][0] + dxs, -h if k % 2 == 0 else h))
    if nb:
        last = pts[-1]
        pts.append((last[0] + h * tand(theta), 0.0))
    xe = Lx - 0.05
    clip = [pts[0]]
    for p, q in zip(pts[:-1], pts[1:]):
        if q[0] <= xe:
            clip.append(q)
        else:
            t = (xe - p[0]) / (q[0] - p[0])
            clip.append((xe, p[1] + t * (q[1] - p[1])))
            break
    pts = clip
    for p, q in zip(pts[:-1], pts[1:]):
        b += rayp(p, q)
    px, py = pts[1]
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px, py - 1.0)
    b += arc(px, py, 270 - theta, 270, 0.55, lab, lr=0.85)
    b += r'\node[right,inner sep=2pt,font=\footnotesize] at (%.2f,%.2f) {%s};' % (Lx, (h + H) / 2, MED['clad'][li])
    b += r'\node[right,inner sep=2pt,font=\footnotesize] at (%.2f,0) {%s};' % (Lx, MED['core'][li])
    return tz(b + extra)


def tank(L, depth=2.0, rays=(), liquid='water', W=6.4, Sx=None, labs=True, extra=''):
    """水缸：底 y=0，液面 y=depth；光源 S 在底部。rays: [(入射角, 標籤, 模式)]，模式 'refr:r'/'crit'/'tir'/'none'。"""
    li = 0 if L == 'zh' else 1
    Sx = W / 2 if Sx is None else Sx
    b = r'\fill[gray!12] (0,0) rectangle (%.2f,%.2f);' % (W, depth)
    b += r'\draw[thick] (0,%.2f) -- (0,0) -- (%.2f,0) -- (%.2f,%.2f);' % (depth + 0.7, W, W, depth + 0.7)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (depth, W, depth)
    b += r'\node[anchor=south west,inner sep=2pt] at (0.05,0.05) {%s};' % MED[liquid][li]
    b += r'\node[anchor=south west,inner sep=2pt] at (0.05,%.2f) {%s};' % (depth + 0.05, MED['air'][li])
    b += r'\fill (%.3f,0.12) circle (2pt); \node[left,inner sep=3pt] at (%.3f,0.15) {S};' % (Sx, Sx)
    for ang, lab, md in rays:
        x = Sx + (depth - 0.12) * tand(ang)
        b += ray(Sx, 0.12, x, depth)
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, depth - 0.9, x, depth + 0.8)
        b += r'\fill (%.3f,%.3f) circle (1.4pt);' % (x, depth)
        b += r'\node[above left,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (x, depth, lab)
        if md.startswith('refr'):
            rr = float(md.split(':')[1])
            b += rayp((x, depth), P2(x, depth, 90 - rr, 0.9))
        elif md == 'crit':
            b += ray(x, depth, x + 1.0, depth)
        elif md == 'tir':
            b += rayp((x, depth), P2(x, depth, 270 + ang, 0.9))
    return tz(b + extra)


def table(rows, cw=1.7, hw=2.6, rh=0.62):
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r_ in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r_ * rh, W, -r_ * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return tz(b)



# ---------------- 幾何光線追蹤（多邊形稜鏡／玻璃塊） ----------------
def _sub(a, b): return (a[0] - b[0], a[1] - b[1])
def _add(a, b): return (a[0] + b[0], a[1] + b[1])
def _mul(a, k): return (a[0] * k, a[1] * k)
def _dot(a, b): return a[0] * b[0] + a[1] * b[1]
def _unit(a):
    l = math.hypot(*a); return (a[0] / l, a[1] / l)


def dirn(ang): return (cosd(ang), sind(ang))


def hit(p, d, a, b):
    e = _sub(b, a)
    den = d[0] * (-e[1]) - d[1] * (-e[0])
    if abs(den) < 1e-12:
        return None
    w = _sub(a, p)
    t = (w[0] * (-e[1]) - w[1] * (-e[0])) / den
    u = (d[0] * w[1] - d[1] * w[0]) / den
    if t > 1e-7 and -1e-9 <= u <= 1 + 1e-9:
        return t
    return None


def onormal(a, b):
    """CCW 多邊形邊 a→b 的向外法線。"""
    e = _unit(_sub(b, a)); return (e[1], -e[0])


def refract(d, nrm, n1, n2):
    """nrm 指向入射介質一方（與 d 反向）。全內反射回傳 None。"""
    c1 = -_dot(d, nrm)
    k = n1 / n2
    s2 = k * k * (1 - c1 * c1)
    if s2 > 1:
        return None
    c2 = math.sqrt(1 - s2)
    return _unit(_add(_mul(d, k), _mul(nrm, k * c1 - c2)))


def reflect(d, nrm):
    return _unit(_sub(d, _mul(nrm, 2 * _dot(d, nrm))))


def trace(poly, p, d, n, n_out=1.0, maxev=4, tail=1.4):
    """由外面的點 p 沿 d 射入多邊形（CCW）。回傳 (點列, 事件列)。
    事件：(邊序號, 點, 入射角, 'in'/'tir'/'out', 折射角)。"""
    N = len(poly)
    pts = [p]; ev = []
    best = None
    for k in range(N):
        t = hit(p, d, poly[k], poly[(k + 1) % N])
        if t is not None and (best is None or t < best[0]):
            best = (t, k)
    t, k = best
    q = _add(p, _mul(d, t)); pts.append(q)
    nrm = onormal(poly[k], poly[(k + 1) % N])
    i = D_(math.acos(min(1, abs(_dot(d, nrm)))))
    d2 = refract(d, nrm, n_out, n)
    r = D_(math.acos(min(1, abs(_dot(d2, nrm)))))
    ev.append((k, q, i, 'in', r))
    d, cur, last = d2, q, k
    for _ in range(maxev):
        best = None
        for k in range(N):
            if k == last:
                continue
            t = hit(cur, d, poly[k], poly[(k + 1) % N])
            if t is not None and (best is None or t < best[0]):
                best = (t, k)
        t, k = best
        q = _add(cur, _mul(d, t)); pts.append(q)
        nrm = onormal(poly[k], poly[(k + 1) % N])
        i = D_(math.acos(min(1, abs(_dot(d, nrm)))))
        nin = _mul(nrm, -1)  # 指向玻璃內
        d2 = refract(d, nin, n, n_out)
        if d2 is None:
            ev.append((k, q, i, 'tir', None))
            d = reflect(d, nrm); cur, last = q, k
            continue
        r = D_(math.acos(min(1, abs(_dot(d2, nrm)))))
        ev.append((k, q, i, 'out', r))
        pts.append(_add(q, _mul(d2, tail)))
        break
    return pts, ev


def polyfig(L, poly, vlabs=(), pts=(), normals=(), arcs=(), mat='glass', matpos=None, extra='', stop=None, labs=()):
    """畫多邊形玻璃件及光路。normals: [(點, 法線方向, 長度)]；arcs: [(中心, a1, a2, r, 標籤)]。
    stop: 只畫首 stop 段光線。"""
    li = 0 if L == 'zh' else 1
    b = r'\fill[gray!15] ' + ' -- '.join('(%.3f,%.3f)' % v for v in poly) + ' -- cycle;'
    b += r'\draw[thick] ' + ' -- '.join('(%.3f,%.3f)' % v for v in poly) + ' -- cycle;'
    for v, lab, pos in vlabs:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, v[0], v[1], lab)
    segs = list(zip(pts[:-1], pts[1:]))
    if stop is not None:
        segs = segs[:stop]
    for a_, b_ in segs:
        b += rayp(a_, b_)
    for p, nd, l in normals:
        a1 = _add(p, _mul(nd, l)); a2 = _sub(p, _mul(nd, l))
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (a1 + a2)
    for c, a1, a2, r, lab in arcs:
        b += arc(c[0], c[1], a1, a2, r, lab, lr=r + 0.3)
    if matpos:
        b += r'\node at (%.3f,%.3f) {%s};' % (matpos[0], matpos[1], MED[mat][li])
    for (x, y), lab, pos in labs:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return tz(b + extra)


def ang_of(v): return D_(math.atan2(v[1], v[0]))


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# =====================================================================
# 題目 helper
# =====================================================================
CHECK = []
Q = []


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
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


ABCD = ('A', 'B', 'C', 'D')
PQRS = ('P', 'Q', 'R', 'S')

# =====================================================================
# 全內反射條件（tir）— MC
# =====================================================================
T = 'tir'

# t1 易：由光疏射向光密
mc(1, r'一條光線在介質 P（折射率 1.38）中以入射角 $75^\circ$ 射到介質 P 與介質 Q（折射率 1.62）的界面。下列哪一項正確描述光線在界面的情況？',
   r'A ray of light in medium P (refractive index 1.38) strikes the boundary between medium P and medium Q (refractive index 1.62) at an angle of incidence of $75^\circ$. Which of the following correctly describes what happens to the ray at the boundary?',
   ('光線折射進入 Q，並偏向法線', 'The ray refracts into Q and bends towards the normal'),
   [('光線發生全內反射，因為入射角很大', 'The ray is totally internally reflected because the angle of incidence is large'),
    ('光線折射進入 Q，並偏離法線', 'The ray refracts into Q and bends away from the normal'),
    ('折射光線沿界面前進', 'The refracted ray travels along the boundary')], 'B',
   r'光由折射率較小的 P 射向折射率較大的 Q，即由光疏介質射向光密介質，不符合全內反射的第一個條件；無論入射角多大，光都會折射進入 Q 並偏向法線（折射角小於入射角）。A 只看入射角而忽略了光行進的方向；C、D 是光由光密射向光疏時才會出現的情況。',
   r'Light travels from P (smaller refractive index) to Q (larger refractive index), i.e. from an optically less dense medium to a denser one. The first condition for total internal reflection is not met, so however large the angle of incidence is, the light refracts into Q and bends towards the normal. A considers only the angle of incidence and ignores the direction of travel; C and D can only happen when light travels from a denser to a less dense medium.')

# t2 易：由圖選光路（i > C）
Q2f = {L: bnd(L, 'air', 'perspex', 50, 'none', paths=[(20, 'P'), (0, 'Q'), (320, 'R'), (60, 'S')]) for L in ('zh', 'en')}
mc(1, r'一條光線在亞克力中以入射角 $50^\circ$ 射到亞克力–空氣界面上的 O 點，如下圖所示。亞克力–空氣界面的臨界角為 $42.2^\circ$。光線離開 O 點後會沿哪一條路徑前進？',
   r'A ray of light in acrylic strikes the acrylic–air boundary at point O with an angle of incidence of $50^\circ$, as shown below. The critical angle of the acrylic–air boundary is $42.2^\circ$. Along which path does the light travel after leaving O?',
   'R', ['P', 'Q', 'S'], 'C',
   r'光由光密的亞克力射向光疏的空氣，而且入射角 $50^\circ$ 大於臨界角 $42.2^\circ$，所以發生全內反射，光沿 R 反射，反射角等於入射角 $50^\circ$。P 是 $i<C$ 時的折射光線；Q 是 $i=C$ 時的折射光線；S 偏向法線，是光由光疏射向光密時的情況。',
   r'Light travels from the denser acrylic to the less dense air and the angle of incidence $50^\circ$ is greater than the critical angle $42.2^\circ$, so total internal reflection occurs. The light is reflected along R with angle of reflection $50^\circ$. P is the refracted ray when $i<C$; Q is the refracted ray when $i=C$; S bends towards the normal, which happens only when light goes from a less dense to a denser medium.',
   fig_zh=Q2f['zh'], fig_en=Q2f['en'])

# t3 易：哪些情況可能發生全內反射
mc(1, r'玻璃、水和空氣的折射率分別為 1.56、1.33 和 1.00。在以下哪些情況中，只要入射角足夠大，光便可能發生全內反射？\\(1) 光在水中射向水–玻璃界面\\(2) 光在玻璃中射向玻璃–水界面\\(3) 光在空氣中射向空氣–水界面',
   r'The refractive indices of glass, water and air are 1.56, 1.33 and 1.00 respectively. In which of the following situations may total internal reflection occur if the angle of incidence is large enough?\\(1) light in water striking a water–glass boundary\\(2) light in glass striking a glass–water boundary\\(3) light in air striking an air–water boundary',
   st('2'), [st('1'), st('12'), st('23')], 'A',
   r'全內反射只會在光由光密介質（折射率較大）射向光疏介質（折射率較小）時發生。(2) 由玻璃（1.56）射向水（1.33），符合條件。(1) 由水射向玻璃、(3) 由空氣射向水，都是由光疏射向光密，折射角永遠小於入射角，不會發生全內反射。',
   r'Total internal reflection can only occur when light travels from an optically denser medium (larger refractive index) to a less dense one. (2) is from glass (1.56) to water (1.33), so it is possible. In (1) (water to glass) and (3) (air to water) the light goes from a less dense to a denser medium; the angle of refraction is always smaller than the angle of incidence, so total internal reflection cannot occur.')

# t4 易：i = C 時的折射角
mc(1, r'一枚藍寶石戒指內的一條光線以入射角 $34.4^\circ$ 射到藍寶石–空氣界面。該界面的臨界角剛好是 $34.4^\circ$。折射角是多少？',
   r'A ray of light inside a sapphire ring strikes the sapphire–air boundary at an angle of incidence of $34.4^\circ$. The critical angle of this boundary is exactly $34.4^\circ$. What is the angle of refraction?',
   r'$90^\circ$', [r'$0^\circ$', r'$34.4^\circ$', r'$55.6^\circ$'], 'D',
   r'臨界角的定義：入射角等於臨界角時，折射角為 $90^\circ$，折射光線沿界面前進。A 誤以為沒有折射光線；B 誤以為光線不偏折；C 是入射光線與界面的夾角（$90^\circ-34.4^\circ$），並非折射角。',
   r'By definition, when the angle of incidence equals the critical angle, the angle of refraction is $90^\circ$ and the refracted ray travels along the boundary. A wrongly assumes there is no refracted ray; B assumes no bending; C is the angle between the incident ray and the boundary ($90^\circ-34.4^\circ$), not the angle of refraction.')

# t5 易：i 增大至接近 C
mc(1, r'一條光線在玻璃中射到玻璃–空氣界面，入射角由 $10^\circ$ 逐漸增大，但仍小於臨界角。在此過程中，下列哪些正確？\\(1) 折射光線愈來愈暗\\(2) 反射光線愈來愈亮\\(3) 折射角愈來愈小',
   r'A ray of light in glass strikes a glass–air boundary. The angle of incidence is gradually increased from $10^\circ$ but remains smaller than the critical angle. Which of the following are correct during this process?\\(1) The refracted ray becomes dimmer.\\(2) The reflected ray becomes brighter.\\(3) The angle of refraction becomes smaller.',
   st('12'), [st('1'), st('3'), st('123')], 'C',
   r'入射角增大時，被反射的光的比例增加，所以反射光線變亮、折射光線變暗。由 $n\sin i=\sin r$，$i$ 增大則 $r$ 也增大（直至 $i=C$ 時 $r=90^\circ$），所以 (3) 錯。',
   r'As the angle of incidence increases, a larger fraction of the light is reflected, so the reflected ray becomes brighter and the refracted ray dimmer. From $n\sin i=\sin r$, $r$ increases as $i$ increases (until $r=90^\circ$ when $i=C$), so (3) is wrong.')

# t6 易：全內反射時反射多少光
mc(1, r'光線在某界面發生全內反射。入射光的能量有多少被反射？',
   r'A ray of light undergoes total internal reflection at a boundary. How much of the energy of the incident light is reflected?',
   ('全部', 'All of it'),
   [('約一半', 'About half of it'),
    ('大部分，但仍有小部分折射出去', 'Most of it, but a small part is still refracted out'),
    ('只有很少部分，大部分被吸收', 'Only a small part; most is absorbed')], 'A',
   r'「全」內反射的意思是沒有折射光線，入射光全部被反射回原來的介質。C 是入射角略小於臨界角時的情況（部分反射、部分折射）。',
   r'"Total" internal reflection means there is no refracted ray: all the incident light is reflected back into the original medium. C describes the case when the angle of incidence is slightly smaller than the critical angle (partial reflection and partial refraction).')

# t7 中：選圖 i = C
def _f7(L):
    it = [mini(42, 'S', 'air', 'perspex', L), mini(42, 'SR', 'air', 'perspex', L),
          mini(42, 'R', 'air', 'perspex', L), mini(42, 'Tr', 'air', 'perspex', L, r=60)]
    return four(L, it)
mc(2, r'一條光線在亞克力中以入射角 $42^\circ$ 射到亞克力–空氣界面。亞克力–空氣界面的臨界角為 $42^\circ$。下列哪一幅圖最能顯示光線在界面上的光路？',
   r'A ray of light in acrylic strikes the acrylic–air boundary at an angle of incidence of $42^\circ$. The critical angle of the acrylic–air boundary is $42^\circ$. Which of the following diagrams best shows the paths of light at the boundary?',
   'B', ['A', 'C', 'D'], 'B',
   r'$i=C$ 時，折射角為 $90^\circ$，折射光線沿界面前進；同時仍有部分光被反射，反射角等於 $42^\circ$。所以要同時畫沿界面的折射光線及反射光線（B）。A 漏了反射光線；C 是 $i>C$ 時的全內反射；D 是 $i<C$ 時的情況。',
   r'When $i=C$, the angle of refraction is $90^\circ$ and the refracted ray travels along the boundary; part of the light is still reflected with angle of reflection $42^\circ$. So both the refracted ray along the boundary and the reflected ray must be drawn (B). A misses the reflected ray; C shows total internal reflection ($i>C$); D shows the case $i<C$.',
   fig_zh=_f7('zh'), fig_en=_f7('en'), optfig=True)

# t8 中：選圖 i > C
def _f8(L):
    it = [mini(60, 'Tr', 'air', 'water', L, r=75), mini(60, 'SR', 'air', 'water', L),
          mini(60, 'W', 'air', 'water', L, r=40), mini(60, 'R', 'air', 'water', L)]
    return four(L, it)
mc(2, r'一條光線在水中以入射角 $60^\circ$ 射到水面。水–空氣界面的臨界角為 $48.8^\circ$。下列哪一幅圖最能顯示光線在水面的光路？',
   r'A ray of light in water strikes the water surface at an angle of incidence of $60^\circ$. The critical angle of the water–air boundary is $48.8^\circ$. Which of the following diagrams best shows the path of light at the water surface?',
   'D', ['A', 'B', 'C'], 'D',
   r'$60^\circ>48.8^\circ$，光由光密的水射向光疏的空氣，發生全內反射：沒有折射光線，光全部反射，反射角等於入射角 $60^\circ$（D）。A 仍有折射光線；B 是 $i=C$ 時的光路；C 的反射角不等於入射角，違反反射定律。',
   r'Since $60^\circ>48.8^\circ$ and light goes from the denser water to the less dense air, total internal reflection occurs: there is no refracted ray, all the light is reflected and the angle of reflection equals the angle of incidence, $60^\circ$ (D). A still has a refracted ray; B is the path when $i=C$; in C the angle of reflection is not equal to the angle of incidence, which violates the law of reflection.',
   fig_zh=_f8('zh'), fig_en=_f8('en'), optfig=True)

# t9 中：P→Q 偏向法線
mc(2, r'光由介質 P 射進介質 Q 時偏向法線。下列哪些正確？\\(1) 光由 Q 射向 P 時可能發生全內反射。\\(2) 光由 P 射向 Q 時不可能發生全內反射。\\(3) P 的折射率大於 Q 的折射率。',
   r'Light bends towards the normal when it travels from medium P into medium Q. Which of the following are correct?\\(1) Total internal reflection may occur when light travels from Q towards P.\\(2) Total internal reflection cannot occur when light travels from P towards Q.\\(3) The refractive index of P is greater than that of Q.',
   st('12'), [st('1'), st('13'), st('123')], 'A',
   r'光偏向法線，即折射角小於入射角，表示 Q 是光密介質（$n_Q>n_P$），所以 (3) 錯。全內反射只會在光由光密射向光疏時發生：由 Q 射向 P 可能發生（入射角大於臨界角時），由 P 射向 Q 則不可能，所以 (1)、(2) 正確。',
   r'Bending towards the normal means the angle of refraction is smaller than the angle of incidence, so Q is the denser medium ($n_Q>n_P$) and (3) is wrong. Total internal reflection only occurs from a denser to a less dense medium: it may occur from Q towards P (if the angle of incidence exceeds the critical angle) but never from P towards Q. So (1) and (2) are correct.')

# t10 中：由一組折射數據推斷
C10 = asind(sind(30) / sind(45))
mc(2, r'一條光線由介質 X 射進介質 Y，入射角為 $30^\circ$ 時折射角為 $45^\circ$。若入射角增至 $50^\circ$，會有甚麼情況？',
   r'A ray of light travels from medium X into medium Y. When the angle of incidence is $30^\circ$, the angle of refraction is $45^\circ$. If the angle of incidence is increased to $50^\circ$, what will happen?',
   ('光線發生全內反射', 'The ray is totally internally reflected'),
   [(r'光線折射進入 Y，折射角約為 $75^\circ$', r'The ray refracts into Y with an angle of refraction of about $75^\circ$'),
    ('折射光線沿界面前進', 'The refracted ray travels along the boundary'),
    ('光線折射進入 Y，並偏向法線', 'The ray refracts into Y and bends towards the normal')], 'C',
   r'$n_X\sin30^\circ=n_Y\sin45^\circ$，所以 X 是光密介質。臨界角：$\sin C=\dfrac{n_Y}{n_X}=\dfrac{\sin30^\circ}{\sin45^\circ}$，$C=%s^\circ$。$50^\circ>C$，光線發生全內反射。A 誤以為折射角與入射角成正比；B 只在 $i=C=45^\circ$ 時發生；D 弄錯了偏折方向。' % sf(C10, 3),
   r'$n_X\sin30^\circ=n_Y\sin45^\circ$, so X is the denser medium. Critical angle: $\sin C=\dfrac{n_Y}{n_X}=\dfrac{\sin30^\circ}{\sin45^\circ}$, $C=%s^\circ$. Since $50^\circ>C$, total internal reflection occurs. A wrongly assumes the angle of refraction is proportional to the angle of incidence; B happens only when $i=C=45^\circ$; D has the wrong direction of bending.' % sf(C10, 3))
assert sf(C10, 3) == '45.0'

# t11 中：30°-60°-90° 稜鏡
def _prism306(L, stop=2, n=1.56, y0=0.8, extra=''):
    AB = 2.2; AC = AB / tand(30)
    A, Cp, B = (0, 0), (AC, 0), (0, AB)
    poly = [A, Cp, B]
    pts, ev = trace(poly, (-1.3, y0), (1, 0), n)
    q = ev[1][1]
    nr = onormal(Cp, B)
    b = r'\draw (0.25,0) -- (0.25,0.25) -- (0,0.25);'
    b += arc(Cp[0], Cp[1], 150, 180, 0.8, r'$30^\circ$', lr=1.15)
    b += arc(B[0], B[1], 270, 270 + 60, 0.55, r'$60^\circ$', lr=0.88)
    nd = nr
    return polyfig(L, poly, vlabs=[(A, 'A', 'below left'), (Cp, 'C', 'below right'), (B, 'B', 'above')],
                   pts=pts, normals=[(q, nd, 0.9)], stop=stop, mat='glass', matpos=(1.1, 0.35), extra=b + extra), ev
def _prism_c60(L, stop=2, n=1.56, y0=1.3, extra=''):
    """直角稜鏡：∠A = 90°（左下），∠C = 60°（右下），∠B = 30°（上）。光線水平垂直射入 AB。"""
    AC = 2.1; AB = AC * tand(60)
    A, Cp, B = (0, 0), (AC, 0), (0, AB)
    poly = [A, Cp, B]
    pts, ev = trace(poly, (-1.3, y0), (1, 0), n)
    q = ev[1][1]
    nr = onormal(Cp, B)
    b = r'\draw (0.25,0) -- (0.25,0.25) -- (0,0.25);'
    b += arc(Cp[0], Cp[1], 120, 180, 0.55, r'$60^\circ$', lr=0.9)
    b += arc(B[0], B[1], 270, 270 + 30, 0.8, r'$30^\circ$', lr=1.15)
    return polyfig(L, poly, vlabs=[(A, 'A', 'below left'), (Cp, 'C', 'below right'), (B, 'B', 'above')],
                   pts=pts, normals=[(q, nr, 0.9)], stop=stop, mat='glass', matpos=(0.6, 0.7), extra=b + extra), ev
f11z, ev11 = _prism_c60('zh'); f11e, _ = _prism_c60('en')
i11 = ev11[1][2]
e11 = ev11[1][4]
assert abs(i11 - 30) < 1e-6 and ev11[1][3] == 'out'
mc(2, r'一條光線垂直射入玻璃稜鏡 ABC 的 AB 面，然後射到 BC 面，如下圖所示。$\angle A=90^\circ$，$\angle C=60^\circ$。玻璃–空氣界面的臨界角為 $39.9^\circ$。光線在 BC 面的入射角是多少？光線在 BC 面會有甚麼情況？',
   r'A ray of light enters face AB of a glass prism ABC normally and then strikes face BC, as shown below. $\angle A=90^\circ$ and $\angle C=60^\circ$. The critical angle of the glass–air boundary is $39.9^\circ$. What is the angle of incidence at face BC, and what happens to the ray at BC?',
   (r'$30^\circ$；折射離開稜鏡', r'$30^\circ$; refracts out of the prism'),
   [(r'$60^\circ$；發生全內反射', r'$60^\circ$; total internal reflection'),
    (r'$30^\circ$；發生全內反射', r'$30^\circ$; total internal reflection'),
    (r'$60^\circ$；折射離開稜鏡', r'$60^\circ$; refracts out of the prism')], 'B',
   r'光線平行於 AC，與 BC 的夾角等於 $\angle C=60^\circ$，所以與 BC 法線的夾角（入射角）為 $90^\circ-60^\circ=30^\circ$。$30^\circ<39.9^\circ$，不會全內反射，光線折射離開稜鏡（折射角 $=%s^\circ$，另有弱反射）。A 把光線與界面的夾角當作入射角，又以為大角便全內反射；C 以為光由玻璃射向空氣必定全內反射，忽略了與臨界角比較；D 把光線與界面的夾角當作入射角。' % sf(e11, 3),
   r'The ray is parallel to AC, so it makes $\angle C=60^\circ$ with BC and the angle with the normal to BC (angle of incidence) is $90^\circ-60^\circ=30^\circ$. Since $30^\circ<39.9^\circ$, there is no total internal reflection: the ray refracts out of the prism (angle of refraction $=%s^\circ$, with weak reflection). A takes the angle between the ray and the surface as the angle of incidence and assumes a large angle gives total internal reflection; C assumes light going from glass to air is always totally reflected, ignoring the comparison with the critical angle; D takes the angle between the ray and the surface as the angle of incidence.' % sf(e11, 3),
   fig_zh=f11z, fig_en=f11e)

# t12 中：油缸底的光源
mc(2, r'一個細小光源 S 放在一缸油的底部。由 S 發出的三條光線射到油面的 X、Y 和 Z 點，入射角分別為 $30^\circ$、$42.9^\circ$ 和 $55^\circ$，如下圖所示。油–空氣界面的臨界角為 $42.9^\circ$。下列哪些正確？\\(1) X 處有光折射進入空氣。\\(2) Y 處沒有反射光線。\\(3) Z 處沒有光射進空氣。',
   r'A small light source S is placed at the bottom of a tank of oil. Three rays from S strike the oil surface at points X, Y and Z with angles of incidence $30^\circ$, $42.9^\circ$ and $55^\circ$ respectively, as shown below. The critical angle of the oil–air boundary is $42.9^\circ$. Which of the following are correct?\\(1) Some light refracts into the air at X.\\(2) There is no reflected ray at Y.\\(3) No light passes into the air at Z.',
   st('13'), [st('1'), st('12'), st('23')], 'D',
   r'X：$30^\circ<C$，光折射進入空氣（同時有弱反射），(1) 正確。Y：$i=C$，折射光線沿油面前進，但仍有部分光反射，所以 (2) 錯。Z：$55^\circ>C$，發生全內反射，沒有光射進空氣，(3) 正確。',
   r'At X, $30^\circ<C$, so light refracts into the air (with weak reflection): (1) is correct. At Y, $i=C$: the refracted ray travels along the surface but some light is still reflected, so (2) is wrong. At Z, $55^\circ>C$: total internal reflection occurs and no light enters the air, so (3) is correct.',
   **figs(tank, 2.0, [(30, 'X', 'none'), (42.9, 'Y', 'none'), (55, 'Z', 'none')], 'oil', 6.0, 1.0))

# t13 難：玻璃塊由空氣浸入液體
C13a, C13b = crit(1.56), crit(1.56, 1.47)
r13 = asind(1.56 * sind(45) / 1.47)
mc(3, r'一條光線在玻璃塊（折射率 1.56）內以入射角 $45^\circ$ 射到玻璃塊的頂面。玻璃塊放在空氣中時，光線在頂面發生全內反射。現把玻璃塊浸入折射率為 1.47 的液體中，光線仍以入射角 $45^\circ$ 射到頂面。會有甚麼情況？',
   r'A ray of light inside a glass block (refractive index 1.56) strikes the top face of the block at an angle of incidence of $45^\circ$. When the block is in air, the ray is totally internally reflected at the top face. The block is now immersed in a liquid of refractive index 1.47 and the ray still strikes the top face at $45^\circ$. What will happen?',
   ('光線折射進入液體，並偏離法線', 'The ray refracts into the liquid and bends away from the normal'),
   [(r'光線仍發生全內反射，因為 $45^\circ$ 大於玻璃的臨界角', r'The ray is still totally internally reflected because $45^\circ$ is greater than the critical angle of glass'),
    ('折射光線沿頂面前進', 'The refracted ray travels along the top face'),
    ('光線折射進入液體，並偏向法線', 'The ray refracts into the liquid and bends towards the normal')], 'A',
   r'在空氣中 $C=\sin^{-1}\dfrac{1}{1.56}=%s^\circ$，$45^\circ>C$，所以全內反射。在液體中，玻璃–液體界面的臨界角 $\sin C^{\prime}=\dfrac{1.47}{1.56}$，$C^{\prime}=%s^\circ$；$45^\circ<C^{\prime}$，所以光折射進入液體。玻璃比液體光密，光偏離法線（折射角 $=%s^\circ$）。B 沿用了玻璃–空氣界面的臨界角；臨界角取決於界面兩邊的介質。' % (sf(C13a, 3), sf(C13b, 3), sf(r13, 3)),
   r'In air, $C=\sin^{-1}\dfrac{1}{1.56}=%s^\circ$ and $45^\circ>C$, so TIR occurs. In the liquid, the critical angle of the glass–liquid boundary is given by $\sin C^{\prime}=\dfrac{1.47}{1.56}$, $C^{\prime}=%s^\circ$; since $45^\circ<C^{\prime}$, the light refracts into the liquid. Glass is denser than the liquid, so the ray bends away from the normal (angle of refraction $=%s^\circ$). B wrongly uses the critical angle of the glass–air boundary; the critical angle depends on the media on both sides.' % (sf(C13a, 3), sf(C13b, 3), sf(r13, 3)))

# t14 中：哪些改變可令光發生全內反射
mc(2, r'一條光線在玻璃中射到玻璃–空氣界面，並折射進入空氣。下列哪些改變可能令光線改為發生全內反射？\\(1) 增大入射角\\(2) 把界面另一邊的空氣換成水\\(3) 改用折射率較大的玻璃（入射角不變）',
   r'A ray of light in glass strikes a glass–air boundary and refracts into the air. Which of the following changes may cause the ray to be totally internally reflected instead?\\(1) increasing the angle of incidence\\(2) replacing the air on the other side of the boundary with water\\(3) using a glass of larger refractive index (same angle of incidence)',
   st('13'), [st('1'), st('12'), st('123')], 'C',
   r'(1) 入射角增至大於臨界角便發生全內反射。(3) 玻璃折射率增大，$\sin C=\dfrac{1}{n}$ 變小，臨界角減小，原來的入射角可能已大於新的臨界角。(2) 換成水後，$\sin C=\dfrac{n_{\text{水}}}{n_{\text{玻璃}}}$ 變大，臨界角增大，更難發生全內反射，所以錯。',
   r'(1) TIR occurs once the angle of incidence exceeds the critical angle. (3) A larger refractive index gives a smaller $\sin C=\dfrac{1}{n}$, i.e. a smaller critical angle, which the original angle of incidence may exceed. (2) With water, $\sin C=\dfrac{n_{\text{water}}}{n_{\text{glass}}}$ becomes larger, so the critical angle increases and TIR becomes harder: wrong.')

# t15 易：光纖傳光的條件
mc(1, r'光可沿一條光纖由一端傳到另一端。要光線在纖芯內不斷發生全內反射，下列哪些是必須的？\\(1) 纖芯的折射率大於包層的折射率\\(2) 光線在纖芯–包層界面的入射角大於臨界角\\(3) 光纖必須保持筆直',
   r'Light can travel along an optical fibre from one end to the other. For the light to undergo total internal reflection repeatedly inside the core, which of the following are necessary?\\(1) The refractive index of the core is greater than that of the cladding.\\(2) The angle of incidence at the core–cladding boundary is greater than the critical angle.\\(3) The fibre must be kept straight.',
   st('12'), [st('2'), st('23'), st('123')], 'B',
   r'(1)、(2) 正是全內反射的兩個條件：光由光密（纖芯）射向光疏（包層），而入射角大於臨界角。光纖可以彎曲，只要彎得不太急，入射角仍大於臨界角，光便能繼續傳送，所以 (3) 不是必須的。',
   r'(1) and (2) are exactly the two conditions for TIR: light travels from the denser core towards the less dense cladding, and the angle of incidence exceeds the critical angle. A fibre can be bent; as long as the bend is not too sharp, the angle of incidence stays above the critical angle and light is still guided, so (3) is not necessary.')

# t16 難：平行邊玻璃塊不會全內反射
r16 = asind(sind(80) / 1.56); C16 = crit(1.56)
assert r16 < C16
mc(3, r'一條光線在空氣中以入射角 $80^\circ$ 射到一塊平行邊玻璃塊（折射率 1.56）的頂面，折射進入玻璃後射到底面。下列哪一項正確描述光線在底面的情況？',
   r'A ray of light in air strikes the top face of a parallel-sided glass block (refractive index 1.56) at an angle of incidence of $80^\circ$. It refracts into the glass and then strikes the bottom face. Which of the following correctly describes what happens to the ray at the bottom face?',
   (r'光線射出玻璃，折射角為 $80^\circ$', r'The ray leaves the glass with an angle of refraction of $80^\circ$'),
   [('光線發生全內反射，因為入射角很大', 'The ray is totally internally reflected because the angle of incidence is large'),
    ('折射光線沿底面前進', 'The refracted ray travels along the bottom face'),
    ('光線射出玻璃，並偏向法線', 'The ray leaves the glass and bends towards the normal')], 'D',
   r'在頂面：$\sin r=\dfrac{\sin80^\circ}{1.56}$，$r=%s^\circ$。兩面平行，所以光線在底面的入射角也是 $%s^\circ$，小於臨界角 $%s^\circ$（$\sin r=\dfrac{\sin80^\circ}{n}<\dfrac{1}{n}=\sin C$），不會全內反射。由 $1.56\sin%s^\circ=\sin\theta$，射出的折射角 $\theta=80^\circ$，光線偏離法線並與原入射光線平行。A 把空氣中的入射角誤當作底面的入射角；B 需 $i=C$；C 弄錯了偏折方向。' % (sf(r16, 3), sf(r16, 3), sf(C16, 3), sf(r16, 3)),
   r'At the top face: $\sin r=\dfrac{\sin80^\circ}{1.56}$, $r=%s^\circ$. The faces are parallel, so the angle of incidence at the bottom face is also $%s^\circ$, smaller than the critical angle $%s^\circ$ (since $\sin r=\dfrac{\sin80^\circ}{n}<\dfrac{1}{n}=\sin C$), so no TIR occurs. From $1.56\sin%s^\circ=\sin\theta$, the ray emerges at $\theta=80^\circ$, bending away from the normal and parallel to the original ray. A uses the angle in air as the angle at the bottom face; B requires $i=C$; C has the wrong direction of bending.' % (sf(r16, 3), sf(r16, 3), sf(C16, 3), sf(r16, 3)))

# t17 中：i = C 時反射光線與折射光線的夾角
mc(2, r'石英內的一條光線以入射角 $43.2^\circ$ 射到石英–空氣界面，該界面的臨界角為 $43.2^\circ$。反射光線與折射光線之間的夾角是多少？',
   r'A ray of light in quartz strikes the quartz–air boundary at an angle of incidence of $43.2^\circ$. The critical angle of this boundary is $43.2^\circ$. What is the angle between the reflected ray and the refracted ray?',
   r'$%s^\circ$' % sf(90 - 43.2, 3), [r'$43.2^\circ$', r'$%s^\circ$' % sf(2 * 43.2, 3), r'$%s^\circ$' % sf(90 + 43.2, 4)], 'A',
   r'$i=C$，折射光線沿界面前進。反射光線與法線成 $43.2^\circ$，所以與界面成 $90^\circ-43.2^\circ=%s^\circ$，這就是反射光線與折射光線的夾角。B 是反射角；C 是入射光線與反射光線的夾角；D 是反射光線與界面另一方向的夾角。' % sf(90 - 43.2, 3),
   r'Since $i=C$, the refracted ray travels along the boundary. The reflected ray makes $43.2^\circ$ with the normal, so it makes $90^\circ-43.2^\circ=%s^\circ$ with the boundary, which is the angle between the reflected and refracted rays. B is the angle of reflection; C is the angle between the incident and reflected rays; D is measured from the other direction along the boundary.' % sf(90 - 43.2, 3))

# t18 易：i < C
mc(1, r'一條光線在水中以入射角 $30^\circ$ 射到水面。水–空氣界面的臨界角為 $48.8^\circ$。下列哪一項最能描述光線在水面的情況？',
   r'A ray of light in water strikes the water surface at an angle of incidence of $30^\circ$. The critical angle of the water–air boundary is $48.8^\circ$. Which of the following best describes what happens to the ray at the water surface?',
   ('大部分光折射進入空氣並偏離法線，小部分光被反射', 'Most of the light refracts into the air, bending away from the normal, and a small part is reflected'),
   [('光線發生全內反射', 'The ray is totally internally reflected'),
    ('折射光線沿水面前進', 'The refracted ray travels along the water surface'),
    ('光折射進入空氣並偏向法線', 'The light refracts into the air and bends towards the normal')], 'C',
   r'$30^\circ$ 小於臨界角 $48.8^\circ$，不符合全內反射的條件。光由光密的水射進光疏的空氣，偏離法線；同時有小部分光被反射（部分反射）。A 需 $i>C$；B 需 $i=C$；D 弄錯了偏折方向。',
   r'$30^\circ$ is smaller than the critical angle $48.8^\circ$, so the conditions for TIR are not met. Light passes from the denser water into the less dense air and bends away from the normal; a small part is reflected (partial reflection). A needs $i>C$; B needs $i=C$; D has the wrong bending direction.')

# t19 難：三層介質
def _f19(L):
    li = 0 if L == 'zh' else 1
    W = 3.2
    y1, y2 = 1.15, 2.3
    b = r'\fill[gray!25] (%.2f,-2.0) rectangle (%.2f,0); \fill[gray!8] (%.2f,0) rectangle (%.2f,%.2f); \fill[gray!16] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (-W, W, -W, W, y1, -W, y1, W, y2 + 1.1)
    b += r'\draw (%.2f,0) -- (%.2f,0) (%.2f,%.2f) -- (%.2f,%.2f);' % (-W, W, -W, y1, W, y1)
    b += r'\node[anchor=south west] at (%.2f,-1.95) {%s};' % (-W, MED['P'][li])
    b += r'\node[anchor=west] at (%.2f,%.2f) {%s};' % (-W, y1 / 2, MED['Q'][li])
    b += r'\node[anchor=north west] at (%.2f,%.2f) {%s};' % (-W, y2 + 1.05, MED['Y'][li].replace('Y', 'R'))
    x2 = y1 * tand(45)
    st0 = P2(0, 0, 240, 1.9)
    b += rayp(st0, (0, 0)) + rayp((0, 0), (x2, y1))
    end = P2(x2, y1, 90 - 35, 1.7)
    b += rayp((x2, y1), end)
    b += r'\draw[dashed] (0,-1.6) -- (0,0.9) (%.3f,%.3f) -- (%.3f,%.3f);' % (x2, y1 - 0.9, x2, y1 + 1.5)
    b += arc(0, 0, 240, 270, 0.8, r'$30^\circ$', lr=1.32)
    b += arc(0, 0, 45, 90, 0.55, r'$45^\circ$', lr=0.88)
    b += arc(x2, y1, 55, 90, 0.7, r'$35^\circ$', lr=1.02)
    return tz(b)
MED['R'] = ('介質 R', 'medium R')
mc(3, r'一條光線由介質 P 射進介質 Q，再射進介質 R，光路及各角度如下圖所示。在以下哪些情況中，只要入射角足夠大，光便可能發生全內反射？\\(1) 光由 P 射向 Q\\(2) 光由 R 射向 Q\\(3) 光由 R 射向 P',
   r'A ray of light travels from medium P into medium Q and then into medium R. The path and the angles are shown below. In which of the following situations may total internal reflection occur if the angle of incidence is large enough?\\(1) light travelling from P towards Q\\(2) light travelling from R towards Q\\(3) light travelling from R towards P',
   st('12'), [st('1'), st('13'), st('123')], 'B',
   r'$n_P\sin30^\circ=n_Q\sin45^\circ=n_R\sin35^\circ$。正弦值愈小，折射率愈大：$\sin30^\circ<\sin35^\circ<\sin45^\circ$，所以 $n_P>n_R>n_Q$。全內反射須由光密射向光疏：P→Q（$n_P>n_Q$）及 R→Q（$n_R>n_Q$）都可能；R→P 是由光疏射向光密，不可能。',
   r'$n_P\sin30^\circ=n_Q\sin45^\circ=n_R\sin35^\circ$. The smaller the sine, the larger the refractive index: $\sin30^\circ<\sin35^\circ<\sin45^\circ$, so $n_P>n_R>n_Q$. TIR needs light to go from a denser to a less dense medium: P→Q ($n_P>n_Q$) and R→Q ($n_R>n_Q$) are possible; R→P is from less dense to denser, so it is impossible.',
   fig_zh=_f19('zh'), fig_en=_f19('en'))

# t20 中：半圓形玻璃塊 i 由 C 增至 60°
mc(2, r'一名學生把光線沿半徑射向半圓形亞克力塊的圓心 O。當入射角為 $42^\circ$ 時，折射光線剛好沿平面射出。他把入射角增至 $60^\circ$。與入射角為 $42^\circ$ 時比較，下列哪些正確？\\(1) 沒有折射光線射進空氣。\\(2) 反射角為 $60^\circ$。\\(3) 反射光線較亮。',
   r'A student directs a ray of light along a radius towards the centre O of a semicircular acrylic block. When the angle of incidence is $42^\circ$, the refracted ray just emerges along the flat surface. He increases the angle of incidence to $60^\circ$. Compared with the case of $42^\circ$, which of the following are correct?\\(1) No refracted ray enters the air.\\(2) The angle of reflection is $60^\circ$.\\(3) The reflected ray is brighter.',
   st('123'), [st('1'), st('12'), st('13')], 'D',
   r'折射光線沿平面射出，表示臨界角 $C=42^\circ$。$60^\circ>C$，發生全內反射：(1) 沒有折射光線；(2) 反射角等於入射角 $60^\circ$；(3) 入射光全部被反射，比 $i=C$ 時（仍有光沿界面折射）的反射光線亮。',
   r'The refracted ray along the flat surface means the critical angle $C=42^\circ$. Since $60^\circ>C$, TIR occurs: (1) there is no refracted ray; (2) the angle of reflection equals the angle of incidence, $60^\circ$; (3) all the incident light is reflected, so the reflected ray is brighter than at $i=C$ (when some light still refracts along the boundary).')

# t21 易：部分反射的反射角
mc(1, r'一條光線在玻璃中以入射角 $25^\circ$ 射到玻璃–空氣界面。玻璃–空氣界面的臨界角為 $41^\circ$。反射光線的反射角是多少？',
   r'A ray of light in glass strikes a glass–air boundary at an angle of incidence of $25^\circ$. The critical angle of the glass–air boundary is $41^\circ$. What is the angle of reflection of the reflected ray?',
   (r'$25^\circ$', r'$25^\circ$'), [('沒有反射光線', 'There is no reflected ray'), (r'$41^\circ$', r'$41^\circ$'), (r'$65^\circ$', r'$65^\circ$')], 'B',
   r'$25^\circ<C$，光主要折射進入空氣，但仍有部分光被反射（部分反射）。反射光線遵守反射定律，反射角 = 入射角 = $25^\circ$。A 誤以為只有全內反射時才有反射光線；C 是臨界角；D 是 $90^\circ-25^\circ$。',
   r'Since $25^\circ<C$, most light refracts into the air, but some is still reflected (partial reflection). The reflected ray obeys the law of reflection: angle of reflection = angle of incidence = $25^\circ$. A wrongly thinks a reflected ray exists only in TIR; C is the critical angle; D is $90^\circ-25^\circ$.')

# t22 中：表中臨界角
C22 = [crit(1.56), crit(1.33), crit(1.56, 1.33)]
f22 = {L: table([(('界面' if L == 'zh' else 'Boundary'), [('玻璃–空氣' if L == 'zh' else 'glass–air'), ('水–空氣' if L == 'zh' else 'water–air'), ('玻璃–水' if L == 'zh' else 'glass–water')]),
                 (('臨界角' if L == 'zh' else 'Critical angle'), ['$%s^\\circ$' % sf(c, 3) for c in C22])], cw=2.3, hw=2.6) for L in ('zh', 'en')}
mc(2, r'下表列出三個界面的臨界角。在以下哪些情況中，光線以入射角 $55^\circ$ 射到界面時會發生全內反射？\\(1) 光在玻璃中射向玻璃–空氣界面\\(2) 光在水中射向水–空氣界面\\(3) 光在玻璃中射向玻璃–水界面',
   r'The table shows the critical angles of three boundaries. In which of the following situations will a ray striking the boundary at an angle of incidence of $55^\circ$ undergo total internal reflection?\\(1) light in glass striking a glass–air boundary\\(2) light in water striking a water–air boundary\\(3) light in glass striking a glass–water boundary',
   st('12'), [st('1'), st('13'), st('123')], 'A',
   r'三種情況都是由光密射向光疏，所以只需比較入射角與該界面的臨界角：(1) $55^\circ>%s^\circ$ ✓；(2) $55^\circ>%s^\circ$ ✓；(3) $55^\circ<%s^\circ$，光折射進入水 ✗。' % tuple(sf(c, 3) for c in C22),
   r'All three are from a denser to a less dense medium, so we only compare the angle of incidence with the critical angle of that boundary: (1) $55^\circ>%s^\circ$ ✓; (2) $55^\circ>%s^\circ$ ✓; (3) $55^\circ<%s^\circ$, so light refracts into the water ✗.' % tuple(sf(c, 3) for c in C22),
   fig_zh=f22['zh'], fig_en=f22['en'])
assert C22[0] < 55 and C22[1] < 55 and C22[2] > 55

# t23 難：等邊稜鏡
def _equi(L, iin, n=1.56, stop=2, side=3.6, arcs_in=True):
    A = (0, 0); Bv = (side, 0); Cv = (side / 2, side * math.sqrt(3) / 2)
    poly = [A, Bv, Cv]
    # 光線射向 AC 面（左邊）的中點附近
    M = (side * 0.25, side * math.sqrt(3) / 4 * 1.0)
    nr = onormal(Cv, A)  # AC 的外法線
    ang_n = ang_of(_mul(nr, -1))  # 指向玻璃內
    d = dirn(ang_n + iin)
    p0 = _sub(M, _mul(d, 2.5))
    pts, ev = trace(poly, p0, d, n)
    b = ''
    ex = []
    q1 = ev[0][1]
    ex.append((q1, nr, 1.3))
    if stop >= 2:
        q2 = ev[1][1]; ex.append((q2, onormal(Bv, Cv), 0.8))
    a1, a2 = sorted([ang_of(nr), ang_of(_mul(d, -1))])
    b += arc(q1[0], q1[1], a1, a2, 0.9, r'\footnotesize $%s^\circ$' % ag(iin), lr=1.42) if arcs_in else ''
    f = polyfig(L, poly, vlabs=[(A, 'A', 'below left'), (Bv, 'B', 'below right'), (Cv, 'C', 'above')], pts=pts,
                normals=ex, stop=stop, matpos=(side / 2, 0.35), extra=b)
    return f, ev
f23z, ev23 = _equi('zh', 20); f23e, _ = _equi('en', 20)
r23 = ev23[0][4]; i23 = ev23[1][2]
assert abs(i23 - (60 - r23)) < 1e-6 and ev23[1][3] == 'tir'
mc(3, r'一條光線在空氣中以入射角 $20^\circ$ 射到等邊玻璃三稜鏡 ABC 的 AC 面，折射後射到 BC 面，如下圖所示。玻璃的折射率為 1.56，玻璃–空氣界面的臨界角為 $39.9^\circ$。光線在 BC 面的入射角是多少？光線在 BC 面會有甚麼情況？',
   r'A ray of light in air strikes face AC of an equilateral glass prism ABC at an angle of incidence of $20^\circ$. It refracts and then strikes face BC, as shown below. The refractive index of the glass is 1.56 and the critical angle of the glass–air boundary is $39.9^\circ$. What is the angle of incidence at face BC, and what happens to the ray at BC?',
   (r'$%s^\circ$；發生全內反射' % sf(i23, 3), r'$%s^\circ$; total internal reflection' % sf(i23, 3)),
   [(r'$%s^\circ$；折射離開稜鏡' % sf(r23, 3), r'$%s^\circ$; refracts out of the prism' % sf(r23, 3)),
    (r'$40.0^\circ$；發生全內反射', r'$40.0^\circ$; total internal reflection'),
    (r'$%s^\circ$；折射離開稜鏡' % sf(i23, 3), r'$%s^\circ$; refracts out of the prism' % sf(i23, 3))], 'C',
   r'在 AC 面：$\sin r=\dfrac{\sin20^\circ}{1.56}$，$r=%s^\circ$。兩條法線與兩個面組成的四邊形中，頂角 $60^\circ$，可得 BC 面的入射角 $=60^\circ-%s^\circ=%s^\circ$。光由玻璃射向空氣且 $%s^\circ>39.9^\circ$，發生全內反射。A 把 $r$ 當作 BC 面的入射角；B 忽略了在 AC 面的折射（$60^\circ-20^\circ$）；D 忽略了與臨界角比較。' % (sf(r23, 3), sf(r23, 3), sf(i23, 3), sf(i23, 3)),
   r'At AC: $\sin r=\dfrac{\sin20^\circ}{1.56}$, $r=%s^\circ$. From the geometry of the prism (apex angle $60^\circ$), the angle of incidence at BC $=60^\circ-%s^\circ=%s^\circ$. Light goes from glass to air and $%s^\circ>39.9^\circ$, so TIR occurs. A takes $r$ as the angle at BC; B ignores the refraction at AC ($60^\circ-20^\circ$); D ignores the comparison with the critical angle.' % (sf(r23, 3), sf(r23, 3), sf(i23, 3), sf(i23, 3)),
   fig_zh=f23z, fig_en=f23e)

# t24 中：i = C 圖中求 θ
def _f24(L):
    ex = arc(0, 0, 312.2, 360, 1.25, r'$\theta$', lr=1.55)
    return bnd(L, 'air', 'perspex', 42.2, 'crit', ilab=r'$42.2^\circ$', extra=ex)
mc(2, r'一條光線在亞克力中射到亞克力–空氣界面上的 O 點，入射角等於臨界角 $42.2^\circ$，如下圖所示。圖中 $\theta$ 是反射光線與界面之間的夾角。$\theta$ 是多少？',
   r'A ray of light in acrylic strikes the acrylic–air boundary at point O. The angle of incidence equals the critical angle $42.2^\circ$, as shown below. In the figure, $\theta$ is the angle between the reflected ray and the boundary. What is $\theta$?',
   r'$%s^\circ$' % sf(90 - 42.2, 3), [r'$42.2^\circ$', r'$%s^\circ$' % sf(2 * 42.2, 3), r'$90^\circ$'], 'B',
   r'反射角 = 入射角 = $42.2^\circ$（反射光線與法線的夾角），所以反射光線與界面的夾角 $\theta=90^\circ-42.2^\circ=%s^\circ$。A 是反射角；C 是入射光線與反射光線的夾角；D 是折射角。' % sf(90 - 42.2, 3),
   r'Angle of reflection = angle of incidence = $42.2^\circ$ (measured from the normal), so the angle between the reflected ray and the boundary is $\theta=90^\circ-42.2^\circ=%s^\circ$. A is the angle of reflection; C is the angle between the incident and reflected rays; D is the angle of refraction.' % sf(90 - 42.2, 3),
   fig_zh=_f24('zh'), fig_en=_f24('en'))

# t25 難：玻璃上有一層油
r25 = asind(1.56 * sind(50) / 1.47); x25 = 1.56 * sind(50)
assert r25 < 90 and x25 > 1
def _f25(L):
    li = 0 if L == 'zh' else 1
    W = 3.0; h = 0.9
    b = r'\fill[gray!22] (%.2f,-2.0) rectangle (%.2f,0); \fill[gray!9] (%.2f,0) rectangle (%.2f,%.2f);' % (-W, W, -W, W, h)
    b += r'\draw[thick] (%.2f,0) -- (%.2f,0) (%.2f,%.2f) -- (%.2f,%.2f);' % (-W, W, -W, h, W, h)
    b += r'\node[anchor=south west] at (%.2f,-1.95) {%s};' % (-W, MED['glass'][li])
    b += r'\node[anchor=west] at (%.2f,%.2f) {%s};' % (-W, h / 2, MED['oil'][li])
    b += r'\node[anchor=south west] at (%.2f,%.2f) {%s};' % (-W, h + 0.3, MED['air'][li])
    b += rayp(P2(0, 0, 220, 2.2), (0, 0))
    b += r'\draw[dashed] (0,-1.5) -- (0,%.2f);' % (h + 1.0)
    b += arc(0, 0, 220, 270, 0.7, r'$50^\circ$', lr=1.05)
    b += r'\fill (0,0) circle (1.4pt);'
    return tz(b)
mc(3, r'一塊玻璃（折射率 1.56）上面有一層油（折射率 1.47），油的上方是空氣。玻璃內一條光線以入射角 $50^\circ$ 射到玻璃–油界面，如下圖所示。下列哪一項最能描述光線之後的光路？',
   r'A layer of oil (refractive index 1.47) lies on top of a glass block (refractive index 1.56), with air above the oil. A ray of light in the glass strikes the glass–oil boundary at an angle of incidence of $50^\circ$, as shown below. Which of the following best describes the subsequent path of the ray?',
   ('折射進入油層，然後在油–空氣界面發生全內反射', 'It refracts into the oil and is then totally internally reflected at the oil–air boundary'),
   [('在玻璃–油界面發生全內反射', 'It is totally internally reflected at the glass–oil boundary'),
    ('折射進入油層，然後折射進入空氣', 'It refracts into the oil and then refracts into the air'),
    ('折射進入油層，然後沿油–空氣界面前進', 'It refracts into the oil and then travels along the oil–air boundary')], 'D',
   r'玻璃–油界面：$\sin C=\dfrac{1.47}{1.56}$，$C=%s^\circ>50^\circ$，所以光折射進入油層：$1.56\sin50^\circ=1.47\sin r$，$r=%s^\circ$。油–空氣界面：入射角 $=%s^\circ$（兩界面平行），$1.47\sin%s^\circ=1.56\sin50^\circ=%s>1$，不可能有折射光線，所以發生全內反射。（油–空氣界面的臨界角 $=%s^\circ$，小於 $%s^\circ$。）' % (sf(crit(1.56, 1.47), 3), sf(r25, 3), sf(r25, 3), sf(r25, 3), sf(x25, 3), sf(crit(1.47), 3), sf(r25, 3)),
   r'Glass–oil boundary: $\sin C=\dfrac{1.47}{1.56}$, $C=%s^\circ>50^\circ$, so the ray refracts into the oil: $1.56\sin50^\circ=1.47\sin r$, $r=%s^\circ$. At the oil–air boundary the angle of incidence is $%s^\circ$ (parallel boundaries), and $1.47\sin%s^\circ=1.56\sin50^\circ=%s>1$, so no refracted ray is possible and TIR occurs. (The critical angle of the oil–air boundary is $%s^\circ$, smaller than $%s^\circ$.)' % (sf(crit(1.56, 1.47), 3), sf(r25, 3), sf(r25, 3), sf(r25, 3), sf(x25, 3), sf(crit(1.47), 3), sf(r25, 3)),
   fig_zh=_f25('zh'), fig_en=_f25('en'))

# t26 易：為何光由空氣射進水不會全內反射
mc(1, r'光由空氣射進水時，為何不會發生全內反射？',
   r'Why does total internal reflection not occur when light travels from air into water?',
   (r'折射角總是小於入射角，永遠不會達到 $90^\circ$', r'The angle of refraction is always smaller than the angle of incidence and can never reach $90^\circ$'),
   [('空氣不能反射光', 'Air cannot reflect light'),
    ('水–空氣界面的臨界角太大', 'The critical angle of the water–air boundary is too large'),
    ('光在空氣中的速率比在水中的小', 'Light travels more slowly in air than in water')], 'A',
   r'光由光疏（空氣）射進光密（水）時偏向法線，折射角小於入射角；即使入射角接近 $90^\circ$，折射角也不會達到 $90^\circ$，所以沒有臨界角，不會全內反射。B 錯：任何界面都會有部分反射；C 臨界角只適用於由水射向空氣；D 事實錯誤，光在空氣中較快。',
   r'From a less dense medium (air) to a denser one (water), light bends towards the normal, so the angle of refraction is smaller than the angle of incidence. Even when the angle of incidence approaches $90^\circ$, the angle of refraction never reaches $90^\circ$; there is no critical angle and TIR cannot occur. B is wrong: partial reflection occurs at any boundary; C: the critical angle applies only to light going from water to air; D is false: light is faster in air.')

# t27 中：發生全內反射時必定正確的陳述
mc(2, r'介質 X 中的一條光線以入射角 $60^\circ$ 射到 X 與介質 Y 的界面，並發生全內反射。下列哪些必定正確？\\(1) X–Y 界面的臨界角小於 $60^\circ$。\\(2) X 的折射率大於 Y 的折射率。\\(3) 若入射角減至 $50^\circ$，光會折射進入 Y。',
   r'A ray of light in medium X strikes the boundary between X and medium Y at an angle of incidence of $60^\circ$ and is totally internally reflected. Which of the following must be correct?\\(1) The critical angle of the X–Y boundary is smaller than $60^\circ$.\\(2) The refractive index of X is greater than that of Y.\\(3) If the angle of incidence is reduced to $50^\circ$, light will refract into Y.',
   st('12'), [st('1'), st('2'), st('123')], 'C',
   r'發生全內反射，兩個條件必定都符合：光由光密射向光疏（$n_X>n_Y$），而 $60^\circ>C$。(3) 不一定：若臨界角小於 $50^\circ$（例如 $40^\circ$），入射角為 $50^\circ$ 時仍會全內反射。',
   r'Since TIR occurs, both conditions must be met: light goes from denser to less dense ($n_X>n_Y$) and $60^\circ>C$. (3) is not necessarily true: if the critical angle is below $50^\circ$ (e.g. $40^\circ$), the ray is still totally reflected at $50^\circ$.')

# t28 中：折射光線亮度對 i 的線圖
def _g28(L):
    li = 0 if L == 'zh' else 1
    X = lambda a: a / 60 * 3.0
    out = []
    curves = []
    # A：漸暗至 C 為零
    ptsA = [(X(a), 1.4 * (1 - (a / 42) ** 3)) for a in [k * 1.0 for k in range(0, 43)]] + [(X(42), 0), (X(60), 0)]
    ptsB = [(X(0), 1.3), (X(42), 1.3), (X(42), 0), (X(60), 0)]
    ptsC = [(X(a), 0.15 + 1.25 * (a / 42) ** 2) for a in range(0, 43)] + [(X(60), 1.4)]
    ptsD = [(X(0), 1.4), (X(60), 0)]
    for pl in (ptsA, ptsB, ptsC, ptsD):
        b = r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (3.4,0) node[right,font=\footnotesize] {$i$};'
        b += r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (0,1.8) node[right,font=\footnotesize] {%s};' % ('折射光線的亮度' if li == 0 else 'brightness of refracted ray')
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,font=\footnotesize] {$42^\circ$};' % (X(42), X(42))
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,font=\footnotesize] {$60^\circ$};' % (X(60), X(60))
        b += r'\node[below left,font=\footnotesize,inner sep=1pt] at (0,0) {0};'
        b += r'\draw[thick] ' + ' -- '.join('(%.3f,%.3f)' % p for p in pl) + ';'
        out.append(b)
    b = ''
    for k, it in enumerate(out):
        x, y = (k % 2) * 5.6, -(k // 2) * 3.0
        b += r'\begin{scope}[shift={(%.2f,%.2f)}]%s\node[font=\bfseries] at (-0.6,1.8) {%s};\end{scope}' % (x, y, it, 'ABCD'[k])
    return tz(b)
mc(2, r'一名學生把光線沿半徑射向半圓形亞克力塊的圓心，並把入射角 $i$ 由 $0^\circ$ 逐漸增大至 $60^\circ$。亞克力–空氣界面的臨界角為 $42^\circ$。下列哪一幅線圖最能顯示射進空氣的折射光線的亮度怎樣隨 $i$ 改變？',
   r'A student directs a ray of light along a radius towards the centre of a semicircular acrylic block and gradually increases the angle of incidence $i$ from $0^\circ$ to $60^\circ$. The critical angle of the acrylic–air boundary is $42^\circ$. Which graph best shows how the brightness of the refracted ray in air varies with $i$?',
   'A', ['B', 'C', 'D'], 'A',
   r'$i$ 增大時，反射的光增多，折射光線逐漸變暗，接近臨界角時變暗得最快；$i\geq42^\circ$ 時沒有光射進空氣（$i=C$ 時折射光線沿界面，強度極弱；$i>C$ 時全內反射），亮度為零。B 誤以為亮度在 $i<C$ 時不變；C 方向相反；D 在 $42^\circ$ 至 $60^\circ$ 之間仍有折射光線。',
   r'As $i$ increases, more light is reflected, so the refracted ray becomes dimmer, fading fastest near the critical angle. For $i\geq42^\circ$ no light enters the air (at $i=C$ the grazing refracted ray is extremely weak; for $i>C$ there is TIR), so the brightness is zero. B wrongly keeps the brightness constant for $i<C$; C has the opposite trend; D still has a refracted ray between $42^\circ$ and $60^\circ$.',
   fig_zh=_g28('zh'), fig_en=_g28('en'), optfig=True)

# t29 易：立方氧化鋯
mc(1, r'一顆立方氧化鋯寶石內的一條光線以入射角 $35^\circ$ 射到寶石–空氣界面。該界面的臨界角為 $27.6^\circ$。光線在界面會有甚麼情況？',
   r'A ray of light inside a cubic zirconia gemstone strikes the gemstone–air boundary at an angle of incidence of $35^\circ$. The critical angle of this boundary is $27.6^\circ$. What happens to the ray at the boundary?',
   ('發生全內反射', 'It is totally internally reflected'),
   [('折射進入空氣並偏離法線', 'It refracts into the air and bends away from the normal'),
    ('折射光線沿界面前進', 'The refracted ray travels along the boundary'),
    ('部分折射進入空氣，部分反射', 'Part of it refracts into the air and part is reflected')], 'B',
   r'光由光密的寶石射向光疏的空氣，而且入射角 $35^\circ$ 大於臨界角 $27.6^\circ$，兩個條件都符合，所以發生全內反射。A、D 是 $i<C$ 的情況；C 是 $i=C$ 的情況。',
   r'Light travels from the denser gemstone towards the less dense air, and the angle of incidence $35^\circ$ is greater than the critical angle $27.6^\circ$. Both conditions are met, so TIR occurs. A and D happen when $i<C$; C happens when $i=C$.')

# t30 中：學生畫 i = C 的光路
mc(2, r'一名學生畫出玻璃內一條光線以臨界角射到玻璃–空氣界面上 O 點後的光路，如下圖所示。他的圖有甚麼錯誤？',
   r'A student draws the path of a ray of light in glass that strikes the glass–air boundary at point O at the critical angle, as shown below. What is wrong with the drawing?',
   ('漏畫了反射光線', 'The reflected ray is missing'),
   [('折射光線應垂直於界面', 'The refracted ray should be perpendicular to the boundary'),
    ('應該發生全內反射，不應有折射光線', 'TIR should occur, so there should be no refracted ray'),
    ('圖中沒有錯誤', 'There is nothing wrong with the drawing')], 'C',
   r'$i=C$ 時，折射角為 $90^\circ$，折射光線沿界面前進，這部分畫得正確；但此時仍有部分光被反射，反射角等於臨界角，所以要畫出反射光線。A 混淆了「折射角 $90^\circ$」與「垂直於界面」；B 是 $i>C$ 時的情況。',
   r'When $i=C$, the angle of refraction is $90^\circ$ and the refracted ray travels along the boundary, which is drawn correctly. However, part of the light is still reflected (angle of reflection = critical angle), so a reflected ray must be drawn. A confuses "angle of refraction $90^\circ$" with "perpendicular to the boundary"; B is the case $i>C$.',
   **figs(bnd, 'air', 'glass', 40, 'crit', ilab='$C$', show_refl=False))

# t31 中：把水換成光密液體
mc(2, r'一條光線在水中以臨界角射到水面的 X 點，折射光線沿水面前進。若把水換成折射率較大的透明液體，而光線仍以相同的入射角射到液面，會有甚麼情況？',
   r'A ray of light in water strikes the water surface at point X at the critical angle, and the refracted ray travels along the surface. If the water is replaced by a transparent liquid of larger refractive index and the ray strikes the liquid surface at the same angle of incidence, what will happen?',
   ('發生全內反射', 'Total internal reflection occurs'),
   [('折射光線仍沿液面前進', 'The refracted ray still travels along the surface'),
    ('光折射進入空氣並偏離法線', 'The light refracts into the air, bending away from the normal'),
    ('光折射進入空氣並偏向法線', 'The light refracts into the air, bending towards the normal')], 'D',
   r'$\sin C=\dfrac{1}{n}$：$n$ 增大，臨界角減小。原來的入射角等於水的臨界角，因此大於液體的臨界角，所以發生全內反射。A 誤以為臨界角不變；B 是臨界角增大時的結果；C 弄錯了偏折方向。',
   r'$\sin C=\dfrac{1}{n}$: a larger $n$ gives a smaller critical angle. The angle of incidence, equal to the critical angle of water, is now greater than the critical angle of the liquid, so TIR occurs. A assumes the critical angle is unchanged; B would happen if the critical angle increased; C has the wrong bending direction.')

# t32 中：光纖中入射角小於臨界角
mc(2, r'一條光線在光纖的纖芯內以入射角 $78^\circ$ 射到纖芯–包層界面，如下圖所示。纖芯–包層界面的臨界角為 $80^\circ$。光線在界面會有甚麼情況？',
   r'A ray of light in the core of an optical fibre strikes the core–cladding boundary at an angle of incidence of $78^\circ$, as shown below. The critical angle of the core–cladding boundary is $80^\circ$. What happens to the ray at the boundary?',
   ('部分光折射進入包層，部分光反射', 'Part of the light refracts into the cladding and part is reflected'),
   [('發生全內反射', 'It is totally internally reflected'),
    ('折射光線沿界面前進', 'The refracted ray travels along the boundary'),
    ('光沿原路反射回去', 'The light is reflected back along its original path')], 'B',
   r'光由光密的纖芯射向光疏的包層，但 $78^\circ<80^\circ$，入射角未大於臨界角，所以不會全內反射：部分光折射進入包層（光會流失），部分光反射。A 忽略了入射角須大於臨界角；C 需 $i=C$；D 只在入射角為 $0^\circ$ 時才會沿原路反射。',
   r'Light goes from the denser core towards the less dense cladding, but $78^\circ<80^\circ$, so the angle of incidence does not exceed the critical angle and TIR does not occur: part of the light refracts into the cladding (light is lost) and part is reflected. A ignores the requirement $i>C$; C needs $i=C$; D would only happen at an angle of incidence of $0^\circ$.',
   **figs(fibre, 78, 0, r'$78^\circ$', Lx=6.0))

# t33 難：長方玻璃塊，由側面射入後射到頂面
def _block(L, iin, n=1.56, stop=2, Wd=4.2, Ht=2.0, y0=0.55):
    poly = [(0, 0), (Wd, 0), (Wd, Ht), (0, Ht)]
    d = dirn(iin)
    q0 = (0, y0)
    p0 = _sub(q0, _mul(d, 1.5))
    pts, ev = trace(poly, p0, d, n)
    nrm = [((0, y0), (1, 0), 0.8)]
    if stop >= 2:
        nrm.append((ev[1][1], (0, 1), 0.8))
    b = arc(0, y0, 180, 180 + iin, 0.6, r'$%s^\circ$' % ag(iin), lr=0.92)
    f = polyfig(L, poly, pts=pts, normals=nrm, stop=stop, matpos=(Wd - 0.6, 0.35), extra=b)
    return f, ev
f33z, ev33 = _block('zh', 60); f33e, _ = _block('en', 60)
r33 = ev33[0][4]; i33 = ev33[1][2]
assert ev33[1][3] == 'tir' and abs(i33 - (90 - r33)) < 1e-6
mc(3, r'一條光線在空氣中以入射角 $60^\circ$ 射到長方玻璃塊的左側面，折射後射到頂面，如下圖所示。玻璃的折射率為 1.56，玻璃–空氣界面的臨界角為 $39.9^\circ$。光線在頂面的入射角是多少？光線在頂面會有甚麼情況？',
   r'A ray of light in air strikes the left face of a rectangular glass block at an angle of incidence of $60^\circ$. It refracts and then strikes the top face, as shown below. The refractive index of the glass is 1.56 and the critical angle of the glass–air boundary is $39.9^\circ$. What is the angle of incidence at the top face, and what happens to the ray there?',
   (r'$%s^\circ$；發生全內反射' % sf(i33, 3), r'$%s^\circ$; total internal reflection' % sf(i33, 3)),
   [(r'$%s^\circ$；折射進入空氣' % sf(r33, 3), r'$%s^\circ$; refracts into the air' % sf(r33, 3)),
    (r'$60^\circ$；發生全內反射', r'$60^\circ$; total internal reflection'),
    (r'$%s^\circ$；折射進入空氣' % sf(i33, 3), r'$%s^\circ$; refracts into the air' % sf(i33, 3))], 'B',
   r'左側面：$\sin r=\dfrac{\sin60^\circ}{1.56}$，$r=%s^\circ$。左側面與頂面互相垂直，兩條法線也互相垂直，所以頂面的入射角 $=90^\circ-%s^\circ=%s^\circ>39.9^\circ$，光由玻璃射向空氣，發生全內反射。A 把 $r$ 當作頂面的入射角；C 忽略了在左側面的折射；D 忽略了與臨界角比較。' % (sf(r33, 3), sf(r33, 3), sf(i33, 3)),
   r'At the left face: $\sin r=\dfrac{\sin60^\circ}{1.56}$, $r=%s^\circ$. The left and top faces are perpendicular, so are their normals; the angle of incidence at the top face $=90^\circ-%s^\circ=%s^\circ>39.9^\circ$, and light goes from glass to air, so TIR occurs. A takes $r$ as the angle at the top face; C ignores the refraction at the left face; D ignores the comparison with the critical angle.' % (sf(r33, 3), sf(r33, 3), sf(i33, 3)),
   fig_zh=f33z, fig_en=f33e)

# =====================================================================
# 臨界角（crit）— MC
# =====================================================================
T = 'crit'

# c1 易：由 n 求 C
n1 = 1.58; C1 = crit(n1)
mc(1, r'聚碳酸酯的折射率為 1.58。聚碳酸酯–空氣界面的臨界角是多少？',
   r'The refractive index of polycarbonate is 1.58. What is the critical angle of the polycarbonate–air boundary?',
   dg(C1), [dg(D_(math.acos(1 / n1))), dg(D_(math.atan(1 / n1))), dg(90 / n1)], 'D',
   r'$\sin C=\dfrac{1}{n}=\dfrac{1}{1.58}$，$C=%s^\circ$。A 用了 $\cos C=\dfrac{1}{n}$；B 用了 $\tan C=\dfrac{1}{n}$；C 誤以為 $C=\dfrac{90^\circ}{n}$。' % sf(C1, 3),
   r'$\sin C=\dfrac{1}{n}=\dfrac{1}{1.58}$, $C=%s^\circ$. A uses $\cos C=\dfrac{1}{n}$; B uses $\tan C=\dfrac{1}{n}$; C wrongly takes $C=\dfrac{90^\circ}{n}$.' % sf(C1, 3))

# c2 易：由 C 求 n
C2_ = 37.0; n2 = 1 / sind(C2_)
mc(1, r'某透明塑膠與空氣界面的臨界角為 $37.0^\circ$。該塑膠的折射率是多少？',
   r'The critical angle of the boundary between a transparent plastic and air is $37.0^\circ$. What is the refractive index of the plastic?',
   sf(n2, 3), [sf(1 / cosd(C2_), 3), sf(1 / tand(C2_), 3), sf(sind(C2_), 3)], 'A',
   r'$n=\dfrac{1}{\sin C}=\dfrac{1}{\sin37.0^\circ}=%s$。B 用了 $\cos$；C 用了 $\tan$；D 是 $\sin C$ 本身（折射率不會小於 1）。' % sf(n2, 3),
   r'$n=\dfrac{1}{\sin C}=\dfrac{1}{\sin37.0^\circ}=%s$. B uses $\cos$; C uses $\tan$; D is $\sin C$ itself (a refractive index cannot be less than 1).' % sf(n2, 3))

# c3 中：由光速比較臨界角
mc(2, r'光在透明物料 X 中的速率為 $2.00\times10^8$ m s$^{-1}$，在透明物料 Y 中的速率為 $2.25\times10^8$ m s$^{-1}$。哪一種物料與空氣界面的臨界角較小？為甚麼？',
   r'The speed of light in transparent material X is $2.00\times10^8$ m s$^{-1}$ and that in transparent material Y is $2.25\times10^8$ m s$^{-1}$. Which material has the smaller critical angle with air, and why?',
   ('X，因為光在 X 中較慢，X 的折射率較大', 'X, because light is slower in X, so X has a larger refractive index'),
   [('Y，因為光在 Y 中較快', 'Y, because light is faster in Y'),
    ('X，因為光在 X 中較快', 'X, because light is faster in X'),
    ('兩者相同，因為光在兩者中都比在空氣中慢', 'They are the same, because light is slower in both than in air')], 'C',
   r'$n=\dfrac{c}{v}$：光速愈小，折射率愈大；$\sin C=\dfrac{1}{n}=\dfrac{v}{c}$，所以光速愈小，臨界角愈小。$n_X=1.50$，$C_X=41.8^\circ$；$n_Y=1.33$，$C_Y=48.6^\circ$。B 的理由與數據不符；D 忽略了折射率的分別。',
   r'$n=\dfrac{c}{v}$: the slower the light, the larger the refractive index; $\sin C=\dfrac{1}{n}=\dfrac{v}{c}$, so a smaller speed gives a smaller critical angle. $n_X=1.50$, $C_X=41.8^\circ$; $n_Y=1.33$, $C_Y=48.6^\circ$. B gives a reason contradicting the data; D ignores the different refractive indices.')
assert sf(crit(3 / 2.0), 3) == '41.8' and sf(crit(3 / 2.25), 3) == '48.6'

# c4 中：玻璃–水界面
C4 = crit(1.62, 1.33)
mc(2, r'某種玻璃的折射率為 1.62，水的折射率為 1.33。玻璃–水界面的臨界角是多少？',
   r'The refractive index of a type of glass is 1.62 and that of water is 1.33. What is the critical angle of the glass–water boundary?',
   dg(C4), [dg(crit(1.62)), dg(crit(1.33)), dg(asind(1.62 - 1.33))], 'B',
   r'在臨界角時，$1.62\sin C=1.33\sin90^\circ$，$\sin C=\dfrac{1.33}{1.62}$，$C=%s^\circ$。A 是玻璃–空氣界面的臨界角；C 是水–空氣界面的臨界角；D 誤用了兩個折射率之差。' % sf(C4, 3),
   r'At the critical angle, $1.62\sin C=1.33\sin90^\circ$, so $\sin C=\dfrac{1.33}{1.62}$ and $C=%s^\circ$. A is the critical angle of glass–air; C is that of water–air; D wrongly uses the difference of the two refractive indices.' % sf(C4, 3))

# c5 中：由光速求臨界角
v5 = 1.85e8; n5 = 3e8 / v5; C5 = crit(n5)
mc(2, r'光在某寶石中的速率為 $1.85\times10^8$ m s$^{-1}$。寶石–空氣界面的臨界角是多少？（光在空氣中的速率 $=3.00\times10^8$ m s$^{-1}$）',
   r'The speed of light in a gemstone is $1.85\times10^8$ m s$^{-1}$. What is the critical angle of the gemstone–air boundary? (Speed of light in air $=3.00\times10^8$ m s$^{-1}$)',
   dg(C5), [dg(D_(math.acos(1 / n5))), dg(D_(math.atan(1 / n5))), dg(crit(1.85))], 'D',
   r'$n=\dfrac{c}{v}=\dfrac{3.00\times10^8}{1.85\times10^8}=%s$；$\sin C=\dfrac{1}{n}$，$C=%s^\circ$。A 用了 $\cos$；B 用了 $\tan$；C 誤把 1.85 當作折射率。' % (sf(n5, 3), sf(C5, 3)),
   r'$n=\dfrac{c}{v}=\dfrac{3.00\times10^8}{1.85\times10^8}=%s$; $\sin C=\dfrac{1}{n}$, $C=%s^\circ$. A uses $\cos$; B uses $\tan$; C wrongly takes 1.85 as the refractive index.' % (sf(n5, 3), sf(C5, 3)))

# c6 中：由一組折射數據求 C
C6 = asind(sind(25) / sind(40))
mc(2, r'一條光線由介質 X 射進空氣，入射角為 $25^\circ$ 時，折射角為 $40^\circ$。X–空氣界面的臨界角是多少？',
   r'A ray of light travels from medium X into air. When the angle of incidence is $25^\circ$, the angle of refraction is $40^\circ$. What is the critical angle of the X–air boundary?',
   dg(C6), [dg(90 - C6), dg(asind(25 / 40)), dg(25 / 40 * 90)], 'A',
   r'$n_X\sin25^\circ=\sin40^\circ$，$n_X=\dfrac{\sin40^\circ}{\sin25^\circ}$。$\sin C=\dfrac{1}{n_X}=\dfrac{\sin25^\circ}{\sin40^\circ}$，$C=%s^\circ$。B 是 $90^\circ-C$；C 用了角度之比而非正弦之比；D 誤以為折射角與入射角成正比。' % sf(C6, 3),
   r'$n_X\sin25^\circ=\sin40^\circ$, so $n_X=\dfrac{\sin40^\circ}{\sin25^\circ}$. $\sin C=\dfrac{1}{n_X}=\dfrac{\sin25^\circ}{\sin40^\circ}$, $C=%s^\circ$. B is $90^\circ-C$; C uses the ratio of angles instead of sines; D assumes the angle of refraction is proportional to the angle of incidence.' % sf(C6, 3))

# c7 難：45° 稜鏡選材料
def _p45(L, n=1.49, stop=2, a=3.0, y0=None, extra=''):
    A = (0, 0); Bv = (a, 0); Cv = (0, a)
    poly = [A, Bv, Cv]
    y0 = a * 0.42 if y0 is None else y0
    pts, ev = trace(poly, (-1.3, y0), (1, 0), n)
    q = ev[1][1]
    b = r'\draw (0.25,0) -- (0.25,0.25) -- (0,0.25);'
    b += arc(Bv[0], Bv[1], 135, 180, 0.75, r'$45^\circ$', lr=1.1)
    f = polyfig(L, poly, pts=pts, normals=[(q, onormal(Bv, Cv), 0.85)], stop=stop, extra=b + extra)
    return f, ev
f7z, ev7 = _p45('zh'); f7e, _ = _p45('en')
assert ev7[1][3] == 'tir' and abs(ev7[1][2] - 45) < 1e-6
ns7 = [1.33, 1.38, 1.49, 1.40]
Cs7 = [crit(x) for x in ns7]
assert [c < 45 for c in Cs7] == [False, False, True, False]
mc(3, r'一個直角等腰稜鏡要令垂直射入的光線在斜面發生全內反射，如下圖所示。稜鏡應用以下哪一種折射率的透明物料製造？',
   r'A right-angled isosceles prism is to make a ray entering normally undergo total internal reflection at the hypotenuse face, as shown below. A transparent material of which of the following refractive indices should the prism be made of?',
   '1.49', ['1.33', '1.38', '1.40'], 'C',
   r'光線在斜面的入射角為 $45^\circ$。要全內反射，須 $C<45^\circ$，即 $n>\dfrac{1}{\sin45^\circ}=1.41$。各物料的臨界角：1.33 → $%s^\circ$；1.38 → $%s^\circ$；1.40 → $%s^\circ$；1.49 → $%s^\circ$。只有 1.49 的臨界角小於 $45^\circ$。' % (sf(Cs7[0], 3), sf(Cs7[1], 3), sf(Cs7[3], 3), sf(Cs7[2], 3)),
   r'The angle of incidence at the hypotenuse is $45^\circ$. TIR requires $C<45^\circ$, i.e. $n>\dfrac{1}{\sin45^\circ}=1.41$. Critical angles: 1.33 → $%s^\circ$; 1.38 → $%s^\circ$; 1.40 → $%s^\circ$; 1.49 → $%s^\circ$. Only 1.49 gives a critical angle below $45^\circ$.' % (sf(Cs7[0], 3), sf(Cs7[1], 3), sf(Cs7[3], 3), sf(Cs7[2], 3)),
   fig_zh=_p45('zh', stop=2)[0], fig_en=_p45('en', stop=2)[0])

# c8 難：由兩個臨界角求 X–Y 界面臨界角
C8 = asind(sind(40) / sind(50))
mc(3, r'介質 X 和介質 Y 與空氣界面的臨界角分別為 $40^\circ$ 和 $50^\circ$。X–Y 界面的臨界角是多少？',
   r'The critical angles of the boundaries of medium X and medium Y with air are $40^\circ$ and $50^\circ$ respectively. What is the critical angle of the X–Y boundary?',
   dg(C8), [r'$10^\circ$', r'$50^\circ$', dg(40 / 50 * 90)], 'D',
   r'$n_X=\dfrac{1}{\sin40^\circ}$，$n_Y=\dfrac{1}{\sin50^\circ}$，$n_X>n_Y$。X–Y 界面：$\sin C=\dfrac{n_Y}{n_X}=\dfrac{\sin40^\circ}{\sin50^\circ}$，$C=%s^\circ$。A 把兩個角相減；B 只用了 Y 的臨界角；C 用了角度之比 $\dfrac{40}{50}\times90^\circ$。' % sf(C8, 3),
   r'$n_X=\dfrac{1}{\sin40^\circ}$, $n_Y=\dfrac{1}{\sin50^\circ}$, so $n_X>n_Y$. For the X–Y boundary: $\sin C=\dfrac{n_Y}{n_X}=\dfrac{\sin40^\circ}{\sin50^\circ}$, $C=%s^\circ$. A subtracts the angles; B uses only the critical angle of Y; C uses a ratio of angles, $\dfrac{40}{50}\times90^\circ$.' % sf(C8, 3))

# c9 中：由空氣射入的數據求 C
C9 = asind(sind(29.5) / sind(50))
mc(2, r'一條光線在空氣中以入射角 $50^\circ$ 射到某透明物料的表面，折射角為 $29.5^\circ$。該物料與空氣界面的臨界角是多少？',
   r'A ray of light in air strikes the surface of a transparent material at an angle of incidence of $50^\circ$. The angle of refraction is $29.5^\circ$. What is the critical angle of the material–air boundary?',
   dg(C9), [r'$29.5^\circ$', dg(90 - C9), dg(90 - 29.5)], 'B',
   r'$n=\dfrac{\sin50^\circ}{\sin29.5^\circ}=%s$；$\sin C=\dfrac{1}{n}=\dfrac{\sin29.5^\circ}{\sin50^\circ}$，$C=%s^\circ$。A 誤把折射角當作臨界角；C 是 $90^\circ-C$；D 是折射光線與界面的夾角（$90^\circ-29.5^\circ$）。' % (sf(sind(50) / sind(29.5), 3), sf(C9, 3)),
   r'$n=\dfrac{\sin50^\circ}{\sin29.5^\circ}=%s$; $\sin C=\dfrac{1}{n}=\dfrac{\sin29.5^\circ}{\sin50^\circ}$, $C=%s^\circ$. A takes the angle of refraction as the critical angle; C is $90^\circ-C$; D is the angle between the refracted ray and the surface ($90^\circ-29.5^\circ$).' % (sf(sind(50) / sind(29.5), 3), sf(C9, 3)))

# c10 易：圖中哪個角是臨界角
def _f10(L):
    ex = arc(0, 0, 180, 270 - 41, 1.45, r'$b$', lr=1.75)
    ex += arc(0, 0, 0, 90, 0.55, r'$c$', lr=0.82)
    return semi(L, 41, 'crit', ilab='$a$', extra=ex)
mc(1, r'一條光線沿半徑射向半圓形玻璃塊的圓心 O，折射光線剛好沿平面射出，如下圖所示。圖中哪一個角是玻璃–空氣界面的臨界角？',
   r'A ray of light is directed along a radius towards the centre O of a semicircular glass block, and the refracted ray just emerges along the flat surface, as shown below. Which angle in the figure is the critical angle of the glass–air boundary?',
   '$a$', ['$b$', '$c$', '$b-a$'], 'A',
   r'臨界角是在光密介質中的入射角（入射光線與法線的夾角），此時折射角為 $90^\circ$。$a$ 是入射光線與法線的夾角，所以 $a$ 是臨界角。$b$ 是入射光線與界面的夾角；$c$ 是折射角（$90^\circ$）。',
   r'The critical angle is the angle of incidence in the denser medium (between the incident ray and the normal) for which the angle of refraction is $90^\circ$. $a$ is the angle between the incident ray and the normal, so $a$ is the critical angle. $b$ is between the incident ray and the surface; $c$ is the angle of refraction ($90^\circ$).',
   fig_zh=_f10('zh'), fig_en=_f10('en'))

# c11 中：入射光線與平面的夾角
C11 = 90 - 48.5; n11 = 1 / sind(C11)
mc(2, r'一名學生把光線沿半徑射向半圓形塑膠塊的圓心。當入射光線與塑膠塊平面之間的夾角為 $48.5^\circ$ 時，折射光線剛好沿平面射出。塑膠的折射率是多少？',
   r'A student directs a ray of light along a radius towards the centre of a semicircular plastic block. When the angle between the incident ray and the flat surface of the block is $48.5^\circ$, the refracted ray just emerges along the flat surface. What is the refractive index of the plastic?',
   sf(n11, 3), [sf(1 / sind(48.5), 3), sf(1 / tand(C11), 3), sf(sind(C11), 3)], 'C',
   r'臨界角由法線量起：$C=90^\circ-48.5^\circ=41.5^\circ$；$n=\dfrac{1}{\sin41.5^\circ}=%s$。A 把與平面的夾角當作臨界角；B 用了 $\tan$；D 是 $\sin C$。' % sf(n11, 3),
   r'The critical angle is measured from the normal: $C=90^\circ-48.5^\circ=41.5^\circ$; $n=\dfrac{1}{\sin41.5^\circ}=%s$. A uses the angle with the surface as the critical angle; B uses $\tan$; D is $\sin C$.' % sf(n11, 3))

# c12 難：光纖中光線與軸的最大夾角
C12 = crit(1.58, 1.46)
mc(3, r'一條光纖的纖芯折射率為 1.58，包層折射率為 1.46。纖芯內的光線要在纖芯–包層界面發生全內反射，光線與光纖軸之間的夾角最大可以是多少？',
   r'The core of an optical fibre has a refractive index of 1.58 and the cladding has a refractive index of 1.46. For a ray in the core to undergo total internal reflection at the core–cladding boundary, what is the maximum angle between the ray and the axis of the fibre?',
   dg(90 - C12), [dg(C12), dg(90 - crit(1.58)), dg(crit(1.58))], 'B',
   r'$\sin C=\dfrac{1.46}{1.58}$，$C=%s^\circ$。入射角（與界面法線的夾角）須大於 $C$；光線與軸（與界面平行）的夾角 $=90^\circ-$ 入射角，所以最大為 $90^\circ-%s^\circ=%s^\circ$。A 是臨界角本身；C、D 誤用了纖芯–空氣界面的臨界角。' % (sf(C12, 3), sf(C12, 3), sf(90 - C12, 3)),
   r'$\sin C=\dfrac{1.46}{1.58}$, $C=%s^\circ$. The angle of incidence (from the normal to the boundary) must exceed $C$. The angle with the axis (parallel to the boundary) is $90^\circ-$ angle of incidence, so its maximum is $90^\circ-%s^\circ=%s^\circ$. A is the critical angle itself; C and D wrongly use the core–air critical angle.' % (sf(C12, 3), sf(C12, 3), sf(90 - C12, 3)))

# c13 中：光速比例
nB = 2.00 / 1.25; C13 = crit(nB)
mc(2, r'物料 A 的折射率為 2.00，其與空氣界面的臨界角為 $30.0^\circ$。光在物料 B 中的速率是在 A 中的 1.25 倍。物料 B 與空氣界面的臨界角是多少？',
   r'Material A has a refractive index of 2.00 and its critical angle with air is $30.0^\circ$. The speed of light in material B is 1.25 times that in A. What is the critical angle of the boundary between material B and air?',
   dg(C13), [dg(30 * 1.25), dg(asind(0.5 / 1.25)), dg(30 / 1.25)], 'D',
   r'$n\propto\dfrac{1}{v}$，$n_B=\dfrac{2.00}{1.25}=%s$；$\sin C=\dfrac{1}{1.60}$，$C=%s^\circ$。（亦可用 $\sin C=\dfrac{v}{c}$：$\sin C_B=1.25\sin30^\circ=0.625$。）A 把角度乘 1.25；B 把 $\sin C$ 除以 1.25；C 把角度除以 1.25。' % (sf(nB, 3), sf(C13, 3)),
   r'$n\propto\dfrac{1}{v}$, so $n_B=\dfrac{2.00}{1.25}=%s$; $\sin C=\dfrac{1}{1.60}$, $C=%s^\circ$. (Or $\sin C=\dfrac{v}{c}$: $\sin C_B=1.25\sin30^\circ=0.625$.) A multiplies the angle by 1.25; B divides $\sin C$ by 1.25; C divides the angle by 1.25.' % (sf(nB, 3), sf(C13, 3)))

# c14 易：臨界角的陳述
mc(1, r'下列有關臨界角的陳述，哪些正確？\\(1) 臨界角的大小取決於界面兩邊的介質。\\(2) 與空氣接觸的介質，折射率愈大，臨界角愈小。\\(3) 光以臨界角射到界面時，折射光線沿界面前進。',
   r'Which of the following statements about the critical angle are correct?\\(1) The critical angle depends on the media on both sides of the boundary.\\(2) For a medium in contact with air, the larger its refractive index, the smaller its critical angle.\\(3) When light strikes a boundary at the critical angle, the refracted ray travels along the boundary.',
   st('123'), [st('12'), st('13'), st('23')], 'A',
   r'(1) $\sin C=\dfrac{n_2}{n_1}$，取決於兩邊介質的折射率。(2) 對空氣 $\sin C=\dfrac{1}{n}$，$n$ 愈大 $C$ 愈小。(3) 臨界角的定義：折射角為 $90^\circ$，折射光線沿界面前進。三項都正確。',
   r'(1) $\sin C=\dfrac{n_2}{n_1}$ depends on the refractive indices of both media. (2) With air, $\sin C=\dfrac{1}{n}$: larger $n$, smaller $C$. (3) By definition the angle of refraction is $90^\circ$ and the refracted ray travels along the boundary. All three are correct.')

# c15 難：液面上光圈的直徑
n15, h15 = 1.36, 0.25
C15 = crit(n15); d15 = 2 * h15 * tand(C15)
mc(3, r'一個細小光源放在一缸乙醇（折射率 1.36）的底部，乙醇深 0.25 m。從上方看，只有液面上一個圓形範圍有光射出。這個圓形範圍的直徑是多少？',
   r'A small light source is placed at the bottom of a tank of ethanol (refractive index 1.36). The ethanol is 0.25 m deep. Viewed from above, light emerges only from a circular region of the liquid surface. What is the diameter of this circular region?',
   sf(d15, 3) + ' m', [sf(d15 / 2, 3) + ' m', sf(2 * h15 * sind(C15), 3) + ' m', sf(2 * h15 * tand(90 - C15), 3) + ' m'], 'A',
   r'$\sin C=\dfrac{1}{1.36}$，$C=%s^\circ$。入射角大於 $C$ 的光線全內反射，所以光只從半徑 $r=h\tan C$ 的圓形範圍射出：$r=0.25\tan%s^\circ=%s$ m，直徑 $=%s$ m。B 是半徑；C 用了 $\sin$；D 用了 $\tan(90^\circ-C)$。' % (sf(C15, 3), sf(C15, 3), sf(d15 / 2, 3), sf(d15, 3)),
   r'$\sin C=\dfrac{1}{1.36}$, $C=%s^\circ$. Rays with angle of incidence greater than $C$ are totally reflected, so light emerges only within radius $r=h\tan C$: $r=0.25\tan%s^\circ=%s$ m, diameter $=%s$ m. B is the radius; C uses $\sin$; D uses $\tan(90^\circ-C)$.' % (sf(C15, 3), sf(C15, 3), sf(d15 / 2, 3), sf(d15, 3)))

# c16 中：先求 C 再判斷
C16b = crit(1.53)
assert C16b < 42
mc(2, r'某塑膠的折射率為 1.53。塑膠內一條光線以入射角 $42^\circ$ 射到塑膠–空氣界面。光線在界面會有甚麼情況？',
   r'A plastic has a refractive index of 1.53. A ray of light in the plastic strikes the plastic–air boundary at an angle of incidence of $42^\circ$. What happens to the ray at the boundary?',
   ('發生全內反射', 'It is totally internally reflected'),
   [('折射進入空氣，折射角為 $%s^\\circ$' % sf(asind(sind(42) / 1.53), 3), 'It refracts into the air with an angle of refraction of $%s^\\circ$' % sf(asind(sind(42) / 1.53), 3)),
    ('折射光線沿界面前進', 'The refracted ray travels along the boundary'),
    ('部分光折射進入空氣，部分光反射', 'Part of the light refracts into the air and part is reflected')], 'C',
   r'$\sin C=\dfrac{1}{1.53}$，$C=%s^\circ$。光由塑膠射向空氣，$42^\circ>C$，發生全內反射。A 用了 $\sin r=\dfrac{\sin42^\circ}{1.53}$（光由空氣射入塑膠的公式）；B 需 $i=C$；D 需 $i<C$。' % sf(C16b, 3),
   r'$\sin C=\dfrac{1}{1.53}$, $C=%s^\circ$. Light goes from plastic to air and $42^\circ>C$, so TIR occurs. A uses $\sin r=\dfrac{\sin42^\circ}{1.53}$ (the formula for light entering the plastic from air); B needs $i=C$; D needs $i<C$.' % sf(C16b, 3))

# c17 易：哪種物料臨界角最小
mc(1, r'水、亞克力、石英和立方氧化鋯的折射率分別為 1.33、1.49、1.46 和 2.16。哪一種物料與空氣界面的臨界角最小？',
   r'The refractive indices of water, acrylic, quartz and cubic zirconia are 1.33, 1.49, 1.46 and 2.16 respectively. Which material has the smallest critical angle with air?',
   ('立方氧化鋯', 'cubic zirconia'), [('水', 'water'), ('亞克力', 'acrylic'), ('石英', 'quartz')], 'D',
   r'$\sin C=\dfrac{1}{n}$：折射率最大的物料，臨界角最小。立方氧化鋯 $n=2.16$，$C=%s^\circ$；水的臨界角最大（$%s^\circ$）。' % (sf(crit(2.16), 3), sf(crit(1.33), 3)),
   r'$\sin C=\dfrac{1}{n}$: the material with the largest refractive index has the smallest critical angle. Cubic zirconia, $n=2.16$, $C=%s^\circ$; water has the largest critical angle ($%s^\circ$).' % (sf(crit(2.16), 3), sf(crit(1.33), 3)))

# =====================================================================
# 全內反射條件（tir）— SQ
# =====================================================================
T = 'tir'

# q1 易
sq(1, r'一條光線在亞克力中以入射角 $55^\circ$ 射到亞克力–空氣界面上的 O 點，如下圖所示。亞克力–空氣界面的臨界角為 $42.2^\circ$。',
   r'A ray of light in acrylic strikes the acrylic–air boundary at point O with an angle of incidence of $55^\circ$, as shown below. The critical angle of the acrylic–air boundary is $42.2^\circ$.',
   [P(2, 3, r'寫出發生全內反射的兩個條件。', r'State the two conditions for total internal reflection to occur.',
      r'光由光密介質（折射率較大）射向光疏介質（折射率較小）(1)；入射角大於臨界角 (1)。',
      r'Light travels from an optically denser medium (larger refractive index) towards a less dense medium (smaller refractive index) (1); the angle of incidence is greater than the critical angle (1).', '1+1'),
    P(2, 3, r'光線在 O 點會否發生全內反射？試加以解釋。', r'Will the ray undergo total internal reflection at O? Explain.',
      r'會 (1)。光由亞克力（光密）射向空氣（光疏），而且入射角 $55^\circ$ 大於臨界角 $42.2^\circ$ (1)。',
      r'Yes (1). Light goes from acrylic (denser) to air (less dense) and the angle of incidence $55^\circ$ is greater than the critical angle $42.2^\circ$ (1).', '1+1'),
    P(1, 1, r'寫出光線在 O 點的反射角。', r'State the angle of reflection at O.',
      r'$55^\circ$（反射角 = 入射角）(1)。', r'$55^\circ$ (angle of reflection = angle of incidence) (1).', '1A')],
   **figs(bnd, 'air', 'perspex', 55, 'none'))

# q2 易：半圓形玻璃塊 i = C
sq(1, r'一條光線沿半徑射向半圓形玻璃塊的圓心 O，在 O 點的入射角為 $40.5^\circ$，如下圖所示。玻璃–空氣界面的臨界角為 $40.5^\circ$。',
   r'A ray of light is directed along a radius towards the centre O of a semicircular glass block. The angle of incidence at O is $40.5^\circ$, as shown below. The critical angle of the glass–air boundary is $40.5^\circ$.',
   [P(1, 1, r'寫出光線在 O 點的折射角。', r'State the angle of refraction at O.',
      r'$90^\circ$ (1)。', r'$90^\circ$ (1).', '1A'),
    P(2, 3, r'描述光線離開 O 點後的光路（包括折射光線及反射光線）。', r'Describe the paths of light after leaving O (including the refracted ray and the reflected ray).',
      r'折射光線沿玻璃塊的平面（界面）前進 (1)；同時有反射光線射回玻璃內，反射角為 $40.5^\circ$ (1)。',
      r'The refracted ray travels along the flat surface (boundary) of the block (1); a reflected ray goes back into the glass with angle of reflection $40.5^\circ$ (1).', '1+1'),
    P(2, 2, r'若把入射角增至 $50^\circ$，光線在 O 點會有甚麼情況？寫出反射角。', r'If the angle of incidence is increased to $50^\circ$, what happens to the ray at O? State the angle of reflection.',
      r'$50^\circ>40.5^\circ$，發生全內反射，沒有折射光線 (1)；反射角 $=50^\circ$ (1)。',
      r'Since $50^\circ>40.5^\circ$, total internal reflection occurs and there is no refracted ray (1); angle of reflection $=50^\circ$ (1).', '1+1')],
   **figs(semi, 40.5, 'none', ilab=r'$40.5^\circ$'))

# q3 中：泳池燈
r3 = asind(1.33 * sind(40))
sq(2, r'泳池底部有一盞細小的燈 S。由 S 發出的兩條光線射到水面的 P 點和 Q 點，入射角分別為 $40^\circ$ 和 $60^\circ$，如下圖所示。水的折射率為 1.33，水–空氣界面的臨界角為 $48.8^\circ$。',
   r'A small lamp S is at the bottom of a swimming pool. Two rays from S strike the water surface at points P and Q with angles of incidence $40^\circ$ and $60^\circ$ respectively, as shown below. The refractive index of water is 1.33 and the critical angle of the water–air boundary is $48.8^\circ$.',
   [P(2, 3, r'求光線在 P 點射進空氣時的折射角。', r'Find the angle of refraction when the ray at P enters the air.',
      r'$1.33\sin40^\circ=\sin r$ (1M)；$r=%s^\circ$ (1A)。' % sf(r3, 3),
      r'$1.33\sin40^\circ=\sin r$ (1M); $r=%s^\circ$ (1A).' % sf(r3, 3), '1M+1A'),
    P(2, 3, r'解釋光線在 Q 點會有甚麼情況。', r'Explain what happens to the ray at Q.',
      r'光由水（光密）射向空氣（光疏），而且 $60^\circ>48.8^\circ$ (1)；所以發生全內反射，沒有光射進空氣，光以反射角 $60^\circ$ 反射回水中 (1)。',
      r'Light goes from water (denser) to air (less dense) and $60^\circ>48.8^\circ$ (1); so total internal reflection occurs: no light enters the air and the light is reflected back into the water at $60^\circ$ (1).', '1+1'),
    P(1, 2, r'在 P 點除了折射光線之外，還有甚麼光線？', r'Apart from the refracted ray, what other ray is there at P?',
      r'一條較弱的反射光線（部分反射），反射角為 $40^\circ$ (1)。',
      r'A weaker reflected ray (partial reflection) with angle of reflection $40^\circ$ (1).', '1A')],
   **figs(tank, 2.0, [(40, 'P', 'none'), (60, 'Q', 'none')], 'water', 6.6, 1.3))

# q4 中：30°-60°-90° 稜鏡（全程）
f4z, ev4 = _prism306('zh'); f4e, _ = _prism306('en')
_, ev4f = _prism306('zh', stop=9)
i4c, r4 = ev4f[2][2], ev4f[2][4]
assert ev4f[2][0] == 0 and abs(i4c - 30) < 1e-6
sq(2, r'一條光線垂直射入玻璃稜鏡 ABC 的 AB 面，然後射到 BC 面，如下圖所示。$\angle A=90^\circ$，$\angle C=30^\circ$。玻璃的折射率為 1.56，玻璃–空氣界面的臨界角為 $39.9^\circ$。',
   r'A ray of light enters face AB of a glass prism ABC normally and then strikes face BC, as shown below. $\angle A=90^\circ$ and $\angle C=30^\circ$. The refractive index of the glass is 1.56 and the critical angle of the glass–air boundary is $39.9^\circ$.',
   [P(1, 2, r'求光線在 BC 面的入射角。', r'Find the angle of incidence at face BC.',
      r'$90^\circ-30^\circ=60^\circ$ (1)。', r'$90^\circ-30^\circ=60^\circ$ (1).', '1A'),
    P(1, 2, r'解釋為何光線在 BC 面發生全內反射。', r'Explain why the ray is totally internally reflected at BC.',
      r'光由玻璃射向空氣，而且入射角 $60^\circ$ 大於臨界角 $39.9^\circ$ (1)。',
      r'Light goes from glass to air and the angle of incidence $60^\circ$ is greater than the critical angle $39.9^\circ$ (1).', '1'),
    P(3, 4, r'光線在 BC 面反射後射到 AC 面。求光線在 AC 面的入射角，並求光線射出稜鏡時的折射角。', r'After reflection at BC, the ray strikes face AC. Find the angle of incidence at AC, and the angle of refraction when the ray leaves the prism.',
      r'反射後光線與 BC 成 $30^\circ$，向下與 AC 成 $60^\circ$，所以在 AC 的入射角 $=30^\circ$ (1)；$30^\circ<39.9^\circ$，光射出：$1.56\sin30^\circ=\sin r$ (1M)；$r=%s^\circ$ (1A)。' % sf(r4, 3),
      r'After reflection the ray makes $30^\circ$ with BC and $60^\circ$ with AC, so the angle of incidence at AC $=30^\circ$ (1); since $30^\circ<39.9^\circ$ the ray emerges: $1.56\sin30^\circ=\sin r$ (1M); $r=%s^\circ$ (1A).' % sf(r4, 3), '1+1M+1A')],
   fig_zh=f4z, fig_en=f4e)

# q5 中：學生對 i = C 的說法
sq(2, r'一名學生說：「光線在玻璃中以臨界角射到玻璃–空氣界面時，光線發生全內反射，因為折射光線沿界面前進，沒有光進入空氣。」',
   r'A student says, "When a ray of light in glass strikes the glass–air boundary at the critical angle, it undergoes total internal reflection, because the refracted ray travels along the boundary and no light enters the air."',
   [P(2, 3, r'指出這名學生說法的錯處。', r'Point out what is wrong with the student’s statement.',
      r'入射角等於臨界角時，仍有折射光線（折射角 $90^\circ$，沿界面前進）(1)；並非全部光被反射，所以不是全內反射 (1)。',
      r'When the angle of incidence equals the critical angle there is still a refracted ray (angle of refraction $90^\circ$, along the boundary) (1); not all the light is reflected, so it is not total internal reflection (1).', '1+1'),
    P(1, 2, r'入射角須符合甚麼條件，光線才會發生全內反射？', r'What condition must the angle of incidence satisfy for total internal reflection to occur?',
      r'入射角須大於臨界角 (1)。', r'The angle of incidence must be greater than the critical angle (1).', '1'),
    P(1, 2, r'若把界面另一邊的空氣換成水，而入射角不變，光線會怎樣？', r'If the air on the other side of the boundary is replaced by water and the angle of incidence is unchanged, what happens to the ray?',
      r'玻璃–水界面的臨界角較大，入射角小於新的臨界角，光折射進入水中（不再沿界面）(1)。',
      r'The critical angle of the glass–water boundary is larger, so the angle of incidence is now smaller than it and the light refracts into the water (no longer along the boundary) (1).', '1')])

# q6 中：直角等腰稜鏡令光線轉 180°
def _p180(L):
    a = 3.6
    poly = [(0, 0), (a, 0), (a / 2, a / 2)]
    pts, ev = trace(poly, (a * 0.3, -1.3), (0, 1), 1.56)
    q1, q2 = ev[1][1], ev[2][1]
    b = r'\draw (%.3f,%.3f) -- ++(-45:0.28) -- ++(45:0.28);' % (a / 2 - 0.28 * cosd(45), a / 2 - 0.28 * sind(45))
    f = polyfig(L, poly, pts=pts, normals=[(q1, onormal((a / 2, a / 2), (0, 0)), 0.7), (q2, onormal((a, 0), (a / 2, a / 2)), 0.7)],
                matpos=(a / 2, 0.35), labs=[(q1, 'X', 'above left'), (q2, 'Y', 'above right')], extra=b)
    return f, ev
f6z, ev6 = _p180('zh'); f6e, _ = _p180('en')
assert ev6[1][3] == 'tir' and ev6[2][3] == 'tir'
nmin6 = 1 / sind(45)
sq(2, r'一條光線垂直射入一個直角等腰玻璃稜鏡的斜面，先後在 X 和 Y 兩面反射，最後由斜面射出，方向與原來相反，如下圖所示。',
   r'A ray of light enters the hypotenuse face of a right-angled isosceles glass prism normally. It is reflected at faces X and Y in turn and finally leaves through the hypotenuse face in the opposite direction, as shown below.',
   [P(1, 1, r'寫出光線在 X 面的入射角。', r'State the angle of incidence at face X.',
      r'$45^\circ$ (1)。', r'$45^\circ$ (1).', '1A'),
    P(2, 3, r'要光線在 X 面發生全內反射，求稜鏡物料的最小折射率。', r'For total internal reflection to occur at face X, find the minimum refractive index of the prism material.',
      r'須 $C<45^\circ$，即 $\sin C=\dfrac{1}{n}<\sin45^\circ$ (1M)；$n>%s$ (1A)。' % sf(nmin6, 3),
      r'Need $C<45^\circ$, i.e. $\sin C=\dfrac{1}{n}<\sin45^\circ$ (1M); $n>%s$ (1A).' % sf(nmin6, 3), '1M+1A'),
    P(1, 2, r'解釋為何光線射進及射出斜面時都不會偏折。', r'Explain why the ray is not bent when it enters and leaves the hypotenuse face.',
      r'光線沿法線方向（入射角 $0^\circ$）射到斜面，所以不偏折 (1)。',
      r'The ray strikes the hypotenuse along the normal (angle of incidence $0^\circ$), so it is not bent (1).', '1')],
   fig_zh=f6z, fig_en=f6e)

# q7 易：量度臨界角的實驗
sq(1, r'一名學生用光線箱及半圓形玻璃塊研究全內反射。他把光線沿半徑射向圓心 O，如下圖所示，並慢慢增大入射角 $i$。',
   r'A student uses a ray box and a semicircular glass block to study total internal reflection. He directs a ray along a radius towards the centre O, as shown below, and slowly increases the angle of incidence $i$.',
   [P(1, 2, r'解釋為何光線射進玻璃塊的弧面時不會偏折。', r'Explain why the ray is not bent when it enters the curved surface of the block.',
      r'光線沿半徑方向，即沿弧面的法線射入，入射角為 $0^\circ$ (1)。',
      r'The ray travels along a radius, i.e. along the normal to the curved surface, so the angle of incidence is $0^\circ$ (1).', '1'),
    P(2, 3, r'他怎樣判斷入射角已等於臨界角？', r'How can he tell that the angle of incidence equals the critical angle?',
      r'折射光線剛好沿玻璃塊的平面射出 (1)；此時量度入射光線與法線的夾角，即為臨界角 (1)。',
      r'The refracted ray just emerges along the flat surface of the block (1); the angle between the incident ray and the normal at that moment is the critical angle (1).', '1+1'),
    P(1, 2, r'他量得臨界角為 $41^\circ$。當 $i=50^\circ$ 時，他會看到甚麼？', r'He finds the critical angle to be $41^\circ$. What will he observe when $i=50^\circ$?',
      r'沒有光線射進空氣，只見一條明亮的反射光線（全內反射）(1)。',
      r'No light emerges into the air; only a bright reflected ray is seen (total internal reflection) (1).', '1')],
   **figs(semi, 30, 'none', ilab='$i$'))

# q8 難：平行邊玻璃塊
r8 = asind(sind(75) / 1.49); C8b = crit(1.49)
sq(3, r'一條光線在空氣中以入射角 $75^\circ$ 射到一塊平行邊亞克力塊的頂面，折射後射到底面。亞克力的折射率為 1.49。',
   r'A ray of light in air strikes the top face of a parallel-sided acrylic block at an angle of incidence of $75^\circ$. It refracts and then strikes the bottom face. The refractive index of acrylic is 1.49.',
   [P(2, 3, r'求光線在頂面的折射角。', r'Find the angle of refraction at the top face.',
      r'$\sin75^\circ=1.49\sin r$ (1M)；$r=%s^\circ$ (1A)。' % sf(r8, 3), r'$\sin75^\circ=1.49\sin r$ (1M); $r=%s^\circ$ (1A).' % sf(r8, 3), '1M+1A'),
    P(2, 3, r'求亞克力–空氣界面的臨界角，並判斷光線在底面會否發生全內反射。', r'Find the critical angle of the acrylic–air boundary and determine whether the ray is totally internally reflected at the bottom face.',
      r'$\sin C=\dfrac{1}{1.49}$，$C=%s^\circ$ (1)；底面的入射角 $=%s^\circ<C$（兩面平行），所以不會全內反射 (1)。' % (sf(C8b, 3), sf(r8, 3)),
      r'$\sin C=\dfrac{1}{1.49}$, $C=%s^\circ$ (1); the angle of incidence at the bottom face is $%s^\circ<C$ (parallel faces), so no TIR occurs (1).' % (sf(C8b, 3), sf(r8, 3)), '1+1'),
    P(1, 3, r'解釋為何無論在頂面的入射角多大，光線都不會在底面發生全內反射。', r'Explain why the ray can never be totally internally reflected at the bottom face, however large the angle of incidence at the top face is.',
      r'$\sin r=\dfrac{\sin i}{n}<\dfrac{1}{n}=\sin C$（因 $\sin i<1$），所以底面的入射角 $r$ 永遠小於臨界角 (1)。',
      r'$\sin r=\dfrac{\sin i}{n}<\dfrac{1}{n}=\sin C$ (since $\sin i<1$), so the angle of incidence $r$ at the bottom face is always smaller than the critical angle (1).', '1')])

# q9 中：45° 稜鏡由空氣放進水中
C9a, C9w = crit(1.56), crit(1.56, 1.33)
r9 = asind(1.56 * sind(45) / 1.33)
sq(2, r'一條光線垂直射入一個直角等腰玻璃稜鏡，然後以入射角 $45^\circ$ 射到斜面，如下圖所示。玻璃的折射率為 1.56，水的折射率為 1.33。',
   r'A ray of light enters a right-angled isosceles glass prism normally and then strikes the hypotenuse face at an angle of incidence of $45^\circ$, as shown below. The refractive index of the glass is 1.56 and that of water is 1.33.',
   [P(2, 3, r'稜鏡放在空氣中。證明光線在斜面發生全內反射。', r'The prism is in air. Show that the ray is totally internally reflected at the hypotenuse.',
      r'$\sin C=\dfrac{1}{1.56}$，$C=%s^\circ$ (1)；光由玻璃射向空氣且 $45^\circ>C$，所以全內反射 (1)。' % sf(C9a, 3),
      r'$\sin C=\dfrac{1}{1.56}$, $C=%s^\circ$ (1); light goes from glass to air and $45^\circ>C$, so TIR occurs (1).' % sf(C9a, 3), '1+1'),
    P(2, 3, r'把稜鏡浸入水中。求玻璃–水界面的臨界角。', r'The prism is immersed in water. Find the critical angle of the glass–water boundary.',
      r'$1.56\sin C=1.33\sin90^\circ$ (1M)；$C=%s^\circ$ (1A)。' % sf(C9w, 3),
      r'$1.56\sin C=1.33\sin90^\circ$ (1M); $C=%s^\circ$ (1A).' % sf(C9w, 3), '1M+1A'),
    P(2, 3, r'稜鏡在水中時，光線在斜面會有甚麼情況？求有關的角。', r'With the prism in water, what happens to the ray at the hypotenuse? Find the relevant angle.',
      r'$45^\circ<%s^\circ$，光折射進入水中 (1)；$1.56\sin45^\circ=1.33\sin r$，$r=%s^\circ$ (1)。' % (sf(C9w, 3), sf(r9, 3)),
      r'$45^\circ<%s^\circ$, so the light refracts into the water (1); $1.56\sin45^\circ=1.33\sin r$, $r=%s^\circ$ (1).' % (sf(C9w, 3), sf(r9, 3)), '1+1')],
   fig_zh=_p45('zh', n=1.56)[0], fig_en=_p45('en', n=1.56)[0])

# q10 中：光纖
sq(2, r'下圖顯示一條光線在一條直光纖的纖芯內傳播，光線在纖芯–包層界面的入射角為 $74^\circ$。纖芯–包層界面的臨界角為 $71^\circ$。',
   r'The figure shows a ray of light travelling in the core of a straight optical fibre. The angle of incidence at the core–cladding boundary is $74^\circ$. The critical angle of the core–cladding boundary is $71^\circ$.',
   [P(2, 3, r'解釋為何光線能一直留在纖芯內。', r'Explain why the ray stays inside the core.',
      r'纖芯的折射率大於包層，光由光密射向光疏 (1)；入射角 $74^\circ$ 大於臨界角 $71^\circ$，所以每次都發生全內反射 (1)。',
      r'The core has a larger refractive index than the cladding, so light goes from denser to less dense (1); the angle of incidence $74^\circ$ exceeds the critical angle $71^\circ$, so TIR occurs every time (1).', '1+1'),
    P(2, 3, r'若把光纖急彎，部分光會由纖芯射出。試解釋。', r'If the fibre is bent sharply, some light escapes from the core. Explain.',
      r'急彎處光線射到界面的入射角變小 (1)；若入射角小於臨界角 $71^\circ$，便不會全內反射，部分光折射進入包層而流失 (1)。',
      r'At a sharp bend, the angle of incidence at the boundary becomes smaller (1); if it falls below the critical angle $71^\circ$, TIR no longer occurs and part of the light refracts into the cladding and is lost (1).', '1+1')],
   **figs(fibre, 74, 3, r'$74^\circ$'))

# q11 難：玻璃上的水層
C11w = crit(1.56, 1.33); r11 = asind(1.56 * sind(55) / 1.33); x11 = 1.56 * sind(55)
assert 55 < C11w and x11 > 1
def _f11(L):
    li = 0 if L == 'zh' else 1
    W = 3.0; h = 0.9
    b = r'\fill[gray!22] (%.2f,-2.0) rectangle (%.2f,0); \fill[gray!9] (%.2f,0) rectangle (%.2f,%.2f);' % (-W, W, -W, W, h)
    b += r'\draw[thick] (%.2f,0) -- (%.2f,0) (%.2f,%.2f) -- (%.2f,%.2f);' % (-W, W, -W, h, W, h)
    b += r'\node[anchor=south west] at (%.2f,-1.95) {%s};' % (-W, MED['glass'][li])
    b += r'\node[anchor=west] at (%.2f,%.2f) {%s};' % (-W, h / 2, MED['water'][li])
    b += r'\node[anchor=south west] at (%.2f,%.2f) {%s};' % (-W, h + 0.3, MED['air'][li])
    b += rayp(P2(0, 0, 215, 2.2), (0, 0))
    b += r'\draw[dashed] (0,-1.5) -- (0,%.2f);' % (h + 1.0)
    b += arc(0, 0, 215, 270, 0.7, r'$55^\circ$', lr=1.05)
    b += r'\fill (0,0) circle (1.4pt); \node[above left,inner sep=2pt] at (0,0) {O};'
    return tz(b)
sq(3, r'一塊玻璃（折射率 1.56）上面有一層水（折射率 1.33），水的上方是空氣。玻璃內一條光線以入射角 $55^\circ$ 射到玻璃–水界面上的 O 點，如下圖所示。',
   r'A layer of water (refractive index 1.33) lies on a glass block (refractive index 1.56), with air above the water. A ray of light in the glass strikes the glass–water boundary at point O with an angle of incidence of $55^\circ$, as shown below.',
   [P(2, 3, r'求玻璃–水界面的臨界角，並說明光線在 O 點會否發生全內反射。', r'Find the critical angle of the glass–water boundary and state whether the ray is totally internally reflected at O.',
      r'$\sin C=\dfrac{1.33}{1.56}$，$C=%s^\circ$ (1)；$55^\circ<C$，不會全內反射，光折射進入水中 (1)。' % sf(C11w, 3),
      r'$\sin C=\dfrac{1.33}{1.56}$, $C=%s^\circ$ (1); $55^\circ<C$, so no TIR; the light refracts into the water (1).' % sf(C11w, 3), '1+1'),
    P(2, 3, r'求光線在水中的折射角。', r'Find the angle of refraction in the water.',
      r'$1.56\sin55^\circ=1.33\sin r$ (1M)；$r=%s^\circ$ (1A)。' % sf(r11, 3),
      r'$1.56\sin55^\circ=1.33\sin r$ (1M); $r=%s^\circ$ (1A).' % sf(r11, 3), '1M+1A'),
    P(2, 3, r'光線之後射到水–空氣界面。判斷光線能否射進空氣，並加以解釋。', r'The ray then strikes the water–air boundary. Determine whether it can enter the air. Explain.',
      r'水–空氣界面的入射角 $=%s^\circ$，大於水–空氣界面的臨界角 $%s^\circ$ (1)；所以發生全內反射，光不能射進空氣 (1)。' % (sf(r11, 3), sf(crit(1.33), 3)),
      r'The angle of incidence at the water–air boundary is $%s^\circ$, greater than the water–air critical angle $%s^\circ$ (1); so TIR occurs and the light cannot enter the air (1).' % (sf(r11, 3), sf(crit(1.33), 3)), '1+1')],
   fig_zh=_f11('zh'), fig_en=_f11('en'))

# q12 易：判斷光密
sq(1, r'一條光線由介質 P 射進介質 Q，光路如下圖所示。',
   r'A ray of light travels from medium P into medium Q. Its path is shown below.',
   [P(1, 1, r'P 和 Q 之中，哪一個是光密介質？', r'Which of P and Q is the optically denser medium?',
      r'Q (1)。', r'Q (1).', '1A'),
    P(2, 3, r'光由 P 射向 Q 時，會否發生全內反射？試加以解釋。', r'Can total internal reflection occur when light travels from P towards Q? Explain.',
      r'不會 (1)。光由光疏射向光密時偏向法線，折射角永遠小於入射角，不會達到 $90^\circ$，所以沒有臨界角 (1)。',
      r'No (1). From a less dense to a denser medium the ray bends towards the normal; the angle of refraction is always smaller than the angle of incidence and never reaches $90^\circ$, so there is no critical angle (1).', '1+1'),
    P(1, 2, r'光由 Q 射向 P 時，還須符合甚麼條件才會發生全內反射？', r'When light travels from Q towards P, what further condition is needed for total internal reflection?',
      r'入射角大於 Q–P 界面的臨界角 (1)。', r'The angle of incidence must be greater than the critical angle of the Q–P boundary (1).', '1')],
   **figs(bnd, 'Q', 'P', 50, 'refr', r=33, show_refl=False, shade=False))

# q13 中：i = C 的角度
sq(2, r'一條光線在玻璃中射到玻璃–空氣界面上的 O 點，入射角等於臨界角 $40.5^\circ$，如下圖所示。',
   r'A ray of light in glass strikes the glass–air boundary at point O. The angle of incidence equals the critical angle $40.5^\circ$, as shown below.',
   [P(1, 1, r'寫出折射角。', r'State the angle of refraction.', r'$90^\circ$ (1)。', r'$90^\circ$ (1).', '1A'),
    P(2, 3, r'求反射光線與折射光線之間的夾角。', r'Find the angle between the reflected ray and the refracted ray.',
      r'反射角 $=40.5^\circ$ (1)；夾角 $=90^\circ-40.5^\circ=%s^\circ$ (1)。' % sf(90 - 40.5, 3),
      r'Angle of reflection $=40.5^\circ$ (1); angle $=90^\circ-40.5^\circ=%s^\circ$ (1).' % sf(90 - 40.5, 3), '1+1'),
    P(1, 2, r'解釋為何此時的反射光線比入射光線暗。', r'Explain why the reflected ray is dimmer than the incident ray in this case.',
      r'仍有部分光以折射光線沿界面射出，並非全部光被反射 (1)。',
      r'Part of the light still leaves as the refracted ray along the boundary, so not all the light is reflected (1).', '1')],
   **figs(bnd, 'air', 'glass', 40.5, 'none', ilab=r'$40.5^\circ$'))

# q14 中：亞克力棒放進水中
C14a, C14w = crit(1.49), crit(1.49, 1.33)
sq(2, r'一支亞克力棒（折射率 1.49）可用作導光棒。棒內一條光線以入射角 $65^\circ$ 射到棒的側面。水的折射率為 1.33。',
   r'An acrylic rod (refractive index 1.49) is used as a light guide. A ray inside the rod strikes the side of the rod at an angle of incidence of $65^\circ$. The refractive index of water is 1.33.',
   [P(2, 3, r'棒放在空氣中。求亞克力–空氣界面的臨界角，並說明光線會否在側面發生全內反射。', r'The rod is in air. Find the critical angle of the acrylic–air boundary and state whether the ray is totally internally reflected at the side.',
      r'$\sin C=\dfrac{1}{1.49}$，$C=%s^\circ$ (1)；$65^\circ>C$，會全內反射 (1)。' % sf(C14a, 3),
      r'$\sin C=\dfrac{1}{1.49}$, $C=%s^\circ$ (1); $65^\circ>C$, so TIR occurs (1).' % sf(C14a, 3), '1+1'),
    P(2, 3, r'把棒放進水中。求亞克力–水界面的臨界角。', r'The rod is placed in water. Find the critical angle of the acrylic–water boundary.',
      r'$1.49\sin C=1.33$ (1M)；$C=%s^\circ$ (1A)。' % sf(C14w, 3), r'$1.49\sin C=1.33$ (1M); $C=%s^\circ$ (1A).' % sf(C14w, 3), '1M+1A'),
    P(1, 2, r'棒在水中時，以入射角 $60^\circ$ 射到側面的光線會怎樣？', r'With the rod in water, what happens to a ray striking the side at an angle of incidence of $60^\circ$?',
      r'$60^\circ<%s^\circ$，光折射進入水中（部分反射），不會全內反射 (1)。' % sf(C14w, 3),
      r'$60^\circ<%s^\circ$, so the light refracts into the water (with partial reflection); no TIR (1).' % sf(C14w, 3), '1')])
assert C14w < 65

# q16 易：杯中水面像銀鏡
sq(1, r'從側下方斜望一杯水的水面（視線穿過杯的側壁和水），會看見水面好像一面銀色的鏡子。',
   r'When the water surface in a glass of water is viewed obliquely from below (looking through the side of the glass and the water), the surface looks like a silvery mirror.',
   [P(1, 1, r'寫出產生這現象的光學現象名稱。', r'Name the optical phenomenon responsible.',
      r'全內反射 (1)。', r'Total internal reflection (1).', '1A'),
    P(2, 3, r'解釋為何水面看似鏡子。', r'Explain why the water surface looks like a mirror.',
      r'光在水中射向水面，由光密射向光疏 (1)；入射角大於臨界角，光全部被反射回水中進入眼睛，所以水面明亮如鏡 (1)。',
      r'Light in the water travels towards the surface, from denser to less dense (1); the angle of incidence exceeds the critical angle, so all the light is reflected back into the water and to the eye, making the surface bright like a mirror (1).', '1+1'),
    P(1, 2, r'為何要斜望，而不是從正下方望向水面？', r'Why must the surface be viewed obliquely rather than from directly below?',
      r'從正下方望時，光射到水面的入射角小，小於臨界角，光大多折射出水面，不會全內反射 (1)。',
      r'Viewed from directly below, the angle of incidence at the surface is small (less than the critical angle), so most light refracts out and there is no TIR (1).', '1')])

# q17 中：比較三個入射角時反射光線的亮度
sq(2, r'一條光線在玻璃中射到玻璃–空氣界面，玻璃–空氣界面的臨界角為 $40.5^\circ$。入射角先後為 $20^\circ$、$40.5^\circ$ 和 $60^\circ$。',
   r'A ray of light in glass strikes a glass–air boundary. The critical angle of the boundary is $40.5^\circ$. The angle of incidence is set to $20^\circ$, $40.5^\circ$ and $60^\circ$ in turn.',
   [P(1, 1, r'在哪一個入射角時沒有折射光線？', r'At which angle of incidence is there no refracted ray?',
      r'$60^\circ$ (1)。', r'$60^\circ$ (1).', '1A'),
    P(1, 1, r'按反射光線的亮度，由最亮至最暗排列三個入射角。', r'Arrange the three angles of incidence in order of the brightness of the reflected ray, from the brightest to the dimmest.',
      r'$60^\circ$、$40.5^\circ$、$20^\circ$ (1)。', r'$60^\circ$, $40.5^\circ$, $20^\circ$ (1).', '1A'),
    P(2, 3, r'解釋你在 (b) 的答案。', r'Explain your answer to (b).',
      r'入射角愈大（但小於或等於臨界角），被反射的光的比例愈大，折射光線愈暗 (1)；$60^\circ>C$ 時發生全內反射，所有光都被反射，所以最亮 (1)。',
      r'The larger the angle of incidence (up to the critical angle), the larger the fraction of light reflected and the dimmer the refracted ray (1); at $60^\circ>C$, TIR occurs and all the light is reflected, so it is the brightest (1).', '1+1')])

# q18 難：長方玻璃塊，全程
f18z, ev18 = _block('zh', 30, y0=1.0); f18e, _ = _block('en', 30, y0=1.0)
_, ev18f = _block('zh', 30, y0=1.0, stop=9)
r18, i18t, e18 = ev18f[0][4], ev18f[1][2], ev18f[2][4]
assert ev18f[1][3] == 'tir' and ev18f[2][3] == 'out' and abs(e18 - 30) < 1e-6
sq(3, r'一條光線在空氣中以入射角 $30^\circ$ 射到長方玻璃塊的左側面，折射後射到頂面，如下圖所示。玻璃的折射率為 1.56，玻璃–空氣界面的臨界角為 $39.9^\circ$。',
   r'A ray of light in air strikes the left face of a rectangular glass block at an angle of incidence of $30^\circ$. It refracts and then strikes the top face, as shown below. The refractive index of the glass is 1.56 and the critical angle of the glass–air boundary is $39.9^\circ$.',
   [P(2, 3, r'求光線在左側面的折射角。', r'Find the angle of refraction at the left face.',
      r'$\sin30^\circ=1.56\sin r$ (1M)；$r=%s^\circ$ (1A)。' % sf(r18, 3), r'$\sin30^\circ=1.56\sin r$ (1M); $r=%s^\circ$ (1A).' % sf(r18, 3), '1M+1A'),
    P(2, 3, r'證明光線在頂面發生全內反射。', r'Show that the ray is totally internally reflected at the top face.',
      r'頂面的入射角 $=90^\circ-%s^\circ=%s^\circ$ (1)；光由玻璃射向空氣且 $%s^\circ>39.9^\circ$，所以全內反射 (1)。' % (sf(r18, 3), sf(i18t, 3), sf(i18t, 3)),
      r'Angle of incidence at the top face $=90^\circ-%s^\circ=%s^\circ$ (1); light goes from glass to air and $%s^\circ>39.9^\circ$, so TIR occurs (1).' % (sf(r18, 3), sf(i18t, 3), sf(i18t, 3)), '1+1'),
    P(2, 3, r'光線反射後射到右側面。求光線射出玻璃塊時的折射角。', r'After reflection the ray strikes the right face. Find the angle of refraction when it leaves the block.',
      r'右側面的入射角 $=%s^\circ$（小於臨界角）(1)；$1.56\sin%s^\circ=\sin\theta$，$\theta=30^\circ$ (1)。' % (sf(r18, 3), sf(r18, 3)),
      r'The angle of incidence at the right face is $%s^\circ$ (less than the critical angle) (1); $1.56\sin%s^\circ=\sin\theta$, $\theta=30^\circ$ (1).' % (sf(r18, 3), sf(r18, 3)), '1+1')],
   fig_zh=f18z, fig_en=f18e)

# q19 易：部分反射與折射
r19 = asind(1.56 * sind(25))
sq(1, r'一條光線在玻璃中以入射角 $25^\circ$ 射到玻璃–空氣界面上的 O 點，下圖顯示所有光線。玻璃–空氣界面的臨界角為 $39.9^\circ$。',
   r'A ray of light in glass strikes the glass–air boundary at point O with an angle of incidence of $25^\circ$. The figure shows all the rays. The critical angle of the glass–air boundary is $39.9^\circ$.',
   [P(1, 2, r'圖中射回玻璃內的細線是甚麼光線？為何較暗？', r'What is the thin ray going back into the glass? Why is it dim?',
      r'部分反射的反射光線；入射角小於臨界角，大部分光折射進入空氣，只有小部分光被反射 (1)。',
      r'The partially reflected ray; the angle of incidence is less than the critical angle, so most light refracts into the air and only a small part is reflected (1).', '1'),
    P(2, 2, r'把入射角由 $25^\circ$ 逐漸增大至 $39.9^\circ$。折射角怎樣改變？寫出入射角為 $39.9^\circ$ 時的折射角。', r'The angle of incidence is gradually increased from $25^\circ$ to $39.9^\circ$. How does the angle of refraction change? State the angle of refraction when the angle of incidence is $39.9^\circ$.',
      r'折射角增大 (1)；$90^\circ$ (1)。', r'The angle of refraction increases (1); $90^\circ$ (1).', '1+1'),
    P(1, 2, r'入射角為 $45^\circ$ 時，光線會怎樣？', r'What happens to the ray when the angle of incidence is $45^\circ$?',
      r'$45^\circ>39.9^\circ$，發生全內反射 (1)。', r'$45^\circ>39.9^\circ$, so total internal reflection occurs (1).', '1')],
   **figs(bnd, 'air', 'glass', 25, 'refr', r=r19, rlab=r'$%s^\circ$' % sf(r19, 3)))

# q20 中：從魚缸側面看見水面上魚的像
def _f20(L):
    li = 0 if L == 'zh' else 1
    W, Dp = 6.4, 2.6
    i = 62
    b = r'\fill[gray!12] (0,0) rectangle (%.2f,%.2f);' % (W, Dp)
    b += r'\draw[thick] (0,%.2f) -- (0,0) -- (%.2f,0) -- (%.2f,%.2f);' % (Dp + 0.6, W, W, Dp + 0.6)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (Dp, W, Dp)
    b += r'\node[anchor=south west,inner sep=2pt] at (0.05,0.05) {%s};' % MED['water'][li]
    b += r'\node[anchor=south west,inner sep=2pt] at (0.05,%.2f) {%s};' % (Dp + 0.05, MED['air'][li])
    F = (1.0, 1.0)
    xs = F[0] + (Dp - F[1]) * tand(i)
    b += r'\fill (%.2f,%.2f) circle (2pt); \node[below,inner sep=3pt] at (%.2f,%.2f) {F};' % (F + F)
    b += rayp(F, (xs, Dp))
    ye = Dp - (W - xs) / tand(i)
    b += rayp((xs, Dp), (W, ye))
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (xs, Dp - 1.1, xs, Dp + 0.5)
    b += r'\fill (%.3f,%.3f) circle (1.4pt); \node[above,inner sep=3pt] at (%.3f,%.3f) {X};' % (xs, Dp, xs - 0.15, Dp)
    b += arc(xs, Dp, 270 - i, 270, 0.6, r'$%d^\circ$' % i, lr=0.95)
    b += r'\node[right,inner sep=3pt,align=left] at (%.2f,%.2f) {%s};' % (W + 0.05, ye, '眼睛' if li == 0 else 'eye')
    return tz(b)
C20 = crit(1.33)
sq(2, r'一名學生從魚缸側面往上望，在水面上看見魚 F 的像。下圖顯示由 F 發出的一條光線在水面 X 點的光路，入射角為 $62^\circ$。水的折射率為 1.33。',
   r'A student looks upwards through the side of a fish tank and sees an image of a fish F at the water surface. The figure shows the path of a ray from F at point X on the water surface, where the angle of incidence is $62^\circ$. The refractive index of water is 1.33.',
   [P(2, 3, r'求水–空氣界面的臨界角。', r'Find the critical angle of the water–air boundary.',
      r'$\sin C=\dfrac{1}{1.33}$ (1M)；$C=%s^\circ$ (1A)。' % sf(C20, 3), r'$\sin C=\dfrac{1}{1.33}$ (1M); $C=%s^\circ$ (1A).' % sf(C20, 3), '1M+1A'),
    P(2, 3, r'解釋為何學生能在水面看見魚的像。', r'Explain why the student can see an image of the fish at the water surface.',
      r'光由水射向空氣，而且入射角 $62^\circ$ 大於臨界角 (1)；光在 X 點全內反射，全部射向眼睛，所以水面像鏡子一樣形成魚的像 (1)。',
      r'Light goes from water to air and the angle of incidence $62^\circ$ is greater than the critical angle (1); the light is totally internally reflected at X towards the eye, so the surface acts like a mirror and forms an image of the fish (1).', '1+1'),
    P(1, 2, r'若魚游到另一位置，令光線在水面的入射角為 $40^\circ$，像會變得較暗。解釋原因。', r'If the fish swims to a position where the ray strikes the surface at $40^\circ$, the image becomes dimmer. Explain.',
      r'$40^\circ<C$，不會全內反射；大部分光折射進入空氣，只有小部分光反射到眼睛 (1)。',
      r'$40^\circ<C$, so there is no TIR; most light refracts into the air and only a small part is reflected to the eye (1).', '1')],
   fig_zh=_f20('zh'), fig_en=_f20('en'))

# q15 難：等邊稜鏡，求 TIR 的入射角範圍
f15z, ev15 = _equi('zh', 15); f15e, _ = _equi('en', 15)
r15, i15 = ev15[0][4], ev15[1][2]
assert ev15[1][3] == 'tir'
C15g = crit(1.56); rmax15 = 60 - C15g; imax15 = asind(1.56 * sind(rmax15))
sq(3, r'一條光線在空氣中以入射角 $15^\circ$ 射到等邊玻璃三稜鏡 ABC 的 AC 面，折射後射到 BC 面，如下圖所示。玻璃的折射率為 1.56。',
   r'A ray of light in air strikes face AC of an equilateral glass prism ABC at an angle of incidence of $15^\circ$. It refracts and then strikes face BC, as shown below. The refractive index of the glass is 1.56.',
   [P(2, 3, r'求光線在 AC 面的折射角。', r'Find the angle of refraction at face AC.',
      r'$\sin15^\circ=1.56\sin r$ (1M)；$r=%s^\circ$ (1A)。' % sf(r15, 3), r'$\sin15^\circ=1.56\sin r$ (1M); $r=%s^\circ$ (1A).' % sf(r15, 3), '1M+1A'),
    P(2, 3, r'已知光線在 BC 面的入射角 $=60^\circ-r$（$r$ 為 (a) 的折射角）。證明光線在 BC 面發生全內反射。', r'Given that the angle of incidence at BC $=60^\circ-r$ ($r$ being the angle of refraction in (a)), show that the ray is totally internally reflected at BC.',
      r'BC 面入射角 $=60^\circ-%s^\circ=%s^\circ$；臨界角 $C=\sin^{-1}\dfrac{1}{1.56}=%s^\circ$ (1)；$%s^\circ>C$，光由玻璃射向空氣，發生全內反射 (1)。' % (sf(r15, 3), sf(i15, 3), sf(C15g, 3), sf(i15, 3)),
      r'Angle at BC $=60^\circ-%s^\circ=%s^\circ$; critical angle $C=\sin^{-1}\dfrac{1}{1.56}=%s^\circ$ (1); $%s^\circ>C$ and light goes from glass to air, so TIR occurs (1).' % (sf(r15, 3), sf(i15, 3), sf(C15g, 3), sf(i15, 3)), '1+1'),
    P(2, 4, r'若要光線在 BC 面發生全內反射，求在 AC 面的入射角的最大值。', r'Find the maximum angle of incidence at AC for the ray to be totally internally reflected at BC.',
      r'須 $60^\circ-r>C$，即 $r<%s^\circ$ (1)；$\sin i=1.56\sin%s^\circ$，$i<%s^\circ$ (1)。' % (sf(rmax15, 3), sf(rmax15, 3), sf(imax15, 3)),
      r'Need $60^\circ-r>C$, i.e. $r<%s^\circ$ (1); $\sin i=1.56\sin%s^\circ$, so $i<%s^\circ$ (1).' % (sf(rmax15, 3), sf(rmax15, 3), sf(imax15, 3)), '1+1')],
   fig_zh=f15z, fig_en=f15e)

# =====================================================================
# 臨界角（crit）— SQ
# =====================================================================
T = 'crit'

# k1 易：甘油
Ck1 = crit(1.47); ik1 = 25; rk1 = asind(1.47 * sind(ik1))
assert ik1 < Ck1
sq(1, r'甘油的折射率為 1.47。', r'The refractive index of glycerine is 1.47.',
   [P(2, 3, r'求甘油–空氣界面的臨界角。', r'Find the critical angle of the glycerine–air boundary.',
      r'$\sin C=\dfrac{1}{1.47}$ (1M)；$C=%s^\circ$ (1A)。' % sf(Ck1, 3), r'$\sin C=\dfrac{1}{1.47}$ (1M); $C=%s^\circ$ (1A).' % sf(Ck1, 3), '1M+1A'),
    P(1, 2, r'甘油中一條光線以入射角 $50^\circ$ 射到甘油面。光線會怎樣？', r'A ray in glycerine strikes the glycerine surface at an angle of incidence of $50^\circ$. What happens to the ray?',
      r'$50^\circ>C$，發生全內反射 (1)。', r'$50^\circ>C$, so total internal reflection occurs (1).', '1'),
    P(2, 3, r'若入射角改為 $%d^\circ$，求光線射進空氣的折射角。' % ik1, r'If the angle of incidence is $%d^\circ$ instead, find the angle of refraction in air.' % ik1,
      r'$1.47\sin%d^\circ=\sin r$ (1M)；$r=%s^\circ$ (1A)。' % (ik1, sf(rk1, 3)), r'$1.47\sin%d^\circ=\sin r$ (1M); $r=%s^\circ$ (1A).' % (ik1, sf(rk1, 3)), '1M+1A')])

# k2 中：由光速求 n 及 C
vk2 = 2.06e8; nk2 = 3e8 / vk2; Ck2 = crit(nk2)
sq(2, r'光在某種石英玻璃中的速率為 $2.06\times10^8$ m s$^{-1}$。光在空氣中的速率為 $3.00\times10^8$ m s$^{-1}$。',
   r'The speed of light in a type of quartz glass is $2.06\times10^8$ m s$^{-1}$. The speed of light in air is $3.00\times10^8$ m s$^{-1}$.',
   [P(1, 2, r'求石英玻璃的折射率。', r'Find the refractive index of the quartz glass.',
      r'$n=\dfrac{3.00\times10^8}{2.06\times10^8}=%s$ (1)。' % sf(nk2, 3), r'$n=\dfrac{3.00\times10^8}{2.06\times10^8}=%s$ (1).' % sf(nk2, 3), '1A'),
    P(2, 3, r'求石英玻璃與空氣界面的臨界角。', r'Find the critical angle of the quartz glass–air boundary.',
      r'$\sin C=\dfrac{1}{n}=\dfrac{2.06}{3.00}$ (1M)；$C=%s^\circ$ (1A)。' % sf(Ck2, 3), r'$\sin C=\dfrac{1}{n}=\dfrac{2.06}{3.00}$ (1M); $C=%s^\circ$ (1A).' % sf(Ck2, 3), '1M+1A'),
    P(1, 2, r'水–空氣界面的臨界角為 $48.8^\circ$。在石英玻璃內還是在水內，光較容易發生全內反射？試加以說明。', r'The critical angle of the water–air boundary is $48.8^\circ$. Is total internal reflection more likely to occur in the quartz glass or in water? Explain briefly.',
      r'石英玻璃，因為它的臨界角較小，較小的入射角已能超過臨界角 (1)。',
      r'In the quartz glass, because its critical angle is smaller, so a smaller angle of incidence can already exceed it (1).', '1')])

# k3 中：由數據表求 n 和 C
nk3 = 1.53
ik3 = [20, 40, 60]
rk3 = [float(sf(asind(sind(a) / nk3), 3)) for a in ik3]
nk3s = [sind(a) / sind(r) for a, r in zip(ik3, rk3)]
nk3m = sum(nk3s) / 3
Ck3 = crit(nk3m)
fk3 = {L: table([(('入射角 $i$' if L == 'zh' else 'angle of incidence $i$'), ['$%d^\\circ$' % a for a in ik3]),
                 (('折射角 $r$' if L == 'zh' else 'angle of refraction $r$'), ['$%s^\\circ$' % sf(r, 3) for r in rk3])], cw=1.6, hw=3.6) for L in ('zh', 'en')}
sq(2, r'一名學生把光線由空氣射向一塊透明塑膠，量得入射角及折射角如下表所示。',
   r'A student directs rays of light from air onto a transparent plastic block and measures the angles of incidence and refraction, as shown in the table.',
   [P(2, 3, r'利用表中三組數據，求塑膠折射率的平均值。', r'Using the three sets of data, find the mean refractive index of the plastic.',
      r'$n=\dfrac{\sin i}{\sin r}$：%s (1M)；平均 $n=%s$ (1A)。' % ('、'.join(sf(x, 3) for x in nk3s), sf(nk3m, 3)),
      r'$n=\dfrac{\sin i}{\sin r}$: %s (1M); mean $n=%s$ (1A).' % (', '.join(sf(x, 3) for x in nk3s), sf(nk3m, 3)), '1M+1A'),
    P(2, 3, r'求塑膠–空氣界面的臨界角。', r'Find the critical angle of the plastic–air boundary.',
      r'$\sin C=\dfrac{1}{%s}$ (1M)；$C=%s^\circ$ (1A)。' % (sf(nk3m, 3), sf(Ck3, 3)), r'$\sin C=\dfrac{1}{%s}$ (1M); $C=%s^\circ$ (1A).' % (sf(nk3m, 3), sf(Ck3, 3)), '1M+1A'),
    P(1, 2, r'塑膠內一條光線以入射角 $45^\circ$ 射到塑膠–空氣界面。光線會怎樣？', r'A ray inside the plastic strikes the plastic–air boundary at $45^\circ$. What happens to it?',
      r'$45^\circ>%s^\circ$，發生全內反射 (1)。' % sf(Ck3, 3), r'$45^\circ>%s^\circ$, so total internal reflection occurs (1).' % sf(Ck3, 3), '1')],
   fig_zh=fk3['zh'], fig_en=fk3['en'])
assert Ck3 < 45

# k4 難：X–Y 界面
Ck4a, Ck4b = crit(1.62), crit(1.62, 1.40); rk4 = asind(1.62 * sind(55) / 1.40)
assert Ck4b < 65 and Ck4b > 55
sq(3, r'介質 X 的折射率為 1.62，介質 Y 的折射率為 1.40。X 中一條光線以入射角 $65^\circ$ 射到 X–Y 界面上的 O 點，如下圖所示。',
   r'The refractive index of medium X is 1.62 and that of medium Y is 1.40. A ray of light in X strikes the X–Y boundary at point O with an angle of incidence of $65^\circ$, as shown below.',
   [P(1, 2, r'求 X 與空氣界面的臨界角。', r'Find the critical angle of the boundary between X and air.',
      r'$\sin C=\dfrac{1}{1.62}$，$C=%s^\circ$ (1)。' % sf(Ck4a, 3), r'$\sin C=\dfrac{1}{1.62}$, $C=%s^\circ$ (1).' % sf(Ck4a, 3), '1A'),
    P(2, 3, r'求 X–Y 界面的臨界角，並說明光線在 O 點會否發生全內反射。', r'Find the critical angle of the X–Y boundary and state whether the ray is totally internally reflected at O.',
      r'$1.62\sin C=1.40$，$C=%s^\circ$ (1)；$65^\circ>C$，會全內反射 (1)。' % sf(Ck4b, 3),
      r'$1.62\sin C=1.40$, $C=%s^\circ$ (1); $65^\circ>C$, so TIR occurs (1).' % sf(Ck4b, 3), '1+1'),
    P(2, 3, r'若入射角改為 $55^\circ$，求光線在 Y 中的折射角。', r'If the angle of incidence is changed to $55^\circ$, find the angle of refraction in Y.',
      r'$1.62\sin55^\circ=1.40\sin r$ (1M)；$r=%s^\circ$ (1A)。' % sf(rk4, 3), r'$1.62\sin55^\circ=1.40\sin r$ (1M); $r=%s^\circ$ (1A).' % sf(rk4, 3), '1M+1A')],
   **figs(bnd, 'Y', 'X', 65, 'none'))

# k5 中：量度臨界角的實驗
nk5 = 1 / sind(42.5)
sq(2, r'下圖顯示一名學生用半圓形玻璃塊量度玻璃–空氣界面臨界角 $C$ 的實驗。光線沿半徑射向圓心 O。',
   r'The figure shows an experiment in which a student uses a semicircular glass block to measure the critical angle $C$ of the glass–air boundary. The ray is directed along a radius towards the centre O.',
   [P(2, 3, r'描述他怎樣找出臨界角。', r'Describe how he finds the critical angle.',
      r'慢慢轉動玻璃塊（或光線箱）以增大入射角，直至折射光線剛好沿平面射出 (1)；在紙上描出光線及法線，用量角器量度入射光線與法線的夾角 (1)。',
      r'Slowly rotate the block (or ray box) to increase the angle of incidence until the refracted ray just emerges along the flat surface (1); trace the rays and the normal on paper and measure the angle between the incident ray and the normal with a protractor (1).', '1+1'),
    P(2, 3, r'他量得 $C=42.5^\circ$。求玻璃的折射率。', r'He obtains $C=42.5^\circ$. Find the refractive index of the glass.',
      r'$n=\dfrac{1}{\sin42.5^\circ}$ (1M)；$n=%s$ (1A)。' % sf(nk5, 3), r'$n=\dfrac{1}{\sin42.5^\circ}$ (1M); $n=%s$ (1A).' % sf(nk5, 3), '1M+1A'),
    P(1, 2, r'寫出一項可提高實驗準確度的做法。', r'Suggest one way to improve the accuracy of the experiment.',
      r'用幼窄的光線；或確保光線準確射向圓心 O；或重複量度並取平均值（任何一項）(1)。',
      r'Use a narrow ray; or make sure the ray is aimed exactly at the centre O; or repeat and take the average (any one) (1).', '1')],
   **figs(semi, 42.5, 'crit', ilab='$C$'))

# k6 難：光纖入射端的最大角度
def _k6air(L):
    a = asind(1.55 * sind(90 - 76))
    p0 = (-1.7 * cosd(a), -1.7 * sind(a))
    b = r'\draw[dashed] (-1.7,0) -- (0,0);'
    b += rayp(p0, (0, 0))
    b += arc(0, 0, 180, 180 + a, 0.75, r'$\alpha$', lr=1.05)
    b += r'\node[font=\footnotesize] at (-0.95,0.5) {%s};' % MED['air'][0 if L == 'zh' else 1]
    return b
Ck6 = crit(1.55, 1.48); thk6 = 90 - Ck6; ak6 = asind(1.55 * sind(thk6))
sq(3, r'一條光纖的纖芯折射率為 1.55，包層折射率為 1.48。光線由空氣射進纖芯的端面，然後在纖芯–包層界面反射，如下圖所示（$\alpha$ 為光線在端面的入射角，$\theta$ 為光線在纖芯–包層界面的入射角）。',
   r'The core of an optical fibre has a refractive index of 1.55 and the cladding 1.48. A ray enters the end face of the core from air and is then reflected at the core–cladding boundary, as shown ($\alpha$ is the angle of incidence at the end face and $\theta$ is the angle of incidence at the core–cladding boundary).',
   [P(2, 3, r'求纖芯–包層界面的臨界角。', r'Find the critical angle of the core–cladding boundary.',
      r'$1.55\sin C=1.48$ (1M)；$C=%s^\circ$ (1A)。' % sf(Ck6, 3), r'$1.55\sin C=1.48$ (1M); $C=%s^\circ$ (1A).' % sf(Ck6, 3), '1M+1A'),
    P(1, 2, r'要光線發生全內反射，求纖芯內光線與光纖軸之間的最大夾角。', r'For TIR to occur, find the maximum angle between the ray in the core and the fibre axis.',
      r'$90^\circ-%s^\circ=%s^\circ$ (1)。' % (sf(Ck6, 3), sf(thk6, 3)), r'$90^\circ-%s^\circ=%s^\circ$ (1).' % (sf(Ck6, 3), sf(thk6, 3)), '1A'),
    P(2, 3, r'纖芯的端面與光纖軸垂直。求 $\alpha$ 的最大值，使光線仍可在纖芯內全內反射。', r'The end face of the core is perpendicular to the fibre axis. Find the maximum value of $\alpha$ for which the ray can still be totally internally reflected in the core.',
      r'端面上的折射角 $=$ 光線與軸的夾角 $=%s^\circ$；$\sin\alpha=1.55\sin%s^\circ$ (1M)；$\alpha=%s^\circ$ (1A)。' % (sf(thk6, 3), sf(thk6, 3), sf(ak6, 3)),
      r'Angle of refraction at the end face $=$ angle between the ray and the axis $=%s^\circ$; $\sin\alpha=1.55\sin%s^\circ$ (1M); $\alpha=%s^\circ$ (1A).' % (sf(thk6, 3), sf(thk6, 3), sf(ak6, 3)), '1M+1A')],
   **{('fig_' + L): fibre(L, 76, 3, extra=_k6air(L)) for L in ('zh', 'en')})

# k7 易：立方氧化鋯與玻璃
Ck7a, Ck7b = crit(2.16), crit(1.56)
sq(1, r'立方氧化鋯的折射率為 2.16，某種玻璃的折射率為 1.56。', r'The refractive index of cubic zirconia is 2.16 and that of a type of glass is 1.56.',
   [P(2, 3, r'分別求立方氧化鋯–空氣界面及玻璃–空氣界面的臨界角。', r'Find the critical angles of the cubic zirconia–air boundary and the glass–air boundary.',
      r'$\sin C=\dfrac{1}{2.16}$，$C=%s^\circ$ (1)；$\sin C=\dfrac{1}{1.56}$，$C=%s^\circ$ (1)。' % (sf(Ck7a, 3), sf(Ck7b, 3)),
      r'$\sin C=\dfrac{1}{2.16}$, $C=%s^\circ$ (1); $\sin C=\dfrac{1}{1.56}$, $C=%s^\circ$ (1).' % (sf(Ck7a, 3), sf(Ck7b, 3)), '1+1'),
    P(1, 2, r'兩種物料內各有一條光線以入射角 $35^\circ$ 射到與空氣的界面。哪一條會發生全內反射？', r'In each material a ray strikes the boundary with air at $35^\circ$. Which ray is totally internally reflected?',
      r'立方氧化鋯內的光線（$35^\circ>%s^\circ$）(1)。' % sf(Ck7a, 3), r'The ray in cubic zirconia ($35^\circ>%s^\circ$) (1).' % sf(Ck7a, 3), '1'),
    P(1, 1, r'光在哪一種物料中的速率較大？', r'In which material is the speed of light larger?',
      r'玻璃（折射率較小）(1)。', r'Glass (smaller refractive index) (1).', '1A')])

# k8 中：水缸底光源的光圈
Ck8 = crit(1.33); rk8 = 0.40 * tand(Ck8)
sq(2, r'一個細小光源 S 放在一缸水的底部，水深 0.40 m。水的折射率為 1.33。由 S 發出的光線射到水面上的 P 點時，折射光線剛好沿水面前進，如下圖所示。',
   r'A small light source S is at the bottom of a tank of water 0.40 m deep. The refractive index of water is 1.33. A ray from S strikes the water surface at point P and the refracted ray just travels along the surface, as shown below.',
   [P(2, 3, r'求光線在 P 點的入射角。', r'Find the angle of incidence at P.',
      r'這是臨界角：$\sin C=\dfrac{1}{1.33}$ (1M)；$C=%s^\circ$ (1A)。' % sf(Ck8, 3), r'It is the critical angle: $\sin C=\dfrac{1}{1.33}$ (1M); $C=%s^\circ$ (1A).' % sf(Ck8, 3), '1M+1A'),
    P(2, 3, r'從上方看，水面上只有一個圓形範圍有光射出。求這圓形範圍的半徑。', r'Viewed from above, light emerges only from a circular region of the water surface. Find the radius of this region.',
      r'$r=0.40\tan%s^\circ$ (1M)；$r=%s$ m (1A)。' % (sf(Ck8, 3), sf(rk8, 3)), r'$r=0.40\tan%s^\circ$ (1M); $r=%s$ m (1A).' % (sf(Ck8, 3), sf(rk8, 3)), '1M+1A'),
    P(1, 2, r'若加水令水深增加，這圓形範圍的大小會怎樣改變？', r'If more water is added so that the depth increases, how does the size of the circular region change?',
      r'變大（臨界角不變，$r=h\tan C$ 隨 $h$ 增大）(1)。', r'It becomes larger (the critical angle is unchanged and $r=h\tan C$ increases with $h$) (1).', '1')],
   **figs(tank, 2.0, [(Ck8, 'P', 'crit')], 'water', 6.0, 2.2))

# k9 中：辨認液體
nk9 = 1 / sind(43.0); Ck9 = crit(1.56, 1.47)
fk9 = {L: table([(('液體' if L == 'zh' else 'Liquid'), (['水', '乙醇', '液體石蠟', '甘油'] if L == 'zh' else ['water', 'ethanol', 'paraffin', 'glycerine'])),
                 (('折射率' if L == 'zh' else 'Refractive index'), ['1.33', '1.36', '1.44', '1.47'])], cw=1.75, hw=3.0) for L in ('zh', 'en')}
sq(2, r'一名學生量得某透明液體與空氣界面的臨界角為 $43.0^\circ$。下表列出四種液體的折射率。',
   r'A student finds that the critical angle of the boundary between a transparent liquid and air is $43.0^\circ$. The table lists the refractive indices of four liquids.',
   [P(2, 3, r'求該液體的折射率。', r'Find the refractive index of the liquid.',
      r'$n=\dfrac{1}{\sin43.0^\circ}$ (1M)；$n=%s$ (1A)。' % sf(nk9, 3), r'$n=\dfrac{1}{\sin43.0^\circ}$ (1M); $n=%s$ (1A).' % sf(nk9, 3), '1M+1A'),
    P(1, 1, r'該液體最可能是哪一種？', r'Which liquid is it most likely to be?', r'甘油 (1)。', r'Glycerine (1).', '1A'),
    P(2, 3, r'把一塊折射率為 1.56 的玻璃浸在這液體中。求玻璃–液體界面的臨界角。', r'A glass block of refractive index 1.56 is immersed in this liquid. Find the critical angle of the glass–liquid boundary.',
      r'$1.56\sin C=1.47$ (1M)；$C=%s^\circ$ (1A)。' % sf(Ck9, 3), r'$1.56\sin C=1.47$ (1M); $C=%s^\circ$ (1A).' % sf(Ck9, 3), '1M+1A')],
   fig_zh=fk9['zh'], fig_en=fk9['en'])
assert sf(nk9, 3) == '1.47'

# k10 易：亞克力
Ck10 = crit(1.49)
sq(1, r'亞克力的折射率為 1.49。', r'The refractive index of acrylic is 1.49.',
   [P(2, 3, r'求亞克力–空氣界面的臨界角。', r'Find the critical angle of the acrylic–air boundary.',
      r'$\sin C=\dfrac{1}{1.49}$ (1M)；$C=%s^\circ$ (1A)。' % sf(Ck10, 3), r'$\sin C=\dfrac{1}{1.49}$ (1M); $C=%s^\circ$ (1A).' % sf(Ck10, 3), '1M+1A'),
    P(3, 4, r'亞克力內的三條光線射到亞克力–空氣界面，入射角分別為 (i) $30^\circ$、(ii) 剛好等於臨界角、(iii) $60^\circ$。分別描述光線在界面的情況。',
      r'Three rays in acrylic strike the acrylic–air boundary with angles of incidence of (i) $30^\circ$, (ii) exactly the critical angle and (iii) $60^\circ$. Describe what happens to each ray at the boundary.',
      r'(i) 折射進入空氣並偏離法線，另有弱反射 (1)；(ii) 折射光線沿界面前進，另有反射光線 (1)；(iii) 全內反射 (1)。',
      r'(i) refracts into the air, bending away from the normal, with weak reflection (1); (ii) the refracted ray travels along the boundary, with a reflected ray (1); (iii) total internal reflection (1).', '1+1+1')])

# =====================================================================
# 全內反射條件（tir）— S
# =====================================================================
T = 'tir'

r_s1 = asind(1.49 * sind(35))
s(1, 2, 3, r'亞克力（折射率 1.49）內一條光線以入射角 $35^\circ$ 射到亞克力–空氣界面。亞克力–空氣界面的臨界角為 $42.2^\circ$。光線會否發生全內反射？若否，求它射進空氣時的折射角。',
  r'A ray of light in acrylic (refractive index 1.49) strikes the acrylic–air boundary at an angle of incidence of $35^\circ$. The critical angle of the acrylic–air boundary is $42.2^\circ$. Is the ray totally internally reflected? If not, find its angle of refraction in air.',
  r'$35^\circ<42.2^\circ$，不會全內反射 (1)。$1.49\sin35^\circ=\sin r$，$r=%s^\circ$ (1)。' % sf(r_s1, 3),
  r'$35^\circ<42.2^\circ$, so no TIR (1). $1.49\sin35^\circ=\sin r$, $r=%s^\circ$ (1).' % sf(r_s1, 3))

s(1, 2, 2, r'一條光線在玻璃中以臨界角射到玻璃–空氣界面，臨界角為 $36.5^\circ$。求入射光線與反射光線之間的夾角，並寫出折射角。',
  r'A ray of light in glass strikes a glass–air boundary at the critical angle, which is $36.5^\circ$. Find the angle between the incident ray and the reflected ray, and state the angle of refraction.',
  r'夾角 $=2\times36.5^\circ=%s^\circ$ (1)；折射角 $=90^\circ$ (1)。' % sf(2 * 36.5, 3),
  r'Angle $=2\times36.5^\circ=%s^\circ$ (1); angle of refraction $=90^\circ$ (1).' % sf(2 * 36.5, 3))

C_s3 = asind(sind(28) / sind(45))
s(2, 3, 4, r'一條光線由介質 X 射進空氣，入射角為 $28^\circ$ 時折射角為 $45^\circ$。求 X–空氣界面的臨界角，並判斷光線以入射角 $45^\circ$ 由 X 射向空氣時會否發生全內反射。',
  r'A ray of light travels from medium X into air. When the angle of incidence is $28^\circ$, the angle of refraction is $45^\circ$. Find the critical angle of the X–air boundary and determine whether a ray travelling from X to air at an angle of incidence of $45^\circ$ is totally internally reflected.',
  r'$n_X=\dfrac{\sin45^\circ}{\sin28^\circ}$ (1M)；$\sin C=\dfrac{\sin28^\circ}{\sin45^\circ}$，$C=%s^\circ$ (1A)；$45^\circ>C$，會全內反射 (1)。' % sf(C_s3, 3),
  r'$n_X=\dfrac{\sin45^\circ}{\sin28^\circ}$ (1M); $\sin C=\dfrac{\sin28^\circ}{\sin45^\circ}$, $C=%s^\circ$ (1A); $45^\circ>C$, so TIR occurs (1).' % sf(C_s3, 3))

C_s4 = crit(1.62)
s(2, 2, 3, r'一條光線垂直射入一個直角等腰稜鏡的一條直角邊，然後以入射角 $45^\circ$ 射到斜面。稜鏡物料的折射率為 1.62。求稜鏡物料與空氣界面的臨界角，並說明光線在斜面會否發生全內反射。',
  r'A ray of light enters one of the shorter faces of a right-angled isosceles prism normally and then strikes the hypotenuse face at an angle of incidence of $45^\circ$. The refractive index of the prism material is 1.62. Find the critical angle of the material–air boundary and state whether the ray is totally internally reflected at the hypotenuse.',
  r'$\sin C=\dfrac{1}{1.62}$，$C=%s^\circ$ (1)；$45^\circ>C$，會全內反射 (1)。' % sf(C_s4, 3),
  r'$\sin C=\dfrac{1}{1.62}$, $C=%s^\circ$ (1); $45^\circ>C$, so TIR occurs (1).' % sf(C_s4, 3))

s(2, 2, 3, r'一個玻璃稜鏡 ABC 中，$\angle A=90^\circ$，$\angle C=40^\circ$。一條光線垂直射入 AB 面，在稜鏡內與 AC 平行前進，然後射到 BC 面。玻璃–空氣界面的臨界角為 $39.9^\circ$。求光線在 BC 面的入射角，並說明光線會否在 BC 面發生全內反射。',
  r'In a glass prism ABC, $\angle A=90^\circ$ and $\angle C=40^\circ$. A ray enters face AB normally, travels parallel to AC inside the prism and then strikes face BC. The critical angle of the glass–air boundary is $39.9^\circ$. Find the angle of incidence at BC and state whether the ray is totally internally reflected there.',
  r'光線與 BC 的夾角 $=40^\circ$，入射角 $=90^\circ-40^\circ=50^\circ$ (1)；$50^\circ>39.9^\circ$，會全內反射 (1)。',
  r'The ray makes $40^\circ$ with BC, so the angle of incidence $=90^\circ-40^\circ=50^\circ$ (1); $50^\circ>39.9^\circ$, so TIR occurs (1).')

s(2, 2, 3, r'泳池底部一盞燈發出的光線以入射角 $52^\circ$ 射到水面。水–空氣界面的臨界角為 $48.8^\circ$。說明光線在水面的情況，並求反射光線與水面之間的夾角。',
  r'A ray from a lamp at the bottom of a swimming pool strikes the water surface at an angle of incidence of $52^\circ$. The critical angle of the water–air boundary is $48.8^\circ$. State what happens to the ray at the surface and find the angle between the reflected ray and the water surface.',
  r'$52^\circ>48.8^\circ$，發生全內反射 (1)；夾角 $=90^\circ-52^\circ=38^\circ$ (1)。',
  r'$52^\circ>48.8^\circ$, so TIR occurs (1); angle $=90^\circ-52^\circ=38^\circ$ (1).')

r_s7 = asind(1.31 * sind(38))
assert 38 < crit(1.31)
s(1, 2, 3, r'冰塊（折射率 1.31）內一條光線以入射角 $38^\circ$ 射到冰–空氣界面。求光線射進空氣時的折射角。',
  r'A ray of light in a block of ice (refractive index 1.31) strikes the ice–air boundary at an angle of incidence of $38^\circ$. Find the angle of refraction when the ray enters the air.',
  r'$1.31\sin38^\circ=\sin r$ (1M)；$r=%s^\circ$ (1A)。' % sf(r_s7, 3),
  r'$1.31\sin38^\circ=\sin r$ (1M); $r=%s^\circ$ (1A).' % sf(r_s7, 3))

i_s8 = asind(1 / 1.60)
assert i_s8 < crit(1.60, 1.44)
s(3, 3, 5, r'一塊玻璃（折射率 1.60）上面有一層液體石蠟（折射率 1.44），石蠟上方是空氣，各界面互相平行。玻璃內的光線射到玻璃–石蠟界面。若要光線最後能由石蠟射進空氣，光線在玻璃–石蠟界面的入射角最大可以是多少？',
  r'A layer of liquid paraffin (refractive index 1.44) lies on a glass block (refractive index 1.60), with air above the paraffin; all boundaries are parallel. Rays of light in the glass strike the glass–paraffin boundary. What is the maximum angle of incidence at the glass–paraffin boundary for which the light can finally pass from the paraffin into the air?',
  r'在平行界面上 $n\sin\theta$ 保持不變：$1.60\sin i=1.44\sin r=1\times\sin\theta_\text{空氣}$ (1M)；光要射進空氣，須 $\sin\theta_\text{空氣}\leq1$，即 $1.60\sin i\leq1$ (1M)；$i\leq%s^\circ$（此角小於玻璃–石蠟界面的臨界角 $%s^\circ$，光可進入石蠟）(1A)。' % (sf(i_s8, 3), sf(crit(1.60, 1.44), 3)),
  r'$n\sin\theta$ is the same at parallel boundaries: $1.60\sin i=1.44\sin r=1\times\sin\theta_\text{air}$ (1M); for light to enter the air, $\sin\theta_\text{air}\leq1$, i.e. $1.60\sin i\leq1$ (1M); $i\leq%s^\circ$ (this is smaller than the critical angle $%s^\circ$ of the glass–paraffin boundary, so the light can enter the paraffin) (1A).' % (sf(i_s8, 3), sf(crit(1.60, 1.44), 3)))

r_s9 = asind(sind(30) / 1.56); i_s9 = 60 - r_s9
assert i_s9 > crit(1.56)
s(3, 3, 5, r'一條光線在空氣中以入射角 $30^\circ$ 射到等邊玻璃三稜鏡的第一面，折射後射到第二面。玻璃的折射率為 1.56。已知光線在第二面的入射角 $=60^\circ-r$（$r$ 為在第一面的折射角）。求光線在第二面的入射角，並判斷光線會否在第二面發生全內反射。',
  r'A ray of light in air strikes the first face of an equilateral glass prism at an angle of incidence of $30^\circ$, refracts and then strikes the second face. The refractive index of the glass is 1.56. Given that the angle of incidence at the second face $=60^\circ-r$ ($r$ being the angle of refraction at the first face), find the angle of incidence at the second face and determine whether the ray is totally internally reflected there.',
  r'$\sin30^\circ=1.56\sin r$，$r=%s^\circ$ (1)；第二面入射角 $=60^\circ-%s^\circ=%s^\circ$ (1)；$C=\sin^{-1}\dfrac{1}{1.56}=%s^\circ<%s^\circ$，會全內反射 (1)。' % (sf(r_s9, 3), sf(r_s9, 3), sf(i_s9, 3), sf(crit(1.56), 3), sf(i_s9, 3)),
  r'$\sin30^\circ=1.56\sin r$, $r=%s^\circ$ (1); angle at the second face $=60^\circ-%s^\circ=%s^\circ$ (1); $C=\sin^{-1}\dfrac{1}{1.56}=%s^\circ<%s^\circ$, so TIR occurs (1).' % (sf(r_s9, 3), sf(r_s9, 3), sf(i_s9, 3), sf(crit(1.56), 3), sf(i_s9, 3)))

s(1, 2, 3, r'光纖纖芯內一條光線以入射角 $76^\circ$ 射到纖芯–包層界面。纖芯–包層界面的臨界角為 $70.5^\circ$。光線會否發生全內反射？求光線與光纖軸之間的夾角。',
  r'A ray in the core of an optical fibre strikes the core–cladding boundary at an angle of incidence of $76^\circ$. The critical angle of the core–cladding boundary is $70.5^\circ$. Is the ray totally internally reflected? Find the angle between the ray and the fibre axis.',
  r'$76^\circ>70.5^\circ$，會全內反射 (1)；夾角 $=90^\circ-76^\circ=14^\circ$ (1)。',
  r'$76^\circ>70.5^\circ$, so TIR occurs (1); angle $=90^\circ-76^\circ=14^\circ$ (1).')

n_s11 = sind(51.2) / sind(30); C_s11 = crit(n_s11)
s(2, 3, 4, r'一名學生把光線沿半徑射向半圓形玻璃塊的圓心。入射角為 $30^\circ$ 時，射進空氣的折射角為 $51.2^\circ$。求玻璃的折射率及玻璃–空氣界面的臨界角，並說明入射角為 $45^\circ$ 時光線的情況。',
  r'A student directs a ray along a radius towards the centre of a semicircular glass block. When the angle of incidence is $30^\circ$, the angle of refraction in air is $51.2^\circ$. Find the refractive index of the glass and the critical angle of the glass–air boundary, and state what happens to the ray when the angle of incidence is $45^\circ$.',
  r'$n=\dfrac{\sin51.2^\circ}{\sin30^\circ}=%s$ (1)；$\sin C=\dfrac{1}{n}$，$C=%s^\circ$ (1)；$45^\circ>C$，發生全內反射 (1)。' % (sf(n_s11, 3), sf(C_s11, 3)),
  r'$n=\dfrac{\sin51.2^\circ}{\sin30^\circ}=%s$ (1); $\sin C=\dfrac{1}{n}$, $C=%s^\circ$ (1); $45^\circ>C$, so TIR occurs (1).' % (sf(n_s11, 3), sf(C_s11, 3)))

_, ev_s12 = _block('zh', 50, n=1.49, stop=9, y0=0.6)
r_s12, i_s12 = ev_s12[0][4], ev_s12[1][2]
assert ev_s12[1][3] == 'tir' and ev_s12[1][0] == 2
s(3, 3, 5, r'一條光線在空氣中以入射角 $50^\circ$ 射到長方亞克力塊的左側面，折射後射到頂面。亞克力的折射率為 1.49。求光線在頂面的入射角，並判斷光線會否在頂面發生全內反射。',
  r'A ray of light in air strikes the left face of a rectangular acrylic block at an angle of incidence of $50^\circ$. It refracts and then strikes the top face. The refractive index of acrylic is 1.49. Find the angle of incidence at the top face and determine whether the ray is totally internally reflected there.',
  r'$\sin50^\circ=1.49\sin r$，$r=%s^\circ$ (1)；頂面入射角 $=90^\circ-%s^\circ=%s^\circ$ (1)；$C=\sin^{-1}\dfrac{1}{1.49}=%s^\circ$，$%s^\circ>C$，會全內反射 (1)。' % (sf(r_s12, 3), sf(r_s12, 3), sf(i_s12, 3), sf(crit(1.49), 3), sf(i_s12, 3)),
  r'$\sin50^\circ=1.49\sin r$, $r=%s^\circ$ (1); angle at the top face $=90^\circ-%s^\circ=%s^\circ$ (1); $C=\sin^{-1}\dfrac{1}{1.49}=%s^\circ$ and $%s^\circ>C$, so TIR occurs (1).' % (sf(r_s12, 3), sf(r_s12, 3), sf(i_s12, 3), sf(crit(1.49), 3), sf(i_s12, 3)))

C_s13 = crit(1.56, 1.33)
s(2, 2, 3, r'玻璃（折射率 1.56）中的一條光線以入射角 $62^\circ$ 射到玻璃–水界面。水的折射率為 1.33。求玻璃–水界面的臨界角，並說明光線會否發生全內反射。',
  r'A ray of light in glass (refractive index 1.56) strikes a glass–water boundary at an angle of incidence of $62^\circ$. The refractive index of water is 1.33. Find the critical angle of the glass–water boundary and state whether the ray is totally internally reflected.',
  r'$1.56\sin C=1.33$，$C=%s^\circ$ (1)；$62^\circ>C$，會全內反射 (1)。' % sf(C_s13, 3),
  r'$1.56\sin C=1.33$, $C=%s^\circ$ (1); $62^\circ>C$, so TIR occurs (1).' % sf(C_s13, 3))
assert C_s13 < 62

# =====================================================================
# 臨界角（crit）— S
# =====================================================================
T = 'crit'

s(1, 2, 3, r'藍寶石的折射率為 1.77。求藍寶石–空氣界面的臨界角。', r'The refractive index of sapphire is 1.77. Find the critical angle of the sapphire–air boundary.',
  r'$\sin C=\dfrac{1}{1.77}$ (1M)；$C=%s^\circ$ (1A)。' % sf(crit(1.77), 3), r'$\sin C=\dfrac{1}{1.77}$ (1M); $C=%s^\circ$ (1A).' % sf(crit(1.77), 3))

s(1, 2, 3, r'某寶石與空氣界面的臨界角為 $25.5^\circ$。求寶石的折射率。', r'The critical angle of the boundary between a gemstone and air is $25.5^\circ$. Find the refractive index of the gemstone.',
  r'$n=\dfrac{1}{\sin25.5^\circ}$ (1M)；$n=%s$ (1A)。' % sf(1 / sind(25.5), 3), r'$n=\dfrac{1}{\sin25.5^\circ}$ (1M); $n=%s$ (1A).' % sf(1 / sind(25.5), 3))

n_k3 = 3e8 / 2.05e8
s(2, 3, 4, r'光在某種透明塑膠中的速率為 $2.05\times10^8$ m s$^{-1}$。求塑膠–空氣界面的臨界角。（光在空氣中的速率 $=3.00\times10^8$ m s$^{-1}$）',
  r'The speed of light in a transparent plastic is $2.05\times10^8$ m s$^{-1}$. Find the critical angle of the plastic–air boundary. (Speed of light in air $=3.00\times10^8$ m s$^{-1}$)',
  r'$n=\dfrac{3.00\times10^8}{2.05\times10^8}=%s$ (1)；$\sin C=\dfrac{1}{n}=\dfrac{2.05}{3.00}$ (1M)；$C=%s^\circ$ (1A)。' % (sf(n_k3, 3), sf(crit(n_k3), 3)),
  r'$n=\dfrac{3.00\times10^8}{2.05\times10^8}=%s$ (1); $\sin C=\dfrac{1}{n}=\dfrac{2.05}{3.00}$ (1M); $C=%s^\circ$ (1A).' % (sf(n_k3, 3), sf(crit(n_k3), 3)))

s(2, 2, 3, r'一塊玻璃（折射率 1.60）浸在油（折射率 1.42）中。求玻璃–油界面的臨界角。', r'A glass block (refractive index 1.60) is immersed in oil (refractive index 1.42). Find the critical angle of the glass–oil boundary.',
  r'$1.60\sin C=1.42\sin90^\circ$ (1M)；$C=%s^\circ$ (1A)。' % sf(crit(1.60, 1.42), 3), r'$1.60\sin C=1.42\sin90^\circ$ (1M); $C=%s^\circ$ (1A).' % sf(crit(1.60, 1.42), 3))

C_k5 = 79.8 / 2
s(2, 3, 4, r'一條光線在某透明物料中以臨界角射到物料–空氣界面，入射光線與反射光線之間的夾角為 $79.8^\circ$。求臨界角及物料的折射率。',
  r'A ray of light in a transparent material strikes the material–air boundary at the critical angle. The angle between the incident ray and the reflected ray is $79.8^\circ$. Find the critical angle and the refractive index of the material.',
  r'$C=\dfrac{79.8^\circ}{2}=%s^\circ$ (1)；$n=\dfrac{1}{\sin%s^\circ}$ (1M)；$n=%s$ (1A)。' % (sf(C_k5, 3), sf(C_k5, 3), sf(1 / sind(C_k5), 3)),
  r'$C=\dfrac{79.8^\circ}{2}=%s^\circ$ (1); $n=\dfrac{1}{\sin%s^\circ}$ (1M); $n=%s$ (1A).' % (sf(C_k5, 3), sf(C_k5, 3), sf(1 / sind(C_k5), 3)))

n_k6 = 1.55 * sind(75)
s(3, 2, 3, r'一條光纖的纖芯折射率為 1.55，纖芯–包層界面的臨界角為 $75^\circ$。求包層的折射率。', r'The core of an optical fibre has a refractive index of 1.55 and the critical angle of the core–cladding boundary is $75^\circ$. Find the refractive index of the cladding.',
  r'$1.55\sin75^\circ=n_{\text{包層}}\sin90^\circ$ (1M)；$n_{\text{包層}}=%s$ (1A)。' % sf(n_k6, 3), r'$1.55\sin75^\circ=n_{\text{cladding}}\sin90^\circ$ (1M); $n_{\text{cladding}}=%s$ (1A).' % sf(n_k6, 3))

ratio_k7 = sind(37) / sind(46)
s(2, 3, 4, r'物料 X 和物料 Y 與空氣界面的臨界角分別為 $37^\circ$ 和 $46^\circ$。求光在 X 中的速率與光在 Y 中的速率之比 $\dfrac{v_X}{v_Y}$。',
  r'The critical angles of the boundaries of materials X and Y with air are $37^\circ$ and $46^\circ$ respectively. Find the ratio of the speed of light in X to that in Y, $\dfrac{v_X}{v_Y}$.',
  r'$\sin C=\dfrac{1}{n}=\dfrac{v}{c}$ (1M)；$\dfrac{v_X}{v_Y}=\dfrac{\sin37^\circ}{\sin46^\circ}$ (1M)；$=%s$ (1A)。' % sf(ratio_k7, 3),
  r'$\sin C=\dfrac{1}{n}=\dfrac{v}{c}$ (1M); $\dfrac{v_X}{v_Y}=\dfrac{\sin37^\circ}{\sin46^\circ}$ (1M); $=%s$ (1A).' % sf(ratio_k7, 3))


# =====================================================================
def _selfcheck():
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    tk = Counter((q['topic'], q['kind']) for q in Q)
    assert tk == {('tir', 'MC'): 33, ('tir', 'SQ'): 20, ('tir', 'S'): 13, ('crit', 'MC'): 17, ('crit', 'SQ'): 10, ('crit', 'S'): 7}, tk
    for opts, cor, let in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    for q in Q:
        assert q['topic'] in TOPICS and q['diff'] in (1, 2, 3)
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert q['marks'] in (2, 3)
    dif = Counter(q['diff'] for q in Q)
    assert 25 <= dif[1] <= 35 and 45 <= dif[2] <= 55 and 15 <= dif[3] <= 25, dif
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(11 <= v <= 14 for v in ans.values()), ans
    nfig = sum(1 for q in Q if 'fig' in q or 'fig_zh' in q)
    sqfig = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q))
    assert sqfig >= 15, sqfig
    return kinds, dif, ans, nfig, sqfig


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
