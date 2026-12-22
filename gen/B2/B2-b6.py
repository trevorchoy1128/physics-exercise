# B2 新題（批次 B2-b6）：兩段運動及追及（two）、量度加速度及 g 的實驗（exp）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math

TOPICS = {'two': {'zh': '兩段運動及追及', 'en': 'Two-stage motion and chasing'},
          'exp': {'zh': '量度加速度及 g 的實驗', 'en': 'Measuring acceleration and g'}}
G = 9.81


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


def g(x):
    """不捨入的簡潔寫法（只用於題目給定的整齊數據）。"""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
mMS = r'\text{ m s}^{-1}'
mMS2 = r'\text{ m s}^{-2}'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'
DIMA = r'{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}'


def dimh(x1, x2, y, lab, pos='below', tick=0.18):
    return (r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (DIMA, x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,%.2f) (%.3f,%.3f) -- ++(0,%.2f);' % (x1, y - tick, 2 * tick, x2, y - tick, 2 * tick))


def graph(series, X, Y, xt, yt, W=6.0, H=3.4, xlab=r'$t$ / s', ylab=r'$v$ / m s$^{-1}$', guides=(), extra='', pts=()):
    """線圖。series=[(點列, 樣式, 標籤, (x, y), 方位)]；xt/yt=[(值, 文字)]；guides=[(x, y)] 畫虛線到兩軸。"""
    sx, sy = W / X, H / Y
    P = lambda x, y: (x * sx, y * sy)
    b = PIC
    b += r'\draw[%s] (0,0) -- (%.2f,0) node[right] {%s};' % (AR, W + 0.45, xlab)
    b += r'\draw[%s] (0,0) -- (0,%.2f) node[above] {%s};' % (AR, H + 0.45, ylab)
    b += r'\node[below left,inner sep=2pt] at (0,0) {0};'
    for v, lab in xt:
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,inner sep=2pt] {%s};' % (v * sx, v * sx, lab)
    for v, lab in yt:
        b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,inner sep=2pt] {%s};' % (v * sy, v * sy, lab)
    for x, y in guides:
        b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (x * sx, x * sx, y * sy, y * sy)
    for s in series:
        p, sty = s[0], s[1]
        b += r'\draw[%s] ' % sty + ' -- '.join('(%.3f,%.3f)' % P(*q) for q in p) + ';'
        if len(s) > 2 and s[2]:
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (s[4], s[3][0] * sx, s[3][1] * sy, s[2])
    for x, y in pts:
        b += r'\draw (%.3f,%.3f) +(-0.07,-0.07) -- +(0.07,0.07) +(-0.07,0.07) -- +(0.07,-0.07);' % (x * sx, y * sy)
    return b + extra + END


def table(rows, hw=2.6, cw=1.35, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格（每行一個物理量）。"""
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


TLAB = {'zh': {'dir': '紙帶移動方向', 'first': '首點'}, 'en': {'dir': 'direction of motion of tape', 'first': 'first dot'}}


def tape(L, xs, k=1.0, marks=(), dims=(), first=True):
    """紙帶：xs=點的位置（cm）；k=每 cm 的圖長；marks=畫分段線的點序號；dims=[(i, j, 文字)] 在下方標點 i 至 j 的距離。"""
    X = [x * k for x in xs]
    x0, x1 = X[0] - 0.5, X[-1] + 0.5
    b = PIC + r'\fill[gray!8] (%.3f,0) rectangle (%.3f,0.7); \draw (%.3f,0) -- (%.3f,0) (%.3f,0.7) -- (%.3f,0.7);' % (x0, x1, x0, x1, x0, x1)
    b += r'\draw[decorate,decoration={zigzag,segment length=2mm,amplitude=0.6mm}] (%.3f,0) -- (%.3f,0.7) (%.3f,0) -- (%.3f,0.7);' % (x0, x0, x1, x1)
    for x in X:
        b += r'\fill (%.3f,0.35) circle (1.5pt);' % x
    for i in marks:
        b += r'\draw[gray] (%.3f,-0.12) -- (%.3f,0.82);' % (X[i], X[i])
    lev = 0
    for i, j, lab in dims:
        b += dimh(X[i], X[j], -0.45, r'{\footnotesize %s}' % lab)
    if first:
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,1.25) node[above,inner sep=1pt,font=\footnotesize] {%s} -- (%.3f,0.45);' % (X[0], TLAB[L]['first'], X[0])
    return b + END


RLAB = {'zh': {'car': '汽車', 'obs': '障礙物', 'line': '停車線', 'bus': '巴士', 'truck': '貨車', 'mb': '電單車', 'cyc': '單車'},
        'en': {'car': 'car', 'obs': 'obstacle', 'line': 'stop line', 'bus': 'bus', 'truck': 'lorry', 'mb': 'motorcycle', 'cyc': 'bicycle'}}


def car(x, lab, w=1.1, y=0.12, v=None):
    """車（向右行駛），x 為車頭位置；v=速度文字（在車頂畫箭咀）。"""
    b = r'\draw[thick,fill=white,rounded corners=2pt] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w, y + 0.12, x, y + 0.75)
    b += r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.11) (%.3f,%.3f) circle (0.11);' % (x - w + 0.25, y + 0.12, x - 0.25, y + 0.12)
    b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (x - w / 2, y + 0.46, lab)
    if v:
        b += r'\draw[%s,thick] (%.3f,%.3f) -- ++(0.9,0) node[right,inner sep=2pt] {%s};' % (AR, x - w / 2 - 0.1, y + 1.05, v)
    return b


def road(L, x0, x1, items, dims=(), obs=None, line=None, obs_lab=None):
    """直路（側視）：items 為已組好的 car() 字串；dims=[(x1,x2,文字)] 畫在路下；obs=x 障礙物；line=x 停車線。"""
    t = RLAB[L]
    b = PIC + r'\draw[line width=1pt] (%.2f,0) -- (%.2f,0);' % (x0, x1) + ''.join(items)
    if obs is not None:
        b += r'\draw[thick,fill=gray!45] (%.3f,0) rectangle (%.3f,0.9); \node[above,inner sep=2pt] at (%.3f,0.9) {%s};' % (obs, obs + 0.4, obs + 0.2, obs_lab[L] if obs_lab else t['obs'])
    if line is not None:
        b += r'\draw[line width=2pt] (%.3f,-0.05) -- (%.3f,0.35); \node[above,inner sep=2pt] at (%.3f,0.35) {%s};' % (line, line, line, t['line'])
    for k, (a1, a2, lab) in enumerate(dims):
        b += dimh(a1, a2, -0.45 - 0.6 * k, lab)
    return b + END


GLAB = {'zh': {'g1': '光閘 1', 'g2': '光閘 2', 'g': '光閘', 'card': '卡', 'tr': '手推車', 'log': '數據記錄器', 'run': '跑道'},
        'en': {'g1': 'light gate 1', 'g2': 'light gate 2', 'g': 'light gate', 'card': 'card', 'tr': 'trolley', 'log': 'data logger', 'run': 'runway'}}


def lightgate(L, gates=2, card=None, sep=None):
    """斜跑道上的手推車通過光閘（不按比例）。card=卡長度文字；sep=兩光閘距離文字。"""
    t = GLAB[L]
    ang = 8
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    T = lambda u, h=0.0: (u * c + h * s_, -u * s_ + h * c + 1.4)
    q = lambda u, h: '(%.3f,%.3f)' % T(u, h)
    b = PIC
    p0, p1 = T(0), T(9.4)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (p0 + p1)
    b += r'\draw (%.3f,%.3f) -- (%.3f,0.05) -- (%.3f,0.05);' % (p0[0], p0[1], p0[0], p1[0])
    b += r'\node[below,inner sep=3pt] at (%.3f,0.05) {%s};' % ((p0[0] + p1[0]) / 2, t['run'])
    # 手推車及卡
    b += r'\draw[thick,fill=white] %s -- %s -- %s -- %s -- cycle;' % (q(0.5, 0.18), q(2.4, 0.18), q(2.4, 0.70), q(0.5, 0.70))
    b += r'\draw[fill=white] %s circle (0.13) %s circle (0.13);' % (q(0.8, 0.13), q(2.1, 0.13))
    b += r'\fill[gray!60] %s -- %s -- %s -- %s -- cycle;' % (q(1.15, 0.70), q(1.75, 0.70), q(1.75, 1.15), q(1.15, 1.15))
    b += r'\node[font=\footnotesize] at %s {%s};' % (q(1.45, 0.44), t['tr'])
    b += r'\node[left,inner sep=2pt,font=\footnotesize] at %s {%s};' % (q(1.12, 0.95), t['card'])
    if card:
        b += r'\draw[gray] %s -- %s %s -- %s;' % (q(1.15, 1.18), q(1.15, 1.42), q(1.75, 1.18), q(1.75, 1.42))
        b += r'\draw[%s] %s -- %s;' % (DIMA, q(1.15, 1.35), q(1.75, 1.35))
        b += r'\node[above,inner sep=2pt,font=\footnotesize] at %s {%s};' % (q(1.45, 1.42), card)
    us = [4.6, 7.6] if gates == 2 else [5.8]
    labs = [t['g1'], t['g2']] if gates == 2 else [t['g']]
    tops = []
    for u, lab in zip(us, labs):
        x, y = T(u)
        b += r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.08, y - 0.02, x + 0.08, y + 1.75)
        b += r'\fill (%.3f,%.3f) circle (1.6pt);' % (x, y + 0.95)
        b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x, y + 1.75, lab)
        tops.append(y + 1.75)
    if gates == 2 and sep:
        yy = max(tops) + 0.75
        x1, x2 = T(us[0])[0], T(us[1])[0]
        b += r'\draw[gray,densely dotted] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, tops[0] + 0.45, x1, yy + 0.1, x2, tops[1] + 0.45, x2, yy + 0.1)
        b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,inner sep=2pt] {%s};' % (DIMA, x1, yy, x2, yy, sep)
    return b + END


def strobe(L, ys, scale=0.06, top=0, bottom=None, step=10, r=0.13):
    """頻閃照片：直立米尺（0 在頂，cm），球的位置 ys（cm）。"""
    bottom = bottom if bottom is not None else (int(max(ys) / step) + 1) * step
    yy = lambda v: -(v - top) * scale
    b = PIC + r'\draw[fill=gray!8] (0,%.3f) rectangle (0.45,%.3f);' % (yy(top) + 0.15, yy(bottom) - 0.15)
    v = top
    while v <= bottom + 1e-9:
        b += r'\draw (0.45,%.3f) -- (0.25,%.3f); \node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (yy(v), yy(v), yy(v), g(v))
        v += step
    v = top
    while v <= bottom + 1e-9:
        b += r'\draw (0.45,%.3f) -- (0.36,%.3f);' % (yy(v), yy(v))
        v += step / 5
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (0.22,%.3f) {cm};' % (yy(top) + 0.15)
    for y in ys:
        b += r'\draw[fill=gray!50] (1.05,%.3f) circle (%.2f); \draw[gray,densely dotted] (0.45,%.3f) -- (0.92,%.3f);' % (yy(y), r, yy(y), yy(y))
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []


def mc(topic, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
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


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# MC：兩段運動及追及（two）33 題
# =====================================================================
T = 'two'

# T-MC1 易：思考距離
u, tr = 25.0, 0.60
d = u * tr
Q.append(mc(T, 1,
    r'一名司機以 25 %s 沿直路駕駛，他的反應時間為 0.60 s。在反應時間內，汽車移動了多遠？' % MS,
    r'A driver is driving along a straight road at 25 %s. His reaction time is 0.60 s. How far does the car travel during the reaction time?' % MS,
    sf(d, 2) + ' m', [sf(u / tr, 3) + ' m', sf(d / 2, 2) + ' m', sf(u * tr ** 2, 2) + ' m'], 'A',
    r'反應時間內汽車仍以原速勻速行駛：思考距離 $=ut=25\times0.60=%s$ m。B：$u\div t$；C：誤用 $\frac12 ut$（以為汽車在減速）；D：誤把 $t$ 平方。' % sf(d, 2),
    r'During the reaction time the car still moves at its original speed: thinking distance $=ut=25\times0.60=%s$ m. B: $u\div t$; C: $\frac12 ut$ used (as if the car were slowing down); D: $t$ wrongly squared.' % sf(d, 2)))

# T-MC2 易：剎車距離
u, a = 18.0, 4.5
d = u ** 2 / (2 * a)
Q.append(mc(T, 1,
    r'一輛貨車以 18 %s 行駛，司機剎車後貨車以 4.5 %s 的勻減速度停下。貨車的剎車距離是多少？' % (MS, MS2),
    r'A lorry is moving at 18 %s. After the brakes are applied, the lorry stops with a uniform deceleration of 4.5 %s. What is the braking distance of the lorry?' % (MS, MS2),
    sf(d, 2) + ' m', [sf(u ** 2 / a, 2) + ' m', sf(u / a, 2) + ' m', sf(u ** 2 / (4 * a), 2) + ' m'], 'C',
    r'$v^2=u^2+2as$：$0=18^2+2(-4.5)s$，$s=\dfrac{18^2}{2\times4.5}=%s$ m。A：漏了 2；B：$u\div a$ 是剎車時間（4.0 s），不是距離；D：多除了 2。' % sf(d, 2),
    r'$v^2=u^2+2as$: $0=18^2+2(-4.5)s$, $s=\dfrac{18^2}{2\times4.5}=%s$ m. A: the factor 2 omitted; B: $u\div a$ is the braking time (4.0 s), not a distance; D: divided by 2 once too often.' % sf(d, 2)))

# T-MC3 易：停車距離
u, tr, a = 15.0, 0.70, 6.0
d1, d2 = u * tr, u ** 2 / (2 * a)
Q.append(mc(T, 1,
    r'一名司機以 15 %s 駕駛，看見前方有危險。他的反應時間為 0.70 s，剎車後汽車的減速度為 6.0 %s。汽車的停車距離是多少？' % (MS, MS2),
    r'A driver driving at 15 %s sees a hazard ahead. His reaction time is 0.70 s and the deceleration of the car after braking is 6.0 %s. What is the stopping distance of the car?' % (MS, MS2),
    sf(d1 + d2, 3) + ' m', [sf(d2, 3) + ' m', sf(d1, 3) + ' m', sf(d1 + 2 * d2, 3) + ' m'], 'D',
    r'思考距離 $=15\times0.70=%s$ m；剎車距離 $=\dfrac{15^2}{2\times6.0}=%s$ m；停車距離 $=%s$ m。A：只計剎車距離；B：只計思考距離；C：剎車距離漏了 2。' % (sf(d1, 3), sf(d2, 4), sf(d1 + d2, 3)),
    r'Thinking distance $=15\times0.70=%s$ m; braking distance $=\dfrac{15^2}{2\times6.0}=%s$ m; stopping distance $=%s$ m. A: braking distance only; B: thinking distance only; C: factor 2 omitted in the braking distance.' % (sf(d1, 3), sf(d2, 4), sf(d1 + d2, 3))))

# T-MC4 易：判斷剎車距離的因素
Q.append(mc(T, 1,
    r'下列哪些因素會令汽車的\textbf{剎車距離}增加？\\(1) 路面濕滑\\(2) 司機疲倦\\(3) 汽車的初速率較高',
    r'Which of the following would increase the \textbf{braking distance} of a car?\\(1) a wet and slippery road\\(2) a tired driver\\(3) a higher initial speed of the car',
    st('13'), [st('12'), st('23'), st('123')], 'B',
    r'剎車距離 $=\dfrac{u^2}{2a}$。(1) 路面濕滑令減速度 $a$ 減小，剎車距離增加。(3) $u$ 較大，剎車距離增加。(2) 司機疲倦只令反應時間增加，影響的是思考距離，不是剎車距離。',
    r'Braking distance $=\dfrac{u^2}{2a}$. (1) A slippery road reduces the deceleration $a$, so the braking distance increases. (3) A larger $u$ increases it. (2) A tired driver has a longer reaction time, which affects the thinking distance, not the braking distance.'))

# T-MC5 易：速率加倍
Q.append(mc(T, 1,
    r'一輛汽車剎車時的減速度保持不變。若汽車的初速率加倍，它的剎車距離會變為原來的多少倍？',
    r'The deceleration of a car during braking is constant. If the initial speed of the car is doubled, the braking distance becomes how many times the original?',
    ('4 倍', '4 times'), [('2 倍', '2 times'), ('$\\sqrt{2}$ 倍', '$\\sqrt{2}$ times'), ('不變', 'unchanged')], 'A',
    r'剎車距離 $s=\dfrac{u^2}{2a}\propto u^2$，$u$ 加倍，$s$ 變為 $2^2=4$ 倍。B：誤以為 $s\propto u$（思考距離才與 $u$ 成正比）；C：比例倒轉成平方根。',
    r'Braking distance $s=\dfrac{u^2}{2a}\propto u^2$; doubling $u$ makes $s$ $2^2=4$ times. B: $s\propto u$ wrongly assumed (only the thinking distance is proportional to $u$); C: square root used instead of square.'))

# T-MC6 易：先加速後勻速
a, t1, t2 = 1.5, 8.0, 12.0
v = a * t1
d = 0.5 * a * t1 ** 2 + v * t2
Q.append(mc(T, 1,
    r'一部電動車由靜止開始以 1.5 %s 的勻加速度沿直路行駛 8.0 s，然後以所達到的速率勻速再行駛 12 s。電動車在這 20 s 內共移動了多遠？' % MS2,
    r'An electric car starts from rest and moves along a straight road with a uniform acceleration of 1.5 %s for 8.0 s. It then moves at the speed reached for another 12 s. How far does the car travel in these 20 s?' % MS2,
    sf(d, 3) + ' m', [sf(a * t1 ** 2 + v * t2, 3) + ' m', sf(v * t2, 3) + ' m', sf(0.5 * a * 20 ** 2, 3) + ' m'], 'C',
    r'第一段：$v=at=1.5\times8.0=%s$ %s，$s_1=\frac12(1.5)(8.0)^2=%s$ m；第二段：$s_2=12\times12=%s$ m；共 $%s$ m。A：$s_1$ 漏了 $\frac12$；B：只計第二段；D：誤以為整整 20 s 都在加速。' % (sf(v, 2), MS, sf(0.5 * a * t1 ** 2, 2), sf(v * t2, 3), sf(d, 3)),
    r'Stage 1: $v=at=1.5\times8.0=%s$ %s, $s_1=\frac12(1.5)(8.0)^2=%s$ m; stage 2: $s_2=12\times12=%s$ m; total $%s$ m. A: $\frac12$ omitted in $s_1$; B: stage 2 only; D: accelerating for the whole 20 s wrongly assumed.' % (sf(v, 2), MS, sf(0.5 * a * t1 ** 2, 2), sf(v * t2, 3), sf(d, 3))))

# T-MC7 易：前段末速度 = 後段初速度
u, a1, t1, a2 = 4.0, 0.50, 20.0, 0.70
v = u + a1 * t1
t2 = v / a2
Q.append(mc(T, 1,
    r'一列火車以 4.0 %s 經過一個訊號站，隨即以 0.50 %s 的勻加速度行駛 20 s，然後以 0.70 %s 的勻減速度減速至靜止。減速階段需時多久？' % (MS, MS2, MS2),
    r'A train passes a signal box at 4.0 %s and immediately accelerates uniformly at 0.50 %s for 20 s. It then decelerates uniformly at 0.70 %s until it stops. How long does the deceleration stage take?' % (MS, MS2, MS2),
    sf(t2, 2) + ' s', [sf(u / a2, 2) + ' s', sf(v / a1, 2) + ' s', sf(a1 * t1 / a2, 3) + ' s'], 'D',
    r'第一段末速度 $v=u+at=4.0+0.50\times20=%s$ %s，這也是第二段的初速度。減速時間 $=\dfrac{%s}{0.70}=%s$ s。A：用了 4.0 %s 作初速度；B：用了錯的加速度；C：漏了原本的 4.0 %s。' % (sf(v, 2), MS, sf(v, 2), sf(t2, 2), MS, MS),
    r'Speed at the end of stage 1: $v=u+at=4.0+0.50\times20=%s$ %s, which is the initial speed of stage 2. Time to stop $=\dfrac{%s}{0.70}=%s$ s. A: 4.0 %s used as the initial speed; B: wrong acceleration used; C: the initial 4.0 %s omitted.' % (sf(v, 2), MS, sf(v, 2), sf(t2, 2), MS, MS)))
assert sf(a1 * t1 / a2, 3) != sf(t2, 2)

# T-MC8 中：由靜止追勻速，追上時速率是兩倍
vA = 15.0
Q.append(mc(T, 2,
    r'汽車 A 以 15 %s 的勻速經過停在路旁的汽車 B。就在這一刻，汽車 B 由靜止開始以勻加速度沿同一方向行駛，其後追上汽車 A。汽車 B 追上汽車 A 時的速率是多少？' % MS,
    r'Car A, moving at a uniform speed of 15 %s, passes car B which is parked at the roadside. At that instant car B starts from rest and accelerates uniformly in the same direction, and later catches up with car A. What is the speed of car B when it catches up with car A?' % MS,
    sf(2 * vA, 2) + ' ' + MS, [sf(vA, 2) + ' ' + MS, sf(vA / 2, 2) + ' ' + MS, ('不能確定，因為沒有給出 B 的加速度', 'cannot be determined as the acceleration of B is not given')], 'B',
    r'追上時兩車在相同時間 $t$ 內移動了相同距離：$15t=\frac12(0+v_B)t$，所以 $v_B=2\times15=30$ %s，與加速度無關。A：誤以為追上時速率相同（速率相同時兩車距離最遠）；C：倒轉了關係。' % MS,
    r'When B catches up, both cars have travelled the same distance in the same time $t$: $15t=\frac12(0+v_B)t$, so $v_B=2\times15=30$ %s, independent of the acceleration. A: equal speeds wrongly assumed (equal speeds give the maximum separation); C: relation inverted.' % MS))

# T-MC9 中：v–t 圖求距離
v1, t1, t2 = 12, 4, 10
d = 0.5 * v1 * t1 + v1 * (t2 - t1)
Q.append(mc(T, 2,
    r'下圖是一部電單車由靜止開始沿直路行駛的速度–時間線圖。電單車在首 10 s 內移動了多遠？',
    r'The figure shows the velocity–time graph of a motorcycle starting from rest and moving along a straight road. How far does the motorcycle travel in the first 10 s?',
    sf(d, 2) + ' m', [sf(v1 * t2, 3) + ' m', sf(v1 * (t2 - t1), 2) + ' m', sf(0.5 * v1 * t2, 2) + ' m'], 'A',
    r'位移 = 線圖下的面積 $=\frac12(4)(12)+(10-4)(12)=24+72=%s$ m。B：誤以為全程都以 12 %s 行駛；C：只計勻速一段；D：把整幅圖當作一個三角形。' % (sf(d, 2), MS),
    r'Displacement = area under the graph $=\frac12(4)(12)+(10-4)(12)=24+72=%s$ m. B: 12 %s assumed for the whole 10 s; C: uniform-speed part only; D: the whole graph treated as one triangle.' % (sf(d, 2), MS),
    fig=graph([([(0, 0), (4, 12), (10, 12)], 'very thick')], 11, 14, [(4, '4'), (10, '10')], [(12, '12')], guides=[(4, 12)])))

# T-MC10 易：反應時間內的加速度
Q.append(mc(T, 1,
    r'一名司機看見前方有障礙物，經過一段反應時間後才踏下剎車掣。在反應時間內，汽車的加速度是多少？',
    r'A driver sees an obstacle ahead and steps on the brake after a reaction time. What is the acceleration of the car during the reaction time?',
    ('零', 'zero'), [('等於剎車時的減速度', 'equal to the deceleration during braking'), ('等於剎車時減速度的一半', 'half of the deceleration during braking'),
                    ('視乎汽車的速率而定', 'depends on the speed of the car')], 'C',
    r'在反應時間內司機仍未剎車，汽車以原來的速率勻速行駛，所以加速度為零。剎車開始後汽車才有減速度。',
    r'During the reaction time the driver has not yet braked, so the car moves at its original uniform velocity and its acceleration is zero. The deceleration only begins when the brakes are applied.'))

# T-MC11 易：反應時間增加
u, t0, t1 = 18.0, 0.50, 1.2
Q.append(mc(T, 1,
    r'一名司機以 18 %s 駕駛。他正常的反應時間為 0.50 s，喝酒後反應時間增至 1.2 s。若剎車時的減速度不變，喝酒後汽車的停車距離增加了多少？' % MS,
    r'A driver is driving at 18 %s. His normal reaction time is 0.50 s, but after drinking alcohol it increases to 1.2 s. If the deceleration during braking is unchanged, by how much does the stopping distance increase after drinking?' % MS,
    sf(u * (t1 - t0), 3) + ' m', [sf(u * t1, 3) + ' m', sf(u * t0, 2) + ' m', sf(0.5 * u * (t1 - t0), 3) + ' m'], 'D',
    r'剎車距離不變，只有思考距離改變：增加 $=18\times(1.2-0.50)=%s$ m。A：這是喝酒後的整個思考距離；B：這是正常的思考距離；C：誤加了 $\frac12$。' % sf(u * (t1 - t0), 3),
    r'The braking distance is unchanged; only the thinking distance changes: increase $=18\times(1.2-0.50)=%s$ m. A: the whole thinking distance after drinking; B: the normal thinking distance; C: a $\frac12$ wrongly included.' % sf(u * (t1 - t0), 3)))

# T-MC12 中：由靜止追上勻速貨車
vT, a = 16.0, 2.5
t = 2 * vT / a
d = vT * t
te = vT / a
Q.append(mc(T, 2,
    r'一部電單車停在油站出口。一輛貨車以 16 %s 的勻速經過出口時，電單車立即由靜止開始以 2.5 %s 的勻加速度沿同一方向追趕。電單車追上貨車時，離開油站出口多遠？' % (MS, MS2),
    r'A motorcycle is waiting at the exit of a petrol station. As a lorry passes the exit at a uniform speed of 16 %s, the motorcycle immediately starts from rest and accelerates uniformly at 2.5 %s in the same direction. How far from the exit is the motorcycle when it catches up with the lorry?' % (MS, MS2),
    sf(d, 3) + ' m', [sf(vT * te, 3) + ' m', sf(0.5 * a * te ** 2, 3) + ' m', sf(2 * d, 3) + ' m'], 'B',
    r'追上時距離相同：$16t=\frac12(2.5)t^2$，$t=\dfrac{2\times16}{2.5}=%s$ s，距離 $=16\times%s=%s$ m。A：這是兩車速率相同時（$t=%s$ s）貨車的位置；C：同一時刻電單車的位置；D：多乘了 2。' % (sf(t, 3), sf(t, 3), sf(d, 3), sf(te, 2), ),
    r'When it catches up the distances are equal: $16t=\frac12(2.5)t^2$, $t=\dfrac{2\times16}{2.5}=%s$ s, distance $=16\times%s=%s$ m. A: position of the lorry when the speeds are equal ($t=%s$ s); C: position of the motorcycle at that instant; D: multiplied by 2 once too often.' % (sf(t, 3), sf(t, 3), sf(d, 3), sf(te, 2))))

# T-MC13 中：追上前最大距離
vc, a = 7.2, 1.2
te = vc / a
dmax = vc * te - 0.5 * a * te ** 2
Q.append(mc(T, 2,
    r'一部巴士在車站由靜止開出，以 1.2 %s 的勻加速度沿直路行駛。就在巴士開出的一刻，一名單車手以 7.2 %s 的勻速在巴士旁經過，向同一方向前進。在巴士追上單車手之前，兩者之間的最大距離是多少？' % (MS2, MS),
    r'A bus starts from rest at a bus stop and accelerates uniformly at 1.2 %s along a straight road. At the instant the bus starts, a cyclist passes it at a uniform speed of 7.2 %s in the same direction. Before the bus catches up with the cyclist, what is the maximum distance between them?' % (MS2, MS),
    sf(dmax, 3) + ' m', [sf(vc * te, 3) + ' m', sf(vc * te + 0.5 * a * te ** 2, 3) + ' m', sf(dmax / 2, 3) + ' m'], 'D',
    r'兩者速率相同時距離最大：$t=\dfrac{7.2}{1.2}=%s$ s。此時單車手移動了 $7.2\times6.0=%s$ m，巴士移動了 $\frac12(1.2)(6.0)^2=%s$ m，相距 $%s$ m。A：單車手的位移；B：把兩者位移相加；C：多除了 2。' % (sf(te, 2), sf(vc * te, 3), sf(0.5 * a * te ** 2, 3), sf(dmax, 3)),
    r'The separation is greatest when their speeds are equal: $t=\dfrac{7.2}{1.2}=%s$ s. The cyclist has moved $7.2\times6.0=%s$ m and the bus $\frac12(1.2)(6.0)^2=%s$ m, so they are $%s$ m apart. A: displacement of the cyclist; B: the two displacements added; C: divided by 2 once too often.' % (sf(te, 2), sf(vc * te, 3), sf(0.5 * a * te ** 2, 3), sf(dmax, 3))))

# T-MC14 易：勻速追勻速
gap, vP, vQ = 60.0, 14.0, 22.0
Q.append(mc(T, 1,
    r'汽車 P 以 14 %s 的勻速在直路上行駛。汽車 Q 在 P 後方 60 m 處，以 22 %s 的勻速向同一方向行駛。Q 需時多久才追上 P？' % (MS, MS),
    r'Car P moves at a uniform speed of 14 %s along a straight road. Car Q is 60 m behind P and moves at a uniform speed of 22 %s in the same direction. How long does it take Q to catch up with P?' % (MS, MS),
    sf(gap / (vQ - vP), 2) + ' s', [sf(gap / vQ, 3) + ' s', sf(gap / vP, 3) + ' s', sf(gap / (vQ + vP), 3) + ' s'], 'A',
    r'Q 每秒比 P 多走 $22-14=8$ m，追回 60 m 需時 $\dfrac{60}{8}=%s$ s。B、C：只用了一輛車的速率；D：把兩車速率相加（兩車相向而行才這樣做）。' % sf(gap / (vQ - vP), 2),
    r'Q gains $22-14=8$ m on P every second, so it takes $\dfrac{60}{8}=%s$ s to close the 60 m gap. B, C: only one speed used; D: speeds added (only for cars moving towards each other).' % sf(gap / (vQ - vP), 2)))

# T-MC15 中：由停車距離求減速度
u, tr, S = 22.0, 0.80, 70.0
dt = u * tr
a = u ** 2 / (2 * (S - dt))
Q.append(mc(T, 2,
    r'一名司機以 22 %s 駕駛，看見危險後經 0.80 s 的反應時間才剎車，汽車由他看見危險起計共移動了 70 m 才停下。剎車時汽車的減速度是多少？' % MS,
    r'A driver driving at 22 %s sees a hazard and applies the brakes after a reaction time of 0.80 s. The car travels a total of 70 m from the moment he sees the hazard until it stops. What is the deceleration of the car during braking?' % MS,
    sf(a, 3) + ' ' + MS2, [sf(u ** 2 / (2 * S), 3) + ' ' + MS2, sf(u ** 2 / (S - dt), 3) + ' ' + MS2, sf(u ** 2 / (2 * (S + dt)), 3) + ' ' + MS2], 'C',
    r'思考距離 $=22\times0.80=%s$ m，剎車距離 $=70-%s=%s$ m。$a=\dfrac{u^2}{2s}=\dfrac{22^2}{2\times%s}=%s$ %s。A：沒有扣除思考距離；B：漏了 2；D：把思考距離加上而非扣除。' % (sf(dt, 3), sf(dt, 3), sf(S - dt, 3), sf(S - dt, 3), sf(a, 3), MS2),
    r'Thinking distance $=22\times0.80=%s$ m, braking distance $=70-%s=%s$ m. $a=\dfrac{u^2}{2s}=\dfrac{22^2}{2\times%s}=%s$ %s. A: thinking distance not subtracted; B: factor 2 omitted; D: thinking distance added instead of subtracted.' % (sf(dt, 3), sf(dt, 3), sf(S - dt, 3), sf(S - dt, 3), sf(a, 3), MS2)))

# T-MC16 難：撞向障礙物時的速率
u, tr, a, L = 16.0, 0.60, 5.0, 30.0
dt = u * tr
sb = L - dt
v = math.sqrt(u ** 2 - 2 * a * sb)
Q.append(mc(T, 3,
    r'一輛汽車以 16 %s 行駛。司機看見前方 30 m 處有障礙物，經 0.60 s 反應時間後剎車，減速度為 5.0 %s（見下圖，不按比例）。汽車撞到障礙物時的速率是多少？' % (MS, MS2),
    r'A car is moving at 16 %s. The driver sees an obstacle 30 m ahead and brakes after a reaction time of 0.60 s. The deceleration is 5.0 %s (see the figure, not to scale). What is the speed of the car when it hits the obstacle?' % (MS, MS2),
    sf(v, 3) + ' ' + MS, [sf(math.sqrt(2 * a * sb), 3) + ' ' + MS, sf(u - a * (sb / u), 3) + ' ' + MS, ('0（汽車能及時停下）', '0 (the car stops in time)')], 'B',
    r'思考距離 $=16\times0.60=%s$ m，剩下 $30-%s=%s$ m 可以剎車；剎車距離需要 $\dfrac{16^2}{2\times5.0}=%s$ m $>%s$ m，所以會撞上。$v^2=16^2-2(5.0)(%s)$，$v=%s$ %s。A：誤用 $v^2=2as$，漏了初速度；C：誤把剎車時間當作 $s\div u$；D：漏了思考距離，以為能及時停下。' % (sf(dt, 2), sf(dt, 2), sf(sb, 3), sf(u ** 2 / (2 * a), 3), sf(sb, 3), sf(sb, 3), sf(v, 3), MS),
    r'Thinking distance $=16\times0.60=%s$ m, leaving $30-%s=%s$ m for braking. The braking distance needed is $\dfrac{16^2}{2\times5.0}=%s$ m $>%s$ m, so the car hits the obstacle. $v^2=16^2-2(5.0)(%s)$, $v=%s$ %s. A: $v^2=2as$ wrongly used, omitting the initial speed; C: braking time wrongly taken as $s\div u$; D: thinking distance ignored, so the car seems to stop in time.' % (sf(dt, 2), sf(dt, 2), sf(sb, 3), sf(u ** 2 / (2 * a), 3), sf(sb, 3), sf(sb, 3), sf(v, 3), MS),
    **figs(lambda L_: road(L_, -0.3, 8.6, [car(1.4, RLAB[L_]['car'], v='16 ' + MS)], dims=[(1.4, 7.6, '30 m')], obs=7.6))))
assert u * tr + u ** 2 / (2 * a) > L
assert u ** 2 - 2 * a * L < 0 or True

# T-MC17 中：v–t 圖平均速率
vm, t1, t2, t3 = 8, 5, 15, 19
area = 0.5 * vm * t1 + vm * (t2 - t1) + 0.5 * vm * (t3 - t2)
Q.append(mc(T, 2,
    r'下圖是一部升降台在一次行程中的速度–時間線圖。升降台在整個行程的平均速率是多少？',
    r'The figure shows the velocity–time graph of a moving platform during a trip. What is the average speed of the platform for the whole trip?',
    sf(area / t3, 3) + ' ' + MS, [sf(vm / 2, 3) + ' ' + MS, sf(area / t2, 3) + ' ' + MS, sf(area / (t2 - t1), 3) + ' ' + MS], 'A',
    r'總位移 = 面積 $=\frac12(5)(8)+(10)(8)+\frac12(4)(8)=%s$ m；平均速率 $=\dfrac{%s}{19}=%s$ %s。B：只把最高速率除以 2；C：除以 15 s，漏了最後一段時間；D：除以勻速階段的時間 10 s。' % (g(area), g(area), sf(area / t3, 3), MS),
    r'Total displacement = area $=\frac12(5)(8)+(10)(8)+\frac12(4)(8)=%s$ m; average speed $=\dfrac{%s}{19}=%s$ %s. B: maximum speed simply halved; C: divided by 15 s, missing the last stage; D: divided by the 10 s of the uniform-speed stage only.' % (g(area), g(area), sf(area / t3, 3), MS),
    fig=graph([([(0, 0), (5, 8), (15, 8), (19, 0)], 'very thick')], 21, 10, [(5, '5'), (15, '15'), (19, '19')], [(8, '8')], guides=[(5, 8)])))

# T-MC18 中：三段運動總距離
a1, t1, v, t2, a3 = 0.40, 10.0, 4.0, 60.0, 0.50
d = 0.5 * a1 * t1 ** 2 + v * t2 + v ** 2 / (2 * a3)
Q.append(mc(T, 2,
    r'一部纜車由靜止開始沿直纜索以 0.40 %s 的勻加速度行駛 10 s，然後以 4.0 %s 的勻速行駛 60 s，最後以 0.50 %s 的勻減速度減速至靜止。纜車共行駛了多遠？' % (MS2, MS, MS2),
    r'A cable car starts from rest and moves along a straight cable with a uniform acceleration of 0.40 %s for 10 s. It then moves at a uniform speed of 4.0 %s for 60 s and finally decelerates uniformly at 0.50 %s to rest. How far does the cable car travel altogether?' % (MS2, MS, MS2),
    sf(d, 3) + ' m', [sf(v * t2, 3) + ' m', sf(0.5 * a1 * t1 ** 2 + v * t2 + v ** 2 / a3, 3) + ' m', sf(v * (t1 + t2 + v / a3), 3) + ' m'], 'D',
    r'第一段 $\frac12(0.40)(10)^2=20$ m；第二段 $4.0\times60=240$ m；第三段 $\dfrac{4.0^2}{2\times0.50}=16$ m；共 $%s$ m。A：只計勻速一段；B：第三段漏了 2；C：誤以為全程都以 4.0 %s 行駛。' % (sf(d, 3), MS),
    r'Stage 1: $\frac12(0.40)(10)^2=20$ m; stage 2: $4.0\times60=240$ m; stage 3: $\dfrac{4.0^2}{2\times0.50}=16$ m; total $%s$ m. A: uniform-speed stage only; B: factor 2 omitted in stage 3; C: 4.0 %s assumed for the whole trip.' % (sf(d, 3), MS)))

# T-MC19 中：第二段減速度
a1, t1, S2 = 0.60, 25.0, 150.0
v = a1 * t1
a2 = v ** 2 / (2 * S2)
Q.append(mc(T, 2,
    r'一列火車由靜止開始以 0.60 %s 的勻加速度行駛 25 s，然後立即以勻減速度減速，再行駛 150 m 後停下。減速階段的減速度是多少？' % MS2,
    r'A train starts from rest and accelerates uniformly at 0.60 %s for 25 s. It then immediately decelerates uniformly and stops after travelling another 150 m. What is the deceleration during the deceleration stage?' % MS2,
    sf(a2, 2) + ' ' + MS2, [sf(v ** 2 / S2, 2) + ' ' + MS2, sf(v / S2, 2) + ' ' + MS2, sf(a1, 2) + ' ' + MS2], 'C',
    r'第一段末速度 $v=0.60\times25=%s$ %s。第二段：$0=%s^2-2a(150)$，$a=%s$ %s。A：漏了 2；B：誤用 $v\div s$；D：誤以為減速度與加速度相同。' % (sf(v, 2), MS, sf(v, 2), sf(a2, 2), MS2),
    r'Speed at the end of stage 1: $v=0.60\times25=%s$ %s. Stage 2: $0=%s^2-2a(150)$, $a=%s$ %s. A: factor 2 omitted; B: $v\div s$ used; D: deceleration wrongly assumed equal to the acceleration.' % (sf(v, 2), MS, sf(v, 2), sf(a2, 2), MS2)))

# T-MC20 中：單車賽先加速後勻速
s1, t1, total = 24.0, 4.0, 200.0
v = 2 * s1 / t1
T2 = t1 + (total - s1) / v
Q.append(mc(T, 2,
    r'在一場 200 m 單車賽中，一名車手由靜止起步，以勻加速度在 4.0 s 內騎了首 24 m，之後以所達到的速率勻速騎完餘下路程。他完成比賽需時多久？',
    r'In a 200 m cycling race, a cyclist starts from rest and accelerates uniformly, covering the first 24 m in 4.0 s. He then rides the rest of the race at the speed reached. How long does he take to finish the race?',
    sf(T2, 3) + ' s', [sf(t1 + (total - s1) / (s1 / t1), 3) + ' s', sf(total / v, 3) + ' s', sf((total - s1) / v, 3) + ' s'], 'A',
    r'$s=\frac12(u+v)t$：$24=\frac12(0+v)(4.0)$，$v=%s$ %s。勻速段需時 $\dfrac{200-24}{%s}=%s$ s，共 $%s$ s。B：誤以為 $v=\dfrac{s}{t}=6.0$ %s（那是平均速率）；C：誤以為全程都以 12 %s 騎；D：漏了首 4.0 s。' % (sf(v, 2), MS, sf(v, 2), sf((total - s1) / v, 3), sf(T2, 3), MS, MS),
    r'$s=\frac12(u+v)t$: $24=\frac12(0+v)(4.0)$, $v=%s$ %s. The uniform stage takes $\dfrac{200-24}{%s}=%s$ s, so the total is $%s$ s. B: $v=\dfrac{s}{t}=6.0$ %s wrongly used (that is the average speed); C: 12 %s assumed for the whole race; D: the first 4.0 s omitted.' % (sf(v, 2), MS, sf(v, 2), sf((total - s1) / v, 3), sf(T2, 3), MS, MS)))

# T-MC21 中：斜面滾下後在地面減速
L1, a1, a2 = 2.0, 1.0, 0.25
v2 = 2 * a1 * L1
d = v2 / (2 * a2)
Q.append(mc(T, 2,
    r'一個球從斜面頂部由靜止釋放，以 1.0 %s 的勻加速度沿長 2.0 m 的斜面滾下，然後在水平地面上以 0.25 %s 的勻減速度滾動直至停下。球在水平地面上滾動了多遠？' % (MS2, MS2),
    r'A ball is released from rest at the top of a slope. It rolls down the 2.0 m long slope with a uniform acceleration of 1.0 %s and then rolls on a horizontal floor with a uniform deceleration of 0.25 %s until it stops. How far does the ball roll on the floor?' % (MS2, MS2),
    sf(d, 2) + ' m', [sf(d / 2, 2) + ' m', sf(L1, 2) + ' m', sf(2 * d, 2) + ' m'], 'B',
    r'斜面底部速率：$v^2=0+2(1.0)(2.0)=4.0$，$v=2.0$ %s。地面上：$0=2.0^2-2(0.25)s$，$s=%s$ m。（亦可看出 $a_1s_1=a_2s_2$。）A：多除了 2；C：誤以為與斜面長度相同；D：漏了 2。' % (MS, sf(d, 2)),
    r'Speed at the bottom: $v^2=0+2(1.0)(2.0)=4.0$, $v=2.0$ %s. On the floor: $0=2.0^2-2(0.25)s$, $s=%s$ m. (Note $a_1s_1=a_2s_2$.) A: divided by 2 once too often; C: wrongly taken to equal the length of the slope; D: factor 2 omitted.' % (MS, sf(d, 2))))

# T-MC22 難：v–t 線相交不是追上
vA, aB = 8.0, 2.0
tc = 2 * vA / aB
Q.append(mc(T, 3,
    r'在 $t=0$ 時，玩具車 A 和 B 在同一點並排，之後沿同一方向在直路軌上行駛。下圖是它們的速度–時間線圖。B 在何時追上 A？',
    r'At $t=0$, toy cars A and B are side by side at the same point. They then move in the same direction along a straight track. The figure shows their velocity–time graphs. At what time does B catch up with A?',
    sf(tc, 2) + ' s', [sf(tc / 2, 2) + ' s', sf(math.sqrt(2 * vA * (tc / 2) / aB), 3) + ' s', sf(tc / 2 + (vA * tc / 2 - 0.5 * aB * (tc / 2) ** 2) / vA, 2) + ' s'], 'D',
    r'B 的加速度 $=\dfrac{8}{4}=2.0$ %s。追上時兩者位移（線圖下面積）相同：$8t=\frac12(2.0)t^2$，$t=8.0$ s。A：$t=4.0$ s 時兩線相交，只表示速度相同，此時兩車相距最遠；B：以為 B 只要到達 A 在 $t=4.0$ s 時的位置（32 m），由 $\frac12(2.0)t^2=32$ 得 5.66 s，忽略了 A 之後仍在前進；C：把 $t=4.0$ s 時相差的 16 m 除以 B 當時的速率 8 %s，得 $4.0+2.0=6.0$ s，忽略了 A 仍在前進及 B 仍在加速。' % (MS2, MS),
    r'Acceleration of B $=\dfrac{8}{4}=2.0$ %s. B catches up when the displacements (areas under the graphs) are equal: $8t=\frac12(2.0)t^2$, $t=8.0$ s. A: at $t=4.0$ s the lines cross, which only means equal velocities — the cars are then farthest apart; B: B is taken to need only to reach the position of A at $t=4.0$ s (32 m), $\frac12(2.0)t^2=32$ gives 5.66 s, ignoring that A keeps moving; C: the 16 m gap at $t=4.0$ s is divided by the speed of B at that instant, 8 %s, giving $4.0+2.0=6.0$ s, ignoring that A keeps moving and B keeps accelerating.' % (MS2, MS),
    fig=graph([([(0, 8), (10, 8)], 'very thick', 'A', (10, 8), 'above'), ([(0, 0), (6, 12)], 'very thick', 'B', (6, 12), 'right')], 11, 13,
              [(4, '4'), (6, '6')], [(8, '8'), (12, '12')], guides=[(4, 8), (6, 12)])))

# T-MC23 中：追及判斷
Q.append(mc(T, 2,
    r'在 $t=0$ 時，物體 X 和 Y 在同一點出發，沿同一方向作直線運動。X 以勻速運動，Y 由靜止開始以勻加速度運動。它們的速度–時間線圖在 $t=t_1$ 時相交。下列哪些敘述正確？\\(1) 在 $t=t_1$ 時，X 和 Y 相距最遠。\\(2) 在 $t=t_1$ 時，Y 追上 X。\\(3) Y 追上 X 時，兩條線下的面積相等。',
    r'At $t=0$, objects X and Y start from the same point and move in the same direction along a straight line. X moves with uniform velocity and Y starts from rest with uniform acceleration. Their velocity–time graphs cross at $t=t_1$. Which of the following statements are correct?\\(1) At $t=t_1$, X and Y are farthest apart.\\(2) At $t=t_1$, Y catches up with X.\\(3) When Y catches up with X, the areas under the two graphs are equal.',
    st('13'), [st('12'), st('2'), st('123')], 'C',
    r'(1) 在 $t_1$ 之前 X 較快，距離不斷增加；$t_1$ 之後 Y 較快，距離開始縮小，所以 $t_1$ 時相距最遠。(2) 錯：兩線相交只表示速度相同。(3) 對：面積代表位移，追上時兩者位移相同（實際上在 $t=2t_1$）。',
    r'(1) Before $t_1$, X is faster so the separation increases; after $t_1$, Y is faster so it decreases. Hence they are farthest apart at $t_1$. (2) Wrong: crossing lines only mean equal velocities. (3) Correct: the area gives the displacement, and the displacements are equal when Y catches up (actually at $t=2t_1$).'))

# T-MC24 中：兩段平均速率
d1, v1, d2, v2 = 100.0, 10.0, 100.0, 20.0
avg = (d1 + d2) / (d1 / v1 + d2 / v2)
Q.append(mc(T, 2,
    r'一部校巴先以 10 %s 的勻速行駛 100 m，然後以 20 %s 的勻速再行駛 100 m（忽略改變速率所需的時間）。校巴在這 200 m 內的平均速率是多少？' % (MS, MS),
    r'A school bus moves 100 m at a uniform speed of 10 %s and then another 100 m at a uniform speed of 20 %s (ignore the time taken to change speed). What is the average speed of the bus over these 200 m?' % (MS, MS),
    sf(avg, 3) + ' ' + MS, [sf(15, 3) + ' ' + MS, sf(20, 3) + ' ' + MS, sf(200 / (d2 / v2), 3) + ' ' + MS], 'A',
    r'所需時間：$\dfrac{100}{10}+\dfrac{100}{20}=10+5=15$ s；平均速率 $=\dfrac{200}{15}=%s$ %s。B：把兩個速率直接平均（兩段時間不相等，不可以這樣做）；C：只取較高的速率；D：只用了第二段的時間。' % (sf(avg, 3), MS),
    r'Time taken: $\dfrac{100}{10}+\dfrac{100}{20}=10+5=15$ s; average speed $=\dfrac{200}{15}=%s$ %s. B: the two speeds simply averaged (not allowed as the times are unequal); C: the higher speed only; D: only the time of the second stage used.' % (sf(avg, 3), MS)))

# T-MC25 難：黃燈時加速衝線
u, L, tamb, tr, a = 15.0, 45.0, 3.0, 0.50, 2.0
d = u * tr + u * (tamb - tr) + 0.5 * a * (tamb - tr) ** 2
Q.append(mc(T, 3,
    r'一輛汽車以 15 %s 駛向路口。當汽車離停車線 45 m 時，交通燈轉為黃燈，黃燈維持 3.0 s。司機經 0.50 s 反應時間後，以 2.0 %s 的勻加速度加速。下列哪一項正確？' % (MS, MS2),
    r'A car is approaching a junction at 15 %s. When the car is 45 m from the stop line, the traffic light turns amber, and the amber light lasts 3.0 s. After a reaction time of 0.50 s, the driver accelerates uniformly at 2.0 %s. Which of the following is correct?' % (MS, MS2),
    ('3.0 s 內汽車移動了 %s m，在燈號轉紅前越過停車線' % sf(d, 3), 'The car travels %s m in 3.0 s and crosses the stop line before the light turns red' % sf(d, 3)),
    [('3.0 s 內汽車移動了 %s m，未能在燈號轉紅前越過停車線' % sf(u * tamb, 2), 'The car travels %s m in 3.0 s and cannot cross the stop line before the light turns red' % sf(u * tamb, 2)),
     ('3.0 s 內汽車移動了 %s m，在燈號轉紅前越過停車線' % sf(u * tamb + 0.5 * a * tamb ** 2, 3), 'The car travels %s m in 3.0 s and crosses the stop line before the light turns red' % sf(u * tamb + 0.5 * a * tamb ** 2, 3)),
     ('3.0 s 內汽車移動了 %s m，未能在燈號轉紅前越過停車線' % sf(u * tr + 0.5 * a * (tamb - tr) ** 2, 3), 'The car travels %s m in 3.0 s and cannot cross the stop line before the light turns red' % sf(u * tr + 0.5 * a * (tamb - tr) ** 2, 3))], 'B',
    r'反應時間內：$15\times0.50=7.5$ m；加速 2.5 s：$s=15(2.5)+\frac12(2.0)(2.5)^2=%s$ m；共 $%s$ m $>45$ m，所以能越過停車線。A：漏了加速；C：忽略了反應時間，全程 3.0 s 都在加速；D：加速段漏了初速度。' % (sf(u * (tamb - tr) + 0.5 * a * (tamb - tr) ** 2, 4), sf(d, 3)),
    r'During the reaction time: $15\times0.50=7.5$ m; accelerating for 2.5 s: $s=15(2.5)+\frac12(2.0)(2.5)^2=%s$ m; total $%s$ m $>45$ m, so it crosses the line. A: acceleration ignored; C: reaction time ignored (accelerating for all 3.0 s); D: initial speed omitted in the accelerating stage.' % (sf(u * (tamb - tr) + 0.5 * a * (tamb - tr) ** 2, 4), sf(d, 3))))
assert d > L

# T-MC26 中：相向而行
D0, v1, v2 = 100.0, 4.0, 6.0
Q.append(mc(T, 2,
    r'兩名單車手在一條直路上相距 100 m，同時開始相向而行，速率分別為 4.0 %s 和 6.0 %s。兩人相遇時，以 4.0 %s 前進的車手移動了多遠？' % (MS, MS, MS),
    r'Two cyclists are 100 m apart on a straight road. They start at the same time and ride towards each other at 4.0 %s and 6.0 %s respectively. When they meet, how far has the cyclist riding at 4.0 %s travelled?' % (MS, MS, MS),
    sf(v1 * D0 / (v1 + v2), 2) + ' m', [sf(D0 / 2, 2) + ' m', sf(v2 * D0 / (v1 + v2), 2) + ' m', sf(v1 * D0 / (v2 - v1), 3) + ' m'], 'C',
    r'兩人每秒共拉近 $4.0+6.0=10$ m，相遇需時 $\dfrac{100}{10}=10$ s；以 4.0 %s 前進的車手移動了 $4.0\times10=40$ m。A：誤以為在中點相遇；B：另一名車手的距離；D：誤用速率之差。' % MS,
    r'They close up at $4.0+6.0=10$ m every second, so they meet after $\dfrac{100}{10}=10$ s. The cyclist at 4.0 %s has travelled $4.0\times10=40$ m. A: meeting at the midpoint wrongly assumed; B: distance of the other cyclist; D: difference of speeds used.' % MS))

# T-MC27 難：跟車距離
u, tr, a = 25.0, 0.80, 5.0
Q.append(mc(T, 3,
    r'兩輛汽車以 25 %s 一前一後在直路上行駛。前車突然以 5.0 %s 的勻減速度剎車，後車司機經 0.80 s 反應時間後亦以 5.0 %s 的勻減速度剎車。兩車之間最少要相距多遠才不會相撞？（不計車身長度）' % (MS, MS2, MS2),
    r'Two cars, one behind the other, are moving along a straight road at 25 %s. The front car suddenly brakes with a uniform deceleration of 5.0 %s. The driver of the rear car brakes with the same deceleration of 5.0 %s after a reaction time of 0.80 s. What is the minimum separation between the cars so that they do not collide? (Ignore the lengths of the cars.)' % (MS, MS2, MS2),
    sf(u * tr, 2) + ' m', [sf(u * tr + u ** 2 / (2 * a), 3) + ' m', sf(u ** 2 / (2 * a), 3) + ' m', sf(2 * u * tr, 2) + ' m'], 'A',
    r'兩車減速度相同，剎車距離都是 $\dfrac{25^2}{2\times5.0}=62.5$ m，互相抵消。後車只比前車多走了反應時間內的思考距離 $25\times0.80=20$ m，所以最少要相距 20 m。B：誤把後車的整個停車距離當作所需距離；C：剎車距離；D：多乘了 2。',
    r'Both cars have the same deceleration, so their braking distances are both $\dfrac{25^2}{2\times5.0}=62.5$ m and cancel out. The rear car travels only the extra thinking distance $25\times0.80=20$ m more than the front car, so the minimum separation is 20 m. B: whole stopping distance of the rear car taken; C: braking distance; D: multiplied by 2.'))

# T-MC28 中：km/h 與剎車距離比例
s0, v0, v1 = 48.0, 72.0, 90.0
Q.append(mc(T, 2,
    r'一輛汽車以 72 km h$^{-1}$ 行駛時，剎車距離為 48 m。若汽車以 90 km h$^{-1}$ 行駛，以相同的減速度剎車，剎車距離是多少？',
    r'The braking distance of a car moving at 72 km h$^{-1}$ is 48 m. If the car moves at 90 km h$^{-1}$ and brakes with the same deceleration, what is the braking distance?',
    sf(s0 * (v1 / v0) ** 2, 2) + ' m', [sf(s0 * v1 / v0, 2) + ' m', sf(s0 * (v0 / v1) ** 2, 3) + ' m', sf(s0 + (v1 - v0), 2) + ' m'], 'B',
    r'剎車距離 $\propto u^2$（單位可以不用換算，因為只用比例）：$48\times\left(\dfrac{90}{72}\right)^2=%s$ m。A：誤用 $s\propto u$；C：比例倒轉；D：把速率差直接加上去。' % sf(s0 * (v1 / v0) ** 2, 2),
    r'Braking distance $\propto u^2$ (no unit conversion is needed for a ratio): $48\times\left(\dfrac{90}{72}\right)^2=%s$ m. A: $s\propto u$ wrongly used; C: ratio inverted; D: speed difference simply added.' % sf(s0 * (v1 / v0) ** 2, 2)))

# T-MC29 難：由兩組停車距離求反應時間
u1, S1, u2, S2 = 10.0, 14.0, 20.0, 44.0
# S = u tr + u^2 x, x = 1/(2a)
x = (S2 - 2 * S1) / (u2 ** 2 - 2 * u1 ** 2)
tr = (S1 - u1 ** 2 * x) / u1
aa = 1 / (2 * x)
Q.append(mc(T, 3,
    r'同一名司機駕駛同一輛汽車，在同一路面上測試。以 10 %s 行駛時停車距離為 14 m；以 20 %s 行駛時停車距離為 44 m。假設反應時間和剎車時的減速度都不變，司機的反應時間是多少？' % (MS, MS),
    r'The same driver drives the same car on the same road in a test. The stopping distance is 14 m at 10 %s and 44 m at 20 %s. Assuming the reaction time and the deceleration during braking are both unchanged, what is the reaction time of the driver?' % (MS, MS),
    sf(tr, 2) + ' s', [sf(S1 / u1, 2) + ' s', sf(S2 / u2, 3) + ' s', sf(tr / 2, 2) + ' s'], 'D',
    r'停車距離 $S=ut_r+\dfrac{u^2}{2a}$：$14=10t_r+\dfrac{100}{2a}$，$44=20t_r+\dfrac{400}{2a}$。第二式減去第一式的 2 倍：$16=\dfrac{200}{2a}$，$a=%s$ %s；代回得 $t_r=\dfrac{14-8}{10}=%s$ s。A、B：誤把整個停車距離當作思考距離；C：多除了 2。' % (sf(aa, 3), MS2, sf(tr, 2)),
    r'Stopping distance $S=ut_r+\dfrac{u^2}{2a}$: $14=10t_r+\dfrac{100}{2a}$, $44=20t_r+\dfrac{400}{2a}$. Subtracting twice the first from the second: $16=\dfrac{200}{2a}$, $a=%s$ %s; substituting back, $t_r=\dfrac{14-8}{10}=%s$ s. A, B: whole stopping distance taken as the thinking distance; C: divided by 2 once too often.' % (sf(aa, 3), MS2, sf(tr, 2))))
assert abs(tr - 0.6) < 1e-9

# T-MC30 中：由 v–t 圖求停車距離
u, tr, tstop = 18, 0.7, 4.3
S = u * tr + 0.5 * u * (tstop - tr)
Q.append(mc(T, 2,
    r'一名司機看見危險後剎車。下圖是汽車由司機看見危險的一刻起的速度–時間線圖。汽車的停車距離是多少？',
    r'A driver sees a hazard and brakes. The figure shows the velocity–time graph of the car from the moment the driver sees the hazard. What is the stopping distance of the car?',
    sf(S, 3) + ' m', [sf(0.5 * u * tstop, 3) + ' m', sf(u * tr + u * (tstop - tr), 3) + ' m', sf(0.5 * u * (tstop - tr), 3) + ' m'], 'B',
    r'停車距離 = 線圖下的面積 $=18\times0.7+\frac12\times18\times(4.3-0.7)=12.6+32.4=%s$ m。A：把整幅圖當作一個三角形；C：三角形部分漏了 $\frac12$；D：漏了思考距離。' % sf(S, 3),
    r'Stopping distance = area under the graph $=18\times0.7+\frac12\times18\times(4.3-0.7)=12.6+32.4=%s$ m. A: the whole graph treated as one triangle; C: $\frac12$ omitted for the triangle; D: thinking distance omitted.' % sf(S, 3),
    fig=graph([([(0, 18), (0.7, 18), (4.3, 0)], 'very thick')], 5, 20, [(0.7, '0.7'), (4.3, '4.3')], [(18, '18')], guides=[(0.7, 18)])))

# T-MC31 難：遲出發的追趕（二次方程）
vX, dt0, aY = 12.0, 3.0, 2.0
# 0.5 a t^2 = vX (t + dt0)
A_, B_, C_ = 0.5 * aY, -vX, -vX * dt0
t = (-B_ + math.sqrt(B_ ** 2 - 4 * A_ * C_)) / (2 * A_)
Q.append(mc(T, 3,
    r'汽車 X 以 12 %s 的勻速經過 O 點。3.0 s 後，汽車 Y 由靜止開始從 O 點以 2.0 %s 的勻加速度沿同一方向追趕。Y 開出後需時多久才追上 X？' % (MS, MS2),
    r'Car X passes point O at a uniform speed of 12 %s. 3.0 s later, car Y starts from rest at O and accelerates uniformly at 2.0 %s in the same direction. How long after Y starts does it catch up with X?' % (MS, MS2),
    sf(t, 3) + ' s', [sf(2 * vX / aY, 3) + ' s', sf(t + dt0, 3) + ' s', sf(vX / aY, 3) + ' s'], 'C',
    r'設 Y 開出後 $t$ 秒追上，此時 X 已行駛 $(t+3.0)$ s：$\frac12(2.0)t^2=12(t+3.0)$，即 $t^2-12t-36=0$，$t=\dfrac{12+\sqrt{144+144}}{2}=%s$ s。A：忽略了 X 先行的 3.0 s；B：由 X 經過 O 起計的時間；D：兩車速率相同的時刻。' % sf(t, 3),
    r'Let Y catch up $t$ seconds after it starts; X has then been moving for $(t+3.0)$ s: $\frac12(2.0)t^2=12(t+3.0)$, i.e. $t^2-12t-36=0$, $t=\dfrac{12+\sqrt{144+144}}{2}=%s$ s. A: X’s 3.0 s head start ignored; B: time measured from when X passes O; D: the instant of equal speeds.' % sf(t, 3)))

# T-MC32 難：電車行車時間
D0, a1, v, a3 = 1200.0, 1.0, 12.0, 1.5
t1, t3 = v / a1, v / a3
s1, s3 = v ** 2 / (2 * a1), v ** 2 / (2 * a3)
tt = t1 + t3 + (D0 - s1 - s3) / v
Q.append(mc(T, 3,
    r'一部電車在相距 1.2 km 的兩個車站之間沿直路軌行駛。它由靜止開始以 1.0 %s 的勻加速度加速至 12 %s，然後勻速行駛，最後以 1.5 %s 的勻減速度在下一站停下。電車在兩站之間需時多久？' % (MS2, MS, MS2),
    r'A tram travels along a straight track between two stops 1.2 km apart. It starts from rest and accelerates uniformly at 1.0 %s to 12 %s, then moves at uniform speed, and finally decelerates uniformly at 1.5 %s to stop at the next stop. How long does the tram take between the two stops?' % (MS2, MS, MS2),
    sf(tt, 3) + ' s', [sf(D0 / v, 3) + ' s', sf(D0 / v + t1 + t3, 3) + ' s', sf((D0 - s1 - s3) / v, 2) + ' s'], 'D',
    r'加速段：$t_1=12$ s，$s_1=\dfrac{12^2}{2\times1.0}=72$ m；減速段：$t_3=8.0$ s，$s_3=\dfrac{12^2}{2\times1.5}=48$ m；勻速段：$\dfrac{1200-72-48}{12}=90$ s；共 $%s$ s。A：誤以為全程都以 12 %s 行駛；B：勻速段沒有扣除加速及減速段的距離；C：只計勻速段。' % (sf(tt, 3), MS),
    r'Accelerating: $t_1=12$ s, $s_1=\dfrac{12^2}{2\times1.0}=72$ m; decelerating: $t_3=8.0$ s, $s_3=\dfrac{12^2}{2\times1.5}=48$ m; uniform: $\dfrac{1200-72-48}{12}=90$ s; total $%s$ s. A: 12 %s assumed for the whole trip; B: distances of the other stages not subtracted from the uniform stage; C: uniform stage only.' % (sf(tt, 3), MS)))

# T-MC33 中：濕滑路面的停車距離
u, tr, sd = 16.0, 0.75, 16.0
ad = u ** 2 / (2 * sd)
sw = 2 * sd
Q.append(mc(T, 2,
    r'一輛汽車以 16 %s 行駛，司機的反應時間為 0.75 s。在乾路面上，汽車的剎車距離為 16 m。在濕滑路面上，剎車時的減速度只有乾路面時的一半。在濕滑路面上，汽車的停車距離是多少？' % MS,
    r'A car is moving at 16 %s and the reaction time of the driver is 0.75 s. On a dry road the braking distance of the car is 16 m. On a wet road the deceleration during braking is only half of that on a dry road. What is the stopping distance of the car on the wet road?' % MS,
    sf(u * tr + sw, 2) + ' m', [sf(u * tr + sd, 2) + ' m', sf(2 * (u * tr + sd), 2) + ' m', sf(u * tr + sd / 2, 2) + ' m'], 'A',
    r'剎車距離 $\propto\dfrac1a$，減速度減半，剎車距離加倍至 32 m；思考距離不變 $=16\times0.75=12$ m；停車距離 $=12+32=%s$ m。B：乾路面的停車距離；C：連思考距離也加倍；D：比例倒轉。' % sf(u * tr + sw, 2),
    r'Braking distance $\propto\dfrac1a$; halving the deceleration doubles it to 32 m. The thinking distance is unchanged: $16\times0.75=12$ m. Stopping distance $=12+32=%s$ m. B: stopping distance on the dry road; C: thinking distance also doubled; D: ratio inverted.' % sf(u * tr + sw, 2)))

# =====================================================================
# MC：量度加速度及 g 的實驗（exp）17 題
# =====================================================================
T = 'exp'

# E-MC1 易：打點計時器時間
Q.append(mc(T, 1,
    r'一個打點計時器每秒打 50 點。在一條紙帶上，由第 0 點數到第 10 點，相隔的時間是多少？',
    r'A ticker-tape timer makes 50 dots per second. On a tape, what is the time interval from dot 0 to dot 10?',
    '0.20 s', ['0.22 s', '0.18 s', '5.0 s'], 'B',
    r'相鄰兩點相隔 $\dfrac{1}{50}=0.02$ s；第 0 點至第 10 點有 10 個間隔：$10\times0.02=0.20$ s。A：當作 11 個間隔；C：當作 9 個間隔；D：誤算成 $\dfrac{50}{10}$。',
    r'Adjacent dots are $\dfrac{1}{50}=0.02$ s apart; from dot 0 to dot 10 there are 10 intervals: $10\times0.02=0.20$ s. A: 11 intervals counted; C: 9 intervals counted; D: $\dfrac{50}{10}$ wrongly calculated.'))

# E-MC2 易：紙帶判斷勻加速
gaps = [0.4, 0.7, 1.0, 1.3, 1.6, 1.9]
xs = [0]
for d in gaps:
    xs.append(xs[-1] + d)
Q.append(mc(T, 1,
    r'一部手推車拖著紙帶通過打點計時器，紙帶上的點如下圖所示（首點是最先打出的點）。相鄰兩點之間的距離每次增加相同的數值。手推車在作甚麼運動？',
    r'A trolley pulls a tape through a ticker-tape timer. The dots on the tape are shown below (the first dot is the one made first). The distance between adjacent dots increases by the same amount each time. What is the motion of the trolley?',
    ('勻加速運動', 'uniformly accelerated motion'),
    [('勻速運動', 'uniform velocity'), ('勻減速運動', 'uniformly decelerated motion'), ('加速度不斷增加的加速運動', 'accelerated motion with increasing acceleration')], 'D',
    r'相鄰兩點時間間隔相同，點距愈來愈大表示速率增加；點距每次增加相同數值，表示速率在相同時間內增加相同數值，即加速度不變（勻加速）。',
    r'The time between adjacent dots is the same. Increasing spacing means increasing speed; spacing increasing by the same amount each time means the speed increases by equal amounts in equal times, i.e. uniform acceleration.',
    **figs(tape, xs, k=1.0)))

# E-MC3 易：光閘求速率
Q.append(mc(T, 1,
    r'一張長 5.0 cm 的卡固定在手推車上。手推車通過光閘時，卡遮光的時間為 0.025 s。手推車通過光閘時的速率是多少？',
    r'A card of length 5.0 cm is fixed on a trolley. When the trolley passes through a light gate, the card blocks the light for 0.025 s. What is the speed of the trolley as it passes through the light gate?',
    '2.0 ' + MS, ['0.20 ' + MS, '20 ' + MS, '0.0050 ' + MS], 'A',
    r'$v=\dfrac{\text{卡長}}{\text{遮光時間}}=\dfrac{0.050}{0.025}=2.0$ %s。B、C：cm 換算成 m 時出錯；D：倒轉了，把時間除以長度。' % MS,
    r'$v=\dfrac{\text{card length}}{\text{time blocked}}=\dfrac{0.050}{0.025}=2.0$ %s. B, C: error converting cm to m; D: inverted, time divided by length.' % MS))

# E-MC4 易：頻閃
Q.append(mc(T, 1,
    r'一部頻閃燈每秒閃 20 次，用來拍攝一個下落中的球的頻閃照片。照片中第 1 個與第 6 個影像之間相隔的時間是多少？',
    r'A stroboscope flashing 20 times per second is used to take a multiflash photograph of a falling ball. What is the time interval between the 1st and the 6th images in the photograph?',
    '0.25 s', ['0.30 s', '0.050 s', '0.20 s'], 'C',
    r'相鄰兩次閃光相隔 $\dfrac{1}{20}=0.050$ s；第 1 至第 6 個影像有 5 個間隔：$5\times0.050=0.25$ s。A：當作 6 個間隔；B：只是一個間隔；D：當作 4 個間隔。',
    r'Successive flashes are $\dfrac{1}{20}=0.050$ s apart; from the 1st to the 6th image there are 5 intervals: $5\times0.050=0.25$ s. A: 6 intervals; B: one interval only; D: 4 intervals.'))

# E-MC5 易：改善量度 g
Q.append(mc(T, 1,
    r'一名學生讓一個球由靜止下落，量度下落高度和時間以求 $g$。下列哪些做法可以令結果更準確？\\(1) 用細小的金屬球\\(2) 用較大的下落高度\\(3) 用較大而較輕的膠球',
    r'A student lets a ball fall from rest and measures the height fallen and the time taken in order to find $g$. Which of the following would make the result more accurate?\\(1) using a small metal ball\\(2) using a larger height of fall\\(3) using a larger and lighter plastic ball',
    st('12'), [st('1'), st('13'), st('23')], 'B',
    r'(1) 細小而密度大的金屬球所受空氣阻力的影響較小。(2) 高度較大，下落時間較長，量度時間和高度的百分誤差較小。(3) 錯：大而輕的球受空氣阻力影響較大，量得的 $g$ 偏小。',
    r'(1) A small, dense metal ball is less affected by air resistance. (2) A larger height gives a longer time, so the percentage errors in the measured time and height are smaller. (3) Wrong: a large, light ball is more affected by air resistance, giving a smaller value of $g$.'))

# E-MC6 中：紙帶求加速度
L5 = [2.0, 3.2, 4.4, 5.6]
xs = [0.0]
for Lk in L5:
    for i in range(5):
        xs.append(xs[-1] + Lk / 5)
Ts = 5 * 0.02
vs = [Lk / 100 / Ts for Lk in L5]
acc = (vs[1] - vs[0]) / Ts
Q.append(mc(T, 2,
    r'一部手推車沿斜跑道滑下，拖著紙帶通過每秒打 50 點的打點計時器。紙帶被分成每段 5 個點距，各段長度如下圖所示。手推車的加速度是多少？',
    r'A trolley runs down an inclined runway, pulling a tape through a ticker-tape timer that makes 50 dots per second. The tape is cut into sections of 5 dot-intervals each, with lengths shown below. What is the acceleration of the trolley?',
    sf(acc, 2) + ' ' + MS2, [sf(acc / 10, 2) + ' ' + MS2, sf(acc * 10, 2) + ' ' + MS2, sf(acc / 2, 2) + ' ' + MS2], 'A',
    r'每段時間 $=5\times0.02=0.10$ s。相鄰兩段平均速度之差 $=\dfrac{0.012\text{ m}}{0.10\text{ s}}=0.12$ %s，相隔 0.10 s：$a=\dfrac{0.12}{0.10}=%s$ %s。B：沒有再除以 0.10 s；C：cm 換算錯誤；D：誤以為兩段平均速度相隔 0.20 s。' % (MS, sf(acc, 2), MS2),
    r'Each section lasts $5\times0.02=0.10$ s. The average velocities of adjacent sections differ by $\dfrac{0.012\text{ m}}{0.10\text{ s}}=0.12$ %s, 0.10 s apart: $a=\dfrac{0.12}{0.10}=%s$ %s. B: not divided by 0.10 s again; C: error converting cm; D: the two average velocities wrongly taken as 0.20 s apart.' % (MS, sf(acc, 2), MS2),
    **figs(tape, xs, k=0.65, marks=[0, 5, 10, 15, 20], dims=[(0, 5, '2.0 cm'), (5, 10, '3.2 cm'), (10, 15, '4.4 cm'), (15, 20, '5.6 cm')])))

# E-MC7 中：兩個光閘 + 時間
cl, t1, t2, tg = 0.040, 0.040, 0.025, 0.50
u, v = cl / t1, cl / t2
acc = (v - u) / tg
Q.append(mc(T, 2,
    r'下圖中，手推車上的卡長 4.0 cm。卡通過光閘 1 和光閘 2 的遮光時間分別為 0.040 s 和 0.025 s，卡由光閘 1 到達光閘 2 需時 0.50 s。手推車的加速度是多少？',
    r'In the figure, the card on the trolley is 4.0 cm long. The card blocks light gates 1 and 2 for 0.040 s and 0.025 s respectively, and it takes 0.50 s to travel from light gate 1 to light gate 2. What is the acceleration of the trolley?',
    sf(acc, 2) + ' ' + MS2, [sf(v - u, 2) + ' ' + MS2, sf((v - u) * tg, 2) + ' ' + MS2, sf(2 * acc, 2) + ' ' + MS2], 'C',
    r'$u=\dfrac{0.040}{0.040}=1.0$ %s，$v=\dfrac{0.040}{0.025}=1.6$ %s；$a=\dfrac{v-u}{t}=\dfrac{1.6-1.0}{0.50}=%s$ %s。A：只計速度變化，沒有除以時間；B：乘了時間；D：誤除以 0.25 s。' % (MS, MS, sf(acc, 2), MS2),
    r'$u=\dfrac{0.040}{0.040}=1.0$ %s, $v=\dfrac{0.040}{0.025}=1.6$ %s; $a=\dfrac{v-u}{t}=\dfrac{1.6-1.0}{0.50}=%s$ %s. A: change in velocity only, not divided by the time; B: multiplied by the time; D: divided by 0.25 s.' % (MS, MS, sf(acc, 2), MS2),
    **figs(lightgate, 2, card='4.0 cm')))

# E-MC8 中：兩個光閘 + 距離
u, v, d = 0.80, 1.6, 0.60
acc = (v ** 2 - u ** 2) / (2 * d)
Q.append(mc(T, 2,
    r'一部手推車沿斜跑道滑下，先後通過相距 0.60 m 的兩個光閘。數據記錄器顯示手推車通過兩個光閘時的速率分別為 0.80 %s 和 1.6 %s。手推車的加速度是多少？' % (MS, MS),
    r'A trolley runs down an inclined runway and passes two light gates 0.60 m apart. A data logger shows that the speeds of the trolley at the two light gates are 0.80 %s and 1.6 %s respectively. What is the acceleration of the trolley?' % (MS, MS),
    sf(acc, 2) + ' ' + MS2, [sf((v - u) / d, 3) + ' ' + MS2, sf((v ** 2 - u ** 2) / d, 2) + ' ' + MS2, sf(v ** 2 / (2 * d), 3) + ' ' + MS2], 'D',
    r'$v^2=u^2+2as$：$a=\dfrac{1.6^2-0.80^2}{2\times0.60}=%s$ %s。A：誤用 $\dfrac{v-u}{s}$；B：漏了 2；C：漏了 $u^2$。' % (sf(acc, 2), MS2),
    r'$v^2=u^2+2as$: $a=\dfrac{1.6^2-0.80^2}{2\times0.60}=%s$ %s. A: $\dfrac{v-u}{s}$ wrongly used; B: factor 2 omitted; C: $u^2$ omitted.' % (sf(acc, 2), MS2),
    **figs(lightgate, 2, sep='0.60 m')))

# E-MC9 中：s–t² 圖斜率
tt, ss = 0.40, 1.94
k = ss / tt
Q.append(mc(T, 2,
    r'在一個量度 $g$ 的實驗中，一個鋼球由靜止落下。學生量度不同下落距離 $s$ 所需的時間 $t$，並繪出 $s$ 對 $t^2$ 的線圖（見下圖）。由此得出的 $g$ 是多少？',
    r'In an experiment to measure $g$, a steel ball falls from rest. A student measures the times $t$ taken to fall different distances $s$ and plots a graph of $s$ against $t^2$ (see the figure). What is the value of $g$ obtained?',
    sf(2 * k, 3) + ' ' + MS2, [sf(k, 3) + ' ' + MS2, sf(4 * k, 3) + ' ' + MS2, sf(k / 2, 3) + ' ' + MS2], 'B',
    r'$s=\frac12gt^2$，所以 $s$ 對 $t^2$ 線圖的斜率 $=\frac12g$。斜率 $=\dfrac{1.94}{0.40}=%s$ %s，$g=2\times%s=%s$ %s。A：誤把斜率當作 $g$；C、D：倍數錯誤。' % (sf(k, 3), MS2, sf(k, 3), sf(2 * k, 3), MS2),
    r'$s=\frac12gt^2$, so the slope of the $s$–$t^2$ graph $=\frac12g$. Slope $=\dfrac{1.94}{0.40}=%s$ %s, $g=2\times%s=%s$ %s. A: slope taken as $g$; C, D: wrong factors.' % (sf(k, 3), MS2, sf(k, 3), sf(2 * k, 3), MS2),
    fig=graph([([(0, 0), (0.46, 0.46 * k)], 'thick')], 0.5, 2.4, [(0.1, '0.1'), (0.2, '0.2'), (0.3, '0.3'), (0.4, '0.4')], [(0.5, '0.5'), (1.0, '1.0'), (1.5, '1.5'), (1.94, '1.94')],
              xlab=r'$t^2$ / s$^2$', ylab=r'$s$ / m', guides=[(0.40, 1.94)], pts=[(0.1, 0.49), (0.2, 0.96), (0.3, 1.47), (0.4, 1.94)])))

# E-MC10 中：頻閃位置表求 g
pos = [5.0, 13.0, 25.4, 42.2, 63.4]
gaps = [pos[i + 1] - pos[i] for i in range(4)]
Tf = 1 / 15
ds = gaps[1] - gaps[0]
gg = ds / 100 / Tf ** 2
Q.append(mc(T, 2,
    r'一部每秒閃 15 次的頻閃燈拍下一個下落中的球。下表列出各影像在米尺上的讀數。由這些數據得出的重力加速度是多少？',
    r'A multiflash photograph of a falling ball is taken with a stroboscope flashing 15 times per second. The table shows the metre-rule readings of the images. What value of the acceleration due to gravity is obtained from these data?',
    sf(gg, 3) + ' ' + MS2, [sf(ds / 100 / Tf, 3) + ' ' + MS2, sf(gg / 2, 3) + ' ' + MS2, sf(gg * 2, 3) + ' ' + MS2], 'A',
    r'相鄰影像的距離：8.0、12.4、16.8、21.2 cm，每次增加 $\Delta s=4.4$ cm。勻加速時 $\Delta s=aT^2$，$T=\dfrac{1}{15}$ s：$g=\dfrac{0.044}{(1/15)^2}=%s$ %s。B：只除以 $T$ 一次；C、D：倍數錯誤。' % (sf(gg, 3), MS2),
    r'Distances between successive images: 8.0, 12.4, 16.8, 21.2 cm, increasing by $\Delta s=4.4$ cm each time. For uniform acceleration $\Delta s=aT^2$ with $T=\dfrac{1}{15}$ s: $g=\dfrac{0.044}{(1/15)^2}=%s$ %s. B: divided by $T$ only once; C, D: wrong factors.' % (sf(gg, 3), MS2),
    fig_zh=table([('影像', ['1', '2', '3', '4', '5']), ('讀數 / cm', [sf(p, 2) if p < 10 else sf(p, 3) for p in pos])], hw=2.4),
    fig_en=table([('image', ['1', '2', '3', '4', '5']), ('reading / cm', [sf(p, 2) if p < 10 else sf(p, 3) for p in pos])], hw=2.4)))
assert abs(gaps[2] - gaps[1] - ds) < 1e-9 and abs(gaps[3] - gaps[2] - ds) < 1e-9

# E-MC11 中：數據記錄器 v–t 圖
v0, v1, t1 = 0.20, 1.40, 1.5
acc = (v1 - v0) / t1
Q.append(mc(T, 2,
    r'一部手推車沿斜跑道滑下，以運動感應器和數據記錄器記錄它的速度，得出下面的速度–時間線圖。手推車的加速度是多少？',
    r'A trolley runs down an inclined runway. Its velocity is recorded with a motion sensor and a data logger, giving the velocity–time graph below. What is the acceleration of the trolley?',
    sf(acc, 2) + ' ' + MS2, [sf(v1 / t1, 2) + ' ' + MS2, sf(v0 / t1, 2) + ' ' + MS2, sf(v1 - v0, 2) + ' ' + MS2], 'D',
    r'加速度 = 斜率 $=\dfrac{1.40-0.20}{1.5-0}=%s$ %s。A：誤用 $\dfrac{v}{t}$，忽略了初速度 0.20 %s；B：只用了截距；C：沒有除以時間。' % (sf(acc, 2), MS2, MS),
    r'Acceleration = slope $=\dfrac{1.40-0.20}{1.5-0}=%s$ %s. A: $\dfrac{v}{t}$ used, ignoring the initial velocity 0.20 %s; B: intercept only; C: not divided by the time.' % (sf(acc, 2), MS2, MS),
    fig=graph([([(0, 0.20), (1.5, 1.40), (1.7, 1.56)], 'very thick')], 1.9, 1.7, [(0.5, '0.5'), (1.0, '1.0'), (1.5, '1.5')], [(0.20, '0.20'), (1.40, '1.40')], guides=[(1.5, 1.40)])))

# E-MC12 中：光閘卡的闊度
Q.append(mc(T, 2,
    r'一名學生用光閘量度手推車的速率。下列哪些敘述正確？\\(1) 光閘量得的是卡通過光閘期間的平均速率。\\(2) 用較窄的卡，量得的速率較接近手推車在光閘位置的瞬時速率。\\(3) 只用一個光閘便可以直接量得手推車的加速度。',
    r'A student uses a light gate to measure the speed of a trolley. Which of the following statements are correct?\\(1) The light gate measures the average speed while the card passes through the gate.\\(2) With a narrower card, the measured speed is closer to the instantaneous speed of the trolley at the gate.\\(3) The acceleration of the trolley can be measured directly with only one light gate.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 速率 = 卡長 ÷ 遮光時間，是這段時間內的平均速率。(2) 卡愈窄，遮光時間愈短，平均速率愈接近瞬時速率。(3) 錯：一個光閘（一張普通卡）只得一個速率；要求加速度需要兩個速率及相隔的時間（例如兩個光閘）。',
    r'(1) Speed = card length ÷ time blocked, which is the average speed over that time. (2) A narrower card gives a shorter blocking time, so the average speed is closer to the instantaneous speed. (3) Wrong: one light gate (with an ordinary card) gives only one speed; the acceleration needs two speeds and the time between them (e.g. two light gates).'))

# E-MC13 中：紙帶判斷先加速後勻速
gaps = [0.3, 0.6, 0.9, 1.2, 1.2, 1.2, 1.2]
xs = [0]
for d in gaps:
    xs.append(xs[-1] + d)
Q.append(mc(T, 2,
    r'一部手推車被推動後，拖著紙帶通過打點計時器。紙帶上的點如下圖所示（首點是最先打出的點）。下列哪一項最能描述手推車的運動？',
    r'A trolley is pushed and pulls a tape through a ticker-tape timer. The dots on the tape are shown below (the first dot is the one made first). Which of the following best describes the motion of the trolley?',
    ('先加速，後勻速', 'accelerates first, then moves at uniform velocity'),
    [('先勻速，後加速', 'moves at uniform velocity first, then accelerates'), ('先減速，後勻速', 'decelerates first, then moves at uniform velocity'),
     ('一直勻加速', 'accelerates uniformly throughout')], 'B',
    r'由首點開始，點距先逐漸增大（速率增加，加速），之後點距不變（勻速）。A：把兩段的先後次序倒轉了；C：誤以為點距增大表示減速；D：忽略了後段點距不變。',
    r'Starting from the first dot, the spacing first increases (speed increasing: accelerating), then stays constant (uniform velocity). A: the order of the two stages reversed; C: increasing spacing wrongly taken to mean slowing down; D: the constant spacing in the later part ignored.',
    **figs(tape, xs, k=1.0)))

# E-MC14 中：直尺量反應時間
h = 0.180
tr = math.sqrt(2 * h / G)
Q.append(mc(T, 2,
    r'甲同學拿著一把直尺的頂部，乙同學的手指放在直尺底部零刻度旁。甲同學突然放手，乙同學看見後立即捏住直尺，直尺在這段時間內由靜止下落了 18.0 cm。乙同學的反應時間是多少？（$g=9.81$ %s）' % MS2,
    r'Student A holds the top of a ruler, and student B places his fingers beside the zero mark at the bottom of the ruler. A suddenly releases the ruler and B catches it as soon as he sees it fall. The ruler falls 18.0 cm from rest during this time. What is the reaction time of B? ($g=9.81$ %s)' % MS2,
    sf(tr, 3) + ' s', [sf(math.sqrt(h / G), 3) + ' s', sf(2 * h / G, 3) + ' s', sf(math.sqrt(2 * 18 / G), 3) + ' s'], 'A',
    r'$s=\frac12gt^2$：$0.180=\frac12(9.81)t^2$，$t=\sqrt{\dfrac{2\times0.180}{9.81}}=%s$ s。B：漏了 2；C：忘了開方；D：沒有把 cm 換算成 m。' % sf(tr, 3),
    r'$s=\frac12gt^2$: $0.180=\frac12(9.81)t^2$, $t=\sqrt{\dfrac{2\times0.180}{9.81}}=%s$ s. B: factor 2 omitted; C: square root not taken; D: cm not converted to m.' % sf(tr, 3)))

# E-MC15 難：光閘量自由落體
dball, tb, h = 0.020, 0.0051, 0.80
v = dball / tb
gg = v ** 2 / (2 * h)
Q.append(mc(T, 3,
    r'一個直徑 2.0 cm 的鋼球由靜止釋放，下落 0.80 m 後通過一個光閘，遮光時間為 0.0051 s。假設量得的速率就是球在光閘位置的速率，由此求得的 $g$ 是多少？',
    r'A steel ball of diameter 2.0 cm is released from rest and passes through a light gate after falling 0.80 m. It blocks the light for 0.0051 s. Assuming the measured speed is the speed of the ball at the light gate, what value of $g$ is obtained?',
    sf(gg, 3) + ' ' + MS2, [sf(v ** 2 / h, 3) + ' ' + MS2, sf(v ** 2 / (4 * h), 3) + ' ' + MS2, sf(v, 3) + ' ' + MS2], 'B',
    r'$v=\dfrac{0.020}{0.0051}=%s$ %s；$v^2=2gh$：$g=\dfrac{%s^2}{2\times0.80}=%s$ %s。A：漏了 2；C：多除了 2；D：只算出速率。' % (sf(v, 3), MS, sf(v, 3), sf(gg, 3), MS2),
    r'$v=\dfrac{0.020}{0.0051}=%s$ %s; $v^2=2gh$: $g=\dfrac{%s^2}{2\times0.80}=%s$ %s. A: factor 2 omitted; C: divided by 2 once too often; D: speed only.' % (sf(v, 3), MS, sf(v, 3), sf(gg, 3), MS2)))

# E-MC16 難：s–t² 線不經原點
Q.append(mc(T, 3,
    r'一名學生量度一個球由靜止下落不同距離 $s$ 所需的時間 $t$，繪出 $s$ 對 $t^2$ 的線圖，得到一條直線，但直線與 $s$ 軸相交於一個負值。下列哪些敘述正確？\\(1) 直線的斜率仍等於 $\frac12g$。\\(2) 可能每次量得的 $s$ 都比球實際下落的距離少了一個固定數值。\\(3) 這是由空氣阻力引起的。',
    r'A student measures the times $t$ taken by a ball to fall different distances $s$ from rest and plots a graph of $s$ against $t^2$. A straight line is obtained, but it cuts the $s$-axis at a negative value. Which of the following statements are correct?\\(1) The slope of the line is still equal to $\frac12g$.\\(2) Each measured value of $s$ may be smaller than the actual distance fallen by a fixed amount.\\(3) This is caused by air resistance.',
    st('12'), [st('1'), st('23'), st('123')], 'C',
    r'若 $s_\text{量}=s_\text{實}-c$，則 $s_\text{量}=\frac12gt^2-c$：仍是直線，斜率 $\frac12g$ 不變，截距為 $-c$。所以 (1)、(2) 正確。(3) 錯：空氣阻力會令線圖彎曲（加速度減小），不會令直線平移。',
    r'If $s_\text{measured}=s_\text{actual}-c$, then $s_\text{measured}=\frac12gt^2-c$: still a straight line of slope $\frac12g$ but with intercept $-c$. So (1) and (2) are correct. (3) Wrong: air resistance would make the graph curve (reduced acceleration), not shift the line.'))

# E-MC17 難：兩個光閘自由落體求釋放高度
v1, v2, dg = 2.10, 3.77, 0.50
gg = (v2 ** 2 - v1 ** 2) / (2 * dg)
h = v1 ** 2 / (2 * gg)
Q.append(mc(T, 3,
    r'一個小鋼球由靜止釋放，豎直下落並先後通過相距 0.50 m 的兩個光閘。量得球通過上、下兩個光閘時的速率分別為 2.10 %s 和 3.77 %s。只用這些數據（不用 $g=9.81$ %s），求釋放點在上光閘以上多高。' % (MS, MS, MS2),
    r'A small steel ball is released from rest and falls vertically through two light gates 0.50 m apart. Its speeds at the upper and lower light gates are measured to be 2.10 %s and 3.77 %s respectively. Using these data only (not $g=9.81$ %s), find the height of the point of release above the upper light gate.' % (MS, MS, MS2),
    sf(h, 3) + ' m', [sf(2 * h, 3) + ' m', sf(h + dg, 3) + ' m', sf(h / 2, 3) + ' m'], 'D',
    r'兩光閘之間：$g=\dfrac{3.77^2-2.10^2}{2\times0.50}=%s$ %s。釋放點至上光閘：$h=\dfrac{2.10^2}{2\times%s}=%s$ m。A：漏了 2；B：加上了光閘之間的距離（那是釋放點至下光閘的距離）；C：多除了 2。' % (sf(gg, 3), MS2, sf(gg, 3), sf(h, 3)),
    r'Between the gates: $g=\dfrac{3.77^2-2.10^2}{2\times0.50}=%s$ %s. From the release point to the upper gate: $h=\dfrac{2.10^2}{2\times%s}=%s$ m. A: factor 2 omitted; B: gate separation added (that is the height above the lower gate); C: divided by 2 once too often.' % (sf(gg, 3), MS2, sf(gg, 3), sf(h, 3))))

# =====================================================================
# SQ：兩段運動及追及（two）20 題
# =====================================================================
T = 'two'

# T-SQ1 易：思考、剎車、停車距離
u, tr, a = 24.0, 0.75, 8.0
dt, db = u * tr, u ** 2 / (2 * a)
u2 = 12.0
S2 = u2 * tr + u2 ** 2 / (2 * a)
Q.append(sq(T, 1,
    r'一名司機以 24 %s 沿直路駕駛，突然看見前方有危險。他的反應時間為 0.75 s，剎車後汽車以 8.0 %s 的勻減速度停下。' % (MS, MS2),
    r'A driver is driving along a straight road at 24 %s when he suddenly sees a hazard ahead. His reaction time is 0.75 s and, after braking, the car stops with a uniform deceleration of 8.0 %s.' % (MS, MS2),
    [P(1, 2, r'求思考距離。', r'Find the thinking distance.',
       r'$24\times0.75=%s$ m' % sf(dt, 2), r'$24\times0.75=%s$ m' % sf(dt, 2), '1A'),
     P(2, 3, r'求剎車距離。', r'Find the braking distance.',
       r'$0=24^2+2(-8.0)s$ (1M)，$s=%s$ m (1A)' % sf(db, 2), r'$0=24^2+2(-8.0)s$ (1M), $s=%s$ m (1A)' % sf(db, 2), '1M+1A'),
     P(1, 1, r'求停車距離。', r'Find the stopping distance.',
       r'$%s+%s=%s$ m' % (sf(dt, 2), sf(db, 2), sf(dt + db, 2)), r'$%s+%s=%s$ m' % (sf(dt, 2), sf(db, 2), sf(dt + db, 2)), '1A'),
     P(2, 3, r'若司機以 12 %s 駕駛（反應時間和減速度不變），停車距離是多少？' % MS, r'If the driver drives at 12 %s instead (same reaction time and deceleration), what is the stopping distance?' % MS,
       r'$12\times0.75+\dfrac{12^2}{2\times8.0}$ (1M) $=9.0+9.0=%s$ m (1A)' % sf(S2, 2), r'$12\times0.75+\dfrac{12^2}{2\times8.0}$ (1M) $=9.0+9.0=%s$ m (1A)' % sf(S2, 2), '1M+1A')],
    **figs(lambda L_: road(L_, -0.3, 7.6, [car(1.5, RLAB[L_]['car'], v='24 ' + MS)], obs=6.6))))

# T-SQ2 易：v–t 圖兩段
Q.append(sq(T, 1,
    r'一部電動滑板車由靜止開始沿直路行駛，下圖是它的速度–時間線圖。',
    r'An electric scooter starts from rest and moves along a straight road. The figure shows its velocity–time graph.',
    [P(1, 2, r'求首 3 s 內的加速度。', r'Find the acceleration in the first 3 s.',
       r'$a=\dfrac{6-0}{3}=2.0$ %s' % MS2, r'$a=\dfrac{6-0}{3}=2.0$ %s' % MS2, '1A'),
     P(2, 3, r'求滑板車在首 10 s 內移動的距離。', r'Find the distance travelled by the scooter in the first 10 s.',
       r'面積 $=\frac12(3)(6)+(10-3)(6)$ (1M) $=9+42=51$ m (1A)', r'area $=\frac12(3)(6)+(10-3)(6)$ (1M) $=9+42=51$ m (1A)', '1M+1A'),
     P(1, 2, r'求滑板車在首 10 s 內的平均速率。', r'Find the average speed of the scooter in the first 10 s.',
       r'$\dfrac{51}{10}=5.1$ %s' % MS, r'$\dfrac{51}{10}=5.1$ %s' % MS, '1A')],
    fig=graph([([(0, 0), (3, 6), (10, 6)], 'very thick')], 11, 7.5, [(3, '3'), (10, '10')], [(6, '6')], guides=[(3, 6)])))

# T-SQ3 易：勻速後減速
v, t1, t2 = 10.0, 30.0, 8.0
Q.append(sq(T, 1,
    r'一部電車以 10 %s 的勻速沿直路軌行駛 30 s，然後以勻減速度減速，再經 8.0 s 停下。' % MS,
    r'A tram moves along a straight track at a uniform speed of 10 %s for 30 s. It then decelerates uniformly and stops after another 8.0 s.' % MS,
    [P(1, 2, r'求電車在勻速階段移動的距離。', r'Find the distance travelled by the tram in the uniform-speed stage.',
       r'$10\times30=300$ m', r'$10\times30=300$ m', '1A'),
     P(1, 2, r'求減速階段的減速度。', r'Find the deceleration in the deceleration stage.',
       r'$\dfrac{10-0}{8.0}=%s$ %s' % (sf(v / t2, 3), MS2), r'$\dfrac{10-0}{8.0}=%s$ %s' % (sf(v / t2, 3), MS2), '1A'),
     P(1, 2, r'求減速階段移動的距離。', r'Find the distance travelled in the deceleration stage.',
       r'$\frac12(10+0)(8.0)=%s$ m' % sf(0.5 * v * t2, 2), r'$\frac12(10+0)(8.0)=%s$ m' % sf(0.5 * v * t2, 2), '1A'),
     P(2, 4, r'畫出電車由 $t=0$ 至停下的速度–時間線圖，標示有關數值。', r'Sketch the velocity–time graph of the tram from $t=0$ until it stops. Label the relevant values.',
       r'由 0 至 30 s 在 $v=10$ %s 的水平線 (1)；由 30 s 至 38 s 斜直線降至零 (1)' % MS, r'horizontal line at $v=10$ %s from 0 to 30 s (1); straight line sloping down to zero from 30 s to 38 s (1)' % MS, '1+1')]))

# T-SQ4 易：勻速追勻速
gap, va, vb = 30.0, 4.0, 1.5
tc = gap / (va - vb)
Q.append(sq(T, 1,
    r'一名學生以 4.0 %s 的勻速跑步，追趕在他前方 30 m 處、正以 1.5 %s 的勻速向同一方向步行的同學。' % (MS, MS),
    r'A student runs at a uniform speed of 4.0 %s to catch up with a classmate who is 30 m ahead and walking in the same direction at a uniform speed of 1.5 %s.' % (MS, MS),
    [P(2, 3, r'求學生需時多久才追上同學。', r'Find the time taken by the student to catch up with the classmate.',
       r'每秒拉近 $4.0-1.5=2.5$ m (1M)；$t=\dfrac{30}{2.5}=%s$ s (1A)' % sf(tc, 2), r'gap closes at $4.0-1.5=2.5$ m per second (1M); $t=\dfrac{30}{2.5}=%s$ s (1A)' % sf(tc, 2), '1M+1A'),
     P(1, 2, r'求學生在這段時間內跑了多遠。', r'Find the distance run by the student in this time.',
       r'$4.0\times%s=%s$ m' % (sf(tc, 2), sf(va * tc, 2)), r'$4.0\times%s=%s$ m' % (sf(tc, 2), sf(va * tc, 2)), '1A'),
     P(1, 2, r'證明 (b) 的答案與同學所走的距離吻合。', r'Show that the answer to (b) agrees with the distance walked by the classmate.',
       r'同學走了 $1.5\times%s=%s$ m，$30+%s=%s$ m，與 (b) 相同' % (sf(tc, 2), sf(vb * tc, 2), sf(vb * tc, 2), sf(va * tc, 2)), r'the classmate walks $1.5\times%s=%s$ m, and $30+%s=%s$ m, same as (b)' % (sf(tc, 2), sf(vb * tc, 2), sf(vb * tc, 2), sf(va * tc, 2)), '1')]))

# T-SQ5 易：思考距離數據表
us = [10, 15, 20, 25]
tr = 0.70
Q.append(sq(T, 1,
    r'下表列出一名司機在不同速率下的思考距離。',
    r'The table shows the thinking distances of a driver at different speeds.',
    [P(1, 2, r'求司機的反應時間。', r'Find the reaction time of the driver.',
       r'$\dfrac{7.0}{10}=0.70$ s（用其他數據亦可）', r'$\dfrac{7.0}{10}=0.70$ s (other data also accepted)', '1A'),
     P(1, 2, r'預測司機以 30 %s 駕駛時的思考距離。' % MS, r'Predict the thinking distance when the driver drives at 30 %s.' % MS,
       r'$30\times0.70=%s$ m' % sf(30 * tr, 3), r'$30\times0.70=%s$ m' % sf(30 * tr, 3), '1A'),
     P(2, 3, r'解釋為何司機喝酒後，在同一速率下的停車距離會增加。', r'Explain why, at the same speed, the stopping distance increases after the driver has drunk alcohol.',
       r'喝酒令反應時間增加 (1)；思考距離 = 速率 × 反應時間增加，剎車距離不變，所以停車距離增加 (1)', r'alcohol increases the reaction time (1); thinking distance = speed × reaction time increases while the braking distance is unchanged, so the stopping distance increases (1)', '1+1')],
    fig_zh=table([(r'速率 / %s' % MS, [str(x) for x in us]), ('思考距離 / m', ['%.1f' % (x * tr) for x in us])], hw=2.9),
    fig_en=table([(r'speed / %s' % MS, [str(x) for x in us]), ('thinking distance / m', ['%.1f' % (x * tr) for x in us])], hw=3.6)))

# T-SQ6 易：巴士先加速後勻速
a, t1 = 1.0, 10.0
v = a * t1
s1 = 0.5 * a * t1 ** 2
Q.append(sq(T, 1,
    r'一部巴士由靜止開始以 1.0 %s 的勻加速度行駛 10 s，之後以所達到的速率勻速行駛。' % MS2,
    r'A bus starts from rest and accelerates uniformly at 1.0 %s for 10 s. It then moves at the speed reached.' % MS2,
    [P(1, 2, r'求巴士在 $t=10$ s 時的速率。', r'Find the speed of the bus at $t=10$ s.',
       r'$v=0+1.0\times10=10$ %s' % MS, r'$v=0+1.0\times10=10$ %s' % MS, '1A'),
     P(2, 3, r'求巴士在首 25 s 內移動的距離。', r'Find the distance travelled by the bus in the first 25 s.',
       r'$\frac12(1.0)(10)^2+10\times15$ (1M) $=50+150=200$ m (1A)', r'$\frac12(1.0)(10)^2+10\times15$ (1M) $=50+150=200$ m (1A)', '1M+1A'),
     P(2, 3, r'巴士由起步至移動了 300 m 需時多久？', r'How long does the bus take to travel 300 m from the start?',
       r'勻速段 $\dfrac{300-50}{10}=25$ s (1M)；共 $10+25=35$ s (1A)', r'uniform stage $\dfrac{300-50}{10}=25$ s (1M); total $10+25=35$ s (1A)', '1M+1A')]))

# T-SQ7 中：電單車追貨車
vT, a = 18.0, 2.4
tc = 2 * vT / a
te = vT / a
dmax = vT * te - 0.5 * a * te ** 2
Q.append(sq(T, 2,
    r'一輛貨車以 18 %s 的勻速經過一部停在路旁的電單車。就在這一刻，電單車由靜止開始以 2.4 %s 的勻加速度向同一方向追趕貨車。' % (MS, MS2),
    r'A lorry moving at a uniform speed of 18 %s passes a motorcycle parked at the roadside. At that instant the motorcycle starts from rest and accelerates uniformly at 2.4 %s in the same direction to chase the lorry.' % (MS, MS2),
    [P(2, 3, r'求電單車追上貨車所需的時間。', r'Find the time taken for the motorcycle to catch up with the lorry.',
       r'$18t=\frac12(2.4)t^2$ (1M)，$t=%s$ s (1A)' % sf(tc, 2), r'$18t=\frac12(2.4)t^2$ (1M), $t=%s$ s (1A)' % sf(tc, 2), '1M+1A'),
     P(1, 2, r'求電單車追上貨車時的速率。', r'Find the speed of the motorcycle when it catches up with the lorry.',
       r'$v=2.4\times%s=%s$ %s' % (sf(tc, 2), sf(a * tc, 2), MS), r'$v=2.4\times%s=%s$ %s' % (sf(tc, 2), sf(a * tc, 2), MS), '1A'),
     P(2, 4, r'在電單車追上貨車之前，兩者之間的最大距離是多少？', r'Before the motorcycle catches up, what is the maximum distance between them?',
       r'速率相同時距離最大：$t=\dfrac{18}{2.4}=%s$ s (1M)；$18(%s)-\frac12(2.4)(%s)^2=%s$ m (1A)' % (sf(te, 2), sf(te, 2), sf(te, 2), sf(dmax, 3)),
       r'maximum when the speeds are equal: $t=\dfrac{18}{2.4}=%s$ s (1M); $18(%s)-\frac12(2.4)(%s)^2=%s$ m (1A)' % (sf(te, 2), sf(te, 2), sf(te, 2), sf(dmax, 3)), '1M+1A'),
     P(2, 4, r'在同一坐標軸上畫出貨車和電單車由 $t=0$ 至電單車追上貨車的速度–時間線圖。', r'On the same axes, sketch the velocity–time graphs of the lorry and the motorcycle from $t=0$ until the motorcycle catches up.',
       r'貨車：$v=18$ %s 的水平線 (1)；電單車：由原點出發的斜直線，在 $t=%s$ s 時與水平線相交，到 $t=%s$ s 時 $v=%s$ %s (1)' % (MS, sf(te, 2), sf(tc, 2), sf(a * tc, 2), MS),
       r'lorry: horizontal line at $v=18$ %s (1); motorcycle: straight line from the origin crossing the horizontal line at $t=%s$ s and reaching $v=%s$ %s at $t=%s$ s (1)' % (MS, sf(te, 2), sf(a * tc, 2), MS, sf(tc, 2)), '1+1')]))

# T-SQ8 中：能否及時停下
u, L, tr, a = 17.0, 35.0, 0.65, 6.5
dt, db = u * tr, u ** 2 / (2 * a)
Q.append(sq(T, 2,
    r'一輛汽車以 17 %s 沿直路行駛。司機看見前方 35 m 處的路上有一個大紙箱（見下圖，不按比例）。他的反應時間為 0.65 s，剎車後汽車的減速度為 6.5 %s。' % (MS, MS2),
    r'A car is moving along a straight road at 17 %s. The driver sees a large carton on the road 35 m ahead (see the figure, not to scale). His reaction time is 0.65 s and the deceleration of the car after braking is 6.5 %s.' % (MS, MS2),
    [P(1, 2, r'求思考距離。', r'Find the thinking distance.',
       r'$17\times0.65=%s$ m' % sf(dt, 3), r'$17\times0.65=%s$ m' % sf(dt, 3), '1A'),
     P(3, 4, r'汽車能否在撞到紙箱前停下？試以計算說明。', r'Can the car stop before hitting the carton? Show your calculation.',
       r'剎車距離 $=\dfrac{17^2}{2\times6.5}=%s$ m (1M)；停車距離 $=%s+%s=%s$ m (1M)；$<35$ m，所以能及時停下（離紙箱約 %s m）(1A)' % (sf(db, 3), sf(dt, 3), sf(db, 3), sf(dt + db, 3), sf(L - dt - db, 2)),
       r'braking distance $=\dfrac{17^2}{2\times6.5}=%s$ m (1M); stopping distance $=%s+%s=%s$ m (1M); $<35$ m, so it stops in time (about %s m from the carton) (1A)' % (sf(db, 3), sf(dt, 3), sf(db, 3), sf(dt + db, 3), sf(L - dt - db, 2)), '1M+1M+1A'),
     P(1, 2, r'寫出一個會令司機反應時間增加的因素。', r'State one factor that would increase the reaction time of the driver.',
       r'疲倦／喝酒／使用手提電話／分心（任何一項）', r'tiredness / alcohol / using a mobile phone / distraction (any one)', '1')],
    **figs(lambda L_: road(L_, -0.3, 8.4, [car(1.5, RLAB[L_]['car'], v='17 ' + MS)], dims=[(1.5, 7.5, '35 m')], obs=7.5, obs_lab={'zh': '紙箱', 'en': 'carton'}))))
assert dt + db < L

# T-SQ9 中：升降機 v–t 圖
vm, t1, t2, t3 = 3.0, 2.0, 10.0, 13.0
area = 0.5 * vm * t1 + vm * (t2 - t1) + 0.5 * vm * (t3 - t2)
Q.append(sq(T, 2,
    r'一部載貨升降機由靜止開始上升，下圖是它的速度–時間線圖。',
    r'A goods lift starts from rest and moves upwards. The figure shows its velocity–time graph.',
    [P(2, 3, r'求升降機在加速階段的加速度和在減速階段的減速度。', r'Find the acceleration of the lift in the accelerating stage and its deceleration in the decelerating stage.',
       r'加速度 $=\dfrac{3.0}{2.0}=1.5$ %s (1A)；減速度 $=\dfrac{3.0}{13-10}=1.0$ %s (1A)' % (MS2, MS2), r'acceleration $=\dfrac{3.0}{2.0}=1.5$ %s (1A); deceleration $=\dfrac{3.0}{13-10}=1.0$ %s (1A)' % (MS2, MS2), '1A+1A'),
     P(2, 3, r'求升降機上升的總高度。', r'Find the total height risen by the lift.',
       r'面積 $=\frac12(2.0)(3.0)+(8.0)(3.0)+\frac12(3.0)(3.0)$ (1M) $=%s$ m (1A)' % sf(area, 3), r'area $=\frac12(2.0)(3.0)+(8.0)(3.0)+\frac12(3.0)(3.0)$ (1M) $=%s$ m (1A)' % sf(area, 3), '1M+1A'),
     P(1, 2, r'求升降機在整個行程的平均速度。', r'Find the average velocity of the lift for the whole trip.',
       r'$\dfrac{%s}{13}=%s$ %s，向上' % (sf(area, 3), sf(area / t3, 3), MS), r'$\dfrac{%s}{13}=%s$ %s, upwards' % (sf(area, 3), sf(area / t3, 3), MS), '1A')],
    fig=graph([([(0, 0), (2, 3), (10, 3), (13, 0)], 'very thick')], 14, 3.8, [(2, '2'), (10, '10'), (13, '13')], [(3, '3.0')], guides=[(2, 3)])))

# T-SQ10 中：加速後勻速，求平均速率
u, v, s1, t2 = 5.0, 25.0, 200.0, 30.0
a = (v ** 2 - u ** 2) / (2 * s1)
t1 = (v - u) / a
tot = s1 + v * t2
Q.append(sq(T, 2,
    r'一輛汽車在高速公路上以 5.0 %s 經過收費站後，以勻加速度在 200 m 內加速至 25 %s，然後以 25 %s 勻速行駛 30 s。' % (MS, MS, MS),
    r'A car passes a toll booth on a highway at 5.0 %s. It then accelerates uniformly to 25 %s within 200 m and moves at a uniform speed of 25 %s for 30 s.' % (MS, MS, MS),
    [P(2, 3, r'求汽車的加速度。', r'Find the acceleration of the car.',
       r'$25^2=5.0^2+2a(200)$ (1M)，$a=%s$ %s (1A)' % (sf(a, 2), MS2), r'$25^2=5.0^2+2a(200)$ (1M), $a=%s$ %s (1A)' % (sf(a, 2), MS2), '1M+1A'),
     P(1, 2, r'求加速階段所需的時間。', r'Find the time taken in the accelerating stage.',
       r'$t=\dfrac{25-5.0}{%s}=%s$ s' % (sf(a, 2), sf(t1, 3)), r'$t=\dfrac{25-5.0}{%s}=%s$ s' % (sf(a, 2), sf(t1, 3)), '1A'),
     P(2, 3, r'求汽車在整段行程的平均速率。', r'Find the average speed of the car for the whole journey.',
       r'總距離 $=200+25\times30=%s$ m (1M)；平均速率 $=\dfrac{%s}{%s+30}=%s$ %s (1A)' % (g(tot), g(tot), sf(t1, 3), sf(tot / (t1 + t2), 3), MS),
       r'total distance $=200+25\times30=%s$ m (1M); average speed $=\dfrac{%s}{%s+30}=%s$ %s (1A)' % (g(tot), g(tot), sf(t1, 3), sf(tot / (t1 + t2), 3), MS), '1M+1A')]))

# T-SQ11 中：加速後立即減速
a1, a2, S = 0.50, 1.0, 600.0
v = math.sqrt(S / (1 / (2 * a1) + 1 / (2 * a2)))
t1, t2 = v / a1, v / a2
Q.append(sq(T, 2,
    r'一列火車由靜止開始以 0.50 %s 的勻加速度行駛，然後立即以 1.0 %s 的勻減速度減速至靜止。火車共行駛了 600 m。' % (MS2, MS2),
    r'A train starts from rest and accelerates uniformly at 0.50 %s. It then immediately decelerates uniformly at 1.0 %s to rest. The train travels 600 m altogether.' % (MS2, MS2),
    [P(2, 4, r'求火車的最高速率 $v$。', r'Find the maximum speed $v$ of the train.',
       r'$\dfrac{v^2}{2(0.50)}+\dfrac{v^2}{2(1.0)}=600$ (1M)，$1.5v^2=600$，$v=%s$ %s (1A)' % (sf(v, 2), MS), r'$\dfrac{v^2}{2(0.50)}+\dfrac{v^2}{2(1.0)}=600$ (1M), $1.5v^2=600$, $v=%s$ %s (1A)' % (sf(v, 2), MS), '1M+1A'),
     P(2, 3, r'求全程所需的時間。', r'Find the total time taken.',
       r'$t=\dfrac{%s}{0.50}+\dfrac{%s}{1.0}$ (1M) $=%s$ s (1A)' % (sf(v, 2), sf(v, 2), sf(t1 + t2, 2)), r'$t=\dfrac{%s}{0.50}+\dfrac{%s}{1.0}$ (1M) $=%s$ s (1A)' % (sf(v, 2), sf(v, 2), sf(t1 + t2, 2)), '1M+1A'),
     P(2, 4, r'畫出火車的速度–時間線圖，標示有關數值。', r'Sketch the velocity–time graph of the train. Label the relevant values.',
       r'由原點直線升至 $(%s\text{ s},\ %s%s)$ (1)；再直線降至 $(%s\text{ s},\ 0)$ (1)' % (sf(t1, 2), sf(v, 2), mMS, sf(t1 + t2, 2)), r'straight line from the origin to $(%s\text{ s},\ %s%s)$ (1); then a straight line down to $(%s\text{ s},\ 0)$ (1)' % (sf(t1, 2), sf(v, 2), mMS, sf(t1 + t2, 2)), '1+1')]))

# T-SQ12 中：黃燈兩個選擇
u, L, tam, tr, a = 14.0, 40.0, 2.5, 0.60, 5.0
Ss = u * tr + u ** 2 / (2 * a)
Q.append(sq(T, 2,
    r'一輛汽車以 14 %s 駛向路口。當汽車離停車線 40 m 時，交通燈轉為黃燈，黃燈維持 2.5 s 後轉為紅燈（見下圖，不按比例）。司機的反應時間為 0.60 s。' % MS,
    r'A car is approaching a junction at 14 %s. When the car is 40 m from the stop line, the traffic light turns amber; it turns red 2.5 s later (see the figure, not to scale). The reaction time of the driver is 0.60 s.' % MS,
    [P(2, 4, r'若司機決定剎車，剎車時減速度為 5.0 %s。汽車會否在停車線前停下？試以計算說明。' % MS2, r'If the driver decides to brake, the deceleration is 5.0 %s. Will the car stop before the stop line? Show your calculation.' % MS2,
       r'停車距離 $=14\times0.60+\dfrac{14^2}{2\times5.0}=8.4+19.6=%s$ m (1M)；$<40$ m，會在停車線前停下 (1A)' % sf(Ss, 3), r'stopping distance $=14\times0.60+\dfrac{14^2}{2\times5.0}=8.4+19.6=%s$ m (1M); $<40$ m, so it stops before the line (1A)' % sf(Ss, 3), '1M+1A'),
     P(2, 3, r'若司機決定不剎車，以 14 %s 勻速前進，汽車能否在紅燈亮起前越過停車線？試以計算說明。' % MS, r'If the driver does not brake but continues at 14 %s, can the car cross the stop line before the light turns red? Show your calculation.' % MS,
       r'2.5 s 內移動 $14\times2.5=%s$ m (1M)；$<40$ m，未能越過，會在紅燈時才過線 (1A)' % sf(u * tam, 2), r'distance in 2.5 s $=14\times2.5=%s$ m (1M); $<40$ m, so it cannot cross; it would cross on red (1A)' % sf(u * tam, 2), '1M+1A'),
     P(1, 2, r'司機應選擇哪個做法？', r'Which action should the driver choose?',
       r'剎車，因為能在停車線前安全停下，而不剎車會衝紅燈', r'brake, since the car can stop safely before the line, while not braking means crossing on red', '1')],
    **figs(lambda L_: road(L_, -0.3, 8.6, [car(1.5, RLAB[L_]['car'], v='14 ' + MS)], dims=[(1.5, 7.6, '40 m')], line=7.6))))
assert Ss < L and u * tam < L

# T-SQ13 中：斜面後地面
L1, t1, L2 = 1.2, 1.6, 4.5
v = 2 * L1 / t1
a2 = v ** 2 / (2 * L2)
t2 = v / a2
Q.append(sq(T, 2,
    r'一個球從斜面頂部由靜止釋放，以勻加速度在 1.6 s 內滾下長 1.2 m 的斜面，然後在水平地面上以勻減速度滾動 4.5 m 後停下。',
    r'A ball is released from rest at the top of a slope. It rolls down the 1.2 m long slope with uniform acceleration in 1.6 s, and then rolls 4.5 m on a horizontal floor with uniform deceleration before stopping.',
    [P(2, 3, r'求球到達斜面底部時的速率。', r'Find the speed of the ball when it reaches the bottom of the slope.',
       r'$1.2=\frac12(0+v)(1.6)$ (1M)，$v=%s$ %s (1A)' % (sf(v, 2), MS), r'$1.2=\frac12(0+v)(1.6)$ (1M), $v=%s$ %s (1A)' % (sf(v, 2), MS), '1M+1A'),
     P(2, 3, r'求球在地面上的減速度。', r'Find the deceleration of the ball on the floor.',
       r'$0=%s^2-2a(4.5)$ (1M)，$a=%s$ %s (1A)' % (sf(v, 2), sf(a2, 2), MS2), r'$0=%s^2-2a(4.5)$ (1M), $a=%s$ %s (1A)' % (sf(v, 2), sf(a2, 2), MS2), '1M+1A'),
     P(2, 3, r'求球由釋放至停下所需的總時間。', r'Find the total time from release until the ball stops.',
       r'地面上 $t=\dfrac{%s}{%s}=%s$ s (1M)；共 $1.6+%s=%s$ s (1A)' % (sf(v, 2), sf(a2, 2), sf(t2, 2), sf(t2, 2), sf(t1 + t2, 2)), r'on the floor $t=\dfrac{%s}{%s}=%s$ s (1M); total $1.6+%s=%s$ s (1A)' % (sf(v, 2), sf(a2, 2), sf(t2, 2), sf(t2, 2), sf(t1 + t2, 2)), '1M+1A')]))

# T-SQ14 中：跟車太近
u, gap, a, tr = 22.0, 15.0, 6.0, 0.70
Q.append(sq(T, 2,
    r'汽車 X 和 Y 以 22 %s 一前一後在直路上行駛，相距 15 m（見下圖，不按比例）。前車 X 突然以 6.0 %s 的勻減速度剎車。後車 Y 的司機經 0.70 s 反應時間後，亦以 6.0 %s 的勻減速度剎車。' % (MS, MS2, MS2),
    r'Cars X and Y are moving one behind the other along a straight road at 22 %s, 15 m apart (see the figure, not to scale). The front car X suddenly brakes with a uniform deceleration of 6.0 %s. After a reaction time of 0.70 s, the driver of the rear car Y also brakes with a uniform deceleration of 6.0 %s.' % (MS, MS2, MS2),
    [P(1, 2, r'求 Y 在司機反應時間內移動的距離。', r'Find the distance travelled by Y during the reaction time of its driver.',
       r'$22\times0.70=%s$ m' % sf(u * tr, 3), r'$22\times0.70=%s$ m' % sf(u * tr, 3), '1A'),
     P(2, 4, r'兩車會否相撞？解釋你的答案。', r'Will the two cars collide? Explain your answer.',
       r'兩車減速度相同，剎車距離相同（各 %s m）(1)；Y 比 X 多走了 %s m，大於 15 m，所以會相撞 (1)' % (sf(u ** 2 / (2 * a), 3), sf(u * tr, 3)),
       r'same deceleration, so the same braking distance (%s m each) (1); Y travels %s m more than X, which is more than 15 m, so they collide (1)' % (sf(u ** 2 / (2 * a), 3), sf(u * tr, 3)), '1+1'),
     P(1, 2, r'有人建議與前車保持「兩秒距離」，即前車經過某點後最少兩秒自己才經過該點。以 22 %s 行駛時，這距離是多少？' % MS, r'It is suggested that drivers keep a "two-second gap", i.e. pass a point at least two seconds after the car in front. What is this gap at 22 %s?' % MS,
       r'$22\times2=44$ m', r'$22\times2=44$ m', '1A')],
    **figs(lambda L_: road(L_, -0.3, 7.8, [car(2.2, 'Y', v='22 ' + MS), car(6.6, 'X', v='22 ' + MS)], dims=[(2.2, 5.5, '15 m')]))))
assert u * tr > gap

# T-SQ15 中：巴士追單車（v–t 圖）
vc, a, vb = 6.0, 1.5, 9.0
tb = vb / a
tc = (vb * tb - 0.5 * a * tb ** 2) / (vb - vc)
te = vc / a
sep = vc * te - 0.5 * a * te ** 2
Q.append(sq(T, 2,
    r'在 $t=0$ 時，一部巴士由靜止開出，同時一名單車手在巴士旁經過，兩者沿同一方向在直路上行駛。下圖是巴士和單車手的速度–時間線圖。',
    r'At $t=0$, a bus starts from rest just as a cyclist passes it. Both move in the same direction along a straight road. The figure shows the velocity–time graphs of the bus and the cyclist.',
    [P(2, 3, r'在 $t=4$ s 時，兩者相距多遠？', r'How far apart are they at $t=4$ s?',
       r'單車手 $6.0\times4=24$ m；巴士 $\frac12(4)(6)=12$ m (1M)；相距 %s m (1A)' % sf(sep, 2), r'cyclist $6.0\times4=24$ m; bus $\frac12(4)(6)=12$ m (1M); %s m apart (1A)' % sf(sep, 2), '1M+1A'),
     P(3, 4, r'求巴士在何時追上單車手。', r'Find the time at which the bus catches up with the cyclist.',
       r'$t=6$ s 時巴士走了 $\frac12(6)(9)=27$ m，單車手走了 36 m (1M)；$27+9(t-6)=6t$ (1M)；$t=%s$ s (1A)' % sf(tc, 2),
       r'at $t=6$ s the bus has gone $\frac12(6)(9)=27$ m and the cyclist 36 m (1M); $27+9(t-6)=6t$ (1M); $t=%s$ s (1A)' % sf(tc, 2), '1M+1M+1A'),
     P(1, 2, r'一名學生說：「兩條線在 $t=4$ s 相交，所以巴士在 $t=4$ s 追上單車手。」指出這說法的錯誤。', r'A student says, "The two lines cross at $t=4$ s, so the bus catches up with the cyclist at $t=4$ s." Point out the mistake.',
       r'兩線相交只表示速度相同；追上要位移相同（線下面積相等），此時兩者相距最遠', r'crossing lines only mean equal velocities; catching up needs equal displacements (equal areas), and at that moment they are farthest apart', '1')],
    fig=graph([([(0, 6), (11, 6)], 'very thick', 'C', (11, 6), 'below'), ([(0, 0), (6, 9), (11, 9)], 'very thick', 'B', (11, 9), 'above')], 12, 10.5,
              [(4, '4'), (6, '6')], [(6, '6'), (9, '9')], guides=[(4, 6), (6, 9)]),
    zh_after=r'（B：巴士；C：單車手）', en_after=r'(B: bus; C: cyclist)'))
assert abs(tc - 9) < 1e-9

# T-SQ16 中：兩段減速
u, a1, t1, a2 = 25.0, 1.0, 5.0, 5.0
v1 = u - a1 * t1
s1 = u * t1 - 0.5 * a1 * t1 ** 2
s2 = v1 ** 2 / (2 * a2)
Q.append(sq(T, 2,
    r'一輛汽車以 25 %s 行駛。司機先輕踏剎車掣，汽車以 1.0 %s 的勻減速度減速 5.0 s，之後用力剎車，汽車以 5.0 %s 的勻減速度減速至靜止。' % (MS, MS2, MS2),
    r'A car is moving at 25 %s. The driver first brakes gently and the car decelerates uniformly at 1.0 %s for 5.0 s. He then brakes hard and the car decelerates uniformly at 5.0 %s to rest.' % (MS, MS2, MS2),
    [P(1, 2, r'求汽車在第一段減速後的速率。', r'Find the speed of the car after the first stage.',
       r'$v=25-1.0\times5.0=%s$ %s' % (sf(v1, 2), MS), r'$v=25-1.0\times5.0=%s$ %s' % (sf(v1, 2), MS), '1A'),
     P(3, 4, r'求汽車由開始減速至停下共移動的距離。', r'Find the total distance travelled from the start of braking until the car stops.',
       r'第一段 $\frac12(25+20)(5.0)=%s$ m (1M)；第二段 $\dfrac{20^2}{2\times5.0}=%s$ m (1M)；共 %s m (1A)' % (sf(s1, 4), sf(s2, 2), sf(s1 + s2, 3)),
       r'stage 1: $\frac12(25+20)(5.0)=%s$ m (1M); stage 2: $\dfrac{20^2}{2\times5.0}=%s$ m (1M); total %s m (1A)' % (sf(s1, 4), sf(s2, 2), sf(s1 + s2, 3)), '1M+1M+1A'),
     P(2, 4, r'畫出汽車由開始減速至停下的速度–時間線圖，標示有關數值。', r'Sketch the velocity–time graph of the car from the start of braking until it stops. Label the relevant values.',
       r'由 25 %s 直線降至 $(5.0\text{ s},\ 20%s)$ (1)；再以較大斜率直線降至 $(9.0\text{ s},\ 0)$ (1)' % (MS, mMS), r'straight line from 25 %s down to $(5.0\text{ s},\ 20%s)$ (1); then a steeper straight line down to $(9.0\text{ s},\ 0)$ (1)' % (MS, mMS), '1+1')]))

# T-SQ17 難：追巴士（最小距離）
gap, a, vm = 10.0, 1.0, 4.0
tmin = vm / a
dmin = gap + 0.5 * a * tmin ** 2 - vm * tmin
vneed = math.sqrt(2 * a * gap)
Q.append(sq(T, 3,
    r'一部巴士由靜止開始以 1.0 %s 的勻加速度開出。就在這一刻，一名乘客在巴士後方 10 m 處，以 4.0 %s 的勻速追趕巴士。' % (MS2, MS),
    r'A bus starts from rest with a uniform acceleration of 1.0 %s. At that instant, a passenger is 10 m behind the bus, running after it at a uniform speed of 4.0 %s.' % (MS2, MS),
    [P(3, 5, r'證明乘客追不上巴士，並求兩者之間的最小距離。', r'Show that the passenger cannot catch the bus, and find the minimum distance between them.',
       r'時間 $t$ 時相距 $10+\frac12(1.0)t^2-4.0t$ (1M)；速率相同（$t=4.0$ s）時距離最小 (1M)；最小距離 $=10+8-16=%s$ m $>0$，所以追不上 (1A)' % sf(dmin, 2),
       r'gap at time $t$: $10+\frac12(1.0)t^2-4.0t$ (1M); minimum when the speeds are equal ($t=4.0$ s) (1M); minimum gap $=10+8-16=%s$ m $>0$, so he cannot catch it (1A)' % sf(dmin, 2), '1M+1M+1A'),
     P(2, 4, r'乘客最少要以多大的勻速跑，才可以剛好追上巴士？', r'What is the minimum uniform speed at which the passenger must run in order just to catch the bus?',
       r'剛好追上時速率相同：$t=\dfrac{v}{1.0}$，$vt=10+\frac12(1.0)t^2$ (1M)，$\frac12v^2=10$，$v=%s$ %s (1A)' % (sf(vneed, 3), MS),
       r'just catching means equal speeds then: $t=\dfrac{v}{1.0}$, $vt=10+\frac12(1.0)t^2$ (1M), $\frac12v^2=10$, $v=%s$ %s (1A)' % (sf(vneed, 3), MS), '1M+1A'),
     P(1, 2, r'解釋為何兩者速率相同時距離最小。', r'Explain why the distance between them is smallest when their speeds are equal.',
       r'之前乘客較快，距離縮小；之後巴士較快，距離增大', r'before that the passenger is faster so the gap decreases; after that the bus is faster so the gap increases', '1')]))

# T-SQ18 難：停車距離數據分析
us = [10, 15, 20, 25, 30]
tr0, a0 = 0.70, 7.0
Ss = [u * tr0 + u ** 2 / (2 * a0) for u in us]
Sr = [float(sf(x, 3)) for x in Ss]
r1, r5 = Sr[0] / us[0], Sr[-1] / us[-1]
k = (r5 - r1) / (us[-1] - us[0])
tr_ = r1 - k * us[0]
a_ = 1 / (2 * k)
Q.append(sq(T, 3,
    r'在一次道路安全測試中，同一名司機駕駛同一輛汽車，以不同速率 $u$ 行駛，量得停車距離 $S$，結果如下表。假設反應時間 $t_r$ 及剎車時的減速度 $a$ 都不變。',
    r'In a road safety test, the same driver drives the same car at different speeds $u$ and the stopping distances $S$ are measured, as shown in the table. Assume that the reaction time $t_r$ and the deceleration $a$ during braking are both constant.',
    [P(1, 2, r'證明 $\dfrac{S}{u}=t_r+\dfrac{u}{2a}$。', r'Show that $\dfrac{S}{u}=t_r+\dfrac{u}{2a}$.',
       r'$S=ut_r+\dfrac{u^2}{2a}$，兩邊除以 $u$', r'$S=ut_r+\dfrac{u^2}{2a}$; divide both sides by $u$', '1'),
     P(1, 2, r'計算 $u=10$ %s 及 $u=30$ %s 時的 $\dfrac{S}{u}$。' % (MS, MS), r'Calculate $\dfrac{S}{u}$ for $u=10$ %s and $u=30$ %s.' % (MS, MS),
       r'$%s$ s 及 $%s$ s' % (sf(r1, 3), sf(r5, 3)), r'$%s$ s and $%s$ s' % (sf(r1, 3), sf(r5, 3)), '1A'),
     P(3, 5, r'利用 (b) 的結果，求 $t_r$ 及 $a$。', r'Using the results of (b), find $t_r$ and $a$.',
       r'$\dfrac{1}{2a}=\dfrac{%s-%s}{30-10}=%s$ (1M)；$a\approx%s$ %s（接受 6.9–7.1）(1A)；$t_r=%s-10(%s)\approx%s$ s（接受 0.69–0.70 s）(1A)' % (sf(r5, 3), sf(r1, 3), sf(k, 3), sf(a_, 2), MS2, sf(r1, 3), sf(k, 3), sf(tr_, 2)),
       r'$\dfrac{1}{2a}=\dfrac{%s-%s}{30-10}=%s$ (1M); $a\approx%s$ %s (accept 6.9–7.1) (1A); $t_r=%s-10(%s)\approx%s$ s (accept 0.69–0.70 s) (1A)' % (sf(r5, 3), sf(r1, 3), sf(k, 3), sf(a_, 2), MS2, sf(r1, 3), sf(k, 3), sf(tr_, 2)), '1M+1A+1A')],
    fig=table([(r'$u$ / %s' % MS, [str(x) for x in us]), (r'$S$ / m', [sf(x, 3) for x in Ss])], hw=2.0, cw=1.25)))

# T-SQ19 難：超車
u, gain, a, vo = 20.0, 40.0, 2.0, 25.0
t = math.sqrt(2 * gain / a)
dc = u * t + gain
Q.append(sq(T, 3,
    r'一輛汽車跟在一輛貨車後面，兩者都以 20 %s 行駛。汽車司機決定超車：汽車以 2.0 %s 的勻加速度加速，而貨車保持勻速。汽車要比貨車多走 40 m 才完成超車（見下圖，不按比例）。' % (MS, MS2),
    r'A car is following a lorry; both are moving at 20 %s. The driver of the car decides to overtake: the car accelerates uniformly at 2.0 %s while the lorry keeps a uniform speed. The car has to travel 40 m more than the lorry to complete the overtaking (see the figure, not to scale).' % (MS, MS2),
    [P(2, 3, r'求完成超車所需的時間。', r'Find the time needed to complete the overtaking.',
       r'$20t+\frac12(2.0)t^2-20t=40$ (1M)，$t=%s$ s (1A)' % sf(t, 3), r'$20t+\frac12(2.0)t^2-20t=40$ (1M), $t=%s$ s (1A)' % sf(t, 3), '1M+1A'),
     P(2, 3, r'求汽車在超車期間移動的距離。', r'Find the distance travelled by the car during the overtaking.',
       r'$20(%s)+\frac12(2.0)(%s)^2$ (1M) $=%s$ m (1A)' % (sf(t, 3), sf(t, 3), sf(dc, 3)), r'$20(%s)+\frac12(2.0)(%s)^2$ (1M) $=%s$ m (1A)' % (sf(t, 3), sf(t, 3), sf(dc, 3)), '1M+1A'),
     P(2, 3, r'超車開始時，對面線有一輛汽車以 25 %s 迎面駛來。兩車開始時最少要相距多遠，汽車才可以在相遇前完成超車？' % MS, r'At the start of overtaking, a car in the opposite lane is approaching at 25 %s. What is the minimum distance between the two cars at the start so that the overtaking is completed before they meet?' % MS,
       r'對面汽車移動 $25\times%s=%s$ m (1M)；最少相距 $%s+%s\approx%s$ m（接受 324–325 m）(1A)' % (sf(t, 3), sf(vo * t, 3), sf(dc, 3), sf(vo * t, 3), sf(dc + vo * t, 3)),
       r'the oncoming car moves $25\times%s=%s$ m (1M); minimum distance $%s+%s\approx%s$ m (accept 324–325 m) (1A)' % (sf(t, 3), sf(vo * t, 3), sf(dc, 3), sf(vo * t, 3), sf(dc + vo * t, 3)), '1M+1A')],
    **figs(lambda L_: road(L_, -0.3, 8.0, [car(2.0, RLAB[L_]['car'], v='20 ' + MS), car(5.6, RLAB[L_]['truck'], w=2.0, v='20 ' + MS)]))))

# T-SQ20 難：v–t 圖剎車與酒後駕駛
u, tr, tb = 15, 0.6, 3.6
dt = u * tr
db = 0.5 * u * (tb - tr)
a = u / (tb - tr)
tr2 = 1.5
Q.append(sq(T, 3,
    r'一名司機看見前方有危險後剎車。下圖是汽車由司機看見危險的一刻起的速度–時間線圖。',
    r'A driver sees a hazard ahead and brakes. The figure shows the velocity–time graph of the car from the moment the driver sees the hazard.',
    [P(1, 2, r'由線圖求思考距離。', r'Find the thinking distance from the graph.',
       r'$15\times0.6=%s$ m' % sf(dt, 2), r'$15\times0.6=%s$ m' % sf(dt, 2), '1A'),
     P(2, 3, r'求剎車距離及剎車時的減速度。', r'Find the braking distance and the deceleration during braking.',
       r'剎車距離 $=\frac12(15)(3.6-0.6)=%s$ m (1A)；減速度 $=\dfrac{15}{3.0}=%s$ %s (1A)' % (sf(db, 3), sf(a, 2), MS2), r'braking distance $=\frac12(15)(3.6-0.6)=%s$ m (1A); deceleration $=\dfrac{15}{3.0}=%s$ %s (1A)' % (sf(db, 3), sf(a, 2), MS2), '1A+1A'),
     P(2, 4, r'若司機喝酒後反應時間為 1.5 s，而剎車時的減速度不變，描述線圖會怎樣改變，並求停車距離增加了多少。', r'If the reaction time of the driver becomes 1.5 s after drinking alcohol while the deceleration is unchanged, describe how the graph changes and find the increase in the stopping distance.',
       r'水平部分延長至 1.5 s，斜線斜率不變，向右平移至 4.5 s 才到零 (1)；增加 $15\times(1.5-0.6)=%s$ m (1A)' % sf(u * (tr2 - tr), 3), r'the horizontal part extends to 1.5 s; the sloping line keeps the same slope and shifts to the right, reaching zero at 4.5 s (1); increase $=15\times(1.5-0.6)=%s$ m (1A)' % sf(u * (tr2 - tr), 3), '1+1A'),
     P(1, 2, r'若路面濕滑（反應時間 0.6 s 不變），線圖哪一部分會改變？', r'If the road is wet (reaction time unchanged at 0.6 s), which part of the graph would change?',
       r'剎車部分：斜線較平（減速度較小），較遲才到零；水平部分不變', r'the braking part: the sloping line is less steep (smaller deceleration) and reaches zero later; the horizontal part is unchanged', '1')],
    fig=graph([([(0, 15), (0.6, 15), (3.6, 0)], 'very thick')], 4.2, 17, [(0.6, '0.6'), (3.6, '3.6')], [(15, '15')], guides=[(0.6, 15)])))

# =====================================================================
# SQ：量度加速度及 g 的實驗（exp）10 題
# =====================================================================
T = 'exp'

# E-SQ1 易：紙帶
L5 = [1.5, 2.5, 3.5, 4.5]
xs = [0.0]
for Lk in L5:
    for i in range(5):
        xs.append(xs[-1] + Lk / 5)
v1, v4 = L5[0] / 100 / 0.1, L5[3] / 100 / 0.1
acc = (v4 - v1) / 0.3
Q.append(sq(T, 1,
    r'一部手推車沿斜跑道滑下，拖著紙帶通過每秒打 50 點的打點計時器。紙帶被分成四段，每段有 5 個點距，各段長度如下圖所示。',
    r'A trolley runs down an inclined runway, pulling a tape through a ticker-tape timer that makes 50 dots per second. The tape is divided into four sections of 5 dot-intervals each, with lengths shown below.',
    [P(1, 2, r'每段紙帶代表多少時間？', r'What time interval does each section represent?',
       r'$5\times0.02=0.10$ s', r'$5\times0.02=0.10$ s', '1A'),
     P(2, 3, r'求手推車在第一段和第四段的平均速度。', r'Find the average velocities of the trolley in the first and the fourth sections.',
       r'$\dfrac{0.015}{0.10}=%s$ %s (1A)；$\dfrac{0.045}{0.10}=%s$ %s (1A)' % (sf(v1, 2), MS, sf(v4, 2), MS), r'$\dfrac{0.015}{0.10}=%s$ %s (1A); $\dfrac{0.045}{0.10}=%s$ %s (1A)' % (sf(v1, 2), MS, sf(v4, 2), MS), '1A+1A'),
     P(2, 3, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
       r'兩個平均速度相隔 $3\times0.10=0.30$ s (1M)；$a=\dfrac{%s-%s}{0.30}=%s$ %s (1A)' % (sf(v4, 2), sf(v1, 2), sf(acc, 2), MS2), r'the two average velocities are $3\times0.10=0.30$ s apart (1M); $a=\dfrac{%s-%s}{0.30}=%s$ %s (1A)' % (sf(v4, 2), sf(v1, 2), sf(acc, 2), MS2), '1M+1A')],
    **figs(tape, xs, k=0.65, marks=[0, 5, 10, 15, 20], dims=[(0, 5, '1.5 cm'), (5, 10, '2.5 cm'), (10, 15, '3.5 cm'), (15, 20, '4.5 cm')])))

# E-SQ2 易：單一光閘
cl, tb, a = 0.080, 0.10, 0.50
v = cl / tb
d = v ** 2 / (2 * a)
Q.append(sq(T, 1,
    r'一部手推車在斜跑道上由靜止釋放。車上固定了一張長 8.0 cm 的卡，卡通過光閘時遮光 0.10 s（見下圖，不按比例）。',
    r'A trolley is released from rest on an inclined runway. A card of length 8.0 cm is fixed on the trolley, and the card blocks the light gate for 0.10 s (see the figure, not to scale).',
    [P(1, 2, r'求手推車通過光閘時的速率。', r'Find the speed of the trolley as it passes through the light gate.',
       r'$\dfrac{0.080}{0.10}=%s$ %s' % (sf(v, 2), MS), r'$\dfrac{0.080}{0.10}=%s$ %s' % (sf(v, 2), MS), '1A'),
     P(1, 2, r'為甚麼用較窄的卡可以令量得的速率更準確？', r'Why does a narrower card give a more accurate value of the speed?',
       r'遮光時間較短，量得的平均速率更接近手推車在光閘位置的瞬時速率', r'the blocking time is shorter, so the average speed measured is closer to the instantaneous speed at the gate', '1'),
     P(2, 3, r'已知手推車的加速度為 0.50 %s，求釋放點與光閘之間的距離。' % MS2, r'Given that the acceleration of the trolley is 0.50 %s, find the distance between the point of release and the light gate.' % MS2,
       r'$%s^2=0+2(0.50)s$ (1M)，$s=%s$ m (1A)' % (sf(v, 2), sf(d, 2)), r'$%s^2=0+2(0.50)s$ (1M), $s=%s$ m (1A)' % (sf(v, 2), sf(d, 2)), '1M+1A')],
    **figs(lightgate, 1, card='8.0 cm')))

# E-SQ3 易：頻閃位置表（手推車）
ts = [0, 0.2, 0.4, 0.6, 0.8]
a0 = 2.0
ss = [0.5 * a0 * t ** 2 for t in ts]
gaps = [ss[i + 1] - ss[i] for i in range(4)]
Q.append(sq(T, 1,
    r'一部手推車在水平跑道上由靜止開始被一條橡筋拉動。用頻閃照片記錄手推車的位置，結果如下表。',
    r'A trolley on a horizontal runway is pulled from rest by an elastic cord. Its positions are recorded with a multiflash photograph, as shown in the table.',
    [P(2, 3, r'求手推車在每 0.2 s 內移動的距離，並指出這些數據如何顯示手推車作勻加速運動。', r'Find the distance travelled by the trolley in each 0.2 s interval, and state how the data show that the trolley moves with uniform acceleration.',
       r'%s m (1)；每段比前一段多 %s m，增加量不變，所以是勻加速 (1)' % ('、'.join(sf(x, 2) for x in gaps), sf(gaps[1] - gaps[0], 2)),
       r'%s m (1); each increases by %s m, a constant amount, so the acceleration is uniform (1)' % (', '.join(sf(x, 2) for x in gaps), sf(gaps[1] - gaps[0], 2)), '1+1'),
     P(2, 3, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
       r'$s=\frac12at^2$：$0.64=\frac12a(0.8)^2$ (1M)，$a=%s$ %s (1A)' % (sf(a0, 2), MS2), r'$s=\frac12at^2$: $0.64=\frac12a(0.8)^2$ (1M), $a=%s$ %s (1A)' % (sf(a0, 2), MS2), '1M+1A')],
    fig_zh=table([(r'$t$ / s', [g(t) for t in ts]), (r'位置 / m', [sf(x, 2) if x else '0' for x in ss])], hw=1.9, cw=1.2),
    fig_en=table([(r'$t$ / s', [g(t) for t in ts]), (r'position / m', [sf(x, 2) if x else '0' for x in ss])], hw=2.1, cw=1.2)))

# E-SQ4 中：電磁鐵與計時器量 g
hs = [0.20, 0.40, 0.60, 0.80, 1.00]
g0 = 9.75
tsm = [float(sf(math.sqrt(2 * h / g0), 3)) for h in hs]
gg = 2 * hs[-1] / tsm[-1] ** 2
Q.append(sq(T, 2,
    r'在一個量度 $g$ 的實驗中，一個鋼球由電磁鐵釋放，同時電子計時器開始計時；鋼球撞開下方的活門時計時器停止。學生改變下落高度 $h$，量得時間 $t$，結果如下表。',
    r'In an experiment to measure $g$, a steel ball is released from an electromagnet and an electronic timer starts at the same time; the timer stops when the ball hits a trapdoor below. The student changes the height of fall $h$ and measures the time $t$, as shown in the table.',
    [P(1, 2, r'應繪畫哪兩個量的線圖，才可以得到一條穿過原點的直線？', r'Which two quantities should be plotted to obtain a straight line through the origin?',
       r'$h$ 對 $t^2$（因 $h=\frac12gt^2$）', r'$h$ against $t^2$ (since $h=\frac12gt^2$)', '1'),
     P(2, 3, r'用 $h=1.00$ m 的數據估算 $g$。', r'Estimate $g$ using the data for $h=1.00$ m.',
       r'$1.00=\frac12g(%s)^2$ (1M)，$g=%s$ %s (1A)' % (sf(tsm[-1], 3), sf(gg, 3), MS2), r'$1.00=\frac12g(%s)^2$ (1M), $g=%s$ %s (1A)' % (sf(tsm[-1], 3), sf(gg, 3), MS2), '1M+1A'),
     P(2, 3, r'建議兩個可以提高實驗準確度的方法。', r'Suggest two ways to improve the accuracy of the experiment.',
       r'每個高度重複量度取平均；用細小而密度大的球減少空氣阻力；由球底量度 $h$；視線與米尺垂直（任何兩項，各 1）', r'repeat and average for each height; use a small dense ball to reduce air resistance; measure $h$ from the bottom of the ball; read the rule at eye level (any two, 1 each)', '1+1')],
    fig=table([(r'$h$ / m', ['%.2f' % h for h in hs]), (r'$t$ / s', [sf(t, 3) for t in tsm])], hw=1.7, cw=1.25)))

# E-SQ5 中：兩個光閘數據
cl, t1, t2, tg = 0.050, 0.050, 0.031, 0.40
u, v = cl / t1, cl / t2
acc = (float(sf(v, 3)) - u) / tg
Q.append(sq(T, 2,
    r'一部手推車沿斜跑道滑下，先後通過兩個光閘（見下圖，不按比例）。車上卡的長度為 5.0 cm。實驗數據如下：卡通過光閘 1 的遮光時間 0.050 s；通過光閘 2 的遮光時間 0.031 s；卡由光閘 1 到達光閘 2 需時 0.40 s。',
    r'A trolley runs down an inclined runway and passes two light gates (see the figure, not to scale). The card on the trolley is 5.0 cm long. The data are: time blocked at light gate 1 = 0.050 s; time blocked at light gate 2 = 0.031 s; time from light gate 1 to light gate 2 = 0.40 s.',
    [P(2, 3, r'求手推車通過兩個光閘時的速率。', r'Find the speeds of the trolley at the two light gates.',
       r'$\dfrac{0.050}{0.050}=%s$ %s (1A)；$\dfrac{0.050}{0.031}=%s$ %s (1A)' % (sf(u, 2), MS, sf(v, 3), MS), r'$\dfrac{0.050}{0.050}=%s$ %s (1A); $\dfrac{0.050}{0.031}=%s$ %s (1A)' % (sf(u, 2), MS, sf(v, 3), MS), '1A+1A'),
     P(2, 3, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
       r'$a=\dfrac{%s-%s}{0.40}$ (1M) $=%s$ %s (1A)' % (sf(v, 3), sf(u, 2), sf(acc, 3), MS2), r'$a=\dfrac{%s-%s}{0.40}$ (1M) $=%s$ %s (1A)' % (sf(v, 3), sf(u, 2), sf(acc, 3), MS2), '1M+1A'),
     P(1, 2, r'若改用一張長 10 cm 的卡，量得的加速度會較準確還是較不準確？解釋你的答案。', r'If a card of length 10 cm were used instead, would the measured acceleration be more or less accurate? Explain.',
       r'較不準確：遮光時間較長，量得的平均速率與瞬時速率相差較大', r'less accurate: the blocking time is longer, so the average speed measured differs more from the instantaneous speed', '1')],
    **figs(lightgate, 2, card='5.0 cm')))

# E-SQ6 中：數據記錄器 v–t 圖（斜面後水平面）
v1, t1, t2 = 1.2, 2.0, 6.0
Q.append(sq(T, 2,
    r'一部手推車在斜面頂部由靜止釋放，滑到斜面底後在粗糙的水平面上繼續前進直至停下。運動感應器和數據記錄器得出下面的速度–時間線圖。',
    r'A trolley is released from rest at the top of a slope. After reaching the bottom it continues on a rough horizontal surface until it stops. A motion sensor and data logger give the velocity–time graph below.',
    [P(1, 2, r'求手推車在斜面上的加速度。', r'Find the acceleration of the trolley on the slope.',
       r'$\dfrac{1.2}{2.0}=%s$ %s' % (sf(v1 / t1, 2), MS2), r'$\dfrac{1.2}{2.0}=%s$ %s' % (sf(v1 / t1, 2), MS2), '1A'),
     P(1, 2, r'求手推車在水平面上的減速度。', r'Find the deceleration of the trolley on the horizontal surface.',
       r'$\dfrac{1.2}{6.0-2.0}=%s$ %s' % (sf(v1 / (t2 - t1), 2), MS2), r'$\dfrac{1.2}{6.0-2.0}=%s$ %s' % (sf(v1 / (t2 - t1), 2), MS2), '1A'),
     P(2, 3, r'求手推車由釋放至停下移動的總距離。', r'Find the total distance travelled by the trolley from release until it stops.',
       r'面積 $=\frac12(6.0)(1.2)$ (1M) $=%s$ m (1A)' % sf(0.5 * t2 * v1, 2), r'area $=\frac12(6.0)(1.2)$ (1M) $=%s$ m (1A)' % sf(0.5 * t2 * v1, 2), '1M+1A'),
     P(1, 2, r'由線圖指出手推車在水平面上受到阻力的證據。', r'From the graph, give evidence that the trolley experiences a resistive force on the horizontal surface.',
       r'在 2.0 s 後速度均勻減小（線的斜率為負），手推車在減速', r'after 2.0 s the velocity decreases uniformly (negative slope), so the trolley is decelerating', '1')],
    fig=graph([([(0, 0), (2, 1.2), (6, 0)], 'very thick')], 6.8, 1.45, [(2, '2.0'), (6, '6.0')], [(1.2, '1.2')], guides=[(2, 1.2)])))

# E-SQ7 中：直尺量反應時間數據
tri = [16.2, 18.5, 17.1, 19.0, 17.7]
avg = sum(tri) / len(tri)
tr = math.sqrt(2 * float(sf(avg, 3)) / 100 / G)
Q.append(sq(T, 2,
    r'兩名學生用直尺量度反應時間：一人放開直尺，另一人看見直尺下落後立即捏住，記錄直尺下落的距離。重複五次的結果如下表。（$g=9.81$ %s）' % MS2,
    r'Two students measure reaction time with a ruler: one releases the ruler and the other catches it as soon as he sees it fall, and the distance fallen by the ruler is recorded. The results of five trials are shown in the table. ($g=9.81$ %s)' % MS2,
    [P(1, 2, r'求直尺下落距離的平均值。', r'Find the mean distance fallen by the ruler.',
       r'$\dfrac{%s}{5}=%s$ cm' % (sf(sum(tri), 3), sf(avg, 3)), r'$\dfrac{%s}{5}=%s$ cm' % (sf(sum(tri), 3), sf(avg, 3)), '1A'),
     P(2, 3, r'求該學生的反應時間。', r'Find the reaction time of the student.',
       r'$%s=\frac12(9.81)t^2$ (1M)，$t=%s$ s (1A)' % (sf(float(sf(avg, 3)) / 100, 3), sf(tr, 3)), r'$%s=\frac12(9.81)t^2$ (1M), $t=%s$ s (1A)' % (sf(float(sf(avg, 3)) / 100, 3), sf(tr, 3)), '1M+1A'),
     P(1, 2, r'為甚麼要重複量度並取平均值？', r'Why should the measurement be repeated and the mean taken?',
       r'減少隨機誤差（每次反應時間略有不同）', r'to reduce random errors (the reaction time varies slightly each time)', '1'),
     P(1, 2, r'若該學生以 15 %s 駕駛，他的思考距離是多少？' % MS, r'If this student drives at 15 %s, what is his thinking distance?' % MS,
       r'$15\times%s=%s$ m' % (sf(tr, 3), sf(15 * float(sf(tr, 3)), 3)), r'$15\times%s=%s$ m' % (sf(tr, 3), sf(15 * float(sf(tr, 3)), 3)), '1A')],
    fig_zh=table([('次數', ['1', '2', '3', '4', '5']), ('下落距離 / cm', [sf(x, 3) for x in tri])], hw=2.9, cw=1.2),
    fig_en=table([('trial', ['1', '2', '3', '4', '5']), ('distance / cm', [sf(x, 3) for x in tri])], hw=2.6, cw=1.2)))

# E-SQ8 中：頻閃照片求 g
pos = [2.0, 6.0, 12.5, 21.4, 32.8]
gaps = [round(pos[i + 1] - pos[i], 1) for i in range(4)]
Tf = 0.05
dsm = (gaps[3] - gaps[0]) / 3
gg = dsm / 100 / Tf ** 2
v3 = (pos[3] - pos[1]) / 100 / (2 * Tf)
Q.append(sq(T, 2,
    r'一部每秒閃 20 次的頻閃燈拍下一個下落中的小球，下表列出各影像在米尺上的讀數。',
    r'A multiflash photograph of a small falling ball is taken with a stroboscope flashing 20 times per second. The table shows the metre-rule readings of the images.',
    [P(1, 2, r'求相鄰影像之間的距離。', r'Find the distances between successive images.',
       r'%s cm' % '、'.join(sf(x, 2) if x < 10 else sf(x, 3) for x in gaps), r'%s cm' % ', '.join(sf(x, 2) if x < 10 else sf(x, 3) for x in gaps), '1A'),
     P(2, 3, r'利用 $\Delta s=gT^2$（$\Delta s$ 為相鄰距離之差的平均值，$T$ 為閃光間隔），求 $g$。', r'Using $\Delta s=gT^2$ ($\Delta s$ is the mean difference between successive distances and $T$ is the flash interval), find $g$.',
       r'$\Delta s=\dfrac{%s-%s}{3}=%s$ cm (1M)；$g=\dfrac{%s\times10^{-2}}{0.05^2}=%s$ %s（接受 9.87–9.88）(1A)' % (sf(gaps[3], 3), sf(gaps[0], 2), sf(dsm, 3), sf(dsm, 3), sf(gg, 3), MS2),
       r'$\Delta s=\dfrac{%s-%s}{3}=%s$ cm (1M); $g=\dfrac{%s\times10^{-2}}{0.05^2}=%s$ %s (accept 9.87–9.88) (1A)' % (sf(gaps[3], 3), sf(gaps[0], 2), sf(dsm, 3), sf(dsm, 3), sf(gg, 3), MS2), '1M+1A'),
     P(2, 3, r'估算小球在第 3 個影像位置時的速率。', r'Estimate the speed of the ball at the position of the 3rd image.',
       r'取第 2 至第 4 個影像之間的平均速度：$\dfrac{(21.4-6.0)\times10^{-2}}{2\times0.05}$ (1M) $=%s$ %s (1A)' % (sf(v3, 3), MS), r'average velocity between the 2nd and 4th images: $\dfrac{(21.4-6.0)\times10^{-2}}{2\times0.05}$ (1M) $=%s$ %s (1A)' % (sf(v3, 3), MS), '1M+1A')],
    fig_zh=table([('影像', ['1', '2', '3', '4', '5']), ('讀數 / cm', [sf(p, 2) if p < 10 else sf(p, 3) for p in pos])], hw=2.4),
    fig_en=table([('image', ['1', '2', '3', '4', '5']), ('reading / cm', [sf(p, 2) if p < 10 else sf(p, 3) for p in pos])], hw=2.4)))

# E-SQ9 難：s–t² 數據有系統誤差
sm = [0.30, 0.50, 0.70, 0.90]
c = 0.020
tm = [float(sf(math.sqrt(2 * (x + c) / G), 3)) for x in sm]
t2v = [t ** 2 for t in tm]
t2r = [float(sf(x, 3)) for x in t2v]
slope = (sm[-1] - sm[0]) / (t2r[-1] - t2r[0])
gg = 2 * slope
icpt = sm[0] - slope * t2r[0]
Q.append(sq(T, 3,
    r'一名學生用電磁鐵、活門及電子計時器，量度一個鋼球由靜止落下不同距離 $s$ 所需的時間 $t$，結果如下表。',
    r'Using an electromagnet, a trapdoor and an electronic timer, a student measures the times $t$ taken by a steel ball to fall different distances $s$ from rest. The results are shown in the table.',
    [P(1, 2, r'計算每組數據的 $t^2$（取三位有效數字）。', r'Calculate $t^2$ for each set of data (to 3 significant figures).',
       r'%s s$^2$' % '、'.join(sf(x, 3) for x in t2v), r'%s s$^2$' % ', '.join(sf(x, 3) for x in t2v), '1A'),
     P(2, 3, r'用第一組和最後一組數據求 $s$ 對 $t^2$ 線圖的斜率，從而求 $g$。', r'Using the first and the last sets of data, find the slope of the graph of $s$ against $t^2$, and hence find $g$.',
       r'斜率 $=\dfrac{0.90-0.30}{%s-%s}=%s$ %s (1M)；$g=2\times\text{斜率}=%s$ %s（接受 9.80–9.85）(1A)' % (sf(t2r[-1], 3), sf(t2r[0], 3), sf(slope, 3), MS2, sf(gg, 3), MS2),
       r'slope $=\dfrac{0.90-0.30}{%s-%s}=%s$ %s (1M); $g=2\times\text{slope}=%s$ %s (accept 9.80–9.85) (1A)' % (sf(t2r[-1], 3), sf(t2r[0], 3), sf(slope, 3), MS2, sf(gg, 3), MS2), '1M+1A'),
     P(2, 3, r'把數據繪成 $s$ 對 $t^2$ 的線圖，發現直線不穿過原點，而是與 $s$ 軸相交於負值。提出一個可能的原因，並指出這會否影響 (b) 所得的 $g$。', r'When the data are plotted as a graph of $s$ against $t^2$, the straight line does not pass through the origin but cuts the $s$-axis at a negative value. Suggest a possible reason, and state whether this affects the value of $g$ found in (b).',
       r'每次量得的 $s$ 都比球實際下落的距離少了一個固定數值 $c$（例如活門要被球壓下一小段距離計時器才停止，或量度 $s$ 的起點錯了），$s=\frac12gt^2-c$ (1)；斜率不變，$g$ 不受影響 (1)',
       r'each measured $s$ is smaller than the actual distance fallen by a fixed amount $c$ (e.g. the trapdoor must be pushed down a little before the timer stops, or $s$ is measured from the wrong starting point), so $s=\frac12gt^2-c$ (1); the slope is unchanged, so $g$ is not affected (1)', '1+1')],
    fig=table([(r'$s$ / m', [sf(x, 2) for x in sm]), (r'$t$ / s', [sf(t, 3) for t in tm])], hw=1.7, cw=1.3)))
assert icpt < 0

# E-SQ10 難：光閘量自由落體
db = 0.0250
hs = [0.20, 0.40, 0.60, 0.80]
tb = [float(sf(db / math.sqrt(2 * G * h), 3)) for h in hs]
vv = [db / t for t in tb]
v1r, v4r = float(sf(vv[0], 3)), float(sf(vv[-1], 3))
gg = (v4r ** 2 - v1r ** 2) / (2 * (hs[-1] - hs[0]))
Q.append(sq(T, 3,
    r'一個直徑 2.50 cm 的鋼球由靜止釋放，豎直下落並通過一個光閘。改變釋放點至光閘的高度 $h$，量得鋼球的遮光時間 $\Delta t$，結果如下表。',
    r'A steel ball of diameter 2.50 cm is released from rest and falls vertically through a light gate. The height $h$ from the point of release to the light gate is varied and the time $\Delta t$ for which the ball blocks the light is measured, as shown in the table.',
    [P(1, 2, r'求 $h=0.20$ m 及 $h=0.80$ m 時鋼球通過光閘的速率。', r'Find the speeds of the ball at the light gate for $h=0.20$ m and $h=0.80$ m.',
       r'$\dfrac{0.0250}{%s}=%s$ %s；$\dfrac{0.0250}{%s}=%s$ %s' % (sf(tb[0], 3), sf(vv[0], 3), MS, sf(tb[-1], 3), sf(vv[-1], 3), MS),
       r'$\dfrac{0.0250}{%s}=%s$ %s; $\dfrac{0.0250}{%s}=%s$ %s' % (sf(tb[0], 3), sf(vv[0], 3), MS, sf(tb[-1], 3), sf(vv[-1], 3), MS), '1A'),
     P(2, 3, r'利用 (a) 的結果求 $g$。', r'Using the results of (a), find $g$.',
       r'$v_2^2=v_1^2+2g(0.80-0.20)$ (1M)；$g=\dfrac{%s^2-%s^2}{2\times0.60}=%s$ %s（接受 9.78–9.82）(1A)' % (sf(v4r, 3), sf(v1r, 3), sf(gg, 3), MS2),
       r'$v_2^2=v_1^2+2g(0.80-0.20)$ (1M); $g=\dfrac{%s^2-%s^2}{2\times0.60}=%s$ %s (accept 9.78–9.82) (1A)' % (sf(v4r, 3), sf(v1r, 3), sf(gg, 3), MS2), '1M+1A'),
     P(1, 2, r'為甚麼用 (a) 中兩個速率之差來求 $g$，比只用一組數據 $v^2=2gh$ 更好？', r'Why is it better to find $g$ from the two speeds in (a) than from one set of data using $v^2=2gh$?',
       r'量度 $h$ 時起點（球心或球底）不易確定，用兩組數據之差可以抵消這個固定誤差', r'the starting point for measuring $h$ (centre or bottom of the ball) is uncertain; using the difference of two sets cancels this fixed error', '1'),
     P(1, 2, r'若改用直徑較大的球，量得的速率會較準確還是較不準確？', r'Would the measured speeds be more or less accurate if a ball of larger diameter were used?',
       r'較不準確：遮光時間較長，量得的是較長時間內的平均速率', r'less accurate: the blocking time is longer, so the speed measured is an average over a longer time', '1')],
    fig=table([(r'$h$ / m', [sf(h, 2) for h in hs]), (r'$\Delta t$ / s', [sf(t, 3) for t in tb])], hw=1.7, cw=1.65)))

# =====================================================================
# S：短計算 two 13 題、exp 7 題
# =====================================================================
T = 'two'

u, tr = 30.0, 0.45
Q.append(s(T, 1, 2, 2,
    r'一名司機以 30 %s 在高速公路上駕駛，他的反應時間為 0.45 s。求思考距離。' % MS,
    r'A driver is driving on a highway at 30 %s. His reaction time is 0.45 s. Find the thinking distance.' % MS,
    r'思考距離 $=ut=30\times0.45$ (1M) $=%s$ m (1A)' % sf(u * tr, 3), r'thinking distance $=ut=30\times0.45$ (1M) $=%s$ m (1A)' % sf(u * tr, 3)))

u, a = 12.0, 3.0
Q.append(s(T, 1, 2, 3,
    r'一部單車以 12 %s 行駛，剎車後以 3.0 %s 的勻減速度停下。求剎車距離。' % (MS, MS2),
    r'A bicycle moving at 12 %s brakes and stops with a uniform deceleration of 3.0 %s. Find the braking distance.' % (MS, MS2),
    r'$0=12^2+2(-3.0)s$ (1M)，$s=%s$ m (1A)' % sf(u ** 2 / (2 * a), 2), r'$0=12^2+2(-3.0)s$ (1M), $s=%s$ m (1A)' % sf(u ** 2 / (2 * a), 2)))

v, t1, t2 = 9.0, 6.0, 20.0
d = 0.5 * v * t1 + v * t2
Q.append(s(T, 1, 2, 3,
    r'一部玩具車由靜止開始勻加速，6.0 s 後速率達到 9.0 %s，然後以此速率勻速行駛 20 s。求玩具車共移動了多遠。' % MS,
    r'A toy car starts from rest and accelerates uniformly, reaching 9.0 %s after 6.0 s. It then moves at this speed for 20 s. Find the total distance travelled by the toy car.' % MS,
    r'$\frac12(0+9.0)(6.0)+9.0\times20$ (1M) $=27+180=%s$ m (1A)' % sf(d, 3), r'$\frac12(0+9.0)(6.0)+9.0\times20$ (1M) $=27+180=%s$ m (1A)' % sf(d, 3)))

gap, v1, v2 = 30.0, 3.0, 5.0
Q.append(s(T, 1, 2, 3,
    r'甲在乙前方 30 m 處，以 3.0 %s 的勻速沿跑道跑步。乙以 5.0 %s 的勻速向同一方向追趕。求乙需時多久才追上甲。' % (MS, MS),
    r'Runner A is 30 m ahead of runner B and runs along a track at a uniform speed of 3.0 %s. B chases A in the same direction at a uniform speed of 5.0 %s. Find the time taken for B to catch up with A.' % (MS, MS),
    r'$5.0t=30+3.0t$ (1M)，$t=%s$ s (1A)' % sf(gap / (v2 - v1), 2), r'$5.0t=30+3.0t$ (1M), $t=%s$ s (1A)' % sf(gap / (v2 - v1), 2)))

u, tr, a = 54 / 3.6, 0.80, 7.5
S = u * tr + u ** 2 / (2 * a)
Q.append(s(T, 2, 3, 4,
    r'一輛的士以 54 km h$^{-1}$ 行駛。司機的反應時間為 0.80 s，剎車時減速度為 7.5 %s。求停車距離。' % MS2,
    r'A taxi is moving at 54 km h$^{-1}$. The reaction time of the driver is 0.80 s and the deceleration during braking is 7.5 %s. Find the stopping distance.' % MS2,
    r'$u=\dfrac{54}{3.6}=15$ %s (1M)；$15\times0.80+\dfrac{15^2}{2\times7.5}$ (1M) $=12+15=%s$ m (1A)' % (MS, sf(S, 2)),
    r'$u=\dfrac{54}{3.6}=15$ %s (1M); $15\times0.80+\dfrac{15^2}{2\times7.5}$ (1M) $=12+15=%s$ m (1A)' % (MS, sf(S, 2))))

u, a, v, t2 = 16.0, 0.40, 8.0, 60.0
s1 = (u ** 2 - v ** 2) / (2 * a)
Q.append(s(T, 2, 3, 4,
    r'一列火車以 16 %s 行駛，以 0.40 %s 的勻減速度減速至 8.0 %s，然後以 8.0 %s 勻速行駛 60 s。求火車在這兩段共移動了多遠。' % (MS, MS2, MS, MS),
    r'A train moving at 16 %s decelerates uniformly at 0.40 %s to 8.0 %s, and then moves at 8.0 %s for 60 s. Find the total distance travelled by the train in these two stages.' % (MS, MS2, MS, MS),
    r'$8.0^2=16^2-2(0.40)s_1$，$s_1=%s$ m (1M)；$s_2=8.0\times60=480$ m (1M)；共 %s m (1A)' % (sf(s1, 3), sf(s1 + v * t2, 3)),
    r'$8.0^2=16^2-2(0.40)s_1$, $s_1=%s$ m (1M); $s_2=8.0\times60=480$ m (1M); total %s m (1A)' % (sf(s1, 3), sf(s1 + v * t2, 3))))

vC, a = 13.0, 2.0
t = 2 * vC / a
Q.append(s(T, 2, 3, 4,
    r'一輛汽車以 13 %s 的勻速經過一部停在路旁的電單車。就在這一刻，電單車由靜止開始以 2.0 %s 的勻加速度沿同一方向追趕。求電單車追上汽車時離出發點多遠。' % (MS, MS2),
    r'A car moving at a uniform speed of 13 %s passes a parked motorcycle. At that instant the motorcycle starts from rest and accelerates uniformly at 2.0 %s in the same direction. Find how far from the starting point the motorcycle is when it catches up with the car.' % (MS, MS2),
    r'$13t=\frac12(2.0)t^2$ (1M)，$t=%s$ s (1M)；距離 $=13\times%s=%s$ m (1A)' % (sf(t, 2), sf(t, 2), sf(vC * t, 3)),
    r'$13t=\frac12(2.0)t^2$ (1M), $t=%s$ s (1M); distance $=13\times%s=%s$ m (1A)' % (sf(t, 2), sf(t, 2), sf(vC * t, 3))))

u, L, tr = 26.0, 75.0, 0.50
sb = L - u * tr
a = u ** 2 / (2 * sb)
Q.append(s(T, 2, 3, 4,
    r'一輛汽車以 26 %s 行駛，司機看見前方 75 m 處有塌樹擋路，經 0.50 s 反應時間後剎車。剎車時的減速度最少要多大，汽車才不會撞到塌樹？' % MS,
    r'A car is moving at 26 %s. The driver sees a fallen tree blocking the road 75 m ahead and brakes after a reaction time of 0.50 s. What is the minimum deceleration needed so that the car does not hit the tree?' % MS,
    r'可剎車距離 $=75-26\times0.50=%s$ m (1M)；$0=26^2-2a(%s)$ (1M)，$a=%s$ %s (1A)' % (sf(sb, 2), sf(sb, 2), sf(a, 3), MS2),
    r'distance available for braking $=75-26\times0.50=%s$ m (1M); $0=26^2-2a(%s)$ (1M), $a=%s$ %s (1A)' % (sf(sb, 2), sf(sb, 2), sf(a, 3), MS2)))

u, a, L = 16.0, 8.0, 25.0
sb = u ** 2 / (2 * a)
trm = (L - sb) / u
Q.append(s(T, 2, 3, 4,
    r'一輛汽車以 16 %s 行駛，剎車時的減速度為 8.0 %s。司機看見前方 25 m 處有障礙物。司機的反應時間最長可以是多少，汽車才能及時停下？' % (MS, MS2),
    r'A car is moving at 16 %s and its deceleration during braking is 8.0 %s. The driver sees an obstacle 25 m ahead. What is the longest reaction time the driver can have so that the car stops in time?' % (MS, MS2),
    r'剎車距離 $=\dfrac{16^2}{2\times8.0}=%s$ m (1M)；思考距離最多 $25-%s=%s$ m (1M)；$t=\dfrac{%s}{16}=%s$ s (1A)' % (sf(sb, 2), sf(sb, 2), sf(L - sb, 2), sf(L - sb, 2), sf(trm, 2)),
    r'braking distance $=\dfrac{16^2}{2\times8.0}=%s$ m (1M); thinking distance at most $25-%s=%s$ m (1M); $t=\dfrac{%s}{16}=%s$ s (1A)' % (sf(sb, 2), sf(sb, 2), sf(L - sb, 2), sf(L - sb, 2), sf(trm, 2))))

t1, v, T0 = 3.5, 9.8, 10.0
d = 0.5 * v * t1 + v * (T0 - t1)
Q.append(s(T, 2, 2, 3,
    r'一名短跑運動員由靜止起步，以勻加速度在 3.5 s 內達到 9.8 %s，之後保持這速率。求他在首 10 s 內跑了多遠。' % MS,
    r'A sprinter starts from rest and accelerates uniformly, reaching 9.8 %s in 3.5 s. He then keeps this speed. Find the distance he runs in the first 10 s.' % MS,
    r'$\frac12(9.8)(3.5)+9.8(10-3.5)$ (1M) $=%s$ m (1A)' % sf(d, 3), r'$\frac12(9.8)(3.5)+9.8(10-3.5)$ (1M) $=%s$ m (1A)' % sf(d, 3)))

vA, dt0, aB = 10.0, 2.0, 2.5
A_, B_, C_ = 0.5 * aB, -vA, -vA * dt0
t = (-B_ + math.sqrt(B_ ** 2 - 4 * A_ * C_)) / (2 * A_)
Q.append(s(T, 3, 3, 5,
    r'汽車 A 以 10 %s 的勻速經過 O 點。2.0 s 後，汽車 B 由靜止開始從 O 點以 2.5 %s 的勻加速度沿同一方向追趕。求 B 開出後需時多久才追上 A。' % (MS, MS2),
    r'Car A passes point O at a uniform speed of 10 %s. 2.0 s later, car B starts from rest at O and accelerates uniformly at 2.5 %s in the same direction. Find how long after B starts it catches up with A.' % (MS, MS2),
    r'$\frac12(2.5)t^2=10(t+2.0)$ (1M)；$1.25t^2-10t-20=0$ (1M)；$t=%s$ s（取正根）(1A)' % sf(t, 3),
    r'$\frac12(2.5)t^2=10(t+2.0)$ (1M); $1.25t^2-10t-20=0$ (1M); $t=%s$ s (positive root) (1A)' % sf(t, 3)))

S0, tr, a = 40.0, 0.60, 6.0
# u tr + u^2/(2a) = S0
qa, qb, qc = 1 / (2 * a), tr, -S0
u = (-qb + math.sqrt(qb ** 2 - 4 * qa * qc)) / (2 * qa)
Q.append(s(T, 3, 3, 5,
    r'一輛汽車的停車距離為 40 m。司機的反應時間為 0.60 s，剎車時的減速度為 6.0 %s。求汽車原來的速率。' % MS2,
    r'The stopping distance of a car is 40 m. The reaction time of the driver is 0.60 s and the deceleration during braking is 6.0 %s. Find the original speed of the car.' % MS2,
    r'$0.60u+\dfrac{u^2}{2\times6.0}=40$ (1M)；$u^2+7.2u-480=0$ (1M)；$u=%s$ %s (1A)' % (sf(u, 3), MS),
    r'$0.60u+\dfrac{u^2}{2\times6.0}=40$ (1M); $u^2+7.2u-480=0$ (1M); $u=%s$ %s (1A)' % (sf(u, 3), MS)))
assert abs(u * tr + u ** 2 / (2 * a) - S0) < 1e-9

Tt, D = 30.0, 270.0
Q.append(s(T, 3, 2, 4,
    r'一部車由靜止開始勻加速，然後立即勻減速至靜止，全程需時 30 s，共移動了 270 m。求車在途中的最高速率。',
    r'A vehicle starts from rest, accelerates uniformly and then immediately decelerates uniformly to rest. The whole trip takes 30 s and covers 270 m. Find the maximum speed of the vehicle.',
    r'$v$–$t$ 圖是一個三角形：$270=\frac12(30)v_\text{max}$ (1M)，$v_\text{max}=%s$ %s (1A)' % (sf(2 * D / Tt, 2), MS),
    r'The $v$–$t$ graph is a triangle: $270=\frac12(30)v_\text{max}$ (1M), $v_\text{max}=%s$ %s (1A)' % (sf(2 * D / Tt, 2), MS)))

T = 'exp'
Q.append(s(T, 1, 2, 3,
    r'一個打點計時器每秒打 50 點。紙帶上第 1 點至第 11 點相距 12.0 cm。求紙帶在這段時間內的平均速率。',
    r'A ticker-tape timer makes 50 dots per second. Dot 1 and dot 11 on a tape are 12.0 cm apart. Find the average speed of the tape during this time.',
    r'時間 $=10\times0.02=0.20$ s (1M)；$v=\dfrac{0.120}{0.20}=%s$ %s (1A)' % (sf(0.12 / 0.2, 2), MS),
    r'time $=10\times0.02=0.20$ s (1M); $v=\dfrac{0.120}{0.20}=%s$ %s (1A)' % (sf(0.12 / 0.2, 2), MS)))

Q.append(s(T, 1, 2, 2,
    r'一張長 2.5 cm 的卡通過光閘時遮光 0.050 s。求卡通過光閘時的速率。',
    r'A card of length 2.5 cm blocks a light gate for 0.050 s. Find the speed of the card as it passes through the gate.',
    r'$v=\dfrac{0.025}{0.050}$ (1M) $=%s$ %s (1A)' % (sf(0.025 / 0.05, 2), MS), r'$v=\dfrac{0.025}{0.050}$ (1M) $=%s$ %s (1A)' % (sf(0.025 / 0.05, 2), MS)))

u, v, d = 0.45, 1.05, 0.40
a = (v ** 2 - u ** 2) / (2 * d)
Q.append(s(T, 2, 2, 3,
    r'一部手推車通過相距 0.40 m 的兩個光閘，量得的速率分別為 0.45 %s 和 1.05 %s。求手推車的加速度。' % (MS, MS),
    r'A trolley passes two light gates 0.40 m apart. The measured speeds are 0.45 %s and 1.05 %s respectively. Find the acceleration of the trolley.' % (MS, MS),
    r'$1.05^2=0.45^2+2a(0.40)$ (1M)，$a=%s$ %s (1A)' % (sf(a, 3), MS2), r'$1.05^2=0.45^2+2a(0.40)$ (1M), $a=%s$ %s (1A)' % (sf(a, 3), MS2)))

h = 0.215
t = math.sqrt(2 * h / G)
Q.append(s(T, 2, 2, 3,
    r'在一個量度反應時間的實驗中，直尺由靜止下落了 21.5 cm 才被捏住。求反應時間。（$g=9.81$ %s）' % MS2,
    r'In an experiment to measure reaction time, a ruler falls 21.5 cm from rest before it is caught. Find the reaction time. ($g=9.81$ %s)' % MS2,
    r'$0.215=\frac12(9.81)t^2$ (1M)，$t=%s$ s (1A)' % sf(t, 3), r'$0.215=\frac12(9.81)t^2$ (1M), $t=%s$ s (1A)' % sf(t, 3)))

k = 4.78
Q.append(s(T, 2, 2, 3,
    r'在一個自由落體實驗中，學生繪出下落距離 $s$ 對時間平方 $t^2$ 的線圖，得到一條穿過原點的直線，斜率為 4.78 %s。求 $g$。' % MS2,
    r'In a free-fall experiment, a student plots the distance fallen $s$ against the square of the time $t^2$ and obtains a straight line through the origin with a slope of 4.78 %s. Find $g$.' % MS2,
    r'$s=\frac12gt^2$，斜率 $=\frac12g$ (1M)；$g=2\times4.78=%s$ %s (1A)' % (sf(2 * k, 3), MS2), r'$s=\frac12gt^2$, slope $=\frac12g$ (1M); $g=2\times4.78=%s$ %s (1A)' % (sf(2 * k, 3), MS2)))

f, dsc = 25, 1.57
gg = dsc / 100 * f ** 2
Q.append(s(T, 2, 2, 3,
    r'一部每秒閃 25 次的頻閃燈拍下一個下落中的球。相鄰兩個影像之間的距離每次增加 1.57 cm。求重力加速度。',
    r'A multiflash photograph of a falling ball is taken with a stroboscope flashing 25 times per second. The distance between successive images increases by 1.57 cm each time. Find the acceleration due to gravity.',
    r'$T=\dfrac{1}{25}=0.04$ s；$\Delta s=gT^2$ (1M)：$g=\dfrac{0.0157}{0.04^2}=%s$ %s (1A)' % (sf(gg, 3), MS2), r'$T=\dfrac{1}{25}=0.04$ s; $\Delta s=gT^2$ (1M): $g=\dfrac{0.0157}{0.04^2}=%s$ %s (1A)' % (sf(gg, 3), MS2)))

l1, l4 = 1.8, 6.3
a = (l4 - l1) / 100 / 0.1 / 0.3
Q.append(s(T, 3, 3, 5,
    r'一條紙帶由每秒打 50 點的打點計時器打出，被剪成每段 5 個點距的紙條。第一段長 1.8 cm，第四段長 6.3 cm。假設物體作勻加速運動，求加速度。',
    r'A tape from a ticker-tape timer making 50 dots per second is cut into strips of 5 dot-intervals each. The first strip is 1.8 cm long and the fourth strip is 6.3 cm long. Assuming uniform acceleration, find the acceleration.',
    r'每段 0.10 s；平均速度 $0.18$ %s 及 $0.63$ %s (1M)；兩者相隔 $3\times0.10=0.30$ s (1M)；$a=\dfrac{0.63-0.18}{0.30}=%s$ %s (1A)' % (MS, MS, sf(a, 2), MS2),
    r'each strip lasts 0.10 s; average velocities $0.18$ %s and $0.63$ %s (1M); 0.30 s apart (1M); $a=\dfrac{0.63-0.18}{0.30}=%s$ %s (1A)' % (MS, MS, sf(a, 2), MS2)))


# =====================================================================
def _selfcheck():
    import collections
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k_ in ('opts', 'opts_zh', 'opts_en'):
                if k_ in q:
                    assert len(q[k_]) == 4 and len(set(q[k_])) == 4, q[k_]
                    for o in q[k_]:
                        assert not re.search(r'\d\.\d{5,}', o), o
            assert q['answer'] in 'ABCD'
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k_ in ('zh', 'en'):
            assert '上題' not in q[k_] and 'previous question' not in q[k_]
    c = collections.Counter((q['topic'], q['kind']) for q in Q)
    assert c == {('two', 'MC'): 33, ('two', 'SQ'): 20, ('two', 'S'): 13, ('exp', 'MC'): 17, ('exp', 'SQ'): 10, ('exp', 'S'): 7}, c
    dd = collections.Counter(q['diff'] for q in Q)
    assert 27 <= dd[1] <= 33 and 45 <= dd[2] <= 55 and 17 <= dd[3] <= 23, dd
    return dd, collections.Counter(q['answer'] for q in Q if q['kind'] == 'MC')


import re
_DD, _ANS = _selfcheck()
if __name__ == '__main__':
    print(_DD, _ANS, sum(1 for q in Q if any(k_.startswith('fig') for k_ in q)))
