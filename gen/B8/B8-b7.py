# B8 新題 批次 B8-b7：拋體綜合應用（mixed）、任何時刻的速度（vel）、軌跡及圖像（traj）
# focus：綜合題及難題——逆向推算、越過障礙物及與能量結合。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from figlib import thermometer, bulb  # noqa: F401（本批次不需要溫度計／燈泡）

TOPICS = {'mixed': {'zh': '拋體綜合應用', 'en': 'Combined projectile problems'},
          'vel': {'zh': '任何時刻的速度', 'en': 'Velocity at any instant'},
          'traj': {'zh': '軌跡及圖像', 'en': 'Trajectories and graphs'}}
g = 9.81
D2R = math.pi / 180


def sind(a):
    return math.sin(a * D2R)


def cosd(a):
    return math.cos(a * D2R)


def tand(a):
    return math.tan(a * D2R)


def atand(x):
    return math.degrees(math.atan(x))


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


def fx(x, d=1):
    """固定小數位（四捨五入）。"""
    from decimal import Decimal, ROUND_HALF_UP
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (d, v)


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
GZ = r'取 $g=9.81$ m s$^{-2}$，並忽略空氣阻力。'
GE = r'Take $g=9.81$ m s$^{-2}$ and neglect air resistance.'


def U(x, n=3, u=MS):
    return sf(x, n) + ' ' + u


def DEG(x, n=3):
    return sf(x, n) + r'$^\circ$'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARR = '-{Stealth[length=2.4mm]}'
DARR = '{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}'


def P2(x, y):
    return '(%.3f,%.3f)' % (x, y)


def hatch(x1, x2, y=0.0):
    b = r'\draw[thick] %s -- %s;' % (P2(x1, y), P2(x2, y))
    x = x1 + 0.15
    while x < x2 - 0.05:
        b += r'\draw[gray] %s -- %s;' % (P2(x, y), P2(x - 0.18, y - 0.18))
        x += 0.3
    return b


def dimv(x, y1, y2, lab, pos='right'):
    return (r'\draw[gray] %s -- %s %s -- %s;' % (P2(x - 0.15, y1), P2(x + 0.15, y1), P2(x - 0.15, y2), P2(x + 0.15, y2)) +
            r'\draw[%s] %s -- %s node[midway,%s,inner sep=2pt,fill=white] {%s};' % (DARR, P2(x, y1), P2(x, y2), pos, lab))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[gray] %s -- %s %s -- %s;' % (P2(x1, y - 0.15), P2(x1, y + 0.15), P2(x2, y - 0.15), P2(x2, y + 0.15)) +
            r'\draw[%s] %s -- %s node[midway,%s,inner sep=2pt] {%s};' % (DARR, P2(x1, y), P2(x2, y), pos, lab))


def path_pts(u, th, h0=0.0, y_end=0.0, x_stop=None, n=80):
    """拋體路徑（物理座標 m）。"""
    ux, uy = u * cosd(th), u * sind(th)
    # 落到 y_end 的時間
    a, b_, c = 0.5 * g, -uy, y_end - h0
    T = (-b_ + math.sqrt(b_ * b_ - 4 * a * c)) / (2 * a)
    if x_stop is not None and ux > 0:
        T = min(T, x_stop / ux)
    return [(ux * T * i / n, h0 + uy * T * i / n - 0.5 * g * (T * i / n) ** 2) for i in range(n + 1)]


def _inside_ok(P, s, h0, th):
    """角度標籤放在弧內（半徑約 0.95 cm、角度 th/2）是否不會碰到路徑。"""
    for x, y in P:
        r = math.hypot(x * s, (y - h0) * s)
        if r >= 1.15:
            return math.degrees(math.atan2((y - h0) * s, x * s)) > th / 2 + 14
    return True


def scene(L, u, th, h0=0.0, y_end=0.0, x_stop=None, s=None, vlab=None, alab=None, hlab=None,
          obst=(), dims=(), pts=(), xr=None, extra='', plat=True, glabel=None, arrlen=1.3, path=True,
          ground=True, sea=False, xmin=-1.0, apos=None, arad=0.6):
    """拋體情境圖（側視）。obst: [(x, h, kind, 高度標籤, 距離標籤)]，kind = wall/post/net/hoop/fence。
    dims: [('h', x1, x2, y, 文字) 或 ('v', x, y1, y2, 文字)]（物理座標）。pts: [(x, y, 文字, anchor)]。"""
    P = path_pts(u, th, h0, y_end, x_stop)
    xm = max(max(p[0] for p in P), max([o[0] for o in obst] + [0]))
    if xr:
        xm = xr
    ym = max(max(p[1] for p in P), max([o[1] for o in obst] + [0]), h0)
    s = s or min(7.6 / xm, 4.0 / max(ym, 0.1))
    X = lambda x: x * s
    Y = lambda y: y * s
    b = PIC
    gx2 = X(xm) + 0.8
    if sea:
        b += r'\fill[gray!15] %s rectangle %s;' % (P2(0, Y(y_end) - 0.3), P2(gx2, Y(y_end)))
        b += r'\draw[thick] %s -- %s;' % (P2(0, Y(y_end)), P2(gx2, Y(y_end)))
    elif ground:
        b += hatch(xmin if h0 <= 0 else 0, gx2, Y(y_end))
    if h0 > 0 and plat:
        b += r'\fill[gray!15] %s rectangle %s;' % (P2(-1.0, Y(y_end) - (0.3 if sea else 0)), P2(0, Y(h0)))
        b += r'\draw[thick] %s -- %s -- %s;' % (P2(-1.0, Y(h0)), P2(0, Y(h0)), P2(0, Y(y_end) - (0.3 if sea else 0)))
        if hlab:
            b += dimv(-1.35, Y(y_end), Y(h0), hlab, 'left')
    if path:
        b += r'\draw[dashed] ' + ' -- '.join(P2(X(x), Y(y)) for x, y in P) + ';'
    b += r'\fill %s circle (2.2pt);' % P2(0, Y(h0))
    if vlab:
        ex, ey = arrlen * cosd(th), arrlen * sind(th)
        b += r'\draw[very thick,%s] %s -- %s;' % (ARR, P2(0, Y(h0)), P2(ex, Y(h0) + ey))
        anc = 'above left' if th >= 20 else ('above' if th >= 0 else 'below right')
        b += r'\node[%s,inner sep=%dpt] at %s {%s};' % (anc, 5 if th == 0 else 3, P2(ex, Y(h0) + ey), vlab)
        if alab and abs(th) > 0:
            b += r'\draw[gray,dashed] %s -- ++(1.3,0);' % P2(0, Y(h0))
            r = arad
            b += r'\draw %s arc[start angle=0,end angle=%.1f,radius=%.2f];' % (P2(r, Y(h0)), th, r)
            if apos:
                ax, ay = apos
            elif th < 55 and not _inside_ok(P, s, h0, th):
                ax, ay = 0.82 * cosd(th + 14), 0.82 * sind(th + 14)
            else:
                ax, ay = 0.95 * cosd(th / 2) + 0.1, 0.95 * sind(th / 2)
            b += r'\node[font=\footnotesize] at %s {%s};' % (P2(ax, Y(h0) + ay), alab)
    for o in obst:
        x, h, kind, hl, xl = (list(o) + [None, None])[:5]
        xx, yy = X(x), Y(h)
        y0 = Y(y_end)
        if kind == 'wall':
            b += r'\fill[gray!35] %s rectangle %s; \draw %s rectangle %s;' % (P2(xx - 0.09, y0), P2(xx + 0.09, Y(h)), P2(xx - 0.09, y0), P2(xx + 0.09, Y(h)))
        elif kind == 'fence':
            b += r'\draw[very thick] %s -- %s;' % (P2(xx, y0), P2(xx, yy))
            b += r'\draw[thick] %s -- %s;' % (P2(xx - 0.12, yy), P2(xx + 0.12, yy))
        elif kind == 'post':
            b += r'\draw[line width=1.6pt] %s -- %s -- %s;' % (P2(xx, y0), P2(xx, yy), P2(xx + 0.5, yy))
        elif kind == 'net':
            b += r'\draw[thick] %s -- %s; \draw[line width=1.6pt] %s -- %s;' % (P2(xx, y0), P2(xx, yy), P2(xx, yy - 0.25), P2(xx, yy))
            b += r'\draw[gray] %s -- %s %s -- %s;' % (P2(xx - 0.05, yy - 0.3), P2(xx + 0.05, yy - 0.3), P2(xx - 0.05, yy - 0.6), P2(xx + 0.05, yy - 0.6))
        elif kind == 'hoop':
            b += r'\draw[line width=1.4pt] %s -- %s; \draw[thick] %s -- %s; \draw %s -- %s;' % (
                P2(xx - 0.22, yy), P2(xx + 0.22, yy), P2(xx + 0.22, yy), P2(xx + 0.4, yy), P2(xx + 0.4, yy - 0.3), P2(xx + 0.4, yy + 0.7))
            b += r'\draw[gray] %s -- %s -- %s;' % (P2(xx - 0.2, yy), P2(xx - 0.1, yy - 0.3), P2(xx + 0.2, yy))
            b += r'\draw[gray,dashed] %s -- %s;' % (P2(xx, yy), P2(xx, y0))
        if hl:
            b += dimv(xx + (0.75 if kind in ('post', 'hoop') else 0.35), y0, yy, hl, 'right')
        if xl:
            b += dimh(0, xx, y0 - 0.45, xl)
    for d in dims:
        if d[0] == 'h':
            _, x1, x2, y, t = d
            b += dimh(X(x1), X(x2), Y(y) if y is not None else Y(y_end) - 0.45, t)
        else:
            x, y1, y2, t = d[1:5]
            b += dimv(X(x), Y(y1), Y(y2), t, d[5] if len(d) > 5 else 'right')
    for x, y, t, anc in pts:
        b += r'\fill %s circle (1.8pt); \node[%s,inner sep=2.5pt] at %s {%s};' % (P2(X(x), Y(y)), anc, P2(X(x), Y(y)), t)
    if glabel:
        b += r'\node[above left,font=\footnotesize] at %s {%s};' % (P2(gx2, Y(y_end)), glabel)
    return b + extra + END


def vecfig(L, ang, vlab, comps=None, alab=None, Plab='P', length=2.4, traj=None, vanc=None):
    """在 P 點的速度箭咀（ang 由水平量度，向下為負）。comps=(水平標籤, 垂直標籤) 畫分量。
    traj=(vx, vy, t前, t後, 比例)：畫通過 P 的真實拋物線路徑（虛線）。"""
    b = PIC
    ex, ey = length * cosd(ang), length * sind(ang)
    if traj:
        vx, vy, tb, ta, k = traj
        n = 40
        pts = []
        for i in range(n + 1):
            tau = -tb + (ta + tb) * i / n
            pts.append((k * vx * tau, k * (vy * tau - 0.5 * g * tau * tau)))
        b += r'\draw[dashed] ' + ' -- '.join(P2(x, y) for x, y in pts) + ';'
    b += r'\draw[gray,dashed] (0,0) -- (%.3f,0);' % (max(ex, 1.6) * 1.15)
    b += r'\draw[very thick,%s] (0,0) -- %s;' % (ARR, P2(ex, ey))
    b += r'\fill (0,0) circle (2pt); \node[left,inner sep=4pt] at (0,0) {%s};' % Plab
    if vlab:
        b += r'\node[%s,inner sep=2pt] at %s {%s};' % (vanc or ('above right' if ang > 0 else 'below left'), P2(ex, ey), vlab)
    if alab:
        r = 0.8
        b += r'\draw (%.2f,0) arc[start angle=0,end angle=%.1f,radius=%.2f];' % (r, ang, r)
        b += r'\node[font=\footnotesize] at %s {%s};' % (P2(1.15 * cosd(ang / 2) + 0.1, 1.15 * sind(ang / 2)), alab)
    if comps:
        b += r'\draw[thick,%s] (0,0) -- %s;' % (ARR, P2(ex, 0))
        b += r'\draw[thick,dashed,%s] %s -- %s;' % (ARR, P2(ex, 0), P2(ex, ey))
        b += r'\node[%s,inner sep=3pt] at %s {%s};' % ('below' if ang > 0 else 'above right', P2(ex / 2 if ang > 0 else ex * 0.35, 0), comps[0])
        b += r'\node[right,inner sep=2pt] at %s {%s};' % (P2(ex, ey / 2), comps[1])
    return b + END


def gfmt(v):
    s = '%.6g' % round(v, 6)
    return '0' if s in ('0', '-0') else s


def dfmt(step):
    s = ('%.6f' % step).rstrip('0')
    dec = len(s.split('.')[1]) if '.' in s else 0

    def f(v):
        if abs(v) < 1e-12:
            return '0'
        t = '%.*f' % (dec, abs(v))
        return ('$-$' + t) if v < 0 else t
    return f


def graph(L, xr, yr, xl, yl, series, u=0.45, xe=1, ye=1, xfmt=None, yfmt=None, extra='', notes=()):
    """方格線圖（每格為正方形）。xr=(xmax, xstep)；yr=(ymin, ymax, ystep)。
    series: [(點列, 標籤, (x, y, anchor) 或 None, 線型)]。notes: [(x, y, 文字, anchor)]（數據座標）。"""
    xmax, xs = xr
    ymin, ymax, ys = yr
    nx = int(round(xmax / xs))
    ny = int(round((ymax - ymin) / ys))
    X = lambda x: x / xs * u
    Y = lambda y: (y - ymin) / ys * u
    y0 = Y(0) if ymin <= 0 <= ymax else 0
    W, H = nx * u, ny * u
    xfmt = xfmt or dfmt(xs * xe)
    yfmt = yfmt or dfmt(ys * ye)
    b = PIC + r'\draw[gray!40,line width=0.3pt] (0,0) grid[step=%.3f] %s;' % (u, P2(W, H))
    b += r'\draw[thick,%s] %s -- %s;' % (ARR, P2(0, y0), P2(W + 0.45, y0))
    b += r'\draw[thick,%s] %s -- %s;' % (ARR, P2(0, 0), P2(0, H + 0.45))
    for i in range(0, nx + 1, xe):
        if i == 0:
            continue
        b += r'\draw %s -- ++(0,-0.08);' % P2(X(i * xs), y0)
        b += r'\node[below,font=\footnotesize,inner sep=2pt] at %s {%s};' % (P2(X(i * xs), 0 if ymin < 0 else y0), xfmt(i * xs))
    for j in range(0, ny + 1, ye):
        v = ymin + j * ys
        b += r'\node[left,font=\footnotesize,inner sep=2pt] at %s {%s};' % (P2(0, Y(v)), yfmt(v))
    b += r'\node[right,font=\footnotesize] at %s {%s};' % (P2(W + 0.45, y0), xl)
    b += r'\node[above,font=\footnotesize] at %s {%s};' % (P2(0, H + 0.45), yl)
    for pts, lab, lp, opt in series:
        b += r'\draw[%s] ' % (opt or 'very thick') + ' -- '.join(P2(X(x), Y(y)) for x, y in pts) + ';'
        if lab and lp:
            b += r'\node[%s,font=\small,fill=white,inner sep=1.5pt] at %s {%s};' % (lp[2], P2(X(lp[0]), Y(lp[1])), lab)
    for x, y, txt, anc in notes:
        b += r'\node[%s,font=\footnotesize,fill=white,inner sep=1.5pt] at %s {%s};' % (anc, P2(X(x), Y(y)), txt)
    return b + extra + END


def panels(L, curves, xl, yl, signed=False):
    """四幅小線圖 A–D。curves: 四條點列，座標 x∈[0,1]，y∈[0,1]（signed 時 y∈[-1,1]）。"""
    w, h = 2.4, 1.7
    b = PIC
    for k, pts in enumerate(curves):
        ox = k * 3.55
        y0 = h / 2 if signed else 0
        b += r'\draw[thick,%s] %s -- %s;' % (ARR, P2(ox, 0 if not signed else 0), P2(ox, h + 0.25))
        b += r'\draw[thick,%s] %s -- %s;' % (ARR, P2(ox, y0), P2(ox + w + 0.25, y0))
        b += r'\node[above,font=\footnotesize] at %s {%s};' % (P2(ox, h + 0.25), yl)
        b += r'\node[below,font=\footnotesize] at %s {%s};' % (P2(ox + w + 0.2, y0), xl)
        b += r'\node[below left,inner sep=1.5pt,font=\footnotesize] at %s {0};' % P2(ox, y0)
        sy = (h / 2 - 0.08) if signed else (h - 0.1)
        b += r'\draw[very thick] ' + ' -- '.join(P2(ox + x * w, y0 + y * sy) for x, y in pts) + ';'
        b += r'\node[font=\bfseries] at %s {%s};' % (P2(ox + w / 2, -0.55), 'ABCD'[k])
    return b + END


def strobe(L, pts, nx, ny, u=0.5, labs=None, scale=None, origin_lab=None):
    """方格（正方形）上的頻閃影像。pts：方格座標 (i, j)，j 由上向下為負。"""
    b = PIC + r'\draw[gray!55,line width=0.4pt] (0,%.3f) grid[step=%.3f] (%.3f,0);' % (-ny * u, u, nx * u)
    b += r'\draw[thick] (0,%.3f) rectangle (%.3f,0);' % (-ny * u, nx * u)
    for k, (i, j) in enumerate(pts):
        b += r'\filldraw[fill=black] %s circle (3.2pt);' % P2(i * u, j * u)
        if labs and labs[k]:
            b += r'\node[above right,inner sep=1.5pt,font=\footnotesize] at %s {%s};' % (P2(i * u, j * u), labs[k])
    if scale:
        b += dimh(0, u, -ny * u - 0.4, scale)
    return b + END


def table(rows, cw=1.5, hw=2.8, rh=0.62):
    """rows: [(標題, [值...]), ...]。"""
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
        b += r'\node[font=\small] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[font=\small] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tfigs(rz, re_, **k):
    return {'fig_zh': table(rz, **k), 'fig_en': table(re_, **k)}


# ---------------- 題型 helper ----------------
CHECK = []
_LET = list('A' * 13 + 'B' * 12 + 'C' * 13 + 'D' * 12)
random.Random(20261228).shuffle(_LET)
_NMC = [0]


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    """答案字母按預設次序；why 內 @1 @2 @3 代表 wrong[0..2] 的字母，@0 代表答案字母。"""
    letter = _LET[_NMC[0]]
    _NMC[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    wl = [c for c in 'ABCD' if c != letter]
    for i in range(3):
        why_zh = why_zh.replace('@%d' % (i + 1), wl[i])
        why_en = why_en.replace('@%d' % (i + 1), wl[i])
    why_zh = why_zh.replace('@0', letter)
    why_en = why_en.replace('@0', letter)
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


def quad(a, b, c):
    """a t^2 + b t + c = 0 的兩根（小, 大）。"""
    D = math.sqrt(b * b - 4 * a * c)
    r1, r2 = (-b - D) / (2 * a), (-b + D) / (2 * a)
    return (min(r1, r2), max(r1, r2))


Q = []
#@@QUESTIONS@@
T = 'vel'
# =====================================================================
# vel — MC (17)
# =====================================================================
# V1 易
u, t = 8.0, 1.5
vy = g * t
v = math.hypot(u, vy)
wr = [U(u + vy), U(vy), U(math.hypot(u, 0.5 * g * t * t))]
Q.append(mc(T, 1,
    r'一塊石從崖頂以 8.0 m s$^{-1}$ 的速率水平拋出。拋出後 1.5 s（石仍在空中），石的速率是多少？' + GZ,
    r'A stone is thrown horizontally at 8.0 m s$^{-1}$ from the top of a cliff. What is the speed of the stone 1.5 s after it is thrown (it is still in the air)? ' + GE,
    U(v), wr,
    r'$v_y=gt=9.81\times1.5=%s$ m s$^{-1}$，$v=\sqrt{8.0^2+%s^2}=%s$ m s$^{-1}$。@1：把兩個分量直接相加；@2：只計垂直分量；@3：誤用 $\frac12gt^2$ 作垂直速度。' % (sf(vy), sf(vy), sf(v)),
    r'$v_y=gt=9.81\times1.5=%s$ m s$^{-1}$, $v=\sqrt{8.0^2+%s^2}=%s$ m s$^{-1}$. @1: the two components added directly; @2: vertical component only; @3: $\frac12gt^2$ wrongly used as the vertical velocity.' % (sf(vy), sf(vy), sf(v))))

# V2 易
u, th = 20.0, 35
Q.append(mc(T, 1,
    r'一個球從水平地面以 20 m s$^{-1}$ 的速率射出，方向在水平之上 35$^\circ$。球在最高點時的速率是多少？' + GZ,
    r'A ball is projected from level ground at 20 m s$^{-1}$ at 35$^\circ$ above the horizontal. What is the speed of the ball at its highest point? ' + GE,
    U(u * cosd(th)), ['0', U(u * sind(th)), U(u, 2)],
    r'在最高點，速度的垂直分量為零，只餘水平分量：$v=20\cos35^\circ=%s$ m s$^{-1}$。@1：誤以為最高點速度為零；@2：用了 $\sin$；@3：誤以為速率不變。' % sf(u * cosd(th)),
    r'At the highest point the vertical component is zero and only the horizontal component remains: $v=20\cos35^\circ=%s$ m s$^{-1}$. @1: the velocity wrongly taken as zero at the top; @2: $\sin$ used; @3: speed wrongly taken as constant.' % sf(u * cosd(th))))

# V3 易：判斷
Q.append(mc(T, 1,
    r'一個球從水平地面斜向上射出，其後落回地面。忽略空氣阻力。以下哪些有關球在飛行期間的陳述是正確的？\\(1) 球的速度的水平分量保持不變。\\(2) 每經過 1 s，球的速度的垂直分量改變 9.81 m s$^{-1}$。\\(3) 球在最高點時速率最小。',
    r'A ball is projected obliquely upwards from level ground and later lands on the ground. Neglect air resistance. Which of the following statements about the ball during its flight is/are correct?\\(1) The horizontal component of its velocity remains unchanged.\\(2) The vertical component of its velocity changes by 9.81 m s$^{-1}$ every second.\\(3) Its speed is the smallest at the highest point.',
    st('123'), [st('1'), st('12'), st('13')],
    r'(1) 水平方向不受力，$v_x$ 不變；(2) 垂直加速度為 $g$，每秒 $v_y$ 改變 9.81 m s$^{-1}$；(3) 最高點 $v_y=0$，速率 $=\sqrt{v_x^2+v_y^2}$ 最小。三句都正確。',
    r'(1) No horizontal force, so $v_x$ is constant; (2) the vertical acceleration is $g$, so $v_y$ changes by 9.81 m s$^{-1}$ each second; (3) at the top $v_y=0$, so the speed $\sqrt{v_x^2+v_y^2}$ is the smallest. All three are correct.'))

# V4 中：方向
u, th, t = 15.0, 50, 2.0
vx, vy = u * cosd(th), u * sind(th) - g * t
ang = atand(-vy / vx)
vy_wrong = u * sind(th) + g * t
Q.append(mc(T, 2,
    r'一個球從高台以 15 m s$^{-1}$ 的速率射出，方向在水平之上 50$^\circ$。射出後 2.0 s（球仍在空中），球的速度的方向是怎樣？' + GZ,
    r'A ball is projected from a high platform at 15 m s$^{-1}$ at 50$^\circ$ above the horizontal. What is the direction of its velocity 2.0 s after projection (the ball is still in the air)? ' + GE,
    ('水平之下 %s' % DEG(ang), '%s below the horizontal' % DEG(ang)),
    [('水平之上 %s' % DEG(ang), '%s above the horizontal' % DEG(ang)),
     ('水平之下 %s' % DEG(90 - ang), '%s below the horizontal' % DEG(90 - ang)),
     ('水平之下 %s' % DEG(atand(vy_wrong / vx)), '%s below the horizontal' % DEG(atand(vy_wrong / vx)))],
    r'$v_x=15\cos50^\circ=%s$ m s$^{-1}$，$v_y=15\sin50^\circ-9.81\times2.0=%s$ m s$^{-1}$（負號表示向下）。$\tan\alpha=\dfrac{%s}{%s}$，$\alpha=%s^\circ$，在水平之下。@1：忽略了負號，以為球仍向上；@2：$\tan$ 的分子分母倒轉；@3：把 $gt$ 加到 $u_y$ 上。' % (sf(vx), sf(vy), sf(-vy), sf(vx), sf(ang)),
    r'$v_x=15\cos50^\circ=%s$ m s$^{-1}$, $v_y=15\sin50^\circ-9.81\times2.0=%s$ m s$^{-1}$ (negative means downward). $\tan\alpha=\dfrac{%s}{%s}$, $\alpha=%s^\circ$ below the horizontal. @1: the negative sign ignored, so the ball is wrongly taken as still rising; @2: the ratio for $\tan$ inverted; @3: $gt$ added to $u_y$.' % (sf(vx), sf(vy), sf(-vy), sf(vx), sf(ang))))

# V5 中：逆向
h = 5.0
vyl = math.sqrt(2 * g * h)
Q.append(mc(T, 2,
    r'一個球從高 5.0 m 的平台邊緣水平拋出。球落地前一刻，其速度方向在水平之下 45$^\circ$。球被拋出時的速率是多少？' + GZ,
    r'A ball is thrown horizontally from the edge of a platform 5.0 m high. Just before it lands, its velocity is at 45$^\circ$ below the horizontal. What was the speed at which the ball was thrown? ' + GE,
    U(vyl), [U(math.sqrt(g * h)), U(vyl * math.sqrt(2)), U(vyl / 2)],
    r'落地時 $v_y=\sqrt{2gh}=\sqrt{2(9.81)(5.0)}=%s$ m s$^{-1}$。方向在水平之下 45$^\circ$，即 $v_x=v_y$，所以拋出速率 $=%s$ m s$^{-1}$。@1：漏了 $v^2=2gh$ 中的 2；@2：這是落地速率 $\sqrt2\,v_y$；@3：誤把 $v_x$ 當作 $v_y$ 的一半。' % (sf(vyl), sf(vyl)),
    r'On landing $v_y=\sqrt{2gh}=\sqrt{2(9.81)(5.0)}=%s$ m s$^{-1}$. At 45$^\circ$ below the horizontal $v_x=v_y$, so the throwing speed is %s m s$^{-1}$. @1: the factor 2 in $v^2=2gh$ omitted; @2: this is the landing speed $\sqrt2\,v_y$; @3: $v_x$ wrongly taken as half of $v_y$.' % (sf(vyl), sf(vyl))))

# V6 中：能量
u, h, th = 14.0, 22.0, 35
v = math.sqrt(u * u + 2 * g * h)
Q.append(mc(T, 2,
    r'一塊石從高 22 m 的崖頂以 14 m s$^{-1}$ 的速率擲出，方向在水平之上 35$^\circ$，最後落在崖下的海面。石擊中海面時的速率是多少？' + GZ,
    r'A stone is thrown from the top of a cliff 22 m high at 14 m s$^{-1}$ at 35$^\circ$ above the horizontal. It finally hits the sea below the cliff. What is its speed when it hits the sea? ' + GE,
    U(v), [U(math.sqrt(2 * g * h)), U(u + math.sqrt(2 * g * h)), U(math.sqrt((u * sind(th)) ** 2 + 2 * g * h))],
    r'由能量守恆：$\frac12mv^2=\frac12mu^2+mgh$，$v=\sqrt{14^2+2(9.81)(22)}=%s$ m s$^{-1}$，與擲出方向無關。@1：漏了初速；@2：把兩個速率直接相加；@3：只用了初速的垂直分量，漏了水平分量。' % sf(v),
    r'By conservation of energy: $\frac12mv^2=\frac12mu^2+mgh$, $v=\sqrt{14^2+2(9.81)(22)}=%s$ m s$^{-1}$, independent of the direction of throw. @1: initial speed omitted; @2: two speeds added directly; @3: only the vertical component of the initial velocity used, the horizontal component omitted.' % sf(v)))

# V7 中：判斷（同速率不同方向）
Q.append(mc(T, 2,
    r'兩塊相同的石 X 和 Y 從同一崖頂以相同的速率擲出。X 被水平擲出，Y 則以水平之上 40$^\circ$ 擲出。兩者都落在崖下同一水平地面上。忽略空氣阻力。以下哪些陳述是正確的？\\(1) X 和 Y 落地時的速率相同。\\(2) X 和 Y 在空中的時間相同。\\(3) X 和 Y 落地時的速度方向相同。',
    r'Two identical stones X and Y are thrown from the top of the same cliff with the same speed. X is thrown horizontally while Y is thrown at 40$^\circ$ above the horizontal. Both land on the same level ground below the cliff. Neglect air resistance. Which of the following statements is/are correct?\\(1) X and Y land with the same speed.\\(2) X and Y are in the air for the same time.\\(3) The directions of the velocities of X and Y on landing are the same.',
    st('1'), [st('12'), st('13'), st('123')],
    r'(1) 對：由能量守恆，$v=\sqrt{u^2+2gh}$，兩者相同。(2) 錯：Y 有向上的初速分量，先上升再下降，時間較長。(3) 錯：X 和 Y 的水平分量不同（$u$ 與 $u\cos40^\circ$），但落地速率相同，所以方向不同。',
    r'(1) Correct: by conservation of energy $v=\sqrt{u^2+2gh}$ for both. (2) Wrong: Y has an upward initial component, rises first and stays longer. (3) Wrong: their horizontal components differ ($u$ and $u\cos40^\circ$) while the landing speeds are equal, so the directions differ.'))

# V8 易：多久速度變水平
v0, a0 = 18.0, 30
vy0 = v0 * sind(a0)
tt = vy0 / g
Q.append(mc(T, 1,
    r'一個拋體在某一刻的速度為 18 m s$^{-1}$，方向在水平之上 30$^\circ$。再經過多少時間，拋體的速度會變成水平？' + GZ,
    r'At a certain instant, the velocity of a projectile is 18 m s$^{-1}$ at 30$^\circ$ above the horizontal. How much longer will it take for its velocity to become horizontal? ' + GE,
    sf(tt) + ' s', [sf(v0 / g) + ' s', sf(v0 * cosd(a0) / g) + ' s', sf(tt / 2) + ' s'],
    r'速度變成水平時 $v_y=0$。$v_y$ 由 $18\sin30^\circ=%s$ m s$^{-1}$ 減至 0：$t=\dfrac{%s}{9.81}=%s$ s。@1：用了整個速率 18 m s$^{-1}$；@2：用了 $\cos30^\circ$；@3：多除了 2。' % (sf(vy0), sf(vy0), sf(tt)),
    r'The velocity is horizontal when $v_y=0$. $v_y$ decreases from $18\sin30^\circ=%s$ m s$^{-1}$ to 0: $t=\dfrac{%s}{9.81}=%s$ s. @1: the whole speed 18 m s$^{-1}$ used; @2: $\cos30^\circ$ used; @3: wrongly divided by 2.' % (sf(vy0), sf(vy0), sf(tt))))

# V9 難：由某刻速度逆推初速
v1, a1, t1 = 10.0, -20, 1.2
vx = v1 * cosd(a1)
vy1 = v1 * sind(a1)
uy = vy1 + g * t1
u0 = math.hypot(vx, uy)
uy_w = vy1 - g * t1
Q.append(mc(T, 3,
    r'一個球從地面斜向上射出。射出後 1.2 s，球的速度為 10.0 m s$^{-1}$，方向在水平之下 20$^\circ$。球射出時的速率是多少？' + GZ,
    r'A ball is projected obliquely upwards from the ground. 1.2 s after projection, the velocity of the ball is 10.0 m s$^{-1}$ at 20$^\circ$ below the horizontal. What was the speed of projection? ' + GE,
    U(u0), [U(math.hypot(vx, uy_w)), U(uy), U(v1 + g * t1)],
    r'$v_x=10.0\cos20^\circ=%s$ m s$^{-1}$（不變）。取向上為正：$v_y=-10.0\sin20^\circ=%s$ m s$^{-1}$，$u_y=v_y+gt=%s+9.81(1.2)=%s$ m s$^{-1}$。$u=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$。@1：符號弄錯，$u_y=v_y-gt$；@2：只計了垂直分量；@3：把速率直接加上 $gt$。' % (sf(vx), sf(vy1), sf(vy1), sf(uy), sf(vx), sf(uy), sf(u0)),
    r'$v_x=10.0\cos20^\circ=%s$ m s$^{-1}$ (constant). Taking upward as positive: $v_y=-10.0\sin20^\circ=%s$ m s$^{-1}$, $u_y=v_y+gt=%s+9.81(1.2)=%s$ m s$^{-1}$. $u=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$. @1: sign error, $u_y=v_y-gt$; @2: vertical component only; @3: $gt$ added directly to the speed.' % (sf(vx), sf(vy1), sf(vy1), sf(uy), sf(vx), sf(uy), sf(u0))))

# V10 中：何時 45° 向下
u, th = 20.0, 30
ux, uy = u * cosd(th), u * sind(th)
t45 = (uy + ux) / g
Q.append(mc(T, 2,
    r'一個球從高塔頂以 20 m s$^{-1}$ 的速率射出，方向在水平之上 30$^\circ$。射出後多久，球的速度方向是在水平之下 45$^\circ$？（球仍在空中）' + GZ,
    r'A ball is projected from the top of a tall tower at 20 m s$^{-1}$ at 30$^\circ$ above the horizontal. How long after projection is its velocity directed at 45$^\circ$ below the horizontal? (The ball is still in the air.) ' + GE,
    sf(t45) + ' s', [sf((ux - uy) / g) + ' s', sf(ux / g) + ' s', sf(2 * uy / g) + ' s'],
    r'$u_x=20\cos30^\circ=%s$ m s$^{-1}$，$u_y=20\sin30^\circ=%s$ m s$^{-1}$。在水平之下 45$^\circ$ 時，$v_y=-u_x=-%s$ m s$^{-1}$：$-%s=%s-9.81t$，$t=%s$ s。@1：把 $v_y$ 取為 $+%s$（向上）；@2：漏了 $u_y$；@3：這是回到拋出高度的時間。' % (sf(ux), sf(uy), sf(ux), sf(ux), sf(uy), sf(t45), sf(ux)),
    r'$u_x=20\cos30^\circ=%s$ m s$^{-1}$, $u_y=20\sin30^\circ=%s$ m s$^{-1}$. At 45$^\circ$ below the horizontal, $v_y=-u_x=-%s$ m s$^{-1}$: $-%s=%s-9.81t$, $t=%s$ s. @1: $v_y$ taken as $+%s$ (upward); @2: $u_y$ omitted; @3: this is the time to return to the launch level.' % (sf(ux), sf(uy), sf(ux), sf(ux), sf(uy), sf(t45), sf(ux))))

# V11 易
Q.append(mc(T, 1,
    r'一架玩具車從桌邊水平駛出，落到地面。忽略空氣阻力。玩具車在空中時，以下哪一個物理量保持不變？',
    r'A toy car runs horizontally off the edge of a table and falls to the floor. Neglect air resistance. Which of the following quantities remains unchanged while the toy car is in the air?',
    ('速度的水平分量', 'the horizontal component of its velocity'),
    [('速率', 'its speed'), ('速度的垂直分量', 'the vertical component of its velocity'), ('速度的方向', 'the direction of its velocity')],
    r'水平方向沒有力作用，速度的水平分量不變。垂直分量因重力而增加，所以速率增加，速度方向也愈來愈向下。',
    r'There is no horizontal force, so the horizontal component of velocity is constant. The vertical component increases due to gravity, so the speed increases and the velocity turns more and more downward.'))

# V12 中：在某高度的速率（能量）
u, h = 16.0, 6.0
v = math.sqrt(u * u - 2 * g * h)
Q.append(mc(T, 2,
    r'一個球從水平地面以 16 m s$^{-1}$ 的速率斜向上射出（射出角不詳）。當球在地面之上 6.0 m 時，其速率是多少？' + GZ,
    r'A ball is projected obliquely upwards from level ground at 16 m s$^{-1}$ (the angle of projection is not given). What is the speed of the ball when it is 6.0 m above the ground? ' + GE,
    U(v), [U(math.sqrt(u * u - g * h)), U(math.sqrt(u * u + 2 * g * h)), U(u - math.sqrt(2 * g * h))],
    r'由能量守恆：$\frac12mv^2=\frac12mu^2-mgh$，$v=\sqrt{16^2-2(9.81)(6.0)}=%s$ m s$^{-1}$；答案與射出角無關，球上升或下降經過該高度時速率相同。@1：漏了 2；@2：符號錯，把位能加到動能上；@3：把速率直接相減。' % sf(v),
    r'By conservation of energy: $\frac12mv^2=\frac12mu^2-mgh$, $v=\sqrt{16^2-2(9.81)(6.0)}=%s$ m s$^{-1}$. It does not depend on the angle, and the speed is the same whether the ball is rising or falling at that height. @1: factor 2 omitted; @2: sign error, PE added to KE; @3: speeds subtracted directly.' % sf(v)))

# V13 易：由分量求速率（圖）
vx, vy = 5.0, 12.0
Q.append(mc(T, 1,
    r'一個被水平拋出的球在某一刻經過 P 點。下圖顯示球在 P 點時速度的水平分量和垂直分量。球在 P 點的速率是多少？',
    r'A ball thrown horizontally passes point P at a certain instant. The figure shows the horizontal and vertical components of its velocity at P. What is the speed of the ball at P?',
    U(math.hypot(vx, vy)), [U(vx + vy), U(vy - vx, 2), U(math.sqrt(vy * vy - vx * vx))],
    r'$v=\sqrt{5.0^2+12.0^2}=%s$ m s$^{-1}$。@1：把兩個分量直接相加；@2：把兩個分量相減；@3：用了 $\sqrt{12.0^2-5.0^2}$。' % sf(math.hypot(vx, vy)),
    r'$v=\sqrt{5.0^2+12.0^2}=%s$ m s$^{-1}$. @1: components added directly; @2: components subtracted; @3: $\sqrt{12.0^2-5.0^2}$ used.' % sf(math.hypot(vx, vy)),
    **figs(vecfig, -atand(vy / vx), '', comps=('5.0 ' + MS, '12.0 ' + MS), length=3.4,
           traj=(vx, -vy, vy / g, 0.12, 0.42))))

# V14 易：落地速率
u, h = 3.0, 2.0
vy = math.sqrt(2 * g * h)
Q.append(mc(T, 1,
    r'一隻滑板以 3.0 m s$^{-1}$ 的速率水平駛離一級高 2.0 m 的平台，落到下方地面。視滑板為質點。滑板落地前一刻的速率是多少？' + GZ,
    r'A skateboard leaves the edge of a platform 2.0 m high horizontally at 3.0 m s$^{-1}$ and falls to the ground below. Treat the skateboard as a particle. What is its speed just before it reaches the ground? ' + GE,
    U(math.hypot(u, vy)), [U(u + vy), U(vy), U(math.sqrt(u * u + g * h))],
    r'$v_y=\sqrt{2(9.81)(2.0)}=%s$ m s$^{-1}$，$v=\sqrt{3.0^2+%s^2}=%s$ m s$^{-1}$。@1：把分量直接相加；@2：漏了水平分量；@3：漏了 $2gh$ 中的 2。' % (sf(vy), sf(vy), sf(math.hypot(u, vy))),
    r'$v_y=\sqrt{2(9.81)(2.0)}=%s$ m s$^{-1}$, $v=\sqrt{3.0^2+%s^2}=%s$ m s$^{-1}$. @1: components added directly; @2: horizontal component omitted; @3: factor 2 in $2gh$ omitted.' % (sf(vy), sf(vy), sf(math.hypot(u, vy)))))

# V15 中：由落地速度求高度
v, a = 25.0, 53
vy = v * sind(a)
H = vy * vy / (2 * g)
Q.append(mc(T, 2,
    r'一個球從橋上被水平拋出，落在橋下的河面。球擊中河面前一刻的速度為 25 m s$^{-1}$，方向在水平之下 53$^\circ$。拋出點在河面之上多高？' + GZ,
    r'A ball is thrown horizontally from a bridge and lands on the river below. Just before it hits the water, its velocity is 25 m s$^{-1}$ at 53$^\circ$ below the horizontal. How high above the water was the point of projection? ' + GE,
    U(H, 3, 'm'), [U((v * cosd(a)) ** 2 / (2 * g), 3, 'm'), U(vy * vy / g, 3, 'm'), U(v * v / (2 * g), 3, 'm')],
    r'$v_y=25\sin53^\circ=%s$ m s$^{-1}$（拋出時 $u_y=0$）。$h=\dfrac{v_y^2}{2g}=\dfrac{%s^2}{2(9.81)}=%s$ m。@1：用了 $\cos$；@2：漏了 2；@3：用了整個速率，但水平分量與高度無關。' % (sf(vy), sf(vy), sf(H)),
    r'$v_y=25\sin53^\circ=%s$ m s$^{-1}$ ($u_y=0$ at projection). $h=\dfrac{v_y^2}{2g}=\dfrac{%s^2}{2(9.81)}=%s$ m. @1: $\cos$ used; @2: factor 2 omitted; @3: whole speed used, but the horizontal component has nothing to do with the height.' % (sf(vy), sf(vy), sf(H))))

# V16 中：最高點動能
m, u, th = 0.30, 16.0, 55
ke_top = 0.5 * m * (u * cosd(th)) ** 2
Q.append(mc(T, 2,
    r'一個質量為 0.30 kg 的球從地面以 16 m s$^{-1}$ 的速率射出，方向在水平之上 55$^\circ$。忽略空氣阻力。球在最高點時的動能是多少？',
    r'A ball of mass 0.30 kg is projected from the ground at 16 m s$^{-1}$ at 55$^\circ$ above the horizontal. Neglect air resistance. What is the kinetic energy of the ball at its highest point?',
    U(ke_top, 3, 'J'), ['0', U(0.5 * m * u * u, 3, 'J'), U(0.5 * m * (u * sind(th)) ** 2, 3, 'J')],
    r'最高點只餘水平分量 $v_x=16\cos55^\circ=%s$ m s$^{-1}$，$E_k=\frac12(0.30)(%s)^2=%s$ J。@1：誤以為最高點速度為零；@2：這是射出時的動能；@3：用了垂直分量。' % (sf(u * cosd(th)), sf(u * cosd(th)), sf(ke_top)),
    r'Only the horizontal component $v_x=16\cos55^\circ=%s$ m s$^{-1}$ remains at the top, $E_k=\frac12(0.30)(%s)^2=%s$ J. @1: velocity wrongly taken as zero at the top; @2: this is the KE at projection; @3: vertical component used.' % (sf(u * cosd(th)), sf(u * cosd(th)), sf(ke_top))))

# V17 難：判斷
Q.append(mc(T, 3,
    r'一個球從地面斜向上射出。$\alpha$ 是球在時間 $t$ 時的速度與水平所成的角（向上為正）。忽略空氣阻力。在球落地前，以下哪些陳述是正確的？\\(1) $\tan\alpha$ 隨 $t$ 均勻地減少。\\(2) 在任何相等的時距內，球的速度改變的大小都相同。\\(3) 在任何相等的時距內，球的速率改變都相同。',
    r'A ball is projected obliquely upwards from the ground. $\alpha$ is the angle between its velocity and the horizontal at time $t$ (upward positive). Neglect air resistance. Before the ball lands, which of the following statements is/are correct?\\(1) $\tan\alpha$ decreases uniformly with $t$.\\(2) In any equal time intervals, the magnitude of the change in velocity of the ball is the same.\\(3) In any equal time intervals, the change in speed of the ball is the same.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 對：$\tan\alpha=\dfrac{u_y-gt}{u_x}$，$u_x$ 不變，所以 $\tan\alpha$ 隨 $t$ 線性減少。(2) 對：加速度恆為 $g$，$\Delta v=g\Delta t$（方向向下）。(3) 錯：速率 $=\sqrt{u_x^2+v_y^2}$，先減後增且不是均勻改變。',
    r'(1) Correct: $\tan\alpha=\dfrac{u_y-gt}{u_x}$ with $u_x$ constant, so $\tan\alpha$ decreases linearly with $t$. (2) Correct: the acceleration is always $g$, so $\Delta v=g\Delta t$ (downward). (3) Wrong: speed $=\sqrt{u_x^2+v_y^2}$ first decreases then increases, and not uniformly.'))

# =====================================================================
# vel — S (7)
# =====================================================================
u, t = 6.0, 0.80
vy = g * t
v = math.hypot(u, vy)
Q.append(s(T, 1, 2, 3,
    r'一個網球被發球機以 6.0 m s$^{-1}$ 的速率水平射出。求射出後 0.80 s（球仍在空中）網球的速率。' + GZ,
    r'A tennis ball is fired horizontally from a ball machine at 6.0 m s$^{-1}$. Find the speed of the ball 0.80 s after it is fired (it is still in the air). ' + GE,
    r'$v_y=gt=9.81(0.80)=%s$ m s$^{-1}$ \quad 1M\\$v=\sqrt{6.0^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(vy), sf(vy), sf(v)),
    r'$v_y=gt=9.81(0.80)=%s$ m s$^{-1}$ \quad 1M\\$v=\sqrt{6.0^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(vy), sf(vy), sf(v))))

u, th, t = 20.0, 55, 2.5
vx, vy = u * cosd(th), u * sind(th) - g * t
v = math.hypot(vx, vy)
Q.append(s(T, 2, 2, 3,
    r'一個球從高台以 20 m s$^{-1}$ 的速率射出，方向在水平之上 55$^\circ$。求射出後 2.5 s（球仍在空中）球的速率。' + GZ,
    r'A ball is projected from a high platform at 20 m s$^{-1}$ at 55$^\circ$ above the horizontal. Find its speed 2.5 s after projection (it is still in the air). ' + GE,
    r'$v_x=20\cos55^\circ=%s$ m s$^{-1}$，$v_y=20\sin55^\circ-9.81(2.5)=%s$ m s$^{-1}$ \quad 1M\\$v=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(vx), sf(vy), sf(vx), sf(-vy), sf(v)),
    r'$v_x=20\cos55^\circ=%s$ m s$^{-1}$, $v_y=20\sin55^\circ-9.81(2.5)=%s$ m s$^{-1}$ \quad 1M\\$v=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(vx), sf(vy), sf(vx), sf(-vy), sf(v))))

u, h = 9.0, 18.0
v = math.sqrt(u * u + 2 * g * h)
Q.append(s(T, 2, 2, 3,
    r'一名學生站在高 18 m 的大廈天台邊，以 9.0 m s$^{-1}$ 的速率把一個網球擲出（方向未知），網球最後落在地面。利用能量守恆，求網球落地前一刻的速率。' + GZ,
    r'A student standing at the edge of the roof of a building 18 m high throws a tennis ball at 9.0 m s$^{-1}$ (direction unknown). The ball finally lands on the ground. Using conservation of energy, find the speed of the ball just before it lands. ' + GE,
    r'$\frac12mv^2=\frac12mu^2+mgh$，$v^2=9.0^2+2(9.81)(18)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$\frac12mv^2=\frac12mu^2+mgh$, $v^2=9.0^2+2(9.81)(18)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

vl, vyl = 14.0, 11.0
u0 = math.sqrt(vl ** 2 - vyl ** 2)
h = vyl ** 2 / (2 * g)
Q.append(s(T, 2, 3, 4,
    r'一個沙包從高處被水平拋出。沙包落地前一刻的速率為 14.0 m s$^{-1}$，其速度的垂直分量為 11.0 m s$^{-1}$。求沙包被拋出時的速率及拋出點的高度。' + GZ,
    r'A sandbag is thrown horizontally from a height. Just before it lands, its speed is 14.0 m s$^{-1}$ and the vertical component of its velocity is 11.0 m s$^{-1}$. Find the speed at which the sandbag was thrown and the height of the point of projection. ' + GE,
    r'水平分量不變：$u=\sqrt{14.0^2-11.0^2}=%s$ m s$^{-1}$ \quad 1M+1A\\$h=\dfrac{11.0^2}{2(9.81)}=%s$ m \quad 1A' % (sf(u0), sf(h)),
    r'The horizontal component is constant: $u=\sqrt{14.0^2-11.0^2}=%s$ m s$^{-1}$ \quad 1M+1A\\$h=\dfrac{11.0^2}{2(9.81)}=%s$ m \quad 1A' % (sf(u0), sf(h))))

u, vt = 22.0, 13.0
th = math.degrees(math.acos(vt / u))
H = (u * u - vt * vt) / (2 * g)
Q.append(s(T, 3, 3, 4,
    r'一個球從水平地面以 22 m s$^{-1}$ 的速率斜向上射出。球在最高點時的速率為 13 m s$^{-1}$。求射出角及球所達的最大高度。' + GZ,
    r'A ball is projected obliquely upwards from level ground at 22 m s$^{-1}$. Its speed at the highest point is 13 m s$^{-1}$. Find the angle of projection and the maximum height reached. ' + GE,
    r'最高點速率 $=u\cos\theta$：$\cos\theta=\dfrac{13}{22}$，$\theta=%s^\circ$ \quad 1A\\由能量守恆：$mgH=\frac12m(22^2-13^2)$ \quad 1M\\$H=%s$ m \quad 1A' % (sf(th), sf(H)),
    r'Speed at the top $=u\cos\theta$: $\cos\theta=\dfrac{13}{22}$, $\theta=%s^\circ$ \quad 1A\\By conservation of energy: $mgH=\frac12m(22^2-13^2)$ \quad 1M\\$H=%s$ m \quad 1A' % (sf(th), sf(H))))

u, th = 14.0, 40
Q.append(s(T, 1, 2, 3,
    r'一個排球從地面之上以 14 m s$^{-1}$ 的速率擊出，方向在水平之上 40$^\circ$。求球在最高點時的速率，並說明為何它不是零。' + GZ,
    r'A volleyball is hit at 14 m s$^{-1}$ at 40$^\circ$ above the horizontal. Find the speed of the ball at its highest point and state why it is not zero. ' + GE,
    r'$v=14\cos40^\circ=%s$ m s$^{-1}$ \quad 1A\\在最高點只有垂直分量為零，水平分量保持不變。 \quad 1' % sf(u * cosd(th)),
    r'$v=14\cos40^\circ=%s$ m s$^{-1}$ \quad 1A\\At the top only the vertical component is zero; the horizontal component is unchanged. \quad 1' % sf(u * cosd(th))))

u = 7.5
vy = math.sqrt(3) * u
t2 = vy / g
Q.append(s(T, 2, 3, 4,
    r'一塊石從高崖頂以 7.5 m s$^{-1}$ 的速率水平擲出。求擲出後多久，石的速率是擲出時速率的兩倍。（石仍在空中）' + GZ,
    r'A stone is thrown horizontally from the top of a high cliff at 7.5 m s$^{-1}$. How long after it is thrown is its speed twice its initial speed? (The stone is still in the air.) ' + GE,
    r'$v=2u=15$ m s$^{-1}$，$v_x=7.5$ m s$^{-1}$ \\$v_y=\sqrt{15^2-7.5^2}=%s$ m s$^{-1}$ \quad 1M+1A\\$t=\dfrac{v_y}{g}=%s$ s \quad 1A' % (sf(vy), sf(t2)),
    r'$v=2u=15$ m s$^{-1}$, $v_x=7.5$ m s$^{-1}$ \\$v_y=\sqrt{15^2-7.5^2}=%s$ m s$^{-1}$ \quad 1M+1A\\$t=\dfrac{v_y}{g}=%s$ s \quad 1A' % (sf(vy), sf(t2))))

# =====================================================================
# vel — SQ (10)
# =====================================================================
LBL = {'zh': {'sea': '海面', 'water': '水面', 'wall': '牆', 'ground': '地面', 'tower': '塔'},
       'en': {'sea': 'sea', 'water': 'water', 'wall': 'wall', 'ground': 'ground', 'tower': 'tower'}}

# VQ1 易
u, h = 11.0, 32.0
t = math.sqrt(2 * h / g)
vy = g * t
v = math.hypot(u, vy)
ang = atand(vy / u)
Q.append(sq(T, 2,
    r'圖 1 中，一名學生在碼頭邊高 32 m 的觀景台上，把一塊小石以 11 m s$^{-1}$ 的速率水平擲出，小石其後落在海面。' + GZ,
    r'In Figure 1, a student on a viewing platform 32 m above the sea throws a pebble horizontally at 11 m s$^{-1}$. The pebble then lands on the sea. ' + GE,
    [P(2, 3, r'求小石在空中的時間。', r'Find the time the pebble is in the air.',
       r'$32=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), r'$32=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
     P(1, 2, r'求小石擊中海面時速度的垂直分量。', r'Find the vertical component of the velocity of the pebble when it hits the sea.',
       r'$v_y=gt=%s$ m s$^{-1}$ \quad 1A' % sf(vy), r'$v_y=gt=%s$ m s$^{-1}$ \quad 1A' % sf(vy), '1A'),
     P(3, 4, r'求小石擊中海面時的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the pebble when it hits the sea.',
       r'$v=\sqrt{11^2+%s^2}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A\\方向：$\tan\alpha=\dfrac{%s}{11}$，在水平之下 $%s^\circ$ \quad 1A' % (sf(vy), sf(v), sf(vy), sf(ang)),
       r'$v=\sqrt{11^2+%s^2}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A\\Direction: $\tan\alpha=\dfrac{%s}{11}$, $%s^\circ$ below the horizontal \quad 1A' % (sf(vy), sf(v), sf(vy), sf(ang)), '1M+1A+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    fig_zh=scene('zh', u, 0, h0=h, sea=True, vlab='11 ' + MS, hlab='32 m', glabel=LBL['zh']['sea'], s=0.1),
    fig_en=scene('en', u, 0, h0=h, sea=True, vlab='11 ' + MS, hlab='32 m', glabel=LBL['en']['sea'], s=0.1)))

# VQ2 中：由 P 點速度逆推
vP, aP, tP = 15.0, 37, 0.60
vx, vyP = vP * cosd(aP), vP * sind(aP)
uy = vyP + g * tP
u0 = math.hypot(vx, uy)
th0 = atand(uy / vx)
hP = (uy ** 2 - vyP ** 2) / (2 * g)
Q.append(sq(T, 2,
    r'一個球從水平地面斜向上射出。射出後 0.60 s，球經過 P 點，其速度為 15 m s$^{-1}$，方向在水平之上 37$^\circ$（圖 1）。' + GZ,
    r'A ball is projected obliquely upwards from level ground. 0.60 s after projection, it passes point P with a velocity of 15 m s$^{-1}$ at 37$^\circ$ above the horizontal (Figure 1). ' + GE,
    [P(2, 3, r'求球在 P 點時速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the velocity of the ball at P.',
       r'$v_x=15\cos37^\circ=%s$ m s$^{-1}$ \quad 1A\\$v_y=15\sin37^\circ=%s$ m s$^{-1}$（向上） \quad 1A' % (sf(vx), sf(vyP)),
       r'$v_x=15\cos37^\circ=%s$ m s$^{-1}$ \quad 1A\\$v_y=15\sin37^\circ=%s$ m s$^{-1}$ (upward) \quad 1A' % (sf(vx), sf(vyP)), '1A+1A'),
     P(3, 4, r'求球射出時的速度（大小及方向）。', r'Find the velocity of projection (magnitude and direction).',
       r'$u_y=v_y+gt=%s+9.81(0.60)=%s$ m s$^{-1}$ \quad 1M\\$u=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$ \quad 1A\\在水平之上 $\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ \quad 1A' % (sf(vyP), sf(uy), sf(vx), sf(uy), sf(u0), sf(uy), sf(vx), sf(th0)),
       r'$u_y=v_y+gt=%s+9.81(0.60)=%s$ m s$^{-1}$ \quad 1M\\$u=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$ \quad 1A\\at $\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ above the horizontal \quad 1A' % (sf(vyP), sf(uy), sf(vx), sf(uy), sf(u0), sf(uy), sf(vx), sf(th0)), '1M+1A+1A'),
     P(2, 3, r'求 P 點在地面之上的高度。', r'Find the height of P above the ground.',
       r'$v_y^2=u_y^2-2gh$：$%s^2=%s^2-2(9.81)h$ \quad 1M\\$h=%s$ m \quad 1A' % (sf(vyP), sf(uy), sf(hP)),
       r'$v_y^2=u_y^2-2gh$: $%s^2=%s^2-2(9.81)h$ \quad 1M\\$h=%s$ m \quad 1A' % (sf(vyP), sf(uy), sf(hP)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(vecfig, aP, '15 ' + MS, alab=r'37$^\circ$', length=2.4,
           traj=(vx, vyP, tP, 0.8, 0.42), vanc='above left')))

# VQ3 難：能量結合
m, u, th, h = 0.40, 10.0, 30, 12.0
ux, uy = u * cosd(th), u * sind(th)
KEt = 0.5 * m * ux * ux
H = h + uy * uy / (2 * g)
vl = math.sqrt(u * u + 2 * g * h)
Q.append(sq(T, 2,
    r'一個質量為 0.40 kg 的球從高 12 m 的天台邊緣以 10 m s$^{-1}$ 的速率擲出，方向在水平之上 30$^\circ$，最後落在地面（圖 1）。' + GZ,
    r'A ball of mass 0.40 kg is thrown from the edge of a roof 12 m high at 10 m s$^{-1}$ at 30$^\circ$ above the horizontal, and it finally lands on the ground (Figure 1). ' + GE,
    [P(2, 3, r'求球在最高點時的動能。', r'Find the kinetic energy of the ball at its highest point.',
       r'$v=10\cos30^\circ=%s$ m s$^{-1}$ \quad 1M\\$E_k=\frac12(0.40)(%s)^2=%s$ J \quad 1A' % (sf(ux), sf(ux), sf(KEt)),
       r'$v=10\cos30^\circ=%s$ m s$^{-1}$ \quad 1M\\$E_k=\frac12(0.40)(%s)^2=%s$ J \quad 1A' % (sf(ux), sf(ux), sf(KEt)), '1M+1A'),
     P(2, 3, r'求球所達的最大高度（由地面量起）。', r'Find the maximum height reached by the ball, measured from the ground.',
       r'上升高度 $=\dfrac{(10\sin30^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\最大高度 $=12+%s=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(uy * uy / (2 * g)), sf(H)),
       r'Rise above the roof $=\dfrac{(10\sin30^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\Maximum height $=12+%s=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(uy * uy / (2 * g)), sf(H)), '1M+1A'),
     P(2, 3, r'利用能量守恆，求球落地前一刻的速率。', r'Using conservation of energy, find the speed of the ball just before it lands.',
       r'$\frac12mv^2=\frac12mu^2+mgh$，$v^2=10^2+2(9.81)(12)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vl),
       r'$\frac12mv^2=\frac12mu^2+mgh$, $v^2=10^2+2(9.81)(12)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vl), '1M+1A'),
     P(1, 2, r'若改以相同速率在水平之下 30$^\circ$ 擲出球，球落地前一刻的速率會否改變？解釋你的答案。',
       r'If the ball were thrown at the same speed but at 30$^\circ$ below the horizontal, would its speed just before landing change? Explain.',
       r'不變，因為初動能和下降高度都相同，由能量守恆落地動能相同。 \quad 1',
       r'No. The initial KE and the height fallen are the same, so by conservation of energy the KE on landing is the same. \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, th, h0=h, vlab='10 ' + MS, alab=r'30$^\circ$', hlab='12 m', s=0.27, arrlen=1.6)))

# VQ4 中：數據表
ts = [0, 0.20, 0.40, 0.60, 0.80]
vys = [6.0 - g * t for t in ts]
acc = (vys[-1] - vys[0]) / 0.80
v4 = math.hypot(4.5, vys[2])
a4 = atand(vys[2] / 4.5)
rz = [('時間 $t$ / s', [fx(t, 2) for t in ts]), ('$v_x$ / m s$^{-1}$', ['4.50'] * 5), ('$v_y$ / m s$^{-1}$', [('$-$' + fx(-v, 2)) if v < 0 else fx(v, 2) for v in vys])]
re_ = [('time $t$ / s', [fx(t, 2) for t in ts]), ('$v_x$ / m s$^{-1}$', ['4.50'] * 5), ('$v_y$ / m s$^{-1}$', [('$-$' + fx(-v, 2)) if v < 0 else fx(v, 2) for v in vys])]
Q.append(sq(T, 2,
    r'一名學生用影片分析軟件研究一個斜向上拋出的球。表 1 列出球在不同時間 $t$ 的速度的水平分量 $v_x$ 和垂直分量 $v_y$（向上為正）。忽略空氣阻力。',
    r'A student uses video analysis software to study a ball thrown obliquely upwards. Table 1 lists the horizontal component $v_x$ and the vertical component $v_y$ (upward positive) of its velocity at different times $t$. Neglect air resistance.',
    [P(2, 3, r'表中 $v_x$ 保持不變。這說明球在水平方向作甚麼運動？解釋原因。', r'$v_x$ in the table stays constant. What does this show about the horizontal motion of the ball? Explain.',
       r'水平方向作勻速運動 \quad 1\\因為球在水平方向不受力（只受重力，重力是垂直的）。 \quad 1',
       r'The horizontal motion is uniform (constant velocity) \quad 1\\because there is no horizontal force on the ball (only gravity, which is vertical). \quad 1', '1+1'),
     P(2, 3, r'利用表中數據，求球在垂直方向的加速度。', r'Using the data in the table, find the vertical acceleration of the ball.',
       r'$a=\dfrac{%s-%s}{0.80}$ \quad 1M\\$=%s$ m s$^{-2}$（即向下 9.81 m s$^{-2}$） \quad 1A' % (fx(vys[-1], 2), fx(vys[0], 2), sf(acc)),
       r'$a=\dfrac{%s-%s}{0.80}$ \quad 1M\\$=%s$ m s$^{-2}$ (i.e. 9.81 m s$^{-2}$ downward) \quad 1A' % (fx(vys[-1], 2), fx(vys[0], 2), sf(acc)), '1M+1A'),
     P(2, 3, r'求球在 $t=0.40$ s 時的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the ball at $t=0.40$ s.',
       r'$v=\sqrt{4.50^2+%s^2}=%s$ m s$^{-1}$ \quad 1A\\在水平之上 $\tan^{-1}\dfrac{%s}{4.50}=%s^\circ$ \quad 1A' % (fx(vys[2], 2), sf(v4), fx(vys[2], 2), sf(a4)),
       r'$v=\sqrt{4.50^2+%s^2}=%s$ m s$^{-1}$ \quad 1A\\at $\tan^{-1}\dfrac{%s}{4.50}=%s^\circ$ above the horizontal \quad 1A' % (fx(vys[2], 2), sf(v4), fx(vys[2], 2), sf(a4)), '1A+1A'),
     P(1, 2, r'估計球在甚麼時間到達最高點。', r'Estimate the time at which the ball reaches its highest point.',
       r'$v_y=0$：$t=\dfrac{6.00}{9.81}=%s$ s \quad 1A' % sf(6.0 / g), r'$v_y=0$: $t=\dfrac{6.00}{9.81}=%s$ s \quad 1A' % sf(6.0 / g), '1A')],
    cap_zh='表 1', cap_en='Table 1', **tfigs(rz, re_, cw=1.3, hw=2.8)))

# VQ5 易
u, h = 1.8, 0.95
t = math.sqrt(2 * h / g)
vy = g * t
v = math.hypot(u, vy)
Q.append(sq(T, 1,
    r'一枚硬幣以 1.8 m s$^{-1}$ 的速率水平滑離一張高 0.95 m 的櫃枱邊緣，落到地上（圖 1）。' + GZ,
    r'A coin slides horizontally off the edge of a counter 0.95 m high at 1.8 m s$^{-1}$ and falls to the floor (Figure 1). ' + GE,
    [P(2, 3, r'求硬幣在空中的時間。', r'Find the time the coin is in the air.',
       r'$0.95=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), r'$0.95=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
     P(1, 2, r'求硬幣落地前一刻速度的垂直分量。', r'Find the vertical component of the velocity of the coin just before it lands.',
       r'$v_y=gt=%s$ m s$^{-1}$ \quad 1A' % sf(vy), r'$v_y=gt=%s$ m s$^{-1}$ \quad 1A' % sf(vy), '1A'),
     P(2, 3, r'求硬幣落地前一刻的速率。', r'Find the speed of the coin just before it lands.',
       r'$v=\sqrt{1.8^2+%s^2}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(vy), sf(v)), r'$v=\sqrt{1.8^2+%s^2}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(vy), sf(v)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, 0, h0=h, vlab='1.8 ' + MS, hlab='0.95 m', s=3.0)))

# VQ6 難：水槍擊中牆，逆向
dh, ang = 0.18, 14
vy = math.sqrt(2 * g * dh)
t = vy / g
u = vy / tand(ang)
d = u * t
h0 = 0.6
_gun = (r'\draw[thick,fill=gray!30] (-0.75,%.3f) rectangle (0,%.3f);' % (h0 * 3.2 - 0.09, h0 * 3.2 + 0.09) +
        r'\draw[thick,fill=gray!30] (-0.55,%.3f) -- (-0.35,%.3f) -- (-0.45,%.3f) -- (-0.68,%.3f) -- cycle;' % (h0 * 3.2 - 0.09, h0 * 3.2 - 0.09, h0 * 3.2 - 0.55, h0 * 3.2 - 0.55) +
        r'\draw[gray,dashed] (0,%.3f) -- (%.3f,%.3f);' % (h0 * 3.2, d * 3.2 - 0.05, h0 * 3.2))
_ex = (r'\draw[gray,dashed] %s -- ++(0.9,0);' % P2(d * 3.2 - 0.95, (h0 - dh) * 3.2) +
       r'\draw[very thick,%s] %s -- %s;' % (ARR, P2(d * 3.2 - 0.95, (h0 - dh) * 3.2 + 0.95 * tand(ang)), P2(d * 3.2 - 0.12, (h0 - dh) * 3.2 + 0.12 * tand(ang))) +
       r'\node[font=\footnotesize] at %s {14$^\circ$};' % P2(d * 3.2 - 0.62, (h0 - dh) * 3.2 - 0.18))
Q.append(sq(T, 3,
    r'一支玩具水槍的槍管保持水平，對準一幅垂直的牆射水。水點擊中牆的位置比槍口低 0.18 m，擊中牆時水點的速度方向在水平之下 14$^\circ$（圖 1）。視水點為只受重力作用的質點。' + GZ,
    r'A toy water gun with its barrel kept horizontal squirts water at a vertical wall. The water drops hit the wall at a point 0.18 m below the level of the nozzle, and their velocity on hitting the wall is at 14$^\circ$ below the horizontal (Figure 1). Treat each drop as a particle acted on by gravity only. ' + GE,
    [P(2, 3, r'求水點擊中牆時速度的垂直分量。', r'Find the vertical component of the velocity of a drop when it hits the wall.',
       r'$v_y^2=2(9.81)(0.18)$ \quad 1M\\$v_y=%s$ m s$^{-1}$ \quad 1A' % sf(vy), r'$v_y^2=2(9.81)(0.18)$ \quad 1M\\$v_y=%s$ m s$^{-1}$ \quad 1A' % sf(vy), '1M+1A'),
     P(1, 2, r'求水點由槍口到達牆所需的時間。', r'Find the time taken for a drop to travel from the nozzle to the wall.',
       r'$t=\dfrac{v_y}{g}=%s$ s \quad 1A' % sf(t), r'$t=\dfrac{v_y}{g}=%s$ s \quad 1A' % sf(t), '1A'),
     P(2, 3, r'求水離開槍口時的速率。', r'Find the speed of the water as it leaves the nozzle.',
       r'$\tan14^\circ=\dfrac{v_y}{u}$ \quad 1M\\$u=\dfrac{%s}{\tan14^\circ}=%s$ m s$^{-1}$ \quad 1A' % (sf(vy), sf(u)),
       r'$\tan14^\circ=\dfrac{v_y}{u}$ \quad 1M\\$u=\dfrac{%s}{\tan14^\circ}=%s$ m s$^{-1}$ \quad 1A' % (sf(vy), sf(u)), '1M+1A'),
     P(1, 2, r'求槍口與牆之間的水平距離。', r'Find the horizontal distance between the nozzle and the wall.',
       r'$d=ut=%s$ m \quad 1A' % sf(d), r'$d=ut=%s$ m \quad 1A' % sf(d), '1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, 0, h0=h0, x_stop=d, s=3.2, plat=False, obst=[(d + 0.03, 1.0, 'wall')],
           dims=[('v', d - 0.62, h0 - dh, h0, '0.18 m', 'left')], extra=_ex + _gun, ground=True)))

# VQ7 中：能量 + 方向
u, th, hh = 24.0, 35, 5.0
ux = u * cosd(th)
v5 = math.sqrt(u * u - 2 * g * hh)
vy5 = math.sqrt(v5 * v5 - ux * ux)
a5 = atand(vy5 / ux)
Q.append(sq(T, 2,
    r'一個足球從水平地面以 24 m s$^{-1}$ 的速率被踢出，方向在水平之上 35$^\circ$。' + GZ,
    r'A football is kicked from level ground at 24 m s$^{-1}$ at 35$^\circ$ above the horizontal. ' + GE,
    [P(2, 3, r'求足球在最高點時的速率，並解釋為何它不是零。', r'Find the speed of the football at its highest point and explain why it is not zero.',
       r'$v=24\cos35^\circ=%s$ m s$^{-1}$ \quad 1A\\最高點時只有垂直分量為零；水平方向不受力，水平分量不變。 \quad 1' % sf(ux),
       r'$v=24\cos35^\circ=%s$ m s$^{-1}$ \quad 1A\\At the top only the vertical component is zero; there is no horizontal force so the horizontal component is unchanged. \quad 1' % sf(ux), '1A+1'),
     P(2, 3, r'足球在下降途中經過地面之上 5.0 m 的一點 R。利用能量守恆，求足球在 R 點的速率。', r'On its way down, the football passes a point R 5.0 m above the ground. Using conservation of energy, find the speed of the football at R.',
       r'$\frac12mv^2=\frac12m(24)^2-mg(5.0)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v5),
       r'$\frac12mv^2=\frac12m(24)^2-mg(5.0)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v5), '1M+1A'),
     P(2, 3, r'求足球在 R 點時速度的方向。', r'Find the direction of the velocity of the football at R.',
       r'$v_y=\sqrt{%s^2-%s^2}=%s$ m s$^{-1}$（向下） \quad 1M\\在水平之下 $\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ \quad 1A' % (sf(v5), sf(ux), sf(vy5), sf(vy5), sf(ux), sf(a5)),
       r'$v_y=\sqrt{%s^2-%s^2}=%s$ m s$^{-1}$ (downward) \quad 1M\\$\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ below the horizontal \quad 1A' % (sf(v5), sf(ux), sf(vy5), sf(vy5), sf(ux), sf(a5)), '1M+1A')]))

# VQ8 中：塔頂水平拋出，落地方向 60°
h, ang = 20.0, 60
vy = math.sqrt(2 * g * h)
u = vy / tand(ang)
t = vy / g
R = u * t
Q.append(sq(T, 2,
    r'一個球從高 20 m 的塔頂被水平拋出。球落地前一刻的速度方向在水平之下 60$^\circ$（圖 1）。' + GZ,
    r'A ball is thrown horizontally from the top of a tower 20 m high. Just before it lands, its velocity is at 60$^\circ$ below the horizontal (Figure 1). ' + GE,
    [P(2, 3, r'求球落地前一刻速度的垂直分量。', r'Find the vertical component of the velocity of the ball just before it lands.',
       r'$v_y^2=2(9.81)(20)$ \quad 1M\\$v_y=%s$ m s$^{-1}$ \quad 1A' % sf(vy), r'$v_y^2=2(9.81)(20)$ \quad 1M\\$v_y=%s$ m s$^{-1}$ \quad 1A' % sf(vy), '1M+1A'),
     P(2, 3, r'求球被拋出時的速率。', r'Find the speed at which the ball was thrown.',
       r'$\tan60^\circ=\dfrac{v_y}{u}$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % sf(u), r'$\tan60^\circ=\dfrac{v_y}{u}$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % sf(u), '1M+1A'),
     P(2, 3, r'求落地點與塔底之間的距離。', r'Find the distance between the landing point and the foot of the tower.',
       r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1M\\距離 $=%s\times%s=%s$ m \quad 1A' % (sf(vy), sf(t), sf(u), sf(t), sf(R)),
       r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1M\\Distance $=%s\times%s=%s$ m \quad 1A' % (sf(vy), sf(t), sf(u), sf(t), sf(R)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, 0, h0=h, vlab='$u$', hlab='20 m', s=0.17,
           extra=r'\draw[gray,dashed] %s -- ++(0.9,0); \draw[very thick,%s] %s -- ++(%.3f,%.3f); \draw %s arc[start angle=0,end angle=-60,radius=0.45]; \node[font=\footnotesize] at %s {60$^\circ$};' % (
               P2(R * 0.17, 0.0 + 0.0), ARR, P2(R * 0.17, 0.0), 0.55, -0.95, P2(R * 0.17 + 0.45, 0.0), P2(R * 0.17 + 0.78, -0.3)))))

# VQ9 難：v_y–t 圖（數據與 b3 不同：u_y = 12.0，u_x = 10.0）
uy, ux = 12.0, 10.0
assert ux < uy  # t1 必須在落地前
assert sf(ux * tand(float(sf(90 - atand(uy / ux))))) == sf(ux * ux / uy)  # 用捨入角度計亦得相同 v_y
Tf = 2 * uy / g
u0 = math.hypot(ux, uy)
th0 = atand(uy / ux)
vy25 = uy - g * 2.0
v25 = math.hypot(ux, vy25)
tp = (ux * ux + uy * uy) / (g * uy)
phi = 90 - th0  # 與初速度垂直的方向在水平之下 (90° − θ)
vyp = ux * tand(phi)
assert abs(vyp - ux * ux / uy) < 1e-9
gz = graph('zh', (3.0, 0.5), (-15, 15, 5), '$t$ / s', '$v_y$ / m s$^{-1}$', [([(0, uy), (Tf, -uy)], None, None, 'very thick')],
           u=0.55, xe=2, notes=[(0.05, uy, '12.0', 'above right')])
ge = gz
Q.append(sq(T, 3,
    r'一個球從水平地面斜向上射出，%s s 後落回地面。圖 1 顯示球的速度的垂直分量 $v_y$（向上為正）與時間 $t$ 的關係。球的速度的水平分量是 10.0 m s$^{-1}$。忽略空氣阻力。' % sf(Tf),
    r'A ball is projected obliquely upwards from level ground and lands on the ground %s s later. Figure 1 shows how the vertical component $v_y$ (upward positive) of its velocity varies with time $t$. The horizontal component of its velocity is 10.0 m s$^{-1}$. Neglect air resistance.' % sf(Tf),
    [P(2, 3, r'求球射出時的速度（大小及方向）。', r'Find the velocity of projection (magnitude and direction).',
       r'$u=\sqrt{10.0^2+12.0^2}=%s$ m s$^{-1}$ \quad 1A\\在水平之上 $\tan^{-1}\dfrac{12.0}{10.0}=%s^\circ$ \quad 1A' % (sf(u0), sf(th0)),
       r'$u=\sqrt{10.0^2+12.0^2}=%s$ m s$^{-1}$ \quad 1A\\at $\tan^{-1}\dfrac{12.0}{10.0}=%s^\circ$ above the horizontal \quad 1A' % (sf(u0), sf(th0)), '1A+1A'),
     P(2, 3, r'求球在 $t=2.0$ s 時的速率。', r'Find the speed of the ball at $t=2.0$ s.',
       r'由圖（斜率 $=-9.81$ m s$^{-2}$）：$v_y=12.0-9.81(2.0)=%s$ m s$^{-1}$ \quad 1M\\$v=\sqrt{10.0^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(vy25), sf(-vy25), sf(v25)),
       r'From the graph (slope $=-9.81$ m s$^{-2}$): $v_y=12.0-9.81(2.0)=%s$ m s$^{-1}$ \quad 1M\\$v=\sqrt{10.0^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(vy25), sf(-vy25), sf(v25)), '1M+1A'),
     P(3, 5, r'在某時間 $t_1$，球的速度與其初速度互相垂直。求 $t_1$。（提示：若初速度在水平之上 $\theta$，與它垂直的速度在水平之下 $(90^\circ-\theta)$。）',
       r'At a certain time $t_1$, the velocity of the ball is perpendicular to its initial velocity. Find $t_1$. (Hint: if the initial velocity is at $\theta$ above the horizontal, a velocity perpendicular to it is at $(90^\circ-\theta)$ below the horizontal.)',
       r'速度在水平之下 $90^\circ-%s^\circ=%s^\circ$，$v_x=10.0$ m s$^{-1}$ 不變：$|v_y|=10.0\tan%s^\circ$ \quad 1M\\$v_y=%s$ m s$^{-1}$（向下） \quad 1A\\$t_1=\dfrac{12.0-(%s)}{9.81}=%s$ s \quad 1A' % (sf(th0), sf(phi), sf(phi), sf(-vyp), sf(-vyp), sf(tp)),
       r'The velocity is at $90^\circ-%s^\circ=%s^\circ$ below the horizontal, with $v_x=10.0$ m s$^{-1}$ unchanged: $|v_y|=10.0\tan%s^\circ$ \quad 1M\\$v_y=%s$ m s$^{-1}$ (downward) \quad 1A\\$t_1=\dfrac{12.0-(%s)}{9.81}=%s$ s \quad 1A' % (sf(th0), sf(phi), sf(phi), sf(-vyp), sf(-vyp), sf(tp)), '1M+1A+1A')],
    cap_zh='圖 1', cap_en='Figure 1', fig=gz))

# VQ10 中：同速率兩個方向
h, u, thQ = 15.0, 12.0, 40
vl = math.sqrt(u * u + 2 * g * h)


def two_paths(L):
    s_ = 0.16
    pP = path_pts(u, 0, h)
    b = scene(L, u, thQ, h0=h, hlab='15 m', s=s_, vlab=None)
    b = b.replace(END, '')
    b += r'\draw[dashed] ' + ' -- '.join(P2(x * s_, y * s_) for x, y in pP) + ';'
    b += r'\draw[very thick,%s] %s -- ++(1.1,0); \node[right,inner sep=3pt] at %s {P};' % (ARR, P2(0, h * s_), P2(1.1, h * s_))
    b += r'\draw[very thick,%s] %s -- ++(%.3f,%.3f); \node[above left,inner sep=2pt] at %s {Q};' % (ARR, P2(0, h * s_), 1.1 * cosd(thQ), 1.1 * sind(thQ), P2(1.1 * cosd(thQ), h * s_ + 1.1 * sind(thQ)))
    b += r'\draw %s arc[start angle=0,end angle=40,radius=0.6]; \node[font=\footnotesize] at %s {40$^\circ$};' % (P2(0.6, h * s_), P2(0.95, h * s_ + 0.3))
    return b + END


tP = math.sqrt(2 * h / g)
Q.append(sq(T, 2,
    r'兩個相同的球 P 和 Q 從高 15 m 的崖頂以相同的速率 12 m s$^{-1}$ 擲出。P 被水平擲出，Q 則以水平之上 40$^\circ$ 擲出（圖 1）。兩球都落在崖下的水平地面上。' + GZ,
    r'Two identical balls P and Q are thrown from the top of a cliff 15 m high with the same speed of 12 m s$^{-1}$. P is thrown horizontally while Q is thrown at 40$^\circ$ above the horizontal (Figure 1). Both land on the level ground below. ' + GE,
    [P(2, 3, r'解釋為何 P 和 Q 落地時的速率相同。', r'Explain why P and Q land with the same speed.',
       r'兩球的初動能相同，下降的高度相同（位能減少相同） \quad 1\\由能量守恆，落地時動能相同，所以速率相同。 \quad 1',
       r'Both have the same initial KE and fall through the same height (same loss in PE) \quad 1\\so by conservation of energy they have the same KE, hence the same speed, on landing. \quad 1', '1+1'),
     P(2, 3, r'求兩球落地時的速率。', r'Find the speed of the balls on landing.',
       r'$v=\sqrt{12^2+2(9.81)(15)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vl), r'$v=\sqrt{12^2+2(9.81)(15)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vl), '1M+1A'),
     P(2, 3, r'哪一個球先落地？解釋你的答案。', r'Which ball lands first? Explain your answer.',
       r'P 先落地。 \quad 1\\P 的初速沒有垂直分量；Q 有向上的分量，要先上升再下降，所需時間較長（P 需 %s s）。 \quad 1' % sf(tP),
       r'P lands first. \quad 1\\P has no vertical component initially, while Q has an upward component, so Q rises first and then falls, taking longer (P takes %s s). \quad 1' % sf(tP), '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=two_paths('zh'), fig_en=two_paths('en')))

T = 'mixed'
# =====================================================================
# mixed — MC (17)
# =====================================================================
# M1 易
vb, uu = 2.5, 8.0
Q.append(mc(T, 1,
    r'一名滑板少年在水平路面上以 2.5 m s$^{-1}$ 的恆定速度前進。他把一個球相對自己以 8.0 m s$^{-1}$ 鉛垂向上拋出。對站在路旁的觀察者而言，球離手時的速率是多少？',
    r'A skateboarder moves at a constant velocity of 2.5 m s$^{-1}$ on a level road. He throws a ball vertically upwards at 8.0 m s$^{-1}$ relative to himself. To an observer standing at the roadside, what is the speed of the ball as it leaves his hand?',
    U(math.hypot(vb, uu)), [U(vb + uu), U(uu - vb, 2), U(uu, 2)],
    r'對地面而言，球有水平分量 2.5 m s$^{-1}$（與少年相同）及垂直分量 8.0 m s$^{-1}$：$v=\sqrt{2.5^2+8.0^2}=%s$ m s$^{-1}$。@1、@2：把互相垂直的分量直接相加或相減；@3：漏了少年的水平速度。' % sf(math.hypot(vb, uu)),
    r'Relative to the ground the ball has a horizontal component 2.5 m s$^{-1}$ (same as the skateboarder) and a vertical component 8.0 m s$^{-1}$: $v=\sqrt{2.5^2+8.0^2}=%s$ m s$^{-1}$. @1, @2: perpendicular components added or subtracted directly; @3: the skateboarder’s horizontal velocity ignored.' % sf(math.hypot(vb, uu))))

# M2 中：由移動車輛向後射出（相對速率小於車速）
vl, vr = 15.0, 10.0
Q.append(mc(T, 2,
    r'一輛貨車以 15 m s$^{-1}$ 的恆定速度在水平路面上向東行駛。車尾的裝置在離地 1.8 m 的高度，以相對貨車 10 m s$^{-1}$ 的速率把一個球水平向西射出。忽略空氣阻力。站在路旁的觀察者看到球怎樣運動？',
    r'A lorry moves east at a constant velocity of 15 m s$^{-1}$ on a level road. A device at its rear fires a ball horizontally westwards at 10 m s$^{-1}$ relative to the lorry, from a height of 1.8 m above the ground. Neglect air resistance. How does an observer standing at the roadside see the ball move?',
    ('球沿拋物線向東落下', 'The ball falls along a parabola towards the east.'),
    [('球沿鉛垂直線落下', 'The ball falls vertically in a straight line.'),
     ('球沿拋物線向西落下', 'The ball falls along a parabola towards the west.'),
     ('球先向東作直線運動，然後才鉛垂落下', 'The ball first moves east in a straight line and then falls vertically.')],
    r'對地面而言，球離開時的水平速度 $=15-10=5.0$ m s$^{-1}$，向東；球同時受重力作用由靜止開始在垂直方向加速，所以路徑是向東的拋物線。@1：誤以為兩個速度互相抵消（只有相對速率等於車速時才會）；@2：只考慮了相對貨車的速度；@3：誤以為水平運動與垂直運動先後發生。',
    r'Relative to the ground the ball leaves with a horizontal velocity of $15-10=5.0$ m s$^{-1}$ eastwards, while gravity accelerates it vertically from rest, so its path is a parabola towards the east. @1: the two velocities wrongly taken to cancel (true only if the relative speed equals the lorry’s speed); @2: only the velocity relative to the lorry considered; @3: horizontal and vertical motions wrongly taken to happen one after the other.'))

# M3 中：牆處高度
u, th, xw = 19.0, 42, 20.0
ux, uy = u * cosd(th), u * sind(th)
t = xw / ux
yw = uy * t - 0.5 * g * t * t
t2 = xw / uy
ysw = ux * t2 - 0.5 * g * t2 * t2
Q.append(mc(T, 2,
    r'一個足球從水平地面以 19 m s$^{-1}$ 的速率被踢出，方向在水平之上 42$^\circ$，射向 20 m 外的一幅高牆，如圖所示。足球擊中牆的位置在地面之上多高？' + GZ,
    r'A football is kicked from level ground at 19 m s$^{-1}$ at 42$^\circ$ above the horizontal towards a high wall 20 m away, as shown. At what height above the ground does the ball hit the wall? ' + GE,
    U(yw, 3, 'm'), [U(uy * t, 3, 'm'), U(0.5 * g * t * t, 3, 'm'), U(ysw, 3, 'm')],
    r'$t=\dfrac{20}{19\cos42^\circ}=%s$ s；$y=(19\sin42^\circ)t-\frac12(9.81)t^2=%s$ m。@1：漏了重力的影響；@2：只計了 $\frac12gt^2$；@3：把 $\sin$ 和 $\cos$ 調轉了。' % (sf(t), sf(yw)),
    r'$t=\dfrac{20}{19\cos42^\circ}=%s$ s; $y=(19\sin42^\circ)t-\frac12(9.81)t^2=%s$ m. @1: effect of gravity omitted; @2: only $\frac12gt^2$ calculated; @3: $\sin$ and $\cos$ interchanged.' % (sf(t), sf(yw)),
    **figs(scene, u, th, x_stop=xw, vlab='19 ' + MS, alab=r'42$^\circ$', obst=[(xw + 0.25, 11.0, 'wall', None, '20 m')], xr=xw + 0.5, s=0.33)))

# M4 難：最小速率越過橫樑
x, h, th = 25.0, 2.44, 35
umin = math.sqrt(g * x * x / (2 * cosd(th) ** 2 * (x * tand(th) - h)))
u_range = math.sqrt(g * x / sind(2 * th))
u_sw = math.sqrt(g * x * x / (2 * sind(th) ** 2 * (x / tand(th) - h)))
u_no2 = math.sqrt(g * x * x / (cosd(th) ** 2 * (x * tand(th) - h)))
Q.append(mc(T, 3,
    r'在一場足球比賽中，一名球員在距離球門線 25 m 處把足球從地面踢出，方向在水平之上 35$^\circ$。球門橫樑高 2.44 m。若足球要剛好在橫樑上方越過，足球被踢出時的最小速率是多少？' + GZ,
    r'In a football match, a player kicks the ball from the ground 25 m from the goal line at 35$^\circ$ above the horizontal. The crossbar of the goal is 2.44 m high. What is the minimum speed with which the ball must be kicked so that it just passes over the crossbar? ' + GE,
    U(umin), [U(u_range), U(u_sw), U(u_no2)],
    r'$t=\dfrac{25}{u\cos35^\circ}$，要求 $y=(u\sin35^\circ)t-\frac12gt^2=2.44$ m，即 $25\tan35^\circ-\dfrac{9.81(25)^2}{2u^2\cos^235^\circ}=2.44$，得 $u=%s$ m s$^{-1}$。@1：誤以為足球在 25 m 處回到地面（忽略橫樑高度）；@2：把 $\sin$ 和 $\cos$ 調轉；@3：漏了 $\frac12gt^2$ 中的 $\frac12$。' % sf(umin),
    r'$t=\dfrac{25}{u\cos35^\circ}$ and we need $y=(u\sin35^\circ)t-\frac12gt^2=2.44$ m, i.e. $25\tan35^\circ-\dfrac{9.81(25)^2}{2u^2\cos^235^\circ}=2.44$, giving $u=%s$ m s$^{-1}$. @1: ball wrongly assumed to return to the ground at 25 m (crossbar height ignored); @2: $\sin$ and $\cos$ interchanged; @3: the $\frac12$ in $\frac12gt^2$ omitted.' % sf(umin)))

# M5 難：投籃
y0, u, th, yh = 2.0, 9.0, 50, 3.05
ux, uy = u * cosd(th), u * sind(th)
t1, t2 = quad(0.5 * g, -uy, yh - y0)
xh = ux * t2
xs = ux * t1
xback = ux * 2 * uy / g
s1, s2 = quad(0.5 * g, -ux, yh - y0)
xsw = uy * s2
Q.append(mc(T, 3,
    r'一名籃球員在離地 2.0 m 的高度把籃球投出，籃球離手時的速度為 9.0 m s$^{-1}$，方向在水平之上 50$^\circ$。籃球在下降途中剛好穿過籃框中心，籃框中心離地 3.05 m。投球點與籃框中心之間的水平距離是多少？' + GZ,
    r'A basketball player releases the ball 2.0 m above the floor with a velocity of 9.0 m s$^{-1}$ at 50$^\circ$ above the horizontal. On its way down, the ball passes through the centre of the ring, which is 3.05 m above the floor. What is the horizontal distance between the point of release and the centre of the ring? ' + GE,
    U(xh, 3, 'm'), [U(xs, 3, 'm'), U(xback, 3, 'm'), U(xsw, 3, 'm')],
    r'取向上為正：$1.05=(9.0\sin50^\circ)t-\frac12(9.81)t^2$，兩根為 $t=%s$ s 及 %s s。下降途中取較大的根：$x=(9.0\cos50^\circ)(%s)=%s$ m。@1：取了較小的根（上升途中）；@2：這是回到投球高度時的水平距離；@3：把 $\sin$ 和 $\cos$ 調轉。' % (sf(t1), sf(t2), sf(t2), sf(xh)),
    r'Taking upward as positive: $1.05=(9.0\sin50^\circ)t-\frac12(9.81)t^2$, with roots $t=%s$ s and %s s. On the way down take the larger root: $x=(9.0\cos50^\circ)(%s)=%s$ m. @1: the smaller root (on the way up) taken; @2: this is the horizontal distance when the ball returns to the release height; @3: $\sin$ and $\cos$ interchanged.' % (sf(t1), sf(t2), sf(t2), sf(xh))))

# M6 易：高台上斜拋，到最高點時間
u, th = 10.0, 30
Q.append(mc(T, 1,
    r'一名學生站在高 15 m 的塔頂，把一塊石以 10 m s$^{-1}$ 的速率擲出，方向在水平之上 30$^\circ$。石擲出後多久到達最高點？' + GZ,
    r'A student standing on top of a tower 15 m high throws a stone at 10 m s$^{-1}$ at 30$^\circ$ above the horizontal. How long after it is thrown does the stone reach its highest point? ' + GE,
    sf(u * sind(th) / g) + ' s', [sf(2 * u * sind(th) / g) + ' s', sf(u * cosd(th) / g) + ' s', sf(math.sqrt(2 * 15 / g)) + ' s'],
    r'最高點 $v_y=0$：$t=\dfrac{10\sin30^\circ}{9.81}=%s$ s。@1：這是回到擲出高度的時間；@2：用了 $\cos$；@3：這是由 15 m 高由靜止落下所需的時間，與此無關。' % sf(u * sind(th) / g),
    r'At the top $v_y=0$: $t=\dfrac{10\sin30^\circ}{9.81}=%s$ s. @1: this is the time to return to the launch level; @2: $\cos$ used; @3: this is the time to fall 15 m from rest, which is irrelevant.' % sf(u * sind(th) / g)))

# M7 中：高台上斜拋，總飛行時間
u, th, h = 12.0, 25, 18.0
uy = u * sind(th)
ta, tb = quad(0.5 * g, -uy, -h)
t_noy = math.sqrt(2 * h / g)
tw1 = quad(0.5 * g, uy, -h)[1]
Q.append(mc(T, 2,
    r'一個球從高 18 m 的大廈天台邊緣以 12 m s$^{-1}$ 的速率擲出，方向在水平之上 25$^\circ$，最後落在地面。球在空中的時間是多少？' + GZ,
    r'A ball is thrown from the edge of a roof 18 m high at 12 m s$^{-1}$ at 25$^\circ$ above the horizontal and finally lands on the ground. How long is the ball in the air? ' + GE,
    sf(tb) + ' s', [sf(t_noy) + ' s', sf(tw1) + ' s', sf(t_noy + uy / g) + ' s'],
    r'取向上為正：$-18=(12\sin25^\circ)t-\frac12(9.81)t^2$，解得 $t=%s$ s（捨去負根）。@1：漏了初速的垂直分量；@2：把初速的垂直分量當作向下；@3：把上升時間加上由 18 m 落下的時間，但球是由最高點（高於 18 m）落下的。' % sf(tb),
    r'Taking upward as positive: $-18=(12\sin25^\circ)t-\frac12(9.81)t^2$, giving $t=%s$ s (negative root rejected). @1: vertical component of initial velocity ignored; @2: vertical component taken as downward; @3: rise time added to the time to fall 18 m, but the ball actually falls from its highest point, above 18 m.' % sf(tb)))

# M8 中：判斷
Q.append(mc(T, 2,
    r'一個球以相同的速率 $u$ 先後以水平之上 30$^\circ$ 和 60$^\circ$ 射出。忽略空氣阻力。以下哪些陳述是正確的？\\(1) 若球從水平地面射出並落回同一地面，兩次的射程相同。\\(2) 若球從崖頂射出並落在崖下的地面，兩次的水平射程相同。\\(3) 若球從崖頂射出並落在崖下的地面，兩次落地時的速率相同。',
    r'A ball is projected twice with the same speed $u$, once at 30$^\circ$ and once at 60$^\circ$ above the horizontal. Neglect air resistance. Which of the following statements is/are correct?\\(1) If the ball is projected from level ground and lands on the same ground, the ranges are the same.\\(2) If the ball is projected from the top of a cliff and lands on the ground below, the horizontal ranges are the same.\\(3) If the ball is projected from the top of a cliff and lands on the ground below, the landing speeds are the same.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 對：在同一水平，射程 $\propto\sin2\theta$，$\sin60^\circ=\sin120^\circ$。(2) 錯：由崖頂射出時，60$^\circ$ 的球在空中時間較長但水平分量小得多，兩者射程不同（互補角的關係只適用於起點和終點同高）。(3) 對：由能量守恆，$v=\sqrt{u^2+2gh}$，與方向無關。',
    r'(1) Correct: on level ground the range $\propto\sin2\theta$ and $\sin60^\circ=\sin120^\circ$. (2) Wrong: from a cliff, the 60$^\circ$ ball stays longer in the air but has a much smaller horizontal component, so the ranges differ (the complementary-angle result only holds when start and end are at the same level). (3) Correct: by conservation of energy $v=\sqrt{u^2+2gh}$, independent of the direction.'))

# M9 中：氣球放下沙包
vh, vv, h = 5.0, 2.5, 30.0
tl = quad(0.5 * g, -vv, -h)[1]
t0 = math.sqrt(2 * h / g)
Q.append(mc(T, 2,
    r'一個熱氣球以 5.0 m s$^{-1}$ 的水平速度隨風飄移，同時以 2.5 m s$^{-1}$ 上升。當氣球在地面之上 30 m 時，放下一個沙包。沙包落地時，與放下點的水平距離是多少？' + GZ,
    r'A hot-air balloon drifts with the wind at a horizontal velocity of 5.0 m s$^{-1}$ while rising at 2.5 m s$^{-1}$. When the balloon is 30 m above the ground, a sandbag is released. On landing, what is the horizontal distance of the sandbag from the point of release? ' + GE,
    U(vh * tl, 3, 'm'), [U(vh * t0, 3, 'm'), U(math.hypot(vh, vv) * tl, 3, 'm'), U(vh * quad(0.5 * g, vv, -h)[1], 3, 'm')],
    r'沙包放下時的速度與氣球相同：水平 5.0 m s$^{-1}$，垂直 2.5 m s$^{-1}$ 向上。$-30=2.5t-\frac12(9.81)t^2$，$t=%s$ s；水平距離 $=5.0\times%s=%s$ m。@1：誤以為沙包由靜止落下（漏了 2.5 m s$^{-1}$ 向上）；@2：用了合速率 %s m s$^{-1}$；@3：把 2.5 m s$^{-1}$ 當作向下。' % (sf(tl), sf(tl), sf(vh * tl), sf(math.hypot(vh, vv))),
    r'At release the sandbag has the same velocity as the balloon: 5.0 m s$^{-1}$ horizontally and 2.5 m s$^{-1}$ upward. $-30=2.5t-\frac12(9.81)t^2$, $t=%s$ s; horizontal distance $=5.0\times%s=%s$ m. @1: sandbag wrongly taken to fall from rest (upward 2.5 m s$^{-1}$ ignored); @2: resultant speed %s m s$^{-1}$ used; @3: 2.5 m s$^{-1}$ taken as downward.' % (sf(tl), sf(tl), sf(vh * tl), sf(math.hypot(vh, vv)))))

# M10 中：越過圍欄的最小速率
h0, hf, xf = 2.5, 1.0, 4.0
tf = math.sqrt(2 * (h0 - hf) / g)
umin = xf / tf
Q.append(mc(T, 2,
    r'一名學生從離地 2.5 m 的窗口把一個球水平拋出，要越過 4.0 m 外一道高 1.0 m 的圍欄，如圖所示。球被拋出時的最小速率是多少？' + GZ,
    r'A student throws a ball horizontally from a window 2.5 m above the ground so that it clears a fence 1.0 m high and 4.0 m away, as shown. What is the minimum speed with which the ball must be thrown? ' + GE,
    U(umin), [U(xf / math.sqrt(2 * h0 / g)), U(xf / math.sqrt(2 * hf / g)), U(xf / math.sqrt((h0 - hf) / g))],
    r'球到達圍欄時最多可下降 $2.5-1.0=1.5$ m：$1.5=\frac12(9.81)t^2$，$t=%s$ s；$u=\dfrac{4.0}{%s}=%s$ m s$^{-1}$。@1：用了 2.5 m（球落地）；@2：用了圍欄高度 1.0 m 作下降距離；@3：漏了 $\frac12$。' % (sf(tf), sf(tf), sf(umin)),
    r'The ball may drop at most $2.5-1.0=1.5$ m when it reaches the fence: $1.5=\frac12(9.81)t^2$, $t=%s$ s; $u=\dfrac{4.0}{%s}=%s$ m s$^{-1}$. @1: 2.5 m used (ball reaching the ground); @2: the fence height 1.0 m used as the drop; @3: $\frac12$ omitted.' % (sf(tf), sf(tf), sf(umin)),
    **figs(scene, umin, 0, h0=h0, vlab='$u$', hlab='2.5 m', obst=[(xf, hf, 'fence', '1.0 m', '4.0 m')], s=0.95, xr=6.0)))

# M11 易
u, th, t = 8.0, 30, 3.0
Q.append(mc(T, 1,
    r'一個球從大廈天台以 8.0 m s$^{-1}$ 的速率擲出，方向在水平之上 30$^\circ$，3.0 s 後落在地面。落地點與擲出點之間的水平距離是多少？忽略空氣阻力。',
    r'A ball is thrown from the roof of a building at 8.0 m s$^{-1}$ at 30$^\circ$ above the horizontal and lands on the ground 3.0 s later. What is the horizontal distance between the landing point and the point of projection? Neglect air resistance.',
    U(u * cosd(th) * t, 3, 'm'), [U(u * t, 3, 'm'), U(u * sind(th) * t, 3, 'm'), U(u * cosd(th) * t / 2, 3, 'm')],
    r'水平方向勻速：$x=(8.0\cos30^\circ)(3.0)=%s$ m。@1：用了整個速率；@2：用了垂直分量；@3：誤把時間減半。' % sf(u * cosd(th) * t),
    r'Uniform horizontal motion: $x=(8.0\cos30^\circ)(3.0)=%s$ m. @1: whole speed used; @2: vertical component used; @3: time wrongly halved.' % sf(u * cosd(th) * t)))

# M12 難：加速中的小車
a, vc, uu = 1.5, 2.0, 6.0
tf = 2 * uu / g
Q.append(mc(T, 3,
    r'一部小車在水平路軌上向右以 1.5 m s$^{-2}$ 的加速度作勻加速運動。當小車的速率為 2.0 m s$^{-1}$ 時，車上的發射器把一個小球相對小車以 6.0 m s$^{-1}$ 鉛垂向上射出。小球回到發射高度時，在發射器的哪一方、相距多遠？' + GZ,
    r'A trolley accelerates uniformly to the right at 1.5 m s$^{-2}$ along a horizontal track. When its speed is 2.0 m s$^{-1}$, a launcher on the trolley fires a small ball vertically upwards at 6.0 m s$^{-1}$ relative to the trolley. When the ball returns to the launching level, on which side of the launcher is it and how far away? ' + GE,
    ('發射器的左方（後方）%s m' % sf(0.5 * a * tf * tf), '%s m to the left of (behind) the launcher' % sf(0.5 * a * tf * tf)),
    [('剛好回到發射器', 'exactly back at the launcher'),
     ('發射器的左方（後方）%s m' % sf(vc * tf + 0.5 * a * tf * tf), '%s m to the left of (behind) the launcher' % sf(vc * tf + 0.5 * a * tf * tf)),
     ('發射器的右方（前方）%s m' % sf(0.5 * a * tf * tf), '%s m to the right of (in front of) the launcher' % sf(0.5 * a * tf * tf))],
    r'飛行時間 $t=\dfrac{2(6.0)}{9.81}=%s$ s。小球水平速度保持 2.0 m s$^{-1}$，小車則加速，多走了 $\frac12at^2=\frac12(1.5)(%s)^2=%s$ m，所以小球落在發射器後方 %s m。@1：只適用於小車勻速；@2：誤以為小球離開小車後水平速度為零，於是把小車走過的整段距離 $2.0t+\frac12at^2$ 當作答案；@3：方向弄錯。' % (sf(tf), sf(tf), sf(0.5 * a * tf * tf), sf(0.5 * a * tf * tf)),
    r'Time of flight $t=\dfrac{2(6.0)}{9.81}=%s$ s. The ball keeps a horizontal velocity of 2.0 m s$^{-1}$ while the trolley accelerates and travels an extra $\frac12at^2=\frac12(1.5)(%s)^2=%s$ m, so the ball lands %s m behind the launcher. @1: true only for a trolley at constant velocity; @2: the ball’s horizontal velocity wrongly taken as zero after launch, so the whole distance $2.0t+\frac12at^2$ moved by the trolley is used; @3: wrong side.' % (sf(tf), sf(tf), sf(0.5 * a * tf * tf), sf(0.5 * a * tf * tf))))

# M13 中：越過網
h0, u, xn, hn = 2.0, 30.0, 11.9, 0.91
t = xn / u
yb = h0 - 0.5 * g * t * t
clr = yb - hn
Q.append(mc(T, 2,
    r'一部網球發球機在離地 2.0 m 的高度把網球以 30 m s$^{-1}$ 的速率水平射出，射向 11.9 m 外的球網，網高 0.91 m。網球經過網的正上方時，比網頂高出多少？' + GZ,
    r'A tennis ball machine fires a ball horizontally at 30 m s$^{-1}$ from a height of 2.0 m above the ground towards a net 11.9 m away. The net is 0.91 m high. As the ball passes directly above the net, how far above the top of the net is it? ' + GE,
    U(clr, 3, 'm'), [U(yb, 3, 'm'), U(h0 - hn, 3, 'm'), ('網球不能越過網', 'The ball cannot clear the net.')],
    r'$t=\dfrac{11.9}{30}=%s$ s，下降 $\frac12(9.81)t^2=%s$ m。此時高度 $=2.0-%s=%s$ m，比網頂高 $%s-0.91=%s$ m。@1：這是網球離地的高度；@2：漏了下降的距離；@3：漏了 $\frac12$，誤得下降 %s m。' % (sf(t), sf(0.5 * g * t * t), sf(0.5 * g * t * t), sf(yb), sf(yb), sf(clr), sf(g * t * t)),
    r'$t=\dfrac{11.9}{30}=%s$ s, drop $=\frac12(9.81)t^2=%s$ m. Height $=2.0-%s=%s$ m, which is $%s-0.91=%s$ m above the net. @1: this is the height above the ground; @2: the drop omitted; @3: $\frac12$ omitted, giving a drop of %s m.' % (sf(t), sf(0.5 * g * t * t), sf(0.5 * g * t * t), sf(yb), sf(yb), sf(clr), sf(g * t * t))))
assert h0 - g * t * t < hn

# M14 難：在最高點水平擊中牆
xw, hw = 6.0, 4.0
uy = math.sqrt(2 * g * hw)
tt = uy / g
ux = xw / tt
u0 = math.hypot(ux, uy)
Q.append(mc(T, 3,
    r'一個球從地面斜向上射出，剛好在其最高點以水平方向擊中一幅垂直的牆。擊中點在射出點之上 4.0 m，牆與射出點的水平距離為 6.0 m。球射出時的速率是多少？' + GZ,
    r'A ball is projected obliquely upwards from the ground and hits a vertical wall horizontally at the highest point of its path. The point of impact is 4.0 m above the point of projection and the wall is 6.0 m horizontally from it. What is the speed of projection? ' + GE,
    U(u0), [U(uy), U(ux), U(math.hypot(xw / (2 * tt), uy))],
    r'在最高點 $v_y=0$：$u_y=\sqrt{2(9.81)(4.0)}=%s$ m s$^{-1}$，$t=\dfrac{u_y}{g}=%s$ s，$u_x=\dfrac{6.0}{%s}=%s$ m s$^{-1}$。$u=\sqrt{u_x^2+u_y^2}=%s$ m s$^{-1}$。@1：只計垂直分量；@2：只計水平分量；@3：誤以為 6.0 m 是整個射程，用了 $2t$。' % (sf(uy), sf(tt), sf(tt), sf(ux), sf(u0)),
    r'At the top $v_y=0$: $u_y=\sqrt{2(9.81)(4.0)}=%s$ m s$^{-1}$, $t=\dfrac{u_y}{g}=%s$ s, $u_x=\dfrac{6.0}{%s}=%s$ m s$^{-1}$. $u=\sqrt{u_x^2+u_y^2}=%s$ m s$^{-1}$. @1: vertical component only; @2: horizontal component only; @3: 6.0 m wrongly taken as the whole range, using $2t$.' % (sf(uy), sf(tt), sf(tt), sf(ux), sf(u0))))

# M15 中：落地動能
m, u, th, h = 0.50, 6.0, 45, 8.0
KE = 0.5 * m * u * u + m * g * h
Q.append(mc(T, 2,
    r'一個質量為 0.50 kg 的球從高 8.0 m 的平台以 6.0 m s$^{-1}$ 的速率擲出，方向在水平之上 45$^\circ$，最後落在平台下的地面。球落地前一刻的動能是多少？' + GZ,
    r'A ball of mass 0.50 kg is thrown from a platform 8.0 m high at 6.0 m s$^{-1}$ at 45$^\circ$ above the horizontal, and finally lands on the ground below. What is the kinetic energy of the ball just before it lands? ' + GE,
    U(KE, 3, 'J'), [U(m * g * h, 3, 'J'), U(0.5 * m * u * u + 0, 2, 'J'), U(0.5 * m * (u * cosd(th)) ** 2 + m * g * h, 3, 'J')],
    r'能量守恆：$E_k=\frac12(0.50)(6.0)^2+(0.50)(9.81)(8.0)=9.0+%s=%s$ J。@1：漏了初動能；@2：漏了位能的減少；@3：只用了初速的水平分量計初動能。' % (sf(m * g * h), sf(KE)),
    r'Conservation of energy: $E_k=\frac12(0.50)(6.0)^2+(0.50)(9.81)(8.0)=9.0+%s=%s$ J. @1: initial KE omitted; @2: loss in PE omitted; @3: only the horizontal component used for the initial KE.' % (sf(m * g * h), sf(KE))))

# M16 易：越過牆的第一步
Q.append(mc(T, 1,
    r'一個球從地面以速率 $u$ 射出，方向在水平之上 $\theta$，射向水平距離為 $d$ 的一幅矮牆。要判斷球能否越過牆，第一步最適合做以下哪一項？忽略空氣阻力。',
    r'A ball is projected from the ground with speed $u$ at an angle $\theta$ above the horizontal towards a low wall at a horizontal distance $d$. To decide whether the ball can clear the wall, which of the following is the most suitable first step? Neglect air resistance.',
    (r'用 $t=\dfrac{d}{u\cos\theta}$ 求球到達牆所需的時間', r'Find the time for the ball to reach the wall using $t=\dfrac{d}{u\cos\theta}$'),
    [(r'用 $t=\dfrac{d}{u}$ 求球到達牆所需的時間', r'Find the time for the ball to reach the wall using $t=\dfrac{d}{u}$'),
     (r'用 $t=\dfrac{d}{u\sin\theta}$ 求球到達牆所需的時間', r'Find the time for the ball to reach the wall using $t=\dfrac{d}{u\sin\theta}$'),
     (r'用牆高及 $h=\frac12gt^2$ 求球到達牆所需的時間', r'Find the time for the ball to reach the wall using the wall height and $h=\frac12gt^2$')],
    r'水平方向勻速，速度為 $u\cos\theta$，所以 $t=\dfrac{d}{u\cos\theta}$；再用 $y=(u\sin\theta)t-\frac12gt^2$ 求該時刻的高度，與牆高比較。@1：用了整個速率；@2：用了垂直分量；@3：球不是由靜止落下，不能用 $h=\frac12gt^2$。',
    r'The horizontal motion is uniform with velocity $u\cos\theta$, so $t=\dfrac{d}{u\cos\theta}$; then use $y=(u\sin\theta)t-\frac12gt^2$ to find the height at that time and compare with the wall. @1: whole speed used; @2: vertical component used; @3: the ball does not fall from rest, so $h=\frac12gt^2$ does not apply.'))

# M17 難：向下斜射
h, u, th = 20.0, 40.0, -10
ux, uy = u * cosd(th), u * sind(th)
tl = quad(0.5 * g, -uy, -h)[1]
x_ok = ux * tl
x_noy = ux * math.sqrt(2 * h / g)
x_sign = ux * quad(0.5 * g, uy, -h)[1]
Q.append(mc(T, 3,
    r'一名弓箭手站在高 20 m 的城牆上，把一枝箭以 40 m s$^{-1}$ 的速率射出，方向在水平之下 10$^\circ$。箭射中地面上的目標。目標與城牆底部之間的水平距離是多少？（視箭為質點）' + GZ,
    r'An archer standing on a castle wall 20 m high shoots an arrow at 40 m s$^{-1}$ at 10$^\circ$ below the horizontal. The arrow hits a target on the ground. What is the horizontal distance between the target and the foot of the wall? (Treat the arrow as a particle.) ' + GE,
    U(x_ok, 3, 'm'), [U(x_noy, 3, 'm'), U(x_sign, 3, 'm'), U(u * tl, 3, 'm')],
    r'取向下為正：$20=(40\sin10^\circ)t+\frac12(9.81)t^2$，$t=%s$ s；$x=(40\cos10^\circ)(%s)=%s$ m。@1：漏了初速的垂直分量（誤以為水平射出）；@2：把垂直分量當作向上；@3：用了整個速率 40 m s$^{-1}$ 計水平距離。' % (sf(tl), sf(tl), sf(x_ok)),
    r'Taking downward as positive: $20=(40\sin10^\circ)t+\frac12(9.81)t^2$, $t=%s$ s; $x=(40\cos10^\circ)(%s)=%s$ m. @1: vertical component of initial velocity ignored (treated as horizontal); @2: vertical component taken as upward; @3: whole speed 40 m s$^{-1}$ used for the horizontal distance.' % (sf(tl), sf(tl), sf(x_ok))))

# =====================================================================
# mixed — S (7)
# =====================================================================
u, th, h = 9.0, 20, 30.0
uy = u * sind(th)
Hm = h + uy * uy / (2 * g)
Q.append(s(T, 1, 2, 3,
    r'一塊石從高 30 m 的崖頂以 9.0 m s$^{-1}$ 的速率擲出，方向在水平之上 20$^\circ$。求石所達的最大高度（由崖下海面量起）。' + GZ,
    r'A stone is thrown from the top of a cliff 30 m high at 9.0 m s$^{-1}$ at 20$^\circ$ above the horizontal. Find the maximum height reached by the stone, measured from the sea below the cliff. ' + GE,
    r'上升高度 $=\dfrac{(9.0\sin20^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\最大高度 $=30+%s=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(uy * uy / (2 * g)), sf(Hm)),
    r'Rise $=\dfrac{(9.0\sin20^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\Maximum height $=30+%s=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(uy * uy / (2 * g)), sf(Hm))))

h0, u, hf, xf = 1.6, 9.0, 0.90, 3.5
t = xf / u
yb = h0 - 0.5 * g * t * t
assert yb < hf
Q.append(s(T, 2, 3, 4,
    r'一名學生在離地 1.6 m 的高度把一個球以 9.0 m s$^{-1}$ 的速率水平拋出，球射向 3.5 m 外一道高 0.90 m 的圍欄。判斷球能否越過圍欄。' + GZ,
    r'A student throws a ball horizontally at 9.0 m s$^{-1}$ from a height of 1.6 m above the ground towards a fence 0.90 m high and 3.5 m away. Determine whether the ball can clear the fence. ' + GE,
    r'$t=\dfrac{3.5}{9.0}=%s$ s \quad 1M\\下降 $=\frac12(9.81)(%s)^2=%s$ m，球的高度 $=1.6-%s=%s$ m \quad 1A\\$%s$ m $<0.90$ m，球不能越過圍欄。 \quad 1A' % (sf(t), sf(t), sf(0.5 * g * t * t), sf(0.5 * g * t * t), sf(yb), sf(yb)),
    r'$t=\dfrac{3.5}{9.0}=%s$ s \quad 1M\\Drop $=\frac12(9.81)(%s)^2=%s$ m, height of ball $=1.6-%s=%s$ m \quad 1A\\$%s$ m $<0.90$ m, so the ball cannot clear the fence. \quad 1A' % (sf(t), sf(t), sf(0.5 * g * t * t), sf(0.5 * g * t * t), sf(yb), sf(yb))))

vc, ur, h = 3.0, 4.0, 1.25
t = math.sqrt(2 * h / g)
Q.append(s(T, 2, 2, 3,
    r'一部手推車以 3.0 m s$^{-1}$ 的恆定速度在水平地面上向前行駛。坐在車上的小童在離地 1.25 m 的高度，把一個球相對手推車以 4.0 m s$^{-1}$ 水平向前拋出。求球落地點與拋出點正下方之間的距離。' + GZ,
    r'A cart moves forward at a constant velocity of 3.0 m s$^{-1}$ on level ground. A child on the cart throws a ball horizontally forward at 4.0 m s$^{-1}$ relative to the cart, from a height of 1.25 m above the ground. Find the distance between the landing point and the point directly below the point of release. ' + GE,
    r'對地水平速度 $=3.0+4.0=7.0$ m s$^{-1}$；$t=\sqrt{\dfrac{2(1.25)}{9.81}}=%s$ s \quad 1M\\距離 $=7.0\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(7.0 * t)),
    r'Horizontal velocity relative to the ground $=3.0+4.0=7.0$ m s$^{-1}$; $t=\sqrt{\dfrac{2(1.25)}{9.81}}=%s$ s \quad 1M\\Distance $=7.0\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(7.0 * t))))

u, th, xb, hb = 4.5, 25, 2.0, 0.60
ux, uy = u * cosd(th), u * sind(th)
t = xb / ux
yx = uy * t - 0.5 * g * t * t
above = yx + hb
assert yx < 0 and above > 0
Q.append(s(T, 3, 3, 4,
    r'一隻松鼠從樹枝以 4.5 m s$^{-1}$ 的速率躍出，方向在水平之上 25$^\circ$。另一條水平樹枝的末端與起跳點的水平距離為 2.0 m，並比起跳點低 0.60 m，樹枝由末端向遠方伸展。視松鼠為質點，判斷松鼠會否落在該樹枝上。' + GZ,
    r'A squirrel leaps from a branch at 4.5 m s$^{-1}$ at 25$^\circ$ above the horizontal. The tip of another horizontal branch is 2.0 m horizontally from the take-off point and 0.60 m lower than it; this branch extends away from its tip. Treating the squirrel as a particle, determine whether it will land on that branch. ' + GE,
    r'$t=\dfrac{2.0}{4.5\cos25^\circ}=%s$ s \quad 1M\\$y=(4.5\sin25^\circ)t-\frac12(9.81)t^2=%s$ m（即低於起跳點 %s m） \quad 1A\\在樹枝末端上方 $0.60-%s=%s$ m，松鼠會越過末端，落在樹枝上。 \quad 1A' % (sf(t), sf(yx), sf(-yx), sf(-yx), sf(above, 2)),
    r'$t=\dfrac{2.0}{4.5\cos25^\circ}=%s$ s \quad 1M\\$y=(4.5\sin25^\circ)t-\frac12(9.81)t^2=%s$ m (i.e. %s m below the take-off point) \quad 1A\\It is $0.60-%s=%s$ m above the tip, so it passes over the tip and lands on the branch. \quad 1A' % (sf(t), sf(yx), sf(-yx), sf(-yx), sf(above, 2))))

m, u, h = 0.15, 15.0, 20.0
KE = 0.5 * m * u * u + m * g * h
Q.append(s(T, 1, 2, 3,
    r'一個質量為 0.15 kg 的球從高 20 m 的天台以 15 m s$^{-1}$ 的速率擲出，最後落在地面。求球落地前一刻的動能。' + GZ,
    r'A ball of mass 0.15 kg is thrown at 15 m s$^{-1}$ from a roof 20 m high and finally lands on the ground. Find the kinetic energy of the ball just before it lands. ' + GE,
    r'$E_k=\frac12(0.15)(15)^2+(0.15)(9.81)(20)$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE),
    r'$E_k=\frac12(0.15)(15)^2+(0.15)(9.81)(20)$ \quad 1M\\$=%s$ J \quad 1A' % sf(KE)))

y0, u, th = 2.2, 8.5, 55
uy = u * sind(th)
Hm = y0 + uy * uy / (2 * g)
Q.append(s(T, 1, 2, 3,
    r'一名籃球員在離地 2.2 m 的高度把籃球投出，籃球離手時的速度為 8.5 m s$^{-1}$，方向在水平之上 55$^\circ$。求籃球所達的最大高度（由地面量起）。' + GZ,
    r'A basketball player releases the ball 2.2 m above the floor at 8.5 m s$^{-1}$ at 55$^\circ$ above the horizontal. Find the maximum height reached by the ball above the floor. ' + GE,
    r'上升高度 $=\dfrac{(8.5\sin55^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\最大高度 $=2.2+%s=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(uy * uy / (2 * g)), sf(Hm)),
    r'Rise $=\dfrac{(8.5\sin55^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\Maximum height $=2.2+%s=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(uy * uy / (2 * g)), sf(Hm))))

h, u, th = 10.0, 12.0, 30
ux, uyd = u * cosd(th), u * sind(th)
tl = quad(0.5 * g, uyd, -h)[1]
Q.append(s(T, 2, 3, 4,
    r'一個球從高 10 m 的平台以 12 m s$^{-1}$ 的速率擲出，方向在水平之下 30$^\circ$。求球落地所需的時間，以及落地點與平台邊緣正下方之間的水平距離。' + GZ,
    r'A ball is thrown from a platform 10 m high at 12 m s$^{-1}$ at 30$^\circ$ below the horizontal. Find the time it takes to reach the ground and the horizontal distance between the landing point and the point directly below the edge of the platform. ' + GE,
    r'取向下為正：$10=(12\sin30^\circ)t+\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$x=(12\cos30^\circ)(%s)=%s$ m \quad 1A' % (sf(tl), sf(tl), sf(ux * tl)),
    r'Taking downward as positive: $10=(12\sin30^\circ)t+\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$x=(12\cos30^\circ)(%s)=%s$ m \quad 1A' % (sf(tl), sf(tl), sf(ux * tl))))

# =====================================================================
# mixed — SQ (10)
# =====================================================================
# MQ1 中：罰球越過人牆及橫樑
u, th, xw, hw, xg, hg = 18.0, 30, 9.15, 2.0, 20.0, 2.44
ux, uy = u * cosd(th), u * sind(th)
tw = xw / ux
yw = uy * tw - 0.5 * g * tw * tw
tg = xg / ux
yg = uy * tg - 0.5 * g * tg * tg
assert yw > hw and yg > hg
Q.append(sq(T, 2,
    r'在一次自由球中，足球從地面以 18 m s$^{-1}$ 的速率被踢出，方向在水平之上 30$^\circ$。防守球員組成的人牆高 2.0 m，與踢球點相距 9.15 m；球門線與踢球點相距 20 m，球門橫樑高 2.44 m（圖 1）。' + GZ,
    r'In a free kick, a football is kicked from the ground at 18 m s$^{-1}$ at 30$^\circ$ above the horizontal. A wall of defenders 2.0 m high stands 9.15 m from the ball; the goal line is 20 m from the ball and the crossbar is 2.44 m high (Figure 1). ' + GE,
    [P(2, 3, r'求足球到達人牆所需的時間。', r'Find the time taken for the ball to reach the wall of defenders.',
       r'$u_x=18\cos30^\circ=%s$ m s$^{-1}$ \quad 1M\\$t=\dfrac{9.15}{%s}=%s$ s \quad 1A' % (sf(ux), sf(ux), sf(tw)),
       r'$u_x=18\cos30^\circ=%s$ m s$^{-1}$ \quad 1M\\$t=\dfrac{9.15}{%s}=%s$ s \quad 1A' % (sf(ux), sf(ux), sf(tw)), '1M+1A'),
     P(2, 3, r'足球能否越過人牆？以計算支持你的答案。', r'Can the ball clear the wall of defenders? Support your answer with a calculation.',
       r'$y=(18\sin30^\circ)(%s)-\frac12(9.81)(%s)^2=%s$ m \quad 1M\\$%s$ m $>2.0$ m，能越過人牆。 \quad 1A' % (sf(tw), sf(tw), sf(yw), sf(yw)),
       r'$y=(18\sin30^\circ)(%s)-\frac12(9.81)(%s)^2=%s$ m \quad 1M\\$%s$ m $>2.0$ m, so it clears the wall. \quad 1A' % (sf(tw), sf(tw), sf(yw), sf(yw)), '1M+1A'),
     P(2, 3, r'足球會否在橫樑下方進入球門？解釋你的答案。', r'Will the ball enter the goal below the crossbar? Explain your answer.',
       r'$t=\dfrac{20}{%s}=%s$ s，$y=%s$ m \quad 1M\\$%s$ m $>2.44$ m，足球在橫樑上方飛過，不會入球。 \quad 1A' % (sf(ux), sf(tg), sf(yg), sf(yg)),
       r'$t=\dfrac{20}{%s}=%s$ s, $y=%s$ m \quad 1M\\$%s$ m $>2.44$ m, so the ball passes over the crossbar and does not enter the goal. \quad 1A' % (sf(ux), sf(tg), sf(yg), sf(yg)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, th, x_stop=xg + 2.5, vlab='18 ' + MS, alab=r'30$^\circ$', s=0.34, xr=xg + 2.0, arad=0.95, apos=(1.32, 0.19),
           obst=[(xw, hw, 'wall', '2.0 m', None), (xg, hg, 'post', '2.44 m', None)],
           dims=[('h', 0, xw, -0.45 / 0.34, '9.15 m'), ('h', 0, xg, -1.15 / 0.34, '20 m')])))

# MQ2 難：投籃求初速
y0, th, xh, yh = 2.3, 48, 5.2, 3.05
dy = yh - y0
uu = math.sqrt(g * xh * xh / (2 * cosd(th) ** 2 * (xh * tand(th) - dy)))
th_ = xh / (uu * cosd(th))
vyh = uu * sind(th) - g * th_
assert vyh < 0
Q.append(sq(T, 3,
    r'一名籃球員在離地 2.3 m 的高度投籃，籃球離手時的方向在水平之上 48$^\circ$。籃框中心離地 3.05 m，與投球點的水平距離為 5.2 m（圖 1）。籃球剛好穿過籃框中心。設籃球離手時的速率為 $u$。' + GZ,
    r'A basketball player shoots from a height of 2.3 m above the floor, releasing the ball at 48$^\circ$ above the horizontal. The centre of the ring is 3.05 m above the floor and 5.2 m horizontally from the point of release (Figure 1). The ball passes exactly through the centre of the ring. Let $u$ be the speed of release. ' + GE,
    [P(1, 2, r'以 $u$ 表示籃球由離手至到達籃框中心所需的時間 $t$。', r'Express the time $t$ for the ball to travel from the point of release to the centre of the ring in terms of $u$.',
       r'$t=\dfrac{5.2}{u\cos48^\circ}$ \quad 1A', r'$t=\dfrac{5.2}{u\cos48^\circ}$ \quad 1A', '1A'),
     P(3, 4, r'寫出籃球垂直位移的方程，並由此求 $u$。', r'Write down an equation for the vertical displacement of the ball and hence find $u$.',
       r'$0.75=(u\sin48^\circ)t-\frac12(9.81)t^2$ \quad 1M\\代入 $t$：$0.75=5.2\tan48^\circ-\dfrac{9.81(5.2)^2}{2u^2\cos^248^\circ}$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % sf(uu),
       r'$0.75=(u\sin48^\circ)t-\frac12(9.81)t^2$ \quad 1M\\Substituting $t$: $0.75=5.2\tan48^\circ-\dfrac{9.81(5.2)^2}{2u^2\cos^248^\circ}$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % sf(uu), '1M+1M+1A'),
     P(1, 2, r'求 $t$。', r'Find $t$.', r'$t=\dfrac{5.2}{%s\cos48^\circ}=%s$ s \quad 1A' % (sf(uu), sf(th_)),
       r'$t=\dfrac{5.2}{%s\cos48^\circ}=%s$ s \quad 1A' % (sf(uu), sf(th_)), '1A'),
     P(2, 3, r'籃球到達籃框中心時是在上升還是下降？以計算支持你的答案。', r'Is the ball rising or falling when it reaches the centre of the ring? Support your answer with a calculation.',
       r'$v_y=%s\sin48^\circ-9.81(%s)=%s$ m s$^{-1}$ \quad 1M\\$v_y$ 為負（向下），籃球正在下降。 \quad 1A' % (sf(uu), sf(th_), sf(vyh)),
       r'$v_y=%s\sin48^\circ-9.81(%s)=%s$ m s$^{-1}$ \quad 1M\\$v_y$ is negative (downward), so the ball is falling. \quad 1A' % (sf(uu), sf(th_), sf(vyh)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, uu, th, h0=y0, x_stop=xh, vlab='$u$', alab=r'48$^\circ$', plat=False, s=0.85, xr=xh + 0.6,
           obst=[(xh, yh, 'hoop', '3.05 m', '5.2 m')], dims=[('v', -0.45, 0, y0, '2.3 m', 'left')])))

# MQ3 中：山上觀景台斜拋
h, u, th = 18.0, 14.0, 35
ux, uy = u * cosd(th), u * sind(th)
Hm = h + uy * uy / (2 * g)
tl = quad(0.5 * g, -uy, -h)[1]
vl = math.sqrt(u * u + 2 * g * h)
Q.append(sq(T, 2,
    r'在一個高 18 m 的山崖觀景台上，一名遊客把一塊小石以 14 m s$^{-1}$ 的速率擲出，方向在水平之上 35$^\circ$，小石最後落在崖下的平地（圖 1）。' + GZ,
    r'On a lookout at the top of a cliff 18 m high, a visitor throws a pebble at 14 m s$^{-1}$ at 35$^\circ$ above the horizontal. The pebble finally lands on the flat ground below (Figure 1). ' + GE,
    [P(2, 3, r'求小石所達的最大高度（由平地量起）。', r'Find the maximum height reached by the pebble above the flat ground.',
       r'上升高度 $=\dfrac{(14\sin35^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\最大高度 $=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(Hm)),
       r'Rise $=\dfrac{(14\sin35^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\Maximum height $=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(Hm)), '1M+1A'),
     P(2, 3, r'求小石在空中的時間。', r'Find the time for which the pebble is in the air.',
       r'$-18=(14\sin35^\circ)t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tl),
       r'$-18=(14\sin35^\circ)t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tl), '1M+1A'),
     P(1, 2, r'求小石落地點與崖邊之間的水平距離。', r'Find the horizontal distance between the landing point and the edge of the cliff.',
       r'$x=(14\cos35^\circ)(%s)=%s$ m \quad 1A' % (sf(tl), sf(ux * tl)), r'$x=(14\cos35^\circ)(%s)=%s$ m \quad 1A' % (sf(tl), sf(ux * tl)), '1A'),
     P(2, 3, r'利用能量守恆，求小石落地前一刻的速率。', r'Using conservation of energy, find the speed of the pebble just before it lands.',
       r'$v^2=14^2+2(9.81)(18)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vl), r'$v^2=14^2+2(9.81)(18)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vl), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, th, h0=h, vlab='14 ' + MS, alab=r'35$^\circ$', hlab='18 m', s=0.18, arrlen=1.4)))

# MQ4 中：船上向後拋
vb, ur, h = 2.0, 5.0, 3.0
vg = ur - vb
t = math.sqrt(2 * h / g)
Q.append(sq(T, 2,
    r'一艘船以 2.0 m s$^{-1}$ 的恆定速度在平靜的海面上向東航行。站在甲板上的學生在海面之上 3.0 m 的高度，把一個球相對船以 5.0 m s$^{-1}$ 水平向西（向船尾）拋出。' + GZ,
    r'A boat sails east at a constant velocity of 2.0 m s$^{-1}$ on calm sea. A student on the deck throws a ball horizontally westwards (towards the stern) at 5.0 m s$^{-1}$ relative to the boat, from a height of 3.0 m above the sea. ' + GE,
    [P(1, 2, r'求球離手時相對海面的速度。', r'Find the velocity of the ball relative to the sea as it leaves the hand.',
       r'$5.0-2.0=3.0$ m s$^{-1}$，向西 \quad 1A', r'$5.0-2.0=3.0$ m s$^{-1}$ westwards \quad 1A', '1A'),
     P(2, 3, r'求球落到海面所需的時間。', r'Find the time taken for the ball to reach the sea.',
       r'$3.0=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), r'$3.0=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
     P(1, 2, r'求球落到海面時，與拋出點正下方的海面位置之間的水平距離。', r'Find the horizontal distance between the point where the ball hits the sea and the point on the sea directly below the point of release.',
       r'$3.0\times%s=%s$ m \quad 1A' % (sf(t), sf(vg * t)), r'$3.0\times%s=%s$ m \quad 1A' % (sf(t), sf(vg * t)), '1A'),
     P(2, 3, r'球落到海面時，與學生之間的水平距離是多少？解釋為何答案與 (c) 不同。', r'When the ball hits the sea, what is the horizontal distance between it and the student? Explain why the answer differs from that in (c).',
       r'$5.0\times%s=%s$ m \quad 1A\\學生隨船向東移動，球相對學生的水平速度是 5.0 m s$^{-1}$，而相對海面只是 3.0 m s$^{-1}$。 \quad 1' % (sf(t), sf(ur * t)),
       r'$5.0\times%s=%s$ m \quad 1A\\The student moves east with the boat; the horizontal velocity of the ball is 5.0 m s$^{-1}$ relative to the student but only 3.0 m s$^{-1}$ relative to the sea. \quad 1' % (sf(t), sf(ur * t)), '1A+1')]))

# MQ5 難：滑板由斜坡滑下再由跳台飛出（能量 + 拋體）
H1, hl, th = 4.0, 0.80, 25
vlip = math.sqrt(2 * g * H1)
ux, uy = vlip * cosd(th), vlip * sind(th)
tl = quad(0.5 * g, -uy, -hl)[1]
xl = ux * tl


def skate(L):
    s_ = 0.55
    b = scene(L, vlip, th, h0=hl, s=s_, plat=False, vlab=None, alab=r'25$^\circ$', xmin=-4.2, arrlen=1.0)
    b = b.replace(END, '')
    yl = hl * s_
    yt = (hl + H1) * s_
    b += r'\fill[gray!15] (-4.2,0) -- (-4.2,%.3f) .. controls (-3.3,%.3f) and (-2.4,0.15) .. (-1.1,0.15) .. controls (-0.6,0.15) and (-0.25,%.3f) .. (0,%.3f) -- (0,0) -- cycle;' % (yt, yt - 1.6, yl - 0.2, yl)
    b += r'\draw[thick] (-4.2,%.3f) .. controls (-3.3,%.3f) and (-2.4,0.15) .. (-1.1,0.15) .. controls (-0.6,0.15) and (-0.25,%.3f) .. (0,%.3f) -- (0,0);' % (yt, yt - 1.6, yl - 0.2, yl)
    b += r'\fill (-4.1,%.3f) circle (2.2pt); \node[above right,inner sep=2pt] at (-4.1,%.3f) {A};' % (yt, yt)
    b += r'\node[above left,inner sep=3pt] at (0,%.3f) {B};' % yl
    b += r'\draw[gray,dashed] (-4.6,%.3f) -- (-1.0,%.3f);' % (yl, yl)
    b += dimv(-4.5, yl, yt, '4.0 m', 'left')
    b += dimv(0.3, 0, yl, '0.80 m', 'right')
    return b + END


Q.append(sq(T, 3,
    r'圖 1 中，一名滑板手在 A 點由靜止出發，沿光滑的坡道滑下，然後在跳台末端 B 點飛出，飛出時的方向在水平之上 25$^\circ$。A 點比 B 點高 4.0 m，B 點在地面之上 0.80 m。視滑板手為質點，並忽略摩擦。' + GZ,
    r'In Figure 1, a skateboarder starts from rest at A, slides down a smooth ramp and leaves the end B of the kicker at 25$^\circ$ above the horizontal. A is 4.0 m above B, and B is 0.80 m above the ground. Treat the skateboarder as a particle and neglect friction. ' + GE,
    [P(2, 3, r'利用能量守恆，求滑板手在 B 點的速率。', r'Using conservation of energy, find the speed of the skateboarder at B.',
       r'$mg(4.0)=\frac12mv^2$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vlip), r'$mg(4.0)=\frac12mv^2$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vlip), '1M+1A'),
     P(1, 2, r'求滑板手在 B 點時速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the velocity of the skateboarder at B.',
       r'$u_x=%s$ m s$^{-1}$，$u_y=%s$ m s$^{-1}$ \quad 1A' % (sf(ux), sf(uy)), r'$u_x=%s$ m s$^{-1}$, $u_y=%s$ m s$^{-1}$ \quad 1A' % (sf(ux), sf(uy)), '1A'),
     P(2, 3, r'求滑板手由 B 點飛出至落地所需的時間。', r'Find the time from leaving B to reaching the ground.',
       r'$-0.80=%s\,t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(uy), sf(tl)), r'$-0.80=%s\,t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(uy), sf(tl)), '1M+1A'),
     P(1, 2, r'求落地點與 B 點之間的水平距離。', r'Find the horizontal distance between the landing point and B.',
       r'$x=%s\times%s=%s$ m \quad 1A' % (sf(ux), sf(tl), sf(xl)), r'$x=%s\times%s=%s$ m \quad 1A' % (sf(ux), sf(tl), sf(xl)), '1A')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=skate('zh'), fig_en=skate('en')))

# MQ6 中：噴水器越過矮樹籬
u, th, xh, hh = 9.0, 50, 3.0, 1.2
ux, uy = u * cosd(th), u * sind(th)
t = xh / ux
yh = uy * t - 0.5 * g * t * t
R = 2 * ux * uy / g
assert yh > hh
Q.append(sq(T, 2,
    r'草地上的噴水器從地面以 9.0 m s$^{-1}$ 的速率把水射出，方向在水平之上 50$^\circ$。一道高 1.2 m 的矮樹籬與噴水器相距 3.0 m（圖 1）。視水點為只受重力作用的質點。' + GZ,
    r'A lawn sprinkler shoots water from ground level at 9.0 m s$^{-1}$ at 50$^\circ$ above the horizontal. A hedge 1.2 m high is 3.0 m from the sprinkler (Figure 1). Treat each water drop as a particle acted on by gravity only. ' + GE,
    [P(3, 4, r'求水經過樹籬正上方時的高度，並判斷水能否越過樹籬。', r'Find the height of the water as it passes directly above the hedge and decide whether the water clears the hedge.',
       r'$t=\dfrac{3.0}{9.0\cos50^\circ}=%s$ s \quad 1M\\$y=(9.0\sin50^\circ)t-\frac12(9.81)t^2=%s$ m \quad 1A\\$%s$ m $>1.2$ m，能越過樹籬。 \quad 1A' % (sf(t), sf(yh), sf(yh)),
       r'$t=\dfrac{3.0}{9.0\cos50^\circ}=%s$ s \quad 1M\\$y=(9.0\sin50^\circ)t-\frac12(9.81)t^2=%s$ m \quad 1A\\$%s$ m $>1.2$ m, so it clears the hedge. \quad 1A' % (sf(t), sf(yh), sf(yh)), '1M+1A+1A'),
     P(2, 3, r'求水落回地面時與噴水器的距離。', r'Find the distance from the sprinkler at which the water lands on the ground.',
       r'飛行時間 $=\dfrac{2(9.0\sin50^\circ)}{9.81}=%s$ s \quad 1M\\距離 $=(9.0\cos50^\circ)(%s)=%s$ m \quad 1A' % (sf(2 * uy / g), sf(2 * uy / g), sf(R)),
       r'Time of flight $=\dfrac{2(9.0\sin50^\circ)}{9.81}=%s$ s \quad 1M\\Distance $=(9.0\cos50^\circ)(%s)=%s$ m \quad 1A' % (sf(2 * uy / g), sf(2 * uy / g), sf(R)), '1M+1A'),
     P(2, 3, r'除了樹籬上方之外，水在另一個水平距離也處於與 (a) 相同的高度。不用解二次方程，求這個水平距離，並解釋你的方法。',
       r'Apart from above the hedge, the water is at the same height as in (a) at another horizontal distance. Without solving a quadratic equation, find this distance and explain your method.',
       r'路徑對稱於最高點（射程的中點），所以另一點距噴水器 $%s-3.0=%s$ m。 \quad 1M+1A' % (sf(R), sf(R - 3.0)),
       r'The path is symmetrical about the highest point (the middle of the range), so the other point is $%s-3.0=%s$ m from the sprinkler. \quad 1M+1A' % (sf(R), sf(R - 3.0)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, th, vlab='9.0 ' + MS, alab=r'50$^\circ$', obst=[(xh, hh, 'fence', '1.2 m', '3.0 m')], s=0.8)))

# MQ7 易：跳水
h, u = 10.0, 2.5
t = math.sqrt(2 * h / g)
vl = math.sqrt(u * u + 2 * g * h)
Q.append(sq(T, 1,
    r'一名跳水員以 2.5 m s$^{-1}$ 的速率水平跑離高 10 m 的跳台，落入水中（圖 1）。視跳水員為質點。' + GZ,
    r'A diver runs horizontally off a platform 10 m high at 2.5 m s$^{-1}$ and falls into the water (Figure 1). Treat the diver as a particle. ' + GE,
    [P(2, 3, r'求跳水員在空中的時間。', r'Find the time the diver is in the air.',
       r'$10=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), r'$10=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
     P(1, 2, r'求入水點與跳台邊緣之間的水平距離。', r'Find the horizontal distance between the point of entry and the edge of the platform.',
       r'$x=2.5\times%s=%s$ m \quad 1A' % (sf(t), sf(u * t)), r'$x=2.5\times%s=%s$ m \quad 1A' % (sf(t), sf(u * t)), '1A'),
     P(2, 3, r'利用能量守恆，求跳水員入水時的速率。', r'Using conservation of energy, find the speed of the diver on entering the water.',
       r'$\frac12mv^2=\frac12m(2.5)^2+mg(10)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vl),
       r'$\frac12mv^2=\frac12m(2.5)^2+mg(10)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vl), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    fig_zh=scene('zh', u, 0, h0=h, sea=True, vlab='2.5 ' + MS, hlab='10 m', glabel=LBL['zh']['water'], s=0.36, xr=5.0),
    fig_en=scene('en', u, 0, h0=h, sea=True, vlab='2.5 ' + MS, hlab='10 m', glabel=LBL['en']['water'], s=0.36, xr=5.0)))

# MQ8 中：擊中牆時是否仍在上升
u, th, xw = 16.0, 60, 9.0
ux, uy = u * cosd(th), u * sind(th)
t = xw / ux
yw = uy * t - 0.5 * g * t * t
vyw = uy - g * t
vw = math.hypot(ux, vyw)
assert vyw > 0
Q.append(sq(T, 2,
    r'一個球從水平地面以 16 m s$^{-1}$ 的速率射出，方向在水平之上 60$^\circ$，射向 9.0 m 外的一幅高牆。' + GZ,
    r'A ball is projected from level ground at 16 m s$^{-1}$ at 60$^\circ$ above the horizontal towards a high wall 9.0 m away. ' + GE,
    [P(1, 2, r'求球到達牆所需的時間。', r'Find the time taken for the ball to reach the wall.',
       r'$t=\dfrac{9.0}{16\cos60^\circ}=%s$ s \quad 1A' % sf(t), r'$t=\dfrac{9.0}{16\cos60^\circ}=%s$ s \quad 1A' % sf(t), '1A'),
     P(2, 3, r'求球擊中牆的位置在地面之上多高。', r'Find the height above the ground at which the ball hits the wall.',
       r'$y=(16\sin60^\circ)(%s)-\frac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(yw)),
       r'$y=(16\sin60^\circ)(%s)-\frac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(yw)), '1M+1A'),
     P(2, 3, r'球擊中牆時是在上升還是下降？解釋你的答案。', r'Is the ball rising or falling when it hits the wall? Explain your answer.',
       r'$v_y=16\sin60^\circ-9.81(%s)=%s$ m s$^{-1}$ \quad 1M\\$v_y$ 為正（向上），球仍在上升。 \quad 1A' % (sf(t), sf(vyw)),
       r'$v_y=16\sin60^\circ-9.81(%s)=%s$ m s$^{-1}$ \quad 1M\\$v_y$ is positive (upward), so the ball is still rising. \quad 1A' % (sf(t), sf(vyw)), '1M+1A'),
     P(1, 2, r'求球擊中牆時的速率。', r'Find the speed of the ball when it hits the wall.',
       r'$v=\sqrt{8.0^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(vyw), sf(vw)), r'$v=\sqrt{8.0^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(vyw), sf(vw)), '1A')]))

# MQ9 難：排球扣球，越網及是否出界
h0, u, xn, hn, L2 = 2.8, 20.0, 4.0, 2.43, 9.0
tn = xn / u
yn = h0 - 0.5 * g * tn * tn
tl = math.sqrt(2 * h0 / g)
xl = u * tl
assert yn > hn and xl > xn + L2
Q.append(sq(T, 3,
    r'一名排球員在離地 2.8 m 的高度把排球以 20 m s$^{-1}$ 的速率水平扣出。球網高 2.43 m，與擊球點的水平距離為 4.0 m；對方場地的底線在網後 9.0 m（圖 1）。' + GZ,
    r'A volleyball player spikes the ball horizontally at 20 m s$^{-1}$ from a height of 2.8 m above the floor. The net is 2.43 m high and 4.0 m horizontally from the point where the ball is hit; the end line of the opponent’s court is 9.0 m beyond the net (Figure 1). ' + GE,
    [P(1, 2, r'求排球到達網的正上方所需的時間。', r'Find the time taken for the ball to arrive directly above the net.',
       r'$t=\dfrac{4.0}{20}=%s$ s \quad 1A' % sf(tn), r'$t=\dfrac{4.0}{20}=%s$ s \quad 1A' % sf(tn), '1A'),
     P(2, 3, r'排球經過網的正上方時比網頂高出多少？', r'How far above the top of the net is the ball as it passes over the net?',
       r'高度 $=2.8-\frac12(9.81)(%s)^2=%s$ m \quad 1M\\比網頂高 $%s-2.43=%s$ m \quad 1A' % (sf(tn), sf(yn), sf(yn), sf(yn - hn)),
       r'Height $=2.8-\frac12(9.81)(%s)^2=%s$ m \quad 1M\\Above the net by $%s-2.43=%s$ m \quad 1A' % (sf(tn), sf(yn), sf(yn), sf(yn - hn)), '1M+1A'),
     P(3, 4, r'排球會否落在對方場地內？以計算支持你的答案。', r'Will the ball land inside the opponent’s court? Support your answer with a calculation.',
       r'$t=\sqrt{\dfrac{2(2.8)}{9.81}}=%s$ s \quad 1M\\水平距離 $=20\times%s=%s$ m \quad 1A\\$%s$ m $>4.0+9.0=13.0$ m，球落在底線之外（出界）。 \quad 1A' % (sf(tl), sf(tl), sf(xl), sf(xl)),
       r'$t=\sqrt{\dfrac{2(2.8)}{9.81}}=%s$ s \quad 1M\\Horizontal distance $=20\times%s=%s$ m \quad 1A\\$%s$ m $>4.0+9.0=13.0$ m, so the ball lands beyond the end line (out). \quad 1A' % (sf(tl), sf(tl), sf(xl), sf(xl)), '1M+1A+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, 0, h0=h0, plat=False, vlab='20 ' + MS, s=0.5, xr=16.0,
           obst=[(xn, hn, 'net', '2.43 m', None)],
           dims=[('v', -0.9, 0, h0, '2.8 m', 'left'), ('h', 0, xn, None, '4.0 m'), ('h', xn, xn + L2, None, '9.0 m')],
           extra=r'\draw[thick] (%.3f,-0.12) -- (%.3f,0.12);' % ((xn + L2) * 0.5, (xn + L2) * 0.5))))

# MQ10 中：投石機由城牆射出
h, u, th, moat = 12.0, 20.0, 30, 30.0
ux, uy = u * cosd(th), u * sind(th)
Hm = h + uy * uy / (2 * g)
tl = quad(0.5 * g, -uy, -h)[1]
xl = ux * tl
assert xl > moat
Q.append(sq(T, 2,
    r'在一次歷史重演活動中，一部模型投石機放在高 12 m 的城牆頂上，把一個沙包以 20 m s$^{-1}$ 的速率射出，方向在水平之上 30$^\circ$。城牆外有一條護城河，由牆腳起計闊 30 m。' + GZ,
    r'In a historical re-enactment, a model catapult on top of a castle wall 12 m high launches a sandbag at 20 m s$^{-1}$ at 30$^\circ$ above the horizontal. Outside the wall there is a moat 30 m wide, measured from the foot of the wall. ' + GE,
    [P(2, 3, r'求沙包所達的最大高度（由地面量起）。', r'Find the maximum height reached by the sandbag above the ground.',
       r'上升高度 $=\dfrac{(20\sin30^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\最大高度 $=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(Hm)),
       r'Rise $=\dfrac{(20\sin30^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\Maximum height $=%s$ m \quad 1A' % (sf(uy * uy / (2 * g)), sf(Hm)), '1M+1A'),
     P(2, 3, r'求沙包在空中的時間。', r'Find the time for which the sandbag is in the air.',
       r'$-12=(20\sin30^\circ)t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tl),
       r'$-12=(20\sin30^\circ)t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tl), '1M+1A'),
     P(2, 3, r'沙包能否越過護城河？以計算支持你的答案。', r'Can the sandbag clear the moat? Support your answer with a calculation.',
       r'$x=(20\cos30^\circ)(%s)=%s$ m \quad 1M\\$%s$ m $>30$ m，能越過護城河。 \quad 1A' % (sf(tl), sf(xl), sf(xl)),
       r'$x=(20\cos30^\circ)(%s)=%s$ m \quad 1M\\$%s$ m $>30$ m, so it clears the moat. \quad 1A' % (sf(tl), sf(xl), sf(xl)), '1M+1A')]))

T = 'traj'


def pmc(topic, diff, zh, en, cur, wrongs, why_zh, why_en, xl, yl, signed=False):
    """以四幅小線圖作選項的 MC。cur: 正確線圖點列；wrongs: 三條錯誤線圖。"""
    letter = _LET[_NMC[0]]
    pos = 'ABCD'.index(letter)
    curves = list(wrongs)
    curves.insert(pos, cur)
    others = [c for c in 'ABCD' if c != letter]
    return mc(topic, diff, zh, en, letter, others, why_zh, why_en,
              fig_zh=panels('zh', curves, xl, yl, signed), fig_en=panels('en', curves, xl, yl, signed))


def fn(f, n=30):
    return [(i / n, f(i / n)) for i in range(n + 1)]


# =====================================================================
# traj — MC (16)
# =====================================================================
# T1 易：v_y–t（取向下為正）
Q.append(pmc(T, 1,
    r'一個球從水平地面斜向上射出，其後落回地面。取\textbf{向下}為正，忽略空氣阻力。下列哪一幅線圖最能表示球的速度的垂直分量 $v_y$ 隨時間 $t$ 的變化（由射出至落地）？',
    r'A ball is projected obliquely upwards from level ground and later lands on the ground. Take \textbf{downward} as positive and neglect air resistance. Which graph best shows how the vertical component $v_y$ of the velocity of the ball varies with time $t$ (from projection to landing)?',
    [(0, -0.8), (1, 0.8)], [[(0, 0.8), (1, -0.8)], [(0, 0), (1, 0.9)], [(0, 0.8), (0.5, 0), (1, 0.8)]],
    r'取向下為正，射出時 $v_y=-u_y$（向上）；加速度恆為 $+g$，所以 $v_y$–$t$ 圖是斜率為 $+g$ 的直線，由 $-u_y$ 增至 $+u_y$（落地時向下）。@1：這是取向上為正的線圖；@2：這是水平拋出（初速沒有垂直分量）的線圖；@3：這是 $v_y$ 的大小，沒有考慮方向。',
    r'With downward positive, $v_y=-u_y$ (upward) at projection; the acceleration is always $+g$, so the $v_y$–$t$ graph is a straight line of slope $+g$ from $-u_y$ to $+u_y$ (downward on landing). @1: this is the graph with upward taken as positive; @2: this is for a horizontal throw (no initial vertical component); @3: this is the magnitude of $v_y$, direction ignored.',
    '$t$', '$v_y$', signed=True))

# T2 中：垂直位移–時間（由崖頂斜向上擲出）
Q.append(pmc(T, 2,
    r'一塊石從崖頂被斜向上擲出，最後落在崖下的地面。以 $y$ 表示石相對擲出點的垂直位移（向上為正）。忽略空氣阻力。下列哪一幅線圖最能表示 $y$ 隨時間 $t$ 的變化（由擲出至落地）？',
    r'A stone is thrown obliquely upwards from the top of a cliff and finally lands on the ground below. Let $y$ be the vertical displacement of the stone from the point of projection (upward positive). Neglect air resistance. Which graph best shows how $y$ varies with time $t$ (from projection to landing)?',
    fn(lambda x: 2.25 * (0.6 * x - x * x)), [fn(lambda x: 0.8 * x * (1 - x)), [(0, 0), (1, -0.9)], fn(lambda x: -0.9 * x * x)],
    r'$y=u_yt-\frac12gt^2$：石先上升，到最高點後下降，經過擲出點的高度（$y=0$）後繼續下降至崖下，所以線圖是一條向下彎的拋物線，終點在 $t$ 軸之下。@1：這是落回擲出高度（$y=0$）的情況；@2：誤以為垂直方向作勻速運動；@3：這是水平擲出（沒有向上初速）的線圖。',
    r'$y=u_yt-\frac12gt^2$: the stone rises, falls after the highest point, passes the level of projection ($y=0$) and continues down below the cliff top, so the graph is a parabola curving downwards that ends below the $t$-axis. @1: this is for landing at the level of projection ($y=0$); @2: uniform vertical motion wrongly assumed; @3: this is for a horizontal throw (no upward initial velocity).',
    '$t$', '$y$', signed=True))

# T3 中：頻閃照片（水平拋出）
dt, sq_cm, nsq = 0.08, 4.0, 3
ux = nsq * sq_cm / 100 / dt
spts = [(1 + nsq * k, -1 - 0.5 * g * (k * dt) ** 2 * 100 / sq_cm) for k in range(5)]
Q.append(mc(T, 2,
    r'下圖是一個被水平拋出的小球的頻閃照片，在正方形方格前拍攝，每格邊長 4.0 cm，相鄰影像的時間間隔為 0.08 s。第一個影像是小球被拋出的一刻。小球被拋出時的速率是多少？',
    r'The figure is a stroboscopic photograph of a small ball thrown horizontally, taken in front of a grid of squares of side 4.0 cm. The time interval between successive images is 0.08 s. The first image shows the ball at the instant it is thrown. What is the speed at which the ball is thrown?',
    U(ux, 2), [U(sq_cm / 100 / dt, 2), U(ux / 10, 2), U(nsq * sq_cm / 100 / (4 * dt), 2)],
    r'相鄰影像的水平間距相同，為 3 格 $=12$ cm $=0.12$ m：$u=\dfrac{0.12}{0.08}=%s$ m s$^{-1}$。@1：只數了 1 格；@2：cm 換算成 m 時出錯；@3：把一個間距除以 4 個時距（0.32 s）。' % sf(ux, 2),
    r'Successive images are equally spaced horizontally, 3 squares $=12$ cm $=0.12$ m apart: $u=\dfrac{0.12}{0.08}=%s$ m s$^{-1}$. @1: only 1 square counted; @2: error in converting cm to m; @3: one spacing divided by four time intervals (0.32 s).' % sf(ux, 2),
    fig=strobe('zh', spts, 15, 15, u=0.3)))

# T4 中：判斷 x–t、y–t、速率–t
Q.append(mc(T, 2,
    r'一個球從高處被水平拋出。$x$ 和 $y$ 分別是球在時間 $t$ 時與拋出點的水平距離和下降的距離。忽略空氣阻力。以下哪些陳述是正確的？\\(1) $x$–$t$ 圖是一條通過原點的直線。\\(2) $y$–$t$ 圖是一條通過原點的曲線，在 $t=0$ 時的斜率為零。\\(3) 球的速率–時間圖是一條通過原點的直線。',
    r'A ball is thrown horizontally from a height. $x$ and $y$ are respectively its horizontal distance from the point of projection and the distance it has fallen at time $t$. Neglect air resistance. Which of the following statements is/are correct?\\(1) The $x$–$t$ graph is a straight line through the origin.\\(2) The $y$–$t$ graph is a curve through the origin with zero slope at $t=0$.\\(3) The speed–time graph of the ball is a straight line through the origin.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 對：$x=ut$。(2) 對：$y=\frac12gt^2$，在 $t=0$ 時垂直速度為零，斜率為零。(3) 錯：速率 $=\sqrt{u^2+(gt)^2}$，在 $t=0$ 時為 $u$（不是零），而且不是直線；只有 $v_y$–$t$ 圖才是通過原點的直線。',
    r'(1) Correct: $x=ut$. (2) Correct: $y=\frac12gt^2$; the vertical velocity is zero at $t=0$, so the slope is zero. (3) Wrong: speed $=\sqrt{u^2+(gt)^2}$, which is $u$ (not zero) at $t=0$ and not linear; only the $v_y$–$t$ graph is a straight line through the origin.'))

# T5 中：速率–時間（由崖頂斜向上擲出）
_sp = lambda x: math.sqrt(0.3 ** 2 + (0.3 - x) ** 2) / math.sqrt(0.3 ** 2 + 0.7 ** 2) * 0.9
_s0 = _sp(0)
_cm = _sp(0.3)  # 最小值 u_x
Q.append(pmc(T, 2,
    r'一個球從崖頂被斜向上擲出，最後落在崖下的地面。忽略空氣阻力。下列哪一幅線圖最能表示球的速率 $v$ 隨時間 $t$ 的變化（由擲出至落地）？',
    r'A ball is thrown obliquely upwards from the top of a cliff and finally lands on the ground below. Neglect air resistance. Which graph best shows how the speed $v$ of the ball varies with time $t$ (from projection to landing)?',
    fn(_sp), [fn(lambda x: math.sqrt(_cm ** 2 + ((0.5 - x) / 0.5) ** 2 * (_s0 ** 2 - _cm ** 2))),
              [(0, _s0), (0.3, 0), (1, 0.9)], fn(lambda x: math.sqrt(_s0 ** 2 + (0.9 ** 2 - _s0 ** 2) * x * x))],
    r'速率 $v=\sqrt{u_x^2+v_y^2}$：球先上升，$v_y$ 減至零，速率減至最小值 $u_x$（不是零）；之後 $v_y$ 向下增加。因球最後落在比擲出點低的地方，落地時的速率比擲出時大，所以線圖不對稱。@1：這是落回擲出高度的情況（線圖左右對稱）；@2：誤以為最高點速率為零；@3：漏了上升階段，以為速率一直增加。',
    r'Speed $v=\sqrt{u_x^2+v_y^2}$: as the ball rises $v_y$ falls to zero, so the speed decreases to a non-zero minimum $u_x$; then $v_y$ increases downwards. As the ball lands below the point of projection, its landing speed is greater than its initial speed, so the graph is not symmetrical. @1: this is for landing at the level of projection (symmetrical graph); @2: speed wrongly taken as zero at the top; @3: the rising part ignored, speed wrongly taken to keep increasing.',
    '$t$', '$v$'))

# T6 難：動能–高度
Q.append(pmc(T, 3,
    r'一個球從水平地面斜向上射出，到達最大高度 $H$ 後落回地面。忽略空氣阻力。下列哪一幅線圖最能表示球的動能 $E_k$ 隨其離地高度 $h$ 的變化？（圖中橫軸的終點代表 $h=H$。）',
    r'A ball is projected obliquely upwards from level ground, reaches a maximum height $H$ and lands on the ground. Neglect air resistance. Which graph best shows how the kinetic energy $E_k$ of the ball varies with its height $h$ above the ground? (The end of the horizontal axis represents $h=H$.)',
    [(0, 0.9), (1, 0.3)], [[(0, 0.9), (1, 0)], fn(lambda x: 0.9 - 0.6 * x * x), [(0, 0.3), (1, 0.9)]],
    r'由能量守恆，$E_k=E_{k0}-mgh$，所以 $E_k$ 隨 $h$ 線性減少（上升和下降都在同一條直線上）。到最高點時仍有水平速度，$E_k=\frac12mu_x^2\neq0$。@1：誤以為最高點動能為零；@2：$E_k$ 與 $h$ 是線性關係，不是曲線；@3：方向相反。',
    r'By conservation of energy $E_k=E_{k0}-mgh$, so $E_k$ decreases linearly with $h$ (rising and falling lie on the same line). At the top the ball still has horizontal velocity, so $E_k=\frac12mu_x^2\neq0$. @1: KE wrongly taken as zero at the top; @2: the relation is linear, not curved; @3: wrong trend.',
    '$h$', '$E_k$'))

# T7 中：v_y 對水平位移 x（水平拋出）
Q.append(pmc(T, 2,
    r'一個球從崖頂被水平拋出。以 $x$ 表示球與拋出點的水平距離，取向下為正。忽略空氣阻力。下列哪一幅線圖最能表示球的速度的垂直分量 $v_y$ 隨 $x$ 的變化（直至落地）？',
    r'A ball is thrown horizontally from the top of a cliff. Let $x$ be the horizontal distance of the ball from the point of projection, and take downward as positive. Neglect air resistance. Which graph best shows how the vertical component $v_y$ of the velocity of the ball varies with $x$ (until it lands)?',
    [(0, 0), (1, 0.9)], [fn(lambda x: 0.9 * x * x), [(0, 0.6), (1, 0.6)], fn(lambda x: 0.9 * math.sqrt(x))],
    r'$v_y=gt$，而水平方向勻速，$x=ut$，即 $t=\dfrac{x}{u}$。所以 $v_y=\dfrac{g}{u}x\propto x$，線圖是通過原點的直線。@1：這是下降距離與 $x$ 的關係（$\propto x^2$）；@2：這是水平分量的線圖；@3：把 $v_y^2=2gy$ 中的下降距離 $y$ 誤當作 $x$，以為 $v_y\propto\sqrt x$。',
    r'$v_y=gt$, and the horizontal motion is uniform, $x=ut$, i.e. $t=\dfrac{x}{u}$. So $v_y=\dfrac{g}{u}x\propto x$: a straight line through the origin. @1: this is the relation between the distance fallen and $x$ ($\propto x^2$); @2: this is the graph of the horizontal component; @3: the distance fallen $y$ in $v_y^2=2gy$ mistaken for $x$, giving $v_y\propto\sqrt x$.',
    '$x$', '$v_y$'))

def twopath(L, A, B, labA='A', labB='B', at='peak'):
    """兩條由同一點 O 射出的路徑。A、B = (u, θ)。"""
    s_ = 0.38
    b = PIC + hatch(-0.5, 9.5)
    for (uu_, tt_), lab in ((A, labA), (B, labB)):
        pts = path_pts(uu_, tt_)
        b += r'\draw[dashed,thick] ' + ' -- '.join(P2(x * s_, y * s_) for x, y in pts) + ';'
        if at == 'peak':
            km = max(range(len(pts)), key=lambda i: pts[i][1])
            b += r'\node[above,inner sep=2pt] at %s {%s};' % (P2(pts[km][0] * s_, pts[km][1] * s_), lab)
        else:
            km = int(len(pts) * 0.88)
            b += r'\node[above right,inner sep=4pt] at %s {%s};' % (P2(pts[km][0] * s_, pts[km][1] * s_), lab)
    b += r'\fill (0,0) circle (2pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    return b + END


# T8 中：同一最大高度
uyA = 7.0
A = (math.hypot(4.0, uyA), atand(uyA / 4.0))
B = (math.hypot(8.0, uyA), atand(uyA / 8.0))
Q.append(mc(T, 2,
    r'兩個球 A 和 B 從水平地面上的同一點 O 射出，下圖顯示它們的路徑（不按比例）。兩球所達的最大高度相同，但 B 的射程較大。忽略空氣阻力。以下哪些陳述是正確的？\\(1) A 和 B 在空中的時間相同。\\(2) B 的初速度的水平分量較大。\\(3) B 在最高點時的速率較大。',
    r'Two balls A and B are projected from the same point O on level ground. The figure shows their paths (not to scale). Both reach the same maximum height, but B has a larger range. Neglect air resistance. Which of the following statements is/are correct?\\(1) A and B are in the air for the same time.\\(2) The horizontal component of the initial velocity of B is larger.\\(3) The speed of B at its highest point is larger.',
    st('123'), [st('1'), st('12'), st('23')],
    r'(1) 對：最大高度 $H=\dfrac{u_y^2}{2g}$ 相同，所以 $u_y$ 相同，飛行時間 $\dfrac{2u_y}{g}$ 相同。(2) 對：時間相同而 B 的射程較大，所以 B 的 $u_x$ 較大。(3) 對：最高點速率等於 $u_x$，B 的較大。',
    r'(1) Correct: same maximum height $H=\dfrac{u_y^2}{2g}$ means the same $u_y$, hence the same time of flight $\dfrac{2u_y}{g}$. (2) Correct: same time but larger range for B, so B has a larger $u_x$. (3) Correct: the speed at the top equals $u_x$, which is larger for B.',
    **figs(twopath, A, B, at='end')))

# T9 難：同一射程
A = (13.0, 65)
B = (13.0, 25)
Q.append(mc(T, 3,
    r'兩個球 A 和 B 從水平地面上的同一點 O 射出，落在地面上的同一點。下圖顯示它們的路徑（不按比例），A 的最大高度較大。忽略空氣阻力。以下哪些陳述\textbf{必定}正確？\\(1) A 在空中的時間較長。\\(2) A 的初速度的水平分量較小。\\(3) A 的初速率較大。',
    r'Two balls A and B are projected from the same point O on level ground and land at the same point on the ground. The figure shows their paths (not to scale); A reaches a greater maximum height. Neglect air resistance. Which of the following statements \textbf{must} be correct?\\(1) A is in the air for a longer time.\\(2) The horizontal component of the initial velocity of A is smaller.\\(3) The initial speed of A is larger.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 對：A 的最大高度較大，$u_y$ 較大，飛行時間 $\dfrac{2u_y}{g}$ 較長。(2) 對：射程 $=u_x\times$ 時間相同，A 的時間較長，所以 $u_x$ 較小。(3) 不一定：A 的 $u_y$ 較大但 $u_x$ 較小，初速率 $\sqrt{u_x^2+u_y^2}$ 可以相同（例如以互補角射出）、較大或較小。',
    r'(1) Correct: A has a greater maximum height, so a larger $u_y$ and a longer time of flight $\dfrac{2u_y}{g}$. (2) Correct: range $=u_x\times$ time is the same and A takes longer, so its $u_x$ is smaller. (3) Not necessarily: A has a larger $u_y$ but smaller $u_x$, so $\sqrt{u_x^2+u_y^2}$ may be equal (e.g. complementary angles), larger or smaller.',
    **figs(twopath, A, B)))

# T10 中：頻閃照片（斜拋），由最高點求 u_y
dt, sqm = 0.05, 0.050
uy0, ux0 = g * 0.25, 1.0
spts = [(ux0 * k * dt / sqm, (uy0 * k * dt - 0.5 * g * (k * dt) ** 2) / sqm) for k in range(11)]


def strobe_up(L, pts, nx, ny, u):
    b = PIC + r'\draw[gray!55,line width=0.4pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (u, nx * u, ny * u)
    b += r'\draw[thick] (0,0) rectangle (%.3f,%.3f);' % (nx * u, ny * u)
    for i, j in pts:
        b += r'\filldraw[fill=black] %s circle (3.0pt);' % P2((i + 1) * u, (j + 1) * u)
    return b + END


Q.append(mc(T, 2,
    r'下圖是一個從地面斜向上射出的小球的頻閃照片，在正方形方格前拍攝，每格邊長 0.050 m，相鄰影像的時間間隔為 0.050 s。第一個影像是小球射出的一刻（左下角）。小球射出時速度的垂直分量是多少？' + GZ,
    r'The figure is a stroboscopic photograph of a small ball projected obliquely upwards from the ground, taken in front of a grid of squares of side 0.050 m. The time interval between successive images is 0.050 s. The first image (bottom left) shows the ball at the instant of projection. What is the vertical component of the initial velocity of the ball? ' + GE,
    U(uy0), [U(uy0 / 2), U(2 * uy0), U(ux0, 2)],
    r'由照片，小球在第 6 個影像（射出後 5 個時距 $=0.25$ s）到達最高點，路徑左右對稱。$u_y=gt=9.81\times0.25=%s$ m s$^{-1}$。@1：誤用 $\frac12gt$；@2：誤用了整段飛行時間 0.50 s；@3：這是水平分量（每 0.050 s 移 1 格）。' % sf(uy0),
    r'From the photograph the ball reaches the top at the 6th image (5 intervals $=0.25$ s after projection), and the path is symmetrical. $u_y=gt=9.81\times0.25=%s$ m s$^{-1}$. @1: $\frac12gt$ wrongly used; @2: whole flight time 0.50 s used; @3: this is the horizontal component (1 square per 0.050 s).' % sf(uy0),
    fig=strobe_up('zh', spts, 12, 8, 0.4)))

# T11 易：y ∝ x²
y1, x1, x2r = 0.15, 0.40, 1.0
kx = x2r / x1
Q.append(mc(T, 1,
    r'一粒彈珠從桌邊水平滾出。當彈珠離開桌邊的水平距離為 0.40 m 時，它已下降了 0.15 m。若彈珠仍未落地，當水平距離為 1.0 m 時，它已下降了多少？忽略空氣阻力。',
    r'A marble rolls horizontally off the edge of a table. When it is 0.40 m horizontally from the edge, it has fallen 0.15 m. If it has not yet reached the floor, how far has it fallen when it is 1.0 m horizontally from the edge? Neglect air resistance.',
    U(y1 * kx ** 2, 3, 'm'), [U(y1 * kx, 3, 'm'), U(y1 * math.sqrt(kx), 3, 'm'), U(y1 * kx ** 3, 3, 'm')],
    r'$x=ut\propto t$，$y=\frac12gt^2\propto t^2$，所以 $y\propto x^2$。$x$ 增至 2.5 倍，$y$ 增至 $2.5^2=6.25$ 倍：$0.15\times6.25=%s$ m。@1：誤以為 $y\propto x$；@2：誤以為 $y\propto\sqrt x$；@3：誤以為 $y\propto x^3$。' % sf(y1 * kx ** 2),
    r'$x=ut\propto t$ and $y=\frac12gt^2\propto t^2$, so $y\propto x^2$. $x$ is 2.5 times as large, so $y$ is $2.5^2=6.25$ times: $0.15\times6.25=%s$ m. @1: $y\propto x$ assumed; @2: $y\propto\sqrt x$ assumed; @3: $y\propto x^3$ assumed.' % sf(y1 * kx ** 2)))

# T12 難：R/4 處高度（逆向推理 + 對稱）
Q.append(mc(T, 3,
    r'一個球從水平地面斜向上射出，落回同一地面。球的射程為 $R$，最大高度為 $H$。忽略空氣阻力。當球與射出點的水平距離為 $\dfrac{R}{4}$ 時（上升途中），球的高度是多少？',
    r'A ball is projected obliquely upwards from level ground and lands on the same ground. Its range is $R$ and its maximum height is $H$. Neglect air resistance. What is the height of the ball when it is at a horizontal distance $\dfrac{R}{4}$ from the point of projection (on its way up)?',
    r'$\dfrac{3H}{4}$', [r'$\dfrac{H}{4}$', r'$\dfrac{H}{2}$', r'$\dfrac{7H}{8}$'],
    r'水平勻速，$x=\dfrac{R}{4}$ 時 $t=\dfrac{T}{4}$，即到最高點時間 $\dfrac{T}{2}$ 的一半。由最高點反向看，球由最高點下降的距離 $\propto$ 時間$^2$：用了一半時間，下降 $\dfrac{1}{4}H$，所以高度 $=H-\dfrac{H}{4}=\dfrac{3H}{4}$。@1：誤以為水平距離是四分一，高度也是四分一；@2：誤以為高度與 $x$ 成正比；@3：計算下降距離時用錯比例。',
    r'Horizontal motion is uniform, so at $x=\dfrac{R}{4}$, $t=\dfrac{T}{4}$, half the time to the top $\dfrac{T}{2}$. Viewed from the top backwards, the drop from the top $\propto$ time$^2$: half the time gives a drop of $\dfrac{1}{4}H$, so height $=H-\dfrac{H}{4}=\dfrac{3H}{4}$. @1: height wrongly taken as a quarter because the distance is a quarter; @2: height wrongly taken as proportional to $x$; @3: wrong ratio used for the drop.'))

# T13 中：v_y–t 圖求最大高度
v0 = 14.0
Tt = 2 * v0 / g
Td, Thd = float(sf(Tt)), float(sf(Tt / 2))  # 由圖讀出的值
Hm = 0.5 * v0 * Thd  # 用圖上讀數計（= v0^2/2g 至 3 位有效數字內）
assert abs(Hm - v0 * v0 / (2 * g)) < 0.03
gfig13 = graph('zh', (3.0, 0.5), (-15, 15, 5), '$t$ / s', '$v_y$ / m s$^{-1}$', [([(0, v0), (Tt, -v0)], None, None, 'very thick')],
               u=0.5, xe=2, notes=[(0.05, v0, '14.0', 'above right'), (Tt, -v0, '%s s' % sf(Tt), 'right')])
Q.append(mc(T, 2,
    r'一個球從水平地面斜向上射出，落回同一地面。下圖顯示球的速度的垂直分量 $v_y$（向上為正）與時間 $t$ 的關係。球所達的最大高度是多少？',
    r'A ball is projected obliquely upwards from level ground and lands on the same ground. The figure shows how the vertical component $v_y$ (upward positive) of its velocity varies with time $t$. What is the maximum height reached by the ball?',
    U(Hm, 3, 'm'), [U(2 * Hm, 3, 'm'), '0', U(v0 * Td, 3, 'm')],
    r'最大高度 = 由 $t=0$ 至 $v_y=0$（$t=%s$ s）的線下面積 $=\frac12(14.0)(%s)=%s$ m。@1：把 $t$ 軸上下兩部分的面積相加；@2：這是落地時的垂直位移；@3：誤用 $14.0\times%s$。' % (sf(Tt / 2), sf(Tt / 2), sf(Hm), sf(Tt)),
    r'Maximum height = area under the graph from $t=0$ to $v_y=0$ ($t=%s$ s) $=\frac12(14.0)(%s)=%s$ m. @1: areas above and below the $t$-axis added; @2: this is the vertical displacement on landing; @3: $14.0\times%s$ wrongly used.' % (sf(Tt / 2), sf(Tt / 2), sf(Hm), sf(Tt)),
    fig=gfig13))

# T14 難：v_y–t 圖求崖高
va, vb_ = 6.0, -18.0
Tt = (va - vb_) / g
hc = (vb_ ** 2 - va ** 2) / (2 * g)
gfig14 = graph('zh', (2.5, 0.5), (-20, 10, 5), '$t$ / s', '$v_y$ / m s$^{-1}$', [([(0, va), (Tt, vb_)], None, None, 'very thick')],
               u=0.5, xe=2, notes=[(0.05, va, '6.0', 'above right'), (Tt, vb_, '$-$18.0', 'right')])
Q.append(mc(T, 3,
    r'一塊石從崖頂斜向上擲出，最後落在崖下的地面。下圖顯示石的速度的垂直分量 $v_y$（向上為正）由擲出至落地與時間 $t$ 的關係。崖有多高？忽略空氣阻力。',
    r'A stone is thrown obliquely upwards from the top of a cliff and finally lands on the ground below. The figure shows how the vertical component $v_y$ (upward positive) of its velocity varies with time $t$ from the throw to landing. How high is the cliff? Neglect air resistance.',
    U(hc, 3, 'm'), [U(vb_ ** 2 / (2 * g), 3, 'm'), U((vb_ ** 2 + va ** 2) / (2 * g), 3, 'm'), U(va ** 2 / (2 * g), 3, 'm')],
    r'垂直位移 = 線下面積（$t$ 軸之上為正、之下為負）$=\dfrac{6.0^2}{2(9.81)}-\dfrac{18.0^2}{2(9.81)}=%s-%s=-%s$ m，即崖高 %s m。@1：只計 $t$ 軸之下的面積（這是由最高點下降的距離）；@2：把兩部分面積相加；@3：只計 $t$ 軸之上的面積。' % (sf(va ** 2 / (2 * g)), sf(vb_ ** 2 / (2 * g)), sf(hc), sf(hc)),
    r'Vertical displacement = area under the graph (positive above, negative below the $t$-axis) $=\dfrac{6.0^2}{2(9.81)}-\dfrac{18.0^2}{2(9.81)}=%s-%s=-%s$ m, so the cliff is %s m high. @1: only the area below the axis (the fall from the highest point); @2: two areas added; @3: only the area above the axis.' % (sf(va ** 2 / (2 * g)), sf(vb_ ** 2 / (2 * g)), sf(hc), sf(hc)),
    fig=gfig14))

# T15 易：判斷
Q.append(mc(T, 1,
    r'一個球從崖頂被水平拋出。忽略空氣阻力。以下哪些陳述是正確的？\\(1) 球的路徑是拋物線的一部分。\\(2) 在相繼的相等時距內，球下降的距離相等。\\(3) 在相繼的相等時距內，球的水平位移相等。',
    r'A ball is thrown horizontally from the top of a cliff. Neglect air resistance. Which of the following statements is/are correct?\\(1) The path of the ball is part of a parabola.\\(2) In successive equal time intervals, the ball falls equal distances.\\(3) In successive equal time intervals, the horizontal displacements of the ball are equal.',
    st('13'), [st('1'), st('3'), st('123')],
    r'(1) 對：$y\propto x^2$，路徑是拋物線。(2) 錯：垂直方向勻加速，下降距離在相繼相等時距內愈來愈大。(3) 對：水平方向勻速。',
    r'(1) Correct: $y\propto x^2$, a parabola. (2) Wrong: vertical motion is uniformly accelerated, so the distances fallen in successive equal intervals increase. (3) Correct: uniform horizontal motion.'))

# T16 易：相繼下降距離之比
Q.append(mc(T, 1,
    r'一個小球從桌邊被水平拋出，並以頻閃攝影拍下。第一個影像是小球離開桌邊的一刻，相鄰影像的時間間隔相同。忽略空氣阻力。首三個時距內小球下降的距離之比是多少？',
    r'A small ball is thrown horizontally from the edge of a table and photographed stroboscopically. The first image is taken as the ball leaves the edge, and the time intervals between successive images are equal. Neglect air resistance. What is the ratio of the distances fallen by the ball in the first three intervals?',
    '1 : 3 : 5', ['1 : 2 : 3', '1 : 4 : 9', '1 : 1 : 1'],
    r'由靜止（垂直方向）開始的勻加速運動，累積下降距離 $\propto t^2$：1 : 4 : 9，所以每個時距內下降的距離為 1 : (4$-$1) : (9$-$4) $=$ 1 : 3 : 5。@1：誤以為距離 $\propto t$；@2：這是累積下降距離之比；@3：這是水平位移之比。',
    r'Vertically the motion is uniformly accelerated from rest, so the total distance fallen $\propto t^2$: 1 : 4 : 9. The distances in each interval are 1 : (4$-$1) : (9$-$4) $=$ 1 : 3 : 5. @1: distance $\propto t$ assumed; @2: this is the ratio of total distances fallen; @3: this is the ratio of horizontal displacements.'))

# =====================================================================
# traj — S (6)
# =====================================================================
dx, dt = 7.2, 0.040
ux = dx / 100 / dt
vy = g * 4 * dt
Q.append(s(T, 1, 2, 3,
    r'一個被水平拋出的球的頻閃照片中，相鄰影像的水平間距都是 7.2 cm，時間間隔為 0.040 s。第一個影像是球被拋出的一刻。求球被拋出時的速率，以及第五個影像時球的速度的垂直分量。' + GZ,
    r'In a stroboscopic photograph of a ball thrown horizontally, successive images are all 7.2 cm apart horizontally and the time interval is 0.040 s. The first image shows the ball at the instant it is thrown. Find the speed at which the ball is thrown, and the vertical component of its velocity at the fifth image. ' + GE,
    r'$u=\dfrac{0.072}{0.040}=%s$ m s$^{-1}$ \quad 1A\\第五個影像時 $t=4(0.040)=0.16$ s，$v_y=9.81(0.16)=%s$ m s$^{-1}$ \quad 1A' % (sf(ux, 2), sf(vy)),
    r'$u=\dfrac{0.072}{0.040}=%s$ m s$^{-1}$ \quad 1A\\At the fifth image $t=4(0.040)=0.16$ s, $v_y=9.81(0.16)=%s$ m s$^{-1}$ \quad 1A' % (sf(ux, 2), sf(vy))))

u, x = 2.4, 0.60
t = x / u
y = 0.5 * g * t * t
Q.append(s(T, 1, 2, 3,
    r'一個小球以 2.4 m s$^{-1}$ 的速率從高處被水平拋出。求小球與拋出點的水平距離為 0.60 m 時，小球已下降的距離。' + GZ,
    r'A small ball is thrown horizontally from a height at 2.4 m s$^{-1}$. Find the distance it has fallen when it is 0.60 m horizontally from the point of projection. ' + GE,
    r'$t=\dfrac{0.60}{2.4}=0.25$ s \quad 1M\\$y=\frac12(9.81)(0.25)^2=%s$ m \quad 1A' % sf(y),
    r'$t=\dfrac{0.60}{2.4}=0.25$ s \quad 1M\\$y=\frac12(9.81)(0.25)^2=%s$ m \quad 1A' % sf(y)))

v0 = 9.0
Tt = 2 * v0 / g
Hm = v0 * v0 / (2 * g)
Q.append(s(T, 2, 3, 4,
    r'一個球從水平地面斜向上射出，落回同一地面。其速度的垂直分量 $v_y$（向上為正）與時間 $t$ 的線圖是一條直線，由 $t=0$ 時的 $+9.0$ m s$^{-1}$ 減至落地時的 $-9.0$ m s$^{-1}$。求球的飛行時間及最大高度。' + GZ,
    r'A ball is projected obliquely upwards from level ground and lands on the same ground. The graph of the vertical component $v_y$ (upward positive) of its velocity against time $t$ is a straight line, from $+9.0$ m s$^{-1}$ at $t=0$ to $-9.0$ m s$^{-1}$ on landing. Find the time of flight and the maximum height. ' + GE,
    r'斜率 $=-9.81$：$T=\dfrac{9.0-(-9.0)}{9.81}=%s$ s \quad 1M+1A\\最大高度 $=$ 線下面積 $=\frac12(9.0)(%s)=%s$ m \quad 1A' % (sf(Tt), sf(Tt / 2), sf(Hm)),
    r'Slope $=-9.81$: $T=\dfrac{9.0-(-9.0)}{9.81}=%s$ s \quad 1M+1A\\Maximum height $=$ area under the graph $=\frac12(9.0)(%s)=%s$ m \quad 1A' % (sf(Tt), sf(Tt / 2), sf(Hm))))

dt = 0.050
d = [0.5 * g * ((k + 1) * dt) ** 2 * 100 - 0.5 * g * (k * dt) ** 2 * 100 for k in range(3)]
dz = [sf(v) for v in d]
gest = (float(dz[2]) - float(dz[1])) / 100 / dt ** 2
Q.append(s(T, 3, 3, 4,
    r'一名學生用頻閃攝影研究一個被水平拋出的小球，相鄰影像的時間間隔為 0.050 s。他量得在首三個時距內小球下降的距離分別為 %s cm、%s cm 和 %s cm。利用這些數據估算重力加速度 $g$，並解釋你的方法。' % tuple(dz),
    r'A student uses stroboscopic photography to study a small ball thrown horizontally. The time interval between successive images is 0.050 s. He measures that the distances fallen by the ball in the first three intervals are %s cm, %s cm and %s cm. Use these data to estimate the acceleration due to gravity $g$, and explain your method.' % tuple(dz),
    r'勻加速運動中，相繼相等時距 $T$ 內位移之差為定值 $gT^2$ \quad 1M\\差 $=%s-%s=%s$ cm（%s$-$%s 亦同） \quad 1M\\$g=\dfrac{0.0245}{0.050^2}=%s$ m s$^{-2}$ \quad 1A' % (dz[2], dz[1], sf(float(dz[2]) - float(dz[1])), dz[1], dz[0], sf(gest)),
    r'For uniform acceleration, the difference between displacements in successive equal intervals $T$ is constant and equals $gT^2$ \quad 1M\\Difference $=%s-%s=%s$ cm (same for %s$-$%s) \quad 1M\\$g=\dfrac{0.0245}{0.050^2}=%s$ m s$^{-2}$ \quad 1A' % (dz[2], dz[1], sf(float(dz[2]) - float(dz[1])), dz[1], dz[0], sf(gest))))
assert abs(float(dz[2]) - float(dz[1]) - 2.45) < 1e-9 and abs(float(dz[1]) - float(dz[0]) - 2.45) < 1e-9

Q.append(s(T, 1, 2, 3,
    r'一個球從地面以水平之上 37$^\circ$ 射出。其水平位移 $x$ 與時間 $t$ 的線圖是一條通過原點的直線，在 $t=2.0$ s 時 $x=12$ m。求球的初速率。忽略空氣阻力。',
    r'A ball is projected from the ground at 37$^\circ$ above the horizontal. Its graph of horizontal displacement $x$ against time $t$ is a straight line through the origin, with $x=12$ m at $t=2.0$ s. Find the initial speed of the ball. Neglect air resistance.',
    r'$u_x=$ 斜率 $=\dfrac{12}{2.0}=6.0$ m s$^{-1}$ \quad 1A\\$u=\dfrac{6.0}{\cos37^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(6.0 / cosd(37)),
    r'$u_x=$ slope $=\dfrac{12}{2.0}=6.0$ m s$^{-1}$ \quad 1A\\$u=\dfrac{6.0}{\cos37^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(6.0 / cosd(37))))

Hm = 5.0
Tf = 2 * math.sqrt(2 * Hm / g)
Q.append(s(T, 2, 2, 3,
    r'一個球從水平地面斜向上射出，所達的最大高度為 5.0 m，然後落回同一地面。求球的飛行時間。' + GZ,
    r'A ball is projected obliquely upwards from level ground, reaches a maximum height of 5.0 m and then lands on the same ground. Find its time of flight. ' + GE,
    r'由最高點落下：$5.0=\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\飛行時間 $=2t=%s$ s \quad 1A' % (sf(Tf / 2), sf(Tf)),
    r'Falling from the top: $5.0=\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\Time of flight $=2t=%s$ s \quad 1A' % (sf(Tf / 2), sf(Tf))))

# =====================================================================
# traj — SQ (10)
# =====================================================================
# TQ1 易：頻閃照片（斜拋）
dt, sqm = 0.08, 0.10
ux = 1 * sqm / dt
tt = 3 * dt
uy = g * tt
u0 = math.hypot(ux, uy)
th0 = atand(uy / ux)
spts = [(k, (uy * k * dt - 0.5 * g * (k * dt) ** 2) / sqm) for k in range(7)]
Q.append(sq(T, 1,
    r'圖 1 是一個從地面斜向上射出的小球的頻閃照片，在正方形方格前拍攝，每格邊長 0.10 m，相鄰影像的時間間隔為 0.08 s。第一個影像（左下角）是小球射出的一刻。' + GZ,
    r'Figure 1 is a stroboscopic photograph of a small ball projected obliquely upwards from the ground, taken in front of a grid of squares of side 0.10 m. The time interval between successive images is 0.08 s. The first image (bottom left) shows the ball at the instant of projection. ' + GE,
    [P(2, 3, r'求小球速度的水平分量，並說明照片中哪一個特徵顯示這個分量不變。', r'Find the horizontal component of the velocity of the ball, and state which feature of the photograph shows that this component is constant.',
       r'$u_x=\dfrac{0.10}{0.08}=%s$ m s$^{-1}$ \quad 1A\\相鄰影像的水平間距都相同（1 格）。 \quad 1' % sf(ux), r'$u_x=\dfrac{0.10}{0.08}=%s$ m s$^{-1}$ \quad 1A\\Successive images are equally spaced horizontally (1 square). \quad 1' % sf(ux), '1A+1'),
     P(2, 3, r'小球在射出後多久到達最高點？由此求小球射出時速度的垂直分量。', r'How long after projection does the ball reach its highest point? Hence find the vertical component of its initial velocity.',
       r'第 4 個影像是最高點：$t=3(0.08)=0.24$ s \quad 1A\\$u_y=gt=9.81(0.24)=%s$ m s$^{-1}$ \quad 1A' % sf(uy), r'The 4th image is the highest point: $t=3(0.08)=0.24$ s \quad 1A\\$u_y=gt=9.81(0.24)=%s$ m s$^{-1}$ \quad 1A' % sf(uy), '1A+1A'),
     P(2, 3, r'求小球射出時的速度（大小及方向）。', r'Find the velocity of projection (magnitude and direction).',
       r'$u=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$ \quad 1A\\在水平之上 $\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ \quad 1A' % (sf(ux), sf(uy), sf(u0), sf(uy), sf(ux), sf(th0)),
       r'$u=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$ \quad 1A\\at $\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ above the horizontal \quad 1A' % (sf(ux), sf(uy), sf(u0), sf(uy), sf(ux), sf(th0)), '1A+1A')],
    cap_zh='圖 1', cap_en='Figure 1', fig=strobe_up('zh', spts, 8, 5, 0.7)))

# TQ2 中：v_y–t 圖
v0, ux = 9.81, 4.5
Tt = 2 * v0 / g
Hm = 0.5 * v0 * (Tt / 2)
gq2 = graph('zh', (2.0, 0.25), (-10, 10, 2.5), '$t$ / s', '$v_y$ / m s$^{-1}$', [([(0, v0), (Tt, -v0)], None, None, 'very thick')],
            u=0.42, xe=2, ye=2, notes=[(0.05, v0, '9.81', 'above right')])
Q.append(sq(T, 2,
    r'一個球從水平地面斜向上射出，落回同一地面。圖 1 顯示球的速度的垂直分量 $v_y$（向上為正）與時間 $t$ 的關係。球的速度的水平分量為 4.5 m s$^{-1}$。忽略空氣阻力。',
    r'A ball is projected obliquely upwards from level ground and lands on the same ground. Figure 1 shows how the vertical component $v_y$ (upward positive) of its velocity varies with time $t$. The horizontal component of its velocity is 4.5 m s$^{-1}$. Neglect air resistance.',
    [P(1, 2, r'由圖寫出球到達最高點的時間及飛行時間。', r'From the graph, write down the time at which the ball reaches its highest point and its time of flight.',
       r'1.0 s；2.0 s \quad 1A', r'1.0 s; 2.0 s \quad 1A', '1A'),
     P(2, 3, r'利用線圖求球所達的最大高度。', r'Use the graph to find the maximum height reached by the ball.',
       r'最大高度 $=$ 由 0 至 1.0 s 的線下面積 \quad 1M\\$=\frac12(9.81)(1.0)=%s$ m \quad 1A' % sf(Hm),
       r'Maximum height $=$ area under the graph from 0 to 1.0 s \quad 1M\\$=\frac12(9.81)(1.0)=%s$ m \quad 1A' % sf(Hm), '1M+1A'),
     P(1, 2, r'求球的射程。', r'Find the range of the ball.', r'$R=4.5\times2.0=9.0$ m \quad 1A', r'$R=4.5\times2.0=9.0$ m \quad 1A', '1A'),
     P(2, 3, r'描述球的速度的水平分量 $v_x$ 與時間 $t$ 的線圖，並解釋其形狀。', r'Describe the graph of the horizontal component $v_x$ of the velocity against time $t$, and explain its shape.',
       r'一條水平直線，$v_x=4.5$ m s$^{-1}$，由 $t=0$ 至 2.0 s \quad 1\\因為水平方向不受力，沒有水平加速度。 \quad 1',
       r'A horizontal straight line at $v_x=4.5$ m s$^{-1}$ from $t=0$ to 2.0 s \quad 1\\because there is no horizontal force and hence no horizontal acceleration. \quad 1', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', fig=gq2))

# TQ3 難：路徑圖（高度–水平距離）
h0, xp, dp = 1.80, 2.0, 0.80
tp = math.sqrt(2 * dp / g)
u = xp / tp
tl = math.sqrt(2 * h0 / g)
xl = u * tl
pts = [(x, h0 - g * x * x / (2 * u * u)) for x in [xl * i / 40 for i in range(41)]]
gq3z = graph('zh', (3.5, 0.25), (0, 2.0, 0.25), '水平距離 $x$ / m', '高度 $y$ / m', [(pts, None, None, 'very thick')], u=0.36, xe=2, ye=2)
gq3e = graph('en', (3.5, 0.25), (0, 2.0, 0.25), 'horizontal distance $x$ / m', 'height $y$ / m', [(pts, None, None, 'very thick')], u=0.36, xe=2, ye=2)
Q.append(sq(T, 3,
    r'一個球從高處被水平拋出。圖 1 顯示球的路徑，$y$ 是球離地的高度，$x$ 是球與拋出點的水平距離。' + GZ,
    r'A ball is thrown horizontally from a height. Figure 1 shows its path, where $y$ is the height of the ball above the ground and $x$ is its horizontal distance from the point of projection. ' + GE,
    [P(2, 3, r'由圖讀出球在 $x=2.0$ m 時已下降的距離，並求球由拋出至到達該點所需的時間。', r'From the graph, read the distance fallen by the ball when $x=2.0$ m, and find the time taken to reach that point.',
       r'下降 $=1.80-1.00=0.80$ m \quad 1A\\$0.80=\frac12(9.81)t^2$，$t=%s$ s \quad 1A' % sf(tp),
       r'Distance fallen $=1.80-1.00=0.80$ m \quad 1A\\$0.80=\frac12(9.81)t^2$, $t=%s$ s \quad 1A' % sf(tp), '1A+1A'),
     P(1, 2, r'求球被拋出時的速率。', r'Find the speed at which the ball was thrown.',
       r'$u=\dfrac{2.0}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(tp), sf(u)), r'$u=\dfrac{2.0}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(tp), sf(u)), '1A'),
     P(2, 3, r'不用線圖，利用 $y$ 與 $x$ 的關係，說明為何球落地時 $x=3.0$ m。', r'Without using the graph, use the relation between the distance fallen and $x$ to show that the ball lands at $x=3.0$ m.',
       r'下降距離 $\propto x^2$（因 $x\propto t$，下降 $\propto t^2$） \quad 1\\$x=2.0\sqrt{\dfrac{1.80}{0.80}}=3.0$ m \quad 1',
       r'Distance fallen $\propto x^2$ (since $x\propto t$ and the fall $\propto t^2$) \quad 1\\$x=2.0\sqrt{\dfrac{1.80}{0.80}}=3.0$ m \quad 1', '1+1'),
     P(2, 3, r'若改以兩倍的速率在同一點水平拋出球，當 $x=2.0$ m 時球已下降多少？解釋你的答案。', r'If the ball were thrown horizontally from the same point at twice the speed, how far would it have fallen when $x=2.0$ m? Explain.',
       r'到達 $x=2.0$ m 的時間減半 \quad 1\\下降距離 $\propto t^2$，變為 $\frac14\times0.80=0.20$ m \quad 1A',
       r'The time to reach $x=2.0$ m is halved \quad 1\\the distance fallen $\propto t^2$, so it is $\frac14\times0.80=0.20$ m \quad 1A', '1+1A')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=gq3z, fig_en=gq3e))
assert abs(xl - 3.0) < 1e-9 and abs(h0 - g * 4 / (2 * u * u) - 1.0) < 1e-9

# TQ4 中：數據表 x、y、t
u = 2.5
ts = [0.08, 0.16, 0.24, 0.32, 0.40]
xs = [u * t for t in ts]
ys = [0.5 * g * t * t for t in ts]
ys_s = [sf(y, 3) for y in ys]
ratios = [float(y) / t ** 2 for y, t in zip(ys_s, ts)]
y6 = 0.5 * g * 0.36
rz = [('$t$ / s', [fx(t, 2) for t in ts]), ('$x$ / m', [fx(x, 3) for x in xs]), ('$y$ / m', ys_s)]
Q.append(sq(T, 2,
    r'一名學生用影片分析一個被水平拋出的球。表 1 列出球在不同時間 $t$ 與拋出點的水平距離 $x$，以及已下降的距離 $y$。忽略空氣阻力。',
    r'A student analyses a video of a ball thrown horizontally. Table 1 lists the horizontal distance $x$ from the point of projection and the distance fallen $y$ of the ball at different times $t$. Neglect air resistance.',
    [P(2, 3, r'利用表中數據，說明球在水平方向作勻速運動，並求球被拋出時的速率。', r'Use the data to show that the horizontal motion of the ball is uniform, and find the speed at which the ball was thrown.',
       r'每 0.08 s 的 $x$ 都增加 0.200 m（或 $\dfrac{x}{t}$ 都相同） \quad 1\\$u=\dfrac{0.200}{0.08}=%s$ m s$^{-1}$ \quad 1A' % sf(u, 2),
       r'$x$ increases by 0.200 m every 0.08 s (or $\dfrac{x}{t}$ is constant) \quad 1\\$u=\dfrac{0.200}{0.08}=%s$ m s$^{-1}$ \quad 1A' % sf(u, 2), '1+1A'),
     P(2, 3, r'計算最少三組數據的 $\dfrac{y}{t^2}$，並說明結果顯示甚麼。', r'Calculate $\dfrac{y}{t^2}$ for at least three sets of data and state what the results show.',
       r'例如 %s、%s、%s m s$^{-2}$ \quad 1A\\$\dfrac{y}{t^2}$ 為常數，即 $y\propto t^2$，垂直方向作由靜止開始的勻加速運動。 \quad 1' % (sf(ratios[1]), sf(ratios[3]), sf(ratios[4])),
       r'e.g. %s, %s, %s m s$^{-2}$ \quad 1A\\$\dfrac{y}{t^2}$ is constant, i.e. $y\propto t^2$: uniformly accelerated motion from rest vertically. \quad 1' % (sf(ratios[1]), sf(ratios[3]), sf(ratios[4])), '1A+1'),
     P(1, 2, r'由 (b) 的結果推算重力加速度。', r'Deduce the acceleration due to gravity from the result in (b).',
       r'$g=2\times\dfrac{y}{t^2}=%s$ m s$^{-2}$ \quad 1A' % sf(2 * ratios[4]), r'$g=2\times\dfrac{y}{t^2}=%s$ m s$^{-2}$ \quad 1A' % sf(2 * ratios[4]), '1A'),
     P(1, 2, r'預測 $t=0.60$ s 時的 $y$（設球仍在空中）。', r'Predict $y$ at $t=0.60$ s (assuming the ball is still in the air).',
       r'$y=\frac12(9.81)(0.60)^2=%s$ m \quad 1A' % sf(y6), r'$y=\frac12(9.81)(0.60)^2=%s$ m \quad 1A' % sf(y6), '1A')],
    cap_zh='表 1', cap_en='Table 1', fig_zh=table(rz, cw=1.3, hw=1.6), fig_en=table(rz, cw=1.3, hw=1.6)))

# TQ5 易：路徑上三點 P、Q、R
u, th = 12.0, 40
ux, uy = u * cosd(th), u * sind(th)
tq = uy / g
pts5 = path_pts(u, th)
Rr = pts5[-1][0]
Hq = uy * uy / (2 * g)
Q.append(sq(T, 1,
    r'一個球在 P 點從水平地面以 12 m s$^{-1}$ 的速率射出，方向在水平之上 40$^\circ$。Q 是路徑的最高點，R 是落地點（圖 1）。' + GZ,
    r'A ball is projected from point P on level ground at 12 m s$^{-1}$ at 40$^\circ$ above the horizontal. Q is the highest point of its path and R is the landing point (Figure 1). ' + GE,
    [P(1, 2, r'寫出球在 P、Q 和 R 點時加速度的大小和方向。', r'State the magnitude and direction of the acceleration of the ball at P, Q and R.',
       r'三點都是 9.81 m s$^{-2}$，鉛垂向下 \quad 1', r'9.81 m s$^{-2}$ vertically downward at all three points \quad 1', '1'),
     P(2, 3, r'比較球在 P 點和 R 點的速率，並解釋你的答案。', r'Compare the speeds of the ball at P and at R, and explain your answer.',
       r'速率相同 \quad 1\\P 和 R 在同一高度，由能量守恆，動能相同（或：$v_x$ 不變，$v_y$ 大小相同、方向相反）。 \quad 1',
       r'The speeds are equal \quad 1\\P and R are at the same height, so by conservation of energy the KE is the same (or: $v_x$ is unchanged and $v_y$ has the same magnitude but opposite direction). \quad 1', '1+1'),
     P(1, 2, r'求球在 Q 點的速率。', r'Find the speed of the ball at Q.',
       r'$v=12\cos40^\circ=%s$ m s$^{-1}$ \quad 1A' % sf(ux), r'$v=12\cos40^\circ=%s$ m s$^{-1}$ \quad 1A' % sf(ux), '1A'),
     P(1, 2, r'求球由 P 點至 Q 點所需的時間。', r'Find the time taken for the ball to travel from P to Q.',
       r'$t=\dfrac{12\sin40^\circ}{9.81}=%s$ s \quad 1A' % sf(tq), r'$t=\dfrac{12\sin40^\circ}{9.81}=%s$ s \quad 1A' % sf(tq), '1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, th, vlab='12 ' + MS, alab=r'40$^\circ$', s=0.5,
           pts=[(Rr / 2, Hq, 'Q', 'above'), (Rr, 0, 'R', 'above right')],
           extra=r'\node[below left,inner sep=2pt] at (0,0) {P};')))

# TQ6 中：描述 v_x–t、v_y–t 圖
u, th = 15.0, 53
ux, uy = u * cosd(th), u * sind(th)
Tf = 2 * uy / g
vy1 = uy - g * 1.0
v1 = math.hypot(ux, vy1)
Q.append(sq(T, 2,
    r'一個球從水平地面以 15 m s$^{-1}$ 的速率射出，方向在水平之上 53$^\circ$，落回同一地面。取向上為正。' + GZ,
    r'A ball is projected from level ground at 15 m s$^{-1}$ at 53$^\circ$ above the horizontal and lands on the same ground. Take upward as positive. ' + GE,
    [P(2, 3, r'求球的飛行時間。', r'Find the time of flight of the ball.',
       r'$u_y=15\sin53^\circ=%s$ m s$^{-1}$ \quad 1M\\$T=\dfrac{2u_y}{g}=%s$ s \quad 1A' % (sf(uy), sf(Tf)),
       r'$u_y=15\sin53^\circ=%s$ m s$^{-1}$ \quad 1M\\$T=\dfrac{2u_y}{g}=%s$ s \quad 1A' % (sf(uy), sf(Tf)), '1M+1A'),
     P(2, 3, r'描述由射出至落地期間，球的 $v_x$–$t$ 圖和 $v_y$–$t$ 圖的形狀，並寫出各線圖的起點和終點數值。', r'Describe the shapes of the $v_x$–$t$ and $v_y$–$t$ graphs of the ball from projection to landing, giving the values at the start and the end of each graph.',
       r'$v_x$–$t$：水平直線，$v_x=%s$ m s$^{-1}$ \quad 1\\$v_y$–$t$：斜率 $-9.81$ m s$^{-2}$ 的直線，由 $+%s$ 減至 $-%s$ m s$^{-1}$（$t=%s$ s） \quad 1' % (sf(ux), sf(uy), sf(uy), sf(Tf)),
       r'$v_x$–$t$: horizontal line at $v_x=%s$ m s$^{-1}$ \quad 1\\$v_y$–$t$: straight line of slope $-9.81$ m s$^{-2}$, from $+%s$ to $-%s$ m s$^{-1}$ (at $t=%s$ s) \quad 1' % (sf(ux), sf(uy), sf(uy), sf(Tf)), '1+1'),
     P(2, 3, r'求球在 $t=1.0$ s 時的速率。', r'Find the speed of the ball at $t=1.0$ s.',
       r'$v_y=%s-9.81(1.0)=%s$ m s$^{-1}$ \quad 1M\\$v=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(uy), sf(vy1), sf(ux), sf(vy1), sf(v1)),
       r'$v_y=%s-9.81(1.0)=%s$ m s$^{-1}$ \quad 1M\\$v=\sqrt{%s^2+%s^2}=%s$ m s$^{-1}$ \quad 1A' % (sf(uy), sf(vy1), sf(ux), sf(vy1), sf(v1)), '1M+1A')]))

# TQ7 難：軌跡方程
u, th, x8 = 14.0, 45, 8.0
k = g / (2 * u * u * cosd(th) ** 2)
y8 = x8 * tand(th) - k * x8 * x8
y8r = x8 - float(sf(k)) * x8 * x8  # 用題中三位有效數字的係數
R = u * u / g
x2 = R - x8
Q.append(sq(T, 3,
    r'一個球從水平地面上的原點以 14 m s$^{-1}$ 的速率射出，方向在水平之上 45$^\circ$。以 $x$ 和 $y$ 分別表示球在時間 $t$ 時的水平位移和垂直位移（向上為正）。' + GZ,
    r'A ball is projected from the origin on level ground at 14 m s$^{-1}$ at 45$^\circ$ above the horizontal. Let $x$ and $y$ be the horizontal and vertical displacements (upward positive) of the ball at time $t$. ' + GE,
    [P(1, 2, r'以 $t$ 寫出 $x$ 和 $y$ 的表達式。', r'Write down expressions for $x$ and $y$ in terms of $t$.',
       r'$x=(14\cos45^\circ)t$，$y=(14\sin45^\circ)t-\frac12(9.81)t^2$ \quad 1A',
       r'$x=(14\cos45^\circ)t$, $y=(14\sin45^\circ)t-\frac12(9.81)t^2$ \quad 1A', '1A'),
     P(2, 3, r'消去 $t$，證明路徑的方程為 $y=x-%s\,x^2$（係數取三位有效數字）。' % sf(k), r'By eliminating $t$, show that the equation of the path is $y=x-%s\,x^2$ (coefficient to 3 significant figures).' % sf(k),
       r'$t=\dfrac{x}{14\cos45^\circ}$ 代入 $y$ \quad 1M\\$y=x\tan45^\circ-\dfrac{9.81}{2(14)^2\cos^245^\circ}x^2=x-%s\,x^2$ \quad 1' % sf(k),
       r'Substitute $t=\dfrac{x}{14\cos45^\circ}$ into $y$ \quad 1M\\$y=x\tan45^\circ-\dfrac{9.81}{2(14)^2\cos^245^\circ}x^2=x-%s\,x^2$ \quad 1' % sf(k), '1M+1'),
     P(1, 2, r'求球在 $x=8.0$ m 時的高度。', r'Find the height of the ball at $x=8.0$ m.',
       r'$y=8.0-%s(8.0)^2=%s$ m（接受 %s m） \quad 1A' % (sf(k), sf(y8r), sf(y8)), r'$y=8.0-%s(8.0)^2=%s$ m (accept %s m) \quad 1A' % (sf(k), sf(y8r), sf(y8)), '1A'),
     P(2, 3, r'求球在另一個甚麼水平位移時也處於 (c) 的高度，並求球的射程。', r'Find the other horizontal displacement at which the ball is at the height in (c), and find the range of the ball.',
       r'$y=0$：$x=\dfrac{1}{%s}=%s$ m（射程） \quad 1A\\路徑對稱，另一點 $x=%s-8.0=%s$ m \quad 1A' % (sf(k), sf(R), sf(R), sf(x2)),
       r'$y=0$: $x=\dfrac{1}{%s}=%s$ m (range) \quad 1A\\By symmetry the other point is at $x=%s-8.0=%s$ m \quad 1A' % (sf(k), sf(R), sf(R), sf(x2)), '1A+1A')]))

# TQ8 中：高度–時間圖
y0, uy = 1.0, g * 0.80
tp = uy / g
Hm = y0 + uy * uy / (2 * g)
tl = quad(0.5 * g, -uy, -y0)[1]
ptsy = [(tl * i / 40, y0 + uy * tl * i / 40 - 0.5 * g * (tl * i / 40) ** 2) for i in range(41)]
gq8z = graph('zh', (2.0, 0.2), (0, 4.5, 0.5), '$t$ / s', '高度 / m', [(ptsy, None, None, 'very thick')], u=0.42, xe=2, ye=2)
gq8e = graph('en', (2.0, 0.2), (0, 4.5, 0.5), '$t$ / s', 'height / m', [(ptsy, None, None, 'very thick')], u=0.42, xe=2, ye=2)
Q.append(sq(T, 2,
    r'一個球從地面之上 1.0 m 的一點斜向上拋出，最後落在地面。圖 1 顯示球離地的高度與時間 $t$ 的關係。球的速度的水平分量為 5.0 m s$^{-1}$。' + GZ,
    r'A ball is thrown obliquely upwards from a point 1.0 m above the ground and finally lands on the ground. Figure 1 shows how its height above the ground varies with time $t$. The horizontal component of its velocity is 5.0 m s$^{-1}$. ' + GE,
    [P(1, 2, r'由圖寫出球所達的最大高度及到達最大高度的時間。', r'From the graph, write down the maximum height reached by the ball and the time at which it is reached.',
       r'約 %s m；0.80 s \quad 1A' % sf(Hm, 2), r'about %s m; 0.80 s \quad 1A' % sf(Hm, 2), '1A'),
     P(2, 3, r'利用到達最大高度的時間，求球拋出時速度的垂直分量。', r'Using the time to reach the maximum height, find the vertical component of the initial velocity of the ball.',
       r'最高點 $v_y=0$：$u_y=gt$ \quad 1M\\$=9.81(0.80)=%s$ m s$^{-1}$ \quad 1A' % sf(uy), r'At the top $v_y=0$: $u_y=gt$ \quad 1M\\$=9.81(0.80)=%s$ m s$^{-1}$ \quad 1A' % sf(uy), '1M+1A'),
     P(2, 3, r'由圖讀出球落地的時間，並求落地點與拋出點之間的水平距離。', r'Read from the graph the time at which the ball lands, and find the horizontal distance between the landing point and the point of projection.',
       r'約 %s s（接受 1.70–1.74 s） \quad 1A\\$x=5.0\times%s=%s$ m（接受 8.50–8.70 m） \quad 1A' % (sf(tl), sf(tl), sf(5 * float(sf(tl)))),
       r'about %s s (accept 1.70–1.74 s) \quad 1A\\$x=5.0\times%s=%s$ m (accept 8.50–8.70 m) \quad 1A' % (sf(tl), sf(tl), sf(5 * float(sf(tl)))), '1A+1A'),
     P(1, 2, r'解釋為何這線圖不是直線。', r'Explain why this graph is not a straight line.',
       r'線圖的斜率是速度的垂直分量，它因重力而不斷改變（勻加速），所以線圖是曲線（拋物線）。 \quad 1',
       r'The slope of the graph is the vertical component of velocity, which keeps changing due to gravity (uniform acceleration), so the graph is a curve (parabola). \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=gq8z, fig_en=gq8e))

# TQ9 中：水柱，y 對 x^2
u = 2.5
xs = [0.20, 0.40, 0.60, 0.80]
ys = [g * x * x / (2 * u * u) for x in xs]
ys_s = [fx(y, 3) for y in ys]
rat = [float(y) / x ** 2 for y, x in zip(ys_s, xs)]
kk = sum(rat) / 4
uu = math.sqrt(g / (2 * kk))
rz = [('$x$ / m', [fx(x, 2) for x in xs]), ('$y$ / m', ys_s)]
Q.append(sq(T, 2,
    r'水從一條水平水管的管口射出。一名學生量度水柱在管口之下的下降距離 $y$ 與管口的水平距離 $x$ 的關係，結果記錄在表 1 中。視水點為只受重力作用的質點。' + GZ,
    r'Water emerges from the end of a horizontal pipe. A student measures the distance $y$ the water jet has fallen below the end of the pipe at different horizontal distances $x$ from it. The results are recorded in Table 1. Treat each water drop as a particle acted on by gravity only. ' + GE,
    [P(2, 3, r'以水離開管口的速率 $u$ 表示，證明 $y=\dfrac{g}{2u^2}x^2$。', r'In terms of the speed $u$ of the water leaving the pipe, show that $y=\dfrac{g}{2u^2}x^2$.',
       r'$x=ut$，$y=\frac12gt^2$ \quad 1\\代入 $t=\dfrac{x}{u}$：$y=\dfrac{g}{2u^2}x^2$ \quad 1',
       r'$x=ut$, $y=\frac12gt^2$ \quad 1\\Substituting $t=\dfrac{x}{u}$: $y=\dfrac{g}{2u^2}x^2$ \quad 1', '1+1'),
     P(2, 3, r'計算每組數據的 $\dfrac{y}{x^2}$，並說明結果是否與 (a) 的關係相符。', r'Calculate $\dfrac{y}{x^2}$ for each set of data and state whether the results agree with the relation in (a).',
       r'%s、%s、%s、%s m$^{-1}$ \quad 1A\\$\dfrac{y}{x^2}$ 大致不變，即 $y\propto x^2$，與 (a) 相符。 \quad 1' % tuple(fx(r, 3) for r in rat),
       r'%s, %s, %s, %s m$^{-1}$ \quad 1A\\$\dfrac{y}{x^2}$ is about constant, i.e. $y\propto x^2$, agreeing with (a). \quad 1' % tuple(fx(r, 3) for r in rat), '1A+1'),
     P(2, 3, r'求 $u$。', r'Find $u$.',
       r'$\dfrac{g}{2u^2}=%s$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % (sf(kk), sf(uu)), r'$\dfrac{g}{2u^2}=%s$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % (sf(kk), sf(uu)), '1M+1A')],
    cap_zh='表 1', cap_en='Table 1', fig_zh=table(rz, cw=1.3, hw=1.6), fig_en=table(rz, cw=1.3, hw=1.6)))

# TQ10 易：滾離桌邊
u, h = 2.0, 0.80
t = math.sqrt(2 * h / g)
Q.append(sq(T, 1,
    r'一粒鋼珠以 2.0 m s$^{-1}$ 的速率從高 0.80 m 的實驗桌邊緣水平滾出，落在地上（圖 1）。' + GZ,
    r'A steel ball rolls horizontally off the edge of a laboratory bench 0.80 m high at 2.0 m s$^{-1}$ and lands on the floor (Figure 1). ' + GE,
    [P(1, 2, r'站在地面的觀察者看到鋼珠的路徑是甚麼形狀？', r'What is the shape of the path of the steel ball as seen by an observer standing on the floor?',
       r'拋物線（的一部分） \quad 1', r'(Part of) a parabola \quad 1', '1'),
     P(2, 3, r'寫出鋼珠在空中時的水平加速度和垂直加速度。', r'State the horizontal and vertical accelerations of the steel ball while it is in the air.',
       r'水平加速度 $=0$ \quad 1\\垂直加速度 $=9.81$ m s$^{-2}$ 向下 \quad 1', r'Horizontal acceleration $=0$ \quad 1\\Vertical acceleration $=9.81$ m s$^{-2}$ downward \quad 1', '1+1'),
     P(2, 3, r'求落地點與桌邊正下方之間的距離。', r'Find the distance between the landing point and the point directly below the edge of the bench.',
       r'$0.80=\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\距離 $=2.0\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(u * t)),
       r'$0.80=\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\Distance $=2.0\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(u * t)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(scene, u, 0, h0=h, vlab='2.0 ' + MS, hlab='0.80 m', s=3.0)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('mixed', 'MC'): 17, ('mixed', 'SQ'): 10, ('mixed', 'S'): 7,
            ('vel', 'MC'): 17, ('vel', 'SQ'): 10, ('vel', 'S'): 7,
            ('traj', 'MC'): 16, ('traj', 'SQ'): 10, ('traj', 'S'): 6}
    assert dict(kinds) == want, kinds
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= len(q['parts']) <= 4 and 2 <= tot <= 8, (q['zh'][:30], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, q['zh'][:30]
        for k, v in q.items():
            if isinstance(v, str):
                assert '<br>' not in v and '@' not in v, (k, v[:60])
    d = Counter(q['diff'] for q in Q)
    n = len(Q)
    assert n == 100
    assert 0.25 <= d[1] / n <= 0.35 and 0.45 <= d[2] / n <= 0.55 and 0.15 <= d[3] / n <= 0.25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert min(a.values()) >= 10, a
    nsq = [q for q in Q if q['kind'] == 'SQ']
    assert sum(1 for q in nsq if 'fig' in q or 'fig_zh' in q) * 2 >= len(nsq)
    nfig = sum(1 for q in Q if 'fig' in q or 'fig_zh' in q)
    return {'diff': dict(d), 'ans': dict(a), 'nfig': nfig, 'sqfig': sum(1 for q in nsq if 'fig' in q or 'fig_zh' in q)}


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
