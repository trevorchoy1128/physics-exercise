# B2 新題（批次 B2-b2）：勻加速運動方程（選公式、多步 uvast、減速、求時間的二次方程）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'suvat': {'zh': '勻加速運動方程', 'en': 'Equations of uniformly accelerated motion'}}
T = 'suvat'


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
    s = '%.*f' % (max(d, 0), v)
    return s


def roots(a, b, c):
    """a t^2 + b t + c = 0 的實根（由小至大）。"""
    D = b * b - 4 * a * c
    r = sorted([(-b - math.sqrt(D)) / (2 * a), (-b + math.sqrt(D)) / (2 * a)])
    return r


U1 = r' m s$^{-1}$'
U2 = r' m s$^{-2}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.4mm]}'


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.3) (%.3f,%.3f) -- ++(0,0.3);' % (x1, y - 0.15, x2, y - 0.15))


def car(x, kind='car'):
    """車輛（向右），車輪接觸 y=0。x 為車中心。"""
    if kind == 'car':
        return (r'\draw[thick,fill=gray!15] (%.3f,0.18) rectangle (%.3f,0.55);' % (x - 0.6, x + 0.6) +
                r'\draw[thick,fill=gray!15] (%.3f,0.55) -- (%.3f,0.82) -- (%.3f,0.82) -- (%.3f,0.55);' % (x - 0.38, x - 0.22, x + 0.22, x + 0.42) +
                r'\draw[thick,fill=white] (%.3f,0.15) circle (0.15) (%.3f,0.15) circle (0.15);' % (x - 0.35, x + 0.35))
    if kind == 'bus':
        return (r'\draw[thick,fill=gray!15] (%.3f,0.18) rectangle (%.3f,0.95);' % (x - 0.85, x + 0.85) +
                r'\draw (%.3f,0.55) rectangle (%.3f,0.85) (%.3f,0.55) rectangle (%.3f,0.85) (%.3f,0.55) rectangle (%.3f,0.85);' % (x - 0.75, x - 0.3, x - 0.2, x + 0.25, x + 0.35, x + 0.75) +
                r'\draw[thick,fill=white] (%.3f,0.15) circle (0.15) (%.3f,0.15) circle (0.15);' % (x - 0.5, x + 0.5))
    if kind == 'train':
        return (r'\draw[thick,fill=gray!15] (%.3f,0.18) -- (%.3f,0.18) -- (%.3f,0.5) -- (%.3f,0.85) -- (%.3f,0.85) -- cycle;' % (x - 1.0, x + 0.75, x + 1.0, x + 0.75, x - 1.0) +
                r'\draw (%.3f,0.5) rectangle (%.3f,0.75) (%.3f,0.5) rectangle (%.3f,0.75);' % (x - 0.85, x - 0.45, x - 0.3, x + 0.1) +
                r'\draw[thick,fill=white] (%.3f,0.13) circle (0.13) (%.3f,0.13) circle (0.13) (%.3f,0.13) circle (0.13);' % (x - 0.7, x, x + 0.6))
    if kind == 'cart':
        return (r'\draw[thick,fill=gray!15] (%.3f,0.16) rectangle (%.3f,0.48);' % (x - 0.4, x + 0.4) +
                r'\draw[thick,fill=white] (%.3f,0.1) circle (0.1) (%.3f,0.1) circle (0.1);' % (x - 0.25, x + 0.25))
    raise ValueError(kind)


def hatch(x0, x1, y=0.0):
    out = ''
    x = x0 + 0.1
    while x < x1:
        out += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x - 0.18, y - 0.18)
        x += 0.3
    return out


def road(veh='car', vx=0.9, W=9.0, marks=(), dims=(), vlab=None, wall=None, dimy=-0.95, back=False, mh=1.45):
    """直路側視圖。marks: [(x, 名, 下方文字)]；dims: [(x1, x2, 文字)]；vlab：車頂箭咀的文字；wall：x 位置畫牆；back：箭咀向左。"""
    b = PIC + r'\draw[thick] (0,0) -- (%.2f,0);' % W
    b += hatch(0, W)
    for (x, nm, lab) in marks:
        b += r'\draw[dashed] (%.3f,-0.05) -- (%.3f,%.2f);' % (x, x, mh)
        if nm:
            b += r'\node[above,inner sep=2pt] at (%.3f,%.2f) {%s};' % (x, mh, nm)
        if lab:
            b += r'\node[below,inner sep=2pt,fill=white] at (%.3f,-0.2) {%s};' % (x, lab)
    if veh:
        b += car(vx, veh)
        if vlab is not None:
            y = 1.25 if veh in ('car', 'cart') else 1.35
            if veh == 'cart':
                y = 0.85
            if back:
                b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, vx + 0.3, y, vx - 0.7, y)
            else:
                b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, vx - 0.3, y, vx + 0.7, y)
            if vlab:
                b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (vx + (-0.2 if back else 0.2), y, vlab)
    if wall is not None:
        b += r'\draw[thick] (%.3f,0) -- (%.3f,1.4);' % (wall, wall)
        b += ''.join(r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (wall, y, wall + 0.22, y + 0.22) for y in [0.05 + 0.2 * i for i in range(7)])
    for (x1, x2, lab) in dims:
        b += dimh(x1, x2, dimy, lab)
    return b + END


def incline(L, ang=20, length=6.0, ulab=None, slen=None, mark=None, blockpos=0.0, alab=None):
    """斜面：底部在左。ulab：沿斜面向上的初速標示；slen：斜面長度標示；mark=(由底量起的距離, 名)。"""
    t = math.radians(ang)
    c, s_ = math.cos(t), math.sin(t)
    X, Y = length * c, length * s_
    b = PIC + r'\draw[thick] (-0.3,0) -- (%.3f,0);' % (X + 0.4)
    b += r'\fill[gray!10] (0,0) -- (%.3f,%.3f) -- (%.3f,0) -- cycle;' % (X, Y, X)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f) -- (%.3f,0);' % (X, Y, X)
    b += r'\draw (0.9,0) arc (0:%d:0.9); \node at (%.3f,%.3f) {$%d^\circ$};' % (ang, 1.25 * math.cos(t / 2), 1.25 * math.sin(t / 2), ang if alab is None else alab)
    d0 = 0.35 + blockpos
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%d] \draw[thick,fill=gray!30] (-0.35,0) rectangle (0.35,0.45); \end{scope}' % (d0 * c, d0 * s_, ang)
    if ulab:
        p1 = (d0 + 0.2, 0.8)
        p2 = (d0 + 1.4, 0.8)
        P = lambda d, h: (d * c - h * s_, d * s_ + h * c)
        a1, a2 = P(*p1), P(*p2)
        b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, a1[0], a1[1], a2[0], a2[1])
        m = P(d0 + 0.8, 1.15)
        b += r'\node[rotate=%d] at (%.3f,%.3f) {%s};' % (ang, m[0], m[1], ulab)
    if mark:
        d, nm = mark
        q = (d * c, d * s_)
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (q[0], q[1], q[0], q[1], nm)
    if slen:
        h = -0.45
        P = lambda d: (d * c - h * s_, d * s_ + h * c)
        a1, a2 = P(0), P(length)
        b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (a1[0], a1[1], a2[0], a2[1])
        m = P(length / 2)
        b += r'\node[rotate=%d,fill=gray!10,inner sep=1pt] at (%.3f,%.3f) {%s};' % (ang, m[0] + 0.0, m[1], slen)
    return b + END


def slope(L, ang=20, length=6.0, obj='block', at='bottom', ulab=None, slen=None, toplab=None, pts=(), alab=None):
    """斜面（底部在左）。obj：'block' 或 'ball'；at：物體在 'top' 或 'bottom'；ulab：沿斜面向上箭咀的文字；
    pts：[(由底量起的距離, 名)]；toplab：{'zh','en'} 物體旁文字。"""
    t = math.radians(ang)
    c, s_ = math.cos(t), math.sin(t)
    X, Y = length * c, length * s_
    Pp = lambda d, h: (d * c - h * s_, d * s_ + h * c)
    b = PIC + r'\draw[thick] (-0.3,0) -- (%.3f,0);' % (X + 0.4)
    b += r'\fill[gray!10] (0,0) -- (%.3f,%.3f) -- (%.3f,0) -- cycle;' % (X, Y, X)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f) -- (%.3f,0);' % (X, Y, X)
    b += r'\draw (0.9,0) arc (0:%d:0.9); \node at (%.3f,%.3f) {$%d^\circ$};' % (ang, 1.4 * math.cos(t / 2), 1.4 * math.sin(t / 2) - 0.05, ang if alab is None else alab)
    d0 = 0.45 if at == 'bottom' else length - 0.45
    if obj == 'ball':
        q = Pp(d0, 0.22)
        b += r'\draw[thick,fill=gray!35] (%.3f,%.3f) circle (0.22);' % q
    else:
        b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%d] \draw[thick,fill=gray!30] (-0.35,0) rectangle (0.35,0.45); \end{scope}' % (d0 * c, d0 * s_, ang)
    if toplab:
        b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (X + 0.1, Y + 0.15, toplab[L])
    if ulab:
        a1, a2 = Pp(d0 + 0.2, 0.8), Pp(d0 + 1.4, 0.8)
        b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, a1[0], a1[1], a2[0], a2[1])
        m = Pp(d0 + 0.8, 1.15)
        b += r'\node[rotate=%d] at (%.3f,%.3f) {%s};' % (ang, m[0], m[1], ulab)
    for d, nm in pts:
        q = Pp(d, 0)
        b += r'\fill (%.3f,%.3f) circle (1.6pt);' % q
        q2 = Pp(d, -0.35)
        b += r'\node at (%.3f,%.3f) {%s};' % (q2[0], q2[1], nm)
    if slen:
        h = 0.85
        for dd in (0, length):
            e1, e2 = Pp(dd, 0.1), Pp(dd, h + 0.15)
            b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (e1[0], e1[1], e2[0], e2[1])
        a1, a2 = Pp(0, h), Pp(length, h)
        b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (a1[0], a1[1], a2[0], a2[1])
        m = Pp(length / 2, h)
        b += r'\node[rotate=%d,fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (ang, m[0], m[1], slen)
    return b + END


def airtrack(L, gx=(3.0, 7.0), names=('X', 'Y'), dlab=None, gx0=1.0):
    t = {'zh': ('氣墊導軌', '滑車', '光閘'), 'en': ('air track', 'glider', 'light gate')}[L]
    b = PIC + r'\draw[thick,fill=gray!10] (0,0) rectangle (9.5,0.3);'
    b += r'\draw[thick] (0.3,0) -- (0.3,-0.6) (9.2,0) -- (9.2,-0.6);'
    b += r'\draw[thick,fill=gray!40] (%.3f,0.3) -- (%.3f,0.75) -- (%.3f,0.75) -- (%.3f,0.3);' % (gx0 - 0.5, gx0 - 0.4, gx0 + 0.4, gx0 + 0.5)
    b += r'\node[above,inner sep=2pt] at (%.3f,0.75) {%s};' % (gx0, t[1])
    b += r'\draw[thick,%s] (%.3f,1.35) -- (%.3f,1.35);' % (AR, gx0 - 0.4, gx0 + 0.6)
    for x, nm in zip(gx, names):
        b += r'\draw[thick] (%.3f,0.3) -- (%.3f,1.4) -- (%.3f,1.4) -- (%.3f,0.3);' % (x - 0.3, x - 0.3, x + 0.3, x + 0.3)
        b += r'\node[above,inner sep=2pt] at (%.3f,1.4) {%s %s};' % (x, t[2], nm)
    b += r'\node[below right,inner sep=2pt] at (0.5,-0.05) {%s};' % t[0]
    if dlab:
        b += r'\draw[gray] (%.3f,0.3) -- (%.3f,-0.95) (%.3f,0.3) -- (%.3f,-0.95);' % (gx[0], gx[0], gx[1], gx[1])
        b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,-0.8) -- (%.3f,-0.8) node[midway,below,inner sep=2pt] {%s};' % (gx[0], gx[1], dlab)
    return b + END


def table(rows, cw=1.35, hw=2.4, rh=0.62):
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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tfigs(rz, re_, **k):
    return {'fig_zh': table(rz, **k), 'fig_en': table(re_, **k)}


# ---------------- helper ----------------
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en, '_c': correct}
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


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def ms(x, n=2):
    return sf(x, n) + U1


def ms2(x, n=2):
    return sf(x, n) + U2


def m_(x, n=2):
    return sf(x, n) + ' m'


def s_(x, n=2):
    return sf(x, n) + ' s'


E1 = r'$v=u+at$'
E2 = r'$s=ut+\frac{1}{2}at^2$'
E3 = r'$v^2=u^2+2as$'
E4 = r'$s=\frac{1}{2}(u+v)t$'
Q = []

# =====================================================================
# MC（50 題）
# =====================================================================
# MC1 易：選公式（已知 s、t、v，求 u）
Q.append(mc(1,
    r'一部電動巴士沿直路以勻加速度行駛。已知它在某段時間 $t$ 內移動的距離 $s$ 及這段時間末的速度 $v$，但加速度未知。要一步求出這段時間開始時的速度 $u$，應選用以下哪條方程？',
    r'An electric bus moves along a straight road with uniform acceleration. The distance $s$ travelled in a time interval $t$ and the velocity $v$ at the end of the interval are known, but the acceleration is unknown. Which equation should be used to find the velocity $u$ at the start of the interval in one step?',
    E4, [E1, E2, E3], 'D',
    r'已知 $s$、$t$、$v$，求 $u$，而 $a$ 未知亦不需求。四條方程中只有 $s=\frac{1}{2}(u+v)t$ 不含 $a$，可一步求 $u$。A、B、C 都含 $a$，未知數有兩個，不能一步求得。',
    r'$s$, $t$ and $v$ are known and $u$ is to be found, with $a$ unknown. Of the four equations only $s=\frac{1}{2}(u+v)t$ does not contain $a$, so $u$ can be found in one step. A, B and C all contain $a$, giving two unknowns.'))

# MC2 易：由靜止加速求末速
a, t = 3.2, 4.5
v = a * t
Q.append(mc(1,
    r'一部電動汽車由靜止開始，以 3.2%s 的勻加速度沿直路行駛 4.5 s。汽車在這 4.5 s 末的速率是多少？' % U2,
    r'An electric car starts from rest and moves along a straight road with a uniform acceleration of 3.2%s for 4.5 s. What is the speed of the car at the end of the 4.5 s?' % U2,
    ms(v, 3), [ms(a * t / 2, 3), ms(0.5 * a * t * t, 3), ms(a / t, 2)], 'B',
    r'$v=u+at=0+(3.2)(4.5)=%s$%s。A：誤乘 $\frac{1}{2}$；C：算了距離 $\frac{1}{2}at^2$；D：把 $a$ 除以 $t$。' % (sf(v, 3), U1),
    r'$v=u+at=0+(3.2)(4.5)=%s$%s. A: an extra factor $\frac{1}{2}$; C: the distance $\frac{1}{2}at^2$ was calculated; D: $a$ divided by $t$.' % (sf(v, 3), U1)))
assert sf(v, 3) == '14.4'

# MC3 易：s = ½(u+v)t
u, v, t = 0.60, 1.80, 2.4
sx = 0.5 * (u + v) * t
Q.append(mc(1,
    r'一部玩具車沿直軌道以勻加速度運動，速率在 2.4 s 內由 0.60%s 增至 1.80%s。玩具車在這段時間內移動的距離是多少？' % (U1, U1),
    r'A toy car moves along a straight track with uniform acceleration. Its speed increases from 0.60%s to 1.80%s in 2.4 s. What distance does the toy car travel during this time?' % (U1, U1),
    m_(sx, 3), [m_(0.5 * (v - u) * t, 3), m_(v * t, 3), m_((u + v) * t, 3)], 'C',
    r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(0.60+1.80)(2.4)=%s$ m。A：用了 $(v-u)$；B：用末速率 $\times t$；D：漏了 $\frac{1}{2}$。' % sf(sx, 3),
    r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(0.60+1.80)(2.4)=%s$ m. A: $(v-u)$ used; B: final speed $\times t$; D: the $\frac{1}{2}$ omitted.' % sf(sx, 3)))

# MC4 易：減速的加速度符號
Q.append(mc(1,
    r'一部高爾夫球車以 6.0%s 沿直路行駛，煞車後以勻減速度在 3.0 s 內停下。取球車的運動方向為正，球車的加速度是多少？' % U1,
    r'A golf cart travels along a straight road at 6.0%s. After braking, it stops in 3.0 s with uniform deceleration. Taking the direction of motion as positive, what is the acceleration of the golf cart?' % U1,
    r'$-2.0$' + U2, [r'$+2.0$' + U2, r'$-0.50$' + U2, r'$+18$' + U2], 'A',
    r'$a=\dfrac{v-u}{t}=\dfrac{0-6.0}{3.0}=-2.0$%s，負號表示加速度與運動方向相反。B：漏了負號；C：把 $t$ 除以 $\Delta v$；D：把 $u$ 乘以 $t$。' % U2,
    r'$a=\dfrac{v-u}{t}=\dfrac{0-6.0}{3.0}=-2.0$%s; the negative sign shows the acceleration is opposite to the motion. B: sign omitted; C: $t$ divided by $\Delta v$; D: $u$ multiplied by $t$.' % U2))

# MC5 易：v^2 = u^2 + 2as
u, a, sx = 2.0, 0.80, 10
v = math.sqrt(u * u + 2 * a * sx)
Q.append(mc(1,
    r'一名滑板手以 2.0%s 經過一個路標後，以 0.80%s 的勻加速度沿直路再滑行 10 m。滑板手在這 10 m 末的速率是多少？' % (U1, U2),
    r'A skateboarder passes a road sign at 2.0%s and then moves a further 10 m along a straight road with a uniform acceleration of 0.80%s. What is the speed of the skateboarder at the end of the 10 m?' % (U1, U2),
    ms(v, 3), [ms(math.sqrt(u * u + a * sx), 3), ms(u + a * sx, 2), ms(math.sqrt(2 * a * sx), 2)], 'D',
    r'$v^2=u^2+2as=2.0^2+2(0.80)(10)=20$，$v=%s$%s。A：漏了 2；B：誤用 $v=u+as$；C：漏了 $u^2$。' % (sf(v, 3), U1),
    r'$v^2=u^2+2as=2.0^2+2(0.80)(10)=20$, $v=%s$%s. A: the factor 2 omitted; B: $v=u+as$ wrongly used; C: $u^2$ omitted.' % (sf(v, 3), U1)))
assert sf(v, 3) == '4.47'

# MC6 易：km/h 換算
v = 54 / 3.6
a = v / 6.0
Q.append(mc(1,
    r'一部的士在交通燈前由靜止開出，以勻加速度在 6.0 s 內把速率增至 54 km h$^{-1}$。的士的加速度是多少？',
    r'A taxi starts from rest at a traffic light and reaches a speed of 54 km h$^{-1}$ in 6.0 s with uniform acceleration. What is the acceleration of the taxi?',
    ms2(a), [ms2(54 / 6.0), ms2(a / 2, 3), ms2(v)], 'B',
    r'$54\text{ km h}^{-1}=\dfrac{54}{3.6}=15$%s；$a=\dfrac{15-0}{6.0}=%s$%s。A：沒有把 km h$^{-1}$ 換算為 m s$^{-1}$；C：誤乘 $\frac{1}{2}$；D：把速率當作加速度。' % (U1, sf(a, 2), U2),
    r'$54\text{ km h}^{-1}=\dfrac{54}{3.6}=15$%s; $a=\dfrac{15-0}{6.0}=%s$%s. A: km h$^{-1}$ not converted to m s$^{-1}$; C: an extra $\frac{1}{2}$; D: the speed taken as the acceleration.' % (U1, sf(a, 2), U2)))

# MC7 易：cm 單位
sx = 0.5 * 25 * 2.0 ** 2 / 100
Q.append(mc(1,
    r'一部手推車由靜止開始，沿斜道以 25 cm s$^{-2}$ 的勻加速度滾下。手推車在首 2.0 s 內移動的距離是多少？',
    r'A trolley starts from rest and runs down a runway with a uniform acceleration of 25 cm s$^{-2}$. What distance does the trolley travel in the first 2.0 s?',
    m_(sx), [m_(2 * sx), m_(sx / 2), m_(sx * 10)], 'C',
    r'$s=ut+\frac{1}{2}at^2=0+\frac{1}{2}(25)(2.0)^2=50$ cm $=0.50$ m。A：漏了 $\frac{1}{2}$；B：誤用 $\frac{1}{4}at^2$（多乘一個 $\frac{1}{2}$）；D：cm 換算 m 時錯了（除以 10）。',
    r'$s=ut+\frac{1}{2}at^2=0+\frac{1}{2}(25)(2.0)^2=50$ cm $=0.50$ m. A: the $\frac{1}{2}$ omitted; B: an extra $\frac{1}{2}$ used; D: cm converted to m wrongly (divided by 10).'))

# MC8 易：符號（取向左為正）
Q.append(mc(1,
    r'取向左為正。一個物體正在向左運動，並且速率愈來愈小。以下哪一項正確描述物體的速度 $v$ 及加速度 $a$ 的符號？',
    r'Take leftward as positive. An object is moving to the left and its speed is decreasing. Which of the following correctly describes the signs of the velocity $v$ and the acceleration $a$ of the object?',
    (r'$v$ 為正，$a$ 為負', r'$v$ positive, $a$ negative'),
    [(r'$v$ 為負，$a$ 為負', r'$v$ negative, $a$ negative'), (r'$v$ 為負，$a$ 為正', r'$v$ negative, $a$ positive'), (r'$v$ 為正，$a$ 為正', r'$v$ positive, $a$ positive')], 'A',
    r'物體向左（正方向）運動，所以 $v$ 為正。速率減少，加速度與速度方向相反，即向右，所以 $a$ 為負。B、C：誤以為向左一定是負；D：加速度與速度同向會令速率增加。',
    r'The object moves to the left (the positive direction), so $v$ is positive. Its speed decreases, so the acceleration is opposite to the velocity, i.e. to the right, so $a$ is negative. B, C: left wrongly taken as negative; D: an acceleration in the same direction as the velocity would increase the speed.'))

# MC9 易：求時間 t = 2s/(u+v)
u, v, sx = 4.0, 1.0, 150
t = 2 * sx / (u + v)
Q.append(mc(1,
    r'一艘貨櫃船駛近碼頭時以勻減速度沿直線航行，在 150 m 的距離內速率由 4.0%s 減至 1.0%s。船駛過這 150 m 需時多久？' % (U1, U1),
    r'A container ship approaching a pier moves in a straight line with uniform deceleration. Its speed decreases from 4.0%s to 1.0%s over a distance of 150 m. How long does the ship take to cover the 150 m?' % (U1, U1),
    s_(t), [s_(2 * sx / (u - v), 3), s_(sx / (u + v)), s_(sx / u, 3)], 'C',
    r'$s=\frac{1}{2}(u+v)t \Rightarrow t=\dfrac{2s}{u+v}=\dfrac{2(150)}{4.0+1.0}=%s$ s。A：用了 $u-v$；B：漏了 2；D：以為船一直以 4.0%s 行駛。' % (sf(t, 2), U1),
    r'$s=\frac{1}{2}(u+v)t \Rightarrow t=\dfrac{2s}{u+v}=\dfrac{2(150)}{4.0+1.0}=%s$ s. A: $u-v$ used; B: the 2 omitted; D: the ship assumed to move at 4.0%s throughout.' % (sf(t, 2), U1)))

# MC10 易：由靜止 v^2 = 2as 求 a
v, sx = 25, 50
a = v * v / (2 * sx)
Q.append(mc(1,
    r'一隻獵豹由靜止起跑，以勻加速度沿直線跑了 50 m 後速率達到 25%s。獵豹的加速度是多少？' % U1,
    r'A cheetah starts from rest and runs in a straight line with uniform acceleration. Its speed reaches 25%s after running 50 m. What is the acceleration of the cheetah?' % U1,
    ms2(a, 3), [ms2(v * v / sx, 3), ms2(v / sx), ms2(v / (2 * sx), 2)], 'D',
    r'$v^2=u^2+2as \Rightarrow a=\dfrac{v^2}{2s}=\dfrac{25^2}{2(50)}=%s$%s。A：漏了 2；B、C：把速率除以距離（$v/s$ 或 $v/2s$），單位也不對。' % (sf(a, 3), U2),
    r'$v^2=u^2+2as \Rightarrow a=\dfrac{v^2}{2s}=\dfrac{25^2}{2(50)}=%s$%s. A: the 2 omitted; B, C: speed divided by distance ($v/s$ or $v/2s$), which does not even give the right unit.' % (sf(a, 3), U2)))

# MC11 易：停下距離
u, a = 4.0, 0.50
sx = u * u / (2 * a)
Q.append(mc(1,
    r'在龍舟比賽終點後，划手停止划槳，龍舟以 4.0%s 開始沿直線滑行，並以 0.50%s 的勻減速度減速。龍舟停下前滑行的距離是多少？' % (U1, U2),
    r'After the finishing line of a dragon boat race, the paddlers stop paddling. The boat starts gliding in a straight line at 4.0%s with a uniform deceleration of 0.50%s. How far does the boat glide before it stops?' % (U1, U2),
    m_(sx), [m_(2 * sx), m_(u / a), (r'$-16$ m', r'$-16$ m')], 'A',
    r'$v^2=u^2+2as$：$0=4.0^2+2(-0.50)s$，$s=%s$ m。B：漏了 2；C：$u/a$ 是停下所需的時間（s），不是距離；D：距離不可能是負數（加速度取負後 $s$ 應為正）。' % sf(sx, 2),
    r'$v^2=u^2+2as$: $0=4.0^2+2(-0.50)s$, $s=%s$ m. B: the 2 omitted; C: $u/a$ is the stopping time (in s), not the distance; D: a distance cannot be negative (with $a$ taken as negative, $s$ comes out positive).' % sf(sx, 2)))

# MC12 易：平均速度
Q.append(mc(1,
    r'一粒彈珠在一條直槽中以勻加速度滾動，速度由 0.20%s 均勻增至 1.00%s。彈珠在這段時間內的平均速度是多少？' % (U1, U1),
    r'A marble rolls along a straight groove with uniform acceleration. Its velocity increases uniformly from 0.20%s to 1.00%s. What is the average velocity of the marble during this time?' % (U1, U1),
    ms(0.60), [ms(0.40), ms(0.80), ms(1.2)], 'B',
    r'勻加速運動的平均速度 $=\dfrac{u+v}{2}=\dfrac{0.20+1.00}{2}=0.60$%s。A：$\frac{v-u}{2}$；C：只取速度變化 $v-u$；D：$u+v$，漏了除以 2。' % U1,
    r'For uniform acceleration, average velocity $=\dfrac{u+v}{2}=\dfrac{0.20+1.00}{2}=0.60$%s. A: $\frac{v-u}{2}$; C: only the change $v-u$; D: $u+v$ without dividing by 2.' % U1))

# MC13 中：方程的適用範圍（判斷）
Q.append(mc(2,
    r'以下哪些關於方程 $v=u+at$、$s=ut+\frac{1}{2}at^2$、$v^2=u^2+2as$ 及 $s=\frac{1}{2}(u+v)t$ 的陳述是正確的？\\(1) 只適用於沿直線作勻加速運動（$a$ 不變）的物體。\\(2) 物體減速時不能使用這些方程。\\(3) 代入時，$u$、$v$、$a$、$s$ 的正負號要按同一個正方向決定。',
    r'Which of the following statements about the equations $v=u+at$, $s=ut+\frac{1}{2}at^2$, $v^2=u^2+2as$ and $s=\frac{1}{2}(u+v)t$ are correct?\\(1) They apply only to objects moving in a straight line with uniform acceleration (constant $a$).\\(2) They cannot be used when an object is decelerating.\\(3) When substituting, the signs of $u$, $v$, $a$ and $s$ must be decided according to the same positive direction.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1) 正確：推導時假設 $a$ 不變。(2) 錯誤：勻減速也是勻加速運動，只是 $a$ 與運動方向相反，代入負值即可。(3) 正確：四個向量要用同一個正方向。',
    r'(1) Correct: the equations are derived assuming constant $a$. (2) Wrong: uniform deceleration is still uniformly accelerated motion with $a$ opposite to the motion; just substitute a negative value. (3) Correct: all four vector quantities must use the same positive direction.'))

# MC14 易：求 u（減速）
v, a, t = 1.0, -0.50, 6.0
u = v - a * t
Q.append(mc(1,
    r'一名滾軸溜冰者沿直路以 0.50%s 的勻減速度減速，6.0 s 後速率為 1.0%s。溜冰者開始減速時的速率是多少？' % (U2, U1),
    r'A roller skater slows down along a straight road with a uniform deceleration of 0.50%s. After 6.0 s, the speed is 1.0%s. What was the speed of the skater when the deceleration began?' % (U2, U1),
    ms(u), [ms(abs(v + a * t)), ms(0.5 * 6.0), ms(v + 0.5 * 0.5 * 6.0 ** 2 / 6.0 * 2 / 2 + 0.5)], 'D',
    r'取運動方向為正，$a=-0.50$%s。$v=u+at$：$1.0=u+(-0.50)(6.0)$，$u=%s$%s。A：把減速度當作正值代入，得 $1.0-3.0=-2.0$ 再取大小；B：只計 $|at|$，漏了末速率；C：把 $at$ 誤除以 2。' % (U2, sf(u, 2), U1),
    r'Take the direction of motion as positive, $a=-0.50$%s. $v=u+at$: $1.0=u+(-0.50)(6.0)$, $u=%s$%s. A: deceleration taken as positive, giving $1.0-3.0=-2.0$ and then its magnitude; B: only $|at|$, the final speed forgotten; C: $at$ wrongly halved.' % (U2, sf(u, 2), U1)))
Q[-1]['opts'][2] = ms(1.0 + 1.5)
CHECK[-1] = (Q[-1]['opts'], ms(u), 'D')

# MC15 易：由靜止 s = ½vt
v, t = 20, 8.0
sx = 0.5 * v * t
Q.append(mc(1,
    r'一部救護車由靜止開出，以勻加速度沿直路行駛，8.0 s 後速率達到 20%s。救護車在這 8.0 s 內移動的距離是多少？' % U1,
    r'An ambulance starts from rest and moves along a straight road with uniform acceleration. After 8.0 s its speed is 20%s. What distance does the ambulance travel in these 8.0 s?' % U1,
    m_(sx), [m_(v * t), m_(v / t * 0.5 * t, 2), m_(sx / 2)], 'A',
    r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(0+20)(8.0)=%s$ m。B：以為一直以 20%s 行駛（$vt$）；C：只算了 $\frac{1}{2}at$；D：多乘了一個 $\frac{1}{2}$。' % (sf(sx, 2), U1),
    r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(0+20)(8.0)=%s$ m. B: the ambulance assumed to move at 20%s throughout ($vt$); C: only $\frac{1}{2}at$ calculated; D: an extra factor $\frac{1}{2}$.' % (sf(sx, 2), U1)))
Q[-1]['opts'][2] = m_(10)
CHECK[-1] = (Q[-1]['opts'], m_(sx), 'A')

# ---------- 中 ----------
# MC16 中：二次方程求時間（加速）
u, a, sx = 3.0, 1.5, 36
t = roots(0.5 * a, u, -sx)[1]
Q.append(mc(2,
    r'一部水上電單車以 3.0%s 經過一個浮標後，以 1.5%s 的勻加速度沿直線前進。水上電單車由浮標再前進 36 m 需時多久？' % (U1, U2),
    r'A jet ski passes a buoy at 3.0%s and then moves in a straight line with a uniform acceleration of 1.5%s. How long does it take the jet ski to travel 36 m beyond the buoy?' % (U1, U2),
    s_(t, 3), [s_(sx / u), s_(math.sqrt(2 * sx / a), 3), s_(roots(a, u, -sx)[1], 3)], 'B',
    r'$s=ut+\frac{1}{2}at^2$：$36=3.0t+0.75t^2$，即 $0.75t^2+3.0t-36=0$，$t=\dfrac{-3.0+\sqrt{3.0^2+4(0.75)(36)}}{2(0.75)}=%s$ s（負根不合）。A：以為勻速 $s/u$；C：漏了 $u$；D：漏了 $\frac{1}{2}$（$36=3.0t+1.5t^2$）。' % sf(t, 3),
    r'$s=ut+\frac{1}{2}at^2$: $36=3.0t+0.75t^2$, i.e. $0.75t^2+3.0t-36=0$, $t=\dfrac{-3.0+\sqrt{3.0^2+4(0.75)(36)}}{2(0.75)}=%s$ s (the negative root rejected). A: constant speed $s/u$ assumed; C: $u$ ignored; D: the $\frac{1}{2}$ omitted ($36=3.0t+1.5t^2$).' % sf(t, 3)))
assert sf(t, 3) == '5.21'

# MC17 中：減速二次方程兩根
u, a, sx = 15, -2.0, 50
r = roots(0.5 * a * -1, -u, sx)   # t^2 - 15t + 50 = 0
assert abs(r[0] - 5) < 1e-9 and abs(r[1] - 10) < 1e-9
Q.append(mc(2,
    r'一部汽車以 15%s 沿直路行駛，司機煞車後汽車以 2.0%s 的勻減速度減速。汽車由開始煞車起移動 50 m 需時多久？' % (U1, U2),
    r'A car travels along a straight road at 15%s. The driver brakes and the car decelerates uniformly at 2.0%s. How long after the brakes are applied has the car travelled 50 m?' % (U1, U2),
    s_(5.0), [s_(10), s_(7.5), s_(sx / u, 3)], 'C',
    r'$50=15t+\frac{1}{2}(-2.0)t^2$，即 $t^2-15t+50=0$，$t=5.0$ s 或 $10$ s。汽車在 $t=\frac{15}{2.0}=7.5$ s 已停下，所以 10 s 不合，答案是 5.0 s。A：取了不合的根；B：7.5 s 是停下的時間（此時已移動 56.25 m）；D：以為勻速。',
    r'$50=15t+\frac{1}{2}(-2.0)t^2$, i.e. $t^2-15t+50=0$, $t=5.0$ s or $10$ s. The car stops at $t=\frac{15}{2.0}=7.5$ s, so 10 s is rejected; the answer is 5.0 s. A: the rejected root; B: 7.5 s is the stopping time (by then it has moved 56.25 m); D: constant speed assumed.'))
Q[-1]['opts'] = [s_(10), s_(7.5), s_(5.0), s_(3.33, 3)]
CHECK[-1] = (Q[-1]['opts'], s_(5.0), 'C')

# MC18 中：第 n 秒內的距離
a = 1.2
d3 = 0.5 * a * (3 ** 2 - 2 ** 2)
Q.append(mc(2,
    r'一部小型電動車由靜止開始，以 1.2%s 的勻加速度沿直路行駛。電動車在第 3 秒內（即 $t=2$ s 至 $t=3$ s）移動的距離是多少？' % U2,
    r'A small electric vehicle starts from rest and moves along a straight road with a uniform acceleration of 1.2%s. What distance does it travel during the 3rd second (i.e. from $t=2$ s to $t=3$ s)?' % U2,
    m_(d3), [m_(0.5 * a * 9), m_(0.5 * a * 1), m_(a * 3)], 'A',
    r'$s_3-s_2=\frac{1}{2}(1.2)(3^2)-\frac{1}{2}(1.2)(2^2)=5.4-2.4=%s$ m。B：首 3 s 的總距離；C：誤用 $\frac{1}{2}a(1)^2$，即當作由靜止開始的 1 s；D：用了 $a\times3$。' % sf(d3, 2),
    r'$s_3-s_2=\frac{1}{2}(1.2)(3^2)-\frac{1}{2}(1.2)(2^2)=5.4-2.4=%s$ m. B: the total distance in the first 3 s; C: $\frac{1}{2}a(1)^2$, as if starting from rest for 1 s; D: $a\times3$ used.' % sf(d3, 2)))

# MC19 中：停下距離與速率平方成正比
d1, u1, u2 = 8.0, 10, 25
d2 = d1 * (u2 / u1) ** 2
Q.append(mc(2,
    r'一部客貨車以 10%s 行駛時，煞車後在 8.0 m 內停下。若客貨車以 25%s 行駛，並以相同的勻減速度煞車，煞車距離是多少？' % (U1, U1),
    r'When a van travels at 10%s, it stops within 8.0 m after braking. If the van travels at 25%s and brakes with the same uniform deceleration, what is the braking distance?' % (U1, U1),
    m_(d2), [m_(d1 * u2 / u1), m_(d1 * math.sqrt(u2 / u1), 3), m_(d1 * (u2 / u1) ** 3, 3)], 'D',
    r'$0=u^2+2as \Rightarrow s=\dfrac{u^2}{2|a|}\propto u^2$。$s=8.0\times\left(\dfrac{25}{10}\right)^2=%s$ m。A：以為 $s\propto u$；B：以為 $s\propto\sqrt{u}$；C：用了立方。' % sf(d2, 2),
    r'$0=u^2+2as \Rightarrow s=\dfrac{u^2}{2|a|}\propto u^2$. $s=8.0\times\left(\dfrac{25}{10}\right)^2=%s$ m. A: $s\propto u$ assumed; B: $s\propto\sqrt{u}$ assumed; C: a cube used.' % sf(d2, 2)))
Q[-1]['opts'] = [m_(d1 * u2 / u1), m_(d1 * math.sqrt(u2 / u1), 3), m_(d1 * (u2 / u1) ** 3, 3), m_(d2)]

# MC20 中：由 u、s 求停下時間
u, sx = 9.0, 27
t = 2 * sx / u
Q.append(mc(2,
    r'一部雪橇以 9.0%s 滑上平坦的雪地，然後以勻減速度沿直線滑行 27 m 後停下。雪橇在雪地上滑行了多久？' % U1,
    r'A sledge slides onto flat snow at 9.0%s and then moves in a straight line with uniform deceleration, stopping after 27 m. For how long does the sledge slide on the flat snow?' % U1,
    s_(t), [s_(sx / u), s_(u * u / (2 * sx)), s_(2 * t)], 'B',
    r'$s=\frac{1}{2}(u+v)t$：$27=\frac{1}{2}(9.0+0)t$，$t=%s$ s。A：以為勻速 $s/u$；C：$\frac{u^2}{2s}=1.5$ 是減速度的量值（m s$^{-2}$），不是時間；D：多乘了 2。' % sf(t, 2),
    r'$s=\frac{1}{2}(u+v)t$: $27=\frac{1}{2}(9.0+0)t$, $t=%s$ s. A: constant speed $s/u$ assumed; C: $\frac{u^2}{2s}=1.5$ is the magnitude of the deceleration (m s$^{-2}$), not a time; D: an extra factor 2.' % sf(t, 2)))
Q[-1]['opts'] = [s_(sx / u), s_(t), (r'1.5 s', r'1.5 s'), s_(2 * t)]
Q[-1].pop('opts')
Q[-1]['opts_zh'] = Q[-1]['opts_en'] = [s_(sx / u), s_(t), r'1.5 s', s_(2 * t)]
CHECK[-1] = (Q[-1]['opts_zh'], s_(t), 'B')

# MC21 中：斜面上反向後的位移（圖）
u, a, t = 6.0, -2.0, 5.0
disp = u * t + 0.5 * a * t * t
smax = u * u / (2 * -a)
dist = smax + (smax - disp)
Q.append(mc(2,
    r'一個木塊以 6.0%s 沿一個光滑斜面向上滑動，如圖所示。木塊的加速度為 2.0%s，方向沿斜面向下。木塊在 5.0 s 後相對起點的位移是多少？（假設斜面足夠長。）' % (U1, U2),
    r'A block slides up a smooth inclined plane at 6.0%s, as shown. The acceleration of the block is 2.0%s, directed down the plane. What is the displacement of the block from its starting point after 5.0 s? (Assume the plane is long enough.)' % (U1, U2),
    (r'沿斜面向上 %s m' % sf(disp, 2), r'%s m up the plane' % sf(disp, 2)),
    [(r'沿斜面向上 %s m' % sf(dist, 2), r'%s m up the plane' % sf(dist, 2)),
     (r'沿斜面向上 %s m' % sf(smax, 2), r'%s m up the plane' % sf(smax, 2)),
     (r'沿斜面向下 %s m' % sf(-disp, 2) if False else r'沿斜面向上 %s m' % sf(u * t - 0.5 * a * t * t, 2), r'%s m up the plane' % sf(u * t - 0.5 * a * t * t, 2))], 'D',
    r'取沿斜面向上為正：$s=ut+\frac{1}{2}at^2=(6.0)(5.0)+\frac{1}{2}(-2.0)(5.0)^2=%s$ m，即沿斜面向上 %s m。A：%s m 是走過的總距離（上升 9.0 m 再滑回 4.0 m）；B：9.0 m 是最大位移（$t=3.0$ s 時）；C：加速度漏了負號。' % (sf(disp, 2), sf(disp, 2), sf(dist, 2)),
    r'Take up the plane as positive: $s=ut+\frac{1}{2}at^2=(6.0)(5.0)+\frac{1}{2}(-2.0)(5.0)^2=%s$ m, i.e. %s m up the plane. A: %s m is the total distance travelled (9.0 m up then 4.0 m back); B: 9.0 m is the maximum displacement (at $t=3.0$ s); C: the negative sign of $a$ omitted.' % (sf(disp, 2), sf(disp, 2), sf(dist, 2)),
    **figs(incline, 25, 6.0, ulab='6.0 m s$^{-1}$', alab=12)))
assert sf(disp, 2) == '5.0' and sf(dist, 2) == '13'

# MC22 中：斜面上反向後的速度
u, a, t = 4.0, -1.6, 4.0
v = u + a * t
Q.append(mc(2,
    r'一個球以 4.0%s 沿一個斜面向上滾動。球的加速度為 1.6%s，方向沿斜面向下。球開始滾動後 4.0 s 的速度是多少？（假設斜面足夠長。）' % (U1, U2),
    r'A ball rolls up an inclined plane at 4.0%s. Its acceleration is 1.6%s down the plane. What is the velocity of the ball 4.0 s after it starts rolling up? (Assume the plane is long enough.)' % (U1, U2),
    (r'沿斜面向下 %s' % ms(-v), r'%s down the plane' % ms(-v)),
    [(r'沿斜面向上 %s' % ms(-v), r'%s up the plane' % ms(-v)), (r'沿斜面向上 %s' % ms(u - a * t, 3), r'%s up the plane' % ms(u - a * t, 3)), (r'零', r'zero')], 'A',
    r'取沿斜面向上為正：$v=u+at=4.0+(-1.6)(4.0)=%s$%s。負號表示球已到達最高點（$t=2.5$ s）並沿斜面向下滾，速率 %s。B：方向錯；C：漏了 $a$ 的負號；D：誤以為球停在最高點。' % (sf(v, 2), U1, ms(-v)),
    r'Take up the plane as positive: $v=u+at=4.0+(-1.6)(4.0)=%s$%s. The negative sign shows that the ball has passed its highest point (at $t=2.5$ s) and is rolling down at %s. B: wrong direction; C: the negative sign of $a$ omitted; D: the ball wrongly assumed to stay at the highest point.' % (sf(v, 2), U1, ms(-v))))

# MC23 中：由靜止加速的比例（判斷）
Q.append(mc(2,
    r'一個物體由靜止開始沿直線作勻加速運動。以下哪些陳述是正確的？\\(1) 物體在第 1 秒、第 2 秒及第 3 秒內移動的距離之比是 $1:3:5$。\\(2) 物體的速率與它移動的距離成正比。\\(3) 物體移動全程首一半距離所需的時間，等於全程時間的一半。',
    r'An object starts from rest and moves in a straight line with uniform acceleration. Which of the following statements are correct?\\(1) The distances travelled in the 1st, 2nd and 3rd seconds are in the ratio $1:3:5$.\\(2) The speed of the object is directly proportional to the distance travelled.\\(3) The time taken to travel the first half of the total distance equals half of the total time.',
    st('1'), [st('12'), st('13'), st('123')], 'B',
    r'(1) 正確：$s\propto t^2$，首 1、2、3 s 的距離比為 $1:4:9$，每秒內的距離比為 $1:3:5$。(2) 錯誤：$v^2=2as$，$v\propto\sqrt{s}$。(3) 錯誤：$t\propto\sqrt{s}$，首一半距離需時 $\frac{1}{\sqrt{2}}\approx0.71$ 倍全程時間。',
    r'(1) Correct: $s\propto t^2$, so the distances in the first 1, 2, 3 s are $1:4:9$ and those in each second are $1:3:5$. (2) Wrong: $v^2=2as$, so $v\propto\sqrt{s}$. (3) Wrong: $t\propto\sqrt{s}$, so the first half of the distance takes $\frac{1}{\sqrt{2}}\approx0.71$ of the total time.'))
Q[-1]['opts_zh'] = [st('12')[0], st('1')[0], st('13')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('12')[1], st('1')[1], st('13')[1], st('123')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('1')[0], 'B'); CHECK[-1] = (Q[-1]['opts_en'], st('1')[1], 'B')

# MC24 中：由 u、s、t 求 a
u, sx, t = 2.0, 30, 5.0
a = 2 * (sx - u * t) / t ** 2
Q.append(mc(2,
    r'一部航拍機以 2.0%s 沿水平直線飛行，然後以勻加速度沿同一直線再飛行 5.0 s，期間飛行了 30 m。航拍機的加速度是多少？' % U1,
    r'A drone flies horizontally in a straight line at 2.0%s and then accelerates uniformly along the same line for 5.0 s, covering 30 m in that time. What is the acceleration of the drone?' % U1,
    ms2(a), [ms2(2 * sx / t ** 2), ms2((sx - u * t) / t ** 2), ms2(sx / t ** 2)], 'C',
    r'$s=ut+\frac{1}{2}at^2$：$30=(2.0)(5.0)+\frac{1}{2}a(5.0)^2$，$a=\dfrac{2(30-10)}{25}=%s$%s。A：漏了 $u$；B：漏了 $\frac{1}{2}$；D：$s/t^2$。' % (sf(a, 2), U2),
    r'$s=ut+\frac{1}{2}at^2$: $30=(2.0)(5.0)+\frac{1}{2}a(5.0)^2$, $a=\dfrac{2(30-10)}{25}=%s$%s. A: $u$ ignored; B: the $\frac{1}{2}$ omitted; D: $s/t^2$.' % (sf(a, 2), U2)))
Q[-1]['opts'] = [ms2(2 * sx / t ** 2), ms2((sx - u * t) / t ** 2), ms2(a), ms2(sx / t ** 2)]

# MC25 中：由 u、s、t 求 v
u, sx, t = 5.0, 60, 6.0
v = 2 * sx / t - u
Q.append(mc(2,
    r'一部賽車場上的小型賽車（go-kart）以 5.0%s 經過起點後，以勻加速度沿直線行駛，6.0 s 內移動了 60 m。賽車在這 6.0 s 末的速率是多少？' % U1,
    r'A go-kart passes the start line at 5.0%s and then moves in a straight line with uniform acceleration, covering 60 m in 6.0 s. What is the speed of the go-kart at the end of the 6.0 s?' % U1,
    ms(v), [ms(sx / t), ms(2 * sx / t), ms(2 * sx / t + u)], 'A',
    r'$s=\frac{1}{2}(u+v)t$：$60=\frac{1}{2}(5.0+v)(6.0)$，$v=%s$%s。B：$s/t$ 只是平均速度；C：$2s/t$ 漏減 $u$；D：把 $u$ 加上而不是減去。' % (sf(v, 2), U1),
    r'$s=\frac{1}{2}(u+v)t$: $60=\frac{1}{2}(5.0+v)(6.0)$, $v=%s$%s. B: $s/t$ is only the average velocity; C: $2s/t$ without subtracting $u$; D: $u$ added instead of subtracted.' % (sf(v, 2), U1)))

# MC26 中：km/h 減速
u, sx = 108 / 3.6, 900
a = u * u / (2 * sx)
Q.append(mc(2,
    r'一列火車以 108 km h$^{-1}$ 行駛，司機在車站前煞車，火車以勻減速度沿直路軌在 900 m 內停下。火車減速度的量值是多少？',
    r'A train travels at 108 km h$^{-1}$. The driver brakes before a station and the train stops along a straight track within 900 m with uniform deceleration. What is the magnitude of the deceleration of the train?',
    ms2(a), [ms2(108 ** 2 / (2 * sx), 3), ms2(u * u / sx), ms2(u / sx, 2)], 'B',
    r'$108\text{ km h}^{-1}=30$%s。$0=30^2+2a(900)$，$a=-%s$%s，量值 %s%s。A：沒有換算單位；C：漏了 2；D：$u/s$。' % (U1, sf(a, 2), U2, sf(a, 2), U2),
    r'$108\text{ km h}^{-1}=30$%s. $0=30^2+2a(900)$, $a=-%s$%s, magnitude %s%s. A: units not converted; C: the 2 omitted; D: $u/s$.' % (U1, sf(a, 2), U2, sf(a, 2), U2)))
Q[-1]['opts'] = [ms2(108 ** 2 / (2 * sx), 3), ms2(a), ms2(u * u / sx), ms2(u / sx, 2)]

# MC27 易：減速時求時間
u, v, a = 6.0, 2.0, -0.40
t = (v - u) / a
Q.append(mc(1,
    r'一艘渡輪以 6.0%s 駛近碼頭，然後以 0.40%s 的勻減速度沿直線減速。渡輪的速率減至 2.0%s 需時多久？' % (U1, U2, U1),
    r'A ferry approaches a pier at 6.0%s and then slows down in a straight line with a uniform deceleration of 0.40%s. How long does it take for its speed to decrease to 2.0%s?' % (U1, U2, U1),
    s_(t), [s_(u / 0.4), s_((u + v) / 0.4), s_(v / 0.4)], 'C',
    r'$v=u+at$：$2.0=6.0+(-0.40)t$，$t=%s$ s。A：15 s 是完全停下所需的時間；B：用了 $u+v$；D：只用末速率。' % sf(t, 2),
    r'$v=u+at$: $2.0=6.0+(-0.40)t$, $t=%s$ s. A: 15 s is the time to stop completely; B: $u+v$ used; D: only the final speed used.' % sf(t, 2)))
Q[-1]['opts'] = [s_(u / 0.4), s_((u + v) / 0.4), s_(t), s_(v / 0.4)]

# MC28 中：兩種方法
Q.append(mc(2,
    r'一物體沿直線作勻加速運動，已知 $u$、$a$ 及 $s$，要求所需時間 $t$。\\學生甲：先用 $v^2=u^2+2as$ 求 $v$，再用 $v=u+at$ 求 $t$。\\學生乙：直接把數據代入 $s=ut+\frac{1}{2}at^2$，解二次方程求 $t$。\\以下哪一項正確？',
    r'An object moves in a straight line with uniform acceleration. $u$, $a$ and $s$ are known and the time $t$ is required.\\Student A: first finds $v$ using $v^2=u^2+2as$, then finds $t$ using $v=u+at$.\\Student B: substitutes the data directly into $s=ut+\frac{1}{2}at^2$ and solves the quadratic equation for $t$.\\Which of the following is correct?',
    (r'兩名學生的方法都可求得 $t$', r'Both methods can give $t$'),
    [(r'只有學生甲的方法可求得 $t$', r"Only Student A's method can give $t$"), (r'只有學生乙的方法可求得 $t$', r"Only Student B's method can give $t$"),
     (r'兩名學生的方法都不能求得 $t$，因為 $v$ 未知', r'Neither method can give $t$ because $v$ is unknown')], 'D',
    r'兩種方法都正確：甲先求出 $v$，第二步只剩一個未知數 $t$；乙的方程只含已知的 $u$、$a$、$s$ 及未知的 $t$，解二次方程即可（要捨去不合理的根）。',
    r'Both are correct: A finds $v$ first, so the second step has only one unknown $t$; B\'s equation contains only the known $u$, $a$, $s$ and the unknown $t$, which can be solved as a quadratic (rejecting any unreasonable root).'))
Q[-1]['why_en'] = r"Both are correct: A finds $v$ first, so the second step has only one unknown $t$; B's equation contains only the known $u$, $a$, $s$ and the unknown $t$, which can be solved as a quadratic (rejecting any unreasonable root)."

# MC29 中：移項
Q.append(mc(2,
    r'把方程 $s=ut+\frac{1}{2}at^2$ 移項，以 $a$ 為主項。以下哪一項正確？',
    r'The equation $s=ut+\frac{1}{2}at^2$ is rearranged to make $a$ the subject. Which of the following is correct?',
    r'$a=\dfrac{2(s-ut)}{t^2}$', [r'$a=\dfrac{2s-ut}{t^2}$', r'$a=\dfrac{s-ut}{2t^2}$', r'$a=\dfrac{2s}{t^2}-u$'], 'A',
    r'$\frac{1}{2}at^2=s-ut$，兩邊乘 2 再除以 $t^2$：$a=\dfrac{2(s-ut)}{t^2}$。B：只把 $s$ 乘 2；C：把 2 放錯位置；D：$u$ 沒有除以 $t$ 及乘 2（應為 $\frac{2s}{t^2}-\frac{2u}{t}$）。',
    r'$\frac{1}{2}at^2=s-ut$; multiply both sides by 2 and divide by $t^2$: $a=\dfrac{2(s-ut)}{t^2}$. B: only $s$ multiplied by 2; C: the 2 put in the wrong place; D: the $u$ term not handled correctly (it should be $\frac{2s}{t^2}-\frac{2u}{t}$).'))

# MC30 中：求初速
v, a, sx = 20, -0.80, 1500
u = math.sqrt(v * v - 2 * a * sx)
Q.append(mc(2,
    r'一列高速鐵路列車駛近車站時，以 0.80%s 的勻減速度沿直路軌減速。列車在 1.5 km 的距離內速率減至 20%s。列車開始減速時的速率是多少？' % (U2, U1),
    r'A high-speed train approaching a station decelerates uniformly at 0.80%s along a straight track. Its speed falls to 20%s over a distance of 1.5 km. What was its speed when it started to decelerate?' % (U2, U1),
    ms(u, 3), [ms(math.sqrt(v * v - a * sx), 3), ms(math.sqrt(-2 * a * sx), 3), ms(v + math.sqrt(-2 * a * sx), 3)], 'B',
    r'$v^2=u^2+2as$：$20^2=u^2+2(-0.80)(1500)$，$u^2=400+2400=2800$，$u=%s$%s。A：漏了 2；C：漏了 $v^2$；D：誤把 $\sqrt{2|a|s}$ 加上 $v$。' % (sf(u, 3), U1),
    r'$v^2=u^2+2as$: $20^2=u^2+2(-0.80)(1500)$, $u^2=400+2400=2800$, $u=%s$%s. A: the 2 omitted; C: $v^2$ omitted; D: $\sqrt{2|a|s}$ wrongly added to $v$.' % (sf(u, 3), U1)))
Q[-1]['opts'] = [ms(math.sqrt(v * v - a * sx), 3), ms(u, 3), ms(math.sqrt(-2 * a * sx), 3), ms(v + math.sqrt(-2 * a * sx), 3)]
assert sf(u, 3) == '52.9'

# MC31 中：取向東為正，向西減速
Q.append(mc(2,
    r'取向東為正。一部遙控船以 8.0%s 向西航行，並以勻減速度在 3.0 s 內把速率減至 2.0%s（仍向西航行）。遙控船的加速度是多少？' % (U1, U1),
    r'Take east as positive. A remote-controlled boat sails west at 8.0%s and slows down uniformly to 2.0%s (still moving west) in 3.0 s. What is the acceleration of the boat?' % (U1, U1),
    r'$+2.0$' + U2, [r'$-2.0$' + U2, r'$+3.3$' + U2, r'$-3.3$' + U2], 'C',
    r'向西的速度為負：$u=-8.0$%s，$v=-2.0$%s。$a=\dfrac{v-u}{t}=\dfrac{-2.0-(-8.0)}{3.0}=+2.0$%s（向東，與運動方向相反，所以船減速）。A：以為減速一定是負；B、D：把速率相加 $\frac{8.0+2.0}{3.0}$。' % (U1, U1, U2),
    r'Westward velocities are negative: $u=-8.0$%s, $v=-2.0$%s. $a=\dfrac{v-u}{t}=\dfrac{-2.0-(-8.0)}{3.0}=+2.0$%s (eastward, opposite to the motion, so the boat slows down). A: deceleration wrongly assumed always negative; B, D: speeds added, $\frac{8.0+2.0}{3.0}$.' % (U1, U1, U2)))
Q[-1]['opts'] = [r'$-2.0$' + U2, r'$+3.3$' + U2, r'$+2.0$' + U2, r'$-3.3$' + U2]

# MC32 中：由 v、s 求 t（由靜止）
v, sx = 1.5, 3.0
t = 2 * sx / v
Q.append(mc(2,
    r'一部電動輪椅由靜止開始，以勻加速度沿直線移動 3.0 m 後速率達到 1.5%s。輪椅移動這 3.0 m 需時多久？' % U1,
    r'An electric wheelchair starts from rest and moves in a straight line with uniform acceleration. Its speed reaches 1.5%s after it has moved 3.0 m. How long does it take to move the 3.0 m?' % U1,
    s_(t), [s_(sx / v), s_(v * v / (2 * sx), 3), s_(sx / (2 * v), 2)], 'A',
    r'$s=\frac{1}{2}(u+v)t$：$3.0=\frac{1}{2}(0+1.5)t$，$t=%s$ s。B：以為勻速 $s/v$；C：$\frac{v^2}{2s}$ 是加速度的數值；D：$\frac{s}{2v}$，把 2 放錯位置。' % sf(t, 2),
    r'$s=\frac{1}{2}(u+v)t$: $3.0=\frac{1}{2}(0+1.5)t$, $t=%s$ s. B: constant speed $s/v$; C: $\frac{v^2}{2s}$ is the value of the acceleration; D: $\frac{s}{2v}$, the 2 in the wrong place.' % sf(t, 2)))
Q[-1]['opts'][2] = s_(0.375, 3)
CHECK[-1] = (Q[-1]['opts'], s_(t), 'A')

# MC33 中：減速後的速率
u, a, sx = 1.2, -0.15, 3.0
v = math.sqrt(u * u + 2 * a * sx)
Q.append(mc(2,
    r'一部送餐機械人以 1.2%s 在餐廳的直通道上移動，然後以 0.15%s 的勻減速度減速。機械人減速後移動了 3.0 m 時的速率是多少？' % (U1, U2),
    r'A food-delivery robot moves along a straight aisle in a restaurant at 1.2%s and then decelerates uniformly at 0.15%s. What is its speed when it has moved 3.0 m after starting to decelerate?' % (U1, U2),
    ms(v), [ms(math.sqrt(u * u + a * sx)), ms(math.sqrt(u * u - 2 * a * sx), 3), ms(u + a * sx)], 'B',
    r'$v^2=u^2+2as=1.2^2+2(-0.15)(3.0)=0.54$，$v=%s$%s。A：漏了 2；C：減速度沒有取負值；D：誤用 $v=u+as$。' % (sf(v, 2), U1),
    r'$v^2=u^2+2as=1.2^2+2(-0.15)(3.0)=0.54$, $v=%s$%s. A: the 2 omitted; C: the deceleration not taken as negative; D: $v=u+as$ wrongly used.' % (sf(v, 2), U1)))
Q[-1]['opts'] = [ms(math.sqrt(u * u + a * sx)), ms(v), ms(math.sqrt(u * u - 2 * a * sx), 3), ms(u + a * sx)]
assert len({sf(math.sqrt(u * u + a * sx), 2), sf(v, 2), sf(u + a * sx, 2)}) == 3

# MC34 中：由 v、a、t 求 s
v, a, t = 3.0, 0.50, 4.0
sx = v * t - 0.5 * a * t * t
u34 = v - a * t
Q.append(mc(2,
    r'一名單車手沿直路以 0.50%s 的勻加速度行駛 4.0 s，在這 4.0 s 末速率為 3.0%s。單車手在這 4.0 s 內移動的距離是多少？' % (U2, U1),
    r'A cyclist moves along a straight road with a uniform acceleration of 0.50%s for 4.0 s. At the end of the 4.0 s his speed is 3.0%s. What distance does the cyclist travel in the 4.0 s?' % (U2, U1),
    m_(sx), [m_(v * t + 0.5 * a * t * t), m_(v * t), m_(0.5 * a * t * t)], 'C',
    r'$u=v-at=3.0-(0.50)(4.0)=%s$%s；$s=\frac{1}{2}(u+v)t=\frac{1}{2}(%s+3.0)(4.0)=%s$ m（或 $s=vt-\frac{1}{2}at^2$）。A：把 $v$ 當作初速；B：以為一直以 3.0%s 運動；D：以為由靜止開始。' % (sf(u34, 2), U1, sf(u34, 2), sf(sx, 2), U1),
    r'$u=v-at=3.0-(0.50)(4.0)=%s$%s; $s=\frac{1}{2}(u+v)t=\frac{1}{2}(%s+3.0)(4.0)=%s$ m (or $s=vt-\frac{1}{2}at^2$). A: $v$ taken as the initial speed; B: constant speed 3.0%s assumed; D: starting from rest assumed.' % (sf(u34, 2), U1, sf(u34, 2), sf(sx, 2), U1)))
Q[-1]['opts'] = [m_(v * t + 0.5 * a * t * t), m_(v * t), m_(sx), m_(0.5 * a * t * t)]
assert sf(sx, 2) == '8.0'

# MC35 中：減速度減半（判斷）
Q.append(mc(2,
    r'一部汽車以速率 $u$ 行駛，煞車後以勻減速度停下。若汽車以相同的 $u$ 行駛，但煞車時的減速度只有原來的一半，以下哪些陳述是正確的？\\(1) 煞車距離變為原來的 2 倍。\\(2) 煞車時間變為原來的 2 倍。\\(3) 煞車期間的平均速率不變。',
    r'A car travelling at speed $u$ brakes and stops with uniform deceleration. If the car travels at the same $u$ but the deceleration during braking is only half of the original, which of the following statements are correct?\\(1) The braking distance becomes 2 times the original.\\(2) The braking time becomes 2 times the original.\\(3) The average speed during braking is unchanged.',
    st('123'), [st('1'), st('12'), st('2')], 'D',
    r'(1) $s=\dfrac{u^2}{2|a|}$，$|a|$ 減半則 $s$ 加倍。(2) $t=\dfrac{u}{|a|}$，亦加倍。(3) 平均速率 $=\frac{u+0}{2}$，與 $a$ 無關，不變。三句都正確。',
    r'(1) $s=\dfrac{u^2}{2|a|}$: halving $|a|$ doubles $s$. (2) $t=\dfrac{u}{|a|}$ also doubles. (3) Average speed $=\frac{u+0}{2}$, independent of $a$, so unchanged. All three are correct.'))

# MC36 中：由靜止 v ∝ √s
Q.append(mc(2,
    r'一個物體由靜止開始沿直線作勻加速運動。它移動了 8.0 m 時速率是 4.0%s。它移動了 32 m 時速率是多少？' % U1,
    r'An object starts from rest and moves in a straight line with uniform acceleration. Its speed is 4.0%s when it has moved 8.0 m. What is its speed when it has moved 32 m?' % U1,
    ms(8.0), [ms(16), ms(5.66, 3), ms(12)], 'A',
    r'$v^2=2as \Rightarrow v\propto\sqrt{s}$。距離變為 4 倍，速率變為 $\sqrt{4}=2$ 倍：$v=8.0$%s。B：以為 $v\propto s$；C：$4.0\sqrt{2}$，誤以為距離只加倍；D：把 8.0 m 與 4.0%s 錯配，以為每 8 m 增加 4.0%s 再減去一次。' % (U1, U1, U1),
    r'$v^2=2as \Rightarrow v\propto\sqrt{s}$. The distance is 4 times, so the speed is $\sqrt{4}=2$ times: $v=8.0$%s. B: $v\propto s$ assumed; C: $4.0\sqrt{2}$, as if the distance were only doubled; D: a linear increase of 4.0%s per 8 m from the first point wrongly assumed.' % (U1, U1)))
Q[-1]['why_zh'] = r'$v^2=2as \Rightarrow v\propto\sqrt{s}$。距離變為 4 倍，速率變為 $\sqrt{4}=2$ 倍：$v=8.0$%s。B：以為 $v\propto s$；C：$4.0\sqrt{2}$，誤以為距離只加倍；D：以為速率與距離的增加量成正比（多走了 24 m，即 8.0 m 的 3 倍，便誤把速率當作 $3\times4.0=12$%s）。' % (U1, U1)
Q[-1]['why_en'] = r'$v^2=2as \Rightarrow v\propto\sqrt{s}$. The distance is 4 times, so the speed is $\sqrt{4}=2$ times: $v=8.0$%s. B: $v\propto s$ assumed; C: $4.0\sqrt{2}$, as if the distance were only doubled; D: speed wrongly taken as proportional to the extra distance (24 m more, i.e. 3 times 8.0 m, so $3\times4.0=12$%s).' % (U1, U1)

# MC37 中：cm 單位、有初速
u, a, t = 15, 10, 3.0
sx = (u * t + 0.5 * a * t * t) / 100
Q.append(mc(2,
    r'一粒鋼珠以 15 cm s$^{-1}$ 進入一條傾斜的直管，然後以 10 cm s$^{-2}$ 的勻加速度沿管滾下。鋼珠進入管後 3.0 s 內移動的距離是多少？',
    r'A steel ball enters a sloping straight tube at 15 cm s$^{-1}$ and then rolls down the tube with a uniform acceleration of 10 cm s$^{-2}$. What distance does the ball travel in the 3.0 s after entering the tube?',
    m_(sx), [m_(u * t / 100), m_((u * t + a * t * t) / 100, 3), m_(sx * 10, 2)], 'B',
    r'$s=ut+\frac{1}{2}at^2=(15)(3.0)+\frac{1}{2}(10)(3.0)^2=90$ cm $=0.90$ m。A：漏了加速部分；C：漏了 $\frac{1}{2}$；D：cm 換算 m 時只除以 10。',
    r'$s=ut+\frac{1}{2}at^2=(15)(3.0)+\frac{1}{2}(10)(3.0)^2=90$ cm $=0.90$ m. A: the acceleration term omitted; C: the $\frac{1}{2}$ omitted; D: cm converted to m by dividing by 10 only.'))
Q[-1]['opts'] = [m_(u * t / 100), m_(sx), m_((u * t + a * t * t) / 100, 3), m_(sx * 10, 2)]

# MC38 中：草地滾球停下時間
u, a = 2.4, 0.30
t = u / a
Q.append(mc(2,
    r'一個草地滾球以 2.4%s 在平坦草地上沿直線滾動，並以 0.30%s 的勻減速度減速。取滾球的運動方向為正，下列哪一項正確計算滾球停下所需的時間？' % (U1, U2),
    r'A lawn bowl rolls in a straight line on flat grass at 2.4%s and decelerates uniformly at 0.30%s. Taking the direction of motion as positive, which of the following correctly calculates the time for the bowl to stop?' % (U1, U2),
    r'$0=2.4+(-0.30)t$，$t=8.0$ s', [r'$0=2.4+(0.30)t$，$t=-8.0$ s', r'$2.4=0+(-0.30)t$，$t=-8.0$ s', r'$0=2.4-\frac{1}{2}(0.30)t$，$t=16$ s'], 'C',
    r'$u=+2.4$%s，$v=0$，$a=-0.30$%s。$v=u+at$：$0=2.4+(-0.30)t$，$t=%s$ s。A：$a$ 漏了負號，得出負的時間；B：$u$ 與 $v$ 調轉；D：$v=u+at$ 中沒有 $\frac{1}{2}$。' % (U1, U2, sf(t, 2)),
    r'$u=+2.4$%s, $v=0$, $a=-0.30$%s. $v=u+at$: $0=2.4+(-0.30)t$, $t=%s$ s. A: the negative sign of $a$ omitted, giving a negative time; B: $u$ and $v$ swapped; D: there is no $\frac{1}{2}$ in $v=u+at$.' % (U1, U2, sf(t, 2))))
Q[-1].pop('opts')
oz = [r'$0=2.4+(0.30)t$，$t=-8.0$ s', r'$2.4=0+(-0.30)t$，$t=-8.0$ s', r'$0=2.4+(-0.30)t$，$t=8.0$ s', r'$0=2.4-\frac{1}{2}(0.30)t$，$t=16$ s']
Q[-1]['opts_zh'] = oz
Q[-1]['opts_en'] = [o.replace('，', ', ') for o in oz]
CHECK[-1] = (oz, oz[2], 'C')
Q[-1]['_c'] = (oz[2], Q[-1]['opts_en'][2])

# MC39 中：減速時某距離的速率
u, sx_tot, s1 = 20, 100, 75
a = -u * u / (2 * sx_tot)
v = math.sqrt(u * u + 2 * a * s1)
Q.append(mc(2,
    r'一架模型飛機以 20%s 着陸，然後在直跑道上以勻減速度滑行 100 m 後停下。飛機着陸後滑行了 75 m 時的速率是多少？' % U1,
    r'A model aeroplane lands at 20%s and then moves along a straight runway with uniform deceleration, stopping after 100 m. What is its speed when it has moved 75 m after landing?' % U1,
    ms(v), [ms(u * (1 - s1 / sx_tot)), ms(math.sqrt(u * u + a * s1), 3), ms(u * s1 / sx_tot)], 'A',
    r'$0=20^2+2a(100)$，$a=-2.0$%s；$v^2=20^2+2(-2.0)(75)=100$，$v=%s$%s。B：以為速率隨距離均勻減少；C：第二步漏了 2；D：把距離比例直接乘上 $u$。' % (U2, sf(v, 2), U1),
    r'$0=20^2+2a(100)$, $a=-2.0$%s; $v^2=20^2+2(-2.0)(75)=100$, $v=%s$%s. B: the speed assumed to decrease uniformly with distance; C: the 2 omitted in the second step; D: $u$ simply multiplied by the distance ratio.' % (U2, sf(v, 2), U1)))
assert sf(v, 2) == '10'

# MC40 中：停下前最後 1 秒
u, a = 30, 5.0
last = 0.5 * a * 1 ** 2
first = u * 1 - 0.5 * a
Q.append(mc(2,
    r'一部跑車以 30%s 沿直路行駛，煞車後以 5.0%s 的勻減速度停下。跑車在停下前最後 1.0 s 內移動的距離是多少？' % (U1, U2),
    r'A sports car travels along a straight road at 30%s. After braking, it stops with a uniform deceleration of 5.0%s. What distance does the car travel in the last 1.0 s before it stops?' % (U1, U2),
    m_(last), [m_(first, 3), m_(a * 1), m_(u * u / (2 * a))], 'B',
    r'把運動倒轉看：最後 1.0 s 相當於由靜止以 5.0%s 加速 1.0 s，$s=\frac{1}{2}(5.0)(1.0)^2=%s$ m（或：$t_{停}=6.0$ s，$s_{6}-s_{5}=90-87.5=2.5$ m）。A：首 1.0 s 的距離；C：漏了 $\frac{1}{2}$；D：整段煞車距離。' % (U2, sf(last, 2)),
    r'Think of the motion in reverse: the last 1.0 s is like starting from rest with 5.0%s for 1.0 s, $s=\frac{1}{2}(5.0)(1.0)^2=%s$ m (or: $t_{stop}=6.0$ s, $s_{6}-s_{5}=90-87.5=2.5$ m). A: the distance in the first 1.0 s; C: the $\frac{1}{2}$ omitted; D: the whole braking distance.' % (U2, sf(last, 2))))
Q[-1]['opts'] = [m_(first, 3), m_(last), m_(a * 1), m_(u * u / (2 * a))]

# ---------- 難 ----------
# MC41 難：PQ 中點的速率（圖）
u, v, d = 8.0, 20, 280
vm = math.sqrt((u * u + v * v) / 2)
Q.append(mc(3,
    r'一列火車沿直路軌以勻加速度行駛，先後經過訊號燈 P 和 Q，兩者相距 280 m，如圖所示。火車經過 P 和 Q 時的速率分別為 8.0%s 和 20%s。M 是 PQ 的中點。火車經過 M 時的速率是多少？' % (U1, U1),
    r'A train moves along a straight track with uniform acceleration and passes signal lights P and Q, which are 280 m apart, as shown. Its speeds at P and Q are 8.0%s and 20%s respectively. M is the mid-point of PQ. What is the speed of the train at M?' % (U1, U1),
    ms(vm, 3), [ms((u + v) / 2), ms(math.sqrt(v * v - u * u) / 1, 3), ms(math.sqrt((v * v - u * u) / 2), 3)], 'C',
    r'$a=\dfrac{20^2-8.0^2}{2(280)}=0.60$%s；$v_M^2=8.0^2+2(0.60)(140)=232$，$v_M=%s$%s。A：14%s 是時間中點的速率，不是距離中點；B、D：漏了 $u^2$ 或把 $v^2-u^2$ 錯當作 $v_M^2$。' % (U2, sf(vm, 3), U1, U1),
    r'$a=\dfrac{20^2-8.0^2}{2(280)}=0.60$%s; $v_M^2=8.0^2+2(0.60)(140)=232$, $v_M=%s$%s. A: 14%s is the speed at the mid-point in time, not in distance; B, D: $u^2$ omitted or $v^2-u^2$ wrongly taken as $v_M^2$.' % (U2, sf(vm, 3), U1, U1),
    fig=road('train', 1.3, 9.2, marks=[(2.6, 'P', '8.0 m s$^{-1}$'), (5.3, 'M', None), (8.0, 'Q', '20 m s$^{-1}$')], dims=[(2.6, 8.0, '280 m')], vlab='', dimy=-1.05)))
Q[-1]['opts'] = [ms((u + v) / 2), ms(math.sqrt(v * v - u * u), 3), ms(vm, 3), ms(math.sqrt((v * v - u * u) / 2), 3)]
assert sf(vm, 3) == '15.2'

# MC42 難：在指定時間前已停下
u, a, t = 12, 3.0, 6.0
ts = u / a
sstop = u * u / (2 * a)
Q.append(mc(3,
    r'一部電動貨車以 12%s 沿直路行駛，司機煞車後貨車以 3.0%s 的勻減速度減速，停下後不再移動。貨車在開始煞車後 6.0 s 內移動的距離是多少？' % (U1, U2),
    r'An electric truck travels along a straight road at 12%s. After the driver brakes, it decelerates uniformly at 3.0%s and does not move again after stopping. What distance does the truck travel in the 6.0 s after the brakes are applied?' % (U1, U2),
    m_(sstop), [m_(u * t - 0.5 * a * t * t), m_(u * t), m_(u * t - a * t * t / 2 + 0 if False else 36)], 'D',
    r'貨車停下所需時間 $t=\dfrac{12}{3.0}=4.0$ s，少於 6.0 s，所以 6.0 s 內的距離即煞車距離：$s=\dfrac{12^2}{2(3.0)}=%s$ m。A：直接代 $t=6.0$ s 入 $s=ut+\frac{1}{2}at^2$，得 18 m（此式假設貨車停下後倒後行駛）；B：以為勻速；C：$\frac{1}{2}ut$，誤以為 6.0 s 內一直減速至停下。' % sf(sstop, 2),
    r'The truck stops after $t=\dfrac{12}{3.0}=4.0$ s, which is less than 6.0 s, so the distance in 6.0 s is the braking distance: $s=\dfrac{12^2}{2(3.0)}=%s$ m. A: $t=6.0$ s put directly into $s=ut+\frac{1}{2}at^2$, giving 18 m (this assumes the truck reverses after stopping); B: constant speed assumed; C: $\frac{1}{2}ut$, as if it took the whole 6.0 s to stop.' % sf(sstop, 2)))
Q[-1]['opts'] = [m_(u * t - 0.5 * a * t * t), m_(u * t), m_(0.5 * u * t), m_(sstop)]
assert sf(sstop, 2) == '24' and sf(0.5 * u * t, 2) == '36'

# MC43 難：冰壺減速一半後再滑多遠
u, v1, d1 = 3.0, 1.5, 18
a = (v1 ** 2 - u ** 2) / (2 * d1)
d2 = -v1 ** 2 / (2 * a)
Q.append(mc(3,
    r'一塊冰壺在冰面上沿直線以勻減速度滑行。它滑行了 18 m 後，速率由 3.0%s 減至 1.5%s。冰壺停下前還會再滑行多遠？' % (U1, U1),
    r'A curling stone slides in a straight line on ice with uniform deceleration. After sliding 18 m, its speed has decreased from 3.0%s to 1.5%s. How much farther will it slide before it stops?' % (U1, U1),
    m_(d2), [m_(18), m_(9.0), m_(12)], 'A',
    r'$a=\dfrac{1.5^2-3.0^2}{2(18)}=-0.1875$%s；之後 $0=1.5^2+2(-0.1875)s$，$s=%s$ m。（$s\propto v^2$：剩餘距離 $=18\times\dfrac{1.5^2}{3.0^2-1.5^2}=6.0$ m。）B：以為速率減半所需距離相同；C：以為距離與速率成正比；D：以為總距離是 30 m。' % (U2, sf(d2, 2)),
    r'$a=\dfrac{1.5^2-3.0^2}{2(18)}=-0.1875$%s; then $0=1.5^2+2(-0.1875)s$, $s=%s$ m. ($s\propto v^2$: remaining distance $=18\times\dfrac{1.5^2}{3.0^2-1.5^2}=6.0$ m.) B: same distance assumed for each halving of speed; C: distance assumed proportional to speed; D: a total distance of 30 m assumed.' % (U2, sf(d2, 2))))
assert sf(d2, 2) == '6.0'

# MC44 難：連續兩段相等時間
s1, s2, T_ = 2.0, 5.0, 1.0
a = (s2 - s1) / T_ ** 2
Q.append(mc(3,
    r'一部手推車沿直軌道作勻加速運動。手推車在某 1.0 s 內移動了 2.0 m，在緊接的 1.0 s 內移動了 5.0 m。手推車的加速度是多少？',
    r'A trolley moves along a straight track with uniform acceleration. It travels 2.0 m in a certain 1.0 s and 5.0 m in the next 1.0 s. What is the acceleration of the trolley?',
    ms2(a), [ms2(a / 2), ms2(2 * a), ms2(s1 + s2)], 'B',
    r'設首段開始時速率為 $u$：$2.0=u(1.0)+\frac{1}{2}a(1.0)^2$；兩段合共 $7.0=u(2.0)+\frac{1}{2}a(2.0)^2$。解得 $a=%s$%s、$u=0.50$%s。（亦可用：兩段的平均速度 2.0 及 5.0%s 相隔 1.0 s，$a=\frac{5.0-2.0}{1.0}$。）A：多除了 2；C：多乘了 2；D：把兩段距離相加。' % (sf(a, 2), U2, U1, U1),
    r'Let $u$ be the speed at the start of the first interval: $2.0=u(1.0)+\frac{1}{2}a(1.0)^2$; both intervals together: $7.0=u(2.0)+\frac{1}{2}a(2.0)^2$. Solving, $a=%s$%s and $u=0.50$%s. (Alternatively, the average velocities 2.0 and 5.0%s occur 1.0 s apart, $a=\frac{5.0-2.0}{1.0}$.) A: divided by an extra 2; C: multiplied by an extra 2; D: the two distances added.' % (sf(a, 2), U2, U1, U1)))
Q[-1]['opts'] = [ms2(a / 2), ms2(a), ms2(2 * a), ms2(s1 + s2)]
assert abs(a - 3.0) < 1e-9

# MC45 難：二次方程兩根皆合理
u, a, sx = 5.0, -2.0, 4.0
r = roots(0.5 * a, u, -sx)
assert abs(r[0] - 1) < 1e-9 and abs(r[1] - 4) < 1e-9
Q.append(mc(3,
    r'一個冰球被打上一條很長的冰造斜坡，以 5.0%s 沿斜坡向上滑行，其加速度為 2.0%s，方向沿斜坡向下。冰球在甚麼時間位於起點沿斜坡向上 4.0 m 處？' % (U1, U2),
    r'An ice puck is hit up a long icy slope. It slides up the slope at 5.0%s with an acceleration of 2.0%s directed down the slope. At what time(s) is the puck 4.0 m up the slope from its starting point?' % (U1, U2),
    (r'$t=1.0$ s 及 $t=4.0$ s', r'$t=1.0$ s and $t=4.0$ s'),
    [(r'只有 $t=1.0$ s', r'$t=1.0$ s only'), (r'只有 $t=4.0$ s', r'$t=4.0$ s only'), (r'只有 $t=2.5$ s', r'$t=2.5$ s only')], 'C',
    r'取沿斜坡向上為正：$4.0=5.0t+\frac{1}{2}(-2.0)t^2$，即 $t^2-5.0t+4.0=0$，$t=1.0$ s 或 4.0 s。冰球在 $t=2.5$ s 到達最高點（6.25 m），然後滑回，所以上升時（1.0 s）和下滑時（4.0 s）都經過 4.0 m 處，兩根都合理。A、B：只取一根；D：2.5 s 是到達最高點的時間。',
    r'Take up the slope as positive: $4.0=5.0t+\frac{1}{2}(-2.0)t^2$, i.e. $t^2-5.0t+4.0=0$, $t=1.0$ s or 4.0 s. The puck reaches its highest point (6.25 m) at $t=2.5$ s and then slides back, so it passes the 4.0 m point on the way up (1.0 s) and on the way down (4.0 s); both roots are valid. A, B: only one root taken; D: 2.5 s is the time to reach the highest point.'))

# MC46 難：A、B、C 三點（圖）
tab, sab, tbc, sbc = 2.0, 12, 3.0, 33
# sab = u tab + a tab^2/2 ; sab+sbc = u(tab+tbc) + a(tab+tbc)^2/2
import itertools
A_ = [[tab, 0.5 * tab ** 2], [tab + tbc, 0.5 * (tab + tbc) ** 2]]
B_ = [sab, sab + sbc]
det = A_[0][0] * A_[1][1] - A_[0][1] * A_[1][0]
uA = (B_[0] * A_[1][1] - A_[0][1] * B_[1]) / det
aA = (A_[0][0] * B_[1] - B_[0] * A_[1][0]) / det
assert abs(uA - 4.0) < 1e-9 and abs(aA - 2.0) < 1e-9
Q.append(mc(3,
    r'一部汽車沿直路作勻加速運動，先後經過路標 A、B 和 C，如圖所示。AB 相距 12 m，汽車由 A 到 B 需時 2.0 s；BC 相距 33 m，由 B 到 C 需時 3.0 s。汽車的加速度是多少？',
    r'A car moves along a straight road with uniform acceleration and passes road signs A, B and C in turn, as shown. AB is 12 m and the car takes 2.0 s to go from A to B; BC is 33 m and it takes 3.0 s to go from B to C. What is the acceleration of the car?',
    ms2(aA), [ms2(1.0), ms2(5.0 / 3, 2), ms2(5.0)], 'D',
    r'設 A 點速率為 $u$。A→B：$12=2.0u+\frac{1}{2}a(2.0)^2$；A→C：$45=5.0u+\frac{1}{2}a(5.0)^2$。解得 $u=4.0$%s、$a=%s$%s。（或：AB 平均速度 6.0%s 在 $t=1.0$ s，BC 平均速度 11%s 在 $t=3.5$ s，$a=\frac{11-6.0}{2.5}$。）A：誤以為兩個平均速度相隔 5.0 s；B：誤以為相隔 3.0 s；C：只計速度差 $11-6.0$。' % (U1, sf(aA, 2), U2, U1, U1),
    r'Let $u$ be the speed at A. A→B: $12=2.0u+\frac{1}{2}a(2.0)^2$; A→C: $45=5.0u+\frac{1}{2}a(5.0)^2$. Solving, $u=4.0$%s and $a=%s$%s. (Or: the average velocity 6.0%s on AB occurs at $t=1.0$ s and 11%s on BC at $t=3.5$ s, $a=\frac{11-6.0}{2.5}$.) A: the two average velocities wrongly taken as 5.0 s apart; B: taken as 3.0 s apart; C: only the velocity difference $11-6.0$.' % (U1, sf(aA, 2), U2, U1, U1),
    **figs(lambda L: road('car', 0.9, 9.6, marks=[(1.8, 'A', None), (4.2, 'B', None), (8.8, 'C', None)],
                          dims=[(1.8, 4.2, '12 m'), (4.2, 8.8, '33 m')], vlab='')[:-len(END)] +
           ''.join(r'\node[below,inner sep=2pt] at (%.2f,-1.55) {%s};' % (x, tx) for x, tx in [(3.0, {'zh': '需時 2.0 s', 'en': 'takes 2.0 s'}[L]), (6.5, {'zh': '需時 3.0 s', 'en': 'takes 3.0 s'}[L])]) + END)))
Q[-1]['opts'] = [ms2(1.0), ms2(5.0 / 3, 2), ms2(5.0), ms2(aA)]
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('A：誤以為兩個平均速度相隔 5.0 s', 'A：誤以為兩個平均速度相隔 5.0 s（$\\frac{11-6.0}{5.0}$）')
Q[-1]['why_en'] = Q[-1]['why_en'].replace('A: the two average velocities wrongly taken as 5.0 s apart', 'A: the two average velocities wrongly taken as 5.0 s apart ($\\frac{11-6.0}{5.0}$)')

# MC47 難：連續 1 s 的煞車距離求 u
s1, s2 = 19, 15
a = s2 - s1
u = s1 - 0.5 * a
assert u == 21
Q.append(mc(3,
    r'一部汽車煞車後沿直路作勻減速運動。在開始煞車後的第 1 秒內，汽車移動了 19 m；在第 2 秒內移動了 15 m。汽車開始煞車時的速率是多少？',
    r'A car decelerates uniformly along a straight road after braking. In the 1st second after braking starts it travels 19 m, and in the 2nd second it travels 15 m. What was its speed when braking started?',
    ms(u), [ms(19), ms(17), ms(23)], 'A',
    r'$a=\dfrac{15-19}{(1.0)^2}=-4.0$%s。第 1 秒：$19=u(1.0)+\frac{1}{2}(-4.0)(1.0)^2$，$u=%s$%s。B：19%s 只是第 1 秒的平均速度；C：兩秒的平均速度；D：$u=19+4.0$，加速度項漏了 $\frac{1}{2}$。' % (U2, sf(u, 2), U1, U1),
    r'$a=\dfrac{15-19}{(1.0)^2}=-4.0$%s. 1st second: $19=u(1.0)+\frac{1}{2}(-4.0)(1.0)^2$, $u=%s$%s. B: 19%s is only the average velocity in the 1st second; C: the average velocity over the two seconds; D: $u=19+4.0$, the $\frac{1}{2}$ omitted.' % (U2, sf(u, 2), U1, U1)))

# MC48 難：減速至停下的比例（判斷）
Q.append(mc(3,
    r'一個物體以初速 $u$ 沿直線作勻減速運動，經時間 $T$ 後停下，期間移動了距離 $D$。以下哪些陳述是正確的？\\(1) 在 $t=\frac{T}{2}$ 時，物體的速率是 $\frac{u}{2}$。\\(2) 在首 $\frac{T}{2}$ 內，物體移動了 $\frac{3D}{4}$。\\(3) 物體移動了 $\frac{D}{2}$ 時，速率是 $\frac{u}{\sqrt{2}}$。',
    r'An object with initial speed $u$ moves in a straight line with uniform deceleration and stops after time $T$, travelling a distance $D$. Which of the following statements are correct?\\(1) At $t=\frac{T}{2}$, the speed of the object is $\frac{u}{2}$.\\(2) In the first $\frac{T}{2}$, the object travels $\frac{3D}{4}$.\\(3) When the object has travelled $\frac{D}{2}$, its speed is $\frac{u}{\sqrt{2}}$.',
    st('123'), [st('1'), st('12'), st('13')], 'B',
    r'(1) $v=u+at$，速率隨時間均勻減少，正確。(2) 首 $\frac{T}{2}$ 的平均速率 $\frac{u+u/2}{2}=\frac{3u}{4}$，距離 $\frac{3u}{4}\cdot\frac{T}{2}=\frac{3}{4}\left(\frac{uT}{2}\right)=\frac{3D}{4}$，正確。(3) $v^2=u^2-2|a|\cdot\frac{D}{2}=u^2-\frac{u^2}{2}$，$v=\frac{u}{\sqrt{2}}$，正確。',
    r'(1) $v=u+at$: the speed decreases uniformly with time, correct. (2) The average speed in the first $\frac{T}{2}$ is $\frac{u+u/2}{2}=\frac{3u}{4}$, so the distance is $\frac{3u}{4}\cdot\frac{T}{2}=\frac{3}{4}\left(\frac{uT}{2}\right)=\frac{3D}{4}$, correct. (3) $v^2=u^2-2|a|\cdot\frac{D}{2}=u^2-\frac{u^2}{2}$, $v=\frac{u}{\sqrt{2}}$, correct.'))
Q[-1]['opts_zh'] = [st('1')[0], st('123')[0], st('12')[0], st('13')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('123')[1], st('12')[1], st('13')[1]]

# MC49 難：磁浮列車二次方程
u, a, sx = 12, 0.50, 500
t = roots(0.5 * a, u, -sx)[1]
Q.append(mc(3,
    r'一列磁浮列車以 12%s 經過一個訊號站後，以 0.50%s 的勻加速度沿直路軌行駛。列車經過訊號站後行駛 500 m 需時多久？' % (U1, U2),
    r'A maglev train passes a signal station at 12%s and then moves along a straight track with a uniform acceleration of 0.50%s. How long does it take the train to travel 500 m beyond the signal station?' % (U1, U2),
    s_(t, 3), [s_(sx / u, 3), s_(math.sqrt(2 * sx / a), 3), s_(roots(a, u, -sx)[1], 3)], 'C',
    r'$500=12t+\frac{1}{2}(0.50)t^2$，即 $0.25t^2+12t-500=0$，$t=\dfrac{-12+\sqrt{12^2+4(0.25)(500)}}{2(0.25)}=%s$ s（負根不合）。A：以為勻速；B：漏了 $u$；D：漏了 $\frac{1}{2}$。' % sf(t, 3),
    r'$500=12t+\frac{1}{2}(0.50)t^2$, i.e. $0.25t^2+12t-500=0$, $t=\dfrac{-12+\sqrt{12^2+4(0.25)(500)}}{2(0.25)}=%s$ s (the negative root rejected). A: constant speed assumed; B: $u$ ignored; D: the $\frac{1}{2}$ omitted.' % sf(t, 3)))
Q[-1]['opts'] = [s_(sx / u, 3), s_(math.sqrt(2 * sx / a), 3), s_(t, 3), s_(roots(a, u, -sx)[1], 3)]

# MC50 難：只知 v、s、t 求減速度
v, sx, t = 4.0, 45, 5.0
a = 2 * (v * t - sx) / t ** 2
Q.append(mc(3,
    r'一艘快速渡輪駛近碼頭時沿直線作勻減速運動。它在 5.0 s 內航行了 45 m，在這 5.0 s 末的速率為 4.0%s。渡輪減速度的量值是多少？' % U1,
    r'A fast ferry approaching a pier moves in a straight line with uniform deceleration. It travels 45 m in 5.0 s and its speed at the end of the 5.0 s is 4.0%s. What is the magnitude of the deceleration of the ferry?' % U1,
    ms2(-a), [ms2(2 * sx / t ** 2), ms2((sx - v * t) / t ** 2), ms2(0.8)], 'D',
    r'$u=\dfrac{2s}{t}-v=\dfrac{2(45)}{5.0}-4.0=14$%s；$a=\dfrac{v-u}{t}=\dfrac{4.0-14}{5.0}=-%s$%s，量值 %s%s。A：$\frac{2s}{t^2}$，以為由靜止開始；B：漏了 $\frac{1}{2}$；C：$\frac{v}{t}$，以為渡輪由靜止加速。' % (U1, sf(-a, 2), U2, sf(-a, 2), U2),
    r'$u=\dfrac{2s}{t}-v=\dfrac{2(45)}{5.0}-4.0=14$%s; $a=\dfrac{v-u}{t}=\dfrac{4.0-14}{5.0}=-%s$%s, magnitude %s%s. A: $\frac{2s}{t^2}$, as if starting from rest; B: the $\frac{1}{2}$ omitted; C: $\frac{v}{t}$, as if accelerating from rest.' % (U1, sf(-a, 2), U2, sf(-a, 2), U2)))
assert abs(-a - 2.0) < 1e-9

# =====================================================================
# SQ（30 題）
# =====================================================================
# SQ1 易：交通燈前開出（圖）
a, t = 2.5, 6.0
v = a * t; sx = 0.5 * a * t * t
Q.append(sq(1,
    r'一部汽車停在停車線前。燈號轉綠時，汽車由靜止開始以 2.5%s 的勻加速度沿直路行駛 6.0 s，如圖所示。' % U2,
    r'A car is at rest at a stop line. When the light turns green, the car starts from rest and moves along a straight road with a uniform acceleration of 2.5%s for 6.0 s, as shown.' % U2,
    [P(1, 2, r'寫出這段運動中的 $u$、$a$ 和 $t$。', r'Write down $u$, $a$ and $t$ for this motion.',
       r'$u=0$，$a=2.5$%s，$t=6.0$ s \quad 1' % U2, r'$u=0$, $a=2.5$%s, $t=6.0$ s \quad 1' % U2, '1'),
     P(2, 2, r'求汽車在 6.0 s 末的速率。', r'Find the speed of the car at the end of the 6.0 s.',
       r'$v=u+at=0+(2.5)(6.0)$ \quad 1M\\$=%s$%s \quad 1A' % (sf(v, 2), U1), r'$v=u+at=0+(2.5)(6.0)$ \quad 1M\\$=%s$%s \quad 1A' % (sf(v, 2), U1), '1M+1A'),
     P(2, 2, r'求汽車在這 6.0 s 內移動的距離。', r'Find the distance travelled by the car in the 6.0 s.',
       r'$s=ut+\frac{1}{2}at^2=\frac{1}{2}(2.5)(6.0)^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 2), r'$s=ut+\frac{1}{2}at^2=\frac{1}{2}(2.5)(6.0)^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 2), '1M+1A')],
    **figs(lambda L: road('car', 1.2, 8.5, marks=[(1.95, None, {'zh': '停車線', 'en': 'stop line'}[L])], vlab='2.5 m s$^{-2}$', mh=1.0))))

# SQ2 易：數據表（手推車）
ts = [0, 1.0, 2.0, 3.0, 4.0]
vs = [0.40, 0.70, 1.00, 1.30, 1.60]
a = 0.30
sx = 0.5 * (0.40 + 1.60) * 4.0
Q.append(sq(1,
    r'一部手推車沿一條直斜道滾下。下表顯示手推車在不同時間 $t$ 的速度 $v$。',
    r'A trolley runs down a straight runway. The table shows its velocity $v$ at different times $t$.',
    [P(1, 2, r'根據表中數據，說明手推車作勻加速運動。', r'Using the data, explain why the trolley has uniform acceleration.',
       r'每 1.0 s 速度都增加 0.30%s（相同），所以加速度不變 \quad 1' % U1, r'The velocity increases by the same amount, 0.30%s, every 1.0 s, so the acceleration is constant \quad 1' % U1, '1'),
     P(2, 2, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
       r'$a=\dfrac{v-u}{t}=\dfrac{1.60-0.40}{4.0}$ \quad 1M\\$=%s$%s \quad 1A' % (sf(a, 2), U2), r'$a=\dfrac{v-u}{t}=\dfrac{1.60-0.40}{4.0}$ \quad 1M\\$=%s$%s \quad 1A' % (sf(a, 2), U2), '1M+1A'),
     P(2, 2, r'求手推車由 $t=0$ 至 $t=4.0$ s 移動的距離。', r'Find the distance travelled by the trolley from $t=0$ to $t=4.0$ s.',
       r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(0.40+1.60)(4.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 2), r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(0.40+1.60)(4.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 2), '1M+1A')],
    **tfigs([('$t$ / s', ['0', '1.0', '2.0', '3.0', '4.0']), ('$v$ / m s$^{-1}$', ['0.40', '0.70', '1.00', '1.30', '1.60'])],
            [('$t$ / s', ['0', '1.0', '2.0', '3.0', '4.0']), ('$v$ / m s$^{-1}$', ['0.40', '0.70', '1.00', '1.30', '1.60'])])))

# SQ3 易：渡輪泊岸
u, sx = 5.0, 50
a = -u * u / (2 * sx); t = 2 * sx / u
Q.append(sq(1,
    r'一艘小輪以 5.0%s 沿直線駛向碼頭，船長關掉引擎後，小輪以勻減速度航行 50 m 後剛好停在碼頭旁。取小輪的運動方向為正。' % U1,
    r'A small ferry sails in a straight line towards a pier at 5.0%s. After the captain switches off the engine, the ferry moves 50 m with uniform deceleration and just stops beside the pier. Take the direction of motion as positive.' % U1,
    [P(2, 2, r'求小輪的加速度。', r'Find the acceleration of the ferry.',
       r'$v^2=u^2+2as$：$0=5.0^2+2a(50)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2), r'$v^2=u^2+2as$: $0=5.0^2+2a(50)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2), '1M+1A'),
     P(1, 2, r'解釋為何 (a) 的答案是負數。', r'Explain why the answer to (a) is negative.',
       r'加速度的方向與運動方向（正方向）相反，小輪在減速 \quad 1', r'The acceleration is opposite to the direction of motion (the positive direction); the ferry is slowing down \quad 1', '1'),
     P(2, 2, r'求小輪關掉引擎後到停下所需的時間。', r'Find the time taken for the ferry to stop after the engine is switched off.',
       r'$s=\frac{1}{2}(u+v)t$：$50=\frac{1}{2}(5.0+0)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), r'$s=\frac{1}{2}(u+v)t$: $50=\frac{1}{2}(5.0+0)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), '1M+1A')]))

# SQ4 易：斜槽滾下（圖）
sx, t = 1.5, 2.0
a = 2 * sx / t ** 2; v = a * t
Q.append(sq(1,
    r'一個小球由一條長 1.5 m 的直斜槽頂部由靜止釋放，以勻加速度滾下，2.0 s 後到達底部，如圖所示。',
    r'A small ball is released from rest at the top of a straight inclined groove of length 1.5 m. It rolls down with uniform acceleration and reaches the bottom after 2.0 s, as shown.',
    [P(2, 2, r'求小球的加速度。', r'Find the acceleration of the ball.',
       r'$s=ut+\frac{1}{2}at^2$：$1.5=0+\frac{1}{2}a(2.0)^2$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2), r'$s=ut+\frac{1}{2}at^2$: $1.5=0+\frac{1}{2}a(2.0)^2$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2), '1M+1A'),
     P(2, 2, r'求小球到達底部時的速率。', r'Find the speed of the ball when it reaches the bottom.',
       r'$v=u+at=0+(%s)(2.0)$ \quad 1M\\$=%s$%s（或 $s=\frac{1}{2}(u+v)t$） \quad 1A' % (sf(a, 2), sf(v, 2), U1), r'$v=u+at=0+(%s)(2.0)$ \quad 1M\\$=%s$%s (or $s=\frac{1}{2}(u+v)t$) \quad 1A' % (sf(a, 2), sf(v, 2), U1), '1M+1A'),
     P(1, 2, r'一名學生說：「小球的平均速率是 $\frac{1.5}{2.0}=0.75$%s，所以它到達底部時的速率也是 0.75%s。」指出他的錯誤。' % (U1, U1),
       r'A student says, "The average speed of the ball is $\frac{1.5}{2.0}=0.75$%s, so its speed at the bottom is also 0.75%s." Point out the mistake.' % (U1, U1),
       r'小球在加速，末速率是平均速率的 2 倍（$\frac{u+v}{2}=0.75$，$u=0$），即 1.5%s，不等於平均速率 \quad 1' % U1, r'The ball is accelerating; its final speed is twice the average speed ($\frac{u+v}{2}=0.75$ with $u=0$), i.e. 1.5%s, not equal to the average speed \quad 1' % U1, '1')],
    **figs(slope, 20, 6.0, obj='ball', at='top', slen='1.5 m', toplab={'zh': '由靜止釋放', 'en': 'released from rest'})))

# SQ5 易：km/h 的士
u, v, t = 36 / 3.6, 72 / 3.6, 8.0
a = (v - u) / t; sx = 0.5 * (u + v) * t
Q.append(sq(1,
    r'一部的士在高速公路的直路段上以勻加速度行駛，速率在 8.0 s 內由 36 km h$^{-1}$ 增至 72 km h$^{-1}$。',
    r'A taxi moves with uniform acceleration along a straight section of a highway. Its speed increases from 36 km h$^{-1}$ to 72 km h$^{-1}$ in 8.0 s.',
    [P(1, 2, r'把 36 km h$^{-1}$ 及 72 km h$^{-1}$ 換算為 m s$^{-1}$。', r'Convert 36 km h$^{-1}$ and 72 km h$^{-1}$ into m s$^{-1}$.',
       r'10%s 及 20%s \quad 1' % (U1, U1), r'10%s and 20%s \quad 1' % (U1, U1), '1'),
     P(2, 2, r'求的士的加速度。', r'Find the acceleration of the taxi.',
       r'$a=\dfrac{v-u}{t}=\dfrac{20-10}{8.0}$ \quad 1M\\$=%s$%s \quad 1A' % (sf(a, 3), U2), r'$a=\dfrac{v-u}{t}=\dfrac{20-10}{8.0}$ \quad 1M\\$=%s$%s \quad 1A' % (sf(a, 3), U2), '1M+1A'),
     P(2, 2, r'求的士在這 8.0 s 內移動的距離。', r'Find the distance travelled by the taxi in the 8.0 s.',
       r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(10+20)(8.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 3), r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(10+20)(8.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 3), '1M+1A')]))

# SQ6 易：雪橇
u, a = 6.0, -1.2
t = -u / a; sx = -u * u / (2 * a); v10 = math.sqrt(u * u + 2 * a * 10)
Q.append(sq(1,
    r'一個小童坐在雪橇上，以 6.0%s 滑上一片平坦的雪地，之後以 1.2%s 的勻減速度沿直線滑行。' % (U1, U2),
    r'A child on a sledge slides onto a flat area of snow at 6.0%s and then moves in a straight line with a uniform deceleration of 1.2%s.' % (U1, U2),
    [P(2, 2, r'求雪橇停下所需的時間。', r'Find the time taken for the sledge to stop.',
       r'$v=u+at$：$0=6.0+(-1.2)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), r'$v=u+at$: $0=6.0+(-1.2)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), '1M+1A'),
     P(2, 2, r'求雪橇在雪地上滑行的距離。', r'Find the distance the sledge slides on the snow.',
       r'$v^2=u^2+2as$：$0=6.0^2+2(-1.2)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(sx, 2), r'$v^2=u^2+2as$: $0=6.0^2+2(-1.2)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(sx, 2), '1M+1A'),
     P(2, 2, r'求雪橇滑行了 10 m 時的速率。', r'Find the speed of the sledge when it has slid 10 m.',
       r'$v^2=6.0^2+2(-1.2)(10)=12$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(v10, 3), U1), r'$v^2=6.0^2+2(-1.2)(10)=12$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(v10, 3), U1), '1M+1A')]))

# SQ7 易：氣墊導軌光閘（圖）
u, v, d = 0.30, 0.75, 0.42
a = (v * v - u * u) / (2 * d); t = 2 * d / (u + v)
Q.append(sq(1,
    r'一部滑車在稍為傾斜的氣墊導軌上以勻加速度運動，先後經過光閘 X 和 Y，如圖所示。兩光閘相距 0.42 m。滑車經過 X 和 Y 時的速率分別為 0.30%s 和 0.75%s。' % (U1, U1),
    r'A glider moves with uniform acceleration on a slightly tilted air track and passes light gates X and Y in turn, as shown. The gates are 0.42 m apart. The speeds of the glider at X and Y are 0.30%s and 0.75%s respectively.' % (U1, U1),
    [P(2, 2, r'求滑車的加速度。', r'Find the acceleration of the glider.',
       r'$v^2=u^2+2as$：$0.75^2=0.30^2+2a(0.42)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 3), U2), r'$v^2=u^2+2as$: $0.75^2=0.30^2+2a(0.42)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 3), U2), '1M+1A'),
     P(2, 2, r'求滑車由 X 到 Y 所需的時間。', r'Find the time taken by the glider to go from X to Y.',
       r'$s=\frac{1}{2}(u+v)t$：$0.42=\frac{1}{2}(0.30+0.75)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), r'$s=\frac{1}{2}(u+v)t$: $0.42=\frac{1}{2}(0.30+0.75)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), '1M+1A'),
     P(1, 2, r'為甚麼這個實驗要用氣墊導軌？', r'Why is an air track used in this experiment?',
       r'減少摩擦，令滑車的加速度保持不變（只由導軌的傾斜決定） \quad 1', r'To reduce friction so that the acceleration of the glider stays constant (determined only by the tilt) \quad 1', '1')],
    **figs(airtrack, dlab='0.42 m')))
assert sf(a, 3) == '0.563'

# SQ8 易：選公式
Q.append(sq(1,
    r'以下各情況中的物體都沿直線作勻加速運動。每一題寫出題目沒有提及、亦不需要求的物理量，以及應選用的一條方程（$v=u+at$、$s=ut+\frac{1}{2}at^2$、$v^2=u^2+2as$ 或 $s=\frac{1}{2}(u+v)t$），然後算出答案。',
    r'In each case below, the object moves in a straight line with uniform acceleration. For each, state the quantity that is neither given nor required, and the one equation ($v=u+at$, $s=ut+\frac{1}{2}at^2$, $v^2=u^2+2as$ or $s=\frac{1}{2}(u+v)t$) that should be used. Then calculate the answer.',
    [P(2, 2, r'一部郵車以 4.0%s 開始加速，加速度為 1.5%s，求它行駛 20 m 後的速率。' % (U1, U2), r'A mail van starts accelerating at 4.0%s with acceleration 1.5%s. Find its speed after travelling 20 m.' % (U1, U2),
       r'沒有 $t$；用 $v^2=u^2+2as$ \quad 1\\$v^2=4.0^2+2(1.5)(20)=76$，$v=%s$%s \quad 1A' % (sf(math.sqrt(76), 3), U1), r'$t$ is absent; use $v^2=u^2+2as$ \quad 1\\$v^2=4.0^2+2(1.5)(20)=76$, $v=%s$%s \quad 1A' % (sf(math.sqrt(76), 3), U1), '1+1A'),
     P(2, 2, r'一部吊車由 1.0%s 均勻加速至 3.0%s，期間移動了 6.0 m，求所需時間。' % (U1, U1), r'A crane hook speeds up uniformly from 1.0%s to 3.0%s while moving 6.0 m. Find the time taken.' % (U1, U1),
       r'沒有 $a$；用 $s=\frac{1}{2}(u+v)t$ \quad 1\\$6.0=\frac{1}{2}(1.0+3.0)t$，$t=3.0$ s \quad 1A', r'$a$ is absent; use $s=\frac{1}{2}(u+v)t$ \quad 1\\$6.0=\frac{1}{2}(1.0+3.0)t$, $t=3.0$ s \quad 1A', '1+1A'),
     P(2, 2, r'一部玩具車由靜止以 0.40%s 加速 5.0 s，求它移動的距離。' % U2, r'A toy car accelerates from rest at 0.40%s for 5.0 s. Find the distance it travels.' % U2,
       r'沒有 $v$；用 $s=ut+\frac{1}{2}at^2$ \quad 1\\$s=\frac{1}{2}(0.40)(5.0)^2=5.0$ m \quad 1A', r'$v$ is absent; use $s=ut+\frac{1}{2}at^2$ \quad 1\\$s=\frac{1}{2}(0.40)(5.0)^2=5.0$ m \quad 1A', '1+1A')]))

# SQ9 易：電車
a, t = 0.80, 10
v = a * t; sx = 0.5 * a * t * t; vav = sx / t
Q.append(sq(1,
    r'一部電車由車站由靜止開出，以 0.80%s 的勻加速度沿直路軌行駛 10 s。' % U2,
    r'A tram starts from rest at a stop and moves along a straight track with a uniform acceleration of 0.80%s for 10 s.' % U2,
    [P(2, 2, r'求電車在 10 s 末的速率。', r'Find the speed of the tram at the end of 10 s.',
       r'$v=0+(0.80)(10)$ \quad 1M\\$=%s$%s \quad 1A' % (sf(v, 2), U1), r'$v=0+(0.80)(10)$ \quad 1M\\$=%s$%s \quad 1A' % (sf(v, 2), U1), '1M+1A'),
     P(2, 2, r'求電車在這 10 s 內移動的距離。', r'Find the distance travelled by the tram in the 10 s.',
       r'$s=\frac{1}{2}(0.80)(10)^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 2), r'$s=\frac{1}{2}(0.80)(10)^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 2), '1M+1A'),
     P(1, 2, r'求電車在這 10 s 內的平均速度。', r'Find the average velocity of the tram in the 10 s.',
       r'$\dfrac{40}{10}=%s$%s（方向沿電車的運動方向） \quad 1A' % (sf(vav, 2), U1), r'$\dfrac{40}{10}=%s$%s (in the direction of motion) \quad 1A' % (sf(vav, 2), U1), '1A')]))

# ---------- SQ 中 ----------
# SQ10 中：黃燈前煞車（圖）
u, D, amax = 15, 25, 4.0
smin = u * u / (2 * amax); areq = u * u / (2 * D); treq = 2 * D / u
Q.append(sq(2,
    r'一部汽車以 15%s 沿直路行駛。燈號轉為黃色時，汽車的車頭與停車線相距 25 m，如圖所示。司機立即煞車。這部汽車煞車時最大的減速度為 4.0%s。（略去司機的反應時間。）' % (U1, U2),
    r'A car travels along a straight road at 15%s. When the traffic light turns amber, the front of the car is 25 m from the stop line, as shown. The driver brakes at once. The maximum deceleration of the car is 4.0%s. (Ignore the reaction time of the driver.)' % (U1, U2),
    [P(2, 2, r'求以最大減速度煞車時的煞車距離。', r'Find the braking distance with the maximum deceleration.',
       r'$0=15^2+2(-4.0)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(smin, 3), r'$0=15^2+2(-4.0)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(smin, 3), '1M+1A'),
     P(1, 2, r'汽車能否在停車線前停下？解釋你的答案。', r'Can the car stop before the stop line? Explain your answer.',
       r'不能，最短煞車距離 %s m 大於 25 m \quad 1' % sf(smin, 3), r'No, the shortest braking distance %s m is greater than 25 m \quad 1' % sf(smin, 3), '1'),
     P(2, 2, r'汽車要剛好在停車線停下，減速度最少要多大？', r'What minimum deceleration is needed for the car to stop just at the stop line?',
       r'$0=15^2+2a(25)$ \quad 1M\\$|a|=%s$%s \quad 1A' % (sf(areq, 2), U2), r'$0=15^2+2a(25)$ \quad 1M\\$|a|=%s$%s \quad 1A' % (sf(areq, 2), U2), '1M+1A'),
     P(1, 2, r'在 (c) 的情況下，汽車煞車需時多久？', r'In the case of (c), how long does the car take to stop?',
       r'$t=\dfrac{2s}{u+v}=\dfrac{2(25)}{15}=%s$ s \quad 1A' % sf(treq, 3), r'$t=\dfrac{2s}{u+v}=\dfrac{2(25)}{15}=%s$ s \quad 1A' % sf(treq, 3), '1A')],
    **figs(lambda L: road('car', 1.0, 9.0, marks=[(1.6, None, None), (7.6, {'zh': '停車線', 'en': 'stop line'}[L], None)], dims=[(1.6, 7.6, '25 m')], vlab='15 m s$^{-1}$', mh=1.0))))
assert sf(smin, 3) == '28.1'

# SQ11 中：go-kart 二次方程
u, a, sx = 4.0, 2.0, 60
t = roots(0.5 * a, u, -sx)[1]; v = u + a * t
Q.append(sq(2,
    r'一部小型賽車以 4.0%s 經過直路賽道上的一支旗，然後以 2.0%s 的勻加速度前進。' % (U1, U2),
    r'A go-kart passes a flag on a straight section of track at 4.0%s and then moves on with a uniform acceleration of 2.0%s.' % (U1, U2),
    [P(1, 2, r'設賽車經過旗後 $t$ 秒移動了 60 m，寫出 $t$ 所滿足的方程。', r'The go-kart has travelled 60 m at time $t$ after passing the flag. Write down an equation satisfied by $t$.',
       r'$60=4.0t+\frac{1}{2}(2.0)t^2$，即 $t^2+4.0t-60=0$ \quad 1', r'$60=4.0t+\frac{1}{2}(2.0)t^2$, i.e. $t^2+4.0t-60=0$ \quad 1', '1'),
     P(2, 3, r'解方程求 $t$，並說明為何捨去其中一個根。', r'Solve the equation for $t$ and explain why one root is rejected.',
       r'$(t+10)(t-6.0)=0$，$t=6.0$ s \quad 1A\\$t=-10$ s 是負數，在賽車經過旗之前，不合理 \quad 1', r'$(t+10)(t-6.0)=0$, $t=6.0$ s \quad 1A\\$t=-10$ s is negative (before passing the flag), so it is rejected \quad 1', '1A+1'),
     P(2, 2, r'求賽車此時的速率。', r'Find the speed of the go-kart at this moment.',
       r'$v=u+at=4.0+(2.0)(6.0)$ \quad 1M\\$=%s$%s \quad 1A' % (sf(v, 2), U1), r'$v=u+at=4.0+(2.0)(6.0)$ \quad 1M\\$=%s$%s \quad 1A' % (sf(v, 2), U1), '1M+1A')]))
assert abs(t - 6) < 1e-9

# SQ12 中：斜面上滑後滑回（圖）
u, a = 8.0, -2.5
ttop = -u / a; smax = -u * u / (2 * a); v5 = u + a * 5; s5 = u * 5 + 0.5 * a * 25
Q.append(sq(2,
    r'一個木塊在斜面底部以 8.0%s 被推上一個很長的光滑斜面，如圖所示。木塊的加速度為 2.5%s，方向沿斜面向下。取沿斜面向上為正。' % (U1, U2),
    r'A block is given a speed of 8.0%s at the bottom of a long smooth inclined plane and slides up the plane, as shown. The acceleration of the block is 2.5%s down the plane. Take up the plane as positive.' % (U1, U2),
    [P(2, 2, r'求木塊到達最高點所需的時間。', r'Find the time taken for the block to reach its highest point.',
       r'$0=8.0+(-2.5)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(ttop, 2), r'$0=8.0+(-2.5)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(ttop, 2), '1M+1A'),
     P(2, 2, r'求木塊沿斜面上升的最大距離。', r'Find the maximum distance travelled by the block up the plane.',
       r'$0=8.0^2+2(-2.5)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(smax, 3), r'$0=8.0^2+2(-2.5)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(smax, 3), '1M+1A'),
     P(2, 2, r'求木塊在 $t=5.0$ s 時的速度。', r'Find the velocity of the block at $t=5.0$ s.',
       r'$v=8.0+(-2.5)(5.0)=%s$%s \quad 1M\\即沿斜面向下 %s \quad 1A' % (sf(v5, 2), U1, ms(-v5)), r'$v=8.0+(-2.5)(5.0)=%s$%s \quad 1M\\i.e. %s down the plane \quad 1A' % (sf(v5, 2), U1, ms(-v5)), '1M+1A'),
     P(2, 2, r'求木塊在 $t=5.0$ s 時相對起點的位移。', r'Find the displacement of the block from its starting point at $t=5.0$ s.',
       r'$s=(8.0)(5.0)+\frac{1}{2}(-2.5)(5.0)^2$ \quad 1M\\$=%s$ m，即沿斜面向上 %s m \quad 1A' % (sf(s5, 3), sf(s5, 3)), r'$s=(8.0)(5.0)+\frac{1}{2}(-2.5)(5.0)^2$ \quad 1M\\$=%s$ m, i.e. %s m up the plane \quad 1A' % (sf(s5, 3), sf(s5, 3)), '1M+1A')],
    **figs(slope, 15, 7.0, obj='block', at='bottom', ulab='8.0 m s$^{-1}$')))

# SQ13 中：s–t 數據表，s ∝ t^2
ts = [0.5, 1.0, 1.5, 2.0]
a = 0.36
ss = [0.5 * a * x * x for x in ts]
Q.append(sq(2,
    r'一部手推車在 $t=0$ 時由靜止釋放，沿直斜道滾下。下表顯示手推車在不同時間 $t$ 由起點移動的距離 $s$。',
    r'A trolley is released from rest at $t=0$ and runs down a straight runway. The table shows the distance $s$ travelled from the starting point at different times $t$.',
    [P(2, 3, r'計算每組數據的 $\dfrac{s}{t^2}$，並由此說明手推車作勻加速運動。', r'Calculate $\dfrac{s}{t^2}$ for each set of data and hence show that the trolley has uniform acceleration.',
       r'$\dfrac{s}{t^2}$ 都是 0.18 m s$^{-2}$ \quad 1\\$s=\frac{1}{2}at^2$，$\frac{s}{t^2}=\frac{a}{2}$ 不變，所以 $a$ 不變 \quad 1', r'$\dfrac{s}{t^2}$ is 0.18 m s$^{-2}$ in every case \quad 1\\$s=\frac{1}{2}at^2$, so $\frac{s}{t^2}=\frac{a}{2}$ is constant, i.e. $a$ is constant \quad 1', '1+1'),
     P(1, 2, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
       r'$a=2(0.18)=%s$%s \quad 1A' % (sf(a, 2), U2), r'$a=2(0.18)=%s$%s \quad 1A' % (sf(a, 2), U2), '1A'),
     P(2, 2, r'預測手推車在 $t=3.0$ s 時由起點移動的距離及速率。（假設斜道足夠長。）', r'Predict the distance travelled from the start and the speed of the trolley at $t=3.0$ s. (Assume the runway is long enough.)',
       r'$s=\frac{1}{2}(0.36)(3.0)^2=%s$ m \quad 1A\\$v=(0.36)(3.0)=%s$%s \quad 1A' % (sf(0.5 * a * 9, 3), sf(a * 3, 3), U1), r'$s=\frac{1}{2}(0.36)(3.0)^2=%s$ m \quad 1A\\$v=(0.36)(3.0)=%s$%s \quad 1A' % (sf(0.5 * a * 9, 3), sf(a * 3, 3), U1), '1A+1A')],
    **tfigs([('$t$ / s', ['0.5', '1.0', '1.5', '2.0']), ('$s$ / m', [sf(x, 3) if x >= 0.1 else '%.3f' % x for x in ss])],
            [('$t$ / s', ['0.5', '1.0', '1.5', '2.0']), ('$s$ / m', [sf(x, 3) if x >= 0.1 else '%.3f' % x for x in ss])])))
assert [('%.3f' % x) for x in ss] == ['0.045', '0.180', '0.405', '0.720']

# SQ14 中：地鐵經過 P、Q（圖）
u, v, t = 6.0, 18, 24
a = (v - u) / t; d = 0.5 * (u + v) * t; vm = math.sqrt((u * u + v * v) / 2)
Q.append(sq(2,
    r'一列地鐵列車沿直路軌以勻加速度行駛，先後經過隧道內的標記 P 和 Q，如圖所示。列車經過 P 和 Q 時的速率分別為 6.0%s 和 18%s，由 P 到 Q 需時 24 s。' % (U1, U1),
    r'An MTR train moves along a straight track in a tunnel with uniform acceleration and passes markers P and Q in turn, as shown. Its speeds at P and Q are 6.0%s and 18%s respectively, and it takes 24 s to go from P to Q.' % (U1, U1),
    [P(2, 2, r'求列車的加速度。', r'Find the acceleration of the train.',
       r'$a=\dfrac{18-6.0}{24}$ \quad 1M\\$=%s$%s \quad 1A' % (sf(a, 2), U2), r'$a=\dfrac{18-6.0}{24}$ \quad 1M\\$=%s$%s \quad 1A' % (sf(a, 2), U2), '1M+1A'),
     P(2, 2, r'求 P 和 Q 之間的距離。', r'Find the distance between P and Q.',
       r'$s=\frac{1}{2}(6.0+18)(24)$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), r'$s=\frac{1}{2}(6.0+18)(24)$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), '1M+1A'),
     P(2, 3, r'一名學生說：「列車在 PQ 中點的速率是 $\frac{6.0+18}{2}=12$%s。」你是否同意？用計算支持你的答案。' % U1, r'A student says, "The speed of the train at the mid-point of PQ is $\frac{6.0+18}{2}=12$%s." Do you agree? Support your answer with a calculation.' % U1,
       r'$v^2=6.0^2+2(0.50)(144)=180$，$v=%s$%s \quad 1M\\不同意：12%s 是時間中點（$t=12$ s）的速率；列車在後半段較快，所以到達距離中點時已超過 12%s \quad 1' % (sf(vm, 3), U1, U1, U1), r'$v^2=6.0^2+2(0.50)(144)=180$, $v=%s$%s \quad 1M\\Disagree: 12%s is the speed at the mid-time ($t=12$ s); the train covers the first half of the distance in more than half the time, so its speed at the mid-point is more than 12%s \quad 1' % (sf(vm, 3), U1, U1, U1), '1M+1')],
    fig=road('train', 1.3, 9.0, marks=[(2.6, 'P', '6.0 m s$^{-1}$'), (7.8, 'Q', '18 m s$^{-1}$')], vlab='')))
assert sf(d, 3) == '288' and sf(vm, 3) == '13.4'
Q[-1]['parts'][2]['ms_zh'] = Q[-1]['parts'][2]['ms_zh'].replace('(144)', '(%s)' % sf(d / 2, 3))
Q[-1]['parts'][2]['ms_en'] = Q[-1]['parts'][2]['ms_en'].replace('(144)', '(%s)' % sf(d / 2, 3))
assert abs(6.0 ** 2 + 2 * 0.5 * 144 - 180) < 1e-9

# SQ15 中：水上飛機起飛
v, a, L2 = 40, 2.5, 250
smin = v * v / (2 * a); t = v / a; areq = v * v / (2 * L2)
Q.append(sq(2,
    r'一架水上飛機在平靜的水面上由靜止開始沿直線加速，速率達到 40%s 時便可起飛。飛機的加速度為 2.5%s（假設不變）。' % (U1, U2),
    r'A seaplane starts from rest on calm water and accelerates in a straight line. It can take off when its speed reaches 40%s. Its acceleration is 2.5%s (assumed constant).' % (U1, U2),
    [P(2, 2, r'求飛機起飛前在水面上滑行的最短距離。', r'Find the minimum distance the seaplane must travel on the water before take-off.',
       r'$40^2=0+2(2.5)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(smin, 3), r'$40^2=0+2(2.5)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(smin, 3), '1M+1A'),
     P(2, 2, r'求飛機由靜止至起飛所需的時間。', r'Find the time from rest to take-off.',
       r'$40=0+2.5t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), r'$40=0+2.5t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), '1M+1A'),
     P(2, 2, r'在另一個海灣，可供滑行的水面只有 250 m 長。飛機的加速度最少要多大才能起飛？', r'In another bay, only 250 m of water is available. What is the minimum acceleration needed for the seaplane to take off?',
       r'$40^2=2a(250)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(areq, 2), U2), r'$40^2=2a(250)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(areq, 2), U2), '1M+1A')]))

# SQ16 中：學生的錯誤（停下後代入 t）
u, a, t = 15, -2.5, 8.0
wrong = u * t + 0.5 * a * t * t; right = u * u / (2 * 2.5); tst = u / 2.5
Q.append(sq(2,
    r'一部貨櫃車以 15%s 沿直路行駛，司機煞車後貨櫃車以 2.5%s 的勻減速度減速，停下後不再移動。一名學生計算貨櫃車開始煞車後 8.0 s 內移動的距離：\\$s=ut+\frac{1}{2}at^2=(15)(8.0)+\frac{1}{2}(-2.5)(8.0)^2=%s$ m' % (U1, U2, sf(wrong, 3)),
    r'A container truck travels along a straight road at 15%s. After the driver brakes, it decelerates uniformly at 2.5%s and does not move after stopping. A student calculates the distance travelled by the truck in the 8.0 s after braking starts:\\$s=ut+\frac{1}{2}at^2=(15)(8.0)+\frac{1}{2}(-2.5)(8.0)^2=%s$ m' % (U1, U2, sf(wrong, 3)),
    [P(2, 2, r'求貨櫃車停下所需的時間。', r'Find the time taken for the truck to stop.',
       r'$0=15+(-2.5)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tst, 2), r'$0=15+(-2.5)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tst, 2), '1M+1A'),
     P(2, 3, r'解釋學生的計算錯在哪裏。', r'Explain what is wrong with the student’s calculation.',
       r'貨櫃車在 %s s 已停下，之後不再移動 \quad 1\\代入 $t=8.0$ s 即假設貨櫃車在 %s s 後以相同加速度倒後行駛（$a$ 不再是 $-2.5$%s），所以方程不適用 \quad 1' % (sf(tst, 2), sf(tst, 2), U2), r'The truck has stopped at %s s and does not move afterwards \quad 1\\Putting $t=8.0$ s assumes the truck moves backwards after %s s with the same acceleration (but $a$ is no longer $-2.5$%s), so the equation does not apply \quad 1' % (sf(tst, 2), sf(tst, 2), U2), '1+1'),
     P(2, 2, r'求貨櫃車在這 8.0 s 內移動的正確距離。', r'Find the correct distance travelled by the truck in the 8.0 s.',
       r'$0=15^2+2(-2.5)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(right, 2), r'$0=15^2+2(-2.5)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(right, 2), '1M+1A')]))
Q[-1]['parts'][1]['en'] = r"Explain what is wrong with the student’s calculation."
assert sf(wrong, 3) == '40.0' and sf(right, 2) == '45'

# SQ17 中：每秒距離表
d = [0.30, 0.90, 1.50, 2.10]
a = 0.60
Q.append(sq(2,
    r'一個球在 $t=0$ 時由靜止釋放，沿一條長直斜道滾下。下表顯示球在每一秒內移動的距離。',
    r'A ball is released from rest at $t=0$ and rolls down a long straight ramp. The table shows the distance travelled by the ball in each second.',
    [P(2, 3, r'說明表中數據顯示球作勻加速運動。', r'Explain how the data show that the ball has uniform acceleration.',
       r'每秒內的距離比上一秒多 0.60 m（相同） \quad 1\\即每秒的平均速度每秒增加 0.60%s，所以加速度不變（或：距離比為 $1:3:5:7$） \quad 1' % U1, r'The distance in each second is 0.60 m more than in the previous second (constant increase) \quad 1\\So the average velocity in each second increases by 0.60%s every second, i.e. constant acceleration (or: distances in ratio $1:3:5:7$) \quad 1' % U1, '1+1'),
     P(2, 2, r'求球的加速度。', r'Find the acceleration of the ball.',
       r'首 1 s：$0.30=\frac{1}{2}a(1.0)^2$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2), r'First 1 s: $0.30=\frac{1}{2}a(1.0)^2$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2), '1M+1A'),
     P(2, 2, r'預測球在第 6 秒內移動的距離。', r'Predict the distance travelled by the ball in the 6th second.',
       r'$s_6-s_5=\frac{1}{2}(0.60)(6^2-5^2)$ \quad 1M\\$=%s$ m \quad 1A' % sf(0.3 * 11, 2), r'$s_6-s_5=\frac{1}{2}(0.60)(6^2-5^2)$ \quad 1M\\$=%s$ m \quad 1A' % sf(0.3 * 11, 2), '1M+1A')],
    **tfigs([('時段', ['第 1 秒', '第 2 秒', '第 3 秒', '第 4 秒']), ('距離 / m', ['0.30', '0.90', '1.50', '2.10'])],
            [('interval', ['1st s', '2nd s', '3rd s', '4th s']), ('distance / m', ['0.30', '0.90', '1.50', '2.10'])])))

# SQ18 中：測速區 A、B（圖）
u, v, d = 25, 15, 80
a = (v * v - u * u) / (2 * d); t = 2 * d / (u + v); sfur = -v * v / (2 * a)
Q.append(sq(2,
    r'一部汽車沿直路以勻減速度行駛，先後經過路面上的兩條白線 A 和 B，如圖所示。A 與 B 相距 80 m。汽車經過 A 和 B 時的速率分別為 25%s 和 15%s。' % (U1, U1),
    r'A car decelerates uniformly along a straight road and passes two white lines A and B on the road in turn, as shown. A and B are 80 m apart. The speeds of the car at A and B are 25%s and 15%s respectively.' % (U1, U1),
    [P(2, 2, r'求汽車的加速度。', r'Find the acceleration of the car.',
       r'$15^2=25^2+2a(80)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 3), U2), r'$15^2=25^2+2a(80)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 3), U2), '1M+1A'),
     P(2, 2, r'求汽車由 A 到 B 所需的時間。', r'Find the time taken from A to B.',
       r'$80=\frac{1}{2}(25+15)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), r'$80=\frac{1}{2}(25+15)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), '1M+1A'),
     P(2, 2, r'若汽車在 B 之後以相同的減速度繼續減速，它在 B 之後還會再行駛多遠才停下？', r'If the car continues to decelerate at the same rate after B, how much farther does it travel after B before stopping?',
       r'$0=15^2+2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(a, 3), sf(sfur, 2)), r'$0=15^2+2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(a, 3), sf(sfur, 2)), '1M+1A')],
    fig=road('car', 1.0, 9.0, marks=[(2.2, 'A', '25 m s$^{-1}$'), (7.6, 'B', '15 m s$^{-1}$')], dims=[(2.2, 7.6, '80 m')], vlab='', dimy=-1.05)))
assert sf(a, 3) == '-2.50' and sf(sfur, 2) == '45'

# SQ19 中：高鐵 km/h
u, a = 300 / 3.6, 0.60
sx = u * u / (2 * a); t = u / a
Q.append(sq(2,
    r'一列高速鐵路列車以 300 km h$^{-1}$ 在直路軌上行駛。列車駛近車站時以 0.60%s 的勻減速度減速，剛好停在月台。' % U2,
    r'A high-speed train travels at 300 km h$^{-1}$ on a straight track. When approaching a station, it decelerates uniformly at 0.60%s and stops exactly at the platform.' % U2,
    [P(1, 2, r'把 300 km h$^{-1}$ 換算為 m s$^{-1}$。', r'Convert 300 km h$^{-1}$ into m s$^{-1}$.',
       r'$\dfrac{300}{3.6}=%s$%s \quad 1A' % (sf(u, 3), U1), r'$\dfrac{300}{3.6}=%s$%s \quad 1A' % (sf(u, 3), U1), '1A'),
     P(2, 2, r'列車要在離月台多遠開始減速？答案以 km 表示。', r'How far from the platform must the train start to decelerate? Give your answer in km.',
       r'$0=(%s)^2+2(-0.60)s$ \quad 1M\\$s=%s$ m $=%s$ km \quad 1A' % (sf(u, 3), sf(sx, 3), sf(sx / 1000, 2)), r'$0=(%s)^2+2(-0.60)s$ \quad 1M\\$s=%s$ m $=%s$ km \quad 1A' % (sf(u, 3), sf(sx, 3), sf(sx / 1000, 2)), '1M+1A'),
     P(2, 2, r'求列車減速所需的時間。', r'Find the time taken for the train to decelerate to rest.',
       r'$0=%s+(-0.60)t$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(u, 3), sf(t, 3)), r'$0=%s+(-0.60)t$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(u, 3), sf(t, 3)), '1M+1A')]))

# SQ20 中：速率減半
u, a = 2.0, -0.25
th = (u / 2 - u) / a; sh = ((u / 2) ** 2 - u * u) / (2 * a); stot = -u * u / (2 * a)
Q.append(sq(2,
    r'一粒彈珠以 2.0%s 在水平地毯上沿直線滾動，並以 0.25%s 的勻減速度減速。' % (U1, U2),
    r'A marble rolls in a straight line on a horizontal carpet at 2.0%s and decelerates uniformly at 0.25%s.' % (U1, U2),
    [P(2, 2, r'求彈珠的速率減至 1.0%s 所需的時間。' % U1, r'Find the time taken for the speed to fall to 1.0%s.' % U1,
       r'$1.0=2.0+(-0.25)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(th, 2), r'$1.0=2.0+(-0.25)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(th, 2), '1M+1A'),
     P(2, 2, r'求彈珠在這段時間內移動的距離。', r'Find the distance travelled in this time.',
       r'$s=\frac{1}{2}(2.0+1.0)(4.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(sh, 2), r'$s=\frac{1}{2}(2.0+1.0)(4.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(sh, 2), '1M+1A'),
     P(2, 3, r'彈珠停下前一共滾動了多遠？由此說明為何彈珠在速率減半後只再滾動全程的 $\frac{1}{4}$。', r'How far does the marble roll altogether before stopping? Hence explain why the marble rolls only $\frac{1}{4}$ of the total distance after its speed has halved.',
       r'$0=2.0^2+2(-0.25)s$，$s=%s$ m \quad 1A\\距離 $\propto v^2$：由 1.0%s 至停下的距離是由 2.0%s 至停下的 $\left(\frac{1}{2}\right)^2=\frac{1}{4}$（2.0 m 是 8.0 m 的 $\frac{1}{4}$） \quad 1' % (sf(stot, 2), U1, U1), r'$0=2.0^2+2(-0.25)s$, $s=%s$ m \quad 1A\\Stopping distance $\propto v^2$: from 1.0%s it is $\left(\frac{1}{2}\right)^2=\frac{1}{4}$ of that from 2.0%s (2.0 m is $\frac{1}{4}$ of 8.0 m) \quad 1' % (sf(stot, 2), U1, U1), '1A+1')]))
assert sf(sh, 2) == '6.0' and sf(stot, 2) == '8.0'

# SQ21 中：光閘量度加速度（圖，描述步驟）
L1 = 0.050; t1, t2 = 0.125, 0.050; d = 0.60
u = L1 / t1; v = L1 / t2; a = (v * v - u * u) / (2 * d)
Q.append(sq(2,
    r'一名學生用兩個光閘量度一部滑車在傾斜的氣墊導軌上的加速度，如圖所示。滑車上的遮光卡長 5.0 cm。滑車通過光閘 X 時，遮光卡擋光 0.125 s；通過光閘 Y 時擋光 0.050 s。兩光閘相距 0.60 m。',
    r'A student uses two light gates to measure the acceleration of a glider on a tilted air track, as shown. The card on the glider is 5.0 cm long. When the glider passes light gate X, the card blocks the light for 0.125 s; at light gate Y it blocks the light for 0.050 s. The gates are 0.60 m apart.',
    [P(2, 2, r'求滑車通過 X 和 Y 時的速率。', r'Find the speeds of the glider at X and Y.',
       r'$u=\dfrac{0.050}{0.125}=%s$%s \quad 1A\\$v=\dfrac{0.050}{0.050}=%s$%s \quad 1A' % (sf(u, 2), U1, sf(v, 2), U1), r'$u=\dfrac{0.050}{0.125}=%s$%s \quad 1A\\$v=\dfrac{0.050}{0.050}=%s$%s \quad 1A' % (sf(u, 2), U1, sf(v, 2), U1), '1A+1A'),
     P(2, 2, r'求滑車的加速度。', r'Find the acceleration of the glider.',
       r'$1.0^2=0.40^2+2a(0.60)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2), r'$1.0^2=0.40^2+2a(0.60)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2), '1M+1A'),
     P(2, 3, r'學生想驗證加速度不隨位置改變。描述他可以怎樣做。', r'The student wants to check that the acceleration does not change with position. Describe what he could do.',
       r'保持導軌傾斜不變，把光閘 Y 移到不同位置（改變 XY 的距離），每次由同一點釋放滑車 \quad 1\\每次用同樣方法求 $a$，若各次的 $a$ 大致相同，即加速度不變 \quad 1', r'Keep the tilt fixed and move gate Y to different positions (changing the distance XY), releasing the glider from the same point each time \quad 1\\Find $a$ in the same way each time; if the values are about the same, the acceleration is constant \quad 1', '1+1')],
    **figs(airtrack, dlab='0.60 m')))
assert sf(a, 2) == '0.70'

# SQ22 中：航拍機減速並折返
u, a = 6.0, -1.5
ttop = -u / a; smax = -u * u / (2 * a); tback = 2 * ttop
Q.append(sq(2,
    r'一部航拍機以 6.0%s 向東作水平直線飛行，然後以 1.5%s 的加速度（方向向西）運動，一直保持這加速度。取向東為正，設航拍機開始有這加速度時 $t=0$，位置為 O。' % (U1, U2),
    r'A drone flies horizontally east in a straight line at 6.0%s and then moves with an acceleration of 1.5%s directed west, which it keeps. Take east as positive. Let $t=0$ and position O be when and where this acceleration begins.' % (U1, U2),
    [P(2, 2, r'求航拍機距 O 最遠時與 O 的距離。', r'Find the greatest distance of the drone from O (to the east).',
       r'$0=6.0^2+2(-1.5)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(smax, 2), r'$0=6.0^2+2(-1.5)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(smax, 2), '1M+1A'),
     P(2, 3, r'用 $s=ut+\frac{1}{2}at^2$ 求航拍機回到 O 的時間，並解釋方程的另一個根代表甚麼。', r'Use $s=ut+\frac{1}{2}at^2$ to find when the drone returns to O, and explain what the other root of the equation represents.',
       r'$0=6.0t-0.75t^2$，$t=%s$ s \quad 1A\\另一根 $t=0$ 是航拍機開始減速、仍在 O 的時刻 \quad 1' % sf(tback, 2), r'$0=6.0t-0.75t^2$, $t=%s$ s \quad 1A\\The other root $t=0$ is the moment the drone starts decelerating, when it is still at O \quad 1' % sf(tback, 2), '1A+1'),
     P(1, 2, r'求航拍機回到 O 時的速度。', r'Find the velocity of the drone when it returns to O.',
       r'$v=6.0+(-1.5)(8.0)=-6.0$%s，即向西 6.0%s \quad 1A' % (U1, U1), r'$v=6.0+(-1.5)(8.0)=-6.0$%s, i.e. 6.0%s west \quad 1A' % (U1, U1), '1A')]))

# SQ23 中：巴士到站（圖）
u, sx = 10, 40
a = -u * u / (2 * sx); t = 2 * sx / u
s_half_t = u * (t / 2) + 0.5 * a * (t / 2) ** 2
Q.append(sq(2,
    r'一部巴士以 10%s 沿直路駛向巴士站，司機在巴士站標誌前 40 m 開始煞車，巴士以勻減速度剛好停在標誌旁，如圖所示。' % U1,
    r'A bus travels along a straight road at 10%s towards a bus stop. The driver starts braking 40 m before the bus stop sign, and the bus decelerates uniformly and stops just beside the sign, as shown.' % U1,
    [P(2, 2, r'求巴士的減速度。', r'Find the deceleration of the bus.',
       r'$0=10^2+2a(40)$ \quad 1M\\$a=%s$%s，減速度為 %s%s \quad 1A' % (sf(a, 3), U2, sf(-a, 3), U2), r'$0=10^2+2a(40)$ \quad 1M\\$a=%s$%s, deceleration %s%s \quad 1A' % (sf(a, 3), U2, sf(-a, 3), U2), '1M+1A'),
     P(1, 2, r'求煞車所需的時間。', r'Find the braking time.',
       r'$40=\frac{1}{2}(10+0)t$，$t=%s$ s \quad 1A' % sf(t, 2), r'$40=\frac{1}{2}(10+0)t$, $t=%s$ s \quad 1A' % sf(t, 2), '1A'),
     P(2, 3, r'求巴士在煞車時間的一半時已行駛的距離，並說明為何多於 20 m。', r'Find the distance travelled at half the braking time, and explain why it is more than 20 m.',
       r'$s=(10)(4.0)+\frac{1}{2}(%s)(4.0)^2=%s$ m \quad 1A\\前半段時間的速率較大，所以在相同時間內行駛較遠 \quad 1' % (sf(a, 3), sf(s_half_t, 2)), r'$s=(10)(4.0)+\frac{1}{2}(%s)(4.0)^2=%s$ m \quad 1A\\The speed is higher in the first half of the time, so the bus covers more distance in that equal time \quad 1' % (sf(a, 3), sf(s_half_t, 2)), '1A+1')],
    **figs(lambda L: road('bus', 1.3, 9.0, marks=[(2.15, None, None), (8.2, {'zh': '巴士站', 'en': 'bus stop'}[L], None)], dims=[(2.15, 8.2, '40 m')], vlab='10 m s$^{-1}$', mh=1.1))))
assert sf(s_half_t, 2) == '30'

# SQ24 中：方程的適用（解釋）
Q.append(sq(2,
    r'一部電動車由靜止開出。下面兩段描述它在兩段不同時間的運動：\\甲段：首 5.0 s 內，加速度保持 2.0%s。\\乙段：之後 5.0 s 內，加速度由 2.0%s 逐漸減至零。' % (U2, U2),
    r'An electric car starts from rest. Its motion in two time intervals is described below.\\Part X: in the first 5.0 s, the acceleration stays at 2.0%s.\\Part Y: in the next 5.0 s, the acceleration decreases gradually from 2.0%s to zero.' % (U2, U2),
    [P(2, 2, r'求甲段結束時電動車的速率及甲段內移動的距離。', r'Find the speed of the car at the end of Part X and the distance travelled in Part X.',
       r'$v=(2.0)(5.0)=10$%s \quad 1A\\$s=\frac{1}{2}(2.0)(5.0)^2=25$ m \quad 1A' % U1, r'$v=(2.0)(5.0)=10$%s \quad 1A\\$s=\frac{1}{2}(2.0)(5.0)^2=25$ m \quad 1A' % U1, '1A+1A'),
     P(2, 3, r'一名學生用 $v=u+at$ 計算乙段結束時的速率：$v=10+(2.0)(5.0)=20$%s。解釋為何這方法不正確。' % U1, r'A student uses $v=u+at$ to find the speed at the end of Part Y: $v=10+(2.0)(5.0)=20$%s. Explain why this method is not correct.' % U1,
       r'$v=u+at$ 只適用於加速度不變的運動 \quad 1\\乙段的加速度逐漸減少，平均加速度少於 2.0%s，所以速率的增加少於 10%s，末速率小於 20%s \quad 1' % (U2, U1, U1), r'$v=u+at$ applies only when the acceleration is constant \quad 1\\In Part Y the acceleration decreases, so the average acceleration is less than 2.0%s; the speed increases by less than 10%s and the final speed is below 20%s \quad 1' % (U2, U1, U1), '1+1'),
     P(1, 2, r'乙段中電動車的速率是增加、減少還是不變？', r'In Part Y, does the speed of the car increase, decrease or stay the same?',
       r'增加（加速度仍與運動同向，只是愈來愈小） \quad 1', r'Increases (the acceleration is still in the direction of motion, only getting smaller) \quad 1', '1')]))

# ---------- SQ 難 ----------
# SQ25 難：AB = BC，時間不同（圖）
d, t1, t2 = 24, 4.0, 2.0
# 24 = 4u + 8a ; 48 = 6u + 18a
det = t1 * 0.5 * (t1 + t2) ** 2 - 0.5 * t1 ** 2 * (t1 + t2)
uA = (d * 0.5 * (t1 + t2) ** 2 - 0.5 * t1 ** 2 * 2 * d) / det
aA = (t1 * 2 * d - d * (t1 + t2)) / det
vC = uA + aA * (t1 + t2)
assert abs(uA - 2) < 1e-9 and abs(aA - 2) < 1e-9
Q.append(sq(3,
    r'一部電單車沿直路作勻加速運動，先後經過燈柱 A、B 和 C，如圖所示。AB 和 BC 都是 24 m。電單車由 A 到 B 需時 4.0 s，由 B 到 C 需時 2.0 s。',
    r'A motorcycle moves along a straight road with uniform acceleration and passes lamp posts A, B and C in turn, as shown. AB and BC are both 24 m. The motorcycle takes 4.0 s from A to B and 2.0 s from B to C.',
    [P(2, 3, r'設電單車經過 A 時的速率為 $u$，加速度為 $a$。分別就 A→B 及 A→C 寫出兩條含 $u$ 和 $a$ 的方程。', r'Let $u$ be the speed at A and $a$ the acceleration. Write down two equations in $u$ and $a$, one for A→B and one for A→C.',
       r'A→B：$24=4.0u+\frac{1}{2}a(4.0)^2$，即 $24=4u+8a$ \quad 1\\A→C：$48=6.0u+\frac{1}{2}a(6.0)^2$，即 $48=6u+18a$ \quad 1', r'A→B: $24=4.0u+\frac{1}{2}a(4.0)^2$, i.e. $24=4u+8a$ \quad 1\\A→C: $48=6.0u+\frac{1}{2}a(6.0)^2$, i.e. $48=6u+18a$ \quad 1', '1+1'),
     P(2, 3, r'求 $a$ 和 $u$。', r'Find $a$ and $u$.',
       r'由第一式 $u=6-2a$，代入：$48=36-12a+18a$ \quad 1M\\$a=%s$%s，$u=%s$%s \quad 1A' % (sf(aA, 2), U2, sf(uA, 2), U1), r'From the first, $u=6-2a$; substituting: $48=36-12a+18a$ \quad 1M\\$a=%s$%s, $u=%s$%s \quad 1A' % (sf(aA, 2), U2, sf(uA, 2), U1), '1M+1A'),
     P(1, 2, r'求電單車經過 C 時的速率。', r'Find the speed of the motorcycle at C.',
       r'$v=2.0+(2.0)(6.0)=%s$%s \quad 1A' % (sf(vC, 2), U1), r'$v=2.0+(2.0)(6.0)=%s$%s \quad 1A' % (sf(vC, 2), U1), '1A')],
    **figs(lambda L: road('car', 0.9, 9.4, marks=[(1.8, 'A', None), (5.0, 'B', None), (8.2, 'C', None)], dims=[(1.8, 5.0, '24 m'), (5.0, 8.2, '24 m')], vlab='')[:-len(END)] +
           ''.join(r'\node[below,inner sep=2pt] at (%.2f,-1.6) {%s};' % (x, tx) for x, tx in [(3.4, {'zh': '需時 4.0 s', 'en': 'takes 4.0 s'}[L]), (6.6, {'zh': '需時 2.0 s', 'en': 'takes 2.0 s'}[L])]) + END)))

# SQ26 難：玩具車撞牆（圖，二次方程）
u, a, D = 5.0, -0.80, 12
sstop = -u * u / (2 * a); vw = math.sqrt(u * u + 2 * a * D); tw = (vw - u) / a
r = roots(0.5 * a, u, -D)
assert abs(r[0] - tw) < 1e-9
Q.append(sq(3,
    r'一部玩具車以 5.0%s 經過 P 點後，以 0.80%s 的勻減速度沿直線駛向前方 12 m 的一面牆，如圖所示。' % (U1, U2),
    r'A toy car passes point P at 5.0%s and then moves in a straight line towards a wall 12 m ahead with a uniform deceleration of 0.80%s, as shown.' % (U1, U2),
    [P(2, 3, r'判斷玩具車會否撞到牆。用計算支持你的答案。', r'Determine whether the toy car will hit the wall. Support your answer with a calculation.',
       r'若沒有牆，停下距離 $s=\dfrac{5.0^2}{2(0.80)}=%s$ m \quad 1M\\%s m $>$ 12 m，所以會撞到牆 \quad 1A' % (sf(sstop, 3), sf(sstop, 3)), r'Without the wall, stopping distance $s=\dfrac{5.0^2}{2(0.80)}=%s$ m \quad 1M\\%s m $>$ 12 m, so it will hit the wall \quad 1A' % (sf(sstop, 3), sf(sstop, 3)), '1M+1A'),
     P(2, 2, r'求玩具車撞牆時的速率。', r'Find the speed of the toy car when it hits the wall.',
       r'$v^2=5.0^2+2(-0.80)(12)=5.8$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(vw, 3), U1), r'$v^2=5.0^2+2(-0.80)(12)=5.8$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(vw, 3), U1), '1M+1A'),
     P(3, 4, r'用 $s=ut+\frac{1}{2}at^2$ 求玩具車由 P 到撞牆所需的時間，並解釋為何要捨去另一個根。', r'Use $s=ut+\frac{1}{2}at^2$ to find the time taken from P to the wall, and explain why the other root is rejected.',
       r'$12=5.0t-0.40t^2$，即 $0.40t^2-5.0t+12=0$ \quad 1M\\$t=%s$ s 或 %s s；取 $t=%s$ s \quad 1A\\較大的根假設玩具車穿過牆後繼續減速至停下再倒後回到牆的位置，實際上玩具車已撞牆，不合理 \quad 1' % (sf(r[0], 3), sf(r[1], 3), sf(r[0], 3)), r'$12=5.0t-0.40t^2$, i.e. $0.40t^2-5.0t+12=0$ \quad 1M\\$t=%s$ s or %s s; take $t=%s$ s \quad 1A\\The larger root assumes the car passes through the wall, stops and comes back to that position, which cannot happen since it has hit the wall \quad 1' % (sf(r[0], 3), sf(r[1], 3), sf(r[0], 3)), '1M+1A+1')],
    **figs(lambda L: road('cart', 0.75, 8.4, marks=[(1.5, 'P', '5.0 m s$^{-1}$')], dims=[(1.5, 8.0, '12 m')], vlab='', wall=8.0)[:-len(END)] +
           r'\node[above,inner sep=2pt] at (7.6,1.4) {%s};' % {'zh': '牆', 'en': 'wall'}[L] + END)))
assert sf(r[0], 3) == '3.24'

# SQ27 難：連續 1 s 的煞車距離表
d1, d2, d3 = 17, 13, 9
a = d2 - d1; u = d1 - 0.5 * a; stot = u * u / (2 * -a); tst = u / -a
Q.append(sq(3,
    r'一部汽車煞車後沿直路作勻減速運動。下表顯示汽車在開始煞車後首三秒每一秒內移動的距離。',
    r'A car decelerates uniformly along a straight road after braking starts. The table shows the distance travelled in each of the first three seconds after braking starts.',
    [P(2, 3, r'求汽車的加速度。', r'Find the acceleration of the car.',
       r'相鄰 1 s 的距離相差 $13-17=-4$ m（亦即兩個 1 s 平均速度相差 4.0%s，相隔 1.0 s） \quad 1M\\$a=-4.0$%s \quad 1A' % (U1, U2), r'Distances in successive 1 s intervals differ by $13-17=-4$ m (the average velocities in successive seconds differ by 4.0%s, 1.0 s apart) \quad 1M\\$a=-4.0$%s \quad 1A' % (U1, U2), '1M+1A'),
     P(2, 2, r'求汽車開始煞車時的速率。', r'Find the speed of the car when braking starts.',
       r'第 1 秒：$17=u(1.0)+\frac{1}{2}(-4.0)(1.0)^2$ \quad 1M\\$u=%s$%s \quad 1A' % (sf(u, 2), U1), r'1st second: $17=u(1.0)+\frac{1}{2}(-4.0)(1.0)^2$ \quad 1M\\$u=%s$%s \quad 1A' % (sf(u, 2), U1), '1M+1A'),
     P(3, 4, r'一名學生由表中規律推測第 4 秒內汽車移動 5 m、第 5 秒內移動 1 m，因此煞車距離是 $17+13+9+5+1=45$ m。求正確的煞車距離，並解釋學生的推測為何不完全正確。', r'A student continues the pattern and says the car travels 5 m in the 4th second and 1 m in the 5th second, so the braking distance is $17+13+9+5+1=45$ m. Find the correct braking distance and explain why the student’s reasoning is not entirely correct.',
       r'$0=19^2+2(-4.0)s$，$s=%s$ m \quad 1M+1A\\汽車在 $t=\frac{19}{4.0}=%s$ s 已停下，第 5 秒未完結便停止，該秒內實際只移動 %s m 而不是 1 m（%s s 後不再移動） \quad 1' % (sf(stot, 3), sf(tst, 3), sf(stot - (u * 4 + 0.5 * a * 16), 3), sf(tst, 3)), r'$0=19^2+2(-4.0)s$, $s=%s$ m \quad 1M+1A\\The car stops at $t=\frac{19}{4.0}=%s$ s, before the 5th second ends, so in that second it moves only %s m, not 1 m (it does not move after %s s) \quad 1' % (sf(stot, 3), sf(tst, 3), sf(stot - (u * 4 + 0.5 * a * 16), 3), sf(tst, 3)), '1M+1A+1')],
    **tfigs([('時段', ['第 1 秒', '第 2 秒', '第 3 秒']), ('距離 / m', ['17', '13', '9.0'])], [('interval', ['1st s', '2nd s', '3rd s']), ('distance / m', ['17', '13', '9.0'])])))
Q[-1]['parts'][2]['en'] = Q[-1]['parts'][2]['en'].replace("\\'", "'")
assert sf(stot, 3) == '45.1' and abs(u * 4 + 0.5 * a * 16 - 44) < 1e-9

# SQ28 難：速率加倍，煞車距離
u1, s1 = 8.0, 6.4
a = u1 * u1 / (2 * s1); s2 = (2 * u1) ** 2 / (2 * a); vrem = math.sqrt((2 * u1) ** 2 - 2 * a * s1)
Q.append(sq(3,
    r'一部電動單車以 8.0%s 行駛時，煞車後以勻減速度在 6.4 m 內停下。騎手認為：「若我以 16%s 行駛，以相同減速度煞車，煞車距離會是 12.8 m。」' % (U1, U1),
    r'An electric bicycle travelling at 8.0%s stops within 6.4 m after braking with uniform deceleration. The rider thinks, "If I travel at 16%s and brake with the same deceleration, the braking distance will be 12.8 m."' % (U1, U1),
    [P(2, 2, r'求單車的減速度。', r'Find the deceleration of the bicycle.',
       r'$0=8.0^2+2a(6.4)$ \quad 1M\\$|a|=%s$%s \quad 1A' % (sf(a, 2), U2), r'$0=8.0^2+2a(6.4)$ \quad 1M\\$|a|=%s$%s \quad 1A' % (sf(a, 2), U2), '1M+1A'),
     P(2, 3, r'求以 16%s 行駛時的正確煞車距離，並指出騎手想法的錯誤。' % U1, r'Find the correct braking distance at 16%s and point out the mistake in the rider\'s idea.' % U1,
       r'$s=\dfrac{16^2}{2(%s)}=%s$ m \quad 1A\\煞車距離與速率的平方成正比（$s=\frac{u^2}{2|a|}$），不是與速率成正比；速率加倍，距離變為 4 倍 \quad 1' % (sf(a, 2), sf(s2, 3)), r'$s=\dfrac{16^2}{2(%s)}=%s$ m \quad 1A\\Braking distance is proportional to the square of the speed ($s=\frac{u^2}{2|a|}$), not to the speed; doubling the speed makes it 4 times \quad 1' % (sf(a, 2), sf(s2, 3)), '1A+1'),
     P(2, 2, r'以 16%s 行駛的單車在煞車後行駛了 6.4 m 時，速率是多少？' % U1, r'For the bicycle travelling at 16%s, what is its speed after it has moved 6.4 m since braking started?' % U1,
       r'$v^2=16^2-2(%s)(6.4)=192$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(a, 2), sf(vrem, 3), U1), r'$v^2=16^2-2(%s)(6.4)=192$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(a, 2), sf(vrem, 3), U1), '1M+1A')]))
Q[-1]['parts'][1]['en'] = Q[-1]['parts'][1]['en'].replace("\\'", "'")
assert sf(a, 2) == '5.0' and sf(s2, 3) == '25.6'

# SQ29 難：斜坡上兩根（圖）
u, a = 6.0, -1.5
r = roots(-0.5 * a, -u, 9.0)
smax = -u * u / (2 * a)
assert abs(r[0] - 2) < 1e-9 and abs(r[1] - 6) < 1e-9
Q.append(sq(3,
    r'一部手推車在一條很長的斜道底部 O 點以 6.0%s 被推上斜道，之後的加速度為 1.5%s，方向沿斜道向下，如圖所示。取沿斜道向上為正。' % (U1, U2),
    r'A trolley is pushed up a long ramp from point O at the bottom at 6.0%s. Its acceleration afterwards is 1.5%s down the ramp, as shown. Take up the ramp as positive.' % (U1, U2),
    [P(3, 4, r'求手推車位於 O 點沿斜道向上 9.0 m 處的時間，並解釋為何有兩個答案。', r'Find the time(s) when the trolley is 9.0 m up the ramp from O, and explain why there are two answers.',
       r'$9.0=6.0t+\frac{1}{2}(-1.5)t^2$，即 $t^2-8.0t+12=0$ \quad 1M\\$t=2.0$ s 或 6.0 s \quad 1A\\手推車上升途中（2.0 s）經過該處一次，到達最高點後滑下時（6.0 s）再經過一次 \quad 1', r'$9.0=6.0t+\frac{1}{2}(-1.5)t^2$, i.e. $t^2-8.0t+12=0$ \quad 1M\\$t=2.0$ s or 6.0 s \quad 1A\\The trolley passes the point once on the way up (2.0 s) and again on the way down after reaching its highest point (6.0 s) \quad 1', '1M+1A+1'),
     P(2, 2, r'求手推車在 $t=6.0$ s 時的速度。', r'Find the velocity of the trolley at $t=6.0$ s.',
       r'$v=6.0+(-1.5)(6.0)=-3.0$%s \quad 1M\\即沿斜道向下 3.0%s \quad 1A' % (U1, U1), r'$v=6.0+(-1.5)(6.0)=-3.0$%s \quad 1M\\i.e. 3.0%s down the ramp \quad 1A' % (U1, U1), '1M+1A'),
     P(2, 3, r'一名學生想求手推車位於 O 點沿斜道向上 15 m 處的時間，但發現方程沒有實數解。解釋原因。', r'A student tries to find when the trolley is 15 m up the ramp from O, but finds that the equation has no real solution. Explain why.',
       r'手推車最多只上升 $\dfrac{6.0^2}{2(1.5)}=%s$ m \quad 1\\15 m 超過最大位移，手推車永遠不會到達該處，所以沒有實數解 \quad 1' % sf(smax, 2), r'The trolley rises at most $\dfrac{6.0^2}{2(1.5)}=%s$ m \quad 1\\15 m is beyond the maximum displacement, so the trolley never reaches it and there is no real solution \quad 1' % sf(smax, 2), '1+1')],
    **figs(slope, 18, 7.0, obj='block', at='bottom', ulab='6.0 m s$^{-1}$', pts=[(0.0, 'O')], alab=9)))

# SQ30 難：P、Q、R，Q 為距離中點（圖）
vP, vR = 4.0, 16
vQ = math.sqrt((vP ** 2 + vR ** 2) / 2)
ratio = (vQ - vP) / (vR - vQ)
Q.append(sq(3,
    r'一部汽車沿直路作勻加速運動，先後經過 P、Q、R 三點，Q 是 PR 的中點，如圖所示。汽車經過 P 和 R 時的速率分別為 4.0%s 和 16%s。' % (U1, U1),
    r'A car moves along a straight road with uniform acceleration and passes points P, Q and R in turn, where Q is the mid-point of PR, as shown. The speeds of the car at P and R are 4.0%s and 16%s respectively.' % (U1, U1),
    [P(3, 4, r'設 PQ $=$ QR $=d$，加速度為 $a$。證明汽車經過 Q 時的速率 $v_Q=\sqrt{\dfrac{v_P^2+v_R^2}{2}}$，並求 $v_Q$。', r'Let PQ $=$ QR $=d$ and the acceleration be $a$. Show that the speed at Q is $v_Q=\sqrt{\dfrac{v_P^2+v_R^2}{2}}$, and find $v_Q$.',
       r'$v_Q^2=v_P^2+2ad$，$v_R^2=v_Q^2+2ad$ \quad 1\\兩式相減：$v_Q^2-v_P^2=v_R^2-v_Q^2$，$v_Q^2=\frac{v_P^2+v_R^2}{2}$ \quad 1\\$v_Q=\sqrt{\frac{4.0^2+16^2}{2}}=%s$%s \quad 1A' % (sf(vQ, 3), U1), r'$v_Q^2=v_P^2+2ad$, $v_R^2=v_Q^2+2ad$ \quad 1\\Subtracting: $v_Q^2-v_P^2=v_R^2-v_Q^2$, $v_Q^2=\frac{v_P^2+v_R^2}{2}$ \quad 1\\$v_Q=\sqrt{\frac{4.0^2+16^2}{2}}=%s$%s \quad 1A' % (sf(vQ, 3), U1), '1+1+1A'),
     P(2, 3, r'求汽車經過 PQ 所需時間與經過 QR 所需時間之比。', r'Find the ratio of the time taken for PQ to that for QR.',
       r'$t=\dfrac{v-u}{a}$，$a$ 相同，所以 $\dfrac{t_{PQ}}{t_{QR}}=\dfrac{%s-4.0}{16-%s}$ \quad 1M\\$=%s$ \quad 1A' % (sf(vQ, 3), sf(vQ, 3), sf(ratio, 3)), r'$t=\dfrac{v-u}{a}$ with the same $a$, so $\dfrac{t_{PQ}}{t_{QR}}=\dfrac{%s-4.0}{16-%s}$ \quad 1M\\$=%s$ \quad 1A' % (sf(vQ, 3), sf(vQ, 3), sf(ratio, 3)), '1M+1A'),
     P(1, 2, r'解釋為何 (b) 的比大於 1。', r'Explain why the ratio in (b) is greater than 1.',
       r'汽車在 PQ 的速率較小，走相同距離需較長時間 \quad 1', r'The car moves more slowly on PQ, so it takes longer to cover the same distance \quad 1', '1')],
    fig=road('car', 0.9, 9.2, marks=[(1.8, 'P', '4.0 m s$^{-1}$'), (5.0, 'Q', None), (8.2, 'R', '16 m s$^{-1}$')], dims=[(1.8, 5.0, '$d$'), (5.0, 8.2, '$d$')], vlab='', dimy=-1.05)))
assert sf(vQ, 3) == '11.7'

# =====================================================================
# S（20 題）
# =====================================================================
def S2(diff, zh, en, z_steps, e_steps, marks=2, lines=3, **kw):
    return s(diff, marks, lines, zh, en, z_steps, e_steps, **kw)


# S1 易
a, t = 1.8, 5.0
Q.append(S2(1, r'一部電動單車由靜止開始，以 1.8%s 的勻加速度沿直路行駛 5.0 s。求它在 5.0 s 末的速率。' % U2,
    r'An electric bicycle starts from rest and moves along a straight road with a uniform acceleration of 1.8%s for 5.0 s. Find its speed at the end of the 5.0 s.' % U2,
    r'$v=u+at=0+(1.8)(5.0)$ \quad 1M\\$=%s$%s \quad 1A' % (sf(a * t, 2), U1), r'$v=u+at=0+(1.8)(5.0)$ \quad 1M\\$=%s$%s \quad 1A' % (sf(a * t, 2), U1)))

# S2 易
u, v, t = 3.0, 13, 10
Q.append(S2(1, r'一部小巴以勻加速度沿直路行駛，速率在 10 s 內由 3.0%s 增至 13%s。求小巴在這 10 s 內移動的距離。' % (U1, U1),
    r'A minibus moves along a straight road with uniform acceleration. Its speed increases from 3.0%s to 13%s in 10 s. Find the distance it travels in the 10 s.' % (U1, U1),
    r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(3.0+13)(10)$ \quad 1M\\$=%s$ m \quad 1A' % sf(0.5 * (u + v) * t, 2), r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(3.0+13)(10)$ \quad 1M\\$=%s$ m \quad 1A' % sf(0.5 * (u + v) * t, 2)))

# S3 易
u, a, sx = 1.5, 0.50, 6.0
v = math.sqrt(u * u + 2 * a * sx)
Q.append(S2(1, r'一部機場行李車以 1.5%s 經過一個閘口後，以 0.50%s 的勻加速度沿直線再行駛 6.0 m。求它在這 6.0 m 末的速率。' % (U1, U2),
    r'An airport baggage cart passes a gate at 1.5%s and then moves a further 6.0 m in a straight line with a uniform acceleration of 0.50%s. Find its speed at the end of the 6.0 m.' % (U1, U2),
    r'$v^2=u^2+2as=1.5^2+2(0.50)(6.0)$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(v, 3), U1), r'$v^2=u^2+2as=1.5^2+2(0.50)(6.0)$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(v, 3), U1)))

# S4 易
u, v, sx = 3.0, 1.0, 20
a = (v * v - u * u) / (2 * sx)
Q.append(S2(1, r'一艘划艇停止划槳後沿直線滑行，速率在 20 m 的距離內由 3.0%s 均勻減至 1.0%s。取運動方向為正，求划艇的加速度。' % (U1, U1),
    r'A rowing boat glides in a straight line after the rowers stop. Its speed decreases uniformly from 3.0%s to 1.0%s over 20 m. Taking the direction of motion as positive, find its acceleration.' % (U1, U1),
    r'$v^2=u^2+2as$：$1.0^2=3.0^2+2a(20)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2), r'$v^2=u^2+2as$: $1.0^2=3.0^2+2a(20)$ \quad 1M\\$a=%s$%s \quad 1A' % (sf(a, 2), U2)))

# S5 易
v, sx = 16, 64
t = 2 * sx / v
Q.append(S2(1, r'一部消防車由消防局由靜止開出，以勻加速度沿直路行駛 64 m 後速率達到 16%s。求消防車行駛這 64 m 所需的時間。' % U1,
    r'A fire engine leaves a fire station from rest and moves along a straight road with uniform acceleration. Its speed reaches 16%s after 64 m. Find the time taken to travel the 64 m.' % U1,
    r'$s=\frac{1}{2}(u+v)t$：$64=\frac{1}{2}(0+16)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2), r'$s=\frac{1}{2}(u+v)t$: $64=\frac{1}{2}(0+16)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t, 2)))

# S6 易
u, t = 90 / 3.6, 5.0
a = -u / t
Q.append(S2(1, r'一部私家車以 90 km h$^{-1}$ 沿直路行駛，司機緊急煞車，汽車以勻減速度在 5.0 s 內停下。求汽車減速度的量值。',
    r'A private car travels along a straight road at 90 km h$^{-1}$. The driver brakes hard and the car stops in 5.0 s with uniform deceleration. Find the magnitude of the deceleration.',
    r'$90\text{ km h}^{-1}=25$%s；$0=25+a(5.0)$ \quad 1M\\$a=%s$%s，量值為 %s%s \quad 1A' % (U1, sf(a, 2), U2, sf(-a, 2), U2), r'$90\text{ km h}^{-1}=25$%s; $0=25+a(5.0)$ \quad 1M\\$a=%s$%s, magnitude %s%s \quad 1A' % (U1, sf(a, 2), U2, sf(-a, 2), U2)))

# S7 中：二次方程（加速）
u, a, sx = 2.0, 1.2, 40
t = roots(0.5 * a, u, -sx)[1]
Q.append(S2(2, r'一部雙層巴士以 2.0%s 駛離巴士站後，以 1.2%s 的勻加速度沿直路行駛。求巴士再行駛 40 m 所需的時間。' % (U1, U2),
    r'A double-decker bus leaves a stop at 2.0%s and then moves along a straight road with a uniform acceleration of 1.2%s. Find the time taken for it to travel a further 40 m.' % (U1, U2),
    r'$40=2.0t+\frac{1}{2}(1.2)t^2$，即 $0.6t^2+2.0t-40=0$ \quad 1M\\$t=\dfrac{-2.0+\sqrt{2.0^2+4(0.6)(40)}}{2(0.6)}$ \quad 1M\\$=%s$ s（負根不合） \quad 1A' % sf(t, 3),
    r'$40=2.0t+\frac{1}{2}(1.2)t^2$, i.e. $0.6t^2+2.0t-40=0$ \quad 1M\\$t=\dfrac{-2.0+\sqrt{2.0^2+4(0.6)(40)}}{2(0.6)}$ \quad 1M\\$=%s$ s (negative root rejected) \quad 1A' % sf(t, 3), marks=3, lines=4))

# S8 中：減速二次方程
u, a, sx = 1.5, -0.25, 4.0
r = roots(-0.5 * a, -u, sx)
assert abs(r[0] - 4) < 1e-9 and abs(r[1] - 8) < 1e-9
Q.append(S2(2, r'一部玩具車以 1.5%s 在地毯上沿直線行駛，關掉摩打後以 0.25%s 的勻減速度減速，停下後不再移動。求玩具車關掉摩打後移動 4.0 m 所需的時間。' % (U1, U2),
    r'A toy car moves in a straight line on a carpet at 1.5%s. After its motor is switched off it decelerates uniformly at 0.25%s and stays at rest once it stops. Find the time taken to move 4.0 m after the motor is switched off.' % (U1, U2),
    r'$4.0=1.5t+\frac{1}{2}(-0.25)t^2$，即 $t^2-12t+32=0$ \quad 1M\\$t=4.0$ s 或 8.0 s \quad 1M\\玩具車在 $t=\frac{1.5}{0.25}=6.0$ s 已停下，所以 $t=4.0$ s \quad 1A',
    r'$4.0=1.5t+\frac{1}{2}(-0.25)t^2$, i.e. $t^2-12t+32=0$ \quad 1M\\$t=4.0$ s or 8.0 s \quad 1M\\The car stops at $t=\frac{1.5}{0.25}=6.0$ s, so $t=4.0$ s \quad 1A', marks=3, lines=4))

# S9 中：時間內已停下
u, a, t = 3.0, 0.75, 6.0
ts = u / a; sx = u * u / (2 * a)
Q.append(S2(2, r'一部手推車以 3.0%s 沿水平直路滑行，並以 0.75%s 的勻減速度減速，停下後不再移動。求手推車在 6.0 s 內移動的距離。' % (U1, U2),
    r'A hand cart rolls along a level straight path at 3.0%s and decelerates uniformly at 0.75%s, staying at rest once it stops. Find the distance it moves in 6.0 s.' % (U1, U2),
    r'停下時間 $t=\dfrac{3.0}{0.75}=4.0$ s $<6.0$ s \quad 1M\\$s=\dfrac{3.0^2}{2(0.75)}=%s$ m \quad 1A' % sf(sx, 2), r'Stopping time $t=\dfrac{3.0}{0.75}=4.0$ s $<6.0$ s \quad 1M\\$s=\dfrac{3.0^2}{2(0.75)}=%s$ m \quad 1A' % sf(sx, 2)))

# S10 中：求 u
sx, t, a = 2.4, 3.0, 0.20
u = (sx - 0.5 * a * t * t) / t
Q.append(S2(2, r'一列模型火車沿直路軌以 0.20%s 的勻加速度行駛，在 3.0 s 內移動了 2.4 m。求這 3.0 s 開始時火車的速率。' % U2,
    r'A model train moves along a straight track with a uniform acceleration of 0.20%s and travels 2.4 m in 3.0 s. Find its speed at the start of the 3.0 s.' % U2,
    r'$2.4=u(3.0)+\frac{1}{2}(0.20)(3.0)^2$ \quad 1M\\$u=%s$%s \quad 1A' % (sf(u, 2), U1), r'$2.4=u(3.0)+\frac{1}{2}(0.20)(3.0)^2$ \quad 1M\\$u=%s$%s \quad 1A' % (sf(u, 2), U1)))

# S11 中：v = s/t + ½at
sx, t, a = 18, 4.0, 0.30
v = sx / t + 0.5 * a * t
Q.append(S2(2, r'一名緩步跑手沿直路以 0.30%s 的勻加速度跑了 4.0 s，期間跑了 18 m。求跑手在這 4.0 s 末的速率。' % U2,
    r'A jogger runs along a straight road with a uniform acceleration of 0.30%s for 4.0 s, covering 18 m. Find the speed of the jogger at the end of the 4.0 s.' % U2,
    r'$18=u(4.0)+\frac{1}{2}(0.30)(4.0)^2$，$u=3.9$%s \quad 1M\\$v=3.9+(0.30)(4.0)=%s$%s \quad 1A' % (U1, sf(v, 2), U1), r'$18=u(4.0)+\frac{1}{2}(0.30)(4.0)^2$, $u=3.9$%s \quad 1M\\$v=3.9+(0.30)(4.0)=%s$%s \quad 1A' % (U1, sf(v, 2), U1), marks=2, lines=3))
assert sf(v, 2) == '5.1'

# S12 中：斜道上反向
u, a, t = 3.0, -1.2, 4.0
v = u + a * t
Q.append(S2(2, r'一部手推車以 3.0%s 被推上一條很長的斜道，放手後的加速度為 1.2%s，方向沿斜道向下。求放手後 4.0 s 手推車的速度。' % (U1, U2),
    r'A trolley is pushed up a long ramp at 3.0%s and released. Its acceleration is then 1.2%s down the ramp. Find its velocity 4.0 s after release.' % (U1, U2),
    r'取沿斜道向上為正：$v=3.0+(-1.2)(4.0)$ \quad 1M\\$=%s$%s，即沿斜道向下 %s \quad 1A' % (sf(v, 2), U1, ms(-v)), r'Take up the ramp as positive: $v=3.0+(-1.2)(4.0)$ \quad 1M\\$=%s$%s, i.e. %s down the ramp \quad 1A' % (sf(v, 2), U1, ms(-v))))

# S13 難：中點速率
vP, vQ = 6.0, 18
vm = math.sqrt((vP ** 2 + vQ ** 2) / 2)
Q.append(S2(3, r'一部電動跑車沿直路作勻加速運動，經過 P 點時速率為 6.0%s，經過 Q 點時速率為 18%s。求跑車經過 PQ 中點時的速率。' % (U1, U1),
    r'An electric sports car moves along a straight road with uniform acceleration. Its speed is 6.0%s at P and 18%s at Q. Find its speed at the mid-point of PQ.' % (U1, U1),
    r'設 PQ $=2d$：$18^2=6.0^2+2a(2d)$，$ad=72$ \quad 1M\\$v^2=6.0^2+2ad=36+144$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(vm, 3), U1), r'Let PQ $=2d$: $18^2=6.0^2+2a(2d)$, $ad=72$ \quad 1M\\$v^2=6.0^2+2ad=36+144$ \quad 1M\\$v=%s$%s \quad 1A' % (sf(vm, 3), U1), marks=3, lines=4))

# S14 中：第 5 秒內
a = 0.60
d5 = 0.5 * a * (25 - 16)
Q.append(S2(2, r'一個鋼球由靜止開始沿一條長斜槽以 0.60%s 的勻加速度滾下。求鋼球在第 5 秒內（$t=4$ s 至 $t=5$ s）移動的距離。' % U2,
    r'A steel ball starts from rest and rolls down a long inclined groove with a uniform acceleration of 0.60%s. Find the distance it travels during the 5th second (from $t=4$ s to $t=5$ s).' % U2,
    r'$s_5-s_4=\frac{1}{2}(0.60)(5^2)-\frac{1}{2}(0.60)(4^2)$ \quad 1M\\$=%s$ m \quad 1A' % sf(d5, 2), r'$s_5-s_4=\frac{1}{2}(0.60)(5^2)-\frac{1}{2}(0.60)(4^2)$ \quad 1M\\$=%s$ m \quad 1A' % sf(d5, 2)))

# S15 中：比例
s1 = 12
s2 = s1 * (60 / 40) ** 2
Q.append(S2(2, r'一部汽車以 40 km h$^{-1}$ 行駛時的煞車距離為 12 m。若汽車以 60 km h$^{-1}$ 行駛，並以相同的勻減速度煞車，求煞車距離。',
    r'The braking distance of a car travelling at 40 km h$^{-1}$ is 12 m. If the car travels at 60 km h$^{-1}$ and brakes with the same uniform deceleration, find the braking distance.',
    r'$0=u^2+2as \Rightarrow s\propto u^2$ \quad 1M\\$s=12\times\left(\dfrac{60}{40}\right)^2=%s$ m \quad 1A' % sf(s2, 2), r'$0=u^2+2as \Rightarrow s\propto u^2$ \quad 1M\\$s=12\times\left(\dfrac{60}{40}\right)^2=%s$ m \quad 1A' % sf(s2, 2)))

# S16 中：平均速率求時間
u, v, sx = 30, 10, 200
t = 2 * sx / (u + v)
Q.append(S2(2, r'一架客機着陸後沿直跑道以勻減速度滑行，在 200 m 的距離內速率由 30%s 減至 10%s。求客機的加速度。' % (U1, U1),
    r'After landing, an airliner moves along a straight runway with uniform deceleration. Its speed falls from 30%s to 10%s over 200 m. Find the acceleration of the airliner.' % (U1, U1),
    r'$t=\dfrac{2(200)}{30+10}=10$ s（或直接用 $v^2=u^2+2as$） \quad 1M\\$a=\dfrac{10-30}{10}=%s$%s（取運動方向為正） \quad 1A' % (sf((v - u) / t, 2), U2), r'$t=\dfrac{2(200)}{30+10}=10$ s (or use $v^2=u^2+2as$ directly) \quad 1M\\$a=\dfrac{10-30}{10}=%s$%s (direction of motion positive) \quad 1A' % (sf((v - u) / t, 2), U2)))
assert abs((v * v - u * u) / (2 * sx) - (v - u) / t) < 1e-9

# S17 難：連續兩段 2 s
s1, s2, T_ = 8.0, 20, 2.0
a = (s2 - s1) / T_ ** 2; u = (s1 - 0.5 * a * T_ ** 2) / T_
Q.append(S2(3, r'一部電動貨車沿直路作勻加速運動。它在某 2.0 s 內移動了 8.0 m，在緊接的 2.0 s 內移動了 20 m。求貨車的加速度及首段 2.0 s 開始時的速率。',
    r'An electric van moves along a straight road with uniform acceleration. It travels 8.0 m in a certain 2.0 s and 20 m in the next 2.0 s. Find the acceleration and the speed at the start of the first 2.0 s.',
    r'$8.0=2.0u+\frac{1}{2}a(2.0)^2$；$28=4.0u+\frac{1}{2}a(4.0)^2$ \quad 1M\\解得 $a=%s$%s \quad 1A\\$u=%s$%s \quad 1A' % (sf(a, 2), U2, sf(u, 2), U1), r'$8.0=2.0u+\frac{1}{2}a(2.0)^2$; $28=4.0u+\frac{1}{2}a(4.0)^2$ \quad 1M\\Solving, $a=%s$%s \quad 1A\\$u=%s$%s \quad 1A' % (sf(a, 2), U2, sf(u, 2), U1), marks=3, lines=4))
assert abs(a - 3) < 1e-9 and abs(u - 1) < 1e-9

# S18 難：兩根都合理
u, a, sx = 7.0, -1.0, 10
r = roots(-0.5 * a, -u, sx)
Q.append(S2(3, r'一個冰球以 7.0%s 沿一條很長的冰造斜坡向上滑，加速度為 1.0%s，方向沿斜坡向下。求冰球位於起點沿斜坡向上 10 m 處的所有時間。' % (U1, U2),
    r'An ice puck slides up a long icy slope at 7.0%s with an acceleration of 1.0%s down the slope. Find all the times at which the puck is 10 m up the slope from its starting point.' % (U1, U2),
    r'$10=7.0t-0.50t^2$，即 $t^2-14t+20=0$ \quad 1M\\$t=7\pm\sqrt{29}$ \quad 1M\\$t=%s$ s（上升時）及 $t=%s$ s（滑回時） \quad 1A' % (sf(r[0], 3), sf(r[1], 3)), r'$10=7.0t-0.50t^2$, i.e. $t^2-14t+20=0$ \quad 1M\\$t=7\pm\sqrt{29}$ \quad 1M\\$t=%s$ s (going up) and $t=%s$ s (coming down) \quad 1A' % (sf(r[0], 3), sf(r[1], 3)), marks=3, lines=4))

# S19 中：所需減速度
u, D = 20, 35
a = u * u / (2 * D)
Q.append(S2(2, r'一部貨車以 20%s 沿直路行駛，司機看見前方 35 m 處的路障後立即煞車（略去反應時間）。求貨車剛好在路障前停下所需的最小減速度。' % U1,
    r'A lorry travels along a straight road at 20%s. The driver sees a roadblock 35 m ahead and brakes at once (ignore reaction time). Find the minimum deceleration needed for the lorry to stop just before the roadblock.' % U1,
    r'$0=20^2+2a(35)$ \quad 1M\\$|a|=%s$%s \quad 1A' % (sf(a, 3), U2), r'$0=20^2+2a(35)$ \quad 1M\\$|a|=%s$%s \quad 1A' % (sf(a, 3), U2)))

# S20 難：速率減至三分之一
u, v1, d1 = 12, 4.0, 64
a = (v1 ** 2 - u ** 2) / (2 * d1); rem = -v1 ** 2 / (2 * a)
Q.append(S2(3, r'一部單軌觀光列車沿直路軌以勻減速度駛入終點站，速率在 64 m 的距離內由 12%s 減至 4.0%s。求列車停下前還會再行駛多遠。' % (U1, U1),
    r'A monorail sightseeing train decelerates uniformly along a straight track into its terminus. Its speed falls from 12%s to 4.0%s over 64 m. Find how much farther it travels before stopping.' % (U1, U1),
    r'$4.0^2=12^2+2a(64)$，$a=%s$%s \quad 1M\\$0=4.0^2+2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(a, 2), U2, sf(a, 2), sf(rem, 2)), r'$4.0^2=12^2+2a(64)$, $a=%s$%s \quad 1M\\$0=4.0^2+2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(a, 2), U2, sf(a, 2), sf(rem, 2)), marks=3, lines=4))
assert sf(rem, 2) == '8.0'


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    for opts, cor, let in CHECK:
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            c = q.pop('_c')
            i = 'ABCD'.index(q['answer'])
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    o = q[k]
                    assert len(o) == 4 and len(set(o)) == 4, o
                    cc = c if isinstance(c, str) else (c[0] if k == 'opts_zh' else c[1] if k == 'opts_en' else None)
                    if k == 'opts' and not isinstance(c, str):
                        raise AssertionError(q['zh'][:30])
                    assert o[i] == cc, (q['zh'][:40], o, cc)
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert q['marks'] in (2, 3)
    for k in ('MC', 'SQ', 'S'):
        print(k, Counter(q['diff'] for q in Q if q['kind'] == k))
    print('ans', Counter(q['answer'] for q in Q if q['kind'] == 'MC'))
    print('diff', Counter(q['diff'] for q in Q))
    print('figs', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))


_selfcheck()
