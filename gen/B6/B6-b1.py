# B6 新題批次 B6-b1：功（W = Fs cos θ、功的正負、F–s 圖面積）及重力勢能（PE = mgh）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'work': {'zh': '功', 'en': 'Work done'},
          'pe': {'zh': '重力勢能', 'en': 'Gravitational potential energy'}}
T = 'work'
g = 9.81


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
    neg = x < 0
    x = abs(x)
    e = math.floor(math.log10(x))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return ('-' if neg else '') + r'%s\times10^{%d}' % (m, e)


def J(x, n=3):
    return sf(x, n) + ' J'


def SJ(x, n=3):
    return '$%s$ J' % sci(x, n)


def N(x, n=3):
    return sf(x, n) + ' N'


def cosd(a):
    return math.cos(math.radians(a))


def sind(a):
    return math.sin(math.radians(a))


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'


def hatch_h(x1, x2, y, up=False):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    k = 1 if up else -1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y + 0.15 * k)
        x += 0.25
    return s


def boxfig(ang=30, Flab='', mode='pull', slab=None, blab=None, fr=None, flen=2.0):
    """地面上的箱子。mode：'pull' 由右邊向斜上拉；'push' 由左上方向斜下推；'h' 水平拉。
    slab：位移箭咀標籤；fr：摩擦力標籤（只配合 pull / h）。"""
    s = PIC + hatch_h(-1.4, 6.6, 0)
    s += r'\filldraw[fill=gray!20,draw=black,thick] (1.0,0) rectangle (2.6,1.1);'
    if blab:
        s += r'\node at (1.8,0.55) {%s};' % blab
    a = math.radians(ang)
    if mode == 'pull':
        tx, ty = 2.6, 0.55
        hx, hy = tx + flen * math.cos(a), ty + flen * math.sin(a)
        s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[above right,inner sep=1pt] {%s};' % (tx, ty, hx, hy, Flab)
        s += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (tx, ty, tx + 1.7, ty)
        s += r'\draw (%.3f,%.3f) arc[start angle=0,end angle=%g,radius=0.9];' % (tx + 0.9, ty, ang)
        s += r'\node at (%.3f,%.3f) {$%g^\circ$};' % (tx + 1.28 * math.cos(a / 2), ty + 1.28 * math.sin(a / 2), ang)
    elif mode == 'push':
        hx, hy = 1.0, 1.0
        tx, ty = hx - flen * math.cos(a), hy + flen * math.sin(a)
        s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (tx, ty, hx, hy)
        s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (tx, ty, Flab)
        s += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (tx, ty, tx + 1.5, ty)
        s += r'\draw (%.3f,%.3f) arc[start angle=0,end angle=%g,radius=0.8];' % (tx + 0.8, ty, -ang)
        s += r'\node at (%.3f,%.3f) {$%g^\circ$};' % (tx + 1.18 * math.cos(a / 2), ty - 1.18 * math.sin(a / 2), ang)
    else:
        s += r'\draw[->,very thick] (2.6,0.55) -- (4.5,0.55) node[right,inner sep=2pt] {%s};' % Flab
    if fr:
        s += r'\draw[->,very thick] (1.0,0.1) -- (-0.4,0.1) node[above,inner sep=2pt] {%s};' % fr
    if slab:
        s += r'\draw[->,thick] (1.0,-0.6) -- (4.0,-0.6) node[midway,below,inner sep=2pt] {%s};' % slab
    return s + END


def inclinefig(ang, Ls=5.0, blab=None, frac=0.5, up=None, hpush=None, rope=None, Llab=None, hlab=None,
               anglab=True, down=None, extra='', dlab=None, ddir=1):
    """斜面（向右上升）。up：沿斜面向上的力標籤；hpush：水平推力標籤；rope=(β, 標籤) 與斜面成 β 的繩；
    down：沿斜面向下（摩擦力等）標籤；Llab：斜面長度；hlab：高度。"""
    a = math.radians(ang)
    xb, yb = Ls * math.cos(a), Ls * math.sin(a)
    s = PIC + hatch_h(-0.5, xb + 0.8, 0)
    s += r'\filldraw[fill=gray!10,draw=black,thick] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (xb, xb, yb)
    cx, cy = frac * xb, frac * yb
    if blab is not None:
        s += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%g]' % (cx, cy, ang)
        bw = max(0.45, 0.13 * len(blab) + 0.12) if blab and '$' not in blab else 0.45
        s += r'\filldraw[fill=gray!35,draw=black,thick] (%.3f,0) rectangle (%.3f,0.6);' % (-bw, bw)
        if blab:
            s += r'\node at (0,0.3) {%s};' % blab
        if up:
            s += r'\draw[->,very thick] (%.3f,0.3) -- (%.3f,0.3) node[above,inner sep=2pt] {%s};' % (bw, bw + 1.55, up)
        if down:
            s += r'\draw[->,very thick] (%.3f,0.12) -- (%.3f,0.12) node[above left,inner sep=1pt] {%s};' % (-bw, -bw - 1.15, down)
        if rope:
            b, lab = rope
            br = math.radians(b)
            s += r'\draw[->,very thick] (0.45,0.3) -- (%.3f,%.3f) node[above,inner sep=2pt] {%s};' % (
                0.45 + 1.9 * math.cos(br), 0.3 + 1.9 * math.sin(br), lab)
            s += r'\draw[dashed] (0.45,0.3) -- (2.1,0.3);'
            s += r'\draw (1.25,0.3) arc[start angle=0,end angle=%g,radius=0.8];' % b
            s += r'\node at (%.3f,%.3f) {$%g^\circ$};' % (0.45 + 1.15 * math.cos(br / 2), 0.3 + 1.15 * math.sin(br / 2), b)
        s += r'\end{scope}'
        if hpush:
            # 方塊左面中點
            px = cx + (-0.45) * math.cos(a) - 0.3 * math.sin(a)
            py = cy + (-0.45) * math.sin(a) + 0.3 * math.cos(a)
            s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (px - 1.7, py, px, py)
            s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (px - 1.2, py, hpush)
    if anglab:
        ra = 0.9 if ang >= 18 else 1.7
        s += r'\draw (%.3f,0) arc[start angle=0,end angle=%g,radius=%.3f];' % (ra, ang, ra)
        if ang >= 18:
            s += r'\node at (%.3f,%.3f) {$%g^\circ$};' % (1.3 * math.cos(a / 2), 1.3 * math.sin(a / 2), ang)
        else:
            s += r'\node[font=\footnotesize,inner sep=0pt] at (%.3f,%.3f) {$%g^\circ$};' % (2.05, 0.42 * 2.05 * math.tan(a), ang)
    if Llab:
        lx, ly = 0.78 * xb + 0.32 * math.sin(a), 0.78 * yb - 0.32 * math.cos(a)
        s += r'\node[rotate=%g,font=\footnotesize] at (%.3f,%.3f) {%s};' % (ang, lx, ly, Llab)
    if dlab:
        # 移動距離：與斜面平行的單箭咀（在斜面內），表示物體沿斜面的位移
        t1, t2 = (0.42, 0.95) if ddir > 0 else (0.95, 0.42)
        off = 0.2
        p1 = (t1 * xb + off * math.sin(a), t1 * yb - off * math.cos(a))
        p2 = (t2 * xb + off * math.sin(a), t2 * yb - off * math.cos(a))
        s += r'\draw[->,thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (p1 + p2)
        lx, ly = 0.70 * xb + 0.5 * math.sin(a), 0.70 * yb - 0.5 * math.cos(a)
        s += r'\node[rotate=%g,font=\footnotesize] at (%.3f,%.3f) {%s};' % (ang, lx, ly, dlab)
    if hlab:
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,0) -- (%.3f,%.3f);' % (xb + 0.35, xb + 0.35, yb)
        s += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xb + 0.4, yb / 2, hlab)
    return s + extra + END


def fsgraph(segs, xmax, ymax, dx, dy, xt, yt, xl=r'$s$ / m', yl=r'$F$ / N', ymin=0, c=0.5, fmt=None, extra=''):
    """F–s（或其他）圖：segs 為折線點列的列表（數據單位）；方格為正方形（邊長 c）。"""
    X = lambda x: x / dx * c
    Y = lambda y: y / dy * c
    s = PIC + r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (Y(ymin), c, X(xmax), Y(ymax))
    s += r'\draw[->,thick] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (Y(ymin), Y(ymax) + 0.6, yl)
    s += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (X(xmax) + 0.6, xl)
    f = fmt or (lambda v: ('%g' % v))
    k = 1
    while k * xt <= xmax + 1e-9:
        x = k * xt
        s += r'\draw (%.3f,%.3f) -- ++(0,-0.08);' % (X(x), Y(ymin))
        s += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (X(x), Y(ymin), f(x))
        k += 1
    s += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {0};' % (Y(ymin) if ymin == 0 else 0)
    k = math.ceil(ymin / yt - 1e-9)
    while k * yt <= ymax + 1e-9:
        y = k * yt
        if abs(y) > 1e-9:
            s += r'\draw (0,%.3f) -- ++(-0.08,0);' % Y(y)
            s += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (Y(y), f(y) if y > 0 else '$-%s$' % f(-y))
        k += 1
    for seg in segs:
        s += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in seg) + ';'
    return s + extra + END


def table(rows, cw=1.6, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...]。"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (hd, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, hd)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def shelves(L):
    """地面、桌面、書架三個水平（側視）。"""
    t = {'zh': ('地面', '桌面', '書架', '書'), 'en': ('floor', 'table top', 'shelf', 'book')}[L]
    s = PIC + hatch_h(-0.5, 7.0, 0)
    s += r'\draw[very thick] (0.4,0.9) -- (2.8,0.9); \draw[thick] (0.6,0) -- (0.6,0.9) (2.6,0) -- (2.6,0.9);'
    s += r'\node[above,inner sep=2pt] at (0.95,0.9) {%s};' % t[1]
    s += r'\draw[thick] (6.2,0) -- (6.2,2.6); \draw[very thick] (4.4,2.2) -- (6.2,2.2);'
    s += r'\node[above left,inner sep=2pt] at (6.2,2.2) {%s};' % t[2]
    s += r'\filldraw[fill=gray!35,draw=black] (1.85,0.9) rectangle (2.35,1.2); \node[above,inner sep=1pt,font=\footnotesize] at (2.1,1.2) {P};'
    s += r'\draw[dashed,gray] (4.4,2.2) -- (3.7,2.2);'
    s += r'\draw[dashed,gray] (0.4,0.9) -- (0.0,0.9);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.1,0) -- (0.1,0.9) node[midway,left,inner sep=2pt] {0.80 m};'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (3.9,0) -- (3.9,2.2) node[midway,left,inner sep=2pt] {2.10 m};'
    s += r'\node[below,inner sep=2pt] at (5.0,-0.2) {%s};' % t[0]
    return s + END


def lift(L):
    """升降機與平衡重：頂部滑輪。"""
    t = {'zh': ('升降機廂', '平衡重', '滑輪'), 'en': ('lift car', 'counterweight', 'pulley')}[L]
    s = PIC + hatch_h(-0.6, 4.2, 4.6, up=True)
    s += r'\draw (1.8,4.6) -- (1.8,4.0); \draw[thick] (1.8,3.4) circle (0.6); \fill (1.8,3.4) circle (1.5pt);'
    s += r'\node[right,inner sep=3pt] at (2.4,3.9) {%s};' % t[2]
    s += r'\draw[thick] (1.2,3.4) -- (1.2,2.2) (2.4,3.4) -- (2.4,1.2);'
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0.3,0.6) rectangle (2.1,2.2); \node[align=center,font=\footnotesize] at (1.2,1.4) {%s};' % t[0]
    s += r'\filldraw[fill=gray!45,draw=black,thick] (2.2,0.0) rectangle (2.6,1.2);'
    s += r'\node[right,inner sep=3pt] at (2.6,0.6) {%s};' % t[1]
    return s + END


def bench(L):
    """以彈簧秤水平拉實驗桌上的木塊。"""
    t = {'zh': ('木塊', '彈簧秤', '實驗桌', '米尺'), 'en': ('block', 'spring balance', 'bench', 'metre rule')}[L]
    s = PIC + hatch_h(-0.3, 8.0, 0)
    s += r'\filldraw[fill=gray!25,draw=black,thick] (0.4,0) rectangle (1.8,0.7); \node[font=\footnotesize] at (1.1,0.35) {%s};' % t[0]
    s += r'\draw (1.8,0.35) -- (2.5,0.35);'
    s += r'\draw[thick,fill=white] (2.5,0.2) rectangle (4.3,0.5); \draw (2.9,0.2) -- (2.9,0.5);'
    for i in range(6):
        s += r'\draw[thin] (%.2f,0.5) -- (%.2f,0.42);' % (3.1 + 0.2 * i, 3.1 + 0.2 * i)
    s += r'\draw (4.3,0.35) -- (4.8,0.35) (4.8,0.35) circle (0.1);'
    s += r'\node[above,inner sep=3pt] at (3.4,0.5) {%s};' % t[1]
    s += r'\draw[->,very thick] (4.95,0.35) -- (6.0,0.35);'
    s += r'\filldraw[fill=white,draw=black] (0.0,-0.75) rectangle (7.6,-0.45);'
    for i in range(0, 39):
        x = 0.0 + 0.2 * i
        s += r'\draw[thin] (%.2f,-0.45) -- (%.2f,%.2f);' % (x, x, -0.55 if i % 5 else -0.62)
    s += r'\node[right,inner sep=3pt] at (7.6,-0.6) {%s};' % t[3]
    s += r'\node[above,inner sep=2pt] at (7.0,0.0) {%s};' % t[2]
    return s + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def same(fig):
    return {'fig': fig}


# ---------------- 題目 helper ----------------
CHECK = []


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
# =====================================================================
# 功：MC 33 題
# =====================================================================
T = 'work'

# w-mc1 易：焦耳的定義
Q.append(mc(1,
    r'以下哪一項描述了 1 J 的功？',
    r'Which of the following describes 1 J of work?',
    ('1 N 的力使物體沿力的方向移動 1 m 時所作的功', 'the work done when a force of 1 N moves an object through 1 m in the direction of the force'),
    [('1 N 的力作用於物體 1 s 時所作的功', 'the work done when a force of 1 N acts on an object for 1 s'),
     ('把質量 1 kg 的物體移動 1 m 時所作的功', 'the work done when an object of mass 1 kg is moved through 1 m'),
     ('1 N 的力使物體沿與力垂直的方向移動 1 m 時所作的功', 'the work done when a force of 1 N moves an object through 1 m perpendicular to the force')], 'A',
    r'$W=Fs\cos\theta$，所以 1 J = 1 N $\times$ 1 m（力與位移同方向）。作功與時間無關；1 kg 是質量不是力；力與位移垂直時 $\cos90^\circ=0$，不作功。',
    r'$W=Fs\cos\theta$, so 1 J = 1 N $\times$ 1 m with the force along the displacement. Work does not depend on time; 1 kg is a mass, not a force; when the force is perpendicular to the displacement, $\cos90^\circ=0$ and no work is done.'))

# w-mc2 易：水平推手推車
F, sx = 45, 12
Q.append(mc(1,
    r'一名顧客用 45 N 的水平力推一部手推車，手推車沿水平地面向前移動了 12 m。顧客對手推車所作的功是多少？',
    r'A shopper pushes a trolley with a horizontal force of 45 N. The trolley moves 12 m forward along level ground. What is the work done by the shopper on the trolley?',
    J(F * sx), [J(F / sx), J(F + sx, 2), J(F * sx / 2)], 'C',
    r'$W=Fs=45\times12=%s$ J。3.75 J：把力除以距離；57 J：把力和距離相加；270 J：誤乘 $\frac12$。' % sf(F * sx),
    r'$W=Fs=45\times12=%s$ J. 3.75 J: force divided by distance; 57 J: force and distance added; 270 J: a factor of $\frac12$ wrongly included.' % sf(F * sx)))

# w-mc3 易：拉行李箱 40°
F, sx, th = 60, 25, 40
W0 = F * sx * cosd(th)
Q.append(mc(1,
    r'一名旅客用 60 N 的力拉行李箱，拉力與水平成 $40^\circ$，如圖所示。行李箱沿水平地面移動了 25 m。拉力所作的功是多少？',
    r'A traveller pulls a suitcase with a force of 60 N at $40^\circ$ to the horizontal, as shown. The suitcase moves 25 m along level ground. What is the work done by the pulling force?',
    J(W0), [J(F * sx), J(F * sx * sind(th)), J(F * sx * math.tan(math.radians(th)))], 'B',
    r'只有水平分量沿位移方向：$W=Fs\cos40^\circ=60\times25\times\cos40^\circ=%s$ J。1500 J：沒有取分量；964 J：誤用 $\sin40^\circ$；1260 J：誤用 $\tan40^\circ$。' % sf(W0),
    r'Only the horizontal component is along the displacement: $W=Fs\cos40^\circ=60\times25\times\cos40^\circ=%s$ J. 1500 J: no component taken; 964 J: $\sin40^\circ$ used; 1260 J: $\tan40^\circ$ used.' % sf(W0),
    **same(boxfig(40, '60 N', 'pull', slab='25 m'))))

# w-mc4 易：摩擦力作功的正負
Q.append(mc(1,
    r'一個冰球在粗糙的冰面上滑行並逐漸減速。在滑行期間，摩擦力對冰球所作的功',
    r'A puck slides on rough ice and gradually slows down. During the sliding, the work done by friction on the puck is',
    ('是負值，因為摩擦力與位移方向相反。', 'negative, because friction is opposite to the displacement.'),
    [('是正值，因為冰球有移動。', 'positive, because the puck moves.'),
     ('是零，因為摩擦力不是施加在冰球上的推力或拉力。', 'zero, because friction is not a push or pull applied to the puck.'),
     ('是零，因為冰球最後會停下。', 'zero, because the puck finally stops.')], 'D',
    r'摩擦力與位移的夾角為 $180^\circ$，$\cos180^\circ=-1$，所以摩擦力作負功。物體移動不代表每個力都作正功；摩擦力也是作用在冰球上的力；冰球最後停下不影響滑行期間作了負功。',
    r'The angle between friction and displacement is $180^\circ$ and $\cos180^\circ=-1$, so friction does negative work. Motion does not mean every force does positive work; friction is a force acting on the puck; the puck stopping later does not cancel the negative work done during sliding.'))

# w-mc5 易：舉重運動員托住槓鈴
m_, h = 120, 2.0
Q.append(mc(1,
    r'一名舉重運動員把 120 kg 的槓鈴舉至頭頂 2.0 m 高，然後把槓鈴靜止地托住 3.0 s。在這 3.0 s 內，運動員對槓鈴所作的功是多少？',
    r'A weightlifter raises a 120 kg barbell to 2.0 m above the floor and then holds it at rest for 3.0 s. What is the work done by the weightlifter on the barbell during these 3.0 s?',
    '0', [J(m_ * g * h), J(m_ * g * h * 3), J(m_ * h)], 'A',
    r'托住期間槓鈴沒有位移，$s=0$，所以 $W=0$。2350 J 是舉起槓鈴時所作的功；7060 J 誤把時間乘上去；240 J 把質量當作力。',
    r'While held, the barbell has no displacement, $s=0$, so $W=0$. 2350 J is the work done in lifting it; 7060 J wrongly multiplies by the time; 240 J uses the mass as a force.'))

# w-mc6 易：勻速舉起箱子
m_, h = 4.0, 1.5
Q.append(mc(1,
    r'一名工人把一個 4.0 kg 的箱子以勻速豎直舉高 1.5 m。工人對箱子所作的功是多少？',
    r'A worker lifts a 4.0 kg box vertically through 1.5 m at constant speed. What is the work done by the worker on the box?',
    J(m_ * g * h), [J(m_ * h), J(m_ * g), J(m_ * g / h)], 'C',
    r'勻速上升時，工人的力 $=mg=4.0\times9.81=39.24$ N。$W=Fs=39.24\times1.5=%s$ J。6.00 J：沒有乘 $g$；39.2 J：只計算了力；26.2 J：把力除以距離。' % sf(m_ * g * h),
    r'At constant speed the worker’s force $=mg=4.0\times9.81=39.24$ N. $W=Fs=39.24\times1.5=%s$ J. 6.00 J: $g$ omitted; 39.2 J: only the force found; 26.2 J: force divided by distance.' % sf(m_ * g * h)))

# w-mc7 易：彈簧 F–s 圖三角形
Fm, xm = 12, 0.30
Q.append(mc(1,
    r'一名學生慢慢拉長一條彈簧。拉力 $F$ 隨伸長 $s$ 的變化如圖所示。把彈簧拉長 0.30 m 時，拉力所作的功是多少？',
    r'A student slowly stretches a spring. The graph shows how the pulling force $F$ varies with the extension $s$. What is the work done by the pulling force in stretching the spring by 0.30 m?',
    J(0.5 * Fm * xm, 2), [J(Fm * xm, 2), J(Fm / xm, 2), J(0.25 * Fm * xm, 2)], 'B',
    r'功 = $F$–$s$ 圖線下的面積 $=\frac12\times12\times0.30=%s$ J。3.6 J：當作長方形，漏了 $\frac12$；40 J：把力除以伸長；0.90 J：多除了 2。' % sf(0.5 * Fm * xm, 2),
    r'Work = area under the $F$–$s$ graph $=\frac12\times12\times0.30=%s$ J. 3.6 J: treated as a rectangle, $\frac12$ omitted; 40 J: force divided by extension; 0.90 J: divided by 2 once too often.' % sf(0.5 * Fm * xm, 2),
    **same(fsgraph([[(0, 0), (0.30, 12)]], 0.35, 14, 0.05, 2, 0.10, 2, xl=r'$s$ / m', fmt=lambda v: ('%.2f' % v) if v < 1 else '%g' % v))))

# w-mc8 易：kN 與 cm 換算
F, sx = 2.5e3, 0.40
Q.append(mc(1,
    r'一部千斤頂以 2.5 kN 的豎直力把汽車的一邊勻速升高 40 cm。千斤頂所作的功是多少？',
    r'A jack lifts one side of a car through 40 cm at constant speed with a vertical force of 2.5 kN. What is the work done by the jack?',
    J(F * sx), [SJ(F * 40), J(2.5 * 40), J(2.5 * 0.40, 3)], 'D',
    r'$W=Fs=2.5\times10^3\times0.40=%s$ J。$1.00\times10^5$ J：cm 沒有轉為 m；100 J：kN 和 cm 都沒有轉換；1.00 J：kN 沒有轉為 N。' % sf(F * sx),
    r'$W=Fs=2.5\times10^3\times0.40=%s$ J. $1.00\times10^5$ J: cm not converted to m; 100 J: neither kN nor cm converted; 1.00 J: kN not converted to N.' % sf(F * sx)))

# w-mc9 易：煞車力作負功
Fb, sx = 6000, 25
Q.append(mc(1,
    r'一輛汽車煞車，車輪受到 6000 N 的恒定煞車力，汽車再前進 25 m 後停下。煞車力對汽車所作的功是多少？',
    r'A car brakes and experiences a constant braking force of 6000 N. It travels a further 25 m before stopping. What is the work done by the braking force on the car?',
    SJ(-Fb * sx, 2), [SJ(Fb * sx, 2), '0', SJ(-Fb * sx / 2, 2)], 'A',
    r'煞車力與位移方向相反：$W=Fs\cos180^\circ=-6000\times25=-1.5\times10^5$ J。$+1.5\times10^5$ J：忽略了方向；0：以為汽車停下便沒有作功；$-7.5\times10^4$ J：誤乘 $\frac12$。',
    r'The braking force is opposite to the displacement: $W=Fs\cos180^\circ=-6000\times25=-1.5\times10^5$ J. $+1.5\times10^5$ J: direction ignored; 0: thinking no work is done because the car stops; $-7.5\times10^4$ J: a factor of $\frac12$ wrongly included.'))

# w-mc10 易：作零功的情況
Q.append(mc(1,
    r'在以下哪些情況中，所述的力對物體作零功？\par(1)\ 一名學生推一道牆，牆沒有移動。學生對牆的推力。\par(2)\ 一本書沿水平桌面滑行。桌面對書的法向反作用力。\par(3)\ 一個箱子以勻速被吊起。箱子的重量。',
    r'In which of the following cases does the stated force do zero work on the object?\par(1)\ A student pushes a wall, which does not move. The push of the student on the wall.\par(2)\ A book slides along a horizontal table top. The normal reaction of the table on the book.\par(3)\ A box is lifted at constant speed. The weight of the box.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 牆沒有位移，$W=0$。(2) 法向反作用力豎直向上，與水平位移垂直，$W=0$。(3) 重量向下而位移向上，重量作負功，不是零。',
    r'(1) The wall has no displacement, so $W=0$. (2) The normal reaction is vertical, perpendicular to the horizontal displacement, so $W=0$. (3) The weight is downward while the displacement is upward, so the weight does negative work, not zero.'))

# w-mc11 中：拋上的球，重力作功
Q.append(mc(2,
    r'一個球被豎直向上拋出，然後落回拋球者的手中。空氣阻力可略去不計。以下有關重力對球所作的功的敘述，哪些正確？\par(1)\ 球上升時，重力作負功。\par(2)\ 球下落時，重力作正功。\par(3)\ 由拋出至落回手中，重力對球所作的總功是零。',
    r'A ball is thrown vertically upwards and falls back into the thrower’s hand. Air resistance is negligible. Which of the following statements about the work done by gravity on the ball are correct?\par(1)\ Gravity does negative work while the ball rises.\par(2)\ Gravity does positive work while the ball falls.\par(3)\ The total work done by gravity from the throw until the ball returns to the hand is zero.',
    st('123'), [st('12'), st('3'), st('23')], 'B',
    r'上升時重力（向下）與位移（向上）相反，作負功；下落時同方向，作正功。上升和下落的距離相同，兩部分的功大小相等、正負相反，總和為零。三句都正確。',
    r'While rising, gravity (downward) is opposite to the displacement (upward), so it does negative work; while falling they are in the same direction, so it does positive work. The distances up and down are equal, so the two amounts are equal in size and opposite in sign, giving zero in total. All three are correct.'))

# w-mc12 中：雪橇勻速，摩擦力的功
Tn, th, sx = 80, 35, 40
fW = -Tn * cosd(th) * sx
Q.append(mc(2,
    r'一名小童用繩以 80 N 的張力拉雪橇，繩與水平成 $35^\circ$。雪橇沿水平雪地以勻速移動了 40 m。摩擦力對雪橇所作的功是多少？',
    r'A child pulls a sledge with a rope. The tension is 80 N and the rope makes $35^\circ$ with the horizontal. The sledge moves 40 m along level snow at constant velocity. What is the work done by friction on the sledge?',
    J(fW), [J(-fW), J(-Tn * sx), J(-Tn * sind(th) * sx)], 'B',
    r'勻速，水平方向合力為零：摩擦力 $=80\cos35^\circ=65.5$ N，方向與運動相反。$W=-65.5\times40=%s$ J。+2620 J：忽略了負號；$-3200$ J：沒有取分量；$-1840$ J：誤用 $\sin35^\circ$。' % sf(fW),
    r'At constant velocity the net horizontal force is zero: friction $=80\cos35^\circ=65.5$ N, opposite to the motion. $W=-65.5\times40=%s$ J. +2620 J: sign ignored; $-3200$ J: no component taken; $-1840$ J: $\sin35^\circ$ used.' % sf(fW),
    **same(boxfig(35, '80 N', 'pull', slab='40 m'))))

# w-mc13 中：推剪草機（向下斜推）
F, sx, th = 150, 18, 25
W0 = F * sx * cosd(th)
Q.append(mc(2,
    r'一名園丁推剪草機，推力 150 N 沿手柄方向，與水平成 $25^\circ$ 向下，如圖所示。剪草機沿水平草地向前移動了 18 m。推力所作的功是多少？',
    r'A gardener pushes a lawn mower with a force of 150 N along the handle, directed at $25^\circ$ below the horizontal, as shown. The mower moves 18 m forward along level grass. What is the work done by the push?',
    J(W0), [J(F * sx), J(F * sx * sind(th)), J(F * sx / cosd(th))], 'D',
    r'推力沿位移方向的分量是 $150\cos25^\circ$。$W=150\times18\times\cos25^\circ=%s$ J。2700 J：沒有取分量；1140 J：誤用 $\sin25^\circ$；2980 J：除以 $\cos25^\circ$ 而不是乘。' % sf(W0),
    r'The component of the push along the displacement is $150\cos25^\circ$. $W=150\times18\times\cos25^\circ=%s$ J. 2700 J: no component taken; 1140 J: $\sin25^\circ$ used; 2980 J: divided by $\cos25^\circ$ instead of multiplying.' % sf(W0),
    **same(boxfig(25, '150 N', 'push', slab='18 m'))))

# w-mc14 中：沿斜面滑下，重力作功
m_, th, sx = 3.5, 25, 6.0
W0 = m_ * g * sx * sind(th)
Q.append(mc(2,
    r'一個 3.5 kg 的木箱沿一個傾角 $25^\circ$ 的斜面滑下 6.0 m。重力對木箱所作的功是多少？',
    r'A 3.5 kg crate slides 6.0 m down a slope inclined at $25^\circ$ to the horizontal. What is the work done by gravity on the crate?',
    J(W0), [J(m_ * g * sx * cosd(th)), J(m_ * g * sx), J(m_ * sx * sind(th))], 'A',
    r'重量沿斜面的分量 $=mg\sin25^\circ$（或：下降的垂直高度 $=6.0\sin25^\circ$）。$W=3.5\times9.81\times6.0\times\sin25^\circ=%s$ J。187 J：誤用 $\cos25^\circ$；206 J：沒有取分量；8.87 J：漏了 $g$。' % sf(W0),
    r'The component of weight along the slope $=mg\sin25^\circ$ (or: vertical drop $=6.0\sin25^\circ$). $W=3.5\times9.81\times6.0\times\sin25^\circ=%s$ J. 187 J: $\cos25^\circ$ used; 206 J: no component taken; 8.87 J: $g$ omitted.' % sf(W0),
    **same(inclinefig(25, 5.0, '', 0.55, dlab='6.0 m', ddir=-1))))

# w-mc15 中：勻速放下箱子
Q.append(mc(2,
    r'一名工人用繩把一個箱子以勻速豎直放下。以下哪些敘述正確？\par(1)\ 繩的張力對箱子作負功。\par(2)\ 重力對箱子作正功。\par(3)\ 由於箱子以勻速移動，繩的張力對箱子所作的功是零。',
    r'A worker lowers a box vertically at constant speed using a rope. Which of the following statements are correct?\par(1)\ The tension in the rope does negative work on the box.\par(2)\ Gravity does positive work on the box.\par(3)\ Since the box moves at constant speed, the work done by the tension on the box is zero.',
    st('12'), [st('1'), st('13'), st('23')], 'A',
    r'張力向上、位移向下，張力作負功；重力向下、與位移同方向，作正功。勻速只表示合力為零，所以兩個功大小相等而正負相反，總功為零；但張力本身所作的功不是零，(3) 錯。',
    r'Tension is upward while the displacement is downward, so tension does negative work; gravity is downward, along the displacement, so it does positive work. Constant speed only means the net force is zero, so the two amounts cancel and the total work is zero; the work done by the tension alone is not zero, so (3) is wrong.'))

# w-mc16 中：F–s 梯形
Q.append(mc(2,
    r'一部機械臂沿水平方向推動一個貨箱。推力 $F$ 隨貨箱位移 $s$ 的變化如圖所示。推力在首 4.0 m 內所作的功是多少？',
    r'A robotic arm pushes a crate horizontally. The graph shows how the pushing force $F$ varies with the displacement $s$ of the crate. What is the work done by the push in the first 4.0 m?',
    '50 J', ['80 J', '20 J', '30 J'], 'D',
    r'功 = 梯形面積 $=\frac12(20+5)\times4.0=50$ J。80 J：以 20 N 乘 4.0 m；20 J：以 5 N 乘 4.0 m；30 J：只計算了三角形部分 $\frac12(20-5)\times4.0$。',
    r'Work = area of the trapezium $=\frac12(20+5)\times4.0=50$ J. 80 J: 20 N $\times$ 4.0 m; 20 J: 5 N $\times$ 4.0 m; 30 J: only the triangle $\frac12(20-5)\times4.0$ counted.',
    **same(fsgraph([[(0, 20), (4, 5)]], 5, 24, 0.5, 2, 1, 4))))

# w-mc17 中：兩人拉力不同角度的功之比
Q.append(mc(2,
    r'小明用水平力 $F$ 拉一個箱子沿水平地面移動距離 $d$。小華用大小相同的力 $F$ 拉另一個箱子，拉力與水平成 $60^\circ$，箱子同樣沿水平地面移動距離 $d$。小華的拉力所作的功與小明的拉力所作的功之比是多少？',
    r'Siu-ming pulls a box with a horizontal force $F$ through a distance $d$ along level ground. Siu-wah pulls another box with a force of the same magnitude $F$ at $60^\circ$ to the horizontal, and that box also moves a distance $d$ along level ground. What is the ratio of the work done by Siu-wah’s force to that done by Siu-ming’s force?',
    '0.50', ['0.87', '1.0', '2.0'], 'C',
    r'$\dfrac{Fd\cos60^\circ}{Fd}=\cos60^\circ=0.50$。0.87：誤用 $\sin60^\circ$；1.0：以為力相同便作功相同；2.0：比例倒轉。',
    r'$\dfrac{Fd\cos60^\circ}{Fd}=\cos60^\circ=0.50$. 0.87: $\sin60^\circ$ used; 1.0: same force assumed to give the same work; 2.0: ratio inverted.'))

# w-mc18 中：45° 方向的力
F, sx = 20, 5.0
W0 = F * sx * cosd(45)
Q.append(mc(2,
    r'一艘玩具船在水面上向東移動了 5.0 m。期間一陣風對船施加 20 N 的恒力，方向為東北（即東偏北 $45^\circ$）。風力對船所作的功是多少？',
    r'A toy boat moves 5.0 m due east on water. During this time, the wind exerts a constant force of 20 N on the boat towards the north-east (i.e. $45^\circ$ north of east). What is the work done by the wind force on the boat?',
    J(W0), ['0', '100 J', J(F * sx / cosd(45))], 'B',
    r'$W=Fs\cos45^\circ=20\times5.0\times\cos45^\circ=%s$ J。0：以為力與位移不同方向便不作功；100 J：沒有取分量；141 J：除以 $\cos45^\circ$。' % sf(W0),
    r'$W=Fs\cos45^\circ=20\times5.0\times\cos45^\circ=%s$ J. 0: thinking a force not along the displacement does no work; 100 J: no component taken; 141 J: divided by $\cos45^\circ$.' % sf(W0)))

# w-mc19 中：空氣阻力作負功
fa, h = 0.30, 15
Q.append(mc(2,
    r'一個羽毛球由 15 m 高處下落至地面，期間受到平均 0.30 N 的空氣阻力。空氣阻力對羽毛球所作的功是多少？',
    r'A shuttlecock falls 15 m to the ground and experiences an average air resistance of 0.30 N. What is the work done by the air resistance on the shuttlecock?',
    J(-fa * h, 2), [J(fa * h, 2), J(-fa / h, 2), '0'], 'C',
    r'空氣阻力向上，位移向下：$W=-0.30\times15=-4.5$ J。+4.5 J：忽略了方向；$-0.020$ J：把力除以距離；0：以為阻力與位移不同方向便不作功。',
    r'Air resistance is upward while the displacement is downward: $W=-0.30\times15=-4.5$ J. +4.5 J: direction ignored; $-0.020$ J: force divided by distance; 0: thinking an opposing force does no work.'))

# w-mc20 中：兩個力，總功
F1, f1, sx = 30, 10, 4.0
Q.append(mc(2,
    r'一個木塊在水平地面上受到向東 30 N 的拉力，並受到 10 N 的摩擦力。木塊向東移動了 4.0 m。作用在木塊上所有力所作的總功是多少？',
    r'A block on a level floor is pulled due east by a force of 30 N and experiences a friction of 10 N. The block moves 4.0 m due east. What is the total work done by all the forces acting on the block?',
    J((F1 - f1) * sx, 2), [J((F1 + f1) * sx, 2), J(F1 * sx, 2), J(-f1 * sx, 2)], 'D',
    r'拉力作功 $30\times4.0=120$ J，摩擦力作功 $-10\times4.0=-40$ J；重量和法向反作用力與位移垂直，不作功。總功 $=120-40=80$ J。160 J：把摩擦力的功當作正；120 J：只算拉力；$-40$ J：只算摩擦力。',
    r'Pull: $30\times4.0=120$ J; friction: $-10\times4.0=-40$ J; the weight and normal reaction are perpendicular to the displacement and do no work. Total $=120-40=80$ J. 160 J: friction’s work taken as positive; 120 J: the pull only; $-40$ J: friction only.'))

# w-mc21 中：改變力及角度後的功
Q.append(mc(2,
    r'一個水平力 $F$ 使物體沿力的方向移動距離 $s$，作功 $W$。若把力增至 $3F$，並改為與位移成 $60^\circ$，物體同樣移動距離 $s$，則該力所作的功是多少？',
    r'A horizontal force $F$ moves an object through a distance $s$ in the direction of the force and does work $W$. If the force is increased to $3F$ and now acts at $60^\circ$ to the displacement, and the object again moves through $s$, what is the work done by the force?',
    r'$1.5W$', [r'$3W$', r'$2.6W$', r'$0.5W$'], 'A',
    r'新的功 $=3F\,s\cos60^\circ=3\times0.5\,Fs=1.5W$。$3W$：漏了 $\cos60^\circ$；$2.6W$：誤用 $\sin60^\circ$；$0.5W$：漏了力增加至 3 倍。',
    r'New work $=3F\,s\cos60^\circ=3\times0.5\,Fs=1.5W$. $3W$: $\cos60^\circ$ omitted; $2.6W$: $\sin60^\circ$ used; $0.5W$: the tripling of the force ignored.'))

# w-mc22 中：已知水平拉的功，求斜拉的功
W1, th = 400, 50
Q.append(mc(2,
    r'一個水平力把一個箱子沿水平地面拉動某段距離，作功 400 J。若把同一大小的力改為與水平成 $50^\circ$ 拉同一個箱子，箱子沿地面移動相同的距離，則拉力所作的功是多少？',
    r'A horizontal force pulls a box through a certain distance along level ground and does 400 J of work. If a force of the same magnitude is instead applied at $50^\circ$ to the horizontal and the box moves through the same distance along the ground, what is the work done by the force?',
    J(W1 * cosd(th)), [J(W1 * sind(th)), J(W1 / cosd(th)), '400 J'], 'B',
    r'$W=Fs\cos50^\circ=400\times\cos50^\circ=%s$ J。306 J：誤用 $\sin50^\circ$；622 J：除以 $\cos50^\circ$；400 J：以為力大小相同便作功相同。' % sf(W1 * cosd(th)),
    r'$W=Fs\cos50^\circ=400\times\cos50^\circ=%s$ J. 306 J: $\sin50^\circ$ used; 622 J: divided by $\cos50^\circ$; 400 J: same magnitude assumed to give the same work.' % sf(W1 * cosd(th))))

# w-mc23 中：滑雪者，不同斜坡重力作功
Q.append(mc(2,
    r'兩名質量相同的滑雪者 X 和 Y 由同一山頂出發，滑到同一山腳。X 沿一條較陡而較短的斜坡滑下，Y 沿一條較平而較長的斜坡滑下。重力對 X 所作的功 $W_X$ 與重力對 Y 所作的功 $W_Y$ 比較，以下哪項正確？',
    r'Two skiers X and Y of equal mass start from the same hilltop and ski to the same foot of the hill. X goes down a steeper, shorter slope while Y goes down a gentler, longer slope. How does the work done by gravity on X, $W_X$, compare with that on Y, $W_Y$?',
    (r'$W_X=W_Y$', r'$W_X=W_Y$'),
    [(r'$W_X>W_Y$，因為 X 的斜坡較陡。', r'$W_X>W_Y$, because X’s slope is steeper.'),
     (r'$W_X<W_Y$，因為 Y 移動的距離較長。', r'$W_X<W_Y$, because Y travels a longer distance.'),
     (r'無法比較，因為不知道兩個斜坡的傾角。', r'They cannot be compared because the angles of the slopes are not known.')], 'C',
    r'重力作功 $=mg\times s\sin\theta=mg\times$（下降的垂直高度）。兩人質量相同，下降的高度相同，所以 $W_X=W_Y$。較陡的斜坡：重量沿斜坡的分量較大但距離較短，兩者互相抵消；毋須知道傾角。',
    r'Work done by gravity $=mg\times s\sin\theta=mg\times$(vertical drop). The masses and the vertical drops are equal, so $W_X=W_Y$. On the steeper slope the component of weight along the slope is larger but the distance is shorter, and the two effects cancel; the angles are not needed.'))

# w-mc24 中：彈簧秤水平拉，摩擦力數值
Q.append(mc(2,
    r'一部玩具車在水平地面上受到兩個水平力：向前 6.0 N 的拉力和向後 2.0 N 的阻力。車向前移動 3.0 m。以下哪一項正確？',
    r'A toy car on level ground is acted on by two horizontal forces: a forward pull of 6.0 N and a backward resistive force of 2.0 N. The car moves 3.0 m forward. Which of the following is correct?',
    ('拉力作功 18 J，阻力作功 $-6.0$ J。', 'The pull does 18 J and the resistive force does $-6.0$ J of work.'),
    [('拉力作功 18 J，阻力作功 6.0 J。', 'The pull does 18 J and the resistive force does 6.0 J of work.'),
     ('拉力作功 12 J，阻力作功 0 J。', 'The pull does 12 J and the resistive force does 0 J of work.'),
     ('拉力作功 24 J，阻力作功 $-6.0$ J。', 'The pull does 24 J and the resistive force does $-6.0$ J of work.')], 'A',
    r'拉力：$6.0\times3.0=18$ J；阻力與位移相反：$-2.0\times3.0=-6.0$ J。阻力的功不是正值；12 J 是合力所作的功，不是拉力的功；24 J 把兩個力相加。',
    r'Pull: $6.0\times3.0=18$ J; resistive force, opposite to the displacement: $-2.0\times3.0=-6.0$ J. The resistive work is not positive; 12 J is the work done by the net force, not by the pull; 24 J adds the two forces.'))

# w-mc25 中：電梯中的人站立，法向反作用力作功
Q.append(mc(2,
    r'一名乘客站在一部以勻速上升的升降機內。以下哪些敘述正確？\par(1)\ 升降機地板對乘客的法向反作用力作正功。\par(2)\ 乘客的重量作負功。\par(3)\ 因為乘客相對升降機靜止，所以沒有任何力對乘客作功。',
    r'A passenger stands in a lift moving upwards at constant velocity. Which of the following statements are correct?\par(1)\ The normal reaction from the lift floor on the passenger does positive work.\par(2)\ The weight of the passenger does negative work.\par(3)\ Since the passenger is at rest relative to the lift, no force does work on the passenger.',
    st('12'), [st('1'), st('3'), st('13')], 'D',
    r'乘客相對地面向上移動。法向反作用力向上，與位移同方向，作正功；重量向下，作負功。功要用相對地面的位移計算，(3) 錯。',
    r'The passenger moves upwards relative to the ground. The normal reaction is upward, along the displacement, so it does positive work; the weight is downward and does negative work. Work is found using the displacement relative to the ground, so (3) is wrong.'))

# w-mc26 中：一段負的 F–s
Q.append(mc(2,
    r'一部玩具車沿直線路軌行駛。作用在車上的合力 $F$（向前為正）隨位移 $s$ 的變化如圖所示。由 $s=0$ 至 $s=6.0$ m，合力所作的總功是多少？',
    r'A toy car moves along a straight track. The graph shows how the net force $F$ on the car (forward taken as positive) varies with its displacement $s$. What is the total work done by the net force from $s=0$ to $s=6.0$ m?',
    '18 J', ['42 J', '30 J', r'$-18$ J'], 'C',
    r'0–3.0 m：$10\times3.0=30$ J；3.0–6.0 m：力為負，$-4.0\times3.0=-12$ J。總功 $=30-12=18$ J。42 J：把負的面積當作正；30 J：漏了負的部分；$-18$ J：正負倒轉。',
    r'0–3.0 m: $10\times3.0=30$ J; 3.0–6.0 m: the force is negative, $-4.0\times3.0=-12$ J. Total $=30-12=18$ J. 42 J: the negative area counted as positive; 30 J: the negative part omitted; $-18$ J: signs reversed.',
    **same(fsgraph([[(0, 10), (3, 10)], [(3, -4), (6, -4)]], 7, 12, 0.5, 2, 1, 2, ymin=-6,
                   extra=r'\draw[dashed] (3.0,2.5) -- (3.0,-1.0);'))))

# w-mc27 難：水平力推上斜面
F, sx, th = 50, 3.0, 20
W0 = F * sx * cosd(th)
Q.append(mc(3,
    r'一個水平推力 50 N 把一個木塊沿一個傾角 $20^\circ$ 的光滑斜面推上 3.0 m，如圖所示。推力所作的功是多少？',
    r'A horizontal push of 50 N moves a block 3.0 m up a smooth slope inclined at $20^\circ$ to the horizontal, as shown. What is the work done by the push?',
    J(W0), ['150 J', J(F * sx * sind(th)), J(F * sx / cosd(th))], 'B',
    r'推力與位移（沿斜面）的夾角是 $20^\circ$。$W=50\times3.0\times\cos20^\circ=%s$ J。150 J：沒有取分量；51.3 J：誤用 $\sin20^\circ$；160 J：除以 $\cos20^\circ$。' % sf(W0),
    r'The angle between the push and the displacement (along the slope) is $20^\circ$. $W=50\times3.0\times\cos20^\circ=%s$ J. 150 J: no component taken; 51.3 J: $\sin20^\circ$ used; 160 J: divided by $\cos20^\circ$.' % sf(W0),
    **same(inclinefig(20, 5.4, '', 0.55, hpush='50 N', dlab='3.0 m'))))

# w-mc28 難：斜拉勻速，已知摩擦力
fr, th, sx = 35, 30, 8.0
Tn = fr / cosd(th)
Q.append(mc(3,
    r'一個箱子受到 35 N 的摩擦力。一名學生用繩以與水平成 $30^\circ$ 的拉力拉箱子，使箱子沿水平地面以勻速移動了 8.0 m。繩的張力所作的功是多少？',
    r'A box experiences a friction of 35 N. A student pulls it with a rope at $30^\circ$ to the horizontal so that it moves 8.0 m along level ground at constant velocity. What is the work done by the tension in the rope?',
    J(fr * sx), [J(Tn * sx), J(fr * sx * cosd(th)), J(Tn * sx * sind(th))], 'D',
    r'勻速：$T\cos30^\circ=35$ N，$T=40.4$ N。$W=T s\cos30^\circ=35\times8.0=280$ J。323 J：用了 $T$ 但沒有取分量；242 J：把摩擦力再乘 $\cos30^\circ$；162 J：誤用 $\sin30^\circ$。',
    r'Constant velocity: $T\cos30^\circ=35$ N, so $T=40.4$ N. $W=Ts\cos30^\circ=35\times8.0=280$ J. 323 J: $T$ used without taking the component; 242 J: friction multiplied by $\cos30^\circ$ again; 162 J: $\sin30^\circ$ used.',
    **same(boxfig(30, r'$T$', 'pull', slab='8.0 m', fr='35 N'))))

# w-mc29 難：沿粗糙斜面勻速推上
m_, th, fr, sx = 12, 15, 20, 4.0
Fp = m_ * g * sind(th) + fr
Q.append(mc(3,
    r'一名工人沿一個傾角 $15^\circ$ 的斜面，用平行於斜面的力把一個 12 kg 的箱子以勻速推上 4.0 m。箱子受到 20 N 的摩擦力。工人的推力所作的功是多少？',
    r'A worker pushes a 12 kg box 4.0 m up a slope inclined at $15^\circ$, at constant speed, with a force parallel to the slope. The box experiences a friction of 20 N. What is the work done by the worker’s push?',
    J(Fp * sx), [J(fr * sx, 2), J(m_ * g * sind(th) * sx), J((m_ * g * cosd(th) + fr) * sx)], 'A',
    r'勻速：推力 $=mg\sin15^\circ+20=30.5+20=50.5$ N。$W=50.5\times4.0=%s$ J。80 J：漏了重量沿斜面的分量；122 J：漏了摩擦力；535 J：誤用 $\cos15^\circ$。' % sf(Fp * sx),
    r'Constant speed: push $=mg\sin15^\circ+20=30.5+20=50.5$ N. $W=50.5\times4.0=%s$ J. 80 J: the component of weight along the slope omitted; 122 J: friction omitted; 535 J: $\cos15^\circ$ used.' % sf(Fp * sx),
    **same(inclinefig(15, 6.6, '12 kg', 0.55, up=r'$F$', down='20 N', dlab='4.0 m'))))

# w-mc30 難：F–s 圖求平均力
W0 = 0.5 * 16 * 2 + 16 * 4
Q.append(mc(3,
    r'一部電動絞車拉動一艘小艇上岸。拉力 $F$ 隨小艇的位移 $s$ 的變化如圖所示。在 $s=0$ 至 $s=6.0$ m 期間，絞車的平均拉力是多少？',
    r'An electric winch pulls a small boat ashore. The graph shows how the pulling force $F$ varies with the displacement $s$ of the boat. What is the average pulling force of the winch from $s=0$ to $s=6.0$ m?',
    '%s kN' % sf(W0 / 6), ['8.0 kN', '16 kN', '%s kN' % sf(32 / 3)], 'C',
    r'功 = 面積 $=\frac12\times16\times2.0+16\times4.0=80$ kJ。平均力 $=W/s=80/6.0=%s$ kN。8.0 kN：只取 0 和 16 kN 的平均；16 kN：最大拉力；10.7 kN：把 0、16、16 kN 三個數值平均。' % sf(W0 / 6),
    r'Work = area $=\frac12\times16\times2.0+16\times4.0=80$ kJ. Average force $=W/s=80/6.0=%s$ kN. 8.0 kN: average of 0 and 16 kN only; 16 kN: the maximum force; 10.7 kN: average of the three readings 0, 16 and 16 kN.' % sf(W0 / 6),
    **same(fsgraph([[(0, 0), (2, 16), (6, 16)]], 7, 20, 0.5, 2, 1, 4, yl=r'$F$ / kN'))))

# w-mc31 難：沿封閉路徑推箱，摩擦力的總功
fr = 15
Q.append(mc(3,
    r'一名工人在水平地面上推一個箱子，先向東推 4.0 m，再向北推 3.0 m，再向西推 4.0 m，最後向南推 3.0 m 回到起點。箱子一直受到 15 N 的摩擦力。在整個過程中，摩擦力對箱子所作的總功是多少？',
    r'A worker pushes a box on a level floor 4.0 m east, then 3.0 m north, then 4.0 m west and finally 3.0 m south, back to the starting point. The box experiences a friction of 15 N throughout. What is the total work done by friction on the box during the whole process?',
    J(-fr * 14), ['0', J(-fr * 7), J(fr * 14)], 'B',
    r'摩擦力每一段都與運動方向相反，每一段都作負功：$W=-15\times(4.0+3.0+4.0+3.0)=-210$ J。0：誤以為總位移是零便總功是零；$-105$ J：只計算了一半路程；+210 J：正負倒轉。',
    r'Friction is opposite to the motion on every section, so it does negative work on each: $W=-15\times(4.0+3.0+4.0+3.0)=-210$ J. 0: thinking zero total displacement gives zero work; $-105$ J: only half the path counted; +210 J: sign reversed.'))

# w-mc32 難：判斷 F–s 斜線與功
Q.append(mc(3,
    r'一個物體在水平方向的力 $F$ 作用下沿直線移動。以下哪些敘述必定正確？\par(1)\ 若 $F$ 隨位移均勻增加，則 $F$ 所作的功等於平均力乘以位移。\par(2)\ 若 $F$ 的方向與位移相反，則 $F$ 作負功。\par(3)\ 若 $F$ 所作的功是零，則物體沒有移動。',
    r'An object moves along a straight line under a horizontal force $F$. Which of the following statements must be correct?\par(1)\ If $F$ increases uniformly with displacement, the work done by $F$ equals the average force multiplied by the displacement.\par(2)\ If $F$ is opposite to the displacement, $F$ does negative work.\par(3)\ If the work done by $F$ is zero, the object has not moved.',
    st('12'), [st('2'), st('23'), st('123')], 'A',
    r'(1) $F$–$s$ 圖是直線，面積（梯形）$=\frac12(F_1+F_2)s$，即平均力乘以位移，正確。(2) $\cos180^\circ=-1$，正確。(3) 錯：例如 $F$ 前一段向前、後一段向後，正負的功可以抵消，物體卻有移動。',
    r'(1) The $F$–$s$ graph is a straight line, so the area (a trapezium) $=\frac12(F_1+F_2)s$, i.e. the average force times displacement: correct. (2) $\cos180^\circ=-1$: correct. (3) Wrong: e.g. if $F$ is forward for one part and backward for another, the positive and negative work can cancel even though the object has moved.'))

# w-mc33 中：拉繩把水桶從井中拉上（張力勻速）
m_, h = 8.0, 6.0
Wt, Wn = sf(m_ * g * h), sf(m_ * h, 2)
Q.append(mc(2,
    r'一名村民用一條輕繩把一個盛水的水桶（總質量 8.0 kg）由井中以勻速豎直拉上 6.0 m。以下哪一項正確？',
    r'A villager uses a light rope to pull a bucket of water (total mass 8.0 kg) vertically up a well through 6.0 m at constant speed. Which of the following is correct?',
    ('張力作功 +%s J，重力作功 $-%s$ J。' % (Wt, Wt), 'The tension does +%s J and gravity does $-%s$ J of work.' % (Wt, Wt)),
    [('張力作功 +%s J，重力作功 +%s J。' % (Wt, Wt), 'The tension does +%s J and gravity does +%s J of work.' % (Wt, Wt)),
     ('張力作功 +%s J，重力作功 $-%s$ J。' % (Wn, Wn), 'The tension does +%s J and gravity does $-%s$ J of work.' % (Wn, Wn)),
     ('張力和重力都不作功，因為水桶以勻速移動。', 'Neither the tension nor gravity does work, because the bucket moves at constant speed.')], 'D',
    r'勻速：張力 $=mg=%s$ N（向上），$W_T=%s\times6.0=+%s$ J；重力向下，$W_g=-%s$ J。重力的功不是正值；%s J 漏了 $g$；勻速只表示合力為零，個別的力仍然作功。' % (sf(m_ * g), sf(m_ * g), Wt, Wt, Wn),
    r'Constant speed: tension $=mg=%s$ N upward, so $W_T=%s\times6.0=+%s$ J; gravity is downward, so $W_g=-%s$ J. Gravity’s work is not positive; %s J omits $g$; constant speed only means zero net force, and each force still does work.' % (sf(m_ * g), sf(m_ * g), Wt, Wt, Wn)))
assert sf(m_ * g * h) == '471'

# =====================================================================
# 重力勢能：MC 17 題
# =====================================================================
T = 'pe'

# p-mc1 易
m_, h = 2.5, 1.8
Q.append(mc(1,
    r'一名學生把一本 2.5 kg 的字典由地面拿到 1.8 m 高的書架上。字典的重力勢能增加了多少？',
    r'A student moves a 2.5 kg dictionary from the floor onto a shelf 1.8 m high. By how much does the gravitational potential energy of the dictionary increase?',
    J(m_ * g * h), [J(m_ * h, 2), J(m_ * g), J(0.5 * m_ * g * h)], 'C',
    r'$\Delta PE=mgh=2.5\times9.81\times1.8=%s$ J。4.5 J：漏了 $g$；24.5 J：只計算了重量；22.1 J：誤乘 $\frac12$（與動能公式混淆）。' % sf(m_ * g * h),
    r'$\Delta PE=mgh=2.5\times9.81\times1.8=%s$ J. 4.5 J: $g$ omitted; 24.5 J: only the weight found; 22.1 J: a factor of $\frac12$ wrongly included (confused with KE).' % sf(m_ * g * h)))

# p-mc2 易：斜面只看垂直高度
m_, Ls, h = 4.0, 5.0, 1.2
Q.append(mc(1,
    r'一個 4.0 kg 的木箱被推上一條長 5.0 m 的斜道，斜道頂比底高 1.2 m，如圖所示。木箱的重力勢能增加了多少？',
    r'A 4.0 kg crate is pushed up a ramp 5.0 m long. The top of the ramp is 1.2 m higher than the bottom, as shown. By how much does the gravitational potential energy of the crate increase?',
    J(m_ * g * h), [J(m_ * g * Ls), J(m_ * h, 2), J(m_ * g)], 'A',
    r'重力勢能只取決於垂直高度的改變：$\Delta PE=4.0\times9.81\times1.2=%s$ J。196 J：誤用斜道長度；4.8 J：漏了 $g$；39.2 J：只計算了重量。' % sf(m_ * g * h),
    r'The change in PE depends only on the change in vertical height: $\Delta PE=4.0\times9.81\times1.2=%s$ J. 196 J: ramp length used; 4.8 J: $g$ omitted; 39.2 J: only the weight found.' % sf(m_ * g * h),
    **same(inclinefig(math.degrees(math.asin(1.2 / 5.0)) // 1, 5.6, '4.0 kg', 0.45, Llab='5.0 m', hlab='1.2 m', anglab=False))))

# p-mc3 易：爬樓梯
m_, n, hs = 52, 18, 0.16
H = n * hs
Q.append(mc(1,
    r'一名 52 kg 的學生走上 18 級樓梯，每級高 16 cm。學生的重力勢能增加了多少？',
    r'A 52 kg student walks up 18 steps, each 16 cm high. By how much does the gravitational potential energy of the student increase?',
    SJ(m_ * g * H), [J(m_ * g * hs), SJ(m_ * g * n * 16), J(m_ * H)], 'B',
    r'總高度 $=18\times0.16=2.88$ m。$\Delta PE=52\times9.81\times2.88=1.47\times10^3$ J。81.6 J：只計算了一級；$1.47\times10^5$ J：cm 沒有轉為 m；150 J：漏了 $g$。',
    r'Total height $=18\times0.16=2.88$ m. $\Delta PE=52\times9.81\times2.88=1.47\times10^3$ J. 81.6 J: one step only; $1.47\times10^5$ J: cm not converted to m; 150 J: $g$ omitted.'))

# p-mc4 易：比例
Q.append(mc(1,
    r'一個氣球吊着一個儀器盒，由離地 2.0 m 處升至離地 6.0 m 處。以地面為參考水平，儀器盒的重力勢能變為原來的多少倍？',
    r'A balloon carries an instrument box from 2.0 m above the ground to 6.0 m above the ground. Taking the ground as the reference level, the gravitational potential energy of the box becomes how many times its original value?',
    '3', ['2', '4', '9'], 'D',
    r'$PE=mgh\propto h$。$6.0/2.0=3$ 倍。2 倍：只看高度增加 4.0 m 與 2.0 m 之比；4 倍：把高度增加量 4.0 m 當作倍數；9 倍：誤以為 $PE\propto h^2$。',
    r'$PE=mgh\propto h$, so $6.0/2.0=3$ times. 2: ratio of the rise 4.0 m to 2.0 m; 4: the rise of 4.0 m taken as the factor; 9: $PE\propto h^2$ wrongly assumed.'))

# p-mc5 易：路徑無關
Q.append(mc(1,
    r'兩個相同的箱子被放到同一個平台上。箱子 X 由工人沿樓梯搬上去，箱子 Y 由吊機豎直吊上去。兩個箱子增加的重力勢能比較，以下哪項正確？',
    r'Two identical boxes are placed on the same platform. Box X is carried up the stairs by a worker, while box Y is lifted vertically by a crane. How do the gains in gravitational potential energy of the two boxes compare?',
    ('兩者相同', 'They are equal.'),
    [('X 的較大，因為走樓梯的路程較長', 'X’s is greater, because the path up the stairs is longer.'),
     ('Y 的較大，因為吊機的力較大', 'Y’s is greater, because the crane exerts a larger force.'),
     ('取決於所用的時間', 'It depends on the time taken.')], 'A',
    r'$\Delta PE=mgh$ 只取決於質量和垂直高度的改變，與路徑、所用的力和時間無關。',
    r'$\Delta PE=mgh$ depends only on the mass and the change in vertical height, not on the path, the force used or the time taken.'))

# p-mc6 中：參考水平
Q.append(mc(2,
    r'以下有關重力勢能的敘述，哪些正確？\par(1)\ 物體的重力勢能數值取決於所選的參考水平。\par(2)\ 物體由一點移到另一點時，重力勢能的改變與所選的參考水平無關。\par(3)\ 物體位於參考水平以下時，其重力勢能是負值。',
    r'Which of the following statements about gravitational potential energy are correct?\par(1)\ The value of the PE of an object depends on the chosen reference level.\par(2)\ When an object moves from one point to another, the change in its PE does not depend on the chosen reference level.\par(3)\ When an object is below the reference level, its PE is negative.',
    st('123'), [st('12'), st('13'), st('2')], 'C',
    r'(1) $h$ 由參考水平量起，所以數值取決於參考水平。(2) 改變量 $mg\Delta h$ 只取決於高度差。(3) 低於參考水平時 $h<0$，$PE<0$。三句都正確。',
    r'(1) $h$ is measured from the reference level, so the value depends on it. (2) The change $mg\Delta h$ depends only on the height difference. (3) Below the reference level $h<0$, so $PE<0$. All three are correct.'))

# p-mc7 中：抽水由地下水缸至天台
m_, H = 1500, 3.0 + 42
Q.append(mc(2,
    r'一部水泵把 1500 kg 的水由地面以下 3.0 m 的水缸抽到地面以上 42 m 的天台水箱。水的重力勢能增加了多少？',
    r'A pump raises 1500 kg of water from a tank 3.0 m below ground level to a roof tank 42 m above ground level. By how much does the gravitational potential energy of the water increase?',
    SJ(m_ * g * H), [SJ(m_ * g * 42), SJ(m_ * g * 39), SJ(m_ * H)], 'B',
    r'高度改變 $=3.0+42=45$ m。$\Delta PE=1500\times9.81\times45=6.62\times10^5$ J。$6.18\times10^5$ J：只用 42 m；$5.74\times10^5$ J：把兩個高度相減；$6.75\times10^4$ J：漏了 $g$。',
    r'Change in height $=3.0+42=45$ m. $\Delta PE=1500\times9.81\times45=6.62\times10^5$ J. $6.18\times10^5$ J: 42 m only; $5.74\times10^5$ J: heights subtracted; $6.75\times10^4$ J: $g$ omitted.'))

# p-mc8 中：遠足，海拔
m_, h1, h2 = 65, 120, 860
dh = h2 - h1
Q.append(mc(2,
    r'一名遠足人士連背囊總質量 65 kg，沿一條長 3.2 km 的山徑由海拔 120 m 處走到海拔 860 m 的山頂。其重力勢能增加了多少？',
    r'A hiker with a backpack has a total mass of 65 kg. The hiker walks along a 3.2 km trail from an altitude of 120 m to a summit at an altitude of 860 m. By how much does the gravitational potential energy increase?',
    SJ(m_ * g * dh), [SJ(m_ * g * 3200), SJ(m_ * g * h2), SJ(m_ * g * (h1 + h2))], 'D',
    r'只看垂直高度的改變：$\Delta h=860-120=740$ m。$\Delta PE=65\times9.81\times740=4.72\times10^5$ J。$2.04\times10^6$ J：誤用山徑長度；$5.48\times10^5$ J：只用山頂海拔；$6.25\times10^5$ J：把兩個海拔相加。',
    r'Only the change in vertical height matters: $\Delta h=860-120=740$ m. $\Delta PE=65\times9.81\times740=4.72\times10^5$ J. $2.04\times10^6$ J: trail length used; $5.48\times10^5$ J: summit altitude only; $6.25\times10^5$ J: altitudes added.'))

# p-mc9 中：PE–h 圖求質量
Q.append(mc(2,
    r'圖中顯示一個物體的重力勢能 $PE$ 隨它離地面的高度 $h$ 的變化（以地面為參考水平）。物體的質量是多少？',
    r'The graph shows how the gravitational potential energy $PE$ of an object varies with its height $h$ above the ground (ground as the reference level). What is the mass of the object?',
    '%s kg' % sf(60 / (g * 2.0)), ['30.0 kg', '%s kg' % sf(g * 2.0 / 60), '%s kg' % sf(30 / (g * 2.0))], 'A',
    r'斜率 $=mg=60/2.0=30$ N，$m=30/9.81=%s$ kg。30.0 kg：把斜率當作質量；0.327 kg：比例倒轉；1.53 kg：多除了 2。' % sf(60 / (g * 2.0)),
    r'Slope $=mg=60/2.0=30$ N, so $m=30/9.81=%s$ kg. 30.0 kg: slope taken as the mass; 0.327 kg: ratio inverted; 1.53 kg: divided by 2 once too often.' % sf(60 / (g * 2.0)),
    **same(fsgraph([[(0, 0), (2.0, 60)]], 2.4, 70, 0.2, 5, 0.4, 10, xl=r'$h$ / m', yl=r'$PE$ / J',
                   fmt=lambda v: ('%.1f' % v) if v < 5 else '%g' % v))))

# p-mc10 中：由書架放到桌上，負的改變
m_, h1, h2 = 1.2, 2.1, 0.75
Q.append(mc(2,
    r'一本 1.2 kg 的書由離地 2.1 m 的書架移到離地 0.75 m 的桌面上。書的重力勢能改變了多少？',
    r'A 1.2 kg book is moved from a shelf 2.1 m above the floor to a table top 0.75 m above the floor. What is the change in the gravitational potential energy of the book?',
    J(-m_ * g * (h1 - h2)), [J(m_ * g * (h1 - h2)), J(-m_ * g * h1), J(-m_ * g * h2)], 'B',
    r'$\Delta PE=mg(h_2-h_1)=1.2\times9.81\times(0.75-2.1)=%s$ J（減少）。+15.9 J：正負倒轉；$-24.7$ J：只用 2.1 m；$-8.83$ J：只用 0.75 m。' % sf(-m_ * g * (h1 - h2)),
    r'$\Delta PE=mg(h_2-h_1)=1.2\times9.81\times(0.75-2.1)=%s$ J (a decrease). +15.9 J: sign reversed; $-24.7$ J: 2.1 m only; $-8.83$ J: 0.75 m only.' % sf(-m_ * g * (h1 - h2))))

# p-mc11 中：吊機勻速，判斷
Q.append(mc(2,
    r'一部吊機把一件貨物由地面吊上大廈頂。以下哪些敘述正確？\par(1)\ 若貨物以勻速上升，吊機對貨物所作的功等於貨物增加的重力勢能。\par(2)\ 貨物增加的重力勢能與所用的時間無關。\par(3)\ 若貨物在上升時愈來愈快，吊機對貨物所作的功仍然等於貨物增加的重力勢能。',
    r'A crane lifts a load from the ground to the top of a building. Which of the following statements are correct?\par(1)\ If the load rises at constant speed, the work done by the crane on the load equals the gain in PE of the load.\par(2)\ The gain in PE of the load does not depend on the time taken.\par(3)\ If the load speeds up as it rises, the work done by the crane on the load still equals the gain in PE of the load.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 勻速時吊機的力 $=mg$，所作的功 $=mgh=\Delta PE$。(2) $\Delta PE=mgh$，與時間無關。(3) 加速時吊機的力大於 $mg$，所作的功大於 $\Delta PE$（多出的部分令動能增加），所以錯。',
    r'(1) At constant speed the crane’s force $=mg$, so its work $=mgh=\Delta PE$. (2) $\Delta PE=mgh$ does not depend on time. (3) When speeding up, the crane’s force exceeds $mg$, so its work is greater than $\Delta PE$ (the extra increases the KE): wrong.'))

# p-mc12 中：比較兩物體的勢能
Q.append(mc(2,
    r'物體 X 的質量是 3.0 kg，放在離地 2.0 m 的架上；物體 Y 的質量是 2.0 kg，放在離地 4.0 m 的架上。以地面為參考水平，X 與 Y 的重力勢能之比 $PE_X:PE_Y$ 是多少？',
    r'Object X of mass 3.0 kg is on a shelf 2.0 m above the ground; object Y of mass 2.0 kg is on a shelf 4.0 m above the ground. Taking the ground as the reference level, what is the ratio $PE_X:PE_Y$?',
    '3 : 4', ['4 : 3', '3 : 2', '1 : 1'], 'D',
    r'$PE_X:PE_Y=(3.0\times2.0):(2.0\times4.0)=6:8=3:4$。4 : 3：比例倒轉；3 : 2：只比較了質量；1 : 1：以為質量和高度的影響剛好抵消。',
    r'$PE_X:PE_Y=(3.0\times2.0):(2.0\times4.0)=6:8=3:4$. 4 : 3: ratio inverted; 3 : 2: masses only compared; 1 : 1: assuming the mass and height effects cancel.'))

# p-mc13 中：斜道與直接舉起比較
Q.append(mc(2,
    r'搬運工人要把一部雪櫃搬上貨車車廂。他可以 (I) 直接把雪櫃豎直抬上車廂，或 (II) 沿一條光滑斜板把雪櫃以勻速推上車廂。以下哪些敘述正確？\par(1)\ 方法 (II) 所需的力較小。\par(2)\ 兩種方法中，雪櫃增加的重力勢能相同。\par(3)\ 方法 (II) 中工人對抗重力所作的功較少。',
    r'A removal worker wants to put a refrigerator onto the platform of a lorry. He can (I) lift it vertically onto the platform, or (II) push it up a smooth plank at constant speed. Which of the following statements are correct?\par(1)\ Method (II) needs a smaller force.\par(2)\ The gain in PE of the refrigerator is the same in both methods.\par(3)\ In method (II) the worker does less work against gravity.',
    st('12'), [st('2'), st('13'), st('123')], 'A',
    r'(1) 沿光滑斜板只需推力 $mg\sin\theta<mg$，正確。(2) 垂直高度相同，$\Delta PE$ 相同，正確。(3) 推力較小但距離較長，對抗重力所作的功同樣是 $mgh$，錯。',
    r'(1) On a smooth plank the push needed is only $mg\sin\theta<mg$: correct. (2) Same vertical height, so the same $\Delta PE$: correct. (3) The smaller force acts over a longer distance, and the work against gravity is still $mgh$: wrong.'))

# p-mc14 中：升降機上升 12 層
m_, nf, hf = 800 + 5 * 60, 12, 3.2
Q.append(mc(2,
    r'一部 800 kg 的升降機載着 5 名乘客（每人 60 kg），由 2 樓升至 14 樓。每層高 3.2 m。升降機和乘客的重力勢能共增加了多少？',
    r'A lift of mass 800 kg carries 5 passengers (60 kg each) from the 2nd floor to the 14th floor. Each storey is 3.2 m high. By how much does the total gravitational potential energy of the lift and the passengers increase?',
    SJ(m_ * g * nf * hf), [SJ(m_ * g * 14 * hf), SJ(m_ * g * 13 * hf), SJ(800 * g * nf * hf)], 'B',
    r'上升層數 $=14-2=12$ 層，$h=12\times3.2=38.4$ m；總質量 $=800+5\times60=1100$ kg。$\Delta PE=1100\times9.81\times38.4=4.14\times10^5$ J。$4.83\times10^5$ J：用了 14 層；$4.49\times10^5$ J：數成 13 層；$3.01\times10^5$ J：漏了乘客。',
    r'Number of storeys risen $=14-2=12$, $h=12\times3.2=38.4$ m; total mass $=800+5\times60=1100$ kg. $\Delta PE=1100\times9.81\times38.4=4.14\times10^5$ J. $4.83\times10^5$ J: 14 storeys used; $4.49\times10^5$ J: 13 storeys counted; $3.01\times10^5$ J: passengers left out.'))

# p-mc15 難：繩子由地面提起
m_, Lr = 0.60, 2.0
Q.append(mc(3,
    r'一條長 2.0 m、質量 0.60 kg 的均勻繩子平放在地面上。一名學生提起繩子的一端，直至整條繩子豎直懸掛，下端剛好接觸地面。繩子的重力勢能增加了多少？',
    r'A uniform rope of length 2.0 m and mass 0.60 kg lies flat on the floor. A student lifts one end until the whole rope hangs vertically with its lower end just touching the floor. By how much does the gravitational potential energy of the rope increase?',
    J(m_ * g * Lr / 2), [J(m_ * g * Lr), J(m_ * g * Lr / 4), '0'], 'D',
    r'用重心計算：繩子的重心由地面升至 $2.0/2=1.0$ m。$\Delta PE=0.60\times9.81\times1.0=%s$ J。11.8 J：把整條繩當作升高 2.0 m；2.94 J：重心高度再除以 2；0：以為下端仍在地面便沒有升高。' % sf(m_ * g * Lr / 2),
    r'Use the centre of gravity: it rises from the floor to $2.0/2=1.0$ m. $\Delta PE=0.60\times9.81\times1.0=%s$ J. 11.8 J: whole rope taken to rise 2.0 m; 2.94 J: the height of the centre of gravity halved again; 0: thinking the rope has not risen because its lower end is still on the floor.' % sf(m_ * g * Lr / 2)))

# p-mc16 難：疊磚
mb, t_ = 2.0, 0.080
Wst = mb * g * t_ * (0 + 1 + 2 + 3)
Q.append(mc(3,
    r'四塊相同的磚，每塊質量 2.0 kg、厚 8.0 cm，原本並排平放在地面上。一名工人把它們一塊疊一塊，疊成一條豎直的磚柱。工人最少要作多少功？',
    r'Four identical bricks, each of mass 2.0 kg and thickness 8.0 cm, lie side by side flat on the ground. A worker stacks them one on top of another to form a vertical column. What is the minimum work the worker must do?',
    J(Wst), [J(mb * g * t_ * 10), J(4 * mb * g * 4 * t_), J(mb * g * t_ * 4)], 'C',
    r'最底的磚不用升高，其餘三塊分別升高 $t$、$2t$、$3t$：$W=mgt(0+1+2+3)=2.0\times9.81\times0.080\times6=%s$ J。15.7 J：把最底一塊也當作升高 $t$（$1+2+3+4$）；25.1 J：把四塊都當作升高 $4t$；6.28 J：把每塊都當作只升高 $t$。' % sf(Wst),
    r'The bottom brick is not raised; the others rise by $t$, $2t$ and $3t$: $W=mgt(0+1+2+3)=2.0\times9.81\times0.080\times6=%s$ J. 15.7 J: the bottom brick also raised by $t$ ($1+2+3+4$); 25.1 J: all four raised by $4t$; 6.28 J: each brick raised by $t$ only.' % sf(Wst)))

# p-mc17 難：單擺擺錘拉開
m_, Ls, th = 0.20, 1.5, 40
hh = Ls * (1 - cosd(th))
Q.append(mc(3,
    r'一個 0.20 kg 的擺錘以一條長 1.5 m 的輕繩懸掛。把擺錘拉向一旁，直至繩與豎直成 $40^\circ$（繩保持拉直）。擺錘的重力勢能增加了多少？',
    r'A 0.20 kg pendulum bob hangs from a light string 1.5 m long. The bob is pulled aside until the string makes $40^\circ$ with the vertical (string kept taut). By how much does the gravitational potential energy of the bob increase?',
    J(m_ * g * hh), [J(m_ * g * Ls * sind(th)), J(m_ * g * Ls * cosd(th)), J(m_ * g * Ls)], 'A',
    r'升高 $h=1.5-1.5\cos40^\circ=1.5(1-\cos40^\circ)=%s$ m。$\Delta PE=0.20\times9.81\times%s=%s$ J。1.89 J：把水平移動 $1.5\sin40^\circ$ 當作高度；2.25 J：把 $1.5\cos40^\circ$ 當作高度；2.94 J：把繩長當作高度。' % (sf(hh), sf(hh), sf(m_ * g * hh)),
    r'Rise $h=1.5-1.5\cos40^\circ=1.5(1-\cos40^\circ)=%s$ m. $\Delta PE=0.20\times9.81\times%s=%s$ J. 1.89 J: the horizontal shift $1.5\sin40^\circ$ taken as the height; 2.25 J: $1.5\cos40^\circ$ taken as the height; 2.94 J: string length taken as the height.' % (sf(hh), sf(hh), sf(m_ * g * hh))))

# =====================================================================
# 功：SQ 20 題
# =====================================================================
T = 'work'

# w-sq1 易：拉箱 30°
F, th, sx = 90, 30, 15
Fh = F * cosd(th)
Q.append(sq(1,
    r'一名工人用繩拉一個木箱，張力 90 N，繩與水平成 $30^\circ$。木箱沿水平地面移動了 15 m，如圖所示。',
    r'A worker pulls a wooden crate with a rope. The tension is 90 N and the rope makes $30^\circ$ with the horizontal. The crate moves 15 m along level ground, as shown.',
    [P(1, 2, r'求張力的水平分量。', r'Find the horizontal component of the tension.',
       r'$90\cos30^\circ=%s$ N' % sf(Fh), r'$90\cos30^\circ=%s$ N' % sf(Fh), '1A'),
     P(2, 2, r'求張力對木箱所作的功。', r'Find the work done by the tension on the crate.',
       r'$W=90\times15\times\cos30^\circ$ (1M) $=%s$ J (1A)' % sf(F * sx * cosd(th)), r'$W=90\times15\times\cos30^\circ$ (1M) $=%s$ J (1A)' % sf(F * sx * cosd(th)), '1M+1A'),
     P(1, 2, r'木箱的重量對木箱作了多少功？解釋你的答案。', r'How much work is done by the weight of the crate? Explain your answer.',
       r'零，因為重量豎直向下，與水平位移垂直（$\cos90^\circ=0$）。(1)', r'Zero, because the weight is vertical, perpendicular to the horizontal displacement ($\cos90^\circ=0$). (1)', '1')],
    **same(boxfig(30, '90 N', 'pull', slab='15 m'))))

# w-sq2 易：F–s 圖
Q.append(sq(1,
    r'一名學生用一條橡筋繩沿水平桌面拉動一部手推車。拉力 $F$ 隨手推車位移 $s$ 的變化如圖所示。',
    r'A student pulls a trolley along a horizontal bench with an elastic cord. The graph shows how the pulling force $F$ varies with the displacement $s$ of the trolley.',
    [P(2, 2, r'求拉力在 $s=0$ 至 $s=0.60$ m 期間所作的功。', r'Find the work done by the pull from $s=0$ to $s=0.60$ m.',
       r'面積 $=\frac12\times0.60\times3.0$ (1M) $=0.90$ J (1A)', r'Area $=\frac12\times0.60\times3.0$ (1M) $=0.90$ J (1A)', '1M+1A'),
     P(2, 2, r'求拉力在 $s=0$ 至 $s=1.20$ m 期間所作的總功。', r'Find the total work done by the pull from $s=0$ to $s=1.20$ m.',
       r'$0.90+3.0\times0.60$ (1M) $=2.7$ J (1A)', r'$0.90+3.0\times0.60$ (1M) $=2.7$ J (1A)', '1M+1A')],
    **same(fsgraph([[(0, 0), (0.6, 3.0), (1.2, 3.0)]], 1.4, 4.0, 0.1, 0.5, 0.2, 1.0,
                   fmt=lambda v: ('%.1f' % v))))
)

# w-sq3 易：推箱勻速，各力的功
F, fr, sx, m_ = 40, 40, 6.0, 25
Q.append(sq(1,
    r'一名學生用 40 N 的水平力推一個 25 kg 的箱子，箱子沿水平地面以勻速移動了 6.0 m。箱子受到四個力：推力、摩擦力、重量和法向反作用力。',
    r'A student pushes a 25 kg box with a horizontal force of 40 N. The box moves 6.0 m along level ground at constant velocity. Four forces act on the box: the push, friction, the weight and the normal reaction.',
    [P(1, 1, r'摩擦力的大小是多少？', r'What is the magnitude of the friction?',
       r'40 N（勻速，合力為零）(1)', r'40 N (constant velocity, zero net force) (1)', '1'),
     P(2, 3, r'哪兩個力對箱子作零功？解釋原因。', r'Which two forces do zero work on the box? Explain.',
       r'重量和法向反作用力 (1)；兩者豎直，與水平位移垂直 (1)', r'The weight and the normal reaction (1); both are vertical, perpendicular to the horizontal displacement (1)', '1+1'),
     P(2, 2, r'求摩擦力所作的功及所有力所作的總功。', r'Find the work done by friction and the total work done by all the forces.',
       r'摩擦力：$-40\times6.0=-240$ J (1)；總功 $=240-240=0$ (1)', r'Friction: $-40\times6.0=-240$ J (1); total $=240-240=0$ (1)', '1+1')]))

# w-sq4 易：舉重
m_, h1 = 90, 2.1
Wl = m_ * g * h1
Q.append(sq(1,
    r'一名舉重運動員把一枝 90 kg 的槓鈴由地面以勻速舉至頭頂 2.1 m 高，托住 4.0 s，然後慢慢地以勻速放回地面。',
    r'A weightlifter raises a 90 kg barbell from the floor to 2.1 m above the floor at constant speed, holds it for 4.0 s, and then lowers it slowly back to the floor at constant speed.',
    [P(2, 2, r'求舉起槓鈴時運動員所作的功。', r'Find the work done by the weightlifter in raising the barbell.',
       r'$W=mgh=90\times9.81\times2.1$ (1M) $=%s$ J (1A)' % sf(Wl), r'$W=mgh=90\times9.81\times2.1$ (1M) $=%s$ J (1A)' % sf(Wl), '1M+1A'),
     P(1, 2, r'托住槓鈴的 4.0 s 內，運動員對槓鈴作了多少功？解釋。', r'How much work does the weightlifter do on the barbell during the 4.0 s of holding? Explain.',
       r'零，槓鈴沒有位移。(1)', r'Zero, as the barbell has no displacement. (1)', '1'),
     P(2, 2, r'放回地面時，運動員對槓鈴所作的功是正值還是負值？求其數值。', r'When the barbell is lowered back to the floor, is the work done by the weightlifter on it positive or negative? Find its value.',
       r'負值，因為運動員的力向上而位移向下 (1)；$-%s$ J (1)' % sf(Wl), r'Negative, since his force is upward while the displacement is downward (1); $-%s$ J (1)' % sf(Wl), '1+1')]))

# w-sq5 易：狗拉雪橇
F, sx, th = 120, 500, 20
Q.append(sq(1,
    r'一隻雪橇犬拉着雪橇在水平雪地上前進 500 m，拉力 120 N。',
    r'A sled dog pulls a sled 500 m along level snow with a pulling force of 120 N.',
    [P(2, 2, r'若拉繩保持水平，求拉力所作的功。', r'If the rope is kept horizontal, find the work done by the pull.',
       r'$W=120\times500$ (1M) $=6.00\times10^4$ J (1A)', r'$W=120\times500$ (1M) $=6.00\times10^4$ J (1A)', '1M+1A'),
     P(2, 2, r'若拉繩改為與水平成 $20^\circ$，拉力大小不變，求拉力在同一段路程所作的功。', r'If the rope is instead at $20^\circ$ to the horizontal and the pull keeps the same magnitude, find the work done by the pull over the same distance.',
       r'$W=120\times500\times\cos20^\circ$ (1M) $=%s$ J (1A)' % sci(F * sx * cosd(th)),
       r'$W=120\times500\times\cos20^\circ$ (1M) $=%s$ J (1A)' % sci(F * sx * cosd(th)), '1M+1A')]))

# w-sq6 易：推手推車向下斜
F, th, sx = 60, 25, 30
Q.append(sq(1,
    r'一名顧客推超級市場手推車，推力 60 N，與水平成 $25^\circ$ 向下，如圖所示。手推車沿水平地面移動了 30 m。',
    r'A shopper pushes a supermarket trolley with a force of 60 N directed at $25^\circ$ below the horizontal, as shown. The trolley moves 30 m along level ground.',
    [P(1, 2, r'求推力沿運動方向的分量。', r'Find the component of the push along the direction of motion.',
       r'$60\cos25^\circ=%s$ N (1)' % sf(F * cosd(th)), r'$60\cos25^\circ=%s$ N (1)' % sf(F * cosd(th)), '1'),
     P(2, 2, r'求推力所作的功。', r'Find the work done by the push.',
       r'$W=60\times30\times\cos25^\circ$ (1M) $=%s$ J (1A)' % sf(F * sx * cosd(th)), r'$W=60\times30\times\cos25^\circ$ (1M) $=%s$ J (1A)' % sf(F * sx * cosd(th)), '1M+1A'),
     P(2, 3, r'推力的豎直分量有沒有對手推車作功？解釋為何向下斜推比水平推較費力。', r'Does the vertical component of the push do work on the trolley? Explain why pushing downwards at an angle is harder than pushing horizontally.',
       r'沒有，豎直分量與位移垂直 (1)；向下的分量增大法向反作用力，令摩擦力增大，而且只有部分推力用於推前 (1)',
       r'No, it is perpendicular to the displacement (1); the downward component increases the normal reaction and hence the friction, and only part of the push acts forwards (1)', '1+1')],
    **same(boxfig(25, '60 N', 'push', slab='30 m'))))

# w-sq7 中：沿斜面勻速拉上
m_, th, fr, sx = 5.0, 25, 8.0, 2.4
Wc = m_ * g * sind(th)
Tn = Wc + fr
Q.append(sq(2,
    r'一個 5.0 kg 的木塊被一條平行於斜面的繩以勻速沿一個傾角 $25^\circ$ 的斜面拉上 2.4 m，如圖所示。木塊受到 8.0 N 的摩擦力。',
    r'A 5.0 kg block is pulled 2.4 m up a slope inclined at $25^\circ$ at constant speed by a rope parallel to the slope, as shown. The block experiences a friction of 8.0 N.',
    [P(1, 2, r'求木塊重量沿斜面的分量。', r'Find the component of the weight of the block along the slope.',
       r'$5.0\times9.81\times\sin25^\circ=%s$ N (1)' % sf(Wc), r'$5.0\times9.81\times\sin25^\circ=%s$ N (1)' % sf(Wc), '1'),
     P(2, 2, r'求繩的張力 $T$。', r'Find the tension $T$ in the rope.',
       r'勻速：$T=%s+8.0$ (1M) $=%s$ N (1A)' % (sf(Wc), sf(Tn)), r'Constant speed: $T=%s+8.0$ (1M) $=%s$ N (1A)' % (sf(Wc), sf(Tn)), '1M+1A'),
     P(1, 2, r'求張力所作的功。', r'Find the work done by the tension.',
       r'$%s\times2.4=%s$ J (1)' % (sf(Tn), sf(Tn * sx)), r'$%s\times2.4=%s$ J (1)' % (sf(Tn), sf(Tn * sx)), '1'),
     P(2, 2, r'求重力及摩擦力各自對木塊所作的功。', r'Find the work done on the block by gravity and by friction respectively.',
       r'重力：$-%s\times2.4=-%s$ J (1)；摩擦力：$-8.0\times2.4=-19.2$ J (1)' % (sf(Wc), sf(Wc * sx)),
       r'Gravity: $-%s\times2.4=-%s$ J (1); friction: $-8.0\times2.4=-19.2$ J (1)' % (sf(Wc), sf(Wc * sx)), '1+1')],
    **same(inclinefig(25, 5.4, '5.0 kg', 0.45, up=r'$T$', down='8.0 N', dlab='2.4 m'))))

# w-sq8 中：彈簧 F–x
Q.append(sq(2,
    r'一名學生把一條彈簧慢慢拉長。拉力 $F$ 隨伸長 $x$ 的變化如圖所示。',
    r'A student slowly stretches a spring. The graph shows how the pulling force $F$ varies with the extension $x$.',
    [P(2, 2, r'求把彈簧由原長拉長 0.12 m 所作的功。', r'Find the work done in stretching the spring from its natural length by 0.12 m.',
       r'$\frac12\times15\times0.12$ (1M) $=0.90$ J (1A)', r'$\frac12\times15\times0.12$ (1M) $=0.90$ J (1A)', '1M+1A'),
     P(2, 2, r'求把伸長由 0.06 m 增至 0.12 m 所作的功。', r'Find the work done in increasing the extension from 0.06 m to 0.12 m.',
       r'$\frac12(7.5+15)\times0.06$ (1M) $=0.675$ J (1A)', r'$\frac12(7.5+15)\times0.06$ (1M) $=0.675$ J (1A)', '1M+1A'),
     P(1, 2, r'解釋為何 (b) 的答案大於 (a) 的答案的一半。', r'Explain why the answer to (b) is more than half of the answer to (a).',
       r'後半段的拉力較大（圖線下面積較大），在相同的伸長中作功較多。(1)', r'The force is larger in the second half (larger area under the graph), so more work is done over the same extension. (1)', '1')],
    **same(fsgraph([[(0, 0), (0.12, 15)]], 0.14, 16, 0.01, 1, 0.02, 2, xl=r'$x$ / m',
                   fmt=lambda v: ('%.2f' % v) if v < 1 else '%g' % v))))

# w-sq9 中：煞車力–距離
Q.append(sq(2,
    r'一輛單車煞車時，作用在單車（連騎手）上的煞車力 $F$ 隨距離 $s$ 的變化如圖所示。單車在 $s=8.0$ m 時停下。',
    r'When a bicycle brakes, the braking force $F$ on the bicycle (with rider) varies with the distance $s$ as shown. The bicycle stops at $s=8.0$ m.',
    [P(2, 2, r'求煞車力在整段煞車過程中所作的功（注意正負）。', r'Find the work done by the braking force during the whole braking process (mind the sign).',
       r'面積 $=120\times4.0+\frac12\times120\times4.0=720$ (1M)；功 $=-720$ J (1A)', r'Area $=120\times4.0+\frac12\times120\times4.0=720$ (1M); work $=-720$ J (1A)', '1M+1A'),
     P(2, 2, r'求煞車過程中的平均煞車力。', r'Find the average braking force during the braking.',
       r'$720/8.0$ (1M) $=90$ N (1A)', r'$720/8.0$ (1M) $=90$ N (1A)', '1M+1A'),
     P(1, 2, r'為何煞車力所作的功是負值？', r'Why is the work done by the braking force negative?',
       r'煞車力與位移方向相反。(1)', r'The braking force is opposite to the displacement. (1)', '1')],
    **same(fsgraph([[(0, 120), (4, 120), (8, 0)]], 9, 140, 0.5, 10, 1, 20))))

# w-sq10 中：斜板推鋼琴
m_, h, Ls, F = 150, 1.2, 4.0, 520
Wg = m_ * g * h
Wp = F * Ls
Q.append(sq(2,
    r'搬運工人要把一部 150 kg 的電子琴搬上 1.2 m 高的貨車車廂。他們用一塊長 4.0 m 的木板作斜道，沿木板以 520 N（平行於木板）的力把電子琴以勻速推上車廂，如圖所示。',
    r'Removal workers need to put a 150 kg digital piano onto a lorry platform 1.2 m high. They use a plank 4.0 m long as a ramp and push the piano up the plank at constant speed with a force of 520 N parallel to the plank, as shown.',
    [P(2, 2, r'求電子琴增加的重力勢能。', r'Find the gain in gravitational potential energy of the piano.',
       r'$150\times9.81\times1.2$ (1M) $=%s$ J (1A)' % sf(Wg), r'$150\times9.81\times1.2$ (1M) $=%s$ J (1A)' % sf(Wg), '1M+1A'),
     P(1, 2, r'求工人沿木板所作的功。', r'Find the work done by the workers along the plank.',
       r'$520\times4.0=%s$ J (1)' % sf(Wp), r'$520\times4.0=%s$ J (1)' % sf(Wp), '1'),
     P(2, 2, r'求電子琴所受的平均摩擦力。', r'Find the average friction on the piano.',
       r'對抗摩擦力的功 $=%s-%s=%s$ J (1M)；$f=%s/4.0=%s$ N (1A)' % (sf(Wp, 4), sf(Wg, 4), sf(Wp - Wg), sf(Wp - Wg), sf((Wp - Wg) / Ls)),
       r'Work against friction $=%s-%s=%s$ J (1M); $f=%s/4.0=%s$ N (1A)' % (sf(Wp, 4), sf(Wg, 4), sf(Wp - Wg), sf(Wp - Wg), sf((Wp - Wg) / Ls)), '1M+1A'),
     P(1, 2, r'工人所作的功比直接抬起更多，為何仍然用斜道？', r'The workers do more work than lifting directly. Why do they still use the ramp?',
       r'所需的力（520 N）遠小於電子琴的重量（%s N）。(1)' % sf(m_ * g), r'The force needed (520 N) is much smaller than the weight of the piano (%s N). (1)' % sf(m_ * g), '1')],
    **same(inclinefig(math.degrees(math.asin(1.2 / 4.0)) // 1, 5.6, '', 0.45, up='520 N', Llab='4.0 m', hlab='1.2 m', anglab=False))))

# w-sq11 中：不同角度的功（表）
F, sx = 50, 10
vals = [F * sx * cosd(a) for a in (0, 30, 60, 90)]
Q.append(sq(2,
    r'一名小童用 50 N 的力拉一部玩具車，玩具車沿水平地面移動 10 m。拉力與水平所成的角 $\theta$ 不同時，拉力所作的功 $W$ 記錄在下表（部分未填）。',
    r'A child pulls a toy wagon with a force of 50 N, and the wagon moves 10 m along level ground. The work $W$ done by the pull for different angles $\theta$ between the pull and the horizontal is recorded in the table (partly blank).',
    [P(2, 2, r'求表中 $\theta=30^\circ$ 及 $\theta=60^\circ$ 時的 $W$。', r'Find $W$ for $\theta=30^\circ$ and $\theta=60^\circ$ in the table.',
       r'$500\cos30^\circ=%s$ J (1)；$500\cos60^\circ=%s$ J (1)' % (sf(vals[1]), sf(vals[2])), r'$500\cos30^\circ=%s$ J (1); $500\cos60^\circ=%s$ J (1)' % (sf(vals[1]), sf(vals[2])), '1+1'),
     P(2, 2, r'為何 $\theta=90^\circ$ 時 $W=0$？此時玩具車還會不會沿地面移動？', r'Why is $W=0$ when $\theta=90^\circ$? Would the wagon still move along the ground in that case?',
       r'拉力與位移垂直 (1)；拉力沒有水平分量，玩具車不會被拉動（靜止）(1)', r'The pull is perpendicular to the displacement (1); it has no horizontal component, so the wagon is not pulled along (stays at rest) (1)', '1+1'),
     P(1, 2, r'寫出 $W$ 與 $\theta$ 的關係式。', r'Write an expression relating $W$ and $\theta$.',
       r'$W=500\cos\theta$ (J) (1)', r'$W=500\cos\theta$ (J) (1)', '1')],
    fig_zh=table([(r'$\theta$', [r'$0^\circ$', r'$30^\circ$', r'$60^\circ$', r'$90^\circ$']), (r'$W$ / J', ['500', '', '', '0'])], cw=1.5, hw=1.6),
    fig_en=table([(r'$\theta$', [r'$0^\circ$', r'$30^\circ$', r'$60^\circ$', r'$90^\circ$']), (r'$W$ / J', ['500', '', '', '0'])], cw=1.5, hw=1.6)))

# w-sq12 中：拖過地面再抬上平台
m_, fr, sx, h = 40, 150, 10, 1.2
Q.append(sq(2,
    r'一名工人先用水平力把一個 40 kg 的貨箱以勻速沿水平地面拖動 10 m，貨箱受到 150 N 的摩擦力；然後把貨箱以勻速豎直抬上 1.2 m 高的平台。',
    r'A worker first drags a 40 kg crate 10 m along level ground at constant velocity with a horizontal force; the crate experiences a friction of 150 N. He then lifts the crate vertically at constant speed onto a platform 1.2 m high.',
    [P(2, 2, r'求工人在拖動貨箱時所作的功。', r'Find the work done by the worker in dragging the crate.',
       r'拉力 $=150$ N (1M)；$W=150\times10=1500$ J (1A)', r'Pull $=150$ N (1M); $W=150\times10=1500$ J (1A)', '1M+1A'),
     P(2, 2, r'求工人在抬起貨箱時所作的功。', r'Find the work done by the worker in lifting the crate.',
       r'$40\times9.81\times1.2$ (1M) $=%s$ J (1A)' % sf(m_ * g * h), r'$40\times9.81\times1.2$ (1M) $=%s$ J (1A)' % sf(m_ * g * h), '1M+1A'),
     P(1, 2, r'求工人所作的總功。', r'Find the total work done by the worker.',
       r'$1500+%s=%s$ J (1)' % (sf(m_ * g * h), sf(1500 + m_ * g * h)), r'$1500+%s=%s$ J (1)' % (sf(m_ * g * h), sf(1500 + m_ * g * h)), '1')]))

# w-sq13 中：搬箱上樓及走廊
m_, h, sx = 12, 3.5, 20
Q.append(sq(2,
    r'一名學生捧着一個 12 kg 的箱子，以勻速走上樓梯，升高了 3.5 m，然後沿水平走廊以勻速走了 20 m。',
    r'A student carries a 12 kg box up the stairs at constant speed, rising 3.5 m, and then walks 20 m along a level corridor at constant velocity.',
    [P(2, 2, r'求學生在樓梯上對箱子所作的功。', r'Find the work done by the student on the box on the stairs.',
       r'$12\times9.81\times3.5$ (1M) $=%s$ J (1A)' % sf(m_ * g * h), r'$12\times9.81\times3.5$ (1M) $=%s$ J (1A)' % sf(m_ * g * h), '1M+1A'),
     P(2, 3, r'在走廊上，學生對箱子作了多少功？解釋。', r'How much work does the student do on the box along the corridor? Explain.',
       r'零 (1)；學生對箱子的力豎直向上，與水平位移垂直 (1)', r'Zero (1); the student’s force on the box is vertically upward, perpendicular to the horizontal displacement (1)', '1+1'),
     P(1, 2, r'求在整個過程中重力對箱子所作的功。', r'Find the work done by gravity on the box during the whole process.',
       r'$-%s$ J (1)' % sf(m_ * g * h), r'$-%s$ J (1)' % sf(m_ * g * h), '1')]))

# w-sq14 中：落球與空氣阻力
m_, h, fa = 0.15, 20, 0.25
Wg = m_ * g * h
Q.append(sq(2,
    r'一個 0.15 kg 的球由 20 m 高處由靜止落下，下落時受到平均 0.25 N 的空氣阻力。',
    r'A 0.15 kg ball is released from rest at a height of 20 m. It experiences an average air resistance of 0.25 N as it falls.',
    [P(2, 2, r'求重力對球所作的功。', r'Find the work done by gravity on the ball.',
       r'$0.15\times9.81\times20$ (1M) $=%s$ J (1A)' % sf(Wg), r'$0.15\times9.81\times20$ (1M) $=%s$ J (1A)' % sf(Wg), '1M+1A'),
     P(1, 2, r'求空氣阻力對球所作的功。', r'Find the work done by air resistance on the ball.',
       r'$-0.25\times20=-5.0$ J (1)', r'$-0.25\times20=-5.0$ J (1)', '1'),
     P(2, 2, r'求所有力對球所作的總功，並說明這個總功與重力所作的功比較為何較小。', r'Find the total work done on the ball by all forces, and state why it is smaller than the work done by gravity.',
       r'$%s-5.0=%s$ J (1)；空氣阻力作負功 (1)' % (sf(Wg), sf(Wg - 5.0)), r'$%s-5.0=%s$ J (1); air resistance does negative work (1)' % (sf(Wg), sf(Wg - 5.0)), '1+1')]))

# w-sq15 中：推土機 F 隨 s 增加
Wd = 0.5 * (2000 + 6000) * 8
Q.append(sq(2,
    r'一部推土機推動泥土前進。由於泥土愈積愈多，推力 $F$ 隨位移 $s$ 均勻增加，如圖所示。',
    r'A bulldozer pushes soil forward. As more and more soil piles up, the pushing force $F$ increases uniformly with the displacement $s$, as shown.',
    [P(2, 2, r'求推力在首 8.0 m 內所作的功。', r'Find the work done by the push in the first 8.0 m.',
       r'梯形面積 $=\frac12(2.0+6.0)\times8.0$ (1M) $=32$ kJ (1A)', r'Trapezium area $=\frac12(2.0+6.0)\times8.0$ (1M) $=32$ kJ (1A)', '1M+1A'),
     P(1, 2, r'求這 8.0 m 內的平均推力。', r'Find the average push over these 8.0 m.',
       r'$32/8.0=4.0$ kN (1)', r'$32/8.0=4.0$ kN (1)', '1'),
     P(2, 2, r'若推力繼續以相同的方式增加，求推力在 $s=8.0$ m 至 $s=10.0$ m 期間所作的功。', r'If the push keeps increasing in the same way, find the work done by the push from $s=8.0$ m to $s=10.0$ m.',
       r'$s=10.0$ m 時 $F=7.0$ kN (1M)；$\frac12(6.0+7.0)\times2.0=13$ kJ (1A)', r'At $s=10.0$ m, $F=7.0$ kN (1M); $\frac12(6.0+7.0)\times2.0=13$ kJ (1A)', '1M+1A')],
    **same(fsgraph([[(0, 2), (8, 6)]], 9, 7, 0.5, 0.5, 1, 1, yl=r'$F$ / kN'))))

# w-sq16 中：吊船以勻速下降
m_, h = 320, 15
Wg = m_ * g * h
Q.append(sq(2,
    r'大廈外牆清潔用的吊船（連工人總質量 320 kg）由鋼纜吊着，以勻速由天台下降 15 m。',
    r'A gondola used for cleaning the outside of a building (total mass with workers 320 kg) hangs from steel cables and is lowered 15 m from the roof at constant speed.',
    [P(2, 2, r'求重力對吊船所作的功。', r'Find the work done by gravity on the gondola.',
       r'$320\times9.81\times15$ (1M) $=%s$ J (1A)' % sci(Wg), r'$320\times9.81\times15$ (1M) $=%s$ J (1A)' % sci(Wg), '1M+1A'),
     P(2, 2, r'求鋼纜對吊船所作的功。', r'Find the work done by the cables on the gondola.',
       r'張力 $=mg$（勻速），方向向上 (1)；$W=%s$ J (1)' % sci(-Wg), r'Tension $=mg$ (constant speed), upward (1); $W=%s$ J (1)' % sci(-Wg), '1+1'),
     P(1, 2, r'作用在吊船上所有力所作的總功是多少？', r'What is the total work done by all the forces on the gondola?',
       r'零 (1)', r'Zero (1)', '1')]))

# w-sq17 難：斜坡上以繩斜拉雪橇
m_, al, be, Tn, fr, sx = 25, 10, 20, 90, 50, 30
WT = Tn * sx * cosd(be)
Wg = -m_ * g * sind(al) * sx
Wf = -fr * sx
Q.append(sq(3,
    r'一名滑雪者用繩把一架 25 kg 的雪橇沿一個傾角 $10^\circ$ 的雪坡拉上 30 m。繩的張力為 90 N，繩與坡面成 $20^\circ$，如圖所示。雪橇受到 50 N 的摩擦力。',
    r'A skier uses a rope to pull a 25 kg sledge 30 m up a snow slope inclined at $10^\circ$. The tension in the rope is 90 N and the rope makes $20^\circ$ with the slope, as shown. The sledge experiences a friction of 50 N.',
    [P(2, 2, r'求張力所作的功。', r'Find the work done by the tension.',
       r'$90\times30\times\cos20^\circ$ (1M) $=%s$ J (1A)' % sf(WT), r'$90\times30\times\cos20^\circ$ (1M) $=%s$ J (1A)' % sf(WT), '1M+1A'),
     P(2, 2, r'求重力所作的功。', r'Find the work done by gravity.',
       r'$-25\times9.81\times\sin10^\circ\times30$ (1M) $=%s$ J (1A)' % sf(Wg), r'$-25\times9.81\times\sin10^\circ\times30$ (1M) $=%s$ J (1A)' % sf(Wg), '1M+1A'),
     P(1, 2, r'求摩擦力所作的功。', r'Find the work done by friction.',
       r'$-50\times30=-1500$ J (1)', r'$-50\times30=-1500$ J (1)', '1'),
     P(2, 3, r'求所有力所作的總功。雪橇是在加速、減速還是勻速移動？解釋。', r'Find the total work done by all the forces. Is the sledge speeding up, slowing down or moving at constant speed? Explain.',
       r'總功 $=%s%s-1500=%s$ J (1)（法向反作用力不作功）；總功為負，合力沿斜坡向下，雪橇減速 (1)' % (sf(WT), sf(Wg), sf(WT + Wg + Wf)),
       r'Total $=%s%s-1500=%s$ J (1) (the normal reaction does no work); the total is negative, so the net force is down the slope and the sledge slows down (1)' % (sf(WT), sf(Wg), sf(WT + Wg + Wf)), '1+1')],
    **same(inclinefig(10, 8.0, '', 0.55, rope=(20, '90 N'), down='50 N', dlab='30 m'))))
assert WT + Wg + Wf < 0

# w-sq18 難：推壞車 F–s 圖，摩擦力固定
Wpush = 400 * 6 + 0.5 * 400 * 4
Wfr = -300 * 10
Q.append(sq(3,
    r'一名司機推動一部壞了的汽車沿水平路面前進 10 m。他的推力 $F$（水平）隨位移 $s$ 的變化如圖所示。汽車一直受到 300 N 的恒定阻力。',
    r'A driver pushes a broken-down car 10 m along a level road. The graph shows how his horizontal push $F$ varies with the displacement $s$. The car experiences a constant resistive force of 300 N throughout.',
    [P(2, 2, r'求推力所作的功。', r'Find the work done by the push.',
       r'面積 $=400\times6.0+\frac12\times400\times4.0$ (1M) $=%s$ J (1A)' % sf(Wpush), r'Area $=400\times6.0+\frac12\times400\times4.0$ (1M) $=%s$ J (1A)' % sf(Wpush), '1M+1A'),
     P(1, 2, r'求阻力所作的功。', r'Find the work done by the resistive force.',
       r'$-300\times10=-3000$ J (1)', r'$-300\times10=-3000$ J (1)', '1'),
     P(2, 3, r'求作用在汽車上的合力在這 10 m 內所作的功。在 $s=6.0$ m 之後，合力的方向如何？', r'Find the work done by the net force on the car over the 10 m. What is the direction of the net force after $s=6.0$ m?',
       r'$%s-3000=%s$ J (1)；$s=6.0$ m 後推力逐漸小於 300 N（約 $s=7.0$ m 起），合力變為向後 (1)' % (sf(Wpush), sf(Wpush + Wfr)),
       r'$%s-3000=%s$ J (1); after $s=6.0$ m the push falls and becomes less than 300 N (from about $s=7.0$ m), so the net force becomes backward (1)' % (sf(Wpush), sf(Wpush + Wfr)), '1+1')],
    **same(fsgraph([[(0, 400), (6, 400), (10, 0)]], 11, 500, 1, 50, 1, 100,
                   extra=r'\draw[dashed] (0,3.0) -- (5.5,3.0) node[right,font=\footnotesize] {300 N};'))))

# w-sq19 難：實驗量度拉動木塊的功
Q.append(sq(3,
    r'一名學生要量度用彈簧秤沿實驗桌水平拉動一個木塊一段距離時所作的功。裝置如圖所示。',
    r'A student wants to measure the work done in pulling a wooden block horizontally along a bench through a certain distance using a spring balance. The set-up is shown.',
    [P(3, 4, r'描述實驗步驟，並說明需要量度的物理量。', r'Describe the procedure and state the physical quantities to be measured.',
       r'保持彈簧秤水平，拉動木塊使其以勻速（穩定讀數）移動 (1)；記下彈簧秤讀數 $F$ (1)；用米尺量度木塊移動的距離 $s$，求 $W=Fs$ (1)',
       r'Keep the spring balance horizontal and pull the block so that it moves at constant speed (steady reading) (1); record the spring balance reading $F$ (1); measure the distance $s$ moved with the metre rule and find $W=Fs$ (1)', '1+1+1'),
     P(1, 2, r'為何要保持彈簧秤水平？', r'Why should the spring balance be kept horizontal?',
       r'令拉力與位移同方向（否則要乘 $\cos\theta$，且會改變摩擦力）。(1)', r'So that the pull is along the displacement (otherwise a factor $\cos\theta$ is needed and the friction changes). (1)', '1'),
     P(2, 3, r'若讀數為 2.4 N，木塊移動了 0.80 m，求所作的功。若改用一個表面較粗糙的木塊，重複實驗，預測結果有何改變並解釋。', r'If the reading is 2.4 N and the block moves 0.80 m, find the work done. Predict how the result changes if a block with a rougher surface is used instead, and explain.',
       r'$2.4\times0.80=1.92$ J (1)；功增加，因為摩擦力較大，勻速所需的拉力較大 (1)', r'$2.4\times0.80=1.92$ J (1); the work increases, because the friction is larger and a larger pull is needed for constant speed (1)', '1+1')],
    **figs(bench)))

# w-sq20 難：水平拉 vs 斜拉
f1, f2, th, sx = 60, 48, 35, 12
T1 = f1
T2 = f2 / cosd(th)
Q.append(sq(3,
    r'一名學生要把一個箱子沿水平地面以勻速拉動 12 m。\par 方法 I：繩保持水平，箱子所受的摩擦力是 60 N。\par 方法 II：繩與水平成 $35^\circ$，由於法向反作用力減少，箱子所受的摩擦力減至 48 N。',
    r'A student pulls a box 12 m along level ground at constant velocity.\par Method I: the rope is horizontal and the friction on the box is 60 N.\par Method II: the rope is at $35^\circ$ to the horizontal; because the normal reaction is reduced, the friction on the box falls to 48 N.',
    [P(2, 3, r'求兩種方法中繩的張力。', r'Find the tension in the rope in each method.',
       r'I：$T=60$ N (1)；II：$T\cos35^\circ=48$，$T=%s$ N (1)' % sf(T2), r'I: $T=60$ N (1); II: $T\cos35^\circ=48$, $T=%s$ N (1)' % sf(T2), '1+1'),
     P(2, 2, r'求兩種方法中張力所作的功。', r'Find the work done by the tension in each method.',
       r'I：$60\times12=720$ J (1)；II：$%s\times12\times\cos35^\circ=576$ J (1)' % sf(T2), r'I: $60\times12=720$ J (1); II: $%s\times12\times\cos35^\circ=576$ J (1)' % sf(T2), '1+1'),
     P(2, 3, r'哪種方法所需的張力較小？哪種方法所作的功較少？解釋為何方法 II 所作的功較少。', r'Which method needs a smaller tension? Which needs less work? Explain why method II needs less work.',
       r'方法 II 張力較小、作功也較少 (1)；勻速時張力所作的功等於對抗摩擦力所作的功，II 的摩擦力較小 (1)',
       r'Method II needs both a smaller tension and less work (1); at constant velocity the work done by the tension equals the work done against friction, which is smaller in II (1)', '1+1')]))
assert sf(T2 * sx * cosd(th)) == '576'

# =====================================================================
# 重力勢能：SQ 10 題
# =====================================================================
T = 'pe'

# p-sq1 易：啞鈴
m_, h = 6.0, 0.55
Q.append(sq(1,
    r'一名學生把一個 6.0 kg 的啞鈴由肩膊高度以勻速豎直舉高 0.55 m。',
    r'A student raises a 6.0 kg dumbbell vertically through 0.55 m from shoulder height at constant speed.',
    [P(2, 2, r'求啞鈴增加的重力勢能。', r'Find the gain in gravitational potential energy of the dumbbell.',
       r'$6.0\times9.81\times0.55$ (1M) $=%s$ J (1A)' % sf(m_ * g * h), r'$6.0\times9.81\times0.55$ (1M) $=%s$ J (1A)' % sf(m_ * g * h), '1M+1A'),
     P(2, 2, r'學生對啞鈴所作的功是多少？解釋。', r'How much work does the student do on the dumbbell? Explain.',
       r'%s J (1)；勻速時舉力等於重量，所作的功全部轉為重力勢能 (1)' % sf(m_ * g * h), r'%s J (1); at constant speed the lifting force equals the weight, so all the work becomes PE (1)' % sf(m_ * g * h), '1+1')]))

# p-sq2 易：遠足路線表
m_ = 55
alts = [('A', 80), ('B', 350), ('C', 510), ('D', 230)]
Q.append(sq(1,
    r'一名 55 kg 的遠足人士沿一條路線經過四個檢查站 A、B、C、D。各檢查站的海拔如下表所示。',
    r'A 55 kg hiker passes four checkpoints A, B, C and D along a route. The altitudes of the checkpoints are shown in the table.',
    [P(2, 2, r'求由 A 至 C 遠足人士增加的重力勢能。', r'Find the gain in gravitational potential energy of the hiker from A to C.',
       r'$55\times9.81\times(510-80)$ (1M) $=%s$ J (1A)' % sci(m_ * g * 430), r'$55\times9.81\times(510-80)$ (1M) $=%s$ J (1A)' % sci(m_ * g * 430), '1M+1A'),
     P(2, 2, r'求由 C 至 D 重力勢能的改變，並註明增加或減少。', r'Find the change in PE from C to D, stating whether it is an increase or a decrease.',
       r'$55\times9.81\times(230-510)=%s$ J (1)；減少 (1)' % sci(m_ * g * (230 - 510)), r'$55\times9.81\times(230-510)=%s$ J (1); a decrease (1)' % sci(m_ * g * (230 - 510)), '1+1'),
     P(1, 2, r'由 A 到 D，重力勢能的總改變取決於所行的路線長度嗎？', r'Does the total change in PE from A to D depend on the length of the route taken?',
       r'不，只取決於 A 與 D 的高度差。(1)', r'No, it depends only on the difference in height between A and D. (1)', '1')],
    fig_zh=table([('檢查站', ['A', 'B', 'C', 'D']), ('海拔 / m', [str(a) for _, a in alts])], cw=1.3, hw=2.4),
    fig_en=table([('checkpoint', ['A', 'B', 'C', 'D']), ('altitude / m', [str(a) for _, a in alts])], cw=1.3, hw=2.4)))

# p-sq3 易：書架參考水平
m_ = 0.50
Q.append(sq(1,
    r'一本 0.50 kg 的書 P 放在離地 0.80 m 的桌面上。旁邊有一個離地 2.10 m 的書架，如圖所示。（書的厚度可略去不計。）',
    r'A 0.50 kg book P lies on a table top 0.80 m above the floor. Nearby there is a shelf 2.10 m above the floor, as shown. (Ignore the thickness of the book.)',
    [P(1, 2, r'以地面為參考水平，求書在桌面上的重力勢能。', r'Taking the floor as the reference level, find the PE of the book on the table.',
       r'$0.50\times9.81\times0.80=%s$ J (1)' % sf(m_ * g * 0.8), r'$0.50\times9.81\times0.80=%s$ J (1)' % sf(m_ * g * 0.8), '1'),
     P(2, 2, r'以桌面為參考水平，求書放在書架上的重力勢能，以及書放在地面上的重力勢能。', r'Taking the table top as the reference level, find the PE of the book on the shelf and on the floor.',
       r'書架：$0.50\times9.81\times1.30=%s$ J (1)；地面：$%s$ J (1)' % (sf(m_ * g * 1.3), sf(-m_ * g * 0.8)),
       r'Shelf: $0.50\times9.81\times1.30=%s$ J (1); floor: $%s$ J (1)' % (sf(m_ * g * 1.3), sf(-m_ * g * 0.8)), '1+1'),
     P(1, 2, r'把書由桌面移到書架，重力勢能的改變是否取決於所選的參考水平？', r'When the book is moved from the table to the shelf, does the change in PE depend on the chosen reference level?',
       r'不，改變都是 %s J。(1)' % sf(m_ * g * 1.3), r'No, the change is %s J in both cases. (1)' % sf(m_ * g * 1.3), '1')],
    **figs(shelves)))

# p-sq4 中：水塔
V, rho, h = 2.0, 1000, 25
m_ = V * rho
Q.append(sq(2,
    r'一部水泵把 2.0 m$^3$ 的水由地面抽上 25 m 高的水塔。水的密度是 1000 kg m$^{-3}$。',
    r'A pump raises 2.0 m$^3$ of water from ground level to a water tower 25 m high. The density of water is 1000 kg m$^{-3}$.',
    [P(1, 1, r'求水的質量。', r'Find the mass of the water.', r'$2.0\times1000=2000$ kg (1)', r'$2.0\times1000=2000$ kg (1)', '1'),
     P(2, 2, r'求水增加的重力勢能。', r'Find the gain in PE of the water.',
       r'$2000\times9.81\times25$ (1M) $=%s$ J (1A)' % sci(m_ * g * h), r'$2000\times9.81\times25$ (1M) $=%s$ J (1A)' % sci(m_ * g * h), '1M+1A'),
     P(2, 3, r'水泵實際所作的功大於 (b) 的答案。提出兩個原因。', r'The actual work done by the pump is greater than the answer to (b). Suggest two reasons.',
       r'任何兩項：水在水管中受摩擦（阻力）；水離開水管時具有動能；水泵本身運件的摩擦 (1+1)', r'Any two: friction (resistance) on the water in the pipe; the water leaves the pipe with KE; friction in the moving parts of the pump (1+1)', '1+1')]))

# p-sq5 中：斜道推手推車
m_, Ls, h = 30, 2.5, 0.60
dPE = m_ * g * h
Q.append(sq(2,
    r'一部 30 kg 的手推車被沿一條光滑斜道以勻速推上，斜道長 2.5 m，頂端比底端高 0.60 m，推力平行於斜道，如圖所示。',
    r'A 30 kg trolley is pushed at constant speed up a smooth ramp 2.5 m long whose top is 0.60 m higher than its bottom. The push is parallel to the ramp, as shown.',
    [P(2, 2, r'求手推車增加的重力勢能。', r'Find the gain in PE of the trolley.',
       r'$30\times9.81\times0.60$ (1M) $=%s$ J (1A)' % sf(dPE), r'$30\times9.81\times0.60$ (1M) $=%s$ J (1A)' % sf(dPE), '1M+1A'),
     P(2, 2, r'利用 (a) 的結果，求所需的推力 $F$。', r'Using the result of (a), find the push $F$ needed.',
       r'$F\times2.5=%s$ (1M)；$F=%s$ N (1A)' % (sf(dPE), sf(dPE / Ls)), r'$F\times2.5=%s$ (1M); $F=%s$ N (1A)' % (sf(dPE), sf(dPE / Ls)), '1M+1A'),
     P(1, 2, r'若直接把手推車豎直抬高 0.60 m，最少要用多大的力？', r'If the trolley is lifted vertically through 0.60 m instead, what is the minimum force needed?',
       r'$mg=%s$ N (1)' % sf(m_ * g), r'$mg=%s$ N (1)' % sf(m_ * g), '1')],
    **same(inclinefig(math.degrees(math.asin(0.6 / 2.5)) // 1, 5.6, '', 0.45, up=r'$F$', Llab='2.5 m', hlab='0.60 m', anglab=False))))

# p-sq6 中：PE–h 圖兩物體
Q.append(sq(2,
    r'圖中顯示兩個物體 X 和 Y 的重力勢能 $PE$ 隨它們離地面的高度 $h$ 的變化（以地面為參考水平）。',
    r'The graph shows how the gravitational potential energy $PE$ of two objects X and Y varies with their height $h$ above the ground (ground as the reference level).',
    [P(2, 2, r'求 X 的質量。', r'Find the mass of X.',
       r'斜率 $=mg=40/2.0=20$ N (1M)；$m=20/9.81=%s$ kg (1A)' % sf(20 / g), r'Slope $=mg=40/2.0=20$ N (1M); $m=20/9.81=%s$ kg (1A)' % sf(20 / g), '1M+1A'),
     P(1, 2, r'Y 的重力勢能為 30 J 時，Y 離地多高？', r'At what height is the PE of Y equal to 30 J?',
       r'Y 的斜率 $=10$ N，$h=30/10=3.0$ m (1)', r'Slope of Y $=10$ N, $h=30/10=3.0$ m (1)', '1'),
     P(2, 2, r'X 和 Y 哪一個的質量較大？用圖線解釋。', r'Which of X and Y has the larger mass? Explain using the graph.',
       r'X (1)；X 的圖線較陡，斜率 $mg$ 較大 (1)', r'X (1); the line for X is steeper, so its slope $mg$ is larger (1)', '1+1')],
    **same(fsgraph([[(0, 0), (3.0, 60)], [(0, 0), (4.0, 40)]], 4.4, 70, 0.2, 5, 0.4, 10, xl=r'$h$ / m', yl=r'$PE$ / J',
                   fmt=lambda v: ('%.1f' % v) if v < 5 else '%g' % v,
                   extra=r'\node[left,inner sep=2pt] at (7.4,6.0) {X}; \node[below right,inner sep=2pt] at (10.0,4.0) {Y};'))))

# p-sq7 中：疊書
m_, t_, n = 0.80, 0.040, 5
Wtot = m_ * g * t_ * sum(range(n))
Q.append(sq(2,
    r'五本相同的書，每本質量 0.80 kg、厚 4.0 cm，原本並排平放在桌面上。一名學生把它們疊成一疊。',
    r'Five identical books, each of mass 0.80 kg and thickness 4.0 cm, lie side by side flat on a table. A student stacks them into a single pile.',
    [P(1, 2, r'放在最頂的書升高了多少？', r'By how much is the top book raised?',
       r'$4\times4.0=16$ cm（0.16 m）(1)', r'$4\times4.0=16$ cm (0.16 m) (1)', '1'),
     P(2, 2, r'求最頂那本書增加的重力勢能。', r'Find the gain in PE of the top book.',
       r'$0.80\times9.81\times0.16$ (1M) $=%s$ J (1A)' % sf(m_ * g * 0.16), r'$0.80\times9.81\times0.16$ (1M) $=%s$ J (1A)' % sf(m_ * g * 0.16), '1M+1A'),
     P(2, 3, r'求五本書總共增加的重力勢能。', r'Find the total gain in PE of the five books.',
       r'升高 $0+4+8+12+16=40$ cm (1M)；$0.80\times9.81\times0.40=%s$ J (1A)' % sf(Wtot), r'Rises $0+4+8+12+16=40$ cm (1M); $0.80\times9.81\times0.40=%s$ J (1A)' % sf(Wtot), '1M+1A')]))

# p-sq8 中：攀石
m_, h1, h2 = 58 + 7, 25, 10
Q.append(sq(2,
    r'一名 58 kg 的攀石者帶着 7.0 kg 的裝備，沿一幅石壁攀上 25 m，然後沿另一條路線下降 10 m 到一個平台休息。',
    r'A 58 kg rock climber carries 7.0 kg of equipment and climbs 25 m up a rock face. She then descends 10 m by another route to a ledge to rest.',
    [P(2, 2, r'求攀石者連裝備在攀上 25 m 後增加的重力勢能。', r'Find the gain in PE of the climber with equipment after climbing 25 m.',
       r'$65\times9.81\times25$ (1M) $=%s$ J (1A)' % sci(m_ * g * h1), r'$65\times9.81\times25$ (1M) $=%s$ J (1A)' % sci(m_ * g * h1), '1M+1A'),
     P(2, 2, r'以起點為參考水平，求她在平台上的重力勢能。', r'Taking the starting point as the reference level, find her PE on the ledge.',
       r'高度 $=25-10=15$ m (1M)；$65\times9.81\times15=%s$ J (1A)' % sci(m_ * g * 15), r'Height $=25-10=15$ m (1M); $65\times9.81\times15=%s$ J (1A)' % sci(m_ * g * 15), '1M+1A'),
     P(1, 2, r'若她沿一條較長而較平緩的路線到達同一平台，(b) 的答案會否改變？', r'If she reached the same ledge by a longer, gentler route, would the answer to (b) change?',
       r'不會，重力勢能只取決於高度。(1)', r'No, the PE depends only on the height. (1)', '1')]))

# p-sq9 難：木板豎起
m_, Lp, th = 18, 3.0, 30
Q.append(sq(3,
    r'一塊長 3.0 m、質量 18 kg 的均勻木板平放在地上。一名工人提起木板的一端，另一端留在地上不滑動。',
    r'A uniform plank of length 3.0 m and mass 18 kg lies flat on the ground. A worker lifts one end while the other end stays on the ground without slipping.',
    [P(1, 2, r'為何計算木板的重力勢能改變時，要考慮木板重心的高度？', r'Why must the height of the centre of gravity of the plank be considered when finding its change in PE?',
       r'木板各部分升高不同，整塊木板的重量可視為作用於重心。(1)', r'Different parts rise by different amounts; the whole weight can be taken to act at the centre of gravity. (1)', '1'),
     P(2, 2, r'求木板與地面成 $30^\circ$ 時增加的重力勢能。', r'Find the gain in PE when the plank makes $30^\circ$ with the ground.',
       r'重心升高 $1.5\sin30^\circ=0.75$ m (1M)；$18\times9.81\times0.75=%s$ J (1A)' % sf(m_ * g * 0.75), r'C.G. rises $1.5\sin30^\circ=0.75$ m (1M); $18\times9.81\times0.75=%s$ J (1A)' % sf(m_ * g * 0.75), '1M+1A'),
     P(2, 2, r'求木板豎直時增加的重力勢能。', r'Find the gain in PE when the plank is vertical.',
       r'重心升高 1.5 m (1M)；$18\times9.81\times1.5=%s$ J (1A)' % sf(m_ * g * 1.5), r'C.G. rises 1.5 m (1M); $18\times9.81\times1.5=%s$ J (1A)' % sf(m_ * g * 1.5), '1M+1A')]))

# p-sq10 難：升降機與平衡重
mc_, mw, h = 900, 1000, 30
Q.append(sq(3,
    r'一部升降機的機廂質量 900 kg，以繞過頂部滑輪的鋼纜連接一個 1000 kg 的平衡重，如圖所示。機廂上升 30 m 時，平衡重下降 30 m。',
    r'A lift car of mass 900 kg is connected by a cable passing over a pulley at the top to a counterweight of mass 1000 kg, as shown. When the car rises 30 m, the counterweight falls 30 m.',
    [P(2, 2, r'求機廂重力勢能的改變。', r'Find the change in PE of the car.',
       r'$900\times9.81\times30$ (1M) $=+%s$ J (1A)' % sci(mc_ * g * h), r'$900\times9.81\times30$ (1M) $=+%s$ J (1A)' % sci(mc_ * g * h), '1M+1A'),
     P(1, 2, r'求平衡重重力勢能的改變。', r'Find the change in PE of the counterweight.',
       r'$%s$ J (1)' % sci(-mw * g * h), r'$%s$ J (1)' % sci(-mw * g * h), '1'),
     P(2, 3, r'求整個系統重力勢能的總改變。解釋為何使用平衡重可以減少電動機要作的功。', r'Find the total change in PE of the system. Explain why using a counterweight reduces the work the motor has to do.',
       r'$%s$ J（減少）(1)；平衡重下降所減少的勢能抵消了機廂所增加的勢能，電動機只需提供兩者之差（加上對抗摩擦等）(1)' % sci((mc_ - mw) * g * h),
       r'$%s$ J (a decrease) (1); the PE lost by the falling counterweight balances the PE gained by the car, so the motor only supplies the difference (plus work against friction etc.) (1)' % sci((mc_ - mw) * g * h), '1+1')],
    **figs(lift)))

# =====================================================================
# 功：S 13 題
# =====================================================================
T = 'work'

Q.append(s(1, 2, 3,
    r'一名學生用 75 N 的水平力推一張書桌，書桌沿水平地面移動了 3.2 m。求學生所作的功。',
    r'A student pushes a desk with a horizontal force of 75 N. The desk moves 3.2 m along level ground. Find the work done by the student.',
    r'$W=Fs=75\times3.2$ (1M) $=240$ J (1A)', r'$W=Fs=75\times3.2$ (1M) $=240$ J (1A)'))

F, th, sx = 50, 40, 8.0
Q.append(s(1, 2, 3,
    r'一名小童用繩拉一部手拉車，繩的張力是 50 N，與水平成 $40^\circ$。手拉車沿水平路面移動了 8.0 m。求張力所作的功。',
    r'A child pulls a cart with a rope. The tension is 50 N at $40^\circ$ to the horizontal. The cart moves 8.0 m along a level road. Find the work done by the tension.',
    r'$W=50\times8.0\times\cos40^\circ$ (1M) $=%s$ J (1A)' % sf(F * sx * cosd(th)), r'$W=50\times8.0\times\cos40^\circ$ (1M) $=%s$ J (1A)' % sf(F * sx * cosd(th))))

Q.append(s(1, 2, 3,
    r'一本書沿桌面滑行 1.5 m 後停下，期間受到 1.8 N 的摩擦力。求摩擦力對書所作的功。',
    r'A book slides 1.5 m along a table before stopping and experiences a friction of 1.8 N. Find the work done by friction on the book.',
    r'$W=-1.8\times1.5$ (1M) $=-2.7$ J（負號 1A）', r'$W=-1.8\times1.5$ (1M) $=-2.7$ J (with negative sign, 1A)'))

Q.append(s(1, 2, 3,
    r'一部機械以 1.2 kN 的力把一塊金屬板沿力的方向推動 45 cm。求機械所作的功。',
    r'A machine pushes a metal plate through 45 cm in the direction of a force of 1.2 kN. Find the work done by the machine.',
    r'$W=1.2\times10^3\times0.45$ (1M) $=540$ J (1A)', r'$W=1.2\times10^3\times0.45$ (1M) $=540$ J (1A)'))

W0, sx, th = 900, 20, 30
Q.append(s(2, 2, 3,
    r'一名工人用與水平成 $30^\circ$ 的力拉一個箱子沿水平地面移動 20 m，拉力所作的功是 900 J。求拉力的大小。',
    r'A worker pulls a box 20 m along level ground with a force at $30^\circ$ to the horizontal. The work done by the force is 900 J. Find the magnitude of the force.',
    r'$900=F\times20\times\cos30^\circ$ (1M)；$F=%s$ N (1A)' % sf(W0 / (sx * cosd(th))), r'$900=F\times20\times\cos30^\circ$ (1M); $F=%s$ N (1A)' % sf(W0 / (sx * cosd(th)))))

ang = math.degrees(math.acos(600 / (50 * 15)))
Q.append(s(2, 2, 3,
    r'一個 50 N 的拉力使一部玩具車沿水平地面移動 15 m，拉力所作的功是 600 J。求拉力與水平所成的角。',
    r'A pull of 50 N moves a toy cart 15 m along level ground and does 600 J of work. Find the angle between the pull and the horizontal.',
    r'$\cos\theta=\dfrac{600}{50\times15}=0.8$ (1M)；$\theta=%s^\circ$ (1A)' % sf(ang), r'$\cos\theta=\dfrac{600}{50\times15}=0.8$ (1M); $\theta=%s^\circ$ (1A)' % sf(ang)))

m_, th, sx = 1.6, 35, 3.0
Q.append(s(2, 2, 3,
    r'一個 1.6 kg 的木塊沿一個傾角 $35^\circ$ 的斜面滑下 3.0 m。求重力對木塊所作的功。',
    r'A 1.6 kg block slides 3.0 m down a slope inclined at $35^\circ$. Find the work done by gravity on the block.',
    r'$W=1.6\times9.81\times3.0\times\sin35^\circ$ (1M) $=%s$ J (1A)' % sf(m_ * g * sx * sind(th)), r'$W=1.6\times9.81\times3.0\times\sin35^\circ$ (1M) $=%s$ J (1A)' % sf(m_ * g * sx * sind(th))))

Q.append(s(2, 2, 3,
    r'把一條彈簧拉長時，拉力由 0 均勻增加至 40 N，彈簧伸長了 0.50 m。求拉力所作的功。',
    r'When a spring is stretched, the pulling force increases uniformly from 0 to 40 N while the extension increases by 0.50 m. Find the work done by the pulling force.',
    r'$W=\frac12\times40\times0.50$（$F$–$s$ 圖下面積，1M）$=10$ J (1A)', r'$W=\frac12\times40\times0.50$ (area under $F$–$s$ graph, 1M) $=10$ J (1A)'))

Tn, th, sx = 2000, 15, 50
Q.append(s(2, 3, 4,
    r'一部拖車用兩條繩拖動一艘船沿直線前進 50 m。每條繩的張力都是 2000 N，兩條繩分別在船的前進方向兩旁，各與前進方向成 $15^\circ$。求兩條繩所作的總功。',
    r'A tug pulls a boat 50 m along a straight line with two ropes. The tension in each rope is 2000 N; the ropes are on either side of the direction of motion, each at $15^\circ$ to it. Find the total work done by the two ropes.',
    r'每條：$2000\times50\times\cos15^\circ$ (1M) $=%s$ J (1M)；總功 $=%s$ J (1A)' % (sci(Tn * sx * cosd(th)), sci(2 * Tn * sx * cosd(th))),
    r'Each: $2000\times50\times\cos15^\circ$ (1M) $=%s$ J (1M); total $=%s$ J (1A)' % (sci(Tn * sx * cosd(th)), sci(2 * Tn * sx * cosd(th)))))

Q.append(s(2, 2, 3,
    r'一名旅客用與水平成 $50^\circ$ 的力拉行李箱，使它沿水平地面以勻速移動了 40 m。行李箱受到 30 N 的摩擦力。求拉力所作的功。',
    r'A traveller pulls a suitcase with a force at $50^\circ$ to the horizontal so that it moves 40 m along level ground at constant velocity. The suitcase experiences a friction of 30 N. Find the work done by the pull.',
    r'勻速：拉力的水平分量 $=30$ N (1M)；$W=30\times40=1200$ J (1A)', r'Constant velocity: horizontal component of pull $=30$ N (1M); $W=30\times40=1200$ J (1A)'))

F, sx, th = 80, 2.0, 30
Q.append(s(3, 2, 3,
    r'一個 80 N 的水平推力把一個木塊沿一個傾角 $30^\circ$ 的斜面推上 2.0 m（沿斜面量度）。求推力所作的功。',
    r'A horizontal push of 80 N moves a block 2.0 m up a slope inclined at $30^\circ$ (measured along the slope). Find the work done by the push.',
    r'推力與位移成 $30^\circ$ (1M)；$W=80\times2.0\times\cos30^\circ=%s$ J (1A)' % sf(F * sx * cosd(th)), r'The push is at $30^\circ$ to the displacement (1M); $W=80\times2.0\times\cos30^\circ=%s$ J (1A)' % sf(F * sx * cosd(th))))

m_, a_, h = 15, 2.0, 2.5
Tn = m_ * (g - a_)
Q.append(s(3, 3, 4,
    r'一名工人用繩把一個 15 kg 的箱子豎直放下 2.5 m。箱子由靜止開始以 2.0 m s$^{-2}$ 的加速度向下加速。求繩的張力對箱子所作的功。',
    r'A worker lowers a 15 kg box vertically through 2.5 m with a rope. The box starts from rest and accelerates downwards at 2.0 m s$^{-2}$. Find the work done by the tension in the rope on the box.',
    r'$mg-T=ma$，$T=15\times(9.81-2.0)=%s$ N (1M)；張力向上、位移向下 (1M)；$W=-%s\times2.5=%s$ J (1A)' % (sf(Tn), sf(Tn), sf(-Tn * h)),
    r'$mg-T=ma$, $T=15\times(9.81-2.0)=%s$ N (1M); tension up, displacement down (1M); $W=-%s\times2.5=%s$ J (1A)' % (sf(Tn), sf(Tn), sf(-Tn * h))))

Q.append(s(3, 3, 4,
    r'一個力沿直線推動一個物體。首 3.0 m 內力由 0 均勻增加至 6.0 N；接着的 2.0 m 內力保持 6.0 N；最後 1.0 m 內力均勻減少至 0。求該力所作的總功。',
    r'A force pushes an object along a straight line. In the first 3.0 m the force increases uniformly from 0 to 6.0 N; in the next 2.0 m it stays at 6.0 N; in the last 1.0 m it decreases uniformly to 0. Find the total work done by the force.',
    r'$\frac12\times6.0\times3.0=9.0$ J；$6.0\times2.0=12$ J；$\frac12\times6.0\times1.0=3.0$ J (2M)；總功 $=24$ J (1A)',
    r'$\frac12\times6.0\times3.0=9.0$ J; $6.0\times2.0=12$ J; $\frac12\times6.0\times1.0=3.0$ J (2M); total $=24$ J (1A)'))

# =====================================================================
# 重力勢能：S 7 題
# =====================================================================
T = 'pe'

Q.append(s(1, 2, 3,
    r'一個 0.25 kg 的蘋果由離地 3.2 m 的樹枝落到地上。求蘋果減少的重力勢能。',
    r'A 0.25 kg apple falls from a branch 3.2 m above the ground to the ground. Find the decrease in its gravitational potential energy.',
    r'$\Delta PE=0.25\times9.81\times3.2$ (1M) $=%s$ J (1A)' % sf(0.25 * g * 3.2), r'$\Delta PE=0.25\times9.81\times3.2$ (1M) $=%s$ J (1A)' % sf(0.25 * g * 3.2)))

Q.append(s(1, 2, 3,
    r'一個物體被豎直舉高 2.5 m 後，重力勢能增加了 1.2 kJ。求物體的質量。',
    r'An object is raised vertically through 2.5 m and its PE increases by 1.2 kJ. Find the mass of the object.',
    r'$1200=m\times9.81\times2.5$ (1M)；$m=%s$ kg (1A)' % sf(1200 / (g * 2.5)), r'$1200=m\times9.81\times2.5$ (1M); $m=%s$ kg (1A)' % sf(1200 / (g * 2.5))))

Q.append(s(2, 2, 3,
    r'一名 70 kg 的登山者由海拔 1240 m 的營地爬到海拔 1980 m 的山頂。求其重力勢能的增加。',
    r'A 70 kg mountaineer climbs from a camp at an altitude of 1240 m to a summit at 1980 m. Find the increase in PE.',
    r'$\Delta PE=70\times9.81\times(1980-1240)$ (1M) $=%s$ J (1A)' % sci(70 * g * 740), r'$\Delta PE=70\times9.81\times(1980-1240)$ (1M) $=%s$ J (1A)' % sci(70 * g * 740)))

m_, Ls, th = 20, 12, 8
Q.append(s(2, 2, 3,
    r'一部 20 kg 的手推車被推上一條長 12 m、傾角 $8^\circ$ 的斜路。求手推車增加的重力勢能。',
    r'A 20 kg trolley is pushed up a slope 12 m long inclined at $8^\circ$. Find the gain in PE of the trolley.',
    r'$h=12\sin8^\circ=%s$ m (1M)；$\Delta PE=20\times9.81\times%s=%s$ J (1A)' % (sf(Ls * sind(th)), sf(Ls * sind(th)), sf(m_ * g * Ls * sind(th))),
    r'$h=12\sin8^\circ=%s$ m (1M); $\Delta PE=20\times9.81\times%s=%s$ J (1A)' % (sf(Ls * sind(th)), sf(Ls * sind(th)), sf(m_ * g * Ls * sind(th)))))

mt = 450 / (g * 6.0)
Q.append(s(2, 3, 4,
    r'一個 1.5 kg 的水桶盛着水，被豎直吊高 6.0 m，水桶連水的重力勢能共增加了 450 J。求桶內水的質量。',
    r'A 1.5 kg bucket containing water is raised vertically through 6.0 m. The PE of the bucket and water increases by 450 J in total. Find the mass of the water in the bucket.',
    r'總質量 $=\dfrac{450}{9.81\times6.0}$ (1M) $=%s$ kg (1A)；水 $=%s-1.5=%s$ kg (1A)' % (sf(mt), sf(mt), sf(mt - 1.5)),
    r'Total mass $=\dfrac{450}{9.81\times6.0}$ (1M) $=%s$ kg (1A); water $=%s-1.5=%s$ kg (1A)' % (sf(mt), sf(mt), sf(mt - 1.5))))

m_ = 0.60
Q.append(s(2, 2, 3,
    r'一個 0.60 kg 的花瓶由離地 0.90 m 的桌面移到離地 2.2 m 的櫃頂。以桌面為參考水平，求花瓶在櫃頂的重力勢能。',
    r'A 0.60 kg vase is moved from a table 0.90 m above the floor to the top of a cabinet 2.2 m above the floor. Taking the table top as the reference level, find the PE of the vase on the cabinet.',
    r'$h=2.2-0.90=1.3$ m (1M)；$PE=0.60\times9.81\times1.3=%s$ J (1A)' % sf(m_ * g * 1.3), r'$h=2.2-0.90=1.3$ m (1M); $PE=0.60\times9.81\times1.3=%s$ J (1A)' % sf(m_ * g * 1.3)))

m_, Lr = 1.2, 4.0
Q.append(s(3, 3, 4,
    r'一條長 4.0 m、質量 1.2 kg 的均勻繩子由天台邊緣豎直垂下。一名工人把整條繩子拉上天台，平放在天台地面上。求繩子增加的重力勢能。',
    r'A uniform rope of length 4.0 m and mass 1.2 kg hangs vertically from the edge of a roof. A worker pulls the whole rope up so that it lies flat on the roof. Find the gain in PE of the rope.',
    r'重心原本在天台下 $4.0/2=2.0$ m (1M)；升至天台水平 (1M)；$\Delta PE=1.2\times9.81\times2.0=%s$ J (1A)' % sf(m_ * g * 2.0),
    r'The C.G. is initially $4.0/2=2.0$ m below the roof (1M); it rises to roof level (1M); $\Delta PE=1.2\times9.81\times2.0=%s$ J (1A)' % sf(m_ * g * 2.0)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('work', 'MC'): 33, ('work', 'SQ'): 20, ('work', 'S'): 13,
                           ('pe', 'MC'): 17, ('pe', 'SQ'): 10, ('pe', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '上題' not in txt and "\\'s" not in txt, i
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    # 重算關鍵數值
    assert sf(60 * 25 * cosd(40)) == '1150' and sf(80 * cosd(35) * 40) == '2620'
    assert sf(150 * 18 * cosd(25)) == '2450' and sf(3.5 * g * 6 * sind(25)) == '87.1'
    assert sf((12 * g * sind(15) + 20) * 4) == '202' and sf(50 * 3 * cosd(20)) == '141'
    assert sf(52 * g * 2.88) == '1470' and sf(1500 * g * 45) == '662000'
    assert sf(1100 * g * 38.4) == '414000' and sf(0.2 * g * 1.5 * (1 - cosd(40))) == '0.689'
    assert sf(2 * g * 0.08 * 6) == '9.42' and sf(60 / (2 * g)) == '3.06'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
