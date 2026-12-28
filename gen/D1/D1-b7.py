# D1 新題 批次 D1-b7：電場線、均勻電場、多個電荷的合力（綜合題及難題：油滴平衡、E–r 圖像、逆向推算）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次無溫度計／燈泡圖）

TOPICS = {
    'lines': {'zh': '電場線', 'en': 'Electric field lines'},
    'uniform': {'zh': '均勻電場', 'en': 'Uniform electric fields'},
    'multi': {'zh': '多個電荷的合力', 'en': 'Net force from several charges'},
}

# ---------------- 常數 ----------------
EPS0 = 8.85e-12
K = 1 / (4 * math.pi * EPS0)
QE = 1.60e-19
ME = 9.11e-31
MP = 1.67e-27
G = 9.81
EPSZ = r'（$\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$）'
EPSE = r'($\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$)'
NC = r'N C$^{-1}$'
MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
COUL = r'$F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0r^2}$'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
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
    """科學記數 a\\times10^{b}（不含 $），尾數四捨五入。"""
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x)) / Decimal(10) ** e
    mq = m.quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(mq) >= 10:
        e += 1
        m = Decimal(repr(x)) / Decimal(10) ** e
        mq = m.quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (str(mq), e)


def nm(x, n=3):
    """一般數值：0.001 ≤ |x| < 10000 用小數，否則科學記數（不含 $）。"""
    if x != 0 and (abs(x) < 1e-3 or abs(x) >= 1e4):
        return sci(x, n)
    return sf(x, n)


def dg(x):
    return str(Decimal(repr(float('%.10g' % x))).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


VAL = []


def chk(got, exp):
    VAL.append((got, exp))


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'


def chg(x, y, s, lab=None, pos='above', r=0.17):
    """點電荷：s '+', '-'；白底黑線。"""
    t = r'\filldraw[fill=white,draw=black,thick] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    a = r * 0.55
    if s == '+':
        t += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - a, y, x + a, y, x, y - a, x, y + a)
    elif s == '-':
        t += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - a, y, x + a, y)
    if lab:
        dx, dy = {'above': (0, 1), 'below': (0, -1), 'left': (-1, 0), 'right': (1, 0), 'above right': (0.7, 0.7),
                  'above left': (-0.7, 0.7), 'below right': (0.7, -0.7), 'below left': (-0.7, -0.7)}[pos]
        t += r'\node[%s,inner sep=1.5pt,fill=white,outer sep=1.5pt] at (%.3f,%.3f) {%s};' % (pos, x + dx * r, y + dy * r, lab)
    return t


def dot(x, y, lab=None, pos='above'):
    t = r'\fill (%.3f,%.3f) circle (1.6pt);' % (x, y)
    if lab:
        t += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return t


def dim(x0, x1, y, lab, pos='below', tick=0.12):
    t = r'\draw[<->,thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y, x1, y)
    t += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y - tick, x0, y + tick, x1, y - tick, x1, y + tick)
    t += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, (x0 + x1) / 2, y, lab)
    return t


def vdim(x, y0, y1, lab, pos='right', tick=0.12):
    t = r'\draw[<->,thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y0, x, y1)
    t += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - tick, y0, x + tick, y0, x - tick, y1, x + tick, y1)
    t += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, (y0 + y1) / 2, lab)
    return t


def arr(x, y, ang, L=0.9, lab=None, pos=None, style='->,very thick'):
    dx, dy = L * math.cos(math.radians(ang)), L * math.sin(math.radians(ang))
    t = r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (style, x, y, x + dx, y + dy)
    if lab:
        if pos is None:
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            pos = ('right' if c > 0.4 else 'left' if c < -0.4 else '') + ('' if abs(s) < 0.4 else (' ' if abs(c) > 0.4 else '')) + ('above' if s > 0.4 else 'below' if s < -0.4 else '')
            pos = pos.strip()
            parts = pos.split()
            if len(parts) == 2:
                pos = parts[1] + ' ' + parts[0]
        t += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x + dx, y + dy, lab)
    return t


def mid_arrow(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def hplates(x0, x1, ytop, ybot, top='+', bot='-', th=0.1, n=6, labs=None):
    t = r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0, ytop, x1, ytop + th)
    t += r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0, ybot - th, x1, ybot)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        if top:
            t += r'\node[above,inner sep=1pt] at (%.3f,%.3f) {$%s$};' % (x, ytop + th, top)
        if bot:
            t += r'\node[below,inner sep=1pt] at (%.3f,%.3f) {$%s$};' % (x, ybot - th, bot)
    if labs:
        t += r'\node[right] at (%.3f,%.3f) {%s};' % (x1 + 0.05, ytop + th / 2, labs[0])
        t += r'\node[right] at (%.3f,%.3f) {%s};' % (x1 + 0.05, ybot - th / 2, labs[1])
    return t


def vplates(xl, xr, y0, y1, left='+', right='-', th=0.1, n=5, labs=None):
    t = r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xl - th, y0, xl, y1)
    t += r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xr, y0, xr + th, y1)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        if left:
            t += r'\node[left,inner sep=1pt] at (%.3f,%.3f) {$%s$};' % (xl - th, y, left)
        if right:
            t += r'\node[right,inner sep=1pt] at (%.3f,%.3f) {$%s$};' % (xr + th, y, right)
    if labs:
        t += r'\node[above] at (%.3f,%.3f) {%s};' % (xl - th / 2, y1, labs[0])
        t += r'\node[above] at (%.3f,%.3f) {%s};' % (xr + th / 2, y1, labs[1])
    return t


def axes(w, h, xl, yl, yneg=0.0, o=True):
    t = r'\draw[->,thin] (0,0) -- (%.3f,0) node[right] {%s};' % (w, xl)
    t += r'\draw[->,thin] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (-yneg, h, yl)
    if o:
        t += r'\node[below left,inner sep=2pt] at (0,0) {0};'
    return t


def curve(fn, x0, x1, n=80, ylim=(-9, 9), style='thick'):
    segs, cur = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        y = fn(x)
        if ylim[0] <= y <= ylim[1]:
            cur.append((x, y))
        else:
            if len(cur) > 1:
                segs.append(cur)
            cur = []
    if len(cur) > 1:
        segs.append(cur)
    return ''.join(r'\draw[%s] %s;' % (style, ' -- '.join('(%.3f,%.3f)' % p for p in s)) for s in segs)


# ---- 電場線追蹤（取自 D1 題圖工具，改為黑色） ----
def efield(charges, x, y):
    ex = ey = 0.0
    for (cx, cy, q) in charges:
        dx, dy = x - cx, y - cy
        r2 = dx * dx + dy * dy
        if r2 < 1e-9:
            continue
        r3 = r2 ** 1.5
        ex += q * dx / r3
        ey += q * dy / r3
    return ex, ey


def trace(charges, x, y, sgn=1, box=(-3, 3, -2, 2), stop_r=0.17, h=0.02, nmax=1500):
    pts = [(x, y)]
    for _ in range(nmax):
        def f(px, py):
            ex, ey = efield(charges, px, py)
            m = math.hypot(ex, ey) or 1e-12
            return sgn * ex / m, sgn * ey / m
        k1 = f(x, y); k2 = f(x + h / 2 * k1[0], y + h / 2 * k1[1])
        k3 = f(x + h / 2 * k2[0], y + h / 2 * k2[1]); k4 = f(x + h * k3[0], y + h * k3[1])
        x += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]); y += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        pts.append((x, y))
        if not (box[0] <= x <= box[1] and box[2] <= y <= box[3]):
            return pts, 'out'
        for (cx, cy, q) in charges:
            if q * sgn < 0 and math.hypot(x - cx, y - cy) < stop_r:
                return pts, 'hit'
    return pts, 'max'


def clean(pts, step=0.08):
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= step:
            out.append(p)
    if math.hypot(pts[-1][0] - out[-1][0], pts[-1][1] - out[-1][1]) > 0.02:
        out.append(pts[-1])
    elif len(out) > 1:
        out[-1] = pts[-1]
    return out


def fline(pts, pos=0.5, style='thick'):
    c = clean(pts)
    t = r'\draw[%s] plot[smooth] coordinates {%s};' % (style, ' '.join('(%.3f,%.3f)' % p for p in c))
    if len(pts) > 3:
        L = [0.0]
        for i in range(1, len(pts)):
            L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        target = L[-1] * pos
        i = next(k for k in range(len(L)) if L[k] >= target)
        i = min(max(i, 1), len(pts) - 1)
        j = i
        while j < len(pts) - 1 and L[j] - L[i - 1] < 0.06:
            j += 1
        a, b = pts[i - 1], pts[j]
        t += r'\draw[-{Stealth[length=2.2mm]},%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (style, a[0], a[1], b[0], b[1])
    return t


def field_lines(charges, k=4, vis=(-3, 3, -2, 2), big=(-9, 9, -8, 8), r0=0.17, off=0.5):
    """在大範圍追蹤，畫圖時裁剪到 vis；每單位電荷 k 條線。"""
    def inside(p):
        return vis[0] <= p[0] <= vis[1] and vis[2] <= p[1] <= vis[3]
    lines = []
    for (cx, cy, q) in charges:
        n = max(2, int(round(k * abs(q))))
        sgn = 1 if q > 0 else -1
        for i in range(n):
            a = 2 * math.pi * (i + off) / n
            pts, why = trace(charges, cx + r0 * math.cos(a), cy + r0 * math.sin(a), sgn, big, r0, h=0.03, nmax=3000)
            if why == 'max':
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
        if len(run) < 4:
            continue
        t = fline(run, 0.5)
        arrows += t[t.index(r'\draw[-{'):]
    return (r'\begin{scope}\clip (%.3f,%.3f) rectangle (%.3f,%.3f);' % (vis[0], vis[2], vis[1], vis[3]) + body +
            r'\end{scope}' + arrows)


def E_dir(charges, x, y):
    ex, ey = efield(charges, x, y)
    return math.degrees(math.atan2(ey, ex))


def table(rows, hw=2.6, cw=1.35, rh=0.62):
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


def F2(fz, fe=None):
    """fz/fe 為字串或 L->字串的函數。"""
    if callable(fz):
        return {'fig_zh': fz('zh'), 'fig_en': fz('en')}
    if fe is None:
        return {'fig': fz}
    return {'fig_zh': fz, 'fig_en': fe}


# ---------------- 題目 helper ----------------
Q = []
CHECK = []
_rng = random.Random(20261228)
_LET = list('AAAAAAAAAAAABBBBBBBBBBBBCCCCCCCCCCCCDDDDDDDDDDDD')
_rng.shuffle(_LET)


def _next_letter():
    return _LET.pop(0)


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """wrong：三個錯誤選項；letter=None 時自動分配答案位置。"""
    if letter is None:
        letter = _next_letter()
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


def mclab(topic, diff, zh, en, letter, why_zh, why_en, **kw):
    """選項就是圖中標籤 A–D（箭咀、點）。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'opts': ['A', 'B', 'C', 'D'], 'why_zh': why_zh, 'why_en': why_en}
    d.update(kw)
    Q.append(d)
    return d


STM = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
       '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
       '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}


def mcs(topic, diff, zh, en, ans, wrong, why_zh, why_en, letter=None, **kw):
    """判斷題：ans 正確組合（如 '12'），wrong 三個錯誤組合。"""
    return mc(topic, diff, zh, en, STM[ans], [STM[w] for w in wrong], why_zh, why_en, letter, **kw)


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(topic, diff, marks, lines, zh, en, az, ae, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    d.update(kw)
    Q.append(d)
    return d


def stmt(z, e):
    """題幹後加 (1)(2)(3) 句子。z, e 為三句的 list。"""
    return (r'\par (1) %s\par (2) %s\par (3) %s' % tuple(z), r'\par (1) %s\par (2) %s\par (3) %s' % tuple(e))


# =====================================================================
# 圖件（電場線）
# =====================================================================
def fig_converge():
    b = PIC
    cs = [-2.0, -1.0, 0, 1.0, 2.0]
    f = lambda c, x: c * (1 - 0.12 * x)
    for c in cs:
        pts = [(x / 10, f(c, x / 10)) for x in range(0, 51)]
        b += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % p for p in pts)
        xm = 2.0
        b += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (xm - 0.1, f(c, xm - 0.1), xm + 0.05, f(c, xm + 0.05))
    for lab, x in (('P', 0.7), ('Q', 2.9), ('R', 4.4)):
        y = 0.5 * (1 - 0.12 * x)
        b += dot(x, y)
        b += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (x + 0.2, y, lab)
    return b + END


def fig_curve_arrows(labs):
    """一條彎曲電場線，P 在頂點；labs = (右, 上, 左, 下) 的標籤。"""
    b = PIC
    R = 3.0
    pts = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a)) - R) for a in range(150, 29, -2)]
    b += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % p for p in pts)
    for a0 in (128, 52):
        p1 = (R * math.cos(math.radians(a0)), R * math.sin(math.radians(a0)) - R)
        p2 = (R * math.cos(math.radians(a0 - 2)), R * math.sin(math.radians(a0 - 2)) - R)
        b += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (p1 + p2)
    b += dot(0, 0)
    b += r'\node[inner sep=1pt] at (-0.28,-0.3) {P};'
    for ang, lab in zip((0, 90, 180, 270), labs):
        b += arr(0, 0, ang, 0.85, lab, style='->,thick,densely dashed')
    return b + END


def fig_two(charges, labs, k=4, vis=(-3, 3, -2, 2), extra='', off=0.5):
    b = PIC + field_lines(charges, k=k, vis=vis, off=off)
    for (x, y, q), (lab, pos) in zip(charges, labs):
        b += chg(x, y, '+' if q > 0 else '-', lab, pos)
    return b + extra + END


def fig_pear(pts):
    """帶電梨形導體；pts=[(標籤, x, y, pos)]。"""
    b = PIC
    b += (r'\filldraw[fill=gray!15,draw=black,thick] (2.6,0) .. controls (1.8,0.22) and (1.0,0.95) .. (0,0.95) '
          r'arc[start angle=90,end angle=270,radius=0.95] .. controls (1.0,-0.95) and (1.8,-0.22) .. (2.6,0) -- cycle;')
    for (x, y) in ((-0.65, 0.45), (-0.65, -0.45), (0.0, 0.7), (0.0, -0.7), (1.1, 0.48), (1.1, -0.48), (2.2, 0.0), (1.85, 0.12), (1.85, -0.12), (-0.78, 0)):
        b += r'\node[inner sep=0pt,font=\scriptsize] at (%.2f,%.2f) {$+$};' % (x, y)
    for lab, x, y, pos in pts:
        b += dot(x, y, lab, pos)
    return b + END


def fig_line(items, dims=(), w=None, extra=''):
    """直線上的點電荷：items=[(x, '+'/'-'/'.', 標籤, pos)]，dims=[(x0,x1,文字)]。"""
    xs = [it[0] for it in items]
    x0, x1 = min(xs) - 0.8, max(xs) + 0.8
    b = PIC + r'\draw[thin] (%.2f,0) -- (%.2f,0);' % (x0, x1)
    for x, s, lab, pos in items:
        if s in '+-':
            b += chg(x, 0, s, lab, pos)
        elif s == '?':
            b += r'\filldraw[fill=white,draw=black,thick] (%.3f,0) circle (0.17); \node[font=\footnotesize] at (%.3f,0) {?};' % (x, x)
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, 0.17 if pos == 'above' else -0.17, lab)
        else:
            b += dot(x, 0, lab, pos)
    for i, (a, c, lab) in enumerate(dims):
        b += dim(a, c, -0.75, lab)
    return b + extra + END


def fig_Ex(Lm, sx, sy, fn, xt, yl, q2lab, ylim=2.2):
    """E–x（或 F–x）線圖：兩電荷在 x=0 及 x=Lm（米），fn(x) 為物理值，乘 sy 為圖中 y。xt: 刻度（米）。"""
    W = Lm * sx
    b = PIC + r'\draw[->,thin] (0,0) -- (%.2f,0) node[right] {$x$ / m};' % (W + 0.6)
    b += r'\draw[->,thin] (0,%.2f) -- (0,%.2f) node[above] {%s};' % (-ylim - 0.2, ylim + 0.2, yl)
    b += r'\draw[thin,dashed] (%.2f,%.2f) -- (%.2f,%.2f) node[above] {%s};' % (W, -ylim - 0.1, W, ylim + 0.1, q2lab)
    for t in xt:
        b += r'\draw (%.3f,-0.06) -- (%.3f,0.06);' % (t * sx, t * sx)
        if fn(t) > 0:
            b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,-0.04) {%s};' % (t * sx, '%.2f' % t)
        else:
            b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,0.04) {%s};' % (t * sx, '%.2f' % t)
    b += r'\begin{scope}\clip (0.02,%.2f) rectangle (%.2f,%.2f);' % (-ylim, W - 0.02, ylim)
    b += curve(lambda X: fn(X / sx) * sy, 0.02 * W, 0.98 * W, n=300, ylim=(-ylim - 1, ylim + 1))
    b += r'\end{scope}'
    b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    return b + END


# =====================================================================
# 課題一：電場線（lines）MC 17
# =====================================================================
T = 'lines'

# L1 易：負點電荷的電場線
mc(T, 1, r'下列哪一項最能描述一個孤立負點電荷周圍的電場線？',
   r'Which of the following best describes the electric field lines around an isolated negative point charge?',
   ('由四方八面沿直線指向電荷', 'Straight lines pointing towards the charge from all directions'),
   [('由電荷沿直線向外指', 'Straight lines pointing away from the charge'),
    ('以電荷為圓心的同心圓', 'Concentric circles centred on the charge'),
    ('由電荷向外伸出的曲線', 'Curved lines leaving the charge')],
   r'電場線的方向是正電荷所受力的方向。正電荷被負電荷吸引，所以電場線沿徑向指向負電荷。「向外指」是正電荷的情況；點電荷的電場線是直線，不是圓或曲線。',
   r'The direction of a field line is the direction of the force on a positive charge. A positive charge is attracted by the negative charge, so the lines point radially towards it. "Pointing away" is for a positive charge; the lines of a point charge are straight, not circles or curves.')

# L2 易：電場線疏密
mc(T, 1, r'下圖顯示某區域內的電場線。P、Q 和 R 是區域內的三點。下列哪一項正確比較三點的電場強度？',
   r'The figure shows the electric field lines in a region. P, Q and R are three points in the region. Which of the following correctly compares the electric field strengths at the three points?',
   r'$E_R>E_Q>E_P$', [r'$E_P>E_Q>E_R$', r'$E_P=E_Q=E_R$', r'$E_Q>E_R>E_P$'],
   r'電場線越密，電場越強。電場線向右逐漸靠攏，R 處最密，P 處最疏，所以 $E_R>E_Q>E_P$。電場線的方向（向右）不代表電場向右減弱；只有在電場線平行而等距時三點的電場才相等。',
   r'The closer the field lines, the stronger the field. The lines converge towards the right, so they are closest at R and farthest apart at P: $E_R>E_Q>E_P$. The direction of the lines (to the right) does not mean the field weakens to the right; the fields would be equal only if the lines were parallel and equally spaced.',
   fig=fig_converge())

# L3 易：電場線數目與電荷量
qx, nx, ny = 2.0, 6, 18
qy = qx * ny / nx
mc(T, 1, r'在一幅電場線圖中，由點電荷 X（$+%s$ nC）出發的電場線有 %d 條，而終止於另一點電荷 Y 的電場線有 %d 條。圖中每單位電荷量所畫的電場線數目相同。Y 所帶的電荷是多少？' % (sf(qx, 2), nx, ny),
   r'In an electric field line diagram, %d field lines leave point charge X ($+%s$ nC) and %d field lines end on another point charge Y. The same number of lines is drawn per unit charge. What is the charge on Y?' % (nx, sf(qx, 2), ny),
   r'$-%s$ nC' % sf(qy, 2), [r'$+%s$ nC' % sf(qy, 2), r'$-%s$ nC' % sf(qx * nx / ny, 2), r'$+%s$ nC' % sf(qx * nx / ny, 2)],
   r'電場線終止於 Y，所以 Y 帶負電。電場線數目與電荷量成正比：$|Q_Y|=2.0\times\dfrac{18}{6}=%s$ nC。正號忽略了電場線「終止」的意思；$0.67$ nC 是把比例倒轉了。' % sf(qy, 2),
   r'The lines end on Y, so Y is negative. The number of lines is proportional to the charge: $|Q_Y|=2.0\times\dfrac{18}{6}=%s$ nC. The positive answers ignore that the lines end on Y; $0.67$ nC inverts the ratio.' % sf(qy, 2))

# L4 易：正電荷在彎曲電場線上受力方向（切線）
mclab(T, 1, r'圖中顯示一條彎曲的電場線，P 是電場線上的一點。一個細小的正電荷放在 P。哪一個箭咀最能表示該電荷所受電力的方向？',
      r'The figure shows a curved electric field line. P is a point on the line. A small positive charge is placed at P. Which arrow best shows the direction of the electric force on the charge?',
      'C', r'正電荷所受電力的方向就是該點電場的方向，即電場線在 P 的切線方向，並跟隨電場線的箭咀（向右），即 C。A 是負電荷所受力的方向；B 和 D 垂直於電場線，不是電場方向。',
      r'The force on a positive charge is in the direction of the field at that point, i.e. along the tangent to the field line at P, following the arrow of the line (to the right): C. A would be the force on a negative charge; B and D are perpendicular to the line and are not along the field.',
      fig=fig_curve_arrows(('C', 'B', 'A', 'D')))

# L5 易：平行板電場線判斷
z, e = stmt(['兩板之間（遠離板邊）的電場線互相平行而且等距。', '電場線與金屬板表面成直角。', '電場線由負極板出發，終止於正極板。'],
            ['Between the plates (away from the edges) the field lines are parallel and equally spaced.', 'The field lines meet the surfaces of the plates at right angles.', 'The field lines start from the negative plate and end on the positive plate.'])
mcs(T, 1, r'兩塊平行金屬板連接到 E.H.T. 電源的兩極。以下哪些有關兩板之間電場線的陳述是正確的？' + z,
    r'Two parallel metal plates are connected to the terminals of an E.H.T. supply. Which of the following statements about the field lines between the plates are correct?' + e,
    '12', ['123', '13', '23'],
    r'(1) 正確：兩板之間是均勻電場。(2) 正確：電場線總是垂直於導體表面。(3) 錯誤：電場線由正極板出發，終止於負極板。',
    r'(1) Correct: the field between the plates is uniform. (2) Correct: field lines always meet a conductor surface at right angles. (3) Wrong: the lines start from the positive plate and end on the negative plate.')

# L6 中：兩同號電荷的中性點
q1, q2, d = 4.0, 9.0, 0.50
x = d * math.sqrt(q1) / (math.sqrt(q1) + math.sqrt(q2))
xw = d * q1 / (q1 + q2)
chk(x, 0.20)
mc(T, 2, r'點電荷 $+4.0$ nC 和 $+9.0$ nC 相距 0.50 m。兩者連線上的中性點與 $+4.0$ nC 的距離是多少？',
   r'Point charges $+4.0$ nC and $+9.0$ nC are 0.50 m apart. How far is the neutral point on the line joining them from the $+4.0$ nC charge?',
   '%s m' % sf(x, 2), ['%s m' % sf(d - x, 2), '%s m' % sf(xw, 2), '0.25 m'],
   r'在中性點，$\dfrac{4.0}{x^2}=\dfrac{9.0}{(0.50-x)^2}$，即 $\dfrac{0.50-x}{x}=\dfrac{3}{2}$，$x=%s$ m。0.30 m 是與 $+9.0$ nC 的距離；0.15 m 是漏了開方（直接用 4 : 9）；0.25 m 是中點，只適用於兩電荷相等的情況。' % sf(x, 2),
   r'At the neutral point $\dfrac{4.0}{x^2}=\dfrac{9.0}{(0.50-x)^2}$, so $\dfrac{0.50-x}{x}=\dfrac{3}{2}$ and $x=%s$ m. 0.30 m is the distance from the $+9.0$ nC charge; 0.15 m forgets the square root (uses 4 : 9 directly); 0.25 m is the midpoint, which applies only to equal charges.' % sf(x, 2))

# L7 中：異號電荷的中性點
d = 0.40
x = d / (3 - 1)
chk(x, 0.20)
mc(T, 2, r'點電荷 $+Q$ 和 $-9Q$ 相距 0.40 m。兩者的中性點在哪裏？',
   r'Point charges $+Q$ and $-9Q$ are 0.40 m apart. Where is their neutral point?',
   ('在 $+Q$ 的外側（遠離 $-9Q$ 的一方），與 $+Q$ 相距 0.20 m', 'Outside $+Q$ (on the side away from $-9Q$), 0.20 m from $+Q$'),
   [('在兩電荷之間，與 $+Q$ 相距 0.10 m', 'Between the charges, 0.10 m from $+Q$'),
    ('在 $-9Q$ 的外側（遠離 $+Q$ 的一方），與 $-9Q$ 相距 0.20 m', 'Outside $-9Q$ (on the side away from $+Q$), 0.20 m from $-9Q$'),
    ('在 $+Q$ 的外側（遠離 $-9Q$ 的一方），與 $+Q$ 相距 0.050 m', 'Outside $+Q$ (on the side away from $-9Q$), 0.050 m from $+Q$')],
   r'兩電荷之間，兩者的電場方向相同（都指向 $-9Q$），不可能抵消；中性點在連線的延長線上，靠近電荷量較小的 $+Q$。設與 $+Q$ 相距 $x$：$\dfrac{Q}{x^2}=\dfrac{9Q}{(x+0.40)^2}$，$x+0.40=3x$，$x=0.20$ m。0.050 m 是漏了開方。',
   r'Between the charges both fields point towards $-9Q$ and cannot cancel; the neutral point is on the extension of the line, near the smaller charge $+Q$. Let it be $x$ from $+Q$: $\dfrac{Q}{x^2}=\dfrac{9Q}{(x+0.40)^2}$, so $x+0.40=3x$ and $x=0.20$ m. 0.050 m forgets the square root.')

# L8 中：由電場線圖判斷（+3Q、+Q）
ch8 = [(-1.2, 0, 3), (1.2, 0, 1)]
z, e = stmt(['X 和 Y 都帶正電。', 'X 的電荷量是 Y 的 3 倍。', '中性點較接近 X。'],
            ['X and Y are both positive.', 'The magnitude of the charge on X is 3 times that on Y.', 'The neutral point is closer to X.'])
mcs(T, 2, r'圖中顯示兩個點電荷 X 和 Y 周圍的電場線，每單位電荷量所畫的電場線數目相同。以下哪些陳述是正確的？' + z,
    r'The figure shows the electric field lines around two point charges X and Y. The same number of lines is drawn per unit charge. Which of the following statements are correct?' + e,
    '12', ['123', '13', '2'],
    r'(1) 正確：所有電場線都由 X 和 Y 向外指。(2) 正確：由 X 出發的電場線有 12 條，由 Y 出發的有 4 條，比例為 3 : 1。(3) 錯誤：中性點靠近電荷量較小的 Y（兩電荷之間電場線最疏的地方）。',
    r'(1) Correct: all the lines point away from X and Y. (2) Correct: 12 lines leave X and 4 leave Y, a ratio of 3 : 1. (3) Wrong: the neutral point is closer to the smaller charge Y (where the lines between them are farthest apart).',
    fig=fig_two(ch8, (('X', 'below'), ('Y', 'below')), k=4, vis=(-3.2, 3.2, -2.0, 2.0)))

# L9 中：電場線性質
z, e = stmt(['電場線可以由正電荷出發，伸延到無窮遠而不終止於任何電荷。', '兩條電場線永不相交。', '一個由靜止釋放的正電荷，必定沿着它所在的電場線運動。'],
            ['A field line may start from a positive charge and extend to infinity without ending on any charge.', 'Two field lines never cross each other.', 'A positive charge released from rest always moves along the field line on which it is placed.'])
mcs(T, 2, r'以下哪些有關電場線的陳述是正確的？' + z, r'Which of the following statements about electric field lines are correct?' + e,
    '12', ['123', '13', '2'],
    r'(1) 正確：例如孤立正電荷的電場線伸延到無窮遠。(2) 正確：每一點的電場只有一個方向；若兩條電場線相交，交點便會有兩個電場方向。(3) 錯誤：電場線只表示受力（加速度）的方向；若電場線是彎曲的，電荷開始移動後由於慣性，路徑會偏離電場線（只有直的電場線才會令電荷沿線運動）。',
    r'(1) Correct: e.g. the lines of an isolated positive charge extend to infinity. (2) Correct: the field at a point has only one direction; if two lines crossed, there would be two field directions at the crossing point. (3) Wrong: a field line gives only the direction of the force (acceleration); if the line is curved, once the charge moves its inertia makes its path depart from the line (it follows the line only if the line is straight).')

# L10 中：梨形導體
mclab(T, 2, r'一個梨形金屬導體帶正電，並放在遠離其他物體的地方。A、B、C 在導體外很接近導體表面的位置，D 在導體內部。哪一點的電場最強？',
      r'A pear-shaped metal conductor is positively charged and placed far from other objects. A, B and C are just outside the surface of the conductor and D is inside the conductor. At which point is the electric field strongest?',
      'B', r'導體越尖的部分電荷越密，附近的電場線也越密，所以尖端外的 B 電場最強。A 和 C 在較平或較圓的表面外，電場較弱；導體內部 D 沒有電場線，電場為零。',
      r'Charge is most concentrated at the sharpest part of a conductor, so the field lines are closest there and the field is strongest at B just outside the tip. A and C are outside flatter or rounder parts and the field there is weaker; there are no field lines inside the conductor, so the field at D is zero.',
      fig=fig_pear([('A', 1.05, 0.95, 'above'), ('B', 2.85, 0, 'right'), ('C', -1.2, 0, 'left'), ('D', 0.2, 0.0, 'above')]))

# L11 中：點電荷靠近不帶電金屬球
z, e = stmt(['電場線以直角與金屬球表面相交。', '金屬球內部沒有電場線。', '由 $+Q$ 出發的電場線全部終止於金屬球上。'],
            ['The field lines meet the surface of the sphere at right angles.', 'There are no field lines inside the metal sphere.', 'All the field lines leaving $+Q$ end on the metal sphere.'])
mcs(T, 2, r'一個點電荷 $+Q$ 放在一個不帶電、放在絕緣座上的金屬球附近。以下哪些有關電場線的陳述是正確的？' + z,
    r'A point charge $+Q$ is placed near an uncharged metal sphere on an insulating stand. Which of the following statements about the field lines are correct?' + e,
    '12', ['123', '13', '23'],
    r'(1) 正確：電場線總是垂直於導體表面。(2) 正確：靜電平衡時導體內電場為零。(3) 錯誤：金屬球不帶電，感應的負電荷只收下部分電場線，而且感應的正電荷也發出電場線；很多由 $+Q$ 出發的電場線伸延到遠處。',
    r'(1) Correct: field lines always meet a conductor surface at right angles. (2) Correct: in electrostatic equilibrium the field inside a conductor is zero. (3) Wrong: the sphere is uncharged, so the induced negative charge receives only some of the lines, and the induced positive charge sends lines out again; many lines from $+Q$ go far away.')

# L12 中：E–x 線圖逆向求電荷比
Lm, xn = 0.40, 0.10
ratio = ((Lm - xn) / xn) ** 2
chk(ratio, 9)
fn12 = lambda X: 1 / X ** 2 - 9 / (Lm - X) ** 2
mc(T, 2, r'點電荷 $Q_1$ 和 $Q_2$ 分別固定在 $x=0$ 和 $x=0.40$ m。下圖顯示兩者之間的電場 $E$ 隨位置 $x$ 的變化（向右為正）。下列哪一項正確？',
   r'Point charges $Q_1$ and $Q_2$ are fixed at $x=0$ and $x=0.40$ m respectively. The graph shows how the electric field $E$ between them varies with position $x$ (to the right is positive). Which of the following is correct?',
   r'$Q_2=9Q_1$', [r'$Q_2=3Q_1$', r'$Q_2=\dfrac{1}{9}Q_1$', r'$Q_2=-9Q_1$'],
   r'靠近 $Q_1$ 時 $E$ 向右，靠近 $Q_2$ 時 $E$ 向左，所以兩者都帶正電（同號）。$E=0$ 在 $x=0.10$ m：$\dfrac{Q_1}{0.10^2}=\dfrac{Q_2}{0.30^2}$，$Q_2=9Q_1$。$3Q_1$ 是漏了平方；$\dfrac19Q_1$ 是把比例倒轉；異號電荷之間不會有中性點。',
   r'Near $Q_1$ the field points right and near $Q_2$ it points left, so both are positive (same sign). $E=0$ at $x=0.10$ m: $\dfrac{Q_1}{0.10^2}=\dfrac{Q_2}{0.30^2}$, so $Q_2=9Q_1$. $3Q_1$ forgets the square; $\dfrac19Q_1$ inverts the ratio; there is no neutral point between opposite charges.',
   fig=fig_Ex(Lm, 15, 1 / 300, fn12, (0.10, 0.20, 0.30), r'$E$', '$Q_2$'))

# L13 難：偶極電場中電子受力方向
ch13 = [(-1.5, 0, 1), (1.5, 0, -1)]
px, py = -0.6, -1.0
ang = E_dir(ch13, px, py)
lab13 = {'B': ang + 180, 'A': ang, 'C': ang + 90, 'D': ang - 90}


def fig13():
    b = PIC + field_lines(ch13, k=8, vis=(-3.3, 3.3, -2.3, 2.0))
    b += chg(-1.5, 0, '+') + chg(1.5, 0, '-')
    b += r'\node[fill=white,inner sep=1pt] at (-1.5,0.5) {$+Q$}; \node[fill=white,inner sep=1pt] at (1.5,0.5) {$-Q$};'
    for lab, a in lab13.items():
        b += arr(px, py, a, 0.7, None, style='->,very thick')
    for lab, a in lab13.items():
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        b += r'\node[fill=white,inner sep=1pt,font=\bfseries] at (%.3f,%.3f) {%s};' % (px + 0.95 * c, py + 0.95 * s_, lab)
    b += r'\filldraw[fill=white] (%.3f,%.3f) circle (0.07);' % (px, py)
    c, s_ = math.cos(math.radians(ang + 135)), math.sin(math.radians(ang + 135))
    b += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {P};' % (px + 0.4 * c, py + 0.4 * s_)
    return b + END


mclab(T, 3, r'圖中顯示點電荷 $+Q$ 和 $-Q$ 周圍的電場線。一粒電子放在 P 點。哪一個箭咀最能表示電子所受電力的方向？',
      r'The figure shows the electric field lines around point charges $+Q$ and $-Q$. An electron is placed at point P. Which arrow best shows the direction of the electric force on the electron?',
      'B', r'P 在兩條電場線之間，P 點的電場方向與附近電場線在該處的走向一致（即通過 P 的電場線的切線方向），並跟隨電場線由 $+Q$ 指向 $-Q$ 的方向（A）。電子帶負電，所受電力與電場方向相反，所以是 B。C 和 D 垂直於電場線，不是電力的方向。',
      r'P lies between two field lines; the field at P follows the direction of the nearby lines there (the tangent to the field line through P), in the sense from $+Q$ towards $-Q$ (A). The electron is negative, so the force on it is opposite to the field: B. C and D are perpendicular to the field line and are not the direction of the force.',
      fig=fig13())

# L14 難：由中性點逆向推算電荷
xY, xN = 0.20, 0.60
r14 = ((xN - xY) / xN) ** 2
chk(r14, 4 / 9)
mc(T, 3, r'點電荷 X（電荷 $+Q$）固定在 $x=0$，另一個點電荷 Y 固定在 $x=0.20$ m。兩者的中性點在 $x=0.60$ m，如圖所示。Y 所帶的電荷是多少？',
   r'Point charge X (charge $+Q$) is fixed at $x=0$ and another point charge Y is fixed at $x=0.20$ m. Their neutral point is at $x=0.60$ m, as shown. What is the charge on Y?',
   r'$-\dfrac{4}{9}Q$', [r'$+\dfrac{4}{9}Q$', r'$-\dfrac{2}{3}Q$', r'$-\dfrac{1}{9}Q$'],
   r'中性點在兩電荷之外，所以兩者異號，Y 帶負電，而且中性點較近電荷量較小的 Y。$\dfrac{Q}{0.60^2}=\dfrac{|Q_Y|}{0.40^2}$，$|Q_Y|=\dfrac{4}{9}Q$。$\dfrac23Q$ 是漏了平方；$\dfrac19Q$ 錯用了 Y 的位置 0.20 m 作為 Y 與中性點的距離。',
   r'The neutral point lies outside the pair, so the charges have opposite signs and Y is negative; the neutral point is nearer the smaller charge Y. $\dfrac{Q}{0.60^2}=\dfrac{|Q_Y|}{0.40^2}$ gives $|Q_Y|=\dfrac{4}{9}Q$. $\dfrac23Q$ forgets the square; $\dfrac19Q$ wrongly uses 0.20 m (the position of Y) as the distance from Y to the neutral point.',
   fig=fig_line([(0, '+', 'X', 'above'), (2.0, '?', 'Y', 'above'), (6.0, '.', 'N', 'above')], extra=
                r'\draw[<->,thin] (0,-0.75) -- (2.0,-0.75) node[midway,below,inner sep=2pt] {0.20 m};' +
                r'\draw[<->,thin] (0,-1.35) -- (6.0,-1.35) node[midway,below,inner sep=2pt] {0.60 m};' +
                r'\draw[thin] (0,-0.2) -- (0,-1.5) (2.0,-0.2) -- (2.0,-0.9) (6.0,-0.1) -- (6.0,-1.5);')
   )

# L16 中：正電荷置於均勻電場中的中性點位置
mc(T, 2, r'一個細小的正點電荷放在一個向右的均勻電場中。兩者合成的電場中，中性點在哪裏？',
   r'A small positive point charge is placed in a uniform electric field directed to the right. Where is the neutral point of the combined field?',
   ('在電荷的左方，與電場方向平行的直線上', 'To the left of the charge, on the line through the charge parallel to the field'),
   [('在電荷的右方，與電場方向平行的直線上', 'To the right of the charge, on the line through the charge parallel to the field'),
    ('在電荷的正上方', 'Directly above the charge'),
    ('不存在中性點，因為均勻電場處處相同', 'There is no neutral point because the uniform field is the same everywhere')],
   r'正電荷的電場由電荷向外指。只有在電荷左方，它的電場向左，才可以抵消向右的均勻電場；在右方兩者同向，在正上方兩者互相垂直，都不能抵消。點電荷的電場隨距離減弱，必有一處大小剛好等於均勻電場，所以有中性點。',
   r'The field of a positive charge points away from it. Only to the left of the charge does its field point left and cancel the uniform field to the right; to the right both point the same way, and directly above they are perpendicular, so they cannot cancel. The point-charge field decreases with distance, so at some point it equals the uniform field: there is a neutral point.')

# L17 難：電荷加倍後中性點的新位置
x0 = 1 / 3
r0 = ((1 - x0) / x0) ** 2  # Q2/Q1 = 4
chk(r0, 4)
x1 = 1 / (1 + math.sqrt(r0 / 2))
mc(T, 3, r'兩個正點電荷 $Q_1$ 和 $Q_2$ 相距 $d$，它們的中性點在兩者之間，與 $Q_1$ 相距 $\dfrac{d}{3}$。若把 $Q_1$ 的電荷量加倍，$Q_2$ 不變，新的中性點與 $Q_1$ 相距多少？',
   r'Two positive point charges $Q_1$ and $Q_2$ are a distance $d$ apart. Their neutral point lies between them, $\dfrac{d}{3}$ from $Q_1$. If the charge on $Q_1$ is doubled while $Q_2$ is unchanged, how far is the new neutral point from $Q_1$?',
   r'$%s\,d$' % sf(x1, 3), [r'$%s\,d$' % sf(1 / 3, 3), r'$%s\,d$' % sf(0.5, 3), r'$%s\,d$' % sf(1 - x1, 3)],
   r'原來 $\dfrac{Q_1}{(d/3)^2}=\dfrac{Q_2}{(2d/3)^2}$，所以 $Q_2=4Q_1$。加倍後 $\dfrac{2Q_1}{x^2}=\dfrac{4Q_1}{(d-x)^2}$，$\dfrac{d-x}{x}=\sqrt2$，$x=\dfrac{d}{1+\sqrt2}=%s\,d$。中性點移離 $Q_1$，但不會到中點（0.500$d$）；0.586$d$ 是與 $Q_2$ 的距離。' % sf(x1, 3),
   r'Originally $\dfrac{Q_1}{(d/3)^2}=\dfrac{Q_2}{(2d/3)^2}$, so $Q_2=4Q_1$. After doubling, $\dfrac{2Q_1}{x^2}=\dfrac{4Q_1}{(d-x)^2}$, $\dfrac{d-x}{x}=\sqrt2$ and $x=\dfrac{d}{1+\sqrt2}=%s\,d$. The neutral point moves away from $Q_1$ but not to the midpoint (0.500$d$); 0.586$d$ is the distance from $Q_2$.' % sf(x1, 3))

# L18 中：+Q 與 −3Q 的電場線
z, e = stmt(['若由 $+Q$ 畫出 6 條電場線，便應有 18 條電場線終止於 $-3Q$。', '中性點在兩電荷之間。', '有些終止於 $-3Q$ 的電場線由無窮遠處而來。'],
            ['If 6 field lines are drawn leaving $+Q$, then 18 lines should end on $-3Q$.', 'The neutral point lies between the two charges.', 'Some of the field lines ending on $-3Q$ come from infinity.'])
mcs(T, 2, r'點電荷 $+Q$ 和 $-3Q$ 相隔一段距離。以下哪些有關兩者電場線的陳述是正確的？' + z,
    r'Point charges $+Q$ and $-3Q$ are some distance apart. Which of the following statements about their field lines are correct?' + e,
    '13', ['12', '123', '3'],
    r'(1) 正確：電場線數目與電荷量成正比，$6\times3=18$。(2) 錯誤：兩電荷之間電場同向（指向 $-3Q$），中性點在 $+Q$ 的外側。(3) 正確：$+Q$ 只提供 6 條線，其餘 12 條由無窮遠處來。',
    r'(1) Correct: the number of lines is proportional to the charge, $6\times3=18$. (2) Wrong: between the charges the fields are in the same direction (towards $-3Q$); the neutral point is outside $+Q$. (3) Correct: $+Q$ supplies only 6 lines, so the other 12 come from infinity.')

# =====================================================================
# 課題一：電場線（lines）SQ 10
# =====================================================================
def sphere(x, y, R, s, lab=None, stand=True):
    t = ''
    if stand:
        t += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y - R, x, y - R - 1.0)
        t += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.4, y - R - 1.0, x + 0.4, y - R - 1.0)
    t += r'\filldraw[fill=gray!15,draw=black,thick] (%.3f,%.3f) circle (%.3f);' % (x, y, R)
    for a in range(0, 360, 45):
        t += r'\node[inner sep=0pt,font=\footnotesize] at (%.3f,%.3f) {$%s$};' % (x + 0.72 * R * math.cos(math.radians(a)), y + 0.72 * R * math.sin(math.radians(a)), s)
    if lab:
        t += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y + R, lab)
    return t


def fig_ls1(L):
    t = {'zh': '絕緣座', 'en': 'insulating stand'}[L]
    b = PIC + vplates(-2.0, 2.0, -1.7, 1.7, '+', '-')
    b += r'\draw[thick] (0,-0.55) -- (0,-1.45); \draw[thick] (-0.4,-1.45) -- (0.4,-1.45);'
    b += r'\filldraw[fill=gray!15,draw=black,thick] (0,0) circle (0.55);'
    b += r'\node[left,font=\footnotesize] at (-0.05,-1.15) {%s};' % t
    return b + END


sq(T, 1, r'兩塊垂直的平行金屬板連接到 E.H.T. 電源，左板帶正電，右板帶負電。一個不帶電的金屬球放在絕緣座上，位於兩板正中（遠離板邊），如圖所示。',
   r'Two vertical parallel metal plates are connected to an E.H.T. supply, with the left plate positive and the right plate negative. An uncharged metal sphere on an insulating stand is placed midway between the plates (away from the edges), as shown.',
   [P(1, 1, r'金屬球左側和右側的表面分別因感應而帶甚麼電荷？', r'What charges are induced on the left and right sides of the surface of the sphere?',
      r'左側帶負電，右側帶正電（自由電子被吸向正極板一方） \quad 1', r'The left side is negative and the right side is positive (free electrons are attracted towards the positive plate) \quad 1', '1'),
    P(2, 0, r'在圖上繪畫兩板之間、金屬球附近的電場線，並標示方向。', r'On the figure, sketch the field lines between the plates near the sphere and show their directions.',
      r'由左板指向右板的線，接近金屬球時彎向球面，以直角終止於球的左側，並以直角由球的右側離開 \quad 1\\金屬球內部沒有電場線 \quad 1',
      r'Lines from the left plate to the right plate bend towards the sphere, end on its left side at right angles and leave its right side at right angles \quad 1\\No field lines inside the sphere \quad 1', '1+1'),
    P(2, 2, r'金屬球所受的合電力是多少？解釋你的答案。', r'What is the resultant electric force on the sphere? Explain your answer.',
      r'零 \quad 1\\金屬球的總電荷仍為零：兩側的感應電荷量相等、電性相反，在均勻電場中所受的電力大小相等、方向相反 \quad 1',
      r'Zero \quad 1\\The total charge on the sphere is still zero: the induced charges on the two sides are equal and opposite, so in the uniform field the forces on them are equal and opposite \quad 1', '1+1')],
   **F2(fig_ls1))


def fig_ls2(L):
    t = {'zh': ('點電極', '金屬條電極', '蓖麻油'), 'en': ('point electrode', 'metal strip electrode', 'castor oil')}[L]
    b = PIC + r'\draw[thick] (0,0) circle (2.2);'
    b += r'\filldraw[fill=black] (-1.0,0) circle (0.1);'
    b += r'\filldraw[fill=gray!40,draw=black] (1.15,-1.3) rectangle (1.35,1.3);'
    b += r'\node[below,inner sep=3pt] at (-1.0,-0.1) {%s};' % t[0]
    b += r'\node[right,align=left] at (2.35,1.0) {%s};' % t[1] + r'\draw[thin] (1.35,0.9) -- (2.35,1.0);'
    b += r'\node[right] at (2.35,-1.6) {%s};' % t[2] + r'\draw[thin] (1.6,-1.5) -- (2.35,-1.6);'
    b += dot(-0.7, 0.35, 'X', 'above') + dot(0.95, -0.95, 'Y', 'left')
    return b + END


sq(T, 1, r'在一個實驗中，把粗粒小麥粉灑在一碟蓖麻油上。碟中有一個點電極和一條垂直放置的金屬條電極，點電極連接到 E.H.T. 電源的正極，金屬條連接到負極。圖為俯視圖。X 在點電極附近，Y 在金屬條附近。',
   r'In an experiment, semolina is sprinkled on a dish of castor oil. The dish contains a point electrode and a straight metal strip electrode. The point electrode is connected to the positive terminal of an E.H.T. supply and the strip to the negative terminal. The figure shows the top view. X is near the point electrode and Y is near the strip.',
   [P(2, 0, r'在圖上繪畫兩電極之間的電場線圖案。', r'On the figure, sketch the field line pattern between the two electrodes.',
      r'電場線由點電極向四方散開，彎向金屬條並以直角與金屬條相交 \quad 1\\點電極附近的線最密，箭咀由點電極指向金屬條 \quad 1',
      r'Lines spread out from the point electrode, curve towards the strip and meet it at right angles \quad 1\\Lines are closest near the point electrode, with arrows from the point electrode to the strip \quad 1', '1+1'),
    P(2, 2, r'X 和 Y 哪一點的電場較強？解釋你的答案。', r'Is the electric field stronger at X or at Y? Explain your answer.',
      r'X \quad 1\\X 附近的電場線（小麥粉粒排列）較密 \quad 1', r'X \quad 1\\The field lines (lines of semolina grains) are closer together near X \quad 1', '1+1'),
    P(1, 2, r'若把 E.H.T. 電源的兩極對調，小麥粉粒的排列圖案會不會改變？', r'If the terminals of the E.H.T. supply are reversed, will the pattern of the semolina grains change?',
      r'不會；只是電場方向相反，粉粒排列不顯示方向 \quad 1', r'No; only the direction of the field reverses, which the grain pattern does not show \quad 1', '1')],
   **F2(fig_ls2))

ch_ls3 = [(-1.2, 0, -1), (1.2, 0, -1)]


def fig_ls3():
    b = PIC + field_lines(ch_ls3, k=8, vis=(-3.2, 3.2, -2.0, 2.0))
    b += chg(-1.2, 0, '-') + chg(1.2, 0, '-')
    b += r'\node[fill=white,inner sep=1pt] at (-1.2,-0.5) {X}; \node[fill=white,inner sep=1pt] at (1.2,-0.5) {Y};'
    b += r'\filldraw[fill=white] (0,0) circle (0.06); \node[fill=white,inner sep=1pt] at (0,0.3) {N};'
    for lab, x, y in (('A', -1.62, 0.4), ('B', -2.55, 1.55)):
        b += r'\filldraw[fill=white] (%.2f,%.2f) circle (0.06);' % (x, y) + r'\node[fill=white,inner sep=1pt] at (%.2f,%.2f) {%s};' % (x + 0.25, y + 0.12, lab)
    return b + END


sq(T, 1, r'圖中顯示兩個電荷量相同的點電荷 X 和 Y 周圍的電場線。N 是 XY 的中點，A 和 B 是電場中的另外兩點。',
   r'The figure shows the electric field lines around two point charges X and Y of equal magnitude. N is the midpoint of XY; A and B are two other points in the field.',
   [P(1, 1, r'X 和 Y 帶正電還是負電？', r'Are X and Y positively or negatively charged?',
      r'兩者都帶負電（電場線指向 X 和 Y） \quad 1', r'Both are negative (the field lines point towards X and Y) \quad 1', '1'),
    P(2, 2, r'N 點的電場強度是多少？解釋你的答案。', r'What is the electric field strength at N? Explain your answer.',
      r'零 \quad 1\\X 和 Y 在 N 產生的電場大小相等、方向相反，互相抵消（N 為中性點） \quad 1',
      r'Zero \quad 1\\The fields due to X and Y at N are equal in magnitude and opposite in direction, so they cancel (N is a neutral point) \quad 1', '1+1'),
    P(1, 1, r'A 和 B 哪一點的電場較強？', r'Which point, A or B, has the stronger field?',
      r'A（A 附近的電場線較密） \quad 1', r'A (the field lines are closer together near A) \quad 1', '1')],
   fig=fig_ls3())

# LS4 中：+3Q 與 −Q
d = 0.20
x4 = d / (math.sqrt(3) - 1)
ch_ls4 = [(-1.0, 0, 3), (1.0, 0, -1)]


def fig_ls4():
    b = PIC + field_lines(ch_ls4, k=3, vis=(-3.2, 3.6, -2.2, 2.2), off=0)
    b += chg(-1.0, 0, '+') + chg(1.0, 0, '-')
    b += r'\node[fill=white,inner sep=1pt] at (-1.0,-0.48) {X}; \node[fill=white,inner sep=1pt] at (1.0,-0.48) {Y};'
    return b + END


sq(T, 2, r'圖中顯示兩個點電荷 X 和 Y 周圍的電場線，圖中每單位電荷量所畫的電場線數目相同。X 和 Y 相距 0.20 m，X 的電荷量為 $3Q$（$Q>0$）。',
   r'The figure shows the electric field lines around two point charges X and Y. The same number of lines is drawn per unit charge. X and Y are 0.20 m apart and the magnitude of the charge on X is $3Q$ ($Q>0$).',
   [P(2, 2, r'X 和 Y 各帶甚麼電荷？說明你如何由圖得出答案。', r'What are the charges on X and Y? State how you deduce your answer from the figure.',
      r'電場線由 X 出發、終止於 Y，所以 X 帶正電，Y 帶負電 \quad 1\\X 有 9 條線，Y 有 3 條，所以 X 帶 $+3Q$，Y 帶 $-Q$ \quad 1',
      r'The lines leave X and end on Y, so X is positive and Y is negative \quad 1\\X has 9 lines and Y has 3, so X carries $+3Q$ and Y carries $-Q$ \quad 1', '1+1'),
    P(1, 2, r'解釋為何由 X 出發的電場線只有部分終止於 Y。', r'Explain why only some of the field lines leaving X end on Y.',
      r'Y 的電荷量只有 X 的 $\dfrac13$，只能收下 3 條線，其餘的電場線伸延到無窮遠 \quad 1',
      r'The charge on Y is only $\dfrac13$ of that on X, so only 3 lines can end on Y; the others extend to infinity \quad 1', '1'),
    P(3, 4, r'中性點在 Y 的外側（遠離 X 的一方）。求中性點與 Y 的距離。', r'The neutral point lies outside Y (on the side away from X). Find the distance between the neutral point and Y.',
      r'設距離為 $x$：$\dfrac{Q}{4\pi\varepsilon_0x^2}=\dfrac{3Q}{4\pi\varepsilon_0(x+0.20)^2}$ \quad 1M\\$x+0.20=\sqrt3\,x$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x4, 3),
      r'Let the distance be $x$: $\dfrac{Q}{4\pi\varepsilon_0x^2}=\dfrac{3Q}{4\pi\varepsilon_0(x+0.20)^2}$ \quad 1M\\$x+0.20=\sqrt3\,x$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x4, 3), '1M+1M+1A')],
   fig=fig_ls4())

# LS5 中：晴天大氣電場中的帶電小球
E0, q5 = 120, 1.5e-9
r5 = math.sqrt(K * q5 / E0)


def fig_ls5(L):
    t = {'zh': ('地面', '絕緣棒', '電場'), 'en': ('ground', 'insulating rod', 'field')}[L]
    b = PIC + r'\draw[thick] (-2.6,0) -- (2.6,0);'
    for i in range(14):
        b += r'\draw (%.2f,0) -- (%.2f,-0.18);' % (-2.5 + i * 0.38, -2.68 + i * 0.38)
    b += r'\node[below] at (0,-0.25) {%s};' % t[0]
    b += r'\draw[thick] (0,0) -- (0,1.55);' + r'\filldraw[fill=white,thick] (0,1.75) circle (0.2); \node[font=\footnotesize] at (0,1.75) {$+$};'
    b += r'\node[right] at (0.1,0.7) {%s};' % t[1]
    for x in (-2.1, -1.3, 1.3, 2.1):
        b += mid_arrow(x, 3.2, x, 0.3)
    b += r'\node[right,align=left] at (2.2,2.6) {%s\\120 N C$^{-1}$};' % t[2]
    return b + END


sq(T, 2, r'在晴天，平坦地面附近的空氣中有一個向下的均勻電場，電場強度為 120 N C$^{-1}$。一個帶 $+1.5$ nC 的細小金屬球用絕緣棒支撐在地面上方，如圖所示。把金屬球當作點電荷。' + EPSZ,
   r'On a fine day, there is a uniform downward electric field of strength 120 N C$^{-1}$ in the air near flat ground. A small metal sphere carrying $+1.5$ nC is supported above the ground by an insulating rod, as shown. Treat the sphere as a point charge. ' + EPSE,
   [P(1, 1, r'地面帶正電還是負電？', r'Is the ground positively or negatively charged?',
      r'負電（電場線向下指向地面） \quad 1', r'Negative (the field lines point down towards the ground) \quad 1', '1'),
    P(2, 3, r'在金屬球附近有一點的合電場為零。這點在金屬球的正上方還是正下方？解釋你的答案。', r'There is a point near the sphere where the resultant field is zero. Is this point directly above or directly below the sphere? Explain your answer.',
      r'正上方 \quad 1\\球的電場由球向外指，只有在球的上方才向上，可以抵消向下的大氣電場 \quad 1',
      r'Directly above \quad 1\\The field of the sphere points away from it; only above the sphere does it point upwards and cancel the downward field \quad 1', '1+1'),
    P(2, 3, r'求這點與球心的距離。', r'Find the distance of this point from the centre of the sphere.',
      r'$\dfrac{1.5\times10^{-9}}{4\pi(8.85\times10^{-12})r^2}=120$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r5, 3),
      r'$\dfrac{1.5\times10^{-9}}{4\pi(8.85\times10^{-12})r^2}=120$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r5, 3), '1M+1A'),
    P(1, 1, r'若金屬球改為帶 $-1.5$ nC，合電場為零的點在哪裏？', r'If the sphere carries $-1.5$ nC instead, where is the point of zero resultant field?',
      r'在球的正下方，與球心相距 %s m \quad 1' % sf(r5, 3), r'Directly below the sphere, %s m from its centre \quad 1' % sf(r5, 3), '1')],
   **F2(fig_ls5))

# LS6 中：梨形導體與尖端
sq(T, 2, r'一個梨形的金屬導體放在絕緣座上，並帶正電。A 在導體圓鈍的一端外，B 在尖端外，兩點都很接近導體表面。',
   r'A pear-shaped metal conductor on an insulating stand is positively charged. A is just outside the blunt end and B is just outside the pointed end, both very close to the surface.',
   [P(2, 0, r'在圖上繪畫導體周圍的電場線。', r'On the figure, sketch the electric field lines around the conductor.',
      r'電場線由表面向外指，並以直角離開導體表面 \quad 1\\尖端附近的電場線最密 \quad 1',
      r'Lines point outwards and leave the surface at right angles \quad 1\\Lines are closest near the pointed end \quad 1', '1+1'),
    P(2, 3, r'解釋為何電場線必定與導體表面垂直。', r'Explain why the field lines must be perpendicular to the surface of the conductor.',
      r'若電場有沿表面的分量，導體表面的自由電子便會沿表面移動 \quad 1\\電荷靜止時（靜電平衡），沿表面的分量必為零，所以電場線垂直於表面 \quad 1',
      r'If the field had a component along the surface, the free electrons at the surface would move along it \quad 1\\When the charges are at rest (electrostatic equilibrium) this component must be zero, so the lines are perpendicular to the surface \quad 1', '1+1'),
    P(2, 3, r'當電場強度足夠大時，空氣會被擊穿而產生火花。若增加導體所帶的電荷，在 A 還是 B 附近較先出現火花？解釋你的答案。', r'When the electric field is strong enough, the air breaks down and a spark is produced. If the charge on the conductor is increased, will a spark appear first near A or near B? Explain your answer.',
      r'B \quad 1\\尖端附近電荷最密、電場最強，最先達到空氣被擊穿所需的電場強度 \quad 1',
      r'B \quad 1\\The charge is most concentrated and the field is strongest near the point, so the breakdown field strength is reached there first \quad 1', '1+1')],
   fig=fig_pear([('A', -1.2, 0, 'left'), ('B', 2.85, 0, 'right')]))

# LS7 中：電場線數目與電荷（數據表）
k7 = 4
qa, qb_, nc = 2.5, -1.5, 14
sq(T, 2, r'一名學生繪畫點電荷的電場線圖時，規定每 1 nC 的電荷畫 4 條電場線。下表列出三個點電荷的資料。',
   r'When drawing field line diagrams of point charges, a student draws 4 field lines for every 1 nC of charge. The table gives information about three point charges.',
   [P(2, 2, r'求 B 的電場線數目，並指出這些電場線的方向。', r'Find the number of field lines for B and state their direction.',
      r'$1.5\times4=%d$ 條 \quad 1\\指向 B（B 帶負電） \quad 1' % round(-qb_ * k7), r'$1.5\times4=%d$ lines \quad 1\\Pointing towards B (B is negative) \quad 1' % round(-qb_ * k7), '1+1'),
    P(2, 2, r'有 14 條電場線指向 C。求 C 所帶的電荷。', r'14 field lines point towards C. Find the charge on C.',
      r'$|Q_C|=\dfrac{14}{4}=%s$ nC \quad 1M\\$Q_C=-%s$ nC \quad 1A' % (sf(nc / k7, 2), sf(nc / k7, 2)), r'$|Q_C|=\dfrac{14}{4}=%s$ nC \quad 1M\\$Q_C=-%s$ nC \quad 1A' % (sf(nc / k7, 2), sf(nc / k7, 2)), '1M+1A'),
    P(2, 2, r'把 A 和 B 放在附近（遠離其他電荷），並畫出兩者的電場線。由 A 出發的電場線中，有多少條終止於 B？其餘的電場線會怎樣？', r'A and B are placed near each other (far from other charges) and their field lines are drawn. How many of the lines leaving A end on B? What happens to the other lines?',
      r'%d 條（B 只能收下 %d 條） \quad 1\\其餘 %d 條伸延到無窮遠 \quad 1' % (round(-qb_ * k7), round(-qb_ * k7), round((qa + qb_) * k7)),
      r'%d lines (B can receive only %d lines) \quad 1\\The other %d lines extend to infinity \quad 1' % (round(-qb_ * k7), round(-qb_ * k7), round((qa + qb_) * k7)), '1+1')],
   fig_zh=table([('點電荷', ['A', 'B', 'C']), ('電荷 / nC', ['$+2.5$', '$-1.5$', '?']), ('電場線數目', ['10', '?', '14'])], hw=2.4, cw=1.3),
   fig_en=table([('point charge', ['A', 'B', 'C']), ('charge / nC', ['$+2.5$', '$-1.5$', '?']), ('number of lines', ['10', '?', '14'])], hw=2.8, cw=1.3))

# LS8 中：偶極電場線，P 中點、R 在中垂線上
ch_ls8 = [(-1.2, 0, 1), (1.2, 0, -1)]


def fig_ls8():
    b = PIC + field_lines(ch_ls8, k=8, vis=(-3.2, 3.2, -2.1, 2.1))
    b += chg(-1.2, 0, '+') + chg(1.2, 0, '-')
    b += r'\node[fill=white,inner sep=1pt] at (-1.2,-0.5) {$+Q$}; \node[fill=white,inner sep=1pt] at (1.2,-0.5) {$-Q$};'
    b += r'\draw[dashed,thin] (0,-2.1) -- (0,2.1);'
    b += r'\filldraw[fill=white] (2.3,0) circle (0.06); \node[fill=white,inner sep=1pt] at (2.3,-0.3) {S};'
    b += r'\filldraw[fill=white] (0,1.55) circle (0.06); \node[fill=white,inner sep=1pt] at (0.25,1.8) {R};'
    return b + END


sq(T, 2, r'圖中顯示點電荷 $+Q$ 和 $-Q$ 周圍的電場線。S 在兩者連線的延長線上、$-Q$ 的右方；R 在兩者連線的中垂線（虛線）上。',
   r'The figure shows the electric field lines around point charges $+Q$ and $-Q$. S lies on the line joining them extended, to the right of $-Q$; R lies on the perpendicular bisector (dashed line).',
   [P(2, 2, r'指出 S 和 R 兩點的電場方向。', r'State the direction of the electric field at S and at R.',
      r'S：沿連線向左（指向 $-Q$） \quad 1\\R：平行於兩電荷的連線、向右（與中垂線垂直） \quad 1',
      r'S: along the line, to the left (towards $-Q$) \quad 1\\R: parallel to the line joining the charges, to the right (perpendicular to the bisector) \quad 1', '1+1'),
    P(2, 2, r'在兩電荷連線所在的直線上，有沒有中性點？解釋你的答案。', r'Is there a neutral point on the straight line through the two charges? Explain your answer.',
      r'沒有 \quad 1\\兩電荷之間，兩者的電場方向相同（都指向 $-Q$）；在兩電荷的外側，兩者電荷量相等，較近的電荷的電場總是較強，不能抵消 \quad 1',
      r'No \quad 1\\Between the charges both fields point the same way (towards $-Q$); outside them the charges are equal in magnitude, so the field of the nearer charge is always stronger and they cannot cancel \quad 1', '1+1'),
    P(2, 3, r'一粒質子在 R 由靜止釋放。它會否沿通過 R 的那條電場線運動？解釋你的答案。（不計重力）', r'A proton is released from rest at R. Will it move along the field line through R? Explain your answer. (Neglect gravity.)',
      r'不會 \quad 1\\電場線只表示受力（加速度）的方向；質子開始移動後有速度，由於慣性，它的路徑偏離彎曲的電場線 \quad 1',
      r'No \quad 1\\A field line only gives the direction of the force (acceleration); once the proton moves it has a velocity and, because of its inertia, its path departs from the curved field line \quad 1', '1+1')],
   fig=fig_ls8())

# LS9 難：中性點；改變電荷符號
qA, qB, d = 1.0, 25.0, 0.60
xa = d / (1 + math.sqrt(qB / qA))
xb = d / (math.sqrt(qB / qA) - 1)
chk(xa, 0.10); chk(xb, 0.15)
sq(T, 3, r'點電荷 A（$+1.0$ nC）和 B（$+25$ nC）固定在一條直線上，相距 0.60 m，如圖所示。',
   r'Point charges A ($+1.0$ nC) and B ($+25$ nC) are fixed on a straight line, 0.60 m apart, as shown.',
   [P(2, 3, r'求兩者連線上中性點 N 與 A 的距離。', r'Find the distance of the neutral point N on the line from A.',
      r'$\dfrac{1.0}{x^2}=\dfrac{25}{(0.60-x)^2}$ \quad 1M\\$0.60-x=5x$，$x=%s$ m \quad 1A' % sf(xa, 2),
      r'$\dfrac{1.0}{x^2}=\dfrac{25}{(0.60-x)^2}$ \quad 1M\\$0.60-x=5x$, $x=%s$ m \quad 1A' % sf(xa, 2), '1M+1A'),
    P(1, 2, r'一個細小的正電荷放在 A 與 N 之間。它所受的合力指向 A 還是指向 B？', r'A small positive charge is placed between A and N. Does the resultant force on it point towards A or towards B?',
      r'指向 B（該處 A 的電場較強，把正電荷推離 A） \quad 1', r'Towards B (A’s field is stronger there and pushes the positive charge away from A) \quad 1', '1'),
    P(3, 4, r'把 A 換成 $-1.0$ nC 的點電荷，B 不變。求新的中性點位置。', r'A is replaced by a point charge of $-1.0$ nC, with B unchanged. Find the position of the new neutral point.',
      r'中性點在 A 的外側（遠離 B 的一方） \quad 1\\$\dfrac{1.0}{y^2}=\dfrac{25}{(y+0.60)^2}$，$y+0.60=5y$ \quad 1M\\$y=%s$ m，即與 A 相距 %s m \quad 1A' % (sf(xb, 2), sf(xb, 2)),
      r'The neutral point is outside A (on the side away from B) \quad 1\\$\dfrac{1.0}{y^2}=\dfrac{25}{(y+0.60)^2}$, $y+0.60=5y$ \quad 1M\\$y=%s$ m, i.e. %s m from A \quad 1A' % (sf(xb, 2), sf(xb, 2)), '1+1M+1A')],
   fig=fig_line([(0, '+', 'A ($+1.0$ nC)', 'above'), (6.0, '+', 'B ($+25$ nC)', 'above')], dims=[(0, 6.0, '0.60 m')]))

# LS10 難：E–r 線圖
r1, E1 = 0.10, 7.2e3
q10 = 4 * math.pi * EPS0 * E1 * r1 ** 2
r2 = r1 * math.sqrt(E1 / 800)
chk(r2, 0.30)


def fig_ls10(L):
    sx, sy = 12.0, 0.5
    b = PIC + r'\draw[->,thin] (0,0) -- (%.2f,0) node[right] {$r$ / m};' % (0.5 * sx + 0.5)
    b += r'\draw[->,thin] (0,0) -- (0,%.2f) node[above] {$E$ / $10^3$ N C$^{-1}$};' % (9 * sy + 0.5)
    for i in range(1, 6):

        b += r'\draw (%.2f,-0.06) -- (%.2f,0.06);' % (i * 0.1 * sx, i * 0.1 * sx) + r'\node[below,inner sep=2pt,font=\footnotesize] at (%.2f,-0.06) {%s};' % (i * 0.1 * sx, '%.1f' % (i * 0.1))
    for v in (3, 6, 9):
        b += r'\draw (-0.06,%.2f) -- (0.06,%.2f);' % (v * sy, v * sy) + r'\node[left,inner sep=2pt,font=\footnotesize] at (-0.06,%.2f) {%d};' % (v * sy, v)
    b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    b += curve(lambda X: 0.072 / (X / sx) ** 2 * sy, 0.09 * sx, 0.5 * sx, n=120, ylim=(0, 9.2 * sy))
    b += r'\draw[dashed,thin] (0,%.2f) -- (%.2f,%.2f) -- (%.2f,0);' % (7.2 * sy, 0.1 * sx, 7.2 * sy, 0.1 * sx)
    b += r'\node[left,inner sep=2pt,font=\footnotesize] at (-0.06,%.2f) {7.2};' % (7.2 * sy)
    b += r'\fill (%.2f,%.2f) circle (1.6pt);' % (0.1 * sx, 7.2 * sy)
    return b + END


sq(T, 3, r'下圖顯示一個孤立點電荷的電場強度 $E$ 隨與電荷的距離 $r$ 的變化。' + EPSZ,
   r'The graph shows how the electric field strength $E$ of an isolated point charge varies with the distance $r$ from the charge. ' + EPSE,
   [P(2, 3, r'利用線圖上標示的數據，求該點電荷的電荷量。', r'Using the data marked on the graph, find the magnitude of the point charge.',
      r'$7.2\times10^3=\dfrac{Q}{4\pi(8.85\times10^{-12})(0.10)^2}$ \quad 1M\\$Q=%s$ C \quad 1A' % sci(q10, 3),
      r'$7.2\times10^3=\dfrac{Q}{4\pi(8.85\times10^{-12})(0.10)^2}$ \quad 1M\\$Q=%s$ C \quad 1A' % sci(q10, 3), '1M+1A'),
    P(2, 3, r'不用再讀線圖，求電場強度為 800 N C$^{-1}$ 的位置與電荷的距離。', r'Without reading the graph again, find the distance from the charge at which the field strength is 800 N C$^{-1}$.',
      r'$E\propto\dfrac{1}{r^2}$：$\dfrac{r^2}{0.10^2}=\dfrac{7200}{800}=9$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r2, 2),
      r'$E\propto\dfrac{1}{r^2}$: $\dfrac{r^2}{0.10^2}=\dfrac{7200}{800}=9$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r2, 2), '1M+1A'),
    P(2, 3, r'在一幅立體的電場線圖中，穿過以點電荷為球心、任何半徑的球面的電場線數目都相同。利用這一點解釋為何 $E\propto\dfrac{1}{r^2}$。', r'In a three-dimensional field line diagram, the same number of field lines passes through every sphere centred on the point charge, whatever its radius. Use this to explain why $E\propto\dfrac{1}{r^2}$.',
      r'球面面積 $4\pi r^2\propto r^2$，電場線數目不變，所以每單位面積的電場線數目（疏密）$\propto\dfrac{1}{r^2}$ \quad 1\\電場強度與電場線的疏密成正比，所以 $E\propto\dfrac{1}{r^2}$ \quad 1',
      r'The area of the sphere $4\pi r^2\propto r^2$ while the number of lines is fixed, so the number of lines per unit area (density) $\propto\dfrac{1}{r^2}$ \quad 1\\The field strength is proportional to the density of the lines, so $E\propto\dfrac{1}{r^2}$ \quad 1', '1+1')],
   **F2(fig_ls10))

# =====================================================================
# 課題一：電場線（lines）S 7
# =====================================================================
S(T, 1, 2, 2, r'一名學生繪畫電場線圖時，為一個 $+5.0$ nC 的點電荷畫了 10 條電場線。按同一比例，一個 $-8.0$ nC 的點電荷應畫多少條電場線？這些電場線的方向是怎樣的？',
  r'In a field line diagram, a student draws 10 field lines for a point charge of $+5.0$ nC. Using the same scale, how many field lines should be drawn for a point charge of $-8.0$ nC? What is the direction of these lines?',
  r'$10\times\dfrac{8.0}{5.0}=16$ 條 \quad 1\\電場線指向該負電荷 \quad 1', r'$10\times\dfrac{8.0}{5.0}=16$ lines \quad 1\\The lines point towards the negative charge \quad 1')

x = 0.60 / (1 + 3)
chk(x, 0.15)
S(T, 1, 2, 3, r'點電荷 $+5.0$ nC 和 $+45$ nC 相距 0.60 m。求兩者連線上中性點與 $+5.0$ nC 的距離。',
  r'Point charges $+5.0$ nC and $+45$ nC are 0.60 m apart. Find the distance of the neutral point on the line joining them from the $+5.0$ nC charge.',
  r'$\dfrac{5.0}{x^2}=\dfrac{45}{(0.60-x)^2}$，$0.60-x=3x$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2),
  r'$\dfrac{5.0}{x^2}=\dfrac{45}{(0.60-x)^2}$, $0.60-x=3x$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2))

x = 0.35 / (2 - 1)
chk(x, 0.35)
S(T, 2, 3, 4, r'點電荷 $+1.5$ nC 和 $-6.0$ nC 相距 0.35 m。指出兩者的中性點在哪一區域，並求它與 $+1.5$ nC 的距離。',
  r'Point charges $+1.5$ nC and $-6.0$ nC are 0.35 m apart. State in which region their neutral point lies and find its distance from the $+1.5$ nC charge.',
  r'在 $+1.5$ nC 的外側（遠離 $-6.0$ nC 的一方） \quad 1\\$\dfrac{1.5}{x^2}=\dfrac{6.0}{(x+0.35)^2}$，$x+0.35=2x$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2),
  r'Outside the $+1.5$ nC charge (on the side away from $-6.0$ nC) \quad 1\\$\dfrac{1.5}{x^2}=\dfrac{6.0}{(x+0.35)^2}$, $x+0.35=2x$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2))

qy = 4.0 * (0.25 / 0.10) ** 2
chk(qy, 25)
S(T, 2, 3, 4, r'點電荷 X（$+4.0$ nC）和另一點電荷 Y 相距 0.35 m。兩者的中性點在 X 與 Y 之間，與 X 相距 0.10 m。求 Y 所帶的電荷。',
  r'Point charge X ($+4.0$ nC) and another point charge Y are 0.35 m apart. Their neutral point lies between X and Y, 0.10 m from X. Find the charge on Y.',
  r'中性點在兩者之間，所以 Y 與 X 同號，帶正電 \quad 1\\$\dfrac{4.0}{0.10^2}=\dfrac{Q_Y}{0.25^2}$ \quad 1M\\$Q_Y=+%s$ nC \quad 1A' % sf(qy, 2),
  r'The neutral point is between them, so Y has the same sign as X: positive \quad 1\\$\dfrac{4.0}{0.10^2}=\dfrac{Q_Y}{0.25^2}$ \quad 1M\\$Q_Y=+%s$ nC \quad 1A' % sf(qy, 2))

E6 = 720 * (0.30 / 0.90) ** 2
r6 = 0.30 * math.sqrt(720 / 2880)
chk(E6, 80); chk(r6, 0.15)
S(T, 2, 3, 4, r'一個孤立點電荷在相距 0.30 m 處產生的電場強度為 720 N C$^{-1}$。求 (a) 相距 0.90 m 處的電場強度；(b) 電場強度為 2880 N C$^{-1}$ 的位置與電荷的距離。',
  r'An isolated point charge produces an electric field strength of 720 N C$^{-1}$ at a distance of 0.30 m. Find (a) the field strength at a distance of 0.90 m; (b) the distance from the charge at which the field strength is 2880 N C$^{-1}$.',
  r'$E\propto\dfrac{1}{r^2}$ \quad 1M\\(a) $720\times\left(\dfrac{0.30}{0.90}\right)^2=%s$ N C$^{-1}$ \quad 1A\\(b) $0.30\times\sqrt{\dfrac{720}{2880}}=%s$ m \quad 1A' % (sf(E6, 2), sf(r6, 2)),
  r'$E\propto\dfrac{1}{r^2}$ \quad 1M\\(a) $720\times\left(\dfrac{0.30}{0.90}\right)^2=%s$ N C$^{-1}$ \quad 1A\\(b) $0.30\times\sqrt{\dfrac{720}{2880}}=%s$ m \quad 1A' % (sf(E6, 2), sf(r6, 2)))

Lm6 = 0.40
qy6 = 4.0 * ((Lm6 - 0.16) / 0.16) ** 2
chk(qy6, 9.0)
fn6 = lambda X: 4.0 / X ** 2 - 9.0 / (Lm6 - X) ** 2
S(T, 2, 3, 4, r'點電荷 X（$+4.0$ nC）固定在 $x=0$，另一點電荷 Y 固定在 $x=0.40$ m。下圖顯示兩者之間的電場 $E$ 隨位置 $x$ 的變化（向右為正）。求 Y 所帶的電荷。',
  r'Point charge X ($+4.0$ nC) is fixed at $x=0$ and another point charge Y is fixed at $x=0.40$ m. The graph shows how the electric field $E$ between them varies with position $x$ (to the right is positive). Find the charge on Y.',
  r'$E=0$ 在 $x=0.16$ m，而且靠近 Y 時 $E$ 向左，所以 Y 帶正電 \quad 1\\$\dfrac{4.0}{0.16^2}=\dfrac{Q_Y}{0.24^2}$ \quad 1M\\$Q_Y=+%s$ nC \quad 1A' % sf(qy6, 2),
  r'$E=0$ at $x=0.16$ m, and near Y the field points left, so Y is positive \quad 1\\$\dfrac{4.0}{0.16^2}=\dfrac{Q_Y}{0.24^2}$ \quad 1M\\$Q_Y=+%s$ nC \quad 1A' % sf(qy6, 2),
  fig=fig_Ex(Lm6, 15, 1 / 600, fn6, (0.08, 0.16, 0.24, 0.32), r'$E$', 'Y'))

E7, q7 = 5.0e3, 2.0e-9
r7 = math.sqrt(K * q7 / E7)
S(T, 3, 3, 4, r'一個 $-2.0$ nC 的細小點電荷放在一個向右的均勻電場中，均勻電場的電場強度為 $5.0\times10^3$ N C$^{-1}$。求合電場為零的位置（指出在電荷的哪一方及與電荷的距離）。' + EPSZ,
  r'A small point charge of $-2.0$ nC is placed in a uniform electric field of strength $5.0\times10^3$ N C$^{-1}$ directed to the right. Find the position where the resultant field is zero (state on which side of the charge it is and its distance from the charge). ' + EPSE,
  r'負電荷的電場指向電荷；在電荷右方，它的電場向左，可抵消向右的均勻電場，所以該點在電荷右方 \quad 1\\$\dfrac{2.0\times10^{-9}}{4\pi(8.85\times10^{-12})r^2}=5.0\times10^3$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r7, 3),
  r'The field of a negative charge points towards it; to the right of the charge its field points left and can cancel the uniform field, so the point is to the right of the charge \quad 1\\$\dfrac{2.0\times10^{-9}}{4\pi(8.85\times10^{-12})r^2}=5.0\times10^3$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r7, 3))

# =====================================================================
# 課題二：均勻電場（uniform）
# =====================================================================
T = 'uniform'


def eht(x, y, w=1.3, h=0.6):
    return (r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f); \node at (%.3f,%.3f) {E.H.T.};' % (x - w / 2, y - h / 2, x + w / 2, y + h / 2, x, y))


def fig_hplates_eht(extra='', d_lab=None, top='+', bot='-', W=4.0, gap=1.6):
    """水平平行板 (0..W)，上板 y=gap、下板 y=0，右方接 E.H.T.。"""
    b = PIC + hplates(0, W, gap, 0, top, bot)
    xe = W + 1.6
    b += eht(xe, gap / 2)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (W, gap + 0.05, xe, gap + 0.05, xe, gap / 2 + 0.3)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (W, -0.05, xe, -0.05, xe, gap / 2 - 0.3)
    b += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {$%s$};' % (xe + 0.05, gap / 2 + 0.45, top)
    b += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {$%s$};' % (xe + 0.05, gap / 2 - 0.45, bot)
    if d_lab:
        b += vdim(-0.35, 0, gap, d_lab, 'left')
    return b + extra + END


def fig_hang(L, theta, d_lab, v_lab=None, side=1):
    """垂直平行板之間用絕緣線懸掛的小球，偏向 side（+1 右）。"""
    t = {'zh': '絕緣線', 'en': 'insulating thread'}[L]
    xl, xr, y0, y1 = -1.6, 1.6, -0.6, 3.0
    b = PIC + vplates(xl, xr, y0, y1, '+', '-')
    b += r'\draw[thick] (-0.6,3.25) -- (0.6,3.25);'
    for i in range(7):
        b += r'\draw (%.2f,3.25) -- (%.2f,3.43);' % (-0.6 + i * 0.2, -0.45 + i * 0.2)
    Ls = 2.6
    bx, by = side * Ls * math.sin(math.radians(theta)), 3.25 - Ls * math.cos(math.radians(theta))
    b += r'\draw[dashed,thin] (0,3.25) -- (0,%.2f);' % (3.25 - Ls - 0.2)
    b += r'\draw[thick] (0,3.25) -- (%.3f,%.3f);' % (bx, by)
    b += r'\filldraw[fill=white,thick] (%.3f,%.3f) circle (0.14);' % (bx, by)
    b += r'\draw (0,2.45) arc[start angle=-90,end angle=%.2f,radius=0.8];' % (-90 + side * theta)
    am = math.radians(-90 + side * theta / 2)
    b += r'\node[inner sep=1pt] at (%.3f,%.3f) {$\theta$};' % (1.1 * math.cos(am), 3.25 + 1.1 * math.sin(am))
    b += r'\draw[thin] (%.3f,%.3f) -- (-0.45,1.55) node[left,inner sep=2pt,align=right,text width=1.0cm,font=\footnotesize] {%s};' % (bx * 0.55 - 0.03, 3.25 - (3.25 - by) * 0.55, t)
    b += dim(xl, xr, -0.95, d_lab)
    return b + END


# ---------- MC ----------
V1, d1 = 2.4e3, 8.0e-3
E1 = V1 / d1
mc(T, 1, r'兩塊平行金屬板相距 8.0 mm，連接到 2.4 kV 的電源。兩板之間的電場強度是多少？',
   r'Two parallel metal plates 8.0 mm apart are connected to a 2.4 kV supply. What is the electric field strength between the plates?',
   r'$%s$ N C$^{-1}$' % sci(E1, 2), [r'$%s$ N C$^{-1}$' % sci(V1 / 8.0, 2), r'%s N C$^{-1}$' % sf(V1 * d1, 3), r'$%s$ N C$^{-1}$' % sci(d1 / V1, 2)],
   r'$E=\dfrac{V}{d}=\dfrac{2.4\times10^3}{8.0\times10^{-3}}=%s$ N C$^{-1}$。$3.0\times10^2$ 是沒有把 mm 換成 m；19.2 是把 $V$ 和 $d$ 相乘；$3.3\times10^{-6}$ 是把公式倒轉。' % sci(E1, 2),
   r'$E=\dfrac{V}{d}=\dfrac{2.4\times10^3}{8.0\times10^{-3}}=%s$ N C$^{-1}$. $3.0\times10^2$ does not convert mm to m; 19.2 multiplies $V$ and $d$; $3.3\times10^{-6}$ inverts the formula.' % sci(E1, 2))

q2, E2 = 4.0e-9, 2.5e4
mc(T, 1, r'一個帶 $-4.0$ nC 的細小物體放在一個向上的均勻電場中，電場強度為 $2.5\times10^4$ N C$^{-1}$。物體所受的電力是多少？',
   r'A small object carrying $-4.0$ nC is placed in a uniform upward electric field of strength $2.5\times10^4$ N C$^{-1}$. What is the electric force on the object?',
   (r'$%s$ N，向下' % sci(q2 * E2, 2), r'$%s$ N, downwards' % sci(q2 * E2, 2)),
   [(r'$%s$ N，向上' % sci(q2 * E2, 2), r'$%s$ N, upwards' % sci(q2 * E2, 2)),
    (r'$%s$ N，向下' % sci(E2 / q2, 2), r'$%s$ N, downwards' % sci(E2 / q2, 2)),
    (r'$%s$ N，向上' % sci(q2 / E2, 2), r'$%s$ N, upwards' % sci(q2 / E2, 2))],
   r'$F=qE=(4.0\times10^{-9})(2.5\times10^4)=%s$ N。負電荷所受的電力與電場方向相反，所以向下。$6.3\times10^{12}$ 和 $1.6\times10^{-13}$ 是用除法代替乘法。' % sci(q2 * E2, 2),
   r'$F=qE=(4.0\times10^{-9})(2.5\times10^4)=%s$ N. The force on a negative charge is opposite to the field, so it is downwards. $6.3\times10^{12}$ and $1.6\times10^{-13}$ divide instead of multiplying.' % sci(q2 * E2, 2))

V3 = 2.0e3
mc(T, 1, r'在真空中，一粒電子由靜止開始，在兩塊平行金屬板之間由負極板加速到正極板。兩板之間的電壓為 2.0 kV。電子到達正極板時的動能是多少？（電子電荷 $=-1.60\times10^{-19}$ C）',
   r'In a vacuum, an electron starts from rest and is accelerated from the negative plate to the positive plate of a pair of parallel plates. The p.d. across the plates is 2.0 kV. What is the kinetic energy of the electron when it reaches the positive plate? (electron charge $=-1.60\times10^{-19}$ C)',
   r'$%s$ J' % sci(QE * V3, 2), [r'$%s$ J' % sci(QE * 2.0, 2), r'$%s$ J' % sci(QE, 3), r'$%s$ J' % sci(V3 / QE, 3)],
   r'電場對電子所作的功 $=eV=(1.60\times10^{-19})(2.0\times10^3)=%s$ J，全部變為動能。$3.2\times10^{-19}$ J 是沒有把 kV 換成 V；$1.60\times10^{-19}$ J 只是電子電荷的數值；$1.25\times10^{22}$ 是用 $V$ 除以 $e$。' % sci(QE * V3, 2),
   r'Work done on the electron by the field $=eV=(1.60\times10^{-19})(2.0\times10^3)=%s$ J, all of which becomes kinetic energy. $3.2\times10^{-19}$ J does not convert kV to V; $1.60\times10^{-19}$ J is just the electronic charge; $1.25\times10^{22}$ divides $V$ by $e$.' % sci(QE * V3, 2))


def fig_u4():
    b = PIC + hplates(0, 4.0, 1.5, 0, '+', '-')
    b += r'\filldraw[fill=white,thick] (-1.0,0.75) circle (0.12);' + r'\node[above,inner sep=3pt] at (-1.0,0.85) {$\alpha$};'
    b += r'\draw[->,thick] (-0.8,0.75) -- (-0.2,0.75);'
    return b + END


mc(T, 1, r'一粒 $\alpha$ 粒子（帶正電）水平地射入兩塊水平金屬板之間，上板帶正電，下板帶負電，如圖所示。不計重力。$\alpha$ 粒子在兩板之間的路徑是怎樣的？',
   r'An $\alpha$ particle (positively charged) is projected horizontally into the region between two horizontal metal plates. The upper plate is positive and the lower plate is negative, as shown. Neglect gravity. What is the path of the $\alpha$ particle between the plates?',
   ('向下彎的拋物線', 'A parabola curving downwards'),
   [('向上彎的拋物線', 'A parabola curving upwards'), ('向下彎的圓弧', 'A circular arc curving downwards'), ('不偏轉的直線', 'A straight line without deflection')],
   r'電場由上板指向下板，正電荷受向下的恆力，而水平速度不變，情況與拋體運動相同，所以路徑是向下彎的拋物線。受恆力不會做圓周運動；向上彎是負電荷的情況。',
   r'The field points from the upper plate to the lower plate, so the positive particle feels a constant downward force while its horizontal velocity is unchanged. As in projectile motion, the path is a parabola curving downwards. A constant force does not give circular motion; curving upwards would be for a negative charge.',
   fig=fig_u4())

mc(T, 1, r'一粒帶負電的塵粒在兩塊垂直放置的平行金屬板之間，由靜止開始向左板加速移動。下列哪一項正確？',
   r'A negatively charged dust particle between two vertical parallel metal plates starts from rest and accelerates towards the left plate. Which of the following is correct?',
   ('左板帶正電，電場由左指向右', 'The left plate is positive and the field points from left to right'),
   [('左板帶正電，電場由右指向左', 'The left plate is positive and the field points from right to left'),
    ('右板帶正電，電場由左指向右', 'The right plate is positive and the field points from left to right'),
    ('右板帶正電，電場由右指向左', 'The right plate is positive and the field points from right to left')],
   r'負電荷被吸向正極板，所以左板帶正電。電場由正極板指向負極板，即由左指向右（與負電荷受力方向相反）。',
   r'A negative charge is attracted to the positive plate, so the left plate is positive. The field points from the positive plate to the negative plate, i.e. from left to right (opposite to the force on the negative charge).')

mc(T, 2, r'兩塊平行金屬板相距 1.5 cm，連接到電壓為 $V$ 的電源，兩板之間的一個細小電荷所受的電力為 $F$。若把板距增至 6.0 cm，電源的電壓要調至多少，該電荷所受的電力才保持為 $F$？',
   r'Two parallel metal plates 1.5 cm apart are connected to a supply of p.d. $V$, and a small charge between the plates experiences an electric force $F$. If the separation is increased to 6.0 cm, to what value must the p.d. be adjusted so that the force on the charge remains $F$?',
   r'$4V$', [r'$\dfrac{V}{4}$', r'$16V$', r'$V$'],
   r'$F=qE=\dfrac{qV}{d}$；要 $F$ 不變，$\dfrac{V}{d}$ 須不變，所以新電壓 $=V\times\dfrac{6.0}{1.5}=4V$。$\dfrac{V}{4}$ 把比例倒轉；$16V$ 錯用了平方反比（點電荷的情況）；電壓不變時 $d$ 增大，電場減弱，電力會變小。',
   r'$F=qE=\dfrac{qV}{d}$; for $F$ to stay the same, $\dfrac{V}{d}$ must stay the same, so the new p.d. $=V\times\dfrac{6.0}{1.5}=4V$. $\dfrac{V}{4}$ inverts the ratio; $16V$ wrongly uses an inverse-square law (for point charges); if $V$ is unchanged, increasing $d$ weakens the field and the force decreases.')

m6, q6, d6 = 1.8e-15, 4 * QE, 7.0e-3
V6 = m6 * G * d6 / q6
mc(T, 2, r'一顆質量為 $1.8\times10^{-15}$ kg 的油滴帶有 4 粒多餘的電子，在兩塊相距 7.0 mm 的水平金屬板之間保持靜止。兩板之間的電壓是多少？（$g=9.81$ m s$^{-2}$；電子電荷 $=-1.60\times10^{-19}$ C）',
   r'An oil drop of mass $1.8\times10^{-15}$ kg carries 4 excess electrons. It stays at rest between two horizontal metal plates 7.0 mm apart. What is the p.d. across the plates? ($g=9.81$ m s$^{-2}$; electron charge $=-1.60\times10^{-19}$ C)',
   r'%s V' % sf(V6, 3), [r'%s V' % sf(V6 / G, 3), r'$%s$ V' % sci(V6 * 1000, 3), r'%s V' % sf(V6 * 4, 3)],
   r'$q\dfrac{V}{d}=mg$，$q=4\times1.60\times10^{-19}=6.4\times10^{-19}$ C，$V=\dfrac{mgd}{q}=\dfrac{(1.8\times10^{-15})(9.81)(7.0\times10^{-3})}{6.4\times10^{-19}}=%s$ V。%s V 漏了 $g$；$%s$ V 沒有把 mm 換成 m；%s V 只用了一粒電子的電荷。' % (sf(V6, 3), sf(V6 / G, 3), sci(V6 * 1000, 3), sf(V6 * 4, 3)),
   r'$q\dfrac{V}{d}=mg$ with $q=4\times1.60\times10^{-19}=6.4\times10^{-19}$ C, so $V=\dfrac{mgd}{q}=\dfrac{(1.8\times10^{-15})(9.81)(7.0\times10^{-3})}{6.4\times10^{-19}}=%s$ V. %s V omits $g$; $%s$ V does not convert mm to m; %s V uses the charge of one electron only.' % (sf(V6, 3), sf(V6 / G, 3), sci(V6 * 1000, 3), sf(V6 * 4, 3)))

m7, d7, V7 = 6.4e-15, 5.0e-3, 980
n7 = m7 * G * d7 / V7 / QE
chk(round(n7), 2)
mc(T, 2, r'一顆質量為 $6.4\times10^{-15}$ kg 的油滴在兩塊相距 5.0 mm 的水平金屬板之間保持靜止。上板帶正電，兩板之間的電壓為 980 V。下列哪一項正確描述這顆油滴？（$g=9.81$ m s$^{-2}$；電子電荷 $=-1.60\times10^{-19}$ C）',
   r'An oil drop of mass $6.4\times10^{-15}$ kg stays at rest between two horizontal metal plates 5.0 mm apart. The upper plate is positive and the p.d. across the plates is 980 V. Which of the following correctly describes the oil drop? ($g=9.81$ m s$^{-2}$; electron charge $=-1.60\times10^{-19}$ C)',
   ('帶負電，有 2 粒多餘的電子', 'Negative, with 2 excess electrons'),
   [('帶正電，缺少 2 粒電子', 'Positive, with 2 electrons missing'),
    ('帶負電，有 2000 粒多餘的電子', 'Negative, with 2000 excess electrons'),
    ('帶正電，缺少 2000 粒電子', 'Positive, with 2000 electrons missing')],
   r'電力須向上，而電場向下（上板帶正電），所以油滴帶負電。$q=\dfrac{mgd}{V}=\dfrac{(6.4\times10^{-15})(9.81)(5.0\times10^{-3})}{980}=3.2\times10^{-19}$ C，即 2 粒電子。2000 是沒有把 mm 換成 m。',
   r'The electric force must be upwards while the field is downwards (upper plate positive), so the drop is negative. $q=\dfrac{mgd}{V}=\dfrac{(6.4\times10^{-15})(9.81)(5.0\times10^{-3})}{980}=3.2\times10^{-19}$ C, i.e. 2 electrons. 2000 comes from not converting mm to m.')

V8 = 200
v8 = math.sqrt(2 * QE * V8 / ME)
mc(T, 2, r'一粒電子由靜止開始，經 200 V 的電壓加速。電子最後的速率是多少？（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
   r'An electron starting from rest is accelerated through a p.d. of 200 V. What is its final speed? (electron charge $=-1.60\times10^{-19}$ C; electron mass $=9.11\times10^{-31}$ kg)',
   r'$%s$ m s$^{-1}$' % sci(v8, 3), [r'$%s$ m s$^{-1}$' % sci(v8 ** 2, 3), r'$%s$ m s$^{-1}$' % sci(v8 / math.sqrt(2), 3), r'$%s$ m s$^{-1}$' % sci(math.sqrt(2 * QE * V8 / MP), 3)],
   r'$\dfrac12mv^2=eV$，$v=\sqrt{\dfrac{2eV}{m}}=\sqrt{\dfrac{2(1.60\times10^{-19})(200)}{9.11\times10^{-31}}}=%s$ m s$^{-1}$。$7.03\times10^{13}$ 是漏了開方；$5.93\times10^6$ 漏了 2；$1.96\times10^5$ 錯用了質子的質量。' % sci(v8, 3),
   r'$\dfrac12mv^2=eV$, so $v=\sqrt{\dfrac{2eV}{m}}=\sqrt{\dfrac{2(1.60\times10^{-19})(200)}{9.11\times10^{-31}}}=%s$ m s$^{-1}$. $7.03\times10^{13}$ forgets the square root; $5.93\times10^6$ omits the 2; $1.96\times10^5$ wrongly uses the mass of a proton.' % sci(v8, 3))

z, e = stmt(['兩者向相反方向移動。', '兩者到達極板時的動能相等。', '兩者同時到達極板。'],
            ['They move in opposite directions.', 'They have equal kinetic energies when they reach a plate.', 'They reach the plates at the same time.'])
mcs(T, 2, r'在真空中，兩塊平行金屬板之間的電壓為 $V$。一粒質子和一粒電子同時在兩板的正中由靜止釋放。不計重力，也不計兩粒子之間的相互作用。以下哪些陳述是正確的？' + z,
    r'In a vacuum, the p.d. across two parallel metal plates is $V$. A proton and an electron are released from rest at the same time at the point midway between the plates. Neglect gravity and the interaction between the two particles. Which of the following statements are correct?' + e,
    '12', ['123', '13', '2'],
    r'(1) 正確：質子受力與電場同向，移向負極板；電子受力與電場反向，移向正極板。(2) 正確：兩者各移過一半板距，電場所作的功都是 $eE\times\dfrac{d}{2}=\dfrac{eV}{2}$，與質量無關。(3) 錯誤：兩者所受電力大小相等，但電子質量小得多，加速度較大，先到達極板。',
    r'(1) Correct: the force on the proton is along the field, so it moves to the negative plate; the force on the electron is opposite to the field, so it moves to the positive plate. (2) Correct: each moves through half the separation, so the work done by the field on each is $eE\times\dfrac{d}{2}=\dfrac{eV}{2}$, independent of mass. (3) Wrong: the forces are equal in magnitude, but the electron has a much smaller mass and a larger acceleration, so it reaches its plate first.')

m10, q10u, V10, d10 = 0.40e-3, 12e-9, 3.0e3, 6.0e-2
F10 = q10u * V10 / d10
th10 = math.degrees(math.atan(F10 / (m10 * G)))
th10s = math.degrees(math.asin(F10 / (m10 * G)))
th10c = math.degrees(math.atan(q10u * V10 / 6.0 / (m10 * G)))
mc(T, 2, r'一個質量為 0.40 g、帶 $+12$ nC 的細小球用絕緣線懸掛在兩塊垂直的平行金屬板之間。兩板相距 6.0 cm，電壓為 3.0 kV，如圖所示（圖不按比例）。小球靜止時，絕緣線與垂直線的夾角 $\theta$ 是多少？（$g=9.81$ m s$^{-2}$）',
   r'A small ball of mass 0.40 g carrying $+12$ nC hangs on an insulating thread between two vertical parallel metal plates. The plates are 6.0 cm apart with a p.d. of 3.0 kV, as shown (not to scale). When the ball is at rest, what is the angle $\theta$ between the thread and the vertical? ($g=9.81$ m s$^{-2}$)',
   r'$%s^\circ$' % dg(th10), [r'$%s^\circ$' % dg(th10s), r'$%s^\circ$' % dg(90 - th10), r'$%s^\circ$' % sf(th10c, 2)],
   r'$E=\dfrac{3.0\times10^3}{0.060}=5.0\times10^4$ N C$^{-1}$，$F=qE=6.0\times10^{-4}$ N；$\tan\theta=\dfrac{F}{mg}=\dfrac{6.0\times10^{-4}}{(0.40\times10^{-3})(9.81)}$，$\theta=%s^\circ$。$8.8^\circ$ 錯用了 $\sin\theta$；$81.3^\circ$ 是與水平線的夾角；$0.088^\circ$ 沒有把 cm 換成 m。' % dg(th10),
   r'$E=\dfrac{3.0\times10^3}{0.060}=5.0\times10^4$ N C$^{-1}$ and $F=qE=6.0\times10^{-4}$ N; $\tan\theta=\dfrac{F}{mg}=\dfrac{6.0\times10^{-4}}{(0.40\times10^{-3})(9.81)}$, so $\theta=%s^\circ$. $8.8^\circ$ wrongly uses $\sin\theta$; $81.3^\circ$ is the angle with the horizontal; $0.088^\circ$ does not convert cm to m.' % dg(th10),
   **F2(lambda L: fig_hang(L, 12, '6.0 cm')))

z, e = stmt(['把兩板之間的電壓加倍，兩板距離不變。', '把兩板的距離減半，電壓不變。', '把兩板的距離和電壓都加倍。'],
            ['Doubling the p.d. across the plates, keeping the separation unchanged.', 'Halving the separation of the plates, keeping the p.d. unchanged.', 'Doubling both the separation and the p.d.'])
mcs(T, 2, r'一粒電子在兩塊平行金屬板之間。以下哪些改變會令電子的加速度加倍？' + z,
    r'An electron is between two parallel metal plates. Which of the following changes would double the acceleration of the electron?' + e,
    '12', ['123', '1', '23'],
    r'$a=\dfrac{eE}{m}=\dfrac{eV}{md}$。(1) $V$ 加倍，$a$ 加倍。(2) $d$ 減半，$a$ 加倍。(3) $\dfrac{2V}{2d}=\dfrac{V}{d}$，$a$ 不變。',
    r'$a=\dfrac{eE}{m}=\dfrac{eV}{md}$. (1) Doubling $V$ doubles $a$. (2) Halving $d$ doubles $a$. (3) $\dfrac{2V}{2d}=\dfrac{V}{d}$, so $a$ is unchanged.')

q12, V12, d12 = 3.0e-9, 1.5e3, 3.0e-2
W12 = q12 * V12 / d12 * (d12 / 2)
mc(T, 2, r'兩塊平行金屬板相距 3.0 cm，電壓為 1.5 kV。一個 $+3.0$ nC 的細小電荷由正極板移到兩板的正中。電場對該電荷所作的功是多少？',
   r'Two parallel metal plates 3.0 cm apart have a p.d. of 1.5 kV. A small charge of $+3.0$ nC moves from the positive plate to the point midway between the plates. How much work is done on the charge by the electric field?',
   r'$%s$ J' % sci(W12, 3), [r'$%s$ J' % sci(2 * W12, 3), r'$%s$ J' % sci(q12 * V12 / d12, 3), r'$%s$ J' % sci(W12 / 1000, 3)],
   r'$F=qE=(3.0\times10^{-9})\left(\dfrac{1.5\times10^3}{0.030}\right)=1.50\times10^{-4}$ N；$W=F\times0.015=%s$ J。$4.50\times10^{-6}$ J 是移過整個板距；$1.50\times10^{-4}$ 只是電力，漏乘距離；$2.25\times10^{-9}$ J 沒有把 kV 換成 V。' % sci(W12, 3),
   r'$F=qE=(3.0\times10^{-9})\left(\dfrac{1.5\times10^3}{0.030}\right)=1.50\times10^{-4}$ N; $W=F\times0.015=%s$ J. $4.50\times10^{-6}$ J is for the full separation; $1.50\times10^{-4}$ is just the force, not multiplied by the distance; $2.25\times10^{-9}$ J does not convert kV to V.' % sci(W12, 3))

z, e = stmt(['電子越接近負極板，所受的電力越大。', '電子的加速度保持不變。', '電子所得的動能與它移動的距離成正比。'],
            ['The closer the electron is to the negative plate, the greater the electric force on it.', 'The acceleration of the electron is constant.', 'The kinetic energy gained by the electron is proportional to the distance it has moved.'])
mcs(T, 2, r'在真空中，一粒電子在兩塊平行金屬板之間的負極板由靜止釋放，然後移向正極板。不計重力。以下哪些陳述是正確的？' + z,
    r'In a vacuum, an electron is released from rest at the negative plate of a pair of parallel metal plates and moves towards the positive plate. Neglect gravity. Which of the following statements are correct?' + e,
    '23', ['123', '12', '2'],
    r'(1) 錯誤：兩板之間是均勻電場，電力 $eE$ 處處相同。(2) 正確：恆力產生恆定加速度。(3) 正確：動能 $=$ 電力所作的功 $=eEx\propto x$。',
    r'(1) Wrong: the field between the plates is uniform, so the force $eE$ is the same everywhere. (2) Correct: a constant force gives a constant acceleration. (3) Correct: kinetic energy $=$ work done by the force $=eEx\propto x$.')

z, e = stmt(['增加兩板之間的電壓，板距不變。', '減小板距，電壓不變。', '增加板距，並調節電壓使電場強度不變。'],
            ['Increasing the p.d. across the plates, with the separation unchanged.', 'Decreasing the separation, with the p.d. unchanged.', 'Increasing the separation and adjusting the p.d. so that the field strength is unchanged.'])
mcs(T, 3, r'在真空中，一粒電子在兩塊平行金屬板的負極板由靜止釋放，加速至正極板。以下哪些改變會令電子到達正極板時的速率增加？' + z,
    r'In a vacuum, an electron is released from rest at the negative plate of a pair of parallel metal plates and is accelerated to the positive plate. Which of the following changes would increase the speed of the electron on reaching the positive plate?' + e,
    '13', ['12', '123', '3'],
    r'電子所得的動能 $=eV=eEd$。(1) $V$ 增加，動能增加。(2) $V$ 不變時動能不變；電場雖然增強，但加速的距離縮短了。(3) $E$ 不變而 $d$ 增加，$V=Ed$ 增加，動能增加。',
    r'Kinetic energy gained $=eV=eEd$. (1) $V$ increases, so the kinetic energy increases. (2) With $V$ unchanged the kinetic energy is unchanged; the field is stronger but the accelerating distance is shorter. (3) With $E$ unchanged and $d$ increased, $V=Ed$ increases, so the kinetic energy increases.')

n14 = 1 / (500 / 400 - 1)
chk(n14, 4)
mc(T, 3, r'一顆帶負電的油滴在兩塊水平金屬板之間。兩板之間的電壓為 500 V 時，油滴保持靜止。後來油滴多吸附了一粒電子，要把電壓調低至 400 V，油滴才再次保持靜止。油滴原來帶有多少粒多餘的電子？',
   r'A negatively charged oil drop is between two horizontal metal plates. When the p.d. across the plates is 500 V, the drop stays at rest. Later the drop picks up one more electron, and the p.d. has to be reduced to 400 V for the drop to stay at rest again. How many excess electrons did the drop carry originally?',
   '4', ['5', '1', '9'],
   r'平衡時 $q\dfrac{V}{d}=mg$，所以 $qV$ 不變：$n(500)=(n+1)(400)$，$n=4$。5 是吸附電子後的數目；1 只是增加的數目；9 是兩者相加。',
   r'At balance $q\dfrac{V}{d}=mg$, so $qV$ is constant: $n(500)=(n+1)(400)$, giving $n=4$. 5 is the number after picking up the electron; 1 is just the increase; 9 adds the two.')

mc(T, 3, r'一顆帶電油滴在兩塊水平金屬板之間。兩板之間的電壓為 600 V 時，油滴以 $0.5g$ 的加速度向上加速（$g$ 為重力加速度）。電壓要調至多少，油滴才可以保持靜止？',
   r'A charged oil drop is between two horizontal metal plates. When the p.d. across the plates is 600 V, the drop accelerates upwards with an acceleration of $0.5g$ ($g$ is the acceleration due to gravity). To what value should the p.d. be adjusted so that the drop stays at rest?',
   '400 V', ['300 V', '900 V', '1200 V'],
   r'600 V 時：$F_E-mg=m(0.5g)$，$F_E=1.5mg$。平衡時 $F_E^{\prime}=mg$，而 $F_E\propto V$，所以 $V=\dfrac{600}{1.5}=400$ V。300 V 是直接把電壓減半；900 V 是乘以 1.5；1200 V 是把 0.5 倒轉。',
   r'At 600 V: $F_E-mg=m(0.5g)$, so $F_E=1.5mg$. At balance $F_E^{\prime}=mg$ and $F_E\propto V$, so $V=\dfrac{600}{1.5}=400$ V. 300 V simply halves the p.d.; 900 V multiplies by 1.5; 1200 V inverts the 0.5.')

# ---------- SQ（uniform）----------
V, d, qd = 2.0e3, 4.0e-2, 3.2e-18
E = V / d
F = qd * E
sq(T, 1, r'兩塊水平的平行金屬板相距 4.0 cm，連接到 2.0 kV 的 E.H.T. 電源，上板帶正電，如圖所示。一粒帶 $-3.2\times10^{-18}$ C 的塵粒在兩板之間的 P 點。',
   r'Two horizontal parallel metal plates 4.0 cm apart are connected to a 2.0 kV E.H.T. supply, with the upper plate positive, as shown. A dust particle carrying $-3.2\times10^{-18}$ C is at point P between the plates.',
   [P(2, 0, r'在圖上繪畫兩板之間的電場線（包括板邊附近）。', r'On the figure, sketch the electric field lines between the plates (including near the edges).',
      r'兩板之間為平行、等距、垂直於板的直線，箭咀向下 \quad 1\\板邊的電場線向外彎曲 \quad 1',
      r'Between the plates: parallel, equally spaced lines perpendicular to the plates, with arrows pointing downwards \quad 1\\Lines bulge outwards at the edges \quad 1', '1+1'),
    P(2, 2, r'求兩板之間的電場強度。', r'Find the electric field strength between the plates.',
      r'$E=\dfrac{V}{d}=\dfrac{2.0\times10^3}{0.040}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E, 2),
      r'$E=\dfrac{V}{d}=\dfrac{2.0\times10^3}{0.040}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E, 2), '1M+1A'),
    P(2, 2, r'求塵粒所受電力的大小及方向。', r'Find the magnitude and direction of the electric force on the dust particle.',
      r'$F=qE=(3.2\times10^{-18})(5.0\times10^4)=%s$ N \quad 1A\\方向向上 \quad 1' % sci(F, 2),
      r'$F=qE=(3.2\times10^{-18})(5.0\times10^4)=%s$ N \quad 1A\\Upwards \quad 1' % sci(F, 2), '1A+1')],
   fig=fig_hplates_eht(dot(1.8, 0.7, 'P', 'right'), '4.0 cm'))

V, d = 150, 1.0e-2
E = V / d
F = QE * E
a = F / ME
KE = QE * V
v = math.sqrt(2 * KE / ME)
sq(T, 2, r'在真空中，兩塊平行金屬板相距 1.0 cm，兩板之間的電壓為 150 V。一粒電子在負極板由靜止釋放。不計重力。（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
   r'In a vacuum, two parallel metal plates are 1.0 cm apart with a p.d. of 150 V across them. An electron is released from rest at the negative plate. Neglect gravity. (electron charge $=-1.60\times10^{-19}$ C; electron mass $=9.11\times10^{-31}$ kg)',
   [P(2, 2, r'求電子所受電力的大小。', r'Find the magnitude of the electric force on the electron.',
      r'$E=\dfrac{150}{0.010}=1.5\times10^4$ N C$^{-1}$ \quad 1M\\$F=eE=%s$ N \quad 1A' % sci(F, 2),
      r'$E=\dfrac{150}{0.010}=1.5\times10^4$ N C$^{-1}$ \quad 1M\\$F=eE=%s$ N \quad 1A' % sci(F, 2), '1M+1A'),
    P(1, 2, r'求電子的加速度。', r'Find the acceleration of the electron.',
      r'$a=\dfrac{F}{m}=%s$ m s$^{-2}$ \quad 1A' % sci(a, 3), r'$a=\dfrac{F}{m}=%s$ m s$^{-2}$ \quad 1A' % sci(a, 3), '1A'),
    P(2, 2, r'求電子到達正極板時的動能。', r'Find the kinetic energy of the electron when it reaches the positive plate.',
      r'動能 $=$ 電場所作的功 $=eV$ \quad 1M\\$=(1.60\times10^{-19})(150)=%s$ J \quad 1A' % sci(KE, 2),
      r'Kinetic energy $=$ work done by the field $=eV$ \quad 1M\\$=(1.60\times10^{-19})(150)=%s$ J \quad 1A' % sci(KE, 2), '1M+1A'),
    P(2, 2, r'求電子到達正極板時的速率。', r'Find the speed of the electron when it reaches the positive plate.',
      r'$\dfrac12(9.11\times10^{-31})v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(KE, 2), sci(v, 3)),
      r'$\dfrac12(9.11\times10^{-31})v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(KE, 2), sci(v, 3)), '1M+1A')])


def fig_ink(L):
    t = {'zh': ('噴嘴', '紙張', '墨滴'), 'en': ('nozzle', 'paper', 'ink drop')}[L]
    b = PIC + hplates(0, 3.2, 1.4, 0, '+', '-')
    b += r'\draw[thick,fill=gray!20] (-1.9,0.5) -- (-1.1,0.6) -- (-1.1,0.8) -- (-1.9,0.9) -- cycle; \node[below] at (-1.5,0.45) {%s};' % t[0]
    b += r'\filldraw (-0.6,0.7) circle (0.07); \node[above] at (-0.6,0.78) {%s};' % t[2]
    pts = [(x / 10, 0.7 + 0.045 * (x / 10) ** 2) for x in range(0, 33)]
    b += r'\draw[dashed] (-0.5,0.7) -- (0,0.7) -- %s;' % ' -- '.join('(%.3f,%.3f)' % p for p in pts)
    sl = 2 * 0.045 * 3.2
    b += r'\draw[dashed] (3.2,%.3f) -- (4.6,%.3f);' % (0.7 + 0.045 * 3.2 ** 2, 0.7 + 0.045 * 3.2 ** 2 + sl * 1.4)
    b += r'\draw[very thick] (4.7,-0.3) -- (4.7,2.4); \node[right] at (4.75,2.2) {%s};' % t[1]
    return b + END


sq(T, 1, r'圖中顯示一部噴墨打印機的一部分。帶電的墨滴以相同的速率水平射入兩塊水平偏轉板之間，上板帶正電，下板帶負電。圖中的虛線是一顆墨滴的路徑。不計重力。',
   r'The figure shows part of an ink-jet printer. Charged ink drops are projected horizontally at the same speed into the region between two horizontal deflecting plates. The upper plate is positive and the lower plate is negative. The dashed line shows the path of one ink drop. Neglect gravity.',
   [P(1, 1, r'這顆墨滴帶甚麼電荷？', r'What is the sign of the charge on this ink drop?',
      r'負電荷（被吸向正極板） \quad 1', r'Negative (it is attracted towards the positive plate) \quad 1', '1'),
    P(2, 2, r'描述墨滴在兩板之間及離開兩板後的路徑形狀，並解釋。', r'Describe the shape of the path of the drop between the plates and after it leaves the plates. Explain your answer.',
      r'兩板之間：拋物線，因為墨滴受垂直於初速的恆力 \quad 1\\離開兩板後：直線，因為不再受力 \quad 1',
      r'Between the plates: a parabola, because there is a constant force perpendicular to the initial velocity \quad 1\\After leaving: a straight line, because there is no longer any force \quad 1', '1+1'),
    P(1, 1, r'另一顆質量相同、但所帶電荷較多的墨滴以相同的速率射入。它在紙上的位置比原來的墨滴高還是低？', r'Another drop of the same mass but carrying more charge enters at the same speed. Does it land higher or lower on the paper than the first drop?',
      r'較高（電力較大，偏轉較多） \quad 1', r'Higher (larger force, so larger deflection) \quad 1', '1'),
    P(1, 1, r'若墨滴的速率增加，它的偏轉會怎樣改變？', r'If the speed of the drops is increased, how does the deflection change?',
      r'偏轉減小（在兩板之間的時間較短） \quad 1', r'The deflection decreases (it spends less time between the plates) \quad 1', '1')],
   **F2(fig_ink))

# US4 中：油滴實驗數據表
d = 6.0e-3
drops = [('A', 2.45e-15, 300), ('B', 3.92e-15, 721), ('C', 1.63e-15, 150)]
qs = {k: m * G * d / Vb for k, m, Vb in drops}
ns = {k: round(q / QE) for k, q in qs.items()}
chk(ns['A'], 3); chk(ns['B'], 2); chk(ns['C'], 4)
aA = G * (450 / 300 - 1)
sq(T, 2, r'在一個油滴實驗中，兩塊水平金屬板相距 6.0 mm。一名學生調節兩板之間的電壓，令帶負電的油滴保持靜止。下表是三顆油滴的數據。（$g=9.81$ m s$^{-2}$；電子電荷 $=-1.60\times10^{-19}$ C）',
   r'In an oil-drop experiment, two horizontal metal plates are 6.0 mm apart. A student adjusts the p.d. across the plates so that a negatively charged oil drop stays at rest. The table gives the data for three drops. ($g=9.81$ m s$^{-2}$; electron charge $=-1.60\times10^{-19}$ C)',
   [P(1, 2, r'上板應帶正電還是負電？解釋你的答案。', r'Should the upper plate be positive or negative? Explain your answer.',
      r'正電；電力須向上平衡重量，負電荷受力與電場方向相反，所以電場要向下 \quad 1',
      r'Positive; the electric force must be upwards to balance the weight, and the force on a negative charge is opposite to the field, so the field must point downwards \quad 1', '1'),
    P(2, 3, r'求油滴 A 所帶的電荷。', r'Find the charge on drop A.',
      r'$q\dfrac{V}{d}=mg$，$q=\dfrac{(2.45\times10^{-15})(9.81)(6.0\times10^{-3})}{300}$ \quad 1M\\$=%s$ C \quad 1A' % sci(qs['A'], 3),
      r'$q\dfrac{V}{d}=mg$, $q=\dfrac{(2.45\times10^{-15})(9.81)(6.0\times10^{-3})}{300}$ \quad 1M\\$=%s$ C \quad 1A' % sci(qs['A'], 3), '1M+1A'),
    P(2, 3, r'求油滴 B 和 C 所帶的電荷，並由此說明油滴所帶的電荷都是電子電荷的整數倍。', r'Find the charges on drops B and C, and hence show that the charges on the drops are all integral multiples of the electronic charge.',
      r'B：$%s$ C，C：$%s$ C \quad 1A\\A、B、C 分別約為 $%de$、$%de$、$%de$，都是 $e$ 的整數倍 \quad 1' % (sci(qs['B'], 3), sci(qs['C'], 3), ns['A'], ns['B'], ns['C']),
      r'B: $%s$ C, C: $%s$ C \quad 1A\\A, B and C are about $%de$, $%de$ and $%de$, all integral multiples of $e$ \quad 1' % (sci(qs['B'], 3), sci(qs['C'], 3), ns['A'], ns['B'], ns['C']), '1A+1'),
    P(2, 3, r'若把兩板之間的電壓突然增至 450 V，求油滴 A 的加速度。', r'If the p.d. is suddenly increased to 450 V, find the acceleration of drop A.',
      r'電力 $=\dfrac{450}{300}mg=1.5mg$，$ma=1.5mg-mg$ \quad 1M\\$a=0.5g=%s$ m s$^{-2}$，向上 \quad 1A' % sf(aA, 3),
      r'Electric force $=\dfrac{450}{300}mg=1.5mg$, $ma=1.5mg-mg$ \quad 1M\\$a=0.5g=%s$ m s$^{-2}$, upwards \quad 1A' % sf(aA, 3), '1M+1A')],
   fig_zh=table([('油滴', ['A', 'B', 'C']), ('質量 / $10^{-15}$ kg', ['2.45', '3.92', '1.63']), ('平衡時的電壓 / V', ['300', '721', '150'])], hw=3.4, cw=1.3),
   fig_en=table([('drop', ['A', 'B', 'C']), ('mass / $10^{-15}$ kg', ['2.45', '3.92', '1.63']), ('balancing p.d. / V', ['300', '721', '150'])], hw=3.4, cw=1.3))

# US5 中：懸掛小球
m, d, V, th = 0.25e-3, 5.0e-2, 3.0e3, 7.0
Fe = m * G * math.tan(math.radians(th))
E = V / d
q = Fe / E
th2 = math.degrees(math.atan(2 * math.tan(math.radians(th))))
sq(T, 2, r'一個質量為 0.25 g 的細小導電球用絕緣線懸掛在兩塊垂直的平行金屬板之間。兩板相距 5.0 cm，連接到 3.0 kV 的 E.H.T. 電源，左板帶正電。小球靜止時偏向右板，絕緣線與垂直線成 $7.0^\circ$，如圖所示（圖不按比例）。（$g=9.81$ m s$^{-2}$）',
   r'A small conducting ball of mass 0.25 g hangs on an insulating thread between two vertical parallel metal plates. The plates are 5.0 cm apart and connected to a 3.0 kV E.H.T. supply, with the left plate positive. At rest the ball is displaced towards the right plate and the thread makes $7.0^\circ$ with the vertical, as shown (not to scale). ($g=9.81$ m s$^{-2}$)',
   [P(2, 2, r'小球帶甚麼電荷？指出作用於小球的三個力。', r'What is the sign of the charge on the ball? Name the three forces acting on the ball.',
      r'正電荷（受力方向與電場相同，向右） \quad 1\\重量（向下）、絕緣線的張力、水平的電力 \quad 1',
      r'Positive (the force on it is to the right, in the direction of the field) \quad 1\\Weight (downwards), tension in the thread, horizontal electric force \quad 1', '1+1'),
    P(2, 3, r'求作用於小球的電力。', r'Find the electric force on the ball.',
      r'$F=mg\tan7.0^\circ=(0.25\times10^{-3})(9.81)\tan7.0^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sci(Fe, 3),
      r'$F=mg\tan7.0^\circ=(0.25\times10^{-3})(9.81)\tan7.0^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sci(Fe, 3), '1M+1A'),
    P(2, 3, r'求小球所帶的電荷。', r'Find the charge on the ball.',
      r'$E=\dfrac{3.0\times10^3}{0.050}=%s$ N C$^{-1}$ \quad 1M\\$q=\dfrac{F}{E}=%s$ C \quad 1A' % (sci(E, 2), sci(q, 3)),
      r'$E=\dfrac{3.0\times10^3}{0.050}=%s$ N C$^{-1}$ \quad 1M\\$q=\dfrac{F}{E}=%s$ C \quad 1A' % (sci(E, 2), sci(q, 3)), '1M+1A'),
    P(2, 3, r'若把電壓增至 6.0 kV（板距不變，小球不接觸板），求絕緣線與垂直線的新夾角。', r'If the p.d. is increased to 6.0 kV (same separation, the ball does not touch a plate), find the new angle between the thread and the vertical.',
      r'電場加倍，電力加倍：$\tan\theta^{\prime}=2\tan7.0^\circ$ \quad 1M\\$\theta^{\prime}=%s^\circ$ \quad 1A' % dg(th2),
      r'The field and hence the electric force double: $\tan\theta^{\prime}=2\tan7.0^\circ$ \quad 1M\\$\theta^{\prime}=%s^\circ$ \quad 1A' % dg(th2), '1M+1A')],
   **F2(lambda L: fig_hang(L, 7.0 * 2, '5.0 cm')))

# US6 中：電子槍
V = 1.2e3
KE = QE * V
v = math.sqrt(2 * KE / ME)
sq(T, 2, r'在一支已抽真空的電子槍中，電子由陰極（近乎靜止）出發，被陰極與陽極之間 1.2 kV 的電壓加速。（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
   r'In an evacuated electron gun, electrons leave the cathode (almost at rest) and are accelerated by a p.d. of 1.2 kV between the cathode and the anode. (electron charge $=-1.60\times10^{-19}$ C; electron mass $=9.11\times10^{-31}$ kg)',
   [P(1, 2, r'求電子到達陽極時的動能。', r'Find the kinetic energy of an electron when it reaches the anode.',
      r'$eV=(1.60\times10^{-19})(1.2\times10^3)=%s$ J \quad 1A' % sci(KE, 3), r'$eV=(1.60\times10^{-19})(1.2\times10^3)=%s$ J \quad 1A' % sci(KE, 3), '1A'),
    P(2, 2, r'求電子到達陽極時的速率。', r'Find the speed of an electron when it reaches the anode.',
      r'$\dfrac12(9.11\times10^{-31})v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(KE, 3), sci(v, 3)),
      r'$\dfrac12(9.11\times10^{-31})v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(KE, 3), sci(v, 3)), '1M+1A'),
    P(2, 3, r'若把陰極與陽極的距離減半，電壓不變，電子到達陽極時的速率會怎樣改變？解釋你的答案。', r'If the distance between the cathode and the anode is halved with the same p.d., how does the speed of the electrons on reaching the anode change? Explain your answer.',
      r'不變 \quad 1\\電子所得動能 $=eV$，只取決於電壓，與距離無關（電場加倍但距離減半，作功不變） \quad 1',
      r'Unchanged \quad 1\\The kinetic energy gained $=eV$ depends only on the p.d., not on the distance (the field doubles but the distance halves, so the work done is the same) \quad 1', '1+1'),
    P(1, 2, r'在 (c) 的情況下，電子由陰極到達陽極所需的時間會怎樣改變？', r'In the situation of (c), how does the time taken by an electron to travel from the cathode to the anode change?',
      r'減半（平均速率不變而距離減半） \quad 1', r'It is halved (the average speed is the same but the distance is halved) \quad 1', '1')])

# US7 中：質子與 α 粒子
V, d = 4.0e3, 2.5e-2
Ma = 6.64e-27
E = V / d
Fp, Fa = QE * E, 2 * QE * E
ap, aa = Fp / MP, Fa / Ma
tp = math.sqrt(2 * d / ap)
sq(T, 2, r'在真空中，兩塊平行金屬板相距 2.5 cm，兩板之間的電壓為 4.0 kV。一粒質子（電荷 $+e$，質量 $1.67\times10^{-27}$ kg）和一粒 $\alpha$ 粒子（電荷 $+2e$，質量 $6.64\times10^{-27}$ kg）分別在正極板由靜止釋放。不計重力。（$e=1.60\times10^{-19}$ C）',
   r'In a vacuum, two parallel metal plates are 2.5 cm apart with a p.d. of 4.0 kV across them. A proton (charge $+e$, mass $1.67\times10^{-27}$ kg) and an $\alpha$ particle (charge $+2e$, mass $6.64\times10^{-27}$ kg) are each released from rest at the positive plate. Neglect gravity. ($e=1.60\times10^{-19}$ C)',
   [P(2, 2, r'求兩板之間的電場強度，以及質子和 $\alpha$ 粒子各自所受電力的大小。', r'Find the electric field strength between the plates and the magnitude of the electric force on each of the proton and the $\alpha$ particle.',
      r'$E=\dfrac{4.0\times10^3}{0.025}=%s$ N C$^{-1}$ \quad 1A\\質子：$eE=%s$ N；$\alpha$ 粒子：$2eE=%s$ N \quad 1A' % (sci(E, 2), sci(Fp, 3), sci(Fa, 3)),
      r'$E=\dfrac{4.0\times10^3}{0.025}=%s$ N C$^{-1}$ \quad 1A\\Proton: $eE=%s$ N; $\alpha$ particle: $2eE=%s$ N \quad 1A' % (sci(E, 2), sci(Fp, 3), sci(Fa, 3)), '1A+1A'),
    P(2, 3, r'求兩粒子的加速度。', r'Find the accelerations of the two particles.',
      r'質子：$a=\dfrac{%s}{1.67\times10^{-27}}=%s$ m s$^{-2}$ \quad 1A\\$\alpha$ 粒子：$a=\dfrac{%s}{6.64\times10^{-27}}=%s$ m s$^{-2}$ \quad 1A' % (sci(Fp, 3), sci(ap, 3), sci(Fa, 3), sci(aa, 3)),
      r'Proton: $a=\dfrac{%s}{1.67\times10^{-27}}=%s$ m s$^{-2}$ \quad 1A\\$\alpha$ particle: $a=\dfrac{%s}{6.64\times10^{-27}}=%s$ m s$^{-2}$ \quad 1A' % (sci(Fp, 3), sci(ap, 3), sci(Fa, 3), sci(aa, 3)), '1A+1A'),
    P(2, 3, r'求質子由正極板到達負極板所需的時間。', r'Find the time taken by the proton to travel from the positive plate to the negative plate.',
      r'$s=\dfrac12at^2$：$0.025=\dfrac12(%s)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sci(ap, 3), sci(tp, 3)),
      r'$s=\dfrac12at^2$: $0.025=\dfrac12(%s)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sci(ap, 3), sci(tp, 3)), '1M+1A'),
    P(1, 1, r'$\alpha$ 粒子與質子到達負極板時的動能之比是多少？', r'What is the ratio of the kinetic energy of the $\alpha$ particle to that of the proton on reaching the negative plate?',
      r'$2:1$（動能 $=$ 電力所作的功 $=qEd$，$\alpha$ 粒子的電荷是質子的 2 倍） \quad 1', r'$2:1$ (kinetic energy $=$ work done by the electric force $=qEd$, and the charge of the $\alpha$ particle is twice that of the proton) \quad 1', '1')])

# US8 中：空氣淨化機
V, d = 5.0e3, 2.0e-2
qd, md = 30 * QE, 1.5e-15
E = V / d
F = qd * E
W = md * G
ad = F / md


def fig_air(L):
    t = {'zh': ('空氣', '塵粒'), 'en': ('air', 'dust particle')}[L]
    b = PIC + vplates(0, 2.4, 0, 3.0, '+', '-', labs=('X', 'Y'))
    for x in (0.7, 1.7):
        b += mid_arrow(x, -1.0, x, -0.1)
    b += r'\node[below] at (1.2,-1.0) {%s};' % t[0]
    b += r'\filldraw (1.2,1.4) circle (0.06); \node[below,inner sep=3pt,font=\footnotesize] at (1.2,1.35) {%s};' % t[1]
    b += dim(0, 2.4, 3.55, '2.0 cm', 'above')
    return b + END


sq(T, 2, r'一部空氣淨化機內有兩塊垂直的平行金屬板 X 和 Y，相距 2.0 cm，兩板之間的電壓為 5.0 kV，X 帶正電。空氣向上流過兩板之間，空氣中的一粒塵粒帶有 30 粒多餘的電子，質量為 $1.5\times10^{-15}$ kg。（$g=9.81$ m s$^{-2}$；電子電荷 $=-1.60\times10^{-19}$ C）',
   r'An air purifier contains two vertical parallel metal plates X and Y, 2.0 cm apart, with a p.d. of 5.0 kV across them and X positive. Air flows upwards between the plates. A dust particle in the air carries 30 excess electrons and has a mass of $1.5\times10^{-15}$ kg. ($g=9.81$ m s$^{-2}$; electron charge $=-1.60\times10^{-19}$ C)',
   [P(1, 2, r'求兩板之間的電場強度。', r'Find the electric field strength between the plates.',
      r'$E=\dfrac{5.0\times10^3}{0.020}=%s$ N C$^{-1}$ \quad 1A' % sci(E, 2), r'$E=\dfrac{5.0\times10^3}{0.020}=%s$ N C$^{-1}$ \quad 1A' % sci(E, 2), '1A'),
    P(2, 2, r'求塵粒所受電力的大小。', r'Find the magnitude of the electric force on the dust particle.',
      r'$q=30\times1.60\times10^{-19}=4.8\times10^{-18}$ C \quad 1M\\$F=qE=%s$ N \quad 1A' % sci(F, 2),
      r'$q=30\times1.60\times10^{-19}=4.8\times10^{-18}$ C \quad 1M\\$F=qE=%s$ N \quad 1A' % sci(F, 2), '1M+1A'),
    P(2, 2, r'有人說計算塵粒的運動時，可以不理會它的重量。用計算支持這說法。', r'Someone says that the weight of the dust particle can be ignored when considering its motion. Support this with a calculation.',
      r'重量 $=mg=%s$ N \quad 1A\\電力約為重量的 %s 倍，所以重量可以不理會 \quad 1' % (sci(W, 3), sf(F / W, 2)),
      r'Weight $=mg=%s$ N \quad 1A\\The electric force is about %s times the weight, so the weight can be ignored \quad 1' % (sci(W, 3), sf(F / W, 2)), '1A+1'),
    P(2, 2, r'求塵粒因電力而產生的加速度，並指出方向。', r'Find the acceleration of the dust particle due to the electric force and state its direction.',
      r'$a=\dfrac{F}{m}=\dfrac{%s}{1.5\times10^{-15}}=%s$ m s$^{-2}$ \quad 1A\\方向水平，指向 X（正極板） \quad 1' % (sci(F, 2), sf(ad, 2)),
      r'$a=\dfrac{F}{m}=\dfrac{%s}{1.5\times10^{-15}}=%s$ m s$^{-2}$ \quad 1A\\Horizontal, towards X (the positive plate) \quad 1' % (sci(F, 2), sf(ad, 2)), '1A+1')],
   **F2(fig_air))

# US9 難：改變板距的油滴
V, d1, d2 = 350, 7.5e-3, 6.0e-3
a9 = G * (d1 / d2 - 1)
V9 = V * d2 / d1
m9 = 2.28e-15
q9 = m9 * G * d1 / V
chk(round(q9 / QE), 3)


def fig_u9():
    b = PIC + hplates(0, 4.0, 1.6, 0, '+', '-')
    b += r'\filldraw[fill=white,thick] (2.0,0.8) circle (0.09);'
    b += vdim(4.35, 0, 1.6, '7.5 mm')
    return b + END


sq(T, 3, r'一顆質量為 $2.28\times10^{-15}$ kg 的帶負電油滴在兩塊水平金屬板之間保持靜止。兩板相距 7.5 mm，電壓為 350 V。（$g=9.81$ m s$^{-2}$；電子電荷 $=-1.60\times10^{-19}$ C）',
   r'A negatively charged oil drop of mass $2.28\times10^{-15}$ kg stays at rest between two horizontal metal plates. The plates are 7.5 mm apart with a p.d. of 350 V. ($g=9.81$ m s$^{-2}$; electron charge $=-1.60\times10^{-19}$ C)',
   [P(2, 3, r'求油滴所帶多餘電子的數目。', r'Find the number of excess electrons on the drop.',
      r'$q=\dfrac{mgd}{V}=\dfrac{(2.28\times10^{-15})(9.81)(7.5\times10^{-3})}{350}=%s$ C \quad 1M\\$n=\dfrac{q}{e}=3$ \quad 1A' % sci(q9, 3),
      r'$q=\dfrac{mgd}{V}=\dfrac{(2.28\times10^{-15})(9.81)(7.5\times10^{-3})}{350}=%s$ C \quad 1M\\$n=\dfrac{q}{e}=3$ \quad 1A' % sci(q9, 3), '1M+1A'),
    P(1, 2, r'電壓保持 350 V，把上板向下移，令板距變為 6.0 mm。解釋為何油滴會開始向上加速。', r'With the p.d. kept at 350 V, the upper plate is moved down so that the separation becomes 6.0 mm. Explain why the drop starts to accelerate upwards.',
      r'$E=\dfrac{V}{d}$ 增大，向上的電力大於重量 \quad 1', r'$E=\dfrac{V}{d}$ increases, so the upward electric force exceeds the weight \quad 1', '1'),
    P(2, 3, r'求油滴在 (b) 中的加速度。', r'Find the acceleration of the drop in (b).',
      r'新電力 $=\dfrac{7.5}{6.0}mg$，$ma=\dfrac{7.5}{6.0}mg-mg$ \quad 1M\\$a=\dfrac{g}{4}=%s$ m s$^{-2}$，向上 \quad 1A' % sf(a9, 3),
      r'New electric force $=\dfrac{7.5}{6.0}mg$, $ma=\dfrac{7.5}{6.0}mg-mg$ \quad 1M\\$a=\dfrac{g}{4}=%s$ m s$^{-2}$, upwards \quad 1A' % sf(a9, 3), '1M+1A'),
    P(1, 2, r'板距保持 6.0 mm，電壓要調至多少，油滴才可再次保持靜止？', r'With the separation kept at 6.0 mm, to what value should the p.d. be adjusted for the drop to be at rest again?',
      r'$E$ 須回復原值：$V=350\times\dfrac{6.0}{7.5}=%s$ V \quad 1A' % sf(V9, 3), r'$E$ must return to its original value: $V=350\times\dfrac{6.0}{7.5}=%s$ V \quad 1A' % sf(V9, 3), '1A')],
   fig=fig_u9())

# US10 難：電子逆電場射入而減速
d, u, V = 2.5e-2, 6.0e6, 60
K0 = 0.5 * ME * u ** 2
Vmin = K0 / QE
K1 = K0 - QE * V
v1 = math.sqrt(2 * K1 / ME)
E = V / d
a10 = QE * E / ME


def fig_u10(L):
    t = {'zh': ('電子', '小孔'), 'en': ('electron', 'small hole')}[L]
    b = PIC
    b += r'\filldraw[fill=gray!40,draw=black] (-0.1,-1.4) rectangle (0,-0.12) (-0.1,0.12) rectangle (0,1.4);'
    b += r'\filldraw[fill=gray!40,draw=black] (2.6,-1.4) rectangle (2.7,1.4);'
    for i in range(4):
        y = -1.1 + i * 0.73
        if abs(y) > 0.25:
            b += r'\node[left,inner sep=1pt] at (-0.1,%.2f) {$+$};' % y
        b += r'\node[right,inner sep=1pt] at (2.7,%.2f) {$-$};' % y
    b += r'\filldraw (-1.3,0) circle (0.07); \node[above] at (-1.3,0.08) {%s};' % t[0]
    b += r'\draw[->,thick] (-1.15,0) -- (-0.45,0); \node[below] at (-0.8,0) {$u$};'
    b += r'\draw[thin] (0.05,0.0) -- (0.7,-0.55); \node[below right,inner sep=1pt] at (0.6,-0.5) {%s};' % t[1]
    b += dim(0, 2.6, -1.8, '2.5 cm')
    return b + END


sq(T, 3, r'在真空中，兩塊垂直的平行金屬板相距 2.5 cm，左板帶正電，左板中間有一個小孔。一粒電子以 $6.0\times10^6$ m s$^{-1}$ 的速率穿過小孔，向右垂直於兩板射入，如圖所示。不計重力。（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
   r'In a vacuum, two vertical parallel metal plates are 2.5 cm apart. The left plate is positive and has a small hole at its centre. An electron passes through the hole at $6.0\times10^6$ m s$^{-1}$, moving to the right perpendicular to the plates, as shown. Neglect gravity. (electron charge $=-1.60\times10^{-19}$ C; electron mass $=9.11\times10^{-31}$ kg)',
   [P(1, 2, r'解釋為何電子在兩板之間減速。', r'Explain why the electron decelerates between the plates.',
      r'電場由左指向右；電子帶負電，所受電力向左，與運動方向相反 \quad 1',
      r'The field points from left to right; the electron is negative, so the force on it is to the left, opposite to its motion \quad 1', '1'),
    P(2, 3, r'要令電子不能到達右板，兩板之間的電壓最少要多大？', r'What is the minimum p.d. across the plates for the electron not to reach the right plate?',
      r'電力所作的（負）功須等於電子的初動能：$eV=\dfrac12mu^2$ \quad 1M\\$V=\dfrac{\frac12(9.11\times10^{-31})(6.0\times10^6)^2}{1.60\times10^{-19}}=%s$ V \quad 1A' % sf(Vmin, 3),
      r'The (negative) work done by the electric force must equal the initial kinetic energy: $eV=\dfrac12mu^2$ \quad 1M\\$V=\dfrac{\frac12(9.11\times10^{-31})(6.0\times10^6)^2}{1.60\times10^{-19}}=%s$ V \quad 1A' % sf(Vmin, 3), '1M+1A'),
    P(2, 3, r'若兩板之間的電壓為 60 V，求電子到達右板時的速率。', r'If the p.d. across the plates is 60 V, find the speed of the electron when it reaches the right plate.',
      r'$\dfrac12mv^2=\dfrac12mu^2-eV=%s-(1.60\times10^{-19})(60)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(K0, 3), sci(v1, 3)),
      r'$\dfrac12mv^2=\dfrac12mu^2-eV=%s-(1.60\times10^{-19})(60)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(K0, 3), sci(v1, 3)), '1M+1A'),
    P(2, 3, r'在 (c) 的情況下，求電子在兩板之間的減速度的大小。', r'In the situation of (c), find the magnitude of the deceleration of the electron between the plates.',
      r'$E=\dfrac{60}{0.025}=%s$ N C$^{-1}$，$a=\dfrac{eE}{m}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sf(E, 2), sci(a10, 3)),
      r'$E=\dfrac{60}{0.025}=%s$ N C$^{-1}$, $a=\dfrac{eE}{m}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sf(E, 2), sci(a10, 3)), '1M+1A')],
   **F2(fig_u10))

# ---------- S（uniform）----------
S(T, 1, 2, 2, r'兩塊平行金屬板相距 4.0 cm。兩板之間的電壓要多少，電場強度才是 $2.5\times10^4$ N C$^{-1}$？',
  r'Two parallel metal plates are 4.0 cm apart. What p.d. across the plates gives a field strength of $2.5\times10^4$ N C$^{-1}$?',
  r'$V=Ed=(2.5\times10^4)(0.040)$ \quad 1M\\$=%s$ V \quad 1A' % sci(2.5e4 * 0.04, 2),
  r'$V=Ed=(2.5\times10^4)(0.040)$ \quad 1M\\$=%s$ V \quad 1A' % sci(2.5e4 * 0.04, 2))

S(T, 1, 2, 2, r'某處的電場強度為 $6.5\times10^4$ N C$^{-1}$，方向向北。求一粒放在該處的電子所受電力的大小及方向。（電子電荷 $=-1.60\times10^{-19}$ C）',
  r'The electric field at a point is $6.5\times10^4$ N C$^{-1}$ towards the north. Find the magnitude and direction of the electric force on an electron at that point. (electron charge $=-1.60\times10^{-19}$ C)',
  r'$F=eE=(1.60\times10^{-19})(6.5\times10^4)=%s$ N \quad 1A\\向南 \quad 1' % sci(QE * 6.5e4, 3),
  r'$F=eE=(1.60\times10^{-19})(6.5\times10^4)=%s$ N \quad 1A\\Towards the south \quad 1' % sci(QE * 6.5e4, 3))

a3 = QE * (250 / 5.0e-3) / ME
S(T, 1, 3, 3, r'在真空中，兩塊平行金屬板相距 5.0 mm，電壓為 250 V。求兩板之間一粒電子的加速度。（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
  r'In a vacuum, two parallel metal plates are 5.0 mm apart with a p.d. of 250 V. Find the acceleration of an electron between the plates. (electron charge $=-1.60\times10^{-19}$ C; electron mass $=9.11\times10^{-31}$ kg)',
  r'$E=\dfrac{250}{5.0\times10^{-3}}=5.0\times10^4$ N C$^{-1}$ \quad 1M\\$a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(5.0\times10^4)}{9.11\times10^{-31}}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sci(a3, 3),
  r'$E=\dfrac{250}{5.0\times10^{-3}}=5.0\times10^4$ N C$^{-1}$ \quad 1M\\$a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(5.0\times10^4)}{9.11\times10^{-31}}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sci(a3, 3))

q4 = 8.0e-15 * G * 6.0e-3 / 490
chk(round(q4 / QE), 6)
S(T, 2, 3, 3, r'一顆質量為 $8.0\times10^{-15}$ kg 的油滴在兩塊相距 6.0 mm 的水平金屬板之間保持靜止，兩板之間的電壓為 490 V。求油滴所帶多餘電子的數目。（$g=9.81$ m s$^{-2}$；電子電荷 $=-1.60\times10^{-19}$ C）',
  r'An oil drop of mass $8.0\times10^{-15}$ kg stays at rest between two horizontal metal plates 6.0 mm apart, with a p.d. of 490 V across them. Find the number of excess electrons on the drop. ($g=9.81$ m s$^{-2}$; electron charge $=-1.60\times10^{-19}$ C)',
  r'$q\dfrac{V}{d}=mg$ \quad 1M\\$q=\dfrac{(8.0\times10^{-15})(9.81)(6.0\times10^{-3})}{490}=%s$ C \quad 1A\\$n=\dfrac{q}{e}=6$ \quad 1A' % sci(q4, 3),
  r'$q\dfrac{V}{d}=mg$ \quad 1M\\$q=\dfrac{(8.0\times10^{-15})(9.81)(6.0\times10^{-3})}{490}=%s$ C \quad 1A\\$n=\dfrac{q}{e}=6$ \quad 1A' % sci(q4, 3))

v5 = math.sqrt(2 * QE * 3.6e3 / MP)
S(T, 2, 3, 3, r'一粒質子由靜止開始經 3.6 kV 的電壓加速。求質子最後的速率。（質子電荷 $=+1.60\times10^{-19}$ C；質子質量 $=1.67\times10^{-27}$ kg）',
  r'A proton starting from rest is accelerated through a p.d. of 3.6 kV. Find its final speed. (proton charge $=+1.60\times10^{-19}$ C; proton mass $=1.67\times10^{-27}$ kg)',
  r'動能 $=eV=(1.60\times10^{-19})(3.6\times10^3)=%s$ J \quad 1M\\$\dfrac12(1.67\times10^{-27})v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(QE * 3.6e3, 3), sci(QE * 3.6e3, 3), sci(v5, 3)),
  r'Kinetic energy $=eV=(1.60\times10^{-19})(3.6\times10^3)=%s$ J \quad 1M\\$\dfrac12(1.67\times10^{-27})v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(QE * 3.6e3, 3), sci(QE * 3.6e3, 3), sci(v5, 3)))

q6 = 4.8e-5 / 1.2e3
S(T, 2, 2, 2, r'一個帶正電的細小球由兩塊平行金屬板的正極板移到負極板，兩板之間的電壓為 1.2 kV。電場對小球所作的功為 $4.8\times10^{-5}$ J。求小球所帶的電荷。',
  r'A small positively charged ball moves from the positive plate to the negative plate of a pair of parallel metal plates with a p.d. of 1.2 kV. The work done on the ball by the electric field is $4.8\times10^{-5}$ J. Find the charge on the ball.',
  r'$W=qV$ \quad 1M\\$q=\dfrac{4.8\times10^{-5}}{1.2\times10^3}=%s$ C \quad 1A' % sci(q6, 2),
  r'$W=qV$ \quad 1M\\$q=\dfrac{4.8\times10^{-5}}{1.2\times10^3}=%s$ C \quad 1A' % sci(q6, 2))

d7, V7 = 2.5e-2, 400
a7 = QE * V7 / (ME * d7)
t7 = math.sqrt(2 * d7 / a7)
S(T, 3, 3, 4, r'在真空中，兩塊平行金屬板相距 2.5 cm，電壓為 400 V。一粒電子在負極板由靜止釋放。求電子到達正極板所需的時間。不計重力。（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
  r'In a vacuum, two parallel metal plates are 2.5 cm apart with a p.d. of 400 V. An electron is released from rest at the negative plate. Find the time it takes to reach the positive plate. Neglect gravity. (electron charge $=-1.60\times10^{-19}$ C; electron mass $=9.11\times10^{-31}$ kg)',
  r'$a=\dfrac{eV}{md}=\dfrac{(1.60\times10^{-19})(400)}{(9.11\times10^{-31})(0.025)}=%s$ m s$^{-2}$ \quad 1M\\$s=\dfrac12at^2$：$0.025=\dfrac12(%s)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sci(a7, 3), sci(a7, 3), sci(t7, 3)),
  r'$a=\dfrac{eV}{md}=\dfrac{(1.60\times10^{-19})(400)}{(9.11\times10^{-31})(0.025)}=%s$ m s$^{-2}$ \quad 1M\\$s=\dfrac12at^2$: $0.025=\dfrac12(%s)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sci(a7, 3), sci(a7, 3), sci(t7, 3)))

# =====================================================================
# 課題三：多個電荷的合力（multi）
# =====================================================================
T = 'multi'


def fig_pts(items, extra='', segs=()):
    """一般排列：items=[(x,y,'+'/'-'/'.', 標籤, pos)]，segs=[(x0,y0,x1,y1,'dashed'/'',標籤,pos)]。"""
    b = PIC
    for x0, y0, x1, y1, sty, lab, pos in segs:
        b += r'\draw[thin%s] (%.3f,%.3f) -- (%.3f,%.3f)' % (',' + sty if sty else '', x0, y0, x1, y1)
        b += (r' node[midway,%s,inner sep=2pt] {%s};' % (pos, lab)) if lab else ';'
    for x, y, s, lab, pos in items:
        if s in '+-':
            b += chg(x, y, s, lab, pos)
        else:
            b += dot(x, y, lab, pos)
    return b + extra + END


F1, F2_ = 6.0e-4, 2.5e-4
mc(T, 1, r'一個點電荷 P 受到另外兩個點電荷的靜電力：一個力為 $6.0\times10^{-4}$ N，向東；另一個力為 $2.5\times10^{-4}$ N，向北。P 所受合力的大小是多少？',
   r'A point charge P experiences electrostatic forces from two other point charges: one force is $6.0\times10^{-4}$ N towards the east and the other is $2.5\times10^{-4}$ N towards the north. What is the magnitude of the resultant force on P?',
   r'$%s$ N' % sci(math.hypot(F1, F2_), 2), [r'$%s$ N' % sci(F1 + F2_, 2), r'$%s$ N' % sci(F1 - F2_, 2), r'$%s$ N' % sci((F1 + F2_) / 2, 2)],
   r'兩力互相垂直，合力 $=\sqrt{(6.0\times10^{-4})^2+(2.5\times10^{-4})^2}=%s$ N。$%s$ N 是直接相加（只適用於同方向的力）；$%s$ N 是相減（只適用於反方向的力）；$%s$ N 是兩力的平均值。' % (sci(math.hypot(F1, F2_), 2), sci(F1 + F2_, 2), sci(F1 - F2_, 2), sci((F1 + F2_) / 2, 2)),
   r'The forces are perpendicular, so the resultant $=\sqrt{(6.0\times10^{-4})^2+(2.5\times10^{-4})^2}=%s$ N. $%s$ N adds them directly (only for forces in the same direction); $%s$ N subtracts them (only for opposite forces); $%s$ N is their average.' % (sci(math.hypot(F1, F2_), 2), sci(F1 + F2_, 2), sci(F1 - F2_, 2), sci((F1 + F2_) / 2, 2)))

mc(T, 1, r'點電荷 $+2Q$、$+q$ 和 $-Q$ 分別固定在一條直線上的 $x=0$、$x=d$ 和 $x=2d$。設 $F=\dfrac{Qq}{4\pi\varepsilon_0d^2}$。$+q$ 所受的合力是多少？',
   r'Point charges $+2Q$, $+q$ and $-Q$ are fixed on a straight line at $x=0$, $x=d$ and $x=2d$ respectively. Let $F=\dfrac{Qq}{4\pi\varepsilon_0d^2}$. What is the resultant force on $+q$?',
   (r'$3F$，指向 $+x$ 方向', r'$3F$, in the $+x$ direction'),
   [(r'$F$，指向 $+x$ 方向', r'$F$, in the $+x$ direction'), (r'$3F$，指向 $-x$ 方向', r'$3F$, in the $-x$ direction'), (r'$F$，指向 $-x$ 方向', r'$F$, in the $-x$ direction')],
   r'$+2Q$ 推斥 $+q$，力為 $2F$，指向 $+x$；$-Q$ 吸引 $+q$，力為 $F$，也指向 $+x$。合力 $=3F$，指向 $+x$。$F$ 是錯把兩力當作方向相反。',
   r'$+2Q$ repels $+q$ with a force $2F$ in the $+x$ direction; $-Q$ attracts $+q$ with a force $F$, also in the $+x$ direction. Resultant $=3F$ in the $+x$ direction. $F$ wrongly treats the two forces as opposite.')

mc(T, 1, r'三個相同的正點電荷固定在一個等邊三角形的三個頂點。其中一個電荷所受的合力方向是怎樣的？',
   r'Three identical positive point charges are fixed at the vertices of an equilateral triangle. What is the direction of the resultant force on one of the charges?',
   ('由三角形中心指向該電荷的方向（指離中心）', 'Along the line from the centre of the triangle to that charge (away from the centre)'),
   [('由該電荷指向三角形中心', 'From that charge towards the centre of the triangle'),
    ('平行於對邊', 'Parallel to the opposite side'), ('合力為零', 'The resultant force is zero')],
   r'另外兩個電荷各推斥該電荷，兩力大小相等，與中線成 $30^\circ$；垂直於中線的分量互相抵消，合力沿中線指離三角形中心。同號電荷互相推斥，所以合力不會指向中心，也不會是零。',
   r'Each of the other two charges repels it with equal forces at $30^\circ$ to the median; the components perpendicular to the median cancel, so the resultant is along the median, away from the centre. Like charges repel, so the resultant neither points to the centre nor is zero.')


def fig_m4b():
    b = PIC
    b += r'\draw[thin,dashed] (0,1.2) -- (2.0,0) -- (0,-1.2);'
    b += chg(0, 1.2, '+', '$+Q$', 'left') + chg(0, -1.2, '+', '$+Q$', 'left')
    b += r'\filldraw[fill=white,thick] (2.0,0) circle (0.14); \node[font=\scriptsize] at (2.0,0) {$+$};'
    b += r'\node[inner sep=1pt] at (2.35,-0.32) {$+q$};'
    for ang, lab in ((0, 'D'), (90, 'A'), (180, 'B'), (270, 'C')):
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (2.0 + 0.2 * c, 0.2 * s_, 2.0 + 1.0 * c, 1.0 * s_)
        b += r'\node[inner sep=1pt,font=\bfseries] at (%.3f,%.3f) {%s};' % (2.0 + 1.25 * c + (0.2 if ang in (90, 270) else 0), 1.25 * s_ + (0.25 if ang in (0, 180) else 0), lab)
    b += r'\draw[thin,dotted] (0,1.2) -- (0,-1.2);'
    return b + END


mclab(T, 1, r'兩個相同的點電荷 $+Q$ 固定在一條垂直線上，一個正電荷 $+q$ 與兩者的距離相等，如圖所示。哪一個箭咀最能表示 $+q$ 所受合力的方向？',
      r'Two identical point charges $+Q$ are fixed on a vertical line. A positive charge $+q$ is equidistant from them, as shown. Which arrow best shows the direction of the resultant force on $+q$?',
      'D', r'兩個 $+Q$ 都推斥 $+q$，兩力大小相等；垂直分量（一上一下）互相抵消，水平分量都指向右，所以合力向右，即 D。',
      r'Both $+Q$ charges repel $+q$ with equal forces; the vertical components (one up, one down) cancel and the horizontal components both point to the right, so the resultant is to the right: D.',
      fig=fig_m4b())

mc(T, 1, r'點電荷 X、Y 和 Z 依次排在一條水平直線上，X 在 Y 的左方，Z 在 Y 的右方。X 吸引 Y 的力為 2.0 mN，Z 推斥 Y 的力為 5.0 mN。Y 所受的合力是多少？',
   r'Point charges X, Y and Z lie in that order on a horizontal straight line, with X to the left of Y and Z to the right of Y. X attracts Y with a force of 2.0 mN and Z repels Y with a force of 5.0 mN. What is the resultant force on Y?',
   ('7.0 mN，向左', '7.0 mN, to the left'),
   [('3.0 mN，向左', '3.0 mN, to the left'), ('3.0 mN，向右', '3.0 mN, to the right'), ('7.0 mN，向右', '7.0 mN, to the right')],
   r'X 在左方吸引 Y，力向左；Z 在右方推斥 Y，力也向左。合力 $=2.0+5.0=7.0$ mN，向左。3.0 mN 是誤以為兩力方向相反。',
   r'X on the left attracts Y, so that force is to the left; Z on the right repels Y, so that force is also to the left. Resultant $=2.0+5.0=7.0$ mN to the left. 3.0 mN wrongly assumes the two forces are opposite.')

mc(T, 2, r'兩個 $+Q$ 點電荷分別固定在 A 和 B。一個正電荷 $+q$ 放在 P 點，$PA=PB$，而且 $\angle APB=120^\circ$。每個 $+Q$ 單獨施於 $+q$ 的力大小為 $F$。$+q$ 所受合力的大小是多少？',
   r'Two $+Q$ point charges are fixed at A and B. A positive charge $+q$ is placed at P, where $PA=PB$ and $\angle APB=120^\circ$. Each $+Q$ alone exerts a force of magnitude $F$ on $+q$. What is the magnitude of the resultant force on $+q$?',
   r'$F$', [r'$\sqrt3F$', r'$2F$', r'$\sqrt2F$'],
   r'兩力分別沿 AP 和 BP 的延長線指離 A 和 B，夾角為 $120^\circ$。合力 $=2F\cos60^\circ=F$。$\sqrt3F$ 是兩力夾角 $60^\circ$ 的情況；$2F$ 是兩力同向；$\sqrt2F$ 是兩力垂直。',
   r'The two forces point away from A and B along AP and BP extended, at $120^\circ$ to each other. Resultant $=2F\cos60^\circ=F$. $\sqrt3F$ is for forces at $60^\circ$; $2F$ is for forces in the same direction; $\sqrt2F$ is for perpendicular forces.')

qo, q1, r1, q2, r2 = 2.0e-9, 3.0e-9, 0.10, 4.0e-9, 0.20
Fa = K * qo * q1 / r1 ** 2
Fb = K * qo * q2 / r2 ** 2
mc(T, 2, r'一個 $+2.0$ nC 的點電荷放在原點 O。點電荷 $+3.0$ nC 固定在 $x=+0.10$ m，點電荷 $-4.0$ nC 固定在 $x=-0.20$ m。O 處的電荷所受合力是多少？' + EPSZ,
   r'A point charge of $+2.0$ nC is at the origin O. A point charge of $+3.0$ nC is fixed at $x=+0.10$ m and a point charge of $-4.0$ nC is fixed at $x=-0.20$ m. What is the resultant force on the charge at O? ' + EPSE,
   (r'$%s$ N，指向 $-x$ 方向' % sci(Fa + Fb, 3), r'$%s$ N, in the $-x$ direction' % sci(Fa + Fb, 3)),
   [(r'$%s$ N，指向 $-x$ 方向' % sci(Fa - Fb, 3), r'$%s$ N, in the $-x$ direction' % sci(Fa - Fb, 3)),
    (r'$%s$ N，指向 $+x$ 方向' % sci(Fa + Fb, 3), r'$%s$ N, in the $+x$ direction' % sci(Fa + Fb, 3)),
    (r'$%s$ N，指向 $-x$ 方向' % sci(Fa * r1 + Fb * r2, 3), r'$%s$ N, in the $-x$ direction' % sci(Fa * r1 + Fb * r2, 3))],
   r'$+3.0$ nC 推斥 O 處電荷：$F_1=\dfrac{(2.0\times10^{-9})(3.0\times10^{-9})}{4\pi\varepsilon_0(0.10)^2}=%s$ N，向 $-x$；$-4.0$ nC 吸引它：$F_2=%s$ N，也向 $-x$。合力 $=%s$ N。相減的答案誤以為兩力反向；$%s$ N 漏了把距離平方。' % (sci(Fa, 3), sci(Fb, 3), sci(Fa + Fb, 3), sci(Fa * r1 + Fb * r2, 3)),
   r'$+3.0$ nC repels the charge at O: $F_1=\dfrac{(2.0\times10^{-9})(3.0\times10^{-9})}{4\pi\varepsilon_0(0.10)^2}=%s$ N in the $-x$ direction; $-4.0$ nC attracts it: $F_2=%s$ N, also in the $-x$ direction. Resultant $=%s$ N. The difference wrongly treats the forces as opposite; $%s$ N forgets to square the distances.' % (sci(Fa, 3), sci(Fb, 3), sci(Fa + Fb, 3), sci(Fa * r1 + Fb * r2, 3)))

qs1, qs2, dd = 1.0, 6.25, 0.70
x8 = dd / (1 + math.sqrt(qs2 / qs1))
chk(x8, 0.20)
mc(T, 2, r'點電荷 $+1.0$ nC 和 $+6.25$ nC 固定在相距 0.70 m 的兩點。把第三個點電荷放在兩者連線上的哪一點，它所受的合力才會是零？',
   r'Point charges $+1.0$ nC and $+6.25$ nC are fixed 0.70 m apart. At which point on the line joining them should a third point charge be placed so that the resultant force on it is zero?',
   ('兩者之間，與 $+1.0$ nC 相距 0.20 m', 'Between them, 0.20 m from the $+1.0$ nC charge'),
   [('兩者之間，與 $+1.0$ nC 相距 0.50 m', 'Between them, 0.50 m from the $+1.0$ nC charge'),
    ('兩者之間，與 $+1.0$ nC 相距 %s m' % sf(dd * qs1 / (qs1 + qs2), 2), 'Between them, %s m from the $+1.0$ nC charge' % sf(dd * qs1 / (qs1 + qs2), 2)),
    ('兩者之間的中點', 'At the midpoint between them')],
   r'$\dfrac{1.0}{x^2}=\dfrac{6.25}{(0.70-x)^2}$，$\dfrac{0.70-x}{x}=2.5$，$x=0.20$ m（較近電荷量較小的電荷）。0.50 m 是與 $+6.25$ nC 的距離；0.097 m 漏了開方；中點只適用於兩電荷相等。答案與第三個電荷的大小及正負無關。',
   r'$\dfrac{1.0}{x^2}=\dfrac{6.25}{(0.70-x)^2}$, $\dfrac{0.70-x}{x}=2.5$, $x=0.20$ m (nearer the smaller charge). 0.50 m is the distance from $+6.25$ nC; 0.097 m forgets the square root; the midpoint applies only to equal charges. The answer does not depend on the size or sign of the third charge.')

qP, qA, rA, qB, rB = 3.0e-9, 6.0e-9, 0.20, 2.0e-9, 0.15
FA = K * qP * qA / rA ** 2
FB = K * qP * qB / rB ** 2
R9 = math.hypot(FA, FB)
R9u = math.hypot(K * qP * qA / rA, K * qP * qB / rB)
mc(T, 2, r'一個 $+3.0$ nC 的點電荷放在 P 點。點電荷 A（$+6.0$ nC）在 P 的正北方 0.20 m，點電荷 B（$-2.0$ nC）在 P 的正西方 0.15 m，如圖所示。P 處的電荷所受合力的大小是多少？' + EPSZ,
   r'A point charge of $+3.0$ nC is at P. Point charge A ($+6.0$ nC) is 0.20 m due north of P and point charge B ($-2.0$ nC) is 0.15 m due west of P, as shown. What is the magnitude of the resultant force on the charge at P? ' + EPSE,
   r'$%s$ N' % sci(R9, 3), [r'$%s$ N' % sci(FA + FB, 3), r'$%s$ N' % sci(FA - FB, 3), r'$%s$ N' % sci(R9u, 3)],
   r'$F_A=\dfrac{(3.0\times10^{-9})(6.0\times10^{-9})}{4\pi\varepsilon_0(0.20)^2}=%s$ N（向南），$F_B=%s$ N（向西）。兩力垂直，合力 $=\sqrt{F_A^2+F_B^2}=%s$ N。直接相加或相減都忽略了方向；$%s$ N 漏了把距離平方。' % (sci(FA, 3), sci(FB, 3), sci(R9, 3), sci(R9u, 3)),
   r'$F_A=\dfrac{(3.0\times10^{-9})(6.0\times10^{-9})}{4\pi\varepsilon_0(0.20)^2}=%s$ N (south) and $F_B=%s$ N (west). They are perpendicular, so the resultant $=\sqrt{F_A^2+F_B^2}=%s$ N. Adding or subtracting directly ignores the directions; $%s$ N forgets to square the distances.' % (sci(FA, 3), sci(FB, 3), sci(R9, 3), sci(R9u, 3)),
   fig=fig_pts([(0, 0, '+', 'P', 'below right'), (0, 2.0, '+', 'A', 'right'), (-1.5, 0, '-', 'B', 'below')],
               segs=[(0, 0, 0, 2.0, 'dashed', '0.20 m', 'right'), (-1.5, 0, 0, 0, 'dashed', '0.15 m', 'above')],
               extra=r'\draw[->,thin] (1.2,1.3) -- (1.2,2.0) node[above,inner sep=1pt] {N};'))


def fig_m10():
    a = 1.1
    b = PIC + r'\draw[thin,dashed] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (-a, -a, a, a)
    b += r'\draw[thin,dotted] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (-a, -a, a, a, -a, a, a, -a)
    b += chg(-a, a, '+', 'A ($+3Q$)', 'above left') + chg(a, a, '-', 'B ($-Q$)', 'above right')
    b += chg(a, -a, '+', 'C ($+Q$)', 'below right') + chg(-a, -a, '+', 'D ($+Q$)', 'below left')
    b += r'\filldraw[fill=white] (0,0) circle (0.07); \node[right,inner sep=3pt] at (0.05,0) {O};'
    return b + END


mc(T, 2, r'四個點電荷放在正方形 ABCD 的四角：A 帶 $+3Q$，B 帶 $-Q$，C 和 D 各帶 $+Q$，如圖所示。一個正電荷 $+q$ 放在正方形的中心 O。一個電荷量為 $Q$ 的角上電荷單獨施於 $+q$ 的力大小為 $F$。$+q$ 所受的合力是多少？',
   r'Point charges are placed at the corners of square ABCD: A carries $+3Q$, B carries $-Q$, and C and D each carry $+Q$, as shown. A positive charge $+q$ is placed at the centre O. A corner charge of magnitude $Q$ alone exerts a force of magnitude $F$ on $+q$. What is the resultant force on $+q$?',
   (r'$2\sqrt2F$，向右（由 AD 指向 BC）', r'$2\sqrt2F$, to the right (from AD towards BC)'),
   [(r'$4F$，向右（由 AD 指向 BC）', r'$4F$, to the right (from AD towards BC)'),
    (r'$2\sqrt2F$，向左（由 BC 指向 AD）', r'$2\sqrt2F$, to the left (from BC towards AD)'),
    (r'$2\sqrt5F$，向右下方', r'$2\sqrt5F$, downwards to the right')],
   r'沿 AC：A 把 $+q$ 推向 C（$3F$），C 把 $+q$ 推向 A（$F$），合力 $2F$ 指向 C。沿 DB：B 把 $+q$ 吸向 B（$F$），D 把 $+q$ 推向 B（$F$），合力 $2F$ 指向 B。兩個 $2F$ 互相垂直，合力 $=\sqrt{(2F)^2+(2F)^2}=2\sqrt2F$；上下方向的分量抵消，合力向右（由 AD 指向 BC）。$4F$ 是把互相垂直的力直接相加；$2\sqrt5F$ 誤把 C 的推力當作與 A 的推力同向。',
   r'Along AC: A pushes $+q$ towards C ($3F$) and C pushes it towards A ($F$), giving $2F$ towards C. Along DB: B attracts $+q$ towards B ($F$) and D pushes it towards B ($F$), giving $2F$ towards B. The two $2F$ forces are perpendicular, so the resultant $=\sqrt{(2F)^2+(2F)^2}=2\sqrt2F$; the up-down components cancel, so it points to the right (from AD towards BC). $4F$ adds perpendicular forces directly; $2\sqrt5F$ wrongly takes the push from C to be in the same direction as that from A.',
   fig=fig_m10())

z, e = stmt([r'平衡位置與 X 的距離是 X 與 Y 距離的 $\dfrac13$。', '若小珠帶正電，把它沿棒稍為推向 Y 後放手，它會被推回平衡位置。', '若小珠帶負電，把它沿棒稍為推向 Y 後放手，它也會被推回平衡位置。'],
            [r'The distance of the equilibrium position from X is $\dfrac13$ of the distance between X and Y.', 'If the bead is positive and is pushed slightly along the rod towards Y and released, it is pushed back to the equilibrium position.', 'If the bead is negative and is pushed slightly along the rod towards Y and released, it is also pushed back to the equilibrium position.'])
mcs(T, 2, r'點電荷 X（$+Q$）和 Y（$+4Q$）固定在一枝光滑的水平絕緣棒的兩端。一粒帶電小珠穿在棒上，可沿棒自由滑動，並在兩者之間某處保持平衡。以下哪些陳述是正確的？' + z,
    r'Point charges X ($+Q$) and Y ($+4Q$) are fixed at the two ends of a smooth horizontal insulating rod. A charged bead threaded on the rod can slide freely and is in equilibrium at a point between them. Which of the following statements are correct?' + e,
    '12', ['123', '13', '2'],
    r'設 XY $=d$，平衡時 $\dfrac{Qq}{x^2}=\dfrac{4Qq}{(d-x)^2}$，$d-x=2x$，$x=\dfrac{d}{3}$（與小珠的電荷無關），所以 (1) 正確。(2) 正確：正的小珠移近 Y 時，Y 的推斥力增大而 X 的推斥力減小，合力指向 X，把它推回平衡位置。(3) 錯誤：負的小珠移近 Y 時，Y 的吸引力增大而 X 的吸引力減小，合力指向 Y，小珠會繼續移向 Y。',
    r'Let XY $=d$. At equilibrium $\dfrac{Qq}{x^2}=\dfrac{4Qq}{(d-x)^2}$, so $d-x=2x$ and $x=\dfrac{d}{3}$ (independent of the charge on the bead): (1) is correct. (2) Correct: as a positive bead moves towards Y, the repulsion from Y increases and that from X decreases, so the resultant points towards X and pushes it back. (3) Wrong: as a negative bead moves towards Y, the attraction by Y increases and that by X decreases, so the resultant points towards Y and the bead keeps moving towards Y.')

mc(T, 1, r'在直角三角形 APB 中，$\angle APB=90^\circ$，$PA=PB=d$。點電荷 $+Q$ 固定在 A，$+2Q$ 固定在 B，一個正電荷 $+q$ 放在 P。設 $F=\dfrac{Qq}{4\pi\varepsilon_0d^2}$。$+q$ 所受合力的大小是多少？',
   r'In right-angled triangle APB, $\angle APB=90^\circ$ and $PA=PB=d$. Point charge $+Q$ is fixed at A and $+2Q$ at B, and a positive charge $+q$ is placed at P. Let $F=\dfrac{Qq}{4\pi\varepsilon_0d^2}$. What is the magnitude of the resultant force on $+q$?',
   r'$\sqrt5F$', [r'$3F$', r'$\sqrt3F$', r'$F$'],
   r'A 施力 $F$（沿 AP 指離 A），B 施力 $2F$（沿 BP 指離 B），兩力垂直。合力 $=\sqrt{F^2+(2F)^2}=\sqrt5F$。$3F$ 是直接相加；$F$ 是相減。',
   r'A exerts $F$ (along AP, away from A) and B exerts $2F$ (along BP, away from B); the forces are perpendicular. Resultant $=\sqrt{F^2+(2F)^2}=\sqrt5F$. $3F$ adds them directly; $F$ subtracts them.')

mc(T, 2, r'點電荷 A（$+Q$）、B（$-3Q$）和 C（$+2Q$）依次固定在一條直線上，$AB=BC=d$。設 $F=\dfrac{Q^2}{4\pi\varepsilon_0d^2}$。C 所受的合力是多少？',
   r'Point charges A ($+Q$), B ($-3Q$) and C ($+2Q$) are fixed in that order on a straight line, with $AB=BC=d$. Let $F=\dfrac{Q^2}{4\pi\varepsilon_0d^2}$. What is the resultant force on C?',
   (r'$5.5F$，指向 B', r'$5.5F$, towards B'),
   [(r'$6.5F$，指向 B', r'$6.5F$, towards B'), (r'$5.5F$，指離 B', r'$5.5F$, away from B'), (r'$5.0F$，指向 B', r'$5.0F$, towards B')],
   r'B 吸引 C：$\dfrac{(3Q)(2Q)}{4\pi\varepsilon_0d^2}=6F$，指向 B；A 推斥 C：$\dfrac{(Q)(2Q)}{4\pi\varepsilon_0(2d)^2}=0.5F$，指離 B。合力 $=6F-0.5F=5.5F$，指向 B。$6.5F$ 誤把兩力當作同向；指離 B 的方向錯誤；$5.0F$ 是 A 與 C 的距離 $2d$ 沒有平方。',
   r'B attracts C: $\dfrac{(3Q)(2Q)}{4\pi\varepsilon_0d^2}=6F$ towards B; A repels C: $\dfrac{(Q)(2Q)}{4\pi\varepsilon_0(2d)^2}=0.5F$ away from B. Resultant $=6F-0.5F=5.5F$ towards B. $6.5F$ wrongly takes the forces as in the same direction; "away from B" has the wrong direction; $5.0F$ forgets to square the distance $2d$ between A and C.')

mc(T, 3, r'點電荷 X（$+Q$）固定在 $x=0$，點電荷 Z（$+4Q$）固定在 $x=3d$。第三個點電荷 Y 放在 $x=d$，Y 所受的合力為零。若要 X 所受的合力也是零，Y 的電荷應是多少？',
   r'Point charge X ($+Q$) is fixed at $x=0$ and point charge Z ($+4Q$) at $x=3d$. A third point charge Y is placed at $x=d$, where the resultant force on Y is zero. If the resultant force on X is also to be zero, what must the charge on Y be?',
   r'$-\dfrac{4}{9}Q$', [r'$+\dfrac{4}{9}Q$', r'$-\dfrac{4}{3}Q$', r'$-Q$'],
   r'Z 推斥 X：$\dfrac{Q(4Q)}{4\pi\varepsilon_0(3d)^2}$，指離 Z；Y 必須吸引 X（向 Z 的方向），所以 Y 帶負電：$\dfrac{Q|q|}{4\pi\varepsilon_0d^2}=\dfrac{4Q^2}{4\pi\varepsilon_0(9d^2)}$，$|q|=\dfrac49Q$。$-\dfrac43Q$ 漏了把距離平方；正電荷會推斥 X。',
   r'Z repels X with $\dfrac{Q(4Q)}{4\pi\varepsilon_0(3d)^2}$, away from Z; Y must attract X (towards Z), so Y is negative: $\dfrac{Q|q|}{4\pi\varepsilon_0d^2}=\dfrac{4Q^2}{4\pi\varepsilon_0(9d^2)}$, giving $|q|=\dfrac49Q$. $-\dfrac43Q$ forgets to square the distances; a positive Y would repel X.')

Q16, a16, q16 = 4.0e-9, 0.10, 2.0e-9
F16 = K * Q16 * q16 / (2 * a16 ** 2)
R16 = 2 * F16 * math.cos(math.radians(45))
R16w = 2 * (K * Q16 * q16 / a16 ** 2) * math.cos(math.radians(45))
mc(T, 3, r'兩個 $+4.0$ nC 的點電荷分別固定在 $(0,\ 0.10\text{ m})$ 和 $(0,\ -0.10\text{ m})$。一個 $+2.0$ nC 的點電荷放在 $(0.10\text{ m},\ 0)$。它所受合力的大小是多少？' + EPSZ,
   r'Two point charges of $+4.0$ nC are fixed at $(0,\ 0.10\text{ m})$ and $(0,\ -0.10\text{ m})$. A point charge of $+2.0$ nC is placed at $(0.10\text{ m},\ 0)$. What is the magnitude of the resultant force on it? ' + EPSE,
   r'$%s$ N' % sci(R16, 3), [r'$%s$ N' % sci(2 * F16, 3), r'$%s$ N' % sci(R16w, 3), r'$%s$ N' % sci(F16, 3)],
   r'距離 $r=\sqrt{0.10^2+0.10^2}$，$r^2=0.020$ m$^2$；每力 $F=\dfrac{(4.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.020)}=%s$ N，與 $x$ 軸成 $45^\circ$。$y$ 分量抵消，合力 $=2F\cos45^\circ=%s$ N，沿 $+x$。$%s$ N 是直接相加；$%s$ N 錯用 $r=0.10$ m；$%s$ N 只是一個力。' % (sci(F16, 3), sci(R16, 3), sci(2 * F16, 3), sci(R16w, 3), sci(F16, 3)),
   r'Distance $r=\sqrt{0.10^2+0.10^2}$, $r^2=0.020$ m$^2$; each force $F=\dfrac{(4.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.020)}=%s$ N at $45^\circ$ to the $x$-axis. The $y$-components cancel, so the resultant $=2F\cos45^\circ=%s$ N along $+x$. $%s$ N adds the forces directly; $%s$ N wrongly uses $r=0.10$ m; $%s$ N is just one force.' % (sci(F16, 3), sci(R16, 3), sci(2 * F16, 3), sci(R16w, 3), sci(F16, 3)))

Lm17 = 0.50
r17 = ((Lm17 - 0.20) / 0.20) ** 2
chk(r17, 2.25)
fn17 = lambda X: 1.0 / X ** 2 - 2.25 / (Lm17 - X) ** 2
mc(T, 3, r'點電荷 $Q_1$ 和 $Q_2$ 分別固定在 $x=0$ 和 $x=0.50$ m。一個 $+1.0$ nC 的試驗電荷放在兩者之間的不同位置，下圖顯示它所受的合力 $F$ 隨位置 $x$ 的變化（向右為正）。下列哪一項正確？',
   r'Point charges $Q_1$ and $Q_2$ are fixed at $x=0$ and $x=0.50$ m respectively. A test charge of $+1.0$ nC is placed at different positions between them. The graph shows how the resultant force $F$ on it varies with position $x$ (to the right is positive). Which of the following is correct?',
   r'$Q_2=2.25Q_1$', [r'$Q_2=1.5Q_1$', r'$Q_2=0.444Q_1$', r'$Q_2=-2.25Q_1$'],
   r'靠近 $x=0$ 時正試驗電荷被推向右，靠近 $x=0.50$ m 時被推向左，所以 $Q_1$ 和 $Q_2$ 都帶正電。$F=0$ 在 $x=0.20$ m：$\dfrac{Q_1}{0.20^2}=\dfrac{Q_2}{0.30^2}$，$Q_2=2.25Q_1$。1.5 漏了平方；0.444 把比例倒轉；負號與線圖顯示的推斥力不符。',
   r'Near $x=0$ the positive test charge is pushed to the right and near $x=0.50$ m it is pushed to the left, so $Q_1$ and $Q_2$ are both positive. $F=0$ at $x=0.20$ m: $\dfrac{Q_1}{0.20^2}=\dfrac{Q_2}{0.30^2}$, so $Q_2=2.25Q_1$. 1.5 forgets the square; 0.444 inverts the ratio; a negative sign contradicts the repulsive forces shown by the graph.',
   fig=fig_Ex(Lm17, 12, 1 / 25, fn17, (0.10, 0.20, 0.30, 0.40), r'$F$', '$Q_2$'))

# ---------- SQ（multi）----------
FXY = K * 4.0e-9 * 2.0e-9 / 0.15 ** 2
FZY = K * 5.0e-9 * 2.0e-9 / 0.10 ** 2
sq(T, 1, r'點電荷 X（$+4.0$ nC）、Y（$-2.0$ nC）和 Z（$+5.0$ nC）固定在一條直線上，如圖所示。' + EPSZ,
   r'Point charges X ($+4.0$ nC), Y ($-2.0$ nC) and Z ($+5.0$ nC) are fixed on a straight line, as shown. ' + EPSE,
   [P(2, 3, r'求 X 施於 Y 的力的大小，並指出方向。', r'Find the magnitude of the force exerted by X on Y and state its direction.',
      r'$F=\dfrac{(4.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.15)^2}=%s$ N \quad 1A\\指向 X（吸引） \quad 1' % sci(FXY, 3),
      r'$F=\dfrac{(4.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.15)^2}=%s$ N \quad 1A\\Towards X (attraction) \quad 1' % sci(FXY, 3), '1A+1'),
    P(1, 2, r'求 Z 施於 Y 的力的大小。', r'Find the magnitude of the force exerted by Z on Y.',
      r'$\dfrac{(5.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.10)^2}=%s$ N（指向 Z） \quad 1A' % sci(FZY, 3),
      r'$\dfrac{(5.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.10)^2}=%s$ N (towards Z) \quad 1A' % sci(FZY, 3), '1A'),
    P(2, 2, r'求 Y 所受合力的大小及方向。', r'Find the magnitude and direction of the resultant force on Y.',
      r'兩力方向相反：$%s-%s$ \quad 1M\\$=%s$ N，指向 Z \quad 1A' % (sci(FZY, 3), sci(FXY, 3), sci(FZY - FXY, 3)),
      r'The forces are opposite: $%s-%s$ \quad 1M\\$=%s$ N, towards Z \quad 1A' % (sci(FZY, 3), sci(FXY, 3), sci(FZY - FXY, 3)), '1M+1A')],
   fig=fig_line([(0, '+', 'X', 'above'), (3.0, '-', 'Y', 'above'), (5.0, '+', 'Z', 'above')], dims=[(0, 3.0, '0.15 m'), (3.0, 5.0, '0.10 m')]))

FA2 = K * 2.0e-9 * 5.0e-9 / 0.30 ** 2
FB2 = K * 2.0e-9 * 4.0e-9 / 0.20 ** 2
R2 = math.hypot(FA2, FB2)
ang2 = math.degrees(math.atan(FA2 / FB2))
sq(T, 2, r'一個 $+2.0$ nC 的點電荷放在 P 點。點電荷 A（$+5.0$ nC）在 P 的正上方 0.30 m，點電荷 B（$-4.0$ nC）在 P 的右方 0.20 m，如圖所示。' + EPSZ,
   r'A point charge of $+2.0$ nC is at P. Point charge A ($+5.0$ nC) is 0.30 m directly above P and point charge B ($-4.0$ nC) is 0.20 m to the right of P, as shown. ' + EPSE,
   [P(2, 3, r'求 A 施於 P 處電荷的力，並指出方向。', r'Find the force exerted by A on the charge at P and state its direction.',
      r'$F_A=\dfrac{(5.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.30)^2}=%s$ N \quad 1A\\向下 \quad 1' % sci(FA2, 3),
      r'$F_A=\dfrac{(5.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.30)^2}=%s$ N \quad 1A\\Downwards \quad 1' % sci(FA2, 3), '1A+1'),
    P(2, 3, r'求 B 施於 P 處電荷的力，並指出方向。', r'Find the force exerted by B on the charge at P and state its direction.',
      r'$F_B=\dfrac{(4.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N \quad 1A\\向右（指向 B） \quad 1' % sci(FB2, 3),
      r'$F_B=\dfrac{(4.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N \quad 1A\\To the right (towards B) \quad 1' % sci(FB2, 3), '1A+1'),
    P(3, 4, r'求 P 處電荷所受合力的大小及方向。', r'Find the magnitude and direction of the resultant force on the charge at P.',
      r'$F=\sqrt{F_A^2+F_B^2}$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{F_A}{F_B}$，在水平線（向右）以下 $%s^\circ$ \quad 1A' % (sci(R2, 3), dg(ang2)),
      r'$F=\sqrt{F_A^2+F_B^2}$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{F_A}{F_B}$, $%s^\circ$ below the horizontal (to the right) \quad 1A' % (sci(R2, 3), dg(ang2)), '1M+1A+1A')],
   fig=fig_pts([(0, 0, '+', 'P', 'below left'), (0, 2.4, '+', 'A', 'right'), (1.6, 0, '-', 'B', 'below')],
               segs=[(0, 0, 0, 2.4, 'dashed', '0.30 m', 'left'), (0, 0, 1.6, 0, 'dashed', '0.20 m', 'above')]))


def fig_tri(signs, labs=('A', 'B', 'C'), side=2.2):
    h = side * math.sqrt(3) / 2
    pts = [(-side / 2, 0), (side / 2, 0), (0, h)]
    b = PIC + r'\draw[thin,dashed] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (pts[0] + pts[1] + pts[2])
    pos = ('below left', 'below right', 'above')
    for (x, y), s, lab, p in zip(pts, signs, labs, pos):
        b += chg(x, y, s, lab, p)
    return b + END


sq(T, 1, r'三個電荷量相同的正點電荷 $+Q$ 固定在等邊三角形 ABC 的三個頂點，如圖所示。任何兩個電荷之間的力大小為 $F$。',
   r'Three identical positive point charges $+Q$ are fixed at the vertices of equilateral triangle ABC, as shown. The force between any two of the charges has magnitude $F$.',
   [P(2, 2, r'描述 A 和 B 各自施於 C 處電荷的力的方向。', r'Describe the directions of the forces exerted on the charge at C by A and by B.',
      r'A 的力沿 AC 的延長線，指離 A \quad 1\\B 的力沿 BC 的延長線，指離 B \quad 1', r'The force due to A is along AC extended, away from A \quad 1\\The force due to B is along BC extended, away from B \quad 1', '1+1'),
    P(2, 3, r'求 C 處電荷所受合力的大小，並指出方向。', r'Find the magnitude of the resultant force on the charge at C and state its direction.',
      r'兩力夾角 $60^\circ$，合力 $=2F\cos30^\circ=\sqrt3F$ \quad 1A\\垂直於 AB，指離 AB（向上） \quad 1', r'The forces are at $60^\circ$ to each other: resultant $=2F\cos30^\circ=\sqrt3F$ \quad 1A\\Perpendicular to AB, away from AB (upwards) \quad 1', '1A+1'),
    P(2, 3, r'若把 A 處的電荷換成 $-Q$，求 C 處電荷所受合力的大小，並指出方向。', r'If the charge at A is replaced by $-Q$, find the magnitude of the resultant force on the charge at C and state its direction.',
      r'A 的力改為沿 CA 指向 A；兩力夾角 $120^\circ$，合力 $=F$ \quad 1A\\方向平行於 BA，由 B 指向 A 的一方 \quad 1', r'The force due to A now points along CA towards A; the forces are at $120^\circ$, so the resultant $=F$ \quad 1A\\Parallel to BA, in the direction from B towards A \quad 1', '1A+1')],
   fig=fig_tri('+++'))

# MS4 中：小珠在絕緣棒上
qX, qY, L4 = 2.0e-9, 4.5e-9, 0.50
x4 = L4 / (1 + math.sqrt(qY / qX))
chk(x4, 0.20)
qZ = 1.0e-9
Fm_x = K * qX * qZ / 0.25 ** 2
Fm_y = K * qY * qZ / 0.25 ** 2


def fig_ms4(L):
    t = {'zh': '光滑絕緣棒', 'en': 'smooth insulating rod'}[L]
    b = PIC + r'\filldraw[fill=gray!20,draw=black] (-0.3,-0.06) rectangle (5.3,0.06);'
    b += chg(0, 0, '+', 'X', 'above') + chg(5.0, 0, '+', 'Y', 'above')
    b += r'\filldraw[fill=white,thick] (1.6,0) circle (0.13); \node[above,inner sep=3pt] at (1.6,0.13) {Z};'
    b += dim(0, 5.0, -0.6, '0.50 m') + r'\node[right] at (5.4,0) {%s};' % t
    return b + END


sq(T, 2, r'點電荷 X（$+2.0$ nC）和 Y（$+4.5$ nC）固定在一枝光滑的水平絕緣棒的兩端，兩者相距 0.50 m。一粒帶 $+1.0$ nC 的小珠 Z 穿在棒上，可沿棒自由滑動，如圖所示。' + EPSZ,
   r'Point charges X ($+2.0$ nC) and Y ($+4.5$ nC) are fixed at the two ends of a smooth horizontal insulating rod, 0.50 m apart. A small bead Z carrying $+1.0$ nC is threaded on the rod and can slide freely, as shown. ' + EPSE,
   [P(2, 3, r'求 Z 的平衡位置與 X 的距離。', r'Find the distance of the equilibrium position of Z from X.',
      r'$\dfrac{2.0}{x^2}=\dfrac{4.5}{(0.50-x)^2}$，$\dfrac{0.50-x}{x}=1.5$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x4, 2),
      r'$\dfrac{2.0}{x^2}=\dfrac{4.5}{(0.50-x)^2}$, $\dfrac{0.50-x}{x}=1.5$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x4, 2), '1M+1A'),
    P(2, 3, r'求 Z 在棒的中點時所受合力的大小及方向。', r'Find the magnitude and direction of the resultant force on Z when it is at the midpoint of the rod.',
      r'$F=\dfrac{(4.5\times10^{-9}-2.0\times10^{-9})(1.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.25)^2}$ \quad 1M\\$=%s$ N，指向 X \quad 1A' % sci(Fm_y - Fm_x, 3),
      r'$F=\dfrac{(4.5\times10^{-9}-2.0\times10^{-9})(1.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.25)^2}$ \quad 1M\\$=%s$ N, towards X \quad 1A' % sci(Fm_y - Fm_x, 3), '1M+1A'),
    P(2, 3, r'Z 在平衡位置時被輕輕推向 Y，然後放手。Z 會怎樣運動？解釋你的答案。', r'Z is at its equilibrium position. It is pushed slightly towards Y and released. How will Z move? Explain your answer.',
      r'Z 移近 Y 時，Y 的推斥力增大而 X 的推斥力減小，合力指向 X（指向平衡位置） \quad 1\\所以 Z 被推回平衡位置（並在平衡位置附近來回移動） \quad 1',
      r'Nearer Y, the repulsion from Y increases and that from X decreases, so the resultant force points towards X (towards the equilibrium position) \quad 1\\So Z is pushed back towards the equilibrium position (and moves to and fro about it) \quad 1', '1+1')],
   **F2(fig_ms4))

# MS5 中：等邊三角形，+6.0 / −6.0 nC
F5 = K * 6.0e-9 * 2.0e-9 / 0.12 ** 2
sq(T, 2, r'點電荷 X（$+6.0$ nC）和 Y（$-6.0$ nC）固定在邊長 0.12 m 的等邊三角形的兩個頂點，一個 $+2.0$ nC 的點電荷放在第三個頂點 P，如圖所示。' + EPSZ,
   r'Point charges X ($+6.0$ nC) and Y ($-6.0$ nC) are fixed at two vertices of an equilateral triangle of side 0.12 m, and a point charge of $+2.0$ nC is placed at the third vertex P, as shown. ' + EPSE,
   [P(2, 3, r'求 X 和 Y 各自施於 P 處電荷的力的大小。', r'Find the magnitude of the force exerted on the charge at P by each of X and Y.',
      r'$F=\dfrac{(6.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.12)^2}$ \quad 1M\\$=%s$ N（兩力大小相同） \quad 1A' % sci(F5, 3),
      r'$F=\dfrac{(6.0\times10^{-9})(2.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.12)^2}$ \quad 1M\\$=%s$ N (both have the same magnitude) \quad 1A' % sci(F5, 3), '1M+1A'),
    P(2, 3, r'求 P 處電荷所受合力的大小及方向。', r'Find the magnitude and direction of the resultant force on the charge at P.',
      r'X 的力指離 X，Y 的力指向 Y，兩力夾角 $120^\circ$，合力 $=F=%s$ N \quad 1A\\方向平行於 XY，由 X 指向 Y \quad 1' % sci(F5, 3),
      r'The force due to X points away from X and that due to Y points towards Y; they are at $120^\circ$, so the resultant $=F=%s$ N \quad 1A\\Parallel to XY, from X towards Y \quad 1' % sci(F5, 3), '1A+1'),
    P(2, 3, r'若把 Y 換成 $+6.0$ nC 的點電荷，求 P 處電荷所受合力的大小。', r'If Y is replaced by a point charge of $+6.0$ nC, find the magnitude of the resultant force on the charge at P.',
      r'兩力都指離 X、Y，夾角 $60^\circ$ \quad 1M\\合力 $=\sqrt3F=%s$ N \quad 1A' % sci(math.sqrt(3) * F5, 3),
      r'Both forces now point away from X and Y, at $60^\circ$ to each other \quad 1M\\Resultant $=\sqrt3F=%s$ N \quad 1A' % sci(math.sqrt(3) * F5, 3), '1M+1A')],
   fig=fig_tri('+-+', ('X', 'Y', 'P')))

# MS6 中：圓周上的三個電荷
r6, qc, qo = 0.050, 2.0e-9, 1.0e-9
F6 = K * qc * qo / r6 ** 2
R6 = math.sqrt(5) * F6
ang6 = math.degrees(math.atan(0.5))


def fig_ms6():
    R = 1.5
    b = PIC + r'\draw[thin,dashed] (0,0) circle (%.2f);' % R
    b += r'\draw[thin] (0,0) -- (%.2f,0);' % R
    b += r'\node[below,inner sep=2pt] at (%.2f,0) {5.0 cm};' % (R / 2)
    b += chg(R, 0, '+', 'A ($+2.0$ nC)', 'right') + chg(0, R, '+', 'B ($+2.0$ nC)', 'above') + chg(-R, 0, '-', 'C ($-2.0$ nC)', 'left')
    b += r'\filldraw[fill=white,thick] (0,0) circle (0.12); \node[font=\scriptsize] at (0,0) {$+$}; \node[above left,inner sep=2pt] at (-0.05,0.05) {O};'
    return b + END


sq(T, 2, r'點電荷 A（$+2.0$ nC）、B（$+2.0$ nC）和 C（$-2.0$ nC）固定在一個半徑 5.0 cm、圓心為 O 的圓周上，A 在 O 的正東，B 在正北，C 在正西，如圖所示。一個 $+1.0$ nC 的點電荷放在 O。' + EPSZ,
   r'Point charges A ($+2.0$ nC), B ($+2.0$ nC) and C ($-2.0$ nC) are fixed on a circle of radius 5.0 cm and centre O. A is due east of O, B is due north and C is due west, as shown. A point charge of $+1.0$ nC is placed at O. ' + EPSE,
   [P(1, 2, r'求每個電荷單獨施於 O 處電荷的力的大小。', r'Find the magnitude of the force exerted on the charge at O by each charge alone.',
      r'$F=\dfrac{(2.0\times10^{-9})(1.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.050)^2}=%s$ N \quad 1A' % sci(F6, 3),
      r'$F=\dfrac{(2.0\times10^{-9})(1.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.050)^2}=%s$ N \quad 1A' % sci(F6, 3), '1A'),
    P(2, 2, r'求 O 處電荷所受合力向西及向南的分量。', r'Find the westward and southward components of the resultant force on the charge at O.',
      r'A 推斥（向西）、C 吸引（向西）：向西分量 $=2F=%s$ N \quad 1A\\B 推斥：向南分量 $=F=%s$ N \quad 1A' % (sci(2 * F6, 3), sci(F6, 3)),
      r'A repels (west) and C attracts (west): westward component $=2F=%s$ N \quad 1A\\B repels: southward component $=F=%s$ N \quad 1A' % (sci(2 * F6, 3), sci(F6, 3)), '1A+1A'),
    P(3, 4, r'求 O 處電荷所受合力的大小及方向。', r'Find the magnitude and direction of the resultant force on the charge at O.',
      r'$\sqrt{(2F)^2+F^2}=\sqrt5F$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{F}{2F}$，方向為西偏南 $%s^\circ$ \quad 1A' % (sci(R6, 3), dg(ang6)),
      r'$\sqrt{(2F)^2+F^2}=\sqrt5F$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{F}{2F}$, direction $%s^\circ$ south of west \quad 1A' % (sci(R6, 3), dg(ang6)), '1M+1A+1A')],
   fig=fig_ms6())

# MS7 中：試驗電荷受力數據表
Q1_7, Q2_7, L7 = 2.0e-9, 8.0e-9, 0.60
xs7 = [0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
Fs7 = [K * 1.0e-9 * (Q1_7 / x ** 2 - Q2_7 / (L7 - x) ** 2) for x in xs7]
chk(Fs7[2], 0)
q2_7 = 2.0 * ((L7 - 0.20) / 0.20) ** 2
chk(q2_7, 8.0)


def fF(v):
    if abs(v) < 1e-15:
        return '0'
    return '$%s$' % sf(v * 1e7, 3)


sq(T, 2, r'點電荷 X（$+2.0$ nC）固定在 $x=0$，另一點電荷 Y 固定在 $x=0.60$ m。一名學生把一個 $+1.0$ nC 的試驗電荷放在兩者之間不同的位置，量度它所受的合力 $F$（向右為正），結果如下表。',
   r'Point charge X ($+2.0$ nC) is fixed at $x=0$ and another point charge Y is fixed at $x=0.60$ m. A student places a test charge of $+1.0$ nC at different positions between them and measures the resultant force $F$ on it (to the right is positive). The results are shown in the table.',
   [P(1, 1, r'在兩者之間，哪一位置的合力為零？', r'At which position between them is the resultant force zero?',
      r'$x=0.20$ m \quad 1', r'$x=0.20$ m \quad 1', '1'),
    P(2, 2, r'Y 帶正電還是負電？用表中的數據解釋。', r'Is Y positively or negatively charged? Explain using the data in the table.',
      r'正電 \quad 1\\靠近 Y 時 $F$ 為負（向左），即試驗電荷被 Y 推離；而且兩者之間有合力為零的位置，兩電荷必為同號 \quad 1',
      r'Positive \quad 1\\Near Y, $F$ is negative (to the left), i.e. the test charge is pushed away from Y; also there is a point of zero force between them, so the two charges must have the same sign \quad 1', '1+1'),
    P(2, 3, r'求 Y 所帶的電荷。', r'Find the charge on Y.',
      r'$\dfrac{2.0}{0.20^2}=\dfrac{Q_Y}{0.40^2}$ \quad 1M\\$Q_Y=+%s$ nC \quad 1A' % sf(q2_7, 2),
      r'$\dfrac{2.0}{0.20^2}=\dfrac{Q_Y}{0.40^2}$ \quad 1M\\$Q_Y=+%s$ nC \quad 1A' % sf(q2_7, 2), '1M+1A'),
    P(1, 1, r'若把試驗電荷換成 $-1.0$ nC，合力為零的位置會不會改變？', r'If the test charge is replaced by one of $-1.0$ nC, will the position of zero resultant force change?',
      r'不會（各力只是方向相反，平衡位置與試驗電荷無關） \quad 1', r'No (all the forces simply reverse; the position does not depend on the test charge) \quad 1', '1')],
   fig_zh=table([('$x$ / m', ['%.2f' % x for x in xs7]), ('$F$ / $10^{-7}$ N', [fF(v) for v in Fs7])], hw=2.4, cw=1.15),
   fig_en=table([('$x$ / m', ['%.2f' % x for x in xs7]), ('$F$ / $10^{-7}$ N', [fF(v) for v in Fs7])], hw=2.4, cw=1.15))

# MS8 中：三電荷，負電荷放在力平衡點
qX8, qZ8, L8 = 1.0e-9, 9.0e-9, 0.40
x8 = L8 / (1 + math.sqrt(qZ8 / qX8))
chk(x8, 0.10)
qY8 = 2.0e-9
FZX = K * qX8 * qZ8 / L8 ** 2
FYX = K * qX8 * qY8 / x8 ** 2
sq(T, 2, r'點電荷 X（$+1.0$ nC）和 Z（$+9.0$ nC）固定在一條直線上，相距 0.40 m。' + EPSZ,
   r'Point charges X ($+1.0$ nC) and Z ($+9.0$ nC) are fixed on a straight line, 0.40 m apart. ' + EPSE,
   [P(2, 3, r'第三個點電荷 Y 要放在 X 與 Z 之間的哪一點，Y 所受的合力才是零？', r'At which point between X and Z should a third point charge Y be placed so that the resultant force on Y is zero?',
      r'$\dfrac{1.0}{x^2}=\dfrac{9.0}{(0.40-x)^2}$，$0.40-x=3x$ \quad 1M\\與 X 相距 %s m \quad 1A' % sf(x8, 2),
      r'$\dfrac{1.0}{x^2}=\dfrac{9.0}{(0.40-x)^2}$, $0.40-x=3x$ \quad 1M\\%s m from X \quad 1A' % sf(x8, 2), '1M+1A'),
    P(3, 4, r'把 $-2.0$ nC 的點電荷 Y 放在 (a) 所求的位置。求 X 所受合力的大小及方向。', r'A point charge Y of $-2.0$ nC is placed at the position found in (a). Find the magnitude and direction of the resultant force on X.',
      r'Z 推斥 X：$\dfrac{(1.0\times10^{-9})(9.0\times10^{-9})}{4\pi\varepsilon_0(0.40)^2}=%s$ N，指離 Z \quad 1M\\Y 吸引 X：$\dfrac{(1.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.10)^2}=%s$ N，指向 Y \quad 1M\\合力 $=%s$ N，指向 Y（Z） \quad 1A' % (sci(FZX, 3), sci(FYX, 3), sci(FYX - FZX, 3)),
      r'Z repels X: $\dfrac{(1.0\times10^{-9})(9.0\times10^{-9})}{4\pi\varepsilon_0(0.40)^2}=%s$ N, away from Z \quad 1M\\Y attracts X: $\dfrac{(1.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.10)^2}=%s$ N, towards Y \quad 1M\\Resultant $=%s$ N, towards Y (Z) \quad 1A' % (sci(FZX, 3), sci(FYX, 3), sci(FYX - FZX, 3)), '1M+1M+1A'),
    P(2, 3, r'假設 Y 可以沿直線自由移動。若 Y 被輕輕推向 Z，它會回到原位還是繼續移向 Z？解釋你的答案。', r'Suppose Y is free to move along the line. If Y is pushed slightly towards Z, will it return or continue to move towards Z? Explain your answer.',
      r'繼續移向 Z \quad 1\\Y 帶負電，移近 Z 時 Z 的吸引力增大、X 的吸引力減小，合力指向 Z \quad 1',
      r'It continues to move towards Z \quad 1\\Y is negative; nearer Z the attraction by Z increases and that by X decreases, so the resultant force points towards Z \quad 1', '1+1')],
   fig=fig_line([(0, '+', 'X ($+1.0$ nC)', 'above'), (6.0, '+', 'Z ($+9.0$ nC)', 'above')], dims=[(0, 6.0, '0.40 m')]))

# MS9 難：正方形四角電荷，中心放電荷使平衡
q9, a9 = 2.0e-9, 0.10
Fadj = K * q9 ** 2 / a9 ** 2
Fnet9 = Fadj * (math.sqrt(2) + 0.5)
Q9 = q9 * (math.sqrt(2) + 0.5) / 2


def fig_ms9():
    a = 1.1
    b = PIC + r'\draw[thin,dashed] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (-a, -a, a, a)
    b += r'\draw[thin,dotted] (%.2f,%.2f) -- (%.2f,%.2f);' % (-a, a, a, -a)
    for (x, y), lab, p in (((-a, a), 'A', 'above left'), ((a, a), 'B', 'above right'), ((a, -a), 'C', 'below right'), ((-a, -a), 'D', 'below left')):
        b += chg(x, y, '+', lab, p)
    b += r'\filldraw[fill=white] (0,0) circle (0.06); \node[above right,inner sep=2pt] at (0,0) {O};'
    b += dim(-a, a, -a - 0.65, '0.10 m')
    return b + END


sq(T, 3, r'四個 $+2.0$ nC 的點電荷固定在邊長 0.10 m 的正方形 ABCD 的四角，O 是正方形的中心，如圖所示。' + EPSZ,
   r'Four point charges of $+2.0$ nC are fixed at the corners of square ABCD of side 0.10 m. O is the centre of the square, as shown. ' + EPSE,
   [P(3, 4, r'求 C 處電荷所受合力的大小，並指出方向。', r'Find the magnitude of the resultant force on the charge at C and state its direction.',
      r'相鄰兩電荷各施力 $F_1=\dfrac{(2.0\times10^{-9})^2}{4\pi\varepsilon_0(0.10)^2}=%s$ N，互相垂直，合力 $\sqrt2F_1$ \quad 1M\\對角的電荷施力 $\dfrac{F_1}{2}$（距離 $\sqrt2\times0.10$ m），同沿對角線 \quad 1M\\合力 $=\left(\sqrt2+\dfrac12\right)F_1=%s$ N，沿 AC 指離 O \quad 1A' % (sci(Fadj, 3), sci(Fnet9, 3)),
      r'Each adjacent charge exerts $F_1=\dfrac{(2.0\times10^{-9})^2}{4\pi\varepsilon_0(0.10)^2}=%s$ N; these are perpendicular, giving $\sqrt2F_1$ \quad 1M\\The diagonal charge exerts $\dfrac{F_1}{2}$ (distance $\sqrt2\times0.10$ m) along the same diagonal \quad 1M\\Resultant $=\left(\sqrt2+\dfrac12\right)F_1=%s$ N, along AC away from O \quad 1A' % (sci(Fadj, 3), sci(Fnet9, 3)), '1M+1M+1A'),
    P(1, 2, r'要在 O 放一個點電荷，令四角的電荷所受的合力都是零。這個電荷應帶正電還是負電？解釋你的答案。', r'A point charge is to be placed at O so that the resultant force on each corner charge is zero. Should this charge be positive or negative? Explain your answer.',
      r'負電；它要把每個角上的電荷吸向 O，抵消指離 O 的合力 \quad 1', r'Negative; it must attract each corner charge towards O to cancel the resultant force away from O \quad 1', '1'),
    P(3, 4, r'求 O 處電荷的電荷量。', r'Find the charge to be placed at O.',
      r'O 與各角相距 $\dfrac{0.10}{\sqrt2}$ m，$r^2=0.0050$ m$^2$ \quad 1M\\$\dfrac{(2.0\times10^{-9})|Q|}{4\pi\varepsilon_0(0.0050)}=%s$ \quad 1M\\$|Q|=%s$ C，所以 O 處電荷為 $-%s$ C \quad 1A' % (sci(Fnet9, 3), sci(Q9, 3), sci(Q9, 3)),
      r'O is $\dfrac{0.10}{\sqrt2}$ m from each corner, $r^2=0.0050$ m$^2$ \quad 1M\\$\dfrac{(2.0\times10^{-9})|Q|}{4\pi\varepsilon_0(0.0050)}=%s$ \quad 1M\\$|Q|=%s$ C, so the charge at O is $-%s$ C \quad 1A' % (sci(Fnet9, 3), sci(Q9, 3), sci(Q9, 3)), '1M+1M+1A')],
   fig=fig_ms9())

# MS10 難：中垂線上的合力
Q10, a10, q10m = 5.0e-9, 0.10, 1.0e-9


def Fy(y):
    r2 = a10 ** 2 + y ** 2
    return 2 * K * Q10 * q10m / r2 * (y / math.sqrt(r2))


Fy1, Fy3 = Fy(0.10), Fy(0.30)


def fig_ms10():
    b = PIC + r'\draw[thin,dashed] (0,-0.4) -- (0,3.4);'
    b += r'\draw[thin] (-1.2,0) -- (1.2,0);'
    b += chg(-1.2, 0, '+', 'A', 'below') + chg(1.2, 0, '+', 'B', 'below')
    b += r'\filldraw[fill=white] (0,0) circle (0.06); \node[below,inner sep=3pt] at (0,0) {O};'
    b += r'\draw[thin] (-1.2,0) -- (0,1.2) -- (1.2,0);'
    b += r'\filldraw[fill=white] (0,1.2) circle (0.06); \node[right,inner sep=3pt] at (0,1.2) {P};'
    b += r'\filldraw[fill=white] (0,3.0) circle (0.06); \node[right,inner sep=3pt] at (0,3.0) {R};'
    b += dim(-1.2, 0, -1.0, '0.10 m') + dim(0, 1.2, -1.0, '0.10 m')
    b += r'\draw[thin,gray] (-0.1,1.2) -- (-1.95,1.2);'
    b += vdim(-1.8, 0, 1.2, '0.10 m', 'left')
    return b + END


sq(T, 3, r'兩個 $+5.0$ nC 的點電荷固定在 A 和 B，相距 0.20 m，O 是 AB 的中點。一個 $+1.0$ nC 的試驗電荷放在 AB 的中垂線上。P 和 R 是中垂線上與 O 相距 0.10 m 和 0.30 m 的兩點，如圖所示。' + EPSZ,
   r'Two point charges of $+5.0$ nC are fixed at A and B, 0.20 m apart, and O is the midpoint of AB. A test charge of $+1.0$ nC is placed on the perpendicular bisector of AB. P and R are points on the bisector 0.10 m and 0.30 m from O respectively, as shown. ' + EPSE,
   [P(1, 1, r'試驗電荷在 O 時所受的合力是多少？', r'What is the resultant force on the test charge at O?',
      r'零（兩力大小相等、方向相反） \quad 1', r'Zero (the two forces are equal and opposite) \quad 1', '1'),
    P(3, 4, r'求試驗電荷在 P 時所受合力的大小及方向。', r'Find the magnitude and direction of the resultant force on the test charge at P.',
      r'$r^2=0.10^2+0.10^2=0.020$ m$^2$，每力 $=\dfrac{(5.0\times10^{-9})(1.0\times10^{-9})}{4\pi\varepsilon_0(0.020)}=%s$ N \quad 1M\\沿 AB 方向的分量抵消，合力 $=2F\cos45^\circ$ \quad 1M\\$=%s$ N，沿中垂線指離 O \quad 1A' % (sci(K * Q10 * q10m / 0.02, 3), sci(Fy1, 3)),
      r'$r^2=0.10^2+0.10^2=0.020$ m$^2$, each force $=\dfrac{(5.0\times10^{-9})(1.0\times10^{-9})}{4\pi\varepsilon_0(0.020)}=%s$ N \quad 1M\\The components parallel to AB cancel, so the resultant $=2F\cos45^\circ$ \quad 1M\\$=%s$ N, along the bisector away from O \quad 1A' % (sci(K * Q10 * q10m / 0.02, 3), sci(Fy1, 3)), '1M+1M+1A'),
    P(2, 3, r'求試驗電荷在 R 時所受合力的大小。', r'Find the magnitude of the resultant force on the test charge at R.',
      r'$r^2=0.10^2+0.30^2=0.10$ m$^2$，$\cos\theta=\dfrac{0.30}{\sqrt{0.10}}$ \quad 1M\\合力 $=2\times\dfrac{(5.0\times10^{-9})(1.0\times10^{-9})}{4\pi\varepsilon_0(0.10)}\times\dfrac{0.30}{\sqrt{0.10}}=%s$ N \quad 1A' % sci(Fy3, 3),
      r'$r^2=0.10^2+0.30^2=0.10$ m$^2$, $\cos\theta=\dfrac{0.30}{\sqrt{0.10}}$ \quad 1M\\Resultant $=2\times\dfrac{(5.0\times10^{-9})(1.0\times10^{-9})}{4\pi\varepsilon_0(0.10)}\times\dfrac{0.30}{\sqrt{0.10}}=%s$ N \quad 1A' % sci(Fy3, 3), '1M+1A'),
    P(1, 2, r'解釋為何試驗電荷沿中垂線由 O 移向遠處時，合力先增大後減小。', r'Explain why, as the test charge moves along the bisector from O to far away, the resultant force first increases and then decreases.',
      r'在 O 合力為零，在很遠處兩力都趨向零，所以合力在兩者之間某處有最大值 \quad 1',
      r'The resultant is zero at O and tends to zero far away, so it must reach a maximum somewhere in between \quad 1', '1')],
   fig=fig_ms10())

# ---------- S（multi）----------
F1s = K * 3.0e-9 * 6.0e-9 / 0.10 ** 2
S(T, 1, 2, 3, r'點電荷 $+6.0$ nC 和 $-6.0$ nC 相距 0.20 m。一個 $+3.0$ nC 的點電荷放在兩者連線的中點。求它所受合力的大小及方向。' + EPSZ,
  r'Point charges $+6.0$ nC and $-6.0$ nC are 0.20 m apart. A point charge of $+3.0$ nC is placed at the midpoint of the line joining them. Find the magnitude and direction of the resultant force on it. ' + EPSE,
  r'每力 $=\dfrac{(6.0\times10^{-9})(3.0\times10^{-9})}{4\pi\varepsilon_0(0.10)^2}=%s$ N，兩力同向 \quad 1M\\合力 $=%s$ N，指向 $-6.0$ nC \quad 1A' % (sci(F1s, 3), sci(2 * F1s, 3)),
  r'Each force $=\dfrac{(6.0\times10^{-9})(3.0\times10^{-9})}{4\pi\varepsilon_0(0.10)^2}=%s$ N, both in the same direction \quad 1M\\Resultant $=%s$ N, towards the $-6.0$ nC charge \quad 1A' % (sci(F1s, 3), sci(2 * F1s, 3)))

Ra, Rb = 1.5e-5, 0.80e-5
S(T, 1, 3, 3, r'一個點電荷受到兩個互相垂直的靜電力，大小分別為 $1.5\times10^{-5}$ N 和 $8.0\times10^{-6}$ N。求合力的大小，以及合力與較大的力之間的夾角。',
  r'A point charge experiences two perpendicular electrostatic forces of magnitudes $1.5\times10^{-5}$ N and $8.0\times10^{-6}$ N. Find the magnitude of the resultant force and the angle between the resultant and the larger force.',
  r'$F=\sqrt{(1.5\times10^{-5})^2+(8.0\times10^{-6})^2}$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{0.80}{1.5}$，$\theta=%s^\circ$ \quad 1A' % (sci(math.hypot(Ra, Rb), 2), dg(math.degrees(math.atan(Rb / Ra)))),
  r'$F=\sqrt{(1.5\times10^{-5})^2+(8.0\times10^{-6})^2}$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{0.80}{1.5}$, $\theta=%s^\circ$ \quad 1A' % (sci(math.hypot(Ra, Rb), 2), dg(math.degrees(math.atan(Rb / Ra)))))

F3s = K * 4.0e-9 * 1.0e-9 / 0.30 ** 2
S(T, 2, 3, 3, r'兩個 $+4.0$ nC 的點電荷分別固定在 $(0.30\text{ m},\ 0)$ 和 $(0,\ 0.30\text{ m})$。一個 $+1.0$ nC 的點電荷放在原點。求它所受合力的大小及方向。' + EPSZ,
  r'Two point charges of $+4.0$ nC are fixed at $(0.30\text{ m},\ 0)$ and $(0,\ 0.30\text{ m})$. A point charge of $+1.0$ nC is placed at the origin. Find the magnitude and direction of the resultant force on it. ' + EPSE,
  r'每力 $=\dfrac{(4.0\times10^{-9})(1.0\times10^{-9})}{4\pi\varepsilon_0(0.30)^2}=%s$ N，一個指向 $-x$，一個指向 $-y$ \quad 1M\\合力 $=\sqrt2\times%s=%s$ N \quad 1A\\方向與 $-x$ 軸成 $45^\circ$，指向第三象限 \quad 1A' % (sci(F3s, 3), sci(F3s, 3), sci(math.sqrt(2) * F3s, 3)),
  r'Each force $=\dfrac{(4.0\times10^{-9})(1.0\times10^{-9})}{4\pi\varepsilon_0(0.30)^2}=%s$ N, one along $-x$ and one along $-y$ \quad 1M\\Resultant $=\sqrt2\times%s=%s$ N \quad 1A\\At $45^\circ$ to the $-x$ axis, pointing into the third quadrant \quad 1A' % (sci(F3s, 3), sci(F3s, 3), sci(math.sqrt(2) * F3s, 3)))

FX4 = K * 8.0e-9 * 2.0e-9 / 0.15 ** 2
FY4 = K * 2.0e-9 * 2.0e-9 / 0.05 ** 2
S(T, 2, 3, 4, r'點電荷 X（$+8.0$ nC）和 Y（$-2.0$ nC）固定在一條直線上，相距 0.10 m。一個 $+2.0$ nC 的點電荷 P 放在同一直線上 Y 的外側，與 Y 相距 0.050 m，如圖所示。求 P 所受合力的大小及方向。' + EPSZ,
  r'Point charges X ($+8.0$ nC) and Y ($-2.0$ nC) are fixed on a straight line, 0.10 m apart. A point charge P of $+2.0$ nC is placed on the same line outside Y, 0.050 m from Y, as shown. Find the magnitude and direction of the resultant force on P. ' + EPSE,
  r'X 推斥 P：$\dfrac{(8.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.15)^2}=%s$ N，指離 X \quad 1M\\Y 吸引 P：$\dfrac{(2.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.050)^2}=%s$ N，指向 Y \quad 1M\\合力 $=%s$ N，指向 Y（指向 X 的一方） \quad 1A' % (sci(FX4, 3), sci(FY4, 3), sci(FY4 - FX4, 3)),
  r'X repels P: $\dfrac{(8.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.15)^2}=%s$ N, away from X \quad 1M\\Y attracts P: $\dfrac{(2.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.050)^2}=%s$ N, towards Y \quad 1M\\Resultant $=%s$ N, towards Y (towards the side of X) \quad 1A' % (sci(FX4, 3), sci(FY4, 3), sci(FY4 - FX4, 3)),
  fig=fig_line([(0, '+', 'X', 'above'), (4.0, '-', 'Y', 'above'), (6.0, '+', 'P', 'above')], dims=[(0, 4.0, '0.10 m'), (4.0, 6.0, '0.050 m')]))

F5s = math.sqrt(3) * K * (3.0e-9) ** 2 / 0.040 ** 2
S(T, 2, 3, 3, r'三個 $+3.0$ nC 的點電荷固定在邊長 0.040 m 的等邊三角形的三個頂點。求其中一個電荷所受合力的大小。' + EPSZ,
  r'Three point charges of $+3.0$ nC are fixed at the vertices of an equilateral triangle of side 0.040 m. Find the magnitude of the resultant force on one of the charges. ' + EPSE,
  r'每力 $F=\dfrac{(3.0\times10^{-9})^2}{4\pi\varepsilon_0(0.040)^2}=%s$ N \quad 1M\\兩力夾角 $60^\circ$，合力 $=2F\cos30^\circ=\sqrt3F$ \quad 1M\\$=%s$ N \quad 1A' % (sci(K * 9e-18 / 0.0016, 3), sci(F5s, 3)),
  r'Each force $F=\dfrac{(3.0\times10^{-9})^2}{4\pi\varepsilon_0(0.040)^2}=%s$ N \quad 1M\\The forces are at $60^\circ$, so the resultant $=2F\cos30^\circ=\sqrt3F$ \quad 1M\\$=%s$ N \quad 1A' % (sci(K * 9e-18 / 0.0016, 3), sci(F5s, 3)))

QB6 = 2.0 * (0.20 / 0.10) ** 2
chk(QB6, 8.0)
S(T, 3, 3, 4, r'一個正點電荷放在 P 點。點電荷 A（$+2.0$ nC）在 P 的正北方 0.10 m，另一點電荷 B 在 P 的正東方 0.20 m。P 處電荷所受的合力指向正西南方（與正南及正西各成 $45^\circ$）。求 B 所帶的電荷。',
  r'A positive point charge is at P. Point charge A ($+2.0$ nC) is 0.10 m due north of P and another point charge B is 0.20 m due east of P. The resultant force on the charge at P points exactly south-west (at $45^\circ$ to both south and west). Find the charge on B.',
  r'A 推斥 P，力向南；合力有向西的分量，所以 B 推斥 P，B 帶正電 \quad 1\\兩分量相等：$\dfrac{2.0}{0.10^2}=\dfrac{Q_B}{0.20^2}$ \quad 1M\\$Q_B=+%s$ nC \quad 1A' % sf(QB6, 2),
  r'A repels P, giving a force to the south; the resultant has a westward component, so B repels P and is positive \quad 1\\The two components are equal: $\dfrac{2.0}{0.10^2}=\dfrac{Q_B}{0.20^2}$ \quad 1M\\$Q_B=+%s$ nC \quad 1A' % sf(QB6, 2))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('lines', 'MC'): 17, ('lines', 'SQ'): 10, ('lines', 'S'): 7,
                           ('uniform', 'MC'): 17, ('uniform', 'SQ'): 10, ('uniform', 'S'): 7,
                           ('multi', 'MC'): 16, ('multi', 'SQ'): 10, ('multi', 'S'): 6}), cnt
    for opts, correct, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == correct, (opts, correct, letter)
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, (i, q[k])
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        elif q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '上題' not in txt and '以上皆' not in txt and '<br' not in txt, i
    for got, exp in VAL:
        assert abs(got - exp) < 1e-6 * max(1, abs(exp)), (got, exp)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    assert all(10 <= a[k] <= 15 for k in 'ABCD'), a
    return d, a


_D, _A = _selfcheck()
if __name__ == '__main__':
    print('diff', dict(_D), 'answers', dict(_A),
          'figs', sum(1 for q in Q if q.get('fig') or q.get('fig_zh')),
          'SQ with fig', sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh'))))
