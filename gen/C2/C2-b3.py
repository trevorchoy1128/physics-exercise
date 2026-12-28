# C2 新題 批次 C2-b3：折射率與光速（index）、斯涅耳定律（snell）、量度折射率的實驗（exp）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {'index': {'zh': '折射率與光速', 'en': 'Refractive index and speed of light'},
          'snell': {'zh': '斯涅耳定律', 'en': "Snell's law"},
          'exp': {'zh': '量度折射率的實驗', 'en': 'Measuring refractive index'}}

c = 3.0e8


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


def dp(x, n=1):
    from decimal import Decimal, ROUND_HALF_UP
    x = float('%.12g' % x)
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def sci(x, n=3):
    """科學記數 a\\times10^{b}（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def sp(x, n=3):
    """光速字串。"""
    return r'$%s$ m s$^{-1}$' % sci(x, n)


class F1(float):
    """計算所得的角（顯示一位小數）。"""
    pass


def ang(x):
    if isinstance(x, F1):
        return dp(x, 1)
    if abs(x - round(x)) < 1e-9:
        return '%d' % round(x)
    return dp(x, 1)


def dg(x):
    return r'$%s^\circ$' % ang(x)


def A1(x):
    """角度取一位小數（數值）。"""
    return F1(float(dp(x, 1)))


R_ = math.radians
D_ = math.degrees
sn = lambda a: math.sin(R_(a))
cs = lambda a: math.cos(R_(a))
asn = lambda x: D_(math.asin(x))

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def tx(x, L):
    return (x[0] if L == 'zh' else x[1]) if isinstance(x, tuple) else x


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def arc(cx, cy, a1, a2, r, lab=None, lr=None):
    s = r'\draw (%.3f,%.3f) ++(%.2f:%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (cx, cy, a1, r, a1, a2, r)
    if lab:
        m = (a1 + a2) / 2
        lr = lr or (r + 0.38 if abs(a2 - a1) >= 35 else r + 0.62)
        s += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (cx + lr * cs(m), cy + lr * sn(m), lab)
    return s


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def bnd(L, at, ab, top, bot, la=None, lb=None, up=False, st_=None, sb=None, refl=False, R=2.2, W=3.3, H=2.3):
    """水平界面。at、ab：上、下介質中光線與法線的夾角。up=True：光由下而上。
    la、lb：上、下角標籤；st_、sb：光線與界面夾角的標籤。refl：畫反射光線。"""
    b = PIC + r'\fill[gray!14] (%.2f,%.2f) rectangle (%.2f,0);' % (-W, -H, W)
    b += r'\draw[thick] (%.2f,0) -- (%.2f,0);' % (-W, W)
    b += r'\draw[dashed] (0,%.2f) -- (0,%.2f);' % (H, -H)
    b += r'\node[above left,inner sep=3pt] at (%.2f,0) {%s};' % (W, tx(top, L))
    b += r'\node[below left,inner sep=3pt] at (%.2f,0) {%s};' % (W, tx(bot, L))
    if not up:
        b += ray(-R * sn(at), R * cs(at), 0, 0) + ray(0, 0, R * sn(ab), -R * cs(ab))
        if refl:
            b += ray(0, 0, R * sn(at), R * cs(at), 'thick')
        if la:
            b += arc(0, 0, 90, 90 + at, 0.75, tx(la, L))
        if lb:
            b += arc(0, 0, -90, -90 + ab, 0.75, tx(lb, L))
        if st_:
            b += arc(0, 0, 90 + at, 180, 1.25, tx(st_, L), 1.25 + 0.42)
        if sb:
            b += arc(0, 0, -90 + ab, 0, 1.25, tx(sb, L), 1.25 + 0.42)
    else:
        b += ray(-R * sn(ab), -R * cs(ab), 0, 0) + ray(0, 0, R * sn(at), R * cs(at))
        if refl:
            b += ray(0, 0, R * sn(ab), -R * cs(ab), 'thick')
        if lb:
            b += arc(0, 0, -90 - ab, -90, 0.75, tx(lb, L))
        if la:
            b += arc(0, 0, 90 - at, 90, 0.75, tx(la, L))
        if st_:
            b += arc(0, 0, 0, 90 - at, 1.25, tx(st_, L), 1.25 + 0.42)
        if sb:
            b += arc(0, 0, 180, 270 - ab, 1.25, tx(sb, L), 1.25 + 0.42)
    return b + END


def layers(L, labs, angs, alab=None, h=1.3, top=1.7, bot=1.7):
    """多層平行介質，光由上而下。labs：各區名稱；angs：各區光線與法線夾角；alab：各區角標籤。"""
    n = len(labs)
    ys = [0.0]
    for k in range(1, n - 1):
        ys.append(ys[-1] - h)
    xs = [0.0]
    for k in range(1, n - 1):
        xs.append(xs[-1] + h * math.tan(R_(angs[k])))
    x0 = -top * math.tan(R_(angs[0]))
    xe = xs[-1] + bot * math.tan(R_(angs[-1]))
    XL, XR = min(x0, 0) - 0.6, max(xe, xs[-1]) + 3.0
    yb = ys[-1] - bot
    shades = ['white', 'gray!10', 'gray!22', 'gray!34', 'gray!16']
    b = PIC
    yt = top
    for k in range(n):
        y1 = top if k == 0 else ys[k - 1]
        y2 = ys[k] if k < n - 1 else yb
        if shades[k] != 'white':
            b += r'\fill[%s] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (shades[k], XL, y2, XR, y1)
        b += r'\node[left,inner sep=3pt] at (%.2f,%.2f) {%s};' % (XR, (y1 + y2) / 2, tx(labs[k], L))
    for k in range(n - 1):
        b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (XL, ys[k], XR, ys[k])
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (xs[k], ys[k] + 1.0, xs[k], ys[k] - 1.0)
    b += ray(x0, top, xs[0], ys[0])
    for k in range(1, n - 1):
        b += ray(xs[k - 1], ys[k - 1], xs[k], ys[k])
    b += ray(xs[-1], ys[-1], xe, yb)
    alab = alab or [None] * n
    for k in range(n):
        if not alab[k]:
            continue
        if k == 0:
            b += arc(xs[0], ys[0], 90, 90 + angs[0], 0.7, tx(alab[0], L))
        else:
            b += arc(xs[k - 1], ys[k - 1], -90, -90 + angs[k], 0.7, tx(alab[k], L))
    return b + END


def grid_graph(nx, ny, xper, yper, xlab, ylab, pts=(), lines=(), xfmt='%.1f', yfmt='%.1f', xev=1, yev=1, mark='x'):
    """DSE 圖紙：1 cm 大格、0.2 cm 小格（正方形）。lines：[((x1,y1),(x2,y2),標籤或 None)]。"""
    b = r'\begin{tikzpicture}[font=\small]'
    b += r'\draw[step=0.2,gray!35,very thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[step=1,gray!80,thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.1f,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.1f);' % (nx + 0.6, ny + 0.6)
    for i in range(0, nx + 1, xev):
        b += r'\draw (%d,0) -- (%d,-0.1) node[below,font=\scriptsize] {%s};' % (i, i, xfmt % (i * xper))
    for j in range(0, ny + 1, yev):
        if j == 0:
            continue
        b += r'\draw (0,%d) -- (-0.1,%d) node[left,font=\scriptsize] {%s};' % (j, j, yfmt % (j * yper))
    b += r'\node[below] at (%.1f,-0.55) {%s};' % (nx / 2, xlab)
    b += r'\node[above right] at (0,%.1f) {%s};' % (ny + 0.6, ylab)
    for x, y in pts:
        X, Y = x / xper, y / yper
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.12,0.12) (%.3f,%.3f) -- ++(-0.12,0.12) (%.3f,%.3f) -- ++(0.12,-0.12) (%.3f,%.3f) -- ++(-0.12,-0.12);' % ((X, Y) * 4)
    for (x1, y1), (x2, y2), lab in lines:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xper, y1 / yper, x2 / xper, y2 / yper)
        if lab:
            b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x2 / xper, y2 / yper, lab)
    return b + r'\end{tikzpicture}'


def tab(rows, spec=None):
    spec = spec or '|' + 'c|' * len(rows[0])
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r_ in rows:
        s += ' & '.join(r_) + r'\\\hline '
    return s + r'\end{tabular}}'


def prism60(L, i, n, lab_i=True, lab_e=None):
    """等邊三角形稜鏡，光由左面射入、右面射出。"""
    A, B, C = (0, 0), (4.4, 0), (2.2, 2.2 * math.sqrt(3))
    P = (A[0] + 0.5 * (C[0] - A[0]), A[1] + 0.5 * (C[1] - A[1]))
    r1 = asn(sn(i) / n)
    din, dinside = -30 + i, -30 + r1
    # 與 BC 交點
    ux, uy = cs(dinside), sn(dinside)
    # BC: B + t (C-B)
    ex, ey = C[0] - B[0], C[1] - B[1]
    det = ux * (-ey) - uy * (-ex)
    s_ = ((B[0] - P[0]) * (-ey) - (B[1] - P[1]) * (-ex)) / det
    Q = (P[0] + s_ * ux, P[1] + s_ * uy)
    r2 = 60 - r1
    e = asn(n * sn(r2))
    dout = 30 - e
    b = PIC + r'\fill[gray!14] (0,0) -- (4.4,0) -- (2.2,%.3f) -- cycle; \draw[thick] (0,0) -- (4.4,0) -- (2.2,%.3f) -- cycle;' % (C[1], C[1])
    b += r'\node[below] at (2.2,0) {%s};' % tx(('玻璃（$n=%s$）' % sf(n), 'glass ($n=%s$)' % sf(n)), L)
    b += r'\node at (2.2,%.3f) {$60^\circ$};' % (C[1] - 0.75)
    Lr = 2.3
    b += ray(P[0] - Lr * cs(din), P[1] - Lr * sn(din), P[0], P[1])
    b += ray(P[0], P[1], Q[0], Q[1])
    b += ray(Q[0], Q[1], Q[0] + Lr * cs(dout), Q[1] + Lr * sn(dout))
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (P[0] - 1.2 * cs(150), P[1] - 1.2 * sn(150), P[0] + 1.2 * cs(150), P[1] + 1.2 * sn(150))
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (Q[0] - 1.2 * cs(30), Q[1] - 1.2 * sn(30), Q[0] + 1.2 * cs(30), Q[1] + 1.2 * sn(30))
    if lab_i:
        b += arc(P[0], P[1], 150, 180 + din, 0.75, r'$%s^\circ$' % ang(i), 1.2)
    if lab_e:
        b += arc(Q[0], Q[1], dout, 30, 0.75, lab_e, 1.15)
    return b + END, e


def prism_rt(L, n):
    """直角稜鏡：B 為直角（左下），C 角 60°（右下），A（上）30°。光線水平射入 AB。"""
    a, hgt = 2.6, 2.6 * math.sqrt(3)
    yb = 1.2
    xq = a - yb / math.sqrt(3)  # AC 上 y=yb 的點
    e = asn(n * sn(30))
    dout = 30 - e
    b = PIC + r'\fill[gray!14] (0,0) -- (%.3f,0) -- (0,%.3f) -- cycle; \draw[thick] (0,0) -- (%.3f,0) -- (0,%.3f) -- cycle;' % (a, hgt, a, hgt)
    b += r'\draw (0,0.3) -- (0.3,0.3) -- (0.3,0);'
    b += r'\node[below left] at (0,0) {B}; \node[below right] at (%.3f,0) {C}; \node[above] at (0,%.3f) {A};' % (a, hgt)
    b += r'\node at (%.3f,0.28) {$60^\circ$};' % (a - 0.75)
    b += ray(-2.2, yb, 0, yb) + ray(0, yb, xq, yb)
    b += ray(xq, yb, xq + 2.4 * cs(dout), yb + 2.4 * sn(dout))
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (xq - 1.1 * cs(30), yb - 1.1 * sn(30), xq + 1.4 * cs(30), yb + 1.4 * sn(30))
    b += r'\node[below,font=\footnotesize] at (%.3f,-0.35) {%s};' % (a / 2 + 0.3, tx(('玻璃（$n=%s$）' % sf(n), 'glass ($n=%s$)' % sf(n)), L))
    return b + END, e


def circle_fig(L, i, r, lab_am, lab_bn, Rr=2.4):
    b = PIC + r'\fill[gray!14] (-3.2,-2.9) rectangle (3.2,0); \draw[thick] (-3.2,0) -- (3.2,0);'
    b += r'\draw[dashed] (0,2.9) -- (0,-2.9);'
    b += r'\draw[gray] (0,0) circle (%.2f);' % Rr
    Ax, Ay = -Rr * sn(i), Rr * cs(i)
    Bx, By = Rr * sn(r), -Rr * cs(r)
    b += ray(-2.9 * sn(i), 2.9 * cs(i), 0, 0) + ray(0, 0, 2.9 * sn(r), -2.9 * cs(r))
    b += r'\draw (%.3f,%.3f) -- (0,%.3f); \draw (%.3f,%.3f) -- (0,%.3f);' % (Ax, Ay, Ay, Bx, By, By)
    b += r'\draw (0,%.3f) -- ++(-0.18,0) -- ++(0,-0.18); \draw (0,%.3f) -- ++(0.18,0) -- ++(0,0.18);' % (Ay, By)
    b += r'\fill (%.3f,%.3f) circle (1.4pt); \fill (%.3f,%.3f) circle (1.4pt);' % (Ax, Ay, Bx, By)
    b += r'\node[left] at (%.3f,%.3f) {A}; \node[right] at (%.3f,%.3f) {B};' % (Ax, Ay, Bx, By)
    b += r'\node[right] at (0,%.3f) {M}; \node[left] at (0,%.3f) {N}; \node[below left] at (0,0) {O};' % (Ay, By)
    b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (Ax / 2, Ay, lab_am)
    b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (Bx / 2, By, lab_bn)
    b += r'\node[above left,inner sep=3pt] at (3.2,0) {%s}; \node[below left,inner sep=3pt] at (3.2,-2.2) {%s};' % (tx(('空氣', 'air'), L), tx(('玻璃', 'glass'), L))
    return b + END


def semi_fig(L, th, ph, lab_th, lab_ph, mat=('玻璃', 'glass')):
    """半圓形塊，平面向上，O 為圓心。光由下左沿半徑射向 O，在 O 折射入空氣。"""
    Rr = 2.2
    b = PIC + r'\fill[gray!14] (-%.2f,0) arc[start angle=180,end angle=360,radius=%.2f] -- cycle;' % (Rr, Rr)
    b += r'\draw[thick] (-%.2f,0) arc[start angle=180,end angle=360,radius=%.2f] -- cycle;' % (Rr, Rr)
    b += r'\draw[dashed] (0,2.3) -- (0,-2.5);'
    sx, sy = -3.3 * sn(th), -3.3 * cs(th)
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\draw[thick,fill=white] (-0.6,-0.25) rectangle (0.6,0.25);\end{scope}' % (sx, sy, 90 - th)
    b += r'\node[left,inner sep=8pt] at (%.3f,%.3f) {%s};' % (sx - 0.3, sy, tx(('光線箱', 'ray box'), L))
    b += ray(sx + 0.6 * sn(th), sy + 0.6 * cs(th), -Rr * sn(th), -Rr * cs(th))
    b += ray(-Rr * sn(th), -Rr * cs(th), 0, 0)
    b += ray(0, 0, 2.3 * sn(ph), 2.3 * cs(ph))
    b += arc(0, 0, -90 - th, -90, 0.8, lab_th)
    b += arc(0, 0, 90 - ph, 90, 0.8, lab_ph)
    b += r'\node[below right,inner sep=2pt] at (0,0) {O};'
    b += r'\node[above left,inner sep=3pt] at (3.3,0) {%s};' % tx(('空氣', 'air'), L)
    b += r'\node at (1.2,-1.1) {%s};' % tx(mat, L)
    b += r'\draw (-3.3,0) -- (3.3,0);'
    return b + END


def block_fig(L, i, n, pins=False, labs=True, Wb=4.4, Hb=2.4):
    """長方形玻璃塊（俯視），光由上面射入，下面射出。"""
    r = asn(sn(i) / n)
    x1 = 1.3
    x2 = x1 + Hb * math.tan(R_(r))
    b = PIC + r'\fill[gray!14] (0,0) rectangle (%.2f,%.2f); \draw[thick] (0,0) rectangle (%.2f,%.2f);' % (Wb, Hb, Wb, Hb)
    Lr = 2.2
    sx, sy = x1 - Lr * sn(i), Hb + Lr * cs(i)
    ex, ey = x2 + Lr * sn(i), -Lr * cs(i)
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, Hb + 1.2, x1, Hb - 1.0)
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x2, 1.0, x2, -1.2)
    if pins:
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (sx, sy, x1, Hb)
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x2, 0, ex, ey)
        for k, f in ((1, 0.78), (2, 0.35)):
            px, py = x1 - Lr * f * sn(i), Hb + Lr * f * cs(i)
            b += r'\fill (%.3f,%.3f) circle (2pt); \node[left,inner sep=4pt] at (%.3f,%.3f) {P$_%d$};' % (px, py, px, py, k)
        for k, f in ((3, 0.35), (4, 0.78)):
            px, py = x2 + Lr * f * sn(i), -Lr * f * cs(i)
            b += r'\fill (%.3f,%.3f) circle (2pt); \node[right,inner sep=4pt] at (%.3f,%.3f) {P$_%d$};' % (px, py, px, py, k)
        b += r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {X}; \node[below left,inner sep=2pt] at (%.3f,0) {Y};' % (x1, Hb, x2)
    else:
        b += ray(sx, sy, x1, Hb) + ray(x1, Hb, x2, 0) + ray(x2, 0, ex, ey)
        if labs:
            b += arc(x1, Hb, 90, 90 + i, 0.75, r'$%s^\circ$' % ang(i))
    b += r'\node[left,inner sep=3pt] at (%.2f,%.2f) {%s};' % (Wb - 0.1, Hb / 2, tx(('玻璃塊', 'glass block'), L))
    return b + END


# ---------------- 題目 helper ----------------
T = 'index'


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
        d['_chk'] = correct[0] if isinstance(correct, tuple) else correct
        d['_chk_en'] = correct[1] if isinstance(correct, tuple) else correct
    else:
        d['opts'] = opts
        d['_chk'] = correct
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
CK = []   # (計算值, 期望) 數值重算


# =====================================================================
# 折射率與光速（index）
# =====================================================================
T = 'index'

# I1 藍寶石光速
n1 = 1.77
v1 = c / n1
Q.append(mc(1, r'藍寶石的折射率為 %s。光在藍寶石中的速率是多少？（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）' % sf(n1),
            r'The refractive index of sapphire is %s. What is the speed of light in sapphire? (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)' % sf(n1),
            sp(v1), [sp(c * n1), sp(c * (n1 - 1)), sp(n1 * 1e8)], 'A',
            r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{%s}=%s$ m s$^{-1}$。B：把 $c$ 乘以 $n$；C：用 $c(n-1)$；D：把折射率的數值誤當作光速。' % (sf(n1), sci(v1)),
            r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{%s}=%s$ m s$^{-1}$. B: multiplies $c$ by $n$; C: uses $c(n-1)$; D: takes the value of $n$ as the speed.' % (sf(n1), sci(v1))))
CK.append((float(sf(v1)), 1.69e8))

# I2 液體折射率（由光速）
v2 = 2.17e8
n2 = c / v2
Q.append(mc(1, r'光在某液體中的速率為 $%s$ m s$^{-1}$。該液體的折射率是多少？（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）' % sci(v2),
            r'The speed of light in a certain liquid is $%s$ m s$^{-1}$. What is the refractive index of the liquid? (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)' % sci(v2),
            sf(n2), [sf(v2 / c), sf((c - v2) / 1e8), sf(v2 / 1e8)], 'B',
            r'$n=\dfrac{c}{v}=\dfrac{3.00}{%s}=%s$。A：用 $\dfrac{v}{c}$（折射率不可小於 1）；C：把兩個光速相減 $3.00-%s=%s$（得出小於 1）；D：把光速的數值 %s 誤當作折射率。' % (sf(v2 / 1e8), sf(n2), sf(v2 / 1e8), sf((c - v2) / 1e8, 2), sf(v2 / 1e8)),
            r'$n=\dfrac{c}{v}=\dfrac{3.00}{%s}=%s$. A: uses $\dfrac{v}{c}$ (a refractive index cannot be less than 1); C: subtracts the speeds, $3.00-%s=%s$ (less than 1); D: takes the number %s in the speed as the refractive index.' % (sf(v2 / 1e8), sf(n2), sf(v2 / 1e8), sf((c - v2) / 1e8, 2), sf(v2 / 1e8))))
CK.append((float(sf(n2)), 1.38))

# I3 垂直射入
Q.append(mc(2, r'一束單色光沿法線（垂直界面）由空氣射入水中。下列哪些量在光進入水後保持不變？\\(1) 光的頻率\\(2) 光的行進方向\\(3) 光的波長',
            r'A beam of monochromatic light travels from air into water along the normal (perpendicular to the boundary). Which of the following quantities remain unchanged after the light enters the water?\\(1) the frequency of the light\\(2) the direction of travel of the light\\(3) the wavelength of the light',
            st('12'), [st('1'), st('3'), st('123')], 'C',
            r'頻率由光源決定，折射時不變：(1) 正確。沿法線射入時入射角為 0，折射角亦為 0，方向不變：(2) 正確。光在水中減速，頻率不變，故波長變短：(3) 錯誤。A 漏了垂直入射不偏折；B、D 誤以為波長不變。',
            r'Frequency is fixed by the source and does not change on refraction: (1) is correct. Along the normal the angles of incidence and refraction are both 0, so the direction is unchanged: (2) is correct. Light slows down in water with the same frequency, so its wavelength decreases: (3) is incorrect. A misses that light along the normal is not bent; B and D wrongly think the wavelength is unchanged.'))

# I4 水到 X
nw = 1.33
vw4, vx4 = 2.25e8, 1.85e8
nx4 = nw * vw4 / vx4
Q.append(mc(2, r'光由水射入透明物料 X 時，光速由 $2.25\times10^{8}$ m s$^{-1}$ 減至 $1.85\times10^{8}$ m s$^{-1}$。已知水的折射率為 1.33，求 X 的折射率。',
            r'When light travels from water into a transparent material X, its speed decreases from $2.25\times10^{8}$ m s$^{-1}$ to $1.85\times10^{8}$ m s$^{-1}$. The refractive index of water is 1.33. Find the refractive index of X.',
            sf(nx4), [sf(nw * vx4 / vw4), sf(vw4 / vx4), sf(vx4 / vw4)], 'D',
            r'$n_\text{水}v_\text{水}=n_Xv_X$，$n_X=\dfrac{1.33\times2.25}{1.85}=%s$。A：比例倒轉；B：只計 $\dfrac{v_\text{水}}{v_X}$，漏乘水的折射率；C：$\dfrac{v_X}{v_\text{水}}$，既倒轉又漏乘。' % sf(nx4),
            r'$n_\text{w}v_\text{w}=n_Xv_X$, so $n_X=\dfrac{1.33\times2.25}{1.85}=%s$. A: ratio inverted; B: only $\dfrac{v_\text{w}}{v_X}$, forgetting to multiply by the refractive index of water; C: $\dfrac{v_X}{v_\text{w}}$, inverted and not multiplied.' % sf(nx4)))

# I5 紅光波長
lam5, n5 = 650, 1.50
Q.append(mc(2, r'波長為 650 nm 的紅光由空氣射入折射率為 1.50 的玻璃。紅光在玻璃中的波長是多少？',
            r'Red light of wavelength 650 nm travels from air into glass of refractive index 1.50. What is the wavelength of the red light in the glass?',
            '%s nm' % sf(lam5 / n5), ['%s nm' % sf(lam5 * n5), '650 nm', '%s nm' % sf(lam5 / n5 ** 2)], 'A',
            r'頻率不變，波長與光速成正比：$\lambda_\text{玻璃}=\dfrac{\lambda_\text{空氣}}{n}=\dfrac{650}{1.50}=%s$ nm。B：乘以 $n$；C：誤以為波長不變；D：除了兩次 $n$。' % sf(lam5 / n5),
            r'The frequency is unchanged and the wavelength is proportional to the speed: $\lambda_\text{glass}=\dfrac{\lambda_\text{air}}{n}=\dfrac{650}{1.50}=%s$ nm. B: multiplies by $n$; C: wrongly assumes the wavelength is unchanged; D: divides by $n$ twice.' % sf(lam5 / n5)))

# I6 光密排序
Q.append(mc(1, r'光在三種透明物料 P、Q 和 R 中的速率如下：\\P：$2.05\times10^{8}$ m s$^{-1}$　Q：$1.24\times10^{8}$ m s$^{-1}$　R：$2.29\times10^{8}$ m s$^{-1}$\\以下哪一項把三種物料的折射率由大至小排列？',
            r'The speeds of light in three transparent materials P, Q and R are:\\P: $2.05\times10^{8}$ m s$^{-1}$\quad Q: $1.24\times10^{8}$ m s$^{-1}$\quad R: $2.29\times10^{8}$ m s$^{-1}$\\Which of the following arranges the refractive indices of the three materials in descending order?',
            'Q, P, R', ['R, P, Q', 'P, Q, R', 'Q, R, P'], 'B',
            r'$n=\dfrac{c}{v}$，光速愈小，折射率愈大。Q 最慢，R 最快，故 $n_Q>n_P>n_R$。A：把光速大誤當作折射率大；C、D：排列錯誤。',
            r'$n=\dfrac{c}{v}$: the smaller the speed, the larger the refractive index. Light is slowest in Q and fastest in R, so $n_Q>n_P>n_R$. A: takes a larger speed as a larger refractive index; C, D: wrong order.'))

# I7 速率比
nA7, nB7 = 1.40, 1.75
Q.append(mc(2, r'兩種透明介質 A 和 B 的折射率分別為 1.40 和 1.75。光在 A 中的速率與在 B 中的速率之比 $v_A:v_B$ 是多少？',
            r'The refractive indices of two transparent media A and B are 1.40 and 1.75 respectively. What is the ratio of the speed of light in A to that in B, $v_A:v_B$?',
            '5 : 4', ['4 : 5', '25 : 16', '16 : 25'], 'C',
            r'$v\propto\dfrac{1}{n}$，$\dfrac{v_A}{v_B}=\dfrac{n_B}{n_A}=\dfrac{1.75}{1.40}=1.25=\dfrac{5}{4}$。A：誤以為 $v\propto n$；B：把比值平方；D：把比值平方並倒轉。',
            r'$v\propto\dfrac{1}{n}$, so $\dfrac{v_A}{v_B}=\dfrac{n_B}{n_A}=\dfrac{1.75}{1.40}=1.25=\dfrac{5}{4}$. A: wrongly takes $v\propto n$; B: squares the ratio; D: squares and inverts the ratio.'))
CK.append((nB7 / nA7, 1.25))

# I8 穿過玻璃的時間
d8, n8 = 0.024, 1.60
t8 = d8 * n8 / c
Q.append(mc(2, r'一個光脈衝沿法線穿過一塊厚 2.4 cm 的玻璃，玻璃的折射率為 1.60。光脈衝穿過玻璃需時多少？',
            r'A pulse of light passes along the normal through a glass block 2.4 cm thick. The refractive index of the glass is 1.60. How long does the pulse take to pass through the glass?',
            r'$%s$ s' % sci(t8), [r'$%s$ s' % sci(d8 / c, 2), r'$%s$ s' % sci(d8 / (n8 * c)), r'$%s$ s' % sci(t8 * 10)], 'D',
            r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.60}=1.875\times10^{8}$ m s$^{-1}$，$t=\dfrac{0.024}{1.875\times10^{8}}=%s$ s。A：用真空光速；B：把光速乘以 $n$；C：把 2.4 cm 誤換算為 0.24 m。' % sci(t8),
            r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.60}=1.875\times10^{8}$ m s$^{-1}$, $t=\dfrac{0.024}{1.875\times10^{8}}=%s$ s. A: uses the speed in vacuum; B: multiplies the speed by $n$; C: converts 2.4 cm wrongly to 0.24 m.' % sci(t8)))

# I9 水箱時間差（難）
L9, n9 = 3.0, 1.33
dt9 = L9 * (n9 - 1) / c
Q.append(mc(3, r'兩個光脈衝同時發出，各自行走 3.0 m 的直線路程：一個只在空氣中行走，另一個沿長 3.0 m、盛滿水的水箱的軸線穿過水（水的折射率 $=1.33$，忽略水箱壁）。兩個脈衝到達終點的時間相差多少？（設光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'Two light pulses are emitted at the same time and each travels a straight path of 3.0 m: one travels only in air, and the other travels along the axis of a 3.0 m long tank filled with water (refractive index of water $=1.33$; neglect the tank walls). What is the difference in their arrival times? (Take the speed of light in air $=3.00\times10^{8}$ m s$^{-1}$.)',
            r'$%s$ s' % sci(dt9, 2), [r'$%s$ s' % sci(L9 * n9 / c), r'$%s$ s' % sci(L9 / c, 2), r'$%s$ s' % sci(L9 * (1 - 1 / n9) / c)], 'A',
            r'$t_\text{水}=\dfrac{Ln}{c}$，$t_\text{空氣}=\dfrac{L}{c}$，$\Delta t=\dfrac{L(n-1)}{c}=\dfrac{3.0\times0.33}{3.00\times10^{8}}=%s$ s。B：只計水中時間；C：只計空氣中時間；D：誤用 $\dfrac{L}{c}-\dfrac{L}{nc}$（把水中光速當作 $nc$）。' % sci(dt9, 2),
            r'$t_\text{water}=\dfrac{Ln}{c}$, $t_\text{air}=\dfrac{L}{c}$, so $\Delta t=\dfrac{L(n-1)}{c}=\dfrac{3.0\times0.33}{3.00\times10^{8}}=%s$ s. B: time in water only; C: time in air only; D: wrongly uses $\dfrac{L}{c}-\dfrac{L}{nc}$ (taking the speed in water as $nc$).' % sci(dt9, 2)))

# I10 偏向法線原因
Q.append(mc(1, r'光由水斜射入玻璃時偏向法線。這是因為',
            r'When light travels obliquely from water into glass, it bends towards the normal. This is because',
            ('光在玻璃中的速率較在水中小。', 'the speed of light in glass is smaller than that in water.'),
            [('光在玻璃中的頻率較在水中高。', 'the frequency of light in glass is higher than that in water.'),
             ('光在玻璃中的速率較在水中大。', 'the speed of light in glass is greater than that in water.'),
             ('光在玻璃中的波長較在水中長。', 'the wavelength of light in glass is longer than that in water.')], 'B',
            r'光進入光密介質（折射率較大）時減速，因而偏向法線。頻率不變（A 錯）；光在玻璃中較慢（C 錯）；速率減小而頻率不變，波長變短（D 錯）。',
            r'Light slows down on entering an optically denser medium (larger refractive index), so it bends towards the normal. The frequency does not change (A wrong); light is slower in glass (C wrong); with a smaller speed and the same frequency, the wavelength is shorter (D wrong).'))

# I11 離法線判斷
Q.append(mc(2, r'一條光線由介質 X 斜射入介質 Y，折射光線偏離法線。下列哪些陳述是正確的？\\(1) X 的折射率大於 Y 的折射率。\\(2) 光在 Y 中的速率大於在 X 中的速率。\\(3) 光在 Y 中的波長小於在 X 中的波長。',
            r'A ray of light travels obliquely from medium X into medium Y and the refracted ray bends away from the normal. Which of the following statements are correct?\\(1) The refractive index of X is greater than that of Y.\\(2) The speed of light in Y is greater than that in X.\\(3) The wavelength of light in Y is smaller than that in X.',
            st('12'), [st('13'), st('23'), st('123')], 'A',
            r'偏離法線表示光由光密進入光疏介質：$n_X>n_Y$，(1) 正確；$v\propto\dfrac1n$，光在 Y 中較快，(2) 正確；頻率不變，速率增大則波長增大，(3) 錯誤。',
            r'Bending away from the normal means the light goes from an optically denser to a less dense medium: $n_X>n_Y$, (1) is correct. $v\propto\dfrac1n$, so light is faster in Y: (2) is correct. The frequency is unchanged, so a larger speed means a longer wavelength: (3) is incorrect.'))

# I12 由波長求光速（難）
la12, ll12 = 600, 444
v12 = c * ll12 / la12
n12 = la12 / ll12
Q.append(mc(3, r'一束單色光在空氣中的波長為 600 nm，進入某液體後波長變為 444 nm。光在該液體中的速率是多少？（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'A beam of monochromatic light has a wavelength of 600 nm in air. After entering a liquid, its wavelength becomes 444 nm. What is the speed of light in the liquid? (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
            sp(v12), [sp(c * la12 / ll12), sp(c), sp(c / n12 ** 2)], 'C',
            r'頻率不變，$v\propto\lambda$：$v=3.00\times10^{8}\times\dfrac{444}{600}=%s$ m s$^{-1}$（$n=%s$）。A：比例倒轉；B：誤以為光速不變；D：除了兩次 $n$。' % (sci(v12), sf(n12)),
            r'The frequency is unchanged, so $v\propto\lambda$: $v=3.00\times10^{8}\times\dfrac{444}{600}=%s$ m s$^{-1}$ ($n=%s$). A: ratio inverted; B: wrongly assumes the speed is unchanged; D: divides by $n$ twice.' % (sci(v12), sf(n12))))

# I13 同入射角三種物料（表）
r13 = {'X': 30.6, 'Y': 35.0, 'Z': 27.4}
tb13z = tab([[r'物料', 'X', 'Y', 'Z'], [r'折射角', r'$30.6^\circ$', r'$35.0^\circ$', r'$27.4^\circ$']])
tb13e = tab([[r'Material', 'X', 'Y', 'Z'], [r'Angle of refraction', r'$30.6^\circ$', r'$35.0^\circ$', r'$27.4^\circ$']])
Q.append(mc(2, r'三條光線分別由空氣以相同的入射角 $50^\circ$ 射入透明物料 X、Y 和 Z，折射角如下表所示。光在哪種物料中的速率最小？',
            r'Three rays of light travel from air into transparent materials X, Y and Z respectively, all at the same angle of incidence of $50^\circ$. The angles of refraction are shown in the table. In which material is the speed of light the smallest?',
            'Z', ['X', 'Y', ('三種物料中的光速相同', 'The speed is the same in all three materials')], 'C',
            r'入射角相同，折射角愈小，光偏向法線愈多，$n=\dfrac{\sin i}{\sin r}$ 愈大，光速 $v=\dfrac cn$ 愈小。Z 的折射角最小，故光在 Z 中最慢。B：把折射角大誤當作光速小；D：入射角相同不代表光速相同。',
            r'With the same angle of incidence, the smaller the angle of refraction, the more the ray bends towards the normal, the larger $n=\dfrac{\sin i}{\sin r}$ and the smaller the speed $v=\dfrac cn$. Z has the smallest angle of refraction, so light is slowest in Z. B: takes a larger angle of refraction as a smaller speed; D: the same angle of incidence does not mean the same speed.',
            fig_zh=tb13z, fig_en=tb13e))

# I14 折射率描述
Q.append(mc(1, r'下列哪些關於折射率的陳述是正確的？\\(1) 折射率沒有單位。\\(2) 任何透明物料的折射率都不小於 1。\\(3) 物料的折射率愈大，光在其中的速率愈大。',
            r'Which of the following statements about refractive index are correct?\\(1) Refractive index has no unit.\\(2) The refractive index of any transparent material is not less than 1.\\(3) The larger the refractive index of a material, the greater the speed of light in it.',
            st('12'), [st('1'), st('13'), st('23')], 'D',
            r'$n=\dfrac cv$ 是兩個速率之比，沒有單位：(1) 正確。光在任何物料中都不比在真空中快，$v\le c$，故 $n\ge1$：(2) 正確。$n$ 愈大，$v$ 愈小：(3) 錯誤。',
            r'$n=\dfrac cv$ is a ratio of two speeds, so it has no unit: (1) is correct. Light is never faster in a material than in vacuum, $v\le c$, so $n\ge1$: (2) is correct. A larger $n$ means a smaller $v$: (3) is incorrect.'))

# I15 頻率不變
Q.append(mc(1, r'頻率為 $5.0\times10^{14}$ Hz 的單色光由空氣射入折射率為 1.5 的玻璃。光在玻璃中的頻率是多少？',
            r'Monochromatic light of frequency $5.0\times10^{14}$ Hz travels from air into glass of refractive index 1.5. What is the frequency of the light in the glass?',
            r'$5.0\times10^{14}$ Hz', [r'$7.5\times10^{14}$ Hz', r'$3.3\times10^{14}$ Hz', r'$2.2\times10^{14}$ Hz'], 'A',
            r'光的頻率由光源決定，由一介質進入另一介質時不變，仍為 $5.0\times10^{14}$ Hz。B：乘以 $n$；C：除以 $n$（波長及光速才會除以 $n$）；D：除以 $n^2$。',
            r'The frequency of light is determined by the source and does not change from one medium to another, so it is still $5.0\times10^{14}$ Hz. B: multiplies by $n$; C: divides by $n$ (only the speed and wavelength are divided by $n$); D: divides by $n^2$.'))

# I16 由光速比求折射角（難）
k16 = 0.80
r16 = asn(sn(30) / k16)
Q.append(mc(3, r'光在介質 A 中的速率是在介質 B 中的 80%。一條光線由 A 以入射角 $30^\circ$ 射入 B。折射角是多少？',
            r'The speed of light in medium A is 80% of that in medium B. A ray of light travels from A into B at an angle of incidence of $30^\circ$. What is the angle of refraction?',
            dg(A1(r16)), [dg(A1(asn(sn(30) * k16))), dg(30 / k16), dg(30 * k16)], 'B',
            r'$\dfrac{\sin\theta_A}{\sin\theta_B}=\dfrac{v_A}{v_B}=0.80$，$\sin\theta_B=\dfrac{\sin30^\circ}{0.80}=0.625$，$\theta_B=%s$。光進入較快的 B，偏離法線，折射角應大於 $30^\circ$。A：乘以 0.80（比例倒轉）；C、D：直接把角度除以或乘以 0.80，沒有用 sin。' % dg(A1(r16)),
            r'$\dfrac{\sin\theta_A}{\sin\theta_B}=\dfrac{v_A}{v_B}=0.80$, $\sin\theta_B=\dfrac{\sin30^\circ}{0.80}=0.625$, $\theta_B=%s$. Light enters the faster medium B and bends away from the normal, so the angle must exceed $30^\circ$. A: multiplies by 0.80 (ratio inverted); C, D: divide or multiply the angle itself by 0.80 without using sine.' % dg(A1(r16))))

# I17 乙醇與石英波長比
nq, ne = 1.54, 1.36
Q.append(mc(2, r'石英和乙醇的折射率分別為 1.54 和 1.36。同一單色光在乙醇中的波長與在石英中的波長之比 $\lambda_\text{乙醇}:\lambda_\text{石英}$ 是多少？',
            r'The refractive indices of quartz and ethanol are 1.54 and 1.36 respectively. For the same monochromatic light, what is the ratio of its wavelength in ethanol to that in quartz, $\lambda_\text{ethanol}:\lambda_\text{quartz}$?',
            '%s : 1' % sf(nq / ne), ['%s : 1' % sf(ne / nq), '%s : 1' % sf((nq / ne) ** 2), '1 : 1'], 'D',
            r'頻率不變，$\lambda\propto v\propto\dfrac1n$：$\dfrac{\lambda_\text{乙醇}}{\lambda_\text{石英}}=\dfrac{1.54}{1.36}=%s$。A：比例倒轉；B：比值平方；C：誤以為波長不變。' % sf(nq / ne),
            r'The frequency is unchanged, so $\lambda\propto v\propto\dfrac1n$: $\dfrac{\lambda_\text{ethanol}}{\lambda_\text{quartz}}=\dfrac{1.54}{1.36}=%s$. A: ratio inverted; B: ratio squared; C: wrongly assumes the wavelength is unchanged.' % sf(nq / ne)))

# ---------- index SQ ----------
# ISQ1 表：四種物料光速
vt = {'ice': 2.29e8, 'gly': 2.04e8, 'qtz': 1.95e8, 'dia': 1.24e8}
ng1 = c / vt['gly']
tbz = tab([['物料', '冰', '甘油', '石英', '鑽石'], [r'光速 / $10^{8}$ m s$^{-1}$', '2.29', '2.04', '1.95', '1.24']])
tbe = tab([['Material', 'ice', 'glycerol', 'quartz', 'diamond'], [r'Speed of light / $10^{8}$ m s$^{-1}$', '2.29', '2.04', '1.95', '1.24']])
Q.append(sq(1, r'下表列出光在四種透明物料中的速率。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'The table shows the speed of light in four transparent materials. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(2, 2, r'求甘油的折射率。', r'Find the refractive index of glycerol.',
               r'$n=\dfrac cv=\dfrac{3.00\times10^{8}}{2.04\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % sf(ng1),
               r'$n=\dfrac cv=\dfrac{3.00\times10^{8}}{2.04\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % sf(ng1), '1M+1A'),
             P(2, 2, r'四條光線分別由空氣以相同的入射角射入四種物料。哪種物料中的折射光線最偏向法線？解釋你的答案。',
               r'Four rays of light travel from air into the four materials respectively at the same angle of incidence. In which material does the refracted ray bend most towards the normal? Explain your answer.',
               r'鑽石 \quad 1A\\ 光在鑽石中速率最小，折射率 $n=\dfrac cv$ 最大，$\sin r=\dfrac{\sin i}{n}$ 最小，故折射角最小。 \quad 1',
               r'Diamond \quad 1A\\ The speed of light in diamond is the smallest, so its refractive index $n=\dfrac cv$ is the largest and $\sin r=\dfrac{\sin i}{n}$ is the smallest, giving the smallest angle of refraction. \quad 1', '1A+1'),
             P(2, 2, r'一條光線由甘油斜射入冰。折射光線會偏向還是偏離法線？解釋你的答案。',
               r'A ray of light travels obliquely from glycerol into ice. Does the refracted ray bend towards or away from the normal? Explain your answer.',
               r'偏離法線 \quad 1A\\ 光在冰中的速率（$2.29\times10^{8}$ m s$^{-1}$）大於在甘油中的速率，即光由光密介質進入光疏介質。 \quad 1',
               r'Away from the normal \quad 1A\\ Light travels faster in ice ($2.29\times10^{8}$ m s$^{-1}$) than in glycerol, i.e. it goes from an optically denser to a less dense medium. \quad 1', '1A+1')],
            fig_zh=tbz, fig_en=tbe))

# ISQ2 有機玻璃
n_p = 1.49
v_p = c / n_p
lam_p = 550 / n_p
r_p = asn(sn(55) / n_p)
Q.append(sq(2, r'一束單色光由空氣以入射角 $55^\circ$ 射入有機玻璃（折射率 $=1.49$），如圖所示。光在空氣中的波長為 550 nm，頻率為 $5.45\times10^{14}$ Hz。（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'A beam of monochromatic light travels from air into perspex (refractive index $=1.49$) at an angle of incidence of $55^\circ$, as shown. The wavelength of the light in air is 550 nm and its frequency is $5.45\times10^{14}$ Hz. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(2, 2, r'求光在有機玻璃中的速率。', r'Find the speed of light in the perspex.',
               r'$v=\dfrac cn=\dfrac{3.00\times10^{8}}{1.49}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v_p),
               r'$v=\dfrac cn=\dfrac{3.00\times10^{8}}{1.49}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v_p), '1M+1A'),
             P(2, 2, r'寫出光在有機玻璃中的頻率，並解釋你的答案。', r'State the frequency of the light in the perspex and explain your answer.',
               r'$5.45\times10^{14}$ Hz \quad 1A\\ 頻率由光源決定，光由一介質進入另一介質時頻率不變。 \quad 1',
               r'$5.45\times10^{14}$ Hz \quad 1A\\ The frequency is determined by the source and does not change when light passes from one medium to another. \quad 1', '1A+1'),
             P(2, 2, r'求光在有機玻璃中的波長。', r'Find the wavelength of the light in the perspex.',
               r'$\lambda=\dfrac{550}{1.49}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(lam_p),
               r'$\lambda=\dfrac{550}{1.49}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(lam_p), '1M+1A'),
             P(2, 2, r'求折射角。', r'Find the angle of refraction.',
               r'$\sin r=\dfrac{\sin55^\circ}{1.49}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_p)),
               r'$\sin r=\dfrac{\sin55^\circ}{1.49}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_p)), '1M+1A')],
            **figs(bnd, 55, r_p, ('空氣', 'air'), ('有機玻璃', 'perspex'), la=r'$55^\circ$', lb=r'$r$')))


# ISQ3 光脈衝穿過水箱和玻璃塊
def pulse_fig(L):
    b = PIC + r'\draw[thick,fill=white] (0,-0.35) rectangle (1.4,0.35); \node at (0.7,0) {%s};' % tx(('發射器', 'emitter'), L)
    b += r'\fill[gray!12] (2.0,-0.8) rectangle (6.8,0.8); \draw[thick] (2.0,-0.8) rectangle (6.8,0.8); \node at (4.4,0.45) {%s};' % tx(('水', 'water'), L)
    b += r'\fill[gray!32] (6.8,-0.8) rectangle (8.0,0.8); \draw[thick] (6.8,-0.8) rectangle (8.0,0.8); \node[font=\footnotesize] at (7.4,0.45) {%s};' % tx(('玻璃', 'glass'), L)
    b += r'\draw[thick,fill=white] (8.6,-0.35) rectangle (10.0,0.35); \node at (9.3,0) {%s};' % tx(('接收器', 'detector'), L)
    b += ray(1.4, 0, 2.0, 0) + ray(2.0, 0, 6.8, 0) + ray(6.8, 0, 8.0, 0) + ray(8.0, 0, 8.6, 0)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (2.0,-1.15) -- (6.8,-1.15) node[midway,below] {1.20 m};'
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (6.8,-1.15) -- (8.0,-1.15) node[midway,below] {0.30 m};'
    return b + END


tw3 = 1.20 / (c / 1.33)
tg3 = 0.30 / (c / 1.50)
tt3 = tw3 + tg3
tv3 = 1.50 / c
Q.append(sq(2, r'一個光脈衝沿直線先穿過長 1.20 m 的水（折射率 $=1.33$），再穿過長 0.30 m 的玻璃（折射率 $=1.50$），如圖所示。光沿法線射入，忽略水箱壁及空氣中的路程。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'A light pulse travels in a straight line through 1.20 m of water (refractive index $=1.33$) and then 0.30 m of glass (refractive index $=1.50$), as shown. The light travels along the normal. Neglect the tank walls and the paths in air. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(2, 2, r'求光在水中的速率。', r'Find the speed of light in water.',
               r'$v=\dfrac{3.00\times10^{8}}{1.33}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / 1.33),
               r'$v=\dfrac{3.00\times10^{8}}{1.33}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / 1.33), '1M+1A'),
             P(3, 3, r'求光脈衝穿過水和玻璃所需的總時間。', r'Find the total time for the pulse to pass through the water and the glass.',
               r'$t_\text{水}=\dfrac{1.20}{%s}=%s$ s \quad 1M\\ $t_\text{玻璃}=\dfrac{0.30}{2.00\times10^{8}}=%s$ s \quad 1M\\ 總時間 $=%s$ s \quad 1A' % (sci(c / 1.33), sci(tw3), sci(tg3), sci(tt3)),
               r'$t_\text{water}=\dfrac{1.20}{%s}=%s$ s \quad 1M\\ $t_\text{glass}=\dfrac{0.30}{2.00\times10^{8}}=%s$ s \quad 1M\\ Total time $=%s$ s \quad 1A' % (sci(c / 1.33), sci(tw3), sci(tg3), sci(tt3)), '1M+1M+1A'),
             P(2, 2, r'若光脈衝在真空中行走相同的 1.50 m，所需時間比 (b) 的答案少多少？', r'If the pulse travelled the same 1.50 m in vacuum, how much less time would it take compared with your answer to (b)?',
               r'$t_\text{真空}=\dfrac{1.50}{3.00\times10^{8}}=5.00\times10^{-9}$ s \quad 1M\\ 相差 $=%s$ s \quad 1A' % sci(tt3 - tv3),
               r'$t_\text{vacuum}=\dfrac{1.50}{3.00\times10^{8}}=5.00\times10^{-9}$ s \quad 1M\\ Difference $=%s$ s \quad 1A' % sci(tt3 - tv3), '1M+1A')],
            **figs(pulse_fig)))

# ISQ4 三層介質
nA4 = 1.30
nC4 = nA4 * sn(40) / sn(47)
Q.append(sq(2, r'一條光線依次穿過三種平行排列的透明介質 A、B 和 C，光線與法線的夾角如圖所示。',
            r'A ray of light passes through three parallel layers of transparent media A, B and C in turn. The angles between the ray and the normals are shown.',
            [P(2, 2, r'光在哪種介質中的速率最大？解釋你的答案。', r'In which medium is the speed of light the greatest? Explain your answer.',
               r'C \quad 1A\\ 在平行界面中 $n\sin\theta$ 保持不變，光線在 C 中與法線的夾角最大，故 C 的折射率最小，光速 $v=\dfrac cn$ 最大。 \quad 1',
               r'C \quad 1A\\ $n\sin\theta$ is constant across parallel boundaries; the angle with the normal is largest in C, so C has the smallest refractive index and the greatest speed $v=\dfrac cn$. \quad 1', '1A+1'),
             P(1, 1, r'把三種介質的折射率由小至大排列。', r'Arrange the refractive indices of the three media in ascending order.',
               r'C、A、B \quad 1A', r'C, A, B \quad 1A', '1A'),
             P(2, 2, r'已知 A 的折射率為 1.30，求光在 A 中的速率。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
               r'Given that the refractive index of A is 1.30, find the speed of light in A. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
               r'$v=\dfrac{3.00\times10^{8}}{1.30}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / nA4),
               r'$v=\dfrac{3.00\times10^{8}}{1.30}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / nA4), '1M+1A'),
             P(2, 2, r'求 C 的折射率。', r'Find the refractive index of C.',
               r'$1.30\sin40^\circ=n_C\sin47^\circ$ \quad 1M\\ $n_C=%s$ \quad 1A' % sf(nC4),
               r'$1.30\sin40^\circ=n_C\sin47^\circ$ \quad 1M\\ $n_C=%s$ \quad 1A' % sf(nC4), '1M+1A')],
            **figs(layers, [('A', 'A'), ('B', 'B'), ('C', 'C')], [40, 28, 47], alab=[r'$40^\circ$', r'$28^\circ$', r'$47^\circ$'], h=1.9, top=1.8, bot=1.9)))

# ISQ5 學生說法（無圖）
lam5a, n5g = 450, 1.49
lam5g = lam5a / n5g
Q.append(sq(2, r'一名學生說：「藍色激光射入亞克力後減速，所以它的頻率亦減少，光的顏色因此改變。」藍色激光在空氣中的波長為 %d nm，亞克力的折射率為 %s。（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）' % (lam5a, sf(n5g)),
            r'A student says, "Blue laser light slows down after entering acrylic, so its frequency also decreases and hence its colour changes." The wavelength of the blue laser light in air is %d nm and the refractive index of acrylic is %s. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)' % (lam5a, sf(n5g)),
            [P(2, 2, r'評論該學生的說法。', r'Comment on the student’s statement.',
               r'說法錯誤。光的頻率由光源決定，進入亞克力後不變 \quad 1\\ 顏色由頻率決定，故顏色不變（減速只令波長變短）。 \quad 1',
               r'The statement is wrong. The frequency is determined by the source and remains unchanged in acrylic. \quad 1\\ Colour depends on frequency, so the colour does not change (slowing down only shortens the wavelength). \quad 1', '1+1'),
             P(2, 2, r'求激光在亞克力中的波長。', r'Find the wavelength of the laser light in acrylic.',
               r'$\lambda=\dfrac{%d}{%s}$ \quad 1M\\ $=%s$ nm \quad 1A' % (lam5a, sf(n5g), sf(lam5g)),
               r'$\lambda=\dfrac{%d}{%s}$ \quad 1M\\ $=%s$ nm \quad 1A' % (lam5a, sf(n5g), sf(lam5g)), '1M+1A'),
             P(2, 2, r'求激光在亞克力中的速率。', r'Find the speed of the laser light in acrylic.',
               r'$v=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(n5g), sci(c / n5g)),
               r'$v=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(n5g), sci(c / n5g)), '1M+1A')]))
CK.append((float(sf(lam5g)), 302.0))


# ISQ6 時間延遲（難）
def delay_fig(L):
    b = PIC + r'\draw[thick,fill=white] (0,-0.6) rectangle (1.2,0.6); \node at (0.6,0) {%s};' % tx(('光源', 'source'), L)
    b += ray(1.2, 0.3, 8.0, 0.3) + ray(1.2, -0.3, 3.6, -0.3) + ray(3.6, -0.3, 5.6, -0.3) + ray(5.6, -0.3, 8.0, -0.3)
    b += r'\fill[gray!25] (3.6,-0.75) rectangle (5.6,-0.05); \draw[thick] (3.6,-0.75) rectangle (5.6,-0.05);'
    b += ray(3.6, -0.3, 5.6, -0.3)
    b += r'\node[below] at (4.6,-0.75) {%s};' % tx(('玻璃片', 'glass slab'), L)
    b += r'\draw[thick,fill=white] (8.0,0.05) rectangle (8.9,0.55); \draw[thick,fill=white] (8.0,-0.55) rectangle (8.9,-0.05);'
    b += r'\node[right] at (8.9,0.3) {%s 1}; \node[right] at (8.9,-0.3) {%s 2};' % (tx(('接收器', 'detector'), L), tx(('接收器', 'detector'), L))
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (3.6,-1.35) -- (5.6,-1.35) node[midway,below] {0.20 m};'
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (1.2,1.0) -- (8.0,1.0) node[midway,above] {0.80 m};'
    return b + END


dt6 = 0.20 / (c / 1.50) - 0.20 / c
n6b = 1 + c * 4.20e-10 / 0.20
Q.append(sq(3, r'光源同時發出兩個光脈衝，各自沿直線行走 0.80 m 到達接收器，如圖所示。其中一個脈衝的路程中有一塊厚 0.20 m 的玻璃片（折射率 $=1.50$），光沿法線穿過玻璃片。（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'A light source emits two light pulses at the same time. Each travels 0.80 m in a straight line to a detector, as shown. A glass slab of thickness 0.20 m (refractive index $=1.50$) lies in the path of one pulse, which passes through it along the normal. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(1, 1, r'求光在玻璃中的速率。', r'Find the speed of light in the glass.',
               r'$v=\dfrac{3.00\times10^{8}}{1.50}=2.00\times10^{8}$ m s$^{-1}$ \quad 1A', r'$v=\dfrac{3.00\times10^{8}}{1.50}=2.00\times10^{8}$ m s$^{-1}$ \quad 1A', '1A'),
             P(3, 3, r'求兩個脈衝到達接收器的時間差。', r'Find the difference in the arrival times of the two pulses at the detectors.',
               r'只有 0.20 m 的路程不同。穿過玻璃：$t_1=\dfrac{0.20}{2.00\times10^{8}}=1.00\times10^{-9}$ s \quad 1M\\ 同長度空氣：$t_2=\dfrac{0.20}{3.00\times10^{8}}=6.67\times10^{-10}$ s \quad 1M\\ 時間差 $=%s$ s \quad 1A' % sci(dt6),
               r'Only the 0.20 m sections differ. Through glass: $t_1=\dfrac{0.20}{2.00\times10^{8}}=1.00\times10^{-9}$ s \quad 1M\\ Same length of air: $t_2=\dfrac{0.20}{3.00\times10^{8}}=6.67\times10^{-10}$ s \quad 1M\\ Difference $=%s$ s \quad 1A' % sci(dt6), '1M+1M+1A'),
             P(3, 3, r'把玻璃片換成另一塊同樣厚 0.20 m 的透明物料片後，時間差變為 $4.20\times10^{-10}$ s。求該物料的折射率。',
               r'The glass slab is replaced by a slab of another transparent material of the same thickness 0.20 m. The time difference becomes $4.20\times10^{-10}$ s. Find the refractive index of this material.',
               r'$\Delta t=\dfrac{dn}{c}-\dfrac{d}{c}=\dfrac{d(n-1)}{c}$ \quad 1M\\ $4.20\times10^{-10}=\dfrac{0.20(n-1)}{3.00\times10^{8}}$ \quad 1M\\ $n=%s$ \quad 1A' % sf(n6b),
               r'$\Delta t=\dfrac{dn}{c}-\dfrac{d}{c}=\dfrac{d(n-1)}{c}$ \quad 1M\\ $4.20\times10^{-10}=\dfrac{0.20(n-1)}{3.00\times10^{8}}$ \quad 1M\\ $n=%s$ \quad 1A' % sf(n6b), '1M+1M+1A')],
            **figs(delay_fig)))

# ISQ7 冰、水、玻璃（表）
tb7z = tab([['物料', '冰', '水', '冕牌玻璃'], ['折射率', '1.31', '1.33', '1.52']])
tb7e = tab([['Material', 'ice', 'water', 'crown glass'], ['Refractive index', '1.31', '1.33', '1.52']])
Q.append(sq(1, r'下表列出三種物料的折射率。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'The table shows the refractive indices of three materials. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(2, 2, r'求光在冰中的速率。', r'Find the speed of light in ice.',
               r'$v=\dfrac{3.00\times10^{8}}{1.31}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / 1.31),
               r'$v=\dfrac{3.00\times10^{8}}{1.31}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / 1.31), '1M+1A'),
             P(2, 2, r'一條光線由水斜射入冕牌玻璃。折射光線偏向還是偏離法線？解釋你的答案。',
               r'A ray of light travels obliquely from water into crown glass. Does the refracted ray bend towards or away from the normal? Explain your answer.',
               r'偏向法線 \quad 1A\\ 玻璃的折射率較水大（光密介質），光進入玻璃後減速。 \quad 1',
               r'Towards the normal \quad 1A\\ Glass has a larger refractive index than water (optically denser), so the light slows down on entering the glass. \quad 1', '1A+1'),
             P(2, 2, r'求光在冰中的速率與在冕牌玻璃中的速率之比。', r'Find the ratio of the speed of light in ice to that in crown glass.',
               r'$\dfrac{v_\text{冰}}{v_\text{玻璃}}=\dfrac{n_\text{玻璃}}{n_\text{冰}}=\dfrac{1.52}{1.31}$ \quad 1M\\ $=%s$ \quad 1A' % sf(1.52 / 1.31),
               r'$\dfrac{v_\text{ice}}{v_\text{glass}}=\dfrac{n_\text{glass}}{n_\text{ice}}=\dfrac{1.52}{1.31}$ \quad 1M\\ $=%s$ \quad 1A' % sf(1.52 / 1.31), '1M+1A')],
            fig_zh=tb7z, fig_en=tb7e))

# ISQ8 激光在兩液體中的波長（表）
nX8 = 633 / 476
vY8 = c * 432 / 633
tb8z = tab([['', '空氣', '液體 X', '液體 Y'], ['激光的波長 / nm', '633', '476', '432']])
tb8e = tab([['', 'air', 'liquid X', 'liquid Y'], ['Wavelength of laser light / nm', '633', '476', '432']])
Q.append(sq(2, r'一名學生量度同一激光在空氣及兩種液體中的波長，結果如下表。（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'A student measures the wavelength of the same laser light in air and in two liquids. The results are shown in the table. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(2, 2, r'求液體 X 的折射率。', r'Find the refractive index of liquid X.',
               r'頻率不變，$n=\dfrac{\lambda_\text{空氣}}{\lambda_X}=\dfrac{633}{476}$ \quad 1M\\ $=%s$ \quad 1A' % sf(nX8),
               r'The frequency is unchanged, $n=\dfrac{\lambda_\text{air}}{\lambda_X}=\dfrac{633}{476}$ \quad 1M\\ $=%s$ \quad 1A' % sf(nX8), '1M+1A'),
             P(2, 2, r'求光在液體 Y 中的速率。', r'Find the speed of light in liquid Y.',
               r'$v=3.00\times10^{8}\times\dfrac{432}{633}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vY8),
               r'$v=3.00\times10^{8}\times\dfrac{432}{633}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vY8), '1M+1A'),
             P(2, 2, r'激光以相同的入射角由空氣分別射入 X 和 Y。在哪種液體中的折射光線較偏向法線？解釋你的答案。',
               r'The laser light enters X and Y from air at the same angle of incidence. In which liquid does the refracted ray bend more towards the normal? Explain your answer.',
               r'Y \quad 1A\\ 光在 Y 中的波長較短，即光速較小，折射率較大，故折射角較小。 \quad 1',
               r'Y \quad 1A\\ The wavelength in Y is shorter, so the speed is smaller and the refractive index is larger, giving a smaller angle of refraction. \quad 1', '1A+1')],
            fig_zh=tb8z, fig_en=tb8e))

# ISQ9 由光速求角（難）
nP9, nQ9 = c / 2.00e8, c / 2.40e8
q9 = asn(nP9 * sn(35) / nQ9)
Q.append(sq(3, r'一條光線由介質 P 射入介質 Q，在 P 中與法線成 $35^\circ$，如圖所示。光在 P 和 Q 中的速率分別為 $2.00\times10^{8}$ m s$^{-1}$ 和 $2.40\times10^{8}$ m s$^{-1}$。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'A ray of light travels from medium P into medium Q. In P it makes $35^\circ$ with the normal, as shown. The speeds of light in P and Q are $2.00\times10^{8}$ m s$^{-1}$ and $2.40\times10^{8}$ m s$^{-1}$ respectively. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(1, 1, r'哪一種介質的光密程度較高？', r'Which medium is optically denser?',
               r'P（光在 P 中較慢） \quad 1A', r'P (light is slower in P) \quad 1A', '1A'),
             P(2, 2, r'求 P 和 Q 的折射率。', r'Find the refractive indices of P and Q.',
               r'$n_P=\dfrac{3.00}{2.00}=1.50$ \quad 1A\\ $n_Q=\dfrac{3.00}{2.40}=1.25$ \quad 1A',
               r'$n_P=\dfrac{3.00}{2.00}=1.50$ \quad 1A\\ $n_Q=\dfrac{3.00}{2.40}=1.25$ \quad 1A', '1A+1A'),
             P(3, 3, r'求光線在 Q 中與法線的夾角 $\theta$。', r'Find the angle $\theta$ between the ray in Q and the normal.',
               r'$n_P\sin35^\circ=n_Q\sin\theta$ \quad 1M\\ $\sin\theta=\dfrac{1.50\sin35^\circ}{1.25}=%s$ \quad 1M\\ $\theta=%s$ \quad 1A' % (dp(1.5 * sn(35) / 1.25, 3), dg(A1(q9))),
               r'$n_P\sin35^\circ=n_Q\sin\theta$ \quad 1M\\ $\sin\theta=\dfrac{1.50\sin35^\circ}{1.25}=%s$ \quad 1M\\ $\theta=%s$ \quad 1A' % (dp(1.5 * sn(35) / 1.25, 3), dg(A1(q9))), '1M+1M+1A')],
            **figs(bnd, 35, q9, ('P', 'P'), ('Q', 'Q'), la=r'$35^\circ$', lb=r'$\theta$')))

# ISQ10 1 ns 內光行走距離（表）
dw10, dd10 = 0.300 / 1.33, 0.300 / 2.42
tb10z = tab([['介質', '真空', '水', '鑽石', 'Z'], ['折射率', '1.00', '1.33', '2.42', '?'], ['1.00 ns 內光行走的距離 / m', '0.300', '?', '?', '0.200']])
tb10e = tab([['Medium', 'vacuum', 'water', 'diamond', 'Z'], ['Refractive index', '1.00', '1.33', '2.42', '?'], ['Distance travelled by light in 1.00 ns / m', '0.300', '?', '?', '0.200']])
Q.append(sq(1, r'下表顯示光在 1.00 ns（$1.00\times10^{-9}$ s）內在不同介質中行走的距離。',
            r'The table shows the distance travelled by light in 1.00 ns ($1.00\times10^{-9}$ s) in different media.',
            [P(3, 3, r'求光在 1.00 ns 內在水中及在鑽石中行走的距離。', r'Find the distances travelled by light in 1.00 ns in water and in diamond.',
               r'距離 $\propto v=\dfrac cn$，即距離 $=\dfrac{0.300}{n}$ \quad 1M\\ 水：$%s$ m \quad 1A\\ 鑽石：$%s$ m \quad 1A' % (sf(dw10), sf(dd10)),
               r'Distance $\propto v=\dfrac cn$, i.e. distance $=\dfrac{0.300}{n}$ \quad 1M\\ Water: $%s$ m \quad 1A\\ Diamond: $%s$ m \quad 1A' % (sf(dw10), sf(dd10)), '1M+1A+1A'),
             P(1, 1, r'寫出光在相同時間內行走的距離與介質折射率的關係。', r'State the relationship between the distance travelled by light in the same time and the refractive index of the medium.',
               r'距離與折射率成反比。 \quad 1A', r'The distance is inversely proportional to the refractive index. \quad 1A', '1A'),
             P(2, 2, r'求介質 Z 的折射率。', r'Find the refractive index of medium Z.',
               r'$n=\dfrac{0.300}{0.200}$ \quad 1M\\ $=1.50$ \quad 1A', r'$n=\dfrac{0.300}{0.200}$ \quad 1M\\ $=1.50$ \quad 1A', '1M+1A')],
            fig_zh=tb10z, fig_en=tb10e))

# ---------- index S ----------
Q.append(s(1, 2, 3, r'立方氧化鋯的折射率為 2.15。求光在立方氧化鋯中的速率。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
           r'The refractive index of cubic zirconia is 2.15. Find the speed of light in cubic zirconia. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
           r'$v=\dfrac cn=\dfrac{3.00\times10^{8}}{2.15}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / 2.15),
           r'$v=\dfrac cn=\dfrac{3.00\times10^{8}}{2.15}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / 2.15)))
v_s2 = 1.67e8
Q.append(s(1, 2, 3, r'光在一顆人造寶石中的速率為 $%s$ m s$^{-1}$。求該寶石的折射率。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）' % sci(v_s2),
           r'The speed of light in a synthetic gemstone is $%s$ m s$^{-1}$. Find the refractive index of the gemstone. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)' % sci(v_s2),
           r'$n=\dfrac cv=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ \quad 1A' % (sci(v_s2), sf(c / v_s2)),
           r'$n=\dfrac cv=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ \quad 1A' % (sci(v_s2), sf(c / v_s2))))
CK.append((float(sf(c / v_s2)), 1.80))
Q.append(s(2, 2, 3, r'鈉燈發出的黃光在空氣中的波長為 589 nm。求黃光在水中的波長。（水的折射率 $=1.33$）',
           r'Yellow light from a sodium lamp has a wavelength of 589 nm in air. Find its wavelength in water. (Refractive index of water $=1.33$)',
           r'頻率不變，$\lambda_\text{水}=\dfrac{\lambda_\text{空氣}}{n}=\dfrac{589}{1.33}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(589 / 1.33),
           r'The frequency is unchanged, $\lambda_\text{water}=\dfrac{\lambda_\text{air}}{n}=\dfrac{589}{1.33}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(589 / 1.33)))
vX_s4 = 2.26e8 * 1.33 / 1.65
Q.append(s(2, 2, 3, r'光在水（折射率 $=1.33$）中的速率為 $2.26\times10^{8}$ m s$^{-1}$。透明物料 X 的折射率為 1.65。利用 $n_1v_1=n_2v_2$ 求光在 X 中的速率。',
           r'The speed of light in water (refractive index $=1.33$) is $2.26\times10^{8}$ m s$^{-1}$. The refractive index of a transparent material X is 1.65. Using $n_1v_1=n_2v_2$, find the speed of light in X.',
           r'$1.33\times2.26\times10^{8}=1.65\,v_X$ \quad 1M\\ $v_X=%s$ m s$^{-1}$ \quad 1A' % sci(vX_s4),
           r'$1.33\times2.26\times10^{8}=1.65\,v_X$ \quad 1M\\ $v_X=%s$ m s$^{-1}$ \quad 1A' % sci(vX_s4)))
t_s5 = 0.150 * 1.47 / c
Q.append(s(2, 3, 4, r'一個光脈衝沿法線穿過 15.0 cm 深的甘油（折射率 $=1.47$）。求所需時間。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
           r'A light pulse passes along the normal through 15.0 cm of glycerol (refractive index $=1.47$). Find the time taken. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
           r'$v=\dfrac{3.00\times10^{8}}{1.47}=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{0.150}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(c / 1.47), sci(c / 1.47), sci(t_s5)),
           r'$v=\dfrac{3.00\times10^{8}}{1.47}=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{0.150}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(c / 1.47), sci(c / 1.47), sci(t_s5))))
nA_s6 = 1.40 * 450 / 380
Q.append(s(3, 3, 4, r'同一單色光在介質 A 中的波長為 380 nm，在介質 B 中的波長為 450 nm。B 的折射率為 1.40。求 A 的折射率。',
           r'The wavelength of a monochromatic light is 380 nm in medium A and 450 nm in medium B. The refractive index of B is 1.40. Find the refractive index of A.',
           r'頻率不變，$\lambda\propto v\propto\dfrac1n$，即 $n_A\lambda_A=n_B\lambda_B$ \quad 1M\\ $n_A\times380=1.40\times450$ \quad 1M\\ $n_A=%s$ \quad 1A' % sf(nA_s6),
           r'The frequency is unchanged, so $\lambda\propto v\propto\dfrac1n$, i.e. $n_A\lambda_A=n_B\lambda_B$ \quad 1M\\ $n_A\times380=1.40\times450$ \quad 1M\\ $n_A=%s$ \quad 1A' % sf(nA_s6)))
Q.append(s(1, 2, 3, r'頻率為 $6.0\times10^{14}$ Hz 的單色光由空氣射入折射率為 1.55 的玻璃。寫出光在玻璃中的頻率，並求光在玻璃中的速率。（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
           r'Monochromatic light of frequency $6.0\times10^{14}$ Hz travels from air into glass of refractive index 1.55. State the frequency of the light in the glass and find its speed in the glass. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
           r'頻率不變：$6.0\times10^{14}$ Hz \quad 1A\\ $v=\dfrac{3.00\times10^{8}}{1.55}=%s$ m s$^{-1}$ \quad 1A' % sci(c / 1.55),
           r'Frequency unchanged: $6.0\times10^{14}$ Hz \quad 1A\\ $v=\dfrac{3.00\times10^{8}}{1.55}=%s$ m s$^{-1}$ \quad 1A' % sci(c / 1.55)))

# =====================================================================
# 斯涅耳定律（snell）
# =====================================================================
T = 'snell'

# S1
r_s1 = asn(sn(40) / 1.50)
Q.append(mc(1, r'一條光線由空氣以入射角 $40^\circ$ 射入折射率為 1.50 的玻璃。折射角是多少？',
            r'A ray of light travels from air into glass of refractive index 1.50 at an angle of incidence of $40^\circ$. What is the angle of refraction?',
            dg(A1(r_s1)), [dg(A1(40 / 1.5)), dg(A1(asn(1.5 * sn(40)))), dg(A1(90 - r_s1))], 'B',
            r'$\sin r=\dfrac{\sin40^\circ}{1.50}=%s$，$r=%s$。A：直接把角度除以 1.50；C：把 sin 乘以 $n$（比例倒轉）；D：把折射光線與界面的夾角當作折射角。' % (dp(sn(40) / 1.5, 3), dg(A1(r_s1))),
            r'$\sin r=\dfrac{\sin40^\circ}{1.50}=%s$, $r=%s$. A: divides the angle itself by 1.50; C: multiplies the sine by $n$ (ratio inverted); D: takes the angle between the refracted ray and the surface.' % (dp(sn(40) / 1.5, 3), dg(A1(r_s1)))))

# S2
n_s2 = sn(42) / sn(27)
Q.append(mc(1, r'一條光線由空氣射入一塊透明塑膠，入射角為 $42^\circ$，折射角為 $27^\circ$。塑膠的折射率是多少？',
            r'A ray of light travels from air into a transparent plastic. The angle of incidence is $42^\circ$ and the angle of refraction is $27^\circ$. What is the refractive index of the plastic?',
            sf(n_s2), [sf(42 / 27), sf(sn(27) / sn(42)), sf(math.tan(R_(42)) / math.tan(R_(27)))], 'C',
            r'$n=\dfrac{\sin42^\circ}{\sin27^\circ}=%s$。A：用角度之比 $\dfrac{42}{27}$；B：比例倒轉；D：用 tan 代替 sin。' % sf(n_s2),
            r'$n=\dfrac{\sin42^\circ}{\sin27^\circ}=%s$. A: uses the ratio of the angles $\dfrac{42}{27}$; B: ratio inverted; D: uses tan instead of sin.' % sf(n_s2)))

# S3 角由界面量起
n_s3 = sn(35) / sn(25)
Q.append(mc(2, r'一條光線由空氣射入某透明物料。入射光線與界面成 $55^\circ$，折射光線與界面成 $65^\circ$，如圖所示。該物料的折射率是多少？',
            r'A ray of light travels from air into a transparent material. The incident ray makes $55^\circ$ with the boundary and the refracted ray makes $65^\circ$ with the boundary, as shown. What is the refractive index of the material?',
            sf(n_s3), [sf(sn(65) / sn(55)), sf(35 / 25), sf(sn(25) / sn(35))], 'D',
            r'角度要由法線量起：$i=90^\circ-55^\circ=35^\circ$，$r=90^\circ-65^\circ=25^\circ$，$n=\dfrac{\sin35^\circ}{\sin25^\circ}=%s$。A：直接用與界面的夾角（還要倒轉）；B：用角度之比；C：比例倒轉。' % sf(n_s3),
            r'Angles must be measured from the normal: $i=90^\circ-55^\circ=35^\circ$, $r=90^\circ-65^\circ=25^\circ$, $n=\dfrac{\sin35^\circ}{\sin25^\circ}=%s$. A: uses the angles with the boundary directly; B: uses the ratio of angles; C: ratio inverted.' % sf(n_s3),
            **figs(bnd, 35, 25, ('空氣', 'air'), ('物料', 'material'), st_=r'$55^\circ$', sb=r'$65^\circ$')))

# S4 水到空氣
r_s4 = asn(1.33 * sn(35))
Q.append(mc(2, r'一條光線在水中以入射角 $35^\circ$ 射向水面，然後進入空氣。水的折射率為 1.33。折射角是多少？',
            r'A ray of light in water strikes the water surface at an angle of incidence of $35^\circ$ and then enters air. The refractive index of water is 1.33. What is the angle of refraction?',
            dg(A1(r_s4)), [dg(A1(asn(sn(35) / 1.33))), dg(A1(35 * 1.33)), dg(A1(90 - r_s4))], 'A',
            r'$1.33\sin35^\circ=1\times\sin r$，$\sin r=%s$，$r=%s$。光由光密進入光疏，折射角應大於 $35^\circ$。B：用了由空氣射入水的公式（除以 1.33）；C：把角度乘以 1.33；D：與界面的夾角。' % (dp(1.33 * sn(35), 3), dg(A1(r_s4))),
            r'$1.33\sin35^\circ=1\times\sin r$, $\sin r=%s$, $r=%s$. Light goes from denser to less dense, so the angle must exceed $35^\circ$. B: uses the air-to-water form (divides by 1.33); C: multiplies the angle by 1.33; D: the angle with the surface.' % (dp(1.33 * sn(35), 3), dg(A1(r_s4)))))

# S5 多層：空氣→玻璃→水
g_s5 = asn(sn(55) / 1.50)
w_s5 = asn(sn(55) / 1.33)
Q.append(mc(2, r'一條光線由空氣以入射角 $55^\circ$ 射入一層玻璃（折射率 $=1.50$），再進入玻璃下面的水（折射率 $=1.33$），各界面互相平行，如圖所示。光線在水中與法線的夾角 $\theta$ 是多少？',
            r'A ray of light travels from air into a layer of glass (refractive index $=1.50$) at an angle of incidence of $55^\circ$, and then into the water below the glass (refractive index $=1.33$). All boundaries are parallel, as shown. What is the angle $\theta$ between the ray in water and the normal?',
            dg(A1(w_s5)), [dg(A1(g_s5)), dg(55), dg(A1(asn(sn(55) * 1.33 / 1.50 / 1.50)))], 'B',
            r'$1\times\sin55^\circ=1.50\sin\theta_\text{玻璃}=1.33\sin\theta$，所以 $\sin\theta=\dfrac{\sin55^\circ}{1.33}=%s$，$\theta=%s$。A：光線在玻璃中的角；C：誤以為光線最後回復原來方向；D：$n$ 的比例用錯。' % (dp(sn(55) / 1.33, 3), dg(A1(w_s5))),
            r'$1\times\sin55^\circ=1.50\sin\theta_\text{glass}=1.33\sin\theta$, so $\sin\theta=\dfrac{\sin55^\circ}{1.33}=%s$, $\theta=%s$. A: the angle in the glass; C: wrongly assumes the ray returns to its original direction; D: wrong ratio of $n$.' % (dp(sn(55) / 1.33, 3), dg(A1(w_s5))),
            **figs(layers, [('空氣', 'air'), ('玻璃', 'glass'), ('水', 'water')], [55, g_s5, w_s5], alab=[r'$55^\circ$', None, r'$\theta$'], h=1.3)))

# S6 玻璃到水
r_s6 = asn(1.52 * sn(40) / 1.33)
Q.append(mc(2, r'一條光線在玻璃（折射率 $=1.52$）中以入射角 $40^\circ$ 射向玻璃與水（折射率 $=1.33$）的界面。光線在水中的折射角是多少？',
            r'A ray of light in glass (refractive index $=1.52$) strikes the glass–water boundary (refractive index of water $=1.33$) at an angle of incidence of $40^\circ$. What is the angle of refraction in the water?',
            dg(A1(r_s6)), [dg(A1(asn(1.33 * sn(40) / 1.52))), dg(40), dg(A1(40 * 1.52 / 1.33))], 'C',
            r'$1.52\sin40^\circ=1.33\sin r$，$\sin r=%s$，$r=%s$。A：比例倒轉；B：誤以為兩者都是光密介質就不偏折；D：直接用角度計算。' % (dp(1.52 * sn(40) / 1.33, 3), dg(A1(r_s6))),
            r'$1.52\sin40^\circ=1.33\sin r$, $\sin r=%s$, $r=%s$. A: ratio inverted; B: wrongly assumes no bending between two dense media; D: calculates with the angles themselves.' % (dp(1.52 * sn(40) / 1.33, 3), dg(A1(r_s6)))))

# S7 判斷：i 增加
Q.append(mc(2, r'一條光線由空氣射入玻璃塊。把入射角 $i$ 由 $20^\circ$ 逐漸增至 $60^\circ$。下列哪些陳述是正確的？\\(1) 折射角 $r$ 隨之增大。\\(2) $\dfrac{\sin i}{\sin r}$ 保持不變。\\(3) $i-r$ 保持不變。',
            r'A ray of light travels from air into a glass block. The angle of incidence $i$ is gradually increased from $20^\circ$ to $60^\circ$. Which of the following statements are correct?\\(1) The angle of refraction $r$ increases.\\(2) $\dfrac{\sin i}{\sin r}$ remains unchanged.\\(3) $i-r$ remains unchanged.',
            st('12'), [st('1'), st('2'), st('123')], 'D',
            r'$\sin r=\dfrac{\sin i}{n}$，$i$ 增大則 $r$ 增大：(1) 正確。$\dfrac{\sin i}{\sin r}=n$ 為常數：(2) 正確。例如 $n=1.5$：$i=20^\circ$ 時 $r=13.2^\circ$，$i-r=6.8^\circ$；$i=60^\circ$ 時 $r=35.3^\circ$，$i-r=24.7^\circ$，(3) 錯誤。',
            r'$\sin r=\dfrac{\sin i}{n}$, so $r$ increases as $i$ increases: (1) is correct. $\dfrac{\sin i}{\sin r}=n$ is constant: (2) is correct. E.g. for $n=1.5$: $i=20^\circ$ gives $r=13.2^\circ$, $i-r=6.8^\circ$; $i=60^\circ$ gives $r=35.3^\circ$, $i-r=24.7^\circ$: (3) is incorrect.'))
CK.append((A1(asn(sn(20) / 1.5)), 13.2))
CK.append((A1(asn(sn(60) / 1.5)), 35.3))

# S8 平行玻璃塊射出角
r_s8 = asn(sn(45) / 1.6)
Q.append(mc(1, r'一條光線以入射角 $45^\circ$ 射入一塊兩面平行的玻璃塊（折射率 $=1.60$），然後由對面射回空氣。射出光線與法線的夾角是多少？',
            r'A ray of light enters a parallel-sided glass block (refractive index $=1.60$) at an angle of incidence of $45^\circ$ and then emerges from the opposite face into air. What is the angle between the emergent ray and the normal?',
            dg(45), [dg(A1(r_s8)), dg(A1(90 - r_s8)), dg(A1(45 / 1.6))], 'A',
            r'在第一面 $\sin45^\circ=1.60\sin r$；兩面平行，光線在第二面的入射角亦是 $r$，$1.60\sin r=\sin e$，故 $e=45^\circ$，射出光線與入射光線平行。B：玻璃內的角 $%s$；C：玻璃內光線與界面的夾角；D：直接把角度除以 1.60。' % dg(A1(r_s8)),
            r'At the first face $\sin45^\circ=1.60\sin r$; the faces are parallel, so the angle of incidence at the second face is also $r$, and $1.60\sin r=\sin e$, giving $e=45^\circ$: the emergent ray is parallel to the incident ray. B: the angle inside the glass, $%s$; C: the angle between the ray in the glass and the surface; D: divides the angle by 1.60.' % dg(A1(r_s8))))

# S9 由液體到玻璃求 n（難）
nl_s9 = 1.60 * sn(28) / sn(32)
Q.append(mc(3, r'一條光線由某液體射入折射率為 1.60 的玻璃。光線在液體中與法線成 $32^\circ$，在玻璃中與法線成 $28^\circ$。該液體的折射率是多少？',
            r'A ray of light travels from a liquid into glass of refractive index 1.60. The ray makes $32^\circ$ with the normal in the liquid and $28^\circ$ with the normal in the glass. What is the refractive index of the liquid?',
            sf(nl_s9), [sf(1.60 * sn(32) / sn(28)), sf(sn(28) / sn(32)), sf(1.60 * 28 / 32)], 'B',
            r'$n_\text{液}\sin32^\circ=1.60\sin28^\circ$，$n_\text{液}=%s$。A：把兩個角對調；C：漏乘玻璃的折射率；D：用角度代替 sin。' % sf(nl_s9),
            r'$n_\text{l}\sin32^\circ=1.60\sin28^\circ$, $n_\text{l}=%s$. A: angles swapped; C: forgets the refractive index of glass; D: uses angles instead of sines.' % sf(nl_s9)))

# S10 求入射角
i_s10 = asn(2.42 * sn(20))
Q.append(mc(2, r'一條光線由空氣射入鑽石（折射率 $=2.42$），折射角為 $20^\circ$。入射角是多少？',
            r'A ray of light travels from air into diamond (refractive index $=2.42$). The angle of refraction is $20^\circ$. What is the angle of incidence?',
            dg(A1(i_s10)), [dg(A1(asn(sn(20) / 2.42))), dg(A1(20 * 2.42)), dg(A1(90 - i_s10))], 'C',
            r'$\sin i=2.42\sin20^\circ=%s$，$i=%s$。A：除以 2.42（比例倒轉，得出的角比折射角還小）；B：直接把角度乘以 2.42；D：與界面的夾角。' % (dp(2.42 * sn(20), 3), dg(A1(i_s10))),
            r'$\sin i=2.42\sin20^\circ=%s$, $i=%s$. A: divides by 2.42 (ratio inverted, giving an angle smaller than $r$); B: multiplies the angle by 2.42; D: the angle with the surface.' % (dp(2.42 * sn(20), 3), dg(A1(i_s10)))))

# S11 判斷：X→Y，30°→45°
Q.append(mc(2, r'一條光線由介質 X 射入介質 Y，入射角為 $30^\circ$，折射角為 $45^\circ$。下列哪些陳述是正確的？\\(1) X 的折射率大於 Y 的折射率。\\(2) $\dfrac{n_X}{n_Y}=%s$\\(3) 光在 Y 中的速率大於在 X 中的速率。' % sf(sn(45) / sn(30)),
            r'A ray of light travels from medium X into medium Y. The angle of incidence is $30^\circ$ and the angle of refraction is $45^\circ$. Which of the following statements are correct?\\(1) The refractive index of X is greater than that of Y.\\(2) $\dfrac{n_X}{n_Y}=%s$\\(3) The speed of light in Y is greater than that in X.' % sf(sn(45) / sn(30)),
            st('123'), [st('12'), st('13'), st('2')], 'D',
            r'$n_X\sin30^\circ=n_Y\sin45^\circ$，$\dfrac{n_X}{n_Y}=\dfrac{\sin45^\circ}{\sin30^\circ}=%s>1$：(1)、(2) 正確。$v\propto\dfrac1n$，光在 Y 中較快：(3) 正確。' % sf(sn(45) / sn(30)),
            r'$n_X\sin30^\circ=n_Y\sin45^\circ$, so $\dfrac{n_X}{n_Y}=\dfrac{\sin45^\circ}{\sin30^\circ}=%s>1$: (1) and (2) are correct. $v\propto\dfrac1n$, so light is faster in Y: (3) is correct.' % sf(sn(45) / sn(30))))

# S12 垂直射入
Q.append(mc(1, r'一條光線沿法線射向一塊玻璃（折射率 $=1.50$）的表面。折射角是多少？',
            r'A ray of light strikes the surface of a glass block (refractive index $=1.50$) along the normal. What is the angle of refraction?',
            dg(0), [dg(90), dg(A1(asn(1 / 1.5))), dg(45)], 'A',
            r'沿法線射入時入射角為 $0^\circ$，$\sin r=\dfrac{\sin0^\circ}{1.50}=0$，折射角為 $0^\circ$，光線不偏折。B：把「垂直於界面」誤當作與法線成 $90^\circ$；C：$\sin r=\dfrac{1}{1.50}$ 是把入射角當作 $90^\circ$；D：沒有根據。',
            r'Along the normal the angle of incidence is $0^\circ$, $\sin r=\dfrac{\sin0^\circ}{1.50}=0$, so the angle of refraction is $0^\circ$ and the ray is undeviated. B: confuses "perpendicular to the surface" with $90^\circ$ to the normal; C: $\sin r=\dfrac{1}{1.50}$ takes the angle of incidence as $90^\circ$; D: no basis.'))

# S13 等邊稜鏡（難）
pz13, e13 = prism60('zh', 45, 1.50, lab_e=r'$e$')
pe13, _ = prism60('en', 45, 1.50, lab_e=r'$e$')
r13a = asn(sn(45) / 1.5)
Q.append(mc(3, r'一條光線以入射角 $45^\circ$ 射入一個等邊三角形玻璃稜鏡（折射率 $=1.50$），然後由另一面射出，如圖所示。射出角 $e$ 是多少？',
            r'A ray of light enters an equilateral glass prism (refractive index $=1.50$) at an angle of incidence of $45^\circ$ and leaves from another face, as shown. What is the angle of emergence $e$?',
            dg(A1(e13)), [dg(45), dg(A1(60 - r13a)), dg(A1(90 - e13))], 'B',
            r'第一面：$\sin r_1=\dfrac{\sin45^\circ}{1.50}$，$r_1=%s$。兩條法線的夾角與稜鏡頂角相同，$r_2=60^\circ-r_1=%s$。第二面：$\sin e=1.50\sin r_2$，$e=%s$。A：誤以為像平行玻璃塊一樣射出角等於入射角；C：稜鏡內第二面的入射角；D：與稜鏡面的夾角。' % (dg(A1(r13a)), dg(A1(60 - r13a)), dg(A1(e13))),
            r'First face: $\sin r_1=\dfrac{\sin45^\circ}{1.50}$, $r_1=%s$. The angle between the two normals equals the apex angle, so $r_2=60^\circ-r_1=%s$. Second face: $\sin e=1.50\sin r_2$, $e=%s$. A: wrongly treats the prism like a parallel block; C: the angle of incidence inside at the second face; D: the angle with the prism face.' % (dg(A1(r13a)), dg(A1(60 - r13a)), dg(A1(e13))),
            fig_zh=pz13, fig_en=pe13))

# S14 反射光線與折射光線夾角
r_s14 = asn(sn(50) / 1.5)
Q.append(mc(2, r'一條光線由空氣以入射角 $50^\circ$ 射向玻璃（折射率 $=1.50$），部分光被反射，部分光折射入玻璃，如圖所示。反射光線與折射光線之間的夾角是多少？',
            r'A ray of light in air strikes glass (refractive index $=1.50$) at an angle of incidence of $50^\circ$. Part of the light is reflected and part is refracted into the glass, as shown. What is the angle between the reflected ray and the refracted ray?',
            dg(A1(180 - 50 - r_s14)), [dg(A1(50 + r_s14)), dg(A1(50 - r_s14)), dg(A1(90 - r_s14))], 'C',
            r'折射角 $r$：$\sin r=\dfrac{\sin50^\circ}{1.50}$，$r=%s$。反射光線與界面成 $40^\circ$，折射光線與界面成 $90^\circ-r$，兩者夾角 $=40^\circ+(90^\circ-r)=180^\circ-50^\circ-r=%s$。A：把兩個角相加；B：入射角與折射角之差（偏向角）；D：只計折射光線與界面的夾角。' % (dg(A1(r_s14)), dg(A1(180 - 50 - r_s14))),
            r'Angle of refraction: $\sin r=\dfrac{\sin50^\circ}{1.50}$, $r=%s$. The reflected ray makes $40^\circ$ with the surface and the refracted ray makes $90^\circ-r$, so the angle between them $=40^\circ+(90^\circ-r)=180^\circ-50^\circ-r=%s$. A: adds the two angles; B: the difference (deviation); D: only the angle between the refracted ray and the surface.' % (dg(A1(r_s14)), dg(A1(180 - 50 - r_s14))),
            **figs(bnd, 50, r_s14, ('空氣', 'air'), ('玻璃', 'glass'), la=r'$50^\circ$', refl=True)))

# S15 空氣→水
r_s15 = asn(sn(30) / 1.33)
Q.append(mc(1, r'一條光線由空氣以入射角 $30^\circ$ 射入水中（水的折射率 $=1.33$）。折射角是多少？',
            r'A ray of light travels from air into water (refractive index of water $=1.33$) at an angle of incidence of $30^\circ$. What is the angle of refraction?',
            dg(A1(r_s15)), [dg(A1(30 / 1.33)), dg(A1(asn(1.33 * sn(30)))), dg(A1(90 - r_s15))], 'D',
            r'$\sin r=\dfrac{\sin30^\circ}{1.33}=%s$，$r=%s$。A：直接把角度除以 1.33；B：比例倒轉；C：與水面的夾角。' % (dp(sn(30) / 1.33, 3), dg(A1(r_s15))),
            r'$\sin r=\dfrac{\sin30^\circ}{1.33}=%s$, $r=%s$. A: divides the angle by 1.33; B: ratio inverted; C: the angle with the water surface.' % (dp(sn(30) / 1.33, 3), dg(A1(r_s15)))))

# S16 偏向角
r_s16 = asn(sn(60) / 1.5)
Q.append(mc(2, r'一條光線由空氣以入射角 $60^\circ$ 射入折射率為 1.50 的玻璃。光線進入玻璃時偏折了多少度（即偏向角）？',
            r'A ray of light travels from air into glass of refractive index 1.50 at an angle of incidence of $60^\circ$. Through what angle is the ray deviated on entering the glass?',
            dg(A1(60 - r_s16)), [dg(A1(r_s16)), dg(A1(60 - 60 / 1.5)), dg(A1(90 - r_s16))], 'B',
            r'$\sin r=\dfrac{\sin60^\circ}{1.50}$，$r=%s$，偏向角 $=i-r=%s$。A：折射角本身；C：用 $r=\dfrac{60^\circ}{1.50}$；D：折射光線與界面的夾角。' % (dg(A1(r_s16)), dg(A1(60 - r_s16))),
            r'$\sin r=\dfrac{\sin60^\circ}{1.50}$, $r=%s$, deviation $=i-r=%s$. A: the angle of refraction itself; C: uses $r=\dfrac{60^\circ}{1.50}$; D: the angle between the refracted ray and the surface.' % (dg(A1(r_s16)), dg(A1(60 - r_s16)))))

# S17 兩層未知（難）
nB17 = sn(45) / sn(32)
Q.append(mc(3, r'一條光線由空氣以入射角 $45^\circ$ 射入透明層 A，再進入透明層 B，兩個界面互相平行。光線在 A 和 B 中與法線的夾角分別為 $28^\circ$ 和 $32^\circ$，如圖所示。B 的折射率是多少？',
            r'A ray of light travels from air into a transparent layer A at an angle of incidence of $45^\circ$, and then into a transparent layer B. The two boundaries are parallel. The angles between the ray and the normal in A and B are $28^\circ$ and $32^\circ$ respectively, as shown. What is the refractive index of B?',
            sf(nB17), [sf(sn(45) / sn(28)), sf(sn(32) / sn(28)), sf(45 / 32)], 'C',
            r'$1\times\sin45^\circ=n_A\sin28^\circ=n_B\sin32^\circ$，故 $n_B=\dfrac{\sin45^\circ}{\sin32^\circ}=%s$（不用先求 $n_A$）。A：這是 A 的折射率；B：$\dfrac{\sin32^\circ}{\sin28^\circ}$ 只是 $\dfrac{n_A}{n_B}$，不是 $n_B$；D：用角度之比。' % sf(nB17),
            r'$1\times\sin45^\circ=n_A\sin28^\circ=n_B\sin32^\circ$, so $n_B=\dfrac{\sin45^\circ}{\sin32^\circ}=%s$ (no need to find $n_A$ first). A: the refractive index of A; B: $\dfrac{\sin32^\circ}{\sin28^\circ}$ is only $\dfrac{n_A}{n_B}$, not $n_B$; D: ratio of angles.' % sf(nB17),
            **figs(layers, [('空氣', 'air'), ('A', 'A'), ('B', 'B'), ('空氣', 'air')], [45, 28, 32, 45], alab=[r'$45^\circ$', r'$28^\circ$', r'$32^\circ$', None], h=1.8, top=1.5, bot=1.2)))

# ---------- snell SQ ----------
# SSQ1 角由界面量起
r_q1 = asn(sn(48) / 1.55)
Q.append(sq(1, r'一條光線由空氣射入玻璃（折射率 $=1.55$），入射光線與玻璃表面成 $42^\circ$，如圖所示。',
            r'A ray of light travels from air into glass (refractive index $=1.55$). The incident ray makes $42^\circ$ with the glass surface, as shown.',
            [P(1, 1, r'寫出入射角。', r'State the angle of incidence.', r'$90^\circ-42^\circ=48^\circ$ \quad 1A', r'$90^\circ-42^\circ=48^\circ$ \quad 1A', '1A'),
             P(2, 2, r'求折射角。', r'Find the angle of refraction.',
               r'$\sin r=\dfrac{\sin48^\circ}{1.55}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_q1)), r'$\sin r=\dfrac{\sin48^\circ}{1.55}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_q1)), '1M+1A'),
             P(1, 1, r'求折射光線與玻璃表面的夾角。', r'Find the angle between the refracted ray and the glass surface.',
               r'$90^\circ-%s=%s$ \quad 1A' % (dg(A1(r_q1))[1:-1], dg(A1(90 - A1(r_q1)))), r'$90^\circ-%s=%s$ \quad 1A' % (dg(A1(r_q1))[1:-1], dg(A1(90 - A1(r_q1)))), '1A'),
             P(2, 2, r'若入射角增大，折射角及 $\dfrac{\sin i}{\sin r}$ 的值會怎樣改變？', r'If the angle of incidence is increased, how would the angle of refraction and the value of $\dfrac{\sin i}{\sin r}$ change?',
               r'折射角增大 \quad 1A\\ $\dfrac{\sin i}{\sin r}$ 不變（等於玻璃的折射率） \quad 1A', r'The angle of refraction increases. \quad 1A\\ $\dfrac{\sin i}{\sin r}$ is unchanged (equal to the refractive index of the glass). \quad 1A', '1A+1A')],
            **figs(bnd, 48, r_q1, ('空氣', 'air'), ('玻璃', 'glass'), st_=r'$42^\circ$')))

# SSQ2 平行玻璃塊
r_q2 = asn(sn(40) / 1.52)
Q.append(sq(2, r'一條光線以入射角 $40^\circ$ 射入一塊兩面平行的長方形玻璃塊（折射率 $=1.52$），然後由對面射出，如圖所示。',
            r'A ray of light enters a parallel-sided rectangular glass block (refractive index $=1.52$) at an angle of incidence of $40^\circ$ and emerges from the opposite face, as shown.',
            [P(2, 2, r'求光線在上表面的折射角。', r'Find the angle of refraction at the upper face.',
               r'$\sin r=\dfrac{\sin40^\circ}{1.52}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_q2)), r'$\sin r=\dfrac{\sin40^\circ}{1.52}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_q2)), '1M+1A'),
             P(1, 1, r'寫出光線在下表面的入射角。', r'State the angle of incidence at the lower face.',
               r'$%s$（兩面平行，兩條法線平行，屬錯角） \quad 1A' % dg(A1(r_q2))[1:-1], r'$%s$ (the faces and hence the normals are parallel; alternate angles) \quad 1A' % dg(A1(r_q2))[1:-1], '1A'),
             P(2, 2, r'求射出光線與法線的夾角。', r'Find the angle between the emergent ray and the normal.',
               r'$1.52\sin%s^\circ=\sin e$ \quad 1M\\ $e=40^\circ$ \quad 1A' % ang(A1(r_q2)), r'$1.52\sin%s^\circ=\sin e$ \quad 1M\\ $e=40^\circ$ \quad 1A' % ang(A1(r_q2)), '1M+1A'),
             P(2, 2, r'解釋為何射出光線與入射光線平行。', r'Explain why the emergent ray is parallel to the incident ray.',
               r'下表面的入射角等於上表面的折射角，而光由玻璃射回同一介質（空氣） \quad 1\\ 由斯涅耳定律，射出角等於原來的入射角，兩表面平行，所以射出光線與入射光線平行。 \quad 1',
               r'The angle of incidence at the lower face equals the angle of refraction at the upper face, and the light returns to the same medium (air). \quad 1\\ By Snell’s law the angle of emergence equals the original angle of incidence; as the faces are parallel, the emergent ray is parallel to the incident ray. \quad 1', '1+1')],
            **figs(block_fig, 40, 1.52)))

# SSQ3 水→玻璃→空氣
g_q3 = asn(1.33 * sn(30) / 1.50)
a_q3 = asn(1.33 * sn(30))
Q.append(sq(2, r'一個魚缸的底部是一塊平板玻璃（折射率 $=1.50$），缸內盛水（折射率 $=1.33$），缸底下面是空氣。缸內一條光線以 $30^\circ$ 的入射角射向缸底，如圖所示。',
            r'The bottom of a fish tank is a flat glass plate (refractive index $=1.50$). The tank contains water (refractive index $=1.33$) and there is air below the bottom. A ray of light in the water strikes the bottom at an angle of incidence of $30^\circ$, as shown.',
            [P(2, 2, r'求光線在玻璃中與法線的夾角。', r'Find the angle between the ray in the glass and the normal.',
               r'$1.33\sin30^\circ=1.50\sin\theta_g$ \quad 1M\\ $\theta_g=%s$ \quad 1A' % dg(A1(g_q3)), r'$1.33\sin30^\circ=1.50\sin\theta_g$ \quad 1M\\ $\theta_g=%s$ \quad 1A' % dg(A1(g_q3)), '1M+1A'),
             P(2, 2, r'求光線射入空氣後與法線的夾角。', r'Find the angle between the ray and the normal after it enters the air.',
               r'$1.50\sin\theta_g=1\times\sin\theta_a$（$=1.33\sin30^\circ$） \quad 1M\\ $\theta_a=%s$ \quad 1A' % dg(A1(a_q3)), r'$1.50\sin\theta_g=1\times\sin\theta_a$ ($=1.33\sin30^\circ$) \quad 1M\\ $\theta_a=%s$ \quad 1A' % dg(A1(a_q3)), '1M+1A'),
             P(2, 2, r'證明光線在空氣中的方向與玻璃的折射率無關。', r'Show that the direction of the ray in air does not depend on the refractive index of the glass.',
               r'在平行界面上 $n\sin\theta$ 保持不變：$1.33\sin30^\circ=n_g\sin\theta_g=1\times\sin\theta_a$ \quad 1\\ 所以 $\sin\theta_a=1.33\sin30^\circ$，式中沒有 $n_g$。 \quad 1',
               r'$n\sin\theta$ is constant across parallel boundaries: $1.33\sin30^\circ=n_g\sin\theta_g=1\times\sin\theta_a$ \quad 1\\ Hence $\sin\theta_a=1.33\sin30^\circ$, which does not contain $n_g$. \quad 1', '1+1')],
            **figs(layers, [('水', 'water'), ('玻璃', 'glass'), ('空氣', 'air')], [30, g_q3, a_q3], alab=[r'$30^\circ$', None, None], h=1.0, top=1.8, bot=1.6)))


# SSQ4 激光射入魚缸
def tank_fig(L, i, r, depth_lab):
    W, Hh = 7.0, 3.0
    x0 = 2.0
    xq = x0 + Hh * math.tan(R_(r))
    b = PIC + r'\fill[gray!14] (0,-%.2f) rectangle (%.2f,0); \draw[thick] (0,0.6) -- (0,-%.2f) -- (%.2f,-%.2f) -- (%.2f,0.6);' % (Hh, W, Hh, W, Hh, W)
    b += r'\draw (0,0) -- (%.2f,0);' % W
    b += r'\draw[dashed] (%.2f,1.6) -- (%.2f,-%.2f);' % (x0, x0, Hh)
    sx, sy = x0 - 2.2 * sn(i), 2.2 * cs(i)
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\draw[thick,fill=white] (-0.9,-0.2) rectangle (0,0.2);\end{scope}' % (sx, sy, -(90 - i))
    b += r'\node[left] at (%.3f,%.3f) {%s};' % (sx - 0.75, sy + 0.62, tx(('激光筆', 'laser pointer'), L))
    b += ray(sx, sy, x0, 0) + ray(x0, 0, xq, -Hh)
    b += arc(x0, 0, 90, 90 + i, 0.7, r'$%s^\circ$' % ang(i))
    b += r'\fill (%.3f,-%.2f) circle (1.6pt); \node[above right] at (%.3f,-%.2f) {S};' % (xq, Hh, xq, Hh)
    b += r'\node[below left,inner sep=3pt] at (%.2f,0) {%s};' % (W, tx(('水', 'water'), L))
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,-%.2f) node[midway,right] {%s};' % (W + 0.35, W + 0.35, Hh, depth_lab)
    b += r'\draw[gray] (%.2f,0) -- (%.2f,0);' % (W, W + 0.5)
    return b + END


r_q4 = asn(sn(50) / 1.33)
x_q4 = 30.0 * math.tan(R_(r_q4))
Q.append(sq(2, r'一支激光筆把光線射向魚缸的水面，入射角為 $50^\circ$。缸內水深 30.0 cm，水的折射率為 1.33。光線在缸底的 S 點形成光點，如圖所示。',
            r'A laser pointer directs a ray of light at the water surface in a fish tank at an angle of incidence of $50^\circ$. The water is 30.0 cm deep and its refractive index is 1.33. The ray forms a spot S on the bottom of the tank, as shown.',
            [P(2, 2, r'求折射角。', r'Find the angle of refraction.',
               r'$\sin r=\dfrac{\sin50^\circ}{1.33}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_q4)), r'$\sin r=\dfrac{\sin50^\circ}{1.33}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_q4)), '1M+1A'),
             P(2, 2, r'求 S 與入射點正下方缸底位置之間的距離。', r'Find the distance between S and the point on the bottom directly below the point of incidence.',
               r'距離 $=30.0\tan%s$ \quad 1M\\ $=%s$ cm \quad 1A' % (dg(A1(r_q4)), sf(x_q4)), r'Distance $=30.0\tan%s$ \quad 1M\\ $=%s$ cm \quad 1A' % (dg(A1(r_q4)), sf(x_q4)), '1M+1A'),
             P(2, 2, r'把水換成相同深度、折射率較大的透明液體，入射角不變。S 會移近還是移離入射點正下方的位置？解釋你的答案。',
               r'The water is replaced by a transparent liquid of the same depth but with a larger refractive index. The angle of incidence is unchanged. Will S move towards or away from the point directly below the point of incidence? Explain your answer.',
               r'移近 \quad 1A\\ $n$ 較大，$\sin r=\dfrac{\sin i}{n}$ 較小，折射角較小，光線較貼近法線。 \quad 1',
               r'Towards it \quad 1A\\ With a larger $n$, $\sin r=\dfrac{\sin i}{n}$ is smaller, so the angle of refraction is smaller and the ray stays closer to the normal. \quad 1', '1A+1')],
            **figs(tank_fig, 50, r_q4, '30.0 cm')))

# SSQ5 液體到空氣（無圖，難）
n_q5 = sn(43) / sn(30)
e_q5 = asn(float(sf(n_q5)) * sn(40))
Q.append(sq(3, r'一條光線在某透明液體中以 $30.0^\circ$ 的入射角射向液面，射入空氣後與法線成 $43.0^\circ$。（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'A ray of light in a transparent liquid strikes the liquid surface at an angle of incidence of $30.0^\circ$. After entering the air, it makes $43.0^\circ$ with the normal. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(2, 2, r'求液體的折射率。', r'Find the refractive index of the liquid.',
               r'$n\sin30.0^\circ=\sin43.0^\circ$ \quad 1M\\ $n=%s$ \quad 1A' % sf(n_q5), r'$n\sin30.0^\circ=\sin43.0^\circ$ \quad 1M\\ $n=%s$ \quad 1A' % sf(n_q5), '1M+1A'),
             P(2, 2, r'求光在液體中的速率。', r'Find the speed of light in the liquid.',
               r'$v=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(n_q5), sci(c / n_q5)), r'$v=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(n_q5), sci(c / n_q5)), '1M+1A'),
             P(2, 2, r'若光線在液體中的入射角增至 $40.0^\circ$，求它射入空氣後與法線的夾角。', r'If the angle of incidence in the liquid is increased to $40.0^\circ$, find the angle between the ray in air and the normal.',
               r'$\sin\theta=%s\sin40.0^\circ=%s$ \quad 1M\\ $\theta=%s$（用未捨入的 $n$ 得 %s，兩者皆接受） \quad 1A' % (sf(n_q5), dp(float(sf(n_q5)) * sn(40), 3), dg(A1(e_q5)), dg(A1(asn(n_q5 * sn(40))))), r'$\sin\theta=%s\sin40.0^\circ=%s$ \quad 1M\\ $\theta=%s$ (%s if the unrounded $n$ is used; accept either) \quad 1A' % (sf(n_q5), dp(float(sf(n_q5)) * sn(40), 3), dg(A1(e_q5)), dg(A1(asn(n_q5 * sn(40))))), '1M+1A')]))

# SSQ6 直角稜鏡
pz6, e6 = prism_rt('zh', 1.50)
pe6, _ = prism_rt('en', 1.50)
Q.append(sq(2, r'圖中 ABC 為一個玻璃稜鏡（折射率 $=1.50$），$\angle$B $=90^\circ$，$\angle$C $=60^\circ$。一條光線平行於 BC 垂直射入 AB 面，再由 AC 面射出。',
            r'ABC is a glass prism (refractive index $=1.50$) with $\angle$B $=90^\circ$ and $\angle$C $=60^\circ$. A ray of light parallel to BC enters face AB perpendicularly and leaves from face AC.',
            [P(1, 1, r'解釋為何光線射入 AB 面時沒有偏折。', r'Explain why the ray is not bent when it enters face AB.',
               r'光線沿 AB 面的法線射入，入射角為 0，折射角亦為 0。 \quad 1', r'The ray travels along the normal to AB; the angle of incidence is 0, so the angle of refraction is also 0. \quad 1', '1'),
             P(1, 1, r'求光線在 AC 面的入射角。', r'Find the angle of incidence of the ray at face AC.',
               r'光線與 AC 成 $60^\circ$，入射角 $=90^\circ-60^\circ=30^\circ$ \quad 1A', r'The ray makes $60^\circ$ with AC, so the angle of incidence $=90^\circ-60^\circ=30^\circ$ \quad 1A', '1A'),
             P(2, 2, r'求光線由 AC 面射出時的折射角。', r'Find the angle of refraction when the ray leaves face AC.',
               r'$1.50\sin30^\circ=\sin e$ \quad 1M\\ $e=%s$ \quad 1A' % dg(A1(e6)), r'$1.50\sin30^\circ=\sin e$ \quad 1M\\ $e=%s$ \quad 1A' % dg(A1(e6)), '1M+1A'),
             P(2, 2, r'光線穿過稜鏡後偏離原來方向多少度？它向 BC 偏折還是遠離 BC 偏折？', r'Through what angle is the ray deviated from its original direction after passing through the prism? Is it bent towards or away from BC?',
               r'偏向角 $=%s-30^\circ=%s$ \quad 1A\\ 向 BC（稜鏡底部）偏折 \quad 1A' % (dg(A1(e6))[1:-1], dg(A1(A1(e6) - 30))), r'Deviation $=%s-30^\circ=%s$ \quad 1A\\ Towards BC (the base of the prism) \quad 1A' % (dg(A1(e6))[1:-1], dg(A1(A1(e6) - 30))), '1A+1A')],
            fig_zh=pz6, fig_en=pe6))

# SSQ7 i/r 與 sin i/sin r（表，難）
i7 = [20, 50, 70]
r7 = [A1(asn(sn(x) / 1.5)) for x in i7]
ir7 = [sf(a / b) for a, b in zip(i7, r7)]
sr7 = [sf(sn(a) / sn(b)) for a, b in zip(i7, r7)]
tb_q7z = tab([[r'入射角 $i$', r'$20^\circ$', r'$50^\circ$', r'$70^\circ$'], [r'折射角 $r$'] + [dg(x) for x in r7]])
tb_q7e = tab([[r'Angle of incidence $i$', r'$20^\circ$', r'$50^\circ$', r'$70^\circ$'], [r'Angle of refraction $r$'] + [dg(x) for x in r7]])
Q.append(sq(3, r'一名學生讓光線由空氣射入一塊玻璃，量得下表數據。他聲稱「玻璃的折射率等於 $\dfrac{i}{r}$」。',
            r'A student directs rays of light from air into a glass block and obtains the data in the table. He claims that "the refractive index of the glass equals $\dfrac{i}{r}$".',
            [P(2, 2, r'計算每組數據的 $\dfrac{i}{r}$。', r'Calculate $\dfrac{i}{r}$ for each set of data.',
               r'%s、%s、%s \quad 2A（全對 2A，兩個對 1A）' % tuple(ir7), r'%s, %s, %s \quad 2A (all correct 2A; two correct 1A)' % tuple(ir7), '2A'),
             P(2, 2, r'計算每組數據的 $\dfrac{\sin i}{\sin r}$。', r'Calculate $\dfrac{\sin i}{\sin r}$ for each set of data.',
               r'%s、%s、%s \quad 2A（全對 2A，兩個對 1A）' % tuple(sr7), r'%s, %s, %s \quad 2A (all correct 2A; two correct 1A)' % tuple(sr7), '2A'),
             P(2, 2, r'評論該學生的聲稱。', r'Comment on the student’s claim.',
               r'$\dfrac ir$ 隨 $i$ 改變，不是常數，不能代表折射率 \quad 1\\ $\dfrac{\sin i}{\sin r}$ 是常數（約 1.50），符合斯涅耳定律，折射率應為 $\dfrac{\sin i}{\sin r}$。 \quad 1',
               r'$\dfrac ir$ changes with $i$ and is not a constant, so it cannot be the refractive index. \quad 1\\ $\dfrac{\sin i}{\sin r}$ is constant (about 1.50), in agreement with Snell’s law; the refractive index is $\dfrac{\sin i}{\sin r}$. \quad 1', '1+1')],
            fig_zh=tb_q7z, fig_en=tb_q7e))
assert len(set(sr7)) == 1 and sr7[0] == '1.50', sr7

# SSQ8 玻璃→水
w_q8 = asn(1.60 * sn(35) / 1.33)
Q.append(sq(2, r'一條光線在玻璃（折射率 $=1.60$）中以 $35^\circ$ 的入射角射向玻璃與水（折射率 $=1.33$）的界面，如圖所示。',
            r'A ray of light in glass (refractive index $=1.60$) strikes the glass–water boundary (refractive index of water $=1.33$) at an angle of incidence of $35^\circ$, as shown.',
            [P(2, 2, r'光線進入水後偏向還是偏離法線？解釋你的答案。', r'Does the ray bend towards or away from the normal after entering the water? Explain your answer.',
               r'偏離法線 \quad 1A\\ 水的折射率較玻璃小，光由光密介質進入光疏介質，速率增大。 \quad 1', r'Away from the normal \quad 1A\\ Water has a smaller refractive index than glass; light goes from an optically denser to a less dense medium and speeds up. \quad 1', '1A+1'),
             P(2, 2, r'求光線在水中的折射角 $\theta$。', r'Find the angle of refraction $\theta$ in the water.',
               r'$1.60\sin35^\circ=1.33\sin\theta$ \quad 1M\\ $\theta=%s$ \quad 1A' % dg(A1(w_q8)), r'$1.60\sin35^\circ=1.33\sin\theta$ \quad 1M\\ $\theta=%s$ \quad 1A' % dg(A1(w_q8)), '1M+1A'),
             P(2, 2, r'若把水換成折射率為 1.60 的透明液體，描述光線進入液體後的路徑，並解釋。', r'If the water is replaced by a transparent liquid of refractive index 1.60, describe the path of the ray after entering the liquid and explain.',
               r'光線沿直線前進，不偏折 \quad 1\\ 兩種介質折射率相同，光速相同；$1.60\sin35^\circ=1.60\sin\theta$，$\theta=35^\circ$。 \quad 1', r'The ray goes straight on without bending. \quad 1\\ The two media have the same refractive index, so the speed is the same; $1.60\sin35^\circ=1.60\sin\theta$ gives $\theta=35^\circ$. \quad 1', '1+1')],
            **figs(bnd, 35, w_q8, ('玻璃', 'glass'), ('水', 'water'), la=r'$35^\circ$', lb=r'$\theta$')))


# SSQ9 泳池燈（難）
def pool_fig(L):
    Hh, x1 = 3.35, 1.56  # 發光點深 2.00 m -> 2.6 單位，1.20 m -> 1.56
    b = PIC + r'\fill[gray!14] (-1.2,-%.2f) rectangle (5.0,0); \draw[thick] (-1.2,0) -- (5.0,0); \draw[thick] (-1.2,-%.2f) -- (5.0,-%.2f);' % (Hh, Hh, Hh)
    b += bulb(0, -Hh + 0.52, scale=0.55)
    b += r'\node[left,inner sep=6pt] at (-0.15,-%.2f) {%s};' % (Hh - 0.4, tx(('燈 L', 'lamp L'), L))
    e = asn(1.33 * math.sin(math.atan(1.2 / 2.0)))
    b += ray(0, -Hh + 0.75, x1, 0) + ray(x1, 0, x1 + 2.0 * sn(e), 2.0 * cs(e))
    b += r'\draw[dashed] (%.2f,1.5) -- (%.2f,-1.6);' % (x1, x1)
    b += r'\draw[dashed,gray] (0,-%.2f) -- (0,0.4);' % (Hh - 0.75)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0.3) -- (%.2f,0.3) node[midway,above] {1.20 m};' % x1
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-0.95,0) -- (-0.95,-%.2f) node[midway,left] {2.00 m};' % (Hh - 0.75)
    b += r'\fill (%.2f,0) circle (1.4pt); \node[below right] at (%.2f,0) {P};' % (x1, x1)
    b += r'\node[above left,inner sep=3pt] at (5.0,0) {%s}; \node[below left,inner sep=3pt] at (5.0,0) {%s};' % (tx(('空氣', 'air'), L), tx(('水', 'water'), L))
    return b + END


i_q9 = D_(math.atan(1.2 / 2.0))
e_q9 = asn(1.33 * sn(A1(i_q9)))
Q.append(sq(3, r'泳池底部有一盞燈 L。燈發出的一條光線射到水面上的 P 點，P 點與 L 的水平距離為 1.20 m，L 的發光點在水面下 2.00 m，如圖所示。水的折射率為 1.33。',
            r'A lamp L is at the bottom of a swimming pool. A ray from the lamp strikes point P on the water surface. P is 1.20 m horizontally from L and the light-emitting point of L is 2.00 m below the surface, as shown. The refractive index of water is 1.33.',
            [P(2, 2, r'求光線在 P 點的入射角。', r'Find the angle of incidence of the ray at P.',
               r'$\tan i=\dfrac{1.20}{2.00}$ \quad 1M\\ $i=%s$ \quad 1A' % dg(A1(i_q9)), r'$\tan i=\dfrac{1.20}{2.00}$ \quad 1M\\ $i=%s$ \quad 1A' % dg(A1(i_q9)), '1M+1A'),
             P(2, 2, r'求光線射入空氣後的折射角。', r'Find the angle of refraction after the ray enters the air.',
               r'$\sin r=1.33\sin%s$ \quad 1M\\ $r=%s$ \quad 1A' % (dg(A1(i_q9)), dg(A1(e_q9))), r'$\sin r=1.33\sin%s$ \quad 1M\\ $r=%s$ \quad 1A' % (dg(A1(i_q9)), dg(A1(e_q9))), '1M+1A'),
             P(2, 2, r'池邊的人看見這條光線。解釋為何他判斷的燈的位置與燈的真實位置不同。', r'A person at the poolside sees this ray. Explain why the position of the lamp he judges differs from its actual position.',
               r'光線離開水面時偏離法線 \quad 1\\ 人眼以為光沿直線傳播，把射出光線向後延長，所以覺得燈在較淺／較近的位置。 \quad 1',
               r'The ray bends away from the normal on leaving the water. \quad 1\\ The eye assumes light travels in straight lines and traces the emergent ray backwards, so the lamp appears at a shallower position. \quad 1', '1+1')],
            **figs(pool_fig)))

# SSQ10 空氣→冰→水（結冰的池塘）
ni10, nw10, i10 = 1.31, 1.33, 55
o_q10 = asn(sn(i10) / ni10)
w_q10 = asn(sn(i10) / nw10)
Q.append(sq(2, r'冬天，一個池塘的水面結了一層冰（折射率 $=%s$），冰下的水的折射率為 %s。一條光線由空氣以入射角 $%d^\circ$ 射入冰層，再進入水中，如圖所示。' % (sf(ni10), sf(nw10), i10),
            r'In winter, a layer of ice (refractive index $=%s$) forms on the surface of a pond, and the water under the ice has a refractive index of %s. A ray of light travels from air into the ice at an angle of incidence of $%d^\circ$ and then into the water, as shown.' % (sf(ni10), sf(nw10), i10),
            [P(2, 2, r'求光線在冰中與法線的夾角。', r'Find the angle between the ray in the ice and the normal.',
               r'$\sin%d^\circ=%s\sin\theta_i$ \quad 1M\\ $\theta_i=%s$ \quad 1A' % (i10, sf(ni10), dg(A1(o_q10))), r'$\sin%d^\circ=%s\sin\theta_i$ \quad 1M\\ $\theta_i=%s$ \quad 1A' % (i10, sf(ni10), dg(A1(o_q10))), '1M+1A'),
             P(2, 2, r'求光線在水中與法線的夾角。', r'Find the angle between the ray in the water and the normal.',
               r'$%s\sin\theta_i=%s\sin\theta_w$（$=\sin%d^\circ$） \quad 1M\\ $\theta_w=%s$ \quad 1A' % (sf(ni10), sf(nw10), i10, dg(A1(w_q10))), r'$%s\sin\theta_i=%s\sin\theta_w$ ($=\sin%d^\circ$) \quad 1M\\ $\theta_w=%s$ \quad 1A' % (sf(ni10), sf(nw10), i10, dg(A1(w_q10))), '1M+1A'),
             P(2, 2, r'光線在冰與水的界面上偏向還是偏離法線？解釋你的答案。', r'At the ice–water boundary, does the ray bend towards or away from the normal? Explain your answer.',
               r'偏向法線 \quad 1A\\ 水的折射率（%s）大於冰（%s），光由光疏介質進入光密介質。 \quad 1' % (sf(nw10), sf(ni10)), r'Towards the normal \quad 1A\\ Water (%s) has a larger refractive index than ice (%s); light goes from a less dense to a denser medium. \quad 1' % (sf(nw10), sf(ni10)), '1A+1')],
            **figs(layers, [('空氣', 'air'), ('冰', 'ice'), ('水', 'water')], [i10, o_q10, w_q10], alab=[r'$%d^\circ$' % i10, None, None], h=1.0, top=1.4, bot=1.6)))
assert w_q10 < o_q10
CK.append((float(dp(o_q10, 1)), 38.7))
CK.append((float(dp(w_q10, 1)), 38.0))

# ---------- snell S ----------
r_ss1 = asn(sn(45) / 1.31)
Q.append(s(1, 2, 3, r'一條光線由空氣以入射角 $45^\circ$ 射入冰（折射率 $=1.31$）。求折射角。', r'A ray of light travels from air into ice (refractive index $=1.31$) at an angle of incidence of $45^\circ$. Find the angle of refraction.',
           r'$\sin r=\dfrac{\sin45^\circ}{1.31}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_ss1)), r'$\sin r=\dfrac{\sin45^\circ}{1.31}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_ss1))))
n_ss2 = sn(55) / sn(33)
Q.append(s(1, 2, 3, r'一條光線由空氣射入某透明物料，入射角為 $55^\circ$，折射角為 $33^\circ$。求該物料的折射率。', r'A ray of light travels from air into a transparent material. The angle of incidence is $55^\circ$ and the angle of refraction is $33^\circ$. Find the refractive index of the material.',
           r'$n=\dfrac{\sin55^\circ}{\sin33^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n_ss2), r'$n=\dfrac{\sin55^\circ}{\sin33^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n_ss2)))
r_ss3 = asn(1.33 * sn(28))
Q.append(s(2, 2, 3, r'池中一條光線以 $28^\circ$ 的入射角射向水面並進入空氣。水的折射率為 1.33。求光線在空氣中的折射角。', r'A ray of light in a pond strikes the water surface at an angle of incidence of $28^\circ$ and enters the air. The refractive index of water is 1.33. Find the angle of refraction in air.',
           r'$1.33\sin28^\circ=\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_ss3)), r'$1.33\sin28^\circ=\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_ss3))))
r_ss4 = asn(1.58 * sn(30) / 1.33)
Q.append(s(2, 2, 3, r'一條光線在折射率為 1.58 的玻璃中以 $30^\circ$ 的入射角射向玻璃與水（折射率 $=1.33$）的界面。求光線在水中的折射角。', r'A ray of light in glass of refractive index 1.58 strikes a glass–water boundary (refractive index of water $=1.33$) at an angle of incidence of $30^\circ$. Find the angle of refraction in the water.',
           r'$1.58\sin30^\circ=1.33\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_ss4)), r'$1.58\sin30^\circ=1.33\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_ss4))))
i_ss5 = asn(1.65 * sn(25))
Q.append(s(2, 2, 3, r'一條光線由空氣射入折射率為 1.65 的玻璃後，折射角為 $25^\circ$。求入射角。', r'A ray of light travels from air into glass of refractive index 1.65. The angle of refraction is $25^\circ$. Find the angle of incidence.',
           r'$\sin i=1.65\sin25^\circ$ \quad 1M\\ $i=%s$ \quad 1A' % dg(A1(i_ss5)), r'$\sin i=1.65\sin25^\circ$ \quad 1M\\ $i=%s$ \quad 1A' % dg(A1(i_ss5))))
r_ss6 = asn(sn(50) / 1.47)
Q.append(s(2, 3, 4, r'一條光線由空氣射向油面，光線與油面成 $40^\circ$。油的折射率為 1.47。求折射角。', r'A ray of light in air strikes the surface of some oil, making $40^\circ$ with the oil surface. The refractive index of the oil is 1.47. Find the angle of refraction.',
           r'入射角 $=90^\circ-40^\circ=50^\circ$ \quad 1A\\ $\sin r=\dfrac{\sin50^\circ}{1.47}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_ss6)), r'Angle of incidence $=90^\circ-40^\circ=50^\circ$ \quad 1A\\ $\sin r=\dfrac{\sin50^\circ}{1.47}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_ss6))))
i_ss7 = D_(math.atan(1.60))
Q.append(s(3, 3, 5, r'一條光線由空氣射向折射率為 1.60 的玻璃，部分光被反射，部分光折射入玻璃。若反射光線與折射光線互相垂直，求入射角。', r'A ray of light in air strikes glass of refractive index 1.60. Part of the light is reflected and part is refracted into the glass. If the reflected ray and the refracted ray are perpendicular to each other, find the angle of incidence.',
           r'反射角 $=i$，兩光線互相垂直，故 $i+r=90^\circ$，$r=90^\circ-i$ \quad 1M\\ $\sin i=1.60\sin(90^\circ-i)=1.60\cos i$，$\tan i=1.60$ \quad 1M\\ $i=%s$ \quad 1A' % dg(A1(i_ss7)),
           r'The angle of reflection is $i$; the rays are perpendicular, so $i+r=90^\circ$, $r=90^\circ-i$ \quad 1M\\ $\sin i=1.60\sin(90^\circ-i)=1.60\cos i$, so $\tan i=1.60$ \quad 1M\\ $i=%s$ \quad 1A' % dg(A1(i_ss7))))

# =====================================================================
# 量度折射率的實驗（exp）
# =====================================================================
T = 'exp'

Q.append(mc(1, r'在量度玻璃塊折射率的實驗中，學生繪畫 $\sin i$（縱軸）對 $\sin r$（橫軸）的線圖，其中 $i$ 是空氣中的入射角，$r$ 是玻璃中的折射角。線圖的斜率代表',
            r'In an experiment to measure the refractive index of a glass block, a student plots a graph of $\sin i$ (vertical axis) against $\sin r$ (horizontal axis), where $i$ is the angle of incidence in air and $r$ is the angle of refraction in glass. The slope of the graph represents',
            ('玻璃的折射率。', 'the refractive index of the glass.'),
            [('玻璃折射率的倒數。', 'the reciprocal of the refractive index of the glass.'),
             ('光在玻璃中的速率。', 'the speed of light in the glass.'),
             ('光在空氣中的速率與在玻璃中的速率之差。', 'the difference between the speeds of light in air and in glass.')], 'B',
            r'$\sin i=n\sin r$，$\sin i$ 對 $\sin r$ 的線圖是穿過原點的直線，斜率 $=n$。A：若縱軸是 $\sin r$ 才是 $\dfrac1n$；C、D：斜率沒有單位，不可能是速率。',
            r'$\sin i=n\sin r$, so the graph of $\sin i$ against $\sin r$ is a straight line through the origin with slope $n$. A: would be the case if $\sin r$ were on the vertical axis; C, D: the slope has no unit and cannot be a speed.'))

# E2 sin r 對 sin i 線圖
pts_e2 = [(0.20, 0.13), (0.40, 0.25), (0.60, 0.37), (0.80, 0.50)]
g_e2 = grid_graph(10, 6, 0.1, 0.1, r'$\sin i$', r'$\sin r$', pts=pts_e2, lines=[((0, 0), (0.96, 0.60), None)])
Q.append(mc(2, r'一名學生讓光線由空氣射入一塊透明物料，改變入射角 $i$ 並量度折射角 $r$，得出 $\sin r$ 對 $\sin i$ 的線圖如下。該物料的折射率是多少？',
            r'A student directs rays of light from air into a block of transparent material, varies the angle of incidence $i$ and measures the angle of refraction $r$. The graph of $\sin r$ against $\sin i$ is shown. What is the refractive index of the material?',
            '1.60', ['0.625', '2.56', '0.400'], 'C',
            r'直線經 $(0.80,\,0.50)$，斜率 $=\dfrac{0.50}{0.80}=0.625=\dfrac{\sin r}{\sin i}=\dfrac1n$，$n=\dfrac{1}{0.625}=1.60$。A：把斜率當作 $n$；B：$1.60^2$；D：$0.80\times0.50$。',
            r'The line passes through $(0.80,\,0.50)$, slope $=\dfrac{0.50}{0.80}=0.625=\dfrac{\sin r}{\sin i}=\dfrac1n$, so $n=\dfrac{1}{0.625}=1.60$. A: takes the slope as $n$; B: $1.60^2$; D: $0.80\times0.50$.',
            fig=g_e2))

Q.append(mc(1, r'在用光線箱及玻璃塊量度折射率的實驗中，為何要用一條窄光線，而不是一束闊光束？',
            r'In an experiment to measure refractive index with a ray box and a glass block, why should a narrow ray be used instead of a wide beam?',
            ('可以較準確地標出光線的位置，從而量度角度。', 'The position of the ray can be marked more accurately for measuring the angles.'),
            [('窄光線在玻璃中的速率較大。', 'A narrow ray travels faster in the glass.'),
             ('窄光線不會在玻璃表面發生反射。', 'A narrow ray is not reflected at the glass surface.'),
             ('窄光線的折射率較小。', 'A narrow ray has a smaller refractive index.')], 'D',
            r'窄光線的中心線清楚，方便在紙上用點標出光線路徑，量角較準。光速與光束闊窄無關（A 錯）；任何光線在界面都會有部分反射（B 錯）；折射率是物料的性質，不屬於光線（C 錯）。',
            r'A narrow ray has a clear centre line, so its path can be marked with dots on the paper and the angles measured more accurately. Speed does not depend on beam width (A wrong); partial reflection occurs for any ray (B wrong); refractive index is a property of the material, not of the ray (C wrong).'))

Q.append(mc(2, r'在用大頭針量度長方形玻璃塊折射率的實驗中，學生把 P$_1$、P$_2$ 插在入射光線上，再透過玻璃塊觀察，插上 P$_3$ 和 P$_4$。下列哪些做法是正確的？\\(1) P$_3$ 和 P$_4$ 要插在與透過玻璃塊看到的 P$_1$、P$_2$ 的像成一直線的位置。\\(2) 每對大頭針應盡量插得接近。\\(3) 移走玻璃塊前要先在紙上畫出它的輪廓。',
            r'In an experiment to measure the refractive index of a rectangular glass block using pins, a student places pins P$_1$ and P$_2$ on the incident ray, then looks through the block and places pins P$_3$ and P$_4$. Which of the following practices are correct?\\(1) P$_3$ and P$_4$ should be placed in line with the images of P$_1$ and P$_2$ seen through the block.\\(2) The pins in each pair should be placed as close together as possible.\\(3) The outline of the block should be drawn on the paper before the block is removed.',
            st('13'), [st('1'), st('12'), st('123')], 'A',
            r'(1) 正確：P$_3$、P$_4$ 與 P$_1$、P$_2$ 的像對齊，便定出射出光線。(2) 錯誤：兩枚大頭針應相距較遠，所定的直線方向較準。(3) 正確：要有輪廓才可找出入射點和射出點，畫出玻璃內的折射光線。',
            r'(1) is correct: aligning P$_3$, P$_4$ with the images of P$_1$, P$_2$ locates the emergent ray. (2) is incorrect: pins far apart give a more accurate direction. (3) is correct: the outline is needed to find the points of entry and exit and draw the refracted ray inside the block.'))

Q.append(mc(2, r'一名學生量度光線由空氣射入玻璃時的入射角 $i$ 和折射角 $r$，繪畫 $\sin r$（縱軸）對 $\sin i$（橫軸）的線圖，得出一條穿過原點的直線。下列哪些結論是正確的？\\(1) 玻璃的折射率不隨入射角改變。\\(2) 線圖的斜率等於玻璃的折射率。\\(3) 玻璃的折射率等於斜率的倒數。',
            r'A student measures the angle of incidence $i$ and the angle of refraction $r$ for light travelling from air into glass and plots a graph of $\sin r$ (vertical axis) against $\sin i$ (horizontal axis). A straight line through the origin is obtained. Which of the following conclusions are correct?\\(1) The refractive index of the glass does not change with the angle of incidence.\\(2) The slope of the graph equals the refractive index of the glass.\\(3) The refractive index of the glass equals the reciprocal of the slope.',
            st('13'), [st('12'), st('3'), st('123')], 'B',
            r'穿過原點的直線表示 $\dfrac{\sin r}{\sin i}$ 為常數，即 $n$ 不變：(1) 正確。斜率 $=\dfrac{\sin r}{\sin i}=\dfrac1n$：(2) 錯誤，(3) 正確。',
            r'A straight line through the origin means $\dfrac{\sin r}{\sin i}$ is constant, so $n$ is constant: (1) is correct. Slope $=\dfrac{\sin r}{\sin i}=\dfrac1n$: (2) is incorrect and (3) is correct.'))

# E6 表求 n
i_e6 = [20, 40, 60]
r_e6 = [A1(asn(sn(x) / 1.5)) for x in i_e6]
n_e6 = [sn(a) / sn(b) for a, b in zip(i_e6, r_e6)]
nav6 = sum(n_e6) / 3
irav6 = sum(a / b for a, b in zip(i_e6, r_e6)) / 3
tb_e6z = tab([[r'$i$', r'$20^\circ$', r'$40^\circ$', r'$60^\circ$'], [r'$r$'] + [dg(x) for x in r_e6]])
tb_e6e = tab([[r'$i$', r'$20^\circ$', r'$40^\circ$', r'$60^\circ$'], [r'$r$'] + [dg(x) for x in r_e6]])
Q.append(mc(2, r'一名學生讓光線由空氣射入玻璃，量得入射角 $i$ 和折射角 $r$ 如下表。根據這些數據，玻璃的折射率最接近',
            r'A student directs rays of light from air into glass and records the angles of incidence $i$ and refraction $r$ in the table. Based on these data, the refractive index of the glass is closest to',
            sf(nav6), [sf(irav6), sf(1 / nav6), sf(sum(math.tan(R_(a)) / math.tan(R_(b)) for a, b in zip(i_e6, r_e6)) / 3)], 'C',
            r'三組數據的 $\dfrac{\sin i}{\sin r}$ 都約為 %s，取平均得 %s。A：用 $\dfrac ir$ 的平均；B：比例倒轉；D：用 $\dfrac{\tan i}{\tan r}$ 的平均。' % (sf(nav6), sf(nav6)),
            r'$\dfrac{\sin i}{\sin r}$ for the three sets are all about %s; the mean is %s. A: mean of $\dfrac ir$; B: ratio inverted; D: mean of $\dfrac{\tan i}{\tan r}$.' % (sf(nav6), sf(nav6)),
            fig_zh=tb_e6z, fig_en=tb_e6e))

Q.append(mc(1, r'在用半圓形玻璃塊量度折射率的實驗中，光線要射向平面的圓心 O，並由曲面一方射入。這樣做是因為',
            r'In an experiment to measure refractive index with a semicircular glass block, the ray is aimed at the centre O of the flat face and enters through the curved surface. This is because',
            ('光線沿半徑射入曲面，與曲面的法線重合，不會偏折。', 'the ray enters the curved surface along a radius, which is the normal there, so it is not bent.'),
            [('光線在曲面上全部被反射。', 'the ray is totally reflected at the curved surface.'),
             ('光線在半圓形玻璃塊中的速率不變。', 'the speed of the ray does not change in the semicircular block.'),
             ('曲面可以把光線聚焦在 O 點。', 'the curved surface focuses the ray at O.')], 'A',
            r'曲面上任何一點的法線都是經過圓心的半徑。光線射向 O 即沿法線射入，入射角為 0，不偏折，所以只需考慮平面上的一次折射。B：光線大部分透射入玻璃；C：光進入玻璃後會減速；D：單一窄光線沿半徑本來就經過 O，與聚焦無關。',
            r'The normal at any point of the curved surface is the radius through the centre. A ray aimed at O enters along the normal with zero angle of incidence and is not bent, so only the refraction at the flat face needs to be considered. B: most of the light enters the glass; C: light slows down in the glass; D: a single narrow ray along a radius passes through O anyway; it is not focusing.'))

# E8 由界面量角（難）
ti, tr = 40, A1(asn(sn(40) / 1.52))
ai, ar = 90 - ti, A1(90 - tr)
Q.append(mc(3, r'一名學生量度光線由空氣射入玻璃塊時的角度，但錯誤地量度了光線與玻璃表面的夾角，記錄為：空氣中 $%s^\circ$，玻璃中 $%s^\circ$。玻璃的真正折射率是多少？' % (ang(ai), ang(ar)),
            r'A student measures the angles for a ray travelling from air into a glass block, but wrongly measures the angles between the rays and the glass surface, recording $%s^\circ$ in air and $%s^\circ$ in glass. What is the true refractive index of the glass?' % (ang(ai), ang(ar)),
            sf(sn(ti) / sn(90 - ar)), [sf(sn(ai) / sn(ar)), sf(ar / ai), sf(sn(90 - ar) / sn(ti))], 'D',
            r'真正的入射角 $=90^\circ-%s^\circ=%s^\circ$，折射角 $=90^\circ-%s^\circ=%s^\circ$，$n=\dfrac{\sin%s^\circ}{\sin%s^\circ}=%s$。A：直接用量得的角（得出小於 1 的折射率，不合理）；B：用角度之比；C：比例倒轉。' % (ang(ai), ang(ti), ang(ar), ang(A1(90 - ar)), ang(ti), ang(A1(90 - ar)), sf(sn(ti) / sn(90 - ar))),
            r'True angle of incidence $=90^\circ-%s^\circ=%s^\circ$, angle of refraction $=90^\circ-%s^\circ=%s^\circ$, $n=\dfrac{\sin%s^\circ}{\sin%s^\circ}=%s$. A: uses the measured angles directly (giving $n<1$, unreasonable); B: ratio of angles; C: ratio inverted.' % (ang(ai), ang(ti), ang(ar), ang(A1(90 - ar)), ang(ti), ang(A1(90 - ar)), sf(sn(ti) / sn(90 - ar)))))

Q.append(mc(1, r'光線由空氣射入玻璃，$i$ 為入射角，$r$ 為折射角。學生繪畫下列哪一個線圖會得到一條穿過原點的直線？',
            r'Light travels from air into glass; $i$ is the angle of incidence and $r$ is the angle of refraction. Which of the following graphs would give a straight line through the origin?',
            (r'$\sin r$ 對 $\sin i$', r'$\sin r$ against $\sin i$'),
            [(r'$r$ 對 $i$', r'$r$ against $i$'), (r'$\sin r$ 對 $i$', r'$\sin r$ against $i$'), (r'$r$ 對 $\sin i$', r'$r$ against $\sin i$')], 'C',
            r'$\sin i=n\sin r$，即 $\sin r=\dfrac1n\sin i$，$\sin r$ 與 $\sin i$ 成正比。角度本身不成正比，A、B、D 都是曲線。',
            r'$\sin i=n\sin r$, i.e. $\sin r=\dfrac1n\sin i$, so $\sin r$ is proportional to $\sin i$. The angles themselves are not proportional, so A, B and D are all curves.'))

Q.append(mc(2, r'一條光線以入射角 $i$（$i>0$）射入一塊兩面平行的長方形玻璃塊，再由對面射出。下列哪些陳述是正確的？\\(1) 射出光線與入射光線平行。\\(2) 玻璃塊愈厚，射出光線相對入射光線的側向位移愈大。\\(3) 若 $i=0$，光線沒有側向位移。',
            r'A ray of light enters a parallel-sided rectangular glass block at an angle of incidence $i$ ($i>0$) and emerges from the opposite face. Which of the following statements are correct?\\(1) The emergent ray is parallel to the incident ray.\\(2) The thicker the block, the larger the sideways displacement of the emergent ray relative to the incident ray.\\(3) If $i=0$, the ray has no sideways displacement.',
            st('123'), [st('12'), st('13'), st('23')], 'B',
            r'兩面平行，射出角等於入射角：(1) 正確。光線在玻璃內行走愈長，偏離原來直線的距離愈大：(2) 正確。$i=0$ 時光線沿法線直行，不偏折：(3) 正確。',
            r'The faces are parallel, so the angle of emergence equals the angle of incidence: (1) is correct. The longer the path in the glass, the further the ray shifts from its original line: (2) is correct. When $i=0$ the ray goes straight along the normal: (3) is correct.'))

# E11 sin i 對 sin r 線圖
pts_e11 = [(0.10, 0.15), (0.20, 0.29), (0.30, 0.42), (0.40, 0.58), (0.50, 0.71), (0.60, 0.85)]
sl11 = sum(x * y for x, y in pts_e11) / sum(x * x for x, y in pts_e11)
Q.append(mc(2, r'一名學生量度光線由空氣射入某液體時的入射角 $i$ 和折射角 $r$，繪出 $\sin i$ 對 $\sin r$ 的線圖及最佳擬合直線，如圖所示。該液體的折射率最接近',
            r'A student measures the angle of incidence $i$ and the angle of refraction $r$ for light travelling from air into a liquid, and plots a graph of $\sin i$ against $\sin r$ with the best-fit line, as shown. The refractive index of the liquid is closest to',
            '1.42', ['0.704', '1.50', '0.852'], 'D',
            r'由直線上相距較遠的點計斜率：直線經原點及 $(0.60,\,0.852)$，斜率 $=\dfrac{0.852}{0.60}\approx1.42=n$。A：把縱軸、橫軸對調，得 $\dfrac1n$；B：只用第一個數據點 $\dfrac{0.15}{0.10}$，忽略最佳擬合直線；C：只讀出縱軸數值 0.852，沒有除以橫軸數值。',
            r'Find the slope from two widely separated points on the line: the line passes through the origin and $(0.60,\,0.852)$, slope $=\dfrac{0.852}{0.60}\approx1.42=n$. A: axes swapped, giving $\dfrac1n$; B: uses only the first data point $\dfrac{0.15}{0.10}$ instead of the best-fit line; C: just reads the vertical value 0.852 without dividing by the horizontal value.',
            fig=grid_graph(7, 9, 0.1, 0.1, r'$\sin r$', r'$\sin i$', pts=pts_e11, lines=[((0, 0), (0.63, 0.63 * 1.42), None)])))
CK.append((float(sf(sl11)), 1.42))

Q.append(mc(1, r'在量度玻璃塊折射率的實驗中，下列哪些做法可以提高結果的準確度？\\(1) 用量角器由法線量度入射角和折射角。\\(2) 用窄光線。\\(3) 只用 $i=0^\circ$ 的一組數據。',
            r'In an experiment to measure the refractive index of a glass block, which of the following practices can improve the accuracy of the result?\\(1) Measuring the angles of incidence and refraction from the normal with a protractor.\\(2) Using a narrow ray.\\(3) Using only one set of data with $i=0^\circ$.',
            st('12'), [st('1'), st('2'), st('123')], 'A',
            r'角度必須由法線量起：(1) 正確。窄光線位置較清楚：(2) 正確。$i=0^\circ$ 時 $r=0^\circ$，$\dfrac{\sin i}{\sin r}$ 無法計算，而且應取多組不同的 $i$：(3) 錯誤。',
            r'Angles must be measured from the normal: (1) is correct. A narrow ray is easier to locate: (2) is correct. With $i=0^\circ$, $r=0^\circ$ and $\dfrac{\sin i}{\sin r}$ cannot be calculated; several different values of $i$ should be used: (3) is incorrect.'))

# E13 圓形法
Q.append(mc(2, r'一名學生描出光線由空氣射入玻璃的路徑，以入射點 O 為圓心畫一個半徑 5.0 cm 的圓，圓與入射光線及折射光線分別交於 A 和 B。由 A、B 向法線作垂線 AM 和 BN，量得 AM $=4.2$ cm，BN $=2.8$ cm，如圖所示。玻璃的折射率是多少？',
            r'A student traces the path of a ray travelling from air into glass. A circle of radius 5.0 cm is drawn with the point of incidence O as centre, cutting the incident ray at A and the refracted ray at B. Perpendiculars AM and BN are drawn from A and B to the normal. AM $=4.2$ cm and BN $=2.8$ cm, as shown. What is the refractive index of the glass?',
            '1.50', ['0.667', '2.25', '0.840'], 'B',
            r'$\sin i=\dfrac{\text{AM}}{\text{OA}}$，$\sin r=\dfrac{\text{BN}}{\text{OB}}$，OA $=$ OB（半徑），$n=\dfrac{\text{AM}}{\text{BN}}=\dfrac{4.2}{2.8}=1.50$。A：比例倒轉；C：比值平方；D：$\dfrac{4.2}{5.0}$ 只是 $\sin i$，漏除 $\sin r$。',
            r'$\sin i=\dfrac{\text{AM}}{\text{OA}}$, $\sin r=\dfrac{\text{BN}}{\text{OB}}$ and OA $=$ OB (radius), so $n=\dfrac{\text{AM}}{\text{BN}}=\dfrac{4.2}{2.8}=1.50$. A: ratio inverted; C: ratio squared; D: $\dfrac{4.2}{5.0}$ is only $\sin i$; it is not divided by $\sin r$.',
            **figs(circle_fig, A1(asn(4.2 / 5)), A1(asn(2.8 / 5)), '4.2 cm', '2.8 cm', Rr=2.5)))

# E14 半圓形膠盒盛液體
n_e14 = sn(42) / sn(30)
Q.append(mc(2, r'一名學生把某液體注入一個薄壁的半圓形透明膠盒內，讓光線沿半徑射向平面的圓心，光線由液體射入空氣。量得光線在液體中與法線成 $30^\circ$，在空氣中與法線成 $42^\circ$。液體的折射率是多少？',
            r'A student fills a thin-walled semicircular transparent plastic box with a liquid. A ray is directed along a radius towards the centre of the flat face, so that the light passes from the liquid into air. The ray makes $30^\circ$ with the normal in the liquid and $42^\circ$ with the normal in air. What is the refractive index of the liquid?',
            sf(n_e14), [sf(1 / n_e14), sf(42 / 30), sf(math.tan(R_(42)) / math.tan(R_(30)))], 'C',
            r'$n\sin30^\circ=\sin42^\circ$，$n=%s$。A：比例倒轉（得出小於 1）；B：用角度之比；D：用 tan 代替 sin。' % sf(n_e14),
            r'$n\sin30^\circ=\sin42^\circ$, so $n=%s$. A: ratio inverted (less than 1); B: ratio of angles; D: uses tan instead of sin.' % sf(n_e14)))

# E15 兩直線（難）
g_e15 = grid_graph(10, 8, 0.1, 0.1, r'$\sin i$', r'$\sin r$', lines=[((0, 0), (1.0, 0.75), 'X'), ((0, 0), (1.0, 0.60), 'Y')])
Q.append(mc(3, r'光線由空氣分別射入兩種透明物料 X 和 Y。兩種物料的 $\sin r$ 對 $\sin i$ 線圖如下（$i$：入射角，$r$：折射角）。下列哪些陳述是正確的？\\(1) Y 的折射率大於 X 的折射率。\\(2) 光在 X 中的速率大於在 Y 中的速率。\\(3) 入射角相同時，光在 Y 中的折射角較大。',
            r'Light travels from air into two transparent materials X and Y. The graphs of $\sin r$ against $\sin i$ for the two materials are shown ($i$: angle of incidence, $r$: angle of refraction). Which of the following statements are correct?\\(1) The refractive index of Y is greater than that of X.\\(2) The speed of light in X is greater than that in Y.\\(3) For the same angle of incidence, the angle of refraction in Y is larger.',
            st('12'), [st('1'), st('13'), st('23')], 'A',
            r'斜率 $=\dfrac1n$：X 的斜率 0.75，$n_X=1.33$；Y 的斜率 0.60，$n_Y=1.67$。(1) 正確；$v=\dfrac cn$，光在 X 中較快，(2) 正確；同一 $\sin i$，Y 的 $\sin r$ 較小，折射角較小，(3) 錯誤。C、D 誤把斜率當作 $n$。',
            r'Slope $=\dfrac1n$: X has slope 0.75, $n_X=1.33$; Y has slope 0.60, $n_Y=1.67$. (1) is correct; $v=\dfrac cn$, so light is faster in X: (2) is correct; for the same $\sin i$, $\sin r$ is smaller for Y, so its angle of refraction is smaller: (3) is incorrect. C, D take the slope as $n$.',
            fig=g_e15))

Q.append(mc(1, r'在折射實驗中，用量角器量度的入射角是',
            r'In a refraction experiment, the angle of incidence measured with a protractor is',
            ('入射光線與法線之間的夾角。', 'the angle between the incident ray and the normal.'),
            [('入射光線與玻璃表面之間的夾角。', 'the angle between the incident ray and the glass surface.'),
             ('入射光線與折射光線之間的夾角。', 'the angle between the incident ray and the refracted ray.'),
             ('折射光線與玻璃表面之間的夾角。', 'the angle between the refracted ray and the glass surface.')], 'D',
            r'入射角及折射角都由法線（垂直於界面的線）量起。A：與表面的夾角是 $90^\circ-i$；B：不是入射角；C：與折射光線有關，而且由表面量起。',
            r'Both the angles of incidence and refraction are measured from the normal (the line perpendicular to the boundary). A: the angle with the surface is $90^\circ-i$; B: not the angle of incidence; C: concerns the refracted ray and is measured from the surface.'))

# ---------- exp SQ ----------
# ESQ1 表 + 繪圖
i_q1e = [15, 30, 45, 60, 75]
r_q1e = [F1(x) for x in (10.0, 20.0, 28.5, 36.0, 40.5)]
si1 = [dp(sn(x), 2) for x in i_q1e]
sr1 = [dp(sn(x), 2) for x in r_q1e]
xs1 = [float(x) for x in sr1]
ys1 = [float(y) for y in si1]
sl1 = sum(x * y for x, y in zip(xs1, ys1)) / sum(x * x for x in xs1)
tb_e1z = tab([[r'$i$'] + [dg(x) for x in i_q1e], [r'$r$'] + [dg(x) for x in r_q1e], [r'$\sin i$'] + ['']*5, [r'$\sin r$'] + ['']*5])
tb_e1e = tb_e1z
blank1 = grid_graph(7, 10, 0.1, 0.1, r'$\sin r$', r'$\sin i$')
Q.append(sq(2, r'一名學生用光線箱及半圓形玻璃塊研究光線由空氣射入玻璃時的折射，結果如下表。',
            r'A student uses a ray box and a semicircular glass block to study the refraction of light from air into glass. The results are shown in the table.',
            [P(2, 3, r'計算 $\sin i$ 及 $\sin r$（取兩位小數），完成上表。', r'Calculate $\sin i$ and $\sin r$ (to 2 decimal places) to complete the table.',
               r'$\sin i$：%s \quad 1A\\ $\sin r$：%s \quad 1A' % ('、'.join(si1), '、'.join(sr1)), r'$\sin i$: %s \quad 1A\\ $\sin r$: %s \quad 1A' % (', '.join(si1), ', '.join(sr1)), '1A+1A'),
             P(3, 0, r'在下面的方格紙上，繪畫 $\sin i$ 對 $\sin r$ 的線圖。', r'On the graph paper below, plot a graph of $\sin i$ against $\sin r$.',
               r'正確描點 \quad 2A（錯一點扣 1A）\\ 穿過原點的最佳擬合直線 \quad 1A', r'Points plotted correctly \quad 2A (deduct 1A for each wrong point)\\ Best-fit straight line through the origin \quad 1A', '2A+1A', fig=blank1),
             P(2, 3, r'由線圖求玻璃的折射率。', r'Find the refractive index of the glass from the graph.',
               r'斜率 $=n$，取直線上相距較遠的兩點計算 \quad 1M\\ $n\approx%s$（接受 1.44 至 1.52） \quad 1A' % sf(sl1), r'Slope $=n$, using two widely separated points on the line \quad 1M\\ $n\approx%s$ (accept 1.44 to 1.52) \quad 1A' % sf(sl1), '1M+1A')],
            fig_zh=tb_e1z, fig_en=tb_e1e))

# ESQ2 sin r 對 sin i 線圖
pts_q2 = [(0.20, 0.13), (0.35, 0.22), (0.50, 0.32), (0.65, 0.42), (0.80, 0.51), (0.90, 0.58)]
sl2 = sum(x * y for x, y in pts_q2) / sum(x * x for x, y in pts_q2)
n_q2 = 1 / float(sf(sl2, 2))
r_q2e = asn(sn(70) / n_q2)
Q.append(sq(2, r'一名學生讓光線由空氣射入一塊透明塑膠，量度不同入射角 $i$ 的折射角 $r$，並繪出 $\sin r$ 對 $\sin i$ 的線圖及最佳擬合直線，如圖所示。（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'A student directs rays of light from air into a transparent plastic block, measures the angle of refraction $r$ for different angles of incidence $i$, and plots a graph of $\sin r$ against $\sin i$ with the best-fit line, as shown. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(2, 2, r'求線圖的斜率。', r'Find the slope of the graph.',
               r'取直線上相距較遠的兩點，例如 $(0,0)$ 及 $(1.00,\,0.64)$ \quad 1M\\ 斜率 $\approx0.64$（接受 0.63 至 0.66） \quad 1A', r'Using two widely separated points on the line, e.g. $(0,0)$ and $(1.00,\,0.64)$ \quad 1M\\ Slope $\approx0.64$ (accept 0.63 to 0.66) \quad 1A', '1M+1A'),
             P(1, 1, r'由此求塑膠的折射率。', r'Hence find the refractive index of the plastic.',
               r'$n=\dfrac{1}{\text{斜率}}=\dfrac{1}{0.64}=%s$（按 (a) 的斜率計算，接受 1.52 至 1.59） \quad 1A' % sf(1 / 0.64), r'$n=\dfrac{1}{\text{slope}}=\dfrac{1}{0.64}=%s$ (using the slope in (a); accept 1.52 to 1.59) \quad 1A' % sf(1 / 0.64), '1A'),
             P(2, 2, r'求光在塑膠中的速率。', r'Find the speed of light in the plastic.',
               r'$v=\dfrac cn=3.00\times10^{8}\times0.64$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c * 0.64), r'$v=\dfrac cn=3.00\times10^{8}\times0.64$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c * 0.64), '1M+1A'),
             P(2, 2, r'求入射角為 $70^\circ$ 時的折射角。', r'Find the angle of refraction when the angle of incidence is $70^\circ$.',
               r'$\sin r=0.64\sin70^\circ=%s$ \quad 1M\\ $r=%s$ \quad 1A' % (dp(0.64 * sn(70), 3), dg(A1(asn(0.64 * sn(70))))), r'$\sin r=0.64\sin70^\circ=%s$ \quad 1M\\ $r=%s$ \quad 1A' % (dp(0.64 * sn(70), 3), dg(A1(asn(0.64 * sn(70))))), '1M+1A')],
            fig=grid_graph(10, 7, 0.1, 0.1, r'$\sin i$', r'$\sin r$', pts=pts_q2, lines=[((0, 0), (1.0, 0.64), None)])))
CK.append((float(sf(sl2, 2)), 0.64))


# ESQ3 實驗步驟
def setup_fig(L):
    b = PIC + r'\draw[gray] (-0.9,-2.6) rectangle (8.2,2.6);'
    b += r'\node[below left,font=\footnotesize] at (8.2,2.6) {%s};' % tx(('白紙', 'white paper'), L)
    b += r'\fill[gray!14] (2.8,-1.6) rectangle (5.6,1.6); \draw[thick] (2.8,-1.6) rectangle (5.6,1.6);'
    b += r'\node[font=\footnotesize] at (4.4,1.2) {%s};' % tx(('玻璃塊', 'glass block'), L)
    a_ = 30.0
    S = (0.6, 1.52)
    x0, y0 = 2.8, 1.52 - 2.2 * math.tan(R_(a_))
    r_ = asn(sn(a_) / 1.5)
    x1, y1 = 5.6, y0 - 2.8 * math.tan(R_(r_))
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\draw[thick,fill=white] (-1.2,-0.25) rectangle (0,0.25);\end{scope}' % (S[0], S[1], -a_)
    b += r'\node[font=\footnotesize] at (-0.2,1.05) {%s};' % tx(('光線箱', 'ray box'), L)
    b += ray(S[0], S[1], x0, y0) + ray(x0, y0, x1, y1) + ray(x1, y1, x1 + 2.0 * cs(a_), y1 - 2.0 * sn(a_))
    b += r'\draw[dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0 - 1.3, y0, x0 + 1.0, y0)
    b += r'\node[below,font=\footnotesize] at (%.2f,%.2f) {%s};' % (x0 - 1.0, y0 - 0.05, tx(('法線', 'normal'), L))
    return b + END


Q.append(sq(1, r'一名學生要用光線箱、長方形玻璃塊、量角器、白紙及鉛筆量度玻璃的折射率，裝置（俯視）如圖所示。',
            r'A student wants to measure the refractive index of glass using a ray box, a rectangular glass block, a protractor, white paper and a pencil. The set-up (top view) is shown.',
            [P(4, 5, r'描述實驗步驟，說明要量度哪些量。', r'Describe the experimental procedure, stating the quantities to be measured.',
               r'把玻璃塊放在白紙上，用鉛筆畫出其輪廓 \quad 1\\ 讓窄光線斜射入玻璃塊，在入射光線及射出光線上各標兩點，移走玻璃塊後連線，並連接入射點與射出點，得出玻璃內的折射光線 \quad 1\\ 在入射點畫法線，用量角器量度入射角 $i$ 及折射角 $r$ \quad 1\\ 改變入射角，重複實驗，取得多組 $i$ 和 $r$ \quad 1',
               r'Place the block on the white paper and draw its outline with a pencil. \quad 1\\ Direct a narrow ray obliquely into the block; mark two points on the incident ray and two on the emergent ray; remove the block, join the points and join the points of entry and exit to obtain the refracted ray inside the glass. \quad 1\\ Draw the normal at the point of incidence and measure the angle of incidence $i$ and the angle of refraction $r$ with a protractor. \quad 1\\ Repeat for different angles of incidence to obtain several sets of $i$ and $r$. \quad 1', '1+1+1+1'),
             P(2, 3, r'學生應如何處理數據以求得折射率？為何這樣做比只用一組數據好？', r'How should the student process the data to find the refractive index? Why is this better than using only one set of data?',
               r'繪畫 $\sin i$ 對 $\sin r$ 的線圖，斜率即為折射率 \quad 1\\ 用多組數據及最佳擬合直線可減少個別量度的隨機誤差 \quad 1',
               r'Plot a graph of $\sin i$ against $\sin r$; the slope is the refractive index. \quad 1\\ Using several sets of data and a best-fit line reduces the effect of random errors in individual readings. \quad 1', '1+1')],
            **figs(setup_fig)))

# ESQ4 大頭針法
n_q4e = sn(50) / sn(30.5)
Q.append(sq(2, r'一名學生用大頭針法量度長方形玻璃塊的折射率。他把 P$_1$ 和 P$_2$ 插在入射光線上，再插上 P$_3$ 和 P$_4$。移走玻璃塊後，紙上的記錄如圖所示（X、Y 為入射點及射出點）。',
            r'A student measures the refractive index of a rectangular glass block using pins. He places P$_1$ and P$_2$ on the incident ray and then places P$_3$ and P$_4$. After removing the block, the record on the paper is as shown (X and Y are the points of entry and exit).',
            [P(2, 2, r'說明學生如何決定 P$_3$ 和 P$_4$ 的位置。', r'State how the student decides the positions of P$_3$ and P$_4$.',
               r'由玻璃塊另一邊觀察 P$_1$ 和 P$_2$ 的像 \quad 1\\ 插上 P$_3$、P$_4$，使 P$_3$、P$_4$ 與 P$_1$、P$_2$ 的像看來成一直線 \quad 1',
               r'Look at the images of P$_1$ and P$_2$ through the other side of the block. \quad 1\\ Place P$_3$ and P$_4$ so that they appear in line with the images of P$_1$ and P$_2$. \quad 1', '1+1'),
             P(1, 1, r'怎樣在紙上畫出玻璃塊內的折射光線？', r'How is the refracted ray inside the block drawn on the paper?',
               r'連接 X 和 Y。 \quad 1', r'Join X and Y. \quad 1', '1'),
             P(2, 2, r'量得入射角為 $50^\circ$，折射角為 $30.5^\circ$。求玻璃的折射率。', r'The angle of incidence is $50^\circ$ and the angle of refraction is $30.5^\circ$. Find the refractive index of the glass.',
               r'$n=\dfrac{\sin50^\circ}{\sin30.5^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n_q4e), r'$n=\dfrac{\sin50^\circ}{\sin30.5^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n_q4e), '1M+1A'),
             P(1, 1, r'提出一個提高準確度的方法。', r'Suggest one way to improve the accuracy.',
               r'每對大頭針應相距較遠／大頭針要垂直插在紙上／用不同入射角重複實驗並繪線圖（任何一項） \quad 1', r'Place each pair of pins far apart / keep the pins vertical / repeat with different angles of incidence and plot a graph (any one) \quad 1', '1')],
            **figs(block_fig, 50, 1.52, pins=True)))

# ESQ5 量錯角（表，難）
i5 = [20, 35, 50, 65]
r5 = [asn(sn(x) / 1.50) for x in i5]
a5 = [90 - x for x in i5]
b5 = [A1(90 - y) for y in r5]
rat5 = [sn(a) / sn(b) for a, b in zip(a5, b5)]
n5c = sn(50) / sn(90 - b5[2])
tb_e5z = tab([[r'空氣中光線與表面的夾角'] + [dg(x) for x in a5], [r'玻璃中光線與表面的夾角'] + [dg(x) for x in b5]])
tb_e5e = tab([[r'Angle between ray and surface in air'] + [dg(x) for x in a5], [r'Angle between ray and surface in glass'] + [dg(x) for x in b5]])
Q.append(sq(3, r'一名學生量度光線由空氣射入玻璃時的角度，記錄如下表。他以表中第一行的角作「入射角」，第二行的角作「折射角」，計算折射率。',
            r'A student measures the angles for rays travelling from air into glass and records them in the table. He takes the angles in the first row as the "angles of incidence" and those in the second row as the "angles of refraction" to calculate the refractive index.',
            [P(1, 1, r'指出該學生的錯誤。', r'Point out the student’s mistake.',
               r'他量度了光線與玻璃表面的夾角，應量度光線與法線的夾角。 \quad 1', r'He measured the angles between the rays and the glass surface; they should be measured from the normal. \quad 1', '1'),
             P(3, 3, r'利用第三組數據，求玻璃的正確折射率。', r'Using the third set of data, find the correct refractive index of the glass.',
               r'$i=90^\circ-40^\circ=50^\circ$ \quad 1A\\ $r=90^\circ-%s^\circ=%s^\circ$ \quad 1A\\ $n=\dfrac{\sin50^\circ}{\sin%s^\circ}=%s$ \quad 1A' % (ang(b5[2]), ang(A1(90 - b5[2])), ang(A1(90 - b5[2])), sf(n5c)),
               r'$i=90^\circ-40^\circ=50^\circ$ \quad 1A\\ $r=90^\circ-%s^\circ=%s^\circ$ \quad 1A\\ $n=\dfrac{\sin50^\circ}{\sin%s^\circ}=%s$ \quad 1A' % (ang(b5[2]), ang(A1(90 - b5[2])), ang(A1(90 - b5[2])), sf(n5c)), '1A+1A+1A'),
             P(2, 2, r'該學生用第一組及第四組數據計算「$\dfrac{\sin i}{\sin r}$」，分別得到甚麼值？由此說明他的方法為何不合理。', r'What values of "$\dfrac{\sin i}{\sin r}$" does the student obtain from the first and fourth sets of data? Hence explain why his method is unreasonable.',
               r'$\dfrac{\sin70^\circ}{\sin%s^\circ}=%s$，$\dfrac{\sin25^\circ}{\sin%s^\circ}=%s$ \quad 1A\\ 兩值不同而且小於 1，但折射率應為常數並大於 1。 \quad 1' % (ang(b5[0]), sf(rat5[0]), ang(b5[3]), sf(rat5[3])),
               r'$\dfrac{\sin70^\circ}{\sin%s^\circ}=%s$, $\dfrac{\sin25^\circ}{\sin%s^\circ}=%s$ \quad 1A\\ The values differ and are less than 1, but the refractive index should be a constant greater than 1. \quad 1' % (ang(b5[0]), sf(rat5[0]), ang(b5[3]), sf(rat5[3])), '1A+1')],
            fig_zh=tb_e5z, fig_en=tb_e5e))

# ESQ6 半圓形玻璃塊
n_q6e = sn(44) / sn(28)
Q.append(sq(2, r'一名學生用半圓形玻璃塊量度玻璃的折射率。光線由光線箱沿半徑射向平面的圓心 O，在 O 點射入空氣，如圖所示。量得 $\theta=28^\circ$，$\phi=44^\circ$。',
            r'A student measures the refractive index of glass using a semicircular glass block. A ray from a ray box is directed along a radius towards the centre O of the flat face and enters the air at O, as shown. The angles measured are $\theta=28^\circ$ and $\phi=44^\circ$.',
            [P(2, 2, r'解釋為何光線射入曲面時沒有偏折。', r'Explain why the ray is not bent when it enters the curved surface.',
               r'光線沿半徑射向圓心 \quad 1\\ 半徑就是曲面在該點的法線，入射角為 0。 \quad 1', r'The ray travels along a radius towards the centre. \quad 1\\ The radius is the normal to the curved surface at that point, so the angle of incidence is 0. \quad 1', '1+1'),
             P(2, 2, r'求玻璃的折射率。', r'Find the refractive index of the glass.',
               r'$n\sin28^\circ=\sin44^\circ$ \quad 1M\\ $n=%s$ \quad 1A' % sf(n_q6e), r'$n\sin28^\circ=\sin44^\circ$ \quad 1M\\ $n=%s$ \quad 1A' % sf(n_q6e), '1M+1A'),
             P(2, 2, r'學生把光線箱沿曲面移動，使 $\theta$ 逐漸增大。描述射入空氣的光線會怎樣改變。', r'The student moves the ray box around the curved surface so that $\theta$ increases gradually. Describe how the ray entering the air changes.',
               r'$\phi$ 增大，而且比 $\theta$ 增大得快，光線愈來愈貼近平面 \quad 1\\ 射出光線變暗，反射光線變亮；$\theta$ 超過臨界角後光線全部被反射回玻璃。 \quad 1',
               r'$\phi$ increases, faster than $\theta$, and the ray moves closer to the flat face. \quad 1\\ The emergent ray becomes dimmer while the reflected ray becomes brighter; when $\theta$ exceeds the critical angle all the light is reflected back into the glass. \quad 1', '1+1')],
            **figs(semi_fig, 28, 44, r'$\theta$', r'$\phi$')))

# ESQ7 圓形法
i_q7e = asn(3.8 / 5.0)
r_q7e = asn(2.5 / 5.0)
Q.append(sq(2, r'一名學生描出光線由空氣射入玻璃塊的路徑。他以入射點 O 為圓心、5.0 cm 為半徑畫圓，圓分別與入射光線及折射光線交於 A 和 B，再由 A、B 向法線作垂線 AM 和 BN，量得 AM $=3.8$ cm，BN $=2.5$ cm，如圖所示。',
            r'A student traces the path of a ray travelling from air into a glass block. He draws a circle of radius 5.0 cm with the point of incidence O as centre. The circle cuts the incident ray at A and the refracted ray at B. Perpendiculars AM and BN are drawn from A and B to the normal. AM $=3.8$ cm and BN $=2.5$ cm, as shown.',
            [P(2, 2, r'證明玻璃的折射率 $n=\dfrac{\text{AM}}{\text{BN}}$。', r'Show that the refractive index of the glass is $n=\dfrac{\text{AM}}{\text{BN}}$.',
               r'$\sin i=\dfrac{\text{AM}}{\text{OA}}$，$\sin r=\dfrac{\text{BN}}{\text{OB}}$ \quad 1\\ OA $=$ OB（半徑），故 $n=\dfrac{\sin i}{\sin r}=\dfrac{\text{AM}}{\text{BN}}$ \quad 1',
               r'$\sin i=\dfrac{\text{AM}}{\text{OA}}$, $\sin r=\dfrac{\text{BN}}{\text{OB}}$ \quad 1\\ OA $=$ OB (radius), so $n=\dfrac{\sin i}{\sin r}=\dfrac{\text{AM}}{\text{BN}}$ \quad 1', '1+1'),
             P(1, 1, r'求玻璃的折射率。', r'Find the refractive index of the glass.',
               r'$n=\dfrac{3.8}{2.5}=%s$ \quad 1A' % sf(3.8 / 2.5), r'$n=\dfrac{3.8}{2.5}=%s$ \quad 1A' % sf(3.8 / 2.5), '1A'),
             P(2, 2, r'求入射角。', r'Find the angle of incidence.',
               r'$\sin i=\dfrac{3.8}{5.0}$ \quad 1M\\ $i=%s$ \quad 1A' % dg(A1(i_q7e)), r'$\sin i=\dfrac{3.8}{5.0}$ \quad 1M\\ $i=%s$ \quad 1A' % dg(A1(i_q7e)), '1M+1A'),
             P(1, 1, r'提出一個提高這方法準確度的建議。', r'Suggest one way to improve the accuracy of this method.',
               r'用較大的圓（量度的長度較大，百分誤差較小）／用不同入射角重複並取平均（任何一項） \quad 1', r'Use a larger circle (longer lengths give smaller percentage errors) / repeat with different angles of incidence and take the average (any one) \quad 1', '1')],
            **figs(circle_fig, A1(i_q7e), A1(r_q7e), '3.8 cm', '2.5 cm', Rr=2.5)))

# ESQ8 鹽水（難）
pts_q8 = [(0.15, 0.20), (0.30, 0.41), (0.40, 0.55), (0.50, 0.68), (0.60, 0.82), (0.70, 0.95)]
sl8 = sum(x * y for x, y in pts_q8) / sum(x * x for x, y in pts_q8)
Q.append(sq(3, r'一名學生把鹽水注入一個薄壁的長方形透明膠箱，讓光線由空氣經箱壁射入鹽水，量度空氣中的入射角 $i$ 及鹽水中的折射角 $r$，繪出 $\sin i$ 對 $\sin r$ 的線圖及最佳擬合直線，如圖所示。',
            r'A student fills a thin-walled rectangular transparent plastic tank with salt solution. Rays of light pass from air through the tank wall into the solution. The angle of incidence $i$ in air and the angle of refraction $r$ in the solution are measured, and a graph of $\sin i$ against $\sin r$ with the best-fit line is plotted, as shown.',
            [P(2, 2, r'由線圖求鹽水的折射率。', r'Find the refractive index of the salt solution from the graph.',
               r'斜率 $=n$，直線經 $(0,0)$ 及 $(0.70,\,0.952)$ \quad 1M\\ $n\approx1.36$（接受 1.34 至 1.38） \quad 1A', r'Slope $=n$; the line passes through $(0,0)$ and $(0.70,\,0.952)$ \quad 1M\\ $n\approx1.36$ (accept 1.34 to 1.38) \quad 1A', '1M+1A'),
             P(2, 2, r'光線要先穿過膠箱壁才進入鹽水。解釋為何箱壁不影響結果。', r'The rays pass through the plastic wall before entering the solution. Explain why the wall does not affect the result.',
               r'箱壁兩面平行，$n\sin\theta$ 在各平行界面保持不變 \quad 1\\ $\sin i=n_\text{膠}\sin\theta_\text{膠}=n_\text{鹽水}\sin r$，所以 $\dfrac{\sin i}{\sin r}=n_\text{鹽水}$，與膠的折射率無關。 \quad 1',
               r'The wall is parallel-sided, so $n\sin\theta$ is the same at each parallel boundary. \quad 1\\ $\sin i=n_\text{plastic}\sin\theta_\text{plastic}=n_\text{solution}\sin r$, so $\dfrac{\sin i}{\sin r}=n_\text{solution}$, independent of the plastic. \quad 1', '1+1'),
             P(2, 2, r'學生在鹽水中加入更多鹽，鹽水的折射率增大。預測新的線圖與原來的有何不同。', r'The student adds more salt so that the refractive index of the solution increases. Predict how the new graph differs from the original one.',
               r'仍是穿過原點的直線 \quad 1\\ 斜率較大（較陡）。 \quad 1', r'It is still a straight line through the origin. \quad 1\\ Its slope is larger (steeper). \quad 1', '1+1')],
            fig=grid_graph(8, 10, 0.1, 0.1, r'$\sin r$', r'$\sin i$', pts=pts_q8, lines=[((0, 0), (0.72, 0.72 * 1.36), None)])))
CK.append((float(sf(sl8)), 1.36))

# ESQ9 異常點
pts_q9 = [(0.10, 0.145), (0.20, 0.29), (0.30, 0.52), (0.40, 0.58), (0.50, 0.725), (0.60, 0.87)]
good9 = [p for p in pts_q9 if p[0] != 0.30]
sl9 = sum(x * y for x, y in good9) / sum(x * x for x, y in good9)
Q.append(sq(2, r'一名學生量度光線由空氣射入一塊玻璃時的入射角 $i$ 和折射角 $r$，繪出 $\sin i$ 對 $\sin r$ 的線圖，如圖所示。（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
            r'A student measures the angle of incidence $i$ and the angle of refraction $r$ for light travelling from air into a glass block and plots a graph of $\sin i$ against $\sin r$, as shown. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
            [P(2, 2, r'指出哪一個數據點是異常的，並提出一個可能的原因。', r'Identify the anomalous data point and suggest a possible reason for it.',
               r'$\sin r=0.30$ 的一點（遠離其他點連成的直線） \quad 1\\ 量角時讀錯／由界面量角／光線位置標錯等（合理原因） \quad 1', r'The point at $\sin r=0.30$ (far from the line through the other points) \quad 1\\ Misreading the protractor / measuring from the surface / wrongly marking the ray, etc. (any reasonable reason) \quad 1', '1+1'),
             P(2, 2, r'不理會異常點，求玻璃的折射率。', r'Ignoring the anomalous point, find the refractive index of the glass.',
               r'通過其他點畫穿過原點的直線，斜率 $=n$ \quad 1M\\ $n\approx%s$（接受 1.42 至 1.48） \quad 1A' % sf(sl9), r'Draw a line through the origin and the other points; slope $=n$ \quad 1M\\ $n\approx%s$ (accept 1.42 to 1.48) \quad 1A' % sf(sl9), '1M+1A'),
             P(2, 2, r'求光在玻璃中的速率。', r'Find the speed of light in the glass.',
               r'$v=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(sl9), sci(c / float(sf(sl9)))), r'$v=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(sl9), sci(c / float(sf(sl9)))), '1M+1A')],
            fig=grid_graph(7, 9, 0.1, 0.1, r'$\sin r$', r'$\sin i$', pts=pts_q9)))
CK.append((float(sf(sl9)), 1.45))

# ESQ10 兩塊物料
Q.append(sq(1, r'光線由空氣分別射入兩塊透明物料 X 和 Y。下圖顯示兩者的 $\sin i$ 對 $\sin r$ 線圖（$i$：入射角，$r$：折射角）。',
            r'Light travels from air into two transparent blocks X and Y. The graph shows $\sin i$ against $\sin r$ for both ($i$: angle of incidence, $r$: angle of refraction).',
            [P(1, 1, r'哪一塊物料的折射率較大？', r'Which block has the larger refractive index?',
               r'Y（斜率較大） \quad 1A', r'Y (steeper slope) \quad 1A', '1A'),
             P(2, 2, r'由線圖求 X 和 Y 的折射率。', r'Find the refractive indices of X and Y from the graph.',
               r'$n_X=\dfrac{0.56}{0.40}=1.40$ \quad 1A\\ $n_Y=\dfrac{0.68}{0.40}=1.70$ \quad 1A', r'$n_X=\dfrac{0.56}{0.40}=1.40$ \quad 1A\\ $n_Y=\dfrac{0.68}{0.40}=1.70$ \quad 1A', '1A+1A'),
             P(2, 2, r'若 X 和 Y 緊貼在一起，一條光線由 Y 斜射入 X，折射光線偏向還是偏離法線？解釋你的答案。', r'If X and Y are placed in contact and a ray travels obliquely from Y into X, does the refracted ray bend towards or away from the normal? Explain your answer.',
               r'偏離法線 \quad 1A\\ $n_X<n_Y$，光由光密介質進入光疏介質。 \quad 1', r'Away from the normal \quad 1A\\ $n_X<n_Y$, so light goes from an optically denser to a less dense medium. \quad 1', '1A+1')],
            fig=grid_graph(7, 10, 0.1, 0.1, r'$\sin r$', r'$\sin i$', lines=[((0, 0), (0.70, 0.98), 'X'), ((0, 0), (0.58, 0.986), 'Y')])))

# ---------- exp S ----------
Q.append(s(1, 2, 3, r'在折射實驗中，光線由空氣射入玻璃，量得入射角為 $45^\circ$，折射角為 $28^\circ$。求玻璃的折射率。', r'In a refraction experiment, a ray travels from air into glass. The angle of incidence is $45^\circ$ and the angle of refraction is $28^\circ$. Find the refractive index of the glass.',
           r'$n=\dfrac{\sin45^\circ}{\sin28^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(sn(45) / sn(28)), r'$n=\dfrac{\sin45^\circ}{\sin28^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(sn(45) / sn(28))))
Q.append(s(1, 2, 3, r'一名學生繪畫光線由空氣射入某塑膠時的 $\sin i$（縱軸）對 $\sin r$（橫軸）線圖，得出一條穿過原點及 $(0.60,\,0.87)$ 的直線。求塑膠的折射率。', r'A student plots $\sin i$ (vertical axis) against $\sin r$ (horizontal axis) for light travelling from air into a plastic and obtains a straight line through the origin and $(0.60,\,0.87)$. Find the refractive index of the plastic.',
           r'$n=$ 斜率 $=\dfrac{0.87}{0.60}$ \quad 1M\\ $=%s$ \quad 1A' % sf(0.87 / 0.60), r'$n=$ slope $=\dfrac{0.87}{0.60}$ \quad 1M\\ $=%s$ \quad 1A' % sf(0.87 / 0.60)))
Q.append(s(2, 2, 3, r'光線由空氣射入某透明物料。$\sin r$（縱軸）對 $\sin i$（橫軸）的線圖是一條穿過原點、斜率為 0.70 的直線。求該物料的折射率。', r'Light travels from air into a transparent material. The graph of $\sin r$ (vertical axis) against $\sin i$ (horizontal axis) is a straight line through the origin with slope 0.70. Find the refractive index of the material.',
           r'斜率 $=\dfrac{\sin r}{\sin i}=\dfrac1n$ \quad 1M\\ $n=\dfrac{1}{0.70}=%s$ \quad 1A' % sf(1 / 0.70), r'Slope $=\dfrac{\sin r}{\sin i}=\dfrac1n$ \quad 1M\\ $n=\dfrac{1}{0.70}=%s$ \quad 1A' % sf(1 / 0.70)))
Q.append(s(2, 2, 3, r'一名學生用圓形法量度水的折射率：以入射點為圓心畫半徑 5.0 cm 的圓，由入射光線（空氣中）與圓的交點到法線的垂直距離為 3.9 cm，由折射光線（水中）與圓的交點到法線的垂直距離為 2.9 cm。求水的折射率。', r'A student measures the refractive index of water by the circle method. A circle of radius 5.0 cm is drawn with the point of incidence as centre. The perpendicular distance from the intersection of the incident ray (in air) with the circle to the normal is 3.9 cm, and that for the refracted ray (in water) is 2.9 cm. Find the refractive index of water.',
           r'$n=\dfrac{\sin i}{\sin r}=\dfrac{3.9/5.0}{2.9/5.0}$ \quad 1M\\ $=%s$ \quad 1A' % sf(3.9 / 2.9), r'$n=\dfrac{\sin i}{\sin r}=\dfrac{3.9/5.0}{2.9/5.0}$ \quad 1M\\ $=%s$ \quad 1A' % sf(3.9 / 2.9)))
r_es5 = asn(sn(65) / 1.48)
Q.append(s(2, 2, 3, r'實驗得出某玻璃塊的折射率為 1.48。預測入射角為 $65^\circ$ 時的折射角。', r'An experiment shows that the refractive index of a glass block is 1.48. Predict the angle of refraction when the angle of incidence is $65^\circ$.',
           r'$\sin r=\dfrac{\sin65^\circ}{1.48}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_es5)), r'$\sin r=\dfrac{\sin65^\circ}{1.48}$ \quad 1M\\ $r=%s$ \quad 1A' % dg(A1(r_es5))))
n_es6 = sn(38.6) / sn(25)
Q.append(s(3, 3, 4, r'在半圓形玻璃塊實驗中，光線沿半徑射向平面的圓心，在玻璃中與法線成 $25^\circ$，射入空氣後與法線成 $38.6^\circ$。求玻璃的折射率及光在玻璃中的速率。（光在空氣中的速率 $=3.00\times10^{8}$ m s$^{-1}$）', r'In a semicircular glass block experiment, a ray directed along a radius towards the centre of the flat face makes $25^\circ$ with the normal in the glass and $38.6^\circ$ with the normal after entering the air. Find the refractive index of the glass and the speed of light in the glass. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
           r'$n\sin25^\circ=\sin38.6^\circ$ \quad 1M\\ $n=%s$ \quad 1A\\ $v=\dfrac{3.00\times10^{8}}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(n_es6), sf(n_es6), sci(c / float(sf(n_es6)))),
           r'$n\sin25^\circ=\sin38.6^\circ$ \quad 1M\\ $n=%s$ \quad 1A\\ $v=\dfrac{3.00\times10^{8}}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(n_es6), sf(n_es6), sci(c / float(sf(n_es6))))))



# ---- 修正：dg() 產生的 $..$ 若落在數學式內，去掉內層 $ ----
import re as _re
_DG = _re.compile(r'\$(-?[\d.]+\^\\circ)\$')


def _fixmath(t):
    out, pos, par = [], 0, 0
    for m in _DG.finditer(t):
        seg = t[pos:m.start()]
        par = (par + seg.count('$') - seg.count('\\$')) % 2
        out.append(seg)
        out.append(m.group(1) if par == 1 else m.group(0))
        pos = m.end()
    out.append(t[pos:])
    return ''.join(out)


def _fixall(o):
    if isinstance(o, str):
        return _fixmath(o)
    if isinstance(o, list):
        return [_fixall(x) for x in o]
    if isinstance(o, dict):
        return {k: (v if k.startswith('fig') else _fixall(v)) for k, v in o.items()}
    return o


Q = [_fixall(q) for q in Q]


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    want = Counter({('index', 'MC'): 17, ('index', 'SQ'): 10, ('index', 'S'): 7,
                    ('snell', 'MC'): 17, ('snell', 'SQ'): 10, ('snell', 'S'): 7,
                    ('exp', 'MC'): 16, ('exp', 'SQ'): 10, ('exp', 'S'): 6})
    assert cnt == want, cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            o = q.get('opts_zh') or q['opts']
            assert o[idx] == q['_chk'], (i, o[idx], q['_chk'])
            if '_chk_en' in q:
                assert q['opts_en'][idx] == q['_chk_en'], i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, (i, sum(p['marks'] for p in q['parts']))
        else:
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '<br' not in txt, i
    for got, want_ in CK:
        assert abs(got - want_) <= 1e-9 * max(1, abs(want_)) + 1e-12 or abs(got - want_) / abs(want_) < 1e-6, (got, want_)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
