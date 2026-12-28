# B8 新題（批次 B8-b6）：拋體綜合應用、斜拋運動（生活情境：球類運動、消防水喉）
import math, random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'mixed': {'zh': '拋體綜合應用', 'en': 'Combined projectile problems'},
          'angled': {'zh': '斜拋運動', 'en': 'Projection at an angle'}}
T = 'angled'
G = 9.81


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


U = r'm s$^{-1}$'
PU = r'kg m s$^{-1}$'


def deg(a):
    return r'$%s^\circ$' % (a if isinstance(a, str) else ('%g' % a))


def o(x, unit, n=3):
    return sf(x, n) + ' ' + unit


def rad(a):
    return math.radians(a)


def comps(u, th):
    return u * math.cos(rad(th)), u * math.sin(rad(th))


def t_down(uy, dy):
    """位移 dy（向上為正）時的較後時刻。"""
    return (uy + math.sqrt(uy * uy - 2 * G * dy)) / G


def t_up(uy, dy):
    return (uy - math.sqrt(uy * uy - 2 * G * dy)) / G


def yat(uy, t):
    return uy * t - 0.5 * G * t * t


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def tr(x, L):
    return (x[0] if L == 'zh' else x[1]) if isinstance(x, tuple) else x


def hatch_ground(x0, x1, y=0.0):
    b = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, y, x1, y)
    xx = x0 + 0.2
    while xx < x1:
        b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (xx, y, xx - 0.15, y - 0.15)
        xx += 0.3
    return b


def scene(L, u, th, h0=0.0, xe=None, ye=0.0, objs=(), dims=(), pts=(), launcher='none', ulab=None,
          thlab=None, W=8.0, H=3.4, blab=None, gl=1.4, xmax_extra=0.0, arc=None):
    """拋體情境圖（等比例）。長度單位為 m；objs: ('post'|'wall'|'net'|'hoop'|'bldg'|'ramp2'|'win', ...)。"""
    ux, uy = comps(u, th)
    if xe is None:
        xe = ux * t_down(uy, ye - h0)
    N = 60
    xs = [xe * i / N for i in range(N + 1)]
    ys = [h0 + x * uy / ux - G * x * x / (2 * ux * ux) for x in xs]
    tops = [max(ys), h0]
    xr = [xe + xmax_extra]
    for ob in objs:
        if ob[0] in ('post', 'wall', 'net', 'hoop'):
            tops.append(ob[2]); xr.append(ob[1])
        elif ob[0] == 'bldg':
            tops.append(ob[3]); xr.append(ob[2])
        elif ob[0] == 'ramp2':
            xr.append(ob[1] + ob[2])
    s = min(W / max(xr), H / max(tops))
    X = lambda x: x * s
    Y = lambda y: y * s
    xR = X(max(xr)) + 0.6
    b = PIC
    xl = (-gl - (0.9 if any(dd[0] == 'dv' and dd[1] == 'L' for dd in dims) else 0)) if launcher in ('block', 'ramp') else -0.8
    b += hatch_ground(xl - 0.2, xR)
    if launcher == 'block':
        b += r'\fill[gray!20] (%.2f,0) rectangle (0,%.3f); \draw[thick] (%.2f,0) -- (%.2f,%.3f) -- (0,%.3f) -- (0,0);' % (
            -gl, Y(h0), -gl, -gl, Y(h0), Y(h0))
        if blab:
            b += r'\node[align=center,font=\footnotesize] at (%.2f,%.3f) {%s};' % (-gl / 2, Y(h0) / 2, tr(blab, L))
    elif launcher == 'ramp':
        a = rad(th)
        xs0 = -Y(h0) / math.tan(a)
        b += r'\fill[gray!20] (%.3f,0) -- (0,%.3f) -- (0,0) -- cycle;' % (xs0, Y(h0))
        b += r'\draw[thick] (%.3f,0) -- (0,%.3f) -- (0,0);' % (xs0, Y(h0))
    elif launcher == 'hose':
        a = rad(th)
        nl = 0.5
        yoff = max(0.0, nl * math.sin(a) + 0.05 - Y(h0))
        y0 = Y(h0) + yoff
        bx, by = -nl * math.cos(a), y0 - nl * math.sin(a)
        b += r'\draw[line width=3pt] (%.3f,%.3f) -- (0,%.3f);' % (bx, by, y0)
        b += r'\draw[thick] (%.3f,%.3f) .. controls (%.3f,%.3f) .. (%.3f,0.03);' % (bx, by, bx - 0.4, 0.03, -1.6)
    if launcher != 'hose':
        yoff = 0.0
    # objects
    for ob in objs:
        k = ob[0]
        if k == 'post':
            x, h, lab = ob[1:4]
            sd = ob[4] if len(ob) > 4 else 'right'
            b += r'\draw[line width=1.4pt] (%.3f,0) -- (%.3f,%.3f); \fill (%.3f,%.3f) circle (2pt);' % (X(x), X(x), Y(h), X(x), Y(h))
            if lab:
                b += r'\node[%s,font=\footnotesize,inner sep=3pt] at (%.3f,%.3f) {%s};' % (sd, X(x), min(Y(h) / 2, 0.25), tr(lab, L))
        elif k == 'wall':
            _, x, h, lab = ob
            b += r'\fill[gray!35] (%.3f,0) rectangle (%.3f,%.3f); \draw[thick] (%.3f,0) rectangle (%.3f,%.3f);' % (X(x) - 0.07, X(x) + 0.07, Y(h), X(x) - 0.07, X(x) + 0.07, Y(h))
            if lab:
                b += r'\node[right,font=\footnotesize,inner sep=3pt] at (%.3f,%.3f) {%s};' % (X(x) + 0.07, Y(h) / 2, tr(lab, L))
        elif k == 'net':
            _, x, h, lab = ob
            b += r'\draw[thick] (%.3f,0) -- (%.3f,%.3f); \draw[line width=2pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x), X(x), Y(h), X(x), Y(h) - 0.12, X(x), Y(h))
            if lab:
                b += r'\node[right,font=\footnotesize,inner sep=3pt] at (%.3f,%.3f) {%s};' % (X(x), Y(h) / 2, tr(lab, L))
        elif k == 'hoop':
            _, x, h, lab = ob
            hw = max(0.23 * s, 0.18)
            b += r'\draw[line width=1.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x) - hw, Y(h), X(x) + hw, Y(h))
            b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
                X(x) - hw, Y(h), X(x) - hw * 0.6, Y(h) - 0.25, X(x) + hw, Y(h), X(x) + hw * 0.6, Y(h) - 0.25,
                X(x) + hw, Y(h) - 0.0, X(x) + hw + 0.12, Y(h))
            b += r'\draw[line width=1.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x) + hw + 0.12, Y(h) - 0.25, X(x) + hw + 0.12, Y(h) + 0.6)
            b += r'\draw[thick] (%.3f,0) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x) + hw + 0.55, X(x) + hw + 0.55, Y(h) + 0.1, X(x) + hw + 0.12, Y(h) + 0.1)
            if lab:
                b += r'\node[above,font=\footnotesize,inner sep=3pt] at (%.3f,%.3f) {%s};' % (X(x) + hw + 0.12, Y(h) + 0.6, tr(lab, L))
        elif k == 'bldg':
            _, x0, x1, h, lab = ob
            b += r'\fill[gray!15] (%.3f,0) rectangle (%.3f,%.3f); \draw[thick] (%.3f,0) rectangle (%.3f,%.3f);' % (X(x0), X(x1), Y(h), X(x0), X(x1), Y(h))
            if lab:
                b += r'\node[rotate=90,font=\footnotesize] at (%.3f,%.3f) {%s};' % ((X(x0) + X(x1)) / 2, Y(h) * 0.3, tr(lab, L))
        elif k == 'win':
            _, x, y, lab = ob
            b += r'\fill[white] (%.3f,%.3f) rectangle (%.3f,%.3f); \draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (X(x) - 0.01, Y(y) - 0.18, X(x) + 0.3, Y(y) + 0.18, X(x) - 0.01, Y(y) - 0.18, X(x) + 0.3, Y(y) + 0.18)
            if lab:
                b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (X(x) + 0.3, Y(y), tr(lab, L))
        elif k == 'ramp2':
            _, x, w, h = ob
            b += r'\fill[gray!20] (%.3f,0) -- (%.3f,%.3f) -- (%.3f,0) -- cycle; \draw[thick] (%.3f,0) -- (%.3f,%.3f) -- (%.3f,0);' % (
                X(x), X(x), Y(h), X(x + w), X(x), X(x), Y(h), X(x + w))
    # path
    b += r'\draw[dashed,thick] plot coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (X(x), Y(y) + yoff * (1 - x / xe)) for x, y in zip(xs, ys))
    Yl = Y(h0) + yoff
    b += r'\fill (0,%.3f) circle (2.2pt);' % Yl
    # velocity arrow + angle
    a = rad(th)
    if ulab:
        ex, ey = 1.35 * math.cos(a), Yl + 1.35 * math.sin(a)
        b += r'\draw[very thick,-{Stealth[length=2.6mm]}] (0,%.3f) -- (%.3f,%.3f);' % (Yl, ex, ey)
        anc = 'above left' if th > 1 else ('above' if th >= 0 else 'right')
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc, ex, ey, tr(ulab, L))
    if thlab:
        rl_ = min(2.2, max(1.0, 0.6 / max(math.sin(abs(a)), 0.01)))
        ra = 0.7 if abs(th) >= 30 else (0.95 if th > 0 else rl_ - 0.6)
        if arc:
            ra, rl_ = arc
        b += r'\draw[densely dotted] (0,%.3f) -- (%.3f,%.3f);' % (Yl, max(1.25, ra + 0.35), Yl)
        b += r'\draw (%.3f,%.3f) arc (0:%.2f:%.3f);' % (ra, Yl, th, ra)
        if 0 < th < 30 and not arc:
            ra = 0.95
            b += r'\node[right,font=\footnotesize,inner sep=1pt] at (%.3f,%.3f) {%s};' % (ra * math.cos(a / 2), Yl + ra * math.sin(a / 2), thlab)
        else:
            b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (rl_ * math.cos(a / 2) + 0.08, Yl + rl_ * math.sin(a / 2), thlab)
    for p in pts:
        x, y, lab, anc = p
        b += r'\fill (%.3f,%.3f) circle (2pt); \node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (X(x), Y(y), anc, X(x), Y(y), tr(lab, L))
    k = 0
    for d in dims:
        if d[0] == 'dh':
            _, x1, x2, lab = d
            yy = -0.45 - 0.55 * k
            k += 1
            b += r'\draw[gray] (%.3f,-0.15) -- (%.3f,%.3f) (%.3f,-0.15) -- (%.3f,%.3f);' % (X(x1), X(x1), yy - 0.12, X(x2), X(x2), yy - 0.12)
            b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below,inner sep=2pt] {%s};' % (X(x1), yy, X(x2), yy, tr(lab, L))
        elif d[0] == 'dv':
            _, x, y1, y2, lab, side = d[:6]
            xc = d[6] if len(d) > 6 else x
            XP = (lambda q: -gl) if x == 'L' else X
            xx = XP(x) + (0.25 if side == 'right' else -0.25)
            b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (XP(xc), Y(y2), xx + (0.1 if side == 'right' else -0.1), Y(y2))
            b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (xx, Y(y1), xx, Y(y2), side, tr(lab, L))
    return b + END


def table(rows, hw=2.6, cw=1.35, rh=0.62):
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    Hh = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -Hh)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Hh)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tfigs(rows_zh, rows_en, **k):
    return {'fig_zh': table(rows_zh, **k), 'fig_en': table(rows_en, **k)}


# ---------------- 題目 helper ----------------
Q = []
CHECK = []
_SEQ = list('ABCD' * 13)
random.Random(886).shuffle(_SEQ)
_K = [0]


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    """答案字母自動分配；why 內 @0 為答案字母，@1 @2 @3 為 wrong 各項的字母。"""
    letter = _SEQ[_K[0]]
    _K[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    lets = [letter] + ['ABCD'[opts.index(w)] for w in wrong]
    for i in range(4):
        why_zh = why_zh.replace('@%d' % i, lets[i])
        why_en = why_en.replace('@%d' % i, lets[i])
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(x, tuple) for x in opts):
        d['opts_zh'] = [x[0] if isinstance(x, tuple) else x for x in opts]
        d['opts_en'] = [x[1] if isinstance(x, tuple) else x for x in opts]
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


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


NA = '忽略空氣阻力。'
NAe = 'Neglect air resistance.'



# =====================================================================
# 斜拋運動：MC（17）
# =====================================================================
T = 'angled'

# A1 易：分量
u, th = 28.0, 35
ux, uy = comps(u, th)
mc(1, r'一名學生在水平草地上把高爾夫球以 28 %s 的速率擊出，擊出方向與水平成 $35^\circ$。%s球的初速度的水平分量是多少？' % (U, NA),
   r'A student hits a golf ball from level grass at 28 %s at $35^\circ$ to the horizontal. %s What is the horizontal component of the initial velocity of the ball?' % (U, NAe),
   o(ux, U), [o(uy, U), o(u, U, 2), o(u / math.cos(rad(th)), U)],
   r'水平分量 $u_x=u\cos35^\circ=28\cos35^\circ=%s$ %s（@0）。@1 用了 $\sin35^\circ$，即垂直分量；@2 沒有分解初速；@3 誤把 $u$ 除以 $\cos35^\circ$。' % (sf(ux), U),
   r'$u_x=u\cos35^\circ=28\cos35^\circ=%s$ %s (@0). @1 uses $\sin35^\circ$ (the vertical component); @2 does not resolve the velocity; @3 wrongly divides $u$ by $\cos35^\circ$.' % (sf(ux), U))

# A2 易：判斷（同一水平落地）
mc(1, r'一名學生在沙灘上把排球斜向上拋出，排球其後落回與拋出點相同的高度。%s以下哪些陳述是正確的？\\(1) 排球上升所需的時間等於下降所需的時間。\\(2) 排球落回拋出點高度時的速率等於拋出時的速率。\\(3) 排球在最高點時的動能為零。' % NA,
   r'A student throws a volleyball upwards at an angle on a beach. The ball later returns to the height from which it was thrown. %s Which of the following statements is/are correct?\\(1) The time taken for the ball to rise equals the time taken for it to fall.\\(2) The speed of the ball when it returns to the launch height equals its launch speed.\\(3) The kinetic energy of the ball at the highest point is zero.' % NAe,
   st('12'), [st('1'), st('23'), st('123')],
   r'垂直方向是對稱的勻加速運動，上升和下降時間相同，(1) 正確。回到同一高度時垂直分量大小不變（方向相反）、水平分量不變，所以速率相同，(2) 正確。最高點仍有水平速度，動能不為零，(3) 錯誤。答案 @0。',
   r'The vertical motion is symmetric uniform acceleration, so the rising and falling times are equal: (1) is correct. At the same height the vertical component has the same magnitude (opposite direction) and the horizontal component is unchanged, so the speed is the same: (2) is correct. At the top the ball still has a horizontal velocity, so its KE is not zero: (3) is wrong. Answer @0.')

# A3 易：到最高點時間（消防水喉）
u, th = 14.0, 65
ux, uy = comps(u, th)
mc(1, r'一名消防員把水喉的噴嘴放在地面，水以 14 %s 的速率射出，方向與水平成 $65^\circ$。視水為一連串質點，%s水由噴嘴到達最高點需時多少？' % (U, NA),
   r'A firefighter places the nozzle of a hose on the ground. Water leaves it at 14 %s at $65^\circ$ to the horizontal. Treat the water as a stream of particles and neglect air resistance. How long does the water take to reach its highest point from the nozzle?' % U,
   o(uy / G, 's'), [o(ux / G, 's'), o(2 * uy / G, 's'), o(u / G, 's')],
   r'在最高點垂直分速度為零：$t=\dfrac{u\sin65^\circ}{g}=\dfrac{%s}{9.81}=%s$ s（@0）。@1 用了水平分量；@2 是整段飛行時間；@3 沒有分解初速。' % (sf(uy), sf(uy / G)),
   r'At the top the vertical velocity is zero: $t=\dfrac{u\sin65^\circ}{g}=\dfrac{%s}{9.81}=%s$ s (@0). @1 uses the horizontal component; @2 is the whole time of flight; @3 does not resolve the velocity.' % (sf(uy), sf(uy / G)))

# A4 易：最大射程角度
mc(1, r'在操場上，一名學生用一支水槍從地面射水，每次射出的速率都相同，只改變射出方向與水平所成的角。水落在同一水平地面上。%s哪一個角度令水的射程最大？' % NA,
   r'In a playground, a student fires water from a water gun at ground level. The speed of the water is the same every time; only the angle to the horizontal is changed. The water lands on the same level ground. %s Which angle gives the greatest range?' % NAe,
   deg(45), [deg(30), deg(60), deg(90)],
   r'把初速分解：$u_x=u\cos\theta$，$u_y=u\sin\theta$。飛行時間 $t=\dfrac{2u_y}{g}$，射程 $R=u_xt=\dfrac{2u_xu_y}{g}$，即射程與兩個分量的乘積 $u_xu_y$ 成正比。角度愈大，$u_y$ 愈大（飛行時間愈長），但 $u_x$ 愈小，兩者此消彼長。由於 $u_x^2+u_y^2=u^2$ 不變，而 $(u_x-u_y)^2\geq0$，所以 $u_xu_y\leq\dfrac{u^2}{2}$，當 $u_x=u_y$，即 $\theta=45^\circ$ 時乘積最大，射程最大（@0）。例如 $u=10$ %s 時，$30^\circ$ 及 $60^\circ$ 的 $u_xu_y$ 都是 $8.66\times5.00=43.3$，而 $45^\circ$ 的是 $7.07\times7.07=50.0$。$90^\circ$ 時 $u_x=0$，射程為零。' % U,
   r'Resolve the initial velocity: $u_x=u\cos\theta$, $u_y=u\sin\theta$. The time of flight is $t=\dfrac{2u_y}{g}$, so the range $R=u_xt=\dfrac{2u_xu_y}{g}$, i.e. the range is proportional to the product $u_xu_y$. A larger angle gives a larger $u_y$ (longer flight) but a smaller $u_x$. Since $u_x^2+u_y^2=u^2$ is fixed and $(u_x-u_y)^2\geq0$, $u_xu_y\leq\dfrac{u^2}{2}$; the product, and hence the range, is greatest when $u_x=u_y$, i.e. $\theta=45^\circ$ (@0). For example, with $u=10$ %s, $u_xu_y=8.66\times5.00=43.3$ for both $30^\circ$ and $60^\circ$, but $7.07\times7.07=50.0$ for $45^\circ$. At $90^\circ$, $u_x=0$ and the range is zero.' % U)

# A5 易：垂直分量加倍
mc(1, r'一個足球從水平地面被踢出，落回同一水平地面。如果踢出時速度的垂直分量增至原來的兩倍，而水平分量不變，足球的射程會變為原來的多少倍？%s' % NA,
   r'A football is kicked from level ground and lands on the same level ground. If the vertical component of its initial velocity is doubled while the horizontal component is unchanged, how many times the original range does the new range become? %s' % NAe,
   ('2 倍', '2 times'), [('4 倍', '4 times'), ('1 倍（不變）', '1 time (unchanged)'), (r'$\sqrt{2}$ 倍', r'$\sqrt{2}$ times')],
   r'飛行時間 $t=\dfrac{2u_y}{g}$ 加倍，水平分量不變，射程 $=u_x t$ 也加倍（@0）。@1 誤以為射程與 $u_y^2$ 成正比（那是最大高度）；@2 以為射程只由水平分量決定；@3 誤以為射程與 $\sqrt{u_y}$ 成正比。',
   r'The time of flight $t=\dfrac{2u_y}{g}$ doubles and $u_x$ is unchanged, so the range $u_x t$ doubles (@0). @1 confuses it with the maximum height, which is proportional to $u_y^2$; @2 thinks the range depends only on $u_x$; @3 wrongly takes the range to be proportional to $\sqrt{u_y}$.')

# A6 中：飛行時間
u, th = 22.0, 28
ux, uy = comps(u, th)
T6 = 2 * uy / G
mc(2, r'一名守門員在水平草地上把足球以 22 %s 的速率踢出，踢出方向與水平成 $28^\circ$，足球落回同一水平的草地。%s足球在空中的時間是多少？' % (U, NA),
   r'A goalkeeper kicks a football from level grass at 22 %s at $28^\circ$ to the horizontal. The ball lands on the same level grass. %s How long is the ball in the air?' % (U, NAe),
   o(T6, 's'), [o(uy / G, 's'), o(2 * ux / G, 's'), o(2 * u / G, 's')],
   r'$u_y=22\sin28^\circ=%s$ %s，$t=\dfrac{2u_y}{g}=%s$ s（@0）。@1 只是上升時間；@2 用了 $\cos28^\circ$；@3 沒有分解初速。' % (sf(uy), U, sf(T6)),
   r'$u_y=22\sin28^\circ=%s$ %s, $t=\dfrac{2u_y}{g}=%s$ s (@0). @1 is only the rising time; @2 uses $\cos28^\circ$; @3 does not resolve the velocity.' % (sf(uy), U, sf(T6)))

# A7 中：射程（高爾夫）
u, th = 35.0, 40
ux, uy = comps(u, th)
t7 = 2 * uy / G
R7 = ux * t7
mc(2, r'一名高爾夫球手在水平球道上把球以 35 %s 的速率擊出，擊出方向與水平成 $40^\circ$。%s球落在球道上的一點與擊球點相距多遠？' % (U, NA),
   r'A golfer hits a ball on a level fairway at 35 %s at $40^\circ$ to the horizontal. %s How far from the hitting point does the ball land on the fairway?' % (U, NAe),
   o(R7, 'm'), [o(R7 / 2, 'm'), o(u * t7, 'm'), o(uy * t7, 'm')],
   r'$t=\dfrac{2(35\sin40^\circ)}{9.81}=%s$ s，射程 $=(35\cos40^\circ)(%s)=%s$ m（@0）。@1 只用了上升時間；@2 用了初速率而非水平分量；@3 用了垂直分量乘時間。' % (sf(t7), sf(t7), sf(R7)),
   r'$t=\dfrac{2(35\sin40^\circ)}{9.81}=%s$ s, range $=(35\cos40^\circ)(%s)=%s$ m (@0). @1 uses only the rising time; @2 uses the speed instead of the horizontal component; @3 multiplies the vertical component by the time.' % (sf(t7), sf(t7), sf(R7)))

# A8 中：最大高度（水喉）
u, th = 17.0, 58
ux, uy = comps(u, th)
H8 = uy ** 2 / (2 * G)
mc(2, r'園丁把水喉的噴嘴貼近地面，水以 17 %s 射出，方向與水平成 $58^\circ$。視水為一連串質點，%s水柱的最高點離地多高？' % (U, NA),
   r'A gardener holds the nozzle of a hose close to the ground. Water leaves it at 17 %s at $58^\circ$ to the horizontal. Treat the water as particles and neglect air resistance. How high above the ground is the highest point of the water jet?' % U,
   o(H8, 'm'), [o(u * u / (2 * G), 'm'), o(uy ** 2 / G, 'm'), o((ux ** 2) / (2 * G), 'm')],
   r'$u_y=17\sin58^\circ=%s$ %s，$H=\dfrac{u_y^2}{2g}=%s$ m（@0）。@1 用了整個初速率；@2 漏了分母的 2；@3 用了水平分量。' % (sf(uy), U, sf(H8)),
   r'$u_y=17\sin58^\circ=%s$ %s, $H=\dfrac{u_y^2}{2g}=%s$ m (@0). @1 uses the whole speed; @2 misses the 2 in the denominator; @3 uses the horizontal component.' % (sf(uy), U, sf(H8)))

# A9 中：互餘角
mc(2, r'兩名學生在水平草地上以相同速率踢出足球，一個方向與水平成 $25^\circ$，另一個成 $65^\circ$。兩球都落回同一水平草地。%s以下哪些陳述是正確的？\\(1) 兩球的射程相同。\\(2) 以 $65^\circ$ 踢出的球在空中的時間較長。\\(3) 兩球所達到的最大高度相同。' % NA,
   r'Two students kick footballs from level grass with the same speed, one at $25^\circ$ and the other at $65^\circ$ to the horizontal. Both balls land on the same level grass. %s Which of the following statements is/are correct?\\(1) The two balls have the same range.\\(2) The ball kicked at $65^\circ$ stays in the air longer.\\(3) The two balls reach the same maximum height.' % NAe,
   st('12'), [st('2'), st('13'), st('123')],
   r'射程正比於 $\sin\theta\cos\theta$，而 $\sin25^\circ\cos25^\circ=\sin65^\circ\cos65^\circ$，(1) 正確。$65^\circ$ 的垂直分量較大，時間 $\dfrac{2u\sin\theta}{g}$ 較長，(2) 正確；最大高度 $\dfrac{(u\sin\theta)^2}{2g}$ 也較大，(3) 錯誤。答案 @0。',
   r'The range is proportional to $\sin\theta\cos\theta$ and $\sin25^\circ\cos25^\circ=\sin65^\circ\cos65^\circ$, so (1) is correct. At $65^\circ$ the vertical component is larger, so the time $\dfrac{2u\sin\theta}{g}$ is longer: (2) is correct; the maximum height $\dfrac{(u\sin\theta)^2}{2g}$ is also larger, so (3) is wrong. Answer @0.')

# A10 中：某時刻高度（網球高吊球）
u, th, t = 16.0, 50, 1.8
ux, uy = comps(u, th)
y10 = yat(uy, t)
mc(2, r'一名網球員打出一個高吊球，球離開球拍時的速度為 16 %s，方向與水平成 $50^\circ$。取擊球點為原點。%s擊球後 1.8 s，球在擊球點之上多高？' % (U, NA),
   r'A tennis player hits a lob. The ball leaves the racket at 16 %s at $50^\circ$ to the horizontal. Take the hitting point as the origin. %s How high above the hitting point is the ball 1.8 s after it is hit?' % (U, NAe),
   o(y10, 'm'), [o(uy * t, 'm'), o(ux * t - 0.5 * G * t * t, 'm'), o(uy * t + 0.5 * G * t * t, 'm')],
   r'$y=(16\sin50^\circ)(1.8)-\frac{1}{2}(9.81)(1.8)^2=%s-%s=%s$ m（@0）。@1 忽略了重力；@2 用了 $\cos50^\circ$；@3 把重力的項加了上去。' % (sf(uy * t), sf(0.5 * G * t * t), sf(y10)),
   r'$y=(16\sin50^\circ)(1.8)-\frac{1}{2}(9.81)(1.8)^2=%s-%s=%s$ m (@0). @1 ignores gravity; @2 uses $\cos50^\circ$; @3 adds the gravity term.' % (sf(uy * t), sf(0.5 * G * t * t), sf(y10)))

# A11 中：到最高點時的水平距離
u, th = 20.0, 40
ux, uy = comps(u, th)
tt = uy / G
mc(2, r'一個欖球從水平草地被踢出，速度為 20 %s，方向與水平成 $40^\circ$。%s欖球到達最高點時，與踢球點的水平距離是多少？' % (U, NA),
   r'A rugby ball is kicked from level grass at 20 %s at $40^\circ$ to the horizontal. %s What is the horizontal distance of the ball from the kicking point when it reaches its highest point?' % (U, NAe),
   o(ux * tt, 'm'), [o(2 * ux * tt, 'm'), o(uy * tt, 'm'), o(u * tt, 'm')],
   r'$t=\dfrac{20\sin40^\circ}{9.81}=%s$ s，$x=(20\cos40^\circ)(%s)=%s$ m（@0）。@1 是整個射程；@2 用了垂直分量；@3 用了初速率。' % (sf(tt), sf(tt), sf(ux * tt)),
   r'$t=\dfrac{20\sin40^\circ}{9.81}=%s$ s, $x=(20\cos40^\circ)(%s)=%s$ m (@0). @1 is the whole range; @2 uses the vertical component; @3 uses the speed.' % (sf(tt), sf(tt), sf(ux * tt)))

# A12 中：v–t 圖描述
mc(2, r'一個籃球從地面斜向上拋出，最後落回地面。取向上為正。%s以下哪一項正確描述籃球的水平分速度–時間圖和垂直分速度–時間圖？' % NA,
   r'A basketball is thrown upwards at an angle from the ground and later lands on the ground. Take upward as positive. %s Which of the following correctly describes the graph of horizontal velocity against time and the graph of vertical velocity against time?' % NAe,
   ('水平：水平直線；垂直：斜率為負的直線，由正值減至負值', 'horizontal: a horizontal line; vertical: a straight line of negative slope, from a positive value to a negative value'),
   [('水平：斜率為負的直線；垂直：水平直線', 'horizontal: a straight line of negative slope; vertical: a horizontal line'),
    ('水平：水平直線；垂直：先減至零後再增加的 V 形線', 'horizontal: a horizontal line; vertical: a V-shaped line that falls to zero and then rises'),
    ('水平：水平直線；垂直：斜率為負的直線，由正值減至零便停止', 'horizontal: a horizontal line; vertical: a straight line of negative slope, from a positive value to zero only')],
   r'水平方向沒有加速度，水平分速度不變；垂直方向加速度恆為 $-g$，垂直分速度–時間圖是斜率 $-9.81$ 的直線，越過零後變為負值（@0）。@2 的 V 形是把速率與速度混淆；@3 忽略了下降段；@1 把兩方向弄錯。',
   r'There is no horizontal acceleration, so the horizontal velocity is constant; the vertical acceleration is always $-g$, so the $v_y$–$t$ graph is a straight line of slope $-9.81$ that crosses zero and becomes negative (@0). The V shape in @2 confuses speed with velocity; @3 ignores the falling part; @1 swaps the two directions.')

# A13 中：相同最大高度
mc(2, r'在水平地面上，球 X 以與水平成 $30^\circ$ 的方向拋出，球 Y 以與水平成 $60^\circ$ 的方向拋出，兩球達到相同的最大高度，並落回同一水平地面。%s以下哪些陳述是正確的？\\(1) 兩球在空中的時間相同。\\(2) X 的射程較大。\\(3) X 在最高點的速率較大。' % NA,
   r'On level ground, ball X is thrown at $30^\circ$ to the horizontal and ball Y at $60^\circ$ to the horizontal. The two balls reach the same maximum height and land on the same level ground. %s Which of the following statements is/are correct?\\(1) The two balls stay in the air for the same time.\\(2) X has a greater range.\\(3) X has a greater speed at its highest point.' % NAe,
   st('123'), [st('1'), st('12'), st('23')],
   r'最大高度相同，所以初速的垂直分量相同，飛行時間相同，(1) 正確。$u_y$ 相同時，$30^\circ$ 的水平分量 $u_y/\tan30^\circ$ 較 $60^\circ$ 的 $u_y/\tan60^\circ$ 大，所以 X 的射程較大，(2) 正確；最高點速率等於水平分量，X 較大，(3) 正確。答案 @0。',
   r'Same maximum height means the same vertical component, so the same time of flight: (1) is correct. With the same $u_y$, the horizontal component $u_y/\tan30^\circ$ is larger than $u_y/\tan60^\circ$, so X has the greater range: (2) is correct; the speed at the top equals the horizontal component, so X is faster there: (3) is correct. Answer @0.')

# A14 中：由射程和時間求初速
R, t = 36.0, 2.4
ux, uy = R / t, G * t / 2
u14 = math.hypot(ux, uy)
mc(2, r'一個足球從水平草地被踢出，落回同一水平草地。足球在空中歷時 2.4 s，落點與踢球點相距 36 m。%s足球被踢出時的速率是多少？' % NA,
   r'A football is kicked from level grass and lands on the same level grass. It is in the air for 2.4 s and lands 36 m from the kicking point. %s What is the speed of the ball when it is kicked?' % NAe,
   o(u14, U), [o(ux, U), o(uy, U), o(ux + uy, U)],
   r'$u_x=\dfrac{36}{2.4}=%s$ %s；上升時間 1.2 s，$u_y=(9.81)(1.2)=%s$ %s；$u=\sqrt{u_x^2+u_y^2}=%s$ %s（@0）。@1 只有水平分量；@2 只有垂直分量；@3 把兩個分量直接相加。' % (sf(ux), U, sf(uy), U, sf(u14), U),
   r'$u_x=\dfrac{36}{2.4}=%s$ %s; rising time 1.2 s, so $u_y=(9.81)(1.2)=%s$ %s; $u=\sqrt{u_x^2+u_y^2}=%s$ %s (@0). @1 is only the horizontal component; @2 only the vertical component; @3 adds the components directly.' % (sf(ux), U, sf(uy), U, sf(u14), U))

# A15 難：最大高度之比
mc(3, r'兩支相同的水槍在水平地面上以相同速率射水，水槍 P 的方向與水平成 $30^\circ$，水槍 Q 的方向與水平成 $45^\circ$。視水為質點，%sP 的水柱最大高度與 Q 的水柱最大高度之比是多少？' % NA,
   r'Two identical water guns on level ground fire water at the same speed. Gun P points at $30^\circ$ to the horizontal and gun Q at $45^\circ$. Treat the water as particles and neglect air resistance. What is the ratio of the maximum height of P’s jet to that of Q’s jet?',
   '1 : 2', [r'1 : $\sqrt{2}$', '2 : 3', '2 : 1'],
   r'$H=\dfrac{(u\sin\theta)^2}{2g}\propto\sin^2\theta$，比例 $=\sin^230^\circ:\sin^245^\circ=\frac{1}{4}:\frac{1}{2}=1:2$（@0）。@1 漏了平方；@2 誤以為與角度成正比（$30:45$）；@3 倒轉了比例。',
   r'$H=\dfrac{(u\sin\theta)^2}{2g}\propto\sin^2\theta$, ratio $=\sin^230^\circ:\sin^245^\circ=\frac{1}{4}:\frac{1}{2}=1:2$ (@0). @1 misses the square; @2 assumes proportionality to the angle ($30:45$); @3 inverts the ratio.')

# A16 難：速率加倍
mc(3, r'一名學生在水平地面上把一個球斜向上拋出。他再以相同方向、兩倍的速率把球拋出。%s與第一次比較，以下哪些陳述是正確的？\\(1) 球在空中的時間變為兩倍。\\(2) 射程變為兩倍。\\(3) 最大高度變為四倍。' % NA,
   r'A student throws a ball upwards at an angle from level ground. He then throws it again in the same direction at twice the speed. %s Compared with the first throw, which of the following statements is/are correct?\\(1) The time in the air is doubled.\\(2) The range is doubled.\\(3) The maximum height becomes four times as large.' % NAe,
   st('13'), [st('12'), st('3'), st('123')],
   r'$u_x$、$u_y$ 都加倍。時間 $\dfrac{2u_y}{g}$ 加倍，(1) 正確；射程 $u_x t$ 變為 $2\times2=4$ 倍，(2) 錯誤；最大高度 $\dfrac{u_y^2}{2g}$ 變為 4 倍，(3) 正確。答案 @0。',
   r'Both $u_x$ and $u_y$ double. The time $\dfrac{2u_y}{g}$ doubles: (1) is correct; the range $u_x t$ becomes $2\times2=4$ times: (2) is wrong; the maximum height $\dfrac{u_y^2}{2g}$ becomes 4 times: (3) is correct. Answer @0.')

# A17 難：由某時刻高度逆推飛行時間
t1, y1 = 0.50, 4.2
uy = (y1 + 0.5 * G * t1 * t1) / t1
T17 = 2 * uy / G
wrong_uy = y1 / t1
mc(3, r'一個足球從水平草地被斜向上踢出。踢出後 0.50 s，足球在草地之上 4.2 m（仍在上升）。%s足球由踢出至落回草地共歷時多少？' % NA,
   r'A football is kicked upwards at an angle from level grass. 0.50 s after the kick, the ball is 4.2 m above the grass (still rising). %s What is the total time from the kick until the ball lands on the grass?' % NAe,
   o(T17, 's'), [o(2 * wrong_uy / G, 's'), o(uy / G, 's'), o(2 * T17, 's')],
   r'$4.2=u_y(0.50)-\frac{1}{2}(9.81)(0.50)^2$，$u_y=%s$ %s；$t=\dfrac{2u_y}{g}=%s$ s（@0）。@1 以 $u_y=\dfrac{4.2}{0.50}$ 計算，忽略了重力；@2 只是上升時間；@3 把時間多乘了 2。' % (sf(uy), U, sf(T17)),
   r'$4.2=u_y(0.50)-\frac{1}{2}(9.81)(0.50)^2$, so $u_y=%s$ %s; $t=\dfrac{2u_y}{g}=%s$ s (@0). @1 takes $u_y=\dfrac{4.2}{0.50}$, ignoring gravity; @2 is only the rising time; @3 doubles the time once too often.' % (sf(uy), U, sf(T17)))


# =====================================================================
# 斜拋運動：SQ（10）
# =====================================================================
T = 'angled'

# SA1 易：高爾夫球
u, th = 30.0, 32
ux, uy = comps(u, th)
t = 2 * uy / G
R = ux * t
sq(1, r'一名學生在水平的練習場上把高爾夫球以 30 %s 的速率擊出，擊出方向與水平成 $32^\circ$，球落回同一水平地面上（圖中不按比例）。%s' % (U, NA),
   r'A student hits a golf ball on a level practice ground at 30 %s at $32^\circ$ to the horizontal. The ball lands on the same level ground (not to scale). %s' % (U, NAe),
   [P(2, 2, r'求球的初速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the initial velocity.',
      r'$u_x=30\cos32^\circ=%s$ %s \quad 1A\\$u_y=30\sin32^\circ=%s$ %s \quad 1A' % (sf(ux), U, sf(uy), U),
      r'$u_x=30\cos32^\circ=%s$ %s \quad 1A\\$u_y=30\sin32^\circ=%s$ %s \quad 1A' % (sf(ux), U, sf(uy), U), '1A+1A'),
    P(2, 3, r'求球在空中的時間。', r'Find the time the ball is in the air.',
      r'$0=u_yt-\frac{1}{2}gt^2$ \quad 1M\\$t=\dfrac{2(%s)}{9.81}=%s$ s \quad 1A' % (sf(uy), sf(t)),
      r'$0=u_yt-\frac{1}{2}gt^2$ \quad 1M\\$t=\dfrac{2(%s)}{9.81}=%s$ s \quad 1A' % (sf(uy), sf(t)), '1M+1A'),
    P(1, 2, r'求球的落點與擊球點的距離 $R$。', r'Find the distance $R$ between the landing point and the hitting point.',
      r'$R=u_xt=(%s)(%s)=%s$ m \quad 1A' % (sf(ux), sf(t), sf(R)),
      r'$R=u_xt=(%s)(%s)=%s$ m \quad 1A' % (sf(ux), sf(t), sf(R)), '1A')],
   **figs(scene, u, th, ulab='30 ' + U, thlab=deg(32), dims=[('dh', 0, R, '$R$')], H=2.6))

# SA2 易：水喉最高點
u, th = 14.0, 50
ux, uy = comps(u, th)
H1 = uy ** 2 / (2 * G)
uy2 = u * math.sin(rad(70))
H2 = uy2 ** 2 / (2 * G)
sq(1, r'一名清潔工人把水喉的噴嘴放在地面上，水以 14 %s 的速率射出，方向與水平成 $50^\circ$，落在同一水平地面上。視水為一連串質點，%s' % (U, NA),
   r'A cleaner places the nozzle of a hose on the ground. Water leaves it at 14 %s at $50^\circ$ to the horizontal and lands on the same level ground. Treat the water as particles and neglect air resistance.' % U,
   [P(2, 3, r'求水柱的最大高度。', r'Find the maximum height of the water jet.',
      r'$u_y=14\sin50^\circ=%s$ %s \quad 1M\\$H=\dfrac{u_y^2}{2g}=%s$ m \quad 1A' % (sf(uy), U, sf(H1)),
      r'$u_y=14\sin50^\circ=%s$ %s \quad 1M\\$H=\dfrac{u_y^2}{2g}=%s$ m \quad 1A' % (sf(uy), U, sf(H1)), '1M+1A'),
    P(1, 2, r'解釋為何水點在最高點時的速率不是零。', r'Explain why the speed of a water particle at the highest point is not zero.',
      r'水平方向沒有力（加速度為零），水平分速度保持 $14\cos50^\circ$，只有垂直分速度變為零。 \quad 1',
      r'There is no horizontal force (zero horizontal acceleration), so the horizontal velocity stays $14\cos50^\circ$; only the vertical velocity becomes zero. \quad 1', '1'),
    P(2, 3, r'工人把噴嘴的方向改為與水平成 $70^\circ$，射出速率不變。預測水柱的最大高度會增加還是減少，並計算新的最大高度。',
      r'The cleaner changes the nozzle direction to $70^\circ$ to the horizontal, keeping the same speed. Predict whether the maximum height increases or decreases, and calculate the new maximum height.',
      r'垂直分量增至 $14\sin70^\circ=%s$ %s，最大高度增加 \quad 1\\$H=\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1A' % (sf(uy2), U, sf(uy2), sf(H2)),
      r'The vertical component increases to $14\sin70^\circ=%s$ %s, so the maximum height increases \quad 1\\$H=\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1A' % (sf(uy2), U, sf(uy2), sf(H2)), '1+1A')],
   **figs(scene, u, th, launcher='hose', ulab='14 ' + U, thlab=deg(50), H=2.6))

# SA3 易：數據表
ux, uy = 12.0, 9.0
ts = [0, 0.20, 0.40, 0.60, 0.80]
xs_ = [ux * t for t in ts]
ys_ = [yat(uy, t) for t in ts]
u3 = math.hypot(ux, uy)
a3 = math.degrees(math.atan(uy / ux))
y4 = ys_[2]
sq(1, r'一名學生用攝錄機拍攝一個從水平草地上的 O 點被踢出的足球，並由片段量得足球在不同時刻相對 O 點的水平位移 $x$ 和垂直位移 $y$（向上為正），如下表所示。%s' % NA,
   r'A student films a football kicked from point O on level grass and measures, from the video, the horizontal displacement $x$ and vertical displacement $y$ (upward positive) of the ball relative to O at different times, as shown in the table. %s' % NAe,
   [P(1, 2, r'由表求足球的水平分速度。', r'Use the table to find the horizontal velocity of the ball.',
      r'每 0.20 s 水平位移增加 2.40 m，$u_x=\dfrac{2.40}{0.20}=12.0$ %s \quad 1A' % U,
      r'$x$ increases by 2.40 m every 0.20 s, $u_x=\dfrac{2.40}{0.20}=12.0$ %s \quad 1A' % U, '1A'),
    P(2, 3, r'利用 $t=0.40$ s 的數據，證明初速度的垂直分量約為 9.0 %s。' % U, r'Using the data at $t=0.40$ s, show that the vertical component of the initial velocity is about 9.0 %s.' % U,
      r'$%s=u_y(0.40)-\frac{1}{2}(9.81)(0.40)^2$ \quad 1M\\$u_y=\dfrac{%s+%s}{0.40}=%s\approx9.0$ %s \quad 1' % (sf(y4), sf(y4), sf(0.5 * G * 0.16), sf((float(sf(y4)) + float(sf(0.5 * G * 0.16))) / 0.4), U),
      r'$%s=u_y(0.40)-\frac{1}{2}(9.81)(0.40)^2$ \quad 1M\\$u_y=\dfrac{%s+%s}{0.40}=%s\approx9.0$ %s \quad 1' % (sf(y4), sf(y4), sf(0.5 * G * 0.16), sf((float(sf(y4)) + float(sf(0.5 * G * 0.16))) / 0.4), U), '1M+1'),
    P(2, 3, r'求足球被踢出時的速率及方向。', r'Find the speed and direction of the ball when it is kicked.',
      r'$u=\sqrt{12.0^2+9.0^2}=%s$ %s \quad 1A\\$\tan\theta=\dfrac{9.0}{12.0}$，$\theta=%s^\circ$（在水平之上） \quad 1A' % (sf(u3), U, sf(a3)),
      r'$u=\sqrt{12.0^2+9.0^2}=%s$ %s \quad 1A\\$\tan\theta=\dfrac{9.0}{12.0}$, $\theta=%s^\circ$ above the horizontal \quad 1A' % (sf(u3), U, sf(a3)), '1A+1A')],
   **tfigs([('$t$ / s', ['%.2f' % t for t in ts]), ('$x$ / m', ['%.2f' % x for x in xs_]), ('$y$ / m', ['%.2f' % y for y in ys_])],
           [('$t$ / s', ['%.2f' % t for t in ts]), ('$x$ / m', ['%.2f' % x for x in xs_]), ('$y$ / m', ['%.2f' % y for y in ys_])], hw=1.6))

# SA4 中：標槍
u, th = 26.0, 38
ux, uy = comps(u, th)
tt = uy / G
Hm = uy ** 2 / (2 * G)
sq(2, r'一名標槍運動員擲出標槍，標槍離手時的速度為 26 %s，方向與水平成 $38^\circ$。為簡化計算，視標槍為質點並假設它在地面高度擲出。%s' % (U, NA),
   r'A javelin thrower releases a javelin at 26 %s at $38^\circ$ to the horizontal. For simplicity, treat the javelin as a particle released at ground level. %s' % (U, NAe),
   [P(2, 3, r'求標槍由擲出至到達最高點所需的時間。', r'Find the time for the javelin to reach its highest point.',
      r'$0=26\sin38^\circ-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tt),
      r'$0=26\sin38^\circ-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tt), '1M+1A'),
    P(2, 3, r'求標槍的最大高度。', r'Find the maximum height of the javelin.',
      r'$H=\dfrac{(26\sin38^\circ)^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % sf(Hm),
      r'$H=\dfrac{(26\sin38^\circ)^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % sf(Hm), '1M+1A'),
    P(2, 3, r'一名學生說：「標槍在最高點時，速度和加速度都是零。」評論這句說話。', r'A student says, ‘At the highest point, both the velocity and the acceleration of the javelin are zero.’ Comment on this statement.',
      r'錯誤。最高點的速度是水平的，大小為 $26\cos38^\circ=%s$ %s，不是零 \quad 1\\加速度仍是 9.81 m s$^{-2}$ 向下（重力仍作用） \quad 1' % (sf(ux), U),
      r'Incorrect. At the top the velocity is horizontal, of magnitude $26\cos38^\circ=%s$ %s, not zero \quad 1\\The acceleration is still 9.81 m s$^{-2}$ downwards (gravity still acts) \quad 1' % (sf(ux), U), '1+1')],
   **figs(scene, u, th, ulab='26 ' + U, thlab=deg(38), H=2.4))

# SA5 中：30° 與 45°
u = 18.0
r30 = 2 * u * u * math.sin(rad(30)) * math.cos(rad(30)) / G
t30, t45 = 2 * u * math.sin(rad(30)) / G, 2 * u * math.sin(rad(45)) / G
r45 = u * math.cos(rad(45)) * t45
H30, H45 = (u * math.sin(rad(30))) ** 2 / (2 * G), (u * math.sin(rad(45))) ** 2 / (2 * G)
sq(2, r'一名守門員在水平草地上以 18 %s 的速率把足球踢出兩次：第一次方向與水平成 $30^\circ$，第二次成 $45^\circ$。兩次足球都落回同一水平草地。%s' % (U, NA),
   r'A goalkeeper kicks a football twice from level grass at 18 %s: first at $30^\circ$ and then at $45^\circ$ to the horizontal. Both times the ball lands on the same level grass. %s' % (U, NAe),
   [P(2, 4, r'計算兩次的射程。', r'Calculate the range in each case.',
      r'$30^\circ$：$t=\dfrac{2(18\sin30^\circ)}{9.81}=%s$ s，$R=(18\cos30^\circ)(%s)=%s$ m \quad 1M\\$45^\circ$：$t=\dfrac{2(18\sin45^\circ)}{9.81}=%s$ s，$R=(18\cos45^\circ)(%s)=%s$ m \quad 1A' % (sf(t30), sf(t30), sf(r30), sf(t45), sf(t45), sf(r45)),
      r'$30^\circ$: $t=\dfrac{2(18\sin30^\circ)}{9.81}=%s$ s, $R=(18\cos30^\circ)(%s)=%s$ m \quad 1M\\$45^\circ$: $t=\dfrac{2(18\sin45^\circ)}{9.81}=%s$ s, $R=(18\cos45^\circ)(%s)=%s$ m \quad 1A' % (sf(t30), sf(t30), sf(r30), sf(t45), sf(t45), sf(r45)), '1M+1A'),
    P(2, 3, r'求兩次足球的最大高度。', r'Find the maximum height of the ball in each case.',
      r'$30^\circ$：$\dfrac{(18\sin30^\circ)^2}{2(9.81)}=%s$ m \quad 1A\\$45^\circ$：$\dfrac{(18\sin45^\circ)^2}{2(9.81)}=%s$ m \quad 1A' % (sf(H30), sf(H45)),
      r'$30^\circ$: $\dfrac{(18\sin30^\circ)^2}{2(9.81)}=%s$ m \quad 1A\\$45^\circ$: $\dfrac{(18\sin45^\circ)^2}{2(9.81)}=%s$ m \quad 1A' % (sf(H30), sf(H45)), '1A+1A'),
    P(1, 2, r'哪一次足球在最高點的速率較大？解釋你的答案。', r'In which case is the speed of the ball at its highest point greater? Explain.',
      r'$30^\circ$：最高點速率等於水平分量，$18\cos30^\circ=%s$ %s 大於 $18\cos45^\circ=%s$ %s \quad 1' % (sf(u * math.cos(rad(30))), U, sf(u * math.cos(rad(45))), U),
      r'$30^\circ$: the speed at the top equals the horizontal component, and $18\cos30^\circ=%s$ %s is greater than $18\cos45^\circ=%s$ %s \quad 1' % (sf(u * math.cos(rad(30))), U, sf(u * math.cos(rad(45))), U), '1')])

# SA6 中：實驗
R30 = 1.20
sq(2, r'一名學生用一部玩具發射器研究斜拋運動。發射器放在水平地面上，每次發射小球的速率相同，射出角度可調校。',
   r'A student uses a toy launcher to study projection at an angle. The launcher is placed on level ground; it fires a small ball at the same speed every time, and the launch angle can be adjusted.',
   [P(3, 5, r'描述一個實驗，找出令射程最大的射出角度。', r'Describe an experiment to find the launch angle that gives the greatest range.',
      r'把射出角度由 $15^\circ$ 起每次增加 $15^\circ$（或 $10^\circ$）至 $75^\circ$ \quad 1\\用米尺量度發射點至落點的距離（可在地上鋪複寫紙記下落點），每個角度重複數次取平均 \quad 1\\繪畫射程–角度線圖，找出射程最大的角度 \quad 1',
      r'Vary the launch angle from $15^\circ$ to $75^\circ$ in steps of $15^\circ$ (or $10^\circ$) \quad 1\\Measure the distance from the launch point to the landing point with a metre rule (e.g. carbon paper on the floor marks the landing point); repeat several times for each angle and take the average \quad 1\\Plot range against angle and find the angle of greatest range \quad 1', '1+1+1'),
    P(2, 3, r'在 $30^\circ$ 時量得射程為 1.20 m。學生把發射器移到一張實驗桌上，以相同速率及相同角度 $30^\circ$ 射出小球，小球落在地上。射程（由發射點正下方量起）會比 1.20 m 大還是小？解釋你的答案。%s' % NA,
      r'At $30^\circ$ the range is 1.20 m. The student then puts the launcher on a laboratory bench and fires the ball at the same speed and the same angle of $30^\circ$; the ball lands on the floor. Is the range (measured from the point directly below the launch point) greater or smaller than 1.20 m? Explain your answer. %s' % NAe,
      r'較大 \quad 1\\水平分速度不變，但小球落到較低的地面需時較長（回到發射高度後還要再下落一段距離），所以水平位移較大 \quad 1',
      r'Greater \quad 1\\The horizontal velocity is unchanged, but the ball takes a longer time to reach the lower floor (after returning to the launch height it still has to fall further), so the horizontal displacement is greater \quad 1', '1+1')])

# SA7 中：跳遠
u, th = 9.5, 20
ux, uy = comps(u, th)
t = 2 * uy / G
R = ux * t
ux2, uy2 = comps(u, 25)
R2 = ux2 * 2 * uy2 / G
sq(2, r'一名跳遠運動員起跳時的速度為 9.5 %s，方向與水平成 $20^\circ$。視運動員為質點，並假設落地點與起跳點在同一高度。%s' % (U, NA),
   r'A long jumper takes off at 9.5 %s at $20^\circ$ to the horizontal. Treat the jumper as a particle and assume the landing point is at the same height as the take-off point. %s' % (U, NAe),
   [P(2, 3, r'求運動員在空中的時間。', r'Find the time the jumper is in the air.',
      r'$t=\dfrac{2(9.5\sin20^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t),
      r'$t=\dfrac{2(9.5\sin20^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(2, 2, r'求跳遠的距離。', r'Find the length of the jump.',
      r'$R=(9.5\cos20^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(R)),
      r'$R=(9.5\cos20^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(R)), '1M+1A'),
    P(2, 3, r'若運動員以相同速率、與水平成 $25^\circ$ 起跳，跳遠的距離會增加多少？', r'If the jumper takes off at the same speed at $25^\circ$ to the horizontal, by how much does the length of the jump increase?',
      r'$R_2=\dfrac{2(9.5\sin25^\circ)(9.5\cos25^\circ)}{9.81}=%s$ m \quad 1M\\增加 $%s-%s=%s$ m \quad 1A' % (sf(R2), sf(R2), sf(R), sf(float(sf(R2)) - float(sf(R)))),
      r'$R_2=\dfrac{2(9.5\sin25^\circ)(9.5\cos25^\circ)}{9.81}=%s$ m \quad 1M\\Increase $=%s-%s=%s$ m \quad 1A' % (sf(R2), sf(R2), sf(R), sf(float(sf(R2)) - float(sf(R)))), '1M+1A')],
   **figs(scene, u, th, ulab='9.5 ' + U, thlab=deg(20), H=2.0))

# SA8 中：同一高度兩點
t1, t2 = 0.40, 1.60
Tt = t1 + t2
uy = G * Tt / 2
h8 = yat(uy, t1)
R8 = 24.0
ux = R8 / Tt
u8 = math.hypot(ux, uy)
a8 = math.degrees(math.atan(uy / ux))
sq(2, r'一個籃球從水平地面上的 O 點被拋出，最後落回同一水平地面。籃球在拋出後 0.40 s 經過 A 點，在拋出後 1.60 s 經過 B 點，A 和 B 在地面之上同一高度 $h$。%s' % NA,
   r'A basketball is thrown from point O on level ground and lands on the same level ground. It passes point A 0.40 s after it is thrown and point B 1.60 s after it is thrown. A and B are at the same height $h$ above the ground. %s' % NAe,
   [P(2, 3, r'解釋為何籃球在空中的時間是 2.00 s。', r'Explain why the ball is in the air for 2.00 s.',
      r'垂直運動對稱：由 O 升至 A 的時間 (0.40 s) 等於由 B 落至地面的時間 \quad 1\\總時間 $=1.60+0.40=2.00$ s \quad 1',
      r'The vertical motion is symmetric: the time from O up to A (0.40 s) equals the time from B down to the ground \quad 1\\Total time $=1.60+0.40=2.00$ s \quad 1', '1+1'),
    P(2, 3, r'求初速度的垂直分量及高度 $h$。', r'Find the vertical component of the initial velocity and the height $h$.',
      r'$u_y=g\times1.00=%s$ %s \quad 1A\\$h=(%s)(0.40)-\frac{1}{2}(9.81)(0.40)^2=%s$ m \quad 1A' % (sf(uy), U, sf(uy), sf(h8)),
      r'$u_y=g\times1.00=%s$ %s \quad 1A\\$h=(%s)(0.40)-\frac{1}{2}(9.81)(0.40)^2=%s$ m \quad 1A' % (sf(uy), U, sf(uy), sf(h8)), '1A+1A'),
    P(2, 3, r'籃球的落點與 O 相距 24 m。求籃球被拋出時的速率及方向。', r'The ball lands 24 m from O. Find the speed and direction of the ball when thrown.',
      r'$u_x=\dfrac{24}{2.00}=%s$ %s，$u=\sqrt{%s^2+%s^2}=%s$ %s \quad 1A\\$\theta=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$（在水平之上） \quad 1A' % (sf(ux), U, sf(ux), sf(uy), sf(u8), U, sf(uy), sf(ux), sf(a8)),
      r'$u_x=\dfrac{24}{2.00}=%s$ %s, $u=\sqrt{%s^2+%s^2}=%s$ %s \quad 1A\\$\theta=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ above the horizontal \quad 1A' % (sf(ux), U, sf(ux), sf(uy), sf(u8), U, sf(uy), sf(ux), sf(a8)), '1A+1A')],
   **figs(scene, u8, a8, pts=[(ux * t1, h8, 'A', 'above left'), (ux * t2, h8, 'B', 'above')], dims=[('dv', ux * t2 + 0.6, 0, h8, '$h$', 'right', ux * t2)], H=2.6))

# SA9 難：消防水柱最高點
Hh, xh = 12.0, 9.0
uy = math.sqrt(2 * G * Hh)
tt = uy / G
ux = xh / tt
u9 = math.hypot(ux, uy)
a9 = math.degrees(math.atan(uy / ux))
sq(3, r'在一次消防演習中，消防員把水喉的噴嘴放在地面上。要求水柱的最高點離地 12.0 m，而最高點與噴嘴的水平距離為 9.0 m。視水為一連串質點，%s' % NA,
   r'In a fire drill, a firefighter places the nozzle of a hose on the ground. The highest point of the water jet must be 12.0 m above the ground and 9.0 m horizontally from the nozzle. Treat the water as particles and neglect air resistance.',
   [P(2, 3, r'求水離開噴嘴時速度的垂直分量。', r'Find the vertical component of the velocity of the water leaving the nozzle.',
      r'$0=u_y^2-2(9.81)(12.0)$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(uy), U),
      r'$0=u_y^2-2(9.81)(12.0)$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(uy), U), '1M+1A'),
    P(2, 3, r'求水由噴嘴到達最高點的時間，以及速度的水平分量。', r'Find the time for the water to reach the highest point, and the horizontal component of its velocity.',
      r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1A\\$u_x=\dfrac{9.0}{%s}=%s$ %s \quad 1A' % (sf(uy), sf(tt), sf(tt), sf(ux), U),
      r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1A\\$u_x=\dfrac{9.0}{%s}=%s$ %s \quad 1A' % (sf(uy), sf(tt), sf(tt), sf(ux), U), '1A+1A'),
    P(2, 3, r'求水離開噴嘴時的速率及方向。', r'Find the speed and direction of the water leaving the nozzle.',
      r'$u=\sqrt{%s^2+%s^2}=%s$ %s \quad 1A\\與水平成 $\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ \quad 1A' % (sf(ux), sf(uy), sf(u9), U, sf(uy), sf(ux), sf(a9)),
      r'$u=\sqrt{%s^2+%s^2}=%s$ %s \quad 1A\\at $\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ to the horizontal \quad 1A' % (sf(ux), sf(uy), sf(u9), U, sf(uy), sf(ux), sf(a9)), '1A+1A')],
   **figs(scene, u9, a9, launcher='hose', xe=2 * xh * 0.82, dims=[('dh', 0, xh, '9.0 m'), ('dv', xh, 0, Hh, '12.0 m', 'right')], H=2.8))

# SA10 難：能量與斜拋
m, u, th = 0.43, 25.0, 37
ux, uy = comps(u, th)
Ktop = 0.5 * m * ux * ux
v = 22.0
h10 = (u * u - v * v) / (2 * G)
ta, tb = t_up(uy, h10), t_down(uy, h10)
sq(3, r'一個質量 0.43 kg 的足球從水平草地被踢出，速度為 25 %s，方向與水平成 $37^\circ$。%s' % (U, NA),
   r'A football of mass 0.43 kg is kicked from level grass at 25 %s at $37^\circ$ to the horizontal. %s' % (U, NAe),
   [P(2, 3, r'求足球在最高點時的動能。', r'Find the kinetic energy of the ball at its highest point.',
      r'最高點速率 $=25\cos37^\circ=%s$ %s \quad 1M\\$KE=\frac{1}{2}(0.43)(%s)^2=%s$ J \quad 1A' % (sf(ux), U, sf(ux), sf(Ktop)),
      r'Speed at top $=25\cos37^\circ=%s$ %s \quad 1M\\$KE=\frac{1}{2}(0.43)(%s)^2=%s$ J \quad 1A' % (sf(ux), U, sf(ux), sf(Ktop)), '1M+1A'),
    P(2, 3, r'利用能量守恆，求足球速率為 22 %s 時離地的高度。' % U, r'Using conservation of energy, find the height of the ball when its speed is 22 %s.' % U,
      r'$\frac{1}{2}m(25^2)=\frac{1}{2}m(22^2)+mgh$ \quad 1M\\$h=\dfrac{25^2-22^2}{2(9.81)}=%s$ m \quad 1A' % sf(h10),
      r'$\frac{1}{2}m(25^2)=\frac{1}{2}m(22^2)+mgh$ \quad 1M\\$h=\dfrac{25^2-22^2}{2(9.81)}=%s$ m \quad 1A' % sf(h10), '1M+1A'),
    P(2, 4, r'求足球在哪兩個時刻的速率為 22 %s。' % U, r'Find the two instants at which the speed of the ball is 22 %s.' % U,
      r'$%s=(25\sin37^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s 或 $%s$ s \quad 1A' % (sf(h10), sf(ta), sf(tb)),
      r'$%s=(25\sin37^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s or $%s$ s \quad 1A' % (sf(h10), sf(ta), sf(tb)), '1M+1A')])


# =====================================================================
# 斜拋運動：S（7）
# =====================================================================
u, th = 24.0, 35
ux, uy = comps(u, th)
s(1, 2, 2, r'消防車頂的水炮把水以 24 %s 射出，方向與水平成 $35^\circ$。求水離開水炮時速度的水平分量和垂直分量。' % U,
  r'A water cannon on a fire engine fires water at 24 %s at $35^\circ$ to the horizontal. Find the horizontal and vertical components of the velocity of the water leaving the cannon.' % U,
  r'$u_x=24\cos35^\circ=%s$ %s \quad 1A\\$u_y=24\sin35^\circ=%s$ %s \quad 1A' % (sf(ux), U, sf(uy), U),
  r'$u_x=24\cos35^\circ=%s$ %s \quad 1A\\$u_y=24\sin35^\circ=%s$ %s \quad 1A' % (sf(ux), U, sf(uy), U))

u, th = 8.5, 72
uy = u * math.sin(rad(th))
s(1, 2, 2, r'一名排球員在練習時把排球以 8.5 %s 的速率托起，方向與水平成 $72^\circ$。%s求排球由托起至到達最高點所需的時間。' % (U, NA),
  r'In practice, a volleyball player sets the ball at 8.5 %s at $72^\circ$ to the horizontal. %s Find the time for the ball to reach its highest point.' % (U, NAe),
  r'$0=8.5\sin72^\circ-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(uy / G),
  r'$0=8.5\sin72^\circ-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(uy / G))

u, th = 21.0, 26
ux, uy = comps(u, th)
t = 2 * uy / G
s(2, 3, 3, r'一名足球員在水平球場上把足球以 21 %s 的速率踢出，方向與水平成 $26^\circ$，足球落回同一水平球場。%s求足球的射程。' % (U, NA),
  r'A footballer kicks a ball on a level pitch at 21 %s at $26^\circ$ to the horizontal. The ball lands on the same level pitch. %s Find the range of the ball.' % (U, NAe),
  r'$t=\dfrac{2(21\sin26^\circ)}{9.81}=%s$ s \quad 1M\\$R=(21\cos26^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(ux * t)),
  r'$t=\dfrac{2(21\sin26^\circ)}{9.81}=%s$ s \quad 1M\\$R=(21\cos26^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(ux * t)))

u, th = 40.0, 25
uy = u * math.sin(rad(th))
s(2, 2, 2, r'一個高爾夫球從水平地面以 40 %s 的速率擊出，方向與水平成 $25^\circ$。%s求球的最大高度。' % (U, NA),
  r'A golf ball is hit from level ground at 40 %s at $25^\circ$ to the horizontal. %s Find the maximum height of the ball.' % (U, NAe),
  r'$u_y=40\sin25^\circ=%s$ %s \quad 1M\\$H=\dfrac{u_y^2}{2g}=%s$ m \quad 1A' % (sf(uy), U, sf(uy ** 2 / (2 * G))),
  r'$u_y=40\sin25^\circ=%s$ %s \quad 1M\\$H=\dfrac{u_y^2}{2g}=%s$ m \quad 1A' % (sf(uy), U, sf(uy ** 2 / (2 * G))))

u, th = 17.0, 48
ux, uy = comps(u, th)
tt = uy / G
s(2, 3, 3, r'一個欖球從水平草地被踢出，速度為 17 %s，方向與水平成 $48^\circ$。%s求欖球到達最高點時的速率，以及當時與踢球點的水平距離。' % (U, NA),
  r'A rugby ball is kicked from level grass at 17 %s at $48^\circ$ to the horizontal. %s Find the speed of the ball at its highest point and its horizontal distance from the kicking point at that moment.' % (U, NAe),
  r'最高點速率 $=17\cos48^\circ=%s$ %s \quad 1A\\$t=\dfrac{17\sin48^\circ}{9.81}=%s$ s \quad 1M\\$x=(%s)(%s)=%s$ m \quad 1A' % (sf(ux), U, sf(tt), sf(ux), sf(tt), sf(ux * tt)),
  r'Speed at top $=17\cos48^\circ=%s$ %s \quad 1A\\$t=\dfrac{17\sin48^\circ}{9.81}=%s$ s \quad 1M\\$x=(%s)(%s)=%s$ m \quad 1A' % (sf(ux), U, sf(tt), sf(ux), sf(tt), sf(ux * tt)))

R = 30.0
u = math.sqrt(R * G)
s(2, 3, 3, r'一名學生在水平草地上把一個軟膠球以與水平成 $45^\circ$ 的方向擲出，軟膠球落在 30 m 外同一水平的草地上。視軟膠球為質點，%s求軟膠球擲出時的速率。' % NA,
  r'A student throws a soft foam ball from level grass at $45^\circ$ to the horizontal. It lands 30 m away on the same level grass. Treat the ball as a particle and neglect air resistance. Find the speed at which the ball was thrown.',
  r'$u_x=u_y=u\cos45^\circ$，$t=\dfrac{2u\sin45^\circ}{g}$ \quad 1M\\$30=(u\cos45^\circ)\dfrac{2u\sin45^\circ}{9.81}=\dfrac{u^2}{9.81}$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u), U),
  r'$u_x=u_y=u\cos45^\circ$, $t=\dfrac{2u\sin45^\circ}{g}$ \quad 1M\\$30=(u\cos45^\circ)\dfrac{2u\sin45^\circ}{9.81}=\dfrac{u^2}{9.81}$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u), U))

Hm, R = 4.0, 18.0
uy = math.sqrt(2 * G * Hm)
Tt = 2 * uy / G
ux = R / Tt
u = math.hypot(ux, uy)
s(3, 3, 4, r'一個沙灘球從水平沙灘被拋出，最大高度為 4.0 m，落在 18 m 外同一水平的沙灘上。%s求沙灘球被拋出時的速率及方向。' % NA,
  r'A beach ball is thrown from a level beach. Its maximum height is 4.0 m and it lands 18 m away on the same level beach. %s Find the speed and direction of the ball when thrown.' % NAe,
  r'$u_y=\sqrt{2(9.81)(4.0)}=%s$ %s，$t=\dfrac{2u_y}{g}=%s$ s \quad 1M\\$u_x=\dfrac{18}{%s}=%s$ %s \quad 1M\\$u=%s$ %s，與水平成 $%s^\circ$ \quad 1A' % (sf(uy), U, sf(Tt), sf(Tt), sf(ux), U, sf(u), U, sf(math.degrees(math.atan(uy / ux)))),
  r'$u_y=\sqrt{2(9.81)(4.0)}=%s$ %s, $t=\dfrac{2u_y}{g}=%s$ s \quad 1M\\$u_x=\dfrac{18}{%s}=%s$ %s \quad 1M\\$u=%s$ %s at $%s^\circ$ to the horizontal \quad 1A' % (sf(uy), U, sf(Tt), sf(Tt), sf(ux), U, sf(u), U, sf(math.degrees(math.atan(uy / ux)))))


# =====================================================================
# 拋體綜合應用：MC（33）
# =====================================================================
T = 'mixed'

# M1 易
mc(1, r'一名籃球員在離地 2.0 m 的高度把籃球斜向上投出，籃球其後穿過籃框。%s在籃球離手至穿過籃框期間，以下哪一個物理量保持不變？' % NA,
   r'A basketball player throws a ball upwards at an angle from a height of 2.0 m above the floor, and the ball later passes through the hoop. %s Which of the following quantities stays constant from release until the ball passes through the hoop?' % NAe,
   ('籃球速度的水平分量', 'the horizontal component of the velocity'),
   [('籃球的速度', 'the velocity of the ball'), ('籃球速度的垂直分量', 'the vertical component of the velocity'), ('籃球的動能', 'the kinetic energy of the ball')],
   r'籃球只受重力（鉛垂向下），水平方向沒有力，所以水平分速度不變（@0）。垂直分速度不斷改變，因此速度（@1）和動能（@3）都會改變。',
   r'The only force is gravity (vertically downwards), so there is no horizontal force and the horizontal velocity is constant (@0). The vertical velocity keeps changing, so the velocity (@1) and the KE (@3) change.')

# M2 易
mc(1, r'一名單車手以 5.0 %s 的恆定速度在水平路面上向東行駛，途中放手讓一個水樽落下。%s在水樽剛離手的一刻，站在路旁的人看到水樽速度的水平分量是多少？' % (U, NA),
   r'A cyclist rides east at a constant velocity of 5.0 %s on a level road and lets go of a water bottle. %s Just after release, what is the horizontal component of the bottle’s velocity as seen by a person standing at the roadside?' % (U, NAe),
   (r'5.0 %s，向東' % U, r'5.0 %s east' % U), [('0', '0'), (r'5.0 %s，向西' % U, r'5.0 %s west' % U), (r'9.81 %s，向下' % U, r'9.81 %s downwards' % U)],
   r'放手時水樽與單車手有相同的速度，所以水平分速度是 5.0 %s 向東（@0）。@1 誤以為水樽由靜止落下；@3 把加速度當作速度。' % U,
   r'At release the bottle has the same velocity as the cyclist, so its horizontal velocity is 5.0 %s east (@0). @1 assumes the bottle falls from rest; @3 confuses acceleration with velocity.' % U)

# M3 易
ux, uy, d = 15.0, 10.0, 21.0
mc(1, r'一個足球從水平地面被踢出，初速度的水平分量為 15 %s，垂直分量為 10 %s（向上）。足球飛向前方 21 m 的一幅牆。%s足球由踢出至到達牆壁所需的時間是多少？' % (U, U, NA),
   r'A football is kicked from level ground. The horizontal component of its initial velocity is 15 %s and the vertical component is 10 %s upwards. The ball flies towards a wall 21 m away. %s How long does the ball take to reach the wall?' % (U, U, NAe),
   o(d / ux, 's'), [o(d / uy, 's'), o(ux / d, 's'), o(d / math.hypot(ux, uy), 's')],
   r'水平方向勻速：$t=\dfrac{21}{15}=%s$ s（@0）。@1 用了垂直分量；@2 把比例倒轉；@3 用了速率而非水平分量。' % sf(d / ux),
   r'The horizontal motion is uniform: $t=\dfrac{21}{15}=%s$ s (@0). @1 uses the vertical component; @2 inverts the ratio; @3 uses the speed instead of the horizontal component.' % sf(d / ux))

# M4 易
h, ux = 8.0, 10.0
t = math.sqrt(2 * h / G)
mc(1, r'一名消防員站在離地 8.0 m 的雲梯上，把水喉水平地指向前方，水以 10 %s 射出。視水為一連串質點，%s水落在地面上的一點與噴嘴正下方相距多遠？' % (U, NA),
   r'A firefighter stands on a ladder 8.0 m above the ground and points a hose horizontally. Water leaves the nozzle at 10 %s. Treat the water as particles and neglect air resistance. How far from the point directly below the nozzle does the water land?' % U,
   o(ux * t, 'm'), [o(ux * math.sqrt(h / G), 'm'), o(ux * t / 2, 'm'), o(ux * 2 * h / G, 'm')],
   r'$8.0=\frac{1}{2}(9.81)t^2$，$t=%s$ s；$x=10t=%s$ m（@0）。@1 漏了 $\frac{1}{2}$；@2 把距離除以 2；@3 把 $t$ 當作 $\dfrac{2h}{g}$（漏了開方）。' % (sf(t), sf(ux * t)),
   r'$8.0=\frac{1}{2}(9.81)t^2$, $t=%s$ s; $x=10t=%s$ m (@0). @1 drops the $\frac{1}{2}$; @2 halves the distance; @3 takes $t=\dfrac{2h}{g}$ (no square root).' % (sf(t), sf(ux * t)))

# M5 易
mc(1, r'一名學生在離地 2.0 m 的高度把籃球斜向上投出，籃球在下降途中穿過離地 3.05 m 的籃框。%s以下哪些陳述是正確的？\\(1) 籃球在整段路程中的加速度都是 9.81 m s$^{-2}$，方向向下。\\(2) 籃球穿過籃框時速度的水平分量與離手時相同。\\(3) 籃球穿過籃框時的速率與離手時相同。' % NA,
   r'A student throws a basketball upwards at an angle from 2.0 m above the floor. On its way down, the ball passes through a hoop 3.05 m above the floor. %s Which of the following statements is/are correct?\\(1) The acceleration of the ball is 9.81 m s$^{-2}$ downwards throughout.\\(2) The horizontal component of the velocity at the hoop is the same as at release.\\(3) The speed of the ball at the hoop is the same as at release.' % NAe,
   st('12'), [st('1'), st('123'), st('23')],
   r'籃球只受重力，加速度恆為 $g$ 向下，(1) 正確；水平分速度不變，(2) 正確。籃框比離手點高，部分動能已轉為勢能，速率較小，(3) 錯誤。答案 @0。',
   r'Only gravity acts, so the acceleration is always $g$ downwards: (1) is correct; the horizontal velocity is constant: (2) is correct. The hoop is higher than the release point, so some KE has become PE and the speed is smaller: (3) is wrong. Answer @0.')

# M6 易
h, ux = 3.2, 18.0
t = math.sqrt(2 * h / G)
mc(1, r'一名排球員在離地 3.2 m 的高度把排球水平扣出，排球離手時的速率為 18 %s。%s排球由扣出至落地需時多少？' % (U, NA),
   r'A volleyball player spikes the ball horizontally at a height of 3.2 m above the floor. The ball leaves the hand at 18 %s. %s How long does the ball take to reach the floor?' % (U, NAe),
   o(t, 's'), [o(h / ux, 's'), o(h / G, 's'), o(math.sqrt(h / G), 's')],
   r'垂直方向由靜止開始：$3.2=\frac{1}{2}(9.81)t^2$，$t=%s$ s（@0），與水平速率無關。@1 用水平速率求時間；@2 用了 $h/g$；@3 漏了 2。' % sf(t),
   r'Vertically it starts from rest: $3.2=\frac{1}{2}(9.81)t^2$, $t=%s$ s (@0), independent of the horizontal speed. @1 uses the horizontal speed to find the time; @2 uses $h/g$; @3 misses the 2.' % sf(t))

# M7 中：能量
h, u = 10.0, 12.0
v = math.sqrt(u * u + 2 * G * h)
mc(2, r'一名學生在離地 10 m 的天台邊，以 12 %s 的速率把一個網球拋出（方向在水平之上 $30^\circ$），網球落在地面上。%s網球到達地面時的速率是多少？' % (U, NA),
   r'At the edge of a rooftop 10 m above the ground, a student throws a tennis ball at 12 %s at $30^\circ$ above the horizontal. The ball lands on the ground. %s What is the speed of the ball when it reaches the ground?' % (U, NAe),
   o(v, U), [o(math.sqrt(2 * G * h), U), o(u + math.sqrt(2 * G * h), U), o(math.sqrt(u * u + G * h), U)],
   r'由能量守恆：$\frac{1}{2}mv^2=\frac{1}{2}m(12)^2+mg(10)$，$v=%s$ %s（@0），答案與拋出方向無關。@1 忽略了初速；@2 把速率直接相加；@3 漏了 $2gh$ 中的 2。' % (sf(v), U),
   r'By conservation of energy: $\frac{1}{2}mv^2=\frac{1}{2}m(12)^2+mg(10)$, $v=%s$ %s (@0), independent of the direction of throw. @1 ignores the initial speed; @2 adds speeds directly; @3 misses the 2 in $2gh$.' % (sf(v), U))

# M8 中：斜屋頂
h, u, th = 6.0, 4.0, -30
ux, uy = comps(u, th)
t8 = t_down(uy, -h)
th0 = math.sqrt(2 * h / G)
tu = t_down(-uy, -h)
mc(2, r'一個皮球沿一個傾斜的屋頂滾下，以 4.0 %s 的速率離開屋簷，方向在水平之下 $30^\circ$。屋簷離地 6.0 m。%s皮球落地點與屋簷正下方相距多遠？' % (U, NA),
   r'A ball rolls down a sloping roof and leaves the edge at 4.0 %s at $30^\circ$ below the horizontal. The edge is 6.0 m above the ground. %s How far from the point directly below the edge does the ball land?' % (U, NAe),
   o(ux * t8, 'm'), [o(ux * th0, 'm'), o(ux * tu, 'm'), o(u * t8, 'm')],
   r'取向上為正：$u_y=-4.0\sin30^\circ=-2.0$ %s，$-6.0=-2.0t-\frac{1}{2}(9.81)t^2$，$t=%s$ s；$x=(4.0\cos30^\circ)t=%s$ m（@0）。@1 當作水平飛出；@2 把初速的垂直分量當作向上；@3 用了速率而非水平分量。' % (U, sf(t8), sf(ux * t8)),
   r'Taking upward as positive: $u_y=-4.0\sin30^\circ=-2.0$ %s, $-6.0=-2.0t-\frac{1}{2}(9.81)t^2$, $t=%s$ s; $x=(4.0\cos30^\circ)t=%s$ m (@0). @1 treats the ball as leaving horizontally; @2 takes the vertical component as upwards; @3 uses the speed instead of the horizontal component.' % (U, sf(t8), sf(ux * t8)))

# M9 易
mc(1, r'一名學生從課室窗口把一個紙球斜向上拋出。%s紙球剛離手後的加速度是' % NA,
   r'A student throws a paper ball upwards at an angle out of a classroom window. %s Just after leaving the hand, the acceleration of the paper ball is' % NAe,
   ('9.81 m s$^{-2}$，鉛垂向下。', '9.81 m s$^{-2}$ vertically downwards.'),
   [('零。', 'zero.'), ('9.81 m s$^{-2}$，沿拋出方向。', '9.81 m s$^{-2}$ along the direction of throw.'), ('9.81 m s$^{-2}$，與拋出方向相反。', '9.81 m s$^{-2}$ opposite to the direction of throw.')],
   r'紙球離手後只受重力，加速度恆為 9.81 m s$^{-2}$ 鉛垂向下（@0），與速度的方向無關。',
   r'After release the only force is gravity, so the acceleration is always 9.81 m s$^{-2}$ vertically downwards (@0), whatever the direction of the velocity.')

# M10 易
mc(1, r'一架手推車以 3.0 %s 的恆定速度向前行駛，車上的學生把一個球相對手推車以 4.0 %s 水平向前拋出。%s剛拋出時，地面上的觀察者看到球的水平速率是多少？' % (U, U, NA),
   r'A trolley moves forward at a constant velocity of 3.0 %s. A student on it throws a ball horizontally forward at 4.0 %s relative to the trolley. %s Just after the throw, what is the horizontal speed of the ball seen by an observer on the ground?' % (U, U, NAe),
   o(7.0, U, 2), [o(4.0, U, 2), o(1.0, U, 2), o(5.0, U, 2)],
   r'相對地面的水平速度 $=3.0+4.0=7.0$ %s（@0）。@1 忽略了手推車的速度；@2 把兩速度相減；@3 誤用畢氏定理（兩速度同一方向，應直接相加）。' % U,
   r'Horizontal velocity relative to the ground $=3.0+4.0=7.0$ %s (@0). @1 ignores the trolley’s velocity; @2 subtracts; @3 wrongly uses Pythagoras (the velocities are in the same direction, so they simply add).' % U)

# M11 易
mc(1, r'一名學生在離地 2.10 m 的高度投籃，籃框離地 3.05 m。取向上為正。籃球由離手至穿過籃框的垂直位移是多少？',
   r'A student shoots a basketball from 2.10 m above the floor. The hoop is 3.05 m above the floor. Take upward as positive. What is the vertical displacement of the ball from release to passing through the hoop?',
   '+0.95 m', ['$-$0.95 m', '+3.05 m', '+5.15 m'],
   r'位移 $=3.05-2.10=+0.95$ m（@0）。@1 符號錯誤；@2 是籃框離地的高度；@3 把兩個高度相加。',
   r'Displacement $=3.05-2.10=+0.95$ m (@0). @1 has the wrong sign; @2 is the height of the hoop above the floor; @3 adds the two heights.')

# M12 易
mc(1, r'一名學生在大廈天台上以速率 $u$ 把一塊小石斜向上拋出，小石其後落到地面。%s當小石在下降途中經過拋出點的高度時，它的速率' % NA,
   r'A student on a rooftop throws a pebble upwards at an angle with speed $u$; the pebble later falls to the ground. %s When the pebble passes the height of the launch point on its way down, its speed is' % NAe,
   ('等於 $u$。', 'equal to $u$.'), [('等於零。', 'zero.'), ('小於 $u$。', 'less than $u$.'), ('大於 $u$。', 'greater than $u$.')],
   r'回到相同高度時勢能相同，由能量守恆動能也相同，速率等於 $u$（@0）；也可看成水平分量不變，垂直分量大小相同而方向相反。',
   r'Back at the same height the PE is the same, so by conservation of energy the KE and speed are the same: $u$ (@0). Equivalently, $u_x$ is unchanged and $u_y$ has the same magnitude but opposite direction.')

# M13 中：欖球過橫楣
u, th, d = 18.0, 35, 16.0
ux, uy = comps(u, th)
t = d / ux
y = yat(uy, t)
mc(2, r'一名欖球員在龍門柱前 16 m 處把欖球從地面踢出，速度為 18 %s，方向與水平成 $35^\circ$。%s欖球到達龍門柱的一刻離地多高？' % (U, NA),
   r'A rugby player kicks a ball from the ground 16 m in front of the goal posts at 18 %s at $35^\circ$ to the horizontal. %s How high above the ground is the ball when it reaches the goal posts?' % (U, NAe),
   o(y, 'm'), [o(uy * t, 'm'), o(uy * t + 0.5 * G * t * t, 'm'), o(uy * (d / u) - 0.5 * G * (d / u) ** 2, 'm')],
   r'$t=\dfrac{16}{18\cos35^\circ}=%s$ s，$y=(18\sin35^\circ)t-\frac{1}{2}(9.81)t^2=%s$ m（@0）。@1 忽略了重力；@2 把重力項加了上去；@3 用 $\dfrac{16}{18}$ 求時間（用了速率而非水平分量）。' % (sf(t), sf(y)),
   r'$t=\dfrac{16}{18\cos35^\circ}=%s$ s, $y=(18\sin35^\circ)t-\frac{1}{2}(9.81)t^2=%s$ m (@0). @1 ignores gravity; @2 adds the gravity term; @3 finds the time from $\dfrac{16}{18}$ (speed instead of horizontal component).' % (sf(t), sf(y)),
   **figs(scene, u, th, objs=[('post', d, 3.0, None)], ulab='18 ' + U, thlab=deg(35), dims=[('dh', 0, d, '16 m')], H=2.4))

# M14 難：籃球穿過籃框時的垂直分速度
h0, u, th, hh = 2.0, 7.8, 55, 3.05
ux, uy = comps(u, th)
dy = hh - h0
td, tu_ = t_down(uy, dy), t_up(uy, dy)
vyh = math.sqrt(uy * uy - 2 * G * dy)
mc(3, r'一名學生在離地 2.0 m 的高度投籃，籃球離手時的速度為 7.8 %s，方向與水平成 $55^\circ$，籃球在下降途中穿過離地 3.05 m 的籃框。%s籃球穿過籃框時速度的垂直分量是多少？' % (U, NA),
   r'A student shoots a basketball from 2.0 m above the floor at 7.8 %s at $55^\circ$ to the horizontal. The ball passes through a hoop 3.05 m above the floor on its way down. %s What is the vertical component of the velocity of the ball as it passes through the hoop?' % (U, NAe),
   (o(vyh, U) + '，向下', o(vyh, U) + ', downwards'),
   [(o(vyh, U) + '，向上', o(vyh, U) + ', upwards'), (o(uy, U) + '，向下', o(uy, U) + ', downwards'),
    (o(math.sqrt(uy * uy + 2 * G * dy), U) + '，向下', o(math.sqrt(uy * uy + 2 * G * dy), U) + ', downwards')],
   r'$u_y=7.8\sin55^\circ=%s$ %s，垂直位移 $=+1.05$ m。$v_y^2=u_y^2-2(9.81)(1.05)$，$|v_y|=%s$ %s。籃球在下降途中，所以方向向下（@0）。@1 方向錯了（向上是上升途中經過同一高度的情況）；@2 誤以為籃框與離手點同高；@3 把 $2gs$ 的符號弄錯（籃框比離手點高，垂直速率應較小）。' % (sf(uy), U, sf(vyh), U),
   r'$u_y=7.8\sin55^\circ=%s$ %s and the vertical displacement is $+1.05$ m. $v_y^2=u_y^2-2(9.81)(1.05)$, $|v_y|=%s$ %s. The ball is on its way down, so the direction is downwards (@0). @1 has the wrong direction (upwards is for passing the same height on the way up); @2 assumes the hoop is level with the release point; @3 has the wrong sign for $2gs$ (the hoop is higher than the release point, so the vertical speed must be smaller).' % (sf(uy), U, sf(vyh), U),
   **figs(scene, u, th, h0=h0, xe=ux * td, objs=[('hoop', ux * td, hh, None)], ulab='7.8 ' + U, thlab=deg(55),
          dims=[('dv', 0, 0, h0, '2.0 m', 'left')], H=2.6, xmax_extra=0.8))

# M15 中：貨車向後拋
mc(2, r'一輛開篷貨車以 12 %s 的恆定速度在水平路面上向東行駛，車上的工人把一個球相對貨車以 12 %s 水平向西拋出。%s站在路旁的人看到球的路徑是' % (U, U, NA),
   r'An open truck moves east at a constant velocity of 12 %s on a level road. A worker on the truck throws a ball horizontally westwards at 12 %s relative to the truck. %s The path of the ball seen by a person standing at the roadside is' % (U, U, NAe),
   ('一條鉛垂向下的直線。', 'a vertical straight line downwards.'),
   [('一條向東彎的拋物線。', 'a parabola curving towards the east.'), ('一條向西彎的拋物線。', 'a parabola curving towards the west.'), ('一條向西傾斜的直線。', 'a straight line sloping towards the west.')],
   r'相對地面，球的水平速度 $=12-12=0$，所以球由靜止自由落下，路徑是鉛垂直線（@0）。@1 只考慮了貨車的速度；@2 只考慮了相對貨車的速度。',
   r'Relative to the ground the horizontal velocity is $12-12=0$, so the ball falls freely from rest along a vertical line (@0). @1 only considers the truck’s velocity; @2 only the velocity relative to the truck.')

# M16 中：水喉射向大廈
u, th, d = 22.0, 58, 12.0
ux, uy = comps(u, th)
t = d / ux
y = yat(uy, t)
mc(2, r'一名消防員在地面上用水喉射水，水以 22 %s 射出，方向與水平成 $58^\circ$。噴嘴與一幢大廈的外牆相距 12 m。視水為一連串質點，%s水射中外牆的位置離地多高？（噴嘴的高度可略去不計。）' % (U, NA),
   r'A firefighter on the ground sprays water at 22 %s at $58^\circ$ to the horizontal. The nozzle is 12 m from the wall of a building. Treat the water as particles and neglect air resistance. How high above the ground does the water hit the wall? (The height of the nozzle can be neglected.)' % U,
   o(y, 'm'), [o(uy * t, 'm'), o(uy * t - G * t * t, 'm'), o(uy * t + 0.5 * G * t * t, 'm')],
   r'$t=\dfrac{12}{22\cos58^\circ}=%s$ s，$y=(22\sin58^\circ)t-\frac{1}{2}(9.81)t^2=%s$ m（@0）。@1 忽略了重力；@2 漏了 $\frac{1}{2}$；@3 把重力項加了上去。' % (sf(t), sf(y)),
   r'$t=\dfrac{12}{22\cos58^\circ}=%s$ s, $y=(22\sin58^\circ)t-\frac{1}{2}(9.81)t^2=%s$ m (@0). @1 ignores gravity; @2 misses the $\frac{1}{2}$; @3 adds the gravity term.' % (sf(t), sf(y)),
   **figs(scene, u, th, xe=d, launcher='hose', objs=[('bldg', d, d + 3.0, 22.0, ('大廈', 'building'))], ulab='22 ' + U, thlab=deg(58), dims=[('dh', 0, d, '12 m')], H=3.2))

# M17 中：橋上斜拋落河
h, u, th = 28.0, 15.0, 40
ux, uy = comps(u, th)
t17 = t_down(uy, -h)
mc(2, r'一名學生站在橋上，在離河面 28 m 的高度以 15 %s 的速率把一塊小石拋出，方向在水平之上 $40^\circ$，小石其後落入河中。%s小石在空中的時間是多少？' % (U, NA),
   r'A student standing on a bridge throws a pebble from 28 m above the river at 15 %s at $40^\circ$ above the horizontal. The pebble then falls into the river. %s How long is the pebble in the air?' % (U, NAe),
   o(t17, 's'), [o(math.sqrt(2 * h / G), 's'), o(t_down(-uy, -h), 's'), o(t_down(u, -h), 's')],
   r'取向上為正：$-28=(15\sin40^\circ)t-\frac{1}{2}(9.81)t^2$，$t=%s$ s（@0）。@1 忽略了初速的垂直分量；@2 把垂直分量當作向下；@3 沒有分解初速（用 15 %s 作垂直分量）。' % (sf(t17), U),
   r'Taking upward as positive: $-28=(15\sin40^\circ)t-\frac{1}{2}(9.81)t^2$, $t=%s$ s (@0). @1 ignores the vertical component of the initial velocity; @2 takes it as downwards; @3 does not resolve (uses 15 %s as the vertical component).' % (sf(t17), U))

# M18 中：乒乓球過網
h, ux, d = 0.30, 8.0, 1.37
t = d / ux
y = h - 0.5 * G * t * t
mc(2, r'一名乒乓球員在球枱上方 0.30 m 處把球水平擊出，球的速率為 8.0 %s，球網與擊球點的水平距離為 1.37 m。%s球到達球網正上方時離枱面多高？' % (U, NA),
   r'A table-tennis player hits the ball horizontally from 0.30 m above the table at 8.0 %s. The net is 1.37 m horizontally from the hitting point. %s How high above the table is the ball when it is directly above the net?' % (U, NAe),
   o(y, 'm'), [o(0.5 * G * t * t, 'm'), o(h - G * t * t, 'm'), o(h, 'm', 2)],
   r'$t=\dfrac{1.37}{8.0}=%s$ s，下降 $\frac{1}{2}(9.81)t^2=%s$ m，高度 $=0.30-%s=%s$ m（@0）。@1 是下降的距離；@2 漏了 $\frac{1}{2}$；@3 忽略了重力。' % (sf(t), sf(0.5 * G * t * t), sf(0.5 * G * t * t), sf(y)),
   r'$t=\dfrac{1.37}{8.0}=%s$ s, drop $=\frac{1}{2}(9.81)t^2=%s$ m, height $=0.30-%s=%s$ m (@0). @1 is the drop; @2 misses the $\frac{1}{2}$; @3 ignores gravity.' % (sf(t), sf(0.5 * G * t * t), sf(0.5 * G * t * t), sf(y)))

# M19 難：熱氣球沙包（氣球下降）
h, vd, vh = 20.0, 2.0, 4.0
t19 = t_down(-vd, -h)
t0 = math.sqrt(2 * h / G)
t19w = t_down(vd, -h)
mc(3, r'一個熱氣球在離地 20 m 處以 2.0 %s 鉛垂下降，同時被風吹動，以 4.0 %s 水平移動。這時氣球上的人放下一個沙包。%s沙包落地點與放下沙包時氣球正下方的點相距多遠？' % (U, U, NA),
   r'A hot-air balloon at 20 m above the ground is descending vertically at 2.0 %s while drifting horizontally at 4.0 %s in the wind. A person in the balloon releases a sandbag at this moment. %s How far from the point directly below the release point does the sandbag land?' % (U, U, NAe),
   o(vh * t19, 'm'), [o(vh * t0, 'm'), ('0', '0'), o(vh * t19w, 'm')],
   r'沙包離手時有與氣球相同的速度：向下 2.0 %s、水平 4.0 %s。取向下為正：$20=2.0t+\frac{1}{2}(9.81)t^2$，$t=%s$ s；$x=4.0t=%s$ m（@0）。@1 以為沙包由靜止落下；@2 以為沙包鉛垂落下（沒有水平速度）；@3 把初速的垂直分量當作向上。' % (U, U, sf(t19), sf(vh * t19)),
   r'At release the sandbag has the balloon’s velocity: 2.0 %s down and 4.0 %s horizontal. Taking downward as positive: $20=2.0t+\frac{1}{2}(9.81)t^2$, $t=%s$ s; $x=4.0t=%s$ m (@0). @1 assumes it falls from rest; @2 assumes it falls vertically (no horizontal velocity); @3 takes the initial vertical velocity as upward.' % (U, U, sf(t19), sf(vh * t19)))

# M20 中：拋給露台上的朋友
u, th, dy = 12.0, 60, 3.0
ux, uy = comps(u, th)
td, tu_ = t_down(uy, dy), t_up(uy, dy)
mc(2, r'一名學生在地面上把一個布袋以 12 %s 拋出，方向與水平成 $60^\circ$。站在露台上的朋友在布袋下降途中把它接住，接住點比拋出點高 3.0 m。%s接住點與拋出點的水平距離是多少？' % (U, NA),
   r'A student on the ground throws a bean bag at 12 %s at $60^\circ$ to the horizontal. A friend on a balcony catches it on its way down, 3.0 m above the throwing point. %s What is the horizontal distance between the catching point and the throwing point?' % (U, NAe),
   o(ux * td, 'm'), [o(ux * tu_, 'm'), o(ux * 2 * uy / G, 'm'), o(u * td, 'm')],
   r'$3.0=(12\sin60^\circ)t-\frac{1}{2}(9.81)t^2$，下降途中取較大根 $t=%s$ s；$x=(12\cos60^\circ)t=%s$ m（@0）。@1 用了上升時的根；@2 以為接住點與拋出點同高；@3 用了速率而非水平分量。' % (sf(td), sf(ux * td)),
   r'$3.0=(12\sin60^\circ)t-\frac{1}{2}(9.81)t^2$; on the way down take the larger root $t=%s$ s; $x=(12\cos60^\circ)t=%s$ m (@0). @1 uses the rising root; @2 assumes the catch is at the throwing height; @3 uses the speed instead of the horizontal component.' % (sf(td), sf(ux * td)))

# M21 中：特技車飛越
u, th, gap = 20.0, 15, 18.0
ux, uy = comps(u, th)
R21 = ux * 2 * uy / G
mc(2, r'在特技表演中，一部汽車以 20 %s 的速率離開斜台，方向與水平成 $15^\circ$，要飛越兩個斜台之間 18 m 的空隙，落在與起飛點同一高度的另一斜台上。視汽車為質點，%s以下哪一項正確？' % (U, NA),
   r'In a stunt show, a car leaves a ramp at 20 %s at $15^\circ$ to the horizontal. It must cross an 18 m gap between two ramps and land on the other ramp at the same height as the take-off point. Treat the car as a particle and neglect air resistance. Which of the following is correct?' % U,
   ('射程 %s m，汽車能越過空隙。' % sf(R21), 'Range %s m; the car clears the gap.' % sf(R21)),
   [('射程 %s m，汽車不能越過空隙。' % sf(R21 / 2), 'Range %s m; the car does not clear the gap.' % sf(R21 / 2)),
    ('射程 %s m，汽車能越過空隙。' % sf(u * 2 * u / G), 'Range %s m; the car clears the gap.' % sf(u * 2 * u / G)),
    ('射程 %s m，汽車不能越過空隙。' % sf(uy * 2 * uy / G), 'Range %s m; the car does not clear the gap.' % sf(uy * 2 * uy / G))],
   r'$t=\dfrac{2(20\sin15^\circ)}{9.81}=%s$ s，射程 $=(20\cos15^\circ)t=%s$ m $>18$ m，能越過（@0）。@1 只用了上升時間；@2 沒有分解速度；@3 用了垂直分量求水平距離。' % (sf(2 * uy / G), sf(R21)),
   r'$t=\dfrac{2(20\sin15^\circ)}{9.81}=%s$ s, range $=(20\cos15^\circ)t=%s$ m $>18$ m, so it clears (@0). @1 uses only the rising time; @2 does not resolve; @3 uses the vertical component for the horizontal distance.' % (sf(2 * uy / G), sf(R21)),
   **figs(scene, u, th, h0=1.2, ye=1.2, launcher='ramp', objs=[('ramp2', R21, 4.0, 1.2)], ulab='20 ' + U, thlab=deg(15), H=2.0, W=7.5))

# M22 中：推鉛球
h0, u, th = 2.0, 13.0, 40
ux, uy = comps(u, th)
t22 = t_down(uy, -h0)
mc(2, r'一名鉛球運動員在離地 2.0 m 的高度把鉛球推出，鉛球離手時的速度為 13 %s，方向與水平成 $40^\circ$。%s鉛球落地點與離手點正下方相距多遠？' % (U, NA),
   r'A shot-putter releases the shot 2.0 m above the ground at 13 %s at $40^\circ$ to the horizontal. %s How far from the point directly below the release point does the shot land?' % (U, NAe),
   o(ux * t22, 'm'), [o(ux * 2 * uy / G, 'm'), o(u * t22, 'm'), o(ux * t_down(-uy, -h0), 'm')],
   r'$-2.0=(13\sin40^\circ)t-\frac{1}{2}(9.81)t^2$，$t=%s$ s；$x=(13\cos40^\circ)t=%s$ m（@0）。@1 忽略了離手高度（當作在地面推出）；@2 用了速率而非水平分量；@3 把垂直分量當作向下。' % (sf(t22), sf(ux * t22)),
   r'$-2.0=(13\sin40^\circ)t-\frac{1}{2}(9.81)t^2$, $t=%s$ s; $x=(13\cos40^\circ)t=%s$ m (@0). @1 ignores the release height; @2 uses the speed instead of the horizontal component; @3 takes the vertical component as downwards.' % (sf(t22), sf(ux * t22)))

# M23 中：水喉最大高度（噴嘴 1.0 m）
h0, u, th = 1.0, 15.0, 45
uy = u * math.sin(rad(th))
Hm = h0 + uy ** 2 / (2 * G)
mc(2, r'一名消防員手持水喉，噴嘴離地 1.0 m，水以 15 %s 射出，方向與水平成 $45^\circ$。視水為一連串質點，%s水柱最高點離地多高？' % (U, NA),
   r'A firefighter holds a hose with the nozzle 1.0 m above the ground. Water leaves at 15 %s at $45^\circ$ to the horizontal. Treat the water as particles and neglect air resistance. How high above the ground is the highest point of the jet?' % U,
   o(Hm, 'm'), [o(Hm - h0, 'm'), o(h0 + u * u / (2 * G), 'm'), o(u * u / (2 * G), 'm')],
   r'$\dfrac{(15\sin45^\circ)^2}{2(9.81)}=%s$ m，再加噴嘴高度：$%s+1.0=%s$ m（@0）。@1 漏了噴嘴高度；@2 和 @3 沒有分解速度。' % (sf(Hm - h0), sf(Hm - h0), sf(Hm)),
   r'$\dfrac{(15\sin45^\circ)^2}{2(9.81)}=%s$ m, plus the nozzle height: $%s+1.0=%s$ m (@0). @1 omits the nozzle height; @2 and @3 do not resolve the velocity.' % (sf(Hm - h0), sf(Hm - h0), sf(Hm)))

# M24 中：入籃時
mc(2, r'一名學生投籃，籃球在下降途中穿過籃框。%s以下哪些有關籃球穿過籃框一刻的陳述是正確的？\\(1) 速度的垂直分量向下。\\(2) 速度的水平分量與離手時相同。\\(3) 速率大於籃球在最高點時的速率。' % NA,
   r'A student shoots a basketball, which passes through the hoop on its way down. %s Which of the following statements about the ball at the moment it passes through the hoop is/are correct?\\(1) The vertical component of its velocity is downwards.\\(2) The horizontal component of its velocity is the same as at release.\\(3) Its speed is greater than its speed at the highest point.' % NAe,
   st('123'), [st('12'), st('2'), st('13')],
   r'下降途中垂直分速度向下，(1) 正確；水平分速度不變，(2) 正確；最高點的速率只有水平分量，入籃時多了垂直分量，速率較大，(3) 正確。答案 @0。',
   r'On the way down $v_y$ is downwards: (1) is correct; $v_x$ is unchanged: (2) is correct; at the top the speed is only $v_x$, while at the hoop there is also a vertical component, so the speed is greater: (3) is correct. Answer @0.')

# M25 中：巡遊花車雜耍
vc, vu = 2.5, 6.0
t25 = 2 * vu / G
mc(2, r'一架巡遊花車以 2.5 %s 的恆定速度在水平路面上行駛，車上的雜耍員把一個球相對花車以 6.0 %s 鉛垂向上拋出，並在同一高度接回。%s在球離手至被接回期間，球相對地面的水平位移是多少？' % (U, U, NA),
   r'A parade float moves at a constant velocity of 2.5 %s on a level road. A juggler on the float throws a ball vertically upwards at 6.0 %s relative to the float and catches it at the same height. %s What is the horizontal displacement of the ball relative to the ground between release and catching?' % (U, U, NAe),
   o(vc * t25, 'm'), [('0', '0'), o(vc * vu / G, 'm'), o(math.hypot(vc, vu) * t25, 'm')],
   r'時間 $t=\dfrac{2(6.0)}{9.81}=%s$ s；球的水平速度與花車相同，水平位移 $=2.5t=%s$ m（@0）。@2 只用了上升時間；@1 是相對花車的位移；@3 誤用合速率。' % (sf(t25), sf(vc * t25)),
   r'Time $t=\dfrac{2(6.0)}{9.81}=%s$ s; the ball has the float’s horizontal velocity, so displacement $=2.5t=%s$ m (@0). @2 uses only the rising time; @1 is the displacement relative to the float; @3 wrongly uses the resultant speed.' % (sf(t25), sf(vc * t25)))

# M26 難：滑水梯斜向下
h, u, th = 2.0, 6.0, -20
ux, uy = comps(u, th)
t26 = t_down(uy, -h)
t0 = math.sqrt(2 * h / G)
mc(3, r'在水上樂園，一名小童以 6.0 %s 的速率離開滑水梯末端，方向在水平之下 $20^\circ$。末端在水面之上 2.0 m。視小童為質點，%s小童入水點與滑水梯末端的水平距離是多少？' % (U, NA),
   r'At a water park, a child leaves the end of a water slide at 6.0 %s at $20^\circ$ below the horizontal. The end of the slide is 2.0 m above the water. Treat the child as a particle and neglect air resistance. What is the horizontal distance between the point where the child enters the water and the end of the slide?' % U,
   o(ux * t26, 'm'), [o(ux * t0, 'm'), o(ux * t_down(-uy, -h), 'm'), o(u * t0, 'm')],
   r'取向上為正：$u_y=-6.0\sin20^\circ=%s$ %s，$-2.0=%st-\frac{1}{2}(9.81)t^2$，$t=%s$ s；$x=(6.0\cos20^\circ)t=%s$ m（@0）。@1 當作水平飛出；@2 把垂直分量當作向上；@3 當作以 6.0 %s 水平飛出。' % (sf(uy), U, sf(uy), sf(t26), sf(ux * t26), U),
   r'Taking upward as positive: $u_y=-6.0\sin20^\circ=%s$ %s, $-2.0=%st-\frac{1}{2}(9.81)t^2$, $t=%s$ s; $x=(6.0\cos20^\circ)t=%s$ m (@0). @1 treats the launch as horizontal; @2 takes the vertical component as upwards; @3 treats it as horizontal at 6.0 %s.' % (sf(uy), U, sf(uy), sf(t26), sf(ux * t26), U))

# M27 中：向上與向下拋
mc(2, r'一名學生在天台邊以相同速率先後把兩個相同的球拋出：球 X 的方向在水平之上 $30^\circ$，球 Y 的方向在水平之下 $30^\circ$。兩球都落在下面的地面上。%s以下哪些陳述是正確的？\\(1) 兩球落地時的速率相同。\\(2) 兩球在空中的時間相同。\\(3) 兩球速度的水平分量相同。' % NA,
   r'At the edge of a rooftop, a student throws two identical balls one after the other at the same speed: ball X at $30^\circ$ above the horizontal and ball Y at $30^\circ$ below the horizontal. Both land on the ground below. %s Which of the following statements is/are correct?\\(1) The two balls reach the ground with the same speed.\\(2) The two balls are in the air for the same time.\\(3) The two balls have the same horizontal component of velocity.' % NAe,
   st('13'), [st('1'), st('12'), st('123')],
   r'兩球初動能和下降高度都相同，由能量守恆落地速率相同，(1) 正確。X 先上升再下降，時間較長，(2) 錯誤。兩者水平分量都是 $u\cos30^\circ$，(3) 正確。答案 @0。',
   r'Same initial KE and same drop in height, so by conservation of energy the landing speeds are equal: (1) is correct. X rises first, so it takes longer: (2) is wrong. Both have horizontal component $u\cos30^\circ$: (3) is correct. Answer @0.')

# M28 難：最高點剛越過牆
Hw, dw = 2.0, 8.0
uy = math.sqrt(2 * G * Hw)
tt = uy / G
ux = dw / tt
u28 = math.hypot(ux, uy)
mc(3, r'一名學生從水平地面把一個球踢出，球在路徑的最高點剛好越過一幅高 2.0 m 的牆，牆與踢球點的水平距離為 8.0 m。%s球被踢出時的速率是多少？' % NA,
   r'A student kicks a ball from level ground. At the highest point of its path the ball just clears a wall 2.0 m high, which is 8.0 m horizontally from the kicking point. %s What is the speed of the ball when kicked?' % NAe,
   o(u28, U), [o(ux, U), o(uy, U), o(ux + uy, U)],
   r'最高點垂直分速度為零：$u_y=\sqrt{2(9.81)(2.0)}=%s$ %s，$t=\dfrac{u_y}{g}=%s$ s，$u_x=\dfrac{8.0}{t}=%s$ %s；$u=\sqrt{u_x^2+u_y^2}=%s$ %s（@0）。@1 只有水平分量；@2 只有垂直分量；@3 把兩分量直接相加。' % (sf(uy), U, sf(tt), sf(ux), U, sf(u28), U),
   r'At the top $v_y=0$: $u_y=\sqrt{2(9.81)(2.0)}=%s$ %s, $t=\dfrac{u_y}{g}=%s$ s, $u_x=\dfrac{8.0}{t}=%s$ %s; $u=\sqrt{u_x^2+u_y^2}=%s$ %s (@0). @1 is only $u_x$; @2 only $u_y$; @3 adds the components directly.' % (sf(uy), U, sf(tt), sf(ux), U, sf(u28), U),
   **figs(scene, u28, math.degrees(math.atan(uy / ux)), objs=[('wall', dw, Hw, None)], dims=[('dh', 0, dw, '8.0 m'), ('dv', dw, 0, Hw, '2.0 m', 'right')], H=2.2))

# M29 中：噴嘴 1.2 m，最大高度
h0, u, th = 1.2, 10.0, 30
uy = u * math.sin(rad(th))
Hm = h0 + uy ** 2 / (2 * G)
mc(2, r'一名學生手持水喉為花圃澆水，噴嘴離地 1.2 m，水以 10 %s 射出，方向在水平之上 $30^\circ$。視水為一連串質點，%s水柱最高點離地多高？' % (U, NA),
   r'A student waters a flower bed with a hose. The nozzle is 1.2 m above the ground and the water leaves at 10 %s at $30^\circ$ above the horizontal. Treat the water as particles and neglect air resistance. How high above the ground is the highest point of the jet?' % U,
   o(Hm, 'm'), [o(Hm - h0, 'm'), o(h0 + u * u / (2 * G), 'm'), o(h0 + uy ** 2 / G, 'm')],
   r'$\dfrac{(10\sin30^\circ)^2}{2(9.81)}=%s$ m，加上 1.2 m：$%s$ m（@0）。@1 漏了噴嘴高度；@2 沒有分解速度；@3 漏了分母的 2。' % (sf(Hm - h0), sf(Hm)),
   r'$\dfrac{(10\sin30^\circ)^2}{2(9.81)}=%s$ m, plus 1.2 m: $%s$ m (@0). @1 omits the nozzle height; @2 does not resolve; @3 misses the 2 in the denominator.' % (sf(Hm - h0), sf(Hm)))

# M30 難：射門越過橫楣
u, th, d, bar = 22.0, 20, 20.0, 2.44
ux, uy = comps(u, th)
t = d / ux
y = yat(uy, t)
assert y > bar
mc(3, r'一名足球員在龍門前 20 m 處把足球從地面射出，速度為 22 %s，方向與水平成 $20^\circ$。龍門橫楣離地 2.44 m。%s以下哪一項正確？' % (U, NA),
   r'A footballer shoots from the ground 20 m in front of the goal at 22 %s at $20^\circ$ to the horizontal. The crossbar is 2.44 m above the ground. %s Which of the following is correct?' % (U, NAe),
   ('足球在龍門線上離地 %s m，從橫楣上方越過。' % sf(y), 'At the goal line the ball is %s m high and passes over the crossbar.' % sf(y)),
   [('足球在龍門線上離地 %s m，射入龍門。' % sf(y), 'At the goal line the ball is %s m high and goes into the goal.' % sf(y)),
    ('足球在龍門線上離地 %s m，從橫楣上方越過。' % sf(uy * t), 'At the goal line the ball is %s m high and passes over the crossbar.' % sf(uy * t)),
    ('足球在龍門線上離地 %s m，從橫楣上方越過。' % sf(uy * t + 0.5 * G * t * t), 'At the goal line the ball is %s m high and passes over the crossbar.' % sf(uy * t + 0.5 * G * t * t))],
   r'$t=\dfrac{20}{22\cos20^\circ}=%s$ s，$y=(22\sin20^\circ)t-\frac{1}{2}(9.81)t^2=%s$ m $>2.44$ m，球從橫楣上方越過（@0）。@1 計算正確但判斷錯誤；@2 忽略了重力；@3 把重力項加了上去。' % (sf(t), sf(y)),
   r'$t=\dfrac{20}{22\cos20^\circ}=%s$ s, $y=(22\sin20^\circ)t-\frac{1}{2}(9.81)t^2=%s$ m $>2.44$ m, so the ball passes over the bar (@0). @1 has the right height but the wrong conclusion; @2 ignores gravity; @3 adds the gravity term.' % (sf(t), sf(y)),
   **figs(scene, u, th, objs=[('post', d, bar, ('橫楣', 'crossbar'), 'left')], ulab='22 ' + U, thlab=deg(20), dims=[('dh', 0, d, '20 m')], H=1.6, xmax_extra=1.5))

# M31 難：火車上斜拋
vt, u, th = 5.0, 8.0, 40
ux, uy = comps(u, th)
vx = vt + ux
v31 = math.hypot(vx, uy)
mc(3, r'一列火車以 5.0 %s 的恆定速度在水平路軌上向前行駛。開放式車卡上的一名乘客把一個球向前拋出，球相對火車的速度為 8.0 %s，方向在水平之上 $40^\circ$。%s剛拋出時，地面上的觀察者看到球的速率是多少？' % (U, U, NA),
   r'A train moves forward at a constant velocity of 5.0 %s on a level track. A passenger in an open carriage throws a ball forwards at 8.0 %s at $40^\circ$ above the horizontal relative to the train. %s Just after the throw, what is the speed of the ball seen by an observer on the ground?' % (U, U, NAe),
   o(v31, U), [o(u, U, 2), o(u + vt, U), o(math.hypot(u, vt), U)],
   r'相對地面：水平分量 $=5.0+8.0\cos40^\circ=%s$ %s，垂直分量 $=8.0\sin40^\circ=%s$ %s；速率 $=\sqrt{%s^2+%s^2}=%s$ %s（@0）。@1 忽略了火車的速度；@2 把速率直接相加；@3 誤把兩速度當作互相垂直。' % (sf(vx), U, sf(uy), U, sf(vx), sf(uy), sf(v31), U),
   r'Relative to the ground: horizontal $=5.0+8.0\cos40^\circ=%s$ %s, vertical $=8.0\sin40^\circ=%s$ %s; speed $=\sqrt{%s^2+%s^2}=%s$ %s (@0). @1 ignores the train; @2 adds the speeds directly; @3 wrongly treats the two velocities as perpendicular.' % (sf(vx), U, sf(uy), U, sf(vx), sf(uy), sf(v31), U))

# M32 難：最高點的動量
m, u, th = 0.43, 18.0, 40
ux, uy = comps(u, th)
ptop = m * ux
mc(3, r'一個質量 0.43 kg 的欖球從水平草地被踢出，速度為 18 %s，方向與水平成 $40^\circ$。%s欖球到達最高點時的動量是多少？' % (U, NA),
   r'A rugby ball of mass 0.43 kg is kicked from level grass at 18 %s at $40^\circ$ to the horizontal. %s What is the momentum of the ball at its highest point?' % (U, NAe),
   (o(ptop, PU) + '，水平', o(ptop, PU) + ', horizontal'),
   [('0', '0'), (o(m * u, PU) + '，水平', o(m * u, PU) + ', horizontal'),
    (o(m * uy, PU) + '，水平', o(m * uy, PU) + ', horizontal')],
   r'在最高點垂直分速度為零，只餘水平分速度 $18\cos40^\circ=%s$ %s（水平方向不受力，保持不變）。$p=mv=0.43\times%s=%s$ %s，方向水平（@0）。@1 誤以為最高點速度為零；@2 沒有分解速度；@3 用了 $\sin40^\circ$（垂直分量）。' % (sf(ux), U, sf(ux), sf(ptop), PU),
   r'At the top the vertical velocity is zero and only the horizontal component $18\cos40^\circ=%s$ %s remains (no horizontal force, so it is unchanged). $p=mv=0.43\times%s=%s$ %s, horizontal (@0). @1 wrongly takes the velocity at the top as zero; @2 does not resolve the velocity; @3 uses $\sin40^\circ$ (the vertical component).' % (sf(ux), U, sf(ux), sf(ptop), PU))

# M33 中：能量求窗口速率
u, dh = 16.0, 7.0
v = math.sqrt(u * u - 2 * G * dh)
mc(2, r'一名消防員在地面用水喉向大廈射水，水以 16 %s 離開噴嘴。射出方向未知，但水能射進一個比噴嘴高 7.0 m 的窗口。視水為一連串質點，%s水到達窗口時的速率是多少？' % (U, NA),
   r'A firefighter on the ground sprays water at a building. The water leaves the nozzle at 16 %s in an unknown direction, and it is able to enter a window 7.0 m above the nozzle. Treat the water as particles and neglect air resistance. What is the speed of the water when it reaches the window?' % U,
   o(v, U), [o(u - math.sqrt(2 * G * dh), U), o(math.sqrt(u * u + 2 * G * dh), U), o(math.sqrt(u * u - G * dh), U)],
   r'能量守恆：$\frac{1}{2}v^2=\frac{1}{2}(16)^2-(9.81)(7.0)$，$v=%s$ %s（@0）。只要水能到達窗口，答案與射出方向無關。@1 把速率直接相減；@2 把勢能加了上去；@3 漏了 $2gh$ 中的 2。' % (sf(v), U),
   r'Energy conservation: $\frac{1}{2}v^2=\frac{1}{2}(16)^2-(9.81)(7.0)$, $v=%s$ %s (@0). As long as the water reaches the window, the answer does not depend on the direction. @1 subtracts speeds directly; @2 adds the PE; @3 misses the 2 in $2gh$.' % (sf(v), U))


# =====================================================================
# 拋體綜合應用：SQ（20）
# =====================================================================
T = 'mixed'

# MS1 易：水喉射向大廈
u, th, d = 18.0, 60, 10.0
ux, uy = comps(u, th)
t = d / ux
y = yat(uy, t)
sq(1, r'一名消防員在地面上用水喉向一幢大廈射水。水以 18 %s 離開噴嘴，方向與水平成 $60^\circ$，噴嘴與大廈外牆的水平距離為 10 m（噴嘴高度可略去不計）。視水為一連串質點，%s' % (U, NA),
   r'A firefighter on the ground sprays water at a building. The water leaves the nozzle at 18 %s at $60^\circ$ to the horizontal; the nozzle is 10 m horizontally from the wall (the nozzle height can be neglected). Treat the water as particles and neglect air resistance.' % U,
   [P(2, 3, r'求水由噴嘴到達外牆所需的時間。', r'Find the time for the water to travel from the nozzle to the wall.',
      r'$u_x=18\cos60^\circ=%s$ %s \quad 1M\\$t=\dfrac{10}{%s}=%s$ s \quad 1A' % (sf(ux), U, sf(ux), sf(t)),
      r'$u_x=18\cos60^\circ=%s$ %s \quad 1M\\$t=\dfrac{10}{%s}=%s$ s \quad 1A' % (sf(ux), U, sf(ux), sf(t)), '1M+1A'),
    P(2, 3, r'求水射中外牆的位置離地多高。', r'Find the height above the ground at which the water hits the wall.',
      r'$y=(18\sin60^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(y)),
      r'$y=(18\sin60^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(y)), '1M+1A')],
   **figs(scene, u, th, xe=d, launcher='hose', objs=[('bldg', d, d + 3.0, 16.0, ('大廈', 'building'))], ulab='18 ' + U, thlab=deg(60), dims=[('dh', 0, d, '10 m')], H=3.2))

# MS2 易：排球
h0, u, th = 2.5, 6.0, 30
ux, uy = comps(u, th)
t = t_down(uy, -h0)
sq(1, r'一名學生在離地 2.5 m 的高度把排球拋出，排球離手時的速度為 6.0 %s，方向在水平之上 $30^\circ$，最後落在水平地面上。%s' % (U, NA),
   r'A student throws a volleyball from 2.5 m above the ground at 6.0 %s at $30^\circ$ above the horizontal. The ball lands on the level ground. %s' % (U, NAe),
   [P(2, 2, r'求排球初速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the initial velocity.',
      r'$u_x=6.0\cos30^\circ=%s$ %s \quad 1A\\$u_y=6.0\sin30^\circ=%s$ %s \quad 1A' % (sf(ux), U, sf(uy), U),
      r'$u_x=6.0\cos30^\circ=%s$ %s \quad 1A\\$u_y=6.0\sin30^\circ=%s$ %s \quad 1A' % (sf(ux), U, sf(uy), U), '1A+1A'),
    P(2, 4, r'取向上為正，求排球在空中的時間。', r'Taking upward as positive, find the time the ball is in the air.',
      r'$-2.5=3.0t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t),
      r'$-2.5=3.0t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A')],
   **figs(scene, u, th, h0=h0, ulab='6.0 ' + U, thlab=deg(30), dims=[('dv', 0, 0, h0, '2.5 m', 'left')], H=2.4, arc=(0.45, 0.78)))

# MS3 易：渡輪上拋球
vb, vu = 3.0, 5.0
t = 2 * vu / G
sq(1, r'一艘渡輪以 3.0 %s 的恆定速度在平靜的海面上直線航行。甲板上的一名乘客把一個球相對渡輪以 5.0 %s 鉛垂向上拋出，並在同一高度接回。%s' % (U, U, NA),
   r'A ferry sails in a straight line at a constant velocity of 3.0 %s on calm water. A passenger on the deck throws a ball vertically upwards at 5.0 %s relative to the ferry and catches it at the same height. %s' % (U, U, NAe),
   [P(2, 3, r'求球由拋出至被接回的時間。', r'Find the time from throwing to catching the ball.',
      r'$0=5.0t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t),
      r'$0=5.0t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(1, 2, r'求這段時間內球相對海岸的水平位移。', r'Find the horizontal displacement of the ball relative to the shore in this time.',
      r'$x=3.0\times%s=%s$ m，沿渡輪前進方向 \quad 1A' % (sf(t), sf(vb * t)),
      r'$x=3.0\times%s=%s$ m in the direction of the ferry’s motion \quad 1A' % (sf(t), sf(vb * t)), '1A'),
    P(2, 3, r'球會落回乘客的手中、他的前方還是後方？解釋你的答案。', r'Does the ball fall back into the passenger’s hand, in front of him or behind him? Explain.',
      r'落回乘客手中 \quad 1\\球離手時已有與渡輪相同的水平速度 3.0 %s，空中沒有水平力，水平速度不變，所以與乘客的水平位移相同 \quad 1' % U,
      r'Into his hand \quad 1\\At release the ball already has the ferry’s horizontal velocity of 3.0 %s; with no horizontal force this stays constant, so it moves the same horizontal distance as the passenger \quad 1' % U, '1+1')])

# MS4 易：最高點越過圍欄
Hf, df = 3.2, 9.0
uy = math.sqrt(2 * G * Hf)
tt = uy / G
ux = df / tt
sq(1, r'一名學生從水平地面把一個球踢出，球在路徑的最高點剛好越過一道高 3.2 m 的圍欄，圍欄與踢球點的水平距離為 9.0 m。%s' % NA,
   r'A student kicks a ball from level ground. At the highest point of its path the ball just clears a fence 3.2 m high, which is 9.0 m horizontally from the kicking point. %s' % NAe,
   [P(2, 3, r'求初速度的垂直分量。', r'Find the vertical component of the initial velocity.',
      r'最高點 $v_y=0$：$0=u_y^2-2(9.81)(3.2)$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(uy), U),
      r'At the top $v_y=0$: $0=u_y^2-2(9.81)(3.2)$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(uy), U), '1M+1A'),
    P(1, 2, r'求球由踢出至到達圍欄的時間。', r'Find the time for the ball to reach the fence.',
      r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1A' % (sf(uy), sf(tt)), r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1A' % (sf(uy), sf(tt)), '1A'),
    P(1, 2, r'求初速度的水平分量。', r'Find the horizontal component of the initial velocity.',
      r'$u_x=\dfrac{9.0}{%s}=%s$ %s \quad 1A' % (sf(tt), sf(ux), U), r'$u_x=\dfrac{9.0}{%s}=%s$ %s \quad 1A' % (sf(tt), sf(ux), U), '1A')],
   **figs(scene, math.hypot(ux, uy), math.degrees(math.atan(uy / ux)), objs=[('wall', df, Hf, ('圍欄', 'fence'))], dims=[('dh', 0, df, '9.0 m'), ('dv', df, 0, Hf, '3.2 m', 'left')], H=2.4))

# MS5 易：網球發球過網
h0, ux, dn, hn = 2.7, 30.0, 11.9, 0.914
t = dn / ux
y = h0 - 0.5 * G * t * t
sq(1, r'一名網球員在離地 2.7 m 的高度把網球水平擊出，網球的速率為 30 %s。球網與擊球點的水平距離為 11.9 m，網頂離地 0.914 m。%s' % (U, NA),
   r'A tennis player hits the ball horizontally from 2.7 m above the ground at 30 %s. The net is 11.9 m horizontally from the hitting point and its top is 0.914 m above the ground. %s' % (U, NAe),
   [P(1, 2, r'求網球到達球網所需的時間。', r'Find the time for the ball to reach the net.',
      r'$t=\dfrac{11.9}{30}=%s$ s \quad 1A' % sf(t), r'$t=\dfrac{11.9}{30}=%s$ s \quad 1A' % sf(t), '1A'),
    P(2, 3, r'網球能否越過球網？以計算支持你的答案。', r'Does the ball clear the net? Support your answer with a calculation.',
      r'下降 $=\frac{1}{2}(9.81)(%s)^2=%s$ m，高度 $=2.7-%s=%s$ m \quad 1M\\$%s$ m $>0.914$ m，能越過 \quad 1A' % (sf(t), sf(0.5 * G * t * t), sf(0.5 * G * t * t), sf(y), sf(y)),
      r'Drop $=\frac{1}{2}(9.81)(%s)^2=%s$ m, height $=2.7-%s=%s$ m \quad 1M\\$%s$ m $>0.914$ m, so it clears \quad 1A' % (sf(t), sf(0.5 * G * t * t), sf(0.5 * G * t * t), sf(y), sf(y)), '1M+1A')],
   **figs(scene, ux, 0.0001, h0=h0, xe=dn + 6, objs=[('net', dn, hn, ('球網', 'net'))], dims=[('dh', 0, dn, '11.9 m'), ('dv', 0, 0, h0, '2.7 m', 'left')], H=1.8))

# MS6 易：山丘上擊高爾夫球
h0, u, th = 12.0, 25.0, 30
ux, uy = comps(u, th)
Hm = h0 + uy ** 2 / (2 * G)
sq(1, r'一名高爾夫球手站在比下方平地高 12 m 的山丘頂，把球以 25 %s 擊出，方向在水平之上 $30^\circ$，球最後落在下方平地上。%s' % (U, NA),
   r'A golfer on top of a hill 12 m above the flat ground below hits a ball at 25 %s at $30^\circ$ above the horizontal. The ball finally lands on the flat ground below. %s' % (U, NAe),
   [P(1, 2, r'求初速度的垂直分量。', r'Find the vertical component of the initial velocity.',
      r'$u_y=25\sin30^\circ=%s$ %s \quad 1A' % (sf(uy), U), r'$u_y=25\sin30^\circ=%s$ %s \quad 1A' % (sf(uy), U), '1A'),
    P(2, 3, r'求球的最高點離下方平地多高。', r'Find the height of the highest point of the ball above the flat ground.',
      r'$\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1M\\$%s+12=%s$ m \quad 1A' % (sf(uy), sf(uy ** 2 / (2 * G)), sf(uy ** 2 / (2 * G)), sf(Hm)),
      r'$\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1M\\$%s+12=%s$ m \quad 1A' % (sf(uy), sf(uy ** 2 / (2 * G)), sf(uy ** 2 / (2 * G)), sf(Hm)), '1M+1A'),
    P(1, 2, r'求球由擊出至到達最高點的時間。', r'Find the time from the hit to the highest point.',
      r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1A' % (sf(uy), sf(uy / G)), r'$t=\dfrac{%s}{9.81}=%s$ s \quad 1A' % (sf(uy), sf(uy / G)), '1A')],
   **figs(scene, u, th, h0=h0, launcher='block', blab=('山丘', 'hill'), ulab='25 ' + U, thlab=deg(30), dims=[('dv', 0, 0, h0, '12 m', 'right')], H=3.0, gl=1.6))

# MS7 中：欖球射門
u, th, d, bar = 22.0, 40, 30.0, 3.0
ux, uy = comps(u, th)
t = d / ux
y = yat(uy, t)
vy = uy - G * t
sq(2, r'一名欖球員在龍門柱前 30 m 處把欖球從地面踢出，速度為 22 %s，方向與水平成 $40^\circ$。欖球要越過離地 3.0 m 的橫楣才算得分。%s' % (U, NA),
   r'A rugby player kicks the ball from the ground 30 m in front of the goal posts at 22 %s at $40^\circ$ to the horizontal. To score, the ball must pass over the crossbar, 3.0 m above the ground. %s' % (U, NAe),
   [P(2, 3, r'求欖球到達龍門柱所需的時間。', r'Find the time for the ball to reach the goal posts.',
      r'$t=\dfrac{30}{22\cos40^\circ}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t), r'$t=\dfrac{30}{22\cos40^\circ}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(2, 3, r'欖球能否得分？以計算支持你的答案。', r'Does the kick score? Support your answer with a calculation.',
      r'$y=(22\sin40^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1M\\$>3.0$ m，能得分 \quad 1A' % (sf(t), sf(t), sf(y)),
      r'$y=(22\sin40^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1M\\$>3.0$ m, so it scores \quad 1A' % (sf(t), sf(t), sf(y)), '1M+1A'),
    P(2, 3, r'欖球越過橫楣時正在上升還是下降？解釋你的答案。', r'Is the ball rising or falling as it passes over the crossbar? Explain.',
      r'$v_y=22\sin40^\circ-(9.81)(%s)=%s$ %s \quad 1M\\$v_y$ 為負（向下），所以正在下降 \quad 1A' % (sf(t), sf(vy), U),
      r'$v_y=22\sin40^\circ-(9.81)(%s)=%s$ %s \quad 1M\\$v_y$ is negative (downwards), so it is falling \quad 1A' % (sf(t), sf(vy), U), '1M+1A')],
   **figs(scene, u, th, objs=[('post', d, bar, ('橫楣', 'crossbar'))], ulab='22 ' + U, thlab=deg(40), dims=[('dh', 0, d, '30 m')], H=2.8))

# MS8 中：噴嘴 1.5 m，射向窗口
h0, u, th, d, win = 1.5, 20.0, 50, 18.0, 15.0
ux, uy = comps(u, th)
t = d / ux
y = h0 + yat(uy, t)
assert y < win
sq(2, r'一名消防員手持水喉，噴嘴離地 1.5 m，水以 20 %s 射出，方向與水平成 $50^\circ$。噴嘴與一幢大廈外牆的水平距離為 18 m，外牆上有一個離地 15.0 m 的窗口 W。視水為一連串質點，%s' % (U, NA),
   r'A firefighter holds a hose with the nozzle 1.5 m above the ground. Water leaves at 20 %s at $50^\circ$ to the horizontal. The nozzle is 18 m horizontally from the wall of a building, which has a window W 15.0 m above the ground. Treat the water as particles and neglect air resistance.' % U,
   [P(2, 3, r'求水由噴嘴到達外牆所需的時間。', r'Find the time for the water to reach the wall.',
      r'$t=\dfrac{18}{20\cos50^\circ}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t), r'$t=\dfrac{18}{20\cos50^\circ}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(2, 3, r'求水射中外牆的位置離地多高，並說明水能否射進窗口 W。', r'Find the height above the ground at which the water hits the wall, and state whether the water enters window W.',
      r'$y=1.5+(20\sin50^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1M+1A\\（低於 15.0 m，不能射進 W）' % (sf(t), sf(t), sf(y)),
      r'$y=1.5+(20\sin50^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1M+1A\\(below 15.0 m, so it does not enter W)' % (sf(t), sf(t), sf(y)), '1M+1A'),
    P(1, 2, r'在不改變射出方向和噴嘴位置的情況下，建議一個方法令水能射得更高。', r'Without changing the direction of the jet or the position of the nozzle, suggest one way to make the water hit the wall higher up.',
      r'增大水的射出速率（例如加大水壓） \quad 1', r'Increase the speed of the water (e.g. increase the water pressure) \quad 1', '1')],
   **figs(scene, u, th, h0=h0, xe=d, launcher='hose', objs=[('bldg', d, d + 3.5, 18.0, ('大廈', 'building')), ('win', d, win, 'W')], ulab='20 ' + U, thlab=deg(50), dims=[('dh', 0, d, '18 m')], H=3.2))

# MS9 中：投籃
h0, u, th, hh = 2.1, 8.0, 52, 3.05
ux, uy = comps(u, th)
Hm = h0 + uy ** 2 / (2 * G)
td = t_down(uy, hh - h0)
sq(2, r'一名學生在離地 2.1 m 的高度投籃，籃球離手時的速度為 8.0 %s，方向與水平成 $52^\circ$，籃球在下降途中穿過離地 3.05 m 的籃框。%s' % (U, NA),
   r'A student shoots a basketball from 2.1 m above the floor at 8.0 %s at $52^\circ$ to the horizontal. The ball passes through the hoop, 3.05 m above the floor, on its way down. %s' % (U, NAe),
   [P(2, 3, r'求籃球最高點離地的高度。', r'Find the height of the highest point of the ball above the floor.',
      r'$\dfrac{(8.0\sin52^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\高度 $=2.1+%s=%s$ m \quad 1A' % (sf(uy ** 2 / (2 * G)), sf(uy ** 2 / (2 * G)), sf(Hm)),
      r'$\dfrac{(8.0\sin52^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\Height $=2.1+%s=%s$ m \quad 1A' % (sf(uy ** 2 / (2 * G)), sf(uy ** 2 / (2 * G)), sf(Hm)), '1M+1A'),
    P(2, 4, r'求籃球由離手至穿過籃框的時間。', r'Find the time from release until the ball passes through the hoop.',
      r'$0.95=(8.0\sin52^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\取下降時的較大根，$t=%s$ s \quad 1A' % sf(td),
      r'$0.95=(8.0\sin52^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\Taking the larger root (on the way down), $t=%s$ s \quad 1A' % sf(td), '1M+1A'),
    P(1, 2, r'求籃框與離手點的水平距離。', r'Find the horizontal distance between the hoop and the release point.',
      r'$x=(8.0\cos52^\circ)(%s)=%s$ m \quad 1A' % (sf(td), sf(ux * td)), r'$x=(8.0\cos52^\circ)(%s)=%s$ m \quad 1A' % (sf(td), sf(ux * td)), '1A')],
   **figs(scene, u, th, h0=h0, xe=ux * td, objs=[('hoop', ux * td, hh, None)], ulab='8.0 ' + U, thlab=deg(52), dims=[('dv', 0, 0, h0, '2.1 m', 'left')], H=2.8, xmax_extra=0.8))

# MS10 中：火車上斜拋
vt, u, th = 4.0, 6.0, 50
ux, uy = comps(u, th)
vx = vt + ux
t = 2 * uy / G
sq(2, r'一列觀光火車以 4.0 %s 的恆定速度在水平路軌上行駛。開放式車卡上的一名乘客把一個球向前拋出，球相對火車的速度為 6.0 %s，方向在水平之上 $50^\circ$，並在同一高度被另一乘客接住。%s' % (U, U, NA),
   r'A sightseeing train moves at a constant velocity of 4.0 %s on a level track. A passenger in an open carriage throws a ball forwards at 6.0 %s at $50^\circ$ above the horizontal relative to the train; another passenger catches it at the same height. %s' % (U, U, NAe),
   [P(2, 2, r'求剛拋出時，球相對地面的速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the ball’s velocity relative to the ground just after the throw.',
      r'水平：$4.0+6.0\cos50^\circ=%s$ %s \quad 1A\\垂直：$6.0\sin50^\circ=%s$ %s \quad 1A' % (sf(vx), U, sf(uy), U),
      r'Horizontal: $4.0+6.0\cos50^\circ=%s$ %s \quad 1A\\Vertical: $6.0\sin50^\circ=%s$ %s \quad 1A' % (sf(vx), U, sf(uy), U), '1A+1A'),
    P(1, 2, r'求剛拋出時球相對地面的速率。', r'Find the speed of the ball relative to the ground just after the throw.',
      r'$\sqrt{%s^2+%s^2}=%s$ %s \quad 1A' % (sf(vx), sf(uy), sf(math.hypot(vx, uy)), U), r'$\sqrt{%s^2+%s^2}=%s$ %s \quad 1A' % (sf(vx), sf(uy), sf(math.hypot(vx, uy)), U), '1A'),
    P(2, 3, r'求球在空中的時間，以及這段時間內球相對地面的水平位移。', r'Find the time the ball is in the air and its horizontal displacement relative to the ground in this time.',
      r'$t=\dfrac{2(%s)}{9.81}=%s$ s \quad 1A\\$x=(%s)(%s)=%s$ m \quad 1A' % (sf(uy), sf(t), sf(vx), sf(t), sf(vx * t)),
      r'$t=\dfrac{2(%s)}{9.81}=%s$ s \quad 1A\\$x=(%s)(%s)=%s$ m \quad 1A' % (sf(uy), sf(t), sf(vx), sf(t), sf(vx * t)), '1A+1A')])

# MS11 中：水柱照片數據
ux, uy = 6.0, 8.0
ts = [0, 0.20, 0.40, 0.60, 0.80]
xs_ = [ux * t for t in ts]
ys_ = [yat(uy, t) for t in ts]
y4 = ys_[2]
uyc = (y4 + 0.5 * G * 0.16) / 0.40
Tt = 2 * 8.0 / G
sq(2, r'一名學生拍攝從水喉噴嘴射出的水柱，並分析其中一粒水點的位置。下表列出水點離開噴嘴後在不同時刻相對噴嘴的水平位移 $x$ 及垂直位移 $y$（向上為正）。視水點為質點，%s' % NA,
   r'A student films the water jet from a hose nozzle and analyses the position of one water drop. The table gives the horizontal displacement $x$ and vertical displacement $y$ (upward positive) of the drop relative to the nozzle at different times after it leaves. Treat the drop as a particle and neglect air resistance.',
   [P(1, 2, r'由表求水點的水平分速度。', r'Use the table to find the horizontal velocity of the drop.',
      r'$u_x=\dfrac{1.20}{0.20}=6.0$ %s \quad 1A' % U, r'$u_x=\dfrac{1.20}{0.20}=6.0$ %s \quad 1A' % U, '1A'),
    P(2, 3, r'利用 $t=0.40$ s 的數據，求水點離開噴嘴時速度的垂直分量。', r'Using the data at $t=0.40$ s, find the vertical component of the velocity of the drop as it leaves the nozzle.',
      r'$%s=u_y(0.40)-\frac{1}{2}(9.81)(0.40)^2$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(y4), sf(uyc, 2), U),
      r'$%s=u_y(0.40)-\frac{1}{2}(9.81)(0.40)^2$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (sf(y4), sf(uyc, 2), U), '1M+1A'),
    P(2, 3, r'預測水點回到噴嘴高度的時刻，以及當時與噴嘴的水平距離。', r'Predict the time at which the drop returns to the height of the nozzle and its horizontal distance from the nozzle at that time.',
      r'$t=\dfrac{2(8.0)}{9.81}=%s$ s \quad 1A\\$x=6.0\times%s=%s$ m \quad 1A' % (sf(Tt), sf(Tt), sf(6.0 * Tt)),
      r'$t=\dfrac{2(8.0)}{9.81}=%s$ s \quad 1A\\$x=6.0\times%s=%s$ m \quad 1A' % (sf(Tt), sf(Tt), sf(6.0 * Tt)), '1A+1A')],
   **tfigs([('$t$ / s', ['%.2f' % t for t in ts]), ('$x$ / m', ['%.2f' % x for x in xs_]), ('$y$ / m', ['%.2f' % y for y in ys_])],
           [('$t$ / s', ['%.2f' % t for t in ts]), ('$x$ / m', ['%.2f' % x for x in xs_]), ('$y$ / m', ['%.2f' % y for y in ys_])], hw=1.6))

# MS12 中：電單車飛越斜台
u, th = 25.0, 20
ux, uy = comps(u, th)
t = 2 * uy / G
R = ux * t
sq(2, r'在特技表演中，一部電單車以 25 %s 的速率離開斜台，方向與水平成 $20^\circ$，飛越兩個斜台之間的空隙後，落在與起飛點同一高度的另一斜台上。視電單車為質點，%s' % (U, NA),
   r'In a stunt show, a motorcycle leaves a ramp at 25 %s at $20^\circ$ to the horizontal, flies across the gap between two ramps and lands on the other ramp at the same height as the take-off point. Treat the motorcycle as a particle and neglect air resistance.' % U,
   [P(2, 3, r'求電單車在空中的時間。', r'Find the time the motorcycle is in the air.',
      r'$t=\dfrac{2(25\sin20^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t), r'$t=\dfrac{2(25\sin20^\circ)}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(2, 3, r'求兩個斜台之間空隙的最大闊度。', r'Find the maximum width of the gap between the ramps.',
      r'$R=(25\cos20^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(R)), r'$R=(25\cos20^\circ)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(R)), '1M+1A'),
    P(1, 2, r'解釋為何電單車到達另一斜台時的速率等於 25 %s。' % U, r'Explain why the speed of the motorcycle on reaching the other ramp equals 25 %s.' % U,
      r'起飛點與落點同高，勢能相同；空中只有重力作功，由能量守恆動能相同，所以速率相同 \quad 1',
      r'The take-off and landing points are at the same height, so the PE is the same; only gravity does work, so by conservation of energy the KE and hence the speed are the same \quad 1', '1')],
   **figs(scene, u, th, h0=1.5, ye=1.5, launcher='ramp', objs=[('ramp2', R, 5.0, 1.5)], ulab='25 ' + U, thlab=deg(20), H=2.4, W=7.5))

# MS13 中：界外球擲入
h0, u, th = 2.0, 12.0, 35
ux, uy = comps(u, th)
t = t_down(uy, -h0)
sq(2, r'一名足球員擲界外球，球在離地 2.0 m 的高度離手，速度為 12 %s，方向在水平之上 $35^\circ$，最後落在水平地面上。%s' % (U, NA),
   r'A footballer takes a throw-in. The ball leaves his hands 2.0 m above the ground at 12 %s at $35^\circ$ above the horizontal and finally lands on the level ground. %s' % (U, NAe),
   [P(3, 4, r'求球在空中的時間。', r'Find the time the ball is in the air.',
      r'取向上為正：$-2.0=(12\sin35^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$4.905t^2-%st-2.0=0$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(uy), sf(t)),
      r'Taking upward as positive: $-2.0=(12\sin35^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$4.905t^2-%st-2.0=0$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(uy), sf(t)), '1M+1M+1A'),
    P(1, 2, r'求球落地點與離手點正下方的距離。', r'Find the distance from the point directly below the release point to the landing point.',
      r'$x=(12\cos35^\circ)(%s)=%s$ m \quad 1A' % (sf(t), sf(ux * t)), r'$x=(12\cos35^\circ)(%s)=%s$ m \quad 1A' % (sf(t), sf(ux * t)), '1A'),
    P(1, 2, r'若球員以相同速度但在較低的高度擲出，預測射程會怎樣改變。', r'Predict how the range changes if the ball is thrown with the same velocity but from a lower height.',
      r'射程減少（下落距離較短，在空中的時間較短） \quad 1', r'The range decreases (shorter fall, so less time in the air) \quad 1', '1')],
   **figs(scene, u, th, h0=h0, ulab='12 ' + U, thlab=deg(35), dims=[('dv', 0, 0, h0, '2.0 m', 'left')], H=2.4))

# MS14 中：熱氣球沙包
h, vu, vh = 30.0, 2.5, 3.5
v0 = math.hypot(vh, vu)
a0 = math.degrees(math.atan(vu / vh))
t = t_down(vu, -h)
sq(2, r'一個熱氣球在離地 30 m 處以 2.5 %s 鉛垂上升，同時被風吹動以 3.5 %s 水平移動。氣球上的人在這時放下一個沙包。%s' % (U, U, NA),
   r'A hot-air balloon 30 m above the ground is rising vertically at 2.5 %s while drifting horizontally at 3.5 %s. A person in the balloon releases a sandbag at this moment. %s' % (U, U, NAe),
   [P(2, 3, r'求沙包剛被放下時相對地面的速率及方向。', r'Find the speed and direction of the sandbag relative to the ground just after release.',
      r'$v=\sqrt{3.5^2+2.5^2}=%s$ %s \quad 1A\\在水平之上 $\tan^{-1}\dfrac{2.5}{3.5}=%s^\circ$ \quad 1A' % (sf(v0), U, sf(a0)),
      r'$v=\sqrt{3.5^2+2.5^2}=%s$ %s \quad 1A\\at $\tan^{-1}\dfrac{2.5}{3.5}=%s^\circ$ above the horizontal \quad 1A' % (sf(v0), U, sf(a0)), '1A+1A'),
    P(2, 4, r'求沙包到達地面所需的時間。', r'Find the time for the sandbag to reach the ground.',
      r'$-30=2.5t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), r'$-30=2.5t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(1, 2, r'求沙包落地點與放下時氣球正下方的點的距離。', r'Find the distance between the landing point and the point directly below the balloon at release.',
      r'$x=3.5\times%s=%s$ m \quad 1A' % (sf(t), sf(vh * t)), r'$x=3.5\times%s=%s$ m \quad 1A' % (sf(t), sf(vh * t)), '1A')])

# MS15 中：量度發射器速率的實驗
h, R = 0.80, 1.60
t = math.sqrt(2 * h / G)
u = R / t
sq(2, r'一名學生想量度一部玩具發射器射出小球的速率。他把發射器水平地放在高 0.80 m 的實驗桌邊緣，向前射出小球。%s' % NA,
   r'A student wants to measure the speed at which a toy launcher fires a small ball. He places the launcher horizontally at the edge of a laboratory bench 0.80 m high and fires the ball forwards. %s' % NAe,
   [P(3, 5, r'描述他應如何進行實驗，以求出小球的射出速率。', r'Describe how he should carry out the experiment to find the launch speed of the ball.',
      r'用米尺量度桌面（發射點）離地的高度 $h$ \quad 1\\在地上鋪白紙及複寫紙記下落點，量度落點與發射點正下方（用鉛垂線定出）的水平距離 $R$，重複數次取平均 \quad 1\\由 $h=\frac{1}{2}gt^2$ 求 $t$，再由 $u=R/t$ 求速率 \quad 1',
      r'Measure the height $h$ of the launch point above the floor with a metre rule \quad 1\\Mark the landing point with carbon paper on white paper; measure the horizontal distance $R$ from the point directly below the launcher (found with a plumb line); repeat and average \quad 1\\Find $t$ from $h=\frac{1}{2}gt^2$ and then $u=R/t$ \quad 1', '1+1+1'),
    P(2, 3, r'若量得落點與發射點正下方相距 1.60 m，求小球的射出速率。', r'If the landing point is 1.60 m from the point directly below the launcher, find the launch speed.',
      r'$0.80=\frac{1}{2}(9.81)t^2$，$t=%s$ s \quad 1M\\$u=\dfrac{1.60}{%s}=%s$ %s \quad 1A' % (sf(t), sf(t), sf(u), U),
      r'$0.80=\frac{1}{2}(9.81)t^2$, $t=%s$ s \quad 1M\\$u=\dfrac{1.60}{%s}=%s$ %s \quad 1A' % (sf(t), sf(t), sf(u), U), '1M+1A'),
    P(1, 2, r'他把發射器放在地面上，以相同速率、與水平成 $45^\circ$ 的方向射出小球。預測小球的射程。', r'He places the launcher on the floor and fires the ball at the same speed at $45^\circ$ to the horizontal. Predict the range.',
      r'$R=\dfrac{u^2}{g}=\dfrac{(%s)^2}{9.81}=%s$ m \quad 1A' % (sf(u), sf(u * u / G)),
      r'$R=\dfrac{u^2}{g}=\dfrac{(%s)^2}{9.81}=%s$ m \quad 1A' % (sf(u), sf(u * u / G)), '1A')],
   **figs(scene, u, 0.0001, h0=h, launcher='block', blab=('實驗桌', 'bench'), dims=[('dh', 0, R, '$R$'), ('dv', 0, 0, h, '0.80 m', 'right')], H=1.8, W=4.5, gl=1.5))

# MS16 中：露台斜向下擲水球
h, u, th = 15.0, 8.0, -30
ux, uy = comps(u, th)
t = t_down(uy, -h)
v = math.sqrt(u * u + 2 * G * h)
sq(2, r'在水球遊戲中，一名學生站在離地 15 m 的露台上，把水球以 8.0 %s 擲出，方向在水平之下 $30^\circ$，水球落在水平地面上。%s' % (U, NA),
   r'In a water-balloon game, a student on a balcony 15 m above the ground throws a water balloon at 8.0 %s at $30^\circ$ below the horizontal. The balloon lands on the level ground. %s' % (U, NAe),
   [P(1, 2, r'求水球初速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the initial velocity.',
      r'$u_x=%s$ %s，$u_y=%s$ %s（向下） \quad 1A' % (sf(ux), U, sf(-uy), U), r'$u_x=%s$ %s, $u_y=%s$ %s (downwards) \quad 1A' % (sf(ux), U, sf(-uy), U), '1A'),
    P(2, 4, r'求水球在空中的時間。', r'Find the time the balloon is in the air.',
      r'取向下為正：$15=4.0t+\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), r'Taking downward as positive: $15=4.0t+\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(2, 3, r'利用能量守恆，求水球到達地面時的速率。', r'Using conservation of energy, find the speed of the balloon when it reaches the ground.',
      r'$\frac{1}{2}v^2=\frac{1}{2}(8.0)^2+(9.81)(15)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), U), r'$\frac{1}{2}v^2=\frac{1}{2}(8.0)^2+(9.81)(15)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), U), '1M+1A')],
   **figs(scene, u, th, h0=h, launcher='block', blab=('大廈', 'building'), ulab='8.0 ' + U, thlab=deg(30), dims=[('dv', 'L', 0, h, '15 m', 'left')], H=3.0, gl=1.6))

# MS17 難：罰球越過人牆
u, th, dw, hw, dg, bar = 22.0, 18, 9.15, 1.8, 20.0, 2.44
ux, uy = comps(u, th)
tw, tg = dw / ux, dg / ux
yw, yg = yat(uy, tw), yat(uy, tg)
assert yw > hw and yg < bar and yg > 0
sq(3, r'一名足球員在龍門前 20 m 處射罰球，球從地面射出，速度為 22 %s，方向與水平成 $18^\circ$。人牆位於球前 9.15 m，高 1.8 m；龍門橫楣離地 2.44 m。%s' % (U, NA),
   r'A footballer takes a free kick 20 m in front of the goal. The ball is kicked from the ground at 22 %s at $18^\circ$ to the horizontal. A defensive wall 1.8 m high stands 9.15 m from the ball, and the crossbar is 2.44 m above the ground. %s' % (U, NAe),
   [P(2, 3, r'球能否越過人牆？以計算支持你的答案。', r'Does the ball pass over the wall? Support your answer with a calculation.',
      r'$t=\dfrac{9.15}{22\cos18^\circ}=%s$ s \quad 1M\\$y=(22\sin18^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2=%s$ m $>1.8$ m，能越過 \quad 1A' % (sf(tw), sf(tw), sf(tw), sf(yw)),
      r'$t=\dfrac{9.15}{22\cos18^\circ}=%s$ s \quad 1M\\$y=(22\sin18^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2=%s$ m $>1.8$ m, so it passes over \quad 1A' % (sf(tw), sf(tw), sf(tw), sf(yw)), '1M+1A'),
    P(2, 3, r'求球到達龍門線時離地的高度。', r'Find the height of the ball when it reaches the goal line.',
      r'$t=\dfrac{20}{22\cos18^\circ}=%s$ s \quad 1M\\$y=%s$ m \quad 1A' % (sf(tg), sf(yg)),
      r'$t=\dfrac{20}{22\cos18^\circ}=%s$ s \quad 1M\\$y=%s$ m \quad 1A' % (sf(tg), sf(yg)), '1M+1A'),
    P(1, 2, r'球會否射入龍門？（假設守門員未能觸及球。）', r'Does the ball go into the goal? (Assume the goalkeeper does not touch it.)',
      r'會，$0<%s$ m $<2.44$ m，球在橫楣之下進入龍門 \quad 1' % sf(yg), r'Yes, $0<%s$ m $<2.44$ m, so it passes under the crossbar into the goal \quad 1' % sf(yg), '1')],
   **figs(scene, u, th, xe=dg, objs=[('wall', dw, hw, ('人牆', 'wall')), ('post', dg, bar, ('橫楣', 'crossbar'))], ulab='22 ' + U, thlab=deg(18), dims=[('dh', 0, dw, '9.15 m'), ('dh', 0, dg, '20 m')], H=1.6, xmax_extra=1.5))

# MS18 難：射向窗口
u, th, d, win = 25.0, 45, 20.0, 10.0
ux, uy = comps(u, th)
t = d / ux
y = yat(uy, t)
vy = uy - G * t
sq(3, r'一名消防員在地面上用水喉射向一幢大廈，水以 25 %s 射出，方向與水平成 $45^\circ$。噴嘴與大廈外牆的水平距離為 20 m（噴嘴高度可略去不計），外牆上有一個離地 10 m 的窗口。視水為一連串質點，%s' % (U, NA),
   r'A firefighter on the ground sprays water at a building at 25 %s at $45^\circ$ to the horizontal. The nozzle is 20 m horizontally from the wall (the nozzle height can be neglected), and there is a window 10 m above the ground. Treat the water as particles and neglect air resistance.' % U,
   [P(1, 2, r'求水由噴嘴到達外牆的時間。', r'Find the time for the water to reach the wall.',
      r'$t=\dfrac{20}{25\cos45^\circ}=%s$ s \quad 1A' % sf(t), r'$t=\dfrac{20}{25\cos45^\circ}=%s$ s \quad 1A' % sf(t), '1A'),
    P(2, 3, r'求水射中外牆的位置離地多高。這位置在窗口之上還是之下？', r'Find the height at which the water hits the wall. Is this above or below the window?',
      r'$y=(25\sin45^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$=%s$ m，在窗口之上 \quad 1A' % (sf(t), sf(t), sf(y)),
      r'$y=(25\sin45^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$=%s$ m, above the window \quad 1A' % (sf(t), sf(t), sf(y)), '1M+1A'),
    P(2, 3, r'水射中外牆時正在上升還是下降？以計算支持你的答案。', r'Is the water rising or falling when it hits the wall? Support your answer with a calculation.',
      r'$v_y=25\sin45^\circ-(9.81)(%s)=%s$ %s \quad 1M\\$v_y>0$，正在上升 \quad 1A' % (sf(t), sf(vy), U),
      r'$v_y=25\sin45^\circ-(9.81)(%s)=%s$ %s \quad 1M\\$v_y>0$, so it is rising \quad 1A' % (sf(t), sf(vy), U), '1M+1A'),
    P(1, 2, r'消防員以相同的水速和方向，退後至離外牆較遠的位置。說明水到達外牆所需的時間會怎樣改變。', r'The firefighter moves further back from the wall, keeping the same water speed and direction. State how the time for the water to reach the wall changes.',
      r'時間增加（水平分速度不變而水平距離增加） \quad 1', r'The time increases (same horizontal velocity, larger horizontal distance) \quad 1', '1')],
   **figs(scene, u, th, xe=d, launcher='hose', objs=[('bldg', d, d + 3.5, 18.0, ('大廈', 'building')), ('win', d, win, None)], ulab='25 ' + U, thlab=deg(45), dims=[('dh', 0, d, '20 m')], H=3.2))

# MS19 難：投籃所需速率
x, dy, th = 4.6, 1.0, 45
u = math.sqrt(G * x * x / (x - dy))     # cos^2 45 = 1/2
t = x / (u * math.cos(rad(th)))
vy = u * math.sin(rad(th)) - G * t
sq(3, r'一名學生以與水平成 $45^\circ$ 的方向投籃。籃框比離手點高 1.0 m，與離手點的水平距離為 4.6 m。%s' % NA,
   r'A student shoots a basketball at $45^\circ$ to the horizontal. The hoop is 1.0 m above the release point and 4.6 m horizontally from it. %s' % NAe,
   [P(2, 3, r'設籃球離手時的速率為 $u$，經過時間 $t$ 到達籃框。寫出水平和垂直方向的方程。', r'Let $u$ be the release speed and $t$ the time to reach the hoop. Write down the equations for the horizontal and vertical motions.',
      r'$4.6=(u\cos45^\circ)t$ \quad 1\\$1.0=(u\sin45^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1',
      r'$4.6=(u\cos45^\circ)t$ \quad 1\\$1.0=(u\sin45^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1', '1+1'),
    P(2, 4, r'由此求籃球離手時的速率 $u$。', r'Hence find the release speed $u$.',
      r'$u\cos45^\circ=u\sin45^\circ$，所以 $1.0=4.6-\frac{1}{2}(9.81)t^2$，$t=%s$ s \quad 1M\\$u=\dfrac{4.6}{%s\cos45^\circ}=%s$ %s \quad 1A' % (sf(t), sf(t), sf(u), U),
      r'Since $u\cos45^\circ=u\sin45^\circ$, $1.0=4.6-\frac{1}{2}(9.81)t^2$, $t=%s$ s \quad 1M\\$u=\dfrac{4.6}{%s\cos45^\circ}=%s$ %s \quad 1A' % (sf(t), sf(t), sf(u), U), '1M+1A'),
    P(2, 3, r'籃球到達籃框時正在上升還是下降？以計算支持你的答案。', r'Is the ball rising or falling when it reaches the hoop? Support your answer with a calculation.',
      r'$v_y=%s\sin45^\circ-(9.81)(%s)=%s$ %s \quad 1M\\$v_y<0$，正在下降 \quad 1A' % (sf(u), sf(t), sf(vy), U),
      r'$v_y=%s\sin45^\circ-(9.81)(%s)=%s$ %s \quad 1M\\$v_y<0$, so it is falling \quad 1A' % (sf(u), sf(t), sf(vy), U), '1M+1A')],
   **figs(scene, u, th, h0=2.0, xe=x, objs=[('hoop', x, 3.0, None)], thlab=deg(45), dims=[('dh', 0, x, '4.6 m'), ('dv', x, 2.0, 3.0, '1.0 m', 'left')], H=2.8, xmax_extra=0.8))

# MS20 難：踢球的力與動量改變
m, u, th, dt = 0.45, 22.0, 30, 0.012
ux, uy = comps(u, th)
F = m * u / dt
t = 2 * uy / G
dp = 2 * m * uy
sq(3, r'一個質量 0.45 kg、靜止在水平草地上的足球被踢出，球鞋與足球的接觸時間為 0.012 s，足球離地時的速度為 22 %s，方向與水平成 $30^\circ$。足球其後落回同一水平草地。%s' % (U, NA),
   r'A football of mass 0.45 kg at rest on level grass is kicked. The boot is in contact with the ball for 0.012 s, and the ball leaves the ground at 22 %s at $30^\circ$ to the horizontal. The ball later lands on the same level grass. %s' % (U, NAe),
   [P(2, 3, r'求球鞋對足球的平均作用力（忽略踢球期間的重力）。', r'Find the average force exerted by the boot on the ball (ignore gravity during the kick).',
      r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{(0.45)(22)}{0.012}$ \quad 1M\\$=%s$ N，與水平成 $30^\circ$ \quad 1A' % sf(F),
      r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{(0.45)(22)}{0.012}$ \quad 1M\\$=%s$ N at $30^\circ$ to the horizontal \quad 1A' % sf(F), '1M+1A'),
    P(2, 3, r'求足球的射程。', r'Find the range of the ball.',
      r'$t=\dfrac{2(22\sin30^\circ)}{9.81}=%s$ s \quad 1M\\$R=(22\cos30^\circ)(%s)=%s$ m \quad 1A' % (sf(t), sf(t), sf(ux * t)),
      r'$t=\dfrac{2(22\sin30^\circ)}{9.81}=%s$ s \quad 1M\\$R=(22\cos30^\circ)(%s)=%s$ m \quad 1A' % (sf(t), sf(t), sf(ux * t)), '1M+1A'),
    P(2, 3, r'求足球由離地後一刻至落地前一刻的動量改變。', r'Find the change in momentum of the ball from just after leaving the ground to just before landing.',
      r'水平分量不變，垂直分量由 $+11$ 變為 $-11$ %s \quad 1M\\$\Delta p=0.45(-11-11)$，即 %s %s 鉛垂向下 \quad 1A' % (U, sf(dp, 2), PU),
      r'The horizontal component is unchanged; the vertical component changes from $+11$ to $-11$ %s \quad 1M\\$\Delta p=0.45(-11-11)$, i.e. %s %s vertically downwards \quad 1A' % (U, sf(dp, 2), PU), '1M+1A')])


# =====================================================================
# 拋體綜合應用：S（13）
# =====================================================================
T = 'mixed'

s(1, 2, 2, r'一名消防員從地面射水，水離開噴嘴時速度的水平分量為 8.0 %s，垂直分量為 12 %s（向上）。視水為一連串質點，%s求水到達最高點所需的時間。' % (U, U, NA),
  r'A firefighter sprays water from the ground. As the water leaves the nozzle, the horizontal component of its velocity is 8.0 %s and the vertical component is 12 %s upwards. Treat the water as particles and neglect air resistance. Find the time for the water to reach its highest point.' % (U, U),
  r'最高點 $v_y=0$：$0=12-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(12 / G),
  r'At the top $v_y=0$: $0=12-9.81t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(12 / G))

ux, uy = 13.0, 7.5
t = 2 * uy / G
s(1, 2, 2, r'一個足球從水平球場被踢出，初速度的水平分量為 13 %s，垂直分量為 7.5 %s（向上），足球落回同一水平球場。%s求足球的射程。' % (U, U, NA),
  r'A football is kicked from a level pitch. The horizontal component of its initial velocity is 13 %s and the vertical component is 7.5 %s upwards. It lands on the same level pitch. %s Find the range.' % (U, U, NAe),
  r'$t=\dfrac{2(7.5)}{9.81}=%s$ s \quad 1M\\$R=13\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(ux * t)),
  r'$t=\dfrac{2(7.5)}{9.81}=%s$ s \quad 1M\\$R=13\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(ux * t)))

v, h = 6.0, 1.0
t = math.sqrt(2 * h / G)
s(1, 2, 3, r'一名單車手以 6.0 %s 的恆定速度在水平路面上行駛，在離地 1.0 m 處放手讓一個水樽落下。%s求水樽由放手至落地期間所移動的水平距離。' % (U, NA),
  r'A cyclist rides at a constant velocity of 6.0 %s on a level road and lets go of a water bottle 1.0 m above the ground. %s Find the horizontal distance moved by the bottle from release to landing.' % (U, NAe),
  r'$1.0=\frac{1}{2}(9.81)t^2$，$t=%s$ s \quad 1M\\$x=6.0\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(v * t)),
  r'$1.0=\frac{1}{2}(9.81)t^2$, $t=%s$ s \quad 1M\\$x=6.0\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(v * t)))

u, h = 10.0, 18.0
v = math.sqrt(u * u + 2 * G * h)
s(1, 2, 2, r'一名遊客在 18 m 高的海邊崖頂，以 10 %s 的速率向海面斜向上拋出一塊小石。%s利用能量守恆，求小石到達海面時的速率。' % (U, NA),
  r'A tourist on a seaside cliff 18 m high throws a pebble upwards at an angle towards the sea at 10 %s. %s Using conservation of energy, find the speed of the pebble when it reaches the sea.' % (U, NAe),
  r'$\frac{1}{2}v^2=\frac{1}{2}(10)^2+(9.81)(18)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), U),
  r'$\frac{1}{2}v^2=\frac{1}{2}(10)^2+(9.81)(18)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), U))

h0, u, th = 2.1, 12.5, 42
uy = u * math.sin(rad(th))
Hh = uy ** 2 / (2 * G)
s(2, 2, 3, r'一名鉛球運動員在離地 2.1 m 的高度把鉛球推出，速度為 12.5 %s，方向與水平成 $42^\circ$。%s求鉛球最高點離地的高度。' % (U, NA),
  r'A shot-putter releases the shot 2.1 m above the ground at 12.5 %s at $42^\circ$ to the horizontal. %s Find the height of the highest point of the shot above the ground.' % (U, NAe),
  r'$\dfrac{(12.5\sin42^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\高度 $=2.1+%s=%s$ m \quad 1A' % (sf(Hh), sf(Hh), sf(h0 + Hh)),
  r'$\dfrac{(12.5\sin42^\circ)^2}{2(9.81)}=%s$ m \quad 1M\\Height $=2.1+%s=%s$ m \quad 1A' % (sf(Hh), sf(Hh), sf(h0 + Hh)))

h, u, th = 8.0, 10.0, 30
uy = u * math.sin(rad(th))
t = t_down(uy, -h)
s(2, 3, 4, r'一名學生在離地 8.0 m 的露台上把一個網球拋出，速度為 10 %s，方向在水平之上 $30^\circ$，網球落在下面的水平地面上。%s求網球在空中的時間。' % (U, NA),
  r'A student on a balcony 8.0 m above the ground throws a tennis ball at 10 %s at $30^\circ$ above the horizontal. The ball lands on the level ground below. %s Find the time the ball is in the air.' % (U, NAe),
  r'取向上為正：$-8.0=(10\sin30^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$4.905t^2-5.0t-8.0=0$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t),
  r'Taking upward as positive: $-8.0=(10\sin30^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$4.905t^2-5.0t-8.0=0$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t))

v, dh = 10.0, 6.0
u = math.sqrt(v * v + 2 * G * dh)
s(2, 3, 3, r'一名消防員在地面用水喉射水，水射進一個比噴嘴高 6.0 m 的窗口，到達窗口時的速率為 10 %s。視水為一連串質點，%s求水離開噴嘴時的速率，並說明這答案是否與射出方向有關。' % (U, NA),
  r'A firefighter on the ground sprays water into a window 6.0 m above the nozzle. The water reaches the window at a speed of 10 %s. Treat the water as particles and neglect air resistance. Find the speed of the water leaving the nozzle, and state whether this depends on the direction of the jet.' % U,
  r'$\frac{1}{2}u^2=\frac{1}{2}(10)^2+(9.81)(6.0)$ \quad 1M\\$u=%s$ %s \quad 1A\\與射出方向無關（只要水能到達窗口） \quad 1' % (sf(u), U),
  r'$\frac{1}{2}u^2=\frac{1}{2}(10)^2+(9.81)(6.0)$ \quad 1M\\$u=%s$ %s \quad 1A\\It does not depend on the direction (as long as the water reaches the window) \quad 1' % (sf(u), U))

u, th, hp = 25.0, 40, 5.0
uy = u * math.sin(rad(th))
t = t_down(uy, hp)
s(2, 3, 4, r'一個高爾夫球從水平地面被擊出，速度為 25 %s，方向與水平成 $40^\circ$，在下降途中落在一個高 5.0 m 的平台上。%s求球在空中的時間。' % (U, NA),
  r'A golf ball is hit from level ground at 25 %s at $40^\circ$ to the horizontal and, on its way down, lands on a platform 5.0 m high. %s Find the time the ball is in the air.' % (U, NAe),
  r'$5.0=(25\sin40^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$4.905t^2-%st+5.0=0$ \quad 1M\\下降時取較大根，$t=%s$ s \quad 1A' % (sf(uy), sf(t)),
  r'$5.0=(25\sin40^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\$4.905t^2-%st+5.0=0$ \quad 1M\\Taking the larger root (on the way down), $t=%s$ s \quad 1A' % (sf(uy), sf(t)))

vw, vu = 0.75, 3.0
t = 2 * vu / G
s(2, 2, 3, r'一名學生站在以 0.75 %s 移動的水平自動行人道上，把一枚硬幣相對自己以 3.0 %s 鉛垂向上拋出，並在同一高度接回。%s求這段時間內硬幣相對地面的水平位移。' % (U, U, NA),
  r'A student standing on a horizontal moving walkway travelling at 0.75 %s tosses a coin vertically upwards at 3.0 %s relative to himself and catches it at the same height. %s Find the horizontal displacement of the coin relative to the ground during this time.' % (U, U, NAe),
  r'$t=\dfrac{2(3.0)}{9.81}=%s$ s \quad 1M\\$x=0.75\times%s=%s$ m，沿行人道移動方向 \quad 1A' % (sf(t), sf(t), sf(vw * t)),
  r'$t=\dfrac{2(3.0)}{9.81}=%s$ s \quad 1M\\$x=0.75\times%s=%s$ m in the direction of the walkway \quad 1A' % (sf(t), sf(t), sf(vw * t)))

u, th, d, bar = 20.0, 45, 35.0, 3.0
ux, uy = comps(u, th)
t = d / ux
y = yat(uy, t)
s(2, 3, 3, r'一名欖球員在龍門柱前 35 m 處把欖球從地面踢出，速度為 20 %s，方向與水平成 $45^\circ$。橫楣離地 3.0 m。%s求欖球到達龍門柱時比橫楣高出多少。' % (U, NA),
  r'A rugby player kicks the ball from the ground 35 m in front of the goal posts at 20 %s at $45^\circ$ to the horizontal. The crossbar is 3.0 m above the ground. %s Find how far above the crossbar the ball is when it reaches the posts.' % (U, NAe),
  r'$t=\dfrac{35}{20\cos45^\circ}=%s$ s \quad 1M\\$y=(20\sin45^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1M\\高出 $%s-3.0=%s$ m \quad 1A' % (sf(t), sf(t), sf(t), sf(y), sf(y), sf(y - bar)),
  r'$t=\dfrac{35}{20\cos45^\circ}=%s$ s \quad 1M\\$y=(20\sin45^\circ)(%s)-\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1M\\Height above the bar $=%s-3.0=%s$ m \quad 1A' % (sf(t), sf(t), sf(t), sf(y), sf(y), sf(y - bar)))

u, th, hh = 14.0, 45, 4.0
ux, uy = comps(u, th)
t = t_down(uy, hh)
s(2, 3, 4, r'一名學生在水平沙灘上把一個膠球拋出，速度為 14 %s，方向與水平成 $45^\circ$。視球為質點，%s求球在下降途中離地 4.0 m 時與拋出點的水平距離。' % (U, NA),
  r'A student on a level beach throws a rubber ball at 14 %s at $45^\circ$ to the horizontal. Treat the ball as a particle and neglect air resistance. Find the horizontal distance of the ball from the throwing point when it is 4.0 m above the ground on its way down.' % U,
  r'$4.0=(14\sin45^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\取較大根 $t=%s$ s \quad 1A\\$x=(14\cos45^\circ)(%s)=%s$ m \quad 1A' % (sf(t), sf(t), sf(ux * t)),
  r'$4.0=(14\sin45^\circ)t-\frac{1}{2}(9.81)t^2$ \quad 1M\\Larger root $t=%s$ s \quad 1A\\$x=(14\cos45^\circ)(%s)=%s$ m \quad 1A' % (sf(t), sf(t), sf(ux * t)))

h, u, th = 200.0, 60.0, 10
ux, uy = comps(u, th)
t = t_down(uy, -h)
s(3, 3, 4, r'一架救援飛機以 60 %s 的速率、與水平成 $10^\circ$ 的方向爬升，在離地 200 m 時投下一個物資包。%s求物資包落地所需的時間，以及落地點與投下點正下方的水平距離。' % (U, NA),
  r'A rescue aircraft is climbing at 60 %s at $10^\circ$ to the horizontal. When it is 200 m above the ground it releases a supply package. %s Find the time for the package to reach the ground and the horizontal distance of the landing point from the point directly below the release point.' % (U, NAe),
  r'物資包初速與飛機相同：$u_y=60\sin10^\circ=%s$ %s（向上） \quad 1M\\$-200=%st-\frac{1}{2}(9.81)t^2$，$t=%s$ s \quad 1A\\$x=(60\cos10^\circ)(%s)=%s$ m \quad 1A' % (sf(uy), U, sf(uy), sf(t), sf(t), sf(ux * t)),
  r'The package has the aircraft’s velocity: $u_y=60\sin10^\circ=%s$ %s upwards \quad 1M\\$-200=%st-\frac{1}{2}(9.81)t^2$, $t=%s$ s \quad 1A\\$x=(60\cos10^\circ)(%s)=%s$ m \quad 1A' % (sf(uy), U, sf(uy), sf(t), sf(t), sf(ux * t)))

dy, x = 1.0, 3.5
uy = math.sqrt(2 * G * dy)
t = uy / G
ux = x / t
s(3, 3, 4, r'一名學生投籃，籃球在路徑的最高點剛好進入籃框。籃框比離手點高 1.0 m，與離手點的水平距離為 3.5 m。%s求籃球離手時的速率及方向。' % NA,
  r'A student shoots a basketball, which enters the hoop exactly at the highest point of its path. The hoop is 1.0 m above the release point and 3.5 m horizontally from it. %s Find the speed and direction of the ball at release.' % NAe,
  r'$u_y=\sqrt{2(9.81)(1.0)}=%s$ %s，$t=\dfrac{u_y}{g}=%s$ s \quad 1M\\$u_x=\dfrac{3.5}{%s}=%s$ %s \quad 1M\\$u=%s$ %s，與水平成 $%s^\circ$ \quad 1A' % (sf(uy), U, sf(t), sf(t), sf(ux), U, sf(math.hypot(ux, uy)), U, sf(math.degrees(math.atan(uy / ux)))),
  r'$u_y=\sqrt{2(9.81)(1.0)}=%s$ %s, $t=\dfrac{u_y}{g}=%s$ s \quad 1M\\$u_x=\dfrac{3.5}{%s}=%s$ %s \quad 1M\\$u=%s$ %s at $%s^\circ$ to the horizontal \quad 1A' % (sf(uy), U, sf(t), sf(t), sf(ux), U, sf(math.hypot(ux, uy)), U, sf(math.degrees(math.atan(uy / ux)))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('mixed', 'MC'): 33, ('angled', 'MC'): 17, ('mixed', 'SQ'): 20, ('angled', 'SQ'): 10,
                           ('mixed', 'S'): 13, ('angled', 'S'): 7}), cnt
    assert len(Q) == 100
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('why_zh', 'why_en'):
            if k in q:
                assert '@' not in q[k]
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert min(a.values()) >= 10, a
    return d, a


_RES = _selfcheck()

if __name__ == '__main__':
    print(_RES)
