# B10 新題 批次 B10-b7：綜合題及難題（圖像 g–r、F–r、T²–r³、逆向推算、多步比例）
# 課題：law 牛頓萬有引力定律、sat 衛星運動、planet 行星與天體比較
import math
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有溫度計／燈泡圖）

TOPICS = {
    'law': {'zh': '牛頓萬有引力定律', 'en': "Newton's law of gravitation"},
    'sat': {'zh': '衛星運動', 'en': 'Satellite motion'},
    'planet': {'zh': '行星與天體比較', 'en': 'Comparing planets and moons'},
}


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
    from decimal import Decimal, ROUND_HALF_UP
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x)) / (Decimal(10) ** e)
    q = m.quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(q) >= 10:
        e += 1
        q = (Decimal(repr(x)) / (Decimal(10) ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (q, e)


def S(x, n=3):
    """$科學記數$"""
    return '$%s$' % sci(x, n)


# ---------------- 常數 ----------------
G = 6.67e-11
ME = 5.97e24
RE = 6.37e6
g0 = 9.81
MM = 7.35e22      # 月球質量
MS = 1.99e30      # 太陽質量
HR = 3600.0
DAY = 86400.0

GIV_Z = r'（已知：$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$；地球質量 $=5.97\times10^{24}$ kg；地球半徑 $=6.37\times10^{6}$ m）'
GIV_E = r'(Given: $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg; radius of the Earth $=6.37\times10^{6}$ m)'
GM_Z = r'（已知：$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$；地球質量 $=5.97\times10^{24}$ kg）'
GM_E = r'(Given: $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg)'
G_Z = r'（已知：$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）'
G_E = r'(Given: $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AR = r'{Stealth[length=1.8mm]}'


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[%s-%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (AR, AR, x1, y, x2, y, pos, lab))


def graph(nx, ny, xper, yper, xlab, ylab, curves=(), lines=(), pts=(), marks=(), labels=(),
          xfmt='%g', yfmt='%g', xevery=1, yevery=1, x0=0.0):
    """方格紙：1 cm 大格、0.2 cm 小格（正方形）。所有座標以數據單位給出。
    curves：[[(x,y),...], ...]；lines：[((x1,y1),(x2,y2)),...]；pts：數據點（×）；
    marks：[(x, y, 標籤, 位置, 虛線?)] 實心點；labels：[(x, y, 文字)]。"""
    X = lambda x: (x - x0) / xper
    Y = lambda y: y / yper
    b = r'\begin{tikzpicture}[font=\small]'
    b += r'\draw[step=0.2,gray!35,very thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[step=1,gray!80,thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.1f,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.1f);' % (nx + 0.6, ny + 0.6)
    for i in range(0, nx + 1, xevery):
        b += r'\draw (%d,0) -- (%d,-0.1) node[below,font=\scriptsize] {%s};' % (i, i, (xfmt % (x0 + i * xper)) if xfmt else '')
    for j in range(yevery, ny + 1, yevery):
        b += r'\draw (0,%d) -- (-0.1,%d) node[left,font=\scriptsize] {%s};' % (j, j, (yfmt % (j * yper)) if yfmt else '')
    b += r'\node[below] at (%.2f,-0.5) {%s};' % (nx / 2, xlab)
    b += r'\node[above right] at (0,%.1f) {%s};' % (ny + 0.55, ylab)
    for c in curves:
        b += r'\draw[thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in c) + ';'
    for (x1, y1), (x2, y2) in lines:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x1), Y(y1), X(x2), Y(y2))
    for x, y in pts:
        xx, yy = X(x), Y(y)
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.1,0.1) (%.3f,%.3f) -- ++(-0.1,0.1) (%.3f,%.3f) -- ++(0.1,-0.1) (%.3f,%.3f) -- ++(-0.1,-0.1);' % ((xx, yy) * 4)
    for m in marks:
        x, y, lab, pos = m[:4]
        dash = m[4] if len(m) > 4 else False
        xx, yy = X(x), Y(y)
        if dash:
            b += r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (xx, xx, yy, yy)
        b += r'\fill (%.3f,%.3f) circle (1.8pt);' % (xx, yy)
        if lab:
            b += r'\node[%s,fill=white,inner sep=1.5pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (pos, xx, yy, lab)
    for x, y, lab in labels:
        b += r'\node[fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (X(x), Y(y), lab)
    return b + r'\end{tikzpicture}'


def curve(f, a, b, n=60):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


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


def spheres(r1, r2, gap, lab1, lab2, rlab1, rlab2, glab, s=3.0):
    """兩個球：左大右小，標示半徑及兩球表面距離（s：每 m 的 cm 數）。"""
    R1, R2, D = r1 * s, r2 * s, gap * s
    c1, c2 = 0.0, R1 + D + R2
    b = PIC
    b += r'\fill[gray!25] (%.3f,0) circle (%.3f); \draw (%.3f,0) circle (%.3f);' % (c1, R1, c1, R1)
    b += r'\fill[gray!25] (%.3f,0) circle (%.3f); \draw (%.3f,0) circle (%.3f);' % (c2, R2, c2, R2)
    b += r'\fill (%.3f,0) circle (1.3pt) (%.3f,0) circle (1.3pt);' % (c1, c2)
    b += r'\draw (%.3f,0) -- (%.3f,%.3f);' % (c1, c1 + R1 * 0.7071, R1 * 0.7071)
    b += r'\node[above right,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (c1 + R1 * 0.7071, R1 * 0.7071, rlab1)
    b += r'\draw (%.3f,0) -- (%.3f,%.3f);' % (c2, c2 + R2 * 0.7071, R2 * 0.7071)
    b += r'\node[above right,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (c2 + R2 * 0.7071, R2 * 0.7071, rlab2)
    b += r'\node[below] at (%.3f,%.3f) {%s};' % (c1, -R1 - 0.05, lab1)
    b += r'\node[below] at (%.3f,%.3f) {%s};' % (c2, -R2 - 0.05, lab2)
    yd = -max(R1, R2) - 0.75
    b += r'\draw[gray] (%.3f,0) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (R1, R1, yd - 0.06, c2 - R2, c2 - R2, yd - 0.06)
    b += dimh(R1, c2 - R2, yd, glab)
    return b + END


def body(x, r, lab, pos='above', fill='gray!30'):
    return (r'\fill[%s] (%.3f,0) circle (%.3f); \draw (%.3f,0) circle (%.3f); \fill (%.3f,0) circle (1.2pt);' % (fill, x, r, x, r, x) +
            r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, x, -r if pos == 'below' else r, lab))


def linefig(bodies, dims=(), pts=(), note=None):
    """直線上的天體：bodies=[(x, 半徑, 標籤)]；dims=[(x1,x2,標籤,y)]；pts=[(x, 標籤)] 小點。"""
    b = PIC
    xs = [x for x, _, _ in bodies] + [p[0] for p in pts]
    b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,0);' % (min(xs), max(xs))
    for x, r, lab in bodies:
        b += body(x, r, lab)
    for pt in pts:
        x, lab = pt[:2]
        pos = pt[2] if len(pt) > 2 else 'above'
        b += r'\fill (%.3f,0) circle (1.8pt); \node[%s,inner sep=3pt] at (%.3f,0) {%s};' % (x, pos, x, lab)
    for x1, x2, lab, y in dims:
        b += r'\draw[gray] (%.3f,0) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (x1, x1, y + (0.15 if y > 0 else -0.15), x2, x2, y + (0.15 if y > 0 else -0.15))
        b += dimh(x1, x2, y, lab, 'above' if y > 0 else 'below')
    if note:
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % ((min(xs) + max(xs)) / 2, -1.9, note)
    return b + END


def orbit(plab, orbits, Rp=0.7, rlabs=(), arrow=True, note=None, Rlab=None, hdim=None, spin=None):
    """俯視圖：中心天體（半徑 Rp cm）及圓形軌道。orbits=[(半徑 cm, 角度, 衛星標籤)]；
    rlabs=[(軌道序號, 角度, 標籤)] 畫半徑線及標籤。"""
    b = PIC
    b += r'\fill[gray!30] (0,0) circle (%.2f); \draw (0,0) circle (%.2f); \fill (0,0) circle (1.2pt);' % (Rp, Rp)
    b += r'\node[above,inner sep=2pt] at (0,%.2f) {%s};' % (Rp, plab)
    for r, ang, lab in orbits:
        b += r'\draw[dashed] (0,0) circle (%.2f);' % r
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        b += r'\fill (%.3f,%.3f) circle (2.2pt);' % (r * c, r * s_)
        b += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % ('above right' if c >= 0 else 'above left', r * c, r * s_, lab)
        if arrow:
            a2 = ang + 28
            b += r'\draw[-{Stealth[length=2.2mm]},thick] ([shift={(%.2f:%.2f)}]0,0) arc[start angle=%.2f,end angle=%.2f,radius=%.2f];' % (ang + 8, r, ang + 8, a2, r)
    for i, ang, lab in rlabs:
        r = orbits[i][0]
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        b += r'\draw[%s-%s] (0,0) -- (%.3f,%.3f);' % ('', AR, r * c, r * s_)
        b += r'\node[fill=white,inner sep=1pt,font=\footnotesize,anchor=%d] at (%.3f,%.3f) {%s};' % ((ang + 180) % 360, (r + 0.08) * c, (r + 0.08) * s_, lab)
    if Rlab:
        b += r'\draw (0,0) -- (%.3f,0); \node[above,inner sep=1.5pt,font=\footnotesize] at (%.3f,0) {%s};' % (-Rp, -Rp * 0.5, Rlab)
    if hdim:
        i, ang, lab = hdim
        r = orbits[i][0]
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        b += r'\draw[%s-%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, AR, Rp * c, Rp * s_, r * c, r * s_)
        b += r'\node[right,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % ((Rp + r) / 2 * c, (Rp + r) / 2 * s_, lab)
    if spin is not None:
        b += r'\draw[-{Stealth[length=2mm]}] (%.2f:%.2f) arc[start angle=%.2f,end angle=%.2f,radius=%.2f]; \node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (60, Rp * 0.6, 60, 200, Rp * 0.6, 0, Rp * 0.25, spin)
    if note:
        R = max(o[0] for o in orbits)
        b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-R - 0.4, note)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []


def mc(T, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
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


def fz(fig):
    return {'fig': fig}


Q = []

# =====================================================================
# law 牛頓萬有引力定律：MC 17、SQ 10、S 7
# =====================================================================
T = 'law'

# L-MC1 易：F 對 1/r² 線圖
Q.append(mc(T, 1,
    r'兩個質點的質量保持不變，改變兩者之間的距離 $r$，並量度兩者之間的引力 $F$。若以 $F$ 為縱軸、$\dfrac{1}{r^2}$ 為橫軸作圖，所得線圖最能以下列哪一項描述？',
    r'The masses of two particles are kept constant. The distance $r$ between them is varied and the gravitational force $F$ between them is measured. If $F$ is plotted on the vertical axis against $\dfrac{1}{r^2}$ on the horizontal axis, which of the following best describes the graph?',
    ('通過原點的直線', 'a straight line through the origin'),
    [('隨 $\\dfrac{1}{r^2}$ 增大而下降的曲線', 'a curve that falls as $\\dfrac{1}{r^2}$ increases'),
     ('與橫軸平行的直線', 'a straight line parallel to the horizontal axis'),
     ('斜率為負、不通過原點的直線', 'a straight line with a negative slope, not through the origin')], 'A',
    r'$F=\dfrac{GMm}{r^2}=(GMm)\times\dfrac{1}{r^2}$，$GMm$ 不變，所以 $F\propto\dfrac{1}{r^2}$：線圖是通過原點的直線，斜率為 $GMm$。B 是 $F$ 對 $r$ 的形狀（$r$ 增大時 $F$ 下降），不是 $F$ 對 $\dfrac{1}{r^2}$。',
    r'$F=\dfrac{GMm}{r^2}=(GMm)\times\dfrac{1}{r^2}$ with $GMm$ constant, so $F\propto\dfrac{1}{r^2}$: a straight line through the origin with slope $GMm$. B is the shape of $F$ against $r$ (F falls as $r$ increases), not $F$ against $\dfrac{1}{r^2}$.'))

# L-MC2 易：兩球的 r
r1, r2, gap = 0.20, 0.10, 0.60
Q.append(mc(T, 1,
    r'下圖顯示兩個均勻球體，半徑分別為 0.20 m 和 0.10 m，兩球表面最接近處相距 0.60 m。用 $F=\dfrac{GMm}{r^2}$ 計算兩球之間的引力時，$r$ 應取甚麼數值？',
    r'The figure shows two uniform spheres of radii 0.20 m and 0.10 m. The closest distance between their surfaces is 0.60 m. When the gravitational force between them is calculated using $F=\dfrac{GMm}{r^2}$, what value should be used for $r$?',
    sf(r1 + r2 + gap, 2) + ' m', [sf(gap, 2) + ' m', sf(gap + r1, 2) + ' m', sf(gap + 2 * r1 + 2 * r2, 2) + ' m'], 'D',
    r'$r$ 是兩個球心之間的距離：$r=0.20+0.60+0.10=%s$ m。A：用了表面距離；B：只加了大球的半徑；C：加了兩球的直徑。' % sf(r1 + r2 + gap, 2),
    r'$r$ is the distance between the two centres: $r=0.20+0.60+0.10=%s$ m. A: surface separation used; B: only the radius of the larger sphere added; C: both diameters added.' % sf(r1 + r2 + gap, 2),
    **fz(spheres(r1, r2, gap, 'X', 'Y', '0.20 m', '0.10 m', '0.60 m', s=3.0))))

# L-MC3 易：兩質量減半、距離減半
Q.append(mc(T, 1,
    r'兩個小球之間的引力為 $F$。若把兩個小球的質量都減半，並把兩球心之間的距離也減半，兩球之間的引力變為多少？',
    r'The gravitational force between two small balls is $F$. If the masses of both balls are halved and the distance between their centres is also halved, what does the gravitational force become?',
    r'$F$', [r'$\dfrac{F}{16}$', r'$\dfrac{F}{4}$', r'$4F$'], 'C',
    r'$F\propto\dfrac{m_1m_2}{r^2}$：$F^{\prime}=F\times\dfrac{\frac12\times\frac12}{(\frac12)^2}=F$。A：誤把 $r$ 減半當作令 $F$ 減至 $\frac14$；B：只考慮了質量；D：只考慮了距離。',
    r'$F\propto\dfrac{m_1m_2}{r^2}$: $F^{\prime}=F\times\dfrac{\frac12\times\frac12}{(\frac12)^2}=F$. A: halving $r$ wrongly taken to reduce $F$ to $\frac14$; B: only the masses considered; D: only the distance considered.'))

# L-MC4 易：由力比求距離
F1, F2, r1 = 360.0, 40.0, 1.2e7
r2 = r1 * math.sqrt(F1 / F2)
Q.append(mc(T, 1,
    r'一部探測器與地心相距 $1.2\times10^{7}$ m 時，所受的地球引力為 360 N。探測器與地心相距多遠時，所受的地球引力是 40 N？',
    r'When a probe is $1.2\times10^{7}$ m from the centre of the Earth, the gravitational force on it due to the Earth is 360 N. At what distance from the centre of the Earth is the gravitational force on it 40 N?',
    S(r2, 2) + ' m', [S(r1 * 9, 2) + ' m', S(r1 * math.sqrt(3), 2) + ' m', S(r1 / 3, 2) + ' m'], 'B',
    r'$F\propto\dfrac{1}{r^2}$，力減至 $\dfrac{40}{360}=\dfrac19$，所以 $r$ 增至 3 倍：$r=3\times1.2\times10^{7}=%s$ m。A：誤以為 $F\propto\dfrac1r$；C：開方了兩次；D：比例倒轉。' % sci(r2, 2),
    r'$F\propto\dfrac{1}{r^2}$. The force falls to $\dfrac{40}{360}=\dfrac19$, so $r$ becomes 3 times: $r=3\times1.2\times10^{7}=%s$ m. A: $F\propto\dfrac1r$ wrongly assumed; C: square root taken twice; D: ratio inverted.' % sci(r2, 2)))

# L-MC5 易：判斷題
Q.append(mc(T, 1,
    r'下列哪些有關兩物體之間的引力的敘述是正確的？\\(1) 引力的方向沿兩物體質心的連線。\\(2) 兩物體互相施加的引力大小相等。\\(3) 只有質量很大的物體（例如行星）之間才有引力。',
    r'Which of the following statements about the gravitational force between two bodies is/are correct?\\(1) The force acts along the line joining the centres of mass of the two bodies.\\(2) The forces that the two bodies exert on each other are equal in magnitude.\\(3) Only bodies of very large mass (e.g. planets) attract each other gravitationally.',
    st('12'), [st('1'), st('23'), st('123')], 'C',
    r'(1) 對：引力沿兩質心連線。(2) 對：這是一對作用力與反作用力（牛頓第三定律）。(3) 錯：任何兩個有質量的物體之間都有引力，只是日常物體之間的引力極小，難以察覺。',
    r'(1) Correct: the force acts along the line of centres. (2) Correct: the two forces are an action-reaction pair (Newton’s third law). (3) Wrong: any two masses attract each other; the force between everyday objects is just too small to notice.'))

# L-MC6 中：F–r 圖讀點，外推
Fs = 2000.0
FP = Fs / 4
F5 = FP * (2 / 5) ** 2
fig = graph(5, 4, 1, 500, r'$r$ / $R$', r'$F$ / N', curves=[curve(lambda x: Fs / x ** 2, 1, 3.2)],
            marks=[(2, FP, 'P', 'above right', True)], yfmt='%g', xfmt='%g')
Q.append(mc(T, 2,
    r'下圖顯示一部太空探測器所受的地球引力 $F$ 隨它與地心的距離 $r$ 的變化（$R$ 為地球半徑），只畫出 $r=R$ 至 $r=3.2R$ 的部分。圖中 P 點的 $r=2R$、$F=500$ N。探測器在 $r=5R$ 處所受的地球引力是多少？',
    r'The figure shows how the gravitational force $F$ on a space probe due to the Earth varies with its distance $r$ from the centre of the Earth ($R$ is the radius of the Earth). Only the part from $r=R$ to $r=3.2R$ is drawn. At point P, $r=2R$ and $F=500$ N. What is the gravitational force on the probe due to the Earth at $r=5R$?',
    sf(F5, 2) + ' N', [sf(FP * 2 / 5, 3) + ' N', sf(Fs / 16, 3) + ' N', sf(FP * (2 / 5) ** 3, 2) + ' N'], 'A',
    r'$F\propto\dfrac{1}{r^2}$：$F=500\times\left(\dfrac{2}{5}\right)^2=%s$ N。B：誤以為 $F\propto\dfrac1r$；C：把 $5R$ 誤當作離地面 $4R$ 而用了 $\dfrac{2000}{4^2}$；D：用了 $\dfrac{1}{r^3}$。' % sf(F5, 2),
    r'$F\propto\dfrac{1}{r^2}$: $F=500\times\left(\dfrac{2}{5}\right)^2=%s$ N. B: $F\propto\dfrac1r$ wrongly assumed; C: $5R$ wrongly treated as $4R$ giving $\dfrac{2000}{4^2}$; D: $\dfrac{1}{r^3}$ used.' % sf(F5, 2),
    **fz(fig)))

# L-MC7 中：兩條 F–1/r² 直線，比較質量
fig = graph(5, 4, 1, 200, r'$\dfrac{1}{r^2}$ / $10^{-14}$ m$^{-2}$', r'$F$ / N',
            lines=[((0, 0), (5, 750)), ((0, 0), (5, 250))], labels=[(4.55, 760, 'X'), (4.6, 330, 'Y')])
Q.append(mc(T, 2,
    r'兩部探測器 X 和 Y 繞同一行星運行。下圖顯示行星對每部探測器的引力 $F$ 與 $\dfrac{1}{r^2}$ 的關係，$r$ 為探測器與行星中心的距離。X 的質量與 Y 的質量之比是多少？',
    r'Two probes X and Y move around the same planet. The figure shows how the gravitational force $F$ on each probe due to the planet varies with $\dfrac{1}{r^2}$, where $r$ is the distance of the probe from the centre of the planet. What is the ratio of the mass of X to the mass of Y?',
    '3 : 1', ['1 : 3', '9 : 1', r'$\sqrt{3}$ : 1'], 'A',
    r'$F=GMm\times\dfrac{1}{r^2}$，斜率 $=GMm\propto m$。X 的斜率 $=\dfrac{750}{5}=150$，Y 的斜率 $=\dfrac{250}{5}=50$（單位相同），所以 $m_X:m_Y=3:1$。B：比例倒轉；C：誤以為斜率與 $\sqrt{m}$ 成正比；D：誤以為斜率與 $m^2$ 成正比。',
    r'$F=GMm\times\dfrac{1}{r^2}$, so slope $=GMm\propto m$. Slope of X $=\dfrac{750}{5}=150$, slope of Y $=\dfrac{250}{5}=50$ (same units), so $m_X:m_Y=3:1$. B: ratio inverted; C: slope wrongly taken to be proportional to $\sqrt{m}$; D: slope wrongly taken to be proportional to $m^2$.',
    **fz(fig)))

# L-MC8 中：零引力點
Q.append(mc(T, 2,
    r'兩顆小行星 A 和 B 的質量分別為 $4m$ 和 $m$，兩者中心相距 $d$。在 A 和 B 中心的連線上，某點 P 受到兩者的淨引力為零。P 與 A 的中心相距多遠？（不計其他天體的影響）',
    r'Two asteroids A and B have masses $4m$ and $m$ respectively, and their centres are a distance $d$ apart. At a point P on the line joining their centres, the net gravitational force due to A and B is zero. How far is P from the centre of A? (Neglect the effects of other bodies.)',
    r'$\dfrac{2d}{3}$', [r'$\dfrac{d}{3}$', r'$\dfrac{4d}{5}$', r'$\dfrac{d}{5}$'], 'C',
    r'設 P 與 A 相距 $x$：$\dfrac{G(4m)m_0}{x^2}=\dfrac{Gmm_0}{(d-x)^2}$ ⇒ $\dfrac{x}{d-x}=2$ ⇒ $x=\dfrac{2d}{3}$。A：把距離比倒轉（P 應較接近質量較小的 B）；B：漏了開方，用了 $\dfrac{x}{d-x}=4$；D：漏了開方又倒轉。',
    r'Let P be $x$ from A: $\dfrac{G(4m)m_0}{x^2}=\dfrac{Gmm_0}{(d-x)^2}$ ⇒ $\dfrac{x}{d-x}=2$ ⇒ $x=\dfrac{2d}{3}$. A: ratio inverted (P must be nearer the smaller mass B); B: square root omitted, using $\dfrac{x}{d-x}=4$; D: square root omitted and ratio inverted.'))

# L-MC9 中：重量變為 0.64 倍，求高度
k = 0.64
rr = 1 / math.sqrt(k)
h = (rr - 1) * RE
Q.append(mc(T, 2,
    r'一枚火箭從地面垂直升空。在某高度，火箭所受的地球引力是它在地面時的 0.64 倍。該處離地面多高？（地球半徑 $=6.37\times10^{6}$ m）',
    r'A rocket rises vertically from the ground. At a certain height, the gravitational force on it due to the Earth is 0.64 times that on the ground. How high above the ground is it? (Radius of the Earth $=6.37\times10^{6}$ m)',
    S(h) + ' m', [S(rr * RE) + ' m', S((1 / k - 1) * RE) + ' m', S((1 - math.sqrt(k)) * RE) + ' m'], 'B',
    r'$\dfrac{F}{F_0}=\left(\dfrac{R}{r}\right)^2=0.64$ ⇒ $r=\dfrac{R}{0.8}=1.25R$，高度 $h=r-R=0.25R=%s$ m。A：沒有減去地球半徑；C：漏了開方（$\dfrac{1}{0.64}-1=0.5625$）；D：用了 $(1-0.8)R$。' % sci(h),
    r'$\dfrac{F}{F_0}=\left(\dfrac{R}{r}\right)^2=0.64$ ⇒ $r=\dfrac{R}{0.8}=1.25R$, so $h=r-R=0.25R=%s$ m. A: the radius of the Earth not subtracted; C: square root omitted ($\dfrac{1}{0.64}-1=0.5625$); D: $(1-0.8)R$ used.' % sci(h)))

# L-MC10 中：兩衛星的高度及質量比
Q.append(mc(T, 2,
    r'衛星 X 的質量為 $m$，在離地面 $\dfrac{R}{2}$ 的高度運行；衛星 Y 的質量為 $3m$，在離地面 $2R$ 的高度運行。$R$ 為地球半徑。地球對 Y 的引力與地球對 X 的引力之比 $F_Y:F_X$ 是多少？',
    r'Satellite X of mass $m$ moves at a height of $\dfrac{R}{2}$ above the ground, and satellite Y of mass $3m$ moves at a height of $2R$ above the ground, where $R$ is the radius of the Earth. What is the ratio $F_Y:F_X$ of the gravitational force on Y to that on X due to the Earth?',
    '3 : 4', ['3 : 16', '3 : 2', '1 : 4'], 'D',
    r'$r_X=1.5R$，$r_Y=3R$。$\dfrac{F_Y}{F_X}=\dfrac{3m}{m}\times\left(\dfrac{1.5R}{3R}\right)^2=\dfrac34$。A：用了離地面高度 $\dfrac{R}{2}$ 和 $2R$；B：誤以為 $F\propto\dfrac1r$；C：漏了質量比。',
    r'$r_X=1.5R$, $r_Y=3R$. $\dfrac{F_Y}{F_X}=\dfrac{3m}{m}\times\left(\dfrac{1.5R}{3R}\right)^2=\dfrac34$. A: heights $\dfrac{R}{2}$ and $2R$ used instead of distances from the centre; B: $F\propto\dfrac1r$ wrongly assumed; C: mass ratio omitted.'))

# L-MC11 中：人與地球
W = 60 * g0
Q.append(mc(T, 2,
    r'一名質量為 60 kg 的學生站在地面上，地球對他的引力約為 %s N。下列哪些敘述是正確的？\\(1) 學生對地球的引力大小也約為 %s N。\\(2) 學生對地球的引力令地球產生的加速度小得可以忽略，因為地球的質量極大。\\(3) 若學生升到離地面高度等於地球半徑處，地球對他的引力會減至約 %s N。' % (sf(W, 3), sf(W, 3), sf(W / 2, 3)),
    r'A student of mass 60 kg stands on the ground. The gravitational force on him due to the Earth is about %s N. Which of the following statements is/are correct?\\(1) The gravitational force on the Earth due to the student is also about %s N.\\(2) The acceleration of the Earth caused by the student’s pull is negligible because the mass of the Earth is very large.\\(3) If the student rises to a height equal to the radius of the Earth, the gravitational force on him due to the Earth becomes about %s N.' % (sf(W, 3), sf(W, 3), sf(W / 2, 3)),
    st('12'), [st('1'), st('3'), st('123')], 'B',
    r'(1) 對：牛頓第三定律，兩力大小相等、方向相反。(2) 對：$a=\dfrac{F}{M}$，$M$ 極大所以 $a$ 極小。(3) 錯：$r$ 由 $R$ 變為 $2R$，引力減至 $\dfrac14$，約 %s N，不是 $\dfrac12$。' % sf(W / 4, 3),
    r'(1) Correct: by Newton’s third law the two forces are equal in magnitude and opposite in direction. (2) Correct: $a=\dfrac{F}{M}$ is tiny because $M$ is huge. (3) Wrong: $r$ changes from $R$ to $2R$, so the force drops to $\dfrac14$, about %s N, not $\dfrac12$.' % sf(W / 4, 3)))

# L-MC12 中：F 對離地面高度 h 的線圖描述
Q.append(mc(T, 2,
    r'一個物體在地面所受的地球引力為 $F_0$。若以物體所受的地球引力 $F$ 對它離地面的高度 $h$ 作圖（$h$ 由 0 至 $R$，$R$ 為地球半徑），下列哪一項最能描述所得的線圖？',
    r'The gravitational force on an object on the ground due to the Earth is $F_0$. If the gravitational force $F$ on the object due to the Earth is plotted against its height $h$ above the ground (from $h=0$ to $h=R$, where $R$ is the radius of the Earth), which of the following best describes the graph?',
    ('在 $h=0$ 時 $F=F_0$，$F$ 隨 $h$ 增大而減小（不是直線），在 $h=R$ 時 $F=\\dfrac{F_0}{4}$',
     'It starts at $F=F_0$ when $h=0$ and $F$ decreases (not linearly) as $h$ increases, with $F=\\dfrac{F_0}{4}$ at $h=R$'),
    [('在 $h=0$ 時 $F$ 為無限大，隨 $h$ 增大而急降', '$F$ is infinite at $h=0$ and drops sharply as $h$ increases'),
     ('一條斜率為負的直線，在 $h=R$ 時 $F=0$', 'It is a straight line with a negative slope, reaching $F=0$ at $h=R$'),
     ('在 $h=0$ 時 $F=F_0$，$F$ 隨 $h$ 增大而減小，在 $h=R$ 時 $F=\\dfrac{F_0}{2}$', 'It starts at $F=F_0$ when $h=0$ and $F$ decreases as $h$ increases, with $F=\\dfrac{F_0}{2}$ at $h=R$')], 'D',
    r'$F=\dfrac{GMm}{(R+h)^2}$：$h=0$ 時 $r=R$，$F=F_0$（有限值，因為 $r$ 由地心量起，不是由地面量起）；$h=R$ 時 $r=2R$，$F=\dfrac{F_0}{4}$。A：誤用 $r=h$；B：誤以為線性；C：誤以為 $F\propto\dfrac1r$。',
    r'$F=\dfrac{GMm}{(R+h)^2}$: at $h=0$, $r=R$ and $F=F_0$ (finite, because $r$ is measured from the centre, not the surface); at $h=R$, $r=2R$ and $F=\dfrac{F_0}{4}$. A: $r=h$ wrongly used; B: linear relation wrongly assumed; C: $F\propto\dfrac1r$ wrongly assumed.'))

# L-MC13 中：太陽與月球對地球的引力之比（原為太陽與地球對月球，與 B10-b1 重複，改題）
dEM, dSE = 3.84e8, 1.50e11
rat = (MS / MM) * (dEM / dSE) ** 2
Q.append(mc(T, 2,
    r'太陽的質量為 $1.99\times10^{30}$ kg，月球的質量為 $7.35\times10^{22}$ kg。地球與太陽相距約 $1.50\times10^{11}$ m，與月球相距 $3.84\times10^{8}$ m。太陽對地球的引力與月球對地球的引力之比約是多少？',
    r'The mass of the Sun is $1.99\times10^{30}$ kg and the mass of the Moon is $7.35\times10^{22}$ kg. The Earth is about $1.50\times10^{11}$ m from the Sun and $3.84\times10^{8}$ m from the Moon. What is the approximate ratio of the gravitational force on the Earth due to the Sun to that due to the Moon?',
    sf(rat, 3), [S((MS / MM) * (dEM / dSE)), S(1 / rat), S((dEM / dSE) ** 2)], 'C',
    r'$\dfrac{F_S}{F_M}=\dfrac{M_S}{M_M}\times\left(\dfrac{d_{EM}}{d_{SE}}\right)^2=\dfrac{1.99\times10^{30}}{7.35\times10^{22}}\times\left(\dfrac{3.84\times10^{8}}{1.50\times10^{11}}\right)^2=%s$。A：距離比沒有平方；B：比例倒轉；D：漏了質量比。' % sf(rat, 3),
    r'$\dfrac{F_S}{F_M}=\dfrac{M_S}{M_M}\times\left(\dfrac{d_{EM}}{d_{SE}}\right)^2=\dfrac{1.99\times10^{30}}{7.35\times10^{22}}\times\left(\dfrac{3.84\times10^{8}}{1.50\times10^{11}}\right)^2=%s$. A: distance ratio not squared; B: ratio inverted; D: mass ratio omitted.' % sf(rat, 3)))

# L-MC14 中：直線上三個物體，淨力
fig = linefig([(0, 0.55, 'A ($9M$)'), (6.0, 0.3, 'B ($M$)')], dims=[(0, 4.0, '$2d$', -1.1), (4.0, 6.0, '$d$', -1.1)], pts=[(4.0, 'P')])
Q.append(mc(T, 2,
    r'如圖所示，質量為 $9M$ 的天體 A 和質量為 $M$ 的天體 B 的中心相距 $3d$。一個質量為 $m$ 的物體位於兩者中心連線上的 P 點，與 A 的中心相距 $2d$，與 B 的中心相距 $d$。作用於物體的淨引力的大小和方向是甚麼？',
    r'As shown, body A of mass $9M$ and body B of mass $M$ have centres $3d$ apart. An object of mass $m$ is at point P on the line joining their centres, $2d$ from the centre of A and $d$ from the centre of B. What are the magnitude and direction of the net gravitational force on the object?',
    (r'$\dfrac{5GMm}{4d^2}$，指向 A', r'$\dfrac{5GMm}{4d^2}$, towards A'),
    [(r'$\dfrac{13GMm}{4d^2}$，指向 A', r'$\dfrac{13GMm}{4d^2}$, towards A'),
     (r'$\dfrac{7GMm}{2d^2}$，指向 A', r'$\dfrac{7GMm}{2d^2}$, towards A'),
     (r'$\dfrac{5GMm}{4d^2}$，指向 B', r'$\dfrac{5GMm}{4d^2}$, towards B')], 'B',
    r'A 的引力 $=\dfrac{G(9M)m}{(2d)^2}=\dfrac{9GMm}{4d^2}$（指向 A）；B 的引力 $=\dfrac{GMm}{d^2}=\dfrac{4GMm}{4d^2}$（指向 B）。兩力方向相反，淨力 $=\dfrac{5GMm}{4d^2}$，指向 A。A：把兩力相加；C：誤用 $\dfrac1r$；D：方向錯。',
    r'Force due to A $=\dfrac{G(9M)m}{(2d)^2}=\dfrac{9GMm}{4d^2}$ (towards A); force due to B $=\dfrac{GMm}{d^2}=\dfrac{4GMm}{4d^2}$ (towards B). They are opposite, so the net force $=\dfrac{5GMm}{4d^2}$ towards A. A: the two forces added; C: $\dfrac1r$ wrongly used; D: wrong direction.',
    **fz(fig)))

# L-MC15 難：同物料球體半徑加倍
Q.append(mc(T, 3,
    r'兩個以同一種物料造成的均勻實心球互相接觸，兩者之間的引力為 $F$。若改用兩個以同一物料造成、半徑都是原來兩倍的實心球，並讓它們互相接觸，兩者之間的引力是多少？',
    r'Two uniform solid spheres made of the same material are in contact, and the gravitational force between them is $F$. They are replaced by two solid spheres of the same material, each with twice the original radius, which are also in contact. What is the gravitational force between them?',
    r'$16F$', [r'$4F$', r'$8F$', r'$64F$'], 'C',
    r'質量 $\propto$ 體積 $\propto$ 半徑$^3$，每個球的質量變為 8 倍，兩質量相乘變為 64 倍；兩球心距離（$=2$ 個半徑之和）變為 2 倍，$r^2$ 變為 4 倍。$F^{\prime}=F\times\dfrac{64}{4}=16F$。A：誤以為質量 $\propto$ 半徑$^2$；B：只計了一個球的質量改變，又漏了距離的改變；D：漏了距離的改變。',
    r'Mass $\propto$ volume $\propto$ radius$^3$, so each mass becomes 8 times and the product of the masses 64 times. The distance between centres doubles, so $r^2$ becomes 4 times. $F^{\prime}=F\times\dfrac{64}{4}=16F$. A: mass wrongly taken $\propto$ radius$^2$; B: only one mass changed and the change in distance ignored; D: change in distance ignored.'))

# L-MC16 難：由 F–1/r² 斜率求行星質量
m = 400.0
kk = 800 / 5e-14
Mx = kk / (G * m)
fig = graph(5, 4, 1, 200, r'$\dfrac{1}{r^2}$ / $10^{-14}$ m$^{-2}$', r'$F$ / N', lines=[((0, 0), (5, 800))],
            marks=[(5, 800, '', 'right', True)])
Q.append(mc(T, 3,
    r'一部質量為 400 kg 的探測器在行星 X 附近不同位置。下圖顯示 X 對探測器的引力 $F$ 與 $\dfrac{1}{r^2}$ 的關係，$r$ 為探測器與 X 中心的距離。X 的質量是多少？%s' % G_Z,
    r'A probe of mass 400 kg is at different positions near planet X. The figure shows how the gravitational force $F$ on the probe due to X varies with $\dfrac{1}{r^2}$, where $r$ is the distance of the probe from the centre of X. What is the mass of X? %s' % G_E,
    S(Mx) + ' kg', [S(kk / G) + ' kg', S(800 / 5 / (G * m)) + ' kg', S(kk * m / G) + ' kg'], 'D',
    r'斜率 $=\dfrac{800}{5\times10^{-14}}=1.6\times10^{16}$ N m$^2$ $=GMm$。$M=\dfrac{1.6\times10^{16}}{(6.67\times10^{-11})(400)}=%s$ kg。A：沒有除以探測器質量；B：漏了橫軸的 $10^{-14}$；C：把 $m$ 乘上而不是除去。' % sci(Mx),
    r'Slope $=\dfrac{800}{5\times10^{-14}}=1.6\times10^{16}$ N m$^2$ $=GMm$. $M=\dfrac{1.6\times10^{16}}{(6.67\times10^{-11})(400)}=%s$ kg. A: not divided by the probe’s mass; B: the factor $10^{-14}$ on the horizontal axis missed; C: multiplied by $m$ instead of dividing.' % sci(Mx),
    **fz(fig)))

# L-MC17 難：遠離 Δr 後力減至 1/9，求原距離
dr = 2.4e7
r1 = dr / 2
Q.append(mc(T, 3,
    r'一部探測器沿直線遠離地球。在 P 點，它所受的地球引力為 $F$；它再沿同一直線遠離地球 $2.4\times10^{7}$ m 到達 Q 點時，所受的地球引力減至 $\dfrac{F}{9}$。P 與地心相距多遠？',
    r'A probe moves away from the Earth along a straight line. At point P, the gravitational force on it due to the Earth is $F$. After it moves a further $2.4\times10^{7}$ m along the same line to point Q, the force has fallen to $\dfrac{F}{9}$. How far is P from the centre of the Earth?',
    S(r1, 2) + ' m', [S(dr / 3, 2) + ' m', S(dr / 8, 2) + ' m', S(3 * r1, 2) + ' m'], 'A',
    r'$F\propto\dfrac{1}{r^2}$，力減至 $\dfrac19$ ⇒ $r_Q=3r_P$。$r_Q-r_P=2r_P=2.4\times10^{7}$ m ⇒ $r_P=%s$ m。B：誤用 $r_Q-r_P=3r_P$；C：誤用 $r_Q=9r_P$；D：這是 Q 與地心的距離。' % sci(r1, 2),
    r'$F\propto\dfrac{1}{r^2}$; the force falls to $\dfrac19$ ⇒ $r_Q=3r_P$. $r_Q-r_P=2r_P=2.4\times10^{7}$ m ⇒ $r_P=%s$ m. B: $r_Q-r_P=3r_P$ wrongly used; C: $r_Q=9r_P$ wrongly used; D: this is the distance of Q from the centre.' % sci(r1, 2)))

# ---------------- law SQ ----------------
# L-SQ1 易：兩個鋼球
m1, m2, a1, a2, gp = 8.0, 2.0, 0.062, 0.039, 0.10
r = a1 + a2 + gp
F = G * m1 * m2 / r ** 2
Wt = m2 * g0
Q.append(sq(T, 1,
    r'如圖所示，兩個均勻鋼球 X 和 Y 放在實驗桌上。X 的質量為 8.0 kg、半徑為 0.062 m；Y 的質量為 2.0 kg、半徑為 0.039 m。兩球表面最接近處相距 0.10 m。%s' % G_Z,
    r'As shown, two uniform steel balls X and Y are placed on a bench. X has mass 8.0 kg and radius 0.062 m; Y has mass 2.0 kg and radius 0.039 m. The closest distance between their surfaces is 0.10 m. %s' % G_E,
    [P(1, 2, r'求兩個球心之間的距離。', r'Find the distance between the centres of the two balls.',
       r'$r=0.062+0.10+0.039=%s$ m \quad 1A' % sf(r, 3), r'$r=0.062+0.10+0.039=%s$ m \quad 1A' % sf(r, 3), '1A'),
     P(2, 3, r'求兩球之間的引力。', r'Find the gravitational force between the two balls.',
       r'$F=\dfrac{Gm_1m_2}{r^2}=\dfrac{(6.67\times10^{-11})(8.0)(2.0)}{%s^2}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(r, 3), sci(F)),
       r'$F=\dfrac{Gm_1m_2}{r^2}=\dfrac{(6.67\times10^{-11})(8.0)(2.0)}{%s^2}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(r, 3), sci(F)), '1M+1A'),
     P(2, 3, r'Y 的重量是多少？由此解釋為何兩球不會互相靠近。（取 $g=9.81$ N kg$^{-1}$）',
       r'What is the weight of Y? Hence explain why the two balls do not move towards each other. (Take $g=9.81$ N kg$^{-1}$.)',
       r'重量 $=2.0\times9.81=%s$ N \quad 1\\兩球之間的引力（約 $10^{-8}$ N）比重量小得多，也遠小於桌面對球的最大摩擦力，不足以令球移動。 \quad 1' % sf(Wt, 3),
       r'Weight $=2.0\times9.81=%s$ N \quad 1\\The gravitational force between the balls (about $10^{-8}$ N) is much smaller than the weight and far smaller than the maximum friction from the bench, so it cannot move the balls. \quad 1' % sf(Wt, 3), '1+1')],
    **fz(spheres(a1, a2, gp, 'X', 'Y', '0.062 m', '0.039 m', '0.10 m', s=14.0))))

# L-SQ2 易：數據表
F0 = 1600.0
x3, x5 = F0 / 9, F0 / 25
mp = F0 / g0
r25 = math.sqrt(F0 / 25)
fig = table([(r'$r$ / $R$', ['1', '2', '3', '4', '5']), (r'$F$ / N', ['1600', '400', r'$x$', '100', r'$y$'])], hw=1.6, cw=1.3)
Q.append(sq(T, 1,
    r'下表列出一部探測器所受的地球引力 $F$ 與它和地心的距離 $r$，$R$ 為地球半徑。',
    r'The table lists the gravitational force $F$ on a probe due to the Earth and its distance $r$ from the centre of the Earth, where $R$ is the radius of the Earth.',
    [P(2, 3, r'求 $x$ 和 $y$。', r'Find $x$ and $y$.',
       r'$F\propto\dfrac{1}{r^2}$：$x=\dfrac{1600}{3^2}=%s$ N \quad 1A\\$y=\dfrac{1600}{5^2}=%s$ N \quad 1A' % (sf(x3, 3), sf(x5, 2)),
       r'$F\propto\dfrac{1}{r^2}$: $x=\dfrac{1600}{3^2}=%s$ N \quad 1A\\$y=\dfrac{1600}{5^2}=%s$ N \quad 1A' % (sf(x3, 3), sf(x5, 2)), '1A+1A'),
     P(1, 2, r'求探測器的質量。（取地面 $g=9.81$ N kg$^{-1}$）', r'Find the mass of the probe. (Take $g=9.81$ N kg$^{-1}$ on the ground.)',
       r'$m=\dfrac{1600}{9.81}=%s$ kg \quad 1A' % sf(mp, 3), r'$m=\dfrac{1600}{9.81}=%s$ kg \quad 1A' % sf(mp, 3), '1A'),
     P(2, 3, r'探測器在離地面多高時所受的地球引力為 25 N？以 $R$ 表示。', r'At what height above the ground is the gravitational force on the probe 25 N? Express your answer in terms of $R$.',
       r'$\left(\dfrac{r}{R}\right)^2=\dfrac{1600}{25}=64$ ⇒ $r=8R$ \quad 1M\\高度 $=8R-R=7R$ \quad 1A',
       r'$\left(\dfrac{r}{R}\right)^2=\dfrac{1600}{25}=64$ ⇒ $r=8R$ \quad 1M\\Height $=8R-R=7R$ \quad 1A', '1M+1A')],
    **fz(fig)))

# L-SQ3 易：學生與地球
m = 55.0
F = G * ME * m / RE ** 2
aE = F / ME
Q.append(sq(T, 1,
    r'一名質量為 55 kg 的學生站在地面上。%s' % GIV_Z,
    r'A student of mass 55 kg stands on the ground. %s' % GIV_E,
    [P(2, 3, r'用萬有引力定律求地球對學生的引力。', r'Use the law of gravitation to find the gravitational force on the student due to the Earth.',
       r'$F=\dfrac{GMm}{R^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(55)}{(6.37\times10^{6})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 3),
       r'$F=\dfrac{GMm}{R^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(55)}{(6.37\times10^{6})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 3), '1M+1A'),
     P(1, 2, r'把 (a) 的答案與 $mg$（取 $g=9.81$ N kg$^{-1}$）比較，並作簡單說明。', r'Compare your answer in (a) with $mg$ (take $g=9.81$ N kg$^{-1}$) and comment briefly.',
       r'$mg=55\times9.81=%s$ N，兩者幾乎相同，因為學生的重量就是地球對他的引力。 \quad 1' % sf(m * g0, 3),
       r'$mg=55\times9.81=%s$ N. They are almost the same, because the student’s weight is the gravitational force on him due to the Earth. \quad 1' % sf(m * g0, 3), '1'),
     P(2, 3, r'寫出學生對地球的引力的大小，並求這個力令地球產生的加速度。', r'State the magnitude of the gravitational force on the Earth due to the student, and find the acceleration of the Earth produced by this force.',
       r'大小相同，約 %s N（牛頓第三定律） \quad 1\\$a=\dfrac{%s}{5.97\times10^{24}}=%s$ m s$^{-2}$ \quad 1A' % (sf(F, 3), sf(F, 3), sci(aE)),
       r'Same magnitude, about %s N (Newton’s third law) \quad 1\\$a=\dfrac{%s}{5.97\times10^{24}}=%s$ m s$^{-2}$ \quad 1A' % (sf(F, 3), sf(F, 3), sci(aE)), '1+1A')]))

# L-SQ4 中：F–r 曲線（500 kg 探測器）
m = 500.0
GMm = G * ME * m
rP = 2.0e7
FP = GMm / rP ** 2
F4 = GMm / 4.0e7 ** 2
Mc = FP * rP ** 2 / (G * m)
fig = graph(8, 5, 0.5, 1000, r'$r$ / $10^{7}$ m', r'$F$ / N', curves=[curve(lambda x: GMm / (x * 1e7) ** 2, RE / 1e7, 4.0)],
            marks=[(RE / 1e7, GMm / RE ** 2, '', 'right'), (2.0, FP, r'P', 'above right', True)], xevery=2)
Q.append(sq(T, 2,
    r'下圖顯示一部質量為 500 kg 的探測器所受的地球引力 $F$ 隨它與地心的距離 $r$ 的變化。曲線由地面（$r=6.37\times10^{6}$ m）開始。在圖中 P 點，$r=2.0\times10^{7}$ m，$F=%s$ N。%s' % (sf(FP, 3), G_Z),
    r'The figure shows how the gravitational force $F$ on a probe of mass 500 kg due to the Earth varies with its distance $r$ from the centre of the Earth. The curve starts from the ground ($r=6.37\times10^{6}$ m). At point P, $r=2.0\times10^{7}$ m and $F=%s$ N. %s' % (sf(FP, 3), G_E),
    [P(1, 2, r'用 P 點的數據，求探測器在 $r=4.0\times10^{7}$ m 處所受的地球引力。', r'Using the data at P, find the gravitational force on the probe due to the Earth at $r=4.0\times10^{7}$ m.',
       r'$r$ 加倍，$F$ 變為 $\dfrac14$：$F=\dfrac{%s}{4}=%s$ N \quad 1A' % (sf(FP, 3), sf(F4, 3)),
       r'$r$ doubles, so $F$ becomes $\dfrac14$: $F=\dfrac{%s}{4}=%s$ N \quad 1A' % (sf(FP, 3), sf(F4, 3)), '1A'),
     P(2, 3, r'用 P 點的數據求地球的質量。', r'Using the data at P, find the mass of the Earth.',
       r'$M=\dfrac{Fr^2}{Gm}=\dfrac{(%s)(2.0\times10^{7})^2}{(6.67\times10^{-11})(500)}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(FP, 3), sci(Mc)),
       r'$M=\dfrac{Fr^2}{Gm}=\dfrac{(%s)(2.0\times10^{7})^2}{(6.67\times10^{-11})(500)}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(FP, 3), sci(Mc)), '1M+1A'),
     P(1, 2, r'若改用一部質量為 250 kg 的探測器，描述它的 $F$–$r$ 曲線與原來曲線的分別。', r'If a probe of mass 250 kg is used instead, describe how its $F$–$r$ curve differs from the original one.',
       r'形狀相同，但在每一個 $r$ 的 $F$ 都是原來的一半。 \quad 1', r'Same shape, but $F$ at every $r$ is half of the original value. \quad 1', '1'),
     P(1, 2, r'為何曲線由 $r=6.37\times10^{6}$ m 而不是由 $r=0$ 開始？', r'Why does the curve start from $r=6.37\times10^{6}$ m instead of $r=0$?',
       r'$r=6.37\times10^{6}$ m 是地面（地球半徑），探測器不能處於比地面更接近地心的位置（公式只適用於地球外）。 \quad 1',
       r'$r=6.37\times10^{6}$ m is the ground (the radius of the Earth); the probe cannot be nearer the centre than the surface (the formula applies outside the Earth). \quad 1', '1')],
    **fz(fig)))

# L-SQ5 中：太陽與地球之間的零引力點
d = 1.50e11
k = math.sqrt(MS / ME)
x = d / (1 + k)
fig = linefig([(0, 0.7, r'太陽'), (7.0, 0.3, r'地球')], dims=[(0, 7.0, r'$1.50\times10^{11}$ m', -1.15)], pts=[(6.2, 'X')], note=r'（不按比例）')
fig_en = linefig([(0, 0.7, r'Sun'), (7.0, 0.3, r'Earth')], dims=[(0, 7.0, r'$1.50\times10^{11}$ m', -1.15)], pts=[(6.2, 'X')], note=r'(not to scale)')
Q.append(sq(T, 2,
    r'太陽的質量為 $1.99\times10^{30}$ kg，地球的質量為 $5.97\times10^{24}$ kg，兩者中心相距 $1.50\times10^{11}$ m。在太陽與地球中心的連線上有一點 X，一個物體在 X 所受太陽和地球的淨引力為零（不計其他天體）。',
    r'The mass of the Sun is $1.99\times10^{30}$ kg and the mass of the Earth is $5.97\times10^{24}$ kg. Their centres are $1.50\times10^{11}$ m apart. At a point X on the line joining the centres of the Sun and the Earth, the net gravitational force on an object due to the Sun and the Earth is zero (neglect other bodies).',
    [P(1, 2, r'解釋為何在兩者之間會有這樣的一點。', r'Explain why such a point exists between them.',
       r'在兩者之間，太陽和地球對物體的引力方向相反；在某一點兩力大小相等，淨力為零。 \quad 1',
       r'Between them, the forces on the object due to the Sun and the Earth are in opposite directions; at one point they are equal in magnitude, so the net force is zero. \quad 1', '1'),
     P(3, 4, r'求 X 與地心的距離。', r'Find the distance of X from the centre of the Earth.',
       r'$\dfrac{GM_Sm}{(d-x)^2}=\dfrac{GM_Em}{x^2}$ \quad 1M\\$\dfrac{d-x}{x}=\sqrt{\dfrac{1.99\times10^{30}}{5.97\times10^{24}}}=%s$ \quad 1M\\$x=\dfrac{1.50\times10^{11}}{%s}=%s$ m \quad 1A' % (sf(k, 3), sf(1 + k, 3), sci(x)),
       r'$\dfrac{GM_Sm}{(d-x)^2}=\dfrac{GM_Em}{x^2}$ \quad 1M\\$\dfrac{d-x}{x}=\sqrt{\dfrac{1.99\times10^{30}}{5.97\times10^{24}}}=%s$ \quad 1M\\$x=\dfrac{1.50\times10^{11}}{%s}=%s$ m \quad 1A' % (sf(k, 3), sf(1 + k, 3), sci(x)), '1M+1M+1A'),
     P(1, 2, r'月球與地心相距 $3.84\times10^{8}$ m。當月球位於太陽與地球之間的連線上時，太陽對月球的引力還是地球對月球的引力較大？解釋你的答案。',
       r'The Moon is $3.84\times10^{8}$ m from the centre of the Earth. When the Moon is on the line between the Sun and the Earth, is the gravitational force on the Moon due to the Sun or that due to the Earth larger? Explain your answer.',
       r'太陽的引力較大，因為月球與地心的距離大於 X 與地心的距離（$%s$ m），月球在 X 靠太陽的一邊。 \quad 1' % sci(x),
       r'The force due to the Sun is larger, because the Moon is farther from the Earth’s centre than X ($%s$ m), i.e. on the Sun’s side of X. \quad 1' % sci(x), '1')],
    fig_zh=fig, fig_en=fig_en))

# L-SQ6 中：探測器位於兩顆小行星之間
mA, mB, mp, dA, dB = 6.0e20, 2.0e20, 800.0, 4.0e5, 2.0e5
FA = G * mA * mp / dA ** 2
FB = G * mB * mp / dB ** 2
fig = linefig([(0, 0.55, r'A'), (6.0, 0.4, r'B')], dims=[(0, 4.0, r'$4.0\times10^{5}$ m', -1.0), (4.0, 6.0, r'$2.0\times10^{5}$ m', -1.0)], pts=[(4.0, 'P')])
Q.append(sq(T, 2,
    r'如圖所示，一部質量為 800 kg 的探測器 P 位於小行星 A 和 B 中心的連線上。A 的質量為 $6.0\times10^{20}$ kg，B 的質量為 $2.0\times10^{20}$ kg。P 與 A 的中心相距 $4.0\times10^{5}$ m，與 B 的中心相距 $2.0\times10^{5}$ m。（不計其他天體）%s' % G_Z,
    r'As shown, a probe P of mass 800 kg is on the line joining the centres of asteroids A and B. The mass of A is $6.0\times10^{20}$ kg and that of B is $2.0\times10^{20}$ kg. P is $4.0\times10^{5}$ m from the centre of A and $2.0\times10^{5}$ m from the centre of B. (Neglect other bodies.) %s' % G_E,
    [P(1, 2, r'求 A 對 P 的引力。', r'Find the gravitational force on P due to A.',
       r'$F_A=\dfrac{(6.67\times10^{-11})(6.0\times10^{20})(800)}{(4.0\times10^{5})^2}=%s$ N \quad 1A' % sf(FA, 3),
       r'$F_A=\dfrac{(6.67\times10^{-11})(6.0\times10^{20})(800)}{(4.0\times10^{5})^2}=%s$ N \quad 1A' % sf(FA, 3), '1A'),
     P(1, 2, r'求 B 對 P 的引力。', r'Find the gravitational force on P due to B.',
       r'$F_B=\dfrac{(6.67\times10^{-11})(2.0\times10^{20})(800)}{(2.0\times10^{5})^2}=%s$ N \quad 1A' % sf(FB, 3),
       r'$F_B=\dfrac{(6.67\times10^{-11})(2.0\times10^{20})(800)}{(2.0\times10^{5})^2}=%s$ N \quad 1A' % sf(FB, 3), '1A'),
     P(2, 3, r'求作用於 P 的淨引力的大小和方向。', r'Find the magnitude and direction of the net gravitational force on P.',
       r'兩力方向相反：淨力 $=%s-%s$ \quad 1M\\$=%s$ N，指向 B \quad 1A' % (sf(FB, 3), sf(FA, 3), sf(FB - FA, 3)),
       r'The forces are opposite: net force $=%s-%s$ \quad 1M\\$=%s$ N, towards B \quad 1A' % (sf(FB, 3), sf(FA, 3), sf(FB - FA, 3)), '1M+1A')],
    **fz(fig)))

# L-SQ7 中：F 對 1/r² 數據點及直線
mp = 120.0
kk = 400 / 1e-14
Mx = kk / (G * mp)
Rx = 6.0e6
Fs = kk / Rx ** 2
pts = [(1, 400), (2, 800), (3, 1200), (4, 1600), (5, 2000)]
fig = graph(6, 6, 1, 400, r'$\dfrac{1}{r^2}$ / $10^{-14}$ m$^{-2}$', r'$F$ / N', lines=[((0, 0), (5.6, 2240))], pts=pts)
Q.append(sq(T, 2,
    r'一部質量為 120 kg 的探測器在行星 X 附近不同位置記錄 X 對它的引力 $F$。下圖是 $F$ 對 $\dfrac{1}{r^2}$ 的線圖，$r$ 為探測器與 X 中心的距離。%s' % G_Z,
    r'A probe of mass 120 kg records the gravitational force $F$ on it due to planet X at different positions near X. The figure shows the graph of $F$ against $\dfrac{1}{r^2}$, where $r$ is the distance of the probe from the centre of X. %s' % G_E,
    [P(1, 2, r'線圖怎樣顯示 $F\propto\dfrac{1}{r^2}$？', r'How does the graph show that $F\propto\dfrac{1}{r^2}$?',
       r'線圖是一條通過原點的直線。 \quad 1', r'The graph is a straight line through the origin. \quad 1', '1'),
     P(1, 2, r'求線圖的斜率（附單位）。', r'Find the slope of the graph (with unit).',
       r'斜率 $=\dfrac{2000}{5\times10^{-14}}=4.0\times10^{16}$ N m$^2$ \quad 1A', r'Slope $=\dfrac{2000}{5\times10^{-14}}=4.0\times10^{16}$ N m$^2$ \quad 1A', '1A'),
     P(2, 3, r'求 X 的質量。', r'Find the mass of X.',
       r'斜率 $=GMm$ \quad 1M\\$M=\dfrac{4.0\times10^{16}}{(6.67\times10^{-11})(120)}=%s$ kg \quad 1A' % sci(Mx),
       r'Slope $=GMm$ \quad 1M\\$M=\dfrac{4.0\times10^{16}}{(6.67\times10^{-11})(120)}=%s$ kg \quad 1A' % sci(Mx), '1M+1A'),
     P(1, 2, r'X 的半徑為 $6.0\times10^{6}$ m。探測器降落在 X 表面時，所受 X 的引力是多少？', r'The radius of X is $6.0\times10^{6}$ m. What is the gravitational force on the probe due to X when it lands on the surface of X?',
       r'$F=\dfrac{4.0\times10^{16}}{(6.0\times10^{6})^2}=%s$ N \quad 1A' % sf(Fs, 3), r'$F=\dfrac{4.0\times10^{16}}{(6.0\times10^{6})^2}=%s$ N \quad 1A' % sf(Fs, 3), '1A')],
    **fz(fig)))

# L-SQ8 難：月球對地球兩側 1 kg 水的引力
dEM = 3.84e8
Fc = G * MM * 1 / dEM ** 2
Fn = G * MM / (dEM - RE) ** 2
Ff = G * MM / (dEM + RE) ** 2
fig = linefig([(0, 0.8, r'地球'), (6.5, 0.25, r'月球')], dims=[(0, 6.5, r'$3.84\times10^{8}$ m', -1.25)], pts=[(0.8, 'A', 'above right'), (-0.8, 'B', 'above left')], note=r'（不按比例）')
fig_en = linefig([(0, 0.8, r'Earth'), (6.5, 0.25, r'Moon')], dims=[(0, 6.5, r'$3.84\times10^{8}$ m', -1.25)], pts=[(0.8, 'A', 'above right'), (-0.8, 'B', 'above left')], note=r'(not to scale)')
Q.append(sq(T, 3,
    r'月球的質量為 $7.35\times10^{22}$ kg，地心與月心相距 $3.84\times10^{8}$ m，地球半徑為 $6.37\times10^{6}$ m。如圖所示，A 和 B 是地球表面上分別最接近和最遠離月球的兩點。%s' % G_Z,
    r'The mass of the Moon is $7.35\times10^{22}$ kg. The centres of the Earth and the Moon are $3.84\times10^{8}$ m apart, and the radius of the Earth is $6.37\times10^{6}$ m. As shown, A and B are the points on the Earth’s surface nearest to and farthest from the Moon respectively. %s' % G_E,
    [P(1, 2, r'求月球對位於地心的 1.0 kg 物體的引力。', r'Find the gravitational force due to the Moon on a 1.0 kg object at the centre of the Earth.',
       r'$F=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})(1.0)}{(3.84\times10^{8})^2}=%s$ N \quad 1A' % sci(Fc),
       r'$F=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})(1.0)}{(3.84\times10^{8})^2}=%s$ N \quad 1A' % sci(Fc), '1A'),
     P(2, 4, r'求月球對位於 A 和 B 的 1.0 kg 水的引力。', r'Find the gravitational forces due to the Moon on 1.0 kg of water at A and at B.',
       r'$r_A=3.84\times10^{8}-6.37\times10^{6}=%s$ m，$F_A=%s$ N \quad 1A\\$r_B=3.84\times10^{8}+6.37\times10^{6}=%s$ m，$F_B=%s$ N \quad 1A' % (sci(dEM - RE), sci(Fn), sci(dEM + RE), sci(Ff)),
       r'$r_A=3.84\times10^{8}-6.37\times10^{6}=%s$ m, $F_A=%s$ N \quad 1A\\$r_B=3.84\times10^{8}+6.37\times10^{6}=%s$ m, $F_B=%s$ N \quad 1A' % (sci(dEM - RE), sci(Fn), sci(dEM + RE), sci(Ff)), '1A+1A'),
     P(1, 2, r'一名學生說：「月球對 A 和 B 的水的引力相同，因為兩者都在地球上。」這說法是否正確？解釋你的答案。',
       r'A student says, ‘The gravitational forces due to the Moon on the water at A and at B are the same because both are on the Earth.’ Is this correct? Explain your answer.',
       r'不正確。A 比 B 接近月球約 2 個地球半徑，$F\propto\dfrac{1}{r^2}$，所以 A 的水所受的引力較大（約大 %s%%）。 \quad 1' % sf((Fn / Ff - 1) * 100, 2),
       r'Incorrect. A is about two Earth radii nearer the Moon than B; since $F\propto\dfrac{1}{r^2}$, the water at A experiences a larger force (about %s%% larger). \quad 1' % sf((Fn / Ff - 1) * 100, 2), '1')],
    fig_zh=fig, fig_en=fig_en))

# L-SQ9 難：遠離地球 P→Q，力 2000 N→500 N
FPv, FQv, PQ = 2000.0, 500.0, 1.2e7
rP = PQ
mp = FPv * rP ** 2 / (G * ME)
hP = rP - RE
fig = linefig([(0, 0.6, r'地球')], dims=[(2.5, 5.5, r'$1.2\times10^{7}$ m', -0.9)], pts=[(2.5, 'P'), (5.5, 'Q')])
fig_en = linefig([(0, 0.6, r'Earth')], dims=[(2.5, 5.5, r'$1.2\times10^{7}$ m', -0.9)], pts=[(2.5, 'P'), (5.5, 'Q')])
Q.append(sq(T, 3,
    r'一部探測器沿一條經過地心的直線遠離地球。它在 P 點所受的地球引力為 2000 N，在 Q 點所受的地球引力為 500 N。P 和 Q 相距 $1.2\times10^{7}$ m（見圖，不按比例）。%s' % GIV_Z,
    r'A probe moves away from the Earth along a straight line through the centre of the Earth. The gravitational force on it due to the Earth is 2000 N at P and 500 N at Q. P and Q are $1.2\times10^{7}$ m apart (see the figure, not to scale). %s' % GIV_E,
    [P(2, 3, r'證明 Q 與地心的距離是 P 與地心的距離的 2 倍，並由此求 P 與地心的距離。', r'Show that the distance of Q from the centre of the Earth is twice that of P, and hence find the distance of P from the centre of the Earth.',
       r'$\left(\dfrac{r_Q}{r_P}\right)^2=\dfrac{2000}{500}=4$ ⇒ $r_Q=2r_P$ \quad 1M\\$r_Q-r_P=r_P=1.2\times10^{7}$ m \quad 1A',
       r'$\left(\dfrac{r_Q}{r_P}\right)^2=\dfrac{2000}{500}=4$ ⇒ $r_Q=2r_P$ \quad 1M\\$r_Q-r_P=r_P=1.2\times10^{7}$ m \quad 1A', '1M+1A'),
     P(2, 3, r'求探測器的質量。', r'Find the mass of the probe.',
       r'$m=\dfrac{Fr_P^2}{GM}=\dfrac{(2000)(1.2\times10^{7})^2}{(6.67\times10^{-11})(5.97\times10^{24})}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mp, 3),
       r'$m=\dfrac{Fr_P^2}{GM}=\dfrac{(2000)(1.2\times10^{7})^2}{(6.67\times10^{-11})(5.97\times10^{24})}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mp, 3), '1M+1A'),
     P(1, 2, r'求 P 離地面的高度。', r'Find the height of P above the ground.',
       r'$h=1.2\times10^{7}-6.37\times10^{6}=%s$ m \quad 1A' % sci(hP), r'$h=1.2\times10^{7}-6.37\times10^{6}=%s$ m \quad 1A' % sci(hP), '1A')],
    fig_zh=fig, fig_en=fig_en))

# L-SQ10 中：評論學生說法、加速度
ms = 1500.0
r = 2.0e7
F = G * ME * ms / r ** 2
Q.append(sq(T, 2,
    r'一顆質量為 1500 kg 的衛星與地心相距 $2.0\times10^{7}$ m。一名學生說：「地球吸引衛星的力比衛星吸引地球的力大，因為地球的質量大得多。」%s' % GM_Z,
    r'A satellite of mass 1500 kg is $2.0\times10^{7}$ m from the centre of the Earth. A student says, ‘The Earth pulls the satellite with a larger force than the satellite pulls the Earth, because the Earth has a much larger mass.’ %s' % GM_E,
    [P(2, 3, r'評論這名學生的說法。', r'Comment on the student’s statement.',
       r'說法錯誤。 \quad 1\\兩個力是一對作用力與反作用力（牛頓第三定律），大小相等、方向相反。 \quad 1',
       r'The statement is wrong. \quad 1\\The two forces are an action-reaction pair (Newton’s third law), equal in magnitude and opposite in direction. \quad 1', '1+1'),
     P(1, 2, r'求這兩個力的大小。', r'Find the magnitude of these forces.',
       r'$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1500)}{(2.0\times10^{7})^2}=%s$ N \quad 1A' % sf(F, 3),
       r'$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1500)}{(2.0\times10^{7})^2}=%s$ N \quad 1A' % sf(F, 3), '1A'),
     P(2, 3, r'求這個力令衛星和地球各自產生的加速度。由此解釋為何我們說「衛星繞地球運行」。', r'Find the accelerations of the satellite and of the Earth produced by this force. Hence explain why we say ‘the satellite moves around the Earth’.',
       r'$a_s=\dfrac{%s}{1500}=%s$ m s$^{-2}$；$a_E=\dfrac{%s}{5.97\times10^{24}}=%s$ m s$^{-2}$ \quad 1A\\地球的加速度小得可以忽略，地球幾乎不動，所以是衛星繞地球運行。 \quad 1' % (sf(F, 3), sf(F / ms, 3), sf(F, 3), sci(F / ME)),
       r'$a_s=\dfrac{%s}{1500}=%s$ m s$^{-2}$; $a_E=\dfrac{%s}{5.97\times10^{24}}=%s$ m s$^{-2}$ \quad 1A\\The Earth’s acceleration is negligible and it hardly moves, so the satellite moves around the Earth. \quad 1' % (sf(F, 3), sf(F / ms, 3), sf(F, 3), sci(F / ME)), '1A+1')]))

# ---------------- law S ----------------
ms, r = 1200.0, 1.5e7
F = G * ME * ms / r ** 2
Q.append(s(T, 1, 2, 3,
    r'一顆質量為 1200 kg 的衛星與地心相距 $1.5\times10^{7}$ m。求地球對衛星的引力。%s' % GM_Z,
    r'A satellite of mass 1200 kg is $1.5\times10^{7}$ m from the centre of the Earth. Find the gravitational force on the satellite due to the Earth. %s' % GM_E,
    r'$F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1200)}{(1.5\times10^{7})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 3),
    r'$F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1200)}{(1.5\times10^{7})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 3)))

F0 = 3.6e-9
F1 = F0 * 4 / 9
Q.append(s(T, 1, 2, 3,
    r'兩個小球之間的引力為 $3.6\times10^{-9}$ N。若把兩個小球的質量都加倍，並把兩球心之間的距離增至原來的 3 倍，兩球之間的引力變為多少？',
    r'The gravitational force between two small balls is $3.6\times10^{-9}$ N. If the masses of both balls are doubled and the distance between their centres is increased to 3 times the original, what does the gravitational force become?',
    r'$F^{\prime}=3.6\times10^{-9}\times\dfrac{2\times2}{3^2}$ \quad 1M\\$=%s$ N \quad 1A' % sci(F1, 2),
    r'$F^{\prime}=3.6\times10^{-9}\times\dfrac{2\times2}{3^2}$ \quad 1M\\$=%s$ N \quad 1A' % sci(F1, 2)))

W0 = 840.0
W1 = W0 / 2.5 ** 2
Q.append(s(T, 2, 2, 3,
    r'一部登月艙在地面所受的地球引力為 840 N。它在離地面高度 $1.5R$ 處所受的地球引力是多少？（$R$ 為地球半徑）',
    r'The gravitational force on a lunar module due to the Earth is 840 N on the ground. What is the gravitational force on it due to the Earth at a height of $1.5R$ above the ground? ($R$ is the radius of the Earth.)',
    r'$r=R+1.5R=2.5R$ \quad 1M\\$F=\dfrac{840}{2.5^2}=%s$ N \quad 1A' % sf(W1, 3),
    r'$r=R+1.5R=2.5R$ \quad 1M\\$F=\dfrac{840}{2.5^2}=%s$ N \quad 1A' % sf(W1, 3)))

m = 20.0
F = 1.0e-8
r = math.sqrt(G * m * m / F)
Q.append(s(T, 2, 2, 3,
    r'兩個質量各為 20 kg 的均勻小球之間的引力為 $1.0\times10^{-8}$ N。求兩個球心之間的距離。%s' % G_Z,
    r'The gravitational force between two uniform small balls, each of mass 20 kg, is $1.0\times10^{-8}$ N. Find the distance between their centres. %s' % G_E,
    r'$r=\sqrt{\dfrac{Gm_1m_2}{F}}=\sqrt{\dfrac{(6.67\times10^{-11})(20)(20)}{1.0\times10^{-8}}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r, 3),
    r'$r=\sqrt{\dfrac{Gm_1m_2}{F}}=\sqrt{\dfrac{(6.67\times10^{-11})(20)(20)}{1.0\times10^{-8}}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r, 3)))

# （原為太陽對地球的引力，與 B10-b1 重複，改為金星）
d, MVn = 1.08e11, 4.87e24
F = G * MS * MVn / d ** 2
Q.append(s(T, 2, 2, 3,
    r'太陽的質量為 $1.99\times10^{30}$ kg，金星的質量為 $4.87\times10^{24}$ kg，兩者中心相距 $1.08\times10^{11}$ m。求太陽對金星的引力。%s' % G_Z,
    r'The mass of the Sun is $1.99\times10^{30}$ kg and the mass of Venus is $4.87\times10^{24}$ kg. Their centres are $1.08\times10^{11}$ m apart. Find the gravitational force on Venus due to the Sun. %s' % G_E,
    r'$F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(4.87\times10^{24})}{(1.08\times10^{11})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sci(F),
    r'$F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(4.87\times10^{24})}{(1.08\times10^{11})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sci(F)))

d = 3.84e8
mp = 1000.0
FE = G * ME * mp / (d / 2) ** 2
FMn = G * MM * mp / (d / 2) ** 2
Q.append(s(T, 2, 3, 4,
    r'一部質量為 1000 kg 的太空船位於地心與月心連線的中點。地心與月心相距 $3.84\times10^{8}$ m，月球的質量為 $7.35\times10^{22}$ kg。求太空船所受的淨引力的大小和方向。%s' % GM_Z,
    r'A spacecraft of mass 1000 kg is at the mid-point of the line joining the centres of the Earth and the Moon. The centres are $3.84\times10^{8}$ m apart and the mass of the Moon is $7.35\times10^{22}$ kg. Find the magnitude and direction of the net gravitational force on the spacecraft. %s' % GM_E,
    r'$r=1.92\times10^{8}$ m；$F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1000)}{(1.92\times10^{8})^2}=%s$ N \quad 1M\\$F_M=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})(1000)}{(1.92\times10^{8})^2}=%s$ N \quad 1M\\淨力 $=%s$ N，指向地球 \quad 1A' % (sf(FE, 3), sf(FMn, 3), sf(FE - FMn, 3)),
    r'$r=1.92\times10^{8}$ m; $F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1000)}{(1.92\times10^{8})^2}=%s$ N \quad 1M\\$F_M=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})(1000)}{(1.92\times10^{8})^2}=%s$ N \quad 1M\\Net force $=%s$ N, towards the Earth \quad 1A' % (sf(FE, 3), sf(FMn, 3), sf(FE - FMn, 3))))

rho, a = 1.13e4, 0.15
mball = rho * 4 / 3 * math.pi * a ** 3
F = G * mball ** 2 / (2 * a) ** 2
Q.append(s(T, 3, 3, 4,
    r'兩個相同的均勻實心鉛球互相接觸。每個球的半徑為 0.15 m，鉛的密度為 $1.13\times10^{4}$ kg m$^{-3}$。求兩球之間的引力。（球的體積 $=\dfrac{4}{3}\pi r^3$）%s' % G_Z,
    r'Two identical uniform solid lead spheres are in contact. Each has radius 0.15 m, and the density of lead is $1.13\times10^{4}$ kg m$^{-3}$. Find the gravitational force between them. (Volume of a sphere $=\dfrac{4}{3}\pi r^3$) %s' % G_E,
    r'$m=\rho\times\dfrac43\pi r^3=(1.13\times10^{4})\times\dfrac43\pi(0.15)^3=%s$ kg \quad 1M\\兩球心相距 $2\times0.15=0.30$ m \quad 1M\\$F=\dfrac{(6.67\times10^{-11})(%s)^2}{0.30^2}=%s$ N \quad 1A' % (sf(mball, 3), sf(mball, 3), sci(F)),
    r'$m=\rho\times\dfrac43\pi r^3=(1.13\times10^{4})\times\dfrac43\pi(0.15)^3=%s$ kg \quad 1M\\The centres are $2\times0.15=0.30$ m apart \quad 1M\\$F=\dfrac{(6.67\times10^{-11})(%s)^2}{0.30^2}=%s$ N \quad 1A' % (sf(mball, 3), sf(mball, 3), sci(F))))

# =====================================================================
# sat 衛星運動：MC 17、SQ 10、S 7
# =====================================================================
T = 'sat'
GMe = G * ME


def vorb(r, GM=GMe):
    return math.sqrt(GM / r)


def Torb(r, GM=GMe):
    return 2 * math.pi * math.sqrt(r ** 3 / GM)


# S-MC1 易：r 減至 r/4，速率
Q.append(mc(T, 1,
    r'一顆衛星以速率 $v$ 在半徑 $r$ 的圓形軌道上繞地球運行。另一顆衛星在半徑 $\dfrac{r}{4}$ 的圓形軌道上繞地球運行。它的速率是多少？',
    r'A satellite moves around the Earth with speed $v$ in a circular orbit of radius $r$. Another satellite moves around the Earth in a circular orbit of radius $\dfrac{r}{4}$. What is its speed?',
    r'$2v$', [r'$\dfrac{v}{2}$', r'$\dfrac{v}{4}$', r'$4v$'], 'C',
    r'$v=\sqrt{\dfrac{GM}{r}}\propto\dfrac{1}{\sqrt{r}}$：$r$ 減至 $\dfrac14$，$v$ 增至 $\sqrt4=2$ 倍。A：比例倒轉；B、D：誤以為 $v\propto r$ 或 $v\propto\dfrac1r$。',
    r'$v=\sqrt{\dfrac{GM}{r}}\propto\dfrac{1}{\sqrt{r}}$: $r$ becomes $\dfrac14$, so $v$ becomes $\sqrt4=2$ times. A: ratio inverted; B, D: $v\propto r$ or $v\propto\dfrac1r$ wrongly assumed.'))

# S-MC2 易：哪一個線圖是過原點直線
Q.append(mc(T, 1,
    r'多顆衛星在不同半徑 $r$ 的圓形軌道上繞地球運行，周期為 $T$。以下哪一組量所作的線圖是一條通過原點的直線？',
    r'Several satellites move around the Earth in circular orbits of different radii $r$ with periods $T$. A graph of which of the following pairs of quantities is a straight line through the origin?',
    (r'$T^2$ 對 $r^3$', r'$T^2$ against $r^3$'),
    [(r'$T$ 對 $r$', r'$T$ against $r$'), (r'$T$ 對 $r^2$', r'$T$ against $r^2$'), (r'$T^3$ 對 $r^2$', r'$T^3$ against $r^2$')], 'B',
    r'由 $\dfrac{GMm}{r^2}=\dfrac{m(2\pi r/T)^2}{r}$ 得 $T^2=\dfrac{4\pi^2}{GM}r^3$，所以 $T^2\propto r^3$，$T^2$ 對 $r^3$ 的線圖是通過原點的直線。其他組合都不是正比關係。',
    r'From $\dfrac{GMm}{r^2}=\dfrac{m(2\pi r/T)^2}{r}$, $T^2=\dfrac{4\pi^2}{GM}r^3$, so $T^2\propto r^3$ and $T^2$ against $r^3$ is a straight line through the origin. None of the other pairs are directly proportional.'))

# S-MC3 易：計算速率
r = 8.0e6
v = vorb(r)
Q.append(mc(T, 1,
    r'一顆衛星在與地心相距 $8.0\times10^{6}$ m 的圓形軌道上繞地球運行。它的速率是多少？%s' % GIV_Z,
    r'A satellite moves around the Earth in a circular orbit $8.0\times10^{6}$ m from the centre of the Earth. What is its speed? %s' % GIV_E,
    S(v) + r' m s$^{-1}$', [S(vorb(r - RE)) + r' m s$^{-1}$', S(GMe / r) + r' m s$^{-1}$', S(vorb(RE)) + r' m s$^{-1}$'], 'D',
    r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{8.0\times10^{6}}}=%s$ m s$^{-1}$。A：用了離地面高度 $1.63\times10^{6}$ m；B：漏了開方；C：用了地球半徑。' % sci(v),
    r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{8.0\times10^{6}}}=%s$ m s$^{-1}$. A: the height $1.63\times10^{6}$ m used; B: square root omitted; C: the radius of the Earth used.' % sci(v)))

# S-MC4 易：由 r、v 求 T
r, v = 9.2e6, 6.58e3  # （原為 7.5e6、7.29e3，與 B10-b3 重複，改數據）
Tp = 2 * math.pi * r / v
Q.append(mc(T, 1,
    r'一顆衛星以 $6.58\times10^{3}$ m s$^{-1}$ 的速率在半徑 $9.2\times10^{6}$ m 的圓形軌道上繞地球運行。它的周期約是多少？',
    r'A satellite moves around the Earth at a speed of $6.58\times10^{3}$ m s$^{-1}$ in a circular orbit of radius $9.2\times10^{6}$ m. What is its period approximately?',
    sf(Tp / HR, 3) + ' h', [sf(r / v / HR, 3) + ' h', sf(math.pi * r / v / HR, 3) + ' h', sf(2 * Tp / HR, 3) + ' h'], 'A',
    r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(9.2\times10^{6})}{6.58\times10^{3}}=%s$ s $=%s$ h。B：漏了 $2\pi$；C：只用了 $\pi r$（半個圓周）；D：用了兩倍圓周 $4\pi r$。' % (sf(Tp, 3), sf(Tp / HR, 3)),
    r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(9.2\times10^{6})}{6.58\times10^{3}}=%s$ s $=%s$ h. B: $2\pi$ omitted; C: only $\pi r$ (half the circumference) used; D: twice the circumference, $4\pi r$, used.' % (sf(Tp, 3), sf(Tp / HR, 3))))

# S-MC5 易：向心加速度
Q.append(mc(T, 1,
    r'一顆衛星在離地面高度等於地球半徑處繞地球作勻速圓周運動。地面的重力加速度為 9.81 m s$^{-2}$。衛星的向心加速度是多少？',
    r'A satellite moves in uniform circular motion around the Earth at a height equal to the radius of the Earth. The acceleration due to gravity on the ground is 9.81 m s$^{-2}$. What is the centripetal acceleration of the satellite?',
    r'2.45 m s$^{-2}$', [r'0', r'4.91 m s$^{-2}$', r'9.81 m s$^{-2}$'], 'B',
    r'向心加速度由地球引力提供，等於該處的 $g=\dfrac{GM}{r^2}$。$r=2R$，所以 $a=\dfrac{9.81}{2^2}=2.45$ m s$^{-2}$。A：誤以為衛星「失重」所以加速度為零；C：誤以為 $g\propto\dfrac1r$；D：誤以為 $g$ 不隨高度改變。',
    r'The centripetal acceleration is provided by gravity and equals $g=\dfrac{GM}{r^2}$ there. $r=2R$, so $a=\dfrac{9.81}{2^2}=2.45$ m s$^{-2}$. A: ‘weightless’ wrongly taken to mean zero acceleration; C: $g\propto\dfrac1r$ wrongly assumed; D: $g$ wrongly taken as unchanged with height.'))

# S-MC6 中：周期加倍，軌道半徑
k = 2 ** (2 / 3)
Q.append(mc(T, 2,
    r'衛星 P 在半徑 $r$ 的圓形軌道上繞地球運行。衛星 Q 繞地球運行的周期是 P 的 2 倍。Q 的軌道半徑是多少？',
    r'Satellite P moves around the Earth in a circular orbit of radius $r$. The period of satellite Q around the Earth is twice that of P. What is the orbital radius of Q?',
    sf(k, 3) + r'$r$', [sf(math.sqrt(2), 3) + r'$r$', r'$2r$', r'$4r$'], 'D',
    r'$T^2\propto r^3$ ⇒ $r\propto T^{2/3}$：$r_Q=2^{2/3}r=%s r$。A：用了 $r\propto\sqrt{T}$；B：誤以為 $r\propto T$；C：用了 $r\propto T^2$。' % sf(k, 3),
    r'$T^2\propto r^3$ ⇒ $r\propto T^{2/3}$: $r_Q=2^{2/3}r=%s r$. A: $r\propto\sqrt{T}$ used; B: $r\propto T$ wrongly assumed; C: $r\propto T^2$ used.' % sf(k, 3)))

# S-MC7 中：v² 對 1/r 的斜率
Q.append(mc(T, 2,
    r'多顆衛星在不同半徑 $r$ 的圓形軌道上繞質量為 $M$ 的行星運行，速率為 $v$。若以 $v^2$ 對 $\dfrac{1}{r}$ 作圖，得一條通過原點的直線。直線的斜率等於甚麼？（$G$ 為萬有引力常數，$m$ 為衛星質量）',
    r'Several satellites move around a planet of mass $M$ in circular orbits of different radii $r$ with speeds $v$. A graph of $v^2$ against $\dfrac{1}{r}$ is a straight line through the origin. What is the slope of the line? ($G$ is the universal gravitational constant and $m$ is the mass of a satellite.)',
    r'$GM$', [r'$GMm$', r'$\sqrt{GM}$', r'$\dfrac{1}{GM}$'], 'A',
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ ⇒ $v^2=GM\times\dfrac{1}{r}$，斜率 $=GM$，與衛星質量 $m$ 無關（$m$ 在兩邊消去）。B：沒有消去 $m$；C：把 $v$ 與 $v^2$ 混淆；D：比例倒轉。',
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ ⇒ $v^2=GM\times\dfrac{1}{r}$, so slope $=GM$, independent of $m$ (it cancels). B: $m$ not cancelled; C: $v$ confused with $v^2$; D: ratio inverted.'))

# S-MC8 中：由速率求高度
v = 6.20e3
r = GMe / v ** 2
h = r - RE
Q.append(mc(T, 2,
    r'一顆衛星以 $6.20\times10^{3}$ m s$^{-1}$ 的速率在圓形軌道上繞地球運行。衛星離地面多高？%s' % GIV_Z,
    r'A satellite moves around the Earth in a circular orbit at a speed of $6.20\times10^{3}$ m s$^{-1}$. How high is it above the ground? %s' % GIV_E,
    S(h) + ' m', [S(r) + ' m', S(math.sqrt(GMe / v) - 0) + ' m', S(GMe / v - RE) + ' m'], 'C',
    r'$r=\dfrac{GM}{v^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(6.20\times10^{3})^2}=%s$ m；高度 $h=r-R=%s$ m。A：沒有減去地球半徑；B：誤用 $r=\sqrt{\dfrac{GM}{v}}$；D：漏了 $v$ 的平方。' % (sci(r), sci(h)),
    r'$r=\dfrac{GM}{v^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(6.20\times10^{3})^2}=%s$ m; height $h=r-R=%s$ m. A: the radius of the Earth not subtracted; B: $r=\sqrt{\dfrac{GM}{v}}$ wrongly used; D: $v$ not squared.' % (sci(r), sci(h))))

# S-MC9 中：由周期求軌道半徑
Tp = 2.0 * HR
r = (GMe * Tp ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
Q.append(mc(T, 2,
    r'一顆衛星在圓形軌道上繞地球運行，周期為 2.0 小時。衛星與地心的距離是多少？%s' % GM_Z,
    r'A satellite moves around the Earth in a circular orbit with a period of 2.0 hours. What is its distance from the centre of the Earth? %s' % GM_E,
    S(r) + ' m', [S((GMe * 2.0 ** 2 / (4 * math.pi ** 2)) ** (1 / 3)) + ' m', S((GMe * Tp ** 2 / (4 * math.pi ** 2)) ** 0.5) + ' m', S(r - RE) + ' m'], 'B',
    r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(7200)^2}{4\pi^2}$ ⇒ $r=%s$ m。A：$T$ 沒有換算成秒；C：開了平方根而不是立方根；D：多減了地球半徑（題目問的是與地心的距離）。' % sci(r),
    r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(7200)^2}{4\pi^2}$ ⇒ $r=%s$ m. A: $T$ not converted to seconds; C: square root taken instead of cube root; D: the radius of the Earth wrongly subtracted (the question asks for the distance from the centre).' % sci(r)))

# S-MC10 中：高度 R 與 3R 的周期比
k = 2 ** 1.5
Q.append(mc(T, 2,
    r'衛星 A 在離地面高度 $R$ 處、衛星 B 在離地面高度 $3R$ 處繞地球作圓周運動，$R$ 為地球半徑。A 的周期與 B 的周期之比 $T_A:T_B$ 是多少？',
    r'Satellite A moves in a circular orbit around the Earth at a height $R$ above the ground, and satellite B at a height $3R$, where $R$ is the radius of the Earth. What is the ratio $T_A:T_B$ of their periods?',
    r'1 : %s' % sf(k, 3), [r'1 : %s' % sf(3 ** 1.5, 3), r'1 : 2', r'1 : 4'], 'A',
    r'$r_A=2R$，$r_B=4R$。$T\propto r^{3/2}$：$\dfrac{T_B}{T_A}=\left(\dfrac{4R}{2R}\right)^{3/2}=2^{3/2}=%s$。B：用了高度比 3；C：誤以為 $T\propto r$；D：誤以為 $T\propto r^2$。' % sf(k, 3),
    r'$r_A=2R$, $r_B=4R$. $T\propto r^{3/2}$: $\dfrac{T_B}{T_A}=\left(\dfrac{4R}{2R}\right)^{3/2}=2^{3/2}=%s$. B: height ratio 3 used; C: $T\propto r$ wrongly assumed; D: $T\propto r^2$ wrongly assumed.' % sf(k, 3)))

# S-MC11 中：速率減半 → 周期
Q.append(mc(T, 2,
    r'衛星 X 繞地球運行的周期為 $T$。衛星 Y 在另一個圓形軌道上繞地球運行，速率是 X 的一半。Y 的周期是多少？',
    r'The period of satellite X around the Earth is $T$. Satellite Y moves around the Earth in another circular orbit with half the speed of X. What is the period of Y?',
    r'$8T$', [r'$2T$', r'$4T$', r'$2\sqrt2\,T$'], 'D',
    r'$v\propto\dfrac{1}{\sqrt r}$：$v$ 減半 ⇒ $r$ 增至 4 倍。$T=\dfrac{2\pi r}{v}$ ⇒ $T_Y=\dfrac{4}{1/2}T=8T$（或 $T\propto r^{3/2}=4^{3/2}=8$）。A：誤以為 $T\propto\dfrac1v$ 而 $r$ 不變；B：只計了 $r$ 的改變；C：誤以為 $r$ 增至 2 倍。',
    r'$v\propto\dfrac{1}{\sqrt r}$: halving $v$ ⇒ $r$ becomes 4 times. $T=\dfrac{2\pi r}{v}$ ⇒ $T_Y=\dfrac{4}{1/2}T=8T$ (or $T\propto r^{3/2}=4^{3/2}=8$). A: $r$ wrongly taken as unchanged; B: only the change in $r$ considered; C: $r$ wrongly taken to double.'))

# S-MC12 中：角速度
k = 2 ** -1.5
Q.append(mc(T, 2,
    r'一顆衛星在半徑 $r$ 的圓形軌道上繞地球運行，角速度為 $\omega$。另一顆衛星在半徑 $2r$ 的圓形軌道上繞地球運行。它的角速度是多少？',
    r'A satellite moves around the Earth in a circular orbit of radius $r$ with angular velocity $\omega$. Another satellite moves around the Earth in a circular orbit of radius $2r$. What is its angular velocity?',
    sf(k, 3) + r'$\,\omega$', [sf(2 ** -0.5, 3) + r'$\,\omega$', r'0.500$\,\omega$', r'0.250$\,\omega$'], 'C',
    r'$\omega=\dfrac{2\pi}{T}\propto\dfrac{1}{T}\propto r^{-3/2}$：$\omega^{\prime}=2^{-3/2}\omega=%s\omega$。A：用了 $v$ 的比例 $\dfrac{1}{\sqrt2}$；B：誤以為 $\omega\propto\dfrac1r$；D：誤以為 $\omega\propto\dfrac{1}{r^2}$。' % sf(k, 3),
    r'$\omega=\dfrac{2\pi}{T}\propto\dfrac{1}{T}\propto r^{-3/2}$: $\omega^{\prime}=2^{-3/2}\omega=%s\omega$. A: the ratio for $v$, $\dfrac{1}{\sqrt2}$, used; B: $\omega\propto\dfrac1r$ wrongly assumed; D: $\omega\propto\dfrac{1}{r^2}$ wrongly assumed.' % sf(k, 3)))

# S-MC13 中：繞 4 倍質量行星的同半徑軌道
Q.append(mc(T, 2,
    r'一顆衛星在半徑 $r$ 的圓形軌道上繞地球運行，速率為 $v$，周期為 $T$。若另一顆衛星在半徑同樣是 $r$ 的圓形軌道上繞一個質量為地球 4 倍的行星運行，它的速率和周期分別是多少？',
    r'A satellite moves around the Earth in a circular orbit of radius $r$ with speed $v$ and period $T$. If another satellite moves in a circular orbit of the same radius $r$ around a planet of 4 times the mass of the Earth, what are its speed and period?',
    (r'速率 $2v$，周期 $\dfrac{T}{2}$', r'speed $2v$, period $\dfrac{T}{2}$'),
    [(r'速率 $2v$，周期 $2T$', r'speed $2v$, period $2T$'), (r'速率 $4v$，周期 $\dfrac{T}{4}$', r'speed $4v$, period $\dfrac{T}{4}$'),
     (r'速率 $\dfrac{v}{2}$，周期 $2T$', r'speed $\dfrac{v}{2}$, period $2T$')], 'B',
    r'$v=\sqrt{\dfrac{GM}{r}}\propto\sqrt{M}$：$v^{\prime}=2v$。$T=\dfrac{2\pi r}{v}$，$r$ 不變，所以 $T^{\prime}=\dfrac{T}{2}$。A：周期方向錯；C：漏了開方；D：誤以為質量大令衛星較慢。',
    r'$v=\sqrt{\dfrac{GM}{r}}\propto\sqrt{M}$: $v^{\prime}=2v$. $T=\dfrac{2\pi r}{v}$ with $r$ unchanged, so $T^{\prime}=\dfrac{T}{2}$. A: period changed the wrong way; C: square root omitted; D: a larger mass wrongly taken to make the satellite slower.'))

# S-MC14 中：判斷題（r 與 2r）
Q.append(mc(T, 2,
    r'衛星 X 和 Y 分別在半徑 $r$ 和 $2r$ 的圓形軌道上繞地球運行。下列哪些敘述是正確的？\\(1) X 的速率是 Y 的 $\sqrt2$ 倍。\\(2) X 的向心加速度是 Y 的 2 倍。\\(3) Y 的周期是 X 的 $2\sqrt2$ 倍。',
    r'Satellites X and Y move around the Earth in circular orbits of radii $r$ and $2r$ respectively. Which of the following statements is/are correct?\\(1) The speed of X is $\sqrt2$ times that of Y.\\(2) The centripetal acceleration of X is 2 times that of Y.\\(3) The period of Y is $2\sqrt2$ times that of X.',
    st('13'), [st('12'), st('23'), st('123')], 'A',
    r'(1) 對：$v\propto\dfrac{1}{\sqrt r}$。(2) 錯：$a=\dfrac{GM}{r^2}\propto\dfrac{1}{r^2}$，X 的向心加速度是 Y 的 4 倍。(3) 對：$T\propto r^{3/2}=2^{3/2}=2\sqrt2$。',
    r'(1) Correct: $v\propto\dfrac{1}{\sqrt r}$. (2) Wrong: $a=\dfrac{GM}{r^2}\propto\dfrac{1}{r^2}$, so the centripetal acceleration of X is 4 times that of Y. (3) Correct: $T\propto r^{3/2}=2^{3/2}=2\sqrt2$.'))

# S-MC15 難：速率減至 80%，周期比
k = (1 / 0.8 ** 2) ** 1.5
Q.append(mc(T, 3,
    r'一顆衛星由一個圓形軌道轉移到另一個圓形軌道後，它繞地球運行的速率減至原來的 80%。它的周期變為原來的多少倍？',
    r'After a satellite is transferred from one circular orbit to another, its speed around the Earth falls to 80% of the original value. By what factor does its period change?',
    sf(k, 3), [sf(1 / 0.8, 3), sf(1 / 0.8 ** 2, 3), sf(0.8 ** 3, 3)], 'D',
    r'$v\propto\dfrac{1}{\sqrt r}$ ⇒ $r^{\prime}=\dfrac{r}{0.8^2}=1.5625r$。$T\propto r^{3/2}$ ⇒ $\dfrac{T^{\prime}}{T}=1.5625^{3/2}=%s$（或 $T=\dfrac{2\pi r}{v}$：$\dfrac{1.5625}{0.8}=%s$）。A：只計了速率改變，以為 $r$ 不變；B：只計了 $r$ 的改變；C：比例方向錯。' % (sf(k, 3), sf(1.5625 / 0.8, 3)),
    r'$v\propto\dfrac{1}{\sqrt r}$ ⇒ $r^{\prime}=\dfrac{r}{0.8^2}=1.5625r$. $T\propto r^{3/2}$ ⇒ $\dfrac{T^{\prime}}{T}=1.5625^{3/2}=%s$ (or $T=\dfrac{2\pi r}{v}$: $\dfrac{1.5625}{0.8}=%s$). A: only the change in speed considered, with $r$ unchanged; B: only the change in $r$ considered; C: wrong direction.' % (sf(k, 3), sf(1.5625 / 0.8, 3))))

# S-MC16 難：由 v 與 T 求行星質量
v, Tp = 5.0e3, 4.0 * HR
r = v * Tp / (2 * math.pi)
M = v ** 2 * r / G
Q.append(mc(T, 3,
    r'一部探測器在圓形軌道上繞某行星運行，速率為 $5.0\times10^{3}$ m s$^{-1}$，周期為 4.0 小時。行星的質量是多少？%s' % G_Z,
    r'A probe moves around a planet in a circular orbit with a speed of $5.0\times10^{3}$ m s$^{-1}$ and a period of 4.0 hours. What is the mass of the planet? %s' % G_E,
    S(M) + ' kg', [S(v ** 2 * (v * Tp) / G) + ' kg', S(v * r / G) + ' kg', S(v ** 2 * (v * 4.0 / (2 * math.pi)) / G) + ' kg'], 'B',
    r'$r=\dfrac{vT}{2\pi}=\dfrac{(5.0\times10^{3})(4.0\times3600)}{2\pi}=%s$ m；$M=\dfrac{v^2r}{G}=%s$ kg。A：誤以為 $r=vT$；C：誤用 $M=\dfrac{vr}{G}$；D：$T$ 沒有換算成秒。' % (sci(r), sci(M)),
    r'$r=\dfrac{vT}{2\pi}=\dfrac{(5.0\times10^{3})(4.0\times3600)}{2\pi}=%s$ m; $M=\dfrac{v^2r}{G}=%s$ kg. A: $r=vT$ wrongly used; C: $M=\dfrac{vr}{G}$ wrongly used; D: $T$ not converted to seconds.' % (sci(r), sci(M))))

# S-MC17 難：動能與軌道半徑
Q.append(mc(T, 3,
    r'一顆衛星在半徑 $r$ 的圓形軌道上繞地球運行，動能為 $E$。若它轉移到半徑 $2r$ 的圓形軌道上，它的動能變為多少？（衛星質量不變）',
    r'A satellite moves around the Earth in a circular orbit of radius $r$ with kinetic energy $E$. If it is transferred to a circular orbit of radius $2r$, what does its kinetic energy become? (The mass of the satellite is unchanged.)',
    r'$\dfrac{E}{2}$', [r'$\dfrac{E}{4}$', r'$\dfrac{E}{\sqrt2}$', r'$2E$'], 'C',
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ ⇒ $mv^2=\dfrac{GMm}{r}$，所以動能 $\dfrac12mv^2=\dfrac{GMm}{2r}\propto\dfrac1r$。$r$ 加倍，動能減半。A：誤以為 $E_k\propto\dfrac{1}{r^2}$；B：把 $v$ 的比例當作動能的比例；D：誤以為高軌道衛星較快。',
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ ⇒ $mv^2=\dfrac{GMm}{r}$, so KE $=\dfrac12mv^2=\dfrac{GMm}{2r}\propto\dfrac1r$. Doubling $r$ halves the KE. A: $E_k\propto\dfrac{1}{r^2}$ wrongly assumed; B: the ratio for $v$ used as the ratio for KE; D: a higher satellite wrongly taken to be faster.'))

# ---------------- sat SQ ----------------
# S-SQ1 易：高度 1200 km 的衛星
h = 1.2e6
r = RE + h
v = vorb(r)
Tp = 2 * math.pi * r / v
fz_ = orbit(r'地球', [(1.9, 40, '')], Rp=0.9, hdim=(0, -35, r'$h$'))
fe_ = orbit(r'Earth', [(1.9, 40, '')], Rp=0.9, hdim=(0, -35, r'$h$'))
Q.append(sq(T, 1,
    r'一顆衛星在離地面 $h=1200$ km 的高度沿圓形軌道繞地球運行（見圖，不按比例）。%s' % GIV_Z,
    r'A satellite moves around the Earth in a circular orbit at a height $h=1200$ km above the ground (see the figure, not to scale). %s' % GIV_E,
    [P(2, 3, r'由地球引力提供向心力，推導衛星速率 $v$ 的式子（以 $G$、地球質量 $M$ 和軌道半徑 $r$ 表示）。', r'Using the fact that the gravitational force provides the centripetal force, derive an expression for the speed $v$ of the satellite in terms of $G$, the mass of the Earth $M$ and the orbital radius $r$.',
       r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{\dfrac{GM}{r}}$ \quad 1A', r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{\dfrac{GM}{r}}$ \quad 1A', '1M+1A'),
     P(2, 3, r'求衛星的速率。', r'Find the speed of the satellite.',
       r'$r=6.37\times10^{6}+1.2\times10^{6}=%s$ m \quad 1M\\$v=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{%s}}=%s$ m s$^{-1}$ \quad 1A' % (sci(r), sci(r), sci(v)),
       r'$r=6.37\times10^{6}+1.2\times10^{6}=%s$ m \quad 1M\\$v=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{%s}}=%s$ m s$^{-1}$ \quad 1A' % (sci(r), sci(r), sci(v)), '1M+1A'),
     P(1, 2, r'求衛星的周期（以分鐘表示）。', r'Find the period of the satellite in minutes.',
       r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ min \quad 1A' % (sf(Tp, 3), sf(Tp / 60, 3)), r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ min \quad 1A' % (sf(Tp, 3), sf(Tp / 60, 3)), '1A')],
    fig_zh=fz_, fig_en=fe_))

# S-SQ2 易：兩顆衛星 A、B
rA, rB = 8.0e6, 2.0e7
kv = math.sqrt(rB / rA)
kT = (rB / rA) ** 1.5
fz_ = orbit(r'地球', [(1.2, 50, 'A'), (2.4, 140, 'B')], Rp=0.6, rlabs=[(0, -20, r'$8.0\times10^{6}$ m'), (1, -110, r'$2.0\times10^{7}$ m')])
fe_ = orbit(r'Earth', [(1.2, 50, 'A'), (2.4, 140, 'B')], Rp=0.6, rlabs=[(0, -20, r'$8.0\times10^{6}$ m'), (1, -110, r'$2.0\times10^{7}$ m')])
Q.append(sq(T, 1,
    r'衛星 A 和 B 分別在半徑 $8.0\times10^{6}$ m 和 $2.0\times10^{7}$ m 的圓形軌道上繞地球運行（見圖，不按比例）。',
    r'Satellites A and B move around the Earth in circular orbits of radii $8.0\times10^{6}$ m and $2.0\times10^{7}$ m respectively (see the figure, not to scale).',
    [P(2, 3, r'哪一顆衛星的速率較大？解釋你的答案。', r'Which satellite has the larger speed? Explain your answer.',
       r'A \quad 1\\$v=\sqrt{\dfrac{GM}{r}}$，軌道半徑越小，速率越大。 \quad 1', r'A \quad 1\\$v=\sqrt{\dfrac{GM}{r}}$: the smaller the orbital radius, the larger the speed. \quad 1', '1+1'),
     P(1, 2, r'求 A 的速率與 B 的速率之比。', r'Find the ratio of the speed of A to that of B.',
       r'$\dfrac{v_A}{v_B}=\sqrt{\dfrac{r_B}{r_A}}=\sqrt{2.5}=%s$ \quad 1A' % sf(kv, 3), r'$\dfrac{v_A}{v_B}=\sqrt{\dfrac{r_B}{r_A}}=\sqrt{2.5}=%s$ \quad 1A' % sf(kv, 3), '1A'),
     P(2, 3, r'求 B 的周期與 A 的周期之比。', r'Find the ratio of the period of B to that of A.',
       r'$T^2\propto r^3$ \quad 1M\\$\dfrac{T_B}{T_A}=2.5^{3/2}=%s$ \quad 1A' % sf(kT, 3), r'$T^2\propto r^3$ \quad 1M\\$\dfrac{T_B}{T_A}=2.5^{3/2}=%s$ \quad 1A' % sf(kT, 3), '1M+1A')],
    fig_zh=fz_, fig_en=fe_))

# S-SQ3 易：概念
fz_ = orbit(r'行星', [(1.8, 30, 'S')], Rp=0.8)
fe_ = orbit(r'planet', [(1.8, 30, 'S')], Rp=0.8)
Q.append(sq(T, 1,
    r'衛星 S 以恆定速率在圓形軌道上繞一個行星運行（見圖）。',
    r'Satellite S moves around a planet in a circular orbit at constant speed (see the figure).',
    [P(1, 2, r'哪一個力提供 S 所需的向心力？', r'Which force provides the centripetal force needed by S?',
       r'行星對 S 的引力。 \quad 1', r'The gravitational force on S due to the planet. \quad 1', '1'),
     P(1, 2, r'寫出 S 的加速度的方向。', r'State the direction of the acceleration of S.',
       r'指向行星中心（軌道圓心）。 \quad 1', r'Towards the centre of the planet (the centre of the orbit). \quad 1', '1'),
     P(2, 3, r'S 一直受力，但速率保持不變。解釋原因。', r'A force always acts on S, yet its speed stays constant. Explain why.',
       r'引力的方向一直與 S 的速度（運動方向）垂直， \quad 1\\所以引力只改變速度的方向，不改變速率（引力不對 S 作功）。 \quad 1',
       r'The gravitational force is always perpendicular to the velocity (direction of motion) of S, \quad 1\\so it only changes the direction of the velocity, not the speed (it does no work on S). \quad 1', '1+1'),
     P(1, 2, r'若另一顆質量為 S 兩倍的衛星在同一軌道上運行，它的速率與 S 的速率比較是怎樣？', r'If another satellite with twice the mass of S moves in the same orbit, how does its speed compare with that of S?',
       r'相同，因為 $v=\sqrt{\dfrac{GM}{r}}$ 與衛星質量無關。 \quad 1', r'The same, because $v=\sqrt{\dfrac{GM}{r}}$ does not depend on the mass of the satellite. \quad 1', '1')],
    fig_zh=fz_, fig_en=fe_))

# S-SQ4 中：數據表，v²r 為常數
rs = [7.0e6, 1.2e7, 2.6e7]
vs = [float(sf(vorb(x), 3)) for x in rs]
prod = [vv ** 2 * rr for vv, rr in zip(vs, rs)]
Mavg = sum(prod) / 3 / G
fig_z = table([(r'衛星', ['X', 'Y', 'Z']), (r'$r$ / $10^{6}$ m', ['7.0', '12', '26']), (r'$v$ / m s$^{-1}$', [sf(x, 3) for x in vs])], hw=2.3, cw=1.5)
fig_e = table([(r'satellite', ['X', 'Y', 'Z']), (r'$r$ / $10^{6}$ m', ['7.0', '12', '26']), (r'$v$ / m s$^{-1}$', [sf(x, 3) for x in vs])], hw=2.3, cw=1.5)
Q.append(sq(T, 2,
    r'下表列出三顆繞地球作圓周運動的衛星的軌道半徑 $r$ 和速率 $v$。%s' % G_Z,
    r'The table lists the orbital radii $r$ and speeds $v$ of three satellites in circular orbits around the Earth. %s' % G_E,
    [P(2, 3, r'計算每顆衛星的 $v^2r$。', r'Calculate $v^2r$ for each satellite.',
       r'X：$%s$；Y：$%s$；Z：$%s$（單位 m$^3$ s$^{-2}$） \quad 2（全對 2 分，兩個對 1 分）' % tuple(sci(x) for x in prod),
       r'X: $%s$; Y: $%s$; Z: $%s$ (unit m$^3$ s$^{-2}$) \quad 2 (all correct 2 marks; two correct 1 mark)' % tuple(sci(x) for x in prod), '2'),
     P(1, 2, r'由 (a) 的結果，可得出 $v$ 與 $r$ 有甚麼關係？', r'What relationship between $v$ and $r$ can be deduced from the results in (a)?',
       r'$v^2r$ 為常數，即 $v\propto\dfrac{1}{\sqrt r}$（$v^2\propto\dfrac1r$）。 \quad 1', r'$v^2r$ is constant, i.e. $v\propto\dfrac{1}{\sqrt r}$ ($v^2\propto\dfrac1r$). \quad 1', '1'),
     P(2, 3, r'由此求地球的質量。', r'Hence find the mass of the Earth.',
       r'$v^2r=GM$ \quad 1M\\$M=\dfrac{%s}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sci(sum(prod) / 3), sci(Mavg)),
       r'$v^2r=GM$ \quad 1M\\$M=\dfrac{%s}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sci(sum(prod) / 3), sci(Mavg)), '1M+1A')],
    fig_zh=fig_z, fig_en=fig_e))

# S-SQ5 中：由周期比求新軌道半徑
r1 = 6.90e6
T1 = float(sf(Torb(r1) / HR, 3))
T2 = 6.0
r2 = r1 * (T2 / T1) ** (2 / 3)
kv = math.sqrt(r1 / r2)
Q.append(sq(T, 2,
    r'一顆衛星原本在半徑 $6.90\times10^{6}$ m 的圓形軌道上繞地球運行，周期為 %s 小時。其後它轉移到另一個圓形軌道，周期變為 6.0 小時。' % sf(T1, 3),
    r'A satellite originally moves around the Earth in a circular orbit of radius $6.90\times10^{6}$ m with a period of %s hours. It is then transferred to another circular orbit, where its period becomes 6.0 hours.' % sf(T1, 3),
    [P(2, 3, r'不用 $G$ 和地球質量，求新軌道的半徑。', r'Without using $G$ or the mass of the Earth, find the radius of the new orbit.',
       r'$\dfrac{r_2^3}{r_1^3}=\dfrac{T_2^2}{T_1^2}$ \quad 1M\\$r_2=6.90\times10^{6}\times\left(\dfrac{6.0}{%s}\right)^{2/3}=%s$ m \quad 1A' % (sf(T1, 3), sci(r2)),
       r'$\dfrac{r_2^3}{r_1^3}=\dfrac{T_2^2}{T_1^2}$ \quad 1M\\$r_2=6.90\times10^{6}\times\left(\dfrac{6.0}{%s}\right)^{2/3}=%s$ m \quad 1A' % (sf(T1, 3), sci(r2)), '1M+1A'),
     P(2, 3, r'求衛星在新軌道上的速率與原來速率之比。', r'Find the ratio of the speed of the satellite in the new orbit to its original speed.',
       r'$v\propto\dfrac{1}{\sqrt r}$ \quad 1M\\$\dfrac{v_2}{v_1}=\sqrt{\dfrac{6.90\times10^{6}}{%s}}=%s$ \quad 1A' % (sci(r2), sf(kv, 3)),
       r'$v\propto\dfrac{1}{\sqrt r}$ \quad 1M\\$\dfrac{v_2}{v_1}=\sqrt{\dfrac{6.90\times10^{6}}{%s}}=%s$ \quad 1A' % (sci(r2), sf(kv, 3)), '1M+1A'),
     P(1, 2, r'解釋為何在較高軌道上的衛星速率較小。', r'Explain why a satellite in a higher orbit has a smaller speed.',
       r'在較高軌道，地球引力（即所提供的向心力 $\dfrac{GMm}{r^2}$）較小，所需的 $\dfrac{mv^2}{r}$ 也較小，所以 $v$ 較小。 \quad 1',
       r'In a higher orbit the gravitational force (the centripetal force available, $\dfrac{GMm}{r^2}$) is smaller, so the required $\dfrac{mv^2}{r}$ is smaller and $v$ is smaller. \quad 1', '1')]))

# S-SQ6 中：太空碎片迎面而來
h = 5.5e5
r = RE + h
v = vorb(r)
Q.append(sq(T, 2,
    r'一顆衛星在離地面 550 km 的圓形軌道上繞地球運行。一塊太空碎片在同一軌道上以相反方向運行。%s' % GIV_Z,
    r'A satellite moves around the Earth in a circular orbit 550 km above the ground. A piece of space debris moves in the same orbit in the opposite direction. %s' % GIV_E,
    [P(2, 3, r'求衛星的速率。', r'Find the speed of the satellite.',
       r'$r=6.37\times10^{6}+5.5\times10^{5}=%s$ m \quad 1M\\$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1A' % (sci(r), sci(v)),
       r'$r=6.37\times10^{6}+5.5\times10^{5}=%s$ m \quad 1M\\$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1A' % (sci(r), sci(v)), '1M+1A'),
     P(1, 2, r'碎片的質量遠小於衛星的質量。解釋為何碎片的速率與衛星的相同。', r'The mass of the debris is much smaller than that of the satellite. Explain why the debris has the same speed as the satellite.',
       r'$v=\sqrt{\dfrac{GM}{r}}$ 只取決於地球質量和軌道半徑，與運行物體的質量無關。 \quad 1', r'$v=\sqrt{\dfrac{GM}{r}}$ depends only on the mass of the Earth and the orbital radius, not on the mass of the orbiting body. \quad 1', '1'),
     P(1, 2, r'兩者相撞前，碎片相對於衛星的速率是多少？', r'Just before they collide, what is the speed of the debris relative to the satellite?',
       r'$2v=%s$ m s$^{-1}$ \quad 1A' % sci(2 * v), r'$2v=%s$ m s$^{-1}$ \quad 1A' % sci(2 * v), '1A')]))

# S-SQ7 難：衛星多久經過同一地點上空一次
Ts, Te = 3.0, 24.0
tpass = 1 / (1 / Ts - 1 / Te)
topp = 1 / (1 / Ts + 1 / Te)
wS = 2 * math.pi / (Ts * HR)
wE = 2 * math.pi / (Te * HR)
fz_ = orbit(r'地球', [(1.9, 35, 'S')], Rp=0.9, note=r'從北極上空俯視', spin=r'')
fe_ = orbit(r'Earth', [(1.9, 35, 'S')], Rp=0.9, note=r'viewed from above the North Pole', spin=r'')
Q.append(sq(T, 3,
    r'衛星 S 在地球赤道上空的圓形軌道上運行，周期為 3.0 小時，運行方向與地球自轉方向相同（由西向東）。地球自轉周期為 24 小時。圖中地球內的箭咀表示地球自轉方向。',
    r'Satellite S moves in a circular orbit above the Earth’s equator with a period of 3.0 hours, in the same direction as the Earth’s rotation (west to east). The Earth’s period of rotation is 24 hours. The arrow inside the Earth in the figure shows the direction of rotation of the Earth.',
    [P(2, 3, r'求 S 和地球自轉的角速度（以 rad s$^{-1}$ 表示）。', r'Find the angular velocities of S and of the Earth’s rotation in rad s$^{-1}$.',
       r'$\omega_S=\dfrac{2\pi}{3.0\times3600}=%s$ rad s$^{-1}$ \quad 1A\\$\omega_E=\dfrac{2\pi}{24\times3600}=%s$ rad s$^{-1}$ \quad 1A' % (sci(wS), sci(wE)),
       r'$\omega_S=\dfrac{2\pi}{3.0\times3600}=%s$ rad s$^{-1}$ \quad 1A\\$\omega_E=\dfrac{2\pi}{24\times3600}=%s$ rad s$^{-1}$ \quad 1A' % (sci(wS), sci(wE)), '1A+1A'),
     P(2, 3, r'S 每隔多久會再次經過赤道上同一地點的正上空？', r'How often does S pass directly above the same point on the equator?',
       r'相對角速度 $=\omega_S-\omega_E$；S 要比地面多轉一圈：$(\omega_S-\omega_E)t=2\pi$ \quad 1M\\$t=\dfrac{1}{\frac{1}{3.0}-\frac{1}{24}}=%s$ h \quad 1A' % sf(tpass, 3),
       r'Relative angular velocity $=\omega_S-\omega_E$; S must gain one full turn on the ground: $(\omega_S-\omega_E)t=2\pi$ \quad 1M\\$t=\dfrac{1}{\frac{1}{3.0}-\frac{1}{24}}=%s$ h \quad 1A' % sf(tpass, 3), '1M+1A'),
     P(1, 2, r'若 S 以相反方向（由東向西）運行，周期不變，答案會變為多少？', r'If S moved in the opposite direction (east to west) with the same period, what would the answer become?',
       r'$t=\dfrac{1}{\frac{1}{3.0}+\frac{1}{24}}=%s$ h \quad 1A' % sf(topp, 3), r'$t=\dfrac{1}{\frac{1}{3.0}+\frac{1}{24}}=%s$ h \quad 1A' % sf(topp, 3), '1A')],
    fig_zh=fz_, fig_en=fe_))

# S-SQ8 中：繞矮行星 D 的低軌道
gM, RM = 0.60, 1.50e6  # （原為月球 1.62、1.74e6，與 B10-b6 重複，改為矮行星 D）
v = math.sqrt(gM * RM)
Tp = 2 * math.pi * RM / v
Q.append(sq(T, 2,
    r'一部探測器在剛好高於矮行星 D 表面的圓形軌道上繞 D 運行（軌道半徑可當作 D 的半徑）。D 表面的重力加速度為 0.60 m s$^{-2}$，D 的半徑為 $1.50\times10^{6}$ m。',
    r'A probe moves around the dwarf planet D in a circular orbit just above the surface of D (the orbital radius may be taken as the radius of D). The acceleration due to gravity on the surface of D is 0.60 m s$^{-2}$ and the radius of D is $1.50\times10^{6}$ m.',
    [P(2, 3, r'證明探測器的速率 $v=\sqrt{gR}$，其中 $g$ 為 D 表面的重力加速度，$R$ 為 D 的半徑。', r'Show that the speed of the probe is $v=\sqrt{gR}$, where $g$ is the acceleration due to gravity on the surface of D and $R$ is the radius of D.',
       r'引力提供向心力：$mg=\dfrac{mv^2}{R}$（因為在 D 表面 $\dfrac{GMm}{R^2}=mg$） \quad 1M\\$v^2=gR$ ⇒ $v=\sqrt{gR}$ \quad 1',
       r'Gravity provides the centripetal force: $mg=\dfrac{mv^2}{R}$ (since $\dfrac{GMm}{R^2}=mg$ at the surface) \quad 1M\\$v^2=gR$ ⇒ $v=\sqrt{gR}$ \quad 1', '1M+1'),
     P(1, 2, r'求探測器的速率。', r'Find the speed of the probe.',
       r'$v=\sqrt{(0.60)(1.50\times10^{6})}=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), r'$v=\sqrt{(0.60)(1.50\times10^{6})}=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), '1A'),
     P(2, 3, r'求探測器的周期（以分鐘表示）。', r'Find the period of the probe in minutes.',
       r'$T=\dfrac{2\pi R}{v}=\dfrac{2\pi(1.50\times10^{6})}{%s}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(v, 3), sf(Tp, 3), sf(Tp / 60, 3)),
       r'$T=\dfrac{2\pi R}{v}=\dfrac{2\pi(1.50\times10^{6})}{%s}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(v, 3), sf(Tp, 3), sf(Tp / 60, 3)), '1M+1A')]))

# S-SQ9 難：由 v 和 a 逆推
v, a = 6.5e3, 4.4
r = v ** 2 / a
M = a * r ** 2 / G
Tp = 2 * math.pi * r / v
Q.append(sq(T, 3,
    r'一部探測器在圓形軌道上繞某行星運行。儀器測得探測器的速率為 $6.5\times10^{3}$ m s$^{-1}$，向心加速度為 4.4 m s$^{-2}$。%s' % G_Z,
    r'A probe moves around a planet in a circular orbit. Instruments show that the speed of the probe is $6.5\times10^{3}$ m s$^{-1}$ and its centripetal acceleration is 4.4 m s$^{-2}$. %s' % G_E,
    [P(2, 3, r'求軌道半徑。', r'Find the orbital radius.',
       r'$a=\dfrac{v^2}{r}$ \quad 1M\\$r=\dfrac{(6.5\times10^{3})^2}{4.4}=%s$ m \quad 1A' % sci(r), r'$a=\dfrac{v^2}{r}$ \quad 1M\\$r=\dfrac{(6.5\times10^{3})^2}{4.4}=%s$ m \quad 1A' % sci(r), '1M+1A'),
     P(2, 3, r'求行星的質量。', r'Find the mass of the planet.',
       r'$\dfrac{GM}{r^2}=a$ \quad 1M\\$M=\dfrac{ar^2}{G}=\dfrac{(4.4)(%s)^2}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sci(r), sci(M)),
       r'$\dfrac{GM}{r^2}=a$ \quad 1M\\$M=\dfrac{ar^2}{G}=\dfrac{(4.4)(%s)^2}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sci(r), sci(M)), '1M+1A'),
     P(1, 2, r'求探測器的周期（以小時表示）。', r'Find the period of the probe in hours.',
       r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ h \quad 1A' % (sf(Tp, 3), sf(Tp / HR, 3)), r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ h \quad 1A' % (sf(Tp, 3), sf(Tp / HR, 3)), '1A')]))

# S-SQ10 中：v–r 曲線
rP = 1.0e7
vP = vorb(rP)
vPk = float(sf(vP / 1e3, 3))
Mest = (vPk * 1e3) ** 2 * rP / G
v4 = vPk / 2
TP = 2 * math.pi * rP / (vPk * 1e3)
fig = graph(8, 4, 0.5, 2, r'$r$ / $10^{7}$ m', r'$v$ / km s$^{-1}$', curves=[curve(lambda x: vorb(x * 1e7) / 1e3, RE / 1e7, 4.0)],
            marks=[(1.0, vPk, 'P', 'above right', True)], xevery=2)
Q.append(sq(T, 2,
    r'下圖顯示繞地球作圓周運動的衛星的速率 $v$ 與軌道半徑 $r$ 的關係。曲線由地面（$r=6.37\times10^{6}$ m）開始。在 P 點，$r=1.0\times10^{7}$ m，$v=%s$ km s$^{-1}$。%s' % (sf(vPk, 3), G_Z),
    r'The figure shows how the speed $v$ of a satellite in a circular orbit around the Earth varies with the orbital radius $r$. The curve starts from the ground ($r=6.37\times10^{6}$ m). At point P, $r=1.0\times10^{7}$ m and $v=%s$ km s$^{-1}$. %s' % (sf(vPk, 3), G_E),
    [P(2, 3, r'用 P 點的數據求地球的質量。', r'Using the data at P, find the mass of the Earth.',
       r'$M=\dfrac{v^2r}{G}=\dfrac{(%s\times10^{3})^2(1.0\times10^{7})}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(vPk, 3), sci(Mest)),
       r'$M=\dfrac{v^2r}{G}=\dfrac{(%s\times10^{3})^2(1.0\times10^{7})}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(vPk, 3), sci(Mest)), '1M+1A'),
     P(1, 2, r'不用 $G$，預測衛星在 $r=4.0\times10^{7}$ m 時的速率。', r'Without using $G$, predict the speed of a satellite at $r=4.0\times10^{7}$ m.',
       r'$r$ 增至 4 倍，$v$ 減至 $\dfrac12$：$v=%s$ km s$^{-1}$ \quad 1A' % sf(v4, 3), r'$r$ becomes 4 times, so $v$ becomes $\dfrac12$: $v=%s$ km s$^{-1}$ \quad 1A' % sf(v4, 3), '1A'),
     P(2, 3, r'求在 P 點運行的衛星的周期（以小時表示）。', r'Find the period of a satellite orbiting at P in hours.',
       r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(1.0\times10^{7})}{%s\times10^{3}}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sf(vPk, 3), sf(TP, 3), sf(TP / HR, 3)),
       r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(1.0\times10^{7})}{%s\times10^{3}}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sf(vPk, 3), sf(TP, 3), sf(TP / HR, 3)), '1M+1A')],
    **fz(fig)))

# ---------------- sat S ----------------
r = 2.9e7  # （原為 2.0e7，與 B10-b3 導航衞星分題重複，改數據）
v = vorb(r)
Q.append(s(T, 1, 2, 3,
    r'一顆導航衛星在半徑 $2.9\times10^{7}$ m 的圓形軌道上繞地球運行。求它的速率。%s' % GM_Z,
    r'A navigation satellite moves around the Earth in a circular orbit of radius $2.9\times10^{7}$ m. Find its speed. %s' % GM_E,
    r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.9\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(v),
    r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.9\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(v)))

r = 1.0e7
v = vorb(r)
vr = float(sf(v, 3))
Tp = 2 * math.pi * r / vr
Q.append(s(T, 1, 3, 4,
    r'一顆衛星在半徑 $1.0\times10^{7}$ m 的圓形軌道上繞地球運行。求它的速率及周期（周期以小時表示）。%s' % GM_Z,
    r'A satellite moves around the Earth in a circular orbit of radius $1.0\times10^{7}$ m. Find its speed and its period (in hours). %s' % GM_E,
    r'$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1M+1A\\$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ h \quad 1A' % (sci(v), sf(Tp, 3), sf(Tp / HR, 3)),
    r'$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1M+1A\\$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ h \quad 1A' % (sci(v), sf(Tp, 3), sf(Tp / HR, 3))))

Tp = 5.0 * HR
r = (GMe * Tp ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
Q.append(s(T, 2, 2, 3,
    r'一顆衛星繞地球運行的周期為 5.0 小時。求它的軌道半徑。%s' % GM_Z,
    r'A satellite moves around the Earth with a period of 5.0 hours. Find its orbital radius. %s' % GM_E,
    r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(5.0\times3600)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(r),
    r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(5.0\times3600)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(r)))

TQ = 2.0 * 2.5 ** 1.5
Q.append(s(T, 2, 2, 3,
    r'衛星 P 在半徑 $r$ 的圓形軌道上繞地球運行，周期為 2.0 小時。衛星 Q 的軌道半徑為 $2.5r$。求 Q 的周期。',
    r'Satellite P moves around the Earth in a circular orbit of radius $r$ with a period of 2.0 hours. The orbital radius of satellite Q is $2.5r$. Find the period of Q.',
    r'$T^2\propto r^3$ ⇒ $T_Q=2.0\times2.5^{3/2}$ \quad 1M\\$=%s$ h \quad 1A' % sf(TQ, 3),
    r'$T^2\propto r^3$ ⇒ $T_Q=2.0\times2.5^{3/2}$ \quad 1M\\$=%s$ h \quad 1A' % sf(TQ, 3)))

r1 = 7.1e6
r2 = r1 * (7.5 / 5.0) ** 2
Q.append(s(T, 2, 3, 4,
    r'一顆衛星原本在半徑 $7.1\times10^{6}$ m 的圓形軌道上以 7.5 km s$^{-1}$ 的速率繞地球運行。轉移到另一個圓形軌道後，它的速率變為 5.0 km s$^{-1}$。不用 $G$ 和地球質量，求新軌道離地面的高度。（地球半徑 $=6.37\times10^{6}$ m）',
    r'A satellite originally moves around the Earth at 7.5 km s$^{-1}$ in a circular orbit of radius $7.1\times10^{6}$ m. After transferring to another circular orbit, its speed becomes 5.0 km s$^{-1}$. Without using $G$ or the mass of the Earth, find the height of the new orbit above the ground. (Radius of the Earth $=6.37\times10^{6}$ m)',
    r'$v^2r$ 不變：$r_2=7.1\times10^{6}\times\left(\dfrac{7.5}{5.0}\right)^2$ \quad 1M\\$=%s$ m \quad 1A\\高度 $=%s-6.37\times10^{6}=%s$ m \quad 1A' % (sci(r2, 4), sci(r2, 4), sci(r2 - RE)),
    r'$v^2r$ is constant: $r_2=7.1\times10^{6}\times\left(\dfrac{7.5}{5.0}\right)^2$ \quad 1M\\$=%s$ m \quad 1A\\Height $=%s-6.37\times10^{6}=%s$ m \quad 1A' % (sci(r2, 4), sci(r2, 4), sci(r2 - RE))))

r = 6.78e6
Tm = float(sf(Torb(r) / 60, 3))
a1 = 4 * math.pi ** 2 * r / (Tm * 60) ** 2
a2 = GMe / r ** 2
Q.append(s(T, 2, 3, 4,
    r'一個太空站在半徑 $6.78\times10^{6}$ m 的圓形軌道上繞地球運行，周期為 %s 分鐘。由軌道半徑及周期求太空站的向心加速度，並以 $\dfrac{GM}{r^2}$ 驗證你的答案。%s' % (sf(Tm, 3), GM_Z),
    r'A space station moves around the Earth in a circular orbit of radius $6.78\times10^{6}$ m with a period of %s minutes. Find the centripetal acceleration of the station from its orbital radius and period, and check your answer using $\dfrac{GM}{r^2}$. %s' % (sf(Tm, 3), GM_E),
    r'$a=\dfrac{4\pi^2r}{T^2}=\dfrac{4\pi^2(6.78\times10^{6})}{(%s\times60)^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A\\$\dfrac{GM}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(6.78\times10^{6})^2}=%s$ m s$^{-2}$，兩者大致相同 \quad 1A' % (sf(Tm, 3), sf(a1, 3), sf(a2, 3)),
    r'$a=\dfrac{4\pi^2r}{T^2}=\dfrac{4\pi^2(6.78\times10^{6})}{(%s\times60)^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A\\$\dfrac{GM}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(6.78\times10^{6})^2}=%s$ m s$^{-2}$, approximately the same \quad 1A' % (sf(Tm, 3), sf(a1, 3), sf(a2, 3))))

v0 = math.sqrt(g0 * RE)
Q.append(s(T, 3, 3, 4,
    r'衛星 X 在剛好高於地面的圓形軌道上繞地球運行（軌道半徑可當作地球半徑）。衛星 Y 繞地球運行的速率是 X 的一半。求 Y 離地面的高度和 Y 的速率。（地面 $g=9.81$ m s$^{-2}$，地球半徑 $=6.37\times10^{6}$ m）',
    r'Satellite X moves around the Earth in a circular orbit just above the ground (the orbital radius may be taken as the radius of the Earth). Satellite Y moves around the Earth at half the speed of X. Find the height of Y above the ground and the speed of Y. ($g=9.81$ m s$^{-2}$ on the ground; radius of the Earth $=6.37\times10^{6}$ m)',
    r'$v\propto\dfrac{1}{\sqrt r}$：速率減半 ⇒ $r_Y=4R$，高度 $=3R=%s$ m \quad 1M+1A\\$v_X=\sqrt{gR}=\sqrt{(9.81)(6.37\times10^{6})}=%s$ m s$^{-1}$，$v_Y=%s$ m s$^{-1}$ \quad 1A' % (sci(3 * RE), sci(v0), sci(v0 / 2)),
    r'$v\propto\dfrac{1}{\sqrt r}$: halving the speed ⇒ $r_Y=4R$, height $=3R=%s$ m \quad 1M+1A\\$v_X=\sqrt{gR}=\sqrt{(9.81)(6.37\times10^{6})}=%s$ m s$^{-1}$, $v_Y=%s$ m s$^{-1}$ \quad 1A' % (sci(3 * RE), sci(v0), sci(v0 / 2))))

# =====================================================================
# planet 行星與天體比較：MC 16、SQ 10、S 6
# =====================================================================
T = 'planet'


def Mfrom(r, Tp):
    return 4 * math.pi ** 2 * r ** 3 / (G * Tp ** 2)


# P-MC1 易：由衛星 r、T 求行星質量
r, Td = 9.4e8, 8.2
M = Mfrom(r, Td * DAY)
Q.append(mc(T, 1,
    r'天文學家發現一個氣態巨行星有一顆衛星，衛星在半徑 $9.4\times10^{8}$ m 的圓形軌道上運行，周期為 8.2 日。該行星的質量約是多少？%s' % G_Z,
    r'Astronomers discover a moon of a gas giant planet. The moon moves in a circular orbit of radius $9.4\times10^{8}$ m with a period of 8.2 days. What is the approximate mass of the planet? %s' % G_E,
    S(M) + ' kg', [S(r ** 3 / (G * (Td * DAY) ** 2)) + ' kg', S(4 * math.pi ** 2 * r ** 2 / (G * (Td * DAY) ** 2)) + ' kg', S(2 * math.pi * r ** 3 / (G * (Td * DAY) ** 2)) + ' kg'], 'C',
    r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(9.4\times10^{8})^3}{(6.67\times10^{-11})(8.2\times86400)^2}=%s$ kg。A：漏了 $4\pi^2$；B：用了 $r^2$；D：用了 $2\pi$ 而不是 $4\pi^2$。' % sci(M),
    r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(9.4\times10^{8})^3}{(6.67\times10^{-11})(8.2\times86400)^2}=%s$ kg. A: $4\pi^2$ omitted; B: $r^2$ used; D: $2\pi$ used instead of $4\pi^2$.' % sci(M)))

# P-MC2 易：行星表面 g
gX = g0 * 0.40 / 0.75 ** 2  # （原為 0.5、0.8，與 B10-b2、b6 重複，改數據）
Q.append(mc(T, 1,
    r'行星 X 的質量是地球的 0.40 倍，半徑是地球的 0.75 倍。X 表面的重力加速度是多少？（地球表面 $g=9.81$ m s$^{-2}$）',
    r'The mass of planet X is 0.40 times that of the Earth and its radius is 0.75 times that of the Earth. What is the acceleration due to gravity on the surface of X? ($g=9.81$ m s$^{-2}$ on the Earth’s surface)',
    sf(gX, 3) + r' m s$^{-2}$', [sf(g0 * 0.40 / 0.75, 3) + r' m s$^{-2}$', sf(g0 * 0.40 * 0.75 ** 2, 3) + r' m s$^{-2}$', sf(g0 * 0.75 ** 2 / 0.40, 3) + r' m s$^{-2}$'], 'D',
    r'$g=\dfrac{GM}{R^2}\propto\dfrac{M}{R^2}$：$g_X=9.81\times\dfrac{0.40}{0.75^2}=%s$ m s$^{-2}$。A：半徑沒有平方；B：把 $R^2$ 乘上而不是除去；C：比例倒轉。' % sf(gX, 3),
    r'$g=\dfrac{GM}{R^2}\propto\dfrac{M}{R^2}$: $g_X=9.81\times\dfrac{0.40}{0.75^2}=%s$ m s$^{-2}$. A: radius not squared; B: multiplied by $R^2$ instead of dividing; C: ratio inverted.' % sf(gX, 3)))

# P-MC3 易：低軌道速率比
Q.append(mc(T, 1,
    r'行星 X 的質量和半徑都是地球的 2 倍。一顆衛星在剛好高於 X 表面的圓形軌道上運行，另一顆衛星在剛好高於地面的圓形軌道上繞地球運行。兩顆衛星的速率之比 $v_X:v_E$ 是多少？',
    r'Both the mass and the radius of planet X are twice those of the Earth. One satellite moves in a circular orbit just above the surface of X, and another moves around the Earth in a circular orbit just above the ground. What is the ratio $v_X:v_E$ of their speeds?',
    '1 : 1', [r'$\sqrt2$ : 1', '2 : 1', '1 : 2'], 'A',
    r'$v=\sqrt{\dfrac{GM}{R}}\propto\sqrt{\dfrac{M}{R}}$：$\dfrac{M}{R}$ 不變，所以速率相同。B：只計了質量；C：誤以為 $v\propto M$；D：誤以為 $v\propto\dfrac{1}{R}$ 而漏了質量。',
    r'$v=\sqrt{\dfrac{GM}{R}}\propto\sqrt{\dfrac{M}{R}}$: $\dfrac{M}{R}$ is unchanged, so the speeds are equal. B: only the mass considered; C: $v\propto M$ wrongly assumed; D: $v\propto\dfrac{1}{R}$ wrongly assumed with the mass ignored.'))

# P-MC4 易：判斷題，由衛星運動可求甚麼
Q.append(mc(T, 1,
    r'一顆衛星在圓形軌道上繞某行星運行。已知萬有引力常數 $G$。下列哪些可以單憑所給的量求得？\\(1) 由衛星的軌道半徑和周期求行星的質量\\(2) 由衛星的軌道半徑和周期求衛星的質量\\(3) 由衛星的速率和軌道半徑求行星的質量',
    r'A moon moves around a planet in a circular orbit. The universal gravitational constant $G$ is known. Which of the following can be found from the quantities given alone?\\(1) the mass of the planet, from the orbital radius and period of the moon\\(2) the mass of the moon, from the orbital radius and period of the moon\\(3) the mass of the planet, from the speed and orbital radius of the moon',
    st('13'), [st('1'), st('12'), st('123')], 'B',
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$：衛星質量 $m$ 在兩邊消去。(1) 對：$M=\dfrac{4\pi^2r^3}{GT^2}$。(3) 對：$M=\dfrac{v^2r}{G}$。(2) 錯：$m$ 已消去，不能由軌道數據求得。',
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$: the moon’s mass $m$ cancels. (1) Correct: $M=\dfrac{4\pi^2r^3}{GT^2}$. (3) Correct: $M=\dfrac{v^2r}{G}$. (2) Wrong: $m$ cancels, so it cannot be found from orbital data.'))

# P-MC5 易：質量 9 倍、半徑 3 倍
Q.append(mc(T, 1,
    r'行星 Y 的質量是地球的 9 倍，半徑是地球的 3 倍。一個物體在地面所受的重量為 $W$。它在 Y 表面所受的重量是多少？',
    r'The mass of planet Y is 9 times that of the Earth and its radius is 3 times that of the Earth. The weight of an object on the Earth’s surface is $W$. What is its weight on the surface of Y?',
    r'$W$', [r'$3W$', r'$\dfrac{W}{3}$', r'$9W$'], 'C',
    r'$g\propto\dfrac{M}{R^2}=\dfrac{9}{3^2}=1$，所以重量不變，仍是 $W$。A：半徑沒有平方；B：誤用 $\dfrac{R}{M}$；D：漏了半徑。',
    r'$g\propto\dfrac{M}{R^2}=\dfrac{9}{3^2}=1$, so the weight is unchanged at $W$. A: radius not squared; B: $\dfrac{R}{M}$ wrongly used; D: radius ignored.'))

# P-MC6 中：T²–r³ 圖求行星質量
kk = 1.0e-15
M = 4 * math.pi ** 2 / (G * kk)
fig = graph(5, 5, 1, 1, r'$r^3$ / $10^{24}$ m$^3$', r'$T^2$ / $10^{9}$ s$^2$', lines=[((0, 0), (5, 5))],
            pts=[(0.8, 0.8), (1.9, 1.9), (3.1, 3.1), (4.4, 4.4)], marks=[(4, 4, '', 'right', True)])
Q.append(mc(T, 2,
    r'下圖顯示某行星的四顆衛星的周期平方 $T^2$ 與軌道半徑立方 $r^3$ 的關係。行星的質量是多少？%s' % G_Z,
    r'The figure shows how the square of the period $T^2$ of four moons of a planet varies with the cube of the orbital radius $r^3$. What is the mass of the planet? %s' % G_E,
    S(M) + ' kg', [S(1 / (G * kk)) + ' kg', S(2 * math.pi / (G * kk)) + ' kg', S(4 * math.pi ** 2 / (G * kk * 10)) + ' kg'], 'A',
    r'$T^2=\dfrac{4\pi^2}{GM}r^3$，斜率 $=\dfrac{4\times10^{9}}{4\times10^{24}}=1.0\times10^{-15}$ s$^2$ m$^{-3}$ $=\dfrac{4\pi^2}{GM}$。$M=\dfrac{4\pi^2}{(6.67\times10^{-11})(1.0\times10^{-15})}=%s$ kg。B：漏了 $4\pi^2$；C：用了 $2\pi$；D：斜率的數量級錯（$10^{-14}$）。' % sci(M),
    r'$T^2=\dfrac{4\pi^2}{GM}r^3$, slope $=\dfrac{4\times10^{9}}{4\times10^{24}}=1.0\times10^{-15}$ s$^2$ m$^{-3}$ $=\dfrac{4\pi^2}{GM}$. $M=\dfrac{4\pi^2}{(6.67\times10^{-11})(1.0\times10^{-15})}=%s$ kg. B: $4\pi^2$ omitted; C: $2\pi$ used; D: wrong power of ten in the slope ($10^{-14}$).' % sci(M),
    **fz(fig)))

# P-MC7 難：兩條 T²–r³ 直線比較行星質量
fig = graph(5, 5, 1, 1, r'$r^3$', r'$T^2$', lines=[((0, 0), (3.5, 4.2)), ((0, 0), (5, 3.0))], labels=[(3.1, 4.3, 'X'), (4.5, 3.25, 'Y')], xfmt='', yfmt='')
Q.append(mc(T, 3,
    r'行星 X 和 Y 各有多顆衛星。下圖顯示兩個行星的衛星的 $T^2$ 對 $r^3$ 線圖（兩軸的標度對兩條線相同），$T$ 為衛星周期，$r$ 為軌道半徑。X 的直線斜率是 Y 的 2 倍。X 的質量與 Y 的質量之比 $M_X:M_Y$ 是多少？',
    r'Planets X and Y each have several moons. The figure shows the graphs of $T^2$ against $r^3$ for the moons of the two planets (the same scales apply to both lines), where $T$ is the period and $r$ the orbital radius of a moon. The slope of the line for X is twice that for Y. What is the ratio $M_X:M_Y$ of the masses of X and Y?',
    '1 : 2', ['2 : 1', '1 : 4', r'1 : $\sqrt2$'], 'D',
    r'$T^2=\dfrac{4\pi^2}{GM}r^3$：斜率 $=\dfrac{4\pi^2}{GM}\propto\dfrac{1}{M}$。X 的斜率是 Y 的 2 倍，所以 $M_X$ 是 $M_Y$ 的一半。A：誤以為斜率 $\propto M$；B：誤以為斜率 $\propto\dfrac{1}{\sqrt{M}}$；C：誤以為斜率 $\propto\dfrac{1}{M^2}$。',
    r'$T^2=\dfrac{4\pi^2}{GM}r^3$: slope $=\dfrac{4\pi^2}{GM}\propto\dfrac{1}{M}$. The slope for X is twice that for Y, so $M_X$ is half of $M_Y$. A: slope wrongly taken $\propto M$; B: slope wrongly taken $\propto\dfrac{1}{\sqrt{M}}$; C: slope wrongly taken $\propto\dfrac{1}{M^2}$.',
    **fz(fig)))

# P-MC8 中：由重量求質量比
WE, WP, kR = 686.0, 260.0, 0.53
kM = WP / WE * kR ** 2
Q.append(mc(T, 2,
    r'一名太空人在地面所受的重量為 686 N，在行星 Z 表面所受的重量為 260 N。Z 的半徑是地球半徑的 0.53 倍。Z 的質量是地球質量的多少倍？',
    r'The weight of an astronaut is 686 N on the Earth’s surface and 260 N on the surface of planet Z. The radius of Z is 0.53 times that of the Earth. How many times the mass of the Earth is the mass of Z?',
    sf(kM, 3), [sf(WP / WE * kR, 3), sf(WP / WE / kR, 3), sf(WP / WE / kR ** 2, 3)], 'B',
    r'$g\propto\dfrac{M}{R^2}$ ⇒ $\dfrac{M_Z}{M_E}=\dfrac{g_Z}{g_E}\times\left(\dfrac{R_Z}{R_E}\right)^2=\dfrac{260}{686}\times0.53^2=%s$。A：半徑沒有平方；C、D：把半徑比除去而不是乘上。' % sf(kM, 3),
    r'$g\propto\dfrac{M}{R^2}$ ⇒ $\dfrac{M_Z}{M_E}=\dfrac{g_Z}{g_E}\times\left(\dfrac{R_Z}{R_E}\right)^2=\dfrac{260}{686}\times0.53^2=%s$. A: radius not squared; C, D: divided by the radius ratio instead of multiplying.' % sf(kM, 3)))

# P-MC9 中：g–r 曲線求行星質量
Rp, gs = 3.0e6, 6.0
M = gs * Rp ** 2 / G
fig = graph(6, 4, 2, 2, r'$r$ / $10^{6}$ m', r'$g$ / N kg$^{-1}$', curves=[curve(lambda x: gs * 3.0 ** 2 / x ** 2, 3.0, 12.0)],
            marks=[(3.0, 6.0, '', 'right', True)])
Q.append(mc(T, 2,
    r'下圖顯示行星 P 的引力場強度 $g$ 隨與 P 中心的距離 $r$ 的變化，曲線由 P 的表面開始。P 的質量是多少？%s' % G_Z,
    r'The figure shows how the gravitational field strength $g$ of planet P varies with the distance $r$ from the centre of P. The curve starts at the surface of P. What is the mass of P? %s' % G_E,
    S(M) + ' kg', [S(gs * Rp / G) + ' kg', S(gs * (2 * Rp) ** 2 / G) + ' kg', S(gs * 3.0 ** 2 / G) + ' kg'], 'C',
    r'由圖：表面 $R=3.0\times10^{6}$ m，$g=6.0$ N kg$^{-1}$。$M=\dfrac{gR^2}{G}=\dfrac{(6.0)(3.0\times10^{6})^2}{6.67\times10^{-11}}=%s$ kg。A：$R$ 沒有平方；B：誤用直徑；D：漏了 $10^{6}$。' % sci(M),
    r'From the graph: at the surface $R=3.0\times10^{6}$ m and $g=6.0$ N kg$^{-1}$. $M=\dfrac{gR^2}{G}=\dfrac{(6.0)(3.0\times10^{6})^2}{6.67\times10^{-11}}=%s$ kg. A: $R$ not squared; B: diameter used; D: factor $10^{6}$ omitted.' % sci(M),
    **fz(fig)))

# P-MC10 難：兩條 g–r 曲線
fig = graph(6, 5, 2, 2, r'$r$ / $10^{6}$ m', r'$g$ / N kg$^{-1}$',
            curves=[curve(lambda x: 8.0 * 2.0 ** 2 / x ** 2, 2.0, 12.0), curve(lambda x: 4.0 * 4.0 ** 2 / x ** 2, 4.0, 12.0)],
            marks=[(2.0, 8.0, 'P', 'right'), (4.0, 4.0, 'Q', 'above right')])
Q.append(mc(T, 3,
    r'下圖顯示行星 P 和 Q 的引力場強度 $g$ 隨與行星中心的距離 $r$ 的變化，每條曲線都由該行星的表面開始。下列哪些敘述是正確的？\\(1) P 表面的引力場強度比 Q 表面的大。\\(2) P 的質量比 Q 的大。\\(3) 在 $r=8.0\times10^{6}$ m 處，Q 的引力場強度是 P 的 2 倍。',
    r'The figure shows how the gravitational field strengths $g$ of planets P and Q vary with the distance $r$ from the centre of each planet. Each curve starts at the surface of the planet. Which of the following statements is/are correct?\\(1) The gravitational field strength at the surface of P is greater than that at the surface of Q.\\(2) The mass of P is greater than that of Q.\\(3) At $r=8.0\times10^{6}$ m, the gravitational field strength of Q is 2 times that of P.',
    st('13'), [st('12'), st('2'), st('123')], 'A',
    r'(1) 對：P 表面 $g=8.0$，Q 表面 $g=4.0$ N kg$^{-1}$。(2) 錯：$M=\dfrac{gR^2}{G}$，$gR^2$：P 為 $8.0\times2.0^2=32$，Q 為 $4.0\times4.0^2=64$（單位相同），Q 的質量是 P 的 2 倍。(3) 對：同一 $r$ 時 $g\propto M$，所以 Q 的 $g$ 是 P 的 2 倍。',
    r'(1) Correct: $g=8.0$ at the surface of P and $4.0$ N kg$^{-1}$ at the surface of Q. (2) Wrong: $M=\dfrac{gR^2}{G}$; $gR^2$ is $8.0\times2.0^2=32$ for P and $4.0\times4.0^2=64$ for Q (same units), so Q has twice the mass of P. (3) Correct: at the same $r$, $g\propto M$, so $g$ of Q is twice that of P.',
    **fz(fig)))

# P-MC11 中：由 g 與 R 求平均密度
gm, Rm = 5.20, 4.10e6  # （原為火星 3.71、3.39e6，與 B10-b6 重複，改為行星 P）
rho = 3 * gm / (4 * math.pi * G * Rm)
Mm = gm * Rm ** 2 / G
Q.append(mc(T, 2,
    r'行星 P 表面的重力加速度為 5.20 m s$^{-2}$，P 的半徑為 $4.10\times10^{6}$ m。P 的平均密度約是多少？（球的體積 $=\dfrac43\pi r^3$）%s' % G_Z,
    r'The acceleration due to gravity on the surface of planet P is 5.20 m s$^{-2}$ and the radius of P is $4.10\times10^{6}$ m. What is the approximate mean density of P? (Volume of a sphere $=\dfrac43\pi r^3$) %s' % G_E,
    S(rho) + r' kg m$^{-3}$', [S(Mm / Rm ** 3) + r' kg m$^{-3}$', S(Mm / (4 * math.pi * Rm ** 3)) + r' kg m$^{-3}$', S(Mm / (4 / 3 * math.pi * (2 * Rm) ** 3)) + r' kg m$^{-3}$'], 'D',
    r'$M=\dfrac{gR^2}{G}=%s$ kg；$\rho=\dfrac{M}{\frac43\pi R^3}=%s$ kg m$^{-3}$（即 $\rho=\dfrac{3g}{4\pi GR}$）。A：體積誤用 $R^3$；B：體積漏了 $\dfrac13$；C：體積用了直徑。' % (sci(Mm), sci(rho)),
    r'$M=\dfrac{gR^2}{G}=%s$ kg; $\rho=\dfrac{M}{\frac43\pi R^3}=%s$ kg m$^{-3}$ (i.e. $\rho=\dfrac{3g}{4\pi GR}$). A: volume taken as $R^3$; B: the $\dfrac13$ in the volume omitted; C: diameter used in the volume.' % (sci(Mm), sci(rho))))

# P-MC12 中：火星低軌道速率
vE0 = 7.91
kM, kR = 0.11, 0.53
vX = vE0 * math.sqrt(kM / kR)
Q.append(mc(T, 2,
    r'剛好高於地面的衛星繞地球運行的速率為 7.91 km s$^{-1}$。火星的質量是地球的 0.11 倍，半徑是地球的 0.53 倍。剛好高於火星表面的衛星繞火星運行的速率是多少？',
    r'A satellite moving around the Earth just above the ground has a speed of 7.91 km s$^{-1}$. The mass of Mars is 0.11 times that of the Earth and its radius is 0.53 times that of the Earth. What is the speed of a satellite moving around Mars just above its surface?',
    sf(vX, 3) + r' km s$^{-1}$', [sf(vE0 * kM / kR, 3) + r' km s$^{-1}$', sf(vE0 * math.sqrt(kR / kM), 3) + r' km s$^{-1}$', sf(vE0 * math.sqrt(kM / kR ** 2), 3) + r' km s$^{-1}$'], 'B',
    r'$v=\sqrt{\dfrac{GM}{R}}$ ⇒ $v_{Mars}=7.91\times\sqrt{\dfrac{0.11}{0.53}}=%s$ km s$^{-1}$。A：漏了開方；C：比例倒轉；D：誤用 $\sqrt{\dfrac{M}{R^2}}$。' % sf(vX, 3),
    r'$v=\sqrt{\dfrac{GM}{R}}$ ⇒ $v_{Mars}=7.91\times\sqrt{\dfrac{0.11}{0.53}}=%s$ km s$^{-1}$. A: square root omitted; C: ratio inverted; D: $\sqrt{\dfrac{M}{R^2}}$ wrongly used.' % sf(vX, 3)))

# P-MC13 中：低軌道周期
T0 = 84.5
Q.append(mc(T, 2,
    r'剛好高於地面的衛星繞地球運行的周期約為 84.5 分鐘。行星 W 的質量是地球的 8 倍，半徑是地球的 2 倍。剛好高於 W 表面的衛星繞 W 運行的周期約是多少？',
    r'A satellite moving around the Earth just above the ground has a period of about 84.5 minutes. The mass of planet W is 8 times that of the Earth and its radius is 2 times that of the Earth. What is the approximate period of a satellite moving around W just above its surface?',
    sf(T0, 3) + ' min', [sf(T0 / 2, 3) + ' min', sf(T0 * 2, 3) + ' min', sf(T0 * 2 ** 1.5, 3) + ' min'], 'C',
    r'$T=2\pi\sqrt{\dfrac{R^3}{GM}}\propto\sqrt{\dfrac{R^3}{M}}=\sqrt{\dfrac{2^3}{8}}=1$，所以周期不變，約 84.5 min。A：誤用 $\sqrt{\dfrac{R}{M}}$（半徑沒有立方）；B：誤以為 $T\propto R$；D：漏了質量的改變。',
    r'$T=2\pi\sqrt{\dfrac{R^3}{GM}}\propto\sqrt{\dfrac{R^3}{M}}=\sqrt{\dfrac{2^3}{8}}=1$, so the period is unchanged, about 84.5 min. A: $\sqrt{\dfrac{R}{M}}$ wrongly used (radius not cubed); B: $T\propto R$ wrongly assumed; D: change in mass ignored.'))

# P-MC14 中：兩行星衛星比較質量
k = 3 ** 3 / 2 ** 2
Q.append(mc(T, 2,
    r'衛星 A 在半徑 $r$ 的圓形軌道上繞行星 X 運行，周期為 $T$。衛星 B 在半徑 $3r$ 的圓形軌道上繞行星 Y 運行，周期為 $2T$。Y 的質量是 X 的多少倍？',
    r'Moon A moves around planet X in a circular orbit of radius $r$ with period $T$. Moon B moves around planet Y in a circular orbit of radius $3r$ with period $2T$. How many times the mass of X is the mass of Y?',
    sf(k, 3), [sf(3 / 2, 3), sf(3 ** 3 / 2, 3), sf(3 ** 2 / 2 ** 2, 3)], 'D',
    r'$M=\dfrac{4\pi^2r^3}{GT^2}\propto\dfrac{r^3}{T^2}$：$\dfrac{M_Y}{M_X}=\dfrac{3^3}{2^2}=%s$。A：沒有立方及平方；B：周期沒有平方；C：半徑只平方。' % sf(k, 3),
    r'$M=\dfrac{4\pi^2r^3}{GT^2}\propto\dfrac{r^3}{T^2}$: $\dfrac{M_Y}{M_X}=\dfrac{3^3}{2^2}=%s$. A: no cube or square; B: period not squared; C: radius only squared.' % sf(k, 3)))

# P-MC15 中：地球上空某高度的 g 等於另一行星表面的 g
gX = 3.72
kr = math.sqrt(g0 / gX)
h = (kr - 1) * RE
Q.append(mc(T, 2,
    r'行星 X 表面的重力加速度為 3.72 m s$^{-2}$。在地面上空多高處，地球的引力場強度等於 3.72 N kg$^{-1}$？（地面 $g=9.81$ N kg$^{-1}$，地球半徑 $=6.37\times10^{6}$ m）',
    r'The acceleration due to gravity on the surface of planet X is 3.72 m s$^{-2}$. At what height above the ground is the gravitational field strength of the Earth equal to 3.72 N kg$^{-1}$? ($g=9.81$ N kg$^{-1}$ on the ground; radius of the Earth $=6.37\times10^{6}$ m)',
    S(h) + ' m', [S(kr * RE) + ' m', S((g0 / gX - 1) * RE) + ' m', S((g0 / gX) * RE) + ' m'], 'A',
    r'$\dfrac{g}{g_0}=\left(\dfrac{R}{r}\right)^2$ ⇒ $r=R\sqrt{\dfrac{9.81}{3.72}}=%sR$；高度 $=%sR=%s$ m。B：沒有減去地球半徑；C：漏了開方；D：漏了開方，又沒有減去地球半徑。' % (sf(kr, 3), sf(kr - 1, 3), sci(h)),
    r'$\dfrac{g}{g_0}=\left(\dfrac{R}{r}\right)^2$ ⇒ $r=R\sqrt{\dfrac{9.81}{3.72}}=%sR$; height $=%sR=%s$ m. B: radius of the Earth not subtracted; C: square root omitted; D: square root omitted and the radius of the Earth not subtracted.' % (sf(kr, 3), sf(kr - 1, 3), sci(h))))

# P-MC16 難：由遠方衛星求行星表面 g
Rp = 6.0e7
r = 20 * Rp
Tp = 14.0 * DAY
M = Mfrom(r, Tp)
gsurf = G * M / Rp ** 2
ga = G * M / r ** 2
Q.append(mc(T, 3,
    r'行星 Q 的半徑為 $6.0\times10^{7}$ m。Q 的一顆衛星在半徑為 Q 半徑 20 倍的圓形軌道上運行，周期為 14.0 日。Q 表面的重力加速度是多少？',
    r'The radius of planet Q is $6.0\times10^{7}$ m. A moon of Q moves in a circular orbit whose radius is 20 times the radius of Q, with a period of 14.0 days. What is the acceleration due to gravity on the surface of Q?',
    sf(gsurf, 3) + r' m s$^{-2}$', [sf(ga, 3) + r' m s$^{-2}$', sf(gsurf / 20, 3) + r' m s$^{-2}$', sf(gsurf * 20, 3) + r' m s$^{-2}$'], 'B',
    r'$GM=\dfrac{4\pi^2r^3}{T^2}$，$r=1.2\times10^{9}$ m，$T=14.0\times86400$ s，$GM=%s$ m$^3$ s$^{-2}$。$g=\dfrac{GM}{R^2}=\dfrac{%s}{(6.0\times10^{7})^2}=%s$ m s$^{-2}$（不需要 $G$ 的數值）。A：這是衛星軌道上的 $g$；C：誤以為 $g\propto\dfrac1r$；D：比例方向錯。' % (sci(G * M), sci(G * M), sf(gsurf, 3)),
    r'$GM=\dfrac{4\pi^2r^3}{T^2}$ with $r=1.2\times10^{9}$ m and $T=14.0\times86400$ s gives $GM=%s$ m$^3$ s$^{-2}$. $g=\dfrac{GM}{R^2}=\dfrac{%s}{(6.0\times10^{7})^2}=%s$ m s$^{-2}$ (the value of $G$ is not needed). A: this is $g$ at the moon’s orbit; C: $g\propto\dfrac1r$ wrongly assumed; D: wrong direction.' % (sci(G * M), sci(G * M), sf(gsurf, 3))))

# ---------------- planet SQ ----------------
# P-SQ1 易：三個行星的表面 g
pl = [('X', 0.8, 0.9), ('Y', 3.0, 1.6), ('Z', 0.25, 0.6)]
gs_ = {n: g0 * a / b ** 2 for n, a, b in pl}
fig_z = table([(r'行星', ['X', 'Y', 'Z']), (r'質量（地球 $=1$）', ['0.80', '3.0', '0.25']), (r'半徑（地球 $=1$）', ['0.90', '1.6', '0.60'])], hw=3.2, cw=1.4)
fig_e = table([(r'planet', ['X', 'Y', 'Z']), (r'mass (Earth $=1$)', ['0.80', '3.0', '0.25']), (r'radius (Earth $=1$)', ['0.90', '1.6', '0.60'])], hw=3.2, cw=1.4)
Q.append(sq(T, 1,
    r'下表列出三個行星的質量和半徑（以地球的數值為 1）。地球表面 $g=9.81$ N kg$^{-1}$。',
    r'The table lists the masses and radii of three planets (taking the values for the Earth as 1). $g=9.81$ N kg$^{-1}$ on the Earth’s surface.',
    [P(3, 4, r'求每個行星表面的引力場強度。', r'Find the gravitational field strength at the surface of each planet.',
       r'$g\propto\dfrac{M}{R^2}$ \quad 1M\\X：$9.81\times\dfrac{0.80}{0.90^2}=%s$；Y：$9.81\times\dfrac{3.0}{1.6^2}=%s$ \quad 1A\\Z：$9.81\times\dfrac{0.25}{0.60^2}=%s$（單位 N kg$^{-1}$） \quad 1A' % (sf(gs_['X'], 3), sf(gs_['Y'], 3), sf(gs_['Z'], 3)),
       r'$g\propto\dfrac{M}{R^2}$ \quad 1M\\X: $9.81\times\dfrac{0.80}{0.90^2}=%s$; Y: $9.81\times\dfrac{3.0}{1.6^2}=%s$ \quad 1A\\Z: $9.81\times\dfrac{0.25}{0.60^2}=%s$ (unit N kg$^{-1}$) \quad 1A' % (sf(gs_['X'], 3), sf(gs_['Y'], 3), sf(gs_['Z'], 3)), '1M+1A+1A'),
     P(1, 2, r'一部 50 kg 的探測器在哪一個行星表面所受的重量最大？求這個重量。', r'On which planet’s surface does a 50 kg probe have the largest weight? Find this weight.',
       r'Y：$50\times%s=%s$ N \quad 1A' % (sf(gs_['Y'], 3), sf(50 * float(sf(gs_['Y'], 3)), 3)), r'Y: $50\times%s=%s$ N \quad 1A' % (sf(gs_['Y'], 3), sf(50 * float(sf(gs_['Y'], 3)), 3)), '1A'),
     P(1, 2, r'一名學生說：「行星的半徑越大，表面的引力場強度就越小。」用表中的數據評論這說法。', r'A student says, ‘The larger the radius of a planet, the smaller the gravitational field strength at its surface.’ Comment on this statement using the data in the table.',
       r'說法不一定正確：Y 的半徑最大，但表面 $g$ 也最大，因為 $g$ 還取決於質量（$g\propto\dfrac{M}{R^2}$）。 \quad 1',
       r'Not necessarily true: Y has the largest radius but also the largest surface $g$, because $g$ also depends on the mass ($g\propto\dfrac{M}{R^2}$). \quad 1', '1')],
    fig_zh=fig_z, fig_en=fig_e))

# P-SQ2 易：衛星 K 繞行星 Z
r, Td = 5.3e8, 2.5
Tp = Td * DAY
v = 2 * math.pi * r / Tp
vr = float(sf(v, 3))
M = vr ** 2 * r / G
fz_ = orbit(r'行星 Z', [(2.0, 35, 'K')], Rp=0.6, rlabs=[(0, -40, r'$5.3\times10^{8}$ m')])
fe_ = orbit(r'planet Z', [(2.0, 35, 'K')], Rp=0.6, rlabs=[(0, -40, r'$5.3\times10^{8}$ m')])
Q.append(sq(T, 1,
    r'衛星 K 在半徑 $5.3\times10^{8}$ m 的圓形軌道上繞行星 Z 運行，周期為 2.5 日（見圖，不按比例）。%s' % G_Z,
    r'Moon K moves around planet Z in a circular orbit of radius $5.3\times10^{8}$ m with a period of 2.5 days (see the figure, not to scale). %s' % G_E,
    [P(2, 3, r'求 K 的速率。', r'Find the speed of K.',
       r'$T=2.5\times86400=%s$ s \quad 1M\\$v=\dfrac{2\pi r}{T}=%s$ m s$^{-1}$ \quad 1A' % (sf(Tp, 3), sci(v)),
       r'$T=2.5\times86400=%s$ s \quad 1M\\$v=\dfrac{2\pi r}{T}=%s$ m s$^{-1}$ \quad 1A' % (sf(Tp, 3), sci(v)), '1M+1A'),
     P(2, 3, r'求 Z 的質量。', r'Find the mass of Z.',
       r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ ⇒ $M=\dfrac{v^2r}{G}$ \quad 1M\\$M=\dfrac{(%s)^2(5.3\times10^{8})}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sci(v), sci(M)),
       r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ ⇒ $M=\dfrac{v^2r}{G}$ \quad 1M\\$M=\dfrac{(%s)^2(5.3\times10^{8})}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sci(v), sci(M)), '1M+1A'),
     P(1, 2, r'為何計算 Z 的質量時不需要知道 K 的質量？', r'Why is the mass of K not needed in finding the mass of Z?',
       r'K 的質量 $m$ 在方程兩邊消去。 \quad 1', r'The mass $m$ of K cancels on both sides of the equation. \quad 1', '1')],
    fig_zh=fz_, fig_en=fe_))

# P-SQ3 中：在行星上落錘求 g 及行星質量
hh, tt, Rp = 1.5, 0.90, 2.44e6
gp = 2 * hh / tt ** 2
gpr = float(sf(gp, 3))
M = gpr * Rp ** 2 / G
Q.append(sq(T, 2,
    r'一名太空人在某行星表面把一個錘子由 1.5 m 高處靜止釋放，錘子經 0.90 s 落到地面。該行星沒有大氣層，半徑為 $2.44\times10^{6}$ m。%s' % G_Z,
    r'An astronaut on the surface of a planet releases a hammer from rest at a height of 1.5 m. It reaches the ground after 0.90 s. The planet has no atmosphere and its radius is $2.44\times10^{6}$ m. %s' % G_E,
    [P(2, 3, r'求行星表面的重力加速度。', r'Find the acceleration due to gravity on the surface of the planet.',
       r'$s=\dfrac12gt^2$ ⇒ $1.5=\dfrac12g(0.90)^2$ \quad 1M\\$g=%s$ m s$^{-2}$ \quad 1A' % sf(gp, 3),
       r'$s=\dfrac12gt^2$ ⇒ $1.5=\dfrac12g(0.90)^2$ \quad 1M\\$g=%s$ m s$^{-2}$ \quad 1A' % sf(gp, 3), '1M+1A'),
     P(2, 3, r'求行星的質量。', r'Find the mass of the planet.',
       r'$g=\dfrac{GM}{R^2}$ ⇒ $M=\dfrac{gR^2}{G}=\dfrac{(%s)(2.44\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(gp, 3), sci(M)),
       r'$g=\dfrac{GM}{R^2}$ ⇒ $M=\dfrac{gR^2}{G}=\dfrac{(%s)(2.44\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(gp, 3), sci(M)), '1M+1A'),
     P(1, 2, r'為何「行星沒有大氣層」這項資料是重要的？', r'Why is it important that the planet has no atmosphere?',
       r'沒有空氣阻力，錘子只受引力，作勻加速運動，加速度等於 $g$。 \quad 1', r'There is no air resistance, so the hammer is acted on by gravity only and falls with uniform acceleration equal to $g$. \quad 1', '1')]))

# P-SQ4 易：地球與月球比較
gE, gMn = 9.81, 1.62
hj = 0.50
hM = hj * gE / gMn
Q.append(sq(T, 1,
    r'地球表面的重力加速度為 9.81 m s$^{-2}$，月球表面的重力加速度為 1.62 m s$^{-2}$。',
    r'The acceleration due to gravity is 9.81 m s$^{-2}$ on the Earth’s surface and 1.62 m s$^{-2}$ on the Moon’s surface.',
    [P(1, 2, r'求一個 2.0 kg 物體在地球表面和月球表面所受的重量。', r'Find the weights of a 2.0 kg object on the surface of the Earth and on the surface of the Moon.',
       r'地球：$%s$ N；月球：$%s$ N \quad 1A' % (sf(2 * gE, 3), sf(2 * gMn, 3)), r'Earth: $%s$ N; Moon: $%s$ N \quad 1A' % (sf(2 * gE, 3), sf(2 * gMn, 3)), '1A'),
     P(2, 3, r'一名學生在地面垂直向上跳，最多升高 0.50 m。若他在月球表面以相同的起跳速率垂直向上跳，最多升高多少？', r'A student jumping vertically on the Earth rises at most 0.50 m. If he jumps vertically on the Moon’s surface with the same take-off speed, how high will he rise at most?',
       r'$v^2=2gh$，$v$ 相同 ⇒ $h\propto\dfrac{1}{g}$ \quad 1M\\$h=0.50\times\dfrac{9.81}{1.62}=%s$ m \quad 1A' % sf(hM, 3),
       r'$v^2=2gh$ with the same $v$ ⇒ $h\propto\dfrac{1}{g}$ \quad 1M\\$h=0.50\times\dfrac{9.81}{1.62}=%s$ m \quad 1A' % sf(hM, 3), '1M+1A'),
     P(1, 2, r'學生在月球上的質量與在地球上的比較是怎樣？', r'How does the student’s mass on the Moon compare with that on the Earth?',
       r'相同；質量不隨位置改變，只有重量改變。 \quad 1', r'The same; mass does not depend on location, only the weight changes. \quad 1', '1')]))

# P-SQ5 中：T²–r³ 圖
kk = 6.0e-15
M = 4 * math.pi ** 2 / (G * kk)
xs = [0.5, 1.2, 2.0, 3.1]
pts = [(x, kk * x * 1e24 / 1e9) for x in xs]
Tn = 5.0 * DAY
rn = (Tn ** 2 / kk) ** (1 / 3)
fig = graph(8, 5, 0.5, 4, r'$r^3$ / $10^{24}$ m$^3$', r'$T^2$ / $10^{9}$ s$^2$', lines=[((0, 0), (3.3, 19.8))], pts=pts, xevery=2)
Q.append(sq(T, 2,
    r'天文學家量度了行星 U 的四顆衛星的軌道半徑 $r$ 和周期 $T$，並繪出下圖的 $T^2$ 對 $r^3$ 線圖。%s' % G_Z,
    r'Astronomers measured the orbital radii $r$ and periods $T$ of four moons of planet U and plotted the graph of $T^2$ against $r^3$ shown below. %s' % G_E,
    [P(1, 2, r'線圖顯示 $T^2$ 與 $r^3$ 有甚麼關係？', r'What relationship between $T^2$ and $r^3$ does the graph show?',
       r'線圖是通過原點的直線，所以 $T^2\propto r^3$。 \quad 1', r'The graph is a straight line through the origin, so $T^2\propto r^3$. \quad 1', '1'),
     P(2, 3, r'求線圖的斜率。', r'Find the slope of the graph.',
       r'例如用 $(3.0\times10^{24},\ 18\times10^{9})$：斜率 $=\dfrac{18\times10^{9}}{3.0\times10^{24}}$ \quad 1M\\$=6.0\times10^{-15}$ s$^2$ m$^{-3}$ \quad 1A',
       r'e.g. using $(3.0\times10^{24},\ 18\times10^{9})$: slope $=\dfrac{18\times10^{9}}{3.0\times10^{24}}$ \quad 1M\\$=6.0\times10^{-15}$ s$^2$ m$^{-3}$ \quad 1A', '1M+1A'),
     P(2, 3, r'求 U 的質量。', r'Find the mass of U.',
       r'斜率 $=\dfrac{4\pi^2}{GM}$ \quad 1M\\$M=\dfrac{4\pi^2}{(6.67\times10^{-11})(6.0\times10^{-15})}=%s$ kg \quad 1A' % sci(M),
       r'Slope $=\dfrac{4\pi^2}{GM}$ \quad 1M\\$M=\dfrac{4\pi^2}{(6.67\times10^{-11})(6.0\times10^{-15})}=%s$ kg \quad 1A' % sci(M), '1M+1A'),
     P(2, 3, r'天文學家發現 U 的另一顆衛星，周期為 5.0 日。求它的軌道半徑。', r'Astronomers discover another moon of U with a period of 5.0 days. Find its orbital radius.',
       r'$r^3=\dfrac{T^2}{6.0\times10^{-15}}=\dfrac{(5.0\times86400)^2}{6.0\times10^{-15}}=%s$ m$^3$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(rn ** 3), sci(rn)),
       r'$r^3=\dfrac{T^2}{6.0\times10^{-15}}=\dfrac{(5.0\times86400)^2}{6.0\times10^{-15}}=%s$ m$^3$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(rn ** 3), sci(rn)), '1M+1A')],
    **fz(fig)))

# P-SQ6 中：g–r 圖
Rp, gs = 4.0e6, 5.0
M = gs * Rp ** 2 / G
g9 = gs * (4.0 / 12.0) ** 2
vlow = math.sqrt(gs * Rp)
fig = graph(8, 6, 2, 1, r'$r$ / $10^{6}$ m', r'$g$ / N kg$^{-1}$', curves=[curve(lambda x: gs * 4.0 ** 2 / x ** 2, 4.0, 16.0)],
            marks=[(4.0, 5.0, '', 'right', True)])
Q.append(sq(T, 2,
    r'下圖顯示行星 V 的引力場強度 $g$ 隨與 V 中心的距離 $r$ 的變化，曲線由 V 的表面開始。%s' % G_Z,
    r'The figure shows how the gravitational field strength $g$ of planet V varies with the distance $r$ from the centre of V. The curve starts at the surface of V. %s' % G_E,
    [P(1, 2, r'由線圖寫出 V 的半徑及 V 表面的引力場強度。', r'From the graph, state the radius of V and the gravitational field strength at its surface.',
       r'$R=4.0\times10^{6}$ m，$g=5.0$ N kg$^{-1}$ \quad 1A', r'$R=4.0\times10^{6}$ m, $g=5.0$ N kg$^{-1}$ \quad 1A', '1A'),
     P(2, 3, r'求 V 的質量。', r'Find the mass of V.',
       r'$M=\dfrac{gR^2}{G}=\dfrac{(5.0)(4.0\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M),
       r'$M=\dfrac{gR^2}{G}=\dfrac{(5.0)(4.0\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M), '1M+1A'),
     P(1, 2, r'不用 $G$，求在 $r=1.2\times10^{7}$ m 處的引力場強度。', r'Without using $G$, find the gravitational field strength at $r=1.2\times10^{7}$ m.',
       r'$g=5.0\times\left(\dfrac{4.0}{12}\right)^2=%s$ N kg$^{-1}$ \quad 1A' % sf(g9, 3), r'$g=5.0\times\left(\dfrac{4.0}{12}\right)^2=%s$ N kg$^{-1}$ \quad 1A' % sf(g9, 3), '1A'),
     P(2, 3, r'求在剛好高於 V 表面的圓形軌道上運行的衛星的速率。', r'Find the speed of a satellite in a circular orbit just above the surface of V.',
       r'$mg=\dfrac{mv^2}{R}$ \quad 1M\\$v=\sqrt{gR}=\sqrt{(5.0)(4.0\times10^{6})}=%s$ m s$^{-1}$ \quad 1A' % sci(vlow),
       r'$mg=\dfrac{mv^2}{R}$ \quad 1M\\$v=\sqrt{gR}=\sqrt{(5.0)(4.0\times10^{6})}=%s$ m s$^{-1}$ \quad 1A' % sci(vlow), '1M+1A')],
    **fz(fig)))

# P-SQ7 中：同質量、不同半徑的兩個行星
Mp = 6.0e24
RA, RB = 6.0e6, 1.2e7
gA, gB = G * Mp / RA ** 2, G * Mp / RB ** 2
vA, vB = math.sqrt(G * Mp / RA), math.sqrt(G * Mp / RB)
fig_z = table([(r'行星', ['A', 'B']), (r'質量 / kg', [r'$6.0\times10^{24}$', r'$6.0\times10^{24}$']), (r'半徑 / m', [r'$6.0\times10^{6}$', r'$1.2\times10^{7}$'])], hw=2.2, cw=2.2)
fig_e = table([(r'planet', ['A', 'B']), (r'mass / kg', [r'$6.0\times10^{24}$', r'$6.0\times10^{24}$']), (r'radius / m', [r'$6.0\times10^{6}$', r'$1.2\times10^{7}$'])], hw=2.2, cw=2.2)
Q.append(sq(T, 2,
    r'下表列出行星 A 和 B 的質量和半徑。%s' % G_Z,
    r'The table lists the masses and radii of planets A and B. %s' % G_E,
    [P(2, 3, r'求 A 和 B 表面的重力加速度。', r'Find the acceleration due to gravity on the surfaces of A and B.',
       r'$g_A=\dfrac{(6.67\times10^{-11})(6.0\times10^{24})}{(6.0\times10^{6})^2}=%s$ m s$^{-2}$ \quad 1A\\$g_B=\dfrac{g_A}{4}=%s$ m s$^{-2}$ \quad 1A' % (sf(gA, 3), sf(gA / 4, 3)),
       r'$g_A=\dfrac{(6.67\times10^{-11})(6.0\times10^{24})}{(6.0\times10^{6})^2}=%s$ m s$^{-2}$ \quad 1A\\$g_B=\dfrac{g_A}{4}=%s$ m s$^{-2}$ \quad 1A' % (sf(gA, 3), sf(gA / 4, 3)), '1A+1A'),
     P(2, 3, r'求剛好高於 A 表面和剛好高於 B 表面運行的衛星的速率。', r'Find the speeds of satellites orbiting just above the surface of A and just above the surface of B.',
       r'$v=\sqrt{\dfrac{GM}{R}}$：$v_A=%s$ m s$^{-1}$ \quad 1A\\$v_B=\dfrac{v_A}{\sqrt2}=%s$ m s$^{-1}$ \quad 1A' % (sci(vA), sci(vB)),
       r'$v=\sqrt{\dfrac{GM}{R}}$: $v_A=%s$ m s$^{-1}$ \quad 1A\\$v_B=\dfrac{v_A}{\sqrt2}=%s$ m s$^{-1}$ \quad 1A' % (sci(vA), sci(vB)), '1A+1A'),
     P(2, 3, r'不用 $G$，求這兩顆衛星的周期之比 $T_B:T_A$。', r'Without using $G$, find the ratio $T_B:T_A$ of the periods of the two satellites.',
       r'$T=\dfrac{2\pi R}{v}\propto\dfrac{R}{v}$ \quad 1M\\$\dfrac{T_B}{T_A}=2\times\sqrt2=%s$，即 $%s:1$ \quad 1A' % (sf(2 ** 1.5, 3), sf(2 ** 1.5, 3)),
       r'$T=\dfrac{2\pi R}{v}\propto\dfrac{R}{v}$ \quad 1M\\$\dfrac{T_B}{T_A}=2\times\sqrt2=%s$, i.e. $%s:1$ \quad 1A' % (sf(2 ** 1.5, 3), sf(2 ** 1.5, 3)), '1M+1A')],
    fig_zh=fig_z, fig_en=fig_e))

# P-SQ8 中：同一軌道半徑繞地球及繞火星
r = 8.5e6  # （原為 8.0e6，與本檔 S-MC3 數據相同，改數據）
MMars = 6.42e23
vE_ = vorb(r)
kM = MMars / ME
vMr = vE_ * math.sqrt(kM)
kT = 1 / math.sqrt(kM)
Q.append(sq(T, 2,
    r'衛星 P 在半徑 $8.5\times10^{6}$ m 的圓形軌道上繞地球運行，探測器 Q 在半徑同樣是 $8.5\times10^{6}$ m 的圓形軌道上繞火星運行。火星的質量為 $6.42\times10^{23}$ kg。%s' % GM_Z,
    r'Satellite P moves around the Earth in a circular orbit of radius $8.5\times10^{6}$ m, and probe Q moves around Mars in a circular orbit of the same radius, $8.5\times10^{6}$ m. The mass of Mars is $6.42\times10^{23}$ kg. %s' % GM_E,
    [P(1, 2, r'求 P 的速率。', r'Find the speed of P.',
       r'$v_P=\sqrt{\dfrac{GM_E}{r}}=%s$ m s$^{-1}$ \quad 1A' % sci(vE_), r'$v_P=\sqrt{\dfrac{GM_E}{r}}=%s$ m s$^{-1}$ \quad 1A' % sci(vE_), '1A'),
     P(2, 3, r'用比例法求 Q 的速率。', r'Use a ratio method to find the speed of Q.',
       r'$v\propto\sqrt{M}$（$r$ 相同） \quad 1M\\$v_Q=%s\times\sqrt{\dfrac{6.42\times10^{23}}{5.97\times10^{24}}}=%s$ m s$^{-1}$ \quad 1A' % (sci(vE_), sci(vMr)),
       r'$v\propto\sqrt{M}$ (same $r$) \quad 1M\\$v_Q=%s\times\sqrt{\dfrac{6.42\times10^{23}}{5.97\times10^{24}}}=%s$ m s$^{-1}$ \quad 1A' % (sci(vE_), sci(vMr)), '1M+1A'),
     P(2, 3, r'Q 的周期是 P 的周期的多少倍？', r'How many times the period of P is the period of Q?',
       r'$T=\dfrac{2\pi r}{v}$，$r$ 相同 ⇒ $\dfrac{T_Q}{T_P}=\dfrac{v_P}{v_Q}$ \quad 1M\\$=%s$ \quad 1A' % sf(kT, 3),
       r'$T=\dfrac{2\pi r}{v}$ with the same $r$ ⇒ $\dfrac{T_Q}{T_P}=\dfrac{v_P}{v_Q}$ \quad 1M\\$=%s$ \quad 1A' % sf(kT, 3), '1M+1A')]))

# P-SQ9 難：由衛星求行星表面 g 及低軌道速率
Rp, r, Td = 2.5e7, 3.5e8, 5.9
Tp = Td * DAY
M = Mfrom(r, Tp)
Mr = float(sci(M).split('\\')[0]) * 10 ** int(sci(M).split('{')[1].rstrip('}'))
gs = G * Mr / Rp ** 2
gsr = float(sf(gs, 3))
vlow = math.sqrt(gsr * Rp)
fz_ = orbit(r'行星 X', [(2.1, 30, r'衛星')], Rp=0.75, rlabs=[(0, -45, r'$3.5\times10^{8}$ m')], Rlab=r'$R$')
fe_ = orbit(r'planet X', [(2.1, 30, r'moon')], Rp=0.75, rlabs=[(0, -45, r'$3.5\times10^{8}$ m')], Rlab=r'$R$')
Q.append(sq(T, 3,
    r'行星 X 的半徑 $R=2.5\times10^{7}$ m。X 的一顆衛星在半徑 $3.5\times10^{8}$ m 的圓形軌道上運行，周期為 5.9 日（見圖，不按比例）。%s' % G_Z,
    r'The radius of planet X is $R=2.5\times10^{7}$ m. A moon of X moves in a circular orbit of radius $3.5\times10^{8}$ m with a period of 5.9 days (see the figure, not to scale). %s' % G_E,
    [P(2, 3, r'求 X 的質量。', r'Find the mass of X.',
       r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$ ⇒ $M=\dfrac{4\pi^2r^3}{GT^2}$ \quad 1M\\$M=\dfrac{4\pi^2(3.5\times10^{8})^3}{(6.67\times10^{-11})(5.9\times86400)^2}=%s$ kg \quad 1A' % sci(M),
       r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$ ⇒ $M=\dfrac{4\pi^2r^3}{GT^2}$ \quad 1M\\$M=\dfrac{4\pi^2(3.5\times10^{8})^3}{(6.67\times10^{-11})(5.9\times86400)^2}=%s$ kg \quad 1A' % sci(M), '1M+1A'),
     P(1, 2, r'求 X 表面的引力場強度。', r'Find the gravitational field strength at the surface of X.',
       r'$g=\dfrac{GM}{R^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(gs, 3), r'$g=\dfrac{GM}{R^2}=%s$ N kg$^{-1}$ \quad 1A' % sf(gs, 3), '1A'),
     P(2, 3, r'一部探測器在剛好高於 X 表面的圓形軌道上運行。求它的速率，並解釋為何它比該衛星快。', r'A probe moves in a circular orbit just above the surface of X. Find its speed, and explain why it moves faster than the moon.',
       r'$v=\sqrt{gR}=\sqrt{(%s)(2.5\times10^{7})}=%s$ m s$^{-1}$ \quad 1A\\$v=\sqrt{\dfrac{GM}{r}}$，探測器的軌道半徑較小，所以速率較大。 \quad 1' % (sf(gs, 3), sci(vlow)),
       r'$v=\sqrt{gR}=\sqrt{(%s)(2.5\times10^{7})}=%s$ m s$^{-1}$ \quad 1A\\$v=\sqrt{\dfrac{GM}{r}}$: the probe has a smaller orbital radius, so a larger speed. \quad 1' % (sf(gs, 3), sci(vlow)), '1A+1')],
    fig_zh=fz_, fig_en=fe_))

# P-SQ10 難：與地球密度相同的行星
kg = 2.5
RY = kg * RE
kMY = kg ** 3
Q.append(sq(T, 3,
    r'行星 Y 的平均密度與地球相同，Y 表面的重力加速度是地面的 2.5 倍。把兩者都當作均勻球體。（球的體積 $=\dfrac43\pi r^3$，地球半徑 $=6.37\times10^{6}$ m）',
    r'Planet Y has the same mean density as the Earth, and the acceleration due to gravity on its surface is 2.5 times that on the Earth’s surface. Treat both as uniform spheres. (Volume of a sphere $=\dfrac43\pi r^3$; radius of the Earth $=6.37\times10^{6}$ m)',
    [P(2, 3, r'證明對於平均密度為 $\rho$、半徑為 $R$ 的行星，表面的重力加速度 $g=\dfrac43\pi G\rho R$。', r'Show that for a planet of mean density $\rho$ and radius $R$, the acceleration due to gravity at its surface is $g=\dfrac43\pi G\rho R$.',
       r'$M=\rho\times\dfrac43\pi R^3$ \quad 1M\\$g=\dfrac{GM}{R^2}=\dfrac{G\rho\frac43\pi R^3}{R^2}=\dfrac43\pi G\rho R$ \quad 1',
       r'$M=\rho\times\dfrac43\pi R^3$ \quad 1M\\$g=\dfrac{GM}{R^2}=\dfrac{G\rho\frac43\pi R^3}{R^2}=\dfrac43\pi G\rho R$ \quad 1', '1M+1'),
     P(1, 2, r'求 Y 的半徑。', r'Find the radius of Y.',
       r'$\rho$ 相同 ⇒ $g\propto R$：$R_Y=2.5\times6.37\times10^{6}=%s$ m \quad 1A' % sci(RY), r'Same $\rho$ ⇒ $g\propto R$: $R_Y=2.5\times6.37\times10^{6}=%s$ m \quad 1A' % sci(RY), '1A'),
     P(1, 2, r'Y 的質量是地球的多少倍？', r'How many times the mass of the Earth is the mass of Y?',
       r'$M\propto R^3$（$\rho$ 相同）：$2.5^3=%s$ 倍 \quad 1A' % sf(kMY, 3), r'$M\propto R^3$ (same $\rho$): $2.5^3=%s$ times \quad 1A' % sf(kMY, 3), '1A'),
     P(2, 3, r'一名學生說：「剛好高於 Y 表面運行的衛星，周期與剛好高於地面運行的衛星相同。」證明這說法正確。', r'A student says, ‘A satellite orbiting just above the surface of Y has the same period as one orbiting just above the Earth’s surface.’ Show that this is correct.',
       r'$T=2\pi\sqrt{\dfrac{R^3}{GM}}=2\pi\sqrt{\dfrac{R^3}{G\rho\frac43\pi R^3}}=\sqrt{\dfrac{3\pi}{G\rho}}$ \quad 1M\\$T$ 只取決於 $\rho$，兩者密度相同，所以周期相同。 \quad 1',
       r'$T=2\pi\sqrt{\dfrac{R^3}{GM}}=2\pi\sqrt{\dfrac{R^3}{G\rho\frac43\pi R^3}}=\sqrt{\dfrac{3\pi}{G\rho}}$ \quad 1M\\$T$ depends only on $\rho$, which is the same for both, so the periods are equal. \quad 1', '1M+1')]))

# ---------------- planet S ----------------
MV, RV = 2.40e25, 1.55e7  # （原為金星，與 B10-b5 分題重複，改為行星 E）
gV = G * MV / RV ** 2
Q.append(s(T, 1, 2, 3,
    r'行星 E 的質量為 $2.40\times10^{25}$ kg，半徑為 $1.55\times10^{7}$ m。求 E 表面的重力加速度。%s' % G_Z,
    r'The mass of planet E is $2.40\times10^{25}$ kg and its radius is $1.55\times10^{7}$ m. Find the acceleration due to gravity on the surface of E. %s' % G_E,
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(2.40\times10^{25})}{(1.55\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gV, 3),
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(2.40\times10^{25})}{(1.55\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gV, 3)))

r, Td = 1.9e8, 6.4
M = Mfrom(r, Td * DAY)
Q.append(s(T, 1, 2, 3,
    r'一顆衛星在半徑 $1.9\times10^{8}$ m 的圓形軌道上繞某行星運行，周期為 6.4 日。求該行星的質量。%s' % G_Z,
    r'A moon moves around a planet in a circular orbit of radius $1.9\times10^{8}$ m with a period of 6.4 days. Find the mass of the planet. %s' % G_E,
    r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.9\times10^{8})^3}{(6.67\times10^{-11})(6.4\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M),
    r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.9\times10^{8})^3}{(6.67\times10^{-11})(6.4\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M)))

Wp = 75 * g0 * 1.8 / 1.2 ** 2
Q.append(s(T, 2, 2, 3,
    r'行星 N 的質量是地球的 1.8 倍，半徑是地球的 1.2 倍。一名質量為 75 kg 的太空人在 N 表面所受的重量是多少？（地面 $g=9.81$ N kg$^{-1}$）',
    r'The mass of planet N is 1.8 times that of the Earth and its radius is 1.2 times that of the Earth. What is the weight of an astronaut of mass 75 kg on the surface of N? ($g=9.81$ N kg$^{-1}$ on the Earth’s surface)',
    r'$g_N=9.81\times\dfrac{1.8}{1.2^2}=%s$ N kg$^{-1}$ \quad 1M\\$W=75\times%s=%s$ N \quad 1A' % (sf(g0 * 1.8 / 1.44, 4), sf(g0 * 1.8 / 1.44, 4), sf(Wp, 3)),
    r'$g_N=9.81\times\dfrac{1.8}{1.2^2}=%s$ N kg$^{-1}$ \quad 1M\\$W=75\times%s=%s$ N \quad 1A' % (sf(g0 * 1.8 / 1.44, 4), sf(g0 * 1.8 / 1.44, 4), sf(Wp, 3))))

RM = 1.74e6
vM = math.sqrt(G * MM / RM)
Q.append(s(T, 2, 2, 3,
    r'月球的質量為 $7.35\times10^{22}$ kg，半徑為 $1.74\times10^{6}$ m。求在剛好高於月球表面的圓形軌道上運行的探測器的速率。%s' % G_Z,
    r'The mass of the Moon is $7.35\times10^{22}$ kg and its radius is $1.74\times10^{6}$ m. Find the speed of a probe in a circular orbit just above the Moon’s surface. %s' % G_E,
    r'$\dfrac{GMm}{R^2}=\dfrac{mv^2}{R}$ ⇒ $v=\sqrt{\dfrac{GM}{R}}=\sqrt{\dfrac{(6.67\times10^{-11})(7.35\times10^{22})}{1.74\times10^{6}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(vM),
    r'$\dfrac{GMm}{R^2}=\dfrac{mv^2}{R}$ ⇒ $v=\sqrt{\dfrac{GM}{R}}=\sqrt{\dfrac{(6.67\times10^{-11})(7.35\times10^{22})}{1.74\times10^{6}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(vM)))

MSa, gSa = 5.68e26, 10.4
RSa = math.sqrt(G * MSa / gSa)
Q.append(s(T, 2, 2, 3,
    r'土星的質量為 $5.68\times10^{26}$ kg，在其「表面」（雲層頂部）的引力場強度為 10.4 N kg$^{-1}$。估算土星的半徑。%s' % G_Z,
    r'The mass of Saturn is $5.68\times10^{26}$ kg and the gravitational field strength at its ‘surface’ (the top of its clouds) is 10.4 N kg$^{-1}$. Estimate the radius of Saturn. %s' % G_E,
    r'$g=\dfrac{GM}{R^2}$ ⇒ $R=\sqrt{\dfrac{GM}{g}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.68\times10^{26})}{10.4}}$ \quad 1M\\$=%s$ m \quad 1A' % sci(RSa),
    r'$g=\dfrac{GM}{R^2}$ ⇒ $R=\sqrt{\dfrac{GM}{g}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.68\times10^{26})}{10.4}}$ \quad 1M\\$=%s$ m \quad 1A' % sci(RSa)))

kr = 0.40
gq = g0 * kr
Mq = ME * kr ** 3
Q.append(s(T, 3, 3, 4,
    r'行星 K 的平均密度與地球相同，半徑是地球的 0.40 倍。求 K 表面的重力加速度和 K 的質量。（地面 $g=9.81$ m s$^{-2}$，地球質量 $=5.97\times10^{24}$ kg）',
    r'Planet K has the same mean density as the Earth, and its radius is 0.40 times that of the Earth. Find the acceleration due to gravity on the surface of K and the mass of K. ($g=9.81$ m s$^{-2}$ on the Earth’s surface; mass of the Earth $=5.97\times10^{24}$ kg)',
    r'密度相同 ⇒ $M\propto R^3$：$M_K=0.40^3\times5.97\times10^{24}=%s$ kg \quad 1M+1A\\$g\propto\dfrac{M}{R^2}\propto R$：$g_K=0.40\times9.81=%s$ m s$^{-2}$ \quad 1A' % (sci(Mq), sf(gq, 3)),
    r'Same density ⇒ $M\propto R^3$: $M_K=0.40^3\times5.97\times10^{24}=%s$ kg \quad 1M+1A\\$g\propto\dfrac{M}{R^2}\propto R$: $g_K=0.40\times9.81=%s$ m s$^{-2}$ \quad 1A' % (sci(Mq), sf(gq, 3))))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('law', 'MC'): 17, ('law', 'SQ'): 10, ('law', 'S'): 7, ('sat', 'MC'): 17, ('sat', 'SQ'): 10, ('sat', 'S'): 7,
            ('planet', 'MC'): 16, ('planet', 'SQ'): 10, ('planet', 'S'): 6}
    assert dict(kinds) == want, kinds
    assert len(Q) == 100
    diff = Counter(q['diff'] for q in Q)
    assert 25 <= diff[1] <= 35 and 45 <= diff[2] <= 55 and 15 <= diff[3] <= 25, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 2, ans
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '<br' not in q[k] and '上題' not in q[k]
    nfig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q['parts'])))
    nfigall = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    return diff, ans, nfig, nfigall


_DIFF, _ANS, _NFIG, _NFIGALL = _selfcheck()
if __name__ == '__main__':
    print('題數', len(Q), '難度', dict(_DIFF), 'MC 答案', dict(_ANS), 'SQ 有圖', _NFIG, '有圖題', _NFIGALL)
