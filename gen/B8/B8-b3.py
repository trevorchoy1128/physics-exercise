# B8 新題（批次 B8-b3）：斜拋運動（angled）
# focus：以斜拋求最高點、飛行時間及射程為主。
import math
import random
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'angled': {'zh': '斜拋運動', 'en': 'Projection at an angle'}}
T = 'angled'
g = 9.81
MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
GT = r'（取 $g=9.81$ m s$^{-2}$，空氣阻力可略去不計。）'
GTE = r'(Take $g=9.81$ m s$^{-2}$ and neglect air resistance.)'
NA = r'（空氣阻力可略去不計。）'
NAE = r'(Neglect air resistance.)'


def rad(d):
    return math.radians(d)


def sn(d):
    return math.sin(rad(d))


def cs(d):
    return math.cos(rad(d))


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


def U(x, n, unit):
    return '%s %s' % (sf(x, n), unit)


def V(x, n=3):
    return U(x, n, MS)


def M(x, n=3):
    return U(x, n, 'm')


def SEC(x, n=3):
    return U(x, n, 's')


def DEG(x, n=3):
    return sf(x, n) + '°'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'


def hatch_h(x1, x2, y):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def _parab(Rv, Hv, n=40):
    pts = []
    for i in range(n + 1):
        x = Rv * i / n
        y = 4 * Hv * x * (Rv - x) / Rv ** 2
        pts.append('(%.3f,%.3f)' % (x, y))
    return ' -- '.join(pts)


GLAB = {'zh': '水平地面', 'en': 'level ground'}


def traj(L, th, ulab, thlab=r'$\theta$', Rlab=None, Hlab=None, pts=None, obj=None, W=7.0, Hmax=3.0, water=False):
    """由水平地面斜拋的路徑（不按比例）。pts：[(x 佔射程的比例, 標籤)]；obj：(中, 英) 物件名稱。"""
    Rv = W
    Hv = Rv * math.tan(rad(th)) / 4
    if Hv > Hmax:
        Rv *= Hmax / Hv
        Hv = Hmax
    s = PIC + (hatch_h(-0.6, Rv + 0.6, 0) if not water else r'\fill[gray!15] (-0.6,-0.5) rectangle (%.2f,0); \draw[thick] (-0.6,0) -- (%.2f,0);' % (Rv + 0.6, Rv + 0.6))
    s += r'\draw[dashed] ' + _parab(Rv, Hv) + ';'
    a = rad(th)
    s += r'\draw[very thick,->] (0,0) -- (%.3f,%.3f) node[%s,inner sep=2pt] {%s};' % (
        1.6 * math.cos(a), 1.6 * math.sin(a), 'above left' if th > 25 else 'above left,xshift=-2pt', ulab)
    s += r'\draw[densely dotted] (0,0) -- (1.3,0);'
    s += r'\draw (0.8,0) arc (0:%.2f:0.8);' % th
    s += r'\node at (%.3f,%.3f) {%s};' % (1.12 * math.cos(a / 2), 1.12 * math.sin(a / 2), thlab)
    s += r'\fill (0,0) circle (1.8pt);'
    if obj:
        s += r'\node[left,inner sep=3pt] at (-0.05,0.3) {%s};' % (obj[0] if L == 'zh' else obj[1])
    if Rlab:
        y = -0.6
        s += r'\draw[<->] (0,%.2f) -- (%.3f,%.2f) node[midway,below,inner sep=2pt] {%s};' % (y, Rv, y, Rlab)
        s += r'\draw[gray] (%.3f,-0.25) -- (%.3f,-0.75);' % (Rv, Rv)
    if Hlab:
        s += r'\draw[gray,densely dotted] (%.3f,0) -- (%.3f,%.3f);' % (Rv / 2, Rv / 2, Hv)
        s += r'\draw[<->] (%.3f,0) -- (%.3f,%.3f) node[midway,right,inner sep=2pt] {%s};' % (Rv / 2 + 0.25, Rv / 2 + 0.25, Hv, Hlab)
        s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (Rv / 2, Hv, Rv / 2 + 0.4, Hv)
    for fx, lab in (pts or []):
        x = Rv * fx
        y = 4 * Hv * x * (Rv - x) / Rv ** 2
        s += r'\fill (%.3f,%.3f) circle (1.8pt) node[above,inner sep=3pt] {%s};' % (x, y, lab)
    if not Rlab:
        s += r'\node[below,inner sep=4pt,font=\footnotesize] at (%.3f,-0.15) {%s};' % (Rv * 0.75, GLAB[L])
    return s + END


def traj2(L, th1, th2, lab1, lab2, ulab, lx=(0.5, 0.5)):
    """同一點、相同速率、兩個不同角度的路徑。"""
    k = min(7.0 / max(math.sin(2 * rad(th1)), math.sin(2 * rad(th2))),
            3.0 / (max(sn(th1) ** 2, sn(th2) ** 2) / 2))
    s = PIC
    Rm = 0
    for th, lab, fx in ((th1, lab1, lx[0]), (th2, lab2, lx[1])):
        Rv = k * math.sin(2 * rad(th))
        Hv = k * sn(th) ** 2 / 2
        Rm = max(Rm, Rv)
        s += r'\draw[dashed] ' + _parab(Rv, Hv) + ';'
        a = rad(th)
        s += r'\draw[very thick,->] (0,0) -- (%.3f,%.3f);' % (1.5 * math.cos(a), 1.5 * math.sin(a))
        s += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (Rv * fx, 4 * Hv * fx * (1 - fx), lab)
    s = s.replace(PIC, PIC + hatch_h(-0.6, Rm + 0.6, 0), 1)
    s += r'\fill (0,0) circle (1.8pt) node[below left,inner sep=3pt] {O};'
    s += r'\node[below,inner sep=4pt,font=\footnotesize] at (%.3f,-0.15) {%s};' % (Rm * 0.7, GLAB[L])
    if ulab:
        s += r'\node[right,inner sep=3pt] at (0.25,-0.55) {%s};' % ulab
    return s + END


def table(rows, cw=1.45, hw=2.4, rh=0.62):
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    Ht = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -Ht)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r, (hd, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, hd)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def vtgraph(L, v0, Tt, tstep, vstep, c=0.5, lv=2):
    """垂直速度–時間圖（向上為正），方格正方形。"""
    X = lambda t: t / tstep * c
    Y = lambda v: v / vstep * c
    nT = int(round(Tt / tstep)) + 1
    vmax = math.ceil(v0 / vstep) * vstep
    s = PIC + r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (Y(-vmax), c, X(nT * tstep), Y(vmax))
    yl = {'zh': r'垂直速度 / %s' % MS, 'en': r'vertical velocity / %s' % MS}[L]
    xl = {'zh': r'$t$ / s', 'en': r'$t$ / s'}[L]
    s += r'\draw[->,thick] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (Y(-vmax), Y(vmax) + 0.6, yl)
    s += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (X(nT * tstep) + 0.5, xl)
    k = 1
    while k * tstep <= nT * tstep + 1e-9:
        if k % 2 == 0:
            s += r'\draw[gray] (%.3f,%.3f) -- ++(0,-0.08); \node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (X(k * tstep), Y(-vmax), X(k * tstep), Y(-vmax) - 0.08, '%g' % (k * tstep))
        k += 1
    k = -int(round(vmax / vstep))
    while k <= int(round(vmax / vstep)):
        if k != 0 and k % lv == 0:
            s += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (Y(k * vstep), ('%g' % (k * vstep)) if k > 0 else '$-%g$' % (-k * vstep))
        k += 1
    s += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    s += r'\draw[very thick] (0,%.3f) -- (%.3f,%.3f);' % (Y(v0), X(Tt), Y(-v0))
    return s + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tfigs(rows_zh, rows_en, **k):
    return {'fig_zh': table(rows_zh, **k), 'fig_en': table(rows_en, **k)}


# ---------------- helper ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
random.Random(83).shuffle(_LET)
_LI = iter(_LET)


def mc(diff, zh, en, correct, wrongs, calc_zh, calc_en, **kw):
    """wrongs：[(選項, 原因中, 原因英)]；正確答案位置按預定次序。"""
    letter = next(_LI)
    pos = 'ABCD'.index(letter)
    items = [w[0] for w in wrongs]
    items.insert(pos, correct)
    rz, re_ = [], []
    j = 0
    for i, o in enumerate(items):
        if i == pos:
            continue
        w = wrongs[j]
        j += 1
        if w[1]:
            rz.append('%s：%s' % ('ABCD'[i], w[1]))
            re_.append('%s: %s' % ('ABCD'[i], w[2]))
    wz = calc_zh + ('' if not rz else '\\\\' + '；'.join(rz) + '。')
    we = calc_en + ('' if not re_ else '\\\\' + '; '.join(re_) + '.')
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': wz, 'why_en': we}
    if any(isinstance(o, tuple) for o in items):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in items]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in items]
        CHECK.append((d['opts_zh'], correct[0] if isinstance(correct, tuple) else correct, letter))
        CHECK.append((d['opts_en'], correct[1] if isinstance(correct, tuple) else correct, letter))
    else:
        d['opts'] = items
        CHECK.append((items, correct, letter))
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


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# MC（50）
# =====================================================================

# MC1 易：水平分量
u, th = 18, 35
ux = u * cs(th)
Q.append(mc(1,
    r'一名學生在水平地面上把一個足毽以 18 %s 的速率踢出，方向與水平成 35°。足毽初速度的水平分量是多少？%s' % (MS, NA),
    r'A student kicks a shuttlecock from level ground at a speed of 18 %s at 35° to the horizontal. What is the horizontal component of its initial velocity? %s' % (MS, NAE),
    V(ux), [(V(u * sn(th)), '用了 $u\\sin\\theta$，那是垂直分量', 'used $u\\sin\\theta$, which is the vertical component'),
            (V(u, 2), '沒有分解速度', 'the velocity was not resolved'),
            (V(u * math.tan(rad(th))), '用了 $u\\tan\\theta$', 'used $u\\tan\\theta$')],
    r'$u_x=u\cos\theta=18\cos35^\circ=%s$ %s。' % (sf(ux), MS),
    r'$u_x=u\cos\theta=18\cos35^\circ=%s$ %s.' % (sf(ux), MS)))

# MC2 易：垂直分量
u, th = 24, 50
uy = u * sn(th)
Q.append(mc(1,
    r'一枝箭從水平地面射出，速率為 24 %s，方向在水平之上 50°。箭初速度的垂直分量是多少？%s' % (MS, NA),
    r'An arrow is shot from level ground at 24 %s at 50° above the horizontal. What is the vertical component of its initial velocity? %s' % (MS, NAE),
    V(uy), [(V(u * cs(th)), '用了 $u\\cos\\theta$', 'used $u\\cos\\theta$'),
            (V(u * math.tan(rad(th))), '用了 $u\\tan\\theta$', 'used $u\\tan\\theta$'),
            (V(u / sn(th)), '用了 $u/\\sin\\theta$', 'used $u/\\sin\\theta$')],
    r'$u_y=u\sin\theta=24\sin50^\circ=%s$ %s。' % (sf(uy), MS),
    r'$u_y=u\sin\theta=24\sin50^\circ=%s$ %s.' % (sf(uy), MS),
    **figs(traj, 50, r'24 %s' % MS, r'50°')))

# MC3 易：最高點的速度
Q.append(mc(1,
    r'一個球從水平地面以速率 $u$ 拋出，方向與水平成 $\theta$。%s當球到達最高點時，下列哪一項正確描述球的速度？' % NA,
    r'A ball is projected from level ground with speed $u$ at an angle $\theta$ to the horizontal. %s Which of the following correctly describes the velocity of the ball at its highest point?' % NAE,
    ('速度是水平的，量值為 $u\\cos\\theta$', 'horizontal, with magnitude $u\\cos\\theta$'),
    [(('速度為零', 'zero'), '只有垂直分量為零，水平分量仍是 $u\\cos\\theta$', 'only the vertical component is zero; the horizontal component is still $u\\cos\\theta$'),
     (('速度是水平的，量值為 $u$', 'horizontal, with magnitude $u$'), '速率在最高點最小，不等於 $u$', 'the speed is smallest at the top and is not $u$'),
     (('速度是垂直向下的，量值為 $u\\sin\\theta$', 'vertically downwards, with magnitude $u\\sin\\theta$'), '最高點的垂直速度為零', 'the vertical velocity is zero at the top')],
    r'在最高點，垂直速度為零；水平速度保持 $u\cos\theta$ 不變，所以速度是水平的，量值為 $u\cos\theta$。',
    r'At the highest point the vertical velocity is zero, while the horizontal velocity stays at $u\cos\theta$. Hence the velocity is horizontal with magnitude $u\cos\theta$.'))

# MC4 易：到達最高點的時間
u, th = 20, 37
uy = u * sn(th)
t1 = uy / g
Q.append(mc(1,
    r'一個網球從水平地面以 20 %s 被擊出，方向與水平成 37°。球擊出後多久到達最高點？%s' % (MS, GT),
    r'A tennis ball is hit from level ground at 20 %s at 37° to the horizontal. How long after being hit does the ball reach its highest point? %s' % (MS, GTE),
    SEC(t1), [(SEC(2 * t1), '這是整段飛行時間', 'this is the whole time of flight'),
              (SEC(u * cs(th) / g), '用了水平分量 $u\\cos\\theta$', 'used the horizontal component $u\\cos\\theta$'),
              (SEC(u / g), '沒有分解速度', 'the velocity was not resolved')],
    r'在最高點 $v_y=0$：$0=u\sin\theta-gt$，$t=\dfrac{20\sin37^\circ}{9.81}=%s$ s。' % sf(t1),
    r'At the top $v_y=0$: $0=u\sin\theta-gt$, $t=\dfrac{20\sin37^\circ}{9.81}=%s$ s.' % sf(t1)))

# MC5 易：飛行時間
u, th = 15, 60
Tf = 2 * u * sn(th) / g
Q.append(mc(1,
    r'一塊小石從水平地面以 15 %s 拋出，方向與水平成 60°，然後落回同一水平地面。小石在空中的時間是多少？%s' % (MS, GT),
    r'A pebble is thrown from level ground at 15 %s at 60° to the horizontal and lands on the same level ground. For how long is the pebble in the air? %s' % (MS, GTE),
    SEC(Tf), [(SEC(Tf / 2), '只計算了上升時間', 'only the time of ascent was found'),
              (SEC(2 * u * cs(th) / g), '用了水平分量', 'used the horizontal component'),
              (SEC(2 * u / g), '沒有分解速度', 'the velocity was not resolved')],
    r'垂直方向：$0=u_yt-\dfrac12gt^2$，$t=\dfrac{2u\sin\theta}{g}=\dfrac{2(15)\sin60^\circ}{9.81}=%s$ s。' % sf(Tf),
    r'Vertically: $0=u_yt-\dfrac12gt^2$, $t=\dfrac{2u\sin\theta}{g}=\dfrac{2(15)\sin60^\circ}{9.81}=%s$ s.' % sf(Tf)))

# MC6 易：加速度
Q.append(mc(1,
    r'一個排球被斜向上拋出。%s在排球上升、到達最高點及下降期間，它的加速度' % NA,
    r'A volleyball is thrown obliquely upwards. %s While the ball rises, reaches its highest point and falls, its acceleration' % NAE,
    ('一直是 $g$，方向向下', 'is always $g$, directed downwards'),
    [(('上升時向下，下降時向上', 'is downwards when rising and upwards when falling'), '重力一直向下', 'gravity always acts downwards'),
     (('一直是 $g$，但在最高點時為零', 'is always $g$ except that it is zero at the highest point'), '最高點只是垂直速度為零，加速度仍是 $g$', 'only the vertical velocity is zero at the top; the acceleration is still $g$'),
     (('沿速度方向，量值不變', 'is along the direction of velocity with constant magnitude'), '加速度一直垂直向下，與速度方向無關', 'the acceleration is always vertically downwards, independent of the velocity direction')],
    r'忽略空氣阻力，排球只受重力，所以加速度一直是 $g$，垂直向下。',
    r'With air resistance neglected, the only force is gravity, so the acceleration is always $g$ vertically downwards.'))

# MC7 中：最大高度
u, th = 16, 55
H = (u * sn(th)) ** 2 / (2 * g)
Q.append(mc(2,
    r'一名雜技演員把一個環從手中以 16 %s 拋出，方向與水平成 55°。環上升到拋出點之上的最大高度是多少？%s' % (MS, GT),
    r'A juggler throws a ring from his hand at 16 %s at 55° to the horizontal. What is the maximum height of the ring above the point of projection? %s' % (MS, GTE),
    M(H), [(M(u ** 2 / (2 * g)), '沒有分解速度，用了 $u$', 'used $u$ instead of $u\\sin\\theta$'),
           (M((u * cs(th)) ** 2 / (2 * g)), '用了水平分量', 'used the horizontal component'),
           (M((u * sn(th)) ** 2 / g), '漏了 $v^2=u^2-2gs$ 中的 2', 'omitted the factor 2 in $v^2=u^2-2gs$')],
    r'$0=(u\sin\theta)^2-2gH$，$H=\dfrac{(16\sin55^\circ)^2}{2(9.81)}=%s$ m。' % sf(H),
    r'$0=(u\sin\theta)^2-2gH$, $H=\dfrac{(16\sin55^\circ)^2}{2(9.81)}=%s$ m.' % sf(H)))

# MC8 中：射程
u, th = 22, 30
ux, uy = u * cs(th), u * sn(th)
Tf = 2 * uy / g
R = ux * Tf
Q.append(mc(2,
    r'下圖顯示一個欖球從水平地面上被踢出，初速為 22 %s，方向與水平成 30°。欖球落回同一水平地面。欖球的水平射程是多少？%s' % (MS, GT),
    r'The figure shows a rugby ball kicked from level ground with an initial velocity of 22 %s at 30° to the horizontal. The ball lands on the same level ground. What is the horizontal range of the ball? %s' % (MS, GTE),
    M(R), [(M(R / 2), '只用了上升時間 $\\dfrac{u\\sin\\theta}{g}$', 'used only the time of ascent $\\dfrac{u\\sin\\theta}{g}$'),
           (M(u * Tf), '水平方向用了 $u$ 而不是 $u\\cos\\theta$', 'used $u$ instead of $u\\cos\\theta$ horizontally'),
           (M(uy * Tf), '水平方向用了 $u\\sin\\theta$', 'used $u\\sin\\theta$ horizontally')],
    r'$t=\dfrac{2u\sin\theta}{g}=\dfrac{2(11)}{9.81}=%s$ s；$R=(u\cos\theta)t=(%s)(%s)=%s$ m。' % (sf(Tf), sf(ux), sf(Tf), sf(R)),
    r'$t=\dfrac{2u\sin\theta}{g}=\dfrac{2(11)}{9.81}=%s$ s; $R=(u\cos\theta)t=(%s)(%s)=%s$ m.' % (sf(Tf), sf(ux), sf(Tf), sf(R)),
    **figs(traj, 30, r'22 %s' % MS, r'30°', Rlab=r'$R$')))

# MC9 中：由分量求初速
ux, uy = 6.0, 9.0
u = math.hypot(ux, uy)
a = math.degrees(math.atan(uy / ux))
Q.append(mc(2,
    r'一個小球從水平地面射出時，初速度的水平分量為 6.0 %s，垂直分量為 9.0 %s（向上）。小球的初速度是多少？' % (MS, MS),
    r'When a small ball is launched from level ground, the horizontal component of its initial velocity is 6.0 %s and the vertical component is 9.0 %s (upwards). What is the initial velocity of the ball?' % (MS, MS),
    ('%s，與水平成 %s' % (V(u), DEG(a)), '%s at %s to the horizontal' % (V(u), DEG(a))),
    [(('%s，與水平成 %s' % (V(u), DEG(90 - a)), '%s at %s to the horizontal' % (V(u), DEG(90 - a))), '角度用了 $\\tan^{-1}\\dfrac{6.0}{9.0}$，那是與垂直所成的角', '$\\tan^{-1}\\dfrac{6.0}{9.0}$ gives the angle to the vertical'),
     (('%s，與水平成 %s' % (V(15, 2), DEG(a)), '%s at %s to the horizontal' % (V(15, 2), DEG(a))), '把兩個分量直接相加', 'the two components were simply added'),
     (('%s，與水平成 %s' % (V(15, 2), DEG(90 - a)), '%s at %s to the horizontal' % (V(15, 2), DEG(90 - a))), '分量相加及角度兩處都錯', 'both the magnitude and the angle are wrong')],
    r'$u=\sqrt{6.0^2+9.0^2}=%s$ %s；$\theta=\tan^{-1}\dfrac{9.0}{6.0}=%s$。' % (sf(u), MS, DEG(a)),
    r'$u=\sqrt{6.0^2+9.0^2}=%s$ %s; $\theta=\tan^{-1}\dfrac{9.0}{6.0}=%s$.' % (sf(u), MS, DEG(a))))

# MC10 中：判斷題
Q.append(mc(2,
    r'一個球從水平地面斜向上拋出，然後落回同一水平地面。%s下列哪些陳述是正確的？\\(1) 球的速度的水平分量保持不變。\\(2) 球上升所需的時間等於下降所需的時間。\\(3) 球在最高點時速率為零。' % NA,
    r'A ball is projected obliquely upwards from level ground and lands on the same level ground. %s Which of the following statements are correct?\\(1) The horizontal component of the velocity of the ball remains unchanged.\\(2) The time taken to rise equals the time taken to fall.\\(3) The speed of the ball is zero at the highest point.' % NAE,
    st('12'), [(st('1'), '', ''), (st('13'), '', ''), (st('123'), '', '')],
    r'(1) 水平方向不受力，水平速度不變。(2) 垂直方向以同一加速度先減速後加速，上升及下降的垂直位移相同，所需時間相等。(3) 錯：最高點時速度水平，速率為 $u\cos\theta\neq0$。',
    r'(1) There is no horizontal force, so the horizontal velocity is constant. (2) The vertical motion has the same acceleration and equal vertical displacements up and down, so the times are equal. (3) Wrong: at the top the velocity is horizontal with speed $u\cos\theta\neq0$.'))

# MC11 中：由最高點速率求初速
vt, th = 12, 40
u = vt / cs(th)
Q.append(mc(2,
    r'一個鉛球從地面高度斜向拋出，方向與水平成 40°。鉛球在路徑最高點時的速率為 12 %s。%s鉛球的拋出速率是多少？' % (MS, NA),
    r'A shot is thrown obliquely at 40° to the horizontal. Its speed at the highest point of its path is 12 %s. %s What is the speed of projection?' % (MS, NAE),
    V(u), [(V(vt / sn(th)), '把最高點速率當作垂直分量', 'treated the speed at the top as the vertical component'),
           (V(vt * cs(th)), '應除以 $\\cos40^\\circ$，不是乘', 'should divide by $\\cos40^\\circ$, not multiply'),
           (V(vt, 2), '以為最高點速率等於拋出速率', 'assumed the speed at the top equals the speed of projection')],
    r'最高點速率 = 水平分量：$u\cos40^\circ=12$，$u=%s$ %s。' % (sf(u), MS),
    r'Speed at the top = horizontal component: $u\cos40^\circ=12$, $u=%s$ %s.' % (sf(u), MS)))

# MC12 中：互補角
Q.append(mc(2,
    r'一個水泵把水從地面以某速率射出，方向與水平成 25°，水落在 30 m 外的同一水平地面上。若以相同速率改為與水平成 65° 射出，水的水平射程是多少？%s' % NA,
    r'A pump ejects water from ground level at a certain speed at 25° to the horizontal. The water lands on the same level ground 30 m away. If the water is ejected at the same speed but at 65° to the horizontal, what is the horizontal range? %s' % NAE,
    '30 m', [('15 m', '以為角度加大後射程減半', 'assumed the range is halved'),
             ('60 m', '以為角度加大後射程加倍', 'assumed the range is doubled'),
             (M(30 * math.tan(rad(65)) / math.tan(rad(25))), '以為射程與 $\\tan\\theta$ 成正比', 'assumed the range is proportional to $\\tan\\theta$')],
    r'飛行時間 $t=\dfrac{2u\sin\theta}{g}$，射程 $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$。$\sin(2\times65^\circ)=\sin130^\circ=\sin50^\circ=\sin(2\times25^\circ)$，所以射程相同，仍是 30 m。',
    r'Time of flight $t=\dfrac{2u\sin\theta}{g}$, so the range is $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$. Since $\sin(2\times65^\circ)=\sin130^\circ=\sin50^\circ=\sin(2\times25^\circ)$, the range is the same, 30 m.'))

# MC13 中：速率加倍 → 射程
Q.append(mc(2,
    r'一部發射器把小球從水平地面以速率 $u$、與水平成 $\theta$ 射出，水平射程為 $R$。若射出速率變為 $2u$，而角度不變，新的水平射程是多少？%s' % NA,
    r'A launcher projects a small ball from level ground with speed $u$ at angle $\theta$ to the horizontal. The horizontal range is $R$. If the speed is changed to $2u$ with the same angle, what is the new range? %s' % NAE,
    '$4R$', [('$2R$', '只考慮了水平分量加倍，忽略了飛行時間也加倍', 'only considered the doubled horizontal component, ignoring the doubled time of flight'),
             (r'$\sqrt2R$', r'以為射程與 $\sqrt{u}$ 成正比', r'assumed the range is proportional to $\sqrt{u}$'),
             ('$8R$', '以為水平分量、飛行時間及射程各自加倍後再相乘', 'multiplied three doublings together')],
    r'$u_x$ 加倍，飛行時間 $t=\dfrac{2u\sin\theta}{g}$ 也加倍，$R=u_xt\propto u^2$，所以新射程為 $4R$。',
    r'$u_x$ is doubled and the time of flight $t=\dfrac{2u\sin\theta}{g}$ is also doubled; $R=u_xt\propto u^2$, so the new range is $4R$.'))

# MC14 易：速率加倍 → 飛行時間
Q.append(mc(1,
    r'一個球從水平地面以速率 $u$、與水平成 $\theta$ 拋出，在空中停留了時間 $t$。若以速率 $2u$ 在同一角度拋出，球在空中停留的時間是多少？%s' % NA,
    r'A ball is projected from level ground with speed $u$ at angle $\theta$ to the horizontal and stays in the air for a time $t$. If it is projected at speed $2u$ at the same angle, for how long does it stay in the air? %s' % NAE,
    '$2t$', [('$t$', '飛行時間由垂直分量決定，垂直分量已加倍', 'the time is set by the vertical component, which has doubled'),
             ('$4t$', '與射程混淆（射程 $\\propto u^2$）', 'confused with the range, which is $\\propto u^2$'),
             (r'$\sqrt2t$', '', '')],
    r'$t=\dfrac{2u\sin\theta}{g}\propto u$，所以時間變為 $2t$。',
    r'$t=\dfrac{2u\sin\theta}{g}\propto u$, so the time becomes $2t$.'))

# MC15 中：由上升時間求最大高度
tu = 1.2
H = 0.5 * g * tu ** 2
Q.append(mc(2,
    r'一個足球從水平地面被踢出，1.2 s 後到達最高點。%s足球的最大高度是多少？' % GT,
    r'A football is kicked from level ground and reaches its highest point 1.2 s later. %s What is the maximum height of the football?' % GTE,
    M(H), [(M(g * tu ** 2), '漏了 $\\dfrac12$', 'omitted the factor $\\dfrac12$'),
           (M(0.5 * g * (2 * tu) ** 2), '用了整段飛行時間 2.4 s', 'used the whole time of flight 2.4 s'),
           (M(g * tu), '這是 $u_y$（單位是 m s$^{-1}$），不是高度', 'this is $u_y$ (in m s$^{-1}$), not the height')],
    r'下降段可看成由最高點自由落下 1.2 s：$H=\dfrac12gt^2=\dfrac12(9.81)(1.2)^2=%s$ m。' % sf(H),
    r'The descent is a free fall from the top lasting 1.2 s: $H=\dfrac12gt^2=\dfrac12(9.81)(1.2)^2=%s$ m.' % sf(H)))

# MC16 中：由飛行時間及射程求角度
Tf, R = 3.0, 36
ux = R / Tf
uy = g * Tf / 2
a = math.degrees(math.atan(uy / ux))
Q.append(mc(2,
    r'一個高爾夫練習球從水平地面擊出，3.0 s 後落在 36 m 外的同一水平地面上。%s球被擊出時，速度與水平所成的角是多少？' % GT,
    r'A practice golf ball is hit from level ground and lands on the same level ground 36 m away 3.0 s later. %s At what angle to the horizontal is the ball hit?' % GTE,
    DEG(a), [(DEG(math.degrees(math.atan(g * Tf / ux))), '求 $u_y$ 時用了整段時間 3.0 s 而非 1.5 s', 'used 3.0 s instead of 1.5 s to find $u_y$'),
             (DEG(90 - a), '算出了與垂直所成的角', 'found the angle to the vertical'),
             (DEG(math.degrees(math.atan(uy / (R / 1.5)))), '求 $u_x$ 時錯用了 1.5 s', 'used 1.5 s to find $u_x$')],
    r'$u_x=\dfrac{36}{3.0}=12$ %s；$u_y=g\times1.5=%s$ %s；$\theta=\tan^{-1}\dfrac{%s}{12}=%s$。' % (MS, sf(uy), MS, sf(uy), DEG(a)),
    r'$u_x=\dfrac{36}{3.0}=12$ %s; $u_y=g\times1.5=%s$ %s; $\theta=\tan^{-1}\dfrac{%s}{12}=%s$.' % (MS, sf(uy), MS, sf(uy), DEG(a))))

# MC17 難：最大高度之比
Q.append(mc(3,
    r'兩個相同的球 X 和 Y 從水平地面的同一點以相同速率拋出，X 與水平成 30°，Y 與水平成 60°。%s X 的最大高度與 Y 的最大高度之比是多少？' % NA,
    r'Two identical balls X and Y are projected from the same point on level ground with the same speed, X at 30° and Y at 60° to the horizontal. %s What is the ratio of the maximum height of X to that of Y?' % NAE,
    '1 : 3', [('1 : 2', '以為高度與角度成正比', 'assumed the height is proportional to the angle'),
              (r'1 : $\sqrt3$', '漏了平方：$H\\propto\\sin^2\\theta$', 'missed the square: $H\\propto\\sin^2\\theta$'),
              ('1 : 1', '兩者射程相同，但最大高度不同', 'the ranges are equal but the maximum heights are not')],
    r'$H=\dfrac{u^2\sin^2\theta}{2g}\propto\sin^2\theta$：$\dfrac{\sin^230^\circ}{\sin^260^\circ}=\dfrac{0.25}{0.75}=\dfrac13$。',
    r'$H=\dfrac{u^2\sin^2\theta}{2g}\propto\sin^2\theta$: $\dfrac{\sin^230^\circ}{\sin^260^\circ}=\dfrac{0.25}{0.75}=\dfrac13$.',
    **figs(traj2, 30, 60, 'X', 'Y', '')))

# MC18 中：同一高度兩點
Q.append(mc(2,
    r'一個羽毛球練習用的硬膠球從地面斜向上拋出。P 和 Q 是其路徑上高度相同的兩點，P 在上升段，Q 在下降段。%s球在 P 和 Q 時，下列哪些物理量相同？\\(1) 速率\\(2) 速度的水平分量\\(3) 速度' % NA,
    r'A hard plastic ball is projected obliquely upwards from the ground. P and Q are two points at the same height on its path, P on the way up and Q on the way down. %s Which of the following quantities are the same at P and at Q?\\(1) speed\\(2) horizontal component of velocity\\(3) velocity' % NAE,
    st('12'), [(st('2'), '', ''), (st('23'), '', ''), (st('123'), '', '')],
    r'水平分量不變；同一高度時垂直分量量值相同但方向相反（P 向上、Q 向下），所以速率相同而速度不同。(3) 錯。',
    r'The horizontal component is constant; at the same height the vertical components have equal magnitude but opposite directions (up at P, down at Q). So the speeds are equal but the velocities differ. (3) is wrong.',
    **figs(traj, 50, '$u$', r'$\theta$', pts=[(0.22, 'P'), (0.78, 'Q')])))

# MC19 易：質量
Q.append(mc(1,
    r'一名學生先後以相同的速度（相同速率及方向）從地面拋出一個乒乓球大小的鋼珠及一個同樣大小的木球，鋼珠的質量較大。%s與木球比較，鋼珠的水平射程' % NA,
    r'A student throws, one after the other, a steel ball and a wooden ball of the same size from the ground with the same velocity (same speed and direction). The steel ball has a larger mass. %s Compared with the wooden ball, the horizontal range of the steel ball is' % NAE,
    ('相同', 'the same'), [(('較大', 'larger'), '', ''), (('較小', 'smaller'), '', ''),
                         (('視乎拋出角度而定', 'dependent on the angle of projection'), '', '')],
    r'兩球的加速度都是 $g$，與質量無關；初速度相同，所以運動完全相同，射程相同。',
    r'Both balls have acceleration $g$, independent of mass. With the same initial velocity, their motions are identical, so the ranges are the same.'))

# MC20 易：某時刻的水平位移
u, th, t = 25, 40, 0.80
x = u * cs(th) * t
Q.append(mc(1,
    r'一個球從水平地面以 25 %s 被踢出，方向與水平成 40°。%s 0.80 s 後，球與起點的水平距離是多少？' % (MS, NA),
    r'A ball is kicked from level ground at 25 %s at 40° to the horizontal. %s What is the horizontal distance of the ball from its starting point 0.80 s later?' % (MS, NAE),
    M(x), [(M(u * t, 2), '沒有分解速度', 'the velocity was not resolved'),
           (M(u * sn(th) * t), '用了垂直分量', 'used the vertical component'),
           (M(u * cs(th) * t ** 2), '錯把時間平方', 'squared the time by mistake')],
    r'$x=(u\cos\theta)t=(25\cos40^\circ)(0.80)=%s$ m。' % sf(x),
    r'$x=(u\cos\theta)t=(25\cos40^\circ)(0.80)=%s$ m.' % sf(x)))

# MC21 中：某時刻的垂直位移
u, th, t = 20, 50, 2.0
uy = u * sn(th)
y = uy * t - 0.5 * g * t ** 2
Q.append(mc(2,
    r'一個球從水平地面以 20 %s 拋出，方向與水平成 50°。%s拋出後 2.0 s，球在地面之上的高度是多少？' % (MS, GT),
    r'A ball is projected from level ground at 20 %s at 50° to the horizontal. %s What is the height of the ball above the ground 2.0 s after projection?' % (MS, GTE),
    M(y), [(M(uy * t + 0.5 * g * t ** 2), '把 $\\dfrac12gt^2$ 的正負號弄錯', 'wrong sign for $\\dfrac12gt^2$'),
           (M(uy * t), '漏了重力的影響', 'ignored the effect of gravity'),
           (M(u * t - 0.5 * g * t ** 2), '沒有分解速度', 'the velocity was not resolved')],
    r'$y=(u\sin\theta)t-\dfrac12gt^2=(20\sin50^\circ)(2.0)-\dfrac12(9.81)(2.0)^2=%s$ m。' % sf(y),
    r'$y=(u\sin\theta)t-\dfrac12gt^2=(20\sin50^\circ)(2.0)-\dfrac12(9.81)(2.0)^2=%s$ m.' % sf(y)))

# MC22 中：某水平距離的高度
u, th, X = 15, 45, 10
ux, uy = u * cs(th), u * sn(th)
t = X / ux
y = uy * t - 0.5 * g * t ** 2
t2 = X / u
y2 = uy * t2 - 0.5 * g * t2 ** 2
Q.append(mc(2,
    r'一個球從水平地面以 15 %s 拋出，方向與水平成 45°。%s當球與起點的水平距離為 10 m 時，球在地面之上的高度是多少？' % (MS, GT),
    r'A ball is projected from level ground at 15 %s at 45° to the horizontal. %s What is the height of the ball above the ground when its horizontal distance from the starting point is 10 m?' % (MS, GTE),
    M(y), [(M(y2), '求時間時用了 $\\dfrac{10}{15}$，沒有用水平分量', 'found the time as $\\dfrac{10}{15}$ instead of using the horizontal component'),
           (M(uy * t), '漏了 $\\dfrac12gt^2$', 'omitted $\\dfrac12gt^2$'),
           (M(uy * t + 0.5 * g * t ** 2), '$\\dfrac12gt^2$ 的正負號錯', 'wrong sign for $\\dfrac12gt^2$')],
    r'$u_x=15\cos45^\circ=%s$ %s，$t=\dfrac{10}{%s}=%s$ s；$y=(%s)(%s)-\dfrac12(9.81)(%s)^2=%s$ m。' % (sf(ux), MS, sf(ux), sf(t), sf(uy), sf(t), sf(t), sf(y)),
    r'$u_x=15\cos45^\circ=%s$ %s, $t=\dfrac{10}{%s}=%s$ s; $y=(%s)(%s)-\dfrac12(9.81)(%s)^2=%s$ m.' % (sf(ux), MS, sf(ux), sf(t), sf(uy), sf(t), sf(t), sf(y))))

# MC23 中：噴泉出口速率
H, th = 1.8, 60
uy = math.sqrt(2 * g * H)
u = uy / sn(th)
Q.append(mc(2,
    r'一個噴泉的噴嘴位於水面，把水以與水平成 60° 的方向噴出。水柱上升到水面之上 1.8 m 的最大高度。%s水離開噴嘴時的速率是多少？' % GT,
    r'The nozzle of a fountain is at the water surface. It ejects water at 60° to the horizontal, and the water reaches a maximum height of 1.8 m above the surface. %s What is the speed of the water when it leaves the nozzle?' % GTE,
    V(u), [(V(uy), '這只是垂直分量', 'this is only the vertical component'),
           (V(uy / cs(th)), '應除以 $\\sin60^\\circ$，不是 $\\cos60^\\circ$', 'should divide by $\\sin60^\\circ$, not $\\cos60^\\circ$'),
           (V(math.sqrt(g * H) / sn(th)), '求 $u_y$ 時漏了 2', 'omitted the factor 2 when finding $u_y$')],
    r'$u_y=\sqrt{2gH}=\sqrt{2(9.81)(1.8)}=%s$ %s；$u=\dfrac{u_y}{\sin60^\circ}=%s$ %s。' % (sf(uy), MS, sf(u), MS),
    r'$u_y=\sqrt{2gH}=\sqrt{2(9.81)(1.8)}=%s$ %s; $u=\dfrac{u_y}{\sin60^\circ}=%s$ %s.' % (sf(uy), MS, sf(u), MS)))

# MC24 難：射程等於最大高度的角度
a = math.degrees(math.atan(4))
Q.append(mc(3,
    r'一個球從水平地面斜向拋出，落回同一水平地面。%s若球的水平射程等於它的最大高度，拋出方向與水平所成的角是多少？' % NA,
    r'A ball is projected obliquely from level ground and lands on the same level ground. %s If the horizontal range of the ball equals its maximum height, what is the angle of projection above the horizontal?' % NAE,
    DEG(a), [('45.0°', '45° 時射程最大，但射程是最大高度的 4 倍', 'at 45° the range is maximum but equals 4 times the maximum height'),
             (DEG(math.degrees(math.atan(2))), '漏了因子：誤用 $R=2H/\\tan\\theta$', 'missed a factor: used $R=2H/\\tan\\theta$'),
             (DEG(math.degrees(math.atan(0.25))), '把比例倒轉', 'inverted the ratio')],
    r'由 $0=(u\sin\theta)^2-2gH$ 得 $H=\dfrac{u^2\sin^2\theta}{2g}$；飛行時間 $t=\dfrac{2u\sin\theta}{g}$，$R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}$，所以 $\dfrac{R}{H}=\dfrac{4}{\tan\theta}$。$R=H$ 時 $\tan\theta=4$，$\theta=%s$。' % DEG(a),
    r'From $0=(u\sin\theta)^2-2gH$, $H=\dfrac{u^2\sin^2\theta}{2g}$; the time of flight is $t=\dfrac{2u\sin\theta}{g}$, so $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}$. Hence $\dfrac{R}{H}=\dfrac{4}{\tan\theta}$. For $R=H$, $\tan\theta=4$, $\theta=%s$.' % DEG(a)))

# MC25 易：水平速度
Q.append(mc(1,
    r'一個球從地面斜向上踢出。%s在球飛行期間，它的速度的水平分量' % NA,
    r'A ball is kicked obliquely upwards from the ground. %s During the flight, the horizontal component of its velocity' % NAE,
    ('保持不變', 'remains constant'),
    [(('先減小，在最高點為零，然後增大', 'decreases to zero at the highest point and then increases'), '這是垂直分量的量值的變化', 'this describes the magnitude of the vertical component'),
     (('一直減小', 'decreases all the time'), '水平方向沒有力', 'there is no horizontal force'),
     (('先減小，然後增大', 'decreases and then increases'), '水平方向沒有力', 'there is no horizontal force')],
    r'忽略空氣阻力，球只受垂直向下的重力，水平方向沒有力，水平速度保持不變。',
    r'With air resistance neglected, the only force is gravity, acting vertically. There is no horizontal force, so the horizontal velocity is constant.'))

# MC26 中：垂直速度–時間圖描述
Q.append(mc(2,
    r'一個球從水平地面斜向上拋出，在時間 $T$ 落回同一水平地面。取向上為正。%s下列哪一項最能描述球的垂直速度–時間圖？' % NA,
    r'A ball is projected obliquely upwards from level ground and returns to the same level ground at time $T$. Take upwards as positive. %s Which of the following best describes the vertical velocity–time graph of the ball?' % NAE,
    ('一條斜率為 $-g$ 的直線，在 $t=\\dfrac{T}{2}$ 時穿過時間軸', 'a straight line of slope $-g$ crossing the time axis at $t=\\dfrac{T}{2}$'),
    [(('一條水平直線', 'a horizontal straight line'), '這是水平速度–時間圖', 'this is the horizontal velocity–time graph'),
     (('一條斜率為 $-g$ 的直線，在 $t=T$ 時穿過時間軸', 'a straight line of slope $-g$ crossing the time axis at $t=T$'), '垂直速度在最高點（$t=T/2$）為零', 'the vertical velocity is zero at the top ($t=T/2$)'),
     (('一條斜率逐漸變小的曲線', 'a curve with decreasing slope'), '加速度不變，所以是直線', 'the acceleration is constant, so the graph is a straight line')],
    r'$v_y=u_y-gt$，是斜率 $-g$ 的直線；$v_y=0$ 在最高點，即 $t=\dfrac{T}{2}$。',
    r'$v_y=u_y-gt$ is a straight line of slope $-g$; $v_y=0$ at the top, i.e. at $t=\dfrac{T}{2}$.'))

# MC27 難：兩球飛行時間之比
r = sn(25) / sn(65)
Q.append(mc(3,
    r'兩個小球 P 和 Q 同時從水平地面的同一點以相同速率射出，P 與水平成 25°，Q 與水平成 65°。%s P 的飛行時間與 Q 的飛行時間之比是多少？' % NA,
    r'Two small balls P and Q are launched at the same time from the same point on level ground with the same speed, P at 25° and Q at 65° to the horizontal. %s What is the ratio of the time of flight of P to that of Q?' % NAE,
    '1 : %s' % sf(1 / r), [('%s : 1' % sf(1 / r), '比例倒轉', 'ratio inverted'),
                           ('1 : 1', '兩球射程相同，但飛行時間不同', 'the ranges are equal but the times of flight are not'),
                           ('1 : %s' % sf(1 / r ** 2), '用了 $\\sin^2\\theta$，那是最大高度之比', 'used $\\sin^2\\theta$, which gives the ratio of maximum heights')],
    r'$t=\dfrac{2u\sin\theta}{g}\propto\sin\theta$：$\dfrac{\sin25^\circ}{\sin65^\circ}=\dfrac{1}{%s}$。' % sf(1 / r),
    r'$t=\dfrac{2u\sin\theta}{g}\propto\sin\theta$: $\dfrac{\sin25^\circ}{\sin65^\circ}=\dfrac{1}{%s}$.' % sf(1 / r)))

# MC28 中：最高點的動能
m, u, th = 0.45, 20, 30
K = 0.5 * m * (u * cs(th)) ** 2
Q.append(mc(2,
    r'一個質量 0.45 kg 的足球從地面以 20 %s 被踢出，方向與水平成 30°。%s足球在最高點時的動能是多少？' % (MS, NA),
    r'A football of mass 0.45 kg is kicked from the ground at 20 %s at 30° to the horizontal. %s What is the kinetic energy of the football at its highest point?' % (MS, NAE),
    U(K, 3, 'J'), [('0 J', '最高點速度不為零', 'the velocity at the top is not zero'),
                   (U(0.5 * m * u ** 2, 2, 'J'), '這是踢出時的動能', 'this is the kinetic energy at the start'),
                   (U(0.5 * m * (u * sn(th)) ** 2, 3, 'J'), '用了垂直分量', 'used the vertical component')],
    r'最高點速率 $=u\cos30^\circ=%s$ %s；$KE=\dfrac12(0.45)(%s)^2=%s$ J。' % (sf(u * cs(th)), MS, sf(u * cs(th)), sf(K)),
    r'Speed at the top $=u\cos30^\circ=%s$ %s; $KE=\dfrac12(0.45)(%s)^2=%s$ J.' % (sf(u * cs(th)), MS, sf(u * cs(th)), sf(K))))

# MC29 難：某高度的速率（能量）
u, h = 15, 3.0
v = math.sqrt(u ** 2 - 2 * g * h)
Q.append(mc(3,
    r'一塊石子從地面以 15 %s 斜向上拋出，方向與水平成 55°。%s當石子在地面之上 3.0 m 時，它的速率是多少？' % (MS, GT),
    r'A stone is thrown obliquely upwards from the ground at 15 %s at 55° to the horizontal. %s What is the speed of the stone when it is 3.0 m above the ground?' % (MS, GTE),
    V(v), [(V(math.sqrt(u ** 2 + 2 * g * h)), '正負號錯：石子上升了，速率應減小', 'wrong sign: the stone has risen, so its speed decreases'),
           (V(math.sqrt(u ** 2 - g * h)), '漏了 2', 'omitted the factor 2'),
           (V(math.sqrt((u * sn(55)) ** 2 - 2 * g * h)), '只計算了垂直分量，漏了水平分量', 'found only the vertical component, ignoring the horizontal component')],
    r'能量守恆（或分量合成）：$v^2=u^2-2gh=15^2-2(9.81)(3.0)$，$v=%s$ %s。速率與拋出角無關。' % (sf(v), MS),
    r'By conservation of energy (or combining components): $v^2=u^2-2gh=15^2-2(9.81)(3.0)$, $v=%s$ %s. The speed does not depend on the angle.' % (sf(v), MS)))

# MC30 難：由飛行時間求最大高度
Tf, R = 2.4, 30
H = g * Tf ** 2 / 8
Q.append(mc(3,
    r'一個沙包從水平地面斜向拋出，2.4 s 後落在 30 m 外的同一水平地面上。%s沙包的最大高度是多少？' % GT,
    r'A beanbag is thrown obliquely from level ground and lands on the same level ground 30 m away after 2.4 s. %s What is the maximum height of the beanbag?' % GTE,
    M(H), [(M(g * Tf ** 2 / 2), '用了整段飛行時間 2.4 s 計算落下高度', 'used the whole time 2.4 s for the fall'),
           (M(g * Tf ** 2 / 4), '用 $H=g(1.2)^2$，漏了 $\\dfrac12$', 'used $H=g(1.2)^2$, omitting $\\dfrac12$'),
           (M((R / Tf) ** 2 / (2 * g)), '把水平分量當作垂直分量', 'treated the horizontal component as the vertical component')],
    r'上升時間 $=1.2$ s；$H=\dfrac12g(1.2)^2=%s$ m（射程 30 m 不需用）。' % sf(H),
    r'Time to rise $=1.2$ s; $H=\dfrac12g(1.2)^2=%s$ m (the range 30 m is not needed).' % sf(H)))

# MC31 易：最大射程的角度
Q.append(mc(1,
    r'一部發射器以固定速率從水平地面射出小球。%s拋出方向與水平成多少度時，小球在水平地面上的射程最大？' % NA,
    r'A launcher projects a small ball from level ground at a fixed speed. %s At what angle to the horizontal should the ball be launched to give the maximum range on level ground?' % NAE,
    '45°', [('30°', '$\\sin60^\\circ<1$，射程不是最大', '$\\sin60^\\circ<1$, not the maximum range'), ('60°', '與 30° 射程相同，$\\sin120^\\circ<1$', 'same range as 30°, $\\sin120^\\circ<1$'), ('90°', '90° 時水平速度為零，射程為零', 'at 90° the horizontal velocity is zero and so is the range')],
    r'飛行時間 $t=\dfrac{2u\sin\theta}{g}$，射程 $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$，$\sin2\theta=1$ 時最大，即 $\theta=45^\circ$。',
    r'Time of flight $t=\dfrac{2u\sin\theta}{g}$, so the range is $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$, which is maximum when $\sin2\theta=1$, i.e. $\theta=45^\circ$.'))

# MC32 中：45° 射程
u = 14
R = u ** 2 / g
Q.append(mc(2,
    r'消防員把水喉的噴嘴放在地面，水以 14 %s 射出，方向與水平成 45°。%s水落在同一水平地面上與噴嘴相距多遠？' % (MS, GT),
    r'A firefighter places a nozzle on the ground. Water leaves at 14 %s at 45° to the horizontal. %s How far from the nozzle does the water land on the same level ground?' % (MS, GTE),
    M(R), [(M(R / 2), '只用了上升時間', 'used only the time of ascent'),
           (M(2 * R), '水平方向用了 $u$ 而非 $u\\cos45^\\circ$', 'used $u$ instead of $u\\cos45^\\circ$ horizontally'),
           (M(R * sn(45)), '用了 $R=\\dfrac{u^2\\sin\\theta}{g}$', 'used $R=\\dfrac{u^2\\sin\\theta}{g}$')],
    r'$t=\dfrac{2(14\sin45^\circ)}{9.81}$，$R=(14\cos45^\circ)t=\dfrac{14^2}{9.81}=%s$ m。' % sf(R),
    r'$t=\dfrac{2(14\sin45^\circ)}{9.81}$, $R=(14\cos45^\circ)t=\dfrac{14^2}{9.81}=%s$ m.' % sf(R)))

# MC33 中：由射程及時間求速率
R, Tf = 120, 4.0
ux = R / Tf
uy = g * Tf / 2
u = math.hypot(ux, uy)
Q.append(mc(2,
    r'一個高爾夫球從水平地面擊出，4.0 s 後落在 120 m 外的同一水平地面上。%s球被擊出時的速率是多少？' % GT,
    r'A golf ball is hit from level ground and lands on the same level ground 120 m away 4.0 s later. %s What is the speed of the ball when it is hit?' % GTE,
    V(u), [(V(math.hypot(ux, g * Tf)), '求 $u_y$ 時用了 4.0 s，應用 2.0 s', 'used 4.0 s instead of 2.0 s to find $u_y$'),
           (V(ux), '這只是水平分量', 'this is only the horizontal component'),
           (V(ux + uy), '把兩個分量直接相加', 'the two components were simply added')],
    r'$u_x=\dfrac{120}{4.0}=30$ %s；$u_y=g(2.0)=%s$ %s；$u=\sqrt{30^2+%s^2}=%s$ %s。' % (MS, sf(uy), MS, sf(uy), sf(u), MS),
    r'$u_x=\dfrac{120}{4.0}=30$ %s; $u_y=g(2.0)=%s$ %s; $u=\sqrt{30^2+%s^2}=%s$ %s.' % (MS, sf(uy), MS, sf(uy), sf(u), MS)))

# MC34 易：最高點的判斷題
Q.append(mc(1,
    r'一個膠球從地面斜向拋出。%s下列有關它在最高點的陳述，哪些是正確的？\\(1) 速度的垂直分量為零。\\(2) 它的動能是整段飛行中最小的。\\(3) 它的加速度為零。' % NA,
    r'A plastic ball is thrown obliquely from the ground. %s Which of the following statements about the ball at its highest point are correct?\\(1) The vertical component of its velocity is zero.\\(2) Its kinetic energy is the smallest during the whole flight.\\(3) Its acceleration is zero.' % NAE,
    st('12'), [(st('1'), '', ''), (st('13'), '', ''), (st('123'), '', '')],
    r'(1) 對。(2) 對：速率在最高點最小（只剩水平分量），動能最小但不為零。(3) 錯：加速度一直是 $g$ 向下。',
    r'(1) Correct. (2) Correct: the speed is smallest at the top (only the horizontal component remains), so KE is minimum but not zero. (3) Wrong: the acceleration is always $g$ downwards.'))

# MC35 中：垂直速度為 3.0 m/s 向下的時刻
u, th, vd = 15, 30, 3.0
uy = u * sn(th)
t = (uy + vd) / g
Q.append(mc(2,
    r'一個球從水平地面以 15 %s 拋出，方向與水平成 30°。%s拋出後多久，球的垂直速度為 3.0 %s 向下？' % (MS, GT, MS),
    r'A ball is projected from level ground at 15 %s at 30° to the horizontal. %s How long after projection is the vertical velocity of the ball 3.0 %s downwards?' % (MS, GTE, MS),
    SEC(t), [(SEC((uy - vd) / g), '把 3.0 %s 當作向上' % MS, 'treated 3.0 %s as upwards' % MS),
             (SEC(uy / g), '這是到達最高點的時間', 'this is the time to reach the top'),
             (SEC((u + vd) / g), '沒有分解速度', 'the velocity was not resolved')],
    r'取向上為正：$-3.0=7.5-9.81t$，$t=\dfrac{10.5}{9.81}=%s$ s。' % sf(t),
    r'Taking upwards as positive: $-3.0=7.5-9.81t$, $t=\dfrac{10.5}{9.81}=%s$ s.' % sf(t)))

# MC36 難：某時刻速度方向
u, th, t = 20, 60, 0.50
ux, uy = u * cs(th), u * sn(th)
vy = uy - g * t
a = math.degrees(math.atan(vy / ux))
vy2 = uy - 0.5 * g * t
Q.append(mc(3,
    r'一個水球從水平地面以 20 %s 拋出，方向與水平成 60°。%s拋出後 0.50 s，水球的速度與水平所成的角是多少？' % (MS, GT),
    r'A water balloon is thrown from level ground at 20 %s at 60° to the horizontal. %s What is the angle between the velocity of the balloon and the horizontal 0.50 s after it is thrown?' % (MS, GTE),
    DEG(a), [('60.0°', '速度方向會改變', 'the direction of velocity changes'),
             (DEG(math.degrees(math.atan(vy2 / ux))), '用了 $v_y=u_y-\\dfrac12gt$', 'used $v_y=u_y-\\dfrac12gt$'),
             (DEG(90 - a), '算出了與垂直所成的角', 'found the angle to the vertical')],
    r'$u_x=10.0$ %s；$v_y=20\sin60^\circ-9.81(0.50)=%s$ %s；$\tan\alpha=\dfrac{%s}{10.0}$，$\alpha=%s$。' % (MS, sf(vy), MS, sf(vy), DEG(a)),
    r'$u_x=10.0$ %s; $v_y=20\sin60^\circ-9.81(0.50)=%s$ %s; $\tan\alpha=\dfrac{%s}{10.0}$, $\alpha=%s$.' % (MS, sf(vy), MS, sf(vy), DEG(a))))

# MC37 中：月球
Q.append(mc(2,
    r'一名太空人在月球表面以某速度斜向拋出一塊石，水平射程為 $R$。月球表面的重力加速度約為地球的 $\dfrac16$。若在地球的水平地面上以相同速度拋出同一塊石，射程約為多少？%s' % NA,
    r'An astronaut throws a rock obliquely on the surface of the Moon with a certain velocity, and the horizontal range is $R$. The acceleration due to gravity on the Moon is about $\dfrac16$ of that on the Earth. If the same rock is thrown with the same velocity on level ground on the Earth, what is the range approximately? %s' % NAE,
    r'$\dfrac{R}{6}$', [(r'$\dfrac{R}{36}$', '以為射程與 $g^2$ 成反比', 'assumed the range is inversely proportional to $g^2$'),
                        (r'$6R$', '比例倒轉', 'the ratio was inverted'),
                        (r'$\dfrac{R}{\sqrt6}$', r'以為射程與 $\sqrt{g}$ 成反比', r'assumed the range is inversely proportional to $\sqrt{g}$')],
    r'飛行時間 $t=\dfrac{2u\sin\theta}{g}$，射程 $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}\propto\dfrac1g$。地球的 $g$ 是月球的 6 倍，所以射程是 $\dfrac{R}{6}$。',
    r'Time of flight $t=\dfrac{2u\sin\theta}{g}$, so the range is $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}\propto\dfrac1g$. $g$ on the Earth is 6 times that on the Moon, so the range is $\dfrac{R}{6}$.'))

# MC38 難：兩個角度
u, R = 22, 40
s2 = R * g / u ** 2
a1 = math.degrees(math.asin(s2)) / 2
a2 = 90 - a1
A1 = math.degrees(math.asin(s2))
Q.append(mc(3,
    r'一部網球發球機放在水平地面上，以 22 %s 的速率射出網球。要令網球落在 40 m 外的同一水平地面上，可用哪兩個拋出角（與水平所成的角）？%s' % (MS, GT),
    r'A tennis ball machine on level ground launches balls at 22 %s. For a ball to land on the same level ground 40 m away, which two angles of projection (above the horizontal) can be used? %s' % (MS, GTE),
    ('%s 和 %s' % (DEG(a1), DEG(a2)), '%s and %s' % (DEG(a1), DEG(a2))),
    [(('%s 和 %s' % (DEG(A1), DEG(180 - A1)), '%s and %s' % (DEG(A1), DEG(180 - A1))), '求出 $2\\theta$ 後忘了除以 2', 'forgot to halve $2\\theta$'),
     (('%s 和 %s' % (DEG(a1), DEG(180 - a1)), '%s and %s' % (DEG(a1), DEG(180 - a1))), '另一解應為 $90^\\circ-\\theta$，不是 $180^\\circ-\\theta$', 'the other solution is $90^\\circ-\\theta$, not $180^\\circ-\\theta$'),
     (('只有 45.0°', '45.0° only'), '45° 時射程最大，大於 40 m', 'at 45° the range is the maximum, greater than 40 m')],
    r'飛行時間 $t=\dfrac{2u\sin\theta}{g}$，射程 $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$，所以 $\sin2\theta=\dfrac{Rg}{u^2}=\dfrac{40(9.81)}{22^2}=%s$，$2\theta=%s$ 或 $%s$，$\theta=%s$ 或 $%s$。' % (sf(s2), DEG(2 * a1), DEG(180 - 2 * a1), DEG(a1), DEG(a2)),
    r'Time of flight $t=\dfrac{2u\sin\theta}{g}$, so the range is $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$. Hence $\sin2\theta=\dfrac{Rg}{u^2}=\dfrac{40(9.81)}{22^2}=%s$, $2\theta=%s$ or $%s$, $\theta=%s$ or $%s$.' % (sf(s2), DEG(2 * a1), DEG(180 - 2 * a1), DEG(a1), DEG(a2))))

# MC39 中：30° 改為 45° 射程比例
r1 = 1 / sn(60)
Q.append(mc(2,
    r'一個球從水平地面以速率 $u$、與水平成 30° 拋出，射程為 $R$。若速率不變，改為與水平成 45° 拋出，新射程是多少？%s' % NA,
    r'A ball is projected from level ground with speed $u$ at 30° to the horizontal, and its range is $R$. If it is projected with the same speed at 45° to the horizontal, what is the new range? %s' % NAE,
    '%s$R$' % sf(r1), [('1.50$R$', '以為射程與角度成正比', 'assumed the range is proportional to the angle'),
                      ('%s$R$' % sf(sn(45) / sn(30)), '用了 $\\sin\\theta$ 之比', 'used the ratio of $\\sin\\theta$'),
                      ('%s$R$' % sf(math.tan(rad(45)) / math.tan(rad(30))), '用了 $\\tan\\theta$ 之比', 'used the ratio of $\\tan\\theta$')],
    r'飛行時間 $t=\dfrac{2u\sin\theta}{g}$，射程 $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$，速率不變時 $R\propto\sin2\theta$：$\dfrac{\sin90^\circ}{\sin60^\circ}=%s$，新射程 $=%s R$。' % (sf(r1), sf(r1)),
    r'Time of flight $t=\dfrac{2u\sin\theta}{g}$, so the range is $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$; with the same speed $R\propto\sin2\theta$: $\dfrac{\sin90^\circ}{\sin60^\circ}=%s$, new range $=%s R$.' % (sf(r1), sf(r1))))

# MC40 易：水平加速度
Q.append(mc(1,
    r'一名教練用球拍把一個硬膠球以與水平成 $\theta$ 的方向斜向上打出。%s硬膠球在空中時，它的加速度的水平分量是多少？' % GT,
    r'A coach hits a hard plastic ball upwards at an angle $\theta$ to the horizontal with a racket. %s While the ball is in the air, what is the horizontal component of its acceleration?' % GTE,
    '0', [('9.81 %s' % MS2, '這是垂直分量', 'this is the vertical component'),
          ('9.81$\\cos\\theta$ %s' % MS2, '重力沒有水平分量，不需分解', 'gravity has no horizontal component'),
          ('9.81$\\sin\\theta$ %s' % MS2, '重力沒有水平分量，不需分解', 'gravity has no horizontal component')],
    r'重力垂直向下，水平方向沒有力，所以水平加速度為零。',
    r'Gravity acts vertically downwards; there is no horizontal force, so the horizontal acceleration is zero.'))

# MC41 難：50° 與 40° 判斷題
Q.append(mc(3,
    r'兩個相同的球從水平地面的同一點以相同速率拋出，球 X 與水平成 50°，球 Y 與水平成 40°，兩球都落回同一水平地面。%s下列哪些陳述是正確的？\\(1) 兩球的水平射程相同。\\(2) X 的飛行時間較長。\\(3) X 在最高點的速率較大。' % NA,
    r'Two identical balls are projected from the same point on level ground with the same speed. Ball X is at 50° and ball Y at 40° to the horizontal. Both land on the same level ground. %s Which of the following statements are correct?\\(1) The two balls have the same horizontal range.\\(2) X has a longer time of flight.\\(3) X has a larger speed at its highest point.' % NAE,
    st('12'), [(st('1'), '', ''), (st('13'), '', ''), (st('23'), '', '')],
    r'(1) 50° 與 40° 互為餘角，$\sin100^\circ=\sin80^\circ$，射程相同。(2) $t\propto\sin\theta$，X 較長。(3) 錯：最高點速率 $=u\cos\theta$，$\cos50^\circ<\cos40^\circ$，X 較小。',
    r'(1) 50° and 40° are complementary; $\sin100^\circ=\sin80^\circ$, so the ranges are equal. (2) $t\propto\sin\theta$, so X takes longer. (3) Wrong: speed at the top $=u\cos\theta$ and $\cos50^\circ<\cos40^\circ$, so X is slower there.'))

# MC42 中：由飛行時間求垂直分量
Tf = 2.6
uy = g * Tf / 2
Q.append(mc(2,
    r'一個藤球從水平地面被踢起，2.6 s 後落回同一水平地面。%s藤球初速度的垂直分量是多少？' % GT,
    r'A rattan ball is kicked up from level ground and lands on the same level ground 2.6 s later. %s What is the vertical component of the initial velocity of the ball?' % GTE,
    V(uy), [(V(g * Tf), '用了整段時間 2.6 s，應用 1.3 s', 'used the whole time 2.6 s instead of 1.3 s'),
            (V(g * Tf / 4), '多除了 2', 'divided by 2 once too often'),
            (V(0.5 * g * (Tf / 2) ** 2), '用了 $\\dfrac12gt^2$，那是高度', 'used $\\dfrac12gt^2$, which is a height')],
    r'上升時間 $=1.3$ s，$0=u_y-g(1.3)$，$u_y=%s$ %s。' % (sf(uy), MS),
    r'Time to rise $=1.3$ s, $0=u_y-g(1.3)$, $u_y=%s$ %s.' % (sf(uy), MS)))

# MC43 中：由 H 及 R 求角度
H, R = 5.0, 20
a = math.degrees(math.atan(4 * H / R))
Q.append(mc(2,
    r'下圖顯示一個從水平地面拋出的球的路徑。球的最大高度為 5.0 m，水平射程為 20 m。%s球的拋出方向與水平所成的角 $\theta$ 是多少？' % NA,
    r'The figure shows the path of a ball projected from level ground. The maximum height of the ball is 5.0 m and its horizontal range is 20 m. %s What is the angle of projection $\theta$ above the horizontal?' % NAE,
    DEG(a), [(DEG(math.degrees(math.atan(H / R))), '用了 $\\tan\\theta=\\dfrac{H}{R}$', 'used $\\tan\\theta=\\dfrac{H}{R}$'),
             (DEG(math.degrees(math.atan(2 * H / R))), '用了 $\\tan\\theta=\\dfrac{H}{R/2}$，即把路徑當作直線', 'used $\\tan\\theta=\\dfrac{H}{R/2}$, treating the path as straight lines'),
             (DEG(math.degrees(math.atan(R / H))), '用了 $\\tan\\theta=\\dfrac{R}{H}$', 'used $\\tan\\theta=\\dfrac{R}{H}$')],
    r'$\dfrac{R}{H}=\dfrac{4}{\tan\theta}$，$\tan\theta=\dfrac{4(5.0)}{20}=1$，$\theta=45.0^\circ$。（或：上升時間 $t_1=\sqrt{2H/g}$，$u_y=gt_1$，$u_x=\dfrac{R}{2t_1}$，$\tan\theta=\dfrac{u_y}{u_x}=\dfrac{4H}{R}$。）',
    r'$\dfrac{R}{H}=\dfrac{4}{\tan\theta}$, $\tan\theta=\dfrac{4(5.0)}{20}=1$, $\theta=45.0^\circ$. (Or: time to rise $t_1=\sqrt{2H/g}$, $u_y=gt_1$, $u_x=\dfrac{R}{2t_1}$, $\tan\theta=\dfrac{u_y}{u_x}=\dfrac{4H}{R}$.)',
    **figs(traj, 45, '$u$', r'$\theta$', Rlab='20 m', Hlab='5.0 m')))

# MC44 中：落地速度
Q.append(mc(2,
    r'一個球從水平地面以 18 %s 拋出，方向在水平之上 40°，然後落回同一水平地面。%s球落地時的速度是多少？' % (MS, NA),
    r'A ball is projected from level ground at 18 %s at 40° above the horizontal and lands on the same level ground. %s What is the velocity of the ball just before it lands?' % (MS, NAE),
    ('18 %s，在水平之下 40°' % MS, '18 %s at 40° below the horizontal' % MS),
    [(('18 %s，在水平之下 50°' % MS, '18 %s at 50° below the horizontal' % MS), '50° 是與垂直所成的角', '50° is the angle to the vertical'),
     (('%s，水平' % V(18 * cs(40)), '%s, horizontal' % V(18 * cs(40))), '這是最高點的速度', 'this is the velocity at the top'),
     (('%s，在水平之下 40°' % V(18 * cs(40) + 18 * sn(40)), '%s at 40° below the horizontal' % V(18 * cs(40) + 18 * sn(40))), '把分量直接相加', 'the components were simply added')],
    r'水平分量不變；落回同一高度時垂直分量量值不變而方向向下。所以落地速率為 18 %s，方向在水平之下 40°。' % MS,
    r'The horizontal component is unchanged; back at the same level, the vertical component has the same magnitude but points downwards. So the speed is 18 %s at 40° below the horizontal.' % MS))

# MC45 易：軌跡形狀
Q.append(mc(1,
    r'一個球從地面斜向拋出。%s站在地面的觀察者看到球在空中的路徑是哪一種形狀？' % NA,
    r'A ball is projected obliquely from the ground. %s What is the shape of the path of the ball seen by an observer standing on the ground?' % NAE,
    ('拋物線', 'a parabola'), [(('直線', 'a straight line'), '球有垂直加速度，路徑會彎曲', 'the ball accelerates vertically, so the path curves'),
                             (('圓弧', 'an arc of a circle'), '', ''),
                             (('先直線上升，然後垂直落下', 'a straight rise followed by a vertical fall'), '水平速度一直不變', 'the horizontal velocity stays constant')],
    r'水平位移 $x\propto t$，垂直位移 $y=u_yt-\dfrac12gt^2$，所以 $y$ 是 $x$ 的二次函數，路徑是拋物線。',
    r'$x\propto t$ and $y=u_yt-\dfrac12gt^2$, so $y$ is a quadratic function of $x$ and the path is a parabola.'))

# MC46 難：所需速率
R, th = 50, 35
u = math.sqrt(R * g / math.sin(2 * rad(th)))
Q.append(mc(3,
    r'一名學生想用投石器把一個水球從水平地面拋到 50 m 外的同一水平地面上，拋出方向與水平成 35°。%s水球的拋出速率應是多少？' % GT,
    r'A student wants to use a catapult to throw a water balloon from level ground so that it lands on the same level ground 50 m away. The angle of projection is 35° to the horizontal. %s What should be the speed of projection?' % GTE,
    V(u), [(V(math.sqrt(R * g)), '以為 45° 的公式 $R=\\dfrac{u^2}{g}$ 也適用', 'assumed $R=\\dfrac{u^2}{g}$ (valid only at 45°)'),
           (V(math.sqrt(R * g / sn(th))), '誤用 $R=\\dfrac{u^2\\sin\\theta}{g}$', 'used $R=\\dfrac{u^2\\sin\\theta}{g}$'),
           (V(math.sqrt(R * g / (2 * math.sin(2 * rad(th))))), '誤用 $R=\\dfrac{2u^2\\sin2\\theta}{g}$（多了因子 2）', 'used $R=\\dfrac{2u^2\\sin2\\theta}{g}$ (an extra factor of 2)')],
    r'飛行時間 $t=\dfrac{2u\sin\theta}{g}$，射程 $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$：$u=\sqrt{\dfrac{50(9.81)}{\sin70^\circ}}=%s$ %s。' % (sf(u), MS),
    r'Time of flight $t=\dfrac{2u\sin\theta}{g}$, so the range is $R=(u\cos\theta)t=\dfrac{2u^2\sin\theta\cos\theta}{g}=\dfrac{u^2\sin2\theta}{g}$: $u=\sqrt{\dfrac{50(9.81)}{\sin70^\circ}}=%s$ %s.' % (sf(u), MS)))

# MC47 中：到達最高點時的水平距離
u, th = 18, 55
ux, uy = u * cs(th), u * sn(th)
tu = uy / g
x = ux * tu
Q.append(mc(2,
    r'一個沙灘球從水平地面以 18 %s 拋出，方向與水平成 55°。%s球到達最高點時，與拋出點的水平距離是多少？' % (MS, GT),
    r'A beach ball is thrown from level ground at 18 %s at 55° to the horizontal. %s When the ball reaches its highest point, what is its horizontal distance from the point of projection?' % (MS, GTE),
    M(x), [(M(2 * x), '這是整個射程', 'this is the whole range'),
           (M(uy * tu), '水平方向用了 $u\\sin\\theta$', 'used $u\\sin\\theta$ horizontally'),
           (M(u * tu), '水平方向用了 $u$', 'used $u$ horizontally')],
    r'$t=\dfrac{18\sin55^\circ}{9.81}=%s$ s；$x=(18\cos55^\circ)(%s)=%s$ m。' % (sf(tu), sf(tu), sf(x)),
    r'$t=\dfrac{18\sin55^\circ}{9.81}=%s$ s; $x=(18\cos55^\circ)(%s)=%s$ m.' % (sf(tu), sf(tu), sf(x))))

# MC48 中：某時刻的垂直速度
u, th, t = 24, 40, 1.5
vy = u * sn(th) - g * t
assert vy > 0
Q.append(mc(2,
    r'一個球從水平地面以 24 %s 拋出，方向與水平成 40°。%s拋出後 1.5 s，球的速度的垂直分量是多少？' % (MS, GT),
    r'A ball is projected from level ground at 24 %s at 40° to the horizontal. %s What is the vertical component of the velocity of the ball 1.5 s after projection?' % (MS, GTE),
    ('%s（向上）' % V(vy, 2), '%s (upwards)' % V(vy, 2)),
    [(('%s（向下）' % V(vy, 2), '%s (downwards)' % V(vy, 2)), '方向判斷錯：$v_y>0$，球仍在上升', 'wrong direction: $v_y>0$, the ball is still rising'),
     (('%s（向上）' % V(u * sn(th) + g * t), '%s (upwards)' % V(u * sn(th) + g * t)), '$gt$ 的正負號錯', 'wrong sign for $gt$'),
     (('%s（向上）' % V(u - g * t), '%s (upwards)' % V(u - g * t)), '沒有分解速度', 'the velocity was not resolved')],
    r'$v_y=24\sin40^\circ-9.81(1.5)=%s-%s=%s$ %s（正值，向上）。' % (sf(u * sn(th)), sf(g * t), sf(vy, 2), MS),
    r'$v_y=24\sin40^\circ-9.81(1.5)=%s-%s=%s$ %s (positive, upwards).' % (sf(u * sn(th)), sf(g * t), sf(vy, 2), MS)))

# MC49 難：由最高點資料求拋出速率
tu, x = 1.0, 8.0
ux, uy = x / tu, g * tu
u = math.hypot(ux, uy)
Q.append(mc(3,
    r'一個小球從水平地面射出，射出後 1.0 s 到達最高點，此時它與射出點的水平距離為 8.0 m。%s小球的射出速率是多少？' % GT,
    r'A small ball is launched from level ground. It reaches its highest point 1.0 s after launch, when its horizontal distance from the launch point is 8.0 m. %s What is the speed of launch?' % GTE,
    V(u), [(V(uy), '這只是垂直分量', 'this is only the vertical component'),
           (V(ux + uy), '把兩個分量直接相加', 'the two components were simply added'),
           (V(math.hypot(ux / 2, uy)), '以為 8.0 m 是在 2.0 s 內移動的', 'assumed the 8.0 m was covered in 2.0 s')],
    r'$u_x=\dfrac{8.0}{1.0}=8.0$ %s；$u_y=g(1.0)=9.81$ %s；$u=\sqrt{8.0^2+9.81^2}=%s$ %s。' % (MS, MS, sf(u), MS),
    r'$u_x=\dfrac{8.0}{1.0}=8.0$ %s; $u_y=g(1.0)=9.81$ %s; $u=\sqrt{8.0^2+9.81^2}=%s$ %s.' % (MS, MS, sf(u), MS)))

# MC50 易：恆定的物理量
Q.append(mc(1,
    r'一個球從地面斜向上拋出，在空中飛行。%s下列哪些物理量在飛行期間保持不變？\\(1) 速度的水平分量\\(2) 加速度\\(3) 速率' % NA,
    r'A ball is projected obliquely upwards from the ground and moves through the air. %s Which of the following quantities remain constant during the flight?\\(1) horizontal component of velocity\\(2) acceleration\\(3) speed' % NAE,
    st('12'), [(st('1'), '', ''), (st('2'), '', ''), (st('123'), '', '')],
    r'水平分量不變；加速度一直是 $g$ 向下；速率會改變（上升時減小，下降時增大）。',
    r'The horizontal component is constant; the acceleration is always $g$ downwards; the speed changes (decreases on the way up and increases on the way down).'))

# =====================================================================
# SQ（30）
# =====================================================================

# SQ1 易：欖球分量及上升時間
u, th = 16, 40
ux, uy = u * cs(th), u * sn(th)
tu = uy / g
Q.append(sq(1,
    r'如圖所示，一個欖球從水平地面被踢出，初速為 16 %s，方向與水平成 40°。%s' % (MS, GT),
    r'As shown in the figure, a rugby ball is kicked from level ground with an initial velocity of 16 %s at 40° to the horizontal. %s' % (MS, GTE),
    [P(2, 3, r'求欖球初速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the initial velocity of the ball.',
       r'$u_x=16\cos40^\circ=%s$ %s \quad 1A\\$u_y=16\sin40^\circ=%s$ %s \quad 1A' % (sf(ux), MS, sf(uy), MS),
       r'$u_x=16\cos40^\circ=%s$ %s \quad 1A\\$u_y=16\sin40^\circ=%s$ %s \quad 1A' % (sf(ux), MS, sf(uy), MS), '1A+1A'),
     P(2, 3, r'求欖球被踢出後到達最高點所需的時間。', r'Find the time taken for the ball to reach its highest point after it is kicked.',
       r'$0=%s-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(uy), sf(tu)),
       r'$0=%s-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(uy), sf(tu)), '1M+1A')],
    **figs(traj, 40, r'16 %s' % MS, '40°', obj=('欖球', 'rugby ball'))))

# SQ2 易：袋鼠跳躍
u, th = 9.0, 30
ux, uy = u * cs(th), u * sn(th)
Tf = 2 * uy / g
R = ux * Tf
Q.append(sq(1,
    r'一隻袋鼠從水平地面起跳，起跳速度為 9.0 %s，方向與水平成 30°，然後落回同一水平地面。把袋鼠當作質點。%s' % (MS, GT),
    r'A kangaroo jumps from level ground with a take-off velocity of 9.0 %s at 30° to the horizontal and lands on the same level ground. Treat the kangaroo as a particle. %s' % (MS, GTE),
    [P(2, 3, r'求袋鼠在空中的時間。', r'Find the time the kangaroo spends in the air.',
       r'$0=(9.0\sin30^\circ)t-\dfrac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(Tf),
       r'$0=(9.0\sin30^\circ)t-\dfrac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(Tf), '1M+1A'),
     P(2, 3, r'求袋鼠一跳的水平距離。', r'Find the horizontal distance covered in one jump.',
       r'$R=(9.0\cos30^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(R)),
       r'$R=(9.0\cos30^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(R)), '1M+1A')],
    **figs(traj, 30, r'9.0 %s' % MS, '30°')))

# SQ3 易：灑水器
u, th = 8.0, 50
uy = u * sn(th)
H = uy ** 2 / (2 * g)
Q.append(sq(1,
    r'草地上一個灑水器的噴嘴貼近地面，把水以 8.0 %s 的速率噴出，方向與水平成 50°。%s' % (MS, GT),
    r'The nozzle of a lawn sprinkler is close to the ground. It sprays water at a speed of 8.0 %s at 50° to the horizontal. %s' % (MS, GTE),
    [P(2, 3, r'求水柱的最大高度。', r'Find the maximum height reached by the water.',
       r'$0=(8.0\sin50^\circ)^2-2(9.81)H$ \quad 1M\\$H=%s$ m \quad 1A' % sf(H),
       r'$0=(8.0\sin50^\circ)^2-2(9.81)H$ \quad 1M\\$H=%s$ m \quad 1A' % sf(H), '1M+1A'),
     P(1, 2, r'求水滴在最高點時的速率。', r'Find the speed of a water drop at the highest point.',
       r'$v=8.0\cos50^\circ=%s$ %s \quad 1A' % (sf(u * cs(th)), MS),
       r'$v=8.0\cos50^\circ=%s$ %s \quad 1A' % (sf(u * cs(th)), MS), '1A')]))

# SQ4 易：海豚躍出水面
u, th = 7.5, 55
uy = u * sn(th)
H = uy ** 2 / (2 * g)
Q.append(sq(1,
    r'一條海豚從水面躍出，躍出時速度為 7.5 %s，方向與水平成 55°（見圖）。把海豚當作質點。%s' % (MS, GT),
    r'A dolphin leaps out of the water with a velocity of 7.5 %s at 55° to the horizontal (see the figure). Treat the dolphin as a particle. %s' % (MS, GTE),
    [P(1, 2, r'求海豚初速度的垂直分量。', r'Find the vertical component of the initial velocity of the dolphin.',
       r'$u_y=7.5\sin55^\circ=%s$ %s \quad 1A' % (sf(uy), MS), r'$u_y=7.5\sin55^\circ=%s$ %s \quad 1A' % (sf(uy), MS), '1A'),
     P(2, 3, r'求海豚到達水面之上的最大高度。', r'Find the maximum height of the dolphin above the water surface.',
       r'$H=\dfrac{u_y^2}{2g}=\dfrac{%s^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(uy), sf(H)),
       r'$H=\dfrac{u_y^2}{2g}=\dfrac{%s^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(uy), sf(H)), '1M+1A'),
     P(1, 2, r'一名學生說：「海豚在最高點時速率為零。」解釋這說法為何錯誤。', r'A student says, ‘The speed of the dolphin is zero at its highest point.’ Explain why this statement is wrong.',
       r'在最高點只有垂直速度為零，水平速度仍為 $7.5\cos55^\circ=%s$ %s，所以速率不為零。 \quad 1' % (sf(u * cs(th)), MS),
       r'At the top only the vertical velocity is zero; the horizontal velocity is still $7.5\cos55^\circ=%s$ %s, so the speed is not zero. \quad 1' % (sf(u * cs(th)), MS), '1')],
    fig_zh=traj('zh', 55, r'7.5 %s' % MS, '55°', water=True).replace(GLAB['zh'], '水面'),
    fig_en=traj('en', 55, r'7.5 %s' % MS, '55°', water=True).replace(GLAB['en'], 'water surface')))

# SQ5 易：發射器數據表
u, th = 12.0, 35
ux, uy = u * cs(th), u * sn(th)
Tf = 2 * uy / g
R = ux * Tf
Q.append(sq(1,
    r'一名學生用一部放在水平地面上的彈簧發射器射出小鋼球。下表列出發射器的設定。小鋼球落回同一水平地面。%s' % GT,
    r'A student uses a spring launcher placed on level ground to launch a small steel ball. The table shows the settings of the launcher. The ball lands on the same level ground. %s' % GTE,
    [P(2, 3, r'求小鋼球的飛行時間。', r'Find the time of flight of the ball.',
       r'$t=\dfrac{2(12.0\sin35^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tf),
       r'$t=\dfrac{2(12.0\sin35^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tf), '1M+1A'),
     P(2, 3, r'求小鋼球的水平射程。', r'Find the horizontal range of the ball.',
       r'$R=(12.0\cos35^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(R)),
       r'$R=(12.0\cos35^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(R)), '1M+1A')],
    **tfigs([('射出速率', [r'12.0 %s' % MS]), ('射出角（與水平）', ['35°'])],
            [('launch speed', [r'12.0 %s' % MS]), ('angle to horizontal', ['35°'])], cw=2.2, hw=3.4)))

# SQ6 易：蚱蜢
u, th = 3.2, 45
R = u ** 2 * math.sin(2 * rad(th)) / g
Tf = 2 * u * sn(th) / g
Q.append(sq(1,
    r'一隻蚱蜢從水平地面跳起，起跳速度為 3.2 %s，方向與水平成 45°，然後落回同一水平地面。%s' % (MS, GT),
    r'A grasshopper jumps from level ground with a take-off velocity of 3.2 %s at 45° to the horizontal and lands on the same level ground. %s' % (MS, GTE),
    [P(3, 4, r'求蚱蜢一跳的水平距離。', r'Find the horizontal distance covered in one jump.',
       r'$t=\dfrac{2(3.2\sin45^\circ)}{9.81}=%s$ s \quad 1M\\$R=(3.2\cos45^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(Tf), sf(R)),
       r'$t=\dfrac{2(3.2\sin45^\circ)}{9.81}=%s$ s \quad 1M\\$R=(3.2\cos45^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(Tf), sf(R)), '1M+1M+1A'),
     P(1, 2, r'若蚱蜢以相同速率起跳，它能否跳得更遠？簡單解釋。', r'If the grasshopper takes off at the same speed, can it jump farther? Explain briefly.',
       r'不能。速率相同時，45° 的射程最大（$R=(u\cos\theta)\dfrac{2u\sin\theta}{g}=\dfrac{u^2\sin2\theta}{g}$，$\sin2\theta$ 最大為 1）。 \quad 1',
       r'No. For the same speed, the range is maximum at 45° ($R=(u\cos\theta)\dfrac{2u\sin\theta}{g}=\dfrac{u^2\sin2\theta}{g}$ and $\sin2\theta$ is at most 1). \quad 1', '1')],
    **figs(traj, 45, r'3.2 %s' % MS, '45°', Rlab=r'$R$')))

# SQ7 易：由分量求速度及時間
ux, uy = 5.0, 7.0
u = math.hypot(ux, uy)
a = math.degrees(math.atan(uy / ux))
Tf = 2 * uy / g
Q.append(sq(1,
    r'一門玩具炮放在水平地面上，射出一個膠球。膠球初速度的水平分量為 5.0 %s，垂直分量為 7.0 %s（向上）。%s' % (MS, MS, GT),
    r'A toy cannon on level ground fires a plastic ball. The horizontal component of the initial velocity is 5.0 %s and the vertical component is 7.0 %s (upwards). %s' % (MS, MS, GTE),
    [P(2, 3, r'求膠球的初速度（量值及方向）。', r'Find the initial velocity (magnitude and direction) of the ball.',
       r'$u=\sqrt{5.0^2+7.0^2}=%s$ %s \quad 1A\\與水平成 $\tan^{-1}\dfrac{7.0}{5.0}=%s$ \quad 1A' % (sf(u), MS, DEG(a)),
       r'$u=\sqrt{5.0^2+7.0^2}=%s$ %s \quad 1A\\at $\tan^{-1}\dfrac{7.0}{5.0}=%s$ to the horizontal \quad 1A' % (sf(u), MS, DEG(a)), '1A+1A'),
     P(2, 3, r'求膠球落回地面前在空中的時間。', r'Find the time the ball spends in the air before landing on the ground.',
       r'$0=7.0t-\dfrac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(Tf),
       r'$0=7.0t-\dfrac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(Tf), '1M+1A')]))

# SQ8 易：彈弓
u, th = 12, 60
ux, uy = u * cs(th), u * sn(th)
tu = uy / g
H = uy ** 2 / (2 * g)
x = ux * tu
Q.append(sq(1,
    r'一名學生用彈弓從地面高度射出一粒膠珠，速度為 12 %s，方向與水平成 60°。P 是路徑的最高點。%s' % (MS, GT),
    r'A student uses a slingshot to fire a plastic bead from ground level at 12 %s at 60° to the horizontal. P is the highest point of the path. %s' % (MS, GTE),
    [P(1, 2, r'求膠珠由射出至到達 P 所需的時間。', r'Find the time taken for the bead to reach P.',
       r'$t=\dfrac{12\sin60^\circ}{9.81}=%s$ s \quad 1A' % sf(tu), r'$t=\dfrac{12\sin60^\circ}{9.81}=%s$ s \quad 1A' % sf(tu), '1A'),
     P(2, 3, r'求 P 在地面之上的高度。', r'Find the height of P above the ground.',
       r'$H=\dfrac{(12\sin60^\circ)^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % sf(H),
       r'$H=\dfrac{(12\sin60^\circ)^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % sf(H), '1M+1A'),
     P(1, 2, r'求 P 與射出點之間的水平距離。', r'Find the horizontal distance between P and the point of projection.',
       r'$x=(12\cos60^\circ)(%s)=%s$ m \quad 1A' % (sf(tu), sf(x)), r'$x=(12\cos60^\circ)(%s)=%s$ m \quad 1A' % (sf(tu), sf(x)), '1A')],
    **figs(traj, 60, r'12 %s' % MS, '60°', pts=[(0.5, 'P')])))

# SQ9 易：板球
u, th = 26, 25
ux, uy = u * cs(th), u * sn(th)
Tf = 2 * uy / g
R = ux * Tf
Q.append(sq(1,
    r'一名板球員把板球從接近地面的高度擊出，速度為 26 %s，方向與水平成 25°。板球落在水平的球場上。把擊球點當作位於地面。%s' % (MS, GT),
    r'A batsman hits a cricket ball from near the ground at 26 %s at 25° to the horizontal. The ball lands on the level field. Take the point where the ball is hit to be at ground level. %s' % (MS, GTE),
    [P(2, 3, r'求板球的飛行時間。', r'Find the time of flight of the ball.',
       r'$t=\dfrac{2(26\sin25^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tf),
       r'$t=\dfrac{2(26\sin25^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tf), '1M+1A'),
     P(2, 3, r'板球落地點與擊球點相距多遠？', r'How far from the batsman does the ball land?',
       r'$R=(26\cos25^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(R)),
       r'$R=(26\cos25^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(R)), '1M+1A')]))

# SQ10 中：飛鏢 由 T、R 反求
Tf, R = 2.0, 28
ux = R / Tf
uy = g * Tf / 2
u = math.hypot(ux, uy)
a = math.degrees(math.atan(uy / ux))
Q.append(sq(2,
    r'一個軟膠飛鏢從水平地面射出，2.0 s 後落在 28 m 外的同一水平地面上（見圖）。%s' % GT,
    r'A soft foam dart is launched from level ground. It lands on the same level ground 28 m away 2.0 s later (see the figure). %s' % GTE,
    [P(1, 2, r'求飛鏢初速度的水平分量。', r'Find the horizontal component of the initial velocity of the dart.',
       r'$u_x=\dfrac{28}{2.0}=14$ %s \quad 1A' % MS, r'$u_x=\dfrac{28}{2.0}=14$ %s \quad 1A' % MS, '1A'),
     P(2, 3, r'求飛鏢初速度的垂直分量。', r'Find the vertical component of the initial velocity of the dart.',
       r'上升時間 $=1.0$ s；$0=u_y-9.81(1.0)$ \quad 1M\\$u_y=9.81$ %s \quad 1A' % MS,
       r'Time to rise $=1.0$ s; $0=u_y-9.81(1.0)$ \quad 1M\\$u_y=9.81$ %s \quad 1A' % MS, '1M+1A'),
     P(2, 3, r'由此求飛鏢的射出速率及射出方向。', r'Hence find the speed and direction of launch of the dart.',
       r'$u=\sqrt{14^2+9.81^2}=%s$ %s \quad 1A\\與水平成 $\tan^{-1}\dfrac{9.81}{14}=%s$ \quad 1A' % (sf(u), MS, DEG(a)),
       r'$u=\sqrt{14^2+9.81^2}=%s$ %s \quad 1A\\at $\tan^{-1}\dfrac{9.81}{14}=%s$ to the horizontal \quad 1A' % (sf(u), MS, DEG(a)), '1A+1A')],
    **figs(traj, a, '$u$', r'$\theta$', Rlab='28 m')))

# SQ11 中：兩個噴嘴 30°、75°（射程不同）
u, thX, thY = 6.0, 30, 75
tX, tY = 2 * u * sn(thX) / g, 2 * u * sn(thY) / g
RX, RY = u * cs(thX) * tX, u * cs(thY) * tY
HX = (u * sn(thX)) ** 2 / (2 * g)
HY = (u * sn(thY)) ** 2 / (2 * g)
rH = sn(thY) ** 2 / sn(thX) ** 2
Q.append(sq(2,
    r'如圖所示，一個噴泉在水平地面的同一點 O 有兩個噴嘴 X 和 Y，兩者都以 6.0 %s 的速率噴水，X 與水平成 30°，Y 與水平成 75°。%s' % (MS, GT),
    r'As shown in the figure, a fountain has two nozzles X and Y at the same point O on level ground. Both eject water at 6.0 %s, X at 30° and Y at 75° to the horizontal. %s' % (MS, GTE),
    [P(2, 3, r'求 X 噴出的水的水平射程。', r'Find the horizontal range of the water from X.',
       r'$t=\dfrac{2(6.0\sin30^\circ)}{9.81}=%s$ s \quad 1M\\$R_X=(6.0\cos30^\circ)(%s)=%s$ m \quad 1A' % (sf(tX), sf(tX), sf(RX)),
       r'$t=\dfrac{2(6.0\sin30^\circ)}{9.81}=%s$ s \quad 1M\\$R_X=(6.0\cos30^\circ)(%s)=%s$ m \quad 1A' % (sf(tX), sf(tX), sf(RX)), '1M+1A'),
     P(2, 3, r'求 X 和 Y 噴出的水在地面上的落點相距多遠。', r'Find the distance between the points where the water from X and from Y lands on the ground.',
       r'$t_Y=\dfrac{2(6.0\sin75^\circ)}{9.81}=%s$ s，$R_Y=(6.0\cos75^\circ)(%s)=%s$ m \quad 1M\\相距 $=%s-%s=%s$ m \quad 1A' % (sf(tY), sf(tY), sf(RY), sf(RX), sf(RY), sf(float(sf(RX)) - float(sf(RY)))),
       r'$t_Y=\dfrac{2(6.0\sin75^\circ)}{9.81}=%s$ s, $R_Y=(6.0\cos75^\circ)(%s)=%s$ m \quad 1M\\Distance $=%s-%s=%s$ m \quad 1A' % (sf(tY), sf(tY), sf(RY), sf(RX), sf(RY), sf(float(sf(RX)) - float(sf(RY)))), '1M+1A'),
     P(2, 3, r'求 Y 與 X 的水柱最大高度之比。', r'Find the ratio of the maximum height of the water from Y to that from X.',
       r'$H=\dfrac{(u\sin\theta)^2}{2g}\propto\sin^2\theta$ \quad 1M\\$\dfrac{H_Y}{H_X}=\dfrac{\sin^275^\circ}{\sin^230^\circ}=%s$（$H_Y=%s$ m，$H_X=%s$ m） \quad 1A' % (sf(rH), sf(HY), sf(HX)),
       r'$H=\dfrac{(u\sin\theta)^2}{2g}\propto\sin^2\theta$ \quad 1M\\$\dfrac{H_Y}{H_X}=\dfrac{\sin^275^\circ}{\sin^230^\circ}=%s$ ($H_Y=%s$ m, $H_X=%s$ m) \quad 1A' % (sf(rH), sf(HY), sf(HX)), '1M+1A')],
    **figs(traj2, 30, 75, 'X', 'Y', '', lx=(0.8, 0.5))))

# SQ12 中：由最高點資料
vt, tu = 9.0, 1.4
uy = g * tu
u = math.hypot(vt, uy)
a = math.degrees(math.atan(uy / vt))
R = vt * 2 * tu
Q.append(sq(2,
    r'一個足球從水平地面被踢出，1.4 s 後到達最高點，此時足球的速率為 9.0 %s。足球其後落回同一水平地面。%s' % (MS, GT),
    r'A football is kicked from level ground. It reaches its highest point 1.4 s later, where its speed is 9.0 %s. The ball then lands on the same level ground. %s' % (MS, GTE),
    [P(1, 2, r'求足球初速度的垂直分量。', r'Find the vertical component of the initial velocity of the ball.',
       r'$u_y=g(1.4)=%s$ %s \quad 1A' % (sf(uy), MS), r'$u_y=g(1.4)=%s$ %s \quad 1A' % (sf(uy), MS), '1A'),
     P(2, 3, r'求足球被踢出時的速度（量值及方向）。', r'Find the velocity (magnitude and direction) of the ball when it is kicked.',
       r'$u_x=9.0$ %s（最高點速率）\\$u=\sqrt{9.0^2+%s^2}=%s$ %s \quad 1A\\與水平成 $\tan^{-1}\dfrac{%s}{9.0}=%s$ \quad 1A' % (MS, sf(uy), sf(u), MS, sf(uy), DEG(a)),
       r'$u_x=9.0$ %s (speed at the top)\\$u=\sqrt{9.0^2+%s^2}=%s$ %s \quad 1A\\at $\tan^{-1}\dfrac{%s}{9.0}=%s$ to the horizontal \quad 1A' % (MS, sf(uy), sf(u), MS, sf(uy), DEG(a)), '1A+1A'),
     P(2, 3, r'求足球的水平射程。', r'Find the horizontal range of the ball.',
       r'飛行時間 $=2(1.4)=2.8$ s \quad 1M\\$R=9.0(2.8)=%s$ m \quad 1A' % sf(R),
       r'Time of flight $=2(1.4)=2.8$ s \quad 1M\\$R=9.0(2.8)=%s$ m \quad 1A' % sf(R), '1M+1A')]))

# SQ13 中：數據表分析
ux, uy = 6.00, 8.00
ts = [0, 0.20, 0.40, 0.60, 0.80]
xs = [ux * t for t in ts]
ys = [uy * t - 0.5 * g * t ** 2 for t in ts]
uy_est = (float(sf(ys[1])) + 0.5 * g * 0.2 ** 2) / 0.2
assert all(sf(xs[k + 1] - xs[k]) == sf(xs[1]) for k in range(4))
tup = uy_est / g
Q.append(sq(2,
    r'一名學生用錄影分析一個從水平地面斜向拋出的球。下表列出球在不同時間 $t$ 的水平位移 $x$ 及垂直位移 $y$（向上為正）。%s' % GT,
    r'A student analyses a video of a ball projected obliquely from level ground. The table shows the horizontal displacement $x$ and vertical displacement $y$ (upwards positive) of the ball at different times $t$. %s' % GTE,
    [P(1, 2, r'表中哪些數據顯示球的水平速度保持不變？簡單說明。', r'Which data in the table show that the horizontal velocity of the ball is constant? Explain briefly.',
       r'每 0.20 s，$x$ 都增加 %s m（相同），所以水平速度不變。 \quad 1' % sf(xs[1]),
       r'In every 0.20 s, $x$ increases by the same amount, %s m, so the horizontal velocity is constant. \quad 1' % sf(xs[1]), '1'),
     P(1, 2, r'求球初速度的水平分量。', r'Find the horizontal component of the initial velocity.',
       r'$u_x=\dfrac{%s}{0.20}=%s$ %s \quad 1A' % (sf(xs[1]), sf(xs[1] / 0.2), MS),
       r'$u_x=\dfrac{%s}{0.20}=%s$ %s \quad 1A' % (sf(xs[1]), sf(xs[1] / 0.2), MS), '1A'),
     P(2, 3, r'利用 $t=0.20$ s 時的數據，求球初速度的垂直分量。', r'Using the data at $t=0.20$ s, find the vertical component of the initial velocity.',
       r'$%s=u_y(0.20)-\dfrac12(9.81)(0.20)^2$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(ys[1]), sf(uy_est), MS),
       r'$%s=u_y(0.20)-\dfrac12(9.81)(0.20)^2$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(ys[1]), sf(uy_est), MS), '1M+1A'),
     P(1, 2, r'由此估計球到達最高點的時間。', r'Hence estimate the time at which the ball reaches its highest point.',
       r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1A' % (sf(uy_est), sf(tup)), r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1A' % (sf(uy_est), sf(tup)), '1A')],
    **tfigs([(r'$t$ / s', ['%.2f' % t for t in ts]), (r'$x$ / m', [sf(v) if v else '0' for v in xs]), (r'$y$ / m', [sf(v) if v else '0' for v in ys])],
            [(r'$t$ / s', ['%.2f' % t for t in ts]), (r'$x$ / m', [sf(v) if v else '0' for v in xs]), (r'$y$ / m', [sf(v) if v else '0' for v in ys])], cw=1.3, hw=1.5)))

# SQ14 中：某時刻速度
u, th, t = 20, 50, 1.5
ux, uy = u * cs(th), u * sn(th)
vy = uy - g * t
v = math.hypot(ux, vy)
a = math.degrees(math.atan(abs(vy) / ux))
Q.append(sq(2,
    r'如圖所示，一個球從水平地面以 20 %s 拋出，方向與水平成 50°。取向上為正。%s' % (MS, GT),
    r'As shown in the figure, a ball is projected from level ground at 20 %s at 50° to the horizontal. Take upwards as positive. %s' % (MS, GTE),
    [P(2, 3, r'求拋出後 1.5 s 球的垂直速度。', r'Find the vertical velocity of the ball 1.5 s after projection.',
       r'$v_y=20\sin50^\circ-9.81(1.5)$ \quad 1M\\$=%s$ %s（向上） \quad 1A' % (sf(vy), MS),
       r'$v_y=20\sin50^\circ-9.81(1.5)$ \quad 1M\\$=%s$ %s (upwards) \quad 1A' % (sf(vy), MS), '1M+1A'),
     P(3, 4, r'求此刻球的速度（量值及方向）。', r'Find the velocity (magnitude and direction) of the ball at this instant.',
       r'$v_x=20\cos50^\circ=%s$ %s \quad 1A\\$v=\sqrt{%s^2+%s^2}=%s$ %s \quad 1A\\在水平之上 $\tan^{-1}\dfrac{%s}{%s}=%s$ \quad 1A' % (sf(ux), MS, sf(ux), sf(vy), sf(v), MS, sf(vy), sf(ux), DEG(a)),
       r'$v_x=20\cos50^\circ=%s$ %s \quad 1A\\$v=\sqrt{%s^2+%s^2}=%s$ %s \quad 1A\\at $\tan^{-1}\dfrac{%s}{%s}=%s$ above the horizontal \quad 1A' % (sf(ux), MS, sf(ux), sf(vy), sf(v), MS, sf(vy), sf(ux), DEG(a)), '1A+1A+1A')],
    **figs(traj, 50, r'20 %s' % MS, '50°')))

# SQ15 中：v-t 圖
v0, Tf, vx = 14.7, 3.0, 8.0
H = 0.5 * v0 * Tf / 2
R = vx * Tf
a = math.degrees(math.atan(v0 / vx))
Q.append(sq(2,
    r'一個球從水平地面斜向拋出，3.0 s 後落回同一水平地面。下圖顯示球的垂直速度與時間 $t$ 的關係（向上為正）。球的水平速度一直是 8.0 %s。%s' % (MS, NA),
    r'A ball is projected obliquely from level ground and lands on the same level ground 3.0 s later. The graph shows how the vertical velocity of the ball varies with time $t$ (upwards positive). The horizontal velocity of the ball is always 8.0 %s. %s' % (MS, NAE),
    [P(2, 3, r'利用圖像求球的最大高度。', r'Use the graph to find the maximum height of the ball.',
       r'最大高度 = 圖線在 $t=0$ 至 1.5 s 下的面積 \quad 1M\\$=\dfrac12(14.7)(1.5)=%s$ m \quad 1A' % sf(H),
       r'Maximum height = area under the graph from $t=0$ to 1.5 s \quad 1M\\$=\dfrac12(14.7)(1.5)=%s$ m \quad 1A' % sf(H), '1M+1A'),
     P(1, 2, r'求球的水平射程。', r'Find the horizontal range of the ball.',
       r'$R=8.0(3.0)=%s$ m \quad 1A' % sf(R, 2), r'$R=8.0(3.0)=%s$ m \quad 1A' % sf(R, 2), '1A'),
     P(2, 3, r'求球的拋出方向與水平所成的角。', r'Find the angle of projection above the horizontal.',
       r'$u_y=14.7$ %s（圖中 $t=0$ 的值；亦可由 $u_y=g\times1.5$ s 求得）\\$\theta=\tan^{-1}\dfrac{14.7}{8.0}$ \quad 1M\\$=%s$ \quad 1A' % (MS, DEG(a)),
       r'$u_y=14.7$ %s (value at $t=0$; or $u_y=g\times1.5$ s)\\$\theta=\tan^{-1}\dfrac{14.7}{8.0}$ \quad 1M\\$=%s$ \quad 1A' % (MS, DEG(a)), '1M+1A')],
    **{k: f.replace(END, r'\node[above right,inner sep=2pt,font=\footnotesize] at (0.05,%.3f) {14.7};' % (v0 / 2.0 * 0.5) + END) for k, f in figs(vtgraph, v0, Tf, 0.25, 2.0, lv=1).items()}))

# SQ16 中：滾球（地壺球）預測
u, th = 9.0, 35
Tf = 2 * u * sn(th) / g
R = u * cs(th) * Tf
Q.append(sq(2,
    r'在草地滾球練習中，一名學生把一個球從地面高度拋出，速度為 9.0 %s，方向與水平成 35°（見圖）。球落在水平草地上。%s' % (MS, GT),
    r'In a lawn bowls practice, a student throws a ball from ground level at 9.0 %s at 35° to the horizontal (see the figure). The ball lands on the level lawn. %s' % (MS, GTE),
    [P(2, 3, r'求球在空中的時間。', r'Find the time the ball spends in the air.',
       r'$t=\dfrac{2(9.0\sin35^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tf),
       r'$t=\dfrac{2(9.0\sin35^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tf), '1M+1A'),
     P(2, 3, r'求球落地點與拋出點的距離。', r'Find the distance between the landing point and the point of projection.',
       r'$R=(9.0\cos35^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(R)),
       r'$R=(9.0\cos35^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(R)), '1M+1A'),
     P(2, 2, r'該學生以相同速率改為與水平成 55° 拋出。預測球的射程及在空中的時間會怎樣改變，並加以解釋。', r'The student now throws the ball at the same speed at 55° to the horizontal. Predict how the range and the time in the air will change. Explain your answer.',
       r'射程不變，因為 55° 與 35° 互為餘角，$\sin110^\circ=\sin70^\circ$。 \quad 1\\時間增加，因為垂直分量 $u\sin55^\circ$ 較大。 \quad 1',
       r'The range is unchanged since 55° and 35° are complementary: $\sin110^\circ=\sin70^\circ$. \quad 1\\The time increases because the vertical component $u\sin55^\circ$ is larger. \quad 1', '1+1')],
    **figs(traj, 35, r'9.0 %s' % MS, '35°')))

# SQ17 中：月球
u, th, gm = 6.0, 40, 1.62
Tm = 2 * u * sn(th) / gm
Q.append(sq(2,
    r'一名太空人在月球的水平表面上，把一塊石以 6.0 %s 拋出，方向與水平成 40°。月球表面的重力加速度為 1.62 %s。月球沒有大氣。' % (MS, MS2),
    r'An astronaut on the level surface of the Moon throws a rock at 6.0 %s at 40° to the horizontal. The acceleration due to gravity on the Moon is 1.62 %s. The Moon has no atmosphere.' % (MS, MS2),
    [P(2, 3, r'求石在空中的時間。', r'Find the time the rock spends in the air.',
       r'$t=\dfrac{2(6.0\sin40^\circ)}{1.62}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tm),
       r'$t=\dfrac{2(6.0\sin40^\circ)}{1.62}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tm), '1M+1A'),
     P(2, 3, r'若在地球的水平地面上以相同速度拋出石（取 $g=9.81$ %s，忽略空氣阻力），求在月球的射程與在地球的射程之比。' % MS2,
       r'If the rock is thrown with the same velocity on level ground on the Earth (take $g=9.81$ %s and neglect air resistance), find the ratio of the range on the Moon to that on the Earth.' % MS2,
       r'$R=(u\cos\theta)\dfrac{2u\sin\theta}{g}=\dfrac{u^2\sin2\theta}{g}\propto\dfrac1g$ \quad 1M\\比例 $=\dfrac{9.81}{1.62}=%s$ \quad 1A' % sf(9.81 / 1.62),
       r'$R=(u\cos\theta)\dfrac{2u\sin\theta}{g}=\dfrac{u^2\sin2\theta}{g}\propto\dfrac1g$ \quad 1M\\Ratio $=\dfrac{9.81}{1.62}=%s$ \quad 1A' % sf(9.81 / 1.62), '1M+1A')]))

# SQ18 中：20° 與 70° 同時射出
u = 15
T20, T70 = 2 * u * sn(20) / g, 2 * u * sn(70) / g
R20 = u * cs(20) * T20
R70 = u * cs(70) * T70
Q.append(sq(2,
    r'兩個相同的小球 X 和 Y 同時從水平地面的 O 點以 15 %s 射出，X 與水平成 20°，Y 與水平成 70°（見圖）。%s' % (MS, GT),
    r'Two identical small balls X and Y are launched at the same time from point O on level ground at 15 %s, X at 20° and Y at 70° to the horizontal (see the figure). %s' % (MS, GTE),
    [P(2, 3, r'分別求 X 和 Y 的飛行時間。', r'Find the time of flight of X and that of Y.',
       r'$t=\dfrac{2u\sin\theta}{g}$ \quad 1M\\$t_X=%s$ s，$t_Y=%s$ s \quad 1A' % (sf(T20), sf(T70)),
       r'$t=\dfrac{2u\sin\theta}{g}$ \quad 1M\\$t_X=%s$ s, $t_Y=%s$ s \quad 1A' % (sf(T20), sf(T70)), '1M+1A'),
     P(2, 3, r'證明兩球落在同一點。', r'Show that the two balls land at the same point.',
       r'$R_X=(15\cos20^\circ)(%s)=%s$ m \quad 1M\\$R_Y=(15\cos70^\circ)(%s)=%s$ m，兩者相同 \quad 1A' % (sf(T20), sf(R20), sf(T70), sf(R70)),
       r'$R_X=(15\cos20^\circ)(%s)=%s$ m \quad 1M\\$R_Y=(15\cos70^\circ)(%s)=%s$ m, which are the same \quad 1A' % (sf(T20), sf(R20), sf(T70), sf(R70)), '1M+1A'),
     P(1, 2, r'兩球是否同時到達落地點？解釋你的答案。', r'Do the two balls reach the landing point at the same time? Explain your answer.',
       r'否。Y 的垂直分量較大，在空中時間較長，所以 X 先到達。 \quad 1',
       r'No. Y has a larger vertical component and stays in the air longer, so X arrives first. \quad 1', '1')],
    **figs(traj2, 20, 70, 'X', 'Y', '')))

# SQ19 中：能量方法
m, u, th = 0.20, 14, 45
ux = u * cs(th)
Kt = 0.5 * m * ux ** 2
H = (0.5 * m * u ** 2 - Kt) / (m * g)
Q.append(sq(2,
    r'一個質量 0.20 kg 的球從地面以 14 %s 拋出，方向與水平成 45°。%s' % (MS, GT),
    r'A ball of mass 0.20 kg is projected from the ground at 14 %s at 45° to the horizontal. %s' % (MS, GTE),
    [P(2, 3, r'求球在最高點時的動能。', r'Find the kinetic energy of the ball at its highest point.',
       r'最高點速率 $=14\cos45^\circ=%s$ %s \quad 1M\\$KE=\dfrac12(0.20)(%s)^2=%s$ J \quad 1A' % (sf(ux), MS, sf(ux), sf(Kt)),
       r'Speed at the top $=14\cos45^\circ=%s$ %s \quad 1M\\$KE=\dfrac12(0.20)(%s)^2=%s$ J \quad 1A' % (sf(ux), MS, sf(ux), sf(Kt)), '1M+1A'),
     P(2, 3, r'利用能量守恆求球的最大高度。', r'Use conservation of energy to find the maximum height of the ball.',
       r'$\dfrac12(0.20)(14)^2=%s+(0.20)(9.81)H$ \quad 1M\\$H=%s$ m \quad 1A' % (sf(Kt), sf(H)),
       r'$\dfrac12(0.20)(14)^2=%s+(0.20)(9.81)H$ \quad 1M\\$H=%s$ m \quad 1A' % (sf(Kt), sf(H)), '1M+1A')]))

# SQ20 中：實驗
u, th = 5.0, 30
R = u ** 2 * math.sin(2 * rad(th)) / g
Q.append(sq(2,
    r'一名學生用一部可調校角度的發射器研究斜拋運動。發射器放在一張水平的長桌上，射出口與桌面同高，每次都以 5.0 %s 的速率射出小鋼珠，小鋼珠落回桌面。%s' % (MS, GT),
    r'A student uses a launcher with adjustable angle to study projectile motion. The launcher is placed on a level bench with its muzzle at bench level. It always launches a small steel ball at 5.0 %s and the ball lands on the bench. %s' % (MS, GTE),
    [P(2, 3, r'描述如何準確量度小鋼珠的水平射程。', r'Describe how the horizontal range of the ball can be measured accurately.',
       r'在預計落點放一張白紙，上面蓋一張複寫紙，鋼珠落下時留下記號。 \quad 1\\用米尺量度射出口正下方至記號的距離，每個角度重複數次取平均值。 \quad 1',
       r'Place a sheet of white paper covered with carbon paper where the ball lands; the ball leaves a mark. \quad 1\\Measure with a metre rule the distance from directly below the muzzle to the mark; repeat several times for each angle and take the average. \quad 1', '1+1'),
     P(2, 3, r'求射出角為 30° 時小鋼珠的射程。', r'Find the range of the ball when the angle of projection is 30°.',
       r'$t=\dfrac{2(5.0\sin30^\circ)}{9.81}=%s$ s \quad 1M\\$R=(5.0\cos30^\circ)(%s)=%s$ m \quad 1A' % (sf(2 * u * sn(th) / g), sf(2 * u * sn(th) / g), sf(R)),
       r'$t=\dfrac{2(5.0\sin30^\circ)}{9.81}=%s$ s \quad 1M\\$R=(5.0\cos30^\circ)(%s)=%s$ m \quad 1A' % (sf(2 * u * sn(th) / g), sf(2 * u * sn(th) / g), sf(R)), '1M+1A'),
     P(2, 2, r'該學生把角度由 15° 逐步增至 75°。預測射程如何隨角度改變，並說出射程最大時的角度。', r'The student increases the angle from 15° to 75° step by step. Predict how the range varies with the angle and state the angle giving the maximum range.',
       r'射程先增大後減小，以 45° 為對稱（例如 30° 與 60° 射程相同）。 \quad 1\\45° 時射程最大。 \quad 1',
       r'The range first increases and then decreases, symmetric about 45° (e.g. 30° and 60° give equal ranges). \quad 1\\The maximum range occurs at 45°. \quad 1', '1+1')],
    **figs(traj, 30, r'5.0 %s' % MS, r'$\theta$', Rlab=r'$R$')))

# SQ21 中：某水平距離的高度，上升或下降
u, th, X = 18, 52, 20
ux, uy = u * cs(th), u * sn(th)
t = X / ux
y = uy * t - 0.5 * g * t ** 2
vy = uy - g * t
tu = uy / g
Q.append(sq(2,
    r'一個球從水平地面以 18 %s 拋出，方向與水平成 52°。%s' % (MS, GT),
    r'A ball is projected from level ground at 18 %s at 52° to the horizontal. %s' % (MS, GTE),
    [P(3, 4, r'求球與拋出點的水平距離為 20 m 時，球在地面之上的高度。', r'Find the height of the ball above the ground when its horizontal distance from the point of projection is 20 m.',
       r'$t=\dfrac{20}{18\cos52^\circ}=%s$ s \quad 1M\\$y=(18\sin52^\circ)(%s)-\dfrac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(t), sf(y)),
       r'$t=\dfrac{20}{18\cos52^\circ}=%s$ s \quad 1M\\$y=(18\sin52^\circ)(%s)-\dfrac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(t), sf(y)), '1M+1M+1A'),
     P(2, 3, r'此時球正在上升還是下降？以計算支持你的答案。', r'Is the ball rising or falling at that moment? Support your answer with a calculation.',
       r'到達最高點的時間 $=\dfrac{18\sin52^\circ}{9.81}=%s$ s \quad 1M\\%s s $>$ %s s，所以球正在%s。 \quad 1A' % (sf(tu), sf(t), sf(tu), '下降' if t > tu else '上升'),
       r'Time to reach the top $=\dfrac{18\sin52^\circ}{9.81}=%s$ s \quad 1M\\Since %s s $>$ %s s, the ball is %s. \quad 1A' % (sf(tu), sf(t), sf(tu), 'falling' if t > tu else 'rising'), '1M+1A')]))
assert t > tu

# SQ22 中：水喉 由 H、R 反求
H, R = 2.0, 6.0
tu = math.sqrt(2 * H / g)
uy = g * tu
ux = R / (2 * tu)
a = math.degrees(math.atan(uy / ux))
u = math.hypot(ux, uy)
Q.append(sq(2,
    r'一名園丁把水喉的出水口放在地面上，斜向上射出水。水柱的最大高度為 2.0 m，水落在 6.0 m 外的同一水平地面上（見圖）。%s' % GT,
    r'A gardener holds the outlet of a hose at ground level and sprays water obliquely upwards. The water reaches a maximum height of 2.0 m and lands on the same level ground 6.0 m away (see the figure). %s' % GTE,
    [P(2, 3, r'求水由出水口到達最高點所需的時間。', r'Find the time taken for the water to travel from the outlet to the highest point.',
       r'$2.0=\dfrac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tu),
       r'$2.0=\dfrac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tu), '1M+1A'),
     P(2, 3, r'求水離開出水口時速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the velocity of the water leaving the outlet.',
       r'$u_x=\dfrac{6.0}{2(%s)}=%s$ %s \quad 1A\\$u_y=9.81(%s)=%s$ %s \quad 1A' % (sf(tu), sf(ux), MS, sf(tu), sf(uy), MS),
       r'$u_x=\dfrac{6.0}{2(%s)}=%s$ %s \quad 1A\\$u_y=9.81(%s)=%s$ %s \quad 1A' % (sf(tu), sf(ux), MS, sf(tu), sf(uy), MS), '1A+1A'),
     P(2, 3, r'由此求水的射出速率及射出角。', r'Hence find the speed and the angle at which the water leaves the outlet.',
       r'$u=\sqrt{%s^2+%s^2}=%s$ %s \quad 1A\\$\theta=\tan^{-1}\dfrac{%s}{%s}=%s$ \quad 1A' % (sf(ux), sf(uy), sf(u), MS, sf(uy), sf(ux), DEG(a)),
       r'$u=\sqrt{%s^2+%s^2}=%s$ %s \quad 1A\\$\theta=\tan^{-1}\dfrac{%s}{%s}=%s$ \quad 1A' % (sf(ux), sf(uy), sf(u), MS, sf(uy), sf(ux), DEG(a)), '1A+1A')],
    **figs(traj, a, '$u$', r'$\theta$', Rlab='6.0 m', Hlab='2.0 m')))

# SQ23 中：由某時刻位移反求
t, X, Y = 1.0, 10, 6.0
ux = X / t
uy = (Y + 0.5 * g * t ** 2) / t
u = math.hypot(ux, uy)
a = math.degrees(math.atan(uy / ux))
Q.append(sq(2,
    r'一個球從水平地面被踢出。被踢出後 1.0 s，球在起點水平方向 10 m 外，並在地面之上 6.0 m。%s' % GT,
    r'A ball is kicked from level ground. 1.0 s after being kicked, the ball is 10 m horizontally from the starting point and 6.0 m above the ground. %s' % GTE,
    [P(1, 2, r'求球初速度的水平分量。', r'Find the horizontal component of the initial velocity.',
       r'$u_x=\dfrac{10}{1.0}=10$ %s \quad 1A' % MS, r'$u_x=\dfrac{10}{1.0}=10$ %s \quad 1A' % MS, '1A'),
     P(2, 3, r'求球初速度的垂直分量。', r'Find the vertical component of the initial velocity.',
       r'$6.0=u_y(1.0)-\dfrac12(9.81)(1.0)^2$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(uy), MS),
       r'$6.0=u_y(1.0)-\dfrac12(9.81)(1.0)^2$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(uy), MS), '1M+1A'),
     P(2, 3, r'求球被踢出時的速度（量值及方向）。', r'Find the velocity (magnitude and direction) of the ball when it is kicked.',
       r'$u=\sqrt{10^2+%s^2}=%s$ %s \quad 1A\\與水平成 $\tan^{-1}\dfrac{%s}{10}=%s$ \quad 1A' % (sf(uy), sf(u), MS, sf(uy), DEG(a)),
       r'$u=\sqrt{10^2+%s^2}=%s$ %s \quad 1A\\at $\tan^{-1}\dfrac{%s}{10}=%s$ to the horizontal \quad 1A' % (sf(uy), sf(u), MS, sf(uy), DEG(a)), '1A+1A')]))

# SQ24 中：兩個時刻在 4.0 m 高
u, th, h = 15, 50, 4.0
uy = u * sn(th)
disc = math.sqrt(uy ** 2 - 2 * g * h)
t1, t2 = (uy - disc) / g, (uy + disc) / g
Q.append(sq(2,
    r'如圖所示，一個球從水平地面以 15 %s 拋出，方向與水平成 50°。%s' % (MS, GT),
    r'As shown in the figure, a ball is projected from level ground at 15 %s at 50° to the horizontal. %s' % (MS, GTE),
    [P(3, 4, r'求球在地面之上 4.0 m 時的時刻。', r'Find the times at which the ball is 4.0 m above the ground.',
       r'$4.0=(15\sin50^\circ)t-\dfrac12(9.81)t^2$ \quad 1M\\$4.905t^2-%s t+4.0=0$ \quad 1M\\$t=%s$ s 或 %s s \quad 1A' % (sf(uy, 4), sf(t1), sf(t2)),
       r'$4.0=(15\sin50^\circ)t-\dfrac12(9.81)t^2$ \quad 1M\\$4.905t^2-%s t+4.0=0$ \quad 1M\\$t=%s$ s or %s s \quad 1A' % (sf(uy, 4), sf(t1), sf(t2)), '1M+1M+1A'),
     P(1, 2, r'解釋為何有兩個答案。', r'Explain why there are two answers.',
       r'球上升時經過 4.0 m 高一次，下降時再經過一次。 \quad 1',
       r'The ball passes the height of 4.0 m once on the way up and again on the way down. \quad 1', '1')],
    **figs(traj, 50, r'15 %s' % MS, '50°')))

# SQ25 難：命中目標的兩個角度
u, R = 20, 30
s2 = R * g / u ** 2
a1 = math.degrees(math.asin(s2)) / 2
a2 = 90 - a1
Ta1, Ta2 = 2 * u * sn(a1) / g, 2 * u * sn(a2) / g
Q.append(sq(3,
    r'一部投球機放在水平地面上，以 20 %s 射出球，目標 T 在 30 m 外的同一水平地面上（見圖）。%s' % (MS, GT),
    r'A pitching machine on level ground launches balls at 20 %s. A target T lies on the same level ground 30 m away (see the figure). %s' % (MS, GTE),
    [P(3, 4, r'求可令球擊中 T 的兩個射出角。', r'Find the two angles of projection with which the ball can hit T.',
       r'$t=\dfrac{2(20\sin\theta)}{9.81}$，$30=(20\cos\theta)t=\dfrac{2(20^2)\sin\theta\cos\theta}{9.81}=\dfrac{20^2\sin2\theta}{9.81}$ \quad 1M\\$\sin2\theta=%s$ \quad 1M\\$\theta=%s$ 或 %s \quad 1A' % (sf(s2), DEG(a1), DEG(a2)),
       r'$t=\dfrac{2(20\sin\theta)}{9.81}$, $30=(20\cos\theta)t=\dfrac{2(20^2)\sin\theta\cos\theta}{9.81}=\dfrac{20^2\sin2\theta}{9.81}$ \quad 1M\\$\sin2\theta=%s$ \quad 1M\\$\theta=%s$ or %s \quad 1A' % (sf(s2), DEG(a1), DEG(a2)), '1M+1M+1A'),
     P(2, 3, r'哪一個角度令球較快擊中 T？計算兩者所需的時間以支持你的答案。', r'Which angle makes the ball hit T sooner? Calculate the times to support your answer.',
       r'$t=\dfrac{2u\sin\theta}{g}$：%s 時 $t=%s$ s，%s 時 $t=%s$ s \quad 1M\\所以 %s 較快。 \quad 1A' % (DEG(a1), sf(Ta1), DEG(a2), sf(Ta2), DEG(a1)),
       r'$t=\dfrac{2u\sin\theta}{g}$: $t=%s$ s at %s and $t=%s$ s at %s \quad 1M\\So %s is sooner. \quad 1A' % (sf(Ta1), DEG(a1), sf(Ta2), DEG(a2), DEG(a1)), '1M+1A')],
    **figs(traj, a1, r'20 %s' % MS, r'$\theta$', Rlab='30 m', pts=[(1.0, 'T')])))

# SQ26 難：R = 3H
a = math.degrees(math.atan(4 / 3))
u = 12
R = u ** 2 * math.sin(2 * rad(a)) / g
H = R / 3
Q.append(sq(3,
    r'一個球從水平地面以速率 $u$、與水平成 $\theta$ 拋出，落回同一水平地面。球的水平射程是最大高度的 3 倍。%s' % GT,
    r'A ball is projected from level ground with speed $u$ at angle $\theta$ to the horizontal and lands on the same level ground. Its horizontal range is 3 times its maximum height. %s' % GTE,
    [P(2, 3, r'證明 $\dfrac{R}{H}=\dfrac{4}{\tan\theta}$，其中 $R$ 為射程，$H$ 為最大高度。', r'Show that $\dfrac{R}{H}=\dfrac{4}{\tan\theta}$, where $R$ is the range and $H$ is the maximum height.',
       r'$H=\dfrac{u^2\sin^2\theta}{2g}$，$R=(u\cos\theta)\dfrac{2u\sin\theta}{g}$ \quad 1M\\$\dfrac{R}{H}=\dfrac{2u^2\sin\theta\cos\theta/g}{u^2\sin^2\theta/2g}=\dfrac{4\cos\theta}{\sin\theta}=\dfrac{4}{\tan\theta}$ \quad 1',
       r'$H=\dfrac{u^2\sin^2\theta}{2g}$, $R=(u\cos\theta)\dfrac{2u\sin\theta}{g}$ \quad 1M\\$\dfrac{R}{H}=\dfrac{2u^2\sin\theta\cos\theta/g}{u^2\sin^2\theta/2g}=\dfrac{4\cos\theta}{\sin\theta}=\dfrac{4}{\tan\theta}$ \quad 1', '1M+1'),
     P(1, 2, r'求 $\theta$。', r'Find $\theta$.',
       r'$\tan\theta=\dfrac43$，$\theta=%s$ \quad 1A' % DEG(a), r'$\tan\theta=\dfrac43$, $\theta=%s$ \quad 1A' % DEG(a), '1A'),
     P(2, 3, r'若 $u=12$ %s，求球的射程。' % MS, r'If $u=12$ %s, find the range of the ball.' % MS,
       r'$R=\dfrac{12^2\sin(2\times%s)}{9.81}$ \quad 1M\\$=%s$ m \quad 1A' % (DEG(a), sf(R)),
       r'$R=\dfrac{12^2\sin(2\times%s)}{9.81}$ \quad 1M\\$=%s$ m \quad 1A' % (DEG(a), sf(R)), '1M+1A')]))

# SQ27 難：最高點速率求角度
u, vt = 25, 15
a = math.degrees(math.acos(vt / u))
uy = u * sn(a)
H = uy ** 2 / (2 * g)
R = vt * 2 * uy / g
Q.append(sq(3,
    r'一個球從水平地面以 25 %s 拋出，落回同一水平地面。球在最高點時的速率為 15 %s。%s' % (MS, MS, GT),
    r'A ball is projected from level ground at 25 %s and lands on the same level ground. Its speed at the highest point is 15 %s. %s' % (MS, MS, GTE),
    [P(2, 3, r'求拋出方向與水平所成的角。', r'Find the angle of projection above the horizontal.',
       r'$25\cos\theta=15$ \quad 1M\\$\theta=%s$ \quad 1A' % DEG(a), r'$25\cos\theta=15$ \quad 1M\\$\theta=%s$ \quad 1A' % DEG(a), '1M+1A'),
     P(2, 3, r'求球的最大高度。', r'Find the maximum height of the ball.',
       r'$u_y=\sqrt{25^2-15^2}=20$ %s \quad 1M\\$H=\dfrac{20^2}{2(9.81)}=%s$ m \quad 1A' % (MS, sf(H)),
       r'$u_y=\sqrt{25^2-15^2}=20$ %s \quad 1M\\$H=\dfrac{20^2}{2(9.81)}=%s$ m \quad 1A' % (MS, sf(H)), '1M+1A'),
     P(2, 3, r'求球的水平射程。', r'Find the horizontal range of the ball.',
       r'$t=\dfrac{2(20)}{9.81}=%s$ s \quad 1M\\$R=15(%s)=%s$ m \quad 1A' % (sf(2 * uy / g), sf(2 * uy / g), sf(R)),
       r'$t=\dfrac{2(20)}{9.81}=%s$ s \quad 1M\\$R=15(%s)=%s$ m \quad 1A' % (sf(2 * uy / g), sf(2 * uy / g), sf(R)), '1M+1A')]))
assert abs(uy - 20) < 1e-9

# SQ28 難：速度在水平之下 30°
u, th = 16, 45
ux, uy = u * cs(th), u * sn(th)
vy = -ux * math.tan(rad(30))
t = (uy - vy) / g
y = uy * t - 0.5 * g * t ** 2
Q.append(sq(3,
    r'如圖所示，一個球從水平地面以 16 %s 拋出，方向與水平成 45°。Q 是路徑上的一點，球在 Q 時的速度方向在水平之下 30°。%s' % (MS, GT),
    r'As shown in the figure, a ball is projected from level ground at 16 %s at 45° to the horizontal. Q is a point on the path where the velocity of the ball is directed at 30° below the horizontal. %s' % (MS, GTE),
    [P(1, 2, r'求球在 Q 時速度的垂直分量。', r'Find the vertical component of the velocity of the ball at Q.',
       r'$v_x=16\cos45^\circ=%s$ %s，$v_y=-%s\tan30^\circ=%s$ %s（向下） \quad 1A' % (sf(ux), MS, sf(ux), sf(vy), MS),
       r'$v_x=16\cos45^\circ=%s$ %s, $v_y=-%s\tan30^\circ=%s$ %s (downwards) \quad 1A' % (sf(ux), MS, sf(ux), sf(vy), MS), '1A'),
     P(2, 3, r'求球由拋出至到達 Q 所需的時間。', r'Find the time taken for the ball to reach Q from the point of projection.',
       r'$%s=%s-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(vy), sf(uy), sf(t)),
       r'$%s=%s-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(vy), sf(uy), sf(t)), '1M+1A'),
     P(2, 3, r'求 Q 在地面之上的高度。', r'Find the height of Q above the ground.',
       r'$y=(%s)(%s)-\dfrac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(uy), sf(t), sf(t), sf(y)),
       r'$y=(%s)(%s)-\dfrac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(uy), sf(t), sf(t), sf(y)), '1M+1A')],
    **figs(traj, 45, r'16 %s' % MS, '45°', pts=[(t / (2 * uy / g), 'Q')])))
assert y > 0

# SQ29 難：Y 達到相同最大高度
uA, thA, thB = 20, 30, 60
uyA = uA * sn(thA)
uB = uyA / sn(thB)
RA = uA ** 2 * math.sin(2 * rad(thA)) / g
RB = uB ** 2 * math.sin(2 * rad(thB)) / g
Q.append(sq(3,
    r'球 A 從水平地面以 20 %s 拋出，方向與水平成 30°。球 B 從同一點拋出，方向與水平成 60°，並到達與 A 相同的最大高度。兩球都落回同一水平地面。%s' % (MS, GT),
    r'Ball A is projected from level ground at 20 %s at 30° to the horizontal. Ball B is projected from the same point at 60° to the horizontal and reaches the same maximum height as A. Both balls land on the same level ground. %s' % (MS, GTE),
    [P(2, 3, r'求 B 的拋出速率。', r'Find the speed of projection of B.',
       r'最大高度相同 ⇒ 垂直分量相同：$u_B\sin60^\circ=20\sin30^\circ=10$ \quad 1M\\$u_B=%s$ %s \quad 1A' % (sf(uB), MS),
       r'Same maximum height ⇒ same vertical component: $u_B\sin60^\circ=20\sin30^\circ=10$ \quad 1M\\$u_B=%s$ %s \quad 1A' % (sf(uB), MS), '1M+1A'),
     P(1, 2, r'比較兩球的飛行時間，並加以解釋。', r'Compare the times of flight of the two balls. Explain your answer.',
       r'飛行時間相同，因為兩者初速度的垂直分量相同（都是 10 %s）。 \quad 1' % MS,
       r'The times of flight are equal because the vertical components of their initial velocities are equal (both 10 %s). \quad 1' % MS, '1'),
     P(2, 3, r'求 A 與 B 的射程之比。', r'Find the ratio of the range of A to that of B.',
       r'時間相同，射程之比 = 水平分量之比 \quad 1M\\$\dfrac{20\cos30^\circ}{%s\cos60^\circ}=%s$（$R_A=%s$ m，$R_B=%s$ m） \quad 1A' % (sf(uB), sf(RA / RB), sf(RA), sf(RB)),
       r'Same time, so ratio of ranges = ratio of horizontal components \quad 1M\\$\dfrac{20\cos30^\circ}{%s\cos60^\circ}=%s$ ($R_A=%s$ m, $R_B=%s$ m) \quad 1A' % (sf(uB), sf(RA / RB), sf(RA), sf(RB)), '1M+1A')]))
assert abs(RA / RB - 3) < 1e-9

# SQ30 難：最高點速率與 θ 的關係、射程比較
u = 10
Q.append(sq(3,
    r'一名學生從水平地面的 O 點以相同速率 10 %s 先後拋出兩個相同的球 P 和 Q，P 與水平成 30°，Q 與水平成 60°（見圖）。%s' % (MS, GT),
    r'A student throws two identical balls P and Q one after the other from point O on level ground with the same speed of 10 %s, P at 30° and Q at 60° to the horizontal (see the figure). %s' % (MS, GTE),
    [P(2, 3, r'分別求 P 和 Q 在最高點時的速率。', r'Find the speeds of P and Q at their highest points.',
       r'最高點速率 $=u\cos\theta$ \quad 1M\\P：$10\cos30^\circ=%s$ %s；Q：$10\cos60^\circ=%s$ %s \quad 1A' % (sf(u * cs(30)), MS, sf(u * cs(60)), MS),
       r'Speed at the top $=u\cos\theta$ \quad 1M\\P: $10\cos30^\circ=%s$ %s; Q: $10\cos60^\circ=%s$ %s \quad 1A' % (sf(u * cs(30)), MS, sf(u * cs(60)), MS), '1M+1A'),
     P(2, 3, r'分別求 P 和 Q 的飛行時間。', r'Find the times of flight of P and Q.',
       r'$t=\dfrac{2u\sin\theta}{g}$ \quad 1M\\$t_P=%s$ s，$t_Q=%s$ s \quad 1A' % (sf(2 * u * sn(30) / g), sf(2 * u * sn(60) / g)),
       r'$t=\dfrac{2u\sin\theta}{g}$ \quad 1M\\$t_P=%s$ s, $t_Q=%s$ s \quad 1A' % (sf(2 * u * sn(30) / g), sf(2 * u * sn(60) / g)), '1M+1A'),
     P(2, 2, r'P 在最高點較快，Q 在空中較久。利用 (a) 及 (b) 的結果解釋為何兩球的射程相同。', r'P is faster at its highest point while Q stays in the air longer. Use the results of (a) and (b) to explain why the two balls have the same range.',
       r'射程 = 水平速度 × 飛行時間；P：$%s\times%s$，Q：$%s\times%s$ \quad 1\\兩者乘積相同（%s m），水平速度較小的 Q 以較長時間補償。 \quad 1' % (sf(u * cs(30)), sf(2 * u * sn(30) / g), sf(u * cs(60)), sf(2 * u * sn(60) / g), sf(u ** 2 * sn(60) / g)),
       r'Range = horizontal velocity × time of flight; P: $%s\times%s$, Q: $%s\times%s$ \quad 1\\The products are equal (%s m): Q’s smaller horizontal velocity is compensated by its longer time. \quad 1' % (sf(u * cs(30)), sf(2 * u * sn(30) / g), sf(u * cs(60)), sf(2 * u * sn(60) / g), sf(u ** 2 * sn(60) / g)), '1+1')],
    **figs(traj2, 30, 60, 'P', 'Q', '')))

# =====================================================================
# S（20）
# =====================================================================
def S1(diff, marks, zh, en, az, ae, lines=4, **kw):
    Q.append(s(diff, marks, lines, zh, en, az, ae, **kw))


def both(z):
    return z, z


# S1 易
u, th = 30, 20
ux, uy = u * cs(th), u * sn(th)
S1(1, 2, r'一個排球被發球後，以 30 %s 的速度離開手，方向在水平之上 20°。求排球初速度的水平分量和垂直分量。' % MS,
   r'A volleyball leaves the server’s hand at 30 %s at 20° above the horizontal. Find the horizontal and vertical components of its initial velocity.' % MS,
   *both(r'$u_x=30\cos20^\circ=%s$ %s \quad 1A\\$u_y=30\sin20^\circ=%s$ %s \quad 1A' % (sf(ux), MS, sf(uy), MS)), lines=3)

# S2 易
u, th = 12, 65
tu = u * sn(th) / g
S1(1, 2, r'一個毽子從地面高度以 12 %s 踢出，方向與水平成 65°。求毽子到達最高點所需的時間。%s' % (MS, GT),
   r'A shuttlecock is kicked from ground level at 12 %s at 65° to the horizontal. Find the time it takes to reach its highest point. %s' % (MS, GTE),
   *both(r'$0=12\sin65^\circ-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tu)), lines=3)

# S3 易
uy = 8.4
Tf = 2 * uy / g
S1(1, 2, r'一個球從水平地面射出，初速度的垂直分量為 8.4 %s（向上）。求球落回同一水平地面前在空中的時間。%s' % (MS, GT),
   r'A ball is launched from level ground. The vertical component of its initial velocity is 8.4 %s (upwards). Find the time the ball spends in the air before landing on the same level ground. %s' % (MS, GTE),
   *both(r'$0=8.4t-\dfrac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(Tf)), lines=3)

# S4 易
u, th = 9.0, 70
H = (u * sn(th)) ** 2 / (2 * g)
S1(1, 2, r'一條魚從水面躍起，躍起時速度為 9.0 %s，方向與水平成 70°。把魚當作質點，求魚到達水面之上的最大高度。%s' % (MS, GT),
   r'A fish leaps out of the water at 9.0 %s at 70° to the horizontal. Treating the fish as a particle, find its maximum height above the water surface. %s' % (MS, GTE),
   *both(r'$0=(9.0\sin70^\circ)^2-2(9.81)H$ \quad 1M\\$H=%s$ m \quad 1A' % sf(H)), lines=3)

# S5 易
u, th = 11, 38
S1(1, 2, r'一個球從地面以 11 %s 拋出，方向與水平成 38°。求球在最高點時的速率，並說明它的方向。%s' % (MS, NA),
   r'A ball is projected from the ground at 11 %s at 38° to the horizontal. Find its speed at the highest point and state its direction. %s' % (MS, NAE),
   r'$v=11\cos38^\circ=%s$ %s \quad 1A\\方向水平（與拋出時的水平分量方向相同）。 \quad 1A' % (sf(u * cs(th)), MS),
   r'$v=11\cos38^\circ=%s$ %s \quad 1A\\The direction is horizontal (same as the horizontal component at launch). \quad 1A' % (sf(u * cs(th)), MS), lines=3)

# S6 易
ux, Tf = 7.5, 1.8
S1(1, 2, r'一個球從水平地面射出，初速度的水平分量為 7.5 %s。球在空中飛行了 1.8 s 後落回同一水平地面。求球的水平射程。%s' % (MS, NA),
   r'A ball is launched from level ground. The horizontal component of its initial velocity is 7.5 %s. It is in the air for 1.8 s before landing on the same level ground. Find the horizontal range. %s' % (MS, NAE),
   r'水平速度不變：$R=u_xt$ \quad 1M\\$=7.5(1.8)=%s$ m \quad 1A' % sf(ux * Tf),
   r'The horizontal velocity is constant: $R=u_xt$ \quad 1M\\$=7.5(1.8)=%s$ m \quad 1A' % sf(ux * Tf), lines=3)

# S7 中
u, th = 17, 28
Tf = 2 * u * sn(th) / g
R = u * cs(th) * Tf
S1(2, 3, r'一個手球從地面高度以 17 %s 拋出，方向與水平成 28°，落在水平地面上。求手球的水平射程。%s' % (MS, GT),
   r'A handball is thrown from ground level at 17 %s at 28° to the horizontal and lands on level ground. Find the horizontal range of the ball. %s' % (MS, GTE),
   r'$t=\dfrac{2(17\sin28^\circ)}{9.81}=%s$ s \quad 1M\\$R=(17\cos28^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(Tf), sf(R)),
   r'$t=\dfrac{2(17\sin28^\circ)}{9.81}=%s$ s \quad 1M\\$R=(17\cos28^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(Tf), sf(Tf), sf(R)))

# S8 中
H, th = 3.5, 62
uy = math.sqrt(2 * g * H)
u = uy / sn(th)
S1(2, 3, r'一個玩具火箭（無動力）從地面被彈射出，方向與水平成 62°，到達 3.5 m 的最大高度。求火箭的射出速率。%s' % GT,
   r'An unpowered toy rocket is catapulted from the ground at 62° to the horizontal and reaches a maximum height of 3.5 m. Find its speed of launch. %s' % GTE,
   *both(r'$u_y=\sqrt{2(9.81)(3.5)}=%s$ %s \quad 1M\\$u\sin62^\circ=%s$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(uy), MS, sf(uy), sf(u), MS)))

# S9 中
Tf, u = 2.2, 15
sth = g * Tf / (2 * u)
a = math.degrees(math.asin(sth))
S1(2, 3, r'一個球從水平地面以 15 %s 拋出，2.2 s 後落回同一水平地面。求拋出方向與水平所成的角。%s' % (MS, GT),
   r'A ball is projected from level ground at 15 %s and lands on the same level ground 2.2 s later. Find the angle of projection above the horizontal. %s' % (MS, GTE),
   *both(r'$2.2=\dfrac{2(15)\sin\theta}{9.81}$ \quad 1M\\$\sin\theta=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (sf(sth), DEG(a))))

# S10 中
R = 45
u = math.sqrt(R * g)
S1(2, 2, r'一名學生想把一個球從水平地面以與水平成 45° 拋出，令它落在 45 m 外的同一水平地面上。求所需的拋出速率。%s' % GT,
   r'A student wants to throw a ball from level ground at 45° to the horizontal so that it lands on the same level ground 45 m away. Find the speed of projection required. %s' % GTE,
   *both(r'$t=\dfrac{2u\sin45^\circ}{9.81}$，$45=(u\cos45^\circ)t=\dfrac{2u^2\sin45^\circ\cos45^\circ}{9.81}=\dfrac{u^2}{9.81}$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u), MS)), lines=3)

# S11 中
u, h = 10, 2.5
v = math.sqrt(u ** 2 - 2 * g * h)
S1(2, 2, r'一塊石從地面以 10 %s 斜向上拋出，方向與水平成 48°。求石在地面之上 2.5 m 時的速率。%s' % (MS, GT),
   r'A stone is thrown obliquely upwards from the ground at 10 %s at 48° to the horizontal. Find its speed when it is 2.5 m above the ground. %s' % (MS, GTE),
   *both(r'$v^2=10^2-2(9.81)(2.5)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS)), lines=3)

# S12 中
u, th, t = 19, 47, 1.8
y = u * sn(th) * t - 0.5 * g * t ** 2
S1(2, 2, r'一個球從水平地面以 19 %s 拋出，方向與水平成 47°。求拋出後 1.8 s 球在地面之上的高度。%s' % (MS, GT),
   r'A ball is projected from level ground at 19 %s at 47° to the horizontal. Find its height above the ground 1.8 s after projection. %s' % (MS, GTE),
   *both(r'$y=(19\sin47^\circ)(1.8)-\dfrac12(9.81)(1.8)^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(y)), lines=3)
assert y > 0

# S13 中
Tf, th = 3.2, 55
uy = g * Tf / 2
ux = uy / math.tan(rad(th))
R = ux * Tf
S1(2, 3, r'一個球從水平地面拋出，方向與水平成 55°，3.2 s 後落回同一水平地面。求球的水平射程。%s' % GT,
   r'A ball is projected from level ground at 55° to the horizontal and lands on the same level ground 3.2 s later. Find the horizontal range of the ball. %s' % GTE,
   r'$u_y=9.81(1.6)=%s$ %s \quad 1M\\$u_x=\dfrac{%s}{\tan55^\circ}=%s$ %s \quad 1M\\$R=%s(3.2)=%s$ m \quad 1A' % (sf(uy), MS, sf(uy), sf(ux), MS, sf(ux), sf(R)),
   r'$u_y=9.81(1.6)=%s$ %s \quad 1M\\$u_x=\dfrac{%s}{\tan55^\circ}=%s$ %s \quad 1M\\$R=%s(3.2)=%s$ m \quad 1A' % (sf(uy), MS, sf(uy), sf(ux), MS, sf(ux), sf(R)))

# S14 中
r = (sn(70) / sn(20)) ** 2
S1(2, 2, r'兩個相同的球從水平地面以相同速率拋出，一個與水平成 70°，另一個與水平成 20°。求兩球最大高度之比（70° 的比 20° 的）。%s' % NA,
   r'Two identical balls are projected from level ground with the same speed, one at 70° and the other at 20° to the horizontal. Find the ratio of their maximum heights (70° ball to 20° ball). %s' % NAE,
   r'$H\propto\sin^2\theta$ \quad 1M\\$\dfrac{\sin^270^\circ}{\sin^220^\circ}=%s$ \quad 1A' % sf(r),
   r'$H\propto\sin^2\theta$ \quad 1M\\$\dfrac{\sin^270^\circ}{\sin^220^\circ}=%s$ \quad 1A' % sf(r), lines=3)

# S15 中
u, th, gm = 5.0, 60, 1.62
Tm = 2 * u * sn(th) / gm
S1(2, 2, r'一名太空人在月球的水平表面上以 5.0 %s 拋出一個工具袋，方向與水平成 60°。月球表面的重力加速度為 1.62 %s，月球沒有大氣。求工具袋在空中的時間。' % (MS, MS2),
   r'An astronaut on the level surface of the Moon throws a tool bag at 5.0 %s at 60° to the horizontal. The acceleration due to gravity on the Moon is 1.62 %s and there is no atmosphere. Find the time the bag spends in the air.' % (MS, MS2),
   *both(r'$t=\dfrac{2(5.0\sin60^\circ)}{1.62}$ \quad 1M\\$=%s$ s \quad 1A' % sf(Tm)), lines=3)

# S16 中
vt, H = 6.0, 4.0
uy = math.sqrt(2 * g * H)
u = math.hypot(vt, uy)
S1(2, 3, r'一個球從地面斜向拋出，到達 4.0 m 的最大高度，在最高點時的速率為 6.0 %s。求球的拋出速率。%s' % (MS, GT),
   r'A ball is projected obliquely from the ground. It reaches a maximum height of 4.0 m and its speed at the highest point is 6.0 %s. Find the speed of projection. %s' % (MS, GTE),
   r'$u_y=\sqrt{2(9.81)(4.0)}=%s$ %s \quad 1M\\$u_x=6.0$ %s（最高點速率） \quad 1M\\$u=\sqrt{6.0^2+%s^2}=%s$ %s \quad 1A' % (sf(uy), MS, MS, sf(uy), sf(u), MS),
   r'$u_y=\sqrt{2(9.81)(4.0)}=%s$ %s \quad 1M\\$u_x=6.0$ %s (speed at the top) \quad 1M\\$u=\sqrt{6.0^2+%s^2}=%s$ %s \quad 1A' % (sf(uy), MS, MS, sf(uy), sf(u), MS))

# S17 難
u, R = 18, 25
s2 = R * g / u ** 2
a1 = math.degrees(math.asin(s2)) / 2
S1(3, 3, r'一名學生用發射器從水平地面以 18 %s 射出小球，要令小球落在 25 m 外的同一水平地面上。求兩個可用的射出角。%s' % (MS, GT),
   r'A student uses a launcher to project a small ball from level ground at 18 %s so that it lands on the same level ground 25 m away. Find the two possible angles of projection. %s' % (MS, GTE),
   r'$t=\dfrac{2(18\sin\theta)}{9.81}$，$25=(18\cos\theta)t=\dfrac{18^2\sin2\theta}{9.81}$，$\sin2\theta=\dfrac{25(9.81)}{18^2}=%s$ \quad 1M\\$2\theta=%s$ 或 %s \quad 1M\\$\theta=%s$ 或 %s \quad 1A' % (sf(s2), DEG(2 * a1), DEG(180 - 2 * a1), DEG(a1), DEG(90 - a1)),
   r'$t=\dfrac{2(18\sin\theta)}{9.81}$, $25=(18\cos\theta)t=\dfrac{18^2\sin2\theta}{9.81}$, $\sin2\theta=\dfrac{25(9.81)}{18^2}=%s$ \quad 1M\\$2\theta=%s$ or %s \quad 1M\\$\theta=%s$ or %s \quad 1A' % (sf(s2), DEG(2 * a1), DEG(180 - 2 * a1), DEG(a1), DEG(90 - a1)))

# S18 難
u, th, h = 14, 40, 3.0
uy = u * sn(th)
disc = math.sqrt(uy ** 2 - 2 * g * h)
t2 = (uy + disc) / g
S1(3, 3, r'一個球從水平地面以 14 %s 拋出，方向與水平成 40°。求球在下降途中經過地面之上 3.0 m 時的時刻（由拋出起計）。%s' % (MS, GT),
   r'A ball is projected from level ground at 14 %s at 40° to the horizontal. Find the time (measured from projection) at which the ball passes 3.0 m above the ground on its way down. %s' % (MS, GTE),
   r'$3.0=(14\sin40^\circ)t-\dfrac12(9.81)t^2$ \quad 1M\\$4.905t^2-%s t+3.0=0$ \quad 1M\\取較大的根：$t=%s$ s \quad 1A' % (sf(uy, 4), sf(t2)),
   r'$3.0=(14\sin40^\circ)t-\dfrac12(9.81)t^2$ \quad 1M\\$4.905t^2-%s t+3.0=0$ \quad 1M\\Take the larger root: $t=%s$ s \quad 1A' % (sf(uy, 4), sf(t2)))

# S19 難
u = 20
a = math.degrees(math.atan(4))
H = (u * sn(a)) ** 2 / (2 * g)
S1(3, 3, r'一個球從水平地面以 20 %s 拋出，它的水平射程等於最大高度。已知 $\dfrac{R}{H}=\dfrac{4}{\tan\theta}$（$R$ 為射程，$H$ 為最大高度，$\theta$ 為拋出角），求球的最大高度。%s' % (MS, GT),
   r'A ball is projected from level ground at 20 %s. Its horizontal range equals its maximum height. Given that $\dfrac{R}{H}=\dfrac{4}{\tan\theta}$ ($R$: range, $H$: maximum height, $\theta$: angle of projection), find the maximum height of the ball. %s' % (MS, GTE),
   *both(r'$\tan\theta=4$，$\theta=%s$ \quad 1M\\$H=\dfrac{(20\sin%s)^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % (DEG(a), DEG(a), sf(H))))

# S20 難
u, th, t = 15, 60, 1.2
ux, uy = u * cs(th), u * sn(th)
vy = uy - g * t
v = math.hypot(ux, vy)
S1(3, 3, r'一個球從水平地面以 15 %s 拋出，方向與水平成 60°。求拋出後 1.2 s 球的速率。%s' % (MS, GT),
   r'A ball is projected from level ground at 15 %s at 60° to the horizontal. Find the speed of the ball 1.2 s after projection. %s' % (MS, GTE),
   *both(r'$v_x=15\cos60^\circ=7.5$ %s，$v_y=15\sin60^\circ-9.81(1.2)=%s$ %s \quad 1M\\$v=\sqrt{7.5^2+%s^2}$ \quad 1M\\$=%s$ %s \quad 1A' % (MS, sf(vy), MS, sf(vy), sf(v), MS)))


# ---------------- 角度符號：數學模式外的「°」改為 $...^\circ$ ----------------
import re as _re


def _deg(t):
    parts = t.split('$')
    for i in range(len(parts)):
        if i % 2 == 0:
            parts[i] = _re.sub(r'(\d+(?:\.\d+)?)°', r'$\1^\\circ$', parts[i])
        else:
            parts[i] = parts[i].replace('°', r'^\circ')
    return '$'.join(parts)


def _fixdeg(o):
    if isinstance(o, str):
        return _deg(o)
    if isinstance(o, list):
        return [_fixdeg(x) for x in o]
    if isinstance(o, dict):
        return {k: _fixdeg(v) for k, v in o.items()}
    return o


Q = [_fixdeg(q) for q in Q]
CHECK = [(_fixdeg(o), _fixdeg(c), l) for o, c, l in CHECK]


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    assert all(q['topic'] == 'angled' for q in Q)
    for q in Q:
        if q['kind'] == 'MC':
            k = [x for x in ('opts', 'opts_zh', 'opts_en') if x in q]
            assert k
            for kk in k:
                assert len(q[kk]) == 4 and len(set(q[kk])) == 4, q[kk]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh']
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert abs(d[1] - 30) <= 3 and abs(d[2] - 50) <= 4 and abs(d[3] - 20) <= 3, d
    return d, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
