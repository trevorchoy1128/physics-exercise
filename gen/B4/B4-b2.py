# B4 新題批次 B4-b2：力的分解（resolve）、三力平衡（equil）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'resolve': {'zh': '力的分解', 'en': 'Resolution of forces'},
    'equil': {'zh': '三力平衡', 'en': 'Equilibrium of three forces'},
}

g = 9.81
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'
rad = math.radians
deg = math.degrees
cos = lambda a: math.cos(rad(a))
sin = lambda a: math.sin(rad(a))
tan = lambda a: math.tan(rad(a))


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


def D(x, n=3):
    """角度 $x^\\circ$。"""
    return r'$%s^\circ$' % sf(x, n)


def dg(x, n=3):
    return r'%s^\circ' % sf(x, n)


# ---------------- 題目 helper ----------------
Q = []


def _place(vals, ans):
    """vals[0] 為正確值，其餘為錯誤選項；把正確值放在 ans 位置。"""
    i = 'ABCD'.index(ans)
    rest = list(vals[1:])
    out = rest[:i] + [vals[0]] + rest[i:]
    return out


def MC(diff, topic, zh, en, vals, ans, wz, we, unit='N', n=3, fig=None, fig_zh=None, fig_en=None, fmt=None):
    """數值 MC：vals = [正確, 錯1, 錯2, 錯3]。"""
    f = fmt or (lambda v: '%s %s' % (sf(v, n), unit) if unit else sf(v, n))
    o = [f(v) for v in _place(vals, ans)]
    q = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'opts': o, 'answer': ans,
         'why_zh': wz, 'why_en': we, '_chk': f(vals[0])}
    if fig: q['fig'] = fig
    if fig_zh: q['fig_zh'] = fig_zh
    if fig_en: q['fig_en'] = fig_en
    Q.append(q)


def MCA(diff, topic, zh, en, vals, ans, wz, we, **k):
    """角度選項。"""
    MC(diff, topic, zh, en, vals, ans, wz, we, fmt=lambda v: D(v, k.pop('n', 3)) if False else D(v), **k)


def MCT(diff, topic, zh, en, oz, oe, ans, wz, we, fig=None, fig_zh=None, fig_en=None):
    """文字選項（已按 A–D 次序）。"""
    q = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': ans, 'why_zh': wz, 'why_en': we}
    if oe is None:
        q['opts'] = oz
    else:
        q['opts_zh'], q['opts_en'] = oz, oe
    if fig: q['fig'] = fig
    if fig_zh: q['fig_zh'] = fig_zh
    if fig_en: q['fig_en'] = fig_en
    Q.append(q)


ST = {'zh': ['只有 (1)', '只有 (3)', '只有 (1) 和 (2)', '只有 (2) 和 (3)', '只有 (1) 和 (3)', '(1)、(2) 和 (3)', '只有 (2)'],
      'en': ['(1) only', '(3) only', '(1) and (2) only', '(2) and (3) only', '(1) and (3) only', '(1), (2) and (3)', '(2) only']}


def MCS(diff, topic, zh, en, keys, ans, wz, we, **k):
    """判斷題：keys 為 ST 的 index（A–D 次序）。"""
    MCT(diff, topic, zh, en, [ST['zh'][i] for i in keys], [ST['en'][i] for i in keys], ans, wz, we, **k)


def P(marks, lines, zh, en, mz, me, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}


def SQ(diff, topic, zh, en, parts, fig=None, fig_zh=None, fig_en=None, cap=True):
    q = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    if fig: q['fig'] = fig
    if fig_zh: q['fig_zh'] = fig_zh
    if fig_en: q['fig_en'] = fig_en
    if cap and (fig or fig_zh):
        q['cap_zh'], q['cap_en'] = '圖 1', 'Figure 1'
    Q.append(q)


def S(diff, topic, marks, lines, zh, en, az, ae, fig=None, fig_zh=None, fig_en=None):
    q = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': az, 'ans_en': ae}
    if fig: q['fig'] = fig
    if fig_zh: q['fig_zh'] = fig_zh
    if fig_en: q['fig_en'] = fig_en
    Q.append(q)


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


def wall(x, y1, y2, side='left'):
    """豎直牆，斜線在 side 一邊。"""
    k = -1 if side == 'left' else 1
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


def arc(x, y, a1, a2, r, lab, lr=None):
    """在 (x,y) 由角 a1 到 a2 畫角弧並標示。"""
    lr = lr or r + 0.32
    am = (a1 + a2) / 2
    return (r'\draw (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (x + r * cos(a1), y + r * sin(a1), a1, a2, r) +
            r'\node at (%.3f,%.3f) {%s};' % (x + lr * cos(am), y + lr * sin(am), lab))


def farrow(x, y, ang, ln, lab=None, pos='right', thick='very thick'):
    """由 (x,y) 出發、方向 ang（由 +x 逆時針）的力箭咀。"""
    x2, y2 = x + ln * cos(ang), y + ln * sin(ang)
    s = r'\draw[->,%s] (%.3f,%.3f) -- (%.3f,%.3f)' % (thick, x, y, x2, y2)
    if lab:
        s += r' node[%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def pull_fig(ang, flab, alab=None, blab=None, push=False, wide=1.4, extra='', motion=None):
    """水平地面上的箱子，被與水平成 ang 的力拉（push=False）或沿手柄方向斜向下推（push=True）。"""
    alab = alab or r'$%s^\circ$' % sf(ang, 2) if isinstance(ang, (int, float)) else alab
    s = PIC + ground(-0.6, 4.6) + box(1.0, 0, 1.0 + wide, 1.0, blab)
    if not push:
        x0, y0 = 1.0 + wide, 0.5
        s += r'\draw[densely dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, y0, x0 + 1.4, y0)
        s += farrow(x0, y0, ang, 1.8, flab, 'above right')
        s += arc(x0, y0, 0, ang, 0.8, alab, 1.12)
    else:
        x0, y0 = 1.0, 0.75
        L = 1.9
        xs, ys = x0 - L * cos(ang), y0 + L * sin(ang)
        s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xs, ys, x0, y0)
        s += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xs, ys, flab)
        s += r'\draw[densely dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, y0, x0 - 1.5, y0)
        s += arc(x0, y0, 180 - ang, 180, 0.85, alab, 1.2)
    if motion:
        s += r'\draw[->,thin] (%.2f,1.35) -- (%.2f,1.35); \node[above,font=\footnotesize,inner sep=1pt] at (%.2f,1.4) {%s};' % (
            1.0, 1.0 + wide, 1.0 + wide / 2, motion)
    return s + extra + END


def hang2(a1, a2, l1, l2, wlab, ref='h', lab1=None, lab2=None, top=2.2):
    """結點 O 以兩條繩掛在天花板下，下面掛重物。a1、a2：左、右繩與水平（ref='h'）或豎直（ref='v'）的角。"""
    h1 = a1 if ref == 'h' else 90 - a1
    h2 = a2 if ref == 'h' else 90 - a2
    dx1 = min(top / tan(h1), 4.2)
    dx2 = min(top / tan(h2), 4.2)
    y1 = top if top / tan(h1) <= 4.2 else 4.2 * tan(h1)
    y2 = top if top / tan(h2) <= 4.2 else 4.2 * tan(h2)
    s = PIC + ceiling(-dx1 - 0.5, dx2 + 0.5, top)
    if y1 < top - 1e-6 or y2 < top - 1e-6:
        pass
    s += r'\draw[thick] (%.3f,%.3f) -- (0,0) -- (%.3f,%.3f);' % (-dx1, top, dx2, top)
    s += r'\fill (0,0) circle (1.5pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    s += r'\draw[thick] (0,0) -- (0,-0.5);' + box(-0.6, -1.3, 0.6, -0.5, wlab)
    if ref == 'h':
        s += arc(-dx1, top, -h1, 0, 0.6, lab1 or r'$%s^\circ$' % sf(a1, 2), 0.95)
        s += arc(dx2, top, 180, 180 + h2, 0.6, lab2 or r'$%s^\circ$' % sf(a2, 2), 0.95)
    else:
        s += r'\draw[densely dashed] (0,0) -- (0,%.2f);' % (top * 0.75)
        s += arc(0, 0, 90, 90 + a1, 0.75, lab1 or r'$%s^\circ$' % sf(a1, 2), 1.08)
        s += arc(0, 0, 90 - a2, 90, 0.75, lab2 or r'$%s^\circ$' % sf(a2, 2), 1.08)
    if l1:
        s += r'\node[left,inner sep=3pt] at (%.3f,%.3f) {%s};' % (-dx1 / 2, top / 2, l1)
    if l2:
        s += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (dx2 / 2, top / 2, l2)
    return s + END


def wallhang(a, ref, l1, l2, wlab, side='left'):
    """一條水平繩連到左牆，一條斜繩連到天花板（與 ref='h' 水平 / 'v' 豎直成 a）。"""
    top = 2.0
    h = a if ref == 'h' else 90 - a
    dx = top / tan(h)
    s = PIC + ceiling(-2.8, dx + 0.6, top) + wall(-3.0, -1.6, top)
    s += r'\draw[thick] (-3.0,0) -- (0,0) -- (%.3f,%.3f);' % (dx, top)
    s += r'\fill (0,0) circle (1.5pt);'
    s += r'\draw[thick] (0,0) -- (0,-0.5);' + box(-0.6, -1.3, 0.6, -0.5, wlab)
    if ref == 'h':
        s += arc(dx, top, 180, 180 + h, 0.6, r'$%s^\circ$' % sf(a, 2), 0.95)
    else:
        s += r'\draw[densely dashed] (0,0) -- (0,%.2f);' % (top * 0.7)
        s += arc(0, 0, 90 - a, 90, 0.7, r'$%s^\circ$' % sf(a, 2), 1.05)
    s += r'\node[above,inner sep=3pt] at (-1.5,0) {%s};' % l1
    s += r'\node[right,inner sep=4pt] at (%.3f,%.3f) {%s};' % (dx / 2, top / 2, l2)
    return s + END


def pend(a, flab, wlab=None, F_ang=0, L=2.4, tlab=None):
    """擺：繩由天花板掛下，與豎直成 a；一個力作用在擺錘上，方向 F_ang（0 = 水平向右）。"""
    s = PIC + ceiling(-1.0, 1.0 + L * sin(a), 0)
    bx, by = L * sin(a), -L * cos(a)
    s += r'\draw[densely dashed] (0,0) -- (0,%.2f);' % (-L * 0.8)
    s += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (bx, by)
    s += r'\draw (0,-0.8) arc[start angle=-90,end angle=%.2f,radius=0.8];' % (-90 + a)
    s += r'\node[right,inner sep=1pt] at (0.03,-1.38) {$%s^\circ$};' % sf(a, 2)
    s += r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) circle (0.17);' % (bx, by)
    s += farrow(bx + 0.17 * cos(F_ang), by + 0.17 * sin(F_ang), F_ang, 1.2, flab, 'right' if F_ang == 0 else 'above right')
    if wlab:
        s += r'\node[below,inner sep=4pt] at (%.3f,%.3f) {%s};' % (bx, by - 0.17, wlab)
    if tlab:
        s += r'\node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (bx / 2, by / 2, tlab)
    return s + END


def vecfig(ang, flab, ln=2.4, comps=False, xl='$x$', yl='$y$', ref='x'):
    """直角座標上的一個力（由原點出發，與 +x 成 ang）。"""
    s = PIC + r'\draw[->,thin] (-0.4,0) -- (3.0,0) node[right] {%s}; \draw[->,thin] (0,-0.4) -- (0,2.6) node[above] {%s};' % (xl, yl)
    x2, y2 = ln * cos(ang), ln * sin(ang)
    s += r'\draw[->,very thick] (0,0) -- (%.3f,%.3f) node[above right,inner sep=2pt] {%s};' % (x2, y2, flab)
    if ref == 'x':
        s += arc(0, 0, 0, ang, 0.7, r'$%s^\circ$' % sf(ang, 2), 1.0)
    else:
        s += arc(0, 0, ang, 90, 0.7, r'$%s^\circ$' % sf(90 - ang, 2), 1.0)
    if comps:
        s += r'\draw[densely dashed] (%.3f,%.3f) -- (%.3f,0) (%.3f,%.3f) -- (0,%.3f);' % (x2, y2, x2, x2, y2, y2)
    return s + END


def topview(a1, a2, l1, l2, lab, L=2.2, motion=None):
    """俯視圖：物體被兩條繩向右前方拉，繩與前進方向（+x）分別成 a1（上）及 a2（下）。"""
    s = PIC + box(-1.2, -0.45, 0, 0.45, lab)
    s += r'\draw[densely dashed] (0,0) -- (%.2f,0);' % (L + 0.4)
    s += r'\draw[thick] (0,0.2) -- (%.3f,%.3f);' % (L * cos(a1), 0.2 + L * sin(a1))
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[right,inner sep=2pt] {%s};' % (
        0.55 * L * cos(a1), 0.2 + 0.55 * L * sin(a1), L * cos(a1), 0.2 + L * sin(a1), l1)
    s += r'\draw[thick] (0,-0.2) -- (%.3f,%.3f);' % (L * cos(a2), -0.2 - L * sin(a2))
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[right,inner sep=2pt] {%s};' % (
        0.55 * L * cos(a2), -0.2 - 0.55 * L * sin(a2), L * cos(a2), -0.2 - L * sin(a2), l2)
    s += arc(0, 0.2, 0, a1, 0.9, r'$%s^\circ$' % sf(a1, 2), 1.25)
    s += arc(0, -0.2, -a2, 0, 0.9, r'$%s^\circ$' % sf(a2, 2), 1.25)
    if motion:
        s += r'\draw[->,thin] (-1.2,-0.85) -- (0,-0.85); \node[below,font=\footnotesize,inner sep=1pt] at (-0.6,-0.9) {%s};' % motion
    return s + END


def tab(rows, spec):
    body = r'\\ \hline '.join(' & '.join(r) for r in rows)
    return r'\begin{tabular}{%s}\hline %s\\ \hline\end{tabular}' % (spec, body)


def MCA(diff, topic, zh, en, vals, ans, wz, we, **k):
    MC(diff, topic, zh, en, vals, ans, wz, we, fmt=lambda v: D(v), **k)


# ======================================================================
# 力的分解：MC（33）
# ======================================================================
R = 'resolve'

# R1 狗帶
F, a = 24, 35
MC(1, R, r'一名學生用狗帶拖着小狗散步。狗帶的張力為 %d N，狗帶與水平成 $%d^\circ$。張力的水平分量是多少？' % (F, a),
   r'A student walks a dog on a lead. The tension in the lead is %d N and the lead makes $%d^\circ$ with the horizontal. What is the horizontal component of the tension?' % (F, a),
   [F * cos(a), F * sin(a), F / cos(a), F * tan(a)], 'C',
   r'水平分量 $=F\cos%d^\circ=%d\cos%d^\circ=%s$ N。用 $\sin$ 會得 %s N（那是豎直分量）；$F/\cos\theta$ 或 $F\tan\theta$ 都不是分量。' % (a, F, a, sf(F * cos(a)), sf(F * sin(a))),
   r'Horizontal component $=F\cos%d^\circ=%d\cos%d^\circ=%s$ N. Using $\sin$ gives %s N (the vertical component); $F/\cos\theta$ and $F\tan\theta$ are not components.' % (a, F, a, sf(F * cos(a)), sf(F * sin(a))))

# R2 彈簧秤與豎直
F, a = 18, 28
MC(1, R, r'一名學生用彈簧秤斜向上拉一個木塊，彈簧秤的讀數為 %d N，彈簧秤與\textbf{豎直}成 $%d^\circ$。拉力的豎直分量是多少？' % (F, a),
   r'A student pulls a wooden block with a spring balance held obliquely upwards. The reading is %d N and the spring balance makes $%d^\circ$ with the \textbf{vertical}. What is the vertical component of the pull?' % (F, a),
   [F * cos(a), F * sin(a), F / cos(a), F * tan(a)], 'D',
   r'角是與豎直所成的，所以豎直分量 $=F\cos%d^\circ=%s$ N。誤把角當作與水平所成的角便會用 $\sin$，得 %s N。' % (a, sf(F * cos(a)), sf(F * sin(a))),
   r'The angle is measured from the vertical, so the vertical component $=F\cos%d^\circ=%s$ N. Treating the angle as measured from the horizontal leads to $\sin$, giving %s N.' % (a, sf(F * cos(a)), sf(F * sin(a))))

# R3 概念：分量公式（圖：與豎直成 θ）
fig3 = (PIC + r'\draw[->,thin] (-0.4,0) -- (2.6,0) node[right] {$x$}; \draw[->,thin] (0,-0.4) -- (0,2.7) node[above] {$y$};'
        + r'\draw[->,very thick] (0,0) -- (%.3f,%.3f) node[above right,inner sep=2pt] {$F$};' % (2.4 * sin(30), 2.4 * cos(30))
        + arc(0, 0, 60, 90, 0.9, r'$\theta$', 1.2) + END)
MCT(1, R, r'一個力 $F$ 與 $y$ 軸成 $\theta$，如圖所示。$F$ 在 $x$ 方向和 $y$ 方向的分量分別是多少？',
    r'A force $F$ makes an angle $\theta$ with the $y$-axis, as shown. What are the components of $F$ along the $x$-direction and the $y$-direction respectively?',
    [r'$x$：$F\cos\theta$；$y$：$F\sin\theta$', r'$x$：$F\sin\theta$；$y$：$F\cos\theta$', r'$x$：$F\tan\theta$；$y$：$F$', r'$x$：$\dfrac{F}{\sin\theta}$；$y$：$\dfrac{F}{\cos\theta}$'],
    [r'$x$: $F\cos\theta$; $y$: $F\sin\theta$', r'$x$: $F\sin\theta$; $y$: $F\cos\theta$', r'$x$: $F\tan\theta$; $y$: $F$', r'$x$: $\dfrac{F}{\sin\theta}$; $y$: $\dfrac{F}{\cos\theta}$'],
    'B', r'與力相鄰的軸（$y$ 軸，夾角 $\theta$）得 $F\cos\theta$，另一軸得 $F\sin\theta$。A 是把 $\theta$ 當作與 $x$ 軸的角，常見的 sin/cos 對調錯誤。',
    r'The axis adjacent to the angle ($y$-axis, angle $\theta$) gets $F\cos\theta$ and the other axis gets $F\sin\theta$. A treats $\theta$ as the angle with the $x$-axis, the usual sin/cos swap.', fig=fig3)

# R4 雪橇（光滑冰面）
m, F, a = 35, 40, 30
MC(2, R, r'一名學生用繩拉着坐有小童的雪橇在光滑的冰面上由靜止開始前進。雪橇連小童的總質量為 %d kg，繩的張力為 %d N，與水平成 $%d^\circ$。雪橇的加速度是多少？' % (m, F, a),
   r'A student pulls a sledge carrying a child from rest across smooth ice using a rope. The total mass of the sledge and the child is %d kg. The tension in the rope is %d N at $%d^\circ$ to the horizontal. What is the acceleration of the sledge?' % (m, F, a),
   [F * cos(a) / m, F * sin(a) / m, F / m, F * cos(a) / (m * g)], 'A',
   r'只有水平分量令雪橇加速：$a=\dfrac{%d\cos%d^\circ}{%d}=%s$ m s$^{-2}$。用 $\sin$ 得 %s；把整個 %d N 當作水平力得 %s；用重量 $mg$ 代替質量得 %s。' % (F, a, m, sf(F * cos(a) / m), sf(F * sin(a) / m), F, sf(F / m), sf(F * cos(a) / (m * g))),
   r'Only the horizontal component accelerates the sledge: $a=\dfrac{%d\cos%d^\circ}{%d}=%s$ m s$^{-2}$. Using $\sin$ gives %s; treating the whole %d N as horizontal gives %s; using the weight $mg$ instead of the mass gives %s.' % (F, a, m, sf(F * cos(a) / m), sf(F * sin(a) / m), F, sf(F / m), sf(F * cos(a) / (m * g))),
   unit=r'm s$^{-2}$', fig_zh=pull_fig(a, r'%d N' % F, blab='雪橇'), fig_en=pull_fig(a, r'%d N' % F, blab='sledge'))

# R5 嬰兒車（推力斜向下）
W, F, a = 180, 120, 25
Rn = W + F * sin(a)
MC(2, R, r'一名家長沿手柄方向推一輛嬰兒車在水平路面上前進。推力為 %d N，方向在水平下方 $%d^\circ$。嬰兒車連嬰兒的總重量為 %d N。路面施於嬰兒車的法向反作用力是多少？' % (F, a, W),
   r'A parent pushes a pram along a level path. The push of %d N acts along the handle, at $%d^\circ$ below the horizontal. The total weight of the pram and the baby is %d N. What is the normal reaction from the path on the pram?' % (F, a, W),
   [Rn, W - F * sin(a), W + F * cos(a), W], 'D',
   r'推力的豎直分量 $%d\sin%d^\circ=%s$ N 向下，把車壓向地面：$R=%d+%s=%s$ N。減去分量（當作拉力向上）得 %s N；用 $\cos$ 得 %s N；忽略推力得 %d N。' % (F, a, sf(F * sin(a)), W, sf(F * sin(a)), sf(Rn), sf(W - F * sin(a)), sf(W + F * cos(a)), W),
   r'The vertical component of the push, $%d\sin%d^\circ=%s$ N, acts downwards and presses the pram onto the ground: $R=%d+%s=%s$ N. Subtracting it (as if it were an upward pull) gives %s N; using $\cos$ gives %s N; ignoring the push gives %d N.' % (F, a, sf(F * sin(a)), W, sf(F * sin(a)), sf(Rn), sf(W - F * sin(a)), sf(W + F * cos(a)), W))

# R6 勻速拉木箱，求角
f6, T6 = 72, 90
th6 = deg(math.acos(f6 / T6))
MCA(2, R, r'一名工人用繩拉一個木箱，使它沿粗糙水平地面以勻速移動。繩的張力為 %d N，木箱所受的摩擦力為 %d N。繩與水平所成的角是多少？' % (T6, f6),
    r'A worker pulls a crate with a rope so that it moves at constant velocity along a rough horizontal floor. The tension in the rope is %d N and the friction on the crate is %d N. What angle does the rope make with the horizontal?' % (T6, f6),
    [th6, deg(math.asin(f6 / T6)), deg(math.atan(f6 / T6)), deg(math.atan(T6 / f6))], 'B',
   r'勻速，水平方向合力為零：$%d\cos\theta=%d$，$\cos\theta=%s$，$\theta=%s$。用 $\sin\theta=%s$ 得 %s；用 $\tan$ 得 %s。' % (T6, f6, sf(f6 / T6, 2), dg(th6), sf(f6 / T6, 2), dg(deg(math.asin(f6 / T6))), dg(deg(math.atan(f6 / T6)))),
   r'Constant velocity, so the net horizontal force is zero: $%d\cos\theta=%d$, $\cos\theta=%s$, $\theta=%s$. Using $\sin\theta=%s$ gives %s; using $\tan$ gives %s.' % (T6, f6, sf(f6 / T6, 2), dg(th6), sf(f6 / T6, 2), dg(deg(math.asin(f6 / T6))), dg(deg(math.atan(f6 / T6)))))

# R7 縴夫拉船，垂直分量
T7, a7 = 500, 25
MC(2, R, r'運河岸上的一匹馬以拖繩拉一艘駁船沿運河前進。拖繩的張力為 %d N，與運河方向成 $%d^\circ$（俯視）。張力中把駁船拉向岸邊的分量（垂直於運河方向）是多少？' % (T7, a7),
   r'A horse on the bank of a canal pulls a barge along the canal with a tow rope. The tension in the rope is %d N and the rope makes $%d^\circ$ with the direction of the canal (top view). What is the component of the tension that pulls the barge towards the bank (perpendicular to the canal)?' % (T7, a7),
   [T7 * sin(a7), T7 * cos(a7), T7 * tan(a7), T7 / cos(a7)], 'A',
   r'垂直於運河的分量 $=%d\sin%d^\circ=%s$ N。$%d\cos%d^\circ=%s$ N 是沿運河的分量。' % (T7, a7, sf(T7 * sin(a7)), T7, a7, sf(T7 * cos(a7))),
   r'Component perpendicular to the canal $=%d\sin%d^\circ=%s$ N. $%d\cos%d^\circ=%s$ N is the component along the canal.' % (T7, a7, sf(T7 * sin(a7)), T7, a7, sf(T7 * cos(a7))))

# R8 由分量求與豎直的角
fx8, fy8 = 15, 8.0
th8 = deg(math.atan(fx8 / fy8))
MCA(2, R, r'一個作用在物體上的力有水平分量 %d N 和豎直分量 8.0 N（向上）。這個力與\textbf{豎直}所成的角是多少？' % fx8,
    r'A force acting on an object has a horizontal component of %d N and a vertical component of 8.0 N (upwards). What angle does the force make with the \textbf{vertical}?' % fx8,
    [th8, 90 - th8, deg(math.asin(fy8 / fx8)), deg(math.acos(fy8 / fx8))], 'C',
   r'與豎直的角 $\theta$：$\tan\theta=\dfrac{\text{水平分量}}{\text{豎直分量}}=\dfrac{15}{8.0}$，$\theta=%s$。%s 是與水平所成的角。' % (dg(th8), dg(90 - th8)),
   r'Angle with the vertical $\theta$: $\tan\theta=\dfrac{\text{horizontal component}}{\text{vertical component}}=\dfrac{15}{8.0}$, $\theta=%s$. %s is the angle with the horizontal.' % (dg(th8), dg(90 - th8)))

# R9 判斷：分量的性質
MCS(1, R, r'一個大小固定的力 $F$ 與 $x$ 軸成 $\theta$（$0^\circ<\theta<90^\circ$）。以下哪些陳述是正確的？\par (1) 當 $\theta=45^\circ$，$x$ 分量與 $y$ 分量相等。\par (2) $\theta$ 由 $0^\circ$ 增至 $90^\circ$ 時，$x$ 分量減少而 $y$ 分量增加。\par (3) 兩個分量的平方之和等於 $F^2$。',
    r'A force $F$ of fixed magnitude makes an angle $\theta$ with the $x$-axis ($0^\circ<\theta<90^\circ$). Which of the following statements are correct?\par (1) When $\theta=45^\circ$, the $x$-component equals the $y$-component.\par (2) As $\theta$ increases from $0^\circ$ to $90^\circ$, the $x$-component decreases while the $y$-component increases.\par (3) The sum of the squares of the two components equals $F^2$.',
    [2, 4, 3, 5], 'D',
    r'(1) $\cos45^\circ=\sin45^\circ$，正確。(2) $\cos\theta$ 減少、$\sin\theta$ 增加，正確。(3) $(F\cos\theta)^2+(F\sin\theta)^2=F^2$，正確。',
    r'(1) $\cos45^\circ=\sin45^\circ$, correct. (2) $\cos\theta$ decreases and $\sin\theta$ increases, correct. (3) $(F\cos\theta)^2+(F\sin\theta)^2=F^2$, correct.')

# R10 滑水
m10, T10, a10, d10 = 70, 650, 15, 600
acc10 = (T10 * cos(a10) - d10) / m10
MC(2, R, r'一艘快艇以拖繩拉一名滑水者在水面上前進。拖繩的張力為 %d N，與水平成 $%d^\circ$（斜向上）。水施於滑水者的水平阻力為 %d N。滑水者的質量為 %d kg。滑水者的水平加速度是多少？' % (T10, a10, d10, m10),
   r'A speedboat tows a water-skier with a rope. The tension in the rope is %d N at $%d^\circ$ above the horizontal. The water exerts a horizontal resistive force of %d N on the skier, whose mass is %d kg. What is the horizontal acceleration of the skier?' % (T10, a10, d10, m10),
   [acc10, (T10 - d10) / m10, T10 * cos(a10) / m10, (T10 * cos(a10) - d10) / (m10 * g)], 'B',
   r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}=%s$ m s$^{-2}$。不分解得 %s；忘記阻力得 %s；除以重量得 %s。' % (T10, a10, d10, m10, sf(acc10), sf((T10 - d10) / m10), sf(T10 * cos(a10) / m10), sf((T10 * cos(a10) - d10) / (m10 * g))),
   r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}=%s$ m s$^{-2}$. Not resolving gives %s; forgetting the resistance gives %s; dividing by the weight gives %s.' % (T10, a10, d10, m10, sf(acc10), sf((T10 - d10) / m10), sf(T10 * cos(a10) / m10), sf((T10 * cos(a10) - d10) / (m10 * g))),
   unit=r'm s$^{-2}$')

# R11 拉力使箱子剛離地
m11, a11 = 12, 50
F11 = m11 * g / sin(a11)
MC(2, R, r'一個 %d kg 的箱子放在水平地面上。一名學生用繩斜向上拉箱子，繩與水平成 $%d^\circ$。拉力最少要多大，箱子才會剛好離開地面？' % (m11, a11) + GZ,
   r'A %d kg box rests on horizontal ground. A student pulls the box with a rope at $%d^\circ$ above the horizontal. What is the minimum pull needed for the box to just leave the ground? ' % (m11, a11) + GE,
   [F11, m11 * g / cos(a11), m11 * g * sin(a11), m11 * g], 'C',
   r'剛離地時 $R=0$，拉力的豎直分量等於重量：$F\sin%d^\circ=%d\times9.81$，$F=%s$ N。用 $\cos$ 得 %s N；$mg\sin\theta$ 是誤乘；%s N 是重量本身。' % (a11, m11, sf(F11), sf(m11 * g / cos(a11)), sf(m11 * g)),
   r'When it just leaves the ground $R=0$, so the vertical component of the pull equals the weight: $F\sin%d^\circ=%d\times9.81$, $F=%s$ N. Using $\cos$ gives %s N; $mg\sin\theta$ multiplies wrongly; %s N is just the weight.' % (a11, m11, sf(F11), sf(m11 * g / cos(a11)), sf(m11 * g)))

# R12 兩隻狗拉雪橇（俯視），走直線
T12, b1, b2 = 120, 25, 35
T12b = T12 * sin(b1) / sin(b2)
MC(3, R, r'兩隻雪橇犬以兩條水平繩拉一架雪橇沿直線前進（俯視圖如圖所示）。繩 P 的張力為 %d N，與前進方向成 $%d^\circ$；繩 Q 與前進方向成 $%d^\circ$。雪橇沒有側向的加速度。繩 Q 的張力是多少？' % (T12, b1, b2),
   r'Two sledge dogs pull a sledge along a straight line with two horizontal ropes (top view shown). Rope P has tension %d N at $%d^\circ$ to the direction of motion; rope Q makes $%d^\circ$ with the direction of motion. The sledge has no sideways acceleration. What is the tension in rope Q?' % (T12, b1, b2),
   [T12b, T12 * cos(b1) / cos(b2), T12 * sin(b2) / sin(b1), T12 * sin(b1)], 'D',
   r'側向（垂直於前進方向）合力為零：$%d\sin%d^\circ=T_Q\sin%d^\circ$，$T_Q=%s$ N。令前進分量相等得 %s N（錯）；角對調得 %s N；%s N 只是 P 的側向分量。' % (T12, b1, b2, sf(T12b), sf(T12 * cos(b1) / cos(b2)), sf(T12 * sin(b2) / sin(b1)), sf(T12 * sin(b1))),
   r'The net sideways force (perpendicular to the motion) is zero: $%d\sin%d^\circ=T_Q\sin%d^\circ$, $T_Q=%s$ N. Equating the forward components gives %s N (wrong); swapping the angles gives %s N; %s N is only the sideways component of P.' % (T12, b1, b2, sf(T12b), sf(T12 * cos(b1) / cos(b2)), sf(T12 * sin(b2) / sin(b1)), sf(T12 * sin(b1))),
   fig_zh=topview(b1, b2, r'P：%d N' % T12, 'Q', '雪橇', motion='前進方向'), fig_en=topview(b1, b2, r'P: %d N' % T12, 'Q', 'sledge', motion='motion'))

# R13 水平分量 = 3 × 豎直分量
th13 = deg(math.atan(1 / 3))
MCA(2, R, r'一個力斜向上作用，它的水平分量是豎直分量的 3 倍。這個力與水平所成的角是多少？',
    r'A force acts obliquely upwards. Its horizontal component is 3 times its vertical component. What angle does the force make with the horizontal?',
    [th13, 90 - th13, deg(math.asin(1 / 3)), deg(math.acos(1 / 3))], 'A',
   r'$\tan\theta=\dfrac{F\sin\theta}{F\cos\theta}=\dfrac{1}{3}$，$\theta=%s$。%s 是與豎直的角；用 $\sin\theta=\frac13$ 得 %s。' % (dg(th13), dg(90 - th13), dg(deg(math.asin(1 / 3)))),
   r'$\tan\theta=\dfrac{F\sin\theta}{F\cos\theta}=\dfrac{1}{3}$, $\theta=%s$. %s is the angle with the vertical; using $\sin\theta=\frac13$ gives %s.' % (dg(th13), dg(90 - th13), dg(deg(math.asin(1 / 3)))))

# R14 旗桿拉索
T14, a14 = 1800, 55
MC(1, R, r'一條鋼索把一支直立的旗桿拉住，鋼索的另一端固定在地面，鋼索與地面成 $%d^\circ$。鋼索的張力為 %d N。鋼索施於旗桿的力的水平分量是多少？' % (a14, T14),
   r'A steel cable holds an upright flagpole; the other end of the cable is fixed to the ground and the cable makes $%d^\circ$ with the ground. The tension in the cable is %d N. What is the horizontal component of the force exerted by the cable on the pole?' % (a14, T14),
   [T14 * cos(a14), T14 * sin(a14), T14 / sin(a14), T14 * tan(a14)], 'C',
   r'鋼索與水平地面成 $%d^\circ$，水平分量 $=%d\cos%d^\circ=%s$ N。$%d\sin%d^\circ=%s$ N 是豎直分量。' % (a14, T14, a14, sf(T14 * cos(a14)), T14, a14, sf(T14 * sin(a14))),
   r'The cable makes $%d^\circ$ with the horizontal ground, so the horizontal component $=%d\cos%d^\circ=%s$ N. $%d\sin%d^\circ=%s$ N is the vertical component.' % (a14, T14, a14, sf(T14 * cos(a14)), T14, a14, sf(T14 * sin(a14))))

# R15 斜向下推，有摩擦，求 a
m15, F15, a15, f15 = 40, 250, 20, 180
acc15 = (F15 * cos(a15) - f15) / m15
MC(2, R, r'一名工人以 %d N 的力推一個 %d kg 的箱子沿水平地面前進，推力的方向在水平下方 $%d^\circ$。箱子所受的摩擦力為 %d N。箱子的加速度是多少？' % (F15, m15, a15, f15),
   r'A worker pushes a %d kg box along horizontal ground with a force of %d N directed at $%d^\circ$ below the horizontal. The friction on the box is %d N. What is the acceleration of the box?' % (m15, F15, a15, f15),
   [acc15, (F15 - f15) / m15, F15 * cos(a15) / m15, (F15 * sin(a15) + F15 * cos(a15) - f15) / m15], 'A',
   r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}=%s$ m s$^{-2}$。不分解得 %s；忘記摩擦力得 %s；把豎直分量也加入水平方向得 %s。' % (F15, a15, f15, m15, sf(acc15), sf((F15 - f15) / m15), sf(F15 * cos(a15) / m15), sf((F15 * sin(a15) + F15 * cos(a15) - f15) / m15)),
   r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}=%s$ m s$^{-2}$. Not resolving gives %s; forgetting friction gives %s; adding the vertical component to the horizontal direction gives %s.' % (F15, a15, f15, m15, sf(acc15), sf((F15 - f15) / m15), sf(F15 * cos(a15) / m15), sf((F15 * sin(a15) + F15 * cos(a15) - f15) / m15)),
   unit=r'm s$^{-2}$', fig_zh=pull_fig(a15, r'%d N' % F15, blab='%d kg' % m15, push=True), fig_en=pull_fig(a15, r'%d N' % F15, blab='%d kg' % m15, push=True))

# R16 判斷：推 vs 拉
MCS(2, R, r'同一個箱子放在同一粗糙水平地面上。第一次用大小為 $F$、在水平\textbf{上方} $\theta$ 的力拉它；第二次用大小同為 $F$、在水平\textbf{下方} $\theta$ 的力推它。以下哪些陳述是正確的？\par (1) 兩次中，力的水平分量相同。\par (2) 第二次地面施於箱子的法向反作用力較大。\par (3) 兩次中，地面施於箱子的法向反作用力都等於箱子的重量。',
    r'The same box rests on the same rough horizontal floor. First it is pulled by a force of magnitude $F$ at $\theta$ \textbf{above} the horizontal; then it is pushed by a force of the same magnitude $F$ at $\theta$ \textbf{below} the horizontal. Which of the following statements are correct?\par (1) The horizontal component of the force is the same in both cases.\par (2) The normal reaction from the floor on the box is larger in the second case.\par (3) In both cases the normal reaction from the floor equals the weight of the box.',
    [0, 2, 4, 5], 'B',
    r'(1) 兩次都是 $F\cos\theta$，正確。(2) 拉：$R=W-F\sin\theta$；推：$R=W+F\sin\theta$，正確。(3) 錯，豎直分量改變了 $R$。',
    r'(1) Both are $F\cos\theta$, correct. (2) Pull: $R=W-F\sin\theta$; push: $R=W+F\sin\theta$, correct. (3) Wrong; the vertical component changes $R$.')

# R17 由運動學反推張力
m17, a17, v17, t17 = 1.5, 40, 2.4, 3.0
acc17 = v17 / t17
T17 = m17 * acc17 / cos(a17)
MC(3, R, r'一輛 1.5 kg 的小車放在光滑水平路軌上，一條繩以與水平成 $%d^\circ$ 的方向拉小車。小車由靜止開始，在 3.0 s 內加速至 2.4 m s$^{-1}$。繩的張力是多少？' % a17,
   r'A 1.5 kg trolley on a smooth horizontal track is pulled by a string at $%d^\circ$ to the horizontal. Starting from rest, the trolley reaches 2.4 m s$^{-1}$ in 3.0 s. What is the tension in the string?' % a17,
   [T17, m17 * acc17 / sin(a17), m17 * acc17 * cos(a17), m17 * acc17], 'B',
   r'$a=\dfrac{2.4}{3.0}=%s$ m s$^{-2}$，$T\cos%d^\circ=ma=%s$ N，$T=%s$ N。用 $\sin$ 得 %s N；把 $ma$ 乘 $\cos$ 得 %s N；%s N 只是水平分量。' % (sf(acc17, 2), a17, sf(m17 * acc17, 2), sf(T17), sf(m17 * acc17 / sin(a17)), sf(m17 * acc17 * cos(a17)), sf(m17 * acc17)),
   r'$a=\dfrac{2.4}{3.0}=%s$ m s$^{-2}$, $T\cos%d^\circ=ma=%s$ N, $T=%s$ N. Using $\sin$ gives %s N; multiplying $ma$ by $\cos$ gives %s N; %s N is only the horizontal component.' % (sf(acc17, 2), a17, sf(m17 * acc17, 2), sf(T17), sf(m17 * acc17 / sin(a17)), sf(m17 * acc17 * cos(a17)), sf(m17 * acc17)))

# R18 人力車
m18, F18, a18, f18 = 180, 260, 12, 200
acc18 = (F18 * cos(a18) - f18) / m18
MC(2, R, r'一名車伕拉着一輛人力車在水平路面上前進。他施於車把的力為 %d N，方向在水平上方 $%d^\circ$。人力車連乘客的總質量為 %d kg，所受的阻力為 %d N。人力車的加速度是多少？' % (F18, a18, m18, f18),
   r'A puller pulls a rickshaw along a level road. He exerts a force of %d N on the shafts at $%d^\circ$ above the horizontal. The total mass of the rickshaw and the passenger is %d kg and the resistive force is %d N. What is the acceleration of the rickshaw?' % (F18, a18, m18, f18),
   [acc18, (F18 - f18) / m18, F18 * cos(a18) / m18, (F18 * cos(a18) + f18) / m18], 'D',
   r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}=%s$ m s$^{-2}$。不分解得 %s；忘記阻力得 %s；把阻力加上去得 %s。' % (F18, a18, f18, m18, sf(acc18), sf((F18 - f18) / m18), sf(F18 * cos(a18) / m18), sf((F18 * cos(a18) + f18) / m18)),
   r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}=%s$ m s$^{-2}$. Not resolving gives %s; forgetting the resistance gives %s; adding the resistance gives %s.' % (F18, a18, f18, m18, sf(acc18), sf((F18 - f18) / m18), sf(F18 * cos(a18) / m18), sf((F18 * cos(a18) + f18) / m18)),
   unit=r'm s$^{-2}$')

# R19 地拖：法向力
m19, F19, a19 = 1.2, 30, 50
R19 = m19 * g + F19 * sin(a19)
MC(2, R, r'一名清潔工人沿地拖柄的方向用 %d N 的力把一個 1.2 kg 的地拖推過地面，地拖柄與地面成 $%d^\circ$。地面施於地拖的法向反作用力是多少？' % (F19, a19) + GZ,
   r'A cleaner pushes a 1.2 kg mop across the floor with a force of %d N along the handle. The handle makes $%d^\circ$ with the floor. What is the normal reaction from the floor on the mop? ' % (F19, a19) + GE,
   [R19, m19 * g + F19 * cos(a19), F19 * sin(a19), F19 * sin(a19) - m19 * g], 'A',
   r'推力沿柄斜向下，豎直分量 $%d\sin%d^\circ=%s$ N 向下：$R=1.2\times9.81+%s=%s$ N。用 $\cos$ 得 %s N；忘記地拖的重量得 %s N。' % (F19, a19, sf(F19 * sin(a19)), sf(F19 * sin(a19)), sf(R19), sf(m19 * g + F19 * cos(a19)), sf(F19 * sin(a19))),
   r'The push acts down along the handle; its vertical component $%d\sin%d^\circ=%s$ N acts downwards: $R=1.2\times9.81+%s=%s$ N. Using $\cos$ gives %s N; forgetting the weight of the mop gives %s N.' % (F19, a19, sf(F19 * sin(a19)), sf(F19 * sin(a19)), sf(R19), sf(m19 * g + F19 * cos(a19)), sf(F19 * sin(a19))))

# R20 概念：拉箱子最有效的角
MCT(1, R, r'一名學生用大小不變的力拉一個放在光滑水平地面上的箱子（箱子不會離開地面）。拉力與水平成甚麼角度時，箱子的加速度最大？',
    r'A student pulls a box on a smooth horizontal floor with a force of constant magnitude (the box does not leave the floor). At what angle to the horizontal should the force act to give the box the largest acceleration?',
    [r'$0^\circ$', r'$30^\circ$', r'$45^\circ$', r'$60^\circ$'], None, 'A',
    r'光滑地面上只有水平分量 $F\cos\theta$ 令箱子加速；$\theta=0^\circ$ 時 $\cos\theta$ 最大。',
    r'On a smooth floor only the horizontal component $F\cos\theta$ accelerates the box; $\cos\theta$ is largest when $\theta=0^\circ$.')

# R21 繩拉樹幹：沿地面的分量 + 力是否夠
F21, a21 = 900, 20
MC(1, R, r'兩名工人用繩把一段倒下的樹幹沿水平地面拖走。繩的張力為 %d N，繩與地面成 $%d^\circ$。張力的豎直分量是多少？' % (F21, a21),
   r'Two workers drag a fallen tree trunk along horizontal ground with a rope. The tension in the rope is %d N and the rope makes $%d^\circ$ with the ground. What is the vertical component of the tension?' % (F21, a21),
   [F21 * sin(a21), F21 * cos(a21), F21 * tan(a21), F21 / cos(a21)], 'B',
   r'豎直分量 $=%d\sin%d^\circ=%s$ N。$%d\cos%d^\circ=%s$ N 是水平分量。' % (F21, a21, sf(F21 * sin(a21)), F21, a21, sf(F21 * cos(a21))),
   r'Vertical component $=%d\sin%d^\circ=%s$ N. $%d\cos%d^\circ=%s$ N is the horizontal component.' % (F21, a21, sf(F21 * sin(a21)), F21, a21, sf(F21 * cos(a21))))

# R22 由水平分量及豎直分量求力（數值不同）+ 方向
fx22, fy22 = 9.6, 2.8
F22 = math.hypot(fx22, fy22)
MC(1, R, r'一個力的水平分量為 9.6 N，豎直分量為 2.8 N。這個力的大小是多少？',
   r'A force has a horizontal component of 9.6 N and a vertical component of 2.8 N. What is the magnitude of the force?',
   [F22, fx22 + fy22, fx22 - fy22, math.sqrt(fx22 ** 2 - fy22 ** 2)], 'C',
   r'$F=\sqrt{9.6^2+2.8^2}=%s$ N。把兩個分量直接相加得 %s N（分量互相垂直，不可直接相加）。' % (sf(F22, 2), sf(fx22 + fy22, 2)),
   r'$F=\sqrt{9.6^2+2.8^2}=%s$ N. Adding the components directly gives %s N (perpendicular components cannot simply be added).' % (sf(F22, 2), sf(fx22 + fy22, 2)), n=2)

# R23 雪橇剛好起動 / 勻速時摩擦力（不同角）、比較兩個角
F23 = 80
a23a, a23b = 20, 50
MC(2, R, r'一名學生先以 %d N、與水平成 $%d^\circ$ 的力拉一個箱子，然後改以同樣大小、與水平成 $%d^\circ$ 的力拉它。拉力的水平分量減少了多少？' % (F23, a23a, a23b),
   r'A student first pulls a box with a force of %d N at $%d^\circ$ to the horizontal, then with a force of the same magnitude at $%d^\circ$ to the horizontal. By how much does the horizontal component of the pull decrease?' % (F23, a23a, a23b),
   [F23 * (cos(a23a) - cos(a23b)), F23 * (sin(a23b) - sin(a23a)), F23 * cos(a23b - a23a), F23 * (1 - cos(a23b - a23a))], 'C',
   r'減少 $=%d(\cos%d^\circ-\cos%d^\circ)=%s-%s=%s$ N。用 $\sin$ 得 %s N（那是豎直分量的增加）；用角度差 $\cos30^\circ$ 計算沒有意義。' % (F23, a23a, a23b, sf(F23 * cos(a23a)), sf(F23 * cos(a23b)), sf(F23 * (cos(a23a) - cos(a23b))), sf(F23 * (sin(a23b) - sin(a23a)))),
   r'Decrease $=%d(\cos%d^\circ-\cos%d^\circ)=%s-%s=%s$ N. Using $\sin$ gives %s N (the increase of the vertical component); using the angle difference $\cos30^\circ$ has no meaning.' % (F23, a23a, a23b, sf(F23 * cos(a23a)), sf(F23 * cos(a23b)), sf(F23 * (cos(a23a) - cos(a23b))), sf(F23 * (sin(a23b) - sin(a23a)))))

# R24 繩與豎直的角（拉箱子）求水平分量
F24, a24 = 150, 70
MC(2, R, r'一名搬運工人用繩拉一個貨箱沿水平地面前進，繩與\textbf{豎直}成 $%d^\circ$，張力為 %d N。張力的水平分量是多少？' % (a24, F24),
   r'A removal worker pulls a crate along level ground with a rope that makes $%d^\circ$ with the \textbf{vertical}. The tension is %d N. What is the horizontal component of the tension?' % (a24, F24),
   [F24 * sin(a24), F24 * cos(a24), F24 * sin(90 - a24) / 2, F24 / sin(a24)], 'D',
   r'繩與豎直成 $%d^\circ$，即與水平成 $%d^\circ$。水平分量 $=%d\sin%d^\circ=%d\cos%d^\circ=%s$ N。直接用 $\cos%d^\circ$ 得 %s N（忘記角是與豎直所成的）。' % (a24, 90 - a24, F24, a24, F24, 90 - a24, sf(F24 * sin(a24)), a24, sf(F24 * cos(a24))),
   r'The rope makes $%d^\circ$ with the vertical, i.e. $%d^\circ$ with the horizontal. Horizontal component $=%d\sin%d^\circ=%d\cos%d^\circ=%s$ N. Using $\cos%d^\circ$ directly gives %s N (forgetting the angle is from the vertical).' % (a24, 90 - a24, F24, a24, F24, 90 - a24, sf(F24 * sin(a24)), a24, sf(F24 * cos(a24))))

# R25 方格紙上的力分量（圖）
fig25 = PIC + r'\draw[step=0.5,gray!50,very thin] (0,0) grid (4.0,2.5);'
fig25 += r'\draw[->,very thick] (0.5,0.5) -- (3.5,2.0) node[above right,inner sep=1pt] {$F$};'
fig25 += r'\fill (0.5,0.5) circle (1.5pt); \node[below left,inner sep=1pt] at (0.5,0.5) {O};' + END
F25x, F25y = 6, 3
MC(2, R, r'一個力 $F$ 畫在方格紙上，每格的邊長代表 1 N，如圖所示。$F$ 與水平所成的角是多少？',
   r'A force $F$ is drawn on square grid paper; the side of each square represents 1 N, as shown. What angle does $F$ make with the horizontal?',
   [deg(math.atan(F25y / F25x)), deg(math.atan(F25x / F25y)), deg(math.asin(F25y / F25x)), deg(math.acos(F25y / F25x))], 'A',
   r'水平 6 格、豎直 3 格：$\tan\theta=\dfrac{3}{6}$，$\theta=%s$。%s 是與豎直的角；用 $\sin\theta=\frac{3}{6}$ 得 %s（6 是水平分量，不是 $F$）。' % (dg(deg(math.atan(0.5))), dg(deg(math.atan(2))), dg(30.0)),
   r'6 squares horizontally and 3 squares vertically: $\tan\theta=\dfrac{3}{6}$, $\theta=%s$. %s is the angle with the vertical; using $\sin\theta=\frac{3}{6}$ gives %s (6 is the horizontal component, not $F$).' % (dg(deg(math.atan(0.5))), dg(deg(math.atan(2))), dg(30.0)),
   fmt=lambda v: D(v), fig=fig25)

# R26 勻速：有摩擦，求法向力
m26, F26, a26 = 15, 50, 37
f26 = F26 * cos(a26)
R26 = m26 * g - F26 * sin(a26)
oz = [r'摩擦力 %s N，法向反作用力 %s N' % (sf(F26), sf(R26)),
      r'摩擦力 %s N，法向反作用力 %s N' % (sf(f26), sf(R26)),
      r'摩擦力 %s N，法向反作用力 %s N' % (sf(f26), sf(m26 * g)),
      r'摩擦力 %s N，法向反作用力 %s N' % (sf(F26 * sin(a26)), sf(m26 * g - F26 * cos(a26)))]
oe = [x.replace('摩擦力', 'friction').replace('，法向反作用力', ', normal reaction') for x in oz]
MCT(2, R, r'一名學生以 %d N、與水平成 $%d^\circ$ 的力拉一個 %d kg 的行李袋，使它沿粗糙水平地面以勻速移動。行李袋所受的摩擦力和地面施於它的法向反作用力是多少？' % (F26, a26, m26) + GZ,
    r'A student pulls a %d kg kit bag with a force of %d N at $%d^\circ$ to the horizontal so that it moves at constant velocity along rough horizontal ground. What are the friction on the bag and the normal reaction from the ground on it? ' % (m26, F26, a26) + GE,
    oz, oe, 'B',
    r'勻速：摩擦力 $=%d\cos%d^\circ=%s$ N；豎直：$R=%d\times9.81-%d\sin%d^\circ=%s$ N。C 忘記拉力的豎直分量減輕了地面的承托；D 把 sin、cos 對調。' % (F26, a26, sf(f26), m26, F26, a26, sf(R26)),
    r'Constant velocity: friction $=%d\cos%d^\circ=%s$ N; vertically: $R=%d\times9.81-%d\sin%d^\circ=%s$ N. C forgets that the vertical component of the pull reduces the support from the ground; D swaps sin and cos.' % (F26, a26, sf(f26), m26, F26, a26, sf(R26)))

# R27 繩與水平成 θ 拉玩具車，水平分量要 2.0 N（逆向）
need27, a27 = 2.0, 60
MC(1, R, r'一名小童用一條繩拉玩具車，繩與水平成 $%d^\circ$。要令拉力的水平分量為 2.0 N，繩的張力要多大？' % a27,
   r'A child pulls a toy car with a string at $%d^\circ$ to the horizontal. How large must the tension be for the horizontal component of the pull to be 2.0 N?' % a27,
   [need27 / cos(a27), need27 * cos(a27), need27 / sin(a27), need27 * sin(a27)], 'D',
   r'$T\cos%d^\circ=2.0$，$T=\dfrac{2.0}{0.5}=%s$ N。乘 $\cos$ 得 %s N；用 $\sin$ 得 %s N。' % (a27, sf(need27 / cos(a27), 2), sf(need27 * cos(a27), 2), sf(need27 / sin(a27))),
   r'$T\cos%d^\circ=2.0$, $T=\dfrac{2.0}{0.5}=%s$ N. Multiplying by $\cos$ gives %s N; using $\sin$ gives %s N.' % (a27, sf(need27 / cos(a27), 2), sf(need27 * cos(a27), 2), sf(need27 / sin(a27))),
   fmt=lambda v: '%s N' % sf(v, 2 if abs(v - 4.0) < 1e-9 or abs(v - 1.0) < 1e-9 else 3))

# R28 判斷：把力分解
MCS(2, R, r'一名學生以力 $F$ 斜向上拉一個放在粗糙水平地面上的箱子，箱子保持靜止。以下哪些陳述是正確的？\par (1) 摩擦力的大小等於 $F$ 的水平分量。\par (2) 法向反作用力小於箱子的重量。\par (3) 摩擦力的大小等於 $F$。',
    r'A student pulls a box on a rough horizontal floor with a force $F$ directed obliquely upwards. The box stays at rest. Which of the following statements are correct?\par (1) The magnitude of the friction equals the horizontal component of $F$.\par (2) The normal reaction is smaller than the weight of the box.\par (3) The magnitude of the friction equals $F$.',
    [2, 3, 0, 4], 'A',
    r'靜止，合力為零。(1) 水平：$f=F\cos\theta$，正確。(2) 豎直：$R=W-F\sin\theta<W$，正確。(3) $f=F\cos\theta<F$，錯。',
    r'At rest, net force zero. (1) Horizontally $f=F\cos\theta$, correct. (2) Vertically $R=W-F\sin\theta<W$, correct. (3) $f=F\cos\theta<F$, wrong.')

# R29 拉行李箱的加速度與距離（難）
m29, F29, a29, f29, t29 = 22, 70, 45, 35, 4.0
acc29 = (F29 * cos(a29) - f29) / m29
s29 = 0.5 * acc29 * t29 ** 2
MC(3, R, r'一名旅客以 %d N 的力沿把手方向拉一個 %d kg 的行李箱，把手與水平成 $%d^\circ$。行李箱由靜止開始沿水平地面移動，所受的阻力為 %d N。行李箱在首 4.0 s 內移動了多遠？' % (F29, m29, a29, f29),
   r'A traveller pulls a %d kg suitcase with a force of %d N along the handle, which makes $%d^\circ$ with the horizontal. Starting from rest, the suitcase moves along level ground against a resistive force of %d N. How far does it move in the first 4.0 s?' % (m29, F29, a29, f29),
   [s29, 0.5 * (F29 - f29) / m29 * t29 ** 2, acc29 * t29 ** 2, 0.5 * F29 * cos(a29) / m29 * t29 ** 2], 'C',
   r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}=%s$ m s$^{-2}$，$s=\frac12at^2=\frac12(%s)(4.0)^2=%s$ m。不分解得 %s m；漏了 $\frac12$ 得 %s m；忘記阻力得 %s m。' % (F29, a29, f29, m29, sf(acc29), sf(acc29), sf(s29), sf(0.5 * (F29 - f29) / m29 * t29 ** 2), sf(acc29 * t29 ** 2), sf(0.5 * F29 * cos(a29) / m29 * t29 ** 2)),
   r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}=%s$ m s$^{-2}$, $s=\frac12at^2=\frac12(%s)(4.0)^2=%s$ m. Not resolving gives %s m; missing $\frac12$ gives %s m; forgetting the resistance gives %s m.' % (F29, a29, f29, m29, sf(acc29), sf(acc29), sf(s29), sf(0.5 * (F29 - f29) / m29 * t29 ** 2), sf(acc29 * t29 ** 2), sf(0.5 * F29 * cos(a29) / m29 * t29 ** 2)),
   unit='m')

# R30 兩人用繩拉小船（同一邊不同角），求合力沿河分量
T30a, T30b, c30a, c30b = 200, 150, 30, 50
along30 = T30a * cos(c30a) + T30b * cos(c30b)
MC(3, R, r'兩名學生在同一河岸上各用一條水平繩拉一艘小船。繩 X 的張力為 %d N，與河道方向成 $%d^\circ$；繩 Y 的張力為 %d N，與河道方向成 $%d^\circ$。兩條繩都在河道的同一側。兩個拉力沿河道方向的分量之和是多少？' % (T30a, c30a, T30b, c30b),
   r'Two students on the same bank of a river each pull a small boat with a horizontal rope. Rope X has tension %d N at $%d^\circ$ to the river; rope Y has tension %d N at $%d^\circ$ to the river. Both ropes are on the same side of the river. What is the sum of the components of the two pulls along the river?' % (T30a, c30a, T30b, c30b),
   [along30, T30a + T30b, T30a * sin(c30a) + T30b * sin(c30b), T30a * cos(c30a) - T30b * cos(c30b)], 'A',
   r'沿河分量：$%d\cos%d^\circ+%d\cos%d^\circ=%s+%s=%s$ N。直接相加得 %d N；用 $\sin$ 得 %s N（那是垂直於河道的分量）；把兩個分量相減得 %s N（兩條繩都向前拉，分量應相加）。' % (T30a, c30a, T30b, c30b, sf(T30a * cos(c30a)), sf(T30b * cos(c30b)), sf(along30), T30a + T30b, sf(T30a * sin(c30a) + T30b * sin(c30b)), sf(T30a * cos(c30a) - T30b * cos(c30b))),
   r'Components along the river: $%d\cos%d^\circ+%d\cos%d^\circ=%s+%s=%s$ N. Adding directly gives %d N; using $\sin$ gives %s N (the components perpendicular to the river); subtracting the components gives %s N (both ropes pull forwards, so the components add).' % (T30a, c30a, T30b, c30b, sf(T30a * cos(c30a)), sf(T30b * cos(c30b)), sf(along30), T30a + T30b, sf(T30a * sin(c30a) + T30b * sin(c30b)), sf(T30a * cos(c30a) - T30b * cos(c30b))))

# R31 概念：角增加，勻速所需拉力（摩擦力固定）
MCT(2, R, r'一名學生用繩拉一個箱子，使它沿水平地面以勻速移動。假設箱子所受的摩擦力大小不變。若繩與水平所成的角由 $20^\circ$ 增至 $40^\circ$，要保持勻速，繩的張力要怎樣改變？',
    r'A student pulls a box with a rope so that it moves at constant velocity along horizontal ground. Assume the friction on the box stays constant in magnitude. If the angle between the rope and the horizontal increases from $20^\circ$ to $40^\circ$, how must the tension change to keep the velocity constant?',
    ['增加', '減少', '不變', '先減少後增加'], ['increase', 'decrease', 'stay the same', 'first decrease then increase'], 'A',
    r'勻速：$T\cos\theta=f$，$T=\dfrac{f}{\cos\theta}$。$\theta$ 增加，$\cos\theta$ 減少，所以 $T$ 要增加。',
    r'Constant velocity: $T\cos\theta=f$, $T=\dfrac{f}{\cos\theta}$. As $\theta$ increases, $\cos\theta$ decreases, so $T$ must increase.')

# R32 光滑地面拉箱：由加速度求 F 與水平的角（難）
m32, F32, acc32 = 8.0, 30, 3.0
th32 = deg(math.acos(m32 * acc32 / F32))
MCA(3, R, r'一個 8.0 kg 的箱子放在光滑水平地面上，受一個 %d N、斜向上的拉力作用，箱子以 3.0 m s$^{-2}$ 的加速度沿地面加速。拉力與水平所成的角是多少？' % F32,
    r'An 8.0 kg box on a smooth horizontal floor is acted on by an oblique upward pull of %d N. The box accelerates along the floor at 3.0 m s$^{-2}$. What angle does the pull make with the horizontal?' % F32,
    [th32, 90 - th32, deg(math.atan(m32 * acc32 / F32)), 90 - deg(math.atan(0.8))], 'D',
   r'$F\cos\theta=ma$：$%d\cos\theta=8.0\times3.0=24$，$\cos\theta=0.8$，$\theta=%s$。用 $\sin\theta=0.8$ 得 %s；用 $\tan$ 得 %s。' % (F32, dg(th32), dg(90 - th32), dg(deg(math.atan(0.8)))),
   r'$F\cos\theta=ma$: $%d\cos\theta=8.0\times3.0=24$, $\cos\theta=0.8$, $\theta=%s$. Using $\sin\theta=0.8$ gives %s; using $\tan$ gives %s.' % (F32, dg(th32), dg(90 - th32), dg(deg(math.atan(0.8)))))

# R33 風箏衝浪板：拉力分量（與豎直）
T33, a33 = 400, 55
MC(1, R, r'一名風箏衝浪者被風箏線拉着在水面上前進。風箏線的張力為 %d N，與\textbf{水平}成 $%d^\circ$。張力把衝浪者向上提的分量是多少？' % (T33, a33),
   r'A kitesurfer is pulled across the water by the kite line. The tension in the line is %d N at $%d^\circ$ to the \textbf{horizontal}. What is the component of the tension that lifts the kitesurfer upwards?' % (T33, a33),
   [T33 * sin(a33), T33 * cos(a33), T33 * tan(a33), T33 / sin(a33)], 'B',
   r'向上的分量 $=%d\sin%d^\circ=%s$ N。$%d\cos%d^\circ=%s$ N 是水平分量。' % (T33, a33, sf(T33 * sin(a33)), T33, a33, sf(T33 * cos(a33))),
   r'Upward component $=%d\sin%d^\circ=%s$ N. $%d\cos%d^\circ=%s$ N is the horizontal component.' % (T33, a33, sf(T33 * sin(a33)), T33, a33, sf(T33 * cos(a33))))


# ======================================================================
# 三力平衡：MC（17）
# ======================================================================
E = 'equil'


def two(W, a1, a2):
    """兩條繩與水平成 a1（左）、a2（右），吊着重 W：回傳 (T1, T2)。"""
    s = sin(a1 + a2)
    return W * cos(a2) / s, W * cos(a1) / s


# E1 畫框
W, a = 24, 25
T = W / 2 / sin(a)
MC(1, E, r'一個重 %d N 的畫框以一條掛線掛在牆上的釘上，掛線兩段對稱，各與水平成 $%d^\circ$。掛線的張力是多少？' % (W, a),
   r'A picture frame of weight %d N hangs from a nail on a wall by a wire. The two halves of the wire are symmetrical, each at $%d^\circ$ to the horizontal. What is the tension in the wire?' % (W, a),
   [T, W / 2 / cos(a), W / sin(a), W / 2 * sin(a)], 'C',
   r'豎直：$2T\sin%d^\circ=%d$，$T=%s$ N。用 $\cos$ 得 %s N；忘記有兩段線得 %s N。' % (a, W, sf(T), sf(W / 2 / cos(a)), sf(W / sin(a))),
   r'Vertically: $2T\sin%d^\circ=%d$, $T=%s$ N. Using $\cos$ gives %s N; forgetting there are two halves gives %s N.' % (a, W, sf(T), sf(W / 2 / cos(a)), sf(W / sin(a))))

# E2 第三個力（大小及方向）
oz = [r'25 N，與正西成 $%s$ 偏南' % dg(deg(math.atan(7 / 24))), r'25 N，與正西成 $%s$ 偏南' % dg(deg(math.atan(24 / 7))),
      r'31 N，與正西成 $%s$ 偏南' % dg(deg(math.atan(7 / 24))), r'25 N，與正東成 $%s$ 偏北' % dg(deg(math.atan(7 / 24)))]
oe = [r'25 N, at $%s$ south of west' % dg(deg(math.atan(7 / 24))), r'25 N, at $%s$ south of west' % dg(deg(math.atan(24 / 7))),
      r'31 N, at $%s$ south of west' % dg(deg(math.atan(7 / 24))), r'25 N, at $%s$ north of east' % dg(deg(math.atan(7 / 24)))]
MCT(2, E, r'三個力作用在一個靜止的物體上。其中兩個力為 24 N 向東和 7.0 N 向北。第三個力的大小和方向是怎樣的？',
    r'Three forces act on an object at rest. Two of them are 24 N due east and 7.0 N due north. What are the magnitude and direction of the third force?',
    oz, oe, 'A',
    r'第三個力與另外兩力的合力大小相等、方向相反。合力 $=\sqrt{24^2+7.0^2}=25$ N，指向東偏北 $\tan^{-1}\frac{7}{24}=%s$；所以第三個力為 25 N，指向西偏南 $%s$。C 把兩個力直接相加；D 是合力而不是平衡力。' % (dg(deg(math.atan(7 / 24))), dg(deg(math.atan(7 / 24)))),
    r'The third force is equal in magnitude and opposite in direction to the resultant of the other two. Resultant $=\sqrt{24^2+7.0^2}=25$ N at $\tan^{-1}\frac{7}{24}=%s$ north of east, so the third force is 25 N at $%s$ south of west. C adds the forces directly; D is the resultant, not the balancing force.' % (dg(deg(math.atan(7 / 24))), dg(deg(math.atan(7 / 24)))))

# E3 擺錘被斜向上的力拉開（難）
m3, c3, f3 = 2.0, 35, 20
W3 = m3 * g
F3 = W3 * sin(c3) / cos(c3 - f3)
MC(3, E, r'一個 2.0 kg 的小球以輕繩吊在天花板下。一個在水平\textbf{上方} $%d^\circ$ 的力 $F$ 把小球拉向一邊，小球靜止時繩與豎直成 $%d^\circ$，如圖所示。$F$ 的大小是多少？' % (f3, c3) + GZ,
   r'A 2.0 kg ball hangs from the ceiling by a light string. A force $F$ directed at $%d^\circ$ \textbf{above} the horizontal pulls the ball aside. At rest, the string makes $%d^\circ$ with the vertical, as shown. What is the magnitude of $F$? ' % (f3, c3) + GE,
   [F3, W3 * tan(c3), W3 * tan(c3) / cos(f3), W3 * cos(c3)], 'B',
   r'水平：$F\cos%d^\circ=T\sin%d^\circ$；豎直：$F\sin%d^\circ+T\cos%d^\circ=19.62$。由第一式 $T=\dfrac{F\cos%d^\circ}{\sin%d^\circ}$，代入第二式得 $F=\dfrac{19.62\sin%d^\circ}{\cos%d^\circ}=%s$ N。當作 $F$ 水平得 %s N；只把 $F$ 的水平分量當作 $mg\tan\theta$ 得 %s N（忽略了 $F$ 的豎直分量）。' % (f3, c3, f3, c3, f3, c3, c3, c3 - f3, sf(F3), sf(W3 * tan(c3)), sf(W3 * tan(c3) / cos(f3))),
   r'Horizontally: $F\cos%d^\circ=T\sin%d^\circ$; vertically: $F\sin%d^\circ+T\cos%d^\circ=19.62$. From the first, $T=\dfrac{F\cos%d^\circ}{\sin%d^\circ}$; substituting gives $F=\dfrac{19.62\sin%d^\circ}{\cos%d^\circ}=%s$ N. Treating $F$ as horizontal gives %s N; taking the horizontal component of $F$ as $mg\tan\theta$ gives %s N (ignoring the vertical component of $F$).' % (f3, c3, f3, c3, f3, c3, c3, c3 - f3, sf(F3), sf(W3 * tan(c3)), sf(W3 * tan(c3) / cos(f3))),
   fig=pend(c3, '$F$', '2.0 kg', F_ang=f3))

# E4 吊籃：水平繩 + 斜繩（與豎直）
m4, a4 = 3.0, 35
W4 = m4 * g
MC(2, E, r'一個 3.0 kg 的吊籃以兩條繩掛着：一條水平連到牆上，另一條與\textbf{豎直}成 $%d^\circ$ 連到天花板，如圖所示。水平繩的張力是多少？' % a4 + GZ,
   r'A 3.0 kg hanging basket is held by two strings: one horizontal to a wall and the other at $%d^\circ$ to the \textbf{vertical} to the ceiling, as shown. What is the tension in the horizontal string? ' % a4 + GE,
   [W4 * tan(a4), W4 / cos(a4), W4 * sin(a4), W4 / tan(a4)], 'D',
   r'斜繩：$T\cos%d^\circ=W$，$T\sin%d^\circ=T_h$，所以 $T_h=W\tan%d^\circ=29.43\tan%d^\circ=%s$ N。%s N 是斜繩的張力；用 $\tan$ 的倒數得 %s N（把角當作與水平所成的角）。' % (a4, a4, a4, a4, sf(W4 * tan(a4)), sf(W4 / cos(a4)), sf(W4 / tan(a4))),
   r'Slanted string: $T\cos%d^\circ=W$, $T\sin%d^\circ=T_h$, so $T_h=W\tan%d^\circ=29.43\tan%d^\circ=%s$ N. %s N is the tension in the slanted string; dividing by $\tan$ gives %s N (treating the angle as from the horizontal).' % (a4, a4, a4, a4, sf(W4 * tan(a4)), sf(W4 / cos(a4)), sf(W4 / tan(a4))),
   fig_zh=wallhang(a4, 'v', '水平繩', '斜繩', '3.0 kg'), fig_en=wallhang(a4, 'v', 'horizontal string', 'slanted string', '3.0 kg'))

# E5 氫氣球在風中
U5, a5 = 3.0, 30
oz = [r'風力 %s N，張力 %s N' % (sf(U5 * tan(a5)), sf(U5 / cos(a5))), r'風力 %s N，張力 %s N' % (sf(U5 / tan(a5)), sf(U5 / sin(a5))),
      r'風力 %s N，張力 %s N' % (sf(U5 * sin(a5)), sf(U5 * cos(a5))), r'風力 %s N，張力 %s N' % (sf(U5 * tan(a5)), sf(U5 * cos(a5)))]
oe = [x.replace('風力', 'wind force').replace('，張力', ', tension') for x in oz]
oz = [oz[2], oz[0], oz[3], oz[1]]; oe = [oe[2], oe[0], oe[3], oe[1]]
MCT(2, E, r'一個氫氣球以一條繩繫在地面上。氣球所受向上的力（浮力減去重量）為 %s N。水平的風令繩與\textbf{豎直}成 $%d^\circ$，氣球保持靜止。風施於氣球的水平力和繩的張力是多少？' % (sf(U5, 2), a5),
    r'A helium balloon is tied to the ground by a string. The net upward force on the balloon (upthrust minus weight) is %s N. A horizontal wind makes the string incline at $%d^\circ$ to the \textbf{vertical} and the balloon stays at rest. What are the horizontal force of the wind on the balloon and the tension in the string?' % (sf(U5, 2), a5),
    oz, oe, 'B',
    r'繩的張力的豎直分量平衡向上的力：$T\cos%d^\circ=3.0$，$T=%s$ N；水平分量平衡風力：$F=T\sin%d^\circ=3.0\tan%d^\circ=%s$ N。' % (a5, sf(U5 / cos(a5)), a5, a5, sf(U5 * tan(a5))),
    r'The vertical component of the tension balances the upward force: $T\cos%d^\circ=3.0$, $T=%s$ N; the horizontal component balances the wind: $F=T\sin%d^\circ=3.0\tan%d^\circ=%s$ N.' % (a5, sf(U5 / cos(a5)), a5, a5, sf(U5 * tan(a5))))

# E6 船以兩條繩繫在河中
F6, a6 = 900, 40
T6e = F6 / 2 / cos(a6)
MC(2, E, r'一艘船停在河中，以兩條水平繩分別繫在兩岸，兩條繩對稱，各與河水流動方向的反方向成 $%d^\circ$（俯視）。水流施於船的力為 %d N，沿水流方向。每條繩的張力是多少？' % (a6, F6),
   r'A boat is held at rest in a river by two horizontal ropes tied to the two banks. The ropes are symmetrical, each at $%d^\circ$ to the upstream direction (top view). The water exerts a force of %d N on the boat in the direction of the current. What is the tension in each rope?' % (a6, F6),
   [T6e, F6 / 2 / sin(a6), F6 / cos(a6), F6 / 2 * cos(a6)], 'A',
   r'沿水流方向：$2T\cos%d^\circ=%d$，$T=%s$ N。用 $\sin$ 得 %s N；忘記兩條繩分擔得 %s N。' % (a6, F6, sf(T6e), sf(F6 / 2 / sin(a6)), sf(F6 / cos(a6))),
   r'Along the current: $2T\cos%d^\circ=%d$, $T=%s$ N. Using $\sin$ gives %s N; forgetting that two ropes share the load gives %s N.' % (a6, F6, sf(T6e), sf(F6 / 2 / sin(a6)), sf(F6 / cos(a6))))

# E7 判斷：水平繩 + 斜繩
MCS(1, E, r'一個重 $W$ 的物體以兩條繩吊着而靜止：繩 X 水平，繩 Y 與豎直成 $30^\circ$。以下哪些陳述是正確的？\par (1) Y 的張力大於 $W$。\par (2) X 的張力小於 $W$。\par (3) Y 的張力大於 X 的張力。',
    r'An object of weight $W$ hangs at rest from two strings: string X is horizontal and string Y makes $30^\circ$ with the vertical. Which of the following statements are correct?\par (1) The tension in Y is greater than $W$.\par (2) The tension in X is less than $W$.\par (3) The tension in Y is greater than the tension in X.',
    [2, 3, 4, 5], 'D',
    r'$T_Y=\dfrac{W}{\cos30^\circ}=1.15W>W$；$T_X=W\tan30^\circ=0.577W<W$；$T_Y>T_X$。三句都正確。',
    r'$T_Y=\dfrac{W}{\cos30^\circ}=1.15W>W$; $T_X=W\tan30^\circ=0.577W<W$; $T_Y>T_X$. All three are correct.')

# E8 吊環
W8, a8 = 550, 15
T8 = W8 / 2 / cos(a8)
MC(2, E, r'一名重 %d N 的體操運動員雙手握着兩個吊環，靜止懸掛在空中。兩條吊環繩對稱，各與\textbf{豎直}成 $%d^\circ$。每條吊環繩的張力是多少？' % (W8, a8),
   r'A gymnast of weight %d N hangs at rest holding two rings. The two ring ropes are symmetrical, each at $%d^\circ$ to the \textbf{vertical}. What is the tension in each rope?' % (W8, a8),
   [T8, W8 / 2 / sin(a8), W8 / cos(a8), W8 / 2], 'C',
   r'豎直：$2T\cos%d^\circ=%d$，$T=%s$ N。用 $\sin$ 得 %s N（把角當作與水平的角）；%d N 是繩豎直時的答案。' % (a8, W8, sf(T8), sf(W8 / 2 / sin(a8)), W8 // 2),
   r'Vertically: $2T\cos%d^\circ=%d$, $T=%s$ N. Using $\sin$ gives %s N (treating the angle as from the horizontal); %d N is the answer for vertical ropes.' % (a8, W8, sf(T8), sf(W8 / 2 / sin(a8)), W8 // 2))

# E9 兩條不對稱的繩（難）
W9, b1, b2 = 80, 25, 50
T9a, T9b = two(W9, b1, b2)
MC(3, E, r'一盞重 %d N 的吊燈以兩條繩 P 和 Q 吊着而靜止。P 與水平成 $%d^\circ$，Q 與水平成 $%d^\circ$，如圖所示。Q 的張力是多少？' % (W9, b1, b2),
   r'A lamp of weight %d N hangs at rest from two strings P and Q. P makes $%d^\circ$ with the horizontal and Q makes $%d^\circ$ with the horizontal, as shown. What is the tension in Q?' % (W9, b1, b2),
   [T9b, T9a, W9 / (sin(b1) + sin(b2)), W9 / sin(b2)], 'D',
   r'水平：$T_P\cos%d^\circ=T_Q\cos%d^\circ$；豎直：$T_P\sin%d^\circ+T_Q\sin%d^\circ=%d$。解得 $T_Q=\dfrac{%d\cos%d^\circ}{\sin%d^\circ}=%s$ N，$T_P=%s$ N。假設兩條繩張力相等得 %s N；以為 Q 獨力承托重量得 %s N。' % (b1, b2, b1, b2, W9, W9, b1, b1 + b2, sf(T9b), sf(T9a), sf(W9 / (sin(b1) + sin(b2))), sf(W9 / sin(b2))),
   r'Horizontally: $T_P\cos%d^\circ=T_Q\cos%d^\circ$; vertically: $T_P\sin%d^\circ+T_Q\sin%d^\circ=%d$. Solving, $T_Q=\dfrac{%d\cos%d^\circ}{\sin%d^\circ}=%s$ N and $T_P=%s$ N. Assuming equal tensions gives %s N; assuming Q alone supports the weight gives %s N.' % (b1, b2, b1, b2, W9, W9, b1, b1 + b2, sf(T9b), sf(T9a), sf(W9 / (sin(b1) + sin(b2))), sf(W9 / sin(b2))),
   fig=hang2(b1, b2, 'P', 'Q', '%d N' % W9))

# E10 攀石者靠牆
W10, a10 = 700, 20
MC(2, E, r'一名重 %d N 的攀石者雙腳撐着光滑的豎直牆，靠一條繩吊着而靜止。繩與\textbf{豎直}成 $%d^\circ$。把攀石者當作一個質點，牆施於他的水平力是多少？' % (W10, a10),
   r'A climber of weight %d N rests with his feet against a smooth vertical wall, supported by a rope. The rope makes $%d^\circ$ with the \textbf{vertical}. Treating the climber as a particle, what is the horizontal force exerted by the wall on him?' % (W10, a10),
   [W10 * tan(a10), W10 / cos(a10), W10 * sin(a10), W10 / tan(a10)], 'A',
   r'三力平衡：$T\cos%d^\circ=%d$，$N=T\sin%d^\circ=%d\tan%d^\circ=%s$ N。%s N 是繩的張力；$W\sin\theta$ 漏了除以 $\cos\theta$。' % (a10, W10, a10, W10, a10, sf(W10 * tan(a10)), sf(W10 / cos(a10))),
   r'Three forces in equilibrium: $T\cos%d^\circ=%d$, $N=T\sin%d^\circ=%d\tan%d^\circ=%s$ N. %s N is the tension; $W\sin\theta$ forgets to divide by $\cos\theta$.' % (a10, W10, a10, W10, a10, sf(W10 * tan(a10)), sf(W10 / cos(a10))))

# E11 吊機鋼纜被橫拉，求重量
F11, a11 = 300, 12
W11 = F11 / tan(a11)
MC(2, E, r'吊機的鋼纜吊着一個貨箱。一名工人用一條水平繩以 %d N 的力把貨箱拉向一邊，貨箱靜止時鋼纜與豎直成 $%d^\circ$。貨箱的重量是多少？' % (F11, a11),
   r'A crane cable holds a crate. A worker pulls the crate sideways with a horizontal rope with a force of %d N. When the crate is at rest, the cable makes $%d^\circ$ with the vertical. What is the weight of the crate?' % (F11, a11),
   [W11, F11 * tan(a11), F11 / sin(a11), F11 / cos(a11)], 'B',
   r'鋼纜：$T\sin%d^\circ=%d$，$T\cos%d^\circ=W$，所以 $W=\dfrac{%d}{\tan%d^\circ}=%s$ N。$%d/\sin%d^\circ=%s$ N 是鋼纜的張力。' % (a11, F11, a11, F11, a11, sf(W11), F11, a11, sf(F11 / sin(a11))),
   r'Cable: $T\sin%d^\circ=%d$, $T\cos%d^\circ=W$, so $W=\dfrac{%d}{\tan%d^\circ}=%s$ N. $%d/\sin%d^\circ=%s$ N is the tension in the cable.' % (a11, F11, a11, F11, a11, sf(W11), F11, a11, sf(F11 / sin(a11))))

# E12 三力平衡：可能的第三力
MC(1, E, r'三個力作用在一個物體上，物體保持靜止。其中兩個力的大小為 6.0 N 和 9.0 N。以下哪一個\textbf{不可能}是第三個力的大小？',
   r'Three forces act on an object, which stays at rest. Two of the forces have magnitudes 6.0 N and 9.0 N. Which of the following \textbf{cannot} be the magnitude of the third force?',
   [2.0, 3.0, 10, 15], 'A',
   r'第三個力等於另外兩力合力的大小，合力介乎 $9.0-6.0=3.0$ N 與 $9.0+6.0=15$ N 之間（包括兩端）。2.0 N 小於 3.0 N，不可能。',
   r'The third force equals the magnitude of the resultant of the other two, which lies between $9.0-6.0=3.0$ N and $9.0+6.0=15$ N inclusive. 2.0 N is less than 3.0 N, so it is impossible.',
   n=2)

# E13 繩的最大張力 → 最小角（難）
W13, Tm13 = 60, 50
th13 = deg(math.asin(W13 / 2 / Tm13))
MCA(3, E, r'一個重 %d N 的物體以兩條相同的繩對稱地吊着，兩條繩與水平所成的角均為 $\theta$。每條繩的張力超過 %d N 便會斷裂。$\theta$ 的最小值是多少？' % (W13, Tm13),
    r'An object of weight %d N is hung symmetrically by two identical strings, each making an angle $\theta$ with the horizontal. Each string breaks if its tension exceeds %d N. What is the minimum value of $\theta$?' % (W13, Tm13),
    [th13, 90 - th13, deg(math.asin(Tm13 / W13)), deg(math.atan(W13 / 2 / Tm13))], 'C',
   r'$2T\sin\theta=%d$，$T=\dfrac{30}{\sin\theta}\le%d$，$\sin\theta\ge0.6$，$\theta\ge%s$。%s 是用 $\cos$ 計算的結果；用 $\tan$ 得 %s；把比例倒轉，誤寫成 $\sin\theta=\dfrac{T}{W}=\dfrac{50}{60}$，得 %s。' % (W13, Tm13, dg(th13), dg(90 - th13), dg(deg(math.atan(0.6))), dg(deg(math.asin(Tm13 / W13)))),
   r'$2T\sin\theta=%d$, $T=\dfrac{30}{\sin\theta}\le%d$, $\sin\theta\ge0.6$, $\theta\ge%s$. %s results from using $\cos$; using $\tan$ gives %s; inverting the ratio, i.e. wrongly writing $\sin\theta=\dfrac{T}{W}=\dfrac{50}{60}$, gives %s.' % (W13, Tm13, dg(th13), dg(90 - th13), dg(deg(math.atan(0.6))), dg(deg(math.asin(Tm13 / W13)))))

# E14 禮堂喇叭（與豎直）
W14, c1, c2 = 400, 60, 45
# 與豎直 c1、c2 → 與水平 30、45
T14a, T14b = two(W14, 90 - c1, 90 - c2)
MC(2, E, r'禮堂天花板下以兩條鏈吊着一個重 %d N 的喇叭，喇叭靜止。左鏈與\textbf{豎直}成 $%d^\circ$，右鏈與\textbf{豎直}成 $%d^\circ$。左鏈的張力是多少？' % (W14, c1, c2),
   r'A loudspeaker of weight %d N hangs at rest from the ceiling of a hall by two chains. The left chain makes $%d^\circ$ with the \textbf{vertical} and the right chain makes $%d^\circ$ with the \textbf{vertical}. What is the tension in the left chain?' % (W14, c1, c2),
   [T14a, T14b, W14 / 2 / cos(c1), W14 * cos(c1)], 'C',
   r'與水平的角分別為 $30^\circ$ 和 $45^\circ$。水平：$T_L\sin%d^\circ=T_R\sin%d^\circ$；豎直：$T_L\cos%d^\circ+T_R\cos%d^\circ=%d$。解得 $T_L=%s$ N，$T_R=%s$ N。' % (c1, c2, c1, c2, W14, sf(T14a), sf(T14b)),
   r'The angles with the horizontal are $30^\circ$ and $45^\circ$. Horizontally: $T_L\sin%d^\circ=T_R\sin%d^\circ$; vertically: $T_L\cos%d^\circ+T_R\cos%d^\circ=%d$. Solving, $T_L=%s$ N and $T_R=%s$ N.' % (c1, c2, c1, c2, W14, sf(T14a), sf(T14b)))

# E15 概念：張力與水平力的合力
MCT(1, E, r'一個重 $W$ 的擺錘以繩吊着，被一個水平力 $F$ 拉開後保持靜止。繩的張力 $T$ 與 $F$ 的合力是怎樣的？',
    r'A pendulum bob of weight $W$ hangs from a string. It is pulled aside by a horizontal force $F$ and stays at rest. What is the resultant of the tension $T$ and $F$?',
    [r'零', r'大小為 $W$，方向豎直向下', r'大小為 $W$，方向豎直向上', r'大小大於 $W$，方向豎直向上'],
    [r'zero', r'magnitude $W$, vertically downwards', r'magnitude $W$, vertically upwards', r'magnitude greater than $W$, vertically upwards'], 'C',
    r'三力平衡時，任何兩個力的合力與第三個力大小相等、方向相反。$T$ 與 $F$ 的合力平衡重量 $W$，所以是 $W$ 向上。',
    r'For three forces in equilibrium, the resultant of any two is equal and opposite to the third. The resultant of $T$ and $F$ balances the weight $W$, so it is $W$ upwards.',
    fig=pend(30, '$F$'))

# E16 吊床
W16, a16 = 600, 20
T16 = W16 / 2 / sin(a16)
MC(1, E, r'一名重 %d N 的學生坐在吊床中間。吊床兩邊的繩對稱，各與水平成 $%d^\circ$。每條繩的張力是多少？' % (W16, a16),
   r'A student of weight %d N sits in the middle of a hammock. The ropes on the two sides are symmetrical, each at $%d^\circ$ to the horizontal. What is the tension in each rope?' % (W16, a16),
   [T16, W16 / 2 / cos(a16), W16 / 2, W16 / sin(a16)], 'D',
   r'豎直：$2T\sin%d^\circ=%d$，$T=%s$ N。注意繩越接近水平，張力越大，甚至大過學生的重量。' % (a16, W16, sf(T16)),
   r'Vertically: $2T\sin%d^\circ=%d$, $T=%s$ N. Note that the closer the ropes are to horizontal, the larger the tension, even larger than the student’s weight.' % (a16, W16, sf(T16)))

# E17 方格紙上兩個力，求平衡所需的第三力
fig17 = PIC + r'\draw[step=0.5,gray!50,very thin] (-1.5,-1.0) grid (2.5,2.5);'
fig17 += r'\draw[->,very thick] (0,0) -- (1.5,0.5) node[right,inner sep=2pt] {$F_1$};'
fig17 += r'\draw[->,very thick] (0,0) -- (-0.5,1.5) node[above,inner sep=2pt] {$F_2$};'
fig17 += r'\fill (0,0) circle (1.6pt); \node[below right,inner sep=1pt] at (0,0) {O};' + END
F17 = math.hypot(2, 4)
MC(2, E, r'兩個力 $F_1$ 和 $F_2$ 作用在 O 點，畫在方格紙上，每格的邊長代表 1 N，如圖所示。要使 O 點平衡，第三個力的大小是多少？',
   r'Two forces $F_1$ and $F_2$ act at point O and are drawn on square grid paper; the side of each square represents 1 N, as shown. What is the magnitude of the third force needed to keep O in equilibrium?',
   [F17, math.hypot(3, 1) + math.hypot(1, 3), math.hypot(4, 2) / 2, math.hypot(3, 3)], 'B',
   r'$F_1=(3,\,1)$ N，$F_2=(-1,\,3)$ N，合力 $=(2,\,4)$ N，大小 $=\sqrt{2^2+4^2}=%s$ N。第三個力與合力大小相等、方向相反。把兩個力的大小直接相加得 %s N。' % (sf(F17), sf(2 * math.hypot(3, 1))),
   r'$F_1=(3,\,1)$ N, $F_2=(-1,\,3)$ N, resultant $=(2,\,4)$ N, magnitude $=\sqrt{2^2+4^2}=%s$ N. The third force has the same magnitude in the opposite direction. Adding the magnitudes directly gives %s N.' % (sf(F17), sf(2 * math.hypot(3, 1))),
   fig=fig17)


# ======================================================================
# 結構題 SQ
# ======================================================================
def sail_fig(a, lab, L):
    t = {'zh': ('前進方向', '帆船（俯視）'), 'en': ('direction of motion', 'sailing boat (top view)')}[L]
    s = PIC + r'\draw[thick,fill=gray!10] (-1.6,-0.35) -- (0.9,-0.35) .. controls (1.5,-0.3) and (1.9,-0.1) .. (2.1,0) .. controls (1.9,0.1) and (1.5,0.3) .. (0.9,0.35) -- (-1.6,0.35) -- cycle;'
    s += r'\draw[densely dashed] (0,0) -- (3.4,0);'
    s += r'\draw[->,thin] (2.4,-0.7) -- (3.4,-0.7); \node[below,font=\footnotesize] at (2.9,-0.75) {%s};' % t[0]
    s += farrow(0, 0, a, 2.2, lab, 'above')
    s += arc(0, 0, 0, a, 0.9, r'$%s^\circ$' % sf(a, 2), 1.22)
    s += r'\fill (0,0) circle (1.5pt); \node[below,font=\footnotesize] at (-0.6,-0.4) {%s};' % t[1]
    return s + END


def balloon_fig(a, L):
    t = {'zh': ('風', '繩'), 'en': ('wind', 'string')}[L]
    Ls = 2.6
    bx, by = Ls * sin(a), Ls * cos(a)
    s = PIC + ground(-1.0, bx + 1.2)
    s += r'\draw[densely dashed] (0,0) -- (0,%.2f);' % (by * 0.85)
    s += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (bx, by)
    s += arc(0, 0, 90 - a, 90, 0.8, r'$%s^\circ$' % sf(a, 2), 1.12)
    s += r'\filldraw[fill=gray!25,draw=black,thick] (%.3f,%.3f) circle (0.42);' % (bx, by + 0.42)
    s += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (bx / 2, by / 2, t[1])
    for k in (0.0, 0.35):
        s += r'\draw[->,thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (bx - 1.9, by + 0.25 + k, bx - 0.9, by + 0.25 + k)
    s += r'\node[left] at (%.3f,%.3f) {%s};' % (bx - 1.9, by + 0.42, t[0])
    return s + END


def grid_vec(nx, ny, lab='$F$'):
    s = PIC + r'\draw[step=0.5,gray!50,very thin] (0,0) grid (%.1f,%.1f);' % (0.5 * nx + 1.0, 0.5 * ny + 1.0)
    s += r'\draw[->,very thick] (0.5,0.5) -- (%.2f,%.2f) node[above right,inner sep=1pt] {%s};' % (0.5 + 0.5 * nx, 0.5 + 0.5 * ny, lab)
    s += r'\fill (0.5,0.5) circle (1.5pt); \node[below left,inner sep=1pt] at (0.5,0.5) {O};'
    return s + END


# ---------------- SQ resolve 1（易）玩具車 ----------------
m, F, a = 2.5, 12, 35
Fx, Fy = F * cos(a), F * sin(a)
Rn = m * g - Fy
SQ(1, R, r'一名小童用把手以 %d N 的力拉一架 2.5 kg 的玩具手推車，把手與水平成 $%d^\circ$，如圖 1 所示。地面光滑。' % (F, a) + GZ,
   r'A child pulls a 2.5 kg toy wagon by its handle with a force of %d N. The handle makes $%d^\circ$ with the horizontal, as shown in Figure 1. The ground is smooth. ' % (F, a) + GE,
   [P(2, 3, r'求拉力的水平分量和豎直分量。', r'Find the horizontal and vertical components of the pull.',
      r'水平分量 $=%d\cos%d^\circ=%s$ N \quad 1A\\ 豎直分量 $=%d\sin%d^\circ=%s$ N \quad 1A' % (F, a, sf(Fx), F, a, sf(Fy)),
      r'Horizontal component $=%d\cos%d^\circ=%s$ N \quad 1A\\ Vertical component $=%d\sin%d^\circ=%s$ N \quad 1A' % (F, a, sf(Fx), F, a, sf(Fy)), '1A+1A'),
    P(2, 3, r'求地面施於手推車的法向反作用力。', r'Find the normal reaction from the ground on the wagon.',
      r'$R=mg-F\sin%d^\circ=2.5\times9.81-%s$ \quad 1M\\ $=%s$ N \quad 1A' % (a, sf(Fy), sf(Rn)),
      r'$R=mg-F\sin%d^\circ=2.5\times9.81-%s$ \quad 1M\\ $=%s$ N \quad 1A' % (a, sf(Fy), sf(Rn)), '1M+1A'),
    P(2, 3, r'求手推車的加速度。', r'Find the acceleration of the wagon.',
      r'$a=\dfrac{%s}{2.5}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(Fx), sf(Fx / m)),
      r'$a=\dfrac{%s}{2.5}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(Fx), sf(Fx / m)), '1M+1A')],
   fig_zh=pull_fig(a, '%d N' % F, blab='手推車'), fig_en=pull_fig(a, '%d N' % F, blab='wagon'))

# ---------------- SQ resolve 2（中）勻速拉箱，解釋斜拉較省力 ----------------
m, T, a = 30, 110, 25
f = T * cos(a); Rn = m * g - T * sin(a)
SQ(2, R, r'一名工人用繩拉一個 %d kg 的木箱，使它沿粗糙水平地面以勻速移動。繩的張力為 %d N，與水平成 $%d^\circ$，如圖 1 所示。' % (m, T, a) + GZ,
   r'A worker pulls a %d kg crate with a rope so that it moves at constant velocity along rough horizontal ground. The tension in the rope is %d N at $%d^\circ$ to the horizontal, as shown in Figure 1. ' % (m, T, a) + GE,
   [P(2, 3, r'求木箱所受的摩擦力。', r'Find the friction acting on the crate.',
      r'勻速，水平合力為零：$f=%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (T, a, sf(f)),
      r'Constant velocity, so the net horizontal force is zero: $f=%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (T, a, sf(f)), '1M+1A'),
    P(2, 3, r'求地面施於木箱的法向反作用力。', r'Find the normal reaction from the ground on the crate.',
      r'$R=%d\times9.81-%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, T, a, sf(Rn)),
      r'$R=%d\times9.81-%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, T, a, sf(Rn)), '1M+1A'),
    P(2, 3, r'另一名工人說：「斜向上拉比水平拉容易拉動箱子。」從法向反作用力及摩擦力的角度解釋這句話。',
      r'Another worker says, ‘It is easier to move the crate by pulling it obliquely upwards than by pulling it horizontally.’ Explain this in terms of the normal reaction and friction.',
      r'拉力的豎直分量向上，令法向反作用力減少（地面與箱子之間壓得較輕）。 \quad 1\\ 所以摩擦力減少，所需的水平分量（拉力）也較小。 \quad 1',
      r'The vertical component of the pull acts upwards and reduces the normal reaction (the crate presses less on the ground). \quad 1\\ So the friction is smaller and a smaller horizontal component (pull) is needed. \quad 1', '1+1')],
   fig_zh=pull_fig(a, '%d N' % T, blab='%d kg' % m, motion='運動方向'), fig_en=pull_fig(a, '%d N' % T, blab='%d kg' % m, motion='motion'))

# ---------------- SQ resolve 3（中）推與拉草地滾筒 ----------------
W, F, a = 500, 200, 30
Rpush, Rpull = W + F * sin(a), W - F * sin(a)
SQ(2, R, r'一個重 %d N 的草地滾筒可以用兩種方法沿水平草地移動：沿手柄斜向下\textbf{推}，或沿手柄斜向上\textbf{拉}。兩種方法中，作用於手柄的力都是 %d N，與水平成 $%d^\circ$，如下表所示。' % (W, F, a),
   r'A lawn roller of weight %d N can be moved along level grass in two ways: \textbf{pushing} it obliquely downwards along the handle, or \textbf{pulling} it obliquely upwards along the handle. In both cases the force on the handle is %d N at $%d^\circ$ to the horizontal, as shown in the table.' % (W, F, a),
   [P(2, 3, r'求兩種方法中力的水平分量。', r'Find the horizontal component of the force in each method.',
      r'兩者相同：$%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a))),
      r'The same for both: $%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a))), '1M+1A'),
    P(3, 4, r'求兩種方法中草地施於滾筒的法向反作用力。', r'Find the normal reaction from the grass on the roller in each method.',
      r'豎直分量 $=%d\sin%d^\circ=%s$ N \quad 1M\\ 推：$R=%d+%s=%s$ N \quad 1A\\ 拉：$R=%d-%s=%s$ N \quad 1A' % (F, a, sf(F * sin(a)), W, sf(F * sin(a)), sf(Rpush), W, sf(F * sin(a)), sf(Rpull)),
      r'Vertical component $=%d\sin%d^\circ=%s$ N \quad 1M\\ Push: $R=%d+%s=%s$ N \quad 1A\\ Pull: $R=%d-%s=%s$ N \quad 1A' % (F, a, sf(F * sin(a)), W, sf(F * sin(a)), sf(Rpush), W, sf(F * sin(a)), sf(Rpull)), '1M+1A+1A'),
    P(2, 3, r'用 (b) 的結果解釋為何\textbf{推}滾筒能把草地壓得較平。', r'Using the results of (b), explain why \textbf{pushing} the roller flattens the grass more.',
      r'推的時候法向反作用力較大， \quad 1\\ 即滾筒施於草地的力（反作用力）較大，草地被壓得較平。 \quad 1',
      r'When pushing, the normal reaction is larger, \quad 1\\ so the force the roller exerts on the grass (its reaction pair) is larger and the grass is flattened more. \quad 1', '1+1')],
   fig_zh=tab([[r'\textbf{方法}', r'\textbf{力的大小}', r'\textbf{力的方向}'], ['推', '%d N' % F, r'水平\textbf{下方} $%d^\circ$' % a], ['拉', '%d N' % F, r'水平\textbf{上方} $%d^\circ$' % a]], '|c|c|c|'),
   fig_en=tab([[r'\textbf{Method}', r'\textbf{Magnitude}', r'\textbf{Direction}'], ['push', '%d N' % F, r'$%d^\circ$ \textbf{below} horizontal' % a], ['pull', '%d N' % F, r'$%d^\circ$ \textbf{above} horizontal' % a]], '|c|c|c|'), cap=False)

# ---------------- SQ resolve 4（中）力感應器實驗 ----------------
F4 = 8.0
angs = [0, 20, 40, 60]
rd = [F4 * cos(x) for x in angs]
SQ(2, R, r'一名學生研究力的水平分量如何隨角度改變。他把一個力感應器 X 水平地固定，用另一個彈簧秤 Y 斜向拉一個放在光滑水平桌面上的小車，使小車靜止（X 拉住小車）。Y 的讀數保持為 8.0 N，他改變 Y 與水平所成的角 $\theta$，記錄 X 的讀數，結果如下表。',
   r'A student investigates how the horizontal component of a force varies with angle. A force sensor X is fixed horizontally and holds a trolley on a smooth horizontal bench, while a spring balance Y pulls the trolley obliquely so that it stays at rest. The reading of Y is kept at 8.0 N. He varies the angle $\theta$ between Y and the horizontal and records the reading of X, as shown in the table.',
   [P(1, 2, r'為何 X 的讀數等於 Y 的拉力的水平分量？', r'Why does the reading of X equal the horizontal component of the pull of Y?',
      r'小車靜止，水平合力為零，所以 X 的拉力與 Y 的水平分量大小相等（方向相反）。 \quad 1',
      r'The trolley is at rest, so the net horizontal force is zero; the pull of X is equal (and opposite) to the horizontal component of Y. \quad 1', '1'),
    P(2, 3, r'求表中 $\theta=40^\circ$ 時 X 的讀數 $p$。', r'Find the reading $p$ of X in the table when $\theta=40^\circ$.',
      r'$p=8.0\cos40^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % sf(rd[2]), r'$p=8.0\cos40^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % sf(rd[2]), '1M+1A'),
    P(2, 3, r'預測當 $\theta$ 增至 $90^\circ$ 時 X 的讀數，並解釋。', r'Predict the reading of X when $\theta$ is increased to $90^\circ$. Explain.',
      r'讀數為零。 \quad 1\\ $\cos90^\circ=0$，Y 豎直向上拉，沒有水平分量。 \quad 1',
      r'The reading is zero. \quad 1\\ $\cos90^\circ=0$; Y pulls vertically and has no horizontal component. \quad 1', '1+1')],
   fig_zh=tab([[r'$\theta$', r'$0^\circ$', r'$20^\circ$', r'$40^\circ$', r'$60^\circ$'], ['X 的讀數 / N', sf(rd[0], 2), sf(rd[1]), '$p$', sf(rd[3], 2)]], '|c|c|c|c|c|'),
   fig_en=tab([[r'$\theta$', r'$0^\circ$', r'$20^\circ$', r'$40^\circ$', r'$60^\circ$'], ['reading of X / N', sf(rd[0], 2), sf(rd[1]), '$p$', sf(rd[3], 2)]], '|c|c|c|c|c|'), cap=False)

# ---------------- SQ resolve 5（中）滑水，角度改變 ----------------
m, T, a, d = 60, 520, 20, 430
acc = (T * cos(a) - d) / m
a2 = 35
acc2 = (T * cos(a2) - d) / m
SQ(2, R, r'一艘快艇以拖繩拉一名 %d kg 的滑水者。拖繩的張力為 %d N，與水平成 $%d^\circ$（斜向上）。水施於滑水者的水平阻力為 %d N。' % (m, T, a, d),
   r'A speedboat tows a %d kg water-skier. The tension in the tow rope is %d N at $%d^\circ$ above the horizontal. The water exerts a horizontal resistive force of %d N on the skier.' % (m, T, a, d),
   [P(1, 2, r'求張力的水平分量。', r'Find the horizontal component of the tension.',
      r'$%d\cos%d^\circ=%s$ N \quad 1A' % (T, a, sf(T * cos(a))), r'$%d\cos%d^\circ=%s$ N \quad 1A' % (T, a, sf(T * cos(a))), '1A'),
    P(2, 3, r'求滑水者的水平加速度。', r'Find the horizontal acceleration of the skier.',
      r'$a=\dfrac{%s-%d}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(T * cos(a)), d, m, sf(acc)),
      r'$a=\dfrac{%s-%d}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(T * cos(a)), d, m, sf(acc)), '1M+1A'),
    P(2, 3, r'快艇司機把拖繩升高，使它與水平成 $%d^\circ$，而張力和阻力不變。滑水者的加速度會怎樣？用計算支持你的答案。' % a2,
      r'The driver raises the tow rope so that it makes $%d^\circ$ with the horizontal, with the tension and the resistive force unchanged. What happens to the acceleration of the skier? Support your answer with a calculation.' % a2,
      r'水平分量 $=%d\cos%d^\circ=%s$ N，小於阻力 %d N。 \quad 1\\ 合力向後，滑水者減速（加速度 $=%s$ m s$^{-2}$，負號表示向後）。 \quad 1' % (T, a2, sf(T * cos(a2)), d, sf(acc2)),
      r'Horizontal component $=%d\cos%d^\circ=%s$ N, less than the resistance of %d N. \quad 1\\ The net force is backwards and the skier decelerates (acceleration $=%s$ m s$^{-2}$, the negative sign meaning backwards). \quad 1' % (T, a2, sf(T * cos(a2)), d, sf(acc2)), '1+1')])

# ---------------- SQ resolve 6（易）座標上的力 ----------------
F, a = 60, 40
SQ(1, R, r'圖 1 顯示一個 %d N 的力 $F$，與 $x$ 軸成 $%d^\circ$。' % (F, a), r'Figure 1 shows a force $F$ of %d N at $%d^\circ$ to the $x$-axis.' % (F, a),
   [P(2, 3, r'求 $F$ 在 $x$ 方向和 $y$ 方向的分量。', r'Find the components of $F$ along the $x$- and $y$-directions.',
      r'$F_x=%d\cos%d^\circ=%s$ N \quad 1A\\ $F_y=%d\sin%d^\circ=%s$ N \quad 1A' % (F, a, sf(F * cos(a)), F, a, sf(F * sin(a))),
      r'$F_x=%d\cos%d^\circ=%s$ N \quad 1A\\ $F_y=%d\sin%d^\circ=%s$ N \quad 1A' % (F, a, sf(F * cos(a)), F, a, sf(F * sin(a))), '1A+1A'),
    P(1, 2, r'用 (a) 的答案驗證兩個分量的作用效果與 $F$ 相同（即求它們的合力大小）。', r'Using your answers to (a), verify that the two components together have the same effect as $F$ (i.e. find the magnitude of their resultant).',
      r'$\sqrt{%s^2+%s^2}=%s$ N $\approx %d$ N \quad 1' % (sf(F * cos(a)), sf(F * sin(a)), sf(math.hypot(float(sf(F * cos(a))), float(sf(F * sin(a))))), F),
      r'$\sqrt{%s^2+%s^2}=%s$ N $\approx %d$ N \quad 1' % (sf(F * cos(a)), sf(F * sin(a)), sf(math.hypot(float(sf(F * cos(a))), float(sf(F * sin(a))))), F), '1'),
    P(1, 2, r'一名學生說：「兩個分量相加等於 %s N，所以分量之和大過 $F$，不合理。」指出他的錯誤。' % sf(F * cos(a) + F * sin(a)),
      r'A student says, ‘The two components add up to %s N, which is greater than $F$, so something is wrong.’ Point out his mistake.' % sf(F * cos(a) + F * sin(a)),
      r'兩個分量互相垂直，是矢量，不可把大小直接相加，要用畢氏定理。 \quad 1',
      r'The components are perpendicular vectors; their magnitudes cannot be added directly — Pythagoras’ theorem must be used. \quad 1', '1')],
   fig=vecfig(a, r'$F=%d$ N' % F))

# ---------------- SQ resolve 7（中）兩匹馬在兩岸拉駁船 ----------------
T1, b1, b2 = 800, 20, 30
T2 = T1 * sin(b1) / sin(b2)
fw = T1 * cos(b1) + T2 * cos(b2)
SQ(2, R, r'兩匹馬在運河兩岸各以一條水平繩拉一艘駁船，駁船沿運河中線以勻速前進。圖 1 為俯視圖。繩 P 的張力為 %d N，與前進方向成 $%d^\circ$；繩 Q 與前進方向成 $%d^\circ$。' % (T1, b1, b2),
   r'Two horses on opposite banks of a canal each pull a barge with a horizontal rope. The barge moves along the centre line of the canal at constant velocity. Figure 1 is a top view. Rope P has tension %d N at $%d^\circ$ to the direction of motion; rope Q makes $%d^\circ$ with the direction of motion.' % (T1, b1, b2),
   [P(2, 3, r'駁船沒有側向移動。求繩 Q 的張力。', r'The barge does not move sideways. Find the tension in rope Q.',
      r'側向分量平衡：$%d\sin%d^\circ=T_Q\sin%d^\circ$ \quad 1M\\ $T_Q=%s$ N \quad 1A' % (T1, b1, b2, sf(T2)),
      r'Sideways components balance: $%d\sin%d^\circ=T_Q\sin%d^\circ$ \quad 1M\\ $T_Q=%s$ N \quad 1A' % (T1, b1, b2, sf(T2)), '1M+1A'),
    P(2, 3, r'求兩條繩沿前進方向的合力。', r'Find the resultant force of the two ropes along the direction of motion.',
      r'$%d\cos%d^\circ+%s\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (T1, b1, sf(T2), b2, sf(fw)),
      r'$%d\cos%d^\circ+%s\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (T1, b1, sf(T2), b2, sf(fw)), '1M+1A'),
    P(1, 2, r'水施於駁船的阻力是多少？', r'What is the resistive force of the water on the barge?',
      r'勻速，阻力 $=%s$ N（向後）。 \quad 1' % sf(fw), r'Constant velocity, so the resistance $=%s$ N (backwards). \quad 1' % sf(fw), '1')],
   fig_zh=topview(b1, b2, r'P：%d N' % T1, 'Q', '駁船', motion='前進方向'), fig_en=topview(b1, b2, r'P: %d N' % T1, 'Q', 'barge', motion='motion'))

# ---------------- SQ resolve 8（中）購物手推車 ----------------
m, F, a, f = 25, 90, 30, 40
acc = (F * cos(a) - f) / m
v = 1.2
t = v / acc
SQ(2, R, r'一名顧客沿手柄方向推一輛 %d kg 的購物手推車，推力為 %d N，方向在水平下方 $%d^\circ$，如圖 1 所示。手推車由靜止開始，所受的阻力為 %d N。' % (m, F, a, f) + GZ,
   r'A shopper pushes a %d kg shopping trolley along the handle with a force of %d N at $%d^\circ$ below the horizontal, as shown in Figure 1. The trolley starts from rest and the resistive force on it is %d N. ' % (m, F, a, f) + GE,
   [P(2, 3, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
      r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (F, a, f, m, sf(acc)),
      r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (F, a, f, m, sf(acc)), '1M+1A'),
    P(2, 3, r'手推車要多久才達到 1.2 m s$^{-1}$？', r'How long does the trolley take to reach 1.2 m s$^{-1}$?',
      r'$t=\dfrac{v-u}{a}=\dfrac{1.2}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sf(acc), sf(t)),
      r'$t=\dfrac{v-u}{a}=\dfrac{1.2}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sf(acc), sf(t)), '1M+1A'),
    P(2, 3, r'求地面施於手推車的法向反作用力。', r'Find the normal reaction from the floor on the trolley.',
      r'$R=%d\times9.81+%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, F, a, sf(m * g + F * sin(a))),
      r'$R=%d\times9.81+%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, F, a, sf(m * g + F * sin(a))), '1M+1A')],
   fig_zh=pull_fig(a, '%d N' % F, blab='手推車', push=True), fig_en=pull_fig(a, '%d N' % F, blab='trolley', push=True))

# ---------------- SQ resolve 9（難）最小拉力 / 離地 ----------------
m, f, a = 30, 90, 30
Fmin = f / cos(a)
Rr = m * g - Fmin * sin(a)
a3 = 75
Fl = f / cos(a3)
SQ(3, R, r'一個 %d kg 的箱子放在粗糙水平地面上。一名學生用繩以與水平成 $%d^\circ$ 的方向拉箱子。假設箱子移動時所受的摩擦力為 %d N（不隨拉力改變）。' % (m, a, f) + GZ,
   r'A %d kg box rests on rough horizontal ground. A student pulls it with a rope at $%d^\circ$ to the horizontal. Assume that the friction on the moving box is %d N (independent of the pull). ' % (m, a, f) + GE,
   [P(2, 3, r'求令箱子以勻速移動所需的張力。', r'Find the tension needed to move the box at constant velocity.',
      r'$T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, f, sf(Fmin)), r'$T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, f, sf(Fmin)), '1M+1A'),
    P(2, 3, r'求此時地面施於箱子的法向反作用力。', r'Find the normal reaction from the ground on the box in this case.',
      r'$R=%d\times9.81-%s\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, sf(Fmin), a, sf(Rr)),
      r'$R=%d\times9.81-%s\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, sf(Fmin), a, sf(Rr)), '1M+1A'),
    P(2, 3, r'該學生改為以與水平成 $%d^\circ$ 的方向拉，仍要令箱子以勻速移動。以計算說明為何這樣做不可行。' % a3,
      r'The student now pulls at $%d^\circ$ to the horizontal, still trying to move the box at constant velocity. Show by calculation why this is not possible.' % a3,
      r'所需張力 $T=\dfrac{%d}{\cos%d^\circ}=%s$ N，豎直分量 $=%s\sin%d^\circ=%s$ N \quad 1\\ 大於箱子的重量 %s N，箱子會被提離地面（不會沿地面滑動）。 \quad 1' % (f, a3, sf(Fl), sf(Fl), a3, sf(Fl * sin(a3)), sf(m * g)),
      r'Tension needed $T=\dfrac{%d}{\cos%d^\circ}=%s$ N, vertical component $=%s\sin%d^\circ=%s$ N \quad 1\\ This exceeds the weight %s N, so the box would be lifted off the ground (it would not slide along it). \quad 1' % (f, a3, sf(Fl), sf(Fl), a3, sf(Fl * sin(a3)), sf(m * g)), '1+1')])

# ---------------- SQ resolve 10（難）雪橇由靜止加速 ----------------
m, a, f, v, t = 40, 30, 50, 3.0, 5.0
acc = v / t
T = (m * acc + f) / cos(a)
SQ(3, R, r'一名家長用繩拉着坐有小童的雪橇在水平雪地上由靜止開始前進。雪橇連小童的總質量為 %d kg，繩與水平成 $%d^\circ$。雪橇所受的摩擦力為 %d N。雪橇在 5.0 s 內由靜止加速至 3.0 m s$^{-1}$（勻加速）。' % (m, a, f),
   r'A parent pulls a sledge carrying a child from rest across level snow with a rope. The total mass of the sledge and the child is %d kg and the rope makes $%d^\circ$ with the horizontal. The friction on the sledge is %d N. The sledge accelerates uniformly from rest to 3.0 m s$^{-1}$ in 5.0 s.' % (m, a, f),
   [P(1, 2, r'求雪橇的加速度。', r'Find the acceleration of the sledge.',
      r'$a=\dfrac{3.0}{5.0}=%s$ m s$^{-2}$ \quad 1A' % sf(acc, 2), r'$a=\dfrac{3.0}{5.0}=%s$ m s$^{-2}$ \quad 1A' % sf(acc, 2), '1A'),
    P(3, 4, r'求繩的張力。', r'Find the tension in the rope.',
      r'$T\cos%d^\circ-%d=%d\times%s$ \quad 1M+1M\\ $T=%s$ N \quad 1A' % (a, f, m, sf(acc, 2), sf(T)),
      r'$T\cos%d^\circ-%d=%d\times%s$ \quad 1M+1M\\ $T=%s$ N \quad 1A' % (a, f, m, sf(acc, 2), sf(T)), '1M+1M+1A'),
    P(2, 3, r'5.0 s 後，家長調整拉力使雪橇以勻速前進（繩的方向不變）。新的張力是多少？', r'After 5.0 s, the parent adjusts the pull so that the sledge moves at constant velocity (same rope direction). What is the new tension?',
      r'$T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, f, sf(f / cos(a))), r'$T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, f, sf(f / cos(a))), '1M+1A')])

def dog_fig(a):
    hx, hy = 0.8, 1.15
    cy = 0.32
    cx = hx + (hy - cy) / tan(a)
    s = PIC + ground(-0.6, cx + 1.6)
    s += r'\draw[thick] (0,0) -- (0.25,0.9) -- (0.5,0) (0.25,0.9) -- (0.25,1.7) (0.25,1.45) -- (%.2f,%.2f);' % (hx, hy)
    s += r'\draw[thick] (0.25,1.88) circle (0.18);'
    s += r'\filldraw[fill=gray!30,draw=black,thick] (%.3f,0.28) ellipse (0.5 and 0.2);' % (cx + 0.45)
    s += r'\draw[thick] (%.3f,0.12) -- (%.3f,0) (%.3f,0.12) -- (%.3f,0);' % (cx + 0.15, cx + 0.1, cx + 0.75, cx + 0.8)
    s += r'\filldraw[fill=gray!30,draw=black,thick] (%.3f,0.5) circle (0.15);' % (cx + 1.0)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (hx, hy, cx, cy)
    s += r'\draw[densely dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (hx, hy, cx + 0.6, hy)
    s += arc(hx, hy, -a, 0, 0.6, r'$%d^\circ$' % a, 0.9)
    return s + END


# ---------------- SQ resolve 11（易）狗帶 ----------------
T, a = 30, 40
SQ(1, R, r'一隻小狗向前衝，把狗帶拉緊。狗帶的張力為 %d N，與水平成 $%d^\circ$，如圖 1 所示（狗帶施於主人手上的力沿狗帶指向小狗）。' % (T, a),
   r'A puppy dashes forward and pulls its lead taut. The tension in the lead is %d N at $%d^\circ$ to the horizontal, as shown in Figure 1 (the force of the lead on the owner’s hand points along the lead towards the puppy).' % (T, a),
   [P(2, 3, r'求狗帶施於主人的手的力的水平分量和豎直分量。', r'Find the horizontal and vertical components of the force exerted by the lead on the owner’s hand.',
      r'水平：$%d\cos%d^\circ=%s$ N \quad 1A\\ 豎直：$%d\sin%d^\circ=%s$ N（向下） \quad 1A' % (T, a, sf(T * cos(a)), T, a, sf(T * sin(a))),
      r'Horizontal: $%d\cos%d^\circ=%s$ N \quad 1A\\ Vertical: $%d\sin%d^\circ=%s$ N (downwards) \quad 1A' % (T, a, sf(T * cos(a)), T, a, sf(T * sin(a))), '1A+1A'),
    P(1, 2, r'哪一個分量會把主人向前拉？', r'Which component tends to pull the owner forwards?',
      r'水平分量。 \quad 1', r'The horizontal component. \quad 1', '1')],
   fig=dog_fig(a))

# ---------------- SQ resolve 12（難）兩條繩拉陷入泥中的汽車 ----------------
T1, T2, b1, b2 = 1500, 1200, 20, 35
fwd = T1 * cos(b1) + T2 * cos(b2)
side = T1 * sin(b1) - T2 * sin(b2)
b2n = deg(math.asin(T1 * sin(b1) / T2))
SQ(3, R, r'兩部吉普車各以一條水平繩把一部陷入泥中的汽車向前拉。圖 1 為俯視圖：繩 P 的張力為 %d N，在前進方向左邊 $%d^\circ$；繩 Q 的張力為 %d N，在前進方向右邊 $%d^\circ$。' % (T1, b1, T2, b2),
   r'Two jeeps each pull a car stuck in mud forwards with a horizontal rope. Figure 1 is a top view: rope P has tension %d N at $%d^\circ$ to the left of the forward direction; rope Q has tension %d N at $%d^\circ$ to the right of the forward direction.' % (T1, b1, T2, b2),
   [P(2, 3, r'求兩個拉力沿前進方向的分量之和。', r'Find the sum of the components of the two pulls along the forward direction.',
      r'$%d\cos%d^\circ+%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (T1, b1, T2, b2, sf(fwd)),
      r'$%d\cos%d^\circ+%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (T1, b1, T2, b2, sf(fwd)), '1M+1A'),
    P(2, 3, r'求兩個拉力垂直於前進方向的合力，並說明它指向哪一邊。', r'Find the resultant of the two pulls perpendicular to the forward direction and state which side it points to.',
      r'$%d\sin%d^\circ-%d\sin%d^\circ=%s-%s$ \quad 1M\\ $=%s$ N，指向右邊（Q 的一邊） \quad 1A' % (T1, b1, T2, b2, sf(T1 * sin(b1)), sf(T2 * sin(b2)), sf(-side)),
      r'$%d\sin%d^\circ-%d\sin%d^\circ=%s-%s$ \quad 1M\\ $=%s$ N towards the right (the side of Q) \quad 1A' % (T1, b1, T2, b2, sf(T1 * sin(b1)), sf(T2 * sin(b2)), sf(-side)), '1M+1A'),
    P(2, 3, r'保持兩條繩的張力不變，Q 的司機想令汽車筆直向前移動。繩 Q 與前進方向所成的角應是多少？', r'Keeping both tensions unchanged, the driver of Q wants the car to move straight forwards. What angle should rope Q make with the forward direction?',
      r'$%d\sin\theta=%d\sin%d^\circ$ \quad 1M\\ $\theta=%s$ \quad 1A' % (T2, T1, b1, dg(b2n)),
      r'$%d\sin\theta=%d\sin%d^\circ$ \quad 1M\\ $\theta=%s$ \quad 1A' % (T2, T1, b1, dg(b2n)), '1M+1A')],
   fig_zh=topview(b1, b2, r'P：%d N' % T1, r'Q：%d N' % T2, '汽車', motion='前進方向'), fig_en=topview(b1, b2, r'P: %d N' % T1, r'Q: %d N' % T2, 'car', motion='forwards'))

# ---------------- SQ resolve 13（中）人力車，運動學 ----------------
m, F, a, f, t = 200, 300, 15, 230, 6.0
acc = (F * cos(a) - f) / m
SQ(2, R, r'一名車伕拉着一輛人力車由靜止開始沿水平路面前進。他施於車把的力為 %d N，方向在水平上方 $%d^\circ$。人力車連乘客的總質量為 %d kg，所受的阻力為 %d N。' % (F, a, m, f),
   r'A puller pulls a rickshaw from rest along a level road. He exerts a force of %d N on the shafts at $%d^\circ$ above the horizontal. The total mass of the rickshaw and passenger is %d kg and the resistive force is %d N.' % (F, a, m, f),
   [P(2, 3, r'求人力車的加速度。', r'Find the acceleration of the rickshaw.',
      r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (F, a, f, m, sf(acc)),
      r'$a=\dfrac{%d\cos%d^\circ-%d}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (F, a, f, m, sf(acc)), '1M+1A'),
    P(2, 3, r'求人力車在首 6.0 s 內移動的距離。', r'Find the distance travelled by the rickshaw in the first 6.0 s.',
      r'$s=\frac12at^2=\frac12(%s)(6.0)^2$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(acc), sf(0.5 * acc * t * t)),
      r'$s=\frac12at^2=\frac12(%s)(6.0)^2$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(acc), sf(0.5 * acc * t * t)), '1M+1A'),
    P(1, 2, r'車伕拉的力有一部分「浪費」了，不能令人力車加速。是哪一部分？', r'Part of the puller’s force is ‘wasted’ and does not accelerate the rickshaw. Which part is it?',
      r'豎直分量（$%d\sin%d^\circ=%s$ N）。 \quad 1' % (F, a, sf(F * sin(a))), r'The vertical component ($%d\sin%d^\circ=%s$ N). \quad 1' % (F, a, sf(F * sin(a))), '1')])

# ---------------- SQ resolve 14（易）推掃把 ----------------
F, a, m = 25, 45, 0.80
SQ(1, R, r'一名清潔工人沿掃把柄的方向用 %d N 的力把一把 0.80 kg 的推掃推過地面，掃把柄與地面成 $%d^\circ$。' % (F, a) + GZ,
   r'A cleaner pushes a 0.80 kg push broom across the floor with a force of %d N along the handle. The handle makes $%d^\circ$ with the floor. ' % (F, a) + GE,
   [P(2, 3, r'求推力的水平分量和豎直分量。', r'Find the horizontal and vertical components of the push.',
      r'水平分量 $=%d\cos%d^\circ=%s$ N \quad 1A\\ 豎直分量 $=%d\sin%d^\circ=%s$ N（向下） \quad 1A' % (F, a, sf(F * cos(a)), F, a, sf(F * sin(a))),
      r'Horizontal component $=%d\cos%d^\circ=%s$ N \quad 1A\\ Vertical component $=%d\sin%d^\circ=%s$ N (downwards) \quad 1A' % (F, a, sf(F * cos(a)), F, a, sf(F * sin(a))), '1A+1A'),
    P(2, 3, r'求地面施於推掃的法向反作用力。', r'Find the normal reaction from the floor on the broom.',
      r'$R=0.80\times9.81+%s$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(F * sin(a)), sf(m * g + F * sin(a))),
      r'$R=0.80\times9.81+%s$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(F * sin(a)), sf(m * g + F * sin(a))), '1M+1A')],
   fig_zh=pull_fig(a, '%d N' % F, blab='推掃', push=True), fig_en=pull_fig(a, '%d N' % F, blab='broom', push=True))

# ---------------- SQ resolve 15（中）角度與所需張力（表） ----------------
f = 60
th = [0, 20, 40, 60]
Tn = [f / cos(x) for x in th]
SQ(2, R, r'一名學生用繩拉一個箱子，使它沿水平地面以勻速移動。假設箱子所受的摩擦力保持為 %d N。他用不同的角度 $\theta$（繩與水平所成的角）重複實驗，下表列出所需的張力 $T$。' % f,
   r'A student pulls a box with a rope so that it moves at constant velocity along level ground. Assume the friction on the box stays at %d N. He repeats the experiment with different angles $\theta$ (between the rope and the horizontal); the table lists the tension $T$ needed.' % f,
   [P(2, 3, r'求表中的 $T_1$ 和 $T_2$。', r'Find $T_1$ and $T_2$ in the table.',
      r'$T\cos\theta=%d$ \quad 1M\\ $T_1=%s$ N，$T_2=%s$ N \quad 1A' % (f, sf(Tn[2]), sf(Tn[3], 3)),
      r'$T\cos\theta=%d$ \quad 1M\\ $T_1=%s$ N, $T_2=%s$ N \quad 1A' % (f, sf(Tn[2]), sf(Tn[3], 3)), '1M+1A'),
    P(2, 3, r'描述 $T$ 隨 $\theta$ 的變化，並解釋原因。', r'Describe how $T$ varies with $\theta$ and explain why.',
      r'$\theta$ 越大，$T$ 越大。 \quad 1\\ 只有水平分量 $T\cos\theta$ 平衡摩擦力；$\theta$ 增加時 $\cos\theta$ 減少，所以 $T$ 要增加。 \quad 1',
      r'The larger $\theta$, the larger $T$. \quad 1\\ Only the horizontal component $T\cos\theta$ balances the friction; as $\theta$ increases $\cos\theta$ decreases, so $T$ must increase. \quad 1', '1+1'),
    P(1, 2, r'實際上，$\theta$ 增加時摩擦力會減少。為甚麼？', r'In practice, the friction decreases as $\theta$ increases. Why?',
      r'$T$ 的豎直分量增加，法向反作用力減少，所以摩擦力減少。 \quad 1',
      r'The vertical component of $T$ increases, so the normal reaction decreases and hence the friction decreases. \quad 1', '1')],
   fig_zh=tab([[r'$\theta$', r'$0^\circ$', r'$20^\circ$', r'$40^\circ$', r'$60^\circ$'], [r'$T$ / N', sf(Tn[0], 2), sf(Tn[1]), '$T_1$', '$T_2$']], '|c|c|c|c|c|'),
   fig_en=tab([[r'$\theta$', r'$0^\circ$', r'$20^\circ$', r'$40^\circ$', r'$60^\circ$'], [r'$T$ / N', sf(Tn[0], 2), sf(Tn[1]), '$T_1$', '$T_2$']], '|c|c|c|c|c|'), cap=False)

# ---------------- SQ resolve 16（難）帆船 ----------------
Fs, a = 1200, 70
fwd, sd = Fs * cos(a), Fs * sin(a)
m, f = 450, 300
acc = (fwd - f) / m
SQ(3, R, r'圖 1 為一艘帆船的俯視圖。風施於帆的力為 %d N（水平），方向與帆船的前進方向成 $%d^\circ$。' % (Fs, a),
   r'Figure 1 is a top view of a sailing boat. The wind exerts a horizontal force of %d N on the sail, at $%d^\circ$ to the direction of motion of the boat.' % (Fs, a),
   [P(2, 3, r'求這個力沿前進方向的分量和垂直於前進方向的分量。', r'Find the components of this force along and perpendicular to the direction of motion.',
      r'沿前進方向：$%d\cos%d^\circ=%s$ N \quad 1A\\ 垂直方向：$%d\sin%d^\circ=%s$ N \quad 1A' % (Fs, a, sf(fwd), Fs, a, sf(sd)),
      r'Along the motion: $%d\cos%d^\circ=%s$ N \quad 1A\\ Perpendicular: $%d\sin%d^\circ=%s$ N \quad 1A' % (Fs, a, sf(fwd), Fs, a, sf(sd)), '1A+1A'),
    P(2, 3, r'帆船連船員的總質量為 %d kg，水施於船沿前進方向的阻力為 %d N。求帆船的加速度。' % (m, f), r'The total mass of the boat and crew is %d kg and the resistance of the water along the direction of motion is %d N. Find the acceleration of the boat.' % (m, f),
      r'$a=\dfrac{%s-%d}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(fwd), f, m, sf(acc)),
      r'$a=\dfrac{%s-%d}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(fwd), f, m, sf(acc)), '1M+1A'),
    P(2, 3, r'帆船沒有向側面加速。船底的龍骨施於船的側向力是多少？解釋為甚麼帆船需要龍骨。', r'The boat does not accelerate sideways. What is the sideways force exerted on the boat by its keel? Explain why the boat needs a keel.',
      r'側向力 $=%s$ N（與垂直分量方向相反） \quad 1\\ 沒有龍骨，垂直分量會令船向側面加速（漂向一邊）。 \quad 1' % sf(sd),
      r'Sideways force $=%s$ N (opposite to the perpendicular component) \quad 1\\ Without a keel the perpendicular component would accelerate the boat sideways (it would drift). \quad 1' % sf(sd), '1+1')],
   fig_zh=sail_fig(a, '%d N' % Fs, 'zh'), fig_en=sail_fig(a, '%d N' % Fs, 'en'))

# ---------------- SQ resolve 17（中）滑雪拖索 ----------------
m, a, f = 65, 25, 120
T = f / cos(a)
Rn = m * g - T * sin(a)
SQ(2, R, r'在平坦的雪地上，一條拖索拉着一名 %d kg 的滑雪者以勻速前進。拖索與水平成 $%d^\circ$（斜向上），雪地施於滑雪者的摩擦力為 %d N。' % (m, a, f) + GZ,
   r'On level snow, a tow rope pulls a %d kg skier at constant velocity. The rope makes $%d^\circ$ above the horizontal and the friction from the snow on the skier is %d N. ' % (m, a, f) + GE,
   [P(2, 3, r'求拖索的張力。', r'Find the tension in the tow rope.',
      r'$T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, f, sf(T)), r'$T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, f, sf(T)), '1M+1A'),
    P(2, 3, r'求雪地施於滑雪者的法向反作用力。', r'Find the normal reaction from the snow on the skier.',
      r'$R=%d\times9.81-%s\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, sf(T), a, sf(Rn)),
      r'$R=%d\times9.81-%s\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, sf(T), a, sf(Rn)), '1M+1A'),
    P(1, 2, r'滑雪者所受的合力是多少？', r'What is the net force on the skier?',
      r'零（勻速）。 \quad 1', r'Zero (constant velocity). \quad 1', '1')])

# ---------------- SQ resolve 18（易）方格紙上的力 ----------------
nx, ny = 4, 3
SQ(1, R, r'圖 1 的方格紙上畫了一個力 $F$，每格的邊長代表 2 N。', r'In Figure 1, a force $F$ is drawn on square grid paper; the side of each square represents 2 N.',
   [P(2, 3, r'寫出 $F$ 的水平分量和豎直分量。', r'Write down the horizontal and vertical components of $F$.',
      r'水平分量 $=4\times2=8$ N \quad 1\\ 豎直分量 $=3\times2=6$ N \quad 1', r'Horizontal component $=4\times2=8$ N \quad 1\\ Vertical component $=3\times2=6$ N \quad 1', '1+1'),
    P(2, 3, r'求 $F$ 的大小及它與水平所成的角。', r'Find the magnitude of $F$ and the angle it makes with the horizontal.',
      r'$F=\sqrt{8^2+6^2}=10$ N \quad 1A\\ $\theta=\tan^{-1}\dfrac{6}{8}=%s$ \quad 1A' % (dg(deg(math.atan(0.75)))),
      r'$F=\sqrt{8^2+6^2}=10$ N \quad 1A\\ $\theta=\tan^{-1}\dfrac{6}{8}=%s$ \quad 1A' % (dg(deg(math.atan(0.75)))), '1A+1A')],
   fig=grid_vec(nx, ny))

# ---------------- SQ resolve 19（難）玩具車：改變角度 ----------------
m, T, a, t0 = 1.5, 2.5, 25, 1.5
acc = T * cos(a) / m
v2 = acc * t0
a_new = 55
acc_n = T * cos(a_new) / m
t_n = v2 / acc_n
SQ(3, R, r'一輛 1.5 kg 的玩具車放在光滑水平地面上。一名學生用一條繩以 2.5 N 的張力拉它，繩與水平成 $%d^\circ$，玩具車由靜止開始移動。' % a,
   r'A 1.5 kg toy car rests on a smooth horizontal floor. A student pulls it with a string with a tension of 2.5 N at $%d^\circ$ to the horizontal, and the car starts from rest.' % a,
   [P(2, 3, r'求玩具車的加速度。', r'Find the acceleration of the toy car.',
      r'$a=\dfrac{2.5\cos%d^\circ}{1.5}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (a, sf(acc)),
      r'$a=\dfrac{2.5\cos%d^\circ}{1.5}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (a, sf(acc)), '1M+1A'),
    P(1, 2, r'求玩具車在 1.5 s 時的速率。', r'Find the speed of the toy car at 1.5 s.',
      r'$v=at=%s\times1.5=%s$ m s$^{-1}$ \quad 1A' % (sf(acc), sf(v2)), r'$v=at=%s\times1.5=%s$ m s$^{-1}$ \quad 1A' % (sf(acc), sf(v2)), '1A'),
    P(3, 4, r'另一名學生想以同樣大小的張力，但用與水平成 $%d^\circ$ 的繩，令玩具車達到同樣的速率。他說只要把拉的時間加倍便可以。評論他的說法。' % a_new,
      r'Another student wants to use a string at $%d^\circ$ to the horizontal with the same tension. He claims the car will reach the same speed if he simply pulls for twice as long. Comment on his claim.' % a_new,
      r'新加速度 $=\dfrac{2.5\cos%d^\circ}{1.5}=%s$ m s$^{-2}$ \quad 1M\\ 是原本的 $\dfrac{\cos%d^\circ}{\cos%d^\circ}=%s$ 倍 \quad 1\\ 所以要用 $\dfrac{%s}{%s}=%s$ s，約為原本的 %s 倍，不是 2 倍；他的說法不正確。 \quad 1' % (a_new, sf(acc_n), a_new, a, sf(cos(a_new) / cos(a)), sf(v2), sf(acc_n), sf(t_n), sf(t_n / t0, 2)),
      r'New acceleration $=\dfrac{2.5\cos%d^\circ}{1.5}=%s$ m s$^{-2}$ \quad 1M\\ which is $\dfrac{\cos%d^\circ}{\cos%d^\circ}=%s$ times the original \quad 1\\ so the time needed is $\dfrac{%s}{%s}=%s$ s, about %s times (not 2 times) the original; his claim is incorrect. \quad 1' % (a_new, sf(acc_n), a_new, a, sf(cos(a_new) / cos(a)), sf(v2), sf(acc_n), sf(t_n), sf(t_n / t0, 2)), '1M+1+1')])

# ---------------- SQ resolve 20（難）由數據記錄器求摩擦力 ----------------
m, F, a, acc = 12, 60, 35, 1.5
f = F * cos(a) - m * acc
Rn = m * g - F * sin(a)
SQ(3, R, r'一個 %d kg 的箱子放在粗糙水平地面上，一條繩以 %d N 的張力、與水平成 $%d^\circ$ 的方向拉它，如圖 1 所示。數據記錄器量得箱子的加速度為 1.5 m s$^{-2}$。' % (m, F, a) + GZ,
   r'A %d kg box on rough horizontal ground is pulled by a rope with a tension of %d N at $%d^\circ$ to the horizontal, as shown in Figure 1. A data logger shows that the acceleration of the box is 1.5 m s$^{-2}$. ' % (m, F, a) + GE,
   [P(1, 2, r'求箱子所受的合力。', r'Find the net force on the box.',
      r'$F_{\text{net}}=ma=%d\times1.5=%s$ N \quad 1A' % (m, sf(m * acc, 2)), r'$F_{\text{net}}=ma=%d\times1.5=%s$ N \quad 1A' % (m, sf(m * acc, 2)), '1A'),
    P(2, 3, r'求箱子所受的摩擦力。', r'Find the friction on the box.',
      r'$%d\cos%d^\circ-f=%s$ \quad 1M\\ $f=%s$ N \quad 1A' % (F, a, sf(m * acc, 2), sf(f)),
      r'$%d\cos%d^\circ-f=%s$ \quad 1M\\ $f=%s$ N \quad 1A' % (F, a, sf(m * acc, 2), sf(f)), '1M+1A'),
    P(2, 3, r'求地面施於箱子的法向反作用力。', r'Find the normal reaction from the ground on the box.',
      r'$R=%d\times9.81-%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, F, a, sf(Rn)),
      r'$R=%d\times9.81-%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (m, F, a, sf(Rn)), '1M+1A'),
    P(1, 2, r'繩突然斷了。斷後一刻，箱子的加速度方向是怎樣的？', r'The rope suddenly breaks. Just after it breaks, what is the direction of the acceleration of the box?',
      r'與運動方向相反（箱子只受摩擦力，減速）。 \quad 1', r'Opposite to the direction of motion (only friction acts, so the box decelerates). \quad 1', '1')],
   fig_zh=pull_fig(a, '%d N' % F, blab='%d kg' % m, motion='運動方向'), fig_en=pull_fig(a, '%d N' % F, blab='%d kg' % m, motion='motion'))


# ---------------- SQ equil 1（易）花盆對稱吊着 ----------------
m, a = 4.0, 50
W = m * g
T = W / 2 / sin(a)
SQ(1, E, r'一個 4.0 kg 的吊盆以兩條相同的繩對稱地掛在橫樑下，兩條繩各與水平成 $%d^\circ$，如圖 1 所示。' % a + GZ,
   r'A 4.0 kg hanging flower pot is held symmetrically below a beam by two identical strings, each at $%d^\circ$ to the horizontal, as shown in Figure 1. ' % a + GE,
   [P(1, 2, r'求吊盆的重量。', r'Find the weight of the pot.', r'$W=4.0\times9.81=%s$ N \quad 1A' % sf(W), r'$W=4.0\times9.81=%s$ N \quad 1A' % sf(W), '1A'),
    P(2, 3, r'求每條繩的張力。', r'Find the tension in each string.',
      r'$2T\sin%d^\circ=%s$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(W), sf(T)), r'$2T\sin%d^\circ=%s$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(W), sf(T)), '1M+1A'),
    P(1, 2, r'兩條繩張力的水平分量有甚麼關係？', r'How are the horizontal components of the two tensions related?',
      r'大小相等、方向相反（互相抵消）。 \quad 1', r'Equal in magnitude and opposite in direction (they cancel). \quad 1', '1')],
   fig_zh=hang2(a, a, '$T$', '$T$', '4.0 kg'), fig_en=hang2(a, a, '$T$', '$T$', '4.0 kg'))

# ---------------- SQ equil 2（易）擺錘被水平力拉開 ----------------
W, a = 5.0, 25
SQ(1, E, r'一個重 5.0 N 的擺錘以輕繩吊着。一個水平力 $F$ 把擺錘拉開，擺錘靜止時繩與豎直成 $%d^\circ$，如圖 1 所示。' % a,
   r'A pendulum bob of weight 5.0 N hangs from a light string. A horizontal force $F$ pulls the bob aside, and at rest the string makes $%d^\circ$ with the vertical, as shown in Figure 1.' % a,
   [P(1, 2, r'在圖上，擺錘受哪三個力作用？', r'Name the three forces acting on the bob.',
      r'重量、繩的張力、水平力 $F$。 \quad 1', r'Weight, tension in the string and the horizontal force $F$. \quad 1', '1'),
    P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
      r'$T\cos%d^\circ=5.0$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(W / cos(a))), r'$T\cos%d^\circ=5.0$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(W / cos(a))), '1M+1A'),
    P(2, 3, r'求 $F$。', r'Find $F$.',
      r'$F=T\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, sf(W * tan(a))), r'$F=T\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, sf(W * tan(a))), '1M+1A')],
   fig=pend(a, '$F$', '5.0 N'))

# ---------------- SQ equil 3（中）燈籠：水平繩 + 斜繩 ----------------
W, a = 18, 55
T1 = W / sin(a); Th = W / tan(a)
a2 = 40
SQ(2, E, r'一個重 %d N 的燈籠以兩條繩掛着：繩 X 水平連到牆上，繩 Y 與\textbf{水平}成 $%d^\circ$ 連到天花板，如圖 1 所示。' % (W, a),
   r'A lantern of weight %d N is held by two strings: string X is horizontal and tied to a wall, string Y makes $%d^\circ$ with the \textbf{horizontal} and is tied to the ceiling, as shown in Figure 1.' % (W, a),
   [P(2, 3, r'求繩 Y 的張力。', r'Find the tension in string Y.',
      r'$T_Y\sin%d^\circ=%d$ \quad 1M\\ $T_Y=%s$ N \quad 1A' % (a, W, sf(T1)), r'$T_Y\sin%d^\circ=%d$ \quad 1M\\ $T_Y=%s$ N \quad 1A' % (a, W, sf(T1)), '1M+1A'),
    P(2, 3, r'求繩 X 的張力。', r'Find the tension in string X.',
      r'$T_X=T_Y\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, sf(Th)), r'$T_X=T_Y\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, sf(Th)), '1M+1A'),
    P(2, 3, r'把燈籠掛低一點，使 Y 與水平成 $%d^\circ$（X 仍然水平）。兩條繩的張力會怎樣改變？用計算支持你的答案。' % a2,
      r'The lantern is re-hung so that Y makes $%d^\circ$ with the horizontal (X still horizontal). How do the tensions in the two strings change? Support your answer with a calculation.' % a2,
      r'$T_Y=\dfrac{%d}{\sin%d^\circ}=%s$ N，$T_X=\dfrac{%d}{\tan%d^\circ}=%s$ N \quad 1\\ 兩條繩的張力都增加。 \quad 1' % (W, a2, sf(W / sin(a2)), W, a2, sf(W / tan(a2))),
      r'$T_Y=\dfrac{%d}{\sin%d^\circ}=%s$ N, $T_X=\dfrac{%d}{\tan%d^\circ}=%s$ N \quad 1\\ Both tensions increase. \quad 1' % (W, a2, sf(W / sin(a2)), W, a2, sf(W / tan(a2))), '1+1')],
   fig_zh=wallhang(a, 'h', 'X', 'Y', '%d N' % W), fig_en=wallhang(a, 'h', 'X', 'Y', '%d N' % W))

# ---------------- SQ equil 4（中）氫氣球 ----------------
U, a = 2.4, 28
T = U / cos(a); Fw = U * tan(a)
SQ(2, E, r'一個氫氣球以一條繩繫在地面上。氣球所受向上的力（浮力減去重量）為 2.4 N。水平的風吹向氣球，氣球靜止時繩與豎直成 $%d^\circ$，如圖 1 所示。' % a,
   r'A helium balloon is tied to the ground by a string. The net upward force on the balloon (upthrust minus weight) is 2.4 N. A horizontal wind blows on the balloon; at rest the string makes $%d^\circ$ with the vertical, as shown in Figure 1.' % a,
   [P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
      r'$T\cos%d^\circ=2.4$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(T)), r'$T\cos%d^\circ=2.4$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(T)), '1M+1A'),
    P(2, 3, r'求風施於氣球的水平力。', r'Find the horizontal force of the wind on the balloon.',
      r'$F=T\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, sf(Fw)), r'$F=T\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, sf(Fw)), '1M+1A'),
    P(2, 3, r'風力增強（向上的力不變），繩與豎直所成的角會怎樣改變？解釋你的答案。', r'The wind becomes stronger (the upward force unchanged). How does the angle between the string and the vertical change? Explain.',
      r'角度增加。 \quad 1\\ $\tan\theta=\dfrac{F}{2.4}$，$F$ 增加則 $\tan\theta$ 增加。 \quad 1',
      r'The angle increases. \quad 1\\ $\tan\theta=\dfrac{F}{2.4}$; as $F$ increases, $\tan\theta$ increases. \quad 1', '1+1')],
   fig_zh=balloon_fig(a, 'zh'), fig_en=balloon_fig(a, 'en'))

# ---------------- SQ equil 5（中）攀石者靠牆 ----------------
m, a = 60, 25
W = m * g
SQ(2, E, r'一名 %d kg 的攀石者雙腳撐着光滑的豎直石壁，靠一條繩吊着而靜止。繩與豎直成 $%d^\circ$。把攀石者當作一個質點，他受三個力作用：重量、繩的張力和石壁施於他的水平推力。' % (m, a) + GZ,
   r'A %d kg climber rests with his feet against a smooth vertical rock face, supported by a rope that makes $%d^\circ$ with the vertical. Treat the climber as a particle acted on by three forces: his weight, the tension in the rope and the horizontal push from the rock face. ' % (m, a) + GE,
   [P(2, 3, r'畫出這三個力首尾相接所組成的閉合三角形（不用按比例），並標示三個力。', r'Sketch the closed triangle formed by the three forces drawn tip to tail (not to scale) and label the forces.',
      r'三角形由豎直向下的重量、水平的推力和沿繩方向的張力組成 \quad 1\\ 箭咀首尾相接，閉合 \quad 1',
      r'Triangle formed by the vertical weight, the horizontal push and the tension along the rope \quad 1\\ Arrows tip to tail, closed \quad 1', '1+1'),
    P(2, 3, r'求繩的張力。', r'Find the tension in the rope.',
      r'$T\cos%d^\circ=%d\times9.81$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, m, sf(W / cos(a))), r'$T\cos%d^\circ=%d\times9.81$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, m, sf(W / cos(a))), '1M+1A'),
    P(2, 3, r'求石壁施於攀石者的水平推力。', r'Find the horizontal push from the rock face on the climber.',
      r'$N=T\sin%d^\circ=W\tan%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, a, sf(W * tan(a))), r'$N=T\sin%d^\circ=W\tan%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, a, sf(W * tan(a))), '1M+1A')])

# ---------------- SQ equil 6（中）力板實驗 ----------------
FA, FB, aA, aB = 4.0, 5.0, 90, 0
SQ(2, E, r'一名學生用三個彈簧秤 A、B、C 拉一個小環，使小環在水平桌面上靜止（俯視）。他在紙上記錄三條繩的方向及彈簧秤的讀數，結果如下表（角度由正東逆時針量度）。',
   r'A student uses three spring balances A, B and C to pull a small ring so that it stays at rest on a horizontal table (top view). He records the directions of the three strings and the readings on a sheet of paper, as shown in the table (angles measured anticlockwise from due east).',
   [P(2, 3, r'描述他怎樣在紙上記錄每個力的方向。', r'Describe how he records the direction of each force on the paper.',
      r'在每條繩下面的紙上點兩點（或沿繩畫線）， \quad 1\\ 移去彈簧秤後用直尺連起兩點，得出力的作用線。 \quad 1',
      r'Mark two points under each string on the paper (or draw along the string), \quad 1\\ then remove the balances and join the points with a ruler to give the line of action. \quad 1', '1+1'),
    P(3, 4, r'用分量法驗證 C 的讀數與表中數據一致，並求 C 的方向。', r'Using components, verify that the reading of C agrees with the data and find the direction of C.',
      r'A 與 B 的合力：東 5.0 N、北 4.0 N \quad 1M\\ C $=\sqrt{5.0^2+4.0^2}=%s$ N，與表中 6.4 N 一致 \quad 1A\\ 方向：與 A、B 的合力相反，即由正東逆時針 $%s$（西偏南 $%s$） \quad 1A' % (sf(math.hypot(4, 5), 2), dg(180 + deg(math.atan(0.8))), dg(deg(math.atan(0.8)))),
      r'Resultant of A and B: 5.0 N east, 4.0 N north \quad 1M\\ C $=\sqrt{5.0^2+4.0^2}=%s$ N, agreeing with 6.4 N in the table \quad 1A\\ Direction: opposite to the resultant of A and B, i.e. $%s$ anticlockwise from east ($%s$ south of west) \quad 1A' % (sf(math.hypot(4, 5), 2), dg(180 + deg(math.atan(0.8))), dg(deg(math.atan(0.8)))), '1M+1A+1A'),
    P(1, 2, r'寫出一個可能令結果出現誤差的原因。', r'State one possible source of error in the results.',
      r'彈簧秤與桌面有摩擦／讀數有誤差／繩的方向記錄不準確（任何一項） \quad 1',
      r'Friction between the balances and the table / reading errors / inaccurate recording of string directions (any one) \quad 1', '1')],
   fig_zh=tab([[r'\textbf{彈簧秤}', r'\textbf{讀數 / N}', r'\textbf{方向}'], ['A', '4.0', r'$90^\circ$（正北）'], ['B', '5.0', r'$0^\circ$（正東）'], ['C', '6.4', '？']], '|c|c|c|'),
   fig_en=tab([[r'\textbf{Balance}', r'\textbf{Reading / N}', r'\textbf{Direction}'], ['A', '4.0', r'$90^\circ$ (north)'], ['B', '5.0', r'$0^\circ$ (east)'], ['C', '6.4', '?']], '|c|c|c|'), cap=False)

# ---------------- SQ equil 7（中）交通燈（不對稱） ----------------
W, b1, b2 = 300, 25, 40
T1, T2 = two(W, b1, b2)
SQ(2, E, r'一盞重 %d N 的交通燈以兩條鋼纜 P 和 Q 吊着而靜止。P 與水平成 $%d^\circ$，Q 與水平成 $%d^\circ$，如圖 1 所示。' % (W, b1, b2),
   r'A traffic light of weight %d N hangs at rest from two cables P and Q. P makes $%d^\circ$ with the horizontal and Q makes $%d^\circ$ with the horizontal, as shown in Figure 1.' % (W, b1, b2),
   [P(2, 3, r'寫出水平方向及豎直方向的平衡方程。', r'Write down the equations for equilibrium in the horizontal and vertical directions.',
      r'水平：$T_P\cos%d^\circ=T_Q\cos%d^\circ$ \quad 1\\ 豎直：$T_P\sin%d^\circ+T_Q\sin%d^\circ=%d$ \quad 1' % (b1, b2, b1, b2, W),
      r'Horizontal: $T_P\cos%d^\circ=T_Q\cos%d^\circ$ \quad 1\\ Vertical: $T_P\sin%d^\circ+T_Q\sin%d^\circ=%d$ \quad 1' % (b1, b2, b1, b2, W), '1+1'),
    P(3, 4, r'求 P 和 Q 的張力。', r'Find the tensions in P and Q.',
      r'$T_P=\dfrac{%s}{%s}T_Q$，代入豎直方程 \quad 1M\\ $T_Q=%s$ N \quad 1A\\ $T_P=%s$ N \quad 1A' % (sf(cos(b2)), sf(cos(b1)), sf(T2), sf(T1)),
      r'$T_P=\dfrac{%s}{%s}T_Q$, substitute into the vertical equation \quad 1M\\ $T_Q=%s$ N \quad 1A\\ $T_P=%s$ N \quad 1A' % (sf(cos(b2)), sf(cos(b1)), sf(T2), sf(T1)), '1M+1A+1A'),
    P(1, 2, r'哪一條鋼纜較容易斷？', r'Which cable is more likely to break?',
      r'%s（張力較大）。 \quad 1' % ('P' if T1 > T2 else 'Q'), r'%s (larger tension). \quad 1' % ('P' if T1 > T2 else 'Q'), '1')],
   fig=hang2(b1, b2, 'P', 'Q', '%d N' % W))

# ---------------- SQ equil 8（難）晾衣繩下垂 ----------------
W = 30
angs8 = [10, 2]
T8 = [W / 2 / sin(x) for x in angs8]
SQ(3, E, r'一條輕晾衣繩繫在兩支等高的柱之間。一件重 30 N 的濕衣服掛在繩的中點，繩的兩段各與水平成 $\theta$。',
   r'A light clothes line is tied between two posts of equal height. A wet garment of weight 30 N hangs from the mid-point of the line, and each half of the line makes an angle $\theta$ with the horizontal.',
   [P(2, 3, r'證明繩的張力 $T=\dfrac{15}{\sin\theta}$（單位 N）。', r'Show that the tension in the line is $T=\dfrac{15}{\sin\theta}$ (in N).',
      r'豎直方向：$2T\sin\theta=30$ \quad 1\\ $T=\dfrac{30}{2\sin\theta}=\dfrac{15}{\sin\theta}$ \quad 1',
      r'Vertically: $2T\sin\theta=30$ \quad 1\\ $T=\dfrac{30}{2\sin\theta}=\dfrac{15}{\sin\theta}$ \quad 1', '1+1'),
    P(2, 3, r'求 $\theta=10^\circ$ 和 $\theta=2^\circ$ 時的張力。', r'Find the tension when $\theta=10^\circ$ and when $\theta=2^\circ$.',
      r'$\theta=10^\circ$：$T=%s$ N \quad 1A\\ $\theta=2^\circ$：$T=%s$ N \quad 1A' % (sf(T8[0]), sf(T8[1])),
      r'$\theta=10^\circ$: $T=%s$ N \quad 1A\\ $\theta=2^\circ$: $T=%s$ N \quad 1A' % (sf(T8[0]), sf(T8[1])), '1A+1A'),
    P(2, 3, r'解釋為何無論把繩拉得多緊，掛上衣服後繩都不可能完全水平。', r'Explain why the line can never be perfectly horizontal once the garment is hung, however tightly it is pulled.',
      r'若繩完全水平，張力沒有豎直分量， \quad 1\\ 不能平衡衣服的重量（$\theta\to0$ 時 $T$ 要無限大）。 \quad 1',
      r'If the line were horizontal, the tension would have no vertical component \quad 1\\ and could not balance the weight ($T$ would have to be infinite as $\theta\to0$). \quad 1', '1+1')])

# ---------------- SQ equil 9（難）吊機貨箱被橫拉 ----------------
m, F = 120, 500
W = m * g
th = deg(math.atan(F / W))
Tc = math.hypot(F, W)
Tmax = 1500
Fmax = math.sqrt(Tmax ** 2 - W ** 2)
SQ(3, E, r'吊機的鋼纜吊着一個 %d kg 的貨箱。為了把貨箱對準卸貨位置，一名工人用一條水平繩以 %d N 的力把貨箱拉向一邊，貨箱在新位置靜止，如圖 1 所示。' % (m, F) + GZ,
   r'A crane cable holds a %d kg crate. To line the crate up with the unloading point, a worker pulls it sideways with a horizontal rope with a force of %d N, and the crate comes to rest in the new position, as shown in Figure 1. ' % (m, F) + GE,
   [P(2, 3, r'求鋼纜與豎直所成的角 $\theta$。', r'Find the angle $\theta$ between the cable and the vertical.',
      r'$\tan\theta=\dfrac{%d}{%d\times9.81}$ \quad 1M\\ $\theta=%s$ \quad 1A' % (F, m, dg(th)), r'$\tan\theta=\dfrac{%d}{%d\times9.81}$ \quad 1M\\ $\theta=%s$ \quad 1A' % (F, m, dg(th)), '1M+1A'),
    P(2, 3, r'求鋼纜的張力。', r'Find the tension in the cable.',
      r'$T=\sqrt{%d^2+%s^2}$ \quad 1M\\ $=%s$ N \quad 1A' % (F, sf(W), sf(Tc)), r'$T=\sqrt{%d^2+%s^2}$ \quad 1M\\ $=%s$ N \quad 1A' % (F, sf(W), sf(Tc)), '1M+1A'),
    P(2, 3, r'鋼纜的安全負荷為 %d N。工人的水平拉力最大可以是多少？' % Tmax, r'The safe working load of the cable is %d N. What is the maximum horizontal pull the worker can apply?' % Tmax,
      r'$F_{\max}=\sqrt{%d^2-%s^2}$ \quad 1M\\ $=%s$ N \quad 1A' % (Tmax, sf(W), sf(Fmax)), r'$F_{\max}=\sqrt{%d^2-%s^2}$ \quad 1M\\ $=%s$ N \quad 1A' % (Tmax, sf(W), sf(Fmax)), '1M+1A')],
   fig_zh=pend(th, '%d N' % F, '%d kg' % m, L=2.6), fig_en=pend(th, '%d N' % F, '%d kg' % m, L=2.6))
Q[-1]['fig_zh'] = Q[-1]['fig_zh'].replace(r'$%s^\circ$' % sf(th, 2), r'$\theta$')
Q[-1]['fig_en'] = Q[-1]['fig_en'].replace(r'$%s^\circ$' % sf(th, 2), r'$\theta$')

# ---------------- SQ equil 10（難）畫框掛線 ----------------
W, Tm = 45, 60
thmin = deg(math.asin(W / 2 / Tm))
SQ(3, E, r'一個重 %d N 的畫框以一條掛線掛在牆上的一口釘上，掛線兩段對稱，各與水平成 $\theta$，如圖 1 所示。掛線的張力超過 %d N 便會斷裂。' % (W, Tm),
   r'A picture frame of weight %d N hangs from a nail on a wall by a wire. The two halves of the wire are symmetrical, each at $\theta$ to the horizontal, as shown in Figure 1. The wire breaks if its tension exceeds %d N.' % (W, Tm),
   [P(2, 3, r'求 $\theta=30^\circ$ 時掛線的張力。', r'Find the tension in the wire when $\theta=30^\circ$.',
      r'$2T\sin30^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (W, sf(W / 2 / sin(30), 2)), r'$2T\sin30^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (W, sf(W / 2 / sin(30), 2)), '1M+1A'),
    P(2, 3, r'求 $\theta$ 的最小值。', r'Find the minimum value of $\theta$.',
      r'$\dfrac{%d}{2\sin\theta}\le%d$ \quad 1M\\ $\theta\ge%s$ \quad 1A' % (W, Tm, dg(thmin)), r'$\dfrac{%d}{2\sin\theta}\le%d$ \quad 1M\\ $\theta\ge%s$ \quad 1A' % (W, Tm, dg(thmin)), '1M+1A'),
    P(2, 3, r'一名學生想用一條較短的掛線，使畫框更貼近釘子。解釋為何這可能令掛線斷裂。', r'A student wants to use a shorter wire so that the frame hangs closer to the nail. Explain why this may break the wire.',
      r'掛線較短（掛點距離不變），兩段線更接近水平，$\theta$ 減少， \quad 1\\ $\sin\theta$ 減少，所需張力增加，可能超過 %d N。 \quad 1' % Tm,
      r'With a shorter wire (same fixing points) the halves are closer to horizontal and $\theta$ decreases, \quad 1\\ so $\sin\theta$ decreases and the tension needed increases, possibly exceeding %d N. \quad 1' % Tm, '1+1')],
   fig=hang2(30, 30, '', '', '%d N' % W, lab1=r'$\theta$', lab2=r'$\theta$', top=1.2))


# ======================================================================
# 短計算 S
# ======================================================================
# resolve (13)
F, a = 36, 22
S(1, R, 2, 3, r'一名園丁用一條水喉拉着灑水車沿水平地面前進。水喉的張力為 %d N，與水平成 $%d^\circ$。求張力的水平分量。' % (F, a),
  r'A gardener pulls a sprinkler cart along level ground with a hose. The tension in the hose is %d N at $%d^\circ$ to the horizontal. Find the horizontal component of the tension.' % (F, a),
  r'水平分量 $=%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a))), r'Horizontal component $=%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a))))

F, a = 250, 40
S(1, R, 2, 3, r'救援人員用一條繩拉着擔架，繩與\textbf{豎直}成 $%d^\circ$，張力為 %d N。求張力的豎直分量。' % (a, F),
  r'Rescuers pull a stretcher with a rope that makes $%d^\circ$ with the \textbf{vertical}. The tension is %d N. Find the vertical component of the tension.' % (a, F),
  r'豎直分量 $=%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a))), r'Vertical component $=%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a))))

S(1, R, 2, 3, r'一個力的水平分量為 12 N，豎直分量為 5.0 N。求這個力與水平所成的角。',
  r'A force has a horizontal component of 12 N and a vertical component of 5.0 N. Find the angle the force makes with the horizontal.',
  r'$\tan\theta=\dfrac{5.0}{12}$ \quad 1M\\ $\theta=%s$ \quad 1A' % (dg(deg(math.atan(5 / 12)))), r'$\tan\theta=\dfrac{5.0}{12}$ \quad 1M\\ $\theta=%s$ \quad 1A' % (dg(deg(math.atan(5 / 12)))))

m, F, a = 18, 45, 28
S(1, R, 2, 3, r'一名學生用繩拉一架 %d kg 的冰橇在光滑冰面上前進，繩的張力為 %d N，與水平成 $%d^\circ$。求冰橇的加速度。' % (m, F, a),
  r'A student pulls an %d kg ice sled across smooth ice with a rope. The tension is %d N at $%d^\circ$ to the horizontal. Find the acceleration of the sled.' % (m, F, a),
  r'$a=\dfrac{%d\cos%d^\circ}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (F, a, m, sf(F * cos(a) / m)), r'$a=\dfrac{%d\cos%d^\circ}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (F, a, m, sf(F * cos(a) / m)))

W, F, a = 350, 160, 35
S(1, R, 2, 3, r'一名工人沿手柄方向推一部重 %d N 的手推車，推力為 %d N，方向在水平下方 $%d^\circ$。求地面施於手推車的法向反作用力。' % (W, F, a),
  r'A worker pushes a hand cart of weight %d N along its handle with a force of %d N directed at $%d^\circ$ below the horizontal. Find the normal reaction from the ground on the cart.' % (W, F, a),
  r'$R=%d+%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (W, F, a, sf(W + F * sin(a))), r'$R=%d+%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (W, F, a, sf(W + F * sin(a))))

m, F, a = 20, 80, 42
S(2, R, 3, 4, r'一名學生以 %d N、與水平成 $%d^\circ$ 的力拉一個 %d kg 的紙箱，使它沿粗糙水平地面以勻速移動。求紙箱所受的摩擦力及地面施於它的法向反作用力。' % (F, a, m) + GZ,
  r'A student pulls a %d kg carton with a force of %d N at $%d^\circ$ to the horizontal so that it moves at constant velocity along rough horizontal ground. Find the friction on the carton and the normal reaction from the ground on it. ' % (m, F, a) + GE,
  r'$f=%d\cos%d^\circ=%s$ N \quad 1A\\ $R=%d\times9.81-%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a)), m, F, a, sf(m * g - F * sin(a))),
  r'$f=%d\cos%d^\circ=%s$ N \quad 1A\\ $R=%d\times9.81-%d\sin%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a)), m, F, a, sf(m * g - F * sin(a))))

T, fx = 40, 30
S(2, R, 2, 3, r'一名工人用繩拉一個木箱，繩的張力為 %d N。要使張力的水平分量為 %d N，繩與水平所成的角應是多少？' % (T, fx),
  r'A worker pulls a crate with a rope with a tension of %d N. What angle should the rope make with the horizontal so that the horizontal component of the tension is %d N?' % (T, fx),
  r'$%d\cos\theta=%d$ \quad 1M\\ $\theta=%s$ \quad 1A' % (T, fx, dg(deg(math.acos(fx / T)))), r'$%d\cos\theta=%d$ \quad 1M\\ $\theta=%s$ \quad 1A' % (T, fx, dg(deg(math.acos(fx / T)))))

m, F, a, f = 25, 120, 30, 70
S(2, R, 3, 4, r'一名家長用繩拉着一架 %d kg 的雪橇在水平雪地上前進。繩的張力為 %d N，與水平成 $%d^\circ$，雪橇所受的摩擦力為 %d N。求雪橇的加速度。' % (m, F, a, f),
  r'A parent pulls a %d kg sledge across level snow with a rope. The tension is %d N at $%d^\circ$ to the horizontal and the friction on the sledge is %d N. Find the acceleration of the sledge.' % (m, F, a, f),
  r'水平合力 $=%d\cos%d^\circ-%d=%s$ N \quad 1M\\ $a=\dfrac{%s}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (F, a, f, sf(F * cos(a) - f), sf(F * cos(a) - f), m, sf((F * cos(a) - f) / m)),
  r'Net horizontal force $=%d\cos%d^\circ-%d=%s$ N \quad 1M\\ $a=\dfrac{%s}{%d}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (F, a, f, sf(F * cos(a) - f), sf(F * cos(a) - f), m, sf((F * cos(a) - f) / m)))

m, a = 9.0, 65
S(2, R, 2, 3, r'一名學生用繩斜向上拉一個放在地上的 9.0 kg 背囊，繩與水平成 $%d^\circ$。張力最少要多大，背囊才會剛好離開地面？' % a + GZ,
  r'A student pulls a 9.0 kg backpack resting on the ground with a rope at $%d^\circ$ above the horizontal. What is the minimum tension for the backpack to just leave the ground? ' % a + GE,
  r'剛離地時 $R=0$：$T\sin%d^\circ=9.0\times9.81$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(m * g / sin(a))), r'When it just leaves the ground $R=0$: $T\sin%d^\circ=9.0\times9.81$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(m * g / sin(a))))

F, a = 900, 65
S(2, R, 2, 3, r'風施於一艘帆船的帆的水平力為 %d N，方向與帆船的前進方向成 $%d^\circ$。求這個力沿前進方向的分量。' % (F, a),
  r'The wind exerts a horizontal force of %d N on the sail of a sailing boat, at $%d^\circ$ to the direction of motion of the boat. Find the component of this force along the direction of motion.' % (F, a),
  r'$%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a))), r'$%d\cos%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (F, a, sf(F * cos(a))))

T, a = 1500, 25
S(2, R, 2, 3, r'兩條水平繩把一部陷入泥中的汽車向前拉（俯視），兩條繩的張力均為 %d N，分別在前進方向的左右兩邊，各與前進方向成 $%d^\circ$。求兩個拉力的合力。' % (T, a),
  r'Two horizontal ropes pull a car stuck in mud forwards (top view). Each rope has a tension of %d N, one on each side of the forward direction, each at $%d^\circ$ to it. Find the resultant of the two pulls.' % (T, a),
  r'側向分量抵消；合力 $=2\times%d\cos%d^\circ$ \quad 1M\\ $=%s$ N（向前） \quad 1A' % (T, a, sf(2 * T * cos(a))), r'The sideways components cancel; resultant $=2\times%d\cos%d^\circ$ \quad 1M\\ $=%s$ N (forwards) \quad 1A' % (T, a, sf(2 * T * cos(a))))

m, T, a, t = 1.2, 3.0, 50, 2.5
acc = T * cos(a) / m
S(3, R, 3, 4, r'一輛 1.2 kg 的小車由靜止放在光滑水平路軌上，一條繩以 3.0 N 的張力、與水平成 $%d^\circ$ 的方向拉它。求小車在首 2.5 s 內移動的距離。' % a,
  r'A 1.2 kg trolley starts from rest on a smooth horizontal track and is pulled by a string with a tension of 3.0 N at $%d^\circ$ to the horizontal. Find the distance travelled by the trolley in the first 2.5 s.' % a,
  r'$a=\dfrac{3.0\cos%d^\circ}{1.2}=%s$ m s$^{-2}$ \quad 1M\\ $s=\frac12at^2=\frac12(%s)(2.5)^2$ \quad 1M\\ $=%s$ m \quad 1A' % (a, sf(acc), sf(acc), sf(0.5 * acc * t * t)),
  r'$a=\dfrac{3.0\cos%d^\circ}{1.2}=%s$ m s$^{-2}$ \quad 1M\\ $s=\frac12at^2=\frac12(%s)(2.5)^2$ \quad 1M\\ $=%s$ m \quad 1A' % (a, sf(acc), sf(acc), sf(0.5 * acc * t * t)))

m, T, f, acc = 15, 80, 40, 1.2
th = deg(math.acos((m * acc + f) / T))
S(3, R, 3, 4, r'一個 %d kg 的箱子在粗糙水平地面上被一條繩拉着加速，加速度為 1.2 m s$^{-2}$。繩的張力為 %d N，箱子所受的摩擦力為 %d N。求繩與水平所成的角。' % (m, T, f),
  r'A %d kg box is pulled by a rope along rough horizontal ground with an acceleration of 1.2 m s$^{-2}$. The tension in the rope is %d N and the friction on the box is %d N. Find the angle between the rope and the horizontal.' % (m, T, f),
  r'$%d\cos\theta-%d=%d\times1.2$ \quad 1M\\ $\cos\theta=\dfrac{%s}{%d}=%s$ \quad 1M\\ $\theta=%s$ \quad 1A' % (T, f, m, sf(m * acc + f, 2), T, sf((m * acc + f) / T), dg(th)),
  r'$%d\cos\theta-%d=%d\times1.2$ \quad 1M\\ $\cos\theta=\dfrac{%s}{%d}=%s$ \quad 1M\\ $\theta=%s$ \quad 1A' % (T, f, m, sf(m * acc + f, 2), T, sf((m * acc + f) / T), dg(th)))

# equil (7)
W, a = 36, 40
S(1, E, 2, 3, r'一盞重 %d N 的吊燈以兩條繩對稱地吊着，兩條繩各與\textbf{豎直}成 $%d^\circ$。求每條繩的張力。' % (W, a),
  r'A lamp of weight %d N is hung symmetrically by two strings, each at $%d^\circ$ to the \textbf{vertical}. Find the tension in each string.' % (W, a),
  r'$2T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, W, sf(W / 2 / cos(a))), r'$2T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, W, sf(W / 2 / cos(a))))

W, a = 4.0, 20
S(1, E, 2, 3, r'一個重 4.0 N 的擺錘被一個水平力 $F$ 拉開，靜止時擺線與豎直成 $%d^\circ$。求 $F$。' % a,
  r'A pendulum bob of weight 4.0 N is pulled aside by a horizontal force $F$; at rest the string makes $%d^\circ$ with the vertical. Find $F$.' % a,
  r'$F=W\tan%d^\circ=4.0\tan%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, a, sf(W * tan(a))), r'$F=W\tan%d^\circ=4.0\tan%d^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (a, a, sf(W * tan(a))))

m, a = 1.5, 50
S(1, E, 2, 3, r'一個 1.5 kg 的鳥籠以兩條繩掛着：一條水平連到牆上，另一條與\textbf{水平}成 $%d^\circ$ 連到天花板。求斜繩的張力。' % a + GZ,
  r'A 1.5 kg bird cage is held by two strings: one horizontal to a wall and the other at $%d^\circ$ to the \textbf{horizontal} to the ceiling. Find the tension in the slanted string. ' % a + GE,
  r'$T\sin%d^\circ=1.5\times9.81$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(m * g / sin(a))), r'$T\sin%d^\circ=1.5\times9.81$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, sf(m * g / sin(a))))

F1, F2 = 9.0, 12
S(2, E, 2, 3, r'三個共點力作用在一個物體上，物體靜止。其中兩個力為 9.0 N 向南和 12 N 向西。求第三個力的大小及方向。',
  r'Three concurrent forces act on an object at rest. Two of them are 9.0 N due south and 12 N due west. Find the magnitude and direction of the third force.',
  r'大小 $=\sqrt{9.0^2+12^2}=%s$ N \quad 1A\\ 方向：東偏北 $\tan^{-1}\dfrac{9.0}{12}=%s$ \quad 1A' % (sf(math.hypot(F1, F2), 2), dg(deg(math.atan(F1 / F2)))),
  r'Magnitude $=\sqrt{9.0^2+12^2}=%s$ N \quad 1A\\ Direction: $\tan^{-1}\dfrac{9.0}{12}=%s$ north of east \quad 1A' % (sf(math.hypot(F1, F2), 2), dg(deg(math.atan(F1 / F2)))))

W, a = 650, 18
S(2, E, 2, 3, r'一名重 %d N 的學生坐在鞦韆上，另一名學生用水平力把鞦韆拉向一邊，鞦韆靜止時兩條鏈都與豎直成 $%d^\circ$。求每條鏈的張力。（兩條鏈平行。）' % (W, a),
  r'A student of weight %d N sits on a swing. Another student pulls the swing aside with a horizontal force; at rest both chains make $%d^\circ$ with the vertical. Find the tension in each chain. (The two chains are parallel.)' % (W, a),
  r'$2T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, W, sf(W / 2 / cos(a))), r'$2T\cos%d^\circ=%d$ \quad 1M\\ $T=%s$ N \quad 1A' % (a, W, sf(W / 2 / cos(a))))

F, W = 0.80, 2.4
S(2, E, 2, 3, r'一個重 2.4 N 的風鈴以繩掛在屋簷下，水平的風以 0.80 N 的力吹它，風鈴靜止。求繩與豎直所成的角及繩的張力。',
  r'A wind chime of weight 2.4 N hangs from the eaves by a string. A horizontal wind pushes it with a force of 0.80 N and it stays at rest. Find the angle between the string and the vertical and the tension in the string.',
  r'$\tan\theta=\dfrac{0.80}{2.4}$，$\theta=%s$ \quad 1A\\ $T=\sqrt{0.80^2+2.4^2}=%s$ N \quad 1A' % (dg(deg(math.atan(F / W))), sf(math.hypot(F, W))),
  r'$\tan\theta=\dfrac{0.80}{2.4}$, $\theta=%s$ \quad 1A\\ $T=\sqrt{0.80^2+2.4^2}=%s$ N \quad 1A' % (dg(deg(math.atan(F / W))), sf(math.hypot(F, W))))

W, b1, b2 = 120, 30, 60
T1, T2 = two(W, b1, b2)
S(3, E, 3, 4, r'一個重 %d N 的招牌以兩條繩吊着而靜止：左繩與水平成 $%d^\circ$，右繩與水平成 $%d^\circ$。求兩條繩的張力。' % (W, b1, b2),
  r'A sign of weight %d N hangs at rest from two ropes: the left rope makes $%d^\circ$ with the horizontal and the right rope makes $%d^\circ$ with the horizontal. Find the tensions in the two ropes.' % (W, b1, b2),
  r'$T_1\cos%d^\circ=T_2\cos%d^\circ$；$T_1\sin%d^\circ+T_2\sin%d^\circ=%d$ \quad 1M\\ 左繩 $T_1=%s$ N \quad 1A\\ 右繩 $T_2=%s$ N \quad 1A' % (b1, b2, b1, b2, W, sf(T1, 3), sf(T2)),
  r'$T_1\cos%d^\circ=T_2\cos%d^\circ$; $T_1\sin%d^\circ+T_2\sin%d^\circ=%d$ \quad 1M\\ Left rope $T_1=%s$ N \quad 1A\\ Right rope $T_2=%s$ N \quad 1A' % (b1, b2, b1, b2, W, sf(T1, 3), sf(T2)))


# ---------------- 修正：數學模式外的角度（dg() 不含 $）放入 $...$ ----------------
import re as _re
_DEG = _re.compile(r'(?<![\w.])(-?\d+(?:\.\d+)?)\^\\circ')


def _wrapdeg(o):
    if isinstance(o, str):
        seg = o.split('$')
        for i in range(0, len(seg), 2):
            seg[i] = _DEG.sub(lambda m: '$%s^\\circ$' % m.group(1), seg[i])
        return '$'.join(seg)
    if isinstance(o, list):
        return [_wrapdeg(x) for x in o]
    if isinstance(o, dict):
        return {k: (v if k.startswith('fig') or k.startswith('_') else _wrapdeg(v)) for k, v in o.items()}
    return o


Q[:] = [_wrapdeg(q) for q in Q]


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('resolve', 'MC'): 33, ('resolve', 'SQ'): 20, ('resolve', 'S'): 13,
                           ('equil', 'MC'): 17, ('equil', 'SQ'): 10, ('equil', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            if '_chk' in q:
                o = q.get('opts_zh') or q['opts']
                assert o[idx] == q['_chk'], (i, o[idx], q['_chk'])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    # 數值重算（抽查）
    assert abs(two(80, 25, 50)[1] - 80 * cos(25) / sin(75)) < 1e-9
    assert abs(T12b * sin(35) - 120 * sin(25)) < 1e-9
    assert abs(T17 * cos(40) - 1.5 * 0.8) < 1e-9
    _T3 = F3 * cos(20) / sin(35)
    assert abs(F3 * sin(20) + _T3 * cos(35) - 2.0 * g) < 1e-9
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
