# B2 新題（批次 B2-b3）：運動線圖；v–t 圖面積與斜率
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'graphs': {'zh': '運動線圖', 'en': 'Motion graphs'},
          'area': {'zh': 'v–t 圖面積與斜率', 'en': 'Area and slope of v–t graphs'}}
T = 'graphs'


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
    """簡單數字（去尾 0）。"""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def num(v, n=2):
    return ('$-%s$' % sf(-v, n)) if v < 0 else sf(v, n)


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
VL = r'$v$ / m s$^{-1}$'
SL = r'$s$ / m'
AL = r'$a$ / m s$^{-2}$'
TL = r'$t$ / s'


def tr(L, x):
    return (x[0] if L == 'zh' else x[1]) if isinstance(x, tuple) else x


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
SQ = 0.5   # 每格邊長（cm），方格必為正方形


def fpts(f, a, b, n=40):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


def graph_in(L, xmax, ymin, ymax, xs, ys, lines=(), xlab=TL, ylab=VL, xl=1, yl=1, marks=(), extra=None, sc=SQ,
             grid=True, xlabs=True):
    """方格線圖（內容，不含 tikzpicture）。xs、ys：每格代表的數值；xl、yl：每幾格標一個數字。
    lines：[(pts, 樣式)]；marks：[(x, y, 文字, 方位)]；extra(X, Y) 回傳額外 TikZ。"""
    X = lambda v: v / xs * sc
    Y = lambda v: v / ys * sc
    nx, nt, nb = int(round(xmax / xs)), int(round(ymax / ys)), int(round(-ymin / ys))
    W, Yt, Yb = nx * sc, nt * sc, -nb * sc
    b = ''
    if grid:
        b += r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (Yb, sc, W, Yt)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (W + 0.5, tr(L, xlab))
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (Yb, Yt + 0.5, tr(L, ylab))
    for j in range(-nb, nt + 1):
        if j != 0 and j % yl == 0:
            b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {$%s$};' % (j * sc, g(j * ys))
    yy = Yb
    if xlabs:
        for i in range(1, nx + 1):
            if i % xl == 0:
                b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {$%s$};' % (i * sc, yy, g(i * xs))
    b += r'\node[below left,inner sep=1.5pt,font=\footnotesize] at (0,0) {0};' if nb == 0 else r'\node[left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    for ln in lines:
        pts, sty = ln if isinstance(ln, tuple) else (ln, 'very thick')
        b += r'\draw[%s] %s;' % (sty, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y, t, anc in marks:
        b += r'\fill (%.3f,%.3f) circle (1.8pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (X(x), Y(y), anc, X(x), Y(y), tr(L, t))
    if extra:
        b += extra(X, Y)
    return b


def graph(L, *a, **k):
    return PIC + graph_in(L, *a, **k) + END


def gfig(*a, **k):
    return {'fig_zh': graph('zh', *a, **k), 'fig_en': graph('en', *a, **k)}


def blank(L, xmax, ymin, ymax, xs, ys, xlab=TL, ylab=VL, xl=1, yl=1):
    """空白方格（學生作圖用）。"""
    return graph(L, xmax, ymin, ymax, xs, ys, xlab=xlab, ylab=ylab, xl=xl, yl=yl)


PW, PH, PG = 2.3, 1.5, 3.4   # 選項小圖：闊、高、間距


def panels_in(L, pans):
    """四幅小線圖 A–D（內容）。每幅 {'y': 縱軸, 'x': 橫軸, 'neg': 有負半軸, 'lines': [pts 或 (pts, 樣式)]}，
    pts 為正規化座標：x 0–1、y 0–1（neg 時 −1–1）。"""
    b = ''
    neg = any(p.get('neg') for p in pans)
    h = 0.95 if neg else PH
    for k, p in enumerate(pans):
        x0 = k * PG
        yb = -h if p.get('neg') else 0
        b += r'\draw[thick,-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,0) node[right,inner sep=1.5pt,font=\footnotesize] {%s};' % (x0, x0 + PW + 0.25, tr(L, p.get('x', '$t$')))
        b += r'\draw[thick,-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[above,inner sep=1.5pt,font=\footnotesize] {%s};' % (x0, yb, x0, h + 0.25, tr(L, p['y']))
        b += r'\node[left,inner sep=1.5pt,font=\footnotesize] at (%.2f,0) {0};' % x0
        for ln in p['lines']:
            pts, sty = ln if isinstance(ln, tuple) else (ln, 'very thick')
            b += r'\draw[%s] %s;' % (sty, ' -- '.join('(%.3f,%.3f)' % (x0 + PW * x, h * y) for x, y in pts))
        b += r'\node[font=\bfseries] at (%.2f,%.2f) {%s};' % (x0 + PW / 2, -h - 0.45 if neg else -0.5, 'ABCD'[k])
    return b


def panels(L, pans):
    return PIC + panels_in(L, pans) + END


def pfig(pans):
    return {'fig_zh': panels('zh', pans), 'fig_en': panels('en', pans)}


def combo(L, gargs, gkw, pans):
    """上面一幅題圖（方格線圖），下面四幅選項小圖。"""
    xmax, ymin, ymax, xs, ys = gargs[:5]
    sc = gkw.get('sc', SQ)
    W = xmax / xs * sc
    Yb = ymin / ys * sc
    neg = any(p.get('neg') for p in pans)
    top = (0.95 if neg else PH) + 0.6
    shx = (3 * PG + PW - W) / 2
    shy = top + 1.3 - Yb
    return (PIC + r'\begin{scope}[shift={(%.3f,%.3f)}]' % (shx, shy) + graph_in(L, *gargs, **gkw) + r'\end{scope}'
            + panels_in(L, pans) + END)


def cfig(gargs, gkw, pans):
    return {'fig_zh': combo('zh', gargs, gkw, pans), 'fig_en': combo('en', gargs, gkw, pans)}


def nf(f, n=30):
    """正規化曲線取樣：f 定義於 [0,1]。"""
    return [(i / n, f(i / n)) for i in range(n + 1)]


def table(rows, cw=1.2, hw=1.9, rh=0.62):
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


def tfig(rows):
    return {'fig_zh': table(rows), 'fig_en': table(rows)}


# ---------------- 題目 helper ----------------
CHECK = []
Q = []
ABCD = ['A', 'B', 'C', 'D']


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
    Q.append(d)
    return d


def mcg(diff, zh, en, letter, why_zh, why_en, **kw):
    """選圖題：選項 A–D 對應圖中四幅小圖。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'opts': list(ABCD),
         'optfig': True, 'why_zh': why_zh, 'why_en': why_en}
    d.update(kw)
    Q.append(d)
    return d


def mcn(diff, zh, en, vals, unit, letter, why_zh, why_en, n=2, **kw):
    """數值 MC：vals[0] 正確，其餘錯誤；按 letter 插入。"""
    strs = [num(v, n) + (' ' + unit if unit else '') for v in vals]
    return mc(diff, zh, en, strs[0], strs[1:], letter, why_zh, why_en, **kw)


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}


def mst(diff, zh, en, cor, wrong, letter, why_zh, why_en, **kw):
    return mc(diff, zh, en, ST[cor], [ST[w] for w in wrong], letter, why_zh, why_en, **kw)


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


# 常用正規化形狀
UP = [(0, 0), (1, 0.85)]                        # 由原點向上直線
FLAT = [(0, 0.55), (1, 0.55)]                   # 水平線
DOWN = [(0, 0.85), (1, 0)]                      # 向下直線至零
CUP = nf(lambda x: 0.85 * x * x)                # 由原點向上彎（愈來愈陡）
CDN = nf(lambda x: 0.85 * (1 - (1 - x) ** 2))   # 向上但愈來愈平，最後斜率零

# =====================================================================
# 運動線圖 MC（33 題）
# =====================================================================
T = 'graphs'
HUMP = nf(lambda x: 3.4 * x * (1 - x))           # 上升後回到零（拋物線）
VDOWN = [(0, 0.8), (1, -0.8)]                    # 由正值直線下降至負值

# G1 易 掃地機械人 s–t
mc(1, r'一部掃地機械人沿一條直線移動，下圖是它的位移–時間（$s$–$t$）線圖。由 $t=4$ s 至 $t=7$ s，機械人',
   r'A robot vacuum cleaner moves along a straight line. The figure shows its displacement–time ($s$–$t$) graph. From $t=4$ s to $t=7$ s, the robot',
   ('靜止不動。', 'is at rest.'),
   [('以 1.5 %s 的勻速度移動。' % MS, 'moves with a uniform velocity of 1.5 %s.' % MS),
    ('以勻加速度移動。', 'moves with a uniform acceleration.'),
    ('正返回出發點。', 'is moving back towards the starting point.')], 'A',
   r'$s$–$t$ 圖的斜率代表速度。$t=4$ s 至 7 s 的線是水平的，斜率為零，位移不變，所以機械人靜止。B 是 0–4 s 的速度；C 把線圖當作 $a$–$t$ 圖（$a$–$t$ 圖上的水平線才表示勻加速度）；D 是 7 s 後的情況。',
   r'The slope of an $s$–$t$ graph is the velocity. From $t=4$ s to 7 s the line is horizontal (zero slope), the displacement does not change, so the robot is at rest. B is the velocity from 0 to 4 s; C treats the graph as an $a$–$t$ graph (only a horizontal line on an $a$–$t$ graph means uniform acceleration); D describes the motion after 7 s.',
   **gfig(10, 0, 7, 1, 1, lines=[[(0, 0), (4, 6), (7, 6), (10, 0)]], ylab=SL))

# G2 易 纜車 v–t
mc(1, r'一部纜車沿直線路軌行駛，下圖是它的速度–時間（$v$–$t$）線圖。由 $t=3$ s 至 $t=9$ s，纜車',
   r'A cable car travels along a straight track. The figure shows its velocity–time ($v$–$t$) graph. From $t=3$ s to $t=9$ s, the cable car',
   ('以勻速度移動。', 'moves with a uniform velocity.'),
   [('靜止不動。', 'is at rest.'),
    ('以勻加速度移動。', 'moves with a uniform acceleration.'),
    ('正在減速。', 'is slowing down.')], 'B',
   r'縱軸是速度。水平線表示速度保持 6 %s 不變，所以纜車作勻速運動，加速度為零。A 把它當作 $s$–$t$ 圖；C、D 分別是 0–3 s 和 9–12 s 的情況。' % MS,
   r'The vertical axis is velocity. A horizontal line means the velocity stays at 6 %s, so the cable car moves with uniform velocity (zero acceleration). A treats the graph as an $s$–$t$ graph; C and D describe 0–3 s and 9–12 s respectively.' % MS,
   **gfig(12, 0, 7, 1, 1, lines=[[(0, 0), (3, 6), (9, 6), (12, 0)]], ylab=VL))

# G3 易 玩具火車 s–t（不由原點開始）
v3 = (14 - 2) / 4
mcn(1, r'一部玩具火車沿直路軌行駛，下圖是它的位移–時間（$s$–$t$）線圖。火車的速度是多少？',
    r'A toy train moves along a straight track. The figure shows its displacement–time ($s$–$t$) graph. What is the velocity of the train?',
    [v3, 14 / 4, 12, 4 / 12], MS, 'C',
    r'速度 = 斜率 $=\dfrac{14-2}{4-0}=%s$ %s。A 用了 $\dfrac{14}{4}$，忽略了起點位移 2 m；B 是位移的改變；D 把斜率倒轉了。' % (sf(v3, 2), MS),
    r'Velocity = slope $=\dfrac{14-2}{4-0}=%s$ %s. A uses $\dfrac{14}{4}$, ignoring the initial displacement of 2 m; B is the change in displacement; D inverts the slope.' % (sf(v3, 2), MS),
    **gfig(5, 0, 16, 1, 2, lines=[[(0, 2), (4.5, 15.5)]], ylab=SL))

# G4 易 短跑手 s–t 曲線
mc(1, r'一名短跑手由起跑線起跑，下圖是他在首 5 s 的位移–時間（$s$–$t$）線圖。在這段時間內，短跑手',
   r'A sprinter starts from the starting line. The figure shows his displacement–time ($s$–$t$) graph for the first 5 s. During this time, the sprinter',
   ('正在加速。', 'is speeding up.'),
   [('以勻速度運動。', 'moves with uniform velocity.'),
    ('正在減速。', 'is slowing down.'),
    ('靜止不動。', 'is at rest.')], 'D',
   r'$s$–$t$ 圖的斜率代表速度。曲線愈來愈陡，即速度愈來愈大，所以短跑手正在加速。A 對應斜直線；B 對應愈來愈平的曲線；C 對應水平線。',
   r'The slope of an $s$–$t$ graph is the velocity. The curve gets steeper, so the velocity increases: the sprinter is speeding up. A corresponds to a straight sloping line; B to a curve that gets flatter; C to a horizontal line.',
   **gfig(5, 0, 20, 1, 2, lines=[fpts(lambda t: 0.8 * t * t, 0, 5)], ylab=SL, yl=2))

# G5 易 a–t 轉 v–t
mcg(1, r'一部玩具車由靜止開始沿直線運動，圖中上方是它的加速度–時間（$a$–$t$）線圖。下列哪一幅最能代表玩具車的速度–時間（$v$–$t$）線圖？',
    r'A toy car starts from rest and moves along a straight line. The upper part of the figure shows its acceleration–time ($a$–$t$) graph. Which of the graphs below best represents its velocity–time ($v$–$t$) graph?',
    'A',
    r'加速度不變（2 %s），由靜止開始，速度均勻增加：$v$–$t$ 圖是由原點出發的斜直線。B 是勻速；C 表示加速度愈來愈大；D 表示速度均勻減少。' % MS2,
    r'The acceleration is constant (2 %s) and the car starts from rest, so the velocity increases uniformly: a straight line from the origin. B is uniform velocity; C means increasing acceleration; D means the velocity decreases uniformly.' % MS2,
    **cfig((5, 0, 3, 1, 1), dict(ylab=AL, lines=[[(0, 2), (5, 2)]]),
           [{'y': '$v$', 'lines': [UP]}, {'y': '$v$', 'lines': [FLAT]}, {'y': '$v$', 'lines': [CUP]},
            {'y': '$v$', 'neg': True, 'lines': [VDOWN]}]))

# G6 中 減速汽車 v–t 轉 s–t
mcg(2, r'一輛汽車以 20 %s 沿直路行駛，司機剎車後汽車勻減速，5 s 後停下。圖中上方是汽車的 $v$–$t$ 線圖。下列哪一幅最能代表汽車在這 5 s 內的位移–時間（$s$–$t$）線圖？' % MS,
    r'A car travels at 20 %s along a straight road. The driver applies the brakes and the car decelerates uniformly, stopping after 5 s. The upper part of the figure shows the $v$–$t$ graph of the car. Which of the graphs below best represents its displacement–time ($s$–$t$) graph for these 5 s?' % MS,
    'C',
    r'$s$–$t$ 圖的斜率是速度。速度由 20 %s 逐漸減至零，所以 $s$ 一直增加，但曲線愈來愈平，到 5 s 時斜率為零（水平）。A 是勻速；B 表示速度增加；D 表示汽車其後向後退回原處。' % MS,
    r'The slope of an $s$–$t$ graph is the velocity. The velocity drops gradually from 20 %s to zero, so $s$ keeps increasing but the curve gets flatter and becomes horizontal at 5 s. A is uniform velocity; B means the speed increases; D means the car moves back to its starting point.' % MS,
    **cfig((5, 0, 20, 1, 4), dict(ylab=VL, lines=[[(0, 20), (5, 0)]]),
           [{'y': '$s$', 'lines': [UP]}, {'y': '$s$', 'lines': [CUP]}, {'y': '$s$', 'lines': [CDN]},
            {'y': '$s$', 'lines': [HUMP]}]))

# G7 中 上拋球 s–t 轉 v–t
mcg(2, r'一個球被垂直向上拋出，其後落回拋出點。取向上為正，圖中上方是球的位移–時間（$s$–$t$）線圖。下列哪一幅最能代表球的速度–時間（$v$–$t$）線圖？',
    r'A ball is thrown vertically upwards and later falls back to the point of projection. Taking upwards as positive, the upper part of the figure shows the displacement–time ($s$–$t$) graph of the ball. Which of the graphs below best represents its velocity–time ($v$–$t$) graph?',
    'B',
    r'$s$–$t$ 圖的斜率由正值逐漸減至零（最高點），再變為負值並愈來愈大，而且加速度不變，所以 $v$–$t$ 圖是由正值直線下降至負值的直線。A 是速率–時間圖（沒有負值）；C 的斜率正負相反；D 是勻速。',
    r'The slope of the $s$–$t$ graph decreases from positive to zero (at the top) and then becomes more and more negative at a constant rate, so the $v$–$t$ graph is a straight line from a positive value down to a negative value. A is a speed–time graph (no negative values); C has the wrong sign of slope; D is uniform velocity.',
    **cfig((2, 0, 6, 0.25, 1), dict(ylab=SL, xl=2, yl=2, lines=[fpts(lambda t: 9.81 * t - 4.905 * t * t, 0, 2)]),
           [{'y': '$v$', 'neg': True, 'lines': [[(0, 0.8), (0.5, 0), (1, 0.8)]]}, {'y': '$v$', 'neg': True, 'lines': [VDOWN]},
            {'y': '$v$', 'neg': True, 'lines': [[(0, -0.8), (1, 0.8)]]}, {'y': '$v$', 'neg': True, 'lines': [FLAT]}]))

# G8 中 判斷題：v–t 由負至正
mst(2, r'一個物體沿直線運動，下圖是它的速度–時間（$v$–$t$）線圖。下列哪些關於物體的陳述是正確的？\\(1) 物體在 $t=3$ s 時改變運動方向。\\(2) 物體的加速度保持不變。\\(3) 物體的速率在整段時間內一直增加。',
    r'An object moves along a straight line. The figure shows its velocity–time ($v$–$t$) graph. Which of the following statements about the object are correct?\\(1) The object changes its direction of motion at $t=3$ s.\\(2) The acceleration of the object remains constant.\\(3) The speed of the object increases throughout.',
    '12', ['1', '13', '23'], 'D',
    r'$t=3$ s 時 $v$ 由負變正，物體改變方向，(1) 對。線圖是直線，斜率（加速度）不變，(2) 對。速率是 $v$ 的大小：0–3 s 由 6 減至 0，之後才增加，(3) 錯。',
    r'At $t=3$ s, $v$ changes from negative to positive, so the object reverses, (1) is correct. The graph is a straight line, so the slope (acceleration) is constant, (2) is correct. Speed is the magnitude of $v$: it falls from 6 to 0 during 0–3 s before increasing, so (3) is wrong.',
    **gfig(6, -6, 6, 1, 1, lines=[[(0, -6), (6, 6)]], ylab=VL, yl=2))

# G9 中 判斷題：兩條 s–t 直線相交
mst(2, r'兩部遙控車 P 和 Q 沿同一直路行駛，下圖是它們的位移–時間（$s$–$t$）線圖。下列哪些陳述是正確的？\\(1) 在 $t=8$ s 時，P 和 Q 在同一位置。\\(2) 在 $t=8$ s 時，P 和 Q 的速度相同。\\(3) P 的速率是 Q 的兩倍。',
    r'Two remote-controlled cars P and Q move along the same straight road. The figure shows their displacement–time ($s$–$t$) graphs. Which of the following statements are correct?\\(1) At $t=8$ s, P and Q are at the same position.\\(2) At $t=8$ s, P and Q have the same velocity.\\(3) The speed of P is twice that of Q.',
    '13', ['12', '2', '123'], 'A',
    r'兩線在 $t=8$ s 相交，表示位移相同，即同一位置，(1) 對。速度是斜率：P 為 $\dfrac{16}{8}=2$ %s，Q 為 $\dfrac{16-8}{8}=1$ %s，不相同，(2) 錯，(3) 對。' % (MS, MS),
    r'The lines cross at $t=8$ s, so the displacements (positions) are the same, (1) is correct. Velocity is the slope: P has $\dfrac{16}{8}=2$ %s and Q has $\dfrac{16-8}{8}=1$ %s, so (2) is wrong and (3) is correct.' % (MS, MS),
    **gfig(10, 0, 20, 1, 2, lines=[[(0, 0), (10, 20)], [(0, 8), (10, 18)]], ylab=SL, yl=2,
           extra=lambda X, Y: r'\node[right,inner sep=2pt] at (%.3f,%.3f) {P}; \node[right,inner sep=2pt] at (%.3f,%.3f) {Q};' % (X(10), Y(20), X(10), Y(18))))

# G10 中 負斜率 s–t
v10 = (0 - 18) / 6
mcn(2, r'一部玩具車沿直路軌行駛，$s$ 是它相對於路軌上一點 O 的位移，下圖是它的位移–時間（$s$–$t$）線圖。玩具車的速度是多少？',
    r'A toy car moves along a straight track. $s$ is its displacement from a point O on the track. The figure shows its displacement–time ($s$–$t$) graph. What is the velocity of the toy car?',
    [v10, 3.0, -1 / 3, -18], MS, 'B',
    r'速度 = 斜率 $=\dfrac{0-18}{6-0}=-3.0$ %s，負號表示玩具車向 O 移動（負方向）。A 漏了負號；C 把斜率倒轉；D 是位移的改變。' % MS,
    r'Velocity = slope $=\dfrac{0-18}{6-0}=-3.0$ %s; the negative sign shows that the car moves towards O (negative direction). A omits the sign; C inverts the slope; D is the change in displacement.' % MS,
    **gfig(7, 0, 20, 1, 2, lines=[[(0, 18), (6, 0)]], ylab=SL, yl=2))

# G11 中 切線求瞬時速度
mcn(2, r'一部汽車由靜止開始沿直路行駛，下圖是它的位移–時間（$s$–$t$）線圖，圖中的直線是曲線在 P 點（$t=3$ s）的切線。汽車在 $t=3$ s 時的速度是多少？',
    r'A car starts from rest and moves along a straight road. The figure shows its displacement–time ($s$–$t$) graph. The straight line is the tangent to the curve at point P ($t=3$ s). What is the velocity of the car at $t=3$ s?',
    [3.0, 1.5, 4.5, 13.5 / 6], MS, 'C',
    r'瞬時速度 = 切線的斜率。切線經過 $(1.5, 0)$ 和 $(5.5, 12)$：$v=\dfrac{12-0}{5.5-1.5}=3.0$ %s。A 用了 $\dfrac{s}{t}=\dfrac{4.5}{3}$（0–3 s 的平均速度）；B 是 P 點的位移；D 用了切線末端的 $\dfrac{13.5}{6}$。' % MS,
    r'Instantaneous velocity = slope of the tangent. The tangent passes through $(1.5, 0)$ and $(5.5, 12)$: $v=\dfrac{12-0}{5.5-1.5}=3.0$ %s. A uses $\dfrac{s}{t}=\dfrac{4.5}{3}$ (the average velocity over 0–3 s); B is the displacement at P; D uses $\dfrac{13.5}{6}$ from the end of the tangent.' % MS,
    **gfig(6, 0, 18, 0.5, 1.5, xl=2, yl=2, ylab=SL, lines=[fpts(lambda t: 0.5 * t * t, 0, 6), ([(1.5, 0), (6, 13.5)], 'thick')],
           marks=[(3, 4.5, 'P', 'below right')]))

# G12 中 v–t 轉 a–t
mcg(2, r'一部升降機沿直線運動，圖中上方是它的速度–時間（$v$–$t$）線圖。下列哪一幅最能代表升降機的加速度–時間（$a$–$t$）線圖？',
    r'A lift moves along a straight line. The upper part of the figure shows its velocity–time ($v$–$t$) graph. Which of the graphs below best represents its acceleration–time ($a$–$t$) graph?',
    'D',
    r'$a$ = $v$–$t$ 圖的斜率：0–2 s 為 $+3$ %s，2–5 s 為 0，5–6 s 為 $\dfrac{0-6}{1}=-6$ %s，即負值而且大小是首段的兩倍。A 照抄 $v$–$t$ 圖形狀；B 減速段的符號錯了；C 減速段的大小錯了。' % (MS2, MS2),
    r'$a$ = slope of the $v$–$t$ graph: $+3$ %s for 0–2 s, 0 for 2–5 s and $\dfrac{0-6}{1}=-6$ %s for 5–6 s, i.e. negative with twice the magnitude of the first stage. A copies the shape of the $v$–$t$ graph; B has the wrong sign for the last stage; C has the wrong magnitude for the last stage.' % (MS2, MS2),
    **cfig((7, 0, 8, 1, 1), dict(ylab=VL, yl=2, lines=[[(0, 0), (2, 6), (5, 6), (6, 0)]]),
           [{'y': '$a$', 'neg': True, 'lines': [[(0, 0), (2 / 7, 0.8), (5 / 7, 0.8), (6 / 7, 0)]]},
            {'y': '$a$', 'neg': True, 'lines': [[(0, 0.4), (2 / 7, 0.4)], [(2 / 7, 0), (5 / 7, 0)], [(5 / 7, 0.8), (6 / 7, 0.8)]]},
            {'y': '$a$', 'neg': True, 'lines': [[(0, 0.8), (2 / 7, 0.8)], [(2 / 7, 0), (5 / 7, 0)], [(5 / 7, -0.4), (6 / 7, -0.4)]]},
            {'y': '$a$', 'neg': True, 'lines': [[(0, 0.4), (2 / 7, 0.4)], [(2 / 7, 0), (5 / 7, 0)], [(5 / 7, -0.8), (6 / 7, -0.8)]]}]))

# G13 中 a–t 轉 v–t（三段）
mcg(2, r'一部手推車由靜止開始沿直軌道運動，圖中上方是它的加速度–時間（$a$–$t$）線圖。下列哪一幅最能代表手推車由 $t=0$ 至 $t=9$ s 的速度–時間（$v$–$t$）線圖？',
    r'A trolley starts from rest and moves along a straight track. The upper part of the figure shows its acceleration–time ($a$–$t$) graph. Which of the graphs below best represents its velocity–time ($v$–$t$) graph from $t=0$ to $t=9$ s?',
    'B',
    r'0–3 s：$a=+2$ %s，$v$ 由 0 均勻增至 6 %s；3–6 s：$a=0$，$v$ 保持 6 %s；6–9 s：$a=-2$ %s，$v$ 均勻減至 0。所以是梯形。A 照抄 $a$–$t$ 圖；C 以為 $a=0$ 時 $v=0$；D 的曲線表示加速度在改變。' % (MS2, MS, MS, MS2),
    r'0–3 s: $a=+2$ %s, $v$ rises uniformly from 0 to 6 %s; 3–6 s: $a=0$, $v$ stays at 6 %s; 6–9 s: $a=-2$ %s, $v$ falls uniformly to 0. The graph is a trapezium. A copies the $a$–$t$ graph; C assumes $v=0$ when $a=0$; D has curves, which mean a changing acceleration.' % (MS2, MS, MS, MS2),
    **cfig((9, -3, 3, 1, 1), dict(ylab=AL, lines=[[(0, 2), (3, 2)], [(3, 0), (6, 0)], [(6, -2), (9, -2)]]),
           [{'y': '$v$', 'neg': True, 'lines': [[(0, 0.5), (1 / 3, 0.5)], [(1 / 3, 0), (2 / 3, 0)], [(2 / 3, -0.5), (1, -0.5)]]},
            {'y': '$v$', 'neg': True, 'lines': [[(0, 0), (1 / 3, 0.8), (2 / 3, 0.8), (1, 0)]]},
            {'y': '$v$', 'neg': True, 'lines': [[(0, 0), (1 / 3, 0.8), (2 / 3, 0), (1, 0)]]},
            {'y': '$v$', 'neg': True, 'lines': [[(x / 3, 0.8 * x * x) for x in [i / 15 for i in range(16)]] + [(2 / 3, 0.8)] +
                                               [(2 / 3 + x / 3, 0.8 * (1 - x * x)) for x in [i / 15 for i in range(16)]]]}]))

# G14 易 哪幅表示靜止
mcg(1, r'下列哪一幅線圖表示物體處於靜止狀態？（$s$：位移；$v$：速度；$a$：加速度）',
    r'Which of the following graphs shows an object at rest? ($s$: displacement; $v$: velocity; $a$: acceleration)',
    'C',
    r'靜止即位移不變，$s$–$t$ 圖是水平線（C）。A 是勻速（速度不是零）；B 是勻速運動；D 只表示加速度為零，物體可以是靜止或作勻速運動，不一定靜止。',
    r'At rest means the displacement does not change: a horizontal $s$–$t$ graph (C). A is uniform (non-zero) velocity; B is uniform velocity; D only shows zero acceleration, which may be uniform velocity, so it does not necessarily mean rest.',
    **pfig([{'y': '$v$', 'lines': [FLAT]}, {'y': '$s$', 'lines': [UP]}, {'y': '$s$', 'lines': [FLAT]},
            {'y': '$a$', 'lines': [([(0, 0), (1, 0)], 'line width=2.2pt')]}]))

# G15 易 哪幅表示勻加速
mcg(1, r'下列哪一幅線圖表示物體以不等於零的勻加速度運動？（$s$：位移；$v$：速度；$a$：加速度）',
    r'Which of the following graphs shows an object moving with a uniform non-zero acceleration? ($s$: displacement; $v$: velocity; $a$: acceleration)',
    'A',
    r'勻加速即速度均勻改變，$v$–$t$ 圖是斜直線（A）。B 是勻速；C 是勻速（加速度為零）；D 表示加速度隨時間增加，不是勻加速度。',
    r'Uniform acceleration means the velocity changes uniformly: a sloping straight $v$–$t$ graph (A). B is uniform velocity; C is uniform velocity (zero acceleration); D shows the acceleration increasing with time, which is not uniform.',
    **pfig([{'y': '$v$', 'lines': [UP]}, {'y': '$s$', 'lines': [UP]}, {'y': '$v$', 'lines': [FLAT]}, {'y': '$a$', 'lines': [UP]}]))

# G16 中 判斷題：s–t 向上彎
mst(2, r'一名單車手沿直路騎單車，下圖是他的位移–時間（$s$–$t$）線圖。下列哪些陳述是正確的？\\(1) 單車手的速度在增加。\\(2) 單車手一直向正方向移動。\\(3) 單車手的加速度是零。',
    r'A cyclist rides along a straight road. The figure shows his displacement–time ($s$–$t$) graph. Which of the following statements are correct?\\(1) The velocity of the cyclist is increasing.\\(2) The cyclist keeps moving in the positive direction.\\(3) The acceleration of the cyclist is zero.',
    '12', ['1', '2', '13'], 'D',
    r'曲線的斜率（速度）一直是正值而且愈來愈大：單車手向正方向移動並加速，(1)、(2) 對；速度改變，加速度不是零，(3) 錯。',
    r'The slope (velocity) is always positive and increasing: the cyclist moves in the positive direction and speeds up, so (1) and (2) are correct; the velocity changes, so the acceleration is not zero and (3) is wrong.',
    **gfig(5, 0, 15, 1, 1.5, ylab=SL, yl=2, lines=[fpts(lambda t: 0.6 * t * t, 0, 5)]))

# G17 中 速率–時間圖
mcg(2, r'一個球由光滑斜面底部沿斜面向上滾動，到達某點後瞬時靜止，然後滾回斜面底部。下列哪一幅最能代表球的速率–時間線圖？',
    r'A ball rolls up a smooth slope from the bottom, comes to rest momentarily, and then rolls back down to the bottom. Which of the following best represents the speed–time graph of the ball?',
    'B',
    r'速率沒有方向，不會是負值。上升時速率均勻減至零，下降時均勻增加，所以是「V」形（B）。A 是取沿斜面向上為正的速度–時間圖；C 表示球先加速後減速；D 是速率不變。',
    r'Speed has no direction and cannot be negative. It decreases uniformly to zero on the way up and increases uniformly on the way down, giving a "V" shape (B). A is the velocity–time graph with up the slope as positive; C means speeding up then slowing down; D is constant speed.',
    **pfig([{'y': ('速率', 'speed'), 'neg': True, 'lines': [VDOWN]},
            {'y': ('速率', 'speed'), 'neg': True, 'lines': [[(0, 0.8), (0.5, 0), (1, 0.8)]]},
            {'y': ('速率', 'speed'), 'neg': True, 'lines': [[(0, 0), (0.5, 0.8), (1, 0)]]},
            {'y': ('速率', 'speed'), 'neg': True, 'lines': [FLAT]}]))


# G18 中 升降機 s–t（三段）
def _lift_s(v):
    n = 300
    xs = [i / n for i in range(n + 1)]
    ss, acc = [0.0], 0.0
    for i in range(1, n + 1):
        acc += (v(xs[i - 1]) + v(xs[i])) / 2 / n
        ss.append(acc)
    return [(xs[i], 0.85 * ss[i] / ss[-1]) for i in range(0, n + 1, 10)]


_vC = lambda x: min(x / 0.3, 1, (1 - x) / 0.3)
_vB = lambda x: 1 - 0.75 * min(x / 0.3, 1, (1 - x) / 0.3)
mcg(2, r'一部升降機由地面由靜止開始向上運動：先勻加速，然後勻速，最後勻減速至停下。下列哪一幅最能代表升降機離地高度 $s$ 與時間 $t$ 的線圖？',
    r'A lift starts from rest at the ground floor and moves upwards: it first accelerates uniformly, then moves at uniform velocity and finally decelerates uniformly to rest. Which of the following best represents the graph of its height above the ground $s$ against time $t$?',
    'C',
    r'斜率 = 速度。加速段斜率由零逐漸增加（向上彎）；勻速段是斜直線；減速段斜率逐漸減至零（愈來愈平，最後水平）。A 由三段直線組成，表示速度突然改變；B 的彎曲方向相反（先減速後加速）；D 表示升降機回到地面。',
    r'Slope = velocity. During acceleration the slope increases from zero (curving upwards); at uniform velocity it is a straight line; during deceleration the slope decreases to zero (flattening, finally horizontal). A has three straight segments, i.e. sudden changes in velocity; B curves the opposite way (slowing then speeding up); D shows the lift returning to the ground.',
    **pfig([{'y': '$s$', 'lines': [[(0, 0), (0.3, 0.1), (0.7, 0.6), (1, 0.85)]]}, {'y': '$s$', 'lines': [_lift_s(_vB)]},
            {'y': '$s$', 'lines': [_lift_s(_vC)]}, {'y': '$s$', 'lines': [HUMP]}]))

# G19 難 判斷題：s–t 拋物線頂點
mst(3, r'一個小球被推上一個光滑斜面，然後沿斜面滾回。取沿斜面向上為正，下圖是小球的位移–時間（$s$–$t$）線圖。在 $t=2$ s 時，下列哪些陳述是正確的？\\(1) 小球的速度是零。\\(2) 小球的加速度是零。\\(3) 小球離出發點最遠。',
    r'A small ball is pushed up a smooth slope and then rolls back down. Taking up the slope as positive, the figure shows the displacement–time ($s$–$t$) graph of the ball. At $t=2$ s, which of the following statements are correct?\\(1) The velocity of the ball is zero.\\(2) The acceleration of the ball is zero.\\(3) The ball is farthest from its starting point.',
    '13', ['1', '12', '123'], 'A',
    r'$t=2$ s 時曲線的切線水平，斜率（速度）為零，(1) 對；位移最大，(3) 對。但速度由正值經零變為負值，一直在改變，加速度不是零（沿斜面向下），(2) 錯——這是常見錯誤。',
    r'At $t=2$ s the tangent is horizontal, so the slope (velocity) is zero, (1) is correct; the displacement is a maximum, (3) is correct. However, the velocity keeps changing from positive through zero to negative, so the acceleration is not zero (it acts down the slope), (2) is wrong — a common mistake.',
    **gfig(4, 0, 9, 0.5, 1, xl=2, ylab=SL, lines=[fpts(lambda t: 8 * t - 2 * t * t, 0, 4)]))

# G20 中 s–t（兩段直線）轉 v–t
mcg(2, r'一名學生沿直路步行，圖中上方是他的位移–時間（$s$–$t$）線圖。下列哪一幅最能代表他的速度–時間（$v$–$t$）線圖？',
    r'A student walks along a straight road. The upper part of the figure shows his displacement–time ($s$–$t$) graph. Which of the graphs below best represents his velocity–time ($v$–$t$) graph?',
    'D',
    r'0–4 s 斜率 $=\dfrac{8}{4}=2$ %s；4–10 s 斜率 $=\dfrac{14-8}{6}=1$ %s。兩段都是勻速，所以 $v$–$t$ 圖是兩段水平線，先高後低（2 比 1）。A 照抄 $s$–$t$ 圖；B 先低後高；C 以為第二段靜止。' % (MS, MS),
    r'Slope for 0–4 s $=\dfrac{8}{4}=2$ %s; for 4–10 s $=\dfrac{14-8}{6}=1$ %s. Both stages are uniform velocity, so the $v$–$t$ graph has two horizontal lines, the first higher (2 : 1). A copies the $s$–$t$ graph; B has low then high; C assumes he stops in the second stage.' % (MS, MS),
    **cfig((10, 0, 16, 1, 2), dict(ylab=SL, yl=2, lines=[[(0, 0), (4, 8), (10, 14)]]),
           [{'y': '$v$', 'lines': [[(0, 0), (0.4, 0.55), (1, 0.85)]]},
            {'y': '$v$', 'lines': [[(0, 0.3), (0.4, 0.3)], [(0.4, 0.6), (1, 0.6)]]},
            {'y': '$v$', 'lines': [[(0, 0.6), (0.4, 0.6)], [(0.4, 0), (1, 0)]]},
            {'y': '$v$', 'lines': [[(0, 0.6), (0.4, 0.6)], [(0.4, 0.3), (1, 0.3)]]}]))

# G21 中 平均速度（往返）
mcn(2, r'一名學生在走廊上沿直線來回走動，下圖是她的位移–時間（$s$–$t$）線圖。她由 $t=0$ 至 $t=10$ s 的平均速度是多少？',
    r'A student walks to and fro along a straight corridor. The figure shows her displacement–time ($s$–$t$) graph. What is her average velocity from $t=0$ to $t=10$ s?',
    [4 / 10, 20 / 10, 12 / 10, 8 / 10], MS, 'B',
    r'平均速度 $=\dfrac{\text{位移}}{\text{時間}}=\dfrac{4-0}{10}=0.40$ %s。A 是平均速率（總距離 $12+8=20$ m）；C 只用了最大位移 12 m；D 只用了返回的 8 m。' % MS,
    r'Average velocity $=\dfrac{\text{displacement}}{\text{time}}=\dfrac{4-0}{10}=0.40$ %s. A is the average speed (total distance $12+8=20$ m); C uses only the maximum displacement 12 m; D uses only the 8 m walked back.' % MS,
    **gfig(10, 0, 14, 1, 2, ylab=SL, lines=[[(0, 0), (4, 12), (6, 12), (10, 4)]]))

# G22 中 小狗 s–t 負斜率段
mc(2, r'一隻小狗沿一條直路走動，下圖是牠的位移–時間（$s$–$t$）線圖。由 $t=5$ s 至 $t=8$ s，小狗',
   r'A dog moves along a straight road. The figure shows its displacement–time ($s$–$t$) graph. From $t=5$ s to $t=8$ s, the dog',
   ('以勻速向負方向移動，並在途中經過出發點。', 'moves at uniform speed in the negative direction and passes its starting point on the way.'),
   [('以勻速向正方向移動。', 'moves at uniform speed in the positive direction.'),
    ('向負方向移動並正在減速。', 'moves in the negative direction and is slowing down.'),
    ('靜止不動，因為位移變成負值。', 'is at rest because its displacement becomes negative.')], 'C',
   r'5–8 s 是斜率為負的直線：速度 $=\dfrac{-3-9}{3}=-4$ %s，不變，所以小狗以勻速向負方向移動；$s$ 由正變負，即途中經過出發點（$s=0$）。A 忽略了斜率的符號；B 把直線當作曲線；D 混淆了位移的正負和是否運動。' % MS,
   r'From 5 to 8 s the line has a negative constant slope: velocity $=\dfrac{-3-9}{3}=-4$ %s, so the dog moves at uniform speed in the negative direction; $s$ changes from positive to negative, so it passes its starting point ($s=0$). A ignores the sign of the slope; B treats the straight line as a curve; D confuses the sign of displacement with being at rest.' % MS,
   **gfig(8, -4, 10, 1, 1, ylab=SL, yl=2, lines=[[(0, 0), (3, 9), (5, 9), (8, -3)]]))

# G23 難 判斷題：直線與曲線
mst(3, r'兩部玩具車 P 和 Q 在 $t=0$ 時由同一點出發，沿同一直線向同一方向運動。下圖是它們的位移–時間（$s$–$t$）線圖，P 的是直線，Q 的是曲線。下列哪些陳述是正確的？\\(1) 在 $t=6$ s 時，P 和 Q 的速度相同。\\(2) 在 $t=3$ s 時，P 和 Q 的速度相同。\\(3) 由 $t=0$ 至 $t=6$ s，P 和 Q 的平均速度相同。',
    r'Two toy cars P and Q start from the same point at $t=0$ and move in the same direction along a straight line. The figure shows their displacement–time ($s$–$t$) graphs: P is a straight line and Q is a curve. Which of the following statements are correct?\\(1) At $t=6$ s, P and Q have the same velocity.\\(2) At $t=3$ s, P and Q have the same velocity.\\(3) From $t=0$ to $t=6$ s, P and Q have the same average velocity.',
    '23', ['2', '3', '123'], 'A',
    r'兩線在 $t=6$ s 相交只表示位置相同；該處 Q 的曲線比 P 陡，Q 較快，(1) 錯。Q 的曲線是 $s=0.5t^2$：在 $t=3$ s 的切線斜率 $=3$ %s，等於 P 的斜率 $\dfrac{18}{6}=3$ %s（切線與 P 的直線平行），(2) 對。0–6 s 兩者位移都是 18 m，平均速度相同，(3) 對。' % (MS, MS),
    r'Crossing at $t=6$ s only means the same position; there Q’s curve is steeper, so Q is faster, (1) is wrong. Q’s curve is $s=0.5t^2$: the slope of its tangent at $t=3$ s is 3 %s, equal to P’s slope $\dfrac{18}{6}=3$ %s (the tangent is parallel to P’s line), (2) is correct. Both have displacement 18 m over 0–6 s, so their average velocities are equal, (3) is correct.' % (MS, MS),
    **gfig(7, 0, 24, 1, 2, ylab=SL, yl=2, lines=[[(0, 0), (7, 21)], fpts(lambda t: 0.5 * t * t, 0, 6.9)],
           marks=[(3, 4.5, '', 'right'), (6, 18, '', 'right')],
           extra=lambda X, Y: r'\node[right,inner sep=2pt] at (%.3f,%.3f) {P}; \node[left,inner sep=3pt] at (%.3f,%.3f) {Q};' % (X(7), Y(21), X(6.8), Y(23.1))))

# G24 中 自由落下 s–t（向上為正）
mcg(2, r'一個球在某高處由靜止釋放，自由落下（未撞地）。取向上為正，釋放點為 $s=0$。下列哪一幅最能代表球的位移–時間（$s$–$t$）線圖？',
    r'A ball is released from rest at a height and falls freely (before hitting the ground). Taking upwards as positive and the point of release as $s=0$, which of the following best represents the displacement–time ($s$–$t$) graph of the ball?',
    'D',
    r'向下運動，位移是負值；球愈落愈快，斜率（速度）由零開始愈來愈負，曲線愈來愈陡地向下（D）。A 是勻速；B 是向上運動；C 表示球愈落愈慢。',
    r'The ball moves downwards, so the displacement is negative; it falls faster and faster, so the slope (velocity) starts at zero and becomes more and more negative: a curve going down more and more steeply (D). A is uniform velocity; B is upward motion; C means the ball slows down as it falls.',
    **pfig([{'y': '$s$', 'neg': True, 'lines': [[(0, 0), (1, -0.8)]]}, {'y': '$s$', 'neg': True, 'lines': [CUP]},
            {'y': '$s$', 'neg': True, 'lines': [nf(lambda x: -0.8 * (1 - (1 - x) ** 2))]},
            {'y': '$s$', 'neg': True, 'lines': [nf(lambda x: -0.8 * x * x)]}]))

# G25 中 v–t 判斷何時最遠
mc(2, r'一部遙控船由碼頭出發沿直線航行，取離開碼頭的方向為正，下圖是它的速度–時間（$v$–$t$）線圖。遙控船在哪一刻離碼頭最遠？',
   r'A remote-controlled boat leaves a pier and moves along a straight line. Taking the direction away from the pier as positive, the figure shows its velocity–time ($v$–$t$) graph. At which instant is the boat farthest from the pier?',
   '$t=7$ s', ['$t=4$ s', '$t=9$ s', '$t=2$ s'], 'B',
   r'$v>0$ 時船遠離碼頭，$v<0$ 時駛回碼頭。$v$ 在 $t=7$ s 由正變負，所以此刻最遠。A 是開始減速的時刻（仍在遠離）；C 時船已駛回了一段；D 是速度剛達最大的時刻。',
   r'While $v>0$ the boat moves away from the pier; when $v<0$ it moves back. $v$ changes from positive to negative at $t=7$ s, so the boat is farthest then. A is when it starts slowing down (still moving away); by C it has already come back some distance; D is when it first reaches maximum velocity.',
   **gfig(9, -4, 7, 1, 1, ylab=VL, yl=2, lines=[[(0, 0), (2, 6), (4, 6), (9, -4)]]))

# G26 難 v–t 由 +6 至 −6 轉 s–t
mcg(3, r'一個物體沿直線運動，圖中上方是它的速度–時間（$v$–$t$）線圖，物體在 $t=0$ 時位於 $s=0$。下列哪一幅最能代表物體由 $t=0$ 至 $t=6$ s 的位移–時間（$s$–$t$）線圖？',
    r'An object moves along a straight line. The upper part of the figure shows its velocity–time ($v$–$t$) graph. The object is at $s=0$ at $t=0$. Which of the graphs below best represents its displacement–time ($s$–$t$) graph from $t=0$ to $t=6$ s?',
    'C',
    r'0–3 s 速度為正但減少：$s$ 增加，曲線愈來愈平，$t=3$ s 時斜率為零（最高點）；3–6 s 速度為負且大小增加：$s$ 減少，曲線愈來愈陡。軸上方和下方面積相等，所以 $t=6$ s 時回到 $s=0$。A 表示最後停下而沒有返回；B 方向相反；D 由兩段直線組成，表示兩段勻速。',
    r'For 0–3 s the velocity is positive but decreasing: $s$ increases while the curve flattens, with zero slope at $t=3$ s (the maximum); for 3–6 s the velocity is negative and growing: $s$ decreases more and more steeply. The areas above and below the axis are equal, so $s=0$ again at $t=6$ s. A ends at rest without returning; B has the opposite direction; D consists of two straight lines, i.e. two stages of uniform velocity.',
    **cfig((6, -6, 6, 1, 2), dict(ylab=VL, lines=[[(0, 6), (6, -6)]]),
           [{'y': '$s$', 'neg': True, 'lines': [CDN]}, {'y': '$s$', 'neg': True, 'lines': [nf(lambda x: -3.2 * x * (1 - x))]},
            {'y': '$s$', 'neg': True, 'lines': [nf(lambda x: 3.2 * x * (1 - x))]}, {'y': '$s$', 'neg': True, 'lines': [[(0, 0), (0.5, 0.8), (1, 0)]]}]))

# G27 易 概念：s–t 斜率
mc(1, r'位移–時間（$s$–$t$）線圖的斜率代表甚麼物理量？',
   r'What physical quantity does the slope of a displacement–time ($s$–$t$) graph represent?',
   ('速度', 'velocity'), [('加速度', 'acceleration'), ('移動的距離', 'distance travelled'), ('位移', 'displacement')], 'A',
   r'斜率 $=\dfrac{\Delta s}{\Delta t}$，即位移改變率，就是速度。加速度是 $v$–$t$ 圖的斜率；位移直接由縱軸讀出。',
   r'Slope $=\dfrac{\Delta s}{\Delta t}$, the rate of change of displacement, which is velocity. Acceleration is the slope of a $v$–$t$ graph; displacement is read directly from the vertical axis.')

# G28 中 三條 s–t 直線比較速率
mc(2, r'三個物體 X、Y、Z 沿同一直線運動，下圖是它們的位移–時間（$s$–$t$）線圖。哪一個物體的速率最大？',
   r'Three objects X, Y and Z move along the same straight line. The figure shows their displacement–time ($s$–$t$) graphs. Which object has the greatest speed?',
   'Z', ['X', 'Y', ('X 和 Y 的速率相同，比 Z 大', 'X and Y have the same speed, greater than that of Z')], 'D',
   r'速率是斜率的大小：X 為 $\dfrac{12}{6}=2$ %s，Y 為 $\dfrac{10-4}{6}=1$ %s，Z 為 $\dfrac{0-18}{6}=-3$ %s，大小 3 %s 最大。負號只表示方向。選 A 的同學以為負斜率代表較慢；X 和 Y 的斜率不同，速率不同，C 錯。' % (MS, MS, MS, MS),
   r'Speed is the magnitude of the slope: X: $\dfrac{12}{6}=2$ %s, Y: $\dfrac{10-4}{6}=1$ %s, Z: $\dfrac{0-18}{6}=-3$ %s, whose magnitude 3 %s is the greatest. The negative sign only shows the direction. Students choosing A think a negative slope means slower; X and Y have different slopes, so their speeds differ and C is wrong.' % (MS, MS, MS, MS),
   **gfig(6, 0, 18, 1, 2, ylab=SL, yl=2, lines=[[(0, 0), (6, 12)], [(0, 4), (6, 10)], [(0, 18), (6, 0)]],
          extra=lambda X, Y: r'\node[right,inner sep=2pt] at (%.3f,%.3f) {X}; \node[right,inner sep=2pt] at (%.3f,%.3f) {Y}; \node[right,inner sep=3pt] at (%.3f,%.3f) {Z};' % (X(6), Y(12), X(6), Y(10), X(1), Y(15))))

# G29 中 判斷題：未標縱軸
mst(2, r'下圖是一個沿直線運動的物體的線圖，縱軸代表的物理量未有標示。線圖是一條通過原點的斜直線。下列哪些陳述是正確的？\\(1) 若縱軸是位移，物體以勻速度運動。\\(2) 若縱軸是速度，物體以勻加速度運動。\\(3) 若縱軸是加速度，物體以勻速度運動。',
    r'The figure shows a graph for an object moving along a straight line. The quantity on the vertical axis is not labelled. The graph is a sloping straight line through the origin. Which of the following statements are correct?\\(1) If the vertical axis is displacement, the object moves with uniform velocity.\\(2) If the vertical axis is velocity, the object moves with uniform acceleration.\\(3) If the vertical axis is acceleration, the object moves with uniform velocity.',
    '12', ['1', '2', '123'], 'B',
    r'(1) $s$–$t$ 斜直線，斜率（速度）不變，對。(2) $v$–$t$ 斜直線，斜率（加速度）不變，對。(3) 加速度隨時間增加，速度一直在改變，不是勻速，錯。',
    r'(1) A straight $s$–$t$ line has constant slope (velocity): correct. (2) A straight $v$–$t$ line has constant slope (acceleration): correct. (3) The acceleration increases with time, so the velocity keeps changing; not uniform velocity: wrong.',
    fig=r'\begin{tikzpicture}[font=\small]\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (3.4,0) node[right] {$t$}; \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,2.4) node[above] {?}; \node[below left,inner sep=1.5pt] at (0,0) {0}; \draw[very thick] (0,0) -- (3,1.9);\end{tikzpicture}')

# G30 難 s–t 拋物線求瞬時速度
mcn(3, r'一部手推車由靜止開始以勻加速度沿直軌道運動，下圖是它的位移–時間（$s$–$t$）線圖，曲線經過 $(2, 2)$ 和 $(4, 8)$ 兩點。手推車在 $t=4$ s 時的速度是多少？',
    r'A trolley starts from rest and moves along a straight track with uniform acceleration. The figure shows its displacement–time ($s$–$t$) graph, which passes through the points $(2, 2)$ and $(4, 8)$. What is the velocity of the trolley at $t=4$ s?',
    [4.0, 2.0, 3.0, 8.0], MS, 'A',
    r'由靜止開始勻加速：$s=\tfrac{1}{2}at^2$，$8=\tfrac{1}{2}a(4)^2$，$a=1.0$ %s；$v=at=4.0$ %s（亦可用 $v=\dfrac{2s}{t}$）。B 是 0–4 s 的平均速度 $\dfrac{8}{4}$；C 是 2–4 s 的平均速度 $\dfrac{8-2}{2}$；D 是 $t=4$ s 的位移數值。' % (MS2, MS),
    r'Uniform acceleration from rest: $s=\tfrac{1}{2}at^2$, $8=\tfrac{1}{2}a(4)^2$, $a=1.0$ %s; $v=at=4.0$ %s (or $v=\dfrac{2s}{t}$). B is the average velocity over 0–4 s, $\dfrac{8}{4}$; C is the average velocity over 2–4 s, $\dfrac{8-2}{2}$; D is the value of the displacement at $t=4$ s.' % (MS2, MS),
    **gfig(5, 0, 14, 1, 2, ylab=SL, lines=[fpts(lambda t: 0.5 * t * t, 0, 5)], marks=[(2, 2, '', 'right'), (4, 8, '', 'right')]))

# G31 中 v–t 穿過時間軸轉 a–t
mcg(2, r'一部手推車沿直軌道運動，圖中上方是它的速度–時間（$v$–$t$）線圖。下列哪一幅最能代表手推車的加速度–時間（$a$–$t$）線圖？',
    r'A trolley moves along a straight track. The upper part of the figure shows its velocity–time ($v$–$t$) graph. Which of the graphs below best represents its acceleration–time ($a$–$t$) graph?',
    'C',
    r'$v$–$t$ 圖是一條直線，斜率 $=\dfrac{-4-8}{6}=-2$ %s，整段時間不變。所以 $a$–$t$ 圖是在時間軸下方的水平線。A 以為手推車改變方向後加速度變正；B 符號錯；D 照抄 $v$–$t$ 圖。' % MS2,
    r'The $v$–$t$ graph is one straight line with slope $\dfrac{-4-8}{6}=-2$ %s throughout, so the $a$–$t$ graph is a horizontal line below the time axis. A assumes the acceleration becomes positive after the trolley reverses; B has the wrong sign; D copies the $v$–$t$ graph.' % MS2,
    **cfig((6, -4, 8, 1, 2), dict(ylab=VL, lines=[[(0, 8), (6, -4)]]),
           [{'y': '$a$', 'neg': True, 'lines': [[(0, -0.5), (2 / 3, -0.5)], [(2 / 3, 0.5), (1, 0.5)]]},
            {'y': '$a$', 'neg': True, 'lines': [[(0, 0.5), (1, 0.5)]]},
            {'y': '$a$', 'neg': True, 'lines': [[(0, -0.5), (1, -0.5)]]},
            {'y': '$a$', 'neg': True, 'lines': [[(0, 0.8), (1, -0.4)]]}]))

# G32 中 判斷題：s–t 穿過時間軸
mst(2, r'一部玩具車沿直路軌行駛，$s$ 是它相對於路軌上一點 O 的位移，下圖是它的位移–時間（$s$–$t$）線圖。下列哪些陳述是正確的？\\(1) 玩具車在 $t=2$ s 時的速度是零。\\(2) 玩具車的速度一直是 3.0 %s。\\(3) 由 $t=0$ 至 $t=4$ s，玩具車移動了 12 m。' % MS,
    r'A toy car moves along a straight track. $s$ is its displacement from a point O on the track. The figure shows its displacement–time ($s$–$t$) graph. Which of the following statements are correct?\\(1) The velocity of the car is zero at $t=2$ s.\\(2) The velocity of the car is always 3.0 %s.\\(3) From $t=0$ to $t=4$ s, the car travels 12 m.' % MS,
    '23', ['1', '2', '12'], 'D',
    r'$t=2$ s 時 $s=0$，只表示玩具車經過 O，斜率（速度）不是零，(1) 錯。斜率 $=\dfrac{6-(-6)}{4}=3.0$ %s，不變，(2) 對。0–4 s 由 $-6$ m 到 $+6$ m，沒有折返，距離 12 m，(3) 對。' % MS,
    r'At $t=2$ s, $s=0$ only means the car passes O; the slope (velocity) is not zero, (1) is wrong. Slope $=\dfrac{6-(-6)}{4}=3.0$ %s, constant, (2) is correct. From 0 to 4 s it goes from $-6$ m to $+6$ m without turning back: distance 12 m, (3) is correct.' % MS,
    **gfig(5, -6, 10, 1, 2, ylab=SL, lines=[[(0, -6), (5, 9)]]))

# G33 易 負勻速 v–t 轉 s–t
mcg(1, r'一個物體在 $t=0$ 時位於 $s=+10$ m，圖中上方是它的速度–時間（$v$–$t$）線圖。下列哪一幅最能代表物體由 $t=0$ 至 $t=5$ s 的位移–時間（$s$–$t$）線圖？',
    r'An object is at $s=+10$ m at $t=0$. The upper part of the figure shows its velocity–time ($v$–$t$) graph. Which of the graphs below best represents its displacement–time ($s$–$t$) graph from $t=0$ to $t=5$ s?',
    'B',
    r'速度不變，等於 $-2$ %s：$s$ 每秒減少 2 m，由 10 m 均勻減至 0（直線，斜率為負）。A 照抄 $v$–$t$ 圖；C 斜率是正值；D 是曲線，表示速度在改變。' % MS,
    r'The velocity is constant at $-2$ %s: $s$ decreases by 2 m every second, uniformly from 10 m to 0 (a straight line of negative slope). A copies the $v$–$t$ graph; C has a positive slope; D is a curve, meaning a changing velocity.' % MS,
    **cfig((5, -3, 1, 1, 1), dict(ylab=VL, lines=[[(0, -2), (5, -2)]]),
           [{'y': '$s$', 'neg': True, 'lines': [[(0, -0.5), (1, -0.5)]]}, {'y': '$s$', 'neg': True, 'lines': [[(0, 0.8), (1, 0)]]},
            {'y': '$s$', 'neg': True, 'lines': [[(0, 0), (1, 0.8)]]}, {'y': '$s$', 'neg': True, 'lines': [nf(lambda x: 0.8 * (1 - x) ** 2)]}]))

# =====================================================================
# 運動線圖 SQ（20 題）
# =====================================================================
T = 'graphs'


def bfig(*a, **k):
    return {'fig_zh': blank('zh', *a, **k), 'fig_en': blank('en', *a, **k)}


# SQ1 易 機械人 s–t
sq(1, r'一部送餐機械人沿一條直通道移動，下圖是它的位移–時間（$s$–$t$）線圖。',
   r'A food-delivery robot moves along a straight corridor. The figure shows its displacement–time ($s$–$t$) graph.',
   [P(3, 3, r'描述機械人在 0–3 s、3–5 s 及 5–9 s 三段時間內的運動。', r'Describe the motion of the robot during 0–3 s, 3–5 s and 5–9 s.',
      r'0–3 s：以勻速度向正方向移動 \quad 1\\3–5 s：靜止 \quad 1\\5–9 s：以勻速度向負方向移動（返回出發點） \quad 1',
      r'0–3 s: moves at uniform velocity in the positive direction \quad 1\\3–5 s: at rest \quad 1\\5–9 s: moves at uniform velocity in the negative direction (back to the start) \quad 1', '3×1'),
    P(2, 3, r'求機械人在 0–3 s 及 5–9 s 的速度。', r'Find the velocity of the robot during 0–3 s and during 5–9 s.',
      r'0–3 s：$v=\dfrac{6}{3}=2.0$ %s \quad 1A\\5–9 s：$v=\dfrac{0-6}{4}=-1.5$ %s \quad 1A' % (MS, MS),
      r'0–3 s: $v=\dfrac{6}{3}=2.0$ %s \quad 1A\\5–9 s: $v=\dfrac{0-6}{4}=-1.5$ %s \quad 1A' % (MS, MS), '1A+1A'),
    P(2, 0, r'在下圖畫出機械人由 $t=0$ 至 $t=9$ s 的速度–時間（$v$–$t$）線圖。', r'On the grid below, sketch the velocity–time ($v$–$t$) graph of the robot from $t=0$ to $t=9$ s.',
      r'0–3 s 水平線 $v=2.0$；3–5 s $v=0$ \quad 1\\5–9 s 水平線 $v=-1.5$ \quad 1',
      r'Horizontal line at $v=2.0$ for 0–3 s; $v=0$ for 3–5 s \quad 1\\Horizontal line at $v=-1.5$ for 5–9 s \quad 1', '2×1',
      **bfig(9, -2, 3, 1, 0.5, yl=2))],
   **gfig(9, 0, 7, 1, 1, ylab=SL, lines=[[(0, 0), (3, 6), (5, 6), (9, 0)]]))

# SQ2 中 電車 v–t → a–t、s–t
sq(2, r'一部電車在兩個車站之間沿直路軌行駛，下圖是它的速度–時間（$v$–$t$）線圖。',
   r'A tram travels along a straight track between two stops. The figure shows its velocity–time ($v$–$t$) graph.',
   [P(3, 0, r'在下圖畫出電車由 $t=0$ 至 $t=16$ s 的加速度–時間（$a$–$t$）線圖，並標示各段加速度的數值。',
      r'On the grid below, sketch the acceleration–time ($a$–$t$) graph of the tram from $t=0$ to $t=16$ s, labelling the value of the acceleration in each stage.',
      r'0–4 s：$a=\dfrac{12}{4}=+3$ %s（水平線） \quad 1\\4–10 s：$a=0$ \quad 1\\10–16 s：$a=\dfrac{0-12}{6}=-2$ %s（水平線） \quad 1' % (MS2, MS2),
      r'0–4 s: $a=\dfrac{12}{4}=+3$ %s (horizontal line) \quad 1\\4–10 s: $a=0$ \quad 1\\10–16 s: $a=\dfrac{0-12}{6}=-2$ %s (horizontal line) \quad 1' % (MS2, MS2), '3×1',
      **bfig(16, -3, 4, 1, 1)),
    P(3, 4, r'電車的位移–時間（$s$–$t$）線圖在三段時間內各是甚麼形狀？解釋你的答案。',
      r'What is the shape of the displacement–time ($s$–$t$) graph of the tram in each of the three stages? Explain your answer.',
      r'$s$–$t$ 圖的斜率等於速度。 \quad 1\\0–4 s：速度增加，曲線愈來愈陡；4–10 s：速度不變，斜直線 \quad 1\\10–16 s：速度減少至零，曲線愈來愈平，最後水平 \quad 1',
      r'The slope of the $s$–$t$ graph equals the velocity. \quad 1\\0–4 s: velocity increases, so the curve gets steeper; 4–10 s: constant velocity, a sloping straight line \quad 1\\10–16 s: velocity decreases to zero, so the curve gets flatter and finally becomes horizontal \quad 1', '3×1')],
   **gfig(16, 0, 14, 1, 2, ylab=VL, xl=2, lines=[[(0, 0), (4, 12), (10, 12), (16, 0)]]))

# SQ3 難 a–t → v–t、s–t
sq(3, r'一部手推車由靜止開始沿直軌道運動，下圖是它的加速度–時間（$a$–$t$）線圖。',
   r'A trolley starts from rest and moves along a straight track. The figure shows its acceleration–time ($a$–$t$) graph.',
   [P(3, 4, r'求手推車在 $t=4$ s、$t=8$ s 及 $t=10$ s 時的速度。', r'Find the velocity of the trolley at $t=4$ s, $t=8$ s and $t=10$ s.',
      r'$t=4$ s：$v=0+(1.5)(4)=6.0$ %s \quad 1A\\$t=8$ s：$a=0$，$v$ 不變 $=6.0$ %s \quad 1A\\$t=10$ s：$v=6.0+(-3)(2)=0$ \quad 1A' % (MS, MS),
      r'$t=4$ s: $v=0+(1.5)(4)=6.0$ %s \quad 1A\\$t=8$ s: $a=0$, so $v$ is unchanged $=6.0$ %s \quad 1A\\$t=10$ s: $v=6.0+(-3)(2)=0$ \quad 1A' % (MS, MS), '3×1A'),
    P(2, 0, r'在下圖畫出手推車由 $t=0$ 至 $t=10$ s 的速度–時間（$v$–$t$）線圖。', r'On the grid below, sketch the velocity–time ($v$–$t$) graph of the trolley from $t=0$ to $t=10$ s.',
      r'由 (0, 0) 直線升至 (4, 6.0)，水平至 (8, 6.0) \quad 1\\再直線降至 (10, 0) \quad 1',
      r'Straight line from (0, 0) to (4, 6.0), horizontal to (8, 6.0) \quad 1\\then a straight line down to (10, 0) \quad 1', '2×1',
      **bfig(10, 0, 8, 1, 1, yl=2)),
    P(2, 3, r'描述手推車的位移–時間（$s$–$t$）線圖在 8–10 s 的形狀，並說明手推車在 $t=10$ s 後會否後退（假設 $t=10$ s 後加速度為零）。',
      r'Describe the shape of the displacement–time ($s$–$t$) graph of the trolley during 8–10 s, and state whether the trolley moves backwards after $t=10$ s (assume the acceleration is zero after $t=10$ s).',
      r'8–10 s：$s$ 繼續增加，但曲線愈來愈平，在 $t=10$ s 時斜率為零 \quad 1\\$t=10$ s 時 $v=0$ 而之後 $a=0$，手推車保持靜止，不會後退 \quad 1',
      r'8–10 s: $s$ keeps increasing but the curve gets flatter, with zero slope at $t=10$ s \quad 1\\At $t=10$ s, $v=0$ and afterwards $a=0$, so the trolley stays at rest and does not move backwards \quad 1', '2×1')],
   **gfig(10, -4, 2, 1, 1, ylab=AL, lines=[[(0, 1.5), (4, 1.5)], [(4, 0), (8, 0)], [(8, -3), (10, -3)]]))

# SQ4 中 斜面上的球
sq(2, r'一個球以 3.0 %s 的速度由一個光滑斜面底部沿斜面向上滾動。球沿斜面向上滾動及向下滾回時，加速度都是沿斜面向下 1.5 %s。取沿斜面向上為正。' % (MS, MS2),
   r'A ball rolls up a smooth slope from the bottom with a velocity of 3.0 %s. Both when rolling up and when rolling back down, its acceleration is 1.5 %s down the slope. Take up the slope as positive.' % (MS, MS2),
   [P(2, 3, r'求球到達最高點所需的時間。', r'Find the time taken for the ball to reach its highest point.',
      r'$v=u+at$：$0=3.0+(-1.5)t$ \quad 1M\\$t=2.0$ s \quad 1A', r'$v=u+at$: $0=3.0+(-1.5)t$ \quad 1M\\$t=2.0$ s \quad 1A', '1M+1A'),
    P(2, 0, r'球在 $t=4.0$ s 回到斜面底部。在下圖畫出球由 $t=0$ 至 $t=4.0$ s 的速度–時間（$v$–$t$）線圖。',
      r'The ball returns to the bottom of the slope at $t=4.0$ s. On the grid below, sketch the velocity–time ($v$–$t$) graph of the ball from $t=0$ to $t=4.0$ s.',
      r'一條直線由 (0, 3.0) 經 (2.0, 0) \quad 1\\延至 (4.0, $-3.0$) \quad 1', r'A single straight line from (0, 3.0) through (2.0, 0) \quad 1\\to (4.0, $-3.0$) \quad 1', '2×1',
      **bfig(4, -4, 4, 0.5, 1, xl=2, yl=1)),
    P(2, 3, r'一名學生說：「球在最高點時瞬時靜止，所以它的加速度是零。」解釋為何這說法不正確。',
      r'A student says, "The ball is momentarily at rest at its highest point, so its acceleration is zero there." Explain why this statement is incorrect.',
      r'在最高點時速度是零，但速度仍在改變（由正變負） \quad 1\\$v$–$t$ 圖在該點的斜率仍是 $-1.5$ %s，加速度不是零 \quad 1' % MS2,
      r'At the highest point the velocity is zero, but it is still changing (from positive to negative) \quad 1\\The slope of the $v$–$t$ graph there is still $-1.5$ %s, so the acceleration is not zero \quad 1' % MS2, '2×1')])

# SQ5 易 單車手數據表
sq(1, r'一名學生量度一名單車手在直路上的位置，結果如下表所示。',
   r'A student measures the position of a cyclist on a straight road. The results are shown in the table.',
   [P(2, 0, r'在下圖繪畫單車手的位移–時間（$s$–$t$）線圖。', r'Plot the displacement–time ($s$–$t$) graph of the cyclist on the grid below.',
      r'正確描點 \quad 1\\畫一條通過各點的直線 \quad 1', r'Points plotted correctly \quad 1\\A straight line drawn through the points \quad 1', '2×1',
      **bfig(10, 0, 45, 1, 5, ylab=SL, xl=2, yl=1)),
    P(2, 3, r'由線圖求單車手的速度。', r'Find the velocity of the cyclist from the graph.',
      r'斜率 $=\dfrac{45-0}{10-0}$ \quad 1M\\$=4.5$ %s \quad 1A' % MS, r'Slope $=\dfrac{45-0}{10-0}$ \quad 1M\\$=4.5$ %s \quad 1A' % MS, '1M+1A'),
    P(1, 2, r'若單車手由靜止開始加速，$s$–$t$ 線圖的形狀會有何不同？', r'If the cyclist instead started from rest and sped up, how would the shape of the $s$–$t$ graph be different?',
      r'線圖會是一條由原點開始、愈來愈陡的曲線（不是直線） \quad 1', r'The graph would be a curve from the origin that gets steeper and steeper (not a straight line) \quad 1', '1')],
   **tfig([('$t$ / s', ['0', '2', '4', '6', '8', '10']), ('$s$ / m', ['0', '9.0', '18.0', '27.0', '36.0', '45.0'])]))

# SQ6 中 手推車數據表 s ∝ t²
tt6 = [0, 0.5, 1.0, 1.5, 2.0, 2.5]
ss6 = [0.4 * t * t for t in tt6]
sq(2, r'一部手推車由靜止開始沿直軌道運動。下表是手推車在不同時間 $t$ 的位移 $s$。',
   r'A trolley starts from rest and moves along a straight track. The table shows its displacement $s$ at different times $t$.',
   [P(2, 3, r'由表中數據，解釋為何手推車不是以勻速度運動。', r'Using the data in the table, explain why the trolley is not moving with uniform velocity.',
      r'每 0.5 s 的位移分別是 0.10 m、0.30 m、0.50 m、0.70 m、0.90 m \quad 1\\相同時間內的位移不斷增加，所以速度在增加，不是勻速 \quad 1',
      r'The displacements in successive 0.5 s intervals are 0.10 m, 0.30 m, 0.50 m, 0.70 m and 0.90 m \quad 1\\The displacement in equal time intervals keeps increasing, so the velocity is increasing, not uniform \quad 1', '2×1'),
    P(2, 3, r'證明 $s\propto t^2$，並由此求手推車的加速度。', r'Show that $s\propto t^2$, and hence find the acceleration of the trolley.',
      r'$\dfrac{s}{t^2}=\dfrac{0.10}{0.25}=\dfrac{0.40}{1.0}=\dfrac{2.50}{6.25}=0.40$ m s$^{-2}$（常數），所以 $s\propto t^2$ \quad 1\\$s=\tfrac{1}{2}at^2$，$a=2(0.40)=0.80$ %s \quad 1A' % MS2,
      r'$\dfrac{s}{t^2}=\dfrac{0.10}{0.25}=\dfrac{0.40}{1.0}=\dfrac{2.50}{6.25}=0.40$ m s$^{-2}$ (constant), so $s\propto t^2$ \quad 1\\$s=\tfrac{1}{2}at^2$, so $a=2(0.40)=0.80$ %s \quad 1A' % MS2, '1+1A'),
    P(2, 3, r'描述手推車的位移–時間（$s$–$t$）線圖及速度–時間（$v$–$t$）線圖的形狀。',
      r'Describe the shapes of the displacement–time ($s$–$t$) graph and the velocity–time ($v$–$t$) graph of the trolley.',
      r'$s$–$t$：由原點開始、愈來愈陡的曲線（拋物線） \quad 1\\$v$–$t$：通過原點的斜直線 \quad 1',
      r'$s$–$t$: a curve from the origin that gets steeper (a parabola) \quad 1\\$v$–$t$: a sloping straight line through the origin \quad 1', '2×1')],
   **tfig([('$t$ / s', [g(t) if t != int(t) else '%.1f' % t for t in tt6]), ('$s$ / m', ['%.2f' % v for v in ss6])]))

# SQ7 難 兩跑手 s–t 追及
tm7 = 7 * 2 / (7 - 5)
sq(3, r'兩名跑手 P 和 Q 由同一起跑線出發，沿同一直線向同一方向跑。P 在 $t=0$ 時出發，Q 遲 2 s 才出發。下圖是他們的位移–時間（$s$–$t$）線圖。',
   r'Two runners P and Q start from the same starting line and run in the same direction along a straight line. P starts at $t=0$ and Q starts 2 s later. The figure shows their displacement–time ($s$–$t$) graphs.',
   [P(2, 3, r'由線圖求 P 和 Q 的速度。', r'Find the velocities of P and Q from the graph.',
      r'P：$\dfrac{40}{8}=5.0$ %s \quad 1A\\Q：$\dfrac{35-0}{7-2}=7.0$ %s \quad 1A' % (MS, MS),
      r'P: $\dfrac{40}{8}=5.0$ %s \quad 1A\\Q: $\dfrac{35-0}{7-2}=7.0$ %s \quad 1A' % (MS, MS), '1A+1A'),
    P(3, 4, r'求 Q 追上 P 的時刻及當時他們與起跑線的距離。', r'Find the time at which Q catches up with P, and their distance from the starting line at that moment.',
      r'$5.0t=7.0(t-2)$ \quad 1M\\$t=%s$ s \quad 1A\\距離 $=5.0\times%s=%s$ m \quad 1A' % (g(tm7), g(tm7), g(5 * tm7)),
      r'$5.0t=7.0(t-2)$ \quad 1M\\$t=%s$ s \quad 1A\\Distance $=5.0\times%s=%s$ m \quad 1A' % (g(tm7), g(tm7), g(5 * tm7)), '1M+2A'),
    P(2, 0, r'在下圖畫出 P 和 Q 由 $t=0$ 至 $t=9$ s 的速度–時間（$v$–$t$）線圖，並分別標示 P 和 Q。',
      r'On the grid below, sketch the velocity–time ($v$–$t$) graphs of P and Q from $t=0$ to $t=9$ s, labelling them P and Q.',
      r'P：$v=5.0$ 的水平線（0–9 s） \quad 1\\Q：0–2 s $v=0$，2–9 s $v=7.0$ 的水平線 \quad 1',
      r'P: horizontal line at $v=5.0$ (0–9 s) \quad 1\\Q: $v=0$ for 0–2 s, then a horizontal line at $v=7.0$ for 2–9 s \quad 1', '2×1',
      **bfig(9, 0, 8, 1, 1, yl=2))],
   **gfig(9, 0, 50, 1, 5, ylab=SL, yl=2, lines=[[(0, 0), (9, 45)], [(0, 0), (2, 0), (9, 49)]],
          extra=lambda X, Y: r'\node[right,inner sep=2pt] at (%.3f,%.3f) {P}; \node[above left,inner sep=2pt] at (%.3f,%.3f) {Q};' % (X(9), Y(45), X(8.8), Y(47.6))))


# SQ8 中 升降機 s–t（曲線）
def s8(t):
    if t <= 2:
        return 0.5 * t * t
    if t <= 8:
        return 2 + 2 * (t - 2)
    return 14 + 2 * (t - 8) - 0.5 * (t - 8) ** 2


sq(2, r'一部升降機由地面由靜止開始向上運動，下圖是它的離地高度 $s$ 與時間 $t$ 的線圖。圖中 2–8 s 的部分是直線。',
   r'A lift starts from rest at the ground floor and moves upwards. The figure shows the graph of its height above the ground $s$ against time $t$. The part from 2 s to 8 s is a straight line.',
   [P(2, 3, r'在哪一段時間內升降機 (i) 在加速，(ii) 在減速？', r'During which time interval is the lift (i) speeding up, (ii) slowing down?',
      r'(i) 0–2 s（曲線愈來愈陡） \quad 1\\(ii) 8–10 s（曲線愈來愈平） \quad 1', r'(i) 0–2 s (the curve gets steeper) \quad 1\\(ii) 8–10 s (the curve gets flatter) \quad 1', '2×1'),
    P(2, 3, r'求升降機在 2–8 s 的速度。', r'Find the velocity of the lift from 2 s to 8 s.',
      r'斜率 $=\dfrac{14-2}{8-2}$ \quad 1M\\$=2.0$ %s \quad 1A' % MS, r'Slope $=\dfrac{14-2}{8-2}$ \quad 1M\\$=2.0$ %s \quad 1A' % MS, '1M+1A'),
    P(2, 0, r'在下圖畫出升降機由 $t=0$ 至 $t=10$ s 的速度–時間（$v$–$t$）線圖。', r'On the grid below, sketch the velocity–time ($v$–$t$) graph of the lift from $t=0$ to $t=10$ s.',
      r'由 (0, 0) 直線升至 (2, 2.0)，水平至 (8, 2.0) \quad 1\\直線降至 (10, 0) \quad 1', r'Straight line from (0, 0) to (2, 2.0), horizontal to (8, 2.0) \quad 1\\straight line down to (10, 0) \quad 1', '2×1',
      **bfig(10, 0, 3, 1, 0.5, yl=2))],
   **gfig(10, 0, 16, 1, 2, ylab=SL, lines=[fpts(s8, 0, 10, 100)]))

# SQ9 易 玩具火車來回
sq(1, r'一部玩具火車沿直路軌來回行駛，下圖是它的位移–時間（$s$–$t$）線圖。',
   r'A toy train moves to and fro along a straight track. The figure shows its displacement–time ($s$–$t$) graph.',
   [P(3, 4, r'求火車在 0–4 s、4–6 s 及 6–10 s 的速度。', r'Find the velocity of the train during 0–4 s, 4–6 s and 6–10 s.',
      r'0–4 s：$\dfrac{8}{4}=2.0$ %s \quad 1A\\4–6 s：0 \quad 1A\\6–10 s：$\dfrac{-4-8}{4}=-3.0$ %s \quad 1A' % (MS, MS),
      r'0–4 s: $\dfrac{8}{4}=2.0$ %s \quad 1A\\4–6 s: 0 \quad 1A\\6–10 s: $\dfrac{-4-8}{4}=-3.0$ %s \quad 1A' % (MS, MS), '3×1A'),
    P(2, 2, r'求火車由 $t=0$ 至 $t=10$ s 移動的總距離。', r'Find the total distance travelled by the train from $t=0$ to $t=10$ s.',
      r'$8+12$ \quad 1M\\$=20$ m \quad 1A', r'$8+12$ \quad 1M\\$=20$ m \quad 1A', '1M+1A'),
    P(1, 1, r'火車在 $t=10$ s 時的位移是多少？', r'What is the displacement of the train at $t=10$ s?',
      r'$-4$ m（即在出發點負方向 4 m 處） \quad 1A', r'$-4$ m (4 m from the starting point in the negative direction) \quad 1A', '1A')],
   **gfig(10, -6, 10, 1, 2, ylab=SL, lines=[[(0, 0), (4, 8), (6, 8), (10, -4)]]))

# SQ10 中 速率–時間圖 → 速度–時間圖
sq(2, r'一個球以 9.81 m s$^{-1}$ 的速率被垂直向上拋出，其後落回拋出點，空氣阻力可略去不計。下圖是一名學生畫出的球的線圖。',
   r'A ball is thrown vertically upwards at a speed of 9.81 m s$^{-1}$ and later falls back to the point of projection. Air resistance is negligible. The figure shows a graph of the ball drawn by a student.',
   [P(2, 3, r'解釋為何這幅線圖是速率–時間線圖，而不是速度–時間線圖。', r'Explain why this graph is a speed–time graph rather than a velocity–time graph.',
      r'球在 1.0 s 後向下運動，速度方向相反，應為負值 \quad 1\\但線圖一直不是負值，所以只顯示速度的大小，即速率 \quad 1',
      r'After 1.0 s the ball moves downwards, so its velocity is in the opposite direction and should be negative \quad 1\\The graph is never negative, so it only shows the magnitude of velocity, i.e. speed \quad 1', '2×1'),
    P(2, 0, r'取向上為正，在下圖畫出球的速度–時間（$v$–$t$）線圖。', r'Taking upwards as positive, sketch the velocity–time ($v$–$t$) graph of the ball on the grid below.',
      r'一條直線由 (0, 9.81) 經 (1.0, 0) \quad 1\\延至 (2.0, $-9.81$) \quad 1', r'A straight line from (0, 9.81) through (1.0, 0) \quad 1\\to (2.0, $-9.81$) \quad 1', '2×1',
      **bfig(2, -10, 10, 0.25, 2, xl=2, yl=1)),
    P(1, 2, r'你所畫的 $v$–$t$ 線圖的斜率是多少？', r'What is the slope of the $v$–$t$ graph you have drawn?',
      r'$-9.81$ %s \quad 1A' % MS2, r'$-9.81$ %s \quad 1A' % MS2, '1A')],
   **gfig(2, 0, 10, 0.25, 2, xl=2, ylab=(r'速率 / m s$^{-1}$', r'speed / m s$^{-1}$'), lines=[[(0, 9.81), (1, 0), (2, 9.81)]]))

# SQ11 難 運動感應器
sq(3, r'一名學生在運動感應器前沿直線行走，感應器把他的運動顯示在電腦上。取離開感應器的方向為正。學生在 $t=0$ 時站在離感應器 1.0 m 處。電腦要顯示的速度–時間（$v$–$t$）線圖如下。',
   r'A student walks along a straight line in front of a motion sensor, which displays his motion on a computer. Take the direction away from the sensor as positive. At $t=0$ the student stands 1.0 m from the sensor. The velocity–time ($v$–$t$) graph to be produced is shown below.',
   [P(3, 4, r'描述學生應如何行走才能得出這幅線圖。', r'Describe how the student should walk in order to produce this graph.',
      r'0–2 s：以 1.0 %s 的勻速離開感應器 \quad 1\\2–4 s：站着不動 \quad 1\\4–8 s：以 0.5 %s 的勻速走向感應器 \quad 1' % (MS, MS),
      r'0–2 s: walk away from the sensor at a steady 1.0 %s \quad 1\\2–4 s: stand still \quad 1\\4–8 s: walk towards the sensor at a steady 0.5 %s \quad 1' % (MS, MS), '3×1'),
    P(3, 4, r'求學生在 $t=2$ s、$t=4$ s 及 $t=8$ s 時離感應器的距離。', r'Find the distance of the student from the sensor at $t=2$ s, $t=4$ s and $t=8$ s.',
      r'$t=2$ s：$1.0+(1.0)(2)=3.0$ m \quad 1A\\$t=4$ s：3.0 m \quad 1A\\$t=8$ s：$3.0-(0.5)(4)=1.0$ m \quad 1A',
      r'$t=2$ s: $1.0+(1.0)(2)=3.0$ m \quad 1A\\$t=4$ s: 3.0 m \quad 1A\\$t=8$ s: $3.0-(0.5)(4)=1.0$ m \quad 1A', '3×1A'),
    P(2, 0, r'在下圖畫出學生離感應器的距離 $s$ 與時間 $t$ 的線圖。', r'On the grid below, sketch the graph of the student’s distance $s$ from the sensor against time $t$.',
      r'由 (0, 1.0) 直線升至 (2, 3.0)，水平至 (4, 3.0) \quad 1\\直線降至 (8, 1.0) \quad 1', r'Straight line from (0, 1.0) up to (2, 3.0), horizontal to (4, 3.0) \quad 1\\straight line down to (8, 1.0) \quad 1', '2×1',
      **bfig(8, 0, 4, 1, 0.5, ylab=SL, yl=2))],
   **gfig(8, -1, 1.5, 1, 0.25, ylab=VL, yl=2, lines=[[(0, 1), (2, 1)], [(2, 0), (4, 0)], [(4, -0.5), (8, -0.5)]]))

# SQ12 中 a–t 負值：汽車剎停
sq(2, r'一輛汽車以 15 %s 沿直路行駛。在 $t=0$ 時司機剎車，下圖是汽車的加速度–時間（$a$–$t$）線圖。汽車在 $t=5$ s 時停下，之後保持靜止。' % MS,
   r'A car travels along a straight road at 15 %s. At $t=0$ the driver applies the brakes. The figure shows the acceleration–time ($a$–$t$) graph of the car. The car stops at $t=5$ s and remains at rest afterwards.' % MS,
   [P(2, 3, r'描述汽車由 $t=0$ 至 $t=7$ s 的運動。', r'Describe the motion of the car from $t=0$ to $t=7$ s.',
      r'0–5 s：以 3 %s 的勻減速度減速 \quad 1\\5–7 s：靜止 \quad 1' % MS2, r'0–5 s: slows down with a uniform deceleration of 3 %s \quad 1\\5–7 s: at rest \quad 1' % MS2, '2×1'),
    P(2, 0, r'在下圖畫出汽車由 $t=0$ 至 $t=7$ s 的速度–時間（$v$–$t$）線圖。', r'On the grid below, sketch the velocity–time ($v$–$t$) graph of the car from $t=0$ to $t=7$ s.',
      r'直線由 (0, 15) 降至 (5, 0) \quad 1\\5–7 s 沿時間軸 $v=0$ \quad 1', r'Straight line from (0, 15) down to (5, 0) \quad 1\\$v=0$ along the time axis for 5–7 s \quad 1', '2×1',
      **bfig(7, 0, 16, 1, 2, yl=2)),
    P(2, 3, r'描述汽車的位移–時間（$s$–$t$）線圖由 $t=0$ 至 $t=7$ s 的形狀。', r'Describe the shape of the displacement–time ($s$–$t$) graph of the car from $t=0$ to $t=7$ s.',
      r'0–5 s：向上的曲線，愈來愈平 \quad 1\\5–7 s：水平線 \quad 1', r'0–5 s: a rising curve that gets flatter \quad 1\\5–7 s: a horizontal line \quad 1', '2×1')],
   **gfig(7, -4, 1, 1, 1, ylab=AL, lines=[[(0, -3), (5, -3)], [(5, 0), (7, 0)]]))

# SQ13 難 數據表：球上斜面再滾下
tt13 = [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
ss13 = [3 * t - t * t for t in tt13]
sq(3, r'一個球被推上一個斜面，然後沿斜面滾回。取沿斜面向上為正，下表是球在不同時間的位移 $s$（由出發點量起）。',
   r'A ball is pushed up a slope and then rolls back down. Taking up the slope as positive, the table shows the displacement $s$ of the ball (measured from its starting point) at different times.',
   [P(2, 3, r'球在何時離出發點最遠？當時球的速度是多少？', r'At what time is the ball farthest from its starting point? What is its velocity at that moment?',
      r'$t=1.5$ s（$s$ 最大 $=2.25$ m） \quad 1\\速度 $=0$ \quad 1', r'$t=1.5$ s ($s$ is a maximum, 2.25 m) \quad 1\\Velocity $=0$ \quad 1', '2×1'),
    P(2, 3, r'求球在 0–1.5 s 及 1.5–3.0 s 的平均速度。', r'Find the average velocity of the ball during 0–1.5 s and during 1.5–3.0 s.',
      r'0–1.5 s：$\dfrac{2.25-0}{1.5}=1.5$ %s \quad 1A\\1.5–3.0 s：$\dfrac{0-2.25}{1.5}=-1.5$ %s \quad 1A' % (MS, MS),
      r'0–1.5 s: $\dfrac{2.25-0}{1.5}=1.5$ %s \quad 1A\\1.5–3.0 s: $\dfrac{0-2.25}{1.5}=-1.5$ %s \quad 1A' % (MS, MS), '1A+1A'),
    P(2, 0, r'球的加速度不變。在下圖畫出球由 $t=0$ 至 $t=3.0$ s 的速度–時間（$v$–$t$）線圖。（提示：勻加速時，一段時間內的平均速度等於該段時間中間時刻的速度。）',
      r'The acceleration of the ball is constant. On the grid below, sketch the velocity–time ($v$–$t$) graph of the ball from $t=0$ to $t=3.0$ s. (Hint: for uniform acceleration, the average velocity over a time interval equals the velocity at the middle of that interval.)',
      r'$t=0.75$ s 時 $v=1.5$，$t=2.25$ s 時 $v=-1.5$，所以是一條直線由 (0, 3.0) 經 (1.5, 0) \quad 1\\至 (3.0, $-3.0$) \quad 1',
      r'$v=1.5$ at $t=0.75$ s and $v=-1.5$ at $t=2.25$ s, so a straight line from (0, 3.0) through (1.5, 0) \quad 1\\to (3.0, $-3.0$) \quad 1', '2×1',
      **bfig(3, -4, 4, 0.25, 1, xl=2))],
   **tfig([('$t$ / s', ['%.1f' % t for t in tt13]), ('$s$ / m', ['%.2f' % v for v in ss13])]))

# SQ14 中 直線與曲線比較
sq(2, r'兩部車 X 和 Y 在 $t=0$ 時由同一位置出發，沿同一直路向同一方向行駛。下圖是它們的位移–時間（$s$–$t$）線圖。Y 的速度由 6.0 %s 均勻減少，在 $t=6$ s 時停下。' % MS,
   r'Two cars X and Y start from the same position at $t=0$ and travel in the same direction along a straight road. The figure shows their displacement–time ($s$–$t$) graphs. The velocity of Y decreases uniformly from 6.0 %s and Y stops at $t=6$ s.' % MS,
   [P(2, 3, r'哪一部車以勻速度行駛？求它的速度。', r'Which car travels with uniform velocity? Find its velocity.',
      r'X（$s$–$t$ 圖是直線，斜率不變） \quad 1\\$v=\dfrac{12}{6}=2.0$ %s \quad 1A' % MS, r'X (its $s$–$t$ graph is a straight line with constant slope) \quad 1\\$v=\dfrac{12}{6}=2.0$ %s \quad 1A' % MS, '1+1A'),
    P(1, 2, r'從線圖的形狀，說明 Y 正在減速。', r'From the shape of the graph, state how you can tell that Y is slowing down.',
      r'Y 的曲線愈來愈平，斜率（速度）愈來愈小 \quad 1', r'The curve of Y gets flatter, so its slope (velocity) decreases \quad 1', '1'),
    P(2, 3, r'求 X 和 Y 速度相同的時刻。', r'Find the time at which X and Y have the same velocity.',
      r'Y 的速度每秒減少 1.0 %s：$6.0-1.0t=2.0$ \quad 1M\\$t=4.0$ s \quad 1A' % MS, r'The velocity of Y decreases by 1.0 %s each second: $6.0-1.0t=2.0$ \quad 1M\\$t=4.0$ s \quad 1A' % MS, '1M+1A')],
   **gfig(6, 0, 20, 1, 2, ylab=SL, yl=2, lines=[[(0, 0), (6, 12)], fpts(lambda t: 6 * t - 0.5 * t * t, 0, 6)],
          extra=lambda X, Y: r'\node[right,inner sep=2pt] at (%.3f,%.3f) {X}; \node[right,inner sep=2pt] at (%.3f,%.3f) {Y};' % (X(6), Y(12), X(6), Y(18))))

# SQ15 易 緩步跑者 v–t
sq(1, r'一名緩步跑者沿直路跑步，下圖是他的速度–時間（$v$–$t$）線圖。',
   r'A jogger runs along a straight road. The figure shows his velocity–time ($v$–$t$) graph.',
   [P(2, 3, r'描述跑者在 AB、BC、CD 及 DE 各段的運動。', r'Describe the motion of the jogger in each of the parts AB, BC, CD and DE.',
      r'AB：由靜止勻加速；BC：勻速 \quad 1\\CD：勻減速；DE：以較低速度勻速 \quad 1', r'AB: uniform acceleration from rest; BC: uniform velocity \quad 1\\CD: uniform deceleration; DE: uniform velocity at a lower speed \quad 1', '2×1'),
    P(1, 2, r'哪一段的加速度量值最大？', r'In which part is the magnitude of the acceleration the greatest?',
      r'AB（斜率 2 %s，比 CD 的 1 %s 大） \quad 1' % (MS2, MS2), r'AB (slope 2 %s, larger than 1 %s for CD) \quad 1' % (MS2, MS2), '1'),
    P(1, 2, r'跑者在 $t=9$ s 時的速度是多少？', r'What is the velocity of the jogger at $t=9$ s?',
      r'3 %s \quad 1A' % MS, r'3 %s \quad 1A' % MS, '1A')],
   **gfig(14, 0, 5, 1, 1, ylab=VL, xl=2, lines=[[(0, 0), (2, 4), (8, 4), (10, 2), (14, 2)]],
          marks=[(0, 0, 'A', 'above left'), (2, 4, 'B', 'above'), (8, 4, 'C', 'above'), (10, 2, 'D', 'above right'), (14, 2, 'E', 'above')]))

# SQ16 中 切線求速度（減速汽車）
sq(2, r'一輛汽車沿直路減速，下圖是它的位移–時間（$s$–$t$）線圖，圖中的直線是曲線在 P 點（$t=4$ s）的切線。',
   r'A car slows down along a straight road. The figure shows its displacement–time ($s$–$t$) graph. The straight line is the tangent to the curve at point P ($t=4$ s).',
   [P(2, 3, r'求汽車在 $t=4$ s 時的速度。', r'Find the velocity of the car at $t=4$ s.',
      r'切線斜率 $=\dfrac{100-16}{7-0}$ \quad 1M\\$=12$ %s \quad 1A' % MS, r'Slope of tangent $=\dfrac{100-16}{7-0}$ \quad 1M\\$=12$ %s \quad 1A' % MS, '1M+1A'),
    P(1, 2, r'汽車在何時停下？說明你如何從線圖得知。', r'When does the car stop? State how you can tell from the graph.',
      r'$t=10$ s，該處曲線變成水平（斜率為零） \quad 1', r'At $t=10$ s, where the curve becomes horizontal (zero slope) \quad 1', '1'),
    P(2, 3, r'求汽車由 $t=0$ 至 $t=10$ s 的平均速度。', r'Find the average velocity of the car from $t=0$ to $t=10$ s.',
      r'$\dfrac{100-0}{10}$ \quad 1M\\$=10$ %s \quad 1A' % MS, r'$\dfrac{100-0}{10}$ \quad 1M\\$=10$ %s \quad 1A' % MS, '1M+1A')],
   **gfig(10, 0, 110, 1, 10, ylab=SL, yl=2, lines=[fpts(lambda t: 20 * t - t * t, 0, 10), ([(0, 16), (7, 100)], 'thick')],
          marks=[(4, 64, 'P', 'below right')]))

# SQ17 難 遙控車 v–t → a–t
sq(3, r'一部遙控車沿直軌道運動，取向東為正，下圖是它的速度–時間（$v$–$t$）線圖。',
   r'A remote-controlled car moves along a straight track. Taking east as positive, the figure shows its velocity–time ($v$–$t$) graph.',
   [P(1, 2, r'遙控車在何時改變運動方向？', r'At what time does the car change its direction of motion?',
      r'$t=7$ s（$v$ 由正變負） \quad 1A', r'$t=7$ s ($v$ changes from positive to negative) \quad 1A', '1A'),
    P(3, 0, r'在下圖畫出遙控車由 $t=0$ 至 $t=11$ s 的加速度–時間（$a$–$t$）線圖。', r'On the grid below, sketch the acceleration–time ($a$–$t$) graph of the car from $t=0$ to $t=11$ s.',
      r'0–2 s：$+2$；2–5 s：0 \quad 1\\5–9 s：$\dfrac{-4-4}{4}=-2$（一段水平線，不在 $t=7$ s 斷開） \quad 1\\9–10 s：0；10–11 s：$+4$ \quad 1',
      r'0–2 s: $+2$; 2–5 s: 0 \quad 1\\5–9 s: $\dfrac{-4-4}{4}=-2$ (one horizontal line, no break at $t=7$ s) \quad 1\\9–10 s: 0; 10–11 s: $+4$ \quad 1', '3×1',
      **bfig(11, -5, 5, 1, 1)),
    P(2, 3, r'寫出遙控車速率在增加的時段。', r'Write down the time intervals during which the speed of the car is increasing.',
      r'0–2 s \quad 1\\7–9 s（速度向西，大小增加） \quad 1', r'0–2 s \quad 1\\7–9 s (velocity westwards with increasing magnitude) \quad 1', '2×1')],
   **gfig(11, -5, 5, 1, 1, ylab=VL, yl=2, lines=[[(0, 0), (2, 4), (5, 4), (9, -4), (10, -4), (11, 0)]]))

# SQ18 中 無人機
sq(2, r'一部無人機由地面垂直起飛，取向上為正，下圖是它的速度–時間（$v$–$t$）線圖。',
   r'A drone takes off vertically from the ground. Taking upwards as positive, the figure shows its velocity–time ($v$–$t$) graph.',
   [P(1, 2, r'無人機在哪段時間內懸停在空中？', r'During which time interval does the drone hover in the air?',
      r'8–10 s \quad 1A', r'8–10 s \quad 1A', '1A'),
    P(2, 3, r'無人機在何時到達最高點？解釋你的答案。', r'When does the drone reach its highest position? Explain your answer.',
      r'由 $t=8$ s 至 $t=10$ s（懸停期間） \quad 1\\0–8 s 速度為正，一直上升；10 s 後速度為負，開始下降 \quad 1',
      r'From $t=8$ s to $t=10$ s (while hovering) \quad 1\\During 0–8 s the velocity is positive, so it keeps rising; after 10 s the velocity is negative, so it descends \quad 1', '2×1'),
    P(3, 0, r'在下圖畫出無人機由 $t=0$ 至 $t=14$ s 的加速度–時間（$a$–$t$）線圖。', r'On the grid below, sketch the acceleration–time ($a$–$t$) graph of the drone from $t=0$ to $t=14$ s.',
      r'0–2 s：$+1.5$；2–6 s：0 \quad 1\\6–8 s：$-1.5$；8–10 s：0 \quad 1\\10–11 s：$-2$；11–14 s：0 \quad 1',
      r'0–2 s: $+1.5$; 2–6 s: 0 \quad 1\\6–8 s: $-1.5$; 8–10 s: 0 \quad 1\\10–11 s: $-2$; 11–14 s: 0 \quad 1', '3×1',
      **bfig(14, -2.5, 2, 1, 0.5, xl=2, yl=1))],
   **gfig(14, -3, 4, 1, 1, ylab=VL, xl=2, lines=[[(0, 0), (2, 3), (6, 3), (8, 0), (10, 0), (11, -2), (14, -2)]]))

# SQ19 易 扶手電梯
sq(1, r'一名乘客站在扶手電梯上隨電梯移動，下圖是他沿電梯方向的位移–時間（$s$–$t$）線圖。',
   r'A passenger stands on an escalator and moves with it. The figure shows his displacement–time ($s$–$t$) graph along the escalator.',
   [P(2, 3, r'求乘客的速度。', r'Find the velocity of the passenger.',
      r'$v=\dfrac{24}{16}$ \quad 1M\\$=1.5$ %s \quad 1A' % MS, r'$v=\dfrac{24}{16}$ \quad 1M\\$=1.5$ %s \quad 1A' % MS, '1M+1A'),
    P(2, 0, r'在下圖畫出乘客由 $t=0$ 至 $t=16$ s 的速度–時間（$v$–$t$）線圖。', r'On the grid below, sketch the velocity–time ($v$–$t$) graph of the passenger from $t=0$ to $t=16$ s.',
      r'水平線 \quad 1\\位於 $v=1.5$ %s \quad 1' % MS, r'A horizontal line \quad 1\\at $v=1.5$ %s \quad 1' % MS, '2×1',
      **bfig(16, 0, 2, 2, 0.25, yl=2)),
    P(1, 2, r'乘客的加速度是多少？', r'What is the acceleration of the passenger?', r'0 \quad 1A', r'0 \quad 1A', '1A')],
   **gfig(16, 0, 28, 2, 4, ylab=SL, lines=[[(0, 0), (16, 24)]]))

# SQ20 中 汽車減速、停下、倒後
sq(2, r'一輛汽車以 12 %s 沿直路向前行駛，然後勻減速，在 6 s 後停下；停定 2 s 後，汽車由靜止以 1.0 %s 的勻加速度向後倒車 4 s。取向前為正。' % (MS, MS2),
   r'A car moves forwards along a straight road at 12 %s. It then decelerates uniformly and stops after 6 s. After remaining at rest for 2 s, it reverses from rest with a uniform acceleration of 1.0 %s backwards for 4 s. Take forwards as positive.' % (MS, MS2),
   [P(3, 0, r'在下圖畫出汽車由 $t=0$ 至 $t=12$ s 的速度–時間（$v$–$t$）線圖，並標示有關數值。', r'On the grid below, sketch the velocity–time ($v$–$t$) graph of the car from $t=0$ to $t=12$ s, labelling the relevant values.',
      r'直線由 (0, 12) 降至 (6, 0) \quad 1\\6–8 s：$v=0$ \quad 1\\直線由 (8, 0) 降至 (12, $-4.0$) \quad 1',
      r'Straight line from (0, 12) down to (6, 0) \quad 1\\6–8 s: $v=0$ \quad 1\\Straight line from (8, 0) down to (12, $-4.0$) \quad 1', '3×1',
      **bfig(12, -6, 14, 1, 2)),
    P(2, 0, r'在下圖畫出汽車由 $t=0$ 至 $t=12$ s 的加速度–時間（$a$–$t$）線圖。', r'On the grid below, sketch the acceleration–time ($a$–$t$) graph of the car from $t=0$ to $t=12$ s.',
      r'0–6 s：$a=-2.0$；6–8 s：$a=0$ \quad 1\\8–12 s：$a=-1.0$ \quad 1', r'0–6 s: $a=-2.0$; 6–8 s: $a=0$ \quad 1\\8–12 s: $a=-1.0$ \quad 1', '2×1',
      **bfig(12, -3, 1, 1, 0.5, ylab=AL, yl=2)),
    P(2, 3, r'描述汽車的位移–時間（$s$–$t$）線圖在 0–6 s 及 8–12 s 的形狀。', r'Describe the shape of the displacement–time ($s$–$t$) graph of the car during 0–6 s and during 8–12 s.',
      r'0–6 s：上升的曲線，愈來愈平，在 6 s 時水平 \quad 1\\8–12 s：下降的曲線，愈來愈陡 \quad 1',
      r'0–6 s: a rising curve that gets flatter and is horizontal at 6 s \quad 1\\8–12 s: a falling curve that gets steeper \quad 1', '2×1')])

# =====================================================================
# 運動線圖 S（13 題）
# =====================================================================
T = 'graphs'

s(1, 2, 2, r'一部玩具車沿直路軌行駛，下圖是它的位移–時間（$s$–$t$）線圖。求玩具車的速度。',
  r'A toy car moves along a straight track. The figure shows its displacement–time ($s$–$t$) graph. Find the velocity of the toy car.',
  r'$v=\dfrac{25-5}{8-0}$ \quad 1M\\$=2.5$ %s \quad 1A' % MS, r'$v=\dfrac{25-5}{8-0}$ \quad 1M\\$=2.5$ %s \quad 1A' % MS,
  **gfig(8, 0, 30, 1, 5, ylab=SL, lines=[[(0, 5), (8, 25)]]))

s(1, 3, 3, r'機場的一條行李輸送帶把一個行李箱沿直線運送。行李箱的位移–時間（$s$–$t$）線圖是一條通過原點的直線，並經過 $t=20$ s、$s=15$ m 一點。求 (i) 行李箱的速度；(ii) 行李箱移動 30 m 所需的時間。',
  r'A baggage conveyor belt at an airport carries a suitcase along a straight line. The displacement–time ($s$–$t$) graph of the suitcase is a straight line through the origin passing through the point $t=20$ s, $s=15$ m. Find (i) the velocity of the suitcase; (ii) the time it takes to move 30 m.',
  r'(i) $v=\dfrac{15}{20}=0.75$ %s \quad 1M+1A\\(ii) $t=\dfrac{30}{0.75}=40$ s \quad 1A' % MS,
  r'(i) $v=\dfrac{15}{20}=0.75$ %s \quad 1M+1A\\(ii) $t=\dfrac{30}{0.75}=40$ s \quad 1A' % MS)

avs = 100 / 55
s(2, 3, 3, r'一名泳手在 50 m 長的泳池游一個來回，下圖是她的位移–時間（$s$–$t$）線圖。求她在整段 55 s 內的 (i) 平均速率；(ii) 平均速度。',
  r'A swimmer swims one length of a 50 m pool and back. The figure shows her displacement–time ($s$–$t$) graph. Find, for the whole 55 s, her (i) average speed; (ii) average velocity.',
  r'(i) 平均速率 $=\dfrac{50+50}{55}$ \quad 1M\\$=%s$ %s \quad 1A\\(ii) 回到出發點，位移為零，平均速度 $=0$ \quad 1A' % (sf(avs, 3), MS),
  r'(i) Average speed $=\dfrac{50+50}{55}$ \quad 1M\\$=%s$ %s \quad 1A\\(ii) She returns to the start, so the displacement is zero and the average velocity $=0$ \quad 1A' % (sf(avs, 3), MS),
  **gfig(60, 0, 60, 5, 5, ylab=SL, xl=1, yl=2, lines=[[(0, 0), (25, 50), (55, 0)]]))

s(2, 3, 3, r'一部手推車由靜止開始沿直軌道運動，下圖是它的位移–時間（$s$–$t$）線圖，圖中的直線是曲線在 P 點（$t=6$ s）的切線。求 (i) 手推車在 $t=6$ s 時的速度；(ii) 手推車由 $t=0$ 至 $t=6$ s 的平均速度。',
  r'A trolley starts from rest and moves along a straight track. The figure shows its displacement–time ($s$–$t$) graph. The straight line is the tangent to the curve at point P ($t=6$ s). Find (i) the velocity of the trolley at $t=6$ s; (ii) its average velocity from $t=0$ to $t=6$ s.',
  r'(i) 切線斜率 $=\dfrac{15-0}{8-3}$ \quad 1M\\$=3.0$ %s \quad 1A\\(ii) $\dfrac{9}{6}=1.5$ %s \quad 1A' % (MS, MS),
  r'(i) Slope of tangent $=\dfrac{15-0}{8-3}$ \quad 1M\\$=3.0$ %s \quad 1A\\(ii) $\dfrac{9}{6}=1.5$ %s \quad 1A' % (MS, MS),
  **gfig(8, 0, 16, 1, 1, ylab=SL, yl=2, lines=[fpts(lambda t: 0.25 * t * t, 0, 8), ([(3, 0), (8, 15)], 'thick')], marks=[(6, 9, 'P', 'below right')]))

s(2, 2, 3, r'一部電單車以 3.0 %s 沿直路行駛，在 $t=0$ 時開始加速，下圖是它的加速度–時間（$a$–$t$）線圖。求電單車在 $t=4$ s 及 $t=7$ s 時的速度。' % MS,
  r'A motorcycle travels along a straight road at 3.0 %s and starts to accelerate at $t=0$. The figure shows its acceleration–time ($a$–$t$) graph. Find the velocity of the motorcycle at $t=4$ s and at $t=7$ s.' % MS,
  r'$t=4$ s：$v=3.0+(2.0)(4)=11$ %s \quad 1A\\4–7 s 加速度為零，$t=7$ s 時 $v=11$ %s \quad 1A' % (MS, MS),
  r'$t=4$ s: $v=3.0+(2.0)(4)=11$ %s \quad 1A\\The acceleration is zero during 4–7 s, so $v=11$ %s at $t=7$ s \quad 1A' % (MS, MS),
  **gfig(8, 0, 3, 1, 0.5, ylab=AL, yl=2, lines=[[(0, 2), (4, 2)], [(4, 0), (8, 0)]]))

s(1, 2, 2, r'一個物體沿直線運動，它的速度–時間（$v$–$t$）線圖是在 $v=4.0$ %s 的水平線。物體在 $t=0$ 時位於 $s=10$ m。求物體在 $t=5.0$ s 時的位移 $s$。' % MS,
  r'An object moves along a straight line. Its velocity–time ($v$–$t$) graph is a horizontal line at $v=4.0$ %s. The object is at $s=10$ m at $t=0$. Find its displacement $s$ at $t=5.0$ s.' % MS,
  r'$s=10+(4.0)(5.0)$ \quad 1M\\$=30$ m \quad 1A', r'$s=10+(4.0)(5.0)$ \quad 1M\\$=30$ m \quad 1A')

s(2, 2, 3, r'一隻蝸牛沿直線爬行，下圖是牠的位移–時間（$s$–$t$）線圖（$s$ 以 cm 計，$t$ 以 min 計）。求蝸牛的速度，以 %s 為單位。' % MS,
  r'A snail crawls along a straight line. The figure shows its displacement–time ($s$–$t$) graph ($s$ in cm, $t$ in min). Find the velocity of the snail in %s.' % MS,
  r'$v=\dfrac{30\times10^{-2}}{5\times60}$ \quad 1M\\$=1.0\times10^{-3}$ %s \quad 1A' % MS, r'$v=\dfrac{30\times10^{-2}}{5\times60}$ \quad 1M\\$=1.0\times10^{-3}$ %s \quad 1A' % MS,
  **gfig(6, 0, 35, 1, 5, xlab=r'$t$ / min', ylab=r'$s$ / cm', lines=[[(0, 0), (5.5, 33)]]))

tm8 = 30 / (4 - 1.5)
s(3, 3, 4, r'兩部車 P 和 Q 沿同一直路向同一方向行駛，下圖是它們的位移–時間（$s$–$t$）線圖。P 在 $t=0$ 時由 $s=0$ 出發，Q 在 $t=0$ 時位於 $s=30$ m。求 P 追上 Q 的時刻及當時的位移。',
  r'Two cars P and Q travel in the same direction along a straight road. The figure shows their displacement–time ($s$–$t$) graphs. P starts from $s=0$ at $t=0$ and Q is at $s=30$ m at $t=0$. Find the time at which P catches up with Q and the displacement at that moment.',
  r'由圖：P 的速度 $=\dfrac{40}{10}=4.0$ %s，Q 的速度 $=\dfrac{45-30}{10}=1.5$ %s \quad 1M\\$4.0t=30+1.5t$，$t=%s$ s \quad 1A\\$s=4.0\times%s=%s$ m \quad 1A' % (MS, MS, g(tm8), g(tm8), g(4 * tm8)),
  r'From the graph: velocity of P $=\dfrac{40}{10}=4.0$ %s, velocity of Q $=\dfrac{45-30}{10}=1.5$ %s \quad 1M\\$4.0t=30+1.5t$, $t=%s$ s \quad 1A\\$s=4.0\times%s=%s$ m \quad 1A' % (MS, MS, g(tm8), g(tm8), g(4 * tm8)),
  **gfig(10, 0, 50, 1, 5, ylab=SL, yl=2, lines=[[(0, 0), (10, 40)], [(0, 30), (10, 45)]],
         extra=lambda X, Y: r'\node[right,inner sep=2pt] at (%.3f,%.3f) {P}; \node[right,inner sep=2pt] at (%.3f,%.3f) {Q};' % (X(10), Y(40), X(10), Y(45))))

s(2, 3, 3, r'一部玩具車沿直路軌行駛，$s$ 是它相對於路軌上一點 O 的位移，下圖是它首 5 s 的位移–時間（$s$–$t$）線圖。玩具車其後繼續以相同速度行駛。求 (i) 玩具車的速度；(ii) 玩具車經過 O 的時刻。',
  r'A toy car moves along a straight track. $s$ is its displacement from a point O on the track. The figure shows its displacement–time ($s$–$t$) graph for the first 5 s. The car then continues at the same velocity. Find (i) the velocity of the car; (ii) the time at which it passes O.',
  r'(i) $v=\dfrac{4-12}{5}=-1.6$ %s \quad 1M+1A\\(ii) $t=\dfrac{12}{1.6}=7.5$ s \quad 1A' % MS,
  r'(i) $v=\dfrac{4-12}{5}=-1.6$ %s \quad 1M+1A\\(ii) $t=\dfrac{12}{1.6}=7.5$ s \quad 1A' % MS,
  **gfig(8, 0, 14, 1, 2, ylab=SL, lines=[[(0, 12), (5, 4)]]))

s(2, 2, 3, r'一個物體在 $t=0$ 時位於 $s=+15$ m，它的速度–時間（$v$–$t$）線圖是在 $v=-2.5$ %s 的水平線。求 (i) 物體到達 $s=0$ 的時刻；(ii) 物體在 $t=8.0$ s 時的位移。' % MS,
  r'An object is at $s=+15$ m at $t=0$. Its velocity–time ($v$–$t$) graph is a horizontal line at $v=-2.5$ %s. Find (i) the time at which it reaches $s=0$; (ii) its displacement at $t=8.0$ s.' % MS,
  r'(i) $t=\dfrac{15}{2.5}=6.0$ s \quad 1A\\(ii) $s=15+(-2.5)(8.0)=-5.0$ m \quad 1A', r'(i) $t=\dfrac{15}{2.5}=6.0$ s \quad 1A\\(ii) $s=15+(-2.5)(8.0)=-5.0$ m \quad 1A')

v11 = 2.5 * 2 - 1.25 * 3
s(3, 3, 4, r'一部遙控車由靜止開始沿直線運動，下圖是它的加速度–時間（$a$–$t$）線圖。求遙控車在 $t=9$ s 時的速度，並說明它在 $t=10$ s 時的運動狀態。',
  r'A remote-controlled car starts from rest and moves along a straight line. The figure shows its acceleration–time ($a$–$t$) graph. Find the velocity of the car at $t=9$ s and state its state of motion at $t=10$ s.',
  r'$t=2$ s：$v=(2.5)(2)=5.0$ %s；2–6 s 不變 \quad 1M\\$t=9$ s：$v=5.0+(-1.25)(3)=%s$ %s \quad 1A\\$t=10$ s：$v=5.0-1.25(4)=0$，瞬時靜止 \quad 1A' % (MS, sf(v11, 3), MS),
  r'At $t=2$ s: $v=(2.5)(2)=5.0$ %s; unchanged during 2–6 s \quad 1M\\At $t=9$ s: $v=5.0+(-1.25)(3)=%s$ %s \quad 1A\\At $t=10$ s: $v=5.0-1.25(4)=0$, momentarily at rest \quad 1A' % (MS, sf(v11, 3), MS),
  **gfig(10, -1.5, 3, 1, 0.25, ylab=AL, yl=2, lines=[[(0, 2.5), (2, 2.5)], [(2, 0), (6, 0)], [(6, -1.25), (10, -1.25)]]))

s(1, 2, 2, r'一部機械人沿直線移動，下圖是它的位移–時間（$s$–$t$）線圖。(i) 機械人在 2–6 s 做甚麼？(ii) 求它在 6–8 s 的速率。',
  r'A robot moves along a straight line. The figure shows its displacement–time ($s$–$t$) graph. (i) What is the robot doing during 2–6 s? (ii) Find its speed during 6–8 s.',
  r'(i) 靜止（$s$ 不變） \quad 1A\\(ii) $\dfrac{10-4}{2}=3.0$ %s \quad 1A' % MS, r'(i) At rest ($s$ does not change) \quad 1A\\(ii) $\dfrac{10-4}{2}=3.0$ %s \quad 1A' % MS,
  **gfig(8, 0, 12, 1, 1, ylab=SL, yl=2, lines=[[(0, 0), (2, 4), (6, 4), (8, 10)]]))

s(3, 3, 4, r'一個物體由靜止開始以勻加速度沿直線運動。它的位移–時間（$s$–$t$）線圖經過 $t=3.0$ s、$s=9.0$ m 一點。求 (i) 物體在 $t=3.0$ s 時的速度；(ii) 物體在 $t=5.0$ s 時的位移。',
  r'An object starts from rest and moves along a straight line with uniform acceleration. Its displacement–time ($s$–$t$) graph passes through the point $t=3.0$ s, $s=9.0$ m. Find (i) the velocity of the object at $t=3.0$ s; (ii) its displacement at $t=5.0$ s.',
  r'(i) $s=\dfrac{(0+v)t}{2}$：$9.0=\dfrac{v(3.0)}{2}$，$v=6.0$ %s \quad 1M+1A\\(ii) $a=\dfrac{6.0}{3.0}=2.0$ %s，$s=\tfrac{1}{2}(2.0)(5.0)^2=25$ m \quad 1A' % (MS, MS2),
  r'(i) $s=\dfrac{(0+v)t}{2}$: $9.0=\dfrac{v(3.0)}{2}$, $v=6.0$ %s \quad 1M+1A\\(ii) $a=\dfrac{6.0}{3.0}=2.0$ %s, $s=\tfrac{1}{2}(2.0)(5.0)^2=25$ m \quad 1A' % (MS, MS2))

# =====================================================================
# v–t 圖面積與斜率 MC（17 題）
# =====================================================================
T = 'area'

a1 = (20 - 5) / 6
mcn(1, r'一部電單車沿直路加速，下圖是它的速度–時間（$v$–$t$）線圖。電單車的加速度是多少？',
    r'A motorcycle accelerates along a straight road. The figure shows its velocity–time ($v$–$t$) graph. What is the acceleration of the motorcycle?',
    [a1, 20 / 6, 15, 25 / 6], MS2, 'A',
    r'$a$ = 斜率 $=\dfrac{20-5}{6-0}=2.5$ %s。B 用了 $\dfrac{20}{6}$，忽略初速；C 是速度的改變；D 把初速和末速相加。' % MS2,
    r'$a$ = slope $=\dfrac{20-5}{6-0}=2.5$ %s. B uses $\dfrac{20}{6}$, ignoring the initial velocity; C is the change in velocity; D adds the initial and final velocities.' % MS2,
    **gfig(7, 0, 24, 1, 2, ylab=VL, yl=2, lines=[[(0, 5), (6, 20)]]))

mcn(1, r'一部滑板車沿直路行駛，下圖是它的速度–時間（$v$–$t$）線圖。滑板車由 $t=0$ 至 $t=8$ s 移動了多遠？',
    r'A scooter moves along a straight road. The figure shows its velocity–time ($v$–$t$) graph. How far does the scooter travel from $t=0$ to $t=8$ s?',
    [9 + 30, 48, 30, 9], 'm', 'B',
    r'距離 = 線下面積 $=\tfrac{1}{2}(3)(6)+(5)(6)=9+30=39$ m。A 用了 $6\times8$（把加速段當作勻速）；C 只計長方形；D 只計三角形。',
    r'Distance = area under the graph $=\tfrac{1}{2}(3)(6)+(5)(6)=9+30=39$ m. A uses $6\times8$ (treating the first stage as uniform); C counts only the rectangle; D counts only the triangle.',
    **gfig(8, 0, 8, 1, 1, ylab=VL, yl=2, lines=[[(0, 0), (3, 6), (8, 6)]]))

mcn(2, r'一輛汽車沿直路剎車，下圖是它的速度–時間（$v$–$t$）線圖。汽車在這 3 s 內的加速度是多少？',
    r'A car brakes along a straight road. The figure shows its velocity–time ($v$–$t$) graph. What is the acceleration of the car during these 3 s?',
    [-4.0, 4.0, -16 / 3, -4 / 3], MS2, 'C',
    r'$a=\dfrac{4-16}{3}=-4.0$ %s，負號表示加速度與運動方向相反（減速）。A 漏了負號；B 用了 $-\dfrac{16}{3}$（以為末速為零）；D 只用了末速 4 除以 3 s（$-\dfrac{4}{3}$），忽略了初速。' % MS2,
    r'$a=\dfrac{4-16}{3}=-4.0$ %s; the negative sign shows that the acceleration is opposite to the motion (slowing down). A omits the sign; B uses $-\dfrac{16}{3}$ (as if the final velocity were zero); D divides only the final velocity 4 by 3 s ($-\dfrac{4}{3}$), ignoring the initial velocity.' % MS2,
    **gfig(4, 0, 18, 0.5, 2, ylab=VL, xl=2, yl=2, lines=[[(0, 16), (3, 4)]]))

mcn(2, r'一部遙控車沿直軌道運動，下圖是它的速度–時間（$v$–$t$）線圖。遙控車由 $t=0$ 至 $t=6$ s 的位移是多少？',
    r'A remote-controlled car moves along a straight track. The figure shows its velocity–time ($v$–$t$) graph. What is the displacement of the car from $t=0$ to $t=6$ s?',
    [20 - 6, 26, 20, 2], 'm', 'D',
    r'軸上方面積 $=(5)(4)=20$ m，軸下方面積 $=(3)(2)=6$ m（反方向）。位移 $=20-6=14$ m。A 是總距離 $20+6$；B 漏了後退的一段；C 用了 $5-3$。',
    r'Area above the axis $=(5)(4)=20$ m; area below $=(3)(2)=6$ m (opposite direction). Displacement $=20-6=14$ m. A is the total distance $20+6$; B ignores the backward motion; C uses $5-3$.',
    **gfig(7, -4, 6, 1, 1, ylab=VL, yl=2, lines=[[(0, 5), (4, 5)], [(4, -3), (6, -3)]]))
Q[-1]['opts'] = ['26 m', '20 m', '2.0 m', '14 m']
CHECK[-1] = (Q[-1]['opts'], '14 m', 'D')

mcn(2, r'一部小巴在兩個站之間沿直路行駛，下圖是它的速度–時間（$v$–$t$）線圖。小巴由 $t=0$ 至 $t=6$ s 的平均速度是多少？',
    r'A minibus travels along a straight road between two stops. The figure shows its velocity–time ($v$–$t$) graph. What is the average velocity of the minibus from $t=0$ to $t=6$ s?',
    [45 / 6, 5.0, 10, 9.0], MS, 'A',
    r'位移 = 面積 $=\tfrac{1}{2}(2)(10)+(3)(10)+\tfrac{1}{2}(1)(10)=45$ m；平均速度 $=\dfrac{45}{6}=7.5$ %s。B 把最高與最低速度平均；C 是最高速度；D 把 45 除以 5。' % MS,
    r'Displacement = area $=\tfrac{1}{2}(2)(10)+(3)(10)+\tfrac{1}{2}(1)(10)=45$ m; average velocity $=\dfrac{45}{6}=7.5$ %s. B averages the highest and lowest velocities; C is the maximum velocity; D divides 45 by 5.' % MS,
    **gfig(6, 0, 12, 1, 2, ylab=VL, lines=[[(0, 0), (2, 10), (5, 10), (6, 0)]]))

mst(2, r'下列哪些關於速度–時間（$v$–$t$）線圖的陳述是正確的？\\(1) 由 $t_1$ 至 $t_2$ 的線下面積等於物體在這段時間內的位移。\\(2) 若線圖在時間軸下方，物體必定在減速。\\(3) 線圖上某點的切線斜率等於物體在該時刻的加速度。',
    r'Which of the following statements about velocity–time ($v$–$t$) graphs are correct?\\(1) The area under the graph from $t_1$ to $t_2$ equals the displacement of the object during that time.\\(2) If the graph lies below the time axis, the object must be slowing down.\\(3) The slope of the tangent at a point on the graph equals the acceleration of the object at that instant.',
    '13', ['1', '3', '123'], 'B',
    r'(1)、(3) 是 $v$–$t$ 圖面積和斜率的意義。(2) 錯：線圖在軸下方只表示物體向負方向運動；若 $v$ 的大小在增加，物體正在加速。',
    r'(1) and (3) are the meanings of the area and slope of a $v$–$t$ graph. (2) is wrong: a graph below the axis only means motion in the negative direction; if the magnitude of $v$ is increasing, the object is speeding up.')

mcn(2, r'一部汽車由靜止起步，下圖是它的速度–時間（$v$–$t$）線圖，圖中的直線是曲線在 P 點（$t=4$ s）的切線。汽車在 $t=4$ s 時的加速度是多少？',
    r'A car starts from rest. The figure shows its velocity–time ($v$–$t$) graph. The straight line is the tangent to the curve at point P ($t=4$ s). What is the acceleration of the car at $t=4$ s?',
    [2.0, 4.0, 16, 20 / 6], MS2, 'C',
    r'加速度 = 切線斜率 $=\dfrac{20-8}{6-0}=2.0$ %s。A 用了 $\dfrac{v}{t}=\dfrac{16}{4}$（0–4 s 的平均加速度）；B 是 P 點的速度；D 用了切線末端的 $\dfrac{20}{6}$。' % MS2,
    r'Acceleration = slope of the tangent $=\dfrac{20-8}{6-0}=2.0$ %s. A uses $\dfrac{v}{t}=\dfrac{16}{4}$ (the average acceleration over 0–4 s); B is the velocity at P; D uses $\dfrac{20}{6}$ from the end of the tangent.' % MS2,
    **gfig(6, 0, 22, 1, 2, ylab=VL, yl=2, lines=[fpts(lambda t: 8 * math.sqrt(t), 0, 6, 80), ([(0, 8), (6, 20)], 'thick')], marks=[(4, 16, 'P', 'below right')]))

mc(2, r'兩部車 X 和 Y 在 $t=0$ 時並排，沿同一直路向同一方向行駛，下圖是它們的速度–時間（$v$–$t$）線圖。在 Y 追上 X 之前，兩車相距最遠的時刻是',
   r'Two cars X and Y are side by side at $t=0$ and travel in the same direction along a straight road. The figure shows their velocity–time ($v$–$t$) graphs. Before Y catches up with X, the two cars are farthest apart at',
   '$t=5$ s', ['$t=2.5$ s', '$t=10$ s', '$t=7.5$ s'], 'D',
   r'$t<5$ s 時 X 較快，距離一直增加；$t>5$ s 後 Y 較快，距離開始縮小。所以兩線相交（速度相同）的 $t=5$ s 時相距最遠。B 是兩者面積相等、Y 追上 X 的時刻；A 時兩車距離仍在增加，C 時距離已在縮小，都不是最遠。',
   r'For $t<5$ s, X is faster so the separation increases; after $t=5$ s, Y is faster so the separation decreases. Hence they are farthest apart when the lines cross (equal velocities) at $t=5$ s. B is when the areas are equal, i.e. when Y catches up; at A the separation is still increasing and at C it is already decreasing, so neither is the farthest.',
   **gfig(10, 0, 20, 1, 2, ylab=VL, yl=2, lines=[[(0, 10), (10, 10)], [(0, 0), (10, 20)]],
          extra=lambda X, Y: r'\node[above,inner sep=2pt] at (%.3f,%.3f) {X}; \node[left,inner sep=3pt] at (%.3f,%.3f) {Y};' % (X(1), Y(10), X(9), Y(18))))

mcn(3, r'一列火車由甲站靜止開出，先勻加速，然後立即勻減速，剛好在 1.2 km 外的乙站停下。火車的最高速率是 20 %s。火車由甲站到乙站需時多少？' % MS,
    r'A train starts from rest at station X, accelerates uniformly and then immediately decelerates uniformly, stopping exactly at station Y 1.2 km away. The maximum speed of the train is 20 %s. How long does the train take to travel from X to Y?' % MS,
    [2 * 1200 / 20, 60, 240, 30], 's', 'A',
    r'$v$–$t$ 圖是一個三角形：$\tfrac{1}{2}(T)(20)=1200$，$T=120$ s。不需知道加速段和減速段各佔多少時間。B 漏了 $\tfrac{1}{2}$；C 多乘了 2；D 是 $\dfrac{1200}{2\times20}$。',
    r'The $v$–$t$ graph is a triangle: $\tfrac{1}{2}(T)(20)=1200$, $T=120$ s. The separate durations of acceleration and deceleration are not needed. B omits the $\tfrac{1}{2}$; C has an extra factor of 2; D is $\dfrac{1200}{2\times20}$.',
    n=3)
Q[-1]['opts'] = ['120 s', '60.0 s', '240 s', '30.0 s']
CHECK[-1] = (Q[-1]['opts'], '120 s', 'A')

mcn(3, r'一部手推車由靜止開始沿直軌道勻加速，然後勻減速至靜止，全程需時 10 s，共移動 40 m。手推車的最高速率是多少？',
    r'A trolley starts from rest, accelerates uniformly along a straight track and then decelerates uniformly to rest. The whole journey takes 10 s and covers 40 m. What is the maximum speed of the trolley?',
    [2 * 40 / 10, 4.0, 16, 2.0], MS, 'B',
    r'$v$–$t$ 圖是三角形，面積 $=\tfrac{1}{2}(10)v_\text{max}=40$，$v_\text{max}=8.0$ %s（與兩段時間如何分配無關）。A 是平均速率；C、D 分別多乘或多除了 2。' % MS,
    r'The $v$–$t$ graph is a triangle: area $=\tfrac{1}{2}(10)v_\text{max}=40$, so $v_\text{max}=8.0$ %s (independent of how the time is split). A is the average speed; C and D have an extra factor of 2 or $\tfrac{1}{2}$.' % MS)
Q[-1]['opts'] = ['4.0 ' + MS, '8.0 ' + MS, '16 ' + MS, '2.0 ' + MS]
CHECK[-1] = (Q[-1]['opts'], '8.0 ' + MS, 'B')

mcn(1, r'一部升降機由地下向上運動，下圖是它的速度–時間（$v$–$t$）線圖。升降機在這 15 s 內上升了多少？',
    r'A lift moves upwards from the ground floor. The figure shows its velocity–time ($v$–$t$) graph. How high does the lift rise in these 15 s?',
    [3 + 30 + 4.5, 45, 30, 33], 'm', 'C',
    r'面積 $=\tfrac{1}{2}(2)(3)+(10)(3)+\tfrac{1}{2}(3)(3)=3+30+4.5=37.5$ m。A 用了 $3\times15$；B 只計長方形；D 漏了最後的三角形。',
    r'Area $=\tfrac{1}{2}(2)(3)+(10)(3)+\tfrac{1}{2}(3)(3)=3+30+4.5=37.5$ m. A uses $3\times15$; B counts only the rectangle; D omits the last triangle.',
    n=3, **gfig(15, 0, 4, 1, 0.5, ylab=VL, yl=2, lines=[[(0, 0), (2, 3), (12, 3), (15, 0)]]))
Q[-1]['opts'] = ['45.0 m', '30.0 m', '37.5 m', '33.0 m']
CHECK[-1] = (Q[-1]['opts'], '37.5 m', 'C')

mc(2, r'一列火車沿直路軌行駛，下圖是它的速度–時間（$v$–$t$）線圖，速度以 km h$^{-1}$ 為單位，時間以 min 為單位。火車在 $t=1$ min 至 $t=6$ min 之間移動了多遠？',
   r'A train travels along a straight track. The figure shows its velocity–time ($v$–$t$) graph, with velocity in km h$^{-1}$ and time in min. How far does the train travel between $t=1$ min and $t=6$ min?',
   '6.0 km', ['360 km', '1.2 km', '100 m'], 'D',
   r'72 km h$^{-1}$ $=20$ %s，5 min $=300$ s；距離 $=20\times300=6000$ m $=6.0$ km（或 $72\times\dfrac{5}{60}=6.0$ km）。A 直接把 72 乘 5；B 把 72 除以 60；C 把 72 km h$^{-1}$ 換成 20 %s 但忘記把 min 換成 s。' % (MS, MS),
   r'72 km h$^{-1}$ $=20$ %s and 5 min $=300$ s; distance $=20\times300=6000$ m $=6.0$ km (or $72\times\dfrac{5}{60}=6.0$ km). A multiplies 72 by 5 directly; B divides 72 by 60; C converts to 20 %s but forgets to change min into s.' % (MS, MS),
   **gfig(7, 0, 84, 1, 6, xlab=r'$t$ / min', ylab=r'$v$ / km h$^{-1}$', yl=2, lines=[[(0, 0), (1, 72), (6, 72), (7, 0)]]))

mc(2, r'四個物體 P、Q、R、S 在 $t=0$ 時由同一點出發，沿同一直線運動，下圖是它們的速度–時間（$v$–$t$）線圖。由 $t=0$ 至 $t=4$ s，哪一個物體的位移最大？',
   r'Four objects P, Q, R and S start from the same point at $t=0$ and move along the same straight line. The figure shows their velocity–time ($v$–$t$) graphs. From $t=0$ to $t=4$ s, which object has the greatest displacement?',
   'S', ['P', 'Q', 'R'], 'A',
   r'位移 = 面積：P $=5\times4=20$ m；Q $=\tfrac{1}{2}(4)(12)=24$ m；R $=\tfrac{1}{2}(2)(12)=12$ m；S $=\tfrac{1}{2}(4+10)(4)=28$ m。S 最大。Q 的最終速度最高，但面積不是最大。',
   r'Displacement = area: P $=5\times4=20$ m; Q $=\tfrac{1}{2}(4)(12)=24$ m; R $=\tfrac{1}{2}(2)(12)=12$ m; S $=\tfrac{1}{2}(4+10)(4)=28$ m. S is the greatest. Q has the highest final velocity but not the largest area.',
   **gfig(4, 0, 14, 0.5, 1, xl=2, ylab=VL, yl=2, lines=[[(0, 5), (4, 5)], [(0, 0), (4, 12)], [(0, 12), (2, 0), (4, 0)], [(0, 4), (4, 10)]],
          extra=lambda X, Y: r'\node[right,inner sep=2pt] at (%.3f,%.3f) {P}; \node[right,inner sep=2pt] at (%.3f,%.3f) {Q}; \node[above right,inner sep=1pt] at (%.3f,%.3f) {R}; \node[right,inner sep=2pt] at (%.3f,%.3f) {S};' % (X(4), Y(5), X(4), Y(12), X(0.9), Y(7), X(4), Y(10))))

mc(1, r'一個物體沿直線運動，它的速度–時間（$v$–$t$）線圖在時間軸上方，而且是一條斜率為負的直線。物體正',
   r'An object moves along a straight line. Its velocity–time ($v$–$t$) graph lies above the time axis and is a straight line with a negative slope. The object is',
   ('向正方向運動並在減速。', 'moving in the positive direction and slowing down.'),
   [('向負方向運動並在加速。', 'moving in the negative direction and speeding up.'),
    ('向正方向運動並在加速。', 'moving in the positive direction and speeding up.'),
    ('向負方向運動並在減速。', 'moving in the negative direction and slowing down.')], 'B',
   r'線圖在軸上方：$v>0$，向正方向運動；斜率為負：$v$ 的數值減少，所以正在減速。A、D 把負斜率誤當作負速度；C 把負斜率誤當作加速。',
   r'Above the axis: $v>0$, so it moves in the positive direction; negative slope: the value of $v$ decreases, so it is slowing down. A and D mistake a negative slope for a negative velocity; C mistakes a negative slope for speeding up.')

mcn(2, r'一個物體沿直線運動，下圖是它的速度–時間（$v$–$t$）線圖。物體由 $t=0$ 至 $t=6$ s 移動的距離是多少？',
    r'An object moves along a straight line. The figure shows its velocity–time ($v$–$t$) graph. What distance does the object travel from $t=0$ to $t=6$ s?',
    [12 + 3, 9, 18, 12], 'm', 'C',
    r'線圖在 $t=4$ s 穿過時間軸。軸上方面積 $=\tfrac{1}{2}(4)(6)=12$ m，軸下方面積 $=\tfrac{1}{2}(2)(3)=3$ m。距離 $=12+3=15$ m。A 是位移 $12-3$；B 把整個圖當作一個三角形 $\tfrac{1}{2}(6)(6)$；D 只計軸上方。',
    r'The graph crosses the time axis at $t=4$ s. Area above the axis $=\tfrac{1}{2}(4)(6)=12$ m; area below $=\tfrac{1}{2}(2)(3)=3$ m. Distance $=12+3=15$ m. A is the displacement $12-3$; B treats the whole graph as one triangle $\tfrac{1}{2}(6)(6)$; D counts only the part above the axis.',
    **gfig(6, -4, 7, 1, 1, ylab=VL, yl=2, lines=[[(0, 6), (6, -3)]]))
Q[-1]['opts'] = ['9.0 m', '18 m', '15 m', '12 m']
CHECK[-1] = (Q[-1]['opts'], '15 m', 'C')

mc(3, r'一部汽車以勻減速度剎車，由速率 $u$ 減速至靜止，需時 $T$。汽車在首 $\dfrac{T}{2}$ 內移動的距離與在後 $\dfrac{T}{2}$ 內移動的距離之比是多少？',
   r'A car brakes with uniform deceleration from speed $u$ to rest in time $T$. What is the ratio of the distance travelled in the first $\dfrac{T}{2}$ to that travelled in the last $\dfrac{T}{2}$?',
   '3 : 1', ['1 : 1', '2 : 1', '1 : 3'], 'D',
   r'$v$–$t$ 圖是由 $(0,u)$ 到 $(T,0)$ 的直線，$t=\dfrac{T}{2}$ 時 $v=\dfrac{u}{2}$。首半段是梯形：$\tfrac{1}{2}(u+\tfrac{u}{2})\tfrac{T}{2}=\tfrac{3uT}{8}$；後半段是三角形：$\tfrac{1}{2}(\tfrac{u}{2})\tfrac{T}{2}=\tfrac{uT}{8}$。比為 $3:1$。C 把次序倒轉；A 以為時間相同距離就相同；B 誤以為距離比等於兩段開始時的速度比 $u:\tfrac{u}{2}$。',
   r'The $v$–$t$ graph is a straight line from $(0,u)$ to $(T,0)$; at $t=\dfrac{T}{2}$, $v=\dfrac{u}{2}$. First half: trapezium $\tfrac{1}{2}(u+\tfrac{u}{2})\tfrac{T}{2}=\tfrac{3uT}{8}$; second half: triangle $\tfrac{1}{2}(\tfrac{u}{2})\tfrac{T}{2}=\tfrac{uT}{8}$. Ratio $3:1$. C reverses the order; A assumes equal times give equal distances; B wrongly takes the ratio of the velocities at the start of each half, $u:\tfrac{u}{2}$.')

mcn(2, r'一個球以 8.0 %s 沿一個光滑斜面向上滾動，它的加速度是沿斜面向下 2.0 %s。取沿斜面向上為正。由 $v$–$t$ 線圖可知，球在何時回到出發點？' % (MS, MS2),
    r'A ball rolls up a smooth slope at 8.0 %s. Its acceleration is 2.0 %s down the slope. Take up the slope as positive. Using its $v$–$t$ graph, at what time does the ball return to its starting point?' % (MS, MS2),
    [8.0, 4.0, 16, 0.25], 's', 'A',
    r'$v$–$t$ 圖是由 $(0, 8.0)$ 開始、斜率 $-2.0$ 的直線，在 $t=4.0$ s 穿過時間軸。回到出發點即總位移為零：軸下方面積要等於軸上方面積，兩個三角形全等，所以 $t=8.0$ s。B 是到達最高點的時刻；C 多乘了 2；D 把到達最高點的時間 $\dfrac{u}{a}$ 倒轉成 $\dfrac{2.0}{8.0}$。',
    r'The $v$–$t$ graph is a straight line from $(0, 8.0)$ with slope $-2.0$, crossing the time axis at $t=4.0$ s. Returning to the start means zero total displacement: the area below the axis must equal that above, and the two triangles are congruent, so $t=8.0$ s. B is when the ball reaches its highest point; C has an extra factor of 2; D inverts the time to the top, $\dfrac{u}{a}$, giving $\dfrac{2.0}{8.0}$.' )
Q[-1]['opts'] = ['8.0 s', '4.0 s', '16 s', '0.25 s']
CHECK[-1] = (Q[-1]['opts'], '8.0 s', 'A')

# =====================================================================
# v–t 圖面積與斜率 SQ（10 題）
# =====================================================================
T = 'area'

sq(1, r'一部巴士由車站開出，沿直路駛往下一個車站，下圖是它的速度–時間（$v$–$t$）線圖。',
   r'A bus leaves a stop and travels along a straight road to the next stop. The figure shows its velocity–time ($v$–$t$) graph.',
   [P(2, 2, r'求巴士在首 5 s 的加速度。', r'Find the acceleration of the bus during the first 5 s.',
      r'$a=\dfrac{10-0}{5}$ \quad 1M\\$=2.0$ %s \quad 1A' % MS2, r'$a=\dfrac{10-0}{5}$ \quad 1M\\$=2.0$ %s \quad 1A' % MS2, '1M+1A'),
    P(2, 3, r'求兩個車站之間的距離。', r'Find the distance between the two stops.',
      r'面積 $=\tfrac{1}{2}(5)(10)+(20)(10)+\tfrac{1}{2}(5)(10)$ \quad 1M\\$=250$ m \quad 1A', r'Area $=\tfrac{1}{2}(5)(10)+(20)(10)+\tfrac{1}{2}(5)(10)$ \quad 1M\\$=250$ m \quad 1A', '1M+1A'),
    P(1, 2, r'求巴士在全程的平均速率。', r'Find the average speed of the bus for the whole journey.',
      r'$\dfrac{250}{30}=%s$ %s \quad 1A' % (sf(250 / 30, 3), MS), r'$\dfrac{250}{30}=%s$ %s \quad 1A' % (sf(250 / 30, 3), MS), '1A')],
   **gfig(30, 0, 12, 2.5, 2, ylab=VL, xl=2, lines=[[(0, 0), (5, 10), (25, 10), (30, 0)]]))

# SA2 難 警車追車
sq(3, r'一輛汽車以 15 %s 的勻速駛過停在路旁的警車。在汽車經過的一刻（$t=0$），警車由靜止以 2.5 %s 的勻加速度追趕，直至速率達 25 %s，之後保持勻速。下圖是兩車的速度–時間（$v$–$t$）線圖。' % (MS, MS2, MS),
   r'A car passes a stationary police car at a uniform speed of 15 %s. At the moment the car passes ($t=0$), the police car starts from rest and chases it with a uniform acceleration of 2.5 %s until its speed reaches 25 %s, after which it moves at uniform speed. The figure shows the velocity–time ($v$–$t$) graphs of both vehicles.' % (MS, MS2, MS),
   [P(1, 2, r'兩車在何時速率相同？', r'At what time do the two vehicles have the same speed?',
      r'$2.5t=15$，$t=6.0$ s \quad 1A', r'$2.5t=15$, $t=6.0$ s \quad 1A', '1A'),
    P(2, 3, r'求兩車在 $t=6.0$ s 時的距離。', r'Find the separation of the two vehicles at $t=6.0$ s.',
      r'汽車：$15\times6.0=90$ m；警車：$\tfrac{1}{2}(6.0)(15)=45$ m \quad 1M\\距離 $=45$ m \quad 1A', r'Car: $15\times6.0=90$ m; police car: $\tfrac{1}{2}(6.0)(15)=45$ m \quad 1M\\Separation $=45$ m \quad 1A', '1M+1A'),
    P(3, 4, r'求警車追上汽車的時刻。', r'Find the time at which the police car catches up with the car.',
      r'$t=10$ s 時：汽車 150 m，警車 $\tfrac{1}{2}(10)(25)=125$ m，未追上 \quad 1M\\$125+25(t-10)=15t$ \quad 1M\\$t=12.5$ s \quad 1A',
      r'At $t=10$ s: car 150 m, police car $\tfrac{1}{2}(10)(25)=125$ m, not yet caught up \quad 1M\\$125+25(t-10)=15t$ \quad 1M\\$t=12.5$ s \quad 1A', '2M+1A')],
   **gfig(14, 0, 30, 1, 2.5, ylab=VL, xl=2, yl=2, lines=[[(0, 15), (14, 15)], [(0, 0), (10, 25), (14, 25)]],
          extra=lambda X, Y: r'\node[below,inner sep=3pt] at (%.3f,%.3f) {X}; \node[above,inner sep=3pt] at (%.3f,%.3f) {Y};' % (X(13), Y(15), X(12), Y(25))),
   zh_after=r'（X：汽車；Y：警車）', en_after=r'(X: the car; Y: the police car)')

# SA3 中 升降機上落
sq(2, r'一部升降機由地面向上運動，停下一會後再向下運動。取向上為正，下圖是它的速度–時間（$v$–$t$）線圖。',
   r'A lift moves up from the ground floor, stops for a while and then moves down. Taking upwards as positive, the figure shows its velocity–time ($v$–$t$) graph.',
   [P(2, 3, r'求升降機到達的最大高度。', r'Find the maximum height reached by the lift.',
      r'面積 $=\tfrac{1}{2}(2)(2)+(6)(2)+\tfrac{1}{2}(2)(2)$ \quad 1M\\$=16$ m \quad 1A', r'Area $=\tfrac{1}{2}(2)(2)+(6)(2)+\tfrac{1}{2}(2)(2)$ \quad 1M\\$=16$ m \quad 1A', '1M+1A'),
    P(2, 3, r'求升降機在 $t=18$ s 時的高度。', r'Find the height of the lift at $t=18$ s.',
      r'向下位移 $=\tfrac{1}{2}(2)(2)+(4)(2)=10$ m \quad 1M\\高度 $=16-10=6$ m \quad 1A', r'Downward displacement $=\tfrac{1}{2}(2)(2)+(4)(2)=10$ m \quad 1M\\Height $=16-10=6$ m \quad 1A', '1M+1A'),
    P(1, 2, r'求升降機由 $t=0$ 至 $t=18$ s 移動的總距離。', r'Find the total distance travelled by the lift from $t=0$ to $t=18$ s.',
      r'$16+10=26$ m \quad 1A', r'$16+10=26$ m \quad 1A', '1A')],
   **gfig(18, -3, 3, 1, 1, ylab=VL, xl=2, lines=[[(0, 0), (2, 2), (8, 2), (10, 0), (12, 0), (14, -2), (18, -2)]]))

# SA4 中 單車剎車
sq(2, r'一名單車手以 8.0 %s 沿直路行駛，看見前方有障礙物後，經過 0.60 s 的反應時間才剎車，單車其後勻減速至停下。下圖是單車由單車手看見障礙物起的速度–時間（$v$–$t$）線圖。' % MS,
   r'A cyclist rides along a straight road at 8.0 %s. On seeing an obstacle ahead, he brakes after a reaction time of 0.60 s, and the bicycle then decelerates uniformly to rest. The figure shows the velocity–time ($v$–$t$) graph of the bicycle from the moment he sees the obstacle.' % MS,
   [P(2, 3, r'求單車剎車時的減速度。', r'Find the deceleration of the bicycle while braking.',
      r'$a=\dfrac{0-8.0}{2.6-0.6}$ \quad 1M\\$=-4.0$ %s，減速度為 4.0 %s \quad 1A' % (MS2, MS2), r'$a=\dfrac{0-8.0}{2.6-0.6}$ \quad 1M\\$=-4.0$ %s, so the deceleration is 4.0 %s \quad 1A' % (MS2, MS2), '1M+1A'),
    P(3, 4, r'求單車由單車手看見障礙物至停下所移動的距離。', r'Find the distance travelled by the bicycle from the moment the cyclist sees the obstacle until it stops.',
      r'反應距離 $=8.0\times0.60=4.8$ m \quad 1M\\剎車距離 $=\tfrac{1}{2}(2.0)(8.0)=8.0$ m \quad 1M\\總距離 $=12.8$ m \quad 1A',
      r'Thinking distance $=8.0\times0.60=4.8$ m \quad 1M\\Braking distance $=\tfrac{1}{2}(2.0)(8.0)=8.0$ m \quad 1M\\Total $=12.8$ m \quad 1A', '2M+1A'),
    P(1, 2, r'若單車手的反應時間較長，$v$–$t$ 線圖會有何改變？', r'If the reaction time of the cyclist were longer, how would the $v$–$t$ graph change?',
      r'水平部分較長（斜線部分斜率不變，整條斜線向右移） \quad 1', r'The horizontal part would be longer (the sloping part keeps the same slope and shifts to the right) \quad 1', '1')],
   **gfig(3, 0, 10, 0.2, 1, ylab=VL, xl=5, yl=2, lines=[[(0, 8), (0.6, 8), (2.6, 0)]]))

# SA5 難 數格估算面積
area5 = 12 * (6 + 3 * math.exp(-2) - 3)
sq(3, r'一部電動車由靜止起步，沿直路行駛，下圖是它首 6 s 的速度–時間（$v$–$t$）線圖。圖中的直線是曲線在 $t=0$ 的切線。',
   r'An electric car starts from rest and travels along a straight road. The figure shows its velocity–time ($v$–$t$) graph for the first 6 s. The straight line is the tangent to the curve at $t=0$.',
   [P(2, 3, r'求電動車起步一刻的加速度。', r'Find the acceleration of the car at the moment it starts.',
      r'切線斜率 $=\dfrac{12-0}{3-0}$ \quad 1M\\$=4.0$ %s \quad 1A' % MS2, r'Slope of tangent $=\dfrac{12-0}{3-0}$ \quad 1M\\$=4.0$ %s \quad 1A' % MS2, '1M+1A'),
    P(1, 2, r'電動車的加速度如何隨時間改變？', r'How does the acceleration of the car change with time?',
      r'曲線愈來愈平，加速度逐漸減少 \quad 1', r'The curve gets flatter, so the acceleration decreases gradually \quad 1', '1'),
    P(3, 4, r'用數方格的方法估算電動車在首 6 s 內移動的距離。', r'By counting squares, estimate the distance travelled by the car in the first 6 s.',
      r'每格代表 $0.5\times1=0.5$ m \quad 1M\\曲線下約有 %d 格（接受 78–86 格） \quad 1M\\距離約 %s m（接受 39–43 m） \quad 1A' % (round(area5 / 0.5), sf(area5, 2)),
      r'Each square represents $0.5\times1=0.5$ m \quad 1M\\About %d squares under the curve (accept 78–86) \quad 1M\\Distance $\approx$ %s m (accept 39–43 m) \quad 1A' % (round(area5 / 0.5), sf(area5, 2)), '2M+1A')],
   **gfig(6, 0, 14, 0.5, 1, ylab=VL, xl=2, yl=2, lines=[fpts(lambda t: 12 * (1 - math.exp(-t / 3)), 0, 6, 80), ([(0, 0), (3, 12)], 'thick')]))

# SA6 中 玩具車 v–t（含反方向）
d6 = 0.5 * 3 * 6 + 4 * 6 + 0.5 * 3 * 6 - 0.5 * 1 * 2
sq(2, r'一部玩具車沿直軌道運動，下圖是它的速度–時間（$v$–$t$）線圖。',
   r'A toy car moves along a straight track. The figure shows its velocity–time ($v$–$t$) graph.',
   [P(2, 3, r'求玩具車在 0–3 s 及 7–11 s 的加速度。', r'Find the acceleration of the toy car during 0–3 s and during 7–11 s.',
      r'0–3 s：$\dfrac{6}{3}=2.0$ %s \quad 1A\\7–11 s：$\dfrac{-2-6}{4}=-2.0$ %s \quad 1A' % (MS2, MS2), r'0–3 s: $\dfrac{6}{3}=2.0$ %s \quad 1A\\7–11 s: $\dfrac{-2-6}{4}=-2.0$ %s \quad 1A' % (MS2, MS2), '1A+1A'),
    P(3, 4, r'求玩具車在 $t=11$ s 時的位移。', r'Find the displacement of the toy car at $t=11$ s.',
      r'軸上方面積 $=9+24+9=42$ m \quad 1M\\軸下方面積 $=\tfrac{1}{2}(1)(2)=1$ m \quad 1M\\位移 $=42-1=%s$ m \quad 1A' % g(d6),
      r'Area above the axis $=9+24+9=42$ m \quad 1M\\Area below the axis $=\tfrac{1}{2}(1)(2)=1$ m \quad 1M\\Displacement $=42-1=%s$ m \quad 1A' % g(d6), '2M+1A'),
    P(1, 2, r'求玩具車由 $t=0$ 至 $t=11$ s 的平均速度。', r'Find the average velocity of the toy car from $t=0$ to $t=11$ s.',
      r'$\dfrac{41}{11}=%s$ %s \quad 1A' % (sf(d6 / 11, 3), MS), r'$\dfrac{41}{11}=%s$ %s \quad 1A' % (sf(d6 / 11, 3), MS), '1A')],
   **gfig(11, -3, 7, 1, 1, ylab=VL, yl=2, lines=[[(0, 0), (3, 6), (7, 6), (11, -2)]]))

# SA7 中 100 m 短跑
v7 = 100 / 9
sq(2, r'一名短跑手跑 100 m。他由靜止開始勻加速 4.0 s 達到最高速率 $v_\text{max}$，之後以 $v_\text{max}$ 勻速跑到終點，全程需時 11.0 s。',
   r'A sprinter runs 100 m. Starting from rest, he accelerates uniformly for 4.0 s to his maximum speed $v_\text{max}$, and then runs at $v_\text{max}$ to the finish. The whole race takes 11.0 s.',
   [P(2, 0, r'在下圖畫出短跑手的速度–時間（$v$–$t$）線圖的形狀（毋須標示 $v_\text{max}$ 的數值）。', r'On the axes below, sketch the shape of the velocity–time ($v$–$t$) graph of the sprinter (the value of $v_\text{max}$ need not be shown).',
      r'由原點直線上升至 $t=4.0$ s \quad 1\\之後水平至 $t=11.0$ s \quad 1', r'Straight line rising from the origin until $t=4.0$ s \quad 1\\then horizontal until $t=11.0$ s \quad 1', '2×1',
      **bfig(12, 0, 6, 1, 1, ylab=r'$v$', yl=10)),
    P(3, 4, r'求 $v_\text{max}$。', r'Find $v_\text{max}$.',
      r'面積 $=\tfrac{1}{2}(4.0)v_\text{max}+(7.0)v_\text{max}=100$ \quad 1M\\$9.0v_\text{max}=100$ \quad 1M\\$v_\text{max}=%s$ %s \quad 1A' % (sf(v7, 3), MS),
      r'Area $=\tfrac{1}{2}(4.0)v_\text{max}+(7.0)v_\text{max}=100$ \quad 1M\\$9.0v_\text{max}=100$ \quad 1M\\$v_\text{max}=%s$ %s \quad 1A' % (sf(v7, 3), MS), '2M+1A'),
    P(2, 2, r'求短跑手在首 4.0 s 的加速度。', r'Find the acceleration of the sprinter in the first 4.0 s.',
      r'$a=\dfrac{%s}{4.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v7, 3), sf(v7 / 4, 3), MS2), r'$a=\dfrac{%s}{4.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v7, 3), sf(v7 / 4, 3), MS2), '1M+1A')])

# SA8 中 斜面上的手推車
sq(2, r'一部手推車沿一個光滑斜面向上推出，然後滾回。取沿斜面向上為正，下圖是手推車被放手後的速度–時間（$v$–$t$）線圖。',
   r'A trolley is pushed up a smooth slope and then rolls back. Taking up the slope as positive, the figure shows the velocity–time ($v$–$t$) graph of the trolley after release.',
   [P(2, 2, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
      r'$a=\dfrac{-2.4-2.4}{4.0}$ \quad 1M\\$=-1.2$ %s \quad 1A' % MS2, r'$a=\dfrac{-2.4-2.4}{4.0}$ \quad 1M\\$=-1.2$ %s \quad 1A' % MS2, '1M+1A'),
    P(2, 3, r'求手推車沿斜面上升的最大距離。', r'Find the maximum distance the trolley moves up the slope.',
      r'$\tfrac{1}{2}(2.0)(2.4)$ \quad 1M\\$=2.4$ m \quad 1A', r'$\tfrac{1}{2}(2.0)(2.4)$ \quad 1M\\$=2.4$ m \quad 1A', '1M+1A'),
    P(2, 3, r'求手推車在 $t=3.0$ s 時與放手點的距離。', r'Find the distance of the trolley from the point of release at $t=3.0$ s.',
      r'2–3 s 軸下方面積 $=\tfrac{1}{2}(1.0)(1.2)=0.6$ m \quad 1M\\距離 $=2.4-0.6=1.8$ m \quad 1A', r'Area below the axis for 2–3 s $=\tfrac{1}{2}(1.0)(1.2)=0.6$ m \quad 1M\\Distance $=2.4-0.6=1.8$ m \quad 1A', '1M+1A')],
   **gfig(4, -3.2, 3.2, 0.5, 0.4, ylab=VL, xl=2, yl=2, lines=[[(0, 2.4), (4, -2.4)]]))

# SA9 易 火車
sq(1, r'一列火車在兩個車站之間沿直路軌行駛，下圖是它的速度–時間（$v$–$t$）線圖。',
   r'A train travels along a straight track between two stations. The figure shows its velocity–time ($v$–$t$) graph.',
   [P(2, 3, r'描述火車在 0–40 s、40–100 s 及 100–150 s 的運動。', r'Describe the motion of the train during 0–40 s, 40–100 s and 100–150 s.',
      r'0–40 s：勻加速；40–100 s：勻速 \quad 1\\100–150 s：勻減速至停下 \quad 1', r'0–40 s: uniform acceleration; 40–100 s: uniform velocity \quad 1\\100–150 s: uniform deceleration to rest \quad 1', '2×1'),
    P(1, 2, r'求火車在勻速階段移動的距離。', r'Find the distance travelled by the train while moving at uniform velocity.',
      r'$20\times60=1200$ m \quad 1A', r'$20\times60=1200$ m \quad 1A', '1A'),
    P(2, 3, r'求兩個車站之間的距離。', r'Find the distance between the two stations.',
      r'$\tfrac{1}{2}(40)(20)+1200+\tfrac{1}{2}(50)(20)$ \quad 1M\\$=2100$ m \quad 1A', r'$\tfrac{1}{2}(40)(20)+1200+\tfrac{1}{2}(50)(20)$ \quad 1M\\$=2100$ m \quad 1A', '1M+1A')],
   **gfig(150, 0, 25, 10, 2.5, ylab=VL, xl=2, yl=2, lines=[[(0, 0), (40, 20), (100, 20), (150, 0)]]))

# SA10 易 滑板
sq(1, r'一名滑板手沿一條直的斜坡滑下，下圖是他的速度–時間（$v$–$t$）線圖。',
   r'A skateboarder rolls down a straight ramp. The figure shows his velocity–time ($v$–$t$) graph.',
   [P(2, 2, r'求滑板手的加速度。', r'Find the acceleration of the skateboarder.',
      r'$a=\dfrac{6-2}{4}$ \quad 1M\\$=1.0$ %s \quad 1A' % MS2, r'$a=\dfrac{6-2}{4}$ \quad 1M\\$=1.0$ %s \quad 1A' % MS2, '1M+1A'),
    P(2, 3, r'求滑板手在這 4 s 內的位移。', r'Find the displacement of the skateboarder in these 4 s.',
      r'梯形面積 $=\tfrac{1}{2}(2+6)(4)$ \quad 1M\\$=16$ m \quad 1A', r'Area of trapezium $=\tfrac{1}{2}(2+6)(4)$ \quad 1M\\$=16$ m \quad 1A', '1M+1A'),
    P(1, 2, r'求滑板手在這 4 s 內的平均速度。', r'Find the average velocity of the skateboarder in these 4 s.',
      r'$\dfrac{16}{4}=4.0$ %s \quad 1A' % MS, r'$\dfrac{16}{4}=4.0$ %s \quad 1A' % MS, '1A')],
   **gfig(5, 0, 7, 1, 1, ylab=VL, lines=[[(0, 2), (4, 6)]]))

# =====================================================================
# v–t 圖面積與斜率 S（7 題）
# =====================================================================
s(1, 2, 2, r'一部電單車由靜止起步，下圖是它的速度–時間（$v$–$t$）線圖。求電單車的加速度。',
  r'A motorcycle starts from rest. The figure shows its velocity–time ($v$–$t$) graph. Find the acceleration of the motorcycle.',
  r'$a=\dfrac{15-0}{6}$ \quad 1M\\$=2.5$ %s \quad 1A' % MS2, r'$a=\dfrac{15-0}{6}$ \quad 1M\\$=2.5$ %s \quad 1A' % MS2,
  **gfig(7, 0, 20, 1, 2.5, ylab=VL, yl=2, lines=[[(0, 0), (6, 15), (7, 15)]]))

s(1, 2, 3, r'一部高爾夫球車沿直路行駛，下圖是它的速度–時間（$v$–$t$）線圖。求球車由 $t=0$ 至 $t=7$ s 的位移。',
  r'A golf cart moves along a straight path. The figure shows its velocity–time ($v$–$t$) graph. Find the displacement of the cart from $t=0$ to $t=7$ s.',
  r'$(3)(4)+\tfrac{1}{2}(3+9)(3)$ \quad 1M\\$=30$ m \quad 1A', r'$(3)(4)+\tfrac{1}{2}(3+9)(3)$ \quad 1M\\$=30$ m \quad 1A',
  **gfig(7, 0, 10, 1, 1, ylab=VL, yl=2, lines=[[(0, 3), (4, 3), (7, 9)]]))

s(1, 2, 2, r'一艘氣墊船以 18 %s 行駛，然後勻減速，12 s 後停下。利用速度–時間線圖下的面積，求氣墊船在這 12 s 內移動的距離。' % MS,
  r'A hovercraft travelling at 18 %s decelerates uniformly and stops after 12 s. Using the area under its velocity–time graph, find the distance travelled by the hovercraft in these 12 s.' % MS,
  r'$\tfrac{1}{2}(12)(18)$ \quad 1M\\$=108$ m \quad 1A', r'$\tfrac{1}{2}(12)(18)$ \quad 1M\\$=108$ m \quad 1A')

s(2, 3, 3, r'一個物體沿直線運動，下圖是它的速度–時間（$v$–$t$）線圖。求物體由 $t=0$ 至 $t=6$ s 的 (i) 位移；(ii) 移動的距離。',
  r'An object moves along a straight line. The figure shows its velocity–time ($v$–$t$) graph. Find, from $t=0$ to $t=6$ s, (i) its displacement; (ii) the distance travelled.',
  r'軸上方 $\tfrac{1}{2}(4)(4)=8$ m，軸下方 $\tfrac{1}{2}(2)(2)=2$ m \quad 1M\\(i) 位移 $=8-2=6$ m \quad 1A\\(ii) 距離 $=8+2=10$ m \quad 1A',
  r'Above the axis $\tfrac{1}{2}(4)(4)=8$ m; below the axis $\tfrac{1}{2}(2)(2)=2$ m \quad 1M\\(i) Displacement $=8-2=6$ m \quad 1A\\(ii) Distance $=8+2=10$ m \quad 1A',
  **gfig(6, -3, 5, 1, 1, ylab=VL, lines=[[(0, 4), (6, -2)]]))

s(2, 2, 3, r'一部手推車由靜止開始沿直軌道運動，它的速度–時間（$v$–$t$）線圖是一條通過原點、斜率為 2.0 %s 的直線。手推車在何時的位移是 25 m？' % MS2,
  r'A trolley starts from rest and moves along a straight track. Its velocity–time ($v$–$t$) graph is a straight line through the origin with slope 2.0 %s. At what time is the displacement of the trolley 25 m?' % MS2,
  r'三角形面積 $=\tfrac{1}{2}(t)(2.0t)=25$ \quad 1M\\$t=5.0$ s \quad 1A', r'Area of triangle $=\tfrac{1}{2}(t)(2.0t)=25$ \quad 1M\\$t=5.0$ s \quad 1A')

v6 = 2000 / (150 - 0.5 * (20 + 30))
s(3, 3, 4, r'一列火車由靜止開出，以勻加速度在 20 s 內達到速率 $v$，然後以 $v$ 勻速行駛，最後以勻減速度在 30 s 內停下。全程需時 150 s，共行駛 2000 m。利用速度–時間線圖求 $v$。',
  r'A train starts from rest, reaches speed $v$ with uniform acceleration in 20 s, then travels at $v$ and finally stops with uniform deceleration in 30 s. The whole journey takes 150 s and covers 2000 m. Use the velocity–time graph to find $v$.',
  r'梯形：平行邊為 150 s 和 $150-20-30=100$ s \quad 1M\\$\tfrac{1}{2}(150+100)v=2000$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v6, 3), MS),
  r'Trapezium with parallel sides 150 s and $150-20-30=100$ s \quad 1M\\$\tfrac{1}{2}(150+100)v=2000$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v6, 3), MS))

s(3, 3, 4, r'一部汽車由靜止起步，它的速度–時間（$v$–$t$）線圖是一條曲線。曲線在 $t=2.0$ s 的切線經過 $(0, 3.0)$ 和 $(6.0, 15.0)$ 兩點（單位分別為 s 和 %s），而汽車在 $t=6.0$ s 時的速度是 16.0 %s。求 (i) 汽車在 $t=2.0$ s 時的加速度；(ii) 汽車在首 6.0 s 的平均加速度。' % (MS, MS),
  r'A car starts from rest. Its velocity–time ($v$–$t$) graph is a curve. The tangent to the curve at $t=2.0$ s passes through the points $(0, 3.0)$ and $(6.0, 15.0)$ (in s and %s respectively), and the velocity of the car at $t=6.0$ s is 16.0 %s. Find (i) the acceleration of the car at $t=2.0$ s; (ii) the average acceleration of the car in the first 6.0 s.' % (MS, MS),
  r'(i) $a=\dfrac{15.0-3.0}{6.0-0}$ \quad 1M\\$=2.0$ %s \quad 1A\\(ii) $\dfrac{16.0-0}{6.0}=%s$ %s \quad 1A' % (MS2, sf(16 / 6, 3), MS2),
  r'(i) $a=\dfrac{15.0-3.0}{6.0-0}$ \quad 1M\\$=2.0$ %s \quad 1A\\(ii) $\dfrac{16.0-0}{6.0}=%s$ %s \quad 1A' % (MS2, sf(16 / 6, 3), MS2))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en', 'why_zh', 'why_en', 'ans_zh', 'ans_en'):
            assert '上題' not in q.get(k, '') and 'previous question' not in q.get(k, '')
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('graphs', 'MC'): 33, ('graphs', 'SQ'): 20, ('graphs', 'S'): 13,
                           ('area', 'MC'): 17, ('area', 'SQ'): 10, ('area', 'S'): 7}), cnt
    dif = Counter(q['diff'] for q in Q)
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert 25 <= dif[1] <= 35 and 45 <= dif[2] <= 55 and 15 <= dif[3] <= 25, dif
    assert all(11 <= ans[k] <= 14 for k in 'ABCD'), ans
    return dif, ans


_R = _selfcheck()
if __name__ == '__main__':
    print(len(Q), _R)
