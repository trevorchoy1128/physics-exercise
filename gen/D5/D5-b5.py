# D5 新題 批次 D5-b5：影響磁場的因素（比例題、線圖）及線圈與螺線管
import math
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb

TOPICS = {
    'factors': {'zh': '影響磁場的因素', 'en': 'Factors affecting magnetic field'},
    'coil': {'zh': '線圈與螺線管', 'en': 'Coils and solenoids'},
}

MU0 = 4 * math.pi * 1e-7
K = MU0 / (2 * math.pi)   # 2e-7
MUZ = r'（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）'
MUE = r'($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)'
UT = r'$\mu$T'


# ---------------- 數字格式 ----------------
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
    from decimal import Decimal, ROUND_HALF_UP
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def S(x, n=3):
    """科學記數法（已加 $）。"""
    return '$' + sci(x, n) + '$'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def wsym(x, y, out=True, r=0.17):
    """⊙（出紙）或 ⊗（入紙）。"""
    s = r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    if out:
        s += r'\fill (%.3f,%.3f) circle (%.3f);' % (x, y, r * 0.28)
    else:
        d = r * 0.68
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - d, y - d, x + d, y + d, x - d, y + d, x + d, y - d)
    return s


def mini_graphs(kinds, xlab, ylab):
    """四幅小線圖 A–D。o 過原點直線、h 反比曲線、e 平方反比曲線、d 下降直線、i 正截距直線、q 拋物線、f 水平線。"""
    s = PIC
    w, h = 2.2, 1.8
    for k, kind in enumerate(kinds):
        x0 = k * 3.3
        s += r'\draw[thick,-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,0) node[right,font=\footnotesize] {%s};' % (x0, x0 + w, xlab)
        s += r'\draw[thick,-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,%.2f) node[above,font=\footnotesize] {%s};' % (x0, x0, h, ylab)
        s += r'\node[below left,font=\footnotesize,inner sep=1pt] at (%.2f,0) {0};' % x0
        if kind == 'o':
            s += r'\draw[very thick] (%.2f,0) -- (%.2f,1.4);' % (x0, x0 + 1.8)
        elif kind == 'i':
            s += r'\draw[very thick] (%.2f,0.55) -- (%.2f,1.5);' % (x0, x0 + 1.8)
        elif kind == 'd':
            s += r'\draw[very thick] (%.2f,1.4) -- (%.2f,0.1);' % (x0, x0 + 1.8)
        elif kind == 'f':
            s += r'\draw[very thick] (%.2f,0.9) -- (%.2f,0.9);' % (x0, x0 + 1.8)
        else:
            if kind == 'h':
                f, a = (lambda z: 0.25 / z), 0.18
            elif kind == 'e':
                f, a = (lambda z: 0.10 / z ** 2), 0.27
            else:
                f, a = (lambda z: 1.4 * (z / 1.8) ** 2), 0.0
            pts = ' -- '.join('(%.3f,%.3f)' % (x0 + a + (1.8 - a) * i / 40, f(a + (1.8 - a) * i / 40)) for i in range(41))
            s += r'\draw[very thick] %s;' % pts
        s += r'\node[font=\bfseries] at (%.2f,-0.6) {%s};' % (x0 + w / 2, 'ABCD'[k])
    return s + END


def grid_graph(nx, ny, xper, yper, xlab, ylab, pts=(), lines=(), curves=(), xfmt='%.1f', yfmt='%.1f', labels=(), xstep=1, ystep=1):
    """方格紙：1 cm 大格、0.2 cm 小格（正方形）。數據單位。"""
    b = r'\begin{tikzpicture}[font=\small]'
    b += r'\draw[step=0.2,gray!35,very thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[step=1,gray!80,thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.1f,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.1f);' % (nx + 0.6, ny + 0.6)
    for i in range(0, nx + 1, xstep):
        b += r'\draw (%d,0) -- (%d,-0.1) node[below,font=\scriptsize] {%s};' % (i, i, xfmt % (i * xper))
    for j in range(ystep, ny + 1, ystep):
        b += r'\draw (0,%d) -- (-0.1,%d) node[left,font=\scriptsize] {%s};' % (j, j, yfmt % (j * yper))
    b += r'\node[below] at (%.1f,-0.55) {%s};' % (nx / 2, xlab)
    b += r'\node[above right] at (0,%.1f) {%s};' % (ny + 0.6, ylab)
    for x, y in pts:
        X, Y = x / xper, y / yper
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.12,0.12) (%.3f,%.3f) -- ++(-0.12,0.12) (%.3f,%.3f) -- ++(0.12,-0.12) (%.3f,%.3f) -- ++(-0.12,-0.12);' % ((X, Y) * 4)
    for (x1, y1), (x2, y2) in lines:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xper, y1 / yper, x2 / xper, y2 / yper)
    for c in curves:
        b += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (x / xper, y / yper) for x, y in c)
    for x, y, lab in labels:
        b += r'\node[fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (x / xper, y / yper, lab)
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


def sol_body(x0=0.0, nt=6, up=True, r=0.8, p=0.6, core=False, leads=True, lead_len=0.7):
    """側視螺線管：前面線段（實線，有箭咀）及後面線段（虛線）。up=True：前面電流向上 → 左端 N。"""
    s = ''
    L = nt * p
    if core:
        s += r'\fill[gray!25] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0 - 0.35, -0.6 * r, x0 + L + 0.35, 0.6 * r)
    s += r'\draw[gray!45,thin] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x0 - 0.15, r, x0 + L + 0.15, r, x0 - 0.15, -r, x0 + L + 0.15, -r)
    for i in range(nt):
        x = x0 + i * p
        s += r'\draw[gray!70,dash pattern=on 1.6pt off 1.2pt] (%.3f,%.3f) to[bend left=12] (%.3f,%.3f);' % (x + p / 2, r, x + p, -r)
    for i in range(nt):
        x = x0 + i * p
        dec = r',postaction={decorate},decoration={markings,mark=at position 0.55 with {\arrow{Stealth[length=2.4mm,width=2mm]}}}' if i % 2 == 1 else ''
        if up:
            s += r'\draw[line width=1.3pt%s] (%.3f,%.3f) to[bend right=14] (%.3f,%.3f);' % (dec, x, -r, x + p / 2, r)
        else:
            s += r'\draw[line width=1.3pt%s] (%.3f,%.3f) to[bend left=14] (%.3f,%.3f);' % (dec, x + p / 2, r, x, -r)
    if leads:
        s += r'\draw[line width=1.0pt] (%.3f,%.3f) -- ++(0,%.3f) (%.3f,%.3f) -- ++(0,%.3f);' % (x0, -r, -lead_len, x0 + L, -r, -lead_len)
    return s


def solenoid(nt=6, up=True, lab=('P', 'Q'), pts=(), core=False):
    p, r = 0.6, 0.8
    L = nt * p
    s = PIC + sol_body(0, nt, up, r, p, core)
    if lab:
        s += r'\node[left] at (%.3f,0) {%s}; \node[right] at (%.3f,0) {%s};' % (-0.3, lab[0], L + 0.3, lab[1])
    for x, y, t in pts:
        s += r'\fill (%.3f,%.3f) circle (1.8pt); \node[above right,fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x, y, x + 0.05, y + 0.05, t)
    return s + END


def coil_end(L, cw=True):
    lab = {'zh': '由 A 端觀看', 'en': 'viewed from end A'}[L]
    s = PIC + r'\draw[thick] (0,0) circle (1.0);'
    if cw:
        s += r'\draw[thick,-{Stealth[length=2.6mm]}] (10:1) arc (10:-10:1); \draw[thick,-{Stealth[length=2.6mm]}] (170:1) arc (170:190:1);'
        s += r'\draw[thick,-{Stealth[length=2.6mm]}] (100:1) arc (100:80:1);'
    else:
        s += r'\draw[thick,-{Stealth[length=2.6mm]}] (-10:1) arc (-10:10:1); \draw[thick,-{Stealth[length=2.6mm]}] (190:1) arc (190:170:1);'
        s += r'\draw[thick,-{Stealth[length=2.6mm]}] (80:1) arc (80:100:1);'
    s += r'\draw[thick] (-0.15,-0.99) -- (-0.25,-1.5) (0.15,-0.99) -- (0.25,-1.5);'
    s += r'\node[below] at (0,-1.55) {%s};' % lab
    return s + END


def sol_circuit(L):
    t = {'zh': ('螺線管', '變阻器'), 'en': ('solenoid', 'rheostat')}[L]
    s = PIC + sol_body(1.5, 6, True, 0.8, 0.6, leads=False)
    s += r'\node[above] at (3.3,0.85) {%s};' % t[0]
    y = -2.9
    s += r'\draw[thick] (1.5,-0.8) -- (1.5,-1.4) -- (0,-1.4) -- (0,%.2f) -- (1.55,%.2f);' % (y, y)
    s += r'\draw[thick] (5.1,-0.8) -- (5.1,-1.4) -- (6.6,-1.4) -- (6.6,%.2f) -- (5.6,%.2f);' % (y, y)
    s += r'\draw[thick] (1.55,%.2f) -- (1.55,%.2f); \draw[line width=2.2pt] (1.85,%.2f) -- (1.85,%.2f);' % (y - 0.4, y + 0.4, y - 0.2, y + 0.2)
    s += r'\draw[thick] (1.85,%.2f) -- (3.0,%.2f); \draw[thick] (3.3,%.2f) circle (0.3); \node at (3.3,%.2f) {A};' % (y, y, y, y)
    s += r'\draw[thick] (3.6,%.2f) -- (4.6,%.2f); \draw[thick] (4.6,%.2f) rectangle (5.6,%.2f);' % (y, y, y - 0.18, y + 0.18)
    s += r'\draw[thick,-{Stealth[length=2mm]}] (4.7,%.2f) -- (5.5,%.2f);' % (y - 0.45, y + 0.45)
    s += r'\node[below] at (5.1,%.2f) {%s};' % (y - 0.45, t[1])
    return s + END


def wire_PQ(L, rp, rq):
    s = PIC + wsym(0, 0, True)
    s += r'\node[left,inner sep=4pt] at (-0.17,0) {%s};' % {'zh': '導線', 'en': 'wire'}[L]
    xp, xq = 2.2, 4.4
    s += r'\draw[dashed,gray] (0.17,0) -- (%.2f,0);' % (xq + 0.3)
    s += r'\fill (%.2f,0) circle (1.6pt) node[above,inner sep=3pt] {P}; \fill (%.2f,0) circle (1.6pt) node[above,inner sep=3pt] {Q};' % (xp, xq)
    s += dimh(0, xp, -0.55, rp) + dimh(0, xq, -1.35, rq)
    return s + END


def compass_fig(L):
    t = {'zh': ('導線（電流向上）', '指南針', '北'), 'en': ('wire (current upwards)', 'compass', 'N')}[L]
    s = PIC + wsym(0, 0, True)
    s += r'\node[below,inner sep=4pt] at (0,-0.17) {%s};' % t[0]
    s += r'\draw[thick] (0,2.4) circle (0.42); \draw[thick,-{Stealth[length=2mm]}] (0,2.1) -- (0,2.72);'
    s += r'\node[right,inner sep=5pt] at (0.42,2.4) {%s};' % t[1]
    s += r'\draw[gray] (-0.25,0) -- (-1.0,0) (-0.5,2.4) -- (-1.0,2.4);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-0.85,0) -- (-0.85,2.4) node[midway,left] {5.0 cm};'
    s += r'\draw[thick,-{Stealth[length=2.2mm]}] (3.2,0.6) -- (3.2,1.8) node[above] {%s};' % t[2]
    return s + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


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


def u(x, unit):
    """數值選項：x 取三位有效數字 + 單位。"""
    return '%s %s' % (sf(x, 3), unit)


Q = []
# 以下題目分檔寫在同一檔案內

# =====================================================================
# 影響磁場的因素：MC（33）
# =====================================================================
T = 'factors'

# F1
B1, r1, r2 = 25.0, 4.0, 10.0
B2 = B1 * r1 / r2
Q.append(mc(T, 1,
    r'一條長直導線載有穩定電流。在距離導線 4.0 cm 處，該電流所產生的磁場為 25 %s。在距離導線 10.0 cm 處，該電流所產生的磁場是多少？' % UT,
    r'A long straight wire carries a steady current. At a distance of 4.0 cm from the wire, the magnetic field produced by the current is 25 %s. What is the magnetic field produced at a distance of 10.0 cm from the wire?' % UT,
    '%s %s' % (sf(B2, 2), UT), ['%s %s' % (sf(B1 * (r1 / r2) ** 2, 2), UT), '%s %s' % (sf(B1 * r2 / r1, 3), UT), '%s %s' % (sf(B1 / r2, 2), UT)], 'A',
    r'$B\propto\dfrac{1}{r}$：$B=25\times\dfrac{4.0}{10.0}=%s$ %s。以平方反比計得 %s %s；以為 $B\propto r$ 得 %s %s；只把 25 除以 10 得 %s %s。' % (sf(B2, 2), UT, sf(B1 * (r1 / r2) ** 2, 2), UT, sf(B1 * r2 / r1, 3), UT, sf(B1 / r2, 2), UT),
    r'$B\propto\dfrac{1}{r}$: $B=25\times\dfrac{4.0}{10.0}=%s$ %s. An inverse-square law gives %s %s; taking $B\propto r$ gives %s %s; simply dividing 25 by 10 gives %s %s.' % (sf(B2, 2), UT, sf(B1 * (r1 / r2) ** 2, 2), UT, sf(B1 * r2 / r1, 3), UT, sf(B1 / r2, 2), UT)))

# F2
Q.append(mc(T, 1,
    r'一個長螺線管載有 0.80 A 的電流時，管內中央的磁場為 3.2 mT。若電流增至 2.0 A（其他不變），管內中央的磁場是多少？',
    r'When a long solenoid carries a current of 0.80 A, the magnetic field at the centre inside it is 3.2 mT. If the current is increased to 2.0 A (nothing else changed), what is the magnetic field at the centre?',
    '8.0 mT', ['1.3 mT', '20 mT', '4.4 mT'], 'B',
    r'$B=\mu_0nI\propto I$：$B=3.2\times\dfrac{2.0}{0.80}=8.0$ mT。1.3 mT 是把比例倒轉；20 mT 是以為 $B\propto I^2$；4.4 mT 是把電流的增加量 1.2 直接加到 3.2 上。',
    r'$B=\mu_0nI\propto I$: $B=3.2\times\dfrac{2.0}{0.80}=8.0$ mT. 1.3 mT inverts the ratio; 20 mT assumes $B\propto I^2$; 4.4 mT simply adds the increase of 1.2 to 3.2.'))

# F3
Q.append(mc(T, 1,
    r'一條長直導線載有穩定電流。下列哪一幅線圖最能表示該電流所產生的磁場 $B$ 怎樣隨與導線的距離 $r$ 改變？',
    r'A long straight wire carries a steady current. Which graph best shows how the magnetic field $B$ produced by the current varies with the distance $r$ from the wire?',
    'C', ['A', 'B', 'D'], 'C',
    r'$B=\dfrac{\mu_0I}{2\pi r}$，$B$ 與 $r$ 成反比，線圖是一條向下彎、愈來愈接近橫軸的曲線（C）。A 是下降直線；B 是平方反比曲線，下降得太快（若把 $r$ 加倍，$B$ 只減半，不是變為 $\frac14$）；D 表示 $B\propto r$。',
    r'$B=\dfrac{\mu_0I}{2\pi r}$, so $B$ is inversely proportional to $r$: a curve that falls and approaches the horizontal axis (C). A is a falling straight line; B is an inverse-square curve that falls too quickly (doubling $r$ only halves $B$, not quarters it); D shows $B\propto r$.',
    fig=mini_graphs(['d', 'e', 'h', 'o'], '$r$', '$B$'), optfig=True))

# F4
Q.append(mc(T, 1,
    r'一名學生計算一條載有穩定電流的長直導線周圍的磁場 $B$，並繪畫 $B$ 對 $\dfrac{1}{r}$ 的線圖，其中 $r$ 是與導線的距離。下列哪一幅線圖最能表示結果？',
    r'A student calculates the magnetic field $B$ around a long straight wire carrying a steady current and plots $B$ against $\dfrac{1}{r}$, where $r$ is the distance from the wire. Which graph best shows the result?',
    'D', ['A', 'B', 'C'], 'D',
    r'$B=\dfrac{\mu_0I}{2\pi}\cdot\dfrac{1}{r}$，所以 $B$ 對 $\dfrac1r$ 的線圖是通過原點的直線，斜率為 $\dfrac{\mu_0I}{2\pi}$（D）。A 有正截距，表示 $\dfrac1r\to0$（無限遠處）時仍有磁場；B 是 $B$ 對 $r$ 的形狀；C 是下降直線。',
    r'$B=\dfrac{\mu_0I}{2\pi}\cdot\dfrac{1}{r}$, so the graph of $B$ against $\dfrac1r$ is a straight line through the origin with slope $\dfrac{\mu_0I}{2\pi}$ (D). A has a positive intercept, meaning a field even when $\dfrac1r\to0$ (infinitely far away); B is the shape of $B$ against $r$; C is a falling straight line.',
    fig=mini_graphs(['i', 'h', 'd', 'o'], '$\\frac{1}{r}$', '$B$'), optfig=True))

# F5
Q.append(mc(T, 1,
    r'一個長螺線管的匝數及長度不變。下列哪一幅線圖最能表示管內中央的磁場 $B$ 怎樣隨電流 $I$ 改變？',
    r'The number of turns and the length of a long solenoid are kept constant. Which graph best shows how the magnetic field $B$ at the centre inside the solenoid varies with the current $I$?',
    'A', ['B', 'C', 'D'], 'A',
    r'$B=\dfrac{\mu_0NI}{l}$，$N$ 和 $l$ 不變時 $B\propto I$，線圖是通過原點的直線（A）。B 是 $B\propto I^2$；C 表示電流愈大磁場愈弱；D 表示 $B$ 與 $I$ 無關。',
    r'$B=\dfrac{\mu_0NI}{l}$; with $N$ and $l$ constant, $B\propto I$: a straight line through the origin (A). B shows $B\propto I^2$; C shows a weaker field for a larger current; D shows $B$ independent of $I$.',
    fig=mini_graphs(['o', 'q', 'h', 'f'], '$I$', '$B$'), optfig=True))

# F6
Q.append(mc(T, 1,
    r'P 是一條載有穩定電流的長直導線附近的一點。下列哪一項改變不會改變 P 點的磁場的量值？',
    r'P is a point near a long straight wire carrying a steady current. Which of the following changes does NOT change the magnitude of the magnetic field at P?',
    ('把電流反向', 'Reversing the current'),
    [('把電流加倍', 'Doubling the current'), ('把 P 移近導線至原來距離的一半', 'Moving P closer to half its original distance from the wire'),
     ('把電流減半，並把 P 移至原來距離的兩倍', 'Halving the current and moving P to twice its original distance')], 'C',
    r'$B=\dfrac{\mu_0I}{2\pi r}$ 只取決於電流的大小及距離。把電流反向只會令磁場方向反轉，量值不變。電流加倍令 $B$ 加倍；距離減半令 $B$ 加倍；電流減半而距離加倍令 $B$ 變為 $\frac14$。',
    r'$B=\dfrac{\mu_0I}{2\pi r}$ depends only on the size of the current and the distance. Reversing the current only reverses the direction of the field; its magnitude is unchanged. Doubling the current doubles $B$; halving the distance doubles $B$; halving the current and doubling the distance makes $B$ one quarter.'))

# F7
Q.append(mc(T, 2,
    r'在距離一條長直導線 $r$ 處，導線中電流 $I$ 所產生的磁場為 $B$。若電流增至 $1.5I$，在距離導線 $0.5r$ 處的磁場是多少？',
    r'At a distance $r$ from a long straight wire, the magnetic field produced by the current $I$ in the wire is $B$. If the current is increased to $1.5I$, what is the magnetic field at a distance $0.5r$ from the wire?',
    '$3B$', ['$0.75B$', '$6B$', '$1.5B$'], 'C',
    r'$B\propto\dfrac{I}{r}$：$\dfrac{1.5}{0.5}=3$，新磁場為 $3B$。$0.75B$ 是把 $I$ 和 $r$ 相乘；$6B$ 是以為 $B\propto\dfrac{1}{r^2}$；$1.5B$ 是漏了距離的改變。',
    r'$B\propto\dfrac{I}{r}$: $\dfrac{1.5}{0.5}=3$, so the new field is $3B$. $0.75B$ multiplies $I$ by $r$; $6B$ assumes $B\propto\dfrac{1}{r^2}$; $1.5B$ ignores the change in distance.'))

# F8
Q.append(mc(T, 2,
    r'一條長直導線中的電流增加 20%，同時把觀察點 P 移至離導線遠 20% 的位置。P 點由電流產生的磁場會怎樣改變？',
    r'The current in a long straight wire is increased by 20%, and at the same time the observation point P is moved to a position 20% farther from the wire. How does the magnetic field due to the current at P change?',
    ('不變', 'It is unchanged.'),
    [('增加 20%', 'It increases by 20%.'), ('增加 44%', 'It increases by 44%.'), ('減少 17%', 'It decreases by 17%.')], 'A',
    r'$B\propto\dfrac{I}{r}$：$\dfrac{1.2}{1.2}=1$，磁場不變。「增加 20%」漏了距離的改變；「增加 44%」是把兩個 1.2 相乘；「減少 17%」只考慮距離（$\dfrac{1}{1.2}=0.83$）而漏了電流。',
    r'$B\propto\dfrac{I}{r}$: $\dfrac{1.2}{1.2}=1$, so the field is unchanged. ‘Increases by 20%’ ignores the change in distance; ‘increases by 44%’ multiplies the two factors of 1.2; ‘decreases by 17%’ considers only the distance ($\dfrac{1}{1.2}=0.83$) and ignores the current.'))

# F9
Q.append(mc(T, 3,
    r'一條長直導線中的電流增加 50%，同時點 P 與導線的距離減少 25%。P 點由電流產生的磁場增加多少？',
    r'The current in a long straight wire is increased by 50% while the distance of point P from the wire is decreased by 25%. By how much does the magnetic field due to the current at P increase?',
    '100%', ['12.5%', '167%', '75%'], 'B',
    r'$\dfrac{B_2}{B_1}=\dfrac{I_2}{I_1}\times\dfrac{r_1}{r_2}=\dfrac{1.5}{0.75}=2$，即增加 100%。12.5% 是把 1.5 乘 0.75；167% 是以為 $B\propto\dfrac{1}{r^2}$（$\dfrac{1.5}{0.75^2}=2.67$）；75% 是把 50% 和 25% 直接相加。',
    r'$\dfrac{B_2}{B_1}=\dfrac{I_2}{I_1}\times\dfrac{r_1}{r_2}=\dfrac{1.5}{0.75}=2$, an increase of 100%. 12.5% multiplies 1.5 by 0.75; 167% assumes $B\propto\dfrac{1}{r^2}$ ($\dfrac{1.5}{0.75^2}=2.67$); 75% simply adds 50% and 25%.'))

# F10
Q.append(mc(T, 2,
    r'長直導線 X 載有電流 $I$，長直導線 Y 載有電流 $3I$。點 P 與 X 相距 $r$，點 Q 與 Y 相距 $2r$。兩條導線相距很遠，互不影響。Y 在 Q 點所產生的磁場與 X 在 P 點所產生的磁場之比是多少？',
    r'Long straight wire X carries a current $I$ and long straight wire Y carries a current $3I$. Point P is at a distance $r$ from X and point Q is at a distance $2r$ from Y. The two wires are far apart and do not affect each other. What is the ratio of the field due to Y at Q to the field due to X at P?',
    '3 : 2', ['3 : 4', '6 : 1', '2 : 3'], 'D',
    r'$\dfrac{B_Q}{B_P}=\dfrac{3I/(2r)}{I/r}=\dfrac{3}{2}$。3 : 4 是以為 $B\propto\dfrac{1}{r^2}$；6 : 1 是把 3 和 2 相乘；2 : 3 是把比例倒轉。',
    r'$\dfrac{B_Q}{B_P}=\dfrac{3I/(2r)}{I/r}=\dfrac{3}{2}$. 3 : 4 assumes $B\propto\dfrac{1}{r^2}$; 6 : 1 multiplies 3 by 2; 2 : 3 inverts the ratio.'))

# F11
Q.append(mc(T, 2,
    r'一條載有穩定電流的長直導線在距離它 1.5 cm 處所產生的磁場為 $B_0$。在距離導線多遠的地方，電流所產生的磁場會是 $\dfrac{B_0}{3}$？',
    r'The field produced by a steady current in a long straight wire is $B_0$ at 1.5 cm from the wire. At what distance from the wire is the field due to the current $\dfrac{B_0}{3}$?',
    '4.5 cm', ['0.50 cm', '2.6 cm', '13.5 cm'], 'C',
    r'$B\propto\dfrac1r$，磁場變為 $\dfrac13$，距離要變為 3 倍：$3\times1.5=4.5$ cm。0.50 cm 是把距離除以 3（磁場反而增強）；2.6 cm 是以為 $B\propto\dfrac{1}{r^2}$（$1.5\sqrt3$）；13.5 cm 是乘以 9。',
    r'$B\propto\dfrac1r$; for the field to become $\dfrac13$, the distance must be tripled: $3\times1.5=4.5$ cm. 0.50 cm divides the distance by 3 (the field would increase); 2.6 cm assumes $B\propto\dfrac{1}{r^2}$ ($1.5\sqrt3$); 13.5 cm multiplies by 9.'))

# F12
Q.append(mc(T, 1,
    r'一個長螺線管內的磁場為 $B$。若把螺線管壓縮至原來長度的一半（匝數不變，仍可當作長螺線管），並把電流加倍，管內的磁場變為多少？',
    r'The magnetic field inside a long solenoid is $B$. If the solenoid is compressed to half its original length (same number of turns, still treated as a long solenoid) and the current is doubled, what does the field inside become?',
    '$4B$', ['$B$', '$2B$', '$\\dfrac{B}{4}$'], 'D',
    r'$B=\dfrac{\mu_0NI}{l}$：$I$ 加倍令 $B$ 加倍，$l$ 減半又令 $B$ 加倍，所以變為 $4B$。$B$ 是以為兩個改變互相抵消；$2B$ 是漏了其中一個改變；$\dfrac B4$ 是以為 $B\propto l$。',
    r'$B=\dfrac{\mu_0NI}{l}$: doubling $I$ doubles $B$, and halving $l$ doubles $B$ again, giving $4B$. $B$ assumes the two changes cancel; $2B$ ignores one of the changes; $\dfrac B4$ assumes $B\propto l$.'))

# F13
r13 = 1.2 / 1.6
Q.append(mc(T, 2,
    r'一條長彈簧圈（slinky）水平拉開成一個長螺線管，載有電流時管內中央的磁場為 $B$。把彈簧圈拉長至原來長度的 1.6 倍，並把電流增至原來的 1.2 倍。管內中央的磁場變為多少？',
    r'A long slinky spring is stretched horizontally to form a long solenoid. With a current, the field at the centre inside is $B$. The slinky is stretched to 1.6 times its original length and the current is increased to 1.2 times its original value. What does the field at the centre become?',
    '$%sB$' % sf(r13, 2), ['$%sB$' % sf(1.2 * 1.6, 3), '$%sB$' % sf(1.6 / 1.2, 3), '$%sB$' % sf(1.2 / 1.6 ** 2, 3)], 'A',
    r'匝數不變，$B\propto\dfrac{I}{l}$：$\dfrac{1.2}{1.6}=%s$，即 $%sB$。$%sB$ 是把兩個因子相乘；$%sB$ 是把比例倒轉；$%sB$ 是以為 $B\propto\dfrac{1}{l^2}$。' % (sf(r13, 2), sf(r13, 2), sf(1.92, 3), sf(1.6 / 1.2, 3), sf(1.2 / 1.6 ** 2, 3)),
    r'The number of turns is unchanged, so $B\propto\dfrac{I}{l}$: $\dfrac{1.2}{1.6}=%s$, i.e. $%sB$. $%sB$ multiplies the two factors; $%sB$ inverts the ratio; $%sB$ assumes $B\propto\dfrac{1}{l^2}$.' % (sf(r13, 2), sf(r13, 2), sf(1.92, 3), sf(1.6 / 1.2, 3), sf(1.2 / 1.6 ** 2, 3))))

# F14
Q.append(mc(T, 3,
    r'一個長螺線管接到一個內阻可略的電池，管內的磁場為 $B$。把螺線管拆開，改用同一種導線、長度為原來兩倍的一段導線，在同一條膠管上繞成兩層，螺線管的長度不變，再接到同一個電池。連接導線的電阻可略去不計。管內的磁場變為多少？',
    r'A long solenoid is connected to a battery of negligible internal resistance, and the field inside is $B$. The solenoid is unwound and a piece of the same type of wire, twice the original length, is wound in two layers on the same plastic tube so that the solenoid length is unchanged. It is connected to the same battery. The resistance of the connecting wires is negligible. What does the field inside become?',
    '$B$', ['$2B$', '$4B$', '$\\dfrac{B}{2}$'], 'B',
    r'導線長度加倍，匝數 $N$ 加倍；但電阻 $R\propto$ 長度也加倍，電流 $I=\dfrac{V}{R}$ 減半。$B=\dfrac{\mu_0NI}{l}\propto NI$ 不變。$2B$ 漏了電流減半；$4B$ 以為電流也加倍；$\dfrac B2$ 只考慮了電流減半。',
    r'Doubling the wire length doubles the number of turns $N$, but the resistance $R\propto$ length also doubles, so the current $I=\dfrac{V}{R}$ halves. $B=\dfrac{\mu_0NI}{l}\propto NI$ is unchanged. $2B$ ignores the halved current; $4B$ assumes the current also doubles; $\dfrac B2$ considers only the halved current.'))

# F15
r15 = (300 / 0.25 * 2.0) / (200 / 0.10 * 1.0)
Q.append(mc(T, 2,
    r'螺線管 X 有 200 匝，長 0.10 m，載有 1.0 A 的電流；螺線管 Y 有 300 匝，長 0.25 m，載有 2.0 A 的電流。兩者都可當作長螺線管。Y 內的磁場與 X 內的磁場之比是多少？',
    r'Solenoid X has 200 turns, is 0.10 m long and carries a current of 1.0 A; solenoid Y has 300 turns, is 0.25 m long and carries a current of 2.0 A. Both can be treated as long solenoids. What is the ratio of the field inside Y to the field inside X?',
    sf(r15, 2), [sf(1 / r15, 2), sf(300 * 0.25 * 2 / (200 * 0.10), 2), sf(300 * 2 / 200, 2)], 'C',
    r'$\dfrac{B_Y}{B_X}=\dfrac{(300/0.25)(2.0)}{(200/0.10)(1.0)}=\dfrac{2400}{2000}=%s$。%s 是把比例倒轉；%s 是把長度乘而不是除；%s 是漏了長度。' % (sf(r15, 2), sf(1 / r15, 2), sf(7.5, 2), sf(3.0, 2)),
    r'$\dfrac{B_Y}{B_X}=\dfrac{(300/0.25)(2.0)}{(200/0.10)(1.0)}=\dfrac{2400}{2000}=%s$. %s inverts the ratio; %s multiplies by the length instead of dividing; %s ignores the lengths.' % (sf(r15, 2), sf(1 / r15, 2), sf(7.5, 2), sf(3.0, 2))))

# F16
gX = grid_graph(8, 6, 0.5, 1.0, '$I$ / A', '$B$ / mT', lines=[((0, 0), (4.0, 6.0)), ((0, 0), (4.0, 2.4))],
                labels=[(4.25, 6.0, 'X'), (4.25, 2.4, 'Y')])
Q.append(mc(T, 2,
    r'兩個長度相同的長螺線管 X 和 Y，改變電流 $I$，管內中央的磁場 $B$ 隨之改變。下圖顯示兩者的 $B$ 對 $I$ 線圖。X 的匝數與 Y 的匝數之比是多少？',
    r'Two long solenoids X and Y have the same length. The magnetic field $B$ at the centre inside each changes as the current $I$ is varied. The graph shows $B$ against $I$. What is the ratio of the number of turns of X to that of Y?',
    '2.5', ['0.40', '6.3', '0.90'], 'D',
    r'$B=\dfrac{\mu_0N}{l}I$，斜率 $=\dfrac{\mu_0N}{l}\propto N$（$l$ 相同）。X 的斜率 $=\dfrac{6.0}{4.0}=1.5$ mT A$^{-1}$，Y 的斜率 $=\dfrac{2.4}{4.0}=0.60$ mT A$^{-1}$，比為 $\dfrac{1.5}{0.60}=2.5$。0.40 是倒轉；6.3 是把斜率比平方；0.90 是把兩個斜率相減（$1.5-0.60$）誤當作比。',
    r'$B=\dfrac{\mu_0N}{l}I$, so slope $=\dfrac{\mu_0N}{l}\propto N$ (same $l$). Slope of X $=\dfrac{6.0}{4.0}=1.5$ mT A$^{-1}$, slope of Y $=\dfrac{2.4}{4.0}=0.60$ mT A$^{-1}$; ratio $=\dfrac{1.5}{0.60}=2.5$. 0.40 is inverted; 6.3 squares the ratio of slopes; 0.90 wrongly uses the difference between the slopes ($1.5-0.60$) as the ratio.',
    fig=gX))

# F17
I17 = 2 * math.pi * (0.20e-3 / 50) / MU0
gF17 = grid_graph(10, 5, 5, 0.04, '$\\dfrac{1}{r}$ / m$^{-1}$', '$B$ / mT', lines=[((0, 0), (50, 0.20))], xfmt='%.0f', yfmt='%.2f', xstep=2)
Q.append(mc(T, 3,
    r'下圖顯示一條長直導線中的電流所產生的磁場 $B$ 對 $\dfrac1r$ 的線圖，$r$ 是與導線的距離。導線中的電流是多少？%s' % MUZ,
    r'The graph shows the magnetic field $B$ produced by the current in a long straight wire plotted against $\dfrac1r$, where $r$ is the distance from the wire. What is the current in the wire? %s' % MUE,
    u(I17, 'A'), [u(I17 / (2 * math.pi), 'A'), u(I17 * 2 * math.pi, 'A'), '$%s$ A' % sci(I17 * 1e-3, 3)], 'A',
    r'斜率 $=\dfrac{0.20\times10^{-3}}{50}=4.0\times10^{-6}$ T m $=\dfrac{\mu_0I}{2\pi}$，$I=\dfrac{2\pi(4.0\times10^{-6})}{4\pi\times10^{-7}}=%s$ A。漏了 $2\pi$ 得 %s A；多乘一個 $2\pi$ 得 %s A；沒有把 mT 化為 T 得 $%s$ A。' % (sf(I17), sf(I17 / (2 * math.pi)), sf(I17 * 2 * math.pi), sci(I17 * 1e-3)),
    r'Slope $=\dfrac{0.20\times10^{-3}}{50}=4.0\times10^{-6}$ T m $=\dfrac{\mu_0I}{2\pi}$, so $I=\dfrac{2\pi(4.0\times10^{-6})}{4\pi\times10^{-7}}=%s$ A. Omitting $2\pi$ gives %s A; an extra factor of $2\pi$ gives %s A; not converting mT to T gives $%s$ A.' % (sf(I17), sf(I17 / (2 * math.pi)), sf(I17 * 2 * math.pi), sci(I17 * 1e-3)),
    fig=gF17))

# F18
Q.append(mc(T, 1,
    r'一條長直導線載有穩定電流 $I$，$B$ 是在距離導線 $r$ 處該電流所產生的磁場。以下哪些陳述是正確的？\\(1) 在同一個 $r$，$B$ 對 $I$ 的線圖是一條通過原點的直線。\\(2) 在同一個 $I$，$B$ 對 $r$ 的線圖是一條通過原點的直線。\\(3) 在同一個 $I$，$B$ 與 $r$ 的乘積是一個常數。',
    r'A long straight wire carries a steady current $I$, and $B$ is the field due to the current at a distance $r$ from the wire. Which of the following statements is/are correct?\\(1) At a fixed $r$, the graph of $B$ against $I$ is a straight line through the origin.\\(2) At a fixed $I$, the graph of $B$ against $r$ is a straight line through the origin.\\(3) At a fixed $I$, the product of $B$ and $r$ is a constant.',
    st('13'), [st('1'), st('2'), st('23')], 'B',
    r'$B=\dfrac{\mu_0I}{2\pi r}$：(1) $B\propto I$，正確。(2) $B\propto\dfrac1r$，$B$ 對 $r$ 是曲線，錯誤。(3) $Br=\dfrac{\mu_0I}{2\pi}$ 是常數，正確。',
    r'$B=\dfrac{\mu_0I}{2\pi r}$: (1) $B\propto I$, correct. (2) $B\propto\dfrac1r$, so $B$ against $r$ is a curve; incorrect. (3) $Br=\dfrac{\mu_0I}{2\pi}$ is a constant; correct.'))

# F19
tab19 = table([('$r$ / cm', ['1.0', '2.0', '3.0', '4.0', '5.0']), ('$B$ / %s' % UT, ['60', '30', '20', '12', '12'])], hw=1.8, cw=1.2)
Q.append(mc(T, 2,
    r'一名學生計算一條載有穩定電流的長直導線在不同距離 $r$ 處所產生的磁場 $B$，結果如下表。其中一個數值計錯了。是哪一個？',
    r'A student calculates the magnetic field $B$ produced by a steady current in a long straight wire at different distances $r$ from the wire. The results are shown in the table. One value has been calculated wrongly. Which one?',
    ('$r=4.0$ cm 的數值', 'The value at $r=4.0$ cm'),
    [('$r=2.0$ cm 的數值', 'The value at $r=2.0$ cm'), ('$r=3.0$ cm 的數值', 'The value at $r=3.0$ cm'), ('$r=5.0$ cm 的數值', 'The value at $r=5.0$ cm')], 'C',
    r'$B\propto\dfrac1r$，所以 $Br$ 應為常數：$1.0\times60=2.0\times30=3.0\times20=5.0\times12=60$，只有 $4.0\times12=48$ 不符，應約為 15 %s。若只看到最後兩個數值相同，可能誤選 5.0 cm。' % UT,
    r'$B\propto\dfrac1r$, so $Br$ should be constant: $1.0\times60=2.0\times30=3.0\times20=5.0\times12=60$; only $4.0\times12=48$ does not fit. It should be about 15 %s. Noticing only that the last two values are equal may lead to choosing 5.0 cm.' % UT,
    fig=tab19))

# F20
I20 = 6.0e-3 / (MU0 * 4000)
gF20 = grid_graph(5, 8, 1, 1, '$n$ / $10^3$ m$^{-1}$', '$B$ / mT', lines=[((0, 0), (5, 7.5))], xfmt='%.0f', yfmt='%.0f')
Q.append(mc(T, 2,
    r'一名學生用多個每單位長度匝數 $n$ 不同的長螺線管，每個都載有相同的電流 $I$。下圖顯示管內中央的磁場 $B$ 與 $n$ 的關係。$I$ 是多少？%s' % MUZ,
    r'A student uses several long solenoids with different numbers of turns per unit length $n$, each carrying the same current $I$. The graph shows how the field $B$ at the centre inside depends on $n$. What is $I$? %s' % MUE,
    u(I20, 'A'), ['$%s$ A' % sci(I20 * 1e-3), u(I20 / (2 * math.pi), 'A'), u(I20 * 2 * math.pi, 'A')], 'D',
    r'$B=\mu_0nI$，斜率 $=\mu_0I=\dfrac{6.0\times10^{-3}}{4000}=1.5\times10^{-6}$ T m，$I=\dfrac{1.5\times10^{-6}}{4\pi\times10^{-7}}=%s$ A。沒有把 mT 化為 T 得 $%s$ A；錯用長直導線公式而多除 $2\pi$ 或多乘 $2\pi$ 得另外兩個答案。' % (sf(I20), sci(I20 * 1e-3)),
    r'$B=\mu_0nI$, so slope $=\mu_0I=\dfrac{6.0\times10^{-3}}{4000}=1.5\times10^{-6}$ T m and $I=\dfrac{1.5\times10^{-6}}{4\pi\times10^{-7}}=%s$ A. Not converting mT to T gives $%s$ A; wrongly bringing in a factor $2\pi$ from the long-wire formula gives the other two answers.' % (sf(I20), sci(I20 * 1e-3)),
    fig=gF20))

# F21
r21 = 4.0 * 3
Q.append(mc(T, 2,
    r'一條豎直的長直導線載有穩定電流。在距離導線 4.0 cm 處，電流所產生的磁場與該處地球磁場的水平分量大小相等。若把電流增至原來的 3 倍，在距離導線多遠處，電流所產生的磁場才會與地球磁場的水平分量大小相等？',
    r'A vertical long straight wire carries a steady current. At 4.0 cm from the wire, the field produced by the current is equal in magnitude to the horizontal component of the Earth’s field there. If the current is increased to 3 times its original value, at what distance from the wire is the field produced by the current equal in magnitude to the horizontal component of the Earth’s field?',
    u(r21, 'cm'), [u(4.0 / 3, 'cm'), u(4.0 * 9, 'cm'), u(4.0 * math.sqrt(3), 'cm')], 'B',
    r'$B=\dfrac{\mu_0I}{2\pi r}$，要 $B$ 不變，$r\propto I$：$r=4.0\times3=%s$ cm。%s cm 是誤以為 $r$ 與 $I$ 成反比；%s cm 是誤以為 $r\propto I^2$；%s cm 是誤用平方反比關係。' % (sf(r21), sf(4.0 / 3), sf(36.0), sf(4 * math.sqrt(3))),
    r'$B=\dfrac{\mu_0I}{2\pi r}$; for the same $B$, $r\propto I$: $r=4.0\times3=%s$ cm. %s cm wrongly takes $r$ inversely proportional to $I$; %s cm wrongly takes $r\propto I^2$; %s cm wrongly uses an inverse-square law.' % (sf(r21), sf(4.0 / 3), sf(36.0), sf(4 * math.sqrt(3)))))

# F22
B22 = 7.5 * (480 / 300) * (8 / 10)
Q.append(mc(T, 3,
    r'一條直流架空電纜水平懸掛。非繁忙時間電纜載有 300 A 的電流，電流在電纜正下方 8.0 m 的 X 點所產生的磁場為 7.5 %s。繁忙時間電流增至 480 A。電流在電纜正下方 10.0 m 的 Y 點所產生的磁場是多少？' % UT,
    r'A d.c. overhead cable hangs horizontally. At off-peak hours it carries a current of 300 A, and the field due to the current at point X, 8.0 m directly below the cable, is 7.5 %s. At peak hours the current rises to 480 A. What field does the current now produce at point Y, 10.0 m directly below the cable?' % UT,
    u(B22, UT), [u(7.5 * 1.6 * 0.64, UT), u(7.5 / 1.6 * 1.25, UT), u(7.5 * 1.6 * 1.25, UT)], 'C',
    r'$B_2=7.5\times\dfrac{480}{300}\times\dfrac{8.0}{10.0}=%s$ %s。以平方反比計得 %s %s；把電流比及距離比都倒轉得 %s %s；只把距離比倒轉得 %s %s。' % (sf(B22), UT, sf(7.5 * 1.6 * 0.64), UT, sf(7.5 / 1.6 * 1.25), UT, sf(15.0), UT),
    r'$B_2=7.5\times\dfrac{480}{300}\times\dfrac{8.0}{10.0}=%s$ %s. An inverse-square law gives %s %s; inverting both the current ratio and the distance ratio gives %s %s; inverting only the distance ratio gives %s %s.' % (sf(B22), UT, sf(7.5 * 1.6 * 0.64), UT, sf(7.5 / 1.6 * 1.25), UT, sf(15.0), UT)))

# F23
Q.append(mc(T, 2,
    r'P 點在一條載有穩定電流的長直導線附近。以下哪些改變可以令觀察點的磁場（由電流產生）變為原來 P 點的一半？\\(1) 保持電流不變，改在離導線兩倍距離的點觀察。\\(2) 把電流加倍，同時改在離導線一半距離的點觀察。\\(3) 把電流減半，仍在 P 點觀察。',
    r'Point P is near a long straight wire carrying a steady current. Which of the following changes would make the field due to the current at the point of observation half of the original field at P?\\(1) Keeping the current unchanged and observing at a point twice as far from the wire.\\(2) Doubling the current and observing at a point half as far from the wire.\\(3) Halving the current and still observing at P.',
    st('13'), [st('12'), st('23'), st('123')], 'A',
    r'$B\propto\dfrac{I}{r}$：(1) $\dfrac{1}{2}$，正確。(2) $\dfrac{2}{0.5}=4$，磁場變為四倍，錯誤。(3) $\dfrac{0.5}{1}=\dfrac12$，正確。',
    r'$B\propto\dfrac{I}{r}$: (1) gives $\dfrac{1}{2}$; correct. (2) gives $\dfrac{2}{0.5}=4$, four times the field; incorrect. (3) gives $\dfrac{0.5}{1}=\dfrac12$; correct.'))

# F24
Q.append(mc(T, 2,
    r'一個長螺線管內中央的磁場 $B$ 對電流 $I$ 的線圖是一條通過原點的直線。把它換成一個長度相同、但匝數只有一半的長螺線管。新的 $B$ 對 $I$ 線圖是怎樣的？',
    r'The graph of the field $B$ at the centre inside a long solenoid against the current $I$ is a straight line through the origin. It is replaced by a long solenoid of the same length but only half the number of turns. What is the new graph of $B$ against $I$ like?',
    ('通過原點的直線，斜率減半', 'A straight line through the origin with half the slope'),
    [('通過原點的直線，斜率加倍', 'A straight line through the origin with twice the slope'),
     ('通過原點的直線，斜率不變', 'A straight line through the origin with the same slope'),
     ('斜率不變，但有正截距的直線', 'A straight line with the same slope but a positive intercept')], 'B',
    r'$B=\dfrac{\mu_0N}{l}I$，斜率 $=\dfrac{\mu_0N}{l}$。$N$ 減半而 $l$ 不變，斜率減半；$I=0$ 時 $B=0$，線圖仍通過原點。斜率加倍是把比例倒轉；斜率不變是以為 $B$ 與匝數無關；有截距是誤以為沒有電流時仍有磁場。',
    r'$B=\dfrac{\mu_0N}{l}I$, so slope $=\dfrac{\mu_0N}{l}$. Halving $N$ with $l$ unchanged halves the slope; $B=0$ when $I=0$, so the line still passes through the origin. Twice the slope inverts the ratio; the same slope assumes $B$ does not depend on the turns; an intercept wrongly implies a field with no current.'))

# F25
Q.append(mc(T, 3,
    r'一條載有穩定電流的長直導線在距離它 4.0 cm 的 P 點所產生的磁場為 30 %s。把電流減少 25%%。在比 P 點近導線 1.0 cm 的 Q 點，電流現時所產生的磁場是多少？' % UT,
    r'The field produced by a steady current in a long straight wire at point P, 4.0 cm from the wire, is 30 %s. The current is then reduced by 25%%. What field does the current now produce at point Q, which is 1.0 cm closer to the wire than P?' % UT,
    '30 %s' % UT, ['%s %s' % (sf(30 * 0.75, 3), UT), '40 %s' % UT, '18 %s' % UT], 'D',
    r'新距離 $=3.0$ cm。$B_2=30\times0.75\times\dfrac{4.0}{3.0}=30$ %s，不變。22.5 %s 漏了距離的改變；40 %s 漏了電流的改變；18 %s 是誤把新距離當作 5.0 cm。' % (UT, UT, UT, UT),
    r'The new distance is 3.0 cm. $B_2=30\times0.75\times\dfrac{4.0}{3.0}=30$ %s, unchanged. 22.5 %s ignores the change in distance; 40 %s ignores the change in current; 18 %s wrongly takes the new distance as 5.0 cm.' % (UT, UT, UT, UT)))

# F27
Q.append(mc(T, 1,
    r'下列哪一項不會影響一個長螺線管內中央的磁場的大小？',
    r'Which of the following does NOT affect the magnitude of the magnetic field at the centre inside a long solenoid?',
    ('螺線管的截面積', 'The cross-sectional area of the solenoid'),
    [('螺線管中的電流', 'The current in the solenoid'), ('螺線管的匝數', 'The number of turns of the solenoid'), ('螺線管的長度', 'The length of the solenoid')], 'D',
    r'$B=\dfrac{\mu_0NI}{l}$，只取決於電流 $I$、匝數 $N$ 及長度 $l$（即每單位長度的匝數 $n=\dfrac Nl$），與截面積無關。',
    r'$B=\dfrac{\mu_0NI}{l}$ depends only on the current $I$, the number of turns $N$ and the length $l$ (i.e. the turns per unit length $n=\dfrac Nl$), not on the cross-sectional area.'))

# F28
Q.append(mc(T, 1,
    r'若與一條載有穩定電流的長直導線的距離增至原來的三倍，該電流所產生的磁場變為原來的多少倍？',
    r'If the distance from a long straight wire carrying a steady current is increased to three times its original value, the field due to the current becomes how many times its original value?',
    '$\\dfrac13$', ['$\\dfrac19$', '3', '$\\dfrac{1}{\\sqrt3}$'], 'A',
    r'$B\propto\dfrac1r$，距離變為 3 倍，磁場變為 $\dfrac13$。$\dfrac19$ 是平方反比；3 是以為 $B\propto r$；$\dfrac{1}{\sqrt3}$ 是以為 $B\propto\dfrac{1}{\sqrt r}$。',
    r'$B\propto\dfrac1r$; tripling the distance makes the field $\dfrac13$. $\dfrac19$ is an inverse-square law; 3 assumes $B\propto r$; $\dfrac{1}{\sqrt3}$ assumes $B\propto\dfrac{1}{\sqrt r}$.'))

# F29
tab29 = table([('$r$ / cm', ['2.0', '2.5', '$X$', '8.0']), ('$B$ / %s' % UT, ['50', '40', '25', '$Y$'])], hw=1.8, cw=1.2)
Q.append(mc(T, 3,
    r'下表顯示一條載有穩定電流的長直導線周圍，在不同距離 $r$ 處由電流產生的磁場 $B$。$X$ 和 $Y$ 是多少？',
    r'The table shows the field $B$ due to a steady current in a long straight wire at different distances $r$ from the wire. What are $X$ and $Y$?',
    ('$X=4.0$，$Y=12.5$', '$X=4.0$, $Y=12.5$'),
    [('$X=4.0$，$Y=3.1$', '$X=4.0$, $Y=3.1$'), ('$X=2.8$，$Y=12.5$', '$X=2.8$, $Y=12.5$'), ('$X=3.3$，$Y=-70$', '$X=3.3$, $Y=-70$')], 'B',
    r'$Br$ 是常數 $=2.0\times50=100$ %s cm。$X=\dfrac{100}{25}=4.0$ cm，$Y=\dfrac{100}{8.0}=12.5$ %s。$Y=3.1$ 是用平方反比（$50\times(\frac{2.0}{8.0})^2$）；$X=2.8$ 是用平方反比（$2.0\sqrt2$）；$X=3.3$、$Y=-70$ 是誤以為 $B$ 隨 $r$ 均勻下降（每 cm 減 20 %s）。' % (UT, UT, UT),
    r'$Br$ is constant $=2.0\times50=100$ %s cm. $X=\dfrac{100}{25}=4.0$ cm, $Y=\dfrac{100}{8.0}=12.5$ %s. $Y=3.1$ uses an inverse-square law ($50\times(\frac{2.0}{8.0})^2$); $X=2.8$ uses an inverse-square law ($2.0\sqrt2$); $X=3.3$, $Y=-70$ wrongly assumes $B$ falls uniformly with $r$ (20 %s per cm).' % (UT, UT, UT),
    fig=tab29))

# F30
Q.append(mc(T, 2,
    r'兩個長螺線管 P 和 Q 的長度相同。P 有 400 匝，載有 0.50 A 的電流；Q 有 250 匝。Q 要載有多大的電流，管內的磁場才與 P 內的相同？',
    r'Two long solenoids P and Q have the same length. P has 400 turns and carries a current of 0.50 A; Q has 250 turns. What current must Q carry for the field inside it to be the same as that inside P?',
    '0.80 A', ['0.31 A', '0.50 A', '1.6 A'], 'C',
    r'$B\propto NI$（$l$ 相同）：$400\times0.50=250I$，$I=0.80$ A。0.31 A 是把匝數比倒轉；0.50 A 以為電流相同即可；1.6 A 是把 0.80 A 再乘 2。',
    r'$B\propto NI$ (same $l$): $400\times0.50=250I$, so $I=0.80$ A. 0.31 A inverts the turns ratio; 0.50 A assumes the same current is enough; 1.6 A doubles 0.80 A again.'))

# F31
Q.append(mc(T, 3,
    r'一個長螺線管用直徑為 $d$ 的漆包線在一條膠管上緊密地繞成一層，接到一個內阻可略的電池，管內的磁場為 $B$。改用同一種金屬、直徑為 $\dfrac d2$ 的漆包線，在同一條膠管上緊密地繞成一層，螺線管長度不變，再接到同一個電池。管內的磁場變為多少？（漆包線的絕緣層厚度可略去不計。）',
    r'A long solenoid is made by winding enamelled wire of diameter $d$ closely in one layer on a plastic tube, and is connected to a battery of negligible internal resistance. The field inside is $B$. Enamelled wire of the same metal but of diameter $\dfrac d2$ is wound closely in one layer on the same tube with the same solenoid length, and connected to the same battery. What does the field inside become? (Neglect the thickness of the insulation.)',
    '$\\dfrac{B}{4}$', ['$2B$', '$B$', '$\\dfrac{B}{8}$'], 'A',
    r'線徑減半，每單位長度匝數 $n=\dfrac1d$ 加倍，所以匝數及導線總長度都加倍；截面積變為 $\dfrac14$。$R=\dfrac{\rho L}{A}$ 變為 $2\times4=8$ 倍，電流變為 $\dfrac18$。$B=\mu_0nI$ 變為 $2\times\dfrac18=\dfrac14$。$2B$ 漏了電阻；$B$ 只計導線長度加倍；$\dfrac B8$ 漏了 $n$ 加倍。',
    r'Halving the wire diameter doubles the turns per unit length $n=\dfrac1d$, so the number of turns and the total wire length both double, while the cross-sectional area becomes $\dfrac14$. $R=\dfrac{\rho L}{A}$ becomes $2\times4=8$ times, so the current becomes $\dfrac18$. $B=\mu_0nI$ becomes $2\times\dfrac18=\dfrac14$ of its value. $2B$ ignores the resistance; $B$ considers only the doubled length; $\dfrac B8$ ignores the doubling of $n$.'))

# F32
r32 = K / 8.0e-6
gF32 = grid_graph(10, 8, 1, 10, '$I$ / A', '$B$ / %s' % UT, lines=[((0, 0), (10, 80))], xfmt='%.0f', yfmt='%.0f', xstep=2)
Q.append(mc(T, 2,
    r'P 是一條長直導線旁的一個固定點。下圖顯示導線中的電流 $I$ 在 P 點所產生的磁場 $B$ 怎樣隨 $I$ 改變。P 點與導線相距多遠？%s' % MUZ,
    r'P is a fixed point near a long straight wire. The graph shows how the field $B$ produced at P by the current $I$ in the wire varies with $I$. How far is P from the wire? %s' % MUE,
    '2.5 cm', ['16 cm', '0.025 cm', '40 cm'], 'B',
    r'斜率 $=\dfrac{80\times10^{-6}}{10}=8.0\times10^{-6}$ T A$^{-1}=\dfrac{\mu_0}{2\pi r}$，$r=\dfrac{2\times10^{-7}}{8.0\times10^{-6}}=0.025$ m $=2.5$ cm。16 cm 是漏了 $2\pi$（$\dfrac{\mu_0}{\text{斜率}}$）；0.025 cm 是把單位 m 誤當作 cm；40 cm 是把 $\dfrac1r=40$ m$^{-1}$ 誤當作 $r$。',
    r'Slope $=\dfrac{80\times10^{-6}}{10}=8.0\times10^{-6}$ T A$^{-1}=\dfrac{\mu_0}{2\pi r}$, so $r=\dfrac{2\times10^{-7}}{8.0\times10^{-6}}=0.025$ m $=2.5$ cm. 16 cm omits $2\pi$ ($\dfrac{\mu_0}{\text{slope}}$); 0.025 cm mistakes metres for centimetres; 40 cm takes $\dfrac1r=40$ m$^{-1}$ as $r$.',
    fig=gF32))

# F33
Q.append(mc(T, 2,
    r'一個長螺線管載有穩定電流。以下哪些改變（每次只作一項）都能令管內中央的磁場加倍？\\(1) 把電流加倍。\\(2) 長度不變，把匝數加倍。\\(3) 把匝數及長度都加倍，並把電流加倍。',
    r'A long solenoid carries a steady current. Which of the following changes (one at a time) would each double the field at the centre inside it?\\(1) Doubling the current.\\(2) Doubling the number of turns with the length unchanged.\\(3) Doubling both the number of turns and the length, and doubling the current.',
    st('123'), [st('12'), st('1'), st('13')], 'D',
    r'$B=\mu_0\dfrac{N}{l}I$。(1) $I$ 加倍，$B$ 加倍。(2) $\dfrac Nl$ 加倍，$B$ 加倍。(3) $\dfrac Nl$ 不變，但 $I$ 加倍，$B$ 加倍。三項都正確。',
    r'$B=\mu_0\dfrac{N}{l}I$. (1) $I$ doubles, so $B$ doubles. (2) $\dfrac Nl$ doubles, so $B$ doubles. (3) $\dfrac Nl$ is unchanged but $I$ doubles, so $B$ doubles. All three are correct.'))

# F34
I34 = 4.0
k34 = 1 / (K * I34) * 0.01 / 1e4          # 1/B（10^4 T^-1）每 cm
gF34 = grid_graph(6, 8, 1, 1, '$r$ / cm', r'$\dfrac{1}{B}$ / $10^{4}$ T$^{-1}$', lines=[((0, 0), (6, 6 * k34))], pts=[(2.0, 2 * k34), (4.0, 4 * k34)], xfmt='%.0f', yfmt='%.0f')
assert abs(k34 - 1.25) < 1e-9
I34_cm = 4.0 / (K * 5.0e4) / 100 * 1e4     # 沒有把 cm 化為 m
I34_inv = MU0 / (2 * math.pi * 0.040 * 2.0e-5)   # 公式倒轉
I34_no2pi = 0.040 / (MU0 * 5.0e4)           # 漏了 2π
Q.append(mc(T, 2,
    r'下圖顯示一條載有穩定電流的長直導線周圍，電流所產生的磁場 $B$ 的倒數 $\dfrac1B$ 對與導線的距離 $r$ 的線圖。導線中的電流是多少？%s' % MUZ,
    r'The graph shows the reciprocal $\dfrac1B$ of the field $B$ produced by a steady current in a long straight wire against the distance $r$ from the wire. What is the current in the wire? %s' % MUE,
    u(I34, 'A'), [u(I34 * 100, 'A'), u(I34_inv, 'A'), u(I34_no2pi, 'A')], 'C',
    r'$B=\dfrac{\mu_0I}{2\pi r}$，所以 $\dfrac1B=\dfrac{2\pi}{\mu_0I}r$，線圖是通過原點的直線。由線圖，$r=4.0$ cm 時 $\dfrac1B=5.0\times10^{4}$ T$^{-1}$，即 $B=2.0\times10^{-5}$ T。$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.040)(2.0\times10^{-5})}{4\pi\times10^{-7}}=%s$ A。%s A 是沒有把 cm 化為 m；%s A 是把公式錯寫成 $I=\dfrac{\mu_0}{2\pi rB}$；%s A 是漏了 $2\pi$。' % (sf(I34), sf(I34 * 100), sf(I34_inv), sf(I34_no2pi)),
    r'$B=\dfrac{\mu_0I}{2\pi r}$, so $\dfrac1B=\dfrac{2\pi}{\mu_0I}r$ and the graph is a straight line through the origin. From the graph, $\dfrac1B=5.0\times10^{4}$ T$^{-1}$ at $r=4.0$ cm, i.e. $B=2.0\times10^{-5}$ T. $I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.040)(2.0\times10^{-5})}{4\pi\times10^{-7}}=%s$ A. %s A does not convert cm to m; %s A wrongly uses $I=\dfrac{\mu_0}{2\pi rB}$; %s A omits $2\pi$.' % (sf(I34), sf(I34 * 100), sf(I34_inv), sf(I34_no2pi)),
    fig=gF34))

# =====================================================================
# 線圈與螺線管：MC（17）
# =====================================================================
T = 'coil'

# C1
Q.append(mc(T, 1,
    r'圖示一個載電流的螺線管，箭咀表示線圈前面部分的電流方向，虛線表示線圈後面的部分。下列哪一項正確指出 P 端的極性及管內磁場的方向？',
    r'The figure shows a current-carrying solenoid. The arrows show the direction of the current in the front part of the coil; the dashed lines show the part of the coil at the back. Which of the following correctly gives the polarity of end P and the direction of the field inside the solenoid?',
    ('S 極；由 P 指向 Q', 'S-pole; from P to Q'),
    [('N 極；由 P 指向 Q', 'N-pole; from P to Q'), ('N 極；由 Q 指向 P', 'N-pole; from Q to P'), ('S 極；由 Q 指向 P', 'S-pole; from Q to P')], 'A',
    r'線圈前面的電流向下。由 Q 端觀看，電流沿逆時針方向，所以 Q 端是 N 極，P 端是 S 極（或用右手握拳定則：四指沿電流方向，拇指指向 Q）。螺線管內的磁場由 S 極指向 N 極，即由 P 指向 Q。',
    r'The current in the front of the coil flows downwards. Seen from end Q the current is anticlockwise, so Q is an N-pole and P is an S-pole (or by the right-hand grip rule: fingers along the current, thumb points to Q). Inside the solenoid the field points from the S-pole to the N-pole, i.e. from P to Q.',
    fig=solenoid(6, False, ('P', 'Q'))))

# C2
B_c2 = MU0 * 300 * 2.5 / 0.060
Q.append(mc(T, 1,
    r'一個用來磁化螺絲批批咀的磁化器是一個長 6.0 cm、有 300 匝的線圈，可當作長螺線管。線圈載有 2.5 A 的電流時，管內中央的磁場是多少？%s' % MUZ,
    r'A magnetiser for screwdriver bits is a coil 6.0 cm long with 300 turns, which can be treated as a long solenoid. What is the field at the centre inside when the coil carries a current of 2.5 A? %s' % MUE,
    S(B_c2) + ' T', [S(B_c2 / (2 * math.pi)) + ' T', S(B_c2 / 100) + ' T', S(MU0 * 300 * 2.5 * 0.060) + ' T'], 'C',
    r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(300)(2.5)}{0.060}=%s$ T。多除 $2\pi$（混淆長直導線公式）得 $%s$ T；把長度以 6.0（cm）代入得 $%s$ T；把長度乘而不是除得 $%s$ T。' % (sci(B_c2), sci(B_c2 / (2 * math.pi)), sci(B_c2 / 100), sci(MU0 * 300 * 2.5 * 0.060)),
    r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(300)(2.5)}{0.060}=%s$ T. Dividing by $2\pi$ (confusing with the long-wire formula) gives $%s$ T; substituting the length as 6.0 (cm) gives $%s$ T; multiplying by the length instead of dividing gives $%s$ T.' % (sci(B_c2), sci(B_c2 / (2 * math.pi)), sci(B_c2 / 100), sci(MU0 * 300 * 2.5 * 0.060))))

# C3
N_c3 = 8.0e-3 * 0.30 / (MU0 * 2.5)
Q.append(mc(T, 2,
    r'一個長 0.30 m 的長螺線管載有 2.5 A 的電流時，管內中央的磁場為 8.0 mT。螺線管約有多少匝？%s' % MUZ,
    r'When a long solenoid 0.30 m long carries a current of 2.5 A, the field at the centre inside it is 8.0 mT. About how many turns does the solenoid have? %s' % MUE,
    '%d' % round(N_c3), ['%d' % round(N_c3 / 0.30), '%d' % round(N_c3 * 0.30), '%d' % round(N_c3 / (2 * math.pi))], 'B',
    r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(8.0\times10^{-3})(0.30)}{(4\pi\times10^{-7})(2.5)}=%d$。%d 是每米的匝數（漏乘長度）；%d 是多乘了一次長度；%d 是多除 $2\pi$。' % (round(N_c3), round(N_c3 / 0.3), round(N_c3 * 0.3), round(N_c3 / (2 * math.pi))),
    r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(8.0\times10^{-3})(0.30)}{(4\pi\times10^{-7})(2.5)}=%d$. %d is the number of turns per metre (not multiplied by the length); %d multiplies by the length once too often; %d wrongly divides by $2\pi$.' % (round(N_c3), round(N_c3 / 0.3), round(N_c3 * 0.3), round(N_c3 / (2 * math.pi)))))

# C4
B_c4 = MU0 * 1.2 / 0.40e-3
Q.append(mc(T, 2,
    r'把直徑 0.40 mm 的漆包線在一條長膠管上緊密地繞成一層，成為一個長螺線管，並使它載有 1.2 A 的電流。管內中央的磁場約是多少？（漆包線的絕緣層厚度可略去不計。）%s' % MUZ,
    r'Enamelled wire of diameter 0.40 mm is wound closely in one layer on a long plastic tube to form a long solenoid carrying a current of 1.2 A. What is the approximate field at the centre inside? (Neglect the thickness of the insulation.) %s' % MUE,
    u(B_c4 * 1e3, 'mT'), [u(2 * B_c4 * 1e3, 'mT'), u(B_c4 * 1e3 / 2, 'mT'), u(B_c4 * 1e3 / 10, 'mT')], 'D',
    r'相鄰線圈互相緊貼，$n=\dfrac{1}{0.40\times10^{-3}}=2500$ m$^{-1}$。$B=\mu_0nI=(4\pi\times10^{-7})(2500)(1.2)=%s$ mT。%s mT 是用半徑 0.20 mm 計 $n$；%s mT 是以為每匝佔兩倍線徑；%s mT 是單位換算錯誤。' % (sf(B_c4 * 1e3), sf(2 * B_c4 * 1e3), sf(B_c4 * 1e3 / 2), sf(B_c4 * 1e3 / 10)),
    r'Adjacent turns touch, so $n=\dfrac{1}{0.40\times10^{-3}}=2500$ m$^{-1}$. $B=\mu_0nI=(4\pi\times10^{-7})(2500)(1.2)=%s$ mT. %s mT uses the radius 0.20 mm to find $n$; %s mT assumes each turn takes up twice the diameter; %s mT comes from a unit-conversion error.' % (sf(B_c4 * 1e3), sf(2 * B_c4 * 1e3), sf(B_c4 * 1e3 / 2), sf(B_c4 * 1e3 / 10))))

# C5
Q.append(mc(T, 1,
    r'醫院的磁力共振（MRI）掃描器用一個載有很大電流的線圈產生強大的磁場，病人躺在線圈內接受掃描。進入掃描室前，病人必須除去髮夾、鎖匙等鐵製物件。主要原因是',
    r'A magnetic resonance imaging (MRI) scanner in a hospital uses a coil carrying a very large current to produce a strong magnetic field, and the patient lies inside the coil during the scan. Before entering the scanner room, patients must remove iron objects such as hairpins and keys. The main reason is that',
    ('鐵製物件會被強大的磁場磁化，並被猛力吸向線圈。', 'iron objects are magnetised by the strong field and pulled violently towards the coil.'),
    [('鐵製物件會令線圈中的電流增大。', 'iron objects would increase the current in the coil.'),
     ('鐵製物件會令線圈內磁場的方向反轉。', 'iron objects would reverse the direction of the field inside the coil.'),
     ('鐵製物件會令線圈失去磁性。', 'iron objects would make the coil lose its magnetism.')], 'B',
    r'鐵是磁性物質，在強大的磁場中會被磁化，並受到很大的吸力，可能高速飛向線圈，令人受傷。鐵製物件不會改變線圈中的電流；線圈內磁場的方向由電流方向決定；線圈的磁場來自電流，不會因鐵而消失。',
    r'Iron is a magnetic material. In a strong field it becomes magnetised and experiences a large attractive force, so it may fly towards the coil at high speed and injure people. Iron objects do not change the current in the coil; the direction of the field inside is set by the current direction; the coil’s field comes from the current and does not disappear because of the iron.'))

# C6
Q.append(mc(T, 2,
    r'一個扁平的圓形線圈載有穩定電流。以下哪些有關線圈中心的磁場的陳述是正確的？\\(1) 增加線圈的匝數（半徑及電流不變），中心的磁場增強。\\(2) 增大線圈的半徑（匝數及電流不變），中心的磁場增強。\\(3) 中心的磁場方向與線圈平面垂直。',
    r'A flat circular coil carries a steady current. Which of the following statements about the field at the centre of the coil is/are correct?\\(1) Increasing the number of turns (same radius and current) strengthens the field at the centre.\\(2) Increasing the radius of the coil (same number of turns and current) strengthens the field at the centre.\\(3) The field at the centre is perpendicular to the plane of the coil.',
    st('13'), [st('12'), st('3'), st('123')], 'C',
    r'(1) 每匝都在中心產生同方向的磁場，匝數愈多磁場愈強，正確。(2) 半徑愈大，導線離中心愈遠，中心的磁場愈弱，錯誤。(3) 用右手握拳定則，線圈各部分在中心的磁場都垂直於線圈平面，正確。',
    r'(1) Each turn gives a field in the same direction at the centre, so more turns give a stronger field; correct. (2) With a larger radius the wire is farther from the centre, so the field there is weaker; incorrect. (3) By the right-hand grip rule, every part of the coil gives a field at the centre perpendicular to the plane of the coil; correct.'))

# C7
Q.append(mc(T, 2,
    r'一名學生把絕緣導線繞在一根鐵釘上，接到電池，製成電磁鐵，用來吸起萬字夾。下列哪一項改變會令電磁鐵吸起較少萬字夾？',
    r'A student winds insulated wire around an iron nail and connects it to a battery to make an electromagnet for picking up paper clips. Which of the following changes would make the electromagnet pick up fewer paper clips?',
    ('用一條鋁棒代替鐵釘', 'Replacing the iron nail with an aluminium rod'),
    [('在同一段鐵釘上多繞一些匝數', 'Winding more turns on the same length of the nail'), ('增加線圈中的電流', 'Increasing the current in the coil'),
     ('把線圈繞得更緊密，使每單位長度的匝數增加', 'Winding the coil more closely so that there are more turns per unit length')], 'D',
    r'鋁不是磁性物質，不能像鐵芯那樣大大增強磁場，所以電磁鐵變弱。增加匝數、增加電流、增加每單位長度的匝數都會令磁場增強。',
    r'Aluminium is not a magnetic material and cannot greatly strengthen the field as an iron core does, so the electromagnet becomes weaker. More turns, a larger current or more turns per unit length all strengthen the field.'))

# C8
Q.append(mc(T, 1,
    r'一個螺線管、一個變阻器及一個電池串聯。調節變阻器，使電路的總電阻增加（電流方向不變）。螺線管內的磁場的大小及螺線管兩端的極性會怎樣？',
    r'A solenoid, a rheostat and a battery are connected in series. The rheostat is adjusted so that the total resistance of the circuit increases (the current direction is unchanged). What happens to the magnitude of the field inside the solenoid and the polarities of its ends?',
    ('磁場減弱；極性不變', 'The field becomes weaker; the polarities are unchanged.'),
    [('磁場增強；極性不變', 'The field becomes stronger; the polarities are unchanged.'), ('磁場減弱；兩端極性互換', 'The field becomes weaker; the polarities are reversed.'),
     ('磁場不變；極性不變', 'The field is unchanged; the polarities are unchanged.')], 'A',
    r'總電阻增加，電流 $I=\dfrac{V}{R}$ 減小，$B=\mu_0nI$ 減弱。極性只取決於電流方向，電流方向不變，極性也不變。',
    r'The total resistance increases, so the current $I=\dfrac{V}{R}$ decreases and $B=\mu_0nI$ becomes weaker. The polarities depend only on the current direction, which is unchanged.'))

# C9
Q.append(mc(T, 2,
    r'一條導線連續地繞在一條很長的膠管上：左半部每米繞 1200 匝，右半部每米繞 800 匝，兩部分都可當作長螺線管。導線載有穩定電流。左半部中部的磁場與右半部中部的磁場之比是多少？',
    r'A wire is wound continuously on a very long plastic tube: the left half has 1200 turns per metre and the right half has 800 turns per metre. Each part can be treated as a long solenoid. The wire carries a steady current. What is the ratio of the field in the middle of the left half to that in the middle of the right half?',
    '3 : 2', ['2 : 3', '1 : 1', '9 : 4'], 'B',
    r'同一條導線，兩部分的電流相同，$B=\mu_0nI\propto n$：$\dfrac{B_L}{B_R}=\dfrac{1200}{800}=\dfrac32$。2 : 3 是倒轉；1 : 1 是以為電流相同磁場便相同；9 : 4 是誤以為 $B\propto n^2$。',
    r'It is the same wire, so both parts carry the same current and $B=\mu_0nI\propto n$: $\dfrac{B_L}{B_R}=\dfrac{1200}{800}=\dfrac32$. 2 : 3 is inverted; 1 : 1 assumes the same current gives the same field; 9 : 4 wrongly takes $B\propto n^2$.'))

# C10
Q.append(mc(T, 3,
    r'兩個長螺線管 X 和 Y 用同一種導線繞在直徑相同的膠管上。X 有 $N$ 匝，長度為 $l$；Y 有 $2N$ 匝，長度為 $\dfrac l2$。兩者並聯接到一個內阻可略的電池，連接導線的電阻可略去不計。Y 內的磁場與 X 內的磁場之比是多少？',
    r'Two long solenoids X and Y are wound with the same type of wire on tubes of the same diameter. X has $N$ turns and length $l$; Y has $2N$ turns and length $\dfrac l2$. They are connected in parallel to a battery of negligible internal resistance; the resistance of the connecting wires is negligible. What is the ratio of the field inside Y to the field inside X?',
    '2 : 1', ['4 : 1', '1 : 1', '8 : 1'], 'C',
    r'並聯時兩者電壓相同。Y 的匝數是 X 的兩倍，每匝周長相同，所以導線長度及電阻都是 X 的兩倍，電流只有 X 的一半。$\dfrac{B_Y}{B_X}=\dfrac{(2N)/(l/2)}{N/l}\times\dfrac12=4\times\dfrac12=2$。4 : 1 漏了電流減半；1 : 1 是以為 $B\propto N$ 而漏了長度；8 : 1 是把電流當作加倍。',
    r'In parallel both have the same voltage. Y has twice as many turns of the same circumference, so its wire length and resistance are twice those of X and its current is half. $\dfrac{B_Y}{B_X}=\dfrac{(2N)/(l/2)}{N/l}\times\dfrac12=4\times\dfrac12=2$. 4 : 1 ignores the halved current; 1 : 1 takes $B\propto N$ and ignores the lengths; 8 : 1 takes the current as doubled.'))

# C11
sl11 = 4.5e-3 / 3.0
N11 = sl11 * 0.40 / MU0
gC11 = grid_graph(8, 6, 0.5, 1.0, '$I$ / A', '$B$ / mT', lines=[((0, 0), (4.0, 6.0))], pts=[(1.0, 1.5), (2.0, 3.0), (3.0, 4.5), (4.0, 6.0)])
Q.append(mc(T, 2,
    r'下圖顯示一個長 0.40 m 的長螺線管內中央的磁場 $B$ 怎樣隨電流 $I$ 改變。螺線管約有多少匝？%s' % MUZ,
    r'The graph shows how the field $B$ at the centre inside a long solenoid 0.40 m long varies with the current $I$. About how many turns does the solenoid have? %s' % MUE,
    '%d' % round(N11), ['%d' % round(N11 / 0.4), '$%s$' % sci(N11 * 1e3), '%d' % round(N11 * 0.4)], 'D',
    r'斜率 $=\dfrac{6.0\times10^{-3}}{4.0}=1.5\times10^{-3}$ T A$^{-1}=\dfrac{\mu_0N}{l}$，$N=\dfrac{(1.5\times10^{-3})(0.40)}{4\pi\times10^{-7}}=%d$。%d 是每米匝數（漏乘長度）；$%s$ 是沒有把 mT 化為 T；%d 是多乘了一次長度。' % (round(N11), round(N11 / 0.4), sci(N11 * 1e3), round(N11 * 0.4)),
    r'Slope $=\dfrac{6.0\times10^{-3}}{4.0}=1.5\times10^{-3}$ T A$^{-1}=\dfrac{\mu_0N}{l}$, so $N=\dfrac{(1.5\times10^{-3})(0.40)}{4\pi\times10^{-7}}=%d$. %d is the number of turns per metre (length not multiplied); $%s$ does not convert mT to T; %d multiplies by the length once too often.' % (round(N11), round(N11 / 0.4), sci(N11 * 1e3), round(N11 * 0.4)),
    fig=gC11))

# C12
Q.append(mc(T, 1,
    r'圖示一個載電流的長螺線管。P 在螺線管內的中央，Q 在螺線管中部外面的近處，R 在螺線管的軸上、遠離螺線管一端。忽略地球磁場。哪一點的磁場最強？',
    r'The figure shows a long current-carrying solenoid. P is at the centre inside the solenoid, Q is just outside the middle of the solenoid, and R is on the axis far beyond one end. Neglect the Earth’s field. At which point is the field strongest?',
    'P', ['Q', 'R', ('三點的磁場一樣強', 'The field is equally strong at all three points.')], 'A',
    r'長螺線管內的磁場強而均勻，磁場線最密；管外中部附近的磁場很弱；遠離螺線管一端，磁場更弱。所以 P 點的磁場最強。',
    r'Inside a long solenoid the field is strong and uniform, with the densest field lines; just outside near the middle the field is very weak; far beyond an end it is weaker still. So the field is strongest at P.',
    fig=solenoid(6, True, ('', ''), pts=[(1.8, 0, 'P'), (1.8, 1.3, 'Q'), (5.1, 0, 'R')])))

# C13
Q.append(mc(T, 2,
    r'由一個長螺線管的 X 端觀看，線圈中的電流沿逆時針方向，Y 是螺線管的另一端。下列哪一項是正確的？',
    r'Seen from end X of a long solenoid, the current in the coil flows anticlockwise; Y is the other end. Which of the following is correct?',
    ('X 端是 N 極；管內磁場由 Y 指向 X', 'X is an N-pole; the field inside points from Y to X.'),
    [('X 端是 N 極；管內磁場由 X 指向 Y', 'X is an N-pole; the field inside points from X to Y.'),
     ('X 端是 S 極；管內磁場由 X 指向 Y', 'X is an S-pole; the field inside points from X to Y.'),
     ('X 端是 S 極；管內磁場由 Y 指向 X', 'X is an S-pole; the field inside points from Y to X.')], 'B',
    r'由一端看電流沿逆時針方向，該端是 N 極，所以 X 是 N 極。管內磁場由 S 極指向 N 極，即由 Y 指向 X（磁場線由 X 端穿出）。',
    r'An end at which the current is seen to flow anticlockwise is an N-pole, so X is an N-pole. Inside the solenoid the field points from the S-pole to the N-pole, i.e. from Y to X (the field lines leave through end X).'))

# C14
Q.append(mc(T, 2,
    r'一個長螺線管內的磁場為 $B$。另一個長螺線管的匝數、長度及電流都與它相同，但直徑是它的兩倍。第二個螺線管內的磁場是多少？',
    r'The field inside a long solenoid is $B$. Another long solenoid has the same number of turns, length and current, but twice the diameter. What is the field inside the second solenoid?',
    '$B$', ['$2B$', '$\\dfrac{B}{4}$', '$\\dfrac{B}{2}$'], 'C',
    r'$B=\dfrac{\mu_0NI}{l}$ 與直徑無關，所以磁場仍是 $B$。其他選項是誤以為磁場與直徑或截面積有關。',
    r'$B=\dfrac{\mu_0NI}{l}$ does not depend on the diameter, so the field is still $B$. The other options wrongly assume the field depends on the diameter or the cross-sectional area.'))

# C15
Q.append(mc(T, 3,
    r'一個長螺線管用一段漆包線在一條膠管上緊密地繞成一層，接到一個電池。把同一段漆包線拆下，改在一條直徑為原來兩倍的膠管上緊密地繞成一層，再接到同一個電池。兩者都可當作長螺線管。與原來比較，新螺線管內的磁場',
    r'A long solenoid is made by winding a piece of enamelled wire closely in one layer on a plastic tube, and is connected to a battery. The same piece of wire is unwound and wound closely in one layer on a tube of twice the diameter, then connected to the same battery. Both can be treated as long solenoids. Compared with the original, the field inside the new solenoid',
    ('不變', 'is unchanged.'), [('變為一半', 'is halved.'), ('變為四分之一', 'is quartered.'), ('加倍', 'is doubled.')], 'A',
    r'導線相同，電阻相同，電流不變。周長加倍，匝數 $N$ 減半；緊密繞成一層，螺線管長度 $l$ 也減半，所以 $n=\dfrac Nl$ 不變（每單位長度的匝數只取決於線徑）。$B=\mu_0nI$ 不變。只考慮匝數減半會誤選「一半」。',
    r'The wire is the same, so the resistance and current are unchanged. Doubling the circumference halves the number of turns $N$; since the wire is closely wound in one layer, the length $l$ also halves, so $n=\dfrac Nl$ is unchanged (the turns per unit length depend only on the wire diameter). $B=\mu_0nI$ is unchanged. Considering only the halved number of turns leads to ‘halved’.'))

# C16
I16 = 6.0 / 12
B16 = MU0 * 1200 * I16 / 0.15
Q.append(mc(T, 2,
    r'一個電磁鐵的線圈標有「12 V, 6.0 W」，有 1200 匝，長 0.15 m，正常運作。假設把鐵芯移去，線圈可當作長螺線管。線圈內中央的磁場是多少？%s' % MUZ,
    r'The coil of an electromagnet is rated ‘12 V, 6.0 W’, has 1200 turns and is 0.15 m long. It operates normally. Assume the core is removed and the coil can be treated as a long solenoid. What is the field at the centre inside the coil? %s' % MUE,
    u(B16 * 1e3, 'mT'), [u(MU0 * 1200 * 2 / 0.15 * 1e3, 'mT'), u(MU0 * 1200 * I16 * 1e3, 'mT'), u(MU0 * 1200 * 72 / 0.15 * 1e3, 'mT')], 'B',
    r'$I=\dfrac PV=\dfrac{6.0}{12}=0.50$ A。$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(1200)(0.50)}{0.15}=%s$ mT。用 $I=\dfrac VP=2.0$ A 得 %s mT；漏除長度得 %s mT；用 $I=PV$ 得 %s mT。' % (sf(B16 * 1e3), sf(MU0 * 1200 * 2 / 0.15 * 1e3), sf(MU0 * 600 * 1e3), sf(MU0 * 1200 * 72 / 0.15 * 1e3)),
    r'$I=\dfrac PV=\dfrac{6.0}{12}=0.50$ A. $B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(1200)(0.50)}{0.15}=%s$ mT. Using $I=\dfrac VP=2.0$ A gives %s mT; not dividing by the length gives %s mT; using $I=PV$ gives %s mT.' % (sf(B16 * 1e3), sf(MU0 * 1200 * 2 / 0.15 * 1e3), sf(MU0 * 600 * 1e3), sf(MU0 * 1200 * 72 / 0.15 * 1e3))))

# C17
BE = 4.0e-5
I17c = BE / (MU0 * 200)
Q.append(mc(T, 3,
    r'一個長螺線管的軸沿東西方向水平放置，每米有 200 匝。一個小指南針放在螺線管內的中央。地球磁場的水平分量為 $4.0\times10^{-5}$ T，指向北；其他磁場可略去不計。接通電流後，指南針的磁針由指北轉過 $45^\circ$。螺線管中的電流是多少？%s' % MUZ,
    r'A long solenoid with 200 turns per metre is placed horizontally with its axis along the east–west direction. A small compass is placed at the centre inside the solenoid. The horizontal component of the Earth’s field is $4.0\times10^{-5}$ T, pointing north; other fields are negligible. When the current is switched on, the compass needle turns through $45^\circ$ from north. What is the current in the solenoid? %s' % MUE,
    u(I17c, 'A'), [u(I17c * math.sqrt(2), 'A'), u(I17c / math.sqrt(2), 'A'), u(I17c * 2 * math.pi, 'A')], 'D',
    r'螺線管的磁場沿東西方向，與地球磁場垂直。磁針沿合磁場方向，$\tan45^\circ=\dfrac{B_s}{B_E}$，所以 $B_s=B_E=4.0\times10^{-5}$ T。$I=\dfrac{B_s}{\mu_0n}=\dfrac{4.0\times10^{-5}}{(4\pi\times10^{-7})(200)}=%s$ A。%s A 是誤把 $B_s$ 當作合磁場 $\sqrt2B_E$；%s A 是用 $B_s=B_E\cos45^\circ$；%s A 是多乘 $2\pi$。' % (sf(I17c), sf(I17c * math.sqrt(2)), sf(I17c / math.sqrt(2)), sf(I17c * 2 * math.pi)),
    r'The solenoid’s field is east–west, perpendicular to the Earth’s field. The needle lies along the resultant field, so $\tan45^\circ=\dfrac{B_s}{B_E}$ and $B_s=B_E=4.0\times10^{-5}$ T. $I=\dfrac{B_s}{\mu_0n}=\dfrac{4.0\times10^{-5}}{(4\pi\times10^{-7})(200)}=%s$ A. %s A wrongly takes $B_s$ as the resultant $\sqrt2B_E$; %s A uses $B_s=B_E\cos45^\circ$; %s A multiplies by an extra $2\pi$.' % (sf(I17c), sf(I17c * math.sqrt(2)), sf(I17c / math.sqrt(2)), sf(I17c * 2 * math.pi))))

# =====================================================================
# 影響磁場的因素：SQ（20）
# =====================================================================
T = 'factors'

# FS1 (d1)
B_p = K * 8.0 / 0.020
Q.append(sq(T, 1,
    r'圖中的長直導線垂直於紙面，載有 8.0 A 出紙的穩定電流。P 和 Q 在紙面上，分別與導線相距 2.0 cm 和 4.0 cm。%s' % MUZ,
    r'In the figure, a long straight wire perpendicular to the paper carries a steady current of 8.0 A out of the paper. P and Q lie on the paper at distances of 2.0 cm and 4.0 cm from the wire respectively. %s' % MUE,
    [P(2, 3, r'計算電流在 P 點所產生的磁場。', r'Calculate the magnetic field produced by the current at P.',
       r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{(4\pi\times10^{-7})(8.0)}{2\pi(0.020)}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B_p),
       r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{(4\pi\times10^{-7})(8.0)}{2\pi(0.020)}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B_p), '1M+1A'),
     P(1, 2, r'不用公式重新計算，寫出電流在 Q 點所產生的磁場的大小，並說明理由。', r'Without recalculating from the formula, write down the magnitude of the field produced at Q, and give a reason.',
       r'$B\propto\dfrac1r$，Q 的距離是 P 的兩倍，磁場為 P 的一半：$%s$ T \quad 1A' % sci(B_p / 2),
       r'$B\propto\dfrac1r$; Q is twice as far as P, so the field is half that at P: $%s$ T \quad 1A' % sci(B_p / 2), '1A'),
     P(1, 2, r'若導線中的電流反向而大小不變，P 點的磁場會有甚麼改變？', r'If the current in the wire is reversed with the same magnitude, how does the field at P change?',
       r'大小不變，方向相反。 \quad 1A', r'The magnitude is unchanged but the direction is reversed. \quad 1A', '1A')],
    **figs(wire_PQ, '2.0 cm', '4.0 cm')))

# FS2 (d1)
B2s = MU0 * 600 * 1.5 / 0.30
Q.append(sq(T, 1,
    r'一個長 0.30 m 的長螺線管有 600 匝，載有 1.5 A 的穩定電流。%s' % MUZ,
    r'A long solenoid 0.30 m long has 600 turns and carries a steady current of 1.5 A. %s' % MUE,
    [P(2, 3, r'計算管內中央的磁場。', r'Calculate the magnetic field at the centre inside the solenoid.',
       r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(600)(1.5)}{0.30}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B2s),
       r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(600)(1.5)}{0.30}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B2s), '1M+1A'),
     P(1, 2, r'若電流減至 0.50 A，管內中央的磁場變為多少？', r'If the current is reduced to 0.50 A, what does the field at the centre become?',
       r'$B\propto I$：$%s\times\dfrac{0.50}{1.5}=%s$ T \quad 1A' % (sci(B2s), sci(B2s / 3)),
       r'$B\propto I$: $%s\times\dfrac{0.50}{1.5}=%s$ T \quad 1A' % (sci(B2s), sci(B2s / 3)), '1A'),
     P(1, 2, r'若電流保持 1.5 A，但把螺線管拉長至 0.60 m（匝數不變），管內中央的磁場變為多少？', r'If the current stays at 1.5 A but the solenoid is stretched to 0.60 m (same number of turns), what does the field at the centre become?',
       r'$B\propto\dfrac1l$：$\dfrac{%s}{2}=%s$ T \quad 1A' % (sci(B2s), sci(B2s / 2)),
       r'$B\propto\dfrac1l$: $\dfrac{%s}{2}=%s$ T \quad 1A' % (sci(B2s), sci(B2s / 2)), '1A')]))

# FS3 (d1)
tab3 = table([('$I$ / A', ['1.0', '2.0', '3.0', '4.0', '5.0']), ('$B$ / %s' % UT, ['5.0', '10.0', '15.0', '20.0', '25.0'])], hw=1.8, cw=1.2)
Q.append(sq(T, 1,
    r'P 是一條長直導線旁的一個固定點。下表顯示導線中不同的電流 $I$ 在 P 點所產生的磁場 $B$。',
    r'P is a fixed point beside a long straight wire. The table shows the field $B$ produced at P by different currents $I$ in the wire.',
    [P(2, 3, r'寫出 $B$ 與 $I$ 的關係，並用表中數據說明。', r'State the relationship between $B$ and $I$, and use the data in the table to support your answer.',
       r'$B$ 與 $I$ 成正比。 \quad 1A\\ 每組數據的 $\dfrac BI$ 都等於 5.0 %s A$^{-1}$（或 $I$ 加倍時 $B$ 也加倍）。 \quad 1' % UT,
       r'$B$ is directly proportional to $I$. \quad 1A\\ $\dfrac BI$ equals 5.0 %s A$^{-1}$ for every set of data (or $B$ doubles when $I$ doubles). \quad 1' % UT, '1A+1'),
     P(1, 2, r'預測電流為 7.0 A 時 P 點的磁場。', r'Predict the field at P when the current is 7.0 A.',
       r'$B=5.0\times7.0=35$ %s \quad 1A' % UT, r'$B=5.0\times7.0=35$ %s \quad 1A' % UT, '1A'),
     P(1, 2, r'描述 $B$ 對 $I$ 線圖的形狀。', r'Describe the shape of the graph of $B$ against $I$.',
       r'一條通過原點的直線。 \quad 1A', r'A straight line passing through the origin. \quad 1A', '1A')],
    fig=tab3))

# FS4 (d2)
rs4 = [1.5, 2.0, 3.0, 5.0, 6.0]
I4 = 9.0
Bs4 = [K * I4 / (r / 100) * 1e6 for r in rs4]
tab4 = table([('$r$ / cm', ['%.1f' % r for r in rs4]), ('$B$ / %s' % UT, ['%.0f' % b for b in Bs4])], hw=1.8, cw=1.2)
Q.append(sq(T, 2,
    r'下表顯示一條載有穩定電流的長直導線在不同距離 $r$（由導線中心量起）處所產生的磁場 $B$。%s' % MUZ,
    r'The table shows the field $B$ produced by a steady current in a long straight wire at different distances $r$ (measured from the centre of the wire). %s' % MUE,
    [P(2, 3, r'計算每組數據的 $Br$，並由此說明 $B$ 與 $r$ 的關係。', r'Calculate $Br$ for each set of data, and hence state the relationship between $B$ and $r$.',
       r'$Br=180$ %s cm（每組都相同） \quad 1A\\ $Br$ 是常數，所以 $B$ 與 $r$ 成反比。 \quad 1' % UT,
       r'$Br=180$ %s cm (the same for every set) \quad 1A\\ $Br$ is constant, so $B$ is inversely proportional to $r$. \quad 1' % UT, '1A+1'),
     P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
       r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.020)(90\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(I4, 2),
       r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.020)(90\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(I4, 2), '1M+1A'),
     P(1, 2, r'若要得到一條直線圖，應以 $B$ 對甚麼量作圖？描述該直線。', r'To obtain a straight-line graph, $B$ should be plotted against what quantity? Describe the line.',
       r'$B$ 對 $\dfrac1r$ 作圖，得一條通過原點的直線。 \quad 1A', r'Plot $B$ against $\dfrac1r$; it is a straight line through the origin. \quad 1A', '1A')],
    fig=tab4))

# FS5 (d2)
I5 = 12.0
sl5 = K * I5
xs5 = [20, 40, 60, 80, 100]
g5 = grid_graph(10, 6, 10, 0.04, '$\\dfrac{1}{r}$ / m$^{-1}$', '$B$ / mT', pts=[(x, sl5 * x * 1e3) for x in xs5], lines=[((0, 0), (100, sl5 * 100 * 1e3))], xfmt='%.0f', yfmt='%.2f', xstep=2)
Q.append(sq(T, 2,
    r'一條長直導線中的穩定電流在不同距離 $r$ 處產生磁場 $B$。下圖顯示 $B$ 對 $\dfrac1r$ 的線圖。%s' % MUZ,
    r'A steady current in a long straight wire produces a field $B$ at different distances $r$ from the wire. The graph shows $B$ against $\dfrac1r$. %s' % MUE,
    [P(1, 2, r'為甚麼以 $B$ 對 $\dfrac1r$ 作圖，比以 $B$ 對 $r$ 作圖更好？', r'Why is it better to plot $B$ against $\dfrac1r$ than $B$ against $r$?',
       r'$B\propto\dfrac1r$，以 $B$ 對 $\dfrac1r$ 作圖會得到直線，較易驗證關係及求斜率（$B$ 對 $r$ 是曲線）。 \quad 1',
       r'$B\propto\dfrac1r$, so plotting $B$ against $\dfrac1r$ gives a straight line, which makes it easier to verify the relationship and find the slope ($B$ against $r$ is a curve). \quad 1', '1'),
     P(3, 4, r'由線圖求斜率，並由此求導線中的電流。', r'Find the slope of the graph and hence the current in the wire.',
       r'斜率 $=\dfrac{%s\times10^{-3}}{100}=%s$ T m \quad 1A\\ 斜率 $=\dfrac{\mu_0I}{2\pi}$ \quad 1M\\ $I=\dfrac{2\pi(%s)}{4\pi\times10^{-7}}=%s$ A \quad 1A' % (sf(sl5 * 100 * 1e3, 2), sci(sl5, 2), sci(sl5, 2), sf(I5, 2)),
       r'Slope $=\dfrac{%s\times10^{-3}}{100}=%s$ T m \quad 1A\\ Slope $=\dfrac{\mu_0I}{2\pi}$ \quad 1M\\ $I=\dfrac{2\pi(%s)}{4\pi\times10^{-7}}=%s$ A \quad 1A' % (sf(sl5 * 100 * 1e3, 2), sci(sl5, 2), sci(sl5, 2), sf(I5, 2)), '1A+1M+1A'),
     P(1, 2, r'若電流減半，描述新的線圖。', r'If the current is halved, describe the new graph.',
       r'仍是通過原點的直線，斜率減半。 \quad 1A', r'Still a straight line through the origin, with half the slope. \quad 1A', '1A')],
    fig=g5))

# FS6 (d2)
sl6 = 1.8e-3
n6 = sl6 / MU0
N6 = n6 * 0.25
g6 = grid_graph(6, 6, 0.5, 1.0, '$I$ / A', '$B$ / mT', pts=[(0.5 * i, 0.9 * i) for i in range(1, 7)], lines=[((0, 0), (3.0, 5.4))])
Q.append(sq(T, 2,
    r'下圖顯示一個長 0.25 m 的長螺線管內中央的磁場 $B$ 怎樣隨電流 $I$ 改變。%s' % MUZ,
    r'The graph shows how the field $B$ at the centre inside a long solenoid 0.25 m long varies with the current $I$. %s' % MUE,
    [P(2, 3, r'求線圖的斜率（以 T A$^{-1}$ 為單位）。', r'Find the slope of the graph (in T A$^{-1}$).',
       r'斜率 $=\dfrac{5.4\times10^{-3}}{3.0}$ \quad 1M\\ $=1.8\times10^{-3}$ T A$^{-1}$ \quad 1A',
       r'Slope $=\dfrac{5.4\times10^{-3}}{3.0}$ \quad 1M\\ $=1.8\times10^{-3}$ T A$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'由此求螺線管每米的匝數及總匝數。', r'Hence find the number of turns per metre and the total number of turns of the solenoid.',
       r'$n=\dfrac{\text{斜率}}{\mu_0}=\dfrac{1.8\times10^{-3}}{4\pi\times10^{-7}}=%d$ m$^{-1}$ \quad 1A\\ $N=nl=%d\times0.25\approx%d$ \quad 1A' % (round(n6), round(n6), round(N6)),
       r'$n=\dfrac{\text{slope}}{\mu_0}=\dfrac{1.8\times10^{-3}}{4\pi\times10^{-7}}=%d$ m$^{-1}$ \quad 1A\\ $N=nl=%d\times0.25\approx%d$ \quad 1A' % (round(n6), round(n6), round(N6)), '1A+1A'),
     P(1, 2, r'把這個螺線管拉長至 0.50 m（匝數不變）再重做實驗。新線圖的斜率是多少？', r'The solenoid is stretched to 0.50 m (same number of turns) and the experiment is repeated. What is the slope of the new graph?',
       r'$n$ 減半，斜率減半：$9.0\times10^{-4}$ T A$^{-1}$ \quad 1A', r'$n$ is halved, so the slope halves: $9.0\times10^{-4}$ T A$^{-1}$ \quad 1A', '1A')],
    fig=g6))

# FS7 (d2)
B7 = K * 900 / 12
Imax7 = 10e-6 * 12 / K
Q.append(sq(T, 2,
    r'一條直流架空電纜水平懸掛在地面上方 12 m，載有 900 A 的穩定電流。把電纜當作長直導線。%s' % MUZ,
    r'A d.c. overhead cable hangs horizontally 12 m above the ground and carries a steady current of 900 A. Treat the cable as a long straight wire. %s' % MUE,
    [P(2, 3, r'計算電流在電纜正下方地面上所產生的磁場。', r'Calculate the field produced by the current on the ground directly below the cable.',
       r'$B=\dfrac{(4\pi\times10^{-7})(900)}{2\pi(12)}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B7, 2),
       r'$B=\dfrac{(4\pi\times10^{-7})(900)}{2\pi(12)}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B7, 2), '1M+1A'),
     P(2, 3, r'若要令該處由電流產生的磁場不超過 10 %s，電纜中的電流最大可以是多少？' % UT, r'If the field due to the current there must not exceed 10 %s, what is the maximum current in the cable?' % UT,
       r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(12)(10\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(Imax7),
       r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(12)(10\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(Imax7), '1M+1A'),
     P(2, 3, r'有人說：「把電纜升高至地面上方 24 m，電流不變，地面上的磁場會減至原來的四分之一。」這說法是否正確？解釋你的答案。', r'Someone says, ‘If the cable is raised to 24 m above the ground with the same current, the field on the ground will fall to one quarter.’ Is this correct? Explain your answer.',
       r'不正確。 \quad 1A\\ $B\propto\dfrac1r$（不是平方反比），距離加倍，磁場只減至一半。 \quad 1',
       r'Incorrect. \quad 1A\\ $B\propto\dfrac1r$ (not an inverse-square law), so doubling the distance only halves the field. \quad 1', '1A+1')]))

# FS8 (d3)
IX, IY = 6.0 / 2.0, 6.0 / 3.0
BX8, BY8 = MU0 * 400 / 0.20 * IX, MU0 * 600 / 0.40 * IY
Is8 = 6.0 / 5.0
Q.append(sq(T, 3,
    r'長螺線管 X 有 400 匝，長 0.20 m，電阻為 2.0 $\Omega$；長螺線管 Y 有 600 匝，長 0.40 m，電阻為 3.0 $\Omega$。兩者並聯接到一個電動勢為 6.0 V、內阻可略的電池。連接導線的電阻可略去不計。%s' % MUZ,
    r'Long solenoid X has 400 turns, a length of 0.20 m and a resistance of 2.0 $\Omega$; long solenoid Y has 600 turns, a length of 0.40 m and a resistance of 3.0 $\Omega$. They are connected in parallel to a battery of e.m.f. 6.0 V and negligible internal resistance. The resistance of the connecting wires is negligible. %s' % MUE,
    [P(2, 3, r'求通過 X 和 Y 的電流。', r'Find the currents through X and Y.',
       r'並聯，兩者電壓都是 6.0 V \quad 1M\\ $I_X=\dfrac{6.0}{2.0}=3.0$ A，$I_Y=\dfrac{6.0}{3.0}=2.0$ A \quad 1A',
       r'In parallel, each has a voltage of 6.0 V \quad 1M\\ $I_X=\dfrac{6.0}{2.0}=3.0$ A, $I_Y=\dfrac{6.0}{3.0}=2.0$ A \quad 1A', '1M+1A'),
     P(2, 3, r'計算 X 內和 Y 內的磁場。', r'Calculate the fields inside X and inside Y.',
       r'$B_X=(4\pi\times10^{-7})\left(\dfrac{400}{0.20}\right)(3.0)=%s$ T \quad 1A\\ $B_Y=(4\pi\times10^{-7})\left(\dfrac{600}{0.40}\right)(2.0)=%s$ T \quad 1A' % (sci(BX8), sci(BY8)),
       r'$B_X=(4\pi\times10^{-7})\left(\dfrac{400}{0.20}\right)(3.0)=%s$ T \quad 1A\\ $B_Y=(4\pi\times10^{-7})\left(\dfrac{600}{0.40}\right)(2.0)=%s$ T \quad 1A' % (sci(BX8), sci(BY8)), '1A+1A'),
     P(2, 3, r'現把 X 和 Y 改為串聯，接到同一個電池。求 Y 內的磁場與 X 內的磁場之比。', r'X and Y are now connected in series to the same battery. Find the ratio of the field inside Y to the field inside X.',
       r'串聯時電流相同（$\dfrac{6.0}{5.0}=1.2$ A），$B\propto n$ \quad 1M\\ $\dfrac{B_Y}{B_X}=\dfrac{1500}{2000}=0.75$ \quad 1A',
       r'In series the current is the same ($\dfrac{6.0}{5.0}=1.2$ A), so $B\propto n$ \quad 1M\\ $\dfrac{B_Y}{B_X}=\dfrac{1500}{2000}=0.75$ \quad 1A', '1M+1A')]))

# FS9 (d2)
I9 = 2 * math.pi * 0.03 * 48e-6 / MU0
Q.append(sq(T, 2,
    r'一條載有穩定電流的長直導線在距離它 3.0 cm 的 P 點所產生的磁場為 48 %s。%s' % (UT, MUZ),
    r'A steady current in a long straight wire produces a field of 48 %s at point P, 3.0 cm from the wire. %s' % (UT, MUE),
    [P(2, 3, r'電流不變，求在距離導線 6.0 cm 及 1.5 cm 處由電流產生的磁場。', r'With the current unchanged, find the fields due to the current at 6.0 cm and at 1.5 cm from the wire.',
       r'6.0 cm：$48\times\dfrac{3.0}{6.0}=24$ %s \quad 1A\\ 1.5 cm：$48\times\dfrac{3.0}{1.5}=96$ %s \quad 1A' % (UT, UT),
       r'6.0 cm: $48\times\dfrac{3.0}{6.0}=24$ %s \quad 1A\\ 1.5 cm: $48\times\dfrac{3.0}{1.5}=96$ %s \quad 1A' % (UT, UT), '1A+1A'),
     P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
       r'$I=\dfrac{2\pi(0.030)(48\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(I9, 2),
       r'$I=\dfrac{2\pi(0.030)(48\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(I9, 2), '1M+1A'),
     P(1, 2, r'導線中的電流要增至多少，距離導線 6.0 cm 處的磁場才會是 48 %s？' % UT, r'To what value must the current be increased for the field at 6.0 cm from the wire to be 48 %s?' % UT,
       r'距離加倍，電流也要加倍：$%s$ A \quad 1A' % sf(2 * I9, 3), r'The distance is doubled, so the current must be doubled: $%s$ A \quad 1A' % sf(2 * I9, 3), '1A')]))

# FS10 (d1)
Q.append(sq(T, 1,
    r'一名學生想增強一個長螺線管內中央的磁場。',
    r'A student wants to strengthen the magnetic field at the centre inside a long solenoid.',
    [P(2, 3, r'寫出兩個可以增強該磁場的方法（不加鐵芯）。', r'State two ways of strengthening the field (without adding an iron core).',
       r'任何兩項：增大電流；長度不變而增加匝數（增加每單位長度的匝數）；匝數不變而把螺線管壓短。 \quad 1+1',
       r'Any two: increase the current; increase the number of turns with the same length (more turns per unit length); compress the solenoid to a shorter length with the same number of turns. \quad 1+1', '1+1'),
     P(1, 2, r'該學生把螺線管換成一個匝數、長度及電流都相同，但直徑較大的螺線管。管內中央的磁場會怎樣？', r'The student replaces the solenoid with one of the same number of turns, length and current, but a larger diameter. What happens to the field at the centre inside?',
       r'不變（$B=\mu_0nI$ 與直徑無關）。 \quad 1A', r'It is unchanged ($B=\mu_0nI$ does not depend on the diameter). \quad 1A', '1A')]))

# FS11 (d3)
N11s, I11s = 80, 2.0
ls11 = [0.40, 0.50, 0.80, 1.00]
Bs11 = [MU0 * N11s * I11s / l * 1e3 for l in ls11]
tab11 = table([('$l$ / m', ['%.2f' % l for l in ls11]), ('$B$ / mT', [sf(b) for b in Bs11])], hw=1.8, cw=1.3)
B11p = MU0 * N11s * I11s / 0.64 * 1e3


def slinky(L):
    t = {'zh': ('彈簧圈',), 'en': ('slinky',)}[L]
    b = PIC + sol_body(0, 10, True, 0.6, 0.55, leads=True, lead_len=0.5)
    b += r'\fill[gray!60] (5.5,-0.75) rectangle (5.7,0.75) (-0.2,-0.75) rectangle (0,0.75);'
    b += r'\node[above] at (2.75,0.7) {%s};' % t[0]
    b += dimh(0, 5.5, -1.6, '$l$')
    return b + END


Q.append(sq(T, 2,
    r'一條有 %d 匝的長彈簧圈（slinky）水平拉開，兩端固定在兩個絕緣支架上，接到直流電源，使它載有 2.0 A 的穩定電流。學生改變彈簧圈的長度 $l$（電流保持不變），管內中央的磁場 $B$ 隨之改變。（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$；彈簧圈可當作長螺線管。）' % N11s,
    r'A long slinky spring with %d turns is stretched horizontally with its ends fixed to two insulating stands, and is connected to a d.c. supply so that it carries a steady current of 2.0 A. The student varies the length $l$ of the slinky (current kept constant), and the field $B$ at the centre inside changes. ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$; the slinky can be treated as a long solenoid.)' % N11s,
    [P(2, 3, r'結果如下表。用表中數據說明 $B$ 與 $l$ 成反比。', r'The results are shown in the table. Use the data to show that $B$ is inversely proportional to $l$.',
       r'計算 $Bl$：$%s$、$%s$、$%s$、$%s$ mT m \quad 1A\\ $Bl$ 大致是常數，所以 $B\propto\dfrac1l$。 \quad 1' % tuple(sf(b * l) for b, l in zip(Bs11, ls11)),
       r'Calculate $Bl$: $%s$, $%s$, $%s$, $%s$ mT m \quad 1A\\ $Bl$ is roughly constant, so $B\propto\dfrac1l$. \quad 1' % tuple(sf(b * l) for b, l in zip(Bs11, ls11)), '1A+1',
       fig=tab11),
     P(2, 3, r'由此驗證彈簧圈的匝數是 %d。' % N11s, r'Hence verify that the slinky has %d turns.' % N11s,
       r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{%s\times10^{-3}}{(4\pi\times10^{-7})(2.0)}$ \quad 1M\\ $=%s\approx%d$ \quad 1A' % (sf(Bs11[0] * ls11[0]), sf(Bs11[0] * ls11[0] * 1e-3 / (MU0 * 2.0), 3), N11s),
       r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{%s\times10^{-3}}{(4\pi\times10^{-7})(2.0)}$ \quad 1M\\ $=%s\approx%d$ \quad 1A' % (sf(Bs11[0] * ls11[0]), sf(Bs11[0] * ls11[0] * 1e-3 / (MU0 * 2.0), 3), N11s), '1M+1A'),
     P(1, 2, r'預測 $l=0.64$ m 時管內中央的磁場。', r'Predict the field at the centre when $l=0.64$ m.',
       r'$B=\dfrac{%s}{0.64}=%s$ mT \quad 1A' % (sf(Bs11[0] * ls11[0]), sf(B11p)), r'$B=\dfrac{%s}{0.64}=%s$ mT \quad 1A' % (sf(Bs11[0] * ls11[0]), sf(B11p)), '1A')],
    **figs(slinky)))

# FS12 (d3)
I12 = 2 * math.pi * 0.05 * 4.0e-5 / MU0
th12 = math.degrees(math.atan(2))
Q.append(sq(T, 3,
    r'一條豎直的長直導線穿過一塊水平卡紙，載有向上的電流。一個小指南針放在卡紙上導線正北方 5.0 cm 處（俯視圖如下）。地球磁場的水平分量為 $4.0\times10^{-5}$ T，指向北；其他磁場可略去不計。接通電流前，指南針指向北。%s' % MUZ,
    r'A vertical long straight wire passes through a horizontal card and carries an upward current. A small compass is placed on the card 5.0 cm due north of the wire (top view below). The horizontal component of the Earth’s field is $4.0\times10^{-5}$ T, pointing north; other fields are negligible. Before the current is switched on, the compass points north. %s' % MUE,
    [P(1, 2, r'接通電流後，電流在指南針處所產生的磁場指向哪方？', r'When the current is switched on, in which direction does the field due to the current point at the compass?',
       r'指向西。 \quad 1A', r'West. \quad 1A', '1A'),
     P(2, 3, r'電流要多大，指南針才會由北偏轉 $45^\circ$？', r'What current is needed for the compass to deflect $45^\circ$ from north?',
       r'$45^\circ$：電流的磁場 $=$ 地球磁場 $=4.0\times10^{-5}$ T \quad 1M\\ $I=\dfrac{2\pi(0.050)(4.0\times10^{-5})}{4\pi\times10^{-7}}=%s$ A \quad 1A' % sf(I12, 2),
       r'At $45^\circ$: field due to current $=$ Earth’s field $=4.0\times10^{-5}$ T \quad 1M\\ $I=\dfrac{2\pi(0.050)(4.0\times10^{-5})}{4\pi\times10^{-7}}=%s$ A \quad 1A' % sf(I12, 2), '1M+1A'),
     P(2, 3, r'若電流增至 (b) 的兩倍，指南針由北偏轉多少度？', r'If the current is increased to twice the value in (b), through what angle from north does the compass deflect?',
       r'電流的磁場加倍，為 $8.0\times10^{-5}$ T；$\tan\theta=\dfrac{8.0\times10^{-5}}{4.0\times10^{-5}}=2$ \quad 1M\\ $\theta=%s^\circ$（北偏西） \quad 1A' % sf(th12),
       r'The field due to the current doubles to $8.0\times10^{-5}$ T; $\tan\theta=\dfrac{8.0\times10^{-5}}{4.0\times10^{-5}}=2$ \quad 1M\\ $\theta=%s^\circ$ (west of north) \quad 1A' % sf(th12), '1M+1A')],
    **figs(compass_fig)))

# FS13 (d2)
B13 = MU0 * 200 / 0.10 * 1.0
B13Q = MU0 * 400 / 0.40 * 1.0
B13R = MU0 * 300 / 0.15 * 2.0
I13S = B13 / (MU0 * 150 / 0.05)
tab13 = table([({'zh': '螺線管', 'en': 'Solenoid'}[L], ['P', 'Q', 'R', 'S']) for L in ['zh']] +
              [('匝數', ['200', '400', '300', '150']), ('長度 / m', ['0.10', '0.40', '0.15', '0.05']), ('電流 / A', ['1.0', '1.0', '2.0', '$I_S$'])], hw=2.2, cw=1.3)
tab13e = table([('Solenoid', ['P', 'Q', 'R', 'S']), ('Turns', ['200', '400', '300', '150']), ('Length / m', ['0.10', '0.40', '0.15', '0.05']), ('Current / A', ['1.0', '1.0', '2.0', '$I_S$'])], hw=2.2, cw=1.3)
Q.append(sq(T, 2,
    r'下表列出四個長螺線管的資料。螺線管 P 內的磁場為 $%s$ T。' % sci(B13),
    r'The table gives data for four long solenoids. The field inside solenoid P is $%s$ T.' % sci(B13),
    [P(1, 2, r'不用 $\mu_0$，用比例求 Q 內的磁場。', r'Without using $\mu_0$, use proportion to find the field inside Q.',
       r'$\dfrac{B_Q}{B_P}=\dfrac{400/0.40}{200/0.10}=0.5$，$B_Q=%s$ T \quad 1A' % sci(B13Q), r'$\dfrac{B_Q}{B_P}=\dfrac{400/0.40}{200/0.10}=0.5$, $B_Q=%s$ T \quad 1A' % sci(B13Q), '1A'),
     P(1, 2, r'用比例求 R 內的磁場。', r'Use proportion to find the field inside R.',
       r'$\dfrac{B_R}{B_P}=\dfrac{(300/0.15)(2.0)}{(200/0.10)(1.0)}=2$，$B_R=%s$ T \quad 1A' % sci(B13R), r'$\dfrac{B_R}{B_P}=\dfrac{(300/0.15)(2.0)}{(200/0.10)(1.0)}=2$, $B_R=%s$ T \quad 1A' % sci(B13R), '1A'),
     P(2, 3, r'S 內的磁場與 P 內的相同。求 $I_S$。', r'The field inside S is the same as that inside P. Find $I_S$.',
       r'$\dfrac{150}{0.05}I_S=\dfrac{200}{0.10}(1.0)$ \quad 1M\\ $I_S=%s$ A \quad 1A' % sf(I13S), r'$\dfrac{150}{0.05}I_S=\dfrac{200}{0.10}(1.0)$ \quad 1M\\ $I_S=%s$ A \quad 1A' % sf(I13S), '1M+1A')],
    fig_zh=tab13, fig_en=tab13e))

# FS14 (d2)
IX14, IY14 = 2.0, 5.0
curX14 = [(x, K * IX14 / (x / 100) * 1e6) for x in [1.0 + 0.1 * i for i in range(51)]]
curY14 = [(x, K * IY14 / (x / 100) * 1e6) for x in [1.25 + 0.095 * i for i in range(51)]]
g14 = grid_graph(6, 8, 1, 10, '$r$ / cm', '$B$ / %s' % UT, curves=[curX14, curY14], xfmt='%.0f', yfmt='%.0f',
                 labels=[(2.6, 47, 'Y'), (4.3, 4.5, 'X')])
assert abs(K * IX14 / 0.02 * 1e6 - 20) < 1e-9 and abs(K * IY14 / 0.02 * 1e6 - 50) < 1e-9 and abs(K * IY14 / 0.05 * 1e6 - 20) < 1e-9
Q.append(sq(T, 2,
    r'X 和 Y 是兩條載有穩定電流的長直導線。下圖顯示兩條導線的電流在不同距離 $r$ 處所產生的磁場 $B$。',
    r'X and Y are two long straight wires carrying steady currents. The graph shows the fields $B$ produced by the currents in the two wires at different distances $r$ from each wire.',
    [P(1, 2, r'由線圖讀出 $r=2.0$ cm 時 X 和 Y 的電流所產生的磁場。', r'Read from the graph the fields produced by the currents in X and Y at $r=2.0$ cm.',
       r'X：20 %s；Y：50 %s \quad 1A' % (UT, UT), r'X: 20 %s; Y: 50 %s \quad 1A' % (UT, UT), '1A'),
     P(1, 2, r'求 Y 中的電流與 X 中的電流之比。', r'Find the ratio of the current in Y to the current in X.',
       r'距離相同，$B\propto I$：$\dfrac{I_Y}{I_X}=\dfrac{50}{20}=2.5$ \quad 1A', r'At the same distance $B\propto I$: $\dfrac{I_Y}{I_X}=\dfrac{50}{20}=2.5$ \quad 1A', '1A'),
     P(2, 3, r'在距離 Y 多遠處，Y 的電流所產生的磁場與 X 的電流在 $r=2.0$ cm 處所產生的磁場相同？用計算說明，並與線圖比較。', r'At what distance from Y is the field due to the current in Y equal to that due to the current in X at $r=2.0$ cm? Show your calculation and compare with the graph.',
       r'$B\propto\dfrac1r$：$r=2.0\times\dfrac{50}{20}$ \quad 1M\\ $=5.0$ cm（線圖上 Y 的曲線在 $r=5.0$ cm 處為 20 %s，相符）\quad 1A' % UT,
       r'$B\propto\dfrac1r$: $r=2.0\times\dfrac{50}{20}$ \quad 1M\\ $=5.0$ cm (on the graph, Y’s curve gives 20 %s at $r=5.0$ cm, which agrees) \quad 1A' % UT, '1M+1A')],
    fig=g14))

# FS15 (d3)
BE15 = 4.0e-5
Is15 = [1.0, 2.0, 3.0, 4.0]
th15 = [math.degrees(math.atan(K * i / 0.020 / BE15)) for i in Is15]
tab15 = table([('$I$ / A', ['%.1f' % i for i in Is15]), ('$\\theta$ / $^\\circ$', [sf(x) for x in th15])], hw=1.8, cw=1.3)
r15 = K * 4.0 / BE15
th15p = math.degrees(math.atan(1.5))
Q.append(sq(T, 3,
    r'一條豎直的長直導線穿過一塊水平卡紙。一個小指南針放在卡紙上導線的正北方某處。接通電流前指南針指向北。導線載有向上的電流 $I$ 時，指南針由北偏轉角度 $\theta$，結果如下表。地球磁場的水平分量為 $4.0\times10^{-5}$ T，指向北；其他磁場可略去不計。%s' % MUZ,
    r'A vertical long straight wire passes through a horizontal card. A small compass is placed on the card at some point due north of the wire. Before the current is switched on, the compass points north. When the wire carries an upward current $I$, the compass deflects through an angle $\theta$ from north. The results are shown in the table. The horizontal component of the Earth’s field is $4.0\times10^{-5}$ T, pointing north; other fields are negligible. %s' % MUE,
    [P(2, 3, r'用表中數據說明電流在指南針處所產生的磁場與 $I$ 成正比。', r'Use the data in the table to show that the field produced by the current at the compass is directly proportional to $I$.',
       r'電流的磁場與地球磁場垂直，$\tan\theta=\dfrac{B}{B_E}$，所以 $B\propto\tan\theta$ \quad 1M\\ $\tan\theta=0.25$、0.50、0.75、1.0，$\dfrac{\tan\theta}{I}=0.25$ A$^{-1}$ 不變，所以 $B\propto I$ \quad 1',
       r'The field due to the current is perpendicular to the Earth’s field, so $\tan\theta=\dfrac{B}{B_E}$ and $B\propto\tan\theta$ \quad 1M\\ $\tan\theta=0.25$, 0.50, 0.75, 1.0; $\dfrac{\tan\theta}{I}=0.25$ A$^{-1}$ is constant, so $B\propto I$ \quad 1', '1M+1'),
     P(2, 3, r'用 $I=4.0$ A 的數據，求指南針與導線的距離。', r'Using the data for $I=4.0$ A, find the distance between the compass and the wire.',
       r'$\theta=45^\circ$，$B=B_E=4.0\times10^{-5}$ T \quad 1M\\ $r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(4.0)}{2\pi(4.0\times10^{-5})}=%s$ m \quad 1A' % sf(r15, 2),
       r'$\theta=45^\circ$, so $B=B_E=4.0\times10^{-5}$ T \quad 1M\\ $r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(4.0)}{2\pi(4.0\times10^{-5})}=%s$ m \quad 1A' % sf(r15, 2), '1M+1A'),
     P(1, 2, r'預測 $I=6.0$ A 時的偏轉角。', r'Predict the angle of deflection when $I=6.0$ A.',
       r'$\tan\theta=0.25\times6.0=1.5$，$\theta=%s^\circ$ \quad 1A' % sf(th15p), r'$\tan\theta=0.25\times6.0=1.5$, $\theta=%s^\circ$ \quad 1A' % sf(th15p), '1A')],
    fig=tab15))

# FS17 (d1)
B17 = MU0 * 1000 * 0.40 / 0.50
Q.append(sq(T, 1,
    r'一個長 0.50 m 的長螺線管有 1000 匝，載有 0.40 A 的電流。P 點在管內中央的軸上。%s' % MUZ,
    r'A long solenoid 0.50 m long has 1000 turns and carries a current of 0.40 A. Point P is on the axis at the centre inside the solenoid. %s' % MUE,
    [P(2, 3, r'計算 P 點的磁場。', r'Calculate the field at P.',
       r'$B=\dfrac{(4\pi\times10^{-7})(1000)(0.40)}{0.50}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B17), r'$B=\dfrac{(4\pi\times10^{-7})(1000)(0.40)}{0.50}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B17), '1M+1A'),
     P(2, 3, r'Q 點也在螺線管中部，但不在軸上，而是靠近管壁（仍在管內）。比較 Q 點與 P 點的磁場，並解釋你的答案。', r'Point Q is also near the middle of the solenoid, but off the axis, close to the wall (still inside). Compare the field at Q with that at P, and explain your answer.',
       r'兩者大致相同。 \quad 1A\\ 長螺線管內的磁場大致均勻（磁場線平行而等距）。 \quad 1',
       r'They are about the same. \quad 1A\\ The field inside a long solenoid is roughly uniform (field lines parallel and evenly spaced). \quad 1', '1A+1')]))

# FS18 (d2)
B18 = K * 250 / 0.50
r18 = K * 250 / 5.0e-5
Q.append(sq(T, 2,
    r'一部電動車快速充電器的直流電纜可當作長直導線，充電時載有 250 A 的穩定電流。%s' % MUZ,
    r'The d.c. cable of a fast charger for an electric car can be treated as a long straight wire. It carries a steady current of 250 A during charging. %s' % MUE,
    [P(2, 3, r'計算電流在距離電纜 0.50 m 處所產生的磁場。', r'Calculate the field produced by the current at 0.50 m from the cable.',
       r'$B=\dfrac{(4\pi\times10^{-7})(250)}{2\pi(0.50)}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B18, 2), r'$B=\dfrac{(4\pi\times10^{-7})(250)}{2\pi(0.50)}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B18, 2), '1M+1A'),
     P(2, 3, r'地球磁場約為 $5.0\times10^{-5}$ T。在距離電纜多遠處，電流所產生的磁場與地球磁場大小相等？', r'The Earth’s field is about $5.0\times10^{-5}$ T. At what distance from the cable is the field due to the current equal in magnitude to the Earth’s field?',
       r'$B\propto\dfrac1r$：磁場由 $1.0\times10^{-4}$ T 減半，距離加倍 \quad 1M\\ $r=%s$ m \quad 1A' % sf(r18, 2),
       r'$B\propto\dfrac1r$: the field halves from $1.0\times10^{-4}$ T, so the distance doubles \quad 1M\\ $r=%s$ m \quad 1A' % sf(r18, 2), '1M+1A'),
     P(1, 2, r'充電後期電流降至 100 A。在距離電纜多遠處，磁場與 (a) 的答案相同？', r'Later in charging the current falls to 100 A. At what distance from the cable is the field the same as the answer to (a)?',
       r'$r=0.50\times\dfrac{100}{250}=0.20$ m \quad 1A', r'$r=0.50\times\dfrac{100}{250}=0.20$ m \quad 1A', '1A')]))

# FS19 (d2)
I19 = 0.80
xs19 = [1.0, 2.0, 3.0, 4.0]
g19 = grid_graph(8, 5, 0.5, 1.0, '$n$ / $10^3$ m$^{-1}$', '$B$ / mT', pts=[(x, MU0 * x * 1e3 * I19 * 1e3) for x in xs19], lines=[((0, 0), (4.0, MU0 * 4e3 * I19 * 1e3))])
sl19 = 4.0e-3 / 4000
I19r = sl19 / MU0
Q.append(sq(T, 2,
    r'一名學生用四個每單位長度匝數 $n$ 不同的長螺線管做實驗，每個都載有相同的電流 $I$。下圖顯示每個螺線管內中央的磁場 $B$。%s' % MUZ,
    r'A student experiments with four long solenoids with different numbers of turns per unit length $n$, each carrying the same current $I$. The graph shows the field $B$ at the centre inside each. %s' % MUE,
    [P(1, 2, r'線圖顯示 $B$ 與 $n$ 有甚麼關係？', r'What relationship between $B$ and $n$ does the graph show?',
       r'通過原點的直線：$B$ 與 $n$ 成正比。 \quad 1', r'A straight line through the origin: $B$ is directly proportional to $n$. \quad 1', '1'),
     P(2, 3, r'由線圖求 $I$。', r'Find $I$ from the graph.',
       r'斜率 $=\dfrac{4.0\times10^{-3}}{4.0\times10^{3}}=1.0\times10^{-6}$ T m $=\mu_0I$ \quad 1M\\ $I=\dfrac{1.0\times10^{-6}}{4\pi\times10^{-7}}=%s$ A（接受 0.78–0.82 A） \quad 1A' % sf(I19r, 2),
       r'Slope $=\dfrac{4.0\times10^{-3}}{4.0\times10^{3}}=1.0\times10^{-6}$ T m $=\mu_0I$ \quad 1M\\ $I=\dfrac{1.0\times10^{-6}}{4\pi\times10^{-7}}=%s$ A (accept 0.78–0.82 A) \quad 1A' % sf(I19r, 2), '1M+1A'),
     P(2, 3, r'另一個 $n=2.5\times10^{3}$ m$^{-1}$ 的長螺線管載有 1.2 A 的電流。不用 $\mu_0$，用線圖預測其內的磁場。', r'Another long solenoid with $n=2.5\times10^{3}$ m$^{-1}$ carries a current of 1.2 A. Without using $\mu_0$, use the graph to predict the field inside it.',
       r'由線圖，$n=2.5\times10^3$ m$^{-1}$、電流 %s A 時 $B\approx2.5$ mT \quad 1M\\ $B\propto I$：$2.5\times\dfrac{1.2}{%s}=%s$ mT \quad 1A' % (sf(I19r, 2), sf(I19r, 2), sf(2.5 * 1.2 / float(sf(I19r, 2)), 2)),
       r'From the graph, $B\approx2.5$ mT for $n=2.5\times10^3$ m$^{-1}$ at %s A \quad 1M\\ $B\propto I$: $2.5\times\dfrac{1.2}{%s}=%s$ mT \quad 1A' % (sf(I19r, 2), sf(I19r, 2), sf(2.5 * 1.2 / float(sf(I19r, 2)), 2)), '1M+1A')],
    fig=g19))

# FS20 (d3)
g20 = grid_graph(6, 6, 1, 10, '$I$ / A', '$B$ / %s' % UT, lines=[((0, 0), (6, 60)), ((0, 0), (6, 24))], labels=[(6.3, 60, 'P'), (6.3, 24, 'Q')], xfmt='%.0f', yfmt='%.0f')
Q.append(sq(T, 3,
    r'X 點與一條長直導線相距 2.0 cm，Y 點與導線相距未知距離 $d$。下圖的直線 P 和 Q 分別顯示導線中的電流 $I$ 在其中一點所產生的磁場 $B$ 怎樣隨 $I$ 改變。',
    r'Point X is 2.0 cm from a long straight wire and point Y is at an unknown distance $d$ from it. Lines P and Q in the graph each show how the field $B$ produced by the current $I$ in the wire at one of the points varies with $I$.',
    [P(2, 3, r'已知 $d>2.0$ cm。哪一條直線屬於 Y 點？解釋你的答案。', r'It is known that $d>2.0$ cm. Which line belongs to point Y? Explain your answer.',
       r'Q。 \quad 1A\\ 斜率 $=\dfrac{\mu_0}{2\pi r}$，距離愈遠斜率愈小；Y 較遠，所以是斜率較小的 Q。 \quad 1',
       r'Q. \quad 1A\\ Slope $=\dfrac{\mu_0}{2\pi r}$, so a larger distance gives a smaller slope; Y is farther away, so it is Q, the line with the smaller slope. \quad 1', '1A+1'),
     P(2, 3, r'求 $d$。', r'Find $d$.',
       r'斜率比 $\dfrac{60/6}{24/6}=2.5=\dfrac{d}{2.0}$ \quad 1M\\ $d=5.0$ cm \quad 1A', r'Ratio of slopes $\dfrac{60/6}{24/6}=2.5=\dfrac{d}{2.0}$ \quad 1M\\ $d=5.0$ cm \quad 1A', '1M+1A'),
     P(1, 2, r'電流要多大，Y 點的磁場才會是 30 %s？' % UT, r'What current gives a field of 30 %s at Y?' % UT,
       r'Q 的斜率 4.0 %s A$^{-1}$：$I=\dfrac{30}{4.0}=7.5$ A \quad 1A' % UT, r'Slope of Q is 4.0 %s A$^{-1}$: $I=\dfrac{30}{4.0}=7.5$ A \quad 1A' % UT, '1A')],
    fig=g20))

# FS21 (d1)
B21 = K * 10 / 0.05
Q.append(sq(T, 1,
    r'一條長直導線載有 10 A 的穩定電流。P 點與導線相距 5.0 cm。%s' % MUZ,
    r'A long straight wire carries a steady current of 10 A. Point P is 5.0 cm from the wire. %s' % MUE,
    [P(2, 3, r'計算電流在 P 點所產生的磁場。', r'Calculate the field produced by the current at P.',
       r'$B=\dfrac{(4\pi\times10^{-7})(10)}{2\pi(0.050)}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B21, 2), r'$B=\dfrac{(4\pi\times10^{-7})(10)}{2\pi(0.050)}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B21, 2), '1M+1A'),
     P(2, 3, r'寫出兩個不同的方法，令導線在某點所產生的磁場是 (a) 的答案的兩倍。', r'State two different ways of obtaining a field produced by the wire that is twice the answer to (a).',
       r'把電流加倍至 20 A（P 點不變）。 \quad 1\\ 電流不變，改在距離導線 2.5 cm 的點。 \quad 1',
       r'Double the current to 20 A (same point P). \quad 1\\ Keep the current and measure at 2.5 cm from the wire. \quad 1', '1+1')]))

# =====================================================================
# 線圈與螺線管：SQ（10）
# =====================================================================
T = 'coil'

# CS1 (d1)
B_cs1 = MU0 * 400 * 0.75 / 0.20
Q.append(sq(T, 1,
    r'圖示一個載電流的長螺線管，箭咀表示線圈前面部分的電流方向，虛線表示線圈後面的部分。X 和 Y 是螺線管的兩端。忽略地球磁場。%s' % MUZ,
    r'The figure shows a long current-carrying solenoid. The arrows show the direction of the current in the front part of the coil; the dashed lines show the part at the back. X and Y are the two ends of the solenoid. Neglect the Earth’s field. %s' % MUE,
    [P(1, 2, r'哪一端是 N 極？', r'Which end is the N-pole?', r'X 端 \quad 1A', r'End X \quad 1A', '1A'),
     P(1, 2, r'寫出螺線管內的磁場方向。', r'State the direction of the field inside the solenoid.',
       r'由 Y 指向 X。 \quad 1A', r'From Y to X. \quad 1A', '1A'),
     P(2, 3, r'螺線管有 400 匝，長 0.20 m，載有 0.75 A 的電流。計算管內中央的磁場。', r'The solenoid has 400 turns, is 0.20 m long and carries a current of 0.75 A. Calculate the field at the centre inside.',
       r'$B=\dfrac{(4\pi\times10^{-7})(400)(0.75)}{0.20}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B_cs1), r'$B=\dfrac{(4\pi\times10^{-7})(400)(0.75)}{0.20}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B_cs1), '1M+1A')],
    fig=solenoid(6, True, ('X', 'Y'))))

# CS2 (d1)
Q.append(sq(T, 1,
    r'廢鐵場的起重機用電磁鐵吊起廢鐵。電磁鐵是一個繞在軟鐵芯上的線圈，接到直流電源。',
    r'A crane in a scrapyard uses an electromagnet to lift scrap iron. The electromagnet is a coil wound on a soft-iron core and connected to a d.c. supply.',
    [P(1, 2, r'為甚麼線圈要繞在鐵芯上？', r'Why is the coil wound on an iron core?',
       r'鐵芯被磁化，令磁場大大增強。 \quad 1', r'The core becomes magnetised, greatly strengthening the field. \quad 1', '1'),
     P(2, 3, r'寫出兩個可以令電磁鐵吊起更重廢鐵的方法。', r'State two ways of making the electromagnet lift heavier scrap.',
       r'任何兩項：增大電流；增加線圈的匝數；把線圈繞得更緊密。 \quad 1+1', r'Any two: increase the current; increase the number of turns; wind the coil more closely. \quad 1+1', '1+1'),
     P(1, 2, r'為甚麼鐵芯用軟鐵而不用鋼？', r'Why is the core made of soft iron instead of steel?',
       r'切斷電流後，軟鐵差不多完全失去磁性，廢鐵便可放下（鋼會保留磁性）。 \quad 1',
       r'When the current is switched off, soft iron loses almost all its magnetism so the scrap can be released (steel would stay magnetised). \quad 1', '1')]))

# CS3 (d1)
Q.append(sq(T, 1,
    r'圖示由一個螺線管的 A 端觀看到的線圈，箭咀表示電流的方向。B 是螺線管的另一端。',
    r'The figure shows the coil of a solenoid as seen from end A; the arrows show the direction of the current. B is the other end of the solenoid.',
    [P(1, 2, r'A 端是甚麼磁極？', r'What pole is end A?', r'S 極（電流沿順時針方向） \quad 1A', r'S-pole (the current is clockwise) \quad 1A', '1A'),
     P(1, 2, r'若把電流反向，A 端變成甚麼磁極？', r'If the current is reversed, what pole does end A become?', r'N 極 \quad 1A', r'N-pole \quad 1A', '1A'),
     P(1, 2, r'把一條軟鐵棒放入螺線管內，管內的磁場會怎樣？', r'A soft-iron rod is placed inside the solenoid. What happens to the field inside?',
       r'大大增強（軟鐵被磁化）。 \quad 1A', r'It becomes much stronger (the soft iron is magnetised). \quad 1A', '1A')],
    **figs(coil_end, True)))

# CS4 (d2)
n4 = 500 / 0.25
B4a = MU0 * n4 * 0.80
B4b = MU0 * n4 * 1.2
I4c = 5.0e-3 / (MU0 * n4)
Q.append(sq(T, 2,
    r'一個長 0.25 m、有 500 匝的長螺線管與一個變阻器、一個安培計及一個電池串聯，如圖所示。%s' % MUZ,
    r'A long solenoid 0.25 m long with 500 turns is connected in series with a rheostat, an ammeter and a battery, as shown. %s' % MUE,
    [P(2, 3, r'安培計的讀數為 0.80 A。計算管內中央的磁場。', r'The ammeter reads 0.80 A. Calculate the field at the centre inside the solenoid.',
       r'$B=\mu_0\dfrac{N}{l}I=(4\pi\times10^{-7})(2000)(0.80)$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B4a), r'$B=\mu_0\dfrac{N}{l}I=(4\pi\times10^{-7})(2000)(0.80)$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B4a), '1M+1A'),
     P(1, 2, r'調節變阻器後，安培計的讀數變為 1.2 A。管內中央的磁場變為多少？', r'After the rheostat is adjusted, the ammeter reads 1.2 A. What does the field at the centre become?',
       r'$B\propto I$：$%s\times\dfrac{1.2}{0.80}=%s$ T \quad 1A' % (sci(B4a), sci(B4b)), r'$B\propto I$: $%s\times\dfrac{1.2}{0.80}=%s$ T \quad 1A' % (sci(B4a), sci(B4b)), '1A'),
     P(2, 3, r'電流要多大，管內中央的磁場才會是 5.0 mT？', r'What current gives a field of 5.0 mT at the centre?',
       r'$I=\dfrac{B}{\mu_0n}=\dfrac{5.0\times10^{-3}}{(4\pi\times10^{-7})(2000)}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(I4c), r'$I=\dfrac{B}{\mu_0n}=\dfrac{5.0\times10^{-3}}{(4\pi\times10^{-7})(2000)}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(I4c), '1M+1A')],
    **figs(sol_circuit)))

# CS5 (d2)
N5 = round(0.16 / 0.32e-3)
n5 = N5 / 0.16
I5c = 5.0e-3 / (MU0 * n5)
Q.append(sq(T, 2,
    r'一名學生把直徑 0.32 mm 的漆包線在一條長 16 cm 的膠管上緊密地繞成一層，製成一個長螺線管。漆包線的絕緣層厚度可略去不計。%s' % MUZ,
    r'A student winds enamelled wire of diameter 0.32 mm closely in one layer on a plastic tube 16 cm long to make a long solenoid. Neglect the thickness of the insulation. %s' % MUE,
    [P(1, 2, r'螺線管約有多少匝？', r'About how many turns does the solenoid have?',
       r'$N=\dfrac{0.16}{0.32\times10^{-3}}=%d$ \quad 1A' % N5, r'$N=\dfrac{0.16}{0.32\times10^{-3}}=%d$ \quad 1A' % N5, '1A'),
     P(2, 3, r'電流要多大，管內中央的磁場才會是 5.0 mT？', r'What current gives a field of 5.0 mT at the centre inside?',
       r'$n=\dfrac{%d}{0.16}=%d$ m$^{-1}$，$I=\dfrac{5.0\times10^{-3}}{(4\pi\times10^{-7})(%d)}$ \quad 1M\\ $=%s$ A \quad 1A' % (N5, round(n5), round(n5), sf(I5c)),
       r'$n=\dfrac{%d}{0.16}=%d$ m$^{-1}$, $I=\dfrac{5.0\times10^{-3}}{(4\pi\times10^{-7})(%d)}$ \quad 1M\\ $=%s$ A \quad 1A' % (N5, round(n5), round(n5), sf(I5c)), '1M+1A'),
     P(2, 3, r'學生在第一層上面沿相同方向再繞一層同樣的漆包線，兩層串聯，電流保持不變。管內中央的磁場變為多少？解釋你的答案。', r'The student winds a second layer of the same wire over the first in the same direction, the two layers in series, with the current unchanged. What does the field at the centre become? Explain your answer.',
       r'每單位長度的匝數加倍，而電流不變 \quad 1\\ 磁場加倍至 10 mT \quad 1A', r'The turns per unit length double while the current is unchanged \quad 1\\ so the field doubles to 10 mT \quad 1A', '1+1A')]))

# CS6 (d2)
B6 = MU0 * 800 * 0.15 / 0.040
Q.append(sq(T, 2,
    r'防火門常用電磁門吸把門保持打開：牆上的電磁鐵吸住門上的一塊鐵板。火警鐘響起時，電磁鐵的電流被切斷。電磁鐵的線圈有 800 匝，長 4.0 cm，繞在軟鐵芯上，載有 0.15 A 的電流。%s' % MUZ,
    r'Fire doors are often held open by electromagnetic door holders: an electromagnet on the wall attracts an iron plate on the door. When the fire alarm sounds, the current in the electromagnet is cut off. The coil of the electromagnet has 800 turns, is 4.0 cm long, is wound on a soft-iron core and carries a current of 0.15 A. %s' % MUE,
    [P(1, 2, r'解釋為何火警鐘響起時門可以關上。', r'Explain why the door can close when the fire alarm sounds.',
       r'電流被切斷，電磁鐵失去磁性，不再吸住鐵板，門便可以關上（由門的閉門器拉上）。 \quad 1',
       r'The current is cut off, so the electromagnet loses its magnetism and no longer holds the iron plate; the door can then close (pulled by its door closer). \quad 1', '1'),
     P(1, 2, r'為甚麼鐵芯要用軟鐵？', r'Why must the core be made of soft iron?',
       r'軟鐵在切斷電流後立即失去磁性，門不會被吸住（鋼會保留磁性）。 \quad 1', r'Soft iron loses its magnetism as soon as the current is cut off, so the door is not held (steel would stay magnetised). \quad 1', '1'),
     P(2, 3, r'假設移去鐵芯，線圈可當作長螺線管。計算線圈內中央的磁場。', r'Assume the core is removed and the coil can be treated as a long solenoid. Calculate the field at the centre inside the coil.',
       r'$B=\dfrac{(4\pi\times10^{-7})(800)(0.15)}{0.040}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B6), r'$B=\dfrac{(4\pi\times10^{-7})(800)(0.15)}{0.040}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B6), '1M+1A')]))

# CS7 (d2)
n7, I7, R7 = 1000, 2.0, 2.0


def Bx(x):
    a, b = x - 5, x - 35
    return MU0 * n7 * I7 / 2 * (a / math.sqrt(a * a + R7 * R7) - b / math.sqrt(b * b + R7 * R7)) * 1e3


cur7 = [(0.4 * i, Bx(0.4 * i)) for i in range(101)]
g7 = grid_graph(8, 6, 5, 0.5, '$x$ / cm', '$B$ / mT', curves=[cur7], xfmt='%.0f', yfmt='%.1f')
Q.append(sq(T, 2,
    r'一個螺線管載有 2.0 A 的電流。下圖顯示螺線管軸上各點的磁場 $B$，$x$ 是該點在軸上的位置。螺線管的兩端分別在 $x=5$ cm 和 $x=35$ cm。%s' % MUZ,
    r'A solenoid carries a current of 2.0 A. The graph shows the field $B$ at points on the axis of the solenoid; $x$ is the position of the point on the axis. The ends of the solenoid are at $x=5$ cm and $x=35$ cm. %s' % MUE,
    [P(1, 2, r'描述螺線管內中部的磁場。', r'Describe the field in the middle region inside the solenoid.',
       r'大致均勻（約 2.5 mT，不隨位置改變）。 \quad 1', r'Roughly uniform (about 2.5 mT, not varying with position). \quad 1', '1'),
     P(2, 3, r'由線圖估算螺線管每米的匝數。', r'Estimate from the graph the number of turns per metre of the solenoid.',
       r'$n=\dfrac{B}{\mu_0I}=\dfrac{2.5\times10^{-3}}{(4\pi\times10^{-7})(2.0)}$ \quad 1M\\ $\approx%s$ m$^{-1}$（約 1000 m$^{-1}$） \quad 1A' % sf(2.5e-3 / (MU0 * 2.0), 2),
       r'$n=\dfrac{B}{\mu_0I}=\dfrac{2.5\times10^{-3}}{(4\pi\times10^{-7})(2.0)}$ \quad 1M\\ $\approx%s$ m$^{-1}$ (about 1000 m$^{-1}$) \quad 1A' % sf(2.5e-3 / (MU0 * 2.0), 2), '1M+1A'),
     P(1, 2, r'由線圖估算螺線管一端的磁場與中央磁場之比。', r'Estimate from the graph the ratio of the field at an end of the solenoid to the field at the centre.',
       r'端點約 1.25 mT，比約為 $\dfrac12$。 \quad 1A', r'About 1.25 mT at an end, so the ratio is about $\dfrac12$. \quad 1A', '1A'),
     P(1, 2, r'若電流減至 1.0 A，描述新線圖與原線圖的分別。', r'If the current is reduced to 1.0 A, describe how the new graph differs from the original one.',
       r'形狀相同，但每點的 $B$ 減半（中部約 1.25 mT）。 \quad 1A', r'Same shape, but $B$ is halved at every point (about 1.25 mT in the middle). \quad 1A', '1A')],
    fig=g7))


# CS8 (d2)
def coil_xs(L):
    t = {'zh': '線圈平面', 'en': 'plane of coil'}[L]
    b = PIC + r'\draw[dashed,gray] (0,-1.7) -- (0,1.7);' + wsym(0, 1.2, True) + wsym(0, -1.2, False)
    b += r'\fill (0,0) circle (1.6pt); \node[above right,inner sep=2pt] at (0,0) {O};'
    b += r'\node[right,inner sep=4pt] at (0.17,1.2) {X}; \node[right,inner sep=4pt] at (0.17,-1.2) {Y};'
    b += r'\node[below] at (0,-1.7) {%s};' % t
    b += r'\node at (-1.5,0) {L}; \node at (1.5,0) {R};'
    return b + END


Q.append(sq(T, 2,
    r'圖示一個扁平圓形線圈的截面，線圈平面垂直於紙面。線圈在 X 處的電流出紙，在 Y 處的電流入紙。O 是線圈的中心，L 和 R 分別在線圈平面的左方和右方。',
    r'The figure shows a cross-section of a flat circular coil whose plane is perpendicular to the paper. The current in the coil at X is out of the paper and at Y is into the paper. O is the centre of the coil; L and R are to the left and right of the plane of the coil.',
    [P(1, 2, r'寫出 O 點的磁場方向。', r'State the direction of the field at O.', r'向右（指向 R）。 \quad 1A', r'To the right (towards R). \quad 1A', '1A'),
     P(1, 2, r'線圈面向 R 的一面是甚麼磁極？', r'What pole is the face of the coil facing R?', r'N 極 \quad 1A', r'N-pole \quad 1A', '1A'),
     P(2, 3, r'寫出兩個可以增強 O 點磁場的方法（不加鐵芯）。', r'State two ways of strengthening the field at O (without adding an iron core).',
       r'任何兩項：增大電流；增加匝數；用半徑較小的線圈。 \quad 1+1', r'Any two: increase the current; increase the number of turns; use a coil of smaller radius. \quad 1+1', '1+1')],
    **figs(coil_xs)))

# CS9 (d3)
N9 = 2.0e-3 * 0.20 / (MU0 * 0.50)
d9 = 0.20 / math.ceil(N9)
Q.append(sq(T, 3,
    r'一名技術員要設計一個長 0.20 m 的長螺線管，令管內中央的磁場為 2.0 mT。電源所能提供的電流最大為 0.50 A。%s' % MUZ,
    r'A technician designs a long solenoid 0.20 m long so that the field at the centre inside is 2.0 mT. The power supply can provide a current of at most 0.50 A. %s' % MUE,
    [P(2, 3, r'螺線管最少要有多少匝？', r'What is the minimum number of turns of the solenoid?',
       r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(2.0\times10^{-3})(0.20)}{(4\pi\times10^{-7})(0.50)}$ \quad 1M\\ $=%s$，即最少 %d 匝 \quad 1A' % (sf(N9), math.ceil(N9)),
       r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(2.0\times10^{-3})(0.20)}{(4\pi\times10^{-7})(0.50)}$ \quad 1M\\ $=%s$, so at least %d turns \quad 1A' % (sf(N9), math.ceil(N9)), '1M+1A'),
     P(2, 3, r'若漆包線緊密地繞成一層，漆包線的直徑最大可以是多少？（絕緣層厚度可略去不計。）', r'If the wire is wound closely in one layer, what is the maximum diameter of the wire? (Neglect the thickness of the insulation.)',
       r'$d=\dfrac{l}{N}=\dfrac{0.20}{%d}$ \quad 1M\\ $=%s$ mm \quad 1A' % (math.ceil(N9), sf(d9 * 1e3)),
       r'$d=\dfrac{l}{N}=\dfrac{0.20}{%d}$ \quad 1M\\ $=%s$ mm \quad 1A' % (math.ceil(N9), sf(d9 * 1e3)), '1M+1A'),
     P(1, 2, r'技術員只有直徑 0.50 mm 的漆包線。提出一個方法，仍可用 0.50 A 的電流在這個長度的螺線管內得到 2.0 mT 的磁場。', r'The technician only has wire of diameter 0.50 mm. Suggest a way to still obtain a field of 2.0 mT inside a solenoid of this length with a current of 0.50 A.',
       r'繞兩層（或以上），沿相同方向，使總匝數最少為 %d。 \quad 1' % math.ceil(N9), r'Wind two (or more) layers in the same direction so that the total number of turns is at least %d. \quad 1' % math.ceil(N9), '1')]))

# CS10 (d3)
R10 = 25 * 0.20
I10 = 6.0 / R10
B10 = MU0 * 800 * I10 / 0.40
Q.append(sq(T, 3,
    r'一名學生用 25 m 長的漆包線繞成一個長 0.40 m、有 800 匝的長螺線管。漆包線每米的電阻為 0.20 $\Omega$。螺線管接到一個電動勢為 6.0 V、內阻可略的電池，連接導線的電阻可略去不計。%s' % MUZ,
    r'A student uses 25 m of enamelled wire to make a long solenoid 0.40 m long with 800 turns. The wire has a resistance of 0.20 $\Omega$ per metre. The solenoid is connected to a battery of e.m.f. 6.0 V and negligible internal resistance; the resistance of the connecting wires is negligible. %s' % MUE,
    [P(2, 3, r'求螺線管的電阻及其中的電流。', r'Find the resistance of the solenoid and the current in it.',
       r'$R=25\times0.20=5.0$ $\Omega$ \quad 1A\\ $I=\dfrac{6.0}{5.0}=1.2$ A \quad 1A', r'$R=25\times0.20=5.0$ $\Omega$ \quad 1A\\ $I=\dfrac{6.0}{5.0}=1.2$ A \quad 1A', '1A+1A'),
     P(2, 3, r'計算管內中央的磁場。', r'Calculate the field at the centre inside the solenoid.',
       r'$B=\dfrac{(4\pi\times10^{-7})(800)(1.2)}{0.40}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B10), r'$B=\dfrac{(4\pi\times10^{-7})(800)(1.2)}{0.40}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B10), '1M+1A'),
     P(2, 3, r'學生把同一段漆包線拆下，在同一條膠管上重新繞成一個長 0.20 m 的螺線管（繞兩層，匝數仍為 800），再接到同一個電池。管內中央的磁場變為多少？解釋你的答案。', r'The student unwinds the same wire and rewinds it on the same tube into a solenoid 0.20 m long (two layers, still 800 turns), and connects it to the same battery. What does the field at the centre become? Explain your answer.',
       r'導線相同，電阻及電流不變；$n=\dfrac Nl$ 加倍 \quad 1\\ $B=%s$ T（加倍） \quad 1A' % sci(2 * B10), r'Same wire, so the resistance and current are unchanged; $n=\dfrac Nl$ doubles \quad 1\\ $B=%s$ T (doubled) \quad 1A' % sci(2 * B10), '1+1A')]))


# =====================================================================
# 影響磁場的因素：S（13）
# =====================================================================
T = 'factors'

B_s1 = K * 150 / 0.020
Q.append(s(T, 1, 2, 3,
    r'汽車起動摩打的電纜可當作長直導線。起動引擎時電纜載有 150 A 的電流；平時只亮車頭燈時，電纜載有 12 A 的電流。求起動時電流在距離電纜 2.0 cm 處所產生的磁場，並求這個磁場是只亮車頭燈時同一點的磁場的多少倍。%s' % MUZ,
    r'The cable of a car’s starter motor can be treated as a long straight wire. When the engine is being started the cable carries a current of 150 A; with only the headlights on it carries 12 A. Find the field produced by the current at 2.0 cm from the cable during starting, and find how many times this is the field at the same point with only the headlights on. %s' % MUE,
    r'$B=\dfrac{(4\pi\times10^{-7})(150)}{2\pi(0.020)}=%s$ T \quad 1A\\ $B\propto I$：$\dfrac{150}{12}=12.5$ 倍 \quad 1A' % sci(B_s1, 2),
    r'$B=\dfrac{(4\pi\times10^{-7})(150)}{2\pi(0.020)}=%s$ T \quad 1A\\ $B\propto I$: $\dfrac{150}{12}=12.5$ times \quad 1A' % sci(B_s1, 2)))

Q.append(s(T, 1, 2, 3,
    r'一條長直導線中的穩定電流在距離導線 5.0 cm 處所產生的磁場為 30 %s。求在距離導線 2.0 cm 處由電流產生的磁場。' % UT,
    r'The field produced by a steady current in a long straight wire is 30 %s at 5.0 cm from the wire. Find the field due to the current at 2.0 cm from the wire.' % UT,
    r'$B\propto\dfrac1r$：$B=30\times\dfrac{5.0}{2.0}$ \quad 1M\\ $=75$ %s \quad 1A' % UT,
    r'$B\propto\dfrac1r$: $B=30\times\dfrac{5.0}{2.0}$ \quad 1M\\ $=75$ %s \quad 1A' % UT))

Q.append(s(T, 1, 2, 3,
    r'一個長螺線管載有 2.0 A 的電流時，管內中央的磁場為 6.0 mT。電流減至 0.50 A 時，管內中央的磁場是多少？',
    r'When a long solenoid carries a current of 2.0 A, the field at the centre inside is 6.0 mT. What is the field at the centre when the current is reduced to 0.50 A?',
    r'$B\propto I$：$B=6.0\times\dfrac{0.50}{2.0}$ \quad 1M\\ $=1.5$ mT \quad 1A',
    r'$B\propto I$: $B=6.0\times\dfrac{0.50}{2.0}$ \quad 1M\\ $=1.5$ mT \quad 1A'))

Q.append(s(T, 1, 2, 3,
    r'P 是一條長直導線旁的一點。導線載有 20 A 的電流時，電流在 P 點所產生的磁場為 80 %s。電流要多大，P 點的磁場才會是 50 %s？' % (UT, UT),
    r'P is a point beside a long straight wire. When the wire carries 20 A, the field produced by the current at P is 80 %s. What current gives a field of 50 %s at P?' % (UT, UT),
    r'$B\propto I$：$I=20\times\dfrac{50}{80}$ \quad 1M\\ $=12.5$ A \quad 1A', r'$B\propto I$: $I=20\times\dfrac{50}{80}$ \quad 1M\\ $=12.5$ A \quad 1A'))

r_s5 = K * 35 / 1.0e-4
Q.append(s(T, 2, 2, 3,
    r'一條長直導線載有 35 A 的電流。在距離導線多遠處，電流所產生的磁場是 $1.0\times10^{-4}$ T？%s' % MUZ,
    r'A long straight wire carries a current of 35 A. At what distance from the wire is the field due to the current $1.0\times10^{-4}$ T? %s' % MUE,
    r'$r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(35)}{2\pi(1.0\times10^{-4})}$ \quad 1M\\ $=%s$ m $=%s$ cm \quad 1A' % (sf(r_s5, 2), sf(r_s5 * 100, 2)),
    r'$r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(35)}{2\pi(1.0\times10^{-4})}$ \quad 1M\\ $=%s$ m $=%s$ cm \quad 1A' % (sf(r_s5, 2), sf(r_s5 * 100, 2))))

Q.append(s(T, 2, 2, 3,
    r'P 點在一條長直導線附近，導線中的電流在 P 點所產生的磁場為 24 %s。若電流增至原來的三倍，求在距離導線為 P 點兩倍距離處由電流產生的磁場。' % UT,
    r'Point P is near a long straight wire; the field produced by the current at P is 24 %s. If the current is tripled, find the field due to the current at twice P’s distance from the wire.' % UT,
    r'$B\propto\dfrac Ir$：$B=24\times\dfrac{3}{2}$ \quad 1M\\ $=36$ %s \quad 1A' % UT, r'$B\propto\dfrac Ir$: $B=24\times\dfrac{3}{2}$ \quad 1M\\ $=36$ %s \quad 1A' % UT))

Q.append(s(T, 2, 3, 4,
    r'一條載有穩定電流的長直導線在 P 點所產生的磁場為 45 %s。Q 點與 P 點在同一條垂直於導線的直線上，比 P 點離導線遠 3.0 cm，電流在 Q 點所產生的磁場為 18 %s。求 P 點與導線的距離。' % (UT, UT),
    r'A steady current in a long straight wire produces a field of 45 %s at point P. Point Q lies on the same line through P perpendicular to the wire, 3.0 cm farther from the wire than P, and the field due to the current at Q is 18 %s. Find the distance of P from the wire.' % (UT, UT),
    r'$Br$ 是常數：$45r=18(r+3.0)$ \quad 1M\\ $27r=54$ \quad 1M\\ $r=2.0$ cm \quad 1A', r'$Br$ is constant: $45r=18(r+3.0)$ \quad 1M\\ $27r=54$ \quad 1M\\ $r=2.0$ cm \quad 1A'))

Q.append(s(T, 2, 2, 3,
    r'一條長彈簧圈（slinky）拉開至 0.25 m，載有 1.0 A 的電流，管內中央的磁場為 $B_0$。把它拉長至 0.40 m（匝數不變），並把電流增至 1.6 A。用 $B_0$ 表示管內中央的磁場。',
    r'A long slinky is stretched to 0.25 m and carries a current of 1.0 A; the field at the centre inside is $B_0$. It is stretched to 0.40 m (same number of turns) and the current is increased to 1.6 A. Express the field at the centre in terms of $B_0$.',
    r'$B\propto\dfrac Il$：$\dfrac{B}{B_0}=\dfrac{1.6/0.40}{1.0/0.25}$ \quad 1M\\ $=1$，即 $B=B_0$ \quad 1A', r'$B\propto\dfrac Il$: $\dfrac{B}{B_0}=\dfrac{1.6/0.40}{1.0/0.25}$ \quad 1M\\ $=1$, i.e. $B=B_0$ \quad 1A'))

mu_s9 = 2 * math.pi * 2.0e-7
Q.append(s(T, 2, 2, 3,
    r'一名學生利用多條長直導線的數據，把電流所產生的磁場 $B$ 對 $\dfrac{I}{r}$ 作圖（$I$ 是導線中的電流，$r$ 是與導線的距離），得到一條通過原點、斜率為 $2.0\times10^{-7}$ T m A$^{-1}$ 的直線。由此求真空磁導率 $\mu_0$ 的值。',
    r'Using data from several long straight wires, a student plots the field $B$ produced by the current against $\dfrac{I}{r}$, where $I$ is the current in the wire and $r$ is the distance from the wire. The graph is a straight line through the origin with slope $2.0\times10^{-7}$ T m A$^{-1}$. Hence find the value of the permeability of free space $\mu_0$.',
    r'$B=\dfrac{\mu_0}{2\pi}\cdot\dfrac{I}{r}$，斜率 $=\dfrac{\mu_0}{2\pi}$ \quad 1M\\ $\mu_0=2\pi(2.0\times10^{-7})=%s$ T m A$^{-1}$ \quad 1A' % sci(mu_s9, 3),
    r'$B=\dfrac{\mu_0}{2\pi}\cdot\dfrac{I}{r}$, so slope $=\dfrac{\mu_0}{2\pi}$ \quad 1M\\ $\mu_0=2\pi(2.0\times10^{-7})=%s$ T m A$^{-1}$ \quad 1A' % sci(mu_s9, 3)))

n_s10 = 2.5e-3 / MU0
Q.append(s(T, 2, 2, 3,
    r'一個長螺線管內中央的磁場 $B$ 對電流 $I$ 的線圖是一條通過原點的直線，斜率為 2.5 mT A$^{-1}$。求螺線管每米的匝數。%s' % MUZ,
    r'The graph of the field $B$ at the centre inside a long solenoid against the current $I$ is a straight line through the origin with slope 2.5 mT A$^{-1}$. Find the number of turns per metre of the solenoid. %s' % MUE,
    r'斜率 $=\mu_0n$ \quad 1M\\ $n=\dfrac{2.5\times10^{-3}}{4\pi\times10^{-7}}=%s$ m$^{-1}$ \quad 1A' % sf(n_s10, 3),
    r'Slope $=\mu_0n$ \quad 1M\\ $n=\dfrac{2.5\times10^{-3}}{4\pi\times10^{-7}}=%s$ m$^{-1}$ \quad 1A' % sf(n_s10, 3)))

Q.append(s(T, 3, 2, 3,
    r'P 點與一條長直導線相距 5.0 cm。導線中的電流減少 40%。在離導線多遠的地方，電流所產生的磁場才會與原來 P 點的相同？',
    r'Point P is 5.0 cm from a long straight wire. The current in the wire is reduced by 40%. At what distance from the wire is the field due to the current now the same as the original field at P?',
    r'$\dfrac Ir$ 要不變，新電流 $=0.60I$，所以 $r=0.60\times5.0$ \quad 1M\\ $=3.0$ cm \quad 1A', r'$\dfrac Ir$ must be unchanged; the new current is $0.60I$, so $r=0.60\times5.0$ \quad 1M\\ $=3.0$ cm \quad 1A'))

Lw12 = 300 * math.pi * 0.020
R12 = Lw12 * 0.50
I12s = 3.0 / R12
B12s = MU0 * 300 * I12s / 0.15
Q.append(s(T, 3, 3, 5,
    r'一個長 0.15 m 的長螺線管有 300 匝，繞在直徑 2.0 cm 的膠管上。導線每米的電阻為 0.50 $\Omega$。螺線管接到一個電動勢為 3.0 V、內阻可略的電池。求管內中央的磁場。%s' % MUZ,
    r'A long solenoid 0.15 m long has 300 turns wound on a plastic tube of diameter 2.0 cm. The wire has a resistance of 0.50 $\Omega$ per metre. The solenoid is connected to a battery of e.m.f. 3.0 V and negligible internal resistance. Find the field at the centre inside. %s' % MUE,
    r'導線長度 $=300\times\pi(0.020)=%s$ m，$R=%s$ $\Omega$ \quad 1M\\ $I=\dfrac{3.0}{%s}=%s$ A \quad 1M\\ $B=\dfrac{(4\pi\times10^{-7})(300)(%s)}{0.15}=%s$ T \quad 1A' % (sf(Lw12), sf(R12), sf(R12), sf(I12s), sf(I12s), sci(B12s)),
    r'Wire length $=300\times\pi(0.020)=%s$ m, $R=%s$ $\Omega$ \quad 1M\\ $I=\dfrac{3.0}{%s}=%s$ A \quad 1M\\ $B=\dfrac{(4\pi\times10^{-7})(300)(%s)}{0.15}=%s$ T \quad 1A' % (sf(Lw12), sf(R12), sf(R12), sf(I12s), sf(I12s), sci(B12s))))

Q.append(s(T, 3, 3, 4,
    r'長直導線 X 載有電流 $I$，長直導線 Y 載有電流 $(I+6.0\text{ A})$，兩者相距很遠。X 在距離它 2.0 cm 處所產生的磁場，與 Y 在距離它 5.0 cm 處所產生的磁場大小相等。求 $I$。',
    r'Long straight wire X carries a current $I$ and long straight wire Y carries a current $(I+6.0\text{ A})$; they are far apart. The field produced by X at 2.0 cm from it equals in magnitude the field produced by Y at 5.0 cm from it. Find $I$.',
    r'$\dfrac{I}{2.0}=\dfrac{I+6.0}{5.0}$ \quad 1M\\ $5.0I=2.0I+12$ \quad 1M\\ $I=4.0$ A \quad 1A', r'$\dfrac{I}{2.0}=\dfrac{I+6.0}{5.0}$ \quad 1M\\ $5.0I=2.0I+12$ \quad 1M\\ $I=4.0$ A \quad 1A'))


# =====================================================================
# 線圈與螺線管：S（7）
# =====================================================================
T = 'coil'

B_cs1s = MU0 * 250 * 0.40 / 0.125
Q.append(s(T, 1, 2, 3,
    r'一個長 0.125 m 的長螺線管有 250 匝，載有 0.40 A 的電流。求管內中央的磁場。%s' % MUZ,
    r'A long solenoid 0.125 m long has 250 turns and carries a current of 0.40 A. Find the field at the centre inside. %s' % MUE,
    r'$B=\dfrac{(4\pi\times10^{-7})(250)(0.40)}{0.125}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B_cs1s), r'$B=\dfrac{(4\pi\times10^{-7})(250)(0.40)}{0.125}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B_cs1s)))

I_cs2 = 2.0e-3 / (MU0 * 1500)
Q.append(s(T, 1, 2, 3,
    r'一個長螺線管每米有 1500 匝。要令管內中央的磁場為 2.0 mT，電流要多大？%s' % MUZ,
    r'A long solenoid has 1500 turns per metre. What current is needed for a field of 2.0 mT at the centre inside? %s' % MUE,
    r'$I=\dfrac{B}{\mu_0n}=\dfrac{2.0\times10^{-3}}{(4\pi\times10^{-7})(1500)}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(I_cs2), r'$I=\dfrac{B}{\mu_0n}=\dfrac{2.0\times10^{-3}}{(4\pi\times10^{-7})(1500)}$ \quad 1M\\ $=%s$ A \quad 1A' % sf(I_cs2)))

B_cs3 = MU0 * (1 / 0.25e-3) * 0.60
Q.append(s(T, 2, 2, 3,
    r'把直徑 0.25 mm 的漆包線在一條長膠管上緊密地繞成一層，成為長螺線管，載有 0.60 A 的電流。求管內中央的磁場。（絕緣層厚度可略去不計。）%s' % MUZ,
    r'Enamelled wire of diameter 0.25 mm is wound closely in one layer on a long plastic tube to form a long solenoid carrying 0.60 A. Find the field at the centre inside. (Neglect the thickness of the insulation.) %s' % MUE,
    r'$n=\dfrac{1}{0.25\times10^{-3}}=4000$ m$^{-1}$ \quad 1M\\ $B=(4\pi\times10^{-7})(4000)(0.60)=%s$ T \quad 1A' % sci(B_cs3), r'$n=\dfrac{1}{0.25\times10^{-3}}=4000$ m$^{-1}$ \quad 1M\\ $B=(4\pi\times10^{-7})(4000)(0.60)=%s$ T \quad 1A' % sci(B_cs3)))

l_cs4 = MU0 * 900 * 1.5 / 4.5e-3
Q.append(s(T, 2, 2, 3,
    r'一個有 900 匝的長螺線管載有 1.5 A 的電流，管內中央的磁場為 4.5 mT。求螺線管的長度。%s' % MUZ,
    r'A long solenoid with 900 turns carries a current of 1.5 A, and the field at the centre inside is 4.5 mT. Find the length of the solenoid. %s' % MUE,
    r'$l=\dfrac{\mu_0NI}{B}=\dfrac{(4\pi\times10^{-7})(900)(1.5)}{4.5\times10^{-3}}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(l_cs4), r'$l=\dfrac{\mu_0NI}{B}=\dfrac{(4\pi\times10^{-7})(900)(1.5)}{4.5\times10^{-3}}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(l_cs4)))

B_cs5 = MU0 * 500 * 1.5 / 0.10
Q.append(s(T, 2, 3, 4,
    r'一個線圈標有「12 V, 18 W」，有 500 匝，長 0.10 m，可當作長螺線管。線圈正常運作時，求線圈內中央的磁場。%s' % MUZ,
    r'A coil rated ‘12 V, 18 W’ has 500 turns and is 0.10 m long; it can be treated as a long solenoid. Find the field at the centre inside the coil when it operates normally. %s' % MUE,
    r'$I=\dfrac PV=\dfrac{18}{12}=1.5$ A \quad 1M\\ $B=\dfrac{(4\pi\times10^{-7})(500)(1.5)}{0.10}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B_cs5),
    r'$I=\dfrac PV=\dfrac{18}{12}=1.5$ A \quad 1M\\ $B=\dfrac{(4\pi\times10^{-7})(500)(1.5)}{0.10}$ \quad 1M\\ $=%s$ T \quad 1A' % sci(B_cs5)))

Q.append(s(T, 2, 2, 3,
    r'兩個長螺線管 X 和 Y 串聯。X 每米有 800 匝；Y 長 0.30 m，有 600 匝。求 X 內的磁場與 Y 內的磁場之比。',
    r'Two long solenoids X and Y are connected in series. X has 800 turns per metre; Y is 0.30 m long with 600 turns. Find the ratio of the field inside X to the field inside Y.',
    r'串聯，電流相同，$B\propto n$；$n_Y=\dfrac{600}{0.30}=2000$ m$^{-1}$ \quad 1M\\ $\dfrac{B_X}{B_Y}=\dfrac{800}{2000}=0.40$ \quad 1A',
    r'In series the current is the same, so $B\propto n$; $n_Y=\dfrac{600}{0.30}=2000$ m$^{-1}$ \quad 1M\\ $\dfrac{B_X}{B_Y}=\dfrac{800}{2000}=0.40$ \quad 1A'))

I_cs7 = 1.0e-3 / (MU0 * 400 / 0.20)
Rt7 = 6.0 / I_cs7
Q.append(s(T, 3, 3, 4,
    r'一個長 0.20 m、有 400 匝的長螺線管，電阻為 8.0 $\Omega$，與一個變阻器串聯，接到一個電動勢為 6.0 V、內阻可略的電池。變阻器要調至多大的電阻，管內中央的磁場才會是 1.0 mT？%s' % MUZ,
    r'A long solenoid 0.20 m long with 400 turns has a resistance of 8.0 $\Omega$. It is connected in series with a rheostat to a battery of e.m.f. 6.0 V and negligible internal resistance. To what resistance must the rheostat be set for the field at the centre inside to be 1.0 mT? %s' % MUE,
    r'$I=\dfrac{1.0\times10^{-3}}{(4\pi\times10^{-7})(2000)}=%s$ A \quad 1M\\ 總電阻 $=\dfrac{6.0}{%s}=%s$ $\Omega$ \quad 1M\\ 變阻器 $=%s-8.0=%s$ $\Omega$ \quad 1A' % (sf(I_cs7), sf(I_cs7), sf(Rt7), sf(Rt7), sf(Rt7 - 8.0)),
    r'$I=\dfrac{1.0\times10^{-3}}{(4\pi\times10^{-7})(2000)}=%s$ A \quad 1M\\ Total resistance $=\dfrac{6.0}{%s}=%s$ $\Omega$ \quad 1M\\ Rheostat $=%s-8.0=%s$ $\Omega$ \quad 1A' % (sf(I_cs7), sf(I_cs7), sf(Rt7), sf(Rt7), sf(Rt7 - 8.0))))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('factors', 'MC'): 33, ('factors', 'SQ'): 20, ('factors', 'S'): 13,
            ('coil', 'MC'): 17, ('coil', 'SQ'): 10, ('coil', 'S'): 7}
    assert dict(kinds) == want, kinds
    assert len(Q) == 100
    diff = Counter(q['diff'] for q in Q)
    assert 27 <= diff[1] <= 33 and 45 <= diff[2] <= 55 and 17 <= diff[3] <= 23, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 2, ans
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '<br' not in q[k]
    nfig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q['parts'])))
    return diff, ans, nfig


_DIFF, _ANS, _NFIG = _selfcheck()
if __name__ == '__main__':
    print('題數', len(Q), '難度', dict(_DIFF), 'MC 答案', dict(_ANS), 'SQ 有圖', _NFIG)
