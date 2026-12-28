# B8 新題：平拋運動（批次 B8-b2）—— 以求時間、射程及初速的計算為主
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次無溫度計／燈泡圖）

TOPICS = {'horiz': {'zh': '平拋運動', 'en': 'Horizontal projection'}}
TP = 'horiz'
G = 9.81
GZ = r'忽略空氣阻力，取 $g=9.81$ m s$^{-2}$。'
GE = r'Neglect air resistance and take $g=9.81$ m s$^{-2}$.'


# ---------------- 數字格式（四捨五入） ----------------
def f(x, n=3):
    """x 取 n 位有效數字（ROUND_HALF_UP，保留尾 0）。"""
    if x == 0:
        return '0'
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if v != 0 and abs(v) >= Decimal(10) ** (e + 1):
        d -= 1
        v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (max(d, 0), v)


def tfall(h):
    return math.sqrt(2 * h / G)


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


def o3(*keys):
    zh = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
          '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
    en = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
          '23': '(2) and (3) only', '123': '(1), (2) and (3)'}
    return [zh[k] for k in keys], [en[k] for k in keys]


Q = []


def mcn(diff, zh, en, cand, unit, wzh, wen, n=3, **kw):
    """數值 MC：cand[0] 為正確值，其餘為錯誤選項；按數值由小至大排列。"""
    vals = sorted(cand)
    opts = [f(v, n) + (' ' + unit if unit else '') for v in vals]
    assert len(set(opts)) == 4, opts
    ans = 'ABCD'[vals.index(cand[0])]
    q = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'opts': opts, 'answer': ans,
         'why_zh': wzh, 'why_en': wen, '_chk': f(cand[0], n) + (' ' + unit if unit else '')}
    q.update(kw)
    Q.append(q)
    return q


def mco(diff, zh, en, ozh, oen, ans, wzh, wen, **kw):
    q = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'answer': ans, 'why_zh': wzh, 'why_en': wen}
    if oen is None:
        q['opts'] = ozh
    else:
        q['opts_zh'], q['opts_en'] = ozh, oen
    q.update(kw)
    Q.append(q)
    return q


def sq(diff, zh, en, parts, **kw):
    q = {'kind': 'SQ', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'parts': parts}
    q.update(kw)
    Q.append(q)
    return q


def P(marks, lines, zh, en, mzh, men, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mzh, 'ms_en': men, 'mark': mark}


def S(diff, marks, lines, zh, en, azh, aen):
    Q.append({'kind': 'S', 'diff': diff, 'topic': TP, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
              'ans_zh': azh, 'ans_en': aen})


# ---------------- 圖 ----------------
def T(body):
    return r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]' + body + r'\end{tikzpicture}'


AR = r'-{Stealth[length=2.2mm]}'
DA = r'{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}'


def ground(x0, x1, y=0.0):
    b = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, y, x1, y)
    x = x0 + 0.1
    while x < x1 - 0.05:
        b += r'\draw[gray] (%.2f,%.2f) -- ++(-0.15,-0.15);' % (x + 0.15, y)
        x += 0.35
    return b


def dimv(x, y1, y2, lab, side='left'):
    return (r'\draw[%s] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,%s,inner sep=2pt] {%s};'
            % (DA, x, y1, x, y2, side, lab))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[%s] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,%s,inner sep=2pt] {%s};'
            % (DA, x1, y, x2, y, pos, lab))


def para(x0, y0, x1, y1, opt='dashed,thick'):
    """由 (x0,y0) 水平射出（頂點）至 (x1,y1) 的拋物線。"""
    pts = []
    for i in range(21):
        s = i / 20
        pts.append('(%.3f,%.3f)' % (x0 + (x1 - x0) * s, y0 + (y1 - y0) * s * s))
    return r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, ' '.join(pts))


def ball(x, y, r=0.09):
    return r'\fill (%.2f,%.2f) circle (%.2f);' % (x, y, r)


def uarr(x, y, lab, ln=0.9):
    return r'\draw[thick,%s] (%.2f,%.2f) -- (%.2f,%.2f) node[pos=0.6,above,inner sep=3pt] {%s};' % (AR, x + 0.12, y, x + 0.12 + ln, y, lab)


def ledge(kind, top, x1=2.0, x0=0.0):
    """平台：cliff 崖、table 桌、building 大廈、wall 牆。右邊緣在 x1。"""
    if kind == 'cliff':
        return (r'\fill[gray!25] (%.2f,0) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,0) -- cycle;' % (x0, x0, top, x1, top, x1) +
                r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,0);' % (x0, top, x1, top, x1))
    if kind == 'table':
        return (r'\draw[thick,fill=gray!25] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0, top - 0.12, x1, top) +
                r'\draw[thick] (%.2f,%.2f) -- (%.2f,0) (%.2f,%.2f) -- (%.2f,0);' % (x0 + 0.2, top - 0.12, x0 + 0.2, x1 - 0.2, top - 0.12, x1 - 0.2))
    if kind == 'building':
        b = r'\draw[thick,fill=gray!15] (%.2f,0) rectangle (%.2f,%.2f);' % (x0, x1, top)
        y = top - 0.55
        while y > 0.3:
            b += r'\draw (%.2f,%.2f) rectangle ++(0.35,0.3) (%.2f,%.2f) rectangle ++(0.35,0.3);' % (x0 + 0.3, y, x1 - 0.65, y)
            y -= 0.7
        return b
    # wall
    return r'\draw[thick,fill=gray!25] (%.2f,0) rectangle (%.2f,%.2f);' % (x1 - 0.5, x1, top)


def scene(kind='cliff', H=2.6, X=4.3, u=None, h=None, d=None, path=True, W=None, extra='', hx=None):
    """一般平拋示意圖（不按比例）。"""
    W = W or X + 1.2
    b = ground(-0.4, W) + ledge(kind, H)
    if path:
        b += para(2.0, H + 0.09, X, 0.09) + ball(2.0, H + 0.09)
        b += ball(X, 0.09) if kind != 'none' else ''
    if u:
        b += uarr(2.05, H + 0.09, u)
    if h:
        xx = -0.4 if hx is None else hx
        b += dimv(xx, 0, H, h, 'left')
    if d:
        b += dimh(2.0, X, -0.45, d)
    return T(b + extra)

# ======================================================================
# MC（50 題）
# ======================================================================

# ---- MC1 易：檯邊滾出求時間
h = 0.80; t = tfall(h)
mcn(1, r'一粒彈珠以 1.2 m s$^{-1}$ 的速率從 0.80 m 高的實驗檯邊水平滾出，落在地上。' + GZ + '彈珠在空中的時間是多少？',
    r'A marble rolls horizontally off the edge of a bench 0.80 m high at 1.2 m s$^{-1}$ and lands on the floor. ' + GE + ' How long is the marble in the air?',
    [t, math.sqrt(h / G), 2 * h / G, h / 1.2], 's',
    r'垂直方向：$h=\frac{1}{2}gt^2$，$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s。漏了 $\frac{1}{2}$ 得 %s s；忘記開方得 %s s；用水平速率 $0.80\div1.2$ 得 %s s（時間只由垂直方向決定）。'
    % (f(t), f(math.sqrt(h / G)), f(2 * h / G), f(h / 1.2)),
    r'Vertically $h=\frac{1}{2}gt^2$, so $t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s. Omitting $\frac{1}{2}$ gives %s s; forgetting the square root gives %s s; using the horizontal speed ($0.80\div1.2$) gives %s s. The time depends on the vertical motion only.'
    % (f(t), f(math.sqrt(h / G)), f(2 * h / G), f(h / 1.2)))

# ---- MC2 易：已知時間求射程
u, t = 6.0, 1.5; x = u * t; y = 0.5 * G * t * t
mcn(1, r'一塊石以 6.0 m s$^{-1}$ 的速率從碼頭邊水平拋出，1.5 s 後落入海中。' + GZ + '落水點與拋出點之間的水平距離是多少？',
    r'A stone is thrown horizontally at 6.0 m s$^{-1}$ from the edge of a pier and lands in the sea 1.5 s later. ' + GE + ' What is the horizontal distance between the point of projection and the point where it lands?',
    [x, u / t, y, math.hypot(x, y)], 'm',
    r'水平方向勻速：$x=ut=6.0\times1.5=%s$ m。%s m 是 $u\div t$；%s m 是垂直下落距離 $\frac{1}{2}gt^2$；%s m 是位移的大小，並非水平距離。' % (f(x), f(u / t), f(y), f(math.hypot(x, y))),
    r'Horizontal motion is uniform: $x=ut=6.0\times1.5=%s$ m. %s m is $u\div t$; %s m is the vertical drop $\frac{1}{2}gt^2$; %s m is the magnitude of the displacement, not the horizontal distance.' % (f(x), f(u / t), f(y), f(math.hypot(x, y))))

# ---- MC3 易：概念—甚麼決定時間
mco(1, r'一個球從崖頂被水平拋出，落在崖下的水平地面上。忽略空氣阻力。以下哪項改變會令球在空中的時間增加？',
    r'A ball is thrown horizontally from the top of a cliff and lands on the level ground below. Neglect air resistance. Which of the following changes would increase the time the ball spends in the air?',
    ['以較大的速率拋出', '改用質量較大的球', '拋球時用較大的力把球推出', '從較高的崖頂拋出'],
    ['throwing it at a higher speed', 'using a ball of larger mass', 'pushing the ball out with a larger force', 'throwing it from a higher cliff'],
    'D', r'飛行時間 $t=\sqrt{2h/g}$，只與下落高度 $h$ 有關。拋出速率（A、C 都只改變水平速率）和質量（B）都不影響垂直運動。',
    r'The time of flight $t=\sqrt{2h/g}$ depends only on the height $h$ fallen. The throwing speed (A and C only change the horizontal speed) and the mass (B) do not affect the vertical motion.')

# ---- MC4 易：已知時間求高度
t = 0.50; h = 0.5 * G * t * t
mcn(1, r'一枚硬幣滑離櫃枱的邊緣，離開時速度是水平的，0.50 s 後落在地上。' + GZ + '櫃枱的高度是多少？',
    r'A coin slides off the edge of a counter with a horizontal velocity and reaches the floor 0.50 s later. ' + GE + ' What is the height of the counter?',
    [h, G * t * t, G * t, t * t], 'm',
    r'$h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.50)^2=%s$ m。%s m 漏了 $\frac{1}{2}$；%s m 是 $gt$（落地時垂直速率的數值）；%s m 只計了 $t^2$，漏了 $\frac{1}{2}g$。'
    % (f(h), f(G * t * t), f(G * t), f(t * t)),
    r'$h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.50)^2=%s$ m. %s m omits $\frac{1}{2}$; %s m is $gt$ (the value of the vertical speed on landing); %s m is just $t^2$, leaving out $\frac{1}{2}g$.'
    % (f(h), f(G * t * t), f(G * t), f(t * t)))

# ---- MC5 易：概念—水平加速度
mco(1, r'一個球被水平拋出後在空中飛行。忽略空氣阻力。在飛行期間，球的加速度的水平分量',
    r'A ball is thrown horizontally and moves through the air. Neglect air resistance. During the flight, the horizontal component of the acceleration of the ball',
    ['為零。', '等於 $g$。', '逐漸減小。', '逐漸增加。'], ['is zero.', 'is equal to $g$.', 'decreases gradually.', 'increases gradually.'],
    'A', r'球只受重力（鉛垂向下）作用，水平方向不受力，所以水平加速度為零，水平速度保持不變。$g$ 是垂直方向的加速度。',
    r'The only force is the weight (vertically downwards); there is no horizontal force, so the horizontal acceleration is zero and the horizontal velocity stays constant. $g$ is the vertical acceleration.')

# ---- MC6 易：速率加倍，射程
R = 1.6
mcn(1, r'一部玩具發射器在桌邊把一粒膠珠水平射出，膠珠落在離桌腳 1.6 m 的地上。若發射器在同一位置以兩倍的速率把膠珠水平射出，膠珠的落點離桌腳多遠？忽略空氣阻力。',
    r'A toy launcher at the edge of a table fires a plastic bead horizontally. The bead lands on the floor 1.6 m from the foot of the table. If the launcher fires the bead horizontally from the same position at twice the speed, how far from the foot of the table does the bead land? Neglect air resistance.',
    [2 * R, R, R * math.sqrt(2), 4 * R], 'm',
    r'下落高度不變，所以飛行時間不變；射程 $x=ut$ 與 $u$ 成正比：$2\times1.6=%s$ m。1.6 m 以為射程不變；%s m 誤用 $\sqrt{2}$；6.4 m 誤以為射程與 $u^2$ 成正比。' % (f(2 * R), f(R * math.sqrt(2))),
    r'The height is unchanged, so the time of flight is unchanged; the range $x=ut$ is proportional to $u$: $2\times1.6=%s$ m. 1.6 m assumes the range is unchanged; %s m wrongly uses $\sqrt{2}$; 6.4 m wrongly takes the range to be proportional to $u^2$.' % (f(2 * R), f(R * math.sqrt(2))))

# ---- MC7 易：高度變 1/4
mco(1, r'一個球從高度 $h$ 以速率 $u$ 被水平拋出，水平射程為 $R$。若改從高度 $\frac{h}{4}$ 以相同速率水平拋出，水平射程會變為多少？忽略空氣阻力。',
    r'A ball is thrown horizontally at speed $u$ from a height $h$ and its horizontal range is $R$. If it is thrown horizontally at the same speed from a height $\frac{h}{4}$, what will its horizontal range be? Neglect air resistance.',
    [r'$\dfrac{R}{4}$', r'$\dfrac{R}{2}$', r'$R$', r'$2R$'], None,
    'B', r'$t=\sqrt{2h/g}\propto\sqrt{h}$。高度變為 $\frac{1}{4}$，時間變為 $\frac{1}{2}$，射程 $ut$ 也變為 $\frac{R}{2}$。$\frac{R}{4}$ 誤以為射程與 $h$ 成正比；$R$ 以為射程只與 $u$ 有關；$2R$ 誤以為高度愈低時間愈長。',
    r'$t=\sqrt{2h/g}\propto\sqrt{h}$. When the height becomes $\frac{1}{4}$, the time becomes $\frac{1}{2}$, so the range $ut$ becomes $\frac{R}{2}$. $\frac{R}{4}$ wrongly takes range $\propto h$; $R$ assumes the range depends only on $u$; $2R$ wrongly assumes a lower height gives a longer time.')

# ---- MC8 易：0.30 s 後水平速度
u, t = 5.0, 0.30
_q = mcn(1, r'一個球以 5.0 m s$^{-1}$ 的速率從窗口被水平拋出。' + GZ + '拋出後 0.30 s（球仍在空中），球的速度的水平分量是多少？',
         r'A ball is thrown horizontally from a window at 5.0 m s$^{-1}$. ' + GE + ' What is the horizontal component of its velocity 0.30 s after it is thrown (the ball is still in the air)?',
         [u, G * t, math.hypot(u, G * t), u - 0.5 * G * t], 'm s$^{-1}$',
         r'水平方向沒有加速度，水平分量保持 5.00 m s$^{-1}$。%s m s$^{-1}$ 是垂直分量 $gt$；%s m s$^{-1}$ 是該刻的速率；%s m s$^{-1}$ 誤以為水平速度會減小。' % (f(G * t), f(math.hypot(u, G * t)), f(u - 0.5 * G * t)),
         r'There is no horizontal acceleration, so the horizontal component stays at 5.00 m s$^{-1}$. %s m s$^{-1}$ is the vertical component $gt$; %s m s$^{-1}$ is the speed at that instant; %s m s$^{-1}$ wrongly assumes the horizontal velocity decreases.' % (f(G * t), f(math.hypot(u, G * t)), f(u - 0.5 * G * t)))

# ---- MC9 易：飛鏢到達鏢靶的時間
u, d = 9.0, 2.7
mcn(1, r'一名學生站在鏢靶前，把飛鏢以 9.0 m s$^{-1}$ 的速率水平擲出，鏢靶與飛鏢離手點的水平距離為 2.7 m。' + GZ + '飛鏢由離手至擊中鏢靶需時多少？',
    r'A student stands in front of a dartboard and throws a dart horizontally at 9.0 m s$^{-1}$. The horizontal distance from the point of release to the board is 2.7 m. ' + GE + ' How long does the dart take to reach the board?',
    [d / u, tfall(d), u / d, d / G], 's',
    r'水平方向：$t=\dfrac{x}{u}=\dfrac{2.7}{9.0}=%s$ s。%s s 把 2.7 m 當作下落高度；%s s 把 $u$ 和 $x$ 倒轉；%s s 用了 $g$ 代替 $u$（$2.7\div9.81$）。' % (f(d / u), f(tfall(d)), f(u / d), f(d / G)),
    r'Horizontally $t=\dfrac{x}{u}=\dfrac{2.7}{9.0}=%s$ s. %s s treats 2.7 m as the height fallen; %s s inverts $u$ and $x$; %s s uses $g$ in place of $u$ ($2.7\div9.81$).' % (f(d / u), f(tfall(d)), f(u / d), f(d / G)))

# ---- MC10 易：飛鏢下落距離
u, d = 12.0, 3.0; t = d / u; y = 0.5 * G * t * t
mcn(1, r'一枝飛鏢以 12 m s$^{-1}$ 的速率水平擲出，擲出時正對準 3.0 m 外鏢靶上的 P 點。' + GZ + '飛鏢擊中鏢靶的位置在 P 點之下多少？',
    r'A dart is thrown horizontally at 12 m s$^{-1}$, aimed directly at point P on a dartboard 3.0 m away. ' + GE + ' How far below P does the dart hit the board?',
    [y, G * t * t, G * t, 0.5 * G * d / u], 'm',
    r'$t=\dfrac{3.0}{12}=0.25$ s，下落距離 $=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.25)^2=%s$ m。%s m 漏了 $\frac{1}{2}$；%s m 是 $gt$；%s m 忘記把 $t$ 平方。' % (f(y), f(G * t * t), f(G * t), f(0.5 * G * d / u)),
    r'$t=\dfrac{3.0}{12}=0.25$ s; drop $=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.25)^2=%s$ m. %s m omits $\frac{1}{2}$; %s m is $gt$; %s m forgets to square $t$.' % (f(y), f(G * t * t), f(G * t), f(0.5 * G * d / u)))

# ---- MC11 易：判斷題—求時間需要的量
z, e = o3('1', '2', '12', '123')
mco(1, r'一個球從某高處被水平拋出。忽略空氣阻力。要計算球落地所需的時間，必須知道以下哪些物理量？\\ (1) 下落的高度\\ (2) 重力加速度 $g$\\ (3) 拋出速率',
    r'A ball is thrown horizontally from a height. Neglect air resistance. Which of the following quantities must be known to calculate the time the ball takes to reach the ground?\\ (1) the height fallen\\ (2) the acceleration due to gravity $g$\\ (3) the speed of projection',
    z, e, 'C', r'$t=\sqrt{2h/g}$，只需要 $h$ 和 $g$。拋出速率只影響水平射程，不影響時間，所以 (3) 不需要。',
    r'$t=\sqrt{2h/g}$ needs only $h$ and $g$. The speed of projection affects only the horizontal range, not the time, so (3) is not needed.')

# ---- MC12 易：飛機投下物資的時間
H = 180.0; t = tfall(H)
mcn(1, r'一架飛機以 60 m s$^{-1}$ 的速度在 180 m 的高度水平飛行，並投下一箱物資。' + GZ + '物資落地需時多少？',
    r'An aircraft flies horizontally at 60 m s$^{-1}$ at a height of 180 m and releases a box of supplies. ' + GE + ' How long does the box take to reach the ground?',
    [t, H / 60, math.sqrt(H / G), (-60 + math.sqrt(60 ** 2 + 2 * G * H)) / G], 's',
    r'物資離開飛機時的垂直速度為零：$t=\sqrt{\dfrac{2(180)}{9.81}}=%s$ s。3.00 s 是 $180\div60$（用水平速度計時間）；%s s 漏了 2；%s s 誤把 60 m s$^{-1}$ 當作垂直初速度（用 $180=60t+\frac{1}{2}gt^2$）。' % (f(t), f(math.sqrt(H / G)), f((-60 + math.sqrt(60 ** 2 + 2 * G * H)) / G)),
    r'The box leaves the aircraft with zero vertical velocity: $t=\sqrt{\dfrac{2(180)}{9.81}}=%s$ s. 3.00 s is $180\div60$ (using the horizontal speed to find time); %s s omits the 2; %s s wrongly takes 60 m s$^{-1}$ as an initial vertical velocity (using $180=60t+\frac{1}{2}gt^2$).' % (f(t), f(math.sqrt(H / G)), f((-60 + math.sqrt(60 ** 2 + 2 * G * H)) / G)))

# ---- MC13 易：已知時間比，求高度比
mco(1, r'球 X 和球 Y 以相同速率從不同高度被水平拋出，落在同一水平地面上。Y 在空中的時間與 X 在空中的時間之比為 3 : 2。忽略空氣阻力。Y 的拋出高度與 X 的拋出高度之比是多少？',
    r'Balls X and Y are thrown horizontally at the same speed from different heights and land on the same level ground. The ratio of the time Y spends in the air to the time X spends in the air is 3 : 2. Neglect air resistance. What is the ratio of the height from which Y is thrown to that from which X is thrown?',
    ['3 : 2', '9 : 4', r'$\sqrt{3}$ : $\sqrt{2}$', '27 : 8'], None,
    'B', r'$h=\frac{1}{2}gt^2$，所以 $h\propto t^2$：$\left(\dfrac{3}{2}\right)^2=\dfrac{9}{4}$，比為 9 : 4。3 : 2 誤以為 $h\propto t$；$\sqrt{3}$ : $\sqrt{2}$ 把 $t\propto\sqrt{h}$ 倒轉用了；27 : 8 誤用立方。',
    r'$h=\frac{1}{2}gt^2$, so $h\propto t^2$: $\left(\dfrac{3}{2}\right)^2=\dfrac{9}{4}$, giving 9 : 4. 3 : 2 wrongly takes $h\propto t$; $\sqrt{3}$ : $\sqrt{2}$ applies $t\propto\sqrt{h}$ the wrong way round; 27 : 8 wrongly cubes.')

# ---- MC14 易：頻閃照片求水平速率
mcn(1, r'用頻閃攝影拍攝一個被水平拋出的小球，閃光每隔 0.10 s 一次。照片顯示相鄰兩個影像之間的水平距離都是 0.15 m。忽略空氣阻力。小球被拋出時的速率是多少？',
    r'A small ball thrown horizontally is photographed using a stroboscope that flashes every 0.10 s. The photograph shows that the horizontal distance between neighbouring images is always 0.15 m. Neglect air resistance. What is the speed at which the ball was thrown?',
    [1.5, 0.15, 0.667, 15.0], 'm s$^{-1}$', n=2,
    wzh=r'水平方向勻速：$u=\dfrac{0.15}{0.10}=1.5$ m s$^{-1}$。0.15 m s$^{-1}$ 忘記除以時間；0.67 m s$^{-1}$ 把分子分母倒轉；15 m s$^{-1}$ 把 0.10 s 當作 0.010 s。',
    wen=r'The horizontal motion is uniform: $u=\dfrac{0.15}{0.10}=1.5$ m s$^{-1}$. 0.15 m s$^{-1}$ forgets to divide by the time; 0.67 m s$^{-1}$ inverts the fraction; 15 m s$^{-1}$ takes 0.10 s as 0.010 s.')

# ---- MC15 易：速率 3 倍，時間比
mco(1, r'小明在陽台上先後以速率 $u$ 和 $3u$ 把同一個球水平拋出，兩次都由同一點拋出並落在地面上。忽略空氣阻力。第二次球在空中的時間是第一次的多少倍？',
    r'Siu Ming throws the same ball horizontally twice from the same point on a balcony, first at speed $u$ and then at $3u$. Both times the ball lands on the ground. Neglect air resistance. How many times the first time of flight is the second time of flight?',
    ['1', r'$\sqrt{3}$', '3', '9'], None,
    'A', r'飛行時間只由下落高度決定（$t=\sqrt{2h/g}$），兩次高度相同，所以時間相同。3 倍是射程的比；$\sqrt{3}$ 和 9 都是誤用比例。',
    r'The time of flight is decided by the height fallen only ($t=\sqrt{2h/g}$). The heights are the same, so the times are equal. 3 is the ratio of the ranges; $\sqrt{3}$ and 9 are wrong uses of proportion.')

# ===================== 中 =====================
# ---- MC16 中：跳台滑雪落在低 12 m 的平地
u, H = 22.0, 12.0; t = tfall(H)
mcn(2, r'一名滑雪者以 22 m s$^{-1}$ 的速度水平離開跳台，落在比跳台末端低 12.0 m 的水平雪地上。' + GZ + '落點與跳台末端之間的水平距離是多少？',
    r'A skier leaves a ski jump horizontally at 22 m s$^{-1}$ and lands on level snow 12.0 m below the end of the jump. ' + GE + ' What is the horizontal distance between the end of the jump and the landing point?',
    [u * t, u * math.sqrt(H / G), u * 2 * tfall(H), u * 2 * H / G], 'm',
    r'$t=\sqrt{\dfrac{2(12.0)}{9.81}}=%s$ s，$x=22\times%s=%s$ m。%s m 漏了 2；%s m 錯把時間加倍；%s m 忘記開方。' % (f(t), f(t), f(u * t), f(u * math.sqrt(H / G)), f(u * 2 * t), f(u * 2 * H / G)),
    r'$t=\sqrt{\dfrac{2(12.0)}{9.81}}=%s$ s, $x=22\times%s=%s$ m. %s m omits the 2; %s m doubles the time; %s m forgets the square root.' % (f(t), f(t), f(u * t), f(u * math.sqrt(H / G)), f(u * 2 * t), f(u * 2 * H / G)),
    fig=scene('cliff', 2.4, 5.0, '22 m s$^{-1}$', '12.0 m', '$x$'))

# ---- MC17 中：由高度和射程求初速
H, d = 9.0, 6.0; t = tfall(H); u = d / t
mcn(2, r'小明在 9.0 m 高的陽台上把一個網球水平拋出，網球落在與陽台正下方相距 6.0 m 的地面上。' + GZ + '網球被拋出時的速率是多少？',
    r'Siu Ming throws a tennis ball horizontally from a balcony 9.0 m high. The ball lands on the ground 6.0 m from the point directly below the balcony. ' + GE + ' At what speed was the ball thrown?',
    [u, d / math.sqrt(H / G), d / (2 * H / G), math.sqrt(2 * G * H)], 'm s$^{-1}$',
    r'$t=\sqrt{\dfrac{2(9.0)}{9.81}}=%s$ s，$u=\dfrac{6.0}{%s}=%s$ m s$^{-1}$。%s m s$^{-1}$ 漏了 2；%s m s$^{-1}$ 忘記開方；%s m s$^{-1}$ 是 $\sqrt{2gh}$，即落地時速度的垂直分量。' % (f(t), f(t), f(u), f(d / math.sqrt(H / G)), f(d / (2 * H / G)), f(math.sqrt(2 * G * H))),
    r'$t=\sqrt{\dfrac{2(9.0)}{9.81}}=%s$ s, $u=\dfrac{6.0}{%s}=%s$ m s$^{-1}$. %s m s$^{-1}$ omits the 2; %s m s$^{-1}$ forgets the square root; %s m s$^{-1}$ is $\sqrt{2gh}$, the vertical component of the velocity on landing.' % (f(t), f(t), f(u), f(d / math.sqrt(H / G)), f(d / (2 * H / G)), f(math.sqrt(2 * G * H))),
    fig=scene('building', 2.8, 4.6, '$u$', '9.0 m', '6.0 m'))

# ---- MC18 中：玩具車駛離書架，求書架高度
u, d = 1.6, 0.72; t = d / u; h = 0.5 * G * t * t
mcn(2, r'一架玩具車以 1.6 m s$^{-1}$ 的速度水平駛離書架頂，落在與書架相距 0.72 m 的地面上。' + GZ + '書架的高度是多少？',
    r'A toy car drives horizontally off the top of a bookshelf at 1.6 m s$^{-1}$ and lands on the floor 0.72 m from the bookshelf. ' + GE + ' What is the height of the bookshelf?',
    [h, G * t * t, G * t, d], 'm',
    r'$t=\dfrac{0.72}{1.6}=0.45$ s，$h=\frac{1}{2}(9.81)(0.45)^2=%s$ m。%s m 漏了 $\frac{1}{2}$；%s m 是 $gt$；0.720 m 把水平距離當作高度。' % (f(h), f(G * t * t), f(G * t)),
    r'$t=\dfrac{0.72}{1.6}=0.45$ s, $h=\frac{1}{2}(9.81)(0.45)^2=%s$ m. %s m omits $\frac{1}{2}$; %s m is $gt$; 0.720 m takes the horizontal distance as the height.' % (f(h), f(G * t * t), f(G * t)))

# ---- MC19 中：輸送帶落入貨車
u, H = 2.5, 1.6; t = tfall(H); x = u * t
mcn(2, r'礦石以 2.5 m s$^{-1}$ 的速度隨輸送帶水平移動，在輸送帶末端離開後落入下方的貨斗，貨斗底部在輸送帶末端之下 1.6 m。' + GZ + '礦石落在貨斗底部時，與輸送帶末端的水平距離是多少？',
    r'Pieces of ore move horizontally at 2.5 m s$^{-1}$ on a conveyor belt. They leave the end of the belt and fall into a hopper whose floor is 1.6 m below the end of the belt. ' + GE + ' When a piece of ore reaches the floor of the hopper, what is its horizontal distance from the end of the belt?',
    [x, u * 2 * H / G, u * math.sqrt(H / G), u * H], 'm',
    r'$t=\sqrt{\dfrac{2(1.6)}{9.81}}=%s$ s，$x=2.5\times%s=%s$ m。%s m 忘記開方；%s m 漏了 2；4.00 m 是 $u\times h$，沒有意義。' % (f(t), f(t), f(x), f(u * 2 * H / G), f(u * math.sqrt(H / G))),
    r'$t=\sqrt{\dfrac{2(1.6)}{9.81}}=%s$ s, $x=2.5\times%s=%s$ m. %s m forgets the square root; %s m omits the 2; 4.00 m is $u\times h$, which is meaningless.' % (f(t), f(t), f(x), f(u * 2 * H / G), f(u * math.sqrt(H / G))))

# ---- MC20 中：屋簷流水
u, H = 0.80, 6.5; t = tfall(H); x = u * t
mcn(2, r'大雨時，雨水以 0.80 m s$^{-1}$ 的速度從屋頂的平坦邊緣水平流出，屋頂邊緣離地 6.5 m，而屋頂邊緣剛好在外牆的正上方。' + GZ + '水落地點與外牆的距離是多少？',
    r'During heavy rain, rainwater flows horizontally off the flat edge of a roof at 0.80 m s$^{-1}$. The edge is 6.5 m above the ground and directly above the outer wall. ' + GE + ' How far from the wall does the water hit the ground?',
    [x, u * math.sqrt(H / G), u * 2 * H / G, u * math.sqrt(H / (2 * G))], 'm',
    r'$t=\sqrt{\dfrac{2(6.5)}{9.81}}=%s$ s，$x=0.80\times%s=%s$ m。%s m 漏了 2；%s m 忘記開方；%s m 把 $h=\frac{1}{2}gt^2$ 錯寫成 $h=2gt^2$。' % (f(t), f(t), f(x), f(u * math.sqrt(H / G)), f(u * 2 * H / G), f(u * math.sqrt(H / (2 * G)))),
    r'$t=\sqrt{\dfrac{2(6.5)}{9.81}}=%s$ s, $x=0.80\times%s=%s$ m. %s m omits the 2; %s m forgets the square root; %s m wrongly writes $h=\frac{1}{2}gt^2$ as $h=2gt^2$.' % (f(t), f(t), f(x), f(u * math.sqrt(H / G)), f(u * 2 * H / G), f(u * math.sqrt(H / (2 * G)))))

# ---- MC21 中：由下落距離求子彈速率
d, y = 15.0, 0.060; t = math.sqrt(2 * y / G); u = d / t
mcn(2, r'一枝氣槍水平瞄準 15.0 m 外靶紙上的 X 點，鋼珠射出後擊中 X 點之下 6.0 cm 的位置。' + GZ + '鋼珠離開槍口時的速率是多少？',
    r'An air gun is aimed horizontally at point X on a target 15.0 m away. The steel pellet hits the target 6.0 cm below X. ' + GE + ' What is the speed of the pellet when it leaves the gun?',
    [u, d / math.sqrt(y / G), d / math.sqrt(2 * 6.0 / G), d / math.sqrt(2 * 0.60 / G)], 'm s$^{-1}$',
    r'$t=\sqrt{\dfrac{2(0.060)}{9.81}}=%s$ s，$u=\dfrac{15.0}{%s}=%s$ m s$^{-1}$。%s m s$^{-1}$ 漏了 2；%s m s$^{-1}$ 沒有把 6.0 cm 換成 m；%s m s$^{-1}$ 把 6.0 cm 錯換成 0.60 m。' % (f(t), f(t), f(u), f(d / math.sqrt(y / G)), f(d / math.sqrt(12 / G)), f(d / math.sqrt(1.2 / G))),
    r'$t=\sqrt{\dfrac{2(0.060)}{9.81}}=%s$ s, $u=\dfrac{15.0}{%s}=%s$ m s$^{-1}$. %s m s$^{-1}$ omits the 2; %s m s$^{-1}$ fails to convert 6.0 cm to m; %s m s$^{-1}$ wrongly converts 6.0 cm to 0.60 m.' % (f(t), f(t), f(u), f(d / math.sqrt(y / G)), f(d / math.sqrt(12 / G)), f(d / math.sqrt(1.2 / G))))

# ---- MC22 中：兩粒彈珠射程比→速率比
mco(2, r'彈珠 X 和 Y 先後從同一張桌的邊緣水平滾出，X 落在離桌腳 0.36 m 處，Y 落在離桌腳 0.54 m 處。忽略空氣阻力。Y 和 X 離開桌邊時的速率之比是多少？',
    r'Marbles X and Y roll horizontally off the edge of the same table one after the other. X lands 0.36 m from the foot of the table and Y lands 0.54 m from it. Neglect air resistance. What is the ratio of the speed of Y to the speed of X when they leave the table?',
    ['1.22 : 1', '1.5 : 1', '2.25 : 1', '1 : 1'], None, 'B',
    r'兩者下落高度相同，飛行時間相同，所以 $u\propto x$：$0.54\div0.36=1.5$。1.22 誤用開方；2.25 誤用平方；1 : 1 以為時間相同速率便相同。',
    r'Both fall the same height, so the times of flight are equal and $u\propto x$: $0.54\div0.36=1.5$. 1.22 wrongly takes a square root; 2.25 wrongly squares; 1 : 1 assumes equal times mean equal speeds.')

# ---- MC23 中：兩個高度兩個速率的射程比
mco(2, r'球 P 從高度 $h$ 以速率 $2u$ 被水平拋出，球 Q 從高度 $2h$ 以速率 $u$ 被水平拋出，兩球都落在水平地面上。忽略空氣阻力。P 和 Q 的水平射程之比是多少？',
    r'Ball P is thrown horizontally at speed $2u$ from a height $h$, and ball Q is thrown horizontally at speed $u$ from a height $2h$. Both land on level ground. Neglect air resistance. What is the ratio of the horizontal range of P to that of Q?',
    [r'$1:\sqrt{2}$', '1 : 1', r'$\sqrt{2}:1$', '2 : 1'], None, 'C',
    r'射程 $R=u\sqrt{2h/g}\propto u\sqrt{h}$。$\dfrac{R_P}{R_Q}=\dfrac{2u\sqrt{h}}{u\sqrt{2h}}=\sqrt{2}$。1 : 1 誤以為 $R\propto uh$ 抵消；2 : 1 只考慮速率；$1:\sqrt{2}$ 只考慮高度。',
    r'Range $R=u\sqrt{2h/g}\propto u\sqrt{h}$. $\dfrac{R_P}{R_Q}=\dfrac{2u\sqrt{h}}{u\sqrt{2h}}=\sqrt{2}$. 1 : 1 wrongly takes $R\propto uh$; 2 : 1 considers only the speeds; $1:\sqrt{2}$ considers only the heights.')

# ---- MC24 中：判斷題—比例關係
z, e = o3('12', '13', '23', '123')
mco(2, r'一個球從崖頂以速率 $u$ 被水平拋出，下落高度為 $h$，水平射程為 $R$，飛行時間為 $t$。忽略空氣阻力。以下哪些陳述是正確的？\\ (1) $h$ 不變時，$R$ 與 $u$ 成正比。\\ (2) $t$ 與 $\sqrt{h}$ 成正比。\\ (3) $u$ 不變時，$R$ 與 $h$ 成正比。',
    r'A ball is thrown horizontally at speed $u$ from the top of a cliff. It falls a height $h$, its horizontal range is $R$ and its time of flight is $t$. Neglect air resistance. Which of the following statements are correct?\\ (1) For a fixed $h$, $R$ is directly proportional to $u$.\\ (2) $t$ is directly proportional to $\sqrt{h}$.\\ (3) For a fixed $u$, $R$ is directly proportional to $h$.',
    z, e, 'A', r'$t=\sqrt{2h/g}\propto\sqrt{h}$，(2) 正確。$R=ut$：$h$ 不變時 $R\propto u$，(1) 正確；$u$ 不變時 $R\propto\sqrt{h}$，不是與 $h$ 成正比，(3) 錯誤。',
    r'$t=\sqrt{2h/g}\propto\sqrt{h}$, so (2) is correct. $R=ut$: for a fixed $h$, $R\propto u$, so (1) is correct; for a fixed $u$, $R\propto\sqrt{h}$, not $h$, so (3) is wrong.')

# ---- MC25 中：水喉升高一倍
mcn(2, r'一名園丁把水喉嘴水平地放在離地 0.95 m 的高度，水落在離喉嘴正下方 2.8 m 的地上。他把喉嘴升高至離地 1.90 m，水離開喉嘴的速率不變，喉嘴仍保持水平。視水為一連串質點，忽略空氣阻力。現時水落在離喉嘴正下方多遠？',
    r'A gardener holds a hose nozzle horizontally 0.95 m above the ground, and the water lands 2.8 m from the point directly below the nozzle. He raises the nozzle to 1.90 m above the ground, keeping it horizontal and the speed of the water leaving it unchanged. Treat the water as a stream of particles and neglect air resistance. How far from the point directly below the nozzle does the water land now?',
    [2.8 * math.sqrt(2), 2.8, 5.6, 11.2], 'm', n=3,
    wzh=r'$R\propto\sqrt{h}$，高度加倍，射程變為 $2.8\times\sqrt{2}=%s$ m。5.60 m 誤以為 $R\propto h$；11.2 m 誤用 $h^2$；2.80 m 以為射程不變。' % f(2.8 * math.sqrt(2)),
    wen=r'$R\propto\sqrt{h}$. Doubling the height makes the range $2.8\times\sqrt{2}=%s$ m. 5.60 m wrongly takes $R\propto h$; 11.2 m wrongly uses $h^2$; 2.80 m assumes the range is unchanged.' % f(2.8 * math.sqrt(2)))

# ---- MC26 中：飛機在甚麼距離投下物資
u, H = 75.0, 360.0; t = tfall(H); x = u * t
mcn(2, r'一架救援飛機以 75 m s$^{-1}$ 的速度在 360 m 的高度水平飛行，要把一箱物資投到地面的 X 點。' + GZ + '飛機應在與 X 點相距多少的水平距離時投下物資？',
    r'A rescue aircraft flies horizontally at 75 m s$^{-1}$ at a height of 360 m. It is to drop a box of supplies onto point X on the ground. ' + GE + ' At what horizontal distance from X should the box be released?',
    [x, u * math.sqrt(H / G), u * t / 2, 0.75 * H], 'm',
    r'$t=\sqrt{\dfrac{2(360)}{9.81}}=%s$ s。物資離開飛機時的水平速度與飛機相同，$x=75\times%s=%s$ m。%s m 漏了 2；%s m 錯把時間減半；270 m 是 $0.75\times360$，沒有意義。' % (f(t), f(t), f(x), f(u * math.sqrt(H / G)), f(u * t / 2)),
    r'$t=\sqrt{\dfrac{2(360)}{9.81}}=%s$ s. The box leaves with the same horizontal velocity as the aircraft, so $x=75\times%s=%s$ m. %s m omits the 2; %s m halves the time; 270 m is $0.75\times360$, which is meaningless.' % (f(t), f(t), f(x), f(u * math.sqrt(H / G)), f(u * t / 2)))

# ---- MC27 中：概念—物資落地時飛機的位置
mco(2, r'一架飛機以恆定速度水平飛行，在某一刻投下一個包裹。忽略空氣阻力。包裹落地的一刻，飛機在包裹的',
    r'An aircraft flying horizontally at a constant velocity releases a package. Neglect air resistance. At the instant the package reaches the ground, the aircraft is',
    ['正上方。', '前上方。', '後上方。', '前上方或後上方，視乎飛機的速率而定。'],
    ['directly above the package.', 'above and ahead of the package.', 'above and behind the package.', 'above and either ahead of or behind the package, depending on the speed of the aircraft.'],
    'A', r'包裹離開飛機時的水平速度與飛機相同，而水平方向沒有力，所以包裹的水平速度一直等於飛機的速度，兩者在任何時刻的水平位置都相同。',
    r'The package leaves with the same horizontal velocity as the aircraft. There is no horizontal force, so its horizontal velocity stays equal to that of the aircraft and they always have the same horizontal position.')

# ---- MC28 中：0.60 s 時的水平及垂直位移（配對）
u, t = 5.0, 0.60; x = u * t; y = 0.5 * G * t * t
oz = [r'水平 %s m，垂直 %s m' % (f(x), f(G * t * t)), r'水平 %s m，垂直 %s m' % (f(u * t / 2), f(y)),
      r'水平 %s m，垂直 %s m' % (f(x), f(G * t)), r'水平 %s m，垂直 %s m' % (f(x), f(y))]
oe = [r'horizontal %s m, vertical %s m' % (f(x), f(G * t * t)), r'horizontal %s m, vertical %s m' % (f(u * t / 2), f(y)),
      r'horizontal %s m, vertical %s m' % (f(x), f(G * t)), r'horizontal %s m, vertical %s m' % (f(x), f(y))]
mco(2, r'一個球以 5.0 m s$^{-1}$ 的速率從高處被水平拋出。' + GZ + '拋出後 0.60 s（球仍在空中），球相對拋出點的水平位移和垂直位移的大小分別是多少？',
    r'A ball is thrown horizontally at 5.0 m s$^{-1}$ from a height. ' + GE + ' What are the magnitudes of the horizontal and vertical displacements of the ball from the point of projection 0.60 s after it is thrown (the ball is still in the air)?',
    oz, oe, 'D', r'$x=ut=5.0\times0.60=%s$ m；$y=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.60)^2=%s$ m。A 漏了 $\frac{1}{2}$；B 誤以為水平速度會減小（取平均值）；C 把 $gt$ 當作位移。' % (f(x), f(y)),
    r'$x=ut=5.0\times0.60=%s$ m; $y=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.60)^2=%s$ m. A omits $\frac{1}{2}$; B wrongly lets the horizontal velocity decrease (uses an average); C uses $gt$ as a displacement.' % (f(x), f(y)))

# ---- MC29 中：電單車飛越兩幢大廈
gap, dh = 8.0, 2.5; t = tfall(dh); u = gap / t
mcn(2, r'在一場特技表演中，一部電單車以水平速度駛離大廈 P 的天台，要飛越 8.0 m 闊的空隙落在大廈 Q 的天台上。Q 的天台比 P 的天台低 2.5 m（圖中不按比例）。' + GZ + '電單車離開 P 時的最低速率是多少？',
    r'In a stunt show, a motorcycle leaves the roof of building P horizontally and must cross an 8.0 m wide gap to land on the roof of building Q. The roof of Q is 2.5 m lower than that of P (figure not to scale). ' + GE + ' What is the minimum speed of the motorcycle when it leaves P?',
    [u, gap / math.sqrt(dh / G), 2 * u, gap / (dh / G)], 'm s$^{-1}$',
    r'$t=\sqrt{\dfrac{2(2.5)}{9.81}}=%s$ s，$u=\dfrac{8.0}{%s}=%s$ m s$^{-1}$。%s m s$^{-1}$ 漏了 2；%s m s$^{-1}$ 錯把時間減半；%s m s$^{-1}$ 用了 $t=h/g$（漏了 2 又忘記開方）。' % (f(t), f(t), f(u), f(gap / math.sqrt(dh / G)), f(2 * u), f(gap / (dh / G))),
    r'$t=\sqrt{\dfrac{2(2.5)}{9.81}}=%s$ s, $u=\dfrac{8.0}{%s}=%s$ m s$^{-1}$. %s m s$^{-1}$ omits the 2; %s m s$^{-1}$ halves the time; %s m s$^{-1}$ uses $t=h/g$ (omits the 2 and forgets the square root).' % (f(t), f(t), f(u), f(gap / math.sqrt(dh / G)), f(2 * u), f(gap / (dh / G))),
    fig=T(ground(-0.3, 7.2) + r'\draw[thick,fill=gray!15] (0,0) rectangle (2.4,3.0) (4.6,0) rectangle (7.0,2.1);'
          + r'\node at (1.2,1.5) {P}; \node at (5.8,1.05) {Q};' + para(2.3, 3.12, 4.75, 2.22) + ball(2.3, 3.12)
          + uarr(2.35, 3.12, '$u$', 0.8) + dimh(2.4, 4.6, 0.6, '8.0 m', 'above')
          + r'\draw[gray,dashed] (4.6,3.0) -- (7.0,3.0);' + dimv(6.7, 2.1, 3.0, '2.5 m', 'right')))

# ---- MC30 中：彈珠落入杯中
H, d = 0.85, 0.60; t = tfall(H); u = d / t
mcn(2, r'一名學生想讓一粒彈珠從 0.85 m 高的桌邊水平滾出後，落入地上的一個杯中。杯口中心與桌邊正下方的距離為 0.60 m，杯的高度可忽略不計。' + GZ + '彈珠離開桌邊時的速率應是多少？',
    r'A student wants a marble to roll horizontally off the edge of a table 0.85 m high and land in a cup on the floor. The centre of the cup is 0.60 m from the point directly below the edge of the table; the height of the cup is negligible. ' + GE + ' What should the speed of the marble be when it leaves the table?',
    [u, d / math.sqrt(H / G), d / (2 * H / G), math.sqrt(2 * G * H)], 'm s$^{-1}$',
    r'$t=\sqrt{\dfrac{2(0.85)}{9.81}}=%s$ s，$u=\dfrac{0.60}{%s}=%s$ m s$^{-1}$。%s m s$^{-1}$ 漏了 2；%s m s$^{-1}$ 忘記開方；%s m s$^{-1}$ 是 $\sqrt{2gh}$（落地時的垂直分速度）。' % (f(t), f(t), f(u), f(d / math.sqrt(H / G)), f(d / (2 * H / G)), f(math.sqrt(2 * G * H))),
    r'$t=\sqrt{\dfrac{2(0.85)}{9.81}}=%s$ s, $u=\dfrac{0.60}{%s}=%s$ m s$^{-1}$. %s m s$^{-1}$ omits the 2; %s m s$^{-1}$ forgets the square root; %s m s$^{-1}$ is $\sqrt{2gh}$ (the vertical velocity on landing).' % (f(t), f(t), f(u), f(d / math.sqrt(H / G)), f(d / (2 * H / G)), f(math.sqrt(2 * G * H))),
    fig=scene('table', 2.3, 4.0, '$u$', '0.85 m', '0.60 m',
              extra=r'\draw[thick] (3.8,0.32) -- (3.86,0) -- (4.14,0) -- (4.2,0.32);'))

# ---- MC31 中：水箱側孔射出的水
u, H = 2.2, 0.40; t = tfall(H); x = u * t
mcn(2, r'水從水箱側面的一個小孔以 2.2 m s$^{-1}$ 的速率水平射出，小孔在地面之上 0.40 m。視水為一連串質點。' + GZ + '水落地點與水箱側面的水平距離是多少？',
    r'Water spurts horizontally at 2.2 m s$^{-1}$ from a small hole in the side of a tank. The hole is 0.40 m above the ground. Treat the water as a stream of particles. ' + GE + ' What is the horizontal distance between the side of the tank and the point where the water hits the ground?',
    [x, u * math.sqrt(H / G), u * 2 * H / G, u * math.sqrt(H / (2 * G))], 'm',
    r'$t=\sqrt{\dfrac{2(0.40)}{9.81}}=%s$ s，$x=2.2\times%s=%s$ m。%s m 漏了 2；%s m 忘記開方；%s m 把 $h=\frac{1}{2}gt^2$ 錯寫成 $h=2gt^2$。' % (f(t), f(t), f(x), f(u * math.sqrt(H / G)), f(u * 2 * H / G), f(u * math.sqrt(H / (2 * G)))),
    r'$t=\sqrt{\dfrac{2(0.40)}{9.81}}=%s$ s, $x=2.2\times%s=%s$ m. %s m omits the 2; %s m forgets the square root; %s m wrongly writes $h=\frac{1}{2}gt^2$ as $h=2gt^2$.' % (f(t), f(t), f(x), f(u * math.sqrt(H / G)), f(u * 2 * H / G), f(u * math.sqrt(H / (2 * G)))))

# ---- MC32 中：哪個線圖是穿過原點的直線
mco(2, r'一名學生讓一粒鋼珠以相同的速率從不同高度 $h$ 的平台邊緣水平射出，並量度水平射程 $R$。忽略空氣阻力。以下哪一個線圖應是一條穿過原點的直線？',
    r'A student projects a steel ball horizontally at the same speed from the edges of platforms of different heights $h$, and measures the horizontal range $R$. Neglect air resistance. Which of the following graphs should be a straight line passing through the origin?',
    [r'$R$ 對 $\sqrt{h}$ 的線圖', r'$R$ 對 $h$ 的線圖', r'$R$ 對 $h^2$ 的線圖', r'$R$ 對 $\dfrac{1}{h}$ 的線圖'],
    [r'a graph of $R$ against $\sqrt{h}$', r'a graph of $R$ against $h$', r'a graph of $R$ against $h^2$', r'a graph of $R$ against $\dfrac{1}{h}$'],
    'A', r'$R=u\sqrt{\dfrac{2h}{g}}=\left(u\sqrt{\dfrac{2}{g}}\right)\sqrt{h}$，$u$ 不變時 $R\propto\sqrt{h}$，所以 $R$ 對 $\sqrt{h}$ 的線圖是穿過原點的直線（或 $R^2$ 對 $h$）。$R$ 對 $h$ 的線圖是曲線。',
    r'$R=u\sqrt{\dfrac{2h}{g}}=\left(u\sqrt{\dfrac{2}{g}}\right)\sqrt{h}$. With $u$ fixed, $R\propto\sqrt{h}$, so the graph of $R$ against $\sqrt{h}$ (or $R^2$ against $h$) is a straight line through the origin. The graph of $R$ against $h$ is a curve.')

# ---- MC33 中：擊中牆壁
d, y = 5.0, 1.2; t = math.sqrt(2 * y / G); u = d / t
mcn(2, r'一個球從 O 點被水平拋向 5.0 m 外的一幅垂直牆壁，擊中牆壁的位置在 O 點的水平之下 1.2 m。' + GZ + '球被拋出時的速率是多少？',
    r'A ball is thrown horizontally from point O towards a vertical wall 5.0 m away. It hits the wall 1.2 m below the level of O. ' + GE + ' At what speed was the ball thrown?',
    [u, d / y, math.sqrt(2 * G * y), d / math.sqrt(4 * y / G)], 'm s$^{-1}$',
    r'$t=\sqrt{\dfrac{2(1.2)}{9.81}}=%s$ s，$u=\dfrac{5.0}{%s}=%s$ m s$^{-1}$。%s m s$^{-1}$ 是 $5.0\div1.2$；%s m s$^{-1}$ 是 $\sqrt{2gy}$（撞牆時的垂直分速度）；%s m s$^{-1}$ 把 2 錯寫成 4。' % (f(t), f(t), f(u), f(d / y), f(math.sqrt(2 * G * y)), f(d / math.sqrt(4 * y / G))),
    r'$t=\sqrt{\dfrac{2(1.2)}{9.81}}=%s$ s, $u=\dfrac{5.0}{%s}=%s$ m s$^{-1}$. %s m s$^{-1}$ is $5.0\div1.2$; %s m s$^{-1}$ is $\sqrt{2gy}$ (the vertical velocity at the wall); %s m s$^{-1}$ uses 4 instead of 2.' % (f(t), f(t), f(u), f(d / y), f(math.sqrt(2 * G * y)), f(d / math.sqrt(4 * y / G))),
    fig=T(ground(-0.4, 5.6) + r'\draw[thick,fill=gray!25] (4.6,0) rectangle (5.0,3.2);' + ball(0.2, 2.8) + r'\node[above left] at (0.2,2.8) {O};'
          + para(0.2, 2.8, 4.52, 1.55) + uarr(0.25, 2.8, '$u$', 0.8) + r'\draw[gray,dashed] (2.0,2.8) -- (5.5,2.8) (4.6,1.55) -- (5.5,1.55);'
          + dimv(5.35, 1.55, 2.8, '1.2 m', 'right') + dimh(0.2, 4.6, -0.45, '5.0 m')))

# ---- MC34 中：單位陷阱（cm）
H, d = 0.76, 0.48; t = tfall(H); u = d / t
mcn(2, r'一粒鋼珠從 76 cm 高的桌面邊緣水平滾出，落在與桌邊正下方相距 48 cm 的地上。' + GZ + '鋼珠離開桌邊時的速率是多少？',
    r'A steel ball rolls horizontally off the edge of a table 76 cm high and lands on the floor 48 cm from the point directly below the edge. ' + GE + ' What is the speed of the ball when it leaves the table?',
    [u, d / math.sqrt(H / G), d / (2 * H / G), 48 / t], 'm s$^{-1}$',
    r'$t=\sqrt{\dfrac{2(0.76)}{9.81}}=%s$ s，$u=\dfrac{0.48}{%s}=%s$ m s$^{-1}$。%s m s$^{-1}$ 漏了 2；%s m s$^{-1}$ 忘記開方；%s m s$^{-1}$ 沒有把 48 cm 換成 0.48 m。' % (f(t), f(t), f(u), f(d / math.sqrt(H / G)), f(d / (2 * H / G)), f(48 / t)),
    r'$t=\sqrt{\dfrac{2(0.76)}{9.81}}=%s$ s, $u=\dfrac{0.48}{%s}=%s$ m s$^{-1}$. %s m s$^{-1}$ omits the 2; %s m s$^{-1}$ forgets the square root; %s m s$^{-1}$ fails to convert 48 cm to 0.48 m.' % (f(t), f(t), f(u), f(d / math.sqrt(H / G)), f(d / (2 * H / G)), f(48 / t)))

# ---- MC35 中：判斷題—同一點不同速率
z, e = o3('12', '13', '23', '123')
mco(2, r'在同一時刻，兩個相同的球 X 和 Y 從同一點分別以 3.0 m s$^{-1}$ 和 6.0 m s$^{-1}$ 的速率被水平拋出，兩球都落在水平地面上。忽略空氣阻力。以下哪些陳述是正確的？\\ (1) 在落地前任何一刻，X 和 Y 離地的高度相同。\\ (2) X 和 Y 同時落地。\\ (3) Y 的落地點與拋出點正下方的距離是 X 的四倍。',
    r'At the same instant, two identical balls X and Y are thrown horizontally from the same point at 3.0 m s$^{-1}$ and 6.0 m s$^{-1}$ respectively. Both land on level ground. Neglect air resistance. Which of the following statements are correct?\\ (1) At any instant before landing, X and Y are at the same height above the ground.\\ (2) X and Y reach the ground at the same time.\\ (3) The distance of Y’s landing point from the point directly below the point of projection is four times that of X.',
    z, e, 'A', r'兩球的垂直運動相同（初垂直速度為零、加速度 $g$），所以任何時刻高度相同並同時落地，(1)、(2) 正確。時間相同，射程與速率成正比，Y 的射程是 X 的兩倍，不是四倍，(3) 錯誤。',
    r'Both balls have the same vertical motion (zero initial vertical velocity, acceleration $g$), so they are always at the same height and land together: (1) and (2) are correct. With equal times the range is proportional to the speed, so Y’s range is twice X’s, not four times: (3) is wrong.')

# ---- MC36 中：要射程 1.5 倍需要的高度
mco(2, r'一個球從高度 $H$ 以某速率被水平拋出，水平射程為 $R$。若要以相同的速率水平拋出而射程變為 $1.5R$，拋出點的高度應為多少？忽略空氣阻力。',
    r'A ball is thrown horizontally at a certain speed from a height $H$ and its horizontal range is $R$. To make the range $1.5R$ when it is thrown horizontally at the same speed, what should the height of the point of projection be? Neglect air resistance.',
    ['$1.22H$', '$1.50H$', '$1.84H$', '$2.25H$'], None, 'D',
    r'$R\propto\sqrt{h}$，所以 $h\propto R^2$：$h=1.5^2H=2.25H$。$1.50H$ 誤以為 $R\propto h$；$1.22H$ 誤把 1.5 開方；$1.84H$ 是 $1.5^{1.5}$，沒有根據。',
    r'$R\propto\sqrt{h}$, so $h\propto R^2$: $h=1.5^2H=2.25H$. $1.50H$ wrongly takes $R\propto h$; $1.22H$ wrongly takes the square root of 1.5; $1.84H$ is $1.5^{1.5}$, which has no basis.')

# ---- MC37 中：乒乓球發球機
H, d = 0.30, 1.5; t = tfall(H); u = d / t
mcn(2, r'一部乒乓球發球機放在球桌一端，在桌面之上 0.30 m 的高度把乒乓球水平射出，球第一次落在桌面上的位置與發球機出口的水平距離為 1.5 m。' + GZ + '乒乓球離開發球機時的速率是多少？',
    r'A table-tennis robot at one end of a table fires a ball horizontally from 0.30 m above the table top. The ball first lands on the table at a horizontal distance of 1.5 m from the outlet of the robot. ' + GE + ' What is the speed of the ball when it leaves the robot?',
    [u, math.sqrt(2 * G * H), d / H, u / 2], 'm s$^{-1}$',
    r'$t=\sqrt{\dfrac{2(0.30)}{9.81}}=%s$ s，$u=\dfrac{1.5}{%s}=%s$ m s$^{-1}$。%s m s$^{-1}$ 是 $\sqrt{2gh}$（垂直分速度）；5.00 m s$^{-1}$ 是 $1.5\div0.30$；%s m s$^{-1}$ 錯把時間加倍。' % (f(t), f(t), f(u), f(math.sqrt(2 * G * H)), f(u / 2)),
    r'$t=\sqrt{\dfrac{2(0.30)}{9.81}}=%s$ s, $u=\dfrac{1.5}{%s}=%s$ m s$^{-1}$. %s m s$^{-1}$ is $\sqrt{2gh}$ (the vertical velocity); 5.00 m s$^{-1}$ is $1.5\div0.30$; %s m s$^{-1}$ wrongly doubles the time.' % (f(t), f(t), f(u), f(math.sqrt(2 * G * H)), f(u / 2)))

# ---- MC38 中：由時間和射程求高度
t, d = 1.2, 9.6; h = 0.5 * G * t * t
mcn(2, r'小明在岸邊的高台上把一塊石水平拋出，石在 1.2 s 後落入海中，落水點與拋出點的水平距離為 9.6 m。' + GZ + '拋出點在海面之上多高？',
    r'Siu Ming throws a stone horizontally from a high platform on the shore. The stone lands in the sea 1.2 s later, at a horizontal distance of 9.6 m from the point of projection. ' + GE + ' How high above the sea is the point of projection?',
    [h, d, G * t, G * t * t], 'm',
    r'高度只由時間決定：$h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(1.2)^2=%s$ m（9.6 m 及拋出速率 $8.0$ m s$^{-1}$ 不需要）。9.60 m 是水平距離；%s m 是 $gt$；%s m 漏了 $\frac{1}{2}$。' % (f(h), f(G * t), f(G * t * t)),
    r'The height depends only on the time: $h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(1.2)^2=%s$ m (9.6 m and the speed $8.0$ m s$^{-1}$ are not needed). 9.60 m is the horizontal distance; %s m is $gt$; %s m omits $\frac{1}{2}$.' % (f(h), f(G * t), f(G * t * t)))

# ---- MC39 中：消防船水炮
u, H = 25.0, 4.5; t = tfall(H); x = u * t
mcn(2, r'消防船上的水炮把水水平射出，水離開炮口時的速率為 25 m s$^{-1}$，炮口在海面之上 4.5 m。視水為一連串質點。' + GZ + '水落在海面上的位置與炮口的水平距離是多少？',
    r'A water cannon on a fireboat shoots water horizontally. The water leaves the nozzle at 25 m s$^{-1}$, and the nozzle is 4.5 m above the sea. Treat the water as a stream of particles. ' + GE + ' What is the horizontal distance from the nozzle to the point where the water hits the sea?',
    [x, u * math.sqrt(H / G), u * H / G, u * 2 * H / G], 'm',
    r'$t=\sqrt{\dfrac{2(4.5)}{9.81}}=%s$ s，$x=25\times%s=%s$ m。%s m 漏了 2；%s m 及 %s m 都忘記開方。' % (f(t), f(t), f(x), f(u * math.sqrt(H / G)), f(u * H / G), f(u * 2 * H / G)),
    r'$t=\sqrt{\dfrac{2(4.5)}{9.81}}=%s$ s, $x=25\times%s=%s$ m. %s m omits the 2; %s m and %s m both forget the square root.' % (f(t), f(t), f(x), f(u * math.sqrt(H / G)), f(u * H / G), f(u * 2 * H / G)))

# ---- MC40 中：判斷題—由頻閃照片得出的結論
z, e = o3('1', '2', '12', '123')
mco(2, r'一個被水平拋出的小球的頻閃照片中，相鄰影像的時間間隔相同。忽略空氣阻力。由照片可得出以下哪些結論？\\ (1) 相鄰影像之間的水平距離相同。\\ (2) 相鄰影像之間的垂直距離逐次增加。\\ (3) 相鄰影像之間的垂直距離之比為 1 : 2 : 3 : …',
    r'In a stroboscopic photograph of a small ball thrown horizontally, the time interval between neighbouring images is constant. Neglect air resistance. Which of the following conclusions can be drawn from the photograph?\\ (1) The horizontal distances between neighbouring images are equal.\\ (2) The vertical distances between neighbouring images increase successively.\\ (3) The vertical distances between neighbouring images are in the ratio 1 : 2 : 3 : …',
    z, e, 'C', r'水平勻速，(1) 正確。垂直方向由靜止勻加速，相等時間內的垂直距離之比為 1 : 3 : 5 : …，逐次增加，(2) 正確而 (3) 錯誤。',
    r'The horizontal motion is uniform, so (1) is correct. Vertically the ball accelerates uniformly from rest, so the vertical distances in equal time intervals are in the ratio 1 : 3 : 5 : …; they increase, so (2) is correct and (3) is wrong.')

# ===================== 難 =====================
# ---- MC41 難：樓梯
u, sh, sw = 1.9, 0.18, 0.28
n = 1
while 0.5 * G * (n * sw / u) ** 2 < n * sh:
    n += 1
NSTEP = n
b41 = ''
pts = [(0, 3.0)]
for k in range(1, 6):
    pts += [(k * 0.9, 3.0 - (k - 1) * 0.6), (k * 0.9, 3.0 - k * 0.6)]
b41 += r'\draw[thick] (-0.3,3.0) -- ' + ' -- '.join('(%.2f,%.2f)' % p for p in pts) + ' -- (5.6,0.0);'
b41 += ball(0.81, 3.09) + uarr(0.86, 3.09, '1.9 m s$^{-1}$', 0.9)
for k in range(1, 5):
    b41 += r'\node[font=\footnotesize] at (%.2f,%.2f) {%d};' % (k * 0.9 + 0.45, 3.0 - k * 0.6 + 0.15, k)
b41 += r'\draw[gray,dashed] (4.5,0.6) -- (5.1,0.6);' + dimv(4.95, 0.0, 0.6, '0.18 m', 'right') + r'\draw[gray,dashed] (3.6,1.2) -- (3.6,1.6) (4.5,0.6) -- (4.5,1.6);' + dimh(3.6, 4.5, 1.45, '0.28 m', 'above')
mco(3, r'一個球以 1.9 m s$^{-1}$ 的速率從樓梯頂部的邊緣水平滾出。每級樓梯高 0.18 m、闊 0.28 m（圖中不按比例，各級的編號如圖所示）。' + GZ + '球首先落在哪一級上？',
    r'A ball rolls horizontally off the top edge of a flight of stairs at 1.9 m s$^{-1}$. Each step is 0.18 m high and 0.28 m wide (figure not to scale; the steps are numbered as shown). ' + GE + ' On which step does the ball land first?',
    ['第 1 級', '第 2 級', '第 3 級', '第 4 級'], ['step 1', 'step 2', 'step 3', 'step 4'], 'ABCD'[NSTEP - 1],
    r'球經過第 $n$ 級外邊緣時 $x=0.28n$，$t=\dfrac{0.28n}{1.9}$，已下落 $y=\frac{1}{2}(9.81)t^2$。要 $y\ge0.18n$ 球才會落在第 $n$ 級上：$n\ge\dfrac{0.18\times2\times1.9^2}{9.81\times0.28^2}=%s$，所以是第 %d 級。（例如 $n=1$ 時 $y=%s$ m，小於 0.18 m，球越過第 1 級；$n=2$ 時 $y=%s$ m，大於 0.36 m，球在到達第 2 級外邊緣前已落在第 2 級上。）' % (f(2 * sh * u * u / (G * sw * sw)), NSTEP, f(0.5 * G * (sw / u) ** 2), f(0.5 * G * (2 * sw / u) ** 2)),
    r'When the ball passes the outer edge of step $n$, $x=0.28n$, $t=\dfrac{0.28n}{1.9}$ and it has fallen $y=\frac{1}{2}(9.81)t^2$. It lands on step $n$ when $y\ge0.18n$: $n\ge\dfrac{0.18\times2\times1.9^2}{9.81\times0.28^2}=%s$, so it is step %d. (For example, at $n=1$, $y=%s$ m, less than 0.18 m, so the ball clears step 1; at $n=2$, $y=%s$ m, more than 0.36 m, so the ball lands on step 2 before reaching its outer edge.)' % (f(2 * sh * u * u / (G * sw * sw)), NSTEP, f(0.5 * G * (sw / u) ** 2), f(0.5 * G * (2 * sw / u) ** 2)),
    fig=T(b41))

# ---- MC42 難：頻閃照片求閃光間隔再求速率
y3, dx = 0.110, 0.040
Tq = math.sqrt(2 * y3 / G) / 3; u42 = dx / Tq
imgs = ''
for k in range(4):
    yy = -(k / 3) ** 2 * 3.0
    imgs += r'\fill (%.3f,%.3f) circle (0.09); \node[above right,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%d};' % (0.5 + k * 1.0, yy, 0.5 + k * 1.0, yy, k)
fig42 = T(imgs
          + r'\draw[gray,dashed] (0.5,0) -- (4.2,0) (3.5,-3.0) -- (4.2,-3.0);' + dimv(4.1, -3.0, 0, '11.0 cm', 'right')
          + dimh(0.5, 1.5, 0.75, '4.0 cm', 'above'))
mcn(3, r'圖中顯示一個被水平拋出的小球的頻閃照片（不按比例），影像 0 在拋出的一刻拍下。相鄰影像之間的水平距離為 4.0 cm，而影像 3 在影像 0 之下 11.0 cm。' + GZ + '小球被拋出時的速率是多少？',
    r'The figure shows a stroboscopic photograph of a small ball thrown horizontally (not to scale). Image 0 was taken at the instant of projection. The horizontal distance between neighbouring images is 4.0 cm, and image 3 is 11.0 cm below image 0. ' + GE + ' At what speed was the ball thrown?',
    [u42, dx / (3 * Tq), y3 / (3 * Tq), 3 * dx / math.sqrt(2 * y3 / G) * 3], 'm s$^{-1}$',
    r'$\frac{1}{2}g(3T)^2=0.110$，$3T=\sqrt{\dfrac{2(0.110)}{9.81}}=%s$ s，$T=%s$ s。$u=\dfrac{0.040}{T}=%s$ m s$^{-1}$。%s m s$^{-1}$ 把 $3T$ 當作閃光間隔；%s m s$^{-1}$ 誤把垂直距離 0.110 m 除以 $3T$；%s m s$^{-1}$ 多乘了 3。' % (f(3 * Tq), f(Tq), f(u42), f(dx / (3 * Tq)), f(y3 / (3 * Tq)), f(9 * dx / math.sqrt(2 * y3 / G))),
    r'$\frac{1}{2}g(3T)^2=0.110$, so $3T=\sqrt{\dfrac{2(0.110)}{9.81}}=%s$ s and $T=%s$ s. $u=\dfrac{0.040}{T}=%s$ m s$^{-1}$. %s m s$^{-1}$ takes $3T$ as the flash interval; %s m s$^{-1}$ wrongly divides the vertical distance 0.110 m by $3T$; %s m s$^{-1}$ multiplies by an extra 3.' % (f(3 * Tq), f(Tq), f(u42), f(dx / (3 * Tq)), f(y3 / (3 * Tq)), f(9 * dx / math.sqrt(2 * y3 / G))),
    fig=fig42)

# ---- MC43 難：彈簧發射器（能量）
E, m, H = 0.20, 0.025, 1.10; u = math.sqrt(2 * E / m); t = tfall(H); x = u * t
mcn(3, r'一部玩具發射器的彈簧儲存了 0.20 J 的能量。發射器放在 1.10 m 高的桌邊，把一個 0.025 kg 的小球水平射出，彈簧的能量全部轉為小球的動能。' + GZ + '小球落地點與桌邊正下方的距離是多少？',
    r'The spring of a toy launcher stores 0.20 J of energy. The launcher is at the edge of a table 1.10 m high and fires a 0.025 kg ball horizontally; all the energy of the spring is converted into the kinetic energy of the ball. ' + GE + ' How far from the point directly below the edge of the table does the ball land?',
    [x, math.sqrt(E / m) * t, (E / m) * t, u * 2 * H / G], 'm',
    r'$\frac{1}{2}mu^2=0.20$，$u=\sqrt{\dfrac{2(0.20)}{0.025}}=%s$ m s$^{-1}$；$t=\sqrt{\dfrac{2(1.10)}{9.81}}=%s$ s；$x=%s$ m。%s m 在動能式中漏了 $\frac{1}{2}$；%s m 以為 $u=E/m$；%s m 求時間時忘記開方。' % (f(u), f(t), f(x), f(math.sqrt(E / m) * t), f(E / m * t), f(u * 2 * H / G)),
    r'$\frac{1}{2}mu^2=0.20$, so $u=\sqrt{\dfrac{2(0.20)}{0.025}}=%s$ m s$^{-1}$; $t=\sqrt{\dfrac{2(1.10)}{9.81}}=%s$ s; $x=%s$ m. %s m omits $\frac{1}{2}$ in the KE formula; %s m takes $u=E/m$; %s m forgets the square root when finding the time.' % (f(u), f(t), f(x), f(math.sqrt(E / m) * t), f(E / m * t), f(u * 2 * H / G)))

# ---- MC44 難：會否擊中牆壁
u, H, Dw = 9.0, 1.6, 6.3; t = tfall(H); x = u * t; gapw = Dw - x
mco(3, r'一個球以 9.0 m s$^{-1}$ 的速率從離地 1.6 m 的高度被水平拋向一幅垂直牆壁，拋出點與牆壁的水平距離為 6.3 m。' + GZ + '以下哪項描述是正確的？',
    r'A ball is thrown horizontally at 9.0 m s$^{-1}$ from a height of 1.6 m above the ground towards a vertical wall. The horizontal distance from the point of projection to the wall is 6.3 m. ' + GE + ' Which of the following descriptions is correct?',
    [r'球擊中牆壁，擊中點離地 %s m。' % f(abs(H - 0.5 * G * (Dw / u) ** 2)),
     r'球剛好在牆腳落地。', r'球擊中牆壁，擊中點與拋出點同高。', r'球落在離牆 %s m 的地上。' % f(gapw)],
    [r'The ball hits the wall %s m above the ground.' % f(abs(H - 0.5 * G * (Dw / u) ** 2)),
     r'The ball lands exactly at the foot of the wall.', r'The ball hits the wall at the same height as the point of projection.', r'The ball lands on the ground %s m from the wall.' % f(gapw)],
    'D', r'$t=\sqrt{\dfrac{2(1.6)}{9.81}}=%s$ s，水平射程 $=9.0\times%s=%s$ m，小於 6.3 m，所以球在到達牆壁前已落地，落點離牆 $6.3-%s=%s$ m。若誤以為球能到達牆壁，計 $t=6.3\div9.0=0.70$ s 得下落 %s m，比 1.6 m 還多，並不可能（A 的數值由此而來）。' % (f(t), f(t), f(x), f(x), f(gapw), f(0.5 * G * 0.49)),
    r'$t=\sqrt{\dfrac{2(1.6)}{9.81}}=%s$ s; range $=9.0\times%s=%s$ m, which is less than 6.3 m, so the ball lands before reaching the wall, %s m from it ($6.3-%s$). Wrongly assuming it reaches the wall, $t=6.3\div9.0=0.70$ s gives a drop of %s m, more than 1.6 m, which is impossible (the value in A comes from this).' % (f(t), f(t), f(x), f(gapw), f(x), f(0.5 * G * 0.49)))

# ---- MC45 難：水平距離等於下落距離的時刻
u = 3.0; tq = 2 * u / G
mcn(3, r'一個球以 3.0 m s$^{-1}$ 的速率從高處被水平拋出。' + GZ + '拋出後多久，球的水平位移的大小等於其下落的距離？（球仍在空中）',
    r'A ball is thrown horizontally at 3.0 m s$^{-1}$ from a height. ' + GE + ' How long after projection is the magnitude of the horizontal displacement of the ball equal to the distance it has fallen? (The ball is still in the air.)',
    [tq, u / G, 4 * u / G, math.sqrt(2 * u / G)], 's',
    r'$ut=\frac{1}{2}gt^2$，$t=\dfrac{2u}{g}=\dfrac{2(3.0)}{9.81}=%s$ s。%s s 是 $u/g$（垂直分速度等於水平分速度的時刻）；%s s 是 $4u/g$；%s s 錯誤開方。' % (f(tq), f(u / G), f(4 * u / G), f(math.sqrt(2 * u / G))),
    r'$ut=\frac{1}{2}gt^2$ gives $t=\dfrac{2u}{g}=\dfrac{2(3.0)}{9.81}=%s$ s. %s s is $u/g$ (when the vertical velocity equals the horizontal velocity); %s s is $4u/g$; %s s takes a wrong square root.' % (f(tq), f(u / G), f(4 * u / G), f(math.sqrt(2 * u / G))))

# ---- MC46 難：單擺繩在最低點斷開（能量）
dh, H = 0.45, 1.30; v = math.sqrt(2 * G * dh); t = tfall(H); x = v * t
mcn(3, r'一個擺錘由靜止釋放，下降 0.45 m 到達最低點時，擺線剛好斷開。此時擺錘在地面之上 1.30 m。' + GZ + '擺錘落地點與擺線斷開時擺錘正下方的點的水平距離是多少？',
    r'A pendulum bob is released from rest. When it has descended 0.45 m to its lowest point, the string breaks. At that moment the bob is 1.30 m above the ground. ' + GE + ' What is the horizontal distance between the landing point and the point directly below the bob at the instant the string breaks?',
    [x, v * tfall(H + dh), 2 * x, 2 * G * dh * t], 'm',
    r'在最低點擺錘的速度是水平的。$mg(0.45)=\frac{1}{2}mv^2$，$v=\sqrt{2(9.81)(0.45)}=%s$ m s$^{-1}$；$t=\sqrt{\dfrac{2(1.30)}{9.81}}=%s$ s；$x=%s$ m。%s m 錯把下落高度當作 1.75 m；%s m 錯把時間加倍；%s m 忘記把 $v^2$ 開方。' % (f(v), f(t), f(x), f(v * tfall(H + dh)), f(2 * x), f(2 * G * dh * t)),
    r'At the lowest point the velocity is horizontal. $mg(0.45)=\frac{1}{2}mv^2$ gives $v=\sqrt{2(9.81)(0.45)}=%s$ m s$^{-1}$; $t=\sqrt{\dfrac{2(1.30)}{9.81}}=%s$ s; $x=%s$ m. %s m wrongly uses 1.75 m as the height fallen; %s m doubles the time; %s m forgets to take the square root of $v^2$.' % (f(v), f(t), f(x), f(v * tfall(H + dh)), f(2 * x), f(2 * G * dh * t)))

# ---- MC47 難：光滑斜道再離開桌邊
Hr, h = 0.60, 0.90; v = math.sqrt(2 * G * Hr); x = v * tfall(h)
mcn(3, r'一個小木塊由靜止從光滑彎道上滑下，彎道頂端在桌面之上 0.60 m。木塊在桌邊以水平速度離開彎道，桌高 0.90 m。' + GZ + '木塊落地點與桌邊正下方的距離是多少？',
    r'A small block slides from rest down a smooth curved track whose top is 0.60 m above the table top. The block leaves the track horizontally at the edge of the table, which is 0.90 m high. ' + GE + ' How far from the point directly below the edge of the table does the block land?',
    [x, math.sqrt(Hr * h), math.sqrt(2 * Hr * h), 2 * G * Hr * tfall(h)], 'm',
    r'$v=\sqrt{2g(0.60)}=%s$ m s$^{-1}$，$t=\sqrt{\dfrac{2(0.90)}{9.81}}=%s$ s，$x=vt=2\sqrt{(0.60)(0.90)}=%s$ m（與 $g$ 無關）。%s m 漏了兩個 2；%s m 漏了一個 2；%s m 忘記把 $v^2$ 開方。' % (f(v), f(tfall(h)), f(x), f(math.sqrt(Hr * h)), f(math.sqrt(2 * Hr * h)), f(2 * G * Hr * tfall(h))),
    r'$v=\sqrt{2g(0.60)}=%s$ m s$^{-1}$, $t=\sqrt{\dfrac{2(0.90)}{9.81}}=%s$ s, $x=vt=2\sqrt{(0.60)(0.90)}=%s$ m (independent of $g$). %s m omits both factors of 2; %s m omits one factor of 2; %s m forgets to take the square root of $v^2$.' % (f(v), f(tfall(h)), f(x), f(math.sqrt(Hr * h)), f(math.sqrt(2 * Hr * h)), f(2 * G * Hr * tfall(h))),
    fig=T(ground(-0.4, 5.6) + r'\draw[thick,fill=gray!25] (0,1.88) rectangle (2.4,2.0);'
          + r'\draw[thick] (0.2,1.88) -- (0.2,0) (2.2,1.88) -- (2.2,0);'
          + r'\draw[thick] (0.3,3.4) .. controls (0.5,2.1) and (1.4,2.0) .. (2.4,2.0);'
          + r'\fill[gray] (0.33,3.27) rectangle ++(0.2,0.2);' + para(2.4, 2.06, 4.6, 0.06)
          + r'\draw[gray,dashed] (0.3,3.4) -- (3.0,3.4);' + dimv(2.8, 2.0, 3.4, '0.60 m', 'right') + dimv(-0.4, 0, 2.0, '0.90 m', 'left')))

# ---- MC48 難：子彈射入木塊（動量）
m, M, v0, H = 0.010, 1.49, 300.0, 1.0; V = m * v0 / (m + M); t = tfall(H); x = V * t
mcn(3, r'一個 1.49 kg 的木塊靜止在 1.0 m 高的桌面邊緣。一顆 0.010 kg 的子彈以 300 m s$^{-1}$ 的水平速度射入木塊並留在其中，木塊隨即水平飛離桌邊。' + GZ + '木塊落地點與桌邊正下方的距離是多少？',
    r'A 1.49 kg block rests at the edge of a table 1.0 m high. A 0.010 kg bullet moving horizontally at 300 m s$^{-1}$ embeds itself in the block, and the block immediately flies off the table horizontally. ' + GE + ' How far from the point directly below the edge of the table does the block land?',
    [x, V * math.sqrt(H / G), math.sqrt(m * v0 ** 2 / (m + M)) * t, v0 * t], 'm',
    r'動量守恆：$0.010\times300=1.50V$，$V=%s$ m s$^{-1}$；$t=\sqrt{\dfrac{2(1.0)}{9.81}}=%s$ s；$x=%s$ m。%s m 漏了 2；%s m 錯用動能守恆（射入過程有動能損失）；%s m 用了子彈的速率。' % (f(V), f(t), f(x), f(V * math.sqrt(H / G)), f(math.sqrt(m * v0 ** 2 / (m + M)) * t), f(v0 * t)),
    r'Conservation of momentum: $0.010\times300=1.50V$, $V=%s$ m s$^{-1}$; $t=\sqrt{\dfrac{2(1.0)}{9.81}}=%s$ s; $x=%s$ m. %s m omits the 2; %s m wrongly conserves kinetic energy (KE is lost when the bullet embeds); %s m uses the speed of the bullet.' % (f(V), f(t), f(x), f(V * math.sqrt(H / G)), f(math.sqrt(m * v0 ** 2 / (m + M)) * t), f(v0 * t)))

# ---- MC49 難：先後滾出的兩粒彈珠
mco(3, r'彈珠 X 以 1.5 m s$^{-1}$ 的速率從桌邊水平滾出，0.20 s 後，相同的彈珠 Y 以相同的速率從同一點水平滾出。兩粒彈珠都落在水平地面上。忽略空氣阻力。在兩粒彈珠都在空中的期間，以下哪些陳述是正確的？\\ (1) X 和 Y 之間的水平距離保持不變。\\ (2) X 和 Y 之間的垂直距離保持不變。\\ (3) Y 比 X 遲 0.20 s 落地。',
    r'Marble X rolls horizontally off the edge of a table at 1.5 m s$^{-1}$. 0.20 s later, an identical marble Y rolls horizontally off the same point at the same speed. Both land on level ground. Neglect air resistance. While both marbles are in the air, which of the following statements are correct?\\ (1) The horizontal distance between X and Y stays constant.\\ (2) The vertical distance between X and Y stays constant.\\ (3) Y reaches the ground 0.20 s after X.',
    ['只有 (1)', '只有 (2)', '只有 (3)', '只有 (1) 和 (3)'], ['(1) only', '(2) only', '(3) only', '(1) and (3) only'],
    'D', r'兩者水平速度相同，水平距離一直是 $1.5\times0.20=0.30$ m，(1) 正確。X 的垂直速度一直比 Y 大 $g(0.20)$，兩者的垂直距離不斷增加，(2) 錯誤。兩者飛行時間相同，所以 Y 遲 0.20 s 落地，(3) 正確。',
    r'They have the same horizontal velocity, so the horizontal separation stays at $1.5\times0.20=0.30$ m: (1) is correct. X’s vertical velocity is always $g(0.20)$ greater than Y’s, so the vertical separation keeps increasing: (2) is wrong. Their times of flight are equal, so Y lands 0.20 s later: (3) is correct.')

# ---- MC50 難：輸送帶速率範圍
H, x1, x2 = 1.2, 0.80, 2.0; t = tfall(H); umin, umax = x1 / t, x2 / t
mco(3, r'沙粒從輸送帶末端水平離開後，落入下方的貨車車斗。車斗底部在輸送帶末端之下 1.2 m，車斗底部前後兩端與輸送帶末端的水平距離分別為 0.80 m 和 2.0 m（車斗兩旁的高度可忽略不計）。' + GZ + '以下哪一個輸送帶速率會令沙粒不能落入車斗？',
    r'Sand leaves the end of a conveyor belt horizontally and falls into the tray of a lorry below. The floor of the tray is 1.2 m below the end of the belt, and its near and far ends are at horizontal distances of 0.80 m and 2.0 m from the end of the belt (the height of the sides of the tray is negligible). ' + GE + ' Which of the following belt speeds would NOT let the sand land in the tray?',
    ['1.2 m s$^{-1}$', '2.0 m s$^{-1}$', '2.8 m s$^{-1}$', '3.5 m s$^{-1}$'], None, 'A',
    r'$t=\sqrt{\dfrac{2(1.2)}{9.81}}=%s$ s。要 $0.80\le ut\le2.0$：$%s\text{ m s}^{-1}\le u\le%s\text{ m s}^{-1}$。1.2 m s$^{-1}$ 低於下限，沙粒落在車斗之前（射程只有 %s m）；其餘三個速率都在範圍內。' % (f(t), f(umin), f(umax), f(1.2 * t)),
    r'$t=\sqrt{\dfrac{2(1.2)}{9.81}}=%s$ s. We need $0.80\le ut\le2.0$, i.e. $%s\text{ m s}^{-1}\le u\le%s\text{ m s}^{-1}$. 1.2 m s$^{-1}$ is below the lower limit, so the sand falls short of the tray (range only %s m); the other three speeds are all within the range.' % (f(t), f(umin), f(umax), f(1.2 * t)))

# ======================================================================
# SQ（30 題）
# ======================================================================
def M(s):
    return r' \quad ' + s


def water(x0, x1, y=0.0):
    b = r'\fill[gray!12] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0, y - 0.35, x1, y)
    b += r'\draw[thick] (%.2f,%.2f)' % (x0, y)
    x = x0
    while x < x1 - 0.01:
        b += r' .. controls (%.2f,%.2f) and (%.2f,%.2f) .. (%.2f,%.2f)' % (x + 0.12, y + 0.08, x + 0.28, y + 0.08, x + 0.4, y)
        x += 0.4
    return b + ';'


def plane(x, y):
    """簡單側視飛機（機頭向右）。"""
    return (r'\draw[thick,fill=white] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (x - 1.0, y + 0.1, x + 0.5, y + 0.1, x + 0.7, y - 0.05, x - 1.0, y - 0.12)
            + r'\draw[thick,fill=white] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (x - 1.0, y + 0.1, x - 1.05, y + 0.5, x - 0.75, y + 0.1)
            + r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.3, y, x - 0.05, y - 0.35))


# ---- SQ1 易：桌邊彈珠
u, H = 1.5, 0.88; t = tfall(H); x = u * t
sq(1, r'一粒彈珠以 1.5 m s$^{-1}$ 的速率從 0.88 m 高的桌邊水平滾出，落在地上（圖 1）。' + GZ,
   r'A marble rolls horizontally off the edge of a table 0.88 m high at 1.5 m s$^{-1}$ and lands on the floor (Figure 1). ' + GE,
   [P(2, 3, r'求彈珠在空中的時間。', r'Find the time the marble spends in the air.',
      r'$0.88=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'),
      r'$0.88=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'求彈珠落地點與桌邊正下方的距離。', r'Find the distance between the landing point and the point directly below the edge of the table.',
      r'$x=ut=1.5\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'),
      r'$x=ut=1.5\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), '1M+1A'),
    P(2, 3, r'另一粒相同的彈珠以 3.0 m s$^{-1}$ 的速率從同一桌邊水平滾出。與第一粒比較，它在空中的時間及落地點與桌邊正下方的距離有何不同？',
      r'An identical marble rolls horizontally off the same edge at 3.0 m s$^{-1}$. Compared with the first marble, how do its time in the air and the distance of its landing point from the point below the edge differ?',
      r'時間相同（只由高度決定）。' + M('1') + r'\\ 距離是兩倍，即 %s m。' % f(2 * x) + M('1'),
      r'The time is the same (it depends only on the height).' + M('1') + r'\\ The distance is doubled, i.e. %s m.' % f(2 * x) + M('1'), '1+1')],
   fig=scene('table', 2.3, 4.2, '1.5 m s$^{-1}$', '0.88 m', '$x$'), cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ2 易：橋上拋石
H, d = 14.0, 9.0; t = tfall(H); u = d / t
f2 = T(water(-0.4, 5.6) + r'\draw[thick,fill=gray!25] (-0.4,2.6) rectangle (2.0,2.85); \draw[thick] (0.6,2.6) -- (0.6,-0.35) (1.0,2.6) -- (1.0,-0.35);'
       + para(2.0, 2.94, 4.6, 0.0) + ball(2.0, 2.94) + uarr(2.05, 2.94, '$u$', 0.8)
       + r'\draw[gray,dashed] (2.0,2.6) -- (2.0,0);' + dimv(2.3, 0, 2.6, '14.0 m', 'right') + dimh(2.0, 4.6, -0.65, '9.0 m'))
sq(1, r'小明站在橋上，在河面之上 14.0 m 的高度把一塊石水平拋出，石落在河面上與拋出點正下方相距 9.0 m 的位置（圖 1）。' + GZ,
   r'Siu Ming stands on a bridge and throws a stone horizontally from 14.0 m above the river. The stone lands on the river at 9.0 m from the point directly below the point of projection (Figure 1). ' + GE,
   [P(2, 3, r'求石在空中的時間。', r'Find the time the stone spends in the air.',
      r'$14.0=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'),
      r'$14.0=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'求石被拋出時的速率。', r'Find the speed at which the stone was thrown.',
      r'$u=\dfrac{9.0}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(u) + M('1A'),
      r'$u=\dfrac{9.0}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(u) + M('1A'), '1M+1A'),
    P(2, 3, r'小明的朋友說：「用力把石拋得快一點，石便會較快到達河面。」這說法是否正確？解釋你的答案。',
      r'Siu Ming’s friend says, ‘If you throw the stone faster, it will reach the river sooner.’ Is this correct? Explain your answer.',
      r'不正確。' + M('1') + r'\\ 拋出時的垂直速度仍是零，下落高度不變，所以時間不變（只有水平射程增加）。' + M('1'),
      r'No.' + M('1') + r'\\ The initial vertical velocity is still zero and the height is unchanged, so the time is unchanged (only the range increases).' + M('1'), '1+1')],
   fig=f2, cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ3 易：分兩欄列表
u, H = 3.5, 2.45; t = tfall(H); x = u * t
blank = r'\rule{1.6cm}{0.4pt}'
sq(1, r'一個球以 3.5 m s$^{-1}$ 的速率從 2.45 m 高的圍牆頂被水平拋出，落在地上。' + GZ + r'取向右（拋出方向）和向下為正。',
   r'A ball is thrown horizontally at 3.5 m s$^{-1}$ from the top of a wall 2.45 m high and lands on the ground. ' + GE + r' Take rightwards (the direction of projection) and downwards as positive.',
   [P(3, 3, r'抄寫並完成下表。', r'Copy and complete the table.',
      r'水平：$u_x=3.5$ m s$^{-1}$、$a_x=0$' + M('1') + r'\\ 垂直：$u_y=0$' + M('1') + r'\\ $a_y=9.81$ m s$^{-2}$、$s_y=2.45$ m' + M('1'),
      r'Horizontal: $u_x=3.5$ m s$^{-1}$, $a_x=0$' + M('1') + r'\\ Vertical: $u_y=0$' + M('1') + r'\\ $a_y=9.81$ m s$^{-2}$, $s_y=2.45$ m' + M('1'), '1+1+1'),
    P(2, 3, r'求球在空中的時間。', r'Find the time the ball spends in the air.',
      r'$2.45=0+\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'),
      r'$2.45=0+\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(1, 2, r'求球落地點與牆腳的距離。', r'Find the distance between the landing point and the foot of the wall.',
      r'$x=3.5\times%s=%s$ m' % (f(t), f(x)) + M('1A'), r'$x=3.5\times%s=%s$ m' % (f(t), f(x)) + M('1A'), '1A')],
   fig_zh=tab([[' ', r'\textbf{水平方向}', r'\textbf{垂直方向}'], ['初速度', '$u_x=$ ' + blank, '$u_y=$ ' + blank],
               ['加速度', '$a_x=$ ' + blank, '$a_y=$ ' + blank], ['位移', '$s_x=$ ?', '$s_y=$ ' + blank]], '|l|c|c|'),
   fig_en=tab([[' ', r'\textbf{Horizontal}', r'\textbf{Vertical}'], ['initial velocity', '$u_x=$ ' + blank, '$u_y=$ ' + blank],
               ['acceleration', '$a_x=$ ' + blank, '$a_y=$ ' + blank], ['displacement', '$s_x=$ ?', '$s_y=$ ' + blank]], '|l|c|c|'))

# ---- SQ4 易：飛機投下糧食包
u, H = 50.0, 125.0; t = tfall(H); x = u * t
f4 = T(ground(-0.4, 7.0) + plane(1.0, 3.2) + ball(0.75, 2.85) + para(0.75, 2.85, 5.6, 0.09, 'dashed') + ball(5.6, 0.09)
       + r'\draw[thick,%s] (1.9,3.6) -- (2.9,3.6) node[midway,above] {50 m s$^{-1}$};' % AR
       + r'\draw[gray,dashed] (0.75,2.85) -- (0.75,0);' + dimv(0.3, 0, 2.85, '125 m', 'left') + dimh(0.75, 5.6, -0.45, '$x$'))
sq(1, r'一架飛機以 50 m s$^{-1}$ 的速度在 125 m 的高度水平飛行，在某一刻投下一個糧食包（圖 1，不按比例）。' + GZ,
   r'An aircraft flies horizontally at 50 m s$^{-1}$ at a height of 125 m and releases a food parcel (Figure 1, not to scale). ' + GE,
   [P(2, 3, r'求糧食包落地所需的時間。', r'Find the time taken for the parcel to reach the ground.',
      r'$125=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$125=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'求糧食包由投下至落地期間所移動的水平距離 $x$。', r'Find the horizontal distance $x$ travelled by the parcel from release to landing.',
      r'$x=50\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), r'$x=50\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), '1M+1A'),
    P(2, 3, r'飛機保持原來的速度飛行。糧食包落地的一刻，飛機在糧食包的甚麼位置？解釋你的答案。',
      r'The aircraft keeps flying at the same velocity. Where is the aircraft relative to the parcel at the instant the parcel lands? Explain your answer.',
      r'在糧食包的正上方。' + M('1') + r'\\ 糧食包的水平速度一直等於飛機的速度（50 m s$^{-1}$），因水平方向不受力。' + M('1'),
      r'Directly above the parcel.' + M('1') + r'\\ The horizontal velocity of the parcel always equals that of the aircraft (50 m s$^{-1}$) as there is no horizontal force.' + M('1'), '1+1')],
   fig=f4, cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ5 易：噴水池的水平水管
H, d = 0.60, 1.8; t = tfall(H); u = d / t
f5 = T(water(-0.4, 4.6) + r'\draw[thick,fill=gray!25] (-0.4,1.7) rectangle (1.5,1.95);' + r'\draw[thick] (0.5,1.7) -- (0.5,-0.35);'
       + para(1.5, 1.82, 4.1, 0.0) + uarr(1.55, 1.82, '$u$', 0.7) + r'\draw[gray,dashed] (1.5,1.7) -- (1.5,0);'
       + dimv(1.2, 0, 1.82, '0.60 m', 'left') + dimh(1.5, 4.1, -0.65, '1.8 m'))
sq(1, r'噴水池中一條水平水管的管口在水面之上 0.60 m，水從管口水平射出後落在水面上與管口正下方相距 1.8 m 的位置（圖 1）。視水為一連串質點。' + GZ,
   r'The outlet of a horizontal pipe in a fountain is 0.60 m above the water surface. Water leaves the outlet horizontally and lands on the water surface 1.8 m from the point directly below the outlet (Figure 1). Treat the water as a stream of particles. ' + GE,
   [P(2, 3, r'求水由管口落到水面所需的時間。', r'Find the time taken for the water to fall from the outlet to the water surface.',
      r'$0.60=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$0.60=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'求水離開管口時的速率 $u$。', r'Find the speed $u$ of the water leaving the outlet.',
      r'$u=\dfrac{1.8}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(u) + M('1A'), r'$u=\dfrac{1.8}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(u) + M('1A'), '1M+1A'),
    P(1, 2, r'水柱的形狀是甚麼曲線？', r'What is the shape of the curve formed by the water jet?',
      r'拋物線' + M('1'), r'A parabola' + M('1'), '1')],
   fig=f5, cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ6 易：飛鏢
u, d = 14.0, 2.1; t = d / u; y = 0.5 * G * t * t
sq(1, r'一名學生把飛鏢以 14 m s$^{-1}$ 的速率水平擲出，擲出時飛鏢正對準 2.1 m 外鏢靶上的紅心。' + GZ,
   r'A student throws a dart horizontally at 14 m s$^{-1}$, aimed directly at the bull’s-eye of a dartboard 2.1 m away. ' + GE,
   [P(2, 2, r'求飛鏢到達鏢靶所需的時間。', r'Find the time taken for the dart to reach the board.',
      r'$t=\dfrac{2.1}{14}$' + M('1M') + r'\\ $=%s$ s' % f(t) + M('1A'), r'$t=\dfrac{2.1}{14}$' + M('1M') + r'\\ $=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 3, r'飛鏢擊中鏢靶的位置在紅心之下多少？', r'How far below the bull’s-eye does the dart hit the board?',
      r'$y=\frac{1}{2}(9.81)(%s)^2$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(y) + M('1A'), r'$y=\frac{1}{2}(9.81)(%s)^2$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(y) + M('1A'), '1M+1A'),
    P(2, 3, r'該學生想擊中紅心，但擲出點的高度不變。提出一個方法，並解釋為何這方法有效。',
      r'The student wants to hit the bull’s-eye without changing the height of the point of release. Suggest one method and explain why it works.',
      r'把飛鏢擲得較快（或瞄準紅心之上）。' + M('1') + r'\\ 速率較大時到達鏢靶的時間較短，下落距離較小（或瞄高以抵消下落距離）。' + M('1'),
      r'Throw the dart faster (or aim above the bull’s-eye).' + M('1') + r'\\ A higher speed means less time to reach the board, so it falls a smaller distance (or aiming higher compensates for the drop).' + M('1'), '1+1')])

# ---- SQ7 易：天台
u, H = 7.5, 32.0; t = tfall(H); x = u * t
sq(1, r'一個球以 7.5 m s$^{-1}$ 的速率從 32 m 高的天台邊緣被水平拋出，落在大廈旁的水平地面上。' + GZ,
   r'A ball is thrown horizontally at 7.5 m s$^{-1}$ from the edge of a rooftop 32 m high and lands on the level ground beside the building. ' + GE,
   [P(2, 3, r'求球在空中的時間。', r'Find the time the ball spends in the air.',
      r'$32=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$32=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'求球落地點與大廈的距離。', r'Find the distance between the landing point and the building.',
      r'$x=7.5\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), r'$x=7.5\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), '1M+1A'),
    P(1, 1, r'寫出球落地前一刻其速度的水平分量。', r'State the horizontal component of the ball’s velocity just before it lands.',
      r'7.5 m s$^{-1}$（不變）' + M('1'), r'7.5 m s$^{-1}$ (unchanged)' + M('1'), '1')])

# ---- SQ8 易：方格頻閃照片
sc = 0.4  # 每格 5.0 cm 畫成 0.4 單位
g8 = r'\draw[step=%.1f,gray!60,very thin] (0,-4.0) grid (4.4,0.4);' % sc
for k in range(4):
    yy = -0.5 * G * (0.1 * k) ** 2 * 100 / 5.0 * sc
    xx = 0.4 + k * 3 * sc
    g8 += r'\fill (%.3f,%.3f) circle (0.08); \node[right,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%d};' % (xx, yy, xx + 0.02, yy - 0.12, k)
g8 += r'\node[right,font=\footnotesize,align=left] at (4.5,-0.4) {%s};'
f8zh = T(g8 % r'每格 = 5.0 cm')
f8en = T(g8 % r'1 square = 5.0 cm')
y3 = 0.5 * G * 0.09
sq(1, r'圖 1 顯示一個被水平拋出的小球的頻閃照片，閃光每隔 0.10 s 一次，影像 0 在拋出的一刻拍下。背景方格每格的邊長為 5.0 cm。忽略空氣阻力。',
   r'Figure 1 shows a stroboscopic photograph of a small ball thrown horizontally. The flashes are 0.10 s apart and image 0 was taken at the instant of projection. Each square of the background grid has sides of 5.0 cm. Neglect air resistance.',
   [P(2, 3, r'由照片求小球被拋出時的速率。', r'Use the photograph to find the speed at which the ball was thrown.',
      r'相鄰影像的水平距離 = 3 格 = 15 cm' + M('1M') + r'\\ $u=\dfrac{0.15}{0.10}=1.5$ m s$^{-1}$' + M('1A'),
      r'Horizontal distance between neighbouring images = 3 squares = 15 cm' + M('1M') + r'\\ $u=\dfrac{0.15}{0.10}=1.5$ m s$^{-1}$' + M('1A'), '1M+1A'),
    P(2, 3, r'影像 3 在影像 0 之下約 44 cm。用這數據估算重力加速度 $g$。', r'Image 3 is about 44 cm below image 0. Use this to estimate the acceleration due to gravity $g$.',
      r'$0.44=\frac{1}{2}g(0.30)^2$' + M('1M') + r'\\ $g=%s$ m s$^{-2}$' % f(2 * 0.44 / 0.09, 2) + M('1A'),
      r'$0.44=\frac{1}{2}g(0.30)^2$' + M('1M') + r'\\ $g=%s$ m s$^{-2}$' % f(2 * 0.44 / 0.09, 2) + M('1A'), '1M+1A'),
    P(1, 2, r'照片中哪一個特徵顯示小球在水平方向作勻速運動？', r'Which feature of the photograph shows that the ball moves with uniform velocity horizontally?',
      r'相鄰影像之間的水平距離都相同（3 格）。' + M('1'), r'The horizontal distances between neighbouring images are all equal (3 squares).' + M('1'), '1')],
   fig_zh=f8zh, fig_en=f8en, cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ9 易：滑梯末端
u, H = 2.4, 0.50; t = tfall(H); x = u * t
sq(1, r'一名小童以 2.4 m s$^{-1}$ 的水平速度離開滑梯的水平末端，末端在沙地之上 0.50 m。視小童為質點。' + GZ,
   r'A child leaves the horizontal end of a slide with a horizontal velocity of 2.4 m s$^{-1}$. The end of the slide is 0.50 m above the sand. Treat the child as a particle. ' + GE,
   [P(2, 3, r'求小童在空中的時間。', r'Find the time the child spends in the air.',
      r'$0.50=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$0.50=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(1, 2, r'求小童落在沙地上的位置與滑梯末端的水平距離。', r'Find the horizontal distance between the end of the slide and the point where the child lands.',
      r'$x=2.4\times%s=%s$ m' % (f(t), f(x)) + M('1A'), r'$x=2.4\times%s=%s$ m' % (f(t), f(x)) + M('1A'), '1A'),
    P(2, 3, r'解釋為何小童在空中的路徑是彎曲的。', r'Explain why the path of the child in the air is curved.',
      r'水平方向不受力，以恆定速度移動；' + M('1') + r'\\ 垂直方向受重力，向下的速度不斷增加，所以路徑向下彎曲（拋物線）。' + M('1'),
      r'Horizontally there is no force, so the child moves at constant velocity;' + M('1') + r'\\ vertically the weight makes the downward velocity increase, so the path curves downwards (a parabola).' + M('1'), '1+1')])

# ===================== SQ 中 =====================
# ---- SQ10 中：改變速率的實驗（數據表）
H10 = 0.95; t10 = tfall(H10)
us = [0.80, 1.20, 1.60, 2.00, 2.40]
ds = [u * t10 for u in us]
rows_zh = [[r'$u$ / m s$^{-1}$'] + ['%.2f' % u for u in us], [r'$d$ / m'] + [f(d) for d in ds]]
rows_en = rows_zh
sq(2, r'一名學生研究彈珠水平射程 $d$ 與離開桌邊時的速率 $u$ 的關係。她讓彈珠從斜道滾下並在桌邊水平離開，用光閘量度 $u$，再量度落點與桌邊正下方的距離 $d$。桌的高度保持不變。結果如下表。' + GZ,
   r'A student investigates how the horizontal range $d$ of a marble depends on its speed $u$ on leaving the edge of a table. The marble rolls down a ramp and leaves the table horizontally; $u$ is measured with a light gate, and $d$ is measured from the point directly below the edge to the landing point. The height of the table is kept constant. The results are shown below. ' + GE,
   [P(2, 3, r'用表中數據說明 $d$ 與 $u$ 成正比。', r'Use the data to show that $d$ is directly proportional to $u$.',
      r'計算 $d/u$：各組都約為 %s s' % f(t10) + M('1') + r'\\ $d/u$ 是常數，所以 $d\propto u$。' + M('1'),
      r'Calculate $d/u$: each is about %s s' % f(t10) + M('1') + r'\\ $d/u$ is constant, so $d\propto u$.' + M('1'), '1+1'),
    P(3, 4, r'求桌的高度。', r'Find the height of the table.',
      r'$t=\dfrac{d}{u}=%s$ s' % f(t10) + M('1M') + r'\\ $h=\frac{1}{2}(9.81)(%s)^2$' % f(t10) + M('1M') + r'\\ $=%s$ m' % f(H10, 2) + M('1A'),
      r'$t=\dfrac{d}{u}=%s$ s' % f(t10) + M('1M') + r'\\ $h=\frac{1}{2}(9.81)(%s)^2$' % f(t10) + M('1M') + r'\\ $=%s$ m' % f(H10, 2) + M('1A'), '1M+1M+1A'),
    P(1, 2, r'預測當 $u=3.00$ m s$^{-1}$ 時的 $d$。', r'Predict $d$ when $u=3.00$ m s$^{-1}$.',
      r'$d=3.00\times%s=%s$ m' % (f(t10), f(3.0 * t10)) + M('1A'), r'$d=3.00\times%s=%s$ m' % (f(t10), f(3.0 * t10)) + M('1A'), '1A'),
    P(1, 2, r'寫出一個令 $d$ 量得更準確的方法。', r'State one way to measure $d$ more accurately.',
      r'在地上鋪複寫紙（或沙盤）標記落點，並在每個 $u$ 重複數次取平均值。' + M('1'),
      r'Put carbon paper (or a sand tray) on the floor to mark the landing point, and repeat several times for each $u$ and take the average.' + M('1'), '1')],
   fig=tab(rows_zh, '|c|c|c|c|c|c|'))

# ---- SQ11 中：改變高度的實驗（d² 對 h）
u11 = 1.8
hs = [0.20, 0.40, 0.60, 0.80, 1.00]
d11 = [u11 * tfall(h) for h in hs]
k11 = 2 * u11 ** 2 / G
sq(2, r'一名學生用一部發射器把鋼珠以相同的速率水平射出，改變發射器離地的高度 $h$，並量度鋼珠的水平射程 $d$。結果如下表。' + GZ,
   r'A student uses a launcher to project a steel ball horizontally, always at the same speed. The height $h$ of the launcher above the floor is changed and the horizontal range $d$ is measured. The results are shown below. ' + GE,
   [P(2, 3, r'解釋為何學生應畫 $d^2$ 對 $h$ 的線圖，而不是 $d$ 對 $h$ 的線圖。', r'Explain why the student should plot $d^2$ against $h$ rather than $d$ against $h$.',
      r'$d=u\sqrt{\dfrac{2h}{g}}$，所以 $d^2=\dfrac{2u^2}{g}h$。' + M('1') + r'\\ $d^2$ 對 $h$ 是一條穿過原點的直線（$d$ 對 $h$ 是曲線），較易驗證關係及求斜率。' + M('1'),
      r'$d=u\sqrt{\dfrac{2h}{g}}$, so $d^2=\dfrac{2u^2}{g}h$.' + M('1') + r'\\ $d^2$ against $h$ is a straight line through the origin ($d$ against $h$ is a curve), which makes it easy to check the relation and find the slope.' + M('1'), '1+1'),
    P(3, 4, r'取 $h=1.00$ m 一組數據，求鋼珠被射出時的速率。', r'Using the data for $h=1.00$ m, find the speed at which the ball is projected.',
      r'$t=\sqrt{\dfrac{2(1.00)}{9.81}}=%s$ s' % f(tfall(1.0)) + M('1M') + r'\\ $u=\dfrac{%s}{%s}$' % (f(d11[-1]), f(tfall(1.0))) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(d11[-1] / tfall(1.0), 2) + M('1A'),
      r'$t=\sqrt{\dfrac{2(1.00)}{9.81}}=%s$ s' % f(tfall(1.0)) + M('1M') + r'\\ $u=\dfrac{%s}{%s}$' % (f(d11[-1]), f(tfall(1.0))) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(d11[-1] / tfall(1.0), 2) + M('1A'), '1M+1M+1A'),
    P(2, 3, r'預測當 $h=1.60$ m 時的射程。', r'Predict the range when $h=1.60$ m.',
      r'$d\propto\sqrt{h}$：$d=%s\times\sqrt{\dfrac{1.60}{1.00}}$' % f(d11[-1]) + M('1M') + r'\\ $=%s$ m' % f(d11[-1] * math.sqrt(1.6)) + M('1A'),
      r'$d\propto\sqrt{h}$: $d=%s\times\sqrt{\dfrac{1.60}{1.00}}$' % f(d11[-1]) + M('1M') + r'\\ $=%s$ m' % f(d11[-1] * math.sqrt(1.6)) + M('1A'), '1M+1A')],
   fig=tab([[r'$h$ / m'] + ['%.2f' % h for h in hs], [r'$d$ / m'] + [f(d) for d in d11]], '|c|c|c|c|c|c|'))

# ---- SQ12 中：電單車飛越空隙
gap, dh = 12.0, 4.0; t = tfall(dh); umin = gap / t; x20 = 20 * t
f12 = T(ground(-0.3, 7.6) + r'\draw[thick,fill=gray!15] (0,0) rectangle (2.4,3.2) (5.0,0) rectangle (7.4,2.0);'
        + r'\node at (1.2,1.6) {P}; \node at (6.2,1.0) {Q};' + para(2.3, 3.32, 5.4, 2.12) + ball(2.3, 3.32)
        + uarr(2.35, 3.32, '$u$', 0.8) + dimh(2.4, 5.0, 0.6, '12.0 m', 'above')
        + r'\draw[gray,dashed] (5.0,3.2) -- (7.4,3.2);' + dimv(7.1, 2.0, 3.2, '4.0 m', 'right'))
sq(2, r'在特技表演中，一部電單車要從大廈 P 的天台水平飛出，越過 12.0 m 闊的空隙，落在大廈 Q 的天台上。Q 的天台比 P 的低 4.0 m（圖 1，不按比例）。視電單車為質點。' + GZ,
   r'In a stunt, a motorcycle is to leave the roof of building P horizontally, cross a gap 12.0 m wide and land on the roof of building Q. The roof of Q is 4.0 m lower than that of P (Figure 1, not to scale). Treat the motorcycle as a particle. ' + GE,
   [P(3, 4, r'求電單車離開 P 時所需的最低速率。', r'Find the minimum speed needed when the motorcycle leaves P.',
      r'$4.0=\frac{1}{2}(9.81)t^2$，$t=%s$ s' % f(t) + M('1M') + r'\\ $u=\dfrac{12.0}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(umin) + M('1A'),
      r'$4.0=\frac{1}{2}(9.81)t^2$, $t=%s$ s' % f(t) + M('1M') + r'\\ $u=\dfrac{12.0}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(umin) + M('1A'), '1M+1M+1A'),
    P(2, 3, r'電單車實際以 20 m s$^{-1}$ 的速率離開 P。它落在 Q 的天台上與 Q 邊緣相距多遠？', r'The motorcycle actually leaves P at 20 m s$^{-1}$. How far from the edge of Q does it land on the roof of Q?',
      r'水平距離 $=20\times%s=%s$ m' % (f(t), f(x20)) + M('1M') + r'\\ 與 Q 邊緣相距 $%s-12.0=%s$ m' % (f(x20), f(x20 - 12)) + M('1A'),
      r'Horizontal distance $=20\times%s=%s$ m' % (f(t), f(x20)) + M('1M') + r'\\ Distance from the edge of Q $=%s-12.0=%s$ m' % (f(x20), f(x20 - 12)) + M('1A'), '1M+1A'),
    P(1, 2, r'另一名較重的車手用同一部電單車表演。他所需的最低速率會否不同？', r'A heavier rider performs with the same motorcycle. Is the minimum speed needed different?',
      r'不會。拋體運動與質量無關（加速度都是 $g$）。' + M('1'), r'No. Projectile motion does not depend on mass (the acceleration is $g$ in both cases).' + M('1'), '1')],
   fig=f12, cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ13 中：步槍歸零
v, d = 320.0, 80.0; t = d / v; y = 0.5 * G * t * t
sq(2, r'一枝步槍水平瞄準 80 m 外靶上的 X 點，子彈離開槍口時的速率為 320 m s$^{-1}$。' + GZ,
   r'A rifle is aimed horizontally at point X on a target 80 m away. The bullet leaves the muzzle at 320 m s$^{-1}$. ' + GE,
   [P(2, 2, r'求子彈到達靶所需的時間。', r'Find the time taken for the bullet to reach the target.',
      r'$t=\dfrac{80}{320}$' + M('1M') + r'\\ $=%s$ s' % f(t) + M('1A'), r'$t=\dfrac{80}{320}$' + M('1M') + r'\\ $=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 3, r'子彈擊中靶的位置在 X 之下多少？', r'How far below X does the bullet hit the target?',
      r'$y=\frac{1}{2}(9.81)(%s)^2$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(y) + M('1A'), r'$y=\frac{1}{2}(9.81)(%s)^2$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(y) + M('1A'), '1M+1A'),
    P(2, 3, r'靶移到 160 m 外，步槍仍水平瞄準。一名學生說子彈下落的距離會變為兩倍。他是否正確？試加以解釋。',
      r'The target is moved to 160 m away and the rifle is still aimed horizontally. A student says the bullet will fall twice the distance. Is he correct? Explain.',
      r'不正確。時間變為兩倍，' + M('1') + r'\\ 下落距離 $\propto t^2$，所以變為四倍（%s m）。' % f(4 * y) + M('1'),
      r'No. The time doubles,' + M('1') + r'\\ and the drop is proportional to $t^2$, so it becomes four times as large (%s m).' % f(4 * y) + M('1'), '1+1')])

# ---- SQ14 中：消防喉
H, d = 12.0, 18.0; t = tfall(H); u = d / t
sq(2, r'消防員在一幢大廈 12.0 m 高的窗口把消防喉水平伸出，水落在地面上與窗口正下方相距 18.0 m 的位置。視水為一連串質點。' + GZ,
   r'A firefighter holds a hose horizontally at a window 12.0 m above the ground. The water lands on the ground 18.0 m from the point directly below the window. Treat the water as a stream of particles. ' + GE,
   [P(2, 3, r'求水離開喉嘴後在空中的時間。', r'Find the time the water spends in the air after leaving the nozzle.',
      r'$12.0=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$12.0=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'求水離開喉嘴時的速率。', r'Find the speed of the water leaving the nozzle.',
      r'$u=\dfrac{18.0}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(u) + M('1A'), r'$u=\dfrac{18.0}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(u) + M('1A'), '1M+1A'),
    P(2, 3, r'消防員改在 3.0 m 高的窗口以相同速率把水水平射出。不用再計時間，求新的射程。', r'The firefighter now directs the water horizontally at the same speed from a window 3.0 m high. Without recalculating the time, find the new range.',
      r'$R\propto\sqrt{h}$：$R=18.0\times\sqrt{\dfrac{3.0}{12.0}}$' + M('1M') + r'\\ $=9.0$ m' + M('1A'),
      r'$R\propto\sqrt{h}$: $R=18.0\times\sqrt{\dfrac{3.0}{12.0}}$' + M('1M') + r'\\ $=9.0$ m' + M('1A'), '1M+1A')])

# ---- SQ15 中：水箱兩個小孔
hA, vA, hB, vB = 0.70, 1.8, 0.30, 3.0
xA, xB = vA * tfall(hA), vB * tfall(hB)
f15 = T(ground(-0.4, 4.4) + r'\draw[thick] (0,0) -- (0,3.0) (1.6,0) -- (1.6,3.0); \fill[gray!20] (0.02,0.02) rectangle (1.58,2.7);'
        + r'\draw (0,2.7) -- (1.6,2.7);' + r'\node at (0.8,2.3) {%s};'
        + ball(1.6, 1.4, 0.05) + ball(1.6, 0.6, 0.05) + r'\node[left] at (1.55,1.4) {A}; \node[left] at (1.55,0.6) {B};'
        + para(1.6, 1.4, 3.0, 0.0, 'thick') + para(1.6, 0.6, 3.25, 0.0, 'thick')
        + r'\draw[gray,dashed] (-1.5,1.4) -- (0,1.4) (-0.5,0.6) -- (0,0.6);' + dimv(-1.35, 0, 1.4, '0.70 m', 'left') + dimv(-0.35, 0, 0.6, '0.30 m', 'left'))
sq(2, r'圖 1 顯示一個放在地上的水箱，側面有兩個小孔 A 和 B，分別在地面之上 0.70 m 和 0.30 m。水從 A 和 B 水平射出時的速率分別為 1.8 m s$^{-1}$ 和 3.0 m s$^{-1}$。視水為一連串質點。' + GZ,
   r'Figure 1 shows a water tank on the floor with two small holes A and B in its side, 0.70 m and 0.30 m above the floor respectively. Water spurts horizontally out of A and B at 1.8 m s$^{-1}$ and 3.0 m s$^{-1}$ respectively. Treat the water as streams of particles. ' + GE,
   [P(3, 4, r'求從 A 射出的水落地點與水箱的距離。', r'Find the distance from the tank to the point where the water from A hits the floor.',
      r'$t_A=\sqrt{\dfrac{2(0.70)}{9.81}}=%s$ s' % f(tfall(hA)) + M('1M') + r'\\ $x_A=1.8\times%s$' % f(tfall(hA)) + M('1M') + r'\\ $=%s$ m' % f(xA) + M('1A'),
      r'$t_A=\sqrt{\dfrac{2(0.70)}{9.81}}=%s$ s' % f(tfall(hA)) + M('1M') + r'\\ $x_A=1.8\times%s$' % f(tfall(hA)) + M('1M') + r'\\ $=%s$ m' % f(xA) + M('1A'), '1M+1M+1A'),
    P(2, 3, r'從 B 射出的水較快，但在空中的時間較短。判斷哪一股水落得較遠。', r'The water from B is faster but spends less time in the air. Determine which stream lands farther away.',
      r'$x_B=3.0\times\sqrt{\dfrac{2(0.30)}{9.81}}=%s$ m' % f(xB) + M('1M') + r'\\ $%s$ m $>$ $%s$ m，所以 B 的水落得較遠。' % (f(xB), f(xA)) + M('1A'),
      r'$x_B=3.0\times\sqrt{\dfrac{2(0.30)}{9.81}}=%s$ m' % f(xB) + M('1M') + r'\\ $%s$ m $>$ $%s$ m, so the water from B lands farther away.' % (f(xB), f(xA)) + M('1A'), '1M+1A')],
   fig_zh=f15 % '水', fig_en=f15 % 'water', cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ16 中：籃球傳球
H1, H2, d = 1.4, 0.60, 5.0; dh = H1 - H2; t = tfall(dh); u = d / t
t2 = d / 12.0; y2 = 0.5 * G * t2 * t2
sq(2, r'一名籃球員在離地 1.4 m 的高度把籃球水平傳給 5.0 m 外的隊友，隊友在離地 0.60 m 的高度接球。視籃球為質點。' + GZ,
   r'A basketball player passes the ball horizontally from 1.4 m above the floor to a teammate 5.0 m away, who catches it 0.60 m above the floor. Treat the ball as a particle. ' + GE,
   [P(2, 3, r'求籃球在空中的時間。', r'Find the time the ball spends in the air.',
      r'下落 $1.4-0.60=0.80$ m，$0.80=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'),
      r'Drop $=1.4-0.60=0.80$ m, $0.80=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'求傳球的速率。', r'Find the speed of the pass.',
      r'$u=\dfrac{5.0}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(u) + M('1A'), r'$u=\dfrac{5.0}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(u) + M('1A'), '1M+1A'),
    P(3, 4, r'若他改以 12 m s$^{-1}$ 的速率水平傳球，隊友應在離地多高的位置接球？', r'If he passes the ball horizontally at 12 m s$^{-1}$ instead, at what height above the floor should the teammate catch it?',
      r'$t=\dfrac{5.0}{12}=%s$ s' % f(t2) + M('1M') + r'\\ 下落 $=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t2), f(y2)) + M('1M') + r'\\ 高度 $=1.4-%s=%s$ m' % (f(y2), f(1.4 - y2)) + M('1A'),
      r'$t=\dfrac{5.0}{12}=%s$ s' % f(t2) + M('1M') + r'\\ Drop $=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t2), f(y2)) + M('1M') + r'\\ Height $=1.4-%s=%s$ m' % (f(y2), f(1.4 - y2)) + M('1A'), '1M+1M+1A')])

# ---- SQ17 中：同高不同速的兩個球
H, uX, uY = 3.2, 4.0, 6.0; t = tfall(H)
sq(2, r'在同一時刻，球 X 和球 Y 從離地 3.2 m 的同一點分別以 4.0 m s$^{-1}$ 和 6.0 m s$^{-1}$ 的速率沿同一方向被水平拋出。' + GZ,
   r'At the same instant, balls X and Y are thrown horizontally in the same direction from the same point 3.2 m above the ground, at 4.0 m s$^{-1}$ and 6.0 m s$^{-1}$ respectively. ' + GE,
   [P(2, 3, r'求兩球在空中的時間。', r'Find the time each ball spends in the air.',
      r'$3.2=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ 兩球都是 $t=%s$ s' % f(t) + M('1A'), r'$3.2=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s for both' % f(t) + M('1A'), '1M+1A'),
    P(2, 3, r'求兩球落地點之間的距離。', r'Find the distance between the landing points of the two balls.',
      r'$x_X=%s$ m，$x_Y=%s$ m' % (f(uX * t), f(uY * t)) + M('1M') + r'\\ 相距 $(6.0-4.0)\times%s=%s$ m' % (f(t), f(2 * t)) + M('1A'),
      r'$x_X=%s$ m, $x_Y=%s$ m' % (f(uX * t), f(uY * t)) + M('1M') + r'\\ Separation $=(6.0-4.0)\times%s=%s$ m' % (f(t), f(2 * t)) + M('1A'), '1M+1A'),
    P(2, 3, r'解釋為何兩球在空中的時間相同。', r'Explain why the two balls spend the same time in the air.',
      r'兩球的初垂直速度都是零，垂直加速度都是 $g$；' + M('1') + r'\\ 水平速度不影響垂直運動，而兩者下落的高度相同。' + M('1'),
      r'Both have zero initial vertical velocity and the same vertical acceleration $g$;' + M('1') + r'\\ the horizontal velocity does not affect the vertical motion, and they fall the same height.' + M('1'), '1+1')])

# ---- SQ18 中：貨車掉下的包裹
v, H = 15.0, 1.3; t = tfall(H); x = v * t
sq(2, r'一架貨車以 15 m s$^{-1}$ 的恆定速度在水平路面上行駛，一個包裹從車尾離地 1.3 m 的車斗地台滑出，離開車斗時相對路面的速度是水平的，大小為 15 m s$^{-1}$。視包裹為質點。' + GZ,
   r'A lorry travels at a constant velocity of 15 m s$^{-1}$ on a level road. A parcel slides off the floor of the lorry’s tray at the back, 1.3 m above the road. When it leaves the tray, its velocity relative to the road is horizontal and of magnitude 15 m s$^{-1}$. Treat the parcel as a particle. ' + GE,
   [P(2, 3, r'求包裹落到路面所需的時間。', r'Find the time taken for the parcel to reach the road.',
      r'$1.3=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$1.3=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'包裹由離開車斗至落到路面，沿路面方向移動了多遠？', r'How far along the road does the parcel move from leaving the tray to reaching the road?',
      r'$x=15\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), r'$x=15\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), '1M+1A'),
    P(2, 3, r'司機看不到包裹掉下。包裹落地的一刻，它在車尾的甚麼位置？解釋你的答案。', r'The driver does not see the parcel fall. At the instant it reaches the road, where is the parcel relative to the back of the lorry? Explain your answer.',
      r'在車尾的正下方。' + M('1') + r'\\ 包裹和貨車的水平速度一直相同（包裹水平方向不受力），所以兩者同一時間移動相同的水平距離。' + M('1'),
      r'Directly below the back of the lorry.' + M('1') + r'\\ The parcel and the lorry always have the same horizontal velocity (no horizontal force on the parcel), so they move the same horizontal distance in the same time.' + M('1'), '1+1')])

# ---- SQ19 中：瀑布
u, H, path = 1.8, 25.0, 2.0; t = tfall(H); x = u * t
f19 = T(water(2.2, 6.6) + ground(-0.4, 2.2) + r'\fill[gray!25] (-0.4,0) rectangle (2.0,3.0); \draw[thick] (-0.4,3.0) -- (2.0,3.0) -- (2.0,0);'
        + para(2.0, 3.0, 4.6, 0.0, 'thick') + para(2.0, 2.92, 4.4, 0.0, 'thick') + uarr(2.1, 3.25, '1.8 m s$^{-1}$', 0.8)
        + r'\draw[very thick] (2.0,0) -- (2.2,0);' + dimv(-0.4, 0, 3.0, '25 m', 'left') + dimh(2.0, 4.5, -0.65, '$x$'))
sq(2, r'河水以 1.8 m s$^{-1}$ 的水平速度流過崖頂的邊緣，形成瀑布，落在崖下 25 m 的水潭（圖 1，不按比例）。視水為一連串質點。' + GZ,
   r'River water flows over the edge of a cliff with a horizontal velocity of 1.8 m s$^{-1}$, forming a waterfall that lands in a pool 25 m below (Figure 1, not to scale). Treat the water as a stream of particles. ' + GE,
   [P(2, 3, r'求水由崖頂落到水潭所需的時間。', r'Find the time taken for the water to fall from the top of the cliff to the pool.',
      r'$25=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$25=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'求瀑布落入水潭的位置與崖壁的距離 $x$。', r'Find the distance $x$ from the cliff face to the point where the waterfall enters the pool.',
      r'$x=1.8\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), r'$x=1.8\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), '1M+1A'),
    P(2, 3, r'崖腳有一條緊貼崖壁、闊 2.0 m 的小徑，遊客可否在瀑布後面沿小徑走過而不被瀑布直接淋濕？試加以解釋。',
      r'At the foot of the cliff there is a path 2.0 m wide running along the cliff face. Can visitors walk along the path behind the waterfall without being hit directly by it? Explain.',
      r'可以。' + M('1') + r'\\ 瀑布在離崖壁 %s m 處落下，大於 2.0 m，所以瀑布在小徑以外落下。' % f(x) + M('1'),
      r'Yes.' + M('1') + r'\\ The waterfall comes down %s m from the cliff face, which is more than 2.0 m, so it lands beyond the path.' % f(x) + M('1'), '1+1')],
   fig=f19, cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ20 中：跳水
u, H = 2.0, 10.0; t = tfall(H); x = u * t
sq(2, r'一名跳水員在 10 m 跳台上跑步，以 2.0 m s$^{-1}$ 的水平速度離開跳台邊緣，落入水中。視跳水員為質點。' + GZ,
   r'A diver runs along a 10 m platform and leaves its edge with a horizontal velocity of 2.0 m s$^{-1}$, then falls into the water. Treat the diver as a particle. ' + GE,
   [P(2, 3, r'求跳水員在空中的時間。', r'Find the time the diver spends in the air.',
      r'$10=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$10=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(2, 2, r'求入水點與跳台邊緣的水平距離。', r'Find the horizontal distance between the edge of the platform and the point of entry into the water.',
      r'$x=2.0\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), r'$x=2.0\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), '1M+1A'),
    P(2, 3, r'另一名跳水員在跳台邊緣以較小的水平速度離開。比較兩人在空中的時間，並說明為何跳水員要有一定的水平速度。',
      r'Another diver leaves the edge with a smaller horizontal velocity. Compare the times the two divers spend in the air, and state why a diver needs a certain horizontal velocity.',
      r'時間相同（只由 10 m 高度決定）。' + M('1') + r'\\ 水平速度較小時入水點較近跳台，水平速度足夠才可遠離跳台（避免撞到跳台）。' + M('1'),
      r'The times are the same (decided only by the 10 m height).' + M('1') + r'\\ With a smaller horizontal velocity the diver enters the water closer to the platform; enough horizontal velocity keeps the diver clear of the platform.' + M('1'), '1+1')])

# ---- SQ21 中：頻閃數據表
tt = [0, 0.05, 0.10, 0.15, 0.20]
xs = [120 * x for x in tt]
yy = [0.5 * G * x * x * 100 for x in tt]
sq(2, r'一個小球被水平拋出，下表是從頻閃照片量得小球在不同時刻 $t$ 相對拋出點的水平距離 $x$ 和下落距離 $y$。忽略空氣阻力。',
   r'A small ball is thrown horizontally. The table shows the horizontal distance $x$ and the distance fallen $y$ of the ball from the point of projection at different times $t$, measured from a stroboscopic photograph. Neglect air resistance.',
   [P(2, 2, r'求小球被拋出時的速率。', r'Find the speed at which the ball was thrown.',
      r'$x$ 每 0.05 s 增加 6.0 cm（勻速）' + M('1M') + r'\\ $u=\dfrac{0.060}{0.05}=1.2$ m s$^{-1}$' + M('1A'),
      r'$x$ increases by 6.0 cm every 0.05 s (uniform)' + M('1M') + r'\\ $u=\dfrac{0.060}{0.05}=1.2$ m s$^{-1}$' + M('1A'), '1M+1A'),
    P(2, 3, r'用 $t=0.20$ s 的數據估算重力加速度 $g$。', r'Use the data at $t=0.20$ s to estimate the acceleration due to gravity $g$.',
      r'$0.196=\frac{1}{2}g(0.20)^2$' + M('1M') + r'\\ $g=%s$ m s$^{-2}$' % f(2 * 0.196 / 0.04) + M('1A'),
      r'$0.196=\frac{1}{2}g(0.20)^2$' + M('1M') + r'\\ $g=%s$ m s$^{-2}$' % f(2 * 0.196 / 0.04) + M('1A'), '1M+1A'),
    P(2, 3, r'預測 $t=0.30$ s 時的 $x$ 和 $y$。（假設小球仍在空中）', r'Predict $x$ and $y$ at $t=0.30$ s. (Assume the ball is still in the air.)',
      r'$x=1.2\times0.30=0.36$ m（36 cm）' + M('1') + r'\\ $y=\frac{1}{2}(9.81)(0.30)^2=%s$ m（%s cm）' % (f(0.5 * G * 0.09), f(0.5 * G * 0.09 * 100)) + M('1'),
      r'$x=1.2\times0.30=0.36$ m (36 cm)' + M('1') + r'\\ $y=\frac{1}{2}(9.81)(0.30)^2=%s$ m (%s cm)' % (f(0.5 * G * 0.09), f(0.5 * G * 0.09 * 100)) + M('1'), '1+1')],
   fig=tab([[r'$t$ / s'] + ['%.2f' % x for x in tt], [r'$x$ / cm'] + ['%.1f' % x for x in xs], [r'$y$ / cm'] + ['%.1f' % y for y in yy]], '|c|c|c|c|c|c|'))

# ---- SQ22 中：高爾夫球與水池
H, x1, x2 = 2.0, 1.5, 4.0; t = tfall(H)
f22 = T(water(4.0, 7.2) + ground(-0.4, 4.0) + ground(7.2, 8.0) + ledge('cliff', 2.2, 1.8, -0.4)
        + para(1.8, 2.29, 5.9, 0.0) + ball(1.8, 2.29) + uarr(1.85, 2.29, '$u$', 0.8)
        + dimv(-0.4, 0, 2.2, '2.0 m', 'left') + dimh(1.8, 4.0, -0.7, '1.5 m') + dimh(1.8, 7.2, -1.25, '4.0 m'))
sq(2, r'一個高爾夫球從 2.0 m 高的平台邊緣水平滾出。平台前面有一個水池，水池的近邊和遠邊與平台腳的距離分別為 1.5 m 和 4.0 m（圖 1，不按比例）。水面與地面同高。' + GZ,
   r'A golf ball rolls horizontally off the edge of a platform 2.0 m high. In front of the platform is a pond whose near and far edges are 1.5 m and 4.0 m from the foot of the platform (Figure 1, not to scale). The water surface is level with the ground. ' + GE,
   [P(2, 3, r'求球在空中的時間。', r'Find the time the ball spends in the air.',
      r'$2.0=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$2.0=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(3, 4, r'求球會落入水池的速率範圍。', r'Find the range of speeds for which the ball lands in the pond.',
      r'$u_{\min}=\dfrac{1.5}{%s}=%s$ m s$^{-1}$' % (f(t), f(x1 / t)) + M('1M') + r'\\ $u_{\max}=\dfrac{4.0}{%s}=%s$ m s$^{-1}$' % (f(t), f(x2 / t)) + M('1A') + r'\\ 速率在 %s m s$^{-1}$ 至 %s m s$^{-1}$ 之間' % (f(x1 / t), f(x2 / t)) + M('1A'),
      r'$u_{\min}=\dfrac{1.5}{%s}=%s$ m s$^{-1}$' % (f(t), f(x1 / t)) + M('1M') + r'\\ $u_{\max}=\dfrac{4.0}{%s}=%s$ m s$^{-1}$' % (f(t), f(x2 / t)) + M('1A') + r'\\ Speeds between %s m s$^{-1}$ and %s m s$^{-1}$' % (f(x1 / t), f(x2 / t)) + M('1A'), '1M+1A+1A'),
    P(1, 2, r'球以 7.0 m s$^{-1}$ 的速率滾出。它會否落入水池？', r'The ball rolls off at 7.0 m s$^{-1}$. Does it land in the pond?',
      r'不會。射程 $=7.0\times%s=%s$ m $>4.0$ m，球越過水池。' % (f(t), f(7.0 * t)) + M('1'),
      r'No. Range $=7.0\times%s=%s$ m $>4.0$ m, so it passes over the pond.' % (f(t), f(7.0 * t)) + M('1'), '1')],
   fig=f22, cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ23 中：崖頂射箭
u, H, D = 45.0, 28.0, 80.0; t = tfall(H); R = u * t; tD = D / u; yD = 0.5 * G * tD * tD
sq(2, r'一名射手在海邊 28 m 高的崖頂把一枝箭以 45 m s$^{-1}$ 的速率水平射出。視箭為質點。' + GZ,
   r'An archer on top of a seaside cliff 28 m high shoots an arrow horizontally at 45 m s$^{-1}$. Treat the arrow as a particle. ' + GE,
   [P(2, 3, r'求箭在空中的時間。', r'Find the time the arrow spends in the air.',
      r'$28=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), r'$28=\frac{1}{2}(9.81)t^2$' + M('1M') + r'\\ $t=%s$ s' % f(t) + M('1A'), '1M+1A'),
    P(1, 2, r'求箭落入海中的位置與崖腳的距離。', r'Find the distance from the foot of the cliff to the point where the arrow enters the sea.',
      r'$x=45\times%s=%s$ m' % (f(t), f(R)) + M('1A'), r'$x=45\times%s=%s$ m' % (f(t), f(R)) + M('1A'), '1A'),
    P(3, 4, r'箭飛越一個與崖腳相距 80 m 的浮標上方。求箭在浮標正上方時離海面的高度。', r'The arrow passes above a buoy 80 m from the foot of the cliff. Find the height of the arrow above the sea when it is directly above the buoy.',
      r'$t=\dfrac{80}{45}=%s$ s' % f(tD) + M('1M') + r'\\ 已下落 $\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(tD), f(yD)) + M('1M') + r'\\ 高度 $=28-%s=%s$ m' % (f(yD), f(28 - yD)) + M('1A'),
      r'$t=\dfrac{80}{45}=%s$ s' % f(tD) + M('1M') + r'\\ Distance fallen $=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(tD), f(yD)) + M('1M') + r'\\ Height $=28-%s=%s$ m' % (f(yD), f(28 - yD)) + M('1A'), '1M+1M+1A')])

# ---- SQ24 中：用秒錶量時間
d, tm = 0.84, 0.50
sq(2, r'一名學生讓一個球從書架頂水平滾出，用秒錶量得球由離開書架至落地歷時 0.50 s，並量得落點與書架正下方相距 0.84 m。' + GZ,
   r'A student lets a ball roll horizontally off the top of a bookshelf. Using a stopwatch, she finds that the ball takes 0.50 s from leaving the shelf to reaching the floor, and the landing point is 0.84 m from the point directly below the edge of the shelf. ' + GE,
   [P(2, 2, r'由她的數據求球離開書架時的速率。', r'Use her data to find the speed of the ball when it leaves the shelf.',
      r'$u=\dfrac{0.84}{0.50}$' + M('1M') + r'\\ $=1.68$ m s$^{-1}$' + M('1A'), r'$u=\dfrac{0.84}{0.50}$' + M('1M') + r'\\ $=1.68$ m s$^{-1}$' + M('1A'), '1M+1A'),
    P(2, 3, r'由她的數據求書架的高度。', r'Use her data to find the height of the bookshelf.',
      r'$h=\frac{1}{2}(9.81)(0.50)^2$' + M('1M') + r'\\ $=%s$ m' % f(0.5 * G * 0.25) + M('1A'), r'$h=\frac{1}{2}(9.81)(0.50)^2$' + M('1M') + r'\\ $=%s$ m' % f(0.5 * G * 0.25) + M('1A'), '1M+1A'),
    P(2, 3, r'她用米尺量得書架高 1.10 m。解釋為何用秒錶量得的時間不可靠，並建議如何由她量得的長度較準確地求出球的速率。',
      r'She measures the height of the shelf with a metre rule as 1.10 m. Explain why the stopwatch time is unreliable, and suggest how the speed could be found more accurately from the lengths she measured.',
      r'時間很短，人的反應時間（約 0.2 s）相對很大，誤差大。' + M('1') + r'\\ 用 $h=1.10$ m 計 $t=\sqrt{2h/g}=%s$ s，再用 $u=0.84/t=%s$ m s$^{-1}$。' % (f(tfall(1.10)), f(0.84 / tfall(1.10))) + M('1'),
      r'The time is very short, so human reaction time (about 0.2 s) causes a large error.' + M('1') + r'\\ Use $h=1.10$ m to find $t=\sqrt{2h/g}=%s$ s, then $u=0.84/t=%s$ m s$^{-1}$.' % (f(tfall(1.10)), f(0.84 / tfall(1.10))) + M('1'), '1+1')])

# ===================== SQ 難 =====================
# ---- SQ25 難：樓梯
u, sh, sw = 2.2, 0.15, 0.25
n25 = 1
while 0.5 * G * (n25 * sw / u) ** 2 < n25 * sh:
    n25 += 1
nmin = 2 * u * u * sh / (G * sw * sw)
b = r'\draw[thick] (-0.6,3.2) -- (0,3.2)'
for k in range(1, 6):
    b += r' -- (%.2f,%.2f) -- (%.2f,%.2f)' % ((k - 1) * 0.9, 3.2 - k * 0.55, k * 0.9, 3.2 - k * 0.55)
b += ';'
b += ball(-0.05, 3.29) + uarr(0.0, 3.29, '2.2 m s$^{-1}$', 0.9)
for k in range(1, 6):
    b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%d};' % ((k - 1) * 0.9 + 0.45, 3.2 - k * 0.55 + 0.15, k)
b += r'\draw[gray,dashed] (3.6,%.2f) -- (4.9,%.2f);' % (3.2 - 4 * 0.55, 3.2 - 4 * 0.55) + dimv(4.75, 3.2 - 5 * 0.55, 3.2 - 4 * 0.55, '0.15 m', 'right') + dimh(3.6, 4.5, 3.2 - 5 * 0.55 - 0.3, '0.25 m', 'below')
f25 = T(b)
sq(3, r'一個球以 2.2 m s$^{-1}$ 的速率從樓梯頂部的邊緣水平滾出。每級樓梯高 0.15 m、闊 0.25 m，各級的編號如圖 1 所示（不按比例）。' + GZ,
   r'A ball rolls horizontally off the top edge of a flight of stairs at 2.2 m s$^{-1}$. Each step is 0.15 m high and 0.25 m wide, and the steps are numbered as shown in Figure 1 (not to scale). ' + GE,
   [P(2, 3, r'求球下落 0.30 m（即到達第 2 級的高度）所需的時間，以及這段時間內的水平位移。', r'Find the time taken for the ball to fall 0.30 m (to the level of step 2), and its horizontal displacement in this time.',
      r'$t=\sqrt{\dfrac{2(0.30)}{9.81}}=%s$ s' % f(tfall(0.30)) + M('1M') + r'\\ $x=2.2\times%s=%s$ m' % (f(tfall(0.30)), f(2.2 * tfall(0.30))) + M('1A'),
      r'$t=\sqrt{\dfrac{2(0.30)}{9.81}}=%s$ s' % f(tfall(0.30)) + M('1M') + r'\\ $x=2.2\times%s=%s$ m' % (f(tfall(0.30)), f(2.2 * tfall(0.30))) + M('1A'), '1M+1A'),
    P(1, 2, r'由此判斷球會否落在第 2 級上。', r'Hence determine whether the ball lands on step 2.',
      r'%s m $>$ 0.50 m（第 2 級的外邊緣），所以球越過第 2 級，不會落在第 2 級上。' % f(2.2 * tfall(0.30)) + M('1'),
      r'%s m $>$ 0.50 m (the outer edge of step 2), so the ball passes beyond step 2 and does not land on it.' % f(2.2 * tfall(0.30)) + M('1'), '1'),
    P(3, 4, r'求球首先落在哪一級上。', r'Find the step on which the ball lands first.',
      r'經過第 $n$ 級外邊緣時：$t=\dfrac{0.25n}{2.2}$，下落 $\frac{1}{2}g t^2$' + M('1M') + r'\\ 要 $\frac{1}{2}(9.81)\left(\dfrac{0.25n}{2.2}\right)^2\ge0.15n$，$n\ge%s$' % f(nmin) + M('1M') + r'\\ 球首先落在第 %d 級上。' % n25 + M('1A'),
      r'At the outer edge of step $n$: $t=\dfrac{0.25n}{2.2}$, drop $\frac{1}{2}g t^2$' + M('1M') + r'\\ Need $\frac{1}{2}(9.81)\left(\dfrac{0.25n}{2.2}\right)^2\ge0.15n$, so $n\ge%s$' % f(nmin) + M('1M') + r'\\ The ball lands first on step %d.' % n25 + M('1A'), '1M+1M+1A')],
   fig=f25, cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ26 難：排球發球過網
u, H, Dn, hn, L = 25.0, 3.2, 9.0, 2.43, 18.0
tn = Dn / u; yn = 0.5 * G * tn * tn; hb = H - yn; T26 = tfall(H); R26 = u * T26
f26 = T(ground(-0.4, 8.6) + r'\draw[thick] (3.6,0) -- (3.6,2.43); \draw[thick,fill=gray!15] (3.55,1.8) rectangle (3.65,2.43);'
        + ball(0.0, 3.2) + uarr(0.05, 3.2, '25 m s$^{-1}$', 0.9) + para(0.0, 3.2, 8.08, 0.0)
        + dimv(-0.35, 0, 3.2, '3.2 m', 'left') + dimv(3.9, 0, 2.43, '2.43 m', 'right') + dimh(0, 3.6, -0.45, '9.0 m')
        + dimh(0, 7.2, -1.0, '18.0 m') + r'\draw[thick] (7.2,-0.15) -- (7.2,0.15);' + r'\node[left] at (3.55,1.0) {%s};')
sq(3, r'一名排球員跳起發球，在離地 3.2 m 的高度把排球水平擊出，速率為 25 m s$^{-1}$。球網高 2.43 m，與擊球點的水平距離為 9.0 m；對方球場的底線與擊球點的水平距離為 18.0 m（圖 1，不按比例）。視排球為質點。' + GZ,
   r'A volleyball player jumps and serves the ball horizontally at 25 m s$^{-1}$ from a height of 3.2 m above the floor. The net is 2.43 m high and 9.0 m horizontally from the point where the ball is hit; the end line of the opponents’ court is 18.0 m horizontally from that point (Figure 1, not to scale). Treat the ball as a particle. ' + GE,
   [P(3, 4, r'判斷排球能否越過球網。', r'Determine whether the ball clears the net.',
      r'到網時 $t=\dfrac{9.0}{25}=%s$ s' % f(tn) + M('1M') + r'\\ 已下落 $\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(tn), f(yn)) + M('1M') + r'\\ 離地 $3.2-%s=%s$ m $>2.43$ m，能越過球網。' % (f(yn), f(hb)) + M('1A'),
      r'At the net $t=\dfrac{9.0}{25}=%s$ s' % f(tn) + M('1M') + r'\\ Distance fallen $=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(tn), f(yn)) + M('1M') + r'\\ Height $=3.2-%s=%s$ m $>2.43$ m, so it clears the net.' % (f(yn), f(hb)) + M('1A'), '1M+1M+1A'),
    P(3, 4, r'判斷排球是否落在對方球場的界內（即底線之前）。', r'Determine whether the ball lands inside the opponents’ court (i.e. before the end line).',
      r'$t=\sqrt{\dfrac{2(3.2)}{9.81}}=%s$ s' % f(T26) + M('1M') + r'\\ 射程 $=25\times%s=%s$ m' % (f(T26), f(R26)) + M('1M') + r'\\ $%s$ m $>18.0$ m，球出界。' % f(R26) + M('1A'),
      r'$t=\sqrt{\dfrac{2(3.2)}{9.81}}=%s$ s' % f(T26) + M('1M') + r'\\ Range $=25\times%s=%s$ m' % (f(T26), f(R26)) + M('1M') + r'\\ $%s$ m $>18.0$ m, so the ball is out.' % f(R26) + M('1A'), '1M+1M+1A'),
    P(2, 3, r'求能令排球落在底線上的擊球速率。這速率下排球能否越過球網？', r'Find the serving speed that would make the ball land on the end line. Would the ball clear the net at this speed?',
      r'$u=\dfrac{18.0}{%s}=%s$ m s$^{-1}$' % (f(T26), f(L / T26)) + M('1A') + r'\\ 球在 $t=%s$ s 到網，下落 %s m，離地 %s m $<2.43$ m，不能越過球網。' % (f(Dn / (L / T26)), f(0.5 * G * (Dn / (L / T26)) ** 2), f(H - 0.5 * G * (Dn / (L / T26)) ** 2)) + M('1'),
      r'$u=\dfrac{18.0}{%s}=%s$ m s$^{-1}$' % (f(T26), f(L / T26)) + M('1A') + r'\\ It reaches the net at $t=%s$ s, having fallen %s m, so it is %s m above the floor $<2.43$ m: it does not clear the net.' % (f(Dn / (L / T26)), f(0.5 * G * (Dn / (L / T26)) ** 2), f(H - 0.5 * G * (Dn / (L / T26)) ** 2)) + M('1'), '1A+1')],
   fig_zh=f26 % '網', fig_en=f26 % 'net', cap_zh='圖 1', cap_en='Figure 1')

assert hb > hn and R26 > L and H - 0.5 * G * (Dn / (L / T26)) ** 2 < hn
# ---- SQ27 難：從移動中的手推車水平射出
vc, ur, H = 1.5, 2.0, 0.80; vg = vc + ur; t = tfall(H)
f27 = T(ground(-0.4, 7.0) + r'\draw[thick,fill=gray!15] (0,0.35) rectangle (2.0,0.8); \draw[thick] (0.4,0.18) circle (0.17) (1.6,0.18) circle (0.17);'
        + r'\draw[thick,fill=gray!30] (1.7,0.8) rectangle (2.0,1.05);' + ball(2.08, 0.97)
        + r'\draw[thick,%s] (0.2,1.5) -- (1.2,1.5) node[midway,above] {1.5 m s$^{-1}$};' % AR
        + uarr(2.15, 0.97, '2.0 m s$^{-1}$', 0.8) + r'\node[font=\footnotesize] at (1.0,0.58) {%s};'
        + dimv(-0.35, 0, 0.97, '0.80 m', 'left'))
sq(3, r'一部手推車以 1.5 m s$^{-1}$ 的恆定速度在水平地面上向右行駛。車頭的一個裝置在離地 0.80 m 的高度把一個小球以相對手推車 2.0 m s$^{-1}$ 的速度向前水平射出（圖 1）。' + GZ,
   r'A trolley moves to the right at a constant velocity of 1.5 m s$^{-1}$ on level ground. A device at its front projects a small ball horizontally forwards at 2.0 m s$^{-1}$ relative to the trolley, from a height of 0.80 m above the ground (Figure 1). ' + GE,
   [P(1, 1, r'站在地上的人看來，小球射出時的速度是多少？', r'What is the velocity of the ball on projection as seen by a person standing on the ground?',
      r'$1.5+2.0=3.5$ m s$^{-1}$，水平向右' + M('1A'), r'$1.5+2.0=3.5$ m s$^{-1}$, horizontally to the right' + M('1A'), '1A'),
    P(3, 4, r'求小球落地點與射出點正下方的點的距離。', r'Find the distance between the landing point and the point on the ground directly below the point of projection.',
      r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s' % f(t) + M('1M') + r'\\ $x=3.5\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(vg * t) + M('1A'),
      r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s' % f(t) + M('1M') + r'\\ $x=3.5\times%s$' % f(t) + M('1M') + r'\\ $=%s$ m' % f(vg * t) + M('1A'), '1M+1M+1A'),
    P(2, 3, r'小球落地時，它在手推車車頭前方多遠？', r'When the ball lands, how far ahead of the front of the trolley is it?',
      r'手推車移動了 $1.5\times%s=%s$ m' % (f(t), f(vc * t)) + M('1M') + r'\\ 相距 $%s-%s=%s$ m（即 $2.0\times%s$）' % (f(vg * t), f(vc * t), f(ur * t), f(t)) + M('1A'),
      r'The trolley moves $1.5\times%s=%s$ m' % (f(t), f(vc * t)) + M('1M') + r'\\ Separation $=%s-%s=%s$ m (i.e. $2.0\times%s$)' % (f(vg * t), f(vc * t), f(ur * t), f(t)) + M('1A'), '1M+1A')],
   fig_zh=f27 % '手推車', fig_en=f27 % 'trolley', cap_zh='圖 1', cap_en='Figure 1')

# ---- SQ28 難：子彈射入桌邊木塊（動量）
m, Mb, v0, H = 0.010, 0.49, 250.0, 0.80
V = m * v0 / (m + Mb); t = tfall(H); x = V * t; KEb = 0.5 * m * v0 ** 2; KEa = 0.5 * (m + Mb) * V ** 2
sq(3, r'一個 0.49 kg 的木塊靜止在 0.80 m 高的光滑桌面邊緣。一顆 0.010 kg 的子彈以 250 m s$^{-1}$ 的水平速度射入木塊並留在其中，木塊（連子彈）隨即水平飛離桌邊。' + GZ,
   r'A 0.49 kg block rests at the edge of a smooth table 0.80 m high. A 0.010 kg bullet travelling horizontally at 250 m s$^{-1}$ embeds itself in the block, and the block (with the bullet) immediately leaves the table horizontally. ' + GE,
   [P(2, 3, r'求木塊離開桌邊時的速率。', r'Find the speed of the block when it leaves the table.',
      r'$0.010\times250=(0.010+0.49)V$' + M('1M') + r'\\ $V=%s$ m s$^{-1}$' % f(V) + M('1A'),
      r'$0.010\times250=(0.010+0.49)V$' + M('1M') + r'\\ $V=%s$ m s$^{-1}$' % f(V) + M('1A'), '1M+1A'),
    P(3, 4, r'求木塊落地點與桌邊正下方的距離。', r'Find the distance between the landing point and the point directly below the edge of the table.',
      r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s' % f(t) + M('1M') + r'\\ $x=%s\times%s$' % (f(V), f(t)) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'),
      r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s' % f(t) + M('1M') + r'\\ $x=%s\times%s$' % (f(V), f(t)) + M('1M') + r'\\ $=%s$ m' % f(x) + M('1A'), '1M+1M+1A'),
    P(2, 3, r'一名學生想用 $\frac{1}{2}mv^2$ 守恆求木塊的速率。解釋為何這方法不正確。', r'A student tries to find the speed of the block using conservation of $\frac{1}{2}mv^2$. Explain why this method is wrong.',
      r'子彈射入木塊是非彈性碰撞，動能不守恆（大部分轉為內能和聲能）。' + M('1') + r'\\ 動能由 %s J 減至 %s J；只有動量守恆。' % (f(KEb), f(KEa)) + M('1'),
      r'The bullet embedding in the block is an inelastic collision, so kinetic energy is not conserved (most becomes internal energy and sound).' + M('1') + r'\\ KE falls from %s J to %s J; only momentum is conserved.' % (f(KEb), f(KEa)) + M('1'), '1+1')])

# ---- SQ29 難：光滑斜道要擊中目標
h, D = 0.80, 1.2; Hn = D * D / (4 * h); t = tfall(h); vneed = D / t
sq(3, r'一個小鋼珠由靜止從光滑斜道上的某一點滑下，斜道的末端在桌邊，與桌面同高並呈水平，桌高 0.80 m。地上有一個目標，與桌邊正下方相距 1.2 m。' + GZ,
   r'A small steel ball slides from rest down a smooth track. The end of the track is horizontal, at the edge of the table and level with the table top; the table is 0.80 m high. A target on the floor is 1.2 m from the point directly below the edge of the table. ' + GE,
   [P(3, 4, r'求鋼珠擊中目標所需的離開桌邊的速率。', r'Find the speed with which the ball must leave the table to hit the target.',
      r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s' % f(t) + M('1M') + r'\\ $u=\dfrac{1.2}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(vneed) + M('1A'),
      r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s' % f(t) + M('1M') + r'\\ $u=\dfrac{1.2}{%s}$' % f(t) + M('1M') + r'\\ $=%s$ m s$^{-1}$' % f(vneed) + M('1A'), '1M+1M+1A'),
    P(2, 3, r'鋼珠應從桌面之上多高的位置由靜止釋放？', r'From what height above the table top should the ball be released from rest?',
      r'$mgH=\frac{1}{2}mu^2$，$H=\dfrac{(%s)^2}{2(9.81)}$' % f(vneed) + M('1M') + r'\\ $=%s$ m' % f(Hn) + M('1A'),
      r'$mgH=\frac{1}{2}mu^2$, $H=\dfrac{(%s)^2}{2(9.81)}$' % f(vneed) + M('1M') + r'\\ $=%s$ m' % f(Hn) + M('1A'), '1M+1A'),
    P(2, 3, r'改用一個質量較大的鋼珠從同一點釋放，它會否擊中目標？解釋你的答案。', r'A steel ball of larger mass is released from the same point. Will it hit the target? Explain your answer.',
      r'會。由 $mgH=\frac{1}{2}mu^2$，$u=\sqrt{2gH}$ 與質量無關；' + M('1') + r'\\ 飛行時間也與質量無關，所以射程相同。' + M('1'),
      r'Yes. From $mgH=\frac{1}{2}mu^2$, $u=\sqrt{2gH}$ is independent of mass;' + M('1') + r'\\ the time of flight is also independent of mass, so the range is the same.' + M('1'), '1+1')])

# ---- SQ30 難：兩個高度同一落點
hP, hQ, D = 7.2, 1.8, 6.0; tP, tQ = tfall(hP), tfall(hQ); uP, uQ = D / tP, D / tQ
sq(3, r'小明在一幢大廈 7.2 m 高的窗口把球 P 水平拋出，同時小華在同一幢大廈 1.8 m 高的窗口（在小明的正下方）把球 Q 水平拋出。兩球都落在地上與大廈相距 6.0 m 的同一點。' + GZ,
   r'Siu Ming throws ball P horizontally from a window 7.2 m above the ground. At the same instant, Siu Wah throws ball Q horizontally from a window 1.8 m above the ground directly below him in the same building. Both balls land at the same point on the ground, 6.0 m from the building. ' + GE,
   [P(3, 4, r'求 P 和 Q 被拋出時的速率。', r'Find the speeds at which P and Q were thrown.',
      r'$t_P=\sqrt{\dfrac{2(7.2)}{9.81}}=%s$ s，$t_Q=\sqrt{\dfrac{2(1.8)}{9.81}}=%s$ s' % (f(tP), f(tQ)) + M('1M') + r'\\ $u_P=\dfrac{6.0}{%s}=%s$ m s$^{-1}$' % (f(tP), f(uP)) + M('1A') + r'\\ $u_Q=\dfrac{6.0}{%s}=%s$ m s$^{-1}$' % (f(tQ), f(uQ)) + M('1A'),
      r'$t_P=\sqrt{\dfrac{2(7.2)}{9.81}}=%s$ s, $t_Q=\sqrt{\dfrac{2(1.8)}{9.81}}=%s$ s' % (f(tP), f(tQ)) + M('1M') + r'\\ $u_P=\dfrac{6.0}{%s}=%s$ m s$^{-1}$' % (f(tP), f(uP)) + M('1A') + r'\\ $u_Q=\dfrac{6.0}{%s}=%s$ m s$^{-1}$' % (f(tQ), f(uQ)) + M('1A'), '1M+1A+1A'),
    P(2, 3, r'不用計算數值，解釋為何 $u_Q=2u_P$。', r'Without calculating values, explain why $u_Q=2u_P$.',
      r'$t\propto\sqrt{h}$，$h_P=4h_Q$，所以 $t_P=2t_Q$。' + M('1') + r'\\ 兩者射程相同，$u=\dfrac{D}{t}$，所以 $u_Q=2u_P$。' + M('1'),
      r'$t\propto\sqrt{h}$ and $h_P=4h_Q$, so $t_P=2t_Q$.' + M('1') + r'\\ The ranges are equal and $u=\dfrac{D}{t}$, so $u_Q=2u_P$.' + M('1'), '1+1'),
    P(2, 3, r'哪個球先落地？兩球落地的時間相差多少？', r'Which ball lands first? What is the time difference between the two landings?',
      r'Q 先落地。' + M('1') + r'\\ 相差 $%s-%s=%s$ s' % (f(tP), f(tQ), f(tP - tQ)) + M('1A'),
      r'Q lands first.' + M('1') + r'\\ Difference $=%s-%s=%s$ s' % (f(tP), f(tQ), f(tP - tQ)) + M('1A'), '1+1A')])

# ======================================================================
# S 短計算（20 題）
# ======================================================================
def two(zh1, en1, zh2, en2):
    return (zh1 + M('1M') + r'\\ ' + zh2 + M('1A'), en1 + M('1M') + r'\\ ' + en2 + M('1A'))


def three(zh1, en1, zh2, en2, zh3, en3):
    return (zh1 + M('1M') + r'\\ ' + zh2 + M('1M') + r'\\ ' + zh3 + M('1A'),
            en1 + M('1M') + r'\\ ' + en2 + M('1M') + r'\\ ' + en3 + M('1A'))


# S1 易：彈擦膠
H, d = 0.78, 0.55; t = tfall(H)
a = three(r'$0.78=\frac{1}{2}(9.81)t^2$', r'$0.78=\frac{1}{2}(9.81)t^2$', r'$t=%s$ s' % f(t), r'$t=%s$ s' % f(t),
          r'$u=\dfrac{0.55}{%s}=%s$ m s$^{-1}$' % (f(t), f(d / t)), r'$u=\dfrac{0.55}{%s}=%s$ m s$^{-1}$' % (f(t), f(d / t)))
S(1, 3, 4, r'一名學生把一塊擦膠從 0.78 m 高的書桌邊水平彈出，擦膠落在與書桌邊正下方相距 0.55 m 的地上。' + GZ + '求擦膠離開書桌時的速率。',
  r'A student flicks an eraser horizontally off the edge of a desk 0.78 m high. It lands on the floor 0.55 m from the point directly below the edge. ' + GE + ' Find the speed of the eraser when it leaves the desk.', *a)

# S2 易：圍牆頂
H, u = 2.2, 4.0; t = tfall(H)
a = three(r'$2.2=\frac{1}{2}(9.81)t^2$', r'$2.2=\frac{1}{2}(9.81)t^2$', r'$t=%s$ s' % f(t), r'$t=%s$ s' % f(t),
          r'$x=4.0\times%s=%s$ m' % (f(t), f(u * t)), r'$x=4.0\times%s=%s$ m' % (f(t), f(u * t)))
S(1, 3, 4, r'一個球以 4.0 m s$^{-1}$ 的速率從 2.2 m 高的圍牆頂被水平拋出。' + GZ + '求球落地點與牆腳的距離。',
  r'A ball is thrown horizontally at 4.0 m s$^{-1}$ from the top of a wall 2.2 m high. ' + GE + ' Find the distance between the landing point and the foot of the wall.', *a)

# S3 易：塔頂落下時間
H = 33.0; t = tfall(H)
a = two(r'$33=\frac{1}{2}(9.81)t^2$', r'$33=\frac{1}{2}(9.81)t^2$', r'$t=%s$ s' % f(t), r'$t=%s$ s' % f(t))
S(1, 2, 3, r'一塊石以 6.0 m s$^{-1}$ 的速率從 33 m 高的觀景台被水平拋出，落在下面的水平地面上。' + GZ + '求石在空中的時間。',
  r'A stone is thrown horizontally at 6.0 m s$^{-1}$ from a viewing platform 33 m high and lands on the level ground below. ' + GE + ' Find the time the stone spends in the air.', *a)

# S4 中：箭的下落距離
u, d = 75.0, 40.0; t = d / u; y = 0.5 * G * t * t
a = two(r'$t=\dfrac{40}{75}=%s$ s' % f(t), r'$t=\dfrac{40}{75}=%s$ s' % f(t), r'下落 $=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t), f(y)), r'Drop $=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t), f(y)))
S(2, 2, 3, r'一枝箭以 75 m s$^{-1}$ 的速率水平射出，射出時正對 40 m 外箭靶的中心。' + GZ + '求箭擊中箭靶的位置在中心之下多少。',
  r'An arrow is shot horizontally at 75 m s$^{-1}$, aimed directly at the centre of a target 40 m away. ' + GE + ' Find how far below the centre the arrow hits the target.', *a)

# S5 易：水龍頭
H, u = 0.35, 0.60; t = tfall(H)
a = three(r'$0.35=\frac{1}{2}(9.81)t^2$', r'$0.35=\frac{1}{2}(9.81)t^2$', r'$t=%s$ s' % f(t), r'$t=%s$ s' % f(t),
          r'$x=0.60\times%s=%s$ m' % (f(t), f(u * t)), r'$x=0.60\times%s=%s$ m' % (f(t), f(u * t)))
S(1, 3, 4, r'水以 0.60 m s$^{-1}$ 的速率從一個水平的水龍頭射出，水龍頭出口在洗手盆底之上 0.35 m。視水為一連串質點。' + GZ + '求水落在盆底的位置與出口正下方的距離。',
  r'Water leaves a horizontal tap at 0.60 m s$^{-1}$. The outlet is 0.35 m above the bottom of the sink. Treat the water as a stream of particles. ' + GE + ' Find the distance between the point where the water hits the bottom of the sink and the point directly below the outlet.', *a)

# S6 易：硬幣（已知時間）
d, t = 0.42, 0.44
a = two(r'$u=\dfrac{x}{t}=\dfrac{0.42}{0.44}$', r'$u=\dfrac{x}{t}=\dfrac{0.42}{0.44}$', r'$=%s$ m s$^{-1}$' % f(d / t), r'$=%s$ m s$^{-1}$' % f(d / t))
S(1, 2, 3, r'一枚硬幣以水平速度滑離櫃枱邊緣，0.44 s 後落在與櫃枱邊緣正下方相距 0.42 m 的地上。忽略空氣阻力。求硬幣離開櫃枱時的速率。',
  r'A coin slides off the edge of a counter with a horizontal velocity and lands 0.44 s later on the floor, 0.42 m from the point directly below the edge. Neglect air resistance. Find the speed of the coin when it leaves the counter.', *a)

# S7 中：飛機投下物資的距離
u, H = 150.0, 245.0; t = tfall(H)
a = three(r'$245=\frac{1}{2}(9.81)t^2$', r'$245=\frac{1}{2}(9.81)t^2$', r'$t=%s$ s' % f(t), r'$t=%s$ s' % f(t),
          r'$x=150\times%s=%s$ m' % (f(t), f(u * t)), r'$x=150\times%s=%s$ m' % (f(t), f(u * t)))
S(2, 3, 4, r'一架飛機以 150 m s$^{-1}$ 的速度在 245 m 的高度水平飛行，要把一個浮標投到海面上的 Y 點。' + GZ + '飛機應在與 Y 點相距多少的水平距離時投下浮標？',
  r'An aircraft flies horizontally at 150 m s$^{-1}$ at a height of 245 m and is to drop a buoy onto point Y on the sea. ' + GE + ' At what horizontal distance from Y should the buoy be released?', *a)

# S8 易：求桌高
u, d = 1.6, 0.62; t = d / u; h = 0.5 * G * t * t
a = two(r'$t=\dfrac{0.62}{1.6}=%s$ s' % f(t), r'$t=\dfrac{0.62}{1.6}=%s$ s' % f(t), r'$h=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t), f(h)), r'$h=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t), f(h)))
S(1, 2, 3, r'一粒彈珠以 1.6 m s$^{-1}$ 的速率從桌邊水平滾出，落在與桌邊正下方相距 0.62 m 的地上。' + GZ + '求桌的高度。',
  r'A marble rolls horizontally off the edge of a table at 1.6 m s$^{-1}$ and lands on the floor 0.62 m from the point directly below the edge. ' + GE + ' Find the height of the table.', *a)

# S9 中：射程比例
a = two(r'高度相同，時間相同，$R\propto u$', r'Same height, so same time and $R\propto u$', r'$R=2.4\times\dfrac{5.0}{3.0}=4.0$ m', r'$R=2.4\times\dfrac{5.0}{3.0}=4.0$ m')
S(2, 2, 3, r'一個球以 3.0 m s$^{-1}$ 的速率從某窗口被水平拋出，落在與窗口正下方相距 2.4 m 的地上。若在同一窗口以 5.0 m s$^{-1}$ 的速率水平拋出，球的落點與窗口正下方相距多遠？忽略空氣阻力。',
  r'A ball thrown horizontally at 3.0 m s$^{-1}$ from a window lands 2.4 m from the point directly below the window. If it is thrown horizontally at 5.0 m s$^{-1}$ from the same window, how far from the point directly below the window does it land? Neglect air resistance.', *a)

# S10 中：所需高度
u, R = 3.0, 2.0; t = R / u; h = 0.5 * G * t * t
a = two(r'$t=\dfrac{2.0}{3.0}=%s$ s' % f(t), r'$t=\dfrac{2.0}{3.0}=%s$ s' % f(t), r'$h=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t), f(h)), r'$h=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t), f(h)))
S(2, 2, 3, r'一部發射器以 3.0 m s$^{-1}$ 的速率把小球水平射出。要令小球的水平射程為 2.0 m，發射器應放在離地多高的位置？' + GZ,
  r'A launcher projects a small ball horizontally at 3.0 m s$^{-1}$. At what height above the floor should the launcher be placed so that the horizontal range is 2.0 m? ' + GE, *a)

# S11 中：由水平位移求時間再求下落
x, t = 2.4, 0.40
a = three(r'$u=\dfrac{2.4}{0.40}=6.0$ m s$^{-1}$', r'$u=\dfrac{2.4}{0.40}=6.0$ m s$^{-1}$', r'$y=\frac{1}{2}(9.81)(0.40)^2$', r'$y=\frac{1}{2}(9.81)(0.40)^2$',
          r'$=%s$ m' % f(0.5 * G * 0.16), r'$=%s$ m' % f(0.5 * G * 0.16))
S(2, 3, 4, r'一個球從高處被水平拋出。拋出後 0.40 s，球與拋出點的水平距離為 2.4 m，球仍在空中。' + GZ + '求球被拋出時的速率，以及這 0.40 s 內球下落的距離。',
  r'A ball is thrown horizontally from a height. 0.40 s after projection, its horizontal distance from the point of projection is 2.4 m and it is still in the air. ' + GE + ' Find the speed at which it was thrown and the distance it has fallen in these 0.40 s.', *a)

# S12 中：越過溝渠
gap, dh = 3.0, 0.50; t = tfall(dh); u = gap / t
a = three(r'$0.50=\frac{1}{2}(9.81)t^2$', r'$0.50=\frac{1}{2}(9.81)t^2$', r'$t=%s$ s' % f(t), r'$t=%s$ s' % f(t),
          r'$u_{\min}=\dfrac{3.0}{%s}=%s$ m s$^{-1}$' % (f(t), f(u)), r'$u_{\min}=\dfrac{3.0}{%s}=%s$ m s$^{-1}$' % (f(t), f(u)))
S(2, 3, 4, r'一架單車要從一條斜坡的水平末端飛越 3.0 m 闊的溝渠，對岸比末端低 0.50 m。視單車為質點。' + GZ + '求單車離開末端時所需的最低速率。',
  r'A bicycle is to leave the horizontal end of a ramp and jump across a ditch 3.0 m wide. The far bank is 0.50 m lower than the end of the ramp. Treat the bicycle as a particle. ' + GE + ' Find the minimum speed needed when the bicycle leaves the ramp.', *a)

# S13 中：閃光頻率
fz, dx = 20.0, 0.060
a = two(r'閃光間隔 $=\dfrac{1}{20}=0.050$ s', r'Interval between flashes $=\dfrac{1}{20}=0.050$ s', r'$u=\dfrac{0.060}{0.050}=1.2$ m s$^{-1}$', r'$u=\dfrac{0.060}{0.050}=1.2$ m s$^{-1}$')
S(2, 2, 3, r'用每秒閃光 20 次的頻閃燈拍攝一個被水平拋出的小球，照片中相鄰影像之間的水平距離為 6.0 cm。忽略空氣阻力。求小球被拋出時的速率。',
  r'A small ball thrown horizontally is photographed with a stroboscope flashing 20 times per second. The horizontal distance between neighbouring images is 6.0 cm. Neglect air resistance. Find the speed at which the ball was thrown.', *a)

# S14 中：懸崖求初速
H, d = 52.0, 30.0; t = tfall(H)
a = three(r'$52=\frac{1}{2}(9.81)t^2$', r'$52=\frac{1}{2}(9.81)t^2$', r'$t=%s$ s' % f(t), r'$t=%s$ s' % f(t),
          r'$u=\dfrac{30}{%s}=%s$ m s$^{-1}$' % (f(t), f(d / t)), r'$u=\dfrac{30}{%s}=%s$ m s$^{-1}$' % (f(t), f(d / t)))
S(2, 3, 4, r'一塊石從 52 m 高的海崖頂被水平拋出，落在海面上與崖腳相距 30 m 的位置。' + GZ + '求石被拋出時的速率。',
  r'A stone is thrown horizontally from the top of a sea cliff 52 m high and lands on the sea 30 m from the foot of the cliff. ' + GE + ' Find the speed at which it was thrown.', *a)

# S15 中：輸送帶
u, H = 1.8, 0.95; t = tfall(H)
a = three(r'$0.95=\frac{1}{2}(9.81)t^2$', r'$0.95=\frac{1}{2}(9.81)t^2$', r'$t=%s$ s' % f(t), r'$t=%s$ s' % f(t),
          r'$x=1.8\times%s=%s$ m' % (f(t), f(u * t)), r'$x=1.8\times%s=%s$ m' % (f(t), f(u * t)))
S(2, 3, 4, r'在工廠中，罐頭隨輸送帶以 1.8 m s$^{-1}$ 的速度水平移動，在末端離開後落入下方 0.95 m 的收集箱底部。' + GZ + '求罐頭落點與輸送帶末端的水平距離。',
  r'In a factory, cans move horizontally at 1.8 m s$^{-1}$ on a conveyor belt. They leave the end and fall onto the bottom of a collecting bin 0.95 m below. ' + GE + ' Find the horizontal distance between the end of the belt and the landing point.', *a)

# S16 難：光滑斜坡滑下後飛出
Hr, h = 0.45, 1.00; v = math.sqrt(2 * G * Hr); t = tfall(h)
a = three(r'$v=\sqrt{2(9.81)(0.45)}=%s$ m s$^{-1}$' % f(v), r'$v=\sqrt{2(9.81)(0.45)}=%s$ m s$^{-1}$' % f(v),
          r'$t=\sqrt{\dfrac{2(1.00)}{9.81}}=%s$ s' % f(t), r'$t=\sqrt{\dfrac{2(1.00)}{9.81}}=%s$ s' % f(t),
          r'$x=%s\times%s=%s$ m' % (f(v), f(t), f(v * t)), r'$x=%s\times%s=%s$ m' % (f(v), f(t), f(v * t)))
S(3, 3, 4, r'一個小方塊由靜止從光滑的彎道滑下，彎道頂端比末端高 0.45 m。彎道的末端是水平的，在離地 1.00 m 的平台邊緣。' + GZ + '求小方塊落地點與平台邊緣正下方的距離。',
  r'A small block slides from rest down a smooth curved track whose top is 0.45 m higher than its end. The end of the track is horizontal and at the edge of a platform 1.00 m above the ground. ' + GE + ' Find the distance between the landing point and the point directly below the edge of the platform.', *a)

# S17 難：爆炸彈開（動量）後平拋
mA, mB, vA, H = 0.30, 0.20, 1.2, 0.80; vB = mA * vA / mB; t = tfall(H)
a = three(r'$0=0.30(1.2)-0.20v_B$，$v_B=%s$ m s$^{-1}$' % f(vB, 2), r'$0=0.30(1.2)-0.20v_B$, $v_B=%s$ m s$^{-1}$' % f(vB, 2),
          r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s' % f(t), r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s' % f(t),
          r'$x=%s\times%s=%s$ m' % (f(vB, 2), f(t), f(vB * t)), r'$x=%s\times%s=%s$ m' % (f(vB, 2), f(t), f(vB * t)))
S(3, 3, 5, r'兩架玩具車 A（0.30 kg）和 B（0.20 kg）中間夾着一條壓縮了的彈簧，靜止在 0.80 m 高的光滑桌面正中。彈簧釋放後，A 以 1.2 m s$^{-1}$ 向左移動，B 向右移動，兩車分別從桌的左右兩邊水平駛離桌面。' + GZ + '求 B 落地點與桌右邊正下方的距離。',
  r'Two toy cars A (0.30 kg) and B (0.20 kg), with a compressed spring between them, rest at the middle of a smooth table top 0.80 m high. When the spring is released, A moves left at 1.2 m s$^{-1}$ and B moves right; the cars leave the left and right edges of the table horizontally. ' + GE + ' Find the distance between B’s landing point and the point directly below the right edge of the table.', *a)

# S18 難：水平位移等於下落距離
u = 4.0; t = 2 * u / G
a = two(r'$ut=\frac{1}{2}gt^2$，$t=\dfrac{2u}{g}=\dfrac{2(4.0)}{9.81}$', r'$ut=\frac{1}{2}gt^2$, $t=\dfrac{2u}{g}=\dfrac{2(4.0)}{9.81}$', r'$=%s$ s' % f(t), r'$=%s$ s' % f(t))
S(3, 2, 3, r'一個球以 4.0 m s$^{-1}$ 的速率從高崖頂被水平拋出。' + GZ + '拋出後多久，球的水平位移的大小等於它下落的距離？（球仍在空中）',
  r'A ball is thrown horizontally at 4.0 m s$^{-1}$ from the top of a high cliff. ' + GE + ' How long after projection is the magnitude of the horizontal displacement equal to the distance fallen? (The ball is still in the air.)', *a)

# S19 難：射程增加所需高度
h0, R0, R1 = 0.90, 1.2, 1.8; h1 = h0 * (R1 / R0) ** 2
a = two(r'速率不變，$R\propto\sqrt{h}$，$\dfrac{h}{0.90}=\left(\dfrac{1.8}{1.2}\right)^2$', r'Same speed, $R\propto\sqrt{h}$, $\dfrac{h}{0.90}=\left(\dfrac{1.8}{1.2}\right)^2$',
        r'$h=%s$ m' % f(h1), r'$h=%s$ m' % f(h1))
S(3, 2, 3, r'一粒彈珠從 0.90 m 高的桌邊水平滾出，射程為 1.2 m。要令彈珠以相同速率水平滾出時的射程變為 1.8 m，桌的高度應為多少？忽略空氣阻力。',
  r'A marble rolling horizontally off the edge of a table 0.90 m high has a range of 1.2 m. To make the range 1.8 m when it rolls off horizontally at the same speed, what should the height of the table be? Neglect air resistance.', *a)

# S20 中：擊中牆壁的高度
u, D, H = 8.0, 4.5, 2.0; t = D / u; y = 0.5 * G * t * t
a = three(r'$t=\dfrac{4.5}{8.0}=%s$ s' % f(t), r'$t=\dfrac{4.5}{8.0}=%s$ s' % f(t), r'下落 $=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t), f(y)), r'Drop $=\frac{1}{2}(9.81)(%s)^2=%s$ m' % (f(t), f(y)),
          r'離地 $=2.0-%s=%s$ m' % (f(y), f(H - y)), r'Height above ground $=2.0-%s=%s$ m' % (f(y), f(H - y)))
S(2, 3, 4, r'一個球以 8.0 m s$^{-1}$ 的速率從離地 2.0 m 的高度被水平拋向 4.5 m 外的一幅垂直牆壁。' + GZ + '求球擊中牆壁時離地的高度。',
  r'A ball is thrown horizontally at 8.0 m s$^{-1}$ from 2.0 m above the ground towards a vertical wall 4.5 m away. ' + GE + ' Find the height above the ground at which the ball hits the wall.', *a)
assert H - y > 0


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('horiz', 'MC'): 50, ('horiz', 'SQ'): 30, ('horiz', 'S'): 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3), i
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            if '_chk' in q:
                assert q['opts'][idx] == q['_chk'], (i, q['opts'][idx], q['_chk'])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, (i, sum(p['marks'] for p in q['parts']))
        else:
            assert 2 <= q['marks'] <= 3, i
    # 重點數值重算
    assert NSTEP == 2 and n25 == 3
    assert abs(tfall(0.80) - 0.40386) < 1e-4 and abs(2.8 * math.sqrt(2) - 3.96) < 0.01
    assert abs(Hn - 0.45) < 1e-9 and f(0.5 * G * 0.25) == '1.23'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
