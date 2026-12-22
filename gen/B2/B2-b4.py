# B2 新題（批次 B2-b4）：v–t 圖面積與斜率；運動線圖
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math, random

TOPICS = {'area': {'zh': 'v–t 圖面積與斜率', 'en': 'Area and slope of v–t graphs'},
          'graphs': {'zh': '運動線圖', 'en': 'Motion graphs'}}
T = 'area'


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
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def mn(x):
    """負數用真正的減號（數學模式內）。"""
    return x


# ---------------- v–t 計算 ----------------
def vat(pts, t):
    for (t1, v1), (t2, v2) in zip(pts, pts[1:]):
        if t1 <= t <= t2 and t2 > t1:
            return v1 + (v2 - v1) * (t - t1) / (t2 - t1)
    raise ValueError(t)


def _cut(pts, ta, tb):
    out = [(ta, vat(pts, ta))]
    for t, v in pts:
        if ta < t < tb:
            out.append((t, v))
    out.append((tb, vat(pts, tb)))
    return out


def disp(pts, ta=None, tb=None):
    """折線 v–t 圖在 [ta,tb] 的有向面積。"""
    ta = pts[0][0] if ta is None else ta
    tb = pts[-1][0] if tb is None else tb
    p = _cut(pts, ta, tb)
    return sum((t2 - t1) * (v1 + v2) / 2 for (t1, v1), (t2, v2) in zip(p, p[1:]))


def dist(pts, ta=None, tb=None):
    ta = pts[0][0] if ta is None else ta
    tb = pts[-1][0] if tb is None else tb
    p = _cut(pts, ta, tb)
    tot = 0.0
    for (t1, v1), (t2, v2) in zip(p, p[1:]):
        if v1 * v2 < 0:
            tc = t1 + (t2 - t1) * v1 / (v1 - v2)
            tot += abs(v1) * (tc - t1) / 2 + abs(v2) * (t2 - tc) / 2
        else:
            tot += abs((t2 - t1) * (v1 + v2) / 2)
    return tot


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
TL = r'$t$ / s'
VL = r'$v$ / m s$^{-1}$'
SL = r'$s$ / m'
AL = r'$a$ / m s$^{-2}$'


def graph(xmax, xmaj, ymin, ymax, ymaj, curves, xlab=TL, ylab=VL, u=0.8, uy=None, grid=False, minor=2,
          labels=(), guides=(), xt=None, yt=None, ticks=True, extra='', xlp='below'):
    """線圖。grid=True 時兩軸每主格同為 u cm（正方形格）。x 軸畫在 y = 0。
    curves: [(點列, 選項)]；labels: [(x, y, 文字, 位置)]；guides: [(x, y)] 由點到兩軸的虛線。
    xt / yt：只標這些刻度值（None = 每個主刻度）。"""
    uy = u if (uy is None or grid) else uy
    nx = round(xmax / xmaj)
    j0, j1 = round(ymin / ymaj), round(ymax / ymaj)
    X = lambda v: v / xmaj * u
    Y = lambda v: v / ymaj * uy
    b = PIC
    if grid:
        s = u / minor
        b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,%.4f) grid (%.4f,%.4f);' % (s, Y(ymin), X(xmax), Y(ymax))
        b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,%.4f) grid (%.4f,%.4f);' % (u, Y(ymin), X(xmax), Y(ymax))
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (X(xmax) + 0.5, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (min(Y(ymin), 0), Y(ymax) + 0.5, ylab)
    if ticks:
        xs = xt if xt is not None else [i * xmaj for i in range(1, nx + 1)]
        for x in xs:
            if ymin < 0:
                b += r'\draw (%.3f,0.06) -- (%.3f,-0.06); \node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(x), X(x), X(x), Y(ymin), g(x))
            else:
                b += r'\draw (%.3f,0) -- ++(0,-0.08) node[%s,inner sep=2pt] {%s};' % (X(x), xlp, g(x))
        ys = yt if yt is not None else [j * ymaj for j in range(j0, j1 + 1) if j != 0]
        for y in ys:
            b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,inner sep=2pt] {%s};' % (Y(y), ('$-$' + g(-y)) if y < 0 else g(y))
    b += r'\node[%s,inner sep=2pt] at (0,0) {0};' % ('left' if ymin < 0 else 'below left')
    for x, y in guides:
        b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (X(x), X(x), Y(y), Y(y))
    for pts, opt in curves:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y, t, pos in labels:
        b += r'\node[%s] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t)
    return b + extra + END


def smooth(f, t0, t1, n=40):
    return [(t0 + (t1 - t0) * i / n, f(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]


def mini(ox, oy, ylab, curves, cap, w=2.6, h=1.7, ymin=0.0, xlab='$t$', marks=()):
    """選擇題用的小線圖（不標數值）。curves 坐標為 0–1（y 可負，ymin 為 y 的最小值，比例 0–1 對 h）。"""
    s = ''
    y0 = oy + (-ymin) * h / (1 - ymin) if ymin < 0 else oy
    sc = h / (1 - ymin) if ymin < 0 else h
    s += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[right,inner sep=1pt] {%s};' % (ox, y0, ox + w, y0, xlab)
    s += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[above,inner sep=1pt] {%s};' % (ox, oy, ox, oy + h + 0.15, ylab)
    s += r'\node[below left,inner sep=1pt] at (%.3f,%.3f) {0};' % (ox, y0)
    for pts, opt in curves:
        s += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (ox + x * (w - 0.3), y0 + y * sc) for x, y in pts))
    for x, y, t, pos in marks:
        s += r'\node[%s,font=\footnotesize] at (%.3f,%.3f) {%s};' % (pos, ox + x * (w - 0.3), y0 + y * sc, t)
    s += r'\node[font=\bfseries] at (%.3f,%.3f) {%s};' % (ox + w / 2 - 0.1, oy - 0.45 - (y0 - oy) * 0, cap)
    return s


def panel4(items, top=''):
    """items: 四個 (ylab, curves, 選項 dict) 依 A–D 排列成 2×2。top：畫在上方的額外 TikZ。"""
    b = PIC + top
    pos = [(0, 0), (4.0, 0), (0, -3.2), (4.0, -3.2)]
    for (ylab, curves, kw), (ox, oy), c in zip(items, pos, 'ABCD'):
        b += mini(ox, oy, ylab, curves, c, **kw)
    return b + END


def table(rows, hw=2.4, cw=1.2, rh=0.62):
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node[text height=1.6ex,text depth=0.4ex] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[text height=1.6ex,text depth=0.4ex] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
NUM = {}
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(2408)


def _pick():
    m = min(CNT.values())
    return _rnd.choice([k for k in 'ABCD' if CNT[k] == m])


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """correct / wrong 可以是字串或 (中, 英)。why 內 @1 @2 @3 換成三個錯誤選項的字母。"""
    letter = letter or _pick()
    CNT[letter] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    wl = [c for c in 'ABCD' if c != letter]
    for i, c in enumerate(wl):
        why_zh = why_zh.replace('@%d' % (i + 1), c)
        why_en = why_en.replace('@%d' % (i + 1), c)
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


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
_ORD = ['1', '2', '3', '12', '13', '23', '123']


def mcs(diff, zh, en, cor, wrong, why_zh, why_en, **kw):
    """判斷題：四個選項按 (1)…(1)(2)(3) 次序排列。"""
    keys = sorted([cor] + list(wrong), key=_ORD.index)
    letter = 'ABCD'[keys.index(cor)]
    CNT[letter] += 1
    opts = [ST[k] for k in keys]
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en,
         'opts_zh': [o[0] for o in opts], 'opts_en': [o[1] for o in opts]}
    CHECK.append((d['opts_zh'], ST[cor][0], letter))
    CHECK.append((d['opts_en'], ST[cor][1], letter))
    d.update(kw)
    return d


def mcg(diff, zh, en, cor_panel, wrong_panels, why_zh, why_en, top='', **kw):
    """選圖題：四幅小圖 A–D，正確圖放在抽到的字母位置。why 內 @1 @2 @3 為錯誤圖字母。"""
    letter = _pick()
    pos = 'ABCD'.index(letter)
    items = list(wrong_panels)
    items.insert(pos, cor_panel)
    fig = panel4(items, top)
    return mc(diff, zh, en, letter, [c for c in 'ABCD' if c != letter], why_zh, why_en, letter=letter, fig=fig, **kw)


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


def ms(x):
    """數值加單位 m s^-1 的 LaTeX 片段（不含 $）。"""
    return x


U = r'm s$^{-1}$'
U2 = r'm s$^{-2}$'
Q = []

# @@BODY
# =====================================================================
# 課題 area：MC（33）
# =====================================================================
T = 'area'

# A-MC1 易：斜率求加速度（方格）
p = [(0, 0), (4, 12), (6, 12)]
a = 12 / 4
Q.append(mc(1,
    r'一輛汽車由靜止開始沿直路行駛，下圖是它的速度–時間（$v$–$t$）圖。汽車在首 4 s 內的加速度是多少？',
    r'A car starts from rest and moves along a straight road. The figure shows its velocity–time ($v$–$t$) graph. What is the acceleration of the car in the first 4 s?',
    r'3.0 %s' % U2, [r'48 %s' % U2, r'0.33 %s' % U2, r'24 %s' % U2],
    r'加速度 = 斜率 $=\dfrac{12-0}{4-0}=3.0$ %s。@1：把 $v$ 乘以 $t$；@2：把 $t$ 除以 $v$；@3：計算了圖下面積（位移 24 m）。' % U2,
    r'Acceleration = slope $=\dfrac{12-0}{4-0}=3.0$ %s. @1: $v$ multiplied by $t$; @2: $t$ divided by $v$; @3: the area under the graph (displacement 24 m) was found.' % U2,
    fig=graph(6, 1, 0, 14, 2, [(p, 'very thick')], u=0.7, grid=True, guides=[(4, 12)])))

# A-MC2 易：勻速面積
v, t = 4.0, 15
Q.append(mc(1,
    r'一名學生沿直線步行，下圖是他的 $v$–$t$ 圖。他在 15 s 內走了多遠？',
    r'A student walks along a straight line. The figure shows his $v$–$t$ graph. How far does he walk in 15 s?',
    '60 m', ['3.8 m', '0.27 m', '30 m'],
    r'位移 = 圖下面積 $=4.0\times15=60$ m。@1：$15\div4.0$；@2：$4.0\div15$；@3：誤用三角形面積 $\dfrac12\times4.0\times15$。',
    r'Displacement = area under the graph $=4.0\times15=60$ m. @1: $15\div4.0$; @2: $4.0\div15$; @3: the triangle formula $\dfrac12\times4.0\times15$ was wrongly used.',
    fig=graph(15, 5, 0, 5, 1, [([(0, 4), (15, 4)], 'very thick')], u=1.6, uy=0.6, guides=[(15, 4)], yt=[1, 2, 3, 4, 5])))

# A-MC3 易：三角形面積
Q.append(mc(1,
    r'一名短跑運動員由靜止開始以勻加速度起跑，5.0 s 後速度達 8.0 %s。他在這 5.0 s 內跑了多遠？' % U,
    r'A sprinter starts from rest with a uniform acceleration and reaches 8.0 %s after 5.0 s. How far does he run in these 5.0 s?' % U,
    '20 m', ['40 m', '1.6 m', '0.63 m'],
    r'$v$–$t$ 圖是一條經原點的直線，位移 = 三角形面積 $=\dfrac12\times5.0\times8.0=20$ m。@1：漏了 $\dfrac12$；@2：計算了加速度數值 $8.0\div5.0$；@3：$5.0\div8.0$。',
    r'The $v$–$t$ graph is a straight line through the origin. Displacement = triangular area $=\dfrac12\times5.0\times8.0=20$ m. @1: the $\dfrac12$ was missed; @2: the value of the acceleration $8.0\div5.0$; @3: $5.0\div8.0$.'))

# A-MC4 易：判斷題（水平線、面積與路程、斜率單位）
Q.append(mcs(1,
    r'下列有關一個物體沿直線運動的 $v$–$t$ 圖的敘述，哪些是正確的？\\(1) 若線圖是一條在時間軸上方的水平線，物體的加速度為零。\\(2) 即使線圖越過時間軸，把時間軸上方的面積減去下方的面積，結果仍等於物體移動的路程。\\(3) 線圖斜率的單位是 m s$^{-2}$。',
    r'Which of the following statements about the $v$–$t$ graph of an object moving along a straight line are correct?\\(1) If the graph is a horizontal line above the time axis, the acceleration of the object is zero.\\(2) Even if the graph crosses the time axis, the area above the time axis minus the area below it still equals the distance travelled by the object.\\(3) The unit of the slope of the graph is m s$^{-2}$.',
    '13', ['1', '12', '123'],
    r'(1) 正確：水平線的斜率為零，速度不變，加速度為零。(3) 正確：斜率 $=\dfrac{\Delta v}{\Delta t}$，單位是 (m s$^{-1}$)/s $=$ m s$^{-2}$。(2) 錯：上方面積減去下方面積得到的是位移；路程要把兩部分面積的大小相加。',
    r'(1) is correct: a horizontal line has zero slope, so the velocity is constant and the acceleration is zero. (3) is correct: slope $=\dfrac{\Delta v}{\Delta t}$, whose unit is (m s$^{-1}$)/s $=$ m s$^{-2}$. (2) is wrong: the area above minus the area below gives the displacement; the distance is the sum of the magnitudes of the two areas.'))

# A-MC5 易：減速度數值
Q.append(mc(1,
    r'一列火車以 20 %s 行駛，剎車後以均勻減速在 8.0 s 內停下。火車減速度的大小是多少？' % U,
    r'A train travelling at 20 %s brakes and stops in 8.0 s with uniform deceleration. What is the magnitude of the deceleration of the train?' % U,
    r'2.5 %s' % U2, [r'160 %s' % U2, r'0.40 %s' % U2, r'80 %s' % U2],
    r'$v$–$t$ 圖斜率 $=\dfrac{0-20}{8.0}=-2.5$ %s，減速度大小為 2.5 %s。@1：$20\times8.0$；@2：$8.0\div20$；@3：$\dfrac12\times20\times8.0$ 是剎車距離（m），不是減速度。' % (U2, U2),
    r'Slope of the $v$–$t$ graph $=\dfrac{0-20}{8.0}=-2.5$ %s, so the magnitude is 2.5 %s. @1: $20\times8.0$; @2: $8.0\div20$; @3: $\dfrac12\times20\times8.0$ is the braking distance (m), not the deceleration.' % (U2, U2)))

# A-MC6 易：梯形面積
p = [(0, 4), (6, 10)]
D = disp(p)
NUM['AMC6'] = (D, 42)
Q.append(mc(1,
    r'下圖是一輛單車沿直路行駛的 $v$–$t$ 圖。單車在這 6 s 內的位移是多少？',
    r'The figure shows the $v$–$t$ graph of a bicycle moving along a straight road. What is the displacement of the bicycle in these 6 s?',
    '%s m' % g(D), ['60 m', '24 m', '18 m'],
    r'梯形面積 $=\dfrac{(4+10)\times6}{2}=%s$ m。@1：$10\times6$，用了末速；@2：$4\times6$，只計長方形部分；@3：只計三角形部分 $\dfrac12\times6\times6$。' % g(D),
    r'Trapezium area $=\dfrac{(4+10)\times6}{2}=%s$ m. @1: $10\times6$, using the final velocity only; @2: $4\times6$, the rectangle only; @3: the triangle only, $\dfrac12\times6\times6$.' % g(D),
    fig=graph(6, 1, 0, 12, 2, [(p, 'very thick')], u=0.7, grid=True, guides=[(6, 10)])))

# A-MC7 易：哪一段加速度最大
p = [(0, 0), (3, 6), (5, 6), (6, 10), (10, 0)]
sl = [(6 - 0) / 3, 0, (10 - 6) / 1, (0 - 10) / 4]
NUM['AMC7'] = (max(abs(x) for x in sl), 4)
Q.append(mc(1,
    r'下圖是一輛玩具車沿直線運動的 $v$–$t$ 圖。玩具車在哪一段時間內加速度的大小最大？',
    r'The figure shows the $v$–$t$ graph of a toy car moving along a straight line. During which time interval is the magnitude of the acceleration of the toy car the largest?',
    ('5 s 至 6 s', '5 s to 6 s'), [('0 至 3 s', '0 to 3 s'), ('3 s 至 5 s', '3 s to 5 s'), ('6 s 至 10 s', '6 s to 10 s')],
    r'各段斜率：0–3 s 為 2 %s；3–5 s 為 0；5–6 s 為 $\dfrac{10-6}{1}=4$ %s；6–10 s 為 $\dfrac{0-10}{4}=-2.5$ %s。斜率大小最大的是 5–6 s。@3 一段速度改變最多（10 %s），但所用時間較長。' % (U2, U2, U2, U),
    r'Slopes: 0–3 s: 2 %s; 3–5 s: 0; 5–6 s: $\dfrac{10-6}{1}=4$ %s; 6–10 s: $\dfrac{0-10}{4}=-2.5$ %s. The largest magnitude is in 5–6 s. Interval @3 has the largest change in velocity (10 %s) but takes a longer time.' % (U2, U2, U2, U),
    fig=graph(10, 1, 0, 12, 2, [(p, 'very thick')], u=0.55, grid=True)))
# 修正 why 內 @3 的指向：6–10 s 是第三個錯誤選項（已按次序插入）

# A-MC8 易：時間軸下方的位移
Q.append(mc(1,
    r'取向右為正。一個物體的 $v$–$t$ 圖如下所示。物體在首 4 s 內的位移是多少？',
    r'Take rightwards as positive. The $v$–$t$ graph of an object is shown below. What is the displacement of the object in the first 4 s?',
    ('12 m，向左', '12 m to the left'), [('12 m，向右', '12 m to the right'), ('0.75 m，向左', '0.75 m to the left'), ('6 m，向左', '6 m to the left')],
    r'面積 $=(-3)\times4=-12$ m，負號表示位移向左。@1：忽略了負號的意義；@2：計算了 $3\div4$；@3：誤用三角形面積公式。',
    r'Area $=(-3)\times4=-12$ m; the negative sign means the displacement is to the left. @1: the meaning of the negative sign was ignored; @2: $3\div4$ was calculated; @3: the triangle formula was wrongly used.',
    fig=graph(5, 1, -4, 2, 1, [([(0, -3), (4, -3)], 'very thick')], u=0.8, grid=True)))

# A-MC9 易：水平線的意思
Q.append(mc(1,
    r'一個物體的 $v$–$t$ 圖是一條在時間軸上方、與時間軸平行的直線。下列哪一項正確描述物體的運動？',
    r'The $v$–$t$ graph of an object is a straight line above and parallel to the time axis. Which of the following correctly describes the motion of the object?',
    ('物體以勻速度運動', 'The object moves with a uniform velocity'),
    [('物體靜止', 'The object is at rest'), ('物體以勻加速度運動', 'The object moves with a uniform acceleration'),
     ('物體正在減速', 'The object is slowing down')],
    r'速度不隨時間改變，斜率（加速度）為零，所以物體以勻速度運動。若物體靜止，線圖應與時間軸重疊（$v=0$）；勻加速時線圖應是斜線。',
    r'The velocity does not change with time and the slope (acceleration) is zero, so the motion is uniform velocity. An object at rest would have its graph on the time axis ($v=0$); uniform acceleration gives a sloping line.'))

# A-MC10 易：斜率為負（由正速度變為負速度）
p = [(0, 6), (4, -6)]
Q.append(mc(1,
    r'取向東為正。下圖是一個物體沿東西方向運動的 $v$–$t$ 圖。物體的加速度是多少？',
    r'Take east as positive. The figure shows the $v$–$t$ graph of an object moving along an east–west line. What is the acceleration of the object?',
    r'$-3.0$ %s' % U2, [r'$+3.0$ %s' % U2, r'0', r'$-1.5$ %s' % U2],
    r'斜率 $=\dfrac{(-6)-6}{4-0}=-3.0$ %s，即加速度 3.0 %s 向西。@1：把末速當作 $+6$，或忽略負號；@2：誤以為初速和末速大小相同，加速度便是零；@3：只用了速度改變的一半 $\dfrac{-6}{4}$。' % (U2, U2),
    r'Slope $=\dfrac{(-6)-6}{4-0}=-3.0$ %s, i.e. 3.0 %s towards the west. @1: the sign was ignored; @2: wrongly thought that equal speeds at start and end mean zero acceleration; @3: only half the change in velocity, $\dfrac{-6}{4}$, was used.' % (U2, U2),
    fig=graph(5, 1, -8, 8, 4, [(p, 'very thick')], u=0.9, grid=True, xlp='below left')))
# ---------- area MC 中 ----------
# A-MC11 中：平均速度
p = [(0, 0), (4, 10), (10, 10)]
D = disp(p); av = D / 10
NUM['AMC11'] = (av, 8)
Q.append(mc(2,
    r'下圖是一輛電動車沿直路行駛的 $v$–$t$ 圖。電動車在這 10 s 內的平均速度是多少？',
    r'The figure shows the $v$–$t$ graph of an electric car moving along a straight road. What is the average velocity of the car in these 10 s?',
    r'%s %s' % (sf(av, 2), U), [r'5.0 %s' % U, r'10 %s' % U, r'6.0 %s' % U],
    r'位移 = 面積 $=\dfrac12\times4\times10+6\times10=%s$ m；平均速度 $=\dfrac{%s}{10}=%s$ %s。@1：把初速和末速平均 $\dfrac{0+10}{2}$；@2：只看最高速度；@3：只計了勻速一段的位移 60 m 再除以 10 s。' % (g(D), g(D), sf(av, 2), U),
    r'Displacement = area $=\dfrac12\times4\times10+6\times10=%s$ m; average velocity $=\dfrac{%s}{10}=%s$ %s. @1: initial and final velocities were averaged, $\dfrac{0+10}{2}$; @2: the maximum velocity only; @3: only the 60 m of the uniform stage was divided by 10 s.' % (g(D), g(D), sf(av, 2), U),
    fig=graph(10, 2, 0, 12, 2, [(p, 'very thick')], u=0.8, grid=True, guides=[(4, 10)])))

# A-MC12 中：越過時間軸，求位移
p = [(0, 8), (6, -4)]
D = disp(p); Ds = dist(p)
NUM['AMC12'] = (D, 12); NUM['AMC12b'] = (Ds, 20)
Q.append(mc(2,
    r'取向右為正。一個物體沿直線運動，它的 $v$–$t$ 圖如下所示。物體在 $t=0$ 至 $t=6$ s 期間的位移是多少？',
    r'Take rightwards as positive. An object moves along a straight line and its $v$–$t$ graph is shown. What is the displacement of the object from $t=0$ to $t=6$ s?',
    '%s m' % g(D), ['%s m' % g(Ds), '24 m', '4 m'],
    r'時間軸上方面積 $=\dfrac12\times4\times8=16$ m，下方面積 $=\dfrac12\times2\times4=4$ m（負）。位移 $=16-4=%s$ m。@1：把兩部分相加，得到的是路程；@2：$\dfrac12\times6\times8$，忽略了 $t=4$ s 後速度變負；@3：只計下方面積。' % g(D),
    r'Area above the time axis $=\dfrac12\times4\times8=16$ m; area below $=\dfrac12\times2\times4=4$ m (negative). Displacement $=16-4=%s$ m. @1: adding the two areas gives the distance travelled; @2: $\dfrac12\times6\times8$, ignoring that the velocity becomes negative after $t=4$ s; @3: the area below the axis only.' % g(D),
    fig=graph(6, 1, -8, 12, 4, [(p, 'very thick')], u=0.8, grid=True, xlp='below left')))

# A-MC13 中：越過時間軸，求路程
p = [(0, 6), (5, -9)]
D = disp(p); Ds = dist(p)
NUM['AMC13'] = (Ds, 19.5)
Q.append(mc(2,
    r'取向上為正。一部升降機的 $v$–$t$ 圖如下所示。升降機在 $t=0$ 至 $t=5$ s 期間所移動的路程是多少？',
    r'Take upwards as positive. The $v$–$t$ graph of a lift is shown. What is the distance travelled by the lift from $t=0$ to $t=5$ s?',
    '%s m' % sf(Ds, 3), ['%s m' % sf(-D, 2), '13.5 m', '22.5 m'],
    r'速度在 $t=2$ s 時為零。上方面積 $=\dfrac12\times2\times6=6$ m，下方面積 $=\dfrac12\times3\times9=13.5$ m。路程 $=6+13.5=%s$ m。@1：$13.5-6$ 是位移的大小；@2：只計下方面積；@3：$\dfrac12\times5\times9$，誤以為整段是一個三角形。' % sf(Ds, 3),
    r'The velocity is zero at $t=2$ s. Area above $=\dfrac12\times2\times6=6$ m; area below $=\dfrac12\times3\times9=13.5$ m. Distance $=6+13.5=%s$ m. @1: $13.5-6$ is the magnitude of the displacement; @2: the area below only; @3: $\dfrac12\times5\times9$, treating the whole graph as one triangle.' % sf(Ds, 3),
    fig=graph(5, 1, -9, 9, 3, [(p, 'very thick')], u=0.8, minor=3, grid=True, xlp='below left', guides=[(5, -9)])))

# A-MC14 中：滑回途中到達某位置的時間
u0, a0, sq_ = 12.0, -3.0, 18.0
ttop = -u0 / a0; smax = 0.5 * ttop * u0
tdn = ttop + math.sqrt(2 * (smax - sq_) / -a0)
tup = ttop - math.sqrt(2 * (smax - sq_) / -a0)
NUM['AMC14'] = (tdn, 6); NUM['AMC14b'] = (smax, 24); NUM['AMC14c'] = (tup, 2)
Q.append(mc(2,
    r'取沿斜面向上為正。一個小方塊以 12 %s 的初速沿光滑斜面向上滑，它的 $v$–$t$ 圖是一條斜率為 $-3.0$ %s 的直線，方塊其後沿斜面滑回。方塊在\textbf{滑回途中}，何時位於出發點上方 18 m（沿斜面量度）？' % (U, U2),
    r'Take up the slope as positive. A small block slides up a smooth slope with an initial velocity of 12 %s. Its $v$–$t$ graph is a straight line of slope $-3.0$ %s, and the block later slides back down. At what time, \textbf{on its way back down}, is the block 18 m up the slope from its starting point?' % (U, U2),
    r'$t=%s$ s' % sf(tdn, 2), [r'$t=%s$ s' % sf(tup, 2), r'$t=%s$ s' % sf(ttop, 2), r'$t=%s$ s' % sf(2 * ttop, 2)],
    r'線圖在 $t=%s$ s 穿過時間軸，上方三角形面積 $=\dfrac12\times%s\times12=%s$ m，即最高點在出發點上方 %s m。滑回到 18 m 處時，時間軸下方的面積 $=%s-18=%s$ m：$\dfrac12\times\Delta t\times(3.0\,\Delta t)=%s$，$\Delta t=%s$ s，所以 $t=%s+%s=%s$ s。@1：$t=%s$ s 時方塊在上滑途中經過 18 m 處；@2：$t=%s$ s 是方塊到達最高點的時刻；@3：$t=%s$ s 是方塊回到出發點的時刻。' % (
        sf(ttop, 2), sf(ttop, 2), g(smax), g(smax), g(smax), sf(smax - sq_, 2), sf(smax - sq_, 2), sf(tdn - ttop, 2), sf(ttop, 2), sf(tdn - ttop, 2), sf(tdn, 2), sf(tup, 2), sf(ttop, 2), sf(2 * ttop, 2)),
    r'The graph crosses the time axis at $t=%s$ s. The triangle above the axis has area $\dfrac12\times%s\times12=%s$ m, so the highest point is %s m up the slope. Back at the 18 m mark, the area below the axis is $%s-18=%s$ m: $\dfrac12\times\Delta t\times(3.0\,\Delta t)=%s$, $\Delta t=%s$ s, so $t=%s+%s=%s$ s. @1: at $t=%s$ s the block passes the 18 m mark on its way up; @2: $t=%s$ s is when the block reaches its highest point; @3: $t=%s$ s is when the block returns to its starting point.' % (
        sf(ttop, 2), sf(ttop, 2), g(smax), g(smax), g(smax), sf(smax - sq_, 2), sf(smax - sq_, 2), sf(tdn - ttop, 2), sf(ttop, 2), sf(tdn - ttop, 2), sf(tdn, 2), sf(tup, 2), sf(ttop, 2), sf(2 * ttop, 2))))

# A-MC15 中：由總位移求最高速度
tot, T1, T2 = 75, 6, 4
vm = 2 * tot / (T1 + T2)
NUM['AMC15'] = (vm, 15)
Q.append(mc(2,
    r'一輛汽車由靜止開始以勻加速度行駛 6.0 s，然後以勻減速度再行駛 4.0 s 後停下。汽車共移動了 75 m。汽車的最高速率是多少？',
    r'A car starts from rest and accelerates uniformly for 6.0 s, then decelerates uniformly for another 4.0 s until it stops. The car travels 75 m in total. What is the maximum speed of the car?',
    r'%s %s' % (g(vm), U), [r'7.5 %s' % U, r'12.5 %s' % U, r'30 %s' % U],
    r'$v$–$t$ 圖是一個底為 10 s 的三角形：$\dfrac12\times10\times v_\text{max}=75$，$v_\text{max}=%s$ %s。@1：$75\div10$ 是平均速率；@2：$75\div6.0$；@3：$2\times75\div5$，用錯了底長。' % (g(vm), U),
    r'The $v$–$t$ graph is a triangle with a base of 10 s: $\dfrac12\times10\times v_\text{max}=75$, $v_\text{max}=%s$ %s. @1: $75\div10$ is the average speed; @2: $75\div6.0$; @3: $2\times75\div5$, wrong base.' % (g(vm), U)))

# A-MC16 中：部分時段的面積（方格）
p = [(0, 0), (2, 4), (6, 4), (10, 0)]
D28 = disp(p, 2, 8); D010 = disp(p); D08 = disp(p, 0, 8)
NUM['AMC16'] = (D28, 22)
Q.append(mc(2,
    r'下圖是一架手推車沿直線運動的 $v$–$t$ 圖。手推車在 $t=2$ s 至 $t=8$ s 期間的位移是多少？',
    r'The figure shows the $v$–$t$ graph of a trolley moving along a straight line. What is the displacement of the trolley from $t=2$ s to $t=8$ s?',
    '%s m' % g(D28), ['%s m' % g(D010), '%s m' % g(D08), '16 m'],
    r'2–6 s：長方形 $4\times4=16$ m；6–8 s：$t=8$ s 時 $v=2$ %s，梯形 $\dfrac{(4+2)\times2}{2}=6$ m。位移 $=16+6=%s$ m。@1：整段 0–10 s 的面積；@2：0–8 s 的面積；@3：只計 2–6 s。' % (U, g(D28)),
    r'2–6 s: rectangle $4\times4=16$ m; 6–8 s: $v=2$ %s at $t=8$ s, trapezium $\dfrac{(4+2)\times2}{2}=6$ m. Displacement $=16+6=%s$ m. @1: the whole area 0–10 s; @2: the area 0–8 s; @3: 2–6 s only.' % (U, g(D28)),
    fig=graph(10, 1, 0, 5, 1, [(p, 'very thick')], u=0.6, grid=True)))

# A-MC17 中：判斷題，越過時間軸那一刻
Q.append(mcs(2,
    r'取向右為正。一個物體的 $v$–$t$ 圖是一條由 $(0,\ 6\text{ m s}^{-1})$ 至 $(6\text{ s},\ -6\text{ m s}^{-1})$ 的直線。下列哪些有關 $t=3$ s 時的敘述是正確的？\\(1) 物體的速度為零。\\(2) 物體的加速度為零。\\(3) 物體正在改變運動方向。',
    r'Take rightwards as positive. The $v$–$t$ graph of an object is a straight line from $(0,\ 6\text{ m s}^{-1})$ to $(6\text{ s},\ -6\text{ m s}^{-1})$. Which of the following statements about the instant $t=3$ s are correct?\\(1) The velocity of the object is zero.\\(2) The acceleration of the object is zero.\\(3) The object is changing its direction of motion.',
    '13', ['1', '12', '123'],
    r'$t=3$ s 時線圖穿過時間軸，$v=0$，物體由向右運動轉為向左運動，所以 (1)、(3) 正確。斜率整段不變，加速度一直是 $-2$ %s，不是零，所以 (2) 錯。' % U2,
    r'At $t=3$ s the graph crosses the time axis, so $v=0$ and the object changes from moving right to moving left: (1) and (3) are correct. The slope is constant, so the acceleration is $-2$ %s throughout, not zero: (2) is wrong.' % U2))

# A-MC18 中：追及（v–t 面積相等）
Q.append(mc(2,
    r'汽車 P 以 10 %s 的勻速駛過一個路口；同一時刻，汽車 Q 在同一路口由靜止開始以 2.0 %s 的勻加速度沿同一方向行駛。在甚麼時刻 Q 追上 P？' % (U, U2),
    r'Car P passes a junction at a uniform velocity of 10 %s. At the same instant, car Q starts from rest at the same junction and moves in the same direction with a uniform acceleration of 2.0 %s. At what time does Q catch up with P?' % (U, U2),
    '10 s', ['5.0 s', '20 s', '7.1 s'],
    r'在 $v$–$t$ 圖上，兩車圖下面積相等時位移相等：$10t=\dfrac12(2.0)t^2$，$t=10$ s。@1：$t=5.0$ s 時兩車速度相同，此時兩車相距最遠，並非相遇；@2：20 是 Q 追上 P 時的速率數值（20 %s），不是時間；@3：$\dfrac12(2.0)t^2=50$，只是 Q 走到 P 在 $t=5.0$ s 時所在位置的時間。' % U,
    r'On the $v$–$t$ graph, the cars have equal displacements when the areas under their graphs are equal: $10t=\dfrac12(2.0)t^2$, $t=10$ s. @1: at $t=5.0$ s the cars have the same velocity and are farthest apart, not side by side; @2: 20 is the speed of Q (20 %s) when it catches up, not the time; @3: $\dfrac12(2.0)t^2=50$ only gives the time for Q to reach where P was at $t=5.0$ s.' % U))

# A-MC19 中：反應時間與剎車（v–t）
p = [(0, 15), (0.6, 15), (3.6, 0)]
D = disp(p)
NUM['AMC19'] = (D, 31.5)
Q.append(mc(2,
    r'一名司機看見前方有障礙物，經過一段反應時間後才剎車。下圖是汽車由司機看見障礙物至汽車停下的 $v$–$t$ 圖。汽車在這段時間內移動了多遠？',
    r'A driver sees an obstacle ahead and brakes after a reaction time. The figure shows the $v$–$t$ graph of the car from the moment the driver sees the obstacle until the car stops. How far does the car travel during this time?',
    '%s m' % sf(D, 3), ['22.5 m', '54 m', '27 m'],
    r'反應時間內 $15\times0.6=9$ m；剎車時 $\dfrac12\times3.0\times15=22.5$ m。共 $%s$ m。@1：漏了反應時間內的距離；@2：$15\times3.6$；@3：$\dfrac12\times15\times3.6$，把整個圖當成三角形。' % sf(D, 3),
    r'During the reaction time: $15\times0.6=9$ m; braking: $\dfrac12\times3.0\times15=22.5$ m. Total $%s$ m. @1: the reaction distance was missed; @2: $15\times3.6$; @3: $\dfrac12\times15\times3.6$, treating the whole graph as a triangle.' % sf(D, 3),
    fig=graph(4, 0.6, 0, 16, 5, [(p, 'very thick')], u=0.7, uy=0.8, xt=[0.6, 3.6], yt=[15], guides=[(0.6, 15)])))

# A-MC20 中：升降機勻速時間
Ttot_d = 30.0; vv = 2.0; ta = 2.0
tc = (Ttot_d - 2 * (0.5 * vv * ta)) / vv
NUM['AMC20'] = (tc, 13)
Q.append(mc(2,
    r'一部升降機由靜止開始，以勻加速度在 2.0 s 內達到 2.0 %s，然後以勻速上升，最後以勻減速度在 2.0 s 內停下。升降機共上升了 30 m。升降機以勻速上升的時間是多少？' % U,
    r'A lift starts from rest and reaches 2.0 %s in 2.0 s with uniform acceleration. It then rises at a uniform speed and finally stops in 2.0 s with uniform deceleration. The lift rises 30 m in total. For how long does the lift rise at a uniform speed?' % U,
    '%s s' % g(tc), ['15 s', '17 s', '12 s'],
    r'加速及減速兩段各為三角形，面積 $\dfrac12\times2.0\times2.0=2.0$ m。勻速一段 $=30-2\times2.0=26$ m，時間 $=\dfrac{26}{2.0}=%s$ s。@1：$30\div2.0$，忽略了加速和減速兩段；@2：整段時間 $13+4$；@3：多減了一個三角形面積，$\dfrac{30-3\times2.0}{2.0}$。' % g(tc),
    r'The accelerating and decelerating stages are triangles, each of area $\dfrac12\times2.0\times2.0=2.0$ m. Uniform stage $=30-2\times2.0=26$ m, time $=\dfrac{26}{2.0}=%s$ s. @1: $30\div2.0$, ignoring the two other stages; @2: the total time $13+4$; @3: one extra triangle subtracted, $\dfrac{30-3\times2.0}{2.0}$.' % g(tc)))

# A-MC21 中：曲線 v–t 的切線斜率
f = lambda t: 2.5 * t - 0.125 * t * t
NUM['AMC21'] = (f(4), 8)
Q.append(mc(2,
    r'下圖是一個物體的 $v$–$t$ 圖，虛線是曲線在 $t=4$ s 時的切線。物體在 $t=4$ s 時的加速度是多少？',
    r'The figure shows the $v$–$t$ graph of an object. The dashed line is the tangent to the curve at $t=4$ s. What is the acceleration of the object at $t=4$ s?',
    r'1.5 %s' % U2, [r'2.0 %s' % U2, r'2.5 %s' % U2, r'1.75 %s' % U2],
    r'加速度 = 切線斜率 $=\dfrac{14-2}{8-0}=1.5$ %s。@1：$\dfrac{8}{4}$，用了該點的 $v$ 除以 $t$；@2：誤用曲線在原點的斜率；@3：$\dfrac{14}{8}$，切線不經原點，不可用終點坐標相除。' % U2,
    r'Acceleration = slope of the tangent $=\dfrac{14-2}{8-0}=1.5$ %s. @1: $\dfrac{8}{4}$, $v$ divided by $t$ at the point; @2: the slope of the curve at the origin; @3: $\dfrac{14}{8}$, the tangent does not pass through the origin so the end coordinates cannot simply be divided.' % U2,
    fig=graph(10, 2, 0, 16, 4, [(smooth(f, 0, 10), 'very thick'), ([(0, 2), (8, 14)], 'thick,dashed')], u=0.9, grid=True,
              guides=[(4, 8)], extra='')))

# A-MC22 中：往返的最終位置
p = [(0, 4), (3, 4), (3, -2), (7, -2)]
D = disp(p); Ds = dist(p)
NUM['AMC22'] = (D, 4)
Q.append(mc(2,
    r'取向右為正。一輛遙控車的 $v$–$t$ 圖如下所示（速度在 $t=3$ s 時突然改變，所用時間可略去不計）。在 $t=7$ s 時，遙控車與出發點相距多遠？',
    r'Take rightwards as positive. The $v$–$t$ graph of a remote-controlled car is shown (the velocity changes suddenly at $t=3$ s; the time taken can be neglected). How far is the car from its starting point at $t=7$ s?',
    '%s m' % g(D), ['%s m' % g(Ds), '12 m', '8 m'],
    r'向右位移 $=4\times3=12$ m，向左位移 $=2\times4=8$ m。與出發點相距 $12-8=%s$ m（在出發點右方）。@1：$12+8$ 是路程；@2：只計向右的一段；@3：只計向左的一段。' % g(D),
    r'Displacement to the right $=4\times3=12$ m; to the left $=2\times4=8$ m. Distance from the start $=12-8=%s$ m (to the right of the start). @1: $12+8$ is the distance travelled; @2: the rightward stage only; @3: the leftward stage only.' % g(D),
    fig=graph(7, 1, -3, 5, 1, [([(0, 4), (3, 4)], 'very thick'), ([(3, -2), (7, -2)], 'very thick'), ([(3, 4), (3, -2)], 'thin,dashed')], u=0.6, grid=True)))

# A-MC23 中：負速度、正加速度
Q.append(mc(2,
    r'取向右為正。一個物體的 $v$–$t$ 圖如下所示。在 $t=0$ 至 $t=3$ s 期間，下列哪一項正確描述物體的運動？',
    r'Take rightwards as positive. The $v$–$t$ graph of an object is shown. Which of the following correctly describes the motion of the object from $t=0$ to $t=3$ s?',
    ('物體向左運動，速率減小，加速度向右', 'The object moves to the left, its speed decreases and its acceleration is to the right'),
    [('物體向左運動，速率增大，加速度向左', 'The object moves to the left, its speed increases and its acceleration is to the left'),
     ('物體向右運動，速率減小，加速度向左', 'The object moves to the right, its speed decreases and its acceleration is to the left'),
     ('物體向右運動，速率增大，加速度向右', 'The object moves to the right, its speed increases and its acceleration is to the right')],
    r'0–3 s 期間 $v$ 為負值（向左），但數值由 6 減至 0（速率減小）。斜率 $=\dfrac{0-(-6)}{3}=+2$ %s，加速度向右。加速度與速度方向相反，所以物體減速。' % U2,
    r'From 0 to 3 s, $v$ is negative (to the left) but its magnitude drops from 6 to 0 (speed decreases). Slope $=\dfrac{0-(-6)}{3}=+2$ %s, so the acceleration is to the right. Acceleration opposite to velocity means slowing down.' % U2,
    fig=graph(5, 1, -8, 8, 4, [([(0, -6), (3, 0), (5, 4)], 'very thick')], u=0.8, grid=True, xlp='below right')))

# A-MC24 中：首 2 s 與其後 2 s 的距離比
Q.append(mc(2,
    r'一個物體由靜止開始以勻加速度沿直線運動。物體在首 2 s 內移動的距離與在其後 2 s 內移動的距離之比是多少？',
    r'An object starts from rest and moves along a straight line with a uniform acceleration. What is the ratio of the distance travelled in the first 2 s to that in the next 2 s?',
    '1 : 3', ['1 : 2', '1 : 4', '1 : 1'],
    r'$v$–$t$ 圖是經原點的直線。設 $t=2$ s 時 $v=V$，$t=4$ s 時 $v=2V$。首 2 s 面積 $=\dfrac12(2)V=V$；其後 2 s 面積 $=\dfrac{(V+2V)(2)}{2}=3V$。比為 1 : 3。@2：1 : 4 是首 2 s 與首 4 s 距離之比；@1：誤以為後 2 s 的距離是首 2 s 的兩倍（只按末速比較）；@3：誤以為距離與時間成正比。',
    r'The $v$–$t$ graph is a straight line through the origin. Let $v=V$ at $t=2$ s and $v=2V$ at $t=4$ s. First 2 s: area $=\dfrac12(2)V=V$; next 2 s: area $=\dfrac{(V+2V)(2)}{2}=3V$. Ratio 1 : 3. @2: 1 : 4 is the ratio of the distance in the first 2 s to that in the first 4 s; @1: wrongly took the second distance as twice the first (comparing final velocities only); @3: wrongly assumed that distance is proportional to time.'))

# A-MC25 中：km/h 單位的 v–t 圖
D = 0.5 * 20 * (36 / 3.6)
NUM['AMC25'] = (D, 100)
Q.append(mc(2,
    r'下圖是一輛巴士離開車站時的 $v$–$t$ 圖，速度以 km h$^{-1}$ 為單位。巴士在首 20 s 內移動了多遠？',
    r'The figure shows the $v$–$t$ graph of a bus leaving a bus stop, with the velocity in km h$^{-1}$. How far does the bus travel in the first 20 s?',
    '%s m' % g(D), ['360 m', '200 m', '720 m'],
    r'$36$ km h$^{-1}=\dfrac{36}{3.6}=10$ %s。面積 $=\dfrac12\times20\times10=%s$ m。@1：沒有換算單位，$\dfrac12\times20\times36$；@2：漏了 $\dfrac12$；@3：沒有換算單位又漏了 $\dfrac12$。' % (U, g(D)),
    r'$36$ km h$^{-1}=\dfrac{36}{3.6}=10$ %s. Area $=\dfrac12\times20\times10=%s$ m. @1: no unit conversion, $\dfrac12\times20\times36$; @2: the $\dfrac12$ was missed; @3: no conversion and no $\dfrac12$.' % (U, g(D)),
    fig=graph(25, 5, 0, 40, 10, [([(0, 0), (20, 36), (25, 36)], 'very thick')], u=0.6, uy=0.9, ylab=r'$v$ / km h$^{-1}$',
              yt=[10, 20, 30, 36], guides=[(20, 36)])))

# A-MC26 中：兩物體同一時刻位置（等面積）
Q.append(mc(2,
    r'物體 X 和 Y 在 $t=0$ 時由同一點出發，沿同一方向作直線運動，它們的 $v$–$t$ 圖如下所示。在 $t=6$ s 時，下列哪一項正確？',
    r'Objects X and Y start from the same point at $t=0$ and move in the same direction along a straight line. Their $v$–$t$ graphs are shown. Which of the following is correct at $t=6$ s?',
    ('X 和 Y 並排', 'X and Y are side by side'),
    [('X 在 Y 前方 18 m', 'X is 18 m ahead of Y'), ('Y 在 X 前方 18 m', 'Y is 18 m ahead of X'), ('X 在 Y 前方 36 m', 'X is 36 m ahead of Y')],
    r'X 的位移 $=6\times6=36$ m；Y 的位移 $=\dfrac12\times6\times12=36$ m。兩者位移相同，所以並排。兩線在 $t=3$ s 相交只表示當時速度相同。',
    r'Displacement of X $=6\times6=36$ m; of Y $=\dfrac12\times6\times12=36$ m. Equal displacements, so they are side by side. The graphs crossing at $t=3$ s only means equal velocities at that instant.',
    fig=graph(6, 1, 0, 12, 2, [([(0, 6), (6, 6)], 'very thick'), ([(0, 0), (6, 12)], 'very thick')], u=0.7, grid=True,
              labels=[(6, 6, 'X', 'right'), (6, 12, 'Y', 'right')])))

# A-MC27 中：由剎車距離求初速
u0 = 2 * 40 / 5.0
NUM['AMC27'] = (u0, 16)
Q.append(mc(2,
    r'一輛電單車以勻減速度在 5.0 s 內停下，期間移動了 40 m。電單車開始減速時的速率是多少？',
    r'A motorcycle decelerates uniformly and stops in 5.0 s, travelling 40 m during this time. What is the speed of the motorcycle when it starts to decelerate?',
    r'%s %s' % (g(u0), U), [r'8.0 %s' % U, r'32 %s' % U, r'3.2 %s' % U],
    r'$v$–$t$ 圖是三角形：$\dfrac12\times5.0\times u=40$，$u=%s$ %s。@1：$40\div5.0$ 是平均速率；@2：$\dfrac{2\times40}{5.0}\times2$ 多乘了 2；@3：$\dfrac{2\times40}{5.0^2}$ 是減速度數值。' % (g(u0), U),
    r'The $v$–$t$ graph is a triangle: $\dfrac12\times5.0\times u=40$, $u=%s$ %s. @1: $40\div5.0$ is the average speed; @2: an extra factor of 2; @3: $\dfrac{2\times40}{5.0^2}$ is the value of the deceleration.' % (g(u0), U)))
# ---------- area MC 難 ----------
# A-MC28 難：位移與路程（沿斜面上拋後滾回）
u0, a0, t1 = 6.0, -1.5, 6.0
p = [(0, u0), (t1, u0 + a0 * t1)]
D = disp(p); Ds = dist(p)
NUM['AMC28'] = (D, 9); NUM['AMC28b'] = (Ds, 15)
Q.append(mc(3,
    r'取沿斜面向上為正。一架手推車以 6.0 %s 沿斜面向上推出，其 $v$–$t$ 圖是一條斜率為 $-1.5$ %s 的直線。在 $t=6.0$ s 時，手推車與出發點的距離，以及它在這 6.0 s 內所移動的路程分別是多少？' % (U, U2),
    r'Take up the slope as positive. A trolley is pushed up a slope at 6.0 %s. Its $v$–$t$ graph is a straight line of slope $-1.5$ %s. At $t=6.0$ s, what are the distance of the trolley from its starting point, and the distance it has travelled in these 6.0 s?' % (U, U2),
    ('%s m，%s m' % (g(D), g(Ds)), '%s m, %s m' % (g(D), g(Ds))),
    [('%s m，%s m' % (g(Ds), g(Ds)), '%s m, %s m' % (g(Ds), g(Ds))), ('%s m，%s m' % (g(D), g(D)), '%s m, %s m' % (g(D), g(D))),
     ('12 m，3 m', '12 m, 3 m')],
    r'$t=4.0$ s 時 $v=0$。上方面積 $=\dfrac12\times4\times6=12$ m；$t=6$ s 時 $v=-3$ %s，下方面積 $=\dfrac12\times2\times3=3$ m。與出發點距離 $=12-3=%s$ m，路程 $=12+3=%s$ m。@1：把路程當作與出發點的距離；@2：把位移當作路程；@3：只列出上、下兩部分面積。' % (U, g(D), g(Ds)),
    r'$v=0$ at $t=4.0$ s. Area above $=\dfrac12\times4\times6=12$ m; at $t=6$ s, $v=-3$ %s and the area below $=\dfrac12\times2\times3=3$ m. Distance from start $=12-3=%s$ m; distance travelled $=12+3=%s$ m. @1: the distance travelled taken as the distance from the start; @2: the displacement taken as the distance travelled; @3: just the two separate areas.' % (U, g(D), g(Ds))))

# A-MC29 難：已知兩段加速度及總距離求最高速度
a1, a2, tot = 2.0, 1.0, 300.0
vm = math.sqrt(tot / (0.5 * (1 / a1 + 1 / a2)))
NUM['AMC29'] = (vm, 20)
Q.append(mc(3,
    r'一輛汽車由靜止開始以 2.0 %s 的勻加速度行駛，達到最高速率後立即以 1.0 %s 的勻減速度減速至停下。汽車共移動了 300 m。汽車的最高速率是多少？' % (U2, U2),
    r'A car starts from rest with a uniform acceleration of 2.0 %s. On reaching its maximum speed it immediately decelerates uniformly at 1.0 %s until it stops. The car travels 300 m in total. What is the maximum speed of the car?' % (U2, U2),
    r'%s %s' % (g(vm), U), [r'%s %s' % (sf(math.sqrt(200), 3), U), r'%s %s' % (sf(math.sqrt(600), 3), U), r'10 %s' % U],
    r'設最高速率為 $V$。加速時間 $=\dfrac{V}{2.0}$，減速時間 $=\dfrac{V}{1.0}$。$v$–$t$ 圖為三角形：$\dfrac12\left(\dfrac{V}{2}+V\right)V=300$，$0.75V^2=300$，$V=%s$ %s。@1、@2：三角形的底寫錯；@3：$V$ 計算錯誤，代入後面積只有 75 m。' % (g(vm), U),
    r'Let the maximum speed be $V$. Accelerating time $=\dfrac{V}{2.0}$, decelerating time $=\dfrac{V}{1.0}$. The $v$–$t$ graph is a triangle: $\dfrac12\left(\dfrac{V}{2}+V\right)V=300$, $0.75V^2=300$, $V=%s$ %s. @1, @2: wrong base of the triangle; @3: gives an area of only 75 m.' % (g(vm), U)))

# A-MC30 難：追及（一車減速）
tc = 12.0
NUM['AMC30'] = (0.75 * tc ** 2, 12 * tc - 0.25 * tc ** 2)
Q.append(mc(3,
    r'汽車 Q 以 12 %s 駛過一個交通燈並開始以 0.50 %s 的勻減速度減速；同一時刻，汽車 P 在同一交通燈由靜止開始以 1.5 %s 的勻加速度沿同一方向行駛。P 在何時追上 Q？' % (U, U2, U2),
    r'Car Q passes a traffic light at 12 %s and starts to decelerate uniformly at 0.50 %s. At the same instant, car P starts from rest at the same traffic light and accelerates uniformly at 1.5 %s in the same direction. When does P catch up with Q?' % (U, U2, U2),
    '12 s', ['6.0 s', '24 s', '16 s'],
    r'兩車 $v$–$t$ 圖下的面積相等：$\dfrac12(1.5)t^2=12t-\dfrac12(0.50)t^2$，$t^2=12t$，$t=12$ s（此時 Q 的速度為 6 %s，仍未停下，答案合理）。@1：$t=6.0$ s 時兩車速度相同，兩車相距最遠；@2：$t=24$ s 是 Q 停下的時刻；@3：忽略了 Q 的減速，$\dfrac12(1.5)t^2=12t$。' % U,
    r'Equal areas under the two $v$–$t$ graphs: $\dfrac12(1.5)t^2=12t-\dfrac12(0.50)t^2$, $t^2=12t$, $t=12$ s (Q still moves at 6 %s then, so the answer is valid). @1: at $t=6.0$ s the velocities are equal and the cars are farthest apart; @2: $t=24$ s is when Q stops; @3: ignores the deceleration of Q, $\dfrac12(1.5)t^2=12t$.' % U))

# A-MC31 難：何時離出發點最遠
p = [(0, 8), (8, -8), (12, -8)]
NUM['AMC31'] = (disp(p), -32)
Q.append(mc(3,
    r'取向右為正。一個物體由 O 點出發，它在 $t=0$ 至 $t=12$ s 的 $v$–$t$ 圖如下所示。在這段時間內，物體在何時離 O 點最遠？',
    r'Take rightwards as positive. An object starts from point O and its $v$–$t$ graph from $t=0$ to $t=12$ s is shown. At what time during this interval is the object farthest from O?',
    r'$t=12$ s', [r'$t=4$ s', r'$t=8$ s', r'$t=6$ s'],
    r'0–4 s：位移 $+16$ m（在 $t=4$ s 時到達 O 右方最遠點）；4–8 s：位移 $-16$ m，$t=8$ s 時回到 O；8–12 s：位移 $-32$ m，$t=12$ s 時在 O 左方 32 m。所以 $t=12$ s 時最遠。@1：只是物體在 O 右方最遠的時刻；@2：此時物體剛好回到 O；@3：$t=6$ s 時物體在 O 右方 12 m，並非最遠。',
    r'0–4 s: displacement $+16$ m (farthest right of O at $t=4$ s); 4–8 s: $-16$ m, back at O at $t=8$ s; 8–12 s: $-32$ m, so 32 m left of O at $t=12$ s, which is the farthest. @1: only the farthest point on the right of O; @2: the object is back at O; @3: at $t=6$ s the object is 12 m right of O, not the farthest.',
    fig=graph(12, 2, -8, 8, 4, [(p, 'very thick')], u=0.7, grid=True, xlp='below left')))

# A-MC32 難：判斷題，兩物體 v–t 相交
Q.append(mcs(3,
    r'物體 P 和 Q 在 $t=0$ 時由同一位置出發，沿同一方向作直線運動。P 以 8.0 %s 勻速運動；Q 由靜止開始以勻加速度運動，在 $t=8.0$ s 時速度達 16 %s。下列哪些敘述是正確的？\\(1) 在 $t=4.0$ s 時，P 和 Q 相遇。\\(2) 在 $t=4.0$ s 時，P 和 Q 速度相同。\\(3) 在 $t=8.0$ s 時，P 和 Q 在同一位置。' % (U, U),
    r'Objects P and Q start from the same position at $t=0$ and move in the same direction along a straight line. P moves at a uniform velocity of 8.0 %s; Q starts from rest with a uniform acceleration and reaches 16 %s at $t=8.0$ s. Which of the following statements are correct?\\(1) P and Q meet at $t=4.0$ s.\\(2) P and Q have the same velocity at $t=4.0$ s.\\(3) P and Q are at the same position at $t=8.0$ s.' % (U, U),
    '23', ['1', '12', '13'],
    r'Q 的加速度 $=2.0$ %s，$t=4.0$ s 時速度 8.0 %s，與 P 相同，(2) 正確；此時 P 走了 32 m，Q 只走了 16 m，未相遇，(1) 錯。$t=8.0$ s 時 P：$8\times8=64$ m；Q：$\dfrac12\times8\times16=64$ m，(3) 正確。' % (U2, U),
    r'Acceleration of Q $=2.0$ %s, so at $t=4.0$ s its velocity is 8.0 %s, same as P: (2) is correct. P has moved 32 m but Q only 16 m, so they have not met: (1) is wrong. At $t=8.0$ s, P: $8\times8=64$ m; Q: $\dfrac12\times8\times16=64$ m: (3) is correct.' % (U2, U)))

# A-MC33 難：平均速率
p = [(0, 10), (4, 10), (10, -5)]
D = disp(p); Ds = dist(p)
NUM['AMC33'] = (Ds, 65); NUM['AMC33b'] = (D, 55)
Q.append(mc(3,
    r'取向北為正。一個物體沿南北方向運動，其 $v$–$t$ 圖如下所示。物體在這 10 s 內的平均速率是多少？',
    r'Take north as positive. An object moves along a north–south line and its $v$–$t$ graph is shown. What is the average speed of the object in these 10 s?',
    r'%s %s' % (sf(Ds / 10, 2), U), [r'%s %s' % (sf(D / 10, 2), U), r'2.5 %s' % U, r'6.0 %s' % U],
    r'減速一段在 $t=8$ s 時 $v=0$。上方面積 $=10\times4+\dfrac12\times4\times10=60$ m，下方面積 $=\dfrac12\times2\times5=5$ m。路程 $=65$ m，平均速率 $=\dfrac{65}{10}=%s$ %s。@1：$\dfrac{60-5}{10}$ 是平均速度；@2：$\dfrac{10+(-5)}{2}$；@3：只計上方面積。' % (sf(Ds / 10, 2), U),
    r'In the decelerating stage, $v=0$ at $t=8$ s. Area above $=10\times4+\dfrac12\times4\times10=60$ m; area below $=\dfrac12\times2\times5=5$ m. Distance $=65$ m, average speed $=\dfrac{65}{10}=%s$ %s. @1: $\dfrac{60-5}{10}$ is the average velocity; @2: $\dfrac{10+(-5)}{2}$; @3: the area above only.' % (sf(Ds / 10, 2), U),
    fig=graph(10, 2, -5, 10, 5, [(p, 'very thick')], u=0.7, uy=0.7, grid=True, minor=5, xlp='below left')))
# =====================================================================
# 課題 graphs：MC（17）
# =====================================================================
T = 'graphs'

# G-MC1 易：s–t 斜率求速度
Q.append(mc(1,
    r'下圖是一名跑手沿直線跑步的位移–時間（$s$–$t$）圖。跑手的速度是多少？',
    r'The figure shows the displacement–time ($s$–$t$) graph of a runner moving along a straight line. What is the velocity of the runner?',
    r'4.0 %s' % U, [r'100 %s' % U, r'0.25 %s' % U, r'2.0 %s' % U],
    r'$s$–$t$ 圖的斜率 = 速度 $=\dfrac{20-0}{5-0}=4.0$ %s。@1：$20\times5$；@2：$5\div20$；@3：誤以為要像三角形面積般乘以 $\dfrac12$。' % U,
    r'Slope of the $s$–$t$ graph = velocity $=\dfrac{20-0}{5-0}=4.0$ %s. @1: $20\times5$; @2: $5\div20$; @3: wrongly multiplied by $\dfrac12$ as for a triangle area.' % U,
    fig=graph(5, 1, 0, 20, 4, [([(0, 0), (5, 20)], 'very thick')], ylab=SL, u=0.8, grid=True, guides=[(5, 20)])))

# G-MC2 易：s–t 水平線
Q.append(mc(1,
    r'一個物體的 $s$–$t$ 圖是一條與時間軸平行的直線（不在時間軸上）。下列哪一項正確描述物體的運動？',
    r'The $s$–$t$ graph of an object is a straight line parallel to the time axis (not on the time axis). Which of the following correctly describes the motion of the object?',
    ('物體靜止', 'The object is at rest'),
    [('物體以勻速度運動', 'The object moves with a uniform velocity'), ('物體以勻加速度運動', 'The object moves with a uniform acceleration'),
     ('物體正在減速', 'The object is slowing down')],
    r'位移不隨時間改變，斜率（速度）為零，所以物體靜止於離參考點某一距離的位置。注意：$v$–$t$ 圖的水平線才代表勻速度。',
    r'The displacement does not change, so the slope (velocity) is zero and the object is at rest at some distance from the reference point. Note that a horizontal line on a $v$–$t$ graph means uniform velocity.'))

# G-MC3 易：勻速度（不為零）—— 選圖
up = [([(0, 0), (1, 0.9)], 'very thick')]
Q.append(mcg(1,
    r'一個物體以不等於零的勻速度沿直線運動。下列哪一幅線圖可以代表它的運動？',
    r'An object moves along a straight line with a uniform non-zero velocity. Which of the following graphs can represent its motion?',
    (r'$s$', up, {}),
    [(r'$v$', up, {}), (r'$s$', [([(0, 0.6), (1, 0.6)], 'very thick')], {}), (r'$a$', up, {})],
    r'勻速度表示位移隨時間均勻增加，$s$–$t$ 圖是一條斜直線。@1：$v$ 隨時間均勻增加，是勻加速度；@2：$s$ 不變，物體靜止；@3：$a$ 隨時間增加，速度並非不變。',
    r'Uniform velocity means the displacement increases uniformly with time, so the $s$–$t$ graph is a sloping straight line. @1: $v$ increases uniformly, which is uniform acceleration; @2: constant $s$ means the object is at rest; @3: $a$ increases with time, so the velocity is not constant.'))

# G-MC4 易：s–t 曲線切線斜率的意義
Q.append(mc(1,
    r'一個物體沿直線運動，它的 $s$–$t$ 圖是一條曲線。在曲線上某一點所畫的切線，其斜率代表甚麼？',
    r'An object moves along a straight line and its $s$–$t$ graph is a curve. What does the slope of the tangent drawn at a point on the curve represent?',
    ('物體在該時刻的瞬時速度', 'the instantaneous velocity of the object at that instant'),
    [('物體由 $t=0$ 至該時刻的平均速度', 'the average velocity of the object from $t=0$ to that instant'),
     ('物體在該時刻的加速度', 'the acceleration of the object at that instant'),
     ('物體在該時刻的位移', 'the displacement of the object at that instant')],
    r'切線斜率是該點附近極短時間內的 $\dfrac{\Delta s}{\Delta t}$，即該時刻的瞬時速度。平均速度是連接兩點的直線（弦）的斜率；加速度是 $v$–$t$ 圖的斜率；位移直接由縱軸讀出。',
    r'The slope of the tangent is $\dfrac{\Delta s}{\Delta t}$ over a very short time around that point, i.e. the instantaneous velocity at that instant. Average velocity is the slope of the straight line (chord) joining two points; acceleration is the slope of a $v$–$t$ graph; displacement is read directly from the vertical axis.'))

# G-MC5 易：s–t 下降段的速度
p = [(0, 0), (4, 30), (10, 0)]
Q.append(mc(1,
    r'一隻機械蟲沿直線爬行，下圖是牠的 $s$–$t$ 圖。牠在 $t=4$ s 至 $t=10$ s 期間的速度是多少？',
    r'A toy robot bug crawls along a straight line. The figure shows its $s$–$t$ graph. What is its velocity from $t=4$ s to $t=10$ s?',
    r'$-5.0$ %s' % U, [r'$+5.0$ %s' % U, r'$-3.0$ %s' % U, r'$+7.5$ %s' % U],
    r'斜率 $=\dfrac{0-30}{10-4}=-5.0$ %s，負號表示機械蟲向負方向（返回出發點）運動。@1：忽略了負號；@2：$30\div10$，用錯了時間；@3：$30\div4$ 是首 4 s 的速度。' % U,
    r'Slope $=\dfrac{0-30}{10-4}=-5.0$ %s; the negative sign means it moves in the negative direction (back to the start). @1: the sign was ignored; @2: $30\div10$, wrong time interval; @3: $30\div4$ is the velocity in the first 4 s.' % U,
    fig=graph(10, 2, 0, 30, 10, [(p, 'very thick')], ylab=SL, u=0.6, uy=0.8, guides=[(4, 30)], xt=[2, 4, 6, 8, 10])))

# ---------- graphs MC 中 ----------
# G-MC6 中：s–t 向上彎曲
cu = lambda k: [(x, k * x * x) for x in [i / 20 for i in range(21)]]
Q.append(mc(2,
    r'一輛汽車的 $s$–$t$ 圖是一條向上彎曲、斜率越來越大的曲線（由原點開始）。下列哪一項正確描述汽車的運動？',
    r'The $s$–$t$ graph of a car is a curve starting from the origin whose slope keeps increasing. Which of the following correctly describes the motion of the car?',
    ('汽車的速度正在增加', 'The velocity of the car is increasing'),
    [('汽車以勻速度運動', 'The car moves with a uniform velocity'), ('汽車的速度正在減小', 'The velocity of the car is decreasing'),
     ('汽車的加速度正在增加', 'The acceleration of the car is increasing')],
    r'$s$–$t$ 圖的斜率代表速度，斜率越來越大即速度增加。單憑 $s$–$t$ 圖彎曲，不能斷定加速度是否增加（勻加速度的 $s$–$t$ 圖也是這種曲線）。',
    r'The slope of an $s$–$t$ graph is the velocity, so an increasing slope means increasing velocity. A curved $s$–$t$ graph alone does not show that the acceleration is increasing (uniform acceleration also gives such a curve).',
    fig=PIC + mini(0, 0, r'$s$', [(cu(0.9), 'very thick')], '', w=3.0, h=2.0) + END))

# G-MC7 中：由 v–t 選 s–t
q1 = [(x / 20 * 0.3, 0.6 * (x / 20) ** 2 * 0.5) for x in range(21)]  # 0–0.3
s1 = q1[-1][1]
# 加速 0–0.3（v 0→1），勻速 0.3–0.7，減速 0.7–1.0
def st_ok(x):
    if x <= 0.3:
        return 0.5 * x * x / 0.3
    if x <= 0.7:
        return 0.15 + (x - 0.3)
    y = x - 0.7
    return 0.55 + y - 0.5 * y * y / 0.3
xs = [i / 60 for i in range(61)]
ok = [([(x, st_ok(x) / 0.7 * 0.9) for x in xs], 'very thick')]
def st_w1(x):  # 直線-水平-直線
    return min(x, 0.3) * 3 * 0.3 + (0 if x < 0.7 else 0)
w1 = [([(0, 0), (0.3, 0.5), (0.7, 0.5), (1, 0.9)], 'very thick')]
w2 = [([(0, 0), (0.3, 0.6), (0.7, 0.6), (1, 0)], 'very thick')]
def st_w3(x):  # 勻速-加速曲線
    return x * 0.4 + (0 if x < 0.5 else 1.4 * (x - 0.5) ** 2)
w3 = [([(x, st_w3(x) * 1.2) for x in xs], 'very thick')]
vt = mini(2.3, 2.9, r'$v$', [([(0, 0), (0.3, 0.8), (0.7, 0.8), (1, 0)], 'very thick')], '', w=3.0, h=1.6)
Q.append(mcg(2,
    r'一輛汽車由靜止開始，先以勻加速度行駛，然後以勻速行駛，最後以勻減速度減速至停下，其 $v$–$t$ 圖見下圖上方。下列哪一幅 $s$–$t$ 圖可代表汽車的運動？',
    r'A car starts from rest, accelerates uniformly, then moves at a uniform velocity, and finally decelerates uniformly to rest. Its $v$–$t$ graph is shown at the top of the figure below. Which of the following $s$–$t$ graphs can represent the motion of the car?',
    (r'$s$', ok, {}), [(r'$s$', w1, {}), (r'$s$', w2, {}), (r'$s$', w3, {})],
    r'加速時 $s$–$t$ 圖斜率逐漸增大（向上彎）；勻速時是斜直線；減速時斜率逐漸減小至零（彎向水平），最後保持水平。@1：直線—水平—直線表示勻速、靜止、勻速；@2：最後一段位移減小，表示汽車返回；@3：先是斜直線後向上彎，表示先勻速後加速，與題意不符。',
    r'Accelerating: the slope increases (curving up); uniform velocity: a straight sloping line; decelerating: the slope decreases to zero (levelling off). @1: straight–flat–straight means uniform, at rest, uniform; @2: the last part shows decreasing displacement, i.e. returning; @3: a straight line then curving up means uniform velocity then acceleration, which does not match.',
    top=vt))

# G-MC8 中：由 v–t 選 a–t
Q.append(mcg(2,
    r'一個物體由靜止開始以勻加速度運動，然後以較小的勻減速度減速至停下（物體一直向同一方向運動）。下列哪一幅 $a$–$t$ 圖可代表物體的運動？',
    r'An object starts from rest and accelerates uniformly, then decelerates uniformly at a smaller rate until it stops (it always moves in the same direction). Which of the following $a$–$t$ graphs can represent its motion?',
    (r'$a$', [([(0, 0.8), (0.35, 0.8)], 'very thick'), ([(0.35, -0.4), (1, -0.4)], 'very thick')], {'ymin': -1.0}),
    [(r'$a$', [([(0, 0.8), (0.35, 0.8)], 'very thick'), ([(0.35, 0), (1, 0)], 'very thick')], {'ymin': -1.0}),
     (r'$a$', [([(0, 0), (0.35, 0.8), (1, 0)], 'very thick')], {'ymin': -1.0}),
     (r'$a$', [([(0, -0.8), (0.35, -0.8)], 'very thick'), ([(0.35, 0.4), (1, 0.4)], 'very thick')], {'ymin': -1.0})],
    r'加速時 $a$ 為正值且不變；減速時 $a$ 為負值、不變，而且大小較小。@1：第二段 $a=0$ 表示勻速；@2：這是 $v$–$t$ 圖的形狀；@3：正負調轉了。',
    r'While accelerating, $a$ is constant and positive; while decelerating, $a$ is constant, negative and of smaller magnitude. @1: $a=0$ in the second stage means uniform velocity; @2: this is the shape of the $v$–$t$ graph; @3: the signs are reversed.'))

# G-MC9 中：a–t 圖面積
u0 = 2.0; vf = u0 + 1.5 * 4
NUM['GMC9'] = (vf, 8)
Q.append(mc(2,
    r'一輛單車在 $t=0$ 時的速度為 2.0 %s，其加速度–時間（$a$–$t$）圖如下所示。單車在 $t=10$ s 時的速度是多少？' % U,
    r'A bicycle has a velocity of 2.0 %s at $t=0$. Its acceleration–time ($a$–$t$) graph is shown. What is the velocity of the bicycle at $t=10$ s?' % U,
    r'%s %s' % (sf(vf, 2), U), [r'6.0 %s' % U, r'17 %s' % U, r'3.5 %s' % U],
    r'$a$–$t$ 圖下面積 = 速度改變 $=1.5\times4=6.0$ %s；4 s 後 $a=0$，速度不變。$v=2.0+6.0=%s$ %s。@1：漏了初速；@2：$2.0+1.5\times10$，誤以為整段 10 s 都有加速度；@3：$2.0+1.5$。' % (U, sf(vf, 2), U),
    r'Area under the $a$–$t$ graph = change in velocity $=1.5\times4=6.0$ %s; after 4 s, $a=0$ and the velocity stays constant. $v=2.0+6.0=%s$ %s. @1: the initial velocity was missed; @2: $2.0+1.5\times10$, as if accelerating for all 10 s; @3: $2.0+1.5$.' % (U, sf(vf, 2), U),
    fig=graph(10, 2, 0, 2, 0.5, [([(0, 1.5), (4, 1.5)], 'very thick'), ([(4, 0), (10, 0)], 'very thick')], ylab=AL, u=0.6, uy=0.7,
              yt=[0.5, 1, 1.5, 2], guides=[(4, 1.5)])))

# G-MC10 中：s–t 切線
f = lambda t: t * t
Q.append(mc(2,
    r'一個物體的 $s$–$t$ 圖如下所示，虛線是曲線在 $t=3$ s 時的切線。物體在 $t=3$ s 時的速度是多少？',
    r'The $s$–$t$ graph of an object is shown. The dashed line is the tangent to the curve at $t=3$ s. What is the velocity of the object at $t=3$ s?',
    r'6.0 %s' % U, [r'3.0 %s' % U, r'4.2 %s' % U, r'9.0 %s' % U],
    r'速度 = 切線斜率 $=\dfrac{21-0}{5.0-1.5}=6.0$ %s。@1：$\dfrac{9}{3}$ 是首 3 s 的平均速度；@2：$\dfrac{21}{5}$，切線不經原點；@3：把位移 9 m 當作速度。' % U,
    r'Velocity = slope of tangent $=\dfrac{21-0}{5.0-1.5}=6.0$ %s. @1: $\dfrac{9}{3}$ is the average velocity in the first 3 s; @2: $\dfrac{21}{5}$, the tangent does not pass through the origin; @3: the displacement 9 m taken as the velocity.' % U,
    fig=graph(5, 1, 0, 25, 5, [(smooth(f, 0, 5), 'very thick'), ([(1.5, 0), (5, 21)], 'thick,dashed')], ylab=SL, u=0.9, grid=True, minor=5,
              guides=[(3, 9)], labels=[(5, 21, '(5.0, 21)', 'below right')])))

# G-MC11 中：判斷題，兩條 s–t 直線
Q.append(mcs(2,
    r'兩名學生 P 和 Q 沿同一直路步行，他們的 $s$–$t$ 圖都是直線，在 $t=6$ s 時相交。P 的線由原點開始，較 Q 的線陡；Q 的線由 $s=10$ m 開始。下列哪些敘述是正確的？\\(1) P 的速率較 Q 的大。\\(2) 在 $t=6$ s 時，P 和 Q 的速度相同。\\(3) 在 $t=6$ s 時，P 和 Q 在同一位置。',
    r'Two students P and Q walk along the same straight road. Their $s$–$t$ graphs are both straight lines that cross at $t=6$ s. The line of P starts at the origin and is steeper than that of Q; the line of Q starts at $s=10$ m. Which of the following statements are correct?\\(1) P walks faster than Q.\\(2) P and Q have the same velocity at $t=6$ s.\\(3) P and Q are at the same position at $t=6$ s.',
    '13', ['1', '12', '123'],
    r'$s$–$t$ 圖的斜率代表速度，P 的線較陡，所以 P 較快，(1) 正確，而兩人速度一直不同，(2) 錯。兩線相交表示同一時刻位移相同，即兩人在同一位置，(3) 正確。',
    r'The slope of an $s$–$t$ graph is the velocity. P’s line is steeper, so P is faster: (1) is correct, and their velocities are never equal: (2) is wrong. Crossing lines mean equal displacements at that instant, i.e. the same position: (3) is correct.'))

# G-MC12 中：由 s–t（去、停、回）選 v–t
Q.append(mcg(2,
    r'一名學生由家中出發，以勻速步行到便利店，在店內停留一會，然後以較快的勻速沿原路走回家。取離開家的方向為正。下列哪一幅 $v$–$t$ 圖可代表他的運動？',
    r'A student walks from home to a convenience store at a uniform velocity, stays in the store for a while, then walks back home along the same route at a higher uniform speed. Take the direction away from home as positive. Which of the following $v$–$t$ graphs can represent his motion?',
    (r'$v$', [([(0, 0.5), (0.4, 0.5)], 'very thick'), ([(0.4, 0), (0.65, 0)], 'very thick'), ([(0.65, -0.8), (1, -0.8)], 'very thick')], {'ymin': -1.0}),
    [(r'$v$', [([(0, 0.5), (0.4, 0.5)], 'very thick'), ([(0.4, 0), (0.65, 0)], 'very thick'), ([(0.65, 0.8), (1, 0.8)], 'very thick')], {'ymin': -1.0}),
     (r'$v$', [([(0, 0), (0.4, 0.5), (0.65, 0.5), (1, 0)], 'very thick')], {'ymin': -1.0}),
     (r'$v$', [([(0, 0.8), (0.4, 0.8)], 'very thick'), ([(0.4, 0), (0.65, 0)], 'very thick'), ([(0.65, -0.5), (1, -0.5)], 'very thick')], {'ymin': -1.0})],
    r'去程速度為正且不變；在店內 $v=0$；回程向負方向運動，速度為負，而且速率較大，線離時間軸較遠。@1：回程速度應為負值；@2：這是 $s$–$t$ 圖的形狀；@3：回程速率較去程小，與題意不符。',
    r'Going: constant positive velocity; in the store: $v=0$; returning: negative velocity of larger magnitude, so the line is farther below the axis. @1: the return velocity should be negative; @2: this is the shape of the $s$–$t$ graph; @3: the return speed is smaller, which contradicts the question.'))

# G-MC13 中：s–t 平均速度
p = [(0, 0), (4, 24), (6, 24), (10, 12)]
avv = 12 / 10
Q.append(mc(2,
    r'下圖是一隻小狗沿直線奔跑的 $s$–$t$ 圖。小狗在 $t=0$ 至 $t=10$ s 期間的平均速度是多少？',
    r'The figure shows the $s$–$t$ graph of a puppy running along a straight line. What is the average velocity of the puppy from $t=0$ to $t=10$ s?',
    r'%s %s' % (sf(avv, 2), U), [r'3.6 %s' % U, r'2.4 %s' % U, r'0'],
    r'平均速度 $=\dfrac{\text{總位移}}{\text{時間}}=\dfrac{12-0}{10}=%s$ %s。@1：$\dfrac{24+12}{10}$ 是平均速率；@2：$\dfrac{24}{10}$，用了最大位移；@3：誤以為小狗回到出發點。' % (sf(avv, 2), U),
    r'Average velocity $=\dfrac{\text{total displacement}}{\text{time}}=\dfrac{12-0}{10}=%s$ %s. @1: $\dfrac{24+12}{10}$ is the average speed; @2: $\dfrac{24}{10}$, using the maximum displacement; @3: wrongly thought the puppy returns to the start.' % (sf(avv, 2), U),
    fig=graph(10, 2, 0, 24, 4, [(p, 'very thick')], ylab=SL, u=0.6, grid=True, minor=2)))

# ---------- graphs MC 難 ----------
# G-MC14 難：由 a–t 選 v–t
Q.append(mcg(3,
    r'一個物體由靜止開始運動。它在 $t=0$ 至 $t=3$ s 的加速度為 $+2$ %s，在 $t=3$ s 至 $t=9$ s 的加速度為 $-1$ %s。下列哪一幅 $v$–$t$ 圖可代表物體的運動？' % (U2, U2),
    r'An object starts from rest. Its acceleration is $+2$ %s from $t=0$ to $t=3$ s and $-1$ %s from $t=3$ s to $t=9$ s. Which of the following $v$–$t$ graphs can represent its motion?' % (U2, U2),
    (r'$v$', [([(0, 0), (1 / 3, 0.6), (1, 0)], 'very thick')], {'ymin': -1.0, 'marks': [(1 / 3, 0, '3', 'below'), (1, 0, '9', 'below'), (1 / 3, 0.6, '6', 'above')]}),
    [(r'$v$', [([(0, 0), (1 / 3, 0.6), (2 / 3, 0), (1, -0.6)], 'very thick')], {'ymin': -1.0, 'marks': [(1 / 3, 0, '3', 'below'), (1, 0, '9', 'above'), (1 / 3, 0.6, '6', 'above')]}),
     (r'$v$', [([(0, 0), (1 / 3, 0.6), (1, 0.6)], 'very thick')], {'ymin': -1.0, 'marks': [(1 / 3, 0, '3', 'below'), (1, 0, '9', 'below'), (1 / 3, 0.6, '6', 'above')]}),
     (r'$v$', [([(0, 0), (1 / 3, 0.6), (1, -0.3)], 'very thick')], {'ymin': -1.0, 'marks': [(1 / 3, 0, '3', 'below'), (1, 0, '9', 'above'), (1 / 3, 0.6, '6', 'above')]})],
    r'0–3 s：$v$ 由 0 增至 $2\times3=6$ %s；3–9 s：$v$ 每秒減 1 %s，6 s 後 $v=6-6=0$。所以 $v$–$t$ 圖由 6 %s 直線下降至 $t=9$ s 時剛好為零。@1：減速太快，$t=6$ s 已為零；@2：第二段速度不變；@3：$t=9$ s 時速度為負。' % (U, U, U),
    r'0–3 s: $v$ rises from 0 to $2\times3=6$ %s; 3–9 s: $v$ decreases by 1 %s each second, so after 6 s, $v=6-6=0$. The graph falls from 6 %s to exactly zero at $t=9$ s. @1: decelerates too fast, reaching zero at $t=6$ s; @2: constant velocity in the second stage; @3: negative velocity at $t=9$ s.' % (U, U, U),
    zh_after=r'（圖中 $t$ 以 s 為單位，$v$ 以 m s$^{-1}$ 為單位。）', en_after=r'($t$ in s and $v$ in m s$^{-1}$.)'))

# G-MC15 難：s–t 拋物線的判斷題
Q.append(mcs(3,
    r'一個物體沿直線運動，其 $s$–$t$ 圖是一條拋物線：$s$ 由 $t=0$ 時的 0 增加至 $t=3$ s 時的最大值 18 m，然後在 $t=6$ s 時回到 0。下列哪些敘述是正確的？\\(1) 在 $t=3$ s 時，物體的速度為零。\\(2) 在 $t=3$ s 時，物體的加速度為零。\\(3) 在 $t=6$ s 時，物體回到出發點。',
    r'An object moves along a straight line. Its $s$–$t$ graph is a parabola: $s$ rises from 0 at $t=0$ to a maximum of 18 m at $t=3$ s, and returns to 0 at $t=6$ s. Which of the following statements are correct?\\(1) The velocity of the object is zero at $t=3$ s.\\(2) The acceleration of the object is zero at $t=3$ s.\\(3) The object returns to its starting point at $t=6$ s.',
    '13', ['1', '12', '123'],
    r'$t=3$ s 時 $s$–$t$ 圖的切線水平，速度為零，(1) 正確。但速度由正變負，一直在改變，加速度不為零（拋物線表示勻加速度），(2) 錯。$t=6$ s 時 $s=0$，(3) 正確。',
    r'At $t=3$ s the tangent to the $s$–$t$ graph is horizontal, so the velocity is zero: (1) is correct. The velocity changes from positive to negative, so the acceleration is not zero (a parabola means uniform acceleration): (2) is wrong. $s=0$ at $t=6$ s: (3) is correct.'))

# G-MC16 難：s–t 兩段平均速率
Ds, D = 8 + 12, 4
NUM['GMC16'] = (Ds / 6, 3.333)
Q.append(mc(3,
    r'下圖是一個物體沿直線運動的 $s$–$t$ 圖。物體在 $t=0$ 至 $t=6$ s 期間的平均速率是多少？',
    r'The figure shows the $s$–$t$ graph of an object moving along a straight line. What is the average speed of the object from $t=0$ to $t=6$ s?',
    r'%s %s' % (sf(Ds / 6, 2), U), [r'%s %s' % (sf(D / 6, 2), U), r'2.0 %s' % U, r'3.5 %s' % U],
    r'0–2 s：由 8 m 到 0，走了 8 m；2–6 s：由 0 到 12 m，走了 12 m。路程 $=20$ m，平均速率 $=\dfrac{20}{6}=%s$ %s。@1：$\dfrac{12-8}{6}$ 是平均速度；@2：$\dfrac{12}{6}$，只看最後位置；@3：兩段速率（4 與 3 %s）的平均。' % (sf(Ds / 6, 2), U, U),
    r'0–2 s: from 8 m to 0, i.e. 8 m; 2–6 s: from 0 to 12 m, i.e. 12 m. Distance $=20$ m; average speed $=\dfrac{20}{6}=%s$ %s. @1: $\dfrac{12-8}{6}$ is the average velocity; @2: $\dfrac{12}{6}$, final position only; @3: the mean of the two speeds (4 and 3 %s).' % (sf(Ds / 6, 2), U, U),
    fig=graph(6, 1, 0, 12, 2, [([(0, 8), (2, 0), (6, 12)], 'very thick')], ylab=SL, u=0.7, grid=True)))

# G-MC17 難：由 v–t 求最小位置
p = [(0, -4), (8, 4)]
smin = 6 + disp(p, 0, 4)
NUM['GMC17'] = (smin, -2)
Q.append(mc(3,
    r'取向右為正。一個物體在 $t=0$ 時位於參考點 O 右方 6 m（即 $s=+6$ m），其 $v$–$t$ 圖是一條由 $(0,\ -4\text{ m s}^{-1})$ 至 $(8\text{ s},\ +4\text{ m s}^{-1})$ 的直線。在 $t=0$ 至 $t=8$ s 期間，物體位置 $s$ 的最小值是多少？',
    r'Take rightwards as positive. At $t=0$ an object is 6 m to the right of a reference point O (i.e. $s=+6$ m). Its $v$–$t$ graph is a straight line from $(0,\ -4\text{ m s}^{-1})$ to $(8\text{ s},\ +4\text{ m s}^{-1})$. What is the minimum value of the position $s$ of the object from $t=0$ to $t=8$ s?',
    r'$-2$ m', [r'$-8$ m', r'$+2$ m', r'$-10$ m'],
    r'$t=4$ s 時 $v=0$，物體在 0–4 s 向左移動，面積 $=-\dfrac12\times4\times4=-8$ m。最小位置 $s=6-8=-2$ m（之後物體向右移動）。@1：只計位移，漏了起點 $+6$ m；@2：$8-6$，正負搞錯；@3：把整段 0–8 s 當作一個向左的三角形，$6-\dfrac12\times8\times4=-10$ m。',
    r'$v=0$ at $t=4$ s. The object moves left during 0–4 s, area $=-\dfrac12\times4\times4=-8$ m. Minimum position $s=6-8=-2$ m (afterwards it moves right). @1: the displacement only, missing the initial $+6$ m; @2: $8-6$, signs mixed up; @3: treats the whole 0–8 s as one leftward triangle, $6-\dfrac12\times8\times4=-10$ m.'))
# =====================================================================
# 課題 area：SQ（20）
# =====================================================================
T = 'area'

# A-SQ1 易：巴士 v–t 梯形
p = [(0, 0), (8, 12), (38, 12), (50, 0)]
a1 = 12 / 8; D = disp(p)
NUM['ASQ1'] = (D, 480)
Q.append(sq(1,
    r'一輛巴士由一個車站開往下一個車站，沿直路行駛，其 $v$–$t$ 圖如下所示。',
    r'A bus travels along a straight road from one bus stop to the next. Its $v$–$t$ graph is shown below.',
    [P(2, 2, r'求巴士在首 8 s 內的加速度。', r'Find the acceleration of the bus in the first 8 s.',
       r'$a=\dfrac{12-0}{8}$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a1, 2), U2), r'$a=\dfrac{12-0}{8}$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a1, 2), U2), '1M+1A'),
     P(2, 3, r'求兩個車站之間的距離。', r'Find the distance between the two bus stops.',
       r'距離 = 圖下面積 $=\dfrac{(30+50)\times12}{2}$ \quad 1M\\$=%s$ m \quad 1A' % g(D), r'Distance = area under graph $=\dfrac{(30+50)\times12}{2}$ \quad 1M\\$=%s$ m \quad 1A' % g(D), '1M+1A'),
     P(1, 2, r'巴士在哪一段時間內減速？', r'During which time interval does the bus decelerate?',
       r'$t=38$ s 至 $t=50$ s \quad 1A', r'From $t=38$ s to $t=50$ s \quad 1A', '1A')],
    fig=graph(50, 10, 0, 14, 2, [(p, 'very thick')], u=1.0, uy=0.35, xt=[8, 20, 30, 38, 50], yt=[4, 8, 12],
              guides=[(8, 12), (38, 12)])))

# A-SQ2 易：單車兩段
p = [(0, 0), (4, 6), (14, 6)]
D = disp(p)
Q.append(sq(1,
    r'一名學生踏單車沿直路由靜止出發，其 $v$–$t$ 圖如下所示。',
    r'A student rides a bicycle from rest along a straight road. The $v$–$t$ graph is shown below.',
    [P(2, 3, r'描述單車在 $t=0$ 至 $t=4$ s 及 $t=4$ s 至 $t=14$ s 期間的運動。', r'Describe the motion of the bicycle from $t=0$ to $t=4$ s and from $t=4$ s to $t=14$ s.',
       r'0–4 s：由靜止開始以勻加速度運動 \quad 1A\\4–14 s：以 6 %s 勻速運動 \quad 1A' % U, r'0–4 s: uniform acceleration from rest \quad 1A\\4–14 s: uniform velocity of 6 %s \quad 1A' % U, '1A+1A'),
     P(2, 3, r'求單車在 14 s 內移動的距離。', r'Find the distance travelled by the bicycle in 14 s.',
       r'距離 $=\dfrac12\times4\times6+10\times6$ \quad 1M\\$=%s$ m \quad 1A' % g(D), r'Distance $=\dfrac12\times4\times6+10\times6$ \quad 1M\\$=%s$ m \quad 1A' % g(D), '1M+1A')],
    fig=graph(14, 2, 0, 8, 2, [(p, 'very thick')], u=0.6, grid=True, guides=[(4, 6)])))

# A-SQ3 易：升降機上升
p = [(0, 0), (2, 3), (10, 3), (13, 0)]
H = disp(p)
NUM['ASQ3'] = (H, 31.5)
Q.append(sq(1,
    r'取向上為正。一部升降機由地下開始上升，其 $v$–$t$ 圖如下所示。',
    r'Take upwards as positive. A lift starts rising from the ground floor. Its $v$–$t$ graph is shown below.',
    [P(2, 3, r'求升降機在 $t=0$ 至 $t=2$ s 及 $t=10$ s 至 $t=13$ s 期間的加速度。', r'Find the acceleration of the lift from $t=0$ to $t=2$ s and from $t=10$ s to $t=13$ s.',
       r'$a_1=\dfrac{3}{2}=1.5$ %s \quad 1A\\$a_2=\dfrac{0-3}{3}=-1.0$ %s \quad 1A' % (U2, U2), r'$a_1=\dfrac{3}{2}=1.5$ %s \quad 1A\\$a_2=\dfrac{0-3}{3}=-1.0$ %s \quad 1A' % (U2, U2), '1A+1A'),
     P(2, 3, r'求升降機上升的高度。', r'Find the height risen by the lift.',
       r'高度 $=\dfrac{(8+13)\times3}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(H, 3), r'Height $=\dfrac{(8+13)\times3}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(H, 3), '1M+1A')],
    fig=graph(14, 2, 0, 4, 1, [(p, 'very thick')], u=0.55, grid=True, minor=2)))

# A-SQ4 易：火車剎車
Q.append(sq(1,
    r'一列火車以 25 %s 行駛，然後以勻減速度剎車，在 50 s 內停下。' % U,
    r'A train travelling at 25 %s brakes with uniform deceleration and stops in 50 s.' % U,
    [P(1, 3, r'繪畫火車剎車期間的 $v$–$t$ 圖，並標示有關數值。', r'Sketch the $v$–$t$ graph of the train while braking, marking the relevant values.',
       r'由 (0, 25) 至 (50, 0) 的直線 \quad 1A', r'A straight line from (0, 25) to (50, 0) \quad 1A', '1A'),
     P(2, 2, r'求火車的減速度。', r'Find the deceleration of the train.',
       r'$a=\dfrac{0-25}{50}$ \quad 1M\\減速度 $=0.50$ %s \quad 1A' % U2, r'$a=\dfrac{0-25}{50}$ \quad 1M\\Deceleration $=0.50$ %s \quad 1A' % U2, '1M+1A'),
     P(2, 2, r'利用 (a) 的線圖，求火車的剎車距離。', r'Using the graph in (a), find the braking distance of the train.',
       r'距離 = 三角形面積 $=\dfrac12\times50\times25$ \quad 1M\\$=625$ m \quad 1A', r'Distance = triangle area $=\dfrac12\times50\times25$ \quad 1M\\$=625$ m \quad 1A', '1M+1A')]))

# A-SQ5 易：遙控車向右後向左
p = [(0, 3), (4, 3), (6, -3), (10, -3)]
NUM['ASQ5'] = (disp(p), 0)
Q.append(sq(1,
    r'取向右為正。一輛遙控車沿直線運動，其 $v$–$t$ 圖如下所示。',
    r'Take rightwards as positive. A remote-controlled car moves along a straight line. Its $v$–$t$ graph is shown below.',
    [P(1, 1, r'遙控車在 $t=6$ s 至 $t=10$ s 期間向哪個方向運動？', r'In which direction does the car move from $t=6$ s to $t=10$ s?',
       r'向左 \quad 1A', r'To the left \quad 1A', '1A'),
     P(1, 2, r'求遙控車在首 4 s 內的位移。', r'Find the displacement of the car in the first 4 s.',
       r'$3\times4=12$ m（向右） \quad 1A', r'$3\times4=12$ m (to the right) \quad 1A', '1A'),
     P(2, 3, r'在 $t=10$ s 時，遙控車在哪裏？試加以解釋。', r'Where is the car at $t=10$ s? Explain.',
       r'4–6 s 的面積：上下兩個三角形互相抵消，為 0；6–10 s 位移 $=-12$ m \quad 1M\\總位移 $=12+0-12=0$，遙控車回到出發點 \quad 1A', r'4–6 s: the two triangles cancel, giving 0; 6–10 s: displacement $=-12$ m \quad 1M\\Total displacement $=12+0-12=0$, the car is back at its starting point \quad 1A', '1M+1A')],
    fig=graph(10, 1, -4, 4, 1, [(p, 'very thick')], u=0.55, grid=True)))

# A-SQ6 易：短跑數據表
tt = [0, 1, 2, 3, 4, 5, 6]; vv = [0, 2.5, 5.0, 7.5, 10.0, 10.0, 10.0]
D = 0.5 * 4 * 10 + 2 * 10
Q.append(sq(1,
    r'一名短跑運動員沿直跑道起跑，下表記錄了他在不同時刻的速度。',
    r'A sprinter starts running along a straight track. The table shows his velocity at different times.',
    [P(2, 2, r'求運動員在首 4 s 內的加速度。', r'Find the acceleration of the sprinter in the first 4 s.',
       r'$a=\dfrac{10.0-0}{4}$ \quad 1M\\$=2.5$ %s \quad 1A' % U2, r'$a=\dfrac{10.0-0}{4}$ \quad 1M\\$=2.5$ %s \quad 1A' % U2, '1M+1A'),
     P(2, 3, r'利用 $v$–$t$ 圖的面積，求運動員在 6 s 內跑了多遠。', r'Using the area under the $v$–$t$ graph, find how far the sprinter runs in 6 s.',
       r'距離 $=\dfrac12\times4\times10.0+2\times10.0$ \quad 1M\\$=%s$ m \quad 1A' % g(D), r'Distance $=\dfrac12\times4\times10.0+2\times10.0$ \quad 1M\\$=%s$ m \quad 1A' % g(D), '1M+1A')],
    fig=table([(r'$t$ / s', [str(x) for x in tt]), (r'$v$ / m s$^{-1}$', ['0', '2.5', '5.0', '7.5', '10.0', '10.0', '10.0'])], hw=2.2, cw=0.95)))

# ---------- area SQ 中 ----------
# A-SQ7 中：交通燈前剎車（無圖）
v0, tr, dec = 18.0, 0.50, 6.0
d1 = v0 * tr; tb = v0 / dec; d2 = 0.5 * v0 * tb; dtot = d1 + d2
NUM['ASQ7'] = (dtot, 36)
Q.append(sq(2,
    r'一名司機以 18 %s 駕駛汽車，看見前方 30 m 的交通燈轉為紅燈。他的反應時間是 0.50 s，剎車後汽車以 6.0 %s 的勻減速度減速。' % (U, U2),
    r'A driver is driving at 18 %s when he sees a traffic light 30 m ahead turn red. His reaction time is 0.50 s, and after braking the car decelerates uniformly at 6.0 %s.' % (U, U2),
    [P(2, 4, r'繪畫汽車由司機看見紅燈至汽車停下的 $v$–$t$ 圖，並標示有關數值。', r'Sketch the $v$–$t$ graph of the car from the moment the driver sees the red light until the car stops, marking the relevant values.',
       r'0–0.50 s 水平線 $v=18$ %s \quad 1A\\直線下降至 $t=3.5$ s 時 $v=0$ \quad 1A' % U, r'Horizontal line $v=18$ %s from 0 to 0.50 s \quad 1A\\Straight line falling to $v=0$ at $t=3.5$ s \quad 1A' % U, '1A+1A'),
     P(2, 3, r'利用線圖求汽車的停車距離。', r'Using the graph, find the stopping distance of the car.',
       r'$18\times0.50+\dfrac12\times3.0\times18$ \quad 1M\\$=%s$ m \quad 1A' % g(dtot), r'$18\times0.50+\dfrac12\times3.0\times18$ \quad 1M\\$=%s$ m \quad 1A' % g(dtot), '1M+1A'),
     P(2, 3, r'汽車能否在交通燈前停下？如司機的反應時間縮短至 0.20 s，答案會否改變？試加以解釋。', r'Can the car stop before the traffic light? Would the answer change if the reaction time were reduced to 0.20 s? Explain.',
       r'$%s$ m $>30$ m，不能 \quad 1A\\反應距離變為 $18\times0.20=3.6$ m，停車距離 $=3.6+27=30.6$ m，仍大於 30 m，答案不變 \quad 1A' % g(dtot),
       r'$%s$ m $>30$ m, so it cannot \quad 1A\\Reaction distance becomes $18\times0.20=3.6$ m, stopping distance $=3.6+27=30.6$ m, still more than 30 m: no change \quad 1A' % g(dtot), '1A+1A')]))

# A-SQ8 中：小球沿斜面上下（位移與路程）
p = [(0, 5), (4, -5)]
a8 = (p[1][1] - p[0][1]) / (p[1][0] - p[0][0]); up8 = 0.5 * 2 * 5
NUM['ASQ8'] = (a8, -2.5); NUM['ASQ8b'] = (dist(p), 10); NUM['ASQ8c'] = (disp(p), 0)
Q.append(sq(2,
    r'取沿斜面向上為正。一個小球在 $t=0$ 時沿光滑斜面向上滾動，其 $v$–$t$ 圖如下所示。',
    r'Take up the slope as positive. A ball rolls up a smooth slope at $t=0$. Its $v$–$t$ graph is shown below.',
    [P(2, 2, r'求小球的加速度。', r'Find the acceleration of the ball.',
       r'$a=\dfrac{-5-5}{4}$ \quad 1M\\$=%s$ %s（沿斜面向下 %s %s） \quad 1A' % (sf(a8, 2), U2, sf(-a8, 2), U2), r'$a=\dfrac{-5-5}{4}$ \quad 1M\\$=%s$ %s (%s %s down the slope) \quad 1A' % (sf(a8, 2), U2, sf(-a8, 2), U2), '1M+1A'),
     P(2, 2, r'求小球沿斜面上升的最大距離。', r'Find the maximum distance travelled by the ball up the slope.',
       r'$\dfrac12\times2\times5$ \quad 1M\\$=%s$ m \quad 1A' % sf(up8, 2), r'$\dfrac12\times2\times5$ \quad 1M\\$=%s$ m \quad 1A' % sf(up8, 2), '1M+1A'),
     P(2, 3, r'一名學生說：「由 $t=0$ 至 $t=4$ s，時間軸上方與下方的面積互相抵消，所以小球在這 4 s 內移動的路程是零。」解釋這說法為何錯誤，並求小球在這 4 s 內移動的路程。', r'A student says, "From $t=0$ to $t=4$ s, the areas above and below the time axis cancel out, so the distance travelled by the ball in these 4 s is zero." Explain why this statement is wrong, and find the distance travelled by the ball in these 4 s.',
       r'面積互相抵消只表示位移為零（小球回到出發點），不是路程為零 \quad 1A\\路程 $=%s+%s=%s$ m \quad 1A' % (sf(up8, 2), sf(up8, 2), sf(dist(p), 2)), r'The areas cancelling only means the displacement is zero (the ball is back at its starting point), not the distance \quad 1A\\Distance $=%s+%s=%s$ m \quad 1A' % (sf(up8, 2), sf(up8, 2), sf(dist(p), 2)), '1A+1A')],
    fig=graph(4, 0.5, -5, 5, 1, [(p, 'very thick')], u=0.55, grid=True, xt=[1, 2, 3, 4])))

# A-SQ9 中：兩名跑手
pP = [(0, 0), (3, 9), (12, 9)]; pQ = [(0, 0), (5, 10), (12, 10)]
gap5 = disp(pP, 0, 5) - disp(pQ, 0, 5)
tm = 11.5; sm = disp(pQ, 0, tm)
NUM['ASQ9'] = (disp(pP, 0, tm), sm); NUM['ASQ9b'] = (gap5, 6.5)
Q.append(sq(2,
    r'兩名跑手 P 和 Q 在 $t=0$ 時由同一起點出發，沿直路跑同一方向。他們的 $v$–$t$ 圖如下所示。',
    r'Two runners P and Q start from the same starting line at $t=0$ and run in the same direction along a straight road. Their $v$–$t$ graphs are shown below.',
    [P(2, 3, r'在 $t=5$ s 時，誰領先？領先多少？', r'At $t=5$ s, who is ahead and by how much?',
       r'P：$\dfrac12\times3\times9+2\times9=31.5$ m；Q：$\dfrac12\times5\times10=25$ m \quad 1M\\P 領先 %s m \quad 1A' % sf(gap5, 2),
       r'P: $\dfrac12\times3\times9+2\times9=31.5$ m; Q: $\dfrac12\times5\times10=25$ m \quad 1M\\P is ahead by %s m \quad 1A' % sf(gap5, 2), '1M+1A'),
     P(3, 4, r'求 Q 追上 P 的時刻。', r'Find the time at which Q catches up with P.',
       r'$t\ge5$ s 時，P：$13.5+9(t-3)$；Q：$25+10(t-5)$ \quad 1M\\$9t-13.5=10t-25$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tm, 3),
       r'For $t\ge5$ s, P: $13.5+9(t-3)$; Q: $25+10(t-5)$ \quad 1M\\$9t-13.5=10t-25$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tm, 3), '2M+1A'),
     P(1, 2, r'求 Q 追上 P 時兩人與起點的距離。', r'Find their distance from the starting line when Q catches up with P.',
       r'$10\times11.5-25=%s$ m \quad 1A' % g(sm), r'$10\times11.5-25=%s$ m \quad 1A' % g(sm), '1A')],
    fig=graph(12, 1, 0, 12, 2, [(pP, 'very thick'), (pQ, 'very thick')], u=0.5, grid=True,
              labels=[(12, 9, 'P', 'right'), (12, 10, 'Q', 'right')])))

# A-SQ10 中：遙控車往返
p = [(0, 0), (2, 4), (5, 4), (7, 0), (8, -2), (10, -2), (11, 0)]
D = disp(p); Ds = dist(p)
NUM['ASQ10'] = (D, 14); NUM['ASQ10b'] = (Ds, 26)
Q.append(sq(2,
    r'取向東為正。一輛玩具車沿東西方向的直路運動，其 $v$–$t$ 圖如下所示。',
    r'Take east as positive. A toy car moves along a straight east–west track. Its $v$–$t$ graph is shown below.',
    [P(2, 3, r'求玩具車在 $t=5$ s 至 $t=8$ s 期間的加速度。', r'Find the acceleration of the toy car from $t=5$ s to $t=8$ s.',
       r'$a=\dfrac{-2-4}{8-5}$ \quad 1M\\$=-2.0$ %s，即向西 2.0 %s \quad 1A' % (U2, U2), r'$a=\dfrac{-2-4}{8-5}$ \quad 1M\\$=-2.0$ %s, i.e. 2.0 %s towards the west \quad 1A' % (U2, U2), '1M+1A'),
     P(2, 3, r'求玩具車在 11 s 內所移動的路程。', r'Find the distance travelled by the toy car in 11 s.',
       r'向東：$\dfrac{(3+7)\times4}{2}=20$ m；向西：$\dfrac{(2+4)\times2}{2}=6$ m \quad 1M\\路程 $=%s$ m \quad 1A' % g(Ds),
       r'Eastwards: $\dfrac{(3+7)\times4}{2}=20$ m; westwards: $\dfrac{(2+4)\times2}{2}=6$ m \quad 1M\\Distance $=%s$ m \quad 1A' % g(Ds), '1M+1A'),
     P(1, 2, r'在 $t=11$ s 時，玩具車在出發點的哪一方？相距多遠？', r'At $t=11$ s, on which side of the starting point is the toy car and how far is it from there?',
       r'出發點以東 %s m \quad 1A' % g(D), r'%s m east of the starting point \quad 1A' % g(D), '1A')],
    fig=graph(11, 1, -3, 5, 1, [(p, 'very thick')], u=0.5, grid=True)))

# A-SQ11 中：列車站間（未知勻速時間）
a1, dc, vm, L = 0.80, 1.0, 20.0, 2000.0
t1 = vm / a1; t3 = vm / dc; s1 = 0.5 * vm * t1; s3 = 0.5 * vm * t3
t2 = (L - s1 - s3) / vm
NUM['ASQ11'] = (t2, 77.5)
Q.append(sq(2,
    r'一列火車由靜止離開車站，以 0.80 %s 的勻加速度行駛 25 s，然後以勻速行駛，最後以 1.0 %s 的勻減速度減速，剛好在 2.0 km 外的下一個車站停下。' % (U2, U2),
    r'A train leaves a station from rest with a uniform acceleration of 0.80 %s for 25 s. It then travels at a uniform speed and finally decelerates uniformly at 1.0 %s, stopping exactly at the next station 2.0 km away.' % (U2, U2),
    [P(1, 2, r'求火車的最高速率。', r'Find the maximum speed of the train.',
       r'$v=0.80\times25=%s$ %s \quad 1A' % (g(vm), U), r'$v=0.80\times25=%s$ %s \quad 1A' % (g(vm), U), '1A'),
     P(2, 3, r'繪畫火車的 $v$–$t$ 圖的形狀，並在圖上標示減速所需的時間。', r'Sketch the shape of the $v$–$t$ graph of the train and mark on it the time needed for decelerating.',
       r'梯形：上升、水平、下降 \quad 1A\\減速時間 $=\dfrac{20}{1.0}=%s$ s \quad 1A' % g(t3), r'Trapezium: rising, horizontal, falling \quad 1A\\Decelerating time $=\dfrac{20}{1.0}=%s$ s \quad 1A' % g(t3), '1A+1A'),
     P(3, 4, r'求火車以勻速行駛的時間。', r'Find the time for which the train travels at uniform speed.',
       r'加速：$\dfrac12\times25\times20=%s$ m；減速：$\dfrac12\times20\times20=%s$ m \quad 1M\\勻速距離 $=2000-%s-%s=%s$ m \quad 1M\\時間 $=\dfrac{%s}{20}=%s$ s \quad 1A' % (g(s1), g(s3), g(s1), g(s3), g(L - s1 - s3), g(L - s1 - s3), sf(t2, 3)),
       r'Accelerating: $\dfrac12\times25\times20=%s$ m; decelerating: $\dfrac12\times20\times20=%s$ m \quad 1M\\Uniform-speed distance $=2000-%s-%s=%s$ m \quad 1M\\Time $=\dfrac{%s}{20}=%s$ s \quad 1A' % (g(s1), g(s3), g(s1), g(s3), g(L - s1 - s3), g(L - s1 - s3), sf(t2, 3)), '2M+1A')]))

# A-SQ12 中：巴士追單車手
vS, aP, vPm = 6.0, 1.0, 9.0
te = vS / aP; gap_e = vS * te - 0.5 * aP * te ** 2
t1 = vPm / aP; sP1 = 0.5 * vPm * t1; sS1 = vS * t1
tc = t1 + (sS1 - sP1) / (vPm - vS)
NUM['ASQ12'] = (tc, 13.5); NUM['ASQ12b'] = (gap_e, 18)
Q.append(sq(2,
    r'一名單車手以 6.0 %s 的勻速經過一個巴士站。同一時刻，停在站內的巴士由靜止開始以 1.0 %s 的勻加速度沿同一方向開出，達到 9.0 %s 後以該速率勻速行駛。' % (U, U2, U),
    r'A cyclist passes a bus stop at a uniform speed of 6.0 %s. At the same instant, a bus at the stop starts from rest and moves off in the same direction with a uniform acceleration of 1.0 %s until it reaches 9.0 %s, after which it moves at that uniform speed.' % (U, U2, U),
    [P(2, 3, r'在同一坐標軸上繪畫單車手及巴士的 $v$–$t$ 圖，由 $t=0$ 至 $t=16$ s。', r'On the same axes, sketch the $v$–$t$ graphs of the cyclist and the bus from $t=0$ to $t=16$ s.',
       r'單車手：$v=6.0$ %s 的水平線 \quad 1A\\巴士：直線由 0 升至 $t=%s$ s 時 9.0 %s，然後水平 \quad 1A' % (U, sf(t1, 2), U), r'Cyclist: horizontal line at $v=6.0$ %s \quad 1A\\Bus: straight line from 0 to 9.0 %s at $t=%s$ s, then horizontal \quad 1A' % (U, U, sf(t1, 2)), '1A+1A'),
     P(2, 3, r'巴士追上單車手之前，兩者何時相距最遠？求該最大距離。', r'Before the bus catches up with the cyclist, when are they farthest apart? Find this maximum separation.',
       r'速度相同時，$t=\dfrac{6.0}{1.0}=%s$ s \quad 1A\\距離 $=6.0\times6.0-\dfrac12\times6.0\times6.0=%s$ m \quad 1A' % (sf(te, 2), sf(gap_e, 2)), r'When the velocities are equal, $t=\dfrac{6.0}{1.0}=%s$ s \quad 1A\\Separation $=6.0\times6.0-\dfrac12\times6.0\times6.0=%s$ m \quad 1A' % (sf(te, 2), sf(gap_e, 2)), '1A+1A'),
     P(3, 4, r'求巴士追上單車手的時刻。', r'Find the time at which the bus catches up with the cyclist.',
       r'$t=%s$ s 時，巴士走了 $\dfrac12\times9.0\times9.0=%s$ m，單車手走了 $6.0\times9.0=%s$ m \quad 1M\\之後兩者距離以 $9.0-6.0=3.0$ %s 的速率縮短：$\dfrac{%s}{3.0}=%s$ s \quad 1M\\$t=%s$ s \quad 1A' % (sf(t1, 2), g(sP1), g(sS1), U, g(sS1 - sP1), sf((sS1 - sP1) / 3, 2), sf(tc, 3)),
       r'At $t=%s$ s the bus has moved $\dfrac12\times9.0\times9.0=%s$ m and the cyclist $6.0\times9.0=%s$ m \quad 1M\\The gap then closes at $9.0-6.0=3.0$ %s: $\dfrac{%s}{3.0}=%s$ s \quad 1M\\$t=%s$ s \quad 1A' % (sf(t1, 2), g(sP1), g(sS1), U, g(sS1 - sP1), sf((sS1 - sP1) / 3, 2), sf(tc, 3)), '2M+1A')]))

# A-SQ13 中：由 -6 加速至 +6
p = [(0, -6), (6, 6)]
Q.append(sq(2,
    r'取向右為正。一個物體沿直線運動，其 $v$–$t$ 圖如下所示。',
    r'Take rightwards as positive. An object moves along a straight line. Its $v$–$t$ graph is shown below.',
    [P(2, 2, r'求物體的加速度，並說明其方向。', r'Find the acceleration of the object and state its direction.',
       r'$a=\dfrac{6-(-6)}{6}$ \quad 1M\\$=2.0$ %s，向右 \quad 1A' % U2, r'$a=\dfrac{6-(-6)}{6}$ \quad 1M\\$=2.0$ %s, to the right \quad 1A' % U2, '1M+1A'),
     P(1, 2, r'物體在何時改變運動方向？', r'When does the object change its direction of motion?',
       r'$t=3$ s（$v=0$） \quad 1A', r'At $t=3$ s ($v=0$) \quad 1A', '1A'),
     P(3, 4, r'求物體在 6 s 內的位移及所移動的路程。', r'Find the displacement of the object and the distance it travels in 6 s.',
       r'兩個三角形面積各為 $\dfrac12\times3\times6=9$ m，一負一正 \quad 1M\\位移 $=-9+9=0$ \quad 1A\\路程 $=9+9=18$ m \quad 1A',
       r'Each triangle has area $\dfrac12\times3\times6=9$ m, one negative and one positive \quad 1M\\Displacement $=-9+9=0$ \quad 1A\\Distance $=9+9=18$ m \quad 1A', '1M+2A')],
    fig=graph(6, 1, -6, 6, 3, [(p, 'very thick')], u=0.8, minor=3, grid=True)))

# A-SQ14 中：手推車數據記錄器數據
tt = [0, 2, 4, 6, 8, 10]; vv = [0.0, 0.6, 1.2, 1.8, 1.8, 1.8]
pp = list(zip(tt, vv)); D = disp(pp)
NUM['ASQ14'] = (D, 12.6)
Q.append(sq(2,
    r'一架手推車由靜止開始沿水平跑道運動。下表是數據記錄器每隔 2 s 記錄的手推車速度。',
    r'A trolley starts from rest and moves along a horizontal runway. The table shows its velocity recorded by a data-logger every 2 s.',
    [P(1, 2, r'手推車在哪一段時間內作勻加速運動？試加以解釋。', r'During which time interval does the trolley move with uniform acceleration? Explain.',
       r'0 至 6 s，因為每 2 s 速度增加相同（0.6 %s） \quad 1A' % U, r'0 to 6 s, as the velocity increases by the same amount (0.6 %s) every 2 s \quad 1A' % U, '1A'),
     P(2, 2, r'求該段時間內的加速度。', r'Find the acceleration during this interval.',
       r'$a=\dfrac{1.8-0}{6}$ \quad 1M\\$=0.30$ %s \quad 1A' % U2, r'$a=\dfrac{1.8-0}{6}$ \quad 1M\\$=0.30$ %s \quad 1A' % U2, '1M+1A'),
     P(2, 3, r'求手推車在 10 s 內移動的距離。', r'Find the distance travelled by the trolley in 10 s.',
       r'$\dfrac12\times6\times1.8+4\times1.8$ \quad 1M\\$=%s$ m \quad 1A' % sf(D, 3), r'$\dfrac12\times6\times1.8+4\times1.8$ \quad 1M\\$=%s$ m \quad 1A' % sf(D, 3), '1M+1A')],
    fig=table([(r'$t$ / s', [str(x) for x in tt]), (r'$v$ / m s$^{-1}$', ['0', '0.6', '1.2', '1.8', '1.8', '1.8'])], hw=2.2, cw=1.0)))

# A-SQ15 中：兩輛單車剎車比較
pX = [(0, 10), (4, 0)]; pY = [(0, 8), (5, 0)]
NUM['ASQ15'] = (disp(pX), disp(pY))
Q.append(sq(2,
    r'單車 X 和 Y 各自剎車，它們由開始剎車至停下的 $v$–$t$ 圖如下所示。',
    r'Bicycles X and Y each brake. Their $v$–$t$ graphs from the start of braking until they stop are shown below.',
    [P(2, 3, r'求兩輛單車的減速度。', r'Find the deceleration of each bicycle.',
       r'X：$\dfrac{10}{4}=2.5$ %s \quad 1A\\Y：$\dfrac{8}{5}=1.6$ %s \quad 1A' % (U2, U2), r'X: $\dfrac{10}{4}=2.5$ %s \quad 1A\\Y: $\dfrac{8}{5}=1.6$ %s \quad 1A' % (U2, U2), '1A+1A'),
     P(2, 3, r'求兩輛單車的剎車距離。', r'Find the braking distance of each bicycle.',
       r'X：$\dfrac12\times4\times10=20$ m；Y：$\dfrac12\times5\times8=20$ m \quad 1M+1A', r'X: $\dfrac12\times4\times10=20$ m; Y: $\dfrac12\times5\times8=20$ m \quad 1M+1A', '1M+1A'),
     P(2, 3, r'X 的減速度較大，但兩者的剎車距離相同。試解釋原因。', r'X has a larger deceleration, yet the braking distances are the same. Explain.',
       r'剎車距離 = $v$–$t$ 圖下面積，取決於初速及剎車時間 \quad 1A\\X 的初速較大，抵消了較短的剎車時間，兩個三角形面積剛好相等 \quad 1A',
       r'Braking distance = area under the $v$–$t$ graph, which depends on both the initial speed and the braking time \quad 1A\\X has a larger initial speed, which makes up for its shorter braking time, so the two triangles have equal areas \quad 1A', '1A+1A')],
    fig=graph(5, 1, 0, 12, 2, [(pX, 'very thick'), (pY, 'very thick')], u=0.75, grid=True,
              labels=[(0.6, 8.5, 'X', 'above right'), (3.6, 2.2, 'Y', 'above right')])))

# A-SQ16 中：升降機下降多少層
p = [(0, 0), (2, -2), (8, -2), (10, 0)]
D = disp(p)
NUM['ASQ16'] = (D, -16)
Q.append(sq(2,
    r'取向上為正。一部升降機由 5 樓開始下降，其 $v$–$t$ 圖如下所示。大廈每層高 3.2 m。',
    r'Take upwards as positive. A lift starts going down from the 5th floor. Its $v$–$t$ graph is shown below. Each storey of the building is 3.2 m high.',
    [P(2, 2, r'求升降機在 $t=0$ 至 $t=2$ s 期間的加速度，並說明負號的意義。', r'Find the acceleration of the lift from $t=0$ to $t=2$ s and state the meaning of the negative sign.',
       r'$a=\dfrac{-2-0}{2}=-1.0$ %s \quad 1A\\加速度向下 \quad 1A' % U2, r'$a=\dfrac{-2-0}{2}=-1.0$ %s \quad 1A\\The acceleration is downwards \quad 1A' % U2, '1A+1A'),
     P(2, 3, r'求升降機在 10 s 內的位移。', r'Find the displacement of the lift in 10 s.',
       r'$-\dfrac{(6+10)\times2}{2}$ \quad 1M\\$=-16$ m（向下 16 m） \quad 1A', r'$-\dfrac{(6+10)\times2}{2}$ \quad 1M\\$=-16$ m (16 m downwards) \quad 1A', '1M+1A'),
     P(1, 2, r'升降機停在哪一層？', r'At which floor does the lift stop?',
       r'$\dfrac{16}{3.2}=5$ 層，停在地下（G/F） \quad 1A', r'$\dfrac{16}{3.2}=5$ storeys down, i.e. the ground floor \quad 1A', '1A')],
    fig=graph(10, 1, -3, 1, 1, [(p, 'very thick')], u=0.55, grid=True)))

# ---------- area SQ 難 ----------
# A-SQ17 難：曲線 v–t（減速），數方格估算面積
f = lambda t: 16 * math.exp(-t / 5)
Dex = 16 * 5 * (1 - math.exp(-10 / 5))
NUM['ASQ17'] = (Dex, 69.17)
v10 = f(10)
Q.append(sq(3,
    r'一艘快艇在 $t=0$ 時關掉引擎，然後沿直線滑行並逐漸減速。下圖是它在其後 10 s 的 $v$–$t$ 圖。',
    r'A speedboat switches off its engine at $t=0$ and then glides along a straight line, slowing down gradually. The figure shows its $v$–$t$ graph for the next 10 s.',
    [P(2, 3, r'描述快艇減速度的大小如何隨時間改變，並加以解釋。', r'Describe how the magnitude of the deceleration of the speedboat changes with time. Explain your answer.',
       r'減速度逐漸減小 \quad 1A\\因為線圖（負）斜率的大小逐漸減小，曲線愈來愈平 \quad 1A', r'The deceleration decreases gradually \quad 1A\\because the magnitude of the (negative) slope of the graph decreases; the curve becomes flatter \quad 1A', '1A+1A'),
     P(3, 4, r'估算快艇在這 10 s 內移動的距離。', r'Estimate the distance travelled by the speedboat in these 10 s.',
       r'數圖下的方格（每大格代表 $2\times4=8$ m） \quad 1M\\約 %s 大格（接受 8.3–9.0 大格） \quad 1M\\距離約 %s m（接受 66 m 至 72 m） \quad 1A' % (sf(Dex / 8, 2), sf(Dex, 2)),
       r'Count the squares under the graph (each large square represents $2\times4=8$ m) \quad 1M\\About %s large squares (accept 8.3–9.0) \quad 1M\\Distance about %s m (accept 66 m to 72 m) \quad 1A' % (sf(Dex / 8, 2), sf(Dex, 2)), '2M+1A'),
     P(2, 3, r'一名學生以 $\dfrac{u+v}{2}\times t$ 計算這段距離。他的答案會偏大還是偏小？試加以解釋。', r'A student calculates this distance using $\dfrac{u+v}{2}\times t$. Is his answer too large or too small? Explain.',
       r'偏大 \quad 1A\\直線 $(0,16)$ 至 $(10, %s)$ 下的面積大於曲線下的面積（曲線在直線下方） \quad 1A' % sf(v10, 3),
       r'Too large \quad 1A\\The area under the straight line from $(0,16)$ to $(10, %s)$ is greater than that under the curve (the curve lies below the line) \quad 1A' % sf(v10, 3), '1A+1A')],
    fig=graph(10, 2, 0, 20, 4, [(smooth(f, 0, 10), 'very thick')], u=0.85, grid=True, minor=4)))

# A-SQ18 難：已知總時間及距離求最高速度
L, Tt, ta, td = 1200.0, 80.0, 15.0, 10.0
vm = L / (Tt - ta / 2 - td / 2)
NUM['ASQ18'] = (vm, 17.78)
Q.append(sq(3,
    r'一輛汽車由靜止開始，以勻加速度行駛 15 s，然後以勻速行駛，最後以勻減速度在 10 s 內停下。全程共需 80 s，行駛了 1.2 km。',
    r'A car starts from rest and accelerates uniformly for 15 s, then moves at a uniform speed, and finally decelerates uniformly to rest in 10 s. The whole journey takes 80 s and covers 1.2 km.',
    [P(1, 3, r'繪畫汽車的 $v$–$t$ 圖的形狀，以 $V$ 表示最高速率，並標示有關時刻。', r'Sketch the shape of the $v$–$t$ graph of the car, using $V$ for the maximum speed and marking the relevant times.',
       r'梯形：$t=15$ s 達到 $V$，$t=70$ s 開始減速，$t=80$ s 停下 \quad 1A', r'Trapezium: reaches $V$ at $t=15$ s, starts decelerating at $t=70$ s, stops at $t=80$ s \quad 1A', '1A'),
     P(3, 4, r'求 $V$。', r'Find $V$.',
       r'面積 $=\dfrac{(55+80)}{2}V$ \quad 1M\\$67.5V=1200$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(vm, 3), U), r'Area $=\dfrac{(55+80)}{2}V$ \quad 1M\\$67.5V=1200$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(vm, 3), U), '2M+1A'),
     P(2, 2, r'求汽車在首 15 s 內的加速度。', r'Find the acceleration of the car in the first 15 s.',
       r'$a=\dfrac{%s}{15}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(vm, 3), sf(vm / 15, 3), U2), r'$a=\dfrac{%s}{15}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(vm, 3), sf(vm / 15, 3), U2), '1M+1A')]))

# A-SQ19 難：追及（前車先停下）
vP, dP, aQ = 20.0, 2.0, 1.0
tstop = vP / dP; sstop = 0.5 * vP * tstop
tnaive = vP / (dP / 2 + aQ / 2)
sQn = 0.5 * aQ * tnaive ** 2
tc = math.sqrt(2 * sstop / aQ)
NUM['ASQ19'] = (tc, 14.14); NUM['ASQ19b'] = (tnaive, 13.33)
Q.append(sq(3,
    r'汽車 P 以 20 %s 駛過路口 O 時開始以 2.0 %s 的勻減速度減速，直至停下。同一時刻，汽車 Q 在 O 由靜止開始以 1.0 %s 的勻加速度沿同一方向行駛。' % (U, U2, U2),
    r'Car P passes junction O at 20 %s and at that moment starts to decelerate uniformly at 2.0 %s until it stops. At the same instant, car Q starts from rest at O and accelerates uniformly at 1.0 %s in the same direction.' % (U, U2, U2),
    [P(2, 3, r'求 P 停下的時刻及它與 O 的距離。', r'Find the time at which P stops and its distance from O.',
       r'$t=\dfrac{20}{2.0}=%s$ s \quad 1A\\距離 $=\dfrac12\times10\times20=%s$ m \quad 1A' % (g(tstop), g(sstop)), r'$t=\dfrac{20}{2.0}=%s$ s \quad 1A\\Distance $=\dfrac12\times10\times20=%s$ m \quad 1A' % (g(tstop), g(sstop)), '1A+1A'),
     P(2, 4, r'一名學生寫下 $20t-\dfrac12(2.0)t^2=\dfrac12(1.0)t^2$，得出 $t=13.3$ s 為 Q 追上 P 的時刻。解釋為何這答案不正確。', r'A student writes $20t-\dfrac12(2.0)t^2=\dfrac12(1.0)t^2$ and obtains $t=13.3$ s as the time when Q catches up with P. Explain why this answer is wrong.',
       r'P 在 $t=10$ s 已停下，此後不再後退，上式只適用於 $t\le10$ s \quad 1A\\（$t=13.3$ s 時 Q 只走了 %s m，仍未到達 P 停下的位置 100 m） \quad 1A' % sf(sQn, 3),
       r'P has stopped at $t=10$ s and does not move back afterwards, so the equation is valid only for $t\le10$ s \quad 1A\\(At $t=13.3$ s, Q has moved only %s m, less than the 100 m where P stopped) \quad 1A' % sf(sQn, 3), '1A+1A'),
     P(3, 3, r'求 Q 追上 P 的正確時刻。', r'Find the correct time at which Q catches up with P.',
       r'$\dfrac12(1.0)t^2=100$ \quad 1M\\$t^2=200$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tc, 3), r'$\dfrac12(1.0)t^2=100$ \quad 1M\\$t^2=200$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tc, 3), '2M+1A')]))

# A-SQ20 難：何時回到出發點
p = [(0, 6), (4, -2), (10, -2)]
NUM['ASQ20'] = (disp(p, 0, 8), 0)
D10 = disp(p); Ds10 = dist(p)
NUM['ASQ20b'] = (Ds10, 22)
Q.append(sq(3,
    r'取向右為正。一個物體由 O 點出發沿直線運動，其 $v$–$t$ 圖如下所示。',
    r'Take rightwards as positive. An object starts from point O and moves along a straight line. Its $v$–$t$ graph is shown below.',
    [P(2, 3, r'物體何時在 O 右方最遠？那時它離 O 多遠？', r'When is the object farthest to the right of O? How far is it from O then?',
       r'$t=3$ s（$v=0$ 時） \quad 1A\\$\dfrac12\times3\times6=9$ m \quad 1A', r'At $t=3$ s (when $v=0$) \quad 1A\\$\dfrac12\times3\times6=9$ m \quad 1A', '1A+1A'),
     P(3, 4, r'求物體回到 O 的時刻。', r'Find the time at which the object returns to O.',
       r'3–4 s 位移 $=-\dfrac12\times1\times2=-1$ m，$t=4$ s 時在 O 右方 8 m \quad 1M\\之後以 2 %s 向左運動，需 $\dfrac{8}{2}=4$ s \quad 1M\\$t=8$ s \quad 1A' % U,
       r'3–4 s: displacement $=-\dfrac12\times1\times2=-1$ m, so 8 m right of O at $t=4$ s \quad 1M\\Then moves left at 2 %s, taking $\dfrac{8}{2}=4$ s \quad 1M\\$t=8$ s \quad 1A' % U, '2M+1A'),
     P(2, 3, r'求物體在 10 s 內所移動的路程及在 $t=10$ s 時的位置。', r'Find the distance travelled by the object in 10 s and its position at $t=10$ s.',
       r'路程 $=9+1+2\times6=%s$ m \quad 1A\\位移 $=9-1-12=%s$ m，即在 O 左方 %s m \quad 1A' % (g(Ds10), g(D10), g(-D10)),
       r'Distance $=9+1+2\times6=%s$ m \quad 1A\\Displacement $=9-1-12=%s$ m, i.e. %s m to the left of O \quad 1A' % (g(Ds10), g(D10), g(-D10)), '1A+1A')],
    fig=graph(10, 1, -4, 8, 2, [(p, 'very thick')], u=0.5, grid=True)))
# =====================================================================
# 課題 graphs：SQ（10）
# =====================================================================
T = 'graphs'

# G-SQ1 易：去便利店再回家 s–t
p = [(0, 0), (80, 120), (200, 120), (260, 0)]
Q.append(sq(1,
    r'一名學生由家中出發，沿直路步行往便利店，然後沿原路回家。下圖是他的 $s$–$t$ 圖（取離開家的方向為正）。',
    r'A student walks from home along a straight road to a convenience store and then back home along the same road. The figure shows his $s$–$t$ graph (the direction away from home is positive).',
    [P(1, 2, r'求他在 $t=0$ 至 $t=80$ s 期間的速度。', r'Find his velocity from $t=0$ to $t=80$ s.',
       r'$\dfrac{120}{80}=1.5$ %s \quad 1A' % U, r'$\dfrac{120}{80}=1.5$ %s \quad 1A' % U, '1A'),
     P(2, 2, r'求他在 $t=200$ s 至 $t=260$ s 期間的速度，並說明負號的意義。', r'Find his velocity from $t=200$ s to $t=260$ s and state the meaning of the negative sign.',
       r'$\dfrac{0-120}{60}=-2.0$ %s \quad 1A\\負號表示他向家的方向（負方向）走 \quad 1A' % U, r'$\dfrac{0-120}{60}=-2.0$ %s \quad 1A\\The negative sign means he walks towards home (negative direction) \quad 1A' % U, '1A+1A'),
     P(2, 3, r'求整段行程的平均速率及平均速度。', r'Find his average speed and average velocity for the whole trip.',
       r'平均速率 $=\dfrac{240}{260}=%s$ %s \quad 1A\\平均速度 $=0$（回到家，位移為零） \quad 1A' % (sf(240 / 260, 2), U),
       r'Average speed $=\dfrac{240}{260}=%s$ %s \quad 1A\\Average velocity $=0$ (back home, zero displacement) \quad 1A' % (sf(240 / 260, 2), U), '1A+1A')],
    fig=graph(280, 40, 0, 140, 20, [(p, 'very thick')], ylab=SL, u=0.75, grid=True, minor=2, xt=[40, 80, 120, 160, 200, 240, 280])))

# G-SQ2 易：兩人 s–t 相遇
Q.append(sq(1,
    r'兩名學生 P 和 Q 在同一直路上相向而行。下圖是他們的 $s$–$t$ 圖。',
    r'Two students P and Q walk towards each other along the same straight road. The figure shows their $s$–$t$ graphs.',
    [P(2, 3, r'求 P 和 Q 的速度。', r'Find the velocities of P and Q.',
       r'P：$\dfrac{200}{40}=5.0$ %s \quad 1A\\Q：$\dfrac{0-300}{40}=-7.5$ %s \quad 1A' % (U, U), r'P: $\dfrac{200}{40}=5.0$ %s \quad 1A\\Q: $\dfrac{0-300}{40}=-7.5$ %s \quad 1A' % (U, U), '1A+1A'),
     P(2, 3, r'由線圖讀出兩人相遇的時刻及位置，並用計算加以驗證。', r'Read from the graph the time and position at which they meet, and verify by calculation.',
       r'$t=24$ s，$s=120$ m \quad 1A\\$5t=300-7.5t$，$t=24$ s，$s=5\times24=120$ m \quad 1A', r'$t=24$ s, $s=120$ m \quad 1A\\$5t=300-7.5t$, $t=24$ s, $s=5\times24=120$ m \quad 1A', '1A+1A')],
    fig=graph(40, 8, 0, 300, 60, [([(0, 0), (40, 200)], 'very thick'), ([(0, 300), (40, 0)], 'very thick')], ylab=SL, u=0.9, grid=True, minor=2,
              labels=[(40, 200, 'P', 'right'), (40, 0, 'Q', 'above right')])))

# G-SQ3 易：由 v–t 求位移並描述 s–t
p = [(0, 4), (5, 4), (9, 0)]
Q.append(sq(1,
    r'一輛玩具車沿直線運動，其 $v$–$t$ 圖如下所示。玩具車在 $t=0$ 時位於 $s=0$。',
    r'A toy car moves along a straight line. Its $v$–$t$ graph is shown below. The car is at $s=0$ at $t=0$.',
    [P(2, 3, r'求玩具車在 $t=5$ s 及 $t=9$ s 時的位移。', r'Find the displacement of the car at $t=5$ s and at $t=9$ s.',
       r'$t=5$ s：$4\times5=20$ m \quad 1A\\$t=9$ s：$20+\dfrac12\times4\times4=28$ m \quad 1A', r'$t=5$ s: $4\times5=20$ m \quad 1A\\$t=9$ s: $20+\dfrac12\times4\times4=28$ m \quad 1A', '1A+1A'),
     P(2, 3, r'描述玩具車的 $s$–$t$ 圖在 0–5 s 及 5–9 s 的形狀。', r'Describe the shape of the $s$–$t$ graph of the car from 0 to 5 s and from 5 to 9 s.',
       r'0–5 s：經原點的斜直線（斜率 4） \quad 1A\\5–9 s：斜率逐漸減小的曲線，在 $t=9$ s 時變為水平 \quad 1A', r'0–5 s: a straight line through the origin (slope 4) \quad 1A\\5–9 s: a curve with decreasing slope, becoming horizontal at $t=9$ s \quad 1A', '1A+1A')],
    fig=graph(10, 1, 0, 5, 1, [(p, 'very thick')], u=0.55, grid=True)))

# G-SQ4 中：數據記錄器 s–t 數據（連續位移差）
a4 = 2.4
tt = [0, 0.5, 1.0, 1.5, 2.0]; ss = [0.5 * a4 * t * t for t in tt]
dd = [ss[i + 1] - ss[i] for i in range(4)]
vav = dd[3] / 0.5; vmid = a4 * 1.75
NUM['GSQ4'] = (2 * ss[4] / 2.0 ** 2, a4); NUM['GSQ4b'] = (vav, vmid)
_f2 = lambda x: '%.2f' % x
Q.append(sq(2,
    r'一輛玩具車由靜止開始沿斜道滾下，數據記錄器每隔 0.5 s 記錄它的位移，如下表所示。',
    r'A toy car starts from rest and rolls down a ramp. A data logger records its displacement every 0.5 s, as shown in the table.',
    [P(2, 3, r'計算玩具車在每段 0.5 s 內的位移，並說明這些數據顯示玩具車作甚麼運動。', r'Calculate the displacement of the toy car in each 0.5 s interval, and state what kind of motion these data show.',
       r'每段 0.5 s 的位移為 %s m、%s m、%s m、%s m \quad 1A\\每段比前一段增加相同的 %s m，所以速度均勻增加，玩具車作勻加速運動 \quad 1A' % (tuple(_f2(x) for x in dd) + (_f2(dd[1] - dd[0]),)),
       r'The displacements in successive 0.5 s intervals are %s m, %s m, %s m and %s m \quad 1A\\Each is %s m more than the one before, so the velocity increases uniformly: the toy car moves with uniform acceleration \quad 1A' % (tuple(_f2(x) for x in dd) + (_f2(dd[1] - dd[0]),)), '1A+1A'),
     P(2, 3, r'利用 $t=2.0$ s 的數據及 $s=\dfrac12at^2$，求玩具車的加速度。', r'Using the data at $t=2.0$ s and $s=\dfrac12at^2$, find the acceleration of the toy car.',
       r'$%s=\dfrac12a(2.0)^2$ \quad 1M\\$a=%s$ %s \quad 1A' % (_f2(ss[4]), sf(a4, 2), U2), r'$%s=\dfrac12a(2.0)^2$ \quad 1M\\$a=%s$ %s \quad 1A' % (_f2(ss[4]), sf(a4, 2), U2), '1M+1A'),
     P(2, 3, r'求玩具車在 $t=1.5$ s 至 $t=2.0$ s 期間的平均速度。在勻加速運動中，一段時間內的平均速度等於該段時間中間時刻的瞬時速度。以此驗證上題求得的加速度。', r'Find the average velocity of the toy car from $t=1.5$ s to $t=2.0$ s. In uniformly accelerated motion, the average velocity over a time interval equals the instantaneous velocity at the middle of that interval. Use this to check the acceleration found above.',
       r'平均速度 $=\dfrac{%s}{0.5}=%s$ %s \quad 1A\\$t=1.75$ s 時 $v=at=%s\times1.75=%s$ %s，兩者相同，加速度正確 \quad 1A' % (_f2(dd[3]), sf(vav, 2), U, sf(a4, 2), sf(vmid, 2), U),
       r'Average velocity $=\dfrac{%s}{0.5}=%s$ %s \quad 1A\\At $t=1.75$ s, $v=at=%s\times1.75=%s$ %s, which agrees, so the acceleration is correct \quad 1A' % (_f2(dd[3]), sf(vav, 2), U, sf(a4, 2), sf(vmid, 2), U), '1A+1A')],
    fig=table([(r'$t$ / s', [g(x) if x == 0 else '%.1f' % x for x in tt]), (r'$s$ / m', ['0'] + [_f2(x) for x in ss[1:]])], hw=1.8, cw=1.0)))

# G-SQ5 中：減速汽車 s–t 曲線與切線
f = lambda t: 30 * t - 1.5 * t * t
Q.append(sq(2,
    r'一輛汽車剎車後沿直路減速，下圖是它在剎車後 10 s 內的 $s$–$t$ 圖。虛線是曲線在 $t=4$ s 時的切線，切線經過 (0, 24 m) 及 (8 s, 168 m) 兩點。',
    r'A car slows down along a straight road after braking. The figure shows its $s$–$t$ graph for the 10 s after braking. The dashed line is the tangent to the curve at $t=4$ s; it passes through the points (0, 24 m) and (8 s, 168 m).',
    [P(2, 3, r'利用切線求汽車在 $t=4$ s 時的速度。', r'Using the tangent, find the velocity of the car at $t=4$ s.',
       r'斜率 $=\dfrac{168-24}{8-0}$ \quad 1M\\$=18$ %s \quad 1A' % U, r'Slope $=\dfrac{168-24}{8-0}$ \quad 1M\\$=18$ %s \quad 1A' % U, '1M+1A'),
     P(2, 2, r'汽車在 $t=10$ s 時的速度是多少？試從線圖加以解釋。', r'What is the velocity of the car at $t=10$ s? Explain using the graph.',
       r'零 \quad 1A\\$t=10$ s 時曲線變為水平，切線斜率為零 \quad 1A', r'Zero \quad 1A\\At $t=10$ s the curve becomes horizontal, so the slope of the tangent is zero \quad 1A', '1A+1A'),
     P(1, 2, r'求汽車在這 10 s 內的平均速度。', r'Find the average velocity of the car in these 10 s.',
       r'$\dfrac{150}{10}=15$ %s \quad 1A' % U, r'$\dfrac{150}{10}=15$ %s \quad 1A' % U, '1A')],
    fig=graph(10, 2, 0, 180, 30, [(smooth(f, 0, 10), 'very thick'), ([(0, 24), (8, 168)], 'thick,dashed')], ylab=SL, u=0.8, uy=0.55,
              guides=[(4, 96)])))

# G-SQ6 中：由 a–t 圖畫 v–t
Q.append(sq(2,
    r'一輛玩具車由靜止開始沿直線運動，其 $a$–$t$ 圖如下所示。',
    r'A toy car starts from rest and moves along a straight line. Its $a$–$t$ graph is shown below.',
    [P(2, 2, r'求玩具車在 $t=4$ s 及 $t=12$ s 時的速度。', r'Find the velocity of the car at $t=4$ s and at $t=12$ s.',
       r'$t=4$ s：$2.0\times4=8.0$ %s \quad 1A\\$t=12$ s：$8.0-4.0\times2=0$ \quad 1A' % U, r'$t=4$ s: $2.0\times4=8.0$ %s \quad 1A\\$t=12$ s: $8.0-4.0\times2=0$ \quad 1A' % U, '1A+1A'),
     P(2, 3, r'繪畫玩具車由 $t=0$ 至 $t=12$ s 的 $v$–$t$ 圖，並標示有關數值。', r'Sketch the $v$–$t$ graph of the car from $t=0$ to $t=12$ s, marking the relevant values.',
       r'0–4 s 直線升至 8.0 %s；4–10 s 水平 \quad 1A\\10–12 s 直線降至 0 \quad 1A' % U, r'Straight line rising to 8.0 %s in 0–4 s; horizontal in 4–10 s \quad 1A\\Straight line falling to 0 in 10–12 s \quad 1A' % U, '1A+1A'),
     P(2, 3, r'求玩具車在 12 s 內的位移。', r'Find the displacement of the car in 12 s.',
       r'$\dfrac12\times4\times8+6\times8+\dfrac12\times2\times8$ \quad 1M\\$=72$ m \quad 1A', r'$\dfrac12\times4\times8+6\times8+\dfrac12\times2\times8$ \quad 1M\\$=72$ m \quad 1A', '1M+1A')],
    fig=graph(12, 2, -5, 3, 1, [([(0, 2), (4, 2)], 'very thick'), ([(4, 0), (10, 0)], 'very thick'), ([(10, -4), (12, -4)], 'very thick')], ylab=AL,
              u=0.6, uy=0.45, guides=[], extra='')))
NUM['GSQ6'] = (0.5 * 4 * 8 + 6 * 8 + 0.5 * 2 * 8, 72)

# G-SQ7 中：v–t 轉 a–t，最大位移
p = [(0, 4), (6, -2)]
Q.append(sq(2,
    r'取向右（沿斜道向上）為正。一架手推車被推上一條斜道後放手，其 $v$–$t$ 圖如下所示。',
    r'Take rightwards (up the runway) as positive. A trolley is pushed up a runway and released. Its $v$–$t$ graph is shown below.',
    [P(2, 3, r'繪畫手推車在 $t=0$ 至 $t=6$ s 的 $a$–$t$ 圖。', r'Sketch the $a$–$t$ graph of the trolley from $t=0$ to $t=6$ s.',
       r'$a=\dfrac{-2-4}{6}=-1.0$ %s \quad 1A\\$a=-1.0$ 的水平線，由 0 至 6 s \quad 1A' % U2, r'$a=\dfrac{-2-4}{6}=-1.0$ %s \quad 1A\\Horizontal line at $a=-1.0$ from 0 to 6 s \quad 1A' % U2, '1A+1A'),
     P(2, 3, r'手推車何時離出發點最遠（在出發點右方）？求該距離。', r'When is the trolley farthest from its starting point (to the right)? Find this distance.',
       r'$t=4$ s（$v=0$） \quad 1A\\$\dfrac12\times4\times4=8$ m \quad 1A', r'At $t=4$ s ($v=0$) \quad 1A\\$\dfrac12\times4\times4=8$ m \quad 1A', '1A+1A'),
     P(1, 2, r'求手推車在 $t=6$ s 時的位移。', r'Find the displacement of the trolley at $t=6$ s.',
       r'$8-\dfrac12\times2\times2=6$ m \quad 1A', r'$8-\dfrac12\times2\times2=6$ m \quad 1A', '1A')],
    fig=graph(6, 1, -3, 5, 1, [(p, 'very thick')], u=0.6, grid=True)))
NUM['GSQ7'] = (disp(p), 6)

# G-SQ8 中：s–t 曲線後直線
f = lambda t: 1.5 * t * t
Q.append(sq(2,
    r'一輛電單車由靜止出發，其 $s$–$t$ 圖如下所示：0 至 4 s 是一條曲線，4 s 後是一條直線。',
    r'A motorcycle starts from rest. Its $s$–$t$ graph is shown: a curve from 0 to 4 s and a straight line after 4 s.',
    [P(1, 2, r'電單車在哪一段時間內加速？', r'During which time interval does the motorcycle accelerate?',
       r'0 至 4 s \quad 1A', r'0 to 4 s \quad 1A', '1A'),
     P(2, 3, r'求電單車在 $t=4$ s 至 $t=10$ s 期間的速度。', r'Find the velocity of the motorcycle from $t=4$ s to $t=10$ s.',
       r'$\dfrac{96-24}{10-4}$ \quad 1M\\$=12$ %s \quad 1A' % U, r'$\dfrac{96-24}{10-4}$ \quad 1M\\$=12$ %s \quad 1A' % U, '1M+1A'),
     P(2, 3, r'假設首 4 s 是勻加速運動，求該段的加速度。', r'Assuming uniform acceleration in the first 4 s, find the acceleration in that interval.',
       r'$t=4$ s 時 $v=12$ %s（曲線與直線平滑相接） \quad 1M\\$a=\dfrac{12-0}{4}=3.0$ %s \quad 1A' % (U, U2), r'At $t=4$ s, $v=12$ %s (the curve joins the line smoothly) \quad 1M\\$a=\dfrac{12-0}{4}=3.0$ %s \quad 1A' % (U, U2), '1M+1A')],
    fig=graph(10, 2, 0, 100, 20, [(smooth(f, 0, 4), 'very thick'), ([(4, 24), (10, 96)], 'very thick')], ylab=SL, u=0.6, uy=0.6, grid=False,
              guides=[(4, 24), (10, 96)], yt=[24, 40, 60, 80, 96])))

# G-SQ9 難：s–t 有負值，轉 v–t
p = [(0, 0), (3, -9), (5, -9), (9, 9)]
Q.append(sq(3,
    r'取向右為正。一隻機械老鼠沿直線運動，其 $s$–$t$ 圖如下所示。',
    r'Take rightwards as positive. A toy mouse moves along a straight line. Its $s$–$t$ graph is shown below.',
    [P(2, 3, r'求機械老鼠在三段時間內的速度。', r'Find the velocity of the toy mouse in each of the three intervals.',
       r'0–3 s：$-3.0$ %s；3–5 s：0 \quad 1A\\5–9 s：$\dfrac{9-(-9)}{4}=4.5$ %s \quad 1A' % (U, U), r'0–3 s: $-3.0$ %s; 3–5 s: 0 \quad 1A\\5–9 s: $\dfrac{9-(-9)}{4}=4.5$ %s \quad 1A' % (U, U), '1A+1A'),
     P(2, 3, r'繪畫機械老鼠的 $v$–$t$ 圖，並標示有關數值。', r'Sketch the $v$–$t$ graph of the toy mouse, marking the relevant values.',
       r'0–3 s 在 $-3.0$ 的水平線；3–5 s 在 0 \quad 1A\\5–9 s 在 $+4.5$ 的水平線 \quad 1A', r'Horizontal line at $-3.0$ in 0–3 s; zero in 3–5 s \quad 1A\\Horizontal line at $+4.5$ in 5–9 s \quad 1A', '1A+1A'),
     P(2, 3, r'求機械老鼠在 9 s 內的平均速度及平均速率。', r'Find the average velocity and the average speed of the toy mouse in 9 s.',
       r'平均速度 $=\dfrac{9}{9}=1.0$ %s \quad 1A\\平均速率 $=\dfrac{9+18}{9}=3.0$ %s \quad 1A' % (U, U), r'Average velocity $=\dfrac{9}{9}=1.0$ %s \quad 1A\\Average speed $=\dfrac{9+18}{9}=3.0$ %s \quad 1A' % (U, U), '1A+1A')],
    fig=graph(9, 1, -12, 12, 3, [(p, 'very thick')], ylab=SL, u=0.5, grid=True, minor=3)))

# G-SQ10 難：由 v–t 推斷 s–t 及評論說法
p = [(0, 0), (3, 6), (7, 6), (9, 0)]
s3, s7, s9 = disp(p, 0, 3), disp(p, 0, 7), disp(p, 0, 9)
NUM['GSQ10'] = (s9, 39)
Q.append(sq(3,
    r'一輛電動玩具車由靜止出發沿直線運動，其 $v$–$t$ 圖如下所示。',
    r'An electric toy car starts from rest and moves along a straight line. Its $v$–$t$ graph is shown below.',
    [P(3, 3, r'求玩具車在 $t=3$ s、$t=7$ s 及 $t=9$ s 時的位移。', r'Find the displacement of the car at $t=3$ s, $t=7$ s and $t=9$ s.',
       r'$%s$ m \quad 1A\\$%s$ m \quad 1A\\$%s$ m \quad 1A' % (g(s3), g(s7), g(s9)), r'$%s$ m \quad 1A\\$%s$ m \quad 1A\\$%s$ m \quad 1A' % (g(s3), g(s7), g(s9)), '1A+1A+1A'),
     P(2, 3, r'描述玩具車的 $s$–$t$ 圖在三段時間內的形狀。', r'Describe the shape of the $s$–$t$ graph of the car in the three intervals.',
       r'0–3 s 斜率漸增的曲線；3–7 s 斜直線 \quad 1A\\7–9 s 斜率漸減的曲線，$t=9$ s 時水平 \quad 1A', r'0–3 s: curve of increasing slope; 3–7 s: straight sloping line \quad 1A\\7–9 s: curve of decreasing slope, horizontal at $t=9$ s \quad 1A', '1A+1A'),
     P(2, 3, r'一名學生說：「$s$–$t$ 圖在 $t=9$ s 時斜率為零，所以玩具車回到出發點。」評論這說法。', r'A student says, "The slope of the $s$–$t$ graph is zero at $t=9$ s, so the car is back at its starting point." Comment on this statement.',
       r'說法錯誤。斜率為零只表示速度為零（玩具車停下） \quad 1A\\玩具車的位移是 %s m，並非零，它停在出發點前方 %s m \quad 1A' % (g(s9), g(s9)),
       r'Wrong. Zero slope only means zero velocity (the car stops) \quad 1A\\Its displacement is %s m, not zero; it stops %s m ahead of the start \quad 1A' % (g(s9), g(s9)), '1A+1A')],
    fig=graph(9, 1, 0, 8, 2, [(p, 'very thick')], u=0.55, grid=True)))
# =====================================================================
# 課題 area：S（13）
# =====================================================================
T = 'area'

D = (24 + 8) / 2 * 10
NUM['AS1'] = (D, 160)
Q.append(s(1, 2, 3,
    r'一列火車沿直路軌以勻減速度行駛，速度在 10 s 內由 24 %s 減至 8.0 %s。利用 $v$–$t$ 圖下的面積，求火車在這 10 s 內移動的距離。' % (U, U),
    r'A train moves along a straight track with uniform deceleration. Its velocity decreases from 24 %s to 8.0 %s in 10 s. Using the area under the $v$–$t$ graph, find the distance travelled by the train in these 10 s.' % (U, U),
    r'距離 $=\dfrac{(24+8.0)\times10}{2}$ \quad 1M\\$=%s$ m \quad 1A' % g(D), r'Distance $=\dfrac{(24+8.0)\times10}{2}$ \quad 1M\\$=%s$ m \quad 1A' % g(D)))

Q.append(s(1, 2, 2,
    r'一部電單車剎車，其 $v$–$t$ 圖如下所示。求電單車的加速度。',
    r'A motorcycle brakes. Its $v$–$t$ graph is shown below. Find the acceleration of the motorcycle.',
    r'$a=\dfrac{0-14}{7}$ \quad 1M\\$=-2.0$ %s \quad 1A' % U2, r'$a=\dfrac{0-14}{7}$ \quad 1M\\$=-2.0$ %s \quad 1A' % U2,
    fig=graph(8, 1, 0, 16, 2, [([(0, 14), (7, 0)], 'very thick')], u=0.55, grid=True)))

p = [(0, 0), (3, 6), (9, 6), (12, 0)]
D = disp(p)
Q.append(s(1, 2, 3,
    r'一架手推車沿直線運動，其 $v$–$t$ 圖如下所示。求手推車在 12 s 內的位移。',
    r'A trolley moves along a straight line. Its $v$–$t$ graph is shown below. Find the displacement of the trolley in 12 s.',
    r'位移 $=\dfrac{(6+12)\times6}{2}$ \quad 1M\\$=%s$ m \quad 1A' % g(D), r'Displacement $=\dfrac{(6+12)\times6}{2}$ \quad 1M\\$=%s$ m \quad 1A' % g(D),
    fig=graph(12, 1, 0, 8, 1, [(p, 'very thick')], u=0.45, grid=True)))

Q.append(s(1, 2, 2,
    r'取向東為正。一個物體以 $-5.0$ %s 的勻速度運動 6.0 s。求物體在這段時間內的位移，並說明其方向。' % U,
    r'Take east as positive. An object moves with a uniform velocity of $-5.0$ %s for 6.0 s. Find its displacement during this time and state the direction.' % U,
    r'位移 $=(-5.0)\times6.0=-30$ m \quad 1M\\即向西 30 m \quad 1A', r'Displacement $=(-5.0)\times6.0=-30$ m \quad 1M\\i.e. 30 m towards the west \quad 1A'))

# 中
tt = 15 / 0.5; D = 0.5 * tt * 15
Q.append(s(2, 3, 3,
    r'一列火車由靜止開始以 0.50 %s 的勻加速度行駛，直至速率達到 15 %s。利用 $v$–$t$ 圖，求所需時間及火車在這段時間內移動的距離。' % (U2, U),
    r'A train starts from rest and accelerates uniformly at 0.50 %s until its speed reaches 15 %s. Using a $v$–$t$ graph, find the time taken and the distance travelled by the train during this time.' % (U2, U),
    r'$t=\dfrac{15}{0.50}=%s$ s \quad 1A\\距離 $=\dfrac12\times%s\times15$ \quad 1M\\$=%s$ m \quad 1A' % (g(tt), g(tt), g(D)),
    r'$t=\dfrac{15}{0.50}=%s$ s \quad 1A\\Distance $=\dfrac12\times%s\times15$ \quad 1M\\$=%s$ m \quad 1A' % (g(tt), g(tt), g(D))))

p = [(0, 9), (6, -9)]
Q.append(s(2, 3, 3,
    r'取向右為正。一個物體的 $v$–$t$ 圖是一條由 $(0,\ 9\text{ m s}^{-1})$ 至 $(6\text{ s},\ -9\text{ m s}^{-1})$ 的直線。求物體在這 6 s 內的位移及所移動的路程。',
    r'Take rightwards as positive. The $v$–$t$ graph of an object is a straight line from $(0,\ 9\text{ m s}^{-1})$ to $(6\text{ s},\ -9\text{ m s}^{-1})$. Find the displacement of the object and the distance it travels in these 6 s.',
    r'$t=3$ s 時 $v=0$，兩個三角形面積各為 $\dfrac12\times3\times9=13.5$ m \quad 1M\\位移 $=13.5-13.5=0$ \quad 1A\\路程 $=%s$ m \quad 1A' % g(dist(p)),
    r'$v=0$ at $t=3$ s; each triangle has area $\dfrac12\times3\times9=13.5$ m \quad 1M\\Displacement $=13.5-13.5=0$ \quad 1A\\Distance $=%s$ m \quad 1A' % g(dist(p))))
NUM['SA6'] = (dist(p), 27)

vf = 27 / 3.6; tf = 1800 / vf
NUM['AS7'] = (tf / 60, 4.0)
Q.append(s(2, 2, 3,
    r'一艘渡輪以 27 km h$^{-1}$ 的勻速航行了 1.8 km。利用 $v$–$t$ 圖下的面積，求渡輪所需的時間，答案以 min 表示。',
    r'A ferry travels 1.8 km at a uniform speed of 27 km h$^{-1}$. Using the area under the $v$–$t$ graph, find the time taken by the ferry in min.',
    r'$27$ km h$^{-1}=%s$ %s；面積 $=%s\times t=1800$ \quad 1M\\$t=%s$ s $=%s$ min \quad 1A' % (sf(vf, 2), U, sf(vf, 2), g(tf), sf(tf / 60, 2)),
    r'$27$ km h$^{-1}=%s$ %s; area $=%s\times t=1800$ \quad 1M\\$t=%s$ s $=%s$ min \quad 1A' % (sf(vf, 2), U, sf(vf, 2), g(tf), sf(tf / 60, 2))))

tt = 2 * 96 / 24
Q.append(s(2, 2, 3,
    r'一輛汽車以 24 %s 行駛，然後以勻減速度停下，剎車距離為 96 m。利用 $v$–$t$ 圖求剎車所需的時間。' % U,
    r'A car travelling at 24 %s decelerates uniformly to rest with a braking distance of 96 m. Using a $v$–$t$ graph, find the braking time.' % U,
    r'$\dfrac12\times24\times t=96$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tt, 2), r'$\dfrac12\times24\times t=96$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tt, 2)))

p = [(0, 2), (8, 10)]
D = disp(p, 2, 6)
NUM['SA9'] = (D, 24)
Q.append(s(2, 2, 3,
    r'一個物體的 $v$–$t$ 圖如下所示。求物體在 $t=2$ s 至 $t=6$ s 期間的位移。',
    r'The $v$–$t$ graph of an object is shown below. Find the displacement of the object from $t=2$ s to $t=6$ s.',
    r'$t=2$ s 時 $v=4$ %s，$t=6$ s 時 $v=8$ %s；面積 $=\dfrac{(4+8)\times4}{2}$ \quad 1M\\$=%s$ m \quad 1A' % (U, U, g(D)),
    r'$v=4$ %s at $t=2$ s and $v=8$ %s at $t=6$ s; area $=\dfrac{(4+8)\times4}{2}$ \quad 1M\\$=%s$ m \quad 1A' % (U, U, g(D)),
    fig=graph(8, 1, 0, 12, 2, [(p, 'very thick')], u=0.55, grid=True)))

p = [(0, 0), (4, 8), (10, 8)]
D = disp(p)
Q.append(s(2, 2, 3,
    r'一名滑板手沿直路由靜止出發，其 $v$–$t$ 圖如下所示。求滑板手在這 10 s 內的平均速度。',
    r'A skateboarder starts from rest along a straight road. The $v$–$t$ graph is shown below. Find the average velocity of the skateboarder in these 10 s.',
    r'位移 $=\dfrac12\times4\times8+6\times8=%s$ m \quad 1M\\平均速度 $=\dfrac{%s}{10}=%s$ %s \quad 1A' % (g(D), g(D), sf(D / 10, 2), U),
    r'Displacement $=\dfrac12\times4\times8+6\times8=%s$ m \quad 1M\\Average velocity $=\dfrac{%s}{10}=%s$ %s \quad 1A' % (g(D), g(D), sf(D / 10, 2), U),
    fig=graph(10, 2, 0, 10, 2, [(p, 'very thick')], u=0.6, grid=True)))

# 難
vv = 2 * 48 / 6 - 4; aa = (vv - 4) / 6
NUM['SA11'] = (vv, 12)
Q.append(s(3, 3, 4,
    r'一輛單車以 4.0 %s 的速度開始以勻加速度行駛，6.0 s 內移動了 48 m。利用 $v$–$t$ 圖，求單車的加速度。' % U,
    r'A bicycle moving at 4.0 %s starts to accelerate uniformly and travels 48 m in 6.0 s. Using a $v$–$t$ graph, find the acceleration of the bicycle.' % U,
    r'$\dfrac{(4.0+v)\times6.0}{2}=48$ \quad 1M\\$v=%s$ %s \quad 1A\\$a=\dfrac{12-4.0}{6.0}=%s$ %s \quad 1A' % (g(vv), U, sf(aa, 3), U2),
    r'$\dfrac{(4.0+v)\times6.0}{2}=48$ \quad 1M\\$v=%s$ %s \quad 1A\\$a=\dfrac{12-4.0}{6.0}=%s$ %s \quad 1A' % (g(vv), U, sf(aa, 3), U2)))

p = [(0, -4), (2, 0), (6, 8)]
D = disp(p); Ds = dist(p)
NUM['SA12'] = (D, 12); NUM['SA12b'] = (Ds, 20)
Q.append(s(3, 3, 4,
    r'取向右為正。一個物體由 O 點出發，其 $v$–$t$ 圖如下所示。求物體在 $t=6$ s 時與 O 的距離，以及在這 6 s 內移動的路程。',
    r'Take rightwards as positive. An object starts from point O. Its $v$–$t$ graph is shown below. Find its distance from O at $t=6$ s and the distance it travels in these 6 s.',
    r'0–2 s：$-\dfrac12\times2\times4=-4$ m；2–6 s：$\dfrac12\times4\times8=16$ m \quad 1M\\與 O 的距離 $=16-4=%s$ m（在 O 右方） \quad 1A\\路程 $=16+4=%s$ m \quad 1A' % (g(D), g(Ds)),
    r'0–2 s: $-\dfrac12\times2\times4=-4$ m; 2–6 s: $\dfrac12\times4\times8=16$ m \quad 1M\\Distance from O $=16-4=%s$ m (to the right of O) \quad 1A\\Distance travelled $=16+4=%s$ m \quad 1A' % (g(D), g(Ds)),
    fig=graph(6, 1, -4, 8, 2, [(p, 'very thick')], u=0.6, grid=True)))

Q.append(s(3, 3, 4,
    r'汽車 A 以 15 %s 的勻速駛過一個路口；同一時刻，汽車 B 在同一路口由靜止開始以 3.0 %s 的勻加速度沿同一方向行駛。求 B 的速率達到 15 %s 時兩車的距離，以及 B 追上 A 的時刻。' % (U, U2, U),
    r'Car A passes a junction at a uniform velocity of 15 %s. At the same instant, car B starts from rest at the junction and accelerates uniformly at 3.0 %s in the same direction. Find the separation of the cars when B reaches 15 %s, and the time at which B catches up with A.' % (U, U2, U),
    r'$t=\dfrac{15}{3.0}=5.0$ s；距離 $=15\times5-\dfrac12\times5\times15=37.5$ m \quad 1M+1A\\$15t=\dfrac12(3.0)t^2$，$t=10$ s \quad 1A',
    r'$t=\dfrac{15}{3.0}=5.0$ s; separation $=15\times5-\dfrac12\times5\times15=37.5$ m \quad 1M+1A\\$15t=\dfrac12(3.0)t^2$, $t=10$ s \quad 1A'))

# =====================================================================
# 課題 graphs：S（7）
# =====================================================================
T = 'graphs'

Q.append(s(1, 2, 2,
    r'一輛單車的 $s$–$t$ 圖如下所示。求單車的速度。',
    r'The $s$–$t$ graph of a bicycle is shown below. Find the velocity of the bicycle.',
    r'$v=\dfrac{45-5}{8-0}$ \quad 1M\\$=5.0$ %s \quad 1A' % U, r'$v=\dfrac{45-5}{8-0}$ \quad 1M\\$=5.0$ %s \quad 1A' % U,
    fig=graph(8, 1, 0, 50, 10, [([(0, 5), (8, 45)], 'very thick')], ylab=SL, u=0.55, grid=True, minor=2)))

Q.append(s(1, 2, 2,
    r'一個物體在 $t=0$ 時位於參考點東面 60 m，沿直線向參考點移動，在 $t=12$ s 時到達參考點，其 $s$–$t$ 圖是一條直線。取向東為正，求物體的速度。',
    r'At $t=0$ an object is 60 m east of a reference point. It moves along a straight line towards the reference point and reaches it at $t=12$ s. Its $s$–$t$ graph is a straight line. Taking east as positive, find the velocity of the object.',
    r'$v=\dfrac{0-60}{12}$ \quad 1M\\$=-5.0$ %s（即向西 5.0 %s） \quad 1A' % (U, U), r'$v=\dfrac{0-60}{12}$ \quad 1M\\$=-5.0$ %s (i.e. 5.0 %s west) \quad 1A' % (U, U)))

vf = 12 - 2.5 * 4
Q.append(s(2, 2, 2,
    r'一輛汽車在 $t=0$ 時的速度為 12 %s。其 $a$–$t$ 圖顯示 $t=0$ 至 $t=4.0$ s 期間加速度一直是 $-2.5$ %s。求汽車在 $t=4.0$ s 時的速度。' % (U, U2),
    r'A car has a velocity of 12 %s at $t=0$. Its $a$–$t$ graph shows that the acceleration is $-2.5$ %s throughout from $t=0$ to $t=4.0$ s. Find the velocity of the car at $t=4.0$ s.' % (U, U2),
    r'$a$–$t$ 圖面積 $=-2.5\times4.0=-10$ %s \quad 1M\\$v=12-10=%s$ %s \quad 1A' % (U, sf(vf, 2), U), r'Area under the $a$–$t$ graph $=-2.5\times4.0=-10$ %s \quad 1M\\$v=12-10=%s$ %s \quad 1A' % (U, sf(vf, 2), U)))

f = lambda t: t * t
Q.append(s(2, 2, 3,
    r'一個物體的 $s$–$t$ 圖如下所示，虛線是曲線在 $t=4$ s 時的切線。求物體在 $t=4$ s 時的速度。',
    r'The $s$–$t$ graph of an object is shown below. The dashed line is the tangent to the curve at $t=4$ s. Find the velocity of the object at $t=4$ s.',
    r'$v$ = 切線斜率 $=\dfrac{32-0}{6-2}$ \quad 1M\\$=8.0$ %s \quad 1A' % U, r'$v$ = slope of tangent $=\dfrac{32-0}{6-2}$ \quad 1M\\$=8.0$ %s \quad 1A' % U,
    fig=graph(6, 1, 0, 40, 8, [(smooth(f, 0, 6), 'very thick'), ([(2, 0), (6, 32)], 'thick,dashed')], ylab=SL, u=0.7, grid=True, minor=2, guides=[(4, 16)])))

Q.append(s(2, 2, 2,
    r'一輛汽車沿直路行駛，在 $t=3.0$ s 時它與起點的位移為 27 m，在 $t=7.0$ s 時為 75 m。求汽車在這段時間內的平均速度。',
    r'A car moves along a straight road. Its displacement from the starting point is 27 m at $t=3.0$ s and 75 m at $t=7.0$ s. Find the average velocity of the car during this interval.',
    r'$\dfrac{75-27}{7.0-3.0}$ \quad 1M\\$=12$ %s \quad 1A' % U, r'$\dfrac{75-27}{7.0-3.0}$ \quad 1M\\$=12$ %s \quad 1A' % U))

Q.append(s(2, 3, 3,
    r'一隻小貓的 $s$–$t$ 圖如下所示。求小貓在這 15 s 內的平均速度及平均速率。',
    r'The $s$–$t$ graph of a kitten is shown below. Find the average velocity and the average speed of the kitten in these 15 s.',
    r'位移 $=15$ m，路程 $=40+25=65$ m \quad 1M\\平均速度 $=\dfrac{15}{15}=1.0$ %s \quad 1A\\平均速率 $=\dfrac{65}{15}=%s$ %s \quad 1A' % (U, sf(65 / 15, 3), U),
    r'Displacement $=15$ m, distance $=40+25=65$ m \quad 1M\\Average velocity $=\dfrac{15}{15}=1.0$ %s \quad 1A\\Average speed $=\dfrac{65}{15}=%s$ %s \quad 1A' % (U, sf(65 / 15, 3), U),
    fig=graph(15, 5, 0, 45, 5, [([(0, 0), (10, 40), (15, 15)], 'very thick')], ylab=SL, u=1.4, uy=0.35,
              yt=[15, 40], guides=[(10, 40), (15, 15)])))

vv = 6.0; aa = vv / 4.0; s4 = 0.5 * aa * 4.0 ** 2
NUM['GS7'] = (s4, 12)
Q.append(s(3, 3, 3,
    r'一名單車手由靜止開始以勻加速度沿直路行駛。他的 $s$–$t$ 圖在 $t=4.0$ s 處所畫切線的斜率是 6.0 %s。求單車手的加速度及他在首 4.0 s 內的位移。' % U,
    r'A cyclist starts from rest and moves along a straight road with uniform acceleration. The tangent drawn to his $s$–$t$ graph at $t=4.0$ s has a slope of 6.0 %s. Find the acceleration of the cyclist and his displacement in the first 4.0 s.' % U,
    r'切線斜率 = 瞬時速度：$t=4.0$ s 時 $v=6.0$ %s；$a=\dfrac{6.0-0}{4.0}$ \quad 1M\\$a=%s$ %s \quad 1A\\$s=\dfrac12(%s)(4.0)^2=%s$ m \quad 1A' % (U, sf(aa, 2), U2, sf(aa, 2), sf(s4, 2)),
    r'Slope of tangent = instantaneous velocity: $v=6.0$ %s at $t=4.0$ s; $a=\dfrac{6.0-0}{4.0}$ \quad 1M\\$a=%s$ %s \quad 1A\\$s=\dfrac12(%s)(4.0)^2=%s$ m \quad 1A' % (U, sf(aa, 2), U2, sf(aa, 2), sf(s4, 2))))

# @@ENDBODY

# 換行：文字欄位內的 \\ 改為 \par（避免 <br>）
def _fixbr(o):
    if isinstance(o, dict):
        return {k: (v if k.startswith('fig') else _fixbr(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [_fixbr(v) for v in o]
    if isinstance(o, str):
        return o.replace('\\\\', '\\par ')
    return o


Q[:] = [_fixbr(q) for q in Q]
CHECK[:] = [(_fixbr(o), _fixbr(c), l) for o, c, l in CHECK]


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        txt = repr(q)
        assert '@' not in txt, i
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, (i, q[k])
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, i
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, i
    for k, (v, ref) in NUM.items():
        assert abs(v - ref) <= 1e-3 * abs(ref) + 1e-9, (k, v, ref)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('area', 'MC'): 33, ('area', 'SQ'): 20, ('area', 'S'): 13,
                           ('graphs', 'MC'): 17, ('graphs', 'SQ'): 10, ('graphs', 'S'): 7}), cnt
    assert len(Q) == 100
    dd = Counter(q['diff'] for q in Q)
    assert 27 <= dd[1] <= 33 and 46 <= dd[2] <= 54 and 17 <= dd[3] <= 23, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 4, ans
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or q.get('zh_after')))
    return dict(diff=dict(sorted(dd.items())), ans=dict(sorted(ans.items())), figs=nf, sq_fig=sqf, n=len(Q))


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
