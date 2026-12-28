# B7 新題 批次 B7-b2：衝量與 F–t 圖（impulse）、力與動量變化率（force）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from figlib import thermometer, bulb  # noqa: F401（本批次不需要溫度計／燈泡）

TOPICS = {'impulse': {'zh': '衝量與 F–t 圖', 'en': 'Impulse and F–t graphs'},
          'force': {'zh': '力與動量變化率', 'en': 'Force as rate of change of momentum'}}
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
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def U(x, unit, n=3):
    return '%s %s' % (sf(x, n), unit)


def US(x, unit, n=3):
    return r'$%s$ %s' % (sci(x, n), unit)


MS = r'm s$^{-1}$'
NS = 'N s'
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARR = '-{Stealth[length=2.6mm]}'
DIM = '{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}'


def _fmt(v):
    s = '%.6g' % v
    return s


def graph(curves, xmax, ymax, nx, ny, xt, yt, xlab=r'$t$ / s', ylab=r'$F$ / N', u=0.5, nneg=0, notes=''):
    """方格線圖（正方形格，每格 u cm）。curves：[(pts, style, lab, (x,y,anchor))]；
    xmax 對應 nx 格，ymax 對應 ny 格；nneg：t 軸下面的格數。xt=(每隔幾格標一次, 每次增加的數值)。"""
    W, H, Hn = nx * u, ny * u, nneg * u
    b = PIC + r'\draw[gray!45,step=%.3f] (0,%.3f) grid (%.3f,%.3f);' % (u, -Hn, W, H)
    b += r'\draw[thick,-{Stealth[length=2.2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.4, xlab)
    b += r'\draw[thick,-{Stealth[length=2.2mm]}] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (-Hn, H + 0.4, ylab)
    k, st = xt
    i = k
    while i <= nx:
        lab = _fmt(i // k * st)
        if nneg:
            b += r'\node[below,font=\footnotesize] at (%.3f,%.3f) {%s};' % (i * u, -Hn, lab)
        else:
            b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * u, lab)
        i += k
    if nneg:
        b += r'\node[below,font=\footnotesize] at (0,%.3f) {0};' % (-Hn)
    else:
        b += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    k2, st2 = yt
    j = k2
    while j <= ny:
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * u, _fmt(j // k2 * st2))
        j += k2
    j = k2
    while j <= nneg:
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {$-%s$};' % (-j * u, _fmt(j // k2 * st2))
        j += k2
    if nneg:
        b += r'\node[left,font=\footnotesize] at (0,0) {0};'
    sx, sy = W / xmax, H / ymax
    for c in curves:
        pts, style = c[0], c[1]
        b += r'\draw[%s] %s;' % (style, ' -- '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in pts))
        if len(c) > 2 and c[2]:
            x, y, anc = c[3]
            b += r'\node[%s,fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (anc, x * sx, y * sy, c[2])
    return b + notes + END


def halfsine(T, Fm, n=40, t0=0.0):
    return [(t0 + T * i / n, Fm * math.sin(math.pi * i / n)) for i in range(n + 1)]


def tab(rows, colfmt=None):
    n = len(rows[0])
    cf = colfmt or '|' + 'c|' * n
    body = r' \\ \hline '.join(' & '.join(r) for r in rows)
    return r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{%s}\hline %s \\ \hline\end{tabular}}' % (cf, body)


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tabs(rz, re_):
    return {'fig_zh': tab(rz), 'fig_en': tab(re_)}


def ground(x1, x2, y=0.0):
    b = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.15
    while x < x2 - 0.05:
        b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.18, y - 0.18)
        x += 0.32
    return b


def wall(x, y1, y2):
    b = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y1, x, y2)
    y = y1 + 0.15
    while y < y2 - 0.05:
        b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + 0.18, y - 0.18)
        y += 0.32
    return b


# ---------------- 題目 helper ----------------
CHECK = []
NUM = []      # (算出的值, 獨立重算的值)
_rng = random.Random(7202)
LETTERS = list('ABCD' * 13)[:50]
_rng.shuffle(LETTERS)
_li = [0]


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = LETTERS[_li[0]]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    wl = [x for x in 'ABCD' if x != letter]
    for i in range(3):
        why_zh = why_zh.replace('<W%d>' % i, wl[i])
        why_en = why_en.replace('<W%d>' % i, wl[i])
    why_zh = why_zh.replace('<C>', letter)
    why_en = why_en.replace('<C>', letter)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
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


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


F1 = {'cap_zh': '圖 1', 'cap_en': 'Figure 1'}
Q = []

# ======================================================================
# impulse MC（33）
# ======================================================================
# I1
Q.append(mc('impulse', 1,
    r'衝量的單位 N s 相等於以下哪一個單位？',
    r'The unit of impulse, N s, is equivalent to which of the following units?',
    r'kg m s$^{-1}$', [r'kg m s$^{-2}$', r'N s$^{-1}$', r'J s'],
    r'1 N $=$ 1 kg m s$^{-2}$，所以 1 N s $=$ 1 kg m s$^{-2}\times$ s $=$ 1 kg m s$^{-1}$，與動量的單位相同，選 <C>。<W0> 是力的單位；<W1> 把秒放在分母；<W2> 把牛頓當作焦耳。',
    r'1 N $=$ 1 kg m s$^{-2}$, so 1 N s $=$ 1 kg m s$^{-2}\times$ s $=$ 1 kg m s$^{-1}$, the same as the unit of momentum, so <C>. <W0> is the unit of force; <W1> puts the second in the denominator; <W2> confuses newtons with joules.'))

# I2
F, t = 25, 0.40
NUM.append((F * t, 10.0))
Q.append(mc('impulse', 1,
    r'在冰上，一根冰球棍以 25 N 的恆力推一個冰球，歷時 0.40 s。冰球棍給予冰球的衝量是多少？',
    r'On ice, a hockey stick pushes a puck with a constant force of 25 N for 0.40 s. What is the impulse given to the puck by the stick?',
    U(F * t, NS, 2), [U(F / t, NS, 2), U(0.5 * F * t, NS, 2), U(t / F, NS, 2)],
    r'衝量 $=Ft=25\times0.40=10$ N s，選 <C>。<W0> 把力除以時間；<W1> 多乘了 $\frac12$（力是恆定的，F–t 圖是長方形）；<W2> 把時間除以力。',
    r'Impulse $=Ft=25\times0.40=10$ N s, so <C>. <W0> divides force by time; <W1> wrongly multiplies by $\frac12$ (the force is constant, so the F–t graph is a rectangle); <W2> divides time by force.'))

# I3
Fm, T = 600, 4.0e-3
J3 = 0.5 * Fm * T
NUM.append((J3, 1.2))
Q.append(mc('impulse', 1,
    r'一支桌球棍擊打一個靜止的桌球。圖中的線圖顯示桌球所受的力 $F$ 隨時間 $t$ 的變化。桌球所受的衝量是多少？',
    r'A cue strikes a snooker ball at rest. The graph shows how the force $F$ on the ball varies with time $t$. What is the impulse on the ball?',
    U(J3, NS, 2), [U(2 * J3, NS, 2), U(J3 * 1000, NS, 2), U(J3 / 2, NS, 2)],
    r'衝量 $=$ 線下面積 $=\frac12\times600\times(4.0\times10^{-3})=1.2$ N s，選 <C>。<W0> 漏了三角形面積的 $\frac12$；<W1> 沒有把 ms 轉為 s；<W2> 多除了 2。',
    r'Impulse $=$ area under the graph $=\frac12\times600\times(4.0\times10^{-3})=1.2$ N s, so <C>. <W0> omits the $\frac12$ for a triangle; <W1> does not convert ms to s; <W2> divides by 2 again.',
    fig=graph([([(0, 0), (2, 600), (4, 0)], 'very thick')], 5, 700, 10, 7, (2, 1), (2, 200), xlab=r'$t$ / ms')))

# I4
Q.append(mc('impulse', 1,
    r'一件物體所受的合力 $F$ 對時間 $t$ 的線圖下的面積代表甚麼？',
    r'What does the area under the graph of net force $F$ against time $t$ acting on an object represent?',
    ('物體的動量改變', 'the change in momentum of the object'),
    [('物體的動能改變', 'the change in kinetic energy of the object'),
     ('合力對物體所作的功', 'the work done by the net force on the object'),
     ('物體的加速度', 'the acceleration of the object')],
    r'$F$–$t$ 圖下的面積 $=\sum F\Delta t=$ 衝量 $=$ 動量改變，選 <C>。<W0> 和 <W1> 是 $F$–位移圖下面積的意義；<W2> 是 $F/m$，不是面積。',
    r'Area under an $F$–$t$ graph $=\sum F\Delta t=$ impulse $=$ change in momentum, so <C>. <W0> and <W1> are what the area under an $F$–displacement graph gives; <W2> is $F/m$, not an area.'))

# I5
m5, J5 = 0.16, 4.0
NUM.append((J5 / m5, 25.0))
Q.append(mc('impulse', 1,
    r'一個質量為 0.16 kg 的木球原本靜止於光滑水平面上。一根木槌給予木球 4.0 N s 的衝量。木球離開木槌時的速率是多少？',
    r'A wooden ball of mass 0.16 kg is initially at rest on a smooth horizontal surface. A mallet gives the ball an impulse of 4.0 N s. What is the speed of the ball as it leaves the mallet?',
    U(J5 / m5, MS, 2), [U(J5 * m5, MS, 2), U(J5 / m5 / 2, MS, 2), U(J5 / m5 ** 2, MS, 2)],
    r'衝量 $=$ 動量改變：$4.0=0.16v$，$v=25$ m s$^{-1}$，選 <C>。<W0> 把衝量乘質量；<W1> 多除了 2；<W2> 除了兩次質量。',
    r'Impulse $=$ change in momentum: $4.0=0.16v$, $v=25$ m s$^{-1}$, so <C>. <W0> multiplies impulse by mass; <W1> divides by 2 again; <W2> divides by the mass twice.'))

# I6
m6, u6, v6 = 0.27, 12.0, 9.0
J6 = m6 * (u6 + v6)
NUM.append((J6, 5.67))
Q.append(mc('impulse', 2,
    r'一個質量為 0.27 kg 的排球以 12 m s$^{-1}$ 豎直向下撞向地面，然後以 9.0 m s$^{-1}$ 豎直向上反彈。地面給予排球的衝量的量值是多少？（撞擊期間排球的重量可略去不計。）',
    r'A volleyball of mass 0.27 kg hits the ground vertically downwards at 12 m s$^{-1}$ and rebounds vertically upwards at 9.0 m s$^{-1}$. What is the magnitude of the impulse on the volleyball from the ground? (The weight of the ball during the impact can be neglected.)',
    U(J6, NS, 2), [U(m6 * (u6 - v6), NS, 2), U(m6 * u6, NS, 2), U(m6 * v6, NS, 2)],
    r'取向上為正：$\Delta p=0.27(+9.0)-0.27(-12)=0.27\times21=%s$ N s，選 <C>。<W0> 反彈速度沒有加負號，把兩個速率相減；<W1> 只計撞擊前的動量；<W2> 只計反彈後的動量。' % sf(J6, 2),
    r'Taking upwards as positive: $\Delta p=0.27(+9.0)-0.27(-12)=0.27\times21=%s$ N s, so <C>. <W0> ignores the change of direction and subtracts the speeds; <W1> uses only the momentum before impact; <W2> uses only the momentum after the rebound.' % sf(J6, 2)))

# I7
J7 = 800 * (4 + 2) * 1e-3
NUM.append((J7, 0.5 * 800 * 2e-3 * 2 + 800 * 4e-3))
Q.append(mc('impulse', 2,
    r'一支棒球棍擊中棒球。圖中的線圖顯示擊球期間球棍對棒球的力 $F$ 隨時間 $t$ 的變化。球棍給予棒球的衝量是多少？',
    r'A baseball bat hits a baseball. The graph shows how the force $F$ exerted by the bat on the ball varies with time $t$ during the hit. What is the impulse given to the ball by the bat?',
    U(J7, NS, 2), [U(800 * 8e-3, NS, 2), U(800 * 4e-3, NS, 2), U(J7 / 2, NS, 2)],
    r'面積 $=$ 兩個三角形 $+$ 長方形 $=2\times\frac12(800)(2\times10^{-3})+800(4\times10^{-3})=%s$ N s，選 <C>。<W0> 把整段 8 ms 當作長方形；<W1> 只計中間長方形；<W2> 把整個梯形面積再除以 2。' % sf(J7, 2),
    r'Area $=$ two triangles $+$ a rectangle $=2\times\frac12(800)(2\times10^{-3})+800(4\times10^{-3})=%s$ N s, so <C>. <W0> treats the whole 8 ms as a rectangle; <W1> counts only the middle rectangle; <W2> halves the trapezium area.' % sf(J7, 2),
    fig=graph([([(0, 0), (2, 800), (6, 800), (8, 0)], 'very thick')], 10, 1000, 10, 5, (2, 2), (1, 200), xlab=r'$t$ / ms')))

# I8
m8, Fm8, T8 = 0.17, 1500, 6.0e-3
v8 = 0.5 * Fm8 * T8 / m8
NUM.append((v8, 4.5 / 0.17))
Q.append(mc('impulse', 2,
    r'一個質量為 0.17 kg 的冰球原本靜止於冰面上，被冰球棍擊打。圖中的線圖顯示冰球所受的力 $F$ 隨時間 $t$ 的變化。冰球被擊打後的速率是多少？（冰面的摩擦可略去不計。）',
    r'An ice-hockey puck of mass 0.17 kg is initially at rest on the ice and is struck by a hockey stick. The graph shows how the force $F$ on the puck varies with time $t$. What is the speed of the puck after it is struck? (Friction from the ice can be neglected.)',
    U(v8, MS, 2), [U(2 * v8, MS, 2), U(0.5 * Fm8 * T8 * m8, MS, 2), U(v8 * 1000, MS, 2)],
    r'衝量 $=\frac12(1500)(6.0\times10^{-3})=4.5$ N s；$v=\dfrac{4.5}{0.17}=%s$ m s$^{-1}$，選 <C>。<W0> 漏了 $\frac12$；<W1> 把衝量乘質量；<W2> 沒有把 ms 轉為 s。' % sf(v8, 2),
    r'Impulse $=\frac12(1500)(6.0\times10^{-3})=4.5$ N s; $v=\dfrac{4.5}{0.17}=%s$ m s$^{-1}$, so <C>. <W0> omits the $\frac12$; <W1> multiplies the impulse by the mass; <W2> does not convert ms to s.' % sf(v8, 2),
    fig=graph([([(0, 0), (3, 1500), (6, 0)], 'very thick')], 8, 2000, 8, 4, (2, 2), (1, 500), xlab=r'$t$ / ms')))

# I9
Q.append(mc('impulse', 2,
    r'一架小車在光滑水平路軌上運動。圖中的線圖顯示小車所受的合力 $F$ 隨時間 $t$ 的變化（取向右為正）。由 $t=0$ 至 $t=4.0$ s，小車所受的總衝量是多少？',
    r'A trolley moves on a smooth horizontal track. The graph shows how the net force $F$ on the trolley varies with time $t$ (rightwards is taken as positive). What is the total impulse on the trolley from $t=0$ to $t=4.0$ s?',
    r'$+6.0$ N s', [r'$+18$ N s', r'$+12$ N s', r'$-6.0$ N s'],
    r'$t$ 軸以上的面積 $=6\times2.0=+12$ N s；以下的面積 $=-3\times2.0=-6.0$ N s；總衝量 $=+12-6.0=+6.0$ N s，選 <C>。<W0> 把兩塊面積的量值相加；<W1> 只計正的部分；<W2> 弄錯了正負號。',
    r'Area above the $t$-axis $=6\times2.0=+12$ N s; area below $=-3\times2.0=-6.0$ N s; total impulse $=+12-6.0=+6.0$ N s, so <C>. <W0> adds the magnitudes of the two areas; <W1> counts only the positive part; <W2> gets the sign wrong.',
    fig=graph([([(0, 0), (0, 6), (2, 6), (2, -3), (4, -3), (4, 0)], 'very thick')], 5, 8, 10, 8, (2, 1), (2, 2), nneg=4)))

# I10
Q.append(mc('impulse', 2,
    r'以下哪些有關衝量的陳述是正確的？\\(1) 衝量是向量，其方向與作用力的方向相同。\\(2) 物體所受的衝量等於它的動能改變。\\(3) 若兩件質量不同的物體受到相同的衝量，兩者的動量改變相同。',
    r'Which of the following statements about impulse are correct?\\(1) Impulse is a vector in the same direction as the applied force.\\(2) The impulse on an object equals its change in kinetic energy.\\(3) If two objects of different masses receive the same impulse, their changes in momentum are the same.',
    st('13'), [st('12'), st('23'), st('123')],
    r'(1) 對：衝量 $=Ft$，方向與力相同。(2) 錯：衝量等於動量改變，不是動能改變（兩者單位也不同）。(3) 對：衝量 $=\Delta p$，與質量無關；質量不同只令速度改變不同。選 <C>。',
    r'(1) Correct: impulse $=Ft$, in the direction of the force. (2) Wrong: impulse equals the change in momentum, not in kinetic energy (they even have different units). (3) Correct: impulse $=\Delta p$, independent of mass; different masses only give different changes in velocity. So <C>.'))

# I11
m11, u11 = 1200, 15
NUM.append((m11 * u11, 1.8e4))
Q.append(mc('impulse', 1,
    r'一輛質量為 1200 kg 的汽車以 15 m s$^{-1}$ 在水平路上行駛。要令汽車停下，需要給予汽車多大的衝量？',
    r'A car of mass 1200 kg travels at 15 m s$^{-1}$ on a level road. What impulse must be given to the car to bring it to rest?',
    US(m11 * u11, NS, 2), [US(0.5 * m11 * u11 ** 2, NS, 2), U(m11 / u11, NS, 2), US(0.5 * m11 * u11, NS, 2)],
    r'所需衝量的量值 $=\Delta p=mu=1200\times15=1.8\times10^{4}$ N s，選 <C>。<W0> 用了動能 $\frac12mv^2$；<W1> 把質量除以速率；<W2> 多乘了 $\frac12$。',
    r'Magnitude of impulse $=\Delta p=mu=1200\times15=1.8\times10^{4}$ N s, so <C>. <W0> uses the kinetic energy $\frac12mv^2$; <W1> divides mass by speed; <W2> wrongly includes $\frac12$.'))

# I12
m12, u12 = 2.0, 3.0
J12 = -0.5 * 10 * 1.6
v12 = (m12 * u12 + J12) / m12
NUM.append((v12, -1.0))
Q.append(mc('impulse', 3,
    r'一個質量為 2.0 kg 的木塊以 3.0 m s$^{-1}$ 在光滑水平面上向右運動。一個向左的力作用於木塊，圖中的線圖顯示這個力的量值 $F$ 隨時間 $t$ 的變化。力停止作用後，木塊的速度是多少？',
    r'A block of mass 2.0 kg moves to the right at 3.0 m s$^{-1}$ on a smooth horizontal surface. A leftward force acts on the block. The graph shows how the magnitude $F$ of this force varies with time $t$. What is the velocity of the block after the force stops acting?',
    ('1.0 m s$^{-1}$ 向左', '1.0 m s$^{-1}$ to the left'),
    [('1.0 m s$^{-1}$ 向右', '1.0 m s$^{-1}$ to the right'), ('7.0 m s$^{-1}$ 向右', '7.0 m s$^{-1}$ to the right'),
     ('5.0 m s$^{-1}$ 向左', '5.0 m s$^{-1}$ to the left')],
    r'取向右為正：衝量 $=-\frac12(10)(1.6)=-8.0$ N s；$2.0v-2.0(3.0)=-8.0$，$v=-1.0$ m s$^{-1}$，即 1.0 m s$^{-1}$ 向左，選 <C>。<W0> 弄錯方向；<W1> 把衝量當作向右；<W2> 漏了三角形面積的 $\frac12$（衝量當作 $-16$ N s）。',
    r'Taking rightwards as positive: impulse $=-\frac12(10)(1.6)=-8.0$ N s; $2.0v-2.0(3.0)=-8.0$, $v=-1.0$ m s$^{-1}$, i.e. 1.0 m s$^{-1}$ to the left, so <C>. <W0> gets the direction wrong; <W1> treats the impulse as rightwards; <W2> omits the $\frac12$ (impulse taken as $-16$ N s).',
    fig=graph([([(0, 0), (0.8, 10), (1.6, 0)], 'very thick')], 2.0, 12, 10, 6, (2, 0.4), (1, 2))))

# I13
m13, u13, v13 = 1500, 36 / 3.6, 72 / 3.6
NUM.append((m13 * (v13 - u13), 1.5e4))
Q.append(mc('impulse', 2,
    r'一輛質量為 1500 kg 的汽車在筆直的公路上加速，速率由 36 km h$^{-1}$ 增至 72 km h$^{-1}$。汽車所受的合力給予汽車的衝量是多少？',
    r'A car of mass 1500 kg accelerates along a straight road, and its speed increases from 36 km h$^{-1}$ to 72 km h$^{-1}$. What is the impulse given to the car by the net force on it?',
    US(m13 * (v13 - u13), NS, 2), [US(m13 * 36, NS, 2), US(m13 * v13, NS, 2), US(0.5 * m13 * (v13 ** 2 - u13 ** 2), NS, 2)],
    r'36 km h$^{-1}=10$ m s$^{-1}$，72 km h$^{-1}=20$ m s$^{-1}$；衝量 $=1500(20-10)=1.5\times10^{4}$ N s，選 <C>。<W0> 沒有把 km h$^{-1}$ 轉為 m s$^{-1}$；<W1> 只用了末速度；<W2> 計算的是動能改變。',
    r'36 km h$^{-1}=10$ m s$^{-1}$ and 72 km h$^{-1}=20$ m s$^{-1}$; impulse $=1500(20-10)=1.5\times10^{4}$ N s, so <C>. <W0> does not convert km h$^{-1}$ to m s$^{-1}$; <W1> uses only the final velocity; <W2> calculates the change in kinetic energy.'))

# I14
Q.append(mc('impulse', 2,
    r'兩個球 X 和 Y 原本靜止於光滑水平面上，X 的質量為 $m$，Y 的質量為 $2m$。兩球各受到相同的衝量。X 與 Y 最終速率之比是多少？',
    r'Two balls X and Y are initially at rest on a smooth horizontal surface. The mass of X is $m$ and that of Y is $2m$. Each ball receives the same impulse. What is the ratio of the final speed of X to that of Y?',
    '2 : 1', ['1 : 2', '1 : 1', '4 : 1'],
    r'衝量相同，動量改變相同：$mv_X=2mv_Y$，所以 $v_X:v_Y=2:1$，選 <C>。<W0> 把比倒轉；<W1> 以為速率相同（混淆了動量與速率）；<W2> 以為速率與質量的平方成反比。',
    r'Equal impulses give equal changes in momentum: $mv_X=2mv_Y$, so $v_X:v_Y=2:1$, so <C>. <W0> inverts the ratio; <W1> assumes equal speeds (confusing momentum with speed); <W2> assumes speed is inversely proportional to the square of the mass.'))

# I15
T15, Fm15 = 10e-3, 2000
J15 = 2 * Fm15 * T15 / math.pi
NUM.append((J15, 12.73))
Q.append(mc('impulse', 2,
    r'一名排球員扣球時，手掌對排球的力 $F$ 隨時間 $t$ 的變化如圖所示。以下哪一項是手掌給予排球的衝量的最佳估算值？',
    r'When a volleyball player spikes a ball, the force $F$ exerted by the palm on the ball varies with time $t$ as shown. Which of the following is the best estimate of the impulse given to the ball by the palm?',
    U(J15, NS, 2), [U(0.5 * Fm15 * T15, NS, 2), U(Fm15 * T15, NS, 2), U(J15 / 1000, NS, 2)],
    r'數方格：每格代表 $1\times10^{-3}\times500=0.5$ N s，曲線下約有 25 格，衝量 $\approx25\times0.5\approx%s$ N s，選 <C>。<W0> 把曲線當作三角形，低估了面積；<W1> 把曲線當作長方形，高估了面積；<W2> 沒有把 kN 轉為 N。' % sf(J15, 2),
    r'Count squares: each square represents $1\times10^{-3}\times500=0.5$ N s and there are about 25 squares under the curve, so impulse $\approx25\times0.5\approx%s$ N s, so <C>. <W0> treats the curve as a triangle, underestimating the area; <W1> treats it as a rectangle, overestimating; <W2> does not convert kN to N.' % sf(J15, 2),
    fig=graph([(halfsine(10, 2.0), 'very thick')], 12, 2.5, 12, 5, (2, 2), (1, 0.5), xlab=r'$t$ / ms', ylab=r'$F$ / kN')))

# I16
m16, u16 = 0.20, 15
J16 = 0.5 * 900 * 10e-3
v16 = J16 / m16 - u16
NUM.append((v16, 7.5))
Q.append(mc('impulse', 3,
    r'一個質量為 0.20 kg 的球以 15 m s$^{-1}$ 水平撞向一幅豎直的牆，然後沿原路反彈。圖中的線圖顯示牆對球的力 $F$ 隨時間 $t$ 的變化。球反彈時的速率是多少？',
    r'A ball of mass 0.20 kg hits a vertical wall horizontally at 15 m s$^{-1}$ and rebounds along its original path. The graph shows how the force $F$ exerted by the wall on the ball varies with time $t$. What is the speed of the ball as it rebounds?',
    U(v16, MS, 2), [U(J16 / m16, MS, 3), U(J16 / m16 + u16, MS, 3), U(2 * J16 / m16 - u16, MS, 2)],
    r'衝量 $=\frac12(900)(10\times10^{-3})=4.5$ N s。取反彈方向為正：$0.20v-0.20(-15)=4.5$，$v=22.5-15=7.5$ m s$^{-1}$，選 <C>。<W0> 以為球撞牆前靜止；<W1> 把撞牆前的速度當作與反彈方向相同；<W2> 漏了 $\frac12$。',
    r'Impulse $=\frac12(900)(10\times10^{-3})=4.5$ N s. Taking the rebound direction as positive: $0.20v-0.20(-15)=4.5$, $v=22.5-15=7.5$ m s$^{-1}$, so <C>. <W0> assumes the ball was initially at rest; <W1> takes the initial velocity in the rebound direction; <W2> omits the $\frac12$.',
    fig=graph([([(0, 0), (5, 900), (10, 0)], 'very thick')], 12, 1000, 12, 10, (2, 2), (2, 200), xlab=r'$t$ / ms')))

# I17
Q.append(mc('impulse', 2,
    r'兩部相同的手機從相同高度跌落在同一塊地板上，其中一部套上了軟膠保護殼（保護殼的質量可略去不計），兩部手機着地後均停下而沒有反彈。與沒有保護殼的手機比較，以下哪些有關有保護殼的手機的陳述是正確的？\\(1) 手機在撞擊期間的動量改變相同。\\(2) 手機所受力的 $F$–$t$ 圖的最大值較小。\\(3) 手機所受力的 $F$–$t$ 圖下的面積較大。',
    r'Two identical mobile phones fall from the same height onto the same floor. One of them is fitted with a soft rubber case (the mass of the case is negligible). Both phones stop without bouncing. Compared with the phone without a case, which of the following statements about the phone with the case are correct?\\(1) The change in momentum of the phone during the impact is the same.\\(2) The maximum value of the $F$–$t$ graph of the force on the phone is smaller.\\(3) The area under the $F$–$t$ graph of the force on the phone is larger.',
    st('12'), [st('1'), st('13'), st('23')],
    r'兩部手機着地速率相同而最後都停下，動量改變相同，(1) 對；衝量（$F$–$t$ 圖面積）等於動量改變，所以面積相同，(3) 錯。軟膠保護殼延長撞擊時間，面積相同而時間較長，所以力的最大值較小，(2) 對。選 <C>。',
    r'Both phones hit the floor at the same speed and stop, so their changes in momentum are the same: (1) correct. The impulse (area under the $F$–$t$ graph) equals the change in momentum, so the areas are the same: (3) wrong. The soft case lengthens the impact time; for the same area over a longer time the peak force is smaller, so (2) is correct. So <C>.'))

# I18
m18, u18, F18, t18 = 0.50, 0.40, 0.30, 2.0
v18 = (m18 * u18 + F18 * t18) / m18
NUM.append((v18, 1.6))
Q.append(mc('impulse', 2,
    r'一架質量為 0.50 kg 的小車以 0.40 m s$^{-1}$ 在光滑水平路軌上運動。一個 0.30 N 的恆力沿小車運動的方向作用於小車，歷時 2.0 s。小車最後的速率是多少？',
    r'A trolley of mass 0.50 kg moves at 0.40 m s$^{-1}$ on a smooth horizontal track. A constant force of 0.30 N acts on the trolley in its direction of motion for 2.0 s. What is the final speed of the trolley?',
    U(v18, MS, 2), [U(F18 * t18 / m18, MS, 2), U(u18 + F18 * t18, MS, 2), U(m18 * u18 + F18 * t18, MS, 2)],
    r'$mv=mu+Ft$：$0.50v=0.50(0.40)+0.30(2.0)=0.80$，$v=1.6$ m s$^{-1}$，選 <C>。<W0> 漏了起初的動量；<W1> 把衝量直接加在速率上，沒有除以質量；<W2> 給出的是末動量（單位不對）。',
    r'$mv=mu+Ft$: $0.50v=0.50(0.40)+0.30(2.0)=0.80$, $v=1.6$ m s$^{-1}$, so <C>. <W0> leaves out the initial momentum; <W1> adds the impulse directly to the speed without dividing by the mass; <W2> is the final momentum (wrong unit).'))

# I19
m19, h1, h2 = 0.040, 2.20, 1.40
v1, v2 = math.sqrt(2 * g * h1), math.sqrt(2 * g * h2)
J19 = m19 * (v1 + v2)
NUM.append((J19, 0.040 * (6.5699 + 5.2410)))
Q.append(mc('impulse', 2,
    r'一個質量為 0.040 kg 的實心橡膠球從 2.20 m 高的露台邊由靜止落下，撞到下面的地面後反彈至 1.40 m 高。地面給予球的衝量的量值是多少？（空氣阻力及撞擊期間球的重量均可略去不計。）' + GZ,
    r'A solid rubber ball of mass 0.040 kg is released from rest from the edge of a balcony 2.20 m above the ground. It hits the ground below and rebounds to a height of 1.40 m. What is the magnitude of the impulse on the ball from the ground? (Air resistance and the weight of the ball during the impact can be neglected.) ' + GE,
    U(J19, NS), [U(m19 * (v1 - v2), NS), U(m19 * v1, NS), U(m19 * v2, NS)],
    r'撞地速率 $=\sqrt{2(9.81)(2.20)}=%s$ m s$^{-1}$；反彈速率 $=\sqrt{2(9.81)(1.40)}=%s$ m s$^{-1}$。取向上為正：$\Delta p=0.040[%s-(-%s)]=%s$ N s，選 <C>。<W0> 把兩個速率相減；<W1> 只計撞地前的動量；<W2> 只計反彈後的動量。' % (sf(v1), sf(v2), sf(v2), sf(v1), sf(J19)),
    r'Speed on impact $=\sqrt{2(9.81)(2.20)}=%s$ m s$^{-1}$; rebound speed $=\sqrt{2(9.81)(1.40)}=%s$ m s$^{-1}$. Taking upwards as positive: $\Delta p=0.040[%s-(-%s)]=%s$ N s, so <C>. <W0> subtracts the two speeds; <W1> uses only the momentum before impact; <W2> uses only the momentum after the rebound.' % (sf(v1), sf(v2), sf(v2), sf(v1), sf(J19))))

# I20
NUM.append((0.5 * (4 + 8) * 2, 12.0))
Q.append(mc('impulse', 2,
    r'圖中的線圖顯示作用於一件物體的力 $F$ 隨時間 $t$ 的變化。由 $t=2.0$ s 至 $t=4.0$ s，物體所受的衝量是多少？',
    r'The graph shows how the force $F$ acting on an object varies with time $t$. What is the impulse on the object from $t=2.0$ s to $t=4.0$ s?',
    U(12, NS, 2), [U(8, NS, 2), U(16, NS, 2), U(24, NS, 2)],
    r'$t=2.0$ s 時 $F=4.0$ N，$t=4.0$ s 時 $F=8.0$ N。所求面積是梯形：$\frac12(4.0+8.0)(2.0)=12$ N s，選 <C>。<W0> 只用了 $t=2.0$ s 時的力；<W1> 只用了 $t=4.0$ s 時的力；<W2> 用了最大的力 12 N。',
    r'At $t=2.0$ s, $F=4.0$ N; at $t=4.0$ s, $F=8.0$ N. The required area is a trapezium: $\frac12(4.0+8.0)(2.0)=12$ N s, so <C>. <W0> uses only the force at $t=2.0$ s; <W1> uses only the force at $t=4.0$ s; <W2> uses the maximum force 12 N.',
    fig=graph([([(0, 0), (6, 12)], 'very thick')], 7, 14, 7, 7, (1, 1), (1, 2))))

# I21
Q.append(mc('impulse', 1,
    r'一個球向東運動，撞向一幅牆後以相同的速率向西反彈。牆給予球的衝量的方向是怎樣的？',
    r'A ball moving due east hits a wall and rebounds due west at the same speed. What is the direction of the impulse on the ball from the wall?',
    ('向西', 'due west'),
    [('向東', 'due east'), ('沒有方向，因為衝量是純量', 'It has no direction because impulse is a scalar.'),
     ('衝量是零，因為球的速率不變', 'The impulse is zero because the speed of the ball is unchanged.')],
    r'衝量 $=\Delta p=p_{\text{末}}-p_{\text{初}}$。末動量向西、初動量向東，$\Delta p$ 向西（量值 $2mv$），選 <C>。<W0> 弄錯方向；衝量是向量（<W1> 錯）；速率不變但速度方向改變，動量改變不是零（<W2> 錯）。',
    r'Impulse $=\Delta p=p_{\text{final}}-p_{\text{initial}}$. The final momentum is westward and the initial one eastward, so $\Delta p$ is westward (magnitude $2mv$), so <C>. <W0> has the wrong direction; impulse is a vector (<W1> wrong); the speed is unchanged but the velocity reverses, so the change in momentum is not zero (<W2> wrong).'))

# I22
Q.append(mc('impulse', 1,
    r'一個恆定的合力作用於一件原本靜止的物體，歷時 $t$ 後物體的動量為 $p$。若合力加倍而作用時間減半，物體最後的動量是多少？',
    r'A constant net force acts on an object initially at rest. After a time $t$ the momentum of the object is $p$. If the net force is doubled and the time for which it acts is halved, what is the final momentum of the object?',
    r'$p$', [r'$2p$', r'$4p$', r'$\frac12p$'],
    r'$p=Ft$。新的衝量 $=(2F)(\frac12t)=Ft$，最後動量仍是 $p$，選 <C>。<W0> 只考慮力加倍；<W1> 把力和時間都當作加倍；<W2> 只考慮時間減半。',
    r'$p=Ft$. The new impulse $=(2F)(\frac12t)=Ft$, so the final momentum is still $p$, so <C>. <W0> considers only the doubled force; <W1> treats both as doubled; <W2> considers only the halved time.'))

# I23
m23, Fm23, T23 = 50, 2500, 0.40
Jg = 0.5 * Fm23 * T23
Jw = m23 * g * T23
v23 = (Jg - Jw) / m23
NUM.append((v23, (500 - 196.2) / 50))
Q.append(mc('impulse', 3,
    r'一名質量為 50 kg 的學生從矮牆跳下，豎直着地後停下。圖中的線圖顯示着地期間地面對學生的向上的力 $F$ 隨時間 $t$ 的變化。學生剛觸地時的速率是多少？' + GZ,
    r'A student of mass 50 kg jumps down from a low wall, lands vertically and comes to rest. The graph shows how the upward force $F$ exerted by the ground on the student varies with time $t$ during the landing. What is the speed of the student just as he touches the ground? ' + GE,
    U(v23, MS, 2), [U(Jg / m23, MS, 2), U((Jg + Jw) / m23, MS, 2), U(2 * Jg / m23, MS, 2)],
    r'地面的衝量 $=\frac12(2500)(0.40)=500$ N s（向上）；重量的衝量 $=50(9.81)(0.40)=%s$ N s（向下）。合衝量 $=500-%s=%s$ N s $=mu$，$u=%s$ m s$^{-1}$，選 <C>。<W0> 漏了重量；<W1> 把重量的衝量加上去；<W2> 漏了 $\frac12$ 又漏了重量。' % (sf(Jw), sf(Jw), sf(Jg - Jw), sf(v23, 2)),
    r'Impulse from the ground $=\frac12(2500)(0.40)=500$ N s (upwards); impulse of the weight $=50(9.81)(0.40)=%s$ N s (downwards). Net impulse $=500-%s=%s$ N s $=mu$, so $u=%s$ m s$^{-1}$, so <C>. <W0> ignores the weight; <W1> adds the impulse of the weight; <W2> omits the $\frac12$ and the weight.' % (sf(Jw), sf(Jw), sf(Jg - Jw), sf(v23, 2)),
    fig=graph([([(0, 0), (0.2, 2500), (0.4, 0)], 'very thick')], 0.5, 3000, 10, 6, (2, 0.1), (1, 500))))

# I24
NUM.append(((6 * 2 + 0.5 * 6 * 2) / 3.0, 6.0))
Q.append(mc('impulse', 2,
    r'一個質量為 3.0 kg 的木箱原本靜止於光滑水平面上。一個水平力作用於木箱，力 $F$ 隨時間 $t$ 的變化如圖所示。木箱在 $t=4.0$ s 時的速率是多少？',
    r'A box of mass 3.0 kg is initially at rest on a smooth horizontal surface. A horizontal force acts on the box and the force $F$ varies with time $t$ as shown. What is the speed of the box at $t=4.0$ s?',
    U(6, MS, 2), [U(4, MS, 2), U(8, MS, 2), U(2, MS, 2)],
    r'面積 $=6.0(2.0)+\frac12(6.0)(2.0)=18$ N s；$v=\dfrac{18}{3.0}=6.0$ m s$^{-1}$，選 <C>。<W0> 只計首 2 s；<W1> 把整段當作 6.0 N 的長方形；<W2> 把力除以質量（那是加速度）。',
    r'Area $=6.0(2.0)+\frac12(6.0)(2.0)=18$ N s; $v=\dfrac{18}{3.0}=6.0$ m s$^{-1}$, so <C>. <W0> counts only the first 2 s; <W1> treats the whole graph as a 6.0 N rectangle; <W2> divides force by mass (that is the acceleration).',
    fig=graph([([(0, 0), (0, 6), (2, 6), (4, 0)], 'very thick')], 5, 8, 10, 8, (2, 1), (2, 2))))

# I25
Q.append(mc('impulse', 1,
    r'一名工人以恆力推一部手推車。圖中的線圖顯示推力 $F$ 隨時間 $t$ 的變化。推力在首 5.0 s 給予手推車的衝量是多少？',
    r'A worker pushes a cart with a constant force. The graph shows how the push $F$ varies with time $t$. What impulse does the push give to the cart in the first 5.0 s?',
    U(100, NS, 2), [U(4, NS, 2), U(25, NS, 2), U(50, NS, 2)],
    r'衝量 $=$ 長方形面積 $=20\times5.0=100$ N s，選 <C>。<W0> 把力除以時間；<W1> 把力和時間相加；<W2> 誤把長方形當作三角形，多乘了 $\frac12$。',
    r'Impulse $=$ area of the rectangle $=20\times5.0=100$ N s, so <C>. <W0> divides force by time; <W1> adds force and time; <W2> treats the rectangle as a triangle and multiplies by $\frac12$.',
    fig=graph([([(0, 20), (6, 20)], 'very thick')], 6, 25, 6, 5, (1, 1), (1, 5))))

# I26
m26, u26, J26 = 0.16, 25, 9.0
v26 = J26 / m26 - u26
NUM.append((v26, 31.25))
Q.append(mc('impulse', 2,
    r'一個質量為 0.16 kg 的板球以 25 m s$^{-1}$ 水平飛向球員。球員的板球棒給予球 9.0 N s 的衝量，方向與球原來的運動方向相反。球被擊回時的速率是多少？',
    r'A cricket ball of mass 0.16 kg flies horizontally towards a batsman at 25 m s$^{-1}$. The bat gives the ball an impulse of 9.0 N s opposite to the original direction of motion of the ball. What is the speed of the ball as it is hit back?',
    U(v26, MS, 2), [U(J26 / m26, MS, 2), U(J26 / m26 + u26, MS, 2), U(u26, MS, 2)],
    r'取擊回方向為正：$0.16v-0.16(-25)=9.0$，$v=56.25-25=%s$ m s$^{-1}$，選 <C>。<W0> 以為球原本靜止；<W1> 把原來的速度當作與擊回方向相同；<W2> 以為球以原速率反彈。' % sf(v26, 2),
    r'Taking the direction in which the ball is hit back as positive: $0.16v-0.16(-25)=9.0$, $v=56.25-25=%s$ m s$^{-1}$, so <C>. <W0> assumes the ball was initially at rest; <W1> takes the initial velocity in the hit-back direction; <W2> assumes the ball rebounds at its original speed.' % sf(v26, 2)))

# I27
m27 = 0.80
J27 = m27 * (2.0 - 0.5)
NUM.append((J27, 1.2))
Q.append(mc('impulse', 2,
    r'一架質量為 0.80 kg 的小車沿直線運動，其速度–時間線圖如圖所示。由 $t=0$ 至 $t=3.0$ s，小車所受的合力給予小車的衝量是多少？',
    r'A trolley of mass 0.80 kg moves along a straight line. Its velocity–time graph is shown. What is the impulse given to the trolley by the net force on it from $t=0$ to $t=3.0$ s?',
    U(J27, NS, 2), [U(m27 * 2.0, NS, 2), U(m27 * 1.5 / 3.0, NS, 2), U(J27 * 3, NS, 2)],
    r'衝量 $=\Delta p=0.80(2.0-0.50)=1.2$ N s，選 <C>。<W0> 只用了末速度；<W1> 是合力（$\Delta p/\Delta t$），不是衝量；<W2> 多乘了時間。',
    r'Impulse $=\Delta p=0.80(2.0-0.50)=1.2$ N s, so <C>. <W0> uses only the final velocity; <W1> is the net force ($\Delta p/\Delta t$), not the impulse; <W2> multiplies by the time as well.',
    fig=graph([([(0, 0.5), (3, 2.0), (4, 2.0)], 'very thick')], 4, 2.5, 8, 5, (2, 1), (1, 0.5), ylab=r'$v$ / m s$^{-1}$')))

# I28
m28, T28 = 0.20, 1.6
J28 = m28 * g * T28
NUM.append((J28, 2 * m28 * (g * T28 / 2)))
Q.append(mc('impulse', 3,
    r'一個質量為 0.20 kg 的球被豎直向上拋出，1.6 s 後在拋出點被接住。在球離手至被接住期間，重力給予球的衝量是多少？（空氣阻力可略去不計。）' + GZ,
    r'A ball of mass 0.20 kg is thrown vertically upwards and is caught at the point of release 1.6 s later. What is the impulse given to the ball by gravity from the moment it leaves the hand until it is caught? (Air resistance can be neglected.) ' + GE,
    (U(J28, NS) + '，向下', U(J28, NS) + ', downwards'),
    [('0', '0'), (U(J28 / 2, NS) + '，向下', U(J28 / 2, NS) + ', downwards'), (U(m28 * g, NS) + '，向下', U(m28 * g, NS) + ', downwards')],
    r'重力恆定：衝量 $=mgt=0.20(9.81)(1.6)=%s$ N s，向下，選 <C>。驗證：拋出速率 $=9.81\times0.80=%s$ m s$^{-1}$，被接住時速度大小相同而方向向下，$\Delta p=2mu=%s$ N s 向下。<W0> 只看速率相同；<W1> 只計上升的 0.80 s；<W2> 給出的是重量，漏乘時間。' % (sf(J28), sf(g * 0.8), sf(J28)),
    r'Gravity is constant: impulse $=mgt=0.20(9.81)(1.6)=%s$ N s, downwards, so <C>. Check: launch speed $=9.81\times0.80=%s$ m s$^{-1}$; the ball is caught moving downwards at the same speed, so $\Delta p=2mu=%s$ N s downwards. <W0> looks only at the equal speeds; <W1> counts only the 0.80 s of rising; <W2> gives the weight without multiplying by time.' % (sf(J28), sf(g * 0.8), sf(J28))))

# I29
NUM.append((10 * 0.2 + 5 * 0.4, 4.0))
Q.append(mc('impulse', 1,
    r'圖中的線圖顯示作用於一件物體的力 $F$ 隨時間 $t$ 的變化。物體在 $t=0$ 至 $t=0.60$ s 期間所受的衝量是多少？',
    r'The graph shows how the force $F$ acting on an object varies with time $t$. What is the impulse on the object from $t=0$ to $t=0.60$ s?',
    U(4.0, NS, 2), [U(3.0, NS, 2), U(6.0, NS, 2), U(9.0, NS, 2)],
    r'兩個長方形面積之和：$10(0.20)+5.0(0.40)=2.0+2.0=4.0$ N s，選 <C>。<W0> 把第二段的時間當作 0.20 s；<W1> 用 10 N 乘整段 0.60 s；<W2> 把兩個力相加再乘 0.60 s。',
    r'Sum of the two rectangles: $10(0.20)+5.0(0.40)=2.0+2.0=4.0$ N s, so <C>. <W0> takes the second interval as 0.20 s; <W1> multiplies 10 N by the whole 0.60 s; <W2> adds the two forces and multiplies by 0.60 s.',
    fig=graph([([(0, 0), (0, 10), (0.2, 10), (0.2, 5), (0.6, 5), (0.6, 0)], 'very thick')], 0.8, 12, 8, 12, (2, 0.2), (2, 2), u=0.4)))

# I30
Q.append(mc('impulse', 2,
    r'一名學生讓一架小車撞向固定在路軌末端的力感應器，小車撞擊後反彈。數據記錄器顯示撞擊期間力 $F$ 隨時間 $t$ 的線圖。以下哪些陳述是正確的？\\(1) 線下的面積等於小車動量改變的量值。\\(2) 若在感應器前加上較軟的彈簧，而小車撞擊前及反彈後的速度不變，線圖的最大值會較小，但線下的面積相同。\\(3) 線圖的最大值等於線下的面積除以撞擊時間。',
    r'A student lets a trolley run into a force sensor fixed at the end of a track, and the trolley rebounds. The data logger shows a graph of the force $F$ against time $t$ during the collision. Which of the following statements are correct?\\(1) The area under the graph equals the magnitude of the change in momentum of the trolley.\\(2) If a softer spring is fitted in front of the sensor and the velocities of the trolley before and after the collision are unchanged, the maximum value of the graph is smaller but the area under it is the same.\\(3) The maximum value of the graph equals the area under it divided by the collision time.',
    st('12'), [st('13'), st('23'), st('123')],
    r'(1) 對：面積 $=$ 衝量 $=|\Delta p|$。(2) 對：$\Delta p$ 不變，面積不變；較軟的彈簧延長撞擊時間，最大力較小。(3) 錯：面積除以撞擊時間是平均力，不是最大力。選 <C>。',
    r'(1) Correct: area $=$ impulse $=|\Delta p|$. (2) Correct: $\Delta p$ is unchanged so the area is unchanged; the softer spring lengthens the collision so the peak force is smaller. (3) Wrong: area divided by collision time is the average force, not the maximum force. So <C>.'))

# I31
m31, u31 = 2.0, 4.0
J31 = 8 * 1 - 12 * 2
v31 = (m31 * u31 + J31) / m31
NUM.append((v31, -4.0))
Q.append(mc('impulse', 3,
    r'一件質量為 2.0 kg 的物體以 $+4.0$ m s$^{-1}$ 在光滑水平面上運動。由 $t=0$ 開始，一個水平力作用於物體，力 $F$ 隨時間 $t$ 的變化如圖所示（正值表示力沿正方向）。物體在 $t=3.0$ s 時的速度是多少？',
    r'An object of mass 2.0 kg moves at $+4.0$ m s$^{-1}$ on a smooth horizontal surface. From $t=0$, a horizontal force acts on the object. The force $F$ varies with time $t$ as shown (a positive value means the force is in the positive direction). What is the velocity of the object at $t=3.0$ s?',
    r'$-4.0$ m s$^{-1}$', [r'$+4.0$ m s$^{-1}$', r'$-8.0$ m s$^{-1}$', r'$+20$ m s$^{-1}$'],
    r'總衝量 $=8(1.0)-12(2.0)=-16$ N s；$2.0v=2.0(4.0)-16$，$v=-4.0$ m s$^{-1}$，選 <C>。<W0> 弄錯正負號；<W1> 漏了起初的動量；<W2> 把兩塊面積的量值相加。',
    r'Total impulse $=8(1.0)-12(2.0)=-16$ N s; $2.0v=2.0(4.0)-16$, $v=-4.0$ m s$^{-1}$, so <C>. <W0> gets the sign wrong; <W1> leaves out the initial momentum; <W2> adds the magnitudes of the two areas.',
    fig=graph([([(0, 0), (0, 8), (1, 8), (1, -12), (3, -12), (3, 0)], 'very thick')], 4, 8, 8, 4, (2, 1), (2, 4), nneg=6)))

# I32
Q.append(mc('impulse', 3,
    r'兩個質量相同的球 X 和 Y 以相同的速率 $u$ 垂直撞向一幅牆。X 是黏土球，撞牆後黏在牆上；Y 是橡膠球，撞牆後以 $\frac12u$ 沿原路反彈。牆給予 X 與 Y 的衝量的量值之比是多少？',
    r'Two balls X and Y of the same mass hit a wall perpendicularly at the same speed $u$. X is a clay ball that sticks to the wall; Y is a rubber ball that rebounds along its original path at $\frac12u$. What is the ratio of the magnitude of the impulse on X from the wall to that on Y?',
    '2 : 3', ['2 : 1', '1 : 2', '3 : 2'],
    r'X：$|\Delta p|=mu$。Y：$|\Delta p|=m(\frac12u)-m(-u)=\frac32mu$。比 $=1:\frac32=2:3$，選 <C>。<W0> 把 Y 的動量改變算成 $\frac12mu$（沒有考慮方向）；<W1> 把 Y 當作完全反彈 $2mu$；<W2> 把比倒轉。',
    r'X: $|\Delta p|=mu$. Y: $|\Delta p|=m(\frac12u)-m(-u)=\frac32mu$. Ratio $=1:\frac32=2:3$, so <C>. <W0> takes the change for Y as $\frac12mu$ (ignoring direction); <W1> treats Y as rebounding at $u$ ($2mu$); <W2> inverts the ratio.'))

# I33
m33, K33 = 4.0, 50
J33 = math.sqrt(2 * m33 * K33)
NUM.append((J33, 4.0 * 5.0))
Q.append(mc('impulse', 3,
    r'一件質量為 4.0 kg 的物體的動能為 50 J。要令它停下，需要給予它多大的衝量？',
    r'An object of mass 4.0 kg has a kinetic energy of 50 J. What impulse must be given to it to bring it to rest?',
    U(J33, NS, 2), [U(math.sqrt(m33 * K33), NS, 2), U(m33 * K33, NS, 2), U(math.sqrt(2 * K33 / m33), NS, 2)],
    r'$\frac12(4.0)v^2=50$，$v=5.0$ m s$^{-1}$；衝量 $=mv=4.0\times5.0=20$ N s（即 $\sqrt{2mK}$），選 <C>。<W0> 漏了 2，算成 $\sqrt{mK}$；<W1> 把質量乘動能；<W2> 給出的是速率。',
    r'$\frac12(4.0)v^2=50$, $v=5.0$ m s$^{-1}$; impulse $=mv=4.0\times5.0=20$ N s (i.e. $\sqrt{2mK}$), so <C>. <W0> omits the 2, giving $\sqrt{mK}$; <W1> multiplies mass by kinetic energy; <W2> gives the speed.'))

# ======================================================================
# force MC（17）
# ======================================================================
# F1
m, u, t = 0.60, 8.0, 0.12
NUM.append((m * u / t, 40.0))
Q.append(mc('force', 1,
    r'一名學生接住一個以 8.0 m s$^{-1}$ 飛來、質量為 0.60 kg 的籃球，籃球在 0.12 s 內停下。學生的手對籃球的平均力是多少？',
    r'A student catches a basketball of mass 0.60 kg moving at 8.0 m s$^{-1}$. The ball stops within 0.12 s. What is the average force exerted by the student’s hands on the ball?',
    U(m * u / t, 'N', 2), [U(m * u * t, 'N', 2), U(m * u, 'N', 2), U(m * u / t / 2, 'N', 2)],
    r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{0.60\times8.0}{0.12}=40$ N，選 <C>。<W0> 把動量改變乘時間；<W1> 給出動量改變，沒有除以時間；<W2> 多除了 2。',
    r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{0.60\times8.0}{0.12}=40$ N, so <C>. <W0> multiplies the change in momentum by the time; <W1> gives the change in momentum without dividing by time; <W2> divides by 2 again.'))

# F2
Q.append(mc('force', 1,
    r'撞車時，汽車的安全氣囊能減少司機所受的平均撞擊力。以下哪一項最能解釋原因？',
    r'In a car crash, the airbag reduces the average impact force on the driver. Which of the following best explains why?',
    ('安全氣囊延長了司機停下所需的時間，令司機動量的變化率減少。', 'The airbag lengthens the time taken for the driver to stop, so the rate of change of the driver’s momentum is reduced.'),
    [('安全氣囊減少了司機的動量改變。', 'The airbag reduces the change in momentum of the driver.'),
     ('安全氣囊減少了司機所受的衝量。', 'The airbag reduces the impulse on the driver.'),
     ('安全氣囊令司機停下前的速率增加。', 'The airbag increases the speed of the driver before he stops.')],
    r'司機由相同速率減至零，動量改變（即衝量）不變；氣囊延長停下時間 $\Delta t$，$F=\dfrac{\Delta p}{\Delta t}$ 較小，選 <C>。<W0> 和 <W1> 錯，因為 $\Delta p$ 及衝量不變；<W2> 與事實不符。',
    r'The driver goes from the same speed to rest, so the change in momentum (the impulse) is unchanged; the airbag lengthens the stopping time $\Delta t$, so $F=\dfrac{\Delta p}{\Delta t}$ is smaller, so <C>. <W0> and <W1> are wrong because $\Delta p$ and the impulse are unchanged; <W2> is not true.'))

# F3
Q.append(mc('force', 1,
    r'一個鋼鎚和一個橡膠鎚的質量相同。兩者以相同的速率敲擊一口釘，並在敲擊後停下。為何鋼鎚對釘的作用力較大？',
    r'A steel hammer and a rubber mallet have the same mass. Each strikes a nail at the same speed and stops after the impact. Why is the force exerted on the nail by the steel hammer larger?',
    ('鋼鎚與釘的接觸時間較短。', 'The contact time between the steel hammer and the nail is shorter.'),
    [('鋼鎚的動量改變較大。', 'The change in momentum of the steel hammer is larger.'),
     ('鋼鎚給予釘的衝量較大。', 'The impulse given to the nail by the steel hammer is larger.'),
     ('鋼鎚撞擊前的動量較大。', 'The momentum of the steel hammer before the impact is larger.')],
    r'兩鎚質量及速率相同，撞擊前動量相同，停下時動量改變也相同（<W0>、<W1>、<W2> 錯）。鋼鎚較硬、幾乎不變形，接觸時間短，$F=\dfrac{\Delta p}{\Delta t}$ 較大，選 <C>。',
    r'Both have the same mass and speed, so the same momentum before impact and the same change in momentum when they stop (<W0>, <W1>, <W2> wrong). The steel hammer is hard and hardly deforms, so the contact time is short and $F=\dfrac{\Delta p}{\Delta t}$ is larger, so <C>.'))

# F4
rate, v = 0.80, 15
NUM.append((rate * v, 12.0))
Q.append(mc('force', 2,
    r'一條水喉把水平的水柱射向一幅豎直的牆。每秒有 0.80 kg 的水以 15 m s$^{-1}$ 撞向牆，水撞牆後沿牆面流下（水平方向的速度變為零）。水對牆的平均水平力是多少？',
    r'A hose directs a horizontal jet of water at a vertical wall. Each second, 0.80 kg of water hits the wall at 15 m s$^{-1}$. After hitting the wall the water runs down the wall (its horizontal velocity becomes zero). What is the average horizontal force exerted by the water on the wall?',
    U(rate * v, 'N', 2), [U(rate * v / 2, 'N', 2), U(rate / v, 'N', 2), U(rate * v ** 2, 'N', 2)],
    r'每秒的動量改變 $=\dfrac{\Delta m}{\Delta t}v=0.80\times15=12$ kg m s$^{-2}$，所以 $F=12$ N，選 <C>。<W0> 多除了 2；<W1> 把質量率除以速率；<W2> 用了 $mv^2$。',
    r'Change in momentum per second $=\dfrac{\Delta m}{\Delta t}v=0.80\times15=12$ kg m s$^{-2}$, so $F=12$ N, so <C>. <W0> divides by 2 again; <W1> divides the mass rate by the speed; <W2> uses $mv^2$.'))

# F5
M5, v5 = 1500, 12
r5 = M5 * g / v5
NUM.append((r5, 1226.25))
Q.append(mc('force', 3,
    r'一架質量為 1500 kg 的直升機在空中靜止懸停。旋翼把原本靜止的空氣以 12 m s$^{-1}$ 豎直向下推。每秒被旋翼向下推的空氣質量是多少？' + GZ,
    r'A helicopter of mass 1500 kg hovers at rest in the air. Its rotor pushes air, initially at rest, vertically downwards at 12 m s$^{-1}$. What mass of air is pushed down by the rotor per second? ' + GE,
    US(r5, r'kg s$^{-1}$'), [US(M5 / v5, r'kg s$^{-1}$'), US(M5 * g, r'kg s$^{-1}$'), US(M5 * g * v5, r'kg s$^{-1}$')],
    r'懸停時，空氣對直升機的向上力 $=$ 重量 $=1500(9.81)=%s$ N。由牛頓第三定律，旋翼對空氣的向下力同樣大小 $=\dfrac{\Delta m}{\Delta t}v$，所以 $\dfrac{\Delta m}{\Delta t}=\dfrac{%s}{12}=%s$ kg s$^{-1}$，選 <C>。<W0> 漏了 $g$；<W1> 沒有除以速率；<W2> 把重量乘速率。' % (sci(M5 * g), sci(M5 * g), sci(r5)),
    r'When hovering, the upward force from the air on the helicopter $=$ weight $=1500(9.81)=%s$ N. By Newton’s third law the downward force of the rotor on the air has the same size $=\dfrac{\Delta m}{\Delta t}v$, so $\dfrac{\Delta m}{\Delta t}=\dfrac{%s}{12}=%s$ kg s$^{-1}$, so <C>. <W0> leaves out $g$; <W1> does not divide by the speed; <W2> multiplies the weight by the speed.' % (sci(M5 * g), sci(M5 * g), sci(r5))))

# F6
m6, u6, v6, t6 = 0.024, 20, 14, 0.030
F6 = m6 * (u6 + v6) / t6
NUM.append((F6, 27.2))
Q.append(mc('force', 2,
    r'一個質量為 0.024 kg 的壁球以 20 m s$^{-1}$ 垂直撞向牆，然後以 14 m s$^{-1}$ 沿原路反彈。球與牆的接觸時間為 0.030 s。牆對球的平均力是多少？',
    r'A squash ball of mass 0.024 kg hits a wall perpendicularly at 20 m s$^{-1}$ and rebounds along its original path at 14 m s$^{-1}$. The contact time between the ball and the wall is 0.030 s. What is the average force exerted by the wall on the ball?',
    U(F6, 'N', 2), [U(m6 * (u6 - v6) / t6, 'N', 2), U(m6 * u6 / t6, 'N', 2), U(m6 * (u6 + v6), 'N', 2)],
    r'取反彈方向為正：$\Delta p=0.024[14-(-20)]=0.816$ kg m s$^{-1}$；$F=\dfrac{0.816}{0.030}=%s$ N，選 <C>。<W0> 反彈速度沒有加負號；<W1> 以為球撞牆後停下；<W2> 沒有除以時間。' % sf(F6, 2),
    r'Taking the rebound direction as positive: $\Delta p=0.024[14-(-20)]=0.816$ kg m s$^{-1}$; $F=\dfrac{0.816}{0.030}=%s$ N, so <C>. <W0> ignores the change of direction; <W1> assumes the ball stops at the wall; <W2> does not divide by the time.' % sf(F6, 2)))

# F7
Q.append(mc('force', 1,
    r'一部手機從相同高度跌在地上並停下。沒有手機殼時，撞擊時間為 1.5 ms；套上軟膠手機殼後，撞擊時間為 6.0 ms。套上手機殼後，手機所受的平均撞擊力是沒有手機殼時的多少倍？',
    r'A mobile phone is dropped from the same height onto the floor and stops. Without a case the impact time is 1.5 ms; with a soft rubber case the impact time is 6.0 ms. With the case, the average impact force on the phone is how many times that without the case?',
    r'$\frac14$', [r'4', r'$\frac1{16}$', r'$\frac12$'],
    r'撞地速率相同而最後停下，$\Delta p$ 相同，$F\propto\dfrac1{\Delta t}$：$\dfrac{1.5}{6.0}=\frac14$，選 <C>。<W0> 把比倒轉；<W1> 以為 $F\propto\dfrac1{(\Delta t)^2}$；<W2> 以為 $F\propto\dfrac1{\sqrt{\Delta t}}$。',
    r'The phone hits at the same speed and stops, so $\Delta p$ is the same and $F\propto\dfrac1{\Delta t}$: $\dfrac{1.5}{6.0}=\frac14$, so <C>. <W0> inverts the ratio; <W1> assumes $F\propto\dfrac1{(\Delta t)^2}$; <W2> assumes $F\propto\dfrac1{\sqrt{\Delta t}}$.'))

# F8
Q.append(mc('force', 2,
    r'公路出口前的分岔位置常放置一排盛滿水的膠桶。若一輛汽車失控撞向膠桶並停下，與撞向混凝土牆並停下（撞擊速率相同）比較，以下哪些陳述是正確的？\\(1) 膠桶破裂和變形，延長了汽車停下所需的時間。\\(2) 汽車所受的衝量較小。\\(3) 汽車的平均減速度較小。',
    r'A row of water-filled plastic drums is often placed at the split in front of a highway exit. If a car out of control crashes into the drums and stops, compared with crashing into a concrete wall and stopping (at the same impact speed), which of the following statements are correct?\\(1) The drums break and deform, lengthening the time taken for the car to stop.\\(2) The impulse on the car is smaller.\\(3) The average deceleration of the car is smaller.',
    st('13'), [st('12'), st('23'), st('123')],
    r'(1) 對。(2) 錯：汽車由相同速率減至零，$\Delta p$ 相同，衝量相同。(3) 對：$\Delta v$ 相同而時間較長，平均減速度 $=\dfrac{\Delta v}{\Delta t}$ 較小，平均力也較小。選 <C>。',
    r'(1) Correct. (2) Wrong: the car goes from the same speed to rest, so $\Delta p$ and the impulse are the same. (3) Correct: the same $\Delta v$ over a longer time gives a smaller average deceleration $\dfrac{\Delta v}{\Delta t}$, and so a smaller average force. So <C>.'))

# F9
m9, u9, t9 = 0.70, 12, 4.0e-3
F9 = m9 * u9 / t9
NUM.append((F9, 2100.0))
Q.append(mc('force', 2,
    r'一名空手道選手劈木板時，手掌（有效質量 0.70 kg）以 12 m s$^{-1}$ 擊中木板，並在 4.0 ms 內停下。木板對手掌的平均力是多少？',
    r'When a karate expert breaks a wooden board, his hand (effective mass 0.70 kg) hits the board at 12 m s$^{-1}$ and stops within 4.0 ms. What is the average force exerted by the board on the hand?',
    US(F9, 'N', 2), [U(m9 * u9 / 4.0, 'N', 2), U(m9 * u9, 'N', 2), US(F9 / 2, 'N', 2)],
    r'$F=\dfrac{0.70\times12}{4.0\times10^{-3}}=2.1\times10^{3}$ N，選 <C>。<W0> 沒有把 ms 轉為 s；<W1> 給出動量改變；<W2> 多除了 2。',
    r'$F=\dfrac{0.70\times12}{4.0\times10^{-3}}=2.1\times10^{3}$ N, so <C>. <W0> does not convert ms to s; <W1> gives the change in momentum; <W2> divides by 2 again.'))

# F10
r10, v10 = 30, 2.0
NUM.append((r10 * v10, 60.0))
Q.append(mc('force', 2,
    r'在採石場，沙由漏斗豎直落在一條以 2.0 m s$^{-1}$ 勻速水平移動的輸送帶上，每秒有 30 kg 的沙落在帶上。沙落下時沒有水平速度，很快便與輸送帶一同移動。要保持輸送帶的速率不變，摩擦以外需要多大的額外水平力？',
    r'In a quarry, sand falls vertically from a hopper onto a conveyor belt moving horizontally at a constant 2.0 m s$^{-1}$. 30 kg of sand lands on the belt each second. The sand has no horizontal velocity when it lands and soon moves with the belt. What extra horizontal force, apart from that needed to overcome friction, is required to keep the speed of the belt constant?',
    U(r10 * v10, 'N', 2), [U(r10, 'N', 2), U(r10 / v10, 'N', 2), U(2 * r10 * v10, 'N', 2)],
    r'每秒有 30 kg 的沙的水平速度由 0 增至 2.0 m s$^{-1}$，水平動量的變化率 $=30\times2.0=60$ kg m s$^{-2}$，所以需要 60 N，選 <C>。<W0> 漏乘速率；<W1> 把質量率除以速率；<W2> 用了 $\dfrac{\Delta m}{\Delta t}v^2$。',
    r'Each second 30 kg of sand gains horizontal velocity from 0 to 2.0 m s$^{-1}$; the rate of change of horizontal momentum $=30\times2.0=60$ kg m s$^{-2}$, so 60 N is needed, so <C>. <W0> forgets to multiply by the speed; <W1> divides the mass rate by the speed; <W2> uses $\dfrac{\Delta m}{\Delta t}v^2$.'))

# F11
NUM.append((12 / 4, 3.0))
Q.append(mc('force', 2,
    r'一件物體沿直線運動，其動量 $p$ 隨時間 $t$ 的變化如圖所示。物體在 $t=0$ 至 $t=4.0$ s 期間所受的合力是多少？',
    r'An object moves along a straight line. Its momentum $p$ varies with time $t$ as shown. What is the net force on the object from $t=0$ to $t=4.0$ s?',
    U(3.0, 'N', 2), [U(48, 'N', 2), U(12, 'N', 2), U(24, 'N', 2)],
    r'合力 $=$ 動量的變化率 $=p$–$t$ 圖的斜率 $=\dfrac{12-0}{4.0}=3.0$ N，選 <C>。<W0> 把動量乘時間；<W1> 給出動量改變；<W2> 計算了線下的面積（$p$–$t$ 圖的面積沒有這個意義）。',
    r'Net force $=$ rate of change of momentum $=$ slope of the $p$–$t$ graph $=\dfrac{12-0}{4.0}=3.0$ N, so <C>. <W0> multiplies momentum by time; <W1> gives the change in momentum; <W2> calculates the area under the line (which has no such meaning for a $p$–$t$ graph).',
    fig=graph([([(0, 0), (4, 12), (5, 12)], 'very thick')], 5, 14, 10, 7, (2, 1), (1, 2), ylab=r'$p$ / kg m s$^{-1}$')))

# F12
m12, u12, s12 = 70, 20, 0.50
t12 = s12 / (u12 / 2)
F12 = m12 * u12 / t12
NUM.append((F12, 0.5 * m12 * u12 ** 2 / s12))
Q.append(mc('force', 3,
    r'一輛汽車以 20 m s$^{-1}$ 正面撞向障礙物。車內一名質量為 70 kg 的乘客被稍有彈性的安全帶拉住，乘客相對地面再向前移動 0.50 m 才停下。假設乘客勻減速，安全帶對乘客的平均力是多少？',
    r'A car travelling at 20 m s$^{-1}$ crashes head-on into an obstacle. A passenger of mass 70 kg is held by a slightly elastic seat belt and moves a further 0.50 m forward relative to the ground before stopping. Assuming the passenger decelerates uniformly, what is the average force exerted by the seat belt on the passenger?',
    US(F12, 'N', 2), [US(m12 * u12 / s12, 'N', 2), US(m12 * u12 / (s12 / u12), 'N', 2), US(m12 * u12, 'N', 2)],
    r'勻減速：$s=\frac12(u+v)t$，$t=\dfrac{2(0.50)}{20}=0.050$ s；$F=\dfrac{70\times20}{0.050}=2.8\times10^{4}$ N，選 <C>。（以功–能量驗證：$F=\dfrac{\frac12(70)(20^2)}{0.50}$，結果相同。）<W0> 把 0.50 m 當作 0.50 s；<W1> 以 $t=s/u$ 計時間，漏了平均速度；<W2> 給出動量改變。',
    r'Uniform deceleration: $s=\frac12(u+v)t$, $t=\dfrac{2(0.50)}{20}=0.050$ s; $F=\dfrac{70\times20}{0.050}=2.8\times10^{4}$ N, so <C>. (Check by work–energy: $F=\dfrac{\frac12(70)(20^2)}{0.50}$, the same.) <W0> treats 0.50 m as 0.50 s; <W1> uses $t=s/u$ instead of the average speed; <W2> gives the change in momentum.'))

# F13
r13, v13 = 0.60, 4.0
NUM.append((r13 * v13, 2.4))
Q.append(mc('force', 2,
    r'一部放在光滑平台上的風扇把原本靜止的空氣水平吹出，每秒吹出 0.60 kg 空氣，空氣的速率為 4.0 m s$^{-1}$。空氣對風扇的水平力是多少？',
    r'A fan placed on a smooth platform blows air, initially at rest, out horizontally. It blows out 0.60 kg of air per second at a speed of 4.0 m s$^{-1}$. What is the horizontal force exerted by the air on the fan?',
    (U(r13 * v13, 'N', 2) + '，方向與吹出的空氣相反', U(r13 * v13, 'N', 2) + ', opposite to the direction of the air blown out'),
    [(U(r13 * v13, 'N', 2) + '，方向與吹出的空氣相同', U(r13 * v13, 'N', 2) + ', in the same direction as the air blown out'),
     (U(r13 * v13 ** 2, 'N', 2) + '，方向與吹出的空氣相反', U(r13 * v13 ** 2, 'N', 2) + ', opposite to the direction of the air blown out'),
     (U(r13 / v13, 'N', 2) + '，方向與吹出的空氣相反', U(r13 / v13, 'N', 2) + ', opposite to the direction of the air blown out')],
    r'風扇對空氣的力 $=\dfrac{\Delta m}{\Delta t}v=0.60\times4.0=2.4$ N，方向與空氣相同；由牛頓第三定律，空氣對風扇的力同樣大小而方向相反，選 <C>。<W0> 方向錯；<W1> 用了 $mv^2$；<W2> 把質量率除以速率。',
    r'Force of the fan on the air $=\dfrac{\Delta m}{\Delta t}v=0.60\times4.0=2.4$ N in the direction of the air; by Newton’s third law the air pushes the fan with the same size of force in the opposite direction, so <C>. <W0> has the wrong direction; <W1> uses $mv^2$; <W2> divides the mass rate by the speed.'))

# F14
Q.append(mc('force', 2,
    r'牛頓第二定律可寫成 $F=\dfrac{\Delta p}{\Delta t}$，其中 $F$ 是物體所受的合力。以下哪些陳述是正確的？\\(1) 若物體所受的合力是零，它的動量保持不變。\\(2) 相同的合力作用於兩件質量不同的物體，兩者動量的變化率相同。\\(3) 物體動量的變化率的方向必定與它的速度方向相同。',
    r'Newton’s second law can be written as $F=\dfrac{\Delta p}{\Delta t}$, where $F$ is the net force on an object. Which of the following statements are correct?\\(1) If the net force on an object is zero, its momentum remains unchanged.\\(2) When the same net force acts on two objects of different masses, the rates of change of their momenta are the same.\\(3) The direction of the rate of change of momentum of an object must be the same as the direction of its velocity.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 對：$F=0$ 則 $\Delta p=0$。(2) 對：動量的變化率等於合力，與質量無關。(3) 錯：變化率的方向是合力的方向，例如剎車中的汽車，合力與速度方向相反。選 <C>。',
    r'(1) Correct: $F=0$ gives $\Delta p=0$. (2) Correct: the rate of change of momentum equals the net force, independent of mass. (3) Wrong: it is in the direction of the net force, e.g. for a braking car the net force is opposite to the velocity. So <C>.'))

# F15
Q.append(mc('force', 1,
    r'動量的變化率的國際單位制單位是甚麼？',
    r'What is the SI unit of the rate of change of momentum?',
    'N', ['N s', 'J', r'kg m s$^{-1}$'],
    r'動量的變化率 $=\dfrac{\text{kg m s}^{-1}}{\text{s}}=$ kg m s$^{-2}=$ N（等於合力），選 <C>。<W0> 和 <W2> 是動量（或衝量）的單位；<W1> 是能量的單位。',
    r'Rate of change of momentum $=\dfrac{\text{kg m s}^{-1}}{\text{s}}=$ kg m s$^{-2}=$ N (it equals the net force), so <C>. <W0> and <W2> are units of momentum (or impulse); <W1> is the unit of energy.'))

# F16
m16, v16, n16 = 0.058, 25, 2
F16 = m16 * v16 * n16
NUM.append((F16, 2.9))
Q.append(mc('force', 2,
    r'一部網球發球機每秒把兩個原本靜止的網球水平射出，每個網球的質量為 0.058 kg，射出速率為 25 m s$^{-1}$。發球機對網球的平均水平力是多少？',
    r'A tennis-ball machine fires two tennis balls, initially at rest, horizontally every second. Each ball has a mass of 0.058 kg and leaves the machine at 25 m s$^{-1}$. What is the average horizontal force exerted by the machine on the balls?',
    U(F16, 'N', 2), [U(F16 / 2, 'N', 2), U(F16 * 2, 'N', 2), U(0.5 * m16 * v16 ** 2 * n16, 'N', 2)],
    r'每秒的動量改變 $=2\times0.058\times25=2.9$ kg m s$^{-1}$，平均力 $=2.9$ N，選 <C>。<W0> 只計一個球；<W1> 多乘了 2；<W2> 用了每秒的動能。',
    r'Change in momentum per second $=2\times0.058\times25=2.9$ kg m s$^{-1}$, so the average force $=2.9$ N, so <C>. <W0> counts only one ball; <W1> doubles again; <W2> uses the kinetic energy per second.'))

# F17
m17, h17, t17 = 0.40, 1.8, 0.020
v17 = math.sqrt(2 * g * h17)
Fn = m17 * v17 / t17
F17 = Fn + m17 * g
NUM.append((F17, 0.4 * 5.9427 / 0.02 + 3.924))
Q.append(mc('force', 3,
    r'一團質量為 0.40 kg 的黏土從 1.8 m 高處由靜止落下，撞地後在 0.020 s 內停下而沒有反彈。撞擊期間地面對黏土的平均力是多少？（空氣阻力可略去不計。）' + GZ,
    r'A lump of clay of mass 0.40 kg is released from rest at a height of 1.8 m. It hits the ground and stops within 0.020 s without bouncing. What is the average force exerted by the ground on the clay during the impact? (Air resistance can be neglected.) ' + GE,
    U(F17, 'N'), [U(Fn, 'N'), U(Fn - m17 * g, 'N'), U(m17 * g, 'N')],
    r'撞地速率 $=\sqrt{2(9.81)(1.8)}=%s$ m s$^{-1}$。合力 $=\dfrac{0.40\times%s}{0.020}=%s$ N（向上）。地面的力 $-$ 重量 $=$ 合力，地面的力 $=%s+0.40(9.81)=%s$ N，選 <C>。<W0> 漏了重量；<W1> 把重量減去；<W2> 只是重量。' % (sf(v17), sf(v17), sf(Fn), sf(Fn), sf(F17)),
    r'Impact speed $=\sqrt{2(9.81)(1.8)}=%s$ m s$^{-1}$. Net force $=\dfrac{0.40\times%s}{0.020}=%s$ N (upwards). Ground force $-$ weight $=$ net force, so ground force $=%s+0.40(9.81)=%s$ N, so <C>. <W0> ignores the weight; <W1> subtracts the weight; <W2> is just the weight.' % (sf(v17), sf(v17), sf(Fn), sf(Fn), sf(F17))))

# ======================================================================
# impulse SQ（20）
# ======================================================================
# IS1
m, Fm, T = 0.27, 450, 12e-3
J = 0.5 * Fm * T
NUM.append((J, 2.7))
Q.append(sq('impulse', 1,
    r'一名排球員發球。排球（質量 0.27 kg）被拋起，在最高點瞬間靜止時被手掌水平擊出。圖 1 顯示手掌對排球的水平力 $F$ 隨時間 $t$ 的變化。',
    r'A volleyball player serves. The ball (mass 0.27 kg) is tossed up and, at the instant it is momentarily at rest at the top, it is hit horizontally by the palm. Figure 1 shows how the horizontal force $F$ exerted by the palm on the ball varies with time $t$.',
    [P(2, 2, r'求手掌給予排球的衝量。', r'Find the impulse given to the ball by the palm.',
       r'衝量 $=$ 面積 $=\frac12(450)(12\times10^{-3})$ (1M) $=2.7$ N s (1A)',
       r'Impulse $=$ area $=\frac12(450)(12\times10^{-3})$ (1M) $=2.7$ N s (1A)', '1M+1A'),
     P(2, 2, r'求排球離開手掌時的水平速率。', r'Find the horizontal speed of the ball as it leaves the palm.',
       r'$2.7=0.27v$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % sf(J / m, 2),
       r'$2.7=0.27v$ (1M), $v=%s$ m s$^{-1}$ (1A)' % sf(J / m, 2), '1M+1A'),
     P(2, 2, r'求擊球期間手掌對排球的平均力。', r'Find the average force exerted by the palm on the ball during the hit.',
       r'$F_{\text{平均}}=\dfrac{2.7}{12\times10^{-3}}$ (1M) $=%s$ N (1A)' % sf(J / T),
       r'$F_{\text{av}}=\dfrac{2.7}{12\times10^{-3}}$ (1M) $=%s$ N (1A)' % sf(J / T), '1M+1A')],
    fig=graph([([(0, 0), (6, 450), (12, 0)], 'very thick')], 14, 500, 14, 10, (2, 2), (2, 100), xlab=r'$t$ / ms'), **F1))

# IS2
m, u, v = 0.80, 0.60, 0.45
dp = m * (u + v)
J2 = 2 * 6.6 * 0.20 / math.pi
NUM.append((dp, 0.84))
NUM.append((J2, 0.8403))
Q.append(sq('impulse', 2,
    r'一名學生驗證「衝量等於動量改變」。一架質量為 0.80 kg 的小車以 0.60 m s$^{-1}$ 撞向固定在路軌末端的力感應器，然後以 0.45 m s$^{-1}$ 沿原路反彈。小車的速率由光閘量度。圖 1 顯示數據記錄器所記錄的力 $F$ 隨時間 $t$ 的變化。',
    r'A student verifies that impulse equals change in momentum. A trolley of mass 0.80 kg hits a force sensor fixed at the end of a track at 0.60 m s$^{-1}$ and rebounds along its original path at 0.45 m s$^{-1}$. The speeds of the trolley are measured with light gates. Figure 1 shows how the force $F$ recorded by the data logger varies with time $t$.',
    [P(2, 2, r'由光閘的數據，計算小車的動量改變的量值。', r'From the light-gate data, calculate the magnitude of the change in momentum of the trolley.',
       r'$\Delta p=0.80[0.45-(-0.60)]$ (1M) $=%s$ kg m s$^{-1}$ (1A)' % sf(dp, 2),
       r'$\Delta p=0.80[0.45-(-0.60)]$ (1M) $=%s$ kg m s$^{-1}$ (1A)' % sf(dp, 2), '1M+1A'),
     P(2, 3, r'由圖 1 估算力感應器給予小車的衝量。', r'Estimate from Figure 1 the impulse given to the trolley by the force sensor.',
       r'每格 $=0.02\times1=0.02$ N s，曲線下約 42 格 (1M)；衝量 $\approx0.84$ N s（接受 0.80–0.88 N s）(1A)',
       r'Each square $=0.02\times1=0.02$ N s; about 42 squares under the curve (1M); impulse $\approx0.84$ N s (accept 0.80–0.88 N s) (1A)', '1M+1A'),
     P(2, 2, r'求撞擊期間力感應器對小車的平均力。', r'Find the average force exerted by the force sensor on the trolley during the collision.',
       r'$F_{\text{平均}}=\dfrac{0.84}{0.20}$ (1M) $=4.2$ N (1A)', r'$F_{\text{av}}=\dfrac{0.84}{0.20}$ (1M) $=4.2$ N (1A)', '1M+1A'),
     P(1, 2, r'實際上，由兩種方法得出的數值稍有不同。提出一個可能的原因。', r'In practice, the values obtained by the two methods differ slightly. Suggest one possible reason.',
       r'撞擊期間路軌對小車有摩擦力／光閘量度的是平均速率而非剛撞擊前後的速率／估算面積的誤差（任何一項）(1)',
       r'Friction from the track acts on the trolley during the collision / the light gates measure average speeds, not the speeds just before and after the collision / error in estimating the area (any one) (1)', '1')],
    fig=graph([(halfsine(0.20, 6.6), 'very thick')], 0.24, 8, 12, 8, (2, 0.04), (2, 2)), **F1))

# IS3
m, J, t = 0.17, 0.85, 1.5e-3
NUM.append((J / m, 5.0))
Q.append(sq('impulse', 1,
    r'在桌球比賽中，球員以球棍擊打一個靜止的白球，白球的質量為 0.17 kg。',
    r'In a snooker game, a player strikes a stationary cue ball of mass 0.17 kg with a cue.',
    [P(1, 1, r'寫出衝量的定義。', r'State the definition of impulse.',
       r'衝量是力與力作用時間的乘積（$=Ft$）(1)', r'Impulse is the product of a force and the time for which it acts ($=Ft$) (1)', '1'),
     P(2, 2, r'球棍給予白球 0.85 N s 的衝量。求白球被擊打後的速率。', r'The cue gives the ball an impulse of 0.85 N s. Find the speed of the ball after it is struck.',
       r'$0.85=0.17v$ (1M)，$v=5.0$ m s$^{-1}$ (1A)', r'$0.85=0.17v$ (1M), $v=5.0$ m s$^{-1}$ (1A)', '1M+1A'),
     P(2, 2, r'球棍與白球的接觸時間為 1.5 ms。求球棍對白球的平均力。', r'The contact time between the cue and the ball is 1.5 ms. Find the average force exerted by the cue on the ball.',
       r'$F=\dfrac{0.85}{1.5\times10^{-3}}$ (1M) $=%s$ N (1A)' % sf(J / t), r'$F=\dfrac{0.85}{1.5\times10^{-3}}$ (1M) $=%s$ N (1A)' % sf(J / t), '1M+1A')]))

# IS4
m, h1, h2, t = 0.058, 2.0, 1.2, 8.0e-3
v1, v2 = math.sqrt(2 * g * h1), math.sqrt(2 * g * h2)
J = m * (v1 + v2)
NUM.append((J, 0.058 * (6.2642 + 4.8522)))
Q.append(sq('impulse', 2,
    r'一個質量為 0.058 kg 的網球從 2.0 m 高處由靜止落下，撞向水平地面後豎直反彈至 1.2 m 高。球與地面的接觸時間為 8.0 ms。空氣阻力可略去不計。' + GZ,
    r'A tennis ball of mass 0.058 kg is released from rest at a height of 2.0 m. It hits the horizontal ground and rebounds vertically to a height of 1.2 m. The contact time between the ball and the ground is 8.0 ms. Air resistance can be neglected. ' + GE,
    [P(2, 3, r'求球剛撞地前及剛反彈後的速率。', r'Find the speed of the ball just before it hits the ground and just after it rebounds.',
       r'$v_1=\sqrt{2(9.81)(2.0)}=%s$ m s$^{-1}$ (1A)；$v_2=\sqrt{2(9.81)(1.2)}=%s$ m s$^{-1}$ (1A)' % (sf(v1), sf(v2)),
       r'$v_1=\sqrt{2(9.81)(2.0)}=%s$ m s$^{-1}$ (1A); $v_2=\sqrt{2(9.81)(1.2)}=%s$ m s$^{-1}$ (1A)' % (sf(v1), sf(v2)), '1A+1A'),
     P(2, 2, r'求地面給予球的衝量。', r'Find the impulse on the ball from the ground.',
       r'取向上為正：$\Delta p=0.058[%s-(-%s)]$ (1M) $=%s$ N s，向上 (1A)' % (sf(v2), sf(v1), sf(J)),
       r'Taking upwards as positive: $\Delta p=0.058[%s-(-%s)]$ (1M) $=%s$ N s, upwards (1A)' % (sf(v2), sf(v1), sf(J)), '1M+1A'),
     P(2, 2, r'求地面對球的平均力（略去撞擊期間球的重量）。', r'Find the average force exerted by the ground on the ball (neglect the weight of the ball during the impact).',
       r'$F=\dfrac{%s}{8.0\times10^{-3}}$ (1M) $=%s$ N (1A)' % (sf(J), sf(J / t)),
       r'$F=\dfrac{%s}{8.0\times10^{-3}}$ (1M) $=%s$ N (1A)' % (sf(J), sf(J / t)), '1M+1A'),
     P(1, 2, r'解釋為何在 (c) 中可以略去球的重量。', r'Explain why the weight of the ball can be neglected in (c).',
       r'球的重量只有 $0.058\times9.81\approx%s$ N，遠小於地面的平均力（約 %s N）(1)' % (sf(m * g, 2), sf(J / t, 2)),
       r'The weight is only $0.058\times9.81\approx%s$ N, much smaller than the average force from the ground (about %s N) (1)' % (sf(m * g, 2), sf(J / t, 2)), '1')]))

# IS5
m = 70
J = 1200 * 0.30
NUM.append((J, 0.5 * 1200 * 0.1 * 2 + 1200 * 0.2))
Q.append(sq('impulse', 2,
    r'一名質量為 70 kg 的短跑運動員從起跑器起跑。圖 1 顯示起跑器對運動員的水平力 $F$ 隨時間 $t$ 的變化。假設這是運動員所受的唯一水平力。',
    r'A sprinter of mass 70 kg starts from the starting blocks. Figure 1 shows how the horizontal force $F$ exerted by the blocks on the sprinter varies with time $t$. Assume this is the only horizontal force on the sprinter.',
    [P(2, 2, r'求起跑器給予運動員的衝量。', r'Find the impulse given to the sprinter by the blocks.',
       r'面積 $=\frac12(0.10)(1200)\times2+(0.20)(1200)$ (1M) $=360$ N s (1A)',
       r'Area $=\frac12(0.10)(1200)\times2+(0.20)(1200)$ (1M) $=360$ N s (1A)', '1M+1A'),
     P(2, 2, r'求運動員離開起跑器時的速率。', r'Find the speed of the sprinter as he leaves the blocks.',
       r'$360=70v$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % sf(J / m), r'$360=70v$ (1M), $v=%s$ m s$^{-1}$ (1A)' % sf(J / m), '1M+1A'),
     P(2, 3, r'教練說：「若最大力加倍而用力時間減半（線圖形狀不變），離開起跑器的速率便會加倍。」評論這說法。',
       r'The coach says, ‘If the maximum force is doubled and the pushing time is halved (with the same shape of graph), the speed leaving the blocks will be doubled.’ Comment on this statement.',
       r'線下面積（衝量）$\propto$ 最大力 $\times$ 時間，$2\times\frac12=1$，衝量不變 (1)，所以速率不變，說法錯誤 (1)',
       r'The area (impulse) $\propto$ maximum force $\times$ time, $2\times\frac12=1$, so the impulse is unchanged (1); the speed is unchanged, so the statement is wrong (1)', '1+1')],
    fig=graph([([(0, 0), (0.1, 1200), (0.3, 1200), (0.4, 0)], 'very thick')], 0.5, 1800, 10, 6, (2, 0.1), (2, 600)), **F1))

# IS6
rows = [(0.10, 5.0, -3.0), (0.20, 4.0, 0.0), (0.40, 2.0, 1.0)]
dps = [mm * (vv - uu) for mm, uu, vv in rows]
NUM.append((dps[0], -0.8)); NUM.append((dps[1], -0.8)); NUM.append((dps[2], -0.4))


def _v(x):
    return ('$+%s$' % sf(x, 2)) if x > 0 else ('$%s$' % sf(x, 2) if x < 0 else '0')


Q.append(sq('impulse', 1,
    r'三個球 P、Q、R 分別撞向一塊固定的擋板。下表列出它們的質量及撞擊前後的速度（取向右為正）。',
    r'Three balls P, Q and R each hit a fixed barrier. The table lists their masses and their velocities before and after the impact (rightwards is taken as positive).',
    [P(3, 3, r'計算擋板給予每個球的衝量。', r'Calculate the impulse given to each ball by the barrier.',
       r'P：$0.10(-3.0-5.0)=-0.80$ N s (1)；Q：$0.20(0-4.0)=-0.80$ N s (1)；R：$0.40(1.0-2.0)=-0.40$ N s (1)',
       r'P: $0.10(-3.0-5.0)=-0.80$ N s (1); Q: $0.20(0-4.0)=-0.80$ N s (1); R: $0.40(1.0-2.0)=-0.40$ N s (1)', '1+1+1'),
     P(1, 2, r'哪兩個球所受的衝量相同？衝量的方向是怎樣的？', r'Which two balls receive the same impulse? What is the direction of the impulse?',
       r'P 和 Q；向左 (1)', r'P and Q; to the left (1)', '1')],
    **tabs([['球', '質量 / kg', r'撞擊前速度 / m s$^{-1}$', r'撞擊後速度 / m s$^{-1}$']] +
           [[n, sf(mm, 2), _v(uu), _v(vv)] for n, (mm, uu, vv) in zip('PQR', rows)],
           [['ball', 'mass / kg', r'velocity before / m s$^{-1}$', r'velocity after / m s$^{-1}$']] +
           [[n, sf(mm, 2), _v(uu), _v(vv)] for n, (mm, uu, vv) in zip('PQR', rows)])))

# IS7
m = 80
Jg = 0.5 * 2400 * 0.1 + 0.5 * (2400 + 800) * 0.4
Jw = m * g * 0.5
v7 = (Jg - Jw) / m
NUM.append((Jg, 760.0)); NUM.append((v7, (760 - 392.4) / 80))
Q.append(sq('impulse', 3,
    r'一名質量為 80 kg 的跳傘員豎直着陸。圖 1 顯示由他觸地（$t=0$）至他停下（$t=0.50$ s）期間地面對他的向上的力 $F$ 隨時間 $t$ 的變化（線圖只畫到 $t=0.50$ s；他停下後站着不動，地面的力等於他的重量，所以線圖沒有回到零）。' + GZ,
    r'A parachutist of mass 80 kg lands vertically. Figure 1 shows how the upward force $F$ exerted by the ground on him varies with time $t$ from the moment he touches the ground ($t=0$) until he comes to rest ($t=0.50$ s). (The graph is drawn only up to $t=0.50$ s; after he stops he stands still and the force from the ground equals his weight, so the graph does not return to zero.) ' + GE,
    [P(2, 3, r'求地面給予跳傘員的衝量。', r'Find the impulse given to the parachutist by the ground.',
       r'面積 $=\frac12(2400)(0.10)+\frac12(2400+800)(0.40)$ (1M) $=760$ N s (1A)',
       r'Area $=\frac12(2400)(0.10)+\frac12(2400+800)(0.40)$ (1M) $=760$ N s (1A)', '1M+1A'),
     P(1, 1, r'求在這 0.50 s 內重量給予跳傘員的衝量。', r'Find the impulse given to the parachutist by his weight during these 0.50 s.',
       r'$80(9.81)(0.50)=%s$ N s，向下 (1A)' % sf(Jw), r'$80(9.81)(0.50)=%s$ N s, downwards (1A)' % sf(Jw), '1A'),
     P(2, 2, r'求跳傘員剛觸地時的速率。', r'Find the speed of the parachutist just as he touches the ground.',
       r'$760-%s=80u$ (1M)，$u=%s$ m s$^{-1}$ (1A)' % (sf(Jw), sf(v7)), r'$760-%s=80u$ (1M), $u=%s$ m s$^{-1}$ (1A)' % (sf(Jw), sf(v7)), '1M+1A'),
     P(2, 3, r'跳傘員受訓時學會在着陸時屈膝並向側翻滾。解釋這樣做如何影響圖 1 的線圖，以及為何可減低受傷的機會。',
       r'Parachutists are trained to bend their knees and roll sideways on landing. Explain how this would affect the graph in Figure 1, and why it reduces the chance of injury.',
       r'停下所需時間延長，而動量改變（線下面積）大致不變 (1)；所以線圖較闊而最大值較低，身體所受的力較小 (1)',
       r'The stopping time is longer while the change in momentum (area under the graph) is about the same (1); so the graph is wider with a lower peak, and the force on the body is smaller (1)', '1+1')],
    fig=graph([([(0, 0), (0.1, 2400), (0.5, 800)], 'very thick')], 0.6, 2800, 12, 7, (2, 0.1), (1, 400)), **F1))

# IS8
m, u = 0.50, 1.5
v1 = u + 2 * 1 / m
v4 = v1 - 3 * 2 / m
tr = 2 + v1 / (3 / m)
NUM.append((v1, 5.5)); NUM.append((v4, -6.5)); NUM.append((tr, 2 + 5.5 / 6))
Q.append(sq('impulse', 2,
    r'一架質量為 0.50 kg 的小車在 $t=0$ 時以 1.5 m s$^{-1}$ 在光滑水平路軌上向右運動。由 $t=0$ 開始，一個水平力作用於小車，力 $F$ 隨時間 $t$ 的變化如圖 1 所示（取向右為正）。',
    r'At $t=0$, a trolley of mass 0.50 kg moves to the right at 1.5 m s$^{-1}$ on a smooth horizontal track. From $t=0$, a horizontal force acts on the trolley. The force $F$ varies with time $t$ as shown in Figure 1 (rightwards is taken as positive).',
    [P(2, 2, r'求小車在 $t=1.0$ s 時的速度。', r'Find the velocity of the trolley at $t=1.0$ s.',
       r'$0.50v=0.50(1.5)+2.0(1.0)$ (1M)，$v=+%s$ m s$^{-1}$（向右）(1A)' % sf(v1, 2),
       r'$0.50v=0.50(1.5)+2.0(1.0)$ (1M), $v=+%s$ m s$^{-1}$ (to the right) (1A)' % sf(v1, 2), '1M+1A'),
     P(2, 2, r'求小車在 $t=4.0$ s 時的速度。', r'Find the velocity of the trolley at $t=4.0$ s.',
       r'$t=1.0$ s 至 $2.0$ s 不受力，速度不變；$0.50v=0.50(5.5)-3.0(2.0)$ (1M)，$v=%s$ m s$^{-1}$，即 %s m s$^{-1}$ 向左 (1A)' % (sf(v4, 2), sf(-v4, 2)),
       r'No force from $t=1.0$ s to $2.0$ s, so the velocity is unchanged; $0.50v=0.50(5.5)-3.0(2.0)$ (1M), $v=%s$ m s$^{-1}$, i.e. %s m s$^{-1}$ to the left (1A)' % (sf(v4, 2), sf(-v4, 2)), '1M+1A'),
     P(2, 3, r'求小車瞬間靜止的時刻。', r'Find the time at which the trolley is momentarily at rest.',
       r'需要衝量 $-0.50(5.5)=-2.75$ N s，即 $3.0\Delta t=2.75$ (1M)，$\Delta t=%s$ s，$t=%s$ s (1A)' % (sf(v1 / 6), sf(tr)),
       r'Impulse needed $=-0.50(5.5)=-2.75$ N s, so $3.0\Delta t=2.75$ (1M), $\Delta t=%s$ s, $t=%s$ s (1A)' % (sf(v1 / 6), sf(tr)), '1M+1A')],
    fig=graph([([(0, 0), (0, 2), (1, 2), (1, 0), (2, 0), (2, -3), (4, -3), (4, 0)], 'very thick')], 5, 3, 10, 3, (2, 1), (1, 1), nneg=4), **F1))

# IS9
m, v, t = 0.42, 22, 12e-3
NUM.append((m * v, 9.24))
Q.append(sq('impulse', 1,
    r'一名欖球員把一個靜止在地上、質量為 0.42 kg 的欖球踢出。腳與球接觸了 12 ms，球以 22 m s$^{-1}$ 離開腳。',
    r'A rugby player kicks a rugby ball of mass 0.42 kg that is at rest on the ground. The foot is in contact with the ball for 12 ms and the ball leaves the foot at 22 m s$^{-1}$.',
    [P(2, 2, r'求球的動量改變。', r'Find the change in momentum of the ball.',
       r'$\Delta p=0.42\times22-0$ (1M) $=%s$ kg m s$^{-1}$ (1A)' % sf(m * v), r'$\Delta p=0.42\times22-0$ (1M) $=%s$ kg m s$^{-1}$ (1A)' % sf(m * v), '1M+1A'),
     P(1, 1, r'腳給予球的衝量是多少？', r'What is the impulse given to the ball by the foot?',
       r'%s N s（等於動量改變）(1A)' % sf(m * v), r'%s N s (equal to the change in momentum) (1A)' % sf(m * v), '1A'),
     P(2, 2, r'求腳對球的平均力。', r'Find the average force exerted by the foot on the ball.',
       r'$F=\dfrac{%s}{12\times10^{-3}}$ (1M) $=%s$ N (1A)' % (sf(m * v), sf(m * v / t)),
       r'$F=\dfrac{%s}{12\times10^{-3}}$ (1M) $=%s$ N (1A)' % (sf(m * v), sf(m * v / t)), '1M+1A')]))

# IS10
m, u = 0.145, 30
JX, JY = 0.5 * 6000 * 2e-3, 0.5 * 4000 * 3.6e-3
vY = JY / m - u
NUM.append((JX, 6.0)); NUM.append((JY, 7.2)); NUM.append((vY, 7.2 / 0.145 - 30))
Q.append(sq('impulse', 2,
    r'一個質量為 0.145 kg 的棒球以 30 m s$^{-1}$ 水平飛向擊球員。擊球員分別用球棍 X 和球棍 Y 把球沿原路擊回（每次球的來速相同）。圖 1 顯示兩次擊球時球棍對球的力 $F$ 隨時間 $t$ 的變化。',
    r'A baseball of mass 0.145 kg flies horizontally towards a batter at 30 m s$^{-1}$. The batter hits the ball straight back, once with bat X and once with bat Y (the incoming speed is the same each time). Figure 1 shows how the force $F$ exerted by the bat on the ball varies with time $t$ in the two hits.',
    [P(3, 3, r'計算球棍 X 和球棍 Y 給予球的衝量，並指出哪一支球棍給予的衝量較大。', r'Calculate the impulses given to the ball by bat X and by bat Y, and state which bat gives the larger impulse.',
       r'X：$\frac12(6000)(2.0\times10^{-3})=6.0$ N s (1A)；Y：$\frac12(4000)(3.6\times10^{-3})=7.2$ N s (1A)；Y 較大 (1)',
       r'X: $\frac12(6000)(2.0\times10^{-3})=6.0$ N s (1A); Y: $\frac12(4000)(3.6\times10^{-3})=7.2$ N s (1A); Y is larger (1)', '1A+1A+1'),
     P(2, 2, r'求以球棍 Y 擊球後球的速率。', r'Find the speed of the ball after it is hit by bat Y.',
       r'取擊回方向為正：$0.145v-0.145(-30)=7.2$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % sf(vY),
       r'Taking the hit-back direction as positive: $0.145v-0.145(-30)=7.2$ (1M), $v=%s$ m s$^{-1}$ (1A)' % sf(vY), '1M+1A'),
     P(2, 3, r'一名學生說：「球棍 X 的最大力較大，所以用球棍 X 擊出的球必定較快。」評論這說法。', r'A student says, ‘Bat X gives a larger maximum force, so the ball hit by bat X must be faster.’ Comment on this statement.',
       r'球的速度改變取決於衝量（線下面積），不是最大力 (1)；Y 的衝量較大，所以 Y 擊出的球較快，說法錯誤 (1)',
       r'The change in velocity depends on the impulse (area under the graph), not on the maximum force (1); Y gives the larger impulse, so the ball hit by Y is faster and the statement is wrong (1)', '1+1')],
    fig=graph([([(0, 0), (1.0, 6000), (2.0, 0)], 'very thick', 'X', (1.0, 6000, 'above')),
               ([(0, 0), (1.8, 4000), (3.6, 0)], 'very thick,dashed', 'Y', (2.7, 2000, 'above right'))],
              4, 7000, 20, 14, (5, 1), (2, 1000), xlab=r'$t$ / ms', u=0.4), **F1))

# IS11
m, h = 0.050, 0.80
v = math.sqrt(2 * g * h)
J = 2 * m * v
T = 2 * v / g
NUM.append((J / T, m * g))
Q.append(sq('impulse', 3,
    r'一個質量為 0.050 kg 的彈力球在水平地面上不斷豎直彈跳，每次都升到地面以上 0.80 m 的高度。空氣阻力可略去不計，球與地面的接觸時間極短。' + GZ,
    r'A bouncy ball of mass 0.050 kg bounces vertically on horizontal ground again and again, rising to a height of 0.80 m above the ground each time. Air resistance can be neglected and the contact time with the ground is very short. ' + GE,
    [P(1, 1, r'求球剛撞地前的速率。', r'Find the speed of the ball just before it hits the ground.',
       r'$v=\sqrt{2(9.81)(0.80)}=%s$ m s$^{-1}$ (1A)' % sf(v), r'$v=\sqrt{2(9.81)(0.80)}=%s$ m s$^{-1}$ (1A)' % sf(v), '1A'),
     P(2, 2, r'求每次撞擊時地面給予球的衝量。', r'Find the impulse given to the ball by the ground in each impact.',
       r'球以相同速率反彈，$\Delta p=2mv=2(0.050)(%s)$ (1M) $=%s$ N s，向上 (1A)' % (sf(v), sf(J)),
       r'The ball rebounds at the same speed, $\Delta p=2mv=2(0.050)(%s)$ (1M) $=%s$ N s, upwards (1A)' % (sf(v), sf(J)), '1M+1A'),
     P(2, 2, r'求相鄰兩次撞擊之間的時間。', r'Find the time between two successive impacts.',
       r'上升時間 $=\dfrac{%s}{9.81}$ (1M)；$T=2\times%s=%s$ s (1A)' % (sf(v), sf(v / g), sf(T)),
       r'Time to rise $=\dfrac{%s}{9.81}$ (1M); $T=2\times%s=%s$ s (1A)' % (sf(v), sf(v / g), sf(T)), '1M+1A'),
     P(2, 3, r'由此證明在一段長時間內，地面對球的平均力等於球的重量，並解釋為何必定如此。', r'Hence show that, over a long time, the average force exerted by the ground on the ball equals the weight of the ball, and explain why this must be so.',
       r'平均力 $=\dfrac{%s}{%s}=%s$ N $=0.050\times9.81$ (1)；每個周期球的動量回復原值，總衝量為零，所以地面的衝量 $=$ 重量的衝量 (1)' % (sf(J), sf(T), sf(J / T)),
       r'Average force $=\dfrac{%s}{%s}=%s$ N $=0.050\times9.81$ (1); in each cycle the momentum returns to its original value, so the total impulse is zero and the impulse from the ground equals that of the weight (1)' % (sf(J), sf(T), sf(J / T)), '1+1')]))

# IS12
m, Fp, Fr, t = 1000, 400, 100, 6.0
v = (Fp - Fr) * t / m
NUM.append((v, 1.8))
Q.append(sq('impulse', 2,
    r'一輛質量為 1000 kg 的汽車在水平路上壞了，三名途人以 400 N 的總水平力推動原本靜止的汽車，歷時 6.0 s。汽車所受的阻力恆為 100 N。',
    r'A car of mass 1000 kg breaks down on a level road. Three passers-by push the car, initially at rest, with a total horizontal force of 400 N for 6.0 s. The resistive force on the car is constant at 100 N.',
    [P(1, 1, r'求推動期間汽車所受的合力。', r'Find the net force on the car while it is being pushed.',
       r'$400-100=300$ N (1A)', r'$400-100=300$ N (1A)', '1A'),
     P(2, 2, r'求合力給予汽車的衝量，並由此求 6.0 s 後汽車的速率。', r'Find the impulse given to the car by the net force, and hence find the speed of the car after 6.0 s.',
       r'衝量 $=300\times6.0=1800$ N s (1A)；$v=\dfrac{1800}{1000}=1.8$ m s$^{-1}$ (1A)', r'Impulse $=300\times6.0=1800$ N s (1A); $v=\dfrac{1800}{1000}=1.8$ m s$^{-1}$ (1A)', '1A+1A'),
     P(2, 2, r'途人停止推車後，汽車在阻力作用下慢下來。求由途人停止推車至汽車停下所需的時間。', r'After the passers-by stop pushing, the car slows down under the resistive force. Find the time taken for the car to stop after the pushing stops.',
       r'$100t=1000\times1.8$ (1M)，$t=18$ s (1A)', r'$100t=1000\times1.8$ (1M), $t=18$ s (1A)', '1M+1A')]))

# IS13
ts = [0, 2, 4, 6, 8, 10, 12]
Fs = [0, 40, 90, 120, 90, 40, 0]
J = sum(0.5 * (Fs[i] + Fs[i + 1]) * 2e-3 for i in range(6))
m = 0.15
NUM.append((J, 0.76))
Q.append(sq('impulse', 2,
    r'一個質量為 0.15 kg 的曲棍球原本靜止。球棍擊球時，力感應器每 2.0 ms 記錄一次球棍對球的力，結果如下表。',
    r'A hockey ball of mass 0.15 kg is initially at rest. When a stick hits the ball, a force sensor records the force exerted by the stick on the ball every 2.0 ms. The results are shown in the table.',
    [P(2, 3, r'把每 2.0 ms 的一段當作梯形，估算球棍給予球的衝量。', r'Treating each 2.0 ms interval as a trapezium, estimate the impulse given to the ball by the stick.',
       r'$2.0\times10^{-3}\times(20+65+105+105+65+20)$ (1M) $=%s$ N s (1A)' % sf(J, 2),
       r'$2.0\times10^{-3}\times(20+65+105+105+65+20)$ (1M) $=%s$ N s (1A)' % sf(J, 2), '1M+1A'),
     P(2, 2, r'求球離開球棍時的速率。', r'Find the speed of the ball as it leaves the stick.',
       r'$%s=0.15v$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % (sf(J, 2), sf(J / m)), r'$%s=0.15v$ (1M), $v=%s$ m s$^{-1}$ (1A)' % (sf(J, 2), sf(J / m)), '1M+1A'),
     P(2, 2, r'求擊球期間的平均力，並與最大力比較。', r'Find the average force during the hit and compare it with the maximum force.',
       r'$F_{\text{平均}}=\dfrac{%s}{12\times10^{-3}}=%s$ N (1A)；約為最大力 120 N 的一半 (1)' % (sf(J, 2), sf(J / 0.012)),
       r'$F_{\text{av}}=\dfrac{%s}{12\times10^{-3}}=%s$ N (1A); about half of the maximum force of 120 N (1)' % (sf(J, 2), sf(J / 0.012)), '1A+1')],
    **tabs([[r'$t$ / ms'] + [str(x) for x in ts], [r'$F$ / N'] + [str(x) for x in Fs]],
           [[r'$t$ / ms'] + [str(x) for x in ts], [r'$F$ / N'] + [str(x) for x in Fs]])))

# IS14
m, F, t = 50, 250, 0.80
NUM.append((F * t / m, 4.0))
Q.append(sq('impulse', 1,
    r'一名質量為 50 kg 的溜冰者靜止站在冰場邊，雙手推向場邊的牆後滑開。圖 1 顯示牆對溜冰者的水平力 $F$ 隨時間 $t$ 的變化。冰面的摩擦可略去不計。',
    r'A skater of mass 50 kg stands at rest beside the wall of a rink. She pushes the wall with her hands and glides away. Figure 1 shows how the horizontal force $F$ exerted by the wall on the skater varies with time $t$. Friction from the ice can be neglected.',
    [P(2, 2, r'求牆給予溜冰者的衝量。', r'Find the impulse given to the skater by the wall.',
       r'$250\times0.80$ (1M) $=200$ N s (1A)', r'$250\times0.80$ (1M) $=200$ N s (1A)', '1M+1A'),
     P(2, 2, r'求溜冰者離開牆時的速率。', r'Find the speed of the skater as she leaves the wall.',
       r'$200=50v$ (1M)，$v=4.0$ m s$^{-1}$ (1A)', r'$200=50v$ (1M), $v=4.0$ m s$^{-1}$ (1A)', '1M+1A'),
     P(1, 2, r'溜冰者推的是牆，為何是她自己向後滑開？', r'The skater pushes the wall. Why is it she who moves away?',
       r'由牛頓第三定律，牆以大小相同、方向相反的力推溜冰者，令她得到向後的動量 (1)',
       r'By Newton’s third law, the wall pushes the skater with a force of equal size in the opposite direction, giving her momentum away from the wall (1)', '1')],
    fig=graph([([(0, 0), (0, 250), (0.8, 250), (0.8, 0)], 'very thick')], 1.0, 300, 10, 6, (2, 0.2), (2, 100)), **F1))

# IS15
m, u, v, t = 5.0e-3, 10, 60, 2.0e-3
dp = m * (u + v)
NUM.append((dp, 0.35))
Q.append(sq('impulse', 2,
    r'一個質量為 5.0 g 的羽毛球以 10 m s$^{-1}$ 水平飛向球員。球員扣殺，把羽毛球以 60 m s$^{-1}$ 沿相反方向擊回，球拍與羽毛球的接觸時間為 2.0 ms。',
    r'A shuttlecock of mass 5.0 g flies horizontally towards a player at 10 m s$^{-1}$. The player smashes it back in the opposite direction at 60 m s$^{-1}$. The contact time between the racket and the shuttlecock is 2.0 ms.',
    [P(2, 2, r'求羽毛球的動量改變的量值。', r'Find the magnitude of the change in momentum of the shuttlecock.',
       r'$\Delta p=5.0\times10^{-3}[60-(-10)]$ (1M) $=0.35$ kg m s$^{-1}$ (1A)', r'$\Delta p=5.0\times10^{-3}[60-(-10)]$ (1M) $=0.35$ kg m s$^{-1}$ (1A)', '1M+1A'),
     P(2, 2, r'求球拍對羽毛球的平均力。', r'Find the average force exerted by the racket on the shuttlecock.',
       r'$F=\dfrac{0.35}{2.0\times10^{-3}}$ (1M) $=%s$ N (1A)' % sf(dp / t), r'$F=\dfrac{0.35}{2.0\times10^{-3}}$ (1M) $=%s$ N (1A)' % sf(dp / t), '1M+1A'),
     P(2, 3, r'另一次，球員只是輕輕擋網，令羽毛球的水平速度變為零，接觸時間仍為 2.0 ms。求這次的平均力，並解釋為何它比 (b) 的小。', r'On another occasion, the player only blocks the shuttlecock at the net so that its horizontal velocity becomes zero, with the same contact time of 2.0 ms. Find the average force this time and explain why it is smaller than that in (b).',
       r'$F=\dfrac{5.0\times10^{-3}\times10}{2.0\times10^{-3}}=%s$ N (1A)；動量改變較小（沒有反向），而時間相同 (1)' % sf(m * u / t, 2),
       r'$F=\dfrac{5.0\times10^{-3}\times10}{2.0\times10^{-3}}=%s$ N (1A); the change in momentum is smaller (no reversal) while the time is the same (1)' % sf(m * u / t, 2), '1A+1')]))

# IS16
m = 2.0
NUM.append((12 / m, 6.0)); NUM.append(((12 - 4) / m, 4.0))
Q.append(sq('impulse', 3,
    r'一件質量為 2.0 kg 的物體原本靜止於光滑水平面上。由 $t=0$ 開始，一個水平力作用於物體，力 $F$ 隨時間 $t$ 的變化如圖 1 所示（取向右為正）。',
    r'An object of mass 2.0 kg is initially at rest on a smooth horizontal surface. From $t=0$, a horizontal force acts on it. The force $F$ varies with time $t$ as shown in Figure 1 (rightwards is taken as positive).',
    [P(3, 3, r'物體在何時速率最大？求這個最大速率。', r'At what time is the speed of the object a maximum? Find this maximum speed.',
       r'$t=4.0$ s（力在此之前一直沿正方向）(1)；面積 $=\frac12(6.0)(4.0)=12$ N s (1M)；$v=6.0$ m s$^{-1}$ (1A)',
       r'$t=4.0$ s (the force is in the positive direction until then) (1); area $=\frac12(6.0)(4.0)=12$ N s (1M); $v=6.0$ m s$^{-1}$ (1A)', '1+1M+1A'),
     P(2, 2, r'求物體在 $t=6.0$ s 時的速度。', r'Find the velocity of the object at $t=6.0$ s.',
       r'總衝量 $=12-\frac12(4.0)(2.0)=8.0$ N s (1M)；$v=+4.0$ m s$^{-1}$（向右）(1A)',
       r'Total impulse $=12-\frac12(4.0)(2.0)=8.0$ N s (1M); $v=+4.0$ m s$^{-1}$ (to the right) (1A)', '1M+1A'),
     P(1, 2, r'在 $t=4.0$ s 至 $6.0$ s 期間，力是向左的。為何物體在 $t=6.0$ s 時仍向右運動？', r'From $t=4.0$ s to $6.0$ s the force is to the left. Why is the object still moving to the right at $t=6.0$ s?',
       r'向左的衝量（4.0 N s）小於物體的向右動量（12 kg m s$^{-1}$），只能令它減速而未能令它反向 (1)',
       r'The leftward impulse (4.0 N s) is smaller than the rightward momentum (12 kg m s$^{-1}$), so it only slows the object down without reversing it (1)', '1')],
    fig=graph([([(0, 0), (2, 6), (4, 0), (5, -4), (6, 0)], 'very thick')], 7, 6, 7, 6, (1, 1), (2, 2), nneg=4), **F1))

# IS17
m, u, t = 2.5, 4.0, 0.50
NUM.append((m * u / t, 20.0))
Q.append(sq('impulse', 1,
    r'在體能課上，一名學生接住一個質量為 2.5 kg、以 4.0 m s$^{-1}$ 水平飛來的實心球，並在 0.50 s 內令它停下。',
    r'In a PE lesson, a student catches a medicine ball of mass 2.5 kg flying horizontally at 4.0 m s$^{-1}$ and brings it to rest within 0.50 s.',
    [P(2, 2, r'求學生給予實心球的衝量。', r'Find the impulse given to the medicine ball by the student.',
       r'$\Delta p=0-2.5\times4.0$ (1M) $=-10$ N s，即 10 N s，方向與球的運動方向相反 (1A)',
       r'$\Delta p=0-2.5\times4.0$ (1M) $=-10$ N s, i.e. 10 N s opposite to the motion of the ball (1A)', '1M+1A'),
     P(1, 1, r'求學生雙手對實心球的平均力。', r'Find the average force exerted by the student’s hands on the ball.',
       r'$\dfrac{10}{0.50}=20$ N (1A)', r'$\dfrac{10}{0.50}=20$ N (1A)', '1A'),
     P(2, 3, r'老師提醒學生接球時要讓雙手隨球向後移。用動量的概念解釋原因。', r'The teacher reminds the student to let the hands move back with the ball when catching it. Explain why, in terms of momentum.',
       r'球的動量改變（衝量）不變 (1)；雙手後移延長了停下的時間，動量的變化率減小，所以手所受的力較小 (1)',
       r'The change in momentum (impulse) of the ball is unchanged (1); moving the hands back lengthens the stopping time, so the rate of change of momentum and hence the force on the hands are smaller (1)', '1+1')]))

# IS18
m = 1.2
NUM.append((m * 3.0, 3.6)); NUM.append((m * 3.0 / 2, 1.8)); NUM.append((-m * 3.0 / 1, -3.6))
Q.append(sq('impulse', 2,
    r'一架質量為 1.2 kg 的電動小車沿直線運動，其速度 $v$ 隨時間 $t$ 的變化如圖 1 所示。',
    r'A motorised toy car of mass 1.2 kg moves along a straight line. Its velocity $v$ varies with time $t$ as shown in Figure 1.',
    [P(2, 2, r'求小車在 $t=0$ 至 $2.0$ s 及 $t=5.0$ s 至 $6.0$ s 期間所受的衝量。', r'Find the impulse on the car from $t=0$ to $2.0$ s and from $t=5.0$ s to $6.0$ s.',
       r'$0$–$2.0$ s：$1.2(3.0-0)=+3.6$ N s (1A)；$5.0$–$6.0$ s：$1.2(0-3.0)=-3.6$ N s (1A)',
       r'$0$–$2.0$ s: $1.2(3.0-0)=+3.6$ N s (1A); $5.0$–$6.0$ s: $1.2(0-3.0)=-3.6$ N s (1A)', '1A+1A'),
     P(2, 3, r'求小車在 $0$–$2.0$ s、$2.0$–$5.0$ s 及 $5.0$–$6.0$ s 三段時間所受的合力。', r'Find the net force on the car during $0$–$2.0$ s, $2.0$–$5.0$ s and $5.0$–$6.0$ s.',
       r'$\dfrac{3.6}{2.0}=1.8$ N；0；$\dfrac{-3.6}{1.0}=-3.6$ N（三項全對 2，兩項對 1）',
       r'$\dfrac{3.6}{2.0}=1.8$ N; 0; $\dfrac{-3.6}{1.0}=-3.6$ N (all three correct 2, two correct 1)', '2'),
     P(1, 2, r'小車在 $t=0$ 至 $6.0$ s 期間所受的總衝量是多少？解釋你的答案。', r'What is the total impulse on the car from $t=0$ to $6.0$ s? Explain your answer.',
       r'零，因為小車開始和最後都靜止，動量改變為零 (1)', r'Zero, because the car starts and ends at rest, so its change in momentum is zero (1)', '1')],
    fig=graph([([(0, 0), (2, 3), (5, 3), (6, 0)], 'very thick')], 7, 4, 7, 4, (1, 1), (1, 1), ylab=r'$v$ / m s$^{-1}$'), **F1))

# IS19
m, u, v, F = 2000, 3.0, 1.0, 400
dp = m * (u + v)
NUM.append((dp / F, 20.0))
Q.append(sq('impulse', 2,
    r'一艘質量為 2000 kg 的太空探測器在太空中以 3.0 m s$^{-1}$ 沿直線飄向一個太空站。為了安全，探測器要開動推進器，令它以 1.0 m s$^{-1}$ 沿反方向離開。推進器產生的力恆為 400 N，探測器的質量變化可略去不計。',
    r'A space probe of mass 2000 kg drifts in a straight line towards a space station at 3.0 m s$^{-1}$. For safety, the probe fires its thruster so that it moves away in the opposite direction at 1.0 m s$^{-1}$. The thrust is constant at 400 N and the change in mass of the probe can be neglected.',
    [P(2, 2, r'求探測器所需的動量改變的量值。', r'Find the magnitude of the change in momentum required for the probe.',
       r'$2000[1.0-(-3.0)]$ (1M) $=8000$ kg m s$^{-1}$ (1A)', r'$2000[1.0-(-3.0)]$ (1M) $=8000$ kg m s$^{-1}$ (1A)', '1M+1A'),
     P(2, 2, r'推進器要開動多久？', r'For how long must the thruster be fired?',
       r'$400t=8000$ (1M)，$t=20$ s (1A)', r'$400t=8000$ (1M), $t=20$ s (1A)', '1M+1A'),
     P(2, 2, r'工程師改用推力為 200 N 的推進器。要得到相同的末速度，推進器要開動多久？末速度會否不同？', r'The engineer uses a thruster of 200 N instead. For how long must it be fired to give the same final velocity? Would the final velocity be different?',
       r'40 s (1)；末速度相同，因為衝量 $Ft$ 相同 (1)', r'40 s (1); the final velocity is the same because the impulse $Ft$ is the same (1)', '1+1')]))

# IS20
runs = [(0.80, -0.60, 0.69), (0.65, -0.50, 0.57), (0.50, -0.38, 0.45)]
m = 0.50
dps = [m * (u - v) for u, v, A in runs]
NUM.append((dps[0], 0.70)); NUM.append((dps[1], 0.575)); NUM.append((dps[2], 0.44))
Q.append(sq('impulse', 3,
    r'一名學生要用以下儀器驗證「物體所受的衝量等於它的動量改變」：一架質量為 0.50 kg 的小車、一條水平路軌、兩個光閘、一個力感應器（固定在路軌末端，前面裝有彈簧）及數據記錄器。下表是三次實驗的結果（小車撞向感應器的方向取為正）。',
    r'A student wants to verify that the impulse on an object equals its change in momentum, using: a trolley of mass 0.50 kg, a horizontal track, two light gates, a force sensor (fixed at the end of the track, with a spring in front of it) and a data logger. The table shows the results of three trials (the direction in which the trolley moves towards the sensor is taken as positive).',
    [P(3, 4, r'描述實驗步驟，包括如何得出小車的動量改變及衝量。', r'Describe the procedure, including how the change in momentum and the impulse are obtained.',
       r'把光閘放在感應器前，量度小車撞擊前及反彈後的速度（擋光片長度 $\div$ 擋光時間）(1)；動量改變 $=m(v-u)$ (1)；由數據記錄器的 $F$–$t$ 圖求線下面積得衝量，以不同的推動速率重複 (1)',
       r'Place a light gate in front of the sensor to measure the velocities before and after the collision (card length $\div$ time the beam is blocked) (1); change in momentum $=m(v-u)$ (1); the impulse is the area under the $F$–$t$ graph from the data logger; repeat with different launch speeds (1)', '1+1+1'),
     P(2, 3, r'計算第 1 次實驗的動量改變的量值，並判斷結果是否支持「衝量等於動量改變」。', r'Calculate the magnitude of the change in momentum in trial 1, and decide whether the result supports ‘impulse equals change in momentum’.',
       r'$0.50[0.80-(-0.60)]=0.70$ kg m s$^{-1}$ (1A)；與 0.69 N s 十分接近（相差約 1%），支持結論 (1)',
       r'$0.50[0.80-(-0.60)]=0.70$ kg m s$^{-1}$ (1A); very close to 0.69 N s (about 1% difference), so it supports the conclusion (1)', '1A+1'),
     P(1, 2, r'提出一項可令實驗更準確的改善方法。', r'Suggest one improvement that would make the experiment more accurate.',
       r'把路軌稍為傾斜以抵消摩擦／把光閘盡量放近感應器／每個速率重複數次取平均（任何一項）(1)',
       r'Tilt the track slightly to compensate for friction / place the light gate as close to the sensor as possible / repeat each trial and take the average (any one) (1)', '1')],
    **tabs([['次數', r'撞擊前速度 / m s$^{-1}$', r'反彈後速度 / m s$^{-1}$', r'$F$–$t$ 圖面積 / N s']] +
           [[str(i + 1), '$+%.2f$' % u, '$%.2f$' % v, '%.2f' % A] for i, (u, v, A) in enumerate(runs)],
           [['trial', r'velocity before / m s$^{-1}$', r'velocity after / m s$^{-1}$', r'area under $F$–$t$ graph / N s']] +
           [[str(i + 1), '$+%.2f$' % u, '$%.2f$' % v, '%.2f' % A] for i, (u, v, A) in enumerate(runs)])))

# ======================================================================
# force SQ（10）
# ======================================================================
# FS1
m, h = 0.060, 5.0
v = math.sqrt(2 * g * h)
dp = m * v
Ff, Fb = dp / 2.0e-3, dp / 50e-3
NUM.append((Fb, 0.06 * 9.9045 / 0.05))
Q.append(sq('force', 2,
    r'在「雞蛋撞地」比賽中，一隻質量為 0.060 kg 的雞蛋從 5.0 m 高處由靜止落下。若雞蛋所受的力超過 25 N，它便會破裂。下表列出雞蛋落在兩種表面上停下所需的時間（雞蛋不反彈）。空氣阻力可略去不計。' + GZ,
    r'In an ‘egg drop’ contest, an egg of mass 0.060 kg is released from rest at a height of 5.0 m. The egg breaks if the force on it exceeds 25 N. The table lists the time taken for the egg to stop on two surfaces (the egg does not bounce). Air resistance can be neglected. ' + GE,
    [P(1, 1, r'求雞蛋剛觸及表面時的速率。', r'Find the speed of the egg just as it reaches the surface.',
       r'$v=\sqrt{2(9.81)(5.0)}=%s$ m s$^{-1}$ (1A)' % sf(v), r'$v=\sqrt{2(9.81)(5.0)}=%s$ m s$^{-1}$ (1A)' % sf(v), '1A'),
     P(1, 1, r'求雞蛋停下時的動量改變的量值。', r'Find the magnitude of the change in momentum of the egg as it stops.',
       r'$0.060\times%s=%s$ kg m s$^{-1}$ (1A)' % (sf(v), sf(dp)), r'$0.060\times%s=%s$ kg m s$^{-1}$ (1A)' % (sf(v), sf(dp)), '1A'),
     P(2, 2, r'求雞蛋落在兩種表面上時，表面對雞蛋的平均力（略去雞蛋的重量）。', r'Find the average force exerted on the egg by each surface (neglect the weight of the egg).',
       r'硬地：$\dfrac{%s}{2.0\times10^{-3}}=%s$ N (1A)；發泡膠盒：$\dfrac{%s}{0.050}=%s$ N (1A)' % (sf(dp), sf(Ff), sf(dp), sf(Fb)),
       r'Hard floor: $\dfrac{%s}{2.0\times10^{-3}}=%s$ N (1A); foam-lined box: $\dfrac{%s}{0.050}=%s$ N (1A)' % (sf(dp), sf(Ff), sf(dp), sf(Fb)), '1A+1A'),
     P(2, 3, r'哪一隻雞蛋不會破裂？解釋發泡膠盒如何保護雞蛋。', r'Which egg will not break? Explain how the foam-lined box protects the egg.',
       r'落在發泡膠盒的雞蛋不會破裂（約 %s N $<$ 25 N）(1)；動量改變相同，但發泡膠被壓縮，延長了停下的時間，動量的變化率較小，力較小 (1)' % sf(Fb, 2),
       r'The egg landing in the foam-lined box will not break (about %s N $<$ 25 N) (1); the change in momentum is the same, but the foam is compressed and lengthens the stopping time, so the rate of change of momentum and hence the force are smaller (1)' % sf(Fb, 2), '1+1')],
    **tabs([['表面', '停下所需時間'], ['硬地', '2.0 ms'], ['發泡膠盒', '50 ms']],
           [['surface', 'time taken to stop'], ['hard floor', '2.0 ms'], ['foam-lined box', '50 ms']])))

# FS2
m, u = 60, 6.0
NUM.append((m * u / 0.30, 1200.0)); NUM.append((m * u / 0.050, 7200.0))
Q.append(sq('force', 1,
    r'一名質量為 60 kg 的跳遠運動員以 6.0 m s$^{-1}$ 的速率落入沙池，並在 0.30 s 內停下。若他落在硬地上，則會在 0.050 s 內停下。',
    r'A long jumper of mass 60 kg lands in a sand pit at a speed of 6.0 m s$^{-1}$ and stops within 0.30 s. If he landed on hard ground, he would stop within 0.050 s.',
    [P(1, 1, r'求運動員停下時的動量改變的量值。', r'Find the magnitude of the change in momentum of the jumper as he stops.',
       r'$60\times6.0=360$ kg m s$^{-1}$ (1A)', r'$60\times6.0=360$ kg m s$^{-1}$ (1A)', '1A'),
     P(2, 2, r'求運動員落在沙池及硬地上時所受的平均力。', r'Find the average force on the jumper when landing in the sand pit and on hard ground.',
       r'沙池：$\dfrac{360}{0.30}=1200$ N (1A)；硬地：$\dfrac{360}{0.050}=7200$ N (1A)',
       r'Sand pit: $\dfrac{360}{0.30}=1200$ N (1A); hard ground: $\dfrac{360}{0.050}=7200$ N (1A)', '1A+1A'),
     P(2, 3, r'用「力 $=$ 動量的變化率」解釋為何跳遠要落在沙池中。', r'Use ‘force $=$ rate of change of momentum’ to explain why long jumpers land in a sand pit.',
       r'沙會移開／下陷，延長停下所需的時間 (1)；動量改變相同，動量的變化率較小，所以作用於身體的力較小 (1)',
       r'The sand moves aside / gives way, lengthening the time taken to stop (1); the change in momentum is the same, so the rate of change of momentum and hence the force on the body are smaller (1)', '1+1')]))

# FS3
r3, v3 = 0.20, 40


def washer_fig(L):
    zh = L == 'zh'
    b = PIC
    b += r'\draw[thick,fill=gray!25] (0,-0.35) -- (1.1,-0.12) -- (1.1,0.12) -- (0,0.35) -- cycle;'
    b += r'\draw[thick] (-0.9,-0.12) rectangle (0,0.12);'
    b += r'\node[below,inner sep=4pt] at (0.4,-0.4) {%s};' % ('噴嘴' if zh else 'nozzle')
    b += r'\draw[line width=2.2pt,gray!60] (1.1,0) -- (4.6,0);'
    b += r'\draw[thick,-{Stealth[length=2.6mm]}] (1.9,0.35) -- (3.3,0.35) node[midway,above] {%s m s$^{-1}$};' % sf(v3, 2)
    b += r'\fill[gray!35] (4.6,-1.6) rectangle (4.85,1.6); \draw[thick] (4.6,-1.6) rectangle (4.85,1.6);'
    b += r'\node[above] at (4.72,1.6) {%s};' % ('車門' if zh else 'car door')
    b += r'\draw[gray!70,line width=1.2pt] (4.6,0) .. controls (4.35,0.3) and (4.35,0.7) .. (4.45,1.1);'
    b += r'\draw[gray!70,line width=1.2pt] (4.6,0) .. controls (4.35,-0.3) and (4.35,-0.7) .. (4.45,-1.1);'
    b += r'\node[left,font=\footnotesize,align=right] at (4.3,-1.05) {%s};' % ('水沿車門\\\\散開' if zh else 'water spreads\\\\along the door')
    return b + END


NUM.append((r3 * v3, 8.0))
Q.append(sq('force', 2,
    r'圖 1 顯示一部高壓清洗機的噴嘴把水柱水平射向一輛汽車的車門。每秒有 0.20 kg 的水以 40 m s$^{-1}$ 垂直撞向車門，然後沿車門表面散開（水在原來方向上的速度變為零）。',
    r'Figure 1 shows the nozzle of a pressure washer directing a horizontal jet of water at a car door. Each second, 0.20 kg of water hits the door perpendicularly at 40 m s$^{-1}$ and then spreads out along the surface of the door (the velocity of the water in its original direction becomes zero).',
    [P(2, 2, r'求水對車門的平均力。', r'Find the average force exerted by the water on the door.',
       r'每秒動量改變 $=0.20\times40$ (1M)；$F=8.0$ N (1A)', r'Change in momentum per second $=0.20\times40$ (1M); $F=8.0$ N (1A)', '1M+1A'),
     P(2, 2, r'使用者握着噴嘴時，感到噴嘴向後推手。解釋原因，並寫出這個力的大小（假設水在噴嘴內由靜止加速）。', r'When the user holds the nozzle, he feels the nozzle pushing back on his hand. Explain why and state the size of this force (assume the water is accelerated from rest inside the nozzle).',
       r'噴嘴每秒令 0.20 kg 水得到 40 m s$^{-1}$ 的速度，對水施 8.0 N 向前的力；由牛頓第三定律，水對噴嘴施 8.0 N 向後的力 (1)；約 8.0 N (1)',
       r'The nozzle gives 0.20 kg of water a velocity of 40 m s$^{-1}$ each second, exerting a forward force of 8.0 N on the water; by Newton’s third law the water pushes the nozzle backwards with 8.0 N (1); about 8.0 N (1)', '1+1'),
     P(2, 3, r'若改為把水柱射向一塊會令水沿原路反彈的硬板，水對硬板的力會較大還是較小？解釋你的答案。', r'If the jet were directed instead at a hard plate that made the water bounce straight back, would the force on the plate be larger or smaller? Explain your answer.',
       r'較大 (1)；水的速度反向，每秒的動量改變較大（大於 $0.20\times40$），所以力較大 (1)',
       r'Larger (1); the velocity of the water is reversed, so the change in momentum per second is larger (more than $0.20\times40$), giving a larger force (1)', '1+1')],
    **figs(washer_fig), **F1))

# FS4
M, vair, M2 = 1.2, 8.0, 0.30
W = M * g
rate = W / vair
v2 = (M + M2) * g / rate
NUM.append((v2, 8.0 * 1.5 / 1.2))
Q.append(sq('force', 3,
    r'一架質量為 1.2 kg 的航拍機在空中靜止懸停。它的螺旋槳把原本靜止的空氣以 8.0 m s$^{-1}$ 豎直向下推。' + GZ,
    r'A camera drone of mass 1.2 kg hovers at rest in the air. Its propellers push air, initially at rest, vertically downwards at 8.0 m s$^{-1}$. ' + GE,
    [P(2, 2, r'航拍機對空氣的向下力是多少？解釋你的答案。', r'What is the downward force exerted by the drone on the air? Explain your answer.',
       r'空氣對航拍機的向上力等於其重量（懸停，合力為零），由牛頓第三定律航拍機對空氣的力大小相同 (1)；$1.2\times9.81=%s$ N (1A)' % sf(W),
       r'The upward force of the air on the drone equals its weight (hovering, zero net force); by Newton’s third law the drone exerts a force of the same size on the air (1); $1.2\times9.81=%s$ N (1A)' % sf(W), '1+1A'),
     P(2, 2, r'求每秒被推下的空氣質量。', r'Find the mass of air pushed down per second.',
       r'$%s=\dfrac{\Delta m}{\Delta t}(8.0)$ (1M)，$\dfrac{\Delta m}{\Delta t}=%s$ kg s$^{-1}$ (1A)' % (sf(W), sf(rate)),
       r'$%s=\dfrac{\Delta m}{\Delta t}(8.0)$ (1M), $\dfrac{\Delta m}{\Delta t}=%s$ kg s$^{-1}$ (1A)' % (sf(W), sf(rate)), '1M+1A'),
     P(2, 3, r'航拍機吊起一個 0.30 kg 的包裹後仍然懸停。若每秒被推下的空氣質量與 (b) 相同，空氣被推下的速率需要是多少？', r'The drone lifts a parcel of 0.30 kg and still hovers. If the mass of air pushed down per second is the same as in (b), what must the speed of the air pushed down be?',
       r'$(1.2+0.30)(9.81)=%s\,v$ (1M)，$v=%s$ m s$^{-1}$ (1A)' % (sf(rate), sf(v2)),
       r'$(1.2+0.30)(9.81)=%s\,v$ (1M), $v=%s$ m s$^{-1}$ (1A)' % (sf(rate), sf(v2)), '1M+1A')]))

# FS5
m, u, t = 2.0e4, 1.5, 2.5
NUM.append((m * u / t, 1.2e4))
Q.append(sq('force', 1,
    r'一卡質量為 $2.0\times10^{4}$ kg 的火車車卡以 1.5 m s$^{-1}$ 駛向路軌盡頭，撞上裝有彈簧的緩衝器後在 2.5 s 內停下。',
    r'A railway wagon of mass $2.0\times10^{4}$ kg moves at 1.5 m s$^{-1}$ towards the end of the track. It hits the spring buffers and stops within 2.5 s.',
    [P(1, 1, r'求車卡的動量改變的量值。', r'Find the magnitude of the change in momentum of the wagon.',
       r'$2.0\times10^{4}\times1.5=3.0\times10^{4}$ kg m s$^{-1}$ (1A)', r'$2.0\times10^{4}\times1.5=3.0\times10^{4}$ kg m s$^{-1}$ (1A)', '1A'),
     P(2, 2, r'求緩衝器對車卡的平均力。', r'Find the average force exerted by the buffers on the wagon.',
       r'$F=\dfrac{3.0\times10^{4}}{2.5}$ (1M) $=1.2\times10^{4}$ N (1A)', r'$F=\dfrac{3.0\times10^{4}}{2.5}$ (1M) $=1.2\times10^{4}$ N (1A)', '1M+1A'),
     P(2, 3, r'解釋為何緩衝器內要裝彈簧，而不是一塊堅硬的鋼塊。', r'Explain why the buffers contain springs rather than a rigid steel block.',
       r'彈簧被壓縮，延長了車卡停下所需的時間 (1)；動量改變相同，動量的變化率較小，所以作用力較小，減少對車卡及乘客／貨物的損害 (1)',
       r'The springs are compressed, lengthening the time taken for the wagon to stop (1); for the same change in momentum the rate of change of momentum is smaller, so the force is smaller, reducing damage to the wagon and its contents (1)', '1+1')]))

# FS6
m = 1250
JP = 0.5 * 500e3 * 0.06
JQ = 0.5 * 150e3 * 0.20
NUM.append((JP, 15000.0)); NUM.append((JQ, 15000.0)); NUM.append((JP / m, 12.0))
Q.append(sq('force', 2,
    r'在兩次撞擊測試中，同一型號、質量為 1250 kg 的汽車以相同速率正面撞向固定的障礙物並停下。P 車沒有撞擊緩衝區（俗稱「潰縮區」），Q 車有撞擊緩衝區。圖 1 顯示兩次撞擊中障礙物對汽車的力 $F$ 隨時間 $t$ 的變化。',
    r'In two crash tests, cars of the same model and mass 1250 kg crash head-on into a fixed barrier at the same speed and stop. Car P has no crumple zone and car Q has a crumple zone. Figure 1 shows how the force $F$ exerted by the barrier on the car varies with time $t$ in the two crashes.',
    [P(2, 2, r'由 P 的線圖求障礙物給予汽車的衝量，並由此求汽車撞擊前的速率。', r'From the graph for P, find the impulse given to the car by the barrier, and hence find the speed of the car before the crash.',
       r'$\frac12(500\times10^{3})(0.060)=1.5\times10^{4}$ N s (1A)；$u=\dfrac{1.5\times10^{4}}{1250}=12$ m s$^{-1}$ (1A)',
       r'$\frac12(500\times10^{3})(0.060)=1.5\times10^{4}$ N s (1A); $u=\dfrac{1.5\times10^{4}}{1250}=12$ m s$^{-1}$ (1A)', '1A+1A'),
     P(1, 2, r'證明 Q 的線圖下的面積與 P 的相同，並解釋為何必定如此。', r'Show that the area under the graph for Q is the same as that for P, and explain why this must be so.',
       r'$\frac12(150\times10^{3})(0.20)=1.5\times10^{4}$ N s；兩車的動量改變相同 (1)',
       r'$\frac12(150\times10^{3})(0.20)=1.5\times10^{4}$ N s; both cars have the same change in momentum (1)', '1'),
     P(2, 2, r'求兩次撞擊中障礙物對汽車的平均力。', r'Find the average force exerted by the barrier on the car in each crash.',
       r'P：$\dfrac{1.5\times10^{4}}{0.060}=2.5\times10^{5}$ N (1A)；Q：$\dfrac{1.5\times10^{4}}{0.20}=7.5\times10^{4}$ N (1A)',
       r'P: $\dfrac{1.5\times10^{4}}{0.060}=2.5\times10^{5}$ N (1A); Q: $\dfrac{1.5\times10^{4}}{0.20}=7.5\times10^{4}$ N (1A)', '1A+1A'),
     P(2, 3, r'解釋撞擊緩衝區如何保護車內乘客。', r'Explain how the crumple zone protects the passengers in the car.',
       r'緩衝區在撞擊時塌陷，延長了汽車（及乘客）停下的時間 (1)；動量改變不變，動量的變化率較小，乘客所受的力較小 (1)',
       r'The crumple zone collapses during the crash, lengthening the time for the car (and passengers) to stop (1); with the same change in momentum the rate of change of momentum is smaller, so the force on the passengers is smaller (1)', '1+1')],
    fig=graph([([(0, 0), (0.03, 500), (0.06, 0)], 'very thick', 'P', (0.03, 500, 'right')),
               ([(0, 0), (0.10, 150), (0.20, 0)], 'very thick,dashed', 'Q', (0.12, 120, 'above right'))],
              0.24, 550, 12, 11, (2, 0.04), (2, 100), ylab=r'$F$ / kN'), **F1))

# FS7
r7, v7 = 40, 1.5
NUM.append((r7 * v7, 60.0)); NUM.append((r7 * v7 * v7, 90.0)); NUM.append((0.5 * r7 * v7 ** 2, 45.0))
Q.append(sq('force', 3,
    r'在一個貨倉，沙由漏斗豎直落在一條以 1.5 m s$^{-1}$ 勻速水平移動的輸送帶上，每秒有 40 kg 的沙落在帶上。沙落下時沒有水平速度，並很快以輸送帶的速率一同移動。略去輸送帶機件的摩擦。',
    r'In a warehouse, sand falls vertically from a hopper onto a conveyor belt moving horizontally at a constant 1.5 m s$^{-1}$. 40 kg of sand lands on the belt each second. The sand has no horizontal velocity when it lands and soon moves with the belt. Neglect friction in the belt’s machinery.',
    [P(2, 2, r'求要保持輸送帶勻速所需的水平力。', r'Find the horizontal force needed to keep the belt moving at constant speed.',
       r'每秒水平動量的增加 $=40\times1.5$ (1M)；$F=60$ N (1A)', r'Horizontal momentum gained per second $=40\times1.5$ (1M); $F=60$ N (1A)', '1M+1A'),
     P(1, 1, r'求驅動輸送帶所需的功率。', r'Find the power needed to drive the belt.',
       r'$P=Fv=60\times1.5=90$ W (1A)', r'$P=Fv=60\times1.5=90$ W (1A)', '1A'),
     P(1, 1, r'求每秒沙所得的動能。', r'Find the kinetic energy gained by the sand per second.',
       r'$\frac12(40)(1.5)^2=45$ J (1A)', r'$\frac12(40)(1.5)^2=45$ J (1A)', '1A'),
     P(1, 2, r'解釋為何 (b) 與 (c) 的答案不同。', r'Explain why the answers to (b) and (c) are different.',
       r'沙剛落在帶上時相對輸送帶滑動，摩擦力把一半輸入的能量轉為內能（熱）(1)',
       r'When the sand first lands it slides relative to the belt; friction converts half of the energy input into internal energy (heat) (1)', '1')]))

# FS8
m, h = 0.18, 1.5
v = math.sqrt(2 * g * h)
dp = m * v
tt = [1.2e-3, 3.0e-3, 7.5e-3]
Fs = [dp / x for x in tt]
NUM.append((Fs[0] / Fs[2], 6.25))
Q.append(sq('force', 2,
    r'一間手機殼公司進行跌落測試：把一部質量為 0.18 kg 的手機從 1.5 m 高處由靜止放下，讓它跌在硬地上並停下（不反彈）。下表列出三種情況下手機停下所需的時間。空氣阻力及撞擊期間手機的重量可略去不計。' + GZ,
    r'A phone-case company carries out drop tests: a mobile phone of mass 0.18 kg is released from rest at a height of 1.5 m, falls onto a hard floor and stops (without bouncing). The table lists the time taken for the phone to stop in three cases. Air resistance and the weight of the phone during the impact can be neglected. ' + GE,
    [P(2, 2, r'求手機剛撞地時的動量。', r'Find the momentum of the phone just as it hits the floor.',
       r'$v=\sqrt{2(9.81)(1.5)}=%s$ m s$^{-1}$ (1M)；$p=0.18\times%s=%s$ kg m s$^{-1}$ (1A)' % (sf(v), sf(v), sf(dp)),
       r'$v=\sqrt{2(9.81)(1.5)}=%s$ m s$^{-1}$ (1M); $p=0.18\times%s=%s$ kg m s$^{-1}$ (1A)' % (sf(v), sf(v), sf(dp)), '1M+1A'),
     P(2, 2, r'求沒有手機殼時地面對手機的平均力。', r'Find the average force exerted by the floor on the phone without a case.',
       r'$F=\dfrac{%s}{1.2\times10^{-3}}$ (1M) $=%s$ N (1A)' % (sf(dp), sf(Fs[0])), r'$F=\dfrac{%s}{1.2\times10^{-3}}$ (1M) $=%s$ N (1A)' % (sf(dp), sf(Fs[0])), '1M+1A'),
     P(2, 3, r'沒有手機殼時的平均力是套上氣墊手機殼時的多少倍？為何氣墊手機殼的保護效果最好？', r'How many times is the average force without a case compared with that with the air-cushion case? Why does the air-cushion case give the best protection?',
       r'$\dfrac{7.5}{1.2}=%s$ 倍 (1A)；它令停下的時間最長，動量改變相同，動量的變化率最小 (1)' % sf(Fs[0] / Fs[2]),
       r'$\dfrac{7.5}{1.2}=%s$ times (1A); it gives the longest stopping time, so for the same change in momentum the rate of change of momentum is the smallest (1)' % sf(Fs[0] / Fs[2]), '1A+1')],
    **tabs([['情況', '停下所需時間'], ['沒有手機殼', '1.2 ms'], ['矽膠手機殼', '3.0 ms'], ['氣墊手機殼', '7.5 ms']],
           [['case', 'time taken to stop'], ['no case', '1.2 ms'], ['silicone case', '3.0 ms'], ['air-cushion case', '7.5 ms']])))

# FS9
m, u = 0.16, 30
dp = m * u
t1, t2 = 2 * 0.30 / u, 2 * 0.050 / u
NUM.append((dp / t1, 240.0)); NUM.append((dp / t2, 1440.0))
Q.append(sq('force', 2,
    r'一名板球外野手接住一個質量為 0.16 kg、以 30 m s$^{-1}$ 水平飛來的板球。他接球時雙手隨球向後移動 0.30 m，令球停下。假設球勻減速。',
    r'A cricket fielder catches a ball of mass 0.16 kg moving horizontally at 30 m s$^{-1}$. As he catches it, his hands move back 0.30 m with the ball, bringing it to rest. Assume the ball decelerates uniformly.',
    [P(1, 1, r'求球的動量改變的量值。', r'Find the magnitude of the change in momentum of the ball.',
       r'$0.16\times30=4.8$ kg m s$^{-1}$ (1A)', r'$0.16\times30=4.8$ kg m s$^{-1}$ (1A)', '1A'),
     P(2, 2, r'求球停下所需的時間。', r'Find the time taken for the ball to stop.',
       r'$0.30=\frac12(30+0)t$ (1M)，$t=0.020$ s (1A)', r'$0.30=\frac12(30+0)t$ (1M), $t=0.020$ s (1A)', '1M+1A'),
     P(2, 2, r'求手對球的平均力。若他的雙手只向後移動 0.050 m，平均力又是多少？', r'Find the average force exerted by the hands on the ball. What would the average force be if his hands moved back by only 0.050 m?',
       r'$\dfrac{4.8}{0.020}=240$ N (1A)；$t=\dfrac{2(0.050)}{30}$，$F=%s$ N (1A)' % sf(dp / t2),
       r'$\dfrac{4.8}{0.020}=240$ N (1A); $t=\dfrac{2(0.050)}{30}$, $F=%s$ N (1A)' % sf(dp / t2), '1A+1A'),
     P(1, 2, r'由此解釋接球時雙手隨球後移的好處。', r'Hence explain the advantage of moving the hands back with the ball when catching it.',
       r'雙手後移的距離較長，停下的時間較長，動量的變化率較小，手所受的力較小，較不易受傷 (1)',
       r'Moving the hands back further makes the stopping time longer, so the rate of change of momentum and the force on the hands are smaller, reducing the risk of injury (1)', '1')]))

# FS10
m, u, v, t = 0.43, 15, 10, 0.025
dp = m * (u + v)
NUM.append((dp / t, 430.0))
Q.append(sq('force', 1,
    r'一個質量為 0.43 kg 的足球以 15 m s$^{-1}$ 水平飛向一名球員，球員以頭把球沿原路頂回，球離開時的速率為 10 m s$^{-1}$。頭與球的接觸時間為 0.025 s。',
    r'A football of mass 0.43 kg flies horizontally towards a player at 15 m s$^{-1}$. The player heads the ball straight back and it leaves at 10 m s$^{-1}$. The contact time between the head and the ball is 0.025 s.',
    [P(2, 2, r'求足球的動量改變的量值。', r'Find the magnitude of the change in momentum of the ball.',
       r'$0.43[10-(-15)]$ (1M) $=%s$ kg m s$^{-1}$ (1A)' % sf(dp), r'$0.43[10-(-15)]$ (1M) $=%s$ kg m s$^{-1}$ (1A)' % sf(dp), '1M+1A'),
     P(2, 2, r'求球員的頭對足球的平均力。', r'Find the average force exerted by the player’s head on the ball.',
       r'$F=\dfrac{%s}{0.025}$ (1M) $=%s$ N (1A)' % (sf(dp), sf(dp / t)), r'$F=\dfrac{%s}{0.025}$ (1M) $=%s$ N (1A)' % (sf(dp), sf(dp / t)), '1M+1A'),
     P(1, 1, r'足球對球員的頭的平均力是多少？', r'What is the average force exerted by the ball on the player’s head?',
       r'%s N，方向相反（牛頓第三定律）(1)' % sf(dp / t), r'%s N in the opposite direction (Newton’s third law) (1)' % sf(dp / t), '1')]))

# ======================================================================
# impulse S（13）
# ======================================================================
# IT1
Q.append(s('impulse', 1, 2, 2,
    r'一名小孩以 30 N 的水平恆力拉一架雪橇，歷時 0.25 s。求這個力給予雪橇的衝量。',
    r'A child pulls a sledge with a constant horizontal force of 30 N for 0.25 s. Find the impulse given to the sledge by this force.',
    r'衝量 $=Ft=30\times0.25$ (1M) $=7.5$ N s (1A)', r'Impulse $=Ft=30\times0.25$ (1M) $=7.5$ N s (1A)'))

# IT2
Q.append(s('impulse', 1, 2, 2,
    r'一個質量為 0.40 kg 的足球原本靜止，被踢出後以 15 m s$^{-1}$ 運動。求腳給予足球的衝量。',
    r'A football of mass 0.40 kg, initially at rest, moves at 15 m s$^{-1}$ after being kicked. Find the impulse given to the football by the foot.',
    r'衝量 $=\Delta p=0.40\times15-0$ (1M) $=6.0$ N s (1A)', r'Impulse $=\Delta p=0.40\times15-0$ (1M) $=6.0$ N s (1A)'))

# IT3
NUM.append((0.5 * 30 * 0.020, 0.30))
Q.append(s('impulse', 1, 2, 2,
    r'一名學生用腳踢毽子。圖中的線圖顯示腳對毽子的力 $F$ 隨時間 $t$ 的變化。求腳給予毽子的衝量。',
    r'A student kicks a shuttlecock (jianzi) with her foot. The graph shows how the force $F$ exerted by the foot on the shuttlecock varies with time $t$. Find the impulse given to the shuttlecock by the foot.',
    r'衝量 $=$ 面積 $=\frac12(30)(20\times10^{-3})$ (1M) $=0.30$ N s (1A)', r'Impulse $=$ area $=\frac12(30)(20\times10^{-3})$ (1M) $=0.30$ N s (1A)',
    fig=graph([([(0, 0), (10, 30), (20, 0)], 'very thick')], 24, 35, 12, 7, (2, 4), (2, 10), xlab=r'$t$ / ms')))

# IT4
NUM.append(((0.60 * 1.0 + 2.4) / 0.60, 5.0))
Q.append(s('impulse', 1, 2, 2,
    r'一架質量為 0.60 kg 的小車以 1.0 m s$^{-1}$ 在光滑水平路軌上運動。一個沿運動方向的力給予小車 2.4 N s 的衝量。求小車最後的速率。',
    r'A trolley of mass 0.60 kg moves at 1.0 m s$^{-1}$ on a smooth horizontal track. A force in the direction of motion gives the trolley an impulse of 2.4 N s. Find the final speed of the trolley.',
    r'$0.60v=0.60(1.0)+2.4$ (1M)，$v=5.0$ m s$^{-1}$ (1A)', r'$0.60v=0.60(1.0)+2.4$ (1M), $v=5.0$ m s$^{-1}$ (1A)'))

# IT5
NUM.append((0.15 * (20 + 12), 4.8))
Q.append(s('impulse', 2, 2, 2,
    r'一個質量為 0.15 kg 的球以 20 m s$^{-1}$ 垂直撞向一塊豎直木板，然後以 12 m s$^{-1}$ 沿原路反彈。求木板給予球的衝量的量值。',
    r'A ball of mass 0.15 kg hits a vertical wooden board perpendicularly at 20 m s$^{-1}$ and rebounds along its original path at 12 m s$^{-1}$. Find the magnitude of the impulse on the ball from the board.',
    r'取反彈方向為正：$\Delta p=0.15[12-(-20)]$ (1M) $=4.8$ N s (1A)', r'Taking the rebound direction as positive: $\Delta p=0.15[12-(-20)]$ (1M) $=4.8$ N s (1A)'))

# IT6
J = 0.5 * 40 * 1 + 40 * 2 + 0.5 * 40 * 1
NUM.append((J / 20, 6.0))
Q.append(s('impulse', 2, 3, 3,
    r'一個質量為 20 kg 的木箱原本靜止於光滑水平地面上。一部電動絞車以水平繩拉木箱，拉力 $F$ 隨時間 $t$ 的變化如圖所示。求 $t=4.0$ s 時木箱的速率。',
    r'A crate of mass 20 kg is initially at rest on a smooth horizontal floor. An electric winch pulls the crate with a horizontal rope, and the pull $F$ varies with time $t$ as shown. Find the speed of the crate at $t=4.0$ s.',
    r'面積 $=\frac12(40)(1.0)+40(2.0)+\frac12(40)(1.0)$ (1M) $=120$ N s (1A)；$v=\dfrac{120}{20}=6.0$ m s$^{-1}$ (1A)',
    r'Area $=\frac12(40)(1.0)+40(2.0)+\frac12(40)(1.0)$ (1M) $=120$ N s (1A); $v=\dfrac{120}{20}=6.0$ m s$^{-1}$ (1A)',
    fig=graph([([(0, 0), (1, 40), (3, 40), (4, 0)], 'very thick')], 5, 50, 10, 5, (2, 1), (1, 10))))

# IT7
NUM.append((1200 * 3.0 / 600, 6.0))
Q.append(s('impulse', 2, 2, 2,
    r'一艘質量為 1200 kg 的快艇所受的合力恆為 600 N，方向與運動方向相同。快艇的速率要多久才可由 2.0 m s$^{-1}$ 增至 5.0 m s$^{-1}$？',
    r'A speedboat of mass 1200 kg experiences a constant net force of 600 N in its direction of motion. How long does it take for its speed to increase from 2.0 m s$^{-1}$ to 5.0 m s$^{-1}$?',
    r'$600t=1200(5.0-2.0)$ (1M)，$t=6.0$ s (1A)', r'$600t=1200(5.0-2.0)$ (1M), $t=6.0$ s (1A)'))

# IT8
NUM.append(((5 * 2 - 5 * 1) / 0.50, 10.0))
Q.append(s('impulse', 2, 3, 3,
    r'一架質量為 0.50 kg 的小車原本靜止於光滑水平路軌上。一個水平力作用於小車，力 $F$ 隨時間 $t$ 的變化如圖所示（取向右為正）。求小車在 $t=3.0$ s 時的速度。',
    r'A trolley of mass 0.50 kg is initially at rest on a smooth horizontal track. A horizontal force acts on it, and the force $F$ varies with time $t$ as shown (rightwards is taken as positive). Find the velocity of the trolley at $t=3.0$ s.',
    r'總衝量 $=5.0(2.0)-5.0(1.0)$ (1M) $=5.0$ N s (1A)；$v=\dfrac{5.0}{0.50}=+10$ m s$^{-1}$（向右）(1A)',
    r'Total impulse $=5.0(2.0)-5.0(1.0)$ (1M) $=5.0$ N s (1A); $v=\dfrac{5.0}{0.50}=+10$ m s$^{-1}$ (to the right) (1A)',
    fig=graph([([(0, 0), (0, 5), (2, 5), (2, -5), (3, -5), (3, 0)], 'very thick')], 4, 6, 8, 6, (2, 1), (2, 2), nneg=6)))

# IT9
v = math.sqrt(2 * g * 0.80)
NUM.append((0.30 * v, 0.30 * 3.9618))
Q.append(s('impulse', 2, 2, 3,
    r'一團質量為 0.30 kg 的黏土從 0.80 m 高處由靜止落下，撞地後黏在地上。求地面給予黏土的衝量的量值（空氣阻力及撞擊期間的重量可略去不計）。' + GZ,
    r'A lump of clay of mass 0.30 kg is released from rest at a height of 0.80 m. It hits the ground and sticks to it. Find the magnitude of the impulse on the clay from the ground (air resistance and the weight during the impact can be neglected). ' + GE,
    r'$v=\sqrt{2(9.81)(0.80)}=%s$ m s$^{-1}$ (1M)；衝量 $=0.30\times%s=%s$ N s (1A)' % (sf(v), sf(v), sf(0.3 * v)),
    r'$v=\sqrt{2(9.81)(0.80)}=%s$ m s$^{-1}$ (1M); impulse $=0.30\times%s=%s$ N s (1A)' % (sf(v), sf(v), sf(0.3 * v))))

# IT10
NUM.append((70 * (6.0 - 2.0) / 8.0, 35.0))
Q.append(s('impulse', 2, 3, 3,
    r'一名質量為 70 kg 的滾軸溜冰者停止用力後，在水平地面上滑行，速率在 8.0 s 內由 6.0 m s$^{-1}$ 均勻地減至 2.0 m s$^{-1}$。求阻力給予溜冰者的衝量，以及平均阻力。',
    r'A roller skater of mass 70 kg stops pushing and glides on level ground. Her speed decreases uniformly from 6.0 m s$^{-1}$ to 2.0 m s$^{-1}$ in 8.0 s. Find the impulse given to her by the resistive force, and the average resistive force.',
    r'衝量 $=70(2.0-6.0)$ (1M) $=-280$ N s（與運動方向相反）(1A)；$F=\dfrac{280}{8.0}=35$ N (1A)',
    r'Impulse $=70(2.0-6.0)$ (1M) $=-280$ N s (opposite to the motion) (1A); $F=\dfrac{280}{8.0}=35$ N (1A)'))

# IT11
J = 2 * 30 * 0.12 / math.pi
NUM.append((J, 2.2918))
Q.append(s('impulse', 2, 3, 3,
    r'一個質量為 0.45 kg 的足球原本靜止，被踢出時腳對球的力 $F$ 隨時間 $t$ 的變化如圖所示。估算腳給予足球的衝量，並由此求足球被踢出後的速率。',
    r'A football of mass 0.45 kg is initially at rest. When it is kicked, the force $F$ exerted by the foot on the ball varies with time $t$ as shown. Estimate the impulse given to the ball by the foot, and hence find the speed of the ball after the kick.',
    r'每格 $=0.01\times5=0.05$ N s，曲線下約 46 格 (1M)；衝量 $\approx%s$ N s（接受 2.2–2.4 N s）(1A)；$v=\dfrac{%s}{0.45}\approx%s$ m s$^{-1}$ (1A)' % (sf(J, 2), sf(J, 2), sf(J / 0.45, 2)),
    r'Each square $=0.01\times5=0.05$ N s; about 46 squares under the curve (1M); impulse $\approx%s$ N s (accept 2.2–2.4 N s) (1A); $v=\dfrac{%s}{0.45}\approx%s$ m s$^{-1}$ (1A)' % (sf(J, 2), sf(J, 2), sf(J / 0.45, 2)),
    fig=graph([(halfsine(0.12, 30), 'very thick')], 0.14, 40, 14, 8, (2, 0.02), (2, 10))))

# IT12
m, u, F, t = 0.25, 8.0, 150, 0.020
v = F * t / m - u
NUM.append((v, 4.0))
Q.append(s('impulse', 3, 3, 3,
    r'一個質量為 0.25 kg 的球以 8.0 m s$^{-1}$ 垂直撞向一幅牆，然後沿原路反彈。牆對球的平均力為 150 N，接觸時間為 0.020 s。求球反彈時的速率。',
    r'A ball of mass 0.25 kg hits a wall perpendicularly at 8.0 m s$^{-1}$ and rebounds along its original path. The average force exerted by the wall on the ball is 150 N and the contact time is 0.020 s. Find the speed of the ball as it rebounds.',
    r'衝量 $=150\times0.020=3.0$ N s (1A)；取反彈方向為正：$0.25v-0.25(-8.0)=3.0$ (1M)，$v=4.0$ m s$^{-1}$ (1A)',
    r'Impulse $=150\times0.020=3.0$ N s (1A); taking the rebound direction as positive: $0.25v-0.25(-8.0)=3.0$ (1M), $v=4.0$ m s$^{-1}$ (1A)'))

# IT13
m, F, t = 60, 1200, 0.30
v = (F - m * g) * t / m
NUM.append((v, (1200 - 588.6) * 0.3 / 60))
Q.append(s('impulse', 3, 3, 3,
    r'一名質量為 60 kg 的學生由靜止站立開始豎直起跳。起跳期間地面對他的向上的力恆為 1200 N，歷時 0.30 s。求他離地時的速率。' + GZ,
    r'A student of mass 60 kg jumps vertically from standing at rest. During the take-off the ground exerts a constant upward force of 1200 N on him for 0.30 s. Find his speed as he leaves the ground. ' + GE,
    r'合力 $=1200-60(9.81)=%s$ N (1M)；合衝量 $=%s\times0.30=60v$ (1M)；$v=%s$ m s$^{-1}$ (1A)' % (sf(F - m * g), sf(F - m * g), sf(v)),
    r'Net force $=1200-60(9.81)=%s$ N (1M); net impulse $=%s\times0.30=60v$ (1M); $v=%s$ m s$^{-1}$ (1A)' % (sf(F - m * g), sf(F - m * g), sf(v))))

# ======================================================================
# force S（7）
# ======================================================================
# FT1
Q.append(s('force', 1, 2, 2,
    r'一個質量為 1.2 kg 的實心球原本靜止，被一名學生推出，在 0.050 s 內速率增至 10 m s$^{-1}$。求學生對球的平均力。',
    r'A medicine ball of mass 1.2 kg, initially at rest, is pushed by a student and reaches a speed of 10 m s$^{-1}$ in 0.050 s. Find the average force exerted by the student on the ball.',
    r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{1.2\times10}{0.050}$ (1M) $=240$ N (1A)', r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{1.2\times10}{0.050}$ (1M) $=240$ N (1A)'))

# FT2
Q.append(s('force', 1, 2, 2,
    r'一輛質量為 1000 kg 的汽車以 25 m s$^{-1}$ 行駛，剎車後在 5.0 s 內停下。求汽車所受的平均剎車力。',
    r'A car of mass 1000 kg travelling at 25 m s$^{-1}$ brakes and stops within 5.0 s. Find the average braking force on the car.',
    r'$F=\dfrac{1000\times25}{5.0}$ (1M) $=5000$ N (1A)', r'$F=\dfrac{1000\times25}{5.0}$ (1M) $=5000$ N (1A)'))

# FT3
Q.append(s('force', 2, 2, 2,
    r'一條花灑喉每秒噴出 0.50 kg 的水，水以 12 m s$^{-1}$ 水平射向一塊豎直的玻璃，撞上玻璃後沿玻璃流下（水平速度變為零）。求水對玻璃的平均力。',
    r'A garden hose sprays 0.50 kg of water per second. The water hits a vertical glass panel horizontally at 12 m s$^{-1}$ and then runs down the glass (its horizontal velocity becomes zero). Find the average force exerted by the water on the glass.',
    r'每秒動量改變 $=0.50\times12$ (1M)；$F=6.0$ N (1A)', r'Change in momentum per second $=0.50\times12$ (1M); $F=6.0$ N (1A)'))

# FT4
NUM.append((0.060 * 30 / 4.0e-3, 450.0))
Q.append(s('force', 2, 2, 2,
    r'一個質量為 0.060 kg 的網球以 18 m s$^{-1}$ 垂直撞向牆，然後以 12 m s$^{-1}$ 沿原路反彈，接觸時間為 4.0 ms。求牆對球的平均力。',
    r'A tennis ball of mass 0.060 kg hits a wall perpendicularly at 18 m s$^{-1}$ and rebounds along its original path at 12 m s$^{-1}$. The contact time is 4.0 ms. Find the average force exerted by the wall on the ball.',
    r'$\Delta p=0.060[12-(-18)]=1.8$ kg m s$^{-1}$ (1M)；$F=\dfrac{1.8}{4.0\times10^{-3}}=450$ N (1A)',
    r'$\Delta p=0.060[12-(-18)]=1.8$ kg m s$^{-1}$ (1M); $F=\dfrac{1.8}{4.0\times10^{-3}}=450$ N (1A)'))

# FT5
Q.append(s('force', 2, 3, 3,
    r'一件質量為 2.0 kg 的物體沿直線運動，它的動量在 1.5 s 內由 3.0 kg m s$^{-1}$ 均勻地增至 9.0 kg m s$^{-1}$。求物體所受的合力及它的加速度。',
    r'An object of mass 2.0 kg moves along a straight line. Its momentum increases uniformly from 3.0 kg m s$^{-1}$ to 9.0 kg m s$^{-1}$ in 1.5 s. Find the net force on the object and its acceleration.',
    r'$F=\dfrac{9.0-3.0}{1.5}$ (1M) $=4.0$ N (1A)；$a=\dfrac{4.0}{2.0}=2.0$ m s$^{-2}$ (1A)',
    r'$F=\dfrac{9.0-3.0}{1.5}$ (1M) $=4.0$ N (1A); $a=\dfrac{4.0}{2.0}=2.0$ m s$^{-2}$ (1A)'))

# FT6
NUM.append((50 * (600 - 200), 2.0e4))
Q.append(s('force', 3, 2, 3,
    r'一架飛機的噴射引擎每秒吸入 50 kg 空氣。空氣以 200 m s$^{-1}$ 進入引擎，以 600 m s$^{-1}$ 向後噴出（兩者均相對於引擎）。略去燃料的質量，求引擎對飛機的推力。',
    r'The jet engine of an aircraft takes in 50 kg of air per second. The air enters the engine at 200 m s$^{-1}$ and is ejected backwards at 600 m s$^{-1}$ (both relative to the engine). Neglecting the mass of the fuel, find the thrust of the engine on the aircraft.',
    r'引擎對空氣的力 $=\dfrac{\Delta m}{\Delta t}(v-u)=50(600-200)$ (1M) $=2.0\times10^{4}$ N；由牛頓第三定律，推力 $=2.0\times10^{4}$ N，向前 (1A)',
    r'Force of the engine on the air $=\dfrac{\Delta m}{\Delta t}(v-u)=50(600-200)$ (1M) $=2.0\times10^{4}$ N; by Newton’s third law the thrust $=2.0\times10^{4}$ N, forwards (1A)'))

# FT7
m, h, d = 50, 1.2, 0.40
v = math.sqrt(2 * g * h)
t = 2 * d / v
Fn = m * v / t + m * g
NUM.append((Fn, m * g * (h + d) / d))
Q.append(s('force', 3, 3, 4,
    r'一名質量為 50 kg 的學生從 1.2 m 高的平台跳下，豎直着地後屈膝，令身體再下降 0.40 m 才停下。假設着地後身體勻減速，求地面對學生的平均力。' + GZ,
    r'A student of mass 50 kg jumps down from a platform 1.2 m high. He lands vertically and bends his knees so that his body moves down a further 0.40 m before stopping. Assuming his body decelerates uniformly after landing, find the average force exerted by the ground on him. ' + GE,
    r'着地速率 $=\sqrt{2(9.81)(1.2)}=%s$ m s$^{-1}$；停下時間 $t=\dfrac{2(0.40)}{%s}=%s$ s (1M)；$F-mg=\dfrac{50\times%s}{%s}=%s$ N (1M)；$F=%s$ N (1A)' % (sf(v), sf(v), sf(t), sf(v), sf(t), sf(m * v / t), sf(Fn)),
    r'Landing speed $=\sqrt{2(9.81)(1.2)}=%s$ m s$^{-1}$; stopping time $t=\dfrac{2(0.40)}{%s}=%s$ s (1M); $F-mg=\dfrac{50\times%s}{%s}=%s$ N (1M); $F=%s$ N (1A)' % (sf(v), sf(v), sf(t), sf(v), sf(t), sf(m * v / t), sf(Fn))))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('impulse', 'MC'): 33, ('impulse', 'SQ'): 20, ('impulse', 'S'): 13,
                           ('force', 'MC'): 17, ('force', 'SQ'): 10, ('force', 'S'): 7}), cnt
    for opts, correct, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == correct, (opts, correct, letter)
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        txt = repr(q)
        assert '<W' not in txt and '<C>' not in txt, i
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        elif q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, i
    for a, b in NUM:
        assert abs(a - b) <= 1e-3 * max(1.0, abs(b)), (a, b)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs_n = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    assert sqf >= 15, sqf
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs_n, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
