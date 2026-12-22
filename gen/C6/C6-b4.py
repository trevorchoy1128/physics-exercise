# C6 衍射光柵 新題（批次 C6-b4）：MC 50、SQ 30、S 20
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'grat': {'zh': '衍射光柵', 'en': 'Diffraction grating'}}
T = 'grat'

R_ = math.radians; D_ = math.degrees
def asind(x): return D_(math.asin(x))
def atand(x): return D_(math.atan(x))
def sind(a): return math.sin(R_(a))
def tand(a): return math.tan(R_(a))
def cosd(a): return math.cos(R_(a))


def sf(x, n=3):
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
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if float(sf(m, n)) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n) if abs(m) >= 1 else sf(m, n), e)


def nm(x, n=3): return sf(x * 1e9, n)
def deg(a, n=3): return sf(a, n) + r'^\circ'


# ---------------- 圖 helper ----------------
def tz(b):
    return r'\begin{tikzpicture}[font=\small,line cap=round]' + b + r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def dimv(x, y1, y2):
    return r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)


SRC = {'Na': ('鈉燈', 'Na lamp'), 'laser': ('激光', 'laser'), 'white': ('白光', 'white light'), 'X': ('光源', 'light source')}
SCREEN = ('屏幕', 'screen')


def G(N=None, unit='mm', d=None):
    """光柵標籤 (中, 英)。"""
    if N:
        if unit == 'mm':
            return ('衍射光柵\\\\（每 mm %d 條線）' % N, 'grating\\\\(%d lines per mm)' % N)
        return ('衍射光柵\\\\（每 cm %d 條線）' % N, 'grating\\\\(%d lines per cm)' % N)
    if d:
        return ('衍射光柵\\\\（$d=%s$）' % d, 'grating\\\\($d=%s$)' % d)
    return ('衍射光柵', 'grating')


def beam(g, lam=None, orders=(), both=False, theta=None, between=None, src='laser', labn=True, phi=None):
    """光柵後光束圖（不按比例）。orders=[(n, 角度°)]；phi=(n1,n2,標籤) 標兩光束之間的角。"""
    out = []
    for i in range(2):
        b = r'\draw[thick] (0,-0.32) rectangle (1.3,0.32); \node at (0.65,0) {%s};' % SRC[src][i]
        b += ray(1.3, 0, 2.8, 0)
        if lam: b += r'\node[above,inner sep=3pt] at (2.05,0) {%s};' % lam
        b += r'\draw[line width=1.3pt] (3.0,-2.3) -- (3.0,2.3); \node[above,align=center] at (3.0,2.3) {%s};' % g[i]
        Ln = 4.4
        b += ray(3.0, 0, 3.0 + Ln, 0)
        if labn: b += r'\node[right] at (%.2f,0) {$n=0$};' % (3.0 + Ln)
        angs = {}
        for n, ang in orders:
            angs[n] = ang
            for s in ((1, -1) if both else (1,)):
                t = R_(ang) * s
                x2, y2 = 3.0 + Ln * math.cos(t), Ln * math.sin(t)
                b += ray(3.0, 0, x2, y2)
                if labn: b += r'\node[right] at (%.2f,%.2f) {$n=%d$};' % (x2, y2, n)
        if theta:
            ang = orders[0][1]
            b += r'\draw (4.5,0) arc (0:%.2f:1.5);' % ang
            a2 = R_(ang / 2)
            b += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (3.0 + 1.98 * math.cos(a2), 1.98 * math.sin(a2), theta)
        if between:
            ang = orders[0][1]
            b += r'\draw (%.3f,%.3f) arc (%.2f:%.2f:1.5);' % (3.0 + 1.5 * math.cos(R_(-ang)), 1.5 * math.sin(R_(-ang)), -ang, ang)
            b += r'\node[fill=white,inner sep=1pt] at (%.3f,0.42) {%s};' % (3.0 + 1.5 + 0.75, between)
        if phi:
            n1, n2, lab = phi
            a1, a2 = angs[n1], angs[n2]
            r = 2.6
            b += r'\draw (%.3f,%.3f) arc (%.2f:%.2f:%.2f);' % (3.0 + r * math.cos(R_(a1)), r * math.sin(R_(a1)), a1, a2, r)
            am = R_((a1 + a2) / 2)
            b += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (3.0 + (r + 0.45) * math.cos(am), (r + 0.45) * math.sin(am), lab)
        out.append(tz(b))
    return tuple(out)


def scr(g, Dval, ys, lam=None, Dlab=None, ylab=None, both=False, angle=None, plabs=('P',), src='laser', ext=None, H=2.6):
    """俯視圖：光柵 x=0，屏幕 x=Lx。ys=[實際 y 值...]（上方），plabs 對應標籤。
    ylab=(i, 文字)：標 O 至第 i 點（both 時為 P' 至 P）的距離。"""
    sc = 5.0 / Dval
    Ymax = max(ys) * sc
    if Ymax > H:
        sc *= H / Ymax
    Lx = Dval * sc
    Ys = [y * sc for y in ys]
    out = []
    for i in range(2):
        b = r'\draw[thick] (-3.0,-0.3) rectangle (-1.8,0.3); \node at (-2.4,0) {%s};' % SRC[src][i]
        b += ray(-1.8, 0, -0.15, 0)
        if lam: b += r'\node[above,inner sep=3pt] at (-0.95,0) {%s};' % lam
        top = H + 0.35
        b += r'\draw[line width=1.3pt] (0,-%.2f) -- (0,%.2f); \node[above,align=center] at (0,%.2f) {%s};' % (top, top, top, g[i])
        b += r'\draw[line width=1.6pt] (%.2f,-%.2f) -- (%.2f,%.2f); \node[above] at (%.2f,%.2f) {%s};' % (Lx, top, Lx, top, Lx, top, SCREEN[i])
        b += r'\draw[dashed] (0,0) -- (%.2f,0);' % Lx + r'\fill (%.2f,0) circle (1.8pt) node[right,inner sep=3pt] {O};' % Lx
        for Y, pl in zip(Ys, plabs):
            for s in ((1, -1) if both else (1,)):
                b += ray(0, 0, Lx, s * Y) + r'\fill (%.2f,%.2f) circle (1.8pt);' % (Lx, s * Y)
            b += r'\node[right,inner sep=3pt] at (%.2f,%.2f) {%s};' % (Lx, Ys[plabs.index(pl)], pl)
            if both:
                b += r'\node[right,inner sep=3pt] at (%.2f,%.2f) {%s$^{\prime}$};' % (Lx, -Y, pl)
        if Dlab:
            b += dimh(0, Lx, -top - 0.45, Dlab)
        if ylab:
            k, txt = ylab
            Y = Ys[k]
            lo = -Y if both else 0
            b += r'\draw[gray] (%.2f,%.2f) -- ++(1.3,0) (%.2f,%.2f) -- ++(1.3,0);' % (Lx + 0.45, Y, Lx + 0.45, lo)
            b += dimv(Lx + 1.6, lo, Y) + r'\node[right,inner sep=2pt] at (%.2f,%.2f) {%s};' % (Lx + 1.65, (Y + lo) / 2 + (0.35 if both else 0), txt)
        if angle:
            a = atand(Ys[0] / Lx)
            b += r'\draw (1.3,0) arc (0:%.2f:1.3);' % a
            b += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (1.8 * math.cos(R_(a / 2)), 1.8 * math.sin(R_(a / 2)), angle)
        if ext: b += ext[i] if isinstance(ext, tuple) else ext
        out.append(tz(b))
    return tuple(out)


def spots(xs, labs=None, dim=None, cap=None, ruler=None, W=None):
    """屏幕正面：亮點位置 xs（圖上 cm）；dim=(i,j,文字)；ruler=(x0, 每格 cm, 讀數起點, 步長, 個數)。"""
    W = W or (max(abs(x) for x in xs) + 1.0)
    out = []
    for i in range(2):
        b = r'\draw (-%.2f,-0.7) rectangle (%.2f,0.7);' % (W, W)
        for k, x in enumerate(xs):
            b += r'\fill (%.3f,0) circle (2.2pt);' % x
            if labs and labs[k]:
                b += r'\node[above,inner sep=3pt] at (%.3f,0.05) {%s};' % (x, labs[k])
        if dim:
            a, c, t = dim
            b += r'\draw[gray] (%.3f,-0.1) -- (%.3f,-1.15) (%.3f,-0.1) -- (%.3f,-1.15);' % (xs[a], xs[a], xs[c], xs[c])
            b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,-1.0) -- (%.3f,-1.0) node[midway,below,inner sep=2pt] {%s};' % (xs[a], xs[c], t)
        if cap:
            b += r'\node[below,font=\footnotesize] at (0,%.2f) {%s};' % (-1.45 if dim else -0.8, cap[i])
        out.append(tz(b))
    return tuple(out)


def table(rows, hw=2.6, cw=1.5, rh=0.65):
    """rows: [((中標題, 英標題), [值...]), ...]"""
    out = []
    for i in range(2):
        ncol = len(rows[0][1]) + 1
        Wd = hw + (ncol - 1) * cw
        H = rh * len(rows)
        b = r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
        for r in range(1, len(rows)):
            b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
        for c in range(ncol - 1):
            x = hw + c * cw
            b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
        for r, (h, vals) in enumerate(rows):
            y = -(r + 0.5) * rh
            b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h[i])
            for c, v in enumerate(vals):
                b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
        out.append(tz(b))
    return tuple(out)


def graph(pts, xmax, ymax, nx, ny, xlab, ylab, xstep, ystep, line=None, u=0.5):
    """方格線圖：每小格正方形（u cm）。pts 實際值；xmax/ymax 為軸最大值；nx/ny 小格數。
    xstep/ystep：每隔多少小格標一次數值。line=(x1,y1,x2,y2) 畫最佳擬合直線。"""
    sx, sy = nx * u / xmax, ny * u / ymax
    b = r'\draw[gray!35,step=%.3f] (0,0) grid (%.3f,%.3f);' % (u, nx * u, ny * u)
    b += r'\draw[gray!70,step=%.3f] (0,0) grid (%.3f,%.3f);' % (u * 5, nx * u, ny * u)
    b += r'\draw[->] (0,0) -- (%.3f,0) node[right] {%s}; \draw[->] (0,0) -- (0,%.3f) node[above] {%s};' % (nx * u + 0.4, xlab, ny * u + 0.4, ylab)
    for k in range(xstep, nx + 1, xstep):
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (k * u, ('%g' % (k * xmax / nx)))
    for k in range(ystep, ny + 1, ystep):
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (k * u, ('%g' % round(k * ymax / ny, 6)))
    b += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    for x, y in pts:
        b += r'\draw[thick] (%.3f,%.3f) +(-0.1,-0.1) -- +(0.1,0.1) +(-0.1,0.1) -- +(0.1,-0.1);' % (x * sx, y * sy)
    if line:
        x1, y1, x2, y2 = line
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 * sx, y1 * sy, x2 * sx, y2 * sy)
    return tz(b)


def lampfig():
    """燈泡（白光）經狹縫射向光柵。"""
    out = []
    for i in range(2):
        b = bulb(0, 0.15, 1.0, rays=True)
        lab = ('燈泡', 'lamp')[i]
        b += r'\node[below] at (0,-0.9) {%s};' % lab
        b += r'\draw[line width=1.3pt] (1.7,-1.2) -- (1.7,-0.08) (1.7,0.08) -- (1.7,1.2); \node[above] at (1.7,1.2) {%s};' % ('單縫', 'single slit')[i]
        b += ray(0.85, 0, 1.7, 0, 'thick') + ray(1.7, 0, 3.0, 0)
        b += r'\draw[line width=1.3pt] (3.2,-1.6) -- (3.2,1.6); \node[above] at (3.2,1.6) {%s};' % ('衍射光柵', 'grating')[i]
        b += r'\draw[line width=1.6pt] (7.6,-2.0) -- (7.6,2.0); \node[above] at (7.6,2.0) {%s};' % SCREEN[i]
        b += ray(3.2, 0, 7.6, 0)
        b += r'\draw[thick,gray] (3.2,0) -- (7.6,1.15) (3.2,0) -- (7.6,1.75);'
        b += r'\draw[thick,gray] (3.2,0) -- (7.6,-1.15) (3.2,0) -- (7.6,-1.75);'
        b += r'\node[right,font=\footnotesize] at (7.6,1.45) {%s};' % ('第一級光譜', 'first-order spectrum')[i]
        out.append(tz(b))
    return tuple(out)


# ---------------- 題目 helper ----------------
Q = []
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, fig=None):
    """correct / wrong 可以是字串（中英同）或 (中, 英)。"""
    k = 'ABCD'.index(letter)
    o = list(wrong); o.insert(k, correct)
    assert len(o) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(x, tuple) for x in o):
        d['opts_zh'] = [x[0] if isinstance(x, tuple) else x for x in o]
        d['opts_en'] = [x[1] if isinstance(x, tuple) else x for x in o]
        c = correct if isinstance(correct, tuple) else (correct, correct)
        CHECK.append((d['opts_zh'], c[0], letter)); CHECK.append((d['opts_en'], c[1], letter))
    else:
        d['opts'] = o
        CHECK.append((o, correct, letter))
    if fig:
        if isinstance(fig, tuple): d['fig_zh'], d['fig_en'] = fig
        else: d['fig'] = fig
    Q.append(d)


STM = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
       '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
       '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
def st(k): return STM[k]


def sq(diff, zh, en, parts, fig=None, after=None):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    if fig:
        if isinstance(fig, tuple): d['fig_zh'], d['fig_en'] = fig
        else: d['fig'] = fig
    if after: d['zh_after'], d['en_after'] = after
    Q.append(d)


def P(marks, lines, zh, en, ms_zh, ms_en, mark, fig=None):
    p = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    if fig:
        if isinstance(fig, tuple): p['fig_zh'], p['fig_en'] = fig
        else: p['fig'] = fig
    return p


def s(diff, marks, lines, zh, en, az, ae, fig=None):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    if fig:
        if isinstance(fig, tuple): d['fig_zh'], d['fig_en'] = fig
        else: d['fig'] = fig
    Q.append(d)


DSIN = r'$d\sin\theta=n\lambda$'

# =====================================================================
# MC（50）
# =====================================================================

# M1 易：光柵闊度及總線數求 d
w, Nt = 2.0e-2, 12000
d = w / Nt
mc(1, r'一塊衍射光柵闊 2.0 cm，上面共刻有 12000 條等距的線。光柵的縫距 $d$ 是多少？',
   r'A diffraction grating is 2.0 cm wide and has 12000 equally spaced lines ruled on it. What is the grating spacing $d$?',
   r'$%s$ m' % sci(d), [r'$%s$ m' % sci(2.0 / Nt), r'$%s$ m' % sci(2.0e-3 / Nt), r'$%s$ m' % sci(Nt / w)], 'A',
   r'$d=\dfrac{\text{闊度}}{\text{線數}}=\dfrac{2.0\times10^{-2}}{12000}=%s$ m。B：把 2.0 cm 當作 2.0 m；C：把 2.0 cm 當作 2.0 mm；D：把分子分母倒轉。' % sci(d),
   r'$d=\dfrac{\text{width}}{\text{number of lines}}=\dfrac{2.0\times10^{-2}}{12000}=%s$ m. B: 2.0 cm taken as 2.0 m; C: 2.0 cm taken as 2.0 mm; D: the ratio is inverted.' % sci(d))

# M2 易：由 d 求每 mm 線數
d = 0.80e-6
N = 1e-3 / d
mc(1, r'某衍射光柵的縫距 $d=0.80\ \mu$m。這塊光柵每 mm 有多少條線？',
   r'The grating spacing of a diffraction grating is $d=0.80\ \mu$m. How many lines per mm does the grating have?',
   '%d' % round(N), ['%d' % round(N / 10), '%d' % round(N * 10), '%s' % sf(N / 1000, 3)], 'B',
   r'每 mm 線數 $=\dfrac{1\times10^{-3}}{0.80\times10^{-6}}=%d$。A、C：mm 與 $\mu$m 的換算差了 10 倍；D：以 $\dfrac{1}{0.80}$ 計，沒有換算單位。' % round(N),
   r'Lines per mm $=\dfrac{1\times10^{-3}}{0.80\times10^{-6}}=%d$. A, C: wrong by a factor of 10 in converting mm and $\mu$m; D: $\dfrac{1}{0.80}$ is taken without converting units.' % round(N))

# M3 易：θ 的意思（概念）
mc(1, r'單色光垂直射向衍射光柵。在公式 $d\sin\theta=n\lambda$ 中，$\theta$ 代表甚麼？',
   r'Monochromatic light is incident normally on a diffraction grating. In the equation $d\sin\theta=n\lambda$, what does $\theta$ represent?',
   ('第 $n$ 級光束與中央（$n=0$）光束之間的角', 'the angle between the $n$th-order beam and the central ($n=0$) beam'),
   [('第 $n$ 級光束與光柵表面之間的角', 'the angle between the $n$th-order beam and the surface of the grating'),
    ('兩邊第 $n$ 級光束之間的角', 'the angle between the two $n$th-order beams on either side'),
    ('第 $n$ 級光束與第 $(n+1)$ 級光束之間的角', 'the angle between the $n$th-order and the $(n+1)$th-order beams')], 'C',
   r'$\theta$ 是第 $n$ 級光束與中央光束（即入射光的方向，垂直於光柵）所成的角。A：與光柵表面所成的角是 $90^\circ-\theta$；B：兩邊光束之間的角是 $2\theta$；D：相鄰兩級的夾角不是 $\theta$。',
   r'$\theta$ is the angle between the $n$th-order beam and the central beam (the direction of the incident light, normal to the grating). A: the angle with the grating surface is $90^\circ-\theta$; B: the angle between the two beams is $2\theta$; D: the angle between adjacent orders is not $\theta$.')

# M4 易：哪一個量不影響 θ1
mc(1, r'激光垂直射向一塊衍射光柵，光柵後方有一塊與光柵平行的屏幕。下列哪一項改變\textbf{不會}影響第一級亮點的衍射角？',
   r'Laser light is incident normally on a diffraction grating, with a screen parallel to the grating behind it. Which of the following changes would \textbf{not} affect the diffraction angle of the first-order spot?',
   ('把屏幕移離光柵', 'moving the screen farther from the grating'),
   [('改用另一種顏色的激光', 'using a laser of another colour'),
    ('改用每 mm 線數較多的光柵', 'using a grating with more lines per mm'),
    ('把整套裝置浸入水中', 'immersing the whole set-up in water')], 'D',
   r'$\sin\theta=\dfrac{n\lambda}{d}$，$\theta$ 只取決於 $\lambda$ 及 $d$。改變顏色即改變 $\lambda$；線數較多則 $d$ 較小；在水中光的波長變短。移動屏幕只改變亮點在屏幕上的位置，衍射角不變。',
   r'$\sin\theta=\dfrac{n\lambda}{d}$, so $\theta$ depends only on $\lambda$ and $d$. Another colour changes $\lambda$; more lines per mm gives a smaller $d$; in water the wavelength is shorter. Moving the screen only changes the positions of the spots on the screen, not the angle.')

# M5 易：求 θ1
lam, N = 515e-9, 640
d = 1e-3 / N; x = lam / d; t1 = asind(x)
mc(1, r'波長 515 nm 的綠色激光垂直射向每 mm 有 %d 條線的衍射光柵。第一級亮點的衍射角是多少？' % N,
   r'Green laser light of wavelength 515 nm is incident normally on a diffraction grating with %d lines per mm. What is the diffraction angle of the first-order spot?' % N,
   '$%s$' % deg(t1), ['$%s$' % deg(atand(x)), '$%s$' % deg(asind(2 * x)), '$%s$' % deg(D_(math.acos(x)))], 'A',
   r'$d=\dfrac{1\times10^{-3}}{%d}=%s$ m，$\sin\theta=\dfrac{\lambda}{d}=%s$，$\theta=%s$。B：誤用 $\tan\theta$；C：誤用 $n=2$；D：誤用 $\cos\theta$。' % (N, sci(d), sf(x), deg(t1)),
   r'$d=\dfrac{1\times10^{-3}}{%d}=%s$ m, $\sin\theta=\dfrac{\lambda}{d}=%s$, $\theta=%s$. B: $\tan\theta$ used; C: $n=2$ used; D: $\cos\theta$ used.' % (N, sci(d), sf(x), deg(t1)))

# M6 易：亮點總數
lam, N = 620e-9, 450
d = 1e-3 / N; r = d / lam; nmx = int(r)
mc(1, r'波長 620 nm 的單色光垂直射向每 mm 有 %d 條線的衍射光柵，屏幕非常闊。屏幕上共可看到多少個亮點？' % N,
   r'Monochromatic light of wavelength 620 nm is incident normally on a grating with %d lines per mm. The screen is very wide. How many bright spots can be seen on the screen in total?' % N,
   '%d' % (2 * nmx + 1), ['%d' % nmx, '%d' % (2 * nmx), '%d' % (2 * (nmx + 1) + 1)], 'B',
   r'$n\le\dfrac{d}{\lambda}=\dfrac{%s}{620\times10^{-9}}=%s$，最高級別是 %d（只可捨去，不可進位）。亮點總數 $=2(%d)+1=%d$。A：只寫出最高級別；C：漏了中央亮點；D：把 %s 進位成 %d。' % (sci(d), sf(r), nmx, nmx, 2 * nmx + 1, sf(r), nmx + 1),
   r'$n\le\dfrac{d}{\lambda}=\dfrac{%s}{620\times10^{-9}}=%s$, so the highest order is %d (round down only). Total $=2(%d)+1=%d$. A: the highest order only; C: the central spot is missed; D: %s rounded up to %d.' % (sci(d), sf(r), nmx, nmx, 2 * nmx + 1, sf(r), nmx + 1))

# M7 易：為何有最高級別
mc(1, r'單色光垂直射向衍射光柵時，屏幕上只有有限數目的亮點。以下哪一項是最高級別 $n$ 必須符合 $n\le\dfrac{d}{\lambda}$ 的原因？',
   r'When monochromatic light is incident normally on a diffraction grating, only a limited number of bright spots appear. Which of the following explains why the highest order $n$ must satisfy $n\le\dfrac{d}{\lambda}$?',
   (r'$\sin\theta$ 不可大於 1', r'$\sin\theta$ cannot be greater than 1'),
   [(r'光柵的線數有限', r'the grating has a limited number of lines'),
    (r'高級別的亮點太暗，看不見', r'the high-order spots are too dim to be seen'),
    (r'$\tan\theta$ 不可大於 1', r'$\tan\theta$ cannot be greater than 1')], 'C',
   r'$\sin\theta=\dfrac{n\lambda}{d}\le1$，所以 $n\le\dfrac{d}{\lambda}$。這是數學上的限制，與光柵線數或亮度無關；$\tan\theta$ 可以大於 1（$\theta>45^\circ$）。',
   r'$\sin\theta=\dfrac{n\lambda}{d}\le1$, so $n\le\dfrac{d}{\lambda}$. This is a geometric limit, not due to the number of lines or the brightness; $\tan\theta$ can exceed 1 (for $\theta>45^\circ$).')

# M8 易：線數較少 → 亮點移近中央
mc(1, r'激光垂直射向每 mm 有 600 條線的衍射光柵，在屏幕上形成亮點。若把光柵換成每 mm 有 300 條線的光柵，其他不變，第一級亮點會怎樣？',
   r'Laser light is incident normally on a grating with 600 lines per mm and forms spots on a screen. The grating is replaced by one with 300 lines per mm, all else unchanged. What happens to the first-order spot?',
   ('移近中央亮點', 'It moves closer to the central spot.'),
   [('移離中央亮點', 'It moves away from the central spot.'),
    ('位置不變，但變得較暗', 'It stays in the same position but becomes dimmer.'),
    ('消失', 'It disappears.')], 'D',
   r'線數減少，$d$ 增大，$\sin\theta_1=\dfrac{\lambda}{d}$ 減小，所以第一級亮點移近中央亮點。',
   r'Fewer lines per mm means a larger $d$, so $\sin\theta_1=\dfrac{\lambda}{d}$ decreases and the first-order spot moves closer to the centre.')

# M9 易：由角求 λ
N, t = 750, 26.5
d = 1e-3 / N; lam = d * sind(t)
mc(1, r'單色光垂直射向每 mm 有 %d 條線的衍射光柵，第一級亮點的衍射角是 $26.5^\circ$。光的波長是多少？' % N,
   r'Monochromatic light is incident normally on a grating with %d lines per mm. The first-order spot is at a diffraction angle of $26.5^\circ$. What is the wavelength of the light?' % N,
   '%s nm' % nm(lam), ['%s nm' % nm(lam / 2), '%s nm' % nm(d * tand(t)), '%s nm' % nm(2 * lam)], 'A',
   r'$\lambda=d\sin\theta=\dfrac{1\times10^{-3}}{%d}\times\sin26.5^\circ=%s$ m $=%s$ nm。B：誤當作第二級（除以 2）；C：誤用 $\tan\theta$；D：誤乘以 2。' % (N, sci(lam), nm(lam)),
   r'$\lambda=d\sin\theta=\dfrac{1\times10^{-3}}{%d}\times\sin26.5^\circ=%s$ m $=%s$ nm. B: taken as second order (divided by 2); C: $\tan\theta$ used; D: wrongly multiplied by 2.' % (N, sci(lam), nm(lam)))

# M10 易：由 θ 求每 mm 線數
lam, t = 600e-9, 30.0
d = lam / sind(t); N = 1e-3 / d
mc(1, r'波長 600 nm 的光垂直射向一塊衍射光柵，第一級亮點的衍射角是 $30.0^\circ$。這塊光柵每 mm 約有多少條線？',
   r'Light of wavelength 600 nm is incident normally on a diffraction grating. The first-order spot is at $30.0^\circ$. Approximately how many lines per mm does the grating have?',
   '%d' % round(N), ['%d' % round(N / 2), '%d' % round(1e-3 / (lam / tand(t))), '%d' % round(N * 10)], 'B',
   r'$d=\dfrac{\lambda}{\sin30.0^\circ}=%s$ m，每 mm 線數 $=\dfrac{1\times10^{-3}}{d}=%d$。A：誤用 $n=2$；C：誤用 $\tan\theta$；D：誤當作每 cm 線數。' % (sci(d), round(N)),
   r'$d=\dfrac{\lambda}{\sin30.0^\circ}=%s$ m, lines per mm $=\dfrac{1\times10^{-3}}{d}=%d$. A: $n=2$ used; C: $\tan\theta$ used; D: this is the number per cm.' % (sci(d), round(N)))

# M11 易：程差
mc(1, r'單色光（波長 $\lambda$）垂直射向衍射光柵。從相鄰兩條狹縫射出、到達第 $n$ 級亮點方向的兩道光，程差是多少？',
   r'Monochromatic light of wavelength $\lambda$ is incident normally on a diffraction grating. What is the path difference between the light from two adjacent slits travelling in the direction of the $n$th-order bright spot?',
   r'$n\lambda$', [r'$\dfrac{n\lambda}{2}$', r'$\left(n+\dfrac{1}{2}\right)\lambda$', r'$\dfrac{\lambda}{n}$'], 'C',
   r'相鄰狹縫的程差是 $d\sin\theta$，在亮點方向發生建設性干涉，所以 $d\sin\theta=n\lambda$。B 是相消干涉的條件。',
   r'The path difference between adjacent slits is $d\sin\theta$. Constructive interference occurs at a bright spot, so $d\sin\theta=n\lambda$. B is the condition for destructive interference.')

# M12 易：哪塊光柵 θ1 最大
cands = [('每 mm 300 條線', '300 lines per mm', 1e-3 / 300), (r'$d=2.0\ \mu$m', r'$d=2.0\ \mu$m', 2.0e-6),
         ('每 cm 4000 條線', '4000 lines per cm', 1e-2 / 4000), ('每 cm 6500 條線', '6500 lines per cm', 1e-2 / 6500)]
assert min(cands, key=lambda c: c[2])[0] == '每 cm 6500 條線'
mc(1, r'同一束激光先後垂直射向下列四塊衍射光柵。用哪一塊光柵時，第一級亮點的衍射角最大？',
   r'The same laser beam is directed normally at each of the following gratings in turn. With which grating is the diffraction angle of the first-order spot the largest?',
   (cands[3][0], cands[3][1]), [(c[0], c[1]) for c in cands[:3]], 'D',
   r'四塊光柵的 $d$ 分別是 $3.33\ \mu$m、$2.0\ \mu$m、$2.5\ \mu$m 及 $%s\ \mu$m。$\sin\theta_1=\dfrac{\lambda}{d}$，$d$ 最小的光柵衍射角最大，即每 cm 6500 條線的光柵。' % sf(cands[3][2] * 1e6),
   r'The values of $d$ are $3.33\ \mu$m, $2.0\ \mu$m, $2.5\ \mu$m and $%s\ \mu$m. Since $\sin\theta_1=\dfrac{\lambda}{d}$, the grating with the smallest $d$ (6500 lines per cm) gives the largest angle.' % sf(cands[3][2] * 1e6))

# M13 易：中央亮點的敘述
mc(1, r'白光垂直射向衍射光柵。下列有關中央（$n=0$）亮紋的敘述，哪些是正確的？\\(1) 從各狹縫到達中央亮紋的光，程差是零。\\(2) 中央亮紋是白色的。\\(3) 中央亮紋的位置與光柵的線數無關。',
   r'White light is incident normally on a diffraction grating. Which of the following statements about the central ($n=0$) fringe are correct?\\(1) The path difference of the light from the slits to the central fringe is zero.\\(2) The central fringe is white.\\(3) The position of the central fringe does not depend on the number of lines of the grating.',
   st('123'), [st('12'), st('13'), st('3')], 'A',
   r'$n=0$ 時 $\theta=0$，程差為零 (1)，與 $\lambda$ 及 $d$ 都無關 (3)，所以所有顏色都在同一位置重疊成白色 (2)。三項都正確。',
   r'For $n=0$, $\theta=0$ and the path difference is zero (1). This is independent of $\lambda$ and $d$ (3), so all colours overlap there to give white (2). All three are correct.')

# M14 易：由 θ 及 D 求 y
t, Dd = 12.0, 2.50
y = Dd * tand(t)
mc(1, r'第一級亮點的衍射角是 $12.0^\circ$。光柵與屏幕平行，相距 2.50 m。第一級亮點與中央亮點在屏幕上相距多遠？',
   r'The first-order spot is at a diffraction angle of $12.0^\circ$. The screen is parallel to the grating and 2.50 m from it. How far apart are the first-order spot and the central spot on the screen?',
   '%s m' % sf(y), ['%s m' % sf(Dd * sind(t)), '%s m' % sf(2 * y), '%s m' % sf(Dd * cosd(t))], 'B',
   r'$y=D\tan\theta=2.50\tan12.0^\circ=%s$ m。A：誤用 $\sin\theta$；C：計了兩邊第一級亮點的距離；D：誤用 $\cos\theta$。' % sf(y),
   r'$y=D\tan\theta=2.50\tan12.0^\circ=%s$ m. A: $\sin\theta$ used; C: distance between the two first-order spots; D: $\cos\theta$ used.' % sf(y))

# M15 易：用激光的原因
mc(1, r'在學校實驗室用衍射光柵量度光的波長時，通常用激光作光源，而不用普通燈泡。主要原因是甚麼？',
   r'When a diffraction grating is used in a school laboratory to measure the wavelength of light, a laser is usually used instead of an ordinary lamp. What is the main reason?',
   ('激光是單色光，每一級只有一個清晰的亮點', 'Laser light is monochromatic, so each order gives a single sharp spot.'),
   [('激光的速率比燈泡的光高', 'Laser light travels faster than light from a lamp.'),
    ('燈泡的光不會發生衍射', 'Light from a lamp does not diffract.'),
    ('燈泡的光不能通過光柵', 'Light from a lamp cannot pass through a grating.')], 'C',
   r'燈泡發出白光，含多種波長，每一級會散開成一條光譜，難以量度某一波長的位置；激光是單色光，亮點清晰。所有光在空氣中速率相同，燈泡的光也會衍射。',
   r'A lamp gives white light containing many wavelengths, so each order spreads into a spectrum and no single position can be measured. Laser light is monochromatic and gives sharp spots. All light has the same speed in air, and lamp light also diffracts.')

# ---------------- MC 中 ----------------
# M16 氫光譜兩條線第一級的夾角
N = 500; d = 1e-3 / N
ta, tb = asind(656e-9 / d), asind(486e-9 / d)
ph = ta - tb
appr = D_((656e-9 - 486e-9) / d)
mc(2, r'氫放電管發出的光含有波長 656 nm（紅）及 486 nm（藍綠）的光。這些光垂直射向每 mm 有 %d 條線的衍射光柵。在中央亮線同一邊，兩種光的第一級亮線之間的夾角是多少？' % N,
   r'Light from a hydrogen discharge tube contains wavelengths 656 nm (red) and 486 nm (blue-green). It is incident normally on a grating with %d lines per mm. On the same side of the central line, what is the angle between the first-order lines of the two colours?' % N,
   '$%s$' % deg(ph), ['$%s$' % deg(2 * ph), '$%s$' % deg(ta + tb), '$%s$' % deg(appr)], 'D',
   r'$\theta_{\text{紅}}=\sin^{-1}\dfrac{656\times10^{-9}}{%s}=%s$，$\theta_{\text{藍綠}}=\sin^{-1}\dfrac{486\times10^{-9}}{%s}=%s$，夾角 $=%s$。A：計了兩邊；B：把兩角相加；C：把 $\sin\theta$ 的差當作角度（弧度）直接換算，不準確。' % (sci(d), deg(ta), sci(d), deg(tb), deg(ph)),
   r'$\theta_{\text{red}}=\sin^{-1}\dfrac{656\times10^{-9}}{%s}=%s$, $\theta_{\text{blue-green}}=%s$, so the angle $=%s$. A: both sides counted; B: the two angles added; C: the difference in $\sin\theta$ wrongly treated as an angle in radians.' % (sci(d), deg(ta), deg(tb), deg(ph)))

# M17 由角判斷級別
N, lam = 420, 595e-9; d = 1e-3 / N
t3 = asind(3 * lam / d)
mc(2, r'波長 595 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。下圖中某一光束與中央光束所成的角是 $%s$（不按比例）。這是第幾級光束？' % (N, deg(t3)),
   r'Light of wavelength 595 nm is incident normally on a grating with %d lines per mm. In the figure (not to scale), a beam makes an angle of $%s$ with the central beam. What is the order of this beam?' % (N, deg(t3)),
   '3', ['2', '4', '5'], 'A',
   r'$n=\dfrac{d\sin\theta}{\lambda}=\dfrac{(%s)\sin%s}{595\times10^{-9}}=%s\approx3$。C：$\dfrac{d}{\lambda}$ 約為 4，第 4 級是最高級別，但這光束不是第 4 級。' % (sci(d), deg(t3), sf(d * sind(t3) / lam)),
   r'$n=\dfrac{d\sin\theta}{\lambda}=\dfrac{(%s)\sin%s}{595\times10^{-9}}=%s\approx3$. C: $\dfrac{d}{\lambda}\approx4$ gives the highest order, but this beam is not the 4th order.' % (sci(d), deg(t3), sf(d * sind(t3) / lam)),
   fig=beam(G(N), lam='595 nm', orders=[(9, t3)], theta='$%s$' % deg(t3), labn=False))

# M18 兩邊第二級光束的夾角（附圖）
N, lam = 650, 450e-9; d = 1e-3 / N
t2 = asind(2 * lam / d); t1 = asind(lam / d)
mc(2, r'波長 450 nm 的藍光垂直射向每 mm 有 %d 條線的衍射光柵。下圖顯示中央光束兩邊的第二級光束（不按比例）。兩條第二級光束之間的夾角 $\alpha$ 是多少？' % N,
   r'Blue light of wavelength 450 nm is incident normally on a grating with %d lines per mm. The figure shows the second-order beams on both sides of the central beam (not to scale). What is the angle $\alpha$ between the two second-order beams?' % N,
   '$%s$' % deg(2 * t2), ['$%s$' % deg(t2), '$%s$' % deg(2 * t1), '$%s$' % deg(t1 + t2)], 'B',
   r'$\sin\theta_2=\dfrac{2\lambda}{d}=\dfrac{2(450\times10^{-9})}{%s}=%s$，$\theta_2=%s$，$\alpha=2\theta_2=%s$。A：只計一邊；C：用了 $n=1$；D：把第一級和第二級的角相加。' % (sci(d), sf(2 * lam / d), deg(t2), deg(2 * t2)),
   r'$\sin\theta_2=\dfrac{2\lambda}{d}=%s$, $\theta_2=%s$, $\alpha=2\theta_2=%s$. A: one side only; C: $n=1$ used; D: first- and second-order angles added.' % (sf(2 * lam / d), deg(t2), deg(2 * t2)),
   fig=beam(G(N), lam='450 nm', orders=[(2, 32)], both=True, between=r'$\alpha$'))

# M19 屏幕闊度有限
lam, N, half, Dd = 550e-9, 400, 0.80, 0.50
d = 1e-3 / N; tm = atand(half / Dd)
angs = [asind(n * lam / d) for n in range(1, int(d / lam) + 1)]
vis = [a for a in angs if a <= tm]
nv = len(vis)
assert int(d / lam) == 4 and nv == 3
mc(2, r'波長 550 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。屏幕平直，與光柵平行，相距 0.50 m；屏幕闊 1.60 m，中央亮點在屏幕正中。屏幕上共可看到多少個亮點？' % N,
   r'Light of wavelength 550 nm is incident normally on a grating with %d lines per mm. A flat screen 1.60 m wide is parallel to the grating and 0.50 m from it, with the central spot at the middle of the screen. How many spots can be seen on the screen?' % N,
   '%d' % (2 * nv + 1), ['9', '6', '4'], 'C',
   r'$\dfrac{d}{\lambda}=%s$，若屏幕無限闊最高可達第 4 級。屏幕每邊只闊 0.80 m，最大可接收的角 $=\tan^{-1}\dfrac{0.80}{0.50}=%s$。第 1 至 4 級的角分別是 %s，第 4 級落在屏幕外，所以只有第 1 至 3 級：亮點數 $=2(3)+1=7$。A：沒有考慮屏幕闊度。' % (sf(d / lam), deg(tm), '、'.join('$%s$' % deg(a) for a in angs)),
   r'$\dfrac{d}{\lambda}=%s$, so up to the 4th order exists for an infinitely wide screen. Each half of the screen is 0.80 m, so the largest angle received is $\tan^{-1}\dfrac{0.80}{0.50}=%s$. The orders 1 to 4 are at %s; the 4th order misses the screen, leaving orders 1 to 3: $2(3)+1=7$ spots. A: the screen width is ignored.' % (sf(d / lam), deg(tm), ', '.join('$%s$' % deg(a) for a in angs)))

# M20 浸入液體
t0, nl = 24.0, 1.36
t1 = asind(sind(t0) / nl)
mc(2, r'激光垂直射向衍射光柵，在空氣中第一級亮點的衍射角是 $24.0^\circ$。整套裝置浸入折射率為 1.36 的透明液體中。在液體中，第一級亮點的衍射角是多少？',
   r'Laser light is incident normally on a diffraction grating. In air, the first-order spot is at $24.0^\circ$. The whole set-up is then immersed in a transparent liquid of refractive index 1.36. What is the diffraction angle of the first-order spot in the liquid?',
   '$%s$' % deg(t1), [r'$24.0^\circ$', '$%s$' % deg(asind(sind(t0) * nl)), '$%s$' % deg(t0 / nl)], 'D',
   r'在液體中光的頻率不變，波長變為 $\dfrac{\lambda}{1.36}$。$\sin\theta^{\prime}=\dfrac{\sin24.0^\circ}{1.36}=%s$，$\theta^{\prime}=%s$。A：以為角不變；B：把波長乘以 1.36；C：把角直接除以 1.36。' % (sf(sind(t0) / nl), deg(t1)),
   r'In the liquid the frequency is unchanged and the wavelength becomes $\dfrac{\lambda}{1.36}$. $\sin\theta^{\prime}=\dfrac{\sin24.0^\circ}{1.36}=%s$, $\theta^{\prime}=%s$. A: angle assumed unchanged; B: wavelength multiplied by 1.36; C: the angle itself divided by 1.36.' % (sf(sind(t0) / nl), deg(t1)))

# M21 由 y1 求 y2（附圖）
Dd, y1 = 1.00, 0.21
t1 = atand(y1 / Dd); s2 = 2 * sind(t1); t2 = asind(s2); y2 = Dd * tand(t2)
mc(2, r'激光垂直射向衍射光柵，屏幕與光柵平行，相距 1.00 m。下圖（俯視圖，不按比例）中 P 是第一級亮點，離中央亮點 O 0.21 m。第二級亮點離 O 多遠？',
   r'Laser light is incident normally on a diffraction grating. The screen is parallel to the grating and 1.00 m from it. In the top view (not to scale), P is a first-order spot 0.21 m from the central spot O. How far is the second-order spot from O?',
   '%s m' % sf(y2), ['0.420 m', '%s m' % sf(Dd * s2), '%s m' % sf(Dd * tand(2 * t1))], 'A',
   r'$\theta_1=\tan^{-1}0.21=%s$；$\sin\theta_2=2\sin\theta_1=%s$，$\theta_2=%s$；$y_2=1.00\tan\theta_2=%s$ m。B：以為 $y\propto n$（只在小角度時近似成立）；C：把 $\sin\theta_2$ 當作 $\tan\theta_2$；D：以為 $\theta_2=2\theta_1$。' % (deg(t1), sf(s2), deg(t2), sf(y2)),
   r'$\theta_1=\tan^{-1}0.21=%s$; $\sin\theta_2=2\sin\theta_1=%s$, $\theta_2=%s$; $y_2=1.00\tan\theta_2=%s$ m. B: assumes $y\propto n$ (only approximately true for small angles); C: $\sin\theta_2$ taken as $\tan\theta_2$; D: assumes $\theta_2=2\theta_1$.' % (deg(t1), sf(s2), deg(t2), sf(y2)),
   fig=scr(G(), Dd, [y1], Dlab='1.00 m', ylab=(0, '0.21 m')))

# M22 線圖斜率的意思
mc(2, r'一名學生用同一塊衍射光柵及同一支激光，量度各級亮點的衍射角 $\theta$，然後畫出 $\sin\theta$ 對級別 $n$ 的線圖。線圖的斜率等於甚麼？',
   r'Using the same grating and laser, a student measures the diffraction angle $\theta$ of each order and plots $\sin\theta$ against the order $n$. What does the slope of the graph equal?',
   r'$\dfrac{\lambda}{d}$', [r'$\dfrac{d}{\lambda}$', r'$\lambda d$', r'$\dfrac{1}{\lambda d}$'], 'B',
   r'$\sin\theta=\left(\dfrac{\lambda}{d}\right)n$，線圖是通過原點的直線，斜率 $=\dfrac{\lambda}{d}$。',
   r'$\sin\theta=\left(\dfrac{\lambda}{d}\right)n$, a straight line through the origin with slope $\dfrac{\lambda}{d}$.')

# M23 光柵與雙縫比較
mc(2, r'用同一支激光先後照射縫距 0.20 mm 的雙縫及每 mm 有 500 條線的衍射光柵。下列哪些敘述是正確的？\\(1) 光柵的縫距比雙縫的小得多。\\(2) 光柵的亮點之間的角間距比雙縫的大得多。\\(3) 光柵的亮點在平直屏幕上一定是等距的。',
   r'The same laser illuminates a double slit of slit separation 0.20 mm and then a grating with 500 lines per mm. Which of the following statements are correct?\\(1) The slit separation of the grating is much smaller than that of the double slit.\\(2) The angular separation between the grating spots is much larger than that of the double-slit fringes.\\(3) The grating spots on a flat screen must be equally spaced.',
   st('12'), [st('1'), st('23'), st('123')], 'C',
   r'光柵 $d=2.0\ \mu$m，比 0.20 mm 小 100 倍 (1)。$\sin\theta=\dfrac{n\lambda}{d}$，$d$ 小則角間距大 (2)。光柵的衍射角大，$y=D\tan\theta$ 不與 $n$ 成正比，亮點不等距，所以 (3) 錯。',
   r'For the grating $d=2.0\ \mu$m, 100 times smaller than 0.20 mm (1). Since $\sin\theta=\dfrac{n\lambda}{d}$, a small $d$ gives large angular separations (2). The grating angles are large, so $y=D\tan\theta$ is not proportional to $n$ and the spots are not equally spaced: (3) is wrong.')

# M24 13 個亮點，可能的波長
N = 220; d = 1e-3 / N
cand = [540, 620, 700, 780]
tot = [2 * int(d / (x * 1e-9)) + 1 for x in cand]
assert tot == [17, 15, 13, 11], tot
mc(2, r'單色光垂直射向每 mm 有 %d 條線的衍射光柵，在非常闊的屏幕上共看到 13 個亮點。光的波長可能是' % N,
   r'Monochromatic light is incident normally on a grating with %d lines per mm. A total of 13 spots is seen on a very wide screen. The wavelength of the light could be' % N,
   '700 nm', ['540 nm', '620 nm', '780 nm'], 'C',
   r'13 個亮點，最高級別是 6，所以 $6\le\dfrac{d}{\lambda}<7$。$d=%s$ m。四個選項的 $\dfrac{d}{\lambda}$ 分別是 %s，只有 700 nm 的 $\dfrac{d}{\lambda}$ 在 6 與 7 之間。' % (sci(d), '、'.join(sf(d / (x * 1e-9)) for x in cand)),
   r'13 spots means the highest order is 6, so $6\le\dfrac{d}{\lambda}<7$. $d=%s$ m. The values of $\dfrac{d}{\lambda}$ for the options are %s; only 700 nm lies between 6 and 7.' % (sci(d), ', '.join(sf(d / (x * 1e-9)) for x in cand)))

# M25 由 PP' 及 D 求每 mm 線數（附圖）
lam, PP, Dd = 635e-9, 1.04, 1.30
t = atand(PP / 2 / Dd); d = lam / sind(t); N = 1e-3 / d
Nw1 = 1e-3 / (lam / sind(atand(PP / Dd)))
Nw2 = 1e-3 / (lam / (PP / 2 / Dd))
mc(2, r'波長 635 nm 的激光垂直射向一塊衍射光柵。下圖是俯視圖（不按比例），P 和 P$^{\prime}$ 是兩個第一級亮點。這塊光柵每 mm 約有多少條線？',
   r'Laser light of wavelength 635 nm is incident normally on a diffraction grating. The figure is a top view (not to scale); P and P$^{\prime}$ are the two first-order spots. Approximately how many lines per mm does the grating have?',
   '%d' % round(N), ['%d' % round(Nw1), '%d' % round(Nw2), '%d' % round(N / 2)], 'D',
   r'$\tan\theta=\dfrac{1.04/2}{1.30}$，$\theta=%s$；$d=\dfrac{\lambda}{\sin\theta}=%s$ m；每 mm 線數 $=%d$。A：沒有把 PP$^{\prime}$ 除以 2；B：把 $\dfrac{y}{D}$ 當作 $\sin\theta$；C：誤當作第二級。' % (deg(t), sci(d), round(N)),
   r'$\tan\theta=\dfrac{1.04/2}{1.30}$, $\theta=%s$; $d=\dfrac{\lambda}{\sin\theta}=%s$ m; lines per mm $=%d$. A: PP$^{\prime}$ not halved; B: $\dfrac{y}{D}$ taken as $\sin\theta$; C: taken as second order.' % (deg(t), sci(d), round(N)),
   fig=scr(G(), Dd, [PP / 2], lam='635 nm', Dlab='1.30 m', ylab=(0, '1.04 m'), both=True))

# M26 白光第一級光譜的角闊度（附圖：燈泡）
N = 600; d = 1e-3 / N
a1, a2 = asind(400e-9 / d), asind(700e-9 / d)
b1, b2 = asind(800e-9 / d), asind(1400e-9 / d)
mc(2, r'燈泡發出的白光（波長由 400 nm 至 700 nm）經單縫後垂直射向每 mm 有 %d 條線的衍射光柵，如下圖所示（不按比例）。在中央亮紋其中一邊，第一級光譜所佔的角度（即兩端之間的夾角）約是多少？' % N,
   r'White light (400 nm to 700 nm) from a lamp passes through a single slit and is incident normally on a grating with %d lines per mm, as shown (not to scale). On one side of the central fringe, what angle does the first-order spectrum span (the angle between its two ends)?' % N,
   '$%s$' % deg(a2 - a1), ['$%s$' % deg(b2 - b1), '$%s$' % deg(a1), '$%s$' % deg(a2)], 'A',
   r'紫端：$\sin^{-1}\dfrac{400\times10^{-9}}{%s}=%s$；紅端：$\sin^{-1}\dfrac{700\times10^{-9}}{%s}=%s$；夾角 $=%s$。B：第二級光譜的闊度；C、D：只是其中一端的角。' % (sci(d), deg(a1), sci(d), deg(a2), deg(a2 - a1)),
   r'Violet end: $\sin^{-1}\dfrac{400\times10^{-9}}{%s}=%s$; red end: $%s$; angle $=%s$. B: width of the second-order spectrum; C, D: the angle of one end only.' % (sci(d), deg(a1), deg(a2), deg(a2 - a1)),
   fig=lampfig())

# M27 剛好 7 個亮點，可能的線數
lam = 480e-9
cN = [450, 500, 600, 750]
tt = [2 * int((1e-3 / x) / lam) + 1 for x in cN]
assert tt == [9, 9, 7, 5], tt
mc(2, r'波長 480 nm 的光垂直射向一塊衍射光柵，在非常闊的屏幕上剛好看到 7 個亮點。光柵每 mm 的線數可能是',
   r'Light of wavelength 480 nm is incident normally on a diffraction grating. Exactly 7 spots are seen on a very wide screen. The number of lines per mm of the grating could be',
   '600', ['450', '500', '750'], 'C',
   r'7 個亮點即最高級別 3：$3\le\dfrac{d}{\lambda}<4$。各選項的 $\dfrac{d}{\lambda}$：%s，只有 600 符合。' % '、'.join('%d 條：%s' % (x, sf(1e-3 / x / lam)) for x in cN),
   r'7 spots means the highest order is 3: $3\le\dfrac{d}{\lambda}<4$. Values of $\dfrac{d}{\lambda}$: %s; only 600 fits.' % ', '.join('%d: %s' % (x, sf(1e-3 / x / lam)) for x in cN))

# M28 DVD 反射光柵
dd, lam = 0.74e-6, 650e-9
r = dd / lam; t1 = asind(lam / dd)
mc(2, r'DVD 光碟表面的路軌可當作反射式衍射光柵，相鄰路軌相距 0.74 $\mu$m。波長 650 nm 的紅色激光垂直射向 DVD，反射光在一塊半圓形大屏幕上形成亮點（任何角度的光都可以被接收）。屏幕上共有多少個亮點？',
   r'The tracks on a DVD act as a reflection grating with adjacent tracks 0.74 $\mu$m apart. Red laser light of wavelength 650 nm is directed normally at the DVD, and the reflected light forms spots on a large semicircular screen that can receive light at any angle. How many spots are there on the screen?',
   '3', ['1', '2', '5'], 'C',
   r'$\dfrac{d}{\lambda}=\dfrac{0.74\times10^{-6}}{650\times10^{-9}}=%s$，最高級別是 1（第一級在 $%s$）。亮點數 $=2(1)+1=3$。A：只寫最高級別；B：漏了中央亮點；D：把 %s 進位成 2。' % (sf(r), deg(t1), sf(r)),
   r'$\dfrac{d}{\lambda}=\dfrac{0.74\times10^{-6}}{650\times10^{-9}}=%s$, so the highest order is 1 (at $%s$). Number of spots $=2(1)+1=3$. A: the highest order only; B: the central spot missed; D: %s rounded up to 2.' % (sf(r), deg(t1), sf(r)))

# M29 換波長後的角（比例）
t0 = 20.0; ratio = 420 / 700
tn = asind(sind(t0) * ratio)
mc(2, r'波長 700 nm 的紅光垂直射向一塊衍射光柵，第一級亮紋的衍射角是 $20.0^\circ$。改用波長 420 nm 的紫光照射同一塊光柵，第一級亮紋的衍射角是多少？',
   r'Red light of wavelength 700 nm is incident normally on a grating and the first-order fringe is at $20.0^\circ$. Violet light of wavelength 420 nm is then used with the same grating. What is the diffraction angle of the first-order fringe?',
   '$%s$' % deg(tn), ['$%s$' % deg(t0 * ratio), '$%s$' % deg(asind(sind(t0) / ratio)), r'$20.0^\circ$'], 'D',
   r'$d$ 不變，$\sin\theta\propto\lambda$：$\sin\theta=\sin20.0^\circ\times\dfrac{420}{700}=%s$，$\theta=%s$。A：以為 $\theta\propto\lambda$；B：比例倒轉；C：以為角不變。' % (sf(sind(t0) * ratio), deg(tn)),
   r'$d$ is unchanged and $\sin\theta\propto\lambda$: $\sin\theta=\sin20.0^\circ\times\dfrac{420}{700}=%s$, $\theta=%s$. A: assumes $\theta\propto\lambda$; B: ratio inverted; C: assumes no change.' % (sf(sind(t0) * ratio), deg(tn)))

# M30 由第一級角求第二級角
t1 = 18.0; t2 = asind(2 * sind(t1))
mc(2, r'單色光垂直射向衍射光柵，第一級亮點的衍射角是 $18.0^\circ$。第二級亮點的衍射角是多少？',
   r'Monochromatic light is incident normally on a diffraction grating. The first-order spot is at $18.0^\circ$. What is the diffraction angle of the second-order spot?',
   '$%s$' % deg(t2), [r'$36.0^\circ$', '$%s$' % deg(2 * t2), '$%s$' % deg(atand(2 * tand(t1)))], 'A',
   r'$\sin\theta_2=2\sin\theta_1=2\sin18.0^\circ=%s$，$\theta_2=%s$。B：以為 $\theta\propto n$；C：兩邊第二級之間的角；D：誤用 $\tan\theta_2=2\tan\theta_1$。' % (sf(2 * sind(t1)), deg(t2)),
   r'$\sin\theta_2=2\sin\theta_1=2\sin18.0^\circ=%s$, $\theta_2=%s$. B: assumes $\theta\propto n$; C: angle between the two second-order beams; D: $\tan\theta_2=2\tan\theta_1$ wrongly used.' % (sf(2 * sind(t1)), deg(t2)))

# M31 敘述題：650 nm / 300 線
lam, N = 650e-9, 300; d = 1e-3 / N; r = d / lam
th = [asind(n * lam / d) for n in (1, 2)]
assert th[1] > 2 * th[0] and int(r) == 5
mc(2, r'波長 650 nm 的激光垂直射向每 mm 有 %d 條線的衍射光柵，平直的屏幕非常闊並與光柵平行。下列哪些敘述是正確的？\\(1) 第二級亮點的衍射角大於第一級的兩倍。\\(2) 第二級亮點與中央亮點在屏幕上的距離大於第一級的兩倍。\\(3) 屏幕上可看到第六級亮點。' % N,
   r'Laser light of wavelength 650 nm is incident normally on a grating with %d lines per mm. A very wide flat screen is parallel to the grating. Which of the following statements are correct?\\(1) The diffraction angle of the second-order spot is more than twice that of the first order.\\(2) The distance of the second-order spot from the central spot on the screen is more than twice that of the first-order spot.\\(3) The sixth-order spot can be seen on the screen.' % N,
   st('12'), [st('1'), st('2'), st('123')], 'B',
   r'$\theta_1=%s$，$\theta_2=%s$，大於 $2\theta_1$ (1)。$\tan\theta$ 增加得比 $\theta$ 快，所以 $y_2>2y_1$ (2)。$\dfrac{d}{\lambda}=%s$，最高級別是 5，沒有第六級 (3) 錯。' % (deg(th[0]), deg(th[1]), sf(r)),
   r'$\theta_1=%s$ and $\theta_2=%s$, more than $2\theta_1$ (1). $\tan\theta$ grows faster than $\theta$, so $y_2>2y_1$ (2). $\dfrac{d}{\lambda}=%s$, so the highest order is 5 and there is no sixth order: (3) is wrong.' % (deg(th[0]), deg(th[1]), sf(r)))

# M32 每英寸線數
Nin = 2540; d = 2.54e-2 / Nin
mc(2, r'一塊舊式衍射光柵上印有「每英寸 2540 條線」（1 英寸 = 2.54 cm）。光柵的縫距 $d$ 是多少？',
   r'An old diffraction grating is labelled "2540 lines per inch" (1 inch = 2.54 cm). What is the grating spacing $d$?',
   r'$%s$ m' % sci(d), [r'$%s$ m' % sci(d / 10), r'$%s$ m' % sci(1 / Nin), r'$%s$ m' % sci(d * 2.54)], 'C',
   r'$d=\dfrac{2.54\times10^{-2}}{2540}=%s$ m（即每 cm 1000 條線）。A：cm 與 mm 混淆；B：當作每 m 2540 條線；D：多乘了一次 2.54。' % sci(d),
   r'$d=\dfrac{2.54\times10^{-2}}{2540}=%s$ m (i.e. 1000 lines per cm). A: cm and mm confused; B: taken as 2540 lines per m; D: multiplied by 2.54 once more.' % sci(d))

# M33 紅綠兩束激光第一級亮點在屏幕上的距離（附圖）
N, Dd = 450, 1.50; d = 1e-3 / N
yr = Dd * tand(asind(650e-9 / d)); yg = Dd * tand(asind(520e-9 / d))
dy = yr - yg
mc(2, r'一支紅色激光（650 nm）及一支綠色激光（520 nm）同時垂直射向每 mm 有 %d 條線的衍射光柵的同一位置。屏幕與光柵平行，相距 1.50 m。下圖（俯視圖，不按比例）中 R 和 G 分別是紅光和綠光在中央亮點同一邊的第一級亮點。R 與 G 相距多遠？' % N,
   r'A red laser (650 nm) and a green laser (520 nm) are directed normally at the same point of a grating with %d lines per mm. The screen is parallel to the grating and 1.50 m from it. In the top view (not to scale), R and G are the first-order spots of red and green light on the same side of the central spot. How far apart are R and G?' % N,
   '%s m' % sf(dy), ['%s m' % sf(Dd * (650e-9 - 520e-9) / d), '%s m' % sf(2 * dy), '%s m' % sf(yr)], 'D',
   r'$d=%s$ m。紅：$\theta=%s$，$y_R=1.50\tan\theta=%s$ m；綠：$\theta=%s$，$y_G=%s$ m。RG $=%s$ m。A：用了小角度近似 $y=\dfrac{\lambda D}{d}$；B：計了兩邊；C：只是 OR。' % (sci(d), deg(asind(650e-9 / d)), sf(yr), deg(asind(520e-9 / d)), sf(yg), sf(dy)),
   r'$d=%s$ m. Red: $\theta=%s$, $y_R=1.50\tan\theta=%s$ m; green: $\theta=%s$, $y_G=%s$ m. RG $=%s$ m. A: small-angle formula $y=\dfrac{\lambda D}{d}$ used; B: both sides counted; C: this is OR only.' % (sci(d), deg(asind(650e-9 / d)), sf(yr), deg(asind(520e-9 / d)), sf(yg), sf(dy)),
   fig=scr(G(N), Dd, [0.80, 0.50], Dlab='1.50 m', plabs=('R', 'G'), src='X'))

# M34 由兩個第二級亮點的距離求 λ（附圖）
N, PP, Dd = 350, 1.10, 1.20; d = 1e-3 / N
t2 = atand(PP / 2 / Dd); lam = d * sind(t2) / 2
w1 = d * sind(atand(PP / Dd)) / 2; w2 = d * sind(t2); w3 = d * (PP / 2 / Dd) / 2
mc(2, r'激光垂直射向每 mm 有 %d 條線的衍射光柵。下圖（俯視圖，不按比例）中 Q 和 Q$^{\prime}$ 是中央亮點 O 兩邊的\textbf{第二級}亮點。激光的波長是多少？' % N,
   r'Laser light is incident normally on a grating with %d lines per mm. In the top view (not to scale), Q and Q$^{\prime}$ are the \textbf{second-order} spots on either side of the central spot O. What is the wavelength of the laser?' % N,
   '%s nm' % nm(lam), ['%s nm' % nm(w1), '%s nm' % nm(w2), '%s nm' % nm(w3)], 'A',
   r'$\tan\theta_2=\dfrac{1.10/2}{1.20}$，$\theta_2=%s$；$\lambda=\dfrac{d\sin\theta_2}{2}=\dfrac{(%s)\sin%s}{2}=%s$ nm。B：沒有把 QQ$^{\prime}$ 除以 2；C：誤用 $n=1$；D：把 $\dfrac{y}{D}$ 當作 $\sin\theta$。' % (deg(t2), sci(d), deg(t2), nm(lam)),
   r'$\tan\theta_2=\dfrac{1.10/2}{1.20}$, $\theta_2=%s$; $\lambda=\dfrac{d\sin\theta_2}{2}=%s$ nm. B: QQ$^{\prime}$ not halved; C: $n=1$ used; D: $\dfrac{y}{D}$ taken as $\sin\theta$.' % (deg(t2), nm(lam)),
   fig=scr(G(N), Dd, [PP / 2], Dlab='1.20 m', ylab=(0, '1.10 m'), both=True, plabs=('Q',)))

# M35 白光第二、三級光譜重疊的範圍
mc(2, r'白光（波長由 400 nm 至 700 nm）垂直射向一塊衍射光柵，屏幕足夠闊。在第二級光譜中，哪一段波長的光會與第三級光譜重疊？',
   r'White light (400 nm to 700 nm) is incident normally on a diffraction grating; the screen is wide enough. Which part of the second-order spectrum overlaps the third-order spectrum?',
   '600 nm 至 700 nm', ['400 nm 至 467 nm', '467 nm 至 700 nm', ('沒有重疊', 'there is no overlap')], 'B',
   r'第三級光譜由 $d\sin\theta=3(400)$ nm $=1200$ nm 開始；第二級光譜止於 $2(700)=1400$ nm。第二級中 $2\lambda\ge1200$ nm 的部分，即 $\lambda$ 由 600 nm 至 700 nm，與第三級重疊。結果與 $d$ 無關。',
   r'The third-order spectrum starts at $d\sin\theta=3(400)$ nm $=1200$ nm, while the second-order spectrum ends at $2(700)=1400$ nm. In the second order, the part with $2\lambda\ge1200$ nm, i.e. $\lambda$ from 600 nm to 700 nm, overlaps the third order. The result is independent of $d$.')
Q[-1]['opts_en'] = ['400 nm to 467 nm', '600 nm to 700 nm', '467 nm to 700 nm', 'there is no overlap']
Q[-1]['opts_zh'] = ['400 nm 至 467 nm', '600 nm 至 700 nm', '467 nm 至 700 nm', '沒有重疊']
CHECK[-2] = (Q[-1]['opts_zh'], '600 nm 至 700 nm', 'B'); CHECK[-1] = (Q[-1]['opts_en'], '600 nm to 700 nm', 'B')

# M36 由頻率求 θ
f, N = 4.62e14, 500; c = 3.0e8
lam = c / f; d = 1e-3 / N; t1 = asind(lam / d)
mc(2, r'一支激光筆發出頻率為 $4.62\times10^{14}$ Hz 的光，垂直射向每 mm 有 %d 條線的衍射光柵。第一級亮點的衍射角是多少？（真空中光速 $=3.0\times10^{8}$ m s$^{-1}$）' % N,
   r'A laser pointer emits light of frequency $4.62\times10^{14}$ Hz, which is incident normally on a grating with %d lines per mm. What is the diffraction angle of the first-order spot? (Speed of light in vacuum $=3.0\times10^{8}$ m s$^{-1}$)' % N,
   '$%s$' % deg(t1), ['$%s$' % deg(atand(lam / d)), '$%s$' % deg(asind(2 * lam / d)), '$%s$' % deg(asind(lam / d / 1.0) / 2)], 'B',
   r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^8}{4.62\times10^{14}}=%s$ m；$\sin\theta=\dfrac{\lambda}{d}=%s$，$\theta=%s$。A：誤用 $\tan\theta$；C：誤用 $n=2$；D：把角除以 2（以為是兩邊光束的夾角）。' % (sci(lam), sf(lam / d), deg(t1)),
   r'$\lambda=\dfrac{c}{f}=%s$ m; $\sin\theta=\dfrac{\lambda}{d}=%s$, $\theta=%s$. A: $\tan\theta$ used; C: $n=2$ used; D: angle halved (taken as the angle between two beams).' % (sci(lam), sf(lam / d), deg(t1)))

# M37 光柵在自身平面轉 90°
mc(2, r'激光垂直射向一塊衍射光柵，光柵的線是垂直的，屏幕上的亮點排成一條水平線。若把光柵在它自己的平面內轉 $90^\circ$（使線變成水平），激光仍垂直射向光柵，屏幕上的圖樣會怎樣？',
   r'Laser light is incident normally on a grating whose lines are vertical, and the spots on the screen lie along a horizontal line. The grating is rotated through $90^\circ$ in its own plane so that the lines become horizontal, with the laser still normal to it. What happens to the pattern?',
   ('亮點改為排成一條垂直線，間距不變', 'The spots now lie along a vertical line with the same spacing.'),
   [('只剩下中央亮點', 'Only the central spot remains.'),
    ('亮點仍排成水平線，但間距加倍', 'The spots still lie along a horizontal line but twice as far apart.'),
    ('圖樣完全不變', 'The pattern is unchanged.')], 'D',
   r'光在垂直於狹縫的方向衍射。線轉成水平後，衍射在垂直方向發生，亮點改為排成垂直線；$d$ 及 $\lambda$ 不變，所以衍射角及間距不變。',
   r'Light is diffracted in the direction perpendicular to the slits. With horizontal lines, the spreading is vertical, so the spots lie on a vertical line. $d$ and $\lambda$ are unchanged, so the angles and spacing are unchanged.')

# M38 換波長後 y1（附圖）
Dd, y1, k = 1.20, 0.250, 1.5
t1 = atand(y1 / Dd); sn = sind(t1) * k; yn = Dd * tand(asind(sn))
mc(2, r'激光垂直射向衍射光柵，屏幕與光柵相距 1.20 m。下圖（俯視圖，不按比例）中 P 是第一級亮點，OP = 0.250 m。若改用波長為原來 1.5 倍的激光，其他不變，新的第一級亮點與 O 相距多遠？',
   r'Laser light is incident normally on a grating with the screen 1.20 m away. In the top view (not to scale), P is the first-order spot and OP = 0.250 m. A laser with 1.5 times the original wavelength is then used, all else unchanged. How far is the new first-order spot from O?',
   '%s m' % sf(yn), ['%s m' % sf(y1 * k), '%s m' % sf(y1 / k), '%s m' % sf(Dd * sn)], 'A',
   r'原來 $\theta_1=\tan^{-1}\dfrac{0.250}{1.20}=%s$；新的 $\sin\theta=1.5\sin%s=%s$，$\theta=%s$；$y=1.20\tan\theta=%s$ m。B：以為 $y\propto\lambda$（大角度時不成立）；C：比例倒轉；D：把 $\sin\theta$ 當作 $\tan\theta$。' % (deg(t1), deg(t1), sf(sn), deg(asind(sn)), sf(yn)),
   r'Originally $\theta_1=\tan^{-1}\dfrac{0.250}{1.20}=%s$; now $\sin\theta=1.5\sin%s=%s$, $\theta=%s$; $y=1.20\tan\theta=%s$ m. B: assumes $y\propto\lambda$ (not valid at large angles); C: ratio inverted; D: $\sin\theta$ taken as $\tan\theta$.' % (deg(t1), deg(t1), sf(sn), deg(asind(sn)), sf(yn)),
   fig=scr(G(), Dd, [y1], Dlab='1.20 m', ylab=(0, '0.250 m')))

# M39 為何光柵亮點銳利
mc(2, r'與雙縫比較，衍射光柵產生的亮點非常窄而銳利。以下哪一項最能解釋這現象？',
   r'Compared with a double slit, a diffraction grating produces very narrow, sharp bright spots. Which of the following best explains this?',
   ('光柵有大量狹縫；方向稍為偏離亮點的位置，來自眾多狹縫的光便會互相抵消', 'A grating has a great many slits; slightly away from a bright direction, the light from the many slits cancels out.'),
   [('光柵的狹縫比雙縫的闊', 'The slits of a grating are wider than those of a double slit.'),
    ('光柵只讓一種波長的光通過', 'A grating lets only one wavelength through.'),
    ('光柵與屏幕的距離較短', 'The grating is closer to the screen.')], 'B',
   r'只有在 $d\sin\theta=n\lambda$ 的方向，所有狹縫的光才全部同相；方向稍為改變，眾多狹縫之間的相位差累積，光便互相抵消，所以亮點很窄。光柵的狹縫並不較闊，也不會篩選波長。',
   r'Only in the directions where $d\sin\theta=n\lambda$ is the light from all the slits in phase. A slight change in direction makes the phase differences build up across the many slits so that the light cancels, hence narrow spots. The slits are not wider, and a grating does not filter wavelengths.')

# M40 sinθ1 對 N 的線圖
mc(2, r'一名學生用同一支激光，換上不同的衍射光柵，量度第一級亮點的衍射角 $\theta_1$。若他畫出 $\sin\theta_1$ 對光柵每 mm 線數 $N$ 的線圖，線圖最可能是',
   r'Using the same laser, a student uses gratings with different numbers of lines per mm, $N$, and measures the first-order diffraction angle $\theta_1$. If he plots $\sin\theta_1$ against $N$, the graph is most likely',
   ('一條通過原點的直線', 'a straight line through the origin'),
   [('一條不通過原點的直線', 'a straight line not through the origin'),
    (r'一條曲線，$\sin\theta_1$ 隨 $N$ 增加而減少', r'a curve with $\sin\theta_1$ decreasing as $N$ increases'),
    ('一條水平直線', 'a horizontal straight line')], 'C',
   r'$d=\dfrac{1}{N}$（以 mm 計），$\sin\theta_1=\dfrac{\lambda}{d}=\lambda N$（$\lambda$ 以 mm 計），所以 $\sin\theta_1\propto N$，線圖是通過原點的直線，斜率等於 $\lambda$。',
   r'$d=\dfrac{1}{N}$ (in mm), so $\sin\theta_1=\dfrac{\lambda}{d}=\lambda N$ ($\lambda$ in mm). Hence $\sin\theta_1\propto N$: a straight line through the origin with slope $\lambda$.')

# ---------------- MC 難 ----------------
# M41 兩種波長重合的位置數目
N = 250; d = 1e-3 / N
co = [m for m in range(1, 50) if m * 3000e-9 <= d]
pos = [asind(m * 3000e-9 / d) for m in co if m * 3000e-9 < d]
assert len(pos) == 1
mc(3, r'一束含有 500 nm 及 600 nm 兩種波長的光垂直射向每 mm 有 %d 條線的衍射光柵，屏幕非常闊。除中央亮線外，屏幕上共有多少個位置同時出現兩種顏色的亮線？' % N,
   r'A beam containing wavelengths 500 nm and 600 nm is incident normally on a grating with %d lines per mm; the screen is very wide. Apart from the central line, at how many positions on the screen do bright lines of both colours coincide?' % N,
   '2', ['0', '1', '4'], 'D',
   r'重合時 $n_1(500)=n_2(600)$，最小的公倍數是 3000 nm（500 nm 第 6 級、600 nm 第 5 級）。$d=4000$ nm，$\sin\theta=\dfrac{3000}{4000}=0.75$，$\theta=%s$；下一個 6000 nm 大於 $d$，不存在。所以每邊 1 個，共 2 個。A：以為 $d<3000$ nm；B：只計一邊；C：多計了 6000 nm。' % deg(pos[0]),
   r'Coincidence requires $n_1(500)=n_2(600)$; the smallest common value is 3000 nm (6th order of 500 nm, 5th order of 600 nm). $d=4000$ nm, so $\sin\theta=0.75$, $\theta=%s$; the next value, 6000 nm, exceeds $d$. So there is 1 position on each side, 2 in total. B: one side only; C: 6000 nm wrongly counted.' % deg(pos[0]))

# M42 平直屏幕闊度有限
lam, N, Dd, half = 650e-9, 300, 0.45, 0.50
d = 1e-3 / N; tm = atand(half / Dd)
angs = [asind(n * lam / d) for n in range(1, int(d / lam) + 1)]
nv = len([a for a in angs if a <= tm])
assert nv == 3 and int(d / lam) == 5
mc(3, r'波長 650 nm 的激光垂直射向每 mm 有 %d 條線的衍射光柵。一塊闊 1.00 m 的平直屏幕與光柵平行，相距 0.45 m，中央亮點在屏幕正中。屏幕上共有多少個亮點？' % N,
   r'Laser light of wavelength 650 nm is incident normally on a grating with %d lines per mm. A flat screen 1.00 m wide is parallel to the grating and 0.45 m from it, with the central spot at its middle. How many spots are there on the screen?' % N,
   '7', ['11', '9', '5'], 'A',
   r'$\dfrac{d}{\lambda}=%s$，最高級別 5。屏幕每邊 0.50 m，可接收的最大角 $=\tan^{-1}\dfrac{0.50}{0.45}=%s$。各級角度：%s。只有第 1 至 3 級落在屏幕上，亮點數 $=7$。B：沒有考慮屏幕闊度；C：以為第 4 級也在屏幕上。' % (sf(d / lam), deg(tm), '、'.join('$%s$' % deg(a) for a in angs)),
   r'$\dfrac{d}{\lambda}=%s$, highest order 5. Each half of the screen is 0.50 m, so the largest angle received is $\tan^{-1}\dfrac{0.50}{0.45}=%s$. The orders are at %s. Only orders 1 to 3 fall on the screen: 7 spots. B: screen width ignored; C: the 4th order wrongly included.' % (sf(d / lam), deg(tm), ', '.join('$%s$' % deg(a) for a in angs)))

# M43 d/λ 剛好是整數
mc(3, r'波長 450 nm 的光垂直射向縫距 $d=1.80\ \mu$m 的衍射光柵，屏幕非常闊。屏幕上可看到多少個亮點？',
   r'Light of wavelength 450 nm is incident normally on a grating of spacing $d=1.80\ \mu$m; the screen is very wide. How many spots can be seen?',
   '7', ['9', '8', '4'], 'B',
   r'$\dfrac{d}{\lambda}=\dfrac{1.80\times10^{-6}}{450\times10^{-9}}=4.00$。第 4 級需要 $\sin\theta=1$，即 $\theta=90^\circ$，光沿光柵表面前進，不會射到屏幕上。所以最高可見級別是 3，亮點數 $=2(3)+1=7$。A：把第 4 級也計入。',
   r'$\dfrac{d}{\lambda}=\dfrac{1.80\times10^{-6}}{450\times10^{-9}}=4.00$. The 4th order would need $\sin\theta=1$, i.e. $\theta=90^\circ$, travelling along the grating surface, so it does not reach the screen. The highest visible order is 3: $2(3)+1=7$ spots. A: the 4th order wrongly included.')

# M44 在水中量得角，求空氣中波長
N, t, nw = 500, 15.0, 1.33
d = 1e-3 / N; lw = d * sind(t); la = lw * nw
mc(3, r'一塊每 mm 有 %d 條線的衍射光柵及屏幕都浸在水中（水的折射率 = 1.33）。激光從水中垂直射向光柵，量得第一級亮點的衍射角是 $15.0^\circ$。這激光在空氣中的波長是多少？' % N,
   r'A grating with %d lines per mm and a screen are both immersed in water (refractive index 1.33). Laser light in the water is incident normally on the grating and the first-order spot is at $15.0^\circ$. What is the wavelength of this laser light in air?' % N,
   '%s nm' % nm(la), ['%s nm' % nm(lw), '%s nm' % nm(lw / nw), '%s nm' % nm(d * tand(t) * nw)], 'C',
   r'水中波長 $\lambda_w=d\sin\theta=\dfrac{1\times10^{-3}}{%d}\sin15.0^\circ=%s$ nm；空氣中 $\lambda=1.33\lambda_w=%s$ nm。A：只是水中波長；B：除以 1.33；D：誤用 $\tan\theta$。' % (N, nm(lw), nm(la)),
   r'Wavelength in water $\lambda_w=d\sin\theta=%s$ nm; in air $\lambda=1.33\lambda_w=%s$ nm. A: wavelength in water only; B: divided by 1.33; D: $\tan\theta$ used.' % (nm(lw), nm(la)))

# M45 敘述題（難）
lam, N, nw = 600e-9, 500, 1.33
d = 1e-3 / N; t1 = asind(lam / d); t2 = asind(2 * lam / d)
nwat = int(d / (lam / nw))
assert t2 - t1 > t1 and 2 * nwat + 1 == 9
mc(3, r'波長 600 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。下列哪些敘述是正確的？\\(1) 平直屏幕上，第二級亮點與中央亮點的距離大於第一級的兩倍。\\(2) 第一級與第二級光束之間的夾角，大於中央與第一級光束之間的夾角。\\(3) 若把整套裝置浸入水中（折射率 1.33），非常闊的屏幕上的亮點總數會變為 9。' % N,
   r'Light of wavelength 600 nm is incident normally on a grating with %d lines per mm. Which of the following statements are correct?\\(1) On a flat screen, the second-order spot is more than twice as far from the central spot as the first-order spot.\\(2) The angle between the first- and second-order beams is larger than that between the central and first-order beams.\\(3) If the whole set-up is immersed in water (refractive index 1.33), the total number of spots on a very wide screen becomes 9.' % N,
   st('123'), [st('1'), st('12'), st('23')], 'D',
   r'$\theta_1=%s$，$\theta_2=%s$。(1) $\tan%s>2\tan%s$，正確。(2) $\theta_2-\theta_1=%s>%s$，正確。(3) 水中 $\lambda=\dfrac{600}{1.33}=%s$ nm，$\dfrac{d}{\lambda}=%s$，最高級別 4，亮點 9 個，正確。' % (deg(t1), deg(t2), deg(t2), deg(t1), deg(t2 - t1), deg(t1), nm(lam / nw), sf(d / (lam / nw))),
   r'$\theta_1=%s$, $\theta_2=%s$. (1) $\tan%s>2\tan%s$: correct. (2) $\theta_2-\theta_1=%s>%s$: correct. (3) In water $\lambda=\dfrac{600}{1.33}=%s$ nm, $\dfrac{d}{\lambda}=%s$, highest order 4, 9 spots: correct.' % (deg(t1), deg(t2), deg(t2), deg(t1), deg(t2 - t1), deg(t1), nm(lam / nw), sf(d / (lam / nw))))

# M46 小角度近似的錯誤
N, lam, Dd = 600, 633e-9, 1.00
d = 1e-3 / N; y_ap = lam * Dd / d; y = Dd * tand(asind(lam / d))
mc(3, r'波長 633 nm 的激光垂直射向每 mm 有 %d 條線的衍射光柵，屏幕與光柵平行，相距 1.00 m。一名學生用雙縫公式 $y=\dfrac{\lambda D}{d}$ 計算第一級亮點與中央亮點的距離，得 %s m。實際的距離是多少？' % (N, sf(y_ap)),
   r'Laser light of wavelength 633 nm is incident normally on a grating with %d lines per mm; the screen is parallel to the grating, 1.00 m away. A student uses the double-slit formula $y=\dfrac{\lambda D}{d}$ and obtains %s m for the distance of the first-order spot from the central spot. What is the actual distance?' % (N, sf(y_ap)),
   '%s m' % sf(y), ['%s m' % sf(y_ap), '%s m' % sf(2 * y_ap), '%s m' % sf(2 * y)], 'A',
   r'$\sin\theta=\dfrac{\lambda}{d}=%s$，$\theta=%s$，角度大，不可用小角度近似。$y=D\tan\theta=%s$ m。B：學生的錯誤答案（相當於以 $\sin\theta$ 代替 $\tan\theta$）；C、D：兩邊第一級亮點的距離。' % (sf(lam / d), deg(asind(lam / d)), sf(y)),
   r'$\sin\theta=\dfrac{\lambda}{d}=%s$, $\theta=%s$: the angle is large, so the small-angle approximation fails. $y=D\tan\theta=%s$ m. B: the answer the student obtained (using $\sin\theta$ for $\tan\theta$); C, D: distance between the two first-order spots.' % (sf(lam / d), deg(asind(lam / d)), sf(y)))

# M47 兩邊第一級夾角 → 兩邊第二級夾角（附圖）
a1 = 40.0; t2 = asind(2 * sind(a1 / 2)); a2 = 2 * t2
mc(3, r'單色光垂直射向衍射光柵。下圖顯示兩邊的第一級光束之間的夾角是 $40.0^\circ$（不按比例）。兩邊的第二級光束之間的夾角是多少？',
   r'Monochromatic light is incident normally on a grating. The figure (not to scale) shows that the angle between the two first-order beams is $40.0^\circ$. What is the angle between the two second-order beams?',
   '$%s$' % deg(a2), [r'$80.0^\circ$', '$%s$' % deg(t2), '$%s$' % deg(2 * atand(2 * tand(a1 / 2)))], 'B',
   r'$\theta_1=20.0^\circ$；$\sin\theta_2=2\sin20.0^\circ=%s$，$\theta_2=%s$；夾角 $=2\theta_2=%s$。A：以為角與 $n$ 成正比；C：只計一邊；D：誤用 $\tan\theta_2=2\tan\theta_1$。' % (sf(2 * sind(20)), deg(t2), deg(a2)),
   r'$\theta_1=20.0^\circ$; $\sin\theta_2=2\sin20.0^\circ=%s$, $\theta_2=%s$; angle $=2\theta_2=%s$. A: assumes angle $\propto n$; C: one side only; D: $\tan\theta_2=2\tan\theta_1$ wrongly used.' % (sf(2 * sind(20)), deg(t2), deg(a2)),
   fig=beam(G(), orders=[(1, 20.0)], both=True, between=r'$40.0^\circ$'))

# M48 完整光譜的級數
N = 600; d = 1e-3 / N; k = int(d / 700e-9)
assert k == 2
mc(3, r'白光（波長由 400 nm 至 700 nm）垂直射向每 mm 有 %d 條線的衍射光柵，屏幕非常闊。在中央亮紋每一邊，可看到多少級\textbf{完整}的可見光光譜？' % N,
   r'White light (400 nm to 700 nm) is incident normally on a grating with %d lines per mm; the screen is very wide. On each side of the central fringe, how many \textbf{complete} orders of the visible spectrum can be seen?' % N,
   '2', ['1', '3', '4'], 'C',
   r'完整光譜需要紅端（700 nm）也出現：$n\le\dfrac{d}{700\times10^{-9}}=%s$，所以每邊有 2 級完整光譜。B：第 3 級只有 400 nm 至 %s nm 的部分，並不完整；D：以 400 nm 計 $\dfrac{d}{\lambda}=%s$ 得 4。' % (sf(d / 700e-9), sf(d / 3 * 1e9), sf(d / 400e-9)),
   r'A complete spectrum needs the red end (700 nm) as well: $n\le\dfrac{d}{700\times10^{-9}}=%s$, so 2 complete orders on each side. B: the 3rd order contains only 400 nm to %s nm and is incomplete; D: using 400 nm gives $\dfrac{d}{\lambda}=%s$, i.e. 4.' % (sf(d / 700e-9), sf(d / 3 * 1e9), sf(d / 400e-9)))

# M49 先求未知波長再求亮點數
lx = 3 * 420 / 2; N = 400; d = 1e-3 / N; r = d / (lx * 1e-9)
assert int(r) == 3
mc(3, r'一束含有 420 nm 紫光及未知波長光 X 的光垂直射向每 mm 有 %d 條線的衍射光柵。紫光的第三級亮線與 X 的第二級亮線出現在同一方向。若只用 X 照射這光柵，非常闊的屏幕上共有多少個亮點？' % N,
   r'A beam containing violet light of 420 nm and light X of unknown wavelength is incident normally on a grating with %d lines per mm. The third-order violet line and the second-order line of X are in the same direction. If X alone is used with this grating, how many spots appear on a very wide screen?' % N,
   '7', ['5', '9', '8'], 'D',
   r'$2\lambda_X=3(420)$，$\lambda_X=%d$ nm。$\dfrac{d}{\lambda_X}=\dfrac{2500}{%d}=%s$，最高級別 3，亮點數 $=7$。A：以為最高級別是 2（即題中所見的級別）；B：把 %s 進位成 4；C：把 %s 進位成 4 而且漏了中央亮點。' % (lx, lx, sf(r), sf(r), sf(r)),
   r'$2\lambda_X=3(420)$, $\lambda_X=%d$ nm. $\dfrac{d}{\lambda_X}=\dfrac{2500}{%d}=%s$, highest order 3, 7 spots. A: highest order taken as 2; B: %s rounded up to 4; C: rounded up to 4 and the central spot missed.' % (lx, lx, sf(r), sf(r)))

# M50 求屏幕距離使兩色亮點相距 5.0 cm
N = 300; d = 1e-3 / N
tb, tr = tand(asind(450e-9 / d)), tand(asind(650e-9 / d))
Dd = 0.050 / (tr - tb); Dw = 0.050 / ((650e-9 - 450e-9) / d)
mc(3, r'一束含有 450 nm 藍光及 650 nm 紅光的光垂直射向每 mm 有 %d 條線的衍射光柵。要令屏幕上同一邊的藍光及紅光第一級亮點相距 5.0 cm，平直屏幕與光柵的距離應是多少？' % N,
   r'A beam containing 450 nm blue light and 650 nm red light is incident normally on a grating with %d lines per mm. For the first-order blue and red spots on the same side to be 5.0 cm apart on a flat screen, how far should the screen be from the grating?' % N,
   '%s m' % sf(Dd), ['%s m' % sf(Dw), '%s m' % sf(Dd / 2), '%s m' % sf(Dd * 2)], 'A',
   r'$y=D\tan\theta$：$\tan\theta_{\text{紅}}=%s$，$\tan\theta_{\text{藍}}=%s$。$D(%s-%s)=0.050$，$D=%s$ m。B：以 $\sin\theta$ 代替 $\tan\theta$；C、D：多除或多乘了 2。' % (sf(tr, 4), sf(tb, 4), sf(tr, 4), sf(tb, 4), sf(Dd)),
   r'$y=D\tan\theta$: $\tan\theta_{\text{red}}=%s$, $\tan\theta_{\text{blue}}=%s$. $D(%s-%s)=0.050$, $D=%s$ m. B: $\sin\theta$ used instead of $\tan\theta$; C, D: wrongly halved or doubled.' % (sf(tr, 4), sf(tb, 4), sf(tr, 4), sf(tb, 4), sf(Dd)))

# =====================================================================
# SQ（30）
# =====================================================================

# Q1 易：光柵闊度及總線數（附圖）
w, Nt, lam = 2.5e-2, 15000, 543e-9
d = w / Nt; x = lam / d; t1 = asind(x); r = d / lam; k = int(r)
sq(1, r'一塊衍射光柵闊 2.5 cm，共刻有 15000 條線。波長 543 nm 的綠色激光垂直射向光柵，如下圖所示（不按比例）。',
   r'A diffraction grating 2.5 cm wide has 15000 lines ruled on it. Green laser light of wavelength 543 nm is incident normally on it, as shown (not to scale).',
   [P(1, 2, r'求光柵的縫距 $d$。', r'Find the grating spacing $d$.',
      r'$d=\dfrac{2.5\times10^{-2}}{15000}=%s$ m \quad 1A' % sci(d), r'$d=\dfrac{2.5\times10^{-2}}{15000}=%s$ m \quad 1A' % sci(d), '1A'),
    P(2, 3, r'求圖中的衍射角 $\theta$。', r'Find the diffraction angle $\theta$ in the figure.',
      r'$(%s)\sin\theta=1\times(543\times10^{-9})$ \quad 1M\\$\theta=%s$ \quad 1A' % (sci(d), deg(t1)),
      r'$(%s)\sin\theta=1\times(543\times10^{-9})$ \quad 1M\\$\theta=%s$ \quad 1A' % (sci(d), deg(t1)), '1M+1A'),
    P(2, 3, r'若光柵後的屏幕非常闊，屏幕上共有多少個亮點？', r'If the screen behind the grating is very wide, how many spots are there in total?',
      r'$n\le\dfrac{d}{\lambda}=%s$，最高級別 %d \quad 1M\\亮點數 $=2(%d)+1=%d$ \quad 1A' % (sf(r), k, k, 2 * k + 1),
      r'$n\le\dfrac{d}{\lambda}=%s$, highest order %d \quad 1M\\number of spots $=2(%d)+1=%d$ \quad 1A' % (sf(r), k, k, 2 * k + 1), '1M+1A')],
   fig=beam(('衍射光柵\\\\（闊 2.5 cm，15000 條線）', 'grating\\\\(2.5 cm wide, 15000 lines)'), lam='543 nm', orders=[(1, t1)], theta=r'$\theta$'))

# Q2 易：只見 5 個亮點（附圖）
lam = 650e-9
dlo, dhi = 2 * lam, 3 * lam
Nhi, Nlo = 1e-3 / dlo, 1e-3 / dhi
sq(1, r'波長 650 nm 的激光垂直射向一塊線數不明的衍射光柵。在一塊非常闊的屏幕上只看到五個亮點 A 至 E，如下圖所示（正面看，不按比例）。',
   r'Laser light of wavelength 650 nm is incident normally on a grating with an unknown number of lines. Only five spots, A to E, are seen on a very wide screen, as shown (front view, not to scale).',
   [P(1, 1, r'哪兩個亮點是第二級亮點？', r'Which two spots are the second-order spots?',
      r'A 和 E \quad 1', r'A and E \quad 1', '1'),
    P(2, 3, r'解釋為何屏幕上沒有第三級亮點。', r'Explain why there is no third-order spot on the screen.',
      r'第三級需要 $\sin\theta=\dfrac{3\lambda}{d}$ \quad 1\\對這光柵 $3\lambda>d$，$\sin\theta$ 會大於 1，所以不存在 \quad 1',
      r'The third order needs $\sin\theta=\dfrac{3\lambda}{d}$ \quad 1\\For this grating $3\lambda>d$, so $\sin\theta$ would exceed 1; it cannot exist \quad 1', '1+1'),
    P(3, 4, r'由此求光柵每 mm 線數的範圍。', r'Hence find the range of the number of lines per mm of the grating.',
      r'$2\lambda\le d<3\lambda$ \quad 1M\\$%s\ \mu\text{m}\le d<%s\ \mu\text{m}$ \quad 1A\\每 mm 線數大於 %d 而不多於 %d \quad 1A' % (sf(dlo * 1e6), sf(dhi * 1e6), int(Nlo), int(Nhi)),
      r'$2\lambda\le d<3\lambda$ \quad 1M\\$%s\ \mu\text{m}\le d<%s\ \mu\text{m}$ \quad 1A\\more than %d and at most %d lines per mm \quad 1A' % (sf(dlo * 1e6), sf(dhi * 1e6), int(Nlo), int(Nhi)), '1M+1A+1A'),
    P(2, 3, r'改用波長較短的激光照射同一塊光柵，屏幕上的亮點數目會否減少？解釋你的答案。', r'If a laser of shorter wavelength is used with the same grating, could the number of spots decrease? Explain.',
      r'不會 \quad 1\\$\lambda$ 減小，$\dfrac{d}{\lambda}$ 增大，最高級別只會增加或不變 \quad 1',
      r'No \quad 1\\A smaller $\lambda$ gives a larger $\dfrac{d}{\lambda}$, so the highest order can only increase or stay the same \quad 1', '1+1')],
   fig=spots([-3.6, -1.5, 0, 1.5, 3.6], ['A', 'B', 'C', 'D', 'E'], cap=('屏幕（正面看）', 'screen (front view)')))

# Q3 易：牆上亮點（附圖）
N, PP, Dd = 380, 1.10, 2.40
d = 1e-3 / N; t = atand(PP / 2 / Dd); lam = d * sind(t)
sq(1, r'一名學生把激光垂直射向每 mm 有 %d 條線的衍射光柵，亮點落在一幅與光柵平行、相距 2.40 m 的白牆上。P 和 P$^{\prime}$ 是兩個第一級亮點，相距 1.10 m（見俯視圖，不按比例）。' % N,
   r'A student directs a laser beam normally at a grating with %d lines per mm. The spots fall on a white wall parallel to the grating and 2.40 m from it. P and P$^{\prime}$ are the two first-order spots, 1.10 m apart (see the top view, not to scale).' % N,
   [P(2, 3, r'求第一級亮點的衍射角。', r'Find the diffraction angle of the first-order spots.',
      r'$\tan\theta=\dfrac{1.10/2}{2.40}$ \quad 1M\\$\theta=%s$ \quad 1A' % deg(t), r'$\tan\theta=\dfrac{1.10/2}{2.40}$ \quad 1M\\$\theta=%s$ \quad 1A' % deg(t), '1M+1A'),
    P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser.',
      r'$\lambda=d\sin\theta=\dfrac{1\times10^{-3}}{%d}\sin%s$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (N, deg(t), sci(lam), nm(lam)),
      r'$\lambda=d\sin\theta=\dfrac{1\times10^{-3}}{%d}\sin%s$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (N, deg(t), sci(lam), nm(lam)), '1M+1A'),
    P(2, 3, r'若把光柵移到離牆 1.20 m 的位置，PP$^{\prime}$ 變成多少？激光的波長會否改變？', r'If the grating is moved to 1.20 m from the wall, what does PP$^{\prime}$ become? Does the wavelength of the laser change?',
      r'$\theta$ 不變，PP$^{\prime}=2(1.20)\tan%s=%s$ m \quad 1A\\波長不變（由光源決定） \quad 1' % (deg(t), sf(2 * 1.20 * tand(t))),
      r'$\theta$ is unchanged, PP$^{\prime}=2(1.20)\tan%s=%s$ m \quad 1A\\The wavelength is unchanged (set by the source) \quad 1' % (deg(t), sf(2 * 1.20 * tand(t))), '1A+1')],
   fig=scr(G(N), Dd, [PP / 2], Dlab='2.40 m', ylab=(0, '1.10 m'), both=True))

# Q4 易：雙縫與光柵圖樣比較（附圖）
def two_pat():
    out = []
    for i in range(2):
        b = r'\draw (-4.6,0.9) rectangle (4.6,2.1); \node[left] at (-4.7,1.5) {X};'
        for k in range(-8, 9):
            b += r'\fill[gray!60] (%.3f,1.05) rectangle (%.3f,1.95);' % (k * 0.5 - 0.12, k * 0.5 + 0.12)
        b += r'\draw (-4.6,-0.6) rectangle (4.6,0.6); \node[left] at (-4.7,0) {Y};'
        for x in (-3.9, -1.6, 0, 1.6, 3.9):
            b += r'\fill (%.3f,0) circle (2.4pt);' % x
        b += r'\node[below,font=\footnotesize] at (0,-0.7) {%s};' % ('兩塊屏幕（正面看，同一比例）', 'two screens (front view, same scale)')[i]
        out.append(tz(b))
    return tuple(out)
sq(1, r'同一支激光先後照射一個雙縫及一塊衍射光柵，屏幕與縫的距離相同。下圖的 X 及 Y 是兩次在屏幕上得到的圖樣（灰色及黑點為亮處）。',
   r'The same laser illuminates a double slit and then a diffraction grating, with the same distance to the screen. X and Y below are the two patterns obtained (grey bands and black dots are bright).',
   [P(1, 2, r'哪一個圖樣是由衍射光柵產生的？', r'Which pattern is produced by the diffraction grating?',
      r'Y \quad 1', r'Y \quad 1', '1'),
    P(2, 3, r'寫出兩項由圖可見、光柵圖樣與雙縫圖樣的分別。', r'State two differences between the grating pattern and the double-slit pattern seen in the figure.',
      r'光柵的亮點分得很開（角間距大）／亮點數目少 \quad 1\\光柵的亮點細小而銳利，亮點之間是大片暗區 \quad 1',
      r'The grating spots are widely separated (large angular spacing) / fewer bright spots \quad 1\\The grating spots are small and sharp, with wide dark regions between them \quad 1', '1+1'),
    P(2, 3, r'解釋為何光柵的亮點比雙縫的亮紋亮得多。', r'Explain why the grating spots are much brighter than the double-slit fringes.',
      r'光柵有大量狹縫，通過的光較多 \quad 1\\在亮點方向，所有狹縫的光同相疊加（建設性干涉），能量集中在細小的亮點 \quad 1',
      r'The grating has a great many slits, so more light passes through \quad 1\\In the bright directions the light from all slits adds in phase (constructive interference), so the energy is concentrated in small spots \quad 1', '1+1')],
   fig=two_pat())

# Q5 易：白光光譜（附圖）
def spec_fig():
    out = []
    for i in range(2):
        b = r'\draw (-5.2,-0.7) rectangle (5.2,0.7);'
        b += r'\draw (-0.13,-0.5) rectangle (0.13,0.5); \node[above] at (0,0.7) {W};'
        b += r'\shade[left color=gray!10,right color=gray!70] (1.6,-0.5) rectangle (3.4,0.5);'
        b += r'\shade[left color=gray!70,right color=gray!10] (-3.4,-0.5) rectangle (-1.6,0.5);'
        b += r'\node[above] at (1.6,0.7) {X}; \node[above] at (3.4,0.7) {Y};'
        b += r'\node[below,font=\footnotesize] at (0,-0.8) {%s};' % ('屏幕（正面看，不按比例）', 'screen (front view, not to scale)')[i]
        out.append(tz(b))
    return tuple(out)
N = 300; d = 1e-3 / N
ty, tx = asind(700e-9 / d), asind(400e-9 / d)
sq(1, r'一束狹窄的白光（波長由 400 nm 至 700 nm）垂直射向每 mm 有 %d 條線的衍射光柵。下圖顯示屏幕上的中央亮紋 W 及兩旁的第一級光譜，X 和 Y 是右邊光譜的兩端。' % N,
   r'A narrow beam of white light (400 nm to 700 nm) is incident normally on a grating with %d lines per mm. The figure shows the central fringe W and the first-order spectra on either side; X and Y are the two ends of the right-hand spectrum.' % N,
   [P(2, 3, r'X 端和 Y 端哪一端較接近 W？指出該端的顏色，並用 $d\sin\theta=n\lambda$ 解釋。',
      r'Which end, X or Y, is nearer to W? State the colour at that end and explain using $d\sin\theta=n\lambda$.',
      r'X 端較接近 W，是紫色 \quad 1\\第一級 $\sin\theta=\dfrac{\lambda}{d}$，紫光波長最短，所以衍射角最小 \quad 1',
      r'End X is nearer to W and it is violet \quad 1\\For the first order $\sin\theta=\dfrac{\lambda}{d}$; violet light has the shortest wavelength, so its diffraction angle is the smallest \quad 1', '1+1'),
    P(2, 3, r'在光柵前放一塊紅色濾光片。描述屏幕上 W 的位置及兩旁第一級光譜的位置會看到甚麼。',
      r'A red filter is placed in front of the grating. Describe what is seen on the screen at the position of W and at the positions of the first-order spectra.',
      r'W 變成紅色 \quad 1\\兩旁各只剩一段窄的紅色光帶，位於原來光譜靠 Y 的一端（紅色端），光譜其餘部分變暗 \quad 1',
      r'W becomes red \quad 1\\On each side only a narrow red band remains, at the end of the original spectrum near Y (the red end); the rest of the spectrum becomes dark \quad 1', '1+1'),
    P(2, 3, r'求 X 端的衍射角。', r'Find the diffraction angle of end X.',
      r'$\sin\theta=\dfrac{400\times10^{-9}}{%s}$ \quad 1M\\$\theta=%s$ \quad 1A' % (sci(d), deg(tx)),
      r'$\sin\theta=\dfrac{400\times10^{-9}}{%s}$ \quad 1M\\$\theta=%s$ \quad 1A' % (sci(d), deg(tx)), '1M+1A')],
   fig=spec_fig())

# Q6 易：三塊光柵數據表（附表）
rows6 = [(300, 11.0), (500, 18.6), (600, 22.5)]
lams6 = [sind(t) / (N * 1e3) for N, t in rows6]
avg6 = sum(float(nm(x)) for x in lams6) / 3
sq(1, r'一名學生用同一支激光，先後垂直射向三塊不同的衍射光柵，量得第一級亮點的衍射角 $\theta_1$，結果如下表。',
   r'A student directs the same laser normally at three different gratings in turn and measures the first-order diffraction angle $\theta_1$. The results are shown in the table.',
   [P(3, 4, r'用每一組數據計算激光的波長。', r'Calculate the wavelength of the laser from each set of data.',
      r'$\lambda=d\sin\theta_1=\dfrac{\sin\theta_1}{N}$ \quad 1M\\%s \quad 1A+1A' % '；'.join('%d 條：%s nm' % (N, nm(x)) for (N, t), x in zip(rows6, lams6)),
      r'$\lambda=d\sin\theta_1=\dfrac{\sin\theta_1}{N}$ \quad 1M\\%s \quad 1A+1A' % '; '.join('%d lines: %s nm' % (N, nm(x)) for (N, t), x in zip(rows6, lams6)), '1M+2A'),
    P(1, 2, r'寫出波長的平均值。', r'State the mean value of the wavelength.',
      r'%s nm \quad 1A' % sf(avg6), r'%s nm \quad 1A' % sf(avg6), '1A'),
    P(1, 2, r'哪一塊光柵的第一級亮點離中央亮點最遠？', r'With which grating is the first-order spot farthest from the central spot?',
      r'每 mm 600 條線的光柵（$d$ 最小，$\theta$ 最大） \quad 1', r'The grating with 600 lines per mm (smallest $d$, largest $\theta$) \quad 1', '1')],
   fig=table([(('每 mm 線數', 'lines per mm'), ['300', '500', '600']), ((r'$\theta_1$', r'$\theta_1$'), [r'$11.0^\circ$', r'$18.6^\circ$', r'$22.5^\circ$'])]))

# Q7 易：紫光與紅光的亮點數目
N = 1200; d = 1e-3 / N
rv, rr = d / 405e-9, d / 650e-9
sq(1, r'一塊衍射光柵每 mm 有 %d 條線。先後用波長 405 nm 的紫色激光及 650 nm 的紅色激光垂直照射它，屏幕非常闊。' % N,
   r'A diffraction grating has %d lines per mm. It is illuminated normally first by a violet laser of 405 nm and then by a red laser of 650 nm. The screen is very wide.' % N,
   [P(2, 3, r'求用紫色激光時屏幕上的亮點數目。', r'Find the number of spots with the violet laser.',
      r'$\dfrac{d}{\lambda}=\dfrac{%s}{405\times10^{-9}}=%s$，最高級別 %d \quad 1M\\亮點數 $=%d$ \quad 1A' % (sci(d), sf(rv), int(rv), 2 * int(rv) + 1),
      r'$\dfrac{d}{\lambda}=\dfrac{%s}{405\times10^{-9}}=%s$, highest order %d \quad 1M\\number of spots $=%d$ \quad 1A' % (sci(d), sf(rv), int(rv), 2 * int(rv) + 1), '1M+1A'),
    P(1, 2, r'求用紅色激光時屏幕上的亮點數目。', r'Find the number of spots with the red laser.',
      r'$\dfrac{d}{\lambda}=%s$，亮點數 $=%d$ \quad 1A' % (sf(rr), 2 * int(rr) + 1), r'$\dfrac{d}{\lambda}=%s$, number of spots $=%d$ \quad 1A' % (sf(rr), 2 * int(rr) + 1), '1A'),
    P(2, 3, r'用紫色激光時，最高級別亮點的衍射角是多少？', r'With the violet laser, what is the diffraction angle of the highest-order spot?',
      r'$\sin\theta=\dfrac{%d(405\times10^{-9})}{%s}$ \quad 1M\\$\theta=%s$ \quad 1A' % (int(rv), sci(d), deg(asind(int(rv) * 405e-9 / d))),
      r'$\sin\theta=\dfrac{%d(405\times10^{-9})}{%s}$ \quad 1M\\$\theta=%s$ \quad 1A' % (int(rv), sci(d), deg(asind(int(rv) * 405e-9 / d))), '1M+1A')])

# Q8 易：鈉光第一、二級光束（附圖）
N = 4800; d = 1e-2 / N; lam = 589e-9
t1, t2 = asind(lam / d), asind(2 * lam / d)
sq(1, r'鈉燈經濾光後發出波長 589 nm 的黃光，垂直射向每 cm 有 %d 條線的衍射光柵。下圖顯示中央光束及其中一邊的第一級和第二級光束（不按比例）。' % N,
   r'Yellow light of wavelength 589 nm from a filtered sodium lamp is incident normally on a grating with %d lines per cm. The figure shows the central beam and the first- and second-order beams on one side (not to scale).' % N,
   [P(1, 2, r'求光柵的縫距。', r'Find the grating spacing.',
      r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m \quad 1A' % (N, sci(d)), r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m \quad 1A' % (N, sci(d)), '1A'),
    P(2, 3, r'求第一級及第二級光束的衍射角。', r'Find the diffraction angles of the first- and second-order beams.',
      r'$\theta_1=\sin^{-1}\dfrac{589\times10^{-9}}{%s}=%s$ \quad 1A\\$\theta_2=\sin^{-1}\dfrac{2(589\times10^{-9})}{%s}=%s$ \quad 1A' % (sci(d), deg(t1), sci(d), deg(t2)),
      r'$\theta_1=%s$ \quad 1A\\$\theta_2=%s$ \quad 1A' % (deg(t1), deg(t2)), '1A+1A'),
    P(1, 2, r'求圖中的角 $\phi$。', r'Find the angle $\phi$ in the figure.',
      r'$\phi=\theta_2-\theta_1=%s$ \quad 1A' % deg(t2 - t1), r'$\phi=\theta_2-\theta_1=%s$ \quad 1A' % deg(t2 - t1), '1A')],
   fig=beam(G(N, 'cm'), lam='589 nm', orders=[(1, t1), (2, t2)], phi=(1, 2, r'$\phi$'), src='Na'))

# Q9 易：實驗安全及步驟（附圖）
N, PP, Dd = 330, 0.62, 1.50
d = 1e-3 / N; t = atand(PP / 2 / Dd); lam = d * sind(t)
sq(1, r'一名學生用下圖的裝置量度激光筆的波長（俯視圖，不按比例）。光柵每 mm 有 %d 條線。' % N,
   r'A student uses the set-up below to measure the wavelength of a laser pointer (top view, not to scale). The grating has %d lines per mm.' % N,
   [P(1, 2, r'寫出一項使用激光時的安全措施。', r'State one safety precaution when using the laser.',
      r'切勿直視激光或其反射光／移走會反光的物件／激光束保持在眼睛高度以下（任何一項） \quad 1',
      r'Never look directly into the beam or its reflections / remove reflective objects / keep the beam below eye level (any one) \quad 1', '1'),
    P(2, 3, r'為何光柵要與激光束垂直，而屏幕要與光柵平行？', r'Why must the grating be perpendicular to the laser beam and the screen parallel to the grating?',
      r'公式 $d\sin\theta=n\lambda$ 只適用於光垂直射向光柵 \quad 1\\屏幕平行時才可用 $\tan\theta=\dfrac{y}{D}$ 求 $\theta$ \quad 1',
      r'$d\sin\theta=n\lambda$ applies only for normal incidence \quad 1\\Only with a parallel screen can $\tan\theta=\dfrac{y}{D}$ be used to find $\theta$ \quad 1', '1+1'),
    P(3, 4, r'他量得兩個第一級亮點 P、P$^{\prime}$ 相距 0.62 m，光柵與屏幕相距 1.50 m。求激光的波長。', r'He finds that the first-order spots P and P$^{\prime}$ are 0.62 m apart and the grating–screen distance is 1.50 m. Find the wavelength of the laser.',
      r'$\tan\theta=\dfrac{0.31}{1.50}$，$\theta=%s$ \quad 1M\\$\lambda=d\sin\theta=\dfrac{1\times10^{-3}}{%d}\sin%s$ \quad 1M\\$=%s$ nm \quad 1A' % (deg(t), N, deg(t), nm(lam)),
      r'$\tan\theta=\dfrac{0.31}{1.50}$, $\theta=%s$ \quad 1M\\$\lambda=d\sin\theta$ \quad 1M\\$=%s$ nm \quad 1A' % (deg(t), nm(lam)), '1M+1M+1A')],
   fig=scr(G(N), Dd, [PP / 2], Dlab='$D$', both=True))

# ---------------- SQ 中 ----------------
# Q10 sinθ 對 n 線圖（附圖）
N = 300; lam = 640e-9; d = 1e-3 / N; k = lam / d
noise = [0.004, -0.005, 0.003, -0.004, 0.005]
pts10 = [(n, round(n * k + e, 3)) for n, e in zip(range(1, 6), noise)]
sl10 = 0.960 / 5.0
lam10 = sl10 * d
sq(2, r'一名學生用一支激光及每 mm 有 %d 條線的衍射光柵，量度第 1 至 5 級亮點的衍射角 $\theta$，並畫出 $\sin\theta$ 對級別 $n$ 的線圖及最佳擬合直線，如下圖所示。' % N,
   r'A student uses a laser and a grating with %d lines per mm. She measures the diffraction angles $\theta$ of orders 1 to 5 and plots $\sin\theta$ against the order $n$ with the best-fit line, as shown.' % N,
   [P(1, 2, r'為何線圖是一條通過原點的直線？', r'Why is the graph a straight line through the origin?',
      r'$\sin\theta=\dfrac{\lambda}{d}n$，$\dfrac{\lambda}{d}$ 是常數，所以 $\sin\theta\propto n$ \quad 1',
      r'$\sin\theta=\dfrac{\lambda}{d}n$ with $\dfrac{\lambda}{d}$ constant, so $\sin\theta\propto n$ \quad 1', '1'),
    P(2, 3, r'求直線的斜率。', r'Find the slope of the line.',
      r'用 (0, 0) 及 (5, 0.960) \quad 1M\\斜率 $=%s$（接受 0.188 至 0.196） \quad 1A' % sf(sl10),
      r'Using (0, 0) and (5, 0.960) \quad 1M\\slope $=%s$ (accept 0.188 to 0.196) \quad 1A' % sf(sl10), '1M+1A'),
    P(2, 3, r'由此求激光的波長。', r'Hence find the wavelength of the laser.',
      r'$\dfrac{\lambda}{d}=%s$，$\lambda=%s\times\dfrac{1\times10^{-3}}{%d}$ \quad 1M\\$=%s$ nm \quad 1A' % (sf(sl10), sf(sl10), N, nm(lam10)),
      r'$\dfrac{\lambda}{d}=%s$, $\lambda=%s\times\dfrac{1\times10^{-3}}{%d}$ \quad 1M\\$=%s$ nm \quad 1A' % (sf(sl10), sf(sl10), N, nm(lam10)), '1M+1A'),
    P(1, 2, r'用線圖求 $\lambda$，比只用一級亮點的數據計算有甚麼好處？', r'What is the advantage of finding $\lambda$ from the graph rather than from one order only?',
      r'用了多組數據，減少隨機誤差的影響 \quad 1', r'Many sets of data are used, which reduces the effect of random errors \quad 1', '1')],
   fig=graph(pts10, 5, 1.0, 10, 10, '$n$', r'$\sin\theta$', 2, 2, line=(0, 0, 5.0, 0.960)))

# Q11 sinθ1 對 λ 線圖（附圖）
N11 = 520; d11 = 1e-3 / N11
lams11 = [405, 450, 532, 589, 650]
noise = [0.003, -0.004, 0.004, -0.003, 0.002]
pts11 = [(L, round(L * 1e-9 / d11 + e, 3)) for L, e in zip(lams11, noise)]
sl11 = 0.338 / 650  # 讀圖：直線經 (0,0) 及 (650, 0.338)
d_g = 1e-9 / sl11; N_g = 1e-3 / d_g
sq(2, r'一名學生用五支不同顏色的激光，先後垂直射向同一塊衍射光柵，量度第一級亮點的衍射角 $\theta_1$。他畫出 $\sin\theta_1$ 對波長 $\lambda$ 的線圖及最佳擬合直線，如下圖所示。',
   r'A student directs five lasers of different colours in turn normally at the same grating and measures the first-order diffraction angle $\theta_1$. He plots $\sin\theta_1$ against the wavelength $\lambda$ with the best-fit line, as shown.',
   [P(2, 3, r'求直線的斜率，並寫出單位。', r'Find the slope of the line, with its unit.',
      r'用 (0, 0) 及 (650, 0.338) \quad 1M\\斜率 $=%s$ nm$^{-1}$（接受 $5.1\times10^{-4}$ 至 $5.3\times10^{-4}$） \quad 1A' % sci(sl11),
      r'Using (0, 0) and (650, 0.338) \quad 1M\\slope $=%s$ nm$^{-1}$ (accept $5.1\times10^{-4}$ to $5.3\times10^{-4}$) \quad 1A' % sci(sl11), '1M+1A'),
    P(2, 3, r'由此求光柵每 mm 的線數。', r'Hence find the number of lines per mm of the grating.',
      r'斜率 $=\dfrac{1}{d}$，$d=\dfrac{1}{%s}$ nm $=%s$ m \quad 1M\\每 mm 線數 $=%d$ \quad 1A' % (sci(sl11), sci(d_g), round(N_g)),
      r'Slope $=\dfrac{1}{d}$, $d=%s$ m \quad 1M\\lines per mm $=%d$ \quad 1A' % (sci(d_g), round(N_g)), '1M+1A'),
    P(2, 3, r'若改用第二級亮點的數據畫同類線圖，新直線的斜率與原來的有何關係？解釋你的答案。', r'If second-order data were used to plot the same kind of graph, how would the new slope compare? Explain.',
      r'斜率變為原來的兩倍 \quad 1\\$\sin\theta_2=\dfrac{2}{d}\lambda$，斜率 $=\dfrac{2}{d}$ \quad 1',
      r'The slope doubles \quad 1\\$\sin\theta_2=\dfrac{2}{d}\lambda$, so the slope is $\dfrac{2}{d}$ \quad 1', '1+1')],
   fig=graph(pts11, 700, 0.40, 14, 8, r'$\lambda$ / nm', r'$\sin\theta_1$', 2, 2, line=(0, 0, 680, 0.338 * 680 / 650)))

# Q12 屏幕上紅綠亮點（附圖）
N12, D12 = 300, 1.00; d12 = 1e-3 / N12; lr = 650e-9
yr1 = D12 * tand(asind(lr / d12)); yr2 = D12 * tand(asind(2 * lr / d12))
lg = 520e-9
yg1 = D12 * tand(asind(lg / d12))
tg = atand(yg1 / D12); lg_c = d12 * sind(tg)
yg1r = round(yg1, 3)
sq(2, r'一支紅色激光（650 nm）及一支波長未知的綠色激光同時垂直射向每 mm 有 %d 條線的衍射光柵，屏幕與光柵平行，相距 1.00 m。下圖顯示中央亮點 O 右邊的部分亮點（正面看，不按比例），R$_1$、R$_2$ 是紅光的亮點，G 是綠光的第一級亮點，OG = %.3f m。' % (N12, yg1r),
   r'A red laser (650 nm) and a green laser of unknown wavelength are directed together normally at a grating with %d lines per mm; the screen is parallel to the grating, 1.00 m away. The figure shows some spots to the right of the central spot O (front view, not to scale). R$_1$ and R$_2$ are red spots and G is the first-order green spot, with OG = %.3f m.' % (N12, yg1r),
   [P(2, 3, r'求 R$_1$ 與 O 的距離。', r'Find the distance between R$_1$ and O.',
      r'$\theta=\sin^{-1}\dfrac{650\times10^{-9}}{%s}=%s$ \quad 1M\\OR$_1=1.00\tan\theta=%s$ m \quad 1A' % (sci(d12), deg(asind(lr / d12)), sf(yr1)),
      r'$\theta=\sin^{-1}\dfrac{650\times10^{-9}}{%s}=%s$ \quad 1M\\OR$_1=1.00\tan\theta=%s$ m \quad 1A' % (sci(d12), deg(asind(lr / d12)), sf(yr1)), '1M+1A'),
    P(2, 3, r'求綠色激光的波長。', r'Find the wavelength of the green laser.',
      r'$\theta_G=\tan^{-1}%.3f=%s$ \quad 1M\\$\lambda=d\sin\theta_G=%s$ nm \quad 1A' % (yg1r, deg(atand(yg1r)), nm(d12 * sind(atand(yg1r)))),
      r'$\theta_G=\tan^{-1}%.3f=%s$ \quad 1M\\$\lambda=d\sin\theta_G=%s$ nm \quad 1A' % (yg1r, deg(atand(yg1r)), nm(d12 * sind(atand(yg1r)))), '1M+1A'),
    P(2, 3, r'有人說：「OR$_2$ 剛好是 OR$_1$ 的兩倍。」這說法是否正確？試計算說明。', r'Someone says, "OR$_2$ is exactly twice OR$_1$." Is this correct? Show by calculation.',
      r'OR$_2=1.00\tan\left(\sin^{-1}\dfrac{2(650\times10^{-9})}{%s}\right)=%s$ m \quad 1M\\大於 $2\times%s=%s$ m，所以不正確 \quad 1A' % (sci(d12), sf(yr2), sf(yr1), sf(2 * yr1)),
      r'OR$_2=1.00\tan\left(\sin^{-1}\dfrac{2(650\times10^{-9})}{%s}\right)=%s$ m \quad 1M\\This exceeds $2\times%s=%s$ m, so it is not correct \quad 1A' % (sci(d12), sf(yr2), sf(yr1), sf(2 * yr1)), '1M+1A')],
   fig=spots([-3.6, -1.2, -0.4, 3.2], ['O', 'G', 'R$_1$', 'R$_2$'], cap=('屏幕（正面看，只顯示 O 右邊的部分亮點）', 'screen (front view, some spots to the right of O)'), W=4.2))

# Q13 浸入液體求折射率
N13 = 400; d13 = 1e-3 / N13; ta, tl = 15.1, 11.2
lam_a = d13 * sind(ta); lam_l = d13 * sind(tl); n13 = lam_a / lam_l
sq(2, r'激光垂直射向每 mm 有 %d 條線的衍射光柵。在空氣中，第一級亮點的衍射角是 $15.1^\circ$。把光柵及屏幕放入一個盛滿透明液體的玻璃缸中（激光由缸壁垂直射入），第一級亮點的衍射角變為 $11.2^\circ$。' % N13,
   r'Laser light is incident normally on a grating with %d lines per mm. In air, the first-order spot is at $15.1^\circ$. The grating and screen are placed in a glass tank filled with a transparent liquid (the laser enters normally through the tank wall), and the first-order angle becomes $11.2^\circ$.' % N13,
   [P(1, 2, r'求激光在空氣中的波長。', r'Find the wavelength of the laser in air.',
      r'$\lambda=d\sin15.1^\circ=%s$ nm \quad 1A' % nm(lam_a), r'$\lambda=d\sin15.1^\circ=%s$ nm \quad 1A' % nm(lam_a), '1A'),
    P(2, 3, r'解釋為何在液體中衍射角變小。', r'Explain why the diffraction angle is smaller in the liquid.',
      r'光進入液體後頻率不變而速率減小，所以波長變短 \quad 1\\$\sin\theta=\dfrac{\lambda}{d}$，$\lambda$ 減小，$\theta$ 減小 \quad 1',
      r'In the liquid the frequency is unchanged but the speed decreases, so the wavelength is shorter \quad 1\\$\sin\theta=\dfrac{\lambda}{d}$, so a smaller $\lambda$ gives a smaller $\theta$ \quad 1', '1+1'),
    P(2, 3, r'求液體的折射率。', r'Find the refractive index of the liquid.',
      r'液體中 $\lambda_l=d\sin11.2^\circ=%s$ nm \quad 1M\\$n=\dfrac{\lambda}{\lambda_l}=\dfrac{\sin15.1^\circ}{\sin11.2^\circ}=%s$ \quad 1A' % (nm(lam_l), sf(n13)),
      r'In the liquid $\lambda_l=d\sin11.2^\circ=%s$ nm \quad 1M\\$n=\dfrac{\lambda}{\lambda_l}=\dfrac{\sin15.1^\circ}{\sin11.2^\circ}=%s$ \quad 1A' % (nm(lam_l), sf(n13)), '1M+1A'),
    P(1, 2, r'在液體中，激光的顏色會否改變？', r'Does the colour of the laser change in the liquid?',
      r'不會，顏色由頻率決定，頻率不變 \quad 1', r'No; colour is determined by frequency, which is unchanged \quad 1', '1')])

# Q14 選擇屏幕距離（附圖）
def wscreen(g, lam):
    out = []
    for i in range(2):
        b = r'\draw[thick] (-3.0,-0.3) rectangle (-1.8,0.3); \node at (-2.4,0) {%s};' % SRC['laser'][i]
        b += ray(-1.8, 0, -0.15, 0) + r'\node[above,inner sep=3pt] at (-0.95,0) {%s};' % lam
        b += r'\draw[line width=1.3pt] (0,-2.4) -- (0,2.4); \node[above,align=center] at (0,2.4) {%s};' % g[i]
        b += r'\draw[line width=1.6pt] (4.0,-2.0) -- (4.0,2.0); \node[above] at (4.0,2.0) {%s};' % SCREEN[i]
        b += r'\draw[dashed] (0,0) -- (4.0,0); \fill (4.0,0) circle (1.8pt) node[right,inner sep=3pt] {O};'
        b += r'\draw[gray] (4.1,2.0) -- (5.2,2.0) (4.1,-2.0) -- (5.2,-2.0);' + dimv(5.0, -2.0, 2.0) + r'\node[right] at (5.1,0.4) {2.00 m};'
        b += dimh(0, 4.0, -2.85, '$D$')
        out.append(tz(b))
    return tuple(out)
N14, lam14, W14 = 250, 633e-9, 2.00
d14 = 1e-3 / N14; r14 = d14 / lam14; k14 = int(r14)
th14 = asind(k14 * lam14 / d14); Dmin = (W14 / 2) / tand(th14)
sq(2, r'波長 633 nm 的激光垂直射向每 mm 有 %d 條線的衍射光柵。一塊闊 2.00 m 的平直屏幕放在光柵後方，與光柵平行，中央亮點在屏幕正中（見俯視圖，不按比例）。' % N14,
   r'Laser light of wavelength 633 nm is incident normally on a grating with %d lines per mm. A flat screen 2.00 m wide is placed parallel to the grating behind it, with the central spot at its middle (see the top view, not to scale).' % N14,
   [P(2, 3, r'若屏幕無限闊，可看到的最高級別是多少？', r'If the screen were infinitely wide, what would be the highest order seen?',
      r'$\dfrac{d}{\lambda}=\dfrac{%s}{633\times10^{-9}}=%s$ \quad 1M\\最高級別 %d \quad 1A' % (sci(d14), sf(r14), k14),
      r'$\dfrac{d}{\lambda}=%s$ \quad 1M\\highest order %d \quad 1A' % (sf(r14), k14), '1M+1A'),
    P(3, 4, r'求屏幕與光柵的最短距離 $D$，使屏幕能接收 (a) 中所有級別的亮點。', r'Find the minimum distance $D$ between the screen and the grating so that all the orders in (a) fall on the screen.',
      r'第 %d 級：$\sin\theta=\dfrac{%d(633\times10^{-9})}{%s}$，$\theta=%s$ \quad 1M\\$\tan\theta=\dfrac{1.00}{D}$ \quad 1M\\$D=%s$ m \quad 1A' % (k14, k14, sci(d14), deg(th14), sf(Dmin)),
      r'Order %d: $\sin\theta=\dfrac{%d(633\times10^{-9})}{%s}$, $\theta=%s$ \quad 1M\\$\tan\theta=\dfrac{1.00}{D}$ \quad 1M\\$D=%s$ m \quad 1A' % (k14, k14, sci(d14), deg(th14), sf(Dmin)), '1M+1M+1A'),
    P(1, 2, r'若 $D$ 小於 (b) 的答案，屏幕上的亮點數目會怎樣？', r'If $D$ is less than the answer to (b), what happens to the number of spots on the screen?',
      r'亮點數目不變（仍為 %d 個）；所有亮點都在屏幕上，只是較密 \quad 1' % (2 * k14 + 1), r'It is unchanged (still %d); all spots are on the screen, only closer together \quad 1' % (2 * k14 + 1), '1')],
   fig=wscreen(G(N14), '633 nm'))

# Q15 藍光光碟（Blu-ray）及 DVD
sq(2, r'DVD 及藍光光碟（Blu-ray）的路軌都可當作反射式衍射光柵。DVD 相鄰路軌相距 0.74 $\mu$m，藍光光碟相距 0.32 $\mu$m。',
   r'The tracks of a DVD and of a Blu-ray disc both act as reflection gratings. Adjacent tracks are 0.74 $\mu$m apart on a DVD and 0.32 $\mu$m apart on a Blu-ray disc.',
   [P(2, 3, r'波長 650 nm 的紅光垂直射向 DVD，求第一級亮點的衍射角。', r'Red light of 650 nm is incident normally on the DVD. Find the diffraction angle of the first-order spot.',
      r'$\sin\theta=\dfrac{650\times10^{-9}}{0.74\times10^{-6}}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (sf(650 / 740), deg(asind(650 / 740))),
      r'$\sin\theta=\dfrac{650\times10^{-9}}{0.74\times10^{-6}}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (sf(650 / 740), deg(asind(650 / 740))), '1M+1A'),
    P(2, 3, r'波長 405 nm 的藍紫光垂直射向藍光光碟。證明不會出現第一級亮點。', r'Blue-violet light of 405 nm is incident normally on the Blu-ray disc. Show that no first-order spot appears.',
      r'$\sin\theta=\dfrac{405\times10^{-9}}{0.32\times10^{-6}}=%s$ \quad 1M\\大於 1，沒有這角度，所以沒有第一級亮點 \quad 1' % sf(405 / 320),
      r'$\sin\theta=\dfrac{405\times10^{-9}}{0.32\times10^{-6}}=%s$ \quad 1M\\This exceeds 1, so no such angle exists and there is no first-order spot \quad 1' % sf(405 / 320), '1M+1'),
    P(2, 3, r'在白光下垂直看 DVD，表面會見到彩色；垂直看藍光光碟卻幾乎見不到彩色。試解釋。', r'Viewed normally in white light, a DVD shows colours but a Blu-ray disc shows almost none. Explain.',
      r'可見光最短波長約 400 nm，大於 0.32 $\mu$m，藍光光碟對所有可見光都沒有第一級衍射 \quad 1\\DVD 的路軌間距大於可見光波長，各色光的第一級在不同角度出現，所以見到彩色 \quad 1',
      r'The shortest visible wavelength (about 400 nm) exceeds 0.32 $\mu$m, so the Blu-ray disc gives no first-order diffraction for any visible light \quad 1\\The DVD track spacing exceeds visible wavelengths, so each colour has a first order at a different angle, giving colours \quad 1', '1+1')])

# Q16 誤用 PP' 作 y（附圖）
N16, PP16, D16 = 420, 0.74, 1.40
d16 = 1e-3 / N16
tw = atand(PP16 / D16); lw = d16 * sind(tw)
tc = atand(PP16 / 2 / D16); lc = d16 * sind(tc)
sq(2, r'一名學生用每 mm 有 %d 條線的衍射光柵量度激光的波長。他量得兩個第一級亮點 P、P$^{\prime}$ 相距 0.74 m，光柵與屏幕相距 1.40 m（見俯視圖，不按比例）。他的計算如下：\\$\tan\theta=\dfrac{0.74}{1.40}$，$\theta=%s$，$\lambda=d\sin\theta=%s$ nm。' % (N16, deg(tw), nm(lw)),
   r'A student uses a grating with %d lines per mm to measure the wavelength of a laser. He finds that the first-order spots P and P$^{\prime}$ are 0.74 m apart and the grating–screen distance is 1.40 m (see the top view, not to scale). His working is:\\$\tan\theta=\dfrac{0.74}{1.40}$, $\theta=%s$, $\lambda=d\sin\theta=%s$ nm.' % (N16, deg(tw), nm(lw)),
   [P(1, 2, r'指出他計算中的錯誤。', r'Point out the mistake in his working.',
      r'$\theta$ 是第一級光束與中央光束所成的角，應用 OP（即 $\dfrac{0.74}{2}$ m），不是 PP$^{\prime}$ \quad 1',
      r'$\theta$ is the angle between a first-order beam and the central beam, so OP ($\dfrac{0.74}{2}$ m) should be used, not PP$^{\prime}$ \quad 1', '1'),
    P(3, 4, r'求激光波長的正確值。', r'Find the correct wavelength of the laser.',
      r'$\tan\theta=\dfrac{0.37}{1.40}$ \quad 1M\\$\theta=%s$ \quad 1A\\$\lambda=\dfrac{1\times10^{-3}}{%d}\sin%s=%s$ nm \quad 1A' % (deg(tc), N16, deg(tc), nm(lc)),
      r'$\tan\theta=\dfrac{0.37}{1.40}$ \quad 1M\\$\theta=%s$ \quad 1A\\$\lambda=%s$ nm \quad 1A' % (deg(tc), nm(lc)), '1M+2A'),
    P(2, 3, r'他量度 PP$^{\prime}$ 而不是直接量度 OP，有甚麼好處？寫出一項再提高準確度的方法。', r'What is the advantage of measuring PP$^{\prime}$ rather than OP directly? State one further way to improve the accuracy.',
      r'量度較長的距離，百分誤差較小／不需準確找出中央亮點 \quad 1\\加大 $D$／量度較高級別兩邊亮點的距離／重複量度取平均（任何一項） \quad 1',
      r'A longer distance gives a smaller percentage error / the exact centre need not be located \quad 1\\Increase $D$ / measure between higher-order spots / repeat and average (any one) \quad 1', '1+1')],
   fig=scr(G(N16), D16, [PP16 / 2], Dlab='1.40 m', ylab=(0, '0.74 m'), both=True))

# Q17 程差推導（附圖）
def pd_fig():
    out = []
    th = 30.0; c, s_ = cosd(th), sind(th); dd = 2.4
    S1, S2 = (0, dd / 2), (0, -dd / 2)
    F = (dd * s_ * c, -dd / 2 + dd * s_ * s_)
    for i in range(2):
        b = r'\draw[line width=1.3pt] (0,-2.6) -- (0,-1.4) (0,-1.0) -- (0,1.0) (0,1.4) -- (0,2.6);'
        b += r'\node[left] at (-0.05,1.45) {S$_1$}; \node[left] at (-0.05,-1.45) {S$_2$};'
        for (x0, y0) in (S1, S2):
            b += ray(x0, y0, x0 + 5.2 * c, y0 + 5.2 * s_)
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (S1[0], S1[1], F[0], F[1])
        b += r'\draw[line width=2.4pt,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (S2[0], S2[1], F[0], F[1])
        b += r'\node[below right,inner sep=2pt] at (%.3f,%.3f) {X};' % (F[0], F[1])
        b += r'\draw[dotted] (0,-1.2) -- (2.6,-1.2);'
        b += r'\draw (1.8,-1.2) arc (0:30:1.8); \node at (%.3f,%.3f) {$\theta$};' % (2.15 * cosd(13), -1.2 + 2.15 * sind(13))
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-0.9,-1.2) -- (-0.9,1.2); \node[left] at (-0.95,0) {$d$};'
        b += r'\draw[gray] (-1.0,1.2) -- (-0.1,1.2) (-1.0,-1.2) -- (-0.1,-1.2);'
        b += r'\node[right,font=\footnotesize,align=left] at (4.7,3.9) {%s};' % ('往第 $n$ 級亮點', 'towards the\\\\$n$th-order spot')[i]
        b += r'\node[below,font=\footnotesize] at (1.5,-2.7) {%s};' % ('光柵（只畫出相鄰兩條狹縫）', 'grating (two adjacent slits shown)')[i]
        out.append(tz(b))
    return tuple(out)
sq(2, r'下圖顯示衍射光柵上相鄰的兩條狹縫 S$_1$ 及 S$_2$（相距 $d$），以及從它們射出、與中央方向成 $\theta$ 角的兩道平行光（不按比例）。S$_1$X 垂直於光線。',
   r'The figure shows two adjacent slits S$_1$ and S$_2$ (separation $d$) of a diffraction grating and two parallel rays leaving them at an angle $\theta$ to the central direction (not to scale). S$_1$X is perpendicular to the rays.',
   [P(2, 3, r'證明兩道光的程差是 $d\sin\theta$。', r'Show that the path difference between the two rays is $d\sin\theta$.',
      r'程差是 S$_2$X \quad 1\\在直角三角形 S$_1$XS$_2$ 中，$\angle$S$_2$S$_1$X $=\theta$，所以 S$_2$X $=d\sin\theta$ \quad 1',
      r'The path difference is S$_2$X \quad 1\\In the right-angled triangle S$_1$XS$_2$, $\angle$S$_2$S$_1$X $=\theta$, so S$_2$X $=d\sin\theta$ \quad 1', '1+1'),
    P(2, 3, r'由此解釋為何在 $d\sin\theta=n\lambda$ 的方向會出現亮點。', r'Hence explain why a bright spot appears in directions where $d\sin\theta=n\lambda$.',
      r'程差為 $n\lambda$ 時，相鄰狹縫的光同相到達 \quad 1\\每對相鄰狹縫都一樣，所以所有狹縫的光發生建設性干涉 \quad 1',
      r'When the path difference is $n\lambda$, light from adjacent slits arrives in phase \quad 1\\This holds for every pair of adjacent slits, so light from all the slits interferes constructively \quad 1', '1+1'),
    P(2, 3, r'若 $d=1.6\ \mu$m，光的波長為 520 nm，求第二級亮點的 $\theta$ 及此方向上 S$_2$X 的長度。', r'If $d=1.6\ \mu$m and the wavelength is 520 nm, find $\theta$ for the second-order spot and the length S$_2$X in this direction.',
      r'$\sin\theta=\dfrac{2(520\times10^{-9})}{1.6\times10^{-6}}$，$\theta=%s$ \quad 1A\\S$_2$X $=2\lambda=1040$ nm \quad 1A' % deg(asind(2 * 520 / 1600)),
      r'$\sin\theta=\dfrac{2(520\times10^{-9})}{1.6\times10^{-6}}$, $\theta=%s$ \quad 1A\\S$_2$X $=2\lambda=1040$ nm \quad 1A' % deg(asind(2 * 520 / 1600)), '1A+1A')],
   fig=pd_fig())

# Q18 LED 光譜寬度
N18, D18 = 500, 1.00; d18 = 1e-3 / N18
w18 = {}
for n in (1, 2):
    a, b_ = asind(n * 620e-9 / d18), asind(n * 640e-9 / d18)
    w18[n] = (a, b_, b_ - a, D18 * (tand(b_) - tand(a)))
sq(2, r'一盞紅色發光二極管（LED）發出的光，波長由 620 nm 至 640 nm。這些光經狹縫後垂直射向每 mm 有 %d 條線的衍射光柵，平直屏幕與光柵平行，相距 1.00 m。屏幕上每一級都形成一條短的紅色光帶。' % N18,
   r'A red light-emitting diode (LED) emits light with wavelengths from 620 nm to 640 nm. The light passes through a slit and is incident normally on a grating with %d lines per mm. A flat screen is parallel to the grating, 1.00 m away. Each order forms a short red band on the screen.' % N18,
   [P(3, 4, r'求第一級光帶兩端的衍射角，以及光帶在屏幕上的闊度。', r'Find the diffraction angles of the two ends of the first-order band and the width of the band on the screen.',
      r'$\theta_{620}=%s$，$\theta_{640}=%s$ \quad 1A\\闊度 $=1.00(\tan%s-\tan%s)$ \quad 1M\\$=%s$ m \quad 1A' % (deg(w18[1][0], 4), deg(w18[1][1], 4), deg(w18[1][1], 4), deg(w18[1][0], 4), sf(w18[1][3], 2)),
      r'$\theta_{620}=%s$, $\theta_{640}=%s$ \quad 1A\\width $=1.00(\tan%s-\tan%s)$ \quad 1M\\$=%s$ m \quad 1A' % (deg(w18[1][0], 4), deg(w18[1][1], 4), deg(w18[1][1], 4), deg(w18[1][0], 4), sf(w18[1][3], 2)), '1A+1M+1A'),
    P(2, 3, r'求第二級光帶在屏幕上的闊度。', r'Find the width of the second-order band on the screen.',
      r'$\theta_{620}=%s$，$\theta_{640}=%s$ \quad 1M\\闊度 $=%s$ m \quad 1A' % (deg(w18[2][0], 4), deg(w18[2][1], 4), sf(w18[2][3], 2)),
      r'$\theta_{620}=%s$, $\theta_{640}=%s$ \quad 1M\\width $=%s$ m \quad 1A' % (deg(w18[2][0], 4), deg(w18[2][1], 4), sf(w18[2][3], 2)), '1M+1A'),
    P(1, 2, r'若要把兩種波長相近的光分辨得較清楚，應觀察第一級還是第二級？', r'To separate two close wavelengths more clearly, should the first or the second order be observed?',
      r'第二級（不同波長分得較開） \quad 1', r'The second order (the wavelengths are spread out more) \quad 1', '1')])

# Q19 紅寶石激光，未知光柵
lam19, t19 = 694e-9, 35.0
d19 = 2 * lam19 / sind(t19); N19 = 1e-3 / d19; r19 = d19 / lam19; k19 = int(r19)
tk19 = asind(k19 * lam19 / d19)
sq(2, r'紅寶石激光的波長是 694 nm。它垂直射向一塊沒有標示線數的衍射光柵，量得第二級亮點的衍射角是 $35.0^\circ$。',
   r'A ruby laser has wavelength 694 nm. It is directed normally at a grating whose number of lines is not marked. The second-order spot is found at $35.0^\circ$.',
   [P(2, 3, r'求光柵的縫距 $d$。', r'Find the grating spacing $d$.',
      r'$d\sin35.0^\circ=2(694\times10^{-9})$ \quad 1M\\$d=%s$ m \quad 1A' % sci(d19), r'$d\sin35.0^\circ=2(694\times10^{-9})$ \quad 1M\\$d=%s$ m \quad 1A' % sci(d19), '1M+1A'),
    P(1, 2, r'光柵每 mm 約有多少條線？', r'Approximately how many lines per mm does the grating have?',
      r'$\dfrac{1\times10^{-3}}{%s}=%d$ \quad 1A' % (sci(d19), round(N19)), r'$\dfrac{1\times10^{-3}}{%s}=%d$ \quad 1A' % (sci(d19), round(N19)), '1A'),
    P(3, 4, r'求最高級別，以及最高級別亮點的衍射角。', r'Find the highest order and the diffraction angle of the highest-order spot.',
      r'$\dfrac{d}{\lambda}=%s$ \quad 1M\\最高級別 %d \quad 1A\\$\sin\theta=\dfrac{%d(694\times10^{-9})}{%s}$，$\theta=%s$ \quad 1A' % (sf(r19), k19, k19, sci(d19), deg(tk19)),
      r'$\dfrac{d}{\lambda}=%s$ \quad 1M\\highest order %d \quad 1A\\$\sin\theta=\dfrac{%d(694\times10^{-9})}{%s}$, $\theta=%s$ \quad 1A' % (sf(r19), k19, k19, sci(d19), deg(tk19)), '1M+2A')])

# Q20 換光柵的預測
lam20 = 550e-9
res20 = {}
for N in (300, 600):
    d = 1e-3 / N; res20[N] = (asind(lam20 / d), int(d / lam20), 2 * int(d / lam20) + 1)
sq(2, r'波長 550 nm 的光垂直射向每 mm 有 300 條線的光柵 X，屏幕非常闊。其後把 X 換成每 mm 有 600 條線的光柵 Y，其他不變。',
   r'Light of wavelength 550 nm is incident normally on grating X with 300 lines per mm; the screen is very wide. X is then replaced by grating Y with 600 lines per mm, all else unchanged.',
   [P(2, 3, r'分別求用 X 及 Y 時第一級亮點的衍射角。', r'Find the first-order diffraction angle with X and with Y.',
      r'X：$\sin\theta=\dfrac{550\times10^{-9}}{3.33\times10^{-6}}$，$\theta=%s$ \quad 1A\\Y：$\theta=%s$ \quad 1A' % (deg(res20[300][0]), deg(res20[600][0])),
      r'X: $\theta=%s$ \quad 1A\\Y: $\theta=%s$ \quad 1A' % (deg(res20[300][0]), deg(res20[600][0])), '1A+1A'),
    P(1, 2, r'一名學生說：「線數加倍，衍射角也加倍。」用 (a) 的結果評論這說法。', r'A student says, "Doubling the number of lines doubles the diffraction angle." Comment using your results in (a).',
      r'不正確：是 $\sin\theta$ 加倍，$\theta$ 由 $%s$ 變為 $%s$，多於兩倍 \quad 1' % (deg(res20[300][0]), deg(res20[600][0])),
      r'Incorrect: $\sin\theta$ doubles; $\theta$ goes from $%s$ to $%s$, more than double \quad 1' % (deg(res20[300][0]), deg(res20[600][0])), '1'),
    P(3, 4, r'分別求用 X 及 Y 時屏幕上的亮點總數，並解釋為何用 Y 時亮點較少。', r'Find the total number of spots with X and with Y, and explain why there are fewer with Y.',
      r'X：$\dfrac{d}{\lambda}=6.06$，%d 個 \quad 1A\\Y：$\dfrac{d}{\lambda}=3.03$，%d 個 \quad 1A\\Y 的 $d$ 較小，各級衍射角較大，較少級別能符合 $\sin\theta\le1$ \quad 1' % (res20[300][2], res20[600][2]),
      r'X: $\dfrac{d}{\lambda}=6.06$, %d spots \quad 1A\\Y: $\dfrac{d}{\lambda}=3.03$, %d spots \quad 1A\\Y has a smaller $d$, so each order is at a larger angle and fewer orders satisfy $\sin\theta\le1$ \quad 1' % (res20[300][2], res20[600][2]), '2A+1')])
assert abs(1e-3 / 300 / lam20 - 6.06) < 0.01 and abs(1e-3 / 600 / lam20 - 3.03) < 0.01

# Q21 不同 D 的數據表（附表）
N21, lam21 = 450, 560e-9; d21 = 1e-3 / N21
tt21 = tand(asind(lam21 / d21))
Ds21 = [0.80, 1.00, 1.20, 1.40]; ns21 = [0.004, -0.003, 0.005, -0.004]
PP21 = [round(2 * D * tt21 + e, 3) for D, e in zip(Ds21, ns21)]
tans21 = [p / 2 / D for p, D in zip(PP21, Ds21)]
mt21 = sum(float(sf(x)) for x in tans21) / 4
th21 = atand(mt21); lam21c = d21 * sind(th21)
sq(2, r'一名學生用每 mm 有 %d 條線的衍射光柵量度激光的波長。他改變光柵與屏幕的距離 $D$，每次量度兩個第一級亮點之間的距離 $s$，結果如下表。' % N21,
   r'A student uses a grating with %d lines per mm to measure the wavelength of a laser. He varies the grating–screen distance $D$ and each time measures the distance $s$ between the two first-order spots. The results are shown in the table.' % N21,
   [P(2, 3, r'計算每組數據的 $\tan\theta$（$\theta$ 為第一級衍射角），並求平均值。', r'Calculate $\tan\theta$ for each set of data ($\theta$ is the first-order angle) and find the mean.',
      r'$\tan\theta=\dfrac{s}{2D}$ \quad 1M\\%s；平均 $=%s$ \quad 1A' % ('、'.join(sf(x) for x in tans21), sf(mt21)),
      r'$\tan\theta=\dfrac{s}{2D}$ \quad 1M\\%s; mean $=%s$ \quad 1A' % (', '.join(sf(x) for x in tans21), sf(mt21)), '1M+1A'),
    P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser.',
      r'$\theta=%s$ \quad 1M\\$\lambda=d\sin\theta=%s$ nm \quad 1A' % (deg(th21), nm(lam21c)),
      r'$\theta=%s$ \quad 1M\\$\lambda=d\sin\theta=%s$ nm \quad 1A' % (deg(th21), nm(lam21c)), '1M+1A'),
    P(1, 2, r'若他畫 $s$ 對 $D$ 的線圖，線圖的斜率代表甚麼？', r'If he plots $s$ against $D$, what does the slope of the graph represent?',
      r'$2\tan\theta$ \quad 1', r'$2\tan\theta$ \quad 1', '1')],
   fig=table([((r'$D$ / m', r'$D$ / m'), ['%.2f' % x for x in Ds21]), ((r'$s$ / m', r'$s$ / m'), ['%.3f' % x for x in PP21])], hw=1.8, cw=1.4))

# Q22 白光光譜在屏幕上的闊度（附圖）
N22, D22 = 250, 0.80; d22 = 1e-3 / N22
a22, b22 = asind(400e-9 / d22), asind(700e-9 / d22)
y22a, y22b = D22 * tand(a22), D22 * tand(b22)
sq(2, r'燈泡發出的白光（400 nm 至 700 nm）經單縫後垂直射向每 mm 有 %d 條線的衍射光柵，平直屏幕與光柵平行，相距 0.80 m（見下圖，不按比例）。' % N22,
   r'White light (400 nm to 700 nm) from a lamp passes through a single slit and is incident normally on a grating with %d lines per mm. A flat screen is parallel to the grating, 0.80 m away (see the figure, not to scale).' % N22,
   [P(1, 2, r'單縫有甚麼作用？', r'What is the purpose of the single slit?',
      r'令射向光柵的光成為一束狹窄的光，各色光譜線清晰、不會模糊重疊 \quad 1', r'It gives a narrow beam at the grating, so the spectral lines are sharp rather than blurred \quad 1', '1'),
    P(3, 4, r'求第一級光譜的紫端及紅端與中央亮紋的距離，並由此求第一級光譜在屏幕上的闊度。', r'Find the distances of the violet and red ends of the first-order spectrum from the central fringe, and hence the width of the spectrum on the screen.',
      r'紫：$\theta=%s$，$y=0.80\tan\theta=%s$ m \quad 1A\\紅：$\theta=%s$，$y=%s$ m \quad 1A\\闊度 $=%s$ m \quad 1A' % (deg(a22), sf(y22a), deg(b22), sf(y22b), sf(y22b - y22a)),
      r'Violet: $\theta=%s$, $y=%s$ m \quad 1A\\Red: $\theta=%s$, $y=%s$ m \quad 1A\\width $=%s$ m \quad 1A' % (deg(a22), sf(y22a), deg(b22), sf(y22b), sf(y22b - y22a)), '3A'),
    P(1, 2, r'若改用每 mm 線數較多的光柵，第一級光譜的闊度會怎樣？', r'If a grating with more lines per mm is used, how does the width of the first-order spectrum change?',
      r'變闊（$d$ 較小，各色分得較開） \quad 1', r'It becomes wider ($d$ is smaller, so the colours spread out more) \quad 1', '1')],
   fig=lampfig())

# Q23 由亮點數目及角求 λ，再核對
N23, t23 = 400, 61.0; d23 = 1e-3 / N23
lam23 = d23 * sind(t23) / 4; r23 = d23 / lam23
assert int(r23) == 4
sq(2, r'單色光垂直射向每 mm 有 %d 條線的衍射光柵，在非常闊的屏幕上共看到 9 個亮點。量得最外面的亮點與中央亮點所成的角是 $61.0^\circ$。' % N23,
   r'Monochromatic light is incident normally on a grating with %d lines per mm, and 9 spots in total are seen on a very wide screen. The outermost spot makes an angle of $61.0^\circ$ with the central spot.' % N23,
   [P(1, 2, r'最外面的亮點是第幾級？', r'What is the order of the outermost spot?',
      r'第 4 級（$9=2(4)+1$） \quad 1', r'4th order ($9=2(4)+1$) \quad 1', '1'),
    P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
      r'$(2.5\times10^{-6})\sin61.0^\circ=4\lambda$ \quad 1M\\$\lambda=%s$ nm \quad 1A' % nm(lam23),
      r'$(2.5\times10^{-6})\sin61.0^\circ=4\lambda$ \quad 1M\\$\lambda=%s$ nm \quad 1A' % nm(lam23), '1M+1A'),
    P(2, 3, r'證明你在 (b) 的答案與「共有 9 個亮點」吻合。', r'Show that your answer to (b) is consistent with there being 9 spots.',
      r'$\dfrac{d}{\lambda}=\dfrac{2.5\times10^{-6}}{%s\times10^{-9}}=%s$ \quad 1M\\介乎 4 與 5 之間，最高級別 4，亮點 9 個，吻合 \quad 1' % (nm(lam23), sf(r23)),
      r'$\dfrac{d}{\lambda}=%s$ \quad 1M\\between 4 and 5, so the highest order is 4 and there are 9 spots: consistent \quad 1' % sf(r23), '1M+1')])

# Q24 由光譜線辨認元素（附表）
N24, t24 = 500, 19.1; d24 = 1e-3 / N24; lam24 = d24 * sind(t24)
sq(2, r'天文學家用衍射光柵分析氣體發出的光。下表列出四種元素各一條明亮光譜線的波長。某氣體的光垂直射向每 mm 有 %d 條線的衍射光柵，它最明亮的一條光譜線的第一級在 $19.1^\circ$。' % N24,
   r'Astronomers analyse light from gases with diffraction gratings. The table gives the wavelength of one bright spectral line of each of four elements. Light from a gas is incident normally on a grating with %d lines per mm, and the first order of its brightest line is at $19.1^\circ$.' % N24,
   [P(2, 3, r'求這條光譜線的波長，並辨認氣體所含的元素。', r'Find the wavelength of this line and identify the element in the gas.',
      r'$\lambda=d\sin19.1^\circ=%s$ nm \quad 1A\\氫 \quad 1' % nm(lam24), r'$\lambda=d\sin19.1^\circ=%s$ nm \quad 1A\\hydrogen \quad 1' % nm(lam24), '1A+1'),
    P(2, 3, r'鈉線與氦線的波長只相差 1 nm。求它們第二級亮線之間的夾角。', r'The sodium and helium lines differ by only 1 nm. Find the angle between their second-order lines.',
      r'$\theta_{\text{Na}}=\sin^{-1}\dfrac{2(589\times10^{-9})}{%s}=%s$，$\theta_{\text{He}}=%s$ \quad 1M\\夾角 $=%s$ \quad 1A' % (sci(d24), deg(asind(2 * 589e-9 / d24), 4), deg(asind(2 * 588e-9 / d24), 4), deg(asind(2 * 589e-9 / d24) - asind(2 * 588e-9 / d24), 2)),
      r'$\theta_{\text{Na}}=%s$, $\theta_{\text{He}}=%s$ \quad 1M\\angle $=%s$ \quad 1A' % (deg(asind(2 * 589e-9 / d24), 4), deg(asind(2 * 588e-9 / d24), 4), deg(asind(2 * 589e-9 / d24) - asind(2 * 588e-9 / d24), 2)), '1M+1A'),
    P(1, 2, r'用一塊每 mm 線數較多的光柵，有甚麼好處？', r'What is the advantage of using a grating with more lines per mm?',
      r'不同波長的光分得較開，較易分辨相近的光譜線 \quad 1', r'Different wavelengths are spread further apart, so close lines are easier to distinguish \quad 1', '1')],
   fig=table([(('元素', 'element'), [('氫', 'hydrogen')[0], ('鈉', 'sodium')[0], ('氦', 'helium')[0], ('汞', 'mercury')[0]]), ((r'波長 / nm', r'wavelength / nm'), ['656', '589', '588', '546'])], hw=2.4, cw=1.4))
_t = Q[-1]
_t['fig_en'] = table([(('element', 'element'), ['H', 'Na', 'He', 'Hg']), ((r'wavelength / nm', r'wavelength / nm'), ['656', '589', '588', '546'])], hw=2.6, cw=1.4)[1]
_t['fig_zh'] = table([(('元素', '元素'), ['氫', '鈉', '氦', '汞']), ((r'波長 / nm', r'波長 / nm'), ['656', '589', '588', '546'])], hw=2.4, cw=1.4)[0]

# ---------------- SQ 難 ----------------
# Q25 鈉雙線
N25 = 600; d25 = 1e-3 / N25
dt25 = {n: asind(n * 589.6e-9 / d25) - asind(n * 589.0e-9 / d25) for n in (1, 2)}
r25 = d25 / 589.6e-9
sq(3, r'鈉燈的黃光其實含有兩條非常接近的光譜線，波長分別是 589.0 nm 及 589.6 nm（稱為鈉雙線）。鈉燈的光經狹縫後垂直射向每 mm 有 %d 條線的衍射光柵。' % N25,
   r'The yellow light of a sodium lamp actually consists of two very close spectral lines of wavelengths 589.0 nm and 589.6 nm (the sodium doublet). Light from the lamp passes through a slit and is incident normally on a grating with %d lines per mm.' % N25,
   [P(3, 4, r'求兩條光譜線在第一級的衍射角之差。', r'Find the difference in the first-order diffraction angles of the two lines.',
      r'$\theta_{589.0}=\sin^{-1}\dfrac{589.0\times10^{-9}}{%s}=%s$ \quad 1M\\$\theta_{589.6}=%s$ \quad 1A\\相差 $%s$ \quad 1A' % (sci(d25), deg(asind(589.0e-9 / d25), 5), deg(asind(589.6e-9 / d25), 5), deg(dt25[1], 2)),
      r'$\theta_{589.0}=%s$ \quad 1M\\$\theta_{589.6}=%s$ \quad 1A\\difference $%s$ \quad 1A' % (deg(asind(589.0e-9 / d25), 5), deg(asind(589.6e-9 / d25), 5), deg(dt25[1], 2)), '1M+2A'),
    P(2, 3, r'求兩條光譜線在第二級的衍射角之差。', r'Find the difference in the second-order diffraction angles.',
      r'$\theta_{589.0}=%s$，$\theta_{589.6}=%s$ \quad 1M\\相差 $%s$ \quad 1A' % (deg(asind(2 * 589.0e-9 / d25), 5), deg(asind(2 * 589.6e-9 / d25), 5), deg(dt25[2], 2)),
      r'$\theta_{589.0}=%s$, $\theta_{589.6}=%s$ \quad 1M\\difference $%s$ \quad 1A' % (deg(asind(2 * 589.0e-9 / d25), 5), deg(asind(2 * 589.6e-9 / d25), 5), deg(dt25[2], 2)), '1M+1A'),
    P(2, 3, r'一名學生想觀察第三級的鈉雙線，好讓兩條線分得更開。這是否可行？解釋你的答案。', r'A student wants to observe the sodium doublet in the third order, where the lines are further apart. Is this possible? Explain.',
      r'$\dfrac{d}{\lambda}=\dfrac{%s}{589.6\times10^{-9}}=%s<3$ \quad 1M\\第三級需要 $\sin\theta>1$，不存在，所以不可行 \quad 1' % (sci(d25), sf(r25)),
      r'$\dfrac{d}{\lambda}=%s<3$ \quad 1M\\The third order would need $\sin\theta>1$; it does not exist, so this is not possible \quad 1' % sf(r25), '1M+1')])

# Q26 小角度近似是否適用（附表）
N26, lam26, D26 = 200, 600e-9, 1.50; d26 = 1e-3 / N26
ex26 = [D26 * tand(asind(n * lam26 / d26)) for n in (1, 2, 3)]
ap26 = [n * lam26 * D26 / d26 for n in (1, 2, 3)]
pe26 = [(a - e) / e * 100 for a, e in zip(ap26, ex26)]
sq(3, r'波長 600 nm 的激光垂直射向每 mm 有 %d 條線的衍射光柵，平直屏幕與光柵平行，相距 1.50 m。一名學生用雙縫公式的寫法 $y_n=\dfrac{n\lambda D}{d}$ 估算第 $n$ 級亮點與中央亮點的距離。' % N26,
   r'Laser light of wavelength 600 nm is incident normally on a grating with %d lines per mm; a flat screen is parallel to the grating, 1.50 m away. A student estimates the distance of the $n$th-order spot from the central spot using the double-slit form $y_n=\dfrac{n\lambda D}{d}$.' % N26,
   [P(2, 3, r'用正確的方法求第一級及第三級亮點與中央亮點的距離。', r'Using the correct method, find the distances of the first- and third-order spots from the central spot.',
      r'$y=D\tan\theta$，$\sin\theta=\dfrac{n\lambda}{d}$ \quad 1M\\$y_1=%s$ m，$y_3=%s$ m \quad 1A' % (sf(ex26[0]), sf(ex26[2])),
      r'$y=D\tan\theta$, $\sin\theta=\dfrac{n\lambda}{d}$ \quad 1M\\$y_1=%s$ m, $y_3=%s$ m \quad 1A' % (sf(ex26[0]), sf(ex26[2])), '1M+1A'),
    P(2, 3, r'求學生的方法在第一級及第三級的百分誤差。', r'Find the percentage errors of the method used by the student for the first and third orders.',
      r'估算值 %s m 及 %s m \quad 1M\\百分誤差：第一級 $%s\%%$，第三級 $%s\%%$ \quad 1A' % (sf(ap26[0]), sf(ap26[2]), sf(pe26[0], 2), sf(pe26[2], 2)),
      r'Estimates %s m and %s m \quad 1M\\percentage errors: $%s\%%$ (1st), $%s\%%$ (3rd) \quad 1A' % (sf(ap26[0]), sf(ap26[2]), sf(pe26[0], 2), sf(pe26[2], 2)), '1M+1A'),
    P(2, 3, r'解釋為何雙縫實驗可以用 $\Delta y=\dfrac{\lambda D}{a}$，但衍射光柵一般不可以。', r'Explain why $\Delta y=\dfrac{\lambda D}{a}$ can be used for a double slit but generally not for a grating.',
      r'公式假設 $\theta$ 很小，$\sin\theta\approx\tan\theta$ \quad 1\\雙縫的 $a$ 遠大於 $\lambda$，角很小；光柵的 $d$ 只有幾個波長，衍射角大，近似不成立 \quad 1',
      r'The formula assumes small $\theta$ so that $\sin\theta\approx\tan\theta$ \quad 1\\For a double slit $a\gg\lambda$ and the angles are tiny; for a grating $d$ is only a few wavelengths, so the angles are large and the approximation fails \quad 1', '1+1')])
assert pe26[0] < 0 and abs(pe26[2]) > abs(pe26[0])

# Q27 整套裝置浸入水中（綜合）
N27, lam27, nw = 500, 650e-9, 1.33; d27 = 1e-3 / N27
ra, rw = d27 / lam27, d27 / (lam27 / nw)
t1a, t1w = asind(lam27 / d27), asind(lam27 / nw / d27)
sq(3, r'波長 650 nm 的紅色激光在空氣中垂直射向每 mm 有 %d 條線的衍射光柵，屏幕非常闊。其後把光柵及屏幕浸入水中（水的折射率 = 1.33），激光由水缸壁垂直射入。' % N27,
   r'Red laser light of wavelength 650 nm in air is incident normally on a grating with %d lines per mm; the screen is very wide. The grating and screen are then immersed in water (refractive index 1.33), with the laser entering normally through the tank wall.' % N27,
   [P(2, 3, r'求在空氣中及在水中第一級亮點的衍射角。', r'Find the first-order diffraction angle in air and in water.',
      r'空氣：$%s$ \quad 1A\\水中 $\lambda=\dfrac{650}{1.33}=%s$ nm，$\theta=%s$ \quad 1A' % (deg(t1a), nm(lam27 / nw), deg(t1w)),
      r'Air: $%s$ \quad 1A\\In water $\lambda=\dfrac{650}{1.33}=%s$ nm, $\theta=%s$ \quad 1A' % (deg(t1a), nm(lam27 / nw), deg(t1w)), '1A+1A'),
    P(3, 4, r'求在空氣中及在水中屏幕上的亮點總數。', r'Find the total number of spots in air and in water.',
      r'空氣：$\dfrac{d}{\lambda}=%s$，%d 個 \quad 1A\\水：$\dfrac{d}{\lambda}=%s$ \quad 1M\\%d 個 \quad 1A' % (sf(ra), 2 * int(ra) + 1, sf(rw), 2 * int(rw) + 1),
      r'Air: $\dfrac{d}{\lambda}=%s$, %d spots \quad 1A\\Water: $\dfrac{d}{\lambda}=%s$ \quad 1M\\%d spots \quad 1A' % (sf(ra), 2 * int(ra) + 1, sf(rw), 2 * int(rw) + 1), '2A+1M'),
    P(2, 3, r'一名學生說：「在水中，激光的波長變短，所以會變成綠色。」評論這說法。', r'A student says, "In water the wavelength of the laser is shorter, so it becomes green." Comment.',
      r'不正確 \quad 1\\光的顏色由頻率決定；進入水中頻率不變，所以仍是紅色 \quad 1',
      r'Incorrect \quad 1\\The colour of light is determined by its frequency, which does not change in water, so it is still red \quad 1', '1+1')])
assert 2 * int(ra) + 1 == 7 and 2 * int(rw) + 1 == 9

# Q28 y 對 n 數據（附表）
N28, lam28, D28 = 500, 600e-9, 0.400; d28 = 1e-3 / N28
y28 = [round(D28 * tand(asind(n * lam28 / d28)), 3) for n in (1, 2, 3)]
t3 = atand(y28[2] / D28); lam28c = d28 * sind(t3) / 3
sq(3, r'激光垂直射向每 mm 有 %d 條線的衍射光柵，平直屏幕與光柵平行，相距 0.400 m。下表列出各級亮點與中央亮點的距離 $y$。' % N28,
   r'Laser light is incident normally on a grating with %d lines per mm; a flat screen is parallel to the grating, 0.400 m away. The table gives the distance $y$ of each order from the central spot.' % N28,
   [P(2, 3, r'一名學生預期 $y$ 與 $n$ 成正比。用表中數據說明這預期並不正確，並解釋原因。', r'A student expects $y$ to be proportional to $n$. Use the data to show that this is not correct, and explain why.',
      r'$\dfrac{y_2}{y_1}=%s$，$\dfrac{y_3}{y_1}=%s$，不是 2 及 3 \quad 1\\$\sin\theta\propto n$，但 $y=D\tan\theta$；角度大時 $\tan\theta$ 不與 $\sin\theta$ 成正比 \quad 1' % (sf(y28[1] / y28[0]), sf(y28[2] / y28[0])),
      r'$\dfrac{y_2}{y_1}=%s$, $\dfrac{y_3}{y_1}=%s$, not 2 and 3 \quad 1\\$\sin\theta\propto n$ but $y=D\tan\theta$; at large angles $\tan\theta$ is not proportional to $\sin\theta$ \quad 1' % (sf(y28[1] / y28[0]), sf(y28[2] / y28[0])), '1+1'),
    P(3, 4, r'用第三級亮點的數據求激光的波長。', r'Use the third-order data to find the wavelength of the laser.',
      r'$\theta_3=\tan^{-1}\dfrac{%.3f}{0.400}=%s$ \quad 1M\\$3\lambda=d\sin\theta_3$ \quad 1M\\$\lambda=%s$ nm \quad 1A' % (y28[2], deg(t3), nm(lam28c)),
      r'$\theta_3=\tan^{-1}\dfrac{%.3f}{0.400}=%s$ \quad 1M\\$3\lambda=d\sin\theta_3$ \quad 1M\\$\lambda=%s$ nm \quad 1A' % (y28[2], deg(t3), nm(lam28c)), '2M+1A'),
    P(1, 2, r'為何屏幕上看不到第四級亮點？', r'Why is no fourth-order spot seen on the screen?',
      r'$\dfrac{d}{\lambda}=%s<4$，第四級需要 $\sin\theta>1$ \quad 1' % sf(d28 / lam28c), r'$\dfrac{d}{\lambda}=%s<4$; the fourth order would need $\sin\theta>1$ \quad 1' % sf(d28 / lam28c), '1')],
   fig=table([(('級別 $n$', 'order $n$'), ['1', '2', '3']), ((r'$y$ / m', r'$y$ / m'), ['%.3f' % v for v in y28])], hw=2.2, cw=1.4))

# Q29 白光：完整第二級光譜的條件
Nmax29 = 1e-3 / (2 * 700e-9)
N29 = 650; d29 = 1e-3 / N29
l3 = d29 / 3
sq(3, r'白光（波長由 400 nm 至 700 nm）垂直射向一塊衍射光柵，屏幕非常闊。',
   r'White light (400 nm to 700 nm) is incident normally on a diffraction grating; the screen is very wide.',
   [P(2, 3, r'要在中央亮紋每邊看到完整的第二級光譜，光柵每 mm 最多可有多少條線？', r'For the complete second-order spectrum to be seen on each side, what is the maximum number of lines per mm?',
      r'紅端須出現：$2(700\times10^{-9})\le d$ \quad 1M\\$d\ge1.4\times10^{-6}$ m，每 mm 最多 %d 條線 \quad 1A' % int(Nmax29),
      r'The red end must appear: $2(700\times10^{-9})\le d$ \quad 1M\\$d\ge1.4\times10^{-6}$ m, so at most %d lines per mm \quad 1A' % int(Nmax29), '1M+1A'),
    P(3, 4, r'現用每 mm 有 %d 條線的光柵。第三級光譜只有一部分可以看到。求這部分的波長範圍，並寫出它是甚麼顏色。' % N29, r'A grating with %d lines per mm is now used. Only part of the third-order spectrum can be seen. Find the range of wavelengths in this part and state its colour.' % N29,
      r'$d=%s$ m \quad 1M\\$3\lambda<d$，$\lambda<%s$ nm \quad 1A\\範圍 400 nm 至 %s nm，紫色至藍色 \quad 1' % (sci(d29), nm(l3), nm(l3)),
      r'$d=%s$ m \quad 1M\\$3\lambda<d$, $\lambda<%s$ nm \quad 1A\\range 400 nm to %s nm, violet to blue \quad 1' % (sci(d29), nm(l3), nm(l3)), '1M+1A+1'),
    P(2, 3, r'證明對任何光柵，白光的第二級與第三級光譜都會重疊。', r'Show that for any grating, the second- and third-order spectra of white light overlap.',
      r'第二級紅端 $d\sin\theta=2(700)=1400$ nm \quad 1\\第三級紫端 $d\sin\theta=3(400)=1200$ nm $<1400$ nm，與 $d$ 無關，所以必定重疊 \quad 1',
      r'Red end of 2nd order: $d\sin\theta=2(700)=1400$ nm \quad 1\\Violet end of 3rd order: $d\sin\theta=3(400)=1200$ nm $<1400$ nm, independent of $d$, so they always overlap \quad 1', '1+1')])

# Q30 兩種波長重合及亮點位置總數
l1, l2 = 480e-9, 600e-9; t30 = 50.0
d30 = 5 * l1 / sind(t30); N30 = 1e-3 / d30
k1, k2 = int(d30 / l1), int(d30 / l2)
pos1 = set(round(n * 480) for n in range(1, k1 + 1)); pos2 = set(round(n * 600) for n in range(1, k2 + 1))
nside = len(pos1 | pos2); tot30 = 2 * nside + 1
assert pos1 & pos2 == {2400}
sq(3, r'一盞燈發出波長 480 nm 及另一種波長 $\lambda_2$ 的光，經狹縫後垂直射向一塊衍射光柵。在 $50.0^\circ$ 方向，480 nm 的第五級亮線與 $\lambda_2$ 的第四級亮線重合。這是除中央亮線外，兩種光第一次重合的方向。',
   r'A lamp emits light of wavelength 480 nm and another wavelength $\lambda_2$. The light passes through a slit and is incident normally on a grating. At $50.0^\circ$, the fifth-order line of 480 nm coincides with the fourth-order line of $\lambda_2$. Apart from the central line, this is the first direction in which the two coincide.',
   [P(1, 2, r'求 $\lambda_2$。', r'Find $\lambda_2$.',
      r'$4\lambda_2=5(480)$，$\lambda_2=600$ nm \quad 1A', r'$4\lambda_2=5(480)$, $\lambda_2=600$ nm \quad 1A', '1A'),
    P(2, 3, r'求光柵每 mm 的線數。', r'Find the number of lines per mm of the grating.',
      r'$d\sin50.0^\circ=5(480\times10^{-9})$，$d=%s$ m \quad 1M\\每 mm %d 條線 \quad 1A' % (sci(d30), round(N30)),
      r'$d\sin50.0^\circ=5(480\times10^{-9})$, $d=%s$ m \quad 1M\\%d lines per mm \quad 1A' % (sci(d30), round(N30)), '1M+1A'),
    P(3, 4, r'屏幕非常闊。屏幕上共有多少個不同位置出現亮線（包括中央亮線）？', r'The screen is very wide. At how many different positions on the screen do bright lines appear (including the central line)?',
      r'480 nm：$\dfrac{d}{\lambda}=%s$，每邊 %d 條；600 nm：$\dfrac{d}{\lambda}=%s$，每邊 %d 條 \quad 1M\\每邊只有一處重合（2400 nm），每邊不同位置 $=%d+%d-1=%d$ \quad 1M\\總數 $=2(%d)+1=%d$ \quad 1A' % (sf(d30 / l1), k1, sf(d30 / l2), k2, k1, k2, nside, nside, tot30),
      r'480 nm: $\dfrac{d}{\lambda}=%s$, %d lines per side; 600 nm: $\dfrac{d}{\lambda}=%s$, %d lines per side \quad 1M\\Only one coincidence per side (2400 nm), so positions per side $=%d+%d-1=%d$ \quad 1M\\Total $=2(%d)+1=%d$ \quad 1A' % (sf(d30 / l1), k1, sf(d30 / l2), k2, k1, k2, nside, nside, tot30), '2M+1A')])

# =====================================================================
# S（20）
# =====================================================================
# S1
N = 3600; d = 1e-2 / N
s(1, 2, 3, r'一塊衍射光柵每 cm 有 %d 條線。求光柵的縫距 $d$，答案以 $\mu$m 表示。' % N,
  r'A diffraction grating has %d lines per cm. Find the grating spacing $d$ in $\mu$m.' % N,
  r'$d=\dfrac{1\times10^{-2}}{%d}$ \quad 1M\\$=%s$ m $=%s\ \mu$m \quad 1A' % (N, sci(d), sf(d * 1e6)),
  r'$d=\dfrac{1\times10^{-2}}{%d}$ \quad 1M\\$=%s$ m $=%s\ \mu$m \quad 1A' % (N, sci(d), sf(d * 1e6)))

# S2
N, t = 550, 40.0; d = 1e-3 / N; lam = d * sind(t) / 2
s(1, 2, 3, r'單色光垂直射向每 mm 有 %d 條線的衍射光柵，第二級亮點的衍射角是 $40.0^\circ$。求光的波長。' % N,
  r'Monochromatic light is incident normally on a grating with %d lines per mm. The second-order spot is at $40.0^\circ$. Find the wavelength.' % N,
  r'$d\sin\theta=2\lambda$：$\dfrac{1\times10^{-3}}{%d}\sin40.0^\circ=2\lambda$ \quad 1M\\$\lambda=%s$ m（%s nm） \quad 1A' % (N, sci(lam), nm(lam)),
  r'$d\sin\theta=2\lambda$: $\dfrac{1\times10^{-3}}{%d}\sin40.0^\circ=2\lambda$ \quad 1M\\$\lambda=%s$ m (%s nm) \quad 1A' % (N, sci(lam), nm(lam)))

# S3
N, lam = 380, 560e-9; d = 1e-3 / N; r = d / lam; k = int(r)
s(1, 2, 3, r'波長 560 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵，屏幕非常闊。求屏幕上亮點的總數。' % N,
  r'Light of wavelength 560 nm is incident normally on a grating with %d lines per mm; the screen is very wide. Find the total number of spots.' % N,
  r'$\dfrac{d}{\lambda}=\dfrac{%s}{560\times10^{-9}}=%s$，最高級別 %d \quad 1M\\總數 $=2(%d)+1=%d$ \quad 1A' % (sci(d), sf(r), k, k, 2 * k + 1),
  r'$\dfrac{d}{\lambda}=%s$, highest order %d \quad 1M\\total $=2(%d)+1=%d$ \quad 1A' % (sf(r), k, k, 2 * k + 1))

# S4
d, lam = 1.5e-6, 405e-9; t = asind(lam / d)
s(1, 2, 3, r'波長 405 nm 的紫色激光垂直射向縫距 $d=1.5\ \mu$m 的衍射光柵。求第一級亮點的衍射角。',
  r'Violet laser light of wavelength 405 nm is incident normally on a grating of spacing $d=1.5\ \mu$m. Find the first-order diffraction angle.',
  r'$\sin\theta=\dfrac{405\times10^{-9}}{1.5\times10^{-6}}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (sf(lam / d), deg(t)),
  r'$\sin\theta=\dfrac{405\times10^{-9}}{1.5\times10^{-6}}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (sf(lam / d), deg(t)))

# S5（附圖）
t, Dd = 22.0, 0.90; y = Dd * tand(t)
s(1, 2, 3, r'下圖是衍射光柵實驗的俯視圖（不按比例）。第一級亮點 P 的衍射角是 $22.0^\circ$，屏幕與光柵平行，相距 0.90 m。求 OP。',
  r'The figure is a top view of a grating experiment (not to scale). The first-order spot P is at $22.0^\circ$, and the screen is parallel to the grating, 0.90 m away. Find OP.',
  r'OP $=D\tan\theta=0.90\tan22.0^\circ$ \quad 1M\\$=%s$ m \quad 1A' % sf(y),
  r'OP $=D\tan\theta=0.90\tan22.0^\circ$ \quad 1M\\$=%s$ m \quad 1A' % sf(y),
  fig=scr(G(), Dd, [y], Dlab='0.90 m', angle=r'$22.0^\circ$'))

# S6
f, N = 5.08e14, 250; lam = 3.0e8 / f; d = 1e-3 / N; t = asind(lam / d)
s(1, 3, 4, r'一支激光筆發出頻率為 $5.08\times10^{14}$ Hz 的光，垂直射向每 mm 有 %d 條線的衍射光柵。求第一級亮點的衍射角。（光速 $=3.0\times10^{8}$ m s$^{-1}$）' % N,
  r'A laser pointer emits light of frequency $5.08\times10^{14}$ Hz, incident normally on a grating with %d lines per mm. Find the first-order diffraction angle. (Speed of light $=3.0\times10^{8}$ m s$^{-1}$)' % N,
  r'$\lambda=\dfrac{c}{f}=%s$ m \quad 1A\\$\sin\theta=\dfrac{\lambda}{d}=\dfrac{%s}{%s}$ \quad 1M\\$\theta=%s$ \quad 1A' % (sci(lam), sci(lam), sci(d), deg(t)),
  r'$\lambda=\dfrac{c}{f}=%s$ m \quad 1A\\$\sin\theta=\dfrac{\lambda}{d}$ \quad 1M\\$\theta=%s$ \quad 1A' % (sci(lam), deg(t)))

# S7（附圖）
lam, PP, Dd = 532e-9, 0.96, 1.60
t = atand(PP / 2 / Dd); d = lam / sind(t); N = 1e-3 / d
s(2, 3, 4, r'波長 532 nm 的激光垂直射向一塊衍射光柵。下圖（俯視圖，不按比例）中 P、P$^{\prime}$ 是兩個第一級亮點。求光柵每 mm 的線數。',
  r'Laser light of wavelength 532 nm is incident normally on a grating. In the top view (not to scale), P and P$^{\prime}$ are the two first-order spots. Find the number of lines per mm of the grating.',
  r'$\tan\theta=\dfrac{0.48}{1.60}$，$\theta=%s$ \quad 1M\\$d=\dfrac{\lambda}{\sin\theta}=%s$ m \quad 1M\\每 mm %d 條線 \quad 1A' % (deg(t), sci(d), round(N)),
  r'$\tan\theta=\dfrac{0.48}{1.60}$, $\theta=%s$ \quad 1M\\$d=\dfrac{\lambda}{\sin\theta}=%s$ m \quad 1M\\%d lines per mm \quad 1A' % (deg(t), sci(d), round(N)),
  fig=scr(G(), Dd, [PP / 2], lam='532 nm', Dlab='1.60 m', ylab=(0, '0.96 m'), both=True))

# S8
N, lam = 250, 690e-9; d = 1e-3 / N; r = d / lam; k = int(r); tk = asind(k * lam / d)
s(2, 3, 4, r'波長 690 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。求最高級別，以及該級亮點的衍射角。' % N,
  r'Light of wavelength 690 nm is incident normally on a grating with %d lines per mm. Find the highest order and the diffraction angle of that order.' % N,
  r'$\dfrac{d}{\lambda}=\dfrac{4.0\times10^{-6}}{690\times10^{-9}}=%s$，最高級別 %d \quad 1M+1A\\$\sin\theta=\dfrac{%d(690\times10^{-9})}{4.0\times10^{-6}}$，$\theta=%s$ \quad 1A' % (sf(r), k, k, deg(tk)),
  r'$\dfrac{d}{\lambda}=%s$, highest order %d \quad 1M+1A\\$\sin\theta=\dfrac{%d(690\times10^{-9})}{4.0\times10^{-6}}$, $\theta=%s$ \quad 1A' % (sf(r), k, k, deg(tk)))

# S9
lam = 488e-9; Nm = 1e-3 / (4 * lam)
s(2, 2, 3, r'要用波長 488 nm 的藍色激光看到第四級亮點，衍射光柵每 mm 的線數必須少於多少？',
  r'To see a fourth-order spot with a blue laser of wavelength 488 nm, the number of lines per mm of the grating must be less than what value?',
  r'$4\lambda<d$，$d>4(488\times10^{-9})=%s$ m \quad 1M\\每 mm 線數 $<\dfrac{1\times10^{-3}}{%s}=%d$ \quad 1A' % (sci(4 * lam), sci(4 * lam), int(Nm)),
  r'$4\lambda<d$, $d>%s$ m \quad 1M\\lines per mm $<%d$ \quad 1A' % (sci(4 * lam), int(Nm)))

# S10
N, lam = 300, 520e-9; d = 1e-3 / N; a1, a3 = asind(lam / d), asind(3 * lam / d)
s(2, 3, 4, r'波長 520 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。在中央亮點同一邊，求第一級與第三級光束之間的夾角。' % N,
  r'Light of wavelength 520 nm is incident normally on a grating with %d lines per mm. On the same side of the centre, find the angle between the first- and third-order beams.' % N,
  r'$\theta_1=\sin^{-1}\dfrac{520\times10^{-9}}{%s}=%s$ \quad 1A\\$\theta_3=\sin^{-1}\dfrac{3(520\times10^{-9})}{%s}=%s$ \quad 1A\\夾角 $=%s$ \quad 1A' % (sci(d), deg(a1), sci(d), deg(a3), deg(a3 - a1)),
  r'$\theta_1=%s$ \quad 1A\\$\theta_3=%s$ \quad 1A\\angle $=%s$ \quad 1A' % (deg(a1), deg(a3), deg(a3 - a1)))

# S11
t0 = 14.0; sn = sind(t0) * 750 / 300; tn = asind(sn)
s(2, 2, 3, r'某單色光垂直射向每 mm 有 300 條線的衍射光柵，第一級亮點在 $14.0^\circ$。改用每 mm 有 750 條線的光柵，光不變。求新的第一級衍射角。',
  r'Monochromatic light incident normally on a grating with 300 lines per mm gives a first-order spot at $14.0^\circ$. A grating with 750 lines per mm is used instead with the same light. Find the new first-order angle.',
  r'$\sin\theta\propto\dfrac{1}{d}\propto N$：$\sin\theta=\sin14.0^\circ\times\dfrac{750}{300}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (sf(sn), deg(tn)),
  r'$\sin\theta\propto\dfrac{1}{d}\propto N$: $\sin\theta=\sin14.0^\circ\times\dfrac{750}{300}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (sf(sn), deg(tn)))

# S12
lam, nw, N = 633e-9, 1.33, 500; d = 1e-3 / N; lw = lam / nw; t = asind(lw / d)
s(2, 3, 4, r'空氣中波長 633 nm 的激光在水中（折射率 1.33）垂直射向每 mm 有 %d 條線的衍射光柵，光柵及屏幕都在水中。求第一級亮點的衍射角。' % N,
  r'Laser light of wavelength 633 nm in air travels in water (refractive index 1.33) and is incident normally on a grating with %d lines per mm; the grating and screen are under water. Find the first-order diffraction angle.' % N,
  r'$\lambda_w=\dfrac{633}{1.33}=%s$ nm \quad 1A\\$\sin\theta=\dfrac{%s\times10^{-9}}{%s}$ \quad 1M\\$\theta=%s$ \quad 1A' % (nm(lw), nm(lw), sci(d), deg(t)),
  r'$\lambda_w=\dfrac{633}{1.33}=%s$ nm \quad 1A\\$\sin\theta=\dfrac{%s\times10^{-9}}{%s}$ \quad 1M\\$\theta=%s$ \quad 1A' % (nm(lw), nm(lw), sci(d), deg(t)))

# S13
N, lam, Dd = 400, 450e-9, 0.75; d = 1e-3 / N; t2 = asind(2 * lam / d); sep = 2 * Dd * tand(t2)
s(2, 3, 4, r'波長 450 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵，平直屏幕與光柵平行，相距 0.75 m。求屏幕上兩個第二級亮點之間的距離。' % N,
  r'Light of wavelength 450 nm is incident normally on a grating with %d lines per mm; a flat screen is parallel to the grating, 0.75 m away. Find the distance between the two second-order spots.' % N,
  r'$\sin\theta_2=\dfrac{2(450\times10^{-9})}{2.5\times10^{-6}}$，$\theta_2=%s$ \quad 1M\\$y_2=0.75\tan\theta_2=%s$ m \quad 1M\\距離 $=2y_2=%s$ m \quad 1A' % (deg(t2), sf(Dd * tand(t2)), sf(sep)),
  r'$\sin\theta_2=\dfrac{2(450\times10^{-9})}{2.5\times10^{-6}}$, $\theta_2=%s$ \quad 1M\\$y_2=%s$ m \quad 1M\\distance $=2y_2=%s$ m \quad 1A' % (deg(t2), sf(Dd * tand(t2)), sf(sep)))

# S14
N = 900; d = 1e-3 / N; lm = d / 2
s(2, 2, 3, r'一塊衍射光柵每 mm 有 %d 條線。光的波長要短於多少，屏幕上才會出現第二級亮點？' % N,
  r'A diffraction grating has %d lines per mm. Below what wavelength must the light be for a second-order spot to appear?' % N,
  r'$2\lambda<d=%s$ m \quad 1M\\$\lambda<%s$ nm \quad 1A' % (sci(d), nm(lm)),
  r'$2\lambda<d=%s$ m \quad 1M\\$\lambda<%s$ nm \quad 1A' % (sci(d), nm(lm)))

# S15
d = 3.2e-6
s(2, 2, 3, r'單色光垂直射向縫距 $d=3.2\ \mu$m 的衍射光柵，在非常闊的屏幕上共看到 11 個亮點。求光的波長的範圍。',
  r'Monochromatic light is incident normally on a grating of spacing $d=3.2\ \mu$m, and 11 spots are seen on a very wide screen. Find the range of the wavelength.',
  r'最高級別 5：$5\le\dfrac{d}{\lambda}<6$ \quad 1M\\$%s$ nm $<\lambda\le%s$ nm \quad 1A' % (nm(d / 6), nm(d / 5)),
  r'Highest order 5: $5\le\dfrac{d}{\lambda}<6$ \quad 1M\\$%s$ nm $<\lambda\le%s$ nm \quad 1A' % (nm(d / 6), nm(d / 5)))

# S16
N, lam = 450, 625e-9; d = 1e-3 / N; t = asind(2 * lam / d); r = d / lam
s(2, 3, 4, r'波長 625 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。屏幕上某亮點的衍射角是 $%s$。這是第幾級亮點？屏幕上還有沒有更高級別的亮點？' % (N, deg(t)),
  r'Light of wavelength 625 nm is incident normally on a grating with %d lines per mm. A spot on the screen is at $%s$. What is its order? Are there spots of higher order?' % (N, deg(t)),
  r'$n=\dfrac{d\sin\theta}{\lambda}=%s\approx2$，第二級 \quad 1M+1A\\$\dfrac{d}{\lambda}=%s$，還有第三級 \quad 1A' % (sf(d * sind(float(sf(t))) / lam), sf(r)),
  r'$n=\dfrac{d\sin\theta}{\lambda}=%s\approx2$: second order \quad 1M+1A\\$\dfrac{d}{\lambda}=%s$, so there is also a third order \quad 1A' % (sf(d * sind(float(sf(t))) / lam), sf(r)))

# S17 難
N = 400; d = 1e-3 / N; lx = 2 * 690 / 3; t = asind(2 * 690e-9 / d)
s(3, 3, 4, r'一束含有 690 nm 紅光及未知波長光 Y 的光垂直射向每 mm 有 %d 條線的衍射光柵。Y 的第三級亮線與紅光的第二級亮線重合。求 Y 的波長及重合處的衍射角。' % N,
  r'A beam containing red light of 690 nm and light Y of unknown wavelength is incident normally on a grating with %d lines per mm. The third-order line of Y coincides with the second-order red line. Find the wavelength of Y and the diffraction angle of the coincidence.' % N,
  r'$3\lambda_Y=2(690)$ \quad 1M\\$\lambda_Y=%d$ nm \quad 1A\\$\sin\theta=\dfrac{2(690\times10^{-9})}{2.5\times10^{-6}}$，$\theta=%s$ \quad 1A' % (lx, deg(t)),
  r'$3\lambda_Y=2(690)$ \quad 1M\\$\lambda_Y=%d$ nm \quad 1A\\$\sin\theta=\dfrac{2(690\times10^{-9})}{2.5\times10^{-6}}$, $\theta=%s$ \quad 1A' % (lx, deg(t)))

# S18 難
N, lam = 400, 625e-9; d = 1e-3 / N
assert abs(d / lam - 4.0) < 1e-9
s(3, 2, 4, r'波長 625 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵，屏幕非常闊。求屏幕上亮點的總數。' % N,
  r'Light of wavelength 625 nm is incident normally on a grating with %d lines per mm; the screen is very wide. Find the total number of spots on the screen.' % N,
  r'$\dfrac{d}{\lambda}=\dfrac{2.5\times10^{-6}}{625\times10^{-9}}=4.00$；第 4 級在 $\theta=90^\circ$，沿光柵表面前進，不會射到屏幕 \quad 1M\\最高可見級別 3，總數 $=7$ \quad 1A',
  r'$\dfrac{d}{\lambda}=\dfrac{2.5\times10^{-6}}{625\times10^{-9}}=4.00$; the 4th order is at $\theta=90^\circ$, along the grating surface, and does not reach the screen \quad 1M\\highest visible order 3, total $=7$ \quad 1A')

# S19 難
tw, nw = 20.0, 1.33; sa = sind(tw) * nw; ta = asind(sa)
s(3, 3, 4, r'一塊衍射光柵及屏幕浸在水中（折射率 1.33），激光由水中垂直射向光柵，第一級亮點的衍射角是 $20.0^\circ$。若把水抽走，裝置在空氣中，第一級衍射角變為多少？',
  r'A grating and screen are immersed in water (refractive index 1.33), and laser light in the water is incident normally on the grating, giving a first-order angle of $20.0^\circ$. If the water is removed so that the set-up is in air, what does the first-order angle become?',
  r'空氣中波長是水中的 1.33 倍 \quad 1M\\$\sin\theta=1.33\sin20.0^\circ=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (sf(sa), deg(ta)),
  r'The wavelength in air is 1.33 times that in water \quad 1M\\$\sin\theta=1.33\sin20.0^\circ=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (sf(sa), deg(ta)))

# S20 難
N, lam, sep = 600, 450e-9, 1.00; d = 1e-3 / N; t = asind(lam / d); Dd = sep / 2 / tand(t)
s(3, 3, 4, r'波長 450 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。平直屏幕與光柵平行，要令屏幕上兩個第一級亮點相距 1.00 m，屏幕應放在離光柵多遠？' % N,
  r'Light of wavelength 450 nm is incident normally on a grating with %d lines per mm. A flat screen is parallel to the grating. How far from the grating should the screen be for the two first-order spots to be 1.00 m apart?' % N,
  r'$\sin\theta=\dfrac{450\times10^{-9}}{%s}$，$\theta=%s$ \quad 1M\\$\tan\theta=\dfrac{0.50}{D}$ \quad 1M\\$D=%s$ m \quad 1A' % (sci(d), deg(t), sf(Dd)),
  r'$\sin\theta=\dfrac{450\times10^{-9}}{%s}$, $\theta=%s$ \quad 1M\\$\tan\theta=\dfrac{0.50}{D}$ \quad 1M\\$D=%s$ m \quad 1A' % (sci(d), deg(t), sf(Dd)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    for opts, cor, let in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    for q in Q:
        assert q['topic'] == T and q['diff'] in (1, 2, 3)
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert q['marks'] in (2, 3)
    dif = Counter(q['diff'] for q in Q)
    assert 25 <= dif[1] <= 35 and 45 <= dif[2] <= 55 and 15 <= dif[3] <= 25, dif
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= v <= 15 for v in ans.values()), ans
    nfig = sum(1 for q in Q if 'fig' in q or 'fig_zh' in q)
    sqfig = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q))
    assert sqfig >= 15, sqfig
    return kinds, dif, ans, nfig, sqfig


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
