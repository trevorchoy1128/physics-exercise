# D5 新題：線圈與螺線管（批次 D5-b3）
# 重點：螺線管 N 極判斷、B = μ0NI/l 計算、電磁鐵應用
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'coil': {'zh': '線圈與螺線管', 'en': 'Coils and solenoids'}}
T = 'coil'
MU0 = 4 * math.pi * 1e-7


# ---------------- 數字格式 ----------------
def _q(x, d):
    return Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
    if x == 0:
        return '0'
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    d = n - 1 - e
    v = _q(x, d)
    if abs(v) >= Decimal(10) ** (e + 1):
        d -= 1
        v = _q(x, d)
    return '%.*f' % (max(d, 0), v)


def sci(x, n=3):
    """科學記數法（數學模式內容，不含 $）。"""
    e = math.floor(math.log10(abs(float('%.12g' % x))))
    m = x / 10 ** e
    s = sf(m, n)
    if float(s) >= 10:
        e += 1
        s = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (s, e)


def S(x, unit='', n=3):
    """科學記數法（已加 $）。"""
    return '$' + sci(x, n) + '$' + (' ' + unit if unit else '')


def mT(x, n=3):
    return sf(x * 1e3, n) + ' mT'


MUZ = r'（$\mu_0 = 4\pi\times10^{-7}$ T m A$^{-1}$）'
MUE = r' ($\mu_0 = 4\pi\times10^{-7}$ T m A$^{-1}$)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.4mm]}'

DIR = {'R': ('向右', 'to the right'), 'L': ('向左', 'to the left'), 'U': ('向上', 'upwards'),
       'D': ('向下', 'downwards'), 'O': ('出紙', 'out of the paper'), 'I': ('入紙', 'into the paper')}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def odot(x, y, r=0.17):
    return r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.2f); \fill (%.3f,%.3f) circle (0.045);' % (x, y, r, x, y)


def otimes(x, y, r=0.17):
    d = r * 0.7071
    return (r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.2f);' % (x, y, r) +
            r'\draw (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - d, y - d, x + d, y + d, x - d, y + d, x + d, y - d))


def sym(s, x, y, r=0.17):
    return odot(x, y, r) if s == 'o' else otimes(x, y, r)


def dot(x, y, lab=None, anc='south west'):
    s = r'\fill (%.3f,%.3f) circle (1.7pt);' % (x, y)
    if lab:
        s += r'\node[anchor=%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc, x, y, lab)
    return s


def mid_arrow(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def sol_sign(wind, cur):
    """螺線管管內磁場方向：+1 向右（右端 N），-1 向左。
    wind 'a'：前面的線段由上到下（x 增加）；'b'：由下到上。cur 'R'：電流由左引線進入。"""
    return (1 if wind == 'a' else -1) * (1 if cur == 'R' else -1)


def sol(x0=0.0, n=6, p=0.55, r=0.6, wind='a', cur='R', ends=('X', 'Y'), core=False, bat=None,
        arrows=True, lead=0.9, ilab=True, core_ext=0.35, endpad=0.45):
    """側視螺線管（只回傳 TikZ 內容）。bat：'L+' 正極接左引線、'R+' 正極接右引線（會覆蓋 cur）。"""
    if bat:
        cur = 'R' if bat == 'L+' else 'L'
    xe = x0 + n * p
    b = ''
    if core:
        b += r'\fill[black!18] (%.3f,-0.36) rectangle (%.3f,0.36); \draw (%.3f,-0.36) rectangle (%.3f,0.36);' % (
            x0 - core_ext, xe + core_ext, x0 - core_ext, xe + core_ext)
    pts = [(x0 + k * p / 2, -r if k % 2 == 0 else r) for k in range(2 * n + 1)]
    front, back = [], []
    for k in range(2 * n):
        seg = (pts[k], pts[k + 1])
        up = pts[k][1] < pts[k + 1][1]
        is_front = (wind == 'b') == up
        (front if is_front else back).append(seg)
    for (a1, a2) in back:
        b += r'\draw[dashed,line width=0.5pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (a1 + a2)
    for (a1, a2) in front:
        b += r'\draw[line width=1.1pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (a1 + a2)
    yb = -r - lead
    if arrows and not bat:
        if cur == 'R':
            b += mid_arrow(x0, yb, x0, -r, 'line width=1.1pt') + mid_arrow(xe, -r, xe, yb, 'line width=1.1pt')
        else:
            b += mid_arrow(x0, -r, x0, yb, 'line width=1.1pt') + mid_arrow(xe, yb, xe, -r, 'line width=1.1pt')
        if ilab:
            b += r'\node[left,inner sep=3pt] at (%.3f,%.3f) {$I$};' % (x0, (yb - r) / 2)
    else:
        b += r'\draw[line width=1.1pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, -r, x0, yb, xe, -r, xe, yb)
    if bat:
        m = (x0 + xe) / 2
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, yb, m - 0.08, yb, m + 0.08, yb, xe, yb)
        xl, xs_ = (m - 0.08, m + 0.08) if bat == 'L+' else (m + 0.08, m - 0.08)
        b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f); \draw[line width=2.2pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (
            xl, yb - 0.38, xl, yb + 0.38, xs_, yb - 0.19, xs_, yb + 0.19)
        pl, mi = (m - 0.32, m + 0.32) if bat == 'L+' else (m + 0.32, m - 0.32)
        b += r'\node at (%.3f,%.3f) {$+$}; \node at (%.3f,%.3f) {$-$};' % (pl, yb + 0.4, mi, yb + 0.4)
    if ends:
        ex = core_ext if core else 0
        b += r'\node at (%.3f,0) {%s}; \node at (%.3f,0) {%s};' % (x0 - ex - endpad, ends[0], xe + ex + endpad, ends[1])
    return b


def F_sol(L, **k):
    return PIC + sol(**k) + END


def F_sol_pts(L, pts=(), **k):
    b = sol(**k)
    for lab, x, y, anc in pts:
        b += dot(x, y, lab, anc)
    return PIC + b + END


def F_two_sol(L, w1, c1, w2, c2, labs=('P', 'Q', 'R', 'S')):
    b = sol(0, 5, 0.5, 0.55, w1, c1, ends=None, ilab=False)
    b += sol(4.2, 5, 0.5, 0.55, w2, c2, ends=None, ilab=False)
    b += r'\node at (-0.4,0) {%s}; \node at (2.9,0) {%s}; \node at (3.8,0) {%s}; \node at (7.1,0) {%s};' % labs
    return PIC + b + END


def F_end(L, sense='cw', end='P'):
    zh = L == 'zh'
    b = r'\draw[line width=1.1pt] (0,0) circle (0.95);'
    # 箭咀：順時針 = 頂部向右
    if sense == 'cw':
        b += r'\draw[line width=1.1pt,%s] (-0.25,0.917) -- (0.05,0.948);' % AR
        b += r'\draw[line width=1.1pt,%s] (0.25,-0.917) -- (-0.05,-0.948);' % AR
    else:
        b += r'\draw[line width=1.1pt,%s] (0.25,0.917) -- (-0.05,0.948);' % AR
        b += r'\draw[line width=1.1pt,%s] (-0.25,-0.917) -- (0.05,-0.948);' % AR
    b += r'\node[below=3pt] at (0,-1.0) {%s};' % (('由 %s 端觀看' % end) if zh else ('viewed from end %s' % end))
    return PIC + b + END


def field2d(wires, q):
    """wires: [(x, y, s)]，s = +1 出紙、-1 入紙。回傳 (Bx, By)（比例）。"""
    bx = by = 0.0
    for x, y, s in wires:
        dx, dy = q[0] - x, q[1] - y
        r2 = dx * dx + dy * dy
        bx += s * (-dy) / r2
        by += s * dx / r2
    return bx, by


def dir2d(v):
    bx, by = v
    if abs(bx) > abs(by):
        return 'R' if bx > 0 else 'L'
    return 'U' if by > 0 else 'D'


def xsec_wires(top, n=6, h=0.75, p=0.55):
    s = 1 if top == 'o' else -1
    return [(i * p, h, s) for i in range(n)] + [(i * p, -h, -s) for i in range(n)]


def F_xsec(L, top='x', n=6, pts=(), ends=None, h=0.75, p=0.55):
    b = r'\draw[dashed,gray] (-0.4,%.2f) -- (%.2f,%.2f) (-0.4,%.2f) -- (%.2f,%.2f);' % (h, (n - 1) * p + 0.4, h, -h, (n - 1) * p + 0.4, -h)
    bot = 'o' if top == 'x' else 'x'
    for i in range(n):
        b += sym(top, i * p, h) + sym(bot, i * p, -h)
    for lab, x, y, anc in pts:
        b += dot(x, y, lab, anc)
    if ends:
        b += r'\node at (-0.75,0) {%s}; \node at (%.2f,0) {%s};' % (ends[0], (n - 1) * p + 0.75, ends[1])
    return PIC + b + END


def F_flat(L, sense='acw', pts=(('O', 0, 0, 'south west'),)):
    """平放紙面上的圓形線圈，由上方看。sense 'acw' 逆時針。"""
    b = r'\draw[line width=1.1pt] (-0.12,-1.1) arc[start angle=-96,end angle=-444,radius=1.1];'
    b += r'\draw[line width=1.1pt] (-0.12,-1.094) -- (-0.18,-1.9) (0.12,-1.094) -- (0.18,-1.9);'
    # 圓弧由左下 (-96°) 順時針繞到右下 (-84°)：電流由左引線進入 = 順時針
    if sense == 'acw':
        b += r'\draw[line width=1.1pt,%s] (0.25,1.071) -- (-0.05,1.099);' % AR
        b += mid_arrow(0.18, -1.9, 0.12, -1.1, 'line width=1.1pt')
    else:
        b += r'\draw[line width=1.1pt,%s] (-0.25,1.071) -- (0.05,1.099);' % AR
        b += mid_arrow(-0.18, -1.9, -0.12, -1.1, 'line width=1.1pt')
    b += r'\node[right,inner sep=3pt] at (0.2,-1.6) {$I$};'
    for lab, x, y, anc in pts:
        b += dot(x, y, lab, anc)
    return PIC + b + END


def F_ring_xsec(L, left='o', pts=()):
    """圓形線圈的截面（線圈平面垂直於紙面）。"""
    b = r'\draw[dashed,gray] (-1.2,0) -- (1.2,0);'
    b += sym(left, -1.2, 0, 0.2) + sym('x' if left == 'o' else 'o', 1.2, 0, 0.2)
    for lab, x, y, anc in pts:
        b += dot(x, y, lab, anc)
    return PIC + b + END


def vsol(L, wind='a', cur='R', core=True, n=5, labs=('P', 'Q'), clips=False, plate=False, extra=''):
    """豎直螺線管（由側視螺線管順時針轉 90°：原右端變下端）。"""
    zh = L == 'zh'
    b = r'\begin{scope}[rotate=-90]' + sol(0, n, 0.5, 0.55, wind, cur, ends=None, core=core, ilab=False) + r'\end{scope}'
    ext = 0.35 if core else 0
    xe = n * 0.5
    b += r'\node at (0,%.2f) {%s}; \node[right] at (0.4,%.2f) {%s};' % (ext + 0.35, labs[0], -xe - ext + 0.15, labs[1]) if labs else ''
    if clips:
        for i, (dx, dy, a) in enumerate([(-0.25, -0.45, 10), (0.2, -0.5, -15), (-0.05, -0.95, 5)]):
            b += (r'\begin{scope}[shift={(%.2f,%.2f)},rotate=%d]\draw[line width=0.6pt,rounded corners=1.5pt] (-0.08,0.22) -- (-0.08,-0.22) -- (0.08,-0.22) -- (0.08,0.16) -- (-0.03,0.16) -- (-0.03,-0.12);\end{scope}'
                  % (dx, -xe - ext + dy, a))
    if plate:
        b += r'\fill[black!35] (-1.2,%.2f) rectangle (1.2,%.2f); \draw (-1.2,%.2f) rectangle (1.2,%.2f);' % (
            -xe - ext - 0.55, -xe - ext - 0.8, -xe - ext - 0.55, -xe - ext - 0.8)
        b += r'\node[right] at (1.25,%.2f) {%s};' % (-xe - ext - 0.67, '鋼板' if zh else 'steel plate')
    return PIC + b + extra + END


def F_relay(L, kind='relay'):
    """繼電器／斷路器簡圖。"""
    zh = L == 'zh'
    t = {'core': ('軟鐵芯', 'soft-iron core'), 'arm': ('銜鐵（軟鐵）', 'armature (soft iron)'), 'spr': ('彈簧', 'spring'),
         'ct': ('觸點', 'contacts'), 'piv': ('支點', 'pivot'), 'coil': ('線圈', 'coil'),
         'cc': ('接控制電路', 'to control circuit'), 'mc': ('接電動機電路', 'to motor circuit'),
         'in': ('電流流入', 'current in'), 'out': ('電流流出', 'current out')}
    g = lambda k: t[k][0 if zh else 1]
    b = r'\fill[black!18] (-0.3,0) rectangle (0.3,2.0); \draw (-0.3,0) rectangle (0.3,2.0);'
    for i in range(6):
        y = 0.25 + i * 0.28
        b += r'\draw[line width=1.0pt] (-0.42,%.2f) -- (0.42,%.2f);' % (y, y + 0.14)
    b += r'\draw[line width=1.0pt] (-0.42,0.25) -- (-0.42,-0.4) -- (-1.4,-0.4); \draw[line width=1.0pt] (0.42,1.79) -- (0.7,1.79) -- (0.7,-0.6) -- (-1.4,-0.6);'
    b += r'\node[left] at (-1.4,-0.5) {%s};' % (g('cc') if kind == 'relay' else '')
    b += r'\draw (-0.3,1.0) -- (-1.3,1.0); \node[left] at (-1.3,1.0) {%s};' % g('core')
    # 銜鐵
    b += r'\fill[black!35] (-1.0,2.25) rectangle (2.6,2.45); \draw (-1.0,2.25) rectangle (2.6,2.45);'
    b += r'\draw (-1.2,2.0) -- (-0.8,2.0) -- (-1.0,2.25) -- cycle; \node[below] at (-1.0,2.0) {%s};' % g('piv')
    b += r'\node[above] at (0.15,2.45) {%s};' % g('arm')
    # 彈簧：由銜鐵右端向上
    b += r'\draw[decorate,decoration={coil,aspect=0.5,segment length=2.5pt,amplitude=3pt}] (2.0,2.45) -- (2.0,3.3); \draw[line width=1.2pt] (1.6,3.3) -- (2.4,3.3);'
    b += r'\node[right] at (2.15,2.95) {%s};' % g('spr')
    # 觸點
    b += r'\fill (2.45,2.25) rectangle (2.6,2.15); \fill (2.45,1.75) rectangle (2.6,1.65);'
    b += r'\draw (2.52,1.65) -- (2.52,1.2) -- (3.4,1.2); \draw (2.6,2.35) -- (3.4,2.35);'
    b += r'\node[left] at (2.42,1.72) {%s};' % g('ct')
    b += r'\node[right,align=left] at (3.45,1.78) {%s};' % (g('mc') if kind == 'relay' else '')
    return PIC + b + END


def F_graph(L, pts, slope, icpt, xmax, ymax, xs, ys, xl, yl, xf='%.1f', yf='%.1f'):
    """方格圖：pts 數據點，最佳擬合直線 y = slope x + icpt。xs, ys：每大格數值。"""
    nx, ny = int(round(xmax / xs)), int(round(ymax / ys))
    u = 0.75
    b = r'\draw[black!25,line width=0.3pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (u / 2, nx * u, ny * u)
    b += r'\draw[black!55,line width=0.5pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (u, nx * u, ny * u)
    b += r'\draw[thick,->] (0,0) -- (%.3f,0) node[right] {%s}; \draw[thick,->] (0,0) -- (0,%.3f) node[above] {%s};' % (
        nx * u + 0.4, xl, ny * u + 0.4, yl)
    for i in range(nx + 1):
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * u, (xf % (i * xs)) if i else '0')
    for j in range(1, ny + 1):
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * u, yf % (j * ys))
    for x, y in pts:
        X, Y = x / xs * u, y / ys * u
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (X - 0.09, Y - 0.09, X + 0.09, Y + 0.09, X - 0.09, Y + 0.09, X + 0.09, Y - 0.09)
    x2 = xmax
    b += r'\draw[thick] (0,%.3f) -- (%.3f,%.3f);' % (icpt / ys * u, x2 / xs * u, (slope * x2 + icpt) / ys * u)
    return PIC + b + END


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


# ---------------- 題目 helper ----------------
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


def stmc(diff, zh, en, s_zh, s_en, ans, wrong, letter, why_zh, why_en, **kw):
    zh = zh + r'\\' + r'\\'.join('(%d) %s' % (i + 1, x) for i, x in enumerate(s_zh))
    en = en + r'\\' + r'\\'.join('(%d) %s' % (i + 1, x) for i, x in enumerate(s_en))
    return mc(diff, zh, en, st(ans), [st(w) for w in wrong], letter, why_zh, why_en, **kw)


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def pole(sign, end):
    """sign：管內磁場方向（+1 向右）；end 'L'/'R' → 'N'/'S'。"""
    return ('N' if sign > 0 else 'S') if end == 'R' else ('S' if sign > 0 else 'N')


# =====================================================================
# MC（50 題）
# =====================================================================
def pol(x, y, a='X', b='Y'):
    return ('%s 端：%s 極；%s 端：%s 極' % (a, x, b, y), '%s: %s-pole; %s: %s-pole' % (a, x, b, y))


def pol4(cx, cy, a='X', b='Y'):
    o = 'S' if cx == 'N' else 'N'
    return pol(cx, cy, a, b), [pol(x, y, a, b) for x, y in [(o, cx), (cx, cx), (o, o)] if (x, y) != (cx, cy)][:3]


# MC1
sg = sol_sign('a', 'L')
cx, cy = pole(sg, 'L'), pole(sg, 'R')
assert (cx, cy) == ('N', 'S')
c, w = pol4(cx, cy)
mc(1, r'圖示一個載電流的螺線管，箭咀表示引線中電流的方向，虛線表示線圈在螺線管後方的部分。下列哪一項正確指出 X 端和 Y 端的極性？',
   r'The figure shows a current-carrying solenoid. The arrows show the direction of the current in the leads and the dashed lines show the parts of the coil behind the solenoid. Which of the following correctly gives the polarities of ends X and Y?',
   c, w, 'A',
   r'電流由 Y 端的引線流入。看前面（實線）的線段：電流由下向上流。由 X 端觀看，電流沿逆時針方向，所以 X 端是 N 極、Y 端是 S 極。螺線管兩端必定是一 N 一 S，兩端同極的選項不可能。',
   r'The current enters through the lead at end Y. On the front (solid) segments the current flows upwards. Viewed from end X the current is anticlockwise, so X is an N-pole and Y is an S-pole. The two ends of a solenoid are always opposite poles, so options with two like poles are impossible.',
   **figs(F_sol, wind='a', cur='L'))

# MC2
mc(1, r'由一個螺線管的 P 端觀看，線圈中的電流沿順時針方向（如圖）。下列哪一項正確？',
   r'Viewed from end P of a solenoid, the current in the coil flows clockwise, as shown. Which of the following is correct?',
   ('P 端是 S 極；螺線管內的磁場指離 P 端', 'P is an S-pole; the field inside the solenoid points away from P'),
   [('P 端是 S 極；螺線管內的磁場指向 P 端', 'P is an S-pole; the field inside the solenoid points towards P'),
    ('P 端是 N 極；螺線管內的磁場指離 P 端', 'P is an N-pole; the field inside the solenoid points away from P'),
    ('P 端是 N 極；螺線管內的磁場指向 P 端', 'P is an N-pole; the field inside the solenoid points towards P')], 'B',
   r'由某端觀看電流順時針，該端是 S 極。螺線管內的磁場由 S 極指向 N 極，所以管內磁場指離 P 端（指向另一端）。',
   r'If the current looks clockwise from an end, that end is an S-pole. Inside the solenoid the field goes from the S-pole to the N-pole, so it points away from P.',
   **figs(F_end, 'cw', 'P'))

# MC3
mc(1, r'以下哪一項最能描述一個載穩定電流的長螺線管內（遠離兩端）的磁場？',
   r'Which of the following best describes the magnetic field inside a long solenoid carrying a steady current (far from the ends)?',
   ('磁場線互相平行而且間距相等，磁場大致均勻', 'The field lines are parallel and evenly spaced, so the field is nearly uniform'),
   [('磁場為零，因為各匝產生的磁場互相抵消', 'The field is zero because the fields of the turns cancel'),
    ('磁場在軸上最弱，越近導線越強', 'The field is weakest on the axis and gets stronger closer to the wire'),
    ('磁場線是以軸為中心的同心圓', 'The field lines are concentric circles centred on the axis')], 'C',
   r'長螺線管內的磁場強而均勻，磁場線平行而且等距，方向沿軸。同心圓是長直導線的磁場圖樣。',
   r'Inside a long solenoid the field is strong and uniform: the field lines are parallel, evenly spaced and along the axis. Concentric circles are the pattern of a long straight wire.')

# MC4
mc(1, r'在螺線管內放入一條軟鐵芯，主要作用是',
   r'The main purpose of putting a soft-iron core inside a solenoid is to',
   ('大大增強磁場', 'greatly increase the magnetic field'),
   [('減少線圈中的電流', 'reduce the current in the coil'),
    ('令磁場的方向反轉', 'reverse the direction of the magnetic field'),
    ('防止線圈發熱', 'stop the coil from heating up')], 'D',
   r'軟鐵芯被螺線管的磁場磁化，它本身的磁場與螺線管的磁場同向，所以總磁場大大增強。鐵芯不會改變電流，也不會令磁場反轉。',
   r'The soft-iron core is magnetised by the field of the solenoid and its own field is in the same direction, so the total field is much stronger. The core does not change the current or reverse the field.')

# MC5
mc(1, r'廢鐵場起重機的電磁鐵用軟鐵而不用鋼作鐵芯，主要原因是',
   r'The electromagnet of a scrap-yard crane uses a soft-iron core instead of a steel core. The main reason is that',
   ('切斷電流後，軟鐵差不多立即失去磁性，廢鐵便會掉下', 'soft iron loses its magnetism almost at once when the current is switched off, so the scrap drops'),
   [('鋼不能被磁化', 'steel cannot be magnetised'),
    ('軟鐵的導電性能比鋼好', 'soft iron conducts electricity better than steel'),
    ('軟鐵比鋼輕得多', 'soft iron is much lighter than steel')], 'A',
   r'軟鐵容易磁化也容易退磁；鋼被磁化後會保留磁性（成為永久磁鐵），切斷電流後廢鐵仍會被吸住。鋼可以被磁化，而鐵芯不是用來導電的。',
   r'Soft iron is easily magnetised and easily demagnetised. Steel keeps its magnetism (it becomes a permanent magnet), so scrap would stay attached after the current is switched off. Steel can be magnetised, and the core is not there to conduct electricity.')

# MC6
mc(1, r'一名學生把絕緣導線繞在一條軟鐵棒上，接到電池製成電磁鐵。下列哪一項改變可以令電磁鐵的磁性增強？',
   r'A student winds insulated wire around a soft-iron rod and connects it to a battery to make an electromagnet. Which of the following changes would make the electromagnet stronger?',
   ('增大線圈中的電流', 'Increase the current in the coil'),
   [('把電池的兩極對調', 'Reverse the terminals of the battery'),
    ('把軟鐵棒換成同樣大小的銅棒', 'Replace the soft-iron rod with a copper rod of the same size'),
    ('用較長的導線把線圈接到電池', 'Use longer leads to connect the coil to the battery')], 'B',
   r'磁場與電流成正比，增大電流可增強磁性。對調電池只會令磁極對調；銅不是磁性物質，沒有增強作用；較長的引線令電阻增加，電流反而減少。',
   r'The field is proportional to the current, so a larger current makes it stronger. Reversing the battery only swaps the poles; copper is not magnetic and does not strengthen the field; longer leads add resistance and reduce the current.')

# MC7
mc(1, r'一個圓形線圈平放在紙面上，載有如圖所示方向的電流 $I$。O 是線圈的中心。電流在 O 點產生的磁場方向是',
   r'A circular coil lies flat on the paper and carries a current $I$ in the direction shown. O is the centre of the coil. The direction of the magnetic field at O produced by the current is',
   DIR['O'], [DIR['I'], DIR['L'], DIR['U']], 'C',
   r'電流沿逆時針方向。用右手：四指沿電流方向彎曲，拇指指出紙面，所以 O 點的磁場出紙。線圈中心的磁場垂直於線圈平面，不會在紙面上指向左或向上。',
   r'The current is anticlockwise. Curl the fingers of the right hand along the current: the thumb points out of the paper, so the field at O is out of the paper. The field at the centre is perpendicular to the plane of the coil, not along the paper.',
   **figs(F_flat, 'acw'))

# MC8
N, l, I = 500, 0.25, 2.0
B = MU0 * N * I / l
mc(1, r'一個長 25 cm 的螺線管有 500 匝，載有 2.0 A 的電流。螺線管內近中央處的磁場是多少？' + MUZ,
   r'A solenoid of length 25 cm has 500 turns and carries a current of 2.0 A. What is the magnetic field near the centre inside the solenoid?' + MUE,
   mT(B), [mT(MU0 * N * I / (2 * math.pi * l)), mT(MU0 * N * I * l), mT(MU0 * N * I / 25)], 'D',
   r'$B=\dfrac{\mu_0 NI}{l}=\dfrac{4\pi\times10^{-7}\times500\times2.0}{0.25}=%s$ T = %s。%s 是誤用長直導線公式多除了 $2\pi$；%s 是把 $l$ 乘上去；%s 是把 $l$ 寫成 25（沒有化為米）。' % (
       sci(B), mT(B), mT(MU0 * N * I / (2 * math.pi * l)), mT(MU0 * N * I * l), mT(MU0 * N * I / 25)),
   r'$B=\dfrac{\mu_0 NI}{l}=\dfrac{4\pi\times10^{-7}\times500\times2.0}{0.25}=%s$ T = %s. %s divides by an extra $2\pi$ (wire formula); %s multiplies by $l$; %s uses $l$ = 25 (not converted to metres).' % (
       sci(B), mT(B), mT(MU0 * N * I / (2 * math.pi * l)), mT(MU0 * N * I * l), mT(MU0 * N * I / 25)))

# MC9
n, Bt = 1200, 3.0e-3
I = Bt / (MU0 * n)
w = [Bt * 2 * math.pi / (MU0 * n), Bt / (2 * math.pi * MU0 * n), 3.0e-4 / (MU0 * n)]
mc(2, r'一個長螺線管每米有 1200 匝。要在管內產生 3.0 mT 的磁場，線圈中的電流應為多少？' + MUZ,
   r'A long solenoid has 1200 turns per metre. What current is needed in the coil to produce a field of 3.0 mT inside it?' + MUE,
   sf(I) + ' A', [sf(x) + ' A' for x in w], 'A',
   r'$I=\dfrac{B}{\mu_0 n}=\dfrac{3.0\times10^{-3}}{4\pi\times10^{-7}\times1200}=%s$ A。%s A 及 %s A 是錯把長直導線公式的 $2\pi$ 乘上或除去；%s A 是把 3.0 mT 錯寫成 $3.0\times10^{-4}$ T。' % (
       sf(I), sf(w[0]), sf(w[1]), sf(w[2])),
   r'$I=\dfrac{B}{\mu_0 n}=\dfrac{3.0\times10^{-3}}{4\pi\times10^{-7}\times1200}=%s$ A. %s A and %s A wrongly bring in the $2\pi$ of the wire formula; %s A takes 3.0 mT as $3.0\times10^{-4}$ T.' % (
       sf(I), sf(w[0]), sf(w[1]), sf(w[2])))

# MC10
r_ = 4 / 2 * 0.75
mc(2, r'螺線管 P 有 $N$ 匝，長度為 $l$，載有電流 $I$，管內的磁場為 $B$。螺線管 Q 有 $4N$ 匝，長度為 $2l$，載有電流 $0.75I$。Q 內的磁場是多少？',
   r'Solenoid P has $N$ turns and length $l$, and carries a current $I$. The field inside it is $B$. Solenoid Q has $4N$ turns and length $2l$, and carries a current $0.75I$. What is the field inside Q?',
   '$%sB$' % sf(r_), ['$%sB$' % sf(4 * 0.75), '$%sB$' % sf(4 / 2 / 0.75), '$%sB$' % sf(4 * 2 * 0.75)], 'B',
   r'$B\propto\dfrac{NI}{l}$，所以 $B_Q=\dfrac{4\times0.75}{2}B=%sB$。$3.00B$ 是漏了長度；$2.67B$ 是把電流比倒轉；$6.00B$ 是把長度乘上去。' % sf(r_),
   r'$B\propto\dfrac{NI}{l}$, so $B_Q=\dfrac{4\times0.75}{2}B=%sB$. $3.00B$ ignores the length; $2.67B$ inverts the current ratio; $6.00B$ multiplies by the length ratio.' % sf(r_))

# MC11
stmc(2, r'一個長螺線管載有穩定電流，每單位長度的匝數不變。以下哪些陳述是正確的？',
     r'A long solenoid carries a steady current, and the number of turns per unit length is fixed. Which of the following statements are correct?',
     ['若改用直徑加倍的螺線管，管內近中央處的磁場不變。', '管內近中央處的磁場大致均勻。', '緊貼螺線管中部外面一點的磁場與管內的磁場一樣強。'],
     ['If a solenoid of twice the diameter is used, the field near the centre inside is unchanged.',
      'The field near the centre inside the solenoid is nearly uniform.',
      'The field at a point just outside the middle of the solenoid is as strong as the field inside.'],
     '12', ['13', '23', '123'], 'A',
     r'$B=\mu_0 nI$ 與直徑無關，(1) 正確；長螺線管內的磁場均勻，(2) 正確；螺線管外的磁場線分散，磁場比管內弱得多，(3) 錯誤。',
     r'$B=\mu_0 nI$ does not depend on the diameter, so (1) is correct. The field inside is uniform, so (2) is correct. Outside the solenoid the field lines spread out and the field is much weaker, so (3) is wrong.')

# MC12
wires = xsec_wires('x')
dP = dir2d(field2d(wires, (1.4, 0)))
assert dP == 'L'
mc(2, r'圖示一個長螺線管沿軸剖開的截面，截面在紙面上。上排導線的電流入紙，下排導線的電流出紙。P 是管內軸上的一點。P 點的磁場方向是',
   r'The figure shows a section of a long solenoid cut along its axis; the section is in the plane of the paper. The current in the upper row of wires is into the paper and that in the lower row is out of the paper. P is a point on the axis inside the solenoid. The direction of the field at P is',
   DIR[dP], [DIR['R' if dP == 'L' else 'L'], DIR['O'], DIR['I']], 'C',
   r'上排導線（入紙）在其下方的 P 點產生向左的磁場；下排導線（出紙）在其上方的 P 點亦產生向左的磁場，所以 P 點的磁場%s，沿軸方向。管內磁場沿軸，不會出紙或入紙。' % DIR[dP][0],
   r'The upper wires (into the paper) give a field to the left at P below them; the lower wires (out of the paper) also give a field to the left at P above them. So the field at P is %s, along the axis. The field inside is along the axis, not into or out of the paper.' % DIR[dP][1],
   **figs(F_xsec, 'x', pts=(('P', 1.4, 0, 'south west'),), ends=('X', 'Y')))

# MC13
s1, s2 = sol_sign('a', 'R'), sol_sign('b', 'R')
pq, pr = pole(s1, 'R'), pole(s2, 'L')
assert pq == pr == 'N'
act = ('互相排斥', 'repel') if pq == pr else ('互相吸引', 'attract')
def o13(a, b_, at):
    return ('Q：%s 極；R：%s 極；兩螺線管%s' % (a, b_, at[0]), 'Q: %s-pole; R: %s-pole; the solenoids %s' % (a, b_, at[1]))
REP, ATT = ('互相排斥', 'repel'), ('互相吸引', 'attract')
oth = {'N': 'S', 'S': 'N'}
mc(3, r'兩個相同的螺線管放在同一軸線上，分別接到不同的電源，箭咀表示引線中電流的方向，虛線表示線圈在後方的部分。Q 和 R 是兩螺線管相對的兩端。下列哪一項正確？',
   r'Two identical solenoids are placed on the same axis and connected to separate supplies. The arrows show the current in the leads and the dashed lines show the parts of the coils at the back. Q and R are the facing ends of the solenoids. Which of the following is correct?',
   o13(pq, pr, act), [o13(pq, oth[pr], ATT), o13(oth[pq], pr, ATT), o13(oth[pq], oth[pr], REP)], 'D',
   r'左螺線管：前面的線段電流向下，由 Q 端觀看電流逆時針，Q 是 %s 極。右螺線管：前面的線段電流向上，由 R 端觀看電流逆時針，R 是 %s 極。同極相斥。' % (pq, pr),
   r'Left solenoid: on the front segments the current flows downwards; viewed from Q it is anticlockwise, so Q is a %s-pole. Right solenoid: on the front segments the current flows upwards; viewed from R it is anticlockwise, so R is a %s-pole. Like poles repel.' % (pq, pr),
   **figs(F_two_sol, 'a', 'R', 'b', 'R'))

# MC14
sg = sol_sign('b', 'R')
dirP = 'R' if sg > 0 else 'L'
assert dirP == 'L'
mc(2, r'圖示一個載電流的螺線管，箭咀表示引線中電流的方向。一個小指南針放在螺線管軸上、Y 端外面的 P 點。忽略地球磁場。指南針的 N 極指向',
   r'The figure shows a current-carrying solenoid; the arrows show the current in the leads. A small compass is placed at P on the axis just outside end Y. Neglect the Earth’s magnetic field. The N-pole of the compass needle points',
   DIR[dirP], [DIR['R' if dirP == 'L' else 'L'], DIR['U'], DIR['D']], 'A',
   r'前面的線段電流向上，由 Y 端觀看電流順時針，Y 是 S 極，X 是 N 極。管內磁場向左；在軸上管外，磁場方向與管內相同，指向 S 極（Y 端），即%s，所以指南針 N 極%s。' % (DIR[dirP][0], DIR[dirP][0]),
   r'The current on the front segments flows upwards; viewed from Y it is clockwise, so Y is an S-pole and X is an N-pole. On the axis outside the solenoid the field is in the same direction as inside, pointing into the S-pole at Y, i.e. %s. So the N-pole of the compass points %s.' % (DIR[dirP][1], DIR[dirP][1]),
   **figs(F_sol_pts, pts=(('P', 4.4, 0, 'south west'),), wind='b', cur='R', n=6, endpad=0.4))

# MC15
wires = xsec_wires('o')
dQ = dir2d(field2d(wires, (1.375, 1.35)))
assert dQ == 'L' and dir2d(field2d(wires, (1.375, 0))) == 'R'
mc(2, r'圖示一個長螺線管沿軸剖開的截面。上排導線的電流出紙，下排導線的電流入紙。Q 點在螺線管中部、上排導線的正上方。Q 點的磁場方向是',
   r'The figure shows a section of a long solenoid cut along its axis. The current in the upper row of wires is out of the paper and that in the lower row is into the paper. Point Q is just above the upper row, near the middle of the solenoid. The direction of the field at Q is',
   DIR[dQ], [DIR['R' if dQ == 'L' else 'L'], DIR['O'], DIR['U']], 'B',
   r'上排導線出紙，在其上方的 Q 點產生%s的磁場（右手握拳定則）；下排導線距離較遠，影響較小。管內的磁場向右，而管外的磁場與管內相反，所以 Q 點的磁場%s。' % (DIR[dQ][0], DIR[dQ][0]),
   r'The upper wires carry current out of the paper; by the right-hand grip rule they give a field %s at Q above them, and the lower wires are further away. The field inside is to the right, and outside it is opposite, so the field at Q is %s.' % (DIR[dQ][1], DIR[dQ][1]),
   **figs(F_xsec, 'o', pts=(('Q', 1.375, 1.35, 'south west'),), ends=('X', 'Y')))

# MC16
stmc(2, r'以下哪些裝置利用了電磁鐵？', r'Which of the following devices make use of an electromagnet?',
     ['電鈴', '電熱水壺的發熱元件', '廢鐵場的起重機'], ['electric bell', 'heating element of an electric kettle', 'crane in a scrap yard'],
     '13', ['12', '23', '123'], 'B',
     r'電鈴靠電磁鐵吸引軟鐵片敲鐘；起重機靠電磁鐵吸起廢鐵。發熱元件利用電流的熱效應，與電磁鐵無關。',
     r'An electric bell uses an electromagnet to attract a soft-iron strip; a scrap-yard crane uses one to lift scrap iron. A heating element uses the heating effect of current, not an electromagnet.')

# MC17
mc(2, r'很多大型電器（例如冷氣機的壓縮機）用繼電器來開關。使用繼電器的主要好處是',
   r'Many large appliances (such as the compressor of an air conditioner) are switched on and off by a relay. The main advantage of using a relay is that',
   ('可以用一個低電壓、小電流的控制電路去開關一個大電流的電路', 'a low-voltage, small-current control circuit can switch a high-current circuit on and off'),
   [('繼電器可以把電源的電壓升高', 'the relay steps up the voltage of the supply'),
    ('繼電器可以減少電器消耗的能量', 'the relay reduces the energy used by the appliance'),
    ('繼電器可以把交流電變成直流電', 'the relay changes a.c. into d.c.')], 'C',
   r'繼電器的線圈在控制電路中，只需小電流令電磁鐵吸下銜鐵，觸點便接通大電流的電路；操作者不用直接接觸高電壓電路，較安全。繼電器不會改變電壓、能量或電流種類。',
   r'The relay coil is in the control circuit and needs only a small current to pull the armature and close the contacts of the high-current circuit, so the user never touches the high-voltage circuit directly. A relay does not change the voltage, the energy used or the type of current.')

# MC18
mc(2, r'圖示一個繼電器。線圈繞在軟鐵芯上，接到控制電路；觸點接到電動機電路。平時彈簧把銜鐵拉起，觸點分開。當控制電路中的開關閉合時，會發生甚麼事？',
   r'The figure shows a relay. The coil is wound on a soft-iron core and connected to the control circuit; the contacts are connected to the motor circuit. Normally the spring holds the armature up and the contacts are apart. What happens when the switch in the control circuit is closed?',
   ('鐵芯被磁化，把銜鐵吸下，觸點接通，電動機開動', 'The core becomes magnetised and pulls the armature down; the contacts close and the motor starts'),
   [('鐵芯被磁化，把銜鐵推開，觸點保持分開', 'The core becomes magnetised and pushes the armature away; the contacts stay apart'),
    ('彈簧被磁化，把銜鐵拉下，觸點接通', 'The spring becomes magnetised and pulls the armature down; the contacts close'),
    ('銜鐵成為永久磁鐵，即使開關再斷開，觸點仍保持接通', 'The armature becomes a permanent magnet, so the contacts stay closed even after the switch is opened')], 'D',
   r'電流流過線圈，軟鐵芯成為電磁鐵，吸引軟鐵銜鐵（磁鐵只會吸引未磁化的鐵，不會推開）。銜鐵被吸下，觸點接通。銜鐵是軟鐵，不會成為永久磁鐵，開關斷開後彈簧會把它拉回。',
   r'Current in the coil makes the soft-iron core an electromagnet, which attracts the soft-iron armature (a magnet never repels unmagnetised iron). The armature is pulled down and the contacts close. Soft iron does not become a permanent magnet, so the spring pulls the armature back when the switch is opened.',
   **figs(F_relay, 'relay'))

# MC19
stmc(2, r'電磁式斷路器中，電流流經一個電磁鐵的線圈。當電流超過某個數值時，電磁鐵吸動一塊軟鐵，令觸點分開而切斷電路。以下哪些有關這種斷路器的陳述是正確的？',
     r'In an electromagnetic circuit breaker, the current flows through the coil of an electromagnet. When the current exceeds a certain value, the electromagnet attracts a piece of soft iron, which opens the contacts and breaks the circuit. Which of the following statements about this circuit breaker are correct?',
     ['斷路器切斷電路後可以重設，不用更換。', '電流越大，電磁鐵的磁性越強。', '斷路器只可用於直流電路，因為交流電的方向不斷改變。'],
     ['It can be reset after it trips, so it need not be replaced.', 'The larger the current, the stronger the electromagnet.',
      'It works only in d.c. circuits because the direction of an a.c. keeps changing.'],
     '12', ['1', '23', '123'], 'A',
     r'斷路器可重設，(1) 正確；電磁鐵的磁場與電流成正比，(2) 正確。電流方向改變時電磁鐵的磁極對調，但仍會吸引軟鐵，所以交流電也可使用，(3) 錯誤。',
     r'A breaker can be reset, so (1) is correct. The field of the electromagnet is proportional to the current, so (2) is correct. When the current reverses, the poles swap but soft iron is still attracted, so it works with a.c. too; (3) is wrong.')

# MC20
mc(2, r'一個電磁鐵吸着一口鐵釘。若把接到電池的兩條導線對調，會發生甚麼事？',
   r'An electromagnet is holding an iron nail. What happens if the two wires connected to the battery are swapped over?',
   ('電磁鐵的磁極對調，但仍然吸着鐵釘', 'The poles of the electromagnet are reversed, but it still holds the nail'),
   [('電磁鐵會把鐵釘推開', 'The electromagnet pushes the nail away'),
    ('電磁鐵失去磁性，鐵釘掉下', 'The electromagnet loses its magnetism and the nail falls'),
    ('電磁鐵的磁極不變，仍然吸着鐵釘', 'The poles of the electromagnet stay the same and it still holds the nail')], 'B',
   r'電流反向，電磁鐵的磁極對調。鐵釘是未磁化的鐵，它會被感應出相反的磁極，所以無論哪一極都會吸引鐵釘。',
   r'Reversing the current reverses the poles. The nail is unmagnetised iron; the opposite pole is induced in it, so it is attracted by either pole.')

# MC22
mc(2, r'一條軟彈簧拉開成長 0.30 m 的螺線管，載有穩定電流，管內的磁場為 $B$。把軟彈簧再拉長至 0.45 m（匝數不變），電流不變。管內的磁場變為',
   r'A slinky spring is stretched to form a solenoid 0.30 m long carrying a steady current. The field inside is $B$. The spring is stretched further to 0.45 m (same number of turns) with the same current. The field inside becomes',
   r'$\dfrac{2}{3}B$', [r'$\dfrac{3}{2}B$', r'$\dfrac{4}{9}B$', r'$B$'], 'C',
   r'$B=\dfrac{\mu_0NI}{l}$，$N$ 和 $I$ 不變，$B\propto\dfrac{1}{l}$，所以 $B^\prime=\dfrac{0.30}{0.45}B=\dfrac{2}{3}B$。$\dfrac{3}{2}B$ 是把比例倒轉；$\dfrac{4}{9}B$ 是誤以為與 $l^2$ 成反比；$B$ 是以為匝數不變磁場便不變。',
   r'$B=\dfrac{\mu_0NI}{l}$ with $N$ and $I$ fixed, so $B\propto\dfrac{1}{l}$ and $B^\prime=\dfrac{0.30}{0.45}B=\dfrac{2}{3}B$. $\dfrac{3}{2}B$ inverts the ratio; $\dfrac{4}{9}B$ wrongly uses $1/l^2$; $B$ assumes the field depends only on $N$.')

# MC23
mc(3, r'一名學生用同一種直徑 0.50 mm 的漆包線，在兩條長度相同的膠管上各緊密地繞一層，製成螺線管 X 和 Y。X 的膠管直徑是 2.0 cm，Y 的是 4.0 cm。兩螺線管載有相同的電流。Y 內與 X 內的磁場之比 $B_Y:B_X$ 是',
   r'A student uses the same enamelled wire of diameter 0.50 mm to wind a single close-packed layer on each of two plastic tubes of the same length, making solenoids X and Y. The tube of X has a diameter of 2.0 cm and that of Y has 4.0 cm. Both solenoids carry the same current. The ratio of the fields inside, $B_Y:B_X$, is',
   '1 : 1', ['2 : 1', '1 : 2', '1 : 4'], 'D',
   r'緊密繞一層時，每米的匝數 $n=\dfrac{1}{0.50\times10^{-3}}=2000$ m$^{-1}$，只由導線直徑決定，與膠管直徑無關。$B=\mu_0 nI$ 相同，所以比為 1 : 1。其他答案是誤以為磁場與管的直徑（或截面積）有關。',
   r'For a single close-packed layer, the turns per metre $n=\dfrac{1}{0.50\times10^{-3}}=2000$ m$^{-1}$ depends only on the wire diameter, not on the tube diameter. $B=\mu_0 nI$ is the same, so the ratio is 1 : 1. The other answers wrongly assume that the field depends on the tube diameter or area.')

# MC24
mc(3, r'一個螺線管由一段銅線繞成，接到一個內阻可略的電池，管內的磁場為 $B$。現在用兩倍長度的同一種銅線，在同一條管上繞兩層（總長度不變，匝數加倍），再接到同一個電池。忽略連接導線的電阻。管內的磁場變為',
   r'A solenoid made from a length of copper wire is connected to a battery of negligible internal resistance, and the field inside is $B$. It is rewound using twice the length of the same copper wire, in two layers on the same tube (same length, twice the number of turns), and connected to the same battery. Neglect the resistance of the connecting wires. The field inside becomes',
   '$B$', ['$2B$', r'$\dfrac{B}{2}$', '$4B$'], 'A',
   r'銅線長度加倍，電阻加倍，電流減半；匝數加倍而長度不變。$B\propto NI$，$2\times\dfrac{1}{2}=1$，所以磁場仍為 $B$。$2B$ 是忘記電流減半；$\dfrac{B}{2}$ 是只考慮電流減半。',
   r'Twice the wire length gives twice the resistance, so the current is halved, while the number of turns doubles over the same length. $B\propto NI$: $2\times\dfrac{1}{2}=1$, so the field is still $B$. $2B$ forgets that the current halves; $\dfrac{B}{2}$ considers only the current.')

# MC25
V, R, N, l = 6.0, 4.0, 600, 0.30
I = V / R
B = MU0 * N * I / l
w = [MU0 * N * V / l, MU0 * N * V * R / l, MU0 * N * I / (2 * math.pi * l)]
mc(2, r'一個 600 匝、長 0.30 m 的螺線管，線圈的電阻是 4.0 $\Omega$，接到一個 6.0 V、內阻可略的電池。管內近中央處的磁場是多少？' + MUZ,
   r'A solenoid of 600 turns and length 0.30 m has a coil resistance of 4.0 $\Omega$. It is connected to a 6.0 V battery of negligible internal resistance. What is the field near the centre inside the solenoid?' + MUE,
   mT(B), [mT(x) for x in w], 'B',
   r'$I=\dfrac{V}{R}=\dfrac{6.0}{4.0}=1.5$ A，$B=\dfrac{\mu_0NI}{l}=\dfrac{4\pi\times10^{-7}\times600\times1.5}{0.30}=%s$。%s 是把電壓當作電流；%s 是用了 $I=VR$；%s 是多除了 $2\pi$。' % (
       mT(B), mT(w[0]), mT(w[1]), mT(w[2])),
   r'$I=\dfrac{V}{R}=\dfrac{6.0}{4.0}=1.5$ A, $B=\dfrac{\mu_0NI}{l}=\dfrac{4\pi\times10^{-7}\times600\times1.5}{0.30}=%s$. %s uses the voltage as the current; %s uses $I=VR$; %s divides by an extra $2\pi$.' % (
       mT(B), mT(w[0]), mT(w[1]), mT(w[2])))

# MC26
mc(1, r'一個扁平的圓形線圈載有穩定電流。下列哪一項改變可以增強線圈中心的磁場？',
   r'A flat circular coil carries a steady current. Which of the following changes would increase the magnetic field at the centre of the coil?',
   ('增加線圈的匝數（半徑和電流不變）', 'Increase the number of turns (same radius and current)'),
   [('增大線圈的半徑（匝數和電流不變）', 'Increase the radius of the coil (same number of turns and current)'),
    ('把電流反向', 'Reverse the current'),
    ('改用較幼的導線繞成線圈（匝數、半徑和電流不變）', 'Use thinner wire for the coil (same number of turns, radius and current)')], 'C',
   r'線圈中心的磁場隨匝數和電流增加而增強，隨半徑增大而減弱。電流反向只改變方向；導線粗幼不影響磁場（電流相同時）。',
   r'The field at the centre increases with the number of turns and the current, and decreases as the radius increases. Reversing the current changes only the direction; the wire thickness has no effect for the same current.')

# MC27
rw = [(-1.2, 0, 1), (1.2, 0, -1)]
dO, dPp = dir2d(field2d(rw, (0, 0))), dir2d(field2d(rw, (-2.1, 0)))
assert (dO, dPp) == ('U', 'D')
def o27(a, b_):
    return ('O：%s；P：%s' % (DIR[a][0], DIR[b_][0]), 'O: %s; P: %s' % (DIR[a][1], DIR[b_][1]))
op = {'U': 'D', 'D': 'U'}
mc(3, r'圖示一個圓形線圈的截面，線圈平面垂直於紙面。線圈左邊的電流出紙，右邊的電流入紙。O 是線圈的中心；P 在線圈外，與兩邊導線在同一直線上。O 點和 P 點的磁場方向分別是',
   r'The figure shows a section through a circular coil whose plane is perpendicular to the paper. The current on the left side of the coil is out of the paper and that on the right side is into the paper. O is the centre of the coil; P is outside the coil, on the same line as the two sides. The directions of the field at O and at P are respectively',
   o27(dO, dPp), [o27(dO, dO), o27(op[dO], dPp), o27(op[dO], op[dPp])], 'D',
   r'在 O 點，左邊導線（出紙）和右邊導線（入紙）都產生%s的磁場，互相加強。在 P 點，左邊導線距離近，它產生%s的磁場，比右邊導線產生的%s磁場強，所以 P 點的磁場%s。線圈內外的磁場方向相反。' % (DIR[dO][0], DIR[dPp][0], DIR[op[dPp]][0], DIR[dPp][0]),
   r'At O, the left side (out of the paper) and the right side (into the paper) both give a field %s, so they add. At P, the left side is much closer; its field %s is stronger than the field %s from the right side, so the field at P is %s. The fields inside and outside the coil are opposite.' % (DIR[dO][1], DIR[dPp][1], DIR[op[dPp]][1], DIR[dPp][1]),
   **figs(F_ring_xsec, 'o', (('O', 0, 0, 'south'), ('P', -2.1, 0, 'south'))))

# MC28
mc(1, r'以下哪一項最能描述一個載電流長螺線管外面的磁場圖樣？',
   r'Which of the following best describes the magnetic field pattern outside a long current-carrying solenoid?',
   ('與棒磁鐵的磁場圖樣相似', 'Similar to that of a bar magnet'),
   [('以螺線管為中心的同心圓', 'Concentric circles centred on the solenoid'),
    ('互相平行、間距相等的直線', 'Parallel, evenly spaced straight lines'),
    ('螺線管外各處的磁場都是零', 'The field is zero everywhere outside')], 'A',
   r'螺線管一端是 N 極、另一端是 S 極，管外的磁場線由 N 極繞到 S 極，圖樣與棒磁鐵相似。平行等距的直線是管內的磁場。',
   r'One end of the solenoid is an N-pole and the other an S-pole; outside, the field lines go round from N to S, just like a bar magnet. Parallel, evenly spaced lines describe the field inside.')

# MC30
Bt, I, l = 2.0e-3, 3.0, 0.50
N = Bt * l / (MU0 * I)
w = [Bt / (MU0 * I), Bt * l * 2 * math.pi / (MU0 * I), 2.0e-2 * l / (MU0 * I)]
mc(2, r'實驗室需要一個長 50 cm 的螺線管，在電流為 3.0 A 時管內的磁場為 2.0 mT。螺線管需要大約多少匝？' + MUZ,
   r'A laboratory needs a solenoid 50 cm long that produces a field of 2.0 mT inside when the current is 3.0 A. About how many turns are needed?' + MUE,
   sf(N), [sf(x) for x in w], 'B',
   r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{2.0\times10^{-3}\times0.50}{4\pi\times10^{-7}\times3.0}=%s$。%s 是漏了長度；%s 是多乘了 $2\pi$；%s 是把 2.0 mT 寫成 $2.0\times10^{-2}$ T。' % (
       sf(N), sf(w[0]), sf(w[1]), sf(w[2])),
   r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{2.0\times10^{-3}\times0.50}{4\pi\times10^{-7}\times3.0}=%s$. %s leaves out the length; %s multiplies by an extra $2\pi$; %s takes 2.0 mT as $2.0\times10^{-2}$ T.' % (
       sf(N), sf(w[0]), sf(w[1]), sf(w[2])))

# MC37
mc(1, r'用右手握拳定則判斷螺線管的磁極時，四指沿線圈中電流的方向彎曲，則',
   r'When the right-hand grip rule is used for a solenoid, the fingers curl in the direction of the current in the coil. Then',
   ('拇指指向螺線管的 N 極', 'the thumb points to the N-pole of the solenoid'),
   [('拇指指向螺線管的 S 極', 'the thumb points to the S-pole of the solenoid'),
    ('拇指指向電流的方向', 'the thumb points in the direction of the current'),
    ('拇指指向管外磁場的方向', 'the thumb points in the direction of the field outside the solenoid')], 'C',
   r'四指沿電流方向彎曲，拇指指向管內磁場的方向，即 N 極的一端。管外的磁場方向與管內相反。拇指指向電流方向是用於長直導線的情況。',
   r'With the fingers along the current, the thumb gives the direction of the field inside, i.e. points to the N-pole. The field outside is opposite. The thumb points along the current only in the case of a straight wire.')

# MC38
sg = sol_sign('a', 'L')
cx, cy = pole(sg, 'L'), pole(sg, 'R')
assert (cx, cy) == ('N', 'S')
c, w = pol4(cx, cy)
mc(1, r'一個螺線管接到一個電池，如圖所示（虛線表示線圈在後方的部分）。下列哪一項正確指出 X 端和 Y 端的極性？',
   r'A solenoid is connected to a cell as shown (the dashed lines show the parts of the coil at the back). Which of the following correctly gives the polarities of ends X and Y?',
   c, w, 'D',
   r'電流由電池正極流出，經 Y 端的引線進入線圈。前面的線段電流由下向上，由 X 端觀看電流逆時針，所以 X 端是 %s 極、Y 端是 %s 極。' % (cx, cy),
   r'Current leaves the positive terminal and enters the coil through the lead at Y. On the front segments it flows upwards; viewed from X it is anticlockwise, so X is an %s-pole and Y is an %s-pole.' % (cx, cy),
   **figs(F_sol, wind='a', bat='R+'))

# MC39
sg = sol_sign('a', 'R')   # 轉 90° 後原右端在下
qpole = pole(sg, 'R')
assert qpole == 'N'
def o39(a, b_):
    return ('Q 端：%s 極；萬字夾上端：%s 極' % (a, b_), 'end Q: %s-pole; top of the clip: %s-pole' % (a, b_))
mc(2, r'一名學生把線圈繞在豎直的軟鐵棒上，製成電磁鐵，吸起了一些萬字夾（如圖）。箭咀表示引線中電流的方向，虛線表示線圈在後方的部分。Q 是電磁鐵的下端。下列哪一項正確指出 Q 端的極性，以及緊貼 Q 端的萬字夾上端被感應出的磁極？',
   r'A student winds a coil on a vertical soft-iron rod to make an electromagnet, which picks up some paper clips as shown. The arrows show the current in the leads and the dashed lines show the parts of the coil at the back. Q is the lower end of the electromagnet. Which of the following gives the polarity of end Q and the pole induced at the top of the clip touching Q?',
   o39(qpole, oth[qpole]), [o39(qpole, qpole), o39(oth[qpole], qpole), o39(oth[qpole], oth[qpole])], 'A',
   r'由下方觀看 Q 端，線圈中的電流沿逆時針方向，所以 Q 是 %s 極。萬字夾被感應，靠近 Q 的一端是相反的 %s 極，所以被吸引。' % (qpole, oth[qpole]),
   r'Viewed from below, the current around end Q is anticlockwise, so Q is an %s-pole. The clip is magnetised by induction with the opposite pole, %s, nearest Q, so it is attracted.' % (qpole, oth[qpole]),
   **figs(vsol, 'a', 'R', True, 5, ('P', 'Q'), True, False))

# MC40
mc(3, r'一個長螺線管由電阻均勻的導線緊密繞成，接到一個內阻可略的電池，管內的磁場為 $B$。把螺線管連同導線剪成相同的兩半（每半的匝數和長度都是原來的一半），只把其中一半接到同一個電池。管內的磁場變為',
   r'A long solenoid is close-wound from wire of uniform resistance and is connected to a battery of negligible internal resistance; the field inside is $B$. The solenoid and its wire are cut into two equal halves (each with half the turns and half the length). Only one half is connected to the same battery. The field inside it becomes',
   '$2B$', ['$B$', r'$\dfrac{B}{2}$', '$4B$'], 'B',
   r'每半的導線長度減半，電阻減半，電流加倍。每單位長度的匝數 $n$ 不變，$B=\mu_0nI\propto I$，所以磁場變為 $2B$。$B$ 是只看到 $n$ 不變而忘了電流改變；$4B$ 是誤以為匝數也令磁場加倍。',
   r'Each half has half the wire, so half the resistance and twice the current. The turns per unit length $n$ are unchanged, so $B=\mu_0nI\propto I$ gives $2B$. $B$ notices that $n$ is unchanged but forgets the current; $4B$ wrongly counts a further factor for the turns.')

# MC42
n, I = 1500, 0.80
B = MU0 * n * I
w = [MU0 * 15 * I, MU0 * n * I / (2 * math.pi), MU0 * 150 * I]
mc(2, r'一個長螺線管每厘米有 15 匝，載有 0.80 A 的電流。管內近中央處的磁場是多少？' + MUZ,
   r'A long solenoid has 15 turns per centimetre and carries a current of 0.80 A. What is the field near the centre inside the solenoid?' + MUE,
   mT(B), [mT(x) for x in w], 'C',
   r'每米 $n=15\times100=1500$ 匝，$B=\mu_0nI=4\pi\times10^{-7}\times1500\times0.80=%s$。%s 是把每厘米 15 匝當作每米 15 匝；%s 是多除了 $2\pi$；%s 是把 cm 換成 m 時只乘以 10。' % (mT(B), mT(w[0]), mT(w[1]), mT(w[2])),
   r'Turns per metre $n=15\times100=1500$, so $B=\mu_0nI=4\pi\times10^{-7}\times1500\times0.80=%s$. %s treats 15 per cm as 15 per m; %s divides by an extra $2\pi$; %s converts cm to m by multiplying by 10 only.' % (mT(B), mT(w[0]), mT(w[1]), mT(w[2])))

# MC43
d, I = 0.40e-3, 1.5
n = 1 / d
B = MU0 * n * I
w = [MU0 * 2 * n * I, MU0 * n * I / (2 * math.pi), MU0 * n / 10 * I]
mc(3, r'把直徑 0.40 mm 的漆包線在一條長膠管上緊密地繞一層（相鄰各匝互相緊貼），製成一個長螺線管，載有 1.5 A 的電流。漆的厚度可略。管內近中央處的磁場是多少？' + MUZ,
   r'Enamelled wire of diameter 0.40 mm is wound in a single close-packed layer (adjacent turns touching) on a long plastic tube to make a long solenoid carrying 1.5 A. The thickness of the enamel is negligible. What is the field near the centre inside the solenoid?' + MUE,
   mT(B), [mT(x) for x in w], 'D',
   r'相鄰兩匝的中心相距一個導線直徑，每米匝數 $n=\dfrac{1}{0.40\times10^{-3}}=2500$ m$^{-1}$，$B=\mu_0nI=%s$。%s 是用了半徑 0.20 mm 作每匝的間距；%s 是多除了 $2\pi$；%s 是單位換算錯誤（每米 250 匝）。' % (mT(B), mT(w[0]), mT(w[1]), mT(w[2])),
   r'Adjacent turns are one wire diameter apart, so $n=\dfrac{1}{0.40\times10^{-3}}=2500$ m$^{-1}$ and $B=\mu_0nI=%s$. %s uses the radius 0.20 mm as the spacing; %s divides by an extra $2\pi$; %s has a unit slip (250 turns per metre).' % (mT(B), mT(w[0]), mT(w[1]), mT(w[2])))

# MC44
stmc(2, r'一個長螺線管載有穩定電流。以下哪些改變不會影響管內近中央處磁場的量值？',
     r'A long solenoid carries a steady current. Which of the following changes would NOT affect the magnitude of the field near the centre inside?',
     ['把電流反向', '把螺線管的長度和匝數同時加倍', '改用鋁線繞成螺線管（匝數、長度和電流不變）'],
     ['Reversing the current', 'Doubling both the length and the number of turns',
      'Winding the solenoid with aluminium wire instead (same number of turns, length and current)'],
     '123', ['12', '13', '2'], 'A',
     r'$B=\dfrac{\mu_0NI}{l}$。(1) 電流反向只改變方向；(2) $\dfrac{N}{l}$ 不變；(3) 導線物料不在公式內，只要電流相同，磁場不變。三項都不影響量值。',
     r'$B=\dfrac{\mu_0NI}{l}$. (1) Reversing the current changes only the direction; (2) $\dfrac{N}{l}$ is unchanged; (3) the wire material is not in the formula, so for the same current the field is the same. None of them affects the magnitude.')

# MC47
mc(2, r'一個電磁鐵豎直放置，P 是它的下端。由下方向上觀看 P 端，線圈中的電流沿順時針方向（如圖）。一口鐵釘被吸在 P 端下面。下列哪一項正確？',
   r'An electromagnet stands vertically and P is its lower end. Viewed from below, looking up at P, the current in the coil is clockwise, as shown. An iron nail hangs from end P. Which of the following is correct?',
   ('P 端是 S 極；鐵釘的上端是 N 極', 'P is an S-pole; the top of the nail is an N-pole'),
   [('P 端是 N 極；鐵釘的上端是 S 極', 'P is an N-pole; the top of the nail is an S-pole'),
    ('P 端是 S 極；鐵釘的上端是 S 極', 'P is an S-pole; the top of the nail is an S-pole'),
    ('P 端是 N 極；鐵釘的上端是 N 極', 'P is an N-pole; the top of the nail is an N-pole')], 'B',
   r'由 P 端觀看電流順時針，所以 P 是 S 極。鐵釘被感應，靠近 P 的上端是 N 極，異極相吸。同極的選項會互相排斥，不可能吸住鐵釘。',
   r'Viewed from P the current is clockwise, so P is an S-pole. The nail is magnetised by induction with an N-pole at its top, next to P, and unlike poles attract. Like poles would repel, so those options are impossible.',
   **figs(F_end, 'cw', 'P'))

# MC49
mc(3, r'一個長螺線管載有電流 $I$，管內的磁場為 $B$。把另一個相同的螺線管接在它的末端，兩者在同一軸線上，連成一個長一倍的螺線管，各匝電流的環繞方向相同。調節電源令電流仍為 $I$。近中央處的磁場變為',
   r'A long solenoid carrying a current $I$ has a field $B$ inside. An identical solenoid is joined to its end on the same axis to make a solenoid twice as long, with the current circulating in the same sense in all turns. The supply is adjusted so that the current is still $I$. The field near the centre becomes',
   '$B$', ['$2B$', r'$\dfrac{B}{2}$', '$4B$'], 'C',
   r'匝數和長度都加倍，每單位長度的匝數 $n$ 不變，而電流不變，所以 $B=\mu_0nI$ 不變。$2B$ 是只看匝數加倍；$\dfrac{B}{2}$ 是只看長度加倍。',
   r'Both the number of turns and the length double, so the turns per unit length $n$ are unchanged; with the same current, $B=\mu_0nI$ is unchanged. $2B$ counts only the doubled turns; $\dfrac{B}{2}$ counts only the doubled length.')

# MC50
mc(3, r'一名學生把一條長絕緣導線對摺成兩股，再把兩股並排的導線一起緊密地繞在一條膠管上，然後把導線的兩端接到電池。管內近中央處的磁場',
   r'A student folds a long insulated wire in half and winds the doubled wire (both strands side by side) closely on a plastic tube. The two ends of the wire are then connected to a battery. The field near the centre inside the tube is',
   ('差不多是零', 'almost zero'),
   [('是用單股導線繞同樣匝數時的兩倍', 'twice that of a single-strand winding with the same number of turns'),
    ('與用單股導線繞同樣匝數時相同', 'the same as that of a single-strand winding with the same number of turns'),
    ('沿管的軸線，由接正極的一端指向另一端', 'along the axis, from the end connected to the positive terminal to the other end')], 'D',
   r'導線對摺後，兩股中的電流大小相同但方向相反，每匝中兩股電流環繞的方向相反，所產生的磁場互相抵消，管內磁場差不多是零。這種繞法常用來製造不產生磁場的電阻線圈。',
   r'After folding, the two strands carry equal currents in opposite directions, so in every turn the two currents circulate in opposite senses and their fields cancel. The field inside is almost zero. This winding is used to make resistance coils that produce no magnetic field.')

# MC51
Rc, V, Imin = 120, 9.0, 0.045
Rmax = V / Imin - Rc
mc(3, r'一個繼電器的線圈電阻是 120 $\Omega$，線圈中的電流最少要有 45 mA 才可以吸下銜鐵。線圈與一個可變電阻器串聯，接到一個 9.0 V、內阻可略的電池。要令繼電器能夠運作，可變電阻器的電阻最大可以是多少？',
   r'The coil of a relay has a resistance of 120 $\Omega$ and needs a current of at least 45 mA to pull in the armature. The coil is connected in series with a variable resistor to a 9.0 V battery of negligible internal resistance. What is the largest resistance of the variable resistor for which the relay still works?',
   sf(Rmax) + r' $\Omega$', [sf(V / Imin) + r' $\Omega$', sf(V / Imin + Rc) + r' $\Omega$', sf(Imin * Rc) + r' $\Omega$'], 'D',
   r'總電阻最大為 $\dfrac{9.0}{0.045}=200\ \Omega$，可變電阻器最大為 $200-120=%s\ \Omega$。200 $\Omega$ 是漏減線圈電阻；320 $\Omega$ 是錯把線圈電阻加上去；5.40 是把電流乘電阻（那是電壓，單位是 V）。' % sf(Rmax),
   r'The largest total resistance is $\dfrac{9.0}{0.045}=200\ \Omega$, so the variable resistor can be at most $200-120=%s\ \Omega$. 200 $\Omega$ forgets to subtract the coil; 320 $\Omega$ adds the coil instead; 5.40 is current times resistance (a voltage, in V).' % sf(Rmax))

# MC54
BE, N, l = 2.0e-5, 200, 0.25
n = N / l
I = BE / (MU0 * n)
w = [BE / (MU0 * N), BE * 2 * math.pi / (MU0 * n), BE / (2 * math.pi * MU0 * n)]
mc(3, r'一個長 25 cm、200 匝的螺線管水平放置，軸線沿地磁場水平分量的方向。該處地磁場的水平分量是 $2.0\times10^{-5}$ T。要令管內近中央處的總磁場水平分量為零，線圈中的電流應為多少？' + MUZ,
   r'A solenoid of length 25 cm and 200 turns lies horizontally with its axis along the horizontal component of the Earth’s magnetic field, which is $2.0\times10^{-5}$ T there. What current in the coil makes the horizontal component of the total field near the centre inside zero?' + MUE,
   sf(I * 1e3) + ' mA', [sf(x * 1e3) + ' mA' for x in w], 'A',
   r'螺線管的磁場須與地磁場水平分量大小相等、方向相反：$\mu_0\dfrac{N}{l}I=2.0\times10^{-5}$，$I=\dfrac{2.0\times10^{-5}\times0.25}{4\pi\times10^{-7}\times200}=%s$ mA。%s mA 是漏了長度（用 $N$ 代替 $n$）；%s mA 及 %s mA 是錯把 $2\pi$ 乘上或除去。' % (
       sf(I * 1e3), sf(w[0] * 1e3), sf(w[1] * 1e3), sf(w[2] * 1e3)),
   r'The solenoid’s field must be equal and opposite to the horizontal component: $\mu_0\dfrac{N}{l}I=2.0\times10^{-5}$, $I=\dfrac{2.0\times10^{-5}\times0.25}{4\pi\times10^{-7}\times200}=%s$ mA. %s mA leaves out the length (uses $N$ instead of $n$); %s mA and %s mA wrongly bring in $2\pi$.' % (
       sf(I * 1e3), sf(w[0] * 1e3), sf(w[1] * 1e3), sf(w[2] * 1e3)))

# MC55
Bt, I = 2.4e-3, 1.6
n = Bt / (MU0 * I)
w = [Bt * 2 * math.pi / (MU0 * I), Bt / (2 * math.pi * MU0 * I), 2.4e-4 / (MU0 * I)]
mc(2, r'一個長螺線管載有 1.6 A 的電流時，管內近中央處的磁場為 2.4 mT。螺線管每米大約有多少匝？' + MUZ,
   r'When a long solenoid carries a current of 1.6 A, the field near the centre inside it is 2.4 mT. About how many turns per metre does the solenoid have?' + MUE,
   sf(n), [sf(x) for x in w], 'B',
   r'$n=\dfrac{B}{\mu_0I}=\dfrac{2.4\times10^{-3}}{4\pi\times10^{-7}\times1.6}=%s$ m$^{-1}$。%s 及 %s 是錯把 $2\pi$ 乘上或除去；%s 是把 2.4 mT 寫成 $2.4\times10^{-4}$ T。' % (sf(n), sf(w[0]), sf(w[1]), sf(w[2])),
   r'$n=\dfrac{B}{\mu_0I}=\dfrac{2.4\times10^{-3}}{4\pi\times10^{-7}\times1.6}=%s$ m$^{-1}$. %s and %s wrongly bring in $2\pi$; %s takes 2.4 mT as $2.4\times10^{-4}$ T.' % (sf(n), sf(w[0]), sf(w[1]), sf(w[2])))

# MC56
mc(1, r'一個螺線管中的電流由 1.2 A 增至 3.6 A（其他不變）。管內的磁場變為原來的多少倍？',
   r'The current in a solenoid is increased from 1.2 A to 3.6 A, with everything else unchanged. By what factor does the field inside change?',
   ('3 倍', '3 times'), [('9 倍', '9 times'), (r'$\dfrac{1}{3}$ 倍', r'$\dfrac{1}{3}$ times'), ('不變', 'unchanged')], 'C',
   r'$B\propto I$，$\dfrac{3.6}{1.2}=3$，所以磁場變為 3 倍。9 倍是誤以為 $B\propto I^2$。',
   r'$B\propto I$ and $\dfrac{3.6}{1.2}=3$, so the field triples. 9 times wrongly assumes $B\propto I^2$.')

# MC57
stmc(2, r'電鈴內有一個電磁鐵，前面是一塊裝在彈簧片上的軟鐵片，彈簧片的一端有小錘，彈簧片平時碰着一枝接觸螺絲。按下按鈕後，電鈴會連續響起。以下哪些陳述是正確的？',
     r'An electric bell has an electromagnet facing a soft-iron strip mounted on a springy metal strip with a small hammer at its end. Normally the springy strip touches a contact screw. When the button is pressed, the bell rings continuously. Which of the following statements are correct?',
     ['電流流過線圈時，電磁鐵吸引軟鐵片，小錘敲鐘。', '小錘敲鐘時，彈簧片離開接觸螺絲，電路斷開，電磁鐵失去磁性。', '把電磁鐵換成一塊永久磁鐵，電鈴仍會連續響起。'],
     ['When current flows in the coil, the electromagnet attracts the soft-iron strip and the hammer hits the gong.',
      'When the hammer hits the gong, the springy strip leaves the contact screw, the circuit is broken and the electromagnet loses its magnetism.',
      'If the electromagnet were replaced by a permanent magnet, the bell would still ring continuously.'],
     '12', ['1', '13', '123'], 'C',
     r'(1)、(2) 描述電鈴的運作：電路斷開後彈簧片彈回，再碰接觸螺絲，過程不斷重複。永久磁鐵的磁性不能開關，軟鐵片會一直被吸住，電鈴不會連續響，(3) 錯誤。',
     r'(1) and (2) describe how the bell works: once the circuit is broken the strip springs back, touches the screw again, and the cycle repeats. A permanent magnet cannot be switched off, so the strip would stay attracted and the bell would not keep ringing; (3) is wrong.')

# MC58
mc(2, r'大廈的防火門用電磁鐵吸住而保持打開。火警鐘響起時，系統切斷電磁鐵的電流，門便自動關上。這樣設計的好處是',
   r'A fire door in a building is held open by an electromagnet. When the fire alarm sounds, the system cuts the current to the electromagnet and the door closes by itself. The advantage of this design is that',
   ('即使火災令電源中斷，門也會自動關上', 'the door still closes by itself even if the fire cuts off the power supply'),
   [('電磁鐵在火警時會把門推上', 'the electromagnet pushes the door shut during a fire'),
    ('電磁鐵平時不用消耗電能', 'the electromagnet uses no electrical energy normally'),
    ('門關上後電磁鐵會把門鎖緊', 'the electromagnet locks the door after it closes')], 'D',
   r'電磁鐵只在有電流時才有磁性。停電時它自動失去磁性，門必定會關上，屬「失效安全」設計。平時保持門打開需要電流，所以要消耗電能；切斷電流後電磁鐵不會推門或鎖門。',
   r'An electromagnet is magnetic only while current flows. In a power cut it loses its magnetism automatically, so the door is sure to close: a fail-safe design. Holding the door open needs a current, so energy is used; with no current the electromagnet cannot push or lock the door.')

# MC59
mc(2, r'廢鐵場起重機的電磁鐵可以吸起鐵罐，但不能吸起鋁罐。原因是',
   r'The electromagnet of a scrap-yard crane can lift steel cans but not aluminium cans. This is because',
   ('鋁不是磁性物質，不能被磁化', 'aluminium is not a magnetic material and cannot be magnetised'),
   [('鋁罐太輕', 'aluminium cans are too light'),
    ('鋁是導體，會令電磁鐵短路', 'aluminium is a conductor and short-circuits the electromagnet'),
    ('鋁會被電磁鐵的兩極同時排斥', 'aluminium is repelled by both poles of the electromagnet')], 'A',
   r'電磁鐵只吸引鐵、鋼、鎳、鈷等磁性物質。鋁不能被磁化，所以不受吸引；重量輕反而更易吸起，與重量無關。',
   r'An electromagnet attracts only magnetic materials such as iron, steel, nickel and cobalt. Aluminium cannot be magnetised, so it is not attracted; being light would make it easier to lift, so weight is not the reason.')

# MC60
mc(1, r'在公式 $B=\dfrac{\mu_0NI}{l}$ 中，$l$ 代表',
   r'In the formula $B=\dfrac{\mu_0NI}{l}$, $l$ stands for',
   ('螺線管的長度', 'the length of the solenoid'),
   [('繞成螺線管所用導線的總長度', 'the total length of wire used to make the solenoid'),
    ('螺線管的半徑', 'the radius of the solenoid'),
    ('量度點與導線的距離', 'the distance of the point from the wire')], 'B',
   r'$l$ 是螺線管本身的長度，$\dfrac{N}{l}$ 是每單位長度的匝數。導線總長度遠大於螺線管長度；半徑及與導線的距離不在這公式內。',
   r'$l$ is the length of the solenoid itself, so $\dfrac{N}{l}$ is the number of turns per unit length. The wire length is much longer; the radius and the distance from a wire do not appear in this formula.')

# MC61
mc(2, r'一個螺線管載有電流，管內的磁場為 $B$。把螺線管壓縮至原來長度的 $\dfrac{2}{3}$（匝數不變，各匝互不接觸），並把電流增加 50\%。管內的磁場變為',
   r'A solenoid carries a current and the field inside is $B$. It is compressed to $\dfrac{2}{3}$ of its original length (same number of turns, turns not touching) and the current is increased by 50\%. The field inside becomes',
   '$%sB$' % sf(1.5 / (2 / 3)), ['$%sB$' % sf(1.5 * 2 / 3), '$%sB$' % sf(0.5 / (2 / 3)), '$%sB$' % sf(1.5)], 'C',
   r'$B\propto\dfrac{I}{l}$，$B^\prime=\dfrac{1.5}{2/3}B=2.25B$。$1.00B$ 是把長度乘上去；$0.750B$ 是把「增加 50\%%」當作 0.5 倍；$1.50B$ 是漏了長度。'.replace('%%', '%'),
   r'$B\propto\dfrac{I}{l}$, so $B^\prime=\dfrac{1.5}{2/3}B=2.25B$. $1.00B$ multiplies by the length ratio; $0.750B$ takes “increased by 50\%” as 0.5 times; $1.50B$ ignores the length.')

# MC62
r_ = (2 / 3)
mc(2, r'螺線管 X 有 $N$ 匝，長度為 $l$；螺線管 Y 有 $2N$ 匝，長度為 $3l$。兩者串聯接到電源。Y 內與 X 內的磁場之比 $B_Y:B_X$ 是',
   r'Solenoid X has $N$ turns and length $l$; solenoid Y has $2N$ turns and length $3l$. They are connected in series to a supply. The ratio of the fields inside, $B_Y:B_X$, is',
   '2 : 3', ['3 : 2', '2 : 1', '6 : 1'], 'D',
   r'串聯時電流相同，$B\propto\dfrac{N}{l}$：$\dfrac{B_Y}{B_X}=\dfrac{2N/3l}{N/l}=\dfrac{2}{3}$。2 : 1 是漏了長度；6 : 1 是把長度乘上去；3 : 2 是把比例倒轉。',
   r'In series the current is the same, and $B\propto\dfrac{N}{l}$: $\dfrac{B_Y}{B_X}=\dfrac{2N/3l}{N/l}=\dfrac{2}{3}$. 2 : 1 ignores the length; 6 : 1 multiplies by it; 3 : 2 inverts the ratio.')

# MC63
mc(1, r'一個載電流螺線管內的磁場方向是',
   r'The direction of the magnetic field inside a current-carrying solenoid is',
   ('由 S 極的一端指向 N 極的一端', 'from the S-pole end to the N-pole end'),
   [('由 N 極的一端指向 S 極的一端', 'from the N-pole end to the S-pole end'),
    ('沿圓周繞着螺線管的軸', 'round in circles about the axis'),
    ('垂直於螺線管的軸', 'perpendicular to the axis')], 'A',
   r'磁場線在磁鐵外由 N 極到 S 極，在螺線管內則由 S 極回到 N 極，形成閉合的環。管內磁場沿軸線方向。',
   r'Outside, field lines go from N to S; inside the solenoid they return from S to N, forming closed loops. The field inside is along the axis.')

# MC64
slope, l = 2.5e-3, 0.20
N = slope * l / MU0
w = [slope / MU0, N * 2 * math.pi, N / (2 * math.pi)]
mc(2, r'一個長 20 cm 的螺線管中央的磁場 $B$ 隨電流 $I$ 改變。$B$ 對 $I$ 的線圖是一條經過原點的直線，斜率是 2.5 mT A$^{-1}$。螺線管大約有多少匝？' + MUZ,
   r'The field $B$ at the centre of a solenoid of length 20 cm varies with the current $I$. The graph of $B$ against $I$ is a straight line through the origin with slope 2.5 mT A$^{-1}$. About how many turns does the solenoid have?' + MUE,
   sf(N), [sf(x) for x in w], 'B',
   r'斜率 $=\dfrac{\mu_0N}{l}$，$N=\dfrac{2.5\times10^{-3}\times0.20}{4\pi\times10^{-7}}=%s$。%s 是漏乘長度（那是每米匝數）；%s 及 %s 是錯把 $2\pi$ 乘上或除去。' % (sf(N), sf(w[0]), sf(w[1]), sf(w[2])),
   r'Slope $=\dfrac{\mu_0N}{l}$, so $N=\dfrac{2.5\times10^{-3}\times0.20}{4\pi\times10^{-7}}=%s$. %s forgets to multiply by the length (that is the turns per metre); %s and %s wrongly bring in $2\pi$.' % (sf(N), sf(w[0]), sf(w[1]), sf(w[2])))

# =====================================================================
# SQ（30 題）
# =====================================================================
# SQ-A
sg = sol_sign('b', 'R')
assert pole(sg, 'L') == 'N'
sq(1, r'圖示一個載電流的螺線管，箭咀表示引線中電流的方向，虛線表示線圈在後方的部分。一個小指南針放在 X 端外面軸上的 P 點。忽略地球磁場。',
   r'The figure shows a current-carrying solenoid. The arrows show the current in the leads and the dashed lines show the parts of the coil at the back. A small compass is placed at P on the axis outside end X. Neglect the Earth’s magnetic field.',
   [P(1, 1, r'X 端是 N 極還是 S 極？', r'Is end X an N-pole or an S-pole?',
      r'N 極（前面線段電流向上，由 X 端觀看電流逆時針）', r'N-pole (current on the front goes upwards; anticlockwise viewed from X)', '1A'),
    P(1, 1, r'指南針的 N 極指向哪個方向？', r'In which direction does the N-pole of the compass point?',
      r'向左（離開 X 端）', r'To the left (away from end X)', '1A'),
    P(1, 2, r'若把電流反向，指南針會怎樣？', r'What happens to the compass if the current is reversed?',
      r'指南針轉 $180^\circ$，N 極改為指向右（指向 X 端）', r'It turns through $180^\circ$ and its N-pole now points to the right (towards X)', '1A')],
   **figs(F_sol_pts, pts=(('P', -1.05, 0, 'south east'),), wind='b', cur='R', endpad=0.35))

# SQ-B
sq(1, r'一名學生把絕緣導線繞在一口鐵釘上，接到電池，製成一個電磁鐵。電磁鐵吸起了數個萬字夾（如圖）。',
   r'A student winds insulated wire around an iron nail and connects it to a battery to make an electromagnet. It picks up some paper clips, as shown.',
   [P(1, 2, r'為甚麼用鐵釘而不用銅釘？', r'Why is an iron nail used instead of a copper nail?',
      r'鐵是磁性物質，被線圈的磁場磁化後大大增強磁場；銅不能被磁化。', r'Iron is a magnetic material; it is magnetised by the coil and greatly strengthens the field. Copper cannot be magnetised.', '1'),
    P(2, 2, r'寫出兩個方法，令電磁鐵可以吸起更多萬字夾。', r'State two ways to make the electromagnet pick up more clips.',
      r'增加線圈的匝數（每單位長度）；增大電流（例如用電壓較高的電池）。每項 1 分', r'Increase the number of turns (per unit length); increase the current (e.g. a battery of higher voltage). 1 mark each', '1+1'),
    P(1, 2, r'切斷電流後，萬字夾掉下。解釋原因。', r'When the current is switched off, the clips fall. Explain why.',
      r'沒有電流便沒有磁場，鐵（軟鐵）差不多立即失去磁性，不再吸引萬字夾。', r'With no current there is no field, and the (soft) iron loses its magnetism almost at once, so it no longer attracts the clips.', '1')],
   **figs(vsol, 'a', 'R', True, 5, None, True, False))

# SQ-C
N, l, I = 960, 0.32, 1.8
B = MU0 * N * I / l
I2 = 10.0e-3 * l / (MU0 * N)
sq(2, r'一個長螺線管長 0.32 m，共 960 匝，載有 1.8 A 的穩定電流。' + MUZ,
   r'A long solenoid of length 0.32 m has 960 turns and carries a steady current of 1.8 A.' + MUE,
   [P(2, 2, r'計算管內近中央處的磁場。', r'Calculate the field near the centre inside the solenoid.',
      r'$B=\dfrac{\mu_0NI}{l}=\dfrac{4\pi\times10^{-7}\times960\times1.8}{0.32}$ (1M) $=%s$ T（%s） (1A)' % (sci(B), mT(B)),
      r'$B=\dfrac{\mu_0NI}{l}=\dfrac{4\pi\times10^{-7}\times960\times1.8}{0.32}$ (1M) $=%s$ T (%s) (1A)' % (sci(B), mT(B)), '1M+1A'),
    P(2, 2, r'要令管內的磁場增至 10.0 mT，電流應為多少？', r'What current is needed to make the field inside 10.0 mT?',
      r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{10.0\times10^{-3}\times0.32}{4\pi\times10^{-7}\times960}$ (1M) $=%s$ A (1A)' % sf(I2),
      r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{10.0\times10^{-3}\times0.32}{4\pi\times10^{-7}\times960}$ (1M) $=%s$ A (1A)' % sf(I2), '1M+1A'),
    P(1, 2, r'螺線管兩端附近的磁場比中央的強還是弱？', r'Is the field near the ends of the solenoid stronger or weaker than at the centre?',
      r'較弱（磁場線在兩端散開）', r'Weaker (the field lines spread out at the ends)', '1A')])

# SQ-D
sq(2, r'圖示一個繼電器，用來開關一部大型電動機。線圈繞在軟鐵芯上，接到一個 6 V 的控制電路（內有開關 S）；觸點接到 220 V 的電動機電路。平時彈簧把銜鐵拉起，觸點分開。',
   r'The figure shows a relay used to switch a large motor on and off. The coil is wound on a soft-iron core and connected to a 6 V control circuit containing switch S; the contacts are connected to the 220 V motor circuit. Normally the spring holds the armature up and the contacts are apart.',
   [P(3, 4, r'解釋閉合開關 S 後，電動機為何會開動。', r'Explain why the motor starts when switch S is closed.',
      r'電流流過線圈，軟鐵芯被磁化成電磁鐵 (1)；電磁鐵吸引軟鐵銜鐵，克服彈簧的拉力把它吸下 (1)；觸點接通，電動機電路完成，電動機開動 (1)',
      r'Current flows in the coil and the soft-iron core becomes an electromagnet (1); it attracts the soft-iron armature and pulls it down against the spring (1); the contacts close, completing the motor circuit, so the motor starts (1)', '1+1+1'),
    P(1, 2, r'為甚麼銜鐵要用軟鐵而不用鋼？', r'Why is the armature made of soft iron rather than steel?',
      r'軟鐵不會保留磁性，斷開 S 後銜鐵不會被（磁化的銜鐵）繼續吸住，彈簧可把它拉回。', r'Soft iron does not keep its magnetism, so after S is opened the armature is not held and the spring can pull it back.', '1'),
    P(1, 2, r'寫出用繼電器開關電動機的一個好處。', r'State one advantage of using a relay to switch the motor.',
      r'操作者只接觸低電壓、小電流的控制電路，較安全（或：可用小電流開關大電流）。', r'The user handles only the low-voltage, small-current control circuit, which is safer (or: a small current switches a large current).', '1')],
   **figs(F_relay, 'relay'))

# SQ-E
sq(2, r'某電磁式斷路器中，電流經觸點、一條軟鐵條和電磁鐵的線圈流向電器。正常時，彈簧令觸點互相接觸。當電流超過 15 A 時，電磁鐵把軟鐵條吸開，觸點分開，電路被切斷，並由卡扣保持分開，直至重設。',
   r'In an electromagnetic circuit breaker, the current flows to an appliance through contacts, a soft-iron strip and the coil of an electromagnet. Normally a spring keeps the contacts touching. When the current exceeds 15 A, the electromagnet pulls the soft-iron strip away, the contacts separate and the circuit is broken; a catch keeps them apart until the breaker is reset.',
   [P(2, 3, r'解釋為甚麼電流超過 15 A 時斷路器才會切斷電路。', r'Explain why the breaker trips only when the current exceeds 15 A.',
      r'電磁鐵的磁場隨電流增大而增強 (1)；只有當電流超過 15 A，磁力才足以克服彈簧的力把軟鐵條吸開 (1)',
      r'The field of the electromagnet increases with the current (1); only above 15 A is the magnetic pull large enough to overcome the spring and pull the strip away (1)', '1+1'),
    P(1, 2, r'若減少線圈的匝數，斷路器切斷電路的電流會怎樣改變？', r'How would the tripping current change if the coil had fewer turns?',
      r'增大（需要較大電流才產生同樣強的磁場）', r'It increases (a larger current is needed for the same field)', '1A'),
    P(1, 2, r'寫出斷路器比保險絲優勝的一點。', r'State one advantage of a circuit breaker over a fuse.',
      r'可以重設再用，不用更換（或：反應較快）。', r'It can be reset and reused instead of being replaced (or: it acts faster).', '1')])

# SQ-F
n_f = 1600
Is = [0.50, 1.00, 1.50, 2.00, 2.50]
Bs = [MU0 * n_f * i * 1e3 for i in Is]
Bs_str = [sf(b, 2) for b in Bs]
k = float(Bs_str[-1]) / 2.50
nfit = k * 1e-3 / MU0
B32 = k * 3.2
rows_zh = [['$I$ / A'] + ['%.2f' % i for i in Is], ['$B$ / mT'] + Bs_str]
sq(2, r'下表列出一個長螺線管在不同電流 $I$ 時，管內中央的磁場 $B$（只計螺線管電流產生的磁場）：\par\medskip{\centering ' + tab(rows_zh, '|c|c|c|c|c|c|') + r'\par}' + MUZ,
   r'The table gives the field $B$ at the centre of a long solenoid (due to the solenoid current only) for different currents $I$:\par\medskip{\centering ' + tab(rows_zh, '|c|c|c|c|c|c|') + r'\par}' + MUE,
   [P(2, 3, r'用表中數據說明 $B$ 與 $I$ 成正比。', r'Use the data to show that $B$ is directly proportional to $I$.',
      r'計算 $\dfrac{B}{I}$：各組約為 %s mT A$^{-1}$（常數） (1)；所以 $B\propto I$ (1)（或：$I$ 加倍時 $B$ 亦加倍）' % sf(k, 2),
      r'Find $\dfrac{B}{I}$: each pair gives about %s mT A$^{-1}$ (constant) (1), so $B\propto I$ (1) (or: when $I$ doubles, $B$ doubles)' % sf(k, 2), '1+1'),
    P(2, 3, r'求螺線管每米的匝數。', r'Find the number of turns per metre of the solenoid.',
      r'$\dfrac{B}{I}=\mu_0n$，$n=\dfrac{%s\times10^{-3}}{4\pi\times10^{-7}}$ (1M) $\approx%s$ m$^{-1}$ (1A)' % (sf(k, 2), sf(nfit)),
      r'$\dfrac{B}{I}=\mu_0n$, $n=\dfrac{%s\times10^{-3}}{4\pi\times10^{-7}}$ (1M) $\approx%s$ m$^{-1}$ (1A)' % (sf(k, 2), sf(nfit)), '1M+1A'),
    P(1, 1, r'預測電流為 3.2 A 時管內的磁場。', r'Predict the field inside when the current is 3.2 A.',
      r'$%s\times3.2\approx%s$ mT' % (sf(k, 2), sf(B32, 2)), r'$%s\times3.2\approx%s$ mT' % (sf(k, 2), sf(B32, 2)), '1A')])

# SQ-G
Bt, Imax, l, dw = 2.0e-3, 1.5, 0.20, 0.30e-3
Nn = Bt * l / (MU0 * Imax)
Nmax = l / dw
sq(3, r'一名技術員要用一條長 0.20 m 的膠管繞成螺線管，在管內產生 2.0 mT 的磁場。可用的電源最多只能供應 1.5 A。他用直徑 0.30 mm 的漆包線（漆的厚度可略）。' + MUZ,
   r'A technician wants to wind a solenoid on a plastic tube 0.20 m long to give a field of 2.0 mT inside. The power supply can give at most 1.5 A. He uses enamelled wire of diameter 0.30 mm (enamel thickness negligible).' + MUE,
   [P(2, 2, r'在電流為 1.5 A 時，螺線管最少要有多少匝？', r'What is the minimum number of turns needed when the current is 1.5 A?',
      r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{2.0\times10^{-3}\times0.20}{4\pi\times10^{-7}\times1.5}$ (1M) $=%s$，即最少 %d 匝 (1A)' % (sf(Nn), math.ceil(Nn)),
      r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{2.0\times10^{-3}\times0.20}{4\pi\times10^{-7}\times1.5}$ (1M) $=%s$, i.e. at least %d turns (1A)' % (sf(Nn), math.ceil(Nn)), '1M+1A'),
    P(2, 3, r'若只繞一層，相鄰各匝互相緊貼，最多可繞多少匝？由此判斷只繞一層是否足夠。', r'If only one close-packed layer is wound, what is the maximum number of turns? Hence decide whether one layer is enough.',
      r'最多 $\dfrac{0.20}{0.30\times10^{-3}}\approx%d$ 匝 (1)；%d $>$ %d，一層已足夠 (1)' % (int(Nmax), int(Nmax), math.ceil(Nn)),
      r'At most $\dfrac{0.20}{0.30\times10^{-3}}\approx%d$ turns (1); %d $>$ %d, so one layer is enough (1)' % (int(Nmax), int(Nmax), math.ceil(Nn)), '1+1'),
    P(1, 2, r'技術員改用一條長 0.40 m 的膠管（電流及導線不變），一層仍足夠嗎？', r'If he uses a tube 0.40 m long instead (same current and wire), is one layer still enough?',
      r'足夠：所需匝數及可繞匝數都加倍（每米所需匝數 %s 不變，少於每米可繞的 %d 匝）' % (sf(Nn / l), int(1 / dw)),
      r'Yes: both the turns needed and the turns that fit double (the %s turns per metre needed is unchanged and is less than %d per metre)' % (sf(Nn / l), int(1 / dw)), '1')])

# SQ-H
sq(1, r'圖示由一個螺線管的 Q 端觀看到的線圈，箭咀表示電流的方向。',
   r'The figure shows the coil of a solenoid as seen from end Q. The arrows show the direction of the current.',
   [P(1, 1, r'Q 端是 N 極還是 S 極？', r'Is end Q an N-pole or an S-pole?', r'N 極', r'N-pole', '1A'),
    P(1, 2, r'說明你如何得出 (a) 的答案。', r'Explain how you obtained your answer to (a).',
      r'由 Q 端觀看電流逆時針（或：用右手握拳定則，四指沿電流方向，拇指指向 Q）', r'The current looks anticlockwise from Q (or: right-hand grip rule, fingers along the current, thumb points to Q)', '1'),
    P(1, 2, r'把一條軟鐵棒放入螺線管內，管內的磁場會怎樣？', r'What happens to the field inside when a soft-iron rod is put into the solenoid?',
      r'磁場大大增強（方向不變）', r'It becomes much stronger (same direction)', '1A')],
   **figs(F_end, 'acw', 'Q'))

# SQ-I
s1, s2 = sol_sign('a', 'R'), sol_sign('a', 'R')
qq, rr = pole(s1, 'R'), pole(s2, 'L')
assert (qq, rr) == ('N', 'S')
sq(2, r'兩個相同的螺線管放在同一軸線上，分別接到不同的電源，箭咀表示引線中電流的方向，虛線表示線圈在後方的部分。Q 和 R 是兩螺線管相對的兩端。',
   r'Two identical solenoids are placed on the same axis and connected to separate supplies. The arrows show the current in the leads and the dashed lines show the parts of the coils at the back. Q and R are the facing ends.',
   [P(2, 2, r'寫出 Q 端和 R 端的極性。', r'State the polarities of ends Q and R.', r'Q：N 極 (1)；R：S 極 (1)', r'Q: N-pole (1); R: S-pole (1)', '1+1'),
    P(1, 1, r'兩螺線管互相吸引還是互相排斥？', r'Do the solenoids attract or repel each other?', r'互相吸引（異極相吸）', r'Attract (unlike poles)', '1A'),
    P(1, 2, r'若只把右邊螺線管的電流反向，結果會怎樣？', r'What happens if only the current in the right-hand solenoid is reversed?',
      r'R 變為 N 極，兩螺線管互相排斥', r'R becomes an N-pole and the solenoids repel', '1A')],
   **figs(F_two_sol, 'a', 'R', 'a', 'R'))

# SQ-J
sq(1, r'一個圓形線圈平放在紙面上，載有如圖所示方向的電流 $I$。O 是線圈的中心。',
   r'A circular coil lies flat on the paper and carries a current $I$ in the direction shown. O is the centre of the coil.',
   [P(1, 1, r'電流在 O 點產生的磁場是出紙還是入紙？', r'Is the field at O due to the current out of or into the paper?', r'入紙（電流順時針）', r'Into the paper (current clockwise)', '1A'),
    P(1, 1, r'線圈面向讀者的一面相當於 N 極還是 S 極？', r'Does the face of the coil towards the reader act as an N-pole or an S-pole?', r'S 極', r'S-pole', '1A'),
    P(2, 2, r'寫出兩個方法增強 O 點的磁場（不改變線圈的位置）。', r'State two ways to increase the field at O (without moving the coil).',
      r'增大電流；增加匝數（或：用半徑較小的線圈）。每項 1 分', r'Increase the current; increase the number of turns (or: use a smaller radius). 1 mark each', '1+1')],
   **figs(F_flat, 'cw'))

# SQ-K
V, Rc, Rmax, N, l = 12.0, 6.0, 18.0, 1500, 0.60
Ihi, Ilo = V / Rc, V / (Rc + Rmax)
Bhi, Blo = MU0 * N * Ihi / l, MU0 * N * Ilo / l
sq(3, r'一個長 0.60 m、1500 匝的螺線管，線圈電阻是 6.0 $\Omega$。它與一個可變電阻器（0 至 18 $\Omega$）串聯，接到一個 12 V、內阻可略的直流電源。' + MUZ,
   r'A solenoid of length 0.60 m and 1500 turns has a coil resistance of 6.0 $\Omega$. It is connected in series with a variable resistor (0 to 18 $\Omega$) to a 12 V d.c. supply of negligible internal resistance.' + MUE,
   [P(2, 3, r'求管內磁場的最大值。', r'Find the maximum field inside the solenoid.',
      r'可變電阻 = 0：$I=\dfrac{12}{6.0}=%s$ A (1M)；$B=\dfrac{\mu_0NI}{l}=%s$ (1A)' % (sf(Ihi), mT(Bhi)),
      r'Variable resistor = 0: $I=\dfrac{12}{6.0}=%s$ A (1M); $B=\dfrac{\mu_0NI}{l}=%s$ (1A)' % (sf(Ihi), mT(Bhi)), '1M+1A'),
    P(2, 3, r'求管內磁場的最小值。', r'Find the minimum field inside the solenoid.',
      r'可變電阻 = 18 $\Omega$：$I=\dfrac{12}{6.0+18}=%s$ A (1M)；$B=%s$ (1A)' % (sf(Ilo), mT(Blo)),
      r'Variable resistor = 18 $\Omega$: $I=\dfrac{12}{6.0+18}=%s$ A (1M); $B=%s$ (1A)' % (sf(Ilo), mT(Blo)), '1M+1A'),
    P(1, 2, r'線圈長時間通電後變熱，電阻增加。管內的磁場會怎樣？解釋。', r'After a long time the coil warms up and its resistance increases. What happens to the field inside? Explain.',
      r'減弱：電阻增加令電流減少，而 $B\propto I$', r'It decreases: the higher resistance reduces the current, and $B\propto I$', '1')])

# SQ-L
sg = sol_sign('b', 'R')
assert pole(sg, 'R') == 'S'
sq(1, r'圖示一部起重機的電磁鐵：線圈繞在豎直的軟鐵芯上，箭咀表示引線中電流的方向，虛線表示線圈在後方的部分。Q 是鐵芯的下端，下方是一塊鋼板。',
   r'The figure shows the electromagnet of a crane: a coil wound on a vertical soft-iron core. The arrows show the current in the leads and the dashed lines show the parts of the coil at the back. Q is the lower end of the core, above a steel plate.',
   [P(1, 1, r'Q 端是 N 極還是 S 極？', r'Is end Q an N-pole or an S-pole?', r'S 極', r'S-pole', '1A'),
    P(1, 1, r'鋼板的上表面被感應出甚麼磁極？', r'What pole is induced on the top surface of the steel plate?', r'N 極', r'N-pole', '1A'),
    P(1, 2, r'解釋為甚麼切斷電流後，鋼板會掉下。', r'Explain why the plate falls when the current is switched off.',
      r'沒有電流，軟鐵芯失去磁性，不再吸引鋼板（鋼板的重量令它掉下）', r'With no current the soft-iron core loses its magnetism and no longer attracts the plate, so its weight makes it fall', '1')],
   **figs(vsol, 'b', 'R', True, 5, ('P', 'Q'), False, True))

# SQ-M
Pw, V = 3.6, 24.0
Ih = Pw / V
sq(2, r'一扇防火門平時由一個電磁鐵吸住而保持打開。電磁鐵的額定值是「24 V，3.6 W」，線圈繞在軟鐵芯上。火警鐘響起時，系統切斷電磁鐵的電流，門便由閉門器自動關上。',
   r'A fire door is normally held open by an electromagnet rated “24 V, 3.6 W”, with its coil wound on a soft-iron core. When the fire alarm sounds, the system cuts the current to the electromagnet and a door closer shuts the door.',
   [P(1, 2, r'求電磁鐵正常運作時線圈中的電流。', r'Find the current in the coil when the electromagnet works normally.',
      r'$I=\dfrac{P}{V}=\dfrac{3.6}{24}=%s$ A' % sf(Ih, 2), r'$I=\dfrac{P}{V}=\dfrac{3.6}{24}=%s$ A' % sf(Ih, 2), '1A'),
    P(1, 2, r'為甚麼鐵芯要用軟鐵？', r'Why must the core be made of soft iron?',
      r'軟鐵在電流切斷後立即失去磁性，門可以關上', r'Soft iron loses its magnetism as soon as the current stops, so the door can close', '1'),
    P(2, 3, r'有人建議改為「通電時才把門關上」。解釋為甚麼原本的設計較安全。', r'Someone suggests changing the design so that a current is needed to close the door. Explain why the original design is safer.',
      r'火災時電源可能中斷 (1)；原設計在停電時電磁鐵自動失去磁性，門一定會關上（失效安全）；建議的設計在停電時門不能關上 (1)',
      r'A fire may cut off the power supply (1); in the original design a power cut makes the electromagnet lose its magnetism so the door always closes (fail-safe), whereas the suggested design could not close the door without power (1)', '1+1')])

# SQ-N
wires = xsec_wires('x')
assert dir2d(field2d(wires, (1.375, 0))) == 'L' and dir2d(field2d(wires, (1.375, 1.35))) == 'R'
sq(2, r'圖示一個長螺線管沿軸剖開的截面。上排導線的電流入紙，下排導線的電流出紙。P 在管內軸上，Q 在上排導線中部的正上方。X 和 Y 是螺線管的兩端。',
   r'The figure shows a section of a long solenoid cut along its axis. The current in the upper row is into the paper and in the lower row out of the paper. P is on the axis inside; Q is just above the middle of the upper row. X and Y are the ends of the solenoid.',
   [P(1, 1, r'寫出 P 點的磁場方向。', r'State the direction of the field at P.', r'向左（由 Y 指向 X）', r'To the left (from Y towards X)', '1A'),
    P(1, 1, r'哪一端是 N 極？', r'Which end is the N-pole?', r'X 端', r'End X', '1A'),
    P(2, 3, r'比較 P 點和 Q 點的磁場強度及方向，並解釋。', r'Compare the strength and direction of the field at P and at Q, and explain.',
      r'P 點較強、Q 點較弱 (1)；兩點方向相反（Q 點向右），因為管內磁場線集中而平行，管外的磁場線散開並由 N 極繞回 S 極 (1)',
      r'The field at P is stronger and that at Q weaker (1); they are in opposite directions (to the right at Q) because inside the field lines are concentrated and parallel, while outside they spread out and return from N to S (1)', '1+1')],
   **figs(F_xsec, 'x', pts=(('P', 1.375, 0, 'south west'), ('Q', 1.375, 1.35, 'south west')), ends=('X', 'Y')))

# SQ-O
BE, n_o = 3.0e-5, 1000
Io = BE / (MU0 * n_o)
sq(3, r'一個長螺線管水平放置，每米有 1000 匝，軸線沿南北方向（磁子午線）。一個小指南針放在管內中央，未通電時指南針的 N 極指向北。該處地磁場的水平分量是 $3.0\times10^{-5}$ T。' + MUZ,
   r'A long solenoid with 1000 turns per metre lies horizontally with its axis north–south (along the magnetic meridian). A small compass is placed at the centre inside it; with no current, the N-pole of the compass points north. The horizontal component of the Earth’s field there is $3.0\times10^{-5}$ T.' + MUE,
   [P(2, 2, r'線圈中的電流要多大，才可令管內的總磁場水平分量為零？', r'What current is needed to make the horizontal component of the total field inside zero?',
      r'$\mu_0nI=3.0\times10^{-5}$ (1M)；$I=\dfrac{3.0\times10^{-5}}{4\pi\times10^{-7}\times1000}=%s$ A（%s mA） (1A)' % (sci(Io), sf(Io * 1e3)),
      r'$\mu_0nI=3.0\times10^{-5}$ (1M); $I=\dfrac{3.0\times10^{-5}}{4\pi\times10^{-7}\times1000}=%s$ A (%s mA) (1A)' % (sci(Io), sf(Io * 1e3)), '1M+1A'),
    P(1, 2, r'此時螺線管哪一端（北端或南端）是 N 極？', r'Which end of the solenoid (north or south) must then be the N-pole?',
      r'南端：管內磁場須指向南，與地磁場相反', r'The south end: the field inside must point south, opposite to the Earth’s field', '1A'),
    P(2, 3, r'若把電流增至 (a) 的兩倍（方向不變），指南針會怎樣？解釋。', r'If the current is doubled from the value in (a) (same direction), what happens to the compass? Explain.',
      r'螺線管的磁場是地磁場的兩倍，總磁場指向南，大小與原來地磁場相同 (1)；指南針轉 $180^\circ$，N 極指向南 (1)',
      r'The solenoid’s field is twice the Earth’s, so the total field points south with the same size as the Earth’s field alone (1); the compass turns through $180^\circ$ and its N-pole points south (1)', '1+1')])

# SQ-P
sg = sol_sign('a', 'R')
assert pole(sg, 'R') == 'N'
sq(1, r'一名學生想把一條鋼棒磁化。她把鋼棒放入一個螺線管內，接通電池一會兒，然後切斷電流（如圖，虛線表示線圈在後方的部分）。X 和 Y 是鋼棒的兩端。',
   r'A student wants to magnetise a steel bar. She puts the bar inside a solenoid, connects the cell for a short time and then switches off (see the figure; the dashed lines show the parts of the coil at the back). X and Y are the ends of the bar.',
   [P(1, 1, r'取出鋼棒後，Y 端是 N 極還是 S 極？', r'After the bar is taken out, is end Y an N-pole or an S-pole?', r'N 極', r'N-pole', '1A'),
    P(1, 2, r'為甚麼要用鋼棒而不用軟鐵棒來製造永久磁鐵？', r'Why is a steel bar used rather than a soft-iron bar to make a permanent magnet?',
      r'鋼被磁化後能保留磁性；軟鐵在電流切斷後便失去磁性', r'Steel keeps its magnetism after being magnetised; soft iron loses it when the current stops', '1'),
    P(1, 2, r'描述如何用一塊已知極性的棒磁鐵，確定 Y 端的極性。', r'Describe how to use a bar magnet of known polarity to check the polarity of end Y.',
      r'把棒磁鐵的 N 極移近 Y 端，若互相排斥，Y 便是 N 極（只有排斥才可確定極性）', r'Bring the N-pole of the bar magnet near Y; if they repel, Y is an N-pole (only repulsion confirms polarity)', '1')],
   **figs(F_sol, wind='a', bat='L+', core=True))

# SQ-Q
L_w, dwire, rho, N, l, V = 23.6, 0.50e-3, 1.7e-8, 500, 0.40, 3.0
A = math.pi * (dwire / 2) ** 2
Rw = rho * L_w / A
Iq = V / Rw
Bq = MU0 * N * Iq / l
sq(3, r'一名學生用 23.6 m 長、直徑 0.50 mm 的銅線繞成一個 500 匝、長 0.40 m 的螺線管。銅的電阻率是 $1.7\times10^{-8}\ \Omega$ m。螺線管接到一個 3.0 V、內阻可略的電池。忽略連接導線的電阻。' + MUZ,
   r'A student uses 23.6 m of copper wire of diameter 0.50 mm to make a solenoid of 500 turns and length 0.40 m. The resistivity of copper is $1.7\times10^{-8}\ \Omega$ m. The solenoid is connected to a 3.0 V battery of negligible internal resistance. Neglect the resistance of the connecting wires.' + MUE,
   [P(2, 3, r'求線圈的電阻。', r'Find the resistance of the coil.',
      r'$A=\pi(0.25\times10^{-3})^2=%s$ m$^2$；$R=\dfrac{\rho l}{A}$ (1M) $=%s\ \Omega$ (1A)' % (sci(A), sf(Rw)),
      r'$A=\pi(0.25\times10^{-3})^2=%s$ m$^2$; $R=\dfrac{\rho l}{A}$ (1M) $=%s\ \Omega$ (1A)' % (sci(A), sf(Rw)), '1M+1A'),
    P(3, 3, r'求線圈中的電流及管內近中央處的磁場。', r'Find the current in the coil and the field near the centre inside.',
      r'$I=\dfrac{3.0}{%s}=%s$ A (1A)；$B=\dfrac{\mu_0NI}{l}$ (1M) $=%s$ (1A)' % (sf(Rw), sf(Iq), mT(Bq)),
      r'$I=\dfrac{3.0}{%s}=%s$ A (1A); $B=\dfrac{\mu_0NI}{l}$ (1M) $=%s$ (1A)' % (sf(Rw), sf(Iq), mT(Bq)), '1A+1M+1A')])

# SQ-R
Rc, Vc = 150, 6.0
Ir = Vc / Rc
sq(2, r'圖示一個繼電器。線圈的電阻是 150 $\Omega$，接到一個 6.0 V 的控制電路（內阻可略，內有開關 S）；觸點接到一部 220 V 電動機的電路。',
   r'The figure shows a relay. The coil has a resistance of 150 $\Omega$ and is connected to a 6.0 V control circuit (negligible internal resistance, with switch S); the contacts are in the circuit of a 220 V motor.',
   [P(1, 2, r'S 閉合時，求線圈中的電流。', r'Find the current in the coil when S is closed.',
      r'$I=\dfrac{6.0}{150}=%s$ A（%s mA）' % (sf(Ir, 2), sf(Ir * 1e3, 2)), r'$I=\dfrac{6.0}{150}=%s$ A (%s mA)' % (sf(Ir, 2), sf(Ir * 1e3, 2)), '1A'),
    P(1, 2, r'觸點閉合時，電動機中的電流遠大於 (a) 的電流。為甚麼繼電器仍能控制電動機？', r'When the contacts are closed, the motor current is far larger than the current in (a). Why can the relay still control the motor?',
      r'線圈只須產生足夠磁場吸下銜鐵；電動機的大電流只流經觸點，不經線圈', r'The coil only needs enough field to pull the armature; the large motor current flows through the contacts, not the coil', '1'),
    P(2, 3, r'解釋斷開 S 後，電動機為何會停止。', r'Explain why the motor stops when S is opened.',
      r'線圈沒有電流，軟鐵芯失去磁性 (1)；彈簧把銜鐵拉起，觸點分開，電動機電路斷開 (1)',
      r'No current flows in the coil, so the soft-iron core loses its magnetism (1); the spring pulls the armature up, the contacts separate and the motor circuit is broken (1)', '1+1')],
   **figs(F_relay, 'relay'))

# SQ-S
turns = [20, 40, 60, 80]
clips = [3, 6, 9, 12]
rows = [[r'匝數', '20', '40', '60', '80'], [r'萬字夾數目', '3', '6', '9', '12']]
rows_en = [[r'number of turns', '20', '40', '60', '80'], [r'number of clips', '3', '6', '9', '12']]
sq(2, r'一名學生研究電磁鐵的匝數對其吸起萬字夾數目的影響。他把不同匝數的線圈繞在同一口鐵釘上（線圈長度相同），結果如下：\par\medskip{\centering ' + tab(rows, '|l|c|c|c|c|') + r'\par}',
   r'A student investigates how the number of turns of an electromagnet affects the number of paper clips it picks up. Coils of different numbers of turns are wound on the same iron nail (same coil length). The results are:\par\medskip{\centering ' + tab(rows_en, '|l|c|c|c|c|') + r'\par}',
   [P(1, 2, r'從結果可得出甚麼結論？', r'What conclusion can be drawn from the results?',
      r'萬字夾數目與匝數成正比（匝數越多，電磁鐵越強）', r'The number of clips is directly proportional to the number of turns (more turns, stronger electromagnet)', '1A'),
    P(2, 2, r'寫出兩個在實驗中須保持不變的變量。', r'State two variables that must be kept constant in the experiment.',
      r'電流；鐵釘（鐵芯）；線圈長度；萬字夾的大小（任何兩項，每項 1 分）', r'The current; the nail (core); the length of the coil; the size of the clips (any two, 1 mark each)', '1+1'),
    P(1, 1, r'預測線圈有 50 匝時，電磁鐵約可吸起多少個萬字夾。', r'Predict roughly how many clips the electromagnet picks up with 50 turns.',
      r'約 7 至 8 個（$50\times\dfrac{3}{20}=7.5$）', r'About 7 to 8 ($50\times\dfrac{3}{20}=7.5$)', '1A')])

# SQ-T
sg = sol_sign('b', 'L')
assert pole(sg, 'R') == 'N'
sq(1, r'圖示一個載電流的螺線管，箭咀表示引線中電流的方向，虛線表示線圈在後方的部分。',
   r'The figure shows a current-carrying solenoid. The arrows show the current in the leads and the dashed lines show the parts of the coil at the back.',
   [P(2, 3, r'在圖上繪畫螺線管內外的磁場線（最少五條），並標示方向。', r'On the figure, sketch the magnetic field lines inside and outside the solenoid (at least five lines) and mark their directions.',
      r'管內：平行、等距、沿軸的直線 (1)；管外：由 Y 端繞到 X 端的閉合曲線，圖樣與棒磁鐵相似；管內箭咀由 X 指向 Y (1)',
      r'Inside: parallel, evenly spaced lines along the axis (1); outside: loops from end Y round to end X, like a bar magnet, with the arrows inside pointing from X to Y (1)', '1+1'),
    P(1, 1, r'哪一端是 N 極？', r'Which end is the N-pole?', r'Y 端', r'End Y', '1A')],
   **figs(F_sol, wind='b', cur='L'))

# SQ-U
NP, lP, IP = 400, 0.25, 1.5
NQ, lQ, IQ = 1200, 0.50, 0.80
BP, BQ = MU0 * NP * IP / lP, MU0 * NQ * IQ / lQ
rows = [['', r'匝數', r'長度 / m', r'電流 / A'], ['P', '400', '0.25', '1.5'], ['Q', '1200', '0.50', '0.80']]
rows_en = [['', r'turns', r'length / m', r'current / A'], ['P', '400', '0.25', '1.5'], ['Q', '1200', '0.50', '0.80']]
sq(2, r'下表列出兩個長螺線管 P 和 Q 的資料。\par\medskip{\centering ' + tab(rows, '|c|c|c|c|') + r'\par}' + MUZ,
   r'The table gives data for two long solenoids P and Q.\par\medskip{\centering ' + tab(rows_en, '|c|c|c|c|') + r'\par}' + MUE,
   [P(2, 2, r'計算 P 內的磁場。', r'Calculate the field inside P.',
      r'$B_P=\dfrac{4\pi\times10^{-7}\times400\times1.5}{0.25}$ (1M) $=%s$ (1A)' % mT(BP), r'$B_P=\dfrac{4\pi\times10^{-7}\times400\times1.5}{0.25}$ (1M) $=%s$ (1A)' % mT(BP), '1M+1A'),
    P(2, 2, r'不用計算 Q 內磁場的數值，求 $B_Q:B_P$。', r'Without calculating the value of the field in Q, find $B_Q:B_P$.',
      r'$\dfrac{B_Q}{B_P}=\dfrac{1200\times0.80/0.50}{400\times1.5/0.25}$ (1M) $=\dfrac{1920}{2400}=%s$，即 4 : 5 (1A)' % sf(BQ / BP, 2),
      r'$\dfrac{B_Q}{B_P}=\dfrac{1200\times0.80/0.50}{400\times1.5/0.25}$ (1M) $=\dfrac{1920}{2400}=%s$, i.e. 4 : 5 (1A)' % sf(BQ / BP, 2), '1M+1A')])

# SQ-V
N1, l1, I1 = 600, 0.50, 2.0   # 外
N2, l2, I2 = 900, 0.50, 1.0   # 內（反向）
B1, B2 = MU0 * N1 * I1 / l1, MU0 * N2 * I2 / l2
I2z = B1 * l2 / (MU0 * N2)
sq(3, r'一個較細的長螺線管 Y 同軸地放在一個較粗的長螺線管 X 內，兩者長度都是 0.50 m。X 有 600 匝，載有 2.0 A 的電流；Y 有 900 匝，載有 1.0 A 的電流，Y 中電流環繞的方向與 X 中的相反。' + MUZ,
   r'A thinner long solenoid Y is placed coaxially inside a wider long solenoid X; both are 0.50 m long. X has 600 turns and carries 2.0 A; Y has 900 turns and carries 1.0 A, with the current in Y circulating in the opposite sense to that in X.' + MUE,
   [P(2, 2, r'分別計算 X 和 Y 各自在其管內產生的磁場。', r'Calculate the field produced inside each solenoid by X alone and by Y alone.',
      r'$B_X=%s$ (1A)；$B_Y=%s$ (1A)' % (mT(B1), mT(B2)), r'$B_X=%s$ (1A); $B_Y=%s$ (1A)' % (mT(B1), mT(B2)), '1A+1A'),
    P(2, 2, r'求 Y 內近中央處的合磁場，並說明其方向。', r'Find the resultant field near the centre inside Y and state its direction.',
      r'兩磁場方向相反：$B=\dfrac{4\pi\times10^{-7}\times(600\times2.0-900\times1.0)}{0.50}$ (1M) $=%s$ mT，方向與 X 的磁場相同 (1A)' % sf((B1 - B2) * 1e3),
      r'The fields are opposite: $B=\dfrac{4\pi\times10^{-7}\times(600\times2.0-900\times1.0)}{0.50}$ (1M) $=%s$ mT, in the direction of the field of X (1A)' % sf((B1 - B2) * 1e3), '1M+1A'),
    P(2, 2, r'Y 中的電流要改為多少，Y 內的合磁場才會是零？', r'What current in Y would make the resultant field inside Y zero?',
      r'$\dfrac{\mu_0N_YI_Y}{l}=%s$ (1M)；$I_Y=\dfrac{600\times2.0}{900}=%s$ A (1A)' % (mT(B1), sf(I2z)),
      r'$\dfrac{\mu_0N_YI_Y}{l}=%s$ (1M); $I_Y=\dfrac{600\times2.0}{900}=%s$ A (1A)' % (mT(B1), sf(I2z)), '1M+1A')])

# SQ-W
sg = sol_sign('b', 'L')   # bat 'R+' → cur 'L'
assert pole(sg, 'R') == 'N'
sq(1, r'一個螺線管接到一個電池，如圖所示（虛線表示線圈在後方的部分）。',
   r'A solenoid is connected to a cell as shown (the dashed lines show the parts of the coil at the back).',
   [P(1, 1, r'在 X 端觀看，線圈中的電流沿順時針還是逆時針方向？', r'Viewed from end X, is the current in the coil clockwise or anticlockwise?', r'順時針', r'Clockwise', '1A'),
    P(1, 1, r'哪一端是 N 極？', r'Which end is the N-pole?', r'Y 端', r'End Y', '1A'),
    P(1, 2, r'寫出一個方法，令螺線管的兩極對調。', r'State one way to swap the poles of the solenoid.', r'把電池的兩極對調（令電流反向）', r'Reverse the cell (reverse the current)', '1')],
   **figs(F_sol, wind='b', bat='R+'))

# SQ-X
sq(2, r'電鈴內有一個繞在軟鐵芯上的電磁鐵。一塊軟鐵片裝在彈簧片上，彈簧片頂端有一個小錘。平時彈簧片碰着一枝接觸螺絲，電路經彈簧片和接觸螺絲接通。',
   r'An electric bell has an electromagnet wound on a soft-iron core. A soft-iron strip is fixed to a springy metal strip with a small hammer at its top. Normally the springy strip touches a contact screw, which completes the circuit.',
   [P(2, 3, r'按下按鈕後，解釋為甚麼小錘會敲鐘。', r'Explain why the hammer hits the gong when the button is pressed.',
      r'電流流過線圈，鐵芯成為電磁鐵 (1)；電磁鐵吸引軟鐵片，小錘被拉向鐘敲擊 (1)', r'Current flows in the coil and the core becomes an electromagnet (1); it attracts the soft-iron strip, pulling the hammer onto the gong (1)', '1+1'),
    P(2, 3, r'解釋為甚麼按着按鈕時，電鈴會連續響起。', r'Explain why the bell keeps ringing while the button is held down.',
      r'軟鐵片被吸時彈簧片離開接觸螺絲，電路斷開，電磁鐵失去磁性 (1)；彈簧片彈回，再碰接觸螺絲，電路又接通，過程不斷重複 (1)',
      r'When the strip is attracted the springy strip leaves the contact screw, the circuit breaks and the electromagnet loses its magnetism (1); the strip springs back, touches the screw, the circuit is completed again and the cycle repeats (1)', '1+1'),
    P(1, 2, r'若改用交流電源，電鈴能否運作？解釋。', r'Would the bell work on an a.c. supply? Explain.',
      r'能：無論電流方向如何，電磁鐵都吸引軟鐵片', r'Yes: the electromagnet attracts the soft-iron strip whichever way the current flows', '1')])

# SQ-Y
sq(2, r'回收廠用一部電磁鐵把鋼罐從鋁罐中分開：輸送帶把混合的罐運到電磁鐵下面，鋼罐被吸起，鋁罐留在輸送帶上；電磁鐵移到收集箱上方時便切斷電流。',
   r'A recycling plant uses an electromagnet to separate steel cans from aluminium cans. A conveyor belt carries the mixed cans under the electromagnet; the steel cans are lifted while the aluminium cans stay on the belt. The current is switched off when the electromagnet is over a collecting bin.',
   [P(1, 2, r'為甚麼只有鋼罐被吸起？', r'Why are only the steel cans lifted?',
      r'鋼是磁性物質，被磁化後受吸引；鋁不是磁性物質', r'Steel is a magnetic material and is magnetised and attracted; aluminium is not magnetic', '1'),
    P(1, 2, r'為甚麼電磁鐵的鐵芯要用軟鐵？', r'Why should the core of the electromagnet be soft iron?',
      r'切斷電流後軟鐵立即失去磁性，鋼罐便掉進收集箱', r'Soft iron loses its magnetism as soon as the current is off, so the steel cans drop into the bin', '1'),
    P(2, 2, r'有些較重的鋼罐吸不起。寫出兩個方法改善。', r'Some heavier steel cans are not lifted. State two ways to improve this.',
      r'增大電流；增加線圈的匝數（每單位長度）。每項 1 分', r'Increase the current; increase the number of turns (per unit length). 1 mark each', '1+1')])

# SQ-Z（指南針偏轉，與地磁場合成）
n_z, I_z, BE_z = 500, 0.050, 2.0e-5
Bs_z = MU0 * n_z * I_z
th_z = math.degrees(math.atan(Bs_z / BE_z))
I45 = BE_z / (MU0 * n_z)
assert sol_sign('a', 'R') > 0   # 管內磁場向右（向東）


def F_compass(L):
    zh = L == 'zh'
    b = sol(wind='a', cur='R', ends=None)
    b += r'\draw[thick,fill=white] (1.65,0) circle (0.34);'
    b += r'\fill[black] (1.59,0) -- (1.71,0) -- (1.65,0.3) -- cycle; \draw[fill=white] (1.59,0) -- (1.71,0) -- (1.65,-0.3) -- cycle;'
    b += r'\draw[thick,%s] (4.6,-0.6) -- (4.6,0.6) node[above] {%s};' % (AR, '北' if zh else 'N')
    b += r'\node[below,align=center,font=\footnotesize] at (1.65,-1.6) {%s};' % ('（俯視圖，指南針在管內中央）' if zh else '(top view; compass at the centre inside)')
    return PIC + b + END


sq(3, r'一個每米 500 匝的長螺線管水平放置，軸線沿東西方向。一個小指南針放在管內中央；未通電時，指南針的 N 極指向北（圖為俯視圖）。該處地磁場的水平分量是 $2.0\times10^{-5}$ T，指向北。' + MUZ,
   r'A long solenoid with 500 turns per metre lies horizontally with its axis east–west. A small compass is placed at the centre inside it; with no current, the N-pole of the compass points north (the figure is a top view). The horizontal component of the Earth’s field there is $2.0\times10^{-5}$ T, pointing north.' + MUE,
   [P(1, 2, r'線圈中的電流是 50 mA，方向如圖。求螺線管在管內產生的磁場。', r'The current in the coil is 50 mA in the direction shown. Find the field produced inside by the solenoid.',
      r'$B_s=\mu_0nI=4\pi\times10^{-7}\times500\times0.050=%s$ T' % sci(Bs_z), r'$B_s=\mu_0nI=4\pi\times10^{-7}\times500\times0.050=%s$ T' % sci(Bs_z), '1A'),
    P(2, 3, r'指南針會向東還是向西偏轉？求指南針偏離北方的角度。', r'Does the compass turn towards the east or the west? Find the angle between the compass and north.',
      r'向東（管內磁場向東）；$\tan\theta=\dfrac{B_s}{B_E}=\dfrac{%s}{2.0\times10^{-5}}$ (1M)；$\theta=%s^\circ$ (1A)' % (sci(Bs_z), sf(th_z)),
      r'Towards the east (the field inside points east); $\tan\theta=\dfrac{B_s}{B_E}=\dfrac{%s}{2.0\times10^{-5}}$ (1M); $\theta=%s^\circ$ (1A)' % (sci(Bs_z), sf(th_z)), '1M+1A'),
    P(1, 2, r'解釋為甚麼無論電流多大，指南針都不會正指向東。', r'Explain why the compass never points exactly east, however large the current.',
      r'指南針沿合磁場方向；地磁場的北向分量一直存在，$\tan\theta$ 有限，所以 $\theta<90^\circ$', r'The compass lines up with the resultant field; the northward Earth’s field is always there, so $\tan\theta$ is finite and $\theta<90^\circ$', '1'),
    P(1, 2, r'電流要多大，指南針才會偏轉 $45^\circ$？', r'What current makes the compass turn through $45^\circ$?',
      r'$B_s=B_E$：$I=\dfrac{2.0\times10^{-5}}{4\pi\times10^{-7}\times500}=%s$ mA' % sf(I45 * 1e3), r'$B_s=B_E$: $I=\dfrac{2.0\times10^{-5}}{4\pi\times10^{-7}\times500}=%s$ mA' % sf(I45 * 1e3), '1A')],
   **figs(F_compass))

# SQ-AA
rw = [(-1.2, 0, -1), (1.2, 0, 1)]
assert dir2d(field2d(rw, (0, 0))) == 'D' and dir2d(field2d(rw, (2.1, 0))) == 'U'
sq(2, r'圖示一個圓形線圈的截面，線圈平面垂直於紙面。左邊導線的電流入紙，右邊導線的電流出紙。O 是線圈的中心，P 在線圈外右方，與兩邊導線在同一直線上。',
   r'The figure shows a section through a circular coil whose plane is perpendicular to the paper. The current in the left side is into the paper and in the right side out of the paper. O is the centre of the coil and P is outside on the right, on the same line as the two sides.',
   [P(1, 1, r'寫出 O 點的磁場方向。', r'State the direction of the field at O.', r'向下', r'Downwards', '1A'),
    P(1, 1, r'寫出 P 點的磁場方向。', r'State the direction of the field at P.', r'向上', r'Upwards', '1A'),
    P(1, 2, r'O 點和 P 點中，哪一點的磁場較強？解釋。', r'At which point, O or P, is the field stronger? Explain.',
      r'O 點：兩邊導線在 O 點的磁場同向互相加強；在 P 點兩者方向相反，部分抵消', r'At O: the fields of the two sides add at O, but at P they are opposite and partly cancel', '1')],
   **figs(F_ring_xsec, 'x', (('O', 0, 0, 'south'), ('P', 2.1, 0, 'south'))))

# SQ-AB
N, l, I = 1000, 0.50, 1.2
Bfull = MU0 * N * I / l
sq(2, r'一個長 0.50 m 的長螺線管均勻地繞有 1000 匝，中間有一個接頭，可以只把其中一半（500 匝，長 0.25 m）接到電源。' + MUZ,
   r'A long solenoid of length 0.50 m has 1000 turns wound uniformly, with a tapping at its midpoint so that only one half (500 turns, 0.25 m long) can be connected to the supply.' + MUE,
   [P(2, 2, r'把整個螺線管接上電源，電流為 1.2 A。求管內近中央處的磁場。', r'The whole solenoid is connected and the current is 1.2 A. Find the field near the centre inside.',
      r'$B=\dfrac{4\pi\times10^{-7}\times1000\times1.2}{0.50}$ (1M) $=%s$ (1A)' % mT(Bfull), r'$B=\dfrac{4\pi\times10^{-7}\times1000\times1.2}{0.50}$ (1M) $=%s$ (1A)' % mT(Bfull), '1M+1A'),
    P(2, 3, r'改為只把一半接上電源，電流仍為 1.2 A。預測通電那一半中央的磁場，並解釋。', r'Only one half is now connected, with the current still 1.2 A. Predict the field at the centre of the energised half and explain.',
      r'約 %s（不變）(1)；每單位長度的匝數仍是 2000 m$^{-1}$，$B=\mu_0nI$ 不變 (1)' % mT(Bfull), r'About %s (unchanged) (1); the turns per unit length are still 2000 m$^{-1}$, so $B=\mu_0nI$ is unchanged (1)' % mT(Bfull), '1+1')])

# SQ-AC
Bt, N, l, R = 0.80, 4000, 2.5, 0.050
Ic = Bt * l / (MU0 * N)
Pc = Ic ** 2 * R
sq(2, r'一所研究所用一個長 2.5 m、4000 匝的大型螺線管，在管內產生 0.80 T 的磁場。' + MUZ,
   r'A research laboratory uses a large solenoid of length 2.5 m and 4000 turns to produce a field of 0.80 T inside.' + MUE,
   [P(2, 2, r'求線圈中的電流。', r'Find the current in the coil.',
      r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{0.80\times2.5}{4\pi\times10^{-7}\times4000}$ (1M) $=%s$ A (1A)' % sf(Ic), r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{0.80\times2.5}{4\pi\times10^{-7}\times4000}$ (1M) $=%s$ A (1A)' % sf(Ic), '1M+1A'),
    P(2, 2, r'若線圈的電阻是 0.050 $\Omega$，求線圈的發熱功率。', r'If the coil has a resistance of 0.050 $\Omega$, find the power dissipated as heat in it.',
      r'$P=I^2R=%s^2\times0.050$ (1M) $=%s$ W (1A)' % (sf(Ic), sci(Pc)), r'$P=I^2R=%s^2\times0.050$ (1M) $=%s$ W (1A)' % (sf(Ic), sci(Pc)), '1M+1A'),
    P(1, 2, r'寫出用電阻為零的導線繞成線圈的一個好處。', r'State one advantage of winding the coil with wire of zero resistance.',
      r'線圈不會發熱，不浪費電能（可用大電流產生強磁場）', r'No heat is produced in the coil, so no energy is wasted (large currents can be used)', '1')])

# SQ-AD
sq(1, r'圖示一個未接電源的螺線管，A 和 B 是它的兩條引線（虛線表示線圈在後方的部分）。現要令 X 端成為 N 極。',
   r'The figure shows a solenoid not yet connected to a supply. A and B are its two leads (the dashed lines show the parts of the coil at the back). End X is to become an N-pole.',
   [P(1, 1, r'電池的正極應接到 A 還是 B？', r'Should the positive terminal of the cell be connected to A or B?', r'B', r'B', '1A'),
    P(1, 2, r'解釋你的答案。', r'Explain your answer.',
      r'X 為 N 極時，由 X 端觀看電流須逆時針，即前面線段電流向上，電流要由 B 流入', r'For X to be N the current must look anticlockwise from X, i.e. upwards on the front segments, so it must enter at B', '1')],
   **figs(lambda L: PIC + sol(wind='a', arrows=False) + r'\node[below] at (0,-1.5) {A}; \node[below] at (3.3,-1.5) {B};' + END))
assert pole(sol_sign('a', 'L'), 'L') == 'N'

# =====================================================================
# S 短計算（20 題）
# =====================================================================
def calcB(N, l, I):
    return MU0 * N * I / l

# S1
N, l, I = 750, 0.30, 1.2
B = calcB(N, l, I)
s(1, 2, 3, r'一個長 0.30 m 的螺線管有 750 匝，載有 1.2 A 的電流。求管內近中央處的磁場。' + MUZ,
  r'A solenoid of length 0.30 m has 750 turns and carries a current of 1.2 A. Find the field near the centre inside.' + MUE,
  r'$B=\dfrac{\mu_0NI}{l}=\dfrac{4\pi\times10^{-7}\times750\times1.2}{0.30}$ (1M) $=%s$ T（%s）(1A)' % (sci(B), mT(B)),
  r'$B=\dfrac{\mu_0NI}{l}=\dfrac{4\pi\times10^{-7}\times750\times1.2}{0.30}$ (1M) $=%s$ T (%s) (1A)' % (sci(B), mT(B)))

# S2
N, l, Bt = 400, 0.20, 1.5e-3
I = Bt * l / (MU0 * N)
s(1, 2, 3, r'一個長 0.20 m、400 匝的螺線管，要在管內產生 1.5 mT 的磁場。求所需的電流。' + MUZ,
  r'A solenoid of length 0.20 m and 400 turns is to produce a field of 1.5 mT inside. Find the current needed.' + MUE,
  r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{1.5\times10^{-3}\times0.20}{4\pi\times10^{-7}\times400}$ (1M) $=%s$ A (1A)' % sf(I),
  r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{1.5\times10^{-3}\times0.20}{4\pi\times10^{-7}\times400}$ (1M) $=%s$ A (1A)' % sf(I))

# S3
l, I, Bt = 0.45, 2.0, 4.0e-3
N = Bt * l / (MU0 * I)
s(1, 2, 3, r'一個長 0.45 m 的螺線管載有 2.0 A 的電流，管內的磁場是 4.0 mT。求螺線管的匝數。' + MUZ,
  r'A solenoid of length 0.45 m carries 2.0 A and the field inside is 4.0 mT. Find the number of turns.' + MUE,
  r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{4.0\times10^{-3}\times0.45}{4\pi\times10^{-7}\times2.0}$ (1M) $\approx%s$ 匝 (1A)' % sf(N),
  r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{4.0\times10^{-3}\times0.45}{4\pi\times10^{-7}\times2.0}$ (1M) $\approx%s$ turns (1A)' % sf(N))

# S4
n, I = 2200, 0.65   # 每厘米 22 匝
B = MU0 * n * I
s(2, 2, 3, r'一個長螺線管每厘米有 22 匝，載有 0.65 A 的電流。求管內的磁場。' + MUZ,
  r'A long solenoid has 22 turns per centimetre and carries 0.65 A. Find the field inside.' + MUE,
  r'$n=22\times100=2200$ m$^{-1}$ (1M)；$B=\mu_0nI=4\pi\times10^{-7}\times2200\times0.65=%s$ (1A)' % mT(B),
  r'$n=22\times100=2200$ m$^{-1}$ (1M); $B=\mu_0nI=4\pi\times10^{-7}\times2200\times0.65=%s$ (1A)' % mT(B))

# S5
d, I = 0.25e-3, 0.90
n = 1 / d
B = MU0 * n * I
s(2, 3, 4, r'把直徑 0.25 mm 的漆包線在膠管上緊密地繞一層（漆的厚度可略），製成長螺線管，載有 0.90 A 的電流。求管內的磁場。' + MUZ,
  r'Enamelled wire of diameter 0.25 mm is wound in a single close-packed layer on a plastic tube (enamel thickness negligible) to make a long solenoid carrying 0.90 A. Find the field inside.' + MUE,
  r'每米匝數 $n=\dfrac{1}{0.25\times10^{-3}}=4000$ m$^{-1}$ (1M)；$B=\mu_0nI=4\pi\times10^{-7}\times4000\times0.90$ (1M) $=%s$ (1A)' % mT(B),
  r'Turns per metre $n=\dfrac{1}{0.25\times10^{-3}}=4000$ m$^{-1}$ (1M); $B=\mu_0nI=4\pi\times10^{-7}\times4000\times0.90$ (1M) $=%s$ (1A)' % mT(B))

# S6
V, R, N, l = 9.0, 7.5, 1100, 0.55
I = V / R
B = calcB(N, l, I)
s(2, 3, 4, r'一個長 0.55 m、1100 匝的螺線管，線圈電阻是 7.5 $\Omega$，接到一個 9.0 V、內阻可略的電池。求管內的磁場。' + MUZ,
  r'A solenoid of length 0.55 m and 1100 turns has a coil resistance of 7.5 $\Omega$ and is connected to a 9.0 V battery of negligible internal resistance. Find the field inside.' + MUE,
  r'$I=\dfrac{9.0}{7.5}=%s$ A (1M)；$B=\dfrac{4\pi\times10^{-7}\times1100\times%s}{0.55}$ (1M) $=%s$ (1A)' % (sf(I, 2), sf(I, 2), mT(B)),
  r'$I=\dfrac{9.0}{7.5}=%s$ A (1M); $B=\dfrac{4\pi\times10^{-7}\times1100\times%s}{0.55}$ (1M) $=%s$ (1A)' % (sf(I, 2), sf(I, 2), mT(B)))

# S7
B0 = 3.6
fac = 1.5 / 0.6 * 0.8   # N ×1.5, l ×0.6, I ×0.8
s(2, 2, 3, r'一個螺線管內的磁場是 3.6 mT。改用另一個螺線管，匝數是原來的 1.5 倍，長度是原來的 0.60 倍，電流是原來的 0.80 倍。求新螺線管內的磁場。',
  r'The field inside a solenoid is 3.6 mT. Another solenoid has 1.5 times the turns, 0.60 times the length and carries 0.80 times the current. Find the field inside it.',
  r'$B\propto\dfrac{NI}{l}$：$B^\prime=3.6\times\dfrac{1.5\times0.80}{0.60}$ (1M) $=%s$ mT (1A)' % sf(B0 * fac, 2),
  r'$B\propto\dfrac{NI}{l}$: $B^\prime=3.6\times\dfrac{1.5\times0.80}{0.60}$ (1M) $=%s$ mT (1A)' % sf(B0 * fac, 2))

# S8
N, I, Bt = 300, 2.5, 2.0e-3
l = MU0 * N * I / Bt
s(2, 2, 3, r'一條軟彈簧有 300 匝，載有 2.5 A 的電流。要把它拉成多長，管內的磁場才是 2.0 mT？' + MUZ,
  r'A slinky spring has 300 turns and carries 2.5 A. To what length must it be stretched so that the field inside is 2.0 mT?' + MUE,
  r'$l=\dfrac{\mu_0NI}{B}=\dfrac{4\pi\times10^{-7}\times300\times2.5}{2.0\times10^{-3}}$ (1M) $=%s$ m (1A)' % sf(l),
  r'$l=\dfrac{\mu_0NI}{B}=\dfrac{4\pi\times10^{-7}\times300\times2.5}{2.0\times10^{-3}}$ (1M) $=%s$ m (1A)' % sf(l))

# S9
Lw, dwire, rho, N, l, V = 30.0, 0.40e-3, 1.7e-8, 800, 0.32, 2.0
A = math.pi * (dwire / 2) ** 2
Rw = rho * Lw / A
I = V / Rw
B = calcB(N, l, I)
s(3, 3, 5, r'一個 800 匝、長 0.32 m 的螺線管用 30.0 m 長、直徑 0.40 mm 的銅線繞成（銅的電阻率 $=1.7\times10^{-8}\ \Omega$ m），接到一個 2.0 V、內阻可略的電池。求管內的磁場。' + MUZ,
  r'A solenoid of 800 turns and length 0.32 m is wound from 30.0 m of copper wire of diameter 0.40 mm (resistivity of copper $=1.7\times10^{-8}\ \Omega$ m) and connected to a 2.0 V battery of negligible internal resistance. Find the field inside.' + MUE,
  r'$R=\dfrac{\rho l_w}{A}=\dfrac{1.7\times10^{-8}\times30.0}{\pi(0.20\times10^{-3})^2}=%s\ \Omega$ (1M)；$I=\dfrac{2.0}{%s}=%s$ A (1M)；$B=\dfrac{\mu_0NI}{l}=%s$ (1A)' % (sf(Rw), sf(Rw), sf(I), mT(B)),
  r'$R=\dfrac{\rho l_w}{A}=\dfrac{1.7\times10^{-8}\times30.0}{\pi(0.20\times10^{-3})^2}=%s\ \Omega$ (1M); $I=\dfrac{2.0}{%s}=%s$ A (1M); $B=\dfrac{\mu_0NI}{l}=%s$ (1A)' % (sf(Rw), sf(Rw), sf(I), mT(B)))

# S10
Rc, V, Imin = 85, 5.0, 0.030
Rmax = V / Imin - Rc
s(2, 2, 3, r'一個繼電器的線圈電阻是 85 $\Omega$，最少需要 30 mA 才能運作。線圈與一個電阻器 $R$ 串聯，接到 5.0 V、內阻可略的電源。$R$ 最大可以是多少？',
  r'A relay coil has a resistance of 85 $\Omega$ and needs at least 30 mA to operate. It is connected in series with a resistor $R$ to a 5.0 V supply of negligible internal resistance. What is the largest possible value of $R$?',
  r'總電阻 $\le\dfrac{5.0}{0.030}=%s\ \Omega$ (1M)；$R\le%s-85=%s\ \Omega$ (1A)' % (sf(V / Imin), sf(V / Imin), sf(Rmax)),
  r'Total resistance $\le\dfrac{5.0}{0.030}=%s\ \Omega$ (1M); $R\le%s-85=%s\ \Omega$ (1A)' % (sf(V / Imin), sf(V / Imin), sf(Rmax)))

# S11
s(1, 2, 2, r'一個螺線管載有 0.80 A 電流時，管內的磁場是 1.4 mT。若電流增至 2.0 A，管內的磁場是多少？',
  r'When a solenoid carries 0.80 A, the field inside is 1.4 mT. What is the field when the current is increased to 2.0 A?',
  r'$B\propto I$ (1M)；$B=1.4\times\dfrac{2.0}{0.80}=%s$ mT (1A)' % sf(1.4 * 2.0 / 0.80, 2),
  r'$B\propto I$ (1M); $B=1.4\times\dfrac{2.0}{0.80}=%s$ mT (1A)' % sf(1.4 * 2.0 / 0.80, 2))

# S12
Pw, V, N, l = 18.0, 12.0, 2400, 0.40
I = Pw / V
B = calcB(N, l, I)
s(2, 3, 4, r'一個電磁門鎖的線圈有 2400 匝，長 0.40 m（可當作長螺線管），額定值是「12 V，18 W」。正常運作時，求線圈內（未計鐵芯影響）的磁場。' + MUZ,
  r'The coil of a magnetic door lock has 2400 turns and length 0.40 m (treat it as a long solenoid) and is rated “12 V, 18 W”. Find the field inside the coil in normal use, ignoring the effect of the core.' + MUE,
  r'$I=\dfrac{P}{V}=\dfrac{18}{12}=%s$ A (1M)；$B=\dfrac{4\pi\times10^{-7}\times2400\times%s}{0.40}$ (1M) $=%s$ (1A)' % (sf(I, 2), sf(I, 2), mT(B)),
  r'$I=\dfrac{P}{V}=\dfrac{18}{12}=%s$ A (1M); $B=\dfrac{4\pi\times10^{-7}\times2400\times%s}{0.40}$ (1M) $=%s$ (1A)' % (sf(I, 2), sf(I, 2), mT(B)))

# S13（指南針偏轉）
BE13, th13, N, l = 2.5e-5, 35.0, 350, 0.18
Bs13 = BE13 * math.tan(math.radians(th13))
I = Bs13 * l / (MU0 * N)
s(2, 3, 4, r'一個長 0.18 m、350 匝的螺線管水平放置，軸線沿東西方向，管內中央有一個小指南針。該處地磁場的水平分量是 $2.5\times10^{-5}$ T（指向北）。通電後，指南針偏離北方 $35.0^\circ$。求線圈中的電流。' + MUZ,
  r'A solenoid of length 0.18 m and 350 turns lies horizontally with its axis east–west, with a small compass at the centre inside. The horizontal component of the Earth’s field there is $2.5\times10^{-5}$ T (northwards). When the current is switched on, the compass turns $35.0^\circ$ away from north. Find the current in the coil.' + MUE,
  r'$B_s=B_E\tan35.0^\circ=%s$ T (1M)；$I=\dfrac{B_sl}{\mu_0N}=\dfrac{%s\times0.18}{4\pi\times10^{-7}\times350}$ (1M) $=%s$ A（%s mA）(1A)' % (sci(Bs13), sci(Bs13), sci(I), sf(I * 1e3)),
  r'$B_s=B_E\tan35.0^\circ=%s$ T (1M); $I=\dfrac{B_sl}{\mu_0N}=\dfrac{%s\times0.18}{4\pi\times10^{-7}\times350}$ (1M) $=%s$ A (%s mA) (1A)' % (sci(Bs13), sci(Bs13), sci(I), sf(I * 1e3)))

# S14
BE, N, l = 4.5e-5, 150, 0.30
I = BE * l / (MU0 * N)
s(3, 3, 4, r'某處地磁場的水平分量是 $4.5\times10^{-5}$ T。一個長 0.30 m、150 匝的螺線管水平放置，軸線與地磁場水平分量平行。求令管內總磁場的水平分量為零所需的電流，並說明螺線管的 N 極應指向哪個方向。' + MUZ,
  r'The horizontal component of the Earth’s field at a place is $4.5\times10^{-5}$ T. A solenoid of length 0.30 m and 150 turns lies horizontally with its axis parallel to this component. Find the current that makes the horizontal component of the total field inside zero, and state which way the N-pole of the solenoid must face.' + MUE,
  r'$\dfrac{\mu_0NI}{l}=4.5\times10^{-5}$ (1M)；$I=\dfrac{4.5\times10^{-5}\times0.30}{4\pi\times10^{-7}\times150}=%s$ A (1A)；N 極須指向南（管內磁場與地磁場相反）(1A)' % sf(I),
  r'$\dfrac{\mu_0NI}{l}=4.5\times10^{-5}$ (1M); $I=\dfrac{4.5\times10^{-5}\times0.30}{4\pi\times10^{-7}\times150}=%s$ A (1A); the N-pole must face south (field inside opposite to the Earth’s) (1A)' % sf(I))

# S15
s(2, 2, 3, r'螺線管 P 每米有 1800 匝，螺線管 Q 每米有 600 匝。兩者串聯接到電源，P 內的磁場是 4.5 mT。求 Q 內的磁場。',
  r'Solenoid P has 1800 turns per metre and solenoid Q has 600 turns per metre. They are connected in series to a supply and the field inside P is 4.5 mT. Find the field inside Q.',
  r'串聯電流相同，$B\propto n$ (1M)；$B_Q=4.5\times\dfrac{600}{1800}=%s$ mT (1A)' % sf(4.5 * 600 / 1800, 2),
  r'In series the current is the same, so $B\propto n$ (1M); $B_Q=4.5\times\dfrac{600}{1800}=%s$ mT (1A)' % sf(4.5 * 600 / 1800, 2))

# S16
n, I = 3000, 0.40
B = MU0 * n * I
s(1, 2, 2, r'一個長螺線管每米有 3000 匝，載有 0.40 A 的電流。求管內的磁場。' + MUZ,
  r'A long solenoid has 3000 turns per metre and carries 0.40 A. Find the field inside.' + MUE,
  r'$B=\mu_0nI=4\pi\times10^{-7}\times3000\times0.40$ (1M) $=%s$ (1A)' % mT(B),
  r'$B=\mu_0nI=4\pi\times10^{-7}\times3000\times0.40$ (1M) $=%s$ (1A)' % mT(B))

# S18
N1, I1, N2, I2, l = 500, 1.6, 800, 0.75, 0.40
Bn = MU0 * (N1 * I1 - N2 * I2) / l
s(3, 3, 4, r'兩個同樣長 0.40 m 的螺線管同軸地一個套着另一個。外管有 500 匝，載有 1.6 A；內管有 800 匝，載有 0.75 A，兩管電流環繞的方向相反。求內管中央的合磁場。' + MUZ,
  r'Two solenoids, both 0.40 m long, are coaxial, one inside the other. The outer one has 500 turns carrying 1.6 A; the inner one has 800 turns carrying 0.75 A, with the currents circulating in opposite senses. Find the resultant field at the centre of the inner solenoid.' + MUE,
  r'外管：$B_1=\dfrac{\mu_0\times500\times1.6}{0.40}=$ %s；內管：$B_2=\dfrac{\mu_0\times800\times0.75}{0.40}=$ %s (1M)；方向相反 (1M)；合磁場 $=%s$ mT，方向與外管的磁場相同 (1A)' % (
      mT(MU0 * N1 * I1 / l), mT(MU0 * N2 * I2 / l), sf(Bn * 1e3)),
  r'Outer: $B_1=\dfrac{\mu_0\times500\times1.6}{0.40}=$ %s; inner: $B_2=\dfrac{\mu_0\times800\times0.75}{0.40}=$ %s (1M); opposite directions (1M); resultant $=%s$ mT, in the direction of the outer solenoid’s field (1A)' % (
      mT(MU0 * N1 * I1 / l), mT(MU0 * N2 * I2 / l), sf(Bn * 1e3)))

# S19
Bt, N, l, R = 5.0e-3, 1000, 0.25, 3.2
I = Bt * l / (MU0 * N)
Pw = I ** 2 * R
s(2, 3, 4, r'一個長 0.25 m、1000 匝的螺線管，線圈電阻是 3.2 $\Omega$。要在管內產生 5.0 mT 的磁場，求線圈的發熱功率。' + MUZ,
  r'A solenoid of length 0.25 m and 1000 turns has a coil resistance of 3.2 $\Omega$. Find the power dissipated in the coil when the field inside is 5.0 mT.' + MUE,
  r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{5.0\times10^{-3}\times0.25}{4\pi\times10^{-7}\times1000}=%s$ A (1M)；$P=I^2R$ (1M) $=%s^2\times3.2=%s$ W (1A)' % (sf(I), sf(I), sf(Pw)),
  r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{5.0\times10^{-3}\times0.25}{4\pi\times10^{-7}\times1000}=%s$ A (1M); $P=I^2R$ (1M) $=%s^2\times3.2=%s$ W (1A)' % (sf(I), sf(I), sf(Pw)))

# S20
N, l, I = 240, 0.150, 0.50
B = calcB(N, l, I)
s(1, 2, 3, r'一個長 150 mm 的螺線管有 240 匝，載有 0.50 A 的電流。求管內的磁場。' + MUZ,
  r'A solenoid 150 mm long has 240 turns and carries 0.50 A. Find the field inside.' + MUE,
  r'$B=\dfrac{4\pi\times10^{-7}\times240\times0.50}{0.150}$（$l$ 須化為 0.150 m）(1M) $=%s$ (1A)' % mT(B),
  r'$B=\dfrac{4\pi\times10^{-7}\times240\times0.50}{0.150}$ ($l$ must be 0.150 m) (1M) $=%s$ (1A)' % mT(B))

# S21
E_, r_, Rc, N, l = 6.0, 0.50, 2.5, 900, 0.36
I = E_ / (Rc + r_)
B = calcB(N, l, I)
s(3, 3, 4, r'一個長 0.36 m、900 匝的螺線管，線圈電阻是 2.5 $\Omega$，接到一個電動勢 6.0 V、內阻 0.50 $\Omega$ 的電池。求管內的磁場。' + MUZ,
  r'A solenoid of length 0.36 m and 900 turns has a coil resistance of 2.5 $\Omega$. It is connected to a battery of e.m.f. 6.0 V and internal resistance 0.50 $\Omega$. Find the field inside.' + MUE,
  r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{6.0}{2.5+0.50}=%s$ A (1M)；$B=\dfrac{4\pi\times10^{-7}\times900\times%s}{0.36}$ (1M) $=%s$ (1A)' % (sf(I, 2), sf(I, 2), mT(B)),
  r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{6.0}{2.5+0.50}=%s$ A (1M); $B=\dfrac{4\pi\times10^{-7}\times900\times%s}{0.36}$ (1M) $=%s$ (1A)' % (sf(I, 2), sf(I, 2), mT(B)))


def _fix_units():
    """把誤放在數學模式內的單位（如 $=2.31 mT$）移到 $ 外。"""
    import re
    def fx(t):
        parts = re.split(r'(?<!\\)\$', t)
        if len(parts) % 2 == 0:
            return t
        out = ''
        for i, seg in enumerate(parts):
            if i % 2 == 0:
                out += seg
            else:
                m = re.search(r'(\d) mT$', seg)
                out += ('$' + seg[:-3] + '$ mT') if m else ('$' + seg + '$')
        return out
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, str):
                    if not k.startswith('fig'):
                        o[k] = fx(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(Q)


_fix_units()


def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    cnt = Counter(q['kind'] for q in Q)
    assert cnt == Counter({'MC': 50, 'SQ': 30, 'S': 20}), cnt
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh']
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    return d, a


_selfcheck()

