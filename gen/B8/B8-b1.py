# B8 新題（批次 B8-b1）：水平與垂直運動互相獨立；平拋運動
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'indep': {'zh': '水平與垂直運動互相獨立', 'en': 'Independence of horizontal and vertical motion'},
          'horiz': {'zh': '平拋運動', 'en': 'Horizontal projection'}}
T = 'indep'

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




# =====================================================================
# 拋體圖件（側視，不按比例）
# =====================================================================
G = 9.81
NZ = r'忽略空氣阻力，取 $g=9.81$ m s$^{-2}$。'
NE = r'Neglect air resistance and take $g=9.81$ m s$^{-2}$.'
AR = '{Stealth[length=2.2mm]}'
DA = '{Stealth[length=1.7mm]}'


def f3(x):
    return sf(x, 3)


def ground(x1, x2, y=0.0):
    b = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    k = x1 + 0.1
    while k < x2 - 0.05:
        b += r'\draw[gray,line width=0.4pt] (%.3f,%.3f) -- ++(-0.16,-0.16);' % (k + 0.08, y)
        k += 0.28
    return b


def block(x1, x2, h, lab=None, y0=0.0):
    b = r'\fill[gray!15] (%.3f,%.3f) rectangle (%.3f,%.3f); \draw[thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x1, y0, x2, h, x1, y0, x2, h)
    if lab:
        b += r'\node[align=center,font=\footnotesize] at (%.3f,%.3f) {%s};' % ((x1 + x2) / 2, (y0 + h) / 2, lab)
    return b


def para(x0, y0, x1, y1, sty='thick,dashed', arrow=True, n=30):
    """由 (x0,y0) 水平射出、落在 (x1,y1) 的拋物線。"""
    P = lambda s: (x0 + (x1 - x0) * s, y0 - (y0 - y1) * s * s)
    b = r'\draw[%s] %s;' % (sty, ' -- '.join('(%.3f,%.3f)' % P(i / n) for i in range(n + 1)))
    if arrow:
        (ax, ay), (bx, by) = P(0.44), P(0.5)
        b += r'\draw[thick,-%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, ax, ay, bx, by)
    return b


def curve(f, xa, xb, sty='thick,dashed', arrow_at=0.5, n=30):
    """一般軌跡 y=f(x)。"""
    P = lambda s: (xa + (xb - xa) * s, f(xa + (xb - xa) * s))
    b = r'\draw[%s] %s;' % (sty, ' -- '.join('(%.3f,%.3f)' % P(i / n) for i in range(n + 1)))
    if arrow_at:
        (ax, ay), (bx, by) = P(arrow_at - 0.05), P(arrow_at)
        b += r'\draw[thick,-%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, ax, ay, bx, by)
    return b


def vec(x, y, dx, dy, lab='', pos='above', sty='very thick'):
    return r'\draw[%s,-%s] (%.3f,%.3f) -- ++(%.3f,%.3f) node[%s,inner sep=2pt,font=\footnotesize] {%s};' % (sty, AR, x, y, dx, dy, pos, lab)


def ball(x, y, r=0.1, fill='black'):
    return r'\fill[%s] (%.3f,%.3f) circle (%.3f); \draw (%.3f,%.3f) circle (%.3f);' % (fill, x, y, r, x, y, r)


def dv(x, y1, y2, lab, side='left', ext=None):
    """垂直尺寸線；ext=(x 由, x 至) 畫延伸線。"""
    b = r'\draw[%s-%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt,font=\footnotesize] {%s};' % (DA, DA, x, y1, x, y2, side, lab)
    return b


def dh(x1, x2, y, lab, pos='below'):
    return r'\draw[%s-%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt,font=\footnotesize] {%s};' % (DA, DA, x1, y, x2, y, pos, lab)


def gl(x1, y1, x2, y2):
    return r'\draw[gray,line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)


def lab(x, y, t, pos='', fs=r'\footnotesize'):
    return r'\node[%s,inner sep=2pt,font=%s,align=center] at (%.3f,%.3f) {%s};' % (pos, fs, x, y, t)


def pic(b):
    return PIC + b + END


def both(fn):
    return {'fig_zh': fn('zh'), 'fig_en': fn('en')}


def Z(L, zh, en):
    return zh if L == 'zh' else en


def ledge(L, H=2.2, R=4.0, hlab='', ulab='', rlab='', what=('', ''), ground_to=None, drop=False, extra=''):
    """平台／枱邊：在 x∈[−1.6,0]、高 H 的方塊頂邊緣把物體水平射出，落在 (R,0)。"""
    gt = ground_to if ground_to else R + 1.0
    b = ground(-1.9, gt) + block(-1.6, 0, H, Z(L, *what) if what[0] else None)
    b += ball(0.1, H + 0.1)
    if ulab:
        b += vec(0.25, H + 0.1, 0.9, 0, ulab, 'above')
    b += para(0.1, H + 0.1, R, 0.1)
    if drop:
        b += r'\draw[thick,dashed] (0.1,%.3f) -- (0.1,0.1);' % (H + 0.1)
    if hlab:
        b += dv(-2.2, 0, H, hlab, 'left') + gl(-2.35, H, -1.6, H)
    if rlab:
        b += dh(0, R, -0.55, rlab) + gl(0, 0, 0, -0.7) + gl(R, 0, R, -0.7)
    return pic(b + extra)


# 方格及選項小圖沿用上面 graph_in / panels_in
UP = [(0, 0), (1, 0.85)]
FLAT = [(0, 0.55), (1, 0.55)]
DOWN = [(0, 0.85), (1, 0)]
CUP = nf(lambda x: 0.85 * x * x)
CDN = nf(lambda x: 0.85 * (1 - (1 - x) ** 2))


# =====================================================================
# 水平與垂直運動互相獨立：MC（33 題）
# =====================================================================
T = 'indep'

# I1 易
mst(1, r'一名學生從露台把一個網球水平拋出。網球落地前，以下哪些陳述是正確的？忽略空氣阻力。\par (1) 網球速度的水平分量保持不變。\par (2) 網球的加速度一直是 9.81 m s$^{-2}$ 向下。\par (3) 網球速度的垂直分量每秒增加 9.81 m s$^{-1}$。',
    r'A student throws a tennis ball horizontally from a balcony. Before the ball lands, which of the following statements is/are correct? Neglect air resistance.\par (1) The horizontal component of the velocity of the ball stays unchanged.\par (2) The acceleration of the ball is always 9.81 m s$^{-2}$ downwards.\par (3) The vertical component of the velocity of the ball increases by 9.81 m s$^{-1}$ every second.',
    '123', ['12', '13', '2'], 'D',
    r'球只受重力：水平方向沒有力，水平速度不變，(1) 正確；加速度是 $g=9.81$ m s$^{-2}$ 向下，(2) 正確；垂直方向 $v_y=gt$，每秒增加 9.81 m s$^{-1}$，(3) 正確。漏選 (3) 的同學把「加速度」與「速度的改變率」分開了，其實兩者相同。',
    r'Only gravity acts: there is no horizontal force, so the horizontal velocity is unchanged — (1) is correct; the acceleration is $g=9.81$ m s$^{-2}$ downwards — (2) is correct; vertically $v_y=gt$, which increases by 9.81 m s$^{-1}$ each second — (3) is correct. Students who leave out (3) fail to see that acceleration is exactly the rate of change of velocity.')

# I2 易
mc(1, r'一名學生在枱邊同時進行以下動作：用手指把硬幣 X 水平彈出，並讓硬幣 Y 由同一高度靜止落下。忽略空氣阻力。哪一枚硬幣先到達地面？',
   r'At the edge of a table, a student at the same instant flicks coin X off horizontally and releases coin Y from rest at the same height. Neglect air resistance. Which coin reaches the floor first?',
   ('兩枚同時到達', 'Both arrive at the same time'),
   [('X', 'X'), ('Y', 'Y'), ('視乎 X 被彈出的速率而定', 'It depends on the speed at which X is flicked')], 'C',
   r'兩枚硬幣的初速度垂直分量都是零，垂直加速度都是 $g$，垂直運動完全相同，所以同時落地。水平速度只影響落點遠近，不影響下落時間，所以 A、B、D 都錯。',
   r'Both coins have zero initial vertical velocity and the same vertical acceleration $g$, so their vertical motions are identical and they land together. The horizontal velocity only affects how far away X lands, not the time of fall, so A, B and D are wrong.')

# I3 易
mc(1, r'一名學生把一枝飛鏢水平擲出。忽略空氣阻力。飛鏢在空中時，它的水平加速度是',
   r'A student throws a dart horizontally. Neglect air resistance. While the dart is in the air, its horizontal acceleration is',
   ('零。', 'zero.'),
   [('9.81 m s$^{-2}$。', '9.81 m s$^{-2}$.'), ('逐漸減少。', 'decreasing.'), ('逐漸增加。', 'increasing.')], 'A',
   r'飛鏢只受重力，重力是垂直向下的，水平方向沒有力，所以水平加速度為零（水平速度不變）。B 是垂直加速度；C、D 以為飛鏢需要力才能向前移動，或把空氣阻力算進去。',
   r'Only gravity acts on the dart and it is vertical; there is no horizontal force, so the horizontal acceleration is zero (horizontal velocity constant). B is the vertical acceleration; C and D wrongly assume a force is needed to keep it moving forwards, or include air resistance.')

# I4 易
u, t = 5.0, 1.2
vy = G * t
mc(1, r'一名學生在橋上以 5.0 m s$^{-1}$ 把一塊小石水平拋出。拋出後 1.2 s（小石仍未到達水面），小石速度的垂直分量的大小是多少？' + NZ,
   r'A student on a bridge throws a pebble horizontally at 5.0 m s$^{-1}$. 1.2 s after it is thrown (before it reaches the water), what is the magnitude of the vertical component of its velocity? ' + NE,
   f3(vy) + ' ' + MS, [sf(u, 2) + ' ' + MS, f3(math.hypot(u, vy)) + ' ' + MS, f3(0.5 * G * t * t) + ' ' + MS], 'A',
   r'垂直方向：$u_y=0$，$v_y=u_y+gt=0+9.81\times1.2=%s$ m s$^{-1}$，與水平速度無關。B 是水平分量；C 是速率 $\sqrt{5.0^2+%s^2}$；D 是 $\frac12gt^2$（那是位移，單位是 m）。' % (f3(vy), f3(vy)),
   r'Vertically: $u_y=0$, $v_y=u_y+gt=0+9.81\times1.2=%s$ m s$^{-1}$, independent of the horizontal velocity. B is the horizontal component; C is the speed $\sqrt{5.0^2+%s^2}$; D is $\frac12gt^2$, which is a displacement (in m).' % (f3(vy), f3(vy)))

# I5 易
u, t = 7.5, 0.80
mc(1, r'一個網球以 7.5 m s$^{-1}$ 被水平拋出。拋出後 0.80 s（網球仍未落地），網球與拋出點的水平距離是多少？忽略空氣阻力。',
   r'A tennis ball is thrown horizontally at 7.5 m s$^{-1}$. 0.80 s after it is thrown (before it lands), what is the horizontal distance of the ball from the point of projection? Neglect air resistance.',
   f3(u * t) + ' m', [f3(0.5 * G * t * t) + ' m', f3(u / t) + ' m', f3(u) + ' m'], 'B',
   r'水平方向勻速：$s_x=u_xt=7.5\times0.80=%s$ m。A 是垂直下降的距離 $\frac12gt^2$；C 用了 $\dfrac{u}{t}$；D 是 1 s 的水平距離。' % f3(u * t),
   r'Horizontally the motion is uniform: $s_x=u_xt=7.5\times0.80=%s$ m. A is the vertical drop $\frac12gt^2$; C uses $\dfrac{u}{t}$; D is the horizontal distance in 1 s.' % f3(u * t))

# I6 中：分兩欄列表找錯
rows6 = {'zh': [('', ['水平', '垂直']), ('初速度 / m s$^{-1}$', ['(P)\\ 6.0', '(R)\\ 0']), ('加速度 / m s$^{-2}$', ['(Q)\\ 9.81', '(S)\\ 9.81'])],
         'en': [('', ['horizontal', 'vertical']), ('initial velocity / m s$^{-1}$', ['(P)\\ 6.0', '(R)\\ 0']), ('acceleration / m s$^{-2}$', ['(Q)\\ 9.81', '(S)\\ 9.81'])]}
mc(2, r'一個球從崖頂以 6.0 m s$^{-1}$ 被水平拋出。一名學生取向下為正，把球的運動分兩欄列表如下。忽略空氣阻力。表中哪一項是錯的？',
   r'A ball is thrown horizontally at 6.0 m s$^{-1}$ from the top of a cliff. Taking downwards as positive, a student lists the motion of the ball in two columns as below. Neglect air resistance. Which entry in the table is wrong?',
   'Q', ['P', 'R', 'S'], 'B',
   r'水平方向沒有力，水平加速度應為 0，所以 (Q) 錯。(P)：水平初速度 = 拋出速率 6.0 m s$^{-1}$；(R)：水平拋出，垂直初速度為零；(S)：垂直加速度 $=g=9.81$ m s$^{-2}$（向下為正）。',
   r'There is no horizontal force, so the horizontal acceleration should be 0: (Q) is wrong. (P): the horizontal initial velocity equals the speed of projection, 6.0 m s$^{-1}$; (R): it is thrown horizontally, so the vertical initial velocity is zero; (S): the vertical acceleration is $g=9.81$ m s$^{-2}$ (downwards positive).',
   fig_zh=table(rows6['zh'], cw=1.7, hw=3.0), fig_en=table(rows6['en'], cw=1.9, hw=4.0))

# I7 中：取向上為正
mc(2, r'一隻雀鳥在空中水平飛行時，嘴中的果實以 4.0 m s$^{-1}$ 的水平速度掉下。取向上為正。以下哪一組正確表示果實垂直方向的初速度 $u_y$ 和加速度 $a_y$？忽略空氣阻力。',
   r'A bird flying horizontally drops a fruit from its beak; the fruit leaves with a horizontal velocity of 4.0 m s$^{-1}$. Take upwards as positive. Which of the following correctly gives the vertical initial velocity $u_y$ and acceleration $a_y$ of the fruit? Neglect air resistance.',
   (r'$u_y=0$，$a_y=-9.81$ m s$^{-2}$', r'$u_y=0$, $a_y=-9.81$ m s$^{-2}$'),
   [(r'$u_y=0$，$a_y=+9.81$ m s$^{-2}$', r'$u_y=0$, $a_y=+9.81$ m s$^{-2}$'), (r'$u_y=4.0$ m s$^{-1}$，$a_y=-9.81$ m s$^{-2}$', r'$u_y=4.0$ m s$^{-1}$, $a_y=-9.81$ m s$^{-2}$'), (r'$u_y=-4.0$ m s$^{-1}$，$a_y=0$', r'$u_y=-4.0$ m s$^{-1}$, $a_y=0$')], 'A',
   r'果實離開時只有水平速度，所以 $u_y=0$；加速度是 $g$ 向下，取向上為正，$a_y=-9.81$ m s$^{-2}$。B 符號錯；C、D 把水平速度 4.0 m s$^{-1}$ 放進了垂直方向。',
   r'The fruit leaves with a horizontal velocity only, so $u_y=0$; the acceleration is $g$ downwards, which is $a_y=-9.81$ m s$^{-2}$ with upwards positive. B has the wrong sign; C and D put the horizontal velocity of 4.0 m s$^{-1}$ into the vertical direction.')

# I8 中
mst(2, r'球 P 和球 Q 位於同一高度。在同一時刻，P 由靜止落下，而 Q 被水平拋出。在兩球落地前的任何時刻，以下哪些陳述是正確的？忽略空氣阻力。\par (1) 兩球位於同一高度。\par (2) 兩球的速度相同。\par (3) 兩球的加速度相同。',
    r'Balls P and Q are at the same height. At the same instant, P is released from rest and Q is projected horizontally. At any instant before they land, which of the following statements is/are correct? Neglect air resistance.\par (1) The two balls are at the same height.\par (2) The two balls have the same velocity.\par (3) The two balls have the same acceleration.',
    '13', ['12', '23', '123'], 'B',
    r'兩球垂直運動相同（$u_y=0$、$a=g$），所以任何時刻高度相同，(1) 正確；加速度都是 $g$，(3) 正確。(2) 錯：兩球速度的垂直分量相同，但 Q 還有水平分量，所以 Q 的速度較大，方向也不同。',
    r'The two balls have the same vertical motion ($u_y=0$, $a=g$), so they are always at the same height — (1) is correct; both accelerations are $g$ — (3) is correct. (2) is wrong: their vertical velocity components are equal, but Q also has a horizontal component, so Q’s velocity is larger and in a different direction.')

# I9 中：滑板勻速
mc(2, r'一名學生站在滑板上，以恆定速度沿水平路面向前滑行。他把一個球相對自己鉛垂向上拋出。忽略空氣阻力。球落回拋出點的高度時，會落在',
   r'A student stands on a skateboard moving forwards with constant velocity along a level road. He throws a ball vertically upwards relative to himself. Neglect air resistance. When the ball falls back to the height of projection, it lands',
   ('他的手中。', 'in his hand.'),
   [('他的手後方。', 'behind his hand.'), ('他的手前方。', 'in front of his hand.'), ('拋出時手所在的地面位置正上方。', 'directly above the point on the ground where his hand was at the moment of release.')], 'C',
   r'球離手時已有與學生相同的水平速度。空中沒有水平力，球的水平速度不變，與學生的水平速度一樣，所以兩者的水平位移相同，球落回手中。A 以為球會「留在後面」；B 是學生減速時的情況；D 以為球離手後失去水平速度。',
   r'When it leaves his hand the ball already has the same horizontal velocity as the student. With no horizontal force in the air its horizontal velocity stays equal to his, so they have the same horizontal displacement and the ball lands in his hand. A assumes the ball is “left behind”; B is what happens if the student slows down; D assumes the ball loses its horizontal velocity after release.')

# I10 難：單車減速
mc(3, r'一名單車手沿水平直路向前騎行，並正在剎車（減速）。這時他把一個球相對自己鉛垂向上拋出。忽略空氣阻力。球落回拋出點的高度時，會落在',
   r'A cyclist rides forwards along a straight level road and is braking (slowing down). At this moment he throws a ball vertically upwards relative to himself. Neglect air resistance. When the ball falls back to the height of projection, it lands',
   ('他的手前方。', 'in front of his hand.'),
   [('他的手中。', 'in his hand.'), ('他的手後方。', 'behind his hand.'), ('拋出時手所在的地面位置正上方。', 'directly above the point on the ground where his hand was at the moment of release.')], 'D',
   r'球離手後水平速度保持在拋出時單車的速度，但單車手在減速，水平速度愈來愈小，所以同一段時間內球的水平位移較大，球落在手的前方。A 只適用於勻速；B 是加速時的情況；C 以為球離手後沒有水平速度。',
   r'After release the ball keeps the horizontal velocity the bicycle had at that instant, but the cyclist is slowing down, so in the same time the ball travels farther horizontally and lands in front of his hand. A applies only to uniform velocity; B is the case for speeding up; C assumes the ball has no horizontal velocity after release.')

# I11 中：頻閃 1:3:5
mc(2, r'用頻閃攝影拍攝一個被水平拋出的球，第一個影像是在拋出的一刻拍下的。忽略空氣阻力。相鄰影像之間的垂直距離（由第一個開始）之比是',
   r'A ball projected horizontally is photographed using stroboscopic photography. The first image is taken at the instant of projection. Neglect air resistance. The ratio of the vertical distances between successive images (starting from the first) is',
   '1 : 3 : 5 : …', ['1 : 1 : 1 : …', '1 : 2 : 3 : …', '1 : 4 : 9 : …'], 'D',
   r'垂直方向由靜止勻加速：到第 $n$ 個間隔末的總下降 $\propto n^2$，即 1 : 4 : 9 : …，所以每個間隔的下降之比是 $1:(4-1):(9-4)=1:3:5$。A 是水平距離之比；B 以為垂直速度不變的增加距離；C 是總下降（而非相鄰影像之間）之比。',
   r'Vertically the ball accelerates uniformly from rest: the total drop at the end of the $n$th interval $\propto n^2$, i.e. 1 : 4 : 9 : …, so the drops in successive intervals are $1:(4-1):(9-4)=1:3:5$. A is the ratio of the horizontal distances; B confuses it with equal increases; C is the ratio of the total drops, not of the distances between successive images.')

# I12 難：頻閃 第 4 至第 5 個影像
d1 = 1.5
mc(3, r'用頻閃攝影拍攝一粒被水平拋出的鋼珠，第一個影像是在拋出的一刻拍下的。第 1 個與第 2 個影像之間的垂直距離是 1.5 cm。第 4 個與第 5 個影像之間的垂直距離是多少？忽略空氣阻力。',
   r'A steel ball projected horizontally is photographed using stroboscopic photography. The first image is taken at the instant of projection. The vertical distance between the 1st and 2nd images is 1.5 cm. What is the vertical distance between the 4th and 5th images? Neglect air resistance.',
   sf(7 * d1, 3) + ' cm', [sf(3 * d1, 2) + ' cm', sf(4 * d1, 2) + ' cm', sf(16 * d1, 3) + ' cm'], 'C',
   r'相鄰影像的垂直距離之比為 1 : 3 : 5 : 7，第 4 至第 5 個影像是第 4 個間隔，距離 $=7\times1.5=%s$ cm。A 用了 3 倍（第 2 個間隔）；B 以為距離隨間隔數成正比；D 是第 1 至第 5 個影像的總下降 $16\times1.5$。' % sf(7 * d1, 3),
   r'The vertical distances between successive images are in the ratio 1 : 3 : 5 : 7. The 4th to 5th images span the 4th interval, so the distance is $7\times1.5=%s$ cm. A uses 3 times (the 2nd interval); B assumes the distance is proportional to the interval number; D is the total drop from the 1st to the 5th image, $16\times1.5$.' % sf(7 * d1, 3))

# I13 中：頻閃求水平速率
mc(2, r'一個被水平拋出的球以頻閃攝影拍攝，閃光每隔 0.050 s 一次。相片中相鄰影像之間的水平距離都是 4.0 cm（已按實際大小換算）。球的水平速率是多少？',
   r'A ball projected horizontally is photographed with a stroboscope flashing every 0.050 s. In the photograph, the horizontal distance between successive images is 4.0 cm each (converted to actual size). What is the horizontal speed of the ball?',
   '0.80 ' + MS, ['80 ' + MS, '0.0020 ' + MS, '0.40 ' + MS], 'A',
   r'水平方向勻速：$u=\dfrac{0.040}{0.050}=0.80$ m s$^{-1}$。B 沒有把 cm 換成 m；C 把距離乘以時間；D 用了兩個間隔的時間 0.10 s。',
   r'Horizontal motion is uniform: $u=\dfrac{0.040}{0.050}=0.80$ m s$^{-1}$. B does not convert cm to m; C multiplies distance by time; D uses the time of two intervals, 0.10 s.')

# I14 易：v_x–t
mcg(1, r'一個球從崖頂被水平拋出。忽略空氣阻力。下列哪一幅線圖最能表示球速度的水平分量 $v_x$ 隨時間 $t$ 的變化（直至落地）？',
    r'A ball is projected horizontally from the top of a cliff. Neglect air resistance. Which graph best shows how the horizontal component of velocity $v_x$ of the ball varies with time $t$ (until it lands)?',
    'C',
    r'水平方向沒有力，$v_x$ 一直等於拋出速率，線圖是一條不在零的水平線。A 表示 $v_x$ 均勻增加（那是 $v_y$ 的形狀）；B 表示水平方向在減速；D 表示加速度愈來愈大。',
    r'There is no horizontal force, so $v_x$ stays equal to the speed of projection: a horizontal line above zero. A shows $v_x$ increasing uniformly (the shape of $v_y$); B shows horizontal deceleration; D shows an increasing acceleration.',
    **pfig([{'y': '$v_x$', 'lines': [UP]}, {'y': '$v_x$', 'lines': [DOWN]}, {'y': '$v_x$', 'lines': [FLAT]}, {'y': '$v_x$', 'lines': [CUP]}]))

# I15 中：v_y–t（向下為正）
mcg(2, r'一粒彈珠從枱邊被水平拋出。取向下為正，忽略空氣阻力。下列哪一幅線圖最能表示彈珠速度的垂直分量 $v_y$ 隨時間 $t$ 的變化（直至落地）？',
    r'A marble is projected horizontally from the edge of a table. Take downwards as positive and neglect air resistance. Which graph best shows how the vertical component of velocity $v_y$ of the marble varies with time $t$ (until it lands)?',
    'D',
    r'$u_y=0$，$v_y=gt$，所以線圖是由原點出發的斜直線，斜率 $=g$。A 是 $v_x$ 的形狀；B 是曲線，表示加速度改變；C 不經原點，表示垂直方向有初速度。',
    r'$u_y=0$ and $v_y=gt$, so the graph is a straight line through the origin with slope $g$. A is the shape for $v_x$; B is a curve, meaning a changing acceleration; C does not pass through the origin, meaning there is an initial vertical velocity.',
    **pfig([{'y': '$v_y$', 'lines': [FLAT]}, {'y': '$v_y$', 'lines': [CUP]}, {'y': '$v_y$', 'lines': [[(0, 0.3), (1, 0.9)]]}, {'y': '$v_y$', 'lines': [UP]}]))

# I16 中：y–t（向下為正）
mcg(2, r'一個球被水平拋出。以 $y$ 表示球在拋出點之下的垂直距離。忽略空氣阻力。下列哪一幅線圖最能表示 $y$ 隨時間 $t$ 的變化（直至落地）？',
    r'A ball is projected horizontally. Let $y$ be the vertical distance of the ball below the point of projection. Neglect air resistance. Which graph best shows how $y$ varies with time $t$ (until it lands)?',
    'A',
    r'$y=\frac12gt^2$，$y$ 與 $t^2$ 成正比：由原點出發、愈來愈陡的曲線。B 是 $y\propto t$（垂直方向勻速）；C 愈來愈平，表示垂直方向在減速；D 表示球沒有下降。',
    r'$y=\frac12gt^2$, so $y\propto t^2$: a curve from the origin that gets steeper. B is $y\propto t$ (uniform vertical velocity); C gets flatter, meaning vertical deceleration; D means the ball does not fall.',
    **pfig([{'y': '$y$', 'lines': [CUP]}, {'y': '$y$', 'lines': [UP]}, {'y': '$y$', 'lines': [CDN]}, {'y': '$y$', 'lines': [FLAT]}]))

# I17 中
mst(2, r'一個球從某高度被水平拋出。現從同一點以兩倍的速率把球水平拋出。忽略空氣阻力。與原來比較，以下哪些陳述是正確的？\par (1) 球在空中的時間不變。\par (2) 球的水平射程加倍。\par (3) 球落地時速度的垂直分量加倍。',
    r'A ball is projected horizontally from a certain height. It is now projected horizontally from the same point at twice the speed. Neglect air resistance. Compared with before, which of the following statements is/are correct?\par (1) The time of flight is unchanged.\par (2) The horizontal range is doubled.\par (3) The vertical component of the velocity on landing is doubled.',
    '12', ['1', '23', '123'], 'B',
    r'時間只由垂直運動決定：$h=\frac12gt^2$，高度不變，$t$ 不變，(1) 正確。射程 $=ut$，$u$ 加倍而 $t$ 不變，射程加倍，(2) 正確。(3) 錯：$v_y=gt$，$t$ 不變所以 $v_y$ 不變，水平速度不影響垂直運動。',
    r'The time depends only on the vertical motion: $h=\frac12gt^2$, the height is unchanged so $t$ is unchanged — (1) is correct. Range $=ut$; $u$ doubles and $t$ is unchanged, so the range doubles — (2) is correct. (3) is wrong: $v_y=gt$ and $t$ is unchanged, so $v_y$ is unchanged; the horizontal velocity does not affect the vertical motion.')

# I18 易：質量
mc(1, r'兩個大小相同的球，質量分別為 0.05 kg 和 0.50 kg，在同一時刻以相同速率從同一高度被水平拋出。忽略空氣阻力。以下哪項描述正確？',
   r'Two balls of the same size, of masses 0.05 kg and 0.50 kg, are projected horizontally at the same speed from the same height at the same instant. Neglect air resistance. Which of the following is correct?',
   ('兩球同時落地，水平射程相同。', 'They land at the same time and have the same horizontal range.'),
   [('較重的球先落地，水平射程相同。', 'The heavier ball lands first; the ranges are the same.'),
    ('兩球同時落地，較輕的球射程較遠。', 'They land at the same time; the lighter ball has a longer range.'),
    ('較重的球先落地，射程較短。', 'The heavier ball lands first and has a shorter range.')], 'D',
   r'忽略空氣阻力時，兩球的加速度都是 $g$，與質量無關。垂直運動相同，所以同時落地；水平速度相同、時間相同，所以射程也相同。A、D 以為較重的物體下落較快；B 以為較輕的球水平方向「走得較遠」。',
   r'Without air resistance both balls have acceleration $g$, independent of mass. Their vertical motions are the same, so they land together; with the same horizontal speed and the same time, the ranges are also equal. A and D assume heavier objects fall faster; B assumes the lighter ball “travels farther” horizontally.')
# 由於正確答案放在 D，錯誤選項依次為 A、B、C
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('A、D 以為較重的物體下落較快；B 以為', 'A、C 以為較重的物體下落較快；B 以為')
Q[-1]['why_en'] = Q[-1]['why_en'].replace('A and D assume', 'A and C assume')

# I19 中
mst(2, r'在同一時刻，兩個球從同一點分別以 3.0 m s$^{-1}$ 和 6.0 m s$^{-1}$ 被水平拋出。在兩球落地前，以下哪些陳述是正確的？忽略空氣阻力。\par (1) 兩球一直位於同一高度。\par (2) 兩球之間的水平距離以恆定的速率增加。\par (3) 兩球之間的距離保持不變。',
    r'At the same instant, two balls are projected horizontally from the same point at 3.0 m s$^{-1}$ and 6.0 m s$^{-1}$ respectively. Before they land, which of the following statements is/are correct? Neglect air resistance.\par (1) The two balls are always at the same height.\par (2) The horizontal distance between the balls increases at a constant rate.\par (3) The distance between the balls remains unchanged.',
    '12', ['1', '2', '13'], 'C',
    r'兩球垂直運動相同，一直同高，(1) 正確。水平距離之差 $=(6.0-3.0)t=3.0t$，以 3.0 m s$^{-1}$ 的恆定速率增加，(2) 正確。因此兩球之間的距離（就是水平距離）一直增加，(3) 錯。',
    r'The two balls have the same vertical motion and stay at the same height — (1) is correct. Their horizontal separation is $(6.0-3.0)t=3.0t$, which increases at a constant rate of 3.0 m s$^{-1}$ — (2) is correct. So the distance between them (which is the horizontal separation) keeps increasing — (3) is wrong.')

# I20 中
t = 0.60
mc(2, r'在同一時刻，球 X 和球 Y 從同一點分別以 4.0 m s$^{-1}$ 和 10.0 m s$^{-1}$ 被水平拋出，向同一方向飛出。0.60 s 後（兩球仍未落地），兩球相距多遠？忽略空氣阻力。',
   r'At the same instant, balls X and Y are projected horizontally from the same point in the same direction at 4.0 m s$^{-1}$ and 10.0 m s$^{-1}$ respectively. 0.60 s later (before either lands), how far apart are the balls? Neglect air resistance.',
   f3(6.0 * t) + ' m', [f3(14 * t) + ' m', f3(10 * t) + ' m', f3(4 * t) + ' m'], 'D',
   r'兩球同高，距離就是水平位移之差：$(10.0-4.0)\times0.60=%s$ m。A 把兩個位移相加（以為反方向）；B、C 只計算了其中一個球的水平位移。' % f3(6 * t),
   r'The balls are at the same height, so their separation is the difference in horizontal displacements: $(10.0-4.0)\times0.60=%s$ m. A adds the two displacements (as if in opposite directions); B and C give the horizontal displacement of one ball only.' % f3(6 * t))

# I21 中
t = 1.5
mc(2, r'在同一時刻，兩塊石從同一崖頂分別以 15 m s$^{-1}$ 和 25 m s$^{-1}$ 被水平拋出。1.5 s 後（兩石仍未落地），兩石垂直下降的距離相差多少？' + NZ,
   r'At the same instant, two stones are thrown horizontally from the top of the same cliff at 15 m s$^{-1}$ and 25 m s$^{-1}$ respectively. After 1.5 s (before either lands), what is the difference between the vertical distances fallen by the two stones? ' + NE,
   '0 m', ['15 m', f3(0.5 * G * t * t) + ' m', f3(G * t * t) + ' m'], 'A',
   r'垂直下降 $=\frac12gt^2$，與水平速度無關。兩石的時間相同，下降距離都是 %s m，相差 0。B 是水平位移之差 $(25-15)\times1.5$；C 是每塊石下降的距離；D 是兩塊石下降距離之和。' % f3(0.5 * G * t * t),
   r'The vertical drop is $\frac12gt^2$, independent of the horizontal velocity. Both stones fall for the same time, so each drops %s m and the difference is 0. B is the difference in horizontal displacements $(25-15)\times1.5$; C is the drop of each stone; D is the sum of the two drops.' % f3(0.5 * G * t * t))

# I22 易
mc(1, r'一個球從枱邊被水平拋出。忽略空氣阻力。球在垂直方向的運動與以下哪一種運動相同？',
   r'A ball is projected horizontally from the edge of a table. Neglect air resistance. The vertical motion of the ball is the same as',
   ('一個由同一高度靜止落下的球的運動', 'the motion of a ball released from rest at the same height'),
   [('一個以勻速度下落的球的運動', 'the motion of a ball falling with uniform velocity'),
    ('一個被垂直向上拋出的球的運動', 'the motion of a ball thrown vertically upwards'),
    ('一個在水平枱面上勻速滾動的球的運動', 'the motion of a ball rolling at constant speed on a level table')], 'B',
   r'水平拋出時 $u_y=0$，垂直加速度為 $g$，與由靜止自由落下完全相同。A 漏了加速度；C 的垂直初速度不為零；D 描述的是水平方向的運動。',
   r'For a horizontal projection $u_y=0$ and the vertical acceleration is $g$, exactly the same as free fall from rest. A ignores the acceleration; C has a non-zero initial vertical velocity; D describes the horizontal motion.')
Q[-1]['why_zh'] = r'水平拋出時 $u_y=0$，垂直加速度為 $g$，與由靜止自由落下完全相同。A 漏了加速度；C 的垂直初速度不為零；D 描述的是水平方向的運動。'

# I23 易
mc(1, r'一個球從崖頂被水平拋出。忽略空氣阻力。球在水平方向作',
   r'A ball is projected horizontally from the top of a cliff. Neglect air resistance. In the horizontal direction the ball moves with',
   ('勻速運動。', 'uniform velocity.'),
   [('勻加速運動，加速度為 $g$。', 'uniform acceleration $g$.'), ('勻減速運動，直至落地時停止。', 'uniform deceleration until it stops on landing.'), ('加速度逐漸增加的運動。', 'increasing acceleration.')], 'C',
   r'水平方向沒有力，所以水平加速度為零，水平速度不變，是勻速運動。A 把垂直加速度放到水平方向；B 以為沒有力推動球便會減速；D 沒有根據。',
   r'There is no horizontal force, so the horizontal acceleration is zero and the horizontal velocity is constant: uniform velocity. A puts the vertical acceleration into the horizontal direction; B assumes the ball slows down without a force pushing it; D has no basis.')
# 正確答案在 C：錯誤選項 A、B、D
Q[-1]['why_zh'] = r'水平方向沒有力，所以水平加速度為零，水平速度不變，是勻速運動。A 把垂直加速度放到水平方向；B 以為沒有力推動球便會減速；D 沒有根據。'

# I24 中：最高點
mst(2, r'一個球從地面射出，初速度的水平分量為 4.0 m s$^{-1}$，垂直分量為 6.0 m s$^{-1}$（向上）。忽略空氣阻力。當球在最高點時，以下哪些陳述是正確的？\par (1) 球速度的垂直分量為零。\par (2) 球的速率是 4.0 m s$^{-1}$。\par (3) 球的加速度為零。',
    r'A ball is projected from the ground with an initial velocity whose horizontal component is 4.0 m s$^{-1}$ and vertical component is 6.0 m s$^{-1}$ (upwards). Neglect air resistance. When the ball is at its highest point, which of the following statements is/are correct?\par (1) The vertical component of its velocity is zero.\par (2) Its speed is 4.0 m s$^{-1}$.\par (3) Its acceleration is zero.',
    '12', ['1', '13', '123'], 'A',
    r'最高點時球不再上升，$v_y=0$，(1) 正確；水平分量一直是 4.0 m s$^{-1}$，所以速率 $=4.0$ m s$^{-1}$，(2) 正確。(3) 錯：球在整段飛行中只受重力，加速度一直是 $g$ 向下，最高點也不例外。',
    r'At the highest point the ball stops rising, so $v_y=0$ — (1) is correct; the horizontal component stays 4.0 m s$^{-1}$, so the speed is 4.0 m s$^{-1}$ — (2) is correct. (3) is wrong: only gravity acts throughout the flight, so the acceleration is always $g$ downwards, including at the highest point.')

# I25 難
ux, uy = 3.0, 8.0
tt = uy / G
mc(3, r'一個球從水平地面射出，初速度的水平分量為 3.0 m s$^{-1}$，垂直分量為 8.0 m s$^{-1}$（向上）。球到達最高點時，與射出點的水平距離是多少？' + NZ,
   r'A ball is projected from level ground with an initial velocity whose horizontal component is 3.0 m s$^{-1}$ and vertical component is 8.0 m s$^{-1}$ (upwards). When the ball reaches its highest point, what is its horizontal distance from the point of projection? ' + NE,
   f3(ux * tt) + ' m', [f3(ux * tt / 2) + ' m', f3(2 * ux * tt) + ' m', f3(uy * tt) + ' m'], 'B',
   r'垂直：$0=8.0-9.81t$，$t=%s$ s。水平：$s_x=3.0\times%s=%s$ m。A 把時間再減半；C 用了整段飛行時間 $2t$（落地時的射程）；D 用了垂直分量 8.0 m s$^{-1}$ 計算水平距離。' % (f3(tt), f3(tt), f3(ux * tt)),
   r'Vertically: $0=8.0-9.81t$, $t=%s$ s. Horizontally: $s_x=3.0\times%s=%s$ m. A halves the time again; C uses the whole time of flight $2t$ (the range on landing); D uses the vertical component 8.0 m s$^{-1}$ for the horizontal distance.' % (f3(tt), f3(tt), f3(ux * tt)))

# I26 易
mc(1, r'一名學生在崖頂把一塊石水平拋向海面。若要縮短石落到海面所需的時間，他應該怎樣做？忽略空氣阻力。',
   r'A student throws a stone horizontally from the top of a cliff towards the sea. To shorten the time the stone takes to reach the sea, what should he do? Neglect air resistance.',
   ('在較低的位置拋出石', 'Throw the stone from a lower point'),
   [('以較大的速率拋出石', 'Throw the stone at a higher speed'), ('改用一塊較重的石', 'Use a heavier stone'), ('改用一塊較輕的石', 'Use a lighter stone')], 'A',
   r'下落時間只由垂直運動決定：$h=\frac12gt^2$，$t=\sqrt{\dfrac{2h}{g}}$。降低拋出高度可縮短時間。B：水平速率只影響射程；C、D：忽略空氣阻力時下落時間與質量無關。',
   r'The time of fall depends only on the vertical motion: $h=\frac12gt^2$, $t=\sqrt{\dfrac{2h}{g}}$. Lowering the point of projection shortens the time. B: the horizontal speed only affects the range; C, D: without air resistance the time of fall does not depend on mass.')

# I27 中
mc(2, r'一粒鋼珠從枱邊被水平拋出。拋出後 0.50 s，鋼珠的水平位移是 3.0 m，在拋出點之下 1.23 m。拋出後 1.0 s（鋼珠仍未落地），它的水平位移是多少？忽略空氣阻力。',
   r'A steel ball is projected horizontally from the edge of a table. 0.50 s after projection, its horizontal displacement is 3.0 m and it is 1.23 m below the point of projection. 1.0 s after projection (before it lands), what is its horizontal displacement? Neglect air resistance.',
   '6.0 m', ['12 m', '4.9 m', '3.0 m'], 'C',
   r'水平方向勻速，$s_x\propto t$：時間加倍，水平位移加倍，$2\times3.0=6.0$ m。A 用了 $s\propto t^2$（那是垂直方向）；B 是 1.0 s 時的垂直下降 $4\times1.23$；D 以為水平位移不變。',
   r'Horizontal motion is uniform, so $s_x\propto t$: doubling the time doubles the horizontal displacement, $2\times3.0=6.0$ m. A uses $s\propto t^2$ (which applies vertically); B is the vertical drop at 1.0 s, $4\times1.23$; D assumes the horizontal displacement is unchanged.')

# I28 中
t1 = 0.30
y1, y2 = 0.5 * G * t1 ** 2, 0.5 * G * (2 * t1) ** 2
mc(2, r'一個球被水平拋出，在首 0.30 s 內垂直下降了 %s m。在接着的 0.30 s 內（即由 0.30 s 至 0.60 s），它再垂直下降多少？球在 0.60 s 前未落地，忽略空氣阻力。' % f3(y1),
   r'A ball is projected horizontally and falls vertically by %s m in the first 0.30 s. How much farther does it fall vertically in the next 0.30 s (i.e. from 0.30 s to 0.60 s)? The ball does not land before 0.60 s. Neglect air resistance.' % f3(y1),
   f3(y2 - y1) + ' m', [f3(y1) + ' m', f3(2 * y1) + ' m', f3(y2) + ' m'], 'D',
   r'$y\propto t^2$：0.60 s 時總下降 $=4\times%s=%s$ m，所以第二段 0.30 s 內下降 $%s-%s=%s$ m（是第一段的 3 倍）。A 以為垂直方向勻速，每 0.30 s 下降相同；B 以為 $y\propto t$，並把 0.60 s 時的總下降 $2\times%s$ 當作答案；C 是 0.60 s 時的總下降。' % (f3(y1), f3(y2), f3(y2), f3(y1), f3(y2 - y1), f3(y1)),
   r'$y\propto t^2$: the total drop at 0.60 s is $4\times%s=%s$ m, so in the second 0.30 s it falls $%s-%s=%s$ m (3 times the first). A assumes uniform vertical velocity, i.e. the same drop in each 0.30 s; B assumes $y\propto t$ and gives the total drop at 0.60 s, $2\times%s$; C is the total drop at 0.60 s.' % (f3(y1), f3(y2), f3(y2), f3(y1), f3(y2 - y1), f3(y1)))

# I29 中
mst(2, r'一名學生認為：「被水平拋出的球路徑較長，所以比由同一高度同時靜止落下的球遲落地。」以下哪些陳述可以用來說明這說法是錯的？忽略空氣阻力。\par (1) 兩球的初速度垂直分量都是零。\par (2) 兩球的垂直加速度相同。\par (3) 水平速度不會影響垂直方向的運動。',
    r'A student claims: “A ball projected horizontally travels a longer path, so it lands later than a ball released from rest at the same height at the same instant.” Which of the following statements can be used to show that the claim is wrong? Neglect air resistance.\par (1) Both balls have zero initial vertical velocity.\par (2) Both balls have the same vertical acceleration.\par (3) The horizontal velocity does not affect the vertical motion.',
    '123', ['12', '3', '23'], 'B',
    r'下落時間只由垂直運動決定。兩球 $u_y$ 同為零 (1)、$a_y$ 同為 $g$ (2)，而水平速度與垂直運動無關 (3)，所以兩球垂直運動相同，同時落地。三項都需要。',
    r'The time of fall depends only on the vertical motion. Both balls have $u_y=0$ (1) and $a_y=g$ (2), and the horizontal velocity does not affect the vertical motion (3), so their vertical motions are identical and they land together. All three are needed.')
Q[-1]['opts_zh'] = [ST['12'][0], ST['123'][0], ST['3'][0], ST['23'][0]]
Q[-1]['opts_en'] = [ST['12'][1], ST['123'][1], ST['3'][1], ST['23'][1]]
CHECK[-2] = (Q[-1]['opts_zh'], ST['123'][0], 'B'); CHECK[-1] = (Q[-1]['opts_en'], ST['123'][1], 'B')

# I30 難
h, dl = 1.8, 0.10
tX = math.sqrt(2 * h / G)
hY = h - 0.5 * G * (tX - dl) ** 2
mc(3, r'球 X 在離地 1.8 m 處被水平拋出。0.10 s 後，球 Y 在同一高度由靜止落下。當 X 剛到達地面時，Y 離地多高？' + NZ,
   r'Ball X is projected horizontally from a height of 1.8 m above the ground. 0.10 s later, ball Y is released from rest at the same height. When X just reaches the ground, how high above the ground is Y? ' + NE,
   f3(hY) + ' m', ['0 m', f3(h - hY) + ' m', f3(0.5 * G * dl ** 2) + ' m'], 'C',
   r'X 落地時間 $t=\sqrt{\dfrac{2(1.8)}{9.81}}=%s$ s。Y 遲 0.10 s 才開始落下，此時只落了 $%s$ s，下降 $\frac12(9.81)(%s)^2=%s$ m，離地 $1.8-%s=%s$ m。A 以為兩球同時落地；B 是 Y 下降的距離；D 是 Y 在最後 0.10 s 內「少落」的距離的錯誤算法 $\frac12g(0.10)^2$。' % (f3(tX), f3(tX - dl), f3(tX - dl), f3(h - hY), f3(h - hY), f3(hY)),
   r'X lands after $t=\sqrt{\dfrac{2(1.8)}{9.81}}=%s$ s. Y starts 0.10 s later, so it has fallen for only $%s$ s, a drop of $\frac12(9.81)(%s)^2=%s$ m, leaving it $1.8-%s=%s$ m above the ground. A assumes they land together; B is the distance Y has fallen; D wrongly takes the gap as $\frac12g(0.10)^2$.' % (f3(tX), f3(tX - dl), f3(tX - dl), f3(h - hY), f3(h - hY), f3(hY)))

# I31 難：鐵罐
mc(3, r'一部發射器把一個小球水平射向一個掛在電磁鐵下的鐵罐，發射器正對着鐵罐，兩者位於同一高度。小球射出的一刻，電磁鐵斷電，鐵罐由靜止開始落下。假設小球在鐵罐落地前到達鐵罐所在的鉛垂線，並忽略空氣阻力。小球會',
   r'A launcher fires a small ball horizontally towards a tin can hanging from an electromagnet. The launcher points straight at the can and both are at the same height. At the instant the ball is fired, the electromagnet is switched off and the can falls from rest. Assume the ball reaches the vertical line of the can before the can lands, and neglect air resistance. The ball will',
   ('擊中鐵罐。', 'hit the can.'),
   [('在鐵罐上方經過。', 'pass above the can.'), ('在鐵罐下方經過。', 'pass below the can.'), ('只有在射出速率足夠高時才在鐵罐上方經過，否則在下方經過。', 'pass above the can only if it is fast enough, otherwise below it.')], 'A',
   r'小球和鐵罐的垂直運動相同（$u_y=0$、加速度 $g$），任何時刻兩者下降的距離相同，所以小球到達鐵罐所在的鉛垂線時，兩者仍同高，小球擊中鐵罐，與射出速率無關（只要在落地前到達）。B 以為小球不會下降；C 以為小球下降得比鐵罐快；D 以為速率會影響垂直運動。',
   r'The ball and the can have the same vertical motion ($u_y=0$, acceleration $g$), so at every instant they have fallen the same distance. When the ball reaches the can’s vertical line they are still at the same height and the ball hits the can, whatever its speed (as long as it gets there before landing). B assumes the ball does not fall; C assumes the ball falls faster than the can; D assumes the speed affects the vertical motion.')

# I32 中：高度 4 倍
mc(2, r'球 X 從高度 $h$ 被水平拋出，球 Y 從高度 $4h$ 以相同速率被水平拋出。忽略空氣阻力。X 和 Y 在空中的時間之比 $t_X:t_Y$ 是',
   r'Ball X is projected horizontally from a height $h$, and ball Y is projected horizontally at the same speed from a height $4h$. Neglect air resistance. The ratio of their times of flight $t_X:t_Y$ is',
   '1 : 2', ['1 : 4', '1 : 1', '2 : 1'], 'D',
   r'$t=\sqrt{\dfrac{2h}{g}}\propto\sqrt{h}$，高度 4 倍，時間 2 倍，$t_X:t_Y=1:2$。A 以為 $t\propto h$；B 以為速率相同便時間相同；C 把比倒轉了。',
   r'$t=\sqrt{\dfrac{2h}{g}}\propto\sqrt{h}$: 4 times the height gives 2 times the time, so $t_X:t_Y=1:2$. A assumes $t\propto h$; B assumes the same speed means the same time; C inverts the ratio.')
Q[-1]['opts'] = ['1 : 4', '1 : 1', '2 : 1', '1 : 2']

# I33 難
mc(3, r'球 X 從高度 $h$ 以速率 $u$ 被水平拋出，水平射程為 $R$。球 Y 從高度 $4h$ 以速率 $\dfrac{u}{2}$ 被水平拋出。忽略空氣阻力。Y 的水平射程是',
   r'Ball X is projected horizontally from a height $h$ at speed $u$ and has a horizontal range $R$. Ball Y is projected horizontally from a height $4h$ at speed $\dfrac{u}{2}$. Neglect air resistance. The horizontal range of Y is',
   '$R$', [r'$\dfrac{R}{2}$', '$2R$', '$4R$'], 'B',
   r'$t\propto\sqrt{h}$：Y 的時間是 X 的 2 倍；射程 $=ut$：$\dfrac{u}{2}\times2t=ut=R$。A 只考慮速率減半；C 只考慮時間加倍；D 以為時間與高度成正比，又忽略了速率減半。',
   r'$t\propto\sqrt{h}$: Y’s time is twice X’s; range $=ut$: $\dfrac{u}{2}\times2t=ut=R$. A considers only the halved speed; C considers only the doubled time; D takes the time as proportional to the height and ignores the halved speed.')


# =====================================================================
# 平拋運動：MC（17 題）
# =====================================================================
T = 'horiz'

# H1 易  錯誤選項次序：A B D
h = 0.45
t = math.sqrt(2 * h / G)
mc(1, r'一粒乒乓球從 0.45 m 高的木箱頂邊緣水平滾出。乒乓球由離開木箱至到達地面需時多少？' + NZ,
   r'A table-tennis ball rolls horizontally off the top edge of a wooden box 0.45 m high. How long does the ball take to reach the floor after leaving the box? ' + NE,
   f3(t) + ' s', [f3(math.sqrt(h / G)) + ' s', f3(2 * h / G) + ' s', f3(h / G) + ' s'], 'C',
   r'垂直方向 $u_y=0$：$h=\frac12gt^2$，$t=\sqrt{\dfrac{2(0.45)}{9.81}}=%s$ s。A 漏了 $\frac12$ 中的 2（用了 $\sqrt{h/g}$）；B 忘記開方；D 用了 $\dfrac{h}{g}$。' % f3(t),
   r'Vertically $u_y=0$: $h=\frac12gt^2$, $t=\sqrt{\dfrac{2(0.45)}{9.81}}=%s$ s. A drops the factor 2 (uses $\sqrt{h/g}$); B forgets the square root; D uses $\dfrac{h}{g}$.' % f3(t))

# H2 易
h, u = 0.60, 2.0
t = math.sqrt(2 * h / G)
mc(1, r'魚缸側面有一個小孔，小孔離地 0.60 m。水以 2.0 m s$^{-1}$ 的速率從小孔水平射出。視水為一連串質點，水落地處與魚缸側面的水平距離是多少？' + NZ,
   r'There is a small hole in the side of a fish tank, 0.60 m above the floor. Water leaves the hole horizontally at 2.0 m s$^{-1}$. Treating the water as a stream of particles, what is the horizontal distance from the side of the tank to where the water lands? ' + NE,
   f3(u * t) + ' m', [f3(t) + ' m', f3(u * math.sqrt(h / G)) + ' m', f3(2 * u * t) + ' m'], 'D',
   r'$t=\sqrt{\dfrac{2(0.60)}{9.81}}=%s$ s，射程 $=ut=2.0\times%s=%s$ m。A 把時間的數值當作距離；B 用了 $t=\sqrt{h/g}$；C 把射程多乘了 2。' % (f3(t), f3(t), f3(u * t)),
   r'$t=\sqrt{\dfrac{2(0.60)}{9.81}}=%s$ s, range $=ut=2.0\times%s=%s$ m. A gives the value of the time as a distance; B uses $t=\sqrt{h/g}$; C doubles the range.' % (f3(t), f3(t), f3(u * t)))

# H3 中  由射程反求速率
h, R = 0.92, 0.95
t = math.sqrt(2 * h / G)
mc(2, r'一粒彈珠從 0.92 m 高的枱邊水平滾出，落在離枱邊正下方 0.95 m 的地面上。彈珠離開枱邊時的速率是多少？' + NZ,
   r'A marble rolls horizontally off the edge of a table 0.92 m high and lands on the floor 0.95 m from the point directly below the edge. What was the speed of the marble as it left the table? ' + NE,
   f3(R / t) + ' ' + MS, [f3(R / math.sqrt(h / G)) + ' ' + MS, f3(R / (2 * t)) + ' ' + MS, f3(R * t) + ' ' + MS], 'B',
   r'先由垂直方向求時間：$t=\sqrt{\dfrac{2(0.92)}{9.81}}=%s$ s；水平：$u=\dfrac{0.95}{%s}=%s$ m s$^{-1}$。A 用了 $t=\sqrt{h/g}$；C 把時間加倍（以為是上升再下降）；D 把射程乘以時間。' % (f3(t), f3(t), f3(R / t)),
   r'First find the time from the vertical motion: $t=\sqrt{\dfrac{2(0.92)}{9.81}}=%s$ s; horizontally: $u=\dfrac{0.95}{%s}=%s$ m s$^{-1}$. A uses $t=\sqrt{h/g}$; C doubles the time (as if it went up and down); D multiplies the range by the time.' % (f3(t), f3(t), f3(R / t)))

# H4 中  飛鏢下降
u, d = 12.0, 2.4
t = d / u
mc(2, r'一名學生把飛鏢正對着鏢靶的靶心水平擲出，擲出速率為 12 m s$^{-1}$，擲出點與鏢靶的水平距離為 2.4 m。飛鏢會擊中靶心之下多遠的位置？' + NZ,
   r'A student throws a dart horizontally, aimed directly at the bullseye of a dartboard, at 12 m s$^{-1}$. The point of release is 2.4 m horizontally from the board. How far below the bullseye does the dart hit? ' + NE,
   f3(0.5 * G * t * t) + ' m', [f3(G * t * t) + ' m', f3(G * t) + ' m', f3(0.25 * G * t * t) + ' m'], 'A',
   r'水平：$t=\dfrac{2.4}{12}=0.20$ s；垂直：$y=\frac12gt^2=\frac12(9.81)(0.20)^2=%s$ m。B 漏了 $\frac12$；C 計算的是 $gt$（速度，不是位移）；D 多除了 2。' % f3(0.5 * G * t * t),
   r'Horizontally: $t=\dfrac{2.4}{12}=0.20$ s; vertically: $y=\frac12gt^2=\frac12(9.81)(0.20)^2=%s$ m. B leaves out the $\frac12$; C calculates $gt$ (a velocity, not a displacement); D divides by 2 once too often.' % f3(0.5 * G * t * t))

# H5 中  無人機
mst(2, r'一架無人機以恆定速度水平飛行，並放下一個小包裹。忽略空氣阻力。在包裹落地前，以下哪些陳述是正確的？\par (1) 包裹一直位於無人機的正下方。\par (2) 站在地面的人看到包裹沿鉛垂直線落下。\par (3) 包裹速度的水平分量等於無人機的速度。',
    r'A drone flying horizontally with constant velocity releases a small parcel. Neglect air resistance. Before the parcel lands, which of the following statements is/are correct?\par (1) The parcel is always directly below the drone.\par (2) A person standing on the ground sees the parcel fall along a vertical straight line.\par (3) The horizontal component of the velocity of the parcel equals the velocity of the drone.',
    '13', ['1', '12', '123'], 'C',
    r'包裹離開時具有無人機的水平速度，空中沒有水平力，水平速度保持不變並等於無人機的速度，(3) 正確；所以兩者水平位移相同，包裹一直在無人機正下方，(1) 正確。(2) 錯：地面的人看到包裹一面向前移動一面下落，路徑是拋物線。',
    r'The parcel leaves with the drone’s horizontal velocity; with no horizontal force this stays constant and equal to the drone’s velocity — (3) is correct; so they have the same horizontal displacement and the parcel is always directly below the drone — (1) is correct. (2) is wrong: a person on the ground sees the parcel move forwards as it falls, along a parabola.')

# H6 中  射程三倍
mc(2, r'一個球從某高度以某速率被水平拋出。若拋出速率不變，要把水平射程增至原來的 3 倍，拋出高度要變為原來的多少倍？忽略空氣阻力。',
   r'A ball is projected horizontally from a certain height at a certain speed. With the speed unchanged, to make the horizontal range 3 times as large, how many times the original height must the height of projection become? Neglect air resistance.',
   ('9 倍', '9 times'), [('3 倍', '3 times'), (r'$\sqrt{3}$ 倍', r'$\sqrt{3}$ times'), ('6 倍', '6 times')], 'D',
   r'射程 $R=ut=u\sqrt{\dfrac{2h}{g}}\propto\sqrt{h}$。要 $R$ 變 3 倍，$\sqrt{h}$ 要變 3 倍，$h$ 要變 9 倍。A 以為 $R\propto h$；B 把關係倒轉成 $h\propto\sqrt{R}$；C 以為要 $2\times3$。',
   r'Range $R=ut=u\sqrt{\dfrac{2h}{g}}\propto\sqrt{h}$. For $R$ to triple, $\sqrt{h}$ must triple, so $h$ must be 9 times. A assumes $R\propto h$; B inverts the relation to $h\propto\sqrt{R}$; C takes $2\times3$.')

# H7 難  離地 1.0 m 時的水平距離
h, u, y = 2.5, 4.0, 1.0
t = math.sqrt(2 * (h - y) / G)
mc(3, r'一個球從離地 2.5 m 處以 4.0 m s$^{-1}$ 被水平拋出。當球離地 1.0 m 時，它與拋出點的水平距離是多少？' + NZ,
   r'A ball is projected horizontally at 4.0 m s$^{-1}$ from a point 2.5 m above the ground. When the ball is 1.0 m above the ground, what is its horizontal distance from the point of projection? ' + NE,
   f3(u * t) + ' m', [f3(u * math.sqrt(2 * y / G)) + ' m', f3(u * math.sqrt(2 * h / G)) + ' m', f3(u * (h - y)) + ' m'], 'B',
   r'離地 1.0 m 時球已下降 $2.5-1.0=1.5$ m：$t=\sqrt{\dfrac{2(1.5)}{9.81}}=%s$ s，水平距離 $=4.0\times%s=%s$ m。A 把下降距離當作 1.0 m；C 是落地時的射程；D 把 1.5 m 當作時間。' % (f3(t), f3(t), f3(u * t)),
   r'When 1.0 m above the ground the ball has fallen $2.5-1.0=1.5$ m: $t=\sqrt{\dfrac{2(1.5)}{9.81}}=%s$ s, horizontal distance $=4.0\times%s=%s$ m. A takes the drop as 1.0 m; C is the range on landing; D treats 1.5 m as a time.' % (f3(t), f3(t), f3(u * t)))

# H8 易  由時間求高度
t = 0.60
mc(1, r'一個沙包從窗台被水平拋出，0.60 s 後落地。窗台離地多高？' + NZ,
   r'A beanbag is thrown horizontally from a window sill and lands 0.60 s later. How high is the window sill above the ground? ' + NE,
   f3(0.5 * G * t * t) + ' m', [f3(G * t * t) + ' m', f3(G * t) + ' m', f3(0.25 * G * t * t) + ' m'], 'D',
   r'$h=\frac12gt^2=\frac12(9.81)(0.60)^2=%s$ m。A 漏了 $\frac12$；B 計算的是 $gt$（落地時速度的垂直分量）；C 多除了 2。' % f3(0.5 * G * t * t),
   r'$h=\frac12gt^2=\frac12(9.81)(0.60)^2=%s$ m. A leaves out the $\frac12$; B calculates $gt$ (the vertical velocity on landing); C divides by 2 once too often.' % f3(0.5 * G * t * t))

# H9 中  不同樓層
R1, h1, h2 = 6.0, 8.0, 18.0
R2 = R1 * math.sqrt(h2 / h1)
mc(2, r'一名學生在離地 8.0 m 的露台把一個球水平拋出，球落在離大廈 6.0 m 的地面上。他在同一大廈離地 18.0 m 的另一露台以相同速率把球水平拋出。球會落在離大廈多遠的地面上？忽略空氣阻力。',
   r'From a balcony 8.0 m above the ground, a student throws a ball horizontally; it lands 6.0 m from the building. From another balcony of the same building, 18.0 m above the ground, he throws the ball horizontally at the same speed. How far from the building does it land? Neglect air resistance.',
   f3(R2) + ' m', [f3(R1 * h2 / h1) + ' m', f3(R1 * math.sqrt(h1 / h2)) + ' m', f3(R1) + ' m'], 'C',
   r'$R=u\sqrt{\dfrac{2h}{g}}\propto\sqrt{h}$：$R_2=6.0\times\sqrt{\dfrac{18.0}{8.0}}=6.0\times1.5=%s$ m。A 以為 $R\propto h$；B 把比倒轉了；D 以為速率相同便射程相同。' % f3(R2),
   r'$R=u\sqrt{\dfrac{2h}{g}}\propto\sqrt{h}$: $R_2=6.0\times\sqrt{\dfrac{18.0}{8.0}}=6.0\times1.5=%s$ m. A assumes $R\propto h$; B inverts the ratio; D assumes the same speed gives the same range.' % f3(R2))

# H10 難  松鼠
h, d = 1.6, 1.2
t = math.sqrt(2 * h / G)
mc(3, r'一隻松鼠從樹枝 X 水平跳出，要落在另一條樹枝 Y 上。Y 比 X 低 1.6 m，兩者的水平距離為 1.2 m。視松鼠為一質點，牠跳出時的速率最少要多少？' + NZ,
   r'A squirrel jumps horizontally from branch X to land on another branch Y. Y is 1.6 m lower than X and the horizontal distance between them is 1.2 m. Treating the squirrel as a particle, what is the minimum speed with which it must jump? ' + NE,
   f3(d / t) + ' ' + MS, [f3(d / math.sqrt(h / G)) + ' ' + MS, f3(d / h) + ' ' + MS, f3(d / t / 2) + ' ' + MS], 'A',
   r'下降 1.6 m 需時 $t=\sqrt{\dfrac{2(1.6)}{9.81}}=%s$ s；在這段時間內最少要水平移動 1.2 m：$u=\dfrac{1.2}{%s}=%s$ m s$^{-1}$。B 用了 $t=\sqrt{h/g}$；C 把 $\dfrac{1.2}{1.6}$ 當作速率；D 多除了 2。' % (f3(t), f3(t), f3(d / t)),
   r'Falling 1.6 m takes $t=\sqrt{\dfrac{2(1.6)}{9.81}}=%s$ s; in this time it must move at least 1.2 m horizontally: $u=\dfrac{1.2}{%s}=%s$ m s$^{-1}$. B uses $t=\sqrt{h/g}$; C treats $\dfrac{1.2}{1.6}$ as a speed; D divides by 2 once too often.' % (f3(t), f3(t), f3(d / t)))

# H11 難  樓梯
u, sh, sd = 2.8, 0.20, 0.30
kk = 1
while u * math.sqrt(2 * sh * kk / G) > sd * kk:
    kk += 1
assert kk == 4
def stairs(L):
    b = ''
    for k in range(6):
        b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (k * 0.9, -k * 0.6, (k + 1) * 0.9, -k * 0.6, (k + 1) * 0.9, -(k + 1) * 0.6)
    b += r'\draw[thick] (-1.0,0) -- (0,0);'
    b += ball(0.78, 0.1) + vec(0.92, 0.1, 0.8, 0, '2.8 m s$^{-1}$', 'above')
    for k in range(1, 6):
        b += lab((k + 0.5) * 0.9, -k * 0.6 - 0.03, Z(L, '第 %d 級' % k, 'step %d' % k), 'below', r'\scriptsize')
    b += dh(2.7, 3.6, -1.5, '0.30 m', 'above') + gl(2.7, -1.8, 2.7, -1.38) + gl(3.6, -1.8, 3.6, -1.38)
    b += dv(5.75, -3.0, -3.6, '0.20 m', 'right') + gl(5.4, -3.0, 5.85, -3.0) + gl(5.4, -3.6, 5.85, -3.6)
    return pic(b)
mc(3, r'一個球以 2.8 m s$^{-1}$ 的速率從樓梯頂水平滾出，如圖所示。每級樓梯高 0.20 m、深 0.30 m。球最先撞到哪一級樓梯？' + NZ,
   r'A ball rolls horizontally off the top of a staircase at 2.8 m s$^{-1}$, as shown. Each step is 0.20 m high and 0.30 m deep. Which step does the ball hit first? ' + NE,
   ('第 4 級', 'Step 4'), [('第 3 級', 'Step 3'), ('第 5 級', 'Step 5'), ('第 6 級', 'Step 6')], 'B',
   r'球下降到第 $n$ 級的高度（$0.20n$ m）時，水平距離 $x=2.8\sqrt{\dfrac{2(0.20n)}{9.81}}$。若 $x\le0.30n$，球便落在第 $n$ 級。$n=3$：$x=%s$ m $>0.90$ m，越過第 3 級；$n=4$：$x=%s$ m $\le1.20$ m，所以撞到第 4 級。A 沒有檢查球在第 3 級邊緣時是否已下降足夠（其實已越過該級）；C、D 估計時間時用錯了公式（例如 $t=\sqrt{h/g}$）。' % (f3(u * math.sqrt(0.4 * 3 / G)), f3(u * math.sqrt(0.4 * 4 / G))),
   r'When the ball has fallen to the level of step $n$ ($0.20n$ m), its horizontal distance is $x=2.8\sqrt{\dfrac{2(0.20n)}{9.81}}$. If $x\le0.30n$ the ball lands on step $n$. $n=3$: $x=%s$ m $>0.90$ m, so it clears step 3; $n=4$: $x=%s$ m $\le1.20$ m, so it hits step 4. A does not check whether the ball has fallen far enough by the edge of step 3 (it clears it); C and D come from using a wrong formula for the time (e.g. $t=\sqrt{h/g}$).' % (f3(u * math.sqrt(0.4 * 3 / G)), f3(u * math.sqrt(0.4 * 4 / G))),
   fig_zh=stairs('zh'), fig_en=stairs('en'))

# H12 中  排球扣殺
h, u = 2.9, 20.0
t = math.sqrt(2 * h / G)
mc(2, r'一名排球員在離地 2.9 m 處把排球以 20 m s$^{-1}$ 水平扣出。排球落地處與扣球點正下方的水平距離是多少？' + NZ,
   r'A volleyball player spikes the ball horizontally at 20 m s$^{-1}$ from 2.9 m above the floor. What is the horizontal distance from the point directly below where the ball is hit to where it lands? ' + NE,
   f3(u * t) + ' m', [f3(u * math.sqrt(h / G)) + ' m', f3(u * t / 2) + ' m', f3(2 * u * t) + ' m'], 'D',
   r'$t=\sqrt{\dfrac{2(2.9)}{9.81}}=%s$ s，水平距離 $=20\times%s=%s$ m。A 用了 $t=\sqrt{h/g}$；B 把時間減半；C 把時間加倍。' % (f3(t), f3(t), f3(u * t)),
   r'$t=\sqrt{\dfrac{2(2.9)}{9.81}}=%s$ s, horizontal distance $=20\times%s=%s$ m. A uses $t=\sqrt{h/g}$; B halves the time; C doubles the time.' % (f3(t), f3(t), f3(u * t)))

# H13 中
mst(2, r'一塊石以某速率從枱邊被水平推出。現把枱升高，再以相同速率把石水平推出。忽略空氣阻力。與原來比較，以下哪些陳述是正確的？\par (1) 石在空中的時間較長。\par (2) 石的水平射程較遠。\par (3) 石落地時速度的水平分量較大。',
    r'A stone is pushed horizontally off the edge of a table at a certain speed. The table is now raised, and the stone is pushed off horizontally at the same speed. Neglect air resistance. Compared with before, which of the following statements is/are correct?\par (1) The stone is in the air for a longer time.\par (2) The horizontal range is longer.\par (3) The horizontal component of the velocity on landing is larger.',
    '12', ['1', '23', '123'], 'C',
    r'$t=\sqrt{\dfrac{2h}{g}}$，$h$ 增加，$t$ 增加，(1) 正確；射程 $=ut$，$u$ 不變而 $t$ 增加，射程較遠，(2) 正確。(3) 錯：水平方向沒有力，速度的水平分量一直等於推出速率，與高度無關（變大的是垂直分量）。',
    r'$t=\sqrt{\dfrac{2h}{g}}$: $h$ increases so $t$ increases — (1) is correct; range $=ut$ with $u$ unchanged and $t$ larger, so the range is longer — (2) is correct. (3) is wrong: there is no horizontal force, so the horizontal component always equals the speed of projection, whatever the height (it is the vertical component that is larger).')

# H14 易  硬幣
h, u = 0.95, 1.4
t = math.sqrt(2 * h / G)
mc(1, r'一枚硬幣以 1.4 m s$^{-1}$ 的速率從 0.95 m 高的櫃枱邊滑出（離開時速度水平）。硬幣落地處與櫃枱邊正下方的距離是多少？' + NZ,
   r'A coin slides off the edge of a counter 0.95 m high at 1.4 m s$^{-1}$ (moving horizontally as it leaves). How far from the point directly below the edge does the coin land? ' + NE,
   f3(u * t) + ' m', [f3(u * t / 2) + ' m', f3(t) + ' m', f3(2 * u * t) + ' m'], 'B',
   r'$t=\sqrt{\dfrac{2(0.95)}{9.81}}=%s$ s，距離 $=1.4\times%s=%s$ m。A 把時間減半；C 把時間的數值當作距離；D 把時間加倍。' % (f3(t), f3(t), f3(u * t)),
   r'$t=\sqrt{\dfrac{2(0.95)}{9.81}}=%s$ s, distance $=1.4\times%s=%s$ m. A halves the time; C gives the value of the time as a distance; D doubles the time.' % (f3(t), f3(t), f3(u * t)))

# H15 難  撞牆高度
H, d, u = 20.0, 12.0, 8.0
t = d / u
yd = 0.5 * G * t * t
assert math.sqrt(2 * H / G) > t
mc(3, r'一名學生在 20 m 高的大廈頂把一個球以 8.0 m s$^{-1}$ 水平拋向對面一幅高牆，牆與大廈相距 12 m。球擊中牆上離地多高的位置？' + NZ,
   r'From the top of a building 20 m high, a student throws a ball horizontally at 8.0 m s$^{-1}$ towards a tall wall 12 m away. At what height above the ground does the ball hit the wall? ' + NE,
   f3(H - yd) + ' m', [f3(yd) + ' m', f3(H - G * t) + ' m', f3(H - 0.5 * G * t) + ' m'], 'D',
   r'水平：$t=\dfrac{12}{8.0}=1.5$ s（球需 $\sqrt{\dfrac{2(20)}{9.81}}=%s$ s 才落地，所以會先撞牆）。垂直：下降 $\frac12(9.81)(1.5)^2=%s$ m，離地 $20-%s=%s$ m。A 是下降的距離；B 用了 $gt$；C 忘了把 $t$ 平方。' % (f3(math.sqrt(2 * H / G)), f3(yd), f3(yd), f3(H - yd)),
   r'Horizontally: $t=\dfrac{12}{8.0}=1.5$ s (the ball needs $\sqrt{\dfrac{2(20)}{9.81}}=%s$ s to land, so it hits the wall first). Vertically: it falls $\frac12(9.81)(1.5)^2=%s$ m, so it is $20-%s=%s$ m above the ground. A is the drop; B uses $gt$; C forgets to square $t$.' % (f3(math.sqrt(2 * H / G)), f3(yd), f3(yd), f3(H - yd)))

# H16 中  落地時垂直速度
h, u = 3.2, 5.0
vy = math.sqrt(2 * G * h)
mc(2, r'一個球從 3.2 m 高處以 5.0 m s$^{-1}$ 被水平拋出。球落地前一刻，其速度的垂直分量的大小是多少？' + NZ,
   r'A ball is projected horizontally at 5.0 m s$^{-1}$ from a height of 3.2 m. Just before it lands, what is the magnitude of the vertical component of its velocity? ' + NE,
   f3(vy) + ' ' + MS, [f3(math.hypot(u, vy)) + ' ' + MS, '5.00 ' + MS, f3(2 * G * h) + ' ' + MS], 'C',
   r'垂直方向：$v_y^2=u_y^2+2gh=0+2(9.81)(3.2)$，$v_y=%s$ m s$^{-1}$，與水平速度無關。A 是落地時的速率 $\sqrt{5.0^2+v_y^2}$；B 是水平分量；D 忘了開方。' % f3(vy),
   r'Vertically: $v_y^2=u_y^2+2gh=0+2(9.81)(3.2)$, $v_y=%s$ m s$^{-1}$, independent of the horizontal velocity. A is the speed on landing $\sqrt{5.0^2+v_y^2}$; B is the horizontal component; D forgets the square root.' % f3(vy))

# H17 易  方程
mst(1, r'一個球從高度 $h$ 以速率 $u$ 被水平拋出，在空中的時間為 $t$，水平射程為 $R$。忽略空氣阻力。以下哪些方程是正確的？\par (1) $h=\frac12gt^2$\par (2) $R=ut$\par (3) $h=ut$',
    r'A ball is projected horizontally at speed $u$ from a height $h$. Its time of flight is $t$ and its horizontal range is $R$. Neglect air resistance. Which of the following equations is/are correct?\par (1) $h=\frac12gt^2$\par (2) $R=ut$\par (3) $h=ut$',
    '12', ['1', '13', '123'], 'A',
    r'垂直方向由靜止勻加速：$h=\frac12gt^2$，(1) 正確；水平方向勻速：$R=ut$，(2) 正確。(3) 錯：$u$ 是水平速度，不能用來計算垂直距離——這是「用水平速度求時間」的常見錯誤。',
    r'Vertically the ball accelerates uniformly from rest: $h=\frac12gt^2$ — (1) is correct; horizontally the motion is uniform: $R=ut$ — (2) is correct. (3) is wrong: $u$ is the horizontal velocity and cannot be used for the vertical distance — the common mistake of using the horizontal velocity to find the time.')


# =====================================================================
# 短計算 S
# =====================================================================
T = 'indep'
u, t = 2.4, 0.35
s(1, 2, 3, r'一粒彈珠以 2.4 m s$^{-1}$ 的速率從枱邊水平滾出。離開枱邊後 0.35 s（彈珠仍未落地），它與枱邊的水平距離是多少？忽略空氣阻力。',
  r'A marble rolls horizontally off the edge of a table at 2.4 m s$^{-1}$. 0.35 s after leaving the edge (before it lands), what is its horizontal distance from the edge? Neglect air resistance.',
  r'水平方向沒有力，水平速度不變 \quad 1M\\$s_x=u_xt=2.4\times0.35=%s$ m \quad 1A' % f3(u * t),
  r'No horizontal force, so the horizontal velocity is constant \quad 1M\\$s_x=u_xt=2.4\times0.35=%s$ m \quad 1A' % f3(u * t))

t = 0.45
s(1, 2, 3, r'一名學生在橋上把一顆小石以 6.0 m s$^{-1}$ 水平彈出。彈出後 0.45 s（小石仍未落到水面），它在彈出點之下多遠？' + NZ,
  r'On a bridge, a student flicks a pebble horizontally at 6.0 m s$^{-1}$. 0.45 s after it is flicked (before it reaches the water), how far below the point of projection is it? ' + NE,
  r'垂直方向 $u_y=0$：$s_y=\frac12gt^2$ \quad 1M\\$=\frac12(9.81)(0.45)^2=%s$ m（與 6.0 m s$^{-1}$ 無關） \quad 1A' % f3(0.5 * G * t * t),
  r'Vertically $u_y=0$: $s_y=\frac12gt^2$ \quad 1M\\$=\frac12(9.81)(0.45)^2=%s$ m (independent of 6.0 m s$^{-1}$) \quad 1A' % f3(0.5 * G * t * t))

t = 0.90
s(1, 2, 3, r'一個球以 6.0 m s$^{-1}$ 從崖頂被水平拋出。求拋出後 0.90 s（球仍未落地）其速度的垂直分量及水平分量。' + NZ,
  r'A ball is projected horizontally at 6.0 m s$^{-1}$ from the top of a cliff. Find the vertical and horizontal components of its velocity 0.90 s after projection (before it lands). ' + NE,
  r'垂直：$v_y=gt=9.81\times0.90=%s$ m s$^{-1}$（向下） \quad 1A\\水平：不變，$v_x=6.0$ m s$^{-1}$ \quad 1A' % f3(G * t),
  r'Vertical: $v_y=gt=9.81\times0.90=%s$ m s$^{-1}$ (downwards) \quad 1A\\Horizontal: unchanged, $v_x=6.0$ m s$^{-1}$ \quad 1A' % f3(G * t))

t = 0.70
s(2, 2, 3, r'在同一時刻，兩個球從同一點分別以 2.0 m s$^{-1}$ 和 5.0 m s$^{-1}$ 向同一方向被水平拋出。求 0.70 s 後（兩球仍未落地）兩球之間的距離。忽略空氣阻力。',
  r'At the same instant, two balls are projected horizontally in the same direction from the same point at 2.0 m s$^{-1}$ and 5.0 m s$^{-1}$ respectively. Find the distance between them 0.70 s later (before either lands). Neglect air resistance.',
  r'兩球垂直運動相同，一直同高，距離 = 水平位移之差 \quad 1M\\$(5.0-2.0)\times0.70=%s$ m \quad 1A' % f3(3 * t),
  r'Same vertical motion, so they stay at the same height; distance = difference in horizontal displacements \quad 1M\\$(5.0-2.0)\times0.70=%s$ m \quad 1A' % f3(3 * t))

T5, dx5 = 0.040, 3.2
s(2, 3, 4, r'一個被水平拋出的球以頻閃攝影拍攝，閃光每隔 0.040 s 一次，第一個影像是在拋出的一刻拍下的。相鄰影像之間的水平距離都是 3.2 cm。求球的水平速率，以及第 1 個與第 3 個影像之間的垂直距離。' + NZ,
  r'A ball projected horizontally is photographed with a stroboscope flashing every 0.040 s; the first image is taken at the instant of projection. The horizontal distance between successive images is 3.2 cm each. Find the horizontal speed of the ball and the vertical distance between the 1st and 3rd images. ' + NE,
  r'$u=\dfrac{0.032}{0.040}=%s$ m s$^{-1}$ \quad 1A\\第 3 個影像在 $t=0.080$ s：$y=\frac12(9.81)(0.080)^2$ \quad 1M\\$=%s$ m（%s cm） \quad 1A' % (f3(0.032 / T5), sf(0.5 * G * 0.08 ** 2, 3), f3(0.5 * G * 0.08 ** 2 * 100)),
  r'$u=\dfrac{0.032}{0.040}=%s$ m s$^{-1}$ \quad 1A\\The 3rd image is at $t=0.080$ s: $y=\frac12(9.81)(0.080)^2$ \quad 1M\\$=%s$ m (%s cm) \quad 1A' % (f3(0.032 / T5), sf(0.5 * G * 0.08 ** 2, 3), f3(0.5 * G * 0.08 ** 2 * 100)))

ux, uy = 5.0, 7.0
tt = uy / G
s(2, 3, 4, r'一個球從地面射出，初速度的水平分量為 5.0 m s$^{-1}$，垂直分量為 7.0 m s$^{-1}$（向上）。求球到達最高點所需的時間，以及此時它與射出點的水平距離。' + NZ,
  r'A ball is projected from the ground with an initial velocity whose horizontal component is 5.0 m s$^{-1}$ and vertical component is 7.0 m s$^{-1}$ (upwards). Find the time taken to reach the highest point and the horizontal distance from the point of projection at that moment. ' + NE,
  r'最高點 $v_y=0$：$0=7.0-9.81t$ \quad 1M\\$t=%s$ s \quad 1A\\$s_x=5.0\times%s=%s$ m \quad 1A' % (f3(tt), f3(tt), f3(ux * tt)),
  r'At the highest point $v_y=0$: $0=7.0-9.81t$ \quad 1M\\$t=%s$ s \quad 1A\\$s_x=5.0\times%s=%s$ m \quad 1A' % (f3(tt), f3(tt), f3(ux * tt)))

v, w = 3.0, 4.9
tt = 2 * w / G
s(2, 3, 4, r'一名學生站在滑板上以 3.0 m s$^{-1}$ 的恆定速度沿水平路面滑行。他把一個球以 4.9 m s$^{-1}$（相對自己）鉛垂向上拋出，其後在同一高度接回球。求球在空中期間學生滑行的距離。' + NZ,
  r'A student on a skateboard moves at a constant velocity of 3.0 m s$^{-1}$ along a level road. He throws a ball vertically upwards at 4.9 m s$^{-1}$ (relative to himself) and later catches it at the same height. Find the distance he travels while the ball is in the air. ' + NE,
  r'垂直：$0=4.9t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\距離 $=3.0\times%s=%s$ m（球的水平速度也是 3.0 m s$^{-1}$，所以落回手中） \quad 1A' % (f3(tt), f3(tt), f3(v * tt)),
  r'Vertically: $0=4.9t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\Distance $=3.0\times%s=%s$ m (the ball also moves horizontally at 3.0 m s$^{-1}$, so it lands back in his hand) \quad 1A' % (f3(tt), f3(tt), f3(v * tt)))

h, u = 1.5, 3.0
t = math.sqrt(2 * h / G)
s(2, 3, 4, r'在同一時刻，球 X 從離地 1.5 m 處由靜止落下，而球 Y 從同一點以 3.0 m s$^{-1}$ 被水平拋出。求兩球落地點之間的距離。' + NZ,
  r'At the same instant, ball X is released from rest 1.5 m above the ground and ball Y is projected horizontally at 3.0 m s$^{-1}$ from the same point. Find the distance between the points where the two balls land. ' + NE,
  r'兩球同時落地：$1.5=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\距離 $=3.0\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)),
  r'Both land at the same time: $1.5=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\Distance $=3.0\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)))

s(1, 2, 3, r'一個球被水平拋出。拋出後 0.50 s，它的水平位移是 2.0 m。求球的水平速率，以及此時它在拋出點之下的垂直距離。' + NZ,
  r'A ball is projected horizontally. 0.50 s after projection, its horizontal displacement is 2.0 m. Find the horizontal speed of the ball and its vertical distance below the point of projection at that moment. ' + NE,
  r'$u=\dfrac{2.0}{0.50}=4.0$ m s$^{-1}$ \quad 1A\\$y=\frac12(9.81)(0.50)^2=%s$ m \quad 1A' % f3(0.5 * G * 0.25),
  r'$u=\dfrac{2.0}{0.50}=4.0$ m s$^{-1}$ \quad 1A\\$y=\frac12(9.81)(0.50)^2=%s$ m \quad 1A' % f3(0.5 * G * 0.25))

H0, u, dx = 4.0, 6.0, 2.0
t = dx / u
yc = H0 - 0.5 * G * t * t
s(3, 3, 5, r'在同一時刻，球 X 從離地 4.0 m 處以 6.0 m s$^{-1}$ 被水平拋向球 Y，而球 Y 在同一高度、水平距離 2.0 m 處由靜止落下。證明兩球會相撞，並求相撞處離地的高度。' + NZ,
  r'At the same instant, ball X is projected horizontally at 6.0 m s$^{-1}$ towards ball Y from 4.0 m above the ground, and ball Y is released from rest at the same height, 2.0 m away horizontally. Show that the balls collide and find the height above the ground at which they collide. ' + NE,
  r'X 到達 Y 的鉛垂線需時 $t=\dfrac{2.0}{6.0}=%s$ s；兩球垂直運動相同，此時同高，所以相撞 \quad 1M\\下降 $\frac12(9.81)(%s)^2=%s$ m（小於 4.0 m，未落地） \quad 1M\\高度 $=4.0-%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(H0 - yc), f3(H0 - yc), f3(yc)),
  r'X reaches the vertical line of Y after $t=\dfrac{2.0}{6.0}=%s$ s; both have the same vertical motion so they are at the same height then and collide \quad 1M\\Drop $=\frac12(9.81)(%s)^2=%s$ m (less than 4.0 m, not yet landed) \quad 1M\\Height $=4.0-%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(H0 - yc), f3(H0 - yc), f3(yc)))

ux0, uy0, t = 4.0, 0.0, 0.60
xs_, ys_ = ux0 * t, 0.5 * G * t * t
s(2, 3, 4, r'一件物件以 4.0 m s$^{-1}$ 被水平拋出。求拋出後 0.60 s（物件仍未落地）它與拋出點的直線距離。' + NZ,
  r'An object is projected horizontally at 4.0 m s$^{-1}$. Find its straight-line distance from the point of projection 0.60 s later (before it lands). ' + NE,
  r'水平 $s_x=4.0\times0.60=%s$ m；垂直 $s_y=\frac12(9.81)(0.60)^2=%s$ m \quad 1M+1A\\距離 $=\sqrt{%s^2+%s^2}=%s$ m \quad 1A' % (f3(xs_), f3(ys_), f3(xs_), f3(ys_), f3(math.hypot(xs_, ys_))),
  r'Horizontal $s_x=4.0\times0.60=%s$ m; vertical $s_y=\frac12(9.81)(0.60)^2=%s$ m \quad 1M+1A\\Distance $=\sqrt{%s^2+%s^2}=%s$ m \quad 1A' % (f3(xs_), f3(ys_), f3(xs_), f3(ys_), f3(math.hypot(xs_, ys_))))

g1 = 1.23; g2 = 3.68; dxs = 4.5
Tq = math.sqrt((g2 - g1) / 100 / G)
s(3, 3, 5, r'一個被水平拋出的球以頻閃攝影拍攝，閃光的時間間隔相同。相片中第 1、2 個影像之間的垂直距離為 1.23 cm，第 2、3 個影像之間為 3.68 cm；相鄰影像之間的水平距離都是 4.5 cm（已按實際大小換算）。求閃光的時間間隔及球的水平速率。' + NZ,
  r'A ball projected horizontally is photographed with a stroboscope flashing at equal time intervals. In the photograph, the vertical distance between the 1st and 2nd images is 1.23 cm and between the 2nd and 3rd images is 3.68 cm; the horizontal distance between successive images is 4.5 cm each (converted to actual size). Find the time interval between flashes and the horizontal speed of the ball. ' + NE,
  r'相鄰間隔的垂直距離之差 $\Delta y=gT^2$：$(3.68-1.23)\times10^{-2}=9.81T^2$ \quad 1M\\$T=%s$ s \quad 1A\\$u=\dfrac{0.045}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(Tq, 2), sf(Tq, 2), f3(0.045 / Tq)),
  r'The difference between successive vertical gaps is $\Delta y=gT^2$: $(3.68-1.23)\times10^{-2}=9.81T^2$ \quad 1M\\$T=%s$ s \quad 1A\\$u=\dfrac{0.045}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(Tq, 2), sf(Tq, 2), f3(0.045 / Tq)))

u, vy = 1.6, 2.0
t = vy / G
s(2, 2, 3, r'一粒彈珠以 1.6 m s$^{-1}$ 的速率從高枱邊水平滾出。當它速度的垂直分量達到 2.0 m s$^{-1}$ 時，它與枱邊的水平距離是多少？' + NZ,
  r'A marble rolls horizontally off the edge of a high table at 1.6 m s$^{-1}$. When the vertical component of its velocity reaches 2.0 m s$^{-1}$, what is its horizontal distance from the edge? ' + NE,
  r'垂直：$2.0=9.81t$，$t=%s$ s \quad 1M\\水平：$1.6\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)),
  r'Vertically: $2.0=9.81t$, $t=%s$ s \quad 1M\\Horizontally: $1.6\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)))

T = 'horiz'
h, u = 0.65, 3.2
t = math.sqrt(2 * h / G)
s(1, 3, 4, r'一名滑板手以 3.2 m s$^{-1}$ 的速率從 0.65 m 高的平台邊緣水平滑出。視滑板手為一質點，求他在空中的時間，以及落地點與平台邊緣正下方的距離。' + NZ,
  r'A skateboarder rolls horizontally off the edge of a platform 0.65 m high at 3.2 m s$^{-1}$. Treating him as a particle, find his time in the air and the distance from the point directly below the edge to where he lands. ' + NE,
  r'$0.65=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\距離 $=3.2\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)),
  r'$0.65=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\Distance $=3.2\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)))

u, R = 1.8, 0.75
t = R / u
s(1, 2, 3, r'一個噴泉的出水口把水以 1.8 m s$^{-1}$ 水平射出，水落在離出水口正下方 0.75 m 的水池面上。視水為一連串質點，求出水口在水池面之上的高度。' + NZ,
  r'A fountain spout shoots water horizontally at 1.8 m s$^{-1}$; the water lands on the pool surface 0.75 m from the point directly below the spout. Treating the water as particles, find the height of the spout above the pool surface. ' + NE,
  r'水平：$t=\dfrac{0.75}{1.8}=%s$ s \quad 1M\\垂直：$h=\frac12(9.81)(%s)^2=%s$ m \quad 1A' % (f3(t), f3(t), f3(0.5 * G * t * t)),
  r'Horizontally: $t=\dfrac{0.75}{1.8}=%s$ s \quad 1M\\Vertically: $h=\frac12(9.81)(%s)^2=%s$ m \quad 1A' % (f3(t), f3(t), f3(0.5 * G * t * t)))

h, R = 1.10, 2.6
t = math.sqrt(2 * h / G)
s(2, 2, 3, r'一部玩具發射器在離地 1.10 m 處把一顆膠粒水平射出，膠粒落在離發射器正下方 2.6 m 的地面上。求膠粒射出時的速率。' + NZ,
  r'A toy launcher 1.10 m above the floor fires a plastic pellet horizontally. The pellet lands on the floor 2.6 m from the point directly below the launcher. Find the speed at which the pellet is fired. ' + NE,
  r'$1.10=\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\$u=\dfrac{2.6}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(R / t)),
  r'$1.10=\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\$u=\dfrac{2.6}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(R / t)))

h0, u, dn, hn = 2.6, 25.0, 11.9, 0.914
t = dn / u
yb = h0 - 0.5 * G * t * t
assert yb > hn
s(3, 3, 5, r'一名網球員在離地 2.6 m 處把網球以 25 m s$^{-1}$ 水平擊出，射向前方 11.9 m 處、高 0.914 m 的球網。判斷網球能否越過球網，並寫出網球經過球網時比網頂高（或低）多少。' + NZ,
  r'A tennis player hits a ball horizontally at 25 m s$^{-1}$ from 2.6 m above the ground towards a net 0.914 m high, 11.9 m in front. Determine whether the ball clears the net, and state how far above (or below) the top of the net the ball is as it passes the net. ' + NE,
  r'到達球網需時 $t=\dfrac{11.9}{25}=%s$ s \quad 1M\\下降 $\frac12(9.81)(%s)^2=%s$ m，高度 $=2.6-%s=%s$ m \quad 1M\\比網頂高 $%s$ m，能越過球網 \quad 1A' % (f3(t), f3(t), f3(h0 - yb), f3(h0 - yb), f3(yb), sf(yb - hn, 2)),
  r'Time to reach the net $t=\dfrac{11.9}{25}=%s$ s \quad 1M\\Drop $=\frac12(9.81)(%s)^2=%s$ m, height $=2.6-%s=%s$ m \quad 1M\\It is $%s$ m above the top of the net, so it clears the net \quad 1A' % (f3(t), f3(t), f3(h0 - yb), f3(h0 - yb), f3(yb), sf(yb - hn, 2)))

h, u = 1.2, 0.90
t = math.sqrt(2 * h / G)
s(2, 2, 3, r'包裹以 0.90 m s$^{-1}$ 的速率從輸送帶末端水平飛出，輸送帶末端比下方收集箱的箱底高 1.2 m。求包裹落在箱底的位置與輸送帶末端正下方的水平距離。' + NZ,
  r'Parcels leave the end of a conveyor belt horizontally at 0.90 m s$^{-1}$. The end of the belt is 1.2 m above the bottom of a collecting bin below. Find the horizontal distance from the point directly below the end of the belt to where a parcel lands on the bottom of the bin. ' + NE,
  r'$1.2=\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\距離 $=0.90\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)),
  r'$1.2=\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\Distance $=0.90\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)))

h, R = 15.0, 18.0
t = math.sqrt(2 * h / G)
s(2, 3, 4, r'一個球從 15.0 m 高的天台被水平拋出，落在離大廈 18.0 m 的地面上。求球在空中的時間及拋出時的速率。' + NZ,
  r'A ball is thrown horizontally from a rooftop 15.0 m high and lands on the ground 18.0 m from the building. Find the time of flight and the speed of projection. ' + NE,
  r'$15.0=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$u=\dfrac{18.0}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(R / t)),
  r'$15.0=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$u=\dfrac{18.0}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(R / t)))

s(3, 2, 4, r'球 P 從 1.80 m 高處、球 Q 從 0.45 m 高處被水平拋出，兩球落在地面上同一點，而該點與兩個拋出點正下方的水平距離相同。求 P 與 Q 拋出速率之比 $u_P:u_Q$。忽略空氣阻力。',
  r'Ball P is projected horizontally from a height of 1.80 m and ball Q from a height of 0.45 m. Both land at the same point on the ground, which is the same horizontal distance from the points directly below the two points of projection. Find the ratio of their speeds of projection $u_P:u_Q$. Neglect air resistance.',
  r'$t\propto\sqrt{h}$：$\dfrac{t_P}{t_Q}=\sqrt{\dfrac{1.80}{0.45}}=2$ \quad 1M\\射程相同，$u\propto\dfrac{1}{t}$：$u_P:u_Q=1:2$ \quad 1A',
  r'$t\propto\sqrt{h}$: $\dfrac{t_P}{t_Q}=\sqrt{\dfrac{1.80}{0.45}}=2$ \quad 1M\\Same range, so $u\propto\dfrac{1}{t}$: $u_P:u_Q=1:2$ \quad 1A')


# =====================================================================
# 結構題 SQ
# =====================================================================
F1 = {'cap_zh': '圖 1', 'cap_en': 'Figure 1'}
T = 'indep'


# ---- Q1 兩球同時：落下及水平射出
def fig_q1(L):
    H = 2.0
    b = ground(-1.9, 4.2) + block(-1.6, 0, H, Z(L, '枱', 'table'))
    b += ball(-0.15, H + 0.11) + lab(-0.15, H + 0.25, 'Q', 'above')
    b += ball(0.18, H + 0.11) + lab(0.32, H + 0.25, 'P', 'above right')
    b += r'\draw[thick,dashed] (0.18,%.3f) -- (0.18,0.1);' % (H)
    b += r'\draw[thick,-%s] (0.18,1.2) -- (0.18,1.0);' % AR
    b += para(-0.05, H + 0.11, 3.2, 0.1)
    b += vec(0.3, H + 0.85, 0.9, 0, '1.5 m s$^{-1}$', 'above') + lab(-0.15, H + 0.85, Z(L, 'Q 的初速度：', 'initial velocity of Q:'), 'left')
    b += dv(-2.2, 0, H, '1.25 m', 'left') + gl(-2.35, H, -1.6, H)
    return pic(b)

h, u = 1.25, 1.5
t = math.sqrt(2 * h / G)
sq(1, r'如圖 1 所示，兩個相同的小球 P 和 Q 放在 1.25 m 高的枱邊。在同一時刻，P 由靜止落下，而 Q 以 1.5 m s$^{-1}$ 被水平彈出。' + NZ,
   r'As shown in Figure 1, two identical small balls P and Q are at the edge of a table 1.25 m high. At the same instant, P is released from rest and Q is flicked off horizontally at 1.5 m s$^{-1}$. ' + NE,
   [P(2, 3, r'哪一個球先到達地面？解釋你的答案。', r'Which ball reaches the floor first? Explain your answer.',
      r'兩球同時到達 \quad 1\\兩球的垂直初速度都是零，垂直加速度都是 $g$，垂直運動相同（水平速度不影響垂直運動） \quad 1',
      r'They reach the floor at the same time \quad 1\\Both have zero initial vertical velocity and vertical acceleration $g$, so their vertical motions are the same (horizontal velocity does not affect vertical motion) \quad 1', '1+1'),
    P(2, 3, r'求球由離開枱邊至到達地面所需的時間。', r'Find the time taken for the balls to reach the floor after leaving the table.',
      r'$1.25=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), r'$1.25=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), '1M+1A'),
    P(1, 2, r'求兩球落地點之間的距離。', r'Find the distance between the points where the two balls land.',
      r'$1.5\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), r'$1.5\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), '1A')],
   fig_zh=fig_q1('zh'), fig_en=fig_q1('en'), **F1)

# ---- Q2 分兩欄列表（填表）
h, u = 5.0, 6.0
t = math.sqrt(2 * h / G)
rows2 = {'zh': [('', ['水平', '垂直']), ('初速度 / m s$^{-1}$', ['', '']), ('加速度 / m s$^{-2}$', ['', ''])],
         'en': [('', ['horizontal', 'vertical']), ('initial velocity / m s$^{-1}$', ['', '']), ('acceleration / m s$^{-2}$', ['', ''])]}
sq(1, r'一名學生在 5.0 m 高的平台邊緣把一個球以 6.0 m s$^{-1}$ 水平拋出。取向下為正。' + NZ,
   r'A student throws a ball horizontally at 6.0 m s$^{-1}$ from the edge of a platform 5.0 m high. Take downwards as positive. ' + NE,
   [P(2, 2, r'抄寫並完成下表，把球的運動分兩欄列出。', r'Copy and complete the table below to list the motion of the ball in two columns.',
      r'初速度：水平 6.0，垂直 0 \quad 1\\加速度：水平 0，垂直 9.81 \quad 1', r'Initial velocity: horizontal 6.0, vertical 0 \quad 1\\Acceleration: horizontal 0, vertical 9.81 \quad 1', '1+1',
      fig_zh=table(rows2['zh'], cw=1.7, hw=3.0), fig_en=table(rows2['en'], cw=1.9, hw=4.0)),
    P(2, 3, r'用垂直方向的資料，求球在空中的時間。', r'Using the vertical data, find the time of flight of the ball.',
      r'$5.0=0+\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), r'$5.0=0+\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), '1M+1A'),
    P(1, 2, r'求球的水平射程。', r'Find the horizontal range of the ball.',
      r'$6.0\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), r'$6.0\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), '1A')])


# ---- Q3 頻閃方格
def fig_q3(L):
    sc = 0.3
    nx, ny = 10, 17
    b = r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,0);' % (-ny * sc, sc, nx * sc)
    b += r'\draw[gray] (0,%.3f) rectangle (%.3f,0);' % (-ny * sc, nx * sc)
    for i in range(5):
        x, y = 2 * i * sc + 0.15, -(i * i) * sc - 0.15
        b += r'\fill (%.3f,%.3f) circle (0.09);' % (x, y)
        b += lab(x + 0.12, y + 0.02, str(i + 1), 'above right', r'\scriptsize')
    return pic(b)

sq(2, r'圖 1 是一個被水平拋出的球的頻閃相片（已放在方格上），閃光每隔 0.10 s 一次，影像 1 是在拋出的一刻拍下的。每一小格的邊長代表實際長度 4.9 cm。',
   r'Figure 1 is a stroboscopic photograph of a ball projected horizontally, placed on a square grid. The stroboscope flashes every 0.10 s and image 1 is taken at the instant of projection. Each small square represents an actual length of 4.9 cm.',
   [P(2, 3, r'相鄰影像之間的水平距離相同。解釋為何如此。', r'The horizontal distances between successive images are equal. Explain why.',
      r'球在水平方向沒有受力（忽略空氣阻力） \quad 1\\水平速度不變，在相同時間內水平位移相同 \quad 1', r'There is no horizontal force on the ball (air resistance neglected) \quad 1\\So the horizontal velocity is constant and equal horizontal displacements occur in equal times \quad 1', '1+1'),
    P(2, 2, r'求球的水平速率。', r'Find the horizontal speed of the ball.',
      r'每 0.10 s 移動 2 格 $=2\times4.9=9.8$ cm \quad 1M\\$u=\dfrac{0.098}{0.10}=0.98$ m s$^{-1}$ \quad 1A', r'It moves 2 squares $=2\times4.9=9.8$ cm every 0.10 s \quad 1M\\$u=\dfrac{0.098}{0.10}=0.98$ m s$^{-1}$ \quad 1A', '1M+1A'),
    P(2, 3, r'利用影像 1 和影像 5 的垂直位置，求球的垂直加速度。', r'Using the vertical positions of images 1 and 5, find the vertical acceleration of the ball.',
      r'影像 5 在 $t=0.40$ s，下降 16 格 $=16\times4.9=78.4$ cm \quad 1M\\$0.784=\frac12a(0.40)^2$，$a=%s$ m s$^{-2}$ \quad 1A' % f3(2 * 0.784 / 0.16),
      r'Image 5 is at $t=0.40$ s, having fallen 16 squares $=16\times4.9=78.4$ cm \quad 1M\\$0.784=\frac12a(0.40)^2$, $a=%s$ m s$^{-2}$ \quad 1A' % f3(2 * 0.784 / 0.16), '1M+1A')],
   fig_zh=fig_q3('zh'), fig_en=fig_q3('en'), **F1)


# ---- Q4 滑板拋球
def fig_q4(L):
    b = ground(-1.5, 5.5)
    b += r'\draw[thick,rounded corners=2pt] (-0.6,0.28) rectangle (0.9,0.42);'
    b += r'\draw[thick] (-0.35,0.15) circle (0.13) (0.65,0.15) circle (0.13);'
    b += r'\draw[thick] (0.15,1.95) circle (0.22);'
    b += r'\draw[thick] (0.15,1.73) -- (0.15,1.0) -- (-0.15,0.42) (0.15,1.0) -- (0.45,0.42);'
    b += r'\draw[thick] (0.15,1.55) -- (0.55,1.3) -- (0.75,1.7);'
    b += ball(0.75, 1.82, 0.09)
    b += vec(0.75, 1.95, 0, 0.8, Z(L, '5.0 m s$^{-1}$（相對學生）', '5.0 m s$^{-1}$ (relative to the student)'), 'right')
    b += vec(1.3, 0.9, 1.1, 0, '2.0 m s$^{-1}$', 'above')
    return pic(b)

v, w = 2.0, 5.0
tt = 2 * w / G
sq(2, r'如圖 1 所示，一名學生站在滑板上，以 2.0 m s$^{-1}$ 的恆定速度沿水平路面向右滑行。他把一個球以 5.0 m s$^{-1}$（相對自己）鉛垂向上拋出。' + NZ,
   r'As shown in Figure 1, a student stands on a skateboard moving to the right at a constant velocity of 2.0 m s$^{-1}$ along a level road. He throws a ball vertically upwards at 5.0 m s$^{-1}$ (relative to himself). ' + NE,
   [P(1, 2, r'描述站在路邊的人所看到的球的路徑。', r'Describe the path of the ball as seen by a person standing at the roadside.',
      r'一條拋物線（球一面向右移動一面先上升後下降） \quad 1', r'A parabola (the ball moves to the right while rising and then falling) \quad 1', '1'),
    P(2, 3, r'球落回拋出點的高度時，會否落回學生的手中？解釋你的答案。', r'When the ball falls back to the height of projection, does it land in the student’s hand? Explain your answer.',
      r'會 \quad 1\\球離手時已有 2.0 m s$^{-1}$ 的水平速度，空中沒有水平力，水平速度不變，與學生相同，兩者水平位移相同 \quad 1',
      r'Yes \quad 1\\The ball leaves the hand with a horizontal velocity of 2.0 m s$^{-1}$; with no horizontal force this stays the same as the student’s, so they have the same horizontal displacement \quad 1', '1+1'),
    P(2, 3, r'求球在空中期間相對地面移動的水平距離。', r'Find the horizontal distance moved by the ball relative to the ground while it is in the air.',
      r'$0=5.0t-\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\距離 $=2.0\times%s=%s$ m \quad 1A' % (f3(tt), f3(tt), f3(v * tt)),
      r'$0=5.0t-\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\Distance $=2.0\times%s=%s$ m \quad 1A' % (f3(tt), f3(tt), f3(v * tt)), '1M+1A'),
    P(1, 2, r'若學生拋球後立即開始加速，球會落在他的手前方還是後方？', r'If the student starts to speed up just after throwing the ball, will the ball land in front of or behind his hand?',
      r'後方（學生的水平位移比球大） \quad 1', r'Behind (the student’s horizontal displacement is larger than the ball’s) \quad 1', '1')],
   fig_zh=fig_q4('zh'), fig_en=fig_q4('en'), **F1)

# ---- Q5 數據表
ts = [0, 0.1, 0.2, 0.3, 0.4]
def ytxt(t):
    return '0' if t == 0 else f3(0.5 * G * t * t)
tab5 = {L: table([(Z(L, '$t$ / s', '$t$ / s'), ['0' if x == 0 else '%.2f' % x for x in ts]),
                  (Z(L, '$x$ / m', '$x$ / m'), ['0' if x == 0 else '%.2f' % (1.5 * x) for x in ts]),
                  (Z(L, '$y$ / m', '$y$ / m'), [ytxt(x) for x in ts])], cw=1.35, hw=1.3) for L in ('zh', 'en')}
sq(2, r'一個球被水平拋出。下表記錄了球在不同時刻 $t$ 相對拋出點的水平位移 $x$ 及在拋出點之下的垂直距離 $y$。忽略空氣阻力。',
   r'A ball is projected horizontally. The table records the horizontal displacement $x$ of the ball from the point of projection and its vertical distance $y$ below the point of projection at different times $t$. Neglect air resistance.',
   [P(2, 3, r'用表中數據說明球在水平方向作勻速運動。', r'Use the data to show that the ball moves with uniform velocity horizontally.',
      r'每 0.10 s 的水平位移都是 0.15 m \quad 1\\相同時間內位移相同，所以水平速度不變 \quad 1', r'The horizontal displacement in every 0.10 s is 0.15 m \quad 1\\Equal displacements in equal times, so the horizontal velocity is constant \quad 1', '1+1'),
    P(1, 2, r'寫出球的水平速率。', r'State the horizontal speed of the ball.',
      r'$\dfrac{0.15}{0.10}=1.5$ m s$^{-1}$ \quad 1A', r'$\dfrac{0.15}{0.10}=1.5$ m s$^{-1}$ \quad 1A', '1A'),
    P(2, 3, r'用 $t=0.40$ s 的數據求球的垂直加速度。', r'Use the data at $t=0.40$ s to find the vertical acceleration of the ball.',
      r'$y=\frac12at^2$：$%s=\frac12a(0.40)^2$ \quad 1M\\$a=%s$ m s$^{-2}$ \quad 1A' % (ytxt(0.4), f3(2 * float(ytxt(0.4)) / 0.16)),
      r'$y=\frac12at^2$: $%s=\frac12a(0.40)^2$ \quad 1M\\$a=%s$ m s$^{-2}$ \quad 1A' % (ytxt(0.4), f3(2 * float(ytxt(0.4)) / 0.16)), '1M+1A'),
    P(1, 2, r'求 $t=0.40$ s 時球速度的垂直分量。', r'Find the vertical component of the velocity of the ball at $t=0.40$ s.',
      r'$v_y=9.81\times0.40=%s$ m s$^{-1}$ \quad 1A' % f3(G * 0.4), r'$v_y=9.81\times0.40=%s$ m s$^{-1}$ \quad 1A' % f3(G * 0.4), '1A')],
   fig_zh=tab5['zh'], fig_en=tab5['en'])

# ---- Q6 兩速率
h = 2.0
t = math.sqrt(2 * h / G)
sq(2, r'在同一時刻，球 X 和球 Y 從離地 2.0 m 的同一點分別以 3.0 m s$^{-1}$ 和 7.0 m s$^{-1}$ 向同一方向被水平拋出。' + NZ,
   r'At the same instant, balls X and Y are projected horizontally in the same direction from the same point 2.0 m above the ground, at 3.0 m s$^{-1}$ and 7.0 m s$^{-1}$ respectively. ' + NE,
   [P(2, 3, r'解釋為何兩球在空中時一直位於同一高度。', r'Explain why the two balls are always at the same height while in the air.',
      r'兩球的垂直初速度都是零，垂直加速度都是 $g$ \quad 1\\水平速度不影響垂直運動，所以任何時刻垂直位移相同 \quad 1', r'Both have zero initial vertical velocity and vertical acceleration $g$ \quad 1\\The horizontal velocity does not affect the vertical motion, so their vertical displacements are equal at any instant \quad 1', '1+1'),
    P(2, 3, r'求兩球落地點之間的距離。', r'Find the distance between the points where the two balls land.',
      r'$2.0=\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\距離 $=(7.0-3.0)\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(4 * t)),
      r'$2.0=\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\Distance $=(7.0-3.0)\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(4 * t)), '1M+1A'),
    P(2, 3, r'若 Y 比 X 遲 0.10 s 才從同一點拋出，哪一個球先落地？兩球落地的時間相差多少？', r'If Y is projected from the same point 0.10 s later than X, which ball lands first? What is the time difference between their landings?',
      r'X 先落地 \quad 1\\兩球在空中的時間相同（都是 %s s），所以相差 0.10 s \quad 1' % f3(t), r'X lands first \quad 1\\Both spend the same time (%s s) in the air, so the difference is 0.10 s \quad 1' % f3(t), '1+1')])


# ---- Q7 玩具猴子
def fig_q7(L):
    Y = 1.8
    b = ground(-1.3, 5.6)
    b += r'\draw[thick,fill=gray!20] (-1.0,%.2f) rectangle (0,%.2f); \draw[thick,fill=gray!20] (-0.75,%.2f) rectangle (-0.45,%.2f);' % (Y - 0.15, Y + 0.15, Y - 0.15, Y - 0.6)
    b += lab(-0.5, Y + 0.15, Z(L, '飛鏢槍', 'dart gun'), 'above')
    b += r'\draw[thick,dashed,gray] (0,%.2f) -- (4.3,%.2f);' % (Y, Y)
    b += r'\draw[thick] (4.0,%.2f) -- (5.2,%.2f); \draw[thick] (4.6,%.2f) -- (4.6,%.2f);' % (Y + 0.95, Y + 0.95, Y + 0.95, Y + 0.7)
    b += r'\draw[thick,fill=gray!40] (4.45,%.2f) rectangle (4.75,%.2f);' % (Y + 0.7, Y + 0.5)
    b += lab(5.2, Y + 0.95, Z(L, '電磁鐵', 'electromagnet'), 'right')
    b += r'\draw[thick,fill=white] (4.6,%.2f) circle (0.3);' % Y
    b += lab(4.6, Y, Z(L, '猴', 'M'), '', r'\scriptsize')
    b += lab(4.2, Y + 0.38, Z(L, '玩具猴子', 'toy monkey'), 'left')
    b += dh(0, 4.6, Y - 0.55, '3.0 m', 'below') + gl(4.6, Y - 0.3, 4.6, Y - 0.7)
    b += dv(5.5, 0, Y, '1.5 m', 'right') + gl(4.9, Y, 5.6, Y)
    return pic(b)

d, Hm, u1, u2 = 3.0, 1.5, 10.0, 5.0
t1 = d / u1; y1_ = 0.5 * G * t1 ** 2
t2 = d / u2; y2_ = 0.5 * G * t2 ** 2; tl = math.sqrt(2 * Hm / G)
assert y1_ < Hm and y2_ > Hm
sq(3, r'如圖 1 所示，一枝飛鏢槍正對着一隻掛在電磁鐵下的玩具猴子，兩者位於同一高度，相距 3.0 m，猴子離地 1.5 m。飛鏢射出的一刻，電磁鐵斷電，猴子由靜止落下。' + NZ,
   r'As shown in Figure 1, a dart gun points directly at a toy monkey hanging from an electromagnet. They are at the same height, 3.0 m apart, and the monkey is 1.5 m above the floor. At the instant the dart is fired, the electromagnet is switched off and the monkey falls from rest. ' + NE,
   [P(2, 3, r'飛鏢以 10 m s$^{-1}$ 水平射出。解釋為何飛鏢會擊中猴子。', r'The dart is fired horizontally at 10 m s$^{-1}$. Explain why the dart hits the monkey.',
      r'飛鏢和猴子的垂直初速度都是零，垂直加速度都是 $g$，任何時刻下降的距離相同 \quad 1\\飛鏢到達猴子所在的鉛垂線時（猴子仍未落地），兩者同高，所以擊中 \quad 1',
      r'The dart and the monkey both have zero initial vertical velocity and vertical acceleration $g$, so they fall the same distance at any instant \quad 1\\When the dart reaches the monkey’s vertical line (before the monkey lands) they are at the same height, so it hits \quad 1', '1+1'),
    P(2, 3, r'求飛鏢擊中猴子時，猴子已落下的距離。', r'Find the distance the monkey has fallen when the dart hits it.',
      r'$t=\dfrac{3.0}{10}=0.30$ s \quad 1M\\$\frac12(9.81)(0.30)^2=%s$ m \quad 1A' % f3(y1_), r'$t=\dfrac{3.0}{10}=0.30$ s \quad 1M\\$\frac12(9.81)(0.30)^2=%s$ m \quad 1A' % f3(y1_), '1M+1A'),
    P(3, 4, r'若飛鏢改以 5.0 m s$^{-1}$ 水平射出，飛鏢還能擊中猴子嗎？試加以計算說明。', r'If the dart is instead fired horizontally at 5.0 m s$^{-1}$, does it still hit the monkey? Support your answer with a calculation.',
      r'到達猴子的鉛垂線需時 $\dfrac{3.0}{5.0}=0.60$ s，期間需下降 $\frac12(9.81)(0.60)^2=%s$ m \quad 1M\\但猴子（及飛鏢）只需 $\sqrt{\dfrac{2(1.5)}{9.81}}=%s$ s 便落地 \quad 1M\\飛鏢在到達猴子之前已落地，所以不能擊中 \quad 1A' % (f3(y2_), f3(tl)),
      r'Time to reach the monkey’s vertical line $=\dfrac{3.0}{5.0}=0.60$ s, requiring a fall of $\frac12(9.81)(0.60)^2=%s$ m \quad 1M\\But the monkey (and the dart) land after only $\sqrt{\dfrac{2(1.5)}{9.81}}=%s$ s \quad 1M\\The dart lands before reaching the monkey, so it does not hit \quad 1A' % (f3(y2_), f3(tl)), '1M+1M+1A')],
   fig_zh=fig_q7('zh'), fig_en=fig_q7('en'), **F1)

# ---- Q8 硬幣（文字）
sq(1, r'一名學生在枱邊同時進行以下動作：把硬幣 A 以某速率水平彈出，並讓硬幣 B 在同一高度由靜止落下。忽略空氣阻力。',
   r'At the edge of a table, a student at the same instant flicks coin A horizontally at a certain speed and releases coin B from rest at the same height. Neglect air resistance.',
   [P(1, 1, r'寫出兩枚硬幣落地時間的關係。', r'State the relationship between the times at which the two coins land.',
      r'兩枚同時落地 \quad 1', r'They land at the same time \quad 1', '1'),
    P(2, 3, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
      r'兩枚的垂直初速度都是零、垂直加速度都是 $g$ \quad 1\\水平運動不影響垂直運動，垂直運動相同 \quad 1', r'Both have zero initial vertical velocity and vertical acceleration $g$ \quad 1\\The horizontal motion does not affect the vertical motion, so their vertical motions are the same \quad 1', '1+1'),
    P(2, 3, r'哪一枚硬幣落地時的速率較大？解釋你的答案。', r'Which coin lands with the greater speed? Explain your answer.',
      r'A \quad 1\\落地時兩枚速度的垂直分量相同，但 A 還有水平分量，合速率較大 \quad 1', r'A \quad 1\\On landing both have the same vertical component, but A also has a horizontal component, so its resultant speed is larger \quad 1', '1+1')])


# ---- Q9 作圖：v_x–t、v_y–t
def fig_q9(L):
    b = graph_in(L, 0.8, 0, 4, 0.1, 0.5, xlab='$t$ / s', ylab='$v_x$ / m s$^{-1}$', xl=2, yl=2, sc=0.42)
    b += r'\begin{scope}[shift={(5.4,0)}]' + graph_in(L, 0.8, 0, 7, 0.1, 1, xlab='$t$ / s', ylab='$v_y$ / m s$^{-1}$', xl=2, yl=1, sc=0.42) + r'\end{scope}'
    return pic(b)

h, u = 2.0, 3.0
t = math.sqrt(2 * h / G)
vyf = G * t
sq(2, r'一個球從離地 2.0 m 處以 3.0 m s$^{-1}$ 被水平拋出。取向下為正。' + NZ,
   r'A ball is projected horizontally at 3.0 m s$^{-1}$ from 2.0 m above the ground. Take downwards as positive. ' + NE,
   [P(2, 3, r'求球在空中的時間及落地前一刻速度的垂直分量。', r'Find the time of flight and the vertical component of the velocity just before landing.',
      r'$2.0=\frac12(9.81)t^2$，$t=%s$ s \quad 1A\\$v_y=9.81\times%s=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(vyf)),
      r'$2.0=\frac12(9.81)t^2$, $t=%s$ s \quad 1A\\$v_y=9.81\times%s=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(vyf)), '1A+1A'),
    P(2, 4, r'在圖 1 的方格上，分別畫出球由拋出至落地期間速度的水平分量 $v_x$ 及垂直分量 $v_y$ 隨時間 $t$ 變化的線圖。', r'On the grids in Figure 1, draw graphs of the horizontal component $v_x$ and the vertical component $v_y$ of the velocity against time $t$ from projection to landing.',
      r'$v_x$：$v_x=3.0$ 的水平線，由 $t=0$ 至 $t=%s$ s \quad 1\\$v_y$：由原點至 $(%s, %s)$ 的直線 \quad 1' % (f3(t), f3(t), f3(vyf)),
      r'$v_x$: horizontal line at $v_x=3.0$ from $t=0$ to $t=%s$ s \quad 1\\$v_y$: straight line from the origin to $(%s, %s)$ \quad 1' % (f3(t), f3(t), f3(vyf)), '1+1',
      fig_zh=fig_q9('zh'), fig_en=fig_q9('en'), cap_zh='圖 1', cap_en='Figure 1'),
    P(2, 3, r'$v_y$–$t$ 線圖下的面積代表甚麼？用面積驗證你的答案。', r'What does the area under the $v_y$–$t$ graph represent? Verify your answer using the area.',
      r'垂直位移（下降的高度） \quad 1\\面積 $=\frac12\times%s\times%s=%s$ m，等於 2.0 m \quad 1' % (f3(t), f3(vyf), f3(0.5 * t * vyf)),
      r'The vertical displacement (height fallen) \quad 1\\Area $=\frac12\times%s\times%s=%s$ m, equal to 2.0 m \quad 1' % (f3(t), f3(vyf), f3(0.5 * t * vyf)), '1+1')])

# ---- Q10 枱邊彈珠，分兩欄
def fig_q10(L):
    return ledge(L, H=2.0, R=3.0, hlab='0.80 m', ulab='1.2 m s$^{-1}$', what=('枱', 'table'))

h, u = 0.80, 1.2
t = math.sqrt(2 * h / G)
sq(1, r'如圖 1 所示，一粒彈珠以 1.2 m s$^{-1}$ 的速率從 0.80 m 高的枱邊水平滾出。取向下為正。' + NZ,
   r'As shown in Figure 1, a marble rolls horizontally off the edge of a table 0.80 m high at 1.2 m s$^{-1}$. Take downwards as positive. ' + NE,
   [P(2, 3, r'分兩欄寫出彈珠在水平方向及垂直方向的初速度和加速度。', r'In two columns, write down the initial velocity and acceleration of the marble in the horizontal and vertical directions.',
      r'水平：$u_x=1.2$ m s$^{-1}$，$a_x=0$ \quad 1\\垂直：$u_y=0$，$a_y=9.81$ m s$^{-2}$ \quad 1', r'Horizontal: $u_x=1.2$ m s$^{-1}$, $a_x=0$ \quad 1\\Vertical: $u_y=0$, $a_y=9.81$ m s$^{-2}$ \quad 1', '1+1'),
    P(2, 3, r'求彈珠落地所需的時間。', r'Find the time taken for the marble to reach the floor.',
      r'$0.80=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), r'$0.80=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), '1M+1A'),
    P(1, 2, r'求落地點與枱邊正下方的距離。', r'Find the distance from the point directly below the edge to where the marble lands.',
      r'$1.2\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), r'$1.2\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), '1A'),
    P(1, 1, r'寫出彈珠落地前一刻速度的水平分量。', r'State the horizontal component of the velocity of the marble just before it lands.',
      r'1.2 m s$^{-1}$（不變） \quad 1', r'1.2 m s$^{-1}$ (unchanged) \quad 1', '1')],
   fig_zh=fig_q10('zh'), fig_en=fig_q10('en'), **F1)

# ---- Q11 子彈
h, u = 1.5, 400.0
t = math.sqrt(2 * h / G)
sq(2, r'一名學生說：「從槍水平射出的子彈飛得很遠，所以它在空中的時間一定比從槍口高度由靜止落下的子彈長得多。」',
   r'A student says: “A bullet fired horizontally from a gun travels a long way, so it must stay in the air much longer than a bullet released from rest at the height of the muzzle.”',
   [P(2, 3, r'評論這名學生的說法。忽略空氣阻力。', r'Comment on the student’s statement. Neglect air resistance.',
      r'說法錯誤：兩顆子彈同時落地 \quad 1\\下落時間只由垂直運動決定，兩者垂直初速度都是零、加速度都是 $g$；水平速度只影響水平距離 \quad 1',
      r'The statement is wrong: both bullets land at the same time \quad 1\\The time of fall depends only on the vertical motion; both have zero initial vertical velocity and acceleration $g$; the horizontal velocity only affects the horizontal distance \quad 1', '1+1'),
    P(2, 3, r'槍口離地 1.5 m，子彈以 400 m s$^{-1}$ 水平射出。求子彈在空中的時間及水平射程。' + NZ, r'The muzzle is 1.5 m above level ground and the bullet is fired horizontally at 400 m s$^{-1}$. Find the time of flight and the horizontal range of the bullet. ' + NE,
      r'$1.5=\frac12(9.81)t^2$，$t=%s$ s \quad 1A\\射程 $=400\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)),
      r'$1.5=\frac12(9.81)t^2$, $t=%s$ s \quad 1A\\Range $=400\times%s=%s$ m \quad 1A' % (f3(t), f3(t), f3(u * t)), '1A+1A'),
    P(1, 2, r'實際上子彈受空氣阻力作用。這會怎樣影響子彈的水平射程？', r'In reality the bullet experiences air resistance. How does this affect the horizontal range of the bullet?',
      r'空氣阻力使水平速度減少，射程變短 \quad 1', r'Air resistance reduces the horizontal velocity, so the range becomes shorter \quad 1', '1')])


# ---- Q12 平拋與上拋相撞
def fig_q12(L):
    H = 2.6
    b = ground(-1.9, 5.0) + block(-1.6, 0, H)
    b += ball(0.1, H + 0.1) + lab(0.05, H + 0.2, 'A', 'above left')
    b += vec(0.25, H + 0.1, 0.9, 0, '4.0 m s$^{-1}$', 'above')
    b += ball(3.6, 0.1) + lab(3.75, 0.1, 'B', 'right')
    b += vec(3.6, 0.25, 0, 0.9, '$v$', 'right')
    b += dv(-2.2, 0, H, '3.2 m', 'left') + gl(-2.35, H, -1.6, H)
    b += dh(0.1, 3.6, -0.55, '2.4 m') + gl(0.1, 0, 0.1, -0.7) + gl(3.6, 0, 3.6, -0.7)
    return pic(b)

H0, u, d = 3.2, 4.0, 2.4
t = d / u
vB = H0 / t
yc = vB * t - 0.5 * G * t * t
assert math.sqrt(2 * H0 / G) > t and yc > 0
sq(3, r'如圖 1 所示，球 A 從離地 3.2 m 處以 4.0 m s$^{-1}$ 被水平拋出。在同一時刻，地面上的球 B 以速率 $v$ 被鉛垂向上拋出，B 與 A 的拋出點的水平距離為 2.4 m。兩球在空中相撞。' + NZ,
   r'As shown in Figure 1, ball A is projected horizontally at 4.0 m s$^{-1}$ from 3.2 m above the ground. At the same instant, ball B on the ground is thrown vertically upwards at speed $v$. The horizontal distance between B and the point of projection of A is 2.4 m. The balls collide in mid-air. ' + NE,
   [P(1, 2, r'求兩球相撞的時刻。', r'Find the time at which the balls collide.',
      r'A 到達 B 的鉛垂線：$t=\dfrac{2.4}{4.0}=%s$ s \quad 1A' % f3(t), r'A reaches the vertical line of B: $t=\dfrac{2.4}{4.0}=%s$ s \quad 1A' % f3(t), '1A'),
    P(2, 3, r'兩球的加速度相同。解釋為何 B 相對 A 在垂直方向以勻速接近 A。', r'The two balls have the same acceleration. Explain why, in the vertical direction, B approaches A at a uniform rate.',
      r'兩球的垂直加速度都是 $g$ 向下，垂直速度在任何時刻都改變相同的量 \quad 1\\所以兩者垂直速度之差保持為 $v$（開始時的差），B 相對 A 以勻速 $v$ 接近 \quad 1',
      r'Both have vertical acceleration $g$ downwards, so their vertical velocities change by the same amount at any instant \quad 1\\So the difference in their vertical velocities stays equal to $v$ (the initial difference): B approaches A at a uniform rate $v$ \quad 1', '1+1'),
    P(2, 3, r'求 $v$。', r'Find $v$.',
      r'相對垂直距離 3.2 m 以速率 $v$ 縮短：$v=\dfrac{3.2}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A\\（另法：相撞時兩球同高，$3.2-\frac12gt^2=vt-\frac12gt^2$，即 $vt=3.2$，同樣得分。）' % (f3(t), f3(vB)),
      r'The vertical gap of 3.2 m closes at rate $v$: $v=\dfrac{3.2}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A\\(Alternative: at the collision both balls are at the same height, $3.2-\frac12gt^2=vt-\frac12gt^2$, so $vt=3.2$; award the same marks.)' % (f3(t), f3(vB)), '1M+1A'),
    P(2, 3, r'求兩球相撞處離地的高度。', r'Find the height above the ground at which the balls collide.',
      r'B：$s=%s(%s)-\frac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (f3(vB), f3(t), f3(t), f3(yc)),
      r'B: $s=%s(%s)-\frac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (f3(vB), f3(t), f3(t), f3(yc)), '1M+1A')],
   fig_zh=fig_q12('zh'), fig_en=fig_q12('en'), **F1)

# ---- Q13 分兩欄（有垂直初速度）
ux, uy, t = 6.0, 4.0, 0.80
x13, y13, vy13 = ux * t, uy * t - 0.5 * G * t * t, uy - G * t
rows13 = {'zh': [('', ['水平', '垂直']), ('初速度 / m s$^{-1}$', ['', '']), ('加速度 / m s$^{-2}$', ['', ''])],
          'en': [('', ['horizontal', 'vertical']), ('initial velocity / m s$^{-1}$', ['', '']), ('acceleration / m s$^{-2}$', ['', ''])]}
sq(2, r'一個球從地面射出，初速度的水平分量為 6.0 m s$^{-1}$，垂直分量為 4.0 m s$^{-1}$（向上）。取向上為正。' + NZ,
   r'A ball is projected from the ground with an initial velocity whose horizontal component is 6.0 m s$^{-1}$ and vertical component is 4.0 m s$^{-1}$ (upwards). Take upwards as positive. ' + NE,
   [P(2, 2, r'抄寫並完成下表。', r'Copy and complete the table below.',
      r'初速度：水平 6.0，垂直 $+4.0$ \quad 1\\加速度：水平 0，垂直 $-9.81$ \quad 1', r'Initial velocity: horizontal 6.0, vertical $+4.0$ \quad 1\\Acceleration: horizontal 0, vertical $-9.81$ \quad 1', '1+1',
      fig_zh=table(rows13['zh'], cw=1.7, hw=3.0), fig_en=table(rows13['en'], cw=1.9, hw=4.0)),
    P(2, 3, r'求射出後 0.80 s 球的水平位移和垂直位移。', r'Find the horizontal and vertical displacements of the ball 0.80 s after projection.',
      r'$s_x=6.0\times0.80=%s$ m \quad 1A\\$s_y=4.0(0.80)-\frac12(9.81)(0.80)^2=%s$ m \quad 1A' % (f3(x13), sf(y13, 2)),
      r'$s_x=6.0\times0.80=%s$ m \quad 1A\\$s_y=4.0(0.80)-\frac12(9.81)(0.80)^2=%s$ m \quad 1A' % (f3(x13), sf(y13, 2)), '1A+1A'),
    P(2, 3, r'求這時球速度的垂直分量，並判斷球正在上升還是下降。', r'Find the vertical component of the velocity at this moment and determine whether the ball is rising or falling.',
      r'$v_y=4.0-9.81(0.80)=%s$ m s$^{-1}$ \quad 1A\\負值，即向下，球正在下降 \quad 1' % f3(vy13), r'$v_y=4.0-9.81(0.80)=%s$ m s$^{-1}$ \quad 1A\\Negative, i.e. downwards: the ball is falling \quad 1' % f3(vy13), '1A+1')])


# ---- Q14 兩球頻閃
def fig_q14(L):
    k, x0, dx = 0.36, 0.35, 1.1
    b = ''
    for i in range(5):
        y = -k * i * i
        b += ball(0, y, 0.09) + ball(x0 + dx * i, y, 0.09, 'white')
        if i:
            b += r'\draw[gray,dashed,line width=0.4pt] (0.15,%.3f) -- (%.3f,%.3f);' % (y, x0 + dx * i - 0.15, y)
    b += lab(0, -k * 16 - 0.25, 'X', 'below') + lab(x0 + 4 * dx, -k * 16 - 0.25, 'Y', 'below')
    xa, xb = x0 + 3 * dx, x0 + 4 * dx
    b += dh(xa, xb, 0.55, '3.0 cm', 'above') + gl(xa, -k * 9 + 0.12, xa, 0.7) + gl(xb, -k * 16 + 0.12, xb, 0.7)
    return pic(b)


sq(1, r'圖 1 是兩個球 X 和 Y 的頻閃相片：在同一時刻，X 由靜止落下（黑色），Y 從同一高度被水平拋出（白色）。相片中 Y 相鄰影像之間的水平距離都是 3.0 cm（已按實際大小換算），Y 的水平速率為 0.60 m s$^{-1}$。忽略空氣阻力。',
   r'Figure 1 is a stroboscopic photograph of two balls X and Y: at the same instant, X is released from rest (black) and Y is projected horizontally from the same height (white). In the photograph, the horizontal distance between successive images of Y is 3.0 cm each (converted to actual size), and Y’s horizontal speed is 0.60 m s$^{-1}$. Neglect air resistance.',
   [P(1, 2, r'每次閃光時，X 和 Y 都在同一高度。這說明了甚麼？', r'At every flash, X and Y are at the same height. What does this show?',
      r'Y 的垂直運動與 X 相同，不受其水平運動影響 \quad 1', r'Y’s vertical motion is the same as X’s and is not affected by its horizontal motion \quad 1', '1'),
    P(1, 2, r'為甚麼 Y 相鄰影像之間的水平距離相同？', r'Why are the horizontal distances between successive images of Y equal?',
      r'水平方向沒有力，Y 的水平速度不變 \quad 1', r'There is no horizontal force, so Y’s horizontal velocity is constant \quad 1', '1'),
    P(2, 3, r'求閃光的時間間隔。', r'Find the time interval between flashes.',
      r'$T=\dfrac{0.030}{0.60}$ \quad 1M\\$=0.050$ s \quad 1A', r'$T=\dfrac{0.030}{0.60}$ \quad 1M\\$=0.050$ s \quad 1A', '1M+1A')],
   fig_zh=fig_q14('zh'), fig_en=fig_q14('en'), **F1)

# ---- Q15 描述實驗
sq(2, r'某實驗室有一個「雙球釋放器」：按下按鈕時，它會在同一時刻讓一個鋼球由靜止落下，並把另一個相同的鋼球水平彈出。兩球開始時位於同一高度。',
   r'A laboratory has a “two-ball release apparatus”: when a button is pressed, it releases one steel ball from rest and, at the same instant, flicks another identical steel ball off horizontally. Both balls start at the same height.',
   [P(3, 5, r'描述如何用這裝置及一部可拍慢鏡的手提電話，證明物體的垂直運動不受水平運動影響。', r'Describe how to use this apparatus and a mobile phone that can record slow-motion video to show that the vertical motion of an object is not affected by its horizontal motion.',
      r'把裝置放在高處（例如枱面），在旁邊放米尺／方格背景，手機放在遠處對準兩球的路徑 \quad 1\\按下按鈕，用慢鏡拍下兩球落下的過程（及聽落地聲） \quad 1\\逐格播放，比較同一時刻兩球的高度及落地時刻 \quad 1',
      r'Place the apparatus high up (e.g. on a bench) with a metre rule / grid background beside it, and set the phone some distance away aimed at the paths of the balls \quad 1\\Press the button and record the fall in slow motion (and listen for the landing sounds) \quad 1\\Play back frame by frame and compare the heights of the balls at the same instants and their landing times \quad 1', '1+1+1'),
    P(1, 2, r'寫出預期的觀察結果。', r'State the expected observation.',
      r'每一幀中兩球的高度都相同，兩球同時落地（只聽到一下聲響） \quad 1', r'In every frame the two balls are at the same height and they land at the same time (only one sound is heard) \quad 1', '1'),
    P(1, 2, r'建議一項能減少誤差的措施。', r'Suggest one measure to reduce errors.',
      r'手機鏡頭與兩球路徑垂直並放在遠處以減少視差；或重複實驗數次 \quad 1', r'Keep the camera perpendicular to and far from the paths to reduce parallax; or repeat the experiment several times \quad 1', '1')])


# ---- Q16 斜台末端
def fig_q16(L):
    H = 1.8
    b = ground(-2.4, 5.2)
    b += r'\fill[gray!15] (-2.2,0) -- (0,0) -- (0,%.2f) -- (-2.2,%.2f) -- cycle; \draw[thick] (-2.2,%.2f) -- (-2.2,0) -- (0,0) -- (0,%.2f) -- (-2.2,%.2f);' % (H, H - 0.9, H - 0.9, H, H - 0.9)
    b += ball(0.08, H + 0.1, 0.09)
    b += vec(0.2, H + 0.1, 1.0, 0, '3.0 m s$^{-1}$', 'below') + vec(0.08, H + 0.22, 0, 0.75, '2.0 m s$^{-1}$', 'left')
    f = lambda x: H + 0.1 + 1.1 * (x - 0.08) - 0.5 * (x - 0.08) ** 2
    xe = 0.08 + (1.1 + math.sqrt(1.1 ** 2 + 4 * 0.5 * H)) / (2 * 0.5)
    b += curve(f, 0.08, xe, arrow_at=0.6)
    b += dv(-2.7, 0, H, '1.0 m', 'left') + gl(-2.85, H, 0, H)
    return pic(b)

ux, uy, h = 3.0, 2.0, 1.0
tt = uy / G
tl = (uy + math.sqrt(uy * uy + 2 * G * h)) / G
sq(3, r'一個小球從斜台頂端飛出，飛出點離地 1.0 m。飛出時速度的水平分量為 3.0 m s$^{-1}$，垂直分量為 2.0 m s$^{-1}$（向上），如圖 1 所示。' + NZ,
   r'A small ball leaves the top of a ramp at a point 1.0 m above the ground. As it leaves, the horizontal component of its velocity is 3.0 m s$^{-1}$ and the vertical component is 2.0 m s$^{-1}$ (upwards), as shown in Figure 1. ' + NE,
   [P(1, 2, r'求小球到達最高點所需的時間。', r'Find the time taken for the ball to reach its highest point.',
      r'$0=2.0-9.81t$，$t=%s$ s \quad 1A' % f3(tt), r'$0=2.0-9.81t$, $t=%s$ s \quad 1A' % f3(tt), '1A'),
    P(2, 4, r'取向上為正，求小球由飛出至落地所需的時間。', r'Taking upwards as positive, find the time taken for the ball to reach the ground after leaving the ramp.',
      r'$-1.0=2.0t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s（捨去負根） \quad 1A' % f3(tl), r'$-1.0=2.0t-\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s (rejecting the negative root) \quad 1A' % f3(tl), '1M+1A'),
    P(1, 2, r'求落地點與飛出點之間的水平距離。', r'Find the horizontal distance between the point of leaving and the landing point.',
      r'$3.0\times%s=%s$ m \quad 1A' % (f3(tl), f3(ux * tl)), r'$3.0\times%s=%s$ m \quad 1A' % (f3(tl), f3(ux * tl)), '1A'),
    P(1, 2, r'一名學生在 (c) 中用 $2.0$ m s$^{-1}$ 乘以時間來求水平距離。指出他的錯誤。', r'In (c), a student multiplies $2.0$ m s$^{-1}$ by the time to find the horizontal distance. Point out his mistake.',
      r'2.0 m s$^{-1}$ 是垂直分量；水平距離只由水平分量 3.0 m s$^{-1}$（保持不變）決定 \quad 1', r'2.0 m s$^{-1}$ is the vertical component; the horizontal distance depends only on the horizontal component, 3.0 m s$^{-1}$ (which stays constant) \quad 1', '1')],
   fig_zh=fig_q16('zh'), fig_en=fig_q16('en'), **F1)

# ---- Q17 質量
h, u, m1, m2 = 1.8, 5.0, 0.10, 0.60
t = math.sqrt(2 * h / G)
K1, K2 = 0.5 * m1 * (u * u + 2 * G * h), 0.5 * m2 * (u * u + 2 * G * h)
sq(2, r'在同一時刻，一個 0.10 kg 的球和一個 0.60 kg 的球從離地 1.8 m 的同一高度，以相同速率 5.0 m s$^{-1}$ 被水平拋出。' + NZ,
   r'At the same instant, a 0.10 kg ball and a 0.60 kg ball are projected horizontally from the same height 1.8 m above the ground, both at 5.0 m s$^{-1}$. ' + NE,
   [P(2, 3, r'比較兩球在空中的時間，並加以解釋。', r'Compare the times of flight of the two balls and explain.',
      r'時間相同 \quad 1\\兩球的垂直初速度都是零，加速度都是 $g$（與質量無關），垂直運動相同 \quad 1', r'The times are equal \quad 1\\Both have zero initial vertical velocity and acceleration $g$ (independent of mass), so their vertical motions are the same \quad 1', '1+1'),
    P(2, 3, r'求兩球的水平射程。', r'Find the horizontal range of the balls.',
      r'$1.8=\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\射程 $=5.0\times%s=%s$ m（兩球相同） \quad 1A' % (f3(t), f3(t), f3(u * t)),
      r'$1.8=\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\Range $=5.0\times%s=%s$ m (the same for both) \quad 1A' % (f3(t), f3(t), f3(u * t)), '1M+1A'),
    P(2, 3, r'用能量守恆求每個球落地時的動能。', r'Using conservation of energy, find the kinetic energy of each ball on landing.',
      r'$E_\mathrm{K}=\frac12mu^2+mgh$ \quad 1M\\0.10 kg：$%s$ J；0.60 kg：$%s$ J \quad 1A' % (f3(K1), f3(K2)),
      r'$E_\mathrm{K}=\frac12mu^2+mgh$ \quad 1M\\0.10 kg: $%s$ J; 0.60 kg: $%s$ J \quad 1A' % (f3(K1), f3(K2)), '1M+1A')])

# ---- Q18 速度數據表
ts = [0, 0.2, 0.4, 0.6]
tab18 = {L: table([(Z(L, '$t$ / s', '$t$ / s'), ['0' if x == 0 else '%.1f' % x for x in ts]),
                   (Z(L, '$v_x$ / m s$^{-1}$', '$v_x$ / m s$^{-1}$'), ['2.5'] * 4),
                   (Z(L, '$v_y$ / m s$^{-1}$', '$v_y$ / m s$^{-1}$'), ['0' if x == 0 else f3(G * x) for x in ts])], cw=1.1, hw=2.0) for L in ('zh', 'en')}
sq(1, r'一個球被水平拋出，下表記錄了它在不同時刻速度的水平分量 $v_x$ 及垂直分量 $v_y$（向下為正）。忽略空氣阻力。',
   r'A ball is projected horizontally. The table records the horizontal component $v_x$ and vertical component $v_y$ (downwards positive) of its velocity at different times. Neglect air resistance.',
   [P(1, 2, r'$v_x$ 的數據說明了甚麼？', r'What do the data for $v_x$ show?',
      r'$v_x$ 不變，水平方向沒有加速度（沒有水平力） \quad 1', r'$v_x$ is constant: there is no horizontal acceleration (no horizontal force) \quad 1', '1'),
    P(2, 3, r'用 $v_y$ 的數據求球的垂直加速度。', r'Use the data for $v_y$ to find the vertical acceleration of the ball.',
      r'$a=\dfrac{\Delta v_y}{\Delta t}=\dfrac{%s-0}{0.6-0}$ \quad 1M\\$=9.81$ m s$^{-2}$ \quad 1A' % f3(G * 0.6), r'$a=\dfrac{\Delta v_y}{\Delta t}=\dfrac{%s-0}{0.6-0}$ \quad 1M\\$=9.81$ m s$^{-2}$ \quad 1A' % f3(G * 0.6), '1M+1A'),
    P(2, 3, r'求 $t=0.6$ s 時球的水平位移及垂直位移。', r'Find the horizontal and vertical displacements of the ball at $t=0.6$ s.',
      r'$s_x=2.5\times0.6=1.5$ m \quad 1A\\$s_y=\frac12(9.81)(0.6)^2=%s$ m \quad 1A' % f3(0.5 * G * 0.36), r'$s_x=2.5\times0.6=1.5$ m \quad 1A\\$s_y=\frac12(9.81)(0.6)^2=%s$ m \quad 1A' % f3(0.5 * G * 0.36), '1A+1A')],
   fig_zh=tab18['zh'], fig_en=tab18['en'])


# ---- Q20 平台射向牆
def fig_q20(L):
    H = 3.2
    b = ground(-1.9, 4.6) + block(-1.6, 0, H)
    b += ball(0.1, H + 0.1) + vec(0.25, H + 0.1, 0.8, 0, '$u$', 'above')
    b += r'\fill[gray!35] (3.6,0) rectangle (3.9,%.2f); \draw[thick] (3.6,0) -- (3.6,%.2f) -- (3.9,%.2f) -- (3.9,0);' % (H + 1.0, H + 1.0, H + 1.0)
    b += lab(3.9, H + 0.6, Z(L, '牆', 'wall'), 'right')
    b += para(0.1, H + 0.1, 3.6, 0.9, arrow=True)
    b += dv(-2.2, 0, H, '15 m', 'left') + gl(-2.35, H, -1.6, H)
    b += dh(0.1, 3.6, -0.55, '6.0 m') + gl(0.1, 0, 0.1, -0.7) + gl(3.6, 0, 3.6, -0.7)
    return pic(b)

H, d = 15.0, 6.0
ta, tb = d / 4.0, d / 8.0
ya, yb = 0.5 * G * ta ** 2, 0.5 * G * tb ** 2
assert math.sqrt(2 * H / G) > ta
sq(3, r'如圖 1 所示，一名學生在 15 m 高的平台邊緣把球水平拋向一幅高牆，牆與平台邊緣相距 6.0 m。' + NZ,
   r'As shown in Figure 1, a student throws a ball horizontally from the edge of a platform 15 m high towards a tall wall 6.0 m from the edge. ' + NE,
   [P(3, 4, r'球以 $u=4.0$ m s$^{-1}$ 拋出。證明球在落地前擊中牆，並求擊中點在拋出點之下多遠。', r'The ball is thrown at $u=4.0$ m s$^{-1}$. Show that it hits the wall before landing, and find how far below the point of projection it hits the wall.',
      r'到達牆需時 $\dfrac{6.0}{4.0}=1.5$ s \quad 1M\\落地需時 $\sqrt{\dfrac{2(15)}{9.81}}=%s$ s $>1.5$ s，所以先擊中牆 \quad 1\\下降 $\frac12(9.81)(1.5)^2=%s$ m \quad 1A' % (f3(math.sqrt(2 * H / G)), f3(ya)),
      r'Time to reach the wall $=\dfrac{6.0}{4.0}=1.5$ s \quad 1M\\Time to land $=\sqrt{\dfrac{2(15)}{9.81}}=%s$ s $>1.5$ s, so it hits the wall first \quad 1\\Drop $=\frac12(9.81)(1.5)^2=%s$ m \quad 1A' % (f3(math.sqrt(2 * H / G)), f3(ya)), '1M+1+1A'),
    P(2, 3, r'若改以 $u=8.0$ m s$^{-1}$ 拋出，擊中點在拋出點之下多遠？', r'If the ball is thrown at $u=8.0$ m s$^{-1}$ instead, how far below the point of projection does it hit the wall?',
      r'$t=\dfrac{6.0}{8.0}=0.75$ s \quad 1M\\下降 $\frac12(9.81)(0.75)^2=%s$ m \quad 1A' % f3(yb), r'$t=\dfrac{6.0}{8.0}=0.75$ s \quad 1M\\Drop $=\frac12(9.81)(0.75)^2=%s$ m \quad 1A' % f3(yb), '1M+1A'),
    P(2, 3, r'拋出速率加倍後，下降的距離變為原來的 $\dfrac14$。解釋原因。', r'When the speed of projection is doubled, the drop becomes $\dfrac14$ of the original. Explain why.',
      r'水平距離不變，速率加倍使到達牆的時間減半 \quad 1\\下降 $=\frac12gt^2\propto t^2$，時間減半，下降變為 $\dfrac14$ \quad 1', r'The horizontal distance is fixed, so doubling the speed halves the time to reach the wall \quad 1\\Drop $=\frac12gt^2\propto t^2$, so halving the time makes the drop $\dfrac14$ \quad 1', '1+1')],
   fig_zh=fig_q20('zh'), fig_en=fig_q20('en'), **F1)

# ---- Q21 由 v–t 圖分析
def fig_q21(L):
    b = graph_in(L, 0.7, 0, 3, 0.1, 0.5, xlab='$t$ / s', ylab='$v_x$ / m s$^{-1}$', xl=2, yl=2, sc=0.42, lines=[[(0, 2.0), (0.6, 2.0)]])
    b += r'\begin{scope}[shift={(5.0,0)}]' + graph_in(L, 0.7, 0, 7, 0.1, 1, xlab='$t$ / s', ylab='$v_y$ / m s$^{-1}$', xl=2, yl=1, sc=0.42, lines=[[(0, 0), (0.6, G * 0.6)]]) + r'\end{scope}'
    return pic(b)

t = 0.6
sq(2, r'一個球從高處被水平拋出，在 $t=0.6$ s 時落地。圖 1 是球速度的水平分量 $v_x$ 及垂直分量 $v_y$（向下為正）隨時間 $t$ 變化的線圖。',
   r'A ball is projected horizontally from a height and lands at $t=0.6$ s. Figure 1 shows how the horizontal component $v_x$ and the vertical component $v_y$ (downwards positive) of its velocity vary with time $t$.',
   [P(2, 3, r'求 $v_y$–$t$ 線圖的斜率，並寫出它代表甚麼。', r'Find the slope of the $v_y$–$t$ graph and state what it represents.',
      r'斜率 $=\dfrac{%s}{0.6}=9.81$ m s$^{-2}$ \quad 1A\\代表球的垂直加速度（重力加速度 $g$） \quad 1' % f3(G * t), r'Slope $=\dfrac{%s}{0.6}=9.81$ m s$^{-2}$ \quad 1A\\It represents the vertical acceleration (acceleration due to gravity $g$) \quad 1' % f3(G * t), '1A+1'),
    P(2, 3, r'用 $v_y$–$t$ 線圖求拋出點離地的高度。', r'Use the $v_y$–$t$ graph to find the height of the point of projection above the ground.',
      r'高度 = 線下面積 $=\frac12\times0.6\times%s$ \quad 1M\\$=%s$ m \quad 1A' % (f3(G * t), f3(0.5 * G * t * t)), r'Height = area under the graph $=\frac12\times0.6\times%s$ \quad 1M\\$=%s$ m \quad 1A' % (f3(G * t), f3(0.5 * G * t * t)), '1M+1A'),
    P(1, 2, r'用 $v_x$–$t$ 線圖求球的水平射程。', r'Use the $v_x$–$t$ graph to find the horizontal range of the ball.',
      r'面積 $=2.0\times0.6=1.2$ m \quad 1A', r'Area $=2.0\times0.6=1.2$ m \quad 1A', '1A')],
   fig_zh=fig_q21('zh'), fig_en=fig_q21('en'), **F1)


T = 'horiz'

# ---- HQ1 滑梯
def fig_h1(L):
    return ledge(L, H=1.6, R=3.4, hlab='0.60 m', ulab='2.8 m s$^{-1}$', what=('滑梯末端', 'end of\\\\slide'))

h, u = 0.60, 2.8
t = math.sqrt(2 * h / G)
sq(1, r'如圖 1 所示，公園一條滑梯的末端是水平的，離下方沙池的沙面 0.60 m。一名小童以 2.8 m s$^{-1}$ 的速率從滑梯末端水平滑出。視小童為一質點。' + NZ,
   r'As shown in Figure 1, the end of a playground slide is horizontal and 0.60 m above the sand in the sandpit below. A child leaves the end of the slide horizontally at 2.8 m s$^{-1}$. Treat the child as a particle. ' + NE,
   [P(2, 3, r'求小童在空中的時間。', r'Find the time the child is in the air.',
      r'$0.60=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), r'$0.60=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), '1M+1A'),
    P(1, 2, r'求小童落在沙面的位置與滑梯末端正下方的距離。', r'Find the distance from the point directly below the end of the slide to where the child lands.',
      r'$2.8\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), r'$2.8\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), '1A'),
    P(2, 3, r'另一名小童以兩倍的速率滑出。他在空中的時間和落地距離會怎樣改變？解釋你的答案。', r'Another child leaves the slide at twice the speed. How do the time in the air and the landing distance change? Explain your answer.',
      r'時間不變，因為時間只由高度（垂直運動）決定 \quad 1\\距離加倍（$=%s$ m），因為水平距離 $=ut$ \quad 1' % f3(2 * u * t), r'The time is unchanged, as it depends only on the height (vertical motion) \quad 1\\The distance doubles ($=%s$ m) since horizontal distance $=ut$ \quad 1' % f3(2 * u * t), '1+1')],
   fig_zh=fig_h1('zh'), fig_en=fig_h1('en'), **F1)


# ---- HQ2 跨街
def fig_h2(L):
    H = 2.8
    b = ground(-1.9, 6.6) + block(-1.6, 0, H, Z(L, '大廈', 'building'))
    b += ball(0.1, H + 0.1) + vec(0.25, H + 0.1, 0.8, 0, '$u$', 'above')
    b += r'\fill[gray!35] (4.2,0) rectangle (6.4,0.18); \draw[thick] (4.2,0) rectangle (6.4,0.18);'
    b += lab(5.3, 0.18, Z(L, '對面行人路', 'opposite pavement'), 'above')
    b += lab(2.1, 0.05, Z(L, '街道', 'street'), 'above')
    b += dv(-2.2, 0, H, '9.0 m', 'left') + gl(-2.35, H, -1.6, H)
    b += dh(0, 4.2, -0.55, '11 m') + gl(0, 0, 0, -0.7) + gl(4.2, 0, 4.2, -0.7)
    return pic(b)

h, w = 9.0, 11.0
t = math.sqrt(2 * h / G)
um = w / t
x10 = 10.0 * t
sq(2, r'如圖 1 所示，一名學生在 9.0 m 高的天台邊緣把一個球水平踢出，要讓球越過 11 m 闊的街道，落在對面的行人路上（行人路的高度可忽略）。' + NZ,
   r'As shown in Figure 1, a student kicks a ball horizontally from the edge of a rooftop 9.0 m high. The ball is to cross a street 11 m wide and land on the opposite pavement (the height of the pavement may be neglected). ' + NE,
   [P(2, 3, r'求球在空中的時間。', r'Find the time the ball is in the air.',
      r'$9.0=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), r'$9.0=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), '1M+1A'),
    P(2, 3, r'求踢出球的最低速率。', r'Find the minimum speed with which the ball must be kicked.',
      r'$u=\dfrac{11}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(um)), r'$u=\dfrac{11}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(um)), '1M+1A'),
    P(2, 3, r'若球以 10 m s$^{-1}$ 被水平踢出，求球落地處與大廈的距離，並說明球是否落在對面行人路上（行人路闊 3.0 m）。', r'If the ball is kicked horizontally at 10 m s$^{-1}$, find the distance from the building to where it lands, and state whether it lands on the opposite pavement (the pavement is 3.0 m wide).',
      r'$10\times%s=%s$ m \quad 1A\\介乎 11 m 與 14 m 之間，落在對面行人路上 \quad 1' % (f3(t), f3(x10)), r'$10\times%s=%s$ m \quad 1A\\Between 11 m and 14 m, so it lands on the opposite pavement \quad 1' % (f3(t), f3(x10)), '1A+1')],
   fig_zh=fig_h2('zh'), fig_en=fig_h2('en'), **F1)
assert w < x10 < w + 3.0

# ---- HQ3 改變高度的數據
u3 = 1.5
hs = [0.20, 0.40, 0.60, 0.80, 1.00]
ds = [u3 * math.sqrt(2 * hh / G) for hh in hs]
dstr = [f3(dd) for dd in ds]
kq = [float(dd) ** 2 / hh for dd, hh in zip(dstr, hs)]
kav = sum(kq) / len(kq)
u_est = math.sqrt(kav * G / 2)
tab_h3 = {L: table([(Z(L, '$h$ / m', '$h$ / m'), ['%.2f' % hh for hh in hs]), (Z(L, '$d$ / m', '$d$ / m'), dstr)], cw=1.1, hw=1.3) for L in ('zh', 'en')}
sq(3, r'一名學生用發射器每次以相同速率 $u$ 把小球水平射出，並改變發射器的高度 $h$，量度落點與發射器正下方的水平距離 $d$，結果如下表。忽略空氣阻力，取 $g=9.81$ m s$^{-2}$。',
   r'A student uses a launcher to fire a small ball horizontally at the same speed $u$ each time. She varies the height $h$ of the launcher and measures the horizontal distance $d$ from the point directly below the launcher to the landing point. The results are shown in the table. Neglect air resistance and take $g=9.81$ m s$^{-2}$.',
   [P(2, 3, r'計算每組數據的 $\dfrac{d^2}{h}$，從而說明 $d^2\propto h$。', r'Calculate $\dfrac{d^2}{h}$ for each set of data, and hence show that $d^2\propto h$.',
      r'$\dfrac{d^2}{h}$：%s（單位 m） \quad 1\\各值大致相同（常數），所以 $d^2\propto h$ \quad 1' % '、'.join(sf(k, 3) for k in kq),
      r'$\dfrac{d^2}{h}$: %s (in m) \quad 1\\The values are approximately equal (constant), so $d^2\propto h$ \quad 1' % ', '.join(sf(k, 3) for k in kq), '1+1'),
    P(2, 4, r'由 $h=\frac12gt^2$ 及 $d=ut$ 證明 $\dfrac{d^2}{h}=\dfrac{2u^2}{g}$，並求 $u$。', r'Using $h=\frac12gt^2$ and $d=ut$, show that $\dfrac{d^2}{h}=\dfrac{2u^2}{g}$, and find $u$.',
      r'$t=\dfrac{d}{u}$ 代入：$h=\dfrac{gd^2}{2u^2}$，即 $\dfrac{d^2}{h}=\dfrac{2u^2}{g}$ \quad 1\\$u=\sqrt{\dfrac{%s\times9.81}{2}}=%s$ m s$^{-1}$ \quad 1A' % (sf(kav, 3), sf(u_est, 2)),
      r'Substituting $t=\dfrac{d}{u}$: $h=\dfrac{gd^2}{2u^2}$, i.e. $\dfrac{d^2}{h}=\dfrac{2u^2}{g}$ \quad 1\\$u=\sqrt{\dfrac{%s\times9.81}{2}}=%s$ m s$^{-1}$ \quad 1A' % (sf(kav, 3), sf(u_est, 2)), '1+1A'),
    P(1, 2, r'把 $h$ 加倍，$d$ 並沒有加倍。解釋原因。', r'Doubling $h$ does not double $d$. Explain why.',
      r'$d=ut$ 而 $t=\sqrt{\dfrac{2h}{g}}\propto\sqrt{h}$，所以 $d\propto\sqrt{h}$，$h$ 加倍時 $d$ 只變為 $\sqrt2$ 倍 \quad 1',
      r'$d=ut$ and $t=\sqrt{\dfrac{2h}{g}}\propto\sqrt{h}$, so $d\propto\sqrt{h}$; doubling $h$ makes $d$ only $\sqrt2$ times larger \quad 1', '1')],
   fig_zh=tab_h3['zh'], fig_en=tab_h3['en'])
assert abs(u_est - 1.5) < 0.02


# ---- HQ4 飛鏢
def fig_h4(L):
    Y = 1.5
    b = r'\draw[line width=2.5pt] (5.4,0.3) -- (5.4,2.7);'
    b += r'\fill (5.32,%.2f) circle (0.06);' % Y + lab(5.5, Y, Z(L, '靶心', 'bullseye'), 'right')
    b += lab(5.4, 2.7, Z(L, '鏢靶', 'dartboard'), 'above')
    b += r'\draw[thick] (0,%.2f) -- (0.55,%.2f); \fill (0.55,%.2f) -- (0.45,%.2f) -- (0.45,%.2f) -- cycle; \draw[thick] (0,%.2f) -- (-0.15,%.2f) (0,%.2f) -- (-0.15,%.2f);' % (Y, Y, Y, Y + 0.05, Y - 0.05, Y, Y + 0.1, Y, Y - 0.1)
    b += lab(0.2, Y + 0.1, Z(L, '飛鏢', 'dart'), 'above')
    b += r'\draw[gray,dashed] (0.6,%.2f) -- (5.3,%.2f);' % (Y, Y)
    b += para(0.6, Y, 5.35, Y - 0.75, sty='thick', arrow=True)
    b += vec(0.6, Y - 0.35, 0.8, 0, '8.0 m s$^{-1}$', 'below')
    b += dh(0, 5.4, 0.0, '2.37 m', 'below') + gl(0, Y - 0.2, 0, -0.15)
    return pic(b)

u, d = 8.0, 2.37
t = d / u
yd = 0.5 * G * t * t
t2 = math.sqrt(2 * 0.10 / G)
sq(2, r'如圖 1 所示，一名學生在離鏢靶 2.37 m 處，把飛鏢正對着靶心以 8.0 m s$^{-1}$ 水平擲出。視飛鏢為一質點。' + NZ,
   r'As shown in Figure 1, a student 2.37 m from a dartboard throws a dart horizontally at 8.0 m s$^{-1}$, aimed directly at the bullseye. Treat the dart as a particle. ' + NE,
   [P(1, 2, r'求飛鏢到達鏢靶所需的時間。', r'Find the time taken for the dart to reach the board.',
      r'$t=\dfrac{2.37}{8.0}=%s$ s \quad 1A' % f3(t), r'$t=\dfrac{2.37}{8.0}=%s$ s \quad 1A' % f3(t), '1A'),
    P(2, 3, r'飛鏢擊中靶心之下多遠的位置？', r'How far below the bullseye does the dart hit?',
      r'$y=\frac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (f3(t), f3(yd)), r'$y=\frac12(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (f3(t), f3(yd)), '1M+1A'),
    P(2, 3, r'若要飛鏢只擊中靶心之下 0.10 m，擲出速率要多少？', r'What speed of throw is needed for the dart to hit only 0.10 m below the bullseye?',
      r'$0.10=\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\$u=\dfrac{2.37}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t2), f3(t2), f3(d / t2)),
      r'$0.10=\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\$u=\dfrac{2.37}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t2), f3(t2), f3(d / t2)), '1M+1A')],
   fig_zh=fig_h4('zh'), fig_en=fig_h4('en'), **F1)


# ---- HQ5 發射器射入杯
def fig_h5(L):
    H = 2.0
    b = ground(-1.9, 4.6) + block(-1.6, 0, H, Z(L, '枱', 'bench'))
    b += r'\draw[thick,fill=gray!40] (-0.9,%.2f) rectangle (0,%.2f);' % (H, H + 0.3) + lab(-0.45, H + 0.3, Z(L, '發射器', 'launcher'), 'above')
    b += ball(0.1, H + 0.15, 0.08)
    b += para(0.1, H + 0.15, 3.5, 0.45)
    b += r'\draw[thick] (3.2,0.5) -- (3.3,0) -- (3.7,0) -- (3.8,0.5);' + lab(3.95, 0.3, Z(L, '杯', 'cup'), 'right')
    b += dv(-2.2, 0, H + 0.15, '0.95 m', 'left') + gl(-2.35, H + 0.15, -1.6, H + 0.15)
    b += dh(0.1, 3.5, -0.55, '1.60 m') + gl(0.1, 0, 0.1, -0.7) + gl(3.5, 0, 3.5, -0.7)
    return pic(b)

h, R, sh = 0.95, 1.60, 0.12
t = math.sqrt(2 * h / G)
sq(2, r'如圖 1 所示，一部發射器在離地 0.95 m 處把小球水平射出，要射進地上與發射點水平相距 1.60 m 的杯中（杯的高度可忽略）。' + NZ,
   r'As shown in Figure 1, a launcher fires a small ball horizontally from 0.95 m above the floor. The ball is meant to land in a cup on the floor 1.60 m horizontally from the point of firing (the height of the cup may be neglected). ' + NE,
   [P(2, 3, r'求小球射出所需的速率。', r'Find the required speed of the ball.',
      r'$0.95=\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\$u=\dfrac{1.60}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(R / t)),
      r'$0.95=\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\$u=\dfrac{1.60}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(R / t)), '1M+1A'),
    P(2, 3, r'實際上小球落在杯前 0.12 m 處。假設發射高度正確，求小球實際射出的速率。', r'In fact the ball lands 0.12 m short of the cup. Assuming the height of firing is correct, find the actual speed of the ball.',
      r'時間不變：$u=\dfrac{1.60-0.12}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3((R - sh) / t)), r'The time is unchanged: $u=\dfrac{1.60-0.12}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3((R - sh) / t)), '1M+1A'),
    P(1, 2, r'提出一個可能令小球射不到杯的原因。', r'Suggest one possible reason why the ball falls short of the cup.',
      r'空氣阻力減慢了小球；或發射器的彈簧未完全壓縮，射出速率較低 \quad 1', r'Air resistance slows the ball; or the launcher spring is not fully compressed, giving a lower speed \quad 1', '1')],
   fig_zh=fig_h5('zh'), fig_en=fig_h5('en'), **F1)


# ---- HQ6 牆上兩條水平喉管
def fig_h6(L):
    b = ground(-1.0, 4.0)
    b += r'\fill[gray!25] (-0.6,0) rectangle (0,3.3); \draw[thick] (0,0) -- (0,3.3);'
    b += r'\draw[thick,fill=white] (0,2.4) rectangle (0.35,2.56) (0,0.6) rectangle (0.35,0.76);'
    b += lab(0.15, 2.56, 'A', 'above') + lab(0.15, 0.76, 'B', 'above')
    b += para(0.38, 2.48, 2.6, 0.05) + para(0.38, 0.68, 2.6, 0.05)
    b += dv(-0.85, 0, 2.48, '0.80 m', 'left') + gl(-1.0, 2.48, -0.6, 2.48)
    b += dv(3.3, 0, 0.68, '0.20 m', 'right') + gl(2.8, 0.68, 3.45, 0.68)
    return pic(b)

hA, uA, hB, uB = 0.80, 2.0, 0.20, 4.0
tA, tB = math.sqrt(2 * hA / G), math.sqrt(2 * hB / G)
sq(2, r'如圖 1 所示，牆上有兩條水平喉管 A 和 B。A 離地 0.80 m，射出的水速為 2.0 m s$^{-1}$；B 離地 0.20 m，射出的水速為 4.0 m s$^{-1}$。視水為一連串質點。' + NZ,
   r'As shown in Figure 1, there are two horizontal pipes A and B on a wall. A is 0.80 m above the ground and its water leaves at 2.0 m s$^{-1}$; B is 0.20 m above the ground and its water leaves at 4.0 m s$^{-1}$. Treat the water as a stream of particles. ' + NE,
   [P(2, 3, r'求 A 的水落地處與牆的距離。', r'Find the distance from the wall to where the water from A lands.',
      r'$t_A=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s \quad 1M\\$2.0\times%s=%s$ m \quad 1A' % (f3(tA), f3(tA), f3(uA * tA)),
      r'$t_A=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s \quad 1M\\$2.0\times%s=%s$ m \quad 1A' % (f3(tA), f3(tA), f3(uA * tA)), '1M+1A'),
    P(2, 3, r'求 B 的水落地處與牆的距離，並與 (a) 比較。', r'Find the distance from the wall to where the water from B lands, and compare it with (a).',
      r'$t_B=%s$ s，距離 $=4.0\times%s=%s$ m \quad 1A\\兩者落在同一位置 \quad 1' % (f3(tB), f3(tB), f3(uB * tB)), r'$t_B=%s$ s, distance $=4.0\times%s=%s$ m \quad 1A\\Both land at the same place \quad 1' % (f3(tB), f3(tB), f3(uB * tB)), '1A+1'),
    P(1, 2, r'B 的水速是 A 的兩倍，但射程相同。解釋原因。', r'The water from B is twice as fast as that from A, yet the ranges are equal. Explain why.',
      r'B 的高度是 A 的 $\dfrac14$，下落時間只有 A 的一半（$t\propto\sqrt{h}$），速率加倍與時間減半互相抵消 \quad 1', r'B is $\dfrac14$ as high as A, so its fall time is half of A’s ($t\propto\sqrt{h}$); doubling the speed and halving the time cancel out \quad 1', '1')],
   fig_zh=fig_h6('zh'), fig_en=fig_h6('en'), **F1)
assert abs(uA * tA - uB * tB) < 1e-9


# ---- HQ7 兩座大廈
def fig_h7(L):
    b = ground(-1.9, 6.2) + block(-1.6, 0, 3.6, 'A') + block(3.0, 5.8, 2.4, 'B')
    b += ball(0.1, 3.7) + vec(0.25, 3.7, 0.8, 0, '$u$', 'above')
    b += dv(-2.2, 0, 3.6, '30 m', 'left') + gl(-2.35, 3.6, -1.6, 3.6)
    b += dv(6.1, 0, 2.4, '20 m', 'right') + gl(5.8, 2.4, 6.25, 2.4)
    b += dh(0, 3.0, -0.55, '12 m') + gl(0, 0, 0, -0.7) + gl(3.0, 0, 3.0, -0.7)
    return pic(b)

HA, HB, gap = 30.0, 20.0, 12.0
u1 = 15.0
t1 = gap / u1; y1 = 0.5 * G * t1 ** 2
tm = math.sqrt(2 * (HA - HB) / G); umin = gap / tm
u3 = 5.0; t3 = gap / u3; y3 = 0.5 * G * t3 ** 2; hw = HA - y3
assert y1 < HA - HB and math.sqrt(2 * HA / G) > t3 and 0 < hw < HB
sq(3, r'如圖 1 所示，大廈 A 高 30 m，大廈 B 高 20 m，兩者相距 12 m。一名學生在 A 的天台邊緣把一個球以速率 $u$ 水平拋向 B。' + NZ,
   r'As shown in Figure 1, building A is 30 m high and building B is 20 m high; they are 12 m apart. A student throws a ball horizontally at speed $u$ from the edge of the roof of A towards B. ' + NE,
   [P(2, 3, r'若 $u=15$ m s$^{-1}$，證明球會落在 B 的天台上。', r'If $u=15$ m s$^{-1}$, show that the ball lands on the roof of B.',
      r'到達 B 需時 $\dfrac{12}{15}=0.80$ s，下降 $\frac12(9.81)(0.80)^2=%s$ m \quad 1M\\$%s$ m $<10$ m（A、B 高度差），球經過 B 的邊緣時仍在 B 的天台之上，所以落在 B 的天台上 \quad 1' % (f3(y1), f3(y1)),
      r'Time to reach B $=\dfrac{12}{15}=0.80$ s; drop $=\frac12(9.81)(0.80)^2=%s$ m \quad 1M\\$%s$ m $<10$ m (the height difference), so the ball is still above B’s roof as it passes B’s edge and lands on the roof \quad 1' % (f3(y1), f3(y1)), '1M+1'),
    P(2, 3, r'求球能落在 B 的天台上的最低速率。', r'Find the minimum speed for the ball to land on the roof of B.',
      r'下降 10 m：$10=\frac12(9.81)t^2$，$t=%s$ s \quad 1M\\$u=\dfrac{12}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(tm), f3(tm), f3(umin)),
      r'Falling 10 m: $10=\frac12(9.81)t^2$, $t=%s$ s \quad 1M\\$u=\dfrac{12}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(tm), f3(tm), f3(umin)), '1M+1A'),
    P(2, 3, r'若 $u=5.0$ m s$^{-1}$，球會擊中 B 的外牆。求擊中點離地的高度。', r'If $u=5.0$ m s$^{-1}$, the ball hits the wall of B. Find the height above the ground at which it hits.',
      r'到達 B 的外牆需時 $\dfrac{12}{5.0}=2.4$ s，下降 $\frac12(9.81)(2.4)^2=%s$ m \quad 1M\\高度 $=30-%s=%s$ m \quad 1A' % (f3(y3), f3(y3), f3(hw)),
      r'Time to reach B’s wall $=\dfrac{12}{5.0}=2.4$ s; drop $=\frac12(9.81)(2.4)^2=%s$ m \quad 1M\\Height $=30-%s=%s$ m \quad 1A' % (f3(y3), f3(y3), f3(hw)), '1M+1A')],
   fig_zh=fig_h7('zh'), fig_en=fig_h7('en'), **F1)


# ---- HQ8 軌跡圖
u8 = 1.2 / math.sqrt(2 * 0.8 / G)
def fig_h8(L):
    k = G / (2 * u8 * u8)
    pts = fpts(lambda x: k * x * x, 0, 1.2)
    ylab = Z(L, '$y$ / m（拋出點之下）', '$y$ / m (below the point of projection)')
    return pic(graph_in(L, 2.4, 0, 2.0, 0.2, 0.2, xlab='$x$ / m', ylab=ylab, xl=2, yl=2, sc=0.42, lines=[(pts, 'very thick')],
                        marks=[(1.2, 0.8, 'P', 'above left')]))

t8 = math.sqrt(2 * 0.8 / G)
sq(2, r'一個球被水平拋出，圖 1 是它的軌跡：$x$ 是與拋出點的水平距離，$y$ 是在拋出點之下的垂直距離。球在 P 點時被一塊板擋住。' + NZ,
   r'A ball is projected horizontally. Figure 1 shows its trajectory: $x$ is the horizontal distance from the point of projection and $y$ is the vertical distance below it. The ball is stopped by a board at point P. ' + NE,
   [P(2, 3, r'從圖中讀出 P 點的 $y$，並求球由拋出至到達 P 的時間。', r'Read the value of $y$ at P from the graph and find the time taken for the ball to reach P.',
      r'$y=0.80$ m \quad 1\\$0.80=\frac12(9.81)t^2$，$t=%s$ s \quad 1A' % f3(t8), r'$y=0.80$ m \quad 1\\$0.80=\frac12(9.81)t^2$, $t=%s$ s \quad 1A' % f3(t8), '1+1A'),
    P(1, 2, r'求球的拋出速率。', r'Find the speed of projection of the ball.',
      r'$u=\dfrac{1.2}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t8), f3(u8)), r'$u=\dfrac{1.2}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t8), f3(u8)), '1A'),
    P(2, 3, r'在圖 1 上畫出以兩倍速率從同一點水平拋出的球的軌跡，直至 $y=0.80$ m。', r'On Figure 1, draw the trajectory of a ball projected horizontally from the same point at twice the speed, up to $y=0.80$ m.',
      r'由原點出發的拋物線，較原軌跡平 \quad 1\\在 $y=0.80$ m 時 $x=2.4$ m（每個 $y$ 對應的 $x$ 加倍），例如經過 $(1.2, 0.20)$ \quad 1', r'A parabola from the origin, flatter than the original \quad 1\\At $y=0.80$ m, $x=2.4$ m (doubling $x$ for each $y$), e.g. passing through $(1.2, 0.20)$ \quad 1', '1+1')],
   fig_zh=fig_h8('zh'), fig_en=fig_h8('en'), **F1)

# ---- HQ9 碼頭擲石（文字）
h, u = 2.5, 9.0
t = math.sqrt(2 * h / G)
sq(1, r'一名學生站在碼頭邊，在水面之上 2.5 m 處把一塊石以 9.0 m s$^{-1}$ 水平擲出。' + NZ,
   r'A student standing at the edge of a pier throws a stone horizontally at 9.0 m s$^{-1}$ from 2.5 m above the water. ' + NE,
   [P(2, 3, r'求石在空中的時間。', r'Find the time the stone is in the air.',
      r'$2.5=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), r'$2.5=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), '1M+1A'),
    P(1, 2, r'求石落到水面的位置與擲出點正下方的距離。', r'Find the distance from the point directly below the point of release to where the stone hits the water.',
      r'$9.0\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), r'$9.0\times%s=%s$ m \quad 1A' % (f3(t), f3(u * t)), '1A'),
    P(2, 3, r'他的朋友在水面之上 5.0 m 處以相同速率把石水平擲出。朋友的石落點距離是學生的多少倍？', r'His friend throws a stone horizontally at the same speed from 5.0 m above the water. How many times the student’s distance is the friend’s?',
      r'$t\propto\sqrt{h}$，射程 $\propto t$ \quad 1M\\$\sqrt{\dfrac{5.0}{2.5}}=\sqrt2\approx1.41$ 倍 \quad 1A', r'$t\propto\sqrt{h}$ and range $\propto t$ \quad 1M\\$\sqrt{\dfrac{5.0}{2.5}}=\sqrt2\approx1.41$ times \quad 1A', '1M+1A')])


# ---- HQ10 枱與箱
def fig_h10(L):
    H = 2.7
    b = ground(-1.9, 5.6) + block(-1.6, 0, H, Z(L, '枱', 'table'))
    b += ball(0.1, H + 0.1) + vec(0.25, H + 0.1, 0.8, 0, '1.2 m s$^{-1}$', 'above')
    b += block(2.0, 3.2, 1.2, Z(L, '箱', 'box'))
    b += dv(-2.2, 0, H, '0.90 m', 'left') + gl(-2.35, H, -1.6, H)
    b += dv(3.5, 0, 1.2, '0.40 m', 'right') + gl(3.2, 1.2, 3.65, 1.2)
    b += dh(0, 2.0, -0.55, '0.50 m') + gl(0, 0, 0, -0.7) + gl(2.0, 0, 2.0, -0.7)
    b += dh(2.0, 3.2, -0.55, '0.30 m')
    gl_ = gl(3.2, 0, 3.2, -0.7)
    return pic(b + gl_)

h, hb, x1, wb, u = 0.90, 0.40, 0.50, 0.30, 1.2
t = math.sqrt(2 * (h - hb) / G)
sq(3, r'如圖 1 所示，一粒彈珠以 1.2 m s$^{-1}$ 的速率從 0.90 m 高的枱邊水平滾出。地上有一個高 0.40 m、闊 0.30 m 的箱，箱的近邊與枱邊正下方相距 0.50 m。' + NZ,
   r'As shown in Figure 1, a marble rolls horizontally off the edge of a table 0.90 m high at 1.2 m s$^{-1}$. On the floor there is a box 0.40 m high and 0.30 m wide; its near side is 0.50 m from the point directly below the edge of the table. ' + NE,
   [P(2, 3, r'求彈珠下降到箱頂的高度所需的時間。', r'Find the time taken for the marble to fall to the level of the top of the box.',
      r'下降 $0.90-0.40=0.50$ m：$0.50=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), r'Fall of $0.90-0.40=0.50$ m: $0.50=\frac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % f3(t), '1M+1A'),
    P(1, 2, r'證明彈珠不會落在箱頂上。', r'Show that the marble does not land on top of the box.',
      r'這時水平距離 $=1.2\times%s=%s$ m $<0.50$ m，彈珠仍未到達箱的上方，所以不會落在箱頂上（它會撞向箱的近邊側面） \quad 1' % (f3(t), f3(u * t)), r'Horizontal distance at that time $=1.2\times%s=%s$ m $<0.50$ m, so the marble has not yet reached the region above the box and cannot land on its top (it hits the near side of the box) \quad 1' % (f3(t), f3(u * t)), '1'),
    P(3, 4, r'求彈珠能落在箱頂上的最低及最高速率。', r'Find the minimum and maximum speeds for the marble to land on top of the box.',
      r'時間同為 %s s \quad 1M\\最低：$\dfrac{0.50}{%s}=%s$ m s$^{-1}$ \quad 1A\\最高：$\dfrac{0.80}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(x1 / t), f3(t), f3((x1 + wb) / t)),
      r'The time is %s s in both cases \quad 1M\\Minimum: $\dfrac{0.50}{%s}=%s$ m s$^{-1}$ \quad 1A\\Maximum: $\dfrac{0.80}{%s}=%s$ m s$^{-1}$ \quad 1A' % (f3(t), f3(t), f3(x1 / t), f3(t), f3((x1 + wb) / t)), '1M+1A+1A')],
   fig_zh=fig_h10('zh'), fig_en=fig_h10('en'), **F1)


# ======================================================================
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
    assert cnt == Counter({('indep', 'MC'): 33, ('indep', 'SQ'): 20, ('indep', 'S'): 13,
                           ('horiz', 'MC'): 17, ('horiz', 'SQ'): 10, ('horiz', 'S'): 7}), cnt
    dif = Counter(q['diff'] for q in Q)
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert 25 <= dif[1] <= 35 and 45 <= dif[2] <= 55 and 15 <= dif[3] <= 25, dif
    assert all(11 <= ans[k] <= 14 for k in 'ABCD'), ans
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig_zh') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig_zh') or any(p.get('fig_zh') for p in q['parts'])))
    return dict(sorted(dif.items())), dict(sorted(ans.items())), figs, sqf


_R = _selfcheck()
if __name__ == '__main__':
    print(len(Q), _R)
