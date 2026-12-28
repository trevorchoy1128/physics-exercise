# B7 新題批次 B7-b1：動量與動量改變（p = mv、Δp = mv − mu、符號先行）及衝量與 F–t 圖
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'mom': {'zh': '動量與動量改變', 'en': 'Momentum and change of momentum'},
          'impulse': {'zh': '衝量與 F–t 圖', 'en': 'Impulse and F–t graphs'}}
T = 'mom'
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


def sg(x, n=3):
    """帶正負號的數值（含 $）。"""
    if x == 0:
        return '0'
    return ('$+%s$' if x > 0 else '$-%s$') % sf(abs(x), n)


U = r' m s$^{-1}$'
PU = r' kg m s$^{-1}$'
NS = ' N s'


def ms(x, n=3):
    return sf(x, n) + U


def kp(x, n=3):
    return sf(x, n) + PU


def spu(x, n=3):
    return sg(x, n) + PU


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'


def hatch_v(x, y1, y2, left=False):
    """直立牆（斜線在右邊；left=True 時斜線在左邊）。"""
    k = -1 if left else 1
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y1, x, y2)
    y = y1 + 0.1
    while y <= y2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + 0.15 * k, y + 0.15)
        y += 0.25
    return s


def hatch_h(x1, x2, y, up=False):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    k = 1 if up else -1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y + 0.15 * k)
        x += 0.25
    return s


def graph(curves, xmax, ymax, dx, dy, xt, yt, xl=r'$t$ / s', yl=r'$F$ / N', ymin=0, c=0.5, fmt=None, extra=None,
          xfmt=None):
    """線圖：curves 為 [(點列, 樣式, smooth?)] 或點列；方格為正方形（邊長 c）。
    extra：[(x, y, 文字, anchor)] 以數據坐標放標籤。"""
    X = lambda x: x / dx * c
    Y = lambda y: y / dy * c
    s = PIC + r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (Y(ymin), c, X(xmax), Y(ymax))
    s += r'\draw[->,thick] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (Y(ymin), Y(ymax) + 0.6, yl)
    s += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (X(xmax) + 0.6, xl)
    f = fmt or (lambda v: ('%g' % v))
    fx = xfmt or f
    k = 1
    while k * xt <= xmax + 1e-9:
        x = k * xt
        s += r'\draw (%.3f,%.3f) -- ++(0,-0.08);' % (X(x), Y(ymin))
        s += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (X(x), Y(ymin), fx(x))
        k += 1
    if ymin == 0:
        s += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    else:
        s += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    k = math.ceil(ymin / yt - 1e-9)
    while k * yt <= ymax + 1e-9:
        y = k * yt
        if abs(y) > 1e-9:
            s += r'\draw (0,%.3f) -- ++(-0.08,0);' % Y(y)
            s += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (Y(y), f(y) if y > 0 else '$-%s$' % f(-y))
        k += 1
    for cv in curves:
        if isinstance(cv, tuple):
            pts, sty, sm = cv
        else:
            pts, sty, sm = cv, 'very thick', False
        if sm:
            s += r'\draw[%s] plot[smooth,tension=0.6] coordinates {%s};' % (sty, ' '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
        else:
            s += r'\draw[%s] ' % sty + ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts) + ';'
    for (x, y, txt, anc) in (extra or []):
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc, X(x), Y(y), txt)
    return s + END


def table(rows, cw=1.6, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...]。"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for cc in range(ncol - 1):
        x = hw + cc * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (hd, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, hd)
        for cc, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (cc + 0.5) * cw, y, v)
    return b + END


WT = {'zh': ('碰撞前', '碰撞後', '牆'), 'en': ('before', 'after', 'wall')}


def wallfig(L, ulab, vlab, obj='', r=0.3):
    """球撞向右邊的牆後反彈：上排碰撞前，下排碰撞後。"""
    t = WT[L]
    s = PIC + hatch_v(5.2, -1.6, 1.4)
    s += r'\node[above,inner sep=2pt] at (5.2,1.4) {%s};' % t[2]
    # before
    s += r'\filldraw[fill=gray!30,draw=black] (2.2,0.7) circle (%.2f);' % r
    if obj:
        s += r'\node[font=\footnotesize] at (2.2,0.7) {%s};' % obj
    s += r'\draw[->,very thick] (2.7,0.7) -- (4.4,0.7) node[midway,above,inner sep=4pt] {%s};' % ulab
    s += r'\node[left,inner sep=3pt] at (1.7,0.7) {%s};' % t[0]
    # after
    s += r'\filldraw[fill=gray!30,draw=black] (4.6,-0.9) circle (%.2f);' % r
    if obj:
        s += r'\node[font=\footnotesize] at (4.6,-0.9) {%s};' % obj
    s += r'\draw[->,very thick] (4.1,-0.9) -- (2.4,-0.9) node[midway,above,inner sep=4pt] {%s};' % vlab
    s += r'\node[left,inner sep=3pt] at (1.7,-0.9) {%s};' % t[1]
    return s + END


FT = {'zh': ('撞地前', '撞地後', '地面'), 'en': ('before impact', 'after impact', 'floor')}


def floorfig(L, ulab, vlab, h1=None, h2=None):
    """球豎直撞地後反彈。h1、h2：放手高度及反彈高度標籤。"""
    t = FT[L]
    s = PIC + hatch_h(-1.6, 7.0, 0)
    s += r'\node[below,inner sep=4pt] at (2.6,-0.15) {%s};' % t[2]
    s += r'\filldraw[fill=gray!30,draw=black] (0.4,0.9) circle (0.25);'
    s += r'\draw[->,very thick] (0.85,2.3) -- (0.85,1.1);'
    s += r'\node[right,inner sep=3pt,align=left] at (0.95,1.7) {%s%s};' % (t[0], ('\\\\' + ulab) if ulab else '')
    s += r'\filldraw[fill=gray!30,draw=black] (3.6,0.9) circle (0.25);'
    s += r'\draw[->,very thick] (4.05,1.1) -- (4.05,2.3);'
    s += r'\node[right,inner sep=3pt,align=left] at (4.15,1.7) {%s%s};' % (t[1], ('\\\\' + vlab) if vlab else '')
    if h1:
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-1.2,0) -- (-1.2,3.2) node[midway,left,inner sep=2pt] {%s};' % h1
        s += r'\draw[dashed,gray] (-1.4,3.2) -- (0.4,3.2); \draw[dashed] (0.4,3.45) circle (0.25);'
    if h2:
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (6.7,0) -- (6.7,2.6) node[midway,right,inner sep=2pt] {%s};' % h2
        s += r'\draw[dashed,gray] (3.6,2.6) -- (6.9,2.6); \draw[dashed] (3.6,2.85) circle (0.25);'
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
# 動量與動量改變：MC 33 題
# =====================================================================
T = 'mom'

# M1 易：羽毛球 g 換 kg
m, v = 5.0e-3, 72
p = m * v
Q.append(mc(1,
    r'一個質量為 5.0 g 的羽毛球被殺球後以 72 m s$^{-1}$ 飛出。羽毛球的動量的量值是多少？',
    r'A shuttlecock of mass 5.0 g leaves the racket at 72 m s$^{-1}$ after a smash. What is the magnitude of the momentum of the shuttlecock?',
    kp(p, 2), [kp(m * 1e3 * v, 2), kp(p / 2, 2), sf(0.5 * m * v * v, 2) + ' J'], 'A',
    r'$p=mv=(5.0\times10^{-3})(72)=%s$ kg m s$^{-1}$。B：質量沒有由 g 換成 kg；C：誤用 $\frac{1}{2}mv$；D：計算了動能 $\frac{1}{2}mv^2$。' % sf(p, 2),
    r'$p=mv=(5.0\times10^{-3})(72)=%s$ kg m s$^{-1}$. B: mass not converted from g to kg; C: $\frac{1}{2}mv$ used wrongly; D: the kinetic energy $\frac{1}{2}mv^2$ was calculated.' % sf(p, 2)))
assert sf(p, 2) == '0.36'

# M2 易：列車 km/h
m, vk = 3.2e5, 90
v = vk / 3.6
p = m * v
Q.append(mc(1,
    r'一列質量為 $3.2\times10^{5}$ kg 的列車以 90 km h$^{-1}$ 在筆直的路軌上行駛。列車的動量的量值是多少？',
    r'A train of mass $3.2\times10^{5}$ kg travels along a straight track at 90 km h$^{-1}$. What is the magnitude of the momentum of the train?',
    r'$%s$ kg m s$^{-1}$' % sci(p, 2), [r'$%s$ kg m s$^{-1}$' % sci(m * vk, 2), r'$%s$ kg m s$^{-1}$' % sci(p / 1000, 2),
                                         r'$%s$ kg m s$^{-1}$' % sci(0.5 * m * v * v, 2)], 'D',
    r'$v=\dfrac{90}{3.6}=25$ m s$^{-1}$，$p=mv=(3.2\times10^{5})(25)=%s$ kg m s$^{-1}$。A：速率沒有由 km h$^{-1}$ 換成 m s$^{-1}$；B：把 km 當作 m 再除以 1000；C：誤用 $\frac{1}{2}mv^2$。' % sci(p, 2),
    r'$v=\dfrac{90}{3.6}=25$ m s$^{-1}$, $p=mv=(3.2\times10^{5})(25)=%s$ kg m s$^{-1}$. A: speed not converted from km h$^{-1}$ to m s$^{-1}$; B: wrong conversion (extra factor of 1000); C: $\frac{1}{2}mv^2$ used wrongly.' % sci(p, 2)))
assert sci(p, 2) == r'8.0\times10^{6}'

# M3 易：動量的單位
Q.append(mc(1,
    r'下列哪些是動量的單位？\\(1) kg m s$^{-1}$\\(2) N s\\(3) N s$^{-1}$',
    r'Which of the following are units of momentum?\\(1) kg m s$^{-1}$\\(2) N s\\(3) N s$^{-1}$',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'$p=mv$，單位是 kg m s$^{-1}$。又 1 N = 1 kg m s$^{-2}$，所以 1 N s = 1 kg m s$^{-1}$，(2) 正確。N s$^{-1}$ = kg m s$^{-3}$，不是動量的單位。',
    r'$p=mv$ has the unit kg m s$^{-1}$. Since 1 N = 1 kg m s$^{-2}$, 1 N s = 1 kg m s$^{-1}$, so (2) is correct. N s$^{-1}$ = kg m s$^{-3}$, which is not a unit of momentum.'))

# M4 易：壁球撞牆（符號）
m, u, v = 0.024, 40, -30
dp = m * (v - u)
Q.append(mc(1,
    r'一個質量為 0.024 kg 的壁球以 40 m s$^{-1}$ 垂直撞向牆壁，然後以 30 m s$^{-1}$ 沿原路反彈，如下圖所示。取向右（撞向牆的方向）為正，壁球的動量改變是多少？',
    r'A squash ball of mass 0.024 kg hits a wall normally at 40 m s$^{-1}$ and rebounds along its original path at 30 m s$^{-1}$, as shown below. Taking rightwards (towards the wall) as positive, what is the change in momentum of the ball?',
    spu(dp), [spu(-m * (v - u)), spu(m * 10), spu(-m * 10)], 'A',
    r'$\Delta p=mv-mu=(0.024)(-30)-(0.024)(+40)=%s$ kg m s$^{-1}$（負號表示方向向左，即離開牆）。B：符號相反；C、D：反彈速度沒有加負號，只計算了 $0.024\times(40-30)$。' % sf(dp, 3),
    r'$\Delta p=mv-mu=(0.024)(-30)-(0.024)(+40)=%s$ kg m s$^{-1}$ (negative: directed to the left, away from the wall). B: sign reversed; C, D: the rebound velocity was not given a negative sign, giving only $0.024\times(40-30)$.' % sf(dp, 3),
    **figs(wallfig, '40' + U, '30' + U)))
assert sf(dp, 3) == '-1.68'

# M5 易：減速時動量及動量改變的方向
Q.append(mc(1,
    r'一輛汽車向東行駛，並逐漸減速（仍然向東行駛）。下列哪些敍述正確？\\(1) 汽車的動量方向向東。\\(2) 汽車的動量改變方向向西。\\(3) 汽車的動量的量值正在減小。',
    r'A car travelling east is slowing down (it is still moving east). Which of the following statements are correct?\\(1) The momentum of the car is directed east.\\(2) The change in momentum of the car is directed west.\\(3) The magnitude of the momentum of the car is decreasing.',
    st('123'), [st('1'), st('13'), st('23')], 'D',
    r'動量方向與速度相同，所以向東，(1) 正確。取向東為正，$v<u$，$\Delta p=m(v-u)<0$，即動量改變向西，(2) 正確。速率減小，$|p|=mv$ 減小，(3) 正確。',
    r'Momentum is in the direction of the velocity, i.e. east, so (1) is correct. Taking east as positive, $v<u$, so $\Delta p=m(v-u)<0$: the change in momentum is westwards, so (2) is correct. The speed decreases, so $|p|=mv$ decreases: (3) is correct.'))

# M6 中：比較動量（km/h 陷阱）
pA, pB, pC, pD = 2.0e3 * 0.30, 75 * 10, 1100 * 2.0 / 3.6, 0.0080 * 800
assert pB > max(pA, pC, pD) and 1100 * 2.0 > pB
Q.append(mc(2,
    r'下列哪一件物體的動量的量值最大？',
    r'Which of the following objects has the largest magnitude of momentum?',
    ('一名質量為 75 kg、以 10 m s$^{-1}$ 奔跑的短跑運動員', 'a sprinter of mass 75 kg running at 10 m s$^{-1}$'),
    [('一個質量為 $2.0\\times10^{3}$ kg、被吊機以 0.30 m s$^{-1}$ 吊起的貨櫃', 'a container of mass $2.0\\times10^{3}$ kg lifted by a crane at 0.30 m s$^{-1}$'),
     ('一輛質量為 1100 kg、以 2.0 km h$^{-1}$ 緩慢倒車的汽車', 'a car of mass 1100 kg reversing slowly at 2.0 km h$^{-1}$'),
     ('一顆質量為 8.0 g、以 800 m s$^{-1}$ 飛行的子彈', 'a bullet of mass 8.0 g flying at 800 m s$^{-1}$')], 'A',
    r'各動量：短跑運動員 $75\times10=%s$；貨櫃 $(2.0\times10^{3})(0.30)=%s$；汽車 $1100\times\dfrac{2.0}{3.6}=%s$；子彈 $0.0080\times800=%s$（單位均為 kg m s$^{-1}$）。若汽車的速率沒有由 km h$^{-1}$ 換算，會誤得 2200 而選 C。' % (sf(pB, 3), sf(pA, 3), sf(pC, 3), sf(pD, 2)),
    r'Momenta: sprinter $75\times10=%s$; container $(2.0\times10^{3})(0.30)=%s$; car $1100\times\dfrac{2.0}{3.6}=%s$; bullet $0.0080\times800=%s$ (all in kg m s$^{-1}$). Without converting the car’s speed from km h$^{-1}$, one would get 2200 and choose C.' % (sf(pB, 3), sf(pA, 3), sf(pC, 3), sf(pD, 2))))

# M7 中：相同動量，動能之比
Q.append(mc(2,
    r'物體 X 和 Y 的質量分別為 $m$ 和 $4m$，兩者的動量的量值相同。X 的動能與 Y 的動能之比是多少？',
    r'Objects X and Y have masses $m$ and $4m$ respectively. Their momenta have the same magnitude. What is the ratio of the kinetic energy of X to that of Y?',
    '4 : 1', ['1 : 4', '2 : 1', '16 : 1'], 'B',
    r'$KE=\frac{1}{2}mv^2=\dfrac{p^2}{2m}$。$p$ 相同時 $KE\propto\dfrac{1}{m}$，所以 $KE_X:KE_Y=4:1$。A：比例倒轉；C：誤以為 $KE\propto\dfrac{1}{\sqrt m}$；D：誤以為 $KE\propto\dfrac{1}{m^2}$。',
    r'$KE=\frac{1}{2}mv^2=\dfrac{p^2}{2m}$. For the same $p$, $KE\propto\dfrac{1}{m}$, so $KE_X:KE_Y=4:1$. A: ratio inverted; C: $KE\propto\dfrac{1}{\sqrt m}$ wrongly assumed; D: $KE\propto\dfrac{1}{m^2}$ wrongly assumed.'))

# M8 中：上拋至最高點的動量改變
m, u = 0.30, 12
dp = m * (0 - u)
Q.append(mc(2,
    r'一個質量為 0.30 kg 的球以 12 m s$^{-1}$ 被豎直向上拋出。由球離手至到達最高點期間，球的動量改變是多少？空氣阻力可略去不計。',
    r'A ball of mass 0.30 kg is thrown vertically upwards at 12 m s$^{-1}$. What is the change in momentum of the ball from leaving the hand to reaching its highest point? Neglect air resistance.',
    (kp(-dp, 2) + '，向下', kp(-dp, 2) + ', downwards'),
    [(kp(-dp, 2) + '，向上', kp(-dp, 2) + ', upwards'), (kp(-2 * dp, 2) + '，向下', kp(-2 * dp, 2) + ', downwards'), ('零', 'zero')], 'C',
    r'取向上為正：$\Delta p=m(0-u)=0.30(0-12)=-%s$ kg m s$^{-1}$，即 %s kg m s$^{-1}$ 向下。A：方向錯誤（動量減小即動量改變與運動方向相反）；B：計算了球返回拋出點時的動量改變；D：誤以為在最高點動量改變為零。' % (sf(-dp, 2), sf(-dp, 2)),
    r'Taking upwards as positive: $\Delta p=m(0-u)=0.30(0-12)=-%s$ kg m s$^{-1}$, i.e. %s kg m s$^{-1}$ downwards. A: wrong direction (the momentum decreases, so $\Delta p$ is opposite to the motion); B: the change up to the ball’s return to the release point; D: confusing zero momentum at the top with zero change.' % (sf(-dp, 2), sf(-dp, 2))))

# M9 中：落地反彈（由高度求速率）
m, h1, h2 = 0.15, 1.25, 0.80
u = -math.sqrt(2 * g * h1)
v = math.sqrt(2 * g * h2)
dp = m * (v - u)
dpw = m * (abs(u) - v)
Q.append(mc(2,
    r'一個質量為 0.15 kg 的球從地面之上 1.25 m 處由靜止落下，撞地後豎直反彈至 0.80 m 高，如下圖所示。空氣阻力可略去不計。在球與地面碰撞期間，球的動量改變是多少？',
    r'A ball of mass 0.15 kg is released from rest 1.25 m above the floor. It hits the floor and rebounds vertically to a height of 0.80 m, as shown below. Neglect air resistance. What is the change in momentum of the ball during its collision with the floor?',
    (kp(dp) + '，向上', kp(dp) + ', upwards'),
    [(kp(dp) + '，向下', kp(dp) + ', downwards'), (kp(dpw) + '，向上', kp(dpw) + ', upwards'), (kp(dpw) + '，向下', kp(dpw) + ', downwards')], 'A',
    r'由 $v^2=2gh$：撞地速率 $=\sqrt{2(9.81)(1.25)}=%s$ m s$^{-1}$，反彈速率 $=\sqrt{2(9.81)(0.80)}=%s$ m s$^{-1}$。取向上為正：$\Delta p=0.15[(+%s)-(-%s)]=+%s$ kg m s$^{-1}$，向上。C、D：撞地速度沒有加負號，只把兩個速率相減。' % (sf(-u), sf(v), sf(v), sf(-u), sf(dp)),
    r'From $v^2=2gh$: impact speed $=\sqrt{2(9.81)(1.25)}=%s$ m s$^{-1}$, rebound speed $=\sqrt{2(9.81)(0.80)}=%s$ m s$^{-1}$. Taking upwards as positive: $\Delta p=0.15[(+%s)-(-%s)]=+%s$ kg m s$^{-1}$, upwards. C, D: the impact velocity was not given a negative sign, so the speeds were simply subtracted.' % (sf(-u), sf(v), sf(v), sf(-u), sf(dp)),
    **figs(floorfig, '', '', '1.25 m', '0.80 m')))

# M10 中：v–t 圖求 Δp
m = 0.80
dp = m * (-0.40 - 0.60)
Q.append(mc(2,
    r'一架質量為 0.80 kg 的小車在水平路軌上撞向一個緩衝器後反彈。下圖顯示小車的速度 $v$ 隨時間 $t$ 的變化（取向右為正）。在碰撞期間，小車的動量改變是多少？',
    r'A trolley of mass 0.80 kg on a horizontal track hits a buffer and rebounds. The graph shows the variation of the velocity $v$ of the trolley with time $t$ (rightwards is positive). What is the change in momentum of the trolley during the collision?',
    spu(dp, 2), [spu(-dp, 2), spu(-m * 0.20, 2), spu(m * 0.20, 2)], 'B',
    r'由圖：碰撞前 $u=+0.60$ m s$^{-1}$，碰撞後 $v=-0.40$ m s$^{-1}$。$\Delta p=m(v-u)=0.80(-0.40-0.60)=%s$ kg m s$^{-1}$。A：符號相反；C、D：把兩個速率直接相減（$0.60-0.40$）。' % sf(dp, 2),
    r'From the graph: before the collision $u=+0.60$ m s$^{-1}$, after it $v=-0.40$ m s$^{-1}$. $\Delta p=m(v-u)=0.80(-0.40-0.60)=%s$ kg m s$^{-1}$. A: sign reversed; C, D: the two speeds were subtracted directly ($0.60-0.40$).' % sf(dp, 2),
    **same(graph([[(0, 0.6), (1.0, 0.6), (1.2, -0.4), (2.4, -0.4)]], 2.4, 0.8, 0.2, 0.1, 0.4, 0.2,
                 xl=r'$t$ / s', yl=r'$v$ / m s$^{-1}$', ymin=-0.6, c=0.5, fmt=lambda x: '%.1f' % x))))
assert sf(dp, 2) == '-0.80'

# M11 中：s–t 圖求 Δp
m = 1.2
u, v = 1.0 / 2.0, (0.4 - 1.0) / 2.0
dp = m * (v - u)
Q.append(mc(2,
    r'一架質量為 1.2 kg 的小車沿直路軌駛向一道牆，撞牆後沿原路返回。下圖顯示小車與起點的距離 $s$ 隨時間 $t$ 的變化（撞牆時間極短）。取離開起點的方向為正，在碰撞期間小車的動量改變是多少？',
    r'A trolley of mass 1.2 kg moves along a straight track towards a wall, hits it and returns along the same path. The graph shows the variation of the distance $s$ of the trolley from its starting point with time $t$ (the impact time is very short). Taking the direction away from the starting point as positive, what is the change in momentum of the trolley during the collision?',
    spu(dp, 2), [spu(-dp, 2), spu(m * (abs(v) - u), 2), spu(m * (u - abs(v)), 2)], 'C',
    r'斜率 = 速度。撞牆前 $u=\dfrac{1.0}{2.0}=+0.50$ m s$^{-1}$；撞牆後 $v=\dfrac{0.4-1.0}{2.0}=-0.30$ m s$^{-1}$。$\Delta p=1.2(-0.30-0.50)=%s$ kg m s$^{-1}$。A：符號相反；B、D：忽略了速度方向，只把速率相減。' % sf(dp, 2),
    r'Slope = velocity. Before: $u=\dfrac{1.0}{2.0}=+0.50$ m s$^{-1}$; after: $v=\dfrac{0.4-1.0}{2.0}=-0.30$ m s$^{-1}$. $\Delta p=1.2(-0.30-0.50)=%s$ kg m s$^{-1}$. A: sign reversed; B, D: directions ignored, speeds simply subtracted.' % sf(dp, 2),
    **same(graph([[(0, 0), (2.0, 1.0), (4.0, 0.4)]], 4.0, 1.2, 0.25, 0.1, 1.0, 0.2,
                 xl=r'$t$ / s', yl=r'$s$ / m', c=0.45, fmt=lambda x: '%g' % x))))
assert sf(dp, 2) == '-0.96'

# M12 中：U 型彎（速率不變）
Q.append(mc(2,
    r'一輛質量為 $m$ 的汽車以恆定速率 $v$ 駛過一個 U 型彎，行駛方向由向北變為向南。下列哪些敍述正確？\\(1) 汽車的動能不變。\\(2) 汽車的動量不變。\\(3) 汽車的動量改變的量值為 $2mv$。',
    r'A car of mass $m$ goes round a U-turn at a constant speed $v$, so that its direction of travel changes from north to south. Which of the following statements are correct?\\(1) The kinetic energy of the car is unchanged.\\(2) The momentum of the car is unchanged.\\(3) The magnitude of the change in momentum of the car is $2mv$.',
    st('13'), [st('1'), st('12'), st('3')], 'B',
    r'速率不變，所以動能 $\frac{1}{2}mv^2$ 不變，(1) 正確。動量是向量，方向由北變南，動量改變了，(2) 錯。取向北為正：$\Delta p=m(-v)-m(+v)=-2mv$，量值 $2mv$，(3) 正確。',
    r'The speed is constant, so $\frac{1}{2}mv^2$ is unchanged: (1) is correct. Momentum is a vector and its direction changes from north to south, so (2) is wrong. Taking north as positive: $\Delta p=m(-v)-m(+v)=-2mv$, of magnitude $2mv$: (3) is correct.'))

# M13 中：動量改變與動能改變
Q.append(mc(2,
    r'考慮單一件物體。下列哪些情況是可能發生的？\\(1) 物體的動量改變了，但動能不變。\\(2) 物體的動能改變了，但動量不變。\\(3) 物體的動量為零，但動能不為零。',
    r'Consider a single object. Which of the following situations are possible?\\(1) The momentum of the object changes but its kinetic energy is unchanged.\\(2) The kinetic energy of the object changes but its momentum is unchanged.\\(3) The momentum of the object is zero but its kinetic energy is not zero.',
    st('1'), [st('12'), st('13'), st('123')], 'A',
    r'(1) 可能：例如以相同速率反彈，速度方向改變，動量改變，但速率不變，動能不變。(2) 不可能：動能改變即速率改變，$|p|=mv$ 必定改變。(3) 不可能：$p=0$ 即 $v=0$，動能亦為零。',
    r'(1) Possible: e.g. rebounding at the same speed – the direction changes so the momentum changes, but the speed and hence KE stay the same. (2) Impossible: a change in KE means a change in speed, so $|p|=mv$ must change. (3) Impossible: $p=0$ means $v=0$, so KE is also zero.'))

# M14 中：兩物總動量（向量相加）
Q.append(mc(2,
    r'在一條光滑的水平路軌上，小車 A（質量 $m$）以速率 $2v$ 向右運動，小車 B（質量 $3m$）以速率 $v$ 向左運動。兩車的總動量是多少？',
    r'On a smooth horizontal track, trolley A (mass $m$) moves to the right at speed $2v$ and trolley B (mass $3m$) moves to the left at speed $v$. What is the total momentum of the two trolleys?',
    ('$mv$，向左', '$mv$, to the left'),
    [('$mv$，向右', '$mv$, to the right'), ('$5mv$，向左', '$5mv$, to the left'), ('$5mv$，向右', '$5mv$, to the right')], 'D',
    r'取向右為正：$p_\text{總}=m(+2v)+3m(-v)=-mv$，即 $mv$ 向左。B、C：把兩個動量的量值直接相加，忽略了方向；A：方向錯誤。',
    r'Taking rightwards as positive: $p_\text{total}=m(+2v)+3m(-v)=-mv$, i.e. $mv$ to the left. B, C: the magnitudes were added without considering directions; A: wrong direction.'))

# M15 中：無人機上升後下降
m, u, v = 1.5, 4.0, -2.5
dp = m * (v - u)
Q.append(mc(2,
    r'一部質量為 1.5 kg 的無人機以 4.0 m s$^{-1}$ 豎直上升，數秒後以 2.5 m s$^{-1}$ 豎直下降。無人機在這段時間內的動量改變是多少？',
    r'A drone of mass 1.5 kg rises vertically at 4.0 m s$^{-1}$. A few seconds later it descends vertically at 2.5 m s$^{-1}$. What is the change in momentum of the drone during this time?',
    (kp(-dp) + '，向下', kp(-dp) + ', downwards'),
    [(kp(m * 1.5) + '，向下', kp(m * 1.5) + ', downwards'), (kp(-dp) + '，向上', kp(-dp) + ', upwards'), (kp(m * 1.5) + '，向上', kp(m * 1.5) + ', upwards')], 'B',
    r'取向上為正：$u=+4.0$ m s$^{-1}$，$v=-2.5$ m s$^{-1}$。$\Delta p=1.5(-2.5-4.0)=-%s$ kg m s$^{-1}$，即 %s kg m s$^{-1}$ 向下。A、D：下降速度沒有加負號，只計 $1.5\times(4.0-2.5)$；C：方向錯誤。' % (sf(-dp), sf(-dp)),
    r'Taking upwards as positive: $u=+4.0$ m s$^{-1}$, $v=-2.5$ m s$^{-1}$. $\Delta p=1.5(-2.5-4.0)=-%s$ kg m s$^{-1}$, i.e. %s kg m s$^{-1}$ downwards. A, D: the downward velocity was not made negative, giving $1.5\times(4.0-2.5)$; C: wrong direction.' % (sf(-dp), sf(-dp))))
assert sf(-dp) == '9.75'

# M16 中：已知 Δp 求末速度
m, u, dp = 0.50, 6.0, -4.5
v = (m * u + dp) / m
Q.append(mc(2,
    r'在氣墊桌上，一個質量為 0.50 kg 的圓盤以 6.0 m s$^{-1}$ 向右滑行。圓盤撞到桌邊後，動量改變為 4.5 kg m s$^{-1}$，方向向左。圓盤在碰撞後的速度是多少？',
    r'On an air table, a puck of mass 0.50 kg slides to the right at 6.0 m s$^{-1}$. After hitting the edge of the table, its change in momentum is 4.5 kg m s$^{-1}$ to the left. What is the velocity of the puck after the collision?',
    (ms(-v, 2) + '，向左', ms(-v, 2) + ' to the left'),
    [(ms(u - dp / m, 2) + '，向右', ms(u - dp / m, 2) + ' to the right'), (ms(-v, 2) + '，向右', ms(-v, 2) + ' to the right'),
     (ms(-dp / m, 2) + '，向左', ms(-dp / m, 2) + ' to the left')], 'C',
    r'取向右為正：$\Delta p=-4.5$ kg m s$^{-1}$。$mv=mu+\Delta p=0.50(6.0)-4.5=-1.5$ kg m s$^{-1}$，$v=\dfrac{-1.5}{0.50}=-3.0$ m s$^{-1}$，即 3.0 m s$^{-1}$ 向左。A：把 $\Delta p$ 當作正數加上去；B：方向錯誤；D：只計算了 $\Delta v=\dfrac{\Delta p}{m}$。',
    r'Taking rightwards as positive: $\Delta p=-4.5$ kg m s$^{-1}$. $mv=mu+\Delta p=0.50(6.0)-4.5=-1.5$ kg m s$^{-1}$, so $v=\dfrac{-1.5}{0.50}=-3.0$ m s$^{-1}$, i.e. 3.0 m s$^{-1}$ to the left. A: $\Delta p$ added as a positive quantity; B: wrong direction; D: only $\Delta v=\dfrac{\Delta p}{m}$ was found.'))
assert sf(v, 2) == '-3.0'

# M17 中：已知 |Δp| 求反彈速率
m, u, dpm = 0.60, 3.0, 3.0
vv = dpm / m - u
Q.append(mc(2,
    r'一個質量為 0.60 kg 的球沿水平地面以 3.0 m s$^{-1}$ 滾向一道牆，撞牆後沿原路反彈。碰撞期間球的動量改變的量值為 3.0 kg m s$^{-1}$。球反彈的速率是多少？',
    r'A ball of mass 0.60 kg rolls along a level floor at 3.0 m s$^{-1}$ towards a wall and rebounds along its original path. The magnitude of the change in momentum of the ball during the collision is 3.0 kg m s$^{-1}$. What is the rebound speed of the ball?',
    ms(vv, 2), [ms(dpm / m, 2), ms(dpm / m + u, 2), ms(u, 2)], 'D',
    r'取撞向牆的方向為正：$\Delta p=m(-v)-mu=-m(v+u)$，所以 $m(v+u)=3.0$，$v+3.0=\dfrac{3.0}{0.60}=5.0$，$v=%s$ m s$^{-1}$。A：把 $\dfrac{\Delta p}{m}$ 當作反彈速率；B：反彈速度沒有加負號，得 $v-u=5.0$；C：誤以為以相同速率反彈。' % sf(vv, 2),
    r'Taking the direction towards the wall as positive: $\Delta p=m(-v)-mu=-m(v+u)$, so $m(v+u)=3.0$, $v+3.0=\dfrac{3.0}{0.60}=5.0$, $v=%s$ m s$^{-1}$. A: $\dfrac{\Delta p}{m}$ taken as the rebound speed; B: the rebound velocity was not made negative, giving $v-u=5.0$; C: rebound at the same speed wrongly assumed.' % sf(vv, 2)))

# M18 難：反彈保留 60% 動能
k = math.sqrt(0.60)
Q.append(mc(3,
    r'一個質量為 $m$ 的球以速率 $u$ 垂直撞向牆壁，然後沿原路反彈。反彈後球的動能是撞牆前的 60%。球的動量改變的量值是多少？',
    r'A ball of mass $m$ hits a wall normally at speed $u$ and rebounds along its original path. After rebounding, its kinetic energy is 60% of that before the impact. What is the magnitude of the change in momentum of the ball?',
    '$%s\\,mu$' % sf(1 + k, 3), ['$%s\\,mu$' % sf(1.6, 3), '$%s\\,mu$' % sf(1 - k, 3), '$%s\\,mu$' % sf(0.4, 3)], 'B',
    r'$KE\propto v^2$：$v^2=0.60u^2$，$v=\sqrt{0.60}\,u=%s\,u$。取撞向牆的方向為正：$\Delta p=m(-%s\,u)-mu=-%s\,mu$，量值 $%s\,mu$。A：誤以為速率也是 60%%；C：反彈速度沒有加負號；D：誤以為速率是 60%% 且沒有加負號。' % (sf(k, 3), sf(k, 3), sf(1 + k, 3), sf(1 + k, 3)),
    r'$KE\propto v^2$: $v^2=0.60u^2$, $v=\sqrt{0.60}\,u=%s\,u$. Taking the direction towards the wall as positive: $\Delta p=m(-%s\,u)-mu=-%s\,mu$, of magnitude $%s\,mu$. A: speed wrongly taken as 60%%; C: rebound velocity not made negative; D: both errors.' % (sf(k, 3), sf(k, 3), sf(1 + k, 3), sf(1 + k, 3))))
assert sf(1 + k, 3) == '1.77'

# M19 中：相同動能，動量之比
r = math.sqrt(2.0 / 8.0)
Q.append(mc(2,
    r'物體 P 和 Q 的質量分別為 2.0 kg 和 8.0 kg，兩者的動能相同。P 的動量的量值與 Q 的動量的量值之比是多少？',
    r'Objects P and Q have masses 2.0 kg and 8.0 kg respectively. They have the same kinetic energy. What is the ratio of the magnitude of the momentum of P to that of Q?',
    '1 : 2', ['2 : 1', '1 : 4', '4 : 1'], 'D',
    r'$p=\sqrt{2m\,KE}$。動能相同時 $p\propto\sqrt m$：$\dfrac{p_P}{p_Q}=\sqrt{\dfrac{2.0}{8.0}}=\dfrac{1}{2}$。A：比例倒轉；B：誤以為 $p\propto m$；C：誤以為 $p\propto\dfrac{1}{m}$。',
    r'$p=\sqrt{2m\,KE}$. For the same KE, $p\propto\sqrt m$: $\dfrac{p_P}{p_Q}=\sqrt{\dfrac{2.0}{8.0}}=\dfrac{1}{2}$. A: ratio inverted; B: $p\propto m$ wrongly assumed; C: $p\propto\dfrac{1}{m}$ wrongly assumed.'))
assert r == 0.5

# M20 易：動量是向量
Q.append(mc(1,
    r'兩輛相同的汽車在一條筆直的公路上以相同速率相向行駛。下列哪一個物理量對兩輛汽車來說是相同的？',
    r'Two identical cars travel towards each other along a straight road at the same speed. Which of the following quantities is the same for the two cars?',
    ('動能', 'kinetic energy'), [('動量', 'momentum'), ('速度', 'velocity'), ('在 1 s 內的位移', 'displacement in 1 s')], 'C',
    r'動能是純量，只與質量和速率有關，兩車相同。動量、速度和位移都是向量，兩車方向相反，所以不同。',
    r'Kinetic energy is a scalar depending only on mass and speed, so it is the same. Momentum, velocity and displacement are vectors; the two cars move in opposite directions, so these differ.'))

# M21 易：雞蛋落地停下
m, u = 0.060, 5.0
dp = m * u
Q.append(mc(1,
    r'一隻質量為 60 g 的雞蛋落地時的速率為 5.0 m s$^{-1}$，撞地後停下而沒有反彈。雞蛋的動量改變的量值是多少？',
    r'An egg of mass 60 g hits the floor at 5.0 m s$^{-1}$ and stops without rebounding. What is the magnitude of the change in momentum of the egg?',
    kp(dp, 2), [kp(60 * u, 2), sf(0.5 * m * u * u, 2) + ' J', kp(dp / 2, 2)], 'B',
    r'$|\Delta p|=m|0-u|=(0.060)(5.0)=%s$ kg m s$^{-1}$。A：質量沒有由 g 換成 kg；C：計算了動能；D：誤用 $\frac{1}{2}mv$。' % sf(dp, 2),
    r'$|\Delta p|=m|0-u|=(0.060)(5.0)=%s$ kg m s$^{-1}$. A: mass not converted from g to kg; C: kinetic energy calculated instead; D: $\frac{1}{2}mv$ used wrongly.' % sf(dp, 2)))

# M22 中：汽車減速 km/h
m, u, v = 1250, 72 / 3.6, 36 / 3.6
dp = m * (v - u)
Q.append(mc(2,
    r'一輛質量為 1250 kg 的汽車在筆直的公路上行駛，速率由 72 km h$^{-1}$ 減至 36 km h$^{-1}$，行駛方向不變。取汽車的行駛方向為正，汽車的動量改變是多少？',
    r'A car of mass 1250 kg travels along a straight road. Its speed decreases from 72 km h$^{-1}$ to 36 km h$^{-1}$ without change in direction. Taking the direction of travel as positive, what is the change in momentum of the car?',
    r'$%s$ kg m s$^{-1}$' % sci(dp, 3),
    [r'$%s$ kg m s$^{-1}$' % sci(m * (36 - 72), 3), r'$%s$ kg m s$^{-1}$' % sci(-dp, 3), r'$%s$ kg m s$^{-1}$' % sci(-m * (u + v), 3)], 'C',
    r'$u=\dfrac{72}{3.6}=20$ m s$^{-1}$，$v=\dfrac{36}{3.6}=10$ m s$^{-1}$。$\Delta p=1250(10-20)=%s$ kg m s$^{-1}$。A：沒有把 km h$^{-1}$ 換成 m s$^{-1}$；B：符號錯誤（減速時 $\Delta p$ 與運動方向相反）；D：誤把末速度當作反方向。' % sci(dp, 3),
    r'$u=\dfrac{72}{3.6}=20$ m s$^{-1}$, $v=\dfrac{36}{3.6}=10$ m s$^{-1}$. $\Delta p=1250(10-20)=%s$ kg m s$^{-1}$. A: km h$^{-1}$ not converted to m s$^{-1}$; B: wrong sign (when slowing down, $\Delta p$ is opposite to the motion); D: final velocity wrongly taken as reversed.' % sci(dp, 3)))
assert sci(dp, 3) == r'-1.25\times10^{4}'

# M23 易：乒乓球被拍回
m, u, v = 2.7e-3, 15, 25
dp = m * (u + v)
Q.append(mc(1,
    r'一個質量為 2.7 g 的乒乓球以 15 m s$^{-1}$ 飛向球拍，被拍後以 25 m s$^{-1}$ 沿相反方向飛回。乒乓球的動量改變的量值是多少？',
    r'A table-tennis ball of mass 2.7 g flies towards a bat at 15 m s$^{-1}$ and is hit back in the opposite direction at 25 m s$^{-1}$. What is the magnitude of the change in momentum of the ball?',
    kp(dp, 3), [kp(m * (v - u), 3), kp(2.7 * (u + v), 3), kp(m * u, 3)], 'D',
    r'取飛回的方向為正：$\Delta p=m[(+25)-(-15)]=(2.7\times10^{-3})(40)=%s$ kg m s$^{-1}$。A：入射速度沒有加負號，只計 $m(25-15)$；B：質量沒有換成 kg；C：只計算了球停下所需的動量改變。' % sf(dp, 3),
    r'Taking the return direction as positive: $\Delta p=m[(+25)-(-15)]=(2.7\times10^{-3})(40)=%s$ kg m s$^{-1}$. A: incoming velocity not made negative, giving $m(25-15)$; B: mass not converted to kg; C: only the change needed to stop the ball was found.' % sf(dp, 3)))
assert sf(dp, 3) == '0.108'

# M24 易：p–v 圖斜率 = 質量
Q.append(mc(1,
    r'下圖顯示兩件物體 X 和 Y 的動量 $p$ 隨速度 $v$ 的變化。下列哪一項正確？',
    r'The graph shows how the momentum $p$ of two objects X and Y varies with their velocity $v$. Which of the following is correct?',
    ('X 的質量較大', 'X has the larger mass'),
    [('Y 的質量較大', 'Y has the larger mass'), ('X 和 Y 的質量相同', 'X and Y have the same mass'),
     ('不能判斷，因為圖中沒有顯示兩件物體的動能', 'It cannot be decided, as the graph does not show their kinetic energies')], 'A',
    r'$p=mv$，所以 $p$–$v$ 圖是穿過原點的直線，斜率等於質量。X 的線較斜，所以 X 的質量較大（X 的質量 $=\dfrac{6}{2}=3$ kg，Y 的質量 $=\dfrac{2}{4}=0.5$ kg）。',
    r'$p=mv$, so the $p$–$v$ graph is a straight line through the origin with slope equal to the mass. X has the steeper line, so X has the larger mass (X: $\dfrac{6}{2}=3$ kg; Y: $\dfrac{2}{4}=0.5$ kg).',
    **same(graph([[(0, 0), (2.4, 7.2)], [(0, 0), (4.8, 2.4 * 2 / 2)]], 5, 8, 0.5, 1, 1, 2,
                 xl=r'$v$ / m s$^{-1}$', yl=r'$p$ / kg m s$^{-1}$', c=0.45,
                 extra=[(2.4, 7.2, 'X', 'right'), (4.8, 2.4 * 2 / 2 + 0.4, 'Y', 'above')]))))

# M25 中：p–t 圖求速度
m = 2.0
Q.append(mc(2,
    r'一件質量為 2.0 kg 的物體沿直線運動。下圖顯示其動量 $p$ 隨時間 $t$ 的變化。物體在 $t=3.0$ s 時的速率是多少？',
    r'An object of mass 2.0 kg moves along a straight line. The graph shows the variation of its momentum $p$ with time $t$. What is the speed of the object at $t=3.0$ s?',
    ms(10 / m, 2), [ms((10 - 4) / m, 2), ms((10 - 4) / 3.0, 2), ms(10, 2)], 'B',
    r'由圖，$t=3.0$ s 時 $p=10$ kg m s$^{-1}$，$v=\dfrac{p}{m}=\dfrac{10}{2.0}=5.0$ m s$^{-1}$。A：用了動量改變 $\dfrac{10-4}{2.0}$，即速度的改變；C：計算了斜率（合力）；D：把動量當作速率。',
    r'From the graph, $p=10$ kg m s$^{-1}$ at $t=3.0$ s, so $v=\dfrac{p}{m}=\dfrac{10}{2.0}=5.0$ m s$^{-1}$. A: used $\dfrac{10-4}{2.0}$, which is the change in velocity; C: the slope (net force) was calculated; D: momentum taken as speed.',
    **same(graph([[(0, 4), (3, 10), (4, 10)]], 4, 12, 0.5, 1, 1, 2,
                 xl=r'$t$ / s', yl=r'$p$ / kg m s$^{-1}$', c=0.4))))

# M26 中：由動量求動能
m, p = 0.50, 3.0
KE = p * p / (2 * m)
Q.append(mc(2,
    r'一個質量為 0.50 kg 的球的動量的量值為 3.0 kg m s$^{-1}$。球的動能是多少？',
    r'A ball of mass 0.50 kg has momentum of magnitude 3.0 kg m s$^{-1}$. What is the kinetic energy of the ball?',
    sf(KE, 2) + ' J', [sf(p * p / m, 2) + ' J', sf(0.5 * m * (p / m), 2) + ' J', sf(0.5 * p * p * m, 3) + ' J'], 'A',
    r'$v=\dfrac{p}{m}=\dfrac{3.0}{0.50}=6.0$ m s$^{-1}$，$KE=\frac{1}{2}mv^2=\frac{1}{2}(0.50)(6.0)^2=%s$ J（或 $KE=\dfrac{p^2}{2m}$）。B：漏了 $\frac{1}{2}$；C：漏了平方，計算了 $\frac{1}{2}mv$；D：把 $m$ 放錯位置，計算了 $\frac{1}{2}p^2m$。' % sf(KE, 2),
    r'$v=\dfrac{p}{m}=\dfrac{3.0}{0.50}=6.0$ m s$^{-1}$, $KE=\frac{1}{2}mv^2=\frac{1}{2}(0.50)(6.0)^2=%s$ J (or $KE=\dfrac{p^2}{2m}$). B: $\frac{1}{2}$ omitted; C: square omitted, giving $\frac{1}{2}mv$; D: $m$ misplaced, giving $\frac{1}{2}p^2m$.' % sf(KE, 2)))

# M27 易：速率加倍
Q.append(mc(1,
    r'一件物體的速率增至原來的 2 倍。物體的動量的量值和動能各變為原來的多少倍？',
    r'The speed of an object is doubled. By what factors do the magnitude of its momentum and its kinetic energy change?',
    ('動量：2 倍；動能：4 倍', 'momentum: 2 times; kinetic energy: 4 times'),
    [('動量：2 倍；動能：2 倍', 'momentum: 2 times; kinetic energy: 2 times'),
     ('動量：4 倍；動能：2 倍', 'momentum: 4 times; kinetic energy: 2 times'),
     ('動量：4 倍；動能：4 倍', 'momentum: 4 times; kinetic energy: 4 times')], 'D',
    r'$p=mv\propto v$，所以動量變為 2 倍；$KE=\frac{1}{2}mv^2\propto v^2$，所以動能變為 $2^2=4$ 倍。',
    r'$p=mv\propto v$, so the momentum is doubled; $KE=\frac{1}{2}mv^2\propto v^2$, so the KE becomes $2^2=4$ times.'))

# M28 易：已給正負號
m, u, v = 4.0, -3.0, 2.0
dp = m * (v - u)
Q.append(mc(1,
    r'取向北為正。一件質量為 4.0 kg 的物體的速度由 $-3.0$ m s$^{-1}$ 變為 $+2.0$ m s$^{-1}$。物體的動量改變是多少？',
    r'Take north as positive. The velocity of an object of mass 4.0 kg changes from $-3.0$ m s$^{-1}$ to $+2.0$ m s$^{-1}$. What is the change in momentum of the object?',
    spu(dp, 2), [spu(-dp, 2), spu(-m * (2.0 - 3.0), 2), spu(m * (2.0 - 3.0), 2)], 'C',
    r'$\Delta p=m(v-u)=4.0[(+2.0)-(-3.0)]=+%s$ kg m s$^{-1}$，即 %s kg m s$^{-1}$ 向北。A：計算了 $m(u-v)$；B：用了 $m(3.0-2.0)$；D：漏了初速度的負號，計算了 $m(2.0-3.0)$。' % (sf(dp, 2), sf(dp, 2)),
    r'$\Delta p=m(v-u)=4.0[(+2.0)-(-3.0)]=+%s$ kg m s$^{-1}$, i.e. %s kg m s$^{-1}$ northwards. A: $m(u-v)$ calculated; B: $m(3.0-2.0)$ used; D: negative sign of the initial velocity omitted, giving $m(2.0-3.0)$.' % (sf(dp, 2), sf(dp, 2))))

# M29 中：彈跳球的 v–t 圖
m = 0.10
dp = m * (4.0 - (-6.0))
Q.append(mc(2,
    r'一個質量為 0.10 kg 的球由靜止落下，撞地後反彈。下圖顯示球的速度 $v$ 隨時間 $t$ 的變化（取向上為正）。在球與地面碰撞期間，球的動量改變是多少？',
    r'A ball of mass 0.10 kg is released from rest. It hits the ground and rebounds. The graph shows the variation of the velocity $v$ of the ball with time $t$ (upwards is positive). What is the change in momentum of the ball during its collision with the ground?',
    spu(dp, 2), [spu(m * (6.0 - 4.0), 2), spu(-dp, 2), spu(-m * (6.0 - 4.0), 2)], 'B',
    r'由圖：撞地前 $v=-6.0$ m s$^{-1}$（向下），撞地後 $v=+4.0$ m s$^{-1}$（向上）。$\Delta p=0.10[(+4.0)-(-6.0)]=+%s$ kg m s$^{-1}$。A、D：把兩個速率相減，忽略了方向改變；C：符號相反。' % sf(dp, 2),
    r'From the graph: just before impact $v=-6.0$ m s$^{-1}$ (downwards); just after, $v=+4.0$ m s$^{-1}$ (upwards). $\Delta p=0.10[(+4.0)-(-6.0)]=+%s$ kg m s$^{-1}$. A, D: the speeds were subtracted, ignoring the change in direction; C: sign reversed.' % sf(dp, 2),
    **same(graph([[(0, 0), (0.6, -6.0)], [(0.6, -6.0), (0.6, 4.0)], [(0.6, 4.0), (1.0, 0), (1.4, -4.0)]], 1.4, 6, 0.1, 1, 0.2, 2,
                 xl=r'$t$ / s', yl=r'$v$ / m s$^{-1}$', ymin=-8, c=0.4, fmt=lambda x: '%g' % x))))
assert sf(dp, 2) == '1.0'

# M30 難：由 Δp 求反彈高度
m, h1, dp = 0.20, 1.80, 2.0
u = math.sqrt(2 * g * h1)
v = dp / m - u
h2 = v * v / (2 * g)
Q.append(mc(3,
    r'一個質量為 0.20 kg 的球從地面之上 1.80 m 處由靜止落下，撞地後豎直反彈。碰撞期間球的動量改變為 2.0 kg m s$^{-1}$，方向向上。球反彈後能升至多高？空氣阻力可略去不計。',
    r'A ball of mass 0.20 kg is released from rest 1.80 m above the ground. It hits the ground and rebounds vertically. During the collision, its change in momentum is 2.0 kg m s$^{-1}$ upwards. How high does the ball rise after rebounding? Neglect air resistance.',
    sf(h2, 2) + ' m', [sf((dp / m) ** 2 / (2 * g), 3) + ' m', sf((dp / m + u) ** 2 / (2 * g), 3) + ' m', sf(dp ** 2 / (2 * g), 2) + ' m'], 'D',
    r'撞地速率 $u=\sqrt{2(9.81)(1.80)}=%s$ m s$^{-1}$。取向上為正：$\Delta p=m[v-(-u)]$，$2.0=0.20(v+%s)$，$v=%s$ m s$^{-1}$。$h=\dfrac{v^2}{2g}=%s$ m。A：把 $\dfrac{\Delta p}{m}$ 當作反彈速率；B：撞地速度沒有加負號，得 $v=10+%s$；C：把 $\Delta p$ 的數值當作反彈速率。' % (sf(u), sf(u), sf(v), sf(h2, 2), sf(u)),
    r'Impact speed $u=\sqrt{2(9.81)(1.80)}=%s$ m s$^{-1}$. Taking upwards as positive: $\Delta p=m[v-(-u)]$, $2.0=0.20(v+%s)$, $v=%s$ m s$^{-1}$. $h=\dfrac{v^2}{2g}=%s$ m. A: $\dfrac{\Delta p}{m}$ taken as the rebound speed; B: impact velocity not made negative, giving $v=10+%s$; C: the value of $\Delta p$ taken as the rebound speed.' % (sf(u), sf(u), sf(v), sf(h2, 2), sf(u))))

# M31 難：由動能求動量改變
m, K1, K2 = 0.20, 10.0, 2.5
u, v = math.sqrt(2 * K1 / m), math.sqrt(2 * K2 / m)
dp = m * (u + v)
Q.append(mc(3,
    r'一個質量為 0.20 kg 的球撞向牆壁後沿原路反彈。撞牆前球的動能為 10 J，反彈後為 2.5 J。球的動量改變的量值是多少？',
    r'A ball of mass 0.20 kg hits a wall and rebounds along its original path. Its kinetic energy is 10 J before the impact and 2.5 J after rebounding. What is the magnitude of the change in momentum of the ball?',
    kp(dp, 2), [kp(m * (u - v), 2), kp(math.sqrt(2 * m * (K1 - K2)), 3), kp(m * u, 2)], 'A',
    r'$u=\sqrt{\dfrac{2(10)}{0.20}}=%s$ m s$^{-1}$，$v=\sqrt{\dfrac{2(2.5)}{0.20}}=%s$ m s$^{-1}$。取撞向牆的方向為正：$\Delta p=0.20(-%s-%s)=-%s$ kg m s$^{-1}$，量值 %s kg m s$^{-1}$。B：反彈速度沒有加負號；C：誤用動能的損失 $\sqrt{2m\,\Delta KE}$；D：只計算了撞牆前的動量。' % (sf(u, 2), sf(v, 2), sf(v, 2), sf(u, 2), sf(dp, 2), sf(dp, 2)),
    r'$u=\sqrt{\dfrac{2(10)}{0.20}}=%s$ m s$^{-1}$, $v=\sqrt{\dfrac{2(2.5)}{0.20}}=%s$ m s$^{-1}$. Taking the direction towards the wall as positive: $\Delta p=0.20(-%s-%s)=-%s$ kg m s$^{-1}$, magnitude %s kg m s$^{-1}$. B: rebound velocity not made negative; C: the loss of KE wrongly used in $\sqrt{2m\,\Delta KE}$; D: only the initial momentum was found.' % (sf(u, 2), sf(v, 2), sf(v, 2), sf(u, 2), sf(dp, 2), sf(dp, 2))))
assert sf(dp, 2) == '3.0'

# M32 難：Δp 及 ΔKE 同時判斷
m, p1, p2 = 2.0, 6.0, -2.0
dp = p2 - p1
dK = p2 ** 2 / (2 * m) - p1 ** 2 / (2 * m)
Q.append(mc(3,
    r'一件質量為 2.0 kg 的物體的動量由 6.0 kg m s$^{-1}$（向東）變為 2.0 kg m s$^{-1}$（向西）。下列哪一項正確描述物體的動量改變及動能的改變？',
    r'The momentum of an object of mass 2.0 kg changes from 6.0 kg m s$^{-1}$ (east) to 2.0 kg m s$^{-1}$ (west). Which of the following correctly describes the change in momentum and the change in kinetic energy of the object?',
    ('動量改變：8.0 kg m s$^{-1}$ 向西；動能減少 8.0 J', 'change in momentum: 8.0 kg m s$^{-1}$ west; KE decreases by 8.0 J'),
    [('動量改變：4.0 kg m s$^{-1}$ 向西；動能減少 8.0 J', 'change in momentum: 4.0 kg m s$^{-1}$ west; KE decreases by 8.0 J'),
     ('動量改變：8.0 kg m s$^{-1}$ 向東；動能減少 8.0 J', 'change in momentum: 8.0 kg m s$^{-1}$ east; KE decreases by 8.0 J'),
     ('動量改變：8.0 kg m s$^{-1}$ 向西；動能減少 16 J', 'change in momentum: 8.0 kg m s$^{-1}$ west; KE decreases by 16 J')], 'C',
    r'取向東為正：$\Delta p=(-2.0)-(+6.0)=-8.0$ kg m s$^{-1}$，即 8.0 kg m s$^{-1}$ 向西。$KE=\dfrac{p^2}{2m}$：由 $\dfrac{6.0^2}{4.0}=9.0$ J 變為 $\dfrac{2.0^2}{4.0}=1.0$ J，減少 %s J。A：把兩個動量的量值相減；B：方向錯誤；D：漏了 $\frac{1}{2}$，用了 $\dfrac{p^2}{m}$。' % sf(-dK, 2),
    r'Taking east as positive: $\Delta p=(-2.0)-(+6.0)=-8.0$ kg m s$^{-1}$, i.e. 8.0 kg m s$^{-1}$ west. $KE=\dfrac{p^2}{2m}$: from $\dfrac{6.0^2}{4.0}=9.0$ J to $\dfrac{2.0^2}{4.0}=1.0$ J, a decrease of %s J. A: magnitudes of momentum subtracted; B: wrong direction; D: $\frac{1}{2}$ omitted, using $\dfrac{p^2}{m}$.' % sf(-dK, 2)))
assert dp == -8.0 and dK == -8.0

# M33 難：泥膠球與橡膠球
k = math.sqrt(0.64)
Q.append(mc(3,
    r'兩個質量相同的球 X 和 Y 以相同速率垂直撞向同一道牆。X 是泥膠球，撞牆後黏在牆上；Y 是橡膠球，撞牆後沿原路反彈，反彈後的動能是撞牆前的 64%。Y 的動量改變的量值與 X 的動量改變的量值之比是多少？',
    r'Two balls X and Y of the same mass hit the same wall normally at the same speed. X is a ball of plasticine and sticks to the wall; Y is a rubber ball which rebounds along its original path with 64% of its kinetic energy before the impact. What is the ratio of the magnitude of the change in momentum of Y to that of X?',
    '%s : 1' % sf(1 + k, 2), ['%s : 1' % sf(1.64, 3), '%s : 1' % sf(1 - k, 2), '2 : 1'], 'D',
    r'Y 的反彈速率 $v=\sqrt{0.64}\,u=0.8u$。取撞向牆的方向為正：X：$|\Delta p|=mu$；Y：$|\Delta p|=m(0.8u+u)=1.8mu$。比例 $=1.8:1$。A：把動能的比例 0.64 直接當作速率的比例；B：反彈速度沒有加負號，得 $m(u-0.8u)$；C：誤以為以相同速率反彈。',
    r'Rebound speed of Y: $v=\sqrt{0.64}\,u=0.8u$. Taking the direction towards the wall as positive: X: $|\Delta p|=mu$; Y: $|\Delta p|=m(0.8u+u)=1.8mu$. Ratio $=1.8:1$. A: the KE ratio 0.64 taken as the speed ratio; B: rebound velocity not made negative, giving $m(u-0.8u)$; C: rebound at the same speed wrongly assumed.'))

# =====================================================================
# 衝量與 F–t 圖：MC 17 題
# =====================================================================
T = 'impulse'

# I1 易：恆力的衝量
F, t = 12, 0.25
Q.append(mc(1,
    r'一名學生以 12 N 的恆力推一架小車，歷時 0.25 s。推力作用於小車的衝量的量值是多少？',
    r'A student pushes a trolley with a constant force of 12 N for 0.25 s. What is the magnitude of the impulse of the pushing force on the trolley?',
    sf(F * t, 2) + NS, [sf(F / t, 2) + NS, sf(t / F, 2) + NS, sf(F * t / 2, 2) + NS], 'B',
    r'衝量 $=Ft=(12)(0.25)=%s$ N s。A：計算了 $\dfrac{F}{t}$；C：計算了 $\dfrac{t}{F}$；D：恆力不需乘 $\frac{1}{2}$（F–t 圖是長方形，不是三角形）。' % sf(F * t, 2),
    r'Impulse $=Ft=(12)(0.25)=%s$ N s. A: $\dfrac{F}{t}$ calculated; C: $\dfrac{t}{F}$ calculated; D: no factor $\frac{1}{2}$ for a constant force (the F–t graph is a rectangle, not a triangle).' % sf(F * t, 2)))

# I2 易：衝量的性質
Q.append(mc(1,
    r'下列有關衝量的敍述，哪些正確？\\(1) 衝量是向量。\\(2) 衝量的方向與作用力的方向相同。\\(3) 物體所受合力的衝量等於物體的動能改變。',
    r'Which of the following statements about impulse are correct?\\(1) Impulse is a vector.\\(2) The direction of an impulse is the same as that of the force.\\(3) The impulse of the net force on an object equals the change in kinetic energy of the object.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'衝量 $=F\Delta t$，$F$ 是向量而 $\Delta t$ 是純量，所以衝量是向量，方向與力相同，(1)、(2) 正確。合力的衝量等於動量改變，不是動能改變（合力所作的功才等於動能改變），(3) 錯。',
    r'Impulse $=F\Delta t$; $F$ is a vector and $\Delta t$ a scalar, so impulse is a vector in the direction of the force: (1) and (2) are correct. The impulse of the net force equals the change in momentum, not the change in KE (it is the work done by the net force that equals the change in KE), so (3) is wrong.'))

# I3 易：三角形 F–t 圖面積
Fm, T_ = 600, 5e-3
I = 0.5 * Fm * T_
Q.append(mc(1,
    r'球棒擊球時，球棒作用於球的力 $F$ 隨時間 $t$ 的變化如下圖所示。球棒作用於球的衝量的量值是多少？',
    r'When a bat hits a ball, the force $F$ exerted by the bat on the ball varies with time $t$ as shown in the graph. What is the magnitude of the impulse exerted by the bat on the ball?',
    sf(I, 2) + NS, [sf(Fm * T_, 2) + NS, sf(0.5 * Fm * 5, 2) + NS, sf(0.5 * Fm * 2.5e-3, 2) + NS], 'D',
    r'衝量 = F–$t$ 圖下的面積 $=\frac{1}{2}(600)(5\times10^{-3})=%s$ N s。A：漏了 $\frac{1}{2}$，把面積當作長方形；B：時間沒有由 ms 換成 s；C：只計算了力上升部分的面積。' % sf(I, 2),
    r'Impulse = area under the F–$t$ graph $=\frac{1}{2}(600)(5\times10^{-3})=%s$ N s. A: $\frac{1}{2}$ omitted (area treated as a rectangle); B: time not converted from ms to s; C: only the area of the rising part was found.' % sf(I, 2),
    **same(graph([[(0, 0), (2.5, 600), (5, 0)]], 6, 700, 0.5, 50, 1, 100, xl=r'$t$ / ms', yl=r'$F$ / N', c=0.45))))
assert sf(I, 2) == '1.5'

# I4 易：長方形 F–t 圖 → 末速度
m, F, t = 2.0, 40, 0.30
v = F * t / m
Q.append(mc(1,
    r'一件質量為 2.0 kg 的物體原本靜止在光滑水平面上。一個水平力 $F$ 作用於物體，$F$ 隨時間 $t$ 的變化如下圖所示。物體最後的速率是多少？',
    r'An object of mass 2.0 kg is initially at rest on a smooth horizontal surface. A horizontal force $F$ acts on it, varying with time $t$ as shown in the graph. What is the final speed of the object?',
    ms(v, 2), [ms(F * t * m, 2), ms(v / 2, 2), ms(F * t, 2)], 'A',
    r'衝量 = 面積 $=(40)(0.30)=12$ N s $=\Delta p$。$v=\dfrac{12}{2.0}=%s$ m s$^{-1}$。B：把衝量乘以質量；C：誤把長方形面積乘 $\frac{1}{2}$；D：把衝量的數值當作速率。' % sf(v, 2),
    r'Impulse = area $=(40)(0.30)=12$ N s $=\Delta p$. $v=\dfrac{12}{2.0}=%s$ m s$^{-1}$. B: impulse multiplied by the mass; C: a factor $\frac{1}{2}$ wrongly applied to a rectangle; D: the value of the impulse taken as the speed.' % sf(v, 2),
    **same(graph([[(0, 0), (0, 40), (0.30, 40), (0.30, 0), (0.45, 0)]], 0.5, 50, 0.05, 5, 0.1, 10,
                 xl=r'$t$ / s', yl=r'$F$ / N', c=0.45, fmt=lambda x: '%g' % x))))

# I5 中：梯形 F–t 圖 → 排球速率
m = 0.27
area = 0.5 * 1e-3 * 800 + 2e-3 * 800 + 0.5 * 2e-3 * 800
v = area / m
Q.append(mc(2,
    r'一個質量為 0.27 kg 的排球在發球前於最高點瞬時靜止。手擊球時，手作用於球的力 $F$ 隨時間 $t$ 的變化如下圖所示（可略去重力）。排球離手時的速率是多少？',
    r'A volleyball of mass 0.27 kg is momentarily at rest at the top of its toss before being served. When the hand hits it, the force $F$ exerted by the hand on the ball varies with time $t$ as shown in the graph (gravity can be neglected). What is the speed of the ball as it leaves the hand?',
    ms(v, 3), [ms(800 * 5e-3 / m, 3), ms(v / 2, 3), ms(area * 1e-3 / m, 3)], 'C',
    r'面積 $=\frac{1}{2}(1\times10^{-3})(800)+(2\times10^{-3})(800)+\frac{1}{2}(2\times10^{-3})(800)=%s$ N s $=\Delta p$。$v=\dfrac{%s}{0.27}=%s$ m s$^{-1}$。A：把整段 5 ms 都當作 800 N；B：多乘了 $\frac{1}{2}$；D：ms 換算錯誤。' % (sf(area, 2), sf(area, 2), sf(v, 3)),
    r'Area $=\frac{1}{2}(1\times10^{-3})(800)+(2\times10^{-3})(800)+\frac{1}{2}(2\times10^{-3})(800)=%s$ N s $=\Delta p$. $v=\dfrac{%s}{0.27}=%s$ m s$^{-1}$. A: 800 N taken over the whole 5 ms; B: an extra factor $\frac{1}{2}$; D: ms conversion error.' % (sf(area, 2), sf(area, 2), sf(v, 3)),
    **same(graph([[(0, 0), (1, 800), (3, 800), (5, 0)]], 6, 1000, 0.5, 100, 1, 200, xl=r'$t$ / ms', yl=r'$F$ / N', c=0.45))))
assert sf(v, 3) == '10.4'

# I6 中：反方向的力令小車減速
m, u = 0.50, 3.0
I = -0.5 * 2.0 * 0.8
v = (m * u + I) / m
Q.append(mc(2,
    r'一架質量為 0.50 kg 的小車在光滑水平路軌上以 3.0 m s$^{-1}$ 向右運動。一個水平力 $F$ 作用於小車，$F$ 隨時間 $t$ 的變化如下圖所示（取向右為正）。力停止作用後，小車的速度是多少？',
    r'A trolley of mass 0.50 kg moves to the right at 3.0 m s$^{-1}$ on a smooth horizontal track. A horizontal force $F$ acts on it, varying with time $t$ as shown in the graph (rightwards is positive). What is the velocity of the trolley after the force stops acting?',
    (ms(v, 2) + '，向右', ms(v, 2) + ' to the right'),
    [(ms(u - I / m, 2) + '，向右', ms(u - I / m, 2) + ' to the right'), (ms(-I / m, 2) + '，向右', ms(-I / m, 2) + ' to the right'),
     (ms(v, 2) + '，向左', ms(v, 2) + ' to the left')], 'B',
    r'面積 $=\frac{1}{2}(0.8)(-2.0)=-0.80$ N s $=\Delta p$。$mv=0.50(3.0)+(-0.80)=0.70$ kg m s$^{-1}$，$v=\dfrac{0.70}{0.50}=+%s$ m s$^{-1}$，即向右。A：把面積當作正數；C：只計算了速度的改變 $\dfrac{0.80}{0.50}$；D：方向錯誤（衝量不足以令小車反向）。' % sf(v, 2),
    r'Area $=\frac{1}{2}(0.8)(-2.0)=-0.80$ N s $=\Delta p$. $mv=0.50(3.0)+(-0.80)=0.70$ kg m s$^{-1}$, $v=\dfrac{0.70}{0.50}=+%s$ m s$^{-1}$, i.e. to the right. A: the area taken as positive; C: only the change in velocity $\dfrac{0.80}{0.50}$ was found; D: wrong direction (the impulse is not large enough to reverse the trolley).' % sf(v, 2),
    **same(graph([[(0, 0), (0.4, -2.0), (0.8, 0), (1.0, 0)]], 1.0, 1.0, 0.1, 0.5, 0.2, 1.0,
                 xl=r'$t$ / s', yl=r'$F$ / N', ymin=-3.0, c=0.45, fmt=lambda x: '%g' % x))))
assert sf(v, 2) == '1.4'

# I7 難：由動量改變求最大力（三角形）
m, u, v, T_ = 0.145, 38, 45, 1.2e-3
dp = m * (u + v)
Fm = 2 * dp / T_
Q.append(mc(3,
    r'一個質量為 0.145 kg 的棒球以 38 m s$^{-1}$ 飛向球棒，被擊中後以 45 m s$^{-1}$ 沿相反方向飛出。球與球棒接觸了 1.2 ms，期間球棒作用於球的力可視為由零均勻增至最大值，再均勻減至零（F–$t$ 圖為三角形）。球棒作用於球的最大力約是多少？',
    r'A baseball of mass 0.145 kg flies towards a bat at 38 m s$^{-1}$ and is hit back in the opposite direction at 45 m s$^{-1}$. The ball is in contact with the bat for 1.2 ms. During this time the force on the ball can be taken to rise uniformly from zero to a maximum and then fall uniformly to zero (a triangular F–$t$ graph). What is the maximum force exerted by the bat on the ball, approximately?',
    r'$%s$ N' % sci(Fm, 2), [r'$%s$ N' % sci(dp / T_, 2), r'$%s$ N' % sci(2 * m * (v - u) / T_, 2), r'$%s$ N' % sci(2 * dp / 1.2, 2)], 'A',
    r'取擊出方向為正：$\Delta p=0.145[45-(-38)]=%s$ N s。三角形面積 $\frac{1}{2}F_\text{max}T=\Delta p$，$F_\text{max}=\dfrac{2(%s)}{1.2\times10^{-3}}=%s$ N。B：只計算了平均力 $\dfrac{\Delta p}{T}$；C：入射速度沒有加負號；D：時間沒有由 ms 換成 s。' % (sf(dp), sf(dp), sci(Fm, 2)),
    r'Taking the outgoing direction as positive: $\Delta p=0.145[45-(-38)]=%s$ N s. Triangle area $\frac{1}{2}F_\text{max}T=\Delta p$, so $F_\text{max}=\dfrac{2(%s)}{1.2\times10^{-3}}=%s$ N. B: only the average force $\dfrac{\Delta p}{T}$; C: incoming velocity not made negative; D: time not converted from ms to s.' % (sf(dp), sf(dp), sci(Fm, 2))))
assert sci(Fm, 2) == r'2.0\times10^{4}'

# I8 中：兩條面積相同的 F–t 曲線
Q.append(mc(2,
    r'兩隻相同的雞蛋以相同速率落下，分別落在硬地板（X）和軟墊（Y）上，並停下而沒有反彈。下圖顯示兩次撞擊期間作用於雞蛋的力 $F$ 隨時間 $t$ 的變化（兩條曲線下的面積相等）。下列哪些敍述正確？\\(1) 兩隻雞蛋所受的衝量相同。\\(2) 落在硬地板上的雞蛋所受的最大力較大。\\(3) 落在軟墊上的雞蛋的撞擊時間較長。',
    r'Two identical eggs fall at the same speed, one onto a hard floor (X) and the other onto a soft cushion (Y), and stop without rebounding. The graph shows the force $F$ on the eggs against time $t$ during the two impacts (the areas under the two curves are equal). Which of the following statements are correct?\\(1) The two eggs receive the same impulse.\\(2) The egg landing on the hard floor experiences a larger maximum force.\\(3) The impact time of the egg landing on the cushion is longer.',
    st('123'), [st('12'), st('13'), st('23')], 'C',
    r'兩隻雞蛋的動量改變相同（由相同速率變為零），所以衝量（曲線下的面積）相同，(1) 正確。由圖，X 的峰值較高，(2) 正確；Y 的曲線較闊，撞擊時間較長，(3) 正確。',
    r'Both eggs have the same change in momentum (same speed to rest), so the impulses (areas under the curves) are equal: (1) is correct. From the graph, X has the higher peak: (2) is correct; Y’s curve is wider, so its impact time is longer: (3) is correct.',
    **same(graph([([(i * 0.25, 12 * math.sin(math.pi * i * 0.25 / 4)) for i in range(17)], 'very thick', True),
                  ([(i * 0.75, 4 * math.sin(math.pi * i * 0.75 / 12)) for i in range(17)], 'very thick,dashed', True)], 13, 14, 1, 1, 2, 2,
                 xl=r'$t$ / ms', yl=r'$F$ / N', c=0.4, extra=[(2.3, 12, 'X', 'right'), (8.0, 3.7, 'Y', 'above right')]))))

# I9 中：數方格估算曲線下面積
Fm, T_ = 500, 4e-3
area = 2 * Fm * T_ / math.pi
pts = [(i * 0.25, Fm * math.sin(math.pi * i * 0.25 / 4)) for i in range(17)]
Q.append(mc(2,
    r'一名運動員踢一個足球。腳作用於足球的力 $F$ 隨時間 $t$ 的變化如下圖所示。下列哪一項最接近腳作用於足球的衝量的量值？',
    r'An athlete kicks a ball. The force $F$ exerted by the foot on the ball varies with time $t$ as shown in the graph. Which of the following is closest to the magnitude of the impulse exerted by the foot on the ball?',
    sf(area, 2) + NS, [sf(area / 0.025 * 0.1, 2) + NS, sf(0.5 * Fm * T_, 2) + NS, sf(Fm * T_, 2) + NS], 'D',
    r'數曲線下的方格：每一小格代表 $(0.5\times10^{-3})(50)=0.025$ N s，曲線下約有 51 格，衝量 $\approx51\times0.025\approx%s$ N s。B：把曲線當作三角形（$\frac{1}{2}\times500\times4\times10^{-3}$），低估了面積；C：把曲線當作長方形；A：數了約 51 格，但把每一小格誤當作刻度間隔的 $(1\times10^{-3})(100)=0.1$ N s。' % sf(area, 2),
    r'Count the squares under the curve: each small square represents $(0.5\times10^{-3})(50)=0.025$ N s; there are about 51 squares, so impulse $\approx51\times0.025\approx%s$ N s. B: curve treated as a triangle ($\frac{1}{2}\times500\times4\times10^{-3}$), underestimating the area; C: curve treated as a rectangle; A: about 51 squares counted, but each small square wrongly taken as one labelled interval, $(1\times10^{-3})(100)=0.1$ N s.' % sf(area, 2),
    **same(graph([(pts, 'very thick', True)], 5, 600, 0.5, 50, 1, 100, xl=r'$t$ / ms', yl=r'$F$ / N', c=0.45))))
assert sf(area, 2) == '1.3'

# I10 中：重力在整段飛行中的衝量
m, u = 0.40, 7.5
tf = 2 * u / g
I = m * g * tf
Q.append(mc(2,
    r'一個質量為 0.40 kg 的球以 7.5 m s$^{-1}$ 被豎直向上拋出，其後在拋出點被接住。空氣阻力可略去不計。在球飛行期間，重力作用於球的衝量是多少？',
    r'A ball of mass 0.40 kg is thrown vertically upwards at 7.5 m s$^{-1}$ and is later caught at the point of projection. Neglect air resistance. What is the impulse of gravity on the ball during its flight?',
    (sf(I, 2) + ' N s，向下', sf(I, 2) + ' N s, downwards'),
    [('零', 'zero'), (sf(I / 2, 2) + ' N s，向下', sf(I / 2, 2) + ' N s, downwards'), (sf(I, 2) + ' N s，向上', sf(I, 2) + ' N s, upwards')], 'A',
    r'飛行時間 $t=\dfrac{2u}{g}=\dfrac{2(7.5)}{9.81}=%s$ s；衝量 $=mgt=(0.40)(9.81)(%s)=%s$ N s，方向與重力相同（向下）。亦可用 $\Delta p=m(v-u)=0.40(-7.5-7.5)=-6.0$ N s。B：誤以為速率不變則動量不變；C：只計算了上升階段；D：方向錯誤。' % (sf(tf), sf(tf), sf(I, 2)),
    r'Time of flight $t=\dfrac{2u}{g}=\dfrac{2(7.5)}{9.81}=%s$ s; impulse $=mgt=(0.40)(9.81)(%s)=%s$ N s, in the direction of gravity (downwards). Alternatively, $\Delta p=m(v-u)=0.40(-7.5-7.5)=-6.0$ N s. B: same speed wrongly taken to mean no change in momentum; C: only the upward journey; D: wrong direction.' % (sf(tf), sf(tf), sf(I, 2))))
assert sf(I, 2) == '6.0'

# I11 易：由動量改變求衝量
m, u, v = 1200, 5.0, 15
I = m * (v - u)
Q.append(mc(1,
    r'一輛質量為 1200 kg 的汽車沿筆直公路行駛，速率由 5.0 m s$^{-1}$ 增至 15 m s$^{-1}$，方向不變。汽車所受合力的衝量的量值是多少？',
    r'A car of mass 1200 kg travels along a straight road. Its speed increases from 5.0 m s$^{-1}$ to 15 m s$^{-1}$ without change in direction. What is the magnitude of the impulse of the net force on the car?',
    r'$%s$ N s' % sci(I, 2), [r'$%s$ N s' % sci(m * (u + v), 2), r'$%s$ N s' % sci(0.5 * m * (v * v - u * u), 2), r'$%s$ N s' % sci(I / 2, 2)], 'B',
    r'衝量 $=\Delta p=m(v-u)=1200(15-5.0)=%s$ N s。A：把兩個速率相加（方向相同，不應相加）；C：計算了動能改變；D：多乘了 $\frac{1}{2}$。' % sci(I, 2),
    r'Impulse $=\Delta p=m(v-u)=1200(15-5.0)=%s$ N s. A: speeds added (same direction, they should be subtracted); C: the change in KE was calculated; D: an extra factor $\frac{1}{2}$.' % sci(I, 2)))

# I12 中：正負兩段面積
m = 2.0
I1, I2 = 4 * 1, -2 * 2
v = (I1 + I2) / m
Q.append(mc(2,
    r'一件質量為 2.0 kg 的物體原本靜止在光滑水平面上。一個水平力 $F$ 作用於物體，$F$ 隨時間 $t$ 的變化如下圖所示（取向右為正）。物體在 $t=3.0$ s 時的速率是多少？',
    r'An object of mass 2.0 kg is initially at rest on a smooth horizontal surface. A horizontal force $F$ acts on it, varying with time $t$ as shown in the graph (rightwards is positive). What is the speed of the object at $t=3.0$ s?',
    '0' + U, [ms(I1 / m, 2), ms((I1 - I2) / m, 2), ms((4 - 2) * 3 / m, 2)], 'C',
    r'0 至 1.0 s：衝量 $=(4.0)(1.0)=+4.0$ N s；1.0 s 至 3.0 s：衝量 $=(-2.0)(2.0)=-4.0$ N s。總衝量 $=0=\Delta p$，物體原本靜止，所以 $t=3.0$ s 時速率為 0（物體先向右加速，再減速至停下）。A：只計算了首 1.0 s；B：把兩段面積的量值相加；D：把兩個力的數值相減再乘以 3.0 s。',
    r'0 to 1.0 s: impulse $=(4.0)(1.0)=+4.0$ N s; 1.0 s to 3.0 s: impulse $=(-2.0)(2.0)=-4.0$ N s. Total impulse $=0=\Delta p$; since the object starts from rest, its speed at $t=3.0$ s is 0 (it speeds up to the right, then slows down to rest). A: only the first 1.0 s; B: magnitudes of the two areas added; D: the two forces subtracted and multiplied by 3.0 s.',
    **same(graph([[(0, 0), (0, 4), (1, 4), (1, -2), (3, -2), (3, 0), (3.5, 0)]], 3.5, 5, 0.5, 1, 1, 2,
                 xl=r'$t$ / s', yl=r'$F$ / N', ymin=-3, c=0.45))))

# I13 中：由速度及最大力求接觸時間
m, v, Fm = 0.060, 30, 900
T_ = 2 * m * v / Fm
Q.append(mc(2,
    r'一個質量為 0.060 kg 的網球原本靜止，被球拍擊中後以 30 m s$^{-1}$ 飛出。擊球期間球拍作用於球的力由零均勻增至最大值 900 N，再均勻減至零。球與球拍接觸了多久？',
    r'A tennis ball of mass 0.060 kg, initially at rest, is hit by a racket and leaves at 30 m s$^{-1}$. During the hit, the force on the ball rises uniformly from zero to a maximum of 900 N and then falls uniformly to zero. For how long is the ball in contact with the racket?',
    sf(T_ * 1e3, 2) + ' ms', [sf(T_ * 1e3 / 2, 2) + ' ms', sf(T_ * 2e3, 2) + ' ms', sf(T_ * 1e3, 2) + ' s'], 'C',
    r'$\Delta p=(0.060)(30)=1.8$ N s $=\frac{1}{2}F_\text{max}T$，$T=\dfrac{2(1.8)}{900}=%s$ s $=%s$ ms。A：漏了三角形面積的 $\frac{1}{2}$；B：多乘了 2；D：單位錯誤。' % (sci(T_, 2), sf(T_ * 1e3, 2)),
    r'$\Delta p=(0.060)(30)=1.8$ N s $=\frac{1}{2}F_\text{max}T$, so $T=\dfrac{2(1.8)}{900}=%s$ s $=%s$ ms. A: the $\frac{1}{2}$ of the triangle area omitted; B: an extra factor of 2; D: wrong unit.' % (sci(T_, 2), sf(T_ * 1e3, 2))))
assert sf(T_ * 1e3, 2) == '4.0'

# I14 難：由面積及反彈比例求入射速率
m = 0.20
area = 0.5 * 1e-3 * 1000 + 2e-3 * 1000 + 0.5 * 1e-3 * 1000
u = area / (m * 1.5)
Q.append(mc(3,
    r'一個質量為 0.20 kg 的球垂直撞向牆壁，以撞牆速率的一半沿原路反彈。下圖顯示碰撞期間牆作用於球的力 $F$ 隨時間 $t$ 的變化。球撞牆時的速率是多少？',
    r'A ball of mass 0.20 kg hits a wall normally and rebounds along its original path at half of its impact speed. The graph shows the force $F$ exerted by the wall on the ball against time $t$ during the collision. What is the impact speed of the ball?',
    ms(u, 2), [ms(area / (m * 0.5), 2), ms(area / m, 2), ms(area / (m * 2), 2)], 'B',
    r'面積 $=\frac{1}{2}(1\times10^{-3})(1000)+(2\times10^{-3})(1000)+\frac{1}{2}(1\times10^{-3})(1000)=%s$ N s。取離開牆的方向為正：$\Delta p=m[0.5u-(-u)]=1.5mu$，$u=\dfrac{%s}{1.5(0.20)}=%s$ m s$^{-1}$。A：撞牆速度沒有加負號，得 $0.5mu$；C：把 $\dfrac{\Delta p}{m}$ 當作 $u$；D：誤以為以相同速率反彈。' % (sf(area, 2), sf(area, 2), sf(u, 2)),
    r'Area $=\frac{1}{2}(1\times10^{-3})(1000)+(2\times10^{-3})(1000)+\frac{1}{2}(1\times10^{-3})(1000)=%s$ N s. Taking the direction away from the wall as positive: $\Delta p=m[0.5u-(-u)]=1.5mu$, $u=\dfrac{%s}{1.5(0.20)}=%s$ m s$^{-1}$. A: impact velocity not made negative, giving $0.5mu$; C: $\dfrac{\Delta p}{m}$ taken as $u$; D: rebound at the same speed wrongly assumed.' % (sf(area, 2), sf(area, 2), sf(u, 2)),
    **same(graph([[(0, 0), (1, 1000), (3, 1000), (4, 0)]], 5, 1200, 0.5, 100, 1, 200, xl=r'$t$ / ms', yl=r'$F$ / N', c=0.45))))
assert sf(u, 2) == '10'

# I15 中：相同衝量作用於不同質量
Q.append(mc(2,
    r'兩件原本靜止的物體 X 和 Y 的質量分別為 $m$ 和 $3m$。兩者各受到相同的衝量。下列哪些敍述正確？\\(1) X 和 Y 獲得相同的動量。\\(2) X 的末速率是 Y 的 3 倍。\\(3) X 和 Y 獲得相同的動能。',
    r'Two objects X and Y, initially at rest, have masses $m$ and $3m$ respectively. Each receives the same impulse. Which of the following statements are correct?\\(1) X and Y gain the same momentum.\\(2) The final speed of X is 3 times that of Y.\\(3) X and Y gain the same kinetic energy.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'衝量 = 動量改變，兩者原本靜止，所以末動量相同，(1) 正確。$v=\dfrac{p}{m}$，X 的質量是 Y 的 $\frac{1}{3}$，速率是 3 倍，(2) 正確。$KE=\dfrac{p^2}{2m}$，X 的動能是 Y 的 3 倍，(3) 錯。',
    r'Impulse = change in momentum, and both start from rest, so they gain the same momentum: (1) is correct. $v=\dfrac{p}{m}$; X has $\frac{1}{3}$ of the mass, so 3 times the speed: (2) is correct. $KE=\dfrac{p^2}{2m}$, so X has 3 times the KE of Y: (3) is wrong.'))

# I16 難：衝量令物體反向
m, u = 0.40, -5.0
area = 0.5 * 0.30 * 20
v = (m * u + area) / m
Q.append(mc(3,
    r'一個質量為 0.40 kg 的冰球在光滑冰面上以 5.0 m s$^{-1}$ 向左滑行。球棍對冰球施加一個水平力 $F$，$F$ 隨時間 $t$ 的變化如下圖所示（取向右為正）。冰球離開球棍時的速度是多少？',
    r'A puck of mass 0.40 kg slides to the left at 5.0 m s$^{-1}$ on smooth ice. A stick exerts a horizontal force $F$ on it, varying with time $t$ as shown in the graph (rightwards is positive). What is the velocity of the puck as it leaves the stick?',
    (ms(v, 2) + '，向右', ms(v, 2) + ' to the right'),
    [(ms(area / m + 5.0, 3) + '，向右', ms(area / m + 5.0, 3) + ' to the right'), (ms(v, 2) + '，向左', ms(v, 2) + ' to the left'),
     (ms(area / m, 2) + '，向右', ms(area / m, 2) + ' to the right')], 'A',
    r'面積 $=\frac{1}{2}(0.30)(20)=+3.0$ N s。$mv=mu+\Delta p=0.40(-5.0)+3.0=+1.0$ kg m s$^{-1}$，$v=+%s$ m s$^{-1}$，即向右。B：初速度沒有加負號；C：方向錯誤；D：把 $\dfrac{\Delta p}{m}$ 當作末速度，忽略了初速度。' % sf(v, 2),
    r'Area $=\frac{1}{2}(0.30)(20)=+3.0$ N s. $mv=mu+\Delta p=0.40(-5.0)+3.0=+1.0$ kg m s$^{-1}$, $v=+%s$ m s$^{-1}$, i.e. to the right. B: initial velocity not made negative; C: wrong direction; D: $\dfrac{\Delta p}{m}$ taken as the final velocity, ignoring the initial velocity.' % sf(v, 2),
    **same(graph([[(0, 0), (0.15, 20), (0.30, 0), (0.40, 0)]], 0.40, 25, 0.025, 2.5, 0.1, 5,
                 xl=r'$t$ / s', yl=r'$F$ / N', c=0.4, fmt=lambda x: '%g' % x))))
assert sf(v, 2) == '2.5'

# I17 難：未知最大力的梯形
m, u, v = 0.50, 4.0, -2.0
dp = m * (v - u)
k = 0.5 * 0.02 + 0.04 + 0.5 * 0.04
Fm = abs(dp) / k
Q.append(mc(3,
    r'一個質量為 0.50 kg 的球以 4.0 m s$^{-1}$ 向右滾向一塊擋板，碰撞後以 2.0 m s$^{-1}$ 向左彈回。下圖顯示碰撞期間擋板作用於球的力的量值 $F$ 隨時間 $t$ 的變化。最大力 $F_0$ 是多少？',
    r'A ball of mass 0.50 kg rolls to the right at 4.0 m s$^{-1}$ towards a barrier and bounces back to the left at 2.0 m s$^{-1}$. The graph shows the magnitude $F$ of the force exerted by the barrier on the ball against time $t$ during the collision. What is the maximum force $F_0$?',
    sf(Fm, 3) + ' N', [sf(abs(dp) / 0.10, 3) + ' N', sf(m * 2.0 / k, 3) + ' N', sf(2 * Fm, 3) + ' N'], 'B',
    r'取向右為正：$\Delta p=0.50(-2.0-4.0)=-3.0$ N s，衝量的量值 3.0 N s。面積 $=F_0[\frac{1}{2}(0.02)+0.04+\frac{1}{2}(0.04)]=0.07F_0$，$F_0=\dfrac{3.0}{0.07}=%s$ N。A：把整段 0.10 s 當作 $F_0$（長方形）；C：反彈速度沒有加負號，$|\Delta p|=0.50(4.0-2.0)$；D：多乘了 2。' % sf(Fm, 3),
    r'Taking rightwards as positive: $\Delta p=0.50(-2.0-4.0)=-3.0$ N s, so the impulse has magnitude 3.0 N s. Area $=F_0[\frac{1}{2}(0.02)+0.04+\frac{1}{2}(0.04)]=0.07F_0$, so $F_0=\dfrac{3.0}{0.07}=%s$ N. A: $F_0$ taken over the whole 0.10 s (rectangle); C: rebound velocity not made negative, $|\Delta p|=0.50(4.0-2.0)$; D: an extra factor of 2.' % sf(Fm, 3),
    **same(r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
           r'\draw[->,thick] (0,0) -- (6.4,0) node[right,inner sep=2pt] {$t$ / s};'
           r'\draw[->,thick] (0,0) -- (0,3.0) node[above,inner sep=2pt] {$F$};'
           r'\draw[very thick] (0,0) -- (1.0,2.0) -- (3.0,2.0) -- (5.0,0);'
           r'\draw[dashed] (0,2.0) -- (1.0,2.0) (1.0,0) -- (1.0,2.0) (3.0,0) -- (3.0,2.0);'
           r'\node[left,inner sep=2pt] at (0,2.0) {$F_0$};'
           r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
           r'\node[below,inner sep=2pt,font=\footnotesize] at (1.0,0) {0.02};'
           r'\node[below,inner sep=2pt,font=\footnotesize] at (3.0,0) {0.06};'
           r'\node[below,inner sep=2pt,font=\footnotesize] at (5.0,0) {0.10};'
           r'\end{tikzpicture}')))
assert sf(Fm, 3) == '42.9'

# =====================================================================
# 動量與動量改變：SQ 20 題
# =====================================================================
T = 'mom'


def rampfig(L):
    t = {'zh': ('上斜時', '下斜時', '斜坡'), 'en': ('moving up', 'moving down', 'ramp')}[L]
    a = math.radians(20)
    s = PIC + hatch_h(-0.3, 7.6, 0)
    s += r'\filldraw[fill=gray!10,draw=black,thick] (0,0) -- (6.6,0) -- (6.6,%.3f) -- cycle;' % (6.6 * math.tan(a))
    s += r'\node[below,inner sep=4pt] at (4.6,-0.15) {%s};' % t[2]
    dx, dy = math.cos(a), math.sin(a)
    nx, ny = -dy, dx
    cx, cy = 3.0 * dx, 3.0 * dy
    bx, by = cx + 0.22 * nx, cy + 0.22 * ny
    s += r'\filldraw[fill=gray!35,draw=black] (%.3f,%.3f) circle (0.22);' % (bx, by)
    s += r'\fill (%.3f,%.3f) circle (1.3pt); \node[below right,inner sep=2pt] at (%.3f,%.3f) {P};' % (cx, cy, cx, cy)
    sep = '，' if L == 'zh' else ', '
    for off, up, lab in ((0.75, True, t[0] + sep + '3.0 m s$^{-1}$'), (1.45, False, t[1] + sep + '2.6 m s$^{-1}$')):
        ax, ay = bx + off * nx, by + off * ny
        p1 = (ax - 0.8 * dx, ay - 0.8 * dy)
        p2 = (ax + 0.8 * dx, ay + 0.8 * dy)
        if up:
            s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (p1 + p2)
        else:
            s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (p2 + p1)
        s += r'\node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (p1[0], p1[1], lab)
    return s + END


def twoballs(L):
    s = PIC + hatch_h(-0.3, 7.3, 0)
    s += r'\filldraw[fill=gray!30,draw=black] (1.5,0.35) circle (0.35); \node at (1.5,0.35) {A};'
    s += r'\filldraw[fill=gray!30,draw=black] (5.5,0.35) circle (0.35); \node at (5.5,0.35) {B};'
    s += r'\draw[->,very thick] (1.5,1.0) -- (3.0,1.0) node[midway,above,inner sep=4pt] {2.0 m s$^{-1}$};'
    s += r'\draw[->,very thick] (5.5,1.0) -- (4.0,1.0) node[midway,above,inner sep=4pt] {2.0 m s$^{-1}$};'
    return s + END


def pendulum(L):
    t = {'zh': ('擺錘由此放手', '最低點 O'), 'en': ('bob released here', 'lowest point O')}[L]
    a = math.radians(40)
    R = 3.2
    s = PIC + hatch_h(1.6, 4.4, 3.6, up=True)
    s += r'\draw[dashed] (3.0,3.6) -- (3.0,0.4);'
    px, py = 3.0 - R * math.sin(a), 3.6 - R * math.cos(a)
    s += r'\draw[thick] (3.0,3.6) -- (%.3f,%.3f);' % (px, py)
    s += r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) circle (0.2);' % (px, py)
    s += r'\node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (px - 0.15, py, t[0])
    s += r'\filldraw[fill=white,draw=black,dashed] (3.0,0.4) circle (0.2); \node[below,inner sep=4pt] at (3.0,0.2) {%s};' % t[1]
    s += r'\draw[dashed,gray] (%.3f,%.3f) -- (4.6,%.3f) (3.2,0.4) -- (4.6,0.4);' % (px + 0.2, py, py)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (4.5,0.4) -- (4.5,%.3f) node[midway,right,inner sep=2pt] {0.45 m};' % py
    return s + END


# MSQ1 易：滑板（符號先行）
m, u, v = 55, 4.0, -3.0
dp = m * (v - u)
Q.append(sq(1,
    r'一名滑板手（連滑板的總質量為 55 kg）以 4.0 m s$^{-1}$ 向東滑向一個 U 型斜台，在斜台上轉向後以 3.0 m s$^{-1}$ 向西滑離。取向東為正。',
    r'A skateboarder (total mass with the skateboard 55 kg) rolls east at 4.0 m s$^{-1}$ towards a U-shaped ramp. After turning round on the ramp, he rolls away west at 3.0 m s$^{-1}$. Take east as positive.',
    [P(1, 2, r'求滑板手滑向斜台時的動量。', r'Find the momentum of the skateboarder as he rolls towards the ramp.',
       r'$p=mu=55(+4.0)=+%s$ kg m s$^{-1}$（向東） 1A' % sf(m * u), r'$p=mu=55(+4.0)=+%s$ kg m s$^{-1}$ (east) 1A' % sf(m * u), '1A'),
     P(1, 1, r'寫出滑板手滑離斜台時的速度（須包括正負號）。', r'Write down the velocity of the skateboarder as he rolls away from the ramp (including the sign).',
       r'$v=-3.0$ m s$^{-1}$ 1A', r'$v=-3.0$ m s$^{-1}$ 1A', '1A'),
     P(2, 3, r'求滑板手的動量改變，並說明其方向。', r'Find the change in momentum of the skateboarder and state its direction.',
       r'$\Delta p=m(v-u)=55(-3.0-4.0)$ 1M；$=%s$ kg m s$^{-1}$，即 %s kg m s$^{-1}$ 向西 1A' % (sf(dp), sf(-dp)),
       r'$\Delta p=m(v-u)=55(-3.0-4.0)$ 1M; $=%s$ kg m s$^{-1}$, i.e. %s kg m s$^{-1}$ west 1A' % (sf(dp), sf(-dp)), '1M+1A')]))

# MSQ2 中：光閘數據（表）
m, L = 0.75, 0.10
t1, t2 = 0.20, 0.40
u, v = L / t1, -L / t2
dp = m * (v - u)
dK = 0.5 * m * (u * u - v * v)
Q.append(sq(2,
    r'一架質量為 0.75 kg 的小車在水平路軌上駛向路軌末端的緩衝器，碰撞後沿原路返回。小車上裝有一塊長 0.10 m 的擋光片，一個光閘記錄擋光片在碰撞前後經過光閘所需的時間，數據如下表所示。摩擦力可略去不計。取駛向緩衝器的方向為正。',
    r'A trolley of mass 0.75 kg moves along a horizontal track towards a buffer at the end of the track and returns along the same path after the collision. A card of length 0.10 m is mounted on the trolley, and a light gate records the time taken for the card to pass through it before and after the collision, as shown in the table. Friction is negligible. Take the direction towards the buffer as positive.',
    [P(2, 3, r'求小車在碰撞前和碰撞後的速度。', r'Find the velocity of the trolley before and after the collision.',
       r'$u=\dfrac{0.10}{0.20}=+%s$ m s$^{-1}$ 1A；$v=-\dfrac{0.10}{0.40}=%s$ m s$^{-1}$（須有負號）1A' % (sf(u, 2), sf(v, 2)),
       r'$u=\dfrac{0.10}{0.20}=+%s$ m s$^{-1}$ 1A; $v=-\dfrac{0.10}{0.40}=%s$ m s$^{-1}$ (negative sign required) 1A' % (sf(u, 2), sf(v, 2)), '1A+1A'),
     P(2, 3, r'求碰撞期間小車的動量改變。', r'Find the change in momentum of the trolley during the collision.',
       r'$\Delta p=0.75(%s-%s)$ 1M；$=%s$ kg m s$^{-1}$（即 %s kg m s$^{-1}$，方向離開緩衝器）1A' % (sf(v, 2), sf(u, 2), sf(dp, 3), sf(-dp, 3)),
       r'$\Delta p=0.75(%s-%s)$ 1M; $=%s$ kg m s$^{-1}$ (i.e. %s kg m s$^{-1}$ away from the buffer) 1A' % (sf(v, 2), sf(u, 2), sf(dp, 3), sf(-dp, 3)), '1M+1A'),
     P(2, 3, r'求碰撞中小車損失的動能。', r'Find the kinetic energy lost by the trolley in the collision.',
       r'$\Delta KE=\frac{1}{2}(0.75)(%s^2-%s^2)$ 1M；$=%s$ J 1A' % (sf(u, 2), sf(-v, 2), sf(dK, 3)),
       r'$\Delta KE=\frac{1}{2}(0.75)(%s^2-%s^2)$ 1M; $=%s$ J 1A' % (sf(u, 2), sf(-v, 2), sf(dK, 3)), '1M+1A')],
    **figs(lambda L: table([({'zh': '時段', 'en': 'stage'}[L],
                             [{'zh': '碰撞前', 'en': 'before collision'}[L], {'zh': '碰撞後', 'en': 'after collision'}[L]]),
                            ({'zh': '擋光時間 / s', 'en': 'time to pass gate / s'}[L], ['0.20', '0.40'])], cw=3.0, hw=3.6))))

# MSQ3 難：彈跳球 v–t 圖
m = 0.12
v1 = -4.9
t1 = 4.9 / g
v2 = 3.5
t2 = t1 + 3.5 / g
dp = m * (v2 - v1)
h = 0.5 * t1 * 4.9
Q.append(sq(3,
    r'一個質量為 0.12 kg 的球在 $t=0$ 時由靜止落下，撞地後豎直反彈。下圖顯示球的速度 $v$ 隨時間 $t$ 的變化（取向上為正；撞地時間極短）。空氣阻力可略去不計。',
    r'A ball of mass 0.12 kg is released from rest at $t=0$. It hits the ground and rebounds vertically. The graph shows the variation of its velocity $v$ with time $t$ (upwards is positive; the impact time is very short). Neglect air resistance.',
    [P(1, 1, r'寫出球撞地的時刻。', r'Write down the time at which the ball hits the ground.',
       r'$t=%s$ s（速度由負突然變為正的時刻）1A' % sf(t1, 2), r'$t=%s$ s (when the velocity suddenly changes from negative to positive) 1A' % sf(t1, 2), '1A'),
     P(2, 3, r'求球在撞地期間的動量改變。', r'Find the change in momentum of the ball during the impact.',
       r'$\Delta p=0.12[(+3.5)-(-4.9)]$ 1M；$=+%s$ kg m s$^{-1}$（向上）1A' % sf(dp, 2),
       r'$\Delta p=0.12[(+3.5)-(-4.9)]$ 1M; $=+%s$ kg m s$^{-1}$ (upwards) 1A' % sf(dp, 2), '1M+1A'),
     P(1, 2, r'解釋為何圖中撞地前和撞地後的兩條線互相平行。', r'Explain why the two lines before and after the impact are parallel.',
       r'兩段時間球都只受重力，加速度同為 $g$（向下），所以斜率相同 1', r'In both stages the ball is acted on by gravity only, so the acceleration is $g$ (downwards) and the slopes are equal 1', '1'),
     P(2, 3, r'由圖求球放手時距離地面的高度。', r'Using the graph, find the height above the ground from which the ball was released.',
       r'高度 = 撞地前圖線與 $t$ 軸之間的面積 $=\frac{1}{2}(%s)(4.9)$ 1M；$\approx%s$ m（接受 1.2–1.23 m）1A' % (sf(t1, 2), sf(h, 2)),
       r'Height = area between the graph and the $t$-axis before impact $=\frac{1}{2}(%s)(4.9)$ 1M; $\approx%s$ m (accept 1.2–1.23 m) 1A' % (sf(t1, 2), sf(h, 2)), '1M+1A')],
    **same(graph([[(0, 0), (t1, v1)], ([(t1, v1), (t1, v2)], 'thick,dashed', False), [(t1, v2), (t2, 0), (1.0, v2 - g * (1.0 - t1))]],
                 1.0, 4, 0.1, 1, 0.2, 1, xl=r'$t$ / s', yl=r'$v$ / m s$^{-1}$', ymin=-6, c=0.45, fmt=lambda x: '%g' % x,
                 extra=[(t1 + 0.02, v1, '$-4.9$', 'right'), (t1 + 0.02, v2, '3.5', 'right')]))))
assert sf(t1, 2) == '0.50' and sf(dp, 2) == '1.0' and sf(h, 2) == '1.2'

# MSQ4 中：氣軌滑車 s–t 圖
m = 0.25
u, v = (0.80 - 0.20) / 1.5, (0.50 - 0.80) / 1.5
dp = m * (v - u)
dp2 = m * (-u - u)
Q.append(sq(2,
    r'一架質量為 0.25 kg 的滑車在水平氣軌上駛向氣軌末端的彈簧，碰撞後沿原路返回。下圖顯示滑車與氣軌起點的距離 $s$ 隨時間 $t$ 的變化（碰撞時間極短）。取離開起點的方向為正。',
    r'A glider of mass 0.25 kg moves on a horizontal air track towards a spring at the end of the track and returns along the same path after the collision. The graph shows the variation of the distance $s$ of the glider from the start of the track with time $t$ (the collision time is very short). Take the direction away from the start as positive.',
    [P(2, 3, r'求滑車在碰撞前和碰撞後的速度。', r'Find the velocities of the glider before and after the collision.',
       r'$u=\dfrac{0.80-0.20}{1.5}=+%s$ m s$^{-1}$ 1A；$v=\dfrac{0.50-0.80}{1.5}=%s$ m s$^{-1}$ 1A' % (sf(u, 2), sf(v, 2)),
       r'$u=\dfrac{0.80-0.20}{1.5}=+%s$ m s$^{-1}$ 1A; $v=\dfrac{0.50-0.80}{1.5}=%s$ m s$^{-1}$ 1A' % (sf(u, 2), sf(v, 2)), '1A+1A'),
     P(2, 3, r'求碰撞期間滑車的動量改變。', r'Find the change in momentum of the glider during the collision.',
       r'$\Delta p=0.25(%s-%s)$ 1M；$=%s$ kg m s$^{-1}$ 1A' % (sf(v, 2), sf(u, 2), sf(dp, 2)),
       r'$\Delta p=0.25(%s-%s)$ 1M; $=%s$ kg m s$^{-1}$ 1A' % (sf(v, 2), sf(u, 2), sf(dp, 2)), '1M+1A'),
     P(2, 3, r'若滑車以碰撞前的速率反彈，動量改變會是多少？由此說明反彈速率愈大，動量改變的量值愈大。', r'If the glider rebounded at its speed before the collision, what would its change in momentum be? Hence state how the magnitude of the change in momentum depends on the rebound speed.',
       r'$\Delta p=0.25(-%s-%s)=%s$ kg m s$^{-1}$ 1A；反彈速率愈大，$|\Delta p|=m(u+v)$ 愈大 1' % (sf(u, 2), sf(u, 2), sf(dp2, 2)),
       r'$\Delta p=0.25(-%s-%s)=%s$ kg m s$^{-1}$ 1A; the larger the rebound speed, the larger $|\Delta p|=m(u+v)$ 1' % (sf(u, 2), sf(u, 2), sf(dp2, 2)), '1A+1')],
    **same(graph([[(0, 0.2), (1.5, 0.8), (3.0, 0.5)]], 3.0, 1.0, 0.25, 0.1, 0.5, 0.2, xl=r'$t$ / s', yl=r'$s$ / m', c=0.45,
                 fmt=lambda x: '%g' % x))))
assert sf(dp, 2) == '-0.15'

# MSQ5 難：落地反彈（高度）
m, h1, h2 = 0.50, 2.5, 1.6
u = math.sqrt(2 * g * h1)
v = math.sqrt(2 * g * h2)
dp = m * (v + u)
Q.append(sq(3,
    r'一個質量為 0.50 kg 的球從地面之上 2.5 m 處由靜止落下，撞地後豎直反彈至 1.6 m 高，如下圖所示。空氣阻力可略去不計。取向上為正。',
    r'A ball of mass 0.50 kg is released from rest 2.5 m above the ground. It hits the ground and rebounds vertically to a height of 1.6 m, as shown below. Neglect air resistance. Take upwards as positive.',
    [P(2, 3, r'求球撞地時的速率。', r'Find the speed of the ball just before it hits the ground.',
       r'$v^2=u^2+2as$：$v^2=2(9.81)(2.5)$ 1M；速率 $=%s$ m s$^{-1}$ 1A' % sf(u),
       r'$v^2=u^2+2as$: $v^2=2(9.81)(2.5)$ 1M; speed $=%s$ m s$^{-1}$ 1A' % sf(u), '1M+1A'),
     P(1, 2, r'求球剛反彈時的速率。', r'Find the speed of the ball just after it rebounds.',
       r'$\sqrt{2(9.81)(1.6)}=%s$ m s$^{-1}$ 1A' % sf(v), r'$\sqrt{2(9.81)(1.6)}=%s$ m s$^{-1}$ 1A' % sf(v), '1A'),
     P(2, 3, r'求撞地期間球的動量改變。', r'Find the change in momentum of the ball during the impact.',
       r'$\Delta p=0.50[(+%s)-(-%s)]$ 1M；$=+%s$ kg m s$^{-1}$（向上）1A' % (sf(v), sf(u), sf(dp)),
       r'$\Delta p=0.50[(+%s)-(-%s)]$ 1M; $=+%s$ kg m s$^{-1}$ (upwards) 1A' % (sf(v), sf(u), sf(dp)), '1M+1A'),
     P(1, 2, r'一名學生以 $\Delta p=0.50(%s-%s)$ 計算動量改變。指出他的錯誤。' % (sf(u), sf(v)), r'A student calculates the change in momentum as $\Delta p=0.50(%s-%s)$. Point out his mistake.' % (sf(u), sf(v)),
       r'他沒有考慮速度的方向：撞地前速度向下，應為負值（$-%s$ m s$^{-1}$），兩個速度方向相反 1' % sf(u),
       r'He ignored the directions: the velocity before impact is downwards and should be negative ($-%s$ m s$^{-1}$), opposite to the rebound velocity 1' % sf(u), '1')],
    **figs(floorfig, '', '', '2.5 m', '1.6 m')))
assert sf(dp) == '6.30'

# MSQ6 中：汽車與貨車
mc_, vc = 1400, 108 / 3.6
mt = 1.2e4
pc = mc_ * vc
vt = pc / mt
v2 = 54 / 3.6
dp = mc_ * (v2 - vc)
Q.append(sq(2,
    r'一輛質量為 1400 kg 的汽車在筆直的公路上以 108 km h$^{-1}$ 行駛。',
    r'A car of mass 1400 kg travels along a straight road at 108 km h$^{-1}$.',
    [P(2, 3, r'求汽車的動量的量值。', r'Find the magnitude of the momentum of the car.',
       r'$v=\dfrac{108}{3.6}=30$ m s$^{-1}$ 1M；$p=1400(30)=%s$ kg m s$^{-1}$ 1A' % sci(pc, 2),
       r'$v=\dfrac{108}{3.6}=30$ m s$^{-1}$ 1M; $p=1400(30)=%s$ kg m s$^{-1}$ 1A' % sci(pc, 2), '1M+1A'),
     P(2, 3, r'一輛質量為 $1.2\times10^{4}$ kg 的貨車要以多大的速率（以 km h$^{-1}$ 表示）行駛，它的動量的量值才與汽車的相同？', r'At what speed (in km h$^{-1}$) must a lorry of mass $1.2\times10^{4}$ kg travel to have momentum of the same magnitude as the car?',
       r'$v=\dfrac{%s}{1.2\times10^{4}}=%s$ m s$^{-1}$ 1M；$=%s$ km h$^{-1}$ 1A' % (sci(pc, 2), sf(vt), sf(vt * 3.6)),
       r'$v=\dfrac{%s}{1.2\times10^{4}}=%s$ m s$^{-1}$ 1M; $=%s$ km h$^{-1}$ 1A' % (sci(pc, 2), sf(vt), sf(vt * 3.6)), '1M+1A'),
     P(2, 3, r'汽車煞車後速率減至 54 km h$^{-1}$（方向不變）。取汽車的行駛方向為正，求汽車的動量改變。', r'The car brakes and its speed falls to 54 km h$^{-1}$ (same direction). Taking the direction of travel as positive, find the change in momentum of the car.',
       r'$\Delta p=1400(15-30)$ 1M；$=%s$ kg m s$^{-1}$ 1A' % sci(dp, 2), r'$\Delta p=1400(15-30)$ 1M; $=%s$ kg m s$^{-1}$ 1A' % sci(dp, 2), '1M+1A')]))
assert sf(vt * 3.6) == '12.6'

# MSQ7 易：表列三件物體的動量和動能
data = [('A', 0.50, 4.0), ('B', 2.0, -1.5), ('C', 1.2, 2.0)]
ps = {k: mm * vv for k, mm, vv in data}
Ks = {k: 0.5 * mm * vv * vv for k, mm, vv in data}
assert max(ps, key=lambda k: abs(ps[k])) == 'B' and max(Ks, key=Ks.get) == 'A'
Q.append(sq(1,
    r'下表列出三件在同一直線上運動的物體 A、B 和 C 的質量和速度（取向右為正）。',
    r'The table shows the masses and velocities of three objects A, B and C moving along the same straight line (rightwards is positive).',
    [P(2, 3, r'求 A、B 和 C 的動量（須包括正負號）。', r'Find the momenta of A, B and C (including signs).',
       r'A：$+2.0$；B：$-3.0$；C：$+2.4$（單位 kg m s$^{-1}$）全對 2A，對兩個 1A', r'A: $+2.0$; B: $-3.0$; C: $+2.4$ (in kg m s$^{-1}$); all correct 2A, two correct 1A', '2A'),
     P(1, 1, r'哪一件物體的動量的量值最大？', r'Which object has the momentum of the largest magnitude?',
       r'B 1A', r'B 1A', '1A'),
     P(2, 3, r'求各物體的動能，並指出哪一件物體的動能最大。', r'Find the kinetic energy of each object and state which has the largest kinetic energy.',
       r'A：4.0 J；B：2.25 J；C：2.4 J 1A；A 的動能最大（動量最大的物體不一定動能最大）1A', r'A: 4.0 J; B: 2.25 J; C: 2.4 J 1A; A has the largest KE (the object with the largest momentum need not have the largest KE) 1A', '1A+1A')],
    **figs(lambda L: table([({'zh': '物體', 'en': 'object'}[L], ['A', 'B', 'C']),
                            ({'zh': '質量 / kg', 'en': 'mass / kg'}[L], ['0.50', '2.0', '1.2']),
                            ({'zh': '速度 / m s$^{-1}$', 'en': 'velocity / m s$^{-1}$'}[L], ['$+4.0$', '$-1.5$', '$+2.0$'])], cw=1.5, hw=3.2))))

# MSQ8 中：上拋球
m, u = 0.25, 9.0
dp = m * (-u - u)
Q.append(sq(2,
    r'一個質量為 0.25 kg 的球以 9.0 m s$^{-1}$ 被豎直向上拋出，其後在拋出點被接住。空氣阻力可略去不計。取向上為正。',
    r'A ball of mass 0.25 kg is thrown vertically upwards at 9.0 m s$^{-1}$ and is later caught at the point of projection. Neglect air resistance. Take upwards as positive.',
    [P(1, 1, r'寫出球剛離手時的動量。', r'Write down the momentum of the ball just after it leaves the hand.',
       r'$+%s$ kg m s$^{-1}$ 1A' % sf(m * u, 3), r'$+%s$ kg m s$^{-1}$ 1A' % sf(m * u, 3), '1A'),
     P(1, 1, r'寫出球在最高點時的動量。', r'Write down the momentum of the ball at its highest point.',
       r'0（球在最高點瞬時靜止）1A', r'0 (the ball is momentarily at rest at the top) 1A', '1A'),
     P(2, 3, r'求由球離手至被接住前一刻，球的動量改變。', r'Find the change in momentum of the ball from leaving the hand to just before being caught.',
       r'被接住前速度 $=-9.0$ m s$^{-1}$ 1M；$\Delta p=0.25(-9.0-9.0)=%s$ kg m s$^{-1}$（向下）1A' % sf(dp, 2),
       r'Velocity just before being caught $=-9.0$ m s$^{-1}$ 1M; $\Delta p=0.25(-9.0-9.0)=%s$ kg m s$^{-1}$ (downwards) 1A' % sf(dp, 2), '1M+1A'),
     P(1, 2, r'一名學生說：「球回到拋出點時速率不變，所以動量沒有改變。」評論這說法。', r'A student says, ‘The ball returns to the point of projection with the same speed, so its momentum has not changed.’ Comment on this statement.',
       r'說法錯誤：動量是向量，球的速度方向由向上變為向下，動量改變了 1', r'Incorrect: momentum is a vector; the direction of the velocity changes from upwards to downwards, so the momentum changes 1', '1')]))

# MSQ9 難：相同動量的子彈與實心球
p = 2.4
mb, mm_ = 0.0080, 4.0
vb, vm = p / mb, p / mm_
Kb, Km = p * p / (2 * mb), p * p / (2 * mm_)
Q.append(sq(3,
    r'一顆質量為 0.0080 kg 的子彈和一個質量為 4.0 kg 的實心球的動量的量值都是 2.4 kg m s$^{-1}$。',
    r'A bullet of mass 0.0080 kg and a medicine ball of mass 4.0 kg both have momentum of magnitude 2.4 kg m s$^{-1}$.',
    [P(2, 3, r'求子彈和實心球的速率。', r'Find the speeds of the bullet and the medicine ball.',
       r'子彈：$\dfrac{2.4}{0.0080}=%s$ m s$^{-1}$ 1A；實心球：$\dfrac{2.4}{4.0}=%s$ m s$^{-1}$ 1A' % (sf(vb), sf(vm, 2)),
       r'Bullet: $\dfrac{2.4}{0.0080}=%s$ m s$^{-1}$ 1A; medicine ball: $\dfrac{2.4}{4.0}=%s$ m s$^{-1}$ 1A' % (sf(vb), sf(vm, 2)), '1A+1A'),
     P(2, 3, r'求兩者的動能。', r'Find their kinetic energies.',
       r'$KE=\dfrac{p^2}{2m}$ 1M；子彈 %s J，實心球 %s J 1A' % (sf(Kb), sf(Km, 2)),
       r'$KE=\dfrac{p^2}{2m}$ 1M; bullet %s J, medicine ball %s J 1A' % (sf(Kb), sf(Km, 2)), '1M+1A'),
     P(2, 4, r'若用相同的恆力阻停兩者，解釋哪一件物體需要較長的時間停下，以及哪一件物體在停下前移動較遠的距離。', r'If the two objects are stopped by the same constant force, explain which takes a longer time to stop and which travels a longer distance before stopping.',
       r'所需時間：$\Delta p=Ft$，兩者 $\Delta p$ 相同，所以所需時間相同 1；距離：$Fs=KE$，子彈的動能大得多，所以子彈移動較遠 1',
       r'Time: $\Delta p=Ft$; $\Delta p$ is the same, so the times are equal 1. Distance: $Fs=KE$; the bullet has much more KE, so it travels farther 1', '1+1')]))
assert sf(Kb) == '360' and sf(Km, 2) == '0.72'

# MSQ10 中：斜坡上滾上滾下
m, u, v = 0.40, 3.0, -2.6
dp = m * (v - u)
dK = 0.5 * m * (u * u - v * v)
Q.append(sq(2,
    r'一個質量為 0.40 kg 的球以 3.0 m s$^{-1}$ 沿斜坡向上滾，其後滾回同一位置時速率為 2.6 m s$^{-1}$，方向沿斜坡向下，如下圖所示。取沿斜坡向上為正。',
    r'A ball of mass 0.40 kg rolls up a ramp at 3.0 m s$^{-1}$. When it rolls back to the same position, its speed is 2.6 m s$^{-1}$ down the ramp, as shown below. Take up the ramp as positive.',
    [P(2, 3, r'求球在這段時間內的動量改變。', r'Find the change in momentum of the ball during this time.',
       r'$\Delta p=0.40[(-2.6)-(+3.0)]$ 1M；$=%s$ kg m s$^{-1}$ 1A' % sf(dp, 3),
       r'$\Delta p=0.40[(-2.6)-(+3.0)]$ 1M; $=%s$ kg m s$^{-1}$ 1A' % sf(dp, 3), '1M+1A'),
     P(2, 3, r'求球損失的動能。', r'Find the kinetic energy lost by the ball.',
       r'$\frac{1}{2}(0.40)(3.0^2-2.6^2)$ 1M；$=%s$ J 1A' % sf(dK, 3), r'$\frac{1}{2}(0.40)(3.0^2-2.6^2)$ 1M; $=%s$ J 1A' % sf(dK, 3), '1M+1A'),
     P(1, 2, r'說明動量改變的方向，並解釋為何動量改變的量值大於球最初的動量。', r'State the direction of the change in momentum and explain why its magnitude is larger than the initial momentum of the ball.',
       r'沿斜坡向下；因為球的運動方向反轉，$|\Delta p|=m(u+v)$，比 $mu$ 大 1', r'Down the ramp; the ball reverses direction, so $|\Delta p|=m(u+v)$, which is larger than $mu$ 1', '1')],
    **figs(rampfig)))
assert sf(dp, 3) == '-2.24'

# MSQ11 中：p–t 圖
m = 1.5
p0, p3 = 6.0, -3.0
t0 = 3.0 * p0 / (p0 - p3)
K3 = p3 ** 2 / (2 * m)
Q.append(sq(2,
    r'一架質量為 1.5 kg 的小車在水平路軌上運動。下圖顯示小車的動量 $p$ 隨時間 $t$ 的變化（取向右為正）。',
    r'A trolley of mass 1.5 kg moves on a horizontal track. The graph shows the variation of its momentum $p$ with time $t$ (rightwards is positive).',
    [P(2, 3, r'求小車在 $t=0$ 和 $t=3.0$ s 時的速度。', r'Find the velocity of the trolley at $t=0$ and at $t=3.0$ s.',
       r'$t=0$：$\dfrac{6.0}{1.5}=+4.0$ m s$^{-1}$ 1A；$t=3.0$ s：$\dfrac{-3.0}{1.5}=-2.0$ m s$^{-1}$（向左）1A',
       r'$t=0$: $\dfrac{6.0}{1.5}=+4.0$ m s$^{-1}$ 1A; $t=3.0$ s: $\dfrac{-3.0}{1.5}=-2.0$ m s$^{-1}$ (to the left) 1A', '1A+1A'),
     P(1, 2, r'求由 $t=0$ 至 $t=3.0$ s 小車的動量改變。', r'Find the change in momentum of the trolley from $t=0$ to $t=3.0$ s.',
       r'$\Delta p=-3.0-6.0=-9.0$ kg m s$^{-1}$ 1A', r'$\Delta p=-3.0-6.0=-9.0$ kg m s$^{-1}$ 1A', '1A'),
     P(1, 2, r'小車在哪一時刻瞬時靜止？', r'At what instant is the trolley momentarily at rest?',
       r'$p=0$ 時，即 $t=%s$ s 1A' % sf(t0, 2), r'When $p=0$, i.e. $t=%s$ s 1A' % sf(t0, 2), '1A'),
     P(1, 2, r'求小車在 $t=3.0$ s 時的動能。', r'Find the kinetic energy of the trolley at $t=3.0$ s.',
       r'$KE=\dfrac{p^2}{2m}=\dfrac{3.0^2}{2(1.5)}=%s$ J 1A' % sf(K3, 2), r'$KE=\dfrac{p^2}{2m}=\dfrac{3.0^2}{2(1.5)}=%s$ J 1A' % sf(K3, 2), '1A')],
    **same(graph([[(0, 6), (3, -3), (3.5, -3)]], 3.5, 8, 0.5, 1, 1, 2, xl=r'$t$ / s', yl=r'$p$ / kg m s$^{-1}$', ymin=-4, c=0.45))))
assert sf(t0, 2) == '2.0'

# MSQ12 難：每次反彈損失 36% 動能
m, h = 0.20, 2.0
u1 = math.sqrt(2 * g * h)
v1 = 0.8 * u1
dp1 = m * (u1 + v1)
dp2 = m * (v1 + 0.8 * v1)
Q.append(sq(3,
    r'一個質量為 0.20 kg 的球從地面之上 2.0 m 處由靜止落下，在地上多次反彈。每次撞地，球都損失撞地前動能的 36%。空氣阻力可略去不計。',
    r'A ball of mass 0.20 kg is released from rest 2.0 m above the ground and bounces on the ground several times. In each impact the ball loses 36% of its kinetic energy just before the impact. Neglect air resistance.',
    [P(1, 2, r'求球第一次撞地時的速率。', r'Find the speed of the ball just before the first impact.',
       r'$\sqrt{2(9.81)(2.0)}=%s$ m s$^{-1}$ 1A' % sf(u1), r'$\sqrt{2(9.81)(2.0)}=%s$ m s$^{-1}$ 1A' % sf(u1), '1A'),
     P(1, 2, r'證明球第一次反彈的速率是撞地速率的 0.8 倍。', r'Show that the speed of the ball just after the first impact is 0.8 times the impact speed.',
       r'$\frac{1}{2}mv^2=0.64\times\frac{1}{2}mu^2$，$v=\sqrt{0.64}\,u=0.8u$ 1', r'$\frac{1}{2}mv^2=0.64\times\frac{1}{2}mu^2$, so $v=\sqrt{0.64}\,u=0.8u$ 1', '1'),
     P(2, 3, r'求第一次撞地期間球的動量改變的量值。', r'Find the magnitude of the change in momentum of the ball during the first impact.',
       r'取向上為正：$\Delta p=0.20[0.8(%s)-(-%s)]$ 1M；$=%s$ kg m s$^{-1}$ 1A' % (sf(u1), sf(u1), sf(dp1)),
       r'Taking upwards as positive: $\Delta p=0.20[0.8(%s)-(-%s)]$ 1M; $=%s$ kg m s$^{-1}$ 1A' % (sf(u1), sf(u1), sf(dp1)), '1M+1A'),
     P(2, 3, r'求第二次撞地期間球的動量改變的量值，並寫出它與第一次的比。', r'Find the magnitude of the change in momentum during the second impact and write down its ratio to that of the first impact.',
       r'第二次撞地速率 $=0.8(%s)=%s$ m s$^{-1}$，$|\Delta p_2|=0.20(1.8)(%s)=%s$ kg m s$^{-1}$ 1A；比 $=0.8:1$（或 4:5）1A' % (sf(u1), sf(v1), sf(v1), sf(dp2)),
       r'Second impact speed $=0.8(%s)=%s$ m s$^{-1}$, $|\Delta p_2|=0.20(1.8)(%s)=%s$ kg m s$^{-1}$ 1A; ratio $=0.8:1$ (or 4:5) 1A' % (sf(u1), sf(v1), sf(v1), sf(dp2)), '1A+1A')]))

# MSQ13 易：兩球相向（總動量為零）
m, v = 0.30, 2.0
Q.append(sq(1,
    r'兩個相同的球 A 和 B，質量各為 0.30 kg，在光滑水平地面上以相同速率 2.0 m s$^{-1}$ 相向滾動，如下圖所示。',
    r'Two identical balls A and B, each of mass 0.30 kg, roll towards each other on a smooth level floor at the same speed of 2.0 m s$^{-1}$, as shown below.',
    [P(1, 2, r'求兩球的總動量。', r'Find the total momentum of the two balls.',
       r'取向右為正：$0.30(+2.0)+0.30(-2.0)=0$ 1A', r'Taking rightwards as positive: $0.30(+2.0)+0.30(-2.0)=0$ 1A', '1A'),
     P(1, 2, r'求兩球的總動能。', r'Find the total kinetic energy of the two balls.',
       r'$2\times\frac{1}{2}(0.30)(2.0)^2=%s$ J 1A' % sf(m * v * v, 2), r'$2\times\frac{1}{2}(0.30)(2.0)^2=%s$ J 1A' % sf(m * v * v, 2), '1A'),
     P(1, 2, r'解釋為何總動量為零，但總動能不為零。', r'Explain why the total momentum is zero but the total kinetic energy is not.',
       r'動量是向量，兩球動量大小相等、方向相反而互相抵消；動能是純量，不會抵消 1', r'Momentum is a vector: the two momenta are equal in size and opposite in direction, so they cancel. KE is a scalar and does not cancel 1', '1')],
    **figs(twoballs)))

# MSQ14 中：單擺經過最低點
m, h = 0.20, 0.45
v = math.sqrt(2 * g * h)
Q.append(sq(2,
    r'一個質量為 0.20 kg 的擺錘在最低點 O 之上 0.45 m 處由靜止放手，如下圖所示。空氣阻力可略去不計。',
    r'A pendulum bob of mass 0.20 kg is released from rest at 0.45 m above its lowest point O, as shown below. Neglect air resistance.',
    [P(2, 3, r'求擺錘經過 O 時的速率。', r'Find the speed of the bob as it passes O.',
       r'$mgh=\frac{1}{2}mv^2$ 1M；$v=\sqrt{2(9.81)(0.45)}=%s$ m s$^{-1}$ 1A' % sf(v),
       r'$mgh=\frac{1}{2}mv^2$ 1M; $v=\sqrt{2(9.81)(0.45)}=%s$ m s$^{-1}$ 1A' % sf(v), '1M+1A'),
     P(1, 2, r'求擺錘第一次向右經過 O 時的動量。', r'Find the momentum of the bob when it first passes O moving to the right.',
       r'$0.20(%s)=%s$ kg m s$^{-1}$，向右 1A' % (sf(v), sf(m * v)), r'$0.20(%s)=%s$ kg m s$^{-1}$, to the right 1A' % (sf(v), sf(m * v)), '1A'),
     P(2, 3, r'擺錘其後擺回，向左再次經過 O。求兩次經過 O 之間擺錘的動量改變。', r'The bob later swings back and passes O again moving to the left. Find the change in momentum of the bob between these two passes through O.',
       r'取向右為正：$\Delta p=0.20(-%s)-0.20(+%s)$ 1M；$=-%s$ kg m s$^{-1}$，即 %s kg m s$^{-1}$ 向左 1A' % (sf(v), sf(v), sf(2 * m * v), sf(2 * m * v)),
       r'Taking rightwards as positive: $\Delta p=0.20(-%s)-0.20(+%s)$ 1M; $=-%s$ kg m s$^{-1}$, i.e. %s kg m s$^{-1}$ to the left 1A' % (sf(v), sf(v), sf(2 * m * v), sf(2 * m * v)), '1M+1A')],
    **figs(pendulum)))

# MSQ15 中：錄像逐格位置（表）
m = 0.10
xs1 = [0.32, 0.56, 0.80]
xs2 = [0.66, 0.52, 0.38]
u = (xs1[2] - xs1[0]) / 0.08
v = (xs2[2] - xs2[0]) / 0.08
dp = m * (v - u)
Q.append(sq(2,
    r'一名學生用每秒 25 格的攝錄機拍攝一個質量為 0.10 kg 的球沿水平地面滾向一道牆並反彈的過程。他由片段量度球與某參考點的距離 $x$，結果如下表所示（$x$ 向牆的方向增加；球在 $t=0.08$ s 附近撞牆，撞牆時間極短）。',
    r'A student uses a video camera of 25 frames per second to film a ball of mass 0.10 kg rolling along a level floor towards a wall and rebounding. From the clip he measures the distance $x$ of the ball from a reference point, as shown in the table ($x$ increases towards the wall; the ball hits the wall at about $t=0.08$ s and the impact time is very short).',
    [P(2, 3, r'求球在撞牆前和撞牆後的速度。取 $x$ 增加的方向為正。', r'Find the velocities of the ball before and after hitting the wall. Take the direction of increasing $x$ as positive.',
       r'撞牆前 $u=\dfrac{0.80-0.32}{0.08}=+%s$ m s$^{-1}$ 1A；撞牆後 $v=\dfrac{0.38-0.66}{0.08}=%s$ m s$^{-1}$ 1A' % (sf(u, 2), sf(v, 2)),
       r'Before: $u=\dfrac{0.80-0.32}{0.08}=+%s$ m s$^{-1}$ 1A; after: $v=\dfrac{0.38-0.66}{0.08}=%s$ m s$^{-1}$ 1A' % (sf(u, 2), sf(v, 2)), '1A+1A'),
     P(2, 3, r'求撞牆期間球的動量改變。', r'Find the change in momentum of the ball during the impact.',
       r'$\Delta p=0.10(%s-%s)$ 1M；$=%s$ kg m s$^{-1}$ 1A' % (sf(v, 2), sf(u, 2), sf(dp, 3)),
       r'$\Delta p=0.10(%s-%s)$ 1M; $=%s$ kg m s$^{-1}$ 1A' % (sf(v, 2), sf(u, 2), sf(dp, 3)), '1M+1A'),
     P(1, 2, r'寫出在 (a) 的計算中所作的一個假設。', r'State one assumption made in the calculation in (a).',
       r'球在撞牆前和撞牆後各以勻速運動（摩擦力可略去不計）／撞牆時間可略去不計 1', r'The ball moves at constant velocity before and after the impact (negligible friction) / the impact time is negligible 1', '1')],
    **figs(lambda L: table([('$t$ / s', ['0', '0.04', '0.08', '0.12', '0.16', '0.20']),
                            ('$x$ / m', ['0.32', '0.56', '0.80', '0.66', '0.52', '0.38'])], cw=1.1, hw=1.6))))
assert sf(u, 2) == '6.0' and sf(v, 2) == '-3.5' and sf(dp, 3) == '-0.950'

# MSQ16 難：由 Δp 和 ΔKE 反求速率
m, dpm, dK = 0.50, 4.0, 4.0
S = dpm / m
D = 2 * dK / m / S
u, v = (S + D) / 2, (S - D) / 2
Q.append(sq(3,
    r'一個質量為 0.50 kg 的球以速率 $u$ 垂直撞向牆壁，並以速率 $v$ 沿原路反彈。碰撞期間球的動量改變的量值為 4.0 kg m s$^{-1}$，而球損失了 4.0 J 動能。',
    r'A ball of mass 0.50 kg hits a wall normally at speed $u$ and rebounds along its original path at speed $v$. During the collision the magnitude of the change in momentum of the ball is 4.0 kg m s$^{-1}$, and the ball loses 4.0 J of kinetic energy.',
    [P(1, 2, r'證明 $u+v=8.0$ m s$^{-1}$。', r'Show that $u+v=8.0$ m s$^{-1}$.',
       r'取撞向牆的方向為正：$\Delta p=m(-v)-mu$，$|\Delta p|=m(u+v)=4.0$，$u+v=\dfrac{4.0}{0.50}=8.0$ m s$^{-1}$ 1',
       r'Taking the direction towards the wall as positive: $\Delta p=m(-v)-mu$, $|\Delta p|=m(u+v)=4.0$, so $u+v=\dfrac{4.0}{0.50}=8.0$ m s$^{-1}$ 1', '1'),
     P(1, 2, r'證明 $u^2-v^2=16$ m$^2$ s$^{-2}$。', r'Show that $u^2-v^2=16$ m$^2$ s$^{-2}$.',
       r'$\frac{1}{2}(0.50)(u^2-v^2)=4.0$，$u^2-v^2=16$ 1', r'$\frac{1}{2}(0.50)(u^2-v^2)=4.0$, so $u^2-v^2=16$ 1', '1'),
     P(2, 4, r'由此求 $u$ 和 $v$。', r'Hence find $u$ and $v$.',
       r'$(u+v)(u-v)=16$，$u-v=\dfrac{16}{8.0}=2.0$ 1M；$u=%s$ m s$^{-1}$，$v=%s$ m s$^{-1}$ 1A' % (sf(u, 2), sf(v, 2)),
       r'$(u+v)(u-v)=16$, so $u-v=\dfrac{16}{8.0}=2.0$ 1M; $u=%s$ m s$^{-1}$, $v=%s$ m s$^{-1}$ 1A' % (sf(u, 2), sf(v, 2)), '1M+1A')]))
assert (u, v) == (5.0, 3.0)

# MSQ17 易：吸塵機械人掉頭
m, u, v = 3.0, 0.30, -0.20
dp = m * (v - u)
dK = 0.5 * m * (v * v - u * u)
Q.append(sq(1,
    r'一部質量為 3.0 kg 的吸塵機械人在地板上以 0.30 m s$^{-1}$ 向前移動，碰到牆後掉頭，以 0.20 m s$^{-1}$ 沿原路後退。取向前為正。',
    r'A robot vacuum cleaner of mass 3.0 kg moves forwards across a floor at 0.30 m s$^{-1}$. After touching a wall it turns back and moves along the same path at 0.20 m s$^{-1}$. Take forwards as positive.',
    [P(1, 2, r'求機械人最初的動量。', r'Find the initial momentum of the robot.',
       r'$3.0(+0.30)=+%s$ kg m s$^{-1}$ 1A' % sf(m * u, 2), r'$3.0(+0.30)=+%s$ kg m s$^{-1}$ 1A' % sf(m * u, 2), '1A'),
     P(2, 3, r'求機械人的動量改變。', r'Find the change in momentum of the robot.',
       r'$\Delta p=3.0(-0.20-0.30)$ 1M；$=%s$ kg m s$^{-1}$ 1A' % sf(dp, 2), r'$\Delta p=3.0(-0.20-0.30)$ 1M; $=%s$ kg m s$^{-1}$ 1A' % sf(dp, 2), '1M+1A'),
     P(1, 2, r'求機械人的動能改變。', r'Find the change in kinetic energy of the robot.',
       r'$\frac{1}{2}(3.0)(0.20^2-0.30^2)=%s$ J（減少 %s J）1A' % (sf(dK, 3), sf(-dK, 3)), r'$\frac{1}{2}(3.0)(0.20^2-0.30^2)=%s$ J (a decrease of %s J) 1A' % (sf(dK, 3), sf(-dK, 3)), '1A')]))
assert sf(dp, 2) == '-1.5'

# MSQ18 中：泥膠球與橡膠球撞牆
m, u, vr = 0.25, 8.0, 6.0
dpc = m * (0 - u)
dpr = m * (-vr - u)
Q.append(sq(2,
    r'一個泥膠球和一個橡膠球的質量都是 0.25 kg，兩者分別以 8.0 m s$^{-1}$ 垂直撞向同一道牆。泥膠球黏在牆上，橡膠球則以 6.0 m s$^{-1}$ 沿原路反彈。取撞向牆的方向為正。',
    r'A ball of plasticine and a rubber ball each have a mass of 0.25 kg. Each hits the same wall normally at 8.0 m s$^{-1}$. The plasticine ball sticks to the wall, while the rubber ball rebounds along its original path at 6.0 m s$^{-1}$. Take the direction towards the wall as positive.',
    [P(1, 2, r'求泥膠球的動量改變。', r'Find the change in momentum of the plasticine ball.',
       r'$0.25(0-8.0)=%s$ kg m s$^{-1}$ 1A' % sf(dpc, 2), r'$0.25(0-8.0)=%s$ kg m s$^{-1}$ 1A' % sf(dpc, 2), '1A'),
     P(2, 3, r'求橡膠球的動量改變。', r'Find the change in momentum of the rubber ball.',
       r'$0.25(-6.0-8.0)$ 1M；$=%s$ kg m s$^{-1}$ 1A' % sf(dpr, 2), r'$0.25(-6.0-8.0)$ 1M; $=%s$ kg m s$^{-1}$ 1A' % sf(dpr, 2), '1M+1A'),
     P(2, 3, r'哪一個球對牆施加較大的衝量？解釋你的答案。', r'Which ball exerts a larger impulse on the wall? Explain your answer.',
       r'橡膠球 1；牆對球的衝量等於球的動量改變，橡膠球的 $|\Delta p|$ 較大；根據牛頓第三定律，球對牆的衝量與牆對球的衝量大小相等、方向相反 1',
       r'The rubber ball 1. The impulse on each ball from the wall equals its change in momentum, which is larger for the rubber ball; by Newton’s third law the impulse on the wall is equal in size and opposite in direction 1', '1+1')]))

# MSQ19 中：由動能求動量
m, K1, K2 = 0.15, 30, 7.5
u, v = math.sqrt(2 * K1 / m), math.sqrt(2 * K2 / m)
dp = m * (v - u)
Q.append(sq(2,
    r'一個質量為 0.15 kg 的球的動能為 30 J。球穿過一張紙屏後繼續沿同一方向運動，動能減至 7.5 J。',
    r'A ball of mass 0.15 kg has a kinetic energy of 30 J. It passes through a paper screen and continues to move in the same direction, its kinetic energy falling to 7.5 J.',
    [P(2, 3, r'求球最初的動量的量值。', r'Find the magnitude of the initial momentum of the ball.',
       r'$v=\sqrt{\dfrac{2(30)}{0.15}}=%s$ m s$^{-1}$ 1M；$p=0.15(%s)=%s$ kg m s$^{-1}$ 1A' % (sf(u, 2), sf(u, 2), sf(m * u, 2)),
       r'$v=\sqrt{\dfrac{2(30)}{0.15}}=%s$ m s$^{-1}$ 1M; $p=0.15(%s)=%s$ kg m s$^{-1}$ 1A' % (sf(u, 2), sf(u, 2), sf(m * u, 2)), '1M+1A'),
     P(2, 3, r'取球的運動方向為正，求球穿過紙屏時的動量改變。', r'Taking the direction of motion as positive, find the change in momentum of the ball as it passes through the screen.',
       r'末速率 $=\sqrt{\dfrac{2(7.5)}{0.15}}=%s$ m s$^{-1}$ 1M；$\Delta p=0.15(%s-%s)=%s$ kg m s$^{-1}$ 1A' % (sf(v, 2), sf(v, 2), sf(u, 2), sf(dp, 2)),
       r'Final speed $=\sqrt{\dfrac{2(7.5)}{0.15}}=%s$ m s$^{-1}$ 1M; $\Delta p=0.15(%s-%s)=%s$ kg m s$^{-1}$ 1A' % (sf(v, 2), sf(v, 2), sf(u, 2), sf(dp, 2)), '1M+1A'),
     P(1, 2, r'動能減至原來的 $\frac{1}{4}$，動量的量值減至原來的幾分之幾？', r'The kinetic energy falls to $\frac{1}{4}$ of its original value. To what fraction of its original value does the magnitude of the momentum fall?',
       r'$p\propto\sqrt{KE}$，所以減至 $\frac{1}{2}$ 1A', r'$p\propto\sqrt{KE}$, so it falls to $\frac{1}{2}$ 1A', '1A')]))
assert sf(dp, 2) == '-1.5'

# MSQ20 難：撞向緩衝器期間的 v–t 圖
m = 0.50
va, vb, ta, tb = 0.80, -0.60, 0.2, 0.6
dp = m * (vb - va)
t0 = ta + va / ((va - vb) / (tb - ta))
v05 = va + (vb - va) / (tb - ta) * (0.5 - ta)
Q.append(sq(3,
    r'一架質量為 0.50 kg 的小車在光滑水平路軌上撞向一個緩衝器。下圖顯示碰撞前後小車的速度 $v$ 隨時間 $t$ 的變化（取向右為正）；小車在 $t=0.2$ s 至 $t=0.6$ s 期間與緩衝器接觸。',
    r'A trolley of mass 0.50 kg on a smooth horizontal track runs into a buffer. The graph shows the variation of the velocity $v$ of the trolley with time $t$ before and after the collision (rightwards is positive); the trolley is in contact with the buffer from $t=0.2$ s to $t=0.6$ s.',
    [P(2, 3, r'求碰撞期間小車的動量改變。', r'Find the change in momentum of the trolley during the collision.',
       r'$\Delta p=0.50[(-0.60)-(+0.80)]$ 1M；$=%s$ kg m s$^{-1}$ 1A' % sf(dp, 2), r'$\Delta p=0.50[(-0.60)-(+0.80)]$ 1M; $=%s$ kg m s$^{-1}$ 1A' % sf(dp, 2), '1M+1A'),
     P(1, 2, r'小車在哪一時刻的動量為零？', r'At what instant is the momentum of the trolley zero?',
       r'$v=0$ 時，$t\approx%s$ s 1A' % sf(t0, 2), r'When $v=0$, $t\approx%s$ s 1A' % sf(t0, 2), '1A'),
     P(1, 2, r'求小車在 $t=0.5$ s 時的動量。', r'Find the momentum of the trolley at $t=0.5$ s.',
       r'由圖 $v=%s$ m s$^{-1}$，$p=0.50(%s)=%s$ kg m s$^{-1}$ 1A' % (sf(v05, 2), sf(v05, 2), sf(m * v05, 2)),
       r'From the graph $v=%s$ m s$^{-1}$, $p=0.50(%s)=%s$ kg m s$^{-1}$ 1A' % (sf(v05, 2), sf(v05, 2), sf(m * v05, 2)), '1A'),
     P(1, 2, r'在碰撞期間，小車的動量是否守恆？解釋你的答案。', r'Is the momentum of the trolley conserved during the collision? Explain your answer.',
       r'不守恆：緩衝器對小車施加外力（合力不為零），所以小車的動量改變 1', r'No: the buffer exerts an external (unbalanced) force on the trolley, so its momentum changes 1', '1')],
    **same(graph([[(0, va), (ta, va), (tb, vb), (0.8, vb)]], 0.8, 1.0, 0.05, 0.1, 0.1, 0.2, xl=r'$t$ / s', yl=r'$v$ / m s$^{-1}$',
                 ymin=-0.8, c=0.45, fmt=lambda x: '%.1f' % x))))
assert abs(v05 - (-0.25)) < 1e-9

# =====================================================================
# 動量與動量改變：S 13 題
# =====================================================================
# MS1 易：飛碟
m, v = 0.175, 14
Q.append(s(1, 2, 2,
    r'一個質量為 0.175 kg 的飛碟以 14 m s$^{-1}$ 飛行。求飛碟的動量的量值。',
    r'A flying disc of mass 0.175 kg flies at 14 m s$^{-1}$. Find the magnitude of the momentum of the disc.',
    r'$p=mv=(0.175)(14)$ 1M；$=%s$ kg m s$^{-1}$ 1A' % sf(m * v, 3), r'$p=mv=(0.175)(14)$ 1M; $=%s$ kg m s$^{-1}$ 1A' % sf(m * v, 3)))

# MS2 易：電單車 km/h
m, vk = 180, 72
Q.append(s(1, 2, 2,
    r'一輛電單車連騎士的總質量為 180 kg，以 72 km h$^{-1}$ 行駛。求電單車連騎士的動量的量值。',
    r'A motorcycle with its rider has a total mass of 180 kg and travels at 72 km h$^{-1}$. Find the magnitude of the momentum of the motorcycle and rider.',
    r'$v=\dfrac{72}{3.6}=20$ m s$^{-1}$ 1M；$p=180(20)=%s$ kg m s$^{-1}$ 1A' % sf(m * vk / 3.6), r'$v=\dfrac{72}{3.6}=20$ m s$^{-1}$ 1M; $p=180(20)=%s$ kg m s$^{-1}$ 1A' % sf(m * vk / 3.6)))

# MS3 易：由動量求速率
Q.append(s(1, 2, 2,
    r'一個保齡球的質量為 6.5 kg，動量的量值為 26 kg m s$^{-1}$。求保齡球的速率。',
    r'A bowling ball of mass 6.5 kg has momentum of magnitude 26 kg m s$^{-1}$. Find the speed of the bowling ball.',
    r'$v=\dfrac{p}{m}=\dfrac{26}{6.5}$ 1M；$=%s$ m s$^{-1}$ 1A' % sf(26 / 6.5, 2), r'$v=\dfrac{p}{m}=\dfrac{26}{6.5}$ 1M; $=%s$ m s$^{-1}$ 1A' % sf(26 / 6.5, 2)))

# MS4 易：同方向加速
m, u, v = 0.20, 3.0, 8.0
Q.append(s(1, 2, 2,
    r'一個質量為 0.20 kg 的球沿直線滾動，速率由 3.0 m s$^{-1}$ 增至 8.0 m s$^{-1}$，方向不變。求球的動量改變的量值。',
    r'A ball of mass 0.20 kg rolls along a straight line and its speed increases from 3.0 m s$^{-1}$ to 8.0 m s$^{-1}$ without change in direction. Find the magnitude of the change in momentum of the ball.',
    r'$\Delta p=m(v-u)=0.20(8.0-3.0)$ 1M；$=%s$ kg m s$^{-1}$ 1A' % sf(m * (v - u), 2), r'$\Delta p=m(v-u)=0.20(8.0-3.0)$ 1M; $=%s$ kg m s$^{-1}$ 1A' % sf(m * (v - u), 2)))

# MS5 中：撞牆反彈
m, u, v = 0.30, 6.0, 4.0
dp = m * (-v - u)
Q.append(s(2, 2, 3,
    r'一個質量為 0.30 kg 的球以 6.0 m s$^{-1}$ 垂直撞向牆壁，然後以 4.0 m s$^{-1}$ 沿原路反彈。取撞向牆的方向為正，求球的動量改變。',
    r'A ball of mass 0.30 kg hits a wall normally at 6.0 m s$^{-1}$ and rebounds along its original path at 4.0 m s$^{-1}$. Taking the direction towards the wall as positive, find the change in momentum of the ball.',
    r'$\Delta p=0.30[(-4.0)-(+6.0)]$ 1M；$=%s$ kg m s$^{-1}$（即 %s kg m s$^{-1}$，方向離開牆）1A' % (sf(dp, 2), sf(-dp, 2)),
    r'$\Delta p=0.30[(-4.0)-(+6.0)]$ 1M; $=%s$ kg m s$^{-1}$ (i.e. %s kg m s$^{-1}$ away from the wall) 1A' % (sf(dp, 2), sf(-dp, 2))))

# MS6 中：豎直撞地反彈
m, u, v = 0.12, 5.5, 4.5
dp = m * (v + u)
Q.append(s(2, 2, 3,
    r'一個質量為 0.12 kg 的球以 5.5 m s$^{-1}$ 豎直撞向地面，然後以 4.5 m s$^{-1}$ 豎直反彈。取向上為正，求球的動量改變。',
    r'A ball of mass 0.12 kg hits the ground vertically at 5.5 m s$^{-1}$ and rebounds vertically at 4.5 m s$^{-1}$. Taking upwards as positive, find the change in momentum of the ball.',
    r'$\Delta p=0.12[(+4.5)-(-5.5)]$ 1M；$=+%s$ kg m s$^{-1}$（向上）1A' % sf(dp, 2), r'$\Delta p=0.12[(+4.5)-(-5.5)]$ 1M; $=+%s$ kg m s$^{-1}$ (upwards) 1A' % sf(dp, 2)))

# MS7 中：汽車減速 km/h
m = 1500
dp = m * (54 / 3.6 - 90 / 3.6)
Q.append(s(2, 3, 3,
    r'一輛質量為 1500 kg 的汽車在筆直的公路上減速，速率由 90 km h$^{-1}$ 減至 54 km h$^{-1}$，方向不變。取汽車的行駛方向為正，求汽車的動量改變。',
    r'A car of mass 1500 kg slows down on a straight road from 90 km h$^{-1}$ to 54 km h$^{-1}$ without change in direction. Taking the direction of travel as positive, find the change in momentum of the car.',
    r'$u=25$ m s$^{-1}$，$v=15$ m s$^{-1}$ 1M；$\Delta p=1500(15-25)$ 1M；$=%s$ kg m s$^{-1}$ 1A' % sci(dp, 2),
    r'$u=25$ m s$^{-1}$, $v=15$ m s$^{-1}$ 1M; $\Delta p=1500(15-25)$ 1M; $=%s$ kg m s$^{-1}$ 1A' % sci(dp, 2)))

# MS8 中：由動能求動量
m, K = 2.0, 25
Q.append(s(2, 2, 3,
    r'一件質量為 2.0 kg 的物體的動能為 25 J。求物體的動量的量值。',
    r'An object of mass 2.0 kg has a kinetic energy of 25 J. Find the magnitude of the momentum of the object.',
    r'$v=\sqrt{\dfrac{2(25)}{2.0}}=5.0$ m s$^{-1}$ 1M；$p=2.0(5.0)=%s$ kg m s$^{-1}$ 1A（或 $p=\sqrt{2m\,KE}$）' % sf(math.sqrt(2 * m * K), 2),
    r'$v=\sqrt{\dfrac{2(25)}{2.0}}=5.0$ m s$^{-1}$ 1M; $p=2.0(5.0)=%s$ kg m s$^{-1}$ 1A (or $p=\sqrt{2m\,KE}$)' % sf(math.sqrt(2 * m * K), 2)))

# MS9 中：已知 |Δp| 求反彈速率
m, u, dpm = 0.40, 7.0, 4.4
vv = dpm / m - u
Q.append(s(2, 3, 3,
    r'一個質量為 0.40 kg 的球以 7.0 m s$^{-1}$ 垂直撞向牆壁，然後沿原路反彈。碰撞期間球的動量改變的量值為 4.4 kg m s$^{-1}$。求球反彈的速率。',
    r'A ball of mass 0.40 kg hits a wall normally at 7.0 m s$^{-1}$ and rebounds along its original path. The magnitude of its change in momentum during the collision is 4.4 kg m s$^{-1}$. Find the rebound speed of the ball.',
    r'取撞向牆的方向為正：$\Delta p=0.40(-v-7.0)=-4.4$ 1M+1M；$v=%s$ m s$^{-1}$ 1A' % sf(vv, 2),
    r'Taking the direction towards the wall as positive: $\Delta p=0.40(-v-7.0)=-4.4$ 1M+1M; $v=%s$ m s$^{-1}$ 1A' % sf(vv, 2)))
assert sf(vv, 2) == '4.0'

# MS10 中：自由下落後的動量
m, t = 0.50, 0.60
v = g * t
Q.append(s(2, 2, 3,
    r'一個質量為 0.50 kg 的球由靜止自由下落。求球下落 0.60 s 後的動量。空氣阻力可略去不計。',
    r'A ball of mass 0.50 kg falls freely from rest. Find its momentum after falling for 0.60 s. Neglect air resistance.',
    r'$v=u+at=0+(9.81)(0.60)=%s$ m s$^{-1}$ 1M；$p=0.50(%s)=%s$ kg m s$^{-1}$，向下 1A' % (sf(v), sf(v), sf(m * v)),
    r'$v=u+at=0+(9.81)(0.60)=%s$ m s$^{-1}$ 1M; $p=0.50(%s)=%s$ kg m s$^{-1}$, downwards 1A' % (sf(v), sf(v), sf(m * v))))

# MS11 中：兩車總動量
p_tot = 2.0 * 1.5 + 3.0 * (-0.80)
Q.append(s(2, 2, 3,
    r'在一條光滑的水平路軌上，一架質量為 2.0 kg 的小車以 1.5 m s$^{-1}$ 向右運動，另一架質量為 3.0 kg 的小車以 0.80 m s$^{-1}$ 向左運動。求兩車的總動量。',
    r'On a smooth horizontal track, a trolley of mass 2.0 kg moves to the right at 1.5 m s$^{-1}$ and another trolley of mass 3.0 kg moves to the left at 0.80 m s$^{-1}$. Find the total momentum of the two trolleys.',
    r'取向右為正：$2.0(+1.5)+3.0(-0.80)$ 1M；$=+%s$ kg m s$^{-1}$，向右 1A' % sf(p_tot, 2),
    r'Taking rightwards as positive: $2.0(+1.5)+3.0(-0.80)$ 1M; $=+%s$ kg m s$^{-1}$, to the right 1A' % sf(p_tot, 2)))
assert sf(p_tot, 2) == '0.60'

# MS12 難：相同動能比較動量
mP, mQ, pP = 2.0, 0.50, 8.0
K = pP ** 2 / (2 * mP)
pQ = math.sqrt(2 * mQ * K)
Q.append(s(3, 3, 4,
    r'物體 P（質量 2.0 kg）和物體 Q（質量 0.50 kg）的動能相同。P 的動量的量值為 8.0 kg m s$^{-1}$。求 P 的動能及 Q 的動量的量值。',
    r'Object P (mass 2.0 kg) and object Q (mass 0.50 kg) have the same kinetic energy. The momentum of P has magnitude 8.0 kg m s$^{-1}$. Find the kinetic energy of P and the magnitude of the momentum of Q.',
    r'$KE=\dfrac{p^2}{2m}=\dfrac{8.0^2}{2(2.0)}=%s$ J 1M+1A；$p_Q=\sqrt{2(0.50)(%s)}=%s$ kg m s$^{-1}$ 1A' % (sf(K, 2), sf(K, 2), sf(pQ, 2)),
    r'$KE=\dfrac{p^2}{2m}=\dfrac{8.0^2}{2(2.0)}=%s$ J 1M+1A; $p_Q=\sqrt{2(0.50)(%s)}=%s$ kg m s$^{-1}$ 1A' % (sf(K, 2), sf(K, 2), sf(pQ, 2))))
assert sf(pQ, 2) == '4.0'

# MS13 難：動能增加 44%，動量增加百分之幾
Q.append(s(3, 2, 3,
    r'一件物體的動能增加了 44%（質量不變）。物體的動量的量值增加了百分之幾？',
    r'The kinetic energy of an object increases by 44% (its mass is unchanged). By what percentage does the magnitude of its momentum increase?',
    r'$p=\sqrt{2m\,KE}\propto\sqrt{KE}$：$\dfrac{p^{\prime}}{p}=\sqrt{1.44}=1.2$ 1M；增加 20%% 1A'.replace('%%', '%'),
    r'$p=\sqrt{2m\,KE}\propto\sqrt{KE}$: $\dfrac{p^{\prime}}{p}=\sqrt{1.44}=1.2$ 1M; an increase of 20%% 1A'.replace('%%', '%')))

# =====================================================================
# 衝量與 F–t 圖：SQ 10 題
# =====================================================================
T = 'impulse'


def ftsym(F0lab, times, shape, xl=r'$t$ / s', W=6.0, H=2.0):
    """沒有數值方格的 F–t 圖：shape 為 [(t, 相對高度 0–1)]，times 為要標示的時間。"""
    tmax = max(x for x, _ in shape)
    X = lambda x: x / tmax * (W - 0.8)
    s = PIC + r'\draw[->,thick] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (W, xl)
    s += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above,inner sep=2pt] {$F$};' % (H + 0.9)
    s += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(x), y * H) for x, y in shape) + ';'
    s += r'\draw[dashed] (0,%.3f) -- (%.3f,%.3f);' % (H, X([x for x, y in shape if y == 1][0]), H)
    for x, y in shape:
        if 0 < y < 1.0001 and x > 0:
            s += r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f);' % (X(x), X(x), y * H)
    s += r'\node[left,inner sep=2pt] at (0,%.3f) {%s};' % (H, F0lab)
    s += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    for tt in times:
        s += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%s};' % (X(tt), ('%g' % tt))
    return s + END


# ISQ1 易：恆力推手推車
m, F, t = 25, 50, 2.0
I = F * t
Q.append(sq(1,
    r'一名工人沿水平方向推一架原本靜止、質量為 25 kg 的手推車。推力 $F$ 隨時間 $t$ 的變化如下圖所示。摩擦力可略去不計。',
    r'A worker pushes horizontally on a cart of mass 25 kg which is initially at rest. The pushing force $F$ varies with time $t$ as shown in the graph. Friction is negligible.',
    [P(1, 2, r'求推力作用於手推車的衝量。', r'Find the impulse of the pushing force on the cart.',
       r'衝量 = 圖下面積 $=(50)(2.0)=%s$ N s 1A' % sf(I, 2), r'Impulse = area under graph $=(50)(2.0)=%s$ N s 1A' % sf(I, 2), '1A'),
     P(2, 3, r'求手推車最後的速率。', r'Find the final speed of the cart.',
       r'$Ft=mv-0$ 1M；$v=\dfrac{%s}{25}=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(I / m, 2)), r'$Ft=mv-0$ 1M; $v=\dfrac{%s}{25}=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(I / m, 2)), '1M+1A'),
     P(1, 2, r'若工人要在 4.0 s 內以恆力令手推車由靜止達到相同的速率，推力應是多少？', r'If the worker wants the cart to reach the same speed from rest in 4.0 s with a constant force, what should the force be?',
       r'衝量相同：$F=\dfrac{%s}{4.0}=%s$ N 1A' % (sf(I, 2), sf(I / 4, 2)), r'Same impulse: $F=\dfrac{%s}{4.0}=%s$ N 1A' % (sf(I, 2), sf(I / 4, 2)), '1A')],
    **same(graph([[(0, 0), (0, 50), (2.0, 50), (2.0, 0), (3.0, 0)]], 3.0, 60, 0.25, 5, 0.5, 10, c=0.4, fmt=lambda x: '%g' % x))))

# ISQ2 中：手球（三角形）
m, Fm, T_ = 0.45, 450, 8e-3
I = 0.5 * Fm * T_
v = I / m
I2 = 0.5 * Fm * 12e-3
Q.append(sq(2,
    r'一個質量為 0.45 kg 的手球原本靜止，被手擊中。手作用於球的力 $F$ 隨時間 $t$ 的變化如下圖所示（可略去重力）。',
    r'A handball of mass 0.45 kg, initially at rest, is struck by a hand. The force $F$ exerted by the hand on the ball varies with time $t$ as shown in the graph (gravity can be neglected).',
    [P(2, 3, r'求手作用於球的衝量。', r'Find the impulse exerted by the hand on the ball.',
       r'面積 $=\frac{1}{2}(450)(8\times10^{-3})$ 1M；$=%s$ N s 1A' % sf(I, 2), r'Area $=\frac{1}{2}(450)(8\times10^{-3})$ 1M; $=%s$ N s 1A' % sf(I, 2), '1M+1A'),
     P(1, 2, r'求球離手時的速率。', r'Find the speed of the ball as it leaves the hand.',
       r'$v=\dfrac{%s}{0.45}=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(v, 2)), r'$v=\dfrac{%s}{0.45}=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(v, 2)), '1A'),
     P(2, 3, r'另一名球員擊球時，最大力同樣是 450 N，但手與球接觸了 12 ms（F–$t$ 圖仍是三角形）。求球離手時的速率。', r'Another player strikes the ball with the same maximum force of 450 N, but the hand is in contact with the ball for 12 ms (the F–$t$ graph is still a triangle). Find the speed of the ball as it leaves the hand.',
       r'衝量 $=\frac{1}{2}(450)(12\times10^{-3})=%s$ N s 1M；$v=\dfrac{%s}{0.45}=%s$ m s$^{-1}$ 1A' % (sf(I2, 2), sf(I2, 2), sf(I2 / m, 2)),
       r'Impulse $=\frac{1}{2}(450)(12\times10^{-3})=%s$ N s 1M; $v=\dfrac{%s}{0.45}=%s$ m s$^{-1}$ 1A' % (sf(I2, 2), sf(I2, 2), sf(I2 / m, 2)), '1M+1A')],
    **same(graph([[(0, 0), (3, 450), (8, 0), (9, 0)]], 9, 500, 0.5, 50, 1, 100, xl=r'$t$ / ms', c=0.4))))
assert sf(v, 2) == '4.0' and sf(I2 / m, 2) == '6.0'

# ISQ3 中：力感應器（最大力未知）
m, u, v, T_ = 0.80, 0.50, -0.30, 0.16
dp = m * (v - u)
F0 = 2 * abs(dp) / T_
Q.append(sq(2,
    r'一架質量為 0.80 kg 的小車以 0.50 m s$^{-1}$ 撞向一個固定的力感應器，然後以 0.30 m s$^{-1}$ 沿原路彈回。下圖顯示感應器記錄的力的量值 $F$ 隨時間 $t$ 的變化，最大力為 $F_0$。取撞向感應器的方向為正。',
    r'A trolley of mass 0.80 kg hits a fixed force sensor at 0.50 m s$^{-1}$ and bounces back along its original path at 0.30 m s$^{-1}$. The graph shows the magnitude $F$ of the force recorded by the sensor against time $t$; the maximum force is $F_0$. Take the direction towards the sensor as positive.',
    [P(2, 3, r'求碰撞期間小車的動量改變。', r'Find the change in momentum of the trolley during the collision.',
       r'$\Delta p=0.80[(-0.30)-(+0.50)]$ 1M；$=%s$ kg m s$^{-1}$ 1A' % sf(dp, 2), r'$\Delta p=0.80[(-0.30)-(+0.50)]$ 1M; $=%s$ kg m s$^{-1}$ 1A' % sf(dp, 2), '1M+1A'),
     P(2, 3, r'求 $F_0$。', r'Find $F_0$.',
       r'面積 $=\frac{1}{2}F_0(0.16)=%s$ 1M；$F_0=%s$ N 1A' % (sf(-dp, 2), sf(F0, 2)), r'Area $=\frac{1}{2}F_0(0.16)=%s$ 1M; $F_0=%s$ N 1A' % (sf(-dp, 2), sf(F0, 2)), '1M+1A'),
     P(1, 2, r'解釋為何感應器作用於小車的衝量是負值。', r'Explain why the impulse exerted by the sensor on the trolley is negative.',
       r'感應器對小車的力指向離開感應器的方向（與所選的正方向相反），衝量方向與力相同，所以是負值 1', r'The force of the sensor on the trolley points away from the sensor (opposite to the chosen positive direction); impulse is in the direction of the force, so it is negative 1', '1')],
    **same(ftsym('$F_0$', [0.06, 0.16], [(0, 0), (0.06, 1.0), (0.16, 0)]))))
assert sf(F0, 2) == '8.0'

# ISQ4 難：正負兩段力
m, u = 2.0, 1.0
v2 = (m * u + 6 * 2) / m
v8 = (m * u + 6 * 2 - 3 * 6) / m
tr = 2 + (m * v2) / 3
Q.append(sq(3,
    r'一個質量為 2.0 kg 的冰壺在光滑冰面上以 1.0 m s$^{-1}$ 向右滑行。由 $t=0$ 起，一個水平力 $F$ 作用於冰壺，$F$ 隨時間 $t$ 的變化如下圖所示（取向右為正）。',
    r'A curling stone of mass 2.0 kg slides to the right at 1.0 m s$^{-1}$ on smooth ice. From $t=0$, a horizontal force $F$ acts on it, varying with time $t$ as shown in the graph (rightwards is positive).',
    [P(2, 3, r'求冰壺在 $t=2.0$ s 時的速度。', r'Find the velocity of the stone at $t=2.0$ s.',
       r'衝量 $=6.0\times2.0=+12$ N s 1M；$v=\dfrac{2.0(1.0)+12}{2.0}=+%s$ m s$^{-1}$ 1A' % sf(v2, 2),
       r'Impulse $=6.0\times2.0=+12$ N s 1M; $v=\dfrac{2.0(1.0)+12}{2.0}=+%s$ m s$^{-1}$ 1A' % sf(v2, 2), '1M+1A'),
     P(2, 3, r'求冰壺在 $t=8.0$ s 時的速度。', r'Find the velocity of the stone at $t=8.0$ s.',
       r'2.0 s 至 8.0 s 的衝量 $=(-3.0)(6.0)=-18$ N s 1M；$v=\dfrac{14-18}{2.0}=%s$ m s$^{-1}$（向左 %s m s$^{-1}$）1A' % (sf(v8, 2), sf(-v8, 2)),
       r'Impulse from 2.0 s to 8.0 s $=(-3.0)(6.0)=-18$ N s 1M; $v=\dfrac{14-18}{2.0}=%s$ m s$^{-1}$ (%s m s$^{-1}$ to the left) 1A' % (sf(v8, 2), sf(-v8, 2)), '1M+1A'),
     P(2, 3, r'求冰壺瞬時靜止的時刻。', r'Find the instant at which the stone is momentarily at rest.',
       r'$t=2.0$ s 時 $p=14$ kg m s$^{-1}$；需要 $-14$ N s 的衝量：$3.0\,\Delta t=14$ 1M；$t=2.0+%s=%s$ s 1A' % (sf(14 / 3, 3), sf(tr, 3)),
       r'At $t=2.0$ s, $p=14$ kg m s$^{-1}$; an impulse of $-14$ N s is needed: $3.0\,\Delta t=14$ 1M; $t=2.0+%s=%s$ s 1A' % (sf(14 / 3, 3), sf(tr, 3)), '1M+1A')],
    **same(graph([[(0, 0), (0, 6), (2, 6), (2, -3), (8, -3), (8, 0), (9, 0)]], 9, 7, 1, 1, 1, 1, ymin=-4, c=0.5))))
assert sf(v2, 2) == '7.0' and sf(v8, 2) == '-2.0' and sf(tr, 3) == '6.67'

# ISQ5 中：接棒球（最大力未知）
m, u = 0.145, 30
dp = m * u
k = 0.5 * 2e-3 + 6e-3 + 0.5 * 2e-3
F0 = dp / k
Q.append(sq(2,
    r'一個質量為 0.145 kg 的棒球以 30 m s$^{-1}$ 飛入捕手的手套並停下。下圖顯示手套作用於球的力的量值 $F$ 隨時間 $t$ 的變化，最大力為 $F_0$。',
    r'A baseball of mass 0.145 kg flies into a catcher’s glove at 30 m s$^{-1}$ and stops. The graph shows the magnitude $F$ of the force exerted by the glove on the ball against time $t$; the maximum force is $F_0$.',
    [P(1, 2, r'求球的動量改變的量值。', r'Find the magnitude of the change in momentum of the ball.',
       r'$0.145(30)=%s$ kg m s$^{-1}$ 1A' % sf(dp, 3), r'$0.145(30)=%s$ kg m s$^{-1}$ 1A' % sf(dp, 3), '1A'),
     P(2, 3, r'求 $F_0$。', r'Find $F_0$.',
       r'面積 $=F_0[\frac{1}{2}(0.002)+0.006+\frac{1}{2}(0.002)]=0.008F_0=%s$ 1M；$F_0=%s$ N 1A' % (sf(dp, 3), sf(F0, 3)),
       r'Area $=F_0[\frac{1}{2}(0.002)+0.006+\frac{1}{2}(0.002)]=0.008F_0=%s$ 1M; $F_0=%s$ N 1A' % (sf(dp, 3), sf(F0, 3)), '1M+1A'),
     P(2, 3, r'捕手接球時把手向後移，令每段時間都延長至原來的 2 倍（圖的形狀不變）。求新的最大力，並解釋為何最大力會減小。', r'The catcher moves his hand backwards while catching, so that every time interval is doubled (the shape of the graph is unchanged). Find the new maximum force and explain why it is smaller.',
       r'$F_0^{\prime}=%s$ N 1A；球的動量改變不變，圖下面積（衝量）不變，時間加倍，所以最大力減半 1' % sf(F0 / 2, 3),
       r'$F_0^{\prime}=%s$ N 1A; the change in momentum is the same, so the area (impulse) is unchanged; with the time doubled, the maximum force is halved 1' % sf(F0 / 2, 3), '1A+1')],
    **same(ftsym('$F_0$', [2, 8, 10], [(0, 0), (2, 1.0), (8, 1.0), (10, 0)], xl=r'$t$ / ms'))))
assert sf(F0, 3) == '544'

# ISQ6 難：起跑器（數方格）
m, Fm, T_ = 65, 1200, 0.40
area = 2 * Fm * T_ / math.pi
v = area / m
pts = [(i * 0.02, Fm * math.sin(math.pi * i * 0.02 / T_)) for i in range(21)]
Q.append(sq(3,
    r'一名質量為 65 kg 的短跑運動員由靜止從起跑器起跑。下圖顯示起跑器作用於運動員的水平力 $F$ 隨時間 $t$ 的變化。其他水平力可略去不計。',
    r'A sprinter of mass 65 kg starts from rest from the starting blocks. The graph shows the horizontal force $F$ exerted by the blocks on the sprinter against time $t$. Other horizontal forces can be neglected.',
    [P(2, 3, r'用數方格的方法估算起跑器作用於運動員的衝量。', r'By counting squares, estimate the impulse exerted by the blocks on the sprinter.',
       r'每一格代表 $(0.05)(200)=10$ N s 1M；約 30 至 31 格，衝量約 %s N s（接受 290–320 N s）1A' % sf(area, 2),
       r'Each square represents $(0.05)(200)=10$ N s 1M; about 30 to 31 squares, impulse about %s N s (accept 290–320 N s) 1A' % sf(area, 2), '1M+1A'),
     P(2, 3, r'求運動員離開起跑器時的速率。', r'Find the speed of the sprinter as he leaves the blocks.',
       r'$v=\dfrac{\text{衝量}}{m}=\dfrac{%s}{65}$ 1M；$\approx%s$ m s$^{-1}$（按 (a) 的答案）1A' % (sf(area, 2), sf(v, 2)),
       r'$v=\dfrac{\text{impulse}}{m}=\dfrac{%s}{65}$ 1M; $\approx%s$ m s$^{-1}$ (based on the answer to (a)) 1A' % (sf(area, 2), sf(v, 2)), '1M+1A'),
     P(1, 2, r'為何數方格只能得到估算值？提出一個令估算更準確的方法。', r'Why does counting squares give only an estimate? Suggest one way to make the estimate more accurate.',
       r'曲線經過的方格只能估計計算一部分；改用較小的方格（或把曲線下的部分分成多個細梯形計算）1',
       r'Squares cut by the curve can only be partly counted; use smaller squares (or divide the area into many narrow trapeziums) 1', '1')],
    **same(graph([(pts, 'very thick', True)], 0.45, 1400, 0.05, 200, 0.1, 200, c=0.6, fmt=lambda x: '%g' % x))))
assert sf(area, 2) == '310'

# ISQ7 易：探測器推進器
m, F, t, u = 1500, 450, 20, 120
I = F * t
dv = I / m
Q.append(sq(1,
    r'一部質量為 1500 kg 的太空探測器以 120 m s$^{-1}$ 在太空中航行。它的推進器產生 450 N 的恆定推力，啟動了 20 s。探測器質量的改變可略去不計。',
    r'A space probe of mass 1500 kg travels through space at 120 m s$^{-1}$. Its thruster produces a constant thrust of 450 N and is fired for 20 s. The change in mass of the probe can be neglected.',
    [P(1, 2, r'求推力的衝量。', r'Find the impulse of the thrust.',
       r'$Ft=(450)(20)=%s$ N s 1A' % sf(I, 2), r'$Ft=(450)(20)=%s$ N s 1A' % sf(I, 2), '1A'),
     P(2, 3, r'求探測器速率的改變。', r'Find the change in speed of the probe.',
       r'$Ft=m\Delta v$ 1M；$\Delta v=\dfrac{%s}{1500}=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(dv, 2)), r'$Ft=m\Delta v$ 1M; $\Delta v=\dfrac{%s}{1500}=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(dv, 2)), '1M+1A'),
     P(1, 2, r'若推力的方向與探測器的運動方向相反，求推進器關掉後探測器的速率。', r'If the thrust is opposite to the direction of motion of the probe, find the speed of the probe after the thruster is switched off.',
       r'$120-%s=%s$ m s$^{-1}$ 1A' % (sf(dv, 2), sf(u - dv)), r'$120-%s=%s$ m s$^{-1}$ 1A' % (sf(dv, 2), sf(u - dv)), '1A')]))

# ISQ8 難：彈跳球（力板）
m, h1 = 0.060, 0.80
u = math.sqrt(2 * g * h1)
I = 0.5 * 80 * 10e-3
v = I / m - u
h2 = v * v / (2 * g)
Q.append(sq(3,
    r'一個質量為 0.060 kg 的球從一塊力板之上 0.80 m 處由靜止落下，撞擊力板後豎直反彈。下圖顯示撞擊期間力板作用於球的力 $F$ 隨時間 $t$ 的變化。撞擊期間球的重量可略去不計；空氣阻力亦可略去不計。',
    r'A ball of mass 0.060 kg is released from rest 0.80 m above a force plate. It hits the plate and rebounds vertically. The graph shows the force $F$ exerted by the plate on the ball against time $t$ during the impact. The weight of the ball during the impact and air resistance can be neglected.',
    [P(1, 2, r'求球撞擊力板時的速率。', r'Find the speed of the ball as it hits the plate.',
       r'$\sqrt{2(9.81)(0.80)}=%s$ m s$^{-1}$ 1A' % sf(u), r'$\sqrt{2(9.81)(0.80)}=%s$ m s$^{-1}$ 1A' % sf(u), '1A'),
     P(1, 2, r'由圖求力板作用於球的衝量。', r'Using the graph, find the impulse exerted by the plate on the ball.',
       r'$\frac{1}{2}(80)(10\times10^{-3})=%s$ N s（向上）1A' % sf(I, 2), r'$\frac{1}{2}(80)(10\times10^{-3})=%s$ N s (upwards) 1A' % sf(I, 2), '1A'),
     P(2, 3, r'取向上為正，求球的反彈速率。', r'Taking upwards as positive, find the rebound speed of the ball.',
       r'$%s=0.060[v-(-%s)]$ 1M；$v=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(u), sf(v)), r'$%s=0.060[v-(-%s)]$ 1M; $v=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(u), sf(v)), '1M+1A'),
     P(1, 2, r'求球反彈的高度。', r'Find the height to which the ball rebounds.',
       r'$h=\dfrac{v^2}{2g}=%s$ m 1A' % sf(h2), r'$h=\dfrac{v^2}{2g}=%s$ m 1A' % sf(h2), '1A')],
    **same(graph([[(0, 0), (4, 80), (10, 0), (11, 0)]], 11, 90, 1, 10, 2, 20, xl=r'$t$ / ms', c=0.4))))
assert sf(v) == '2.70'

# ISQ9 中：兩種推法（面積相同）
m = 0.60
IX, IY = 3.0 * 0.4, 0.5 * 4.0 * 0.6
assert abs(IX - IY) < 1e-12
Q.append(sq(2,
    r'兩架相同的小車 X 和 Y（質量各為 0.60 kg）原本靜止在光滑水平路軌上，分別被推動。下圖顯示推力 $F$ 隨時間 $t$ 的變化（X：實線；Y：虛線）。',
    r'Two identical trolleys X and Y (each of mass 0.60 kg), initially at rest on a smooth horizontal track, are each pushed. The graph shows the pushing force $F$ against time $t$ (X: solid line; Y: dashed line).',
    [P(2, 3, r'求推力作用於 X 和 Y 的衝量。', r'Find the impulses of the pushing forces on X and on Y.',
       r'X：$(3.0)(0.40)=%s$ N s 1A；Y：$\frac{1}{2}(4.0)(0.60)=%s$ N s 1A' % (sf(IX, 2), sf(IY, 2)),
       r'X: $(3.0)(0.40)=%s$ N s 1A; Y: $\frac{1}{2}(4.0)(0.60)=%s$ N s 1A' % (sf(IX, 2), sf(IY, 2)), '1A+1A'),
     P(1, 2, r'求兩車最後的速率。', r'Find the final speeds of the two trolleys.',
       r'兩者均為 $\dfrac{%s}{0.60}=%s$ m s$^{-1}$ 1A' % (sf(IX, 2), sf(IX / m, 2)), r'Both: $\dfrac{%s}{0.60}=%s$ m s$^{-1}$ 1A' % (sf(IX, 2), sf(IX / m, 2)), '1A'),
     P(1, 2, r'一名學生說：「Y 所受的最大推力較大，所以 Y 最後的速率較大。」評論這說法。', r'A student says, ‘Y experiences a larger maximum force, so Y has a larger final speed.’ Comment on this statement.',
       r'錯誤：末速率由衝量（F–$t$ 圖下的面積）決定，不是由最大力決定；兩者面積相同，所以末速率相同 1',
       r'Incorrect: the final speed depends on the impulse (area under the F–$t$ graph), not on the maximum force; the areas are equal, so the final speeds are equal 1', '1')],
    **same(graph([[(0, 0), (0, 3), (0.4, 3), (0.4, 0), (0.7, 0)], ([(0, 0), (0.3, 4), (0.6, 0)], 'very thick,dashed', False)],
                 0.7, 5, 0.05, 0.5, 0.1, 1, c=0.4, fmt=lambda x: '%g' % x, extra=[(0.4, 3, 'X', 'above right'), (0.3, 4, 'Y', 'above')]))))
assert sf(IX / m, 2) == '2.0'

# ISQ10 中：擲向牆的球
m, u = 0.15, 7.0
I = 0.5 * 300 * 12e-3
v = I / m - u
dK = 0.5 * m * (u * u - v * v)
Q.append(sq(2,
    r'一個質量為 0.15 kg 的球以 7.0 m s$^{-1}$ 垂直擲向牆壁，然後沿原路反彈。下圖顯示碰撞期間牆作用於球的力 $F$ 隨時間 $t$ 的變化。取離開牆的方向為正。',
    r'A ball of mass 0.15 kg is thrown normally at a wall at 7.0 m s$^{-1}$ and rebounds along its original path. The graph shows the force $F$ exerted by the wall on the ball against time $t$ during the collision. Take the direction away from the wall as positive.',
    [P(1, 2, r'求牆作用於球的衝量。', r'Find the impulse exerted by the wall on the ball.',
       r'$\frac{1}{2}(300)(12\times10^{-3})=+%s$ N s 1A' % sf(I, 2), r'$\frac{1}{2}(300)(12\times10^{-3})=+%s$ N s 1A' % sf(I, 2), '1A'),
     P(2, 3, r'求球的反彈速率。', r'Find the rebound speed of the ball.',
       r'$%s=0.15[v-(-7.0)]$ 1M；$v=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(v, 2)), r'$%s=0.15[v-(-7.0)]$ 1M; $v=%s$ m s$^{-1}$ 1A' % (sf(I, 2), sf(v, 2)), '1M+1A'),
     P(2, 3, r'求碰撞中球損失的動能。', r'Find the kinetic energy lost by the ball in the collision.',
       r'$\frac{1}{2}(0.15)(7.0^2-%s^2)$ 1M；$=%s$ J 1A' % (sf(v, 2), sf(dK, 2)), r'$\frac{1}{2}(0.15)(7.0^2-%s^2)$ 1M; $=%s$ J 1A' % (sf(v, 2), sf(dK, 2)), '1M+1A')],
    **same(graph([[(0, 0), (5, 300), (12, 0), (13, 0)]], 13, 350, 1, 25, 2, 50, xl=r'$t$ / ms', c=0.4))))
assert sf(v, 2) == '5.0' and sf(dK, 2) == '1.8'

# =====================================================================
# 衝量與 F–t 圖：S 7 題
# =====================================================================
# IS1 易
Q.append(s(1, 2, 2,
    r'一名球員以 250 N 的平均力踢一個原本靜止、質量為 0.50 kg 的球，腳與球接觸了 0.040 s。求球離腳時的速率。',
    r'A player kicks a ball of mass 0.50 kg, initially at rest, with an average force of 250 N. The foot is in contact with the ball for 0.040 s. Find the speed of the ball as it leaves the foot.',
    r'衝量 $=(250)(0.040)=10$ N s 1M；$v=\dfrac{10}{0.50}=%s$ m s$^{-1}$ 1A' % sf(250 * 0.040 / 0.50, 2),
    r'Impulse $=(250)(0.040)=10$ N s 1M; $v=\dfrac{10}{0.50}=%s$ m s$^{-1}$ 1A' % sf(250 * 0.040 / 0.50, 2)))

# IS2 易
I = 0.5 * 1.5e3 * 6.0e-3
Q.append(s(1, 2, 2,
    r'錘子敲擊釘子時，錘子作用於釘子的力由零均勻增至最大值 1.5 kN，再均勻減至零，整個過程歷時 6.0 ms。求錘子作用於釘子的衝量的量值。',
    r'When a hammer strikes a nail, the force on the nail rises uniformly from zero to a maximum of 1.5 kN and then falls uniformly to zero, the whole process lasting 6.0 ms. Find the magnitude of the impulse exerted by the hammer on the nail.',
    r'衝量 = 三角形面積 $=\frac{1}{2}(1.5\times10^{3})(6.0\times10^{-3})$ 1M；$=%s$ N s 1A' % sf(I, 2),
    r'Impulse = area of triangle $=\frac{1}{2}(1.5\times10^{3})(6.0\times10^{-3})$ 1M; $=%s$ N s 1A' % sf(I, 2)))
assert sf(I, 2) == '4.5'

# IS3 中
m, u = 900, 54 / 3.6
I = m * u
Q.append(s(2, 2, 3,
    r'一輛質量為 900 kg 的汽車以 54 km h$^{-1}$ 行駛，煞車後停下。求令汽車停下所需的衝量。',
    r'A car of mass 900 kg travels at 54 km h$^{-1}$ and is braked to rest. Find the impulse needed to stop the car.',
    r'$u=15$ m s$^{-1}$；衝量 $=\Delta p=900(0-15)$ 1M；$=%s$ N s，即 $%s$ N s，方向與汽車運動方向相反 1A' % (sci(-I, 3), sci(I, 3)),
    r'$u=15$ m s$^{-1}$; impulse $=\Delta p=900(0-15)$ 1M; $=%s$ N s, i.e. $%s$ N s opposite to the motion of the car 1A' % (sci(-I, 3), sci(I, 3))))

# IS4 中
m, u, v, t = 3.0, 2.0, -3.0, 0.25
F = m * (v - u) / t
Q.append(s(2, 3, 3,
    r'取向右為正。一個恆力作用於一件質量為 3.0 kg 的物體 0.25 s，令物體的速度由 $+2.0$ m s$^{-1}$ 變為 $-3.0$ m s$^{-1}$。求該力。',
    r'Take rightwards as positive. A constant force acts on an object of mass 3.0 kg for 0.25 s, changing its velocity from $+2.0$ m s$^{-1}$ to $-3.0$ m s$^{-1}$. Find the force.',
    r'$Ft=m(v-u)$ 1M；$F(0.25)=3.0(-3.0-2.0)$ 1M；$F=%s$ N（即 %s N 向左）1A' % (sf(F, 2), sf(-F, 2)),
    r'$Ft=m(v-u)$ 1M; $F(0.25)=3.0(-3.0-2.0)$ 1M; $F=%s$ N (i.e. %s N to the left) 1A' % (sf(F, 2), sf(-F, 2))))
assert sf(F, 2) == '-60'

# IS5 中：梯形 F–t 圖（有初速度）
m, u = 0.50, 2.0
area = 0.5 * 0.5 * 6 + 1.0 * 6 + 0.5 * 0.5 * 6
v = u + area / m
Q.append(s(2, 3, 3,
    r'一件質量為 0.50 kg 的物體在光滑水平面上以 2.0 m s$^{-1}$ 運動。一個與運動方向相同的水平力 $F$ 作用於物體，$F$ 隨時間 $t$ 的變化如下圖所示。求物體最後的速率。',
    r'An object of mass 0.50 kg moves at 2.0 m s$^{-1}$ on a smooth horizontal surface. A horizontal force $F$ in the direction of motion acts on it, varying with time $t$ as shown in the graph. Find the final speed of the object.',
    r'面積 $=\frac{1}{2}(0.5)(6.0)+(1.0)(6.0)+\frac{1}{2}(0.5)(6.0)=%s$ N s 1M；$0.50v=0.50(2.0)+%s$ 1M；$v=%s$ m s$^{-1}$ 1A' % (sf(area, 2), sf(area, 2), sf(v, 2)),
    r'Area $=\frac{1}{2}(0.5)(6.0)+(1.0)(6.0)+\frac{1}{2}(0.5)(6.0)=%s$ N s 1M; $0.50v=0.50(2.0)+%s$ 1M; $v=%s$ m s$^{-1}$ 1A' % (sf(area, 2), sf(area, 2), sf(v, 2)),
    **same(graph([[(0, 0), (0.5, 6), (1.5, 6), (2.0, 0), (2.5, 0)]], 2.5, 7, 0.25, 1, 0.5, 1, c=0.45, fmt=lambda x: '%g' % x))))
assert sf(v, 2) == '20'

# IS6 易：重量的衝量
m, t = 50, 1.2
I = m * g * t
Q.append(s(1, 2, 2,
    r'一名質量為 50 kg 的跳水員由跳台落下，在空中歷時 1.2 s。求在這段時間內重量作用於跳水員的衝量。空氣阻力可略去不計。',
    r'A diver of mass 50 kg falls from a platform and is in the air for 1.2 s. Find the impulse of the weight on the diver during this time. Neglect air resistance.',
    r'衝量 $=mgt=(50)(9.81)(1.2)$ 1M；$=%s$ N s，向下 1A' % sf(I), r'Impulse $=mgt=(50)(9.81)(1.2)$ 1M; $=%s$ N s, downwards 1A' % sf(I)))
assert sf(I) == '589'

# IS7 難：起跳
m, F, t = 60, 900, 0.25
v = F * t / m
h = v * v / (2 * g)
Q.append(s(3, 3, 4,
    r'一名質量為 60 kg 的學生由蹲下靜止的姿勢垂直向上跳起。起跳期間，作用於他的合力（向上）可視為 900 N 的恆力，歷時 0.25 s。求他離地時的速率，以及他的重心離地後能再上升多高。空氣阻力可略去不計。',
    r'A student of mass 60 kg jumps vertically upwards from rest in a crouched position. During take-off, the net (upward) force on him can be taken as a constant 900 N acting for 0.25 s. Find his speed when he leaves the ground and how much higher his centre of gravity rises after leaving the ground. Neglect air resistance.',
    r'$Ft=mv$：$v=\dfrac{(900)(0.25)}{60}=%s$ m s$^{-1}$ 1M+1A；$h=\dfrac{v^2}{2g}=%s$ m 1A' % (sf(v, 3), sf(h, 3)),
    r'$Ft=mv$: $v=\dfrac{(900)(0.25)}{60}=%s$ m s$^{-1}$ 1M+1A; $h=\dfrac{v^2}{2g}=%s$ m 1A' % (sf(v, 3), sf(h, 3))))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('mom', 'MC'): 33, ('mom', 'SQ'): 20, ('mom', 'S'): 13,
                           ('impulse', 'MC'): 17, ('impulse', 'SQ'): 10, ('impulse', 'S'): 7}), cnt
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
        assert '上題' not in txt and "\\'s" not in txt and '%%' not in txt and '<br' not in txt, i
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
