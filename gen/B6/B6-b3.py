# B6 新題 批次 B6-b3：摩擦作功與能量損失（loss）、機械能守恆（cons）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from figlib import thermometer, bulb  # noqa: F401（本批次不需要溫度計／燈泡）

TOPICS = {'loss': {'zh': '摩擦作功與能量損失', 'en': 'Work against friction and energy loss'},
          'cons': {'zh': '機械能守恆', 'en': 'Conservation of mechanical energy'}}
g = 9.81
rad = math.radians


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
    """科學記數 a\\times10^{b}（不含 $），四捨五入。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


MS = r'm s$^{-1}$'
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARR = '-{Stealth[length=2.6mm]}'
DIM = '{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}'
LAB = {'zh': {'ground': '地面', 'rough': '粗糙', 'smooth': '光滑', 'snow': '雪地', 'road': '路面', 'motion': '運動方向',
              'floor': '地板', 'gate': '光閘', 'timer': '計時器', 'nail': '釘 N', 'bench': '光滑工作檯', 'pulley': '滑輪',
              'trolley': '小車', 'rest': '停下', 'rough_part': '粗糙部分', 'smooth_part': '光滑部分'},
       'en': {'ground': 'ground', 'rough': 'rough', 'smooth': 'smooth', 'snow': 'snow', 'road': 'road', 'motion': 'direction of motion',
              'floor': 'floor', 'gate': 'light gate', 'timer': 'timer', 'nail': 'nail N', 'bench': 'smooth bench', 'pulley': 'pulley',
              'trolley': 'trolley', 'rest': 'stops', 'rough_part': 'rough section', 'smooth_part': 'smooth'}}


def arrow(x1, y1, x2, y2, opt='very thick'):
    return r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, ARR, x1, y1, x2, y2)


def ground(x1, x2, y=0.0, lab=None, lx=None):
    b = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.15
    while x < x2 - 0.05:
        b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.18, y - 0.18)
        x += 0.32
    if lab:
        b += r'\node[below,font=\footnotesize] at (%.2f,%.2f) {%s};' % (lx if lx is not None else (x1 + x2) / 2, y - 0.2, lab)
    return b


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (DIM, x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.3) (%.3f,%.3f) -- ++(0,0.3);' % (x1, y - 0.15, x2, y - 0.15))


def dimv(x, y1, y2, lab, pos='right'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (DIM, x, y1, x, y2, pos, lab)


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tab(rows, colfmt=None):
    n = len(rows[0])
    cf = colfmt or '|' + 'c|' * n
    body = r' \\ \hline '.join(' & '.join(r) for r in rows)
    return r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{%s}\hline %s \\ \hline\end{tabular}}' % (cf, body)


def tabs(rz, re_):
    return {'fig_zh': tab(rz), 'fig_en': tab(re_)}


def box(x, y, w, h, lab=''):
    return r'\draw[thick,fill=gray!20] (%.2f,%.2f) rectangle (%.2f,%.2f); \node at (%.2f,%.2f) {%s};' % (
        x, y, x + w, y + h, x + w / 2, y + h / 2, lab)


def push_fig(L, flab, mlab='', dlab=None, fric=None, surf='floor', vel=True):
    """水平推箱：力在左方推。dlab：移動距離。fric：摩擦力標籤。"""
    b = PIC + ground(-0.2, 7.0, 0, LAB[L][surf], 6.2)
    b += box(1.6, 0, 1.6, 1.0, mlab)
    b += arrow(0.0, 0.5, 1.6, 0.5) + r'\node[above,inner sep=3pt] at (0.8,0.5) {%s};' % flab
    if fric:
        b += arrow(2.4, 0.06, 1.0, 0.06, 'thick') + r'\node[below,inner sep=2pt,font=\footnotesize] at (1.25,-0.05) {%s};' % fric
    if vel:
        b += arrow(3.5, 1.3, 4.7, 1.3, 'thick') + r'\node[right,font=\footnotesize] at (4.7,1.3) {%s};' % LAB[L]['motion']
    if dlab:
        b += r'\draw[dashed] (3.6,0) rectangle (5.2,1.0);'
        b += dimh(1.6, 3.6, -0.75, dlab)
    return b + END


def pull_fig(L, ang, flab, mlab='', dlab=None):
    """拉帶與水平成 ang 拉行李箱。"""
    b = PIC + ground(0.2, 7.0, 0, LAB[L]['floor'], 6.3)
    b += r'\draw[thick,fill=gray!20,rounded corners=2pt] (1.4,0.12) rectangle (3.2,1.35); \node at (2.3,0.74) {%s};' % mlab
    b += r'\draw[thick] (1.75,0.12) circle (0.1) (2.85,0.12) circle (0.1);'
    ax, ay = 3.2, 1.0
    ex, ey = ax + 2.4 * math.cos(rad(ang)), ay + 2.4 * math.sin(rad(ang))
    b += arrow(ax, ay, ex, ey)
    b += r'\draw[dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (ax, ay, ax + 2.0, ay)
    b += r'\draw (%.3f,%.3f) arc[start angle=0,end angle=%.1f,radius=0.9];' % (ax + 0.9, ay, ang)
    mx, my = ax + 1.25 * math.cos(rad(ang / 2)), ay + 1.25 * math.sin(rad(ang / 2))
    b += r'\node at (%.3f,%.3f) {$%s^\circ$};' % (mx, my, sf(ang, 2))
    b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (ex, ey, flab)
    if dlab:
        b += dimh(1.4, 5.6, -0.75, dlab)
    return b + END


def incline_fig(L, ang, blab='', frac=0.45, motion=None, len_lab=None, h_lab=None, force=None, W=5.6, ang_lab=True,
                start=None, end=None):
    """斜面由 (0,0) 升至 (W,H)。motion：'up'／'down'。force：沿斜面向上的推/拉力標籤。
    start/end：沿斜面標出兩點 (frac, 標籤)。"""
    a = rad(ang)
    H = W * math.tan(a)
    b = PIC + r'\draw[thick,fill=gray!8] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (W, W, H)
    b += ground(-0.6, W + 0.9, 0)
    if ang_lab:
        b += r'\draw (1.0,0) arc[start angle=0,end angle=%.1f,radius=1.0];' % ang
        b += r'\node at (%.3f,%.3f) {$%s^\circ$};' % (1.45 * math.cos(a / 2), 1.45 * math.sin(a / 2), sf(ang, 2))
    L_ = W / math.cos(a)
    if blab is not None:
        s0 = frac * L_
        bx, by = s0 * math.cos(a), s0 * math.sin(a)
        b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\draw[thick,fill=gray!30] (-0.75,0) rectangle (0.75,0.6); \node[font=\footnotesize] at (0,0.3) {%s};\end{scope}' % (bx, by, ang, blab)
        nx, ny = -math.sin(a), math.cos(a)
        if motion:
            d = 1 if motion == 'up' else -1
            cx, cy = bx + 1.05 * nx, by + 1.05 * ny
            ux, uy = math.cos(a) * d, math.sin(a) * d
            b += arrow(cx - 0.55 * ux, cy - 0.55 * uy, cx + 0.55 * ux, cy + 0.55 * uy, 'thick')
        if force:
            fx0, fy0 = bx + 0.45 * math.cos(a) + 0.3 * nx, by + 0.45 * math.sin(a) + 0.3 * ny
            b += arrow(fx0, fy0, fx0 + 1.3 * math.cos(a), fy0 + 1.3 * math.sin(a))
            b += r'\node[below right,inner sep=1pt] at (%.3f,%.3f) {%s};' % (fx0 + 1.3 * math.cos(a), fy0 + 1.3 * math.sin(a), force)
    if len_lab:
        nx, ny = -math.sin(a), math.cos(a)
        o = 1.9 if blab is not None and motion else 0.55
        p1 = (o * nx, o * ny)
        p2 = (W + o * nx, H + o * ny)
        b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above left,inner sep=1pt] {%s};' % (DIM, p1[0], p1[1], p2[0], p2[1], len_lab)
        b += r'\draw[gray] (0,0) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (p1[0] * 1.12, p1[1] * 1.12, W, H, W + (p2[0] - W) * 1.12, H + (p2[1] - H) * 1.12)
    if h_lab:
        b += dimv(W + 0.45, 0, H, h_lab)
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (W, H, W + 0.6, H)
    return b + END


def incline_pts(L, ang, pts, h_lab=None, W=5.6, rough=False):
    """斜面上標出點：pts = [(frac, 標籤)]（frac 由底量起）。"""
    a = rad(ang)
    H = W * math.tan(a)
    b = PIC + r'\draw[thick,fill=gray!8] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (W, W, H)
    b += ground(-0.6, W + 0.9, 0)
    b += r'\draw (1.0,0) arc[start angle=0,end angle=%.1f,radius=1.0];' % ang
    b += r'\node at (%.3f,%.3f) {$%s^\circ$};' % (1.45 * math.cos(a / 2), 1.45 * math.sin(a / 2), sf(ang, 2))
    for fr, lab in pts:
        x, y = fr * W, fr * H
        b += r'\fill (%.3f,%.3f) circle (1.8pt); \node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y, x, y, lab)
    if h_lab:
        b += dimv(W + 0.45, 0, H, h_lab)
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (W, H, W + 0.6, H)
    return b + END


def track_fig(L, path, pts, ref=0.0, rough=None, xr=None, ball=None, hdims=True, gl=None):
    """光滑曲線路軌。path：[(x,y)] 平滑曲線座標（y=0 為地面）。
    pts：[(標籤, x, y, 標籤位置, 高度文字或 None, 高度箭咀 x 偏移)]。rough：(x1,x2) 粗糙水平段。"""
    xs = [p[0] for p in path]
    x1, x2 = min(xs) - 0.4, max(xs) + 0.4
    if xr:
        x1, x2 = xr
    b = PIC + ground(x1, x2, 0, gl)
    runs, cur = [], [path[0]]
    for p, q in zip(path, path[1:]):
        if abs(p[1] - q[1]) < 1e-9 and abs(q[0] - p[0]) > 0.6:
            if len(cur) > 1:
                runs.append(('s', cur))
            runs.append(('l', [p, q]))
            cur = [q]
        else:
            cur.append(q)
    if len(cur) > 1:
        runs.append(('s', cur))
    for typ, pts_ in runs:
        if typ == 'l' or len(pts_) == 2:
            b += r'\draw[very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (pts_[0][0], pts_[0][1], pts_[-1][0], pts_[-1][1])
        else:
            b += r'\draw[very thick] plot[smooth,tension=0.55] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % p for p in pts_)
    if rough:
        r1, r2 = rough
        b += r'\fill[gray!35] (%.3f,0) rectangle (%.3f,0.12);' % (r1, r2)
        xx = r1 + 0.08
        while xx < r2 - 0.02:
            b += r'\draw[thin] (%.3f,0.12) -- (%.3f,0.0);' % (xx, xx - 0.1)
            xx += 0.14
    for lab, x, y, pos, hl, dx in pts:
        b += r'\fill (%.3f,%.3f) circle (1.8pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)
        if hl and hdims and y > 0.05:
            b += r'\draw[gray,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x + dx, y)
            b += dimv(x + dx, 0, y, hl, 'right' if dx >= 0 else 'left')
    if ball:
        bx, by = ball
        b += r'\draw[fill=gray!50] (%.3f,%.3f) circle (0.15);' % (bx, by + 0.15)
    return b + END


def pend_fig(L, ang, hl=None, labs=('A', 'B', 'C'), nail=None, nlab=None, Lr=3.2, ang_lab=None, strlab=None, right=True):
    """單擺：懸點 (0,0)，擺長 Lr（圖中）。A 在左邊與豎直成 ang。nail：釘在懸點下方的比例。"""
    a = rad(ang)
    b = PIC + r'\draw[thick] (-1.6,0) -- (1.6,0);' + ''.join(r'\draw[gray] (%.2f,0) -- (%.2f,0.22);' % (x / 100, x / 100 + 0.2) for x in range(-150, 150, 30))
    Ax, Ay = -Lr * math.sin(a), -Lr * math.cos(a)
    Bx, By = 0, -Lr
    b += r'\draw[dashed] (0,0) -- (0,%.3f);' % (-Lr - 0.2)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (Ax, Ay)
    b += r'\draw[fill=gray!50] (%.3f,%.3f) circle (0.14); \node[above left,inner sep=5pt] at (%.3f,%.3f) {%s};' % (Ax, Ay, Ax, Ay + 0.05, labs[0])
    b += r'\draw[fill=white] (0,%.3f) circle (0.14); \node[below,inner sep=4pt] at (0,%.3f) {%s};' % (By, By - 0.1, labs[1])
    if ang_lab:
        b += r'\draw (0,-0.8) arc[start angle=-90,end angle=%.1f,radius=0.8];' % (-90 - ang)
        b += r'\node at (%.3f,%.3f) {%s};' % (-1.15 * math.sin(a / 2), -1.15 * math.cos(a / 2), ang_lab)
    if strlab:
        b += r'\node[above left,inner sep=1pt] at (%.3f,%.3f) {%s};' % (Ax / 2 - 0.05, Ay / 2, strlab)
    if nail:
        ny = -Lr * nail
        b += r'\fill (0,%.3f) circle (2.2pt); \node[right,inner sep=3pt] at (0.05,%.3f) {%s};' % (ny, ny, nlab or LAB[L]['nail'])
    elif labs[2] and right:
        Cx = Lr * math.sin(a)
        b += r'\draw[thick,densely dashed] (0,0) -- (%.3f,%.3f);' % (Cx, Ay)
        b += r'\draw[densely dashed,fill=white] (%.3f,%.3f) circle (0.14); \node[right,inner sep=4pt] at (%.3f,%.3f) {%s};' % (Cx, Ay, Cx + 0.08, Ay, labs[2])
    if hl:
        b += r'\draw[gray,dashed] (%.3f,%.3f) -- (%.3f,%.3f) (0.15,%.3f) -- (%.3f,%.3f);' % (Ax, Ay, Ax - 1.0, Ay, By, Ax - 1.0, By)
        b += dimv(Ax - 0.85, By, Ay, hl, 'left')
    return b + END


def graph_fig(L, pts, xmax, ymax, nx, ny, xlab, ylab, xt, yt, u=0.5):
    """方格線圖：nx×ny 格，每格 u cm（正方形）。xt/yt：每隔多少格標一個數值，xt=(格數, 數值步長)。"""
    W, H = nx * u, ny * u
    b = PIC + r'\draw[gray!45,step=%.2f] (0,0) grid (%.3f,%.3f);' % (u, W, H)
    b += r'\draw[thick,-{Stealth[length=2.2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.4, xlab)
    b += r'\draw[thick,-{Stealth[length=2.2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.4, ylab)
    k, st = xt
    i = 0
    while i <= nx:
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * u, sf(i // k * st, 2) if i else '0')
        i += k
    k2, st2 = yt
    j = k2
    while j <= ny:
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * u, ('%g' % (j // k2 * st2)))
        j += k2
    sx, sy = W / xmax, H / ymax
    b += r'\draw[very thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in pts)
    return b + END


def pulley_fig(L, m1, m2, hl=None):
    """光滑檯面上的小車 m1，以輕繩繞過檯邊滑輪連着懸掛的 m2。"""
    b = PIC + r'\draw[thick,fill=gray!10] (0,0) rectangle (5.0,-0.25);'
    b += r'\node[below,font=\footnotesize] at (2.2,-0.25) {%s};' % LAB[L]['bench']
    b += r'\draw[thick,fill=gray!25] (1.0,0.1) rectangle (2.6,0.9); \node at (1.8,0.5) {%s};' % m1
    b += r'\draw[thick] (1.3,0.1) circle (0.1) (2.3,0.1) circle (0.1);'
    b += r'\draw[thick] (4.75,-0.25) -- (5.15,0.35); \draw[thick,fill=white] (5.15,0.35) circle (0.3); \fill (5.15,0.35) circle (1.2pt);'
    b += r'\draw (2.6,0.65) -- (5.15,0.65); \draw (5.45,0.35) -- (5.45,-1.4);'
    b += r'\draw[thick,fill=gray!40] (4.8,-1.4) rectangle (6.1,-2.1); \node at (5.45,-1.75) {%s};' % m2
    if hl:
        b += ground(4.4, 7.0, -3.4, LAB[L]['ground'], 5.2)
        b += r'\draw[gray,dashed] (6.1,-2.1) -- (6.7,-2.1);' + dimv(6.55, -3.4, -2.1, hl)
    b += r'\node[above,font=\footnotesize] at (5.15,0.68) {%s};' % LAB[L]['pulley']
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
_rng = random.Random(6603)
LETTERS = list('ABCD' * 13)[:50]
_rng.shuffle(LETTERS)
_li = [0]


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = LETTERS[_li[0]]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    wl = [x for x in 'ABCD' if x != letter]
    for i in range(3):
        why_zh = why_zh.replace('<W%d>' % i, wl[i])
        why_en = why_en.replace('<W%d>' % i, wl[i])
    why_zh = why_zh.replace('<C>', letter)
    why_en = why_en.replace('<C>', letter)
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


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def U(x, unit, n=3):
    return '%s %s' % (sf(x, n), unit)


F1 = {'cap_zh': '圖 1', 'cap_en': 'Figure 1'}
Q = []
NUM = {}   # 數值重算用

# ======================================================================
# loss MC（33）
# ======================================================================
# 1
f1, d1 = 35, 6.0
NUM['m1'] = f1 * d1
Q.append(mc('loss', 1,
    r'一名工人用水平力推一個木箱，使它在粗糙水平地面上以勻速移動 6.0 m。地面對木箱的摩擦力為 35 N。在這段時間內，有多少能量因摩擦而轉為內能？',
    r'A worker pushes a wooden crate with a horizontal force so that it moves 6.0 m at constant speed across a rough horizontal floor. The frictional force on the crate is 35 N. How much energy is converted into internal energy by friction during this time?',
    U(f1 * d1, 'J'), ['0 J', '41 J', U(f1 / d1, 'J')],
    r'轉為內能的能量 $=$ 克服摩擦所作的功 $=fs=35\times6.0=%s$ J，選 <C>。<W0> 以為勻速時沒有能量轉換；<W1> 把力和距離相加；<W2> 把力除以距離。' % sf(f1 * d1),
    r'Energy converted $=$ work done against friction $=fs=35\times6.0=%s$ J, so <C>. <W0> assumes no energy change at constant speed; <W1> adds force and distance; <W2> divides force by distance.' % sf(f1 * d1)))

# 2
KE2, d2 = 180, 12
Q.append(mc('loss', 1,
    r'一架雪橇在水平雪地上滑行，最初的動能為 180 J，滑行 12 m 後停下。雪地對雪橇的平均摩擦力是多少？',
    r'A sledge slides on horizontal snow with an initial kinetic energy of 180 J. It stops after sliding 12 m. What is the average frictional force exerted by the snow on the sledge?',
    U(KE2 / d2, 'N'), [U(KE2 / d2 / 2, 'N'), U(d2 / KE2, 'N'), U(KE2 * d2, 'N')],
    r'所有動能都用來克服摩擦：$fs=\text{KE}$，$f=\dfrac{180}{12}=%s$ N，選 <C>。<W0> 多除了 2；<W1> 把距離除以能量；<W2> 把能量乘距離。' % sf(KE2 / d2),
    r'All the KE is used to do work against friction: $fs=\text{KE}$, $f=\dfrac{180}{12}=%s$ N, so <C>. <W0> divides by 2 again; <W1> divides distance by energy; <W2> multiplies energy by distance.' % sf(KE2 / d2)))

# 3
Q.append(mc('loss', 1,
    r'一本書被推一下後，在粗糙的水平桌面上滑行，最後停下。以下哪一項最能描述書滑行期間的能量轉換？',
    r'A book is given a push and slides across a rough horizontal table until it stops. Which of the following best describes the energy conversion while the book is sliding?',
    ('動能轉為書和桌面的內能', 'Kinetic energy is converted into internal energy of the book and the table.'),
    [('動能轉為書的重力勢能', 'Kinetic energy is converted into gravitational potential energy of the book.'),
     ('動能消失，總能量減少', 'The kinetic energy disappears and the total energy decreases.'),
     ('書和桌面的內能轉為動能', 'Internal energy of the book and the table is converted into kinetic energy.')],
    r'摩擦力對書作負功，書的動能轉為書和桌面（及周圍空氣）的內能，兩者溫度略升，選 <C>。書的高度不變，重力勢能不變（<W0> 錯）；能量守恆，總能量不變（<W1> 錯）；<W2> 方向倒轉。',
    r'Friction does negative work on the book; its KE becomes internal energy of the book and the table (and the air), which warm up slightly, so <C>. The height is unchanged so PE is unchanged (<W0> wrong); energy is conserved, so the total does not decrease (<W1> wrong); <W2> reverses the direction.'))

# 4
m4, u4, s4 = 1000, 20, 40
F4 = 0.5 * m4 * u4 ** 2 / s4
NUM['m4'] = F4
Q.append(mc('loss', 1,
    r'一輛質量為 1000 kg 的汽車以 20 m s$^{-1}$ 在水平路上行駛。司機剎車後，汽車在 40 m 內停下。剎車期間作用於汽車的平均阻力是多少？',
    r'A car of mass 1000 kg travels at 20 m s$^{-1}$ on a level road. After the driver brakes, the car stops within 40 m. What is the average resistive force on the car during braking?',
    U(F4, 'N'), [U(m4 * u4 / s4, 'N'), U(m4 * u4 ** 2 / s4, 'N'), U(0.5 * m4 * u4 / s4, 'N')],
    r'$\text{KE}=\frac12(1000)(20)^2=2.0\times10^{5}$ J；$F=\dfrac{2.0\times10^{5}}{40}=%s$ N，選 <C>。<W0> 用了 $mv$ 而不是 $\frac12mv^2$；<W1> 漏了 $\frac12$；<W2> 用了 $\frac12mv$。' % sf(F4),
    r'$\text{KE}=\frac12(1000)(20)^2=2.0\times10^{5}$ J; $F=\dfrac{2.0\times10^{5}}{40}=%s$ N, so <C>. <W0> uses $mv$ instead of $\frac12mv^2$; <W1> omits the $\frac12$; <W2> uses $\frac12mv$.' % sf(F4)))

# 5
Q.append(mc('loss', 2,
    r'一輛單車以速率 $v$ 行駛，剎車後在距離 $d$ 內停下。若單車改以速率 $\frac12v$ 行駛，並以相同的平均剎車力剎車，它的剎車距離是多少？',
    r'A bicycle travelling at speed $v$ stops within a distance $d$ after braking. If the bicycle travels at speed $\frac12v$ instead and is braked with the same average braking force, what is its braking distance?',
    r'$\frac14d$', [r'$\frac12d$', r'$d$', r'$2d$'],
    r'$Fd=\frac12mv^2$，剎車距離與 $v^2$ 成正比。速率減半，動能變為 $\frac14$，距離變為 $\frac14d$，選 <C>。<W0> 以為距離與速率成正比；<W1> 以為距離與速率無關；<W2> 方向倒轉。',
    r'$Fd=\frac12mv^2$, so the braking distance is proportional to $v^2$. Halving the speed makes the KE $\frac14$, so the distance is $\frac14d$, so <C>. <W0> assumes distance $\propto$ speed; <W1> assumes distance is independent of speed; <W2> goes the wrong way.'))

# 6
Q.append(mc('loss', 2,
    r'一名工人用一條與斜面平行的繩，把一個木箱沿粗糙斜面以勻速拉上。以下哪些陳述是正確的？\\(1) 拉力所作的功等於木箱所得的重力勢能。\\(2) 拉力所作的功大於木箱所得的重力勢能。\\(3) 克服摩擦所作的功等於拉力所作的功減去木箱所得的重力勢能。',
    r'A worker pulls a wooden crate up a rough slope at constant speed using a rope parallel to the slope. Which of the following statements are correct?\\(1) The work done by the pull equals the gain in gravitational potential energy of the crate.\\(2) The work done by the pull is greater than the gain in gravitational potential energy of the crate.\\(3) The work done against friction equals the work done by the pull minus the gain in gravitational potential energy of the crate.',
    st('23'), [st('1'), st('12'), st('13')],
    r'勻速，動能不變。拉力所作的功 $=$ 重力勢能增加 $+$ 克服摩擦所作的功，所以 (2)、(3) 正確，(1) 錯（漏了摩擦），選 <C>。',
    r'The speed is constant so KE is unchanged. Work by the pull $=$ gain in PE $+$ work against friction, so (2) and (3) are correct and (1) is wrong (it ignores friction), so <C>.'))

# 7
m7, u7, f7 = 80, 6.0, 40
d7 = 0.5 * m7 * u7 ** 2 / f7
NUM['m7'] = d7
Q.append(mc('loss', 1,
    r'一名騎單車者在水平路上以 6.0 m s$^{-1}$ 前進時停止踏單車。騎單車者和單車的總質量為 80 kg，所受的總阻力恆為 40 N。單車停下前再前進多遠？',
    r'A cyclist stops pedalling while moving at 6.0 m s$^{-1}$ on a level road. The total mass of the cyclist and the bicycle is 80 kg and the total resistive force is constant at 40 N. How much farther does the bicycle travel before it stops?',
    U(d7, 'm'), [U(d7 / 2, 'm'), U(2 * d7, 'm'), U(m7 * u7 / f7, 'm')],
    r'$fd=\frac12mv^2$：$d=\dfrac{\frac12(80)(6.0)^2}{40}=%s$ m，選 <C>。<W0> 多除了 2；<W1> 漏了 $\frac12$；<W2> 用了 $mv$。' % sf(d7),
    r'$fd=\frac12mv^2$: $d=\dfrac{\frac12(80)(6.0)^2}{40}=%s$ m, so <C>. <W0> divides by 2 twice; <W1> omits the $\frac12$; <W2> uses $mv$.' % sf(d7)))

# 8
Q.append(mc('loss', 1,
    r'一個木塊在粗糙水平面上滑行 3.0 m，期間所受的摩擦力為 8.0 N。摩擦力對木塊所作的功是多少？',
    r'A block slides 3.0 m along a rough horizontal surface. The frictional force on it is 8.0 N. What is the work done by the frictional force on the block?',
    r'$-24$ J', [r'$+24$ J', '0 J', r'$-2.7$ J'],
    r'摩擦力與位移方向相反，作負功：$W=-fs=-8.0\times3.0=-24$ J，選 <C>。<W0> 忽略了方向；<W1> 以為摩擦力不作功；<W2> 把力除以距離。',
    r'Friction is opposite to the displacement, so it does negative work: $W=-fs=-8.0\times3.0=-24$ J, so <C>. <W0> ignores the direction; <W1> assumes friction does no work; <W2> divides force by distance.'))

# 9
m9, u9, h9 = 0.005, 20, 6.0
E9 = 0.5 * m9 * u9 ** 2 - m9 * g * h9
NUM['m9'] = E9
Q.append(mc('loss', 2,
    r'一名羽毛球員把一個質量為 5.0 g 的羽毛球以 20 m s$^{-1}$ 豎直向上擊出，羽毛球最高升到擊球點以上 6.0 m。羽毛球上升期間因空氣阻力損失了多少能量？' + GZ,
    r'A badminton player hits a shuttlecock of mass 5.0 g vertically upwards at 20 m s$^{-1}$. It rises to a maximum height of 6.0 m above the point where it was hit. How much energy is lost due to air resistance while the shuttlecock rises? ' + GE,
    U(E9, 'J'), [U(m9 * g * h9, 'J'), U(0.5 * m9 * u9 ** 2, 'J'), U(0.5 * m9 * u9 ** 2 + m9 * g * h9, 'J')],
    r'起初動能 $=\frac12(0.005)(20)^2=1.00$ J；最高點勢能增加 $=0.005\times9.81\times6.0=%s$ J；損失 $=1.00-%s=%s$ J，選 <C>。<W0> 只計勢能；<W1> 只計動能；<W2> 把兩者相加。' % (sf(m9 * g * h9), sf(m9 * g * h9), sf(E9)),
    r'Initial KE $=\frac12(0.005)(20)^2=1.00$ J; gain in PE $=0.005\times9.81\times6.0=%s$ J; loss $=1.00-%s=%s$ J, so <C>. <W0> gives the PE only; <W1> the KE only; <W2> adds them.' % (sf(m9 * g * h9), sf(m9 * g * h9), sf(E9))))

# 10
m10, u10, v10 = 4.0, 8.0, 6.0
E10 = 0.5 * m10 * (u10 ** 2 - v10 ** 2)
NUM['m10'] = E10
Q.append(mc('loss', 1,
    r'一個質量為 4.0 kg 的保齡球沿球道滾動，速率由 8.0 m s$^{-1}$ 減至 6.0 m s$^{-1}$。期間損失了多少機械能？',
    r'A bowling ball of mass 4.0 kg rolls along a lane and its speed decreases from 8.0 m s$^{-1}$ to 6.0 m s$^{-1}$. How much mechanical energy is lost during this time?',
    U(E10, 'J', 2), [U(0.5 * m10 * (u10 - v10) ** 2, 'J', 2), U(0.5 * m10 * u10 ** 2, 'J', 3), U(m10 * (u10 ** 2 - v10 ** 2), 'J', 3)],
    r'損失 $=\frac12m(u^2-v^2)=\frac12(4.0)(8.0^2-6.0^2)=%s$ J，選 <C>。<W0> 用了 $(u-v)^2$；<W1> 以為保齡球停下；<W2> 漏了 $\frac12$。' % sf(E10, 2),
    r'Loss $=\frac12m(u^2-v^2)=\frac12(4.0)(8.0^2-6.0^2)=%s$ J, so <C>. <W0> uses $(u-v)^2$; <W1> assumes the ball stops; <W2> omits the $\frac12$.' % sf(E10, 2)))

# 11
m11, u11, d11 = 15, 2.0, 5.0
f11 = 0.5 * m11 * u11 ** 2 / d11
NUM['m11'] = f11
Q.append(mc('loss', 1,
    r'一輛質量為 15 kg 的手推車以 2.0 m s$^{-1}$ 被放手後，在水平地面上滾動 5.0 m 後停下。手推車所受的平均阻力是多少？',
    r'A shopping trolley of mass 15 kg is let go at 2.0 m s$^{-1}$. It rolls 5.0 m along level ground before it stops. What is the average resistive force on the trolley?',
    U(f11, 'N', 2), [U(2 * f11, 'N', 2), U(0.5 * u11 ** 2 / d11, 'N', 2), U(0.5 * m11 * u11 ** 2 * d11, 'N', 2)],
    r'$f=\dfrac{\frac12mv^2}{d}=\dfrac{\frac12(15)(2.0)^2}{5.0}=%s$ N，選 <C>。<W0> 漏了 $\frac12$；<W1> 漏了質量；<W2> 把動能乘距離。' % sf(f11, 2),
    r'$f=\dfrac{\frac12mv^2}{d}=\dfrac{\frac12(15)(2.0)^2}{5.0}=%s$ N, so <C>. <W0> omits the $\frac12$; <W1> leaves out the mass; <W2> multiplies KE by distance.' % sf(f11, 2)))

# 12
m12, F12, s12 = 1200, 8400, 18
v12 = math.sqrt(2 * F12 * s12 / m12)
NUM['m12'] = v12
Q.append(mc('loss', 2,
    r'交通警察在一宗意外現場量得一輛汽車的剎車痕長 18 m。汽車的質量為 1200 kg，車輪鎖死滑行時路面對汽車的摩擦力為 8400 N。汽車開始滑行時的速率是多少？',
    r'At the scene of an accident, a traffic police officer measures a skid mark of length 18 m left by a car. The mass of the car is 1200 kg and the frictional force from the road on the car while it skids with locked wheels is 8400 N. What was the speed of the car when it started to skid?',
    U(v12, MS), [U(v12 ** 2, MS), U(math.sqrt(F12 * s12 / m12), MS), U(F12 * s12 / m12, MS)],
    r'$Fs=\frac12mv^2$：$v=\sqrt{\dfrac{2(8400)(18)}{1200}}=%s$ m s$^{-1}$，選 <C>。<W0> 是 $v^2$ 的數值；<W1> 漏了 2；<W2> 漏了 2 又沒有開方。' % sf(v12),
    r'$Fs=\frac12mv^2$: $v=\sqrt{\dfrac{2(8400)(18)}{1200}}=%s$ m s$^{-1}$, so <C>. <W0> is the value of $v^2$; <W1> omits the 2; <W2> omits the 2 and the square root.' % sf(v12)))

# 13
u13, tr13, F13, m13 = 20, 0.60, 7500, 1250
br13 = 0.5 * m13 * u13 ** 2 / F13
tot13 = u13 * tr13 + br13
NUM['m13'] = tot13
Q.append(mc('loss', 3,
    r'一輛質量為 1250 kg 的汽車以 20 m s$^{-1}$ 在水平路上行駛。司機看見前面有障礙物，經過 0.60 s 的反應時間後才剎車。剎車力恆為 7500 N。由司機看見障礙物至汽車停下，汽車共行駛多遠？',
    r'A car of mass 1250 kg travels at 20 m s$^{-1}$ on a level road. The driver sees an obstacle ahead and applies the brakes after a reaction time of 0.60 s. The braking force is constant at 7500 N. How far does the car travel from the moment the driver sees the obstacle until it stops?',
    U(tot13, 'm'), [U(br13, 'm'), U(u13 * tr13 + 2 * br13, 'm'), U(u13 * tr13 / 2 + br13, 'm')],
    r'思考距離 $=20\times0.60=12.0$ m（勻速）；剎車距離 $=\dfrac{\frac12(1250)(20)^2}{7500}=%s$ m；總距離 $=%s$ m，選 <C>。<W0> 漏了思考距離；<W1> 計剎車距離時漏了 $\frac12$；<W2> 把反應時間內當作減速，用了平均速率 10 m s$^{-1}$。' % (sf(br13), sf(tot13)),
    r'Thinking distance $=20\times0.60=12.0$ m (constant speed); braking distance $=\dfrac{\frac12(1250)(20)^2}{7500}=%s$ m; total $=%s$ m, so <C>. <W0> omits the thinking distance; <W1> omits the $\frac12$ in the braking distance; <W2> wrongly uses an average speed of 10 m s$^{-1}$ during the reaction time.' % (sf(br13), sf(tot13))))

# 14
Q.append(mc('loss', 2,
    r'一個木塊在粗糙水平面上滑行，最後停下。圖中的線圖顯示木塊的動能隨它所行距離的變化。木塊所受的摩擦力是多少？',
    r'A block slides along a rough horizontal surface and finally stops. The graph shows how the kinetic energy of the block varies with the distance travelled. What is the frictional force on the block?',
    '8.0 N', ['4.0 N', '0.13 N', '72 N'],
    r'動能–距離線圖斜率的大小 $=$ 摩擦力：$f=\dfrac{24}{3.0}=8.0$ N，選 <C>。<W0> 多除了 2；<W1> 把距離除以能量；<W2> 把能量乘距離。',
    r'The magnitude of the slope of the KE–distance graph equals the friction: $f=\dfrac{24}{3.0}=8.0$ N, so <C>. <W0> divides by 2 again; <W1> divides distance by energy; <W2> multiplies energy by distance.',
    fig_zh=graph_fig('zh', [(0, 24), (3, 0)], 4, 28, 8, 7, '距離 / m', '動能 / J', (2, 1), (1, 4)),
    fig_en=graph_fig('en', [(0, 24), (3, 0)], 4, 28, 8, 7, 'distance / m', 'KE / J', (2, 1), (1, 4))))

# 15
m15, u15, v15, t15 = 0.010, 300, 200, 0.05
F15 = 0.5 * m15 * (u15 ** 2 - v15 ** 2) / t15
NUM['m15'] = F15
Q.append(mc('loss', 2,
    r'一顆質量為 10 g 的子彈以 300 m s$^{-1}$ 射穿一塊厚 5.0 cm 的木板，穿出時速率為 200 m s$^{-1}$。木板對子彈的平均阻力是多少？',
    r'A bullet of mass 10 g travelling at 300 m s$^{-1}$ passes through a wooden plank 5.0 cm thick and emerges at 200 m s$^{-1}$. What is the average resistive force exerted by the plank on the bullet?',
    U(F15, 'N', 2), [U(0.5 * m15 * (u15 - v15) ** 2 / t15, 'N', 2), U(2 * F15, 'N', 2), U(0.5 * m15 * (u15 ** 2 - v15 ** 2) / 5, 'N', 2)],
    r'損失的動能 $=\frac12(0.010)(300^2-200^2)=250$ J；$F=\dfrac{250}{0.050}=%s$ N，選 <C>。<W0> 用了 $(u-v)^2$；<W1> 漏了 $\frac12$；<W2> 沒有把 cm 轉為 m。' % sf(F15, 2),
    r'Loss in KE $=\frac12(0.010)(300^2-200^2)=250$ J; $F=\dfrac{250}{0.050}=%s$ N, so <C>. <W0> uses $(u-v)^2$; <W1> omits the $\frac12$; <W2> does not convert cm to m.' % sf(F15, 2)))

# 16
m16, a16, d16 = 6.0, 25, 2.0
E16 = m16 * g * d16 * math.sin(rad(a16))
NUM['m16'] = E16
Q.append(mc('loss', 2,
    r'一個質量為 6.0 kg 的箱子沿一個與水平成 $25^\circ$ 的粗糙斜面以勻速滑下 2.0 m，如圖所示。在這段時間內，有多少能量因摩擦而轉為內能？' + GZ,
    r'A box of mass 6.0 kg slides 2.0 m down a rough slope inclined at $25^\circ$ to the horizontal at constant speed, as shown. How much energy is converted into internal energy by friction during this time? ' + GE,
    U(E16, 'J'), [U(m16 * g * d16 * math.cos(rad(a16)), 'J'), U(m16 * g * d16, 'J'), '0 J'],
    r'勻速，動能不變，所以損失的勢能全部轉為內能：$mgh=6.0\times9.81\times2.0\sin25^\circ=%s$ J，選 <C>。<W0> 用了 cos；<W1> 把斜面距離當作豎直高度；<W2> 以為勻速時沒有能量轉換。' % sf(E16),
    r'At constant speed the KE is unchanged, so all the PE lost becomes internal energy: $mgh=6.0\times9.81\times2.0\sin25^\circ=%s$ J, so <C>. <W0> uses cos; <W1> treats the distance along the slope as the vertical height; <W2> assumes no energy change at constant speed.' % sf(E16),
    **figs(incline_fig, 25, '6.0 kg', 0.5, 'down', None)))

# 17
Fp17, d17, f17 = 12, 2.0, 4.0
tot17 = Fp17 * d17 / f17
NUM['m17'] = tot17
Q.append(mc('loss', 2,
    r'一名工人用 12 N 的水平力推一個原本靜止的貨板，在粗糙水平地面上推了 2.0 m 後放手。貨板所受的摩擦力恆為 4.0 N。由開始推動至貨板停下，貨板共移動多遠？',
    r'A worker pushes a pallet, initially at rest, with a horizontal force of 12 N across a rough horizontal floor for 2.0 m and then lets go. The frictional force on the pallet is constant at 4.0 N. How far does the pallet move in total from the start until it stops?',
    U(tot17, 'm', 2), [U((Fp17 - f17) * d17 / f17, 'm', 2), U(tot17 + d17, 'm', 2), U(Fp17 / f17, 'm', 2)],
    r'放手時動能 $=(12-4.0)\times2.0=16$ J；之後再滑 $\dfrac{16}{4.0}=4.0$ m；共 $2.0+4.0=6.0$ m（亦即推力的功 $24$ J 全部用來克服摩擦：$24/4.0=6.0$ m），選 <C>。<W0> 只計放手後的距離；<W1> 多加了 2.0 m；<W2> 把力相除。',
    r'KE at release $=(12-4.0)\times2.0=16$ J; it then slides $\dfrac{16}{4.0}=4.0$ m; total $2.0+4.0=6.0$ m (equivalently, all 24 J of work done by the push is used against friction: $24/4.0=6.0$ m), so <C>. <W0> gives only the distance after release; <W1> adds an extra 2.0 m; <W2> just divides the forces.'))

# 18
h18a, h18b = 2.5, 1.6
Q.append(mc('loss', 2,
    r'一個網球由 2.5 m 高處靜止落下，撞地後反彈到 1.6 m 高。不計空氣阻力。網球在撞地時損失了它原有機械能的百分之幾？',
    r'A tennis ball is released from rest at a height of 2.5 m. It hits the ground and rebounds to a height of 1.6 m. Neglect air resistance. What percentage of its original mechanical energy is lost in the impact?',
    r'36\%', [r'64\%', r'20\%', r'56\%'],
    r'機械能與高度成正比：損失 $=\dfrac{2.5-1.6}{2.5}=36\%$，選 <C>。<W0> 是保留的百分比；<W1> 是速率減少的百分比（$1-\sqrt{0.64}$）；<W2> 把 0.9 除以 1.6。',
    r'Mechanical energy $\propto$ height: loss $=\dfrac{2.5-1.6}{2.5}=36\%$, so <C>. <W0> is the percentage kept; <W1> is the percentage drop in speed ($1-\sqrt{0.64}$); <W2> divides 0.9 by 1.6.'))

# 19
Q.append(mc('loss', 2,
    r'一架雪橇由靜止開始，從一個粗糙雪坡的頂部滑到坡底，到達坡底時的速率為 $v$。以下哪些陳述是正確的？\\(1) 雪橇損失的重力勢能大於它所得的動能。\\(2) 若雪坡是光滑的，雪橇到達坡底時的速率會大於 $v$。\\(3) 因摩擦損失的能量與雪坡的長度無關。',
    r'A sledge starts from rest at the top of a rough snow slope and slides to the bottom, reaching a speed $v$. Which of the following statements are correct?\\(1) The loss in gravitational potential energy of the sledge is greater than its gain in kinetic energy.\\(2) If the slope were smooth, the speed of the sledge at the bottom would be greater than $v$.\\(3) The energy lost due to friction is independent of the length of the slope.',
    st('12'), [st('1'), st('13'), st('123')],
    r'部分勢能用來克服摩擦，所以 (1) 正確；沒有摩擦時勢能全部變為動能，速率較大，(2) 正確；損失的能量 $=$ 摩擦力 $\times$ 滑行距離，與斜坡長度有關，(3) 錯，選 <C>。',
    r'Part of the PE is used to do work against friction, so (1) is correct; without friction all the PE becomes KE, giving a larger speed, so (2) is correct; energy lost $=$ friction $\times$ distance, which depends on the length of the slope, so (3) is wrong, so <C>.'))

# 20
m20, h20, L20, f20 = 50, 30, 120, 40
W20 = m20 * g * h20 + f20 * L20
NUM['m20'] = W20
Q.append(mc('loss', 2,
    r'一部滑雪拖纜把一名質量為 50 kg 的滑雪者沿雪坡以勻速拉上。雪坡長 120 m，坡頂比坡底高 30 m，滑雪者所受的摩擦力為 40 N。拖纜對滑雪者所作的功是多少？' + GZ,
    r'A ski tow pulls a skier of mass 50 kg up a snow slope at constant speed. The slope is 120 m long and its top is 30 m higher than its bottom. The frictional force on the skier is 40 N. What is the work done by the tow on the skier? ' + GE,
    '$%s$ J' % sci(W20), ['$%s$ J' % sci(m20 * g * h20), '$%s$ J' % sci(f20 * L20), '$%s$ J' % sci(m20 * g * h20 - f20 * L20)],
    r'勻速，拖纜的功 $=$ 勢能增加 $+$ 克服摩擦的功 $=50\times9.81\times30+40\times120=%s$ J，選 <C>。<W0> 漏了摩擦；<W1> 只計摩擦；<W2> 把摩擦的功減去。' % sci(W20),
    r'At constant speed, work by tow $=$ gain in PE $+$ work against friction $=50\times9.81\times30+40\times120=%s$ J, so <C>. <W0> ignores friction; <W1> gives only the work against friction; <W2> subtracts the friction term.' % sci(W20)))

# 21
m21, f21, u21, v21 = 2.0, 3.0, 5.0, 2.0
d21 = 0.5 * m21 * (u21 ** 2 - v21 ** 2) / f21
NUM['m21'] = d21
Q.append(mc('loss', 2,
    r'一個質量為 2.0 kg 的木塊以 5.0 m s$^{-1}$ 在粗糙水平面上滑行，所受的摩擦力恆為 3.0 N。木塊滑行多遠後速率減至 2.0 m s$^{-1}$？',
    r'A block of mass 2.0 kg slides at 5.0 m s$^{-1}$ along a rough horizontal surface. The frictional force on it is constant at 3.0 N. How far does the block slide before its speed falls to 2.0 m s$^{-1}$?',
    U(d21, 'm', 2), [U(0.5 * m21 * (u21 - v21) ** 2 / f21, 'm', 2), U(0.5 * m21 * u21 ** 2 / f21, 'm', 3), U(2 * d21, 'm', 2)],
    r'$fd=\frac12m(u^2-v^2)$：$d=\dfrac{\frac12(2.0)(25-4.0)}{3.0}=%s$ m，選 <C>。<W0> 用了 $(u-v)^2$；<W1> 計算至停下的距離；<W2> 漏了 $\frac12$。' % sf(d21, 2),
    r'$fd=\frac12m(u^2-v^2)$: $d=\dfrac{\frac12(2.0)(25-4.0)}{3.0}=%s$ m, so <C>. <W0> uses $(u-v)^2$; <W1> gives the distance to stop; <W2> omits the $\frac12$.' % sf(d21, 2)))

# 22
m22, h22, f22 = 0.40, 0.80, 2.5
d22 = m22 * g * h22 / f22
NUM['m22'] = d22
TR22 = [(0.2, 2.3), (0.8, 1.3), (1.6, 0.35), (2.6, 0.0), (3.4, 0.0), (7.2, 0.0)]
Q.append(mc('loss', 2,
    r'一個質量為 0.40 kg 的木塊在光滑彎曲路軌上的 A 點由靜止釋放。A 比水平部分高 0.80 m。路軌的水平部分 BC 是粗糙的，木塊在 BC 上所受的摩擦力恆為 2.5 N，如圖所示。木塊在 BC 上滑行多遠後停下？' + GZ,
    r'A block of mass 0.40 kg is released from rest at point A on a smooth curved track. A is 0.80 m above the horizontal part of the track. The horizontal part BC is rough and the frictional force on the block along BC is constant at 2.5 N, as shown. How far does the block slide along BC before it stops? ' + GE,
    U(d22, 'm'), [U(m22 * h22 / f22, 'm'), U(2 * d22, 'm'), U(f22 / (m22 * g * h22), 'm')],
    r'所有勢能都用來克服摩擦：$fd=mgh$，$d=\dfrac{0.40\times9.81\times0.80}{2.5}=%s$ m，選 <C>。<W0> 漏了 $g$；<W1> 多乘了 2；<W2> 倒轉了分子分母。' % sf(d22),
    r'All the PE is used against friction: $fd=mgh$, $d=\dfrac{0.40\times9.81\times0.80}{2.5}=%s$ m, so <C>. <W0> omits $g$; <W1> multiplies by 2; <W2> inverts the ratio.' % sf(d22),
    fig_zh=track_fig('zh', [(0.2, 2.3), (0.7, 1.3), (1.3, 0.55), (2.0, 0.12), (2.7, 0.0), (7.2, 0.0)],
                     [('A', 0.2, 2.3, 'above right', '0.80 m', -0.6), ('B', 2.7, 0.0, 'below', None, 0), ('C', 7.0, 0.0, 'below', None, 0)],
                     rough=(2.7, 7.0), xr=(-0.8, 7.6)),
    fig_en=track_fig('en', [(0.2, 2.3), (0.7, 1.3), (1.3, 0.55), (2.0, 0.12), (2.7, 0.0), (7.2, 0.0)],
                     [('A', 0.2, 2.3, 'above right', '0.80 m', -0.6), ('B', 2.7, 0.0, 'below', None, 0), ('C', 7.0, 0.0, 'below', None, 0)],
                     rough=(2.7, 7.0), xr=(-0.8, 7.6))))

# 23
Q.append(mc('loss', 1,
    r'一個在空氣中擺動的單擺，它的擺幅逐漸減小，最後停下。以下哪一項是最好的解釋？',
    r'A simple pendulum swinging in air has its amplitude gradually decreasing until it stops. Which of the following is the best explanation?',
    ('空氣阻力對擺錘作負功，機械能逐漸轉為內能', 'Air resistance does negative work on the bob, so mechanical energy is gradually converted into internal energy.'),
    [('擺錘的重量逐漸減小', 'The weight of the bob gradually decreases.'),
     ('擺錘的動能逐漸轉為重力勢能', 'The kinetic energy of the bob is gradually converted into gravitational potential energy.'),
     ('繩的張力對擺錘作負功，能量消失', 'The tension in the string does negative work on the bob and the energy disappears.')],
    r'空氣阻力與運動方向相反，作負功，機械能轉為擺錘和空氣的內能，選 <C>。重量不變（<W0>）；動能和勢能來回轉換，但不能解釋擺幅減小（<W1>）；張力與運動方向垂直，不作功，而且能量不會消失（<W2>）。',
    r'Air resistance opposes the motion and does negative work, turning mechanical energy into internal energy of the bob and the air, so <C>. The weight is unchanged (<W0>); KE and PE interchange back and forth but this does not explain the decrease (<W1>); the tension is perpendicular to the motion so it does no work, and energy does not disappear (<W2>).'))

# 24
m24, u24, fr24, n24, md24, c24 = 1200, 25, 0.80, 4, 6.0, 450
dT24 = fr24 * 0.5 * m24 * u24 ** 2 / (n24 * md24 * c24)
NUM['m24'] = dT24
Q.append(mc('loss', 3,
    r'一輛質量為 1200 kg 的汽車以 25 m s$^{-1}$ 在水平路上行駛，剎車後停下。汽車損失的動能有 80\% 轉為四塊剎車碟的內能。每塊剎車碟的質量為 6.0 kg，比熱容為 450 J kg$^{-1}$ °C$^{-1}$。剎車碟的溫度上升多少？（假設四塊剎車碟吸收相同的能量）',
    r'A car of mass 1200 kg travelling at 25 m s$^{-1}$ on a level road brakes to a stop. 80\% of the kinetic energy lost by the car becomes internal energy of its four brake discs. Each disc has a mass of 6.0 kg and a specific heat capacity of 450 J kg$^{-1}$ °C$^{-1}$. What is the rise in temperature of the brake discs? (Assume the four discs absorb equal amounts of energy.)',
    r'%s °C' % sf(dT24), [r'%s °C' % sf(dT24 / fr24), r'%s °C' % sf(dT24 * 4), r'%s °C' % sf(dT24 * 2)],
    r'動能 $=\frac12(1200)(25)^2=3.75\times10^{5}$ J；剎車碟吸收 $0.80\times3.75\times10^{5}=3.0\times10^{5}$ J；$\Delta T=\dfrac{3.0\times10^{5}}{(4\times6.0)(450)}=%s$ °C，選 <C>。<W0> 以為 100\%% 轉為剎車碟的內能；<W1> 把全部能量給一塊剎車碟；<W2> 漏了 $\frac12$。' % sf(dT24),
    r'KE $=\frac12(1200)(25)^2=3.75\times10^{5}$ J; energy to the discs $=0.80\times3.75\times10^{5}=3.0\times10^{5}$ J; $\Delta T=\dfrac{3.0\times10^{5}}{(4\times6.0)(450)}=%s$ °C, so <C>. <W0> assumes 100\%% goes to the discs; <W1> gives all the energy to one disc; <W2> omits the $\frac12$.' % sf(dT24)))

# 25
m25, a25, u25, f25 = 1.0, 30, 6.0, 2.0
s25 = 0.5 * m25 * u25 ** 2 / (m25 * g * math.sin(rad(a25)) + f25)
KE25 = (m25 * g * math.sin(rad(a25)) - f25) * s25
v25 = math.sqrt(2 * KE25 / m25)
w25b = math.sqrt(2 * (0.5 * m25 * u25 ** 2 - f25 * s25) / m25)
NUM['m25'] = v25
Q.append(mc('loss', 3,
    r'一個質量為 1.0 kg 的木塊以 6.0 m s$^{-1}$ 由斜面底部沿斜面向上滑。斜面與水平成 $30^\circ$，木塊所受的摩擦力恆為 2.0 N。木塊停下後沿斜面滑回底部，如圖所示。木塊回到底部時的速率是多少？' + GZ,
    r'A block of mass 1.0 kg is projected up a slope from the bottom at 6.0 m s$^{-1}$. The slope makes $30^\circ$ with the horizontal and the frictional force on the block is constant at 2.0 N. After stopping, the block slides back down to the bottom, as shown. What is the speed of the block when it returns to the bottom? ' + GE,
    U(v25, MS), [U(6.0, MS), U(w25b, MS), U(math.sqrt(KE25 / m25), MS)],
    r'上滑：$\frac12mu^2=(mg\sin30^\circ+f)s$，$18=(4.905+2.0)s$，$s=%s$ m。下滑：$\text{KE}=(mg\sin30^\circ-f)s=(4.905-2.0)(%s)=%s$ J，$v=%s$ m s$^{-1}$，選 <C>。<W0> 忽略摩擦；<W1> 只計一程的摩擦損失；<W2> 由 $\text{KE}=mv^2$ 計算，漏了 $\frac12$。' % (sf(s25), sf(s25), sf(KE25), sf(v25)),
    r'Up: $\frac12mu^2=(mg\sin30^\circ+f)s$, $18=(4.905+2.0)s$, $s=%s$ m. Down: $\text{KE}=(mg\sin30^\circ-f)s=(4.905-2.0)(%s)=%s$ J, $v=%s$ m s$^{-1}$, so <C>. <W0> ignores friction; <W1> counts the friction loss for one trip only; <W2> uses $\text{KE}=mv^2$, omitting the $\frac12$.' % (sf(s25), sf(s25), sf(KE25), sf(v25)),
    **figs(incline_fig, 30, '1.0 kg', 0.22, 'up', None)))

# 26
Q.append(mc('loss', 3,
    r'一輛私家車以 15 m s$^{-1}$ 行駛，一輛質量為私家車三倍的貨車以 10 m s$^{-1}$ 行駛。兩車在同一水平路上剎車至停下（車輪鎖死）。路面對每部車的摩擦力都與該車的重量成正比（比例常數相同）。私家車與貨車的剎車距離之比是多少？',
    r'A car travels at 15 m s$^{-1}$ and a lorry, whose mass is three times that of the car, travels at 10 m s$^{-1}$. Both brake to a stop (wheels locked) on the same level road. The frictional force on each vehicle is proportional to its weight (with the same constant). What is the ratio of the braking distance of the car to that of the lorry?',
    '2.25 : 1', ['0.75 : 1', '1.5 : 1', '0.5 : 1'],
    r'$f=kmg$，$kmg\,d=\frac12mv^2$，所以 $d=\dfrac{v^2}{2kg}$，與質量無關。比值 $=\dfrac{15^2}{10^2}=2.25$，選 <C>。<W0> 以為摩擦力相同，把質量也計入；<W1> 以為距離與速率成正比；<W2> 以為距離與速率成正比且與質量成正比。',
    r'$f=kmg$, so $kmg\,d=\frac12mv^2$ and $d=\dfrac{v^2}{2kg}$, independent of mass. Ratio $=\dfrac{15^2}{10^2}=2.25$, so <C>. <W0> assumes equal friction so includes the mass; <W1> assumes distance $\propto$ speed; <W2> assumes distance $\propto$ speed and $\propto$ mass.'))

# 27
Q.append(mc('loss', 3,
    r'一個質量為 $m$ 的箱子由靜止開始，被一個與斜面平行的恆力 $F$ 沿粗糙斜面拉上一段距離 $L$，箱子的速率增至 $v$。斜面與水平成 $\theta$，箱子所受的摩擦力恆為 $f$。以下哪一條方程是正確的？',
    r'A box of mass $m$ starts from rest and is pulled a distance $L$ up a rough slope by a constant force $F$ parallel to the slope. Its speed increases to $v$. The slope makes an angle $\theta$ with the horizontal and the frictional force on the box is constant at $f$. Which equation is correct?',
    r'$FL=mgL\sin\theta+\frac12mv^2+fL$',
    [r'$FL=mgL+\frac12mv^2+fL$', r'$FL=mgL\sin\theta+\frac12mv^2-fL$', r'$FL=mgL\cos\theta+\frac12mv^2+fL$'],
    r'拉力所作的功 $=$ 勢能增加（豎直高度 $L\sin\theta$）$+$ 動能增加 $+$ 克服摩擦的功，選 <C>。<W0> 把斜面長度當作高度；<W1> 把摩擦的功的正負弄錯；<W2> 用了 cos。',
    r'Work by the pull $=$ gain in PE (vertical height $L\sin\theta$) $+$ gain in KE $+$ work against friction, so <C>. <W0> treats the slope length as the height; <W1> gets the sign of the friction term wrong; <W2> uses cos.'))

# 28
m28, u28, d28 = 0.80, 6.0, 0.015
F28 = 0.5 * m28 * u28 ** 2 / d28
NUM['m28'] = F28
Q.append(mc('loss', 2,
    r'一個質量為 0.80 kg 的鎚頭以 6.0 m s$^{-1}$ 擊中一口鐵釘，把鐵釘打進木塊 1.5 cm。假設鎚頭的動能全部用來把鐵釘推進木塊，木塊對鐵釘的平均阻力是多少？',
    r'A hammer head of mass 0.80 kg hits a nail at 6.0 m s$^{-1}$ and drives the nail 1.5 cm into a block of wood. Assume that all the kinetic energy of the hammer head is used to push the nail into the wood. What is the average resistive force of the wood on the nail?',
    U(F28, 'N'), [U(0.5 * m28 * u28 ** 2 / 1.5, 'N'), U(2 * F28, 'N'), U(0.5 * m28 * u28 / d28, 'N')],
    r'$\text{KE}=\frac12(0.80)(6.0)^2=14.4$ J；$F=\dfrac{14.4}{0.015}=%s$ N，選 <C>。<W0> 沒有把 cm 轉為 m；<W1> 漏了 $\frac12$；<W2> 用了 $\frac12mv$。' % sf(F28),
    r'$\text{KE}=\frac12(0.80)(6.0)^2=14.4$ J; $F=\dfrac{14.4}{0.015}=%s$ N, so <C>. <W0> does not convert cm to m; <W1> omits the $\frac12$; <W2> uses $\frac12mv$.' % sf(F28)))

# 29
T29, a29, d29 = 40, 30, 15
E29 = T29 * math.cos(rad(a29)) * d29
NUM['m29'] = E29
Q.append(mc('loss', 2,
    r'一名旅客用一條與水平成 $30^\circ$ 的拉帶，拉着行李箱沿水平地面以勻速前進 15 m，拉帶的張力為 40 N，如圖所示。在這段時間內，有多少能量因摩擦而轉為內能？',
    r'A traveller pulls a suitcase 15 m along a horizontal floor at constant speed using a strap at $30^\circ$ to the horizontal. The tension in the strap is 40 N, as shown. How much energy is converted into internal energy by friction during this time?',
    U(E29, 'J'), [U(T29 * d29, 'J'), U(T29 * math.sin(rad(a29)) * d29, 'J'), '0 J'],
    r'勻速，摩擦力 $=$ 張力的水平分量 $=40\cos30^\circ=34.6$ N；轉為內能的能量 $=34.6\times15=%s$ J，選 <C>。<W0> 用了整個張力；<W1> 用了 sin；<W2> 以為勻速時沒有能量轉換。' % sf(E29),
    r'At constant speed, friction $=$ horizontal component of tension $=40\cos30^\circ=34.6$ N; energy converted $=34.6\times15=%s$ J, so <C>. <W0> uses the whole tension; <W1> uses sin; <W2> assumes no energy change at constant speed.' % sf(E29),
    **figs(pull_fig, 30, '40 N')))

# 30
m30, h30, L30, v30 = 60, 8.0, 50, 7.0
f30 = (m30 * g * h30 - 0.5 * m30 * v30 ** 2) / L30
NUM['m30'] = f30
Q.append(mc('loss', 3,
    r'一名質量為 60 kg 的遊客由靜止開始沿一條長 50 m 的高空滑索滑下，期間下降了 8.0 m 的豎直高度，到達終點時的速率為 7.0 m s$^{-1}$。遊客所受的平均阻力（沿滑索方向）是多少？' + GZ,
    r'A visitor of mass 60 kg starts from rest and slides down a zip line 50 m long, descending a vertical height of 8.0 m. Her speed at the end is 7.0 m s$^{-1}$. What is the average resistive force on her along the zip line? ' + GE,
    U(f30, 'N'), [U(m30 * g * h30 / L30, 'N'), U(0.5 * m30 * v30 ** 2 / L30, 'N'), U((m30 * g * h30 - 0.5 * m30 * v30 ** 2) / h30, 'N')],
    r'損失的能量 $=mgh-\frac12mv^2=4708.8-1470=3238.8$ J；$f=\dfrac{3238.8}{50}=%s$ N，選 <C>。<W0> 漏了動能；<W1> 只用了動能；<W2> 除以豎直高度而不是滑行距離。' % sf(f30),
    r'Energy lost $=mgh-\frac12mv^2=4708.8-1470=3238.8$ J; $f=\dfrac{3238.8}{50}=%s$ N, so <C>. <W0> ignores the KE; <W1> uses the KE only; <W2> divides by the vertical height instead of the distance travelled.' % sf(f30)))

# 31
m31, u31, v31, d31 = 55, 5.0, 3.0, 40
f31 = 0.5 * m31 * (u31 ** 2 - v31 ** 2) / d31
NUM['m31'] = f31
Q.append(mc('loss', 1,
    r'一名質量為 55 kg 的溜冰者在水平冰面上滑行 40 m，期間速率由 5.0 m s$^{-1}$ 減至 3.0 m s$^{-1}$。溜冰者所受的平均阻力是多少？',
    r'A skater of mass 55 kg glides 40 m on horizontal ice and her speed decreases from 5.0 m s$^{-1}$ to 3.0 m s$^{-1}$. What is the average resistive force on the skater?',
    U(f31, 'N', 2), [U(0.5 * m31 * (u31 - v31) ** 2 / d31, 'N', 2), U(2 * f31, 'N', 2), U(0.5 * m31 * u31 ** 2 / d31, 'N', 2)],
    r'$f=\dfrac{\frac12m(u^2-v^2)}{d}=\dfrac{\frac12(55)(25-9.0)}{40}=%s$ N，選 <C>。<W0> 用了 $(u-v)^2$；<W1> 漏了 $\frac12$；<W2> 以為溜冰者停下。' % sf(f31, 2),
    r'$f=\dfrac{\frac12m(u^2-v^2)}{d}=\dfrac{\frac12(55)(25-9.0)}{40}=%s$ N, so <C>. <W0> uses $(u-v)^2$; <W1> omits the $\frac12$; <W2> assumes the skater stops.' % sf(f31, 2)))


# 32
def route_fig(L):
    b = PIC + r'\draw[thick,fill=gray!8] (-0.5,-0.5) rectangle (5.0,3.5);'
    b += r'\fill (0,0) circle (2pt) node[below left] {P}; \fill (4.0,3.0) circle (2pt) node[above right] {Q}; \fill (4.0,0) circle (2pt) node[below right] {R};'
    b += r'\draw[thick,dashed] (0,0) -- (4.0,3.0) node[midway,above left] {5.0 m};'
    b += r'\draw[thick] (0,0) -- (4.0,0) node[midway,below] {4.0 m} -- (4.0,3.0) node[midway,right] {3.0 m};'
    b += r'\draw (3.75,0) -- (3.75,0.25) -- (4.0,0.25);'
    b += r'\node[font=\footnotesize] at (1.2,2.8) {%s};' % ('俯視圖' if L == 'zh' else 'top view')
    return b + END


Q.append(mc('loss', 2,
    r'一個木箱要在粗糙水平地面上由 P 點拖到 Q 點，木箱所受的摩擦力恆為 20 N。路線 1 由 P 直接到 Q（5.0 m）；路線 2 先由 P 到 R，再由 R 到 Q，如圖（俯視圖）所示。兩條路線都以勻速拖動。與路線 1 比較，用路線 2 時多了多少能量轉為內能？',
    r'A crate is to be dragged from P to Q across a rough horizontal floor. The frictional force on the crate is constant at 20 N. Route 1 goes directly from P to Q (5.0 m); route 2 goes from P to R and then from R to Q, as shown (top view). The crate is dragged at constant speed along both routes. Compared with route 1, how much more energy is converted into internal energy when route 2 is used?',
    '40 J', ['0 J', '140 J', '100 J'],
    r'克服摩擦的功 $=$ 摩擦力 $\times$ 實際走過的路程。路線 1：$20\times5.0=100$ J；路線 2：$20\times(4.0+3.0)=140$ J；相差 40 J，選 <C>。<W0> 以為只看位移（摩擦作功與路徑有關）；<W1> 是路線 2 的總值；<W2> 是路線 1 的總值。',
    r'Work against friction $=$ friction $\times$ actual path length. Route 1: $20\times5.0=100$ J; route 2: $20\times(4.0+3.0)=140$ J; difference 40 J, so <C>. <W0> considers only displacement (work against friction depends on the path); <W1> is the total for route 2; <W2> is the total for route 1.',
    **figs(route_fig)))

# 33
Q.append(mc('loss', 3,
    r'一輛小車在一條粗糙斜道上由靜止釋放，斜道頂端比底端高 $h$，小車到達底端時的動能為 $K$，期間因摩擦損失的能量為 $E$。現把斜道加長至兩倍（傾角不變，所以頂端高 $2h$），小車所受的摩擦力不變。小車由新斜道頂端靜止釋放，到達底端時的動能是多少？',
    r'A trolley is released from rest on a rough ramp whose top is a height $h$ above its bottom. Its kinetic energy at the bottom is $K$ and the energy lost due to friction is $E$. The ramp is now made twice as long (same angle, so the top is at height $2h$) and the frictional force is unchanged. The trolley is released from rest at the top of the new ramp. What is its kinetic energy at the bottom?',
    r'$2K$', [r'$4K$', r'$2K+E$', r'$\sqrt2K$'],
    r'原來：$K=mgh-E$。新斜道高 $2h$，長度加倍，摩擦損失 $2E$：$K_{\text{新}}=2mgh-2E=2K$，選 <C>。<W0> 以為動能與高度平方成正比；<W1> 以為摩擦損失不變；<W2> 以為動能與高度的平方根成正比。',
    r'Originally $K=mgh-E$. The new ramp is $2h$ high and twice as long, so the friction loss is $2E$: $K_{\text{new}}=2mgh-2E=2K$, so <C>. <W0> assumes KE $\propto h^2$; <W1> assumes the friction loss is unchanged; <W2> assumes KE $\propto\sqrt{h}$.'))


# ======================================================================
# cons MC（17）
# ======================================================================
# C1
h1 = 9.0
v1 = math.sqrt(2 * g * h1)
NUM['c1'] = v1
Q.append(mc('cons', 1,
    r'一個椰子由樹上離地 9.0 m 的位置由靜止落下。不計空氣阻力，椰子剛到達地面時的速率是多少？' + GZ,
    r'A coconut falls from rest from a point on a tree 9.0 m above the ground. Neglecting air resistance, what is its speed just before it reaches the ground? ' + GE,
    U(v1, MS), [U(math.sqrt(g * h1), MS), U(2 * g * h1, MS), U(g * h1, MS)],
    r'$mgh=\frac12mv^2$：$v=\sqrt{2gh}=\sqrt{2(9.81)(9.0)}=%s$ m s$^{-1}$，選 <C>。<W0> 漏了 2；<W1> 沒有開方；<W2> 漏了 2 又沒有開方。' % sf(v1),
    r'$mgh=\frac12mv^2$: $v=\sqrt{2gh}=\sqrt{2(9.81)(9.0)}=%s$ m s$^{-1}$, so <C>. <W0> omits the 2; <W1> forgets the square root; <W2> omits both.' % sf(v1)))

# C2
hA2, v2 = 1.6, 4.0
hP2 = hA2 - v2 ** 2 / (2 * g)
NUM['c2'] = hP2
Q.append(mc('cons', 2,
    r'一個小球在光滑路軌上離地 1.6 m 的 A 點由靜止釋放，如圖所示。不計空氣阻力。小球在路軌上離地多高的位置 P 時速率為 4.0 m s$^{-1}$？' + GZ,
    r'A small ball is released from rest at point A on a smooth track, 1.6 m above the ground, as shown. Neglect air resistance. At what height above the ground is the point P on the track where the speed of the ball is 4.0 m s$^{-1}$? ' + GE,
    U(hP2, 'm'), [U(v2 ** 2 / (2 * g), 'm'), U(hA2 - v2 ** 2 / g, 'm', 2), U(hA2 - v2 / (2 * g), 'm')],
    r'下降的高度 $=\dfrac{v^2}{2g}=\dfrac{16}{19.62}=0.815$ m；P 離地 $=1.6-0.815=%s$ m，選 <C>。<W0> 是下降的高度，不是離地高度；<W1> 漏了 2；<W2> 用了 $v$ 而不是 $v^2$。' % sf(hP2),
    r'Height dropped $=\dfrac{v^2}{2g}=\dfrac{16}{19.62}=0.815$ m; height of P $=1.6-0.815=%s$ m, so <C>. <W0> is the drop, not the height above the ground; <W1> omits the 2; <W2> uses $v$ instead of $v^2$.' % sf(hP2),
    fig_zh=track_fig('zh', [(0.0, 3.2), (0.8, 1.6), (2.0, 0.35), (3.2, 0.15), (4.4, 0.9), (5.6, 1.8)],
                     [('A', 0.0, 3.2, 'above right', '1.6 m', -0.6)], xr=(-1.2, 6.2)),
    fig_en=track_fig('en', [(0.0, 3.2), (0.8, 1.6), (2.0, 0.35), (3.2, 0.15), (4.4, 0.9), (5.6, 1.8)],
                     [('A', 0.0, 3.2, 'above right', '1.6 m', -0.6)], xr=(-1.2, 6.2))))

# C3
m3, h3 = 2.0, 1.5
NUM['c3'] = m3 * g * h3
Q.append(mc('cons', 1,
    r'一本質量為 2.0 kg 的書由離地 1.5 m 的書架上跌下。不計空氣阻力，書剛到達地面時的動能是多少？' + GZ,
    r'A book of mass 2.0 kg falls from a shelf 1.5 m above the floor. Neglecting air resistance, what is the kinetic energy of the book just before it reaches the floor? ' + GE,
    U(m3 * g * h3, 'J'), [U(m3 * h3, 'J', 2), U(0.5 * m3 * g * h3, 'J'), U(m3 * g / h3, 'J')],
    r'損失的勢能全部變為動能：$\text{KE}=mgh=2.0\times9.81\times1.5=%s$ J，選 <C>。<W0> 漏了 $g$；<W1> 多乘了 $\frac12$；<W2> 把 $g$ 除以高度。' % sf(m3 * g * h3),
    r'All the PE lost becomes KE: $\text{KE}=mgh=2.0\times9.81\times1.5=%s$ J, so <C>. <W0> omits $g$; <W1> wrongly includes a $\frac12$; <W2> divides by the height.' % sf(m3 * g * h3)))

# C4
hA4, hX4 = 0.45, 0.15
v4 = math.sqrt(2 * g * (hA4 - hX4))
NUM['c4'] = v4
Q.append(mc('cons', 2,
    r'一個單擺的擺錘在 A 點由靜止釋放，A 比最低點 B 高 0.45 m，如圖所示。不計空氣阻力。擺錘擺到比 B 高 0.15 m 的位置時，速率是多少？' + GZ,
    r'The bob of a simple pendulum is released from rest at A, which is 0.45 m above the lowest point B, as shown. Neglect air resistance. What is the speed of the bob when it is 0.15 m above B? ' + GE,
    U(v4, MS), [U(math.sqrt(2 * g * hA4), MS), U(math.sqrt(2 * g * hX4), MS), U(2 * g * (hA4 - hX4), MS)],
    r'由 A 下降了 $0.45-0.15=0.30$ m：$v=\sqrt{2(9.81)(0.30)}=%s$ m s$^{-1}$，選 <C>。<W0> 是在 B 點的速率；<W1> 用了 0.15 m；<W2> 沒有開方。' % sf(v4),
    r'The bob has dropped $0.45-0.15=0.30$ m from A: $v=\sqrt{2(9.81)(0.30)}=%s$ m s$^{-1}$, so <C>. <W0> is the speed at B; <W1> uses 0.15 m; <W2> forgets the square root.' % sf(v4),
    **figs(pend_fig, 50, '0.45 m', ('A', 'B', None))))

# C5
Q.append(mc('cons', 1,
    r'一個球被豎直向上拋出。不計空氣阻力。以下哪些陳述在球到達最高點時是正確的？\\(1) 球的動能為零。\\(2) 球的重力勢能最大。\\(3) 球的機械能比剛拋出時小。',
    r'A ball is thrown vertically upwards. Neglect air resistance. Which of the following statements are correct when the ball is at its highest point?\\(1) The kinetic energy of the ball is zero.\\(2) The gravitational potential energy of the ball is maximum.\\(3) The mechanical energy of the ball is less than when it was just thrown.',
    st('12'), [st('1'), st('2'), st('123')],
    r'最高點瞬時靜止，動能為零，(1) 正確；高度最大，勢能最大，(2) 正確；沒有空氣阻力，機械能守恆，(3) 錯，選 <C>。',
    r'At the top the ball is momentarily at rest, so KE is zero: (1) correct; it is highest, so PE is maximum: (2) correct; without air resistance mechanical energy is conserved: (3) wrong, so <C>.'))

# C6
u6, h6 = 8.0, 2.0
v6 = math.sqrt(u6 ** 2 - 2 * g * h6)
NUM['c6'] = v6
Q.append(mc('cons', 2,
    r'一個球以 8.0 m s$^{-1}$ 被豎直向上拋出。不計空氣阻力。球升到拋出點以上 2.0 m 時的速率是多少？' + GZ,
    r'A ball is thrown vertically upwards at 8.0 m s$^{-1}$. Neglect air resistance. What is its speed when it is 2.0 m above the point of projection? ' + GE,
    U(v6, MS), [U(math.sqrt(u6 ** 2 - g * h6), MS), U(math.sqrt(u6 ** 2 + 2 * g * h6), MS), U(u6 ** 2 - 2 * g * h6, MS)],
    r'$\frac12mu^2=\frac12mv^2+mgh$：$v=\sqrt{8.0^2-2(9.81)(2.0)}=\sqrt{24.76}=%s$ m s$^{-1}$，選 <C>。<W0> 漏了 2；<W1> 把勢能加上而不是減去；<W2> 沒有開方。' % sf(v6),
    r'$\frac12mu^2=\frac12mv^2+mgh$: $v=\sqrt{8.0^2-2(9.81)(2.0)}=\sqrt{24.76}=%s$ m s$^{-1}$, so <C>. <W0> omits the 2; <W1> adds the PE term instead of subtracting; <W2> forgets the square root.' % sf(v6)))

# C7
uA7, hA7, hB7 = 3.0, 22, 9.0
vB7 = math.sqrt(uA7 ** 2 + 2 * g * (hA7 - hB7))
w7 = math.sqrt(2 * g * (hA7 - hB7))
NUM['c7'] = vB7
TR7 = [(0.0, 3.0), (1.2, 2.2), (2.4, 0.6), (3.5, 0.25), (4.6, 0.75), (5.6, 1.25), (6.1, 1.6)]
Q.append(mc('cons', 2,
    r'一輛過山車以 3.0 m s$^{-1}$ 經過離地 22 m 的 A 點，然後沿路軌駛到離地 9.0 m 的 B 點，如圖所示。不計摩擦和空氣阻力。過山車在 B 點的速率是多少？' + GZ,
    r'A roller-coaster car passes point A, 22 m above the ground, at 3.0 m s$^{-1}$. It then travels along the track to point B, 9.0 m above the ground, as shown. Neglect friction and air resistance. What is the speed of the car at B? ' + GE,
    U(vB7, MS), [U(w7, MS), U(w7 + uA7, MS), U(math.sqrt(uA7 ** 2 + 2 * g * hB7), MS)],
    r'$\frac12u^2+gh_A=\frac12v^2+gh_B$：$v=\sqrt{3.0^2+2(9.81)(22-9.0)}=%s$ m s$^{-1}$，選 <C>。<W0> 忽略了 A 點的速率；<W1> 把速率直接相加；<W2> 用了 B 點的高度而不是高度差。' % sf(vB7),
    r'$\frac12u^2+gh_A=\frac12v^2+gh_B$: $v=\sqrt{3.0^2+2(9.81)(22-9.0)}=%s$ m s$^{-1}$, so <C>. <W0> ignores the speed at A; <W1> adds the speeds directly; <W2> uses the height of B instead of the drop.' % sf(vB7),
    fig_zh=track_fig('zh', TR7, [('A', 0.0, 3.0, 'above right', '22 m', -0.6), ('B', 5.6, 1.25, 'above left', '9.0 m', 0.9)], xr=(-1.3, 7.2)),
    fig_en=track_fig('en', TR7, [('A', 0.0, 3.0, 'above right', '22 m', -0.6), ('B', 5.6, 1.25, 'above left', '9.0 m', 0.9)], xr=(-1.3, 7.2))))

# C8
Q.append(mc('cons', 3,
    r'一塊石子由離地高度 $h$ 處靜止落下，到達地面時的速率為 $v$。不計空氣阻力。石子在離地多高時，速率為 $\frac12v$？',
    r'A stone is released from rest at a height $h$ above the ground and reaches the ground with speed $v$. Neglect air resistance. At what height above the ground is the speed of the stone $\frac12v$?',
    r'$\frac34h$', [r'$\frac12h$', r'$\frac14h$', r'$\frac{15}{16}h$'],
    r'動能與下降的高度成正比。速率為 $\frac12v$ 時動能是最終值的 $\frac14$，所以只下降了 $\frac14h$，離地 $\frac34h$，選 <C>。<W0> 以為速率與下降高度成正比；<W1> 是下降的高度而不是離地高度；<W2> 把 $\frac14$ 再平方，以為只下降了 $\frac{1}{16}h$。',
    r'KE is proportional to the height fallen. At speed $\frac12v$ the KE is $\frac14$ of its final value, so the stone has fallen only $\frac14h$ and is $\frac34h$ above the ground, so <C>. <W0> assumes speed $\propto$ height fallen; <W1> is the height fallen, not the height above the ground; <W2> squares the $\frac14$ again, taking the fall as only $\frac{1}{16}h$.'))

# C9
h9c = 20
v9c = math.sqrt(2 * g * h9c / 2)
NUM['c9'] = v9c
Q.append(mc('cons', 2,
    r'一個花盆由離地 20 m 的露台邊由靜止跌下。取地面的重力勢能為零，不計空氣阻力。當花盆的動能等於它的重力勢能時，它的速率是多少？' + GZ,
    r'A flowerpot falls from rest from the edge of a balcony 20 m above the ground. Take the gravitational potential energy at the ground as zero and neglect air resistance. What is the speed of the flowerpot when its kinetic energy equals its gravitational potential energy? ' + GE,
    U(v9c, MS), [U(math.sqrt(2 * g * h9c), MS), U(math.sqrt(g * h9c / 2), MS), U(2 * g * h9c / 2, MS)],
    r'總機械能 $=mg(20)$。$\text{KE}=\text{PE}$ 時各佔一半，所以花盆在 10 m 高處，已下降 10 m：$v=\sqrt{2(9.81)(10)}=%s$ m s$^{-1}$，選 <C>。<W0> 是到達地面的速率；<W1> 漏了 2；<W2> 沒有開方（$2\times9.81\times10=196$ 是 $v^2$ 的數值）。' % sf(v9c),
    r'Total ME $=mg(20)$. When KE $=$ PE each is half, so the pot is at 10 m and has fallen 10 m: $v=\sqrt{2(9.81)(10)}=%s$ m s$^{-1}$, so <C>. <W0> is the speed at the ground; <W1> omits the 2; <W2> forgets the square root ($2\times9.81\times10=196$ is the value of $v^2$).' % sf(v9c)))

# C10
v10c = 6.5
h10c = v10c ** 2 / (2 * g)
NUM['c10'] = h10c
Q.append(mc('cons', 1,
    r'一名滑板手以 6.5 m s$^{-1}$ 經過一個光滑 U 形滑道的最低點。不計空氣阻力，並把滑板手視作質點。他最高可升到比最低點高多少？' + GZ,
    r'A skateboarder passes the lowest point of a smooth U-shaped ramp at 6.5 m s$^{-1}$. Neglect air resistance and treat the skateboarder as a particle. What is the maximum height above the lowest point that he can reach? ' + GE,
    U(h10c, 'm'), [U(2 * h10c, 'm'), U(v10c / (2 * g), 'm'), U(v10c / g, 'm')],
    r'$h=\dfrac{v^2}{2g}=\dfrac{6.5^2}{2(9.81)}=%s$ m，選 <C>。<W0> 漏了 2；<W1> 用了 $v$ 而不是 $v^2$；<W2> 用了 $v/g$。' % sf(h10c),
    r'$h=\dfrac{v^2}{2g}=\dfrac{6.5^2}{2(9.81)}=%s$ m, so <C>. <W0> omits the 2; <W1> uses $v$ instead of $v^2$; <W2> uses $v/g$.' % sf(h10c)))

# C11
Q.append(mc('cons', 2,
    r'一個單擺的擺錘在 A 點由靜止釋放。擺錘擺到最低點時，擺繩碰到懸點正下方的一口釘 N，之後擺錘以 N 為中心繼續擺動，如圖所示。不計空氣阻力。擺錘在另一邊所到達的最高點，與 A 點比較是',
    r'The bob of a simple pendulum is released from rest at A. When the bob reaches its lowest point, the string catches a nail N directly below the point of suspension, and the bob then swings about N, as shown. Neglect air resistance. Compared with A, the highest point reached by the bob on the other side is',
    ('在同一高度', 'at the same height'),
    [('較高，因為擺動的半徑較短', 'higher, because the radius of the swing is shorter'),
     ('較低，因為擺繩碰到釘時損失能量', 'lower, because energy is lost when the string hits the nail'),
     ('較低，因為擺錘擺動的角度較大', 'lower, because the bob swings through a larger angle')],
    r'釘對擺繩的力不對擺錘作功，繩的張力始終與擺錘的運動方向垂直，所以機械能守恆。擺錘在最高點瞬時靜止，勢能與 A 點相同，因此升到同一高度，選 <C>。半徑或角度改變不影響所達高度（<W0>、<W2>）；不計空氣阻力時沒有能量損失（<W1>）。',
    r'The tension is always perpendicular to the motion of the bob and does no work, so mechanical energy is conserved. At the highest point the bob is momentarily at rest, so its PE equals that at A and it rises to the same height, so <C>. A change of radius or angle does not change the height reached (<W0>, <W2>); with no air resistance no energy is lost (<W1>).',
    **figs(pend_fig, 45, None, ('A', 'B', None), 0.5)))

# C12
Q.append(mc('cons', 3,
    r'一個球由桌面上方由靜止落下，然後經過桌邊落到地面上。不計空氣阻力。兩名學生分別取桌面和地面作為重力勢能的參考水平（零勢能）。以下哪些陳述是正確的？\\(1) 兩人計算出球在同一位置的重力勢能數值不同。\\(2) 兩人計算出球由釋放至到達地面的重力勢能改變相同。\\(3) 兩人計算出球剛到達地面時的速率不同。',
    r'A ball is released from rest above a table top and falls past the edge of the table to the floor. Neglect air resistance. Two students take the table top and the floor respectively as the reference level (zero) of gravitational potential energy. Which of the following statements are correct?\\(1) The values of the gravitational potential energy of the ball at the same position calculated by the two students are different.\\(2) The changes in gravitational potential energy from release to reaching the floor calculated by the two students are the same.\\(3) The speeds of the ball just before reaching the floor calculated by the two students are different.',
    st('12'), [st('1'), st('2'), st('123')],
    r'勢能的數值取決於參考水平，(1) 正確；勢能改變只取決於高度改變 $mg\Delta h$，與參考水平無關，(2) 正確；速率由勢能改變決定，兩人所得相同，(3) 錯，選 <C>。',
    r'The value of PE depends on the reference level: (1) correct; the change in PE depends only on the change in height, $mg\Delta h$, not on the reference level: (2) correct; the speed depends on the change in PE, so both get the same speed: (3) wrong, so <C>.'))

# C13
H13 = 1.8
u13c = math.sqrt(2 * g * H13)
NUM['c13'] = u13c
TR13 = [(0.0, 0.0), (1.4, 0.0), (2.4, 0.6), (3.4, 1.8), (4.4, 0.6), (5.4, 0.0), (6.8, 0.0)]
Q.append(mc('cons', 2,
    r'一個小球沿光滑路軌的水平部分滾向一個隆起部分，隆起部分的最高點 T 比水平部分高 1.8 m，如圖所示。不計空氣阻力，並把小球視作質點。小球在水平部分的速率最少要多大，才可越過 T 點？' + GZ,
    r'A small ball rolls along the horizontal part of a smooth track towards a hump. The top T of the hump is 1.8 m above the horizontal part, as shown. Neglect air resistance and treat the ball as a particle. What is the minimum speed of the ball on the horizontal part for it to pass over T? ' + GE,
    U(u13c, MS), [U(math.sqrt(g * H13), MS), U(2 * g * H13, MS), U(math.sqrt(2 * H13), MS)],
    r'到達 T 時速率剛好為零：$\frac12mu^2=mgH$，$u=\sqrt{2(9.81)(1.8)}=%s$ m s$^{-1}$，選 <C>。<W0> 漏了 2；<W1> 沒有開方；<W2> 漏了 $g$。' % sf(u13c),
    r'At T the speed is just zero: $\frac12mu^2=mgH$, $u=\sqrt{2(9.81)(1.8)}=%s$ m s$^{-1}$, so <C>. <W0> omits the 2; <W1> forgets the square root; <W2> omits $g$.' % sf(u13c),
    fig_zh=track_fig('zh', TR13, [('T', 3.4, 1.8, 'above', '1.8 m', 2.3)], xr=(-0.4, 7.2), ball=(0.6, 0.0)),
    fig_en=track_fig('en', TR13, [('T', 3.4, 1.8, 'above', '1.8 m', 2.3)], xr=(-0.4, 7.2), ball=(0.6, 0.0))))

# C14
m1_14, m2_14, h14 = 2.0, 1.0, 0.50
v14 = math.sqrt(2 * m2_14 * g * h14 / (m1_14 + m2_14))
NUM['c14'] = v14
Q.append(mc('cons', 3,
    r'一輛質量為 2.0 kg 的小車放在光滑水平工作檯上，以一條輕繩繞過檯邊的光滑滑輪，連着一個質量為 1.0 kg 的懸掛砝碼，如圖所示。系統由靜止釋放。不計空氣阻力。砝碼下降 0.50 m 時，小車的速率是多少？' + GZ,
    r'A trolley of mass 2.0 kg on a smooth horizontal bench is connected by a light string passing over a smooth pulley at the edge of the bench to a hanging mass of 1.0 kg, as shown. The system is released from rest. Neglect air resistance. What is the speed of the trolley when the hanging mass has fallen 0.50 m? ' + GE,
    U(v14, MS), [U(math.sqrt(2 * g * h14), MS), U(math.sqrt(2 * m2_14 * g * h14 / m1_14), MS), U(math.sqrt(m2_14 * g * h14 / (m1_14 + m2_14)), MS)],
    r'砝碼損失的勢能變為兩件物件的動能：$m_2gh=\frac12(m_1+m_2)v^2$，$1.0(9.81)(0.50)=\frac12(3.0)v^2$，$v=%s$ m s$^{-1}$，選 <C>。<W0> 以為砝碼自由下落；<W1> 只計小車的動能；<W2> 漏了 2。' % sf(v14),
    r'The PE lost by the hanging mass becomes KE of both bodies: $m_2gh=\frac12(m_1+m_2)v^2$, $1.0(9.81)(0.50)=\frac12(3.0)v^2$, $v=%s$ m s$^{-1}$, so <C>. <W0> treats the hanging mass as falling freely; <W1> counts only the KE of the trolley; <W2> omits the 2.' % sf(v14),
    **figs(pulley_fig, '2.0 kg', '1.0 kg')))

# C15
Q.append(mc('cons', 1,
    r'一個蘋果由樹上由靜止落下。不計空氣阻力。在蘋果下落期間，以下哪一個物理量保持不變？',
    r'An apple falls from rest from a tree. Neglect air resistance. Which of the following quantities remains constant while the apple is falling?',
    ('蘋果的動能與重力勢能之和', 'the sum of the kinetic energy and the gravitational potential energy of the apple'),
    [('蘋果的動能', 'the kinetic energy of the apple'), ('蘋果的重力勢能', 'the gravitational potential energy of the apple'),
     ('蘋果的速率', 'the speed of the apple')],
    r'只有重力作功，機械能（動能 $+$ 勢能）守恆，選 <C>。下落時動能增加（<W0>）、勢能減少（<W1>）、速率增加（<W2>）。',
    r'Only gravity does work, so mechanical energy (KE $+$ PE) is conserved, so <C>. While falling the KE increases (<W0>), the PE decreases (<W1>) and the speed increases (<W2>).'))

# C16
hd16, hP16 = 0.12, 0.05
v16 = math.sqrt(2 * g * (hd16 - hP16))
NUM['c16'] = v16
BW = [(0.0, 2.4), (0.5, 1.0), (1.4, 0.25), (2.4, 0.0), (3.4, 0.25), (4.3, 1.0), (4.8, 2.4)]
Q.append(mc('cons', 2,
    r'一顆彈珠在一個光滑碗的碗邊 A 點由靜止釋放。A 比碗底 B 高 12 cm。碗內的 P 點比碗底高 5.0 cm，如圖所示。不計空氣阻力。彈珠經過 P 點時的速率是多少？' + GZ,
    r'A marble is released from rest at point A on the rim of a smooth bowl. A is 12 cm above the bottom B of the bowl. Point P inside the bowl is 5.0 cm above the bottom, as shown. Neglect air resistance. What is the speed of the marble when it passes P? ' + GE,
    U(v16, MS), [U(math.sqrt(2 * g * hd16), MS), U(math.sqrt(2 * g * 7), MS), U(math.sqrt(2 * g * hP16), MS)],
    r'由 A 到 P 下降 $12-5.0=7.0$ cm $=0.070$ m：$v=\sqrt{2(9.81)(0.070)}=%s$ m s$^{-1}$，選 <C>。<W0> 是在碗底的速率；<W1> 沒有把 cm 轉為 m；<W2> 用了 P 的高度而不是下降的高度。' % sf(v16),
    r'From A to P the marble drops $12-5.0=7.0$ cm $=0.070$ m: $v=\sqrt{2(9.81)(0.070)}=%s$ m s$^{-1}$, so <C>. <W0> is the speed at the bottom; <W1> does not convert cm to m; <W2> uses the height of P instead of the drop.' % sf(v16),
    fig_zh=track_fig('zh', BW, [('A', 0.0, 2.4, 'above left', '12 cm', -0.55), ('B', 2.4, 0.0, 'below', None, 0), ('P', 4.0, 0.62, 'below right', '5.0 cm', 0.65)], xr=(-1.4, 5.6)),
    fig_en=track_fig('en', BW, [('A', 0.0, 2.4, 'above left', '12 cm', -0.55), ('B', 2.4, 0.0, 'below', None, 0), ('P', 4.0, 0.62, 'below right', '5.0 cm', 0.65)], xr=(-1.4, 5.6))))

# C17
u17, h17 = 2.0, 10
v17 = math.sqrt(u17 ** 2 + 2 * g * h17)
NUM['c17'] = v17
Q.append(mc('cons', 2,
    r'一名跳水員以 2.0 m s$^{-1}$ 的速率豎直向上離開一個比水面高 10 m 的跳台，其後落入水中。不計空氣阻力，並把跳水員視作質點。跳水員入水時的速率是多少？' + GZ,
    r'A diver leaves a platform 10 m above the water vertically upwards at 2.0 m s$^{-1}$ and later falls into the water. Neglect air resistance and treat the diver as a particle. What is the speed of the diver on entering the water? ' + GE,
    U(v17, MS), [U(math.sqrt(2 * g * h17), MS), U(math.sqrt(2 * g * h17) + u17, MS), U(math.sqrt(2 * g * h17) - u17, MS)],
    r'跳水員回到跳台高度時速率仍是 2.0 m s$^{-1}$（機械能守恆）。$\frac12v^2=\frac12u^2+gh$：$v=\sqrt{2.0^2+2(9.81)(10)}=%s$ m s$^{-1}$，選 <C>。<W0> 忽略了起跳速率；<W1>、<W2> 把速率直接加減，但能量方程中加的是 $v^2$。' % sf(v17),
    r'When the diver returns to platform level the speed is again 2.0 m s$^{-1}$ (ME conserved). $\frac12v^2=\frac12u^2+gh$: $v=\sqrt{2.0^2+2(9.81)(10)}=%s$ m s$^{-1}$, so <C>. <W0> ignores the take-off speed; <W1> and <W2> add or subtract speeds directly, but the energy equation adds $v^2$.' % sf(v17)))


# ======================================================================
# 結構題（SQ）
# ======================================================================
def sledge(x, y):
    b = r'\draw[thick,fill=gray!25] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x, y + 0.25, x + 1.4, y + 0.7)
    b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f) to[out=0,in=-90] (%.2f,%.2f);' % (x - 0.1, y + 0.05, x + 1.5, y + 0.05, x + 1.75, y + 0.4)
    b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (x + 0.25, y + 0.05, x + 0.25, y + 0.25, x + 1.15, y + 0.05, x + 1.15, y + 0.25)
    return b


def car(x, y, dashed=False):
    o = 'thick,densely dashed' if dashed else 'thick,fill=gray!20'
    b = r'\draw[%s] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (
        o, x, y + 0.2, x, y + 0.6, x + 0.45, y + 0.65, x + 0.75, y + 1.0, x + 1.55, y + 1.0, x + 1.85, y + 0.6, x + 2.1, y + 0.2)
    b += r'\draw[thick,fill=white] (%.2f,%.2f) circle (0.2) (%.2f,%.2f) circle (0.2);' % (x + 0.45, y + 0.2, x + 1.65, y + 0.2)
    return b


def road_fig(L, obj, vlab, dlab, surf='road'):
    """物件以速率 vlab 開始減速，滑行 dlab 後停下（虛線為停下位置）。"""
    b = PIC + ground(-0.3, 8.0, 0, LAB[L][surf], 7.3)
    if obj == 'car':
        b += car(0.0, 0.0) + car(5.4, 0.0, True)
        b += arrow(2.3, 0.6, 3.4, 0.6, 'thick') + r'\node[above,inner sep=4pt] at (2.85,0.6) {%s};' % vlab
        b += dimh(0.0, 5.4, -0.75, dlab)
    else:
        b += sledge(0.2, 0.0) + r'\begin{scope}[densely dashed]' + sledge(5.6, 0.0) + r'\end{scope}'
        b += arrow(2.3, 0.6, 3.4, 0.6, 'thick') + r'\node[above,inner sep=4pt] at (2.85,0.6) {%s};' % vlab
        b += dimh(0.2, 5.6, -0.75, dlab)
    b += r'\node[above,font=\footnotesize] at (6.45,1.05) {%s};' % LAB[L]['rest']
    return b + END


def gate_fig(L):
    """玩具車經過光閘，其後在地氈上停下。"""
    b = PIC + ground(-0.3, 8.2, 0, '地氈' if L == 'zh' else 'carpet', 7.4)
    b += r'\draw[thick,fill=gray!25] (0.0,0.15) rectangle (1.2,0.6); \draw[thick,fill=white] (0.25,0.12) circle (0.12) (0.95,0.12) circle (0.12);'
    b += arrow(1.4, 0.4, 2.2, 0.4, 'thick')
    b += r'\draw[thick] (2.6,0) -- (2.6,1.5) -- (3.3,1.5) -- (3.3,0); \draw[thick,fill=gray!40] (2.5,1.5) rectangle (3.4,1.75);'
    b += r'\draw[densely dashed] (2.95,1.5) -- (2.95,0.05);'
    b += r'\node[above,font=\footnotesize] at (2.95,1.75) {%s};' % LAB[L]['gate']
    b += r'\draw (3.4,1.62) -- (4.2,1.62); \draw[thick] (4.2,1.3) rectangle (5.4,1.95); \node[font=\footnotesize] at (4.8,1.62) {%s};' % LAB[L]['timer']
    b += r'\draw[thick,densely dashed] (6.0,0.15) rectangle (7.2,0.6);'
    b += dimh(2.95, 6.6, -0.75, '$d$')
    return b + END


def slide_fig(L, hl, ll=None, child=True):
    """遊樂場滑梯：直斜面滑梯。"""
    a = rad(35)
    W = 4.6
    H = W * math.tan(a)
    b = PIC + ground(-0.6, W + 1.6, 0)
    b += r'\draw[very thick] (0,%.3f) -- (%.3f,0) -- (%.3f,0);' % (H, W, W + 0.9)
    b += r'\draw[thick] (0,0) -- (0,%.3f); \draw[thick] (-0.5,0) -- (-0.5,%.3f) -- (0,%.3f);' % (H, H, H)
    for k in range(1, 6):
        b += r'\draw (-0.5,%.3f) -- (0,%.3f);' % (k * H / 6, k * H / 6)
    b += r'\fill (0,%.3f) circle (1.8pt) node[above] {A}; \fill (%.3f,0) circle (1.8pt) node[above right] {B};' % (H, W)
    b += dimv(-1.0, 0, H, hl, 'left')
    b += r'\draw[gray,dashed] (-0.5,%.3f) -- (-1.15,%.3f);' % (H, H)
    if ll:
        nx, ny = math.sin(a), math.cos(a)
        o = 0.55
        b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below left,inner sep=1pt] {%s};' % (DIM, -o * nx, H - o * ny, W - o * nx, -o * ny, ll)
        b += r'\draw[gray] (0,%.3f) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (H, -o * nx * 1.15, H - o * ny * 1.15, W, W - o * nx * 1.15, -o * ny * 1.15)
    return b + END


SQ_ = []
# ---------------- loss SQ ----------------
# SQ-L1 (1)
SQ_.append(sq('loss', 1,
    r'一名學生用 60 N 的水平力推一個箱子，使它在粗糙水平地板上以勻速移動 8.0 m，如圖 1 所示。',
    r'A student pushes a box with a horizontal force of 60 N so that it moves 8.0 m at constant speed along a rough horizontal floor, as shown in Figure 1.',
    [P(2, 2, r'地板對箱子的摩擦力是多少？解釋你的答案。', r'What is the frictional force exerted by the floor on the box? Explain your answer.',
       r'60 N \quad 1A\\ 箱子以勻速移動，合力為零，所以摩擦力與推力大小相等、方向相反。 \quad 1',
       r'60 N \quad 1A\\ The box moves at constant speed so the net force is zero; friction is equal in size and opposite in direction to the push. \quad 1', '1A+1'),
     P(2, 2, r'求推力所作的功。', r'Find the work done by the push.',
       r'$W=Fs=60\times8.0$ \quad 1M\\ $=480$ J \quad 1A', r'$W=Fs=60\times8.0$ \quad 1M\\ $=480$ J \quad 1A', '1M+1A'),
     P(2, 2, r'箱子的動能沒有改變。推力所作的功轉為甚麼形式的能量？', r'The kinetic energy of the box does not change. Into what form of energy is the work done by the push converted?',
       r'克服摩擦所作的功：轉為箱子和地板（及周圍空氣）的內能 \quad 1\\ 共 480 J，因為動能和勢能都不變 \quad 1',
       r'It is work done against friction: converted into internal energy of the box and the floor (and the air) \quad 1\\ all 480 J, since KE and PE are both unchanged \quad 1', '1+1')],
    **figs(push_fig, '60 N', '', '8.0 m'), **F1))

# SQ-L2 (1)
m_l2, u_l2, d_l2 = 12, 5.0, 20
KE_l2 = 0.5 * m_l2 * u_l2 ** 2
f_l2 = KE_l2 / d_l2
NUM['sl2'] = f_l2
SQ_.append(sq('loss', 1,
    r'一架質量為 12 kg 的雪橇以 5.0 m s$^{-1}$ 在水平雪地上開始滑行，滑行 20 m 後停下，如圖 1 所示。',
    r'A sledge of mass 12 kg starts sliding at 5.0 m s$^{-1}$ on horizontal snow and stops after sliding 20 m, as shown in Figure 1.',
    [P(2, 2, r'求雪橇最初的動能。', r'Find the initial kinetic energy of the sledge.',
       r'$\text{KE}=\frac12(12)(5.0)^2$ \quad 1M\\ $=%s$ J \quad 1A' % sf(KE_l2), r'$\text{KE}=\frac12(12)(5.0)^2$ \quad 1M\\ $=%s$ J \quad 1A' % sf(KE_l2), '1M+1A'),
     P(2, 2, r'求雪地對雪橇的平均摩擦力。', r'Find the average frictional force exerted by the snow on the sledge.',
       r'$f\times20=%s$ \quad 1M\\ $f=%s$ N \quad 1A' % (sf(KE_l2), sf(f_l2)), r'$f\times20=%s$ \quad 1M\\ $f=%s$ N \quad 1A' % (sf(KE_l2), sf(f_l2)), '1M+1A'),
     P(1, 2, r'雪橇停下後，它原有的動能到了哪裏？', r'After the sledge stops, where has its original kinetic energy gone?',
       r'轉為雪橇和雪地（及空氣）的內能（部分令雪融化）。 \quad 1', r'It has become internal energy of the sledge and the snow (and the air), some of which may melt snow. \quad 1', '1')],
    **figs(road_fig, 'sledge', '5.0 m s$^{-1}$', '20 m', 'snow'), **F1))

# SQ-L3 (1) 表
F_l3 = 0.5 * 1000 * 10 ** 2 / 6.0
d_l3 = 0.5 * 1000 * 25 ** 2 / F_l3
NUM['sl3'] = d_l3
SQ_.append(sq('loss', 1,
    r'在一項剎車測試中，一輛質量為 1000 kg 的汽車在乾燥水平路面上以不同速率剎車，每次的剎車力都相同。表 1 列出結果。',
    r'In a braking test, a car of mass 1000 kg is braked at different speeds on a dry level road with the same braking force each time. Table 1 shows the results.',
    [P(2, 2, r'利用表 1 第一行數據，求剎車力。', r'Using the first row of Table 1, find the braking force.',
       r'$F\times6.0=\frac12(1000)(10)^2$ \quad 1M\\ $F=%s$ N \quad 1A' % sf(F_l3), r'$F\times6.0=\frac12(1000)(10)^2$ \quad 1M\\ $F=%s$ N \quad 1A' % sf(F_l3), '1M+1A'),
     P(2, 3, r'利用表 1 說明剎車距離與速率的平方成正比。', r'Use Table 1 to show that the braking distance is proportional to the square of the speed.',
       r'$d/v^2$：$6.0/100=24.0/400=54.0/900=0.060$ \quad 1\\ 比值恆定，所以 $d\propto v^2$（或：速率加倍，距離變為 4 倍；速率三倍，距離變為 9 倍）。 \quad 1',
       r'$d/v^2$: $6.0/100=24.0/400=54.0/900=0.060$ \quad 1\\ The ratio is constant, so $d\propto v^2$ (or: doubling the speed gives 4 times the distance; tripling gives 9 times). \quad 1', '1+1'),
     P(1, 2, r'預測汽車以 25 m s$^{-1}$ 行駛時的剎車距離。', r'Predict the braking distance when the car travels at 25 m s$^{-1}$.',
       r'$d=0.060\times25^2=%s$ m \quad 1A' % sf(d_l3, 3), r'$d=0.060\times25^2=%s$ m \quad 1A' % sf(d_l3, 3), '1A')],
    cap_zh='表 1', cap_en='Table 1',
    **tabs([['速率 / m s$^{-1}$', '10', '20', '30'], ['剎車距離 / m', '6.0', '24.0', '54.0']],
           [['speed / m s$^{-1}$', '10', '20', '30'], ['braking distance / m', '6.0', '24.0', '54.0']])))

# SQ-L4 (2) 滑梯
m_l4, h_l4, v_l4, L_l4 = 28, 2.5, 4.5, 4.0
PE_l4 = m_l4 * g * h_l4
KE_l4 = 0.5 * m_l4 * v_l4 ** 2
f_l4 = (PE_l4 - KE_l4) / L_l4
NUM['sl4'] = f_l4
SQ_.append(sq('loss', 2,
    r'一名質量為 28 kg 的小童由遊樂場滑梯頂端 A 由靜止滑下，到達底端 B 時的速率為 4.5 m s$^{-1}$。A 比 B 高 2.5 m，滑梯長 4.0 m，如圖 1 所示。' + GZ,
    r'A child of mass 28 kg slides from rest from the top A of a playground slide and reaches the bottom B at 4.5 m s$^{-1}$. A is 2.5 m above B and the slide is 4.0 m long, as shown in Figure 1. ' + GE,
    [P(1, 2, r'求小童由 A 到 B 損失的重力勢能。', r'Find the loss in gravitational potential energy of the child from A to B.',
       r'$mgh=28\times9.81\times2.5=%s$ J \quad 1A' % sf(PE_l4), r'$mgh=28\times9.81\times2.5=%s$ J \quad 1A' % sf(PE_l4), '1A'),
     P(1, 2, r'求小童在 B 點的動能。', r'Find the kinetic energy of the child at B.',
       r'$\frac12(28)(4.5)^2=%s$ J \quad 1A' % sf(KE_l4), r'$\frac12(28)(4.5)^2=%s$ J \quad 1A' % sf(KE_l4), '1A'),
     P(2, 3, r'求小童沿滑梯所受的平均摩擦力。', r'Find the average frictional force on the child along the slide.',
       r'損失的能量 $=%s-%s=%s$ J \quad 1M\\ $f=\dfrac{%s}{4.0}=%s$ N \quad 1A' % (sf(PE_l4), sf(KE_l4), sf(PE_l4 - KE_l4), sf(PE_l4 - KE_l4), sf(f_l4)),
       r'Energy lost $=%s-%s=%s$ J \quad 1M\\ $f=\dfrac{%s}{4.0}=%s$ N \quad 1A' % (sf(PE_l4), sf(KE_l4), sf(PE_l4 - KE_l4), sf(PE_l4 - KE_l4), sf(f_l4)), '1M+1A'),
     P(2, 2, r'小童改穿一條較滑的褲子再滑一次。解釋他到達 B 點的速率會怎樣改變。', r'The child slides again wearing smoother trousers. Explain how his speed at B would change.',
       r'摩擦力較小，克服摩擦損失的能量較少 \quad 1\\ 損失的勢能有較多轉為動能，所以在 B 點的速率較大。 \quad 1',
       r'Friction is smaller, so less energy is lost doing work against friction \quad 1\\ more of the PE lost becomes KE, so his speed at B is greater. \quad 1', '1+1')],
    **figs(slide_fig, '2.5 m'), **F1))

# SQ-L5 (2) 線圖
SQ_.append(sq('loss', 2,
    r'一個原本靜止的木箱在粗糙水平地面上受一個恆定水平推力推動 2.0 m，然後推力被移去，木箱繼續滑行至停下。圖 1 顯示木箱的動能隨它所行距離的變化。木箱所受的摩擦力恆定。',
    r'A crate initially at rest is pushed by a constant horizontal force for 2.0 m across a rough horizontal floor. The force is then removed and the crate slides on until it stops. Figure 1 shows how the kinetic energy of the crate varies with the distance travelled. The frictional force on the crate is constant.',
    [P(2, 2, r'利用 2.0 m 至 5.0 m 的一段，求木箱所受的摩擦力。', r'Using the part from 2.0 m to 5.0 m, find the frictional force on the crate.',
       r'$f\times(5.0-2.0)=12$ \quad 1M\\ $f=4.0$ N \quad 1A', r'$f\times(5.0-2.0)=12$ \quad 1M\\ $f=4.0$ N \quad 1A', '1M+1A'),
     P(2, 2, r'求推力的大小。', r'Find the magnitude of the pushing force.',
       r'$(F-4.0)\times2.0=12$ \quad 1M\\ $F=10$ N \quad 1A', r'$(F-4.0)\times2.0=12$ \quad 1M\\ $F=10$ N \quad 1A', '1M+1A'),
     P(2, 2, r'在整個運動中，有多少能量轉為內能？解釋你的答案。', r'How much energy is converted into internal energy during the whole motion? Explain your answer.',
       r'木箱最後靜止，推力所作的功全部用來克服摩擦 \quad 1\\ $10\times2.0=20$ J（或 $4.0\times5.0=20$ J） \quad 1A',
       r'The crate ends at rest, so all the work done by the push is used against friction \quad 1\\ $10\times2.0=20$ J (or $4.0\times5.0=20$ J) \quad 1A', '1+1A')],
    fig_zh=graph_fig('zh', [(0, 0), (2, 12), (5, 0)], 6, 16, 12, 8, '距離 / m', '動能 / J', (2, 1), (1, 2)),
    fig_en=graph_fig('en', [(0, 0), (2, 12), (5, 0)], 6, 16, 12, 8, 'distance / m', 'KE / J', (2, 1), (1, 2)), **F1))

# SQ-L6 (2) 斜面上滑
m_l6, u_l6, a_l6, s_l6 = 0.80, 5.0, 30, 1.8
KE_l6 = 0.5 * m_l6 * u_l6 ** 2
PE_l6 = m_l6 * g * s_l6 * math.sin(rad(a_l6))
f_l6 = (KE_l6 - PE_l6) / s_l6
NUM['sl6'] = f_l6
SQ_.append(sq('loss', 2,
    r'一個質量為 0.80 kg 的木塊以 5.0 m s$^{-1}$ 由一個粗糙斜面的底部沿斜面向上滑，斜面與水平成 $30^\circ$。木塊沿斜面滑行 1.8 m 後瞬時停下，如圖 1 所示。' + GZ,
    r'A block of mass 0.80 kg is projected up a rough slope from the bottom at 5.0 m s$^{-1}$. The slope makes $30^\circ$ with the horizontal. The block comes momentarily to rest after sliding 1.8 m along the slope, as shown in Figure 1. ' + GE,
    [P(2, 2, r'求木塊所得的重力勢能。', r'Find the gain in gravitational potential energy of the block.',
       r'$h=1.8\sin30^\circ=0.90$ m \quad 1M\\ $mgh=0.80\times9.81\times0.90=%s$ J \quad 1A' % sf(PE_l6),
       r'$h=1.8\sin30^\circ=0.90$ m \quad 1M\\ $mgh=0.80\times9.81\times0.90=%s$ J \quad 1A' % sf(PE_l6), '1M+1A'),
     P(2, 3, r'求木塊所受的平均摩擦力。', r'Find the average frictional force on the block.',
       r'損失的能量 $=\frac12(0.80)(5.0)^2-%s=10.0-%s=%s$ J \quad 1M\\ $f=\dfrac{%s}{1.8}=%s$ N \quad 1A' % (sf(PE_l6), sf(PE_l6), sf(KE_l6 - PE_l6), sf(KE_l6 - PE_l6), sf(f_l6)),
       r'Energy lost $=\frac12(0.80)(5.0)^2-%s=10.0-%s=%s$ J \quad 1M\\ $f=\dfrac{%s}{1.8}=%s$ N \quad 1A' % (sf(PE_l6), sf(PE_l6), sf(KE_l6 - PE_l6), sf(KE_l6 - PE_l6), sf(f_l6)), '1M+1A'),
     P(2, 3, r'木塊其後沿斜面滑回底部。它回到底部時的速率會大於、等於還是小於 5.0 m s$^{-1}$？解釋你的答案。',
       r'The block then slides back down to the bottom. Will its speed on returning to the bottom be greater than, equal to or less than 5.0 m s$^{-1}$? Explain your answer.',
       r'小於 5.0 m s$^{-1}$ \quad 1\\ 下滑時摩擦力再次作負功，機械能再損失，回到底部時動能小於最初的 10.0 J。 \quad 1',
       r'Less than 5.0 m s$^{-1}$ \quad 1\\ Friction does negative work again on the way down, so more ME is lost and the KE at the bottom is less than the original 10.0 J. \quad 1', '1+1')],
    **figs(incline_fig, 30, '0.80 kg', 0.22, 'up', None), **F1))

# SQ-L7 (3) 單車下坡剎車發熱
m_l7, h_l7, fr_l7, mr_l7, c_l7 = 90, 120, 0.60, 1.2, 900
E_l7 = m_l7 * g * h_l7
dT_l7 = fr_l7 * E_l7 / (mr_l7 * c_l7)
NUM['sl7'] = dT_l7
SQ_.append(sq('loss', 3,
    r'一名騎單車者（連單車總質量 90 kg）沿一條長下坡路以勻速駛下，期間一直使用剎車，下降的豎直高度為 120 m。' + GZ,
    r'A cyclist (total mass with the bicycle 90 kg) rides down a long hill at constant speed, braking all the way. The vertical height descended is 120 m. ' + GE,
    [P(2, 3, r'解釋為何騎單車者損失的重力勢能全部轉為其他形式的能量，而不是轉為動能。', r'Explain why all the gravitational potential energy lost by the cyclist is converted into other forms of energy and not into kinetic energy.',
       r'速率不變，所以動能不變 \quad 1\\ 損失的勢能用來克服剎車的摩擦和空氣阻力，轉為內能（及少量聲能）。 \quad 1',
       r'The speed is constant, so the KE does not change \quad 1\\ The PE lost is used to do work against brake friction and air resistance, becoming internal energy (and a little sound). \quad 1', '1+1'),
     P(2, 2, r'求損失的重力勢能。', r'Find the loss in gravitational potential energy.',
       r'$mgh=90\times9.81\times120$ \quad 1M\\ $=%s$ J \quad 1A' % sci(E_l7), r'$mgh=90\times9.81\times120$ \quad 1M\\ $=%s$ J \quad 1A' % sci(E_l7), '1M+1A'),
     P(3, 3, r'假設損失的勢能有 60\% 轉為兩個鋁製車輪框的內能。兩個車輪框的總質量為 1.2 kg，鋁的比熱容為 900 J kg$^{-1}$ °C$^{-1}$。求車輪框的溫度上升。',
       r'Assume that 60\% of the PE lost becomes internal energy of the two aluminium wheel rims. The total mass of the two rims is 1.2 kg and the specific heat capacity of aluminium is 900 J kg$^{-1}$ °C$^{-1}$. Find the rise in temperature of the rims.',
       r'$0.60\times%s=1.2\times900\times\Delta T$ \quad 1M+1M\\ $\Delta T=%s$ °C \quad 1A\\（實際上車輪框同時向空氣散熱，溫度升幅會較小。）' % (sci(E_l7), sf(dT_l7)),
       r'$0.60\times%s=1.2\times900\times\Delta T$ \quad 1M+1M\\ $\Delta T=%s$ °C \quad 1A\\ (In practice the rims also lose heat to the air, so the rise would be smaller.)' % (sci(E_l7), sf(dT_l7)), '2M+1A')]))

# SQ-L8 (2) 箭射入標靶
m_l8, u_l8, d_l8 = 0.025, 60, 0.15
KE_l8 = 0.5 * m_l8 * u_l8 ** 2
F_l8 = KE_l8 / d_l8
NUM['sl8'] = F_l8
SQ_.append(sq('loss', 2,
    r'一枝質量為 25 g 的箭以 60 m s$^{-1}$ 水平射入一個固定的泡沫標靶，在標靶內前進 15 cm 後停下。',
    r'An arrow of mass 25 g travelling horizontally at 60 m s$^{-1}$ hits a fixed foam target and stops after penetrating 15 cm into it.',
    [P(1, 2, r'求箭射入標靶前的動能。', r'Find the kinetic energy of the arrow before it hits the target.',
       r'$\frac12(0.025)(60)^2=%s$ J \quad 1A' % sf(KE_l8), r'$\frac12(0.025)(60)^2=%s$ J \quad 1A' % sf(KE_l8), '1A'),
     P(2, 2, r'求標靶對箭的平均阻力。', r'Find the average resistive force of the target on the arrow.',
       r'$F\times0.15=%s$ \quad 1M\\ $F=%s$ N \quad 1A' % (sf(KE_l8), sf(F_l8)), r'$F\times0.15=%s$ \quad 1M\\ $F=%s$ N \quad 1A' % (sf(KE_l8), sf(F_l8)), '1M+1A'),
     P(2, 2, r'若箭以 30 m s$^{-1}$ 射入同一標靶，而平均阻力不變，預測箭射入的深度。', r'If the arrow hits the same target at 30 m s$^{-1}$ and the average resistive force is unchanged, predict the depth of penetration.',
       r'深度與 $v^2$ 成正比：速率減半，深度變為 $\frac14$ \quad 1M\\ $\frac14\times15=3.75$ cm（約 3.8 cm） \quad 1A',
       r'Depth $\propto v^2$: halving the speed makes the depth $\frac14$ \quad 1M\\ $\frac14\times15=3.75$ cm (about 3.8 cm) \quad 1A', '1M+1A')]))

# SQ-L9 (2) 滑雪 + 粗糙平地
m_l9, h_l9, f_l9 = 65, 18, 150
vB_l9 = math.sqrt(2 * g * h_l9)
d_l9 = m_l9 * g * h_l9 / f_l9
NUM['sl9'] = d_l9
TR_l9 = [(0.0, 3.0), (0.9, 1.9), (2.0, 0.6), (3.0, 0.0), (7.6, 0.0)]
PT_l9 = [('A', 0.0, 3.0, 'above right', '18 m', -0.6), ('B', 3.1, 0.0, 'below', None, 0)]
SQ_.append(sq('loss', 2,
    r'一名質量為 65 kg 的滑雪者在雪坡上的 A 點由靜止滑下。A 比坡底 B 高 18 m，雪坡可視為光滑。滑雪者經過 B 點後進入一段粗糙的水平雪地，雪地對他的摩擦力恆為 150 N，如圖 1 所示。不計空氣阻力。' + GZ,
    r'A skier of mass 65 kg starts from rest at point A on a snow slope. A is 18 m above the bottom B of the slope, and the slope can be treated as smooth. After passing B the skier moves onto a rough horizontal stretch of snow where the frictional force on him is constant at 150 N, as shown in Figure 1. Neglect air resistance. ' + GE,
    [P(2, 2, r'求滑雪者在 B 點的速率。', r'Find the speed of the skier at B.',
       r'$\frac12mv^2=mgh$，$v=\sqrt{2(9.81)(18)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vB_l9),
       r'$\frac12mv^2=mgh$, $v=\sqrt{2(9.81)(18)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vB_l9), '1M+1A'),
     P(2, 2, r'求滑雪者在粗糙雪地上滑行多遠後停下。', r'Find how far the skier slides on the rough snow before stopping.',
       r'$150\,d=65\times9.81\times18$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(d_l9), r'$150\,d=65\times9.81\times18$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(d_l9), '1M+1A'),
     P(2, 3, r'另一名較重的滑雪者由 A 點靜止滑下。若雪地對他的摩擦力也是 150 N，他在雪地上的滑行距離會較長、相同還是較短？解釋你的答案。',
       r'A heavier skier starts from rest at A. If the frictional force on him on the rough snow is also 150 N, will his sliding distance on the snow be longer, the same or shorter? Explain your answer.',
       r'較長 \quad 1\\ 他在 B 點的速率相同，但質量較大，動能 $mgh$ 較大；摩擦力相同，所以需要較長的距離才能把動能全部轉為內能。 \quad 1',
       r'Longer \quad 1\\ His speed at B is the same but his mass is larger, so his KE ($mgh$) is larger; with the same friction he needs a longer distance to convert all the KE into internal energy. \quad 1', '1+1')],
    fig_zh=track_fig('zh', TR_l9, PT_l9, rough=(3.1, 7.4), xr=(-1.3, 7.8)),
    fig_en=track_fig('en', TR_l9, PT_l9, rough=(3.1, 7.4), xr=(-1.3, 7.8)), **F1))

# SQ-L10 (2) 行李箱斜拉
T_l10, a_l10, d_l10 = 50, 35, 30
Fx_l10 = T_l10 * math.cos(rad(a_l10))
NUM['sl10'] = Fx_l10 * d_l10
SQ_.append(sq('loss', 2,
    r'一名旅客用一條與水平成 $35^\circ$ 的拉帶，拉着行李箱沿水平地面以勻速前進 30 m，拉帶的張力為 50 N，如圖 1 所示。',
    r'A traveller pulls a suitcase 30 m along a horizontal floor at constant speed using a strap at $35^\circ$ to the horizontal. The tension in the strap is 50 N, as shown in Figure 1.',
    [P(1, 2, r'求張力的水平分量。', r'Find the horizontal component of the tension.',
       r'$50\cos35^\circ=%s$ N \quad 1A' % sf(Fx_l10), r'$50\cos35^\circ=%s$ N \quad 1A' % sf(Fx_l10), '1A'),
     P(1, 2, r'行李箱所受的摩擦力是多少？', r'What is the frictional force on the suitcase?',
       r'%s N（勻速，水平方向合力為零） \quad 1A' % sf(Fx_l10), r'%s N (constant speed, so the net horizontal force is zero) \quad 1A' % sf(Fx_l10), '1A'),
     P(2, 2, r'求在這段時間內因摩擦而轉為內能的能量。', r'Find the energy converted into internal energy by friction during this time.',
       r'$%s\times30$ \quad 1M\\ $=%s$ J \quad 1A' % (sf(Fx_l10), sf(Fx_l10 * d_l10)), r'$%s\times30$ \quad 1M\\ $=%s$ J \quad 1A' % (sf(Fx_l10), sf(Fx_l10 * d_l10)), '1M+1A'),
     P(1, 2, r'張力的豎直分量有沒有對行李箱作功？解釋你的答案。', r'Does the vertical component of the tension do work on the suitcase? Explain your answer.',
       r'沒有，因為豎直分量與行李箱的（水平）位移垂直。 \quad 1', r'No, because the vertical component is perpendicular to the (horizontal) displacement of the suitcase. \quad 1', '1')],
    **figs(pull_fig, 35, '50 N', '', '30 m'), **F1))

# SQ-L11 (2) 光閘實驗
m_l11, v_l11, d_l11 = 0.25, 1.6, 0.80
f_l11 = 0.5 * m_l11 * v_l11 ** 2 / d_l11
NUM['sl11'] = f_l11
SQ_.append(sq('loss', 2,
    r'一名學生想找出一輛玩具車在地氈上滾動時所受的平均阻力。玩具車被推一下後經過一個光閘，然後在地氈上滾動至停下，如圖 1 所示。光閘與玩具車停下位置的距離為 $d$。',
    r'A student wants to find the average resistive force on a toy car rolling on a carpet. The toy car is given a push, passes through a light gate and then rolls on the carpet until it stops, as shown in Figure 1. The distance between the light gate and the stopping position of the car is $d$.',
    [P(3, 4, r'描述學生如何量度所需的數據，以求出玩具車經過光閘時的動能。', r'Describe how the student can measure the data needed to find the kinetic energy of the toy car when it passes the light gate.',
       r'用電子秤量度玩具車的質量 $m$ \quad 1\\ 量度擋光片（或車身）的長度 $l$，由計時器讀出擋光時間 $t$ \quad 1\\ $v=l/t$，$\text{KE}=\frac12mv^2$ \quad 1',
       r'Measure the mass $m$ of the car with an electronic balance \quad 1\\ Measure the length $l$ of the card (or car) that cuts the beam and read the time $t$ from the timer \quad 1\\ $v=l/t$ and $\text{KE}=\frac12mv^2$ \quad 1', '1+1+1'),
     P(2, 2, r'玩具車的質量為 0.25 kg，經過光閘時的速率為 1.6 m s$^{-1}$，$d=0.80$ m。求平均阻力。', r'The mass of the car is 0.25 kg, its speed at the light gate is 1.6 m s$^{-1}$ and $d=0.80$ m. Find the average resistive force.',
       r'$f\times0.80=\frac12(0.25)(1.6)^2$ \quad 1M\\ $f=%s$ N \quad 1A' % sf(f_l11, 2), r'$f\times0.80=\frac12(0.25)(1.6)^2$ \quad 1M\\ $f=%s$ N \quad 1A' % sf(f_l11, 2), '1M+1A'),
     P(1, 2, r'建議一個改善這實驗準確度的方法。', r'Suggest one way to improve the accuracy of this experiment.',
       r'重複實驗多次（用不同的推動速率）並取平均值；或確保地氈平坦水平。 \quad 1', r'Repeat several times (with different pushes) and take the average; or make sure the carpet is flat and level. \quad 1', '1')],
    **figs(gate_fig), **F1))

# SQ-L12 (1) 降落傘
m_l12, v_l12, h_l12 = 72, 4.5, 150
E_l12 = m_l12 * g * h_l12
NUM['sl12'] = E_l12
SQ_.append(sq('loss', 1,
    r'一名跳傘員（連裝備總質量 72 kg）打開降落傘後，以 4.5 m s$^{-1}$ 的勻速豎直下降 150 m。' + GZ,
    r'A parachutist (total mass with equipment 72 kg) descends vertically at a constant speed of 4.5 m s$^{-1}$ through 150 m after opening the parachute. ' + GE,
    [P(2, 2, r'作用於跳傘員的空氣阻力是多少？解釋你的答案。', r'What is the air resistance acting on the parachutist? Explain your answer.',
       r'$72\times9.81=%s$ N \quad 1A\\ 勻速下降，合力為零，空氣阻力等於重量。 \quad 1' % sf(m_l12 * g),
       r'$72\times9.81=%s$ N \quad 1A\\ At constant speed the net force is zero, so air resistance equals the weight. \quad 1' % sf(m_l12 * g), '1A+1'),
     P(2, 2, r'求在這 150 m 內轉為內能的能量。', r'Find the energy converted into internal energy during these 150 m.',
       r'動能不變，損失的勢能全部轉為內能 \quad 1M\\ $72\times9.81\times150=%s$ J \quad 1A' % sci(E_l12),
       r'KE is unchanged, so all the PE lost becomes internal energy \quad 1M\\ $72\times9.81\times150=%s$ J \quad 1A' % sci(E_l12), '1M+1A'),
     P(1, 2, r'跳傘員的機械能是否守恆？解釋你的答案。', r'Is the mechanical energy of the parachutist conserved? Explain your answer.',
       r'不守恆：動能不變但勢能減少，機械能減少（空氣阻力作負功）。 \quad 1', r'No: KE stays the same but PE decreases, so ME decreases (air resistance does negative work). \quad 1', '1')]))

# SQ-L13 (2) 表：斜面三點
m_l13 = 2.0
rows13 = [('P', 3.0, 0.0), ('Q', 1.5, 3.6), ('R', 0.0, 5.0)]
ME13 = [m_l13 * g * h + 0.5 * m_l13 * v ** 2 for _, h, v in rows13]
NUM['sl13'] = ME13
SQ_.append(sq('loss', 2,
    r'一個質量為 2.0 kg 的箱子由靜止開始，沿一個粗糙斜面由 P 點滑到 Q 點，再滑到底部的 R 點。PQ 和 QR 的長度相等。表 1 顯示箱子在各點離地的高度及速率。' + GZ,
    r'A box of mass 2.0 kg starts from rest and slides down a rough slope from P to Q and then to R at the bottom. PQ and QR are equal in length. Table 1 shows the height above the ground and the speed of the box at each point. ' + GE,
    [P(3, 4, r'求箱子在 P、Q 和 R 的機械能（取地面的勢能為零）。', r'Find the mechanical energy of the box at P, Q and R (take PE at the ground as zero).',
       r'P：$2.0\times9.81\times3.0=%s$ J \quad 1\\ Q：$2.0\times9.81\times1.5+\frac12(2.0)(3.6)^2=%s$ J \quad 1\\ R：$\frac12(2.0)(5.0)^2=%s$ J \quad 1' % tuple(sf(x) for x in ME13),
       r'P: $2.0\times9.81\times3.0=%s$ J \quad 1\\ Q: $2.0\times9.81\times1.5+\frac12(2.0)(3.6)^2=%s$ J \quad 1\\ R: $\frac12(2.0)(5.0)^2=%s$ J \quad 1' % tuple(sf(x) for x in ME13), '1+1+1'),
     P(2, 2, r'求箱子由 P 到 Q 及由 Q 到 R 所損失的能量。', r'Find the energy lost by the box from P to Q and from Q to R.',
       r'P 到 Q：$%s$ J \quad 1\\ Q 到 R：$%s$ J \quad 1' % (sf(ME13[0] - ME13[1]), sf(ME13[1] - ME13[2])),
       r'P to Q: $%s$ J \quad 1\\ Q to R: $%s$ J \quad 1' % (sf(ME13[0] - ME13[1]), sf(ME13[1] - ME13[2])), '1+1'),
     P(1, 2, r'一名學生說：「箱子所受的摩擦力在整段斜面上大致不變。」根據 (b) 的結果評論他的說法。', r'A student says, ‘The frictional force on the box is roughly constant along the whole slope.’ Comment on this statement using your results in (b).',
       r'兩段距離相等，損失的能量（約 16.5 J 和 17.4 J）相近，所以 $f=E/s$ 大致不變，說法合理。 \quad 1',
       r'The two distances are equal and the energy losses (about 16.5 J and 17.4 J) are similar, so $f=E/s$ is roughly constant; the statement is reasonable. \quad 1', '1')],
    cap_zh='表 1', cap_en='Table 1',
    **tabs([['位置', 'P', 'Q', 'R'], ['離地高度 / m', '3.0', '1.5', '0'], ['速率 / m s$^{-1}$', '0', '3.6', '5.0']],
           [['position', 'P', 'Q', 'R'], ['height above ground / m', '3.0', '1.5', '0'], ['speed / m s$^{-1}$', '0', '3.6', '5.0']])))


# SQ-L14 (3) 汽車關掉引擎滑上斜坡
m_l14, u_l14, a_l14, f_l14 = 900, 20, 6.0, 600
sn14 = math.sin(rad(a_l14))
s_l14 = 0.5 * m_l14 * u_l14 ** 2 / (m_l14 * g * sn14 + f_l14)
h_l14 = s_l14 * sn14
NUM['sl14'] = s_l14
SQ_.append(sq('loss', 3,
    r'一輛質量為 900 kg 的汽車以 20 m s$^{-1}$ 駛到一段斜坡的坡底時，司機把引擎關掉（不剎車），汽車沿斜坡向上滑行直至瞬時停下。斜坡與水平成 $6.0^\circ$，作用於汽車的阻力（沿斜坡向下）恆為 600 N，如圖 1 所示。' + GZ,
    r'A car of mass 900 kg reaches the bottom of a slope at 20 m s$^{-1}$. The driver switches off the engine (without braking) and the car coasts up the slope until it comes momentarily to rest. The slope makes $6.0^\circ$ with the horizontal and the resistive force on the car (down the slope) is constant at 600 N, as shown in Figure 1. ' + GE,
    [P(1, 2, r'求汽車在坡底的動能。', r'Find the kinetic energy of the car at the bottom of the slope.',
       r'$\frac12(900)(20)^2=1.80\times10^{5}$ J \quad 1A', r'$\frac12(900)(20)^2=1.80\times10^{5}$ J \quad 1A', '1A'),
     P(3, 4, r'設汽車沿斜坡滑行的距離為 $s$。寫出一條能量方程，並求 $s$。', r'Let $s$ be the distance the car coasts along the slope. Write down an energy equation and find $s$.',
       r'$\frac12mu^2=mgs\sin6.0^\circ+fs$ \quad 1M\\ $1.80\times10^{5}=(900\times9.81\times\sin6.0^\circ+600)s=%s\,s$ \quad 1M\\ $s=%s$ m \quad 1A' % (sf(m_l14 * g * sn14 + f_l14, 4), sf(s_l14)),
       r'$\frac12mu^2=mgs\sin6.0^\circ+fs$ \quad 1M\\ $1.80\times10^{5}=(900\times9.81\times\sin6.0^\circ+600)s=%s\,s$ \quad 1M\\ $s=%s$ m \quad 1A' % (sf(m_l14 * g * sn14 + f_l14, 4), sf(s_l14)), '2M+1A'),
     P(2, 2, r'求汽車在這段時間內有多少能量轉為內能。', r'Find how much energy is converted into internal energy during this time.',
       r'$fs=600\times%s$ \quad 1M\\ $=%s$ J \quad 1A' % (sf(s_l14), sci(f_l14 * s_l14)),
       r'$fs=600\times%s$ \quad 1M\\ $=%s$ J \quad 1A' % (sf(s_l14), sci(f_l14 * s_l14)), '1M+1A'),
     P(1, 2, r'若斜坡是沒有阻力的，汽車滑行的距離會怎樣改變？', r'If there were no resistive force, how would the distance coasted change?',
       r'距離較長（全部動能只轉為勢能）。 \quad 1', r'The distance would be longer (all the KE would become PE only). \quad 1', '1')],
    **figs(incline_fig, 18, '', 0.32, 'up', None, ang_lab=False), **F1,
    zh_after=r'（圖不按比例，斜坡傾角為 $6.0^\circ$。）', en_after=r'(Not to scale; the slope is inclined at $6.0^\circ$.)'))

# SQ-L15 (1) 書本滑行
m_l15, u_l15, d_l15 = 0.30, 2.0, 1.5
KE_l15 = 0.5 * m_l15 * u_l15 ** 2
f_l15 = KE_l15 / d_l15
NUM['sl15'] = f_l15
SQ_.append(sq('loss', 1,
    r'小明把一本質量為 0.30 kg 的書以 2.0 m s$^{-1}$ 沿水平桌面推出，書滑行 1.5 m 後停下。',
    r'Siu Ming pushes a book of mass 0.30 kg across a horizontal table at 2.0 m s$^{-1}$. The book slides 1.5 m before it stops.',
    [P(1, 2, r'求書最初的動能。', r'Find the initial kinetic energy of the book.',
       r'$\frac12(0.30)(2.0)^2=%s$ J \quad 1A' % sf(KE_l15, 2), r'$\frac12(0.30)(2.0)^2=%s$ J \quad 1A' % sf(KE_l15, 2), '1A'),
     P(2, 2, r'求桌面對書的平均摩擦力。', r'Find the average frictional force of the table on the book.',
       r'$f\times1.5=%s$ \quad 1M\\ $f=%s$ N \quad 1A' % (sf(KE_l15, 2), sf(f_l15, 2)), r'$f\times1.5=%s$ \quad 1M\\ $f=%s$ N \quad 1A' % (sf(KE_l15, 2), sf(f_l15, 2)), '1M+1A'),
     P(1, 2, r'摩擦力對書所作的功是正功還是負功？寫出它的數值。', r'Is the work done by friction on the book positive or negative? State its value.',
       r'負功，$-%s$ J \quad 1' % sf(KE_l15, 2), r'Negative, $-%s$ J \quad 1' % sf(KE_l15, 2), '1')]))

# SQ-L16 (2) 表：冰面與石屎地
m_l16, u_l16 = 0.16, 4.0
KE_l16 = 0.5 * m_l16 * u_l16 ** 2
f_ice, f_con = KE_l16 / 40, KE_l16 / 2.0
NUM['sl16'] = (f_ice, f_con)
SQ_.append(sq('loss', 2,
    r'一個質量為 0.16 kg 的冰球分別在冰面和石屎地面上以 4.0 m s$^{-1}$ 開始滑行，直至停下。表 1 顯示兩次的滑行距離。',
    r'An ice hockey puck of mass 0.16 kg starts sliding at 4.0 m s$^{-1}$ on ice and, separately, on a concrete floor, until it stops. Table 1 shows the sliding distances.',
    [P(2, 3, r'求冰球在兩種表面上所受的平均摩擦力。', r'Find the average frictional force on the puck on each surface.',
       r'$\text{KE}=\frac12(0.16)(4.0)^2=1.28$ J \quad 1M\\ 冰面：$1.28/40=%s$ N；石屎：$1.28/2.0=%s$ N \quad 1A' % (sf(f_ice), sf(f_con)),
       r'$\text{KE}=\frac12(0.16)(4.0)^2=1.28$ J \quad 1M\\ Ice: $1.28/40=%s$ N; concrete: $1.28/2.0=%s$ N \quad 1A' % (sf(f_ice), sf(f_con)), '1M+1A'),
     P(2, 2, r'比較冰球在兩種表面上滑行至停下期間轉為內能的能量。解釋你的答案。', r'Compare the energy converted into internal energy in the two cases while the puck slides to rest. Explain your answer.',
       r'相同（都是 1.28 J） \quad 1\\ 兩次冰球都由相同的動能減至零，全部動能都轉為內能；只是在石屎地面上轉換得較快（距離較短）。 \quad 1',
       r'The same (1.28 J each) \quad 1\\ In both cases the puck loses the same KE down to zero, all of which becomes internal energy; on concrete it happens over a shorter distance. \quad 1', '1+1'),
     P(1, 2, r'若冰球在冰面上以 8.0 m s$^{-1}$ 開始滑行，預測它的滑行距離。', r'If the puck starts sliding on ice at 8.0 m s$^{-1}$, predict its sliding distance.',
       r'速率加倍，動能變 4 倍，距離 $=4\times40=160$ m \quad 1A', r'Doubling the speed makes the KE 4 times, so distance $=4\times40=160$ m \quad 1A', '1A')],
    cap_zh='表 1', cap_en='Table 1',
    **tabs([['表面', '冰面', '石屎地面'], ['滑行距離 / m', '40', '2.0']],
           [['surface', 'ice', 'concrete'], ['sliding distance / m', '40', '2.0']])))

# SQ-L17 (3) 停車距離表
m_l17, F_l17, tr_l17 = 1500, 9000, 0.70
def br17(v, F=F_l17):
    return 0.5 * m_l17 * v ** 2 / F
th17 = 15 * tr_l17
b17 = br17(15)
NUM['sl17'] = (th17, b17)
SQ_.append(sq('loss', 3,
    r'一輛質量為 1500 kg 的汽車在水平路上行駛。司機的反應時間為 0.70 s，在乾燥路面上剎車力恆為 9000 N。停車距離 $=$ 思考距離 $+$ 剎車距離。表 1 列出汽車在兩個速率下的部分數據。',
    r'A car of mass 1500 kg travels on a level road. The driver’s reaction time is 0.70 s and the braking force on a dry road is constant at 9000 N. Stopping distance $=$ thinking distance $+$ braking distance. Table 1 shows some data for the car at two speeds.',
    [P(2, 3, r'求表 1 中的 $x$ 和 $y$。', r'Find $x$ and $y$ in Table 1.',
       r'$x=15\times0.70=%s$ m \quad 1A\\ $y=\dfrac{\frac12(1500)(15)^2}{9000}=%s$ m \quad 1A' % (sf(th17), sf(b17)),
       r'$x=15\times0.70=%s$ m \quad 1A\\ $y=\dfrac{\frac12(1500)(15)^2}{9000}=%s$ m \quad 1A' % (sf(th17), sf(b17)), '1A+1A'),
     P(2, 3, r'司機飲酒後反應時間增至兩倍。求汽車以 30 m s$^{-1}$ 行駛時的停車距離。', r'After drinking alcohol, the driver’s reaction time doubles. Find the stopping distance when the car travels at 30 m s$^{-1}$.',
       r'思考距離 $=30\times1.40=42.0$ m \quad 1M\\ 停車距離 $=42.0+%s=%s$ m \quad 1A' % (sf(br17(30)), sf(42 + br17(30))),
       r'Thinking distance $=30\times1.40=42.0$ m \quad 1M\\ Stopping distance $=42.0+%s=%s$ m \quad 1A' % (sf(br17(30)), sf(42 + br17(30))), '1M+1A'),
     P(3, 4, r'在濕滑路面上，剎車力減至 6000 N。解釋為何濕滑路面上的剎車距離較長，並求汽車以 30 m s$^{-1}$ 行駛時的剎車距離。',
       r'On a wet road the braking force falls to 6000 N. Explain why the braking distance is longer on a wet road, and find the braking distance when the car travels at 30 m s$^{-1}$.',
       r'汽車的動能相同，剎車力較小，要較長的距離才能作相同的功把動能減至零 \quad 1\\ $6000\,d=\frac12(1500)(30)^2$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(br17(30, 6000)),
       r'The KE of the car is the same but the braking force is smaller, so a longer distance is needed to do the same work to remove the KE \quad 1\\ $6000\,d=\frac12(1500)(30)^2$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(br17(30, 6000)), '1+1M+1A')],
    cap_zh='表 1', cap_en='Table 1',
    **tabs([['速率 / m s$^{-1}$', '思考距離 / m', '剎車距離 / m'], ['15', '$x$', '$y$'], ['30', '%s' % sf(30 * tr_l17), '%s' % sf(br17(30))]],
           [['speed / m s$^{-1}$', 'thinking distance / m', 'braking distance / m'], ['15', '$x$', '$y$'], ['30', '%s' % sf(30 * tr_l17), '%s' % sf(br17(30))]])))

# SQ-L18 (2) 石塊沿山坡滑下
m_l18, L_l18, h_l18, v_l18 = 200, 40, 12, 8.0
PE18 = m_l18 * g * h_l18
KE18 = 0.5 * m_l18 * v_l18 ** 2
f18 = (PE18 - KE18) / L_l18
d18 = KE18 / f18
NUM['sl18'] = (f18, d18)
SQ_.append(sq('loss', 2,
    r'一塊質量為 200 kg 的石塊由靜止開始沿一個粗糙山坡滑下 40 m，期間下降了 12 m 的豎直高度，到達坡底時的速率為 8.0 m s$^{-1}$，如圖 1 所示。' + GZ,
    r'A rock of mass 200 kg starts from rest and slides 40 m down a rough hillside, descending a vertical height of 12 m. Its speed at the bottom is 8.0 m s$^{-1}$, as shown in Figure 1. ' + GE,
    [P(2, 3, r'求石塊在滑下期間損失的機械能。', r'Find the mechanical energy lost by the rock as it slides down.',
       r'$mgh-\frac12mv^2=%s-%s$ \quad 1M\\ $=%s$ J \quad 1A' % (sf(PE18, 4), sf(KE18, 4), sf(PE18 - KE18)),
       r'$mgh-\frac12mv^2=%s-%s$ \quad 1M\\ $=%s$ J \quad 1A' % (sf(PE18, 4), sf(KE18, 4), sf(PE18 - KE18)), '1M+1A'),
     P(1, 2, r'求山坡對石塊的平均摩擦力。', r'Find the average frictional force of the hillside on the rock.',
       r'$f=\dfrac{%s}{40}=%s$ N \quad 1A' % (sf(PE18 - KE18), sf(f18)), r'$f=\dfrac{%s}{40}=%s$ N \quad 1A' % (sf(PE18 - KE18), sf(f18)), '1A'),
     P(2, 2, r'石塊到達坡底後在水平地面上滑行，所受的摩擦力與 (b) 的答案相同。求石塊在水平地面上滑行多遠後停下。',
       r'After reaching the bottom, the rock slides along horizontal ground with the same frictional force as in (b). Find how far it slides on the ground before stopping.',
       r'$%s\,d=\frac12(200)(8.0)^2=6400$ \quad 1M\\ $d=%s$ m \quad 1A' % (sf(f18), sf(d18)), r'$%s\,d=\frac12(200)(8.0)^2=6400$ \quad 1M\\ $d=%s$ m \quad 1A' % (sf(f18), sf(d18)), '1M+1A')],
    **figs(incline_fig, 17.5, '', 0.85, 'down', '40 m', '12 m', ang_lab=False), **F1))

# SQ-L19 (1) 單車滑行
m_l19, u_l19, d_l19 = 75, 8.0, 64
KE_l19 = 0.5 * m_l19 * u_l19 ** 2
f_l19 = KE_l19 / d_l19
NUM['sl19'] = f_l19
SQ_.append(sq('loss', 1,
    r'一名騎單車者（連單車總質量 75 kg）在水平路上以 8.0 m s$^{-1}$ 前進時停止踏單車，單車滑行 64 m 後停下。',
    r'A cyclist (total mass with the bicycle 75 kg) stops pedalling while moving at 8.0 m s$^{-1}$ on a level road. The bicycle rolls 64 m before it stops.',
    [P(1, 2, r'求騎單車者和單車最初的動能。', r'Find the initial kinetic energy of the cyclist and the bicycle.',
       r'$\frac12(75)(8.0)^2=%s$ J \quad 1A' % sf(KE_l19), r'$\frac12(75)(8.0)^2=%s$ J \quad 1A' % sf(KE_l19), '1A'),
     P(2, 2, r'求作用於騎單車者和單車的平均阻力。', r'Find the average resistive force on the cyclist and the bicycle.',
       r'$f\times64=%s$ \quad 1M\\ $f=%s$ N \quad 1A' % (sf(KE_l19), sf(f_l19)), r'$f\times64=%s$ \quad 1M\\ $f=%s$ N \quad 1A' % (sf(KE_l19), sf(f_l19)), '1M+1A'),
     P(1, 2, r'若騎單車者在一段上坡路上以同一速率停止踏單車，單車會在較短還是較長的距離內停下？簡單解釋。',
       r'If the cyclist stops pedalling at the same speed on an uphill road, will the bicycle stop in a shorter or longer distance? Explain briefly.',
       r'較短：動能除了用來克服阻力，還有部分轉為重力勢能。 \quad 1', r'Shorter: part of the KE is converted into PE as well as being used against resistance. \quad 1', '1')]))

# SQ-L20 (3) 路軌中間有粗糙段，來回多次
m_l20, h_l20, f_l20, L_l20 = 0.10, 1.2, 0.60, 0.50
E_l20 = m_l20 * g * h_l20
vB_l20 = math.sqrt(2 * g * h_l20)
E_after = E_l20 - f_l20 * L_l20
hmax20 = E_after / (m_l20 * g)
npass = E_l20 / (f_l20 * L_l20)
NUM['sl20'] = (vB_l20, hmax20, npass)
TR_l20 = [(0.0, 3.0), (0.9, 1.6), (1.9, 0.3), (2.8, 0.0), (4.8, 0.0), (5.7, 0.3), (6.7, 1.6), (7.6, 3.0)]
PT_l20 = [('A', 0.0, 3.0, 'above right', '1.2 m', -0.6), ('B', 2.8, 0.0, 'below', None, 0), ('C', 4.8, 0.0, 'below', None, 0),
          ('D', 7.6, 3.0, 'above left', None, 0)]
SQ_.append(sq('loss', 3,
    r'圖 1 顯示一條路軌。彎曲部分 AB 和 CD 是光滑的；水平部分 BC 是粗糙的，長 0.50 m。一個質量為 0.10 kg 的小木塊在 A 點由靜止釋放，A 比 BC 高 1.2 m。木塊在 BC 上所受的摩擦力恆為 0.60 N。不計空氣阻力。' + GZ,
    r'Figure 1 shows a track. The curved parts AB and CD are smooth; the horizontal part BC is rough and 0.50 m long. A small block of mass 0.10 kg is released from rest at A, which is 1.2 m above BC. The frictional force on the block along BC is constant at 0.60 N. Neglect air resistance. ' + GE,
    [P(2, 2, r'求木塊第一次到達 B 點時的速率。', r'Find the speed of the block when it first reaches B.',
       r'$v=\sqrt{2(9.81)(1.2)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vB_l20), r'$v=\sqrt{2(9.81)(1.2)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vB_l20), '1M+1A'),
     P(2, 3, r'求木塊在 CD 上所能升到的最大高度（由 BC 量起）。', r'Find the maximum height (measured from BC) that the block reaches on CD.',
       r'每次經過 BC 損失 $0.60\times0.50=0.30$ J；$mgh_A=%s$ J \quad 1M\\ $h=\dfrac{%s-0.30}{0.10\times9.81}=%s$ m \quad 1A' % (sf(E_l20), sf(E_l20), sf(hmax20)),
       r'Each crossing of BC loses $0.60\times0.50=0.30$ J; $mgh_A=%s$ J \quad 1M\\ $h=\dfrac{%s-0.30}{0.10\times9.81}=%s$ m \quad 1A' % (sf(E_l20), sf(E_l20), sf(hmax20)), '1M+1A'),
     P(3, 4, r'木塊在路軌上來回運動，最後在 BC 上停下。求木塊停下的位置與 B 點的距離。', r'The block moves to and fro along the track and finally stops on BC. Find the distance of its stopping position from B.',
       r'在 BC 上滑行的總路程 $=\dfrac{%s}{0.60}=%s$ m \quad 1M\\ $=3\times0.50+%s$ m，即完成 3 次（B$\to$C、C$\to$B、B$\to$C）後，再由 C 向 B 滑行 %s m \quad 1M\\ 停在離 B 點 $0.50-%s=%s$ m 處 \quad 1A' % (
           sf(E_l20), sf(E_l20 / f_l20), sf(E_l20 / f_l20 - 1.5), sf(E_l20 / f_l20 - 1.5), sf(E_l20 / f_l20 - 1.5), sf(2.0 - E_l20 / f_l20)),
       r'Total distance slid on BC $=\dfrac{%s}{0.60}=%s$ m \quad 1M\\ $=3\times0.50+%s$ m, i.e. after 3 crossings (B$\to$C, C$\to$B, B$\to$C) it slides %s m from C towards B \quad 1M\\ It stops $0.50-%s=%s$ m from B \quad 1A' % (
           sf(E_l20), sf(E_l20 / f_l20), sf(E_l20 / f_l20 - 1.5), sf(E_l20 / f_l20 - 1.5), sf(E_l20 / f_l20 - 1.5), sf(2.0 - E_l20 / f_l20)), '2M+1A')],
    fig_zh=track_fig('zh', TR_l20, PT_l20, rough=(2.8, 4.8), xr=(-1.3, 8.2)),
    fig_en=track_fig('en', TR_l20, PT_l20, rough=(2.8, 4.8), xr=(-1.3, 8.2)), **F1))

# ---------------- cons SQ ----------------
# SQ-C1 (1) 單擺
m_c1, h_c1 = 0.25, 0.18
v_c1 = math.sqrt(2 * g * h_c1)
NUM['sc1'] = v_c1
SQ_.append(sq('cons', 1,
    r'一個質量為 0.25 kg 的擺錘在 A 點由靜止釋放，擺過最低點 B 後到達另一邊的最高點 C。A 比 B 高 0.18 m，如圖 1 所示。不計空氣阻力。' + GZ,
    r'A pendulum bob of mass 0.25 kg is released from rest at A. It swings through the lowest point B to the highest point C on the other side. A is 0.18 m above B, as shown in Figure 1. Neglect air resistance. ' + GE,
    [P(1, 2, r'求擺錘由 A 到 B 損失的重力勢能。', r'Find the loss in gravitational potential energy of the bob from A to B.',
       r'$0.25\times9.81\times0.18=%s$ J \quad 1A' % sf(m_c1 * g * h_c1), r'$0.25\times9.81\times0.18=%s$ J \quad 1A' % sf(m_c1 * g * h_c1), '1A'),
     P(2, 2, r'求擺錘在 B 點的速率。', r'Find the speed of the bob at B.',
       r'$\frac12(0.25)v^2=%s$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(m_c1 * g * h_c1), sf(v_c1)), r'$\frac12(0.25)v^2=%s$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(m_c1 * g * h_c1), sf(v_c1)), '1M+1A'),
     P(2, 2, r'解釋為何 C 點與 A 點在同一高度。', r'Explain why C is at the same height as A.',
       r'繩的張力與運動方向垂直，不作功；只有重力作功，機械能守恆 \quad 1\\ 擺錘在 A 和 C 都瞬時靜止，動能為零，所以勢能相同，高度相同。 \quad 1',
       r'The tension is perpendicular to the motion and does no work; only gravity does work, so ME is conserved \quad 1\\ At A and C the bob is momentarily at rest (KE $=0$), so the PE and hence the height are the same. \quad 1', '1+1')],
    **figs(pend_fig, 40, '0.18 m'), **F1))

# SQ-C2 (2) 豎直上拋
m_c2, u_c2 = 0.15, 9.0
KE_c2 = 0.5 * m_c2 * u_c2 ** 2
H_c2 = u_c2 ** 2 / (2 * g)
NUM['sc2'] = H_c2
SQ_.append(sq('cons', 2,
    r'一個質量為 0.15 kg 的球以 9.0 m s$^{-1}$ 被豎直向上拋出。不計空氣阻力。' + GZ,
    r'A ball of mass 0.15 kg is thrown vertically upwards at 9.0 m s$^{-1}$. Neglect air resistance. ' + GE,
    [P(1, 2, r'求球剛拋出時的動能。', r'Find the kinetic energy of the ball just after it is thrown.',
       r'$\frac12(0.15)(9.0)^2=%s$ J \quad 1A' % sf(KE_c2), r'$\frac12(0.15)(9.0)^2=%s$ J \quad 1A' % sf(KE_c2), '1A'),
     P(2, 2, r'利用能量守恆，求球所達的最大高度（由拋出點量起）。', r'Using conservation of energy, find the maximum height reached by the ball (measured from the point of projection).',
       r'$0.15\times9.81\times H=%s$ \quad 1M\\ $H=%s$ m \quad 1A' % (sf(KE_c2), sf(H_c2)), r'$0.15\times9.81\times H=%s$ \quad 1M\\ $H=%s$ m \quad 1A' % (sf(KE_c2), sf(H_c2)), '1M+1A'),
     P(2, 3, r'求球升到最大高度一半時的動能和速率。', r'Find the kinetic energy and the speed of the ball when it is at half of its maximum height.',
       r'勢能為總能量的一半，所以 $\text{KE}=\frac12\times%s=%s$ J \quad 1A\\ $v=\sqrt{\dfrac{2\times%s}{0.15}}=%s$ m s$^{-1}$ \quad 1A' % (sf(KE_c2), sf(KE_c2 / 2), sf(KE_c2 / 2), sf(u_c2 / math.sqrt(2))),
       r'The PE is half the total energy, so $\text{KE}=\frac12\times%s=%s$ J \quad 1A\\ $v=\sqrt{\dfrac{2\times%s}{0.15}}=%s$ m s$^{-1}$ \quad 1A' % (sf(KE_c2), sf(KE_c2 / 2), sf(KE_c2 / 2), sf(u_c2 / math.sqrt(2))), '1A+1A')]))

# SQ-C3 (1) 過山車
hA_c3, hB_c3, hC_c3, hD_c3 = 30, 5.0, 20, 32
vB_c3 = math.sqrt(2 * g * (hA_c3 - hB_c3))
vC_c3 = math.sqrt(2 * g * (hA_c3 - hC_c3))
NUM['sc3'] = (vB_c3, vC_c3)
TR_c3 = [(0.0, 3.0), (0.9, 1.9), (1.7, 0.85), (2.25, 0.5), (2.8, 0.85), (3.5, 1.65), (4.1, 2.0), (4.8, 1.55), (5.6, 2.3), (6.5, 3.2)]
PT_c3 = [('A', 0.0, 3.0, 'above right', '30 m', -0.6), ('B', 2.25, 0.5, 'above', '5.0 m', -0.75), ('C', 4.1, 2.0, 'above', '20 m', 0.0),
         ('D', 6.5, 3.2, 'above left', '32 m', 0.6)]
SQ_.append(sq('cons', 1,
    r'一輛過山車在路軌上離地 30 m 的 A 點由靜止開始駛下，經過 B 點（離地 5.0 m）和 C 點（離地 20 m），如圖 1 所示。不計摩擦和空氣阻力。' + GZ,
    r'A roller-coaster car starts from rest at point A on a track, 30 m above the ground, and passes points B (5.0 m above the ground) and C (20 m above the ground), as shown in Figure 1. Neglect friction and air resistance. ' + GE,
    [P(2, 2, r'求過山車在 B 點的速率。', r'Find the speed of the car at B.',
       r'$v_B=\sqrt{2(9.81)(30-5.0)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vB_c3), r'$v_B=\sqrt{2(9.81)(30-5.0)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vB_c3), '1M+1A'),
     P(1, 2, r'求過山車在 C 點的速率。', r'Find the speed of the car at C.',
       r'$v_C=\sqrt{2(9.81)(10)}=%s$ m s$^{-1}$ \quad 1A' % sf(vC_c3), r'$v_C=\sqrt{2(9.81)(10)}=%s$ m s$^{-1}$ \quad 1A' % sf(vC_c3), '1A'),
     P(2, 2, r'路軌其後升到離地 32 m 的 D 點。過山車能否到達 D 點？解釋你的答案。', r'The track then rises to point D, 32 m above the ground. Can the car reach D? Explain your answer.',
       r'不能 \quad 1\\ 過山車由靜止在 30 m 開始，機械能守恆，最高只能升回 30 m，而 D 在 32 m。 \quad 1',
       r'No \quad 1\\ It starts from rest at 30 m and ME is conserved, so it can rise to at most 30 m, but D is at 32 m. \quad 1', '1+1')],
    fig_zh=track_fig('zh', TR_c3, PT_c3, xr=(-1.3, 7.4)), fig_en=track_fig('en', TR_c3, PT_c3, xr=(-1.3, 7.4)), **F1))

# SQ-C4 (2) 表：光閘驗證機械能守恆
hs4 = [0.20, 0.40, 0.60, 0.80]
vs4 = [1.97, 2.79, 3.42, 3.95]
gh4 = [g * h for h in hs4]
hv4 = [0.5 * v ** 2 for v in vs4]
NUM['sc4'] = (gh4, hv4)
SQ_.append(sq('cons', 2,
    r'一名學生把一個小鋼球由靜止釋放，並用光閘量度鋼球下落不同距離 $h$ 時的速率 $v$。表 1 列出結果。' + GZ,
    r'A student releases a small steel ball from rest and uses a light gate to measure its speed $v$ after it has fallen different distances $h$. Table 1 shows the results. ' + GE,
    [P(2, 3, r'對每一組數據，計算 $gh$ 和 $\frac12v^2$（答案取三位有效數字）。', r'For each set of data, calculate $gh$ and $\frac12v^2$ (give answers to 3 significant figures).',
       r'$gh$：%s \quad 1\\ $\frac12v^2$：%s \quad 1' % ('、'.join(sf(x) for x in gh4), '、'.join(sf(x) for x in hv4)),
       r'$gh$: %s \quad 1\\ $\frac12v^2$: %s \quad 1' % (', '.join(sf(x) for x in gh4), ', '.join(sf(x) for x in hv4)), '1+1'),
     P(2, 3, r'解釋為何比較 $gh$ 和 $\frac12v^2$ 可以驗證鋼球下落時機械能守恆。', r'Explain why comparing $gh$ with $\frac12v^2$ can verify that mechanical energy is conserved as the ball falls.',
       r'機械能守恆時，損失的勢能 $=$ 所得的動能：$mgh=\frac12mv^2$ \quad 1\\ 兩邊除以 $m$ 得 $gh=\frac12v^2$，所以兩者相等即表示機械能守恆（不需量度質量）。 \quad 1',
       r'If ME is conserved, PE lost $=$ KE gained: $mgh=\frac12mv^2$ \quad 1\\ Dividing by $m$ gives $gh=\frac12v^2$, so equal values show that ME is conserved (the mass need not be measured). \quad 1', '1+1'),
     P(2, 2, r'學生發現 $\frac12v^2$ 總是略小於 $gh$。提出一個可能原因，並說明它對鋼球機械能的影響。', r'The student finds that $\frac12v^2$ is always slightly smaller than $gh$. Suggest one possible reason and state its effect on the mechanical energy of the ball.',
       r'空氣阻力對鋼球作負功 \quad 1\\ 部分機械能轉為內能，所以所得的動能略小於損失的勢能。 \quad 1',
       r'Air resistance does negative work on the ball \quad 1\\ Some ME is converted into internal energy, so the KE gained is slightly less than the PE lost. \quad 1', '1+1')],
    cap_zh='表 1', cap_en='Table 1',
    **tabs([['$h$ / m'] + ['%.2f' % h for h in hs4], ['$v$ / m s$^{-1}$'] + ['%.2f' % v for v in vs4]],
           [['$h$ / m'] + ['%.2f' % h for h in hs4], ['$v$ / m s$^{-1}$'] + ['%.2f' % v for v in vs4]])))


# SQ-C5 (3) 擺繩碰釘
Lc5, ac5, nc5 = 1.6, 45, 0.70
hc5 = Lc5 * (1 - math.cos(rad(ac5)))
vc5 = math.sqrt(2 * g * hc5)
rc5 = Lc5 - nc5
assert hc5 < rc5
phi5 = math.degrees(math.acos(1 - hc5 / rc5))
NUM['sc5'] = (hc5, vc5, phi5)
SQ_.append(sq('cons', 3,
    r'一個單擺的擺繩長 %s m。擺錘被拉到擺繩與豎直成 $%d^\circ$ 的位置 A，然後由靜止釋放。懸點正下方 %s m 處有一口釘 N。擺錘擺到最低點 B 時，擺繩碰到 N，之後擺錘以 N 為中心繼續擺動，如圖 1 所示。不計空氣阻力。' % (sf(Lc5, 2), ac5, sf(nc5, 2)) + GZ,
    r'The string of a simple pendulum is %s m long. The bob is pulled to position A, where the string makes $%d^\circ$ with the vertical, and is released from rest. A nail N is fixed %s m directly below the point of suspension. When the bob reaches the lowest point B, the string catches N and the bob then swings about N, as shown in Figure 1. Neglect air resistance. ' % (sf(Lc5, 2), ac5, sf(nc5, 2)) + GE,
    [P(2, 2, r'求 A 比 B 高多少。', r'Find the height of A above B.',
       r'$h=%s-%s\cos%d^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(Lc5, 2), sf(Lc5, 2), ac5, sf(hc5)), r'$h=%s-%s\cos%d^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(Lc5, 2), sf(Lc5, 2), ac5, sf(hc5)), '1M+1A'),
     P(2, 2, r'求擺錘在 B 點的速率。', r'Find the speed of the bob at B.',
       r'$v=\sqrt{2(9.81)(%s)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(hc5), sf(vc5)), r'$v=\sqrt{2(9.81)(%s)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(hc5), sf(vc5)), '1M+1A'),
     P(3, 4, r'擺錘在另一邊升到最高點時，N 與擺錘之間的一段擺繩與豎直所成的角是多少？', r'When the bob reaches its highest point on the other side, what angle does the part of the string between N and the bob make with the vertical?',
       r'機械能守恆，擺錘升回同一高度 %s m；N 以下的擺繩長 $%s-%s=%s$ m \quad 1M\\ $%s(1-\cos\phi)=%s$ \quad 1M\\ $\phi=%s^\circ$ \quad 1A' % (sf(hc5), sf(Lc5, 2), sf(nc5, 2), sf(rc5, 2), sf(rc5, 2), sf(hc5), sf(phi5)),
       r'ME is conserved, so the bob rises to the same height, %s m; the string below N is $%s-%s=%s$ m long \quad 1M\\ $%s(1-\cos\phi)=%s$ \quad 1M\\ $\phi=%s^\circ$ \quad 1A' % (sf(hc5), sf(Lc5, 2), sf(nc5, 2), sf(rc5, 2), sf(rc5, 2), sf(hc5), sf(phi5)), '2M+1A')],
    **figs(pend_fig, ac5, None, ('A', 'B', None), nc5 / Lc5, None, 3.2, r'$%d^\circ$' % ac5, '%s m' % sf(Lc5, 2)), **F1))

# SQ-C6 (2) 滑板碗
hA6, hD6 = 3.2, 2.5
vb6 = math.sqrt(2 * g * hA6)
vD6 = math.sqrt(2 * g * (hA6 - hD6))
NUM['sc6'] = (vb6, vD6)
BW6 = [(0.0, 3.2), (0.6, 1.4), (1.6, 0.25), (2.7, 0.0), (3.8, 0.25), (4.8, 1.2), (5.4, 2.5)]
PT6 = [('A', 0.0, 3.2, 'above right', '3.2 m', -0.6), ('B', 2.7, 0.0, 'below', None, 0), ('D', 5.4, 2.5, 'above left', '2.5 m', 0.6)]
SQ_.append(sq('cons', 2,
    r'一名滑板手在一個光滑滑板碗的邊緣 A 點由靜止開始滑下，經過碗底 B，再由另一邊的邊緣 D 點豎直向上衝出。A 和 D 分別比 B 高 3.2 m 和 2.5 m，如圖 1 所示。不計空氣阻力，並把滑板手視作質點。' + GZ,
    r'A skateboarder starts from rest at point A on the rim of a smooth skate bowl, passes the bottom B and leaves the opposite rim D vertically upwards. A and D are 3.2 m and 2.5 m above B respectively, as shown in Figure 1. Neglect air resistance and treat the skateboarder as a particle. ' + GE,
    [P(2, 2, r'求滑板手在 B 點的速率。', r'Find the speed of the skateboarder at B.',
       r'$v_B=\sqrt{2(9.81)(3.2)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vb6), r'$v_B=\sqrt{2(9.81)(3.2)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vb6), '1M+1A'),
     P(2, 2, r'求滑板手離開 D 點時的速率。', r'Find the speed of the skateboarder as he leaves D.',
       r'$v_D=\sqrt{2(9.81)(3.2-2.5)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vD6), r'$v_D=\sqrt{2(9.81)(3.2-2.5)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(vD6), '1M+1A'),
     P(2, 2, r'不用計算速率，解釋滑板手最高可升到比 D 點高多少。', r'Without calculating any speed, explain how high above D the skateboarder can rise.',
       r'機械能守恆，滑板手在最高點瞬時靜止，所以升回與 A 相同的高度 \quad 1\\ 即比 D 高 $3.2-2.5=0.70$ m \quad 1A',
       r'ME is conserved and he is momentarily at rest at the top, so he rises to the same height as A \quad 1\\ i.e. $3.2-2.5=0.70$ m above D \quad 1A', '1+1A')],
    fig_zh=track_fig('zh', BW6, PT6, xr=(-1.3, 6.4)), fig_en=track_fig('en', BW6, PT6, xr=(-1.3, 6.4)), **F1))

# SQ-C7 (2) 瀑布
h_c7, c_c7 = 45, 4200
v_c7 = math.sqrt(2 * g * h_c7)
dT_c7 = g * h_c7 / c_c7
NUM['sc7'] = (v_c7, dT_c7)
SQ_.append(sq('cons', 2,
    r'一道瀑布的水由靜止開始豎直下落 45 m 到達下面的水潭。' + GZ,
    r'Water in a waterfall falls vertically from rest through 45 m into a pool below. ' + GE,
    [P(2, 2, r'不計空氣阻力，求水剛到達水潭時的速率。', r'Neglecting air resistance, find the speed of the water just before it reaches the pool.',
       r'$v=\sqrt{2(9.81)(45)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_c7), r'$v=\sqrt{2(9.81)(45)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_c7), '1M+1A'),
     P(3, 3, r'水撞入水潭後停下。假設水的動能全部轉為該部分水的內能，求水的溫度上升。（水的比熱容 $=4200$ J kg$^{-1}$ °C$^{-1}$）',
       r'The water stops after hitting the pool. Assume that all the kinetic energy of the water becomes internal energy of that water. Find the rise in temperature of the water. (Specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
       r'每 1 kg 水：$\text{KE}=gh=9.81\times45=441.45$ J \quad 1M\\ $441.45=1\times4200\times\Delta T$ \quad 1M\\ $\Delta T=%s$ °C \quad 1A' % sf(dT_c7),
       r'Per 1 kg of water: $\text{KE}=gh=9.81\times45=441.45$ J \quad 1M\\ $441.45=1\times4200\times\Delta T$ \quad 1M\\ $\Delta T=%s$ °C \quad 1A' % sf(dT_c7), '2M+1A'),
     P(1, 2, r'實際量得的溫度上升較 (b) 的答案小。提出一個原因。', r'The measured temperature rise is smaller than the answer in (b). Suggest one reason.',
       r'下落時有空氣阻力，部分能量已轉為空氣的內能；或部分能量轉為聲能、水花的動能，或熱量散失到周圍。 \quad 1',
       r'Air resistance during the fall turns some energy into internal energy of the air; or some energy becomes sound or KE of splashes, or heat is lost to the surroundings. \quad 1', '1')]))

# SQ-C8 (3) 小車與懸掛砝碼
m1_c8, m2_c8, h_c8 = 1.2, 0.30, 0.90
PE_c8 = m2_c8 * g * h_c8
v_c8 = math.sqrt(2 * PE_c8 / (m1_c8 + m2_c8))
NUM['sc8'] = v_c8
TM8 = (sf(m1_c8, 2), sf(m2_c8, 2), sf(h_c8, 2))
SQ_.append(sq('cons', 3,
    r'一輛質量為 %s kg 的小車放在光滑水平工作檯上，以一條輕繩繞過一個光滑滑輪連着一個質量為 %s kg 的砝碼。系統由靜止釋放，砝碼下降 %s m 後碰到地面，如圖 1 所示。不計空氣阻力。' % TM8 + GZ,
    r'A trolley of mass %s kg on a smooth horizontal bench is connected by a light string over a smooth pulley to a mass of %s kg. The system is released from rest and the hanging mass falls %s m before hitting the floor, as shown in Figure 1. Neglect air resistance. ' % TM8 + GE,
    [P(1, 2, r'求砝碼在下降 %s m 期間損失的重力勢能。' % TM8[2], r'Find the loss in gravitational potential energy of the hanging mass as it falls %s m.' % TM8[2],
       r'$%s\times9.81\times%s=%s$ J \quad 1A' % (TM8[1], TM8[2], sf(PE_c8)), r'$%s\times9.81\times%s=%s$ J \quad 1A' % (TM8[1], TM8[2], sf(PE_c8)), '1A'),
     P(3, 3, r'求砝碼剛碰到地面前的速率。', r'Find the speed of the hanging mass just before it hits the floor.',
       r'勢能變為小車和砝碼兩者的動能：$%s=\frac12(%s+%s)v^2$ \quad 1M+1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(PE_c8), TM8[0], TM8[1], sf(v_c8)),
       r'The PE becomes KE of both the trolley and the mass: $%s=\frac12(%s+%s)v^2$ \quad 1M+1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(PE_c8), TM8[0], TM8[1], sf(v_c8)), '2M+1A'),
     P(2, 3, r'一名學生說：「砝碼的速率應該是 $\sqrt{2gh}$。」解釋為何這說法不正確。', r'A student says, ‘The speed of the hanging mass should be $\sqrt{2gh}$.’ Explain why this is not correct.',
       r'$\sqrt{2gh}$ 只適用於只受重力作用的自由下落物件 \quad 1\\ 砝碼損失的勢能要同時令小車和砝碼加速（繩的張力對砝碼作負功），所以速率小於 $\sqrt{2gh}=%s$ m s$^{-1}$。 \quad 1' % sf(math.sqrt(2 * g * h_c8)),
       r'$\sqrt{2gh}$ applies only to a body falling freely under gravity alone \quad 1\\ The PE lost must give KE to both the trolley and the mass (the tension does negative work on the mass), so the speed is less than $\sqrt{2gh}=%s$ m s$^{-1}$. \quad 1' % sf(math.sqrt(2 * g * h_c8)), '1+1')],
    **figs(pulley_fig, TM8[0] + ' kg', TM8[1] + ' kg', TM8[2] + ' m'), **F1))

# SQ-C9 (2) 能量表
m_c9, u_c9 = 0.40, 12
KE0 = 0.5 * m_c9 * u_c9 ** 2
PE2, PE4 = m_c9 * g * 2.0, m_c9 * g * 4.0
H_c9 = u_c9 ** 2 / (2 * g)
v4_c9 = math.sqrt(2 * (KE0 - PE4) / m_c9)
NUM['sc9'] = (KE0, PE2, PE4, H_c9, v4_c9)
SQ_.append(sq('cons', 2,
    r'一個質量為 0.40 kg 的球由地面以 12 m s$^{-1}$ 被豎直向上拋出。取地面的重力勢能為零，不計空氣阻力。表 1 顯示球在不同高度的能量。' + GZ,
    r'A ball of mass 0.40 kg is thrown vertically upwards from the ground at 12 m s$^{-1}$. Take the gravitational potential energy at the ground as zero and neglect air resistance. Table 1 shows the energies of the ball at different heights. ' + GE,
    [P(3, 3, r'求表 1 中的 $p$、$q$ 和 $r$。', r'Find $p$, $q$ and $r$ in Table 1.',
       r'$p=\frac12(0.40)(12)^2=%s$ J \quad 1A\\ $q=0.40\times9.81\times2.0=%s$ J \quad 1A\\ $r=%s-%s=%s$ J \quad 1A' % (sf(KE0), sf(PE2), sf(KE0), sf(PE4), sf(KE0 - PE4)),
       r'$p=\frac12(0.40)(12)^2=%s$ J \quad 1A\\ $q=0.40\times9.81\times2.0=%s$ J \quad 1A\\ $r=%s-%s=%s$ J \quad 1A' % (sf(KE0), sf(PE2), sf(KE0), sf(PE4), sf(KE0 - PE4)), '1A+1A+1A'),
     P(2, 2, r'求球所達的最大高度。', r'Find the maximum height reached by the ball.',
       r'$0.40\times9.81\times H=%s$ \quad 1M\\ $H=%s$ m \quad 1A' % (sf(KE0), sf(H_c9)), r'$0.40\times9.81\times H=%s$ \quad 1M\\ $H=%s$ m \quad 1A' % (sf(KE0), sf(H_c9)), '1M+1A'),
     P(1, 2, r'求球在 4.0 m 高時的速率。', r'Find the speed of the ball at a height of 4.0 m.',
       r'$v=\sqrt{\dfrac{2(%s)}{0.40}}=%s$ m s$^{-1}$ \quad 1A' % (sf(KE0 - PE4), sf(v4_c9)), r'$v=\sqrt{\dfrac{2(%s)}{0.40}}=%s$ m s$^{-1}$ \quad 1A' % (sf(KE0 - PE4), sf(v4_c9)), '1A')],
    cap_zh='表 1', cap_en='Table 1',
    **tabs([['高度 / m', '重力勢能 / J', '動能 / J', '總機械能 / J'], ['0', '0', '$p$', '$p$'], ['2.0', '$q$', '%s' % sf(KE0 - PE2), '$p$'], ['4.0', '%s' % sf(PE4), '$r$', '$p$']],
           [['height / m', 'PE / J', 'KE / J', 'total ME / J'], ['0', '0', '$p$', '$p$'], ['2.0', '$q$', '%s' % sf(KE0 - PE2), '$p$'], ['4.0', '%s' % sf(PE4), '$r$', '$p$']])))


# SQ-C10 (1) 兩條滑水梯
def slides_fig(L):
    b = PIC + ground(-0.5, 7.6, 0)
    b += r'\draw[thick,fill=gray!10] (-0.3,0) rectangle (0.5,3.0); \draw[thick] (-0.3,3.0) -- (0.9,3.0);'
    b += r'\fill (0.9,3.0) circle (1.8pt) node[above] {P};'
    b += r'\draw[very thick] (0.9,3.0) -- (4.2,0.0);'
    b += r'\draw[very thick] plot[smooth,tension=0.7] coordinates {(0.9,3.0) (2.5,2.45) (4.3,1.85) (5.7,1.1) (6.6,0.25) (6.95,0.0)};'
    b += r'\node[below left] at (2.55,1.5) {X}; \node[above right] at (4.3,1.85) {Y};'
    b += r'\fill (4.2,0) circle (1.8pt) node[below] {Q$_X$}; \fill (6.9,0) circle (1.8pt) node[below] {Q$_Y$};'
    b += dimv(-0.8, 0, 3.0, '6.0 m', 'left')
    return b + END


v_c10 = math.sqrt(2 * g * 6.0)
NUM['sc10'] = v_c10
SQ_.append(sq('cons', 1,
    r'水上樂園有兩條光滑滑水梯 X 和 Y，都由平台上的 P 點開始，P 比地面高 6.0 m。X 是一條直滑梯，Y 是一條較長的彎曲滑梯，如圖 1 所示。一名小童由 P 點靜止滑下。不計空氣阻力。' + GZ,
    r'A water park has two smooth slides X and Y, both starting at point P on a platform 6.0 m above the ground. X is straight and Y is a longer curved slide, as shown in Figure 1. A child slides down from rest at P. Neglect air resistance. ' + GE,
    [P(2, 2, r'求小童沿 X 滑到底部時的速率。', r'Find the speed of the child at the bottom of X.',
       r'$v=\sqrt{2(9.81)(6.0)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_c10), r'$v=\sqrt{2(9.81)(6.0)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_c10), '1M+1A'),
     P(2, 2, r'小童改沿 Y 滑下。他到達底部時的速率與沿 X 時比較是怎樣？解釋你的答案。', r'The child now slides down Y. How does his speed at the bottom compare with that for X? Explain your answer.',
       r'相同 \quad 1\\ 兩條滑梯都光滑，機械能守恆；下降的豎直高度相同，所得動能相同，與路徑形狀和長度無關。 \quad 1',
       r'The same \quad 1\\ Both slides are smooth so ME is conserved; the vertical drop is the same, so the KE gained is the same, regardless of the shape or length of the path. \quad 1', '1+1'),
     P(1, 2, r'若改由一名質量較大的成人沿 X 滑下，他到達底部時的速率會怎樣？', r'If a heavier adult slides down X instead, what would his speed at the bottom be?',
       r'相同（$v=\sqrt{2gh}$ 與質量無關）。 \quad 1', r'The same ($v=\sqrt{2gh}$ is independent of mass). \quad 1', '1')],
    **figs(slides_fig), **F1))

Q += SQ_

# ======================================================================
# 短計算（S）
# ======================================================================
SS = []
# loss S（13）
SS.append(s('loss', 1, 2, 3, r'一名工人用 80 N 的水平力推一個木箱，使它在粗糙地面上以勻速移動 5.0 m。求克服摩擦所作的功。',
    r'A worker pushes a crate with a horizontal force of 80 N so that it moves 5.0 m at constant speed across a rough floor. Find the work done against friction.',
    r'勻速，摩擦力 $=80$ N \quad 1M\\ $W=80\times5.0=400$ J \quad 1A', r'At constant speed, friction $=80$ N \quad 1M\\ $W=80\times5.0=400$ J \quad 1A'))
SS.append(s('loss', 1, 2, 3, r'一輛玩具車的動能為 54 J，在粗糙水平地面上滑行 9.0 m 後停下。求玩具車所受的平均摩擦力。',
    r'A toy car with 54 J of kinetic energy slides 9.0 m along a rough horizontal floor before stopping. Find the average frictional force on it.',
    r'$f\times9.0=54$ \quad 1M\\ $f=6.0$ N \quad 1A', r'$f\times9.0=54$ \quad 1M\\ $f=6.0$ N \quad 1A'))
m_s3, h_s3, v_s3 = 0.060, 3.0, 7.2
E_s3 = m_s3 * g * h_s3 - 0.5 * m_s3 * v_s3 ** 2
NUM['ss3'] = E_s3
SS.append(s('loss', 1, 2, 3, r'一個質量為 0.060 kg 的球由 3.0 m 高處靜止落下，剛到達地面時的速率為 7.2 m s$^{-1}$。求球下落期間因空氣阻力損失的能量。' + GZ,
    r'A ball of mass 0.060 kg falls from rest from a height of 3.0 m and reaches the ground at 7.2 m s$^{-1}$. Find the energy lost due to air resistance during the fall. ' + GE,
    r'$mgh-\frac12mv^2=0.060(9.81)(3.0)-\frac12(0.060)(7.2)^2$ \quad 1M\\ $=%s$ J \quad 1A' % sf(E_s3),
    r'$mgh-\frac12mv^2=0.060(9.81)(3.0)-\frac12(0.060)(7.2)^2$ \quad 1M\\ $=%s$ J \quad 1A' % sf(E_s3)))
W_s4 = 0.5 * 3.0e5 * (20 ** 2 - 10 ** 2)
NUM['ss4'] = W_s4
SS.append(s('loss', 1, 2, 3, r'一列質量為 $3.0\times10^{5}$ kg 的列車剎車，速率由 20 m s$^{-1}$ 減至 10 m s$^{-1}$。求剎車力對列車所作的功的大小。',
    r'A train of mass $3.0\times10^{5}$ kg brakes and its speed falls from 20 m s$^{-1}$ to 10 m s$^{-1}$. Find the magnitude of the work done by the braking force on the train.',
    r'$\frac12m(u^2-v^2)=\frac12(3.0\times10^{5})(20^2-10^2)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_s4, 2),
    r'$\frac12m(u^2-v^2)=\frac12(3.0\times10^{5})(20^2-10^2)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_s4, 2)))
m_s5, h_s5, v_s5 = 70, 25, 15
E_s5 = m_s5 * g * h_s5 - 0.5 * m_s5 * v_s5 ** 2
NUM['ss5'] = E_s5
SS.append(s('loss', 2, 2, 3, r'一名質量為 70 kg 的滑雪板手由靜止開始，沿雪坡下降了 25 m 的豎直高度，到達坡底時的速率為 15 m s$^{-1}$。求他在滑下期間損失的能量。' + GZ,
    r'A snowboarder of mass 70 kg starts from rest and descends a vertical height of 25 m down a snow slope, reaching the bottom at 15 m s$^{-1}$. Find the energy he loses on the way down. ' + GE,
    r'$70(9.81)(25)-\frac12(70)(15)^2=17167.5-7875$ \quad 1M\\ $=%s$ J \quad 1A' % sci(E_s5),
    r'$70(9.81)(25)-\frac12(70)(15)^2=17167.5-7875$ \quad 1M\\ $=%s$ J \quad 1A' % sci(E_s5)))
d_s6 = 0.5 * 1400 * 18 ** 2 / 7000
NUM['ss6'] = d_s6
SS.append(s('loss', 2, 2, 3, r'一輛質量為 1400 kg 的汽車以 18 m s$^{-1}$ 在水平路上行駛，剎車力恆為 7000 N。求汽車的剎車距離。',
    r'A car of mass 1400 kg travels at 18 m s$^{-1}$ on a level road. The braking force is constant at 7000 N. Find the braking distance of the car.',
    r'$7000\,d=\frac12(1400)(18)^2$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(d_s6), r'$7000\,d=\frac12(1400)(18)^2$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(d_s6)))
W_s7 = 90 * 3.0 - 20 * g * 1.0
NUM['ss7'] = W_s7
SS.append(s('loss', 2, 3, 4, r'一名工人用一個與斜板平行的 90 N 推力，把一個質量為 20 kg 的箱子沿一塊長 3.0 m 的粗糙斜板以勻速推上一個高 1.0 m 的平台。求克服摩擦所作的功。' + GZ,
    r'A worker uses a 90 N push parallel to a ramp to push a box of mass 20 kg at constant speed up a rough ramp 3.0 m long onto a platform 1.0 m high. Find the work done against friction. ' + GE,
    r'推力的功 $=90\times3.0=270$ J \quad 1M\\ 勢能增加 $=20\times9.81\times1.0=196.2$ J \quad 1M\\ 克服摩擦的功 $=270-196.2=%s$ J \quad 1A' % sf(W_s7),
    r'Work by push $=90\times3.0=270$ J \quad 1M\\ Gain in PE $=20\times9.81\times1.0=196.2$ J \quad 1M\\ Work against friction $=270-196.2=%s$ J \quad 1A' % sf(W_s7)))
E_s8 = 0.5 * 0.50 * 4.0 ** 2 - 0.50 * g * 0.60
NUM['ss8'] = E_s8
SS.append(s('loss', 2, 2, 3, r'一個質量為 0.50 kg 的球以 4.0 m s$^{-1}$ 滾上一個粗糙斜坡，最高升到比起點高 0.60 m 的位置。求球上升期間損失的機械能。' + GZ,
    r'A ball of mass 0.50 kg rolls up a rough slope at 4.0 m s$^{-1}$ and rises to a maximum height of 0.60 m above its starting point. Find the mechanical energy lost as the ball rises. ' + GE,
    r'$\frac12(0.50)(4.0)^2-0.50(9.81)(0.60)=4.00-2.943$ \quad 1M\\ $=%s$ J \quad 1A' % sf(E_s8), r'$\frac12(0.50)(4.0)^2-0.50(9.81)(0.60)=4.00-2.943$ \quad 1M\\ $=%s$ J \quad 1A' % sf(E_s8)))
E_s9 = 0.058 * g * (2.0 - 1.3)
NUM['ss9'] = E_s9
SS.append(s('loss', 2, 2, 3, r'一個質量為 0.058 kg 的網球由 2.0 m 高處靜止落下，撞地後反彈到 1.3 m 高。不計空氣阻力，求網球撞地時損失的能量。' + GZ,
    r'A tennis ball of mass 0.058 kg is released from rest at a height of 2.0 m. It rebounds to a height of 1.3 m after hitting the ground. Neglecting air resistance, find the energy lost in the impact. ' + GE,
    r'損失 $=mg(h_1-h_2)=0.058\times9.81\times(2.0-1.3)$ \quad 1M\\ $=%s$ J \quad 1A' % sf(E_s9), r'Loss $=mg(h_1-h_2)=0.058\times9.81\times(2.0-1.3)$ \quad 1M\\ $=%s$ J \quad 1A' % sf(E_s9)))
v_s10 = math.sqrt(2 * 9000 * 25 / 1500)
NUM['ss10'] = v_s10
SS.append(s('loss', 2, 2, 3, r'一輛質量為 1500 kg 的汽車剎車時車輪鎖死，在路面上留下 25 m 長的剎車痕後停下。路面對汽車的摩擦力為 9000 N。求汽車開始滑行時的速率。',
    r'A car of mass 1500 kg brakes with its wheels locked and leaves a skid mark 25 m long before stopping. The frictional force from the road on the car is 9000 N. Find the speed of the car when it started to skid.',
    r'$9000\times25=\frac12(1500)v^2$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v_s10), r'$9000\times25=\frac12(1500)v^2$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v_s10)))
d_s11 = 15 * (18 / 12) ** 2
NUM['ss11'] = d_s11
SS.append(s('loss', 2, 2, 3, r'一輛汽車以 12 m s$^{-1}$ 行駛時剎車，在 15 m 內停下。若汽車以 18 m s$^{-1}$ 行駛，並以相同的剎車力剎車，求剎車距離。',
    r'A car travelling at 12 m s$^{-1}$ brakes and stops within 15 m. If the car travels at 18 m s$^{-1}$ and brakes with the same force, find the braking distance.',
    r'$d\propto v^2$：$d=15\times\left(\dfrac{18}{12}\right)^2$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d_s11), r'$d\propto v^2$: $d=15\times\left(\dfrac{18}{12}\right)^2$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d_s11)))
dT_s12 = 50 * g * 1.0 / 130
NUM['ss12'] = dT_s12
SS.append(s('loss', 3, 3, 4, r'一條兩端封閉、長 1.0 m 的管子內有一些鉛粒。把管子豎直放置後迅速倒轉，鉛粒每次由管頂落到管底，共倒轉 50 次。假設鉛粒每次落下時損失的勢能全部轉為鉛粒的內能，鉛的比熱容為 130 J kg$^{-1}$ °C$^{-1}$。求鉛粒的溫度上升。' + GZ,
    r'A tube 1.0 m long, closed at both ends, contains some lead shot. The tube is held vertically and quickly inverted so that the lead shot falls from the top to the bottom each time; this is done 50 times. Assume that all the PE lost by the lead shot in each fall becomes internal energy of the lead shot. The specific heat capacity of lead is 130 J kg$^{-1}$ °C$^{-1}$. Find the rise in temperature of the lead shot. ' + GE,
    r'$50mgh=mc\Delta T$（$m$ 可約去） \quad 1M\\ $\Delta T=\dfrac{50\times9.81\times1.0}{130}$ \quad 1M\\ $=%s$ °C \quad 1A' % sf(dT_s12),
    r'$50mgh=mc\Delta T$ ($m$ cancels) \quad 1M\\ $\Delta T=\dfrac{50\times9.81\times1.0}{130}$ \quad 1M\\ $=%s$ °C \quad 1A' % sf(dT_s12)))
KE_s13 = 1.5 * g * 4.0 * math.sin(rad(30)) - 3.0 * 4.0
v_s13 = math.sqrt(2 * KE_s13 / 1.5)
NUM['ss13'] = v_s13
SS.append(s('loss', 3, 3, 4, r'一個質量為 1.5 kg 的木塊由靜止開始，沿一個與水平成 $30^\circ$ 的粗糙斜面滑下 4.0 m，所受的摩擦力恆為 3.0 N。求木塊滑下 4.0 m 後的速率。' + GZ,
    r'A block of mass 1.5 kg starts from rest and slides 4.0 m down a rough slope inclined at $30^\circ$ to the horizontal. The frictional force on it is constant at 3.0 N. Find the speed of the block after sliding 4.0 m. ' + GE,
    r'$h=4.0\sin30^\circ=2.0$ m；$mgh=29.43$ J \quad 1M\\ $\text{KE}=29.43-3.0\times4.0=%s$ J \quad 1M\\ $v=\sqrt{\dfrac{2(%s)}{1.5}}=%s$ m s$^{-1}$ \quad 1A' % (sf(KE_s13), sf(KE_s13), sf(v_s13)),
    r'$h=4.0\sin30^\circ=2.0$ m; $mgh=29.43$ J \quad 1M\\ $\text{KE}=29.43-3.0\times4.0=%s$ J \quad 1M\\ $v=\sqrt{\dfrac{2(%s)}{1.5}}=%s$ m s$^{-1}$ \quad 1A' % (sf(KE_s13), sf(KE_s13), sf(v_s13))))

# cons S（7）
v_t1 = math.sqrt(2 * g * 6.0)
NUM['tc1'] = v_t1
SS.append(s('cons', 1, 2, 3, r'一個花盆由離地 6.0 m 的窗台跌下。不計空氣阻力，求花盆剛到達地面時的速率。' + GZ,
    r'A flowerpot falls from a window ledge 6.0 m above the ground. Neglecting air resistance, find its speed just before it reaches the ground. ' + GE,
    r'$mgh=\frac12mv^2$，$v=\sqrt{2(9.81)(6.0)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_t1), r'$mgh=\frac12mv^2$, $v=\sqrt{2(9.81)(6.0)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_t1)))
h_t2 = 3.5 ** 2 / (2 * g)
NUM['tc2'] = h_t2
SS.append(s('cons', 1, 2, 3, r'一個小球以 3.5 m s$^{-1}$ 由光滑路軌的最低點向上滾。不計空氣阻力，並把小球視作質點。求小球所能升到的最大高度（由最低點量起）。' + GZ,
    r'A small ball rolls up a smooth track from its lowest point at 3.5 m s$^{-1}$. Neglect air resistance and treat the ball as a particle. Find the maximum height it can reach (measured from the lowest point). ' + GE,
    r'$\frac12mv^2=mgh$，$h=\dfrac{3.5^2}{2(9.81)}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(h_t2), r'$\frac12mv^2=mgh$, $h=\dfrac{3.5^2}{2(9.81)}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(h_t2)))
v_t3 = math.sqrt(1.0 ** 2 + 2 * g * 0.25)
NUM['tc3'] = v_t3
SS.append(s('cons', 2, 2, 3, r'一個單擺的擺錘經過比最低點高 0.25 m 的位置時，速率為 1.0 m s$^{-1}$。不計空氣阻力，求擺錘經過最低點時的速率。' + GZ,
    r'The bob of a simple pendulum passes a point 0.25 m above its lowest point at 1.0 m s$^{-1}$. Neglecting air resistance, find the speed of the bob as it passes the lowest point. ' + GE,
    r'$\frac12v^2=\frac12(1.0)^2+9.81\times0.25$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v_t3), r'$\frac12v^2=\frac12(1.0)^2+9.81\times0.25$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v_t3)))
v_t4 = math.sqrt(4.0 ** 2 + 2 * g * (12 - 3.0))
NUM['tc4'] = v_t4
SS.append(s('cons', 2, 2, 3, r'一輛過山車以 4.0 m s$^{-1}$ 經過離地 12 m 的 A 點，然後駛到離地 3.0 m 的 B 點。不計摩擦和空氣阻力，求過山車在 B 點的速率。' + GZ,
    r'A roller-coaster car passes point A, 12 m above the ground, at 4.0 m s$^{-1}$ and then travels to point B, 3.0 m above the ground. Neglecting friction and air resistance, find the speed of the car at B. ' + GE,
    r'$\frac12v^2=\frac12(4.0)^2+9.81\times(12-3.0)$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v_t4), r'$\frac12v^2=\frac12(4.0)^2+9.81\times(12-3.0)$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v_t4)))
v_t5 = math.sqrt(5.0 ** 2 + 2 * g * 15)
NUM['tc5'] = v_t5
SS.append(s('cons', 2, 2, 3, r'一名學生在一條比水面高 15 m 的橋上，把一塊石子以 5.0 m s$^{-1}$ 豎直向下拋出。不計空氣阻力，求石子剛到達水面時的速率。' + GZ,
    r'A student on a bridge 15 m above the water throws a stone vertically downwards at 5.0 m s$^{-1}$. Neglecting air resistance, find the speed of the stone just before it reaches the water. ' + GE,
    r'$\frac12v^2=\frac12(5.0)^2+9.81\times15$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v_t5), r'$\frac12v^2=\frac12(5.0)^2+9.81\times15$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v_t5)))
KE_t6 = 0.30 * g * (0.45 - 0.20)
NUM['tc6'] = KE_t6
SS.append(s('cons', 2, 2, 3, r'一個質量為 0.30 kg 的小球在光滑斜道上離地 0.45 m 的位置由靜止釋放。不計空氣阻力，求小球滾到離地 0.20 m 的位置時的動能。' + GZ,
    r'A small ball of mass 0.30 kg is released from rest on a smooth ramp at a point 0.45 m above the ground. Neglecting air resistance, find the kinetic energy of the ball when it is 0.20 m above the ground. ' + GE,
    r'$\text{KE}=mg\Delta h=0.30\times9.81\times(0.45-0.20)$ \quad 1M\\ $=%s$ J \quad 1A' % sf(KE_t6), r'$\text{KE}=mg\Delta h=0.30\times9.81\times(0.45-0.20)$ \quad 1M\\ $=%s$ J \quad 1A' % sf(KE_t6)))
h_t7 = 1.5 * (1 - math.cos(rad(25)))
v_t7 = math.sqrt(2 * g * h_t7)
NUM['tc7'] = v_t7
SS.append(s('cons', 3, 3, 4, r'一個單擺的擺繩長 1.5 m。擺錘被拉到擺繩與豎直成 $25^\circ$ 的位置，然後由靜止釋放。不計空氣阻力，求擺錘經過最低點時的速率。' + GZ,
    r'The string of a simple pendulum is 1.5 m long. The bob is pulled aside until the string makes $25^\circ$ with the vertical and is released from rest. Neglecting air resistance, find the speed of the bob at the lowest point. ' + GE,
    r'$h=1.5-1.5\cos25^\circ=%s$ m \quad 1M\\ $v=\sqrt{2(9.81)(%s)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(h_t7), sf(h_t7), sf(v_t7)),
    r'$h=1.5-1.5\cos25^\circ=%s$ m \quad 1M\\ $v=\sqrt{2(9.81)(%s)}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(h_t7), sf(h_t7), sf(v_t7))))
Q += SS


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
            assert '<W' not in q['why_zh'] and '<W' not in q['why_en'] and '<C>' not in q['why_zh'] + q['why_en']
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:20], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = {}
    for q in Q:
        cnt[(q['topic'], q['kind'])] = cnt.get((q['topic'], q['kind']), 0) + 1
    assert cnt == {('loss', 'MC'): 33, ('cons', 'MC'): 17, ('loss', 'SQ'): 20, ('cons', 'SQ'): 10,
                   ('loss', 'S'): 13, ('cons', 'S'): 7}, cnt
    # 數值重算（獨立重算主要答案）
    assert abs(NUM['m4'] - 5000) < 1e-9 and abs(NUM['m7'] - 36) < 1e-9 and abs(NUM['m17'] - 6) < 1e-9
    assert abs(NUM['m13'] - (12 + 1250 * 400 / 2 / 7500)) < 1e-9
    assert abs(NUM['m25'] - math.sqrt(2 * (g * 0.5 - 2) * 18 / (g * 0.5 + 2))) < 1e-9
    assert abs(NUM['c14'] - math.sqrt(g * 0.5 * 2 / 3)) < 1e-9
    assert abs(NUM['sl20'][2] - 1.1772 / 0.3) < 1e-9 and 3 < NUM['sl20'][2] < 4
    assert all(a > b for a, b in zip(*NUM['sc4']))      # 1/2 v^2 略小於 gh
    assert 1.5 < 2.0 - 0 and 0 < 2.0 - 0.1 * g * 1.2 / 0.6 < 0.5
    n = len(Q)
    dd = [sum(1 for q in Q if q['diff'] == d) for d in (1, 2, 3)]
    assert n == 100 and 25 <= dd[0] <= 35 and 45 <= dd[1] <= 55 and 15 <= dd[2] <= 25, dd
    let = [q['answer'] for q in Q if q['kind'] == 'MC']
    assert all(10 <= let.count(x) <= 15 for x in 'ABCD'), let
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q))
    assert sqf >= 15, sqf
    figs_n = sum(1 for q in Q if 'fig' in q or 'fig_zh' in q)
    return dd, {x: let.count(x) for x in 'ABCD'}, figs_n, sqf


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
