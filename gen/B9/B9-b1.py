# B9 新題（批次 B9-b1）：角速度與周期；向心加速度
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（共用圖件，本批次未用）
import math
import random

TOPICS = {'kin': {'zh': '角速度與周期', 'en': 'Angular speed and period'},
          'acc': {'zh': '向心加速度', 'en': 'Centripetal acceleration'}}
T = 'kin'
PI = math.pi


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
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


RS = r'rad s$^{-1}$'
MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'


def tr(L, x):
    return (x[0] if L == 'zh' else x[1]) if isinstance(x, tuple) else x


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
SQ = 0.5   # 方格邊長（cm），正方形


def graph_in(L, xmax, ymax, xs, ys, lines=(), xlab='', ylab='', xl=1, yl=1, marks=(), sc=SQ):
    """方格線圖。xs、ys：每格代表的數值；xl、yl：每幾格標一個數字。lines：[(pts, 樣式, 標籤, 標籤位置)]。"""
    X = lambda v: v / xs * sc
    Y = lambda v: v / ys * sc
    nx, ny = int(round(xmax / xs)), int(round(ymax / ys))
    W, H = nx * sc, ny * sc
    b = r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (sc, W, H)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (W + 0.5, tr(L, xlab))
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (H + 0.5, tr(L, ylab))
    for j in range(1, ny + 1):
        if j % yl == 0:
            b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {$%s$};' % (j * sc, g(j * ys))
    for i in range(1, nx + 1):
        if i % xl == 0:
            b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,0) {$%s$};' % (i * sc, g(i * xs))
    b += r'\node[below left,inner sep=1.5pt,font=\footnotesize] at (0,0) {0};'
    for pts, sty, lab, pos in lines:
        b += r'\draw[%s] %s;' % (sty, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
        if lab:
            x, y = pts[-1]
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), tr(L, lab))
    for x, y in marks:
        b += r'\fill (%.3f,%.3f) circle (1.6pt);' % (X(x), Y(y))
    return b


def graph(L, *a, **k):
    return PIC + graph_in(L, *a, **k) + END


def gfig(*a, **k):
    return {'fig_zh': graph('zh', *a, **k), 'fig_en': graph('en', *a, **k)}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def table(L, rows, hw=3.2, cw=1.9, rh=0.65):
    """rows: [(標題, [值...]), ...]；標題及值可為 (中, 英)。"""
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, tr(L, h))
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, tr(L, v))
    return b + END


def tfig(rows, **k):
    return {'fig_zh': table('zh', rows, **k), 'fig_en': table('en', rows, **k)}


def rot_arrow(cx, cy, r, a0=20, a1=80, cw=False):
    """轉動方向箭咀（圓弧）。"""
    if cw:
        a0, a1 = a1, a0
    return r'\draw[thick,-{Stealth[length=2.2mm]}] (%.3f,%.3f) arc[start angle=%d,end angle=%d,radius=%.3f];' % (
        cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)), a0, a1, r)


def tangent_pts(c1, r1, c2, r2):
    """兩圓外公切線的切點（上、下）。"""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    base = math.atan2(dy, dx)
    al = math.acos((r1 - r2) / d)
    out = []
    for s in (1, -1):
        a = base + s * al
        out.append(((c1[0] + r1 * math.cos(a), c1[1] + r1 * math.sin(a)), (c2[0] + r2 * math.cos(a), c2[1] + r2 * math.sin(a))))
    return out


def pulleys(L, r1, r2, lab1, lab2, d=4.6, names=None, cw=False):
    """皮帶連接的兩個滑輪（側視，不按比例）。"""
    c1, c2 = (0, 0), (d, 0)
    b = PIC
    for (p, q) in tangent_pts(c1, r1, c2, r2):
        b += r'\draw[line width=1.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (p[0], p[1], q[0], q[1])
    for c, r in ((c1, r1), (c2, r2)):
        b += r'\draw[line width=1.6pt] (%.3f,%.3f) circle (%.3f);' % (c[0], c[1], r)
        b += r'\draw[fill=gray!20] (%.3f,%.3f) circle (%.3f); \fill (%.3f,%.3f) circle (1.4pt);' % (c[0], c[1], r - 0.07, c[0], c[1])
    a1, a2 = math.radians(200), math.radians(-35)
    b += r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (%.3f,%.3f);' % (r1 * math.cos(a1), r1 * math.sin(a1))
    b += r'\node[left,inner sep=3pt] at (%.3f,%.3f) {%s};' % (-r1 - 0.05, r1 * math.sin(a1), lab1)
    b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,0) -- (%.3f,%.3f);' % (d, d + r2 * math.cos(a2), r2 * math.sin(a2))
    b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (d + r2 + 0.05, r2 * math.sin(a2), lab2)
    b += rot_arrow(0, 0, r1 + 0.3, 110, 160, cw)
    if names:
        b += r'\node[below] at (0,%.3f) {%s};' % (-r1 - 0.15, tr(L, names[0]))
        b += r'\node[below] at (%.3f,%.3f) {%s};' % (d, -r2 - 0.15, tr(L, names[1]))
    return b + END


def gear_path(cx, cy, N, rp, off=0.0, h=0.09):
    p = 360.0 / N
    pts = []
    for k in range(N):
        a = off + k * p
        for ang, rr in ((a - p / 4, rp - h), (a - p / 4, rp + h), (a + p / 4, rp + h), (a + p / 4, rp - h)):
            pts.append((cx + rr * math.cos(math.radians(ang)), cy + rr * math.sin(math.radians(ang))))
    return r'\draw[thick,fill=gray!15] %s -- cycle; \fill (%.3f,%.3f) circle (1.5pt);' % (
        ' -- '.join('(%.3f,%.3f)' % q for q in pts), cx, cy)


def gears(L, specs, k=0.045):
    """specs：[(名稱, 齒數)]；齒輪依次在一直線上嚙合。"""
    b = PIC
    x = 0.0
    prev = None
    for i, (nm, N) in enumerate(specs):
        rp = N * k
        if prev is not None:
            x += prev + rp
        off = 0.0 if i % 2 == 0 else 180.0 + 180.0 / N
        if i % 2 == 1 and N % 2 == 0:
            off = 180.0 / N
        b += gear_path(x, 0, N, rp, off)
        if i > 0 and rp < 0.6:
            b += r'\node[right,inner sep=3pt] at (%.3f,0) {%s};' % (x + rp + 0.12, tr(L, nm))
        else:
            b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x, rp + 0.12, tr(L, nm))
        prev = rp
    return b + END


def disc(L, pts, R=2.0, scale_lab=None, arrows=False, cw=False):
    """轉盤俯視圖。pts：[(標籤, r 佔 R 的比例, 角度)]。"""
    b = PIC + r'\draw[thick,fill=gray!10] (0,0) circle (%.2f); \fill (0,0) circle (1.6pt); \node[below left,inner sep=2pt] at (0,0) {O};' % R
    for lab, fr, ang in pts:
        x, y = fr * R * math.cos(math.radians(ang)), fr * R * math.sin(math.radians(ang))
        b += r'\draw[dashed] (0,0) -- (%.3f,%.3f); \fill (%.3f,%.3f) circle (2pt); \node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (
            x, y, x, y, 'above' if math.sin(math.radians(ang)) >= 0 else 'below', x, y, lab)
    b += rot_arrow(0, 0, R + 0.3, 30, 75, cw)
    if scale_lab:
        b += r'\node[right,inner sep=3pt] at (%.2f,%.2f) {%s};' % (R + 0.2, -R + 0.3, tr(L, scale_lab))
    return b + END


def arc_fig(L, R, ang, lab_r, lab_t):
    """圓周上由 P 至 Q 的弧（逆時針），中心角 ang（度）。"""
    b = PIC + r'\draw[thick] (0,0) circle (%.2f); \fill (0,0) circle (1.5pt); \node[below,inner sep=3pt] at (0,0) {O};' % R
    a0, a1 = -30, -30 + ang
    P = (R * math.cos(math.radians(a0)), R * math.sin(math.radians(a0)))
    Qp = (R * math.cos(math.radians(a1)), R * math.sin(math.radians(a1)))
    b += r'\draw (0,0) -- (%.3f,%.3f) (0,0) -- (%.3f,%.3f);' % (P + Qp)
    b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {P}; \node[above left,inner sep=2pt] at (%.3f,%.3f) {Q};' % (P + Qp)
    b += r'\fill (%.3f,%.3f) circle (2pt) (%.3f,%.3f) circle (2pt);' % (P + Qp)
    b += r'\draw[line width=1.6pt,-{Stealth[length=2.4mm]}] (%.3f,%.3f) arc[start angle=%d,end angle=%d,radius=%.2f];' % (
        P[0], P[1], a0, a0 + ang / 2, R)
    b += r'\draw[line width=1.6pt] (%.3f,%.3f) arc[start angle=%d,end angle=%d,radius=%.2f];' % (
        R * math.cos(math.radians(a0 + ang / 2)), R * math.sin(math.radians(a0 + ang / 2)), a0 + ang / 2, a1, R)
    b += r'\draw (%.3f,%.3f) arc[start angle=%d,end angle=%d,radius=0.45];' % (0.45 * math.cos(math.radians(a0)), 0.45 * math.sin(math.radians(a0)), a0, a1)
    b += r'\node at (%.3f,%.3f) {%s};' % (0.8 * math.cos(math.radians((a0 + a1) / 2)), 0.8 * math.sin(math.radians((a0 + a1) / 2)), lab_t)
    mx, my = 0.62 * P[0], 0.62 * P[1]
    b += r'\node[below left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (mx, my, lab_r)
    return b + END


CHECK = []
_rng = random.Random(9091)
_LETS = list('ABCD' * 13)[:50]
_rng.shuffle(_LETS)


def mc(diff, zh, en, correct, wrongs, calc_zh, calc_en, topic=None, letter=None, **kw):
    """wrongs：[(選項, 錯因中, 錯因英)]；選項可為 (中, 英)。解說自動加上各錯誤選項的字母。"""
    letter = letter or _LETS.pop(0)
    pos = 'ABCD'.index(letter)
    items = [w for w in wrongs]
    items.insert(pos, (correct, None, None))
    opts = [o for o, _, _ in items]
    wz = '；'.join('%s：%s' % ('ABCD'[i], rz) for i, (o, rz, re_) in enumerate(items) if rz)
    we = '; '.join('%s: %s' % ('ABCD'[i], re_) for i, (o, rz, re_) in enumerate(items) if re_)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic or T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': calc_zh + ('\\\\' + wz + '。' if wz else ''), 'why_en': calc_en + ('\\\\' + we + '.' if we else '')}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [tr('zh', o) for o in opts]
        d['opts_en'] = [tr('en', o) for o in opts]
        CHECK.append((d['opts_zh'], tr('zh', correct), letter))
        CHECK.append((d['opts_en'], tr('en', correct), letter))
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


def sq(diff, zh, en, parts, topic=None, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic or T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, topic=None, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic or T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def u(v, n, unit):
    return '%s %s' % (sf(v, n), unit)


Q = []

# =====================================================================
# 角速度與周期：MC（33）
# =====================================================================
# K1 易：弧度→度
th = 2.5
Q.append(mc(1, r'一件物體沿圓周轉過 2.5 rad 的角位移。以度計，這角位移是多少？',
    r'An object moves along a circle through an angular displacement of 2.5 rad. What is this angular displacement in degrees?',
    sf(th * 180 / PI, 3) + r'$^\circ$',
    [(sf(th * PI / 180, 3) + r'$^\circ$', r'把 rad 換成度時錯乘 $\dfrac{\pi}{180}$', r'multiplied by $\dfrac{\pi}{180}$ instead of $\dfrac{180}{\pi}$'),
     (g(th * 180) + r'$^\circ$', r'漏除 $\pi$', r'forgot to divide by $\pi$'),
     (sf(th * 360 / PI, 3) + r'$^\circ$', r'誤以為 $\pi$ rad $=360^\circ$', r'took $\pi$ rad as $360^\circ$')],
    r'$\pi$ rad $=180^\circ$，所以 $2.5$ rad $=2.5\times\dfrac{180^\circ}{\pi}=%s^\circ$。' % sf(th * 180 / PI, 3),
    r'$\pi$ rad $=180^\circ$, so $2.5$ rad $=2.5\times\dfrac{180^\circ}{\pi}=%s^\circ$.' % sf(th * 180 / PI, 3)))

# K2 易：度→弧度
Q.append(mc(1, r'一扇摺門由關上的位置轉開 $135^\circ$。以弧度計，門轉過的角位移是多少？',
    r'A folding door swings open through $135^\circ$ from its closed position. What is the angular displacement of the door in radians?',
    sf(135 * PI / 180, 3) + ' rad',
    [(sf(135 * 180 / PI, 3) + ' rad', r'錯乘 $\dfrac{180}{\pi}$', r'multiplied by $\dfrac{180}{\pi}$'),
     (sf(135 / 180, 2) + ' rad', r'漏乘 $\pi$', r'forgot the factor $\pi$'),
     (sf(135 * PI / 90, 3) + ' rad', r'誤以為 $\pi$ rad $=90^\circ$', r'took $\pi$ rad as $90^\circ$')],
    r'$135^\circ=135\times\dfrac{\pi}{180}=\dfrac{3\pi}{4}=%s$ rad。' % sf(135 * PI / 180, 3),
    r'$135^\circ=135\times\dfrac{\pi}{180}=\dfrac{3\pi}{4}=%s$ rad.' % sf(135 * PI / 180, 3)))

# K3 易：rpm → rad/s
w = 90 * 2 * PI / 60
Q.append(mc(1, r'一個陶藝轉盤以每分鐘 90 轉的轉速勻速轉動。轉盤的角速度是多少？',
    r'A potter’s wheel turns steadily at 90 revolutions per minute. What is the angular speed of the wheel?',
    u(w, 3, RS),
    [(u(90 * 2 * PI, 3, RS), r'未把「每分鐘」換成「每秒」', r'did not convert "per minute" to "per second"'),
     (u(1.5, 2, RS), r'只計算了每秒轉數，漏乘 $2\pi$', r'found the revolutions per second only, without $\times2\pi$'),
     (u(90 / 60 / (2 * PI), 3, RS), r'錯除 $2\pi$', r'divided by $2\pi$ instead of multiplying')],
    r'$f=\dfrac{90}{60}=1.5$ 轉每秒，$\omega=2\pi f=%s$ rad s$^{-1}$。' % sf(w, 3),
    r'$f=\dfrac{90}{60}=1.5$ rev per second, $\omega=2\pi f=%s$ rad s$^{-1}$.' % sf(w, 3)))

# K4 易：周期 → ω
Q.append(mc(1, r'商場的旋轉門每 8.0 s 勻速轉一圈。旋轉門的角速度是多少？',
    r'A revolving door in a shopping mall turns steadily, making one revolution every 8.0 s. What is its angular speed?',
    u(2 * PI / 8, 3, RS),
    [(u(2 * PI * 8, 3, RS), r'把 $\omega=\dfrac{2\pi}{T}$ 寫成 $2\pi T$', r'used $2\pi T$ instead of $\dfrac{2\pi}{T}$'),
     (u(1 / 8, 3, RS), r'只計算 $\dfrac{1}{T}$（頻率），漏乘 $2\pi$', r'found $\dfrac{1}{T}$ (the frequency) only'),
     (u(PI / 8, 3, RS), r'誤以為一圈是 $\pi$ rad', r'took one revolution as $\pi$ rad')],
    r'$\omega=\dfrac{2\pi}{T}=\dfrac{2\pi}{8.0}=%s$ rad s$^{-1}$。' % sf(2 * PI / 8, 3),
    r'$\omega=\dfrac{2\pi}{T}=\dfrac{2\pi}{8.0}=%s$ rad s$^{-1}$.' % sf(2 * PI / 8, 3)))

# K5 易：判斷題 勻速圓周運動
Q.append(mc(1, r'一件物體作勻速圓周運動。下列哪些物理量保持不變？\\(1) 速率\\(2) 角速度\\(3) 速度',
    r'An object is in uniform circular motion. Which of the following quantities remain constant?\\(1) speed\\(2) angular speed\\(3) velocity',
    st('12'),
    [(st('1'), r'角速度 $\omega=\dfrac{v}{r}$，$v$ 和 $r$ 不變，所以 $\omega$ 也不變', r'$\omega=\dfrac{v}{r}$ with $v$ and $r$ constant, so $\omega$ is also constant'),
     (st('13'), r'速度的方向不斷改變，所以速度不是不變的', r'the direction of the velocity keeps changing, so velocity is not constant'),
     (st('123'), r'同上，(3) 錯', r'as above, (3) is wrong')],
    r'勻速圓周運動中速率及角速度不變，但速度方向沿切線不斷改變。',
    r'In uniform circular motion the speed and angular speed are constant, but the direction of the velocity (along the tangent) keeps changing.'))

# K6 易：同一轉盤上兩點
Q.append(mc(1, r'一塊硬膠圓盤繞中心勻速轉動。P 點在圓盤邊緣，Q 點在 P 與中心的中點。下列哪一項正確？',
    r'A rigid plastic disc rotates steadily about its centre. Point P is on the rim and point Q is midway between P and the centre. Which of the following is correct?',
    ('P 和 Q 的角速度相同；P 的速率是 Q 的 2 倍', 'P and Q have the same angular speed; the speed of P is twice that of Q'),
    [(('P 和 Q 的速率相同；P 的角速度是 Q 的 2 倍', 'P and Q have the same speed; the angular speed of P is twice that of Q'),
      r'同一剛體上各點每轉一圈所需時間相同，所以角速度相同，速率不同', r'all points of a rigid body take the same time per revolution, so $\omega$ is the same, not $v$'),
     (('P 和 Q 的速率相同；P 的角速度是 Q 的一半', 'P and Q have the same speed; the angular speed of P is half that of Q'),
      r'誤以為速率相同，並由 $\omega=\dfrac{v}{r}$ 得出錯誤結論', r'wrongly assumed equal speeds and then used $\omega=\dfrac{v}{r}$'),
     (('P 和 Q 的角速度相同；P 的速率是 Q 的一半', 'P and Q have the same angular speed; the speed of P is half that of Q'),
      r'$v=r\omega$，半徑較大的 P 速率較大', r'$v=r\omega$, so P with the larger radius has the larger speed')],
    r'P 和 Q 轉一圈的時間相同，$\omega$ 相同；$v=r\omega$，$r_P=2r_Q$，所以 $v_P=2v_Q$。',
    r'P and Q take the same time per revolution, so $\omega$ is the same; $v=r\omega$ and $r_P=2r_Q$, so $v_P=2v_Q$.'))

# K7 中：時針角速度
wh = 2 * PI / (12 * 3600)
Q.append(mc(2, r'一個時鐘的時針勻速轉動。時針的角速度是多少？',
    r'The hour hand of a clock rotates steadily. What is the angular speed of the hour hand?',
    r'$%s$ rad s$^{-1}$' % sci(wh, 3),
    [(r'$%s$ rad s$^{-1}$' % sci(2 * PI / 86400, 3), r'誤以為時針 24 小時轉一圈', r'took the period of the hour hand as 24 h'),
     (r'$%s$ rad s$^{-1}$' % sci(2 * PI / 3600, 3), r'這是分針的角速度（周期 1 小時）', r'this is the angular speed of the minute hand (period 1 h)'),
     (r'$%s$ rad s$^{-1}$' % sci(2 * PI / 12, 3), r'周期以小時代入，未換成秒', r'used the period in hours without converting to seconds')],
    r'時針 12 小時轉一圈：$T=12\times3600=43\,200$ s，$\omega=\dfrac{2\pi}{T}=%s$ rad s$^{-1}$。' % sci(wh, 3),
    r'The hour hand makes one revolution in 12 h: $T=12\times3600=43\,200$ s, $\omega=\dfrac{2\pi}{T}=%s$ rad s$^{-1}$.' % sci(wh, 3)))

# K8 易：弧長
Q.append(mc(1, r'一名單車手沿半徑 50 m 的圓形單車徑行駛，轉過 1.2 rad 的角位移。他沿單車徑行駛了多少距離？',
    r'A cyclist rides along a circular cycle track of radius 50 m and turns through an angular displacement of 1.2 rad. How far does he travel along the track?',
    '60 m',
    [(sf(50 / 1.2, 3) + ' m', r'把 $s=r\theta$ 寫成 $\dfrac{r}{\theta}$', r'used $\dfrac{r}{\theta}$ instead of $r\theta$'),
     (sf(50 * 1.2 * PI / 180, 3) + ' m', r'把 1.2 rad 當作 $1.2^\circ$ 再換成弧度', r'treated 1.2 rad as $1.2^\circ$ and converted it'),
     (sf(2 * PI * 50 * 1.2, 3) + ' m', r'多乘了 $2\pi$', r'multiplied by an extra $2\pi$')],
    r'弧長 $s=r\theta=50\times1.2=60$ m（$\theta$ 必須以 rad 計）。',
    r'Arc length $s=r\theta=50\times1.2=60$ m ($\theta$ must be in rad).'))

# K9 中：旋轉餐廳
v = 2 * PI * 18 / (90 * 60)
Q.append(mc(2, r'某大廈頂層的旋轉餐廳每 90 分鐘勻速轉一圈。坐在窗邊的食客與轉軸相距 18 m。食客的速率是多少？',
    r'A revolving restaurant at the top of a building turns steadily, making one revolution every 90 minutes. A diner sitting by the window is 18 m from the axis. What is the speed of the diner?',
    u(v, 3, MS),
    [(u(2 * PI * 18 / 90, 3, MS), r'周期以分鐘代入，未換成秒', r'used the period in minutes'),
     (u(2 * PI / 5400, 3, MS), r'只計算了角速度 $\omega$，漏乘 $r$', r'found the angular speed $\omega$ only, without $\times r$'),
     (u(PI * 18 / 5400, 3, MS), r'誤以為一圈的距離是 $\pi r$', r'took the distance of one revolution as $\pi r$')],
    r'$T=90\times60=5400$ s，$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(18)}{5400}=%s$ m s$^{-1}$。' % sf(v, 3),
    r'$T=90\times60=5400$ s, $v=\dfrac{2\pi r}{T}=\dfrac{2\pi(18)}{5400}=%s$ m s$^{-1}$.' % sf(v, 3)))

# K10 易：車輪 ω
Q.append(mc(1, r'一輛汽車以 18 m s$^{-1}$ 在直路上行駛，車輪的半徑為 0.30 m。車輪不打滑，車輪邊緣相對車軸的速率等於汽車的速率。車輪繞車軸轉動的角速度是多少？',
    r'A car travels along a straight road at 18 m s$^{-1}$. The radius of each wheel is 0.30 m. The wheels do not slip, so the speed of the rim relative to the axle equals the speed of the car. What is the angular speed of a wheel about its axle?',
    u(60, 2, RS),
    [(u(18 * 0.3, 2, RS), r'把 $\omega=\dfrac{v}{r}$ 寫成 $vr$', r'used $vr$ instead of $\dfrac{v}{r}$'),
     (u(0.3 / 18, 3, RS), r'把 $\dfrac{v}{r}$ 倒轉', r'inverted $\dfrac{v}{r}$'),
     (u(60 / (2 * PI), 3, RS), r'這是每秒轉數，不是角速度', r'this is the number of revolutions per second, not $\omega$')],
    r'$\omega=\dfrac{v}{r}=\dfrac{18}{0.30}=60$ rad s$^{-1}$。',
    r'$\omega=\dfrac{v}{r}=\dfrac{18}{0.30}=60$ rad s$^{-1}$.'))

# K11 中：ω → rpm
w = 25.0
Q.append(mc(2, r'一台旋轉塗膜機的轉盤以角速度 25 rad s$^{-1}$ 勻速轉動。轉盤每分鐘轉多少圈？',
    r'The turntable of a spin-coating machine rotates steadily at an angular speed of 25 rad s$^{-1}$. How many revolutions does it make per minute?',
    sf(w * 60 / (2 * PI), 3),
    [(g(w * 60), r'把 rad 當作「圈」，漏除 $2\pi$', r'treated rad as revolutions, without $\div2\pi$'),
     (sf(w / (2 * PI), 3), r'這是每秒轉數，未乘 60', r'this is revolutions per second, not per minute'),
     (sf(w * 2 * PI, 3), r'錯乘 $2\pi$', r'multiplied by $2\pi$ instead of dividing')],
    r'每秒轉數 $f=\dfrac{\omega}{2\pi}=\dfrac{25}{2\pi}=%s$，每分鐘轉數 $=60f=%s$。' % (sf(w / (2 * PI), 3), sf(w * 60 / (2 * PI), 3)),
    r'Revolutions per second $f=\dfrac{\omega}{2\pi}=\dfrac{25}{2\pi}=%s$; per minute $=60f=%s$.' % (sf(w / (2 * PI), 3), sf(w * 60 / (2 * PI), 3))))

# K12 中：同一轉盤 v 及 ω 之比
Q.append(mc(2, r'一台旋轉壽司輸送轉盤（可視為圓盤）繞中心勻速轉動。碟 X 和碟 Y 分別與中心相距 0.40 m 和 1.20 m。X 和 Y 的速率之比 $v_X:v_Y$ 及角速度之比 $\omega_X:\omega_Y$ 分別是多少？',
    r'A circular rotating food platform turns steadily about its centre. Plates X and Y are 0.40 m and 1.20 m from the centre respectively. What are the ratio of speeds $v_X:v_Y$ and the ratio of angular speeds $\omega_X:\omega_Y$?',
    (r'$v_X:v_Y=1:3$，$\omega_X:\omega_Y=1:1$', r'$v_X:v_Y=1:3$, $\omega_X:\omega_Y=1:1$'),
    [((r'$v_X:v_Y=1:1$，$\omega_X:\omega_Y=3:1$', r'$v_X:v_Y=1:1$, $\omega_X:\omega_Y=3:1$'), r'誤以為各點速率相同', r'wrongly assumed equal speeds'),
     ((r'$v_X:v_Y=3:1$，$\omega_X:\omega_Y=1:1$', r'$v_X:v_Y=3:1$, $\omega_X:\omega_Y=1:1$'), r'把 $v\propto r$ 的比倒轉', r'inverted the ratio $v\propto r$'),
     ((r'$v_X:v_Y=1:3$，$\omega_X:\omega_Y=1:3$', r'$v_X:v_Y=1:3$, $\omega_X:\omega_Y=1:3$'), r'同一轉盤上各點角速度相同', r'all points on the platform have the same $\omega$')],
    r'同一轉盤 $\omega$ 相同；$v=r\omega\propto r$，$v_X:v_Y=0.40:1.20=1:3$。',
    r'Same platform, so $\omega$ is the same; $v=r\omega\propto r$, $v_X:v_Y=0.40:1.20=1:3$.'))

# K13 中：皮帶滑輪
w1 = 600 * 2 * PI / 60
w2 = w1 * 4.0 / 10.0
Q.append(mc(2, r'下圖顯示一個電動機的滑輪 A 以皮帶帶動滑輪 B（不按比例）。A 和 B 的半徑分別為 4.0 cm 和 10 cm。A 以每分鐘 600 轉的轉速勻速轉動，皮帶不打滑。B 的角速度是多少？',
    r'The figure (not to scale) shows pulley A of a motor driving pulley B by a belt. The radii of A and B are 4.0 cm and 10 cm respectively. A rotates steadily at 600 revolutions per minute and the belt does not slip. What is the angular speed of B?',
    u(w2, 3, RS),
    [(u(w1 * 10 / 4, 3, RS), r'把半徑比倒轉（較大的滑輪應轉得較慢）', r'inverted the radius ratio (the larger pulley turns more slowly)'),
     (u(w1, 3, RS), r'誤以為兩個滑輪角速度相同；其實是邊緣速率相同', r'assumed equal angular speeds; it is the rim speeds that are equal'),
     (u(600 * 4 / 10 / 60, 2, RS), r'這是 B 每秒的轉數，漏乘 $2\pi$', r'this is the revolutions per second of B, without $\times2\pi$')],
    r'$\omega_A=\dfrac{600\times2\pi}{60}=%s$ rad s$^{-1}$；皮帶不打滑，邊緣速率相同：$r_A\omega_A=r_B\omega_B$，$\omega_B=%s\times\dfrac{4.0}{10}=%s$ rad s$^{-1}$。' % (sf(w1, 3), sf(w1, 3), sf(w2, 3)),
    r'$\omega_A=\dfrac{600\times2\pi}{60}=%s$ rad s$^{-1}$; no slipping, so the rim speeds are equal: $r_A\omega_A=r_B\omega_B$, $\omega_B=%s\times\dfrac{4.0}{10}=%s$ rad s$^{-1}$.' % (sf(w1, 3), sf(w1, 3), sf(w2, 3)),
    **figs(pulleys, 0.7, 1.4, '4.0 cm', '10 cm', names=(('A', 'A'), ('B', 'B')))))

# K14 難：單車齒輪
f_p, rc, rs, rw = 1.2, 0.10, 0.040, 0.33
ws = 2 * PI * f_p * rc / rs
vb = ws * rw
Q.append(mc(3, r'一輛單車的前鏈輪半徑為 10 cm，後飛輪半徑為 4.0 cm，後輪半徑為 0.33 m。後飛輪與後輪一同轉動。騎單車的人每秒踩 1.2 圈（前鏈輪每秒轉 1.2 圈），鏈條不打滑。單車的速率是多少？',
    r'The front chainring of a bicycle has a radius of 10 cm, the rear sprocket has a radius of 4.0 cm and the rear wheel has a radius of 0.33 m. The rear sprocket turns together with the rear wheel. The rider pedals at 1.2 revolutions per second (the chainring makes 1.2 revolutions per second) and the chain does not slip. What is the speed of the bicycle?',
    u(vb, 3, MS),
    [(u(2 * PI * f_p * rw, 3, MS), r'漏了鏈輪與飛輪的半徑比，誤以為後輪與前鏈輪角速度相同', r'ignored the chainring-to-sprocket ratio and took the wheel’s $\omega$ equal to the chainring’s'),
     (u(2 * PI * f_p * rs / rc * rw, 3, MS), r'把半徑比倒轉', r'inverted the radius ratio'),
     (u(2 * PI * f_p * rc, 3, MS), r'這只是鏈條的速率', r'this is only the speed of the chain')],
    r'鏈條速率 $=2\pi(1.2)(0.10)=%s$ m s$^{-1}$；飛輪 $\omega=\dfrac{%s}{0.040}=%s$ rad s$^{-1}$；單車速率 $=\omega r_\text{輪}=%s\times0.33=%s$ m s$^{-1}$。' % (sf(2 * PI * f_p * rc, 3), sf(2 * PI * f_p * rc, 3), sf(ws, 3), sf(ws, 3), sf(vb, 3)),
    r'Chain speed $=2\pi(1.2)(0.10)=%s$ m s$^{-1}$; sprocket $\omega=\dfrac{%s}{0.040}=%s$ rad s$^{-1}$; bicycle speed $=\omega r_\text{wheel}=%s\times0.33=%s$ m s$^{-1}$.' % (sf(2 * PI * f_p * rc, 3), sf(2 * PI * f_p * rc, 3), sf(ws, 3), sf(ws, 3), sf(vb, 3))))

# K15 中：θ–t 線圖求 T
w = 10 / 4
Q.append(mc(2, r'一個風車的葉片勻速轉動。下圖顯示葉片轉過的角位移 $\theta$ 隨時間 $t$ 的變化。葉片的周期是多少？',
    r'The blades of a windmill rotate steadily. The graph shows how the angular displacement $\theta$ of the blades varies with time $t$. What is the period of the blades?',
    u(2 * PI / w, 3, 's'),
    [(u(1 / w, 2, 's'), r'把 $T$ 當作 $\dfrac{1}{\omega}$，漏乘 $2\pi$', r'took $T$ as $\dfrac{1}{\omega}$, without $2\pi$'),
     (u(w / (2 * PI), 3, 's'), r'這是 $\dfrac{\omega}{2\pi}$（頻率的數值），不是周期', r'this is $\dfrac{\omega}{2\pi}$ (the frequency), not the period'),
     (u(4, 2, 's'), r'只讀取了線圖上的時間，沒有計算', r'just read a time from the graph')],
    r'斜率 $\omega=\dfrac{10}{4.0}=2.5$ rad s$^{-1}$，$T=\dfrac{2\pi}{\omega}=%s$ s。' % sf(2 * PI / w, 3),
    r'Slope $\omega=\dfrac{10}{4.0}=2.5$ rad s$^{-1}$, $T=\dfrac{2\pi}{\omega}=%s$ s.' % sf(2 * PI / w, 3),
    **gfig(5, 12, 0.5, 1, lines=[([(0, 0), (4.8, 12)], 'very thick', None, None)], xlab=r'$t$ / s', ylab=r'$\theta$ / rad', xl=2, yl=2, marks=[(4, 10)])))

# K16 中：博物館旋轉展覽台 ω（周期以小時給出）
Tm = 2.5 * 3600
Q.append(mc(2, r'某博物館的旋轉展覽台每 2.5 小時勻速轉一圈。展覽台的角速度是多少？',
    r'A rotating exhibition platform in a museum turns steadily, making one revolution every 2.5 hours. What is the angular speed of the platform?',
    r'$%s$ rad s$^{-1}$' % sci(2 * PI / Tm, 3),
    [(u(2 * PI / 2.5, 3, RS), r'周期以小時代入', r'used the period in hours'),
     (r'$%s$ rad s$^{-1}$' % sci(2 * PI / 150, 3), r'周期以分鐘代入', r'used the period in minutes'),
     (r'$%s$ rad s$^{-1}$' % sci(1 / Tm, 3), r'漏乘 $2\pi$', r'missed the factor $2\pi$')],
    r'$T=2.5\times3600=9000$ s，$\omega=\dfrac{2\pi}{T}=%s$ rad s$^{-1}$。' % sci(2 * PI / Tm, 3),
    r'$T=2.5\times3600=9000$ s, $\omega=\dfrac{2\pi}{T}=%s$ rad s$^{-1}$.' % sci(2 * PI / Tm, 3)))

# K17 中：分針與時針針尖速率之比
Q.append(mc(2, r'一個時鐘的分針長 9.0 cm，時針長 6.0 cm。分針針尖與時針針尖的速率之比是多少？',
    r'The minute hand of a clock is 9.0 cm long and the hour hand is 6.0 cm long. What is the ratio of the speed of the tip of the minute hand to that of the hour hand?',
    '18 : 1',
    [('12 : 1', r'只考慮了角速度之比，漏了長度', r'considered only the ratio of angular speeds, not the lengths'),
     ('8 : 1', r'把長度之比倒轉（$12\times\dfrac{6}{9}$）', r'inverted the length ratio ($12\times\dfrac{6}{9}$)'),
     ('3 : 2', r'只考慮了長度之比', r'considered only the ratio of lengths')],
    r'$\omega_\text{分}:\omega_\text{時}=12:1$（周期 1 h 與 12 h）；$v=r\omega$：$\dfrac{v_\text{分}}{v_\text{時}}=12\times\dfrac{9.0}{6.0}=18$。',
    r'$\omega_\text{min}:\omega_\text{hr}=12:1$ (periods 1 h and 12 h); $v=r\omega$: $\dfrac{v_\text{min}}{v_\text{hr}}=12\times\dfrac{9.0}{6.0}=18$.'))

# K18 中：小型賽車一圈時間
Q.append(mc(2, r'一架小型賽車（go-kart）以勻速率 10 m s$^{-1}$ 沿半徑 25 m 的圓形賽道行駛。賽車行駛一圈需時多少？',
    r'A go-kart travels at a constant speed of 10 m s$^{-1}$ round a circular track of radius 25 m. How long does it take to complete one lap?',
    u(2 * PI * 25 / 10, 3, 's'),
    [(u(25 / 10, 2, 's'), r'這是 $\dfrac{r}{v}=\dfrac{1}{\omega}$，漏乘 $2\pi$', r'this is $\dfrac{r}{v}=\dfrac{1}{\omega}$, without $2\pi$'),
     (u(PI * 25 / 10, 3, 's'), r'誤以為一圈的距離是 $\pi r$', r'took one lap as $\pi r$'),
     (u(10 / (2 * PI * 25), 3, 's'), r'這是每秒圈數（頻率），不是周期', r'this is the number of laps per second (frequency)')],
    r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(25)}{10}=%s$ s。' % sf(2 * PI * 25 / 10, 3),
    r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(25)}{10}=%s$ s.' % sf(2 * PI * 25 / 10, 3)))

# K19 中：旋轉舞台角位移（度）
th = 0.20 * 30
Q.append(mc(2, r'劇場的旋轉舞台以角速度 0.20 rad s$^{-1}$ 勻速轉動。30 s 內舞台轉過多少度？',
    r'A revolving stage in a theatre rotates steadily at an angular speed of 0.20 rad s$^{-1}$. Through how many degrees does the stage turn in 30 s?',
    sf(th * 180 / PI, 3) + r'$^\circ$',
    [(sf(th, 2) + r'$^\circ$', r'這是以 rad 計的角位移，未換成度', r'this is the angle in rad, not converted to degrees'),
     (sf(th * PI / 180, 3) + r'$^\circ$', r'換算時錯乘 $\dfrac{\pi}{180}$', r'multiplied by $\dfrac{\pi}{180}$ when converting'),
     (sf(th * 360 / PI, 3) + r'$^\circ$', r'誤以為 $\pi$ rad $=360^\circ$', r'took $\pi$ rad as $360^\circ$')],
    r'$\theta=\omega t=0.20\times30=6.0$ rad $=6.0\times\dfrac{180^\circ}{\pi}=%s^\circ$。' % sf(th * 180 / PI, 3),
    r'$\theta=\omega t=0.20\times30=6.0$ rad $=6.0\times\dfrac{180^\circ}{\pi}=%s^\circ$.' % sf(th * 180 / PI, 3)))

# K20 中：兩條跑道
r1, r2, t = 36.5, 37.7, 11.5
dv = PI * (r2 - r1) / t
Q.append(mc(2, r'在田徑場的彎道上，甲在內線跑（半徑 36.5 m），乙在外線跑（半徑 37.7 m）。兩人都用 11.5 s 以勻速率跑完半個圓周的彎道。乙的速率比甲的速率大多少？',
    r'On the bend of an athletics track, runner X runs in an inner lane (radius 36.5 m) and runner Y in an outer lane (radius 37.7 m). Each runs the semicircular bend at constant speed in 11.5 s. By how much is the speed of Y greater than that of X?',
    u(dv, 2, MS),
    [(u(2 * PI * (r2 - r1) / t, 2, MS), r'誤以為彎道是一整個圓周', r'took the bend as a full circle'),
     (u((r2 - r1) / t, 2, MS), r'只用了半徑之差，漏乘 $\pi$', r'used only the difference in radii, without $\times\pi$'),
     (u(0, 1, MS), r'兩人角速度相同，但半徑不同，速率不同', r'they have the same $\omega$ but different radii, so different speeds')],
    r'半個圓周的距離為 $\pi r$：$\Delta v=\dfrac{\pi(37.7-36.5)}{11.5}=%s$ m s$^{-1}$。' % sf(dv, 2),
    r'Half a circle has length $\pi r$: $\Delta v=\dfrac{\pi(37.7-36.5)}{11.5}=%s$ m s$^{-1}$.' % sf(dv, 2)))

# K21 難：齒輪
wB = 150 * 24 / 60 * 2 * PI / 60
Q.append(mc(3, r'下圖中，有 24 齒的齒輪 A 與有 60 齒的齒輪 B 互相嚙合（齒輪的半徑與齒數成正比）。A 以每分鐘 150 轉的轉速勻速轉動。B 的角速度是多少？',
    r'In the figure, gear A with 24 teeth meshes with gear B with 60 teeth (the radius of a gear is proportional to its number of teeth). A rotates steadily at 150 revolutions per minute. What is the angular speed of B?',
    u(wB, 3, RS),
    [(u(150 * 60 / 24 * 2 * PI / 60, 3, RS), r'把齒數比倒轉', r'inverted the ratio of teeth'),
     (u(150 * 2 * PI / 60, 3, RS), r'誤以為兩齒輪角速度相同', r'assumed both gears have the same $\omega$'),
     (u(150 * 24 / 60, 2, RS), r'這是 B 每分鐘的轉數，未換成 rad s$^{-1}$', r'this is the rpm of B, not converted to rad s$^{-1}$')],
    r'嚙合處速率相同：$r_A\omega_A=r_B\omega_B$，$B$ 每分鐘轉 $150\times\dfrac{24}{60}=60$ 轉，$\omega_B=\dfrac{60\times2\pi}{60}=%s$ rad s$^{-1}$。' % sf(wB, 3),
    r'The meshing teeth move at the same speed: $r_A\omega_A=r_B\omega_B$, so B turns at $150\times\dfrac{24}{60}=60$ rev min$^{-1}$, $\omega_B=\dfrac{60\times2\pi}{60}=%s$ rad s$^{-1}$.' % sf(wB, 3),
    **figs(gears, [(('A（24 齒）', 'A (24 teeth)'), 24), (('B（60 齒）', 'B (60 teeth)'), 60)])))

# K22 中：判斷題 ω=2πf 等
Q.append(mc(2, r'一個輪以固定轉速轉動。下列哪些有關輪邊緣上一點的陳述是正確的？\\(1) 角速度 $\omega=2\pi f$，其中 $f$ 是每秒轉數。\\(2) 若改用半徑加倍的輪而轉速不變，邊緣上一點的速率加倍。\\(3) 該點速率的單位是 rad s$^{-1}$。',
    r'A wheel rotates at a constant rate. Which of the following statements about a point on its rim are correct?\\(1) The angular speed $\omega=2\pi f$, where $f$ is the number of revolutions per second.\\(2) If a wheel of twice the radius is used at the same rate of rotation, the speed of a point on the rim is doubled.\\(3) The unit of the speed of the point is rad s$^{-1}$.',
    st('12'),
    [(st('1'), r'$v=r\omega$，$\omega$ 不變時 $v\propto r$，(2) 正確', r'$v=r\omega$; with $\omega$ unchanged $v\propto r$, so (2) is correct'),
     (st('23'), r'(1) 正確而 (3) 錯', r'(1) is correct and (3) is wrong'),
     (st('123'), r'速率的單位是 m s$^{-1}$，rad s$^{-1}$ 是角速度的單位', r'speed is in m s$^{-1}$; rad s$^{-1}$ is the unit of angular speed')],
    r'每轉一圈轉過 $2\pi$ rad，所以 $\omega=2\pi f$；$v=r\omega$。',
    r'Each revolution is $2\pi$ rad, so $\omega=2\pi f$; $v=r\omega$.'))

# K23 難：時針分針重合
t = 60 * 12 / 11
Q.append(mc(3, r'一個時鐘的時針和分針在 12:00 時重疊。兩枝針之後第一次再重疊，相隔多少分鐘？',
    r'The hour hand and the minute hand of a clock overlap at 12:00. After how many minutes do they next overlap?',
    sf(t, 3),
    [('60.0', r'忽略了時針在這段時間也在轉動', r'ignored that the hour hand also turns during this time'),
     (sf(60 * 12 / 13, 3), r'把兩枝針的角速度相加，應相減', r'added the angular speeds instead of subtracting'),
     ('720', r'這是時針的周期', r'this is the period of the hour hand')],
    r'分針要比時針多轉 $2\pi$：$(\omega_\text{分}-\omega_\text{時})t=2\pi$，$\left(\dfrac{2\pi}{60}-\dfrac{2\pi}{720}\right)t=2\pi$，$t=\dfrac{720}{11}=%s$ min。' % sf(t, 3),
    r'The minute hand must gain $2\pi$ on the hour hand: $(\omega_\text{min}-\omega_\text{hr})t=2\pi$, $\left(\dfrac{2\pi}{60}-\dfrac{2\pi}{720}\right)t=2\pi$, $t=\dfrac{720}{11}=%s$ min.' % sf(t, 3)))

# K24 中：車輪轉數 → 車速
v = 2 * PI * 0.32 * 500 / 60
Q.append(mc(2, r'一輛汽車的車輪半徑為 0.32 m。汽車在直路上勻速行駛時，車輪每分鐘轉 500 轉，車輪不打滑。汽車的速率是多少？',
    r'The wheels of a car have a radius of 0.32 m. When the car travels steadily along a straight road, each wheel makes 500 revolutions per minute without slipping. What is the speed of the car?',
    u(v, 3, MS),
    [(u(0.32 * 500 / 60, 3, MS), r'漏乘 $2\pi$', r'missed the factor $2\pi$'),
     (u(PI * 0.32 * 500 / 60, 3, MS), r'誤以為車輪轉一圈汽車前進 $\pi r$', r'took the distance per revolution as $\pi r$'),
     (u(2 * PI * 0.32 * 500, 3, MS), r'未把每分鐘換成每秒', r'did not convert per minute to per second')],
    r'每轉一圈前進 $2\pi r$：$v=\dfrac{2\pi(0.32)(500)}{60}=%s$ m s$^{-1}$。' % sf(v, 3),
    r'Each revolution moves the car $2\pi r$: $v=\dfrac{2\pi(0.32)(500)}{60}=%s$ m s$^{-1}$.' % sf(v, 3)))

# K25 易：頻率 → ω
Q.append(mc(1, r'一個玩具陀螺每秒轉 5.0 圈。陀螺的角速度是多少？',
    r'A toy top spins at 5.0 revolutions per second. What is the angular speed of the top?',
    u(2 * PI * 5, 3, RS),
    [(u(5, 2, RS), r'把「圈」當作 rad', r'treated revolutions as radians'),
     (u(5 / (2 * PI), 3, RS), r'錯除 $2\pi$', r'divided by $2\pi$'),
     (u(2 * PI / 5, 3, RS), r'把每秒轉數當作周期', r'took the revolutions per second as the period')],
    r'$\omega=2\pi f=2\pi(5.0)=%s$ rad s$^{-1}$。' % sf(2 * PI * 5, 3),
    r'$\omega=2\pi f=2\pi(5.0)=%s$ rad s$^{-1}$.' % sf(2 * PI * 5, 3)))

# K26 中：v–r 線圖求轉速
w = 3.0 / 0.20
Q.append(mc(2, r'一塊圓盤繞中心勻速轉動。下圖顯示圓盤上各點的速率 $v$ 與該點和中心的距離 $r$ 的關係。圓盤每分鐘轉多少圈？',
    r'A disc rotates steadily about its centre. The graph shows how the speed $v$ of a point on the disc varies with its distance $r$ from the centre. How many revolutions does the disc make per minute?',
    sf(w * 60 / (2 * PI), 3),
    [(sf(w, 2), r'這是角速度（rad s$^{-1}$）', r'this is the angular speed in rad s$^{-1}$'),
     (g(w * 60), r'把 rad 當作圈，漏除 $2\pi$', r'treated rad as revolutions, without $\div2\pi$'),
     (sf(w / (2 * PI), 3), r'這是每秒轉數', r'this is the number of revolutions per second')],
    r'斜率 $=\omega=\dfrac{3.0}{0.20}=15$ rad s$^{-1}$；每分鐘轉數 $=\dfrac{15}{2\pi}\times60=%s$。' % sf(w * 60 / (2 * PI), 3),
    r'Slope $=\omega=\dfrac{3.0}{0.20}=15$ rad s$^{-1}$; revolutions per minute $=\dfrac{15}{2\pi}\times60=%s$.' % sf(w * 60 / (2 * PI), 3),
    **gfig(0.25, 3.5, 0.025, 0.25, lines=[([(0, 0), (0.2333, 3.5)], 'very thick', None, None)],
           xlab=r'$r$ / m', ylab=r'$v$ / m s$^{-1}$', xl=2, yl=2, marks=[(0.20, 3.0)])))

# K27 難：繩長減半、周期不變
Q.append(mc(3, r'一個繫於繩端的小球在光滑水平桌面上作勻速圓周運動，每 1.25 s 轉一圈。把繩的長度減至一半，並保持每 1.25 s 轉一圈。與改變前比較，下列哪些陳述是正確的？\\(1) 小球的角速度不變。\\(2) 小球的速率減至一半。\\(3) 小球在 10 s 內轉過的圈數不變。',
    r'A small ball tied to a string moves in uniform circular motion on a smooth horizontal table, making one revolution every 1.25 s. The string is shortened to half its length and the ball still makes one revolution every 1.25 s. Compared with before, which of the following statements are correct?\\(1) The angular speed of the ball is unchanged.\\(2) The speed of the ball is halved.\\(3) The number of revolutions made by the ball in 10 s is unchanged.',
    st('123'),
    [(st('1'), r'$v=r\omega$，$r$ 減半而 $\omega$ 不變，$v$ 減半；周期不變，10 s 內圈數也不變', r'$v=r\omega$: $r$ halved with $\omega$ unchanged gives $v$ halved; the period is unchanged so the number of revolutions in 10 s is unchanged'),
     (st('12'), r'周期不變，10 s 內轉 $\dfrac{10}{1.25}=8$ 圈，(3) 也正確', r'the period is unchanged, so it still makes $\dfrac{10}{1.25}=8$ revolutions; (3) is also correct'),
     (st('13'), r'(2) 也正確', r'(2) is also correct')],
    r'$\omega=\dfrac{2\pi}{T}$ 只取決於周期，所以不變；$v=r\omega$ 隨 $r$ 減半；圈數 $=\dfrac{t}{T}$ 不變。',
    r'$\omega=\dfrac{2\pi}{T}$ depends only on the period, so it is unchanged; $v=r\omega$ is halved with $r$; the number of revolutions $=\dfrac{t}{T}$ is unchanged.'))

# K28 易：旋轉木馬內外兩匹馬
Q.append(mc(1, r'遊樂場的旋轉木馬勻速轉動。木馬 X 與轉軸相距 6.0 m，速率為 1.8 m s$^{-1}$。木馬 Y 與轉軸相距 4.0 m。Y 的速率是多少？',
    r'A carousel in an amusement park rotates steadily. Horse X is 6.0 m from the axis and moves at 1.8 m s$^{-1}$. Horse Y is 4.0 m from the axis. What is the speed of Y?',
    u(1.2, 2, MS),
    [(u(1.8 * 6 / 4, 2, MS), r'把半徑比倒轉', r'inverted the radius ratio'),
     (u(1.8, 2, MS), r'誤以為同一旋轉木馬上各點速率相同', r'assumed all points on the carousel have the same speed'),
     (u(1.8 / 6, 2, MS), r'這是角速度的數值（rad s$^{-1}$）', r'this is the value of the angular speed (rad s$^{-1}$)')],
    r'$\omega=\dfrac{1.8}{6.0}=0.30$ rad s$^{-1}$，$v_Y=r\omega=4.0\times0.30=1.2$ m s$^{-1}$。',
    r'$\omega=\dfrac{1.8}{6.0}=0.30$ rad s$^{-1}$, $v_Y=r\omega=4.0\times0.30=1.2$ m s$^{-1}$.'))

# K29 中：車輪直徑 → rpm
w = 20 / 0.32
Q.append(mc(2, r'一輛電單車以 20 m s$^{-1}$ 行駛，車輪的直徑為 0.64 m，車輪不打滑。車輪每分鐘轉多少圈？',
    r'A motorcycle travels at 20 m s$^{-1}$. The diameter of each wheel is 0.64 m and the wheels do not slip. How many revolutions does each wheel make per minute?',
    sf(w * 60 / (2 * PI), 3),
    [(sf(20 / 0.64 * 60 / (2 * PI), 3), r'把直徑當作半徑', r'used the diameter as the radius'),
     (sf(w, 3), r'這是角速度（rad s$^{-1}$）', r'this is the angular speed in rad s$^{-1}$'),
     (sf(w * 60, 3), r'漏除 $2\pi$', r'missed dividing by $2\pi$')],
    r'$r=0.32$ m，$\omega=\dfrac{20}{0.32}=%s$ rad s$^{-1}$；每分鐘轉數 $=\dfrac{%s\times60}{2\pi}=%s$。' % (sf(w, 3), sf(w, 3), sf(w * 60 / (2 * PI), 3)),
    r'$r=0.32$ m, $\omega=\dfrac{20}{0.32}=%s$ rad s$^{-1}$; revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$.' % (sf(w, 3), sf(w, 3), sf(w * 60 / (2 * PI), 3))))

# K30 中：角度每秒 → ω
w = 1500 * PI / 180 / 0.5
Q.append(mc(2, r'陀螺上的一個記號在 0.50 s 內轉過 $1500^\circ$。陀螺的角速度是多少？',
    r'A mark on a spinning top turns through $1500^\circ$ in 0.50 s. What is the angular speed of the top?',
    u(w, 3, RS),
    [(u(3000, 3, RS), r'這是以度每秒計的值，未換成 rad', r'this is the value in degrees per second'),
     (u(1500 * PI / 180 * 0.5, 3, RS), r'錯乘時間，應除以時間', r'multiplied by the time instead of dividing'),
     (u(1500 / 360 / 0.5, 3, RS), r'這是每秒轉數', r'this is the number of revolutions per second')],
    r'$1500^\circ=1500\times\dfrac{\pi}{180}=%s$ rad，$\omega=\dfrac{%s}{0.50}=%s$ rad s$^{-1}$。' % (sf(1500 * PI / 180, 3), sf(1500 * PI / 180, 3), sf(w, 3)),
    r'$1500^\circ=1500\times\dfrac{\pi}{180}=%s$ rad, $\omega=\dfrac{%s}{0.50}=%s$ rad s$^{-1}$.' % (sf(1500 * PI / 180, 3), sf(1500 * PI / 180, 3), sf(w, 3))))

# K31 難：兩名跑手套圈
L = 2 * PI * 40
Q.append(mc(3, r'甲和乙同時由同一點出發，沿半徑 40 m 的圓形跑道向同一方向跑，速率分別為 5.0 m s$^{-1}$ 和 4.0 m s$^{-1}$。甲第一次追上乙（比乙多跑一圈）需時多少？',
    r'X and Y start together from the same point and run in the same direction round a circular track of radius 40 m, at speeds of 5.0 m s$^{-1}$ and 4.0 m s$^{-1}$ respectively. How long does it take X to catch up with Y for the first time (one lap ahead)?',
    u(L / 1.0, 3, 's'),
    [(u(L / 9.0, 3, 's'), r'把兩人速率相加，那是相向而跑的情況', r'added the speeds; that applies to running in opposite directions'),
     (u(L / 5.0, 3, 's'), r'這是甲跑一圈的時間', r'this is the time for X to run one lap'),
     (u(L / 4.0, 3, 's'), r'這是乙跑一圈的時間', r'this is the time for Y to run one lap')],
    r'甲要比乙多跑一圈 $2\pi(40)=%s$ m，相對速率 $1.0$ m s$^{-1}$：$t=%s$ s。' % (sf(L, 3), sf(L, 3)),
    r'X must run one more lap, $2\pi(40)=%s$ m, at a relative speed of $1.0$ m s$^{-1}$: $t=%s$ s.' % (sf(L, 3), sf(L, 3))))

# K32 中：轉 90° 所需時間
Q.append(mc(2, r'一個監察鏡頭的雲台以角速度 0.50 rad s$^{-1}$ 勻速轉動。鏡頭轉過 $90^\circ$ 需時多少？',
    r'The mount of a surveillance camera rotates steadily at an angular speed of 0.50 rad s$^{-1}$. How long does the camera take to turn through $90^\circ$?',
    u(PI / 2 / 0.5, 3, 's'),
    [(u(90 / 0.5, 3, 's'), r'角度未換成 rad', r'did not convert the angle to rad'),
     (u(2 * PI / 0.5, 3, 's'), r'這是轉一整圈的時間', r'this is the time for a full revolution'),
     (u(PI / 2 * 0.5, 3, 's'), r'錯乘 $\omega$', r'multiplied by $\omega$ instead of dividing')],
    r'$90^\circ=\dfrac{\pi}{2}$ rad，$t=\dfrac{\theta}{\omega}=\dfrac{\pi/2}{0.50}=%s$ s。' % sf(PI / 2 / 0.5, 3),
    r'$90^\circ=\dfrac{\pi}{2}$ rad, $t=\dfrac{\theta}{\omega}=\dfrac{\pi/2}{0.50}=%s$ s.' % sf(PI / 2 / 0.5, 3)))

# K33 難：燈塔光束在遠處懸崖上的光點
w = 4 * 2 * PI / 60
Q.append(mc(3, r'燈塔頂部的燈以每分鐘 4.0 轉的轉速在水平面上勻速轉動。光束掃過 2.0 km 外的一個懸崖，懸崖的面與光束大致垂直。光點在懸崖上移動的速率大約是多少？',
    r'The lamp at the top of a lighthouse rotates steadily in a horizontal plane at 4.0 revolutions per minute. Its beam sweeps across a cliff 2.0 km away, with the cliff face roughly perpendicular to the beam. What is the approximate speed of the light spot moving across the cliff?',
    u(2000 * w, 3, MS),
    [(u(2000 * 4 / 60, 3, MS), r'漏乘 $2\pi$', r'missed the factor $2\pi$'),
     (u(2 * w, 3, MS), r'距離以 km 代入', r'used the distance in km'),
     (u(2000 * 4 * 2 * PI, 3, MS), r'未把每分鐘換成每秒', r'did not convert per minute to per second')],
    r'$\omega=\dfrac{4.0\times2\pi}{60}=%s$ rad s$^{-1}$；光點速率 $v=r\omega=2000\times%s=%s$ m s$^{-1}$。' % (sf(w, 3), sf(w, 3), sf(2000 * w, 3)),
    r'$\omega=\dfrac{4.0\times2\pi}{60}=%s$ rad s$^{-1}$; speed of spot $v=r\omega=2000\times%s=%s$ m s$^{-1}$.' % (sf(w, 3), sf(w, 3), sf(2000 * w, 3))))

# =====================================================================
# 向心加速度：MC（17）
# =====================================================================
T = 'acc'


def accel_fig(L):
    R = 1.8
    a = 40
    Px, Py = R * math.cos(math.radians(a)), R * math.sin(math.radians(a))
    ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))       # 向外
    tx, ty = -uy, ux                                                     # 逆時針切線
    b = PIC + r'\draw[thick] (0,0) circle (%.2f); \fill (0,0) circle (1.5pt); \node[below,inner sep=3pt] at (0,0) {O};' % R
    b += rot_arrow(0, 0, R - 0.35, 200, 250)
    b += r'\fill (%.3f,%.3f) circle (2.2pt); \node[right,inner sep=2pt] at (%.3f,%.3f) {X};' % (Px, Py, Px + 0.1, Py - 0.05)
    k = 1.1
    for lab, (dx, dy) in (('A', (tx, ty)), ('B', (ux, uy)), ('C', (-tx, -ty)), ('D', (-ux, -uy))):
        b += r'\draw[very thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[%s,inner sep=2pt] {%s};' % (
            Px, Py, Px + k * dx, Py + k * dy, 'above' if dy > 0.3 else ('below' if dy < -0.3 else ('right' if dx > 0 else 'left')), lab)
    return b + END


# A1 易：加速度方向
Q.append(mc(1, r'下圖為俯視圖。一個小球繫於輕繩，在光滑水平桌面上繞 O 點沿逆時針方向作勻速圓周運動。當小球在 X 點時，哪一個箭咀表示其加速度的方向？',
    r'The figure is a top view. A small ball tied to a light string moves anticlockwise in uniform circular motion about O on a smooth horizontal table. When the ball is at X, which arrow shows the direction of its acceleration?',
    'D', [('A', r'這是速度的方向（切線）', r'this is the direction of the velocity (tangent)'),
          ('B', r'加速度指向圓心，不是向外', r'the acceleration points towards the centre, not outwards'),
          ('C', r'這是與速度相反的方向', r'this is opposite to the velocity')],
    r'勻速圓周運動的加速度（向心加速度）沿半徑指向圓心 O，即箭咀 D。',
    r'The acceleration in uniform circular motion (centripetal acceleration) points along the radius towards the centre O, i.e. arrow D.',
    letter='D', **figs(accel_fig)))

# A2 易：a = v²/r
Q.append(mc(1, r'一列玩具火車以勻速率 0.60 m s$^{-1}$ 沿半徑 0.80 m 的圓形路軌行駛。火車的向心加速度是多少？',
    r'A toy train runs at a constant speed of 0.60 m s$^{-1}$ round a circular track of radius 0.80 m. What is the centripetal acceleration of the train?',
    u(0.36 / 0.8, 2, MS2),
    [(u(0.6 / 0.8, 2, MS2), r'漏了把 $v$ 平方', r'forgot to square $v$'),
     (u(0.36 * 0.8, 3, MS2), r'把 $\dfrac{v^2}{r}$ 寫成 $v^2r$', r'used $v^2r$ instead of $\dfrac{v^2}{r}$'),
     (u(0.6 * 0.8, 2, MS2), r'把 $\dfrac{v^2}{r}$ 寫成 $vr$', r'used $vr$')],
    r'$a=\dfrac{v^2}{r}=\dfrac{0.60^2}{0.80}=%s$ m s$^{-2}$。' % sf(0.36 / 0.8, 2),
    r'$a=\dfrac{v^2}{r}=\dfrac{0.60^2}{0.80}=%s$ m s$^{-2}$.' % sf(0.36 / 0.8, 2)))

# A3 易：a = rω²
a = 0.12 * 36
Q.append(mc(1, r'陶藝轉盤以角速度 6.0 rad s$^{-1}$ 勻速轉動。轉盤上一團陶泥與轉軸相距 0.12 m，隨轉盤轉動。陶泥的向心加速度是多少？',
    r'A potter’s wheel rotates steadily at an angular speed of 6.0 rad s$^{-1}$. A lump of clay on the wheel, 0.12 m from the axis, moves with the wheel. What is the centripetal acceleration of the clay?',
    u(a, 3, MS2),
    [(u(0.12 * 6, 2, MS2), r'這是速率 $r\omega$（漏了一個 $\omega$）', r'this is the speed $r\omega$ (one factor of $\omega$ missing)'),
     (u(36 / 0.12, 3, MS2), r'把 $r\omega^2$ 寫成 $\dfrac{\omega^2}{r}$', r'used $\dfrac{\omega^2}{r}$'),
     (u(0.12 * 0.12 * 36, 3, MS2), r'這是 $(r\omega)^2$，不是 $\dfrac{v^2}{r}$', r'this is $(r\omega)^2$, not $\dfrac{v^2}{r}$')],
    r'$a=r\omega^2=0.12\times6.0^2=%s$ m s$^{-2}$。' % sf(a, 3),
    r'$a=r\omega^2=0.12\times6.0^2=%s$ m s$^{-2}$.' % sf(a, 3)))

# A4 易：判斷題
Q.append(mc(1, r'一件物體作勻速圓周運動。下列哪些有關其加速度的陳述是正確的？\\(1) 加速度保持不變。\\(2) 加速度的大小保持不變。\\(3) 加速度的方向與速度的方向互相垂直。',
    r'An object is in uniform circular motion. Which of the following statements about its acceleration are correct?\\(1) The acceleration is constant.\\(2) The magnitude of the acceleration is constant.\\(3) The direction of the acceleration is perpendicular to the direction of the velocity.',
    st('23'),
    [(st('2'), r'加速度沿半徑而速度沿切線，兩者垂直，(3) 也正確', r'the acceleration is along the radius and the velocity along the tangent, so (3) is also correct'),
     (st('12'), r'加速度的方向不斷改變（總是指向圓心），所以加速度不是不變的', r'the direction of the acceleration keeps changing (always towards the centre), so it is not constant'),
     (st('123'), r'同上，(1) 錯', r'as above, (1) is wrong')],
    r'$a=\dfrac{v^2}{r}$ 大小不變，但方向時刻指向圓心，所以加速度（向量）不斷改變；它與切線方向的速度垂直。',
    r'$a=\dfrac{v^2}{r}$ has constant magnitude, but its direction always points to the centre, so the acceleration (a vector) keeps changing; it is perpendicular to the tangential velocity.'))

# A5 中：v 加倍、r 加倍
Q.append(mc(2, r'一輛汽車以勻速率沿圓形路徑行駛。若汽車的速率和路徑的半徑都加倍，汽車的向心加速度會變為原來的多少倍？',
    r'A car moves at constant speed along a circular path. If both the speed of the car and the radius of the path are doubled, the centripetal acceleration of the car becomes how many times the original?',
    '2', [('4', r'只考慮了 $v^2$，漏了 $r$ 加倍', r'considered only $v^2$ and ignored the doubled $r$'),
          ('1', r'把 $a=\dfrac{v^2}{r}$ 當作 $\dfrac{v}{r}$', r'took $a$ as $\dfrac{v}{r}$'),
          ('8', r'把 $r$ 放在分子', r'put $r$ in the numerator')],
    r'$a=\dfrac{v^2}{r}$：$\dfrac{a^\prime}{a}=\dfrac{2^2}{2}=2$。',
    r'$a=\dfrac{v^2}{r}$: $\dfrac{a^\prime}{a}=\dfrac{2^2}{2}=2$.'))

# A6 中：賽車 km/h
v = 216 / 3.6
Q.append(mc(2, r'一輛賽車以勻速率 216 km h$^{-1}$ 駛過半徑 120 m 的水平彎道。賽車的向心加速度是多少？',
    r'A racing car travels at a constant speed of 216 km h$^{-1}$ round a horizontal bend of radius 120 m. What is the centripetal acceleration of the car?',
    u(v * v / 120, 3, MS2),
    [(u(216 ** 2 / 120, 3, MS2), r'速率未由 km h$^{-1}$ 換成 m s$^{-1}$', r'did not convert km h$^{-1}$ to m s$^{-1}$'),
     (u(v / 120, 3, MS2), r'漏了把 $v$ 平方', r'forgot to square $v$'),
     (u(v * v / 240, 3, MS2), r'把直徑 240 m 當作半徑', r'used the diameter 240 m as the radius')],
    r'$v=\dfrac{216}{3.6}=60$ m s$^{-1}$，$a=\dfrac{60^2}{120}=%s$ m s$^{-2}$。' % sf(v * v / 120, 3),
    r'$v=\dfrac{216}{3.6}=60$ m s$^{-1}$, $a=\dfrac{60^2}{120}=%s$ m s$^{-2}$.' % sf(v * v / 120, 3)))

# A7 中：a = vω
Q.append(mc(2, r'一件物體以勻速率 3.0 m s$^{-1}$ 作圓周運動，角速度為 1.5 rad s$^{-1}$。物體的向心加速度是多少？',
    r'An object moves in a circle at a constant speed of 3.0 m s$^{-1}$ with an angular speed of 1.5 rad s$^{-1}$. What is the centripetal acceleration of the object?',
    u(4.5, 2, MS2),
    [(u(2.0, 2, MS2), r'這是半徑 $\dfrac{v}{\omega}$', r'this is the radius $\dfrac{v}{\omega}$'),
     (u(6.0, 2, MS2), r'錯用 $\dfrac{v^2}{\omega}$', r'used $\dfrac{v^2}{\omega}$'),
     (u(13.5, 3, MS2), r'錯用 $v^2\omega$', r'used $v^2\omega$')],
    r'$r=\dfrac{v}{\omega}=2.0$ m，$a=\dfrac{v^2}{r}=v\omega=3.0\times1.5=4.5$ m s$^{-2}$。',
    r'$r=\dfrac{v}{\omega}=2.0$ m, $a=\dfrac{v^2}{r}=v\omega=3.0\times1.5=4.5$ m s$^{-2}$.'))

# A8 中：同一轉盤上兩點的 a（含圖）
Q.append(mc(2, r'下圖為一個勻速轉動的水平轉盤的俯視圖。P 和 Q 兩點與轉軸 O 的距離分別為 $r$ 和 $2r$。若 P 點的向心加速度為 $a$，Q 點的向心加速度是多少？',
    r'The figure is a top view of a horizontal turntable rotating steadily. Points P and Q are at distances $r$ and $2r$ from the axis O respectively. If the centripetal acceleration of P is $a$, what is the centripetal acceleration of Q?',
    r'$2a$', [(r'$\dfrac{a}{2}$', r'用 $a=\dfrac{v^2}{r}$ 時誤以為兩點速率相同', r'used $a=\dfrac{v^2}{r}$ assuming equal speeds'),
              (r'$4a$', r'誤以為 $a\propto r^2$', r'took $a\propto r^2$'),
              (r'$a$', r'向心加速度隨 $r$ 增加', r'the centripetal acceleration increases with $r$')],
    r'同一轉盤 $\omega$ 相同，$a=r\omega^2\propto r$，所以 $a_Q=2a$。',
    r'Same turntable, so $\omega$ is the same; $a=r\omega^2\propto r$, so $a_Q=2a$.',
    **figs(disc, [('P', 0.4, 60), ('Q', 0.8, -25)])))

# A9 中：同速率不同半徑
Q.append(mc(2, r'兩輛汽車 X 和 Y 以相同的勻速率分別駛過半徑 30 m 和 90 m 的水平彎道。X 與 Y 的向心加速度之比是多少？',
    r'Two cars X and Y travel at the same constant speed round horizontal bends of radii 30 m and 90 m respectively. What is the ratio of the centripetal acceleration of X to that of Y?',
    '3 : 1', [('1 : 3', r'把比倒轉；速率相同時 $a\propto\dfrac{1}{r}$', r'inverted the ratio; at the same speed $a\propto\dfrac{1}{r}$'),
              ('9 : 1', r'誤以為 $a\propto\dfrac{1}{r^2}$', r'took $a\propto\dfrac{1}{r^2}$'),
              ('1 : 1', r'速率相同但半徑不同，$a$ 不同', r'same speed but different radii give different $a$')],
    r'$a=\dfrac{v^2}{r}$，$v$ 相同：$a_X:a_Y=\dfrac{1}{30}:\dfrac{1}{90}=3:1$。',
    r'$a=\dfrac{v^2}{r}$ with the same $v$: $a_X:a_Y=\dfrac{1}{30}:\dfrac{1}{90}=3:1$.'))

# A10 中：半周速度改變
Q.append(mc(2, r'一件物體以勻速率 4.0 m s$^{-1}$ 作圓周運動。物體轉過半個圓周期間，其速度改變的大小是多少？',
    r'An object moves in a circle at a constant speed of 4.0 m s$^{-1}$. What is the magnitude of its change in velocity as it goes through half a revolution?',
    u(8.0, 2, MS), [(u(0, 1, MS), r'速率不變，但速度方向反轉了', r'the speed is unchanged but the velocity has reversed'),
                    (u(4.0, 2, MS), r'速度改變 $=\vec v_2-\vec v_1$，兩者方向相反', r'$\Delta\vec v=\vec v_2-\vec v_1$ with the two in opposite directions'),
                    (u(4 * math.sqrt(2), 3, MS), r'這是轉過四分一個圓周時的速度改變', r'this is the change for a quarter revolution')],
    r'半周後速度方向相反：$\Delta v=4.0-(-4.0)=8.0$ m s$^{-1}$。',
    r'After half a revolution the velocity is reversed: $\Delta v=4.0-(-4.0)=8.0$ m s$^{-1}$.'))

# A11 難：四分一周平均加速度
v, r = 2.0, 0.50
tq = (PI * r / 2) / v
aavg = v * math.sqrt(2) / tq
Q.append(mc(3, r'一件物體以勻速率 2.0 m s$^{-1}$ 沿半徑 0.50 m 的圓周運動。物體轉過四分一個圓周期間，其平均加速度的大小是多少？',
    r'An object moves round a circle of radius 0.50 m at a constant speed of 2.0 m s$^{-1}$. What is the magnitude of its average acceleration while it goes through a quarter of a revolution?',
    u(aavg, 3, MS2),
    [(u(v * v / r, 3, MS2), r'這是瞬時向心加速度 $\dfrac{v^2}{r}$，不是平均值', r'this is the instantaneous centripetal acceleration, not the average'),
     (u(0, 1, MS2), r'速率不變但速度改變了', r'the speed is constant but the velocity changes'),
     (u(v / tq, 3, MS2), r'速度改變應是 $\sqrt{2}v$（向量相減），不是 $v$', r'the change in velocity is $\sqrt{2}v$ (vector subtraction), not $v$')],
    r'時間 $t=\dfrac{\pi r/2}{v}=%s$ s；兩個速度互相垂直，$|\Delta\vec v|=\sqrt{2}(2.0)=%s$ m s$^{-1}$；平均加速度 $=\dfrac{%s}{%s}=%s$ m s$^{-2}$。' % (sf(tq, 3), sf(v * math.sqrt(2), 3), sf(v * math.sqrt(2), 3), sf(tq, 3), sf(aavg, 3)),
    r'Time $t=\dfrac{\pi r/2}{v}=%s$ s; the two velocities are perpendicular, $|\Delta\vec v|=\sqrt{2}(2.0)=%s$ m s$^{-1}$; average acceleration $=\dfrac{%s}{%s}=%s$ m s$^{-2}$.' % (sf(tq, 3), sf(v * math.sqrt(2), 3), sf(v * math.sqrt(2), 3), sf(tq, 3), sf(aavg, 3))))

# A12 難：太空站人造重力的周期
r, a = 250, 9.8
Tp = 2 * PI * math.sqrt(r / a)
Q.append(mc(3, r'某太空站設計為一個半徑 250 m 的環，繞中心軸勻速轉動。設計要求環的外緣上的向心加速度為 9.8 m s$^{-2}$。環的周期應是多少？',
    r'A space station is designed as a ring of radius 250 m rotating steadily about its central axis. The centripetal acceleration at the outer edge of the ring is required to be 9.8 m s$^{-2}$. What should the period of the ring be?',
    u(Tp, 3, 's'),
    [(u(math.sqrt(r / a), 3, 's'), r'這是 $\sqrt{r/a}=\dfrac{1}{\omega}$，漏乘 $2\pi$', r'this is $\sqrt{r/a}=\dfrac{1}{\omega}$, without $2\pi$'),
     (u(math.sqrt(a / r), 3, 's'), r'這是角速度的數值', r'this is the value of the angular speed'),
     (u(2 * PI * r / a, 3, 's'), r'錯用 $\dfrac{2\pi r}{a}$，未開方', r'used $\dfrac{2\pi r}{a}$ without the square root')],
    r'$a=r\omega^2$：$\omega=\sqrt{\dfrac{9.8}{250}}=%s$ rad s$^{-1}$，$T=\dfrac{2\pi}{\omega}=%s$ s。' % (sf(math.sqrt(a / r), 3), sf(Tp, 3)),
    r'$a=r\omega^2$: $\omega=\sqrt{\dfrac{9.8}{250}}=%s$ rad s$^{-1}$, $T=\dfrac{2\pi}{\omega}=%s$ s.' % (sf(math.sqrt(a / r), 3), sf(Tp, 3))))

# A13 中：a–ω² 線圖求 r
Q.append(mc(2, r'一名學生改變轉盤的角速度 $\omega$，量度轉盤上某固定點的向心加速度 $a$，並繪畫 $a$ 對 $\omega^2$ 的線圖，如下圖所示。該點與轉軸相距多遠？',
    r'A student varies the angular speed $\omega$ of a turntable and measures the centripetal acceleration $a$ of a fixed point on it. The graph of $a$ against $\omega^2$ is shown. How far is the point from the axis?',
    '0.150 m', [('6.67 m', r'把斜率倒轉', r'inverted the slope'),
                ('3.00 m', r'以 $\dfrac{a}{\omega}=\dfrac{60}{20}$ 計算', r'calculated $\dfrac{a}{\omega}=\dfrac{60}{20}$'),
                ('0.333 m', r'以 $\dfrac{\omega}{a}=\dfrac{20}{60}$ 計算', r'calculated $\dfrac{\omega}{a}=\dfrac{20}{60}$')],
    r'$a=r\omega^2$，斜率 $=r=\dfrac{60}{400}=0.150$ m。',
    r'$a=r\omega^2$, so the slope $=r=\dfrac{60}{400}=0.150$ m.',
    **gfig(500, 80, 50, 10, lines=[([(0, 0), (500, 75)], 'very thick', None, None)], xlab=r'$\omega^2$ / rad$^2$ s$^{-2}$', ylab=r'$a$ / m s$^{-2}$', xl=2, yl=2, marks=[(400, 60)])))

# A14 中：赤道上一點
R, Te = 6.37e6, 86400
ae = R * (2 * PI / Te) ** 2
Q.append(mc(2, r'地球半徑為 $6.37\times10^{6}$ m，每 24 小時自轉一周。赤道上一點因地球自轉而有的向心加速度是多少？',
    r'The radius of the Earth is $6.37\times10^{6}$ m and it rotates once every 24 hours. What is the centripetal acceleration of a point on the equator due to the Earth’s rotation?',
    u(ae, 3, MS2),
    [(u(R * 2 * PI / Te, 3, MS2), r'這是該點的速率', r'this is the speed of the point'),
     (r'$%s$ m s$^{-2}$' % sci(2 * PI / Te, 3), r'這是角速度', r'this is the angular speed'),
     (r'$%s$ m s$^{-2}$' % sci(R * (2 * PI / 24) ** 2, 3), r'周期以小時代入', r'used the period in hours')],
    r'$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$，$a=R\omega^2=%s$ m s$^{-2}$。' % (sci(2 * PI / Te, 3), sf(ae, 3)),
    r'$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$, $a=R\omega^2=%s$ m s$^{-2}$.' % (sci(2 * PI / Te, 3), sf(ae, 3))))

# A15 難：皮帶兩輪邊緣 a 之比
Q.append(mc(3, r'一條皮帶繞過兩個滑輪 X 和 Y，皮帶不打滑。X 和 Y 的半徑分別為 2.0 cm 和 6.0 cm。X 邊緣上一點與 Y 邊緣上一點的向心加速度之比是多少？',
    r'A belt passes round two pulleys X and Y without slipping. The radii of X and Y are 2.0 cm and 6.0 cm respectively. What is the ratio of the centripetal acceleration of a point on the rim of X to that of a point on the rim of Y?',
    '3 : 1', [('1 : 3', r'誤以為兩輪角速度相同而用 $a=r\omega^2$', r'assumed equal $\omega$ and used $a=r\omega^2$'),
              ('9 : 1', r'誤以為 $a\propto\dfrac{1}{r^2}$', r'took $a\propto\dfrac{1}{r^2}$'),
              ('1 : 1', r'邊緣速率相同，但半徑不同，$a$ 不同', r'equal rim speeds but different radii give different $a$')],
    r'皮帶不打滑，兩輪邊緣速率 $v$ 相同；$a=\dfrac{v^2}{r}\propto\dfrac{1}{r}$：$a_X:a_Y=6.0:2.0=3:1$。',
    r'No slipping, so the rim speeds $v$ are equal; $a=\dfrac{v^2}{r}\propto\dfrac{1}{r}$: $a_X:a_Y=6.0:2.0=3:1$.'))

# A16 中：由周期求 a
r, Tq = 0.40, 0.80
w = 2 * PI / Tq
Q.append(mc(2, r'一個小球繫於繩端，在光滑水平桌面上作半徑 0.40 m 的勻速圓周運動，每 0.80 s 轉一圈。小球的向心加速度是多少？',
    r'A small ball on the end of a string moves in uniform circular motion of radius 0.40 m on a smooth horizontal table, making one revolution every 0.80 s. What is the centripetal acceleration of the ball?',
    u(r * w * w, 3, MS2),
    [(u(w, 3, MS2), r'這是角速度的數值', r'this is the value of the angular speed'),
     (u(4 * PI ** 2 * r / Tq, 3, MS2), r'周期未平方', r'did not square the period'),
     (u(r * w, 3, MS2), r'這是速率', r'this is the speed')],
    r'$\omega=\dfrac{2\pi}{0.80}=%s$ rad s$^{-1}$，$a=r\omega^2=0.40\times%s^2=%s$ m s$^{-2}$。' % (sf(w, 3), sf(w, 3), sf(r * w * w, 3)),
    r'$\omega=\dfrac{2\pi}{0.80}=%s$ rad s$^{-1}$, $a=r\omega^2=0.40\times%s^2=%s$ m s$^{-2}$.' % (sf(w, 3), sf(w, 3), sf(r * w * w, 3))))

# A17 難：兩輪不同 r、f
Q.append(mc(3, r'輪 X 的半徑為 0.30 m，每秒轉 2.0 圈；輪 Y 的半徑為 0.60 m，每秒轉 1.0 圈。X 邊緣上一點與 Y 邊緣上一點的向心加速度之比是多少？',
    r'Wheel X has a radius of 0.30 m and makes 2.0 revolutions per second; wheel Y has a radius of 0.60 m and makes 1.0 revolution per second. What is the ratio of the centripetal acceleration of a point on the rim of X to that of a point on the rim of Y?',
    '2 : 1', [('1 : 2', r'只考慮了半徑之比', r'considered only the ratio of radii'),
              ('4 : 1', r'只考慮了 $\omega^2$ 之比，漏了半徑', r'considered only the ratio of $\omega^2$'),
              ('1 : 1', r'兩輪邊緣速率相同，但半徑不同，$a$ 不同', r'the rim speeds are equal, but the radii differ')],
    r'$a=r\omega^2=4\pi^2rf^2$：$\dfrac{a_X}{a_Y}=\dfrac{0.30\times2.0^2}{0.60\times1.0^2}=2$。',
    r'$a=r\omega^2=4\pi^2rf^2$: $\dfrac{a_X}{a_Y}=\dfrac{0.30\times2.0^2}{0.60\times1.0^2}=2$.'))


# =====================================================================
# 圖（結構題用）
# =====================================================================
def clock_fig(L):
    R = 1.6
    b = PIC + r'\draw[thick] (0,0) circle (%.2f);' % R
    for k in range(12):
        a = math.radians(90 - 30 * k)
        l = 0.22 if k % 3 == 0 else 0.12
        b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % ('thick' if k % 3 == 0 else 'thin', R * math.cos(a), R * math.sin(a), (R - l) * math.cos(a), (R - l) * math.sin(a))
    for k, t in ((0, '12'), (3, '3'), (6, '6'), (9, '9')):
        a = math.radians(90 - 30 * k)
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % ((R - 0.45) * math.cos(a), (R - 0.45) * math.sin(a), t)
    am = math.radians(90 - 6 * 10)
    ah = math.radians(90 - 30 * (3 + 10 / 60))
    b += r'\draw[line width=1.4pt] (0,0) -- (%.3f,%.3f);' % (1.25 * math.cos(am), 1.25 * math.sin(am))
    b += r'\draw[line width=2.2pt] (0,0) -- (%.3f,%.3f);' % (0.8 * math.cos(ah), 0.8 * math.sin(ah))
    b += r'\fill (0,0) circle (2pt);'
    b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (2.3, 1.6, 1.25 * math.cos(am) * 0.75 + 0.05, 1.25 * math.sin(am) * 0.75 + 0.05)
    b += r'\node[right,align=left,font=\footnotesize] at (2.3,1.6) {%s};' % tr(L, ('分針（長 15 cm）', 'minute hand (15 cm long)'))
    b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (2.3, -0.6, 0.55 * math.cos(ah) + 0.05, 0.55 * math.sin(ah) - 0.05)
    b += r'\node[right,font=\footnotesize] at (2.3,-0.6) {%s};' % tr(L, ('時針', 'hour hand'))
    return b + END


def bike_fig(L):
    c1, r1 = (0, 0), 1.0
    c2, r2 = (3.8, 0), 0.4
    b = PIC + r'\draw[gray,line width=1.0pt] (3.8,0) circle (1.9);' + r'\draw[gray] (3.8,0) circle (1.75);'
    for (p, q) in tangent_pts(c1, r1, c2, r2):
        b += r'\draw[line width=1.3pt,dash pattern=on 2pt off 1pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (p[0], p[1], q[0], q[1])
    b += r'\draw[thick,fill=gray!20] (0,0) circle (1.0); \draw[thick,fill=gray!35] (3.8,0) circle (0.4);'
    b += r'\fill (0,0) circle (1.5pt) (3.8,0) circle (1.5pt); \draw[line width=2pt] (0,0) -- (-0.75,-1.35); \draw[line width=2.5pt] (-0.95,-1.35) -- (-0.55,-1.35);'
    b += rot_arrow(0, 0, 1.3, 60, 120, cw=True)
    b += r'\node[below,inner sep=2pt] at (0.4,-1.05) {%s};' % tr(L, ('前鏈輪', 'chainring'))
    b += r'\node[below,inner sep=2pt] at (-0.75,-1.45) {%s};' % tr(L, ('腳踏', 'pedal'))
    b += r'\draw (4.1,0.25) -- (6.3,1.1) node[right,inner sep=2pt] {%s};' % tr(L, ('後飛輪', 'rear sprocket'))
    b += r'\draw (5.15,-1.33) -- (6.3,-1.6) node[right,inner sep=2pt] {%s};' % tr(L, ('後輪', 'rear wheel'))
    b += r'\draw (1.9,0.72) -- (2.3,1.6) node[above,inner sep=2pt] {%s};' % tr(L, ('鏈條', 'chain'))
    return b + END


def gate_fig(L):
    R = 1.5
    b = PIC + r'\draw[thick,fill=gray!15] (0,0) circle (%.2f); \fill (0,0) circle (1.6pt);' % R
    b += r'\fill[white] (-0.08,1.05) rectangle (0.08,1.38); \draw (-0.08,1.05) rectangle (0.08,1.38);'
    b += r'\draw[thick] (-0.45,1.15) rectangle (0.45,1.95);'
    b += r'\node[right,inner sep=2pt] at (0.45,1.75) {%s};' % tr(L, ('光門', 'light gate'))
    b += r'\draw (0.45,1.3) -- (2.6,1.3); \draw[thick] (2.6,0.95) rectangle (4.6,1.65); \node[align=center,font=\footnotesize] at (3.6,1.3) {%s};' % tr(L, ('數據記錄器', 'data logger'))
    b += r'\draw[-{Stealth[length=1.6mm]}] (-1.6,0.6) -- (-0.12,1.2); \node[left,inner sep=2pt] at (-1.6,0.6) {%s};' % tr(L, ('窄縫', 'slot'))
    b += rot_arrow(0, 0, R + 0.3, 200, 250)
    return b + END


def turbine_fig(L):
    b = PIC + r'\draw[thick] (-0.15,-3.2) -- (-0.06,0) (0.15,-3.2) -- (0.06,0); \draw (-0.6,-3.2) -- (0.6,-3.2);'
    for a in (90, 210, 330):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        nx, ny = -s_, c
        tip = (2.3 * c, 2.3 * s_)
        b += r'\draw[thick,fill=gray!20] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
            0.2 * c + 0.1 * nx, 0.2 * s_ + 0.1 * ny, 0.8 * c + 0.16 * nx, 0.8 * s_ + 0.16 * ny, tip[0], tip[1], 0.2 * c - 0.08 * nx, 0.2 * s_ - 0.08 * ny)
    b += r'\draw[thick,fill=white] (0,0) circle (0.2);'
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.32,0.05) -- (0.32,2.3) node[midway,right,inner sep=2pt] {40 m};'
    b += rot_arrow(0, 0, 2.6, 120, 165)
    return b + END


def vel_fig(L):
    R = 1.6
    b = PIC + r'\draw[thick] (0,0) circle (%.2f); \fill (0,0) circle (1.5pt); \node[below left,inner sep=2pt] at (0,0) {O};' % R
    b += r'\draw[dashed] (0,0) -- (%.2f,0) (0,0) -- (0,%.2f);' % (R, R)
    b += r'\fill (%.2f,0) circle (2pt) (0,%.2f) circle (2pt);' % (R, R)
    b += r'\node[below right,inner sep=2pt] at (%.2f,0) {P}; \node[above left,inner sep=2pt] at (0,%.2f) {Q};' % (R, R)
    b += r'\draw[very thick,-{Stealth[length=2.4mm]}] (%.2f,0) -- (%.2f,1.2) node[right,inner sep=2pt] {$v_P$};' % (R, R)
    b += r'\draw[very thick,-{Stealth[length=2.4mm]}] (0,%.2f) -- (-1.2,%.2f) node[above,inner sep=2pt] {$v_Q$};' % (R, R)
    b += r'\node[below,inner sep=3pt] at (0.8,0) {0.60 m};'
    b += r'\draw[-{Stealth[length=2mm]}] (3.0,0.8) -- (3.0,1.6) node[above,inner sep=1pt] {%s};' % tr(L, ('北', 'N'))
    b += rot_arrow(0, 0, R - 0.35, 200, 250)
    return b + END


# =====================================================================
# 角速度與周期：SQ（20）
# =====================================================================
T = 'kin'

# SQ-K1 易：電動單車
w = 2 * PI * 4.0
Q.append(sq(1, r'一輛電動單車在直路上勻速行駛，車輪的半徑為 0.30 m，每個車輪每秒轉 4.0 圈，車輪不打滑。',
    r'An electric bicycle travels steadily along a straight road. Each wheel has a radius of 0.30 m and makes 4.0 revolutions per second without slipping.',
    [P(1, 2, r'求車輪的周期。', r'Find the period of a wheel.',
       r'$T=\dfrac{1}{4.0}=0.25$ s \quad 1A', r'$T=\dfrac{1}{4.0}=0.25$ s \quad 1A', '1A'),
     P(2, 2, r'求車輪的角速度。', r'Find the angular speed of a wheel.',
       r'$\omega=\dfrac{2\pi}{T}=\dfrac{2\pi}{0.25}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3),
       r'$\omega=\dfrac{2\pi}{T}=\dfrac{2\pi}{0.25}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), '1M+1A'),
     P(2, 2, r'求電動單車的速率。', r'Find the speed of the electric bicycle.',
       r'$v=r\omega=0.30\times%s$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(0.3 * w, 3)),
       r'$v=r\omega=0.30\times%s$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(0.3 * w, 3)), '1M+1A')]))

# SQ-K2 中：跑步機滑輪
wA = 1800 * 2 * PI / 60
vb = 0.030 * wA
wB = vb / 0.090
Q.append(sq(2, r'下圖顯示跑步機內部的傳動裝置（不按比例）。電動機的滑輪 A（半徑 3.0 cm）以皮帶帶動滾筒 B（半徑 9.0 cm）。A 以每分鐘 1800 轉的轉速勻速轉動，皮帶不打滑。',
    r'The figure (not to scale) shows the drive inside a treadmill. Pulley A of the motor (radius 3.0 cm) drives roller B (radius 9.0 cm) by a belt. A rotates steadily at 1800 revolutions per minute and the belt does not slip.',
    [P(2, 2, r'求 A 的角速度。', r'Find the angular speed of A.',
       r'$\omega_A=\dfrac{1800\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(wA, 3),
       r'$\omega_A=\dfrac{1800\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(wA, 3), '1M+1A'),
     P(2, 2, r'求皮帶的速率。', r'Find the speed of the belt.',
       r'$v=r_A\omega_A=0.030\times%s$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(wA, 3), sf(vb, 3)),
       r'$v=r_A\omega_A=0.030\times%s$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(wA, 3), sf(vb, 3)), '1M+1A'),
     P(1, 2, r'解釋為何 A 和 B 邊緣上的點速率相同。', r'Explain why points on the rims of A and B have the same speed.',
       r'皮帶不打滑，兩個滑輪的邊緣都與皮帶一同移動，所以邊緣速率都等於皮帶的速率。 \quad 1',
       r'The belt does not slip, so the rims of both pulleys move together with the belt and have the same speed as the belt. \quad 1', '1'),
     P(2, 2, r'求 B 的角速度。', r'Find the angular speed of B.',
       r'$\omega_B=\dfrac{v}{r_B}=\dfrac{%s}{0.090}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % (sf(vb, 3), sf(wB, 3)),
       r'$\omega_B=\dfrac{v}{r_B}=\dfrac{%s}{0.090}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % (sf(vb, 3), sf(wB, 3)), '1M+1A')],
    **figs(pulleys, 0.6, 1.5, '3.0 cm', '9.0 cm', names=(('A（電動機）', 'A (motor)'), ('B（滾筒）', 'B (roller)')))))

# SQ-K3 中：計時 10 圈（數據表）
times = [18.0, 13.5, 7.20]
Ts = [t / 10 for t in times]
ws = [2 * PI / t for t in Ts]
Q.append(sq(2, r'一名學生在一個可調校轉速的轉盤上貼上一張小貼紙，用秒錶量度轉盤轉 10 圈所需的時間。下表是她在三個轉速設定下的結果。',
    r'A student sticks a small label on a turntable whose rate of rotation can be adjusted. She uses a stop-watch to measure the time taken for 10 revolutions. The table shows her results at three settings.',
    [P(1, 2, r'解釋為何她量度轉 10 圈的時間，而不是只量度轉 1 圈的時間。', r'Explain why she measures the time for 10 revolutions instead of 1 revolution.',
       r'可減低反應時間引起的誤差對周期的影響（百分誤差較小）。 \quad 1',
       r'It reduces the effect of the error due to reaction time on the period (smaller percentage error). \quad 1', '1'),
     P(2, 3, r'求設定 II 時轉盤的角速度。', r'Find the angular speed of the turntable at setting II.',
       r'$T=\dfrac{13.5}{10}=1.35$ s \quad 1M\\$\omega=\dfrac{2\pi}{1.35}=%s$ rad s$^{-1}$ \quad 1A' % sf(ws[1], 3),
       r'$T=\dfrac{13.5}{10}=1.35$ s \quad 1M\\$\omega=\dfrac{2\pi}{1.35}=%s$ rad s$^{-1}$ \quad 1A' % sf(ws[1], 3), '1M+1A'),
     P(2, 3, r'在設定 III 時，一枚硬幣放在與轉軸相距 0.15 m 處，隨轉盤轉動而沒有滑動。求硬幣的速率。',
       r'At setting III, a coin is placed 0.15 m from the axis and moves with the turntable without slipping. Find the speed of the coin.',
       r'$\omega=\dfrac{2\pi}{0.720}=%s$ rad s$^{-1}$ \quad 1M\\$v=r\omega=0.15\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(ws[2], 3), sf(ws[2], 3), sf(0.15 * ws[2], 3)),
       r'$\omega=\dfrac{2\pi}{0.720}=%s$ rad s$^{-1}$ \quad 1M\\$v=r\omega=0.15\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(ws[2], 3), sf(ws[2], 3), sf(0.15 * ws[2], 3)), '1M+1A'),
     P(1, 2, r'設定 I 的轉速相等於每分鐘多少轉？', r'What is the rate of rotation at setting I in revolutions per minute?',
       r'$\dfrac{60}{1.80}=%s$ 轉每分鐘 \quad 1A' % sf(60 / Ts[0], 3),
       r'$\dfrac{60}{1.80}=%s$ revolutions per minute \quad 1A' % sf(60 / Ts[0], 3), '1A')],
    **tfig([(('轉速設定', 'Setting'), ['I', 'II', 'III']), (('轉 10 圈的時間 / s', 'Time for 10 rev / s'), ['18.0', '13.5', '7.20'])], hw=4.2)))

# SQ-K4 中：θ–t 線圖（兩部電動機）
Q.append(sq(2, r'兩部電動機 A 和 B 的轉軸由靜止開始已在勻速轉動。下圖顯示兩條轉軸轉過的角位移 $\theta$ 隨時間 $t$ 的變化。',
    r'The shafts of two motors A and B are rotating steadily. The graph shows how the angular displacement $\theta$ of each shaft varies with time $t$.',
    [P(1, 2, r'求 A 的角速度。', r'Find the angular speed of A.',
       r'$\omega_A=$ 斜率 $=\dfrac{18}{6.0}=3.0$ rad s$^{-1}$ \quad 1A', r'$\omega_A=$ slope $=\dfrac{18}{6.0}=3.0$ rad s$^{-1}$ \quad 1A', '1A'),
     P(2, 3, r'求 B 的周期。', r'Find the period of B.',
       r'$\omega_B=\dfrac{12}{6.0}=2.0$ rad s$^{-1}$ \quad 1M\\$T_B=\dfrac{2\pi}{2.0}=%s$ s \quad 1A' % sf(PI, 3),
       r'$\omega_B=\dfrac{12}{6.0}=2.0$ rad s$^{-1}$ \quad 1M\\$T_B=\dfrac{2\pi}{2.0}=%s$ s \quad 1A' % sf(PI, 3), '1M+1A'),
     P(2, 3, r'由 $t=0$ 起計，A 要多久才比 B 剛好多轉一圈？', r'Starting from $t=0$, how long does it take for A to have made exactly one more revolution than B?',
       r'$(\omega_A-\omega_B)t=2\pi$ \quad 1M\\$t=\dfrac{2\pi}{3.0-2.0}=%s$ s \quad 1A' % sf(2 * PI, 3),
       r'$(\omega_A-\omega_B)t=2\pi$ \quad 1M\\$t=\dfrac{2\pi}{3.0-2.0}=%s$ s \quad 1A' % sf(2 * PI, 3), '1M+1A'),
     P(2, 3, r'A 的轉軸上裝有半徑 5.0 cm 的輪，B 的轉軸上裝有半徑 10 cm 的輪。哪一個輪邊緣上的點速率較大？列出計算。',
       r'A wheel of radius 5.0 cm is fixed on the shaft of A and a wheel of radius 10 cm on the shaft of B. A point on the rim of which wheel has the larger speed? Show your working.',
       r'$v_A=0.050\times3.0=0.15$ m s$^{-1}$，$v_B=0.10\times2.0=0.20$ m s$^{-1}$ \quad 1M\\B 的輪邊緣速率較大 \quad 1A',
       r'$v_A=0.050\times3.0=0.15$ m s$^{-1}$, $v_B=0.10\times2.0=0.20$ m s$^{-1}$ \quad 1M\\The rim of B’s wheel has the larger speed \quad 1A', '1M+1A')],
    **gfig(6, 18, 0.5, 2, lines=[([(0, 0), (6, 18)], 'very thick', 'A', 'above left'), ([(0, 0), (6, 12)], 'very thick,dashed', 'B', 'right')],
           xlab=r'$t$ / s', ylab=r'$\theta$ / rad', xl=2, yl=1)))
Q[-1]['zh'] = Q[-1]['zh'].replace('由靜止開始已在', '都在')
Q[-1]['en'] = Q[-1]['en']

# SQ-K5 難：三個齒輪
nC = 120 * 20 / 10
wC = nC * 2 * PI / 60
Q.append(sq(3, r'下圖顯示三個互相嚙合的齒輪 A、B 和 C，齒數分別為 20、40 和 10（齒輪的半徑與齒數成正比）。A 以每分鐘 120 轉的轉速沿順時針方向勻速轉動。',
    r'The figure shows three meshing gears A, B and C with 20, 40 and 10 teeth respectively (the radius of a gear is proportional to its number of teeth). A rotates clockwise steadily at 120 revolutions per minute.',
    [P(2, 2, r'B 和 C 分別沿甚麼方向轉動？', r'In which direction does each of B and C rotate?',
       r'B：逆時針 \quad 1\\C：順時針 \quad 1', r'B: anticlockwise \quad 1\\C: clockwise \quad 1', '1+1'),
     P(2, 3, r'求 C 的角速度。', r'Find the angular speed of C.',
       r'嚙合處速率相同：$r_A\omega_A=r_C\omega_C$，C 每分鐘轉 $120\times\dfrac{20}{10}=240$ 轉 \quad 1M\\$\omega_C=\dfrac{240\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(wC, 3),
       r'Same speed at the meshing points: $r_A\omega_A=r_C\omega_C$, so C turns at $120\times\dfrac{20}{10}=240$ rev min$^{-1}$ \quad 1M\\$\omega_C=\dfrac{240\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(wC, 3), '1M+1A'),
     P(2, 3, r'一名學生認為若把 B 換成一個 80 齒的齒輪，C 的角速度會減少。你是否同意？解釋你的答案。',
       r'A student thinks that if B is replaced by a gear with 80 teeth, the angular speed of C will decrease. Do you agree? Explain your answer.',
       r'不同意。 \quad 1\\各嚙合處的速率相同：$r_A\omega_A=r_B\omega_B=r_C\omega_C$，所以 $\omega_C=\dfrac{r_A\omega_A}{r_C}$，與 B 的大小無關。 \quad 1',
       r'Disagree. \quad 1\\The speeds at all meshing points are equal: $r_A\omega_A=r_B\omega_B=r_C\omega_C$, so $\omega_C=\dfrac{r_A\omega_A}{r_C}$, independent of the size of B. \quad 1', '1+1')],
    **figs(gears, [(('A（20 齒）', 'A (20 teeth)'), 20), (('B（40 齒）', 'B (40 teeth)'), 40), (('C（10 齒）', 'C (10 teeth)'), 10)])))

# SQ-K6 中：時鐘分針
wm = 2 * PI / 3600
Q.append(sq(2, r'下圖顯示一個掛牆時鐘，分針長 15 cm。',
    r'The figure shows a wall clock. The minute hand is 15 cm long.',
    [P(2, 2, r'求分針的角速度。', r'Find the angular speed of the minute hand.',
       r'$T=3600$ s \quad 1M\\$\omega=\dfrac{2\pi}{3600}=%s$ rad s$^{-1}$ \quad 1A' % sci(wm, 3),
       r'$T=3600$ s \quad 1M\\$\omega=\dfrac{2\pi}{3600}=%s$ rad s$^{-1}$ \quad 1A' % sci(wm, 3), '1M+1A'),
     P(1, 2, r'求分針針尖的速率。', r'Find the speed of the tip of the minute hand.',
       r'$v=r\omega=0.15\times%s=%s$ m s$^{-1}$ \quad 1A' % (sci(wm, 3), sci(0.15 * wm, 3)),
       r'$v=r\omega=0.15\times%s=%s$ m s$^{-1}$ \quad 1A' % (sci(wm, 3), sci(0.15 * wm, 3)), '1A'),
     P(2, 3, r'時間由 3:10 至 3:30，求分針轉過的角位移（以 rad 計）及針尖所走的距離。',
       r'From 3:10 to 3:30, find the angular displacement of the minute hand (in rad) and the distance travelled by its tip.',
       r'$\theta=\dfrac{20}{60}\times2\pi=%s$ rad \quad 1A\\$s=r\theta=0.15\times%s=%s$ m \quad 1A' % (sf(2 * PI / 3, 3), sf(2 * PI / 3, 3), sf(0.15 * 2 * PI / 3, 3)),
       r'$\theta=\dfrac{20}{60}\times2\pi=%s$ rad \quad 1A\\$s=r\theta=0.15\times%s=%s$ m \quad 1A' % (sf(2 * PI / 3, 3), sf(2 * PI / 3, 3), sf(0.15 * 2 * PI / 3, 3)), '1A+1A')],
    **figs(clock_fig)))

# SQ-K7 中：轉盤上 P、Q
w = 75 * 2 * PI / 60
Q.append(sq(2, r'下圖為一個展示用電動轉盤的俯視圖。轉盤以每分鐘 75 轉的轉速勻速轉動。P 點和 Q 點分別與轉軸 O 相距 0.060 m 和 0.15 m。',
    r'The figure is a top view of an electric display turntable rotating steadily at 75 revolutions per minute. Points P and Q are 0.060 m and 0.15 m from the axis O respectively.',
    [P(2, 2, r'求轉盤的角速度。', r'Find the angular speed of the turntable.',
       r'$\omega=\dfrac{75\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3),
       r'$\omega=\dfrac{75\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), '1M+1A'),
     P(2, 3, r'求 P 和 Q 的速率。', r'Find the speeds of P and Q.',
       r'$v_P=0.060\times%s=%s$ m s$^{-1}$ \quad 1A\\$v_Q=0.15\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(0.06 * w, 3), sf(w, 3), sf(0.15 * w, 3)),
       r'$v_P=0.060\times%s=%s$ m s$^{-1}$ \quad 1A\\$v_Q=0.15\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(0.06 * w, 3), sf(w, 3), sf(0.15 * w, 3)), '1A+1A'),
     P(2, 2, r'一名學生說：「Q 的速率較大，所以在 1 s 內 Q 轉過的角度比 P 大。」你是否同意？解釋你的答案。',
       r'A student says, "Q has a larger speed, so in 1 s Q turns through a larger angle than P." Do you agree? Explain your answer.',
       r'不同意。 \quad 1\\P 和 Q 在同一轉盤上，角速度相同，1 s 內都轉過 %s rad；Q 只是走過的弧長較長。 \quad 1' % sf(w, 3),
       r'Disagree. \quad 1\\P and Q are on the same turntable and have the same angular speed, so both turn through %s rad in 1 s; Q only travels a longer arc. \quad 1' % sf(w, 3), '1+1')],
    **figs(disc, [('P', 0.34, 140), ('Q', 0.85, -30)])))

# SQ-K8 難：實驗量度角速度
w8 = 2 * PI / (37.6 / 20)
Q.append(sq(3, r'一名學生要量度一個電動旋轉展示台的角速度。他有一個秒錶及一張小貼紙。',
    r'A student wants to measure the angular speed of an electric rotating display stand. He has a stop-watch and a small sticker.',
    [P(3, 4, r'描述他應如何進行量度。', r'Describe how he should carry out the measurement.',
       r'把貼紙貼在展示台邊緣，並在旁邊定一個參考點 \quad 1\\當貼紙經過參考點時開始計時，量度轉多圈（例如 20 圈）所需的時間 \quad 1\\重複量度並取平均值，周期 $T=\dfrac{\text{時間}}{\text{圈數}}$，$\omega=\dfrac{2\pi}{T}$ \quad 1',
       r'Stick the sticker on the edge of the stand and choose a fixed reference mark beside it \quad 1\\Start timing when the sticker passes the mark and measure the time for many revolutions (e.g. 20) \quad 1\\Repeat and take the average; period $T=\dfrac{\text{time}}{\text{number of revolutions}}$, $\omega=\dfrac{2\pi}{T}$ \quad 1', '1+1+1'),
     P(2, 3, r'他量得展示台轉 20 圈需時 37.6 s。求展示台的角速度。', r'He finds that the stand takes 37.6 s to make 20 revolutions. Find the angular speed of the stand.',
       r'$T=\dfrac{37.6}{20}=1.88$ s \quad 1M\\$\omega=\dfrac{2\pi}{1.88}=%s$ rad s$^{-1}$ \quad 1A' % sf(w8, 3),
       r'$T=\dfrac{37.6}{20}=1.88$ s \quad 1M\\$\omega=\dfrac{2\pi}{1.88}=%s$ rad s$^{-1}$ \quad 1A' % sf(w8, 3), '1M+1A'),
     P(2, 3, r'一部手機放在展示台上，與轉軸相距 0.20 m。若展示台的轉速增至原來的 1.5 倍，求手機的新速率。',
       r'A phone is placed on the stand 0.20 m from the axis. If the rate of rotation of the stand is increased to 1.5 times the original, find the new speed of the phone.',
       r'$\omega^\prime=1.5\times%s=%s$ rad s$^{-1}$ \quad 1M\\$v=0.20\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w8, 3), sf(1.5 * w8, 3), sf(1.5 * w8, 3), sf(0.2 * 1.5 * w8, 3)),
       r'$\omega^\prime=1.5\times%s=%s$ rad s$^{-1}$ \quad 1M\\$v=0.20\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w8, 3), sf(1.5 * w8, 3), sf(1.5 * w8, 3), sf(0.2 * 1.5 * w8, 3)), '1M+1A')]))

# SQ-K9 中：單車傳動
vc = 2 * PI * 1.5 * 0.11
wsp = vc / 0.044
vbk = wsp * 0.35
vbk2 = vc / 0.066 * 0.35
Q.append(sq(2, r'下圖顯示一輛單車的傳動裝置（不按比例）。前鏈輪的半徑為 11 cm，後飛輪的半徑為 4.4 cm，後輪的半徑為 0.35 m。後飛輪與後輪一同轉動。騎單車的人每秒踩 1.5 圈，鏈條不打滑。',
    r'The figure (not to scale) shows the drive of a bicycle. The chainring has a radius of 11 cm, the rear sprocket has a radius of 4.4 cm and the rear wheel has a radius of 0.35 m. The rear sprocket turns together with the rear wheel. The rider pedals at 1.5 revolutions per second and the chain does not slip.',
    [P(2, 2, r'求鏈條的速率。', r'Find the speed of the chain.',
       r'$v=r\omega=0.11\times(2\pi\times1.5)$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vc, 3),
       r'$v=r\omega=0.11\times(2\pi\times1.5)$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vc, 3), '1M+1A'),
     P(2, 2, r'求後輪的角速度。', r'Find the angular speed of the rear wheel.',
       r'後飛輪邊緣速率等於鏈條速率：$\omega=\dfrac{%s}{0.044}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % (sf(vc, 3), sf(wsp, 3)),
       r'The rim of the sprocket moves with the chain: $\omega=\dfrac{%s}{0.044}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % (sf(vc, 3), sf(wsp, 3)), '1M+1A'),
     P(1, 2, r'求單車的速率。', r'Find the speed of the bicycle.',
       r'$v=0.35\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(wsp, 3), sf(vbk, 3)), r'$v=0.35\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(wsp, 3), sf(vbk, 3)), '1A'),
     P(2, 3, r'上斜時，騎單車的人轉用半徑 6.6 cm 的後飛輪，踩踏的快慢不變。求單車的新速率。',
       r'When going uphill, the rider changes to a rear sprocket of radius 6.6 cm and pedals at the same rate. Find the new speed of the bicycle.',
       r'$\omega^\prime=\dfrac{%s}{0.066}=%s$ rad s$^{-1}$ \quad 1M\\$v^\prime=0.35\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(vc, 3), sf(vc / 0.066, 3), sf(vc / 0.066, 3), sf(vbk2, 3)),
       r'$\omega^\prime=\dfrac{%s}{0.066}=%s$ rad s$^{-1}$ \quad 1M\\$v^\prime=0.35\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(vc, 3), sf(vc / 0.066, 3), sf(vc / 0.066, 3), sf(vbk2, 3)), '1M+1A')],
    **figs(bike_fig)))

# SQ-K10 易：遊樂場氹氹轉
w = 12 * 2 * PI / 60
Q.append(sq(1, r'公園裏的旋轉遊樂設施（「氹氹轉」）半徑為 1.5 m，以每分鐘 12 轉的轉速勻速轉動。一名小孩站在設施的邊緣。',
    r'A playground roundabout in a park has a radius of 1.5 m and rotates steadily at 12 revolutions per minute. A child stands at its edge.',
    [P(2, 2, r'求設施的角速度。', r'Find the angular speed of the roundabout.',
       r'$\omega=\dfrac{12\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3),
       r'$\omega=\dfrac{12\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), '1M+1A'),
     P(1, 2, r'求小孩的速率。', r'Find the speed of the child.',
       r'$v=1.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(1.5 * w, 3)), r'$v=1.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(1.5 * w, 3)), '1A'),
     P(2, 2, r'小孩走到與轉軸相距 0.75 m 的位置，設施的轉速不變。小孩的角速度和速率各有何改變？',
       r'The child moves to a position 0.75 m from the axis, with the rate of rotation unchanged. How do the angular speed and the speed of the child change?',
       r'角速度不變 \quad 1\\速率減至一半（$v=r\omega$） \quad 1', r'The angular speed is unchanged \quad 1\\The speed is halved ($v=r\omega$) \quad 1', '1+1')]))

# SQ-K11 中：圓弧 P 至 Q
R, ang, t = 2.0, 150, 1.25
th = ang * PI / 180
Q.append(sq(2, r'下圖中，一件物體以勻速率沿半徑 2.0 m 的圓周由 P 點運動至 Q 點，轉過 $150^\circ$，需時 1.25 s。',
    r'In the figure, an object moves at constant speed along a circle of radius 2.0 m from point P to point Q, turning through $150^\circ$ in 1.25 s.',
    [P(1, 2, r'以 rad 表示物體轉過的角位移。', r'Express the angular displacement of the object in rad.',
       r'$\theta=150\times\dfrac{\pi}{180}=%s$ rad \quad 1A' % sf(th, 3), r'$\theta=150\times\dfrac{\pi}{180}=%s$ rad \quad 1A' % sf(th, 3), '1A'),
     P(1, 2, r'求物體由 P 至 Q 所走的距離。', r'Find the distance travelled by the object from P to Q.',
       r'$s=r\theta=2.0\times%s=%s$ m \quad 1A' % (sf(th, 3), sf(R * th, 3)), r'$s=r\theta=2.0\times%s=%s$ m \quad 1A' % (sf(th, 3), sf(R * th, 3)), '1A'),
     P(2, 3, r'求物體的角速度及速率。', r'Find the angular speed and the speed of the object.',
       r'$\omega=\dfrac{%s}{1.25}=%s$ rad s$^{-1}$ \quad 1A\\$v=\dfrac{%s}{1.25}=%s$ m s$^{-1}$ \quad 1A' % (sf(th, 3), sf(th / t, 3), sf(R * th, 3), sf(R * th / t, 3)),
       r'$\omega=\dfrac{%s}{1.25}=%s$ rad s$^{-1}$ \quad 1A\\$v=\dfrac{%s}{1.25}=%s$ m s$^{-1}$ \quad 1A' % (sf(th, 3), sf(th / t, 3), sf(R * th, 3), sf(R * th / t, 3)), '1A+1A'),
     P(2, 3, r'求物體由 P 至 Q 的位移的大小。', r'Find the magnitude of the displacement of the object from P to Q.',
       r'位移是弦 PQ：$2r\sin\dfrac{150^\circ}{2}$ \quad 1M\\$=2(2.0)\sin75^\circ=%s$ m \quad 1A' % sf(2 * R * math.sin(math.radians(75)), 3),
       r'The displacement is the chord PQ: $2r\sin\dfrac{150^\circ}{2}$ \quad 1M\\$=2(2.0)\sin75^\circ=%s$ m \quad 1A' % sf(2 * R * math.sin(math.radians(75)), 3), '1M+1A')],
    **figs(arc_fig, 1.8, 150, '2.0 m', r'$150^\circ$')))

# SQ-K12 中：航拍機環繞拍攝
r, v = 30.0, 6.0
Tq = 2 * PI * r / v
w = v / r
Q.append(sq(2, r'一架航拍機在水平面上以勻速率 6.0 m s$^{-1}$ 繞一座塔作半徑 30 m 的圓周飛行，機上的鏡頭一直對準塔的中心。',
    r'A drone flies at a constant speed of 6.0 m s$^{-1}$ in a horizontal circle of radius 30 m round a tower. Its camera always points at the centre of the tower.',
    [P(2, 2, r'求航拍機的周期。', r'Find the period of the drone.',
       r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(30)}{6.0}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tq, 3), r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(30)}{6.0}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tq, 3), '1M+1A'),
     P(1, 2, r'求航拍機的角速度。', r'Find the angular speed of the drone.',
       r'$\omega=\dfrac{v}{r}=\dfrac{6.0}{30}=0.20$ rad s$^{-1}$ \quad 1A', r'$\omega=\dfrac{v}{r}=\dfrac{6.0}{30}=0.20$ rad s$^{-1}$ \quad 1A', '1A'),
     P(1, 2, r'鏡頭由對準塔的北面轉至對準塔的東面（轉過 $90^\circ$）需時多少？', r'How long does it take for the camera to turn from viewing the north side of the tower to viewing its east side (through $90^\circ$)?',
       r'$t=\dfrac{\pi/2}{0.20}=%s$ s（或 $\dfrac{T}{4}$） \quad 1A' % sf(PI / 2 / 0.2, 3), r'$t=\dfrac{\pi/2}{0.20}=%s$ s (or $\dfrac{T}{4}$) \quad 1A' % sf(PI / 2 / 0.2, 3), '1A'),
     P(2, 2, r'若航拍機改為沿半徑 60 m 的圓周飛行，而周期不變，求它的新速率。', r'If the drone instead flies round a circle of radius 60 m with the same period, find its new speed.',
       r'$\omega$ 不變，$v=r\omega=60\times0.20$ \quad 1M\\$=12$ m s$^{-1}$ \quad 1A', r'$\omega$ is unchanged, $v=r\omega=60\times0.20$ \quad 1M\\$=12$ m s$^{-1}$ \quad 1A', '1M+1A')]))

# SQ-K13 中：v–r 線圖兩塊圓盤
Q.append(sq(2, r'兩塊圓盤 X 和 Y 各自繞中心勻速轉動。下圖顯示每塊圓盤上各點的速率 $v$ 與該點和中心的距離 $r$ 的關係。',
    r'Two discs X and Y each rotate steadily about their centres. The graph shows how the speed $v$ of a point on each disc varies with its distance $r$ from the centre.',
    [P(1, 2, r'求 X 的角速度。', r'Find the angular speed of X.',
       r'$\omega_X=$ 斜率 $=\dfrac{4.0}{0.20}=20$ rad s$^{-1}$ \quad 1A', r'$\omega_X=$ slope $=\dfrac{4.0}{0.20}=20$ rad s$^{-1}$ \quad 1A', '1A'),
     P(2, 3, r'求 Y 每分鐘轉多少圈。', r'Find the number of revolutions made by Y per minute.',
       r'$\omega_Y=\dfrac{2.5}{0.20}=12.5$ rad s$^{-1}$ \quad 1M\\每分鐘轉數 $=\dfrac{12.5\times60}{2\pi}=%s$ \quad 1A' % sf(12.5 * 60 / (2 * PI), 3),
       r'$\omega_Y=\dfrac{2.5}{0.20}=12.5$ rad s$^{-1}$ \quad 1M\\Revolutions per minute $=\dfrac{12.5\times60}{2\pi}=%s$ \quad 1A' % sf(12.5 * 60 / (2 * PI), 3), '1M+1A'),
     P(2, 2, r'哪一塊圓盤轉一圈需時較長？解釋你的答案。', r'Which disc takes longer to make one revolution? Explain your answer.',
       r'Y \quad 1\\Y 的線較平（斜率即 $\omega$ 較小），$T=\dfrac{2\pi}{\omega}$ 較大 \quad 1', r'Y \quad 1\\Y’s line is less steep (smaller slope, i.e. smaller $\omega$), so $T=\dfrac{2\pi}{\omega}$ is larger \quad 1', '1+1')],
    **gfig(0.20, 4.0, 0.02, 0.5, lines=[([(0, 0), (0.20, 4.0)], 'very thick', 'X', 'right'), ([(0, 0), (0.20, 2.5)], 'very thick,dashed', 'Y', 'right')],
           xlab=r'$r$ / m', ylab=r'$v$ / m s$^{-1}$', xl=2, yl=2)))

# SQ-K14 難：車速錶與輪胎
v = 90 / 3.6
w = v / 0.31
Q.append(sq(3, r'一輛汽車的車速錶由車輪的角速度計算車速，計算時假設輪胎半徑為 0.31 m。車輪不打滑。',
    r'The speedometer of a car calculates the speed of the car from the angular speed of its wheels, assuming a tyre radius of 0.31 m. The wheels do not slip.',
    [P(2, 2, r'汽車以 90 km h$^{-1}$ 行駛（輪胎半徑為 0.31 m）。求車輪的角速度。', r'The car travels at 90 km h$^{-1}$ (tyre radius 0.31 m). Find the angular speed of a wheel.',
       r'$v=\dfrac{90}{3.6}=25$ m s$^{-1}$ \quad 1M\\$\omega=\dfrac{25}{0.31}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3),
       r'$v=\dfrac{90}{3.6}=25$ m s$^{-1}$ \quad 1M\\$\omega=\dfrac{25}{0.31}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), '1M+1A'),
     P(1, 2, r'車輪每分鐘轉多少圈？', r'How many revolutions does a wheel make per minute?',
       r'$\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w, 3), sf(w * 60 / (2 * PI), 3)), r'$\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w, 3), sf(w * 60 / (2 * PI), 3)), '1A'),
     P(3, 4, r'車主把輪胎換成半徑 0.33 m 的輪胎，但沒有調校車速錶。當車速錶顯示 90 km h$^{-1}$ 時，汽車的實際速率是多少？車速錶的讀數比實際速率大還是小？',
       r'The owner changes to tyres of radius 0.33 m but does not adjust the speedometer. When the speedometer shows 90 km h$^{-1}$, what is the actual speed of the car? Is the reading larger or smaller than the actual speed?',
       r'讀數 90 km h$^{-1}$ 表示 $\omega=%s$ rad s$^{-1}$ \quad 1M\\實際速率 $=0.33\times%s=%s$ m s$^{-1}$（$%s$ km h$^{-1}$） \quad 1A\\讀數比實際速率小 \quad 1' % (sf(w, 3), sf(w, 3), sf(0.33 * w, 3), sf(0.33 * w * 3.6, 3)),
       r'A reading of 90 km h$^{-1}$ means $\omega=%s$ rad s$^{-1}$ \quad 1M\\Actual speed $=0.33\times%s=%s$ m s$^{-1}$ ($%s$ km h$^{-1}$) \quad 1A\\The reading is smaller than the actual speed \quad 1' % (sf(w, 3), sf(w, 3), sf(0.33 * w, 3), sf(0.33 * w * 3.6, 3)), '1M+1A+1')]))

# SQ-K15 易：填表
wI = 1500 * 2 * PI / 60
Q.append(sq(1, r'下表列出三件勻速轉動的物件的部分資料。',
    r'The table gives some information about three objects rotating steadily.',
    [P(2, 2, r'求物件 I 的周期及角速度。', r'Find the period and the angular speed of object I.',
       r'$T=\dfrac{60}{1500}=0.040$ s \quad 1A\\$\omega=\dfrac{2\pi}{0.040}=%s$ rad s$^{-1}$ \quad 1A' % sf(wI, 3),
       r'$T=\dfrac{60}{1500}=0.040$ s \quad 1A\\$\omega=\dfrac{2\pi}{0.040}=%s$ rad s$^{-1}$ \quad 1A' % sf(wI, 3), '1A+1A'),
     P(2, 2, r'求物件 II 每分鐘的轉數及角速度。', r'Find the revolutions per minute and the angular speed of object II.',
       r'每分鐘轉數 $=\dfrac{60}{0.25}=240$ \quad 1A\\$\omega=\dfrac{2\pi}{0.25}=%s$ rad s$^{-1}$ \quad 1A' % sf(2 * PI / 0.25, 3),
       r'Revolutions per minute $=\dfrac{60}{0.25}=240$ \quad 1A\\$\omega=\dfrac{2\pi}{0.25}=%s$ rad s$^{-1}$ \quad 1A' % sf(2 * PI / 0.25, 3), '1A+1A'),
     P(2, 2, r'求物件 III 的周期及每分鐘的轉數。', r'Find the period and the revolutions per minute of object III.',
       r'$T=\dfrac{2\pi}{3.0}=%s$ s \quad 1A\\每分鐘轉數 $=\dfrac{60}{%s}=%s$ \quad 1A' % (sf(2 * PI / 3, 3), sf(2 * PI / 3, 3), sf(60 * 3 / (2 * PI), 3)),
       r'$T=\dfrac{2\pi}{3.0}=%s$ s \quad 1A\\Revolutions per minute $=\dfrac{60}{%s}=%s$ \quad 1A' % (sf(2 * PI / 3, 3), sf(2 * PI / 3, 3), sf(60 * 3 / (2 * PI), 3)), '1A+1A')],
    **tfig([(('物件', 'Object'), ['I', 'II', 'III']),
            (('每分鐘轉數', 'rev per minute'), ['1500', '?', '?']),
            (('周期 / s', 'period / s'), ['?', '0.25', '?']),
            ((r'角速度 / rad s$^{-1}$', r'angular speed / rad s$^{-1}$'), ['?', '?', '3.0'])], hw=4.6, cw=1.6)))

# SQ-K16 中：玩具車圈速（數據表）
r = 1.5
lap = 6.2
Q.append(sq(2, r'一架玩具車沿半徑 1.5 m 的圓形路軌行駛。一名學生在玩具車每次經過起點時記下秒錶的讀數，結果如下表所示。',
    r'A toy car runs round a circular track of radius 1.5 m. A student records the stop-watch reading each time the car passes the starting point. The results are shown in the table.',
    [P(1, 2, r'表中的數據如何顯示玩具車在作勻速圓周運動？', r'How do the data in the table show that the car is in uniform circular motion?',
       r'每一圈所需的時間都相同（6.2 s），所以速率不變。 \quad 1', r'Each lap takes the same time (6.2 s), so the speed is constant. \quad 1', '1'),
     P(2, 3, r'求玩具車的角速度。', r'Find the angular speed of the car.',
       r'$T=6.2$ s \quad 1M\\$\omega=\dfrac{2\pi}{6.2}=%s$ rad s$^{-1}$ \quad 1A' % sf(2 * PI / lap, 3), r'$T=6.2$ s \quad 1M\\$\omega=\dfrac{2\pi}{6.2}=%s$ rad s$^{-1}$ \quad 1A' % sf(2 * PI / lap, 3), '1M+1A'),
     P(1, 2, r'求玩具車的速率。', r'Find the speed of the car.',
       r'$v=1.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(2 * PI / lap, 3), sf(r * 2 * PI / lap, 3)), r'$v=1.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(2 * PI / lap, 3), sf(r * 2 * PI / lap, 3)), '1A'),
     P(2, 2, r'後來電池電力減弱，每一圈所需的時間逐漸增加。玩具車是否仍在作勻速圓周運動？解釋你的答案。',
       r'Later the battery runs down and each lap takes longer than the one before. Is the car still in uniform circular motion? Explain your answer.',
       r'不是。 \quad 1\\每圈時間增加表示速率（角速度）在減少，勻速圓周運動的速率必須不變。 \quad 1',
       r'No. \quad 1\\Longer lap times mean the speed (angular speed) is decreasing; uniform circular motion requires a constant speed. \quad 1', '1+1')],
    **tfig([(('經過起點的次數', 'Times passing start'), ['0', '1', '2', '3', '4']), (('秒錶讀數 / s', 'Stop-watch reading / s'), ['0', '6.2', '12.4', '18.6', '24.8'])], hw=4.4, cw=1.3)))

# SQ-K17 中：溜冰員旋轉
w1 = 2 * PI * 3.0
w2 = 2 * PI * 8.0
Q.append(sq(2, r'一名花式溜冰員在冰上原地旋轉，每秒轉 3.0 圈。她伸直雙臂時，指尖與轉軸相距 0.75 m。',
    r'A figure skater spins on the spot at 3.0 revolutions per second. With her arms stretched out, her fingertips are 0.75 m from the axis of rotation.',
    [P(1, 2, r'求她的角速度。', r'Find her angular speed.', r'$\omega=2\pi(3.0)=%s$ rad s$^{-1}$ \quad 1A' % sf(w1, 3), r'$\omega=2\pi(3.0)=%s$ rad s$^{-1}$ \quad 1A' % sf(w1, 3), '1A'),
     P(1, 2, r'求她指尖的速率。', r'Find the speed of her fingertips.', r'$v=0.75\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w1, 3), sf(0.75 * w1, 3)), r'$v=0.75\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w1, 3), sf(0.75 * w1, 3)), '1A'),
     P(2, 3, r'她把雙臂收回胸前，指尖與轉軸相距 0.25 m，轉速增至每秒 8.0 圈。求她指尖的新速率。',
       r'She pulls her arms in so that her fingertips are 0.25 m from the axis, and her rate of spin increases to 8.0 revolutions per second. Find the new speed of her fingertips.',
       r'$\omega^\prime=2\pi(8.0)=%s$ rad s$^{-1}$ \quad 1M\\$v^\prime=0.25\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w2, 3), sf(w2, 3), sf(0.25 * w2, 3)),
       r'$\omega^\prime=2\pi(8.0)=%s$ rad s$^{-1}$ \quad 1M\\$v^\prime=0.25\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w2, 3), sf(w2, 3), sf(0.25 * w2, 3)), '1M+1A'),
     P(1, 2, r'以新的轉速，她轉 5 圈需時多少？', r'At the new rate, how long does she take to make 5 revolutions?',
       r'$t=\dfrac{5}{8.0}=0.625$ s \quad 1A', r'$t=\dfrac{5}{8.0}=0.625$ s \quad 1A', '1A')]))

# SQ-K18 中：機場雷達
w = 15 * 2 * PI / 60
Q.append(sq(2, r'機場的雷達天線在水平面上以每分鐘 15 轉的轉速勻速轉動。雷達波束的闊度為 0.035 rad，天線每次轉到對準飛機時便偵測到飛機一次。',
    r'The radar antenna at an airport rotates steadily in a horizontal plane at 15 revolutions per minute. The radar beam is 0.035 rad wide, and the aircraft is detected each time the antenna points at it.',
    [P(1, 2, r'求天線的周期。', r'Find the period of the antenna.', r'$T=\dfrac{60}{15}=4.0$ s \quad 1A', r'$T=\dfrac{60}{15}=4.0$ s \quad 1A', '1A'),
     P(1, 2, r'求天線的角速度。', r'Find the angular speed of the antenna.', r'$\omega=\dfrac{2\pi}{4.0}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), r'$\omega=\dfrac{2\pi}{4.0}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), '1A'),
     P(2, 3, r'每次掃過時，一架（可視為靜止的）飛機停留在雷達波束內的時間是多少？', r'In each sweep, for how long does an aircraft (which may be taken as stationary) stay inside the radar beam?',
       r'$t=\dfrac{\theta}{\omega}=\dfrac{0.035}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(w, 3), sf(0.035 / w, 3)), r'$t=\dfrac{\theta}{\omega}=\dfrac{0.035}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(w, 3), sf(0.035 / w, 3)), '1M+1A'),
     P(1, 2, r'若天線的轉速加倍，雷達每分鐘偵測到飛機多少次？', r'If the rate of rotation of the antenna is doubled, how many times per minute is the aircraft detected?',
       r'每分鐘 30 轉，即偵測 30 次 \quad 1A', r'30 revolutions per minute, i.e. 30 detections \quad 1A', '1A')]))

# SQ-K19 難：光門量度轉速
Tg = 0.040
w = 2 * PI / Tg
Q.append(sq(3, r'下圖顯示一塊勻速轉動的圓盤，圓盤邊緣附近有一條窄縫，與轉軸相距 0.080 m。每當窄縫經過光門，光線便穿過窄縫，數據記錄器記錄一個脈衝。相鄰兩個脈衝相隔 0.040 s。',
    r'The figure shows a disc rotating steadily. There is a narrow slot near its edge, 0.080 m from the axis. Each time the slot passes the light gate, light passes through the slot and the data logger records a pulse. Successive pulses are 0.040 s apart.',
    [P(2, 2, r'求圓盤每分鐘的轉數。', r'Find the number of revolutions made by the disc per minute.',
       r'$T=0.040$ s \quad 1M\\每分鐘轉數 $=\dfrac{60}{0.040}=1500$ \quad 1A', r'$T=0.040$ s \quad 1M\\Revolutions per minute $=\dfrac{60}{0.040}=1500$ \quad 1A', '1M+1A'),
     P(2, 3, r'求窄縫的速率。', r'Find the speed of the slot.',
       r'$\omega=\dfrac{2\pi}{0.040}=%s$ rad s$^{-1}$ \quad 1M\\$v=0.080\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(w, 3), sf(0.08 * w, 3)),
       r'$\omega=\dfrac{2\pi}{0.040}=%s$ rad s$^{-1}$ \quad 1M\\$v=0.080\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(w, 3), sf(0.08 * w, 3)), '1M+1A'),
     P(2, 3, r'把圓盤換成一塊有 4 條等距窄縫的圓盤，轉速不變。(i) 相鄰兩個脈衝相隔多久？(ii) 若某次記錄到的脈衝相隔 0.0080 s，此時圓盤的角速度是多少？',
       r'The disc is replaced by one with 4 equally spaced slots, rotating at the same rate. (i) How far apart in time are successive pulses? (ii) If the pulses recorded later are 0.0080 s apart, what is the angular speed of the disc then?',
       r'(i) $\dfrac{0.040}{4}=0.010$ s \quad 1A\\(ii) $T=4\times0.0080=0.032$ s，$\omega=\dfrac{2\pi}{0.032}=%s$ rad s$^{-1}$ \quad 1A' % sf(2 * PI / 0.032, 3),
       r'(i) $\dfrac{0.040}{4}=0.010$ s \quad 1A\\(ii) $T=4\times0.0080=0.032$ s, $\omega=\dfrac{2\pi}{0.032}=%s$ rad s$^{-1}$ \quad 1A' % sf(2 * PI / 0.032, 3), '1A+1A')],
    **figs(gate_fig)))

# SQ-K20 易：風力發電機
w = 15 * 2 * PI / 60
Q.append(sq(1, r'下圖顯示一部風力發電機，每片葉片長 40 m（由轉軸量至葉尖）。葉片以每分鐘 15 轉的轉速勻速轉動。',
    r'The figure shows a wind turbine. Each blade is 40 m long (measured from the axis to the tip). The blades rotate steadily at 15 revolutions per minute.',
    [P(2, 2, r'求葉片的角速度。', r'Find the angular speed of the blades.',
       r'$\omega=\dfrac{15\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), r'$\omega=\dfrac{15\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), '1M+1A'),
     P(1, 2, r'求葉尖的速率。', r'Find the speed of a blade tip.', r'$v=40\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(40 * w, 3)), r'$v=40\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(40 * w, 3)), '1A'),
     P(1, 2, r'葉片在 1.0 s 內轉過多少度？', r'Through how many degrees do the blades turn in 1.0 s?',
       r'$\dfrac{15\times360^\circ}{60}=90^\circ$ \quad 1A', r'$\dfrac{15\times360^\circ}{60}=90^\circ$ \quad 1A', '1A'),
     P(1, 2, r'求葉片上與轉軸相距 20 m 的一點的速率。', r'Find the speed of a point on a blade 20 m from the axis.',
       r'$v=20\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(20 * w, 3)), r'$v=20\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(20 * w, 3)), '1A')],
    **figs(turbine_fig)))

# =====================================================================
# 向心加速度：SQ（10）
# =====================================================================
T = 'acc'

# SQ-A1 易：迴旋處
Q.append(sq(1, r'一輛汽車以勻速率 8.0 m s$^{-1}$ 沿半徑 20 m 的迴旋處行駛。',
    r'A car travels round a roundabout of radius 20 m at a constant speed of 8.0 m s$^{-1}$.',
    [P(2, 2, r'求汽車的向心加速度。', r'Find the centripetal acceleration of the car.',
       r'$a=\dfrac{v^2}{r}=\dfrac{8.0^2}{20}$ \quad 1M\\$=3.2$ m s$^{-2}$ \quad 1A', r'$a=\dfrac{v^2}{r}=\dfrac{8.0^2}{20}$ \quad 1M\\$=3.2$ m s$^{-2}$ \quad 1A', '1M+1A'),
     P(1, 1, r'加速度的方向是怎樣的？', r'What is the direction of the acceleration?',
       r'沿半徑指向迴旋處的圓心 \quad 1', r'Along the radius towards the centre of the roundabout \quad 1', '1'),
     P(2, 2, r'汽車的速率不變，解釋為何汽車仍有加速度。', r'The speed of the car is constant. Explain why the car still has an acceleration.',
       r'汽車的運動方向不斷改變，所以速度（向量）不斷改變 \quad 1\\速度改變即表示有加速度 \quad 1',
       r'The direction of motion keeps changing, so the velocity (a vector) keeps changing \quad 1\\A changing velocity means there is an acceleration \quad 1', '1+1')]))

# SQ-A2 中：四分一周的速度改變（圖）
v, r = 3.0, 0.60
tq = (PI * r / 2) / v
dv = v * math.sqrt(2)
Q.append(sq(2, r'下圖為俯視圖。一個小球在光滑水平桌面上繞 O 點沿逆時針方向作半徑 0.60 m 的勻速圓周運動，速率為 3.0 m s$^{-1}$。小球在 P 點時向北運動，四分一周後到達 Q 點，此時向西運動。',
    r'The figure is a top view. A small ball moves anticlockwise about O in uniform circular motion of radius 0.60 m on a smooth horizontal table at a speed of 3.0 m s$^{-1}$. At P the ball moves due north; a quarter of a revolution later it reaches Q, moving due west.',
    [P(2, 3, r'求小球由 P 至 Q 期間速度改變的大小和方向。', r'Find the magnitude and direction of the change in velocity of the ball from P to Q.',
       r'$\Delta\vec v=\vec v_Q-\vec v_P$，兩者互相垂直：$|\Delta\vec v|=\sqrt{3.0^2+3.0^2}=%s$ m s$^{-1}$ \quad 1A\\方向：西南（由弧 PQ 的中點指向 O） \quad 1A' % sf(dv, 3),
       r'$\Delta\vec v=\vec v_Q-\vec v_P$ with the two perpendicular: $|\Delta\vec v|=\sqrt{3.0^2+3.0^2}=%s$ m s$^{-1}$ \quad 1A\\Direction: south-west (towards O from the midpoint of the arc PQ) \quad 1A' % sf(dv, 3), '1A+1A'),
     P(2, 3, r'求小球由 P 至 Q 期間的平均加速度的大小。', r'Find the magnitude of the average acceleration of the ball from P to Q.',
       r'$t=\dfrac{\pi(0.60)/2}{3.0}=%s$ s \quad 1M\\平均加速度 $=\dfrac{%s}{%s}=%s$ m s$^{-2}$ \quad 1A' % (sf(tq, 3), sf(dv, 3), sf(tq, 3), sf(dv / tq, 3)),
       r'$t=\dfrac{\pi(0.60)/2}{3.0}=%s$ s \quad 1M\\Average acceleration $=\dfrac{%s}{%s}=%s$ m s$^{-2}$ \quad 1A' % (sf(tq, 3), sf(dv, 3), sf(tq, 3), sf(dv / tq, 3)), '1M+1A'),
     P(2, 3, r'求小球的向心加速度，並解釋為何它與 (b) 的答案不同。', r'Find the centripetal acceleration of the ball and explain why it differs from the answer to (b).',
       r'$a=\dfrac{3.0^2}{0.60}=15$ m s$^{-2}$ \quad 1A\\向心加速度是瞬時值，方向不斷改變；(b) 是整段時間的平均值，所以較小 \quad 1',
       r'$a=\dfrac{3.0^2}{0.60}=15$ m s$^{-2}$ \quad 1A\\The centripetal acceleration is an instantaneous value whose direction keeps changing; (b) is the average over the whole interval, so it is smaller \quad 1', '1A+1')],
    **figs(vel_fig)))

# SQ-A3 中：a 與 r（數據表）
rs = [0.05, 0.10, 0.15, 0.20]
w = 4.0
as_ = [x * w * w for x in rs]
Q.append(sq(2, r'一個水平轉盤以固定的角速度轉動。一名學生利用手機的加速度感應器，量度轉盤上不同位置的向心加速度 $a$，結果如下表所示（$r$ 為該位置與轉軸的距離）。',
    r'A horizontal turntable rotates at a fixed angular speed. A student uses the acceleration sensor of a phone to measure the centripetal acceleration $a$ at different positions on the turntable. The results are shown in the table ($r$ is the distance of the position from the axis).',
    [P(2, 3, r'利用表中的數據，證明 $a$ 與 $r$ 成正比。', r'Use the data in the table to show that $a$ is directly proportional to $r$.',
       r'$\dfrac{a}{r}=\dfrac{0.80}{0.05}=\dfrac{1.60}{0.10}=\dfrac{2.40}{0.15}=\dfrac{3.20}{0.20}=16$ s$^{-2}$ \quad 1M\\比值不變，所以 $a\propto r$ \quad 1',
       r'$\dfrac{a}{r}=\dfrac{0.80}{0.05}=\dfrac{1.60}{0.10}=\dfrac{2.40}{0.15}=\dfrac{3.20}{0.20}=16$ s$^{-2}$ \quad 1M\\The ratio is constant, so $a\propto r$ \quad 1', '1M+1'),
     P(2, 2, r'求轉盤的角速度。', r'Find the angular speed of the turntable.',
       r'$a=r\omega^2$，$\omega^2=16$ \quad 1M\\$\omega=4.0$ rad s$^{-1}$ \quad 1A', r'$a=r\omega^2$, $\omega^2=16$ \quad 1M\\$\omega=4.0$ rad s$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'預測與轉軸相距 0.25 m 的一點的向心加速度及速率。', r'Predict the centripetal acceleration and the speed of a point 0.25 m from the axis.',
       r'$a=0.25\times16=4.0$ m s$^{-2}$ \quad 1A\\$v=0.25\times4.0=1.0$ m s$^{-1}$ \quad 1A', r'$a=0.25\times16=4.0$ m s$^{-2}$ \quad 1A\\$v=0.25\times4.0=1.0$ m s$^{-1}$ \quad 1A', '1A+1A')],
    **tfig([(r'$r$ / m', ['0.05', '0.10', '0.15', '0.20']), (r'$a$ / m s$^{-2}$', ['%.2f' % x for x in as_])], hw=2.4, cw=1.5)))

# SQ-A4 中：直升機旋翼
w = 300 * 2 * PI / 60
Q.append(sq(2, r'一架直升機的主旋翼以每分鐘 300 轉的轉速勻速轉動，每片旋翼長 5.5 m（由轉軸量至翼尖）。取 $g=9.81$ m s$^{-2}$。',
    r'The main rotor of a helicopter rotates steadily at 300 revolutions per minute. Each blade is 5.5 m long (measured from the axis to the tip). Take $g=9.81$ m s$^{-2}$.',
    [P(1, 2, r'求旋翼的角速度。', r'Find the angular speed of the rotor.', r'$\omega=\dfrac{300\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), r'$\omega=\dfrac{300\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), '1A'),
     P(1, 2, r'求翼尖的速率。', r'Find the speed of a blade tip.', r'$v=5.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(5.5 * w, 3)), r'$v=5.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(5.5 * w, 3)), '1A'),
     P(2, 3, r'求翼尖的向心加速度，並以 $g$ 的倍數表示。', r'Find the centripetal acceleration of a blade tip and express it as a multiple of $g$.',
       r'$a=r\omega^2=5.5\times%s^2=%s$ m s$^{-2}$ \quad 1A\\$\dfrac{a}{g}=%s$，即約 $%s\,g$ \quad 1A' % (sf(w, 3), sf(5.5 * w * w, 3), sf(5.5 * w * w / 9.81, 3), sf(5.5 * w * w / 9.81, 3)),
       r'$a=r\omega^2=5.5\times%s^2=%s$ m s$^{-2}$ \quad 1A\\$\dfrac{a}{g}=%s$, i.e. about $%s\,g$ \quad 1A' % (sf(w, 3), sf(5.5 * w * w, 3), sf(5.5 * w * w / 9.81, 3), sf(5.5 * w * w / 9.81, 3)), '1A+1A'),
     P(1, 2, r'旋翼中點的向心加速度是翼尖的多少倍？', r'The centripetal acceleration at the midpoint of a blade is how many times that at the tip?',
       r'$a\propto r$（$\omega$ 相同），所以是 $\dfrac{1}{2}$ 倍 \quad 1A', r'$a\propto r$ (same $\omega$), so $\dfrac{1}{2}$ times \quad 1A', '1A')]))

# SQ-A5 難：a–v² 線圖
Q.append(sq(3, r'一名學生讓一架玩具車以不同的速率 $v$ 沿某圓形路軌勻速行駛，並量度玩具車的向心加速度 $a$。下圖顯示 $a$ 對 $v^2$ 的線圖。',
    r'A student makes a toy car run steadily round a circular track at different speeds $v$ and measures the centripetal acceleration $a$ of the car. The graph shows $a$ against $v^2$.',
    [P(2, 3, r'利用線圖求路軌的半徑。', r'Use the graph to find the radius of the track.',
       r'斜率 $=\dfrac{1}{r}=\dfrac{5.0}{4.0}=1.25$ m$^{-1}$ \quad 1M\\$r=0.80$ m \quad 1A', r'Slope $=\dfrac{1}{r}=\dfrac{5.0}{4.0}=1.25$ m$^{-1}$ \quad 1M\\$r=0.80$ m \quad 1A', '1M+1A'),
     P(1, 2, r'當玩具車的速率為 1.5 m s$^{-1}$ 時，其向心加速度是多少？', r'What is the centripetal acceleration of the car when its speed is 1.5 m s$^{-1}$?',
       r'$a=\dfrac{1.5^2}{0.80}=%s$ m s$^{-2}$ \quad 1A' % sf(2.25 / 0.8, 3), r'$a=\dfrac{1.5^2}{0.80}=%s$ m s$^{-2}$ \quad 1A' % sf(2.25 / 0.8, 3), '1A'),
     P(2, 3, r'若改用半徑 0.40 m 的路軌重做實驗，新的線圖與原來的線圖有何不同？解釋你的答案。',
       r'If the experiment is repeated with a track of radius 0.40 m, how does the new graph differ from the original one? Explain your answer.',
       r'新線圖仍是穿過原點的直線，但斜率加倍（2.5 m$^{-1}$） \quad 1\\因為斜率 $=\dfrac{1}{r}$，$r$ 減半 \quad 1',
       r'The new graph is still a straight line through the origin, but its slope is doubled (2.5 m$^{-1}$) \quad 1\\because the slope $=\dfrac{1}{r}$ and $r$ is halved \quad 1', '1+1')],
    **gfig(5, 7, 0.5, 1, lines=[([(0, 0), (5, 6.25)], 'very thick', None, None)], xlab=r'$v^2$ / m$^2$ s$^{-2}$', ylab=r'$a$ / m s$^{-2}$', xl=2, yl=1, marks=[(4.0, 5.0)])))

# SQ-A6 中：機師離心機訓練
a6 = 6 * 9.81
w = math.sqrt(a6 / 8.0)
Q.append(sq(2, r'空軍機師在一部訓練用的旋轉臂機器中受訓。座艙與轉軸相距 8.0 m，並在水平面上作勻速圓周運動。訓練要求座艙的向心加速度為 $6g$。取 $g=9.81$ m s$^{-2}$。',
    r'Air force pilots train in a machine with a rotating arm. The cabin is 8.0 m from the axis and moves in uniform circular motion in a horizontal plane. The training requires a centripetal acceleration of $6g$ for the cabin. Take $g=9.81$ m s$^{-2}$.',
    [P(2, 3, r'求所需的角速度。', r'Find the angular speed required.',
       r'$a=r\omega^2$：$6(9.81)=8.0\omega^2$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), r'$a=r\omega^2$: $6(9.81)=8.0\omega^2$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), '1M+1A'),
     P(1, 2, r'旋轉臂每分鐘轉多少圈？', r'How many revolutions does the arm make per minute?',
       r'$\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w, 3), sf(w * 60 / (2 * PI), 3)), r'$\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w, 3), sf(w * 60 / (2 * PI), 3)), '1A'),
     P(1, 2, r'求座艙的速率。', r'Find the speed of the cabin.', r'$v=8.0\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(8 * w, 3)), r'$v=8.0\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w, 3), sf(8 * w, 3)), '1A'),
     P(1, 2, r'若要把向心加速度增至 $9g$ 而半徑不變，角速度應變為原來的多少倍？', r'To increase the centripetal acceleration to $9g$ with the same radius, the angular speed must become how many times the original?',
       r'$\omega\propto\sqrt{a}$：$\sqrt{\dfrac{9}{6}}=%s$ 倍 \quad 1A' % sf(math.sqrt(1.5), 3), r'$\omega\propto\sqrt{a}$: $\sqrt{\dfrac{9}{6}}=%s$ times \quad 1A' % sf(math.sqrt(1.5), 3), '1A')]))

# SQ-A7 易：跑手彎道
Q.append(sq(1, r'一名跑手以勻速率 9.0 m s$^{-1}$ 跑過半徑 36 m 的彎道。',
    r'A runner runs round a bend of radius 36 m at a constant speed of 9.0 m s$^{-1}$.',
    [P(2, 2, r'求跑手的向心加速度。', r'Find the centripetal acceleration of the runner.',
       r'$a=\dfrac{9.0^2}{36}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(81 / 36, 3), r'$a=\dfrac{9.0^2}{36}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(81 / 36, 3), '1M+1A'),
     P(1, 2, r'若他以相同速率跑過半徑 45 m 的彎道，求他的向心加速度。', r'If he runs round a bend of radius 45 m at the same speed, find his centripetal acceleration.',
       r'$a=\dfrac{9.0^2}{45}=%s$ m s$^{-2}$ \quad 1A' % sf(81 / 45, 2), r'$a=\dfrac{9.0^2}{45}=%s$ m s$^{-2}$ \quad 1A' % sf(81 / 45, 2), '1A'),
     P(1, 2, r'在半徑 36 m 的彎道上，若他的速率增至 10 m s$^{-1}$，向心加速度變為原來的多少倍？', r'On the 36 m bend, if his speed increases to 10 m s$^{-1}$, his centripetal acceleration becomes how many times the original?',
       r'$a\propto v^2$：$\left(\dfrac{10}{9.0}\right)^2=%s$ 倍 \quad 1A' % sf(100 / 81, 3), r'$a\propto v^2$: $\left(\dfrac{10}{9.0}\right)^2=%s$ times \quad 1A' % sf(100 / 81, 3), '1A')]))

# SQ-A8 難：皮帶滑輪的向心加速度
wX = 1200 * 2 * PI / 60
vb = 0.025 * wX
aX = vb * wX
aY = vb ** 2 / 0.075
Q.append(sq(3, r'下圖中，電動機的滑輪 X（半徑 2.5 cm）以每分鐘 1200 轉的轉速勻速轉動，並以皮帶帶動滑輪 Y（半徑 7.5 cm），皮帶不打滑。',
    r'In the figure, pulley X of a motor (radius 2.5 cm) rotates steadily at 1200 revolutions per minute and drives pulley Y (radius 7.5 cm) by a belt that does not slip.',
    [P(2, 2, r'求皮帶的速率。', r'Find the speed of the belt.',
       r'$\omega_X=\dfrac{1200\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$v=0.025\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(wX, 3), sf(wX, 3), sf(vb, 3)),
       r'$\omega_X=\dfrac{1200\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$v=0.025\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(wX, 3), sf(wX, 3), sf(vb, 3)), '1M+1A'),
     P(2, 3, r'求 X 和 Y 邊緣上一點的向心加速度。', r'Find the centripetal accelerations of a point on the rim of X and of a point on the rim of Y.',
       r'$a_X=\dfrac{v^2}{r_X}=\dfrac{%s^2}{0.025}=%s$ m s$^{-2}$ \quad 1A\\$a_Y=\dfrac{%s^2}{0.075}=%s$ m s$^{-2}$ \quad 1A' % (sf(vb, 3), sf(aX, 3), sf(vb, 3), sf(aY, 3)),
       r'$a_X=\dfrac{v^2}{r_X}=\dfrac{%s^2}{0.025}=%s$ m s$^{-2}$ \quad 1A\\$a_Y=\dfrac{%s^2}{0.075}=%s$ m s$^{-2}$ \quad 1A' % (sf(vb, 3), sf(aX, 3), sf(vb, 3), sf(aY, 3)), '1A+1A'),
     P(2, 3, r'一名學生說：「由 $a=r\omega^2$ 可知，半徑較大的 Y 邊緣的向心加速度較大。」指出他的錯誤。',
       r'A student says, "From $a=r\omega^2$, the rim of Y, which has the larger radius, has the larger centripetal acceleration." Point out his mistake.',
       r'$a=r\omega^2$ 只在 $\omega$ 相同時才可得出 $a\propto r$ \quad 1\\兩個滑輪的 $\omega$ 不同，相同的是邊緣速率 $v$；由 $a=\dfrac{v^2}{r}$，半徑較大的 Y 加速度較小 \quad 1',
       r'$a\propto r$ follows from $a=r\omega^2$ only when $\omega$ is the same \quad 1\\The two pulleys have different $\omega$; it is the rim speed $v$ that is the same, so by $a=\dfrac{v^2}{r}$ the larger pulley Y has the smaller acceleration \quad 1', '1+1')],
    **figs(pulleys, 0.55, 1.5, '2.5 cm', '7.5 cm', names=(('X', 'X'), ('Y', 'Y')))))

# SQ-A9 中：轉盤上 X、Y
w = 120 * 2 * PI / 60
Q.append(sq(2, r'下圖為一個水平轉盤的俯視圖。轉盤以每分鐘 120 轉的轉速沿逆時針方向勻速轉動。X 點和 Y 點分別與轉軸 O 相距 0.10 m 和 0.25 m。',
    r'The figure is a top view of a horizontal turntable rotating anticlockwise steadily at 120 revolutions per minute. Points X and Y are 0.10 m and 0.25 m from the axis O respectively.',
    [P(1, 2, r'求轉盤的角速度。', r'Find the angular speed of the turntable.', r'$\omega=\dfrac{120\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), r'$\omega=\dfrac{120\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), '1A'),
     P(2, 3, r'求 X 和 Y 的向心加速度。', r'Find the centripetal accelerations of X and Y.',
       r'$a_X=0.10\times%s^2=%s$ m s$^{-2}$ \quad 1A\\$a_Y=0.25\times%s^2=%s$ m s$^{-2}$ \quad 1A' % (sf(w, 3), sf(0.1 * w * w, 3), sf(w, 3), sf(0.25 * w * w, 3)),
       r'$a_X=0.10\times%s^2=%s$ m s$^{-2}$ \quad 1A\\$a_Y=0.25\times%s^2=%s$ m s$^{-2}$ \quad 1A' % (sf(w, 3), sf(0.1 * w * w, 3), sf(w, 3), sf(0.25 * w * w, 3)), '1A+1A'),
     P(2, 2, r'描述 Y 的速度方向與加速度方向。', r'Describe the directions of the velocity and the acceleration of Y.',
       r'速度：沿圓周在 Y 點的切線方向（逆時針方向） \quad 1\\加速度：沿 YO 指向 O，與速度垂直 \quad 1',
       r'Velocity: along the tangent to the circle at Y (in the anticlockwise sense) \quad 1\\Acceleration: along YO towards O, perpendicular to the velocity \quad 1', '1+1')],
    **figs(disc, [('X', 0.36, 150), ('Y', 0.85, 20)])))

# SQ-A10 難：光碟恆定線速度
v, r1, r2 = 1.2, 0.025, 0.058
Q.append(sq(3, r'光碟機讀取光碟時，光碟以「恆定線速度」轉動：讀取點經過激光頭的速率一直保持 1.2 m s$^{-1}$。激光頭由與中心相距 2.5 cm 的內圈讀至相距 5.8 cm 的外圈。',
    r'When a disc drive reads an optical disc, the disc rotates at "constant linear velocity": the track passes the laser head at a constant speed of 1.2 m s$^{-1}$. The laser head reads from the inner track 2.5 cm from the centre to the outer track 5.8 cm from the centre.',
    [P(2, 3, r'求讀取內圈及外圈時光碟的角速度。', r'Find the angular speed of the disc when reading the inner track and the outer track.',
       r'$\omega_\text{內}=\dfrac{1.2}{0.025}=%s$ rad s$^{-1}$ \quad 1A\\$\omega_\text{外}=\dfrac{1.2}{0.058}=%s$ rad s$^{-1}$ \quad 1A' % (sf(v / r1, 3), sf(v / r2, 3)),
       r'$\omega_\text{inner}=\dfrac{1.2}{0.025}=%s$ rad s$^{-1}$ \quad 1A\\$\omega_\text{outer}=\dfrac{1.2}{0.058}=%s$ rad s$^{-1}$ \quad 1A' % (sf(v / r1, 3), sf(v / r2, 3)), '1A+1A'),
     P(1, 2, r'讀取內圈時，光碟每分鐘轉多少圈？', r'How many revolutions per minute does the disc make when reading the inner track?',
       r'$\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(v / r1, 3), sf(v / r1 * 60 / (2 * PI), 3)), r'$\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(v / r1, 3), sf(v / r1 * 60 / (2 * PI), 3)), '1A'),
     P(2, 3, r'讀取點在內圈還是外圈時的向心加速度較大？列出計算。', r'Is the centripetal acceleration of the point being read larger at the inner track or at the outer track? Show your working.',
       r'$a_\text{內}=\dfrac{1.2^2}{0.025}=%s$ m s$^{-2}$，$a_\text{外}=\dfrac{1.2^2}{0.058}=%s$ m s$^{-2}$ \quad 1M\\內圈較大（$v$ 相同時 $a\propto\dfrac{1}{r}$） \quad 1A' % (sf(v * v / r1, 3), sf(v * v / r2, 3)),
       r'$a_\text{inner}=\dfrac{1.2^2}{0.025}=%s$ m s$^{-2}$, $a_\text{outer}=\dfrac{1.2^2}{0.058}=%s$ m s$^{-2}$ \quad 1M\\Larger at the inner track ($a\propto\dfrac{1}{r}$ for the same $v$) \quad 1A' % (sf(v * v / r1, 3), sf(v * v / r2, 3)), '1M+1A')]))

# =====================================================================
# 角速度與周期：S（13）
# =====================================================================
T = 'kin'
w = 2400 * 2 * PI / 60
Q.append(s(1, 2, 3, r'一把抽氣扇的扇葉以每分鐘 2400 轉的轉速勻速轉動。求扇葉的角速度。',
    r'The blades of an exhaust fan rotate steadily at 2400 revolutions per minute. Find the angular speed of the blades.',
    r'$\omega=\dfrac{2400\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), r'$\omega=\dfrac{2400\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3)))

Q.append(s(1, 2, 3, r'一個旋轉展示架以角速度 0.35 rad s$^{-1}$ 勻速轉動。求它的周期。',
    r'A rotating display rack turns steadily at an angular speed of 0.35 rad s$^{-1}$. Find its period.',
    r'$T=\dfrac{2\pi}{\omega}=\dfrac{2\pi}{0.35}$ \quad 1M\\$=%s$ s \quad 1A' % sf(2 * PI / 0.35, 3), r'$T=\dfrac{2\pi}{\omega}=\dfrac{2\pi}{0.35}$ \quad 1M\\$=%s$ s \quad 1A' % sf(2 * PI / 0.35, 3)))

Q.append(s(1, 2, 3, r'一個絞盤以角速度 12 rad s$^{-1}$ 勻速轉動，絞盤上一點與轉軸相距 0.45 m。求該點的速率。',
    r'A winch rotates steadily at an angular speed of 12 rad s$^{-1}$. A point on the winch is 0.45 m from the axis. Find the speed of this point.',
    r'$v=r\omega=0.45\times12$ \quad 1M\\$=5.4$ m s$^{-1}$ \quad 1A', r'$v=r\omega=0.45\times12$ \quad 1M\\$=5.4$ m s$^{-1}$ \quad 1A'))

w = 72 * PI / 180
Q.append(s(1, 3, 4, r'一個拍攝產品用的電動轉台每秒勻速轉過 $72^\circ$。求轉台的角速度（以 rad s$^{-1}$ 計）及周期。',
    r'An electric turntable used for product photography turns steadily through $72^\circ$ every second. Find its angular speed (in rad s$^{-1}$) and its period.',
    r'$\omega=72\times\dfrac{\pi}{180}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A\\$T=\dfrac{360^\circ}{72^\circ\ \text{s}^{-1}}=5.0$ s \quad 1A' % sf(w, 3),
    r'$\omega=72\times\dfrac{\pi}{180}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A\\$T=\dfrac{360^\circ}{72^\circ\ \text{s}^{-1}}=5.0$ s \quad 1A' % sf(w, 3)))

v = 270 / 3.6
Q.append(s(2, 2, 3, r'一輛賽車以 270 km h$^{-1}$ 的勻速率沿一條可視為半徑 0.50 km 的圓形賽道行駛。求賽車跑一圈所需的時間。',
    r'A racing car travels at a constant speed of 270 km h$^{-1}$ round a track that may be taken as a circle of radius 0.50 km. Find the time for one lap.',
    r'$v=\dfrac{270}{3.6}=75$ m s$^{-1}$ \quad 1M\\$T=\dfrac{2\pi(500)}{75}=%s$ s \quad 1A' % sf(2 * PI * 500 / v, 3), r'$v=\dfrac{270}{3.6}=75$ m s$^{-1}$ \quad 1M\\$T=\dfrac{2\pi(500)}{75}=%s$ s \quad 1A' % sf(2 * PI * 500 / v, 3)))

w = 4.5 / 0.027
Q.append(s(2, 3, 4, r'一塊滑板以 4.5 m s$^{-1}$ 在平地上滑行，滑板輪的直徑為 5.4 cm，輪不打滑。求滑板輪的角速度及每分鐘的轉數。',
    r'A skateboard moves at 4.5 m s$^{-1}$ on level ground. The diameter of each wheel is 5.4 cm and the wheels do not slip. Find the angular speed of a wheel and its number of revolutions per minute.',
    r'$r=0.027$ m，$\omega=\dfrac{4.5}{0.027}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A\\每分鐘轉數 $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w, 3), sf(w, 3), sf(w * 60 / (2 * PI), 3)),
    r'$r=0.027$ m, $\omega=\dfrac{4.5}{0.027}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A\\Revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w, 3), sf(w, 3), sf(w * 60 / (2 * PI), 3))))

Q.append(s(1, 2, 3, r'一個輪以角速度 8.0 rad s$^{-1}$ 勻速轉動 1.0 分鐘。輪在這段時間內轉了多少圈？',
    r'A wheel rotates steadily at an angular speed of 8.0 rad s$^{-1}$ for 1.0 minute. How many revolutions does it make in this time?',
    r'$\theta=\omega t=8.0\times60=480$ rad \quad 1M\\圈數 $=\dfrac{480}{2\pi}=%s$ \quad 1A' % sf(480 / (2 * PI), 3), r'$\theta=\omega t=8.0\times60=480$ rad \quad 1M\\Number of revolutions $=\dfrac{480}{2\pi}=%s$ \quad 1A' % sf(480 / (2 * PI), 3)))

wB = 3000 * 2 * PI / 60 * 1.5 / 6.0
Q.append(s(2, 3, 4, r'一部打蛋器內，半徑 1.5 cm 的小齒輪以每分鐘 3000 轉的轉速帶動與它嚙合、半徑 6.0 cm 的大齒輪。求大齒輪的角速度。',
    r'Inside a food mixer, a small gear of radius 1.5 cm turning at 3000 revolutions per minute drives a large gear of radius 6.0 cm meshing with it. Find the angular speed of the large gear.',
    r'嚙合處速率相同：$r_1\omega_1=r_2\omega_2$ \quad 1M\\$\omega_1=\dfrac{3000\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$\omega_2=%s\times\dfrac{1.5}{6.0}=%s$ rad s$^{-1}$ \quad 1A' % (sf(3000 * 2 * PI / 60, 3), sf(3000 * 2 * PI / 60, 3), sf(wB, 3)),
    r'Same speed at the meshing point: $r_1\omega_1=r_2\omega_2$ \quad 1M\\$\omega_1=\dfrac{3000\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$\omega_2=%s\times\dfrac{1.5}{6.0}=%s$ rad s$^{-1}$ \quad 1A' % (sf(3000 * 2 * PI / 60, 3), sf(3000 * 2 * PI / 60, 3), sf(wB, 3))))

t9 = 15 * 12 / 11
Q.append(s(3, 3, 4, r'一個時鐘在 12:00 時，時針和分針重疊。求兩枝針第一次互相垂直時是 12:00 後多少分鐘。',
    r'At 12:00 the hour hand and the minute hand of a clock overlap. Find how many minutes after 12:00 the two hands are first perpendicular to each other.',
    r'$\omega_\text{分}=\dfrac{2\pi}{60}$，$\omega_\text{時}=\dfrac{2\pi}{720}$（rad min$^{-1}$） \quad 1M\\$(\omega_\text{分}-\omega_\text{時})t=\dfrac{\pi}{2}$ \quad 1M\\$t=\dfrac{180}{11}=%s$ min \quad 1A' % sf(t9, 3),
    r'$\omega_\text{min}=\dfrac{2\pi}{60}$, $\omega_\text{hr}=\dfrac{2\pi}{720}$ (rad min$^{-1}$) \quad 1M\\$(\omega_\text{min}-\omega_\text{hr})t=\dfrac{\pi}{2}$ \quad 1M\\$t=\dfrac{180}{11}=%s$ min \quad 1A' % sf(t9, 3)))

Q.append(s(1, 2, 3, r'一個絞車的捲筒半徑為 0.15 m。捲筒轉了 2.5 圈，把繩子捲在捲筒上。求捲上的繩長。',
    r'The drum of a winch has a radius of 0.15 m. The drum turns through 2.5 revolutions, winding rope onto itself. Find the length of rope wound on.',
    r'$\theta=2.5\times2\pi=%s$ rad \quad 1M\\$s=r\theta=0.15\times%s=%s$ m \quad 1A' % (sf(5 * PI, 3), sf(5 * PI, 3), sf(0.15 * 5 * PI, 3)),
    r'$\theta=2.5\times2\pi=%s$ rad \quad 1M\\$s=r\theta=0.15\times%s=%s$ m \quad 1A' % (sf(5 * PI, 3), sf(5 * PI, 3), sf(0.15 * 5 * PI, 3))))

w = 3.0 / 0.80 / 0.40
Q.append(s(2, 2, 3, r'一個半徑 0.40 m 的輪勻速轉動，輪邊緣上一點在 0.80 s 內沿圓周走了 3.0 m。求輪的角速度。',
    r'A wheel of radius 0.40 m rotates steadily. A point on its rim travels 3.0 m along the circle in 0.80 s. Find the angular speed of the wheel.',
    r'$v=\dfrac{3.0}{0.80}=3.75$ m s$^{-1}$ \quad 1M\\$\omega=\dfrac{3.75}{0.40}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3), r'$v=\dfrac{3.0}{0.80}=3.75$ m s$^{-1}$ \quad 1M\\$\omega=\dfrac{3.75}{0.40}=%s$ rad s$^{-1}$ \quad 1A' % sf(w, 3)))

R, lat = 6.4e6, 39.9
rr = R * math.cos(math.radians(lat))
vv = rr * 2 * PI / 86400
Q.append(s(3, 3, 4, r'地球的半徑約為 $6.4\times10^{6}$ m，每 24 小時自轉一周。北京位於北緯 $39.9^\circ$。求北京因地球自轉而有的速率。',
    r'The radius of the Earth is about $6.4\times10^{6}$ m and it rotates once every 24 hours. Beijing is at latitude $39.9^\circ$ N. Find the speed of Beijing due to the Earth’s rotation.',
    r'北京繞地軸作圓周運動的半徑 $r=R\cos39.9^\circ=%s$ m \quad 1M\\$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$ \quad 1M\\$v=r\omega=%s$ m s$^{-1}$ \quad 1A' % (sci(rr, 3), sci(2 * PI / 86400, 3), sf(vv, 3)),
    r'Radius of Beijing’s circle about the Earth’s axis $r=R\cos39.9^\circ=%s$ m \quad 1M\\$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$ \quad 1M\\$v=r\omega=%s$ m s$^{-1}$ \quad 1A' % (sci(rr, 3), sci(2 * PI / 86400, 3), sf(vv, 3))))

Q.append(s(2, 2, 3, r'有 15 齒的齒輪以每分鐘 200 轉的轉速帶動與它嚙合、有 45 齒的齒輪（齒輪的半徑與齒數成正比）。求 45 齒齒輪的角速度。',
    r'A gear with 15 teeth turning at 200 revolutions per minute drives a gear with 45 teeth meshing with it (the radius of a gear is proportional to its number of teeth). Find the angular speed of the 45-tooth gear.',
    r'每分鐘轉數 $=200\times\dfrac{15}{45}=%s$ \quad 1M\\$\omega=\dfrac{%s\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % (sf(200 / 3, 3), sf(200 / 3, 3), sf(200 / 3 * 2 * PI / 60, 3)),
    r'Revolutions per minute $=200\times\dfrac{15}{45}=%s$ \quad 1M\\$\omega=\dfrac{%s\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % (sf(200 / 3, 3), sf(200 / 3, 3), sf(200 / 3 * 2 * PI / 60, 3))))

# =====================================================================
# 向心加速度：S（7）
# =====================================================================
T = 'acc'
Q.append(s(1, 2, 3, r'一輛汽車以勻速率 12 m s$^{-1}$ 駛過半徑 45 m 的水平彎道。求汽車的向心加速度。',
    r'A car travels round a horizontal bend of radius 45 m at a constant speed of 12 m s$^{-1}$. Find the centripetal acceleration of the car.',
    r'$a=\dfrac{v^2}{r}=\dfrac{12^2}{45}$ \quad 1M\\$=3.2$ m s$^{-2}$ \quad 1A', r'$a=\dfrac{v^2}{r}=\dfrac{12^2}{45}$ \quad 1M\\$=3.2$ m s$^{-2}$ \quad 1A'))

Q.append(s(1, 2, 3, r'一件物體沿半徑 0.25 m 的圓周以角速度 8.0 rad s$^{-1}$ 勻速運動。求它的向心加速度。',
    r'An object moves steadily round a circle of radius 0.25 m at an angular speed of 8.0 rad s$^{-1}$. Find its centripetal acceleration.',
    r'$a=r\omega^2=0.25\times8.0^2$ \quad 1M\\$=16$ m s$^{-2}$ \quad 1A', r'$a=r\omega^2=0.25\times8.0^2$ \quad 1M\\$=16$ m s$^{-2}$ \quad 1A'))

Q.append(s(1, 2, 3, r'一個繫於繩端的小球在水平面上作半徑 0.60 m 的勻速圓周運動，向心加速度為 50 m s$^{-2}$。求小球的速率。',
    r'A small ball on the end of a string moves in uniform circular motion of radius 0.60 m in a horizontal plane. Its centripetal acceleration is 50 m s$^{-2}$. Find the speed of the ball.',
    r'$v^2=ar=50\times0.60=30$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(30), 3), r'$v^2=ar=50\times0.60=30$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(30), 3)))

w = 900 * 2 * PI / 60
Q.append(s(2, 2, 3, r'一個磨光機的圓形磨盤以每分鐘 900 轉的轉速勻速轉動。求磨盤上與轉軸相距 4.0 cm 的一點的向心加速度。',
    r'The circular pad of a polishing machine rotates steadily at 900 revolutions per minute. Find the centripetal acceleration of a point on the pad 4.0 cm from the axis.',
    r'$\omega=\dfrac{900\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$a=0.040\times%s^2=%s$ m s$^{-2}$ \quad 1A' % (sf(w, 3), sf(w, 3), sf(0.04 * w * w, 3)),
    r'$\omega=\dfrac{900\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$a=0.040\times%s^2=%s$ m s$^{-2}$ \quad 1A' % (sf(w, 3), sf(w, 3), sf(0.04 * w * w, 3))))

Q.append(s(2, 2, 3, r'一件物體沿某圓周作勻速圓周運動，向心加速度為 8.0 m s$^{-2}$。若物體的速率增加 50\%，而圓周的半徑不變，求新的向心加速度。',
    r'An object moves in uniform circular motion with a centripetal acceleration of 8.0 m s$^{-2}$. If the speed of the object increases by 50\% with the radius unchanged, find the new centripetal acceleration.',
    r'$a\propto v^2$：$a^\prime=8.0\times1.5^2$ \quad 1M\\$=18$ m s$^{-2}$ \quad 1A', r'$a\propto v^2$: $a^\prime=8.0\times1.5^2$ \quad 1M\\$=18$ m s$^{-2}$ \quad 1A'))

r6 = 0.50 * 60 ** 2 / (4 * PI ** 2)
Q.append(s(3, 3, 4, r'一個觀光摩天輪每 60 s 勻速轉一圈，車廂的向心加速度為 0.50 m s$^{-2}$。求車廂與轉軸的距離。',
    r'An observation wheel turns steadily once every 60 s. The centripetal acceleration of a capsule is 0.50 m s$^{-2}$. Find the distance of the capsule from the axis.',
    r'$\omega=\dfrac{2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$a=r\omega^2$ \quad 1M\\$r=\dfrac{0.50}{%s^2}=%s$ m \quad 1A' % (sf(2 * PI / 60, 3), sf(2 * PI / 60, 3), sf(r6, 3)),
    r'$\omega=\dfrac{2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$a=r\omega^2$ \quad 1M\\$r=\dfrac{0.50}{%s^2}=%s$ m \quad 1A' % (sf(2 * PI / 60, 3), sf(2 * PI / 60, 3), sf(r6, 3))))

a7 = 30 ** 2 / 0.32
Q.append(s(3, 3, 4, r'一輛汽車以 30 m s$^{-1}$ 在直路上行駛，車輪半徑為 0.32 m，車輪不打滑。求車輪邊緣上一點（相對車軸）的向心加速度，並以 $g$ 的倍數表示。取 $g=9.81$ m s$^{-2}$。',
    r'A car travels at 30 m s$^{-1}$ along a straight road. The wheels have a radius of 0.32 m and do not slip. Find the centripetal acceleration of a point on the rim of a wheel (relative to the axle), and express it as a multiple of $g$. Take $g=9.81$ m s$^{-2}$.',
    r'邊緣相對車軸的速率 $=30$ m s$^{-1}$ \quad 1M\\$a=\dfrac{30^2}{0.32}=%s$ m s$^{-2}$ \quad 1A\\$\dfrac{a}{g}=%s$，即約 $%s\,g$ \quad 1A' % (sf(a7, 3), sf(a7 / 9.81, 3), sf(a7 / 9.81, 3)),
    r'Speed of the rim relative to the axle $=30$ m s$^{-1}$ \quad 1M\\$a=\dfrac{30^2}{0.32}=%s$ m s$^{-2}$ \quad 1A\\$\dfrac{a}{g}=%s$, i.e. about $%s\,g$ \quad 1A' % (sf(a7, 3), sf(a7 / 9.81, 3), sf(a7 / 9.81, 3))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = {}
    for q in Q:
        kinds[(q['topic'], q['kind'])] = kinds.get((q['topic'], q['kind']), 0) + 1
        assert q['diff'] in (1, 2, 3)
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k, v in q.items():
            if isinstance(v, str):
                assert '<br>' not in v and "\\'" not in v
    want = {('kin', 'MC'): 33, ('kin', 'SQ'): 20, ('kin', 'S'): 13, ('acc', 'MC'): 17, ('acc', 'SQ'): 10, ('acc', 'S'): 7}
    assert kinds == want, kinds
    n = len(Q)
    d = [sum(1 for q in Q if q['diff'] == i) for i in (1, 2, 3)]
    assert abs(d[0] - 0.3 * n) <= 5 and abs(d[1] - 0.5 * n) <= 5 and abs(d[2] - 0.2 * n) <= 5, d
    return d


_DIFF = _selfcheck()
