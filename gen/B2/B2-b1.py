# B2 新題（批次 B2-b1）：加速度、勻加速運動方程
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'acc': {'zh': '加速度', 'en': 'Acceleration'},
          'suvat': {'zh': '勻加速運動方程', 'en': 'Equations of uniformly accelerated motion'}}


# ---------------- 數字格式 ----------------
def sf(x, n=2):
    """x 取 n 位有效數字（四捨五入 ROUND_HALF_UP，保留尾 0）。"""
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


def sg(x, n=2):
    """帶正號的數值（$+2.0$ / $-2.0$），不含 $。"""
    s = sf(x, n)
    return s if s.startswith('-') else '+' + s


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
KMH = r'km h$^{-1}$'
UMS = r'\,\mathrm{m\,s^{-1}}'
UMS2 = r'\,\mathrm{m\,s^{-2}}'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>=Stealth]'
END = r'\end{tikzpicture}'
POS = {'zh': '正方向', 'en': 'positive direction'}


def vehicle(kind, x, y=0.0):
    if kind == 'car':
        return (r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.6, y + 0.18, x + 0.6, y + 0.55) +
                r'\draw[thick,fill=white] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.38, y + 0.55, x - 0.22, y + 0.85, x + 0.25, y + 0.85, x + 0.42, y + 0.55) +
                r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.15) (%.3f,%.3f) circle (0.15);' % (x - 0.33, y + 0.16, x + 0.33, y + 0.16))
    if kind == 'tram':
        b = r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.95, y + 0.2, x + 0.95, y + 0.95)
        for i in range(4):
            xx = x - 0.8 + i * 0.42
            b += r'\draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xx, y + 0.55, xx + 0.3, y + 0.82)
        b += r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.12) (%.3f,%.3f) circle (0.12);' % (x - 0.6, y + 0.13, x + 0.6, y + 0.13)
        return b
    if kind == 'cart':
        return (r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.45, y + 0.2, x + 0.45, y + 0.5) +
                r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.11) (%.3f,%.3f) circle (0.11);' % (x - 0.27, y + 0.12, x + 0.27, y + 0.12))
    if kind == 'boat':
        return (r'\draw[thick,fill=white] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (x - 0.75, y + 0.38, x + 0.8, y + 0.38, x + 0.5, y - 0.05, x - 0.6, y - 0.05) +
                r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.35, y + 0.38, x + 0.2, y + 0.68))
    if kind == 'ball':
        return r'\draw[thick,fill=gray!25] (%.3f,%.3f) circle (0.22);' % (x, y + 0.22)
    if kind == 'sled':
        return (r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.5, y + 0.15, x + 0.5, y + 0.45) +
                r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) to[out=0,in=-90] (%.3f,%.3f);' % (x - 0.6, y + 0.02, x + 0.5, y + 0.02, x + 0.7, y + 0.2))
    if kind == 'bike':
        return (r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.25) (%.3f,%.3f) circle (0.25);' % (x - 0.4, y + 0.25, x + 0.4, y + 0.25) +
                r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
                    x - 0.4, y + 0.25, x - 0.05, y + 0.6, x + 0.3, y + 0.6, x + 0.4, y + 0.25, x - 0.05, y + 0.6, x, y + 0.25) +
                r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.3, y + 0.6, x + 0.3, y + 0.75))
    raise ValueError(kind)


def ground(kind, x0, x1, y=0.0):
    if kind == 'water':
        return (r'\draw[thick] plot[domain=%.3f:%.3f,samples=120,smooth] (\x,{%.3f+0.05*sin(\x*720)});' % (x0, x1, y) +
                r'\draw[gray] plot[domain=%.3f:%.3f,samples=120,smooth] (\x,{%.3f+0.04*sin(\x*720+90)});' % (x0 + 0.1, x1 - 0.1, y - 0.22))
    b = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y, x1, y)
    x = x0 + 0.1
    while x < x1 - 0.1:
        b += r'\draw[gray] (%.3f,%.3f) -- ++(-0.15,-0.15);' % (x + 0.15, y)
        x += 0.3
    return b


def road(L, W, kind, objs=(), pts=(), vels=(), dims=(), pos=True, gk='road', top=None):
    """水平場景：objs=[x]，pts=[(標籤, x)] 豎虛線記號，vels=[(x, 文字, 方向±1)]，dims=[(x1, x2, 文字)]。"""
    b = PIC + ground(gk, -0.3, W + 0.3)
    for lab, x in pts:
        b += r'\draw[densely dashed] (%.3f,-0.25) -- (%.3f,1.9); \node[above,inner sep=2pt] at (%.3f,1.9) {%s};' % (x, x, x, lab)
    for x in objs:
        b += vehicle(kind, x, 0.05 if gk == 'water' else 0.0)
    for x, t, d in vels:
        x0, x1 = x + 0.15 * d, x + 1.3 * d
        b += r'\draw[very thick,->] (%.3f,1.2) -- (%.3f,1.2); \node[%s,inner sep=4pt] at (%.3f,1.2) {%s};' % (x0, x1, 'above right' if d > 0 else 'above left', x0 - 0.1 * d, t)
    for x1, x2, t in dims:
        b += (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,-0.75) -- (%.3f,-0.75) node[midway,below,inner sep=2pt] {%s};' % (x1, x2, t) +
              r'\draw[gray] (%.3f,-0.25) -- (%.3f,-0.9) (%.3f,-0.25) -- (%.3f,-0.9);' % (x1, x1, x2, x2))
    if pos:
        yy = max(top if top is not None else 2.2, 2.75 if pts else 0)
        b += r'\draw[thick,->] (%.3f,%.3f) -- (%.3f,%.3f) node[right] {%s};' % (W - 1.6 - (0.6 if L == 'en' else 0), yy, W - 0.6 - (0.6 if L == 'en' else 0), yy, POS[L])
    return b + END


def incline(L, kind='cart', ang=20, length=6.0, objf=0.75, dim=None, vel=None, mark=None, flat=True, pos=True):
    """斜面：底在右 (X0,0)，頂在左 (0,ty)。objf=物體位置（由底量起佔斜面長的比例）；
    vel=(文字, +1 沿斜面向上 / -1 向下)；mark=(標籤, 比例)；dim=文字（沿斜面全長尺寸）。"""
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    X0 = length * c
    ty = length * s_
    P = lambda f: (X0 - f * length * c, f * length * s_)
    nx, ny = s_, c          # 斜面外法線
    ux, uy = -c, s_         # 沿斜面向上
    b = PIC + r'\draw[thick] (0,%.3f) -- (0,0) -- (%.3f,0) -- cycle;' % (ty, X0)
    if flat:
        b += r'\draw[thick] (%.3f,0) -- (%.3f,0);' % (X0, X0 + 1.2)
    ox, oy = P(objf)
    if kind == 'ball':
        b += r'\draw[thick,fill=gray!25] (%.3f,%.3f) circle (0.22);' % (ox + 0.22 * nx, oy + 0.22 * ny)
    elif kind == 'block':
        b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f] \draw[thick,fill=gray!15] (-0.35,0) rectangle (0.35,0.45); \end{scope}' % (ox, oy, -ang)
    else:
        b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]' % (ox, oy, -ang)
        b += r'\draw[thick,fill=white] (-0.42,0.2) rectangle (0.42,0.5); \draw[thick,fill=white] (-0.25,0.11) circle (0.1) (0.25,0.11) circle (0.1);'
        b += r'\end{scope}'
    if vel:
        t, d = vel
        bx, by = ox + 0.95 * nx, oy + 0.95 * ny
        b += r'\draw[very thick,->] (%.3f,%.3f) -- (%.3f,%.3f);' % (bx - 0.45 * ux * d, by - 0.45 * uy * d, bx + 0.55 * ux * d, by + 0.55 * uy * d)
        b += r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (bx + 0.15 * nx, by + 0.15 * ny, t)
    if mark:
        lab, f = mark
        mx, my = P(f)
        b += r'\fill (%.3f,%.3f) circle (1.8pt); \node[below left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (mx, my, mx, my, lab)
    if dim:
        k = 1.9
        ax, ay = X0 + k * nx, k * ny
        bx2, by2 = k * nx, ty + k * ny
        b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,sloped,inner sep=2pt] {%s};' % (bx2, by2, ax, ay, dim)
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (X0 + 0.1 * nx, 0.1 * ny, ax + 0.15 * nx, ay + 0.15 * ny, 0.1 * nx, ty + 0.1 * ny, bx2 + 0.15 * nx, by2 + 0.15 * ny)
    if pos:
        px, py = X0 + 0.3, -0.75
        b += r'\draw[thick,->] (%.3f,%.3f) -- ++(%.3f,%.3f);' % (px + 0.8 * c, py, -0.8 * c, 0.8 * s_)
        b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (px + 0.9 * c, py + 0.1, '正方向：沿斜面向上' if L == 'zh' else 'positive: up the slope')
    return b + END


def wall(L, v1, v2):
    b = PIC + r'\fill[gray!30] (5.0,-0.4) rectangle (5.4,2.6); \draw[thick] (5.0,-0.4) -- (5.0,2.6);'
    b += r'\draw[thick] (-0.3,-0.4) -- (5.0,-0.4);'
    b += r'\node[left] at (-0.4,1.8) {%s}; \node[left] at (-0.4,0.3) {%s};' % (('撞牆前', '撞牆後') if L == 'zh' else ('before', 'after'))
    b += r'\draw[thick,fill=gray!25] (3.3,1.8) circle (0.25); \draw[very thick,->] (1.4,1.8) -- (2.8,1.8) node[midway,above,inner sep=6pt] {%s};' % v1
    b += r'\draw[thick,fill=gray!25] (3.3,0.3) circle (0.25); \draw[very thick,->] (2.8,0.3) -- (1.4,0.3) node[midway,above,inner sep=6pt] {%s};' % v2
    b += r'\draw[thick,->] (0.2,2.55) -- (1.2,2.55) node[right] {%s};' % POS[L]
    return b + END


def table(rows, cw=1.5, hw=2.4, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    if isinstance(cw, (int, float)):
        cw = [cw] * (ncol - 1)
    W = hw + sum(cw)
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    x = hw
    xs = []
    for c in range(ncol - 1):
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
        xs.append(x + cw[c] / 2)
        x += cw[c]
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (xs[c], y, v)
    return b + END


def tfig(zh_rows, en_rows, **k):
    return {'fig_zh': table(zh_rows, **k), 'fig_en': table(en_rows, **k)}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
random.Random(2025).shuffle(_LET)
_li = [0]


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = _LET[_li[0]]; _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    assert len(opts) == 3
    opts.insert(pos, correct)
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


def ok(x, y, tol=1e-9):
    assert abs(x - y) < tol * max(1, abs(y)), (x, y)


Q = []
A = 'acc'
U = 'suvat'

# =====================================================================
# 加速度 MC（17）
# =====================================================================
# a-MC1 易
u, v, t = 2.0, 8.0, 4.0
a = (v - u) / t; ok(a, 1.5)
Q.append(mc(A, 1,
    r'一部電車沿直路軌行駛，其速率在 4.0 s 內由 2.0 %s 均勻增至 8.0 %s。電車的加速度是' % (MS, MS),
    r'A tram travels along a straight track. Its speed increases uniformly from 2.0 %s to 8.0 %s in 4.0 s. The acceleration of the tram is' % (MS, MS),
    sf(a) + ' ' + MS2, [sf(v / t) + ' ' + MS2, sf((u + v) / t) + ' ' + MS2, sf(t / (v - u)) + ' ' + MS2],
    r'$a=\dfrac{v-u}{t}=\dfrac{8.0-2.0}{4.0}=%s%s$。2.0：只用末速度除以時間；2.5：把 $u$ 和 $v$ 相加；0.67：把公式倒轉了。' % (sf(a), UMS2),
    r'$a=\dfrac{v-u}{t}=\dfrac{8.0-2.0}{4.0}=%s%s$. 2.0: final velocity divided by time; 2.5: $u$ and $v$ added; 0.67: the formula is inverted.' % (sf(a), UMS2)))

# a-MC2 易：單位
Q.append(mc(A, 1,
    r'下列哪一個是加速度的國際單位制 (SI) 單位？',
    r'Which of the following is the SI unit of acceleration?',
    'm s$^{-2}$', ['m s$^{-1}$', 'm$^{2}$ s$^{-1}$', 'm s$^{2}$'],
    r'加速度 = 速度的改變 ÷ 時間，單位是 (m s$^{-1}$) ÷ s = m s$^{-2}$。m s$^{-1}$ 是速度的單位。',
    r'Acceleration = change in velocity ÷ time, so its unit is (m s$^{-1}$) ÷ s = m s$^{-2}$. m s$^{-1}$ is the unit of velocity.'))

# a-MC3 易
v, t = 6.0, 2.5
a = v / t; ok(a, 2.4)
Q.append(mc(A, 1,
    r'一部航拍機由靜止開始豎直向上升，2.5 s 後速率達到 6.0 %s。假設航拍機作勻加速運動，它的加速度量值是' % MS,
    r'A drone starts from rest and rises vertically. Its speed reaches 6.0 %s after 2.5 s. Assuming uniform acceleration, the magnitude of its acceleration is' % MS,
    sf(a) + ' ' + MS2, [sf(v * t) + ' ' + MS2, sf(t / v) + ' ' + MS2, sf(v / (2 * t)) + ' ' + MS2],
    r'$a=\dfrac{v-u}{t}=\dfrac{6.0-0}{2.5}=%s%s$。15：把速度乘以時間；0.42：公式倒轉；1.2：多除了 2。' % (sf(a), UMS2),
    r'$a=\dfrac{v-u}{t}=\dfrac{6.0-0}{2.5}=%s%s$. 15: velocity multiplied by time; 0.42: formula inverted; 1.2: wrongly divided by 2.' % (sf(a), UMS2)))

# a-MC4 易：減速符號
u, v, t = 25.0, 10.0, 30.0
a = (v - u) / t; ok(a, -0.5)
Q.append(mc(A, 1,
    r'一列火車駛近車站，其速率在 30 s 內由 25 %s 均勻減至 10 %s。取火車的運動方向為正，火車的加速度是' % (MS, MS),
    r'A train approaches a station. Its speed decreases uniformly from 25 %s to 10 %s in 30 s. Taking the direction of motion as positive, the acceleration of the train is' % (MS, MS),
    '$%s$ %s' % (sf(a), MS2), ['$+%s$ %s' % (sf(-a), MS2), '$%s$ %s' % (sf(-(u + v) / t), MS2), '$%s$ %s' % (sf(-u / t), MS2)],
    r'$a=\dfrac{v-u}{t}=\dfrac{10-25}{30}=%s%s$。負號表示加速度與運動方向相反（減速）。$+0.50$：漏了負號；$-1.2$：把 $u$、$v$ 相加；$-0.83$：只用了初速。' % (sf(a), UMS2),
    r'$a=\dfrac{v-u}{t}=\dfrac{10-25}{30}=%s%s$. The negative sign shows the acceleration is opposite to the motion (slowing down). $+0.50$: sign missed; $-1.2$: $u$ and $v$ added; $-0.83$: only the initial velocity used.' % (sf(a), UMS2)))

# a-MC5 中：判斷
Q.append(mc(A, 2,
    r'下列有關加速度的敘述，哪些是正確的？\\(1) 加速度是速度隨時間的變化率。\\(2) 物體的加速度為零時，它必定處於靜止狀態。\\(3) 物體以恆定速率沿直線向同一方向運動時，它的加速度為零。',
    r'Which of the following statements about acceleration are correct?\\(1) Acceleration is the rate of change of velocity with time.\\(2) When the acceleration of an object is zero, the object must be at rest.\\(3) When an object moves in one direction along a straight line at a constant speed, its acceleration is zero.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 正確，這是加速度的定義。(2) 錯誤：加速度為零只表示速度不變，物體可以作勻速運動。(3) 正確：沿直線同向而速率不變，即速度不變，加速度為零。',
    r'(1) is correct: this is the definition of acceleration. (2) is wrong: zero acceleration only means the velocity is constant; the object may move at a constant velocity. (3) is correct: the velocity does not change, so the acceleration is zero.'))

# a-MC6 中：km/h
vk, t = 108.0, 6.0
v = vk / 3.6; a = v / t; ok(a, 5.0)
Q.append(mc(A, 2,
    r'一部跑車由靜止開始沿直路加速，6.0 s 後速率達到 108 %s。跑車的平均加速度是' % KMH,
    r'A sports car accelerates from rest along a straight road. Its speed reaches 108 %s after 6.0 s. The average acceleration of the car is' % KMH,
    sf(a) + ' ' + MS2, [sf(vk / t) + ' ' + MS2, sf(a / 3.6) + ' ' + MS2, sf(v) + ' ' + MS2],
    r'$108\ \mathrm{km\,h^{-1}}=\dfrac{108}{3.6}=30%s$；$a=\dfrac{30-0}{6.0}=%s%s$。18：沒有把 km h$^{-1}$ 換成 m s$^{-1}$；1.4：多除了一次 3.6；30：忘記除以時間。' % (UMS, sf(a), UMS2),
    r'$108\ \mathrm{km\,h^{-1}}=\dfrac{108}{3.6}=30%s$; $a=\dfrac{30-0}{6.0}=%s%s$. 18: km h$^{-1}$ not converted to m s$^{-1}$; 1.4: divided by 3.6 twice; 30: forgot to divide by the time.' % (UMS, sf(a), UMS2)))

# a-MC7 中：撞牆反彈
u, v, t = 4.0, -3.0, 0.050
a = (v - u) / t; ok(a, -140)
Q.append(mc(A, 2,
    r'一個球以 4.0 %s 向右撞向牆壁，並以 3.0 %s 向左反彈，如圖所示。球與牆的接觸時間為 0.050 s。取向右為正，球在接觸期間的平均加速度是' % (MS, MS),
    r'A ball moving to the right at 4.0 %s hits a wall and rebounds to the left at 3.0 %s, as shown. The time of contact is 0.050 s. Taking rightwards as positive, the average acceleration of the ball during the contact is' % (MS, MS),
    '$%s$ %s' % (sf(a), MS2), ['$+%s$ %s' % (sf(-a), MS2), '$%s$ %s' % (sf(-(u + v) / t), MS2), '$+%s$ %s' % (sf((u + v) / t), MS2)],
    r'$u=+4.0%s$，$v=-3.0%s$；$a=\dfrac{v-u}{t}=\dfrac{-3.0-4.0}{0.050}=%s%s$（向左）。$\pm20$：把反彈速度當作 $+3.0%s$，忽略了方向改變；$+140$：符號錯。' % (UMS, UMS, sf(a), UMS2, UMS),
    r'$u=+4.0%s$, $v=-3.0%s$; $a=\dfrac{v-u}{t}=\dfrac{-3.0-4.0}{0.050}=%s%s$ (to the left). $\pm20$: rebound velocity taken as $+3.0%s$, ignoring the change of direction; $+140$: wrong sign.' % (UMS, UMS, sf(a), UMS2, UMS),
    **figs(wall, '4.0 ' + MS, '3.0 ' + MS)))

# a-MC8 中：負方向減速
u, v, t = -6.0, -2.0, 2.0
a = (v - u) / t; ok(a, 2.0)
Q.append(mc(A, 2,
    r'取向右為正。一部玩具車向左運動，其速度在 2.0 s 內由 $-6.0$ %s 均勻變為 $-2.0$ %s。玩具車的加速度是' % (MS, MS),
    r'Take rightwards as positive. A toy car moves to the left. Its velocity changes uniformly from $-6.0$ %s to $-2.0$ %s in 2.0 s. The acceleration of the toy car is' % (MS, MS),
    '$+%s$ %s' % (sf(a), MS2), ['$-%s$ %s' % (sf(a), MS2), '$-%s$ %s' % (sf((-v - u) / t), MS2), '$+%s$ %s' % (sf((-v - u) / t), MS2)],
    r'$a=\dfrac{v-u}{t}=\dfrac{(-2.0)-(-6.0)}{2.0}=+%s%s$。玩具車向左減速，加速度向右，所以取正值。$-2.0$：以為減速就一定是負數；$\pm4.0$：計算 $v-u$ 時符號出錯。' % (sf(a), UMS2),
    r'$a=\dfrac{v-u}{t}=\dfrac{(-2.0)-(-6.0)}{2.0}=+%s%s$. The car slows down while moving left, so its acceleration points to the right and is positive. $-2.0$: assuming that slowing down always means a negative value; $\pm4.0$: sign error in $v-u$.' % (sf(a), UMS2)))

# a-MC9 中：判斷符號
Q.append(mc(A, 2,
    r'取向右為正。一部電單車沿直路向左行駛，並正在加快。下列哪些敘述是正確的？\\(1) 電單車的速度取負值。\\(2) 電單車的加速度取負值。\\(3) 電單車的加速度方向向右。',
    r'Take rightwards as positive. A motorcycle travels to the left along a straight road and is speeding up. Which of the following statements are correct?\\(1) The velocity of the motorcycle is negative.\\(2) The acceleration of the motorcycle is negative.\\(3) The acceleration of the motorcycle points to the right.',
    st('12'), [st('1'), st('13'), st('23')],
    r'向左運動，速度為負，(1) 正確。加快時加速度與速度同方向，即向左，取負值，(2) 正確、(3) 錯誤。',
    r'Moving left, so the velocity is negative: (1) is correct. When speeding up, the acceleration is in the same direction as the velocity, i.e. to the left, so it is negative: (2) is correct and (3) is wrong.'))

# a-MC10 中：越過零點
u, a, t = 12.0, -3.0, 5.0
v = u + a * t; ok(v, -3.0)
Q.append(mc(A, 2,
    r'一個球以 12 %s 沿一條很長的光滑斜面向上滾，取沿斜面向上為正。球的加速度恆為 $-3.0$ %s（上升及回落時都一樣）。球開始滾上斜面後 5.0 s 的速度是' % (MS, MS2),
    r'A ball is rolled up a long smooth slope at 12 %s. Take up the slope as positive. The acceleration of the ball is always $-3.0$ %s (both on the way up and on the way down). The velocity of the ball 5.0 s after it starts rolling up is' % (MS, MS2),
    '$%s$ %s' % (sf(v), MS), ['$+%s$ %s' % (sf(u - a * t), MS), '$+%s$ %s' % (sf(-v), MS), '0'],
    r'$v=u+at=12+(-3.0)(5.0)=%s%s$，即球以 3.0 %s 沿斜面向下運動。$+27$：漏了負號；$+3.0$：忽略方向；0：以為球在最高點停下後不再動（其實 $t=4.0$ s 時才瞬時靜止）。' % (sf(v), UMS, MS),
    r'$v=u+at=12+(-3.0)(5.0)=%s%s$, i.e. the ball moves down the slope at 3.0 %s. $+27$: sign of $a$ missed; $+3.0$: direction ignored; 0: thinking the ball stays at the top (it is only momentarily at rest at $t=4.0$ s).' % (sf(v), UMS, MS)))

# a-MC11 中：數據表
ts = [0, 2, 4, 6]; vs = [3.0, 4.6, 6.2, 7.8]
a = (vs[-1] - vs[0]) / (ts[-1] - ts[0]); ok(a, 0.8)
rz = [('時間 $t$ / s', [str(x) for x in ts]), ('速率 $v$ / %s' % MS, ['%.1f' % x for x in vs])]
re_ = [('time $t$ / s', [str(x) for x in ts]), ('speed $v$ / %s' % MS, ['%.1f' % x for x in vs])]
Q.append(mc(A, 2,
    r'一名單車手沿直路行駛，下表記錄了他在不同時間的速率。單車手的加速度是',
    r'A cyclist rides along a straight road. The table shows his speed at different times. The acceleration of the cyclist is',
    sf(a) + ' ' + MS2, [sf(vs[1] - vs[0]) + ' ' + MS2, sf(vs[-1] / ts[-1]) + ' ' + MS2, sf((vs[1] - vs[0]) / 4) + ' ' + MS2],
    r'每 2 s 速率增加 1.6 %s，所以 $a=\dfrac{7.8-3.0}{6-0}=%s%s$。1.6：只算了每格的速度改變，沒有除以 2 s；1.3：以 $v\div t$ 計算，忽略了初速 3.0 %s；0.40：除錯了時間。' % (MS, sf(a), UMS2, MS),
    r'The speed increases by 1.6 %s every 2 s, so $a=\dfrac{7.8-3.0}{6-0}=%s%s$. 1.6: change of velocity per interval, not divided by 2 s; 1.3: $v\div t$, ignoring the initial speed 3.0 %s; 0.40: wrong time used.' % (MS, sf(a), UMS2, MS),
    **tfig(rz, re_, cw=1.2, hw=2.8)))

# a-MC12 易：勻速
Q.append(mc(A, 1,
    r'一部升降機以 2.0 %s 的恆定速度豎直向上運動了 8.0 s。在這段時間內，升降機的加速度是' % MS,
    r'A lift moves vertically upwards at a constant velocity of 2.0 %s for 8.0 s. During this time, the acceleration of the lift is' % MS,
    ('零', 'zero'), [('0.25 %s，向上' % MS2, '0.25 %s, upwards' % MS2), ('2.0 %s，向上' % MS2, '2.0 %s, upwards' % MS2), ('16 %s，向上' % MS2, '16 %s, upwards' % MS2)],
    r'速度沒有改變，$a=\dfrac{v-u}{t}=\dfrac{2.0-2.0}{8.0}=0$。0.25：把 $v\div t$ 當作加速度；2.0：把速度當作加速度；16：把速度乘以時間（其實是位移 16 m）。',
    r'The velocity does not change, so $a=\dfrac{v-u}{t}=\dfrac{2.0-2.0}{8.0}=0$. 0.25: $v\div t$ taken as acceleration; 2.0: velocity mistaken for acceleration; 16: velocity × time (which is the displacement 16 m).'))

# a-MC13 中：比例
aX = (20 - 0) / 8.0; aY = (30 - 10) / 10.0; ok(aX / aY, 1.25)
Q.append(mc(A, 2,
    r'汽車 X 在 8.0 s 內由靜止加速至 20 %s；汽車 Y 在 10 s 內由 10 %s 加速至 30 %s。兩車都沿直路作勻加速運動。X 的加速度與 Y 的加速度之比是' % (MS, MS, MS),
    r'Car X accelerates from rest to 20 %s in 8.0 s. Car Y accelerates from 10 %s to 30 %s in 10 s. Both move along straight roads with uniform acceleration. The ratio of the acceleration of X to that of Y is' % (MS, MS, MS),
    '5 : 4', ['4 : 5', '2 : 3', '1 : 1'],
    r'$a_X=\dfrac{20-0}{8.0}=2.5%s$，$a_Y=\dfrac{30-10}{10}=2.0%s$，比為 $2.5:2.0=5:4$。2 : 3：只比較末速度；1 : 1：只比較速度的改變（兩者都是 20 %s），忽略了時間不同。' % (UMS2, UMS2, MS),
    r'$a_X=\dfrac{20-0}{8.0}=2.5%s$, $a_Y=\dfrac{30-10}{10}=2.0%s$, ratio $2.5:2.0=5:4$. 2 : 3: only the final velocities compared; 1 : 1: only the changes in velocity (both 20 %s) compared, ignoring the different times.' % (UMS2, UMS2, MS)))

# a-MC14 難：速度反向
Q.append(mc(A, 3,
    r'一物體沿直線作勻加速運動，其速度在 4.0 s 內由 $+5.0$ %s 變為 $-5.0$ %s。下列哪些敘述是正確的？\\(1) 由於速率沒有改變，物體的平均加速度為零。\\(2) 物體加速度的量值為 2.5 %s。\\(3) 在這 4.0 s 內，物體曾經瞬時靜止。' % (MS, MS, MS2),
    r'An object moves along a straight line with uniform acceleration. Its velocity changes from $+5.0$ %s to $-5.0$ %s in 4.0 s. Which of the following statements are correct?\\(1) Since the speed is unchanged, the average acceleration of the object is zero.\\(2) The magnitude of the acceleration of the object is 2.5 %s.\\(3) The object is momentarily at rest at some instant during the 4.0 s.' % (MS, MS, MS2),
    st('23'), [st('2'), st('12'), st('123')],
    r'$a=\dfrac{-5.0-(+5.0)}{4.0}=-2.5%s$，量值 2.5 %s，(2) 正確；加速度看速度（向量）的改變，不是速率，(1) 錯誤。速度由正均勻變為負，中途（$t=2.0$ s）必定經過零，(3) 正確。' % (UMS2, MS2),
    r'$a=\dfrac{-5.0-(+5.0)}{4.0}=-2.5%s$, magnitude 2.5 %s, so (2) is correct. Acceleration depends on the change in velocity (a vector), not speed, so (1) is wrong. The velocity changes uniformly from positive to negative, so it must pass through zero (at $t=2.0$ s): (3) is correct.' % (UMS2, MS2)))

# a-MC15 難：km/h 求時間
a = 2.5; u = 36 / 3.6; v = 72 / 3.6
t = (v - u) / a; ok(t, 4.0)
Q.append(mc(A, 3,
    r'一部電單車沿直路以 2.5 %s 的勻加速度行駛。它的速率由 36 %s 增至 72 %s 需時多久？' % (MS2, KMH, KMH),
    r'A motorcycle travels along a straight road with a uniform acceleration of 2.5 %s. How long does it take for its speed to increase from 36 %s to 72 %s?' % (MS2, KMH, KMH),
    sf(t) + ' s', [sf(36 / a) + ' s', sf(v / a) + ' s', sf(t / 3.6) + ' s'],
    r'$u=\dfrac{36}{3.6}=10%s$，$v=\dfrac{72}{3.6}=20%s$；$t=\dfrac{v-u}{a}=\dfrac{20-10}{2.5}=%s$ s。14：沒有換算單位（$36\div2.5$）；8.0：只用了末速 $20\div2.5$；1.1：多除了一次 3.6。' % (UMS, UMS, sf(t)),
    r'$u=\dfrac{36}{3.6}=10%s$, $v=\dfrac{72}{3.6}=20%s$; $t=\dfrac{v-u}{a}=\dfrac{20-10}{2.5}=%s$ s. 14: units not converted ($36\div2.5$); 8.0: only the final speed used ($20\div2.5$); 1.1: divided by 3.6 once more.' % (UMS, UMS, sf(t))))

# a-MC16 中：意義
Q.append(mc(A, 2,
    r'一艘渡輪沿直線航行，取它的運動方向為正，它的加速度為 $-0.50$ %s。這表示' % MS2,
    r'A ferry sails along a straight line. Taking its direction of motion as positive, its acceleration is $-0.50$ %s. This means that' % MS2,
    ('渡輪的速率每秒減少 0.50 %s' % MS, 'the speed of the ferry decreases by 0.50 %s every second' % MS),
    [('渡輪每秒後退 0.50 m', 'the ferry moves backwards by 0.50 m every second'),
     ('渡輪的速率每秒減少 0.50 m', 'the speed of the ferry decreases by 0.50 m every second'),
     ('渡輪正以 0.50 %s 向後運動' % MS, 'the ferry is moving backwards at 0.50 %s' % MS)],
    r'加速度是每秒的速度改變；負號表示加速度與運動方向（正方向）相反，渡輪在減速，每秒速率減少 0.50 %s。加速度不是位移，也不是速度，而「每秒減少 0.50 m」的單位錯了。' % MS,
    r'Acceleration is the change of velocity per second; the negative sign means it is opposite to the motion, so the ferry slows down, its speed decreasing by 0.50 %s each second. Acceleration is neither a displacement nor a velocity, and "0.50 m every second" has the wrong unit.' % MS))

# a-MC17 難：越過零點描述
u, a, t = 3.0, -1.5, 3.0
v = u + a * t; ok(v, -1.5)
Q.append(mc(A, 3,
    r'取向右為正。一部手推車在水平軌道上以 3.0 %s 向右運動，其加速度恆為 $-1.5$ %s。3.0 s 後，手推車' % (MS, MS2),
    r'Take rightwards as positive. A trolley moves to the right at 3.0 %s on a horizontal track. Its acceleration is constant at $-1.5$ %s. After 3.0 s, the trolley' % (MS, MS2),
    ('以 1.5 %s 向左運動' % MS, 'moves to the left at 1.5 %s' % MS),
    [('以 1.5 %s 向右運動' % MS, 'moves to the right at 1.5 %s' % MS), ('處於靜止', 'is at rest'), ('以 7.5 %s 向左運動' % MS, 'moves to the left at 7.5 %s' % MS)],
    r'$v=u+at=3.0+(-1.5)(3.0)=%s%s$，負號表示向左，速率 1.5 %s。手推車在 $t=2.0$ s 時瞬時靜止，之後向左加速。「處於靜止」：以為停下後便不再動；7.5：代入時把 $a$ 的符號弄錯（$3.0+1.5\times3.0$），且方向判斷錯誤。' % (sf(v), UMS, MS),
    r'$v=u+at=3.0+(-1.5)(3.0)=%s%s$; the negative sign means leftwards, speed 1.5 %s. The trolley is momentarily at rest at $t=2.0$ s and then speeds up to the left. "At rest": assuming it stays at rest after stopping; 7.5: the sign of $a$ is mishandled ($3.0+1.5\times3.0$) and the direction misjudged.' % (sf(v), UMS, MS)))

# =====================================================================
# 加速度 SQ（10）
# =====================================================================
# a-SQ1 易：巴士數據表
ts = [0, 2, 4, 6, 8, 10]; vs = [0, 1.8, 3.6, 5.4, 5.4, 5.4]
a = 5.4 / 6; ok(a, 0.9)
v3 = a * 3.0
rz = [('時間 $t$ / s', [str(x) for x in ts]), ('速率 $v$ / %s' % MS, ['0'] + ['%.1f' % x for x in vs[1:]])]
re_ = [('time $t$ / s', [str(x) for x in ts]), ('speed $v$ / %s' % MS, ['0'] + ['%.1f' % x for x in vs[1:]])]
Q.append(sq(A, 1,
    r'一部巴士由巴士站開出，沿直路行駛。下表記錄了巴士在不同時間的速率。',
    r'A bus leaves a bus stop and travels along a straight road. The table shows the speed of the bus at different times.',
    [P(2, 3, r'求巴士在 $t=0$ 至 $t=6$ s 期間的加速度。', r'Find the acceleration of the bus from $t=0$ to $t=6$ s.',
       r'$a=\dfrac{v-u}{t}=\dfrac{5.4-0}{6}$ 1M；$=%s%s$ 1A' % (sf(a), UMS2),
       r'$a=\dfrac{v-u}{t}=\dfrac{5.4-0}{6}$ 1M; $=%s%s$ 1A' % (sf(a), UMS2), '1M+1A'),
     P(2, 2, r'寫出巴士在 $t=6$ s 至 $t=10$ s 期間的加速度，並解釋你的答案。', r'State the acceleration of the bus from $t=6$ s to $t=10$ s. Explain your answer.',
       r'加速度為零 1；因為速度保持 5.4 %s 不變（速度的改變為零）1' % MS,
       r'Zero 1; because the velocity stays at 5.4 %s (no change in velocity) 1' % MS, '1+1'),
     P(1, 2, r'估算巴士在 $t=3.0$ s 時的速率。', r'Estimate the speed of the bus at $t=3.0$ s.',
       r'$v=u+at=0+(%s)(3.0)=%s%s$ 1A' % (sf(a), sf(v3), UMS),
       r'$v=u+at=0+(%s)(3.0)=%s%s$ 1A' % (sf(a), sf(v3), UMS), '1A')],
    **tfig(rz, re_, cw=1.0, hw=2.8)))

# a-SQ2 易：雪橇減速
u, v, t = 12.0, 4.0, 2.0
a = (v - u) / t; ok(a, -4.0)
t2 = (0 - v) / a; ok(t2, 1.0)
Q.append(sq(A, 1,
    r'一部雪橇在平坦的雪地上沿直線滑行。它經過 P 點時的速率為 12 %s，2.0 s 後經過 Q 點時的速率為 4.0 %s。取雪橇的運動方向為正。' % (MS, MS),
    r'A sledge slides along a straight line on flat snow. Its speed is 12 %s when it passes point P, and 4.0 %s when it passes point Q 2.0 s later. Take the direction of motion of the sledge as positive.' % (MS, MS),
    [P(2, 3, r'求雪橇的加速度。', r'Find the acceleration of the sledge.',
       r'$a=\dfrac{4.0-12}{2.0}$ 1M；$=%s%s$ 1A' % (sf(a), UMS2),
       r'$a=\dfrac{4.0-12}{2.0}$ 1M; $=%s%s$ 1A' % (sf(a), UMS2), '1M+1A'),
     P(1, 2, r'一名學生說：「雪橇的加速度是 $+4.0$ %s，因為它的速率每秒改變 4.0 %s。」指出他的錯誤。' % (MS2, MS),
       r'A student says, "The acceleration of the sledge is $+4.0$ %s because its speed changes by 4.0 %s every second." Point out his mistake.' % (MS2, MS),
       r'雪橇在減速，加速度與運動方向（正方向）相反，應取負值 $-4.0$ %s 1' % MS2,
       r'The sledge is slowing down, so its acceleration is opposite to the (positive) direction of motion and should be negative, $-4.0$ %s 1' % MS2, '1'),
     P(2, 2, r'若雪橇在 Q 點之後保持相同的加速度，求它由 Q 點再滑行多久才停下。', r'If the sledge keeps the same acceleration after Q, find how much longer it slides before it stops.',
       r'$t=\dfrac{v-u}{a}=\dfrac{0-4.0}{-4.0}$ 1M；$=%s$ s 1A' % sf(t2),
       r'$t=\dfrac{v-u}{a}=\dfrac{0-4.0}{-4.0}$ 1M; $=%s$ s 1A' % sf(t2), '1M+1A')],
    **figs(road, 9.0, 'sled', objs=[1.2], pts=[('P', 1.2), ('Q', 7.0)], vels=[(1.2, '12 ' + MS, 1)], dims=[], top=2.4)))

# a-SQ3 中：網球撞牆
u, v, t = 15.0, -12.0, 0.020
dv = v - u; a = dv / t; ok(a, -1350)
Q.append(sq(A, 2,
    r'一個網球以 15 %s 向右水平撞向牆壁，接觸 0.020 s 後以 12 %s 向左反彈，如圖所示。取向右為正。' % (MS, MS),
    r'A tennis ball moving horizontally to the right at 15 %s hits a wall. After 0.020 s of contact, it rebounds to the left at 12 %s, as shown. Take rightwards as positive.' % (MS, MS),
    [P(2, 2, r'求網球的速度改變。', r'Find the change in velocity of the tennis ball.',
       r'$\Delta v=v-u=(-12)-(+15)$ 1M；$=-27%s$（即向左 27 %s）1A' % (UMS, MS),
       r'$\Delta v=v-u=(-12)-(+15)$ 1M; $=-27%s$ (i.e. 27 %s to the left) 1A' % (UMS, MS), '1M+1A'),
     P(2, 2, r'求網球在接觸期間的平均加速度。', r'Find the average acceleration of the tennis ball during the contact.',
       r'$a=\dfrac{\Delta v}{t}=\dfrac{-27}{0.020}$ 1M；$=-1350%s$（向左）1A' % UMS2,
       r'$a=\dfrac{\Delta v}{t}=\dfrac{-27}{0.020}$ 1M; $=-1350%s$ (to the left) 1A' % UMS2, '1M+1A'),
     P(2, 3, r'另一名學生把速度改變計算為 $12-15=-3$ %s。解釋他為何錯，並說明這會令他所得加速度的量值偏大還是偏小。' % MS,
       r'Another student calculates the change in velocity as $12-15=-3$ %s. Explain why he is wrong, and state whether this makes the magnitude of his acceleration too large or too small.' % MS,
       r'他忽略了速度是向量：反彈後的速度方向相反，應取 $-12$ %s 1；所以他得出的加速度量值偏小 1' % MS,
       r'He ignored that velocity is a vector: after rebounding the velocity is in the opposite direction and should be $-12$ %s 1; so his magnitude of acceleration is too small 1' % MS, '1+1')],
    **figs(wall, '15 ' + MS, '12 ' + MS)))

# a-SQ4 易：km/h 比較
v1 = 90 / 3.6; a1 = v1 / 7.5; v2 = 100 / 3.6; a2 = v2 / 4.0
ok(v1, 25.0)
Q.append(sq(A, 1,
    r'一部家庭房車由靜止開始沿直路加速，7.5 s 後速率達到 90 %s。' % KMH,
    r'A family car accelerates from rest along a straight road and reaches 90 %s after 7.5 s.' % KMH,
    [P(1, 1, r'把 90 %s 換算為 %s。' % (KMH, MS), r'Convert 90 %s to %s.' % (KMH, MS),
       r'$\dfrac{90\times1000}{3600}=%s%s$ 1A' % (sf(v1), UMS), r'$\dfrac{90\times1000}{3600}=%s%s$ 1A' % (sf(v1), UMS), '1A'),
     P(2, 2, r'求房車的平均加速度。', r'Find the average acceleration of the car.',
       r'$a=\dfrac{25-0}{7.5}$ 1M；$=%s%s$ 1A' % (sf(a1), UMS2), r'$a=\dfrac{25-0}{7.5}$ 1M; $=%s%s$ 1A' % (sf(a1), UMS2), '1M+1A'),
     P(2, 3, r'一部電動跑車可於 4.0 s 內由靜止加速至 100 %s。通過計算，判斷哪一部車的平均加速度較大。' % KMH,
       r'An electric sports car can accelerate from rest to 100 %s in 4.0 s. By calculation, determine which car has the greater average acceleration.' % KMH,
       r'$a=\dfrac{100/3.6}{4.0}=%s%s$ 1M；跑車的平均加速度較大 1A' % (sf(a2), UMS2),
       r'$a=\dfrac{100/3.6}{4.0}=%s%s$ 1M; the sports car has the greater average acceleration 1A' % (sf(a2), UMS2), '1M+1A')]))

# a-SQ5 中：升降機三段
st1 = 2.4 / 2.0; st3 = (0 - 2.4) / 3.0; ok(st1, 1.2); ok(st3, -0.8)
rz = [('階段', ['I', 'II', 'III']), ('所需時間 / s', ['2.0', '5.0', '3.0']), ('開始時的速度 / %s' % MS, ['0', '2.4', '2.4']), ('結束時的速度 / %s' % MS, ['2.4', '2.4', '0'])]
re_ = [('stage', ['I', 'II', 'III']), ('time taken / s', ['2.0', '5.0', '3.0']), ('initial velocity / %s' % MS, ['0', '2.4', '2.4']), ('final velocity / %s' % MS, ['2.4', '2.4', '0'])]
Q.append(sq(A, 2,
    r'一部升降機由地面開始豎直向上運動，其運動分為三個階段，每個階段都作勻加速運動（見下表）。取向上為正。',
    r'A lift starts from the ground floor and moves vertically upwards. Its motion has three stages, each with uniform acceleration (see the table). Take upwards as positive.',
    [P(3, 4, r'求升降機在階段 I、II 和 III 的加速度。', r'Find the acceleration of the lift in stages I, II and III.',
       r'I：$a=\dfrac{2.4-0}{2.0}=%s%s$ 1A；II：$a=0$ 1A；III：$a=\dfrac{0-2.4}{3.0}=%s%s$ 1A' % (sf(st1), UMS2, sf(st3), UMS2),
       r'I: $a=\dfrac{2.4-0}{2.0}=%s%s$ 1A; II: $a=0$ 1A; III: $a=\dfrac{0-2.4}{3.0}=%s%s$ 1A' % (sf(st1), UMS2, sf(st3), UMS2), '1A+1A+1A'),
     P(1, 2, r'在階段 III，升降機仍向上運動，但加速度取負值。解釋這個負號的意思。', r'In stage III, the lift is still moving upwards but its acceleration is negative. Explain the meaning of this negative sign.',
       r'加速度方向向下，與運動方向相反，表示升降機正在減速 1', r'The acceleration points downwards, opposite to the motion, so the lift is slowing down 1', '1'),
     P(1, 2, r'在哪一個階段中，升降機速度的改變量值最大？', r'In which stage is the magnitude of the change in velocity of the lift the largest?',
       r'階段 I 和 III 的速度改變量值相同（都是 2.4 %s），階段 II 為零 1' % MS,
       r'Stages I and III have the same magnitude of change in velocity (2.4 %s each); stage II has zero 1' % MS, '1')],
    **tfig(rz, re_, cw=1.1, hw=4.0)))

# a-SQ6 中：向左加快
u, v, t = -0.50, -1.3, 4.0
a = (v - u) / t; ok(a, -0.2)
Q.append(sq(A, 2,
    r'取向右為正。一部玩具車在水平直軌道上向左運動。它以 0.50 %s 的速率經過 X 點，4.0 s 後以 1.3 %s 的速率經過 Y 點，如圖所示。假設玩具車作勻加速運動。' % (MS, MS),
    r'Take rightwards as positive. A toy car moves to the left on a straight horizontal track. It passes point X at a speed of 0.50 %s and passes point Y 4.0 s later at a speed of 1.3 %s, as shown. Assume the toy car moves with uniform acceleration.' % (MS, MS),
    [P(1, 1, r'寫出玩具車在 X 點及 Y 點的速度（包括正負號）。', r'Write down the velocities of the toy car at X and at Y (with signs).',
       r'$u=-0.50%s$，$v=-1.3%s$ 1A' % (UMS, UMS), r'$u=-0.50%s$, $v=-1.3%s$ 1A' % (UMS, UMS), '1A'),
     P(2, 2, r'求玩具車的加速度。', r'Find the acceleration of the toy car.',
       r'$a=\dfrac{(-1.3)-(-0.50)}{4.0}$ 1M；$=%s%s$ 1A' % (sf(a), UMS2), r'$a=\dfrac{(-1.3)-(-0.50)}{4.0}$ 1M; $=%s%s$ 1A' % (sf(a), UMS2), '1M+1A'),
     P(1, 2, r'有人認為「加速度取負值，玩具車就一定在減速」。根據 (b) 的結果解釋這說法是否正確。', r'Someone claims, "If the acceleration is negative, the toy car must be slowing down." With reference to (b), explain whether this claim is correct.',
       r'不正確：加速度與速度同為負（同方向），所以玩具車正在加快 1', r'Incorrect: the acceleration and velocity are both negative (same direction), so the car is speeding up 1', '1')],
    **figs(road, 9.0, 'cart', objs=[7.0], pts=[('Y', 1.6), ('X', 7.0)], vels=[(7.0, '0.50 ' + MS, -1)], top=2.4)))

# a-SQ7 中：單車手加速再煞車
u, a1, t1 = 3.0, 0.80, 5.0
v1 = u + a1 * t1; ok(v1, 7.0)
a2 = -2.0; t2 = (0 - v1) / a2; ok(t2, 3.5)
Q.append(sq(A, 2,
    r'一名單車手以 3.0 %s 沿直路行駛，然後以 0.80 %s 的勻加速度加速 5.0 s。取單車手的運動方向為正。' % (MS, MS2),
    r'A cyclist rides along a straight road at 3.0 %s and then accelerates uniformly at 0.80 %s for 5.0 s. Take the direction of motion of the cyclist as positive.' % (MS, MS2),
    [P(2, 2, r'求單車手在這 5.0 s 末的速率。', r'Find the speed of the cyclist at the end of the 5.0 s.',
       r'$v=u+at=3.0+0.80\times5.0$ 1M；$=%s%s$ 1A' % (sf(v1), UMS), r'$v=u+at=3.0+0.80\times5.0$ 1M; $=%s%s$ 1A' % (sf(v1), UMS), '1M+1A'),
     P(2, 2, r'單車手隨即煞車，加速度為 $-2.0$ %s。求單車停下所需的時間。' % MS2, r'The cyclist then brakes and the acceleration is $-2.0$ %s. Find the time needed for the bicycle to stop.' % MS2,
       r'$t=\dfrac{0-7.0}{-2.0}$ 1M；$=%s$ s 1A' % sf(t2), r'$t=\dfrac{0-7.0}{-2.0}$ 1M; $=%s$ s 1A' % sf(t2), '1M+1A'),
     P(1, 1, r'寫出單車手在剛開始煞車時的速度及加速度的方向。', r'State the directions of the velocity and the acceleration of the cyclist just after braking starts.',
       r'速度向前（正方向），加速度向後（負方向）1', r'Velocity forwards (positive), acceleration backwards (negative) 1', '1')]))

# a-SQ8 中：發球
v, t = 50.0, 4.0e-3
a = v / t; ok(a, 12500)
n = a / 9.81
Q.append(sq(A, 2,
    r'一名網球員發球時，球拍在 4.0 ms 內把靜止的網球加速至 50 %s。' % MS,
    r'When a tennis player serves, the racket accelerates a tennis ball from rest to 50 %s in 4.0 ms.' % MS,
    [P(2, 2, r'求網球在這段時間內的平均加速度。', r'Find the average acceleration of the ball during this time.',
       r'$a=\dfrac{50-0}{4.0\times10^{-3}}$ 1M；$=1.25\times10^{4}%s$ 1A' % UMS2,
       r'$a=\dfrac{50-0}{4.0\times10^{-3}}$ 1M; $=1.25\times10^{4}%s$ 1A' % UMS2, '1M+1A'),
     P(1, 1, r'這個加速度是自由落體加速度 $g$（$=9.81$ %s）的多少倍？' % MS2, r'How many times the acceleration due to gravity $g$ ($=9.81$ %s) is this acceleration?' % MS2,
       r'$\dfrac{1.25\times10^{4}}{9.81}\approx%s$ 倍 1A' % sf(n, 3), r'$\dfrac{1.25\times10^{4}}{9.81}\approx%s$ times 1A' % sf(n, 3), '1A'),
     P(1, 2, r'一名學生代入 $t=4.0$ 而不是 $4.0\times10^{-3}$ s。他所得的加速度是多少？指出這個錯誤的影響。', r'A student substitutes $t=4.0$ instead of $4.0\times10^{-3}$ s. What acceleration does he get? State the effect of this mistake.',
       r'他得 12.5 %s，比正確值小 1000 倍 1' % MS2, r'He gets 12.5 %s, which is 1000 times smaller than the correct value 1' % MS2, '1')]))

# a-SQ9 難：越過零點的數據表
ts = [0, 0.5, 1.0, 1.5, 2.0, 2.5]; vs = [3.0, 2.0, 1.0, 0.0, -1.0, -2.0]
a = (vs[-1] - vs[0]) / 2.5; ok(a, -2.0)
v4 = vs[0] + a * 4.0; ok(v4, -5.0)
vtx = ['$+3.0$', '$+2.0$', '$+1.0$', '0', '$-1.0$', '$-2.0$']
rz = [('時間 $t$ / s', ['0', '0.5', '1.0', '1.5', '2.0', '2.5']), ('速度 $v$ / %s' % MS, vtx)]
re_ = [('time $t$ / s', ['0', '0.5', '1.0', '1.5', '2.0', '2.5']), ('velocity $v$ / %s' % MS, vtx)]
Q.append(sq(A, 3,
    r'一部手推車被推上一條很長的斜面後放手。取沿斜面向上為正，下表記錄了手推車放手後的速度。',
    r'A trolley is pushed up a long slope and then released. Taking up the slope as positive, the table records the velocity of the trolley after release.',
    [P(2, 3, r'證明手推車作勻加速運動，並求它的加速度。', r'Show that the trolley moves with uniform acceleration, and find its acceleration.',
       r'每 0.5 s 速度都減少 1.0 %s，速度改變率不變 1；$a=\dfrac{-2.0-3.0}{2.5}=%s%s$ 1A' % (MS, sf(a), UMS2),
       r'The velocity decreases by 1.0 %s every 0.5 s, so the rate of change of velocity is constant 1; $a=\dfrac{-2.0-3.0}{2.5}=%s%s$ 1A' % (MS, sf(a), UMS2), '1+1A'),
     P(1, 2, r'描述手推車在 $t=1.5$ s 時的運動。', r'Describe the motion of the trolley at $t=1.5$ s.',
       r'手推車到達最高點，瞬時靜止，然後開始沿斜面向下運動 1', r'The trolley reaches its highest point, is momentarily at rest, and then starts moving down the slope 1', '1'),
     P(2, 3, r'由 $t=1.5$ s 至 $t=2.5$ s，手推車的速率增加，但加速度仍是 $%s$ %s。解釋為何會這樣。' % (sf(a), MS2),
       r'From $t=1.5$ s to $t=2.5$ s, the speed of the trolley increases, yet its acceleration is still $%s$ %s. Explain why.' % (sf(a), MS2),
       r'這段時間速度取負值（沿斜面向下）1；加速度也是負值，與速度同方向，所以手推車加快 1',
       r'During this time the velocity is negative (down the slope) 1; the acceleration is also negative, in the same direction as the velocity, so the trolley speeds up 1', '1+1'),
     P(1, 1, r'假設斜面足夠長，預測手推車在 $t=4.0$ s 時的速度。', r'Assuming the slope is long enough, predict the velocity of the trolley at $t=4.0$ s.',
       r'$v=3.0+(-2.0)(4.0)=%s%s$（沿斜面向下 5.0 %s）1A' % (sf(v4), UMS, MS), r'$v=3.0+(-2.0)(4.0)=%s%s$ (5.0 %s down the slope) 1A' % (sf(v4), UMS, MS), '1A')],
    **tfig(rz, re_, cw=1.05, hw=2.9)))

# a-SQ10 難：兩名跑手
aA = 8.0 / 2.5; aB = (8.0 - 2.0) / 2.0; ok(aA, 3.2); ok(aB, 3.0)
tB = (8.0 - 2.0) / aA
Q.append(sq(A, 3,
    r'在接力賽中，跑手 A 由靜止起跑，2.5 s 後速率達到 8.0 %s；跑手 B 在接棒區以 2.0 %s 的速率開始加速，2.0 s 後速率達到 8.0 %s。兩人都沿直線作勻加速運動。' % (MS, MS, MS),
    r'In a relay race, runner A starts from rest and reaches 8.0 %s after 2.5 s. Runner B starts accelerating in the changeover zone at 2.0 %s and reaches 8.0 %s after 2.0 s. Both move along straight lines with uniform acceleration.' % (MS, MS, MS),
    [P(2, 3, r'求 A 和 B 的加速度。', r'Find the accelerations of A and B.',
       r'$a_A=\dfrac{8.0-0}{2.5}=%s%s$ 1A；$a_B=\dfrac{8.0-2.0}{2.0}=%s%s$ 1A' % (sf(aA), UMS2, sf(aB), UMS2),
       r'$a_A=\dfrac{8.0-0}{2.5}=%s%s$ 1A; $a_B=\dfrac{8.0-2.0}{2.0}=%s%s$ 1A' % (sf(aA), UMS2, sf(aB), UMS2), '1A+1A'),
     P(2, 3, r'一名學生說：「B 較快達到 8.0 %s，所以 B 的加速度較大。」評論這個說法。' % MS,
       r'A student says, "B reaches 8.0 %s sooner, so B has the greater acceleration." Comment on this statement.' % MS,
       r'說法錯誤 1；B 的初速不是零，速度改變只有 6.0 %s，計算得 A 的加速度（%s %s）較大 1' % (MS, sf(aA), MS2),
       r'The statement is wrong 1; B does not start from rest, its change in velocity is only 6.0 %s, and A has the greater acceleration (%s %s) 1' % (MS, sf(aA), MS2), '1+1'),
     P(2, 2, r'若 B 的加速度與 A 的相同，B 由 2.0 %s 加速至 8.0 %s 需時多久？' % (MS, MS), r'If B had the same acceleration as A, how long would B take to accelerate from 2.0 %s to 8.0 %s?' % (MS, MS),
       r'$t=\dfrac{8.0-2.0}{3.2}$ 1M；$=%s$ s 1A' % sf(tB, 3), r'$t=\dfrac{8.0-2.0}{3.2}$ 1M; $=%s$ s 1A' % sf(tB, 3), '1M+1A')]))

# =====================================================================
# 加速度 S（7）
# =====================================================================
a = (17 - 5.0) / 6.0; ok(a, 2.0)
Q.append(s(A, 1, 2, 3,
    r'一艘氣墊船沿直線航行，其速率在 6.0 s 內由 5.0 %s 均勻增至 17 %s。求氣墊船的加速度。' % (MS, MS),
    r'A hovercraft travels along a straight line. Its speed increases uniformly from 5.0 %s to 17 %s in 6.0 s. Find the acceleration of the hovercraft.' % (MS, MS),
    r'$a=\dfrac{v-u}{t}=\dfrac{17-5.0}{6.0}$ 1M；$=%s%s$ 1A' % (sf(a), UMS2),
    r'$a=\dfrac{v-u}{t}=\dfrac{17-5.0}{6.0}$ 1M; $=%s%s$ 1A' % (sf(a), UMS2)))

t = 6.0 / 1.2; ok(t, 5.0)
Q.append(s(A, 1, 2, 3,
    r'一部電動滑板由靜止開始以 1.2 %s 的勻加速度沿直線行駛。求它的速率達到 6.0 %s 所需的時間。' % (MS2, MS),
    r'An electric skateboard starts from rest and moves along a straight line with a uniform acceleration of 1.2 %s. Find the time it takes to reach a speed of 6.0 %s.' % (MS2, MS),
    r'$t=\dfrac{v-u}{a}=\dfrac{6.0-0}{1.2}$ 1M；$=%s$ s 1A' % sf(t),
    r'$t=\dfrac{v-u}{a}=\dfrac{6.0-0}{1.2}$ 1M; $=%s$ s 1A' % sf(t)))

v = 8.0 + (-0.40) * 12; ok(v, 3.2)
Q.append(s(A, 2, 2, 3,
    r'一艘貨船以 8.0 %s 沿直線航行，然後關掉引擎。取運動方向為正，貨船的加速度為 $-0.40$ %s。求 12 s 後貨船的速率。' % (MS, MS2),
    r'A cargo ship sails along a straight line at 8.0 %s and then its engine is turned off. Taking the direction of motion as positive, the acceleration of the ship is $-0.40$ %s. Find the speed of the ship 12 s later.' % (MS, MS2),
    r'$v=u+at=8.0+(-0.40)(12)$ 1M；$=%s%s$ 1A' % (sf(v), UMS),
    r'$v=u+at=8.0+(-0.40)(12)$ 1M; $=%s%s$ 1A' % (sf(v), UMS)))

u = 54 / 3.6; a = (0 - u) / 3.0; ok(a, -5.0)
Q.append(s(A, 2, 3, 3,
    r'一部汽車以 54 %s 沿直路行駛，司機煞車後汽車在 3.0 s 內均勻減速至停下。取汽車的運動方向為正，求汽車的加速度。' % KMH,
    r'A car travels along a straight road at 54 %s. After the driver brakes, the car slows down uniformly and stops in 3.0 s. Taking the direction of motion as positive, find the acceleration of the car.' % KMH,
    r'$u=\dfrac{54}{3.6}=15%s$ 1M；$a=\dfrac{0-15}{3.0}$ 1M；$=%s%s$ 1A' % (UMS, sf(a), UMS2),
    r'$u=\dfrac{54}{3.6}=15%s$ 1M; $a=\dfrac{0-15}{3.0}$ 1M; $=%s%s$ 1A' % (UMS, sf(a), UMS2)))

u, v, t = -6.0, 4.5, 0.030
a = (v - u) / t; ok(a, 350)
Q.append(s(A, 2, 3, 4,
    r'一個籃球以 6.0 %s 豎直向下撞擊地面，然後以 4.5 %s 豎直向上反彈。球與地面的接觸時間為 0.030 s。取向上為正，求球在接觸期間的平均加速度。' % (MS, MS),
    r'A basketball hits the floor vertically downwards at 6.0 %s and rebounds vertically upwards at 4.5 %s. The time of contact with the floor is 0.030 s. Taking upwards as positive, find the average acceleration of the ball during the contact.' % (MS, MS),
    r'$u=-6.0%s$，$v=+4.5%s$ 1M；$a=\dfrac{4.5-(-6.0)}{0.030}$ 1M；$=+%s%s$（向上）1A' % (UMS, UMS, sf(a, 3), UMS2),
    r'$u=-6.0%s$, $v=+4.5%s$ 1M; $a=\dfrac{4.5-(-6.0)}{0.030}$ 1M; $=+%s%s$ (upwards) 1A' % (UMS, UMS, sf(a, 3), UMS2)))

u = 3.0 - (-2.5) * 4.0; ok(u, 13.0)
Q.append(s(A, 2, 2, 3,
    r'一部小巴沿直路行駛並煞車。取運動方向為正，小巴的加速度為 $-2.5$ %s。煞車 4.0 s 後，小巴的速度為 $+3.0$ %s。求小巴開始煞車時的速度。' % (MS2, MS),
    r'A minibus travels along a straight road and brakes. Taking the direction of motion as positive, its acceleration is $-2.5$ %s. 4.0 s after braking starts, its velocity is $+3.0$ %s. Find the velocity of the minibus when braking starts.' % (MS2, MS),
    r'$v=u+at\Rightarrow 3.0=u+(-2.5)(4.0)$ 1M；$u=%s%s$ 1A' % (sf(u), UMS),
    r'$v=u+at\Rightarrow 3.0=u+(-2.5)(4.0)$ 1M; $u=%s%s$ 1A' % (sf(u), UMS)))

t0 = (0 - (-4.0)) / 1.6; t1 = (4.0 - (-4.0)) / 1.6; ok(t0, 2.5); ok(t1, 5.0)
Q.append(s(A, 3, 3, 4,
    r'取向右為正。一個粒子在 $t=0$ 時的速度為 $-4.0$ %s，其加速度恆為 $+1.6$ %s。求 (i) 粒子瞬時靜止的時刻；(ii) 粒子的速度變為 $+4.0$ %s 的時刻。' % (MS, MS2, MS),
    r'Take rightwards as positive. A particle has a velocity of $-4.0$ %s at $t=0$ and a constant acceleration of $+1.6$ %s. Find (i) the time when the particle is momentarily at rest; (ii) the time when its velocity becomes $+4.0$ %s.' % (MS, MS2, MS),
    r'(i) $0=-4.0+1.6t$ 1M；$t=%s$ s 1A　(ii) $4.0=-4.0+1.6t$，$t=%s$ s 1A' % (sf(t0), sf(t1)),
    r'(i) $0=-4.0+1.6t$ 1M; $t=%s$ s 1A　(ii) $4.0=-4.0+1.6t$, $t=%s$ s 1A' % (sf(t0), sf(t1))))

# =====================================================================
# 勻加速運動方程 MC（33）
# =====================================================================
# u1 易
a, t = 1.5, 8.0
s_ = 0.5 * a * t * t; ok(s_, 48)
Q.append(mc(U, 1,
    r'一列輕鐵列車由靜止開始，以 1.5 %s 的勻加速度沿直路軌行駛 8.0 s。列車在這段時間內移動的距離是' % MS2,
    r'A light rail train starts from rest and travels along a straight track with a uniform acceleration of 1.5 %s for 8.0 s. The distance travelled by the train during this time is' % MS2,
    sf(s_) + ' m', [sf(a * t) + ' m', sf(a * t * t) + ' m', sf(0.5 * a * t) + ' m'],
    r'$s=ut+\frac12at^2=0+\frac12(1.5)(8.0)^2=%s$ m。12：算了末速度 $at$；96：漏了 $\frac12$；6.0：忘記把 $t$ 平方。' % sf(s_),
    r'$s=ut+\frac12at^2=0+\frac12(1.5)(8.0)^2=%s$ m. 12: the final velocity $at$ was found; 96: $\frac12$ missed; 6.0: $t$ not squared.' % sf(s_)))

# u2 易：選公式
Q.append(mc(U, 1,
    r'一物體沿直線作勻加速運動。已知它的位移 $s$、所需時間 $t$ 及末速度 $v$，但不知道加速度 $a$。要一步求出初速度 $u$，應選用以下哪條方程？',
    r'An object moves along a straight line with uniform acceleration. Its displacement $s$, the time taken $t$ and the final velocity $v$ are known, but the acceleration $a$ is not. Which equation should be used to find the initial velocity $u$ in one step?',
    r'$s=\frac12(u+v)t$', [r'$v=u+at$', r'$s=ut+\frac12at^2$', r'$v^2=u^2+2as$'],
    r'只有 $s=\frac12(u+v)t$ 不含 $a$，代入 $s$、$t$、$v$ 即可求 $u$。其餘三條方程都含有未知的 $a$，一條方程有兩個未知數，不能一步求解。',
    r'Only $s=\frac12(u+v)t$ does not contain $a$; substituting $s$, $t$ and $v$ gives $u$ directly. The other three equations all contain the unknown $a$, so each has two unknowns.'))

# u3 易
u, a, t = 2.0, 0.50, 6.0
v = u + a * t; ok(v, 5.0)
Q.append(mc(U, 1,
    r'一艘帆船以 2.0 %s 沿直線航行，然後以 0.50 %s 的勻加速度加速 6.0 s。帆船在這 6.0 s 末的速率是' % (MS, MS2),
    r'A sailing boat sails along a straight line at 2.0 %s and then accelerates uniformly at 0.50 %s for 6.0 s. The speed of the boat at the end of the 6.0 s is' % (MS, MS2),
    sf(v) + ' ' + MS, [sf(a * t) + ' ' + MS, sf(u + 0.5 * a * t * t) + ' ' + MS, sf(u * t) + ' ' + MS],
    r'$v=u+at=2.0+(0.50)(6.0)=%s%s$。3.0：漏了初速；11：誤用了 $u+\frac12at^2$；12：把 $u\times t$ 當作速度。' % (sf(v), UMS),
    r'$v=u+at=2.0+(0.50)(6.0)=%s%s$. 3.0: initial velocity missed; 11: $u+\frac12at^2$ wrongly used; 12: $u\times t$ taken as velocity.' % (sf(v), UMS)))

# u4 易
u, v, t = 4.0, 12.0, 10.0
s_ = 0.5 * (u + v) * t; ok(s_, 80)
Q.append(mc(U, 1,
    r'一部電車沿直路軌行駛，其速率在 10 s 內由 4.0 %s 均勻增至 12 %s。電車在這 10 s 內移動的距離是' % (MS, MS),
    r'A tram travels along a straight track. Its speed increases uniformly from 4.0 %s to 12 %s in 10 s. The distance travelled by the tram in the 10 s is' % (MS, MS),
    sf(s_) + ' m', [sf(v * t, 3) + ' m', sf(u * t) + ' m', sf((u + v) * t, 3) + ' m'],
    r'$s=\frac12(u+v)t=\frac12(4.0+12)(10)=%s$ m。120：只用了末速；40：只用了初速；160：漏了 $\frac12$。' % sf(s_),
    r'$s=\frac12(u+v)t=\frac12(4.0+12)(10)=%s$ m. 120: final speed only; 40: initial speed only; 160: $\frac12$ missed.' % sf(s_)))

# u5 易：划艇停下
u, s_ = 3.0, 15.0
a = -u * u / (2 * s_); ok(a, -0.3)
Q.append(mc(U, 1,
    r'一艘划艇以 3.0 %s 沿直線前進。划艇手停止划槳後，划艇以勻減速度前進了 15 m 才停下，如圖所示。取運動方向為正，划艇的加速度是' % MS,
    r'A rowing boat moves along a straight line at 3.0 %s. After the rower stops rowing, the boat travels 15 m with uniform deceleration before it stops, as shown. Taking the direction of motion as positive, the acceleration of the boat is' % MS,
    '$%s$ %s' % (sf(a), MS2), ['$+%s$ %s' % (sf(-a), MS2), '$%s$ %s' % (sf(-u / s_), MS2), '$%s$ %s' % (sf(2 * a), MS2)],
    r'$v^2=u^2+2as\Rightarrow 0=3.0^2+2a(15)$，$a=%s%s$。$+0.30$：漏了負號；$-0.20$：以 $u\div s$ 計算；$-0.60$：漏了 2。' % (sf(a), UMS2),
    r'$v^2=u^2+2as\Rightarrow 0=3.0^2+2a(15)$, $a=%s%s$. $+0.30$: sign missed; $-0.20$: $u\div s$ used; $-0.60$: the factor 2 missed.' % (sf(a), UMS2),
    **figs(road, 9.0, 'boat', objs=[1.2], pts=[('', 7.6)], vels=[(1.2, '3.0 ' + MS, 1)], dims=[(1.2, 7.6, '15 m')], gk='water', top=2.4)))

# u6 易
a, v = 3.0, 15.0
s_ = v * v / (2 * a); ok(s_, 37.5)
Q.append(mc(U, 1,
    r'一名滑雪者由靜止開始，沿直線斜坡以 3.0 %s 的勻加速度滑下。滑雪者的速率達到 15 %s 時，已滑行了多遠？' % (MS2, MS),
    r'A skier starts from rest and slides down a straight slope with a uniform acceleration of 3.0 %s. How far has the skier travelled when the speed reaches 15 %s?' % (MS2, MS),
    sf(s_, 3) + ' m', [sf(v * v / a) + ' m', sf(v / a) + ' m', sf(v / (2 * a)) + ' m'],
    r'$v^2=u^2+2as\Rightarrow 15^2=0+2(3.0)s$，$s=%s$ m。75：漏了 2；5.0：算了所需時間 $v/a$；2.5：計算錯誤 $v/(2a)$。' % sf(s_, 3),
    r'$v^2=u^2+2as\Rightarrow 15^2=0+2(3.0)s$, $s=%s$ m. 75: factor 2 missed; 5.0: the time $v/a$ was found; 2.5: wrong expression $v/(2a)$.' % sf(s_, 3)))

# u7 易
s_, t = 3.2, 1.6
a = 2 * s_ / t ** 2; ok(a, 2.5)
Q.append(mc(U, 1,
    r'一個球從斜面頂部由靜止釋放，以勻加速度沿斜面滾下，1.6 s 後滾了 3.2 m。球的加速度是',
    r'A ball is released from rest at the top of a slope and rolls down with uniform acceleration. It rolls 3.2 m in 1.6 s. The acceleration of the ball is',
    sf(a) + ' ' + MS2, [sf(s_ / t ** 2, 3) + ' ' + MS2, sf(s_ / t) + ' ' + MS2, sf(2 * s_ / t) + ' ' + MS2],
    r'$s=\frac12at^2\Rightarrow 3.2=\frac12a(1.6)^2$，$a=%s%s$。1.25：漏了 $\frac12$；2.0：以 $s/t$ 計算（這是平均速度）；4.0：以 $2s/t$ 計算（這是末速度）。' % (sf(a), UMS2),
    r'$s=\frac12at^2\Rightarrow 3.2=\frac12a(1.6)^2$, $a=%s%s$. 1.25: $\frac12$ missed; 2.0: $s/t$ (the average velocity); 4.0: $2s/t$ (the final velocity).' % (sf(a), UMS2)))

# u8 易：條件
Q.append(mc(U, 1,
    r'要使用方程 $v=u+at$、$s=ut+\frac12at^2$ 等描述物體的運動，物體必須符合下列哪些條件？\\(1) 加速度保持不變\\(2) 沿直線運動\\(3) 由靜止開始運動',
    r'For the equations $v=u+at$, $s=ut+\frac12at^2$, etc. to describe the motion of an object, which of the following conditions must the object satisfy?\\(1) its acceleration is constant\\(2) it moves along a straight line\\(3) it starts from rest',
    st('12'), [st('1'), st('2'), st('123')],
    r'這些方程只適用於沿直線的勻加速運動，所以 (1)、(2) 必須符合。初速 $u$ 可以是任何值，物體不必由靜止開始，(3) 不需要。',
    r'The equations apply only to uniformly accelerated motion along a straight line, so (1) and (2) are needed. The initial velocity $u$ can take any value, so (3) is not required.'))

# u9 易
u, a, t = 15.0, 0.20, 50.0
s_ = u * t + 0.5 * a * t * t; ok(s_, 1000)
Q.append(mc(U, 1,
    r'一列貨運火車以 15 %s 開始加速，以 0.20 %s 的勻加速度沿直路軌行駛 50 s。火車在這 50 s 內移動的距離是' % (MS, MS2),
    r'A freight train starts accelerating at 15 %s and travels along a straight track with a uniform acceleration of 0.20 %s for 50 s. The distance travelled by the train in the 50 s is' % (MS, MS2),
    '1000 m', ['750 m', '1250 m', '1500 m'],
    r'$s=ut+\frac12at^2=(15)(50)+\frac12(0.20)(50)^2=750+250=1000$ m。750：漏了加速部分；1250：把 $\frac12at^2$ 算錯成 500；1500：漏了 $\frac12$。',
    r'$s=ut+\frac12at^2=(15)(50)+\frac12(0.20)(50)^2=750+250=1000$ m. 750: the acceleration term missed; 1250: $\frac12at^2$ miscalculated as 500; 1500: $\frac12$ missed.'))

# u10 易
u, a = 30.0, -6.0
t = (0 - u) / a; ok(t, 5.0)
Q.append(mc(U, 1,
    r'一部汽車以 30 %s 沿直路行駛，司機緊急煞車，汽車以 6.0 %s 的勻減速度停下。汽車由開始煞車至停下所需的時間是' % (MS, MS2),
    r'A car travels along a straight road at 30 %s. The driver brakes hard and the car stops with a uniform deceleration of 6.0 %s. The time from the start of braking until the car stops is' % (MS, MS2),
    sf(t) + ' s', ['180 s', '0.20 s', '2.5 s'],
    r'取運動方向為正，$a=-6.0%s$；$v=u+at\Rightarrow 0=30-6.0t$，$t=%s$ s。180：把 $u$ 乘以 $a$；0.20：把 $a\div u$；2.5：多除了 2。' % (UMS2, sf(t)),
    r'Taking the direction of motion as positive, $a=-6.0%s$; $v=u+at\Rightarrow 0=30-6.0t$, $t=%s$ s. 180: $u\times a$; 0.20: $a\div u$; 2.5: wrongly divided by 2.' % (UMS2, sf(t))))

# u11 中
u, s_ = 12.0, 36.0
t = 2 * s_ / u; ok(t, 6.0)
Q.append(mc(U, 2,
    r'一部汽車以 12 %s 在停車場內沿直路行駛，司機煞車後汽車以勻減速度前進 36 m 停下，如圖所示。汽車由開始煞車至停下需時多久？' % MS,
    r'A car moves along a straight road in a car park at 12 %s. After the driver brakes, the car travels 36 m with uniform deceleration and stops, as shown. How long does the car take to stop after braking starts?' % MS,
    sf(t) + ' s', [sf(s_ / u) + ' s', sf(math.sqrt(s_ / 2.0)) + ' s', sf(u / s_) + ' s'],
    r'$s=\frac12(u+v)t\Rightarrow 36=\frac12(12+0)t$，$t=%s$ s。3.0：當作勻速 $s/u$；4.2：以 $\sqrt{s/a}$ 計算時漏了 2；0.33：以 $u/s$ 計算。' % sf(t),
    r'$s=\frac12(u+v)t\Rightarrow 36=\frac12(12+0)t$, $t=%s$ s. 3.0: treated as uniform velocity $s/u$; 4.2: $\sqrt{s/a}$ with the 2 missed; 0.33: $u/s$.' % sf(t),
    **figs(road, 9.0, 'car', objs=[1.2], pts=[('', 7.8)], vels=[(1.2, '12 ' + MS, 1)], dims=[(1.2, 7.8, '36 m')], top=2.4)))

# u12 難：越過零點的位移
u, a, t = 9.0, -3.0, 5.0
disp = u * t + 0.5 * a * t * t; ok(disp, 7.5)
smax = u * u / (-2 * a); ok(smax, 13.5)
back = 0.5 * 3.0 * (t - 3.0) ** 2; dist = smax + back; ok(dist, 19.5)
Q.append(mc(U, 3,
    r'取向右為正。一部遙控車以 $+9.0$ %s 在水平直路上行駛時，摩打開始反轉，令它的加速度恆為 $-3.0$ %s。由摩打開始反轉起計 5.0 s 後，遙控車相對於該時刻位置的位移是' % (MS, MS2),
    r'Take rightwards as positive. A remote-controlled car is moving at $+9.0$ %s on a straight horizontal road when its motor is reversed, giving it a constant acceleration of $-3.0$ %s. 5.0 s after the motor is reversed, the displacement of the car from its position at that instant is' % (MS, MS2),
    '$+%s$ m' % sf(disp), ['$+%s$ m' % sf(u * t - 0.5 * a * t * t, 3), '$+%s$ m' % sf(smax, 3), '$+%s$ m' % sf(dist, 3)],
    r'$s=ut+\frac12at^2=(9.0)(5.0)+\frac12(-3.0)(5.0)^2=45-37.5=+%s$ m。遙控車在 $t=3.0$ s 時停下（前進了 13.5 m），之後向左倒後 6.0 m。$+82.5$：$a$ 的符號錯；$+13.5$：以為停下後不再動；$+19.5$：這是走過的距離，不是位移。' % sf(disp),
    r'$s=ut+\frac12at^2=(9.0)(5.0)+\frac12(-3.0)(5.0)^2=45-37.5=+%s$ m. The car stops at $t=3.0$ s (after 13.5 m) and then moves back 6.0 m. $+82.5$: wrong sign of $a$; $+13.5$: assuming it stays at rest after stopping; $+19.5$: this is the distance travelled, not the displacement.' % sf(disp)))

# u13 中：賽馬
v, s_ = 16.0, 32.0
a = v * v / (2 * s_); ok(a, 4.0)
Q.append(mc(U, 2,
    r'一匹賽馬由靜止起步，以勻加速度沿直線跑了 32 m 後速率達到 16 %s。賽馬的加速度是' % MS,
    r'A racehorse starts from rest and runs 32 m along a straight line with uniform acceleration, reaching a speed of 16 %s. The acceleration of the horse is' % MS,
    sf(a) + ' ' + MS2, [sf(v * v / s_) + ' ' + MS2, sf(v / s_) + ' ' + MS2, sf(v * v / (4 * s_)) + ' ' + MS2],
    r'$v^2=u^2+2as\Rightarrow 16^2=0+2a(32)$，$a=%s%s$。8.0：漏了 2；0.50：以 $v/s$ 計算；2.0：多除了 2。' % (sf(a), UMS2),
    r'$v^2=u^2+2as\Rightarrow 16^2=0+2a(32)$, $a=%s%s$. 8.0: factor 2 missed; 0.50: $v/s$; 2.0: divided by 2 once too often.' % (sf(a), UMS2)))

# u14 中：求初速
s_, t, a = 60.0, 5.0, 0.80
u = (s_ - 0.5 * a * t * t) / t; ok(u, 10.0)
Q.append(mc(U, 2,
    r'一名單車手經過 P 點後以 0.80 %s 的勻加速度沿直路前進，5.0 s 後到達 60 m 外的 Q 點，如圖所示。單車手經過 P 點時的速率是' % MS2,
    r'After passing point P, a cyclist moves along a straight road with a uniform acceleration of 0.80 %s and reaches point Q, 60 m away, 5.0 s later, as shown. The speed of the cyclist at P is' % MS2,
    sf(u) + ' ' + MS, [sf(s_ / t) + ' ' + MS, sf(s_ / t + a * t / 2 * 1) + ' ' + MS, sf(s_ / t - a * t) + ' ' + MS],
    r'$s=ut+\frac12at^2\Rightarrow 60=5.0u+\frac12(0.80)(5.0)^2=5.0u+10$，$u=%s%s$。12：$s/t$ 是平均速度，不是初速；14：把 $\frac12at$ 加上而不是減去；8.0：減去了 $at$ 而不是 $\frac12at$。' % (sf(u), UMS),
    r'$s=ut+\frac12at^2\Rightarrow 60=5.0u+\frac12(0.80)(5.0)^2=5.0u+10$, $u=%s%s$. 12: $s/t$ is the average velocity, not the initial velocity; 14: $\frac12at$ added instead of subtracted; 8.0: $at$ subtracted instead of $\frac12at$.' % (sf(u), UMS),
    **figs(road, 9.0, 'bike', objs=[1.2], pts=[('P', 1.2), ('Q', 7.8)], vels=[(1.2, '$u$', 1)], dims=[(1.2, 7.8, '60 m')], top=2.4)))

# u15 中
u, a, s_ = 5.0, 1.2, 40.0
v = math.sqrt(u * u + 2 * a * s_); ok(v, 11.0)
Q.append(mc(U, 2,
    r'一艘快艇以 5.0 %s 經過一個浮泡，然後以 1.2 %s 的勻加速度沿直線再前進 40 m。快艇在這 40 m 末的速率是' % (MS, MS2),
    r'A speedboat passes a buoy at 5.0 %s and then moves 40 m further along a straight line with a uniform acceleration of 1.2 %s. The speed of the boat at the end of the 40 m is' % (MS, MS2),
    sf(v) + ' ' + MS, [sf(math.sqrt(u * u + a * s_)) + ' ' + MS, sf(math.sqrt(2 * a * s_)) + ' ' + MS, sf(u + math.sqrt(2 * a * s_)) + ' ' + MS],
    r'$v^2=u^2+2as=5.0^2+2(1.2)(40)=121$，$v=%s%s$。8.5：漏了 2；9.8：漏了 $u^2$；15：把 $u$ 與 $\sqrt{2as}$ 直接相加。' % (sf(v), UMS),
    r'$v^2=u^2+2as=5.0^2+2(1.2)(40)=121$, $v=%s%s$. 8.5: factor 2 missed; 9.8: $u^2$ missed; 15: $u$ and $\sqrt{2as}$ added directly.' % (sf(v), UMS)))

# u16 中：二次方程
u, a, s_ = 4.0, 2.0, 21.0
t = (-u + math.sqrt(u * u + 2 * a * s_)) / a; ok(t, 3.0)
Q.append(mc(U, 2,
    r'一物體以 4.0 %s 的初速沿直線運動，加速度為 2.0 %s（與運動方向相同）。物體移動 21 m 需時多久？' % (MS, MS2),
    r'An object moves along a straight line with an initial velocity of 4.0 %s and an acceleration of 2.0 %s (in the direction of motion). How long does it take to travel 21 m?' % (MS, MS2),
    sf(t) + ' s', [sf(s_ / u) + ' s', sf(math.sqrt(2 * s_ / a)) + ' s', sf(-(-u - math.sqrt(u * u + 2 * a * s_)) / a) + ' s'],
    r'$21=4.0t+\frac12(2.0)t^2\Rightarrow t^2+4t-21=0\Rightarrow(t+7)(t-3)=0$，取 $t=%s$ s。5.3：當作勻速 $s/u$；4.6：漏了初速，用 $\sqrt{2s/a}$；7.0：取了負根 $-7$ 的量值。' % sf(t),
    r'$21=4.0t+\frac12(2.0)t^2\Rightarrow t^2+4t-21=0\Rightarrow(t+7)(t-3)=0$, so $t=%s$ s. 5.3: treated as uniform velocity $s/u$; 4.6: initial velocity ignored, $\sqrt{2s/a}$; 7.0: magnitude of the negative root $-7$ taken.' % sf(t)))

# u17 中：比例
Q.append(mc(U, 2,
    r'一物體由靜止開始沿直線作勻加速運動。它在首 2.0 s 內移動的距離與在首 6.0 s 內移動的距離之比是',
    r'An object starts from rest and moves along a straight line with uniform acceleration. The ratio of the distance travelled in the first 2.0 s to that travelled in the first 6.0 s is',
    '1 : 9', ['1 : 3', '1 : 8', '1 : 27'],
    r'由靜止開始，$s=\frac12at^2\propto t^2$，比為 $2^2:6^2=1:9$。1 : 3：以為 $s\propto t$；1 : 8：這是首 2.0 s 與其後 4.0 s 的距離之比；1 : 27：誤用 $t^3$。',
    r'Starting from rest, $s=\frac12at^2\propto t^2$, so the ratio is $2^2:6^2=1:9$. 1 : 3: assuming $s\propto t$; 1 : 8: ratio of the first 2.0 s to the next 4.0 s; 1 : 27: $t^3$ wrongly used.'))

# u18 中：符號比例
Q.append(mc(U, 2,
    r'一物體由靜止開始沿直線作勻加速運動，移動距離 $d$ 需時 $T$。物體由靜止開始移動距離 $4d$ 需時多久？',
    r'An object starts from rest and moves along a straight line with uniform acceleration. It takes time $T$ to travel a distance $d$. How long does it take, starting from rest, to travel a distance $4d$?',
    '$2T$', ['$4T$', '$16T$', r'$\sqrt2\,T$'],
    r'$d=\frac12aT^2$，所以 $t\propto\sqrt{s}$；距離變為 4 倍，時間變為 $\sqrt4=2$ 倍，即 $2T$。$4T$：以為 $t\propto s$；$16T$：以為 $s\propto\sqrt t$；$\sqrt2\,T$：開方時算錯。',
    r'$d=\frac12aT^2$, so $t\propto\sqrt{s}$; 4 times the distance needs $\sqrt4=2$ times the time, i.e. $2T$. $4T$: assuming $t\propto s$; $16T$: assuming $s\propto\sqrt t$; $\sqrt2\,T$: error in taking the square root.'))

# u19 中：煞車距離比例
Q.append(mc(U, 2,
    r'一部汽車以速率 $v$ 沿直路行駛時煞車，以勻減速度在距離 $d$ 內停下。若汽車以速率 $1.5v$ 行駛，並以相同的減速度煞車，它的煞車距離是',
    r'A car travelling along a straight road at speed $v$ brakes and stops within a distance $d$ with uniform deceleration. If the car travels at $1.5v$ and brakes with the same deceleration, its braking distance is',
    '$2.25d$', ['$1.5d$', '$3.0d$', '$1.22d$'],
    r'$0=u^2+2as\Rightarrow s=\dfrac{u^2}{2|a|}\propto u^2$；$1.5^2=2.25$，所以是 $2.25d$。$1.5d$：以為 $s\propto u$；$3.0d$：把 1.5 乘以 2；$1.22d$：誤用 $\sqrt{1.5}$。',
    r'$0=u^2+2as\Rightarrow s=\dfrac{u^2}{2|a|}\propto u^2$; $1.5^2=2.25$, so $2.25d$. $1.5d$: assuming $s\propto u$; $3.0d$: 1.5 multiplied by 2; $1.22d$: $\sqrt{1.5}$ wrongly used.'))

# u20 中：貨車減速
u, v, s_ = 20.0, 8.0, 84.0
a = (v * v - u * u) / (2 * s_); ok(a, -2.0)
Q.append(mc(U, 2,
    r'一部貨車以勻減速度沿直路行駛，經過 P 點時速率為 20 %s，經過 84 m 外的 Q 點時速率為 8.0 %s，如圖所示。取運動方向為正，貨車的加速度是' % (MS, MS),
    r'A lorry moves along a straight road with uniform deceleration. Its speed is 20 %s at point P and 8.0 %s at point Q, 84 m away, as shown. Taking the direction of motion as positive, the acceleration of the lorry is' % (MS, MS),
    '$%s$ %s' % (sf(a), MS2), ['$+%s$ %s' % (sf(-a), MS2), '$%s$ %s' % (sf(-(u - v) ** 2 / (2 * s_)), MS2), '$%s$ %s' % (sf(2 * a), MS2)],
    r'$v^2=u^2+2as\Rightarrow 8.0^2=20^2+2a(84)$，$a=\dfrac{64-400}{168}=%s%s$。$+2.0$：符號錯；$-0.86$：把 $(v-u)^2$ 當作 $v^2-u^2$；$-4.0$：漏了 2。' % (sf(a), UMS2),
    r'$v^2=u^2+2as\Rightarrow 8.0^2=20^2+2a(84)$, $a=\dfrac{64-400}{168}=%s%s$. $+2.0$: wrong sign; $-0.86$: $(v-u)^2$ used instead of $v^2-u^2$; $-4.0$: factor 2 missed.' % (sf(a), UMS2),
    **figs(road, 9.0, 'car', objs=[1.2], pts=[('P', 1.2), ('Q', 7.8)], vels=[(1.2, '20 ' + MS, 1)], dims=[(1.2, 7.8, '84 m')], top=2.4)))

# u21 中：升降機減速
u, a = 3.2, -0.80
s_ = -u * u / (2 * a); ok(s_, 6.4)
Q.append(mc(U, 2,
    r'一部升降機以 3.2 %s 豎直向上運動，然後以 0.80 %s 的勻減速度減速至停下。取向上為正，升降機在減速期間上升的距離是' % (MS, MS2),
    r'A lift moves vertically upwards at 3.2 %s and then slows down uniformly at 0.80 %s until it stops. Taking upwards as positive, the distance the lift rises while slowing down is' % (MS, MS2),
    sf(s_) + ' m', [sf(2 * s_, 3) + ' m', sf(u / 0.8) + ' m', sf(u / 2) + ' m'],
    r'$a=-0.80%s$；$0=3.2^2+2(-0.80)s$，$s=%s$ m。12.8：漏了 2；4.0：這是減速所需的時間 $u/|a|$（單位是 s）；1.6：把 $u\div2$。' % (UMS2, sf(s_)),
    r'$a=-0.80%s$; $0=3.2^2+2(-0.80)s$, $s=%s$ m. 12.8: factor 2 missed; 4.0: this is the stopping time $u/|a|$ (in s); 1.6: $u\div2$.' % (UMS2, sf(s_))))

# u22 中：由靜止 s、t 求 v
s_, t = 150.0, 10.0
v = 2 * s_ / t; ok(v, 30)
Q.append(mc(U, 2,
    r'一部汽車由靜止開始沿直路作勻加速運動，10 s 內移動了 150 m。汽車在這 10 s 末的速率是',
    r'A car starts from rest and moves along a straight road with uniform acceleration. It travels 150 m in 10 s. The speed of the car at the end of the 10 s is',
    sf(v) + ' ' + MS, [sf(s_ / t) + ' ' + MS, sf(2 * s_ / t ** 2) + ' ' + MS, sf(2 * v) + ' ' + MS],
    r'$s=\frac12(u+v)t\Rightarrow 150=\frac12(0+v)(10)$，$v=%s%s$。15：$s/t$ 是平均速度；3.0：這是加速度 $2s/t^2$（單位 m s$^{-2}$）；60：多乘了 2。' % (sf(v), UMS),
    r'$s=\frac12(u+v)t\Rightarrow 150=\frac12(0+v)(10)$, $v=%s%s$. 15: $s/t$ is the average velocity; 3.0: this is the acceleration $2s/t^2$ (in m s$^{-2}$); 60: multiplied by 2 once too often.' % (sf(v), UMS)))

# u23 中：判斷正比
Q.append(mc(U, 2,
    r'一物體由靜止開始沿直線作勻加速運動。設物體在時間 $t$ 時的速率為 $v$，移動的距離為 $s$。下列哪些關係是正確的？\\(1) $v\propto t$\\(2) $s\propto t$\\(3) $v^2\propto s$',
    r'An object starts from rest and moves along a straight line with uniform acceleration. At time $t$, its speed is $v$ and the distance travelled is $s$. Which of the following relations are correct?\\(1) $v\propto t$\\(2) $s\propto t$\\(3) $v^2\propto s$',
    st('13'), [st('1'), st('3'), st('123')],
    r'$u=0$：$v=at\propto t$，(1) 正確；$s=\frac12at^2\propto t^2$，(2) 錯誤；$v^2=2as\propto s$，(3) 正確。',
    r'With $u=0$: $v=at\propto t$, so (1) is correct; $s=\frac12at^2\propto t^2$, so (2) is wrong; $v^2=2as\propto s$, so (3) is correct.'))

# u24 中：km/h 煞車距離
u = 90 / 3.6; a = 0.50
s_ = u * u / (2 * a); ok(s_, 625)
Q.append(mc(U, 2,
    r'一列火車以 90 %s 沿直路軌行駛，然後以 0.50 %s 的勻減速度煞車至停下。火車的煞車距離是' % (KMH, MS2),
    r'A train travels along a straight track at 90 %s and then brakes to rest with a uniform deceleration of 0.50 %s. The braking distance of the train is' % (KMH, MS2),
    '625 m', ['8100 m', '1250 m', '50 m'],
    r'$u=\dfrac{90}{3.6}=25%s$；$0=25^2+2(-0.50)s$，$s=625$ m。8100：沒有換算 km h$^{-1}$；1250：漏了 2；50：這是煞車所需的時間（50 s）。' % UMS,
    r'$u=\dfrac{90}{3.6}=25%s$; $0=25^2+2(-0.50)s$, $s=625$ m. 8100: km h$^{-1}$ not converted; 1250: factor 2 missed; 50: this is the braking time (50 s).' % UMS))

# u25 中：cm 單位
u, a, t = 0.20, 0.10, 3.0
s_ = u * t + 0.5 * a * t * t; ok(s_, 1.05)
Q.append(mc(U, 2,
    r'一部玩具車以 20 cm s$^{-1}$ 的速率開始，以 10 cm s$^{-2}$ 的勻加速度沿直線運動 3.0 s。玩具車在這 3.0 s 內的位移是',
    r'A toy car starts at 20 cm s$^{-1}$ and moves along a straight line with a uniform acceleration of 10 cm s$^{-2}$ for 3.0 s. The displacement of the toy car in the 3.0 s is',
    '1.05 m', ['1.50 m', '0.450 m', '105 m'],
    r'$s=ut+\frac12at^2=(20)(3.0)+\frac12(10)(3.0)^2=60+45=105$ cm $=1.05$ m。1.50 m：漏了 $\frac12$；0.450 m：漏了 $ut$；105 m：沒有把 cm 換成 m。',
    r'$s=ut+\frac12at^2=(20)(3.0)+\frac12(10)(3.0)^2=60+45=105$ cm $=1.05$ m. 1.50 m: $\frac12$ missed; 0.450 m: $ut$ missed; 105 m: cm not converted to m.'))

# u26 中：向下運動的位移
u, v, t = -2.0, -5.0, 3.0
s_ = 0.5 * (u + v) * t; ok(s_, -10.5)
Q.append(mc(U, 2,
    r'取向上為正。一部升降機向下運動，其速度在 3.0 s 內由 $-2.0$ %s 均勻變為 $-5.0$ %s。升降機在這 3.0 s 內的位移是' % (MS, MS),
    r'Take upwards as positive. A lift moves downwards and its velocity changes uniformly from $-2.0$ %s to $-5.0$ %s in 3.0 s. The displacement of the lift in the 3.0 s is' % (MS, MS),
    '$%s$ m' % sf(s_, 3), ['$+%s$ m' % sf(-s_, 3), '$%s$ m' % sf(0.5 * (u - v) * t * -1, 2), '$%s$ m' % sf(v * t)],
    r'$s=\frac12(u+v)t=\frac12(-2.0-5.0)(3.0)=%s$ m（即向下 10.5 m）。$+10.5$：忽略了方向；$-4.5$：把 $u$、$v$ 相減；$-15$：只用了末速度。' % sf(s_, 3),
    r'$s=\frac12(u+v)t=\frac12(-2.0-5.0)(3.0)=%s$ m (i.e. 10.5 m downwards). $+10.5$: direction ignored; $-4.5$: $u$ and $v$ subtracted; $-15$: final velocity only.' % sf(s_, 3)))

# u27 中：煞車首 2 s
u, a, t = 25.0, -5.0, 2.0
s_ = u * t + 0.5 * a * t * t; ok(s_, 40)
Q.append(mc(U, 2,
    r'一部的士以 25 %s 沿直路行駛，司機煞車後的士以 5.0 %s 的勻減速度減速。的士在煞車後首 2.0 s 內移動的距離是' % (MS, MS2),
    r'A taxi travels along a straight road at 25 %s. After the driver brakes, the taxi slows down with a uniform deceleration of 5.0 %s. The distance travelled by the taxi in the first 2.0 s after braking is' % (MS, MS2),
    sf(s_) + ' m', ['60 m', '62.5 m', '50 m'],
    r'$s=ut+\frac12at^2=(25)(2.0)+\frac12(-5.0)(2.0)^2=50-10=%s$ m。60：$a$ 取了正值；62.5：這是整段煞車距離；50：漏了減速部分。' % sf(s_),
    r'$s=ut+\frac12at^2=(25)(2.0)+\frac12(-5.0)(2.0)^2=50-10=%s$ m. 60: $a$ taken as positive; 62.5: this is the whole braking distance; 50: deceleration term missed.' % sf(s_)))

# u28 難：中點速率
u, v = 2.0, 14.0
vm = math.sqrt((u * u + v * v) / 2); ok(vm, 10.0)
Q.append(mc(U, 3,
    r'一物體沿直線作勻加速運動，經過 P 點時的速率為 2.0 %s，經過 Q 點時的速率為 14 %s。物體經過 P、Q 中點時的速率是' % (MS, MS),
    r'An object moves along a straight line with uniform acceleration. Its speed is 2.0 %s at point P and 14 %s at point Q. Its speed at the mid-point of PQ is' % (MS, MS),
    sf(vm) + ' ' + MS, [sf((u + v) / 2) + ' ' + MS, sf((v - u) / 2) + ' ' + MS, sf(math.sqrt((v * v - u * u) / 4)) + ' ' + MS],
    r'設 PQ $=2d$。$v_M^2=u^2+2ad$，$v^2=u^2+2a(2d)$ ⇒ $v_M^2=\dfrac{u^2+v^2}{2}=\dfrac{4+196}{2}=100$，$v_M=%s%s$。8.0：這是時間中點的速率（平均速度）；6.0：把 $u$、$v$ 相減；6.9：誤用 $\sqrt{(v^2-u^2)/4}$。' % (sf(vm), UMS),
    r'Let PQ $=2d$. $v_M^2=u^2+2ad$ and $v^2=u^2+2a(2d)$ give $v_M^2=\dfrac{u^2+v^2}{2}=\dfrac{4+196}{2}=100$, $v_M=%s%s$. 8.0: speed at the mid-time (average velocity); 6.0: $u$ and $v$ subtracted; 6.9: $\sqrt{(v^2-u^2)/4}$ wrongly used.' % (sf(vm), UMS)))

# u29 難：第 4 秒內
d4 = 14.0
a = d4 / (0.5 * (16 - 9)); ok(a, 4.0)
Q.append(mc(U, 3,
    r'一物體由靜止開始沿直線作勻加速運動。它在第 4 秒內（即 $t=3$ s 至 $t=4$ s）移動了 14 m。物體的加速度是',
    r'An object starts from rest and moves along a straight line with uniform acceleration. It travels 14 m during the 4th second (i.e. from $t=3$ s to $t=4$ s). The acceleration of the object is',
    sf(a) + ' ' + MS2, [sf(2 * d4 / 16) + ' ' + MS2, sf(2 * d4) + ' ' + MS2, sf(d4 / 4) + ' ' + MS2],
    r'$s_4-s_3=\frac12a(4^2-3^2)=3.5a=14$，$a=%s%s$。1.8：把 14 m 當作首 4 s 的距離（$a=\dfrac{2(14)}{4^2}=1.75$）；28：把 14 m 當作由靜止開始 1 s 的距離；3.5：以 $14\div4$ 計算。' % (sf(a), UMS2),
    r'$s_4-s_3=\frac12a(4^2-3^2)=3.5a=14$, $a=%s%s$. 1.8: 14 m taken as the distance in the first 4 s ($a=\dfrac{2(14)}{4^2}=1.75$); 28: 14 m taken as the distance in 1 s from rest; 3.5: $14\div4$.' % (sf(a), UMS2)))

# u30 難：速率減半
Q.append(mc(U, 3,
    r'一部手推車沿水平直軌道以勻減速度運動。它的速率在 30 cm 的距離內減至原來的一半。若加速度保持不變，手推車還要再走多遠才停下？',
    r'A trolley moves along a straight horizontal track with uniform deceleration. Its speed drops to half of its original value over a distance of 30 cm. If the acceleration stays the same, how much further does the trolley travel before it stops?',
    '10 cm', ['30 cm', '15 cm', '7.5 cm'],
    r'$v^2-u^2=2as$：速率由 $u$ 減至 $u/2$，$u^2-\frac14u^2=\frac34u^2\propto30$ cm；由 $u/2$ 減至 0，$\frac14u^2\propto$ 所求距離，所以距離 $=30\times\dfrac{1/4}{3/4}=10$ cm。30 cm：以為速率每減少一半所走的距離相同；15 cm：以為 $s\propto u$；7.5 cm：把 $30\times\frac14$。',
    r'$v^2-u^2=2as$: from $u$ to $u/2$, $u^2-\frac14u^2=\frac34u^2\propto30$ cm; from $u/2$ to 0, $\frac14u^2\propto$ the required distance, so distance $=30\times\dfrac{1/4}{3/4}=10$ cm. 30 cm: assuming equal distances for each halving; 15 cm: assuming $s\propto u$; 7.5 cm: $30\times\frac14$.'))

# u31 難：判斷 位移、距離、平均速度
u, a, t = 6.0, -2.0, 5.0
disp = u * t + 0.5 * a * t * t; ok(disp, 5.0)
dist = 9.0 + 0.5 * 2.0 * 2.0 ** 2; ok(dist, 13.0)
Q.append(mc(U, 3,
    r'取向右為正。一顆粒子在 $t=0$ 時以 $+6.0$ %s 運動，其加速度恆為 $-2.0$ %s。考慮 $t=0$ 至 $t=5.0$ s 的運動。下列哪些敘述是正確的？\\(1) 粒子的位移為 $+5.0$ m。\\(2) 粒子走過的距離為 13 m。\\(3) 粒子的平均速度為 $+2.6$ %s。' % (MS, MS2, MS),
    r'Take rightwards as positive. A particle moves at $+6.0$ %s at $t=0$ and has a constant acceleration of $-2.0$ %s. Consider its motion from $t=0$ to $t=5.0$ s. Which of the following statements are correct?\\(1) The displacement of the particle is $+5.0$ m.\\(2) The distance travelled by the particle is 13 m.\\(3) The average velocity of the particle is $+2.6$ %s.' % (MS, MS2, MS),
    st('12'), [st('1'), st('2'), st('123')],
    r'$s=(6.0)(5.0)+\frac12(-2.0)(5.0)^2=+5.0$ m，(1) 正確。粒子在 $t=3.0$ s 停下時已向右走 9.0 m，之後 2.0 s 向左走 $\frac12(2.0)(2.0)^2=4.0$ m，距離 $=13$ m，(2) 正確。平均速度 $=\dfrac{\text{位移}}{t}=\dfrac{5.0}{5.0}=+1.0%s$；2.6 %s 是平均速率，(3) 錯誤。' % (UMS, MS),
    r'$s=(6.0)(5.0)+\frac12(-2.0)(5.0)^2=+5.0$ m, so (1) is correct. The particle stops at $t=3.0$ s after moving 9.0 m right, then moves $\frac12(2.0)(2.0)^2=4.0$ m left in the next 2.0 s, so the distance is 13 m: (2) is correct. Average velocity $=\dfrac{\text{displacement}}{t}=\dfrac{5.0}{5.0}=+1.0%s$; 2.6 %s is the average speed, so (3) is wrong.' % (UMS, MS)))

# u32 難：連續相等時間
Q.append(mc(U, 3,
    r'一物體由靜止開始沿直線作勻加速運動，在首段時間 $T$ 內移動了距離 $d$。物體在緊接的第二段時間 $T$ 內移動的距離是',
    r'An object starts from rest and moves along a straight line with uniform acceleration. It travels a distance $d$ in the first time interval $T$. The distance it travels in the next interval of $T$ is',
    '$3d$', ['$d$', '$2d$', '$4d$'],
    r'$d=\frac12aT^2$；首 $2T$ 內的距離 $=\frac12a(2T)^2=4d$，所以第二段 $T$ 內移動 $4d-d=3d$。$4d$：這是首 $2T$ 的總距離；$d$：以為勻速；$2d$：以為 $s\propto t$。',
    r'$d=\frac12aT^2$; the distance in the first $2T$ is $\frac12a(2T)^2=4d$, so in the second interval it travels $4d-d=3d$. $4d$: total in the first $2T$; $d$: assuming uniform velocity; $2d$: assuming $s\propto t$.'))

# u33 難：u、s、t 求 a
u, s_, t = 4.0, 60.0, 6.0
a = 2 * (s_ - u * t) / t ** 2; ok(a, 2.0)
Q.append(mc(U, 3,
    r'一部電動車以 4.0 %s 經過一個路牌後，沿直路作勻加速運動，6.0 s 內再前進了 60 m。電動車的加速度是' % MS,
    r'An electric car passes a road sign at 4.0 %s and then moves along a straight road with uniform acceleration, travelling a further 60 m in 6.0 s. The acceleration of the car is' % MS,
    sf(a) + ' ' + MS2, [sf((s_ / t - u) / t) + ' ' + MS2, sf(2 * s_ / t ** 2) + ' ' + MS2, sf(s_ / t / t) + ' ' + MS2],
    r'$s=ut+\frac12at^2\Rightarrow 60=(4.0)(6.0)+\frac12a(6.0)^2=24+18a$，$a=%s%s$。1.0：把平均速度 $s/t=10$ 當作末速度；3.3：漏了初速；1.7：以 $(s/t)\div t$ 計算。' % (sf(a), UMS2),
    r'$s=ut+\frac12at^2\Rightarrow 60=(4.0)(6.0)+\frac12a(6.0)^2=24+18a$, $a=%s%s$. 1.0: the average velocity $s/t=10$ taken as the final velocity; 3.3: initial velocity missed; 1.7: $(s/t)\div t$.' % (sf(a), UMS2)))

# =====================================================================
# 勻加速運動方程 SQ（20）
# =====================================================================
# q1 易：電車由靜止
a, s_ = 0.75, 150.0
t = math.sqrt(2 * s_ / a); v = a * t; ok(t, 20); ok(v, 15)
Q.append(sq(U, 1,
    r'一部電車在車站 A 由靜止開出，以 0.75 %s 的勻加速度沿直路軌駛向 150 m 外的 B 點，如圖所示。' % MS2,
    r'A tram starts from rest at stop A and travels along a straight track with a uniform acceleration of 0.75 %s towards point B, 150 m away, as shown.' % MS2,
    [P(2, 3, r'求電車由 A 行駛至 B 所需的時間。', r'Find the time taken for the tram to travel from A to B.',
       r'$s=ut+\frac12at^2\Rightarrow150=0+\frac12(0.75)t^2$ 1M；$t=%s$ s 1A' % sf(t),
       r'$s=ut+\frac12at^2\Rightarrow150=0+\frac12(0.75)t^2$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(2, 2, r'求電車到達 B 時的速率。', r'Find the speed of the tram when it reaches B.',
       r'$v=u+at=0+(0.75)(20)$ 1M；$=%s%s$ 1A' % (sf(v), UMS), r'$v=u+at=0+(0.75)(20)$ 1M; $=%s%s$ 1A' % (sf(v), UMS), '1M+1A'),
     P(1, 2, r'一名學生用 $s=vt$ 及 (b) 的答案計算時間，得 $t=\dfrac{150}{15}=10$ s。解釋為何他的方法不正確。', r'A student uses $s=vt$ and the answer to (b) to find the time, obtaining $t=\dfrac{150}{15}=10$ s. Explain why his method is incorrect.',
       r'$s=vt$ 只適用於勻速運動；電車的速率由 0 逐漸增至 15 %s，並非一直是 15 %s 1' % (MS, MS),
       r'$s=vt$ only applies to uniform velocity; the speed of the tram increases from 0 to 15 %s and is not 15 %s all the time 1' % (MS, MS), '1')],
    **figs(road, 9.0, 'tram', objs=[1.2], pts=[('A', 1.2), ('B', 7.8)], dims=[(1.2, 7.8, '150 m')], top=2.4)))

# q2 易：單車兩法求 s
u, a, t = 4.0, 0.50, 10.0
v = u + a * t; s1 = u * t + 0.5 * a * t * t; s2 = 0.5 * (u + v) * t; ok(s1, s2); ok(s1, 65)
Q.append(sq(U, 1,
    r'一名單車手以 4.0 %s 沿直路行駛，然後以 0.50 %s 的勻加速度加速 10 s。' % (MS, MS2),
    r'A cyclist rides along a straight road at 4.0 %s and then accelerates uniformly at 0.50 %s for 10 s.' % (MS, MS2),
    [P(2, 2, r'求單車手在這 10 s 末的速率。', r'Find the speed of the cyclist at the end of the 10 s.',
       r'$v=4.0+(0.50)(10)$ 1M；$=%s%s$ 1A' % (sf(v), UMS), r'$v=4.0+(0.50)(10)$ 1M; $=%s%s$ 1A' % (sf(v), UMS), '1M+1A'),
     P(2, 2, r'用 $s=ut+\frac12at^2$ 求單車手在這 10 s 內移動的距離。', r'Use $s=ut+\frac12at^2$ to find the distance travelled by the cyclist in the 10 s.',
       r'$s=(4.0)(10)+\frac12(0.50)(10)^2$ 1M；$=%s$ m 1A' % sf(s1), r'$s=(4.0)(10)+\frac12(0.50)(10)^2$ 1M; $=%s$ m 1A' % sf(s1), '1M+1A'),
     P(1, 2, r'用 $s=\frac12(u+v)t$ 驗證 (b) 的答案。', r'Use $s=\frac12(u+v)t$ to verify the answer to (b).',
       r'$s=\frac12(4.0+9.0)(10)=65$ m，與 (b) 相同 1', r'$s=\frac12(4.0+9.0)(10)=65$ m, the same as (b) 1', '1')]))

# q3 易：汽車煞車
u, t = 18.0, 3.6
a = -u / t; s_ = 0.5 * u * t; ok(a, -5.0); ok(s_, 32.4)
Q.append(sq(U, 1,
    r'一部汽車以 18 %s 沿直路行駛，司機看見前方有貓，立即煞車，汽車以勻減速度在 3.6 s 內停下，如圖所示。取汽車的運動方向為正。' % MS,
    r'A car travels along a straight road at 18 %s. The driver sees a cat ahead and brakes at once. The car stops in 3.6 s with uniform deceleration, as shown. Take the direction of motion of the car as positive.' % MS,
    [P(2, 2, r'求汽車的加速度。', r'Find the acceleration of the car.',
       r'$a=\dfrac{0-18}{3.6}$ 1M；$=%s%s$ 1A' % (sf(a), UMS2), r'$a=\dfrac{0-18}{3.6}$ 1M; $=%s%s$ 1A' % (sf(a), UMS2), '1M+1A'),
     P(2, 2, r'求汽車的煞車距離。', r'Find the braking distance of the car.',
       r'$s=\frac12(u+v)t=\frac12(18+0)(3.6)$ 1M；$=%s$ m 1A' % sf(s_, 3), r'$s=\frac12(u+v)t=\frac12(18+0)(3.6)$ 1M; $=%s$ m 1A' % sf(s_, 3), '1M+1A'),
     P(1, 1, r'(a) 的答案中的負號代表甚麼？', r'What does the negative sign in the answer to (a) represent?',
       r'加速度方向與汽車運動方向相反（汽車在減速）1', r'The acceleration is opposite to the direction of motion (the car is slowing down) 1', '1')],
    **figs(road, 9.0, 'car', objs=[1.2], vels=[(1.2, '18 ' + MS, 1)], top=2.4)))

# q4 易：填表
vX = 2.0 * 6.0; sX = 0.5 * 2.0 * 36; aY = (0 - 10) / 4.0; sY = 0.5 * 10 * 4.0
ok(vX, 12); ok(sX, 36); ok(aY, -2.5); ok(sY, 20)
rz = [('情況', ['$u$ / %s' % MS, '$v$ / %s' % MS, '$a$ / %s' % MS2, '$t$ / s', '$s$ / m']),
      ('X', ['0', '(i)', '2.0', '6.0', '(ii)']), ('Y', ['10', '0', '(iii)', '4.0', '(iv)'])]
re_ = [('case', ['$u$ / %s' % MS, '$v$ / %s' % MS, '$a$ / %s' % MS2, '$t$ / s', '$s$ / m']),
       ('X', ['0', '(i)', '2.0', '6.0', '(ii)']), ('Y', ['10', '0', '(iii)', '4.0', '(iv)'])]
Q.append(sq(U, 1,
    r'下表列出兩個物體 X 和 Y 沿直線作勻加速運動的數據。取各物體的運動方向為正。',
    r'The table lists data for two objects X and Y moving along straight lines with uniform acceleration. Take the direction of motion of each object as positive.',
    [P(2, 3, r'求表中 (i) 和 (ii) 的數值。', r'Find the values of (i) and (ii) in the table.',
       r'(i) $v=0+(2.0)(6.0)=%s$ 1A；(ii) $s=\frac12(2.0)(6.0)^2=%s$ 1A' % (sf(vX), sf(sX)),
       r'(i) $v=0+(2.0)(6.0)=%s$ 1A; (ii) $s=\frac12(2.0)(6.0)^2=%s$ 1A' % (sf(vX), sf(sX)), '1A+1A'),
     P(2, 3, r'求表中 (iii) 和 (iv) 的數值。', r'Find the values of (iii) and (iv) in the table.',
       r'(iii) $a=\dfrac{0-10}{4.0}=%s$ 1A；(iv) $s=\frac12(10+0)(4.0)=%s$ 1A' % (sf(aY), sf(sY)),
       r'(iii) $a=\dfrac{0-10}{4.0}=%s$ 1A; (iv) $s=\frac12(10+0)(4.0)=%s$ 1A' % (sf(aY), sf(sY)), '1A+1A')],
    **tfig(rz, re_, cw=[1.6, 1.6, 1.6, 1.1, 1.1], hw=1.3)))

# q5 易：航拍機上升
a, t = 1.5, 4.0
v = a * t; h = 0.5 * a * t * t; ok(v, 6.0); ok(h, 12)
a3 = (0 - v) / 3.0; ok(a3, -2.0)
Q.append(sq(U, 1,
    r'一部航拍機由地面靜止開始，以 1.5 %s 的勻加速度豎直向上升 4.0 s。取向上為正。' % MS2,
    r'A drone starts from rest on the ground and rises vertically with a uniform acceleration of 1.5 %s for 4.0 s. Take upwards as positive.' % MS2,
    [P(2, 2, r'求航拍機在 4.0 s 末的速率。', r'Find the speed of the drone at the end of 4.0 s.',
       r'$v=0+(1.5)(4.0)$ 1M；$=%s%s$ 1A' % (sf(v), UMS), r'$v=0+(1.5)(4.0)$ 1M; $=%s%s$ 1A' % (sf(v), UMS), '1M+1A'),
     P(2, 2, r'求航拍機在這 4.0 s 內上升的高度。', r'Find the height the drone rises in the 4.0 s.',
       r'$s=\frac12(1.5)(4.0)^2$ 1M；$=%s$ m 1A' % sf(h), r'$s=\frac12(1.5)(4.0)^2$ 1M; $=%s$ m 1A' % sf(h), '1M+1A'),
     P(1, 2, r'之後航拍機在 3.0 s 內均勻減速至懸停（靜止）。求它在減速期間的加速度。', r'The drone then slows down uniformly and comes to a hover (at rest) in 3.0 s. Find its acceleration while slowing down.',
       r'$a=\dfrac{0-6.0}{3.0}=%s%s$（向下）1A' % (sf(a3), UMS2), r'$a=\dfrac{0-6.0}{3.0}=%s%s$ (downwards) 1A' % (sf(a3), UMS2), '1A')]))

# q6 易：斜道手推車
s_, v = 1.2, 1.5
a = v * v / (2 * s_); t = 2 * s_ / v; ok(t, 1.6)
Q.append(sq(U, 1,
    r'一部手推車從斜道頂部由靜止釋放，以勻加速度沿斜道滑下。斜道長 1.2 m，手推車到達底部時的速率為 1.5 %s，如圖所示。' % MS,
    r'A trolley is released from rest at the top of a runway and slides down with uniform acceleration. The runway is 1.2 m long and the trolley reaches the bottom at 1.5 %s, as shown.' % MS,
    [P(2, 2, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
       r'$1.5^2=0+2a(1.2)$ 1M；$a=%s%s$ 1A' % (sf(a, 3), UMS2), r'$1.5^2=0+2a(1.2)$ 1M; $a=%s%s$ 1A' % (sf(a, 3), UMS2), '1M+1A'),
     P(2, 2, r'求手推車滑下斜道所需的時間。', r'Find the time taken for the trolley to slide down the runway.',
       r'$1.2=\frac12(0+1.5)t$ 1M；$t=%s$ s 1A' % sf(t), r'$1.2=\frac12(0+1.5)t$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A')],
    **figs(incline, kind='cart', ang=18, length=5.5, objf=0.7, dim='1.2 m', pos=False)))

# q7 中：快艇兩浮泡
u, v, s_ = 6.0, 10.0, 80.0
a = (v * v - u * u) / (2 * s_); t = 2 * s_ / (u + v); vm = math.sqrt(u * u + 2 * a * 40)
ok(a, 0.4); ok(t, 10)
Q.append(sq(U, 2,
    r'一艘快艇沿直線作勻加速運動，先後經過相距 80 m 的浮泡 P 和 Q。快艇經過 P 時的速率為 6.0 %s，經過 Q 時的速率為 10 %s，如圖所示。' % (MS, MS),
    r'A speedboat moves along a straight line with uniform acceleration and passes buoys P and Q, which are 80 m apart. Its speed is 6.0 %s at P and 10 %s at Q, as shown.' % (MS, MS),
    [P(2, 2, r'求快艇的加速度。', r'Find the acceleration of the boat.',
       r'$10^2=6.0^2+2a(80)$ 1M；$a=%s%s$ 1A' % (sf(a), UMS2), r'$10^2=6.0^2+2a(80)$ 1M; $a=%s%s$ 1A' % (sf(a), UMS2), '1M+1A'),
     P(2, 2, r'求快艇由 P 駛至 Q 所需的時間。', r'Find the time taken for the boat to travel from P to Q.',
       r'$80=\frac12(6.0+10)t$ 1M；$t=%s$ s 1A' % sf(t), r'$80=\frac12(6.0+10)t$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(2, 2, r'求快艇經過 P、Q 中點時的速率。', r'Find the speed of the boat at the mid-point of PQ.',
       r'$v^2=6.0^2+2(0.40)(40)$ 1M；$v=%s%s$ 1A' % (sf(vm, 3), UMS), r'$v^2=6.0^2+2(0.40)(40)$ 1M; $v=%s%s$ 1A' % (sf(vm, 3), UMS), '1M+1A')],
    **figs(road, 9.0, 'boat', objs=[1.2], pts=[('P', 1.2), ('Q', 7.8)], vels=[(1.2, '6.0 ' + MS, 1)], dims=[(1.2, 7.8, '80 m')], gk='water', top=2.4)))

# q8 中：km/h 煞車及預測
u = 72 / 3.6; a = 4.0
s_ = u * u / (2 * a); t = u / a; ok(s_, 50); ok(t, 5)
u2 = 86.4 / 3.6; s2 = u2 * u2 / (2 * a); ok(s2, 72)
Q.append(sq(U, 2,
    r'一部汽車以 72 %s 沿直路行駛，司機煞車後汽車以 4.0 %s 的勻減速度停下。' % (KMH, MS2),
    r'A car travels along a straight road at 72 %s. After the driver brakes, the car stops with a uniform deceleration of 4.0 %s.' % (KMH, MS2),
    [P(1, 1, r'把 72 %s 換算為 %s。' % (KMH, MS), r'Convert 72 %s to %s.' % (KMH, MS),
       r'$72\div3.6=%s%s$ 1A' % (sf(u), UMS), r'$72\div3.6=%s%s$ 1A' % (sf(u), UMS), '1A'),
     P(2, 2, r'求汽車的煞車距離。', r'Find the braking distance of the car.',
       r'$0=20^2+2(-4.0)s$ 1M；$s=%s$ m 1A' % sf(s_), r'$0=20^2+2(-4.0)s$ 1M; $s=%s$ m 1A' % sf(s_), '1M+1A'),
     P(2, 3, r'若汽車以 86.4 %s（即原來速率的 1.2 倍）行駛，並以相同的減速度煞車，預測新的煞車距離，並說明你的理據。' % KMH,
       r'If the car travelled at 86.4 %s (i.e. 1.2 times the original speed) and braked with the same deceleration, predict the new braking distance and give your reasoning.' % KMH,
       r'由 $0=u^2+2as$，煞車距離 $\propto u^2$ 1；新距離 $=1.2^2\times50=%s$ m 1A' % sf(s2),
       r'From $0=u^2+2as$, braking distance $\propto u^2$ 1; new distance $=1.2^2\times50=%s$ m 1A' % sf(s2), '1+1A')]))

# q9 中：船速數據表
ts = [0, 10, 20, 30]; vs = [2.0, 3.5, 5.0, 6.5]
a = (6.5 - 2.0) / 30; s_ = 0.5 * (2.0 + 6.5) * 30; v40 = 2.0 + a * 40
ok(a, 0.15); ok(s_, 127.5); ok(v40, 8.0)
rz = [('時間 $t$ / s', [str(x) for x in ts]), ('速率 $v$ / %s' % MS, ['%.1f' % x for x in vs])]
re_ = [('time $t$ / s', [str(x) for x in ts]), ('speed $v$ / %s' % MS, ['%.1f' % x for x in vs])]
Q.append(sq(U, 2,
    r'一艘渡海小輪離開碼頭後沿直線航行。下表記錄了小輪在不同時間的速率。',
    r'A harbour ferry leaves a pier and sails along a straight line. The table shows its speed at different times.',
    [P(1, 2, r'解釋為何可以認為小輪作勻加速運動。', r'Explain why the ferry can be regarded as moving with uniform acceleration.',
       r'每 10 s 速率都增加 1.5 %s（速度改變率不變）1' % MS, r'The speed increases by 1.5 %s every 10 s (constant rate of change of velocity) 1' % MS, '1'),
     P(2, 2, r'求小輪的加速度。', r'Find the acceleration of the ferry.',
       r'$a=\dfrac{6.5-2.0}{30}$ 1M；$=%s%s$ 1A' % (sf(a), UMS2), r'$a=\dfrac{6.5-2.0}{30}$ 1M; $=%s%s$ 1A' % (sf(a), UMS2), '1M+1A'),
     P(2, 2, r'求小輪由 $t=0$ 至 $t=30$ s 移動的距離。', r'Find the distance travelled by the ferry from $t=0$ to $t=30$ s.',
       r'$s=\frac12(2.0+6.5)(30)$ 1M；$=%s$ m 1A' % sf(s_, 3), r'$s=\frac12(2.0+6.5)(30)$ 1M; $=%s$ m 1A' % sf(s_, 3), '1M+1A'),
     P(1, 1, r'假設小輪保持相同的加速度，預測它在 $t=40$ s 時的速率。', r'Assuming the ferry keeps the same acceleration, predict its speed at $t=40$ s.',
       r'$v=2.0+(0.15)(40)=%s%s$ 1A' % (sf(v40), UMS), r'$v=2.0+(0.15)(40)=%s%s$ 1A' % (sf(v40), UMS), '1A')],
    **tfig(rz, re_, cw=1.2, hw=2.8)))

# q10 中：球滾上斜面再滾回
u, a = 5.0, -2.5
smax = -u * u / (2 * a); tr = -2 * u / a; ok(smax, 5.0); ok(tr, 4.0)
Q.append(sq(U, 2,
    r'一個球在一條很長的光滑斜面底部以 5.0 %s 沿斜面向上滾出，如圖所示。球的加速度大小為 2.5 %s，方向一直沿斜面向下。取沿斜面向上為正。' % (MS, MS2),
    r'A ball is rolled up a long smooth slope from its bottom at 5.0 %s, as shown. The acceleration of the ball has a magnitude of 2.5 %s and always points down the slope. Take up the slope as positive.' % (MS, MS2),
    [P(1, 1, r'寫出 $u$ 和 $a$ 的數值（包括正負號）。', r'Write down the values of $u$ and $a$ (with signs).',
       r'$u=+5.0%s$，$a=-2.5%s$ 1A' % (UMS, UMS2), r'$u=+5.0%s$, $a=-2.5%s$ 1A' % (UMS, UMS2), '1A'),
     P(2, 2, r'求球沿斜面上升的最大距離。', r'Find the maximum distance the ball travels up the slope.',
       r'$0=5.0^2+2(-2.5)s$ 1M；$s=%s$ m 1A' % sf(smax), r'$0=5.0^2+2(-2.5)s$ 1M; $s=%s$ m 1A' % sf(smax), '1M+1A'),
     P(2, 3, r'求球滾回斜面底部所需的總時間。', r'Find the total time for the ball to return to the bottom of the slope.',
       r'回到底部時 $s=0$：$0=5.0t+\frac12(-2.5)t^2$ 1M；$t=%s$ s（$t=0$ 捨去）1A' % sf(tr),
       r'At the bottom $s=0$: $0=5.0t+\frac12(-2.5)t^2$ 1M; $t=%s$ s (reject $t=0$) 1A' % sf(tr), '1M+1A'),
     P(1, 1, r'寫出球回到底部時的速度。', r'State the velocity of the ball when it returns to the bottom.',
       r'$v=5.0+(-2.5)(4.0)=-5.0%s$（沿斜面向下 5.0 %s）1A' % (UMS, MS), r'$v=5.0+(-2.5)(4.0)=-5.0%s$ (5.0 %s down the slope) 1A' % (UMS, MS), '1A')],
    **figs(incline, kind='ball', ang=20, length=6.0, objf=0.12, vel=('5.0 ' + MS, 1))))

# q11 中：跑手選公式
u, v, s_ = 3.0, 7.0, 25.0
a = (v * v - u * u) / (2 * s_); t = 2 * s_ / (u + v); ok(a, 0.8); ok(t, 5.0)
Q.append(sq(U, 2,
    r'一名跑手在直路上以勻加速度跑步，在 25 m 的距離內速率由 3.0 %s 增至 7.0 %s。' % (MS, MS),
    r'A runner runs along a straight road with uniform acceleration. Over a distance of 25 m, her speed increases from 3.0 %s to 7.0 %s.' % (MS, MS),
    [P(1, 2, r'寫出題目沒有給出、而求加速度時亦不需要的物理量，並寫出你會選用的方程。', r'State the quantity that is not given and is not needed in finding the acceleration, and write down the equation you would use.',
       r'時間 $t$；選用 $v^2=u^2+2as$ 1', r'Time $t$; use $v^2=u^2+2as$ 1', '1'),
     P(2, 2, r'求跑手的加速度。', r'Find the acceleration of the runner.',
       r'$7.0^2=3.0^2+2a(25)$ 1M；$a=%s%s$ 1A' % (sf(a), UMS2), r'$7.0^2=3.0^2+2a(25)$ 1M; $a=%s%s$ 1A' % (sf(a), UMS2), '1M+1A'),
     P(2, 2, r'求跑手跑這 25 m 所需的時間。', r'Find the time taken by the runner for the 25 m.',
       r'$25=\frac12(3.0+7.0)t$ 1M；$t=%s$ s 1A' % sf(t), r'$25=\frac12(3.0+7.0)t$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A')]))

# q12 中：電動單車
u, s_, t = 3.0, 54.0, 6.0
a = 2 * (s_ - u * t) / t ** 2; v = u + a * t; ok(a, 2.0); ok(v, 15)
Q.append(sq(U, 2,
    r'一部電動單車以 3.0 %s 經過一個路口後，沿直路作勻加速運動，6.0 s 內前進了 54 m。' % MS,
    r'An electric bicycle passes a junction at 3.0 %s and then moves along a straight road with uniform acceleration, travelling 54 m in 6.0 s.' % MS,
    [P(2, 2, r'求電動單車的加速度。', r'Find the acceleration of the electric bicycle.',
       r'$54=(3.0)(6.0)+\frac12a(6.0)^2$ 1M；$a=%s%s$ 1A' % (sf(a), UMS2), r'$54=(3.0)(6.0)+\frac12a(6.0)^2$ 1M; $a=%s%s$ 1A' % (sf(a), UMS2), '1M+1A'),
     P(2, 2, r'求電動單車在這 6.0 s 末的速率。', r'Find the speed of the electric bicycle at the end of the 6.0 s.',
       r'$v=3.0+(2.0)(6.0)$ 1M；$=%s%s$ 1A' % (sf(v), UMS), r'$v=3.0+(2.0)(6.0)$ 1M; $=%s%s$ 1A' % (sf(v), UMS), '1M+1A'),
     P(1, 2, r'一名學生說電動單車的末速率是 $\dfrac{54}{6.0}=9.0$ %s。解釋他的錯誤。' % MS, r'A student says the final speed of the electric bicycle is $\dfrac{54}{6.0}=9.0$ %s. Explain his mistake.' % MS,
       r'$s/t$ 是這段時間內的平均速度，電動單車在加速，末速率大於平均速度 1', r'$s/t$ is the average velocity over the interval; the bicycle is accelerating, so its final speed is greater than the average velocity 1', '1')]))

# q13 中：單軌車停在路軌盡頭前
u, s_ = 4.0, 20.0
amin = u * u / (2 * s_); t = 2 * s_ / u; ok(amin, 0.4); ok(t, 10)
vr = math.sqrt(u * u - 2 * 0.30 * s_); ok(vr, 2.0)
Q.append(sq(U, 2,
    r'一部主題公園的單軌列車以 4.0 %s 駛近路軌盡頭的緩衝器。列車必須在 20 m 內以勻減速度停下，如圖所示。' % MS,
    r'A theme-park monorail train approaches the buffer at the end of its track at 4.0 %s. It must stop within 20 m with uniform deceleration, as shown.' % MS,
    [P(2, 2, r'求列車所需的最小減速度。', r'Find the minimum deceleration required.',
       r'$0=4.0^2-2a(20)$ 1M；$a=%s%s$ 1A' % (sf(amin), UMS2), r'$0=4.0^2-2a(20)$ 1M; $a=%s%s$ 1A' % (sf(amin), UMS2), '1M+1A'),
     P(2, 2, r'以這個減速度，列車停下需時多久？', r'With this deceleration, how long does the train take to stop?',
       r'$20=\frac12(4.0+0)t$ 1M；$t=%s$ s 1A' % sf(t), r'$20=\frac12(4.0+0)t$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(2, 2, r'若煞車系統只能提供 0.30 %s 的減速度，求列車到達緩衝器時的速率。' % MS2, r'If the brakes can only provide a deceleration of 0.30 %s, find the speed of the train when it reaches the buffer.' % MS2,
       r'$v^2=4.0^2+2(-0.30)(20)$ 1M；$v=%s%s$ 1A' % (sf(vr), UMS), r'$v^2=4.0^2+2(-0.30)(20)$ 1M; $v=%s%s$ 1A' % (sf(vr), UMS), '1M+1A')],
    **figs(road, 9.0, 'tram', objs=[1.3], pts=[('', 8.0)], vels=[(1.3, '4.0 ' + MS, 1)], dims=[(1.3, 8.0, '20 m')], top=2.4)))

# q14 中：煞車距離表
dd = 7.5
ds = [x * x / (2 * dd) for x in (10, 20, 30)]
ok(ds[2], 60)
rz = [('初速 / %s' % MS, ['10', '20', '30']), ('煞車距離 / m', ['', '', ''])]
re_ = [('initial speed / %s' % MS, ['10', '20', '30']), ('braking distance / m', ['', '', ''])]
Q.append(sq(U, 2,
    r'在一項測試中，一部汽車以不同初速在同一路面上煞車，每次的減速度都是 7.5 %s。下表列出三次測試的初速。' % MS2,
    r'In a test, a car brakes from different initial speeds on the same road surface. The deceleration is 7.5 %s each time. The table lists the initial speeds of three tests.' % MS2,
    [P(3, 3, r'計算三次測試的煞車距離。', r'Calculate the braking distances of the three tests.',
       r'$s=\dfrac{u^2}{2(7.5)}$ 1M；$%s$ m、$%s$ m 1A；$%s$ m 1A' % (sf(ds[0], 3), sf(ds[1], 3), sf(ds[2], 3)),
       r'$s=\dfrac{u^2}{2(7.5)}$ 1M; $%s$ m, $%s$ m 1A; $%s$ m 1A' % (sf(ds[0], 3), sf(ds[1], 3), sf(ds[2], 3)), '1M+1A+1A'),
     P(2, 3, r'初速加倍時，煞車距離變為原來的多少倍？用適當的方程解釋。', r'By what factor does the braking distance change when the initial speed is doubled? Explain using a suitable equation.',
       r'4 倍 1；由 $0=u^2+2as$，$s=\dfrac{u^2}{2|a|}\propto u^2$ 1', r'4 times 1; from $0=u^2+2as$, $s=\dfrac{u^2}{2|a|}\propto u^2$ 1', '1+1')],
    **tfig(rz, re_, cw=1.3, hw=3.6)))

# q15 中：推導 s = vt − ½at²
v, t, a = 12.0, 4.0, 2.0
s_ = v * t - 0.5 * a * t * t; u = v - a * t; ok(s_, u * t + 0.5 * a * t * t); ok(s_, 32)
Q.append(sq(U, 2,
    r'一物體沿直線作勻加速運動，初速為 $u$，加速度為 $a$，在時間 $t$ 後的速度為 $v$，位移為 $s$。',
    r'An object moves along a straight line with uniform acceleration $a$ and initial velocity $u$. After time $t$, its velocity is $v$ and its displacement is $s$.',
    [P(2, 3, r'由 $v=u+at$ 及 $s=ut+\frac12at^2$，推導 $s=vt-\frac12at^2$。', r'Starting from $v=u+at$ and $s=ut+\frac12at^2$, derive $s=vt-\frac12at^2$.',
       r'$u=v-at$ 1；代入：$s=(v-at)t+\frac12at^2=vt-\frac12at^2$ 1', r'$u=v-at$ 1; substituting: $s=(v-at)t+\frac12at^2=vt-\frac12at^2$ 1', '1+1'),
     P(2, 2, r'一部電單車以 2.0 %s 的勻加速度沿直路行駛，4.0 s 後速率達到 12 %s。用 (a) 的方程求電單車在這 4.0 s 內移動的距離。' % (MS2, MS),
       r'A motorcycle moves along a straight road with a uniform acceleration of 2.0 %s and reaches 12 %s after 4.0 s. Use the equation in (a) to find the distance travelled in the 4.0 s.' % (MS2, MS),
       r'$s=(12)(4.0)-\frac12(2.0)(4.0)^2$ 1M；$=%s$ m 1A' % sf(s_), r'$s=(12)(4.0)-\frac12(2.0)(4.0)^2$ 1M; $=%s$ m 1A' % sf(s_), '1M+1A'),
     P(1, 2, r'先求電單車的初速，再用另一條方程驗證 (b) 的答案。', r'Find the initial speed of the motorcycle and use another equation to verify the answer to (b).',
       r'$u=12-(2.0)(4.0)=4.0%s$；$s=\frac12(4.0+12)(4.0)=32$ m 1' % UMS, r'$u=12-(2.0)(4.0)=4.0%s$; $s=\frac12(4.0+12)(4.0)=32$ m 1' % UMS, '1')]))

# q16 中：保齡球
u, v, s_ = 8.0, 7.0, 18.0
a = (v * v - u * u) / (2 * s_); t = 2 * s_ / (u + v); stot = u * u / (2 * -a)
ok(t, 2.4); ok(stot, 76.8)
Q.append(sq(U, 2,
    r'一名學生把保齡球以 8.0 %s 沿球道擲出，球沿直線以勻減速度滾動，到達 18 m 外的球瓶時速率為 7.0 %s，如圖所示。取球的運動方向為正。' % (MS, MS),
    r'A student bowls a ball along a lane at 8.0 %s. The ball rolls in a straight line with uniform deceleration and reaches the pins 18 m away at 7.0 %s, as shown. Take the direction of motion of the ball as positive.' % (MS, MS),
    [P(2, 2, r'求球的加速度。', r'Find the acceleration of the ball.',
       r'$7.0^2=8.0^2+2a(18)$ 1M；$a=%s%s$ 1A' % (sf(a, 3), UMS2), r'$7.0^2=8.0^2+2a(18)$ 1M; $a=%s%s$ 1A' % (sf(a, 3), UMS2), '1M+1A'),
     P(2, 2, r'求球由擲出至到達球瓶所需的時間。', r'Find the time taken for the ball to reach the pins.',
       r'$18=\frac12(8.0+7.0)t$ 1M；$t=%s$ s 1A' % sf(t), r'$18=\frac12(8.0+7.0)t$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(2, 2, r'若球道足夠長而沒有球瓶，以相同的加速度，球由擲出至停下共滾動多遠？', r'If the lane were long enough and there were no pins, how far would the ball roll in total before stopping, with the same acceleration?',
       r'$0=8.0^2+2(%s)s$ 1M；$s=%s$ m 1A' % (sf(a, 3), sf(stot, 3)), r'$0=8.0^2+2(%s)s$ 1M; $s=%s$ m 1A' % (sf(a, 3), sf(stot, 3)), '1M+1A')],
    **figs(road, 9.0, 'ball', objs=[1.0], pts=[('', 8.0)], vels=[(1.0, '8.0 ' + MS, 1)], dims=[(1.0, 8.0, '18 m')], top=2.4)))

# q17 難：燈柱
u, d, t1 = 8.0, 25.0, 2.5
a = 2 * (d - u * t1) / t1 ** 2; v2 = u + a * t1; ok(a, 1.6); ok(v2, 12)
t2 = (-v2 + math.sqrt(v2 * v2 + 2 * a * d)) / a
Q.append(sq(U, 3,
    r'一條直路旁有三支燈柱 L$_1$、L$_2$ 和 L$_3$，相鄰兩支相距 25 m。一部汽車以 8.0 %s 經過 L$_1$，之後一直以勻加速度行駛，2.5 s 後經過 L$_2$，如圖所示。' % MS,
    r'Three lamp posts L$_1$, L$_2$ and L$_3$ stand beside a straight road, 25 m apart from each other. A car passes L$_1$ at 8.0 %s and then moves with uniform acceleration, passing L$_2$ 2.5 s later, as shown.' % MS,
    [P(2, 2, r'求汽車的加速度。', r'Find the acceleration of the car.',
       r'$25=(8.0)(2.5)+\frac12a(2.5)^2$ 1M；$a=%s%s$ 1A' % (sf(a), UMS2), r'$25=(8.0)(2.5)+\frac12a(2.5)^2$ 1M; $a=%s%s$ 1A' % (sf(a), UMS2), '1M+1A'),
     P(1, 1, r'求汽車經過 L$_2$ 時的速率。', r'Find the speed of the car at L$_2$.',
       r'$v=8.0+(1.6)(2.5)=%s%s$ 1A' % (sf(v2), UMS), r'$v=8.0+(1.6)(2.5)=%s%s$ 1A' % (sf(v2), UMS), '1A'),
     P(3, 4, r'求汽車由 L$_2$ 行駛至 L$_3$ 所需的時間。', r'Find the time taken for the car to travel from L$_2$ to L$_3$.',
       r'$25=12t+\frac12(1.6)t^2$ 1M；$0.8t^2+12t-25=0$，$t=\dfrac{-12+\sqrt{12^2+4(0.8)(25)}}{2(0.8)}$ 1M；$t=%s$ s 1A' % sf(t2, 3),
       r'$25=12t+\frac12(1.6)t^2$ 1M; $0.8t^2+12t-25=0$, $t=\dfrac{-12+\sqrt{12^2+4(0.8)(25)}}{2(0.8)}$ 1M; $t=%s$ s 1A' % sf(t2, 3), '1M+1M+1A')],
    **figs(road, 9.6, 'car', objs=[1.0], pts=[('L$_1$', 1.0), ('L$_2$', 4.6), ('L$_3$', 8.2)], vels=[(1.0, '8.0 ' + MS, 1)], dims=[(1.0, 4.6, '25 m'), (4.6, 8.2, '25 m')], top=2.4)))

# q18 難：斜面上兩個時刻
u, a, d = 8.0, -2.5, 9.6
disc = math.sqrt(u * u + 2 * a * d)
tA = (u - disc) / (-a); tB = (u + disc) / (-a); ok(tA, 1.6); ok(tB, 4.8)
vA = u + a * tA; vB = u + a * tB; ok(vA, 4.0); ok(vB, -4.0)
Q.append(sq(U, 3,
    r'一個木塊在一條很長的光滑斜面底部以 8.0 %s 沿斜面向上射出。木塊的加速度大小為 2.5 %s，方向一直沿斜面向下。X 點在斜面上，離底部 9.6 m，如圖所示。取沿斜面向上為正。' % (MS, MS2),
    r'A block is projected up a long smooth slope from its bottom at 8.0 %s. The acceleration of the block has a magnitude of 2.5 %s and always points down the slope. Point X is on the slope, 9.6 m from the bottom, as shown. Take up the slope as positive.' % (MS, MS2),
    [P(3, 4, r'求木塊經過 X 點的時刻。', r'Find the times at which the block passes X.',
       r'$9.6=8.0t+\frac12(-2.5)t^2$ 1M；$1.25t^2-8.0t+9.6=0$ 1M；$t=%s$ s 或 $%s$ s 1A' % (sf(tA), sf(tB)),
       r'$9.6=8.0t+\frac12(-2.5)t^2$ 1M; $1.25t^2-8.0t+9.6=0$ 1M; $t=%s$ s or $%s$ s 1A' % (sf(tA), sf(tB)), '1M+1M+1A'),
     P(1, 2, r'解釋為何 (a) 有兩個答案。', r'Explain why there are two answers in (a).',
       r'木塊上升時經過 X 一次，到達最高點後滑回時再經過 X 一次 1', r'The block passes X once on the way up and again on the way down after reaching its highest point 1', '1'),
     P(2, 2, r'求木塊在這兩個時刻的速度。', r'Find the velocities of the block at these two times.',
       r'$v=8.0-2.5(1.6)=+%s%s$ 1A；$v=8.0-2.5(4.8)=%s%s$ 1A' % (sf(vA), UMS, sf(vB), UMS),
       r'$v=8.0-2.5(1.6)=+%s%s$ 1A; $v=8.0-2.5(4.8)=%s%s$ 1A' % (sf(vA), UMS, sf(vB), UMS), '1A+1A')],
    **figs(incline, kind='block', ang=20, length=6.5, objf=0.1, vel=('8.0 ' + MS, 1), mark=('X', 0.7))))

# q19 難：剎車痕
s_, a = 32.0, 8.0
u = math.sqrt(2 * a * s_); uk = u * 3.6
Q.append(sq(U, 3,
    r'一宗交通意外中，一部汽車煞車時在路面留下 32 m 長的直線剎車痕，最後停下。警方測試得知汽車在該路面上煞車時的減速度為 8.0 %s。該路段的車速限制為 70 %s。' % (MS2, KMH),
    r'In a traffic accident, a car leaves a straight skid mark 32 m long on the road when braking and finally stops. Police tests show that the deceleration of the car when braking on this road surface is 8.0 %s. The speed limit of the road is 70 %s.' % (MS2, KMH),
    [P(2, 2, r'求汽車開始煞車時的速率。', r'Find the speed of the car when braking started.',
       r'$0=u^2+2(-8.0)(32)$ 1M；$u=%s%s$ 1A' % (sf(u, 3), UMS), r'$0=u^2+2(-8.0)(32)$ 1M; $u=%s%s$ 1A' % (sf(u, 3), UMS), '1M+1A'),
     P(2, 2, r'汽車有否超速？通過計算加以說明。', r'Was the car speeding? Support your answer by calculation.',
       r'$%s\times3.6=%s$ %s 1M；大於 70 %s，所以超速 1A' % (sf(u, 3), sf(uk, 3), KMH, KMH),
       r'$%s\times3.6=%s$ %s 1M; greater than 70 %s, so it was speeding 1A' % (sf(u, 3), sf(uk, 3), KMH, KMH), '1M+1A'),
     P(1, 2, r'若當時路面濕滑，以相同初速煞車，剎車痕會較長還是較短？解釋你的答案。', r'If the road had been wet, would the skid mark be longer or shorter for the same initial speed? Explain your answer.',
       r'較長：濕滑路面的減速度較小，由 $s=\dfrac{u^2}{2|a|}$，煞車距離較長 1', r'Longer: the deceleration on a wet road is smaller, and $s=\dfrac{u^2}{2|a|}$ gives a longer braking distance 1', '1')]))

# q20 難：連續兩段相等時間
s1, s2, T = 30.0, 50.0, 4.0
a = (s2 - s1) / T ** 2; u = (s1 - 0.5 * a * T * T) / T; ok(a, 1.25); ok(u, 5.0)
v8 = u + a * 2 * T; ok(v8, 15)
Q.append(sq(U, 3,
    r'一部賽車沿直線賽道作勻加速運動。在連續兩段各 4.0 s 的時間內，賽車分別移動了 30 m 和 50 m。',
    r'A racing car moves along a straight track with uniform acceleration. In two successive intervals of 4.0 s each, it travels 30 m and 50 m respectively.',
    [P(4, 5, r'求賽車在第一段時間開始時的速率 $u$ 及賽車的加速度 $a$。', r'Find the speed $u$ of the car at the start of the first interval and its acceleration $a$.',
       r'首 4.0 s：$30=4.0u+\frac12a(4.0)^2=4.0u+8a$ 1M；首 8.0 s：$80=8.0u+\frac12a(8.0)^2=8.0u+32a$ 1M；解得 $a=%s%s$ 1A，$u=%s%s$ 1A' % (sf(a, 3), UMS2, sf(u), UMS),
       r'First 4.0 s: $30=4.0u+\frac12a(4.0)^2=4.0u+8a$ 1M; first 8.0 s: $80=8.0u+\frac12a(8.0)^2=8.0u+32a$ 1M; solving, $a=%s%s$ 1A, $u=%s%s$ 1A' % (sf(a, 3), UMS2, sf(u), UMS), '1M+1M+1A+1A'),
     P(1, 1, r'求賽車在第二段時間結束時的速率。', r'Find the speed of the car at the end of the second interval.',
       r'$v=5.0+(1.25)(8.0)=%s%s$ 1A' % (sf(v8), UMS), r'$v=5.0+(1.25)(8.0)=%s%s$ 1A' % (sf(v8), UMS), '1A')]))

# =====================================================================
# 勻加速運動方程 S（13）
# =====================================================================
v = 0.60 * 5.0; ok(v, 3.0)
Q.append(s(U, 1, 2, 2,
    r'一名滑板手由靜止開始，以 0.60 %s 的勻加速度沿直路滑行 5.0 s。求他在 5.0 s 末的速率。' % MS2,
    r'A skateboarder starts from rest and moves along a straight path with a uniform acceleration of 0.60 %s for 5.0 s. Find his speed at the end of the 5.0 s.' % MS2,
    r'$v=u+at=0+(0.60)(5.0)$ 1M；$=%s%s$ 1A' % (sf(v), UMS), r'$v=u+at=0+(0.60)(5.0)$ 1M; $=%s%s$ 1A' % (sf(v), UMS)))

s_ = 0.5 * (20 + 60) * 8.0; ok(s_, 320)
Q.append(s(U, 1, 2, 2,
    r'一部賽車沿直線賽道以勻加速度行駛，在 8.0 s 內速率由 20 %s 增至 60 %s。求賽車在這段時間內移動的距離。' % (MS, MS),
    r'A racing car moves along a straight track with uniform acceleration. Its speed increases from 20 %s to 60 %s in 8.0 s. Find the distance travelled in this time.' % (MS, MS),
    r'$s=\frac12(u+v)t=\frac12(20+60)(8.0)$ 1M；$=%s$ m 1A' % sf(s_, 3), r'$s=\frac12(u+v)t=\frac12(20+60)(8.0)$ 1M; $=%s$ m 1A' % sf(s_, 3)))

s_ = 9.0 ** 2 / (2 * 0.90); ok(s_, 45)
Q.append(s(U, 1, 2, 3,
    r'一名單車手由靜止開始，以 0.90 %s 的勻加速度沿直路行駛，直至速率達到 9.0 %s。求單車手在這段時間內行駛的距離。' % (MS2, MS),
    r'A cyclist starts from rest and rides along a straight road with a uniform acceleration of 0.90 %s until the speed reaches 9.0 %s. Find the distance travelled during this time.' % (MS2, MS),
    r'$v^2=u^2+2as\Rightarrow 9.0^2=0+2(0.90)s$ 1M；$s=%s$ m 1A' % sf(s_), r'$v^2=u^2+2as\Rightarrow 9.0^2=0+2(0.90)s$ 1M; $s=%s$ m 1A' % sf(s_)))

s_ = 0.40 * 2.0 + 0.5 * 0.30 * 4.0; ok(s_, 1.4)
Q.append(s(U, 1, 2, 3,
    r'一部手推車在氣墊導軌上以 0.40 %s 開始，以 0.30 %s 的勻加速度沿直線運動 2.0 s。求手推車在這 2.0 s 內移動的距離。' % (MS, MS2),
    r'A glider on an air track starts at 0.40 %s and moves along a straight line with a uniform acceleration of 0.30 %s for 2.0 s. Find the distance travelled in the 2.0 s.' % (MS, MS2),
    r'$s=ut+\frac12at^2=(0.40)(2.0)+\frac12(0.30)(2.0)^2$ 1M；$=%s$ m 1A' % sf(s_, 3),
    r'$s=ut+\frac12at^2=(0.40)(2.0)+\frac12(0.30)(2.0)^2$ 1M; $=%s$ m 1A' % sf(s_, 3)))

a = -15.0 ** 2 / (2 * 45); ok(a, -2.5)
Q.append(s(U, 2, 2, 3,
    r'一部雙層巴士以 15 %s 沿直路行駛，司機煞車後巴士以勻減速度前進了 45 m 停下。取運動方向為正，求巴士的加速度。' % MS,
    r'A double-decker bus travels along a straight road at 15 %s. After the driver brakes, the bus travels 45 m with uniform deceleration and stops. Taking the direction of motion as positive, find the acceleration of the bus.' % MS,
    r'$0=15^2+2a(45)$ 1M；$a=%s%s$ 1A' % (sf(a), UMS2), r'$0=15^2+2a(45)$ 1M; $a=%s%s$ 1A' % (sf(a), UMS2)))

a = 2 * 400 / 40.0 ** 2; v = a * 40; ok(a, 0.5); ok(v, 20)
Q.append(s(U, 2, 3, 3,
    r'一列火車由靜止開出，以勻加速度沿直路軌行駛，40 s 內移動了 400 m。求 (i) 火車的加速度；(ii) 火車在 40 s 末的速率。',
    r'A train starts from rest and moves along a straight track with uniform acceleration, travelling 400 m in 40 s. Find (i) the acceleration of the train; (ii) its speed at the end of the 40 s.',
    r'(i) $400=\frac12a(40)^2$ 1M；$a=%s%s$ 1A　(ii) $v=(0.50)(40)=%s%s$ 1A' % (sf(a), UMS2, sf(v), UMS),
    r'(i) $400=\frac12a(40)^2$ 1M; $a=%s%s$ 1A　(ii) $v=(0.50)(40)=%s%s$ 1A' % (sf(a), UMS2, sf(v), UMS)))

t = 2 * 4.5 / 3.0; ok(t, 3.0)
Q.append(s(U, 2, 2, 3,
    r'一個高爾夫球以 3.0 %s 在果嶺上沿直線滾動，以勻減速度滾了 4.5 m 後停下。求球由該刻至停下所需的時間。' % MS,
    r'A golf ball rolls in a straight line on a green at 3.0 %s and stops after rolling 4.5 m with uniform deceleration. Find the time taken for the ball to stop.' % MS,
    r'$s=\frac12(u+v)t\Rightarrow 4.5=\frac12(3.0+0)t$ 1M；$t=%s$ s 1A' % sf(t), r'$s=\frac12(u+v)t\Rightarrow 4.5=\frac12(3.0+0)t$ 1M; $t=%s$ s 1A' % sf(t)))

u = 54 / 3.6; s_ = u * 4.0 + 0.5 * 1.5 * 16; ok(s_, 72)
Q.append(s(U, 2, 3, 3,
    r'一部汽車以 54 %s 沿直路行駛，然後以 1.5 %s 的勻加速度加速 4.0 s。求汽車在這 4.0 s 內移動的距離。' % (KMH, MS2),
    r'A car travels along a straight road at 54 %s and then accelerates uniformly at 1.5 %s for 4.0 s. Find the distance travelled in the 4.0 s.' % (KMH, MS2),
    r'$u=54\div3.6=15%s$ 1M；$s=(15)(4.0)+\frac12(1.5)(4.0)^2$ 1M；$=%s$ m 1A' % (UMS, sf(s_)),
    r'$u=54\div3.6=15%s$ 1M; $s=(15)(4.0)+\frac12(1.5)(4.0)^2$ 1M; $=%s$ m 1A' % (UMS, sf(s_))))

v = math.sqrt(144 - 2 * 0.80 * 50); ok(v, 8.0)
Q.append(s(U, 2, 2, 3,
    r'一艘快艇以 12 %s 沿直線航行，然後以 0.80 %s 的勻減速度減速。求快艇減速後前進了 50 m 時的速率。' % (MS, MS2),
    r'A speedboat sails along a straight line at 12 %s and then slows down with a uniform deceleration of 0.80 %s. Find its speed after it has travelled 50 m while slowing down.' % (MS, MS2),
    r'$v^2=12^2+2(-0.80)(50)$ 1M；$v=%s%s$ 1A' % (sf(v), UMS), r'$v^2=12^2+2(-0.80)(50)$ 1M; $v=%s%s$ 1A' % (sf(v), UMS)))

s_ = -3.0 * 2.0 + 0.5 * -2.0 * 4.0; ok(s_, -10)
Q.append(s(U, 2, 2, 3,
    r'取向右為正。一部玩具車在 $t=0$ 時的速度為 $-3.0$ %s，加速度恆為 $-2.0$ %s。求玩具車由 $t=0$ 至 $t=2.0$ s 的位移，並寫出其方向。' % (MS, MS2),
    r'Take rightwards as positive. A toy car has a velocity of $-3.0$ %s at $t=0$ and a constant acceleration of $-2.0$ %s. Find its displacement from $t=0$ to $t=2.0$ s and state its direction.' % (MS, MS2),
    r'$s=(-3.0)(2.0)+\frac12(-2.0)(2.0)^2$ 1M；$=%s$ m，即向左 10 m 1A' % sf(s_), r'$s=(-3.0)(2.0)+\frac12(-2.0)(2.0)^2$ 1M; $=%s$ m, i.e. 10 m to the left 1A' % sf(s_)))

tst = 20 / 4.0; s_ = 20 * 20 / (2 * 4.0); ok(tst, 5.0); ok(s_, 50)
Q.append(s(U, 3, 3, 4,
    r'一部汽車以 20 %s 沿直路行駛，司機煞車後汽車以 4.0 %s 的勻減速度停下（停下後不再移動）。求汽車在開始煞車後 6.0 s 內移動的距離。' % (MS, MS2),
    r'A car travels along a straight road at 20 %s. After the driver brakes, the car stops with a uniform deceleration of 4.0 %s (and stays at rest after stopping). Find the distance travelled by the car in the 6.0 s after braking starts.' % (MS, MS2),
    r'停下所需時間 $t=\dfrac{20}{4.0}=5.0$ s $<6.0$ s 1M；所以距離 $=\dfrac{20^2}{2(4.0)}$ 1M；$=%s$ m（不是代入 $t=6.0$ s 所得的 48 m）1A' % sf(s_),
    r'Stopping time $t=\dfrac{20}{4.0}=5.0$ s $<6.0$ s 1M; so the distance $=\dfrac{20^2}{2(4.0)}$ 1M; $=%s$ m (not the 48 m from substituting $t=6.0$ s) 1A' % sf(s_)))
ok(20 * 6 - 0.5 * 4 * 36, 48)

t = (-2.0 + math.sqrt(4 + 2 * 3.0 * 12)) / 3.0
Q.append(s(U, 3, 3, 4,
    r'一物體以 2.0 %s 的初速沿直線運動，加速度為 3.0 %s（與運動方向相同）。求物體移動 12 m 所需的時間。' % (MS, MS2),
    r'An object moves along a straight line with an initial velocity of 2.0 %s and an acceleration of 3.0 %s (in the direction of motion). Find the time it takes to travel 12 m.' % (MS, MS2),
    r'$12=2.0t+\frac12(3.0)t^2$ 1M；$1.5t^2+2.0t-12=0$，$t=\dfrac{-2.0+\sqrt{2.0^2+4(1.5)(12)}}{2(1.5)}$ 1M；$t=%s$ s 1A' % sf(t, 3),
    r'$12=2.0t+\frac12(3.0)t^2$ 1M; $1.5t^2+2.0t-12=0$, $t=\dfrac{-2.0+\sqrt{2.0^2+4(1.5)(12)}}{2(1.5)}$ 1M; $t=%s$ s 1A' % sf(t, 3)))

u = 2 * 36 / 4.0 - 12; a = (12 - u) / 4.0; ok(u, 6.0); ok(a, 1.5)
Q.append(s(U, 3, 3, 4,
    r'一部電動車沿直路作勻加速運動，4.0 s 內移動了 36 m，這段時間結束時速率為 12 %s。求電動車的加速度。' % MS,
    r'An electric car moves along a straight road with uniform acceleration. It travels 36 m in 4.0 s and its speed at the end of this time is 12 %s. Find the acceleration of the car.' % MS,
    r'$36=\frac12(u+12)(4.0)$ 1M；$u=%s%s$ 1M；$a=\dfrac{12-6.0}{4.0}=%s%s$ 1A' % (sf(u), UMS, sf(a), UMS2),
    r'$36=\frac12(u+12)(4.0)$ 1M; $u=%s%s$ 1M; $a=\dfrac{12-6.0}{4.0}=%s%s$ 1A' % (sf(u), UMS, sf(a), UMS2)))


# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4
            m = sum(p['marks'] for p in q['parts']); assert 2 <= m <= 8, m
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    from collections import Counter
    k = Counter((q['topic'], q['kind']) for q in Q)
    assert k == Counter({('acc', 'MC'): 17, ('acc', 'SQ'): 10, ('acc', 'S'): 7,
                         ('suvat', 'MC'): 33, ('suvat', 'SQ'): 20, ('suvat', 'S'): 13}), k
    d = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and d[1] == 30 and d[2] == 50 and d[3] == 20, d
    let = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(let.values()) - min(let.values()) <= 2, let


_selfcheck()

if __name__ == '__main__':
    from collections import Counter
    print(len(Q), Counter(q['diff'] for q in Q), Counter(q['answer'] for q in Q if q['kind'] == 'MC'),
          sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))
