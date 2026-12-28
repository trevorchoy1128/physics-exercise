# B10 新題 批次 B10-b5：以失重概念及解釋題為主，配合 g 的計算
import math
import random
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計及燈泡）

TOPICS = {
    'weightless': {'zh': '失重', 'en': 'Weightlessness'},
    'field': {'zh': '引力場強度', 'en': 'Gravitational field strength'},
}

G, ME, RE, g0 = 6.67e-11, 5.97e24, 6.37e6, 9.81
GM = G * ME


def gh(h):
    return GM / (RE + h) ** 2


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
    """科學記數 a\\times10^{b}（不含 $），尾數四捨五入。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


CZ = r'已知萬有引力常數 $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$，地球質量為 $5.97\times10^{24}$ kg，地球半徑為 $6.37\times10^{6}$ m。'
CE = r'Given: gravitational constant $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$, mass of the Earth $=5.97\times10^{24}$ kg, radius of the Earth $=6.37\times10^{6}$ m.'
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r' (Take $g=9.81$ m s$^{-2}$.)'

# ---------------- 圖 ----------------
LAB = {
    'zh': {'earth': '地球', 'iss': '太空站', 'sat': '衛星', 'lift': '升降機', 'scale': '體重計', 'spring': '彈簧秤',
           'water': '水', 'hole': '小孔', 'phase': '失重階段', 'car': '汽車', 'tower': '落塔', 'ground': '地面',
           'moon': '月球', 'grav': '引力', 'cap': '艙', 'seat': '座位'},
    'en': {'earth': 'Earth', 'iss': 'space station', 'sat': 'satellite', 'lift': 'lift', 'scale': 'bathroom scale',
           'spring': 'spring balance', 'water': 'water', 'hole': 'small hole', 'phase': 'weightless phase', 'car': 'car',
           'tower': 'drop tower', 'ground': 'ground', 'moon': 'Moon', 'grav': 'gravity', 'cap': 'capsule', 'seat': 'seat'},
}
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
ARR = r'-{Stealth[length=2.4mm]}'
DARR = r'{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}'


def orbit(L, sat='iss', Rlab='$R$', hlab='$h$', force=False):
    t = LAB[L]
    b = PIC + r'\draw[fill=gray!15] (0,0) circle (1.3); \node at (-0.25,0.45) {%s};' % t['earth']
    b += r'\fill (0,0) circle (1.3pt);'
    b += r'\draw[dashed] (0,0) circle (2.5);'
    b += r'\draw[thick,%s] (150:2.5) arc[start angle=150,end angle=172,radius=2.5];' % ARR
    sx, sy = 2.5 * math.cos(math.radians(45)), 2.5 * math.sin(math.radians(45))
    b += r'\draw[fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (sx - 0.12, sy - 0.12, sx + 0.12, sy + 0.12)
    b += r'\draw[fill=gray!55] (%.3f,%.3f) rectangle (%.3f,%.3f) (%.3f,%.3f) rectangle (%.3f,%.3f);' % (
        sx - 0.42, sy - 0.05, sx - 0.14, sy + 0.05, sx + 0.14, sy - 0.05, sx + 0.42, sy + 0.05)
    b += r'\node[above right,inner sep=4pt] at (%.3f,%.3f) {%s};' % (sx + 0.1, sy + 0.05, t[sat])
    if force:
        b += r'\draw[very thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (ARR, sx - 0.12, sy - 0.12, sx - 0.6, sy - 0.6)
        b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (sx - 0.4, sy - 0.3, t['grav'])
    a = math.radians(-35)
    p1 = (1.3 * math.cos(a), 1.3 * math.sin(a))
    p2 = (2.5 * math.cos(a), 2.5 * math.sin(a))
    if Rlab:
        b += r'\draw[%s] (0,0) -- (%.3f,%.3f) node[midway,above right,inner sep=1pt] {%s};' % (DARR, p1[0], p1[1], Rlab)
    if hlab:
        b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below left,inner sep=2pt] {%s};' % (DARR, p1[0], p1[1], p2[0], p2[1], hlab)
    return b + END


def person(x, y, s=1.0):
    """站立的簡單人形，腳底在 (x, y)。"""
    return (r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f) '
            r'(%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
                x - 0.22 * s, y, x, y + 0.85 * s, x + 0.22 * s, y, x, y + 0.85 * s, x, y + 1.85 * s,
                x, y + 1.65 * s, x - 0.35 * s, y + 1.15 * s, x, y + 1.65 * s, x + 0.35 * s, y + 1.15 * s) +
            r'\draw[thick] (%.3f,%.3f) circle (%.3f);' % (x, y + 2.1 * s, 0.25 * s))


def lift(L, mode='scale', acc=None, up=True, mass=None):
    t = LAB[L]
    b = PIC + r'\draw[thick] (0,0) rectangle (2.8,3.6);'
    b += r'\draw[thick] (1.4,3.6) -- (1.4,4.4); \draw[thick] (0.6,4.4) -- (2.2,4.4);'
    for i in range(8):
        b += r'\draw (%.2f,4.4) -- (%.2f,4.6);' % (0.6 + 0.2 * i, 0.8 + 0.2 * i)
    b += r'\node[below] at (1.4,-0.2) {%s};' % t['lift']
    if mode == 'scale':
        b += r'\draw[fill=gray!30] (0.85,0) rectangle (1.95,0.22);'
        b += person(1.4, 0.22)
        b += r'\draw (1.95,0.11) -- (3.3,0.11) node[right] {%s};' % t['scale']
    else:
        b += r'\draw (1.4,3.6) -- (1.4,3.3); \draw[fill=white] (1.2,2.1) rectangle (1.6,3.3);'
        for i in range(5):
            b += r'\draw (1.2,%.2f) -- (1.3,%.2f);' % (2.3 + 0.2 * i, 2.3 + 0.2 * i)
        b += r'\draw[thick] (1.25,2.6) -- (1.5,2.6);'
        b += r'\draw (1.4,2.1) -- (1.4,1.7); \draw[fill=gray!30] (0.95,0.95) rectangle (1.85,1.7);'
        if mass:
            b += r'\node at (1.4,1.32) {%s};' % mass
        b += r'\draw (1.6,2.9) -- (3.3,2.9) node[right] {%s};' % t['spring']
    if acc:
        if up:
            b += r'\draw[very thick,%s] (-0.55,1.2) -- (-0.55,2.4);' % ARR
        else:
            b += r'\draw[very thick,%s] (-0.55,2.4) -- (-0.55,1.2);' % ARR
        b += r'\node[left] at (-0.65,1.8) {%s};' % acc
    return b + END


def bottle(L):
    t = LAB[L]
    b = PIC + r'\fill[gray!25] (0,0) rectangle (1.4,2.1);'
    b += r'\draw[thick] (0,2.6) -- (0,0) -- (1.4,0) -- (1.4,0.33) (1.4,0.47) -- (1.4,2.6);'
    b += r'\draw[thick,gray] (1.4,0.4) .. controls (2.0,0.42) and (2.4,0.0) .. (2.6,-0.9);'
    b += r'\node at (0.7,1.2) {%s};' % t['water']
    b += r'\draw (1.45,0.4) -- (2.3,1.2) node[above right,inner sep=1pt] {%s};' % t['hole']
    b += r'\draw[thick] (-0.6,-0.9) -- (3.2,-0.9);'
    return b + END


def flight(L, ulab=None, thlab=None, ang=None):
    """拋物線飛行路徑；ang 為 A 點速度與水平的角度（度），預設約 50.2°（斜率 1.2）。"""
    t = LAB[L]
    k = 1.2 if ang is None else math.tan(math.radians(ang))
    hp = 1.5 * k                      # 拋物線頂點比 A 高 hp（半寬 3），A 點斜率 = 2hp/3 = k
    dx0 = 2.4 / k                     # 爬升直線由地面 (y=-0.8) 至 A (y=1.6) 的水平距離
    x0, x1 = 2 - dx0, 8 + dx0
    angd = math.degrees(math.atan(k))
    b = PIC
    b += r'\draw[thick] (%.3f,-0.8) -- (2,1.6);' % x0
    b += r'\draw[thick] plot[domain=2:8,samples=50,smooth] (\x,{1.6+%.4f*(1-((\x-5)/3)^2)});' % hp
    b += r'\draw[thick] (8,1.6) -- (%.3f,-0.8);' % x1
    ux, uy = 1 / math.hypot(1, k), k / math.hypot(1, k)
    b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (ARR, 2 - 1.75 * ux, 1.6 - 1.75 * uy, 2 - 1.0 * ux, 1.6 - 1.0 * uy)
    b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (ARR, 8 + 1.0 * ux, 1.6 - 1.0 * uy, 8 + 1.75 * ux, 1.6 - 1.75 * uy)
    b += r'\fill (2,1.6) circle (2pt) (8,1.6) circle (2pt);'
    b += r'\node[left,inner sep=4pt] at (2,1.6) {A}; \node[right,inner sep=4pt] at (8,1.6) {B};'
    b += r'\node[above] at (5,%.3f) {%s};' % (1.6 + hp + 0.05, t['phase'])
    b += r'\draw[dashed] (2,1.6) -- (8,1.6);'
    if ulab:
        b += r'\draw[very thick,%s] (2,1.6) -- (%.3f,%.3f) node[above left,inner sep=2pt] {%s};' % (ARR, 2 + 1.3 * ux, 1.6 + 1.3 * uy, ulab)
    if thlab:
        mid = math.radians(angd / 2)
        b += r'\draw (2.6,1.6) arc[start angle=0,end angle=%.1f,radius=0.6]; \node at (%.3f,%.3f) {%s};' % (angd, 2 + 0.95 * math.cos(mid), 1.6 + 0.95 * math.sin(mid), thlab)
    b += r'\draw[thick] (%.3f,-0.8) -- (%.3f,-0.8); \node[below] at (5,-0.8) {%s};' % (x0 - 0.5, x1 + 0.5, t['ground'])
    return b + END


def hump(L, rlab='$r$', vlab='$v$'):
    t = LAB[L]
    b = PIC + r'\draw[thick] (%.3f,%.3f) arc[start angle=60,end angle=120,radius=3];' % (1.5, -3 + 3 * math.sin(math.radians(60)))
    b += r'\draw[fill=gray!30] (-0.55,0.1) rectangle (0.55,0.45); \draw[fill=gray!30] (-0.3,0.45) rectangle (0.3,0.72);'
    b += r'\draw[fill=white] (-0.32,0.1) circle (0.1) (0.32,0.1) circle (0.1);'
    b += r'\node[above,inner sep=3pt] at (0,0.72) {%s};' % t['car']
    if vlab:
        b += r'\draw[very thick,%s] (0.7,0.3) -- (1.6,0.3) node[right] {%s};' % (ARR, vlab)
    b += r'\fill (0,-3) circle (1.5pt); \node[below] at (0,-3) {O};'
    b += r'\draw[dashed] (0,-3) -- (%.3f,%.3f);' % (1.5, -3 + 3 * math.sin(math.radians(60)))
    b += r'\node[right,inner sep=3pt] at (1.0,-1.5) {%s};' % rlab
    return b + END


def tower(L, pts, dims, capsule=True):
    """落塔：pts=[(標籤, y)]；dims=[(y1, y2, 文字)]。塔高 5。"""
    t = LAB[L]
    b = PIC + r'\draw[thick,fill=gray!15] (0,0) rectangle (0.35,5.2);'
    b += r'\node[rotate=90] at (0.175,2.6) {%s};' % t['tower']
    if capsule:
        ytop = pts[0][1]
        b += r'\draw[thick,fill=white] (0.4,%.2f) rectangle (1.4,%.2f); \node[font=\scriptsize] at (0.9,%.2f) {%s};' % (ytop - 0.25, ytop + 0.25, ytop, t['cap'])
    for lab, y in pts:
        b += r'\draw[dashed] (1.5,%.2f) -- (2.3,%.2f); \node[right] at (2.3,%.2f) {%s};' % (y, y, y, lab)
    for y1, y2, lab in dims:
        b += r'\draw[%s] (3.2,%.2f) -- (3.2,%.2f) node[midway,right,inner sep=3pt] {%s};' % (DARR, y1, y2, lab)
    b += r'\draw[thick] (-0.6,0) -- (4.6,0);'
    return b + END


def earth_rot(L):
    t = LAB[L]
    b = PIC + r'\draw[fill=gray!15] (0,0) circle (1.6); \draw[dashed] (0,-2.2) -- (0,2.2); \draw[dashed] (-1.6,0) -- (1.6,0);'
    b += r'\node[above] at (0,2.2) {N}; \node[below] at (0,-2.2) {S};'
    b += r'\draw[thick,%s] (-0.55,1.95) arc[start angle=200,end angle=340,x radius=0.6,y radius=0.2];' % ARR
    b += r'\draw[%s] (0,0) -- (1.6,0) node[midway,below,inner sep=2pt] {$R$};' % DARR
    b += person(1.6, 0, 0.18)
    b += r'\node[right,inner sep=6pt] at (1.6,0.25) {P};'
    b += r'\node at (-0.7,-0.75) {%s};' % t['earth']
    return b + END


def emline(L, dlab, xlab):
    t = LAB[L]
    b = PIC + r'\draw[fill=gray!15] (0,0) circle (0.7); \node[below,inner sep=3pt] at (0,-0.7) {%s};' % t['earth']
    b += r'\draw[fill=gray!15] (7.5,0) circle (0.25); \node[below,inner sep=3pt] at (7.5,-0.3) {%s};' % t['moon']
    b += r'\fill (0,0) circle (1.3pt) (7.5,0) circle (1.3pt) (6.3,0) circle (1.6pt); \node[below] at (6.3,-0.05) {P};'
    b += r'\draw[dashed] (0,0) -- (7.5,0);'
    b += r'\draw[gray] (0,0.75) -- (0,1.7) (7.5,0.3) -- (7.5,1.7) (6.3,0.15) -- (6.3,1.1);'
    b += r'\draw[%s] (0,1.55) -- (7.5,1.55) node[midway,above,inner sep=2pt] {%s};' % (DARR, dlab)
    b += r'\draw[%s] (0,0.95) -- (6.3,0.95) node[midway,above,inner sep=2pt] {%s};' % (DARR, xlab)
    return b + END


def grid_graph(nx, ny, xper, yper, xlab, ylab, pts=(), lines=(), xfmt='%.1f', yfmt='%.1f', y0=0.0, labels=(), curves=(), dashed=()):
    """方格紙：1 cm 大格、0.2 cm 小格（正方形）。"""
    b = r'\begin{tikzpicture}[font=\small]'
    b += r'\draw[step=0.2,gray!35,very thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[step=1,gray!80,thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.1f,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.1f);' % (nx + 0.6, ny + 0.6)
    for i in range(0, nx + 1):
        b += r'\draw (%d,0) -- (%d,-0.1) node[below,font=\scriptsize] {%s};' % (i, i, xfmt % (i * xper))
    for j in range(0, ny + 1):
        if j == 0 and y0 == 0:
            continue
        b += r'\draw (0,%d) -- (-0.1,%d) node[left,font=\scriptsize] {%s};' % (j, j, yfmt % (y0 + j * yper))
    b += r'\node[below] at (%.1f,-0.55) {%s};' % (nx / 2, xlab)
    b += r'\node[above right] at (0,%.1f) {%s};' % (ny + 0.6, ylab)
    for x, y in pts:
        X, Y = x / xper, (y - y0) / yper
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.12,0.12) (%.3f,%.3f) -- ++(-0.12,0.12) (%.3f,%.3f) -- ++(0.12,-0.12) (%.3f,%.3f) -- ++(-0.12,-0.12);' % ((X, Y) * 4)
    for (x1, y1), (x2, y2) in lines:
        b += r'\draw[very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xper, (y1 - y0) / yper, x2 / xper, (y2 - y0) / yper)
    for (x1, y1), (x2, y2) in dashed:
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xper, (y1 - y0) / yper, x2 / xper, (y2 - y0) / yper)
    for cv in curves:
        b += r'\draw[very thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (x / xper, (y - y0) / yper) for x, y in cv)
    for x, y, lab in labels:
        b += r'\node[fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (x / xper, (y - y0) / yper, lab)
    return b + r'\end{tikzpicture}'


def table(rows, hw=2.6, cw=1.5, rh=0.62):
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
_LET = list('ABCD' * 12 + 'AB')
random.Random(1005).shuffle(_LET)
_LI = iter(_LET)


def mc(T, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    """答案字母自動分配。why 內 @C 代表正確字母，@0 @1 @2 代表 wrong 各項的字母。"""
    letter = next(_LI)
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    lets = [L for L in 'ABCD' if L != letter]
    for i, L in enumerate(lets):
        why_zh = why_zh.replace('@%d' % i, L)
        why_en = why_en.replace('@%d' % i, L)
    why_zh = why_zh.replace('@C', letter)
    why_en = why_en.replace('@C', letter)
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


def sq(T, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(T, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


N_ = lambda x, n=3: sf(x, n) + ' N'
MS = lambda x, n=3: sf(x, n) + ' m s$^{-2}$'
NK = lambda x, n=3: sf(x, n) + ' N kg$^{-1}$'

Q = []

# =====================================================================
# weightless 失重：MC 33
# =====================================================================
T = 'weightless'

# W1 易
Q.append(mc(T, 1,
    r'國際太空站內的太空人可以在艙內浮着。下列哪一項最能解釋這個現象？',
    r'Astronauts inside the International Space Station can float in the cabin. Which of the following best explains this?',
    ('太空人與太空站以相同的加速度一同向地球「下落」', 'The astronauts and the space station are “falling” towards the Earth together with the same acceleration'),
    [('太空站所在的高度沒有地球引力', 'There is no gravitational force of the Earth at the height of the space station'),
     ('太空站內沒有空氣', 'There is no air inside the space station'),
     ('地球對太空人的引力被月球的引力抵消', 'The Earth’s gravitational pull on the astronauts is cancelled by the Moon’s pull')],
    r'太空人和太空站都只受地球引力，以相同的加速度繞地球作圓周運動（即一同自由下落），地板無需對太空人施力，所以他的視重為零。@0：太空站高度的引力場強度仍約為地面的 89\%；@1：太空站內有空氣，與失重無關；@2：月球引力在那裏很小，不能抵消地球引力。',
    r'The astronauts and the station are acted on by the Earth’s gravity only and accelerate together in circular motion (i.e. they fall freely together), so the floor exerts no force on the astronauts and their apparent weight is zero. @0: the field strength at the station is still about 89\% of that at the surface; @1: there is air in the station and it is irrelevant; @2: the Moon’s pull there is very small and cannot cancel the Earth’s pull.'))

# W2 易：判斷題
Q.append(mc(T, 1,
    r'一名太空人在繞地球運行的太空站內浮着。下列哪些描述正確？\par (1) 太空人仍受地球引力。\par (2) 太空站地板對太空人的反作用力為零。\par (3) 太空人的質量變為零。',
    r'An astronaut floats inside a space station orbiting the Earth. Which of the following statements are correct?\par (1) The astronaut is still acted on by the Earth’s gravitational force.\par (2) The reaction force from the floor of the station on the astronaut is zero.\par (3) The mass of the astronaut becomes zero.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 正確：引力提供他繞地球運動所需的向心力。(2) 正確：他與太空站一同自由下落，地板不用支撐他，所以視重為零。(3) 錯誤：質量是物體所含物質的量，不會因位置而改變。',
    r'(1) Correct: gravity provides the centripetal force for his orbital motion. (2) Correct: he falls freely together with the station, so the floor does not need to support him and his apparent weight is zero. (3) Wrong: mass is the quantity of matter in a body and does not change with location.'))

# W3 易：太空站內彈簧秤
g400 = gh(400e3)
Q.append(mc(T, 1,
    r'在離地面 400 km 繞地球運行的太空站內，一名太空人用彈簧秤吊起一個 1.0 kg 的砝碼，砝碼相對太空站靜止。彈簧秤的讀數是多少？（該高度的引力場強度約為 %s）' % NK(g400),
    r'In a space station orbiting the Earth at 400 km above the ground, an astronaut hangs a 1.0 kg mass on a spring balance. The mass is at rest relative to the station. What is the reading of the spring balance? (The gravitational field strength at that height is about %s.)' % NK(g400),
    '0 N', [N_(g400, 2), '9.8 N', '1.0 N'],
    r'砝碼與太空站一同自由下落，引力全部用作提供向心力，彈簧不用拉着砝碼，讀數為 0。@0：這是砝碼所受的引力，不是彈簧秤的讀數；@1：用了地面的 $g$；@2：把質量的數值當作讀數。',
    r'The mass falls freely with the station; gravity is used entirely to provide the centripetal force, so the spring does not need to pull the mass and the reading is 0. @0: this is the gravitational force on the mass, not the reading; @1: surface value of $g$ used; @2: the numerical value of the mass taken as the reading.'))

# W4 易：升降機自由下落
m = 50
Q.append(mc(T, 1,
    r'一名 50 kg 的學生站在升降機內的體重計上。升降機的纜索突然斷了，升降機自由下落（不計空氣阻力及摩擦）。在下落期間，體重計的讀數是多少？' + GZ,
    r'A 50 kg student stands on a bathroom scale in a lift. The cable of the lift suddenly breaks and the lift falls freely (neglect air resistance and friction). What is the reading of the scale during the fall?' + GE,
    '0 N', [N_(m * g0), N_(2 * m * g0), N_(m * g0 / 2)],
    r'學生與升降機的加速度都是 $g$ 向下，$mg-R=mg$，所以 $R=0$。@0：這是學生靜止時的讀數；@1、@2：錯誤地認為讀數會加倍或減半。',
    r'Both the student and the lift accelerate downwards at $g$: $mg-R=mg$, so $R=0$. @0: the reading when at rest; @1, @2: wrongly assume the reading doubles or halves.'))

# W5 易：哪些情況失重
Q.append(mc(T, 1,
    r'下列哪些人處於失重狀態（視重為零）？（不計空氣阻力）\par (1) 跳水運動員離開跳板後在空中\par (2) 坐在勻速上升的升降機內的乘客\par (3) 站在月球表面的太空人',
    r'Which of the following persons are weightless (zero apparent weight)? (Neglect air resistance.)\par (1) A diver in the air after leaving the springboard\par (2) A passenger in a lift moving upwards at constant speed\par (3) An astronaut standing on the surface of the Moon',
    st('1'), [st('12'), st('13'), st('123')],
    r'(1) 運動員只受重力，加速度為 $g$，視重為零。(2) 勻速時加速度為零，視重等於重量。(3) 月球表面對太空人有反作用力（約為地球上的六分之一），不是失重。',
    r'(1) The diver is acted on by gravity only and accelerates at $g$, so the apparent weight is zero. (2) At constant speed the acceleration is zero and the apparent weight equals the weight. (3) The Moon’s surface pushes up on the astronaut (about one-sixth of that on Earth), so he is not weightless.'))

# W6 易：視重定義
Q.append(mc(T, 1,
    r'物體的「視重」是指甚麼？',
    r'What is meant by the “apparent weight” of a body?',
    ('支撐物（例如地板或體重計）對物體的反作用力', 'The reaction force on the body from its support (e.g. a floor or a bathroom scale)'),
    [('地球對物體的引力', 'The gravitational force of the Earth on the body'),
     ('物體的質量乘以 9.81', 'The mass of the body multiplied by 9.81'),
     ('物體所受的合力', 'The net force acting on the body')],
    r'視重是體重計等支撐物量得的力，即支撐物對物體的反作用力。@0 是真實重量；@1 只在地面附近靜止時才等於視重；@2 是合力 $ma$，與視重不同。',
    r'Apparent weight is the force measured by a support such as a scale, i.e. the reaction force from the support. @0 is the true weight; @1 equals the apparent weight only at rest near the ground; @2 is the net force $ma$, which differs from the apparent weight.'))

# W7 易：升降機向上加速
m, a = 60, 2.0
Q.append(mc(T, 1,
    r'一名 60 kg 的乘客站在升降機內的體重計上。升降機以 2.0 m s$^{-2}$ 的加速度向上加速。體重計的讀數是多少？' + GZ,
    r'A 60 kg passenger stands on a bathroom scale in a lift. The lift accelerates upwards at 2.0 m s$^{-2}$. What is the reading of the scale?' + GE,
    N_(m * (g0 + a)), [N_(m * g0), N_(m * (g0 - a)), N_(m * a)],
    r'$R-mg=ma$，$R=m(g+a)=60(9.81+2.0)=%s$ N。@0：當作勻速；@1：把加速度方向弄反；@2：只計算了合力 $ma$。' % sf(m * (g0 + a)),
    r'$R-mg=ma$, $R=m(g+a)=60(9.81+2.0)=%s$ N. @0: treated as constant velocity; @1: direction of acceleration reversed; @2: only the net force $ma$ calculated.' % sf(m * (g0 + a))))

# W8 易：質量不變
Q.append(mc(T, 1,
    r'一名太空人在地球上的質量是 70 kg。他到達繞地球運行的太空站後，處於失重狀態。他在太空站內的質量是多少？',
    r'An astronaut has a mass of 70 kg on the Earth. He reaches a space station orbiting the Earth, where he is weightless. What is his mass in the space station?',
    '70 kg', ['0 kg', sf(70 * g400 / g0, 2) + ' kg', sf(70 / g0, 2) + ' kg'],
    r'質量不隨位置改變，仍是 70 kg。失重只是指視重為零。@0：混淆了質量與視重；@1：把質量按引力場強度的比例縮小；@2：把質量除以 $g$。',
    r'Mass does not change with location; it is still 70 kg. Weightlessness only means the apparent weight is zero. @0: mass confused with apparent weight; @1: mass scaled by the ratio of field strengths; @2: mass divided by $g$.'))

# W9 易：受力
Q.append(mc(T, 1,
    r'一名太空人浮在繞地球運行的太空站中間，沒有接觸任何東西。他受到甚麼力？（不計空氣的作用）',
    r'An astronaut floats in the middle of a space station orbiting the Earth without touching anything. What force(s) act on him? (Neglect any effect of the air.)',
    ('只有地球的引力', 'Only the gravitational force of the Earth'),
    [('地球的引力及向外的離心力', 'The Earth’s gravitational force and an outward centrifugal force'),
     ('沒有任何力', 'No force at all'),
     ('地球的引力及太空站地板的法向反作用力', 'The Earth’s gravitational force and the normal reaction from the floor of the station')],
    r'太空人只受地球引力，這個引力提供他作圓周運動所需的向心力。@0：「離心力」不是真實的力；@1：引力仍然存在；@2：他沒有接觸地板，不受法向反作用力。',
    r'The astronaut is acted on by the Earth’s gravity only, which provides the centripetal force for his circular motion. @0: the “centrifugal force” is not a real force; @1: gravity still exists; @2: he does not touch the floor, so there is no normal reaction.'))

# W10 易：倒轉水杯
Q.append(mc(T, 1,
    r'在繞地球運行的太空站內，太空人把一杯水慢慢倒轉，杯相對太空站靜止。水會怎樣？',
    r'In a space station orbiting the Earth, an astronaut slowly turns a cup of water upside down. The cup is at rest relative to the station. What happens to the water?',
    ('水不會流出，因為水和杯有相同的加速度', 'The water does not flow out because the water and the cup have the same acceleration'),
    [('水會以 9.81 m s$^{-2}$ 的加速度流出', 'The water flows out with an acceleration of 9.81 m s$^{-2}$'),
     ('水不會流出，因為太空站內沒有引力', 'The water does not flow out because there is no gravity in the station'),
     ('水會流出，但流得比在地球上慢', 'The water flows out, but more slowly than on the Earth')],
    r'水、杯和太空站一同自由下落，加速度相同，水相對杯沒有加速度，所以不會流出。@0、@2：水相對太空站不會加速；@1：引力仍然存在，原因是一同下落。',
    r'The water, the cup and the station fall freely together with the same acceleration, so the water has no acceleration relative to the cup and does not flow out. @0, @2: the water does not accelerate relative to the station; @1: gravity still exists; the reason is that they fall together.'))

# W11 易：勻速下降
m = 50
Q.append(mc(T, 1,
    r'一名 50 kg 的學生站在升降機內的體重計上。升降機以 3.0 m s$^{-1}$ 的勻速率向下移動。體重計的讀數是多少？' + GZ,
    r'A 50 kg student stands on a bathroom scale in a lift. The lift moves downwards at a constant speed of 3.0 m s$^{-1}$. What is the reading of the scale?' + GE,
    N_(m * g0), ['0 N', N_(m * (g0 - 3.0)), N_(m * (g0 + 3.0))],
    r'勻速時加速度為零，$R=mg=50(9.81)=%s$ N。@0：誤以為向下移動便失重；@1、@2：把速率 3.0 m s$^{-1}$ 當作加速度代入。' % sf(m * g0),
    r'At constant velocity the acceleration is zero: $R=mg=50(9.81)=%s$ N. @0: wrongly thinks moving down means weightless; @1, @2: the speed 3.0 m s$^{-1}$ used as an acceleration.' % sf(m * g0)))

# W12 中：太空站內引力
m, h = 75, 400e3
F = G * ME * m / (RE + h) ** 2
Q.append(mc(T, 2,
    r'一名 75 kg 的太空人在離地面 400 km 的太空站內浮着。他所受的地球引力是多少？' + CZ,
    r'A 75 kg astronaut floats in a space station 400 km above the ground. What is the gravitational force of the Earth on him? ' + CE,
    N_(F), ['0 N', N_(m * g0), r'$%s$ N' % sci(G * ME * m / h ** 2)],
    r'$r=6.37\times10^6+4.00\times10^5=6.77\times10^6$ m，$F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(75)}{(6.77\times10^6)^2}=%s$ N。@0：混淆了引力與視重；@1：用了地面的 $g$；@2：用離地面高度作 $r$。' % sf(F),
    r'$r=6.37\times10^6+4.00\times10^5=6.77\times10^6$ m, $F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(75)}{(6.77\times10^6)^2}=%s$ N. @0: gravitational force confused with apparent weight; @1: surface $g$ used; @2: height above the ground used as $r$.' % sf(F)))

# W13 中：向上減速
m, a = 55, 1.5
Q.append(mc(T, 2,
    r'一名 55 kg 的乘客站在升降機內的體重計上。升降機正向上移動，並以 1.5 m s$^{-2}$ 的減速度減速至停下。在減速期間，體重計的讀數是多少？' + GZ,
    r'A 55 kg passenger stands on a bathroom scale in a lift. The lift is moving upwards and slows down to rest with a deceleration of 1.5 m s$^{-2}$. What is the reading of the scale during the deceleration?' + GE,
    N_(m * (g0 - a)), [N_(m * (g0 + a)), N_(m * g0), sf(m * a, 3) + ' N'],
    r'向上減速即加速度向下：$mg-R=ma$，$R=m(g-a)=55(9.81-1.5)=%s$ N。@0：以為向上運動便是向上加速度；@1：忽略了加速度；@2：只計算了 $ma$。' % sf(m * (g0 - a)),
    r'Slowing down while moving up means the acceleration is downwards: $mg-R=ma$, $R=m(g-a)=55(9.81-1.5)=%s$ N. @0: assumes upward motion means upward acceleration; @1: acceleration ignored; @2: only $ma$ calculated.' % sf(m * (g0 - a))))

# W14 中：由讀數求加速度
m, R_ = 60, 480
a = g0 - R_ / m
Q.append(mc(T, 2,
    r'一名 60 kg 的學生站在升降機內的體重計上，體重計的讀數是 480 N。升降機的加速度是多少？' + GZ,
    r'A 60 kg student stands on a bathroom scale in a lift. The reading of the scale is 480 N. What is the acceleration of the lift?' + GE,
    (MS(a) + '，向下', MS(a) + ', downwards'),
    [(MS(a) + '，向上', MS(a) + ', upwards'), (MS(R_ / m) + '，向下', MS(R_ / m) + ', downwards'), (MS(R_ / m) + '，向上', MS(R_ / m) + ', upwards')],
    r'讀數小於 $mg=%s$ N，所以加速度向下。$mg-R=ma$，$a=9.81-\dfrac{480}{60}=%s$ m s$^{-2}$。@0：方向錯誤；@1、@2：把 $\dfrac{R}{m}$ 當作加速度。' % (sf(m * g0), sf(a)),
    r'The reading is less than $mg=%s$ N, so the acceleration is downwards. $mg-R=ma$, $a=9.81-\dfrac{480}{60}=%s$ m s$^{-2}$. @0: wrong direction; @1, @2: $\dfrac{R}{m}$ taken as the acceleration.' % (sf(m * g0), sf(a))))

# W15 中：拋物線飛行判斷題
Q.append(mc(T, 2,
    r'訓練太空人的飛機可以作「拋物線飛行」：在某段時間內，引擎的推力剛好抵消空氣阻力，飛機只受重力作用，沿拋物線先上升後下降，機艙內的人會浮起來。在這段時間內，下列哪些描述正確？\par (1) 乘客所受的地球引力為零。\par (2) 乘客的加速度為 $g$，方向向下。\par (3) 飛機在拋物線上升的部分時，乘客也處於失重狀態。',
    r'An aircraft for astronaut training can perform “parabolic flight”: for a period of time, the thrust of the engines just cancels the air resistance, so the aircraft is acted on by gravity only. It moves along a parabola, first rising and then falling, and the people in the cabin float. During this period, which of the following statements are correct?\par (1) The gravitational force on the passengers is zero.\par (2) The acceleration of the passengers is $g$ downwards.\par (3) The passengers are also weightless while the aircraft is on the rising part of the parabola.',
    st('23'), [st('2'), st('12'), st('123')],
    r'(1) 錯誤：引力仍是 $mg$。(2) 正確：飛機及乘客只受重力，作拋體運動。(3) 正確：只要加速度是 $g$ 向下，不論上升或下降，地板都不用支撐乘客。',
    r'(1) Wrong: the gravitational force is still $mg$. (2) Correct: the aircraft and passengers are acted on by gravity only and undergo projectile motion. (3) Correct: as long as the acceleration is $g$ downwards, whether rising or falling, the floor does not need to support the passengers.'))

# W16 中：拋物線飛行時間
u, th = 220.0, 45.0
uy = u * math.sin(math.radians(th))
tw = 2 * uy / g0
Q.append(mc(T, 2,
    r'一架飛機作拋物線飛行。失重階段開始時，飛機的速率為 220 m s$^{-1}$，方向與水平成 $45^\circ$ 向上。在失重階段，飛機只受重力作用。飛機回到同一高度時失重階段結束。失重階段維持多久？' + GZ,
    r'An aircraft performs a parabolic flight. At the start of the weightless phase, the aircraft moves at 220 m s$^{-1}$ at $45^\circ$ above the horizontal. During the weightless phase, the aircraft is acted on by gravity only. The phase ends when the aircraft returns to the same height. How long does the weightless phase last?' + GE,
    sf(tw) + ' s', [sf(tw / 2) + ' s', sf(u / g0) + ' s', sf(2 * u / g0) + ' s'],
    r'豎直分量 $u_y=220\sin45^\circ=%s$ m s$^{-1}$。回到同一高度需時 $t=\dfrac{2u_y}{g}=%s$ s。@0：只計算了到達最高點的時間；@1、@2：沒有取豎直分量。' % (sf(uy), sf(tw)),
    r'Vertical component $u_y=220\sin45^\circ=%s$ m s$^{-1}$. Time to return to the same height $t=\dfrac{2u_y}{g}=%s$ s. @0: only the time to the highest point; @1, @2: vertical component not taken.' % (sf(uy), sf(tw))))

# W17 中：拱橋失重
r = 20.0
v = math.sqrt(g0 * r)
Q.append(mc(T, 2,
    r'一輛汽車駛過拱橋的最高點，該處路面可視為半徑 20 m 的圓弧（見下圖）。汽車在最高點的速率是多少時，車內乘客會感到失重？' + GZ,
    r'A car passes over the top of a hump-back bridge. The road there can be regarded as a circular arc of radius 20 m (see the figure). At what speed at the top will the passengers in the car feel weightless?' + GE,
    MS(v).replace('m s$^{-2}$', 'm s$^{-1}$'), [sf(g0 * r) + ' m s$^{-1}$', sf(math.sqrt(g0 * r / 2)) + ' m s$^{-1}$', sf(math.sqrt(2 * g0 * r)) + ' m s$^{-1}$'],
    r'失重時座位對乘客的反作用力為零，重力提供全部向心力：$mg=\dfrac{mv^2}{r}$，$v=\sqrt{gr}=\sqrt{9.81\times20}=%s$ m s$^{-1}$。@0：沒有開方；@1、@2：多出了因數 $\dfrac{1}{2}$ 或 2。' % sf(v),
    r'When weightless, the seat exerts no force on the passenger and gravity provides all the centripetal force: $mg=\dfrac{mv^2}{r}$, $v=\sqrt{gr}=\sqrt{9.81\times20}=%s$ m s$^{-1}$. @0: square root not taken; @1, @2: an extra factor of $\dfrac{1}{2}$ or 2.' % sf(v),
    **figs(hump, '$r=20$ m', '$v$')))

# W18 中：最佳解釋
Q.append(mc(T, 2,
    r'下列哪一項最能解釋為何在繞地球運行的太空船內，太空人的視重為零？',
    r'Which of the following best explains why the apparent weight of an astronaut in a spacecraft orbiting the Earth is zero?',
    ('地球引力全部用作提供太空人作圓周運動所需的向心力，太空人與太空船的加速度相同，地板無需對他施力',
     'The Earth’s gravitational force provides all the centripetal force for the astronaut’s circular motion; the astronaut and the spacecraft have the same acceleration, so the floor needs not exert a force on him'),
    [('地球引力與向外的離心力互相平衡', 'The Earth’s gravitational force is balanced by an outward centrifugal force'),
     ('太空船離地球很遠，地球引力可以略去', 'The spacecraft is so far from the Earth that the Earth’s gravity can be neglected'),
     ('太空船的速率很高，所以地球引力變小', 'The spacecraft moves so fast that the Earth’s gravitational force becomes smaller')],
    r'太空人在作圓周運動，合力不為零，合力就是引力（向心力）。@0：若力平衡，太空人會作直線運動；@1：低軌道的引力場強度仍接近地面的值；@2：引力只與質量及距離有關，與速率無關。',
    r'The astronaut is in circular motion, so the net force is not zero; the net force is gravity (the centripetal force). @0: if the forces were balanced the astronaut would move in a straight line; @1: in a low orbit the field strength is still close to the surface value; @2: gravity depends on the masses and distance only, not on speed.'))

# W19 中：太空人的加速度
Q.append(mc(T, 2,
    r'一名太空人浮在離地面 400 km 的太空站內。該高度的引力場強度為 %s。太空人相對地球的加速度是多少？' % NK(g400),
    r'An astronaut floats in a space station 400 km above the ground. The gravitational field strength at that height is %s. What is the acceleration of the astronaut relative to the Earth?' % NK(g400),
    (MS(g400) + '，指向地心', MS(g400) + ', towards the centre of the Earth'),
    [('0', '0'), (MS(g0) + '，指向地心', MS(g0) + ', towards the centre of the Earth'), (MS(g400) + '，背離地心', MS(g400) + ', away from the centre of the Earth')],
    r'太空人只受引力，$a=\dfrac{F}{m}=$ 該處的引力場強度 $=%s$ m s$^{-2}$，指向地心（向心加速度）。@0：他相對太空站靜止，但相對地球在作圓周運動；@1：用了地面的值；@2：方向錯誤。' % sf(g400),
    r'The astronaut is acted on by gravity only, so $a=\dfrac{F}{m}=$ the field strength there $=%s$ m s$^{-2}$, towards the centre of the Earth (centripetal acceleration). @0: he is at rest relative to the station but in circular motion relative to the Earth; @1: surface value used; @2: wrong direction.' % sf(g400)))

# W20 中：彈簧秤向下加速
m, a = 2.0, 3.0
Q.append(mc(T, 2,
    r'一個 2.0 kg 的砝碼掛在升降機天花板的彈簧秤上。升降機以 3.0 m s$^{-2}$ 的加速度向下加速。彈簧秤的讀數是多少？' + GZ,
    r'A 2.0 kg mass hangs from a spring balance fixed to the ceiling of a lift. The lift accelerates downwards at 3.0 m s$^{-2}$. What is the reading of the spring balance?' + GE,
    N_(m * (g0 - a)), [N_(m * (g0 + a)), N_(m * g0), sf(m * a, 2) + ' N'],
    r'$mg-T=ma$，$T=m(g-a)=2.0(9.81-3.0)=%s$ N。@0：加速度方向弄反；@1：忽略了加速度；@2：只計算了 $ma$。' % sf(m * (g0 - a)),
    r'$mg-T=ma$, $T=m(g-a)=2.0(9.81-3.0)=%s$ N. @0: direction of acceleration reversed; @1: acceleration ignored; @2: only $ma$ calculated.' % sf(m * (g0 - a)),
    **figs(lift, 'spring', '$a$', False, '2.0 kg')))

# W21 中：月球表面
m, gm = 70, 1.62
Q.append(mc(T, 2,
    r'一名連太空衣共 70 kg 的太空人靜止站在月球表面。月球表面的引力場強度為 1.62 N kg$^{-1}$。月球表面對太空人的反作用力是多少？',
    r'An astronaut of mass 70 kg (including his spacesuit) stands still on the surface of the Moon. The gravitational field strength on the Moon’s surface is 1.62 N kg$^{-1}$. What is the reaction force from the Moon’s surface on the astronaut?',
    N_(m * gm), ['0 N', N_(m * g0), N_(m / gm)],
    r'太空人靜止，$R=mg_{\mathrm{M}}=70(1.62)=%s$ N。他在月球上並非失重，只是視重較小。@0：誤以為在月球上會失重；@1：用了地球的 $g$；@2：把質量除以 $g$。' % sf(m * gm),
    r'The astronaut is at rest: $R=mg_{\mathrm{M}}=70(1.62)=%s$ N. He is not weightless on the Moon; his apparent weight is just smaller. @0: wrongly thinks he is weightless on the Moon; @1: Earth’s $g$ used; @2: mass divided by $g$.' % sf(m * gm)))

# W22 中：跳水
Q.append(mc(T, 2,
    r'一名跳水運動員從跳板向上躍起，然後落入水中。不計空氣阻力，她在哪段時間處於失重狀態？',
    r'A diver jumps upwards from a springboard and then falls into the water. Neglecting air resistance, during which period is she weightless?',
    ('由離開跳板直至入水之前的整段時間', 'The whole time from leaving the springboard until just before entering the water'),
    [('只在上升的時候', 'Only while she is rising'), ('只在下降的時候', 'Only while she is falling'),
     ('只在最高點的一刻', 'Only at the instant she is at the highest point')],
    r'離開跳板後她只受重力，加速度一直是 $g$ 向下，所以整段時間都失重（與速度方向無關）。@0、@1、@2：誤以為失重與運動方向或速率有關。',
    r'After leaving the board she is acted on by gravity only, so her acceleration is $g$ downwards throughout and she is weightless all the time (regardless of the direction of velocity). @0, @1, @2: wrongly think weightlessness depends on the direction or speed of motion.'))

# W23 中：在太空站放手
Q.append(mc(T, 2,
    r'一名太空人在繞地球運行的太空站內拿着一個扳手，然後輕輕放手，扳手放手時相對太空站靜止。之後扳手相對太空站會怎樣運動？',
    r'An astronaut in a space station orbiting the Earth holds a spanner and then gently releases it. The spanner is at rest relative to the station when released. How does the spanner then move relative to the station?',
    ('保持靜止', 'It remains at rest'),
    [('以 8.7 m s$^{-2}$ 的加速度向地板加速', 'It accelerates towards the floor at 8.7 m s$^{-2}$'),
     ('以 9.81 m s$^{-2}$ 的加速度向地板加速', 'It accelerates towards the floor at 9.81 m s$^{-2}$'),
     ('慢慢飄向天花板', 'It drifts slowly towards the ceiling')],
    r'扳手與太空站有相同的加速度（都等於該處的引力場強度），所以相對太空站沒有加速度，保持靜止。@0：8.7 m s$^{-2}$ 是扳手相對地球的加速度，太空站也有同樣的加速度；@1：用了地面的值；@2：沒有力使它向上。',
    r'The spanner and the station have the same acceleration (both equal to the field strength there), so the spanner has no acceleration relative to the station and stays at rest. @0: 8.7 m s$^{-2}$ is its acceleration relative to the Earth, which the station also has; @1: surface value used; @2: no force pushes it upwards.'))

# W24 中：兩名太空人判斷題
Q.append(mc(T, 2,
    r'質量分別為 60 kg 和 90 kg 的兩名太空人一同浮在繞地球運行的太空站內。下列哪些描述正確？\par (1) 兩人所受的地球引力相同。\par (2) 兩人的視重都是零。\par (3) 兩人相對地球的加速度相同。',
    r'Two astronauts of masses 60 kg and 90 kg float together in a space station orbiting the Earth. Which of the following statements are correct?\par (1) The gravitational forces of the Earth on them are the same.\par (2) The apparent weights of both are zero.\par (3) Their accelerations relative to the Earth are the same.',
    st('23'), [st('2'), st('12'), st('123')],
    r'(1) 錯誤：$F=mg^{\prime}$，90 kg 的太空人受的引力較大。(2) 正確：兩人都與太空站一同自由下落。(3) 正確：加速度 $=\dfrac{F}{m}=g^{\prime}$，與質量無關。',
    r'(1) Wrong: $F=mg^{\prime}$, so the 90 kg astronaut has a larger gravitational force. (2) Correct: both fall freely with the station. (3) Correct: acceleration $=\dfrac{F}{m}=g^{\prime}$, independent of mass.'))

# W25 中：a = g/4 向下
Q.append(mc(T, 2,
    r'一名學生的重量是 $W$。他站在升降機內的體重計上，升降機以 $\dfrac{g}{4}$ 的加速度向下加速。體重計的讀數是多少？',
    r'A student has weight $W$. He stands on a bathroom scale in a lift which accelerates downwards at $\dfrac{g}{4}$. What is the reading of the scale?',
    r'$\dfrac{3W}{4}$', [r'$\dfrac{W}{4}$', r'$\dfrac{5W}{4}$', r'$W$'],
    r'$mg-R=m\dfrac{g}{4}$，$R=\dfrac{3}{4}mg=\dfrac{3W}{4}$。@0：誤把 $ma$ 當作讀數；@1：加速度方向弄反；@2：忽略了加速度。',
    r'$mg-R=m\dfrac{g}{4}$, $R=\dfrac{3}{4}mg=\dfrac{3W}{4}$. @0: $ma$ taken as the reading; @1: direction of acceleration reversed; @2: acceleration ignored.'))

# W26 中：假想高塔
k1 = RE / (RE + 400e3)
Q.append(mc(T, 2,
    r'假設建一座 400 km 高的塔，一名太空人靜止站在塔頂的地板上（不隨太空站繞地球運行；不計地球自轉）。與他在地面時比較，他的視重大約是多少？' + CZ,
    r'Suppose a tower 400 km tall is built and an astronaut stands at rest on the floor at its top (not orbiting like a space station; neglect the rotation of the Earth). Compared with his apparent weight on the ground, what is his apparent weight there?' + ' ' + CE,
    ('地面時的 %s\\%%' % sf(k1 ** 2 * 100, 2), '%s\\%% of that on the ground' % sf(k1 ** 2 * 100, 2)),
    [('零，因為在太空站的高度會失重', 'Zero, as one is weightless at the height of a space station'),
     ('與地面時相同', 'The same as that on the ground'),
     ('地面時的 %s\\%%' % sf(k1 * 100, 2), '%s\\%% of that on the ground' % sf(k1 * 100, 2))],
    r'他靜止，地板的反作用力等於引力：$\dfrac{R_{\mathrm{top}}}{R_{\mathrm{ground}}}=\left(\dfrac{6.37}{6.77}\right)^2=%s$。失重是因為太空站在自由下落，不是因為高度。@0：混淆了高度與失重的原因；@1：忽略了 $g$ 隨高度減少；@2：沒有平方。' % sf(k1 ** 2, 3),
    r'He is at rest, so the reaction from the floor equals the gravitational force: $\dfrac{R_{\mathrm{top}}}{R_{\mathrm{ground}}}=\left(\dfrac{6.37}{6.77}\right)^2=%s$. Astronauts in a space station are weightless because the station is falling freely, not because of the height. @0: the cause of weightlessness confused with height; @1: decrease of $g$ with height ignored; @2: not squared.' % sf(k1 ** 2, 3)))

# W27 中：跳傘判斷題
Q.append(mc(T, 2,
    r'一名跳傘員從高空的直升機跳下，未打開降落傘。下列哪些描述正確？\par (1) 剛離開直升機時，空氣阻力很小，他接近失重。\par (2) 達到終端速度時，他處於失重狀態。\par (3) 達到終端速度時，他所受的空氣阻力等於他的重量。',
    r'A skydiver jumps from a helicopter high above the ground without opening the parachute. Which of the following statements are correct?\par (1) Just after leaving the helicopter, air resistance is very small and he is nearly weightless.\par (2) When he reaches terminal velocity, he is weightless.\par (3) When he reaches terminal velocity, the air resistance on him equals his weight.',
    st('13'), [st('1'), st('3'), st('123')],
    r'(1) 正確：起初速率小，空氣阻力很小，加速度接近 $g$。(2) 錯誤：終端速度時加速度為零，空氣阻力承托着他，他感到自己的重量。(3) 正確：合力為零。',
    r'(1) Correct: at first the speed is low, air resistance is small and the acceleration is close to $g$. (2) Wrong: at terminal velocity the acceleration is zero; air resistance supports him and he feels his weight. (3) Correct: the net force is zero.'))

# W28 難：拱橋 40% 視重
r = 30.0
v = math.sqrt(0.6 * g0 * r)
Q.append(mc(T, 3,
    r'一輛汽車駛過拱橋的最高點，該處路面可視為半徑 30 m 的圓弧。在最高點時，乘客的視重只有他真實重量的 40\%。汽車在最高點的速率是多少？' + GZ,
    r'A car passes over the top of a hump-back bridge. The road there can be regarded as a circular arc of radius 30 m. At the top, the apparent weight of a passenger is only 40\% of his true weight. What is the speed of the car at the top?' + GE,
    sf(v) + ' m s$^{-1}$', [sf(math.sqrt(0.4 * g0 * r)) + ' m s$^{-1}$', sf(math.sqrt(g0 * r)) + ' m s$^{-1}$', sf(math.sqrt(1.4 * g0 * r)) + ' m s$^{-1}$'],
    r'$mg-R=\dfrac{mv^2}{r}$，$R=0.4mg$，所以 $0.6g=\dfrac{v^2}{r}$，$v=\sqrt{0.6(9.81)(30)}=%s$ m s$^{-1}$。@0：把 40\%% 當作向心力的部分；@1：當作完全失重；@2：把反作用力方向弄錯（$R+mg$）。' % sf(v),
    r'$mg-R=\dfrac{mv^2}{r}$ with $R=0.4mg$, so $0.6g=\dfrac{v^2}{r}$, $v=\sqrt{0.6(9.81)(30)}=%s$ m s$^{-1}$. @0: the 40\%% taken as the centripetal part; @1: treated as completely weightless; @2: direction of the reaction wrong ($R+mg$).' % sf(v)))

# W29 難：由讀數求最高速率
Rr, Ra, t1 = 600.0, 690.0, 2.0
m = Rr / g0
a = (Ra - Rr) / m
v = a * t1
Q.append(mc(T, 3,
    r'一名學生站在升降機內的體重計上。升降機靜止時讀數為 600 N。升降機由靜止開始勻加速向上 2.0 s，期間讀數為 690 N，之後以勻速上升。升降機的勻速率是多少？' + GZ,
    r'A student stands on a bathroom scale in a lift. When the lift is at rest, the reading is 600 N. The lift then accelerates uniformly upwards from rest for 2.0 s, during which the reading is 690 N, and then moves up at constant speed. What is the constant speed of the lift?' + GE,
    sf(v) + ' m s$^{-1}$', [sf((Ra - Rr) / (Ra / g0) * t1) + ' m s$^{-1}$', sf(a) + ' m s$^{-1}$', sf(Ra / m * t1) + ' m s$^{-1}$'],
    r'$m=\dfrac{600}{9.81}=%s$ kg，$a=\dfrac{690-600}{m}=%s$ m s$^{-2}$，$v=at=%s$ m s$^{-1}$。@0：用 690 N 求學生的質量；@1：沒有乘以時間；@2：用總讀數 690 N 求加速度。' % (sf(m), sf(a), sf(v)),
    r'$m=\dfrac{600}{9.81}=%s$ kg, $a=\dfrac{690-600}{m}=%s$ m s$^{-2}$, $v=at=%s$ m s$^{-1}$. @0: the 690 N reading used to find the mass; @1: not multiplied by time; @2: total reading 690 N used to find the acceleration.' % (sf(m), sf(a), sf(v))))

# W30 難：拋物線飛行中放手的球
Q.append(mc(T, 3,
    r'一架飛機作拋物線飛行，在失重階段只受重力作用。一名乘客在機艙中放開一個球，放手時球相對機艙靜止。不計空氣阻力，下列哪些描述正確？\par (1) 球相對機艙保持靜止。\par (2) 球相對地面作拋體運動。\par (3) 球相對地面作勻速直線運動。',
    r'An aircraft performs a parabolic flight and is acted on by gravity only during the weightless phase. A passenger releases a ball in the cabin; the ball is at rest relative to the cabin when released. Neglecting air resistance, which of the following statements are correct?\par (1) The ball remains at rest relative to the cabin.\par (2) The ball undergoes projectile motion relative to the ground.\par (3) The ball moves in a straight line at constant velocity relative to the ground.',
    st('12'), [st('1'), st('2'), st('13')],
    r'球和飛機都只受重力，初速相同、加速度都是 $g$ 向下，所以兩者沿同一條拋物線運動：(1) 相對機艙靜止；(2) 相對地面是拋體運動。(3) 錯誤：球有加速度 $g$，不是勻速。',
    r'The ball and the aircraft are both acted on by gravity only, with the same initial velocity and the same acceleration $g$ downwards, so they move along the same parabola: (1) at rest relative to the cabin; (2) projectile motion relative to the ground. (3) Wrong: the ball has acceleration $g$, not constant velocity.'))

# W31 難：太空站量質量
Q.append(mc(T, 3,
    r'太空人想在繞地球運行的太空站內量度一件儀器的質量。下列哪一個方法可行？',
    r'An astronaut wants to measure the mass of an instrument in a space station orbiting the Earth. Which of the following methods works?',
    ('用已知大小的力推動儀器，量度它的加速度，再用 $F=ma$ 計算', 'Push the instrument with a force of known size, measure its acceleration and calculate using $F=ma$'),
    [('把儀器掛在彈簧秤上，把讀數除以 9.81', 'Hang the instrument on a spring balance and divide the reading by 9.81'),
     ('把儀器放在天平的一邊，與另一邊的標準砝碼比較', 'Put the instrument on one side of a beam balance and compare it with standard masses on the other side'),
     ('量度儀器的體積', 'Measure the volume of the instrument')],
    r'在太空站內儀器的視重為零，彈簧秤讀數及天平都要依靠重量（視重），所以 @0、@1 不可行；@2 只知體積，不知密度便不能求質量。質量是慣性的量度，可用 $m=\dfrac{F}{a}$ 求得。',
    r'In the station the apparent weight is zero; a spring balance and a beam balance both rely on (apparent) weight, so @0 and @1 do not work. @2: the volume alone gives no mass without the density. Mass measures inertia and can be found by $m=\dfrac{F}{a}$.'))

# W32 難：讀數小於重量的可能運動
Q.append(mc(T, 3,
    r'一名 60 kg 的學生站在升降機內的體重計上，讀數為 520 N。升降機可能正在怎樣運動？' + GZ + r'\par (1) 向下移動並加速\par (2) 向上移動並減速\par (3) 向下移動並減速',
    r'A 60 kg student stands on a bathroom scale in a lift. The reading is 520 N. How may the lift be moving?' + GE + r'\par (1) Moving downwards and speeding up\par (2) Moving upwards and slowing down\par (3) Moving downwards and slowing down',
    st('12'), [st('1'), st('3'), st('123')],
    r'$mg=%s$ N $>520$ N，所以加速度向下。向下加速 (1) 及向上減速 (2) 的加速度都向下；(3) 向下減速的加速度向上，讀數會大於 $mg$。' % sf(60 * g0),
    r'$mg=%s$ N $>520$ N, so the acceleration is downwards. Speeding up downwards (1) and slowing down upwards (2) both have downward acceleration; (3) slowing down downwards has upward acceleration, giving a reading larger than $mg$.' % sf(60 * g0)))

# W33 難：高度 2R
m = 80
F3 = m * g0 / 9
Q.append(mc(T, 3,
    r'一艘太空船在離地面 $2R$ 的高度繞地球作勻速圓周運動，$R$ 為地球半徑。船內一名 80 kg 的太空人浮着。地面的引力場強度為 9.81 N kg$^{-1}$。太空人所受的地球引力及他的視重分別是多少？',
    r'A spacecraft moves in uniform circular motion around the Earth at a height of $2R$ above the ground, where $R$ is the radius of the Earth. An 80 kg astronaut floats inside. The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$. What are the gravitational force of the Earth on the astronaut and his apparent weight respectively?',
    ('引力 %s N，視重 0' % sf(F3), 'gravitational force %s N, apparent weight 0' % sf(F3)),
    [('引力 0，視重 0', 'gravitational force 0, apparent weight 0'),
     ('引力 %s N，視重 %s N' % (sf(F3), sf(F3)), 'gravitational force %s N, apparent weight %s N' % (sf(F3), sf(F3))),
     ('引力 %s N，視重 0' % sf(m * g0 / 4), 'gravitational force %s N, apparent weight 0' % sf(m * g0 / 4))],
    r'$r=R+2R=3R$，$F=mg_0\left(\dfrac{R}{3R}\right)^2=\dfrac{80(9.81)}{9}=%s$ N；太空人與太空船一同自由下落，視重為 0。@0：以為失重即無引力；@1：以為視重等於引力；@2：用高度 $2R$ 作 $r$。' % sf(F3),
    r'$r=R+2R=3R$, $F=mg_0\left(\dfrac{R}{3R}\right)^2=\dfrac{80(9.81)}{9}=%s$ N; the astronaut falls freely with the craft, so the apparent weight is 0. @0: weightless taken as no gravity; @1: apparent weight taken as equal to gravity; @2: height $2R$ used as $r$.' % sf(F3)))

# =====================================================================
# weightless SQ 20
# =====================================================================
# WSQ1 易：太空站圖
Q.append(sq(T, 1,
    r'下圖顯示一個太空站繞地球作勻速圓周運動（不按比例）。一名太空人在太空站內浮着。',
    r'The figure shows a space station moving in uniform circular motion around the Earth (not to scale). An astronaut floats inside the station.',
    [P(1, 2, r'太空人有沒有受到地球引力？', r'Is the astronaut acted on by the Earth’s gravitational force?',
       r'有（引力提供他繞地球運動的向心力）\quad 1', r'Yes (gravity provides the centripetal force for his motion around the Earth) \quad 1', '1'),
     P(1, 2, r'寫出太空人所受引力的方向。', r'State the direction of the gravitational force on the astronaut.',
       r'指向地心 \quad 1', r'Towards the centre of the Earth \quad 1', '1'),
     P(2, 3, r'解釋為何太空人感到失重。', r'Explain why the astronaut feels weightless.',
       r'太空人與太空站以相同的加速度（向心加速度）一同向地球下落 \quad 1\\ 地板無需對太空人施力，所以他的視重為零 \quad 1',
       r'The astronaut and the station fall towards the Earth together with the same (centripetal) acceleration \quad 1\\ The floor need not exert any force on him, so his apparent weight is zero \quad 1', '1+1')],
    **figs(orbit, 'iss', None, None)))

# WSQ2 易：升降機體重計
m, a = 50.0, 1.2
Q.append(sq(T, 1,
    r'一名 50 kg 的學生站在升降機內的體重計上（見下圖）。' + GZ,
    r'A 50 kg student stands on a bathroom scale in a lift (see the figure).' + GE,
    [P(1, 2, r'升降機靜止時，體重計的讀數是多少？', r'What is the reading of the scale when the lift is at rest?',
       r'$R=mg=50(9.81)=%s$ N \quad 1A' % sf(m * g0), r'$R=mg=50(9.81)=%s$ N \quad 1A' % sf(m * g0), '1A'),
     P(2, 3, r'升降機以 1.2 m s$^{-2}$ 的加速度向上加速。求體重計的讀數。', r'The lift accelerates upwards at 1.2 m s$^{-2}$. Find the reading of the scale.',
       r'$R-mg=ma$ \quad 1M\\ $R=50(9.81+1.2)=%s$ N \quad 1A' % sf(m * (g0 + a)),
       r'$R-mg=ma$ \quad 1M\\ $R=50(9.81+1.2)=%s$ N \quad 1A' % sf(m * (g0 + a)), '1M+1A'),
     P(2, 3, r'若纜索斷了，升降機自由下落，體重計的讀數是多少？解釋你的答案。', r'If the cable breaks and the lift falls freely, what is the reading of the scale? Explain your answer.',
       r'讀數為 0 \quad 1\\ 學生和體重計的加速度都是 $g$，體重計無需支撐學生 \quad 1',
       r'The reading is 0 \quad 1\\ The student and the scale both accelerate at $g$, so the scale need not support the student \quad 1', '1+1')],
    **figs(lift, 'scale')))

# WSQ3 易：有孔水瓶
Q.append(sq(T, 1,
    r'一個膠水瓶近底部有一個小孔。學生把瓶注滿水並拿着不動，水從小孔射出（見下圖）。',
    r'A plastic bottle has a small hole near its bottom. A student fills it with water and holds it still. Water spurts out of the hole (see the figure).',
    [P(2, 3, r'學生放手讓瓶自由下落（不計空氣阻力）。描述下落期間小孔有甚麼現象。', r'The student releases the bottle so that it falls freely (neglect air resistance). Describe what happens at the hole during the fall.',
       r'水停止從小孔流出 \quad 1\\ 水與瓶以相同加速度 $g$ 下落，水相對瓶沒有運動 \quad 1',
       r'Water stops flowing out of the hole \quad 1\\ The water and the bottle fall with the same acceleration $g$, so the water does not move relative to the bottle \quad 1', '1+1'),
     P(2, 3, r'若學生把瓶向上拋，瓶在上升期間，水會否從小孔流出？解釋你的答案。', r'If the student throws the bottle upwards, will water flow out of the hole while the bottle is rising? Explain your answer.',
       r'不會 \quad 1\\ 瓶離手後只受重力，上升時加速度也是 $g$ 向下，水和瓶仍處於失重狀態 \quad 1',
       r'No \quad 1\\ After leaving the hand the bottle is acted on by gravity only; while rising its acceleration is still $g$ downwards, so the water and the bottle are still weightless \quad 1', '1+1')],
    **figs(bottle)))

# WSQ4 易：拋物線飛行概念
Q.append(sq(T, 1,
    r'下圖顯示一架訓練用飛機的飛行路徑。由 A 至 B，引擎的推力剛好抵消空氣阻力，飛機只受重力作用，沿拋物線運動。',
    r'The figure shows the flight path of a training aircraft. From A to B, the thrust of the engines just cancels the air resistance, so the aircraft is acted on by gravity only and moves along a parabola.',
    [P(1, 2, r'寫出由 A 至 B 期間乘客的加速度。', r'State the acceleration of the passengers from A to B.',
       r'$g$（9.81 m s$^{-2}$），向下 \quad 1', r'$g$ (9.81 m s$^{-2}$), downwards \quad 1', '1'),
     P(2, 3, r'解釋為何乘客在這段時間會浮起來。', r'Explain why the passengers float during this period.',
       r'乘客與飛機以相同的加速度 $g$ 運動 \quad 1\\ 座位／地板無需支撐乘客，視重為零 \quad 1',
       r'The passengers and the aircraft move with the same acceleration $g$ \quad 1\\ The seats/floor need not support them, so the apparent weight is zero \quad 1', '1+1'),
     P(1, 2, r'一名乘客說：「飛機上升時我應該感到更重，只有下降時才會失重。」他說得對嗎？', r'A passenger says, “I should feel heavier while the aircraft is rising; I am weightless only when it falls.” Is he correct?',
       r'不對；由 A 至 B 加速度一直是 $g$ 向下，上升時也失重 \quad 1',
       r'No; from A to B the acceleration is always $g$ downwards, so he is weightless while rising too \quad 1', '1')],
    **figs(flight)))

# WSQ5 易：彈簧秤數據表
m = 2.0
rd = [('A', 19.6), ('B', 23.6), ('C', 15.6), ('D', 0.0)]
aB = 23.6 / m - g0
aC = g0 - 15.6 / m
rows_zh = [('階段', [x[0] for x in rd]), ('讀數 / N', ['%.1f' % x[1] for x in rd])]
rows_en = [('Stage', [x[0] for x in rd]), ('Reading / N', ['%.1f' % x[1] for x in rd])]
Q.append(sq(T, 1,
    r'一個 2.0 kg 的砝碼掛在升降機天花板的彈簧秤上。升降機在 A、B、C、D 四個階段的彈簧秤讀數如下表所示。' + GZ,
    r'A 2.0 kg mass hangs from a spring balance fixed to the ceiling of a lift. The readings of the spring balance in four stages A, B, C and D are shown in the table.' + GE,
    [P(1, 2, r'在哪一個階段，升降機可能靜止或勻速運動？', r'In which stage may the lift be at rest or moving at constant velocity?',
       r'A（讀數 $=mg=19.6$ N）\quad 1', r'A (reading $=mg=19.6$ N) \quad 1', '1'),
     P(2, 3, r'求階段 B 中升降機的加速度，並寫出其方向。', r'Find the acceleration of the lift in stage B and state its direction.',
       r'$T-mg=ma$，$a=\dfrac{23.6}{2.0}-9.81=%s$ m s$^{-2}$ \quad 1M\\ 向上 \quad 1A' % sf(aB, 2),
       r'$T-mg=ma$, $a=\dfrac{23.6}{2.0}-9.81=%s$ m s$^{-2}$ \quad 1M\\ upwards \quad 1A' % sf(aB, 2), '1M+1A'),
     P(1, 2, r'在階段 D，升降機怎樣運動？', r'How is the lift moving in stage D?',
       r'自由下落（加速度為 $g$ 向下）\quad 1', r'Falling freely (acceleration $g$ downwards) \quad 1', '1')],
    fig_zh=table(rows_zh, 2.2, 1.3), fig_en=table(rows_en, 2.6, 1.3)))

# WSQ6 中：讀數–時間圖
m = 60.0
R0 = m * g0
a1 = 1.19
R1 = m * (g0 + a1)
R3 = m * (g0 - a1)
vmax = a1 * 2
dist = 0.5 * vmax * 2 + vmax * 8 + 0.5 * vmax * 2
gsr = grid_graph(6, 5, 2, 50, '$t$ / s', '$R$ / N', lines=[((0, R1), (2, R1)), ((2, R0), (10, R0)), ((10, R3), (12, R3))],
                 dashed=[((2, R1), (2, R0)), ((10, R0), (10, R3))], xfmt='%.0f', yfmt='%.0f', y0=450,
                 labels=[(1.0, R1 + 18, '%.0f N' % R1), (6.0, R0 + 18, '%.1f N' % R0), (11.0, R3 - 18, '%.1f N' % R3)])
Q.append(sq(T, 2,
    r'一名 60 kg 的學生站在升降機內的體重計上。升降機由地下靜止開始向上運動，12 s 後在高層停下。下圖顯示體重計的讀數 $R$ 隨時間 $t$ 的變化。' + GZ,
    r'A 60 kg student stands on a bathroom scale in a lift. The lift starts from rest on the ground floor, moves upwards and stops at an upper floor after 12 s. The graph shows how the reading $R$ of the scale varies with time $t$.' + GE,
    [P(2, 3, r'求首 2 s 內升降機的加速度。', r'Find the acceleration of the lift in the first 2 s.',
       r'$R-mg=ma$ \quad 1M\\ $a=\dfrac{%.0f-%.1f}{60}=%s$ m s$^{-2}$（向上）\quad 1A' % (R1, R0, sf(a1)),
       r'$R-mg=ma$ \quad 1M\\ $a=\dfrac{%.0f-%.1f}{60}=%s$ m s$^{-2}$ (upwards) \quad 1A' % (R1, R0, sf(a1)), '1M+1A'),
     P(3, 4, r'求升降機的最高速率及 12 s 內上升的距離。', r'Find the maximum speed of the lift and the distance it rises in 12 s.',
       r'$v=at=%s\times2=%s$ m s$^{-1}$ \quad 1A\\ 距離 $=\dfrac{1}{2}(%s)(2)+(%s)(8)+\dfrac{1}{2}(%s)(2)$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(a1), sf(vmax), sf(vmax), sf(vmax), sf(vmax), sf(dist)),
       r'$v=at=%s\times2=%s$ m s$^{-1}$ \quad 1A\\ Distance $=\dfrac{1}{2}(%s)(2)+(%s)(8)+\dfrac{1}{2}(%s)(2)$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(a1), sf(vmax), sf(vmax), sf(vmax), sf(vmax), sf(dist)), '1A+1M+1A'),
     P(2, 3, r'學生在哪段時間感到自己「變輕」？解釋你的答案。', r'During which period does the student feel “lighter”? Explain your answer.',
       r'10 s 至 12 s \quad 1\\ 升降機向上減速，加速度向下，體重計對他的反作用力小於他的重量 \quad 1',
       r'From 10 s to 12 s \quad 1\\ The lift slows down while moving up, so the acceleration is downwards and the reaction from the scale is less than his weight \quad 1', '1+1')],
    fig=gsr))

# WSQ7 中：拱橋
m, r, v1 = 900.0, 15.0, 8.0
N1 = m * (g0 - v1 ** 2 / r)
vw = math.sqrt(g0 * r)
Q.append(sq(T, 2,
    r'一輛 900 kg 的汽車駛過拱橋的最高點，該處路面可視為半徑 15 m 的圓弧，O 為圓心（見下圖）。' + GZ,
    r'A 900 kg car passes over the top of a hump-back bridge. The road there can be regarded as a circular arc of radius 15 m with centre O (see the figure).' + GE,
    [P(2, 3, r'汽車在最高點的速率為 8.0 m s$^{-1}$。求路面對汽車的反作用力。', r'The speed of the car at the top is 8.0 m s$^{-1}$. Find the reaction force from the road on the car.',
       r'$mg-R=\dfrac{mv^2}{r}$ \quad 1M\\ $R=900\left(9.81-\dfrac{8.0^2}{15}\right)=%s$ N \quad 1A' % sf(N1),
       r'$mg-R=\dfrac{mv^2}{r}$ \quad 1M\\ $R=900\left(9.81-\dfrac{8.0^2}{15}\right)=%s$ N \quad 1A' % sf(N1), '1M+1A'),
     P(2, 3, r'汽車在最高點的速率是多少時，司機會感到失重？', r'At what speed at the top will the driver feel weightless?',
       r'失重時 $R=0$，$mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81(15)}=%s$ m s$^{-1}$ \quad 1A' % sf(vw),
       r'Weightless when $R=0$: $mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81(15)}=%s$ m s$^{-1}$ \quad 1A' % sf(vw), '1M+1A'),
     P(2, 3, r'解釋為何汽車若以高於 (b) 的速率駛至最高點，汽車會離開路面。', r'Explain why the car leaves the road if it reaches the top at a speed higher than that in (b).',
       r'所需向心力 $\dfrac{mv^2}{r}$ 大於重量 $mg$ \quad 1\\ 路面只能向上推，不能向下拉，重力不足以提供向心力，汽車離開路面 \quad 1',
       r'The required centripetal force $\dfrac{mv^2}{r}$ is greater than the weight $mg$ \quad 1\\ The road can only push up, not pull down, so gravity alone cannot provide it and the car leaves the road \quad 1', '1+1')],
    **figs(hump, '$r=15$ m', '$v$')))

# WSQ8 中：太空站高度 420 km
h, m = 420e3, 68.0
g420 = gh(h)
Q.append(sq(T, 2,
    r'一個太空站在離地面 420 km 的高度繞地球作勻速圓周運動（見下圖，不按比例）。' + CZ,
    r'A space station moves in uniform circular motion around the Earth at a height of 420 km above the ground (see the figure, not to scale). ' + CE,
    [P(2, 3, r'求太空站所在高度的引力場強度。', r'Find the gravitational field strength at the height of the space station.',
       r'$g^{\prime}=\dfrac{GM}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(6.37\times10^6+4.20\times10^5)^2}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % sf(g420),
       r'$g^{\prime}=\dfrac{GM}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(6.37\times10^6+4.20\times10^5)^2}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % sf(g420), '1M+1A'),
     P(1, 2, r'求一名 68 kg 的太空人在太空站內所受的引力。', r'Find the gravitational force on a 68 kg astronaut in the station.',
       r'$F=mg^{\prime}=68(%s)=%s$ N \quad 1A' % (sf(g420), sf(m * g420)), r'$F=mg^{\prime}=68(%s)=%s$ N \quad 1A' % (sf(g420), sf(m * g420)), '1A'),
     P(2, 3, r'太空人說：「我在這裏失重，因為我已經離開了地球引力的範圍。」指出他說法的錯處，並解釋他為何失重。', r'The astronaut says, “I am weightless here because I have left the range of the Earth’s gravity.” Point out the mistake and explain why he is weightless.',
       r'他仍受約 %s N 的引力（約地面的 %s\%%）\quad 1\\ 引力提供向心力，他與太空站一同自由下落，地板對他沒有反作用力 \quad 1' % (sf(m * g420), sf(g420 / g0 * 100, 2)),
       r'He is still acted on by a gravitational force of about %s N (about %s\%% of that on the ground) \quad 1\\ Gravity provides the centripetal force; he falls freely with the station, so the floor exerts no reaction on him \quad 1' % (sf(m * g420), sf(g420 / g0 * 100, 2)), '1+1')],
    **figs(orbit, 'iss', '$R$', '420 km', True)))

# WSQ9 中：落塔
H = 120.0
t = math.sqrt(2 * H / g0)
vb = g0 * t
Q.append(sq(T, 2,
    r'研究人員用落塔做失重實驗：載有儀器的艙由塔頂靜止釋放，在抽成真空的管道內自由下落 120 m（見下圖）。' + GZ,
    r'Researchers use a drop tower for weightlessness experiments. A capsule carrying instruments is released from rest at the top and falls freely for 120 m inside an evacuated tube (see the figure).' + GE,
    [P(2, 3, r'求失重狀態維持的時間。', r'Find how long the weightless condition lasts.',
       r'$s=\dfrac{1}{2}gt^2$，$120=\dfrac{1}{2}(9.81)t^2$ \quad 1M\\ $t=%s$ s \quad 1A' % sf(t),
       r'$s=\dfrac{1}{2}gt^2$, $120=\dfrac{1}{2}(9.81)t^2$ \quad 1M\\ $t=%s$ s \quad 1A' % sf(t), '1M+1A'),
     P(1, 2, r'求艙下落 120 m 時的速率。', r'Find the speed of the capsule after falling 120 m.',
       r'$v=gt=%s$ m s$^{-1}$ \quad 1A' % sf(vb), r'$v=gt=%s$ m s$^{-1}$ \quad 1A' % sf(vb), '1A'),
     P(2, 3, r'解釋為何管道要抽成真空。', r'Explain why the tube is evacuated.',
       r'若有空氣，艙受空氣阻力，加速度小於 $g$ \quad 1\\ 艙內的儀器便要受艙壁／地板支撐，不能完全失重 \quad 1',
       r'With air, the capsule would experience air resistance and its acceleration would be less than $g$ \quad 1\\ The instruments would then need support from the capsule floor, so they would not be completely weightless \quad 1', '1+1')],
    **figs(tower, [('A', 4.6), ('B', 0.6)], [(0.6, 4.6, '120 m')])))

# WSQ10 中：駁斥說法 + 比較
h = 350e3
k = (RE / (RE + h)) ** 2
Q.append(sq(T, 2,
    r'一名學生說：「國際太空站內的太空人失重，是因為太空中沒有引力。」太空站離地面約 350 km。' + CZ,
    r'A student says, “Astronauts in the International Space Station are weightless because there is no gravity in space.” The station is about 350 km above the ground. ' + CE,
    [P(2, 3, r'求太空站所在高度的引力場強度與地面引力場強度之比。', r'Find the ratio of the gravitational field strength at the height of the station to that at the Earth’s surface.',
       r'$\dfrac{g^{\prime}}{g}=\left(\dfrac{R}{R+h}\right)^2=\left(\dfrac{6.37}{6.72}\right)^2$ \quad 1M\\ $=%s$ \quad 1A' % sf(k),
       r'$\dfrac{g^{\prime}}{g}=\left(\dfrac{R}{R+h}\right)^2=\left(\dfrac{6.37}{6.72}\right)^2$ \quad 1M\\ $=%s$ \quad 1A' % sf(k), '1M+1A'),
     P(2, 3, r'根據 (a) 的結果，指出學生說法的錯處，並寫出太空人失重的真正原因。', r'Using the result of (a), point out the mistake in the student’s statement and state the real reason for the astronauts’ weightlessness.',
       r'那裏的引力場強度仍約為地面的 %s\%%，引力並非為零 \quad 1\\ 太空人與太空站一同自由下落（加速度相同），地板沒有反作用力，所以視重為零 \quad 1' % sf(k * 100, 2),
       r'The field strength there is still about %s\%% of that at the surface, so gravity is not zero \quad 1\\ The astronauts fall freely with the station (same acceleration), the floor exerts no reaction, so the apparent weight is zero \quad 1' % sf(k * 100, 2), '1+1'),
     P(2, 3, r'若太空站的引擎啟動，令太空站以 0.50 m s$^{-2}$ 的加速度沿前進方向（與引力垂直）加速，太空人還會完全失重嗎？解釋你的答案。', r'If the engines of the station are switched on so that it accelerates at 0.50 m s$^{-2}$ along its direction of motion (perpendicular to gravity), will the astronauts still be completely weightless? Explain your answer.',
       r'不會 \quad 1\\ 太空站的加速度不再只由引力產生；太空人要靠艙壁／地板推動才能跟上這額外的加速度，所以會被壓向後方的艙壁，有視重（大小為 $ma$，$a=0.50$ m s$^{-2}$） \quad 1',
       r'No \quad 1\\ The station’s acceleration is no longer due to gravity alone; the astronauts need a push from the wall/floor to share this extra acceleration, so they are pressed against the rear wall and have an apparent weight (of size $ma$ with $a=0.50$ m s$^{-2}$) \quad 1', '1+1')]))

# WSQ11 中：拋物線飛行數據
u, th = 180.0, 42.0
uy = u * math.sin(math.radians(th))
tw = 2 * uy / g0
dh = uy ** 2 / (2 * g0)
Q.append(sq(T, 2,
    r'下圖顯示一架飛機作拋物線飛行的路徑。在 A 點，飛機的速度為 180 m s$^{-1}$，與水平成 $42^\circ$ 向上。由 A 至 B，飛機只受重力作用；B 與 A 在同一高度（圖中距離不按比例）。' + GZ,
    r'The figure shows the path of an aircraft in parabolic flight. At A, the velocity of the aircraft is 180 m s$^{-1}$ at $42^\circ$ above the horizontal. From A to B the aircraft is acted on by gravity only; B is at the same height as A (distances in the figure are not to scale).' + GE,
    [P(2, 3, r'求由 A 至 B 所需的時間（即失重時間）。', r'Find the time taken from A to B (i.e. the weightless time).',
       r'$u_y=180\sin42^\circ=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{2u_y}{g}=%s$ s \quad 1A' % (sf(uy), sf(tw)),
       r'$u_y=180\sin42^\circ=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{2u_y}{g}=%s$ s \quad 1A' % (sf(uy), sf(tw)), '1M+1A'),
     P(2, 3, r'求飛機在最高點比 A 高多少。', r'Find how much higher the highest point is than A.',
       r'$0=u_y^2-2gs$ \quad 1M\\ $s=\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1A' % (sf(uy), sf(dh)),
       r'$0=u_y^2-2gs$ \quad 1M\\ $s=\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1A' % (sf(uy), sf(dh)), '1M+1A'),
     P(2, 3, r'解釋為何機師在 A 至 B 期間仍要開動引擎，而不是把引擎完全關掉。', r'Explain why the pilot still keeps the engines running from A to B instead of switching them off completely.',
       r'飛機受空氣阻力 \quad 1\\ 引擎推力抵消空氣阻力，合力才只等於重力，加速度才等於 $g$，乘客才完全失重 \quad 1',
       r'The aircraft experiences air resistance \quad 1\\ The thrust cancels the air resistance so that the net force is just the weight and the acceleration is $g$; only then are the passengers completely weightless \quad 1', '1+1')],
    **figs(flight, '180 m s$^{-1}$', r'$42^\circ$', ang=th)))

# WSQ12 中：彈簧秤讀數大於重量
m, T_ = 2.0, 23.5
a = T_ / m - g0
Q.append(sq(T, 2,
    r'一個 2.0 kg 的砝碼掛在升降機天花板的彈簧秤上（見下圖）。升降機正在向下移動，彈簧秤的讀數為 23.5 N。' + GZ,
    r'A 2.0 kg mass hangs from a spring balance fixed to the ceiling of a lift (see the figure). The lift is moving downwards and the reading of the spring balance is 23.5 N.' + GE,
    [P(2, 3, r'求升降機加速度的大小及方向。', r'Find the magnitude and direction of the acceleration of the lift.',
       r'$T-mg=ma$，$a=\dfrac{23.5}{2.0}-9.81=%s$ m s$^{-2}$ \quad 1M\\ 讀數大於 $mg$，所以方向向上 \quad 1A' % sf(a),
       r'$T-mg=ma$, $a=\dfrac{23.5}{2.0}-9.81=%s$ m s$^{-2}$ \quad 1M\\ The reading is greater than $mg$, so the direction is upwards \quad 1A' % sf(a), '1M+1A'),
     P(1, 2, r'升降機的速率正在增加還是減少？', r'Is the speed of the lift increasing or decreasing?',
       r'加速度向上而運動向下，所以速率減少 \quad 1', r'The acceleration is upwards while the motion is downwards, so the speed is decreasing \quad 1', '1'),
     P(2, 3, r'若升降機的纜索斷了，升降機自由下落，彈簧秤的讀數是多少？解釋你的答案。', r'If the cable of the lift breaks and the lift falls freely, what is the reading of the spring balance? Explain your answer.',
       r'0 \quad 1\\ 砝碼與升降機的加速度都是 $g$，彈簧無需拉着砝碼 \quad 1',
       r'0 \quad 1\\ The mass and the lift both accelerate at $g$, so the spring need not pull the mass \quad 1', '1+1')],
    **figs(lift, 'spring', None, True, '2.0 kg')))

# WSQ13 中：以 kg 顯示的體重計
m, r1 = 52.0, 46.0
a = g0 * (m - r1) / m
r3 = m * (g0 + a) / g0
rows_zh = [('階段', ['起步', '中段', '停下前']), ('讀數 / kg', ['46.0', '52.0', '?'])]
rows_en = [('Stage', ['starting', 'middle', 'stopping']), ('Reading / kg', ['46.0', '52.0', '?'])]
Q.append(sq(T, 2,
    r'一名 52.0 kg 的學生帶着一個以「kg」顯示讀數的體重計乘升降機由高層落到地下。體重計的讀數 $=\dfrac{\text{體重計所受的壓力}}{9.81}$。下表是他記錄的讀數；升降機在起步及停下前的加速度大小相同。' + GZ,
    r'A 52.0 kg student takes a bathroom scale that displays readings in “kg” into a lift going down from an upper floor to the ground floor. Reading $=\dfrac{\text{force on the scale}}{9.81}$. The table shows his readings; the magnitude of the acceleration of the lift is the same when starting and when stopping.' + GE,
    [P(1, 2, r'在起步時，讀數變為 46.0 kg。學生的質量有沒有改變？', r'When starting, the reading becomes 46.0 kg. Has the mass of the student changed?',
       r'沒有；改變的是體重計對他的反作用力（視重），質量不變 \quad 1', r'No; what changes is the reaction from the scale (apparent weight); his mass is unchanged \quad 1', '1'),
     P(2, 3, r'求升降機起步時的加速度。', r'Find the acceleration of the lift when starting.',
       r'$mg-R=ma$，$R=46.0(9.81)$ \quad 1M\\ $a=\dfrac{(52.0-46.0)(9.81)}{52.0}=%s$ m s$^{-2}$（向下）\quad 1A' % sf(a),
       r'$mg-R=ma$, $R=46.0(9.81)$ \quad 1M\\ $a=\dfrac{(52.0-46.0)(9.81)}{52.0}=%s$ m s$^{-2}$ (downwards) \quad 1A' % sf(a), '1M+1A'),
     P(2, 3, r'求表中「停下前」的讀數。', r'Find the reading for “stopping” in the table.',
       r'向下減速，加速度向上：$R=m(g+a)$ \quad 1M\\ 讀數 $=\dfrac{52.0(9.81+%s)}{9.81}=%s$ kg \quad 1A' % (sf(a), sf(r3)),
       r'Slowing down while moving down, so the acceleration is upwards: $R=m(g+a)$ \quad 1M\\ Reading $=\dfrac{52.0(9.81+%s)}{9.81}=%s$ kg \quad 1A' % (sf(a), sf(r3)), '1M+1A')],
    fig_zh=table(rows_zh, 2.2, 1.6), fig_en=table(rows_en, 2.6, 1.6)))

# WSQ14 中：太空站內的蠟燭
Q.append(sq(T, 2,
    r'在地球上，蠟燭的火焰呈尖長形，因為火焰旁的熱空氣密度較低而上升，形成對流。在繞地球運行的太空站內點燃蠟燭，火焰卻呈球形，而且很快便熄滅。',
    r'On the Earth, a candle flame is long and pointed because the hot air near the flame is less dense and rises, setting up convection. When a candle is lit in a space station orbiting the Earth, the flame is spherical and goes out very soon.',
    [P(2, 3, r'解釋為何在太空站內熱空氣不會上升。', r'Explain why the hot air does not rise in the space station.',
       r'太空站內所有物件（包括空氣）都處於失重狀態 \quad 1\\ 冷空氣不會因較重而下沉、把熱空氣推上去，所以沒有對流 \quad 1',
       r'Everything in the station (including the air) is weightless \quad 1\\ The cooler air does not sink because of its weight to push the hot air up, so there is no convection \quad 1', '1+1'),
     P(1, 2, r'由此解釋為何火焰很快熄滅。', r'Hence explain why the flame goes out soon.',
       r'沒有對流把新鮮空氣（氧）帶到火焰，燃燒產生的氣體也積聚在火焰周圍 \quad 1',
       r'Without convection, fresh air (oxygen) is not carried to the flame and the combustion gases build up around it \quad 1', '1'),
     P(2, 3, r'在地球上用繩把一個小球吊起，把球拉開少許後放手，球會來回擺動。在太空站內做同樣的事，球會怎樣？解釋你的答案。', r'On the Earth, a small ball hung on a string swings to and fro after being pulled aside and released. What happens if the same is done in the space station? Explain your answer.',
       r'球放手後不會擺動，停在原位 \quad 1\\ 球處於失重狀態，相對太空站沒有把它拉回中間位置的力 \quad 1',
       r'The ball does not swing; it stays where it is released \quad 1\\ The ball is weightless, so relative to the station there is no force pulling it back to the middle position \quad 1', '1+1')]))

# WSQ15 中：跳樓機
m, h1, h2 = 50.0, 30.0, 15.0
t1 = math.sqrt(2 * h1 / g0)
v = math.sqrt(2 * g0 * h1)
ab = v ** 2 / (2 * h2)
Rb = m * (g0 + ab)
Q.append(sq(T, 2,
    r'遊樂場的「跳樓機」把座位升到 A 點，然後由靜止釋放，座位自由下落 30.0 m 到 B 點，之後以勻減速度在 15.0 m 內停在 C 點（見下圖）。一名 50.0 kg 的乘客坐在座位上。不計空氣阻力。' + GZ,
    r'A “drop ride” in an amusement park raises the seats to point A and releases them from rest. The seats fall freely for 30.0 m to point B, then decelerate uniformly and stop at point C within 15.0 m (see the figure). A 50.0 kg rider sits on a seat. Neglect air resistance.' + GE,
    [P(2, 3, r'求乘客失重的時間及在 B 點的速率。', r'Find the time for which the rider is weightless and the speed at B.',
       r'$t=\sqrt{\dfrac{2(30.0)}{9.81}}=%s$ s \quad 1A\\ $v=\sqrt{2(9.81)(30.0)}=%s$ m s$^{-1}$ \quad 1A' % (sf(t1), sf(v)),
       r'$t=\sqrt{\dfrac{2(30.0)}{9.81}}=%s$ s \quad 1A\\ $v=\sqrt{2(9.81)(30.0)}=%s$ m s$^{-1}$ \quad 1A' % (sf(t1), sf(v)), '1A+1A'),
     P(3, 4, r'求由 B 至 C 期間座位對乘客的力。', r'Find the force from the seat on the rider from B to C.',
       r'$0=v^2-2as$，$a=\dfrac{%s^2}{2(15.0)}=%s$ m s$^{-2}$（向上）\quad 1M\\ $R-mg=ma$ \quad 1M\\ $R=50.0(9.81+%s)=%s$ N \quad 1A' % (sf(v), sf(ab), sf(ab), sf(Rb)),
       r'$0=v^2-2as$, $a=\dfrac{%s^2}{2(15.0)}=%s$ m s$^{-2}$ (upwards) \quad 1M\\ $R-mg=ma$ \quad 1M\\ $R=50.0(9.81+%s)=%s$ N \quad 1A' % (sf(v), sf(ab), sf(ab), sf(Rb)), '1M+1M+1A'),
     P(1, 2, r'由 B 至 C 期間，乘客的視重是他真實重量的多少倍？', r'From B to C, the apparent weight of the rider is how many times his true weight?',
       r'$\dfrac{%s}{50.0(9.81)}=%s$ 倍 \quad 1A' % (sf(Rb), sf(Rb / (m * g0), 2)), r'$\dfrac{%s}{50.0(9.81)}=%s$ times \quad 1A' % (sf(Rb), sf(Rb / (m * g0), 2)), '1A')],
    **figs(tower, [('A', 4.6), ('B', 1.6), ('C', 0.1)], [(1.6, 4.6, '30.0 m'), (0.1, 1.6, '15.0 m')])))

# WSQ16 中：太空站「下落但不撞地」
h = 400e3
r = RE + h
v = math.sqrt(g400 * r)
Q.append(sq(T, 2,
    r'一個太空站在離地面 400 km 的高度繞地球作勻速圓周運動（見下圖，不按比例）。該高度的引力場強度為 %s。地球半徑為 $6.37\times10^6$ m。' % NK(g400),
    r'A space station moves in uniform circular motion around the Earth at a height of 400 km above the ground (see the figure, not to scale). The gravitational field strength at that height is %s. The radius of the Earth is $6.37\times10^6$ m.' % NK(g400),
    [P(3, 4, r'太空站的向心加速度等於該處的引力場強度。由此求太空站的速率。', r'The centripetal acceleration of the station equals the gravitational field strength there. Hence find the speed of the station.',
       r'$\dfrac{v^2}{r}=g^{\prime}$ \quad 1M\\ $r=6.37\times10^6+4.00\times10^5=6.77\times10^6$ m \quad 1M\\ $v=\sqrt{(%s)(6.77\times10^6)}=%s$ m s$^{-1}$ \quad 1A' % (sf(g400), sf(v)),
       r'$\dfrac{v^2}{r}=g^{\prime}$ \quad 1M\\ $r=6.37\times10^6+4.00\times10^5=6.77\times10^6$ m \quad 1M\\ $v=\sqrt{(%s)(6.77\times10^6)}=%s$ m s$^{-1}$ \quad 1A' % (sf(g400), sf(v)), '1M+1M+1A'),
     P(2, 3, r'有人說太空站「一直向地球下落，卻永遠不會撞到地面」。解釋這個說法。', r'Someone says the station is “always falling towards the Earth but never hits the ground”. Explain this statement.',
       r'太空站的加速度指向地心，速度不斷轉向地球，即一直在「下落」\quad 1\\ 但它的水平速率足夠大，地面向下彎曲的程度與它下落的程度相同，所以與地面的距離不變 \quad 1',
       r'The station’s acceleration is towards the Earth’s centre, so its velocity keeps turning towards the Earth, i.e. it keeps “falling” \quad 1\\ But its sideways speed is so large that the ground curves away as fast as it falls, so its distance from the ground stays the same \quad 1', '1+1'),
     P(1, 2, r'由此解釋為何太空站內的太空人感到失重。', r'Hence explain why the astronauts in the station feel weightless.',
       r'太空人與太空站一同「下落」，加速度相同，地板對他們沒有反作用力 \quad 1',
       r'The astronauts “fall” together with the station with the same acceleration, so the floor exerts no reaction on them \quad 1', '1')],
    **figs(orbit, 'iss', '$R$', '400 km')))

# WSQ17 難：v–t 圖求讀數
m = 45.0
a1, a3 = 3.0 / 2, 3.0 / 3
Rk = [m * (g0 + a1), m * g0, m * (g0 - a3)]
dist = 0.5 * 3 * 2 + 3 * 4 + 0.5 * 3 * 3
gvt = grid_graph(9, 6, 1, 0.5, '$t$ / s', r'$v$ / m s$^{-1}$', lines=[((0, 0), (2, 3)), ((2, 3), (6, 3)), ((6, 3), (9, 0))], xfmt='%.0f', yfmt='%.1f')
ad = g0
Q.append(sq(T, 3,
    r'一名 45.0 kg 的乘客站在升降機內的體重計上。升降機由靜止開始向上運動，下圖是它的速度–時間線圖（向上為正）。' + GZ,
    r'A 45.0 kg passenger stands on a bathroom scale in a lift. The lift starts from rest and moves upwards. The graph is its velocity–time graph (upwards positive).' + GE,
    [P(3, 4, r'求 0–2 s、2–6 s 及 6–9 s 三段時間內體重計的讀數。', r'Find the readings of the scale during 0–2 s, 2–6 s and 6–9 s.',
       r'$a_1=\dfrac{3.0}{2}=1.5$ m s$^{-2}$，$a_3=-\dfrac{3.0}{3}=-1.0$ m s$^{-2}$ \quad 1M\\ 0–2 s：$R=45.0(9.81+1.5)=%s$ N；2–6 s：$R=%s$ N \quad 1A\\ 6–9 s：$R=45.0(9.81-1.0)=%s$ N \quad 1A' % (sf(Rk[0]), sf(Rk[1]), sf(Rk[2])),
       r'$a_1=\dfrac{3.0}{2}=1.5$ m s$^{-2}$, $a_3=-\dfrac{3.0}{3}=-1.0$ m s$^{-2}$ \quad 1M\\ 0–2 s: $R=45.0(9.81+1.5)=%s$ N; 2–6 s: $R=%s$ N \quad 1A\\ 6–9 s: $R=45.0(9.81-1.0)=%s$ N \quad 1A' % (sf(Rk[0]), sf(Rk[1]), sf(Rk[2])), '1M+1A+1A'),
     P(2, 3, r'求升降機在 9 s 內上升的距離。', r'Find the distance risen by the lift in 9 s.',
       r'距離 $=$ 線下面積 $=\dfrac{1}{2}(2)(3.0)+(4)(3.0)+\dfrac{1}{2}(3)(3.0)$ \quad 1M\\ $=%s$ m \quad 1A' % sf(dist),
       r'Distance $=$ area under the graph $=\dfrac{1}{2}(2)(3.0)+(4)(3.0)+\dfrac{1}{2}(3)(3.0)$ \quad 1M\\ $=%s$ m \quad 1A' % sf(dist), '1M+1A'),
     P(2, 3, r'若要乘客在減速階段感到完全失重，升降機減速度的大小須是多少？在這情況下由 3.0 m s$^{-1}$ 減速至停下需時多少？', r'For the passenger to feel completely weightless during the deceleration, what must the magnitude of the deceleration be? How long would it then take to slow down from 3.0 m s$^{-1}$ to rest?',
       r'$R=0$ 時 $a=g=9.81$ m s$^{-2}$ \quad 1\\ $t=\dfrac{3.0}{9.81}=%s$ s \quad 1A' % sf(3.0 / ad),
       r'$R=0$ requires $a=g=9.81$ m s$^{-2}$ \quad 1\\ $t=\dfrac{3.0}{9.81}=%s$ s \quad 1A' % sf(3.0 / ad), '1+1A')],
    fig=gvt))

# WSQ18 難：拱橋飛離路面
r, v = 12.0, 13.0
need = v ** 2 / r
vmax = math.sqrt(g0 * r)
Q.append(sq(T, 3,
    r'一輛汽車以 13.0 m s$^{-1}$ 的速率駛至拱橋的最高點，該處路面可視為半徑 12.0 m 的圓弧，O 為圓心（見下圖）。' + GZ,
    r'A car reaches the top of a hump-back bridge at a speed of 13.0 m s$^{-1}$. The road there can be regarded as a circular arc of radius 12.0 m with centre O (see the figure).' + GE,
    [P(3, 4, r'以計算說明汽車在最高點會離開路面。', r'Show by calculation that the car will leave the road at the top.',
       r'保持在圓弧上所需的向心加速度 $=\dfrac{v^2}{r}=\dfrac{13.0^2}{12.0}=%s$ m s$^{-2}$ \quad 1M\\ 重力最多只能提供 $g=9.81$ m s$^{-2}$ 的加速度（路面不能向下拉車）\quad 1\\ $%s>9.81$，所以汽車離開路面 \quad 1' % (sf(need), sf(need)),
       r'Centripetal acceleration needed to stay on the arc $=\dfrac{v^2}{r}=\dfrac{13.0^2}{12.0}=%s$ m s$^{-2}$ \quad 1M\\ Gravity can provide at most $g=9.81$ m s$^{-2}$ (the road cannot pull the car down) \quad 1\\ $%s>9.81$, so the car leaves the road \quad 1' % (sf(need), sf(need)), '1M+1+1'),
     P(2, 3, r'汽車離開路面後在空中運動（不計空氣阻力）。解釋為何司機在這段時間感到失重。', r'After leaving the road the car moves through the air (neglect air resistance). Explain why the driver feels weightless during this time.',
       r'汽車和司機都只受重力，作拋體運動，加速度都是 $g$ \quad 1\\ 座位無需對司機施力，視重為零 \quad 1',
       r'The car and the driver are acted on by gravity only and undergo projectile motion, both with acceleration $g$ \quad 1\\ The seat need not exert a force on the driver, so the apparent weight is zero \quad 1', '1+1'),
     P(1, 2, r'汽車在最高點的速率最多是多少，才不會離開路面？', r'What is the maximum speed at the top for the car not to leave the road?',
       r'$v=\sqrt{gr}=\sqrt{9.81(12.0)}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax), r'$v=\sqrt{gr}=\sqrt{9.81(12.0)}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax), '1A')],
    **figs(hump, '$r=12.0$ m', '13.0 m s$^{-1}$')))

# WSQ19 難：g = g0/4 的軌道
m = 72.0
gq = g0 / 4
Fq = m * gq
Q.append(sq(T, 3,
    r'一艘太空船在某高度繞地球作勻速圓周運動，該處的引力場強度是地面的 $\dfrac{1}{4}$。地面的引力場強度為 9.81 N kg$^{-1}$，地球半徑為 $R$。船內一名 72.0 kg 的太空人說：「這裏的 $g$ 只有地面的四分之一，所以我的視重也是我在地面重量的四分之一。」',
    r'A spacecraft moves in uniform circular motion around the Earth at a height where the gravitational field strength is $\dfrac{1}{4}$ of that at the surface. The field strength at the surface is 9.81 N kg$^{-1}$ and the radius of the Earth is $R$. A 72.0 kg astronaut inside says, “$g$ here is only a quarter of that on the ground, so my apparent weight is also a quarter of my weight on the ground.”',
    [P(2, 3, r'求太空船離地面的高度（以 $R$ 表示）。', r'Find the height of the spacecraft above the ground in terms of $R$.',
       r'$\left(\dfrac{R}{r}\right)^2=\dfrac{1}{4}$，$r=2R$ \quad 1M\\ 高度 $=2R-R=R$ \quad 1A',
       r'$\left(\dfrac{R}{r}\right)^2=\dfrac{1}{4}$, $r=2R$ \quad 1M\\ Height $=2R-R=R$ \quad 1A', '1M+1A'),
     P(1, 2, r'求太空人所受的引力。', r'Find the gravitational force on the astronaut.',
       r'$F=72.0\times\dfrac{9.81}{4}=%s$ N \quad 1A' % sf(Fq), r'$F=72.0\times\dfrac{9.81}{4}=%s$ N \quad 1A' % sf(Fq), '1A'),
     P(3, 4, r'評論太空人的說法，並寫出他的加速度。', r'Comment on the astronaut’s statement and state his acceleration.',
       r'說法錯誤；他所受的「引力」才是地面重量的四分之一 \quad 1\\ 他與太空船一同自由下落，地板沒有反作用力，視重為零 \quad 1\\ 加速度 $=\dfrac{9.81}{4}=%s$ m s$^{-2}$，指向地心 \quad 1' % sf(gq),
       r'The statement is wrong; it is the gravitational force that is a quarter of his weight on the ground \quad 1\\ He falls freely with the craft, the floor exerts no reaction, so his apparent weight is zero \quad 1\\ Acceleration $=\dfrac{9.81}{4}=%s$ m s$^{-2}$, towards the centre of the Earth \quad 1' % sf(gq), '1+1+1')]))

# WSQ20 難：赤道上的視重與地球自轉
m = 60.0
Tday = 86400.0
w = 2 * math.pi / Tday
ac = w ** 2 * RE
Req = m * (g0 - ac)
Tw = 2 * math.pi * math.sqrt(RE / g0)
Q.append(sq(T, 3,
    r'地球每 24 小時自轉一周。一名 60.0 kg 的學生站在赤道上的 P 點（見下圖），隨地球自轉作勻速圓周運動。地球半徑 $R=6.37\times10^6$ m，地面的引力場強度取 9.81 N kg$^{-1}$。',
    r'The Earth rotates once every 24 hours. A 60.0 kg student stands at point P on the equator (see the figure) and moves in uniform circular motion with the Earth. Radius of the Earth $R=6.37\times10^6$ m; take the gravitational field strength at the surface as 9.81 N kg$^{-1}$.',
    [P(2, 3, r'求學生隨地球自轉的向心加速度。', r'Find the centripetal acceleration of the student due to the Earth’s rotation.',
       r'$v=\dfrac{2\pi R}{T}=\dfrac{2\pi(6.37\times10^6)}{24\times3600}=%s$ m s$^{-1}$ \quad 1M\\ $a=\dfrac{v^2}{R}=%s$ m s$^{-2}$ \quad 1A' % (sf(w * RE), sf(ac)),
       r'$v=\dfrac{2\pi R}{T}=\dfrac{2\pi(6.37\times10^6)}{24\times3600}=%s$ m s$^{-1}$ \quad 1M\\ $a=\dfrac{v^2}{R}=%s$ m s$^{-2}$ \quad 1A' % (sf(w * RE), sf(ac)), '1M+1A'),
     P(2, 3, r'求學生站在體重計上時的讀數。', r'Find the reading when the student stands on a bathroom scale.',
       r'$mg-R=ma$ \quad 1M\\ $R=60.0(9.81-%s)=%s$ N \quad 1A' % (sf(ac), sf(Req)),
       r'$mg-R=ma$ \quad 1M\\ $R=60.0(9.81-%s)=%s$ N \quad 1A' % (sf(ac), sf(Req)), '1M+1A'),
     P(3, 4, r'若地球自轉加快，赤道上的人會在自轉周期縮短至某個值時感到失重。求這個周期（以小時表示）。', r'If the Earth rotated faster, people on the equator would feel weightless when the period of rotation became a certain value. Find this period in hours.',
       r'失重時 $R=0$：$g=\dfrac{4\pi^2R}{T^2}$ \quad 1M\\ $T=2\pi\sqrt{\dfrac{6.37\times10^6}{9.81}}=%s$ s \quad 1A\\ $=%s$ 小時 \quad 1A' % (sf(Tw), sf(Tw / 3600)),
       r'Weightless when $R=0$: $g=\dfrac{4\pi^2R}{T^2}$ \quad 1M\\ $T=2\pi\sqrt{\dfrac{6.37\times10^6}{9.81}}=%s$ s \quad 1A\\ $=%s$ hours \quad 1A' % (sf(Tw), sf(Tw / 3600)), '1M+1A+1A')],
    **figs(earth_rot)))

# =====================================================================
# weightless S 13
# =====================================================================
m, a = 64.0, 0.80
Q.append(s(T, 1, 2, 3,
    r'一名 64.0 kg 的學生站在升降機內的體重計上，升降機以 0.80 m s$^{-2}$ 的加速度向上加速。求體重計的讀數。' + GZ,
    r'A 64.0 kg student stands on a bathroom scale in a lift accelerating upwards at 0.80 m s$^{-2}$. Find the reading of the scale.' + GE,
    r'$R-mg=ma$ \quad 1M\\ $R=64.0(9.81+0.80)=%s$ N \quad 1A' % sf(m * (g0 + a)),
    r'$R-mg=ma$ \quad 1M\\ $R=64.0(9.81+0.80)=%s$ N \quad 1A' % sf(m * (g0 + a))))

H = 80.0
Q.append(s(T, 1, 2, 3,
    r'一個實驗艙由靜止開始在真空管道內自由下落 80.0 m。求艙內儀器處於失重狀態的時間。' + GZ,
    r'An experimental capsule falls freely from rest through 80.0 m in an evacuated tube. Find the time for which the instruments inside are weightless.' + GE,
    r'$80.0=\dfrac{1}{2}(9.81)t^2$ \quad 1M\\ $t=%s$ s \quad 1A' % sf(math.sqrt(2 * H / g0)),
    r'$80.0=\dfrac{1}{2}(9.81)t^2$ \quad 1M\\ $t=%s$ s \quad 1A' % sf(math.sqrt(2 * H / g0))))

r = 32.0
Q.append(s(T, 1, 2, 3,
    r'一輛汽車駛過拱橋的最高點，該處路面可視為半徑 32.0 m 的圓弧。求汽車在最高點的速率是多少時，乘客感到失重。' + GZ,
    r'A car passes over the top of a hump-back bridge, where the road can be regarded as a circular arc of radius 32.0 m. Find the speed at the top at which the passengers feel weightless.' + GE,
    r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81(32.0)}=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(g0 * r)),
    r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81(32.0)}=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(g0 * r))))

m, a = 70.0, 1.5
Q.append(s(T, 1, 2, 3,
    r'一名 70.0 kg 的乘客站在升降機內的體重計上。升降機正向下移動，並以 1.5 m s$^{-2}$ 的減速度減速。求體重計的讀數。' + GZ,
    r'A 70.0 kg passenger stands on a bathroom scale in a lift. The lift is moving downwards and slowing down with a deceleration of 1.5 m s$^{-2}$. Find the reading of the scale.' + GE,
    r'向下減速，加速度向上：$R-mg=ma$ \quad 1M\\ $R=70.0(9.81+1.5)=%s$ N \quad 1A' % sf(m * (g0 + a)),
    r'Slowing down while moving down, so the acceleration is upwards: $R-mg=ma$ \quad 1M\\ $R=70.0(9.81+1.5)=%s$ N \quad 1A' % sf(m * (g0 + a))))

m, R_ = 58.0, 500.0
a = g0 - R_ / m
Q.append(s(T, 2, 2, 3,
    r'一名 58.0 kg 的學生站在升降機內的體重計上，讀數為 500 N。求升降機加速度的大小及方向。' + GZ,
    r'A 58.0 kg student stands on a bathroom scale in a lift. The reading is 500 N. Find the magnitude and direction of the acceleration of the lift.' + GE,
    r'$mg-R=ma$ \quad 1M\\ $a=9.81-\dfrac{500}{58.0}=%s$ m s$^{-2}$，向下 \quad 1A' % sf(a),
    r'$mg-R=ma$ \quad 1M\\ $a=9.81-\dfrac{500}{58.0}=%s$ m s$^{-2}$, downwards \quad 1A' % sf(a)))

m, h = 72.0, 380e3
Fg = m * gh(h)
Q.append(s(T, 2, 2, 3,
    r'一名 72.0 kg 的太空人在離地面 380 km 的太空站內浮着。求他所受的地球引力。' + CZ,
    r'A 72.0 kg astronaut floats in a space station 380 km above the ground. Find the gravitational force of the Earth on him. ' + CE,
    r'$F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(72.0)}{(6.37\times10^6+3.80\times10^5)^2}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(Fg),
    r'$F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(72.0)}{(6.37\times10^6+3.80\times10^5)^2}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(Fg)))

tw = 25.0
uy = g0 * tw / 2
Q.append(s(T, 2, 2, 3,
    r'一架飛機作拋物線飛行，失重階段維持 25.0 s，期間飛機只受重力作用，而且開始和結束時在同一高度。求失重階段開始時飛機速度的豎直分量。' + GZ,
    r'An aircraft performs a parabolic flight. The weightless phase lasts 25.0 s, during which the aircraft is acted on by gravity only, and it starts and ends at the same height. Find the vertical component of the velocity of the aircraft at the start of the weightless phase.' + GE,
    r'到達最高點需時 $\dfrac{25.0}{2}=12.5$ s，$0=u_y-gt$ \quad 1M\\ $u_y=9.81(12.5)=%s$ m s$^{-1}$ \quad 1A' % sf(uy),
    r'Time to the highest point $=\dfrac{25.0}{2}=12.5$ s, $0=u_y-gt$ \quad 1M\\ $u_y=9.81(12.5)=%s$ m s$^{-1}$ \quad 1A' % sf(uy)))

t = 3.0
Q.append(s(T, 2, 3, 4,
    r'跳樓機的座位由靜止釋放，乘客失重 3.0 s 後座位才開始減速。不計空氣阻力，求座位在失重期間下落的距離及 3.0 s 時的速率。' + GZ,
    r'The seats of a drop ride are released from rest. The riders are weightless for 3.0 s before the seats start to slow down. Neglecting air resistance, find the distance fallen during the weightless period and the speed at 3.0 s.' + GE,
    r'$s=\dfrac{1}{2}gt^2=\dfrac{1}{2}(9.81)(3.0)^2$ \quad 1M\\ $=%s$ m \quad 1A\\ $v=gt=%s$ m s$^{-1}$ \quad 1A' % (sf(0.5 * g0 * t ** 2), sf(g0 * t)),
    r'$s=\dfrac{1}{2}gt^2=\dfrac{1}{2}(9.81)(3.0)^2$ \quad 1M\\ $=%s$ m \quad 1A\\ $v=gt=%s$ m s$^{-1}$ \quad 1A' % (sf(0.5 * g0 * t ** 2), sf(g0 * t))))

m, rk = 48.0, 42.0
a = g0 * (m - rk) / m
Q.append(s(T, 2, 2, 3,
    r'一個體重計以「kg」顯示讀數（讀數 $=\dfrac{\text{所受壓力}}{9.81}$）。一名 48.0 kg 的學生站在升降機內的這個體重計上，讀數為 42.0 kg。求升降機加速度的大小及方向。' + GZ,
    r'A bathroom scale displays readings in “kg” (reading $=\dfrac{\text{force on it}}{9.81}$). A 48.0 kg student stands on this scale in a lift and the reading is 42.0 kg. Find the magnitude and direction of the acceleration of the lift.' + GE,
    r'$mg-R=ma$，$R=42.0(9.81)$ \quad 1M\\ $a=\dfrac{(48.0-42.0)(9.81)}{48.0}=%s$ m s$^{-2}$，向下 \quad 1A' % sf(a),
    r'$mg-R=ma$, $R=42.0(9.81)$ \quad 1M\\ $a=\dfrac{(48.0-42.0)(9.81)}{48.0}=%s$ m s$^{-2}$, downwards \quad 1A' % sf(a)))

m, v, r = 1100.0, 10.0, 18.0
Nn = m * (g0 - v ** 2 / r)
Q.append(s(T, 2, 2, 3,
    r'一輛 1100 kg 的汽車以 10.0 m s$^{-1}$ 的速率駛過拱橋的最高點，該處路面可視為半徑 18.0 m 的圓弧。求路面對汽車的反作用力。' + GZ,
    r'A 1100 kg car passes over the top of a hump-back bridge at 10.0 m s$^{-1}$. The road there can be regarded as a circular arc of radius 18.0 m. Find the reaction force from the road on the car.' + GE,
    r'$mg-R=\dfrac{mv^2}{r}$ \quad 1M\\ $R=1100\left(9.81-\dfrac{10.0^2}{18.0}\right)=%s$ N \quad 1A' % sf(Nn),
    r'$mg-R=\dfrac{mv^2}{r}$ \quad 1M\\ $R=1100\left(9.81-\dfrac{10.0^2}{18.0}\right)=%s$ N \quad 1A' % sf(Nn)))

u, hb = 4.0, 3.0
tt = (u + math.sqrt(u ** 2 + 2 * g0 * hb)) / g0
Q.append(s(T, 2, 3, 4,
    r'一名跳水運動員以 4.0 m s$^{-1}$ 的速率由離水面 3.0 m 的跳板豎直向上躍起。不計空氣阻力，求她由離開跳板至到達水面處於失重狀態的時間。' + GZ,
    r'A diver jumps vertically upwards at 4.0 m s$^{-1}$ from a springboard 3.0 m above the water. Neglecting air resistance, find the time for which she is weightless, from leaving the board until reaching the water surface.' + GE,
    r'取向上為正：$-3.0=4.0t-\dfrac{1}{2}(9.81)t^2$ \quad 1M\\ $4.905t^2-4.0t-3.0=0$ \quad 1M\\ $t=%s$ s（取正根）\quad 1A' % sf(tt),
    r'Taking upwards as positive: $-3.0=4.0t-\dfrac{1}{2}(9.81)t^2$ \quad 1M\\ $4.905t^2-4.0t-3.0=0$ \quad 1M\\ $t=%s$ s (positive root) \quad 1A' % sf(tt)))

gq, m = 6.0, 70.0
rq = math.sqrt(GM / gq)
Q.append(s(T, 3, 3, 4,
    r'一名 70.0 kg 的太空人在繞地球運行的太空船內浮着，他所受的地球引力為 420 N。求太空船離地面的高度。' + CZ,
    r'A 70.0 kg astronaut floats in a spacecraft orbiting the Earth. The gravitational force of the Earth on him is 420 N. Find the height of the spacecraft above the ground. ' + CE,
    r'$g^{\prime}=\dfrac{420}{70.0}=6.00$ N kg$^{-1}$ \quad 1A\\ $r=\sqrt{\dfrac{GM}{g^{\prime}}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{6.00}}=%s$ m \quad 1M\\ $h=r-R=%s$ m \quad 1A' % (sci(rq), sci(rq - RE)),
    r'$g^{\prime}=\dfrac{420}{70.0}=6.00$ N kg$^{-1}$ \quad 1A\\ $r=\sqrt{\dfrac{GM}{g^{\prime}}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{6.00}}=%s$ m \quad 1M\\ $h=r-R=%s$ m \quad 1A' % (sci(rq), sci(rq - RE))))

u, th = 190.0, 45.0
uy = u * math.sin(math.radians(th))
tw = 2 * uy / g0
xx = u * math.cos(math.radians(th)) * tw
Q.append(s(T, 3, 3, 4,
    r'一架飛機作拋物線飛行。失重階段開始時，飛機以 190 m s$^{-1}$ 的速率、與水平成 $45^\circ$ 向上飛行；失重階段期間只受重力作用，飛機回到同一高度時失重階段結束。求失重時間及期間飛機的水平位移。' + GZ,
    r'An aircraft performs a parabolic flight. At the start of the weightless phase it flies at 190 m s$^{-1}$ at $45^\circ$ above the horizontal. During the phase it is acted on by gravity only, and the phase ends when it returns to the same height. Find the weightless time and the horizontal displacement of the aircraft during this time.' + GE,
    r'$t=\dfrac{2(190\sin45^\circ)}{9.81}=%s$ s \quad 1M+1A\\ 水平位移 $=(190\cos45^\circ)(%s)=%s$ m \quad 1A' % (sf(tw), sf(tw), sf(xx)),
    r'$t=\dfrac{2(190\sin45^\circ)}{9.81}=%s$ s \quad 1M+1A\\ Horizontal displacement $=(190\cos45^\circ)(%s)=%s$ m \quad 1A' % (sf(tw), sf(tw), sf(xx))))

# =====================================================================
# field 引力場強度：MC 17
# =====================================================================
T = 'field'

Q.append(mc(T, 1,
    r'引力場強度的單位是 N kg$^{-1}$。這個單位等於下列哪一個單位？',
    r'The unit of gravitational field strength is N kg$^{-1}$. Which of the following units is it equivalent to?',
    'm s$^{-2}$', ['N kg', 'kg m$^{-2}$', 'm s$^{-1}$'],
    r'1 N $=1$ kg m s$^{-2}$，所以 1 N kg$^{-1}=1$ m s$^{-2}$，即加速度的單位。@0：把 kg 乘上而不是除去；@1：與單位無關；@2：速度的單位。',
    r'1 N $=1$ kg m s$^{-2}$, so 1 N kg$^{-1}=1$ m s$^{-2}$, the unit of acceleration. @0: kg multiplied instead of divided; @1: unrelated unit; @2: unit of velocity.'))

Q.append(mc(T, 1,
    r'地面的引力場強度為 9.81 N kg$^{-1}$。在離地面高度等於地球半徑的地方，引力場強度是多少？',
    r'The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$. What is the gravitational field strength at a height equal to the radius of the Earth above the ground?',
    NK(g0 / 4), [NK(g0 / 2), NK(g0 / 9), NK(g0)],
    r'$r=R+R=2R$，$g\propto\dfrac{1}{r^2}$，$g^{\prime}=\dfrac{9.81}{2^2}=%s$ N kg$^{-1}$。@0：只與 $r$ 成反比；@1：誤以為 $r=3R$；@2：忽略了 $g$ 隨高度改變。' % sf(g0 / 4),
    r'$r=R+R=2R$ and $g\propto\dfrac{1}{r^2}$, so $g^{\prime}=\dfrac{9.81}{2^2}=%s$ N kg$^{-1}$. @0: inversely proportional to $r$ only; @1: wrongly took $r=3R$; @2: variation of $g$ with height ignored.' % sf(g0 / 4)))

Q.append(mc(T, 1,
    r'行星 X 的質量是地球的 4 倍，半徑是地球的 2 倍。地面的引力場強度為 9.81 N kg$^{-1}$。行星 X 表面的引力場強度是多少？',
    r'Planet X has 4 times the mass of the Earth and 2 times its radius. The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$. What is the gravitational field strength at the surface of planet X?',
    NK(g0), [NK(2 * g0), NK(g0 / 2), NK(4 * g0)],
    r'$g=\dfrac{GM}{R^2}$，$\dfrac{g_X}{g_E}=\dfrac{4}{2^2}=1$，所以 $g_X=9.81$ N kg$^{-1}$。@0：只與 $R$ 成反比；@1：漏了質量的因數；@2：漏了半徑的因數。',
    r'$g=\dfrac{GM}{R^2}$, $\dfrac{g_X}{g_E}=\dfrac{4}{2^2}=1$, so $g_X=9.81$ N kg$^{-1}$. @0: inversely proportional to $R$ only; @1: mass factor omitted; @2: radius factor omitted.'))

Q.append(mc(T, 1,
    r'某點的引力場強度的定義是甚麼？',
    r'How is the gravitational field strength at a point defined?',
    ('放在該點的物體每單位質量所受的引力', 'The gravitational force per unit mass on a body placed at that point'),
    [('放在該點的物體所受的引力', 'The gravitational force on a body placed at that point'),
     ('物體在該點的質量', 'The mass of a body at that point'),
     ('該點與地心距離的平方', 'The square of the distance of that point from the Earth’s centre')],
    r'$g=\dfrac{F}{m}$，即每單位質量所受的引力，單位 N kg$^{-1}$。@0：沒有除以質量；@1、@2：與定義無關。',
    r'$g=\dfrac{F}{m}$, the gravitational force per unit mass, in N kg$^{-1}$. @0: not divided by mass; @1, @2: unrelated to the definition.'))

Q.append(mc(T, 1,
    r'在地球外的一點，引力場強度為 $g$，與地心的距離為 $r$。下列哪一項正確？',
    r'At a point outside the Earth, the gravitational field strength is $g$ and the distance from the Earth’s centre is $r$. Which of the following is correct?',
    (r'$g$ 對 $\dfrac{1}{r^2}$ 的線圖是一條穿過原點的直線', r'A graph of $g$ against $\dfrac{1}{r^2}$ is a straight line through the origin'),
    [(r'$g$ 與 $r$ 成反比', r'$g$ is inversely proportional to $r$'),
     (r'$g$ 與 $r^2$ 成正比', r'$g$ is directly proportional to $r^2$'),
     (r'$g$ 對 $\dfrac{1}{r}$ 的線圖是一條穿過原點的直線', r'A graph of $g$ against $\dfrac{1}{r}$ is a straight line through the origin')],
    r'$g=\dfrac{GM}{r^2}$，$g\propto\dfrac{1}{r^2}$，所以 $g$ 對 $\dfrac{1}{r^2}$ 的線圖是穿過原點的直線，斜率為 $GM$。@0、@2：只與 $r$ 成反比；@1：關係弄反。',
    r'$g=\dfrac{GM}{r^2}$, so $g\propto\dfrac{1}{r^2}$ and a graph of $g$ against $\dfrac{1}{r^2}$ is a straight line through the origin with slope $GM$. @0, @2: inverse proportion to $r$ only; @1: relation reversed.'))

# F6 中
h = 2.0e6
gF6 = gh(h)
Q.append(mc(T, 2,
    r'一顆衛星在離地面 $2.0\times10^{6}$ m 的高度運行。該處的引力場強度是多少？' + CZ,
    r'A satellite orbits at a height of $2.0\times10^{6}$ m above the ground. What is the gravitational field strength there? ' + CE,
    NK(gF6), [NK(GM / h ** 2), NK(g0 * RE / (RE + h)), NK(g0)],
    r'$r=6.37\times10^6+2.0\times10^6=8.37\times10^6$ m，$g=\dfrac{GM}{r^2}=%s$ N kg$^{-1}$。@0：用高度作 $r$；@1：用 $\dfrac{R}{r}$ 而沒有平方；@2：忽略了高度。' % sf(gF6),
    r'$r=6.37\times10^6+2.0\times10^6=8.37\times10^6$ m, $g=\dfrac{GM}{r^2}=%s$ N kg$^{-1}$. @0: height used as $r$; @1: $\dfrac{R}{r}$ used without squaring; @2: height ignored.' % sf(gF6)))

# F7 中：地球質量
Mx = g0 * RE ** 2 / G
Q.append(mc(T, 2,
    r'地面的引力場強度為 9.81 N kg$^{-1}$，地球半徑為 6370 km，萬有引力常數 $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$。由這些數據求得的地球質量是多少？',
    r'The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$, the radius of the Earth is 6370 km and $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$. What is the mass of the Earth found from these data?',
    r'$%s$ kg' % sci(Mx), [r'$%s$ kg' % sci(g0 * RE / G), r'$%s$ kg' % sci(g0 * 6370 ** 2 / G), r'$%s$ kg' % sci(g0 * (2 * RE) ** 2 / G)],
    r'$g=\dfrac{GM}{R^2}$，$M=\dfrac{gR^2}{G}=\dfrac{9.81(6.37\times10^6)^2}{6.67\times10^{-11}}=%s$ kg。@0：$R$ 沒有平方；@1：沒有把 km 換成 m；@2：用了直徑。' % sci(Mx),
    r'$g=\dfrac{GM}{R^2}$, $M=\dfrac{gR^2}{G}=\dfrac{9.81(6.37\times10^6)^2}{6.67\times10^{-11}}=%s$ kg. @0: $R$ not squared; @1: km not converted to m; @2: diameter used.' % sci(Mx)))

# F8 中：月球表面
Mm, Dm = 7.35e22, 3.48e6
gm = G * Mm / (Dm / 2) ** 2
Q.append(mc(T, 2,
    r'月球的質量為 $7.35\times10^{22}$ kg，直徑為 $3.48\times10^{6}$ m。月球表面的引力場強度是多少？（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$，地球質量為 $5.97\times10^{24}$ kg）',
    r'The Moon has a mass of $7.35\times10^{22}$ kg and a diameter of $3.48\times10^{6}$ m. What is the gravitational field strength at the Moon’s surface? ($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg)',
    NK(gm), [NK(G * Mm / Dm ** 2), NK(g0 * Mm / ME), r'$%s$ N kg$^{-1}$' % sci(G * Mm / (Dm / 2))],
    r'半徑 $=1.74\times10^6$ m，$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})}{(1.74\times10^6)^2}=%s$ N kg$^{-1}$。@0：用了直徑；@1：只按質量比例縮小地球的 $g$，忽略了半徑；@2：$R$ 沒有平方。' % sf(gm),
    r'Radius $=1.74\times10^6$ m, $g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})}{(1.74\times10^6)^2}=%s$ N kg$^{-1}$. @0: diameter used; @1: Earth’s $g$ scaled by the mass ratio only, ignoring the radius; @2: $R$ not squared.' % sf(gm)))

# F9 中：兩高度之比
Q.append(mc(T, 2,
    r'衛星 P 和衛星 Q 分別在離地面 $R$ 和 $3R$ 的高度運行，$R$ 為地球半徑。P 所在處的引力場強度與 Q 所在處的引力場強度之比是多少？',
    r'Satellites P and Q orbit at heights $R$ and $3R$ above the ground respectively, where $R$ is the radius of the Earth. What is the ratio of the gravitational field strength at P to that at Q?',
    '4 : 1', ['9 : 1', '2 : 1', '1 : 4'],
    r'$r_P=2R$，$r_Q=4R$，$\dfrac{g_P}{g_Q}=\left(\dfrac{4R}{2R}\right)^2=4$。@0：用高度作 $r$；@1：沒有平方；@2：比例倒轉。',
    r'$r_P=2R$, $r_Q=4R$, $\dfrac{g_P}{g_Q}=\left(\dfrac{4R}{2R}\right)^2=4$. @0: heights used as $r$; @1: not squared; @2: ratio inverted.'))

# F10 中：g 為地面 64%
Q.append(mc(T, 2,
    r'在離地面多高的地方，引力場強度是地面的 64\%？以地球半徑 $R$ 表示。',
    r'At what height above the ground is the gravitational field strength 64\% of that at the surface? Express in terms of the radius of the Earth $R$.',
    '$0.25R$', ['$1.25R$', '$0.36R$', '$0.5625R$'],
    r'$\left(\dfrac{R}{r}\right)^2=0.64$，$r=\dfrac{R}{0.8}=1.25R$，高度 $=1.25R-R=0.25R$。@0：答了 $r$ 而不是高度；@1：用了 $1-0.64$；@2：沒有開方。',
    r'$\left(\dfrac{R}{r}\right)^2=0.64$, $r=\dfrac{R}{0.8}=1.25R$, height $=1.25R-R=0.25R$. @0: $r$ given instead of the height; @1: $1-0.64$ used; @2: square root not taken.'))

# F11 難：相同密度
Q.append(mc(T, 3,
    r'行星 Y 的平均密度與地球相同，半徑是地球的 2 倍。若地面的引力場強度為 $g$，行星 Y 表面的引力場強度是多少？',
    r'Planet Y has the same average density as the Earth and twice its radius. If the gravitational field strength at the Earth’s surface is $g$, what is the gravitational field strength at the surface of planet Y?',
    '$2g$', ['$4g$', '$g$', '$8g$'],
    r'$M=\rho\cdot\dfrac{4}{3}\pi R^3$，$g=\dfrac{GM}{R^2}=\dfrac{4}{3}\pi G\rho R\propto R$，所以 $g_Y=2g$。@0：把質量當作只與 $R^2$ 成正比；@1：誤以為密度相同則 $g$ 相同；@2：只計算了質量的 8 倍，沒有除以 $R^2$。',
    r'$M=\rho\cdot\dfrac{4}{3}\pi R^3$, so $g=\dfrac{GM}{R^2}=\dfrac{4}{3}\pi G\rho R\propto R$, giving $g_Y=2g$. @0: mass taken as proportional to $R^2$ only; @1: wrongly thinks the same density gives the same $g$; @2: only the factor 8 in mass, not divided by $R^2$.'))

# F12 難：地月之間合場為零
Q.append(mc(T, 3,
    r'地球的質量是月球的 81 倍，地心與月球中心相距 $d$。在地月連線上某點 P，地球與月球產生的引力場強度大小相等、方向相反。P 與地心相距多少？',
    r'The mass of the Earth is 81 times that of the Moon, and the distance between their centres is $d$. At a point P on the line joining them, the gravitational field strengths due to the Earth and the Moon are equal in magnitude and opposite in direction. How far is P from the centre of the Earth?',
    '$0.9d$', [r'$\dfrac{81}{82}d$', '$0.5d$', '$0.1d$'],
    r'$\dfrac{GM_E}{x^2}=\dfrac{GM_M}{(d-x)^2}$，$\dfrac{x}{d-x}=\sqrt{81}=9$，$x=0.9d$。@0：沒有開方；@1：忽略了質量差異；@2：答了與月球的距離。',
    r'$\dfrac{GM_E}{x^2}=\dfrac{GM_M}{(d-x)^2}$, $\dfrac{x}{d-x}=\sqrt{81}=9$, $x=0.9d$. @0: square root not taken; @1: mass difference ignored; @2: distance from the Moon given.'))

# F13 中：判斷題
Q.append(mc(T, 2,
    r'下列哪些關於引力場強度的描述正確？\par (1) 行星表面的引力場強度只取決於行星的質量。\par (2) 某點的引力場強度與放在該點的物體的質量無關。\par (3) 物體在月球上的重量比在地球上小，但質量相同。',
    r'Which of the following statements about gravitational field strength are correct?\par (1) The field strength at the surface of a planet depends only on the mass of the planet.\par (2) The field strength at a point is independent of the mass of the body placed there.\par (3) A body weighs less on the Moon than on the Earth, but its mass is the same.',
    st('23'), [st('2'), st('3'), st('123')],
    r'(1) 錯誤：$g=\dfrac{GM}{R^2}$，也取決於半徑。(2) 正確：$g$ 由中心天體及距離決定。(3) 正確：月球表面 $g$ 較小，質量不變。',
    r'(1) Wrong: $g=\dfrac{GM}{R^2}$ also depends on the radius. (2) Correct: $g$ is determined by the central body and the distance. (3) Correct: $g$ on the Moon is smaller; the mass is unchanged.'))

# F14 中：火星上的探測器
Mmars, Rmars, mp = 6.42e23, 3.39e6, 1200.0
gma = G * Mmars / Rmars ** 2
Wp = mp * gma
Q.append(mc(T, 2,
    r'一部 1200 kg 的探測車停在火星表面。火星的質量為 $6.42\times10^{23}$ kg，半徑為 $3.39\times10^{6}$ m。探測車在火星上的重量是多少？（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）',
    r'A 1200 kg rover rests on the surface of Mars. Mars has a mass of $6.42\times10^{23}$ kg and a radius of $3.39\times10^{6}$ m. What is the weight of the rover on Mars? ($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)',
    N_(Wp), [r'$%s$ N' % sci(mp * g0), N_(mp * G * Mmars / (2 * Rmars) ** 2), r'$%s$ N' % sci(mp * G * Mmars / Rmars)],
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(6.42\times10^{23})}{(3.39\times10^6)^2}=%s$ N kg$^{-1}$，$W=mg=%s$ N。@0：用了地球的 $g$；@1：誤用了直徑 $2R$ 作距離；@2：$R$ 沒有平方。' % (sf(gma), sf(Wp)),
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(6.42\times10^{23})}{(3.39\times10^6)^2}=%s$ N kg$^{-1}$, $W=mg=%s$ N. @0: Earth’s $g$ used; @1: $2R$ used as the distance; @2: $R$ not squared.' % (sf(gma), sf(Wp))))

# F15 中：質量 2 倍、半徑一半
Q.append(mc(T, 2,
    r'行星 Z 的質量是地球的 2 倍，半徑是地球的一半。地面的引力場強度為 $g$。行星 Z 表面的引力場強度是多少？',
    r'Planet Z has twice the mass of the Earth and half its radius. The gravitational field strength at the Earth’s surface is $g$. What is the gravitational field strength at the surface of planet Z?',
    '$8g$', ['$4g$', '$2g$', r'$\dfrac{g}{2}$'],
    r'$\dfrac{g_Z}{g}=\dfrac{2}{(0.5)^2}=8$。@0：沒有把半徑平方；@1：忽略了半徑；@2：把半徑的影響弄反。',
    r'$\dfrac{g_Z}{g}=\dfrac{2}{(0.5)^2}=8$. @0: radius not squared; @1: radius ignored; @2: effect of radius reversed.'))

# F16 中：重量 720 N → 80 N
Q.append(mc(T, 2,
    r'一部儀器在地面的重量是 720 N。把它運到某高度後，它所受的地球引力變為 80 N。該高度是多少？以地球半徑 $R$ 表示。',
    r'An instrument weighs 720 N on the ground. When it is taken to a certain height, the gravitational force of the Earth on it becomes 80 N. What is that height in terms of the radius of the Earth $R$?',
    '$2R$', ['$3R$', '$9R$', '$8R$'],
    r'$\dfrac{720}{80}=9=\left(\dfrac{r}{R}\right)^2$，$r=3R$，高度 $=3R-R=2R$。@0：答了 $r$；@1：沒有開方；@2：沒有開方並減去 $R$。',
    r'$\dfrac{720}{80}=9=\left(\dfrac{r}{R}\right)^2$, $r=3R$, height $=3R-R=2R$. @0: $r$ given; @1: square root not taken; @2: not square-rooted before subtracting $R$.'))

# F17 難：由 g 及 R 求質量比（原為 g 2 倍、R 3 倍，與 B10-b2 重複，改數據）
kg17, kR17 = 3, 2
Q.append(mc(T, 3,
    r'行星 A 表面的引力場強度是行星 B 表面的 3 倍，A 的半徑是 B 的 2 倍。A 的質量是 B 的多少倍？',
    r'The gravitational field strength at the surface of planet A is 3 times that at the surface of planet B, and the radius of A is twice that of B. The mass of A is how many times that of B?',
    '%d' % (kg17 * kR17 ** 2), ['%d' % (kg17 * kR17), sf(kR17 ** 2 / kg17), r'$\dfrac{3}{4}$'],
    r'$M=\dfrac{gR^2}{G}$，$\dfrac{M_A}{M_B}=3\times2^2=12$。@0：$R$ 沒有平方；@1：把比例寫成 $\dfrac{2^2}{3}$；@2：用了 $\dfrac{g}{R^2}$。',
    r'$M=\dfrac{gR^2}{G}$, $\dfrac{M_A}{M_B}=3\times2^2=12$. @0: $R$ not squared; @1: ratio written as $\dfrac{2^2}{3}$; @2: $\dfrac{g}{R^2}$ used.'))

# =====================================================================
# field SQ 10
# =====================================================================
# FSQ1 易：行星數據表
pl = [('火星', 'Mars', 6.42e23, 3.39e6), ('金星', 'Venus', 4.87e24, 6.05e6), ('水星', 'Mercury', 3.30e23, 2.44e6)]
gp = [G * M_ / R_ ** 2 for _, _, M_, R_ in pl]
rows_zh = [('行星', [p[0] for p in pl]), ('質量 / kg', ['$%s$' % sci(p[2]) for p in pl]), ('半徑 / m', ['$%s$' % sci(p[3]) for p in pl])]
rows_en = [('Planet', [p[1] for p in pl]), ('Mass / kg', ['$%s$' % sci(p[2]) for p in pl]), ('Radius / m', ['$%s$' % sci(p[3]) for p in pl])]
Q.append(sq(T, 1,
    r'下表列出三個行星的質量和半徑。萬有引力常數 $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$。',
    r'The table lists the masses and radii of three planets. Gravitational constant $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$.',
    [P(2, 3, r'求金星表面的引力場強度。', r'Find the gravitational field strength at the surface of Venus.',
       r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(4.87\times10^{24})}{(6.05\times10^6)^2}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % sf(gp[1]),
       r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(4.87\times10^{24})}{(6.05\times10^6)^2}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % sf(gp[1]), '1M+1A'),
     P(1, 2, r'一名 60 kg 的太空人在金星表面的重量是多少？', r'What is the weight of a 60 kg astronaut on the surface of Venus?',
       r'$W=60(%s)=%s$ N \quad 1A' % (sf(gp[1]), sf(60 * gp[1])), r'$W=60(%s)=%s$ N \quad 1A' % (sf(gp[1]), sf(60 * gp[1])), '1A'),
     P(2, 3, r'火星表面的引力場強度為 %s，水星表面的為 %s。水星的質量只有火星的一半左右，解釋為何兩者表面的引力場強度卻差不多。' % (NK(gp[0]), NK(gp[2])), r'The field strength at the surface of Mars is %s and that of Mercury is %s. Mercury has only about half the mass of Mars. Explain why their surface field strengths are nearly the same.' % (NK(gp[0]), NK(gp[2])),
       r'$g=\dfrac{GM}{R^2}$，$g$ 也取決於半徑 \quad 1\\ 水星的半徑較小，$R^2$ 較小，抵消了質量較小的影響 \quad 1',
       r'$g=\dfrac{GM}{R^2}$, so $g$ also depends on the radius \quad 1\\ Mercury has a smaller radius, so the smaller $R^2$ compensates for the smaller mass \quad 1', '1+1')],
    fig_zh=table(rows_zh, 2.2, 2.4), fig_en=table(rows_en, 2.4, 2.4)))

# FSQ2 易：g–r 線圖
rr = [1, 1.5, 2, 2.5, 3, 3.5, 4]
cv = [(x, g0 / x ** 2) for x in [1 + 0.1 * i for i in range(31)]]
gg = grid_graph(8, 5, 0.5, 2, '$r$ / $R$', r'$g$ / N kg$^{-1}$', pts=[(x, g0 / x ** 2) for x in (1, 2, 3, 4)], curves=[cv], xfmt='%.1f', yfmt='%.0f')
m = 500.0
Q.append(sq(T, 1,
    r'下圖顯示地球外各點的引力場強度 $g$ 隨該點與地心的距離 $r$ 的變化，$R$ 為地球半徑。地面的引力場強度為 9.81 N kg$^{-1}$。',
    r'The graph shows how the gravitational field strength $g$ at points outside the Earth varies with the distance $r$ of the point from the Earth’s centre. $R$ is the radius of the Earth. The field strength at the Earth’s surface is 9.81 N kg$^{-1}$.',
    [P(1, 2, r'由線圖讀出 $r=2R$ 處的 $g$。', r'Read from the graph the value of $g$ at $r=2R$.',
       r'約 2.5 N kg$^{-1}$（接受 2.4–2.6）\quad 1A', r'About 2.5 N kg$^{-1}$ (accept 2.4–2.6) \quad 1A', '1A'),
     P(2, 3, r'用 $r=R$ 及 $r=2R$ 的數據，說明 $g$ 與 $r^2$ 成反比。', r'Using the data at $r=R$ and $r=2R$, show that $g$ is inversely proportional to $r^2$.',
       r'$r$ 加倍時 $g$ 由 9.81 減至約 2.45 N kg$^{-1}$ \quad 1\\ 即變為 $\dfrac{1}{4}=\dfrac{1}{2^2}$，符合 $g\propto\dfrac{1}{r^2}$ \quad 1',
       r'When $r$ doubles, $g$ falls from 9.81 to about 2.45 N kg$^{-1}$ \quad 1\\ i.e. to $\dfrac{1}{4}=\dfrac{1}{2^2}$, consistent with $g\propto\dfrac{1}{r^2}$ \quad 1', '1+1'),
     P(2, 3, r'一顆 500 kg 的衛星在離地面 $3R$ 的高度運行。求它所受的地球引力。', r'A 500 kg satellite orbits at a height of $3R$ above the ground. Find the gravitational force of the Earth on it.',
       r'$r=4R$，$g=\dfrac{9.81}{16}=%s$ N kg$^{-1}$ \quad 1M\\ $F=500(%s)=%s$ N \quad 1A' % (sf(g0 / 16), sf(g0 / 16), sf(m * g0 / 16)),
       r'$r=4R$, $g=\dfrac{9.81}{16}=%s$ N kg$^{-1}$ \quad 1M\\ $F=500(%s)=%s$ N \quad 1A' % (sf(g0 / 16), sf(g0 / 16), sf(m * g0 / 16)), '1M+1A')],
    fig=gg))

# FSQ3 易：月球上的太空人
gm, m, hj = 1.62, 80.0, 0.40
Q.append(sq(T, 1,
    r'一名連太空衣共 80 kg 的太空人在月球表面。月球表面的引力場強度為 1.62 N kg$^{-1}$，地面的為 9.81 N kg$^{-1}$。',
    r'An astronaut of mass 80 kg (including the spacesuit) is on the surface of the Moon. The gravitational field strength is 1.62 N kg$^{-1}$ at the Moon’s surface and 9.81 N kg$^{-1}$ at the Earth’s surface.',
    [P(1, 2, r'寫出太空人在月球上的質量。', r'State the mass of the astronaut on the Moon.', r'80 kg \quad 1', r'80 kg \quad 1', '1'),
     P(2, 3, r'求太空人在月球上及在地球上的重量。', r'Find the weight of the astronaut on the Moon and on the Earth.',
       r'月球：$80(1.62)=%s$ N \quad 1A\\ 地球：$80(9.81)=%s$ N \quad 1A' % (sf(m * gm), sf(m * g0)),
       r'Moon: $80(1.62)=%s$ N \quad 1A\\ Earth: $80(9.81)=%s$ N \quad 1A' % (sf(m * gm), sf(m * g0)), '1A+1A'),
     P(2, 3, r'太空人在地球上以某起跳速率豎直跳起，重心可升高 0.40 m。若他在月球上以相同的起跳速率跳起，重心可升高多少？', r'On the Earth, the astronaut jumps vertically with a certain take-off speed and his centre of gravity rises 0.40 m. If he jumps on the Moon with the same take-off speed, how high does his centre of gravity rise?',
       r'$h=\dfrac{u^2}{2g}\propto\dfrac{1}{g}$ \quad 1M\\ $h=0.40\times\dfrac{9.81}{1.62}=%s$ m \quad 1A' % sf(hj * g0 / gm),
       r'$h=\dfrac{u^2}{2g}\propto\dfrac{1}{g}$ \quad 1M\\ $h=0.40\times\dfrac{9.81}{1.62}=%s$ m \quad 1A' % sf(hj * g0 / gm), '1M+1A')]))

# FSQ4 中：岩質行星的質量及密度（原為地球，與 B10-b2 重複，改為探測器測量的行星 Q）
gq4, Rq4 = 7.50, 5.20e6
Mq4 = gq4 * Rq4 ** 2 / G
Vq4 = 4 / 3 * math.pi * Rq4 ** 3
rho = Mq4 / Vq4
Q.append(sq(T, 2,
    r'一艘探測器在岩質行星 Q 的表面測得引力場強度為 7.50 N kg$^{-1}$。行星 Q 的半徑為 $5.20\times10^6$ m，萬有引力常數 $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$。',
    r'A probe on the surface of a rocky planet Q measures the gravitational field strength there to be 7.50 N kg$^{-1}$. The radius of Q is $5.20\times10^6$ m and $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$.',
    [P(2, 3, r'求行星 Q 的質量。', r'Find the mass of planet Q.',
       r'$g=\dfrac{GM}{R^2}$，$M=\dfrac{gR^2}{G}=\dfrac{7.50(5.20\times10^6)^2}{6.67\times10^{-11}}$ \quad 1M\\ $=%s$ kg \quad 1A' % sci(Mq4), r'$g=\dfrac{GM}{R^2}$, $M=\dfrac{gR^2}{G}=\dfrac{7.50(5.20\times10^6)^2}{6.67\times10^{-11}}$ \quad 1M\\ $=%s$ kg \quad 1A' % sci(Mq4), '1M+1A'),
     P(2, 3, r'把行星 Q 視為球體，求它的平均密度。', r'Treating planet Q as a sphere, find its average density.',
       r'$V=\dfrac{4}{3}\pi R^3=%s$ m$^3$ \quad 1M\\ $\rho=\dfrac{M}{V}=%s$ kg m$^{-3}$ \quad 1A' % (sci(Vq4), sf(rho)),
       r'$V=\dfrac{4}{3}\pi R^3=%s$ m$^3$ \quad 1M\\ $\rho=\dfrac{M}{V}=%s$ kg m$^{-3}$ \quad 1A' % (sci(Vq4), sf(rho)), '1M+1A'),
     P(1, 2, r'探測器測得行星 Q 表面岩石的密度約為 2800 kg m$^{-3}$。由 (b) 的結果，你可以對行星 Q 的內部作出甚麼推論？', r'The probe finds that the rocks on the surface of Q have a density of about 2800 kg m$^{-3}$. What can you deduce about the interior of Q from the result of (b)?',
       r'平均密度（約為表面岩石的 %s 倍）遠大於表面岩石，所以行星 Q 內部的物質密度必定比表面大得多 \quad 1' % sf(rho / 2800, 2),
       r'The average density (about %s times that of the surface rocks) is much greater than that of the surface rocks, so the material inside Q must be much denser than at the surface \quad 1' % sf(rho / 2800, 2), '1')]))

# FSQ5 中：氣象衛星
h = 850e3
g850 = gh(h)
Q.append(sq(T, 2,
    r'一顆氣象衛星在離地面 850 km 的軌道上繞地球運行。' + CZ,
    r'A weather satellite orbits the Earth at a height of 850 km above the ground. ' + CE,
    [P(2, 3, r'求衛星所在處的引力場強度。', r'Find the gravitational field strength at the satellite.',
       r'$r=6.37\times10^6+8.50\times10^5=7.22\times10^6$ m \quad 1M\\ $g=\dfrac{GM}{r^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(g850),
       r'$r=6.37\times10^6+8.50\times10^5=7.22\times10^6$ m \quad 1M\\ $g=\dfrac{GM}{r^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(g850), '1M+1A'),
     P(1, 2, r'寫出衛星的加速度。', r'State the acceleration of the satellite.',
       r'$%s$ m s$^{-2}$，指向地心 \quad 1' % sf(g850), r'$%s$ m s$^{-2}$, towards the Earth’s centre \quad 1' % sf(g850), '1'),
     P(2, 3, r'衛星在軌道上所受的引力是它在地面時的多少百分比？一名學生用 $\dfrac{R}{R+h}$ 計算，得出約 88\%。指出他的錯誤。', r'The gravitational force on the satellite in orbit is what percentage of that on the ground? A student uses $\dfrac{R}{R+h}$ and obtains about 88\%. Point out his mistake.',
       r'$\left(\dfrac{6.37}{7.22}\right)^2=%s$，即約 %s\%% \quad 1A\\ 引力與 $r^2$ 成反比，他忘了平方 \quad 1' % (sf((RE / (RE + h)) ** 2), sf((RE / (RE + h)) ** 2 * 100, 2)),
       r'$\left(\dfrac{6.37}{7.22}\right)^2=%s$, i.e. about %s\%% \quad 1A\\ Gravity is inversely proportional to $r^2$; he forgot to square \quad 1' % (sf((RE / (RE + h)) ** 2), sf((RE / (RE + h)) ** 2 * 100, 2)), '1A+1')]))
assert sf(RE / (RE + h) * 100, 2) == '88'

# FSQ6 中：g 對 1/r² 線圖
GMp = 4.0e13
rs = [4.0e6, 5.0e6, 6.0e6, 8.0e6, 1.0e7]
pts = [(1e14 / r_ ** 2, GMp / r_ ** 2) for r_ in rs]
gl = grid_graph(7, 6, 1, 0.5, r'$\dfrac{1}{r^2}$ / $10^{-14}$ m$^{-2}$', r'$g$ / N kg$^{-1}$', pts=pts, lines=[((0, 0), (7, 0.4 * 7))], xfmt='%.0f', yfmt='%.1f')
Mp = GMp / G
Q.append(sq(T, 2,
    r'一艘太空探測器在接近某行星時，在不同位置量度引力場強度 $g$，並計算該位置與行星中心的距離 $r$。下圖是 $g$ 對 $\dfrac{1}{r^2}$ 的線圖。萬有引力常數 $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$。',
    r'A space probe approaching a planet measures the gravitational field strength $g$ at different positions and calculates the distance $r$ of each position from the planet’s centre. The graph shows $g$ against $\dfrac{1}{r^2}$. Gravitational constant $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$.',
    [P(1, 2, r'線圖如何顯示 $g\propto\dfrac{1}{r^2}$？', r'How does the graph show that $g\propto\dfrac{1}{r^2}$?',
       r'線圖是一條穿過原點的直線 \quad 1', r'The graph is a straight line through the origin \quad 1', '1'),
     P(2, 3, r'求線的斜率，並寫出斜率代表的物理量。', r'Find the slope of the line and state what it represents.',
       r'斜率 $=\dfrac{2.8}{7\times10^{-14}}=4.0\times10^{13}$ N m$^2$ kg$^{-1}$ \quad 1A\\ 斜率 $=GM$ \quad 1',
       r'Slope $=\dfrac{2.8}{7\times10^{-14}}=4.0\times10^{13}$ N m$^2$ kg$^{-1}$ \quad 1A\\ Slope $=GM$ \quad 1', '1A+1'),
     P(1, 2, r'求行星的質量。', r'Find the mass of the planet.',
       r'$M=\dfrac{4.0\times10^{13}}{6.67\times10^{-11}}=%s$ kg \quad 1A' % sci(Mp), r'$M=\dfrac{4.0\times10^{13}}{6.67\times10^{-11}}=%s$ kg \quad 1A' % sci(Mp), '1A'),
     P(2, 3, r'行星的半徑為 $3.0\times10^6$ m。求行星表面的引力場強度。', r'The radius of the planet is $3.0\times10^6$ m. Find the gravitational field strength at its surface.',
       r'$g=\dfrac{GM}{R^2}=\dfrac{4.0\times10^{13}}{(3.0\times10^6)^2}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % sf(GMp / 9e12),
       r'$g=\dfrac{GM}{R^2}=\dfrac{4.0\times10^{13}}{(3.0\times10^6)^2}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % sf(GMp / 9e12), '1M+1A')],
    fig=gl))

# FSQ7 中：火星上空數據表
gM0 = gma
g1000 = G * Mmars / (Rmars + 1.0e6) ** 2
gR = float(sf(gM0)) / 4
rows_zh = [('離火星表面的高度 / km', ['0', '1000', '3390']), ('$g$ / N kg$^{-1}$', [sf(gM0), 'X', 'Y'])]
rows_en = [('Height above Mars / km', ['0', '1000', '3390']), ('$g$ / N kg$^{-1}$', [sf(gM0), 'X', 'Y'])]
Q.append(sq(T, 2,
    r'火星的質量為 $6.42\times10^{23}$ kg，半徑為 3390 km，萬有引力常數 $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$。下表列出火星上空不同高度的引力場強度 $g$。',
    r'Mars has a mass of $6.42\times10^{23}$ kg and a radius of 3390 km. Gravitational constant $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$. The table lists the gravitational field strength $g$ at different heights above Mars.',
    [P(2, 3, r'求表中 X 的值。', r'Find the value of X in the table.',
       r'$r=3.39\times10^6+1.00\times10^6=4.39\times10^6$ m \quad 1M\\ $X=\dfrac{GM}{r^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(g1000),
       r'$r=3.39\times10^6+1.00\times10^6=4.39\times10^6$ m \quad 1M\\ $X=\dfrac{GM}{r^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(g1000), '1M+1A'),
     P(2, 3, r'不用 $G$ 和火星質量，用比例求 Y 的值。', r'Without using $G$ and the mass of Mars, find Y by ratio.',
       r'高度 3390 km 即 $r=2R$ \quad 1M\\ $Y=\dfrac{%s}{4}=%s$ N kg$^{-1}$ \quad 1A' % (sf(gM0), sf(gR)),
       r'A height of 3390 km means $r=2R$ \quad 1M\\ $Y=\dfrac{%s}{4}=%s$ N kg$^{-1}$ \quad 1A' % (sf(gM0), sf(gR)), '1M+1A'),
     P(1, 2, r'求一個 800 kg 的探測器在離火星表面 1000 km 時所受的引力。', r'Find the gravitational force on an 800 kg probe at 1000 km above the surface of Mars.',
       r'$F=800(%s)=%s$ N \quad 1A' % (sf(g1000), sf(800 * g1000)), r'$F=800(%s)=%s$ N \quad 1A' % (sf(g1000), sf(800 * g1000)), '1A')],
    fig_zh=table(rows_zh, 4.6, 1.5), fig_en=table(rows_en, 4.6, 1.5)))

# FSQ8 中：地月之間零點
d = 3.84e8
xP = 0.9 * d
Q.append(sq(T, 2,
    r'地心與月球中心相距 $3.84\times10^8$ m，地球的質量是月球的 81 倍。P 是地月連線上的一點，在 P 處地球與月球產生的引力場強度大小相等（見下圖，不按比例）。',
    r'The distance between the centres of the Earth and the Moon is $3.84\times10^8$ m and the mass of the Earth is 81 times that of the Moon. P is a point on the line joining them where the gravitational field strengths due to the Earth and the Moon are equal in magnitude (see the figure, not to scale).',
    [P(1, 2, r'寫出 P 處由地球及由月球產生的引力場強度的方向。', r'State the directions of the field strengths at P due to the Earth and due to the Moon.',
       r'地球的指向地球，月球的指向月球（方向相反）\quad 1', r'That due to the Earth points towards the Earth; that due to the Moon points towards the Moon (opposite directions) \quad 1', '1'),
     P(3, 4, r'求 P 與地心的距離 $x$。', r'Find the distance $x$ of P from the centre of the Earth.',
       r'$\dfrac{G(81M)}{x^2}=\dfrac{GM}{(d-x)^2}$ \quad 1M\\ $\dfrac{x}{d-x}=9$ \quad 1M\\ $x=0.9d=%s$ m \quad 1A' % sci(xP),
       r'$\dfrac{G(81M)}{x^2}=\dfrac{GM}{(d-x)^2}$ \quad 1M\\ $\dfrac{x}{d-x}=9$ \quad 1M\\ $x=0.9d=%s$ m \quad 1A' % sci(xP), '1M+1M+1A'),
     P(1, 2, r'一艘由地球飛往月球的太空船越過 P 點後，合引力指向哪一方？', r'After a spacecraft travelling from the Earth to the Moon passes P, in which direction is the resultant gravitational force on it?',
       r'指向月球 \quad 1', r'Towards the Moon \quad 1', '1')],
    **figs(emline, r'$3.84\times10^8$ m', '$x$')))

# FSQ9 難：相同密度、半徑一半
hj = 0.45
Q.append(sq(T, 3,
    r'某小行星的平均密度與地球相同，但半徑只有地球的一半。地面的引力場強度為 9.81 N kg$^{-1}$。',
    r'A small planet has the same average density as the Earth but only half its radius. The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$.',
    [P(1, 2, r'小行星的質量是地球的多少倍？', r'The mass of the small planet is how many times that of the Earth?',
       r'$M\propto R^3$，$\left(\dfrac{1}{2}\right)^3=\dfrac{1}{8}$ \quad 1A', r'$M\propto R^3$, $\left(\dfrac{1}{2}\right)^3=\dfrac{1}{8}$ \quad 1A', '1A'),
     P(2, 3, r'求小行星表面的引力場強度。', r'Find the gravitational field strength at the surface of the small planet.',
       r'$\dfrac{g^{\prime}}{g}=\dfrac{1/8}{(1/2)^2}=\dfrac{1}{2}$ \quad 1M\\ $g^{\prime}=%s$ N kg$^{-1}$ \quad 1A' % sf(g0 / 2),
       r'$\dfrac{g^{\prime}}{g}=\dfrac{1/8}{(1/2)^2}=\dfrac{1}{2}$ \quad 1M\\ $g^{\prime}=%s$ N kg$^{-1}$ \quad 1A' % sf(g0 / 2), '1M+1A'),
     P(2, 3, r'一名學生在地球上把球以某速率豎直上拋，球升高 0.45 m。若在小行星上以相同速率上拋，球升高多少？（不計空氣阻力）', r'On the Earth, a student throws a ball vertically upwards at a certain speed and it rises 0.45 m. If it is thrown at the same speed on the small planet, how high does it rise? (Neglect air resistance.)',
       r'$h=\dfrac{u^2}{2g}\propto\dfrac{1}{g}$ \quad 1M\\ $h=0.45\times2=%s$ m \quad 1A' % sf(hj * 2, 2),
       r'$h=\dfrac{u^2}{2g}\propto\dfrac{1}{g}$ \quad 1M\\ $h=0.45\times2=%s$ m \quad 1A' % sf(hj * 2, 2), '1M+1A')]))

# FSQ10 難：山頂的 g
hm = 8.85e3
gtop = g0 * (RE / (RE + hm)) ** 2
pct = (g0 - gtop) / g0 * 100
h1 = RE * (1 / math.sqrt(0.99) - 1)
Q.append(sq(T, 3,
    r'地面（海平面）的引力場強度為 9.81 N kg$^{-1}$，地球半徑為 $6.37\times10^6$ m。一座山高 8.85 km。',
    r'The gravitational field strength at the Earth’s surface (sea level) is 9.81 N kg$^{-1}$ and the radius of the Earth is $6.37\times10^6$ m. A mountain is 8.85 km high.',
    [P(2, 3, r'求山頂的引力場強度（取三位有效數字），以及它比海平面的值減少了多少百分比。', r'Find the gravitational field strength at the top of the mountain (to 3 significant figures) and the percentage decrease from the sea-level value.',
       r'$g^{\prime}=9.81\left(\dfrac{6.37\times10^6}{6.37\times10^6+8.85\times10^3}\right)^2=%s$ N kg$^{-1}$ \quad 1A\\ 減少 $=%s\%%$ \quad 1A' % (sf(gtop), sf(pct, 2)),
       r'$g^{\prime}=9.81\left(\dfrac{6.37\times10^6}{6.37\times10^6+8.85\times10^3}\right)^2=%s$ N kg$^{-1}$ \quad 1A\\ Decrease $=%s\%%$ \quad 1A' % (sf(gtop), sf(pct, 2)), '1A+1A'),
     P(3, 4, r'在離地面多高的地方，引力場強度比地面減少 1.0\%？', r'At what height above the ground is the gravitational field strength 1.0\% less than at the surface?',
       r'$\left(\dfrac{R}{R+h}\right)^2=0.99$ \quad 1M\\ $h=R\left(\dfrac{1}{\sqrt{0.99}}-1\right)$ \quad 1M\\ $=%s$ m（約 %s km）\quad 1A' % (sci(h1), sf(h1 / 1e3)),
       r'$\left(\dfrac{R}{R+h}\right)^2=0.99$ \quad 1M\\ $h=R\left(\dfrac{1}{\sqrt{0.99}}-1\right)$ \quad 1M\\ $=%s$ m (about %s km) \quad 1A' % (sci(h1), sf(h1 / 1e3)), '1M+1M+1A'),
     P(1, 2, r'由此解釋為何在地面附近做實驗時，一般把 $g$ 當作常數。', r'Hence explain why $g$ is usually treated as a constant in experiments near the ground.',
       r'即使升高數 km，$g$ 的改變也少於 1\%，可略去 \quad 1', r'Even a rise of several km changes $g$ by less than 1\%, which is negligible \quad 1', '1')]))

# =====================================================================
# field S 7
# =====================================================================
Q.append(s(T, 1, 2, 3,
    r'地面的引力場強度為 9.81 N kg$^{-1}$。求離地面 $3R$ 處的引力場強度，$R$ 為地球半徑。',
    r'The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$. Find the field strength at a height of $3R$ above the ground, where $R$ is the radius of the Earth.',
    r'$r=4R$ \quad 1M\\ $g^{\prime}=\dfrac{9.81}{4^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(g0 / 16),
    r'$r=4R$ \quad 1M\\ $g^{\prime}=\dfrac{9.81}{4^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(g0 / 16)))

Q.append(s(T, 1, 2, 3,
    r'某行星表面的引力場強度為 3.70 N kg$^{-1}$。一個在地球上量得質量為 5.00 kg 的工具箱被帶到該行星表面。求工具箱在該行星上的質量及重量。',
    r'The gravitational field strength at the surface of a planet is 3.70 N kg$^{-1}$. A toolbox of mass 5.00 kg measured on the Earth is taken to the planet’s surface. Find the mass and the weight of the toolbox on the planet.',
    r'質量 $=5.00$ kg（不變）\quad 1A\\ 重量 $=5.00(3.70)=%s$ N \quad 1A' % sf(5 * 3.70),
    r'Mass $=5.00$ kg (unchanged) \quad 1A\\ Weight $=5.00(3.70)=%s$ N \quad 1A' % sf(5 * 3.70)))

MJ, RJ = 1.90e27, 6.99e7
gJ = G * MJ / RJ ** 2
Q.append(s(T, 2, 2, 3,
    r'木星的質量為 $1.90\times10^{27}$ kg，半徑為 $6.99\times10^7$ m。求木星「表面」（雲頂）的引力場強度。（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）',
    r'Jupiter has a mass of $1.90\times10^{27}$ kg and a radius of $6.99\times10^7$ m. Find the gravitational field strength at its “surface” (cloud tops). ($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)',
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(1.90\times10^{27})}{(6.99\times10^7)^2}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % sf(gJ),
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(1.90\times10^{27})}{(6.99\times10^7)^2}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % sf(gJ)))

g600 = gh(600e3)
Q.append(s(T, 2, 2, 3,
    r'求離地面 600 km 處的引力場強度。' + CZ,
    r'Find the gravitational field strength at 600 km above the ground. ' + CE,
    r'$r=6.37\times10^6+6.00\times10^5=6.97\times10^6$ m \quad 1M\\ $g=\dfrac{GM}{r^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(g600),
    r'$r=6.37\times10^6+6.00\times10^5=6.97\times10^6$ m \quad 1M\\ $g=\dfrac{GM}{r^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(g600)))

# 原為月球（1.62、1.74e6），與 B10-b2 重複，改為海衞一
gm, Rm = 0.780, 1.35e6
Mm2 = gm * Rm ** 2 / G
Q.append(s(T, 2, 2, 3,
    r'海王星的衞星海衞一表面的引力場強度為 0.780 N kg$^{-1}$，海衞一的半徑為 $1.35\times10^6$ m。求海衞一的質量。（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）',
    r'The gravitational field strength at the surface of Triton, a moon of Neptune, is 0.780 N kg$^{-1}$ and the radius of Triton is $1.35\times10^6$ m. Find the mass of Triton. ($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)',
    r'$M=\dfrac{gR^2}{G}=\dfrac{0.780(1.35\times10^6)^2}{6.67\times10^{-11}}$ \quad 1M\\ $=%s$ kg \quad 1A' % sci(Mm2),
    r'$M=\dfrac{gR^2}{G}=\dfrac{0.780(1.35\times10^6)^2}{6.67\times10^{-11}}$ \quad 1M\\ $=%s$ kg \quad 1A' % sci(Mm2)))

kM, kR = 0.107, 0.53
gx = g0 * kM / kR ** 2
Q.append(s(T, 3, 3, 4,
    r'某行星的質量是地球的 0.107 倍，半徑是地球的 0.53 倍。地面的引力場強度為 9.81 N kg$^{-1}$。求該行星表面的引力場強度，以及一名在地球上重 600 N 的人在該行星上的重量。',
    r'A planet has 0.107 times the mass of the Earth and 0.53 times its radius. The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$. Find the field strength at the planet’s surface and the weight on the planet of a person who weighs 600 N on the Earth.',
    r'$\dfrac{g_P}{g}=\dfrac{0.107}{0.53^2}=%s$ \quad 1M\\ $g_P=%s$ N kg$^{-1}$ \quad 1A\\ 重量 $=600\times%s=%s$ N \quad 1A' % (sf(kM / kR ** 2), sf(gx), sf(kM / kR ** 2), sf(600 * kM / kR ** 2)),
    r'$\dfrac{g_P}{g}=\dfrac{0.107}{0.53^2}=%s$ \quad 1M\\ $g_P=%s$ N kg$^{-1}$ \quad 1A\\ Weight $=600\times%s=%s$ N \quad 1A' % (sf(kM / kR ** 2), sf(gx), sf(kM / kR ** 2), sf(600 * kM / kR ** 2))))

r5 = math.sqrt(GM / 5.0)
Q.append(s(T, 3, 3, 4,
    r'在離地面多高的地方，引力場強度為 5.00 N kg$^{-1}$？' + CZ,
    r'At what height above the ground is the gravitational field strength 5.00 N kg$^{-1}$? ' + CE,
    r'$5.00=\dfrac{GM}{r^2}$ \quad 1M\\ $r=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{5.00}}=%s$ m \quad 1A\\ $h=r-R=%s$ m \quad 1A' % (sci(r5), sci(r5 - RE)),
    r'$5.00=\dfrac{GM}{r^2}$ \quad 1M\\ $r=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{5.00}}=%s$ m \quad 1A\\ $h=r-R=%s$ m \quad 1A' % (sci(r5), sci(r5 - RE))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('weightless', 'MC'): 33, ('weightless', 'SQ'): 20, ('weightless', 'S'): 13,
            ('field', 'MC'): 17, ('field', 'SQ'): 10, ('field', 'S'): 7}
    assert dict(kinds) == want, kinds
    assert len(Q) == 100
    diff = Counter(q['diff'] for q in Q)
    assert 25 <= diff[1] <= 35 and 45 <= diff[2] <= 55 and 15 <= diff[3] <= 25, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 2, ans
    import json
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        js = json.dumps(q, ensure_ascii=False)
        assert '<br' not in js and '上題' not in js and '@' not in js, js[:200]
        assert not __import__('re').search(r'\d\.\d{5,}', js.replace('\\\\', '')), js[:300]
    nfig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q['parts'])))
    nall = sum(1 for q in Q if (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q.get('parts', []))))
    return diff, ans, nfig, nall


_DIFF, _ANS, _NFIG, _NALL = _selfcheck()
if __name__ == '__main__':
    print('題數', len(Q), '難度', dict(_DIFF), 'MC 答案', dict(_ANS), 'SQ 有圖', _NFIG, '有圖題', _NALL)
