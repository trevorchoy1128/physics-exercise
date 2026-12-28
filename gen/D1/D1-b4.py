# D1 新題 批次 D1-b4：電場線（lines）及電場強度（efield）
# 重點：電場線作圖、中性點、E = F/q
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'lines': {'zh': '電場線', 'en': 'Electric field lines'},
    'efield': {'zh': '電場強度', 'en': 'Electric field strength'},
}

K = 8.99e9          # 1/(4πε0)
EPS = 8.85e-12
E0 = 1.60e-19
ME = 9.11e-31
MP = 1.67e-27
G = 9.81
EPSTXT_ZH = r'（$\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$）'
EPSTXT_EN = r'($\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$)'
KF = r'\dfrac{1}{4\pi\varepsilon_0}'


def kc():
    return 1 / (4 * math.pi * EPS)


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（ROUND_HALF_UP，保留尾 0）。"""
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
    """科學記數（不含 $）：a\\times10^{b}，ROUND_HALF_UP。"""
    neg = x < 0
    x = abs(x)
    e = math.floor(math.log10(x))
    m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    s = r'%s\times10^{%d}' % (str(m), e)
    return ('-' if neg else '') + s


def num(x, n=3):
    """數值：|x| 在 0.01–9999 用一般寫法，否則科學記數（不含 $）。"""
    if 0.01 <= abs(x) < 1e4:
        return sf(x, n)
    return sci(x, n)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2mm]}'


def pc(x, y, sign, lab=None, pos='above', r=0.2):
    """點電荷：白底黑圈，內有 + 或 −。"""
    t = r'\filldraw[fill=white,draw=black,thick] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    a = r * 0.55
    t += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - a, y, x + a, y)
    if sign == '+':
        t += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y - a, x, y + a)
    if lab:
        off = {'above': (0, r), 'below': (0, -r), 'left': (-r, 0), 'right': (r, 0),
               'above left': (-0.7 * r, 0.7 * r), 'above right': (0.7 * r, 0.7 * r),
               'below left': (-0.7 * r, -0.7 * r), 'below right': (0.7 * r, -0.7 * r)}[pos]
        t += r'\node[%s,inner sep=1.5pt,fill=white] at (%.3f,%.3f) {%s};' % (pos, x + off[0], y + off[1], lab)
    return t


def dot(x, y, lab=None, pos='above'):
    t = r'\fill (%.3f,%.3f) circle (1.5pt);' % (x, y)
    if lab:
        t += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return t


def dim(x0, x1, y, lab, pos='below'):
    t = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]},thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y, x1, y)
    t += r'\draw[thin,gray] (%.3f,%.3f) -- ++(0,0.24) (%.3f,%.3f) -- ++(0,0.24);' % (x0, y - 0.12, x1, y - 0.12)
    t += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, (x0 + x1) / 2, y, lab)
    return t


def seg_arrow(x0, y0, x1, y1, opt='thick', pos=0.5):
    """直線，箭咀在中間。"""
    mx, my = x0 + (x1 - x0) * pos, y0 + (y1 - y0) * pos
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x0, y0, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x1, y1))


# ---- 電場線追蹤 ----
def efield(ch, x, y):
    ex = ey = 0.0
    for (cx, cy, q) in ch:
        dx, dy = x - cx, y - cy
        r2 = dx * dx + dy * dy
        if r2 < 1e-12:
            continue
        r3 = r2 ** 1.5
        ex += q * dx / r3
        ey += q * dy / r3
    return ex, ey


def trace(ch, x, y, sgn, box, stop_r=0.2, h=0.03, nmax=3000):
    pts = [(x, y)]
    def f(px, py):
        ex, ey = efield(ch, px, py)
        m = math.hypot(ex, ey) or 1e-12
        return sgn * ex / m, sgn * ey / m
    for _ in range(nmax):
        k1 = f(x, y); k2 = f(x + h / 2 * k1[0], y + h / 2 * k1[1])
        k3 = f(x + h / 2 * k2[0], y + h / 2 * k2[1]); k4 = f(x + h * k3[0], y + h * k3[1])
        x += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        y += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        pts.append((x, y))
        if not (box[0] <= x <= box[1] and box[2] <= y <= box[3]):
            return pts, 'out'
        for (cx, cy, q) in ch:
            if q * sgn < 0 and math.hypot(x - cx, y - cy) < stop_r:
                return pts, 'hit'
    return pts, 'max'


def clean(pts, step=0.08):
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= step:
            out.append(p)
    if len(out) > 1:
        out[-1] = pts[-1]
    else:
        out.append(pts[-1])
    return out


def arrow_on(pts, pos=0.5):
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    tgt = L[-1] * pos
    i = next(k for k in range(len(L)) if L[k] >= tgt)
    i = min(max(i, 1), len(pts) - 1)
    j = i
    while j < len(pts) - 1 and L[j] - L[i - 1] < 0.08:
        j += 1
    a, b = pts[i - 1], pts[j]
    return r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, a[0], a[1], b[0], b[1])


def field_fig(ch, k=6, vis=(-3, 3, -1.8, 1.8), off=0.5, r0=0.2, apos=0.5, drop_out=False):
    """電場線（裁剪到 vis）；ch=[(x,y,q)]。每單位電荷 k 條線。"""
    big = (vis[0] - 6, vis[1] + 6, vis[2] - 6, vis[3] + 6)
    def inside(p):
        return vis[0] <= p[0] <= vis[1] and vis[2] <= p[1] <= vis[3]
    lines = []
    for (cx, cy, q) in ch:
        n = max(2, int(round(k * abs(q))))
        sgn = 1 if q > 0 else -1
        for i in range(n):
            a = 2 * math.pi * (i + off) / n
            for (ox, oy, oq) in ch:
                if (ox, oy) != (cx, cy) and abs(math.sin(a - math.atan2(oy - cy, ox - cx))) < 0.05:
                    a += 0.12   # 避免電場線沿兩電荷連線出發（經過中性點時會分岔）
            pts, why = trace(ch, cx + r0 * math.cos(a), cy + r0 * math.sin(a), sgn, big, r0)
            if why == 'max' or (drop_out and sgn > 0 and why == 'out'):
                continue
            if sgn < 0:
                if why == 'hit':
                    continue
                pts = pts[::-1]
            lines.append(pts)
    body, arrows = '', ''
    for pts in lines:
        body += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % p for p in clean(pts))
        run, started = [], False
        for p in pts:
            if inside(p):
                run.append(p); started = True
            elif started:
                break
        if len(run) >= 4:
            arrows += arrow_on(run, apos)
    return (r'\begin{scope}\clip (%.2f,%.2f) rectangle (%.2f,%.2f);' % (vis[0], vis[2], vis[1], vis[3]) +
            body + r'\end{scope}' + arrows)


def radial(x, y, sign, n=8, r0=0.2, r1=1.3, off=0.0, mixed=False):
    t = ''
    for i in range(n):
        a = 2 * math.pi * (i + off) / n
        p0 = (x + r0 * math.cos(a), y + r0 * math.sin(a))
        p1 = (x + r1 * math.cos(a), y + r1 * math.sin(a))
        s = sign
        if mixed and i % 2:
            s = '+' if sign == '-' else '-'
        if s == '-':
            p0, p1 = p1, p0
        t += seg_arrow(p0[0], p0[1], p1[0], p1[1])
    return t


def panels(bodies, w=3.6, h=3.2, cols=2, labels='ABCD', frame=True):
    """多幅小圖排成格子，左上角標 A–D。每個 body 以 (0,0) 為中心，範圍約 ±w/2, ±h/2。"""
    t = PIC
    for i, b in enumerate(bodies):
        cx = (i % cols) * (w + 0.4)
        cy = -(i // cols) * (h + 0.4)
        t += r'\begin{scope}[shift={(%.2f,%.2f)}]' % (cx, cy)
        if frame:
            t += r'\draw[gray] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (-w / 2, -h / 2, w / 2, h / 2)
        t += r'\node[font=\bfseries,anchor=north west] at (%.2f,%.2f) {%s};' % (-w / 2 + 0.05, h / 2 - 0.05, labels[i])
        t += b + r'\end{scope}'
    return t + END


def hplates(x0, x1, yt, yb, top='+', bot='-', n=6, th=0.1):
    t = r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0, yt, x1, yt + th)
    t += r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0, yb - th, x1, yb)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        if top:
            t += r'\node[above,inner sep=1pt] at (%.3f,%.3f) {$%s$};' % (x, yt + th, top)
        if bot:
            t += r'\node[below,inner sep=1pt] at (%.3f,%.3f) {$%s$};' % (x, yb - th, bot)
    return t


def vplates(xl, xr, y0, y1, left='+', right='-', n=5, th=0.1):
    t = r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xl - th, y0, xl, y1)
    t += r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xr, y0, xr + th, y1)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        if left:
            t += r'\node[left,inner sep=1pt] at (%.3f,%.3f) {$%s$};' % (xl - th, y, left)
        if right:
            t += r'\node[right,inner sep=1pt] at (%.3f,%.3f) {$%s$};' % (xr + th, y, right)
    return t


def line_charges(items, scale, dims=(), y=0.0, extra=''):
    """直線上的點電荷：items=[(x_m, sign, 標籤, 標籤位置)]；dims=[(x0_m, x1_m, 文字)]；scale 每 m 多少 cm（tikz 單位）。"""
    t = PIC
    xs = [it[0] * scale for it in items]
    t += r'\draw[gray,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (min(xs) - 1.0, y, max(xs) + 1.0, y)
    for (xm, sg, lab, pos) in items:
        t += pc(xm * scale, y, sg, lab, pos)
    for k, (a, b, lab) in enumerate(dims):
        t += dim(a * scale, b * scale, y - 0.65 - 0.55 * k, lab)
    return t + extra + END


def egg_pt(t, a=1.5, b=0.95, p=0.72):
    x = a * math.cos(t)
    y = b * math.sin(t) * (1 - p * math.cos(t)) * 0.75
    dx = -a * math.sin(t)
    dy = 0.75 * b * (math.cos(t) * (1 - p * math.cos(t)) + math.sin(t) * p * math.sin(t))
    m = math.hypot(dx, dy)
    nx, ny = dy / m, -dx / m          # 參數逆時針時的外法線
    return x, y, nx, ny


def egg_path(**k):
    pts = [egg_pt(2 * math.pi * i / 150, **k)[:2] for i in range(150)]
    return r'\filldraw[fill=gray!25,draw=black,thick] plot[smooth cycle] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % p for p in pts)


def table(rows, cw=1.45, hw=2.6, rh=0.6):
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
        yy = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, yy, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, yy, v)
    return b + END


def grid_graph(W, H, nx, ny, xl, yl, xticks, yticks, curve='', extra=''):
    """方格紙線圖（正方形方格）：W×H 單位，每格 1 單位 ÷ (nx/W)。xticks=[(pos, 文字)]。"""
    t = PIC
    s = W / nx
    assert abs(H / ny - s) < 1e-9, '方格要正方形'
    t += r'\draw[gray!35,step=%.3f] (0,0) grid (%.3f,%.3f);' % (s / 2, W, H)
    t += r'\draw[gray!70,step=%.3f] (0,0) grid (%.3f,%.3f);' % (s, W, H)
    t += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.3, xl)
    t += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.3, yl)
    for p, lab in xticks:
        t += r'\draw (%.3f,0) -- ++(0,-0.08) node[below] {%s};' % (p, lab)
    for p, lab in yticks:
        t += r'\draw (0,%.3f) -- ++(-0.08,0) node[left] {%s};' % (p, lab)
    t += r'\node[below left] at (0,0) {0};'
    return t + curve + extra + END


def figs(fz, fe):
    return {'fig_zh': fz, 'fig_en': fe}


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


def mc(topic, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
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
    Q.append(d)
    return d


def mcfig(topic, diff, zh, en, letter, why_zh, why_en, **kw):
    """選項為圖 A–D 的 MC。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en, 'opts': ['A', 'B', 'C', 'D'], 'optfig': True}
    d.update(kw)
    Q.append(d)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def neutral_same(q1, q2, d):
    """同號電荷 q1(在 0)、q2(在 d)：中性點與 q1 的距離。"""
    r = math.sqrt(abs(q1) / abs(q2))
    return d * r / (1 + r)


def neutral_opp(q1, q2, d):
    """異號：中性點在較小電荷外側；回傳 (與較小電荷的距離, 較小電荷是 1 或 2)。"""
    a, b = abs(q1), abs(q2)
    small, big, which = (a, b, 1) if a < b else (b, a, 2)
    r = math.sqrt(small / big)
    x = r * d / (1 - r)
    return x, which


# =====================================================================
#  以下是題目
# =====================================================================
# ---------------------------------------------------------------------
# 額外圖件
# ---------------------------------------------------------------------
def pear_lines(mode, n=12, L=0.75):
    """帶正電、一端較尖的導體及其表面附近的電場線。
    mode: 'sharp'（尖端密、垂直）、'blunt'（鈍端密）、'slant'（尖端密但斜出）、'even'（等距）。"""
    M = 600
    ts = [2 * math.pi * i / M for i in range(M + 1)]
    P_ = [egg_pt(t) for t in ts]
    arc = [0.0]
    for i in range(1, len(P_)):
        arc.append(arc[-1] + math.hypot(P_[i][0] - P_[i - 1][0], P_[i][1] - P_[i - 1][1]))
    def w(t):
        if mode == 'even':
            return 1.0
        c = math.cos(t)  # t=0 為尖端
        if mode in ('sharp', 'slant'):
            return 0.35 + 3.0 * max(c, 0) ** 3
        return 0.35 + 3.0 * max(-c, 0) ** 3
    cum = [0.0]
    for i in range(1, len(ts)):
        cum.append(cum[-1] + w(ts[i]) * (arc[i] - arc[i - 1]))
    out = egg_path()
    for k in range(n):
        target = cum[-1] * (k + 0.5) / n
        i = next(j for j in range(len(cum)) if cum[j] >= target)
        x, y, nx, ny = P_[i]
        if mode == 'slant':
            a = math.radians(40)
            nx, ny = nx * math.cos(a) - ny * math.sin(a), nx * math.sin(a) + ny * math.cos(a)
        out += seg_arrow(x, y, x + L * nx, y + L * ny)
    return out


def mini_axes(w=2.8, h=2.0, xl='$x$', yl='$E$'):
    t = r'\draw[->] (-1.4,-0.9) -- (1.5,-0.9) node[right,inner sep=1pt] {%s};' % xl
    t += r'\draw[->] (-1.4,-0.9) -- (-1.4,1.25) node[above,inner sep=1pt] {%s};' % yl
    return t


def curve_pts(fn, x0, x1, n=40, ox=-1.4, oy=-0.9, sx=1.0, sy=1.0):
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append((ox + sx * x, oy + sy * fn(x)))
    return r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % p for p in pts)


def Emag(ch, x, y):
    ex, ey = efield(ch, x, y)
    return math.hypot(ex, ey)


# =====================================================================
#  lines：MC
# =====================================================================
T = 'lines'

# L-MC1 易：孤立負電荷的電場線（圖選項）
b = [radial(0, 0, '+'), radial(0, 0, '-'),
     ''.join(r'\draw[thick] (0,0) circle (%.2f);' % r + r'\draw[thick,%s] (%.3f,0.01) -- (%.3f,-0.01);' % (AR, r, r) for r in (0.55, 0.9, 1.25)),
     radial(0, 0, '-', mixed=True)]
b = [x + pc(0, 0, '-') for x in b]
mcfig(T, 1,
      r'一個帶負電的細小金屬球放在遠離其他物體的地方，可視為一個孤立的負點電荷。下列哪一個圖最能表示它周圍的電場線？',
      r'A small negatively charged metal sphere is placed far away from other objects. It can be treated as an isolated negative point charge. Which diagram best shows the electric field lines around it?',
      'B',
      r'電場線「正出負入」：電場線沿徑向指向負電荷。A 的方向向外，屬正電荷；C 的電場線繞電荷打圈，不正確；D 有向內有向外，同一電荷周圍的電場方向不會這樣交替。',
      r'Field lines start on positive charges and end on negative charges, so they point radially inwards towards a negative charge. A points outwards (a positive charge); C shows closed loops around the charge, which is wrong; D mixes inward and outward lines, which cannot happen around a single charge.',
      fig=panels(b))

# L-MC2 易：電場線的性質（判斷）
mc(T, 1,
   r'以下哪些有關電場線的陳述是正確的？\\(1) 電場線上某點的切線方向，就是正電荷在該點所受電力的方向。\\(2) 電場線越疏的地方，電場越強。\\(3) 電場線在帶電導體的表面與表面成直角。',
   r'Which of the following statements about electric field lines is/are correct?\\(1) The tangent to a field line at a point gives the direction of the electric force on a positive charge at that point.\\(2) The farther apart the field lines, the stronger the electric field.\\(3) Field lines meet the surface of a charged conductor at right angles.',
   st('13'), [st('12'), st('23'), st('123')], 'A',
   r'(1) 正確：電場方向定義為正電荷受力的方向。(2) 錯誤：電場線越密，電場越強。(3) 正確：導體表面的電場與表面垂直。',
   r'(1) Correct: the field direction is defined as the direction of the force on a positive charge. (2) Wrong: the closer the lines, the stronger the field. (3) Correct: the field at the surface of a conductor is perpendicular to the surface.')

# L-MC3 易：帶負電導體表面附近的電場方向
blk = r'\filldraw[fill=gray!25,draw=black,thick,rounded corners=4pt] (-2.2,-1.2) rectangle (2.2,0);'
for xx in (-1.6, -0.8, 0.8, 1.6):
    blk += r'\node at (%.2f,-0.25) {$-$};' % xx
px, py = 0.0, 1.05
fA = PIC + blk + dot(px, py)
fA += r'\node[left,inner sep=4pt] at (%.2f,%.2f) {P};' % (px, py)
fA += r'\draw[very thick,%s] (%.2f,%.2f) -- ++(0,0.85) node[above,inner sep=1pt] {A};' % (AR, px, py)
fA += r'\draw[very thick,%s] (%.2f,%.2f) -- ++(0.85,0) node[right,inner sep=1pt] {B};' % (AR, px, py)
fA += r'\draw[very thick,%s] (%.2f,%.2f) -- ++(0.0,-0.9) node[left,inner sep=3pt,pos=0.75] {C};' % (AR, px, py)
fA += r'\draw[very thick,%s] (%.2f,%.2f) -- ++(0.64,-0.64) node[right,inner sep=2pt] {D};' % (AR, px, py)
fA += END
mc(T, 1,
   r'一塊帶負電的金屬塊放在絕緣座上（圖中只顯示其上半部）。P 點貼近金屬塊平坦的頂面。哪一個箭咀最能表示 P 點的電場方向？',
   r'A negatively charged metal block is placed on an insulating stand (only its upper part is shown). Point P is very close to the flat top surface of the block. Which arrow best shows the direction of the electric field at P?',
   'C', ['A', 'B', 'D'], 'C',
   r'電場線終止於負電荷，並與導體表面垂直，所以 P 點的電場垂直指向金屬塊表面（向下）。A 是帶正電時的方向；B 和 D 不垂直於表面。',
   r'Field lines end on negative charges and meet a conductor surface at right angles, so the field at P points perpendicularly into the surface (downwards). A would be the direction for a positively charged block; B and D are not perpendicular to the surface.',
   fig=fA)

# L-MC4 易：平行板電場方向
mc(T, 1,
   r'兩塊水平金屬板連接到 E.H.T. 電源，上板帶負電，下板帶正電。兩板之間（遠離板邊）的電場方向是怎樣的？',
   r'Two horizontal metal plates are connected to an E.H.T. supply. The upper plate is negative and the lower plate is positive. What is the direction of the electric field between the plates (away from the edges)?',
   ('垂直向上', 'vertically upwards'),
   [('垂直向下', 'vertically downwards'), ('水平，與板平行', 'horizontal, parallel to the plates'), ('兩板之間沒有電場', 'there is no field between the plates')], 'A',
   r'電場線由正電荷出發，終止於負電荷，所以由下板（正）指向上板（負），即垂直向上。B 把方向倒轉；C 錯誤，電場線與板面垂直；D 錯誤，兩板之間有均勻電場。',
   r'Field lines run from positive to negative charges, i.e. from the lower (positive) plate to the upper (negative) plate: vertically upwards. B reverses the direction; C is wrong because the lines are perpendicular to the plates; D is wrong because there is a uniform field between the plates.')

# L-MC5 易：電場線數目與電荷量成正比
mc(T, 1,
   r'一名學生繪畫點電荷 $+4Q$ 和 $-3Q$ 周圍的電場線。他由 $+4Q$ 畫出 24 條電場線。為了正確顯示兩者電荷量的比例，應有多少條電場線終止於 $-3Q$？',
   r'A student draws the electric field lines around point charges $+4Q$ and $-3Q$. He draws 24 lines leaving $+4Q$. To show the ratio of the magnitudes of the charges correctly, how many lines should end on $-3Q$?',
   '18', ['6', '32', '24'], 'D',
   r'電場線數目與電荷量成正比：$24\times\dfrac{3}{4}=18$。A：用了 $24\div4$；C：以為所有線都終止於 $-3Q$；B：把比例倒轉 $24\times\dfrac{4}{3}$。',
   r'The number of lines is proportional to the magnitude of the charge: $24\times\dfrac{3}{4}=18$. A: used $24\div4$; C: assumed all the lines end on $-3Q$; B: inverted the ratio, $24\times\dfrac{4}{3}$.')

# L-MC6 易：中性點定義
mc(T, 1,
   r'在一個電場中，「中性點」是指甚麼？',
   r'In an electric field, what is meant by a "neutral point"?',
   ('合電場強度為零的點', 'a point where the resultant electric field strength is zero'),
   [('不帶電荷的點', 'a point where there is no charge'),
    ('兩條電場線相交的點', 'a point where two field lines cross'),
    ('與兩個電荷距離相等的點', 'a point equidistant from two charges')], 'B',
   r'中性點是各電荷在該點產生的電場互相抵消、合電場為零的位置。C 錯，電場線永不相交；A 錯，空間中大部分點都沒有電荷但電場不為零；D 只在兩電荷相同時才成立。',
   r'A neutral point is where the fields due to the charges cancel, giving zero resultant field. C is wrong: field lines never cross; A is wrong: most points in space have no charge but still have a field; D is true only for two identical charges.')

# L-MC7 易：兩個相同負電荷的中性點
mc(T, 1,
   r'兩個相同的負點電荷固定在相距 12 cm 的兩點。它們的中性點在哪裏？',
   r'Two identical negative point charges are fixed 12 cm apart. Where is their neutral point?',
   ('兩電荷連線的中點', 'at the mid-point of the line joining the charges'),
   [('兩電荷連線的延長線上，距離較近的電荷 12 cm', 'on the extension of the line joining them, 12 cm from the nearer charge'),
    ('兩電荷的中垂線上，距離中點 6 cm', 'on the perpendicular bisector, 6 cm from the mid-point'),
    ('沒有中性點，因為兩電荷都帶負電', 'there is no neutral point because both charges are negative')], 'C',
   r'兩電荷相同，在中點產生的電場大小相等、方向相反，互相抵消，所以中點是中性點。同號電荷的中性點必定在兩者之間；中垂線上其他點的兩個電場不在同一直線上，不能抵消。',
   r'The charges are identical, so at the mid-point their fields are equal in magnitude and opposite in direction and cancel. For like charges the neutral point lies between them; at other points on the bisector the two fields are not along the same line and cannot cancel.')

# L-MC8 易：電場線密的意思
fE = PIC
for i, yy in enumerate([-1.2, -0.6, 0, 0.6, 1.2]):
    # 由左（疏）至右（密）逐漸收窄的電場線
    pts = [(-2.4 + 4.8 * j / 20, yy * (1 - 0.6 * j / 20)) for j in range(21)]
    fE += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % p for p in pts) + arrow_on(pts, 0.5)
fE += dot(-1.7, -0.27) + r'\node[left,inner sep=2pt] at (-1.75,-0.27) {X};' + dot(1.7, 0.15) + r'\node[right,inner sep=2pt] at (1.75,0.15) {Y};' + END
mc(T, 1,
   r'下圖顯示某區域內的電場線。X 和 Y 是該區域內的兩點。以下哪一項正確？',
   r'The figure shows the electric field lines in a region. X and Y are two points in the region. Which of the following is correct?',
   ('Y 點的電場比 X 點的強，因為 Y 附近的電場線較密', 'The field at Y is stronger than at X because the lines are closer together near Y'),
   [('X 點的電場比 Y 點的強，因為 X 附近的電場線較疏', 'The field at X is stronger than at Y because the lines are farther apart near X'),
    ('兩點的電場強度相同，因為電場線都指向右方', 'The field strengths at the two points are equal because all the lines point to the right'),
    ('Y 點的電場較強，因為 Y 較接近箭咀所指的方向', 'The field at Y is stronger because Y is farther along the direction of the arrows')], 'D',
   r'電場線的疏密代表電場強弱：越密越強。Y 附近的電場線較密，所以 Y 點的電場較強。電場強弱與電場方向或「順着箭咀走了多遠」無關。',
   r'The density of field lines shows the field strength: the closer the lines, the stronger the field. The lines are closer near Y, so the field is stronger at Y. Strength does not depend on the direction of the lines or on how far along the arrows a point is.',
   fig=fE)

# L-MC9 易：電場線不相交的原因
mc(T, 1,
   r'為甚麼兩條電場線永不相交？',
   r'Why do two electric field lines never cross each other?',
   ('因為電場中每一點只有一個電場方向', 'because the electric field has only one direction at each point'),
   [('因為電場線之間互相排斥', 'because field lines repel each other'),
    ('因為每條電場線都由同一個電荷出發', 'because every field line starts from the same charge'),
    ('因為相交處的電場會無限大', 'because the field would be infinitely strong where they cross')], 'A',
   r'若兩條電場線相交，交點便會有兩個不同的切線方向，即該點的電場有兩個方向，這是不可能的。電場線只是描述電場的工具，本身不會互相排斥。',
   r'If two lines crossed, the crossing point would have two different tangent directions, i.e. two field directions at one point, which is impossible. Field lines are only a way of describing the field; they do not repel each other.')

# L-MC10 易：帶電金屬球外的電場線
mc(T, 1,
   r'一個帶正電的金屬球放在遠離其他物體的地方。以下哪些有關球外電場線的陳述是正確的？\\(1) 電場線沿徑向離開球面。\\(2) 球外的電場線分佈與一個位於球心、電荷量相同的點電荷的相同。\\(3) 離球越遠，電場線越疏。',
   r'A positively charged metal sphere is placed far away from other objects. Which of the following statements about the field lines outside the sphere is/are correct?\\(1) The field lines leave the surface radially.\\(2) The pattern outside the sphere is the same as that of a point charge of the same charge at the centre of the sphere.\\(3) The farther from the sphere, the farther apart the field lines.',
   st('123'), [st('1'), st('13'), st('23')], 'C',
   r'電荷均勻分佈在球面上，電場線垂直球面，即沿徑向向外 (1)；球外的分佈與位於球心的點電荷相同 (2)；徑向線越遠越分開，電場越弱 (3)。三項都正確。',
   r'The charge spreads evenly over the sphere and the lines leave perpendicular to the surface, i.e. radially (1). Outside, the pattern is the same as that of a point charge at the centre (2). Radial lines spread out with distance, so the field weakens (3). All three are correct.')

# L-MC11 中：由電場線圖判斷電性及電荷量
def blank_charge(x, y, lab, pos='below', r=0.2):
    return (r'\filldraw[fill=white,draw=black,thick] (%.3f,%.3f) circle (%.3f);' % (x, y, r) +
            r'\node[%s,inner sep=1.5pt,fill=white] at (%.3f,%.3f) {%s};' % (pos, x, y - r, lab))
fX = PIC + field_fig([(-1.2, 0, 2), (1.2, 0, -1)], k=6, vis=(-3, 3.2, -1.9, 1.9)) + blank_charge(-1.2, 0, 'X') + blank_charge(1.2, 0, 'Y') + END
mc(T, 2,
   r'下圖顯示兩個點電荷 X 和 Y 周圍的電場線（圖中沒有標示電荷的正負）。以下哪一項正確？',
   r'The figure shows the electric field lines around two point charges X and Y (the signs of the charges are not shown). Which of the following is correct?',
   ('X 帶正電，Y 帶負電，X 的電荷量較大', 'X is positive, Y is negative, and X has the larger magnitude of charge'),
   [('X 帶正電，Y 帶負電，兩者電荷量相等', 'X is positive, Y is negative, and their magnitudes are equal'),
    ('X 帶負電，Y 帶正電，X 的電荷量較大', 'X is negative, Y is positive, and X has the larger magnitude of charge'),
    ('X 和 Y 都帶正電，X 的電荷量較大', 'X and Y are both positive, and X has the larger magnitude of charge')], 'B',
   r'箭咀由 X 指向 Y，所以 X 帶正電、Y 帶負電。由 X 出發的電場線比終止於 Y 的多，部分線伸延到遠處，所以 X 的電荷量較大。A 錯，因電荷量相等時所有線都會由 X 到 Y；C 方向倒轉；D 錯，同號電荷之間的電場線不會互相連接。',
   r'The arrows point from X to Y, so X is positive and Y is negative. More lines leave X than end on Y; some lines from X go off to far away, so X has the larger magnitude. A is wrong: with equal magnitudes all lines from X would end on Y; C reverses the signs; D is wrong: lines do not join two like charges.',
   fig=fX)

# L-MC12 中：+Q 與 +4Q 中性點
d, q1, q2 = 0.60, 1, 4
x = neutral_same(q1, q2, d)
mc(T, 2,
   r'點電荷 $+Q$ 和 $+4Q$ 相距 0.60 m。中性點與 $+Q$ 的距離是多少？',
   r'Point charges $+Q$ and $+4Q$ are 0.60 m apart. What is the distance of the neutral point from $+Q$?',
   sf(x, 2) + ' m', [sf(d / 2, 2) + ' m', sf(d / 5, 2) + ' m', sf(d - x, 2) + ' m'], 'A',
   r'設中性點與 $+Q$ 相距 $x$：$\dfrac{Q}{x^2}=\dfrac{4Q}{(0.60-x)^2}$，$0.60-x=2x$，$x=%s$ m。B：誤以為在中點；C：沒有開方，按 $1:4$ 分配距離；D：這是與 $+4Q$ 的距離。' % sf(x, 2),
   r'Let the neutral point be $x$ from $+Q$: $\dfrac{Q}{x^2}=\dfrac{4Q}{(0.60-x)^2}$, so $0.60-x=2x$ and $x=%s$ m. B: assumed the mid-point; C: forgot the square root and divided the distance in the ratio $1:4$; D: this is the distance from $+4Q$.' % sf(x, 2))
assert abs(x - 0.20) < 1e-9

# L-MC13 中：+9Q 與 -4Q
d = 0.20
x, which = neutral_opp(9, -4, d)
assert which == 2 and abs(x - 0.40) < 1e-9
mc(T, 2,
   r'點電荷 $+9Q$ 和 $-4Q$ 相距 0.20 m。中性點在哪裏？',
   r'Point charges $+9Q$ and $-4Q$ are 0.20 m apart. Where is the neutral point?',
   ('在兩電荷連線的延長線上，$-4Q$ 外側，與 $-4Q$ 相距 0.40 m', 'on the line through the charges, outside $-4Q$, 0.40 m from $-4Q$'),
   [('在兩電荷之間，與 $-4Q$ 相距 0.080 m', 'between the charges, 0.080 m from $-4Q$'),
    ('在兩電荷連線的延長線上，$+9Q$ 外側，與 $+9Q$ 相距 0.40 m', 'on the line through the charges, outside $+9Q$, 0.40 m from $+9Q$'),
    ('在兩電荷之間，與 $+9Q$ 相距 0.12 m', 'between the charges, 0.12 m from $+9Q$')], 'C',
   r'異號電荷在兩者之間的電場同向，不能抵消；中性點在電荷量較小的 $-4Q$ 外側。設與 $-4Q$ 相距 $x$：$\dfrac{9Q}{(0.20+x)^2}=\dfrac{4Q}{x^2}$，$3x=2(0.20+x)$，$x=0.40$ m。A、D 錯放在兩電荷之間；B 錯放在較大電荷外側。',
   r'Between unlike charges the two fields point the same way and cannot cancel; the neutral point lies outside the smaller charge $-4Q$. Let it be $x$ from $-4Q$: $\dfrac{9Q}{(0.20+x)^2}=\dfrac{4Q}{x^2}$, so $3x=2(0.20+x)$ and $x=0.40$ m. A and D wrongly place it between the charges; B places it outside the larger charge.')

# L-MC14 中：由電場線圖判斷（+4Q, +Q）
fY = PIC + field_fig([(-1.3, 0, 4), (1.3, 0, 1)], k=4, vis=(-3.2, 3.2, -2.0, 2.0)) + pc(-1.3, 0, '+', 'X', 'below') + pc(1.3, 0, '+', 'Y', 'below') + END
mc(T, 2,
   r'下圖顯示兩個點電荷 X 和 Y 周圍的電場線。以下哪些陳述是正確的？\\(1) X 的電荷量比 Y 的大。\\(2) X 和 Y 之間有一個中性點。\\(3) 中性點與 X 的距離比與 Y 的距離大。',
   r'The figure shows the electric field lines around two point charges X and Y. Which of the following statements is/are correct?\\(1) X has a larger magnitude of charge than Y.\\(2) There is a neutral point between X and Y.\\(3) The neutral point is farther from X than from Y.',
   st('123'), [st('12'), st('2'), st('13')], 'D',
   r'由 X 出發的電場線較多，所以 X 的電荷量較大 (1)。兩者都帶正電，中性點在兩者之間 (2)，而且較接近電荷量較小的 Y (3)。三項都正確。',
   r'More lines leave X, so X has the larger charge (1). Both are positive, so the neutral point lies between them (2), closer to the smaller charge Y (3). All three are correct.',
   fig=fY)

# L-MC15 中：+Q 與 -Q 沒有中性點
mc(T, 2,
   r'點電荷 $+Q$ 和 $-Q$ 相隔一段距離。在兩者周圍（不計無限遠處），哪裏有中性點？',
   r'Point charges $+Q$ and $-Q$ are some distance apart. Where around them (excluding points infinitely far away) is there a neutral point?',
   ('沒有中性點', 'there is no neutral point'),
   [('兩電荷連線的中點', 'at the mid-point of the line joining them'),
    ('兩電荷連線的延長線上，$+Q$ 外側', 'on the line through them, outside $+Q$'),
    ('兩電荷的中垂線上', 'on their perpendicular bisector')], 'A',
   r'在兩者之間，兩個電場都指向 $-Q$，不能抵消；在延長線上，該點較接近其中一個電荷，兩電荷量又相等，所以較近者的電場較強，也不能抵消；在中垂線上，兩電場的合成指向與連線平行的方向，不為零。所以沒有中性點。',
   r'Between the charges both fields point towards $-Q$ and cannot cancel. On the extension of the line, the point is nearer one charge and the magnitudes are equal, so the nearer charge always gives the stronger field. On the bisector the resultant is parallel to the line joining the charges and is not zero. Hence there is no neutral point.')

# L-MC16 中：平行板電場線（判斷）
mc(T, 2,
   r'兩塊平行金屬板連接到 E.H.T. 電源。以下哪些有關兩板之間及附近電場線的陳述是正確的？\\(1) 在兩板之間遠離板邊的地方，電場線平行而且等距。\\(2) 在板邊附近，電場線向外彎曲。\\(3) 越接近正極板，電場線越密。',
   r'Two parallel metal plates are connected to an E.H.T. supply. Which of the following statements about the field lines between and near the plates is/are correct?\\(1) Between the plates and away from the edges, the lines are parallel and evenly spaced.\\(2) Near the edges of the plates, the lines curve outwards.\\(3) The lines are closer together nearer the positive plate.',
   st('12'), [st('1'), st('13'), st('123')], 'B',
   r'兩板之間（遠離板邊）是均勻電場，電場線平行等距 (1)；板邊有「邊緣效應」，電場線向外彎曲 (2)。均勻電場各處強度相同，電場線疏密不會隨與正極板的距離而改變，(3) 錯。',
   r'Between the plates (away from the edges) the field is uniform, so the lines are parallel and evenly spaced (1). At the edges there is an edge effect and the lines bulge outwards (2). A uniform field has the same strength everywhere, so the line spacing does not depend on the distance from the positive plate; (3) is wrong.')

# L-MC17 中：哪一對電荷產生此圖樣（+Q 與 -2Q）
fZ = PIC + field_fig([(-1.1, 0, 1), (1.1, 0, -2)], k=4, vis=(-3, 3.2, -2.8, 2.8), drop_out=True) + blank_charge(-1.1, 0, 'X') + blank_charge(1.1, 0, 'Y') + END
mc(T, 2,
   r'下圖顯示兩個點電荷 X 和 Y 周圍的電場線（圖中沒有標示電荷）。X 和 Y 的電荷可能是',
   r'The figure shows the electric field lines around two point charges X and Y (the charges are not marked). The charges on X and Y could be',
   ('X：$+Q$；Y：$-2Q$', 'X: $+Q$; Y: $-2Q$'),
   [('X：$+2Q$；Y：$-Q$', 'X: $+2Q$; Y: $-Q$'),
    ('X：$-Q$；Y：$+2Q$', 'X: $-Q$; Y: $+2Q$'),
    ('X：$+Q$；Y：$+2Q$', 'X: $+Q$; Y: $+2Q$')], 'C',
   r'箭咀由 X 出發，終止於 Y，所以 X 正、Y 負。終止於 Y 的電場線比由 X 出發的多，部分線由遠處而來終止於 Y，所以 Y 的電荷量較大。A 的電荷量大小倒轉；B 的正負倒轉；D 的兩個電荷同號，電場線不會由一個連到另一個。',
   r'The arrows leave X and end on Y, so X is positive and Y is negative. More lines end on Y than leave X, with some coming in from far away, so Y has the larger magnitude. A swaps the magnitudes; B swaps the signs; D has like charges, whose lines would not join one to the other.',
   fig=fZ)

# L-MC18 中：哪些組合在兩電荷之間有中性點
mc(T, 2,
   r'下列哪些點電荷組合在兩電荷之間（連線上）有中性點？\\(1) $+Q$ 和 $+3Q$\\(2) $+Q$ 和 $-3Q$\\(3) $-2Q$ 和 $-5Q$',
   r'For which of the following pairs of point charges is there a neutral point between the two charges (on the line joining them)?\\(1) $+Q$ and $+3Q$\\(2) $+Q$ and $-3Q$\\(3) $-2Q$ and $-5Q$',
   st('13'), [st('1'), st('2'), st('123')], 'A',
   r'同號電荷在兩者之間的電場方向相反，可在某點抵消，所以 (1)、(3) 有中性點（較接近電荷量較小者）。異號電荷 (2) 在兩者之間的電場同向，不能抵消；其中性點在 $+Q$ 的外側。',
   r'For like charges the two fields between them point in opposite directions and can cancel, so (1) and (3) have a neutral point between them (nearer the smaller charge). For unlike charges (2) the fields between them point the same way and cannot cancel; the neutral point lies outside $+Q$.')

# L-MC19 中：由中性點位置求電荷比
r = 2 / 3      # x/(d-x)，中性點在 2/5 處
ratio = (3 / 2) ** 2
mc(T, 2,
   r'兩個帶正電的點電荷 X 和 Y 相距 $d$。它們的中性點在兩者之間，與 X 相距 $\dfrac{2}{5}d$。Y 的電荷量是 X 的多少倍？',
   r'Two positive point charges X and Y are a distance $d$ apart. Their neutral point lies between them at $\dfrac{2}{5}d$ from X. How many times the charge of X is the charge of Y?',
   sf(ratio, 3), [sf(1.5, 2), sf(1 / ratio, 3), sf(2.5, 2)], 'D',
   r'中性點與 X 相距 $\dfrac{2}{5}d$，與 Y 相距 $\dfrac{3}{5}d$。$\dfrac{Q_X}{(2/5)^2}=\dfrac{Q_Y}{(3/5)^2}$，$\dfrac{Q_Y}{Q_X}=\left(\dfrac{3}{2}\right)^2=%s$。A：沒有平方；B：比例倒轉；C：用了 $\dfrac{5}{2}$。' % sf(ratio, 3),
   r'The neutral point is $\dfrac{2}{5}d$ from X and $\dfrac{3}{5}d$ from Y. $\dfrac{Q_X}{(2/5)^2}=\dfrac{Q_Y}{(3/5)^2}$, so $\dfrac{Q_Y}{Q_X}=\left(\dfrac{3}{2}\right)^2=%s$. A: not squared; B: ratio inverted; C: used $\dfrac{5}{2}$.' % sf(ratio, 3))
assert sf(ratio, 3) == '2.25'

# L-MC20 中：一端較尖的導體（圖選項）
order = ['blunt', 'slant', 'sharp', 'even']   # 答案 C
mcfig(T, 2,
      r'一塊一端較尖、一端較鈍的金屬導體帶正電，放在遠離其他物體的地方。下列哪一個圖最能表示導體表面附近的電場線？',
      r'A metal conductor with one pointed end and one blunt end is positively charged and placed far away from other objects. Which diagram best shows the field lines near the surface of the conductor?',
      'C',
      r'電場線由正電荷向外出發，並與導體表面垂直；導體越尖的部分電荷越集中，電場線越密。A 把較密的線畫在鈍端；B 的電場線不垂直於表面；D 的電場線等距，沒有顯示尖端的電場較強。',
      r'Field lines leave the positive conductor at right angles to its surface. Charge concentrates at the sharper part, so the lines are closest there. A puts the dense lines at the blunt end; B has lines not perpendicular to the surface; D has evenly spaced lines and does not show the stronger field at the pointed end.',
      fig=panels([r'\begin{scope}[scale=0.82]' + pear_lines(m, n=12, L=0.6) + r'\end{scope}' for m in order], w=3.9, h=2.7))

# L-MC21 中：+Q（左）與 -Q（右）中垂線上的電場方向
fW = PIC + pc(-1.6, 0, '+', '$+Q$', 'below') + pc(1.6, 0, '-', '$-Q$', 'below')
fW += r'\draw[gray,dashed] (0,-0.6) -- (0,2.6);' + dot(0, 1.5)
fW += r'\node[below left,inner sep=3pt] at (0,1.5) {P};'
fW += r'\draw[very thick,%s] (0,1.5) -- ++(0.8,0) node[right,inner sep=1pt] {A};' % AR
fW += r'\draw[very thick,%s] (0,1.5) -- ++(0,0.8) node[above,inner sep=1pt] {B};' % AR
fW += r'\draw[very thick,%s] (0,1.5) -- ++(-0.8,0) node[left,inner sep=1pt] {C};' % AR
fW += r'\draw[very thick,%s] (0,1.5) -- ++(0.57,-0.57) node[below right,inner sep=1pt] {D};' % AR
fW += r'\draw[thin] (-1.6,0) -- (1.6,0);' + END
mc(T, 2,
   r'點電荷 $+Q$ 和 $-Q$ 固定在同一水平線上。P 點在兩者的中垂線上，如圖所示（虛線為中垂線）。哪一個箭咀最能表示 P 點的電場方向？',
   r'Point charges $+Q$ and $-Q$ are fixed on the same horizontal line. P is on their perpendicular bisector (dashed line), as shown. Which arrow best shows the direction of the electric field at P?',
   'A', ['B', 'C', 'D'], 'A',
   r'$+Q$ 在 P 的電場沿 $+Q$→P 方向（指向右上），$-Q$ 在 P 的電場沿 P→$-Q$ 方向（指向右下）。兩者大小相等，垂直分量抵消，水平分量相加，合電場水平向右（與兩電荷連線平行，由 $+Q$ 一方指向 $-Q$ 一方）。',
   r'The field of $+Q$ at P points away from $+Q$ (up and to the right); the field of $-Q$ at P points towards $-Q$ (down and to the right). They have equal magnitudes, so the vertical components cancel and the horizontal components add: the resultant is horizontal to the right (parallel to the line from $+Q$ towards $-Q$).',
   fig=fW)

# L-MC22 中：-Q 在 x=0，+4Q 在 x=0.30 m
x, which = neutral_opp(-1, 4, 0.30)
assert which == 1 and abs(x - 0.30) < 1e-9
mc(T, 2,
   r'點電荷 $-Q$ 固定在 $x=0$，點電荷 $+4Q$ 固定在 $x=0.30$ m。中性點在哪裏？',
   r'A point charge $-Q$ is fixed at $x=0$ and a point charge $+4Q$ is fixed at $x=0.30$ m. Where is the neutral point?',
   '$x=-0.30$ m', ['$x=0.10$ m', '$x=-0.10$ m', '$x=0.60$ m'], 'B',
   r'異號電荷的中性點在電荷量較小的 $-Q$ 外側（$x<0$）。設與 $-Q$ 相距 $d$：$\dfrac{Q}{d^2}=\dfrac{4Q}{(d+0.30)^2}$，$2d=d+0.30$，$d=0.30$ m，即 $x=-0.30$ m。A 是同號電荷時的答案；C：誤用 $d=\dfrac{0.30}{3}$；D：放在 $+4Q$ 外側。',
   r'For unlike charges the neutral point is outside the smaller charge $-Q$ ($x<0$). Let it be $d$ from $-Q$: $\dfrac{Q}{d^2}=\dfrac{4Q}{(d+0.30)^2}$, so $2d=d+0.30$ and $d=0.30$ m, i.e. $x=-0.30$ m. A is the answer for like charges; C wrongly uses $d=\dfrac{0.30}{3}$; D places it outside $+4Q$.')

# L-MC23 中：一個電荷改變後中性點的位置
AB = 0.12
x = neutral_same(1, 4, AB)
mc(T, 2,
   r'兩個 $+Q$ 點電荷分別固定在 A 和 B，AB $=12$ cm，中性點在 AB 的中點。現把 B 處的電荷換成 $+4Q$，A 處的電荷不變。新的中性點與 A 相距多遠？',
   r'Two $+Q$ point charges are fixed at A and B, with AB $=12$ cm; the neutral point is at the mid-point of AB. The charge at B is now replaced by $+4Q$ while the charge at A is unchanged. How far is the new neutral point from A?',
   sf(x * 100, 2) + ' cm', [sf(AB / 2 * 100, 2) + ' cm', sf(AB / 5 * 100, 2) + ' cm', sf((AB - x) * 100, 2) + ' cm'], 'D',
   r'$\dfrac{Q}{x^2}=\dfrac{4Q}{(12-x)^2}$，$12-x=2x$，$x=4.0$ cm。中性點移向電荷量較小的 A。A：以為不變；B：沒有開方，按 $1:4$ 分配；C：這是與 B 的距離。',
   r'$\dfrac{Q}{x^2}=\dfrac{4Q}{(12-x)^2}$, so $12-x=2x$ and $x=4.0$ cm. The neutral point moves towards the smaller charge at A. A: assumed no change; B: forgot the square root and used the ratio $1:4$; C: this is the distance from B.')
assert sf(x * 100, 2) == '4.0'

# L-MC24 中：小麥粉實驗（兩個電極都接正極）
mc(T, 2,
   r'在一個實驗中，把粗粒小麥粉灑在一碟蓖麻油上。碟中有兩個細小的點電極 P 和 Q，兩者都連接到 E.H.T. 電源的正極；碟邊有一個環形電極連接到負極。以下哪些陳述是正確的？\\(1) 小麥粉粒沿電場線排列，顯示出電場的圖樣。\\(2) P 和 Q 之間有一處小麥粉粒沒有明顯排列，該處是中性點。\\(3) 由 P 出發的電場線有些會終止於 Q。',
   r'In an experiment, semolina grains are sprinkled on a dish of castor oil. Two small point electrodes P and Q in the dish are both connected to the positive terminal of an E.H.T. supply, and a ring electrode round the edge of the dish is connected to the negative terminal. Which of the following statements is/are correct?\\(1) The grains line up along the field lines, showing the field pattern.\\(2) Between P and Q there is a place where the grains show no clear alignment; this is a neutral point.\\(3) Some field lines leaving P end on Q.',
   st('12'), [st('2'), st('23'), st('123')], 'C',
   r'小麥粉粒在電場中沿電場線排列 (1)。P 和 Q 同號，兩者之間有中性點，該處電場為零，粉粒不會排列 (2)。電場線由正電荷出發，終止於負電荷（環形電極），不會由正電荷 P 終止於另一個正電荷 Q，(3) 錯。',
   r'The grains line up along the field lines (1). P and Q have like charges, so there is a neutral point between them where the field is zero and the grains do not line up (2). Field lines go from positive charges to negative charges (the ring), so a line from positive P cannot end on positive Q; (3) is wrong.')

# L-MC25 中：比較 +Q、-Q 電場中三點的電場強度
chg = [(-1.2, 0, 1), (1.2, 0, -1)]
ptsABC = {'A': (0, 0), 'B': (0, 1.5), 'C': (-2.6, 1.3)}
Es = {k: Emag(chg, *v) for k, v in ptsABC.items()}
assert Es['A'] > Es['B'] > Es['C']
fV = PIC + field_fig(chg, k=12, vis=(-3.2, 3.2, -2.0, 2.0), off=0.5) + pc(-1.2, 0, '+') + pc(1.2, 0, '-')
for k, (xx, yy) in ptsABC.items():
    fV += r'\filldraw[fill=white,draw=black] (%.2f,%.2f) circle (2pt);' % (xx, yy)
    fV += r'\node[above right,inner sep=1.5pt,fill=white] at (%.2f,%.2f) {%s};' % (xx + 0.05, yy + 0.05, {'A': 'X', 'B': 'Y', 'C': 'Z'}[k])
fV += END
mc(T, 2,
   r'下圖顯示點電荷 $+Q$ 和 $-Q$ 周圍的電場線。X、Y 和 Z 是三點。下列哪一項正確比較三點的電場強度 $E_X$、$E_Y$ 和 $E_Z$？',
   r'The figure shows the electric field lines around point charges $+Q$ and $-Q$. X, Y and Z are three points. Which of the following correctly compares the field strengths $E_X$, $E_Y$ and $E_Z$ at the three points?',
   '$E_X>E_Y>E_Z$', ['$E_Z>E_Y>E_X$', '$E_Y>E_X>E_Z$', '$E_X=E_Y>E_Z$'], 'A',
   r'電場線越密，電場越強。X 在兩電荷之間，電場線最密；Y 在中垂線上較遠處，較疏；Z 在 $+Q$ 外側遠處，最疏。所以 $E_X>E_Y>E_Z$。',
   r'The closer the field lines, the stronger the field. X lies between the charges where the lines are closest; Y is farther out on the bisector where they are more spread out; Z is far outside $+Q$ where they are farthest apart. So $E_X>E_Y>E_Z$.',
   fig=fV)

# L-MC26 中：兩個 +Q 電場中電場最弱的點
chg2 = [(-1.3, 0, 1), (1.3, 0, 1)]
pts2 = {'P': (-0.65, 0.0), 'Q': (0.0, 0.0), 'R': (0.0, 1.3), 'S': (2.3, 0.0)}
E2 = {k: Emag(chg2, *v) for k, v in pts2.items()}
assert min(E2, key=E2.get) == 'Q' and E2['Q'] < 1e-9
fU = PIC + field_fig(chg2, k=8, vis=(-3.2, 3.2, -2.0, 2.0)) + pc(-1.3, 0, '+') + pc(1.3, 0, '+')
for k, (xx, yy) in pts2.items():
    fU += r'\filldraw[fill=white,draw=black] (%.2f,%.2f) circle (2pt);' % (xx, yy)
    fU += r'\node[above,inner sep=2pt,fill=white] at (%.2f,%.2f) {%s};' % (xx, yy + 0.06, k)
fU += END
mc(T, 2,
   r'下圖顯示兩個相同的正點電荷周圍的電場線。在 P、Q、R 和 S 四點中，哪一點的電場最弱？',
   r'The figure shows the electric field lines around two identical positive point charges. Of the four points P, Q, R and S, at which point is the electric field weakest?',
   'Q', ['P', 'R', 'S'], 'B',
   r'Q 是兩電荷連線的中點，兩個電場大小相等、方向相反，合電場為零（中性點），附近沒有電場線通過。P 較接近左方電荷，電場很強；R 和 S 的電場不為零。',
   r'Q is the mid-point between the charges: the two fields are equal and opposite, so the resultant is zero (the neutral point) and no lines pass near it. P is close to the left charge, so the field there is strong; the fields at R and S are not zero.',
   fig=fU)

# L-MC27 難：由中性點位置求另一電荷
qX, d, xn = 3.0, 0.25, 0.10
qY = qX * ((d - xn) / xn) ** 2
mc(T, 3,
   r'點電荷 X（$+3.0$ nC）固定在 $x=0$，另一點電荷 Y 固定在 $x=0.25$ m。兩者的中性點在 $x=0.10$ m。Y 的電荷是多少？',
   r'A point charge X ($+3.0$ nC) is fixed at $x=0$ and another point charge Y is fixed at $x=0.25$ m. Their neutral point is at $x=0.10$ m. What is the charge on Y?',
   '$+%s$ nC' % sf(qY, 3), ['$+%s$ nC' % sf(qX * (d - xn) / xn, 3), '$-%s$ nC' % sf(qY, 3), '$+%s$ nC' % sf(qX * (xn / (d - xn)) ** 2, 3)], 'C',
   r'中性點在兩者之間，所以 Y 與 X 同號（帶正電）。$\dfrac{3.0}{0.10^2}=\dfrac{Q_Y}{0.15^2}$，$Q_Y=3.0\times\left(\dfrac{0.15}{0.10}\right)^2=%s$ nC。A：沒有平方；B：符號錯，異號電荷的中性點不會在兩者之間；D：比例倒轉。' % sf(qY, 3),
   r'The neutral point lies between the charges, so Y has the same sign as X (positive). $\dfrac{3.0}{0.10^2}=\dfrac{Q_Y}{0.15^2}$, so $Q_Y=3.0\times\left(\dfrac{0.15}{0.10}\right)^2=%s$ nC. A: not squared; B: wrong sign, since unlike charges cannot have a neutral point between them; D: ratio inverted.' % sf(qY, 3))
assert sf(qY, 3) == '6.75'

# L-MC28 難：等邊三角形三個電荷
mc(T, 3,
   r'三個相同的正點電荷固定在一個等邊三角形的三個頂點。O 是三角形的中心，M 是其中一邊的中點。以下哪些陳述是正確的？\\(1) O 是中性點。\\(2) M 是中性點。\\(3) 若其中一個電荷換成相同電荷量的負電荷，O 不再是中性點。',
   r'Three identical positive point charges are fixed at the corners of an equilateral triangle. O is the centre of the triangle and M is the mid-point of one side. Which of the following statements is/are correct?\\(1) O is a neutral point.\\(2) M is a neutral point.\\(3) If one of the charges is replaced by a negative charge of the same magnitude, O is no longer a neutral point.',
   st('13'), [st('1'), st('12'), st('23')], 'B',
   r'(1) O 與三個電荷等距，三個大小相等的電場互成 $120^\circ$，合電場為零。(2) 在 M，該邊兩端的電荷的電場抵消，但第三個電荷的電場不為零，所以 M 不是中性點。(3) 改為負電荷後，該電荷在 O 的電場反向，與另外兩個的合電場同向，合電場不為零。',
   r'(1) O is equidistant from the three charges; the three equal fields are at $120^\circ$ to one another and cancel. (2) At M the fields of the two charges at the ends of that side cancel, but the field of the third charge remains, so M is not a neutral point. (3) If one charge becomes negative, its field at O reverses and points the same way as the resultant of the other two, so the resultant is not zero.')

# L-MC29 難：+Q 與 -4Q 延長線上某點的電場方向
mc(T, 3,
   r'點電荷 $+Q$ 固定在 $x=0$，點電荷 $-4Q$ 固定在 $x=d$。在 $x=-0.5d$ 的點，電場方向是怎樣的？',
   r'A point charge $+Q$ is fixed at $x=0$ and a point charge $-4Q$ is fixed at $x=d$. What is the direction of the electric field at the point $x=-0.5d$?',
   ('沿 $-x$ 方向（指離兩電荷）', 'along $-x$ (away from the charges)'),
   [('沿 $+x$ 方向（指向兩電荷）', 'along $+x$ (towards the charges)'),
    ('電場為零', 'the field is zero'),
    ('與 $x$ 軸垂直', 'perpendicular to the $x$-axis')], 'D',
   r'中性點在 $+Q$ 外側：$\dfrac{Q}{s^2}=\dfrac{4Q}{(s+d)^2}$，$s=d$，即 $x=-d$。$x=-0.5d$ 在中性點與 $+Q$ 之間，較接近 $+Q$，由 $+Q$ 的電場主導：$E_{+Q}\propto\dfrac{1}{0.25d^2}=\dfrac{4}{d^2}$（向 $-x$），$E_{-4Q}\propto\dfrac{4}{2.25d^2}=\dfrac{1.78}{d^2}$（向 $+x$），合電場沿 $-x$。B：誤以為中性點在此；A：以為較大的 $-4Q$ 主導。',
   r'The neutral point is outside $+Q$: $\dfrac{Q}{s^2}=\dfrac{4Q}{(s+d)^2}$ gives $s=d$, i.e. $x=-d$. The point $x=-0.5d$ lies between the neutral point and $+Q$, so the field of $+Q$ dominates: $E_{+Q}\propto\dfrac{1}{0.25d^2}=\dfrac{4}{d^2}$ (along $-x$), $E_{-4Q}\propto\dfrac{4}{2.25d^2}=\dfrac{1.78}{d^2}$ (along $+x$); the resultant is along $-x$. B wrongly takes this as the neutral point; A assumes the larger charge $-4Q$ dominates.')
e1 = 1 / 0.25; e2 = 4 / 2.25
assert e1 > e2

# L-MC30 難：+Q 與 -Q 之間的 E–x 線圖（圖選項）
def _U(x):
    return 1 / x ** 2 + 1 / (1 - x) ** 2
_U0, _U1 = _U(0.5), _U(0.2)
def g_u(x):       # +Q 在左、-Q 在右：E = 1/x² + 1/(1-x)²（恆正，U 形）
    return 0.12 + 0.85 * (_U(x) - _U0) / (_U1 - _U0)
def g_cap(x):
    return 0.97 - 0.85 * (_U(x) - _U0) / (_U1 - _U0)
def g_cross(x):   # 兩個同號電荷的情況
    return 0.9 * (1 / x ** 2 - 1 / (1 - x) ** 2) / (1 / 0.2 ** 2 - 1 / 0.8 ** 2)
def g_const(x):
    return 0.55
def gpanel(fn, x0=0.2, x1=0.8):
    ox, oy, W = -1.15, -0.1, 2.3
    t = r'\draw[->] (%.2f,%.2f) -- (%.2f,%.2f) node[right,inner sep=1pt] {$x$};' % (ox, oy, ox + W + 0.4, oy)
    t += r'\draw[->] (%.2f,-1.15) -- (%.2f,1.2) node[right,inner sep=1pt] {$E$};' % (ox, ox)
    t += r'\node[left,inner sep=1pt,font=\footnotesize] at (%.2f,%.2f) {0};' % (ox, oy)
    pts = [(ox + W * (x0 + (x1 - x0) * k / 40), oy + fn(x0 + (x1 - x0) * k / 40)) for k in range(41)]
    for p_ in pts:
        assert -1.1 <= p_[1] <= 1.15, p_
    t += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % p_ for p_ in pts)
    t += r'\fill (%.2f,%.2f) circle (1.5pt) (%.2f,%.2f) circle (1.5pt);' % (ox, oy, ox + W, oy)
    t += r'\node[below right,inner sep=1pt,font=\footnotesize] at (%.2f,%.2f) {$+Q$};' % (ox, oy)
    t += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.2f,%.2f) {$-Q$};' % (ox + W, oy)
    return t
fT = panels([gpanel(g_cap), gpanel(g_const), gpanel(g_cross), gpanel(g_u)], w=3.6, h=3.0)
mcfig(T, 3,
      r'點電荷 $+Q$ 和 $-Q$ 分別固定在 $x$ 軸上的兩點。下列哪一個線圖最能表示兩電荷之間電場強度 $E$ 隨位置 $x$ 的變化？（向右為正，$+Q$ 在左方）',
      r'Point charges $+Q$ and $-Q$ are fixed at two points on the $x$-axis. Which graph best shows the variation of the electric field strength $E$ with position $x$ between the two charges? (Take rightwards as positive; $+Q$ is on the left.)',
      'D',
      r'在兩者之間，兩個電場都指向 $-Q$（向右），$E$ 恆為正，而且不會為零；越接近任一電荷，電場越強，中點最弱但不為零，所以是 U 形曲線 D。A 在中點最大，相反；B 表示均勻電場；C 在中點為零，是兩個同號電荷的情況。',
      r'Between the charges both fields point towards $-Q$ (to the right), so $E$ is always positive and never zero. The field is strongest near either charge and weakest (but not zero) at the mid-point, giving the U-shaped curve D. A has a maximum at the mid-point, the opposite; B represents a uniform field; C passes through zero at the mid-point, which happens for two like charges.',
      fig=fT)

# L-MC31 難：中性點附近的受力
mc(T, 3,
   r'兩個相同的正點電荷固定在 A 和 B，N 是 AB 的中點。一個細小的正電荷 $q$ 放在 N。以下哪些陳述是正確的？\\(1) $q$ 在 N 所受的合力為零。\\(2) 若把 $q$ 沿 AB 稍為移向 A，它所受的合力指向 N。\\(3) 若把 $q$ 沿 AB 的中垂線稍為移離 N，它所受的合力指向 N。',
   r'Two identical positive point charges are fixed at A and B; N is the mid-point of AB. A small positive charge $q$ is placed at N. Which of the following statements is/are correct?\\(1) The resultant force on $q$ at N is zero.\\(2) If $q$ is moved slightly from N towards A along AB, the resultant force on it points towards N.\\(3) If $q$ is moved slightly away from N along the perpendicular bisector of AB, the resultant force on it points towards N.',
   st('12'), [st('1'), st('13'), st('123')], 'B',
   r'(1) N 是中性點，電場為零，所以合力為零。(2) 移近 A 後，A 的電場較強，合電場指離 A，即指向 N，正電荷受力指向 N。(3) 在中垂線上，兩個電場的水平分量抵消，垂直分量都指離 AB，所以合力指離 N，不是指向 N。',
   r'(1) N is the neutral point, so the field and the force there are zero. (2) Nearer A, the field of A is stronger, so the resultant field points away from A, i.e. towards N, and the force on the positive charge points towards N. (3) On the bisector the components along AB cancel and the components perpendicular to AB both point away from AB, so the force points away from N, not towards it.')

# L-MC32 難：由電場線數目求中性點
d = 0.30
x = neutral_same(1, 4, d)      # 與 Y（4 條線，電荷較小）距離
mc(T, 3,
   r'一名學生正確地繪畫了兩個帶正電的點電荷 X 和 Y 周圍的電場線：由 X 出發的有 16 條，由 Y 出發的有 4 條。X 和 Y 相距 0.30 m。中性點在哪裏？',
   r'A student correctly draws the electric field lines around two positive point charges X and Y: 16 lines leave X and 4 lines leave Y. X and Y are 0.30 m apart. Where is the neutral point?',
   ('在 X 和 Y 之間，與 Y 相距 0.10 m', 'between X and Y, 0.10 m from Y'),
   [('在 X 和 Y 之間，與 Y 相距 0.060 m', 'between X and Y, 0.060 m from Y'),
    ('在 X 和 Y 之間，與 X 相距 0.10 m', 'between X and Y, 0.10 m from X'),
    ('在 X 和 Y 的中點', 'at the mid-point of X and Y')], 'A',
   r'電場線數目與電荷量成正比，$Q_X=4Q_Y$。中性點在兩者之間、較近 Y：$\dfrac{Q_Y}{x^2}=\dfrac{4Q_Y}{(0.30-x)^2}$，$0.30-x=2x$，$x=%s$ m（與 Y 的距離）。B：沒有開方；C：放錯在較大電荷一方；D：忽略了電荷量不同。' % sf(x, 2),
   r'The number of lines is proportional to the charge, so $Q_X=4Q_Y$. The neutral point lies between them, nearer Y: $\dfrac{Q_Y}{x^2}=\dfrac{4Q_Y}{(0.30-x)^2}$, $0.30-x=2x$, $x=%s$ m (from Y). B: no square root; C: placed on the side of the larger charge; D: ignores the different charges.' % sf(x, 2))
assert sf(x, 2) == '0.10'

# L-MC33 難：x = 2d 處電場為零，求 q
mc(T, 3,
   r'點電荷 $+Q$ 固定在 $x=0$，另一點電荷 $q$ 固定在 $x=d$。在 $x=2d$ 的點，合電場為零。$q$ 是多少？',
   r'A point charge $+Q$ is fixed at $x=0$ and another point charge $q$ is fixed at $x=d$. The resultant electric field at $x=2d$ is zero. What is $q$?',
   r'$-\dfrac{Q}{4}$', [r'$+\dfrac{Q}{4}$', r'$-\dfrac{Q}{2}$', '$-4Q$'], 'C',
   r'$x=2d$ 在兩電荷外側，$q$ 必須與 $Q$ 異號。$\dfrac{Q}{(2d)^2}=\dfrac{|q|}{d^2}$，$|q|=\dfrac{Q}{4}$，所以 $q=-\dfrac{Q}{4}$。A：同號電荷的電場在外側同向，不能抵消；B：距離沒有平方；D：比例倒轉。',
   r'$x=2d$ is outside both charges, so $q$ must be opposite in sign to $Q$. $\dfrac{Q}{(2d)^2}=\dfrac{|q|}{d^2}$ gives $|q|=\dfrac{Q}{4}$, so $q=-\dfrac{Q}{4}$. A: fields of like charges point the same way outside them and cannot cancel; B: distance not squared; D: ratio inverted.')


# =====================================================================
#  lines：SQ
# =====================================================================
def sketch_ms(zh, en):
    return zh, en

# L-SQ1 易：孤立負點電荷
sq(T, 1,
   r'一個細小的帶負電金屬球放在遠離其他物體的地方，可視為一個孤立的負點電荷 $-Q$，如圖所示。',
   r'A small negatively charged metal sphere is placed far away from other objects. It can be treated as an isolated negative point charge $-Q$, as shown.',
   [P(2, 0, r'在圖中繪畫最少六條電場線，以顯示 $-Q$ 周圍的電場。', r'On the figure, draw at least six field lines to show the electric field around $-Q$.',
      r'電場線沿徑向、均勻分佈 \quad 1\\箭咀指向 $-Q$ \quad 1', r'Lines radial and evenly spaced \quad 1\\Arrows pointing towards $-Q$ \quad 1', '1+1'),
    P(2, 2, r'離 $-Q$ 越遠，電場強度怎樣改變？你所畫的電場線怎樣顯示這一點？', r'How does the field strength change with distance from $-Q$? How do your field lines show this?',
      r'離電荷越遠，電場越弱 \quad 1\\電場線越遠越疏（線與線之間的距離增大） \quad 1', r'The field becomes weaker farther from the charge \quad 1\\The lines spread farther apart with distance \quad 1', '1+1'),
    P(1, 1, r'一個細小的正電荷放在 $-Q$ 附近。它所受電力的方向是怎樣的？', r'A small positive charge is placed near $-Q$. What is the direction of the electric force on it?',
      r'沿徑向指向 $-Q$（沿電場線方向） \quad 1', r'Radially towards $-Q$ (along the field lines) \quad 1', '1')],
   fig=PIC + r'\draw[gray!50] (-2,-1.6) rectangle (2,1.6);' + pc(0, 0, '-', '$-Q$', 'below') + END)

# L-SQ2 易：垂直平行板
fP = PIC + vplates(-1.5, 1.5, -1.4, 1.4) + dot(0.2, 0.3, 'P', 'above') + dot(-0.6, -0.7, 'R', 'above') + END
sq(T, 1,
   r'兩塊垂直的平行金屬板連接到 E.H.T. 電源，左板帶正電，右板帶負電。P 和 R 是兩板之間的兩點，兩點都遠離板邊，如圖所示。',
   r'Two vertical parallel metal plates are connected to an E.H.T. supply; the left plate is positive and the right plate is negative. P and R are two points between the plates, both far from the edges, as shown.',
   [P(2, 0, r'在圖中繪畫兩板之間的電場線，包括板邊附近的電場線。', r'On the figure, draw the field lines between the plates, including those near the edges.',
      r'兩板之間的線平行、等距，由左板指向右板 \quad 1\\板邊的線向外彎曲 \quad 1', r'Between the plates: parallel, evenly spaced lines from the left plate to the right plate \quad 1\\Lines curving outwards at the edges \quad 1', '1+1'),
    P(2, 2, r'比較 P 和 R 兩點的電場強度，並加以解釋。', r'Compare the field strengths at P and R. Explain your answer.',
      r'兩點的電場強度相同 \quad 1\\兩板之間（遠離板邊）的電場線平行而等距，是均勻電場 \quad 1', r'The field strengths are the same \quad 1\\Between the plates (away from the edges) the lines are parallel and evenly spaced: the field is uniform \quad 1', '1+1'),
    P(1, 1, r'一粒電子放在 P。它所受電力的方向是怎樣的？', r'An electron is placed at P. What is the direction of the electric force on it?',
      r'向左（指向正極板），與電場方向相反 \quad 1', r'To the left (towards the positive plate), opposite to the field \quad 1', '1')],
   fig=fP)

# L-SQ3 易：兩個相同的負電荷
fN = PIC + pc(-1.4, 0, '-', 'A', 'below') + pc(1.4, 0, '-', 'B', 'below') + dot(0, 1.2, 'R', 'above') + r'\draw[gray!50] (-2.8,-1.5) rectangle (2.8,1.9);' + END
sq(T, 1,
   r'兩個相同的負點電荷 A 和 B 固定在圖示位置。R 是兩者中垂線上的一點。',
   r'Two identical negative point charges A and B are fixed as shown. R is a point on their perpendicular bisector.',
   [P(2, 0, r'在圖中繪畫 A 和 B 周圍的電場線。', r'On the figure, draw the field lines around A and B.',
      r'電場線對稱，指向 A 和 B \quad 1\\兩電荷之間的電場線互相撇開，沒有線連接 A 和 B \quad 1', r'Symmetrical pattern with arrows pointing towards A and B \quad 1\\Lines between the charges bend away from each other; no line joins A and B \quad 1', '1+1'),
    P(1, 0, r'在圖中以 N 標示中性點的位置。', r'Mark the position of the neutral point with N on the figure.',
      r'N 在 AB 的中點 \quad 1', r'N at the mid-point of AB \quad 1', '1'),
    P(1, 1, r'一個細小的正電荷放在 R。它所受電力的方向是怎樣的？', r'A small positive charge is placed at R. What is the direction of the electric force on it?',
      r'沿中垂線向下（指向 AB 的中點） \quad 1', r'Downwards along the bisector (towards the mid-point of AB) \quad 1', '1')],
   fig=fN)

# L-SQ4 易：一端較尖的導體
fPe = PIC + egg_path() + dot(1.5, 0, None) + r'\node[right,inner sep=4pt] at (1.5,0) {A};' + r'\node[left,inner sep=4pt] at (-1.5,0) {B};' + r'\fill (-1.5,0) circle (1.5pt);'
fPe += END
sq(T, 1,
   r'一塊金屬導體一端較尖（A），一端較鈍（B）。導體帶正電，放在遠離其他物體的地方，如圖所示。',
   r'A metal conductor has a pointed end A and a blunt end B. The conductor is positively charged and placed far away from other objects, as shown.',
   [P(2, 0, r'在圖中繪畫導體表面附近的電場線。', r'On the figure, draw the field lines near the surface of the conductor.',
      r'電場線由表面向外，並與表面垂直 \quad 1\\A 附近的電場線較密 \quad 1', r'Lines point outwards and are perpendicular to the surface \quad 1\\Lines closer together near A \quad 1', '1+1'),
    P(2, 2, r'在 A 和 B 附近，哪一處的電場較強？試加以解釋。', r'Near which end, A or B, is the field stronger? Explain.',
      r'A 附近 \quad 1\\導體尖端的電荷較集中，電場線較密 \quad 1', r'Near A \quad 1\\Charge concentrates at the pointed end, so the lines are closer together there \quad 1', '1+1')],
   fig=fPe)

# L-SQ5 易：由電場線圖分析（+Q, -Q，沒有標示）
chg5 = [(-1.2, 0, 1), (1.2, 0, -1)]
f5 = PIC + field_fig(chg5, k=10, vis=(-3, 3, -1.9, 1.9)) + blank_charge(-1.2, 0, 'X') + blank_charge(1.2, 0, 'Y')
f5 += r'\filldraw[fill=white,draw=black] (0,0.95) circle (2pt); \node[above,inner sep=2pt,fill=white] at (0,1.0) {P};'
f5 += r'\filldraw[fill=white,draw=black] (-2.5,-1.2) circle (2pt); \node[below,inner sep=2pt,fill=white] at (-2.5,-1.25) {S};' + END
assert Emag(chg5, 0, 0.95) > Emag(chg5, -2.5, -1.2)
sq(T, 1,
   r'下圖顯示兩個點電荷 X 和 Y 周圍的電場線（圖中沒有標示電荷）。P 和 S 是兩點。',
   r'The figure shows the electric field lines around two point charges X and Y (the charges are not marked). P and S are two points.',
   [P(2, 2, r'X 和 Y 各帶甚麼電荷？兩者的電荷量有甚麼關係？', r'State the sign of the charge on X and on Y. How are their magnitudes related?',
      r'X 帶正電，Y 帶負電 \quad 1\\電荷量相等（圖樣左右對稱，由 X 出發的電場線數目與終止於 Y 的相同） \quad 1', r'X is positive and Y is negative \quad 1\\Equal magnitudes (the pattern is symmetrical; as many lines leave X as end on Y) \quad 1', '1+1'),
    P(1, 0, r'在圖中繪畫一個箭咀，表示一粒電子在 P 所受電力的方向。', r'On the figure, draw an arrow to show the direction of the electric force on an electron at P.',
      r'箭咀與 P 點電場線的切線平行，指向左方（與電場方向相反） \quad 1', r'Arrow along the tangent to the field line at P, pointing to the left (opposite to the field) \quad 1', '1'),
    P(2, 2, r'P 和 S 哪一點的電場較強？試加以解釋。', r'At which point, P or S, is the field stronger? Explain.',
      r'P \quad 1\\P 附近的電場線比 S 附近的密 \quad 1', r'P \quad 1\\The field lines are closer together near P than near S \quad 1', '1+1')],
   fig=f5)

# L-SQ6 易：小麥粉實驗（兩條平行電極）
f6 = PIC + r'\draw[thick] (0,0) circle (2.3);'
f6 += r'\filldraw[fill=gray!50,draw=black] (-1.25,-1.3) rectangle (-1.05,1.3);'
f6 += r'\filldraw[fill=gray!50,draw=black] (1.05,-1.3) rectangle (1.25,1.3);'
f6 += r'\node[left,inner sep=2pt] at (-1.25,1.15) {X}; \node[right,inner sep=2pt] at (1.25,1.15) {Y};'
f6 += r'\draw (-1.15,-1.3) -- (-1.15,-2.75) -- (-0.45,-2.75); \draw (1.15,-1.3) -- (1.15,-2.75) -- (0.45,-2.75);'
f6 += r'\draw[thick] (-0.45,-3.0) rectangle (0.45,-2.5); \node[font=\scriptsize] at (0,-2.75) {E.H.T.};'
f6 += r'\node[font=\footnotesize] at (-0.65,-2.45) {$+$}; \node[font=\footnotesize] at (0.65,-2.45) {$-$};' + END
sq(T, 1,
   r'在一個實驗中，把粗粒小麥粉灑在一碟蓖麻油上。兩條平行的直金屬電極 X 和 Y 放在碟中，分別連接到 E.H.T. 電源的正極和負極。下圖為俯視圖。',
   r'In an experiment, semolina grains are sprinkled on a dish of castor oil. Two parallel straight metal electrodes X and Y in the dish are connected to the positive and the negative terminals of an E.H.T. supply respectively. The figure shows the top view.',
   [P(2, 2, r'描述在 X 和 Y 之間的小麥粉粒排列成的圖樣。', r'Describe the pattern formed by the grains between X and Y.',
      r'粉粒排成垂直於電極的直線 \quad 1\\這些線互相平行而且等距（兩端附近向外彎曲） \quad 1', r'The grains form straight lines perpendicular to the electrodes \quad 1\\The lines are parallel and evenly spaced (curving outwards near the ends) \quad 1', '1+1'),
    P(1, 1, r'若把 E.H.T. 電源的兩極對調，粉粒的圖樣會怎樣改變？', r'If the terminals of the E.H.T. supply are reversed, how will the pattern change?',
      r'圖樣不變（只是電場方向倒轉，粉粒沒有方向之分） \quad 1', r'The pattern stays the same (only the field direction reverses; the grains show no direction) \quad 1', '1'),
    P(1, 1, r'為甚麼這實驗不能顯示電場的方向？', r'Why can this experiment not show the direction of the field?',
      r'粉粒只沿電場線排列，排列成的線沒有箭咀／不會顯示正負方向 \quad 1', r'The grains only line up along the field lines; the lines formed have no arrows to show the sense of the field \quad 1', '1')],
   fig=f6)

# L-SQ7 中：+3.0 nC 與 +12 nC
d = 0.45
x7 = neutral_same(3.0, 12.0, d)
assert sf(x7, 2) == '0.15'
f7 = line_charges([(0, '+', r'A\,($+3.0$ nC)', 'above'), (d, '+', r'B\,($+12$ nC)', 'above')], 9, dims=[(0, d, '0.45 m')])
sq(T, 2,
   r'點電荷 A（$+3.0$ nC）和 B（$+12$ nC）相距 0.45 m，如圖所示。',
   r'Point charges A ($+3.0$ nC) and B ($+12$ nC) are 0.45 m apart, as shown.',
   [P(1, 1, r'A 和 B 的中性點在 A 和 B 之間，還是在兩者的外側？試加以解釋。', r'Is the neutral point of A and B between them or outside them? Explain.',
      r'在 A 和 B 之間（較近 A）：兩者同號，在兩者之間的電場方向相反，可以抵消 \quad 1', r'Between A and B (nearer A): like charges give opposite fields between them, which can cancel \quad 1', '1'),
    P(2, 3, r'計算中性點與 A 的距離。', r'Calculate the distance of the neutral point from A.',
      r'$\dfrac{3.0}{x^2}=\dfrac{12}{(0.45-x)^2}$ \quad 1M\\$0.45-x=2x$，$x=%s$ m \quad 1A' % sf(x7, 2),
      r'$\dfrac{3.0}{x^2}=\dfrac{12}{(0.45-x)^2}$ \quad 1M\\$0.45-x=2x$, $x=%s$ m \quad 1A' % sf(x7, 2), '1M+1A'),
    P(2, 0, r'繪畫 A 和 B 周圍的電場線，並以 N 標示中性點。', r'Sketch the field lines around A and B, and mark the neutral point N.',
      r'電場線由 A 和 B 向外，B 出發的線約為 A 的 4 倍 \quad 1\\兩者之間的線互相撇開，N 較接近 A \quad 1', r'Lines point outwards from A and B, with about 4 times as many from B as from A \quad 1\\Lines between them bend away from each other; N nearer A \quad 1', '1+1')],
   fig=f7)

# L-SQ8 中：-2.0 μC 與 +8.0 μC
d = 0.50
x8, w8 = neutral_opp(-2.0, 8.0, d)
assert w8 == 1 and abs(x8 - 0.50) < 1e-9
f8 = line_charges([(0, '-', r'X\,($-2.0\,\mu$C)', 'above'), (d, '+', r'Y\,($+8.0\,\mu$C)', 'above')], 7, dims=[(0, d, '0.50 m')])
sq(T, 2,
   r'點電荷 X（$-2.0\,\mu$C）和 Y（$+8.0\,\mu$C）相距 0.50 m，如圖所示。',
   r'Point charges X ($-2.0\,\mu$C) and Y ($+8.0\,\mu$C) are 0.50 m apart, as shown.',
   [P(2, 2, r'解釋為何 X 和 Y 之間沒有中性點。', r'Explain why there is no neutral point between X and Y.',
      r'在 X 和 Y 之間，Y 的電場指離 Y（指向 X），X 的電場也指向 X \quad 1\\兩個電場同向，不能抵消 \quad 1',
      r'Between X and Y, the field of Y points away from Y (towards X) and the field of X also points towards X \quad 1\\The two fields are in the same direction and cannot cancel \quad 1', '1+1'),
    P(2, 3, r'中性點在 X 的外側。計算它與 X 的距離。', r'The neutral point is outside X. Calculate its distance from X.',
      r'$\dfrac{2.0}{s^2}=\dfrac{8.0}{(s+0.50)^2}$ \quad 1M\\$2s=s+0.50$，$s=%s$ m \quad 1A' % sf(x8, 2),
      r'$\dfrac{2.0}{s^2}=\dfrac{8.0}{(s+0.50)^2}$ \quad 1M\\$2s=s+0.50$, $s=%s$ m \quad 1A' % sf(x8, 2), '1M+1A'),
    P(1, 1, r'為甚麼中性點在 X 的外側，而不在 Y 的外側？', r'Why is the neutral point outside X rather than outside Y?',
      r'在 Y 外側的點較接近電荷量較大的 Y，Y 的電場必定較強，不能抵消；只有在電荷量較小的 X 外側才可能相等 \quad 1',
      r'Points outside Y are nearer the larger charge Y, whose field is then always stronger; the fields can only balance outside the smaller charge X \quad 1', '1')],
   fig=f8)

# L-SQ9 中：電場線數目
sq(T, 2,
   r'一名學生繪畫點電荷 $+6Q$ 和 $-2Q$ 周圍的電場線。她由 $+6Q$ 畫出 18 條電場線。',
   r'A student draws the electric field lines around point charges $+6Q$ and $-2Q$. She draws 18 lines leaving $+6Q$.',
   [P(1, 1, r'應有多少條電場線終止於 $-2Q$？', r'How many lines should end on $-2Q$?',
      r'$18\times\dfrac{2}{6}=6$ 條 \quad 1A', r'$18\times\dfrac{2}{6}=6$ \quad 1A', '1A'),
    P(1, 1, r'由 $+6Q$ 出發、但沒有終止於 $-2Q$ 的電場線會怎樣？', r'What happens to the lines that leave $+6Q$ but do not end on $-2Q$?',
      r'它們伸延到遠處（無限遠） \quad 1', r'They go off to far away (to infinity) \quad 1', '1'),
    P(2, 0, r'繪畫兩電荷周圍的電場線（$+6Q$ 在左，$-2Q$ 在右）。', r'Sketch the field lines around the two charges ($+6Q$ on the left, $-2Q$ on the right).',
      r'所有終止於 $-2Q$ 的線都由 $+6Q$ 而來，箭咀方向正確 \quad 1\\$+6Q$ 的其餘線向外伸延，$+6Q$ 附近的線比 $-2Q$ 附近的多 \quad 1',
      r'All lines ending on $-2Q$ come from $+6Q$, with correct arrows \quad 1\\The remaining lines from $+6Q$ spread outwards; more lines near $+6Q$ than near $-2Q$ \quad 1', '1+1'),
    P(1, 1, r'中性點在 $+6Q$ 的左方、兩電荷之間，還是 $-2Q$ 的右方？', r'Is the neutral point to the left of $+6Q$, between the charges, or to the right of $-2Q$?',
      r'$-2Q$ 的右方（電荷量較小者的外側） \quad 1', r'To the right of $-2Q$ (outside the smaller charge) \quad 1', '1')])

# L-SQ10 中：正電荷與接地金屬板
f10 = PIC + r'\filldraw[fill=gray!40,draw=black] (-2.6,-0.15) rectangle (2.6,0);'
f10 += r'\draw[thick] (0,-0.15) -- (0,-0.55);'
for i, w in enumerate((0.3, 0.2, 0.1)):
    f10 += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (-w, -0.55 - 0.08 * i, w, -0.55 - 0.08 * i)
f10 += pc(0, 1.4, '+', '$+Q$', 'above') + END
sq(T, 2,
   r'一個帶正電的細小金屬球（可視為點電荷 $+Q$）放在一塊接地的大金屬板上方，如圖所示。',
   r'A small positively charged metal sphere (treated as a point charge $+Q$) is placed above a large earthed metal plate, as shown.',
   [P(1, 1, r'金屬板的上表面因感應而帶甚麼電荷？', r'What charge is induced on the upper surface of the plate?',
      r'負電荷（電子由大地被吸到板面） \quad 1', r'Negative charge (electrons are attracted from earth to the surface) \quad 1', '1'),
    P(2, 0, r'在圖中繪畫金屬球與金屬板之間的電場線。', r'On the figure, sketch the field lines between the sphere and the plate.',
      r'電場線由 $+Q$ 出發，向下彎曲終止於金屬板，箭咀指向板 \quad 1\\電場線與板面垂直，正下方較密 \quad 1',
      r'Lines leave $+Q$ and curve down to end on the plate, arrows towards the plate \quad 1\\Lines meet the plate at right angles and are closest directly below the sphere \quad 1', '1+1'),
    P(1, 1, r'板面上哪一處的電場最強？', r'Where on the surface of the plate is the field strongest?',
      r'在金屬球的正下方 \quad 1', r'Directly below the sphere \quad 1', '1')],
   fig=f10)

# L-SQ11 中：正方形四角的電荷
def square_fig(signs):
    t = PIC + r'\draw[gray] (-1.2,-1.2) rectangle (1.2,1.2);'
    pos = [(-1.2, 1.2, 'A', 'above left'), (1.2, 1.2, 'B', 'above right'), (1.2, -1.2, 'C', 'below right'), (-1.2, -1.2, 'D', 'below left')]
    for (x_, y_, l_, p_), s_ in zip(pos, signs):
        t += pc(x_, y_, s_, l_, p_)
    t += dot(0, 0) + r'\node[right,inner sep=3pt] at (0,0) {O};'
    return t + END
sq(T, 2,
   r'四個電荷量相同的點電荷放在正方形 ABCD 的四角，O 是正方形的中心。四個電荷原本都帶正電。',
   r'Four point charges of equal magnitude are placed at the corners of a square ABCD. O is the centre of the square. At first all four charges are positive.',
   [P(2, 2, r'O 是否中性點？試加以解釋。', r'Is O a neutral point? Explain.',
      r'是 \quad 1\\A 和 C、B 和 D 在 O 的電場大小相等、方向相反，兩兩抵消 \quad 1', r'Yes \quad 1\\The fields at O due to A and C, and due to B and D, are equal and opposite and cancel in pairs \quad 1', '1+1'),
    P(2, 2, r'現把 C 處的電荷換成相同電荷量的負電荷，如圖所示。描述 O 點的電場方向。', r'The charge at C is now replaced by a negative charge of the same magnitude, as shown. Describe the direction of the field at O.',
      r'B 和 D 的電場仍然抵消 \quad 1\\A 和 C 的電場都由 A 指向 C，所以合電場沿 AC 指向 C \quad 1', r'The fields of B and D still cancel \quad 1\\The fields of A and C both point from A towards C, so the resultant is along AC towards C \quad 1', '1+1',
      fig=square_fig(['+', '+', '-', '+']))])

# L-SQ12 中：E–x 線圖（中性點位置）
def ex_graph():
    # x：0.02–0.28 m，1 單位 = 0.05 m（每格 0.5 單位 = 0.025 m）；E：每單位 = 1 任意單位
    W = 6.0
    t = PIC + r'\draw[gray!30,step=0.5] (0,-2.0) grid (6.0,2.0);'
    t += r'\draw[->,thick] (0,0) -- (6.4,0) node[right] {$x$ / m};'
    t += r'\draw[->,thick] (0,-2.2) -- (0,2.4) node[above] {$E$};'
    for i in range(0, 7):
        t += r'\draw (%.2f,0) -- ++(0,-0.08);' % i
        t += r'\node[below,inner sep=2pt,fill=white,font=\footnotesize] at (%.2f,-0.1) {%s};' % (i + (0.18 if i == 0 else 0), '%.2f' % (0.05 * i) if i else '0')
    pts = []
    for j in range(200):
        xm = 0.035 + (0.265 - 0.035) * j / 199
        E = 1 / xm ** 2 - 4 / (0.30 - xm) ** 2
        y = E / 300
        if -2 <= y <= 2:
            pts.append((xm / 0.05, y))
    t += r'\draw[very thick] %s;' % ' -- '.join('(%.3f,%.3f)' % p for p in pts)
    return t + END
assert abs(1 / 0.1 ** 2 - 4 / 0.2 ** 2) < 1e-9
sq(T, 2,
   r'兩個點電荷 $Q_A$ 和 $Q_B$ 分別固定在 $x=0$ 和 $x=0.30$ m。下圖顯示兩者之間的電場 $E$ 隨 $x$ 的變化（向 $+x$ 為正；$E$ 軸以任意單位表示，沒有標示數值）。',
   r'Two point charges $Q_A$ and $Q_B$ are fixed at $x=0$ and $x=0.30$ m respectively. The graph shows how the electric field $E$ between them varies with $x$ (positive along $+x$; $E$ is in arbitrary units, so no values are marked on the $E$-axis).',
   [P(1, 1, r'由線圖讀出中性點的位置。', r'From the graph, read the position of the neutral point.',
      r'$x=0.10$ m \quad 1A', r'$x=0.10$ m \quad 1A', '1A'),
    P(1, 1, r'接近 $x=0$ 時 $E$ 為正而且很大。$Q_A$ 帶正電還是負電？', r'Near $x=0$, $E$ is positive and very large. Is $Q_A$ positive or negative?',
      r'正電（電場指離 $Q_A$） \quad 1', r'Positive (the field points away from $Q_A$) \quad 1', '1'),
    P(2, 3, r'求 $\dfrac{Q_B}{Q_A}$。', r'Find $\dfrac{Q_B}{Q_A}$.',
      r'$\dfrac{Q_A}{0.10^2}=\dfrac{Q_B}{0.20^2}$ \quad 1M\\$\dfrac{Q_B}{Q_A}=4$ \quad 1A', r'$\dfrac{Q_A}{0.10^2}=\dfrac{Q_B}{0.20^2}$ \quad 1M\\$\dfrac{Q_B}{Q_A}=4$ \quad 1A', '1M+1A')],
   fig=ex_graph())

# L-SQ13 中：晴天大氣電場與高塔
f13z = PIC + r'\fill[gray!25] (-3,-0.4) rectangle (3,0); \draw[thick] (-3,0) -- (3,0);'
f13z += r'\filldraw[fill=gray!50,draw=black] (0.9,0) -- (1.05,2.0) -- (1.2,0) -- cycle;'
f13z += r'\node[below,inner sep=2pt] at (-1.8,-0.05) {%s};'
f13z += r'\node[right,inner sep=2pt] at (1.2,1.0) {%s};'
f13z += r'\node[above] at (-1.5,2.4) {%s};' + END
fz13 = f13z % ('地面（帶負電）', '金屬塔', '大氣（帶正電）')
fe13 = f13z % ('ground (negative)', 'metal tower', 'atmosphere (positive)')
sq(T, 2,
   r'在晴朗天氣下，平坦的地面帶負電，高空的大氣層帶正電。一座接地的尖頂金屬塔豎立在地面上，如圖所示。',
   r'In fine weather, the flat ground is negatively charged and the upper atmosphere is positively charged. An earthed metal tower with a pointed top stands on the ground, as shown.',
   [P(2, 0, r'在圖中繪畫地面及金屬塔附近的電場線。', r'On the figure, sketch the field lines near the ground and the tower.',
      r'遠離塔的地方：平行、等距、垂直向下的直線 \quad 1\\電場線彎向塔，與塔面垂直，塔頂附近最密 \quad 1',
      r'Away from the tower: parallel, evenly spaced, vertically downward lines \quad 1\\Lines bend towards the tower, meet its surface at right angles and are closest near its tip \quad 1', '1+1'),
    P(1, 1, r'在圖中哪一處的電場最強？', r'Where in the figure is the field strongest?',
      r'金屬塔的尖頂附近 \quad 1', r'Near the pointed top of the tower \quad 1', '1'),
    P(1, 1, r'空氣中一粒帶正電的塵粒在遠離塔的地方。它所受電力的方向是怎樣的？', r'A positively charged dust particle in the air is far from the tower. What is the direction of the electric force on it?',
      r'垂直向下（與電場同向） \quad 1', r'Vertically downwards (same direction as the field) \quad 1', '1')],
   **figs(fz13, fe13))

# L-SQ14 中：其中一個電荷加倍
d = 0.20
x14 = neutral_same(2, 1, d)   # 與加倍電荷的距離
f14 = line_charges([(0, '+', 'X', 'above'), (d, '+', 'Y', 'above')], 12, dims=[(0, d, '0.20 m')])
sq(T, 2,
   r'兩個相同的正點電荷 X 和 Y 相距 0.20 m，如圖所示。',
   r'Two identical positive point charges X and Y are 0.20 m apart, as shown.',
   [P(1, 1, r'寫出中性點的位置。', r'State the position of the neutral point.',
      r'XY 的中點，與 X 相距 0.10 m \quad 1', r'At the mid-point of XY, 0.10 m from X \quad 1', '1'),
    P(3, 4, r'現把 X 的電荷量加倍，Y 不變。計算新中性點與 X 的距離。', r'The charge on X is now doubled while Y is unchanged. Calculate the distance of the new neutral point from X.',
      r'$\dfrac{2Q}{x^2}=\dfrac{Q}{(0.20-x)^2}$ \quad 1M\\$\dfrac{x}{0.20-x}=\sqrt{2}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x14, 3),
      r'$\dfrac{2Q}{x^2}=\dfrac{Q}{(0.20-x)^2}$ \quad 1M\\$\dfrac{x}{0.20-x}=\sqrt{2}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x14, 3), '1M+1M+1A'),
    P(1, 1, r'中性點移向哪一個電荷？', r'Towards which charge does the neutral point move?',
      r'移向 Y（電荷量較小者） \quad 1', r'Towards Y (the smaller charge) \quad 1', '1')],
   fig=f14)
assert sf(x14, 3) == '0.117'

# L-SQ15 中：找出電場線圖的錯誤
f15 = PIC + pc(-1.3, 0, '+', '$+Q$', 'below') + pc(1.3, 0, '-', '$-Q$', 'below')
# 正確的中間線
f15 += seg_arrow(-1.1, 0, 1.1, 0)
# 錯誤 1：兩條線相交
f15 += r'\draw[thick] (-1.15,0.15) .. controls (-0.3,1.4) and (0.3,0.2) .. (1.15,0.15);'
f15 += r'\draw[thick] (-1.15,0.15) ++(0.1,0.1) .. controls (-0.5,0.2) and (0.4,1.5) .. (1.2,0.2);'
f15 += r'\draw[thick,%s] (-0.05,0.62) -- (0.05,0.62);' % AR
# 錯誤 2：箭咀指向 +Q
f15 += r'\draw[thick] (-1.5,0.05) -- (-2.6,0.05);' + r'\draw[thick,%s] (-2.3,0.05) -- (-2.0,0.05);' % AR
# 錯誤 3：電場線沒有接觸電荷
f15 += r'\draw[thick] (-0.9,-0.6) .. controls (-0.3,-1.2) and (0.3,-1.2) .. (0.9,-0.6);'
f15 += r'\draw[thick,%s] (-0.05,-1.05) -- (0.05,-1.05);' % AR
f15 += r'\node[font=\footnotesize] at (-2.1,0.35) {1}; \node[font=\footnotesize] at (0.25,1.15) {2}; \node[font=\footnotesize] at (0,-1.35) {3};' + END
sq(T, 2,
   r'一名學生繪畫點電荷 $+Q$ 和 $-Q$ 周圍的電場線，如圖所示。圖中編號 1、2 和 3 的部分各有錯誤。',
   r'A student draws the field lines around point charges $+Q$ and $-Q$, as shown. The parts numbered 1, 2 and 3 each contain a mistake.',
   [P(3, 3, r'指出 1、2 和 3 各有甚麼錯誤。', r'State the mistake in each of parts 1, 2 and 3.',
      r'1：箭咀指向正電荷，電場線應由正電荷出發 \quad 1\\2：兩條電場線相交 \quad 1\\3：電場線沒有由電荷出發／終止於電荷，兩端懸空 \quad 1',
      r'1: the arrow points towards the positive charge; lines should leave a positive charge \quad 1\\2: two field lines cross \quad 1\\3: the line does not start or end on a charge; its ends are left hanging \quad 1', '1+1+1'),
    P(1, 1, r'解釋為何電場線不可相交。', r'Explain why field lines cannot cross.',
      r'交點會有兩個電場方向，但每一點的電場只有一個方向 \quad 1', r'The crossing point would have two field directions, but the field has only one direction at each point \quad 1', '1')],
   fig=f15)

# L-SQ16 中：+2Q 與 -Q 的電場線圖及中性點
chg16 = [(-1.0, 0, 2), (1.0, 0, -1)]
f16 = PIC + field_fig(chg16, k=6, vis=(-2.8, 3.4, -1.9, 1.9)) + pc(-1.0, 0, '+', 'X', 'below') + pc(1.0, 0, '-', 'Y', 'below') + END
d = 0.10
x16, w16 = neutral_opp(2, -1, d)
assert w16 == 2
sq(T, 2,
   r'下圖顯示點電荷 X 和 Y 周圍的電場線。X 和 Y 相距 0.10 m，其中一個帶 $+2Q$，另一個帶 $-Q$。',
   r'The figure shows the field lines around point charges X and Y, which are 0.10 m apart. One of them carries $+2Q$ and the other carries $-Q$.',
   [P(1, 1, r'哪一個電荷是 $+2Q$？試從圖中找出理由。', r'Which charge is $+2Q$? Give a reason from the figure.',
      r'X：電場線由 X 出發，而且由 X 出發的線比終止於 Y 的多 \quad 1', r'X: the lines leave X, and more lines leave X than end on Y \quad 1', '1'),
    P(1, 1, r'為甚麼有些由 X 出發的電場線沒有終止於 Y？', r'Why do some lines from X not end on Y?',
      r'X 的電荷量是 Y 的兩倍，只有一半的電場線可以終止於 Y，其餘伸延到遠處 \quad 1', r'X has twice the magnitude of Y, so only half its lines can end on Y; the rest go off to far away \quad 1', '1'),
    P(3, 4, r'中性點在 Y 的右方。計算它與 Y 的距離。', r'The neutral point is to the right of Y. Calculate its distance from Y.',
      r'$\dfrac{2Q}{(s+0.10)^2}=\dfrac{Q}{s^2}$ \quad 1M\\$\sqrt{2}\,s=s+0.10$ \quad 1M\\$s=%s$ m \quad 1A' % sf(x16, 3),
      r'$\dfrac{2Q}{(s+0.10)^2}=\dfrac{Q}{s^2}$ \quad 1M\\$\sqrt{2}\,s=s+0.10$ \quad 1M\\$s=%s$ m \quad 1A' % sf(x16, 3), '1M+1M+1A')],
   fig=f16)
assert sf(x16, 3) == '0.241'

# L-SQ17 難：由中性點求 Y
qX, d, xn = 4.0, 0.30, 0.10
qY17 = qX * ((d - xn) / xn) ** 2
f17 = line_charges([(0, '+', r'X\,($+4.0$ nC)', 'above'), (d, '+', 'Y', 'above')], 14, dims=[(0, xn, '0.10 m'), (0, d, '0.30 m')],
                   extra=r'\draw (1.4,-0.12) -- (1.4,0.12); \node[above,inner sep=3pt] at (1.4,0.05) {N};')
_ypc = pc(d * 14, 0, '+', 'Y', 'above')
assert _ypc in f17
f17 = f17.replace(_ypc, r'\filldraw[fill=white,draw=black,thick] (4.200,0.000) circle (0.200);\node[above,inner sep=1.5pt,fill=white] at (4.200,0.200) {Y};')
sq(T, 3,
   r'點電荷 X（$+4.0$ nC）固定在 $x=0$，點電荷 Y 固定在 $x=0.30$ m。兩者的中性點 N 在 $x=0.10$ m，如圖所示（圖中沒有標示 Y 的電荷）。',
   r'A point charge X ($+4.0$ nC) is fixed at $x=0$ and a point charge Y is fixed at $x=0.30$ m. Their neutral point N is at $x=0.10$ m, as shown (the charge on Y is not marked).',
   [P(1, 1, r'Y 帶正電還是負電？試加以解釋。', r'Is Y positive or negative? Explain.',
      r'正電：中性點在兩者之間，兩者必須同號 \quad 1', r'Positive: the neutral point lies between them, so they must have the same sign \quad 1', '1'),
    P(2, 3, r'計算 Y 的電荷量。', r'Calculate the charge on Y.',
      r'$\dfrac{4.0}{0.10^2}=\dfrac{Q_Y}{0.20^2}$ \quad 1M\\$Q_Y=%s$ nC \quad 1A' % sf(qY17, 2),
      r'$\dfrac{4.0}{0.10^2}=\dfrac{Q_Y}{0.20^2}$ \quad 1M\\$Q_Y=%s$ nC \quad 1A' % sf(qY17, 2), '1M+1A'),
    P(2, 2, r'除 N 以外，在 $x$ 軸上（不計無限遠處）還有沒有其他中性點？試加以解釋。', r'Apart from N, is there any other neutral point on the $x$-axis (excluding points infinitely far away)? Explain.',
      r'沒有 \quad 1\\在兩者外側，兩個同號電荷的電場方向相同，不能抵消 \quad 1', r'No \quad 1\\Outside the two charges, the fields of two like charges point the same way and cannot cancel \quad 1', '1+1')],
   fig=f17)
assert sf(qY17, 2) == '16'

# L-SQ18 難：+Q 與 -Q 的中垂線
sq(T, 3,
   r'點電荷 $+Q$ 和 $-Q$ 相距一段距離。O 是兩者連線的中點，直線 L 是兩者的中垂線。',
   r'Point charges $+Q$ and $-Q$ are some distance apart. O is the mid-point of the line joining them and line L is their perpendicular bisector.',
   [P(2, 3, r'解釋為何 O 點的電場不為零。', r'Explain why the field at O is not zero.',
      r'$+Q$ 在 O 的電場指離 $+Q$（指向 $-Q$），$-Q$ 在 O 的電場也指向 $-Q$ \quad 1\\兩者同向，相加而不抵消 \quad 1',
      r'The field of $+Q$ at O points away from $+Q$ (towards $-Q$), and the field of $-Q$ at O also points towards $-Q$ \quad 1\\They are in the same direction, so they add rather than cancel \quad 1', '1+1'),
    P(1, 2, r'L 上各點的電場方向有甚麼共同之處？', r'What is common to the field directions at all points on L?',
      r'都與兩電荷的連線平行，由 $+Q$ 一方指向 $-Q$ 一方（電場線垂直穿過 L） \quad 1', r'All are parallel to the line joining the charges, pointing from the $+Q$ side to the $-Q$ side (lines cross L at right angles) \quad 1', '1'),
    P(2, 3, r'沿 L 由 O 向外移，電場強度怎樣改變？試利用電場線的分佈加以解釋。', r'Moving along L away from O, how does the field strength change? Explain using the pattern of field lines.',
      r'電場強度逐漸減小（O 點最強） \quad 1\\離 O 越遠，穿過 L 的電場線越疏 \quad 1', r'The field strength decreases (it is greatest at O) \quad 1\\Farther from O, the lines crossing L are farther apart \quad 1', '1+1')])

# L-SQ19 難：+9.0 nC 與 -1.0 nC
d = 0.20
x19, w19 = neutral_opp(9.0, -1.0, d)
assert w19 == 2 and abs(x19 - 0.10) < 1e-9
xp = 0.05
EA = 9.0 / (d + xp) ** 2; EB = 1.0 / xp ** 2
assert EB > EA
f19 = line_charges([(0, '+', r'A\,($+9.0$ nC)', 'above'), (d, '-', r'B\,($-1.0$ nC)', 'above')], 16, dims=[(0, d, '0.20 m')])
sq(T, 3,
   r'點電荷 A（$+9.0$ nC）和 B（$-1.0$ nC）相距 0.20 m，如圖所示。',
   r'Point charges A ($+9.0$ nC) and B ($-1.0$ nC) are 0.20 m apart, as shown.',
   [P(2, 3, r'計算中性點的位置。', r'Calculate the position of the neutral point.',
      r'中性點在 B 的外側（右方），設與 B 相距 $s$：$\dfrac{9.0}{(0.20+s)^2}=\dfrac{1.0}{s^2}$ \quad 1M\\$3s=0.20+s$，$s=0.10$ m（B 右方 0.10 m） \quad 1A',
      r'It is outside B (to the right). Let it be $s$ from B: $\dfrac{9.0}{(0.20+s)^2}=\dfrac{1.0}{s^2}$ \quad 1M\\$3s=0.20+s$, $s=0.10$ m (0.10 m to the right of B) \quad 1A', '1M+1A'),
    P(2, 3, r'一個細小的正電荷放在 B 右方 0.05 m 處。它所受的電力指向左方還是右方？試加以解釋。', r'A small positive charge is placed 0.05 m to the right of B. Does the electric force on it point to the left or to the right? Explain.',
      r'該點在 B 與中性點之間，較接近 B，B 的電場較強（$\dfrac{1.0}{0.05^2}=%s>\dfrac{9.0}{0.25^2}=%s$） \quad 1\\合電場指向 B，正電荷受力向左 \quad 1' % (sf(EB, 3), sf(EA, 3)),
      r'The point is between B and the neutral point, close to B, so the field of B is stronger ($\dfrac{1.0}{0.05^2}=%s>\dfrac{9.0}{0.25^2}=%s$) \quad 1\\The resultant field points towards B, so the force on the positive charge is to the left \quad 1' % (sf(EB, 3), sf(EA, 3)), '1+1'),
    P(2, 0, r'繪畫 A 和 B 周圍的電場線。', r'Sketch the field lines around A and B.',
      r'電場線由 A 出發，部分終止於 B（約佔 A 的九分之一），其餘伸延到遠處 \quad 1\\B 附近的線較少，箭咀方向正確 \quad 1',
      r'Lines leave A; some (about one-ninth) end on B and the rest go off to far away \quad 1\\Fewer lines near B; arrows correct \quad 1', '1+1')],
   fig=f19)

# L-SQ20 難：由中性點位置求電荷比及電場線數目
sq(T, 3,
   r'兩個點電荷 X 和 Y 相距 0.24 m。它們的中性點在 X 和 Y 之間，與 X 相距 0.08 m。',
   r'Two point charges X and Y are 0.24 m apart. Their neutral point lies between X and Y, 0.08 m from X.',
   [P(2, 2, r'X 和 Y 帶同號還是異號電荷？試加以解釋。', r'Do X and Y carry like or unlike charges? Explain.',
      r'同號 \quad 1\\只有同號電荷在兩者之間的電場方向相反，才可抵消 \quad 1', r'Like charges \quad 1\\Only for like charges do the fields between them point in opposite directions and cancel \quad 1', '1+1'),
    P(2, 3, r'求 $\dfrac{Q_Y}{Q_X}$。', r'Find $\dfrac{Q_Y}{Q_X}$.',
      r'$\dfrac{Q_X}{0.08^2}=\dfrac{Q_Y}{0.16^2}$ \quad 1M\\$\dfrac{Q_Y}{Q_X}=4$ \quad 1A', r'$\dfrac{Q_X}{0.08^2}=\dfrac{Q_Y}{0.16^2}$ \quad 1M\\$\dfrac{Q_Y}{Q_X}=4$ \quad 1A', '1M+1A'),
    P(1, 1, r'在電場線圖中，若由 X 畫出 10 條電場線，Y 應有多少條？', r'In a field-line diagram, if 10 lines are drawn for X, how many should be drawn for Y?',
      r'40 條 \quad 1A', r'40 \quad 1A', '1A'),
    P(1, 1, r'若把 X 的電荷量增大，中性點會怎樣移動？', r'If the charge on X is increased, how will the neutral point move?',
      r'移向 Y（遠離 X） \quad 1', r'It moves towards Y (away from X) \quad 1', '1')])


# =====================================================================
#  lines：S（短計算）
# =====================================================================
# L-S1 易：電場線數目
s(T, 1, 2, 3,
  r'在一幅電場線圖中，由點電荷 $+5.0\,\mu$C 出發的電場線有 15 條。同一幅圖中另一個點電荷有 9 條電場線終止於它，而且所有電場線都按同一比例繪畫。求該點電荷的電荷。',
  r'In a field-line diagram, 15 lines leave a point charge of $+5.0\,\mu$C. In the same diagram, 9 lines end on another point charge, and all lines are drawn to the same scale. Find the charge on that point charge.',
  r'電場線數目 $\propto$ 電荷量：$|Q|=5.0\times\dfrac{9}{15}$ \quad 1M\\電場線終止於它，所以帶負電：$Q=-3.0\,\mu$C \quad 1A',
  r'Number of lines $\propto$ magnitude of charge: $|Q|=5.0\times\dfrac{9}{15}$ \quad 1M\\Lines end on it, so it is negative: $Q=-3.0\,\mu$C \quad 1A')

# L-S2 易：相同電荷
s(T, 1, 2, 2,
  r'兩個點電荷各帶 $+5.0$ nC，相距 0.36 m。寫出它們的中性點的位置，並解釋原因。',
  r'Two point charges, each of $+5.0$ nC, are 0.36 m apart. State the position of their neutral point and explain.',
  r'在兩者連線的中點，與任一電荷相距 0.18 m \quad 1\\兩電荷相同，在中點的電場大小相等、方向相反 \quad 1',
  r'At the mid-point of the line joining them, 0.18 m from either charge \quad 1\\The charges are identical, so their fields at the mid-point are equal and opposite \quad 1')

# L-S3 易：+2.0 μC 與 +18 μC
d = 0.40
x = neutral_same(2.0, 18.0, d)
s(T, 1, 2, 3,
  r'點電荷 $+2.0\,\mu$C 和 $+18\,\mu$C 相距 0.40 m。求中性點與 $+2.0\,\mu$C 的距離。',
  r'Point charges $+2.0\,\mu$C and $+18\,\mu$C are 0.40 m apart. Find the distance of the neutral point from the $+2.0\,\mu$C charge.',
  r'$\dfrac{2.0}{x^2}=\dfrac{18}{(0.40-x)^2}$ \quad 1M\\$0.40-x=3x$，$x=%s$ m \quad 1A' % sf(x, 2),
  r'$\dfrac{2.0}{x^2}=\dfrac{18}{(0.40-x)^2}$ \quad 1M\\$0.40-x=3x$, $x=%s$ m \quad 1A' % sf(x, 2))
assert sf(x, 2) == '0.10'

# L-S4 易：+Q 與 +25Q
d = 0.30
x = neutral_same(1, 25, d)
s(T, 1, 2, 3,
  r'點電荷 $+Q$ 和 $+25Q$ 相距 30 cm。求中性點與 $+Q$ 的距離。',
  r'Point charges $+Q$ and $+25Q$ are 30 cm apart. Find the distance of the neutral point from $+Q$.',
  r'$\dfrac{Q}{x^2}=\dfrac{25Q}{(30-x)^2}$ \quad 1M\\$30-x=5x$，$x=%s$ cm \quad 1A' % sf(x * 100, 2),
  r'$\dfrac{Q}{x^2}=\dfrac{25Q}{(30-x)^2}$ \quad 1M\\$30-x=5x$, $x=%s$ cm \quad 1A' % sf(x * 100, 2))
assert sf(x * 100, 2) == '5.0'

# L-S5 中：兩個負電荷
d = 0.20
x = neutral_same(3.0, 27.0, d)
s(T, 2, 2, 3,
  r'點電荷 $-3.0$ nC 和 $-27$ nC 相距 0.20 m。求中性點與 $-3.0$ nC 電荷的距離。',
  r'Point charges $-3.0$ nC and $-27$ nC are 0.20 m apart. Find the distance of the neutral point from the $-3.0$ nC charge.',
  r'同號電荷，中性點在兩者之間：$\dfrac{3.0}{x^2}=\dfrac{27}{(0.20-x)^2}$ \quad 1M\\$\dfrac{0.20-x}{x}=3$，$x=%s$ m \quad 1A' % sf(x, 2),
  r'Like charges, so the neutral point lies between them: $\dfrac{3.0}{x^2}=\dfrac{27}{(0.20-x)^2}$ \quad 1M\\$\dfrac{0.20-x}{x}=3$, $x=%s$ m \quad 1A' % sf(x, 2))
assert sf(x, 2) == '0.050'

# L-S6 中：-5.0 nC 在 x=0，+20 nC 在 x=0.12 m（改：避免與 D1-b3 的 +4/-1 題重複；中性點在負 x 方向）
x, w = neutral_opp(-5.0, 20.0, 0.12)
s(T, 2, 3, 4,
  r'點電荷 $-5.0$ nC 固定在 $x=0$，點電荷 $+20$ nC 固定在 $x=0.12$ m。求中性點的位置（以 $x$ 坐標表示）。',
  r'A point charge of $-5.0$ nC is fixed at $x=0$ and a point charge of $+20$ nC is fixed at $x=0.12$ m. Find the position of the neutral point (as an $x$-coordinate).',
  r'異號電荷，中性點在較小電荷（$-5.0$ nC）的外側，即 $x<0$ \quad 1\\設中性點與 $-5.0$ nC 相距 $s$：$\dfrac{5.0}{s^2}=\dfrac{20}{(s+0.12)^2}$，$s+0.12=2s$，$s=%s$ m \quad 1M\\$x=%s$ m \quad 1A' % (sf(x, 2), '-' + sf(x, 2)),
  r'Unlike charges: the neutral point is outside the smaller charge ($-5.0$ nC), i.e. at $x<0$ \quad 1\\Let it be $s$ from the $-5.0$ nC charge: $\dfrac{5.0}{s^2}=\dfrac{20}{(s+0.12)^2}$, $s+0.12=2s$, $s=%s$ m \quad 1M\\$x=%s$ m \quad 1A' % (sf(x, 2), '-' + sf(x, 2)))
assert w == 1 and sf(x, 2) == '0.12' and abs(5.0 / x ** 2 - 20 / (x + 0.12) ** 2) < 1e-9

# L-S7 中：-16 nC 在 x=0，+4.0 nC 在 x=0.12 m
x, w = neutral_opp(-16.0, 4.0, 0.12)
s(T, 2, 2, 3,
  r'點電荷 $-16$ nC 固定在 $x=0$，點電荷 $+4.0$ nC 固定在 $x=0.12$ m。中性點在 $+4.0$ nC 電荷的右方。求中性點的 $x$ 坐標。',
  r'A point charge of $-16$ nC is fixed at $x=0$ and a point charge of $+4.0$ nC is fixed at $x=0.12$ m. The neutral point is to the right of the $+4.0$ nC charge. Find the $x$-coordinate of the neutral point.',
  r'設與 $+4.0$ nC 相距 $s$：$\dfrac{16}{(0.12+s)^2}=\dfrac{4.0}{s^2}$ \quad 1M\\$2s=0.12+s$，$s=0.12$ m，$x=%s$ m \quad 1A' % sf(0.12 + x, 2),
  r'Let it be $s$ from the $+4.0$ nC charge: $\dfrac{16}{(0.12+s)^2}=\dfrac{4.0}{s^2}$ \quad 1M\\$2s=0.12+s$, $s=0.12$ m, so $x=%s$ m \quad 1A' % sf(0.12 + x, 2))
assert w == 2 and sf(0.12 + x, 2) == '0.24'

# L-S8 中：由中性點求 Y
qy = 2.0 * (0.18 / 0.12) ** 2
s(T, 2, 2, 3,
  r'點電荷 X（$+2.0$ nC）和另一點電荷 Y 相距 0.30 m。兩者的中性點在 X 與 Y 之間，與 X 相距 0.12 m。求 Y 的電荷。',
  r'A point charge X ($+2.0$ nC) and another point charge Y are 0.30 m apart. Their neutral point lies between X and Y, 0.12 m from X. Find the charge on Y.',
  r'$\dfrac{2.0}{0.12^2}=\dfrac{Q_Y}{0.18^2}$ \quad 1M\\$Q_Y=+%s$ nC（中性點在兩者之間，Y 帶正電） \quad 1A' % sf(qy, 2),
  r'$\dfrac{2.0}{0.12^2}=\dfrac{Q_Y}{0.18^2}$ \quad 1M\\$Q_Y=+%s$ nC (the neutral point is between them, so Y is positive) \quad 1A' % sf(qy, 2))
assert sf(qy, 2) == '4.5'

# L-S9 中：中性點在 Y 外側
qy9 = 6.0 * (0.05 / 0.15) ** 2
s(T, 2, 3, 4,
  r'點電荷 X（$+6.0$ nC）和另一點電荷 Y 相距 0.10 m。兩者的中性點在 X、Y 連線的延長線上、Y 的外側，與 Y 相距 0.050 m。求 Y 的電荷。',
  r'A point charge X ($+6.0$ nC) and another point charge Y are 0.10 m apart. Their neutral point is on the line through X and Y, outside Y, 0.050 m from Y. Find the charge on Y.',
  r'中性點在兩者外側，Y 必與 X 異號，即帶負電 \quad 1\\$\dfrac{6.0}{0.15^2}=\dfrac{|Q_Y|}{0.050^2}$ \quad 1M\\$Q_Y=-%s$ nC \quad 1A' % sf(qy9, 3),
  r'The neutral point is outside the charges, so Y must be opposite in sign to X, i.e. negative \quad 1\\$\dfrac{6.0}{0.15^2}=\dfrac{|Q_Y|}{0.050^2}$ \quad 1M\\$Q_Y=-%s$ nC \quad 1A' % sf(qy9, 3))
assert sf(qy9, 3) == '0.667'

# L-S10 中：由電場線數目及中性點求距離
x10 = 0.06
dd = x10 * (1 + 3)    # Q_Y = 9 Q_X → (d-x)/x = 3
s(T, 2, 2, 3,
  r'在一幅正確的電場線圖中，由正點電荷 X 出發的電場線有 4 條，由正點電荷 Y 出發的有 36 條。兩者的中性點與 X 相距 6.0 cm。求 X 與 Y 的距離。',
  r'In a correct field-line diagram, 4 lines leave a positive point charge X and 36 lines leave a positive point charge Y. Their neutral point is 6.0 cm from X. Find the distance between X and Y.',
  r'$Q_Y=9Q_X$；$\dfrac{Q_X}{6.0^2}=\dfrac{9Q_X}{(d-6.0)^2}$ \quad 1M\\$d-6.0=18$，$d=%s$ cm \quad 1A' % sf(dd * 100, 2),
  r'$Q_Y=9Q_X$; $\dfrac{Q_X}{6.0^2}=\dfrac{9Q_X}{(d-6.0)^2}$ \quad 1M\\$d-6.0=18$, $d=%s$ cm \quad 1A' % sf(dd * 100, 2))
assert sf(dd * 100, 2) == '24'

# L-S11 中：q 與 4q，求距離
s(T, 2, 2, 3,
  r'點電荷 $+q$ 和 $+4q$ 的中性點與 $+q$ 相距 0.10 m。求兩電荷之間的距離。',
  r'The neutral point of point charges $+q$ and $+4q$ is 0.10 m from $+q$. Find the distance between the two charges.',
  r'$\dfrac{q}{0.10^2}=\dfrac{4q}{(d-0.10)^2}$ \quad 1M\\$d-0.10=0.20$，$d=0.30$ m \quad 1A',
  r'$\dfrac{q}{0.10^2}=\dfrac{4q}{(d-0.10)^2}$ \quad 1M\\$d-0.10=0.20$, $d=0.30$ m \quad 1A')

# L-S12 難：電荷改變後中性點移動
d = 0.40
x12 = neutral_same(1, 2.25, d)
s(T, 3, 3, 4,
  r'兩個 $+Q$ 點電荷分別固定在 A 和 B，AB $=0.40$ m。現把 B 的電荷增至 $+2.25Q$，A 不變。中性點移動了多少距離？向哪一方移動？',
  r'Two $+Q$ point charges are fixed at A and B, with AB $=0.40$ m. The charge at B is now increased to $+2.25Q$ while A is unchanged. How far does the neutral point move, and in which direction?',
  r'原本在中點，與 A 相距 0.20 m \quad 1\\$\dfrac{Q}{x^2}=\dfrac{2.25Q}{(0.40-x)^2}$，$0.40-x=1.5x$，$x=%s$ m \quad 1M\\移動了 $0.20-%s=%s$ m，移向 A \quad 1A' % (sf(x12, 2), sf(x12, 2), sf(0.20 - x12, 2)),
  r'At first it is at the mid-point, 0.20 m from A \quad 1\\$\dfrac{Q}{x^2}=\dfrac{2.25Q}{(0.40-x)^2}$, $0.40-x=1.5x$, $x=%s$ m \quad 1M\\It moves $0.20-%s=%s$ m, towards A \quad 1A' % (sf(x12, 2), sf(x12, 2), sf(0.20 - x12, 2)))
assert sf(x12, 2) == '0.16' and sf(0.20 - x12, 2) == '0.040'

# L-S13 難：一個電荷變號後的中性點
x13a = neutral_same(1, 4, 0.30)
x13b, w13 = neutral_opp(1, -4, 0.30)
s(T, 3, 3, 4,
  r'點電荷 $+1.0$ nC 和 $+4.0$ nC 相距 0.30 m。(i) 求中性點與 $+1.0$ nC 的距離。(ii) 若把 $+4.0$ nC 換成 $-4.0$ nC，新中性點在哪裏？',
  r'Point charges $+1.0$ nC and $+4.0$ nC are 0.30 m apart. (i) Find the distance of the neutral point from the $+1.0$ nC charge. (ii) If the $+4.0$ nC charge is replaced by $-4.0$ nC, where is the new neutral point?',
  r'(i) $0.30-x=2x$，$x=%s$ m \quad 1A\\(ii) 中性點在 $+1.0$ nC 外側（遠離 $-4.0$ nC 一方） \quad 1\\$\dfrac{1.0}{s^2}=\dfrac{4.0}{(s+0.30)^2}$，$s=%s$ m，即在 $+1.0$ nC 外側 %s m \quad 1A' % (sf(x13a, 2), sf(x13b, 2), sf(x13b, 2)),
  r'(i) $0.30-x=2x$, $x=%s$ m \quad 1A\\(ii) The neutral point is outside the $+1.0$ nC charge (on the side away from $-4.0$ nC) \quad 1\\$\dfrac{1.0}{s^2}=\dfrac{4.0}{(s+0.30)^2}$, $s=%s$ m, i.e. %s m outside the $+1.0$ nC charge \quad 1A' % (sf(x13a, 2), sf(x13b, 2), sf(x13b, 2)))
assert w13 == 1 and sf(x13b, 2) == '0.30'


# =====================================================================
#  efield：MC
# =====================================================================
T = 'efield'

# E-MC1 易：電場強度的單位
mc(T, 1,
   r'電場強度的定義是放在該點的單位正電荷所受的電力。下列哪一個是電場強度的單位？',
   r'Electric field strength is defined as the electric force per unit positive charge placed at that point. Which of the following is a unit of electric field strength?',
   'N C$^{-1}$', ['C N$^{-1}$', 'N C', 'N m$^{-1}$'], 'B',
   r'$E=\dfrac{F}{q}$，單位為 N ÷ C $=$ N C$^{-1}$。A 是倒數；C 是相乘；D 把 C 誤作 m。',
   r'$E=\dfrac{F}{q}$, so the unit is N ÷ C $=$ N C$^{-1}$. A is the reciprocal; C multiplies instead of divides; D confuses C with m.')

# E-MC2 易：E = F/q
q, F = 2.0e-9, 6.0e-5
E = F / q
mc(T, 1,
   r'一個 $+2.0$ nC 的細小電荷放在 P 點，所受的電力為 $6.0\times10^{-5}$ N，方向向東。P 點的電場是多少？',
   r'A small charge of $+2.0$ nC is placed at point P and experiences an electric force of $6.0\times10^{-5}$ N towards the east. What is the electric field at P?',
   ('$%s$ N C$^{-1}$，向東' % sci(E, 2), '$%s$ N C$^{-1}$, towards the east' % sci(E, 2)),
   [('$%s$ N C$^{-1}$，向西' % sci(E, 2), '$%s$ N C$^{-1}$, towards the west' % sci(E, 2)),
    ('$%s$ N C$^{-1}$，向東' % sci(F * q, 2), '$%s$ N C$^{-1}$, towards the east' % sci(F * q, 2)),
    ('$%s$ N C$^{-1}$，向東' % sci(q / F, 2), '$%s$ N C$^{-1}$, towards the east' % sci(q / F, 2))], 'D',
   r'$E=\dfrac{F}{q}=\dfrac{6.0\times10^{-5}}{2.0\times10^{-9}}=%s$ N C$^{-1}$；正電荷受力方向即電場方向，向東。A 方向錯；B 把 $F$ 與 $q$ 相乘；C 用了 $\dfrac{q}{F}$。' % sci(E, 2),
   r'$E=\dfrac{F}{q}=\dfrac{6.0\times10^{-5}}{2.0\times10^{-9}}=%s$ N C$^{-1}$; the force on a positive charge is along the field, i.e. east. A has the wrong direction; B multiplies $F$ by $q$; C uses $\dfrac{q}{F}$.' % sci(E, 2))
assert sci(E, 2) == r'3.0\times10^{4}'

# E-MC3 易：負電荷受力
E, q = 5.0e3, 4.0e-6
F = E * q
mc(T, 1,
   r'P 點的電場強度為 $5.0\times10^{3}$ N C$^{-1}$，方向向上。一個 $-4.0\,\mu$C 的電荷放在 P。它所受的電力是多少？',
   r'The electric field at P is $5.0\times10^{3}$ N C$^{-1}$, directed upwards. A charge of $-4.0\,\mu$C is placed at P. What is the electric force on it?',
   ('$%s$ N，向下' % sf(F, 2), '$%s$ N, downwards' % sf(F, 2)),
   [('$%s$ N，向上' % sf(F, 2), '$%s$ N, upwards' % sf(F, 2)),
    ('$%s$ N，向下' % sci(E / q, 2), '$%s$ N, downwards' % sci(E / q, 2)),
    ('$%s$ N，向下' % sci(q / E, 2), '$%s$ N, downwards' % sci(q / E, 2))], 'A',
   r'$F=qE=(4.0\times10^{-6})(5.0\times10^{3})=%s$ N。負電荷受力與電場方向相反，所以向下。B 方向錯；C 用了 $\dfrac{E}{q}$；D 用了 $\dfrac{q}{E}$。' % sf(F, 2),
   r'$F=qE=(4.0\times10^{-6})(5.0\times10^{3})=%s$ N. The force on a negative charge is opposite to the field, so it is downwards. B has the wrong direction; C uses $\dfrac{E}{q}$; D uses $\dfrac{q}{E}$.' % sf(F, 2))
assert sf(F, 2) == '0.020'

# E-MC4 易：改變試驗電荷
mc(T, 1,
   r'一個細小的試驗電荷 $q$ 放在某電場中的 P 點，所受的電力為 $F$。若改用 $2q$ 的試驗電荷放在 P，下列哪一項正確？',
   r'A small test charge $q$ placed at point P in an electric field experiences a force $F$. If a test charge $2q$ is placed at P instead, which of the following is correct?',
   ('P 點的電場強度不變；試驗電荷所受的力變為 $2F$', 'The field strength at P is unchanged; the force on the test charge becomes $2F$'),
   [('P 點的電場強度加倍；試驗電荷所受的力變為 $2F$', 'The field strength at P doubles; the force on the test charge becomes $2F$'),
    ('P 點的電場強度減半；試驗電荷所受的力不變', 'The field strength at P halves; the force on the test charge is unchanged'),
    ('P 點的電場強度不變；試驗電荷所受的力不變', 'The field strength at P is unchanged; the force on the test charge is unchanged')], 'C',
   r'電場強度由產生電場的電荷決定，與試驗電荷無關，所以 $E$ 不變；$F=qE$，試驗電荷加倍，力也加倍。',
   r'The field strength is set by the charges producing the field and does not depend on the test charge, so $E$ is unchanged; since $F=qE$, doubling the test charge doubles the force.')

# E-MC5 易：點電荷的電場
Q_, r_ = 5.0e-9, 0.30
E5 = Q_ / (4 * math.pi * EPS * r_ ** 2)
mc(T, 1,
   r'求與一個 $+5.0$ nC 點電荷相距 0.30 m 處的電場強度。%s' % EPSTXT_ZH,
   r'Find the electric field strength at a distance of 0.30 m from a point charge of $+5.0$ nC. %s' % EPSTXT_EN,
   '%s N C$^{-1}$' % sf(E5, 3), ['%s N C$^{-1}$' % sf(E5 * r_, 3), '$%s$ N C$^{-1}$' % sci(E5 * 1e3, 3), '$%s$ N C$^{-1}$' % sci(E5 * 4 * math.pi, 3)], 'A',
   r'$E=\dfrac{Q}{4\pi\varepsilon_0r^2}=\dfrac{5.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.30)^2}=%s$ N C$^{-1}$。B：$r$ 沒有平方；C：把 nC 當作 $\mu$C；D：漏了 $4\pi$。' % sf(E5, 3),
   r'$E=\dfrac{Q}{4\pi\varepsilon_0r^2}=\dfrac{5.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.30)^2}=%s$ N C$^{-1}$. B: $r$ not squared; C: nC taken as $\mu$C; D: $4\pi$ omitted.' % sf(E5, 3))

# E-MC6 中：比例
mc(T, 2,
   r'與點電荷 $Q$ 相距 $r$ 處的電場強度為 $E$。與點電荷 $2Q$ 相距 $3r$ 處的電場強度是多少？',
   r'The electric field strength at a distance $r$ from a point charge $Q$ is $E$. What is the field strength at a distance $3r$ from a point charge $2Q$?',
   r'$\dfrac{2E}{9}$', [r'$\dfrac{2E}{3}$', r'$\dfrac{E}{9}$', r'$\dfrac{9E}{2}$'], 'B',
   r'$E\propto\dfrac{Q}{r^2}$：$E^\prime=E\times\dfrac{2}{3^2}=\dfrac{2E}{9}$。A：$r$ 沒有平方；C：漏了電荷加倍；D：比例倒轉。',
   r'$E\propto\dfrac{Q}{r^2}$: $E^\prime=E\times\dfrac{2}{3^2}=\dfrac{2E}{9}$. A: $r$ not squared; C: the doubled charge is ignored; D: ratio inverted.')

# E-MC7 中：電子在電場中的加速度
E7 = 2.5e4
a7 = E0 * E7 / ME
mc(T, 2,
   r'某區域內有一個均勻電場，電場強度為 $2.5\times10^{4}$ N C$^{-1}$，方向向西。一粒電子在該區域內由靜止釋放。電子的加速度是多少？（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg；不計重力）',
   r'A region has a uniform electric field of $2.5\times10^{4}$ N C$^{-1}$ directed towards the west. An electron is released from rest in the region. What is its acceleration? (Electron charge $=-1.60\times10^{-19}$ C; electron mass $=9.11\times10^{-31}$ kg; neglect gravity.)',
   ('$%s$ m s$^{-2}$，向東' % sci(a7, 3), '$%s$ m s$^{-2}$, towards the east' % sci(a7, 3)),
   [('$%s$ m s$^{-2}$，向西' % sci(a7, 3), '$%s$ m s$^{-2}$, towards the west' % sci(a7, 3)),
    ('$%s$ m s$^{-2}$，向東' % sci(E0 * E7 / MP, 3), '$%s$ m s$^{-2}$, towards the east' % sci(E0 * E7 / MP, 3)),
    ('$%s$ m s$^{-2}$，向東' % sci(E0 * E7, 3), '$%s$ m s$^{-2}$, towards the east' % sci(E0 * E7, 3))], 'A',
   r'$F=eE=(1.60\times10^{-19})(2.5\times10^{4})=4.0\times10^{-15}$ N；$a=\dfrac{F}{m}=\dfrac{4.0\times10^{-15}}{9.11\times10^{-31}}=%s$ m s$^{-2}$。電子帶負電，受力與電場相反，向東。B 方向錯；C 用了質子質量；D 只計算了力。' % sci(a7, 3),
   r'$F=eE=(1.60\times10^{-19})(2.5\times10^{4})=4.0\times10^{-15}$ N; $a=\dfrac{F}{m}=\dfrac{4.0\times10^{-15}}{9.11\times10^{-31}}=%s$ m s$^{-2}$. The electron is negative, so the force is opposite to the field: east. B has the wrong direction; C uses the proton mass; D gives only the force.' % sci(a7, 3))

# E-MC8 中：油滴平衡求電荷
m8, E8 = 1.96e-15, 3.0e4
q8 = m8 * G / E8
assert abs(q8 / E0 - 4.0) < 0.01
mc(T, 2,
   r'一顆質量為 $1.96\times10^{-15}$ kg 的帶電油滴在一個垂直向下、強度為 $3.0\times10^{4}$ N C$^{-1}$ 的電場中浮着不動。油滴的電荷是多少？（$g=9.81$ m s$^{-2}$）',
   r'A charged oil drop of mass $1.96\times10^{-15}$ kg stays at rest in a vertically downward electric field of strength $3.0\times10^{4}$ N C$^{-1}$. What is the charge on the drop? ($g=9.81$ m s$^{-2}$)',
   '$-%s$ C' % sci(q8, 2), ['$+%s$ C' % sci(q8, 2), '$-%s$ C' % sci(m8 / E8, 2), '$-%s$ C' % sci(m8 * G * E8, 2)], 'C',
   r'電力向上平衡重量：$qE=mg$，$q=\dfrac{(1.96\times10^{-15})(9.81)}{3.0\times10^{4}}=%s$ C。電力向上而電場向下，所以油滴帶負電。A 符號錯；B 漏了 $g$；D 把 $E$ 乘上去。' % sci(q8, 2),
   r'The upward electric force balances the weight: $qE=mg$, so $q=\dfrac{(1.96\times10^{-15})(9.81)}{3.0\times10^{4}}=%s$ C. The force is upwards while the field is downwards, so the drop is negative. A has the wrong sign; B omits $g$; D multiplies by $E$.' % sci(q8, 2))

# E-MC9 中：F–q 線圖的斜率
gx = [(i, '%d' % (2 * i)) for i in range(1, 6)]
gy = [(j, sf(1.0 * j, 2)) for j in range(1, 5)]
curve = r'\draw[very thick] (0,0) -- (3.2,4.0); \fill (1,1.25) circle (1.8pt) (2,2.5) circle (1.8pt) (3,3.75) circle (1.8pt);'
fG = grid_graph(5, 4, 5, 4, '$q$ / nC', '$F$ / $10^{-4}$ N', gx, gy, curve)
E9 = 2.5e-4 / 4.0e-9
assert abs(2.5 / 2 - 1.25) < 1e-12  # 圖：q=4.0 nC（第 2 格）時 F=2.5e-4 N
mc(T, 2,
   r'把不同電荷量 $q$ 的細小正電荷逐一放在某電場中的同一點，量度它們所受的電力 $F$，結果如下圖所示。該點的電場強度是多少？',
   r'Small positive charges of different charge $q$ are placed one at a time at the same point in an electric field, and the electric force $F$ on each is measured. The results are shown in the graph. What is the electric field strength at that point?',
   '$%s$ N C$^{-1}$' % sci(E9, 3), ['$%s$ N C$^{-1}$' % sci(1 / E9, 3), '$%s$ N C$^{-1}$' % sci(2.5e-4 / 4.0, 3), '%s N C$^{-1}$' % sf(2.5e-4 / 4.0e-6, 3)], 'D',
   r'$E=\dfrac{F}{q}$ 即線圖的斜率：$\dfrac{2.5\times10^{-4}}{4.0\times10^{-9}}=%s$ N C$^{-1}$。A 是斜率的倒數 $\dfrac{q}{F}$；B 沒有把 nC 換算成 C；C 把 nC 當作 $\mu$C。' % sci(E9, 3),
   r'$E=\dfrac{F}{q}$ is the slope of the graph: $\dfrac{2.5\times10^{-4}}{4.0\times10^{-9}}=%s$ N C$^{-1}$. A is the reciprocal of the slope, $\dfrac{q}{F}$; B does not convert nC to C; C treats nC as $\mu$C.' % sci(E9, 3),
   fig=fG)

# E-MC10 中：E ∝ 1/r²
mc(T, 2,
   r'與一個點電荷相距 0.20 m 處的電場強度為 900 N C$^{-1}$。與該點電荷相距 0.60 m 處的電場強度是多少？',
   r'The electric field strength 0.20 m from a point charge is 900 N C$^{-1}$. What is the field strength 0.60 m from the point charge?',
   '100 N C$^{-1}$', ['300 N C$^{-1}$', '2700 N C$^{-1}$', '8100 N C$^{-1}$'], 'A',
   r'$E\propto\dfrac{1}{r^2}$，距離變為 3 倍，$E$ 變為 $\dfrac{1}{9}$：$\dfrac{900}{9}=100$ N C$^{-1}$。B：當作 $E\propto\dfrac{1}{r}$；C、D：以為距離增大時電場增強。',
   r'$E\propto\dfrac{1}{r^2}$: the distance is tripled, so $E$ becomes $\dfrac{1}{9}$ of its value: $\dfrac{900}{9}=100$ N C$^{-1}$. B treats $E\propto\dfrac{1}{r}$; C and D wrongly let the field increase with distance.')

# E-MC11 中：由 E 求 Q
E11, r11 = 1.8e4, 0.50
Q11 = E11 * 4 * math.pi * EPS * r11 ** 2
mc(T, 2,
   r'與一個點電荷相距 0.50 m 處的電場強度為 $1.8\times10^{4}$ N C$^{-1}$。點電荷的電荷量是多少？%s' % EPSTXT_ZH,
   r'The electric field strength 0.50 m from a point charge is $1.8\times10^{4}$ N C$^{-1}$. What is the magnitude of the point charge? %s' % EPSTXT_EN,
   '$%s$ C' % sci(Q11, 2), ['$%s$ C' % sci(Q11 / r11, 2), '$%s$ C' % sci(Q11 / (4 * math.pi), 2), '$%s$ C' % sci(E11 * 4 * math.pi * EPS / r11 ** 2, 2)], 'C',
   r'$Q=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.50)^2(1.8\times10^{4})=%s$ C。A：$r$ 沒有平方；B：漏了 $4\pi$；D：把 $r^2$ 放錯在分母。' % sci(Q11, 2),
   r'$Q=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.50)^2(1.8\times10^{4})=%s$ C. A: $r$ not squared; B: $4\pi$ omitted; D: $r^2$ wrongly placed in the denominator.' % sci(Q11, 2))

# E-MC12 中：判斷題
mc(T, 2,
   r'以下哪些有關電場強度 $E$ 的陳述是正確的？\\(1) 某點的 $E$ 取決於放在該點的試驗電荷的電荷量。\\(2) 負電荷在某點所受的電力與該點 $E$ 的方向相反。\\(3) $E$ 是向量。',
   r'Which of the following statements about electric field strength $E$ is/are correct?\\(1) $E$ at a point depends on the charge of the test charge placed there.\\(2) The electric force on a negative charge at a point is opposite to the direction of $E$ there.\\(3) $E$ is a vector.',
   st('23'), [st('2'), st('12'), st('123')], 'B',
   r'(1) 錯：$E$ 由產生電場的電荷決定；試驗電荷改變時 $F$ 按比例改變，$\dfrac{F}{q}$ 不變。(2) 正確：$F=qE$，$q$ 為負時 $F$ 與 $E$ 反向。(3) 正確：$E$ 有大小和方向。',
   r'(1) Wrong: $E$ is set by the source charges; if the test charge changes, $F$ changes in proportion and $\dfrac{F}{q}$ stays the same. (2) Correct: $F=qE$, so for negative $q$, $F$ is opposite to $E$. (3) Correct: $E$ has magnitude and direction.')

# E-MC13 中：試驗電荷換成 -3q
mc(T, 2,
   r'一個細小的電荷 $+q$ 放在某電場中的 P 點，所受的電力為 $F$，方向向右。把它換成 $-3q$ 的電荷放在 P，所受的電力是多少？',
   r'A small charge $+q$ placed at point P in an electric field experiences a force $F$ to the right. It is replaced by a charge $-3q$ at P. What is the force on it?',
   ('$3F$，向左', '$3F$, to the left'),
   [('$3F$，向右', '$3F$, to the right'), ('$\\dfrac{F}{3}$，向左', '$\\dfrac{F}{3}$, to the left'), ('$F$，向左', '$F$, to the left')], 'D',
   r'P 點的電場不變，$E=\dfrac{F}{q}$ 向右。$F^\prime=(3q)E=3F$；電荷為負，力與電場相反，向左。A 方向錯；B 把比例倒轉；C 漏了電荷量變為 3 倍。',
   r'The field at P is unchanged: $E=\dfrac{F}{q}$ to the right. $F^\prime=(3q)E=3F$; the charge is negative, so the force is opposite to the field: to the left. A has the wrong direction; B inverts the ratio; C ignores the tripling of the charge.')

# E-MC14 難：-3.0 nC 與 -8.0 nC 中點的電場（改：避免與 D1-b3 的等量異號電荷中點題重複）
qa14, qb14, d14 = 3.0e-9, 8.0e-9, 0.40
Ea = qa14 / (4 * math.pi * EPS * (d14 / 2) ** 2)
Eb = qb14 / (4 * math.pi * EPS * (d14 / 2) ** 2)
Ew = (Eb - Ea) / 4                     # 誤用 0.40 m 作距離
mc(T, 3,
   r'點電荷 $-3.0$ nC 和 $-8.0$ nC 相距 0.40 m。兩者連線中點的電場強度是多少？%s' % EPSTXT_ZH,
   r'Point charges of $-3.0$ nC and $-8.0$ nC are 0.40 m apart. What is the electric field strength at the mid-point of the line joining them? %s' % EPSTXT_EN,
   ('$%s$ N C$^{-1}$，指向 $-8.0$ nC' % sci(Eb - Ea, 3), '$%s$ N C$^{-1}$, towards the $-8.0$ nC charge' % sci(Eb - Ea, 3)),
   [('$%s$ N C$^{-1}$，指向 $-8.0$ nC' % sci(Eb + Ea, 3), '$%s$ N C$^{-1}$, towards the $-8.0$ nC charge' % sci(Eb + Ea, 3)),
    ('$%s$ N C$^{-1}$，指向 $-3.0$ nC' % sci(Eb - Ea, 3), '$%s$ N C$^{-1}$, towards the $-3.0$ nC charge' % sci(Eb - Ea, 3)),
    ('$%s$ N C$^{-1}$，指向 $-8.0$ nC' % sf(Ew, 3), '$%s$ N C$^{-1}$, towards the $-8.0$ nC charge' % sf(Ew, 3))], 'C',
   r'負電荷的電場指向該電荷。$-3.0$ nC 在中點產生 $E_1=\dfrac{3.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N C$^{-1}$，指向 $-3.0$ nC；$-8.0$ nC 產生 $E_2=\dfrac{8.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N C$^{-1}$，指向 $-8.0$ nC。兩者方向相反，合電場 $=E_2-E_1=%s$ N C$^{-1}$，指向 $-8.0$ nC。A：把兩者相加；B：誤以為負電荷的電場背離電荷，方向錯；D：用了 0.40 m 作距離。' % (sf(Ea, 3), sci(Eb, 3), sci(Eb - Ea, 3)),
   r'The field of a negative charge points towards it. The $-3.0$ nC charge gives $E_1=\dfrac{3.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N C$^{-1}$ at the mid-point, towards the $-3.0$ nC charge; the $-8.0$ nC charge gives $E_2=\dfrac{8.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N C$^{-1}$, towards the $-8.0$ nC charge. They are opposite, so the resultant is $E_2-E_1=%s$ N C$^{-1}$ towards the $-8.0$ nC charge. A adds the two fields; B wrongly takes the fields of negative charges as pointing away, giving the wrong direction; D uses 0.40 m as the distance.' % (sf(Ea, 3), sci(Eb, 3), sci(Eb - Ea, 3)))

# E-MC15 難：α 粒子與質子
mc(T, 3,
   r'一粒質子和一粒 $\alpha$ 粒子先後放在同一個均勻電場中。$\alpha$ 粒子的電荷是質子的 2 倍，質量是質子的 4 倍。以下哪些陳述是正確的？（不計重力）\\(1) $\alpha$ 粒子所受的電力是質子的 2 倍。\\(2) $\alpha$ 粒子的加速度是質子的 2 倍。\\(3) 兩者所受電力的方向相同。',
   r'A proton and an $\alpha$ particle are placed in turn in the same uniform electric field. The $\alpha$ particle has twice the charge and four times the mass of the proton. Which of the following statements is/are correct? (Neglect gravity.)\\(1) The electric force on the $\alpha$ particle is twice that on the proton.\\(2) The acceleration of the $\alpha$ particle is twice that of the proton.\\(3) The forces on the two particles are in the same direction.',
   st('13'), [st('1'), st('12'), st('123')], 'B',
   r'(1) $F=qE$，電荷加倍，力加倍。(2) $a=\dfrac{F}{m}=\dfrac{2F_p}{4m_p}=\dfrac{1}{2}a_p$，所以 $\alpha$ 粒子的加速度是質子的一半，(2) 錯。(3) 兩者都帶正電，受力都沿電場方向。',
   r'(1) $F=qE$, so doubling the charge doubles the force. (2) $a=\dfrac{F}{m}=\dfrac{2F_p}{4m_p}=\dfrac{1}{2}a_p$: the $\alpha$ particle has half the acceleration of the proton, so (2) is wrong. (3) Both are positive, so both forces are along the field.')

# E-MC16 難：同時改變距離及試驗電荷
mc(T, 3,
   r'一個試驗電荷 $q$ 放在與點電荷 $Q$ 相距 $r$ 的 P 點。P 點的電場強度為 $E$，$q$ 所受的力為 $F$。現把試驗電荷換成 $3q$，並移到與 $Q$ 相距 $\dfrac{r}{2}$ 的點。在新位置的電場強度及試驗電荷所受的力分別是多少？',
   r'A test charge $q$ is placed at point P, a distance $r$ from a point charge $Q$. The field strength at P is $E$ and the force on $q$ is $F$. The test charge is replaced by $3q$ and moved to a point a distance $\dfrac{r}{2}$ from $Q$. What are the field strength at the new position and the force on the test charge?',
   ('$4E$；$12F$', '$4E$; $12F$'),
   [('$12E$；$12F$', '$12E$; $12F$'), ('$2E$；$6F$', '$2E$; $6F$'), ('$4E$；$4F$', '$4E$; $4F$')], 'D',
   r'$E\propto\dfrac{1}{r^2}$，距離減半，電場變為 $4E$，與試驗電荷無關。$F=(3q)(4E)=12F$。A：誤把 $3q$ 計入電場；B：$r$ 沒有平方；C：漏了試驗電荷變為 $3q$。',
   r'$E\propto\dfrac{1}{r^2}$: halving the distance gives $4E$, independent of the test charge. $F=(3q)(4E)=12F$. A wrongly includes $3q$ in the field; B does not square $r$; C ignores the change to $3q$.')

# E-MC17 難：帶電小球在水平電場中偏側
m17, q17, th17 = 0.50e-3, 20e-9, 30.0
E17 = m17 * G * math.tan(math.radians(th17)) / q17
f17e = PIC + r'\fill[gray!40] (-0.6,2.6) rectangle (0.6,2.75); \draw (-0.6,2.6) -- (0.6,2.6);'
bx, by = 2.4 * math.sin(math.radians(th17)), 2.6 - 2.4 * math.cos(math.radians(th17))
f17e += r'\draw[dashed,gray] (0,2.6) -- (0,0.0);'
f17e += r'\draw (0,2.6) -- (%.3f,%.3f);' % (bx, by) + r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) circle (0.12);' % (bx, by)
f17e += r'\draw (0,1.9) arc[start angle=-90,end angle=%.2f,radius=0.7]; \node[font=\footnotesize] at (0.25,1.55) {$30^\circ$};' % (-90 + th17)
for yy in (0.0, 0.7, 1.4, 2.1):
    f17e += seg_arrow(-1.8, yy, 2.2, yy, opt='thin,gray')
f17e += r'\node[right] at (2.2,1.05) {$E$};' + END
mc(T, 3,
   r'一個質量為 0.50 g、帶 $+20$ nC 的細小球體用絕緣線吊起，放在一個水平的均勻電場中。球體靜止時，絕緣線與垂直線成 $30^\circ$，如圖所示。電場強度是多少？（$g=9.81$ m s$^{-2}$）',
   r'A small sphere of mass 0.50 g carrying $+20$ nC hangs from an insulating thread in a horizontal uniform electric field. In equilibrium the thread makes $30^\circ$ with the vertical, as shown. What is the electric field strength? ($g=9.81$ m s$^{-2}$)',
   '$%s$ N C$^{-1}$' % sci(E17, 3),
   ['$%s$ N C$^{-1}$' % sci(m17 * G * math.sin(math.radians(th17)) / q17, 3),
    '$%s$ N C$^{-1}$' % sci(m17 * G / math.tan(math.radians(th17)) / q17, 3),
    '$%s$ N C$^{-1}$' % sci(m17 * math.tan(math.radians(th17)) / q17, 3)], 'A',
   r'水平：$T\sin30^\circ=qE$；垂直：$T\cos30^\circ=mg$。所以 $qE=mg\tan30^\circ$，$E=\dfrac{(0.50\times10^{-3})(9.81)\tan30^\circ}{20\times10^{-9}}=%s$ N C$^{-1}$。B 用了 $\sin$；C 用了 $\dfrac{1}{\tan}$；D 漏了 $g$。' % sci(E17, 3),
   r'Horizontally $T\sin30^\circ=qE$; vertically $T\cos30^\circ=mg$. So $qE=mg\tan30^\circ$ and $E=\dfrac{(0.50\times10^{-3})(9.81)\tan30^\circ}{20\times10^{-9}}=%s$ N C$^{-1}$. B uses $\sin$; C uses $\dfrac{1}{\tan}$; D omits $g$.' % sci(E17, 3),
   fig=f17e)


# =====================================================================
#  efield：SQ
# =====================================================================
# E-SQ1 易
q1, F1 = 3.0e-9, 4.5e-5
E1 = F1 / q1
sq(T, 1,
   r'一個 $+3.0$ nC 的細小試驗電荷放在某電場中的 P 點，所受的電力為 $4.5\times10^{-5}$ N，方向向右。' + EPSTXT_ZH,
   r'A small test charge of $+3.0$ nC placed at point P in an electric field experiences an electric force of $4.5\times10^{-5}$ N to the right. ' + EPSTXT_EN,
   [P(2, 2, r'求 P 點的電場強度及方向。', r'Find the magnitude and direction of the electric field at P.',
      r'$E=\dfrac{F}{q}=\dfrac{4.5\times10^{-5}}{3.0\times10^{-9}}=%s$ N C$^{-1}$ \quad 1A\\向右 \quad 1A' % sci(E1, 2),
      r'$E=\dfrac{F}{q}=\dfrac{4.5\times10^{-5}}{3.0\times10^{-9}}=%s$ N C$^{-1}$ \quad 1A\\To the right \quad 1A' % sci(E1, 2), '1A+1A'),
    P(2, 2, r'這電場由一個點電荷 Q 產生，Q 位於 P 的正左方 0.30 m。求 Q 的電荷（包括正負號）。', r'The field is produced by a point charge Q located 0.30 m directly to the left of P. Find the charge of Q (including its sign).',
      r'$|Q|=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.30)^2(%s)$ \quad 1M\\P 點的電場背離 Q，所以 Q 帶正電：$Q=+%s$ C \quad 1A' % (sci(E1, 2), sci(4 * math.pi * EPS * 0.30 ** 2 * E1, 2)),
      r'$|Q|=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.30)^2(%s)$ \quad 1M\\The field at P points away from Q, so Q is positive: $Q=+%s$ C \quad 1A' % (sci(E1, 2), sci(4 * math.pi * EPS * 0.30 ** 2 * E1, 2)), '1M+1A'),
    P(1, 1, r'若 Q 的電荷量加倍（位置不變），P 點的電場強度變為多少？', r'If the charge of Q is doubled (position unchanged), what does the field strength at P become?',
      r'$E\propto Q$：$E^\prime=2\times%s=%s$ N C$^{-1}$ \quad 1A' % (sci(E1, 2), sci(2 * E1, 2)), r'$E\propto Q$: $E^\prime=2\times%s=%s$ N C$^{-1}$ \quad 1A' % (sci(E1, 2), sci(2 * E1, 2)), '1A')])

# E-SQ2 易：點電荷電場線圖
fR = PIC + radial(0, 0, '+', n=12, r0=0.2, r1=2.0) + pc(0, 0, '+')
_c, _s = math.cos(math.radians(15)), math.sin(math.radians(15))
fR += dot(0.75 * _c, 0.75 * _s) + r'\node at (%.3f,%.3f) {P};' % (1.05 * _c, 1.05 * _s)
_c, _s = math.cos(math.radians(165)), math.sin(math.radians(165))
fR += dot(1.5 * _c, 1.5 * _s) + r'\node at (%.3f,%.3f) {R};' % (1.8 * _c, 1.8 * _s) + END
E2 = 2.0e4
sq(T, 1,
   r'下圖顯示一個正點電荷 $+Q$ 周圍的電場線。P 點的電場強度為 $2.0\times10^{4}$ N C$^{-1}$。（電子電荷 $=-1.60\times10^{-19}$ C）',
   r'The figure shows the field lines around a positive point charge $+Q$. The field strength at P is $2.0\times10^{4}$ N C$^{-1}$. (Electron charge $=-1.60\times10^{-19}$ C)',
   [P(1, 1, r'寫出 P 點的電場方向。', r'State the direction of the field at P.',
      r'沿徑向指離 $+Q$（向右） \quad 1', r'Radially away from $+Q$ (to the right) \quad 1', '1'),
    P(2, 2, r'一粒電子放在 P。求它所受的電力的大小及方向。', r'An electron is placed at P. Find the magnitude and direction of the electric force on it.',
      r'$F=eE=(1.60\times10^{-19})(2.0\times10^{4})=%s$ N \quad 1A\\指向 $+Q$（向左） \quad 1A' % sci(E0 * E2, 2),
      r'$F=eE=(1.60\times10^{-19})(2.0\times10^{4})=%s$ N \quad 1A\\Towards $+Q$ (to the left) \quad 1A' % sci(E0 * E2, 2), '1A+1A'),
    P(1, 1, r'R 點的電場強度比 P 點的大還是小？從圖中找出理由。', r'Is the field strength at R greater or smaller than at P? Give a reason from the figure.',
      r'較小：R 附近的電場線較疏 \quad 1', r'Smaller: the field lines are farther apart near R \quad 1', '1')],
   fig=fR)

# E-SQ3 易：數據表
qs3 = [1.0, 2.0, 3.0, 4.0, 5.0]
Fs3 = [0.80, 1.60, 2.70, 3.20, 4.00]
fTb = table([(r'$q$ / nC', ['%.1f' % v for v in qs3]), (r'$F$ / $10^{-5}$ N', ['%.2f' % v for v in Fs3])], cw=1.2, hw=2.4)
E3 = 0.80e-5 / 1.0e-9
sq(T, 1,
   r'一名學生把不同電荷量 $q$ 的細小正電荷逐一放在某電場中的同一點，並量度它們所受的電力 $F$，結果如下表所示。其中一個讀數記錄錯誤。',
   r'A student places small positive charges of different charge $q$ one at a time at the same point in an electric field and measures the electric force $F$ on each. The results are shown in the table. One reading has been recorded wrongly.',
   [P(2, 2, r'找出記錄錯誤的讀數，並解釋你的答案。', r'Identify the wrong reading and explain your answer.',
      r'$q=3.0$ nC 時的 $F=2.70\times10^{-5}$ N \quad 1\\其他讀數的 $\dfrac{F}{q}$ 都相同（$F\propto q$），此讀數的 $\dfrac{F}{q}$ 不同（應為 $2.40\times10^{-5}$ N） \quad 1',
      r'$F=2.70\times10^{-5}$ N at $q=3.0$ nC \quad 1\\$\dfrac{F}{q}$ is the same for the other readings ($F\propto q$) but different for this one (it should be $2.40\times10^{-5}$ N) \quad 1', '1+1'),
    P(2, 2, r'求該點的電場強度。', r'Find the electric field strength at that point.',
      r'$E=\dfrac{F}{q}=\dfrac{0.80\times10^{-5}}{1.0\times10^{-9}}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E3, 2),
      r'$E=\dfrac{F}{q}=\dfrac{0.80\times10^{-5}}{1.0\times10^{-9}}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E3, 2), '1M+1A')],
   fig=fTb)
for qq, FF in zip(qs3, Fs3):
    if qq != 3.0:
        assert abs(FF * 1e-5 / (qq * 1e-9) - E3) < 1e-6

# E-SQ4 中：點電荷的電場及受力（改：避免與 D1-b3 的 +6.0 nC 題重複）
Q4, r4 = 5.0e-9, 0.25
E4 = Q4 / (4 * math.pi * EPS * r4 ** 2)
F4 = 3.0e-9 * E4
sq(T, 2,
   r'一個 $+5.0$ nC 的點電荷固定在 O 點。P 點與 O 相距 0.25 m。%s' % EPSTXT_ZH,
   r'A point charge of $+5.0$ nC is fixed at O. Point P is 0.25 m from O. %s' % EPSTXT_EN,
   [P(2, 3, r'計算 P 點的電場強度。', r'Calculate the electric field strength at P.',
      r'$E=\dfrac{Q}{4\pi\varepsilon_0r^2}=\dfrac{5.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.25)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sf(E4, 3),
      r'$E=\dfrac{Q}{4\pi\varepsilon_0r^2}=\dfrac{5.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.25)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sf(E4, 3), '1M+1A'),
    P(2, 2, r'一個 $-3.0$ nC 的電荷放在 P。求它所受的電力的大小及方向。', r'A charge of $-3.0$ nC is placed at P. Find the magnitude and direction of the electric force on it.',
      r'$F=qE=(3.0\times10^{-9})(%s)=%s$ N \quad 1A\\指向 O \quad 1A' % (sf(E4, 3), sci(F4, 3)),
      r'$F=qE=(3.0\times10^{-9})(%s)=%s$ N \quad 1A\\Towards O \quad 1A' % (sf(E4, 3), sci(F4, 3)), '1A+1A'),
    P(1, 1, r'在與 O 相距多遠處，電場強度是 P 點的 $\dfrac{1}{9}$？', r'At what distance from O is the field strength $\dfrac{1}{9}$ of that at P?',
      r'$E\propto\dfrac{1}{r^2}$，距離變為 3 倍：0.75 m \quad 1A', r'$E\propto\dfrac{1}{r^2}$, so the distance is tripled: 0.75 m \quad 1A', '1A')])

# E-SQ5 中：大氣中的帶電塵粒
q5, m5, E5b = 3.2e-18, 1.0e-14, 1.5e5
F5 = q5 * E5b
W5 = m5 * G
a5 = (F5 - W5) / m5
sq(T, 2,
   r'雷暴期間，雲底與地面之間有一個垂直向下的電場，強度為 $1.5\times10^{5}$ N C$^{-1}$。一粒質量為 $1.0\times10^{-14}$ kg 的塵粒帶 $-3.2\times10^{-18}$ C 的電荷。（$g=9.81$ m s$^{-2}$）',
   r'During a thunderstorm there is a vertically downward electric field of strength $1.5\times10^{5}$ N C$^{-1}$ between the cloud base and the ground. A dust particle of mass $1.0\times10^{-14}$ kg carries a charge of $-3.2\times10^{-18}$ C. ($g=9.81$ m s$^{-2}$)',
   [P(2, 2, r'求塵粒所受的電力的大小及方向。', r'Find the magnitude and direction of the electric force on the dust particle.',
      r'$F=qE=(3.2\times10^{-18})(1.5\times10^{5})=%s$ N \quad 1A\\垂直向上（負電荷，與電場相反） \quad 1A' % sci(F5, 2),
      r'$F=qE=(3.2\times10^{-18})(1.5\times10^{5})=%s$ N \quad 1A\\Vertically upwards (negative charge, opposite to the field) \quad 1A' % sci(F5, 2), '1A+1A'),
    P(1, 1, r'計算塵粒的重量。', r'Calculate the weight of the dust particle.',
      r'$W=mg=%s$ N \quad 1A' % sci(W5, 3), r'$W=mg=%s$ N \quad 1A' % sci(W5, 3), '1A'),
    P(2, 3, r'求塵粒的加速度（大小及方向）。（不計空氣阻力）', r'Find the acceleration of the dust particle (magnitude and direction). (Neglect air resistance.)',
      r'$a=\dfrac{F-W}{m}=\dfrac{%s-%s}{1.0\times10^{-14}}$ \quad 1M\\$=%s$ m s$^{-2}$，向上 \quad 1A' % (sci(F5, 2), sci(W5, 3), sf(a5, 3)),
      r'$a=\dfrac{F-W}{m}=\dfrac{%s-%s}{1.0\times10^{-14}}$ \quad 1M\\$=%s$ m s$^{-2}$, upwards \quad 1A' % (sci(F5, 2), sci(W5, 3), sf(a5, 3)), '1M+1A')])

# E-SQ6 中：E–r 線圖
Q6 = 2.0e-9
def E6(r):
    return Q6 / (4 * math.pi * EPS * r ** 2)
pts6 = []
r6a = math.sqrt(Q6 / (4 * math.pi * EPS * 1000))   # E = 1000 N C^-1 處（圖頂）
for j in range(120):
    rr = r6a + (0.5 - r6a) * j / 119
    pts6.append((rr / 0.1, E6(rr) / 200))
cur6 = r'\draw[very thick] %s;' % ' -- '.join('(%.3f,%.3f)' % p for p in pts6)
# 每大格 0.1 m × 200 N C^-1，每小格 0.05 m × 100 N C^-1
fE6 = grid_graph(5, 5, 5, 5, '$r$ / m', r'$E$ / N C$^{-1}$', [(i, sf(0.1 * i, 1)) for i in range(1, 6)], [(j, '%d' % (200 * j)) for j in range(1, 6)], cur6)
E6r = E6(0.20)
F6 = 5.0e-9 * E6(0.40)
assert 440 < E6r < 460
sq(T, 2,
   r'下圖顯示一個正點電荷周圍的電場強度 $E$ 隨距離 $r$ 的變化。%s' % EPSTXT_ZH,
   r'The graph shows how the electric field strength $E$ around a positive point charge varies with the distance $r$. %s' % EPSTXT_EN,
   [P(1, 1, r'由線圖讀出 $r=0.20$ m 時的 $E$。', r'From the graph, read $E$ at $r=0.20$ m.',
      r'$E\approx450$ N C$^{-1}$（接受 430–470） \quad 1A', r'$E\approx450$ N C$^{-1}$ (accept 430–470) \quad 1A', '1A'),
    P(2, 3, r'由此求點電荷的電荷量。', r'Hence find the magnitude of the point charge.',
      r'$Q=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.20)^2(450)$ \quad 1M\\$=%s$ C \quad 1A' % sci(4 * math.pi * EPS * 0.04 * 450, 2),
      r'$Q=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.20)^2(450)$ \quad 1M\\$=%s$ C \quad 1A' % sci(4 * math.pi * EPS * 0.04 * 450, 2), '1M+1A'),
    P(2, 3, r'一個 $+5.0$ nC 的試驗電荷放在 $r=0.40$ m 處。不用再讀線圖，求它所受的電力。', r'A test charge of $+5.0$ nC is placed at $r=0.40$ m. Without reading the graph again, find the force on it.',
      r'$E_{0.40}=\dfrac{450}{2^2}=%s$ N C$^{-1}$ \quad 1M\\$F=qE=(5.0\times10^{-9})(%s)=%s$ N \quad 1A' % (sf(450 / 4, 3), sf(450 / 4, 3), sci(5.0e-9 * 450 / 4, 2)),
      r'$E_{0.40}=\dfrac{450}{2^2}=%s$ N C$^{-1}$ \quad 1M\\$F=qE=(5.0\times10^{-9})(%s)=%s$ N \quad 1A' % (sf(450 / 4, 3), sf(450 / 4, 3), sci(5.0e-9 * 450 / 4, 2)), '1M+1A')],
   fig=fE6)

# E-SQ7 中：帶電小球在水平電場中偏側
m7, q7, E7b = 0.80e-3, 40e-9, 1.2e5
F7 = q7 * E7b
th7 = math.degrees(math.atan(F7 / (m7 * G)))
f7e = PIC + vplates(-1.8, 1.8, -0.6, 2.8, left='', right='', n=5)
f7e += r'\fill[gray!40] (-0.4,2.8) rectangle (0.4,2.95); \draw (-0.4,2.8) -- (0.4,2.8);'
f7e += r'\draw (0,2.8) -- (0,0.6); \filldraw[fill=gray!30,draw=black] (0,0.48) circle (0.12);'
f7e += r'\node[right,inner sep=3pt] at (0.12,0.48) {S};' + END
sq(T, 2,
   r'一個質量為 0.80 g、帶 $+40$ nC 的細小球體 S 用絕緣線吊在兩塊垂直金屬板之間。兩板之間開始時沒有電場，如圖所示。其後兩板連接到電源，左板帶正電，右板帶負電，令兩板之間產生 $1.2\times10^{5}$ N C$^{-1}$ 的均勻電場。（$g=9.81$ m s$^{-2}$）',
   r'A small sphere S of mass 0.80 g carrying $+40$ nC hangs from an insulating thread between two vertical metal plates. At first there is no field between the plates, as shown. The plates are then connected to a supply so that the left plate is positive and the right plate is negative, producing a uniform field of $1.2\times10^{5}$ N C$^{-1}$ between them. ($g=9.81$ m s$^{-2}$)',
   [P(1, 1, r'計算 S 所受的電力。', r'Calculate the electric force on S.',
      r'$F=qE=(40\times10^{-9})(1.2\times10^{5})=%s$ N \quad 1A' % sci(F7, 2),
      r'$F=qE=(40\times10^{-9})(1.2\times10^{5})=%s$ N \quad 1A' % sci(F7, 2), '1A'),
    P(3, 3, r'S 會向哪一方偏側？求 S 靜止時絕緣線與垂直線的夾角。', r'Towards which side does S swing? Find the angle between the thread and the vertical when S is at rest.',
      r'向右（正電荷受力沿電場方向） \quad 1\\$\tan\theta=\dfrac{qE}{mg}=\dfrac{%s}{(0.80\times10^{-3})(9.81)}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sci(F7, 2), sf(th7, 3)),
      r'To the right (the force on a positive charge is along the field) \quad 1\\$\tan\theta=\dfrac{qE}{mg}=\dfrac{%s}{(0.80\times10^{-3})(9.81)}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sci(F7, 2), sf(th7, 3)), '1+1M+1A'),
    P(1, 1, r'若改用一個帶 $-40$ nC 而質量相同的球體，結果會有甚麼不同？', r'If a sphere of the same mass carrying $-40$ nC is used instead, how will the result differ?',
      r'向左偏側，夾角相同 \quad 1', r'It swings to the left by the same angle \quad 1', '1')],
   fig=f7e)

# E-SQ8 中：電子與質子
E8b = 4.0e3
F8 = E0 * E8b
ae, ap = F8 / ME, F8 / MP
sq(T, 2,
   r'一粒電子和一粒質子先後由靜止放在同一個均勻電場中，電場強度為 $4.0\times10^{3}$ N C$^{-1}$，方向向上。（$e=1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg；質子質量 $=1.67\times10^{-27}$ kg；$g=9.81$ m s$^{-2}$）',
   r'An electron and a proton are placed in turn, at rest, in the same uniform electric field of $4.0\times10^{3}$ N C$^{-1}$ directed upwards. ($e=1.60\times10^{-19}$ C; electron mass $=9.11\times10^{-31}$ kg; proton mass $=1.67\times10^{-27}$ kg; $g=9.81$ m s$^{-2}$)',
   [P(2, 2, r'比較兩者所受電力的大小及方向。', r'Compare the magnitudes and directions of the electric forces on them.',
      r'大小相同：$F=eE=%s$ N \quad 1\\電子受力向下，質子受力向上 \quad 1' % sci(F8, 2),
      r'Same magnitude: $F=eE=%s$ N \quad 1\\The force on the electron is downwards; on the proton it is upwards \quad 1' % sci(F8, 2), '1+1'),
    P(2, 3, r'計算兩者的加速度大小。', r'Calculate the magnitudes of their accelerations.',
      r'$a_e=\dfrac{%s}{9.11\times10^{-31}}=%s$ m s$^{-2}$ \quad 1A\\$a_p=\dfrac{%s}{1.67\times10^{-27}}=%s$ m s$^{-2}$ \quad 1A' % (sci(F8, 2), sci(ae, 3), sci(F8, 2), sci(ap, 3)),
      r'$a_e=\dfrac{%s}{9.11\times10^{-31}}=%s$ m s$^{-2}$ \quad 1A\\$a_p=\dfrac{%s}{1.67\times10^{-27}}=%s$ m s$^{-2}$ \quad 1A' % (sci(F8, 2), sci(ae, 3), sci(F8, 2), sci(ap, 3)), '1A+1A'),
    P(1, 2, r'解釋為何計算時可以不計質子的重量。', r'Explain why the weight of the proton can be neglected.',
      r'質子的重量 $mg=%s$ N，遠小於電力 $%s$ N \quad 1' % (sci(MP * G, 2), sci(F8, 2)),
      r'The weight of the proton, $mg=%s$ N, is far smaller than the electric force $%s$ N \quad 1' % (sci(MP * G, 2), sci(F8, 2)), '1')])

# E-SQ9 難：兩電荷連線中點的合電場
qa, qb, d9 = 2.0e-9, 8.0e-9, 0.30
Ea = qa / (4 * math.pi * EPS * (d9 / 2) ** 2)
Eb = qb / (4 * math.pi * EPS * (d9 / 2) ** 2)
EM = Eb - Ea
FM = E0 * EM
xn9 = neutral_same(2, 8, d9)
f9 = line_charges([(0, '+', r'A\,($+2.0$ nC)', 'above'), (d9, '+', r'B\,($+8.0$ nC)', 'above')], 10, dims=[(0, d9, '0.30 m')],
                  extra=r'\fill (1.5,0) circle (1.6pt); \node[below,inner sep=3pt] at (1.5,0) {M};')
sq(T, 3,
   r'點電荷 A（$+2.0$ nC）和 B（$+8.0$ nC）相距 0.30 m，M 是 AB 的中點，如圖所示。%s' % EPSTXT_ZH,
   r'Point charges A ($+2.0$ nC) and B ($+8.0$ nC) are 0.30 m apart. M is the mid-point of AB, as shown. %s' % EPSTXT_EN,
   [P(3, 4, r'計算 M 點的電場強度，並寫出其方向。', r'Calculate the electric field strength at M and state its direction.',
      r'$E_A=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.15)^2}=%s$ N C$^{-1}$（向右），$E_B=%s$ N C$^{-1}$（向左） \quad 1M\\$E=E_B-E_A=%s$ N C$^{-1}$ \quad 1A\\方向指向 A（向左） \quad 1A' % (sf(Ea, 3), sf(Eb, 3), sf(EM, 3)),
      r'$E_A=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.15)^2}=%s$ N C$^{-1}$ (to the right), $E_B=%s$ N C$^{-1}$ (to the left) \quad 1M\\$E=E_B-E_A=%s$ N C$^{-1}$ \quad 1A\\Directed towards A (to the left) \quad 1A' % (sf(Ea, 3), sf(Eb, 3), sf(EM, 3)), '1M+1A+1A'),
    P(2, 2, r'一粒電子放在 M。求它所受電力的大小及方向。（$e=1.60\times10^{-19}$ C）', r'An electron is placed at M. Find the magnitude and direction of the electric force on it. ($e=1.60\times10^{-19}$ C)',
      r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\指向 B（向右） \quad 1A' % (sf(EM, 3), sci(FM, 3)),
      r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\Towards B (to the right) \quad 1A' % (sf(EM, 3), sci(FM, 3)), '1A+1A'),
    P(2, 3, r'在 AB 上哪一點的電場為零？求該點與 A 的距離。', r'At which point on AB is the field zero? Find its distance from A.',
      r'$\dfrac{2.0}{x^2}=\dfrac{8.0}{(0.30-x)^2}$ \quad 1M\\$x=%s$ m（在 A 與 M 之間） \quad 1A' % sf(xn9, 2),
      r'$\dfrac{2.0}{x^2}=\dfrac{8.0}{(0.30-x)^2}$ \quad 1M\\$x=%s$ m (between A and M) \quad 1A' % sf(xn9, 2), '1M+1A')],
   fig=f9)

# E-SQ10 難：垂直電場中的懸掛小球（張力）
m10, q10, T10 = 2.0e-3, 50e-9, 0.0146
W10 = m10 * G
E10 = (W10 - T10) / q10
f10e = PIC + hplates(-1.8, 1.8, 2.8, -0.6, top='', bot='', n=6)
f10e += r'\draw (0,2.8) -- (0,0.9); \filldraw[fill=gray!30,draw=black] (0,0.78) circle (0.12);'
for xx in (-1.3, -0.65, 0.65, 1.3):
    f10e += seg_arrow(xx, 2.75, xx, -0.55, opt='thin')
f10e += r'\node[right,inner sep=3pt] at (1.45,1.1) {$E$};' + END
sq(T, 3,
   r'一個質量為 2.0 g、帶 $-50$ nC 的細小球體用絕緣線吊在兩塊水平金屬板之間。兩板之間有一個垂直向下的均勻電場 $E$，如圖所示。此時絕緣線的張力為 0.0146 N。（$g=9.81$ m s$^{-2}$）',
   r'A small sphere of mass 2.0 g carrying $-50$ nC hangs from an insulating thread between two horizontal metal plates. There is a vertically downward uniform field $E$ between the plates, as shown. The tension in the thread is now 0.0146 N. ($g=9.81$ m s$^{-2}$)',
   [P(1, 1, r'球體所受的電力指向哪一方？', r'In which direction is the electric force on the sphere?',
      r'向上（負電荷受力與電場相反） \quad 1', r'Upwards (the force on a negative charge is opposite to the field) \quad 1', '1'),
    P(2, 3, r'計算 $E$。', r'Calculate $E$.',
      r'$T+qE=mg$：$qE=(2.0\times10^{-3})(9.81)-0.0146=%s$ N \quad 1M\\$E=\dfrac{%s}{50\times10^{-9}}=%s$ N C$^{-1}$ \quad 1A' % (sci(W10 - T10, 3), sci(W10 - T10, 3), sci(E10, 3)),
      r'$T+qE=mg$: $qE=(2.0\times10^{-3})(9.81)-0.0146=%s$ N \quad 1M\\$E=\dfrac{%s}{50\times10^{-9}}=%s$ N C$^{-1}$ \quad 1A' % (sci(W10 - T10, 3), sci(W10 - T10, 3), sci(E10, 3)), '1M+1A'),
    P(2, 3, r'電場要增至多少，絕緣線才剛好變得鬆弛（張力為零）？', r'To what value must the field be increased for the thread to just become slack (zero tension)?',
      r'$qE^\prime=mg$ \quad 1M\\$E^\prime=\dfrac{(2.0\times10^{-3})(9.81)}{50\times10^{-9}}=%s$ N C$^{-1}$ \quad 1A' % sci(W10 / q10, 3),
      r'$qE^\prime=mg$ \quad 1M\\$E^\prime=\dfrac{(2.0\times10^{-3})(9.81)}{50\times10^{-9}}=%s$ N C$^{-1}$ \quad 1A' % sci(W10 / q10, 3), '1M+1A'),
    P(1, 2, r'若把 (b) 中的電場方向反轉（大小不變），張力變為多少？', r'If the field in (b) is reversed (same magnitude), what does the tension become?',
      r'$T=mg+qE=%s$ N \quad 1A' % sf(W10 + q10 * E10, 3), r'$T=mg+qE=%s$ N \quad 1A' % sf(W10 + q10 * E10, 3), '1A')],
   fig=f10e)


# =====================================================================
#  efield：S（短計算）
# =====================================================================
# E-S1 易
s(T, 1, 2, 2,
  r'一顆帶 $-4.8\times10^{-19}$ C 電荷的油滴在某電場中的一點，所受的電力為 $2.4\times10^{-14}$ N，方向垂直向上。求該點的電場強度及方向。',
  r'An oil drop carrying a charge of $-4.8\times10^{-19}$ C at a point in an electric field experiences an electric force of $2.4\times10^{-14}$ N vertically upwards. Find the magnitude and direction of the electric field at that point.',
  r'$E=\dfrac{F}{q}=\dfrac{2.4\times10^{-14}}{4.8\times10^{-19}}=%s$ N C$^{-1}$ \quad 1A\\垂直向下（負電荷受力與電場相反） \quad 1A' % sci(2.4e-14 / 4.8e-19, 2),
  r'$E=\dfrac{F}{q}=\dfrac{2.4\times10^{-14}}{4.8\times10^{-19}}=%s$ N C$^{-1}$ \quad 1A\\Vertically downwards (the force on a negative charge is opposite to the field) \quad 1A' % sci(2.4e-14 / 4.8e-19, 2))

# E-S2 易
Fa = 2 * E0 * 4.0e5
s(T, 1, 2, 2,
  r'一粒 $\alpha$ 粒子（電荷 $+2e$）在一個強度為 $4.0\times10^{5}$ N C$^{-1}$ 的電場中。求它所受的電力。（$e=1.60\times10^{-19}$ C）',
  r'An $\alpha$ particle (charge $+2e$) is in an electric field of strength $4.0\times10^{5}$ N C$^{-1}$. Find the electric force on it. ($e=1.60\times10^{-19}$ C)',
  r'$q=2(1.60\times10^{-19})=3.20\times10^{-19}$ C \quad 1M\\$F=qE=%s$ N \quad 1A' % sci(Fa, 3),
  r'$q=2(1.60\times10^{-19})=3.20\times10^{-19}$ C \quad 1M\\$F=qE=%s$ N \quad 1A' % sci(Fa, 3))

# E-S3 中
E3s = 8.0e-9 / (4 * math.pi * EPS * 0.25 ** 2)
s(T, 2, 2, 3,
  r'求與一個 $-8.0$ nC 點電荷相距 0.25 m 處的電場強度，並寫出其方向。%s' % EPSTXT_ZH,
  r'Find the electric field strength at a distance of 0.25 m from a point charge of $-8.0$ nC, and state its direction. %s' % EPSTXT_EN,
  r'$E=\dfrac{8.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.25)^2}=%s$ N C$^{-1}$ \quad 1A\\方向沿徑向指向該電荷 \quad 1A' % sci(E3s, 3),
  r'$E=\dfrac{8.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.25)^2}=%s$ N C$^{-1}$ \quad 1A\\Directed radially towards the charge \quad 1A' % sci(E3s, 3))

# E-S4 中
E4s = 3.0e-9 / (4 * math.pi * EPS * 0.020 ** 2)
F4s = E0 * E4s
s(T, 2, 3, 3,
  r'一粒電子與一個 $+3.0$ nC 的點電荷相距 2.0 cm。求電子所在位置的電場強度，以及電子所受的電力。%s（$e=1.60\times10^{-19}$ C）' % EPSTXT_ZH,
  r'An electron is 2.0 cm from a point charge of $+3.0$ nC. Find the electric field strength at the position of the electron and the electric force on the electron. %s ($e=1.60\times10^{-19}$ C)' % EPSTXT_EN,
  r'$E=\dfrac{3.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.020)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A\\$F=eE=%s$ N，指向點電荷 \quad 1A' % (sci(E4s, 3), sci(F4s, 3)),
  r'$E=\dfrac{3.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.020)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A\\$F=eE=%s$ N, towards the point charge \quad 1A' % (sci(E4s, 3), sci(F4s, 3)))

# E-S5 中
r5 = math.sqrt(12e-9 / (4 * math.pi * EPS * 3.0e3))
s(T, 2, 2, 3,
  r'在與一個 $+12$ nC 點電荷相距多遠處，電場強度為 $3.0\times10^{3}$ N C$^{-1}$？%s' % EPSTXT_ZH,
  r'At what distance from a point charge of $+12$ nC is the electric field strength $3.0\times10^{3}$ N C$^{-1}$? %s' % EPSTXT_EN,
  r'$3.0\times10^{3}=\dfrac{12\times10^{-9}}{4\pi(8.85\times10^{-12})r^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r5, 3),
  r'$3.0\times10^{3}=\dfrac{12\times10^{-9}}{4\pi(8.85\times10^{-12})r^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r5, 3))

# E-S6 難：電子在均勻電場中加速
E6s, v6 = 1.2e4, 1.0e6
a6 = E0 * E6s / ME
t6 = v6 / a6
s(T, 3, 3, 4,
  r'一粒電子在一個強度為 $1.2\times10^{4}$ N C$^{-1}$ 的均勻電場中由靜止釋放。求電子的加速度，以及它的速率達到 $1.0\times10^{6}$ m s$^{-1}$ 所需的時間。（$e=1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg；不計重力）',
  r'An electron is released from rest in a uniform electric field of strength $1.2\times10^{4}$ N C$^{-1}$. Find its acceleration and the time it takes to reach a speed of $1.0\times10^{6}$ m s$^{-1}$. (Electron charge $=1.60\times10^{-19}$ C in magnitude; electron mass $=9.11\times10^{-31}$ kg; neglect gravity.)',
  r'$F=eE=(1.60\times10^{-19})(1.2\times10^{4})=%s$ N \quad 1M\\$a=\dfrac{F}{m}=%s$ m s$^{-2}$ \quad 1A\\$t=\dfrac{v}{a}=%s$ s \quad 1A' % (sci(E0 * E6s, 3), sci(a6, 3), sci(t6, 3)),
  r'$F=eE=(1.60\times10^{-19})(1.2\times10^{4})=%s$ N \quad 1M\\$a=\dfrac{F}{m}=%s$ m s$^{-2}$ \quad 1A\\$t=\dfrac{v}{a}=%s$ s \quad 1A' % (sci(E0 * E6s, 3), sci(a6, 3), sci(t6, 3)))

# E-S7 難：塵粒浮起所需的電子數目
m7s, E7s = 1.0e-12, 150.0
q7s = m7s * G / E7s
n7 = q7s / E0
s(T, 3, 3, 4,
  r'在晴朗天氣下，地面附近的大氣電場強度約為 150 N C$^{-1}$，方向垂直向下。一粒質量為 $1.0\times10^{-12}$ kg 的塵粒要在這電場中浮着不動，它須帶多少個多餘的電子？（$e=1.60\times10^{-19}$ C；$g=9.81$ m s$^{-2}$）',
  r'In fine weather, the atmospheric electric field near the ground is about 150 N C$^{-1}$, directed vertically downwards. How many excess electrons must a dust grain of mass $1.0\times10^{-12}$ kg carry in order to stay suspended in this field? ($e=1.60\times10^{-19}$ C; $g=9.81$ m s$^{-2}$)',
  r'電力須向上，而電場向下，所以塵粒帶負電 \quad 1\\$qE=mg$，$q=\dfrac{(1.0\times10^{-12})(9.81)}{150}=%s$ C \quad 1M\\電子數目 $=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(q7s, 3), sci(q7s, 3), sci(n7, 3)),
  r'The force must be upwards while the field is downwards, so the grain is negative \quad 1\\$qE=mg$, $q=\dfrac{(1.0\times10^{-12})(9.81)}{150}=%s$ C \quad 1M\\Number of electrons $=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(q7s, 3), sci(q7s, 3), sci(n7, 3)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
            assert q['answer'] in 'ABCD'
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, q['zh'][:30]
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '上題' not in q[k] and 'previous question' not in q[k]
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('lines', 'MC'): 33, ('lines', 'SQ'): 20, ('lines', 'S'): 13,
                           ('efield', 'MC'): 17, ('efield', 'SQ'): 10, ('efield', 'S'): 7}), cnt
    d = Counter(q['diff'] for q in Q)
    assert len(Q) == 100
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    return d, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_selfcheck()
