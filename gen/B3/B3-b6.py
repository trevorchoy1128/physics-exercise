# B3 新題（批次 B3-b6）：牛頓第二定律、牛頓第三定律、隔離體圖
# focus：以隔離體圖配合 F = ma 列方程的結構題為主。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次不用溫度計／燈泡）
import math
import random

TOPICS = {'n2': {'zh': '牛頓第二定律', 'en': "Newton's second law"},
          'n3': {'zh': '牛頓第三定律', 'en': "Newton's third law"},
          'fbd': {'zh': '隔離體圖', 'en': 'Free-body diagrams'}}

G = 9.81
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r' (Take $g=9.81$ m s$^{-2}$.)'
A2 = r'm s$^{-2}$'
MS = r'm s$^{-1}$'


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
    e = math.floor(math.log10(abs(x)) + 1e-12)
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def N(x, n=3):
    """力（N）：|x| ≥ 10000 用科學記數。"""
    return (r'$%s$ N' % sci(x, n)) if abs(x) >= 1e4 else '%s N' % sf(x, n)


def acc(x, n=3):
    return '%s %s' % (sf(x, n), A2)


def ok(x, y, tol=1e-9):
    assert abs(x - y) < tol * max(1, abs(y)), (x, y)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'


def ground(x1, x2, y=0.0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def ceiling(x1, x2, y):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.15, y, x, y + 0.15)
        x += 0.25
    return s


def wall(x, y1, y2, side='right'):
    k = 1 if side == 'right' else -1
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y1, x, y2)
    y = y1 + 0.1
    while y <= y2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + 0.15 * k, y - 0.15)
        y += 0.25
    return s


def box(x1, y1, x2, y2, lab=None, fill='gray!15'):
    s = r'\filldraw[fill=%s,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x1, y1, x2, y2)
    if lab:
        s += r'\node at (%.3f,%.3f) {%s};' % ((x1 + x2) / 2, (y1 + y2) / 2, lab)
    return s


def arr(x, y, dx, dy, lab=None, pos=None, thick='very thick'):
    if pos is None:
        if abs(dy) >= abs(dx):
            pos = 'above' if dy > 0 else 'below'
        else:
            pos = 'right' if dx > 0 else 'left'
    s = r'\draw[->,%s] (%.3f,%.3f) -- (%.3f,%.3f)' % (thick, x, y, x + dx, y + dy)
    if lab:
        s += r' node[%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def motion(x, y, L, length=1.0, txt=None, left=False):
    t = txt or {'zh': '運動方向', 'en': 'direction of motion'}[L]
    dx = -length if left else length
    return (r'\draw[->,thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + dx, y) +
            r'\node[above,inner sep=1pt,font=\footnotesize] at (%.2f,%.2f) {%s};' % (x + dx / 2, y + 0.06, t))


def fbd(forces, w=0.7, h=0.55, lab=None, x0=0.0, y0=0.0):
    """forces = [(u/d/l/r, 長度, 標籤, 沿邊偏移, 標籤位置)]，箭咀由方塊邊緣出發。"""
    s = box(x0 - w / 2, y0 - h / 2, x0 + w / 2, y0 + h / 2, lab)
    for f in forces:
        d, ln, lb = f[0], f[1], f[2]
        off = f[3] if len(f) > 3 else 0.0
        ps = f[4] if len(f) > 4 else None
        if d == 'u':
            s += arr(x0 + off, y0 + h / 2, 0, ln, lb, ps)
        elif d == 'd':
            s += arr(x0 + off, y0 - h / 2, 0, -ln, lb, ps)
        elif d == 'r':
            s += arr(x0 + w / 2, y0 + off, ln, 0, lb, ps)
        else:
            s += arr(x0 - w / 2, y0 + off, -ln, 0, lb, ps)
    return s


def opt4(panels, sep=3.6, top=1.7):
    s = PIC
    for i, p in enumerate(panels):
        s += r'\begin{scope}[shift={(%.2f,0)}]%s\node[font=\sffamily\bfseries] at (-1.2,%.2f) {%s};\end{scope}' % (
            i * sep, p, top, 'ABCD'[i])
    return s + END


def stick(x, y, h=1.7, arms=None, legs='stand'):
    """簡單人形：(x,y) 雙腳中點。arms=[(dx,dy),...] 手的終點（相對肩）。"""
    hip = y + 0.45 * h
    sh = y + 0.78 * h
    r = 0.1 * h
    s = r'\draw[thick] (%.3f,%.3f) circle (%.3f);' % (x, sh + r + 0.02, r)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, sh, x, hip)
    if legs == 'stand':
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, hip, x - 0.15 * h, y, x, hip, x + 0.15 * h, y)
    else:
        lx, rx = legs
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, hip, x + lx, y, x, hip, x + rx, y)
    if arms is None:
        arms = [(-0.2 * h, -0.33 * h), (0.2 * h, -0.33 * h)]
    for (ax, ay) in arms:
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, sh - 0.05, x + ax, sh - 0.05 + ay)
    return s


def table(rows, cw=1.3, hw=2.6, rh=0.62):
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


def graph(xmax, dx, ymin, ymax, dy, xlab, ylab, lines=(), kx=1, ky=1, c=0.45, ytl=None, dash=()):
    """方格線圖（正方形方格）。dx, dy：每格代表的數值；kx, ky：每幾格標一個刻度。"""
    X = lambda v: v / dx * c
    Y = lambda v: v / dy * c
    W, Y0, Y1 = X(xmax), Y(ymin), Y(ymax)
    b = PIC
    b += r'\draw[gray!40,step=%.3f] (0,%.3f) grid (%.3f,%.3f);' % (c, Y0, W, Y1)
    b += r'\draw[->] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (Y0, Y1 + 0.45, ylab)
    b += r'\draw[->] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.45, xlab)
    nx = int(round(xmax / dx))
    for i in range(kx, nx + 1, kx):
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%g};' % (X(i * dx), i * dx)
    b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    ny1 = int(round(ymax / dy))
    for j in range(ky, ny1 + 1, ky):
        lab = (ytl or (lambda v: ('%g' % v)))(j * dy)
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (Y(j * dy), lab)
    for pts in lines:
        b += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(p[0]), Y(p[1])) for p in pts) + ';'
    for (x, y) in dash:
        b += r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f);' % (X(x), X(x), Y(y))
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tr(L, zh, en):
    return zh if L == 'zh' else en


def surf(L, x, y, rough=False):
    t = tr(L, '粗糙水平面' if rough else '光滑水平面', 'rough horizontal surface' if rough else 'smooth horizontal surface')
    return r'\node[below,font=\footnotesize] at (%.2f,%.2f) {%s};' % (x, y, t)


# ---------- 情境圖 ----------
def row(L, labs, ws, string=False, force=None, fside='left', rough=False, hs=None, fill='gray!15'):
    """地上一排方塊（接觸或以繩相連）。"""
    b = PIC
    x = 1.7
    pos = []
    gap = 1.0 if string else 0.0
    hs = hs or [0.9] * len(labs)
    for lab, w, h in zip(labs, ws, hs):
        b += box(x, 0, x + w, h, lab, fill)
        pos.append((x, x + w))
        x += w + gap
    if string:
        for i in range(len(pos) - 1):
            b += r'\draw[thick] (%.2f,0.45) -- (%.2f,0.45);' % (pos[i][1], pos[i + 1][0])
    end = x - gap
    b += ground(0.2, end + 1.9)
    if force:
        if fside == 'left':
            b += r'\draw[->,very thick] (0.2,0.45) -- (1.65,0.45) node[midway,above] {%s};' % force
        else:
            b += r'\draw[->,very thick] (%.2f,0.45) -- (%.2f,0.45) node[midway,above] {%s};' % (end + 0.05, end + 1.7, force)
    b += surf(L, (end + 2.1) / 2, -0.25, rough)
    return b + END


def tablepulley(L, m1, m2, fr=None):
    """桌面上的方塊以繩繞過桌邊滑輪連接懸掛的砝碼。"""
    t = tr(L, '粗糙水平桌面' if fr else '光滑水平桌面', 'rough horizontal table' if fr else 'smooth horizontal table')
    b = PIC
    b += r'\draw[thick] (0,1.6) -- (5.0,1.6) -- (5.0,-1.6);'
    b += box(1.0, 1.6, 2.8, 2.4, m1)
    b += r'\node[below,font=\footnotesize] at (2.2,1.55) {%s};' % t
    b += r'\draw[thick] (2.8,2.0) -- (5.25,2.0);'
    b += r'\draw[thick,fill=white] (5.25,1.75) circle (0.25); \draw[thick] (5.0,1.6) -- (5.25,1.75);'
    b += r'\draw[thick] (5.5,1.75) -- (5.5,0.2);'
    b += box(5.15, -0.5, 5.85, 0.2, None, 'gray!35') + r'\node[right] at (5.9,-0.15) {%s};' % m2
    return b + END


def dblpulley(L, mA, mB, mC):
    t = tr(L, '光滑水平桌面', 'smooth horizontal table')
    b = PIC
    b += r'\draw[thick] (0,-1.8) -- (0,1.6) -- (5.0,1.6) -- (5.0,-1.8);'
    b += box(1.7, 1.6, 3.3, 2.4, 'B') + r'\node[above] at (2.5,2.4) {%s};' % mB
    b += r'\node[below,font=\footnotesize] at (2.5,1.55) {%s};' % t
    b += r'\draw[thick] (1.7,2.0) -- (-0.25,2.0) (3.3,2.0) -- (5.25,2.0);'
    b += r'\draw[thick,fill=white] (-0.25,1.75) circle (0.25) (5.25,1.75) circle (0.25);'
    b += r'\draw[thick] (0,1.6) -- (-0.25,1.75) (5.0,1.6) -- (5.25,1.75);'
    b += r'\draw[thick] (-0.5,1.75) -- (-0.5,0.2) (5.5,1.75) -- (5.5,-0.2);'
    b += box(-0.85, -0.5, -0.15, 0.2, 'A', 'gray!35') + r'\node[left] at (-0.9,-0.15) {%s};' % mA
    b += box(5.15, -0.95, 5.85, -0.2, 'C', 'gray!35') + r'\node[right] at (5.9,-0.575) {%s};' % mC
    return b + END


def atwood(L, m1, m2, labs=('P', 'Q'), balance=False):
    b = PIC
    b += ceiling(-0.9, 2.3, 4.6)
    if balance:
        b += r'\draw[thick] (0.7,4.6) -- (0.7,4.35);'
        b += r'\draw[thick,fill=white] (0.5,3.35) rectangle (0.9,4.35);'
        for yy in (4.1, 3.9, 3.7, 3.5):
            b += r'\draw (0.58,%.2f) -- (0.82,%.2f);' % (yy, yy)
        b += r'\node[right,font=\footnotesize] at (0.95,3.85) {%s};' % tr(L, '彈簧秤', 'spring balance')
        b += r'\draw[thick] (0.7,3.35) -- (0.7,3.0);'
        cy = 2.7
    else:
        b += r'\draw[thick] (0.7,4.6) -- (0.7,3.6);'
        cy = 3.3
    b += r'\draw[thick,fill=white] (0.7,%.2f) circle (0.45); \fill (0.7,%.2f) circle (0.04);' % (cy, cy)
    b += r'\draw[thick] (0.25,%.2f) -- (0.25,1.9) (1.15,%.2f) -- (1.15,1.2);' % (cy, cy)
    b += box(-0.05, 1.1, 0.55, 1.9, labs[0], 'gray!25') + r'\node[left] at (-0.1,1.5) {%s};' % m1
    b += box(0.85, 0.3, 1.45, 1.2, labs[1], 'gray!40') + r'\node[right] at (1.5,0.75) {%s};' % m2
    return b + END


def crane2(L, top, bot, a=None):
    """吊鈎鋼纜吊起兩個以繩串連的貨箱。"""
    b = PIC
    b += r'\draw[thick] (1.0,4.0) -- (1.0,2.7);'
    b += r'\node[right,font=\footnotesize] at (1.05,3.5) {%s};' % tr(L, '鋼纜', 'cable')
    b += box(0.2, 1.7, 1.8, 2.7, 'P')
    b += r'\node[right] at (1.85,2.2) {%s};' % top
    b += r'\draw[thick] (1.0,1.7) -- (1.0,1.0);'
    b += r'\node[right,font=\footnotesize] at (1.05,1.35) {%s};' % tr(L, '繩', 'rope')
    b += box(0.4, 0.0, 1.6, 1.0, 'Q')
    b += r'\node[right] at (1.65,0.5) {%s};' % bot
    if a:
        b += r'\draw[->,very thick] (-0.5,1.0) -- (-0.5,2.2) node[midway,left] {%s};' % a
    return b + END


def train(L, labs, ws):
    """玩具火車（由左至右：最後一卡 … 機車），連接器用線表示。"""
    b = PIC
    x = 0.3
    xs = []
    for lab, w in zip(labs, ws):
        xs.append((x, x + w, lab))
        x += w + 0.5
    for (x0, x1, lab) in xs:
        b += box(x0, 0.32, x1, 1.22, lab, 'gray!12')
        b += r'\draw[thick,fill=white] (%.2f,0.16) circle (0.15) (%.2f,0.16) circle (0.15);' % (x0 + 0.35, x1 - 0.35)
    for i in range(len(xs) - 1):
        b += r'\draw[thick] (%.2f,0.65) -- (%.2f,0.65);' % (xs[i][1], xs[i + 1][0])
    end = xs[-1][1]
    b += r'\draw[->,thick] (%.2f,1.6) -- (%.2f,1.6) node[midway,above,font=\footnotesize] {%s};' % (end - 1.0, end + 0.3, tr(L, '運動方向', 'direction of motion'))
    b += r'\draw[thick] (0,0) -- (%.2f,0);' % (end + 0.5)
    return b + END


def car_trailer(L, mc_, mt):
    t = tr(L, ('拖車', '汽車', '拖桿'), ('trailer', 'car', 'tow bar'))
    b = PIC
    b += box(-0.1, 0.35, 2.1, 1.35, t[0], 'gray!10')
    b += r'\draw[thick,fill=white] (1.0,0.18) circle (0.17);'
    b += r'\draw[thick] (2.1,0.75) -- (3.4,0.75);'
    b += r'\node[above,font=\footnotesize,inner sep=1pt] at (2.75,0.78) {%s};' % t[2]
    b += r'\filldraw[fill=gray!20,draw=black,thick] (3.4,0.35) -- (3.4,1.3) -- (4.4,1.3) -- (4.9,1.9) -- (6.0,1.9) -- (6.5,1.3) -- (7.0,1.2) -- (7.0,0.35) -- cycle;'
    b += r'\node at (5.2,0.8) {%s};' % t[1]
    b += r'\draw[thick,fill=white] (4.0,0.2) circle (0.2) (6.3,0.2) circle (0.2);'
    b += r'\node[above] at (1.0,1.35) {%s}; \node[above] at (5.45,1.9) {%s};' % (mt, mc_)
    b += r'\draw[thick] (-0.4,0) -- (7.6,0);'
    b += r'\draw[->,thick] (6.6,2.35) -- (7.6,2.35) node[midway,above,font=\footnotesize] {%s};' % tr(L, '運動方向', 'direction of motion')
    return b + END


def stack(L, top, bot, force=None, rough=False):
    b = PIC
    b += box(1.6, 0, 4.4, 0.9, 'Q')
    b += box(2.3, 0.9, 3.7, 1.6, 'P', 'gray!35')
    b += r'\node[above] at (3.0,1.6) {%s};' % top
    b += r'\node[left] at (1.55,0.45) {%s};' % bot
    b += ground(0.2, 6.0)
    if force:
        b += r'\draw[->,very thick] (4.4,0.55) -- (5.9,0.55) node[midway,above] {%s};' % force
    b += surf(L, 3.0, -0.25, rough)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('A' * 13 + 'B' * 12 + 'C' * 13 + 'D' * 12)
random.Random(3606).shuffle(_LET)
_it = iter(_LET)


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = next(_it)
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    assert len(opts) == 3
    opts.insert(pos, correct)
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


def mcfig(topic, diff, zh, en, correct_panel, wrong_panels, why_zh, why_en, sep=3.6, top=1.7, extra=None):
    """選項是圖。why_zh / why_en 是 function(正確字母, [錯誤字母…按 wrong_panels 次序])。"""
    letter = next(_it)
    pos = 'ABCD'.index(letter)
    pan = list(wrong_panels)
    pan.insert(pos, correct_panel)
    wl = [x for x in 'ABCD' if x != letter]
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'opts': ['A', 'B', 'C', 'D'], 'optfig': True,
         'why_zh': why_zh(letter, wl), 'why_en': why_en(letter, wl)}
    if extra:
        d['fig_zh'] = opt4(pan, sep, top).replace(END, extra('zh') + END)
        d['fig_en'] = opt4(pan, sep, top).replace(END, extra('en') + END)
    else:
        d['fig'] = opt4(pan, sep, top)
    CHECK.append((d['opts'], letter, letter))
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


Q = []
VT = r'$v$ / m s$^{-1}$'
TS = r'$t$ / s'

# =====================================================================
#                       牛頓第二定律  MC（17）
# =====================================================================
T = 'n2'

# N1 易：掃地機械人
m, F, f = 3.2, 4.0, 1.6
a = (F - f) / m
Q.append(mc(T, 1,
    r'一部質量為 $3.2$ kg 的掃地機械人在水平地板上直線行駛。地板對它的向前推動力為 $4.0$ N，作用於它的總阻力為 $1.6$ N。機械人的加速度是多少？',
    r'A robot vacuum cleaner of mass $3.2$ kg moves in a straight line on a horizontal floor. The forward driving force on it is $4.0$ N and the total resistive force on it is $1.6$ N. What is the acceleration of the robot?',
    acc(a), [acc(F / m), acc((F + f) / m), acc(f / m)],
    r'合力 $=4.0-1.6=2.4$ N，$a=\dfrac{2.4}{3.2}=%s$ %s。%s 只用了推動力；%s 把兩個力相加；%s 只用了阻力。' % (sf(a), A2, acc(F / m), acc((F + f) / m), acc(f / m)),
    r'Net force $=4.0-1.6=2.4$ N, so $a=\dfrac{2.4}{3.2}=%s$ %s. %s uses the driving force only; %s adds the two forces; %s uses the resistive force only.' % (sf(a), A2, acc(F / m), acc((F + f) / m), acc(f / m))))

# N2 易：合力與運動方向相反
Q.append(mc(T, 1,
    r'一個冰球在水平冰面上向東滑行。由某一刻起，作用於冰球的合力是一個向西的恆力。在冰球停下之前，它會怎樣運動？',
    r'An ice puck slides eastwards on horizontal ice. From a certain instant, the net force on the puck is a constant force towards the west. Before the puck stops, how does it move?',
    ('繼續向東移動，速率均勻減小', 'it keeps moving east and its speed decreases uniformly'),
    [('立即改為向西移動', 'it immediately starts moving west'),
     ('繼續向東移動，速率不變', 'it keeps moving east at a constant speed'),
     ('繼續向東移動，速率均勻增加', 'it keeps moving east and its speed increases uniformly')],
    r'合力向西，所以加速度向西，與速度（向東）方向相反，冰球減速；合力恆定，加速度恆定，速率均勻減小。力決定加速度的方向，不是速度的方向，所以冰球不會立即向西移動。',
    r'The net force is westwards, so the acceleration is westwards, opposite to the velocity (east): the puck slows down. A constant net force gives a constant acceleration, so the speed decreases uniformly. A force fixes the direction of the acceleration, not of the velocity, so the puck does not move west at once.'))

# N3 易：水桶由井中拉起
m, Tn = 8.0, 90.0
a = (Tn - m * G) / m
Q.append(mc(T, 1,
    r'一條豎直的繩把一桶質量為 $8.0$ kg 的水由井中拉上來，繩的張力為 90 N。水桶的加速度是多少？%s' % GZ,
    r'A vertical rope pulls a bucket of water of mass $8.0$ kg up from a well. The tension in the rope is 90 N. What is the acceleration of the bucket?%s' % GE,
    ('%s，向上' % acc(a), '%s upwards' % acc(a)),
    [('%s，向下' % acc(a), '%s downwards' % acc(a)), ('%s，向上' % acc(Tn / m), '%s upwards' % acc(Tn / m)),
     ('%s，向上' % acc((Tn + m * G) / m), '%s upwards' % acc((Tn + m * G) / m))],
    r'重量 $=8.0\times9.81=%s$ N $<90$ N，合力向上。$a=\dfrac{90-%s}{8.0}=%s$ %s，向上。%s 漏了重量；%s 把重量與張力相加。' % (sf(m * G), sf(m * G), sf(a), A2, acc(Tn / m), acc((Tn + m * G) / m)),
    r'Weight $=8.0\times9.81=%s$ N $<90$ N, so the net force is upwards. $a=\dfrac{90-%s}{8.0}=%s$ %s upwards. %s leaves out the weight; %s adds the weight to the tension.' % (sf(m * G), sf(m * G), sf(a), A2, acc(Tn / m), acc((Tn + m * G) / m)),
    fig=PIC + ceiling(-0.8, 0.8, 2.8) + r'\draw[thick] (0,2.8) -- (0,1.47);' +
    r'\draw[thick] (-0.6,1.1) .. controls (-0.6,1.6) and (0.6,1.6) .. (0.6,1.1);' +
    r'\draw[thick,fill=gray!20] (-0.6,1.1) -- (0.6,1.1) -- (0.48,0.2) -- (-0.48,0.2) -- cycle;' +
    r'\node at (0,0.65) {8.0 kg};\node[right] at (0.05,2.2) {90 N};' + END))

# N4 易：單位 g
m, F = 0.500, 2.0
Q.append(mc(T, 1,
    r'一個 500 g 的物體受到 $2.0$ N 的合力作用。物體的加速度是多少？',
    r'An object of mass 500 g is acted on by a net force of $2.0$ N. What is the acceleration of the object?',
    acc(F / m, 2), [acc(F / 500, 2), acc(500 / F, 3), acc(m / F, 2)],
    r'$m=500$ g $=0.500$ kg，$a=\dfrac{2.0}{0.500}=4.0$ %s。%s 是沒有把 g 換成 kg；%s 和 %s 是把公式倒轉。' % (A2, acc(F / 500, 2), acc(500 / F, 3), acc(m / F, 2)),
    r'$m=500$ g $=0.500$ kg, so $a=\dfrac{2.0}{0.500}=4.0$ %s. %s comes from not converting g to kg; %s and %s invert the formula.' % (A2, acc(F / 500, 2), acc(500 / F, 3), acc(m / F, 2))))

# N5 易：合力加倍、質量變三倍
Q.append(mc(T, 1,
    r'合力 $F$ 使質量為 $m$ 的物體產生加速度 $a$。若合力變為 $2F$，而物體的質量變為 $3m$，加速度變為多少？',
    r'A net force $F$ gives an object of mass $m$ an acceleration $a$. If the net force becomes $2F$ and the mass becomes $3m$, what is the new acceleration?',
    r'$\dfrac{2}{3}a$', [r'$\dfrac{3}{2}a$', r'$6a$', r'$\dfrac{1}{6}a$'],
    r'$a=\dfrac{F}{m}$，新的加速度 $=\dfrac{2F}{3m}=\dfrac{2}{3}a$。$\dfrac{3}{2}a$ 是把分子分母倒轉；$6a$ 是把兩個倍數相乘。',
    r'$a=\dfrac{F}{m}$, so the new acceleration is $\dfrac{2F}{3m}=\dfrac{2}{3}a$. $\dfrac{3}{2}a$ inverts the ratio; $6a$ multiplies the two factors.'))

# N6 中：玩具火車
mL, mw, F = 0.90, 0.30, 2.4
a = F / (mL + 2 * mw)
T1 = 2 * mw * a
Q.append(mc(T, 2,
    r'一部玩具火車由機車和兩卡相同的車卡組成，在光滑的水平路軌上行駛，如圖所示。機車的質量為 $0.90$ kg，每卡車卡的質量為 $0.30$ kg。路軌對機車的向前推動力為 $2.4$ N。機車與車卡 1 之間的連接器的張力是多少？',
    r'A toy train consists of a locomotive and two identical carriages on a smooth horizontal track, as shown. The locomotive has a mass of $0.90$ kg and each carriage has a mass of $0.30$ kg. The forward driving force of the track on the locomotive is $2.4$ N. What is the tension in the coupling between the locomotive and carriage 1?',
    N(T1, 2), [N(F, 2), N(mL * a, 2), N(mw * a, 2)],
    r'整體：$a=\dfrac{2.4}{0.90+0.30+0.30}=%s$ %s。該連接器要拉動兩卡車卡：$T=0.60\times%s=%s$ N。%s 是整個推動力；%s 是機車本身所需的合力；%s 只拉一卡車卡，是車卡 1 與車卡 2 之間的張力。' % (sf(a, 2), A2, sf(a, 2), sf(T1, 2), N(F, 2), N(mL * a, 2), N(mw * a, 2)),
    r'Whole train: $a=\dfrac{2.4}{0.90+0.30+0.30}=%s$ %s. This coupling pulls both carriages: $T=0.60\times%s=%s$ N. %s is the whole driving force; %s is the net force on the locomotive itself; %s pulls one carriage only, i.e. the tension between carriages 1 and 2.' % (sf(a, 2), A2, sf(a, 2), sf(T1, 2), N(F, 2), N(mL * a, 2), N(mw * a, 2)),
    **figs(lambda L: train(L, [tr(L, '車卡 2', 'carriage 2'), tr(L, '車卡 1', 'carriage 1'), tr(L, '機車', 'locomotive')], [1.9, 1.9, 2.2]))))

# N7 中：阿特伍德機的張力
m1, m2 = 0.40, 0.60
a = (m2 - m1) * G / (m1 + m2)
Tn = m1 * (G + a)
Q.append(mc(T, 2,
    r'物體 P（$0.40$ kg）和物體 Q（$0.60$ kg）以一條輕繩連接，輕繩繞過一個固定的光滑滑輪，如圖所示。兩物體由靜止釋放。繩的張力是多少？%s' % GZ,
    r'Objects P ($0.40$ kg) and Q ($0.60$ kg) are connected by a light string passing over a fixed smooth pulley, as shown. They are released from rest. What is the tension in the string?%s' % GE,
    N(Tn), [N(m1 * G), N(m2 * G), N((m1 + m2) / 2 * G)],
    r'整體：$a=\dfrac{(0.60-0.40)\times9.81}{0.40+0.60}=%s$ %s。對 P（向上加速）：$T-0.40g=0.40a$，$T=0.40(9.81+%s)=%s$ N。%s 是 P 的重量（以為靜止）；%s 是 Q 的重量（Q 向下加速，$T$ 必小於它）；%s 是兩重量的平均值。' % (sf(a), A2, sf(a), sf(Tn), N(m1 * G), N(m2 * G), N((m1 + m2) / 2 * G)),
    r'Whole system: $a=\dfrac{(0.60-0.40)\times9.81}{0.40+0.60}=%s$ %s. For P (accelerating upwards): $T-0.40g=0.40a$, so $T=0.40(9.81+%s)=%s$ N. %s is the weight of P (as if at rest); %s is the weight of Q (Q accelerates downwards, so $T$ must be smaller); %s is the average of the two weights.' % (sf(a), A2, sf(a), sf(Tn), N(m1 * G), N(m2 * G), N((m1 + m2) / 2 * G)),
    **figs(atwood, '0.40 kg', '0.60 kg')))

# N8 中：起重機吊起兩個串連貨箱
mP, mQ, a = 120, 80, 0.50
TQ = mQ * (G + a)
Q.append(mc(T, 2,
    r'起重機的鋼纜吊着貨箱 P（120 kg），貨箱 Q（80 kg）以一條繩掛在 P 下面，如圖所示。兩個貨箱一起以 $0.50$ %s 豎直向上加速。連接 P 和 Q 的繩的張力是多少？%s' % (A2, GZ),
    r'The cable of a crane holds crate P (120 kg), and crate Q (80 kg) hangs below P by a rope, as shown. The two crates accelerate vertically upwards together at $0.50$ %s. What is the tension in the rope joining P and Q?%s' % (A2, GE),
    N(TQ), [N(mQ * G), N((mP + mQ) * (G + a)), N(mQ * (G - a))],
    r'對 Q：$T-80g=80a$，$T=80(9.81+0.50)=%s$ N。%s 只是 Q 的重量；%s 是鋼纜的張力（要拉動兩個貨箱）；%s 把加速度方向弄錯。' % (sf(TQ), N(mQ * G), N((mP + mQ) * (G + a)), N(mQ * (G - a))),
    r'For Q: $T-80g=80a$, so $T=80(9.81+0.50)=%s$ N. %s is just the weight of Q; %s is the tension in the cable (which lifts both crates); %s takes the acceleration in the wrong direction.' % (sf(TQ), N(mQ * G), N((mP + mQ) * (G + a)), N(mQ * (G - a))),
    **figs(crane2, '120 kg', '80 kg', r'$0.50$ %s' % A2)))

# N9 中：由距離和時間求合力
m, sd, t = 0.50, 2.7, 3.0
a = 2 * sd / t ** 2
F = m * a
Q.append(mc(T, 2,
    r'一架 $0.50$ kg 的小車原本靜止在水平跑道上，受一個恆定的合力作用後，在 $3.0$ s 內移動了 $2.7$ m。作用於小車的合力是多少？',
    r'A trolley of mass $0.50$ kg is initially at rest on a horizontal runway. A constant net force acts on it and it moves $2.7$ m in $3.0$ s. What is the net force on the trolley?',
    N(F, 2), [N(m * sd / t ** 2, 2), N(m * sd / t, 2), N(m * 2 * sd / t, 2)],
    r'由靜止開始：$s=\dfrac{1}{2}at^2$，$a=\dfrac{2\times2.7}{3.0^2}=%s$ %s，$F=0.50\times%s=%s$ N。%s 漏了 $\dfrac{1}{2}$；%s 把平均速度當作加速度；%s 是 $m$ 乘末速度，沒有意義。' % (sf(a, 2), A2, sf(a, 2), sf(F, 2), N(m * sd / t ** 2, 2), N(m * sd / t, 2), N(m * 2 * sd / t, 2)),
    r'Starting from rest: $s=\dfrac{1}{2}at^2$, so $a=\dfrac{2\times2.7}{3.0^2}=%s$ %s and $F=0.50\times%s=%s$ N. %s misses the $\dfrac{1}{2}$; %s treats the average velocity as the acceleration; %s is $m$ times the final velocity, which is meaningless.' % (sf(a, 2), A2, sf(a, 2), sf(F, 2), N(m * sd / t ** 2, 2), N(m * sd / t, 2), N(m * 2 * sd / t, 2))))

# N11 中：粗糙桌面滑輪系統
m1, m2, f = 1.5, 0.50, 2.0
a = (m2 * G - f) / (m1 + m2)
Q.append(mc(T, 2,
    r'一個 $1.5$ kg 的木塊放在粗糙水平桌面上，以輕繩繞過光滑滑輪連接一個 $0.50$ kg 的懸掛砝碼，如圖所示。木塊所受的摩擦力為 $2.0$ N。系統由靜止釋放後的加速度是多少？%s' % GZ,
    r'A $1.5$ kg block on a rough horizontal table is connected by a light string over a smooth pulley to a hanging mass of $0.50$ kg, as shown. The friction on the block is $2.0$ N. What is the acceleration of the system after it is released from rest?%s' % GE,
    acc(a), [acc(m2 * G / (m1 + m2)), acc((m2 * G - f) / m1), acc(m2 * G / m1)],
    r'整體：$a=\dfrac{0.50\times9.81-2.0}{1.5+0.50}=%s$ %s。%s 漏了摩擦力；%s 只除以木塊的質量，漏了砝碼也要加速；%s 兩樣都錯。' % (sf(a), A2, acc(m2 * G / (m1 + m2)), acc((m2 * G - f) / m1), acc(m2 * G / m1)),
    r'Whole system: $a=\dfrac{0.50\times9.81-2.0}{1.5+0.50}=%s$ %s. %s leaves out friction; %s divides by the mass of the block only, forgetting that the hanging mass also accelerates; %s makes both mistakes.' % (sf(a), A2, acc(m2 * G / (m1 + m2)), acc((m2 * G - f) / m1), acc(m2 * G / m1)),
    **figs(tablepulley, '1.5 kg', '0.50 kg', fr=True)))

# N12 中：推三本相同的書
Q.append(mc(T, 2,
    r'三個相同的盒子 X、Y、Z 並排放在光滑的水平桌面上。一個 $6.0$ N 的水平力推 X，使三個盒子一起加速，如圖所示。Y 對 Z 的力是多少？',
    r'Three identical boxes X, Y and Z are placed side by side on a smooth horizontal table. A horizontal force of $6.0$ N pushes X so that the three boxes accelerate together, as shown. What is the force exerted by Y on Z?',
    '2.0 N', ['6.0 N', '4.0 N', '3.0 N'],
    r'設每個盒子質量為 $m$：$a=\dfrac{6.0}{3m}$。Z 只靠 Y 推動：$F_{YZ}=ma=\dfrac{6.0}{3}=2.0$ N。$4.0$ N 是 X 對 Y 的力（要推動 Y 和 Z）；$6.0$ N 以為力原封不動傳下去；$3.0$ N 是把力平分給兩個盒子。',
    r'Let each box have mass $m$: $a=\dfrac{6.0}{3m}$. Only Y pushes Z: $F_{YZ}=ma=\dfrac{6.0}{3}=2.0$ N. $4.0$ N is the force of X on Y (which pushes both Y and Z); $6.0$ N wrongly assumes the force is passed on unchanged; $3.0$ N shares the force between two boxes.',
    **figs(row, ['X', 'Y', 'Z'], [1.1, 1.1, 1.1], force='6.0 N')))

# N13 中：合力–時間線圖
m, F0, t1, t2 = 0.50, 2.0, 3.0, 5.0
v = F0 / m * t1
Q.append(mc(T, 2,
    r'一架 $0.50$ kg 的小車原本靜止在光滑水平跑道上。下圖顯示作用於小車的水平合力 $F$ 隨時間 $t$ 的變化。小車在 $t=5.0$ s 時的速率是多少？',
    r'A trolley of mass $0.50$ kg is initially at rest on a smooth horizontal runway. The graph shows how the horizontal net force $F$ on the trolley varies with time $t$. What is the speed of the trolley at $t=5.0$ s?',
    '%s %s' % (sf(v, 2), MS), ['%s %s' % (sf(F0 / m * t2, 2), MS), '0', '%s %s' % (sf(F0 / m * t1 / 2, 2), MS)],
    r'0–3.0 s：$a=\dfrac{2.0}{0.50}=4.0$ %s，$v=4.0\times3.0=12$ %s。3.0 s 後合力為零，小車以 12 %s 勻速運動（牛頓第一定律）。20 %s 是以為加速維持 5.0 s；「0」是以為沒有力便會停下；6.0 %s 是平均速度。' % (A2, MS, MS, MS, MS),
    r'0–3.0 s: $a=\dfrac{2.0}{0.50}=4.0$ %s, so $v=4.0\times3.0=12$ %s. After 3.0 s the net force is zero and the trolley keeps moving at 12 %s (Newton’s first law). 20 %s assumes the acceleration lasts 5.0 s; “0” assumes it stops without a force; 6.0 %s is the average velocity.' % (A2, MS, MS, MS, MS),
    fig=graph(6, 1, 0, 3, 0.5, TS, r'$F$ / N', lines=[[(0, 2), (3, 2)], [(3, 0), (6, 0)]], kx=1, ky=2, c=0.55, dash=[(3, 2)])))

# N14 中：合力逐漸減小（判斷題）
Q.append(mc(T, 2,
    r'一個物體原本靜止在光滑水平面上。一個水平力 $F$ 作用於物體，$F$ 由某數值開始均勻減小，直至零。在這段時間內，以下哪些描述是正確的？\\(1) 物體的加速度逐漸減小。\\(2) 物體的速率逐漸減小。\\(3) 當 $F$ 減至零時，物體的速率最大。',
    r'An object is initially at rest on a smooth horizontal surface. A horizontal force $F$ acts on it; $F$ decreases uniformly from a certain value to zero. Which of the following descriptions about this period are correct?\\(1) The acceleration of the object decreases gradually.\\(2) The speed of the object decreases gradually.\\(3) The speed of the object is the greatest when $F$ becomes zero.',
    st('13'), [st('1'), st('12'), st('23')],
    r'(1) $a=\dfrac{F}{m}$，$F$ 減小，$a$ 減小 ✓。(2) 合力始終與運動方向相同，物體一直在加速，只是加速得愈來愈慢，速率不斷增加 ✗。(3) $F$ 減至零前速率一直增加，所以 $F=0$ 時速率最大 ✓。選 (2) 是把「加速度減小」誤當「速率減小」。',
    r'(1) $a=\dfrac{F}{m}$; as $F$ decreases, $a$ decreases ✓. (2) The net force is always along the motion, so the object keeps speeding up, only more slowly; the speed keeps increasing ✗. (3) The speed increases until $F$ reaches zero, so it is greatest at $F=0$ ✓. Choosing (2) confuses a decreasing acceleration with a decreasing speed.'))

# N15 中：減速滑行求摩擦力（兩步）
m, u, t, Fp = 2.4, 5.0, 2.0, 15.0
f = m * u / t
a2 = (Fp - f) / m
Q.append(mc(T, 2,
    r'一個 $2.4$ kg 的木箱在粗糙水平地面上以 $5.0$ %s 滑行，沒有任何推力，$2.0$ s 後停下。若改用 $15$ N 的水平力在同一地面上推動該木箱，木箱的加速度是多少？（假設摩擦力恆定）' % MS,
    r'A $2.4$ kg crate slides at $5.0$ %s on rough level ground with no push and stops after $2.0$ s. If a horizontal force of $15$ N is now used to push the crate along the same ground, what is its acceleration? (Assume the friction is constant.)' % MS,
    acc(a2), [acc(Fp / m), acc((Fp + f) / m), acc((Fp - u / t) / m)],
    r'滑行時只受摩擦力：$a=\dfrac{5.0}{2.0}=2.5$ %s，$f=2.4\times2.5=%s$ N。推動時：$a=\dfrac{15-%s}{2.4}=%s$ %s。%s 漏了摩擦力；%s 把摩擦力當作幫助推動；%s 是把減速度 2.5 當作摩擦力（漏乘質量）。' % (A2, sf(f), sf(f), sf(a2), A2, acc(Fp / m), acc((Fp + f) / m), acc((Fp - u / t) / m)),
    r'While sliding, only friction acts: $a=\dfrac{5.0}{2.0}=2.5$ %s, so $f=2.4\times2.5=%s$ N. When pushed: $a=\dfrac{15-%s}{2.4}=%s$ %s. %s leaves out friction; %s treats friction as helping the push; %s takes the deceleration 2.5 as the friction (forgetting to multiply by the mass).' % (A2, sf(f), sf(f), sf(a2), A2, acc(Fp / m), acc((Fp + f) / m), acc((Fp - u / t) / m))))

# N16 難：小車與懸掛砝碼，求令加速度加倍的砝碼
M, m1 = 1.2, 0.30
a1 = m1 * G / (M + m1)
a2 = 2 * a1
m2 = M * a2 / (G - a2)
Q.append(mc(T, 3,
    r'一架 $1.2$ kg 的小車放在光滑水平桌面上，以輕繩繞過桌邊的光滑滑輪連接一個懸掛的砝碼。砝碼為 $0.30$ kg 時，系統的加速度為 $a$。要令加速度變為 $2a$，懸掛的砝碼應為多少？%s' % GZ,
    r'A $1.2$ kg trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging mass. When the hanging mass is $0.30$ kg, the acceleration of the system is $a$. What hanging mass is needed to make the acceleration $2a$?%s' % GE,
    '%s kg' % sf(m2, 2), ['%s kg' % sf(2 * m1, 2), '%s kg' % sf(4 * m1, 2), '%s kg' % sf(M * a2 / G, 2)],
    r'$a=\dfrac{0.30\times9.81}{1.5}=%s$ %s，$2a=%s$ %s。設新砝碼為 $m$：$mg=(1.2+m)(2a)$，$m(9.81-%s)=1.2\times%s$，$m=%s$ kg。$0.60$ kg 以為加速度與砝碼成正比，忽略了總質量亦增加；%s kg 是列式 $mg=1.2(2a)$ 時漏了砝碼本身也要加速。' % (sf(a1), A2, sf(a2), A2, sf(a2), sf(a2), sf(m2, 2), sf(M * a2 / G, 2)),
    r'$a=\dfrac{0.30\times9.81}{1.5}=%s$ %s, so $2a=%s$ %s. Let the new mass be $m$: $mg=(1.2+m)(2a)$, $m(9.81-%s)=1.2\times%s$, $m=%s$ kg. $0.60$ kg assumes the acceleration is proportional to the hanging mass, ignoring that the total mass also increases; %s kg comes from $mg=1.2(2a)$, forgetting that the hanging mass also accelerates.' % (sf(a1), A2, sf(a2), A2, sf(a2), sf(a2), sf(m2, 2), sf(M * a2 / G, 2))))

# N17 難：汽車與拖車
mc_, mt, F, fc, ft = 1200, 600, 3000, 400, 300
a = (F - fc - ft) / (mc_ + mt)
Tb = ft + mt * a
Q.append(mc(T, 3,
    r'一部 1200 kg 的汽車以拖桿拖着一架 600 kg 的拖車，在水平直路上向前加速，如圖所示。路面對汽車的向前推動力為 3000 N，汽車和拖車所受的阻力分別為 400 N 和 300 N。拖桿對拖車的拉力是多少？',
    r'A car of mass 1200 kg tows a trailer of mass 600 kg with a tow bar along a straight level road, accelerating forwards, as shown. The forward driving force of the road on the car is 3000 N. The resistive forces on the car and on the trailer are 400 N and 300 N respectively. What is the pull of the tow bar on the trailer?',
    N(Tb), [N(mt * a), N(F / 3), N(F - mc_ * a)],
    r'整體：$a=\dfrac{3000-400-300}{1800}=%s$ %s。對拖車：$T-300=600a$，$T=300+600\times%s=%s$ N。%s 漏了拖車的阻力；%s 是按質量比例分推動力，忽略了阻力；%s 是對汽車列式時漏了汽車的阻力。' % (sf(a), A2, sf(a), sf(Tb), N(mt * a), N(F / 3), N(F - mc_ * a)),
    r'Whole system: $a=\dfrac{3000-400-300}{1800}=%s$ %s. For the trailer: $T-300=600a$, so $T=300+600\times%s=%s$ N. %s leaves out the resistance on the trailer; %s shares the driving force by mass and ignores resistance; %s comes from the car’s equation with the car’s resistance left out.' % (sf(a), A2, sf(a), sf(Tb), N(mt * a), N(F / 3), N(F - mc_ * a)),
    **figs(car_trailer, '1200 kg', '600 kg')))
ok(Tb, F - fc - mc_ * a)

# N18 難：阿特伍德機，由加速度求質量比
Q.append(mc(T, 3,
    r'兩個物體以一條輕繩連接，輕繩繞過一個固定的光滑滑輪。由靜止釋放後，兩物體的加速度大小為 $\dfrac{g}{4}$。較重物體與較輕物體的質量之比是多少？',
    r'Two objects are connected by a light string passing over a fixed smooth pulley. After release from rest, the magnitude of their acceleration is $\dfrac{g}{4}$. What is the ratio of the mass of the heavier object to that of the lighter one?',
    '5 : 3', ['4 : 1', '5 : 4', '2 : 1'],
    r'設質量為 $M$ 和 $m$：$a=\dfrac{(M-m)g}{M+m}=\dfrac{g}{4}$，$4M-4m=M+m$，$3M=5m$，$M:m=5:3$。$4:1$ 以為 $a=\dfrac{m}{M}g$；$5:4$ 以為 $a=\dfrac{(M-m)g}{M}$。',
    r'Let the masses be $M$ and $m$: $a=\dfrac{(M-m)g}{M+m}=\dfrac{g}{4}$, so $4M-4m=M+m$, $3M=5m$ and $M:m=5:3$. $4:1$ assumes $a=\dfrac{m}{M}g$; $5:4$ assumes $a=\dfrac{(M-m)g}{M}$.'))

# =====================================================================
#                       牛頓第二定律  SQ（10）
# =====================================================================
FBDZ = r'（以方塊代表物體，每個力以由物體出發的箭咀表示並標名）'
FBDE = r' (Represent the object by a block; show each force by a labelled arrow starting from the object.)'


def bucket(L, lab, Tlab=None):
    b = PIC + ceiling(-0.8, 0.8, 2.8) + r'\draw[thick] (0,2.8) -- (0,1.47);'
    b += r'\draw[thick] (-0.6,1.1) .. controls (-0.6,1.6) and (0.6,1.6) .. (0.6,1.1);'
    b += r'\draw[thick,fill=gray!20] (-0.6,1.1) -- (0.6,1.1) -- (0.48,0.2) -- (-0.48,0.2) -- cycle;'
    b += r'\node at (0,0.65) {%s};' % lab
    b += r'\node[right,font=\footnotesize] at (0.05,2.1) {%s};' % tr(L, '繩', 'rope')
    return b + END


def sbblock(L, mlab, rd):
    """彈簧秤水平拉動桌上的木塊。"""
    b = PIC + box(0.4, 0, 1.9, 0.9, mlab)
    b += r'\draw[thick] (1.9,0.45) -- (2.4,0.45);'
    b += r'\draw[thick,fill=white] (2.4,0.25) rectangle (3.8,0.65);'
    for xx in (2.7, 2.95, 3.2, 3.45):
        b += r'\draw (%.2f,0.3) -- (%.2f,0.6);' % (xx, xx)
    b += r'\draw[thick] (3.8,0.45) -- (4.4,0.45);'
    b += r'\draw[->,very thick] (4.4,0.45) -- (5.3,0.45);'
    b += r'\node[above,font=\footnotesize] at (3.3,0.95) {%s};' % tr(L, '彈簧秤（讀數 %s）' % rd, 'spring balance (reading %s)' % rd)
    b += ground(0.0, 5.4) + surf(L, 2.7, -0.25, True)
    return b + END


# SQ1 易：電動輪椅
m, F, f = 95, 160, 65
a = (F - f) / m
Q.append(sq(T, 1,
    r'一部電動輪椅連乘客的總質量為 95 kg，由靜止開始在水平路面上直線前進。路面對輪椅的向前推動力為 160 N，作用於輪椅的總阻力為 65 N。',
    r'An electric wheelchair with its rider has a total mass of 95 kg. It starts from rest and moves in a straight line on a level path. The forward driving force of the path on the wheelchair is 160 N and the total resistive force on it is 65 N.',
    [P(2, 3, r'畫出輪椅（連乘客）的隔離體圖。' + FBDZ, r'Draw the free-body diagram of the wheelchair (with rider).' + FBDE,
       r'重量 $W$ 向下、正向反作用力 $R$ 向上 \quad 1\\推動力 160 N 向前、阻力 65 N 向後 \quad 1',
       r'Weight $W$ downwards and normal reaction $R$ upwards \quad 1\\Driving force 160 N forwards and resistive force 65 N backwards \quad 1', '1+1'),
     P(2, 2, r'求輪椅的加速度。', r'Find the acceleration of the wheelchair.',
       r'$F_{\text{合}}=160-65=95$ N \quad 1M\\$a=\dfrac{95}{95}=%s$ %s \quad 1A' % (sf(a, 2), A2),
       r'$F_{\text{net}}=160-65=95$ N \quad 1M\\$a=\dfrac{95}{95}=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(1, 2, r'求輪椅在 $4.0$ s 後的速率。', r'Find the speed of the wheelchair after $4.0$ s.',
       r'$v=at=%s\times4.0=%s$ %s \quad 1A' % (sf(a, 2), sf(4 * a, 2), MS), r'$v=at=%s\times4.0=%s$ %s \quad 1A' % (sf(a, 2), sf(4 * a, 2), MS), '1A')]))

# SQ2 易：井中拉起水桶
m, Tn = 6.0, 66
a = (Tn - m * G) / m
Q.append(sq(T, 1,
    r'一條豎直的繩把一個裝了水的水桶由井中向上拉，如圖所示。水桶連水的質量為 $6.0$ kg，繩的張力為 66 N。%s' % GZ,
    r'A vertical rope pulls a bucket of water up from a well, as shown. The bucket and water have a total mass of $6.0$ kg and the tension in the rope is 66 N.%s' % GE,
    [P(1, 2, r'畫出水桶的隔離體圖。', r'Draw the free-body diagram of the bucket.',
       r'張力 $T$ 向上、重量 $W$ 向下（$T$ 的箭咀較長） \quad 1', r'Tension $T$ upwards and weight $W$ downwards ($T$ longer) \quad 1', '1'),
     P(2, 2, r'求水桶的加速度。', r'Find the acceleration of the bucket.',
       r'$66-6.0\times9.81=6.0a$ \quad 1M\\$a=%s$ %s（向上） \quad 1A' % (sf(a), A2), r'$66-6.0\times9.81=6.0a$ \quad 1M\\$a=%s$ %s (upwards) \quad 1A' % (sf(a), A2), '1M+1A'),
     P(1, 2, r'其後，水桶仍向上移動，但繩的張力變得剛好等於水桶的重量。描述水桶此後的運動。',
       r'Later, while the bucket is still moving upwards, the tension becomes exactly equal to the weight of the bucket. Describe the motion of the bucket after that.',
       r'合力為零，水桶以勻速（恆定速度）向上移動。 \quad 1', r'The net force is zero, so the bucket moves upwards at a constant velocity. \quad 1', '1')],
    **figs(bucket, '6.0 kg')))

# SQ3 易：彈簧秤拉動木塊
m, F, f = 2.0, 5.0, 1.4
a = (F - f) / m
Q.append(sq(T, 1,
    r'一名學生用彈簧秤水平拉動一個 $2.0$ kg 的木塊，木塊在粗糙水平桌面上加速，彈簧秤的讀數為 $5.0$ N，如圖所示。木塊所受的摩擦力為 $1.4$ N。%s' % GZ,
    r'A student pulls a $2.0$ kg block horizontally with a spring balance so that the block accelerates on a rough horizontal table. The reading of the spring balance is $5.0$ N, as shown. The friction on the block is $1.4$ N.%s' % GE,
    [P(2, 3, r'畫出木塊的隔離體圖。' + FBDZ, r'Draw the free-body diagram of the block.' + FBDE,
       r'$W$ 向下及 $R$ 向上 \quad 1\\拉力 $5.0$ N 向右及摩擦力 $1.4$ N 向左 \quad 1', r'$W$ down and $R$ up \quad 1\\Pull $5.0$ N to the right and friction $1.4$ N to the left \quad 1', '1+1'),
     P(2, 2, r'求木塊的加速度。', r'Find the acceleration of the block.',
       r'$5.0-1.4=2.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), r'$5.0-1.4=2.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(1, 1, r'求桌面對木塊的正向反作用力。', r'Find the normal reaction of the table on the block.',
       r'豎直方向沒有加速度：$R=W=2.0\times9.81=%s$ N \quad 1A' % sf(m * G), r'No vertical acceleration: $R=W=2.0\times9.81=%s$ N \quad 1A' % sf(m * G), '1A')],
    **figs(sbblock, '2.0 kg', '5.0 N')))

# SQ4 中：粗糙桌面 + 滑輪，砝碼着地後
M, m, f, h = 0.80, 0.20, 0.50, 0.40
a = (m * G - f) / (M + m)
Tn = m * (G - a)
ok(Tn, f + M * a)
v = math.sqrt(2 * a * h)
d = f / M
Q.append(sq(T, 2,
    r'一架 $0.80$ kg 的小車放在粗糙水平桌面上，以輕繩繞過光滑滑輪連接一個 $0.20$ kg 的砝碼，如圖所示。小車所受的摩擦力恆為 $0.50$ N。系統由靜止釋放。%s' % GZ,
    r'A $0.80$ kg trolley on a rough horizontal table is connected by a light string over a smooth pulley to a $0.20$ kg mass, as shown. The friction on the trolley is constant at $0.50$ N. The system is released from rest.%s' % GE,
    [P(2, 3, r'分別畫出小車（只需畫水平方向的力）和砝碼的隔離體圖。', r'Draw the free-body diagrams of the trolley (horizontal forces only) and of the hanging mass.',
       r'小車：張力 $T$ 向右（向滑輪）、摩擦力 $f$ 向左 \quad 1\\砝碼：$T$ 向上、重量 $mg$ 向下 \quad 1',
       r'Trolley: tension $T$ towards the pulley and friction $f$ opposite \quad 1\\Mass: $T$ upwards and weight $mg$ downwards \quad 1', '1+1'),
     P(3, 3, r'對小車和砝碼分別列出運動方程，從而求系統的加速度。', r'Write the equations of motion for the trolley and for the mass, and hence find the acceleration of the system.',
       r'小車：$T-0.50=0.80a$ \quad 1M\\砝碼：$0.20\times9.81-T=0.20a$ \quad 1M\\相加：$a=\dfrac{1.962-0.50}{1.00}=%s$ %s \quad 1A' % (sf(a), A2),
       r'Trolley: $T-0.50=0.80a$ \quad 1M\\Mass: $0.20\times9.81-T=0.20a$ \quad 1M\\Adding: $a=\dfrac{1.962-0.50}{1.00}=%s$ %s \quad 1A' % (sf(a), A2), '1M+1M+1A'),
     P(1, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'$T=0.50+0.80\times%s=%s$ N \quad 1A' % (sf(a), sf(Tn)), r'$T=0.50+0.80\times%s=%s$ N \quad 1A' % (sf(a), sf(Tn)), '1A'),
     P(2, 3, r'砝碼下降 $0.40$ m 後着地，繩變鬆弛。求砝碼着地時小車的速率，以及小車其後的減速度。',
       r'The mass hits the floor after falling $0.40$ m and the string becomes slack. Find the speed of the trolley when the mass lands, and the deceleration of the trolley afterwards.',
       r'$v=\sqrt{2\times%s\times0.40}=%s$ %s \quad 1A\\之後只受摩擦力：減速度 $=\dfrac{0.50}{0.80}=%s$ %s \quad 1A' % (sf(a), sf(v), MS, sf(d), A2),
       r'$v=\sqrt{2\times%s\times0.40}=%s$ %s \quad 1A\\Afterwards only friction acts: deceleration $=\dfrac{0.50}{0.80}=%s$ %s \quad 1A' % (sf(a), sf(v), MS, sf(d), A2), '1A+1A')],
    **figs(tablepulley, '0.80 kg', '0.20 kg', fr=True)))

# SQ5 中：阿特伍德機
mP, mQ, t = 1.2, 1.5, 0.80
a = (mQ - mP) * G / (mP + mQ)
Tn = mP * (G + a)
ok(Tn, mQ * (G - a))
Q.append(sq(T, 2,
    r'物體 P（$1.2$ kg）和物體 Q（$1.5$ kg）以一條輕繩連接，輕繩繞過一個固定的光滑滑輪，如圖所示。兩物體由靜止釋放。%s' % GZ,
    r'Objects P ($1.2$ kg) and Q ($1.5$ kg) are connected by a light string passing over a fixed smooth pulley, as shown. They are released from rest.%s' % GE,
    [P(2, 3, r'分別畫出 P 和 Q 的隔離體圖，並在圖旁標示各自加速度的方向。', r'Draw the free-body diagrams of P and of Q, and mark the direction of the acceleration of each beside its diagram.',
       r'P 和 Q 各受張力 $T$（向上）及重量（向下） \quad 1\\P 的加速度向上，Q 的加速度向下 \quad 1',
       r'Each of P and Q has tension $T$ (up) and its weight (down) \quad 1\\P accelerates upwards, Q accelerates downwards \quad 1', '1+1'),
     P(2, 2, r'寫出 P 和 Q 的運動方程。', r'Write the equations of motion of P and of Q.',
       r'P：$T-1.2g=1.2a$ \quad 1M\\Q：$1.5g-T=1.5a$ \quad 1M', r'P: $T-1.2g=1.2a$ \quad 1M\\Q: $1.5g-T=1.5a$ \quad 1M', '1M+1M'),
     P(2, 2, r'求加速度和繩的張力。', r'Find the acceleration and the tension in the string.',
       r'$a=\dfrac{0.3\times9.81}{2.7}=%s$ %s \quad 1A\\$T=1.2(9.81+%s)=%s$ N \quad 1A' % (sf(a), A2, sf(a), sf(Tn)),
       r'$a=\dfrac{0.3\times9.81}{2.7}=%s$ %s \quad 1A\\$T=1.2(9.81+%s)=%s$ N \quad 1A' % (sf(a), A2, sf(a), sf(Tn)), '1A+1A'),
     P(1, 1, r'求兩物體在釋放後 $0.80$ s 的速率。', r'Find the speed of the objects $0.80$ s after release.',
       r'$v=at=%s\times0.80=%s$ %s \quad 1A' % (sf(a), sf(a * t), MS), r'$v=at=%s\times0.80=%s$ %s \quad 1A' % (sf(a), sf(a * t), MS), '1A')],
    **figs(atwood, '1.2 kg', '1.5 kg')))

# SQ6 中：起重機吊起串連貨箱
mP, mQ, Tc = 150, 90, 2640
a = Tc / (mP + mQ) - G
Tr = mQ * (G + a)
ok(Tc - mP * G - Tr, mP * a)
Q.append(sq(T, 2,
    r'起重機的鋼纜吊着貨箱 P（150 kg），貨箱 Q（90 kg）以一條輕繩掛在 P 下面，如圖所示。鋼纜的張力為 2640 N，兩個貨箱一起豎直向上加速。%s' % GZ,
    r'The cable of a crane holds crate P (150 kg), and crate Q (90 kg) hangs below P by a light rope, as shown. The tension in the cable is 2640 N and the two crates accelerate vertically upwards together.%s' % GE,
    [P(2, 3, r'畫出貨箱 P 的隔離體圖。' + FBDZ, r'Draw the free-body diagram of crate P.' + FBDE,
       r'鋼纜的張力 2640 N 向上、P 的重量向下 \quad 1\\繩對 P 的拉力（繩的張力）向下 \quad 1', r'Cable tension 2640 N upwards and weight of P downwards \quad 1\\Pull of the rope on P (rope tension) downwards \quad 1', '1+1'),
     P(2, 2, r'求貨箱的加速度。', r'Find the acceleration of the crates.',
       r'整體：$2640-240\times9.81=240a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), r'Whole system: $2640-240\times9.81=240a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), '1M+1A'),
     P(2, 2, r'求連接 P 和 Q 的繩的張力。', r'Find the tension in the rope joining P and Q.',
       r'對 Q：$T-90\times9.81=90\times%s$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a), sf(Tr)), r'For Q: $T-90\times9.81=90\times%s$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a), sf(Tr)), '1M+1A'),
     P(1, 2, r'解釋為何繩的張力大於 Q 的重量。', r'Explain why the tension in the rope is greater than the weight of Q.',
       r'Q 向上加速，作用於 Q 的合力必須向上，所以 $T>W_Q$。 \quad 1', r'Q accelerates upwards, so the net force on Q must be upwards; hence $T>W_Q$. \quad 1', '1')],
    **figs(crane2, '150 kg', '90 kg')))

# SQ7 中：三架雪橇
ms_ = (20, 15, 10)
fs_ = (12, 9, 6)
F = 150
a = (F - sum(fs_)) / sum(ms_)
T12 = fs_[1] + fs_[2] + (ms_[1] + ms_[2]) * a
T23 = fs_[2] + ms_[2] * a
Q.append(sq(T, 2,
    r'三架雪橇 X（20 kg）、Y（15 kg）和 Z（10 kg）以水平的繩串連，放在水平雪地上。一名學生以 150 N 的水平力拉 X，使三架雪橇一起加速，如圖所示。雪地對 X、Y、Z 的摩擦力分別為 12 N、9 N 和 6 N。',
    r'Three sledges X (20 kg), Y (15 kg) and Z (10 kg) are joined in a line by horizontal ropes on level snow. A student pulls X with a horizontal force of 150 N so that the three sledges accelerate together, as shown. The friction of the snow on X, Y and Z is 12 N, 9 N and 6 N respectively.',
    [P(2, 2, r'求雪橇的加速度。', r'Find the acceleration of the sledges.',
       r'$150-(12+9+6)=45a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), r'$150-(12+9+6)=45a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), '1M+1A'),
     P(2, 3, r'把 Y 和 Z 當作一個物體，畫出它的水平方向隔離體圖，並求 X 與 Y 之間的繩的張力。',
       r'Treating Y and Z as one object, draw its free-body diagram (horizontal forces only), and find the tension in the rope between X and Y.',
       r'張力 $T_1$ 向前，摩擦力 $9+6=15$ N 向後 \quad 1\\$T_1-15=25\times%s$，$T_1=%s$ N \quad 1A' % (sf(a), sf(T12)),
       r'Tension $T_1$ forwards, friction $9+6=15$ N backwards \quad 1\\$T_1-15=25\times%s$, $T_1=%s$ N \quad 1A' % (sf(a), sf(T12)), '1+1A'),
     P(1, 2, r'求 Y 與 Z 之間的繩的張力。', r'Find the tension in the rope between Y and Z.',
       r'$T_2=6+10\times%s=%s$ N \quad 1A' % (sf(a), sf(T23)), r'$T_2=6+10\times%s=%s$ N \quad 1A' % (sf(a), sf(T23)), '1A'),
     P(1, 2, r'若學生的拉力逐漸增大，X 與 Y 之間的繩和 Y 與 Z 之間的繩，哪一條會先斷？（兩條繩相同）解釋你的答案。', r'If the pull of the student is gradually increased, which rope will break first, the one between X and Y or the one between Y and Z? (The two ropes are identical.) Explain your answer.',
       r'X 與 Y 之間的繩：它要令 Y 和 Z 一起加速並克服兩者的摩擦力，張力（%s N）比 Y 與 Z 之間的繩（%s N，只拉 Z）大。 \quad 1' % (sf(T12), sf(T23)),
       r'The rope between X and Y: it must accelerate both Y and Z and overcome the friction on both, so its tension (%s N) is greater than that of the rope between Y and Z (%s N, pulling Z only). \quad 1' % (sf(T12), sf(T23)), '1')],
    **figs(row, ['Z', 'Y', 'X'], [1.1, 1.3, 1.5], string=True, force='150 N', fside='right', rough=True, hs=[0.6, 0.6, 0.6])))

# SQ8 中：無人機 v–t 線圖
m = 1.2
L1, L2, L3 = m * (G + 1.5), m * G, m * (G - 1.5)
hgt = 0.5 * 2 * 3 + 4 * 3 + 0.5 * 2 * 3
Q.append(sq(T, 2,
    r'一部 $1.2$ kg 的無人機由地面靜止開始豎直上升，最後停在空中。下圖是它的速度–時間線圖（向上為正）。空氣阻力可略去不計。%s' % GZ,
    r'A drone of mass $1.2$ kg rises vertically from rest on the ground and finally stops in the air. Its velocity–time graph is shown below (upwards positive). Air resistance is negligible.%s' % GE,
    [P(2, 2, r'求 $t=0$ 至 $2$ s 期間螺旋槳對無人機的升力。', r'Find the lift of the propellers on the drone from $t=0$ to $2$ s.',
       r'$a=\dfrac{3.0}{2}=1.5$ %s \quad 1M\\$L=1.2(9.81+1.5)=%s$ N \quad 1A' % (A2, sf(L1)), r'$a=\dfrac{3.0}{2}=1.5$ %s \quad 1M\\$L=1.2(9.81+1.5)=%s$ N \quad 1A' % (A2, sf(L1)), '1M+1A'),
     P(1, 1, r'求 $t=2$ s 至 $6$ s 期間的升力。', r'Find the lift from $t=2$ s to $6$ s.',
       r'勻速，$L=mg=%s$ N \quad 1A' % sf(L2), r'Constant velocity: $L=mg=%s$ N \quad 1A' % sf(L2), '1A'),
     P(2, 2, r'求 $t=6$ s 至 $8$ s 期間的升力。', r'Find the lift from $t=6$ s to $8$ s.',
       r'$a=-1.5$ %s（向下） \quad 1M\\$L=1.2(9.81-1.5)=%s$ N \quad 1A' % (A2, sf(L3)), r'$a=-1.5$ %s (downwards) \quad 1M\\$L=1.2(9.81-1.5)=%s$ N \quad 1A' % (A2, sf(L3)), '1M+1A'),
     P(2, 2, r'求無人機最後離地面的高度。', r'Find the final height of the drone above the ground.',
       r'高度 = 線下面積 \quad 1M\\$=\dfrac{1}{2}(2)(3.0)+4(3.0)+\dfrac{1}{2}(2)(3.0)=%s$ m \quad 1A' % sf(hgt, 2),
       r'Height = area under the graph \quad 1M\\$=\dfrac{1}{2}(2)(3.0)+4(3.0)+\dfrac{1}{2}(2)(3.0)=%s$ m \quad 1A' % sf(hgt, 2), '1M+1A')],
    fig=graph(9, 1, 0, 4, 0.5, TS, VT, lines=[[(0, 0), (2, 3), (6, 3), (8, 0)]], kx=1, ky=2, c=0.5)))

# SQ9 難：汽車拖拖車及剎車
mc_, mt, F, fc, ft = 1000, 500, 2700, 300, 150
a = (F - fc - ft) / (mc_ + mt)
Tb = ft + mt * a
Fb = 4500
d = (Fb + ft) / (mc_ + mt)
push = mt * d - ft
Q.append(sq(T, 3,
    r'一部 1000 kg 的汽車以拖桿拖着一架 500 kg 的拖車，在水平直路上行駛，如圖所示。路面對汽車的向前推動力為 2700 N，汽車和拖車所受的阻力分別為 300 N 和 150 N。',
    r'A car of mass 1000 kg tows a trailer of mass 500 kg with a tow bar along a straight level road, as shown. The forward driving force of the road on the car is 2700 N. The resistive forces on the car and on the trailer are 300 N and 150 N respectively.',
    [P(1, 2, r'畫出拖車水平方向的隔離體圖。', r'Draw the free-body diagram of the trailer, showing horizontal forces only.',
       r'拖桿的拉力 $T$ 向前、阻力 150 N 向後 \quad 1', r'Pull of the tow bar $T$ forwards and resistance 150 N backwards \quad 1', '1'),
     P(2, 2, r'求汽車和拖車的加速度。', r'Find the acceleration of the car and trailer.',
       r'$2700-300-150=1500a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), r'$2700-300-150=1500a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(2, 2, r'求拖桿對拖車的拉力。', r'Find the pull of the tow bar on the trailer.',
       r'$T-150=500\times%s$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a, 2), sf(Tb)), r'$T-150=500\times%s$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a, 2), sf(Tb)), '1M+1A'),
     P(3, 4, r'其後司機剎車，汽車所受的向後總力（剎車力連阻力）變為 4500 N；拖車沒有剎車，所受阻力仍為 150 N。求此時的減速度，以及拖桿對拖車的力的大小，並指出此力是向前拉還是向後推。',
       r'Later the driver brakes; the total backward force on the car (braking force plus resistance) becomes 4500 N. The trailer has no brakes and its resistance is still 150 N. Find the deceleration, and the magnitude of the force of the tow bar on the trailer, stating whether it pulls forwards or pushes backwards.',
       r'整體：減速度 $=\dfrac{4500+150}{1500}=%s$ %s \quad 1M+1A\\拖車要 $500\times%s=%s$ N 的向後合力，阻力只有 150 N，所以拖桿向後推拖車，大小 $=%s$ N \quad 1A' % (sf(d, 2), A2, sf(d, 2), sf(mt * d), sf(push)),
       r'Whole system: deceleration $=\dfrac{4500+150}{1500}=%s$ %s \quad 1M+1A\\The trailer needs a backward net force of $500\times%s=%s$ N but its resistance is only 150 N, so the tow bar pushes it backwards with $%s$ N \quad 1A' % (sf(d, 2), A2, sf(d, 2), sf(mt * d), sf(push)), '1M+1A+1A')],
    **figs(car_trailer, '1000 kg', '500 kg')))

# SQ10 難：桌面兩邊各掛一個砝碼
mA, mB, mC = 1.0, 2.0, 1.5
a = (mC - mA) * G / (mA + mB + mC)
TA = mA * (G + a)
TC = mC * (G - a)
ok(TC - TA, mB * a)
Q.append(sq(T, 3,
    r'木塊 B（$2.0$ kg）放在光滑水平桌面上，兩邊各以輕繩繞過光滑滑輪，分別連接懸掛的物體 A（$1.0$ kg）和 C（$1.5$ kg），如圖所示。系統由靜止釋放。%s' % GZ,
    r'Block B ($2.0$ kg) rests on a smooth horizontal table. Light strings pass over smooth pulleys at the two edges and connect B to hanging objects A ($1.0$ kg) and C ($1.5$ kg), as shown. The system is released from rest.%s' % GE,
    [P(1, 1, r'B 會向哪一方向移動？', r'In which direction will B move?',
       r'向 C 的一方（向右），因為 C 比 A 重。 \quad 1', r'Towards C (to the right), because C is heavier than A. \quad 1', '1'),
     P(3, 4, r'分別考慮 A、B、C 的隔離體圖，寫出三條運動方程（設 A 那條繩的張力為 $T_1$，C 那條繩的張力為 $T_2$）。',
       r'By considering the free-body diagrams of A, B and C, write three equations of motion (let the tensions in the strings attached to A and C be $T_1$ and $T_2$ respectively).',
       r'A：$T_1-1.0g=1.0a$ \quad 1M\\B：$T_2-T_1=2.0a$ \quad 1M\\C：$1.5g-T_2=1.5a$ \quad 1M',
       r'A: $T_1-1.0g=1.0a$ \quad 1M\\B: $T_2-T_1=2.0a$ \quad 1M\\C: $1.5g-T_2=1.5a$ \quad 1M', '1M+1M+1M'),
     P(3, 3, r'求加速度及兩條繩的張力。', r'Find the acceleration and the tensions in the two strings.',
       r'三式相加：$a=\dfrac{0.5\times9.81}{4.5}=%s$ %s \quad 1A\\$T_1=1.0(9.81+%s)=%s$ N \quad 1A\\$T_2=1.5(9.81-%s)=%s$ N \quad 1A' % (sf(a), A2, sf(a), sf(TA), sf(a), sf(TC)),
       r'Adding the three: $a=\dfrac{0.5\times9.81}{4.5}=%s$ %s \quad 1A\\$T_1=1.0(9.81+%s)=%s$ N \quad 1A\\$T_2=1.5(9.81-%s)=%s$ N \quad 1A' % (sf(a), A2, sf(a), sf(TA), sf(a), sf(TC)), '1A+1A+1A')],
    **figs(dblpulley, '1.0 kg', '2.0 kg', '1.5 kg')))

# =====================================================================
#                       牛頓第二定律  S（7）
# =====================================================================
Q.append(s(T, 1, 2, 2, r'一個 150 g 的球受到 $0.90$ N 的合力。求球的加速度。', r'A ball of mass 150 g is acted on by a net force of $0.90$ N. Find its acceleration.',
   r'$m=0.150$ kg \quad 1M\\$a=\dfrac{0.90}{0.150}=6.0$ %s \quad 1A' % A2, r'$m=0.150$ kg \quad 1M\\$a=\dfrac{0.90}{0.150}=6.0$ %s \quad 1A' % A2))
m, F = 300, 3200
a = (F - m * G) / m
Q.append(s(T, 1, 2, 3, r'一部叉車以 3200 N 的豎直向上力舉起一個 300 kg 的貨板。求貨板的加速度。%s' % GZ,
   r'A forklift lifts a 300 kg pallet with a vertical upward force of 3200 N. Find the acceleration of the pallet.%s' % GE,
   r'$3200-300\times9.81=300a$ \quad 1M\\$a=%s$ %s（向上） \quad 1A' % (sf(a), A2), r'$3200-300\times9.81=300a$ \quad 1M\\$a=%s$ %s (upwards) \quad 1A' % (sf(a), A2)))
Q.append(s(T, 2, 2, 3, r'一部拖拉機以 1500 N 的水平力拉動一架 900 kg 的拖卡，拖卡在水平路面上以 $1.2$ %s 加速。求拖卡所受的阻力。' % A2,
   r'A tractor pulls a 900 kg wagon with a horizontal force of 1500 N. The wagon accelerates at $1.2$ %s on a level road. Find the resistive force on the wagon.' % A2,
   r'$1500-f=900\times1.2$ \quad 1M\\$f=420$ N \quad 1A', r'$1500-f=900\times1.2$ \quad 1M\\$f=420$ N \quad 1A'))
m, u, v, t = 2.0, 3.0, 1.0, 0.50
a = (v - u) / t
Tn = m * (G + a)
Q.append(s(T, 2, 3, 3, r'一條豎直的繩把一個 $2.0$ kg 的木塊向上拉。木塊向上移動，速率在 $0.50$ s 內由 $3.0$ %s 均勻減至 $1.0$ %s。求繩的張力。%s' % (MS, MS, GZ),
   r'A vertical rope pulls a $2.0$ kg block upwards. The block moves upwards and its speed decreases uniformly from $3.0$ %s to $1.0$ %s in $0.50$ s. Find the tension in the rope.%s' % (MS, MS, GE),
   r'$a=\dfrac{1.0-3.0}{0.50}=%s$ %s（向下） \quad 1M\\$T-2.0\times9.81=2.0\times(%s)$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a, 2), A2, sf(a, 2), sf(Tn)),
   r'$a=\dfrac{1.0-3.0}{0.50}=%s$ %s (downwards) \quad 1M\\$T-2.0\times9.81=2.0\times(%s)$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a, 2), A2, sf(a, 2), sf(Tn))))
m, Tmax = 40, 500
amax = Tmax / m - G
Q.append(s(T, 2, 2, 3, r'一條繩最多只能承受 500 N 的張力。用這條繩豎直吊起一袋 40 kg 的水泥，求水泥袋向上加速度的最大值。%s' % GZ,
   r'A rope can withstand a maximum tension of 500 N. It is used to lift a 40 kg bag of cement vertically. Find the maximum upward acceleration of the bag.%s' % GE,
   r'$500-40\times9.81=40a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(amax), A2), r'$500-40\times9.81=40a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(amax), A2)))
M, a = 1.5, 2.5
mh = M * a / (G - a)
Q.append(s(T, 3, 3, 4, r'一個 $1.5$ kg 的木塊放在光滑水平桌面上，以輕繩繞過桌邊的光滑滑輪連接一個懸掛的砝碼。系統由靜止釋放後，量得加速度為 $2.5$ %s。求砝碼的質量。%s' % (A2, GZ),
   r'A $1.5$ kg block on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging mass. After release from rest, the acceleration is found to be $2.5$ %s. Find the hanging mass.%s' % (A2, GE),
   r'整體：$mg=(1.5+m)\times2.5$ \quad 1M\\$m(9.81-2.5)=1.5\times2.5$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(mh),
   r'Whole system: $mg=(1.5+m)\times2.5$ \quad 1M\\$m(9.81-2.5)=1.5\times2.5$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(mh)))
m, v, sd, f = 1200, 20, 100, 600
a = v ** 2 / (2 * sd)
F = m * a + f
Q.append(s(T, 3, 3, 4, r'一部 1200 kg 的汽車由靜止開始在水平直路上勻加速，行駛 100 m 後速率達 20 %s。汽車所受的阻力恆為 600 N。求路面對汽車的向前推動力。' % MS,
   r'A 1200 kg car starts from rest and accelerates uniformly on a straight level road, reaching 20 %s after travelling 100 m. The resistive force on the car is constant at 600 N. Find the forward driving force of the road on the car.' % MS,
   r'$v^2=2as$：$a=\dfrac{20^2}{2\times100}=%s$ %s \quad 1M\\$F-600=1200\times%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(a, 2), A2, sf(a, 2), sf(F)),
   r'$v^2=2as$: $a=\dfrac{20^2}{2\times100}=%s$ %s \quad 1M\\$F-600=1200\times%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(a, 2), A2, sf(a, 2), sf(F))))

# =====================================================================
#                       牛頓第三定律  MC（17）
# =====================================================================
T = 'n3'

Q.append(mc(T, 1,
    r'一名學生在水平地面上向前步行。使他向前加速的力是',
    r'A student walks forwards on level ground. The force that makes him accelerate forwards is',
    ('地面對他的腳的向前摩擦力', 'the forward friction of the ground on his feet'),
    [('他的腳對地面的向後推力', 'the backward push of his feet on the ground'),
     ('他自己的肌肉產生的向前力', 'a forward force produced by his own muscles'),
     ('他的慣性', 'his inertia')],
    r'腳向後推地面，根據牛頓第三定律，地面以大小相等的力（摩擦力）向前推腳；這是作用於學生的外力，令他向前加速。腳推地面的力作用於地面，不能令學生加速；肌肉的力是內力；慣性不是力。',
    r'His feet push backwards on the ground; by Newton’s third law the ground pushes his feet forwards with an equal force (friction). This external force on the student accelerates him. The push of his feet acts on the ground, not on him; muscle forces are internal; inertia is not a force.'))

Q.append(mc(T, 1,
    r'一艘太空船正遠離地球。在某一刻，地球對太空船的引力為 300 N。太空船對地球的引力是',
    r'A spacecraft is moving away from the Earth. At a certain instant, the gravitational pull of the Earth on the spacecraft is 300 N. The gravitational pull of the spacecraft on the Earth is',
    ('300 N，指向太空船', '300 N, towards the spacecraft'),
    [('300 N，背離太空船', '300 N, away from the spacecraft'), ('零，因為太空船的質量太小', 'zero, because the mass of the spacecraft is too small'),
     ('遠小於 300 N，因為太空船的質量遠小於地球', 'much less than 300 N, because the spacecraft is much less massive than the Earth')],
    r'兩個引力是一對作用力與反作用力：大小相等（300 N）、方向相反（太空船吸地球，指向太空船）。質量不同只影響兩者的加速度，不影響力的大小。',
    r'The two gravitational pulls form an action–reaction pair: equal in size (300 N) and opposite in direction (the spacecraft pulls the Earth towards the spacecraft). The different masses only affect the accelerations, not the sizes of the forces.'))

Q.append(mc(T, 1,
    r'一名攀山者以一條豎直的繩吊着，保持靜止。根據牛頓第三定律，繩向上拉攀山者的力的反作用力是',
    r'A climber hangs at rest from a vertical rope. According to Newton’s third law, the reaction to the upward pull of the rope on the climber is',
    ('攀山者向下拉繩的力', 'the downward pull of the climber on the rope'),
    [('攀山者的重量', 'the weight of the climber'), ('攀山者向上拉地球的引力', 'the upward gravitational pull of the climber on the Earth'),
     ('固定繩的岩石向上拉繩的力', 'the upward pull of the rock anchor on the rope')],
    r'反作用力與作用力作用於「互換的兩個物體」：繩拉攀山者 $\Leftrightarrow$ 攀山者拉繩（向下）。攀山者的重量雖與繩的拉力大小相等，但兩者都作用於攀山者，是平衡力；攀山者拉地球是重量的反作用力。',
    r'An action and its reaction act on the two bodies the other way round: rope pulls climber $\Leftrightarrow$ climber pulls rope (downwards). The weight of the climber equals the pull of the rope, but both act on the climber, so they are balanced forces; the pull of the climber on the Earth is the reaction to his weight.'))

Q.append(mc(T, 1,
    r'一枚火箭在遠離任何星體的太空中點燃引擎，向後噴出熱氣而向前加速。以下哪一項最能解釋火箭為何加速？',
    r'A rocket far away from any planet or star fires its engine, ejecting hot gases backwards, and accelerates forwards. Which of the following best explains why the rocket accelerates?',
    ('火箭把氣體向後推，氣體同時以大小相等的力把火箭向前推。', 'The rocket pushes the gases backwards and the gases push the rocket forwards with a force of equal size.'),
    [('噴出的氣體向後推周圍的空氣，空氣把火箭向前推。', 'The gases push backwards on the surrounding air and the air pushes the rocket forwards.'),
     ('火箭的慣性令它向前移動。', 'The inertia of the rocket makes it move forwards.'),
     ('火箭對氣體的力大於氣體對火箭的力。', 'The force of the rocket on the gases is greater than that of the gases on the rocket.')],
    r'太空中沒有空氣，火箭靠推動噴出的氣體：火箭推氣體向後，氣體推火箭向前（第三定律，大小相等）。慣性不是力；第三定律的一對力永遠大小相等。',
    r'There is no air in space; the rocket pushes the ejected gases backwards and the gases push it forwards (third law, equal in size). Inertia is not a force; the two forces of a third-law pair are always equal in size.'))

Q.append(mc(T, 1,
    r'一名學生靜止地站在一塊放在地面上的滑板上。以下哪一對力是一對作用力與反作用力？',
    r'A student stands at rest on a skateboard on the ground. Which of the following pairs of forces is an action–reaction pair?',
    ('學生向下壓滑板的力；滑板向上推學生的力', 'the downward push of the student on the board; the upward push of the board on the student'),
    [('學生的重量；滑板向上推學生的力', 'the weight of the student; the upward push of the board on the student'),
     ('滑板的重量；地面向上推滑板的力', 'the weight of the board; the upward push of the ground on the board'),
     ('學生的重量；滑板向下壓地面的力', 'the weight of the student; the downward push of the board on the ground')],
    r'作用力與反作用力作用於兩個不同物體，性質相同：「學生壓滑板」與「滑板推學生」都是接觸力，作用於互換的兩個物體。學生的重量和滑板推學生的力都作用於學生，是平衡力；第三個選項不平衡也不是一對（地面推滑板的力等於學生和滑板的總重量）。',
    r'An action–reaction pair acts on two different bodies and is of the same type: “student pushes board” and “board pushes student” are both contact forces on the two bodies the other way round. The weight of the student and the push of the board on him both act on the student, so they are balanced forces; the third option is neither balanced nor a pair (the ground supports the total weight of student and board).'))

Q.append(mc(T, 2,
    r'一艘風扇船的船尾裝有大型風扇，風扇把空氣向後吹，船便向前加速。以下哪些陳述是正確的？\\(1) 空氣把風扇（連船）向前推。\\(2) 風扇推空氣的力與空氣推風扇的力大小相等。\\(3) 風扇推空氣的力與空氣推風扇的力互相抵消，所以作用於船的合力為零。',
    r'An airboat has a large fan at its back. The fan blows air backwards and the boat accelerates forwards. Which of the following statements are correct?\\(1) The air pushes the fan (and the boat) forwards.\\(2) The force of the fan on the air and the force of the air on the fan are equal in size.\\(3) The force of the fan on the air and the force of the air on the fan cancel each other, so the net force on the boat is zero.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1)(2) 正確：風扇推空氣向後，空氣以大小相等的力推風扇向前。(3) 錯誤：這兩個力作用於不同物體（一個作用於空氣，一個作用於船），不能互相抵消；船受空氣向前的推力，所以會加速。',
    r'(1) and (2) are correct: the fan pushes the air backwards and the air pushes the fan forwards with an equal force. (3) is wrong: the two forces act on different bodies (one on the air, one on the boat), so they cannot cancel; the boat receives a forward push from the air and accelerates.'))

mw, aw, ma_ = 3.0, 12, 90
F = mw * aw
Q.append(mc(T, 2,
    r'一名太空人（連太空衣 90 kg）在太空站外靜止地漂浮，把一個 $3.0$ kg 的扳手向前推出。推出期間，扳手的加速度為 12 %s。在這期間太空人的加速度是多少？' % A2,
    r'An astronaut (90 kg including the spacesuit) floats at rest outside a space station and pushes a $3.0$ kg spanner forwards. During the push, the acceleration of the spanner is 12 %s. What is the acceleration of the astronaut during this time?' % A2,
    acc(F / ma_, 2), [acc(aw, 2), acc(F, 2), acc(mw / ma_, 2)],
    r'太空人推扳手的力 $=3.0\times12=36$ N；扳手以 36 N 反推太空人（第三定律）。太空人的加速度 $=\dfrac{36}{90}=%s$ %s（向後）。%s 是以為兩者加速度相同；%s 把力當作加速度；%s 是質量比，不是加速度。' % (sf(F / ma_, 2), A2, acc(aw, 2), acc(F, 2), acc(mw / ma_, 2)),
    r'Push of the astronaut on the spanner $=3.0\times12=36$ N; the spanner pushes back on the astronaut with 36 N (third law). His acceleration $=\dfrac{36}{90}=%s$ %s (backwards). %s assumes equal accelerations; %s treats the force as an acceleration; %s is a mass ratio, not an acceleration.' % (sf(F / ma_, 2), A2, acc(aw, 2), acc(F, 2), acc(mw / ma_, 2))))

Q.append(mc(T, 2,
    r'小車 X 上裝了一塊磁鐵，小車 Y 上裝了一塊鐵，兩車放在光滑水平路軌上，互相吸引而由靜止開始互相靠近。X 的總質量大於 Y。以下哪些陳述是正確的？\\(1) 磁鐵吸鐵的力與鐵吸磁鐵的力大小相等。\\(2) X 的加速度小於 Y 的加速度。\\(3) 若把 X 固定在路軌上，作用於 Y 的磁力會變大。',
    r'A magnet is fixed on trolley X and a piece of iron on trolley Y. The trolleys are on a smooth horizontal track and start from rest, moving towards each other because of the attraction. X has a greater total mass than Y. Which of the following statements are correct?\\(1) The force of the magnet on the iron and the force of the iron on the magnet are equal in size.\\(2) The acceleration of X is smaller than that of Y.\\(3) If X is fixed to the track, the magnetic force on Y becomes greater.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 第三定律 ✓。(2) 兩車受大小相等的力，$a=\dfrac{F}{m}$，質量較大的 X 加速度較小 ✓。(3) 磁力的大小取決於磁鐵和鐵（及距離），與 X 是否被固定無關 ✗。',
    r'(1) Third law ✓. (2) Both trolleys receive forces of equal size; $a=\dfrac{F}{m}$, so X with the larger mass has the smaller acceleration ✓. (3) The size of the magnetic force depends on the magnet, the iron (and the distance), not on whether X is fixed ✗.'))

mA, mB, F = 2.0, 6.0, 16
a = F / (mA + mB)
FAB = mA * a


def pushL(L):
    """兩方塊，力由右方向左推 B。"""
    b = PIC + box(1.0, 0, 2.2, 0.9, 'A') + box(2.2, 0, 4.4, 0.9, 'B')
    b += r'\draw[->,very thick] (5.9,0.45) -- (4.45,0.45) node[midway,above] {16 N};'
    b += r'\node[above] at (1.6,0.9) {2.0 kg}; \node[above] at (3.3,0.9) {6.0 kg};'
    b += ground(0.3, 6.1) + surf(L, 3.2, -0.25)
    return b + END


Q.append(mc(T, 2,
    r'方塊 A（$2.0$ kg）和方塊 B（$6.0$ kg）並排放在光滑水平面上。一個 16 N 的水平力由右方推 B，使兩方塊一起向左加速，如圖所示。A 對 B 的力是多少？',
    r'Blocks A ($2.0$ kg) and B ($6.0$ kg) are placed side by side on a smooth horizontal surface. A horizontal force of 16 N pushes B from the right so that the two blocks accelerate together to the left, as shown. What is the force exerted by A on B?',
    ('%s，向右' % N(FAB, 2), '%s to the right' % N(FAB, 2)),
    [('%s，向左' % N(FAB, 2), '%s to the left' % N(FAB, 2)), ('%s，向右' % N(mB * a, 2), '%s to the right' % N(mB * a, 2)),
     ('%s，向左' % N(F, 2), '%s to the left' % N(F, 2))],
    r'$a=\dfrac{16}{8.0}=2.0$ %s。B 推 A 的力令 A 加速：$2.0\times2.0=4.0$ N（向左）。根據第三定律，A 推 B 的力大小相等、方向相反：$4.0$ N 向右。%s 是 B 對 A 的力；%s 是 B 自身所需的合力；%s 是外加的推力。' % (A2, N(FAB, 2) + tr('zh', '（向左）', ''), N(mB * a, 2), N(F, 2)),
    r'$a=\dfrac{16}{8.0}=2.0$ %s. The push of B on A accelerates A: $2.0\times2.0=4.0$ N (to the left). By the third law, the push of A on B is equal and opposite: $4.0$ N to the right. %s to the left is the force of B on A; %s is the net force needed by B itself; %s is the applied push.' % (A2, N(FAB, 2), N(mB * a, 2), N(F, 2)),
    **figs(pushL)))

m, ME = 70, 6.0e24
aE = m * G / ME
Q.append(mc(T, 2,
    r'一名 70 kg 的學生從牆上跳下。在他下墜期間，他對地球的引力使地球產生加速度。地球的質量為 $6.0\times10^{24}$ kg。地球的加速度約為多少？%s' % GZ,
    r'A student of mass 70 kg jumps down from a wall. While he falls, his gravitational pull on the Earth gives the Earth an acceleration. The mass of the Earth is $6.0\times10^{24}$ kg. What is the approximate acceleration of the Earth?%s' % GE,
    r'$%s$ %s' % (sci(aE), A2), [r'9.81 %s' % A2, '0', r'$%s$ %s' % (sci(m / ME), A2)],
    r'學生拉地球的力 = 地球拉學生的力 $=70\times9.81=%s$ N。$a_E=\dfrac{%s}{6.0\times10^{24}}=%s$ %s，微不足道但不是零。$9.81$ %s 是學生的加速度；$%s$ 漏乘 $g$，即把質量當作力。' % (sf(m * G), sf(m * G), sci(aE), A2, A2, sci(m / ME)),
    r'Pull of the student on the Earth = pull of the Earth on the student $=70\times9.81=%s$ N. $a_E=\dfrac{%s}{6.0\times10^{24}}=%s$ %s: negligible but not zero. $9.81$ %s is the acceleration of the student; $%s$ forgets the factor $g$, i.e. uses the mass as the force.' % (sf(m * G), sf(m * G), sci(aE), A2, A2, sci(m / ME))))

mb, Fb, mr = 0.010, 2000, 4.0
ar = Fb / mr
Q.append(mc(T, 2,
    r'一枝 $4.0$ kg 的步槍以繩吊着，可以自由移動。發射時，槍對一顆 $0.010$ kg 的子彈施加 2000 N 的向前力。在這一刻，步槍的加速度是多少？（只考慮水平方向）',
    r'A rifle of mass $4.0$ kg is hung by strings so that it can move freely. When it fires, it exerts a forward force of 2000 N on a bullet of mass $0.010$ kg. What is the acceleration of the rifle at that instant? (Consider horizontal motion only.)',
    ('%s，向後' % acc(ar, 2), '%s backwards' % acc(ar, 2)),
    [('%s，向前' % acc(ar, 2), '%s forwards' % acc(ar, 2)),
     ('$%s$ %s，向後' % (sci(Fb / mb, 2), A2), '$%s$ %s backwards' % (sci(Fb / mb, 2), A2)),
     ('零，因為兩個力互相抵消', 'zero, because the two forces cancel')],
    r'子彈以 2000 N 向後推槍（第三定律），$a=\dfrac{2000}{4.0}=500$ %s，向後（後座力）。$2.0\times10^{5}$ %s 是子彈的加速度；兩個力作用於不同物體，不能抵消。' % (A2, A2),
    r'The bullet pushes the rifle backwards with 2000 N (third law), so $a=\dfrac{2000}{4.0}=500$ %s backwards (recoil). $2.0\times10^{5}$ %s is the acceleration of the bullet; the two forces act on different bodies and cannot cancel.' % (A2, A2)))

Q.append(mc(T, 2,
    r'一部汽車停泊在水平路面上。以下哪些是牛頓第三定律的一對作用力與反作用力？\\(1) 汽車的重量；路面對汽車的正向反作用力\\(2) 地球對汽車的引力；汽車對地球的引力\\(3) 路面向上推汽車的力；汽車向下壓路面的力',
    r'A car is parked on a level road. Which of the following are action–reaction pairs of Newton’s third law?\\(1) the weight of the car; the normal reaction of the road on the car\\(2) the pull of the Earth on the car; the pull of the car on the Earth\\(3) the upward push of the road on the car; the downward push of the car on the road',
    st('23'), [st('2'), st('12'), st('123')],
    r'(2)(3) 各作用於兩個互換的物體，性質相同 ✓。(1) 兩個力都作用於汽車，而且性質不同（一個是引力，一個是接觸力），它們大小相等只因為汽車處於平衡，是平衡力，不是第三定律的一對 ✗。',
    r'(2) and (3) each act on two bodies the other way round and are of the same type ✓. In (1) both forces act on the car and are of different types (gravitational and contact); they are equal only because the car is in equilibrium, so they are balanced forces, not a third-law pair ✗.'))

Q.append(mc(T, 2,
    r'一名工人用水平力推動一個大木箱。有同學說：「根據牛頓第三定律，木箱以大小相等的力反推工人，兩個力互相抵消，所以木箱不可能被推動。」以下哪一項正確指出這說法的錯誤？',
    r'A worker pushes a large crate with a horizontal force. A classmate says, “By Newton’s third law the crate pushes back on the worker with an equal force. The two forces cancel, so the crate can never be moved.” Which of the following correctly points out the mistake?',
    ('兩個力作用於不同物體；木箱是否移動只取決於作用於木箱的力。', 'The two forces act on different bodies; whether the crate moves depends only on the forces acting on the crate.'),
    [('工人推木箱的力其實比木箱推工人的力稍大。', 'The push of the worker on the crate is actually slightly greater than the push of the crate on the worker.'),
     ('反作用力要過一會才出現，所以木箱先開始移動。', 'The reaction appears only after a short delay, so the crate starts moving first.'),
     ('木箱移動時，反作用力會變小。', 'The reaction becomes smaller once the crate moves.')],
    r'第三定律的一對力作用於不同物體，不能互相抵消。木箱受工人的推力和地面的摩擦力；推力大於摩擦力時，木箱的合力不為零，便會加速。這一對力在任何時刻都大小相等、同時出現。',
    r'The two forces of a third-law pair act on different bodies and cannot cancel. The crate is acted on by the worker’s push and by the friction of the floor; when the push exceeds the friction, the net force on the crate is not zero and it accelerates. The pair of forces are always equal in size and appear at the same time.'))

m, Fw = 0.40, 15
a = (Fw - m * G) / m
Q.append(mc(T, 2,
    r'一枚水火箭在發射的一刻，質量為 $0.40$ kg，它以 15 N 的力把水向下噴出。不計空氣阻力。火箭在這一刻的加速度是多少？%s' % GZ,
    r'At the moment of launch, a water rocket has a mass of $0.40$ kg and pushes water downwards out of its nozzle with a force of 15 N. Air resistance is negligible. What is the acceleration of the rocket at this moment?%s' % GE,
    acc(a), [acc(Fw / m), acc((Fw + m * G) / m), '0'],
    r'水以 15 N 向上推火箭（第三定律）。$a=\dfrac{15-0.40\times9.81}{0.40}=%s$ %s。%s 漏了重量；%s 把重量當作向上的力；「0」以為推水和水推火箭的力互相抵消。' % (sf(a), A2, acc(Fw / m), acc((Fw + m * G) / m)),
    r'The water pushes the rocket upwards with 15 N (third law). $a=\dfrac{15-0.40\times9.81}{0.40}=%s$ %s. %s leaves out the weight; %s treats the weight as an upward force; “0” wrongly assumes the push on the water and the push on the rocket cancel.' % (sf(a), A2, acc(Fw / m), acc((Fw + m * G) / m))))

# T15 難：繩向上拉磅上的盒子
Q.append(mc(T, 3,
    r'一個重 30 N 的盒子放在地上的磅上。一名學生用一條豎直的繩以 10 N 的力向上拉盒子，盒子仍然靜止在磅上。以下哪些陳述是正確的？\\(1) 磅的讀數為 20 N。\\(2) 盒子對磅的力和磅對盒子的力都是 20 N。\\(3) 盒子的重量和磅對盒子的力是一對作用力與反作用力。',
    r'A box of weight 30 N rests on a scale on the floor. A student pulls the box upwards with a vertical string with a force of 10 N, and the box stays at rest on the scale. Which of the following statements are correct?\\(1) The reading of the scale is 20 N.\\(2) The force of the box on the scale and the force of the scale on the box are both 20 N.\\(3) The weight of the box and the force of the scale on the box are an action–reaction pair.',
    st('12'), [st('1'), st('2'), st('123')],
    r'盒子平衡：$R+10=30$，$R=20$ N。盒子以 20 N 壓磅（第三定律），讀數 20 N：(1)(2) ✓。(3) 重量是 30 N，磅對盒子的力是 20 N，大小也不相等；兩者都作用於盒子，不是第三定律的一對 ✗。',
    r'The box is in equilibrium: $R+10=30$, so $R=20$ N. The box pushes the scale with 20 N (third law), so the reading is 20 N: (1) and (2) ✓. (3) The weight is 30 N while the push of the scale on the box is 20 N, so they are not even equal; both act on the box, so they are not a third-law pair ✗.'))

# T16 難：汽車推壞車
mP, mB, Fc = 1000, 800, 2400
a = Fc / mB
Fd = Fc + mP * a
Q.append(mc(T, 3,
    r'一部 1000 kg 的汽車在水平路面上從後推動一部 800 kg 的壞車，兩車一起向前加速。壞車受到汽車 2400 N 的推力。阻力可略去不計。路面對推車的汽車的向前推動力是多少？',
    r'A 1000 kg car pushes a broken-down car of mass 800 kg from behind along a level road, and the two accelerate forwards together. The push of the car on the broken-down car is 2400 N. Resistive forces are negligible. What is the forward driving force of the road on the pushing car?',
    N(Fd), [N(Fc), N(mP * a), N(Fd + Fc)],
    r'壞車：$a=\dfrac{2400}{800}=3.0$ %s。根據第三定律，壞車以 2400 N 向後推汽車。汽車：$F-2400=1000\times3.0$，$F=5400$ N。%s 以為推動力只需等於推力；%s 漏了壞車的反推力；%s 把反推力加錯方向。' % (A2, N(Fc), N(mP * a), N(Fd + Fc)),
    r'Broken-down car: $a=\dfrac{2400}{800}=3.0$ %s. By the third law, it pushes the car backwards with 2400 N. For the car: $F-2400=1000\times3.0$, so $F=5400$ N. %s assumes the driving force only equals the push; %s leaves out the backward push on the car; %s counts that push in the wrong direction.' % (A2, N(Fc), N(mP * a), N(Fd + Fc))))

Q.append(mc(T, 3,
    r'一匹馬拉着一架車在水平路上由靜止開始向前加速。車拉馬的力與馬拉車的力大小相等。以下哪一項最能解釋為何馬和車仍能一起向前加速？',
    r'A horse pulls a cart from rest along a level road and they accelerate forwards. The pull of the cart on the horse is equal in size to the pull of the horse on the cart. Which of the following best explains why the horse and cart can still accelerate forwards together?',
    ('地面對馬蹄的向前摩擦力大於地面對車的向後阻力。', 'The forward friction of the ground on the horse’s hooves is greater than the backward resistance of the ground on the cart.'),
    [('馬拉車的力比車拉馬的力先出現。', 'The pull of the horse on the cart appears before the pull of the cart on the horse.'),
     ('馬的質量比車大，所以馬拉車的力較大。', 'The horse is more massive than the cart, so its pull is greater.'),
     ('馬拉車的力與車拉馬的力互相抵消，車只靠慣性前進。', 'The two pulls cancel, so the cart moves forward only by inertia.')],
    r'把馬和車當作一個系統，兩者之間的拉力是內力，互相抵消。作用於系統的外力是地面對馬蹄的向前摩擦力（馬蹄向後推地面的反作用力）及地面對車的向後阻力；前者較大，系統合力向前，所以加速。第三定律的一對力同時出現、永遠相等。',
    r'Treat the horse and cart as one system: the pulls between them are internal forces and cancel. The external forces are the forward friction of the ground on the hooves (the reaction to the hooves pushing backwards on the ground) and the backward resistance on the cart; the former is larger, so the net force on the system is forwards and it accelerates. A third-law pair always appears together and is always equal.'))

# =====================================================================
#                       牛頓第三定律  SQ（10）
# =====================================================================


def bookforces(L):
    b = PIC
    b += r'\filldraw[fill=gray!10,draw=black,thick] (0,1.0) rectangle (4.0,1.2);'
    b += r'\draw[thick] (0.3,1.0) -- (0.3,0) (3.7,1.0) -- (3.7,0);'
    b += ground(-0.4, 4.4)
    b += box(1.3, 1.2, 2.7, 1.65, None, 'gray!35') + r'\node at (2.1,1.42) {%s};' % tr(L, '書', 'book')
    b += arr(1.55, 1.42, 0, -1.25, '$F_1$', 'left')
    b += arr(2.4, 1.65, 0, 0.9, '$F_2$', 'right')
    b += arr(3.1, 1.2, 0, -0.75, '$F_3$', 'right')
    b += r'\node[right,font=\footnotesize] at (4.1,1.1) {%s};' % tr(L, '桌', 'table')
    return b + END


m = 1.5
Q.append(sq(T, 1,
    r'一本 $1.5$ kg 的書靜止放在水平桌面上。下圖顯示三個力：$F_1$ 是地球對書的引力，$F_2$ 是桌面對書的正向反作用力，$F_3$ 是書對桌面的壓力。%s' % GZ,
    r'A $1.5$ kg book rests on a horizontal table. The figure shows three forces: $F_1$ is the pull of the Earth on the book, $F_2$ is the normal reaction of the table on the book and $F_3$ is the push of the book on the table.%s' % GE,
    [P(1, 1, r'哪些力作用於書？', r'Which of the forces act on the book?', r'$F_1$ 和 $F_2$ \quad 1', r'$F_1$ and $F_2$ \quad 1', '1'),
     P(1, 1, r'哪兩個力是牛頓第三定律的一對作用力與反作用力？', r'Which two forces form an action–reaction pair of Newton’s third law?', r'$F_2$ 和 $F_3$ \quad 1', r'$F_2$ and $F_3$ \quad 1', '1'),
     P(2, 2, r'$F_1$ 和 $F_2$ 大小相等、方向相反。解釋為何它們不是一對作用力與反作用力。', r'$F_1$ and $F_2$ are equal in size and opposite in direction. Explain why they are not an action–reaction pair.',
       r'兩個力都作用於同一物體（書） \quad 1\\而且性質不同（引力與接觸力）；它們相等只因為書處於平衡。 \quad 1',
       r'Both forces act on the same body (the book) \quad 1\\and they are of different types (gravitational and contact); they are equal only because the book is in equilibrium. \quad 1', '1+1'),
     P(2, 2, r'一名學生用手指以 $4.0$ N 豎直向下按着書，書仍然靜止。求此時 $F_2$ 和 $F_3$ 的大小。', r'A student presses the book vertically downwards with a finger with a force of $4.0$ N; the book stays at rest. Find the sizes of $F_2$ and $F_3$ now.',
       r'$F_2=1.5\times9.81+4.0=%s$ N \quad 1A\\$F_3=F_2=%s$ N（第三定律） \quad 1A' % (sf(m * G + 4), sf(m * G + 4)),
       r'$F_2=1.5\times9.81+4.0=%s$ N \quad 1A\\$F_3=F_2=%s$ N (third law) \quad 1A' % (sf(m * G + 4), sf(m * G + 4)), '1A+1A')],
    **figs(bookforces)))

m, a = 4.0, 1.2
Fh = m * (G + a)
Q.append(sq(T, 1,
    r'一名學生手掌向上托着一個 $4.0$ kg 的啞鈴。%s' % GZ,
    r'A student holds a $4.0$ kg dumbbell on her upturned palm.%s' % GE,
    [P(1, 2, r'啞鈴靜止時，畫出它的隔離體圖。', r'Draw the free-body diagram of the dumbbell when it is at rest.',
       r'重量 $W$ 向下、手對啞鈴的推力 $R$ 向上，長度相同 \quad 1', r'Weight $W$ downwards and push of the hand $R$ upwards, equal lengths \quad 1', '1'),
     P(2, 3, r'寫出 (a) 中每一個力的反作用力，說明它作用於哪一個物體及其方向。', r'For each force in (a), state its reaction, giving the body it acts on and its direction.',
       r'$W$ 的反作用力：啞鈴對地球的引力，作用於地球，向上 \quad 1\\$R$ 的反作用力：啞鈴對手的壓力，作用於手，向下 \quad 1',
       r'Reaction to $W$: the pull of the dumbbell on the Earth, acting on the Earth, upwards \quad 1\\Reaction to $R$: the push of the dumbbell on the hand, acting on the hand, downwards \quad 1', '1+1'),
     P(2, 2, r'學生把啞鈴以 $1.2$ %s 豎直向上加速舉起。求手對啞鈴的力，以及啞鈴對手的力。' % A2, r'The student raises the dumbbell vertically with an upward acceleration of $1.2$ %s. Find the force of the hand on the dumbbell and the force of the dumbbell on the hand.' % A2,
       r'$R-4.0\times9.81=4.0\times1.2$，$R=%s$ N（向上） \quad 1M\\啞鈴對手的力 $=%s$ N，向下 \quad 1A' % (sf(Fh), sf(Fh)),
       r'$R-4.0\times9.81=4.0\times1.2$, $R=%s$ N (upwards) \quad 1M\\Force of the dumbbell on the hand $=%s$ N downwards \quad 1A' % (sf(Fh), sf(Fh)), '1M+1A')]))

ms_, mt, F = 50, 25, 75
Q.append(sq(T, 1,
    r'一名站在滑板上的學生（連滑板 50 kg）用 75 N 的水平力把一架 25 kg 的手推車向前推開。兩者原本靜止，摩擦力可略去不計。',
    r'A student standing on a skateboard (50 kg including the board) pushes a 25 kg trolley forwards with a horizontal force of 75 N. Both are initially at rest and friction is negligible.',
    [P(1, 1, r'寫出推車期間手推車對學生的力的大小和方向。', r'State the size and direction of the force of the trolley on the student during the push.',
       r'75 N，向後 \quad 1', r'75 N, backwards \quad 1', '1'),
     P(2, 2, r'求推車期間學生和手推車各自的加速度。', r'Find the accelerations of the student and of the trolley during the push.',
       r'學生：$\dfrac{75}{50}=1.5$ %s（向後） \quad 1A\\手推車：$\dfrac{75}{25}=3.0$ %s（向前） \quad 1A' % (A2, A2),
       r'Student: $\dfrac{75}{50}=1.5$ %s (backwards) \quad 1A\\Trolley: $\dfrac{75}{25}=3.0$ %s (forwards) \quad 1A' % (A2, A2), '1A+1A'),
     P(1, 2, r'學生推的是手推車，解釋為何學生自己也會移動。', r'The student pushes the trolley. Explain why the student also moves.',
       r'手推車以大小相等、方向相反的力反推學生（第三定律），學生受向後的合力，所以向後加速。 \quad 1',
       r'The trolley pushes back on the student with an equal and opposite force (third law), so there is a backward net force on the student and he accelerates backwards. \quad 1', '1')]))

mP, mQ, F = 1.5, 3.5, 15
a = F / (mP + mQ)
fP = mP * a
Q.append(sq(T, 2,
    r'木塊 P（$1.5$ kg）放在木塊 Q（$3.5$ kg）上，Q 放在光滑水平面上。一個 15 N 的水平力拉 Q，P 沒有在 Q 上滑動，兩者一起加速，如圖所示。%s' % GZ,
    r'Block P ($1.5$ kg) rests on block Q ($3.5$ kg), which is on a smooth horizontal surface. A horizontal force of 15 N pulls Q; P does not slide on Q and the two accelerate together, as shown.%s' % GE,
    [P(2, 2, r'求兩木塊的加速度。', r'Find the acceleration of the blocks.',
       r'$15=(1.5+3.5)a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), r'$15=(1.5+3.5)a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(2, 3, r'畫出 P 的隔離體圖。' + FBDZ, r'Draw the free-body diagram of P.' + FBDE,
       r'重量向下、Q 對 P 的正向反作用力向上 \quad 1\\Q 對 P 的摩擦力向前（與 15 N 同方向） \quad 1',
       r'Weight downwards and normal reaction of Q on P upwards \quad 1\\Friction of Q on P forwards (same direction as the 15 N) \quad 1', '1+1'),
     P(1, 1, r'求作用於 P 的摩擦力。', r'Find the friction acting on P.', r'$f=1.5\times%s=%s$ N \quad 1A' % (sf(a, 2), sf(fP, 2)), r'$f=1.5\times%s=%s$ N \quad 1A' % (sf(a, 2), sf(fP, 2)), '1A'),
     P(2, 2, r'寫出 P 對 Q 的摩擦力的大小和方向，並指出所根據的定律。', r'State the size and direction of the friction of P on Q, and name the law used.',
       r'%s N，向後（與 15 N 方向相反） \quad 1\\牛頓第三定律 \quad 1' % sf(fP, 2), r'%s N, backwards (opposite to the 15 N) \quad 1\\Newton’s third law \quad 1' % sf(fP, 2), '1+1')],
    **figs(stack, '1.5 kg', '3.5 kg', force='15 N')))


def tugbarge(L):
    t = tr(L, ('駁船', '拖船', '繩'), ('barge', 'tug', 'rope'))
    b = PIC
    b += r'\filldraw[fill=gray!15,draw=black,thick] (0,0.2) -- (3.0,0.2) -- (3.0,0.9) -- (-0.2,0.9) -- cycle;'
    b += r'\node at (1.4,0.55) {%s};' % t[0]
    b += r'\draw[thick] (3.0,0.6) -- (5.0,0.6); \node[above,font=\footnotesize] at (4.0,0.6) {%s};' % t[2]
    b += r'\filldraw[fill=gray!35,draw=black,thick] (5.0,0.2) -- (6.6,0.2) -- (7.0,0.9) -- (5.0,0.9) -- cycle;'
    b += r'\draw[thick] (5.5,0.9) rectangle (6.1,1.3);'
    b += r'\node at (5.85,0.55) {%s};' % t[1]
    for x0 in (-0.6, 0.4, 1.4, 2.4, 3.4, 4.4, 5.4, 6.4):
        b += r'\draw (%.2f,0.25) .. controls (%.2f,0.4) and (%.2f,0.1) .. (%.2f,0.25);' % (x0, x0 + 0.3, x0 + 0.6, x0 + 1.0)
    b += r'\draw[->,thick] (6.4,1.7) -- (7.4,1.7) node[midway,above,font=\footnotesize] {%s};' % tr(L, '運動方向', 'direction of motion')
    return b + END


mb_, fb_, Tr_, mt_, ft_ = 2.0e5, 8.0e3, 2.4e4, 5.0e4, 3.0e3
a = (Tr_ - fb_) / mb_
Fd = Tr_ + ft_ + mt_ * a
Q.append(sq(T, 2,
    r'一艘拖船以一條水平的繩拖着一艘駁船，在平靜的水面上沿直線向前加速，如圖所示。駁船的質量為 $2.0\times10^{5}$ kg，水對駁船的阻力為 $8.0\times10^{3}$ N；繩的張力為 $2.4\times10^{4}$ N。拖船的質量為 $5.0\times10^{4}$ kg，水對拖船的阻力為 $3.0\times10^{3}$ N。',
    r'A tug tows a barge with a horizontal rope and they accelerate forwards in a straight line on calm water, as shown. The barge has a mass of $2.0\times10^{5}$ kg and the water resistance on it is $8.0\times10^{3}$ N; the tension in the rope is $2.4\times10^{4}$ N. The tug has a mass of $5.0\times10^{4}$ kg and the water resistance on it is $3.0\times10^{3}$ N.',
    [P(2, 2, r'求駁船的加速度。', r'Find the acceleration of the barge.',
       r'$2.4\times10^{4}-8.0\times10^{3}=2.0\times10^{5}a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2),
       r'$2.4\times10^{4}-8.0\times10^{3}=2.0\times10^{5}a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(1, 1, r'寫出繩對拖船的力的大小和方向。', r'State the size and direction of the force of the rope on the tug.',
       r'$2.4\times10^{4}$ N，向後 \quad 1', r'$2.4\times10^{4}$ N, backwards \quad 1', '1'),
     P(1, 2, r'畫出拖船水平方向的隔離體圖。', r'Draw the free-body diagram of the tug, showing horizontal forces only.',
       r'向前的推動力 $F$；向後的繩拉力及水的阻力 \quad 1', r'Forward driving force $F$; backward pull of the rope and water resistance \quad 1', '1'),
     P(2, 2, r'求水對拖船的向前推動力。', r'Find the forward driving force of the water on the tug.',
       r'$F-2.4\times10^{4}-3.0\times10^{3}=5.0\times10^{4}\times%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(a, 2), sci(Fd, 2)),
       r'$F-2.4\times10^{4}-3.0\times10^{3}=5.0\times10^{4}\times%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(a, 2), sci(Fd, 2)), '1M+1A')],
    **figs(tugbarge)))


def scalerope(L):
    b = PIC + ceiling(-0.6, 2.4, 3.6)
    b += r'\draw[thick] (1.0,3.6) -- (1.0,1.96);'
    b += stick(0.6, 0.18, h=1.9, arms=[(0.4, 0.35), (-0.3, -0.5)])
    b += r'\filldraw[fill=gray!25,draw=black,thick] (0.0,0) rectangle (1.2,0.18);'
    b += r'\draw (1.2,0.09) -- (2.0,0.4) node[right,font=\footnotesize] {%s};' % tr(L, '磅', 'scale')
    b += r'\node[right,font=\footnotesize] at (1.05,3.0) {%s};' % tr(L, '繩', 'rope')
    b += ground(-0.6, 2.6)
    return b + END


m, Fp = 55, 120
R = m * G - Fp
Q.append(sq(T, 2,
    r'一名 55 kg 的學生站在地上的磅上，雙手以 120 N 的力豎直向下拉一條固定在天花板上的繩，他保持靜止，如圖所示。%s' % GZ,
    r'A 55 kg student stands on a scale on the floor and pulls vertically downwards with a force of 120 N on a rope fixed to the ceiling. He stays at rest, as shown.%s' % GE,
    [P(1, 1, r'寫出繩對學生的力的大小和方向。', r'State the size and direction of the force of the rope on the student.', r'120 N，向上 \quad 1', r'120 N, upwards \quad 1', '1'),
     P(2, 3, r'畫出學生的隔離體圖。' + FBDZ, r'Draw the free-body diagram of the student.' + FBDE,
       r'重量向下；磅對學生的正向反作用力 $R$ 向上 \quad 1\\繩對學生的拉力 120 N 向上 \quad 1', r'Weight downwards; normal reaction $R$ of the scale upwards \quad 1\\Pull of the rope 120 N upwards \quad 1', '1+1'),
     P(2, 2, r'求磅的讀數。', r'Find the reading of the scale.',
       r'$R+120=55\times9.81$ \quad 1M\\$R=%s$ N \quad 1A' % sf(R), r'$R+120=55\times9.81$ \quad 1M\\$R=%s$ N \quad 1A' % sf(R), '1M+1A'),
     P(1, 2, r'學生說：「我拉繩，繩也拉我，所以磅的讀數不會改變。」指出他的錯誤。', r'The student says, “I pull the rope and the rope pulls me, so the reading of the scale will not change.” Point out his mistake.',
       r'繩對學生的向上拉力是作用於學生的外力，令磅需要支持的力減少，所以讀數減少（不是不變）。 \quad 1',
       r'The upward pull of the rope is an external force on the student, so the scale needs to support less: the reading decreases. \quad 1', '1')],
    **figs(scalerope)))

mA, mB, F, fA, fB = 3.0, 2.0, 25, 3.0, 2.0
a = (F - fA - fB) / (mA + mB)
C1 = fB + mB * a
C2 = fA + mA * a
Q.append(sq(T, 2,
    r'方塊 A（$3.0$ kg）和方塊 B（$2.0$ kg）並排放在粗糙水平地面上。一個 25 N 的水平力推 A，使兩方塊一起向右加速，如圖所示。地面對 A 和 B 的摩擦力分別為 $3.0$ N 和 $2.0$ N。',
    r'Blocks A ($3.0$ kg) and B ($2.0$ kg) are placed side by side on rough level ground. A horizontal force of 25 N pushes A so that the two blocks accelerate together to the right, as shown. The friction of the ground on A and on B is $3.0$ N and $2.0$ N respectively.',
    [P(2, 3, r'分別畫出 A 和 B 水平方向的隔離體圖，並指出哪兩個力是牛頓第三定律的一對。', r'Draw the free-body diagrams of A and of B, showing horizontal forces only, and indicate which two forces form a Newton’s third law pair.',
       r'A：25 N 向右、摩擦力 $3.0$ N 向左、B 對 A 的力 $P$ 向左；B：A 對 B 的力 $P$ 向右、摩擦力 $2.0$ N 向左 \quad 1\\A 對 B 的力與 B 對 A 的力是一對 \quad 1',
       r'A: 25 N right, friction $3.0$ N left, force $P$ of B on A left; B: force $P$ of A on B right, friction $2.0$ N left \quad 1\\The force of A on B and the force of B on A form the pair \quad 1', '1+1'),
     P(2, 2, r'求加速度。', r'Find the acceleration.', r'$25-3.0-2.0=5.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), r'$25-3.0-2.0=5.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(2, 2, r'求 A 對 B 的力。', r'Find the force of A on B.', r'對 B：$P-2.0=2.0\times%s$ \quad 1M\\$P=%s$ N \quad 1A' % (sf(a, 2), sf(C1, 2)), r'For B: $P-2.0=2.0\times%s$ \quad 1M\\$P=%s$ N \quad 1A' % (sf(a, 2), sf(C1, 2)), '1M+1A'),
     P(2, 3, r'若改為以同樣 25 N 的力由右方向左推 B，兩方塊之間的力會變大、變小還是不變？試加以計算說明。', r'If instead the same 25 N force pushes B from the right towards the left, will the force between the blocks be larger, smaller or the same? Support your answer with a calculation.',
       r'加速度大小不變（$%s$ %s）；此時 B 推 A，A 要靠這個力克服自身摩擦並加速：$P_2=3.0+3.0\times%s=%s$ N \quad 1M\\比原來的 %s N 大 \quad 1A' % (sf(a, 2), A2, sf(a, 2), sf(C2, 2), sf(C1, 2)),
       r'The size of the acceleration is unchanged ($%s$ %s); now B pushes A, and this force must overcome A’s friction and accelerate A: $P_2=3.0+3.0\times%s=%s$ N \quad 1M\\larger than the original %s N \quad 1A' % (sf(a, 2), A2, sf(a, 2), sf(C2, 2), sf(C1, 2)), '1M+1A')],
    **figs(row, ['A', 'B'], [1.5, 1.2], force='25 N', rough=True)))


def ballooncar(L, up=False):
    """氣球推動的玩具車；up=True 時氣球口豎直向上。"""
    b = PIC
    b += box(0.5, 0.35, 3.3, 0.8, None, 'gray!15')
    b += r'\draw[thick,fill=white] (0.9,0.2) circle (0.17) (2.9,0.2) circle (0.17);'
    if not up:
        b += r'\draw[thick] (2.2,0.8) -- (2.2,0.95);'
        b += r'\filldraw[fill=gray!25,draw=black,thick] (2.2,1.4) ellipse (0.75 and 0.45);'
        b += r'\draw[thick] (1.47,1.32) -- (1.2,1.32) -- (1.2,1.48) -- (1.47,1.48);'
        for yy in (1.25, 1.4, 1.55):
            b += r'\draw[->,thin] (1.1,%.2f) -- (0.35,%.2f);' % (yy, yy)
        b += r'\node[above,font=\footnotesize] at (0.72,1.68) {%s};' % tr(L, '噴出的空氣', 'air pushed out')
        b += r'\node[above,font=\footnotesize] at (2.2,1.85) {%s};' % tr(L, '氣球', 'balloon')
        b += r'\draw[->,thick] (3.7,1.1) -- (4.9,1.1) node[midway,above,font=\footnotesize] {%s};' % tr(L, '小車運動方向', 'motion of car')
    else:
        b += r'\draw[thick] (1.9,0.8) -- (1.9,0.9);'
        b += r'\filldraw[fill=gray!25,draw=black,thick] (1.9,1.3) ellipse (0.5 and 0.4);'
        b += r'\draw[thick] (1.82,1.68) -- (1.82,1.95) -- (1.98,1.95) -- (1.98,1.68);'
        for xx in (1.75, 1.9, 2.05):
            b += r'\draw[->,thin] (%.2f,2.05) -- (%.2f,2.7);' % (xx, xx)
        b += r'\node[right,font=\footnotesize] at (2.15,2.45) {%s};' % tr(L, '噴出的空氣', 'air pushed out')
        b += r'\node[left,font=\footnotesize] at (1.35,1.35) {%s};' % tr(L, '氣球', 'balloon')
    b += r'\draw[thick] (0,0.03) -- (5.0,0.03);'
    return b + END


m, Ff, fr = 0.25, 0.30, 0.050
a = (Ff - fr) / m
Q.append(sq(T, 2,
    r'一架 $0.25$ kg 的玩具車上固定了一個吹脹的氣球，氣球口向後。放手後，氣球把空氣由氣球口向後推出，對空氣施加 $0.30$ N 的水平力，小車在水平跑道上由靜止向前加速，如圖所示。小車所受的摩擦力為 $0.050$ N。',
    r'An inflated balloon is fixed on a $0.25$ kg toy car with its neck pointing backwards. When released, the balloon pushes air backwards out of its neck, exerting a horizontal force of $0.30$ N on the air, and the car accelerates forwards from rest on a horizontal runway, as shown. The friction on the car is $0.050$ N.',
    [P(2, 2, r'用牛頓第三定律解釋為何小車會向前移動。', r'Use Newton’s third law to explain why the car moves forwards.',
       r'氣球把空氣向後推 \quad 1\\空氣以大小相等（$0.30$ N）、方向相反的力向前推氣球（小車） \quad 1',
       r'The balloon pushes the air backwards \quad 1\\The air pushes the balloon (car) forwards with an equal ($0.30$ N) and opposite force \quad 1', '1+1'),
     P(2, 2, r'求小車的加速度。', r'Find the acceleration of the car.',
       r'$0.30-0.050=0.25a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), r'$0.30-0.050=0.25a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(2, 3, r'學生把一個相同的氣球改為固定成氣球口豎直向上（見下圖），然後把小車由靜止放手。預測小車的運動，並加以解釋。',
       r'The student fixes an identical balloon with its neck pointing vertically upwards instead (see the figure below), and releases the car from rest. Predict the motion of the car and explain.',
       r'小車不會沿跑道移動（保持靜止） \quad 1\\氣球把空氣向上推，空氣對氣球（小車）的反作用力豎直向下；小車沒有受到水平的力，水平合力為零 \quad 1',
       r'The car does not move along the runway (it stays at rest) \quad 1\\The balloon pushes the air upwards, so the reaction of the air on the balloon (car) is vertically downwards; there is no horizontal force on the car, so the horizontal net force is zero \quad 1', '1+1',
       **figs(ballooncar, up=True))],
    **figs(ballooncar)))

m1, m2 = 0.50, 0.30
a = (m1 - m2) * G / (m1 + m2)
Tn = m2 * (G + a)
Rd = 2 * Tn
Q.append(sq(T, 3,
    r'物體 X（$0.30$ kg）和 Y（$0.50$ kg）以一條輕繩連接，輕繩繞過一個輕而光滑的滑輪；滑輪掛在固定於天花板的彈簧秤下，如圖所示。兩物體由靜止釋放。%s' % GZ,
    r'Objects X ($0.30$ kg) and Y ($0.50$ kg) are connected by a light string passing over a light smooth pulley, which hangs from a spring balance fixed to the ceiling, as shown. The objects are released from rest.%s' % GE,
    [P(2, 2, r'求兩物體的加速度。', r'Find the acceleration of the objects.',
       r'$(0.50-0.30)\times9.81=(0.50+0.30)a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), r'$(0.50-0.30)\times9.81=(0.50+0.30)a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'對 X：$T-0.30\times9.81=0.30a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn), r'For X: $T-0.30\times9.81=0.30a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn), '1M+1A'),
     P(2, 3, r'滑輪兩邊的繩各以張力 $T$ 向下拉滑輪。考慮滑輪的隔離體圖，求彈簧秤的讀數。', r'The string on each side of the pulley pulls the pulley downwards with tension $T$. By considering the free-body diagram of the pulley, find the reading of the spring balance.',
       r'滑輪質量可略去，合力為零：彈簧秤的拉力 $=2T$ \quad 1M\\讀數 $=2\times%s=%s$ N \quad 1A' % (sf(Tn), sf(Rd)),
       r'The pulley is light, so the net force on it is zero: pull of the balance $=2T$ \quad 1M\\Reading $=2\times%s=%s$ N \quad 1A' % (sf(Tn), sf(Rd)), '1M+1A'),
     P(1, 2, r'解釋為何讀數小於兩物體的總重量 %s N。' % sf((m1 + m2) * G), r'Explain why the reading is less than the total weight of the two objects, %s N.' % sf((m1 + m2) * G),
       r'Y 向下加速：$T=W_Y-0.50a$；X 向上加速：$T=W_X+0.30a$。相加得 $2T=W_X+W_Y-(0.50-0.30)a$，因 Y 較重，$(0.50-0.30)a>0$，所以 $2T$ 小於總重量（相差 $0.20a=%s$ N）。 \quad 1' % sf(0.20 * a, 2),
       r'Y accelerates downwards: $T=W_Y-0.50a$; X accelerates upwards: $T=W_X+0.30a$. Adding, $2T=W_X+W_Y-(0.50-0.30)a$. Since Y is heavier, $(0.50-0.30)a>0$, so $2T$ is less than the total weight (by $0.20a=%s$ N). \quad 1' % sf(0.20 * a, 2), '1')],
    **figs(atwood, '0.30 kg', '0.50 kg', labs=('X', 'Y'), balance=True)))

m, Fp, tp = 50, 1100, 0.30
a = (Fp - m * G) / m
v = a * tp
hh = v ** 2 / (2 * G)
Q.append(sq(T, 3,
    r'一名 50 kg 的學生站在一塊測力板上，然後向上跳起。下圖顯示測力板的讀數 $F$（即學生對測力板的力）隨時間 $t$ 的變化：起跳期間讀數為 1100 N，維持 $0.30$ s，然後學生離開測力板。%s' % GZ,
    r'A 50 kg student stands on a force plate and then jumps vertically upwards. The graph shows how the reading $F$ of the force plate (the force of the student on the plate) varies with time $t$: during take-off the reading is 1100 N for $0.30$ s, after which the student leaves the plate.%s' % GE,
    [P(1, 2, r'測力板量度的是學生對測力板的力。解釋為何這也等於測力板對學生的力。', r'The force plate measures the force of the student on the plate. Explain why this also equals the force of the plate on the student.',
       r'兩者是牛頓第三定律的一對作用力與反作用力，大小相等、方向相反。 \quad 1', r'They form a Newton’s third law action–reaction pair, so they are equal in size and opposite in direction. \quad 1', '1'),
     P(1, 2, r'畫出起跳期間學生的隔離體圖。', r'Draw the free-body diagram of the student during take-off.',
       r'測力板對學生的力 1100 N 向上（較長）、重量向下 \quad 1', r'Force of the plate on the student 1100 N upwards (longer) and weight downwards \quad 1', '1'),
     P(2, 2, r'求起跳期間學生的加速度。', r'Find the acceleration of the student during take-off.',
       r'$1100-50\times9.81=50a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), r'$1100-50\times9.81=50a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), '1M+1A'),
     P(3, 3, r'求學生離開測力板時的速率，以及他離開後重心再上升的最大高度。', r'Find the speed of the student when he leaves the plate, and the maximum further rise of his centre of gravity after leaving.',
       r'$v=at=%s\times0.30=%s$ %s \quad 1A\\$0=v^2-2gh$ \quad 1M\\$h=\dfrac{%s^2}{2\times9.81}=%s$ m \quad 1A' % (sf(a), sf(v), MS, sf(v), sf(hh)),
       r'$v=at=%s\times0.30=%s$ %s \quad 1A\\$0=v^2-2gh$ \quad 1M\\$h=\dfrac{%s^2}{2\times9.81}=%s$ m \quad 1A' % (sf(a), sf(v), MS, sf(v), sf(hh)), '1A+1M+1A')],
    fig=graph(1.0, 0.1, 0, 1200, 100, TS, r'$F$ / N', lines=[[(0, m * G), (0.5, m * G)], [(0.5, 1100), (0.8, 1100)], [(0.8, 0), (1.0, 0)]], kx=2, ky=2, c=0.32,
              dash=[(0.5, 1100), (0.8, 1100)])))

# =====================================================================
#                       牛頓第三定律  S（7）
# =====================================================================
Q.append(s(T, 1, 2, 2, r'一名拳擊手的拳套以 450 N 的水平力打中一個 30 kg 的沙包。求 (i) 沙包對拳套的力的大小和方向；(ii) 沙包在這一刻的加速度（只考慮這個水平力）。',
   r'A boxer’s glove hits a 30 kg punch bag with a horizontal force of 450 N. Find (i) the size and direction of the force of the bag on the glove; (ii) the acceleration of the bag at that instant (consider this horizontal force only).',
   r'(i) 450 N，方向與拳套打沙包的力相反 \quad 1A\\(ii) $a=\dfrac{450}{30}=15$ %s \quad 1A' % A2,
   r'(i) 450 N, opposite to the force of the glove on the bag \quad 1A\\(ii) $a=\dfrac{450}{30}=15$ %s \quad 1A' % A2))
Q.append(s(T, 1, 2, 3, r'小車 A（$0.30$ kg）和小車 B（$0.60$ kg）各裝有一塊磁鐵，放在光滑水平路軌上互相排斥。在某一刻，A 的加速度為 $0.40$ %s。求 B 在同一刻的加速度。' % A2,
   r'Trolleys A ($0.30$ kg) and B ($0.60$ kg) each carry a magnet and repel each other on a smooth horizontal track. At a certain instant, the acceleration of A is $0.40$ %s. Find the acceleration of B at the same instant.' % A2,
   r'$F=0.30\times0.40=0.12$ N，B 受同樣大小的力 \quad 1M\\$a_B=\dfrac{0.12}{0.60}=0.20$ %s（方向與 A 相反） \quad 1A' % A2,
   r'$F=0.30\times0.40=0.12$ N, and B receives a force of the same size \quad 1M\\$a_B=\dfrac{0.12}{0.60}=0.20$ %s (opposite to A) \quad 1A' % A2))
Q.append(s(T, 2, 2, 3, r'一名學生坐在一艘停在平靜水面上的小艇上，學生連小艇共 150 kg。他用 60 N 的力拉一條繫在碼頭上的水平繩。不計水的阻力，求 (i) 繩對學生的力；(ii) 學生連小艇的加速度。',
   r'A student sits in a boat at rest on calm water; the student and boat have a total mass of 150 kg. He pulls with a force of 60 N on a horizontal rope tied to a pier. Ignoring water resistance, find (i) the force of the rope on the student; (ii) the acceleration of the student and boat.',
   r'(i) 60 N，指向碼頭 \quad 1A\\(ii) $a=\dfrac{60}{150}=0.40$ %s \quad 1A' % A2, r'(i) 60 N, towards the pier \quad 1A\\(ii) $a=\dfrac{60}{150}=0.40$ %s \quad 1A' % A2))
Q.append(s(T, 2, 3, 3, r'在光滑的溜冰場上，一名 60 kg 的溜冰者推一名 40 kg 的溜冰者，兩人原本靜止。推的期間，40 kg 的溜冰者的加速度為 $1.8$ %s。求 60 kg 的溜冰者所受的力及其加速度。' % A2,
   r'On a smooth ice rink, a 60 kg skater pushes a 40 kg skater; both are initially at rest. During the push, the acceleration of the 40 kg skater is $1.8$ %s. Find the force on the 60 kg skater and his acceleration.' % A2,
   r'推力 $=40\times1.8=72$ N \quad 1M\\60 kg 的溜冰者受 72 N 反方向的力（第三定律） \quad 1A\\$a=\dfrac{72}{60}=1.2$ %s \quad 1A' % A2,
   r'Push $=40\times1.8=72$ N \quad 1M\\The 60 kg skater receives 72 N in the opposite direction (third law) \quad 1A\\$a=\dfrac{72}{60}=1.2$ %s \quad 1A' % A2))
m, Fp = 0.50, 8.0
Q.append(s(T, 2, 3, 4, r'一名學生用 $8.0$ N 的水平力把一本 $0.50$ kg 的書壓在粗糙的豎直牆上，書保持靜止。求書對牆的 (i) 水平力及 (ii) 摩擦力的大小和方向。%s' % GZ,
   r'A student presses a $0.50$ kg book against a rough vertical wall with a horizontal force of $8.0$ N; the book stays at rest. Find the size and direction of (i) the horizontal force and (ii) the friction of the book on the wall.%s' % GE,
   r'(i) 牆對書的正向反作用力 $=8.0$ N，所以書以 $8.0$ N 推向牆 \quad 1A\\(ii) 牆對書的摩擦力 $=0.50\times9.81=%s$ N 向上 \quad 1M\\書對牆的摩擦力 $=%s$ N，向下 \quad 1A' % (sf(m * G), sf(m * G)),
   r'(i) Normal reaction of the wall on the book $=8.0$ N, so the book pushes on the wall with $8.0$ N, into the wall \quad 1A\\(ii) Friction of the wall on the book $=0.50\times9.81=%s$ N upwards \quad 1M\\Friction of the book on the wall $=%s$ N downwards \quad 1A' % (sf(m * G), sf(m * G))))
mh, ah, mn, fw = 0.50, 400, 0.010, 150
Fn = mh * ah
an = (Fn - fw) / mn
Q.append(s(T, 3, 3, 4, r'一個 $0.50$ kg 的鎚頭打在一口 $0.010$ kg 的釘上。撞擊期間，鎚頭的減速度為 400 %s；木板對釘的阻力為 150 N。不計重量，求撞擊期間釘的加速度。' % A2,
   r'A hammer head of mass $0.50$ kg strikes a nail of mass $0.010$ kg. During the impact, the deceleration of the hammer head is 400 %s and the resistance of the wood on the nail is 150 N. Ignoring weights, find the acceleration of the nail during the impact.' % A2,
   r'釘對鎚頭的力 $=0.50\times400=200$ N \quad 1M\\鎚頭以 200 N 推釘（第三定律）：$200-150=0.010a$ \quad 1M\\$a=%s$ %s \quad 1A' % (r'5.00\times10^{3}', A2),
   r'Force of the nail on the hammer head $=0.50\times400=200$ N \quad 1M\\The hammer pushes the nail with 200 N (third law): $200-150=0.010a$ \quad 1M\\$a=%s$ %s \quad 1A' % (r'5.00\times10^{3}', A2)))
ok(an, 5000)
mX, mY, F, t = 300, 200, 120, 3.0
vX, vY = F / mX * t, F / mY * t
Q.append(s(T, 3, 3, 4, r'船 X（連船上的人共 300 kg）和船 Y（200 kg）靜止在平靜的水面上。X 上的人以 120 N 的力拉一條繫在 Y 上的水平繩。不計水的阻力，求 $3.0$ s 後兩船各自的速率，以及兩船互相接近的速率。',
   r'Boat X (300 kg including the person in it) and boat Y (200 kg) are at rest on calm water. The person in X pulls with a force of 120 N on a horizontal rope tied to Y. Ignoring water resistance, find the speed of each boat after $3.0$ s and the rate at which the boats approach each other.',
   r'兩船所受的力都是 120 N（第三定律）：$a_X=0.40$ %s，$a_Y=0.60$ %s \quad 1M\\$v_X=%s$ %s，$v_Y=%s$ %s \quad 1A\\接近速率 $=%s$ %s \quad 1A' % (A2, A2, sf(vX, 2), MS, sf(vY, 2), MS, sf(vX + vY, 2), MS),
   r'Both boats receive forces of 120 N (third law): $a_X=0.40$ %s, $a_Y=0.60$ %s \quad 1M\\$v_X=%s$ %s, $v_Y=%s$ %s \quad 1A\\Approach speed $=%s$ %s \quad 1A' % (A2, A2, sf(vX, 2), MS, sf(vY, 2), MS, sf(vX + vY, 2), MS)))

# =====================================================================
#                       隔離體圖  MC（16）
# =====================================================================
T = 'fbd'
LEG = r'圖中 $W$：重量，$R$：正向反作用力，$T$：張力，$f$：摩擦力，$D$：空氣阻力。'
LEGE = r' In the diagrams, $W$: weight, $R$: normal reaction, $T$: tension, $f$: friction, $D$: air resistance.'

c = fbd([('u', 1.1, '$T$'), ('d', 0.7, '$W$')])
w = [fbd([('u', 0.8, '$T$'), ('d', 0.8, '$W$')]),
     fbd([('u', 0.6, '$T$'), ('d', 0.9, '$W$')]),
     fbd([('u', 0.8, '$T$', -0.18), ('u', 0.8, '$F$', 0.18), ('d', 0.8, '$W$')])]
Q.append(mcfig(T, 1,
    r'一條豎直的繩把一個水桶向上拉，水桶向上加速。下列哪一個隔離體圖最能表示作用於水桶的力？（以方塊代表水桶；$F$ 表示一個「向上運動的力」；箭咀長度代表力的大小）' + LEG,
    r'A vertical rope pulls a bucket upwards and the bucket accelerates upwards. Which free-body diagram best shows the forces acting on the bucket? (The bucket is represented by a block; $F$ denotes an “upward force of motion”; arrow lengths represent the sizes of the forces.)' + LEGE,
    c, w,
    lambda a, wl: r'水桶只受繩的張力 $T$ 和重量 $W$。向上加速，合力向上，所以 $T>W$：答案 %s。%s 的 $T=W$，只適用於靜止或勻速；%s 的 $T<W$，加速度向下；%s 多了一個不存在的「運動的力」。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'Only the tension $T$ and the weight $W$ act on the bucket. It accelerates upwards, so the net force is upwards and $T>W$: answer %s. In %s, $T=W$, which is true only at rest or constant velocity; in %s, $T<W$, giving a downward acceleration; %s adds a non-existent “force of motion”.' % (a, wl[0], wl[1], wl[2])))

c = fbd([('d', 0.9, '$W$')])
w = [fbd([('u', 0.9, '$F$'), ('d', 0.9, '$W$')]),
     fbd([]),
     fbd([('u', 0.5, '$F$'), ('d', 0.9, '$W$')])]
Q.append(mcfig(T, 1,
    r'一個球被豎直向上拋出，空氣阻力可略去不計。下列哪一個隔離體圖正確表示球到達最高點時作用於它的力？（以方塊代表球；$F$ 表示一個向上的力）' + LEG,
    r'A ball is thrown vertically upwards; air resistance is negligible. Which free-body diagram correctly shows the forces acting on the ball at its highest point? (The ball is represented by a block; $F$ denotes an upward force.)' + LEGE,
    c, w,
    lambda a, wl: r'球離手後只受重量（地球的引力），在最高點也一樣，雖然那一刻速度為零，加速度仍是 $g$ 向下：答案 %s。%s 以為速度為零所以合力為零；%s 以為沒有力作用；%s 的向上力是不存在的「拋球的力」。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'After leaving the hand the ball is acted on only by its weight, including at the highest point; the velocity is momentarily zero but the acceleration is still $g$ downwards: answer %s. %s assumes zero velocity means zero net force; %s shows no force at all; the upward force in %s is a non-existent “force of the throw”.' % (a, wl[0], wl[1], wl[2])))

m, Tn = 2.0, 26
W = float(sf(m * G))   # 圖中標示的重量（19.6 N），學生由圖讀數計算
a = (Tn - W) / m
Q.append(mc(T, 1,
    r'下圖是一個以繩掛着的 $2.0$ kg 物體在某一刻的隔離體圖，圖中標示了所有作用於它的力。物體在這一刻的加速度是多少？',
    r'The figure shows the free-body diagram of a $2.0$ kg object hanging from a string at a certain instant. All the forces acting on it are shown. What is the acceleration of the object at that instant?',
    ('%s，向上' % acc(a), '%s upwards' % acc(a)),
    [('%s，向下' % acc(a), '%s downwards' % acc(a)), ('%s，向上' % acc(Tn / m), '%s upwards' % acc(Tn / m)),
     ('%s，向上' % acc((Tn + W) / m), '%s upwards' % acc((Tn + W) / m))],
    r'合力 $=26-%s=%s$ N（向上），$a=\dfrac{%s}{2.0}=%s$ %s，向上。%s 漏了重量；%s 把兩個力相加。' % (sf(W), sf(Tn - W), sf(Tn - W), sf(a), A2, acc(Tn / m), acc((Tn + W) / m)),
    r'Net force $=26-%s=%s$ N (upwards), so $a=\dfrac{%s}{2.0}=%s$ %s upwards. %s leaves out the weight; %s adds the two forces.' % (sf(W), sf(Tn - W), sf(Tn - W), sf(a), A2, acc(Tn / m), acc((Tn + W) / m)),
    fig=PIC + fbd([('u', 1.1, '26 N'), ('d', 0.85, '%s N' % sf(W))], w=0.9, h=0.6, lab='2.0 kg') + END))

c = fbd([('u', 0.9, '$D$'), ('d', 0.9, '$W$')])
w = [fbd([('u', 1.2, '$D$'), ('d', 0.8, '$W$')]),
     fbd([('u', 0.5, '$D$'), ('d', 0.9, '$W$')]),
     fbd([('d', 0.9, '$W$')])]
Q.append(mcfig(T, 1,
    r'一名跳傘員打開降落傘後，以終端速度豎直下降。下列哪一個隔離體圖最能表示作用於跳傘員（連降落傘）的力？（以方塊代表跳傘員；箭咀長度代表力的大小）' + LEG,
    r'After opening his parachute, a skydiver falls vertically at terminal velocity. Which free-body diagram best shows the forces acting on the skydiver (with parachute)? (The skydiver is represented by a block; arrow lengths represent the sizes of the forces.)' + LEGE,
    c, w,
    lambda a, wl: r'以終端速度下降即勻速，合力為零，所以 $D=W$：答案 %s。%s 的 $D>W$，跳傘員會減速；%s 的 $D<W$，跳傘員仍在加速；%s 漏了空氣阻力。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'Terminal velocity means constant velocity, so the net force is zero and $D=W$: answer %s. In %s, $D>W$ and he would slow down; in %s, $D<W$ and he would still be speeding up; %s misses the air resistance.' % (a, wl[0], wl[1], wl[2])))

c = fbd([('u', 0.7, '$R$'), ('d', 0.7, '$W$'), ('r', 1.0, '$T$'), ('l', 0.5, '$f$')])
w = [fbd([('u', 0.7, '$R$'), ('d', 0.7, '$W$'), ('r', 0.8, '$T$'), ('l', 0.8, '$f$')]),
     fbd([('u', 0.7, '$R$'), ('d', 0.7, '$W$'), ('r', 0.9, '$T$', 0.12, 'above'), ('r', 0.5, '$f$', -0.12, 'below')]),
     fbd([('d', 0.7, '$W$'), ('r', 1.0, '$T$'), ('l', 0.5, '$f$')])]
Q.append(mcfig(T, 1,
    r'一名女孩以一條水平的繩拉雪橇，雪橇在水平雪地上向右加速。下列哪一個隔離體圖最能表示作用於雪橇的力？（以方塊代表雪橇；箭咀長度代表力的大小）' + LEG,
    r'A girl pulls a sledge with a horizontal rope and the sledge accelerates to the right on level snow. Which free-body diagram best shows the forces acting on the sledge? (The sledge is represented by a block; arrow lengths represent the sizes of the forces.)' + LEGE,
    c, w,
    lambda a, wl: r'雪橇受 $W$、$R$、繩的拉力 $T$（向右）及摩擦力 $f$（向左）。向右加速，水平合力向右，$T>f$：答案 %s。%s 的 $T=f$ 只適用於勻速；%s 的摩擦力方向錯了；%s 漏了正向反作用力。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'The sledge has $W$, $R$, the pull $T$ of the rope (right) and friction $f$ (left). It accelerates to the right, so the horizontal net force is to the right and $T>f$: answer %s. $T=f$ in %s holds only at constant velocity; %s has friction in the wrong direction; %s misses the normal reaction.' % (a, wl[0], wl[1], wl[2])))


def fridge(L, mag=None):
    b = PIC + r'\filldraw[fill=gray!8,draw=black,thick] (0,0) rectangle (0.25,3.0);'
    b += r'\node[rotate=90,font=\footnotesize] at (-0.25,1.5) {%s};' % tr(L, '雪櫃門（豎直）', 'fridge door (vertical)')
    b += box(0.25, 1.2, 0.85, 1.8, None, 'gray!45')
    b += r'\draw (0.85,1.5) -- (1.6,2.0) node[right,font=\footnotesize] {%s};' % (mag or tr(L, '磁石貼', 'fridge magnet'))
    return b + END


Q.append(mc(T, 2,
    r'一塊磁石貼吸在豎直的鋼製雪櫃門上，保持靜止，如圖所示。作用於磁石貼的力共有多少個？',
    r'A fridge magnet sticks to a vertical steel fridge door and stays at rest, as shown. How many forces act on the magnet?',
    '4', ['2', '3', '5'],
    r'重量（向下）、門對磁石貼的摩擦力（向上，與重量平衡）、門對磁石貼的磁力（指向門）、門對磁石貼的正向反作用力（背離門，與磁力平衡），共 4 個。只數到 2 或 3 個是漏了摩擦力或正向反作用力；5 個是把磁石貼對門的力也算進去。',
    r'Weight (down), friction of the door on the magnet (up, balancing the weight), magnetic attraction of the door on the magnet (towards the door) and normal reaction of the door on the magnet (away from the door, balancing the attraction): 4 forces. 2 or 3 misses the friction or the normal reaction; 5 wrongly includes a force exerted by the magnet on the door.',
    **figs(fridge)))


def conveyor(L, box_lab=None, vtxt=None):
    b = PIC
    b += r'\draw[thick] (0.4,0) -- (5.6,0) arc (-90:90:0.4) -- (0.4,0.8) arc (90:270:0.4);'
    b += r'\draw[thick] (0.4,0.4) circle (0.3) (5.6,0.4) circle (0.3) (3.0,0.4) circle (0.3);'
    b += box(2.2, 0.8, 3.4, 1.6, box_lab, 'gray!25')
    b += r'\draw[->,thick] (4.0,1.15) -- (5.2,1.15) node[midway,above,font=\footnotesize] {%s};' % (vtxt or tr(L, '輸送帶移動方向', 'motion of belt'))
    return b + END


Q.append(mc(T, 2,
    r'一條水平輸送帶以恆定速率向右移動。工人把一個箱子輕輕放在輸送帶上，箱子起初相對輸送帶向後滑，速率逐漸增加，如圖所示。在箱子達到輸送帶的速率之前，輸送帶對箱子的摩擦力是怎樣的？',
    r'A horizontal conveyor belt moves to the right at a constant speed. A worker gently places a box on it; at first the box slips backwards relative to the belt and its speed increases, as shown. Before the box reaches the speed of the belt, what is the friction of the belt on the box?',
    ('向右', 'to the right'), [('向左', 'to the left'), ('沒有摩擦力', 'there is no friction'), ('豎直向上', 'vertically upwards')],
    r'箱子向右加速，作用於箱子的水平合力必須向右，而唯一的水平力是摩擦力，所以摩擦力向右。摩擦力阻礙的是兩表面之間的相對滑動（箱子相對輸送帶向後滑），不一定與物體的運動方向相反。',
    r'The box accelerates to the right, so the horizontal net force on it must be to the right; friction is the only horizontal force, so it acts to the right. Friction opposes the relative slipping between the surfaces (the box slips backwards relative to the belt), not necessarily the motion of the object.',
    **figs(conveyor)))

m, Fs = 0.50, 12
Rc = Fs - m * G
Q.append(mc(T, 2,
    r'一名學生用一枝豎直的棒，以 12 N 的力把一個 $0.50$ kg 的木塊向上頂在天花板下，木塊保持靜止。天花板對木塊的正向反作用力是多少？%s' % GZ,
    r'A student uses a vertical rod to push a $0.50$ kg block up against a ceiling with a force of 12 N, and the block stays at rest. What is the normal reaction of the ceiling on the block?%s' % GE,
    ('%s，向下' % N(Rc), '%s downwards' % N(Rc)),
    [('%s，向下' % N(Fs + m * G), '%s downwards' % N(Fs + m * G)), ('12.0 N，向下', '12.0 N downwards'), ('%s，向上' % N(m * G), '%s upwards' % N(m * G))],
    r'木塊受三個力：棒的推力 12 N（向上）、重量 %s N（向下）、天花板的正向反作用力 $R$（向下）。平衡：$12=%s+R$，$R=%s$ N，向下。%s 把重量方向弄錯；12.0 N 漏了重量；%s 只是重量。' % (sf(m * G), sf(m * G), sf(Rc), N(Fs + m * G), N(m * G)),
    r'Three forces act on the block: the push of the rod 12 N (up), its weight %s N (down) and the normal reaction $R$ of the ceiling (down). Equilibrium: $12=%s+R$, so $R=%s$ N downwards. %s takes the weight in the wrong direction; 12.0 N leaves out the weight; %s is just the weight.' % (sf(m * G), sf(m * G), sf(Rc), N(Fs + m * G), N(m * G))))

c = fbd([('u', 0.6, '$R$'), ('d', 0.6, '$W$'), ('r', 0.8, '$T$')])
w = [fbd([('u', 0.6, '$R$'), ('d', 0.6, '$W$'), ('r', 0.8, '$T$', 0.12, 'above'), ('r', 1.1, '$F$', -0.12, 'below')]),
     fbd([('u', 0.6, '$R$'), ('d', 0.6, '$W$'), ('l', 0.8, '$T$')]),
     fbd([('u', 0.6, '$R$'), ('d', 0.6, '$W$'), ('r', 1.1, '$F$')])]


def twoblk(L):
    b = PIC + box(1.0, 0, 2.2, 0.8, 'Q') + r'\draw[thick] (2.2,0.4) -- (3.2,0.4);' + box(3.2, 0, 4.4, 0.8, 'P')
    b += r'\draw[->,very thick] (4.4,0.4) -- (5.6,0.4) node[midway,above] {$F$};'
    b += ground(0.4, 5.8) + surf(L, 3.1, -0.25)
    return b + END


Q.append(mcfig(T, 2,
    r'方塊 P 和 Q 以一條水平的輕繩連接，放在光滑水平面上。一個水平力 $F$ 拉 P，使兩方塊一起向右加速（見上圖）。下列哪一個是 Q 的隔離體圖？（$F$ 表示施於 P 的拉力）' + LEG,
    r'Blocks P and Q are joined by a light horizontal string on a smooth horizontal surface. A horizontal force $F$ pulls P so that both accelerate to the right (see the upper figure). Which is the free-body diagram of Q? ($F$ denotes the pull applied to P.)' + LEGE,
    c, w,
    lambda a, wl: r'$F$ 作用於 P，不是作用於 Q。Q 只受 $W$、$R$ 和繩的張力 $T$（向右，拉 Q 加速）：答案 %s。%s 把作用於 P 的 $F$ 也畫在 Q 上；%s 的張力方向錯了（繩把 Q 拉向 P，即向右）；%s 以 $F$ 代替了 $T$。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'$F$ acts on P, not on Q. Q is acted on only by $W$, $R$ and the tension $T$ of the string (to the right, accelerating Q): answer %s. %s also draws on Q the force $F$ that acts on P; %s has the tension in the wrong direction (the string pulls Q towards P, i.e. to the right); %s uses $F$ in place of $T$.' % (a, wl[0], wl[1], wl[2]),
    extra=lambda L: r'\begin{scope}[shift={(3.0,2.9)}]' + twoblk(L).replace(PIC, '').replace(END, '') + r'\end{scope}'))

c = fbd([('u', 1.0, '$T_1$'), ('d', 0.6, '$W_Y$', -0.18, 'left'), ('d', 0.6, '$T_2$', 0.18, 'right')])
w = [fbd([('u', 1.0, '$T_1$'), ('d', 0.6, '$W_Y$')]),
     fbd([('u', 1.0, '$T_1$', -0.18, 'left'), ('u', 0.6, '$T_2$', 0.18, 'right'), ('d', 0.6, '$W_Y$')]),
     fbd([('u', 1.0, '$T_1$'), ('d', 0.6, '$W_Y$', -0.18, 'left'), ('d', 0.6, '$W_X$', 0.18, 'right')])]
Q.append(mcfig(T, 2,
    r'物體 Y 以繩 1 掛在天花板下，物體 X 以繩 2 掛在 Y 下面，全部靜止。下列哪一個是 Y 的隔離體圖？（$T_1$、$T_2$：繩 1、繩 2 的張力；$W_X$、$W_Y$：X、Y 的重量）',
    r'Object Y hangs from the ceiling by string 1, and object X hangs below Y by string 2; everything is at rest. Which is the free-body diagram of Y? ($T_1$, $T_2$: tensions in strings 1 and 2; $W_X$, $W_Y$: weights of X and Y.)',
    c, w,
    lambda a, wl: r'Y 受繩 1 向上拉（$T_1$）、自身重量 $W_Y$，以及繩 2 向下拉（$T_2$）：答案 %s。%s 漏了繩 2 的拉力；%s 的 $T_2$ 方向錯了（繩 2 把 Y 拉向 X，即向下）；%s 的 $W_X$ 是地球對 X 的力，作用於 X，不是作用於 Y。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'Y is pulled up by string 1 ($T_1$), has its own weight $W_Y$, and is pulled down by string 2 ($T_2$): answer %s. %s misses the pull of string 2; %s has $T_2$ in the wrong direction (string 2 pulls Y towards X, i.e. down); in %s, $W_X$ is the Earth’s pull on X; it acts on X, not on Y.' % (a, wl[0], wl[1], wl[2]), top=1.85))

Q.append(mc(T, 2,
    r'一名顧客在水平地面上推着一架手推車向前加速。以下哪些力應出現在顧客的隔離體圖中？\\(1) 地面對顧客的腳的向前摩擦力\\(2) 手推車對顧客的手的向後推力\\(3) 顧客對手推車的向前推力',
    r'A shopper pushes a trolley forwards on level ground and they accelerate. Which of the following forces should appear in the free-body diagram of the shopper?\\(1) the forward friction of the ground on the shopper’s feet\\(2) the backward push of the trolley on the shopper’s hands\\(3) the forward push of the shopper on the trolley',
    st('12'), [st('1'), st('2'), st('123')],
    r'隔離體圖只畫「別的物體對顧客」的力：(1) 地面對顧客、(2) 手推車對顧客 ✓。(3) 是顧客對手推車的力，作用於手推車，應畫在手推車的隔離體圖上 ✗。（另外還有顧客的重量和地面的正向反作用力。）',
    r'A free-body diagram shows only forces “by other bodies on the shopper”: (1) by the ground and (2) by the trolley ✓. (3) is a force by the shopper on the trolley; it acts on the trolley and belongs in the trolley’s diagram ✗. (The shopper’s weight and the normal reaction also act.)'))

Q.append(mc(T, 2,
    r'起重機以鋼纜把一個貨箱豎直放下。貨箱正向下移動，而速率在減小。鋼纜的張力 $T$ 與貨箱的重量 $W$ 有甚麼關係？（空氣阻力不計）',
    r'A crane lowers a crate vertically with a cable. The crate is moving downwards and its speed is decreasing. What is the relation between the tension $T$ in the cable and the weight $W$ of the crate? (Air resistance is negligible.)',
    '$T>W$', ['$T=W$', '$T<W$', '$T=0$'],
    r'向下移動而減速，加速度向上，作用於貨箱的合力向上，所以 $T>W$。以為「向下移動便 $T<W$」是把速度方向當作合力方向；$T=W$ 只適用於勻速。',
    r'Moving down and slowing down means the acceleration is upwards, so the net force on the crate is upwards and $T>W$. Thinking “moving down means $T<W$” confuses the direction of the velocity with that of the net force; $T=W$ holds only at constant velocity.'))

Q.append(mc(T, 2,
    r'一名乘客站在火車車廂的水平地板上，沒有扶着任何東西。火車在水平路軌上向前加速，乘客相對車廂保持靜止。作用於乘客的力有哪些？（空氣阻力不計）',
    r'A passenger stands on the horizontal floor of a train carriage without holding anything. The train accelerates forwards on a level track and the passenger stays at rest relative to the carriage. Which forces act on the passenger? (Air resistance is negligible.)',
    ('重量、地板的正向反作用力、地板對腳的向前摩擦力', 'weight, normal reaction of the floor, forward friction of the floor on the feet'),
    [('重量、地板的正向反作用力', 'weight and normal reaction of the floor only'),
     ('重量、地板的正向反作用力、地板對腳的向後摩擦力', 'weight, normal reaction of the floor, backward friction of the floor on the feet'),
     ('重量、地板的正向反作用力、一個向後的「慣性力」', 'weight, normal reaction of the floor, a backward “force of inertia”')],
    r'乘客隨火車向前加速，必須受向前的合力；水平方向唯一能提供這個力的是地板對腳的摩擦力，所以摩擦力向前。只有 $W$ 和 $R$ 時乘客不會加速；慣性不是力，不畫在隔離體圖上。',
    r'The passenger accelerates forwards with the train, so there must be a forward net force on him; the only horizontal force is the friction of the floor on his feet, so it acts forwards. With only $W$ and $R$ he could not accelerate; inertia is not a force and never appears in a free-body diagram.'))

Q.append(mc(T, 3,
    r'木塊 A 放在木塊 B 上，B 放在粗糙水平地面上。一個水平向右的力 $F$ 拉 B，A 沒有在 B 上滑動，兩者一起向右加速。以下哪些陳述是正確的？\\(1) B 對 A 的摩擦力向右。\\(2) A 對 B 的摩擦力向左。\\(3) 地面對 B 的正向反作用力等於 B 的重量。',
    r'Block A rests on block B, which is on rough level ground. A horizontal force $F$ to the right pulls B; A does not slide on B and both accelerate to the right. Which of the following statements are correct?\\(1) The friction of B on A is to the right.\\(2) The friction of A on B is to the left.\\(3) The normal reaction of the ground on B equals the weight of B.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) A 向右加速，唯一的水平力是 B 對 A 的摩擦力，所以向右 ✓。(2) 第三定律：A 對 B 的摩擦力向左 ✓。(3) B 還受 A 向下的壓力，地面要同時支持 A 和 B，$R=W_A+W_B$ ✗。',
    r'(1) A accelerates to the right and the only horizontal force on it is the friction of B, so it is to the right ✓. (2) Third law: the friction of A on B is to the left ✓. (3) B is also pushed down by A, so the ground supports both: $R=W_A+W_B$ ✗.'))

Q.append(mc(T, 3,
    r'一名男孩站在地上的磅上，手中拿着一個啞鈴。他把啞鈴由靜止向上加速舉起。在啞鈴向上加速期間，磅的讀數與男孩和啞鈴的總重量比較，結果如何？',
    r'A boy stands on a scale on the floor holding a dumbbell. He raises the dumbbell from rest with an upward acceleration. While the dumbbell accelerates upwards, how does the reading of the scale compare with the total weight of the boy and the dumbbell?',
    ('大於總重量', 'greater than the total weight'),
    [('等於總重量', 'equal to the total weight'), ('小於總重量', 'less than the total weight'), ('等於男孩的重量', 'equal to the weight of the boy')],
    r'啞鈴向上加速：手對啞鈴的力 $>$ 啞鈴的重量；根據第三定律，啞鈴以同樣大的力向下壓手。男孩靜止：$R=W_{\text{男孩}}+$（啞鈴壓手的力）$>W_{\text{男孩}}+W_{\text{啞鈴}}$。所以讀數大於總重量。',
    r'The dumbbell accelerates upwards, so the push of the hand on it exceeds its weight; by the third law the dumbbell pushes down on the hand with this larger force. The boy is at rest: $R=W_{\text{boy}}+$(push of dumbbell on hand)$>W_{\text{boy}}+W_{\text{dumbbell}}$. So the reading exceeds the total weight.'))

md, L_, Tp = 1.5, 30, 7.0
Wd = float(sf(md * G))   # 題目及圖中標示的重量（14.7 N）
a = (L_ - Wd - Tp) / md
Q.append(mc(T, 3,
    r'一部 $1.5$ kg 的無人機以一條豎直的繩吊着一個包裹向上加速。下圖是無人機在某一刻的隔離體圖：螺旋槳的升力 30 N、重量 %s N 及繩的拉力 $7.0$ N。無人機在這一刻的加速度是多少？' % sf(Wd),
    r'A $1.5$ kg drone carries a package on a vertical string and accelerates upwards. The figure shows the free-body diagram of the drone at a certain instant: lift of the propellers 30 N, weight %s N and pull of the string $7.0$ N. What is the acceleration of the drone at that instant?' % sf(Wd),
    acc(a), [acc((L_ - Wd) / md), acc((L_ - Tp) / md), acc(L_ / md)],
    r'合力 $=30-%s-7.0=%s$ N（向上），$a=\dfrac{%s}{1.5}=%s$ %s。%s 漏了繩向下的拉力；%s 漏了重量；%s 兩樣都漏了。' % (sf(Wd), sf(L_ - Wd - Tp), sf(L_ - Wd - Tp), sf(a), A2, acc((L_ - Wd) / md), acc((L_ - Tp) / md), acc(L_ / md)),
    r'Net force $=30-%s-7.0=%s$ N (upwards), so $a=\dfrac{%s}{1.5}=%s$ %s. %s leaves out the downward pull of the string; %s leaves out the weight; %s leaves out both.' % (sf(Wd), sf(L_ - Wd - Tp), sf(L_ - Wd - Tp), sf(a), A2, acc((L_ - Wd) / md), acc((L_ - Tp) / md), acc(L_ / md)),
    fig=PIC + fbd([('u', 1.2, '30 N'), ('d', 0.8, '%s N' % sf(Wd), -0.3, 'left'), ('d', 0.45, '7.0 N', 0.3, 'right')], w=1.0, h=0.6) + END))

# =====================================================================
#                       隔離體圖  SQ（10）
# =====================================================================


def springbag(L, lab):
    b = PIC + ceiling(-0.6, 0.6, 3.6) + r'\draw[thick] (0,3.6) -- (0,3.35);'
    b += r'\draw[thick,fill=white] (-0.2,2.25) rectangle (0.2,3.35);'
    for yy in (3.1, 2.9, 2.7, 2.5):
        b += r'\draw (-0.12,%.2f) -- (0.12,%.2f);' % (yy, yy)
    b += r'\node[right,font=\footnotesize] at (0.25,2.8) {%s};' % tr(L, '彈簧秤', 'spring balance')
    b += r'\draw[thick] (0,2.25) -- (0,1.75);'
    b += r'\filldraw[fill=gray!20,draw=black,thick] (-0.5,0.3) .. controls (-0.6,1.2) and (-0.3,1.7) .. (0,1.75) .. controls (0.3,1.7) and (0.6,1.2) .. (0.5,0.3) -- cycle;'
    b += r'\node at (0,0.9) {%s};' % lab
    return b + END


m, a = 5.0, 2.0
Q.append(sq(T, 1,
    r'一名店員用彈簧秤吊着一袋 $5.0$ kg 的米，如圖所示。%s' % GZ,
    r'A shopkeeper hangs a $5.0$ kg bag of rice from a spring balance, as shown.%s' % GE,
    [P(1, 2, r'米袋靜止時，畫出它的隔離體圖。', r'Draw the free-body diagram of the bag when it is at rest.',
       r'彈簧秤的拉力 $T$ 向上、重量 $W$ 向下，長度相同 \quad 1', r'Pull of the balance $T$ upwards and weight $W$ downwards, equal lengths \quad 1', '1'),
     P(1, 1, r'米袋靜止時，彈簧秤的讀數是多少？', r'What is the reading of the spring balance when the bag is at rest?',
       r'$T=W=5.0\times9.81=%s$ N \quad 1A' % sf(m * G), r'$T=W=5.0\times9.81=%s$ N \quad 1A' % sf(m * G), '1A'),
     P(2, 2, r'店員把彈簧秤以 $2.0$ %s 豎直向上加速提起。求彈簧秤此時的讀數。' % A2, r'The shopkeeper lifts the balance with an upward acceleration of $2.0$ %s. Find the reading of the balance now.' % A2,
       r'$T-5.0\times9.81=5.0\times2.0$ \quad 1M\\$T=%s$ N \quad 1A' % sf(m * (G + a)), r'$T-5.0\times9.81=5.0\times2.0$ \quad 1M\\$T=%s$ N \quad 1A' % sf(m * (G + a)), '1M+1A')],
    **figs(springbag, '5.0 kg')))

m, F, f = 12, 30, 18
a = (F - f) / m
Q.append(sq(T, 1,
    r'一名旅客用一條水平的帶以 30 N 的力拉一個 12 kg 的行李箱，行李箱在機場的水平地面上向右加速，如圖所示。地面對行李箱的摩擦力為 18 N。%s' % GZ,
    r'A traveller pulls a 12 kg suitcase with a horizontal strap with a force of 30 N, and the suitcase accelerates to the right on the level floor of an airport, as shown. The friction of the floor on the suitcase is 18 N.%s' % GE,
    [P(2, 3, r'畫出行李箱的隔離體圖。' + FBDZ, r'Draw the free-body diagram of the suitcase.' + FBDE,
       r'$W$ 向下及 $R$ 向上 \quad 1\\拉力 30 N 向右（較長）及摩擦力 18 N 向左 \quad 1', r'$W$ down and $R$ up \quad 1\\Pull 30 N to the right (longer) and friction 18 N to the left \quad 1', '1+1'),
     P(2, 2, r'求行李箱的加速度。', r'Find the acceleration of the suitcase.',
       r'$30-18=12a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), r'$30-18=12a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(1, 1, r'求地面對行李箱的正向反作用力。', r'Find the normal reaction of the floor on the suitcase.',
       r'$R=12\times9.81=%s$ N \quad 1A' % sf(m * G), r'$R=12\times9.81=%s$ N \quad 1A' % sf(m * G), '1A')],
    **figs(row, ['12 kg'], [1.6], force='30 N', fside='right', rough=True)))


def wrongball(L):
    b = PIC + fbd([('u', 0.9, '$F$'), ('d', 0.9, '$W$', -0.15), ('d', 0.55, '$D$', 0.18, 'right')], w=0.7, h=0.55)
    b += r'\draw[->,thin] (1.3,-0.4) -- (1.3,0.5) node[right,font=\footnotesize] {%s};' % tr(L, '運動方向', 'direction of motion')
    return b + END


m, D = 0.15, 0.20
a = (m * G + D) / m
Q.append(sq(T, 1,
    r'一個 $0.15$ kg 的球被豎直向上拋出。球離手後仍在上升時，一名同學畫了下圖作為球的隔離體圖：$W$ 為重量，$D$ 為空氣阻力，$F$ 為「拋球的力」。%s' % GZ,
    r'A $0.15$ kg ball is thrown vertically upwards. While the ball is still rising after leaving the hand, a classmate draws the diagram below as its free-body diagram: $W$ is the weight, $D$ is air resistance and $F$ is the “force of the throw”.%s' % GE,
    [P(2, 2, r'指出圖中哪一個力不應出現，並解釋原因。', r'State which force should not appear in the diagram and explain why.',
       r'$F$ \quad 1\\球離手後，手已不再接觸球，沒有物體施加這個力；球繼續上升是因為慣性。 \quad 1',
       r'$F$ \quad 1\\After leaving the hand nothing is in contact with the ball to exert this force; the ball keeps rising because of its inertia. \quad 1', '1+1'),
     P(1, 1, r'寫出正確隔離體圖中的力及其方向。', r'State the forces, with their directions, in the correct free-body diagram.',
       r'只有 $W$（向下）及 $D$（向下，與運動方向相反） \quad 1', r'Only $W$ (downwards) and $D$ (downwards, opposite to the motion) \quad 1', '1'),
     P(2, 2, r'若空氣阻力為 $0.20$ N，求球在該刻的加速度。', r'If the air resistance is $0.20$ N, find the acceleration of the ball at that instant.',
       r'$0.15\times9.81+0.20=0.15a$ \quad 1M\\$a=%s$ %s，向下 \quad 1A' % (sf(a), A2), r'$0.15\times9.81+0.20=0.15a$ \quad 1M\\$a=%s$ %s downwards \quad 1A' % (sf(a), A2), '1M+1A')],
    **figs(wrongball)))

m, F, Da, Dr = 220, 900, 250, 100
a = (F - Da - Dr) / m
Q.append(sq(T, 2,
    r'一部電單車連騎士的總質量為 220 kg，在水平直路上加速。路面對後輪的向前推動力為 900 N，空氣阻力為 250 N，路面對車輪的滾動阻力為 100 N。%s' % GZ,
    r'A motorcycle with its rider has a total mass of 220 kg and accelerates on a straight level road. The forward driving force of the road on the rear wheel is 900 N, the air resistance is 250 N and the rolling resistance of the road on the wheels is 100 N.%s' % GE,
    [P(2, 3, r'畫出電單車（連騎士）的隔離體圖，標示所有力。' + FBDZ, r'Draw the free-body diagram of the motorcycle (with rider), labelling all the forces.' + FBDE,
       r'重量向下、正向反作用力向上 \quad 1\\推動力 900 N 向前；空氣阻力 250 N 及滾動阻力 100 N 向後 \quad 1',
       r'Weight down, normal reaction up \quad 1\\Driving force 900 N forwards; air resistance 250 N and rolling resistance 100 N backwards \quad 1', '1+1'),
     P(2, 2, r'求電單車的加速度。', r'Find the acceleration of the motorcycle.',
       r'$900-250-100=220a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), r'$900-250-100=220a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(2, 3, r'推動力保持不變。在較高速率時，空氣阻力增至 800 N（滾動阻力不變）。描述電單車此時的運動，並解釋。', r'The driving force stays the same. At a higher speed the air resistance rises to 800 N (rolling resistance unchanged). Describe and explain the motion of the motorcycle then.',
       r'合力 $=900-800-100=0$ \quad 1\\電單車以恆定速度（勻速）行駛，不再加速 \quad 1', r'Net force $=900-800-100=0$ \quad 1\\The motorcycle moves at a constant velocity and no longer accelerates \quad 1', '1+1')]))

m, a, vb = 8.0, 1.5, 1.2
f = m * a
Q.append(sq(T, 2,
    r'一條水平輸送帶以 $1.2$ %s 的恆定速率向右移動。工人把一個 $8.0$ kg 的箱子由靜止放在輸送帶上，箱子起初在輸送帶上滑動，並以 $1.5$ %s 向右加速，直至與輸送帶的速率相同，如圖所示。%s' % (MS, A2, GZ),
    r'A horizontal conveyor belt moves to the right at a constant speed of $1.2$ %s. A worker places an $8.0$ kg box at rest on the belt. At first the box slips on the belt and accelerates to the right at $1.5$ %s until it reaches the speed of the belt, as shown.%s' % (MS, A2, GE),
    [P(2, 3, r'畫出箱子在加速期間的隔離體圖。' + FBDZ, r'Draw the free-body diagram of the box while it is accelerating.' + FBDE,
       r'$W$ 向下、$R$ 向上 \quad 1\\輸送帶對箱子的摩擦力向右 \quad 1', r'$W$ down, $R$ up \quad 1\\Friction of the belt on the box to the right \quad 1', '1+1'),
     P(2, 2, r'求輸送帶對箱子的摩擦力。', r'Find the friction of the belt on the box.',
       r'$f=ma=8.0\times1.5$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 2), r'$f=ma=8.0\times1.5$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 2), '1M+1A'),
     P(1, 1, r'求箱子達到輸送帶速率所需的時間。', r'Find the time taken for the box to reach the speed of the belt.',
       r'$t=\dfrac{1.2}{1.5}=%s$ s \quad 1A' % sf(vb / a, 2), r'$t=\dfrac{1.2}{1.5}=%s$ s \quad 1A' % sf(vb / a, 2), '1A'),
     P(1, 2, r'箱子隨輸送帶勻速移動後，輸送帶對箱子的摩擦力是多少？解釋你的答案。', r'Once the box moves with the belt at constant speed, what is the friction of the belt on the box? Explain.',
       r'零：箱子以勻速運動，合力為零，而水平方向沒有其他力。 \quad 1', r'Zero: the box moves at constant velocity, so the net force is zero and there is no other horizontal force. \quad 1', '1')],
    **figs(conveyor)))

m, Fm, mn = 0.040, 2.0, 0.010
Q.append(sq(T, 2,
    r'一塊 $0.040$ kg 的磁石貼吸在豎直的鋼製雪櫃門上，保持靜止，如圖所示。門對磁石貼的磁力為 $2.0$ N（水平，指向門）。%s' % GZ,
    r'A $0.040$ kg fridge magnet sticks to a vertical steel fridge door and stays at rest, as shown. The magnetic attraction of the door on the magnet is $2.0$ N (horizontal, towards the door).%s' % GE,
    [P(2, 3, r'畫出磁石貼的隔離體圖。' + FBDZ, r'Draw the free-body diagram of the magnet.' + FBDE,
       r'重量向下、摩擦力向上 \quad 1\\磁力指向門、正向反作用力背離門 \quad 1', r'Weight down, friction up \quad 1\\Magnetic attraction towards the door, normal reaction away from the door \quad 1', '1+1'),
     P(1, 1, r'求門對磁石貼的摩擦力。', r'Find the friction of the door on the magnet.',
       r'$f=0.040\times9.81=%s$ N，向上 \quad 1A' % sf(m * G), r'$f=0.040\times9.81=%s$ N upwards \quad 1A' % sf(m * G), '1A'),
     P(1, 1, r'求門對磁石貼的正向反作用力。', r'Find the normal reaction of the door on the magnet.',
       r'水平方向平衡：$R=2.0$ N，背離門 \quad 1A', r'Horizontal equilibrium: $R=2.0$ N, away from the door \quad 1A', '1A'),
     P(1, 1, r'磁石貼另外夾着一張 $0.010$ kg 的紙條（紙條沒有接觸雪櫃門），整體仍然靜止。求此時門對磁石貼的摩擦力。', r'The magnet now also holds a $0.010$ kg note (the note does not touch the door), and everything stays at rest. Find the friction of the door on the magnet now.',
       r'$f=(0.040+0.010)\times9.81=%s$ N \quad 1A' % sf((m + mn) * G), r'$f=(0.040+0.010)\times9.81=%s$ N \quad 1A' % sf((m + mn) * G), '1A')],
    **figs(fridge)))


def gondola(L):
    b = PIC + ceiling(-0.2, 3.4, 4.4)
    b += r'\draw[thick] (0.3,4.4) -- (0.3,1.2) (2.9,4.4) -- (2.9,1.2);'
    b += r'\node[left,font=\footnotesize] at (0.25,3.2) {%s};' % tr(L, '鋼纜 1', 'cable 1')
    b += r'\node[right,font=\footnotesize] at (2.95,3.2) {%s};' % tr(L, '鋼纜 2', 'cable 2')
    b += r'\draw[thick] (0.3,1.2) -- (2.9,1.2);'
    b += r'\filldraw[fill=gray!20,draw=black,thick] (0.3,0) rectangle (2.9,0.6);'
    b += r'\draw[thick] (0.3,0.6) -- (0.3,1.2) (2.9,0.6) -- (2.9,1.2);'
    b += stick(1.6, 0.6, h=1.5)
    b += r'\node[below,font=\footnotesize] at (1.6,-0.05) {%s};' % tr(L, '吊船', 'gondola')
    return b + END


mg_, mw_, a = 150, 70, 0.40
Tr0 = (mg_ + mw_) * G / 2
Pw = mw_ * (G + a)
Tr1 = (mg_ + mw_) * (G + a) / 2
Q.append(sq(T, 2,
    r'一個 150 kg 的清潔吊船由兩條豎直的鋼纜吊着，一名 70 kg 的工人站在吊船的地板上，如圖所示。%s' % GZ,
    r'A 150 kg window-cleaning gondola is held by two vertical cables, and a 70 kg worker stands on its floor, as shown.%s' % GE,
    [P(2, 3, r'畫出吊船（不包括工人）的隔離體圖。' + FBDZ, r'Draw the free-body diagram of the gondola (not including the worker).' + FBDE,
       r'兩條鋼纜的張力 $T_1$、$T_2$ 向上；吊船的重量向下 \quad 1\\工人對吊船地板的壓力向下 \quad 1', r'Tensions $T_1$ and $T_2$ of the cables upwards; weight of the gondola downwards \quad 1\\Push of the worker on the floor downwards \quad 1', '1+1'),
     P(2, 2, r'吊船靜止時，求每條鋼纜的張力（兩條鋼纜的張力相同）。', r'When the gondola is at rest, find the tension in each cable (the two tensions are equal).',
       r'$2T=(150+70)\times9.81$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tr0), r'$2T=(150+70)\times9.81$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tr0), '1M+1A'),
     P(3, 3, r'吊船以 $0.40$ %s 向上加速。求 (i) 工人對吊船地板的壓力；(ii) 每條鋼纜的張力。' % A2, r'The gondola accelerates upwards at $0.40$ %s. Find (i) the push of the worker on the floor; (ii) the tension in each cable.' % A2,
       r'(i) 對工人：$R-70\times9.81=70\times0.40$，$R=%s$ N；工人以同樣大小的力壓地板 \quad 1M+1A\\(ii) $2T-220\times9.81=220\times0.40$，$T=%s$ N \quad 1A' % (sf(Pw), sf(Tr1)),
       r'(i) For the worker: $R-70\times9.81=70\times0.40$, $R=%s$ N; he pushes the floor with a force of the same size \quad 1M+1A\\(ii) $2T-220\times9.81=220\times0.40$, $T=%s$ N \quad 1A' % (sf(Pw), sf(Tr1)), '1M+1A+1A')],
    **figs(gondola)))
ok(2 * Tr1 - mg_ * G - Pw, mg_ * a)


def sledchild(L):
    b = PIC
    b += r'\filldraw[fill=gray!20,draw=black,thick] (0.6,0.25) rectangle (3.2,0.55);'
    b += r'\draw[thick] (0.5,0.05) -- (3.3,0.05) .. controls (3.6,0.05) and (3.7,0.2) .. (3.6,0.4);'
    b += r'\draw[thick] (1.0,0.05) -- (1.0,0.25) (2.8,0.05) -- (2.8,0.25);'
    b += stick(1.9, 0.55, h=1.2, legs=(0.45, 0.6))
    b += r'\draw[thick] (3.2,0.4) -- (4.6,0.4);'
    b += r'\draw[->,very thick] (4.6,0.4) -- (5.6,0.4) node[midway,above] {$T$};'
    b += r'\draw[thick] (0,0) -- (6.0,0);'
    b += r'\node[below,font=\footnotesize] at (3.0,-0.05) {%s};' % tr(L, '水平雪地', 'level snow')
    return b + END


mc_, ms_, a, fs_ = 20, 5.0, 0.80, 30
fc = mc_ * a
Tq = fs_ + fc + ms_ * a
ok(Tq - fs_, (mc_ + ms_) * a)
Q.append(sq(T, 2,
    r'一名 20 kg 的小孩坐在一架 $5.0$ kg 的雪橇上。一條水平的繩拉雪橇，雪橇和小孩一起以 $0.80$ %s 向前加速，小孩沒有在雪橇上滑動，如圖所示。雪地對雪橇的摩擦力為 30 N。' % A2,
    r'A 20 kg child sits on a $5.0$ kg sledge. A horizontal rope pulls the sledge, and the sledge and child accelerate forwards together at $0.80$ %s; the child does not slide on the sledge, as shown. The friction of the snow on the sledge is 30 N.' % A2,
    [P(2, 3, r'畫出小孩的隔離體圖。' + FBDZ, r'Draw the free-body diagram of the child.' + FBDE,
       r'重量向下、雪橇對小孩的正向反作用力向上 \quad 1\\雪橇對小孩的摩擦力向前 \quad 1', r'Weight down, normal reaction of the sledge on the child up \quad 1\\Friction of the sledge on the child forwards \quad 1', '1+1'),
     P(1, 1, r'求雪橇對小孩的摩擦力。', r'Find the friction of the sledge on the child.', r'$f=20\times0.80=%s$ N \quad 1A' % sf(fc, 2), r'$f=20\times0.80=%s$ N \quad 1A' % sf(fc, 2), '1A'),
     P(2, 3, r'列出作用於雪橇的所有水平力，並寫出它們的方向。', r'List all the horizontal forces acting on the sledge, giving their directions.',
       r'繩的拉力 $T$ 向前；雪地的摩擦力 30 N 向後 \quad 1\\小孩對雪橇的摩擦力 %s N 向後（第三定律） \quad 1' % sf(fc, 2), r'Pull $T$ of the rope forwards; friction of the snow 30 N backwards \quad 1\\Friction of the child on the sledge %s N backwards (third law) \quad 1' % sf(fc, 2), '1+1'),
     P(2, 2, r'求繩的拉力 $T$。', r'Find the pull $T$ of the rope.',
       r'對雪橇：$T-30-%s=5.0\times0.80$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(fc, 2), sf(Tq, 2)), r'For the sledge: $T-30-%s=5.0\times0.80$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(fc, 2), sf(Tq, 2)), '1M+1A')],
    **figs(sledchild)))

def tiedstack(L):
    b = PIC + wall(0.0, 0.0, 2.2, side='left')
    b += box(1.2, 0, 5.2, 0.8, 'B') + box(2.6, 0.8, 3.8, 1.6, 'A', 'gray!35')
    b += r'\draw[thick] (0.0,1.2) -- (2.6,1.2); \node[above,font=\footnotesize] at (1.3,1.2) {%s};' % tr(L, '水平繩', 'horizontal string')
    b += r'\draw[->,very thick] (5.2,0.4) -- (6.5,0.4) node[midway,above] {$F$};'
    b += ground(0.0, 6.7)
    b += r'\node[below,font=\footnotesize] at (3.2,-0.25) {%s};' % tr(L, '粗糙水平地面', 'rough level floor')
    return b + END


mA, mB, fAB, fG, F2 = 2.0, 4.0, 6.0, 18.0, 36.0
F1 = fAB + fG
aB = (F2 - F1) / mB
Q.append(sq(T, 3,
    r'木塊 A（$2.0$ kg）放在木塊 B（$4.0$ kg）上，A 以一條水平的繩繫在左方的牆上，B 放在粗糙水平地面上。一個水平力 $F$ 把 B 向右拉，B 在 A 下面向右滑動，A 保持靜止，如圖所示。B 對 A 的摩擦力為 $6.0$ N，地面對 B 的摩擦力為 18 N（兩者均恆定）。',
    r'Block A ($2.0$ kg) rests on block B ($4.0$ kg). A is tied to the wall on the left by a horizontal string, and B is on a rough level floor. A horizontal force $F$ pulls B to the right so that B slides to the right under A while A stays at rest, as shown. The friction of B on A is $6.0$ N and the friction of the floor on B is 18 N (both constant).',
    [P(2, 3, r'畫出 A 的隔離體圖，並求繩的張力。' + FBDZ, r'Draw the free-body diagram of A and find the tension in the string.' + FBDE,
       r'$W_A$ 向下、B 對 A 的正向反作用力向上；B 對 A 的摩擦力向右、繩的張力向左 \quad 1\\A 靜止：$T=6.0$ N \quad 1A',
       r'$W_A$ down, normal reaction of B on A up; friction of B on A to the right, tension to the left \quad 1\\A is at rest: $T=6.0$ N \quad 1A', '1+1A'),
     P(2, 3, r'列出作用於 B 的所有水平力及其方向。', r'List all the horizontal forces acting on B, with their directions.',
       r'$F$ 向右；地面的摩擦力 18 N 向左 \quad 1\\A 對 B 的摩擦力 $6.0$ N 向左（第三定律） \quad 1',
       r'$F$ to the right; friction of the floor 18 N to the left \quad 1\\Friction of A on B $6.0$ N to the left (third law) \quad 1', '1+1'),
     P(1, 1, r'若 B 以勻速移動，求 $F$。', r'If B moves at constant velocity, find $F$.',
       r'$F=6.0+18=%s$ N \quad 1A' % sf(F1, 2), r'$F=6.0+18=%s$ N \quad 1A' % sf(F1, 2), '1A'),
     P(2, 2, r'若 $F$ 增至 36 N（A 仍以繩繫着），求 B 的加速度。', r'If $F$ is increased to 36 N (A still tied), find the acceleration of B.',
       r'$36-6.0-18=4.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(aB, 2), A2), r'$36-6.0-18=4.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(aB, 2), A2), '1M+1A')],
    **figs(tiedstack)))


def truckcrate(L):
    b = PIC
    b += r'\filldraw[fill=gray!10,draw=black,thick] (0,0.4) rectangle (4.2,0.7);'
    b += r'\filldraw[fill=gray!25,draw=black,thick] (4.2,0.4) -- (4.2,2.0) -- (5.2,2.0) -- (5.7,1.2) -- (5.7,0.4) -- cycle;'
    b += r'\draw[thick,fill=white] (0.8,0.25) circle (0.25) (3.3,0.25) circle (0.25) (5.0,0.25) circle (0.25);'
    b += box(1.6, 0.7, 2.6, 1.5, tr(L, '貨箱', 'crate'), 'gray!30')
    b += r'\draw[thick] (-0.3,0) -- (6.2,0);'
    b += r'\draw[->,thick] (4.6,2.4) -- (5.8,2.4) node[midway,above,font=\footnotesize] {%s};' % tr(L, '運動方向', 'direction of motion')
    return b + END


m, d1, fmax, d2 = 60, 1.5, 240, 5.0
Q.append(sq(T, 3,
    r'一個 60 kg 的貨箱放在貨車粗糙的水平載貨台上，貨車正向前行駛，如圖所示。司機剎車，貨車以 $1.5$ %s 減速，貨箱沒有相對載貨台滑動。載貨台對貨箱的最大靜摩擦力為 240 N。' % A2,
    r'A 60 kg crate rests on the rough horizontal deck of a lorry, which is moving forwards, as shown. The driver brakes and the lorry decelerates at $1.5$ %s; the crate does not slide on the deck. The maximum static friction of the deck on the crate is 240 N.' % A2,
    [P(2, 3, r'畫出剎車期間貨箱的隔離體圖。' + FBDZ, r'Draw the free-body diagram of the crate during braking.' + FBDE,
       r'$W$ 向下、$R$ 向上 \quad 1\\載貨台對貨箱的摩擦力向後 \quad 1', r'$W$ down, $R$ up \quad 1\\Friction of the deck on the crate backwards \quad 1', '1+1'),
     P(1, 1, r'求載貨台對貨箱的摩擦力。', r'Find the friction of the deck on the crate.', r'$f=60\times1.5=%s$ N \quad 1A' % sf(m * d1, 2), r'$f=60\times1.5=%s$ N \quad 1A' % sf(m * d1, 2), '1A'),
     P(1, 1, r'貨箱不滑動時，貨車的最大減速度是多少？', r'What is the maximum deceleration of the lorry for which the crate does not slide?', r'$a=\dfrac{240}{60}=%s$ %s \quad 1A' % (sf(fmax / m, 2), A2), r'$a=\dfrac{240}{60}=%s$ %s \quad 1A' % (sf(fmax / m, 2), A2), '1A'),
     P(2, 3, r'若貨車以 $5.0$ %s 減速，貨箱相對貨車會怎樣？用牛頓第一定律加以解釋。' % A2, r'If the lorry decelerates at $5.0$ %s, what happens to the crate relative to the lorry? Explain with Newton’s first law.' % A2,
       r'摩擦力最多只能令貨箱以 $4.0$ %s 減速，不足以令它與貨車一起停下 \quad 1\\貨箱由於慣性傾向保持原來的速度，所以相對貨車向前滑 \quad 1' % A2,
       r'Friction can decelerate the crate at most at $4.0$ %s, not enough to keep up with the lorry \quad 1\\Because of inertia the crate tends to keep its velocity, so it slides forwards relative to the lorry \quad 1' % A2, '1+1')],
    **figs(truckcrate)))

# =====================================================================
#                       隔離體圖  S（6）
# =====================================================================
Q.append(s(T, 1, 2, 3, r'一盞 $0.60$ kg 的燈以繩 1 掛在天花板下，一個 $0.20$ kg 的裝飾以繩 2 掛在燈下，全部靜止。求繩 1 的張力。%s' % GZ,
   r'A $0.60$ kg lamp hangs from the ceiling by string 1, and a $0.20$ kg ornament hangs below the lamp by string 2; everything is at rest. Find the tension in string 1.%s' % GE,
   r'把燈和裝飾當作一個物體：$T_1=(0.60+0.20)g$ \quad 1M\\$T_1=%s$ N \quad 1A' % sf(0.8 * G), r'Treat the lamp and ornament as one object: $T_1=(0.60+0.20)g$ \quad 1M\\$T_1=%s$ N \quad 1A' % sf(0.8 * G)))
Q.append(s(T, 1, 2, 3, r'一名學生以 150 N 的水平力推一個放在水平地面上的 40 kg 衣櫃，衣櫃沒有移動。求地面對衣櫃的摩擦力及正向反作用力。%s' % GZ,
   r'A student pushes a 40 kg wardrobe on level ground with a horizontal force of 150 N, but the wardrobe does not move. Find the friction and the normal reaction of the ground on the wardrobe.%s' % GE,
   r'摩擦力 $=150$ N，方向與推力相反 \quad 1A\\$R=40\times9.81=%s$ N \quad 1A' % sf(40 * G), r'Friction $=150$ N, opposite to the push \quad 1A\\$R=40\times9.81=%s$ N \quad 1A' % sf(40 * G)))
Q.append(s(T, 2, 2, 3, r'一名 35 kg 的男孩靜止坐在一個 $2.0$ kg 的鞦韆座位上，座位由兩條豎直的繩吊着，兩條繩的張力相同。求每條繩的張力。%s' % GZ,
   r'A 35 kg boy sits at rest on a $2.0$ kg swing seat hanging from two vertical ropes with equal tensions. Find the tension in each rope.%s' % GE,
   r'$2T=(35+2.0)\times9.81$ \quad 1M\\$T=%s$ N \quad 1A' % sf(37 * G / 2), r'$2T=(35+2.0)\times9.81$ \quad 1M\\$T=%s$ N \quad 1A' % sf(37 * G / 2)))
Q.append(s(T, 2, 2, 3, r'一部 900 kg 的汽車在水平路面上剎車，減速度為 $3.0$ %s。汽車所受的空氣阻力為 300 N。求路面對汽車的剎車摩擦力。' % A2,
   r'A 900 kg car brakes on a level road with a deceleration of $3.0$ %s. The air resistance on the car is 300 N. Find the braking friction of the road on the car.' % A2,
   r'$f+300=900\times3.0$ \quad 1M\\$f=%s$ N \quad 1A' % sf(900 * 3 - 300, 2), r'$f+300=900\times3.0$ \quad 1M\\$f=%s$ N \quad 1A' % sf(900 * 3 - 300, 2)))
m, d = 500, 0.80
Q.append(s(T, 2, 3, 4, r'起重機以鋼纜把一個 500 kg 的貨箱豎直放下。貨箱正向下移動，並以 $0.80$ %s 減速。求鋼纜的張力。%s' % (A2, GZ),
   r'A crane lowers a 500 kg crate vertically with a cable. The crate is moving downwards and decelerating at $0.80$ %s. Find the tension in the cable.%s' % (A2, GE),
   r'向下減速，加速度向上 \quad 1M\\$T-500\times9.81=500\times0.80$ \quad 1M\\$T=%s$ N \quad 1A' % sf(m * (G + d)),
   r'Moving down and slowing down: acceleration upwards \quad 1M\\$T-500\times9.81=500\times0.80$ \quad 1M\\$T=%s$ N \quad 1A' % sf(m * (G + d))))
m, a = 4.0, 0.50
Q.append(s(T, 3, 3, 4, r'一隻 $4.0$ kg 的猴子沿一條掛在樹枝上的豎直輕繩向上爬，並以 $0.50$ %s 向上加速。求繩對猴子的力，並寫出猴子對繩的力的大小和方向。%s' % (A2, GZ),
   r'A $4.0$ kg monkey climbs up a light vertical rope hanging from a branch, accelerating upwards at $0.50$ %s. Find the force of the rope on the monkey, and state the size and direction of the force of the monkey on the rope.%s' % (A2, GE),
   r'$F-4.0\times9.81=4.0\times0.50$ \quad 1M\\$F=%s$ N，向上 \quad 1A\\猴子以 %s N 向下拉繩（第三定律） \quad 1A' % (sf(m * (G + a)), sf(m * (G + a))),
   r'$F-4.0\times9.81=4.0\times0.50$ \quad 1M\\$F=%s$ N upwards \quad 1A\\The monkey pulls the rope downwards with %s N (third law) \quad 1A' % (sf(m * (G + a)), sf(m * (G + a)))))


# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
            assert q['answer'] in 'ABCD'
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('n2', 'MC'): 17, ('n2', 'SQ'): 10, ('n2', 'S'): 7,
                           ('n3', 'MC'): 17, ('n3', 'SQ'): 10, ('n3', 'S'): 7,
                           ('fbd', 'MC'): 16, ('fbd', 'SQ'): 10, ('fbd', 'S'): 6}), cnt
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 27 <= d[1] <= 33 and 47 <= d[2] <= 53 and 17 <= d[3] <= 23, d
    return d, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_STATS = _selfcheck()

if __name__ == '__main__':
    print(_STATS)
    print('fig:', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q or any('fig' in p or 'fig_zh' in p for p in q.get('parts', []))))
