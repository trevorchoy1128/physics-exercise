# B3 新題 批次 B3-b2：牛頓第一定律及慣性（n1）、牛頓第三定律（n3）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'n1': {'zh': '牛頓第一定律及慣性', 'en': 'Newton’s first law and inertia'},
          'n3': {'zh': '牛頓第三定律', 'en': 'Newton’s third law'}}
g = 9.81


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
    """科學記數 a\\times10^{b}（不含 $），四捨五入。"""
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


# ---------------- 判斷題選項 ----------------
ORDER = ['1', '2', '3', '12', '13', '23', '123']
SZH = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
       '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
SEN = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
       '23': '(2) and (3) only', '123': '(1), (2) and (3)'}


def stm(correct, others):
    keys = sorted([correct] + list(others), key=ORDER.index)
    assert len(set(keys)) == 4
    return {'opts_zh': [SZH[k] for k in keys], 'opts_en': [SEN[k] for k in keys],
            'answer': 'ABCD'[keys.index(correct)], '_chk': SZH[correct]}


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.6mm]}'


def T(b):
    return PIC + b + END


def F(x1, y1, x2, y2, lab=None, pos='right', opt='thick'):
    """力的箭咀（由物體出發）。"""
    s = r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, x2, y2)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x2, y2, lab)
    return s


def mv(x1, y1, x2, y2):
    """運動方向箭咀，箭咀在線中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, mx, my) +
            r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (mx, my, x2, y2))


def hatch(x1, x2, y, up=False, step=0.25):
    """地面 / 天花：粗線加斜線。"""
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    d = 0.2 if up else -0.2
    x = x1
    while x < x2 - 0.05:
        s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.2, y, x, y + d)
        x += step
    return s


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, pos, lab))


def graph(pts, xmax, ymax, xs, ys, xlab, ylab, cell=0.5, xt=1, yt=1, marks=None):
    """方格（正方形）圖。xt / yt：每隔幾格標刻度。marks：[(x, y, 標籤, 位置)]"""
    nx, ny = int(round(xmax / xs)), int(round(ymax / ys))
    W, H = nx * cell, ny * cell
    X = lambda x: x / xs * cell
    Y = lambda y: y / ys * cell
    b = r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (cell, W, H)
    b += r'\draw[thick,->] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.5, xlab)
    b += r'\draw[thick,->] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.5, ylab)
    for i in range(0, nx + 1, xt):
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * cell, ('%g' % (i * xs)))
    for j in range(yt, ny + 1, yt):
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * cell, ('%g' % (j * ys)))
    b += r'\draw[line width=1.3pt] ' + ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts) + ';'
    for x, y, lab, pos in (marks or []):
        b += r'\fill (%.3f,%.3f) circle (1.5pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(x), Y(y), pos, X(x), Y(y), lab)
    return T(b)


def wheels(x1, x2, y, r=0.22):
    return r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.2f) (%.3f,%.3f) circle (%.2f);' % (x1, y + r, r, x2, y + r, r)


def car_fig(L):
    zh = L == 'zh'
    b = hatch(-2.6, 5.6, 0)
    b += r'\draw[thick,fill=gray!15] (0,0.35) rectangle (3,1.25); \draw[thick,fill=gray!15] (0.55,1.25) -- (0.9,1.85) -- (2.1,1.85) -- (2.45,1.25);'
    b += r'\draw[thick,fill=white] (0.7,0.3) circle (0.3) (2.3,0.3) circle (0.3);'
    b += F(3, 0.8, 4.5, 0.8, '$F$', 'above')
    b += F(0, 0.8, -1.5, 0.8, '$R$', 'above')
    b += F(1.5, 1.85, 1.5, 3.0, '$N$', 'right')
    b += F(1.5, 0.8, 1.5, -0.9, '$W$', 'right')
    b += r'\fill (1.5,0.8) circle (1.5pt);'
    b += mv(3.6, 2.4, 5.2, 2.4) + r'\node[above,font=\footnotesize] at (4.4,2.45) {%s};' % ('運動方向' if zh else 'direction of motion')
    return T(b)


def tape_fig(L, xs, lab_every=None, dim=None, note=None):
    """紙帶：xs 為點的位置（cm，圖上 1 cm = 0.5 單位）。"""
    k = 0.5
    W = xs[-1] * k + 0.8
    b = r'\draw[thick] (-0.4,0) rectangle (%.3f,0.8);' % W
    for i, x in enumerate(xs):
        b += r'\fill (%.3f,0.4) circle (1.6pt);' % (x * k)
    for i, lab in (lab_every or {}).items():
        b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,0.8) {%s};' % (xs[i] * k, lab)
    if dim:
        i, j, lab = dim
        b += r'\draw[gray] (%.3f,0) -- (%.3f,-0.3) (%.3f,0) -- (%.3f,-0.3);' % (xs[i] * k, xs[i] * k, xs[j] * k, xs[j] * k)
        b += dimh(xs[i] * k, xs[j] * k, -0.22, lab)
    if note:
        b += r'\node[below,font=\footnotesize] at (%.3f,-0.9) {%s};' % (W / 2, note)
    return T(b)


def threads_fig(L):
    zh = L == 'zh'
    b = hatch(-1.2, 1.2, 3.2, up=True)
    b += r'\draw[thick] (0,3.2) -- (0,1.75); \draw[thick,fill=gray!50] (0,1.35) circle (0.4);'
    b += r'\draw[thick] (0,0.95) -- (0,-0.3);'
    b += r'\node[right] at (0.05,2.5) {%s};' % ('線 X' if zh else 'thread X')
    b += r'\node[right] at (0.05,0.35) {%s};' % ('線 Y' if zh else 'thread Y')
    b += r'\node[left,align=right,font=\footnotesize] at (-0.45,1.35) {%s};' % ('重金屬球' if zh else 'heavy metal\\\\ball')
    b += F(0, -0.3, 0, -1.3, '拉' if zh else 'pull', 'right')
    return T(b)


def train_fig(L, tilt=25):
    zh = L == 'zh'
    b = hatch(-0.6, 7.6, 0)
    b += r'\draw[thick] (0,0.45) rectangle (7,3.2);'
    b += wheels(1.0, 6.0, 0, 0.22) + r'\draw[thick,fill=white] (1.6,0.22) circle (0.22) (5.4,0.22) circle (0.22);'
    px, py, l = 3.5, 3.2, 1.9
    a = math.radians(tilt)
    bx, by = px + l * math.sin(a), py - l * math.cos(a)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f); \fill (%.3f,%.3f) circle (0.13);' % (px, py, bx, by, bx, by)
    b += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px, py - l - 0.2)
    b += mv(4.5, 3.75, 6.6, 3.75) + r'\node[above,font=\footnotesize] at (5.55,3.8) {%s};' % ('火車的運動方向' if zh else 'direction of motion of the train')
    b += r'\node[left,font=\footnotesize] at (%.3f,%.3f) {%s};' % (px - 0.15, py - 1.0, '鉛垂線' if zh else 'vertical')
    return T(b)


def trolley_bottle_fig(L):
    zh = L == 'zh'
    b = hatch(-0.8, 6.2, 0)
    b += r'\draw[thick,fill=gray!15] (0,0.44) rectangle (2.6,0.8);' + wheels(0.5, 2.1, 0)
    b += r'\draw[thick,fill=white] (1.0,0.8) rectangle (1.6,2.6); \draw[thick,fill=white] (1.15,2.6) rectangle (1.45,2.95);'
    b += r'\node[left,font=\footnotesize] at (0.95,2.0) {%s};' % ('膠樽' if zh else 'bottle')
    b += r'\draw[thick] (2.6,0.62) -- (4.2,0.62);'
    b += F(4.2, 0.62, 5.5, 0.62, '突然拉動' if zh else 'sudden pull', 'above')
    b += r'\node[left,font=\footnotesize] at (0,0.62) {%s};' % ('小車' if zh else 'trolley')
    return T(b)


def airtrack_fig(L):
    zh = L == 'zh'
    b = r'\draw[thick,fill=gray!20] (0,0) rectangle (9,0.3);'
    b += r'\draw[thick] (0.3,0) -- (0.3,-0.7) (8.7,0) -- (8.7,-0.7); \draw[thick] (-0.2,-0.7) -- (9.2,-0.7);'
    b += r'\draw[thick,fill=white] (1.0,0.3) -- (1.3,0.75) -- (2.5,0.75) -- (2.8,0.3) -- cycle;'
    b += r'\fill (1.8,0.75) rectangle (2.0,1.35);'
    b += r'\node[above,font=\footnotesize] at (1.9,1.35) {%s};' % ('擋光片' if zh else 'card')
    b += r'\node[left,font=\footnotesize] at (1.15,0.6) {%s};' % ('滑車' if zh else 'glider')
    for x, n in ((4.0, 'X'), (7.2, 'Y')):
        b += r'\draw[thick] (%.2f,0.3) -- (%.2f,1.9) -- (%.2f,1.9) -- (%.2f,0.3);' % (x - 0.35, x - 0.35, x + 0.35, x + 0.35)
        b += r'\node[above] at (%.2f,1.9) {%s};' % (x, ('光閘 ' if zh else 'light gate ') + n)
    b += mv(2.9, 1.0, 3.5, 1.0)
    b += r'\node[below,font=\footnotesize] at (6.0,-0.7) {%s};' % ('氣墊導軌（水平）' if zh else 'air track (horizontal)')
    return T(b)


def suitcase_fig(L):
    b = hatch(-2.2, 5.4, 0)
    b += r'\draw[thick,fill=gray!15] (0,0) rectangle (2.0,1.4);'
    b += r'\draw[thick] (2.0,0.7) -- (3.0,0.7);'
    b += F(3.0, 0.7, 4.3, 0.7, '80 N', 'right')
    b += F(0, 0.35, -1.4, 0.35, '$f$', 'left')
    b += F(1.0, 1.4, 1.0, 2.5, '$N$', 'right')
    b += F(1.0, 0.7, 1.0, -0.9, '$W$', 'right')
    b += r'\fill (1.0,0.7) circle (1.5pt);'
    return T(b)


def lorry_fig(L):
    zh = L == 'zh'
    b = hatch(-0.6, 9.0, 0)
    b += r'\draw[thick,fill=gray!15] (0,0.55) rectangle (6.0,0.85);'
    b += r'\draw[thick,fill=gray!15] (6.0,0.55) -- (6.0,2.6) -- (7.3,2.6) -- (8.1,1.6) -- (8.1,0.55) -- cycle;'
    b += r'\draw[thick,fill=white] (1.0,0.28) circle (0.28) (2.0,0.28) circle (0.28) (7.2,0.28) circle (0.28);'
    b += r'\draw[thick,fill=white] (0.6,0.85) rectangle (1.8,1.85); \node at (1.2,1.35) {%s};' % ('木箱' if zh else 'crate')
    b += r'\draw[gray] (1.8,1.85) -- (1.8,2.55) (6.0,2.6) -- (6.0,2.75);'
    b += dimh(1.8, 6.0, 2.4, '3.0 m', 'above')
    b += mv(5.0, 3.35, 7.6, 3.35) + r'\node[above,font=\footnotesize] at (6.3,3.4) {%s};' % ('12 m s$^{-1}$')
    b += r'\node[above,font=\footnotesize] at (4.0,0.85) {%s};' % ('光滑車斗' if zh else 'smooth deck')
    return T(b)


def strobe_fig(L):
    """氣墊桌上冰球的頻閃照片，背景為正方形方格（每格 = 5.0 cm）。"""
    zh = L == 'zh'
    cell = 0.5
    b = r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.2f] (8.0,2.0); \draw (0,0) rectangle (8.0,2.0);' % cell
    for i in range(6):
        x = 0.75 + i * 1.5
        if x > 7.9:
            break
        b += r'\draw[thick,fill=gray!50] (%.3f,1.0) circle (0.2);' % x
    b += mv(0.2, 2.35, 1.8, 2.35)
    b += r'\node[below,font=\footnotesize] at (4.0,-0.05) {%s};' % ('每格的邊長 = 5.0 cm' if zh else 'side of each square = 5.0 cm')
    return T(b)


def lamp_fig(L):
    zh = L == 'zh'
    b = hatch(-1.4, 1.4, 3.0, up=True)
    b += r'\draw[thick] (0,3.0) -- (0,1.3);'
    b += r'\draw[thick,fill=gray!20] (-0.25,1.3) -- (0.25,1.3) -- (0.8,0.5) -- (-0.8,0.5) -- cycle;'
    b += r'\node[right,font=\footnotesize] at (0.05,2.2) {%s};' % ('電線' if zh else 'cord')
    b += r'\node[right,font=\footnotesize] at (0.85,0.75) {%s};' % ('吊燈' if zh else 'lamp')
    b += r'\node[left,font=\footnotesize] at (-1.4,3.05) {%s};' % ('天花板' if zh else 'ceiling')
    return T(b)


def spring_trolley_fig(L):
    zh = L == 'zh'
    b = hatch(-0.4, 7.4, 0)
    b += r'\draw[thick,fill=gray!15] (0.2,0.44) rectangle (2.6,1.45);' + wheels(0.7, 2.1, 0)
    b += r'\draw[thick,fill=gray!15] (4.4,0.44) rectangle (6.8,1.45);' + wheels(4.9, 6.3, 0)
    zz = ' -- '.join('(%.3f,%.3f)' % (2.6 + i * 0.18, 0.82 + (0.18 if i % 2 else -0.18) * (0 < i < 10)) for i in range(11))
    b += r'\draw[thick] %s;' % zz
    b += r'\node[align=center,font=\footnotesize] at (1.4,0.95) {A\\0.60 kg}; \node[align=center,font=\footnotesize] at (5.6,0.95) {B\\0.90 kg};'
    b += r'\draw[gray] (3.5,1.0) -- (3.5,1.65); \node[above,font=\footnotesize] at (3.5,1.65) {%s};' % ('壓縮了的彈簧' if zh else 'compressed spring')
    return T(b)


def balloon_fig(L):
    zh = L == 'zh'
    b = r'\draw[thick] (0,0) -- (0,2.4) (9,0) -- (9,2.4); \draw (0,2.0) -- (9,2.0);'
    b += r'\draw[line width=2pt] (3.6,2.0) -- (5.0,2.0);'
    b += r'\draw[thick,fill=gray!20] (4.3,1.5) ellipse (1.1 and 0.5);'
    b += r'\draw[thick] (3.2,1.5) -- (2.9,1.35) -- (2.9,1.65) -- cycle;'
    for y in (1.25, 1.5, 1.75):
        b += r'\draw[-{Stealth[length=1.6mm]}] (2.8,%.2f) -- (1.9,%.2f);' % (y, y + (y - 1.5) * 0.8)
    b += r'\node[left,font=\footnotesize] at (1.85,1.5) {%s};' % ('空氣' if zh else 'air')
    b += r'\node[above,font=\footnotesize] at (4.3,2.05) {%s};' % ('飲管' if zh else 'straw')
    b += r'\node[below,font=\footnotesize] at (4.3,1.0) {%s};' % ('氣球' if zh else 'balloon')
    b += r'\node[below,font=\footnotesize] at (7.2,1.95) {%s};' % ('水平的繩' if zh else 'horizontal string')
    return T(b)


def block_table_fig(L, lab, P='$P$', Q='$Q$'):
    b = r'\draw[thick] (-1.6,0) -- (3.6,0); \draw[thick] (-1.3,0) -- (-1.3,-1.4) (3.3,0) -- (3.3,-1.4);'
    b += r'\draw[thick,fill=gray!15] (0,0) rectangle (2.0,1.1); \node[left] at (0.95,0.75) {%s};' % lab
    b += F(1.0, 1.1, 1.0, 2.2, Q, 'right')
    b += F(1.0, 0.55, 1.0, -1.0, P, 'right')
    b += r'\fill (1.0,0.55) circle (1.5pt);'
    return T(b)


def magnet_balance_fig(L, reading):
    zh = L == 'zh'
    b = r'\draw[thick,fill=gray!10] (0,0) rectangle (3.2,0.8); \draw[thick] (0.3,0.8) rectangle (2.9,0.95);'
    b += r'\draw[thick,fill=white] (0.9,0.15) rectangle (2.3,0.6); \node[font=\footnotesize] at (1.6,0.375) {%s g};' % reading
    b += r'\draw[thick,fill=gray!40] (1.1,0.95) rectangle (2.1,1.35); \draw[thick,fill=white] (1.1,1.35) rectangle (2.1,1.75);'
    b += r'\node[font=\footnotesize] at (1.6,1.15) {S}; \node[font=\footnotesize] at (1.6,1.55) {N};'
    b += r'\draw[thick,fill=white] (1.1,2.4) rectangle (2.1,2.8); \draw[thick,fill=gray!40] (1.1,2.8) rectangle (2.1,3.2);'
    b += r'\node[font=\footnotesize] at (1.6,2.6) {N}; \node[font=\footnotesize] at (1.6,3.0) {S};'
    b += r'\draw[thick] (2.1,3.0) -- (4.2,3.0); \draw[thick] (4.2,-0.2) -- (4.2,3.6); \draw[thick] (3.7,-0.2) -- (4.7,-0.2);'
    b += r'\node[right,font=\footnotesize] at (4.3,2.2) {%s};' % ('鐵架' if zh else 'stand')
    b += r'\node[left,font=\footnotesize] at (1.05,2.8) {%s};' % ('磁鐵 Y' if zh else 'magnet Y')
    b += r'\node[left,font=\footnotesize] at (1.05,1.35) {%s};' % ('磁鐵 X' if zh else 'magnet X')
    b += r'\node[below,font=\footnotesize] at (1.6,-0.05) {%s};' % ('電子天平' if zh else 'electronic balance')
    return T(b)


def skate_fig(L):
    zh = L == 'zh'
    b = hatch(-0.4, 9.4, 0)
    b += r'\draw[thick,fill=gray!15] (0.2,0.38) rectangle (1.4,1.9); \draw[thick] (0,0.3) -- (1.6,0.3);' + wheels(0.35, 1.25, 0, 0.15)
    b += r'\draw[thick,fill=gray!15] (7.6,0.38) rectangle (8.8,1.9); \draw[thick] (7.4,0.3) -- (9.0,0.3);' + wheels(7.75, 8.65, 0, 0.15)
    b += r'\node[align=center] at (0.8,1.14) {A\\60 kg}; \node[align=center] at (8.2,1.14) {B\\40 kg};'
    b += r'\draw[thick] (1.4,1.4) -- (7.6,1.4); \node[above,font=\footnotesize] at (4.5,1.4) {%s};' % ('繩' if zh else 'rope')
    b += r'\draw[gray] (0.8,1.9) -- (0.8,2.6) (8.2,1.9) -- (8.2,2.6);'
    b += dimh(0.8, 8.2, 2.45, '10 m', 'above')
    return T(b)


def kayak_fig(L):
    zh = L == 'zh'
    b = r'\draw[thick,gray] (-0.5,0) -- (8.5,0);'
    b += r'\draw[thick,fill=gray!15] (1.0,0.5) -- (7.0,0.5) -- (6.2,-0.15) -- (1.8,-0.15) -- cycle;'
    b += r'\draw[thick] (4.0,0.5) -- (4.0,1.2); \draw[thick,fill=white] (4.0,1.45) circle (0.25);'
    b += r'\draw[line width=1.6pt] (2.6,-0.8) -- (5.0,1.9); \fill (2.6,-0.8) ellipse (0.12 and 0.3);'
    b += mv(6.0, 2.1, 7.8, 2.1) + r'\node[above,font=\footnotesize] at (6.9,2.15) {%s};' % ('前進方向' if zh else 'forward')
    b += r'\node[right,font=\footnotesize] at (5.0,1.9) {%s};' % ('槳' if zh else 'paddle')
    b += r'\node[below,font=\footnotesize] at (7.6,-0.05) {%s};' % ('水面' if zh else 'water surface')
    return T(b)


def stack_fig(L):
    b = r'\draw[thick] (-1.6,0) -- (3.6,0); \draw[thick] (-1.3,0) -- (-1.3,-1.4) (3.3,0) -- (3.3,-1.4);'
    b += r'\draw[thick,fill=gray!25] (0,0) rectangle (2.0,1.0); \node at (1.0,0.5) {B (3.0 kg)};'
    b += r'\draw[thick,fill=white] (0.45,1.0) rectangle (1.55,1.7); \node at (1.0,1.35) {A};'
    b += r'\node[right,font=\footnotesize] at (1.6,1.45) {1.0 kg};'
    return T(b)


def drone_fig(L):
    zh = L == 'zh'
    b = r'\draw[thick,fill=gray!20] (-0.6,0) rectangle (0.6,0.4);'
    b += r'\draw[thick] (-0.6,0.3) -- (-1.6,0.3) (0.6,0.3) -- (1.6,0.3);'
    b += r'\draw[thick] (-1.6,0.3) -- (-1.6,0.55) (1.6,0.3) -- (1.6,0.55);'
    b += r'\draw[line width=1.5pt] (-2.2,0.55) -- (-1.0,0.55) (1.0,0.55) -- (2.2,0.55);'
    for x in (-1.9, -1.3, 1.3, 1.9):
        b += r'\draw[gray,-{Stealth[length=1.8mm]}] (%.2f,0.2) -- (%.2f,-0.9);' % (x, x)
    b += r'\node[below,font=\footnotesize] at (0,-0.95) {%s};' % ('被推向下的空氣' if zh else 'air pushed downwards')
    b += r'\node[above,font=\footnotesize] at (0,0.6) {%s};' % ('旋翼' if zh else 'rotors')
    return T(b)


def vt3_fig(L):
    zh = L == 'zh'
    return graph([(0, 0), (2, 6), (6, 6), (8, 2), (10, 2)], 10, 8, 1, 1,
                 '$t$ / s', '$v$ / m s$^{-1}$', cell=0.45, xt=2, yt=2,
                 marks=[(2, 6, 'P', 'above'), (6, 6, 'Q', 'above'), (8, 2, 'R', 'below'), (10, 2, 'S', 'above')])


Q = []


def MC(diff, topic, zh, en, why_zh, why_en, opts=None, answer=None, chk=None, s=None, **kw):
    q = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'why_zh': why_zh, 'why_en': why_en}
    if s:
        q.update(s)
    else:
        if isinstance(opts, tuple):
            q['opts_zh'], q['opts_en'] = opts
        else:
            q['opts'] = opts
        q['answer'] = answer
        q['_chk'] = chk
    q.update(kw)
    Q.append(q)


def S(diff, topic, marks, lines, zh, en, az, ae, **kw):
    q = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    q.update(kw)
    Q.append(q)


def P(marks, lines, zh, en, mz, me, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}


def SQ(diff, topic, zh, en, parts, **kw):
    q = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    q.update(kw)
    Q.append(q)


def figs(fn, n=1, *a):
    return {'fig_zh': fn('zh', *a), 'fig_en': fn('en', *a), 'cap_zh': '圖 %d' % n, 'cap_en': 'Figure %d' % n}


# ======================================================================
#  n1 — MC（25）
# ======================================================================
MC(1, 'n1', r'作用於某物體的合力在一段時間內保持為零。在這段時間內，以下哪些描述必定正確？\\(1) 物體的速率不變。\\(2) 物體的運動方向不變。\\(3) 物體的加速度為零。',
   r'The net force acting on an object remains zero for a period of time. Which of the following must be correct during this period?\\(1) The speed of the object is unchanged.\\(2) The direction of motion of the object is unchanged.\\(3) The acceleration of the object is zero.',
   r'合力為零時，物體保持靜止或作勻速直線運動，即速度（速率及方向）不變，加速度為零，所以 (1)、(2)、(3) 都正確。只選部分句子的人忽略了速度包括大小和方向。',
   r'With zero net force, the object stays at rest or moves with uniform velocity in a straight line, so its velocity (both speed and direction) is constant and its acceleration is zero: (1), (2) and (3) are all correct. Choosing only some statements ignores that velocity includes both magnitude and direction.',
   s=stm('123', ['12', '13', '3']))

MC(1, 'n1', r'以下哪一個物理量決定物體慣性的大小？', r'Which of the following physical quantities determines the size of the inertia of an object?',
   r'慣性只由質量決定，質量愈大，愈難改變其運動狀態。速率、所受的力及所在的高度都與慣性無關。',
   r'Inertia depends only on mass: the greater the mass, the harder it is to change its state of motion. Speed, the force acting on it and its height have nothing to do with inertia.',
   opts=(['物體的質量', '物體的速率', '物體所受的合力', '物體離地面的高度'], ['the mass of the object', 'the speed of the object', 'the net force on the object', 'the height of the object above the ground']),
   answer='A', chk='物體的質量')

MC(1, 'n1', r'下列哪一個物體的慣性最大？', r'Which of the following objects has the greatest inertia?',
   r'慣性只取決於質量，與速率無關。停泊着的 1200 kg 小型貨車質量最大，所以慣性最大。選 A 或 B 的人誤以為速率愈高慣性愈大。',
   r'Inertia depends only on mass, not on speed. The parked 1200 kg van has the greatest mass, so it has the greatest inertia. Choosing A or B wrongly assumes that a higher speed means greater inertia.',
   opts=(['以 25 m s$^{-1}$ 飛行的 0.40 kg 足球', '以 12 m s$^{-1}$ 行駛的 90 kg 電單車', '以 9 m s$^{-1}$ 奔跑的 70 kg 運動員', '停泊着的 1200 kg 小型貨車'],
         ['a 0.40 kg football flying at 25 m s$^{-1}$', 'a 90 kg motorcycle travelling at 12 m s$^{-1}$', 'a 70 kg athlete running at 9 m s$^{-1}$', 'a parked 1200 kg van']),
   answer='D', chk='停泊着的 1200 kg 小型貨車')

MC(1, 'n1', r'一名太空人把一個質量 20 kg 的儀器箱由地球帶到月球。與在地球上比較，儀器箱在月球上的質量和慣性分別會怎樣？',
   r'An astronaut takes an instrument box of mass 20 kg from the Earth to the Moon. Compared with on the Earth, how do the mass and the inertia of the box on the Moon change?',
   r'質量是物體所含物質的量，不隨地點改變；慣性由質量決定，所以兩者都不變。在月球上改變的只是重量。選 B 或 D 的人把慣性與重量混淆。',
   r'Mass is the quantity of matter and does not depend on location; inertia depends on mass, so both are unchanged. Only the weight changes on the Moon. Choosing B or D confuses inertia with weight.',
   opts=(['質量不變，慣性不變', '質量不變，慣性變小', '質量變小，慣性變小', '質量變小，慣性不變'],
         ['mass unchanged, inertia unchanged', 'mass unchanged, inertia smaller', 'mass smaller, inertia smaller', 'mass smaller, inertia unchanged']),
   answer='A', chk='質量不變，慣性不變')

MC(2, 'n1', r'一艘太空船在遠離所有星體的太空中，開動引擎加速 10 s 後關掉引擎。引擎關掉後，太空船會',
   r'A spacecraft far away from all stars and planets fires its engine for 10 s to speed up and then switches off the engine. After the engine is switched off, the spacecraft will',
   r'引擎關掉後太空船不受任何力（合力為零），根據牛頓第一定律，它會以關掉引擎一刻的速度作勻速直線運動。A 誤以為要有力才能維持運動；B、C 誤以為關掉引擎後仍有加速度。',
   r'After the engine is off, no force acts on the spacecraft (net force zero). By Newton’s first law it moves with uniform velocity equal to its velocity at the moment the engine was switched off. A wrongly assumes a force is needed to keep it moving; B and C wrongly assume it still accelerates.',
   opts=(['逐漸減速，最後停下', '繼續加速，但加速度逐漸減小', '以恆定的加速度繼續加速', '以關掉引擎時的速度作勻速直線運動'],
         ['slow down gradually and finally stop', 'keep speeding up with a decreasing acceleration', 'keep speeding up with a constant acceleration', 'move in a straight line at the velocity it had when the engine was switched off']),
   answer='D', chk='以關掉引擎時的速度作勻速直線運動')

MC(2, 'n1', r'一輛巴士停在車站，車頂掛着一個吊環。巴士突然向前起動時，吊環會向後擺。這是因為',
   r'A bus is at rest at a bus stop with a hanging strap attached to its ceiling. When the bus suddenly starts moving forward, the strap swings backwards. This is because',
   r'吊環由於慣性傾向保持原來的靜止狀態；巴士的頂部向前加速，所以吊環相對巴士向後擺。並沒有「向後的力」推吊環（A、B 錯）；慣性不是力，亦不會因加速而變大（D 錯）。',
   r'Due to its inertia the strap tends to stay at rest while the roof of the bus accelerates forwards, so the strap swings backwards relative to the bus. No “backward force” pushes the strap (A and B are wrong); inertia is not a force and does not increase with acceleration (D is wrong).',
   opts=(['巴士對吊環施加一個向後的力', '空氣對吊環施加一個向後的阻力', '吊環由於慣性，傾向保持靜止', '巴士加速時吊環的慣性增加'],
         ['the bus exerts a backward force on the strap', 'the air exerts a backward resistive force on the strap', 'the strap tends to remain at rest due to its inertia', 'the inertia of the strap increases when the bus accelerates']),
   answer='C', chk='吊環由於慣性，傾向保持靜止')

MC(2, 'n1', r'把地氈掛在晾衣繩上，用棍用力拍打地氈，塵埃便會從地氈跌出來。以下哪一項是最佳的解釋？',
   r'A carpet is hung on a clothes line and beaten hard with a stick. Dust then falls out of the carpet. Which of the following is the best explanation?',
   r'拍打時地氈突然向前移動，塵埃由於慣性傾向保持靜止，於是與地氈分離，再因重量落下。A 錯在慣性不是力；B 中棍並沒有直接打中每粒塵埃；D 的說法與慣性的意思相反。',
   r'When beaten, the carpet suddenly moves while the dust, due to its inertia, tends to stay at rest. The dust separates from the carpet and falls because of its weight. A is wrong as inertia is not a force; in B the stick does not hit every dust particle; D contradicts the meaning of inertia.',
   opts=(['塵埃受到一個稱為「慣性」的力而飛出', '棍直接把每粒塵埃打出地氈', '地氈突然移動，塵埃由於慣性傾向保持靜止，於是與地氈分離', '塵埃的質量很小，所以沒有慣性'],
         ['a force called “inertia” acts on the dust and throws it out', 'the stick hits each dust particle directly out of the carpet', 'the carpet suddenly moves while the dust tends to remain at rest due to its inertia, so they separate', 'the dust has a very small mass, so it has no inertia']),
   answer='C', chk='地氈突然移動，塵埃由於慣性傾向保持靜止，於是與地氈分離')

MC(2, 'n1', r'以下哪些關於慣性的陳述是正確的？\\(1) 一輛汽車行駛得愈快，它的慣性便愈大。\\(2) 在「失重」的太空站內，物體仍然有慣性。\\(3) 慣性是物體抗拒改變其運動狀態的性質。',
   r'Which of the following statements about inertia are correct?\\(1) The faster a car travels, the greater its inertia.\\(2) Objects in a “weightless” space station still have inertia.\\(3) Inertia is the property of an object to resist changes in its state of motion.',
   r'(1) 錯：慣性只與質量有關，與速率無關。(2) 對：太空站內物體雖然「失重」，質量不變，所以仍有慣性。(3) 對：這是慣性的定義。',
   r'(1) is wrong: inertia depends only on mass, not on speed. (2) is correct: objects in the station are “weightless” but their mass is unchanged, so they still have inertia. (3) is correct: this is the meaning of inertia.',
   s=stm('23', ['1', '2', '12']))

MC(2, 'n1', r'圖中是一架玩具車沿直線運動的速度–時間線圖，O 為原點。在哪一段時間內，作用於玩具車的合力為零？',
   r'The figure shows the velocity–time graph of a toy car moving along a straight line, where O is the origin. During which period(s) is the net force acting on the toy car zero?',
   r'合力為零時速度不變，即 $v$–$t$ 線圖是水平線：PQ（2 s 至 6 s）及 RS（8 s 至 10 s）。OP 及 QR 段速度在改變，合力不為零。只選 PQ 的人忽略了 RS 雖然速率較低，速度亦是恆定的。',
   r'With zero net force the velocity is constant, i.e. the $v$–$t$ graph is horizontal: PQ (2 s to 6 s) and RS (8 s to 10 s). In OP and QR the velocity is changing, so the net force is not zero. Choosing PQ only misses that RS also has a constant (though smaller) velocity.',
   opts=(['只有 PQ 和 RS', '只有 OP', '只有 PQ', '只有 OP 和 QR'], ['PQ and RS only', 'OP only', 'PQ only', 'OP and QR only']),
   answer='A', chk='只有 PQ 和 RS', **{'fig_zh': vt3_fig('zh'), 'fig_en': vt3_fig('en')})

MC(2, 'n1', r'一部吊機以恆定速度把一件貨物豎直向下放到地面。以下哪些陳述是正確的？\\(1) 鋼纜對貨物的拉力等於貨物的重量。\\(2) 作用於貨物的合力為零。\\(3) 由於貨物向下移動，貨物的重量大於鋼纜的拉力。',
   r'A crane lowers a load vertically downwards to the ground at a constant velocity. Which of the following statements are correct?\\(1) The tension in the cable acting on the load equals the weight of the load.\\(2) The net force on the load is zero.\\(3) As the load moves downwards, its weight is greater than the tension in the cable.',
   r'速度恆定，所以合力為零，拉力等於重量：(1)、(2) 正確。(3) 錯：運動方向不代表合力方向；只有在向下加速時重量才大於拉力。',
   r'The velocity is constant, so the net force is zero and the tension equals the weight: (1) and (2) are correct. (3) is wrong: the direction of motion does not show the direction of the net force; the weight would exceed the tension only if the load accelerated downwards.',
   s=stm('12', ['13', '23', '123']))

F11, R11 = 2400, 2400
MC(1, 'n1', r'一輛汽車在平直的路上以恆定速度行駛。引擎經車輪提供 2400 N 的向前驅動力。作用於汽車的總阻力（空氣阻力及摩擦力）是多少？',
   r'A car travels at constant velocity along a straight level road. The engine provides a forward driving force of 2400 N through the wheels. What is the total resistive force (air resistance and friction) acting on the car?',
   r'速度恆定，合力為零，所以總阻力等於驅動力 2400 N，方向向後。A 誤以為汽車勻速時沒有阻力；B 只取一半；D 誤以為阻力要大於驅動力才能「保持」速度。',
   r'The velocity is constant, so the net force is zero and the total resistive force equals the driving force, 2400 N backwards. A wrongly assumes no resistance at constant velocity; B halves the value; D wrongly assumes the resistance must exceed the driving force.',
   opts=['0 N', '1200 N', '2400 N', '4800 N'], answer='C', chk='2400 N')

MC(3, 'n1', r'一列火車在平直路軌上向前加速。車廂內一名乘客在地板上 X 點的正上方放手，讓一個硬幣由靜止（相對火車）跌下。不計空氣阻力。相對火車而言，硬幣會落在',
   r'A train is accelerating forwards along a straight level track. A passenger in a carriage releases a coin from rest (relative to the train) directly above point X on the floor. Neglect air resistance. Relative to the train, the coin lands',
   r'放手後硬幣在水平方向不受力，由於慣性它保持放手一刻的水平速度；但火車繼續向前加速，速度愈來愈大，所以地板相對硬幣向前移，硬幣落在 X 點的後方。若火車勻速行駛，硬幣才會落在 X 點上（A）。',
   r'After release no horizontal force acts on the coin, so by inertia it keeps the horizontal velocity it had at release. The train keeps accelerating and moves faster and faster, so the floor moves forward relative to the coin, which lands behind X. The coin would land on X (A) only if the train moved at constant velocity.',
   opts=(['在 X 點上', '在 X 點的前方', '在 X 點的後方', '在 X 點的前方或後方，視乎火車的速率'],
         ['on X', 'in front of X', 'behind X', 'in front of or behind X, depending on the speed of the train']),
   answer='C', chk='在 X 點的後方')

MC(2, 'n1', r'以下哪些關於汽車安全帶的陳述是正確的？\\(1) 汽車急停時，安全帶向乘客施力，使乘客與汽車一同減速。\\(2) 若沒有扣上安全帶，汽車急停時，乘客會由於慣性繼續以原來的速度向前移動。\\(3) 安全帶可減小乘客的慣性。',
   r'Which of the following statements about car seat belts are correct?\\(1) When the car stops suddenly, the seat belt exerts a force on the passenger so that the passenger slows down together with the car.\\(2) Without a seat belt, when the car stops suddenly the passenger continues to move forward at the original speed due to inertia.\\(3) A seat belt reduces the inertia of the passenger.',
   r'(1) 對：安全帶提供向後的力令乘客減速。(2) 對：沒有足夠的力作用時，乘客由於慣性保持原來速度。(3) 錯：慣性由質量決定，安全帶不能改變乘客的慣性。',
   r'(1) is correct: the belt provides the backward force that slows the passenger down. (2) is correct: without enough force the passenger keeps the original velocity due to inertia. (3) is wrong: inertia is determined by mass, which the belt cannot change.',
   s=stm('12', ['2', '13', '123']))

MC(2, 'n1', r'一輛靜止的汽車被後面的車撞擊，突然向前加速。車內的司機沒有使用頭枕，他的頭部會',
   r'A stationary car is hit from behind and suddenly accelerates forwards. The driver inside is not protected by a headrest. His head will',
   r'座椅推動司機的身體向前加速，但頭部由於慣性傾向保持靜止，所以頭部相對身體向後仰，可能扭傷頸部；頭枕可推動頭部與身體一同加速。B 是汽車急停的情況。',
   r'The seat pushes the driver’s body forwards, but his head tends to stay at rest due to inertia, so the head jerks backwards relative to the body and the neck may be injured. A headrest pushes the head forward together with the body. B describes a sudden stop.',
   opts=(['相對身體向後仰', '相對身體向前衝', '與身體一同向前移動，不會相對身體移動', '先向前衝，然後向後仰'],
         ['jerk backwards relative to his body', 'jerk forwards relative to his body', 'move forward together with his body without moving relative to it', 'jerk forwards first and then backwards']),
   answer='A', chk='相對身體向後仰')

MC(1, 'n1', r'一個金屬球在一個完全光滑（沒有摩擦力及空氣阻力）的水平面上滾動。金屬球會',
   r'A metal ball rolls on a perfectly smooth horizontal surface (no friction and no air resistance). The ball will',
   r'水平方向沒有任何力，重量與正向反作用力互相抵消，合力為零，所以金屬球以恆定速度一直滾動。A、B 誤以為運動需要力來維持；D 誤以為沒有力時會加速。',
   r'No horizontal force acts and the weight balances the normal force, so the net force is zero and the ball keeps rolling at constant velocity. A and B wrongly assume a force is needed to maintain motion; D wrongly assumes it speeds up.',
   opts=(['逐漸減速至停下', '先勻速滾動，然後減速', '以恆定速度一直滾動', '愈滾愈快'],
         ['slow down gradually and stop', 'roll at constant speed first and then slow down', 'keep rolling at constant velocity', 'roll faster and faster']),
   answer='C', chk='以恆定速度一直滾動')

MC(3, 'n1', r'一輛貨車以恆定速度在平直的路上行駛，車斗上的一個木箱與貨車保持相對靜止。作用於木箱的摩擦力',
   r'A lorry travels at constant velocity along a straight level road. A crate on the deck of the lorry remains at rest relative to the lorry. The friction acting on the crate',
   r'木箱與貨車一同作勻速運動，合力為零。水平方向若只有摩擦力一個力，它必須是零。很多人以為木箱要有向前的摩擦力「帶着」才能前進（A），這違反牛頓第一定律。',
   r'The crate moves with uniform velocity together with the lorry, so the net force on it is zero. Friction is the only possible horizontal force, so it must be zero. Many think a forward friction is needed to “carry” the crate along (A), which contradicts Newton’s first law.',
   opts=(['向前，大小不為零', '向後，大小不為零', '等於木箱的重量', '是零'],
         ['is forward and non-zero', 'is backward and non-zero', 'is equal to the weight of the crate', 'is zero']),
   answer='D', chk='是零')

MC(2, 'n1', r'一名行人踩到香蕉皮，腳突然向前滑。他會向哪一方跌倒？為甚麼？',
   r'A pedestrian steps on a banana skin and his feet suddenly slide forwards. In which direction will he fall, and why?',
   r'腳突然向前滑，上身由於慣性傾向保持原來的運動狀態（未有同樣向前加速），所以上身相對雙腳落後，人向後跌。B 是被石頭絆倒（腳突然停下）的情況。',
   r'The feet suddenly slide forwards while the upper body, due to inertia, tends to keep its original state of motion (it does not speed up with the feet), so the upper body is left behind and he falls backwards. B describes tripping over a stone (the feet suddenly stop).',
   opts=(['向後跌，因為上身由於慣性未能跟隨雙腳向前加速', '向前跌，因為上身由於慣性繼續向前移動', '向後跌，因為香蕉皮對他施加一個向後的力', '向前跌，因為香蕉皮令他的慣性減小'],
         ['backwards, because due to inertia his upper body does not speed up with his feet', 'forwards, because due to inertia his upper body continues to move forward', 'backwards, because the banana skin exerts a backward force on him', 'forwards, because the banana skin reduces his inertia']),
   answer='A', chk='向後跌，因為上身由於慣性未能跟隨雙腳向前加速')

MC(1, 'n1', r'以下哪一個情況\textbf{不是}由慣性引起的？', r'Which of the following is \textbf{NOT} a result of inertia?',
   r'火箭向後噴出氣體，氣體對火箭施加向前的反作用力，這是牛頓第三定律的例子，與慣性無關。其餘三項都是物體傾向保持原來運動狀態的例子。',
   r'A rocket expels gas backwards and the gas exerts a forward reaction force on the rocket; this is an example of Newton’s third law, not inertia. The other three are examples of objects tending to keep their state of motion.',
   opts=(['巴士急剎車時，站着的乘客向前衝', '把鬆了的鎚頭向下撞擊鎚柄末端，鎚頭便會套緊', '火箭向後噴出氣體而向前加速', '運動員衝過終點後不能立即停下'],
         ['standing passengers lurch forward when a bus brakes suddenly', 'a loose hammer head is tightened by banging the end of the handle downwards', 'a rocket accelerates forward by expelling gas backwards', 'a runner cannot stop immediately after crossing the finishing line']),
   answer='C', chk='火箭向後噴出氣體而向前加速')

MC(2, 'n1', r'一架飛機在空中以恆定速度水平飛行。以下哪些陳述是正確的？\\(1) 引擎的推力等於空氣阻力。\\(2) 升力等於飛機的重量。\\(3) 合力的方向與飛機的運動方向相同。',
   r'An aircraft flies horizontally at constant velocity. Which of the following statements are correct?\\(1) The thrust of the engines equals the air resistance.\\(2) The lift equals the weight of the aircraft.\\(3) The net force is in the direction of motion of the aircraft.',
   r'速度恆定，合力為零：水平方向推力等於空氣阻力，豎直方向升力等於重量，所以 (1)、(2) 正確。(3) 錯：合力為零，沒有方向可言；「運動方向必有合力」是常見誤解。',
   r'The velocity is constant, so the net force is zero: horizontally thrust equals air resistance, and vertically lift equals weight, so (1) and (2) are correct. (3) is wrong: the net force is zero; thinking a net force must act along the motion is a common misconception.',
   s=stm('12', ['3', '13', '23']))

MC(2, 'n1', r'一個冰球在光滑的水平冰面上以 3.0 m s$^{-1}$ 向東滑行。一名球員用球棍向西推冰球一下，推完後冰球以 1.0 m s$^{-1}$ 向東滑行。不計摩擦力及空氣阻力。推完之後，冰球會',
   r'A puck slides east at 3.0 m s$^{-1}$ on smooth horizontal ice. A player pushes it westwards briefly with a stick, and afterwards the puck slides east at 1.0 m s$^{-1}$. Neglect friction and air resistance. After the push, the puck will',
   r'推完後冰球在水平方向不受力，合力為零，所以保持推完一刻的速度：1.0 m s$^{-1}$ 向東作勻速運動。A、B 誤以為之前受過向西的力，之後仍會繼續減速；D 誤以為會回復原來的速度。',
   r'After the push no horizontal force acts, so the net force is zero and the puck keeps its velocity at the end of the push: 1.0 m s$^{-1}$ east, uniformly. A and B wrongly think the earlier westward push keeps slowing it; D wrongly thinks it regains its original speed.',
   opts=(['繼續減速，最後停下', '減速至停下，然後向西移動', '以 1.0 m s$^{-1}$ 向東作勻速運動', '逐漸回復 3.0 m s$^{-1}$ 的速度'],
         ['keep slowing down and finally stop', 'slow down to rest and then move west', 'move east uniformly at 1.0 m s$^{-1}$', 'gradually regain its speed of 3.0 m s$^{-1}$']),
   answer='C', chk='以 1.0 m s$^{-1}$ 向東作勻速運動')

MC(3, 'n1', r'在太空站內（物體處於「失重」狀態），一名太空人要分辨兩個外表相同的密封盒子，哪一個的質量較大。以下哪一個方法可行？',
   r'In a space station (where objects are “weightless”), an astronaut wants to find out which of two identical-looking sealed boxes has the greater mass. Which of the following methods works?',
   r'失重時彈簧秤及天平都量不到重量（A、B 不可行），盒子也不會「感覺較重」（C）。但質量不變，慣性仍在：以相同的力推兩個盒子，較難加速（加速度較小）的質量較大。',
   r'When weightless, a spring balance and a beam balance cannot measure weight (A and B fail), and neither box “feels heavier” when held (C). But mass and inertia remain: push both boxes with the same force; the one that is harder to accelerate (smaller acceleration) has the greater mass.',
   opts=(['把兩個盒子分別掛在彈簧秤上，比較讀數', '把兩個盒子放在等臂天平的兩邊，看哪一邊下沉', '把兩個盒子分別拿在手上，比較哪一個較重', '以相同的力推兩個盒子，比較哪一個較難加速'],
         ['hang each box on a spring balance and compare the readings', 'put the boxes on the two pans of a beam balance and see which side goes down', 'hold each box in the hand and compare which feels heavier', 'push both boxes with the same force and compare which is harder to accelerate']),
   answer='D', chk='以相同的力推兩個盒子，比較哪一個較難加速')

MC(1, 'n1', r'以下哪一句是牛頓第一定律的正確敘述？', r'Which of the following is a correct statement of Newton’s first law?',
   r'牛頓第一定律：除非受到合力（淨外力）作用，物體會保持靜止或勻速直線運動。B 是常見誤解；C 只在有摩擦時才成立；D 是牛頓第三定律。',
   r'Newton’s first law: an object stays at rest or in uniform motion in a straight line unless acted on by a net (external) force. B is a common misconception; C is true only when there is friction; D is Newton’s third law.',
   opts=(['除非受到合力作用，物體會保持靜止或勻速直線運動。', '要使物體保持運動，必須不斷向它施力。', '所有運動中的物體最終都會停下。', '每一個作用力都有一個大小相等、方向相反的反作用力。'],
         ['An object stays at rest or moves with uniform velocity in a straight line unless acted on by a net force.', 'A force must act continuously on an object to keep it moving.', 'All moving objects eventually come to rest.', 'Every action has an equal and opposite reaction.']),
   answer='A', chk='除非受到合力作用，物體會保持靜止或勻速直線運動。')

MC(2, 'n1', r'一名乘客在平直路軌上的火車車廂內，看見從車頂用線掛着的小球保持豎直下垂，與車廂相對靜止。由此可知火車\\(1) 可能靜止。\\(2) 可能以恆定速度行駛。\\(3) 可能正在向前加速。',
   r'A passenger in a train on a straight level track sees a small ball hanging from the ceiling by a thread. The thread stays vertical and the ball is at rest relative to the carriage. The train\\(1) may be at rest.\\(2) may be moving at constant velocity.\\(3) may be accelerating forwards.',
   r'線豎直時，小球只受豎直的拉力及重量，水平合力為零，小球（及火車）的加速度為零，所以火車靜止或勻速行駛：(1)、(2) 正確。若火車向前加速，小球需要向前的水平合力，線會向後傾斜，故 (3) 錯。',
   r'With the thread vertical, the ball experiences only the vertical tension and its weight, so there is no horizontal net force and the ball (and the train) has zero acceleration: the train is at rest or moving uniformly, so (1) and (2) are correct. If the train accelerated forwards, the ball would need a forward net force and the thread would tilt backwards, so (3) is wrong.',
   s=stm('12', ['13', '23', '123']))

tq, dq = 0.050 / 0.025, 1.2
tAB = dq / tq
MC(1, 'n1', r'一架滑車在水平的氣墊導軌上滑行（摩擦力可忽略）。它經過光閘 A 時的速率為 0.50 m s$^{-1}$。光閘 B 在光閘 A 前方 1.2 m。滑車由 A 到達 B 需時多少？',
   r'A glider moves on a horizontal air track (friction negligible). Its speed is 0.50 m s$^{-1}$ when it passes light gate A. Light gate B is 1.2 m beyond gate A. How long does the glider take to travel from A to B?',
   r'摩擦力可忽略，合力為零，滑車以 0.50 m s$^{-1}$ 勻速運動：$t=\dfrac{1.2}{0.50}=2.4$ s。A 誤用 $1.2\times0.50$；B 誤以為 $t=\dfrac{0.50}{1.2}$；D 誤以為滑車由 A 開始減速至停下（以平均速率 0.25 m s$^{-1}$ 計算）。',
   r'Friction is negligible, so the net force is zero and the glider moves uniformly at 0.50 m s$^{-1}$: $t=\dfrac{1.2}{0.50}=2.4$ s. A wrongly uses $1.2\times0.50$; B uses $\dfrac{0.50}{1.2}$; D assumes the glider slows to rest (average speed 0.25 m s$^{-1}$).',
   opts=['0.60 s', sf(0.50 / 1.2, 2) + ' s', sf(1.2 / 0.50, 2) + ' s', sf(1.2 / 0.25, 2) + ' s'], answer='C', chk=sf(1.2 / 0.50, 2) + ' s')

MC(3, 'n1', r'一架小車上放着一個木塊，小車與木塊之間沒有摩擦力。小車以恆定速度在水平路面上行駛，然後撞到一道矮牆，立即停下。以下哪些陳述是正確的？\\(1) 小車停下後，木塊繼續以原來的速率向前滑行。\\(2) 小車停下後，水平方向沒有力作用於木塊。\\(3) 木塊會逐漸減速，因為它的慣性逐漸消耗掉。',
   r'A wooden block rests on a trolley with no friction between them. The trolley moves at constant velocity on a level road and then hits a low wall and stops immediately. Which of the following statements are correct?\\(1) After the trolley stops, the block continues to slide forward at its original speed.\\(2) After the trolley stops, no horizontal force acts on the block.\\(3) The block slows down gradually because its inertia is used up.',
   r'小車與木塊間沒有摩擦力，小車停下時水平方向沒有力作用於木塊（(2) 對），所以木塊保持原來的速度向前滑行（(1) 對）。(3) 錯：慣性不是會「消耗」的東西，只由質量決定。',
   r'There is no friction between the trolley and the block, so when the trolley stops no horizontal force acts on the block ((2) correct), and the block keeps sliding forward at its original velocity ((1) correct). (3) is wrong: inertia is not something that gets “used up”; it depends only on mass.',
   s=stm('12', ['2', '13', '123']))

# 以上 n1 MC 數目檢查在 _selfcheck

# ======================================================================
#  n3 — MC（25）
# ======================================================================
MC(1, 'n3', r'以下哪一項\textbf{不是}牛頓第三定律中一對作用力與反作用力的特性？', r'Which of the following is \textbf{NOT} a property of an action–reaction pair in Newton’s third law?',
   r'作用力與反作用力大小相等、方向相反、屬同一種力，但分別作用在兩個不同的物體上。所以「作用在同一物體上」不是它們的特性；作用在同一物體上而互相抵消的是平衡力。',
   r'Action and reaction are equal in magnitude, opposite in direction and of the same type, but they act on two different objects. So “acting on the same object” is not a property; forces that act on the same object and cancel are balanced forces.',
   opts=(['大小相等', '方向相反', '作用在同一物體上', '屬同一種類的力'], ['equal in magnitude', 'opposite in direction', 'acting on the same object', 'of the same type of force']),
   answer='C', chk='作用在同一物體上')

MC(1, 'n3', r'一袋米用彈簧秤掛着，保持靜止。根據牛頓第三定律，米袋的重量（地球對米袋的引力）的反作用力是',
   r'A bag of rice hangs at rest from a spring balance. According to Newton’s third law, the reaction to the weight of the bag (the Earth’s gravitational pull on the bag) is',
   r'重量是地球拉米袋的引力，它的反作用力是米袋拉地球的引力（向上，作用在地球上）。A 與重量作用在同一物體上，是平衡力；B、D 涉及其他物體之間的力。',
   r'The weight is the Earth’s gravitational pull on the bag; its reaction is the bag’s gravitational pull on the Earth (upwards, acting on the Earth). A acts on the same object as the weight, so it is a balancing force; B and D are forces between other objects.',
   opts=(['彈簧秤向上拉米袋的力', '米袋向下拉彈簧秤的力', '米袋向上拉地球的引力', '天花板向上拉彈簧秤的力'],
         ['the upward pull of the spring balance on the bag', 'the downward pull of the bag on the spring balance', 'the upward gravitational pull of the bag on the Earth', 'the upward pull of the ceiling on the spring balance']),
   answer='C', chk='米袋向上拉地球的引力')

MC(2, 'n3', r'一袋米用彈簧秤掛着，保持靜止。彈簧秤向上拉米袋的力的反作用力是',
   r'A bag of rice hangs at rest from a spring balance. The reaction to the upward pull of the spring balance on the bag is',
   r'彈簧秤拉米袋（作用在米袋上），反作用力是米袋拉彈簧秤（向下，作用在彈簧秤上）。A 雖然大小相等、方向相反，但與拉力作用在同一物體上，只是平衡力。',
   r'The spring balance pulls the bag (acting on the bag); the reaction is the bag pulling the spring balance (downwards, acting on the balance). A is equal and opposite but acts on the same object, so it is only a balancing force.',
   opts=(['米袋的重量', '米袋向下拉彈簧秤的力', '地球向下拉彈簧秤的引力', '米袋向上拉地球的引力'],
         ['the weight of the bag', 'the downward pull of the bag on the spring balance', 'the downward gravitational pull of the Earth on the spring balance', 'the upward gravitational pull of the bag on the Earth']),
   answer='B', chk='米袋向下拉彈簧秤的力')

MC(2, 'n3', r'一盞吊燈用電線掛在天花板上，保持靜止。關於吊燈的重量和電線對吊燈的拉力，以下哪些陳述是正確的？\\(1) 兩個力大小相等。\\(2) 兩個力是一對作用力與反作用力。\\(3) 兩個力作用在同一物體上。',
   r'A lamp hangs at rest from the ceiling by a cord. Which of the following statements about the weight of the lamp and the pull of the cord on the lamp are correct?\\(1) The two forces are equal in magnitude.\\(2) The two forces are an action–reaction pair.\\(3) The two forces act on the same object.',
   r'吊燈靜止，兩力平衡，大小相等，而且都作用在吊燈上：(1)、(3) 正確。(2) 錯：兩者作用在同一物體上，而且是不同種類的力（引力及拉力），所以不是第三定律的配對。',
   r'The lamp is at rest so the two forces balance: they are equal and both act on the lamp, so (1) and (3) are correct. (2) is wrong: they act on the same object and are different types of force (gravitational and tension), so they are not a third-law pair.',
   s=stm('13', ['1', '12', '123']))

MC(1, 'n3', r'木匠用鎚子把一口釘子打入木板。在撞擊期間，以下哪一項正確比較鎚子對釘子的力 $F_1$ 和釘子對鎚子的力 $F_2$？',
   r'A carpenter drives a nail into a plank with a hammer. Which of the following correctly compares the force $F_1$ of the hammer on the nail with the force $F_2$ of the nail on the hammer during the impact?',
   r'$F_1$ 與 $F_2$ 是一對作用力與反作用力，無論哪一方較重或較快，兩者都大小相等、方向相反。C 誤以為較重的物體施力較大；B 誤以為「主動」的一方施力較大。',
   r'$F_1$ and $F_2$ are an action–reaction pair; whichever is heavier or faster, they are equal in magnitude and opposite in direction. C wrongly assumes the heavier object exerts a larger force; B wrongly assumes the “active” object exerts a larger force.',
   opts=(['$F_1=F_2$，方向相反', '$F_1>F_2$，因為鎚子推動釘子', '$F_1<F_2$，因為釘子較輕', '$F_1=F_2$，方向相同'],
         ['$F_1=F_2$, in opposite directions', '$F_1>F_2$, because the hammer drives the nail', '$F_1<F_2$, because the nail is lighter', '$F_1=F_2$, in the same direction']),
   answer='A', chk='$F_1=F_2$，方向相反')

MC(2, 'n3', r'一隻蚊撞在一輛行駛中的巴士的擋風玻璃上。在撞擊期間，以下哪些陳述是正確的？\\(1) 巴士對蚊的力與蚊對巴士的力大小相等。\\(2) 蚊與巴士的加速度大小相等。\\(3) 蚊的加速度遠大於巴士的加速度。',
   r'A mosquito hits the windscreen of a moving bus. During the impact, which of the following statements are correct?\\(1) The force of the bus on the mosquito is equal in magnitude to the force of the mosquito on the bus.\\(2) The mosquito and the bus have accelerations of equal magnitude.\\(3) The acceleration of the mosquito is much greater than that of the bus.',
   r'(1) 對：兩力是一對作用力與反作用力。由 $a=\dfrac{F}{m}$，力相同時質量小的蚊加速度遠大於巴士，所以 (3) 對、(2) 錯。',
   r'(1) is correct: the two forces are an action–reaction pair. By $a=\dfrac{F}{m}$, with equal forces the tiny mosquito has a much greater acceleration than the bus, so (3) is correct and (2) is wrong.',
   s=stm('13', ['1', '12', '23']))

MC(2, 'n3', r'消防員用喉管射水救火時，必須緊握喉管。這是因為',
   r'When firefighters spray water from a hose, they must hold the hose firmly. This is because',
   r'喉管把水向前推出，根據牛頓第三定律，水對喉管施加一個向後的反作用力，所以喉管會向後衝，消防員要緊握。A 方向錯；C、D 與第三定律無關。',
   r'The hose pushes the water forwards; by Newton’s third law the water pushes the hose backwards, so the hose tends to recoil and the firefighters must hold it firmly. A has the wrong direction; C and D are unrelated to the third law.',
   opts=(['水對喉管施加一個向前的力', '水對喉管施加一個向後的反作用力', '喉管內的水令喉管的慣性減小', '空氣阻力把噴出的水推回喉管'],
         ['the water exerts a forward force on the hose', 'the water exerts a backward reaction force on the hose', 'the water in the hose reduces the inertia of the hose', 'air resistance pushes the water back into the hose']),
   answer='B', chk='水對喉管施加一個向後的反作用力')

MC(2, 'n3', r'短跑運動員起跑時用腳向後蹬起跑器。使運動員向前加速的力是',
   r'At the start of a sprint, a runner pushes backwards on the starting blocks with her feet. The force that makes the runner accelerate forwards is',
   r'運動員向後推起跑器，起跑器對運動員施加向前的反作用力，這個力作用在運動員身上，令她向前加速。B 作用在起跑器上，不能令運動員加速；C、D 不是作用在運動員身上的向前外力。',
   r'The runner pushes backwards on the blocks and the blocks exert a forward reaction force on the runner; this force acts on her and makes her accelerate. B acts on the blocks and cannot accelerate the runner; C and D are not forward external forces on the runner.',
   opts=(['腳對起跑器向後的推力', '起跑器對腳向前的推力', '運動員肌肉產生的力', '運動員的慣性'],
         ['the backward push of the feet on the blocks', 'the forward push of the blocks on the feet', 'the force produced by the runner’s muscles', 'the inertia of the runner']),
   answer='B', chk='起跑器對腳向前的推力')
Q[-1]['opts_zh'] = ['運動員肌肉產生的力', '起跑器對腳向前的推力', '腳對起跑器向後的推力', '運動員的慣性']
Q[-1]['opts_en'] = ['the force produced by the runner’s muscles', 'the forward push of the blocks on the feet', 'the backward push of the feet on the blocks', 'the inertia of the runner']
Q[-1]['why_zh'] = r'運動員向後推起跑器，起跑器對運動員施加向前的反作用力，這個力作用在運動員身上，令她向前加速。C 作用在起跑器上，不能令運動員加速；A 是內力，D 不是力。'
Q[-1]['why_en'] = r'The runner pushes backwards on the blocks and the blocks exert a forward reaction force on the runner; this force acts on her and makes her accelerate. C acts on the blocks and cannot accelerate the runner; A is an internal force and D is not a force.'

MC(1, 'n3', r'一塊磁鐵以 0.30 N 的力吸引一口鐵釘。鐵釘對磁鐵的力是', r'A magnet attracts an iron nail with a force of 0.30 N. The force of the nail on the magnet is',
   r'兩力是一對作用力與反作用力：鐵釘以 0.30 N 吸引磁鐵，方向指向鐵釘。A 誤以為鐵釘不是磁鐵，所以不施力；B 方向錯；D 誤以為較小的物體施力較小。',
   r'The two forces are an action–reaction pair: the nail attracts the magnet with 0.30 N towards the nail. A wrongly assumes the nail exerts no force because it is not a magnet; B has the wrong direction; D wrongly assumes the smaller object exerts a smaller force.',
   opts=(['零，因為鐵釘不是磁鐵', '0.30 N，方向離開鐵釘', '0.30 N，方向指向鐵釘', '小於 0.30 N，因為鐵釘較小'],
         ['zero, as the nail is not a magnet', '0.30 N, directed away from the nail', '0.30 N, directed towards the nail', 'less than 0.30 N, as the nail is smaller']),
   answer='C', chk='0.30 N，方向指向鐵釘')
Q[-1]['opts_zh'] = ['0.30 N，方向指向鐵釘', '零，因為鐵釘不是磁鐵', '0.30 N，方向離開鐵釘', '小於 0.30 N，因為鐵釘較小']
Q[-1]['opts_en'] = ['0.30 N, directed towards the nail', 'zero, as the nail is not a magnet', '0.30 N, directed away from the nail', 'less than 0.30 N, as the nail is smaller']
Q[-1]['answer'] = 'A'
Q[-1]['why_zh'] = r'兩力是一對作用力與反作用力：鐵釘以 0.30 N 吸引磁鐵，方向指向鐵釘。B 誤以為鐵釘不是磁鐵，所以不施力；C 方向錯；D 誤以為較小的物體施力較小。'
Q[-1]['why_en'] = r'The two forces are an action–reaction pair: the nail attracts the magnet with 0.30 N towards the nail. B wrongly assumes the nail exerts no force because it is not a magnet; C has the wrong direction; D wrongly assumes the smaller object exerts a smaller force.'

MC(1, 'n3', r'一隻雀鳥拍動翅膀向上飛。使雀鳥向上的力來自', r'A bird flaps its wings and flies upwards. The upward force on the bird comes from',
   r'翅膀把空氣向下推，根據牛頓第三定律，空氣把翅膀向上推。A、B 作用在空氣上而不是雀鳥上；D 的重量向下。',
   r'The wings push the air downwards; by Newton’s third law the air pushes the wings upwards. A and B act on the air, not on the bird; D, the weight, acts downwards.',
   opts=(['翅膀對空氣向下的推力', '翅膀對空氣向上的推力', '空氣對翅膀向上的推力', '雀鳥的重量'],
         ['the downward push of the wings on the air', 'the upward push of the wings on the air', 'the upward push of the air on the wings', 'the weight of the bird']),
   answer='C', chk='空氣對翅膀向上的推力')
Q[-1]['opts_zh'] = ['翅膀對空氣向下的推力', '空氣對翅膀向上的推力', '翅膀對空氣向上的推力', '雀鳥的重量']
Q[-1]['opts_en'] = ['the downward push of the wings on the air', 'the upward push of the air on the wings', 'the upward push of the wings on the air', 'the weight of the bird']
Q[-1]['answer'] = 'B'
Q[-1]['_chk'] = '空氣對翅膀向上的推力'
Q[-1]['why_zh'] = r'翅膀把空氣向下推，根據牛頓第三定律，空氣把翅膀向上推。A、C 作用在空氣上而不是雀鳥上；D 的重量向下。'
Q[-1]['why_en'] = r'The wings push the air downwards; by Newton’s third law the air pushes the wings upwards. A and C act on the air, not on the bird; D, the weight, acts downwards.'

MC(3, 'n3', r'一匹馬拉着一架木頭車在水平路上由靜止開始向前加速。以下哪些陳述是正確的？\\(1) 木頭車拉馬的力與馬拉木頭車的力大小相等。\\(2) 雖然上述兩個力大小相等，馬和車仍可加速，因為兩力作用在不同物體上。\\(3) 馬能向前加速，是因為地面對馬向前的摩擦力大於木頭車拉馬向後的力。',
   r'A horse pulls a cart from rest along a level road and they accelerate forwards. Which of the following statements are correct?\\(1) The pull of the cart on the horse is equal in magnitude to the pull of the horse on the cart.\\(2) Although these two forces are equal, the horse and cart can still accelerate because the forces act on different objects.\\(3) The horse accelerates forwards because the forward friction of the ground on the horse is greater than the backward pull of the cart on the horse.',
   r'(1) 對：馬拉車、車拉馬是第三定律配對。(2) 對：兩力作用在不同物體上，不會互相抵消。(3) 對：考慮作用在馬上的力，地面向前的摩擦力大於車向後的拉力，所以馬的合力向前。',
   r'(1) is correct: horse-on-cart and cart-on-horse is a third-law pair. (2) is correct: they act on different objects and do not cancel. (3) is correct: considering the forces on the horse, the forward friction from the ground exceeds the backward pull of the cart, so the net force on the horse is forwards.',
   s=stm('123', ['1', '12', '23']))

MC(2, 'n3', r'一盆植物放在一張放於地面的凳上，保持靜止。下列哪一對力是一對作用力與反作用力？',
   r'A potted plant rests on a stool, which stands on the floor. Which of the following is an action–reaction pair?',
   r'第三定律配對要涉及同樣的兩個物體、互換位置：「植物推凳」與「凳推植物」。A 兩力都作用在植物上，是平衡力；C 兩力都作用在凳上；D 是不同種類的力（引力及接觸力），而且作用在不同物體上但涉及三個物體。',
   r'A third-law pair involves the same two objects with their roles swapped: “plant pushes stool” and “stool pushes plant”. In A both forces act on the plant (balanced forces); in C both act on the stool; D involves different types of force (gravitational and contact) and three objects.',
   opts=(['植物的重量和凳對植物的正向反作用力', '植物向下壓凳的力和凳對植物的正向反作用力', '凳的重量和地面對凳的正向反作用力', '植物的重量和植物向下壓凳的力'],
         ['the weight of the plant and the normal force of the stool on the plant', 'the downward push of the plant on the stool and the normal force of the stool on the plant', 'the weight of the stool and the normal force of the floor on the stool', 'the weight of the plant and the downward push of the plant on the stool']),
   answer='B', chk='植物向下壓凳的力和凳對植物的正向反作用力')

MC(1, 'n3', r'地球的質量約為月球的 81 倍。地球對月球的引力 $F_1$ 和月球對地球的引力 $F_2$ 的關係是',
   r'The mass of the Earth is about 81 times that of the Moon. The gravitational force $F_1$ of the Earth on the Moon and the gravitational force $F_2$ of the Moon on the Earth are related by',
   r'$F_1$ 和 $F_2$ 是一對作用力與反作用力，大小必定相等，與兩者的質量無關。A、C 誤以為質量較大的物體施力較大（或較小）。',
   r'$F_1$ and $F_2$ are an action–reaction pair, so they are always equal in magnitude whatever the masses. A and C wrongly assume the more massive body exerts a larger (or smaller) force.',
   opts=['$F_1=81F_2$', '$F_1=9F_2$', '$F_1=\\dfrac{F_2}{81}$', '$F_1=F_2$'], answer='D', chk='$F_1=F_2$')

MC(3, 'n3', r'兩名學生各自握着一個彈簧秤的一端，向相反方向拉。兩人各用 50 N 的力，彈簧秤保持靜止。彈簧秤的讀數是多少？',
   r'Two students each hold one end of a spring balance and pull in opposite directions, each with a force of 50 N. The spring balance stays at rest. What is the reading of the spring balance?',
   r'彈簧秤的讀數是彈簧的張力，即其中一端所受的拉力 50 N。情況與把一端鈎在牆上、另一端用 50 N 拉一樣（牆亦施 50 N）。B 誤把兩力相加；A 誤以為兩力抵消後讀數為零。',
   r'The reading is the tension in the spring, i.e. the pull at one end, 50 N. It is the same as hooking one end to a wall and pulling the other end with 50 N (the wall also pulls with 50 N). B adds the two forces; A thinks the forces cancel to give zero.',
   opts=['0 N', '100 N', '25 N', '50 N'], answer='D', chk='50 N')

MC(2, 'n3', r'一條魚擺動尾部向前游。以下哪些陳述是正確的？\\(1) 魚的尾部把水向後推。\\(2) 水把魚向前推。\\(3) 魚推水的力大於水推魚的力，所以魚向前移動。',
   r'A fish swims forwards by moving its tail. Which of the following statements are correct?\\(1) The tail of the fish pushes the water backwards.\\(2) The water pushes the fish forwards.\\(3) The push of the fish on the water is greater than the push of the water on the fish, so the fish moves forwards.',
   r'(1)、(2) 對：尾部向後推水，水向前推魚。(3) 錯：兩力是作用力與反作用力，大小必定相等；魚能前進是因為作用在魚上的向前推力大於水的阻力。',
   r'(1) and (2) are correct: the tail pushes water backwards and the water pushes the fish forwards. (3) is wrong: the two forces are an action–reaction pair and are always equal; the fish moves forward because the forward push on it exceeds the water resistance on it.',
   s=stm('12', ['13', '23', '123']))

m17a, m17b = 55, 75
F17 = m17a * 0.60
a17b = F17 / m17b
MC(2, 'n3', r'兩名學生分別坐在有輪的椅上，椅放在光滑的水平地面上。學生 X 連椅的總質量為 55 kg，學生 Y 連椅的總質量為 75 kg。X 推 Y 一下，在推的期間 X 的加速度為 0.60 m s$^{-2}$。在推的期間，Y 的加速度是多少？',
   r'Two students sit on wheeled chairs on a smooth horizontal floor. The total mass of student X with his chair is 55 kg, and that of student Y with her chair is 75 kg. X pushes Y briefly, and during the push X’s acceleration is 0.60 m s$^{-2}$. What is Y’s acceleration during the push?',
   r'X 對 Y 的力與 Y 對 X 的力大小相等：$F=55\times0.60=%s$ N。$a_Y=\dfrac{%s}{75}=%s$ m s$^{-2}$。B 誤以為兩人加速度相等；C 把質量比倒轉；D 誤用總質量 130 kg。' % (sf(F17, 2), sf(F17, 2), sf(a17b)),
   r'The forces of X on Y and of Y on X are equal: $F=55\times0.60=%s$ N. $a_Y=\dfrac{%s}{75}=%s$ m s$^{-2}$. B assumes equal accelerations; C inverts the mass ratio; D wrongly uses the total mass 130 kg.' % (sf(F17, 2), sf(F17, 2), sf(a17b)),
   opts=[sf(a17b) + ' m s$^{-2}$', '0.60 m s$^{-2}$', sf(0.60 * 75 / 55) + ' m s$^{-2}$', sf(F17 / 130) + ' m s$^{-2}$'], answer='A', chk=sf(a17b) + ' m s$^{-2}$')

MC(1, 'n3', r'一個杯靜止於水平桌面上。以下哪一對力\textbf{不是}一對作用力與反作用力？', r'A cup rests on a horizontal table. Which of the following pairs of forces is \textbf{NOT} an action–reaction pair?',
   r'「地球拉杯」與「桌面推杯」都作用在杯上，而且種類不同，它們是一對平衡力，不是第三定律配對。其餘三對都涉及兩個物體互相施力。',
   r'“The Earth pulls the cup” and “the table pushes the cup” both act on the cup and are different types of force; they are balanced forces, not a third-law pair. The other three pairs each involve two objects acting on each other.',
   opts=(['杯向下壓桌面的力和桌面向上推杯的力', '地球向下拉杯的力和杯向上拉地球的力', '手向左推杯的力和杯向右推手的力', '地球向下拉杯的力和桌面向上推杯的力'],
         ['the downward push of the cup on the table and the upward push of the table on the cup', 'the downward pull of the Earth on the cup and the upward pull of the cup on the Earth', 'the push of a hand on the cup to the left and the push of the cup on the hand to the right', 'the downward pull of the Earth on the cup and the upward push of the table on the cup']),
   answer='D', chk='地球向下拉杯的力和桌面向上推杯的力')

MC(2, 'n3', r'一名學生站在一艘靜止於平靜水面的小艇上，然後向前跳上碼頭。他起跳時，小艇向後移動。以下哪一項是最佳的解釋？',
   r'A student stands on a small boat at rest on calm water and then jumps forward onto a pier. As he jumps, the boat moves backwards. Which of the following is the best explanation?',
   r'學生起跳時用腳向後推小艇，根據牛頓第三定律，小艇向前推學生（令他前進），而學生對小艇的向後推力令小艇向後移動。A 錯在慣性不是力；C 沒有說明力的來源；D 的方向錯。',
   r'When jumping, the student pushes the boat backwards with his feet. By Newton’s third law the boat pushes him forwards (so he moves forward), while his backward push on the boat makes the boat move backwards. A is wrong as inertia is not a force; C does not identify the force; D has the wrong direction.',
   opts=(['小艇的慣性把它向後推', '學生的腳向後推小艇，小艇同時向前推學生', '水流把小艇沖向後', '小艇向後推學生，學生向前推小艇'],
         ['the inertia of the boat pushes it backwards', 'the student’s feet push the boat backwards while the boat pushes the student forwards', 'the water current carries the boat backwards', 'the boat pushes the student backwards and the student pushes the boat forwards']),
   answer='B', chk='學生的腳向後推小艇，小艇同時向前推學生')

m21, R21 = 0.20, 35
a21 = (R21 - m21 * g) / m21
MC(3, 'n3', r'一個 0.20 kg 的皮球落到地上反彈。在某一刻，地面向上推皮球的力為 35 N。在這一刻，皮球向下壓地面的力和皮球的加速度分別是多少？',
   r'A 0.20 kg ball lands on the ground and bounces. At a certain instant, the ground pushes the ball upwards with a force of 35 N. At this instant, what are the downward push of the ball on the ground and the acceleration of the ball?',
   r'皮球壓地面的力是地面推皮球的反作用力，所以是 35 N。皮球的合力 $=35-0.20\times9.81=%s$ N（向上），$a=\dfrac{%s}{0.20}=%s$ m s$^{-2}$（向上）。B 漏了重量；C 把重量加上去；D 誤以為壓地面的力只等於皮球的重量。' % (sf(R21 - m21 * g), sf(R21 - m21 * g), sf(a21)),
   r'The ball’s push on the ground is the reaction to the ground’s push on the ball, so it is 35 N. Net force on the ball $=35-0.20\times9.81=%s$ N (upwards), $a=\dfrac{%s}{0.20}=%s$ m s$^{-2}$ (upwards). B omits the weight; C adds the weight; D thinks the push on the ground equals only the ball’s weight.' % (sf(R21 - m21 * g), sf(R21 - m21 * g), sf(a21)),
   opts=(['35 N；%s m s$^{-2}$ 向上' % sf(a21), '35 N；%s m s$^{-2}$ 向上' % sf(R21 / m21), '35 N；%s m s$^{-2}$ 向上' % sf((R21 + m21 * g) / m21), '%s N；%s m s$^{-2}$ 向上' % (sf(m21 * g), sf(a21))],
         ['35 N; %s m s$^{-2}$ upwards' % sf(a21), '35 N; %s m s$^{-2}$ upwards' % sf(R21 / m21), '35 N; %s m s$^{-2}$ upwards' % sf((R21 + m21 * g) / m21), '%s N; %s m s$^{-2}$ upwards' % (sf(m21 * g), sf(a21))]),
   answer='A', chk='35 N；%s m s$^{-2}$ 向上' % sf(a21))

MC(2, 'n3', r'一個皮球從高處落下。以下哪些陳述是正確的？\\(1) 皮球以等於其重量的力向上吸引地球。\\(2) 地球的加速度微不足道，因為地球的質量極大。\\(3) 地球對皮球的引力較大，因為地球較大。',
   r'A ball falls from a height. Which of the following statements are correct?\\(1) The ball attracts the Earth upwards with a force equal to the ball’s weight.\\(2) The acceleration of the Earth is negligible because the Earth’s mass is enormous.\\(3) The gravitational force of the Earth on the ball is larger because the Earth is larger.',
   r'(1) 對：皮球拉地球的力是重量的反作用力，大小相等。(2) 對：$a=\dfrac{F}{m}$，地球質量極大，加速度極小。(3) 錯：兩個引力是第三定律配對，大小相等。',
   r'(1) is correct: the ball’s pull on the Earth is the reaction to its weight and has the same magnitude. (2) is correct: $a=\dfrac{F}{m}$ and the Earth’s mass is enormous, so its acceleration is tiny. (3) is wrong: the two gravitational forces are a third-law pair and are equal.',
   s=stm('12', ['2', '13', '23']))

MC(3, 'n3', r'一輛貨車在水平路上推着一輛壞了的私家車向前加速。以下哪些陳述是正確的？\\(1) 貨車對私家車的力等於私家車對貨車的力。\\(2) 作用於私家車的合力向前。\\(3) 貨車對私家車的推力大於私家車所受的阻力。',
   r'A lorry pushes a broken-down car forwards along a level road, and both accelerate. Which of the following statements are correct?\\(1) The force of the lorry on the car equals the force of the car on the lorry.\\(2) The net force on the car is forwards.\\(3) The push of the lorry on the car is greater than the resistive force on the car.',
   r'(1) 對：第三定律配對大小相等。(2) 對：私家車向前加速，合力向前。(3) 對：私家車水平方向只受貨車的推力及阻力，合力向前，所以推力大於阻力。常見錯誤是以為 (1) 中貨車在加速，所以貨車的力較大。',
   r'(1) is correct: a third-law pair has equal magnitudes. (2) is correct: the car accelerates forwards, so the net force is forwards. (3) is correct: horizontally the car has only the push of the lorry and the resistance, and the net force is forwards, so the push exceeds the resistance. A common error is to think the lorry exerts the larger force in (1) because it is accelerating.',
   s=stm('123', ['2', '12', '23']))

MC(1, 'n3', r'一名泳手在泳池的池邊轉身，用腳向後蹬池壁。使泳手向前移動的力是', r'A swimmer turns at the end of a pool and pushes backwards on the pool wall with her feet. The force that makes the swimmer move forwards is',
   r'泳手推池壁（向後，作用在池壁上），池壁同時推泳手（向前，作用在泳手上），這個力令泳手向前加速。A 作用在池壁上；C 方向向後；D 不是力。',
   r'The swimmer pushes the wall (backwards, on the wall); the wall pushes the swimmer (forwards, on the swimmer), and this force accelerates her. A acts on the wall; C acts backwards; D is not a force.',
   opts=(['泳手的腳對池壁的推力', '池壁對泳手的推力', '水對泳手的阻力', '泳手的慣性'],
         ['the push of the swimmer’s feet on the wall', 'the push of the wall on the swimmer', 'the resistance of the water on the swimmer', 'the inertia of the swimmer']),
   answer='B', chk='池壁對泳手的推力')
Q[-1]['opts_zh'] = ['泳手的腳對池壁的推力', '水對泳手的阻力', '泳手的慣性', '池壁對泳手的推力']
Q[-1]['opts_en'] = ['the push of the swimmer’s feet on the wall', 'the resistance of the water on the swimmer', 'the inertia of the swimmer', 'the push of the wall on the swimmer']
Q[-1]['answer'] = 'D'
Q[-1]['_chk'] = '池壁對泳手的推力'
Q[-1]['why_zh'] = r'泳手推池壁（向後，作用在池壁上），池壁同時推泳手（向前，作用在泳手上），這個力令泳手向前加速。A 作用在池壁上；B 方向向後；C 不是力。'
Q[-1]['why_en'] = r'The swimmer pushes the wall (backwards, on the wall); the wall pushes the swimmer (forwards, on the swimmer), and this force accelerates her. A acts on the wall; B acts backwards; C is not a force.'

MC(3, 'n3', r'一名顧客在超級市場推着一架手推車向前加速。以下哪些陳述是正確的？\\(1) 即使手推車在加速，手推車推手的力仍等於手推手推車的力。\\(2) 手推車能加速，是因為手推手推車的力大於手推車推手的力。\\(3) 手推手推車的力與手推車推手的力作用在不同物體上。',
   r'A shopper pushes a trolley in a supermarket so that it accelerates forwards. Which of the following statements are correct?\\(1) Even though the trolley is accelerating, the push of the trolley on the hands equals the push of the hands on the trolley.\\(2) The trolley accelerates because the push of the hands on the trolley is greater than the push of the trolley on the hands.\\(3) The push of the hands on the trolley and the push of the trolley on the hands act on different objects.',
   r'(1)、(3) 對：兩力是第三定律配對，無論物體是否加速都大小相等，並作用在不同物體上。(2) 錯：手推車加速是因為作用在手推車上的推力大於手推車所受的摩擦力，而不是比較作用在不同物體上的兩個力。',
   r'(1) and (3) are correct: the two forces are a third-law pair, equal whether or not anything accelerates, and act on different objects. (2) is wrong: the trolley accelerates because the push on the trolley exceeds the friction on the trolley, not by comparing two forces acting on different objects.',
   s=stm('13', ['1', '12', '23']))

MC(2, 'n3', r'一名學生由靜止站立向上跳起。在雙腳仍接觸地面、身體向上加速的期間，以下哪些陳述是正確的？\\(1) 學生用腳向下推地面。\\(2) 地面向上推學生的力等於學生向下推地面的力。\\(3) 地面向上推學生的力等於學生的重量。',
   r'A student standing at rest jumps upwards. While his feet are still in contact with the ground and his body is accelerating upwards, which of the following statements are correct?\\(1) The student pushes down on the ground with his feet.\\(2) The upward push of the ground on the student equals the downward push of the student on the ground.\\(3) The upward push of the ground on the student equals the weight of the student.',
   r'(1) 對。(2) 對：這是一對作用力與反作用力。(3) 錯：學生向上加速，合力向上，所以地面的推力大於他的重量。',
   r'(1) is correct. (2) is correct: they are an action–reaction pair. (3) is wrong: the student accelerates upwards, so the net force is upwards and the push of the ground exceeds his weight.',
   s=stm('12', ['1', '13', '123']))

MC(2, 'n3', r'一架航拍機在空中懸停（保持靜止），質量為 1.8 kg。航拍機的旋翼對空氣施加的力是多少？',
   r'A drone of mass 1.8 kg hovers (stays at rest) in the air. What force do the rotors of the drone exert on the air?',
   r'懸停時合力為零，空氣向上推航拍機的力等於重量 $1.8\times9.81=%s$ N。旋翼推空氣的力是其反作用力：%s N，向下。A 方向錯；C 誤用質量當作力；D 誤以為不需要推空氣。' % (sf(1.8 * g), sf(1.8 * g)),
   r'When hovering the net force is zero, so the upward push of the air on the drone equals its weight $1.8\times9.81=%s$ N. The push of the rotors on the air is the reaction: %s N downwards. A has the wrong direction; C uses the mass as a force; D thinks no push on the air is needed.' % (sf(1.8 * g), sf(1.8 * g)),
   opts=(['%s N，向上' % sf(1.8 * g), '%s N，向下' % sf(1.8 * g), '1.8 N，向下', '0 N，因為航拍機靜止'],
         ['%s N, upwards' % sf(1.8 * g), '%s N, downwards' % sf(1.8 * g), '1.8 N, downwards', '0 N, since the drone is at rest']),
   answer='B', chk='%s N，向下' % sf(1.8 * g))

# ======================================================================
#  n1 — S（10）
# ======================================================================
S(1, 'n1', 2, 3, r'一架私家車在平直的路上以恆定速度行駛。引擎提供 1500 N 的向前驅動力，而空氣阻力為 620 N。除空氣阻力外，汽車只受路面向後的摩擦力。求這摩擦力。',
  r'A car travels at constant velocity along a straight level road. The engine provides a forward driving force of 1500 N and the air resistance is 620 N. Apart from air resistance, the only other resistive force is the backward friction from the road. Find this friction.',
  r'速度恆定 ⇒ 合力為零 \quad 1M\\ 摩擦力 $=1500-620=%d$ N（向後） \quad 1A' % (1500 - 620),
  r'Constant velocity ⇒ net force is zero \quad 1M\\ friction $=1500-620=%d$ N (backwards) \quad 1A' % (1500 - 620))

S(1, 'n1', 2, 3, r'一個冰球在光滑的水平冰面上以 3.6 m s$^{-1}$ 滑行。不計摩擦力及空氣阻力，求冰球在 4.5 s 內滑行的距離。',
  r'A puck slides at 3.6 m s$^{-1}$ on smooth horizontal ice. Neglecting friction and air resistance, find the distance the puck slides in 4.5 s.',
  r'合力為零，冰球以恆定速度滑行 \quad 1M\\ $s=vt=3.6\times4.5=%s$ m \quad 1A' % sf(3.6 * 4.5),
  r'Net force is zero, so the puck moves at constant velocity \quad 1M\\ $s=vt=3.6\times4.5=%s$ m \quad 1A' % sf(3.6 * 4.5))

S(2, 'n1', 2, 3, r'一個木塊在光滑的水平面上以 2.0 m s$^{-1}$ 向西移動。在某一刻起，兩個力同時作用於木塊：12 N 向東及 12 N 向西。求木塊在之後 5.0 s 內的位移。',
  r'A block moves west at 2.0 m s$^{-1}$ on a smooth horizontal surface. From a certain instant, two forces act on it at the same time: 12 N east and 12 N west. Find the displacement of the block in the next 5.0 s.',
  r'兩力抵消，合力為零，木塊保持 2.0 m s$^{-1}$ 向西 \quad 1M\\ 位移 $=2.0\times5.0=10$ m，向西 \quad 1A',
  r'The two forces cancel, net force is zero, so the block keeps 2.0 m s$^{-1}$ west \quad 1M\\ displacement $=2.0\times5.0=10$ m, west \quad 1A')

S(2, 'n1', 2, 3, r'學生甲用 70 N 的水平力向東拉一個木箱，同時學生乙在另一邊用 20 N 的水平力向西拉住木箱。木箱在粗糙的水平地面上以恆定速度向東移動。求地面對木箱的摩擦力（大小及方向）。',
  r'Student A pulls a crate east with a horizontal force of 70 N, while student B pulls it west with a horizontal force of 20 N. The crate moves east at constant velocity on a rough horizontal floor. Find the friction of the floor on the crate (magnitude and direction).',
  r'速度恆定 ⇒ 合力為零：$70=20+f$ \quad 1M\\ $f=50$ N，向西 \quad 1A',
  r'Constant velocity ⇒ net force is zero: $70=20+f$ \quad 1M\\ $f=50$ N, west \quad 1A')

S(1, 'n1', 2, 3, r'一部吊機以恆定速度把一件 450 kg 的貨物豎直吊起。求鋼纜對貨物的拉力。（$g=9.81$ m s$^{-2}$）',
  r'A crane lifts a 450 kg load vertically at constant velocity. Find the tension in the cable acting on the load. ($g=9.81$ m s$^{-2}$)',
  r'速度恆定，拉力 = 重量 \quad 1M\\ $T=450\times9.81=%s$ N \quad 1A' % sci(450 * g),
  r'Constant velocity, tension = weight \quad 1M\\ $T=450\times9.81=%s$ N \quad 1A' % sci(450 * g))
S(2, 'n1', 2, 3, r'一架玩具車拖着一條紙帶在地上直線行駛，打點計時器每 0.02 s 在紙帶上打一點。紙帶上相鄰兩點的距離都是 2.4 cm。求玩具車的速率，並寫出作用於玩具車的合力。',
  r'A toy car moves in a straight line on the floor, pulling a tape through a ticker-tape timer that makes a dot every 0.02 s. The distance between adjacent dots is always 2.4 cm. Find the speed of the toy car and state the net force acting on it.',
  r'$v=\dfrac{0.024}{0.02}=%s$ m s$^{-1}$ \quad 1A\\ 點距相等，速度恆定，合力為零 \quad 1' % sf(0.024 / 0.02, 2),
  r'$v=\dfrac{0.024}{0.02}=%s$ m s$^{-1}$ \quad 1A\\ Equal spacing, constant velocity, so the net force is zero \quad 1' % sf(0.024 / 0.02, 2))

Fd7, f7, m7 = 120, 45, 30
F7c = Fd7 - f7
a7 = (Fd7 - f7) / m7
S(3, 'n1', 3, 4, r'一隻狗用 120 N 的水平力向前拉一架雪橇，雪地對雪橇的摩擦力為 45 N。一名小童在雪橇後面用水平力 $F$ 向後拉住雪橇，雪橇以恆定速度向前移動。(i) 求 $F$。(ii) 小童突然放手，雪橇（質量 30 kg）的加速度是多少？（假設其他力不變）',
  r'A dog pulls a sledge forwards with a horizontal force of 120 N. The friction of the snow on the sledge is 45 N. A child behind the sledge holds it back with a horizontal backward force $F$, and the sledge moves forwards at constant velocity. (i) Find $F$. (ii) The child suddenly lets go. What is the acceleration of the sledge (mass 30 kg)? (Assume the other forces are unchanged.)',
  r'(i) 合力為零：$120=45+F$，$F=%d$ N \quad 1A\\ (ii) 合力 $=120-45=%d$ N（向前） \quad 1M\\ $a=\dfrac{%d}{30}=%s$ m s$^{-2}$（向前） \quad 1A' % (F7c, F7c, F7c, sf(a7)),
  r'(i) Net force zero: $120=45+F$, $F=%d$ N \quad 1A\\ (ii) Net force $=120-45=%d$ N (forwards) \quad 1M\\ $a=\dfrac{%d}{30}=%s$ m s$^{-2}$ (forwards) \quad 1A' % (F7c, F7c, F7c, sf(a7)))

v9, h9 = 3.0, 20.0
t9 = (v9 + math.sqrt(v9 ** 2 + 2 * g * h9)) / g
S(3, 'n1', 3, 4, r'一個熱氣球以恆定速度 3.0 m s$^{-1}$ 豎直上升。當它離地 20.0 m 時，一個沙包從熱氣球上鬆脫。不計空氣阻力。(i) 沙包鬆脫一刻的速度是多少？說明原因。(ii) 求沙包由鬆脫至落地所需的時間。（$g=9.81$ m s$^{-2}$）',
  r'A hot-air balloon rises vertically at a constant velocity of 3.0 m s$^{-1}$. When it is 20.0 m above the ground, a sandbag comes loose from the balloon. Neglect air resistance. (i) What is the velocity of the sandbag at the instant it comes loose? Give a reason. (ii) Find the time taken for the sandbag to reach the ground. ($g=9.81$ m s$^{-2}$)',
  r'(i) 3.0 m s$^{-1}$ 向上，因為沙包由於慣性保持鬆脫前的速度 \quad 1\\ (ii) 取向上為正：$-20.0=3.0t-\dfrac{1}{2}(9.81)t^{2}$ \quad 1M\\ $t=%s$ s \quad 1A' % sf(t9),
  r'(i) 3.0 m s$^{-1}$ upwards, because by inertia the sandbag keeps the velocity it had before coming loose \quad 1\\ (ii) Taking upwards as positive: $-20.0=3.0t-\dfrac{1}{2}(9.81)t^{2}$ \quad 1M\\ $t=%s$ s \quad 1A' % sf(t9))

m10, T10 = 7.0e4, 1.8e5
S(2, 'n1', 2, 3, r'一架質量 $7.0\times10^{4}$ kg 的客機在空中以恆定速度水平飛行，引擎的總推力為 $1.8\times10^{5}$ N。求 (i) 空氣阻力，(ii) 機翼所受的升力。（$g=9.81$ m s$^{-2}$）',
  r'An airliner of mass $7.0\times10^{4}$ kg flies horizontally at constant velocity. The total thrust of the engines is $1.8\times10^{5}$ N. Find (i) the air resistance and (ii) the lift on the wings. ($g=9.81$ m s$^{-2}$)',
  r'(i) 合力為零，空氣阻力 = 推力 $=1.8\times10^{5}$ N \quad 1A\\ (ii) 升力 = 重量 $=7.0\times10^{4}\times9.81=%s$ N \quad 1A' % sci(m10 * g),
  r'(i) Net force zero, air resistance = thrust $=1.8\times10^{5}$ N \quad 1A\\ (ii) lift = weight $=7.0\times10^{4}\times9.81=%s$ N \quad 1A' % sci(m10 * g))

vp, tp = 1.7e4, 365 * 24 * 3600
S(2, 'n1', 2, 3, r'一個太空探測器在遠離所有星體的太空中飛行，引擎已關掉，速率為 $1.7\times10^{4}$ m s$^{-1}$。求它在一年（365 日）內飛行的距離。',
  r'A space probe travels far away from all stars and planets with its engine switched off. Its speed is $1.7\times10^{4}$ m s$^{-1}$. Find the distance it travels in one year (365 days).',
  r'沒有力作用，探測器以恆定速度飛行 \quad 1M\\ $s=1.7\times10^{4}\times(365\times24\times3600)=%s$ m \quad 1A' % sci(vp * tp, 2),
  r'No force acts, so the probe moves at constant velocity \quad 1M\\ $s=1.7\times10^{4}\times(365\times24\times3600)=%s$ m \quad 1A' % sci(vp * tp, 2))

# ======================================================================
#  n3 — S（10）
# ======================================================================
mB1, F1m = 0.080, 0.24
S(1, 'n3', 2, 3, r'在光滑的水平桌面上，磁鐵 A 以 0.24 N 的力吸引一塊質量 0.080 kg 的鐵塊 B。(i) 鐵塊 B 對磁鐵 A 的力是多少？(ii) 求鐵塊 B 在這一刻的加速度。',
  r'On a smooth horizontal table, magnet A attracts an iron block B of mass 0.080 kg with a force of 0.24 N. (i) What is the force of B on A? (ii) Find the acceleration of B at this instant.',
  r'(i) 0.24 N，方向指向 B \quad 1A\\ (ii) $a=\dfrac{0.24}{0.080}=%s$ m s$^{-2}$（指向 A） \quad 1A' % sf(F1m / mB1, 2),
  r'(i) 0.24 N, directed towards B \quad 1A\\ (ii) $a=\dfrac{0.24}{0.080}=%s$ m s$^{-2}$ (towards A) \quad 1A' % sf(F1m / mB1, 2))

S(1, 'n3', 2, 3, r'一名 70 kg 的太空人站在月球表面上。月球表面的重力場強度為 1.63 N kg$^{-1}$。求 (i) 月球對太空人的引力，(ii) 太空人對月球的引力（大小及方向）。',
  r'A 70 kg astronaut stands on the surface of the Moon, where the gravitational field strength is 1.63 N kg$^{-1}$. Find (i) the gravitational force of the Moon on the astronaut and (ii) the gravitational force of the astronaut on the Moon (magnitude and direction).',
  r'(i) $W=70\times1.63=%s$ N \quad 1A\\ (ii) %s N，方向指向太空人（離開月球表面向上） \quad 1A' % (sf(70 * 1.63), sf(70 * 1.63)),
  r'(i) $W=70\times1.63=%s$ N \quad 1A\\ (ii) %s N, directed towards the astronaut (upwards, away from the Moon’s surface) \quad 1A' % (sf(70 * 1.63), sf(70 * 1.63)))

ms3, mb3, F3 = 50, 150, 300
S(2, 'n3', 3, 4, r'一名 50 kg 的學生站在一艘 150 kg 的靜止小艇上，然後水平向前跳上岸。起跳期間，他的腳對小艇施加 300 N 的水平向後推力。不計水的阻力。求起跳期間 (i) 學生的加速度，(ii) 小艇的加速度。',
  r'A 50 kg student stands on a stationary 150 kg boat and then jumps horizontally forwards onto the shore. During take-off, his feet exert a horizontal backward push of 300 N on the boat. Neglect water resistance. During take-off, find (i) the acceleration of the student and (ii) the acceleration of the boat.',
  r'小艇對學生的力 = 300 N 向前（第三定律） \quad 1M\\ (i) $a=\dfrac{300}{50}=%s$ m s$^{-2}$ 向前 \quad 1A\\ (ii) $a=\dfrac{300}{150}=%s$ m s$^{-2}$ 向後 \quad 1A' % (sf(F3 / ms3, 2), sf(F3 / mb3, 2)),
  r'Force of the boat on the student = 300 N forwards (third law) \quad 1M\\ (i) $a=\dfrac{300}{50}=%s$ m s$^{-2}$ forwards \quad 1A\\ (ii) $a=\dfrac{300}{150}=%s$ m s$^{-2}$ backwards \quad 1A' % (sf(F3 / ms3, 2), sf(F3 / mb3, 2)))

S(1, 'n3', 2, 3, r'一個 0.16 kg 的板球被球棒擊中。在某一刻，球棒對板球施加 640 N 的力。求 (i) 板球對球棒的力，(ii) 板球在這一刻的加速度（不計其他力）。',
  r'A 0.16 kg cricket ball is hit by a bat. At a certain instant, the bat exerts a force of 640 N on the ball. Find (i) the force of the ball on the bat and (ii) the acceleration of the ball at this instant (neglect other forces).',
  r'(i) 640 N，方向與球棒對板球的力相反 \quad 1A\\ (ii) $a=\dfrac{640}{0.16}=%s$ m s$^{-2}$ \quad 1A' % sci(640 / 0.16, 2),
  r'(i) 640 N, opposite in direction to the force of the bat on the ball \quad 1A\\ (ii) $a=\dfrac{640}{0.16}=%s$ m s$^{-2}$ \quad 1A' % sci(640 / 0.16, 2))

Mm, Me, Fem = 7.35e22, 5.97e24, 2.0e20
S(2, 'n3', 3, 4, r'地球（質量 $5.97\times10^{24}$ kg）與月球（質量 $7.35\times10^{22}$ kg）之間的引力約為 $2.0\times10^{20}$ N。分別求月球和地球因這引力而產生的加速度。',
  r'The gravitational force between the Earth (mass $5.97\times10^{24}$ kg) and the Moon (mass $7.35\times10^{22}$ kg) is about $2.0\times10^{20}$ N. Find the accelerations of the Moon and of the Earth due to this force.',
  r'兩者所受的引力大小相等（第三定律） \quad 1\\ 月球：$a=\dfrac{2.0\times10^{20}}{7.35\times10^{22}}=%s$ m s$^{-2}$ \quad 1A\\ 地球：$a=\dfrac{2.0\times10^{20}}{5.97\times10^{24}}=%s$ m s$^{-2}$ \quad 1A' % (sci(Fem / Mm), sci(Fem / Me)),
  r'Both experience gravitational forces of the same magnitude (third law) \quad 1\\ Moon: $a=\dfrac{2.0\times10^{20}}{7.35\times10^{22}}=%s$ m s$^{-2}$ \quad 1A\\ Earth: $a=\dfrac{2.0\times10^{20}}{5.97\times10^{24}}=%s$ m s$^{-2}$ \quad 1A' % (sci(Fem / Mm), sci(Fem / Me)))

Fo, Rw, mk = 180, 60, 220
ak = (Fo - Rw) / mk
S(2, 'n3', 3, 4, r'一名划艇手用槳把水向後推，槳對水的總推力為 180 N。划艇連划艇手的總質量為 220 kg，水對划艇的阻力為 60 N。(i) 水對槳的力是多少？(ii) 求划艇的加速度。',
  r'A rower pushes water backwards with the oars; the total push of the oars on the water is 180 N. The total mass of the boat and rower is 220 kg and the water resistance on the boat is 60 N. (i) What is the force of the water on the oars? (ii) Find the acceleration of the boat.',
  r'(i) 180 N，向前 \quad 1A\\ (ii) 合力 $=180-60=120$ N \quad 1M\\ $a=\dfrac{120}{220}=%s$ m s$^{-2}$ \quad 1A' % sf(ak),
  r'(i) 180 N, forwards \quad 1A\\ (ii) Net force $=180-60=120$ N \quad 1M\\ $a=\dfrac{120}{220}=%s$ m s$^{-2}$ \quad 1A' % sf(ak))

mP, mQ, Fpush = 3.0, 2.0, 15
a7c = Fpush / (mP + mQ)
FPQ = mQ * a7c
S(3, 'n3', 3, 4, r'兩個木塊 P（3.0 kg）和 Q（2.0 kg）並排放在光滑的水平地面上，互相接觸。一個 15 N 的水平力推 P，使兩木塊一同向前加速。求 (i) 兩木塊的加速度，(ii) P 對 Q 的力，(iii) Q 對 P 的力（大小及方向）。',
  r'Two blocks P (3.0 kg) and Q (2.0 kg) are placed side by side in contact on a smooth horizontal floor. A horizontal force of 15 N pushes P so that both blocks accelerate forwards together. Find (i) the acceleration of the blocks, (ii) the force of P on Q and (iii) the force of Q on P (magnitude and direction).',
  r'(i) $a=\dfrac{15}{3.0+2.0}=%s$ m s$^{-2}$ \quad 1A\\ (ii) $F_{PQ}=2.0\times%s=%s$ N（向前） \quad 1A\\ (iii) %s N，向後（第三定律） \quad 1A' % (sf(a7c, 2), sf(a7c, 2), sf(FPQ, 2), sf(FPQ, 2)),
  r'(i) $a=\dfrac{15}{3.0+2.0}=%s$ m s$^{-2}$ \quad 1A\\ (ii) $F_{PQ}=2.0\times%s=%s$ N (forwards) \quad 1A\\ (iii) %s N, backwards (third law) \quad 1A' % (sf(a7c, 2), sf(a7c, 2), sf(FPQ, 2), sf(FPQ, 2)))

mA8, mB8 = 1.2, 0.80
S(2, 'n3', 3, 4, r'一盞吊燈 A（%s kg）用一條輕鏈掛在天花板上，一個裝飾燈罩 B（%s kg）用另一條輕鏈掛在吊燈 A 的下面，兩者保持靜止。求 (i) 下面那條鏈對 B 的拉力，(ii) 下面那條鏈對 A 的拉力，(iii) 上面那條鏈的張力。（$g=9.81$ m s$^{-2}$）' % (sf(mA8, 2), sf(mB8, 2)),
  r'A lamp A (%s kg) hangs from the ceiling by a light chain, and a decorative shade B (%s kg) hangs below lamp A by another light chain. Both are at rest. Find (i) the pull of the lower chain on B, (ii) the pull of the lower chain on A and (iii) the tension in the upper chain. ($g=9.81$ m s$^{-2}$)' % (sf(mA8, 2), sf(mB8, 2)),
  r'(i) $%s\times9.81=%s$ N（向上） \quad 1A\\ (ii) %s N（向下） \quad 1A\\ (iii) $T=(%s+%s)\times9.81=%s$ N \quad 1A' % (sf(mB8, 2), sf(mB8 * g), sf(mB8 * g), sf(mA8, 2), sf(mB8, 2), sf((mA8 + mB8) * g)),
  r'(i) $%s\times9.81=%s$ N (upwards) \quad 1A\\ (ii) %s N (downwards) \quad 1A\\ (iii) $T=(%s+%s)\times9.81=%s$ N \quad 1A' % (sf(mB8, 2), sf(mB8 * g), sf(mB8 * g), sf(mA8, 2), sf(mB8, 2), sf((mA8 + mB8) * g)))

m9, F9 = 60, 1500
a9 = (F9 - m9 * g) / m9
S(3, 'n3', 3, 4, r'一名 60 kg 的學生向上跳起。起跳期間，他的腳以 1500 N 的力向下推地面。求 (i) 地面對學生的力，(ii) 學生在起跳期間的加速度。（$g=9.81$ m s$^{-2}$）',
  r'A 60 kg student jumps upwards. During take-off, his feet push down on the ground with a force of 1500 N. Find (i) the force of the ground on the student and (ii) the acceleration of the student during take-off. ($g=9.81$ m s$^{-2}$)',
  r'(i) 1500 N，向上（第三定律） \quad 1A\\ (ii) 合力 $=1500-60\times9.81=%s$ N \quad 1M\\ $a=\dfrac{%s}{60}=%s$ m s$^{-2}$（向上） \quad 1A' % (sf(F9 - m9 * g), sf(F9 - m9 * g), sf(a9)),
  r'(i) 1500 N, upwards (third law) \quad 1A\\ (ii) Net force $=1500-60\times9.81=%s$ N \quad 1M\\ $a=\dfrac{%s}{60}=%s$ m s$^{-2}$ (upwards) \quad 1A' % (sf(F9 - m9 * g), sf(F9 - m9 * g), sf(a9)))

S(1, 'n3', 2, 3, r'一名 60 kg 的泳手在泳池邊用腳向後推池壁，推力為 240 N。不計水的阻力，求 (i) 池壁對泳手的力，(ii) 泳手在推池壁期間的加速度。',
  r'A 60 kg swimmer pushes backwards on the pool wall with her feet with a force of 240 N. Neglecting water resistance, find (i) the force of the wall on the swimmer and (ii) her acceleration while pushing.',
  r'(i) 240 N，向前 \quad 1A\\ (ii) $a=\dfrac{240}{60}=%s$ m s$^{-2}$ \quad 1A' % sf(240 / 60, 2),
  r'(i) 240 N, forwards \quad 1A\\ (ii) $a=\dfrac{240}{60}=%s$ m s$^{-2}$ \quad 1A' % sf(240 / 60, 2))

# ======================================================================
#  n1 — SQ（15）
# ======================================================================
SQ(1, 'n1', r'圖 1 顯示一輛汽車在平直的水平路上以恆定速度行駛時所受的四個力：驅動力 $F$、總阻力 $R$、重量 $W$ 和路面的正向反作用力 $N$。汽車的質量為 1200 kg，$F=1800$ N。（$g=9.81$ m s$^{-2}$）',
   r'Figure 1 shows the four forces acting on a car travelling at constant velocity along a straight level road: driving force $F$, total resistive force $R$, weight $W$ and normal force $N$ from the road. The mass of the car is 1200 kg and $F=1800$ N. ($g=9.81$ m s$^{-2}$)',
   [P(1, 2, r'作用於汽車的合力是多少？', r'What is the net force acting on the car?', r'零 \quad 1', r'Zero \quad 1', '1'),
    P(2, 3, r'求 $R$ 和 $N$。', r'Find $R$ and $N$.', r'$R=F=1800$ N \quad 1A\\ $N=W=1200\times9.81=%s$ N \quad 1A' % sci(1200 * g), r'$R=F=1800$ N \quad 1A\\ $N=W=1200\times9.81=%s$ N \quad 1A' % sci(1200 * g), '1A+1A'),
    P(1, 2, r'司機把驅動力增至 2200 N，而 $R$ 暫時不變。描述汽車的運動。', r'The driver increases the driving force to 2200 N while $R$ momentarily stays the same. Describe the motion of the car.',
      r'汽車（合力向前）向前加速。 \quad 1', r'The car accelerates forwards (net force forwards). \quad 1', '1')],
   **figs(car_fig))

SQ(2, 'n1', r'圖 1 是一名單車手在平直的水平路上的速度–時間線圖。',
   r'Figure 1 is the velocity–time graph of a cyclist on a straight level road.',
   [P(2, 3, r'在哪一段時間內，作用於單車手（連單車）的合力為零？解釋你的答案。', r'During which period is the net force acting on the cyclist (with bicycle) zero? Explain your answer.',
      r'4 s 至 12 s \quad 1\\ 這段時間內速度不變（加速度為零），根據牛頓第一定律合力為零。 \quad 1',
      r'From 4 s to 12 s \quad 1\\ The velocity is constant (zero acceleration) in this period, so by Newton’s first law the net force is zero. \quad 1', '1+1'),
    P(1, 2, r'在上述時間內，路面經車輪對單車提供 30 N 的向前推動力。作用於單車手（連單車）的總阻力是多少？', r'During this period, the road provides a forward driving force of 30 N through the wheels. What is the total resistive force on the cyclist (with bicycle)?',
      r'30 N（向後） \quad 1', r'30 N (backwards) \quad 1', '1'),
    P(2, 3, r'求單車手在 4 s 至 12 s 內行駛的距離。', r'Find the distance travelled by the cyclist from 4 s to 12 s.',
      r'$s=6\times(12-4)$ \quad 1M\\ $=48$ m \quad 1A', r'$s=6\times(12-4)$ \quad 1M\\ $=48$ m \quad 1A', '1M+1A')],
   fig_zh=graph([(0, 0), (4, 6), (12, 6), (15, 0)], 16, 8, 1, 1, '$t$ / s', '$v$ / m s$^{-1}$', cell=0.42, xt=2, yt=2),
   fig_en=graph([(0, 0), (4, 6), (12, 6), (15, 0)], 16, 8, 1, 1, '$t$ / s', '$v$ / m s$^{-1}$', cell=0.42, xt=2, yt=2),
   cap_zh='圖 1', cap_en='Figure 1')

xs3 = [0, 1.8, 3.6, 5.4, 7.2, 9.0, 10.6, 12.0, 13.2, 14.2]
SQ(2, 'n1', r'學生用手推着一架小車，使它在水平的木板上以恆定速度前進，然後在打點計時器打出 Q 點時放手。小車拖着紙帶穿過每 0.02 s 打一點的打點計時器。圖 1 是紙帶的一部分（不按實際尺寸），點子由左至右依次打出。由 P 至 Q 相鄰兩點的距離都是 1.8 cm。',
   r'A student pushes a trolley by hand so that it moves at constant velocity on a horizontal wooden board, and releases it when the ticker-tape timer makes dot Q. The trolley pulls a tape through the timer, which makes a dot every 0.02 s. Figure 1 shows part of the tape (not to actual size); the dots were made in order from left to right. From P to Q the spacing between adjacent dots is 1.8 cm.',
   [P(2, 3, r'求小車在 P 至 Q 期間的速率。', r'Find the speed of the trolley between P and Q.', r'$v=\dfrac{0.018}{0.02}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(0.018 / 0.02, 2), r'$v=\dfrac{0.018}{0.02}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(0.018 / 0.02, 2), '1M+1A'),
    P(2, 3, r'Q 之後點距逐漸減小。解釋原因。', r'After Q the dot spacing decreases gradually. Explain why.',
      r'點距減小表示小車減速， \quad 1\\ 作用於小車的合力向後，是由木板的摩擦力（及空氣阻力）產生。 \quad 1', r'Decreasing spacing means the trolley is slowing down, \quad 1\\ so there is a backward net force on it, due to friction from the board (and air resistance). \quad 1', '1+1'),
    P(1, 2, r'提出一個方法，使小車放手後在整段木板上都以恆定速度移動。', r'Suggest a method so that the trolley moves at constant velocity along the whole board after release.',
      r'把木板一端墊高（補償摩擦力），直至小車被輕推後紙帶上的點距相等。 \quad 1', r'Raise one end of the board (friction compensation) until the dots on the tape are equally spaced after a gentle push. \quad 1', '1')],
   fig_zh=tape_fig('zh', xs3, {0: 'P', 5: 'Q'}, (0, 1, '1.8 cm')),
   fig_en=tape_fig('en', xs3, {0: 'P', 5: 'Q'}, (0, 1, '1.8 cm')),
   cap_zh='圖 1', cap_en='Figure 1')

SQ(3, 'n1', r'一個重金屬球用線 X 掛在天花板上，球下面再綁上一條相同的線 Y，如圖 1 所示。兩條線能承受的最大拉力相同。',
   r'A heavy metal ball hangs from the ceiling by thread X. An identical thread Y is tied below the ball, as shown in Figure 1. The two threads can withstand the same maximum tension.',
   [P(2, 3, r'學生突然用力向下扯線 Y。哪一條線會斷？用慣性解釋。', r'A student suddenly jerks thread Y downwards. Which thread breaks? Explain using inertia.',
      r'線 Y 會斷。 \quad 1\\ 球的質量大，慣性大，在極短時間內幾乎保持靜止，所以線 X 的拉力來不及增加，而線 Y 的拉力已超過極限。 \quad 1',
      r'Thread Y breaks. \quad 1\\ The ball has a large mass (large inertia) and stays almost at rest during the very short jerk, so the tension in X hardly increases while the tension in Y exceeds its limit. \quad 1', '1+1'),
    P(2, 3, r'學生改為慢慢地增加向下拉線 Y 的力。哪一條線會先斷？解釋你的答案。', r'Instead, the student slowly increases the downward pull on thread Y. Which thread breaks first? Explain your answer.',
      r'線 X 會先斷。 \quad 1\\ 球保持靜止，線 X 的拉力 = 球的重量 + 拉線 Y 的力，所以線 X 的拉力總比線 Y 大，先達到極限。 \quad 1',
      r'Thread X breaks first. \quad 1\\ The ball stays at rest, so the tension in X = weight of ball + pull on Y; the tension in X is always greater than that in Y and reaches the limit first. \quad 1', '1+1')],
   **figs(threads_fig))

SQ(2, 'n1', r'一輛汽車以高速在平直的路上行駛，然後撞上前面的車而在極短時間內停下。',
   r'A car travelling at high speed along a straight road crashes into the car in front and stops in a very short time.',
   [P(2, 3, r'用牛頓第一定律解釋為何沒有扣上安全帶的司機會撞向軚盤。', r'Use Newton’s first law to explain why a driver without a seat belt hits the steering wheel.',
      r'汽車停下時，沒有足夠的力作用於司機， \quad 1\\ 司機由於慣性繼續以原來的速度向前移動，因而撞向軚盤。 \quad 1',
      r'When the car stops, no sufficient force acts on the driver, \quad 1\\ so due to inertia the driver continues moving forward at the original speed and hits the steering wheel. \quad 1', '1+1'),
    P(2, 3, r'另一輛靜止的汽車被後面的車撞擊而突然向前加速。解釋為何座椅上的頭枕可以保護司機的頸部。', r'Another stationary car is hit from behind and suddenly accelerates forwards. Explain how the headrest on the seat protects the driver’s neck.',
      r'座椅推動身體向前加速，頭部由於慣性傾向保持靜止，會相對身體向後仰而扭傷頸部。 \quad 1\\ 頭枕對頭部施加向前的力，使頭部與身體一同加速。 \quad 1',
      r'The seat pushes the body forward while the head, due to inertia, tends to stay at rest and jerks backwards relative to the body, injuring the neck. \quad 1\\ The headrest exerts a forward force on the head so that the head accelerates with the body. \quad 1', '1+1')])

SQ(3, 'n1', r'一列火車在平直的水平路軌上向右行駛。車廂頂用輕線掛着一個小球。在某段時間內，乘客看見小球保持靜止（相對車廂），而線向前傾斜，如圖 1 所示。',
   r'A train travels to the right along a straight level track. A small ball hangs from the ceiling of a carriage by a light thread. During a certain period, a passenger sees the ball at rest relative to the carriage with the thread tilted forwards, as shown in Figure 1.',
   [P(2, 3, r'火車在這段時間內是否以恆定速度行駛？解釋你的答案。', r'Is the train moving at constant velocity during this period? Explain your answer.',
      r'不是。 \quad 1\\ 線傾斜時，拉力有水平分量（向後），小球的合力不為零，所以小球（及火車）有加速度。 \quad 1',
      r'No. \quad 1\\ With the thread tilted, the tension has a horizontal (backward) component, so the net force on the ball is not zero and the ball (and the train) is accelerating. \quad 1', '1+1'),
    P(2, 3, r'描述火車在這段時間內的運動，並用慣性解釋線為何向前傾斜。', r'Describe the motion of the train during this period and use inertia to explain why the thread tilts forwards.',
      r'火車正在減速（向右移動但減慢）。 \quad 1\\ 車廂減速時，小球由於慣性傾向保持原來的速度繼續向前，所以相對車廂向前擺。 \quad 1',
      r'The train is slowing down (moving right but decelerating). \quad 1\\ As the carriage slows down, the ball tends to keep its original velocity due to inertia and swings forward relative to the carriage. \quad 1', '1+1'),
    P(1, 2, r'之後火車以恆定速度行駛。線會怎樣？', r'Later the train moves at constant velocity. What happens to the thread?',
      r'線會保持豎直。 \quad 1', r'The thread hangs vertically. \quad 1', '1')],
   **figs(train_fig))

SQ(2, 'n1', r'一個高而窄的膠樽豎立在一架靜止的小車上，如圖 1 所示。學生用繩突然把小車向右拉動。',
   r'A tall narrow bottle stands upright on a stationary trolley, as shown in Figure 1. A student suddenly pulls the trolley to the right with a string.',
   [P(2, 3, r'膠樽會向哪一方倒下？用慣性解釋。', r'In which direction will the bottle fall? Explain using inertia.',
      r'向左（向後）倒下。 \quad 1\\ 小車的底部突然向右移動，膠樽的上部由於慣性傾向保持靜止，所以向左倒。 \quad 1',
      r'It falls to the left (backwards). \quad 1\\ The base moves right suddenly with the trolley while the upper part of the bottle tends to stay at rest due to inertia, so it topples to the left. \quad 1', '1+1'),
    P(2, 3, r'小車以恆定速度向右移動一段時間後，撞到牆而突然停下。預測膠樽會怎樣，並解釋。', r'After moving to the right at constant velocity for some time, the trolley hits a wall and stops suddenly. Predict what happens to the bottle and explain.',
      r'膠樽向右（向前）倒下。 \quad 1\\ 小車停下時，膠樽上部由於慣性繼續向右移動。 \quad 1',
      r'The bottle topples to the right (forwards). \quad 1\\ When the trolley stops, the upper part of the bottle continues to move right due to inertia. \quad 1', '1+1')],
   **figs(trolley_bottle_fig))

SQ(1, 'n1', r'下表列出四個物體的質量和速率。',
   r'The table below shows the masses and speeds of four objects.',
   [P(1, 2, r'哪一個物體的慣性最大？', r'Which object has the greatest inertia?', r'Z \quad 1', r'Z \quad 1', '1'),
    P(1, 2, r'「慣性」的意思是甚麼？', r'What is meant by “inertia”?', r'物體抗拒改變其運動狀態（保持靜止或勻速直線運動）的性質。 \quad 1', r'The tendency of an object to resist changes to its state of motion (to stay at rest or in uniform motion in a straight line). \quad 1', '1'),
    P(2, 3, r'一名學生說：「W 行駛得最快，所以它最難停下來，它的慣性也最大。」評論這說法。', r'A student says, “W moves the fastest, so it is the hardest to stop and has the greatest inertia.” Comment on this statement.',
      r'說法不正確。 \quad 1\\ 慣性只取決於質量，與速率無關；Z 的質量最大，所以慣性最大。 \quad 1',
      r'The statement is incorrect. \quad 1\\ Inertia depends only on mass, not speed; Z has the greatest mass, so it has the greatest inertia. \quad 1', '1+1')],
   fig_zh=tab([[r'\textbf{物體}', r'\textbf{質量 / kg}', r'\textbf{速率 / m s$^{-1}$}'], ['W（網球）', '0.058', '50'], ['X（單車手連單車）', '85', '8.0'], ['Y（電單車）', '180', '15'], ['Z（停泊的貨車）', '3500', '0']], '|c|c|c|'),
   fig_en=tab([[r'\textbf{Object}', r'\textbf{Mass / kg}', r'\textbf{Speed / m s$^{-1}$}'], ['W (tennis ball)', '0.058', '50'], ['X (cyclist with bicycle)', '85', '8.0'], ['Y (motorcycle)', '180', '15'], ['Z (parked lorry)', '3500', '0']], '|c|c|c|'))

card, t1, t2, dXY = 0.050, 0.025, 0.025, 0.80
vX = card / t1
SQ(2, 'n1', r'圖 1 顯示一架滑車在水平的氣墊導軌上滑行，滑車上的擋光片寬 5.0 cm。擋光片經過光閘 X 和光閘 Y 時，擋住光線的時間分別為 0.025 s 和 0.025 s。兩光閘相距 0.80 m。',
   r'Figure 1 shows a glider moving on a horizontal air track. The card on the glider is 5.0 cm wide. The card blocks light gates X and Y for 0.025 s and 0.025 s respectively. The light gates are 0.80 m apart.',
   [P(2, 3, r'求滑車經過 X 和 Y 時的速率。', r'Find the speeds of the glider at X and at Y.',
      r'$v=\dfrac{0.050}{0.025}$ \quad 1M\\ 兩者都是 %s m s$^{-1}$ \quad 1A' % sf(vX, 2), r'$v=\dfrac{0.050}{0.025}$ \quad 1M\\ both are %s m s$^{-1}$ \quad 1A' % sf(vX, 2), '1M+1A'),
    P(2, 3, r'這結果顯示作用於滑車的合力是多少？為甚麼要用氣墊導軌進行這實驗？', r'What does the result show about the net force on the glider? Why is an air track used in this experiment?',
      r'合力為零（速度不變）。 \quad 1\\ 氣墊令滑車與導軌之間的摩擦力極小，可忽略。 \quad 1',
      r'The net force is zero (constant velocity). \quad 1\\ The air cushion makes the friction between the glider and the track negligible. \quad 1', '1+1'),
    P(1, 2, r'求滑車由 X 到 Y 所需的時間。', r'Find the time taken by the glider to travel from X to Y.',
      r'$t=\dfrac{0.80}{%s}=%s$ s \quad 1A' % (sf(vX, 2), sf(dXY / vX, 2)), r'$t=\dfrac{0.80}{%s}=%s$ s \quad 1A' % (sf(vX, 2), sf(dXY / vX, 2)), '1A')],
   **figs(airtrack_fig))

SQ(2, 'n1', r'一名護士用水銀探熱針量度病人的體溫後，需要把探熱針內的水銀柱「甩」回玻璃泡。她握着探熱針頂部，玻璃泡向下，用力向下揮動，然後突然停下。',
   r'After measuring a patient’s temperature with a clinical thermometer, a nurse needs to “shake” the mercury thread back into the bulb. She holds the top of the thermometer with the bulb pointing downwards, swings it down quickly and then stops it suddenly.',
   [P(2, 3, r'用慣性解釋為何水銀柱會被甩回玻璃泡。', r'Use inertia to explain why the mercury thread goes back into the bulb.',
      r'探熱針突然停下時，水銀由於慣性傾向繼續向下移動， \quad 1\\ 所以水銀被推過收窄處，回到玻璃泡。 \quad 1',
      r'When the thermometer stops suddenly, the mercury tends to continue moving downwards due to inertia, \quad 1\\ so it is forced through the constriction back into the bulb. \quad 1', '1+1'),
    P(1, 2, r'為甚麼要「突然」停下，而不是慢慢停下？', r'Why must it be stopped “suddenly” rather than slowly?',
      r'慢慢停下時，探熱針（收窄處）可對水銀施力使它一同減速，水銀便不會相對探熱針移動。 \quad 1', r'If stopped slowly, the thermometer (constriction) can exert enough force to slow the mercury down with it, so the mercury does not move relative to the thermometer. \quad 1', '1')])

SQ(2, 'n1', r'一名旅客用 80 N 的水平力拉着一個行李箱，行李箱在機場的水平地面上以恆定速度移動。圖 1 顯示作用於行李箱的力，其中 $f$ 是地面的摩擦力。',
   r'A traveller pulls a suitcase with a horizontal force of 80 N, and the suitcase moves at constant velocity on the horizontal floor of an airport. Figure 1 shows the forces on the suitcase, where $f$ is the friction from the floor.',
   [P(1, 2, r'求 $f$。', r'Find $f$.', r'$f=80$ N \quad 1', r'$f=80$ N \quad 1', '1'),
    P(1, 2, r'旅客把拉力增至 100 N（$f$ 不變）。描述行李箱的運動。', r'The traveller increases the pull to 100 N ($f$ unchanged). Describe the motion of the suitcase.',
      r'行李箱向前加速。 \quad 1', r'The suitcase accelerates forwards. \quad 1', '1'),
    P(2, 3, r'旅客其後放手。描述行李箱的運動。若地面完全光滑，行李箱又會怎樣？', r'The traveller then lets go. Describe the motion of the suitcase. What would happen if the floor were perfectly smooth?',
      r'行李箱減速，最後停下（合力是向後的摩擦力）。 \quad 1\\ 若地面光滑，行李箱以放手時的速度作勻速直線運動。 \quad 1',
      r'It slows down and stops (the net force is the backward friction). \quad 1\\ If the floor were smooth, it would move at constant velocity equal to its velocity when released. \quad 1', '1+1')],
   **figs(suitcase_fig))

u13, a13, d13 = 12.0, 4.0, 3.0
t13 = math.sqrt(2 * d13 / a13)
vr13 = a13 * t13
ts13 = u13 / a13
SQ(3, 'n1', r'一輛貨車載着一個木箱以 12 m s$^{-1}$ 在平直的路上行駛。木箱放在光滑（沒有摩擦力）的車斗上，與駕駛室相距 3.0 m，如圖 1 所示。司機以 4.0 m s$^{-2}$ 的勻減速剎車。',
   r'A lorry carrying a crate travels at 12 m s$^{-1}$ along a straight road. The crate rests on a smooth (frictionless) deck, 3.0 m from the cab, as shown in Figure 1. The driver brakes with a uniform deceleration of 4.0 m s$^{-2}$.',
   [P(1, 2, r'解釋為何木箱會相對貨車向前移動。', r'Explain why the crate moves forward relative to the lorry.',
      r'車斗光滑，沒有水平力作用於木箱，木箱由於慣性保持 12 m s$^{-1}$，而貨車在減速。 \quad 1', r'The deck is smooth, so no horizontal force acts on the crate; by inertia it keeps 12 m s$^{-1}$ while the lorry slows down. \quad 1', '1'),
    P(3, 4, r'求木箱撞到駕駛室所需的時間。（貨車在這段時間內仍未停下。）', r'Find the time taken for the crate to hit the cab. (The lorry has not stopped by then.)',
      r'木箱位移 $=12t$；貨車位移 $=12t-\dfrac{1}{2}(4.0)t^{2}$ \quad 1M\\ 相差 $\dfrac{1}{2}(4.0)t^{2}=3.0$ \quad 1M\\ $t=%s$ s（< %s s，貨車仍未停下） \quad 1A' % (sf(t13), sf(ts13, 2)),
      r'Crate displacement $=12t$; lorry displacement $=12t-\dfrac{1}{2}(4.0)t^{2}$ \quad 1M\\ difference $\dfrac{1}{2}(4.0)t^{2}=3.0$ \quad 1M\\ $t=%s$ s (< %s s, so the lorry is still moving) \quad 1A' % (sf(t13), sf(ts13, 2)), '1M+1M+1A'),
    P(2, 3, r'求木箱撞到駕駛室時相對貨車的速率，並提出一個防止這意外的方法。', r'Find the speed of the crate relative to the lorry when it hits the cab, and suggest one way to prevent this accident.',
      r'相對速率 $=at=4.0\times%s=%s$ m s$^{-1}$ \quad 1A\\ 用繩索把木箱綁緊在車斗上（或在車斗鋪上防滑墊）。 \quad 1' % (sf(t13, 4), sf(vr13)),
      r'Relative speed $=at=4.0\times%s=%s$ m s$^{-1}$ \quad 1A\\ Tie the crate firmly to the deck with ropes (or use an anti-slip mat). \quad 1' % (sf(t13, 4), sf(vr13)), '1A+1')],
   **figs(lorry_fig))

SQ(2, 'n1', r'圖 1 是一架遙控車沿直線運動的位移–時間線圖。',
   r'Figure 1 is the displacement–time graph of a remote-control car moving along a straight line.',
   [P(2, 3, r'描述遙控車在 0 至 4 s 及 4 s 至 7 s 的運動。', r'Describe the motion of the car from 0 to 4 s and from 4 s to 7 s.',
      r'0 至 4 s：以恆定速度移動 \quad 1\\ 4 s 至 7 s：靜止 \quad 1', r'0 to 4 s: moves at constant velocity \quad 1\\ 4 s to 7 s: at rest \quad 1', '1+1'),
    P(1, 2, r'求遙控車在 0 至 4 s 的速率。', r'Find the speed of the car from 0 to 4 s.',
      r'$v=\dfrac{8}{4}=2$ m s$^{-1}$ \quad 1A', r'$v=\dfrac{8}{4}=2$ m s$^{-1}$ \quad 1A', '1A'),
    P(1, 2, r'作用於遙控車的合力在 0 至 4 s 及 4 s 至 7 s 分別是多少？', r'What is the net force on the car from 0 to 4 s and from 4 s to 7 s?',
      r'兩段時間都是零。 \quad 1', r'Zero in both periods. \quad 1', '1')],
   fig_zh=graph([(0, 0), (4, 8), (7, 8)], 8, 10, 1, 1, '$t$ / s', '$s$ / m', cell=0.45, xt=1, yt=2),
   fig_en=graph([(0, 0), (4, 8), (7, 8)], 8, 10, 1, 1, '$t$ / s', '$s$ / m', cell=0.45, xt=1, yt=2),
   cap_zh='圖 1', cap_en='Figure 1')

dpx, fq = 3 * 5.0, 10
vst = dpx / 100 / (1 / fq)
SQ(2, 'n1', r'一個冰球在水平的氣墊桌上滑行。以每秒 10 次的頻閃燈拍攝，得到圖 1 的頻閃照片，背景方格每格的邊長為 5.0 cm。',
   r'A puck slides on a horizontal air table. A stroboscopic photograph is taken with a strobe flashing 10 times per second, as shown in Figure 1. Each square of the background grid has sides of 5.0 cm.',
   [P(2, 3, r'求冰球的速率。', r'Find the speed of the puck.',
      r'相鄰影像相距 $3\times5.0=15$ cm，相隔 0.1 s \quad 1M\\ $v=\dfrac{0.15}{0.1}=%s$ m s$^{-1}$ \quad 1A' % sf(vst, 2),
      r'Adjacent images are $3\times5.0=15$ cm apart, 0.1 s apart in time \quad 1M\\ $v=\dfrac{0.15}{0.1}=%s$ m s$^{-1}$ \quad 1A' % sf(vst, 2), '1M+1A'),
    P(2, 3, r'這照片顯示作用於冰球的水平合力是多少？解釋你的答案。', r'What does the photograph show about the horizontal net force on the puck? Explain your answer.',
      r'合力為零。 \quad 1\\ 影像間距相等且在同一直線上，冰球作勻速直線運動（牛頓第一定律）。 \quad 1',
      r'The net force is zero. \quad 1\\ The images are equally spaced along a straight line, so the puck moves with uniform velocity (Newton’s first law). \quad 1', '1+1'),
    P(1, 2, r'若氣墊桌的空氣供應關掉，預測照片中影像的間距會怎樣變化。', r'If the air supply of the table is switched off, predict how the spacing of the images in the photograph would change.',
      r'間距逐漸減小（摩擦力令冰球減速）。 \quad 1', r'The spacing decreases gradually (friction slows the puck down). \quad 1', '1')],
   **figs(strobe_fig))

SQ(3, 'n1', r'一名學生要用實驗驗證：「當合力為零時，運動中的物體保持恆定速度。」他可以使用一條路軌、一架小車、打點計時器、紙帶、木塊及米尺。',
   r'A student wants to verify by experiment that “a moving object keeps a constant velocity when the net force on it is zero”. He has a runway, a trolley, a ticker-tape timer, tape, wooden blocks and a metre rule.',
   [P(3, 5, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
      r'把紙帶穿過打點計時器並貼在小車上。 \quad 1\\ 用木塊把路軌一端墊高，調整至輕推小車後紙帶上的點距相等（補償摩擦力）。 \quad 1\\ 再輕推小車一次，用米尺量度紙帶上相鄰點的距離。 \quad 1',
      r'Attach a tape to the trolley, passing it through the ticker-tape timer. \quad 1\\ Raise one end of the runway with wooden blocks until the trolley, after a gentle push, gives equally spaced dots (friction compensated). \quad 1\\ Give the trolley another gentle push and measure the spacing of adjacent dots with the metre rule. \quad 1', '1+1+1'),
    P(1, 2, r'寫出預期的結果。', r'State the expected result.', r'相鄰點的距離相等，即小車速度恆定。 \quad 1', r'The spacing between adjacent dots is constant, i.e. the trolley moves at constant velocity. \quad 1', '1'),
    P(1, 2, r'為甚麼墊高路軌後可視作小車所受的合力為零？', r'Why can the net force on the trolley be taken as zero after raising the runway?',
      r'墊高後重量有沿路軌向下的作用，剛好抵消摩擦力。 \quad 1', r'On the raised runway the weight has an effect down the slope that just balances the friction. \quad 1', '1')])

# ======================================================================
#  n3 — SQ（15）
# ======================================================================
SQ(1, 'n3', r'一盞質量 1.5 kg 的吊燈用電線掛在天花板上，保持靜止，如圖 1 所示。（$g=9.81$ m s$^{-2}$）',
   r'A lamp of mass 1.5 kg hangs at rest from the ceiling by a cord, as shown in Figure 1. ($g=9.81$ m s$^{-2}$)',
   [P(2, 3, r'寫出作用於吊燈的兩個力及其大小。', r'Name the two forces acting on the lamp and state their magnitudes.',
      r'重量（地球對吊燈的引力）$=1.5\times9.81=%s$ N \quad 1\\ 電線對吊燈的拉力 $=%s$ N \quad 1' % (sf(1.5 * g), sf(1.5 * g)),
      r'Weight (Earth’s pull on the lamp) $=1.5\times9.81=%s$ N \quad 1\\ pull of the cord on the lamp $=%s$ N \quad 1' % (sf(1.5 * g), sf(1.5 * g)), '1+1'),
    P(2, 3, r'寫出 (a) 中每個力的反作用力，並說明它作用在哪個物體上及其方向。', r'State the reaction to each force in (a), including the object it acts on and its direction.',
      r'吊燈對地球的引力，向上，作用在地球上 \quad 1\\ 吊燈對電線的拉力，向下，作用在電線上 \quad 1',
      r'The gravitational pull of the lamp on the Earth, upwards, acting on the Earth \quad 1\\ the pull of the lamp on the cord, downwards, acting on the cord \quad 1', '1+1')],
   **figs(lamp_fig))

aA2 = 4.5
F2s = 0.60 * aA2
aB2 = F2s / 0.90
SQ(2, 'n3', r'小車 A（0.60 kg）和 B（0.90 kg）放在光滑的水平路軌上，兩車之間有一條壓縮了的彈簧，用線綁住，如圖 1 所示。燒斷線後，彈簧把兩車推開。在彈簧剛推開兩車的一刻，A 的加速度為 4.5 m s$^{-2}$。',
   r'Trolleys A (0.60 kg) and B (0.90 kg) are on a smooth horizontal track with a compressed spring between them, held by a thread, as shown in Figure 1. When the thread is burnt, the spring pushes the trolleys apart. Just as the spring starts pushing, A’s acceleration is 4.5 m s$^{-2}$.',
   [P(1, 2, r'比較彈簧對 A 的力和對 B 的力的大小。', r'Compare the magnitudes of the forces of the spring on A and on B.', r'大小相等（方向相反）。 \quad 1', r'They are equal in magnitude (opposite in direction). \quad 1', '1'),
    P(3, 4, r'求彈簧對 A 的力，以及 B 在這一刻的加速度。', r'Find the force of the spring on A and the acceleration of B at this instant.',
      r'$F=0.60\times4.5=%s$ N \quad 1M+1A\\ $a_B=\dfrac{%s}{0.90}=%s$ m s$^{-2}$ \quad 1A' % (sf(F2s, 2), sf(F2s, 2), sf(aB2, 2)),
      r'$F=0.60\times4.5=%s$ N \quad 1M+1A\\ $a_B=\dfrac{%s}{0.90}=%s$ m s$^{-2}$ \quad 1A' % (sf(F2s, 2), sf(F2s, 2), sf(aB2, 2)), '1M+1A+1A'),
    P(1, 2, r'在彈簧推開兩車的整個過程中，哪一架小車得到較大的速率？說明原因。', r'Over the whole time the spring pushes, which trolley gains the greater speed? Give a reason.',
      r'A，因為兩車所受的力在任何時刻都相等，A 的質量較小，加速度較大。 \quad 1', r'A, because the forces on the two trolleys are equal at every instant and A has the smaller mass, so A has the larger acceleration. \quad 1', '1')],
   **figs(spring_trolley_fig))

SQ(2, 'n3', r'學生把一個吹脹了的氣球用膠紙貼在一支飲管上，飲管穿過一條水平拉緊的繩。放開氣球口後，空氣向左噴出，氣球沿繩向右移動，如圖 1 所示。',
   r'A student tapes an inflated balloon to a straw threaded on a taut horizontal string. When the neck of the balloon is released, air rushes out to the left and the balloon moves to the right along the string, as shown in Figure 1.',
   [P(2, 3, r'用牛頓第三定律解釋為何氣球向右移動。', r'Use Newton’s third law to explain why the balloon moves to the right.',
      r'氣球把空氣向左推出。 \quad 1\\ 空氣對氣球施加一個大小相等、向右的反作用力，使氣球向右加速。 \quad 1',
      r'The balloon pushes the air out to the left. \quad 1\\ The air exerts an equal reaction force on the balloon to the right, accelerating it to the right. \quad 1', '1+1'),
    P(1, 2, r'一名學生說：「氣球向右移動，是因為噴出的空氣推動後面的空氣。」指出這說法的錯誤。', r'A student says, “The balloon moves right because the escaping air pushes against the air behind it.” Point out the mistake.',
      r'推動氣球的是噴出的空氣對氣球的反作用力，與後面有沒有空氣無關（在真空中亦可推進）。 \quad 1', r'It is the reaction force of the escaping air on the balloon that pushes it; this does not depend on the air behind it (it would also work in a vacuum). \quad 1', '1'),
    P(1, 2, r'氣球內的空氣用完後，氣球最後停下。解釋原因。', r'After the air in the balloon runs out, the balloon finally stops. Explain why.',
      r'沒有向右的推力，而飲管與繩之間的摩擦力及空氣阻力令氣球減速至停下。 \quad 1', r'There is no longer a forward push, and friction between the straw and string plus air resistance slow it down to rest. \quad 1', '1')],
   **figs(balloon_fig))

SQ(1, 'n3', r'一名 50 kg 的學生站在靜止的滑板上，把一個 5.0 kg 的實心球水平向前推出。不計摩擦力。',
   r'A 50 kg student standing on a stationary skateboard pushes a 5.0 kg medicine ball horizontally forwards. Neglect friction.',
   [P(2, 3, r'解釋為何學生會向後移動。', r'Explain why the student moves backwards.',
      r'學生向前推球， \quad 1\\ 根據牛頓第三定律，球同時對學生施加向後的力，使學生向後加速。 \quad 1',
      r'The student pushes the ball forwards; \quad 1\\ by Newton’s third law the ball exerts a backward force on the student, accelerating him backwards. \quad 1', '1+1'),
    P(1, 2, r'比較推球期間學生對球的力和球對學生的力。', r'Compare the force of the student on the ball and the force of the ball on the student during the push.',
      r'大小相等，方向相反。 \quad 1', r'Equal in magnitude and opposite in direction. \quad 1', '1'),
    P(1, 2, r'推球期間，球的加速度是學生（連滑板，質量當作 50 kg）的加速度的多少倍？', r'During the push, how many times the acceleration of the student (with skateboard, take the mass as 50 kg) is the acceleration of the ball?',
      r'$\dfrac{50}{5.0}=10$ 倍 \quad 1', r'$\dfrac{50}{5.0}=10$ times \quad 1', '1')])

SQ(2, 'n3', r'一隻 4.0 kg 的貓靜止地伏在一張水平的桌上。圖 1 顯示作用於貓的兩個力 $P$ 和 $Q$。（$g=9.81$ m s$^{-2}$）',
   r'A 4.0 kg cat lies at rest on a horizontal table. Figure 1 shows the two forces $P$ and $Q$ acting on the cat. ($g=9.81$ m s$^{-2}$)',
   [P(1, 2, r'求 $Q$ 的大小。', r'Find the magnitude of $Q$.', r'$Q=P=4.0\times9.81=%s$ N \quad 1' % sf(4.0 * g), r'$Q=P=4.0\times9.81=%s$ N \quad 1' % sf(4.0 * g), '1'),
    P(4, 4, r'就 $P$ 和 $Q$ 各寫出其反作用力：大小、方向、施力的物體及受力的物體。', r'For each of $P$ and $Q$, describe its reaction: magnitude, direction, the object exerting it and the object it acts on.',
      r'$P$ 的反作用力：%s N，向上， \quad 1\\ 由貓施於地球的引力 \quad 1\\ $Q$ 的反作用力：%s N，向下， \quad 1\\ 由貓施於桌面的推力 \quad 1' % (sf(4.0 * g), sf(4.0 * g)),
      r'Reaction to $P$: %s N, upwards, \quad 1\\ gravitational pull of the cat on the Earth \quad 1\\ Reaction to $Q$: %s N, downwards, \quad 1\\ push of the cat on the table \quad 1' % (sf(4.0 * g), sf(4.0 * g)), '1+1+1+1'),
    P(2, 3, r'$P$ 和 $Q$ 大小相等、方向相反。解釋為何它們不是一對作用力與反作用力。', r'$P$ and $Q$ are equal and opposite. Explain why they are not an action–reaction pair.',
      r'兩者都作用在同一物體（貓）上； \quad 1\\ 而且是不同種類的力（引力及接觸力）。 \quad 1',
      r'They both act on the same object (the cat); \quad 1\\ and they are different types of force (gravitational and contact). \quad 1', '1+1')],
   fig_zh=block_table_fig('zh', '貓'), fig_en=block_table_fig('en', 'cat'), cap_zh='圖 1', cap_en='Figure 1')

SQ(2, 'n3', r'在一場拔河比賽中，甲隊把乙隊拉過中線而勝出。繩子的質量可忽略。',
   r'In a tug-of-war, team A pulls team B across the centre line and wins. The mass of the rope is negligible.',
   [P(1, 2, r'比較繩子拉甲隊的力和繩子拉乙隊的力的大小。', r'Compare the magnitudes of the pull of the rope on team A and on team B.',
      r'大小相等（繩子張力處處相同）。 \quad 1', r'They are equal (the tension is the same throughout the light rope). \quad 1', '1'),
    P(2, 3, r'既然如此，解釋為何甲隊能勝出。', r'Hence explain why team A can win.',
      r'繩子對兩隊的拉力互相抵消（把兩隊連繩當作一個整體時是內力），決定勝負的是地面對兩隊的摩擦力。 \quad 1\\ 地面對甲隊的摩擦力（指向甲方）大於地面對乙隊的摩擦力（指向乙方），整體的合力指向甲方，所以兩隊連繩向甲方移動，乙隊被拉過中線。 \quad 1',
      r'The pulls of the rope on the two teams cancel (they are internal forces if the two teams and the rope are taken as one system), so the winner is decided by the friction from the ground on each team. \quad 1\\ The ground’s friction on team A (towards A’s side) is greater than that on team B (towards B’s side), so the net force on the whole system points towards A’s side and team B is pulled across the centre line. \quad 1', '1+1'),
    P(1, 2, r'建議一個方法，令乙隊較易勝出。', r'Suggest one way to help team B win more easily.',
      r'穿上鞋底有坑紋的鞋（增加與地面的摩擦力）。 \quad 1', r'Wear shoes with grooved soles (to increase friction with the ground). \quad 1', '1')])

wX = 120.0e-3
r8 = 145.0e-3
F8 = (r8 - wX) * g
mY8 = 0.080
SQ(3, 'n3', r'磁鐵 X 放在電子天平上，讀數為 120.0 g。另一塊質量 80.0 g 的磁鐵 Y 用鐵架固定在 X 的正上方，兩塊磁鐵的 N 極相對，互相排斥。此時天平的讀數變為 145.0 g，如圖 1 所示。（$g=9.81$ m s$^{-2}$）',
   r'Magnet X is placed on an electronic balance, which reads 120.0 g. Another magnet Y of mass 80.0 g is fixed by a stand directly above X with the N-poles facing each other, so they repel. The balance reading becomes 145.0 g, as shown in Figure 1. ($g=9.81$ m s$^{-2}$)',
   [P(2, 3, r'求 Y 對 X 的磁力。', r'Find the magnetic force of Y on X.',
      r'讀數增加 $145.0-120.0=25.0$ g \quad 1M\\ $F=0.0250\times9.81=%s$ N，向下 \quad 1A' % sf(F8),
      r'The reading increases by $145.0-120.0=25.0$ g \quad 1M\\ $F=0.0250\times9.81=%s$ N, downwards \quad 1A' % sf(F8), '1M+1A'),
    P(1, 2, r'寫出 X 對 Y 的磁力的大小及方向。', r'State the magnitude and direction of the magnetic force of X on Y.',
      r'%s N，向上 \quad 1' % sf(F8), r'%s N, upwards \quad 1' % sf(F8), '1'),
    P(2, 3, r'求鐵架對 Y 施加的力。', r'Find the force exerted by the stand on Y.',
      r'Y 靜止：鐵架的力 $=0.0800\times9.81-%s$ \quad 1M\\ $=%s$ N，向上 \quad 1A' % (sf(F8), sf(mY8 * g - F8)),
      r'Y is at rest: force of stand $=0.0800\times9.81-%s$ \quad 1M\\ $=%s$ N, upwards \quad 1A' % (sf(F8), sf(mY8 * g - F8)), '1M+1A')],
   fig_zh=magnet_balance_fig('zh', '145.0'), fig_en=magnet_balance_fig('en', '145.0'), cap_zh='圖 1', cap_en='Figure 1')

aA10, aB10 = 30 / 60, 30 / 40
tm10 = math.sqrt(2 * 10 / (aA10 + aB10))
dA10 = 0.5 * aA10 * tm10 ** 2
SQ(3, 'n3', r'學生 A（連滑板 60 kg）和學生 B（連滑板 40 kg）靜止地站在光滑的水平地面上，相距 10 m，由一條輕繩連接，如圖 1 所示。A 以恆定的 30 N 力拉繩，B 只是握住繩子。不計摩擦力。',
   r'Student A (60 kg with skateboard) and student B (40 kg with skateboard) stand at rest on a smooth horizontal floor, 10 m apart, connected by a light rope, as shown in Figure 1. A pulls the rope with a constant force of 30 N while B just holds on. Neglect friction.',
   [P(1, 2, r'繩對 B 的拉力是多少？', r'What is the pull of the rope on B?', r'30 N（指向 A） \quad 1', r'30 N (towards A) \quad 1', '1'),
    P(2, 3, r'求 A 和 B 的加速度。', r'Find the accelerations of A and B.',
      r'$a_A=\dfrac{30}{60}=%s$ m s$^{-2}$（向右） \quad 1A\\ $a_B=\dfrac{30}{40}=%s$ m s$^{-2}$（向左） \quad 1A' % (sf(aA10, 2), sf(aB10, 2)),
      r'$a_A=\dfrac{30}{60}=%s$ m s$^{-2}$ (to the right) \quad 1A\\ $a_B=\dfrac{30}{40}=%s$ m s$^{-2}$ (to the left) \quad 1A' % (sf(aA10, 2), sf(aB10, 2)), '1A+1A'),
    P(3, 4, r'兩人在何處相遇？以 A 的起點計算。', r'Where do they meet? Give the distance from A’s starting position.',
      r'兩人同時由靜止開始，位移 $s=\dfrac{1}{2}at^{2}$ 與加速度成正比 \quad 1M\\ $s_A:s_B=0.50:0.75=2:3$，$s_A+s_B=10$ \quad 1M\\ $s_A=%s$ m（距 A 的起點） \quad 1A' % sf(dA10, 2),
      r'Both start from rest at the same time, so $s=\dfrac{1}{2}at^{2}$ is proportional to $a$ \quad 1M\\ $s_A:s_B=0.50:0.75=2:3$ and $s_A+s_B=10$ \quad 1M\\ $s_A=%s$ m (from A’s starting position) \quad 1A' % sf(dA10, 2), '1M+1M+1A')],
   **figs(skate_fig))

SQ(2, 'n3', r'圖 1 顯示一名獨木舟手用槳划水，使獨木舟向前移動。',
   r'Figure 1 shows a canoeist paddling so that the canoe moves forwards.',
   [P(1, 2, r'槳對水施力的方向是向前還是向後？', r'Is the force of the paddle on the water forwards or backwards?', r'向後 \quad 1', r'Backwards \quad 1', '1'),
    P(2, 3, r'寫出使獨木舟向前移動的力，並說明它與 (a) 中的力的關係。', r'Name the force that moves the canoe forwards and state its relation to the force in (a).',
      r'水對槳（及獨木舟）向前的推力。 \quad 1\\ 它是 (a) 中的力的反作用力，兩者大小相等、方向相反。 \quad 1',
      r'The forward push of the water on the paddle (and canoe). \quad 1\\ It is the reaction to the force in (a): equal in magnitude and opposite in direction. \quad 1', '1+1'),
    P(1, 2, r'獨木舟手要令獨木舟後退，應怎樣划槳？', r'How should the canoeist paddle to make the canoe move backwards?',
      r'把槳向前推水（水便向後推槳）。 \quad 1', r'Push the water forwards with the paddle (so the water pushes the paddle backwards). \quad 1', '1')],
   **figs(kayak_fig))

ma12, ms12, Fp12, tp12 = 90, 4.5e5, 180, 0.60
va12 = Fp12 / ma12 * tp12
vs12 = Fp12 / ms12 * tp12
SQ(2, 'n3', r'一名太空人（連太空衣質量 90 kg）在太空站外，用手推太空站的外殼，推力為 180 N，維持 0.60 s。太空站的質量為 $4.5\times10^{5}$ kg。推之前兩者相對靜止。',
   r'An astronaut (90 kg including spacesuit) outside a space station pushes on the hull of the station with a force of 180 N for 0.60 s. The mass of the station is $4.5\times10^{5}$ kg. Before the push they are at rest relative to each other.',
   [P(1, 2, r'太空站對太空人的力是多少？', r'What is the force of the station on the astronaut?', r'180 N，方向與太空人推太空站的力相反 \quad 1', r'180 N, opposite to the push of the astronaut on the station \quad 1', '1'),
    P(3, 4, r'求推完後太空人和太空站（相對原來位置）各自獲得的速率。', r'Find the speed gained by the astronaut and by the station after the push.',
      r'$a=\dfrac{F}{m}$，$v=at$ \quad 1M\\ 太空人：$v=\dfrac{180}{90}\times0.60=%s$ m s$^{-1}$ \quad 1A\\ 太空站：$v=\dfrac{180}{4.5\times10^{5}}\times0.60=%s$ m s$^{-1}$ \quad 1A' % (sf(va12, 2), sci(vs12, 2)),
      r'$a=\dfrac{F}{m}$, $v=at$ \quad 1M\\ Astronaut: $v=\dfrac{180}{90}\times0.60=%s$ m s$^{-1}$ \quad 1A\\ Station: $v=\dfrac{180}{4.5\times10^{5}}\times0.60=%s$ m s$^{-1}$ \quad 1A' % (sf(va12, 2), sci(vs12, 2)), '1M+1A+1A'),
    P(1, 2, r'推完後，太空人會怎樣運動？', r'How does the astronaut move after the push?',
      r'以 %s m s$^{-1}$ 作勻速直線運動，離開太空站。 \quad 1' % sf(va12, 2), r'He moves away from the station at a constant %s m s$^{-1}$ in a straight line. \quad 1' % sf(va12, 2), '1')])

SQ(1, 'n3', r'下表列出四對力。',
   r'The table below lists four pairs of forces.',
   [P(4, 4, r'判斷每一對力是否一對作用力與反作用力（寫「是」或「否」）。', r'For each pair, state whether it is an action–reaction pair (write “yes” or “no”).',
      r'(1) 是 \quad 1\\ (2) 否 \quad 1\\ (3) 是 \quad 1\\ (4) 否 \quad 1', r'(1) yes \quad 1\\ (2) no \quad 1\\ (3) yes \quad 1\\ (4) no \quad 1', '1+1+1+1'),
    P(1, 2, r'就第 (2) 對解釋你的答案。', r'Explain your answer for pair (2).',
      r'兩力都作用在同一物體（書包）上，而且種類不同。 \quad 1', r'Both forces act on the same object (the schoolbag) and they are of different types. \quad 1', '1')],
   fig_zh=tab([[r'\textbf{}', r'\textbf{力甲}', r'\textbf{力乙}'], ['(1)', '腳向後推地面的力', '地面向前推腳的力'], ['(2)', '書包的重量', '掛鈎向上拉書包的力'],
               ['(3)', '地球拉月球的引力', '月球拉地球的引力'], ['(4)', '馬拉車的力', '地面對車的摩擦力']], '|c|l|l|'),
   fig_en=tab([[r'\textbf{}', r'\textbf{Force I}', r'\textbf{Force II}'], ['(1)', 'backward push of a foot on the ground', 'forward push of the ground on the foot'], ['(2)', 'weight of a schoolbag', 'upward pull of a hook on the schoolbag'],
               ['(3)', 'pull of the Earth on the Moon', 'pull of the Moon on the Earth'], ['(4)', 'pull of a horse on a cart', 'friction of the ground on the cart']], '|c|l|l|'))

mA14, mB14 = 1.0, 3.0
SQ(3, 'n3', r'木塊 A（1.0 kg）放在木塊 B（3.0 kg）上，B 放在水平桌面上，兩者靜止，如圖 1 所示。（$g=9.81$ m s$^{-2}$）',
   r'Block A (1.0 kg) rests on block B (3.0 kg), which rests on a horizontal table. Both are at rest, as shown in Figure 1. ($g=9.81$ m s$^{-2}$)',
   [P(3, 4, r'寫出作用於 B 的三個力及其大小和方向。', r'Name the three forces acting on B and state their magnitudes and directions.',
      r'B 的重量：$3.0\times9.81=%s$ N，向下 \quad 1\\ A 對 B 的推力：$1.0\times9.81=%s$ N，向下 \quad 1\\ 桌面對 B 的正向反作用力：%s N，向上 \quad 1' % (sf(mB14 * g), sf(mA14 * g), sf((mA14 + mB14) * g)),
      r'Weight of B: $3.0\times9.81=%s$ N, downwards \quad 1\\ push of A on B: $1.0\times9.81=%s$ N, downwards \quad 1\\ normal force of the table on B: %s N, upwards \quad 1' % (sf(mB14 * g), sf(mA14 * g), sf((mA14 + mB14) * g)), '1+1+1'),
    P(1, 2, r'A 的重量的反作用力是甚麼？', r'What is the reaction to the weight of A?',
      r'A 對地球向上的引力。 \quad 1', r'The upward gravitational pull of A on the Earth. \quad 1', '1'),
    P(1, 2, r'一名學生說：「A 對 B 的推力就是 A 的重量。」指出這說法的錯誤。', r'A student says, “The push of A on B is the weight of A.” Point out the mistake.',
      r'兩者大小相等，但 A 的重量是地球對 A 的引力（作用在 A 上），A 對 B 的推力是接觸力（作用在 B 上），是兩個不同的力。 \quad 1',
      r'They are equal in size, but the weight of A is the Earth’s gravitational pull on A (acting on A), whereas the push of A on B is a contact force acting on B; they are different forces. \quad 1', '1')],
   **figs(stack_fig))

md15 = 1.5
SQ(2, 'n3', r'一架質量 1.5 kg 的航拍機在空中懸停，旋翼把空氣向下推，如圖 1 所示。（$g=9.81$ m s$^{-2}$）',
   r'A drone of mass 1.5 kg hovers in the air. Its rotors push air downwards, as shown in Figure 1. ($g=9.81$ m s$^{-2}$)',
   [P(2, 3, r'用牛頓第三定律解釋旋翼怎樣令航拍機得到向上的力。', r'Use Newton’s third law to explain how the rotors give the drone an upward force.',
      r'旋翼對空氣施加向下的力， \quad 1\\ 空氣對旋翼（航拍機）施加大小相等、向上的反作用力。 \quad 1',
      r'The rotors exert a downward force on the air; \quad 1\\ the air exerts an equal upward reaction force on the rotors (drone). \quad 1', '1+1'),
    P(2, 3, r'求懸停時空氣對航拍機的力。', r'Find the force of the air on the drone when it hovers.',
      r'懸停時合力為零 \quad 1M\\ $F=1.5\times9.81=%s$ N，向上 \quad 1A' % sf(md15 * g),
      r'Net force is zero when hovering \quad 1M\\ $F=1.5\times9.81=%s$ N, upwards \quad 1A' % sf(md15 * g), '1M+1A'),
    P(1, 2, r'若要航拍機由懸停開始向上加速，旋翼對空氣的力應怎樣改變？', r'For the drone to start accelerating upwards from hovering, how should the force of the rotors on the air change?',
      r'增大（大於 %s N）。 \quad 1' % sf(md15 * g), r'It should increase (to more than %s N). \quad 1' % sf(md15 * g), '1')],
   **figs(drone_fig))

mp7, mb7 = 60, 5.0
SQ(2, 'n3', r'一名 60 kg 的學生站在水平地面上，手提一個 5.0 kg 的袋，兩者保持靜止。（$g=9.81$ m s$^{-2}$）',
   r'A 60 kg student stands on horizontal ground holding a 5.0 kg bag. Both are at rest. ($g=9.81$ m s$^{-2}$)',
   [P(1, 2, r'袋對學生的手施加的力是多少？', r'What force does the bag exert on the student’s hand?',
      r'$5.0\times9.81=%s$ N，向下 \quad 1' % sf(mb7 * g), r'$5.0\times9.81=%s$ N, downwards \quad 1' % sf(mb7 * g), '1'),
    P(2, 3, r'求地面對學生的正向反作用力。', r'Find the normal force of the ground on the student.',
      r'學生受重量、袋向下的拉力及地面的力，三者平衡 \quad 1M\\ $N=(60+5.0)\times9.81=%s$ N \quad 1A' % sf((mp7 + mb7) * g),
      r'The student’s weight and the bag’s downward pull are balanced by the ground’s force \quad 1M\\ $N=(60+5.0)\times9.81=%s$ N \quad 1A' % sf((mp7 + mb7) * g), '1M+1A'),
    P(1, 2, r'寫出 (b) 中的力的反作用力。', r'State the reaction to the force in (b).',
      r'學生向下壓地面的力（%s N，向下，作用在地面上）。 \quad 1' % sf((mp7 + mb7) * g), r'The downward push of the student on the ground (%s N, downwards, acting on the ground). \quad 1' % sf((mp7 + mb7) * g), '1')])

SQ(2, 'n3', r'一輛汽車停在結了冰的水平路面上，司機踏油門，但車輪只在原地空轉，汽車不能前進。',
   r'A car is stuck on a level icy road. When the driver presses the accelerator, the wheels just spin and the car cannot move forwards.',
   [P(2, 3, r'在正常路面上，用牛頓第三定律解釋汽車怎樣得到向前的力。', r'On a normal road, use Newton’s third law to explain how the car gets a forward force.',
      r'轉動的車輪（輪胎）對路面施加向後的摩擦力， \quad 1\\ 路面對輪胎施加大小相等、向前的摩擦力，推動汽車前進。 \quad 1',
      r'The turning tyres exert a backward frictional force on the road; \quad 1\\ the road exerts an equal forward frictional force on the tyres, driving the car forwards. \quad 1', '1+1'),
    P(1, 2, r'解釋為何在冰面上汽車不能前進。', r'Explain why the car cannot move forward on ice.',
      r'冰面很滑，輪胎不能對冰面施加足夠的向後摩擦力，所以冰面對輪胎的向前反作用力亦很小。 \quad 1', r'Ice is very slippery, so the tyres cannot exert enough backward friction on it, and the forward reaction of the ice on the tyres is also very small. \quad 1', '1'),
    P(1, 2, r'在車輪前撒上沙粒有甚麼作用？', r'What is the effect of spreading sand in front of the wheels?',
      r'增加輪胎與地面之間的摩擦力，使地面能對輪胎施加較大的向前力。 \quad 1', r'It increases the friction between the tyres and the ground, so the ground can exert a larger forward force on the tyres. \quad 1', '1')])


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('n1', 'MC'): 25, ('n1', 'SQ'): 15, ('n1', 'S'): 10,
                           ('n3', 'MC'): 25, ('n3', 'SQ'): 15, ('n3', 'S'): 10}), cnt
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
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    # 數值重算
    assert abs(t9 - 2.3484) < 1e-3
    assert abs(3.0 * t9 - 0.5 * g * t9 ** 2 + 20.0) < 1e-9
    assert abs(0.5 * a13 * t13 ** 2 - 3.0) < 1e-9 and t13 < ts13
    assert abs(dA10 - 4.0) < 1e-9
    assert abs(F8 - 0.24525) < 1e-9
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs_n = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs_n, sq_with_fig=sqf)


if __name__ == '__main__':
    try:
        print(_selfcheck())
    except AssertionError as e:
        print("FAIL", e)
else:
    _selfcheck()
