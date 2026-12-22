# B2 新題：自由落體與垂直上拋（批次 B2-b5）
# 以自由落體、垂直上拋及彈跳球為主，著重正方向及 g 的符號。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math

TOPICS = {'free': {'zh': '自由落體與垂直上拋', 'en': 'Free fall and vertical projection'}}
T = 'free'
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


def sg(x, n=3):
    """帶正負號：+3.70 / −3.70（用 LaTeX 減號，放在 $ 內）。"""
    return ('+' if x > 0 else '-') + sf(abs(x), n) if x != 0 else '0'


U1 = r'm s$^{-1}$'
U2 = r'm s$^{-2}$'
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'

LAB = {
    'zh': {'ground': '地面', 'sea': '海面', 'water': '水面', 'launch': '拋出點', 'P': 'P', 'not': '（不按比例）'},
    'en': {'ground': 'ground', 'sea': 'sea', 'water': 'water', 'launch': 'point of projection', 'P': 'P', 'not': '(not to scale)'},
}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def dimv(x, y1, y2, lab, side='right'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)
    s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (side, x, (y1 + y2) / 2, lab)
    return s


def base_line(kind, x0, x1, L):
    s = ''
    if kind == 'ground':
        s += r'\draw[thick] (%.2f,0) -- (%.2f,0);' % (x0, x1)
        x = x0 + 0.15
        while x < x1:
            s += r'\draw (%.2f,0) -- ++(-0.16,-0.16);' % x
            x += 0.25
    else:
        x = x0
        s += r'\draw[thick] (%.2f,0)' % x0
        while x < x1 - 0.01:
            s += r' .. controls (%.2f,0.09) and (%.2f,-0.09) .. (%.2f,0)' % (x + 0.12, x + 0.28, x + 0.4)
            x += 0.4
        s += ';'
    s += r'\node[below,inner sep=3pt] at (%.2f,-0.12) {%s};' % (x1 - 0.5, LAB[L][kind])
    return s


def scene(L, H=3.0, hlab='', struct='building', base='ground', arrow=None, ulab='', extra=None, ballx=2.15, dimx=3.3):
    """側視圖：結構（building/cliff/tree/bridge/balloon/none）、拋出點的球、高度標示。"""
    b = PIC
    bx, by = ballx, H
    if struct == 'building':
        b += r'\draw[thick,fill=gray!15] (0,0) rectangle (1.9,%.2f);' % H
        for i in range(int(H / 0.8)):
            yy = 0.35 + i * 0.8
            if yy + 0.4 < H:
                b += r'\draw (0.35,%.2f) rectangle (0.75,%.2f) (1.15,%.2f) rectangle (1.55,%.2f);' % (yy, yy + 0.4, yy, yy + 0.4)
    elif struct == 'cliff':
        b += r'\draw[thick,fill=gray!25] (-0.2,0) -- (-0.2,%.2f) -- (1.9,%.2f) -- (1.75,%.2f) -- (1.95,%.2f) -- (1.8,0) -- cycle;' % (H, H, H * 0.65, H * 0.3, )
    elif struct == 'tree':
        b += r'\draw[thick,fill=gray!30] (0.75,0) rectangle (1.05,%.2f);' % (H + 0.4)
        for cx, cy, rr in ((0.35, 0.55, 0.5), (1.6, 0.55, 0.5), (0.9, 0.95, 0.6), (0.95, 0.45, 0.5)):
            b += r'\draw[thick,fill=gray!10] (%.2f,%.2f) circle (%.2f);' % (cx, H + cy, rr)
        b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (bx, H + 0.12, bx, H + 0.2)
        by = H
    elif struct == 'bridge':
        b += r'\draw[thick,fill=gray!20] (-0.4,%.2f) rectangle (1.9,%.2f);' % (H - 0.25, H)
        b += r'\draw[thick,fill=gray!20] (0.2,0) rectangle (0.6,%.2f);' % (H - 0.25)
        by = H + 0.12
    elif struct == 'balloon':
        b += r'\draw[thick,fill=gray!10] (%.2f,%.2f) circle (0.62);' % (bx, H + 1.55)
        b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (bx - 0.45, H + 1.12, bx - 0.18, H + 0.55, bx + 0.45, H + 1.12, bx + 0.18, H + 0.55)
        b += r'\draw[thick,fill=gray!40] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (bx - 0.18, H + 0.3, bx + 0.18, H + 0.55)
        b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (bx, H + 0.3, bx, H + 0.1)
    b += base_line(base, -0.4 if struct not in ('cliff',) else 1.8, max(4.6, dimx + 1.3), L)
    if struct == 'cliff':
        b += r'\draw[thick] (-0.2,0) -- (1.8,0);'
    # 球
    if struct == 'balloon':
        b += r'\draw[fill=gray!60] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (bx - 0.1, H - 0.1, bx + 0.1, H + 0.1)
    else:
        b += r'\draw[fill=gray!60] (%.2f,%.2f) circle (0.12);' % (bx, by)
    if arrow == 'up':
        ax = bx + (0.95 if struct == 'balloon' else 0)
        y0 = H + (1.2 if struct == 'balloon' else by - H + 0.2)
        b += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,right,inner sep=3pt] {%s};' % (ax, y0, ax, y0 + 0.9, ulab)
    elif arrow == 'down':
        b += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,right,inner sep=3pt] {%s};' % (bx + 0.3, by - 0.05, bx + 0.3, by - 0.95, ulab)
    if hlab:
        b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (bx + 0.15, H, dimx + 0.15, H)
        b += dimv(dimx, 0, H, hlab)
    if extra:
        b += extra
    return b + END


def graph(L, curves, xmax, ymin, ymax, sx, sy, xt=(), yt=(), ylab=r'$v$ / m s$^{-1}$', xlab=r'$t$ / s',
          pts=(), guides=(), xtpos='below'):
    """線圖：curves 是 [(x,y),...] 折線（數據單位）；xt/yt = [(值, 標籤)]；pts=[(x,y,標籤,位置)]；guides=[(x,y)] 畫虛線到兩軸。"""
    X = lambda x: x * sx
    Y = lambda y: y * sy
    b = PIC
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (Y(ymin) - (0.25 if ymin < 0 else 0), Y(ymax) + 0.45, ylab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (X(xmax) + 0.45, xlab)
    b += r'\node[%s,inner sep=2pt] at (0,0) {0};' % ('left' if ymin < 0 else 'below left')
    for x, y in guides:
        b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (X(x), X(x), Y(y), Y(y))
    for c in curves:
        b += r'\draw[thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in c) + ';'
    for v, lab in xt:
        pos = xtpos
        if isinstance(lab, tuple):
            lab, pos = lab
        b += r'\draw (%.3f,0) -- (%.3f,0.08);' % (X(v), X(v))
        b += r'\node[%s,inner sep=2pt] at (%.3f,0) {%s};' % (pos, X(v), lab)
    for v, lab in yt:
        b += r'\draw (0,%.3f) -- (0.08,%.3f);' % (Y(v), Y(v))
        b += r'\node[left,inner sep=2pt] at (0,%.3f) {%s};' % (Y(v), lab)
    for x, y, lab, pos in pts:
        b += r'\fill (%.3f,%.3f) circle (1.5pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(x), Y(y), pos, X(x), Y(y), lab)
    return b + END


def g4(L, curves, ylab, mid=True, xlab=r'$t$'):
    """四幅小線圖 A–D（2×2）。curves[i] 是折線清單，座標 x∈[0,1]，y∈[-1,1]（mid）或 [0,1]。"""
    W, Hh = 2.3, (0.8 if mid else 1.4)
    b = PIC
    for i, cs in enumerate(curves):
        ox = (i % 2) * 4.0
        oy = -(i // 2) * (2.6 if mid else 2.4)
        y0 = oy
        b += r'\node[font=\bfseries] at (%.2f,%.2f) {%s};' % (ox - 0.55, oy + Hh + 0.25, 'ABCD'[i])
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[above,font=\footnotesize] {%s};' % (ox, oy - (Hh + 0.1 if mid else 0), ox, oy + Hh + 0.3, ylab)
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[right,font=\footnotesize] {%s};' % (ox, y0, ox + W + 0.3, y0, xlab)
        b += r'\node[below left,inner sep=1pt,font=\footnotesize] at (%.2f,%.2f) {0};' % (ox, y0)
        for c in cs:
            b += r'\draw[thick] ' + ' -- '.join('(%.3f,%.3f)' % (ox + x * W, oy + y * Hh) for x, y in c) + ';'
    return b + END


def parab(f, x0, x1, n=24):
    return [(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]


def table(L, rows, cw=1.35, hw=2.4):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    rh = 0.62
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


def tab(rows_zh, rows_en, **k):
    return {'fig_zh': table('zh', rows_zh, **k), 'fig_en': table('en', rows_en, **k)}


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


def V(x, n=3):
    """選項文字：帶單位 m s^-1 的數值（$ 內帶號）。"""
    return r'$%s$ m s$^{-1}$' % sg(x, n)


NA = '忽略空氣阻力。'
NAE = 'Neglect air resistance.'
Q = []

# =====================================================================
# MC（50）
# =====================================================================
# M1 易：由靜止落下 2.5 s 後的速率
t = 2.5
v = g * t
Q.append(mc(1,
    r'一個花盆從窗台由靜止跌下。%s花盆跌下 2.5 s 後（仍未着地）的速率是多少？' % NA,
    r'A flower pot falls from rest from a window ledge. %s What is the speed of the pot 2.5 s after it starts to fall (before it reaches the ground)?' % NAE,
    sf(v) + ' ' + U1, [sf(0.5 * g * t) + ' ' + U1, sf(0.5 * g * t * t) + ' ' + U1, sf(g / t) + ' ' + U1], 'C',
    r'$v=u+at=0+(9.81)(2.5)=%s$ %s。A：誤用 $\frac{1}{2}gt$；B：算出的是下落距離 $\frac{1}{2}gt^2$；D：誤把 $g$ 除以 $t$。' % (sf(v), U1),
    r'$v=u+at=0+(9.81)(2.5)=%s$ %s. A: wrongly used $\frac{1}{2}gt$; B: this is the distance fallen $\frac{1}{2}gt^2$; D: $g$ wrongly divided by $t$.' % (sf(v), U1)))

# M2 易：取向下為正，最高點的 v 和 a
Q.append(mc(1,
    r'一個球被垂直向上拋出。取\textbf{向下}為正，%s球到達最高點的一刻，它的速度 $v$ 和加速度 $a$ 是多少？' % NA,
    r'A ball is thrown vertically upwards. Taking \textbf{downward} as positive and neglecting air resistance, what are the velocity $v$ and the acceleration $a$ of the ball at the instant it reaches the highest point?',
    (r'$v=0$，$a=+9.81$ %s' % U2, r'$v=0$, $a=+9.81$ %s' % U2),
    [(r'$v=0$，$a=0$', r'$v=0$, $a=0$'), (r'$v=0$，$a=-9.81$ %s' % U2, r'$v=0$, $a=-9.81$ %s' % U2),
     (r'$v=+9.81$ %s，$a=0$' % U1, r'$v=+9.81$ %s, $a=0$' % U1)], 'B',
    r'最高點的速度為零，但重力加速度仍然向下，量值 9.81 %s。取向下為正，所以 $a=+9.81$ %s。A：誤以為最高點加速度為零；C：用了向上為正的符號；D：混淆了速度和加速度。' % (U2, U2),
    r'The velocity at the highest point is zero, but the acceleration due to gravity is still 9.81 %s downwards. With downward positive, $a=+9.81$ %s. A: wrongly takes the acceleration at the top as zero; C: uses the sign for upward positive; D: velocity and acceleration confused.' % (U2, U2)))

# M3 易：由靜止下落 1.8 s 的距離
t = 1.8
sd = 0.5 * g * t * t
Q.append(mc(1,
    r'一塊石子從靜止釋放，自由下落 1.8 s。%s石子在這段時間內下落了多少？' % NA,
    r'A stone is released from rest and falls freely for 1.8 s. %s How far does the stone fall in this time?' % NAE,
    sf(sd) + ' m', [sf(g * t) + ' m', sf(g * t * t) + ' m', sf(0.5 * g * t) + ' m'], 'A',
    r'$s=ut+\frac{1}{2}at^2=0+\frac{1}{2}(9.81)(1.8)^2=%s$ m。B：$gt$ 是速率；C：漏了 $\frac{1}{2}$；D：漏了平方。' % sf(sd),
    r'$s=ut+\frac{1}{2}at^2=0+\frac{1}{2}(9.81)(1.8)^2=%s$ m. B: $gt$ is the speed; C: the $\frac{1}{2}$ is omitted; D: $t$ is not squared.' % sf(sd)))

# M4 易：向下拋，取向上為正的 u 和 a
Q.append(mc(1,
    r'一名學生站在天台邊，把一枚硬幣以 4.0 %s 垂直\textbf{向下}拋出。取\textbf{向上}為正，%s硬幣的初速度 $u$ 和加速度 $a$ 應寫成' % (U1, NA),
    r'A student standing at the edge of a rooftop throws a coin vertically \textbf{downwards} at 4.0 %s. Taking \textbf{upward} as positive and neglecting air resistance, the initial velocity $u$ and the acceleration $a$ of the coin should be written as' % U1,
    (r'$u=-4.0$ %s，$a=-9.81$ %s' % (U1, U2), r'$u=-4.0$ %s, $a=-9.81$ %s' % (U1, U2)),
    [(r'$u=+4.0$ %s，$a=-9.81$ %s' % (U1, U2), r'$u=+4.0$ %s, $a=-9.81$ %s' % (U1, U2)),
     (r'$u=-4.0$ %s，$a=+9.81$ %s' % (U1, U2), r'$u=-4.0$ %s, $a=+9.81$ %s' % (U1, U2)),
     (r'$u=+4.0$ %s，$a=+9.81$ %s' % (U1, U2), r'$u=+4.0$ %s, $a=+9.81$ %s' % (U1, U2))], 'D',
    r'初速度和重力加速度都向下，與所取的正方向相反，所以兩者都是負數。A：只顧速率，忘記方向；B：以為向下運動便是「加速」所以 $a$ 取正；C：用了向下為正。',
    r'Both the initial velocity and the acceleration due to gravity point downwards, opposite to the chosen positive direction, so both are negative. A: only the speed is considered; B: takes $a$ as positive because the coin speeds up; C: uses downward positive.'))

# M5 易：到達最高點的時間
u = 17.0
tt = u / g
Q.append(mc(1,
    r'一個球以 17.0 %s 從地面垂直向上拋出。%s球需時多久到達最高點？' % (U1, NA),
    r'A ball is thrown vertically upwards from the ground at 17.0 %s. %s How long does the ball take to reach the highest point?' % (U1, NAE),
    sf(tt) + ' s', [sf(2 * u / g) + ' s', sf(u / 10) + ' s', sf(u * u / (2 * g)) + ' s'], 'B',
    r'最高點 $v=0$：$0=17.0+(-9.81)t$，$t=%s$ s。A：$\dfrac{2u}{g}$ 是回到拋出點的時間；C：用了 $g=10$ %s（DSE 用 9.81）；D：$\dfrac{u^2}{2g}$ 是最大高度（單位是 m）。' % (sf(tt), U2),
    r'At the top $v=0$: $0=17.0+(-9.81)t$, $t=%s$ s. A: $\dfrac{2u}{g}$ is the time to return to the point of projection; C: uses $g=10$ %s (DSE uses 9.81); D: $\dfrac{u^2}{2g}$ is the maximum height (in m).' % (sf(tt), U2)))

# M6 易：自由落體判斷題
Q.append(mc(1,
    r'一個物體從高處由靜止釋放，作自由落體運動。%s下列哪些敘述是正確的？\\(1) 物體的速率每秒增加 9.81 %s。\\(2) 物體在每一秒內下落的距離都相同。\\(3) 物體的加速度保持不變。' % (NA, U1),
    r'An object is released from rest at a height and falls freely. %s Which of the following statements are correct?\\(1) The speed of the object increases by 9.81 %s every second.\\(2) The object falls the same distance in each second.\\(3) The acceleration of the object stays constant.' % (NAE, U1),
    st('13'), [st('12'), st('23'), st('123')], 'C',
    r'(1) 對：加速度 9.81 %s 即每秒速率增加 9.81 %s。(2) 錯：速率愈來愈大，每秒下落的距離愈來愈大（1 : 3 : 5 : …）。(3) 對：加速度恆為 $g$。' % (U2, U1),
    r'(1) Correct: an acceleration of 9.81 %s means the speed increases by 9.81 %s each second. (2) Wrong: the speed keeps increasing, so the distance fallen in each second increases (1 : 3 : 5 : ...). (3) Correct: the acceleration is always $g$.' % (U2, U1)))

# M7 中：取向下為正，上升途中 v 和 a 的符號
Q.append(mc(2,
    r'一個網球被垂直向上拋出。取\textbf{向下}為正，%s網球在\textbf{上升途中}時，它的速度 $v$ 和加速度 $a$ 的符號是' % NA,
    r'A tennis ball is thrown vertically upwards. Taking \textbf{downward} as positive and neglecting air resistance, what are the signs of the velocity $v$ and the acceleration $a$ of the ball while it is \textbf{rising}?',
    (r'$v$ 為負，$a$ 為正', r'$v$ negative, $a$ positive'),
    [(r'$v$ 為正，$a$ 為負', r'$v$ positive, $a$ negative'), (r'$v$ 為負，$a$ 為負', r'$v$ negative, $a$ negative'),
     (r'$v$ 為正，$a$ 為正', r'$v$ positive, $a$ positive')], 'A',
    r'上升時速度向上，與正方向（向下）相反，$v$ 為負；重力加速度一直向下，$a$ 為正。B：用了向上為正；C：以為減速便一定 $a$ 為負，未有看所取的正方向；D：誤以為速度方向向下。',
    r'While rising the velocity is upward, opposite to the positive (downward) direction, so $v$ is negative; the acceleration due to gravity is always downward, so $a$ is positive. B: uses upward positive; C: assumes slowing down always means negative $a$ without checking the chosen direction; D: takes the velocity as downward.'))

# M8 易：最大高度
u = 9.0
h = u * u / (2 * g)
Q.append(mc(1,
    r'一個沙包以 9.0 %s 垂直向上拋出。%s沙包可上升至拋出點之上多高？' % (U1, NA),
    r'A beanbag is thrown vertically upwards at 9.0 %s. %s How high above the point of projection does it rise?' % (U1, NAE),
    sf(h) + ' m', [sf(u * u / g) + ' m', sf(u / g) + ' m', sf(u / (2 * g)) + ' m'], 'D',
    r'最高點 $v=0$：$0^2=9.0^2+2(-9.81)s$，$s=%s$ m。A：漏了 2；B、C：沒有把 $u$ 平方。' % sf(h),
    r'At the top $v=0$: $0^2=9.0^2+2(-9.81)s$, $s=%s$ m. A: the factor 2 is omitted; B, C: $u$ is not squared.' % sf(h)))

# M9 易：取向下為正，自由落體的 a–t 圖
F = lambda c: [c]
Q.append(mc(1,
    r'一個蘋果從樹上由靜止跌下。取\textbf{向下}為正，%s下列哪一幅線圖最能顯示蘋果着地前的加速度 $a$ 如何隨時間 $t$ 變化？' % NA,
    r'An apple falls from rest from a tree. Taking \textbf{downward} as positive and neglecting air resistance, which graph best shows how the acceleration $a$ of the apple varies with time $t$ before it hits the ground?',
    'A', ['B', 'C', 'D'], 'A',
    r'自由下落的加速度恆為 $g$，方向向下；取向下為正，$a=+9.81$ %s，是時間軸上方的水平線。B：是取向上為正的情況；C：把 $v$–$t$ 圖當作 $a$–$t$ 圖；D：誤以為加速度隨時間減小。' % U2,
    r'The acceleration in free fall is always $g$ downwards; with downward positive $a=+9.81$ %s, a horizontal line above the time axis. B: upward positive; C: a $v$–$t$ graph is mistaken for an $a$–$t$ graph; D: the acceleration is wrongly thought to decrease.' % U2,
    fig=g4('zh', [[[(0, 0.6), (1, 0.6)]], [[(0, -0.6), (1, -0.6)]], [[(0, 0), (1, 0.9)]], [[(0, 0.9), (1, 0.15)]]], r'$a$'),
    optfig=True))

# M10 易：向下為正，s–t 圖
Q.append(mc(1,
    r'一枚鎖匙從靜止釋放，垂直下落。取\textbf{向下}為正，以釋放點為原點，%s下列哪一幅線圖最能顯示鎖匙的位移 $s$ 如何隨時間 $t$ 變化？' % NA,
    r'A key is released from rest and falls vertically. Taking \textbf{downward} as positive and the point of release as the origin, and neglecting air resistance, which graph best shows how the displacement $s$ of the key varies with time $t$?',
    'C', ['A', 'B', 'D'], 'C',
    r'$s=\frac{1}{2}gt^2$，$s$ 為正並隨 $t^2$ 增加，曲線向上彎、斜率（速度）愈來愈大。A：勻速運動；B：斜率愈來愈小，即減速；D：位移為負，是取向上為正的情況。',
    r'$s=\frac{1}{2}gt^2$: $s$ is positive and increases with $t^2$, so the curve bends upwards with an increasing slope (velocity). A: uniform velocity; B: decreasing slope, i.e. slowing down; D: negative displacement, which is for upward positive.',
    fig=g4('zh', [[[(0, 0), (1, 0.9)]], [parab(lambda x: 0.9 * (1 - (1 - x) ** 2), 0, 1)], [parab(lambda x: 0.9 * x * x, 0, 1)], [parab(lambda x: -0.9 * x * x, 0, 1)]], r'$s$', mid=True),
    optfig=True))

# M11 易：首 2 s 與首 4 s 的距離比
Q.append(mc(1,
    r'一塊石子從懸崖頂由靜止釋放。%s石子在首 2 s 內下落的距離與在首 4 s 內下落的距離之比是多少？（石子在 4 s 內仍未到達海面。）' % NA,
    r'A stone is released from rest at the top of a cliff. %s What is the ratio of the distance fallen in the first 2 s to the distance fallen in the first 4 s? (The stone has not reached the sea within 4 s.)' % NAE,
    '1 : 4', ['1 : 2', '1 : 3', '1 : 16'], 'A',
    r'$s=\frac{1}{2}gt^2\propto t^2$，所以比為 $2^2:4^2=1:4$。B：以為 $s\propto t$；C：是「首 2 s」與「其後 2 s」之比；D：把 $t$ 取四次方。',
    r'$s=\frac{1}{2}gt^2\propto t^2$, so the ratio is $2^2:4^2=1:4$. B: assumes $s\propto t$; C: this is the ratio of the first 2 s to the next 2 s; D: $t$ raised to the fourth power.'))

# M12 易：松果下落時間求高度
t = 0.90
h = 0.5 * g * t * t
Q.append(mc(1,
    r'一粒松果從樹枝由靜止落下，0.90 s 後着地。%s樹枝離地多高？' % NA,
    r'A pine cone falls from rest from a branch and reaches the ground 0.90 s later. %s How high is the branch above the ground?' % NAE,
    sf(h) + ' m', [sf(g * t) + ' m', sf(g * t * t) + ' m', sf(0.5 * g * t) + ' m'], 'B',
    r'$s=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.90)^2=%s$ m。A：$gt$ 是着地速率；C：漏了 $\frac{1}{2}$；D：漏了平方。' % sf(h),
    r'$s=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.90)^2=%s$ m. A: $gt$ is the landing speed; C: the $\frac{1}{2}$ is omitted; D: $t$ is not squared.' % sf(h)))

# M13 中：回到拋出點的速度
Q.append(mc(2,
    r'取向上為正，一個球以 $+6.0$ %s 從手中垂直向上拋出，其後落回同一高度被接住。%s球剛要被接住時的速度是多少？' % (U1, NA),
    r'Taking upward as positive, a ball is thrown vertically upwards from a hand at $+6.0$ %s and is later caught at the same height. %s What is the velocity of the ball just before it is caught?' % (U1, NAE),
    r'$-6.0$ %s' % U1, [r'$+6.0$ %s' % U1, r'0', r'$-12$ %s' % U1], 'D',
    r'$v^2=u^2+2as$，回到同一高度 $s=0$，所以 $v^2=u^2$，$v=\pm6.0$。球向下運動，取 $v=-6.0$ %s。A：速率對但方向錯；B：混淆了最高點；C：誤以為速度變化 $-12$ 就是末速度。' % U1,
    r'$v^2=u^2+2as$ with $s=0$ at the same height, so $v^2=u^2$, $v=\pm6.0$. The ball is moving down, so $v=-6.0$ %s. A: right speed, wrong direction; B: confused with the highest point; C: the change in velocity $-12$ is taken as the final velocity.' % U1))

# M14 易：釋放後 3 s 的加速度
Q.append(mc(1,
    r'一塊石子從高塔頂由靜止釋放。%s石子釋放 3.0 s 後（仍在空中）的加速度是' % NA,
    r'A stone is released from rest at the top of a tall tower. %s The acceleration of the stone 3.0 s after release (while still in the air) is' % NAE,
    ('9.81 %s，向下' % U2, '9.81 %s downwards' % U2),
    [('%s %s，向下' % (sf(3 * g), U2), '%s %s downwards' % (sf(3 * g), U2)), ('零', 'zero'), ('9.81 %s，向上' % U2, '9.81 %s upwards' % U2)], 'A',
    r'自由下落的加速度恆為 $g=9.81$ %s，向下，與時間無關。B：%s 是 3.0 s 後的速率（%s）；C：混淆了速度和加速度；D：方向錯。' % (U2, sf(3 * g), U1),
    r'The acceleration in free fall is always $g=9.81$ %s downwards, independent of time. B: %s is the speed after 3.0 s (in %s); C: velocity and acceleration confused; D: wrong direction.' % (U2, sf(3 * g), U1)))

# M15 易：真空管內的羽毛和硬幣
Q.append(mc(1,
    r'一條已抽成真空的長玻璃管內有一根羽毛和一枚硬幣。把管倒轉，使羽毛和硬幣同時從管頂由靜止下落。下列哪些敘述是正確的？\\(1) 羽毛和硬幣同時到達管底。\\(2) 下落時，羽毛和硬幣的加速度相同。\\(3) 到達管底時，硬幣的速率比羽毛的大。',
    r'A long glass tube that has been evacuated contains a feather and a coin. The tube is inverted so that the feather and the coin start to fall from rest at the top of the tube at the same time. Which of the following statements are correct?\\(1) The feather and the coin reach the bottom at the same time.\\(2) While falling, the feather and the coin have the same acceleration.\\(3) The coin has a greater speed than the feather when they reach the bottom.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'真空中沒有空氣阻力，所有物體的加速度都是 $g$。兩者由靜止開始、下落同一距離，所以同時到達，末速率亦相同；(3) 錯。',
    r'In a vacuum there is no air resistance, so all objects fall with acceleration $g$. Both start from rest and fall the same distance, so they arrive together with the same speed; (3) is wrong.'))

# M16 中：上拋 1.6 s 後的速度
u, t = 12.0, 1.6
v = u - g * t
Q.append(mc(2,
    r'取向上為正，一個球以 12.0 %s 從地面垂直向上拋出。%s拋出 1.6 s 後，球的速度是多少？' % (U1, NA),
    r'Taking upward as positive, a ball is thrown vertically upwards from the ground at 12.0 %s. %s What is the velocity of the ball 1.6 s after it is thrown?' % (U1, NAE),
    V(v), [V(-v), V(u + g * t), V(-(u + g * t))], 'B',
    r'$v=u+at=12.0+(-9.81)(1.6)=%s$ %s，負號表示球已越過最高點正在下降。A：把 $a$ 取正後再改號或只寫速率；C、D：把 $a$ 取作 $+9.81$。' % (sg(v), U1),
    r'$v=u+at=12.0+(-9.81)(1.6)=%s$ %s; the negative sign shows the ball has passed the top and is falling. A: sign dropped; C, D: $a$ taken as $+9.81$.' % (sg(v), U1)))

# M17 中：上拋 2.5 s 後的位移
u, t = 15.0, 2.5
sd = u * t - 0.5 * g * t * t
Q.append(mc(2,
    r'取向上為正，一個球以 15.0 %s 垂直向上拋出。%s拋出 2.5 s 後，球相對拋出點的位移是多少？' % (U1, NA),
    r'Taking upward as positive, a ball is thrown vertically upwards at 15.0 %s. %s What is the displacement of the ball from the point of projection 2.5 s after it is thrown?' % (U1, NAE),
    r'$%s$ m' % sg(sd), [r'$%s$ m' % sg(u * t + 0.5 * g * t * t), r'$%s$ m' % sg(-sd), r'$+%s$ m' % sf(u * u / (2 * g))], 'C',
    r'$s=ut+\frac{1}{2}at^2=(15.0)(2.5)+\frac{1}{2}(-9.81)(2.5)^2=%s$ m。A：$a$ 取了 $+9.81$；B：符號錯；D：是最大高度，球在 %s s 已越過最高點。' % (sg(sd), sf(u / g)),
    r'$s=ut+\frac{1}{2}at^2=(15.0)(2.5)+\frac{1}{2}(-9.81)(2.5)^2=%s$ m. A: $a$ taken as $+9.81$; B: wrong sign; D: this is the maximum height, reached at %s s.' % (sg(sd), sf(u / g))))

# M18 中：向下拋至地面的速率
u, h = 3.0, 22.0
v = math.sqrt(u * u + 2 * g * h)
Q.append(mc(2,
    r'一名工人在離地 22.0 m 的棚架上，把一個小工具袋以 3.0 %s 垂直向下拋給地面的同事，但同事沒有接住。%s工具袋到達地面時的速率是多少？' % (U1, NA),
    r'A worker on a scaffold 22.0 m above the ground throws a small tool bag vertically downwards at 3.0 %s to a colleague on the ground, who fails to catch it. %s What is the speed of the bag when it reaches the ground?' % (U1, NAE),
    sf(v) + ' ' + U1, [sf(math.sqrt(2 * g * h)) + ' ' + U1, sf(u + math.sqrt(2 * g * h)) + ' ' + U1, sf(math.sqrt(2 * g * h - u * u)) + ' ' + U1], 'A',
    r'取向下為正：$v^2=u^2+2as=3.0^2+2(9.81)(22.0)$，$v=%s$ %s。B：漏了初速度；C：把兩個速率直接相加；D：$u^2$ 的符號錯。' % (sf(v), U1),
    r'Downward positive: $v^2=u^2+2as=3.0^2+2(9.81)(22.0)$, $v=%s$ %s. B: initial velocity omitted; C: two speeds added directly; D: wrong sign for $u^2$.' % (sf(v), U1)))

# M19 中：第 3 秒內的距離
d3 = 0.5 * g * 9 - 0.5 * g * 4
Q.append(mc(2,
    r'一個鋼球從高處由靜止釋放。%s鋼球在\textbf{第 3 秒內}（即 $t=2$ s 至 $t=3$ s）下落了多少？（鋼球仍未着地。）' % NA,
    r'A steel ball is released from rest at a height. %s How far does the ball fall \textbf{during the 3rd second} (i.e. from $t=2$ s to $t=3$ s)? (The ball has not yet reached the ground.)' % NAE,
    sf(d3) + ' m', [sf(0.5 * g * 9) + ' m', sf(g * 3) + ' m', sf(0.5 * g * 4) + ' m'], 'D',
    r'$s_3-s_2=\frac{1}{2}(9.81)(3^2-2^2)=%s$ m。A：是首 3 s 的距離；B：是 $t=3$ s 的速率數值；C：是首 2 s 的距離。' % sf(d3),
    r'$s_3-s_2=\frac{1}{2}(9.81)(3^2-2^2)=%s$ m. A: distance in the first 3 s; B: the value of the speed at $t=3$ s; C: distance in the first 2 s.' % sf(d3)))

# M20 中：空中 3.0 s，最大高度
T0 = 3.0
h = 0.5 * g * (T0 / 2) ** 2
Q.append(mc(2,
    r'一個羽毛球以垂直向上的速度擊出，3.0 s 後在相同高度被接住。假設羽毛球所受空氣阻力可略去不計，它上升的最大高度是多少？',
    r'A ball is hit vertically upwards and caught at the same height 3.0 s later. Assuming air resistance is negligible, what is the maximum height it rises?',
    sf(h) + ' m', [sf(0.5 * g * T0 ** 2) + ' m', sf(g * (T0 / 2) ** 2) + ' m', sf(g * T0 / 2) + ' m'], 'B',
    r'上升和下降時間相等，各 1.5 s。由最高點下落 1.5 s：$h=\frac{1}{2}(9.81)(1.5)^2=%s$ m。A：用了全程 3.0 s；C：漏了 $\frac{1}{2}$；D：是拋出速率的數值。' % sf(h),
    r'The upward and downward times are equal, 1.5 s each. Falling from the top for 1.5 s: $h=\frac{1}{2}(9.81)(1.5)^2=%s$ m. A: the whole 3.0 s used; C: the $\frac{1}{2}$ omitted; D: this is the value of the launch speed.' % sf(h)))
Q[-1]['zh'] = r'一個沙包被垂直向上拋出，3.0 s 後在拋出時的同一高度被接住。%s沙包上升的最大高度是多少？' % NA
Q[-1]['en'] = r'A sandbag is thrown vertically upwards and is caught at the same height 3.0 s later. %s What is the maximum height reached by the sandbag above the point of projection?' % NAE

# M21 中：由 v–t 圖面積求最大高度
u = 2 * g
Q.append(mc(2,
    r'下圖是一個垂直向上拋出的球的速度–時間線圖，取向上為正。%s球上升的最大高度是多少？' % NA,
    r'The figure shows the velocity–time graph of a ball thrown vertically upwards, with upward taken as positive. %s What is the maximum height reached by the ball above the point of projection?' % NAE,
    sf(0.5 * u * 2) + ' m', [sf(u * 2) + ' m', sf(g) + ' m', '0'], 'C',
    r'最高點在 $v=0$，即 $t=2.0$ s。最大高度 = 0 至 2.0 s 的面積 $=\frac{1}{2}(19.6)(2.0)=%s$ m。A：面積漏了 $\frac{1}{2}$；B：是斜率的量值；D：是 0 至 4.0 s 的總位移。' % sf(0.5 * u * 2),
    r'The top is where $v=0$, at $t=2.0$ s. Maximum height = area from 0 to 2.0 s $=\frac{1}{2}(19.6)(2.0)=%s$ m. A: the $\frac{1}{2}$ omitted; B: the magnitude of the slope; D: the total displacement from 0 to 4.0 s.' % sf(0.5 * u * 2),
    fig=graph('zh', [[(0, 19.6), (4, -19.6)]], 4.4, -19.6, 19.6, 1.2, 0.09, xt=[(2, ('2.0', 'above right')), (4, ('4.0', 'above'))], yt=[(19.6, '19.6'), (-19.6, '$-19.6$')], guides=[(4, -19.6)])))

# M22 中：由 v–t 圖求走過的距離
u = 1.5 * g
up = 0.5 * u * 1.5
dn = 0.5 * g * 1.0 ** 2
Q.append(mc(2,
    r'下圖是一塊從地面垂直向上拋出的小石子的速度–時間線圖，取向上為正。%s由 $t=0$ 至 $t=2.5$ s，石子\textbf{走過的距離}是多少？' % NA,
    r'The figure shows the velocity–time graph of a pebble thrown vertically upwards from the ground, with upward taken as positive. %s What is the \textbf{distance travelled} by the pebble from $t=0$ to $t=2.5$ s?' % NAE,
    sf(up + dn) + ' m', [sf(up - dn) + ' m', sf(up) + ' m', sf(0.5 * u * 2.5) + ' m'], 'D',
    r'上升：$\frac{1}{2}(14.7)(1.5)=%s$ m；下降（1.5 s 至 2.5 s）：$\frac{1}{2}(9.81)(1.0)=%s$ m。距離 $=%s$ m。A：是位移（兩面積相減）；B：只計上升部分；C：把整段當成一個三角形。' % (sf(up), sf(dn), sf(up + dn)),
    r'Rising: $\frac{1}{2}(14.7)(1.5)=%s$ m; falling (1.5 s to 2.5 s): $\frac{1}{2}(9.81)(1.0)=%s$ m. Distance $=%s$ m. A: this is the displacement (areas subtracted); B: only the rising part; C: the whole graph treated as one triangle.' % (sf(up), sf(dn), sf(up + dn)),
    fig=graph('zh', [[(0, 14.7), (2.5, -9.81)]], 3.0, -9.81, 14.7, 1.7, 0.12, xt=[(1.5, ('1.5', 'below left')), (2.5, ('2.5', 'above'))], yt=[(14.7, '14.7'), (-9.81, '$-9.81$')], guides=[(2.5, -9.81)])))

# M23 中：取向下為正，u、a、s
Q.append(mc(2,
    r'一名學生在離地 6.0 m 的露台把一個球以 8.0 %s 垂直向上拋出，球最後落在地面。取\textbf{向下}為正，%s由拋出至落地，球的 $u$、$a$ 和 $s$ 應寫成' % (U1, NA),
    r'A student on a balcony 6.0 m above the ground throws a ball vertically upwards at 8.0 %s, and the ball finally lands on the ground. Taking \textbf{downward} as positive and neglecting air resistance, $u$, $a$ and $s$ of the ball from projection to landing should be written as' % U1,
    (r'$u=-8.0$ %s，$a=+9.81$ %s，$s=+6.0$ m' % (U1, U2), r'$u=-8.0$ %s, $a=+9.81$ %s, $s=+6.0$ m' % (U1, U2)),
    [(r'$u=+8.0$ %s，$a=-9.81$ %s，$s=-6.0$ m' % (U1, U2), r'$u=+8.0$ %s, $a=-9.81$ %s, $s=-6.0$ m' % (U1, U2)),
     (r'$u=-8.0$ %s，$a=-9.81$ %s，$s=+6.0$ m' % (U1, U2), r'$u=-8.0$ %s, $a=-9.81$ %s, $s=+6.0$ m' % (U1, U2)),
     (r'$u=-8.0$ %s，$a=+9.81$ %s，$s=-6.0$ m' % (U1, U2), r'$u=-8.0$ %s, $a=+9.81$ %s, $s=-6.0$ m' % (U1, U2))], 'B',
    r'向下為正：初速度向上 $u=-8.0$；$g$ 向下 $a=+9.81$；落地點在拋出點下方 6.0 m，$s=+6.0$ m（位移只看起點和終點）。A：是向上為正的寫法；C：$a$ 的符號錯；D：$s$ 的符號錯。',
    r'Downward positive: the initial velocity is upward, $u=-8.0$; $g$ is downward, $a=+9.81$; the landing point is 6.0 m below the point of projection, $s=+6.0$ m (displacement depends only on the start and end points). A: upward-positive values; C: wrong sign for $a$; D: wrong sign for $s$.'))

# M24 中：彈跳球 v–t 圖，最高點
Q.append(mc(2,
    r'一個球在 $t=0$ 從地面上方由靜止釋放，撞地後反彈。下圖是球的速度–時間線圖，取向上為正，忽略空氣阻力及球與地面接觸的時間。圖中哪一點表示球反彈後到達最高點的一刻？',
    r'A ball is released from rest above the ground at $t=0$ and rebounds after hitting the ground. The figure shows its velocity–time graph, with upward taken as positive. Air resistance and the time of contact with the ground are negligible. Which point on the graph represents the instant when the ball reaches the highest point after rebounding?',
    'R', ['P', 'Q', 'S'], 'C',
    r'取向上為正，下落時 $v$ 為負；P 是剛撞地前（速率最大，向下），Q 是剛反彈後（向上）。之後 $v$ 減至零的一點 R 是最高點。S 是球再次下落時。',
    r'With upward positive, $v$ is negative while falling; P is just before impact (maximum downward speed) and Q is just after rebound (upward). The point where $v$ next becomes zero, R, is the highest point. S is when the ball is falling again.',
    fig=graph('zh', [[(0, 0), (0.6, -5.886)], [(0.6, -5.886), (0.6, 4.415)], [(0.6, 4.415), (1.05, 0), (1.35, -2.943)]], 1.6, -5.886, 4.415, 4.0, 0.36,
              ylab=r'$v$', xlab=r'$t$', pts=[(0.6, -5.886, 'P', 'right'), (0.6, 4.415, 'Q', 'right'), (1.05, 0, 'R', 'above right'), (1.35, -2.943, 'S', 'right')])))

# M25 中：反彈速率比，反彈高度
h0, k = 1.80, 0.70
h1 = k * k * h0
Q.append(mc(2,
    r'一個球從地面上方 1.80 m 處由靜止釋放。球撞地後以撞地時速率的 0.70 倍垂直反彈。忽略空氣阻力及接觸時間。球反彈的最大高度是多少？',
    r'A ball is released from rest 1.80 m above the ground. After hitting the ground it rebounds vertically with 0.70 times its impact speed. Neglect air resistance and the contact time. What is the maximum height of the rebound?',
    sf(h1) + ' m', [sf(k * h0) + ' m', sf(h0 / k) + ' m', sf(0.5 * k * h0) + ' m'], 'A',
    r'$v^2=2gh$，$h\propto v^2$，所以 $h_1=(0.70)^2(1.80)=%s$ m。B：以為 $h\propto v$；C：誤把 1.80 除以 0.70；D：把 $h\propto v$ 再除以 2。' % sf(h1),
    r'$v^2=2gh$, so $h\propto v^2$ and $h_1=(0.70)^2(1.80)=%s$ m. B: assumes $h\propto v$; C: 1.80 divided by 0.70; D: $h\propto v$ halved again.' % sf(h1)))

# M26 中：上拋並回到原處 判斷題
Q.append(mc(2,
    r'取向上為正，一個球以速度 $+u$ 垂直向上拋出，其後在同一高度被接住。%s由拋出至接住的過程，下列哪些敘述是正確的？\\(1) 球的平均速度為零。\\(2) 球的速度改變為 $-2u$。\\(3) 球的平均加速度為 $-9.81$ %s。' % (NA, U2),
    r'Taking upward as positive, a ball is thrown vertically upwards with velocity $+u$ and is caught at the same height. %s For the motion from projection to catching, which of the following statements are correct?\\(1) The average velocity of the ball is zero.\\(2) The change in velocity of the ball is $-2u$.\\(3) The average acceleration of the ball is $-9.81$ %s.' % (NAE, U2),
    st('123'), [st('1'), st('12'), st('23')], 'D',
    r'(1) 對：總位移為零，平均速度 $=\dfrac{s}{t}=0$。(2) 對：末速度 $-u$，$\Delta v=-u-(+u)=-2u$。(3) 對：加速度一直是 $-9.81$ %s，平均值亦是。' % U2,
    r'(1) Correct: total displacement is zero, so average velocity $=\dfrac{s}{t}=0$. (2) Correct: final velocity $-u$, $\Delta v=-u-(+u)=-2u$. (3) Correct: the acceleration is always $-9.81$ %s, so its average is the same.' % U2))

# M27 中：0.65 s 到最高點，求最大高度
t = 0.65
h = 0.5 * g * t * t
Q.append(mc(2,
    r'一名籃球員垂直向上躍起，0.65 s 後到達最高點。把球員當作一個質點，%s球員的重心上升了多少？' % NA,
    r'A basketball player jumps vertically upwards and reaches the highest point 0.65 s later. Treat the player as a particle and neglect air resistance. By how much does the player\'s centre of gravity rise?',
    sf(h) + ' m', [sf(g * t * t) + ' m', sf(g * t) + ' m', sf(0.5 * g * t) + ' m'], 'B',
    r'倒過來看，由最高點下落 0.65 s：$h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.65)^2=%s$ m。A：漏了 $\frac{1}{2}$；C：$gt$ 是起跳速率；D：漏了平方。' % sf(h),
    r'Reversing the motion, falling from the top for 0.65 s: $h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.65)^2=%s$ m. A: the $\frac{1}{2}$ omitted; C: $gt$ is the take-off speed; D: $t$ not squared.' % sf(h)))
Q[-1]['zh'] = r'一名學生垂直向上躍起，0.65 s 後到達最高點。把學生當作一個質點，%s學生的重心上升了多少？' % NA
Q[-1]['en'] = r"A student jumps vertically upwards and reaches the highest point 0.65 s later. Treat the student as a particle and neglect air resistance. By how much does the student’s centre of gravity rise?"

# M28 中：跳蚤 1.4 m/s 起跳高度（cm）
u = 1.4
h = u * u / (2 * g) * 100
Q.append(mc(2,
    r'一隻跳蚤以 1.4 %s 垂直向上起跳。%s跳蚤可跳起多高？' % (U1, NA),
    r'A flea jumps vertically upwards with a take-off speed of 1.4 %s. %s How high can the flea jump?' % (U1, NAE),
    sf(h) + ' cm', [sf(2 * h) + ' cm', sf(u / g * 100) + ' cm', sf(h / 10) + ' cm'], 'A',
    r'$h=\dfrac{u^2}{2g}=\dfrac{1.4^2}{2(9.81)}=%s$ m $=%s$ cm。B：漏了 2；C：$u$ 沒有平方；D：m 換算 cm 錯誤。' % (sf(h / 100), sf(h)),
    r'$h=\dfrac{u^2}{2g}=\dfrac{1.4^2}{2(9.81)}=%s$ m $=%s$ cm. B: factor 2 omitted; C: $u$ not squared; D: wrong conversion from m to cm.' % (sf(h / 100), sf(h))))

# M29 中：初速加倍，高度
Q.append(mc(2,
    r'一個球以速率 $u$ 垂直向上拋出時，上升的最大高度為 $H$。若改以速率 $2u$ 垂直向上拋出，%s最大高度是多少？' % NA,
    r'When a ball is thrown vertically upwards at speed $u$, it rises to a maximum height $H$. If it is thrown vertically upwards at speed $2u$ instead, what is the maximum height? %s' % NAE,
    r'$4H$', [r'$2H$', r'$\sqrt{2}H$', r'$8H$'], 'D',
    r'$H=\dfrac{u^2}{2g}\propto u^2$，速率加倍，高度變為 $2^2=4$ 倍。A：以為 $H\propto u$；B：以為 $H\propto\sqrt{u}$；C：用了立方。',
    r'$H=\dfrac{u^2}{2g}\propto u^2$, so doubling the speed gives $2^2=4$ times the height. A: assumes $H\propto u$; B: assumes $H\propto\sqrt{u}$; C: cube used.'))

# M30 中：初速 1.5 倍判斷題
Q.append(mc(2,
    r'把一個球垂直向上拋出的速率增至原來的 1.5 倍。%s下列哪些敘述是正確的？\\(1) 最大高度變為原來的 2.25 倍。\\(2) 上升至最高點所需的時間變為原來的 1.5 倍。\\(3) 球在最高點時的加速度變為原來的 1.5 倍。' % NA,
    r'The speed at which a ball is thrown vertically upwards is increased to 1.5 times the original. %s Which of the following statements are correct?\\(1) The maximum height becomes 2.25 times the original.\\(2) The time taken to reach the highest point becomes 1.5 times the original.\\(3) The acceleration of the ball at the highest point becomes 1.5 times the original.' % NAE,
    st('12'), [st('1'), st('2'), st('123')], 'B',
    r'(1) 對：$H\propto u^2$，$1.5^2=2.25$。(2) 對：$t=\dfrac{u}{g}\propto u$。(3) 錯：加速度恆為 $g$，與拋出速率無關。',
    r'(1) Correct: $H\propto u^2$, $1.5^2=2.25$. (2) Correct: $t=\dfrac{u}{g}\propto u$. (3) Wrong: the acceleration is always $g$, independent of the launch speed.'))

# M31 中：向下拋 0.80 s 後速度（向上為正）
u, t = -5.0, 0.80
v = u - g * t
Q.append(mc(2,
    r'取向上為正，一塊石子從橋上以 5.0 %s 垂直\textbf{向下}拋出。%s拋出 0.80 s 後（未到水面），石子的速度是多少？' % (U1, NA),
    r'Taking upward as positive, a stone is thrown vertically \textbf{downwards} from a bridge at 5.0 %s. %s What is the velocity of the stone 0.80 s after it is thrown (before it reaches the water)?' % (U1, NAE),
    V(v), [V(-v), V(u + g * t), V(-g * t)], 'C',
    r'$u=-5.0$，$a=-9.81$：$v=-5.0+(-9.81)(0.80)=%s$ %s。A：符號錯；B：$a$ 取了 $+9.81$；D：漏了初速度。' % (sg(v), U1),
    r'$u=-5.0$, $a=-9.81$: $v=-5.0+(-9.81)(0.80)=%s$ %s. A: wrong sign; B: $a$ taken as $+9.81$; D: initial velocity omitted.' % (sg(v), U1)))

# M32 中：反應時間尺
t = 0.22
s1 = 0.5 * g * t * t * 100
Q.append(mc(2,
    r'用直尺量度反應時間：甲握住垂直直尺的頂端，乙的手指放在零刻度旁。甲無預警地放手，乙盡快捏住直尺。若乙的反應時間是 0.22 s，%s乙會在直尺哪一個刻度捏住直尺？' % NA,
    r'A ruler is used to measure reaction time: A holds the top of a vertical ruler and B places his fingers beside the zero mark. A releases the ruler without warning and B catches it as quickly as possible. If B\'s reaction time is 0.22 s, at which mark will B catch the ruler? %s' % NAE,
    sf(s1) + ' cm', [sf(2 * s1) + ' cm', sf(s1 / 10) + ' cm', sf(0.5 * g * t * 100) + ' cm'], 'D',
    r'直尺由靜止自由下落：$s=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.22)^2=%s$ m $=%s$ cm。A：漏了 $\frac{1}{2}$；B：單位換算錯；C：漏了平方。' % (sf(s1 / 100), sf(s1)),
    r'The ruler falls freely from rest: $s=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.22)^2=%s$ m $=%s$ cm. A: the $\frac{1}{2}$ omitted; B: wrong unit conversion; C: $t$ not squared.' % (sf(s1 / 100), sf(s1))))
Q[-1]['en'] = r"A ruler is used to measure reaction time: student X holds the top of a vertical ruler and student Y places her fingers beside the zero mark. X releases the ruler without warning and Y catches it as quickly as possible. If Y’s reaction time is 0.22 s, at which mark will Y catch the ruler? %s" % NAE
Q[-1]['zh'] = r'用直尺量度反應時間：學生甲握住一把垂直直尺的頂端，學生乙的手指放在零刻度兩旁。甲無預警地放手，乙盡快捏住直尺。若乙的反應時間是 0.22 s，%s乙會在直尺哪一個刻度捏住直尺？' % NA

# M33 中：上拋的 s–t 圖（向上為正）
Q.append(mc(2,
    r'一個球從地面垂直向上拋出，其後落回地面。取向上為正，以拋出點為原點，%s下列哪一幅線圖最能顯示球的位移 $s$ 如何隨時間 $t$ 變化？' % NA,
    r'A ball is thrown vertically upwards from the ground and later falls back to the ground. Taking upward as positive and the point of projection as the origin, and neglecting air resistance, which graph best shows how the displacement $s$ of the ball varies with time $t$?',
    'B', ['A', 'C', 'D'], 'B',
    r'$s=ut-\frac{1}{2}gt^2$ 是向下開口的拋物線：起點斜率最大（速度最大），最高點斜率為零，之後回到零。A：兩段直線表示勻速上升和勻速下降；C：位移不會是負的；D：是速率–時間的形狀。',
    r'$s=ut-\frac{1}{2}gt^2$ is a downward-opening parabola: the slope (velocity) is largest at the start, zero at the top, and $s$ returns to zero. A: straight lines mean uniform velocity; C: the displacement never becomes negative; D: this is the shape of a speed–time graph.',
    fig=g4('zh', [[[(0, 0), (0.5, 0.9), (1, 0)]], [parab(lambda x: 3.6 * x * (1 - x), 0, 1)], [parab(lambda x: -3.6 * x * (1 - x), 0, 1)], [[(0, 0.9), (0.5, 0), (1, 0.9)]]], r'$s$', mid=True),
    optfig=True))

# M34 中：速率–時間圖
Q.append(mc(2,
    r'一個球垂直向上拋出，其後在拋出時的同一高度被接住。%s下列哪一幅線圖最能顯示球的\textbf{速率}如何隨時間 $t$ 變化？' % NA,
    r'A ball is thrown vertically upwards and is later caught at the same height. %s Which graph best shows how the \textbf{speed} of the ball varies with time $t$?' % NAE,
    'D', ['A', 'B', 'C'], 'D',
    r'速率沒有方向：上升時由 $u$ 均勻減至零，下降時由零均勻增至 $u$，形成「V」形，兩段斜率量值都是 $g$。A：是速度–時間圖（向上為正）；B：速率不會是負的；C：是位移–時間圖的形狀。',
    r'Speed has no direction: it decreases uniformly from $u$ to zero while rising and increases uniformly from zero to $u$ while falling, giving a V shape with slopes of magnitude $g$. A: a velocity–time graph (upward positive); B: speed cannot be negative; C: the shape of a displacement–time graph.',
    fig=g4('zh', [[[(0, 0.8), (1, -0.8)]], [[(0, -0.8), (0.5, 0), (1, -0.8)]], [parab(lambda x: 3.2 * x * (1 - x), 0, 1)], [[(0, 0.8), (0.5, 0), (1, 0.8)]]], r'速率', mid=True),
    optfig=True))
Q[-1]['fig_en'] = g4('en', [[[(0, 0.8), (1, -0.8)]], [[(0, -0.8), (0.5, 0), (1, -0.8)]], [parab(lambda x: 3.2 * x * (1 - x), 0, 1)], [[(0, 0.8), (0.5, 0), (1, 0.8)]]], r'speed', mid=True)
Q[-1]['fig_zh'] = Q[-1].pop('fig')

# M35 中：連續相等時距的距離比
Q.append(mc(2,
    r'一個物體從靜止釋放，自由下落。%s物體在第一個、第二個和第三個 0.1 s 內下落的距離之比是多少？' % NA,
    r'An object is released from rest and falls freely. %s What is the ratio of the distances fallen in the first, second and third 0.1 s intervals?' % NAE,
    '1 : 3 : 5', ['1 : 2 : 3', '1 : 4 : 9', '1 : 1 : 1'], 'A',
    r'累積距離 $\propto t^2$：1 : 4 : 9。每段距離是相鄰兩者之差：$1:(4-1):(9-4)=1:3:5$。B：以為距離 $\propto t$；C：是累積距離之比；D：以為勻速。',
    r'Total distance $\propto t^2$: 1 : 4 : 9. The distance in each interval is the difference: $1:(4-1):(9-4)=1:3:5$. B: assumes distance $\propto t$; C: ratio of total distances; D: assumes uniform velocity.'))

# M36 中：模型火箭熄火後再上升
h0, v0 = 30.0, 18.0
dh = v0 * v0 / (2 * g)
Q.append(mc(2,
    r'一枚模型火箭由地面垂直向上發射。火箭的引擎在火箭離地 30.0 m 時停止，此刻火箭以 18.0 %s 向上運動。%s火箭可到達的最大離地高度是多少？' % (U1, NA),
    r'A model rocket is launched vertically upwards from the ground. Its engine stops when the rocket is 30.0 m above the ground, at which instant it is moving upwards at 18.0 %s. %s What is the maximum height above the ground reached by the rocket?' % (U1, NAE),
    sf(h0 + dh) + ' m', [sf(dh) + ' m', sf(h0 + 2 * dh) + ' m', sf(h0 + v0) + ' m'], 'C',
    r'熄火後只受重力，以 $-9.81$ %s 減速：$0=18.0^2+2(-9.81)s$，$s=%s$ m；最大高度 $=30.0+%s=%s$ m。A：漏了熄火前的 30.0 m；B：漏了 2；D：把速率當作距離相加。' % (U2, sf(dh), sf(dh), sf(h0 + dh)),
    r'After the engine stops, the rocket decelerates at 9.81 %s: $0=18.0^2+2(-9.81)s$, $s=%s$ m; maximum height $=30.0+%s=%s$ m. A: the first 30.0 m omitted; B: factor 2 omitted; D: speed added as if it were a distance.' % (U2, sf(dh), sf(dh), sf(h0 + dh))))

# M37 中：跳水
h = 5.0
v = math.sqrt(2 * g * h)
Q.append(mc(1,
    r'一名跳水員從離水面 5.0 m 的跳台由靜止跌下（不是跳起）。%s跳水員到達水面時的速率是多少？' % NA,
    r'A diver drops from rest (without jumping) from a platform 5.0 m above the water. %s What is the speed of the diver on reaching the water?' % NAE,
    sf(v) + ' ' + U1, [sf(g * h) + ' ' + U1, sf(math.sqrt(g * h)) + ' ' + U1, sf(2 * g * h) + ' ' + U1], 'B',
    r'$v^2=u^2+2as=0+2(9.81)(5.0)$，$v=%s$ %s。A：$gh$ 沒有開方及漏了 2；C：漏了 2；D：沒有開方。' % (sf(v), U1),
    r'$v^2=u^2+2as=0+2(9.81)(5.0)$, $v=%s$ %s. A: no square root and factor 2 omitted; C: factor 2 omitted; D: no square root.' % (sf(v), U1)))

# M38 中：在 3.0 m 高的速度（兩個答案）
u, hh = 10.0, 3.0
vv = math.sqrt(u * u - 2 * g * hh)
Q.append(mc(2,
    r'取向上為正，一個球以 10.0 %s 垂直向上拋出。%s當球在拋出點之上 3.0 m 時，球的速度是多少？' % (U1, NA),
    r'Taking upward as positive, a ball is thrown vertically upwards at 10.0 %s. %s What is the velocity of the ball when it is 3.0 m above the point of projection?' % (U1, NAE),
    (r'$+%s$ %s 或 $-%s$ %s' % (sf(vv), U1, sf(vv), U1), r'$+%s$ %s or $-%s$ %s' % (sf(vv), U1, sf(vv), U1)),
    [r'$+%s$ %s' % (sf(vv), U1), r'$-%s$ %s' % (sf(vv), U1), r'$+%s$ %s' % (sf(math.sqrt(u * u + 2 * g * hh)), U1)], 'A',
    r'$v^2=10.0^2+2(-9.81)(3.0)$，$v=\pm%s$ %s。球上升時和下降時各經過該點一次，速度分別為正和負，兩個答案都合理。B、C：只寫了其中一個答案；D：$a$ 取了 $+9.81$。' % (sf(vv), U1),
    r'$v^2=10.0^2+2(-9.81)(3.0)$, $v=\pm%s$ %s. The ball passes that point once going up and once coming down, so both signs are valid. B, C: only one of the two answers given; D: $a$ taken as $+9.81$.' % (sf(vv), U1)))

# M39 易：彈跳球 a–t 圖（向上為正）
Q.append(mc(1,
    r'一個球從地面上方由靜止釋放，在地面上彈跳數次。取\textbf{向上}為正，忽略空氣阻力及球與地面接觸的時間。下列哪一幅線圖最能顯示球在空中時的加速度 $a$ 如何隨時間 $t$ 變化？',
    r'A ball is released from rest above the ground and bounces several times on the ground. Taking \textbf{upward} as positive, and neglecting air resistance and the contact time with the ground, which graph best shows how the acceleration $a$ of the ball varies with time $t$ while it is in the air?',
    'D', ['A', 'B', 'C'], 'D',
    r'球在空中只受重力，無論上升或下降，加速度都是 $-9.81$ %s（向下），是時間軸下方的一條水平線。A：誤以為上升時加速度向上；B：符號錯（向下為正時才是這樣）；C：是彈跳球的 $v$–$t$ 圖。' % U2,
    r'In the air the ball is acted on by gravity only, so its acceleration is always $-9.81$ %s (downward), whether rising or falling: a horizontal line below the time axis. A: acceleration wrongly taken as upward while rising; B: wrong sign (that is for downward positive); C: this is the $v$–$t$ graph of a bouncing ball.' % U2,
    fig=g4('zh', [[[(0, -0.6), (0.4, -0.6)], [(0.4, 0.6), (0.6, 0.6)], [(0.6, -0.6), (0.8, -0.6)], [(0.8, 0.6), (1, 0.6)]], [[(0, 0.6), (1, 0.6)]],
                  [[(0, 0), (0.4, -0.8), (0.4, 0.64), (0.72, 0), (0.72, 0)], [(0.72, 0), (1.0, -0.56)]], [[(0, -0.6), (1, -0.6)]]], r'$a$'),
    optfig=True))

# M40 中：月球上拋
gm, u = 1.62, 5.0
tm = 2 * u / gm
Q.append(mc(2,
    r'月球表面的重力加速度是 1.62 %s，而且沒有空氣。一名太空人在月球表面把一塊石子以 5.0 %s 垂直向上拋出。石子回到拋出點所需的時間是多少？' % (U2, U1),
    r'The acceleration due to gravity on the surface of the Moon is 1.62 %s and there is no air. An astronaut on the Moon throws a stone vertically upwards at 5.0 %s. How long does the stone take to return to the point of projection?' % (U2, U1),
    sf(tm) + ' s', [sf(u / gm) + ' s', sf(2 * u / g) + ' s', sf(u * u / (2 * gm)) + ' s'], 'B',
    r'回到拋出點 $s=0$：$0=5.0t+\frac{1}{2}(-1.62)t^2$，$t=\dfrac{2(5.0)}{1.62}=%s$ s。A：只是上升時間；C：誤用了地球的 $g$；D：$\dfrac{u^2}{2g}$ 是最大高度。' % sf(tm),
    r'Back at the point of projection $s=0$: $0=5.0t+\frac{1}{2}(-1.62)t^2$, $t=\dfrac{2(5.0)}{1.62}=%s$ s. A: only the time to rise; C: Earth\'s $g$ used; D: $\dfrac{u^2}{2g}$ is the maximum height.' % sf(tm)))
Q[-1]['why_en'] = Q[-1]['why_en'].replace("Earth\\'s", "Earth’s")

# M41 難：兩石先後釋放，距離如何變化
Q.append(mc(3,
    r'兩塊石子 X 和 Y 從同一高橋上先後由靜止釋放，X 比 Y 早 1.0 s 釋放。%s在兩塊石子都在下落期間，X 與 Y 之間的距離' % NA,
    r'Two stones X and Y are released from rest one after the other from the same high bridge, X being released 1.0 s before Y. %s While both stones are falling, the distance between X and Y' % NAE,
    ('隨時間均勻增加', 'increases uniformly with time'),
    [('保持不變', 'remains constant'), ('增加得愈來愈快', 'increases at an increasing rate'), ('先增加後減少', 'increases and then decreases')], 'C',
    r'兩者加速度相同，所以速度差恆定：X 的速度一直比 Y 大 $g\times1.0=9.81$ %s。相對速度恆定，距離隨時間均勻增加。A：以為兩者速度相同；B：以為距離隨 $t^2$ 增加；D：以為 Y 會追上 X，但兩者加速度相同，Y 一直比 X 慢。' % U1,
    r'Both have the same acceleration, so the velocity difference is constant: X is always faster than Y by $g\times1.0=9.81$ %s. With a constant relative velocity, the separation increases uniformly. A: assumes equal velocities; B: assumes the separation increases with $t^2$; D: assumes Y catches up with X, but with equal accelerations Y is always slower than X.' % U1))

# M42 難：天台上拋落地時間
u, H = 20.0, 25.0
a_, b_, c_ = 0.5 * g, -u, -H
tl = (-b_ + math.sqrt(b_ * b_ - 4 * a_ * c_)) / (2 * a_)
Q.append(mc(3,
    r'一個球從離地 25.0 m 的天台邊以 20.0 %s 垂直向上拋出，最後落在地面。%s球由拋出至落地需時多久？' % (U1, NA),
    r'A ball is thrown vertically upwards at 20.0 %s from the edge of a rooftop 25.0 m above the ground, and finally lands on the ground. %s How long does the ball take from projection to landing?' % (U1, NAE),
    sf(tl) + ' s', [sf(2 * u / g) + ' s', sf(math.sqrt(2 * H / g)) + ' s', sf((-u + math.sqrt(u * u + 2 * g * H)) / g) + ' s'], 'D',
    r'取向上為正：$-25.0=20.0t+\frac{1}{2}(-9.81)t^2$，即 $4.905t^2-20.0t-25.0=0$，取正根 $t=%s$ s。A：只是回到天台高度的時間；B：當作由靜止落下；C：誤把 $u$ 當作向下（$s=+25.0$ 但 $u$ 符號錯）。' % sf(tl),
    r'Upward positive: $-25.0=20.0t+\frac{1}{2}(-9.81)t^2$, i.e. $4.905t^2-20.0t-25.0=0$; the positive root is $t=%s$ s. A: only the time to return to roof level; B: treated as falling from rest; C: $u$ wrongly taken as downward.' % sf(tl),
    **figs(scene, H=3.0, hlab='25.0 m', struct='building', arrow='up', ulab='20.0 %s' % U1)))

# M43 難：上升中的熱氣球放下沙包
vb, H = 5.0, 40.0
tl = (vb + math.sqrt(vb * vb + 2 * g * H)) / g
Q.append(mc(3,
    r'一個熱氣球以 5.0 %s 勻速垂直上升。當氣球離地 40.0 m 時，一個沙包從吊籃鬆脫。%s沙包由鬆脫至着地需時多久？' % (U1, NA),
    r'A hot-air balloon is rising vertically at a steady 5.0 %s. When it is 40.0 m above the ground, a sandbag comes loose from the basket. %s How long does the sandbag take to reach the ground after coming loose?' % (U1, NAE),
    sf(tl) + ' s', [sf(math.sqrt(2 * H / g)) + ' s', sf((-vb + math.sqrt(vb * vb + 2 * g * H)) / g) + ' s', sf(H / vb) + ' s'], 'A',
    r'沙包鬆脫時與氣球同速，初速度向上 $+5.0$ %s。$-40.0=5.0t-4.905t^2$，$t=%s$ s。B：以為沙包由靜止開始；C：把初速度當作向下；D：以為沙包以 5.0 %s 勻速下降。' % (U1, sf(tl), U1),
    r'At release the sandbag has the same velocity as the balloon, $+5.0$ %s upwards. $-40.0=5.0t-4.905t^2$, $t=%s$ s. B: assumes it starts from rest; C: initial velocity taken as downward; D: assumes it falls at a steady 5.0 %s.' % (U1, sf(tl), U1),
    **figs(scene, H=2.6, hlab='40.0 m', struct='balloon', arrow='up', ulab='5.0 %s' % U1)))

# M44 難：兩次經過 10.0 m，求第二次時刻
t1, h = 0.80, 10.0
t2 = (2 * h / g) / t1
Q.append(mc(3,
    r'一個球從地面垂直向上拋出，在 $t=0.80$ s 時首次經過地面之上 10.0 m 的一點。%s球在甚麼時刻再次經過該點？' % NA,
    r'A ball is thrown vertically upwards from the ground and first passes a point 10.0 m above the ground at $t=0.80$ s. %s At what time does it pass that point again?' % NAE,
    sf(t2) + ' s', [sf(2 * t1) + ' s', sf(2 * (h / t1) / g - t1) + ' s', sf(2 * ((h + 0.5 * g * t1 ** 2) / t1) / g) + ' s'], 'B',
    r'$10.0=0.80u-4.905(0.80)^2$，$u=%s$ %s。$10.0=ut-4.905t^2$ 的兩根之積 $=\dfrac{10.0}{4.905}$，所以 $t_2=\dfrac{10.0}{4.905\times0.80}=%s$ s。A：誤以為 $t_2=2t_1$；C：求 $u$ 時漏了 $-\frac{1}{2}gt^2$ 一項（$u=\frac{10.0}{0.80}=12.5$ m s$^{-1}$），再由 $t_2=\frac{2u}{g}-t_1$ 計算；D：是回到地面的時間。' % (sf((h + 0.5 * g * t1 ** 2) / t1), U1, sf(t2)),
    r'$10.0=0.80u-4.905(0.80)^2$, $u=%s$ %s. The product of the roots of $10.0=ut-4.905t^2$ is $\dfrac{10.0}{4.905}$, so $t_2=\dfrac{10.0}{4.905\times0.80}=%s$ s. A: assumes $t_2=2t_1$; C: the $-\frac{1}{2}gt^2$ term is omitted when finding $u$ ($u=\frac{10.0}{0.80}=12.5$ m s$^{-1}$), then $t_2=\frac{2u}{g}-t_1$ is used; D: the time to return to the ground.' % (sf((h + 0.5 * g * t1 ** 2) / t1), U1, sf(t2))))

# M45 難：符號同錯，結果
Q.append(mc(3,
    r'一個球從離地 15.0 m 的露台以 10.0 %s 垂直向上拋出，最後落在地面。一名學生取向上為正，但寫 $a=+9.81$ %s 及 $s=+15.0$ m，再用 $v^2=u^2+2as$ 求球着地時的速率。%s他求得的速率' % (U1, U2, NA),
    r'A ball is thrown vertically upwards at 10.0 %s from a balcony 15.0 m above the ground and finally lands on the ground. A student takes upward as positive but writes $a=+9.81$ %s and $s=+15.0$ m, then uses $v^2=u^2+2as$ to find the landing speed. %s The speed he obtains is' % (U1, U2, NAE),
    ('正確，因為 $(+9.81)(+15.0)=(-9.81)(-15.0)$', 'correct, because $(+9.81)(+15.0)=(-9.81)(-15.0)$'),
    [('偏大，因為 $a$ 的符號錯了', 'too large, because the sign of $a$ is wrong'), ('偏小，因為 $s$ 的符號錯了', 'too small, because the sign of $s$ is wrong'),
     ('無法求得，因為 $v^2$ 是負數', 'impossible to obtain because $v^2$ is negative')], 'B',
    r'正確寫法 $a=-9.81$、$s=-15.0$，$2as=2(-9.81)(-15.0)$；學生兩個符號都寫錯，乘積不變，$v^2=10.0^2+2(9.81)(15.0)$ 一樣，所以速率碰巧正確（$v=%s$ %s）。A、C：兩個符號錯誤互相抵消，結果既不偏大也不偏小；D：$v^2=10.0^2+2(9.81)(15.0)>0$，可以求得。但若用 $s=ut+\frac{1}{2}at^2$ 求時間便會出錯，所以仍須小心寫符號。' % (sf(math.sqrt(100 + 2 * g * 15)), U1),
    r'The correct values are $a=-9.81$, $s=-15.0$, so $2as=2(-9.81)(-15.0)$; both signs are wrong and the product is unchanged, so $v^2=10.0^2+2(9.81)(15.0)$ and the speed happens to be correct ($v=%s$ %s). A, C: the two sign errors cancel, so the result is neither too large nor too small; D: $v^2=10.0^2+2(9.81)(15.0)>0$, so it can be found. Using $s=ut+\frac{1}{2}at^2$ for the time would however give a wrong answer, so signs must still be written carefully.' % (sf(math.sqrt(100 + 2 * g * 15)), U1)))
Q[-1]['en'] = Q[-1]['en'].replace('The speed he obtains is', 'The speed obtained is').replace('then uses', 'and uses')
Q[-1]['zh'] = Q[-1]['zh'].replace('他求得', '學生求得')

# M46 難：落下後半程時間
H = 45.0
tt = math.sqrt(2 * H / g)
th = math.sqrt(H / g)
Q.append(mc(3,
    r'一個物件從離地 45.0 m 處由靜止釋放。%s物件下落\textbf{後半段}（最後 22.5 m）所需的時間是多少？' % NA,
    r'An object is released from rest 45.0 m above the ground. %s How long does the object take to fall the \textbf{second half} (the last 22.5 m) of the height?' % NAE,
    sf(tt - th) + ' s', [sf(tt / 2) + ' s', sf(th) + ' s', sf(tt) + ' s'], 'C',
    r'全程 $t=\sqrt{\dfrac{2(45.0)}{9.81}}=%s$ s；前半段 $t_1=\sqrt{\dfrac{2(22.5)}{9.81}}=%s$ s；後半段 $=%s$ s。A：以為兩半時間相等；B：是前半段的時間；D：是全程時間。後半段速率較大，所以時間較短。' % (sf(tt), sf(th), sf(tt - th)),
    r'Whole fall: $t=\sqrt{\dfrac{2(45.0)}{9.81}}=%s$ s; first half: $t_1=\sqrt{\dfrac{2(22.5)}{9.81}}=%s$ s; second half $=%s$ s. A: assumes the two halves take equal time; B: the time for the first half; D: the total time. The object moves faster in the second half, so it takes less time.' % (sf(tt), sf(th), sf(tt - th))))

# M47 難：速率減半的兩個時刻
u = 14.7
ta, tb = u / (2 * g), 3 * u / (2 * g)
Q.append(mc(3,
    r'一個球以 14.7 %s 從地面垂直向上拋出。%s在球落回地面前，球的速率在哪些時刻是 7.35 %s？' % (U1, NA, U1),
    r'A ball is thrown vertically upwards from the ground at 14.7 %s. %s Before the ball returns to the ground, at which times is its speed 7.35 %s?' % (U1, NAE, U1),
    (r'只在 %s s 和 %s s' % (sf(ta), sf(tb)), r'at %s s and %s s only' % (sf(ta), sf(tb))),
    [(r'只在 %s s' % sf(ta), r'at %s s only' % sf(ta)), (r'只在 %s s 和 %s s' % (sf(ta), sf(2 * ta + u / g)), r'at %s s and %s s only' % (sf(ta), sf(2 * ta + u / g))),
     (r'只在 %s s' % sf(u / g), r'at %s s only' % sf(u / g))], 'D',
    r'取向上為正：$v=14.7-9.81t$。$v=+7.35$ 時 $t=%s$ s（上升）；$v=-7.35$ 時 $t=%s$ s（下降）。兩個時刻都在空中（落地時 $t=%s$ s）。A：漏了下降的時刻；B：第二個時刻是球落回地面的時刻（此時速率是 14.7 m s$^{-1}$）；C：是到達最高點的時刻。' % (sf(ta), sf(tb), sf(2 * u / g)),
    r'Upward positive: $v=14.7-9.81t$. $v=+7.35$ at $t=%s$ s (rising); $v=-7.35$ at $t=%s$ s (falling). Both are before landing at $t=%s$ s. A: the falling time missed; B: the second time is when the ball lands (speed 14.7 m s$^{-1}$ then); C: the time of reaching the top.' % (sf(ta), sf(tb), sf(2 * u / g))))

# M48 難：同時一落一拋，相遇時間
H, u = 20.0, 16.0
tm = H / u
Q.append(mc(3,
    r'在 $t=0$，球 A 從離地 20.0 m 的窗口由靜止釋放；同一時刻，球 B 在 A 的正下方從地面以 16.0 %s 垂直向上拋出。%s兩球在甚麼時刻相遇？' % (U1, NA),
    r'At $t=0$, ball A is released from rest from a window 20.0 m above the ground; at the same instant, ball B is thrown vertically upwards at 16.0 %s from the ground directly below A. %s At what time do the two balls meet?' % (U1, NAE),
    sf(tm) + ' s', [sf(math.sqrt(2 * H / g)) + ' s', sf(u / g) + ' s', sf(0.5 * tm) + ' s'], 'A',
    r'A：$s_A=20.0-4.905t^2$；B：$s_B=16.0t-4.905t^2$（離地高度）。相遇時 $s_A=s_B$，$4.905t^2$ 互相抵消：$20.0=16.0t$，$t=%s$ s（此時 B 離地 %s m，兩球仍在空中）。B：是 A 單獨落地的時間；C：是 B 到最高點的時間；D：以為兩球各走一半距離。' % (sf(tm), sf(u * tm - 0.5 * g * tm * tm)),
    r'A: $s_A=20.0-4.905t^2$; B: $s_B=16.0t-4.905t^2$ (heights above the ground). They meet when $s_A=s_B$; the $4.905t^2$ terms cancel: $20.0=16.0t$, $t=%s$ s (B is then %s m above the ground, so both are in the air). B: time for A alone to land; C: time for B to reach its top; D: assumes each ball covers half the distance.' % (sf(tm), sf(u * tm - 0.5 * g * tm * tm))))
assert u * tm - 0.5 * g * tm * tm > 0

# M49 難：彈跳球 v–t 圖：釋放高度與反彈高度之差
t1, vr, t2 = 0.70, 4.905, 1.20
vi = g * t1
hd = 0.5 * vi * t1 - 0.5 * vr * (t2 - t1)
assert abs(vr - g * (t2 - t1)) < 1e-9
Q.append(mc(3,
    r'一個球在 $t=0$ 從地面上方由靜止釋放，撞地後反彈。下圖是球的速度–時間線圖，取向上為正，忽略空氣阻力及接觸時間。球釋放時的高度比它反彈的最大高度高出多少？',
    r'A ball is released from rest above the ground at $t=0$ and rebounds after hitting the ground. The figure shows its velocity–time graph, with upward taken as positive. Air resistance and the contact time are negligible. By how much is the height of release greater than the maximum height of the rebound?',
    sf(hd) + ' m', [sf(0.5 * vi * t1 + 0.5 * vr * (t2 - t1)) + ' m', sf(vi * t1 - vr * (t2 - t1)) + ' m', sf(0.5 * vi * t1) + ' m'], 'C',
    r'釋放高度 = 時間軸下方三角形面積 $=\frac{1}{2}(6.87)(0.70)=%s$ m；反彈高度 = 上方三角形面積 $=\frac{1}{2}(4.91)(0.50)=%s$ m；相差 $%s$ m。A：把兩面積相加；B：面積漏了 $\frac{1}{2}$；D：只是釋放高度。' % (sf(0.5 * vi * t1), sf(0.5 * vr * (t2 - t1)), sf(hd)),
    r'Release height = area of the triangle below the axis $=\frac{1}{2}(6.87)(0.70)=%s$ m; rebound height = area above the axis $=\frac{1}{2}(4.91)(0.50)=%s$ m; difference $%s$ m. A: the areas added; B: the $\frac{1}{2}$ omitted; D: release height only.' % (sf(0.5 * vi * t1), sf(0.5 * vr * (t2 - t1)), sf(hd)),
    fig=graph('zh', [[(0, 0), (0.7, -6.867)], [(0.7, -6.867), (0.7, 4.905)], [(0.7, 4.905), (1.2, 0)]], 1.4, -6.867, 4.905, 4.2, 0.33,
              xt=[(0.7, ('0.70', 'above left')), (1.2, ('1.20', 'below'))], yt=[(4.905, '4.91'), (-6.867, '$-6.87$')], guides=[(0.7, -6.867), (0.7, 4.905)])))

# M50 難：經過拋出點 2.4 s，落海 3.6 s，求崖高
tb, ts = 2.4, 3.6
u = g * tb / 2
Hc = -(u * ts - 0.5 * g * ts * ts)
Q.append(mc(3,
    r'一塊石子從懸崖頂垂直向上拋出，拋出後 2.4 s 向下經過拋出點，拋出後 3.6 s 落入海中。%s懸崖頂（拋出點）離海面多高？' % NA,
    r'A stone is thrown vertically upwards from the top of a cliff. It passes the point of projection on its way down 2.4 s after being thrown, and falls into the sea 3.6 s after being thrown. %s How high is the point of projection above the sea?' % NAE,
    sf(Hc) + ' m', [sf(0.5 * g * 1.2 ** 2) + ' m', sf(0.5 * g * ts ** 2) + ' m', sf(u * 1.2) + ' m'], 'B',
    r'上升時間 1.2 s，$u=9.81\times1.2=%s$ %s。經過拋出點時以 %s %s 向下，再過 1.2 s：$s=%s(1.2)+\frac{1}{2}(9.81)(1.2)^2=%s$ m。A：以為石子在拋出點由靜止落下；C：以為由靜止落下 3.6 s；D：漏了 $\frac{1}{2}at^2$。' % (sf(u), U1, sf(u), U1, sf(u), sf(Hc)),
    r'Time to rise is 1.2 s, $u=9.81\times1.2=%s$ %s. Passing the point of projection at %s %s downwards, then 1.2 s more: $s=%s(1.2)+\frac{1}{2}(9.81)(1.2)^2=%s$ m. A: assumes it falls from rest at the point of projection; C: assumes a fall from rest lasting 3.6 s; D: the $\frac{1}{2}at^2$ term omitted.' % (sf(u), U1, sf(u), U1, sf(u), sf(Hc)),
    **figs(scene, H=2.8, hlab=r'?', struct='cliff', base='sea', arrow='up', ulab='')))

# =====================================================================
# SQ（30）
# =====================================================================
# SQ1 易：椰子從樹上落下
H = 8.0
t = math.sqrt(2 * H / g)
v = g * t
Q.append(sq(1,
    r'一個椰子從椰樹上離地 8.0 m 處由靜止跌下（見下圖）。%s' % NA,
    r'A coconut falls from rest from a point 8.0 m above the ground on a coconut tree (see the figure). %s' % NAE,
    [P(2, 3, r'求椰子到達地面所需的時間。', r'Find the time taken for the coconut to reach the ground.',
       r'$s=ut+\frac{1}{2}at^2$：$8.0=0+\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t),
       r'$s=ut+\frac{1}{2}at^2$: $8.0=0+\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
     P(2, 3, r'求椰子剛到達地面時的速率。', r'Find the speed of the coconut just before it reaches the ground.',
       r'$v=u+at=0+(9.81)(%s)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(t), sf(v), U1),
       r'$v=u+at=0+(9.81)(%s)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(t), sf(v), U1), '1M+1A'),
     P(1, 2, r'若椰子從 16.0 m 高處落下，它到達地面時的速率會否是上面答案的兩倍？簡單解釋。',
       r'If the coconut fell from a height of 16.0 m instead, would its landing speed be twice the answer above? Explain briefly.',
       r'不會；$v=\sqrt{2gh}\propto\sqrt{h}$，高度加倍，速率只變為 $\sqrt{2}$ 倍 \quad 1',
       r'No; $v=\sqrt{2gh}\propto\sqrt{h}$, so doubling the height increases the speed by a factor of $\sqrt{2}$ only \quad 1', '1')],
    **figs(scene, H=3.0, hlab='8.0 m', struct='tree', ballx=1.7)))

# SQ2 易：向上拋，列 u v a
u = 11.0
tt = u / g
h = u * u / (2 * g)
Q.append(sq(1,
    r'一名學生把一個球以 11.0 %s 從手中垂直向上拋出（見下圖）。取向上為正，%s' % (U1, NA),
    r'A student throws a ball vertically upwards from his hand at 11.0 %s (see the figure). Take upward as positive. %s' % (U1, NAE),
    [P(2, 2, r'寫出球由拋出至到達最高點的 $u$、$v$ 和 $a$（連符號及單位）。', r'Write down $u$, $v$ and $a$ (with signs and units) for the motion of the ball from projection to the highest point.',
       r'$u=+11.0$ %s，$v=0$ \quad 1\\$a=-9.81$ %s \quad 1' % (U1, U2), r'$u=+11.0$ %s, $v=0$ \quad 1\\$a=-9.81$ %s \quad 1' % (U1, U2), '1+1'),
     P(2, 2, r'求球到達最高點所需的時間。', r'Find the time taken for the ball to reach the highest point.',
       r'$0=11.0+(-9.81)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tt), r'$0=11.0+(-9.81)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tt), '1M+1A'),
     P(2, 2, r'求球上升的最大高度。', r'Find the maximum height reached by the ball above the point of projection.',
       r'$0^2=11.0^2+2(-9.81)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(h), r'$0^2=11.0^2+2(-9.81)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(h), '1M+1A')],
    **figs(scene, H=1.6, hlab='', struct='none', arrow='up', ulab='11.0 %s' % U1)))
Q[-1]['en'] = Q[-1]['en'].replace('his hand', 'the hand')

# SQ3 易：向下為正，上拋 1.2 s 後速度
u, t = -7.5, 1.2
v = u + g * t
Q.append(sq(1,
    r'一個球以 7.5 %s 從地面垂直向上拋出。一名學生選取\textbf{向下}為正。%s' % (U1, NA),
    r'A ball is thrown vertically upwards from the ground at 7.5 %s. A student chooses \textbf{downward} as positive. %s' % (U1, NAE),
    [P(2, 2, r'按這個正方向，寫出球的初速度 $u$ 和加速度 $a$。', r'Using this positive direction, write down the initial velocity $u$ and the acceleration $a$ of the ball.',
       r'$u=-7.5$ %s \quad 1\\$a=+9.81$ %s \quad 1' % (U1, U2), r'$u=-7.5$ %s \quad 1\\$a=+9.81$ %s \quad 1' % (U1, U2), '1+1'),
     P(3, 3, r'求拋出 1.2 s 後球的速度，並說明球此時向上還是向下運動。', r'Find the velocity of the ball 1.2 s after it is thrown, and state whether the ball is then moving up or down.',
       r'$v=u+at=-7.5+(9.81)(1.2)$ \quad 1M\\$v=%s$ %s \quad 1A\\$v$ 為正，即球向下運動 \quad 1' % (sg(v), U1),
       r'$v=u+at=-7.5+(9.81)(1.2)$ \quad 1M\\$v=%s$ %s \quad 1A\\$v$ is positive, so the ball is moving down \quad 1' % (sg(v), U1), '1M+1A+1')]))

# SQ4 易：橋上落石
t = 1.6
v = g * t
h = 0.5 * g * t * t
Q.append(sq(1,
    r'一名學生在橋上把一塊石子由靜止釋放，石子 1.6 s 後到達水面（見下圖）。%s' % NA,
    r'A student releases a stone from rest on a bridge. The stone reaches the water 1.6 s later (see the figure). %s' % NAE,
    [P(2, 2, r'求石子到達水面時的速率。', r'Find the speed of the stone when it reaches the water.',
       r'$v=0+(9.81)(1.6)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v), U1), r'$v=0+(9.81)(1.6)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v), U1), '1M+1A'),
     P(2, 2, r'求釋放點離水面的高度 $h$。', r'Find the height $h$ of the point of release above the water.',
       r'$h=\frac{1}{2}(9.81)(1.6)^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(h), r'$h=\frac{1}{2}(9.81)(1.6)^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(h), '1M+1A'),
     P(1, 2, r'求石子下落期間的平均速率。', r'Find the average speed of the stone during the fall.',
       r'平均速率 $=\dfrac{%s}{1.6}=%s$ %s \quad 1A' % (sf(h), sf(h / 1.6), U1), r'Average speed $=\dfrac{%s}{1.6}=%s$ %s \quad 1A' % (sf(h), sf(h / 1.6), U1), '1A')],
    **figs(scene, H=2.8, hlab='$h$', struct='bridge', base='water')))

# SQ5 中：相等時距的距離差 Δs = gT²（數據表）
T_ = 0.10
ts = [0, 1, 2, 3, 4, 5]
xs = [0.5 * g * (0.05 + i * T_) ** 2 * 100 for i in ts]
xs = [float(sf(x, 3)) for x in xs]
dif = [xs[i + 1] - xs[i] for i in range(5)]
Q.append(sq(2,
    r'一個小鋼球在一把垂直米尺旁自由下落，一部頻閃相機每 0.10 s 拍攝一次。下表列出鋼球在連續六個影像 A 至 F 時已下落的距離 $s$（由釋放點量起）。',
    r'A small steel ball falls freely beside a vertical metre rule and a stroboscopic camera takes a picture every 0.10 s. The table shows the distance $s$ fallen (measured from the point of release) at six successive images A to F.',
    [P(2, 3, r'計算相鄰影像之間的距離，並描述這些距離有何規律。', r'Calculate the distances between successive images and describe the pattern in these distances.',
       r'AB、BC、CD、DE、EF：%s cm \quad 1\\每段距離比前一段增加約 %s cm（定值） \quad 1' % ('、'.join(sf(d, 3) for d in dif), sf(sum(dif[i + 1] - dif[i] for i in range(4)) / 4, 3)),
       r'AB, BC, CD, DE, EF: %s cm \quad 1\\Each distance is about %s cm more than the previous one (a constant increase) \quad 1' % (', '.join(sf(d, 3) for d in dif), sf(sum(dif[i + 1] - dif[i] for i in range(4)) / 4, 3)), '1+1'),
     P(2, 3, r'對勻加速運動，相鄰相等時距的距離差 $\Delta s=aT^2$，其中 $T$ 是時距。由此估算 $g$。', r'For uniformly accelerated motion, the difference between distances in successive equal time intervals is $\Delta s=aT^2$, where $T$ is the time interval. Use this to estimate $g$.',
       r'$\Delta s=%s$ cm $=%s$ m \quad 1M\\$g=\dfrac{\Delta s}{T^2}=\dfrac{%s}{(0.10)^2}=%s$ %s（接受 9.5–9.9 %s） \quad 1A' % (sf((dif[4] - dif[0]) / 4, 3), sf((dif[4] - dif[0]) / 400, 3), sf((dif[4] - dif[0]) / 400, 3), sf((dif[4] - dif[0]) / 4, 3), U2, U2),
       r'$\Delta s=%s$ cm $=%s$ m \quad 1M\\$g=\dfrac{\Delta s}{T^2}=\dfrac{%s}{(0.10)^2}=%s$ %s (accept 9.5–9.9 %s) \quad 1A' % (sf((dif[4] - dif[0]) / 4, 3), sf((dif[4] - dif[0]) / 400, 3), sf((dif[4] - dif[0]) / 400, 3), sf((dif[4] - dif[0]) / 4, 3), U2, U2), '1M+1A'),
     P(1, 2, r'影像 A 是否鋼球的釋放位置？試加以解釋。', r'Is image A the position at which the ball was released? Explain.',
       r'不是；若 A 是釋放點，AB : BC 應為 1 : 3，但實際比值約 %s : %s（或 A 的 $s$ 不是零） \quad 1' % (sf(dif[0], 2), sf(dif[1], 2)),
       r'No; if A were the point of release, AB : BC would be 1 : 3, but the actual ratio is about %s : %s (or $s$ at A is not zero) \quad 1' % (sf(dif[0], 2), sf(dif[1], 2)), '1')],
    **tab([('影像', list('ABCDEF')), (r'$s$ / cm', ['%.3g' % x if x < 10 else sf(x, 3) for x in xs])],
          [('image', list('ABCDEF')), (r'$s$ / cm', ['%.3g' % x if x < 10 else sf(x, 3) for x in xs])], cw=1.25, hw=1.8)))
assert abs((dif[4] - dif[0]) / 4 - 9.81) < 0.1

# SQ6 易：上拋 v–t 圖素描
u = 9.81 * 1.5
Q.append(sq(1,
    r'取向上為正，一個球以 14.7 %s 垂直向上拋出，其後在同一高度被接住。%s' % (U1, NA),
    r'Taking upward as positive, a ball is thrown vertically upwards at 14.7 %s and is later caught at the same height. %s' % (U1, NAE),
    [P(2, 2, r'求球由拋出至被接住所需的時間。', r'Find the time from projection to catching.',
       r'上升時間 $=\dfrac{14.7}{9.81}=1.50$ s \quad 1M\\總時間 $=3.00$ s \quad 1A', r'Time to rise $=\dfrac{14.7}{9.81}=1.50$ s \quad 1M\\Total time $=3.00$ s \quad 1A', '1M+1A'),
     P(2, 4, r'在下面的坐標軸上，畫出球由拋出至被接住的速度–時間線圖，並標示線圖的起點、終點及與時間軸相交的時刻。',
       r'On the axes below, sketch the velocity–time graph of the ball from projection to catching. Label the starting and ending values and the time at which the graph crosses the time axis.',
       r'一條向下斜的直線，由 $(0,+14.7)$ 至 $(3.00,-14.7)$ \quad 1\\在 $t=1.50$ s 與時間軸相交 \quad 1',
       r'A straight line sloping downwards from $(0,+14.7)$ to $(3.00,-14.7)$ \quad 1\\Crosses the time axis at $t=1.50$ s \quad 1', '1+1',
       fig=graph('zh', [], 3.4, -16, 16, 1.4, 0.12, xt=[(1, ('1', 'below')), (2, ('2', 'below')), (3, ('3', 'below'))], yt=[(15, '15'), (-15, '$-15$'), (10, '10'), (-10, '$-10$'), (5, '5'), (-5, '$-5$')])),
     P(1, 2, r'線圖的斜率代表甚麼？寫出其數值。', r'What does the slope of the graph represent? State its value.',
       r'加速度，$-9.81$ %s \quad 1' % U2, r'The acceleration, $-9.81$ %s \quad 1' % U2, '1')]))

# SQ7 中：露台上拋
u, H = 6.5, 14.0
hm = H + u * u / (2 * g)
tl = (u + math.sqrt(u * u + 2 * g * H)) / g
vl = u - g * tl
Q.append(sq(2,
    r'一名學生在離地 14.0 m 的露台邊把一個網球以 6.5 %s 垂直向上拋出，網球最後落在地面（見下圖）。取向上為正，%s' % (U1, NA),
    r'A student throws a tennis ball vertically upwards at 6.5 %s from the edge of a balcony 14.0 m above the ground. The ball finally lands on the ground (see the figure). Take upward as positive. %s' % (U1, NAE),
    [P(2, 3, r'求網球所達的最大離地高度。', r'Find the maximum height of the ball above the ground.',
       r'$0=6.5^2+2(-9.81)s$，$s=%s$ m \quad 1M\\最大離地高度 $=14.0+%s=%s$ m \quad 1A' % (sf(u * u / (2 * g)), sf(u * u / (2 * g)), sf(hm)),
       r'$0=6.5^2+2(-9.81)s$, $s=%s$ m \quad 1M\\Maximum height above ground $=14.0+%s=%s$ m \quad 1A' % (sf(u * u / (2 * g)), sf(u * u / (2 * g)), sf(hm)), '1M+1A'),
     P(3, 4, r'求網球由拋出至落地所需的時間。', r'Find the time taken from projection to landing.',
       r'$s=-14.0$ m：$-14.0=6.5t+\frac{1}{2}(-9.81)t^2$ \quad 1M\\$4.905t^2-6.5t-14.0=0$ \quad 1M\\$t=%s$ s（捨去負根） \quad 1A' % sf(tl),
       r'$s=-14.0$ m: $-14.0=6.5t+\frac{1}{2}(-9.81)t^2$ \quad 1M\\$4.905t^2-6.5t-14.0=0$ \quad 1M\\$t=%s$ s (negative root rejected) \quad 1A' % sf(tl), '1M+1M+1A'),
     P(2, 3, r'求網球剛要落地時的速度（連方向）。', r'Find the velocity of the ball just before it lands (with direction).',
       r'$v=6.5+(-9.81)(%s)$ \quad 1M\\$v=%s$ %s，即 %s %s 向下 \quad 1A' % (sf(tl), sg(vl), U1, sf(-vl), U1),
       r'$v=6.5+(-9.81)(%s)$ \quad 1M\\$v=%s$ %s, i.e. %s %s downwards \quad 1A' % (sf(tl), sg(vl), U1, sf(-vl), U1), '1M+1A')],
    **figs(scene, H=3.0, hlab='14.0 m', struct='building', arrow='up', ulab='6.5 %s' % U1)))

# SQ8 中：彈跳球 v–t 圖
t1 = 0.50
v1 = g * t1
vr = 3.43
t2 = t1 + vr / g
Q.append(sq(2,
    r'一個球在 $t=0$ 從地面上方某高度由靜止釋放，撞地後垂直反彈。下圖是球由釋放至反彈到最高點的速度–時間線圖，取向上為正。忽略空氣阻力及球與地面接觸的時間。',
    r'A ball is released from rest at a certain height above the ground at $t=0$ and rebounds vertically after hitting the ground. The figure shows its velocity–time graph from release to the highest point after rebound, with upward taken as positive. Air resistance and the contact time are negligible.',
    [P(2, 3, r'求球剛撞地前的速率 $v_1$。', r'Find the speed $v_1$ of the ball just before it hits the ground.',
       r'$v_1=0+(9.81)(0.50)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v1), U1), r'$v_1=0+(9.81)(0.50)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v1), U1), '1M+1A'),
     P(2, 3, r'求球釋放時離地的高度。', r'Find the height of the ball above the ground when it is released.',
       r'高度 = 時間軸下方面積 $=\frac{1}{2}(%s)(0.50)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(v1), sf(0.5 * v1 * t1)),
       r'Height = area below the time axis $=\frac{1}{2}(%s)(0.50)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(v1), sf(0.5 * v1 * t1)), '1M+1A'),
     P(2, 3, r'求 $t_2$ 及球反彈的最大高度。', r'Find $t_2$ and the maximum height of the rebound.',
       r'$t_2=0.50+\dfrac{3.43}{9.81}=%s$ s \quad 1A\\高度 $=\frac{1}{2}(3.43)(%s)=%s$ m \quad 1A' % (sf(t2), sf(t2 - t1), sf(0.5 * vr * (t2 - t1))),
       r'$t_2=0.50+\dfrac{3.43}{9.81}=%s$ s \quad 1A\\Height $=\frac{1}{2}(3.43)(%s)=%s$ m \quad 1A' % (sf(t2), sf(t2 - t1), sf(0.5 * vr * (t2 - t1))), '1A+1A'),
     P(1, 2, r'解釋為何線圖中兩段斜線互相平行。', r'Explain why the two sloping lines in the graph are parallel.',
       r'球在空中（上升或下降）的加速度都是 $g$（向下），所以斜率相同 \quad 1',
       r'In the air (rising or falling) the acceleration is always $g$ downwards, so the slopes are the same \quad 1', '1')],
    fig=graph('zh', [[(0, 0), (0.5, -v1)], [(0.5, -v1), (0.5, vr)], [(0.5, vr), (t2, 0)]], 1.0, -v1, vr, 6.0, 0.4,
              xt=[(0.5, ('0.50', 'above left')), (t2, ('$t_2$', 'below'))], yt=[(vr, '3.43'), (-v1, r'$-v_1$')], guides=[(0.5, -v1), (0.5, vr)])))

# SQ9 難：兩石同時入水
H, dt = 20.0, 0.50
tA = math.sqrt(2 * H / g)
tB = tA - dt
u2 = (H - 0.5 * g * tB * tB) / tB
Q.append(sq(3,
    r'石子 A 從橋上離水面 20.0 m 處由靜止釋放。0.50 s 後，石子 B 在同一點被垂直向下拋出，結果兩塊石子同時到達水面（見下圖）。%s' % NA,
    r'Stone A is released from rest from a bridge 20.0 m above the water. 0.50 s later, stone B is thrown vertically downwards from the same point, and the two stones reach the water at the same time (see the figure). %s' % NAE,
    [P(2, 2, r'求石子 A 到達水面所需的時間。', r'Find the time taken for stone A to reach the water.',
       r'$20.0=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tA), r'$20.0=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tA), '1M+1A'),
     P(3, 4, r'求石子 B 被拋出時的速率。', r'Find the speed at which stone B is thrown.',
       r'B 在空中時間 $=%s-0.50=%s$ s \quad 1M\\$20.0=u(%s)+\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(tA), sf(tB), sf(tB), sf(tB), sf(u2), U1),
       r'Time of flight of B $=%s-0.50=%s$ s \quad 1M\\$20.0=u(%s)+\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(tA), sf(tB), sf(tB), sf(tB), sf(u2), U1), '1M+1M+1A'),
     P(2, 3, r'哪一塊石子到達水面時的速率較大？以計算支持你的答案。', r'Which stone has the greater speed on reaching the water? Support your answer with calculation.',
       r'$v_A=9.81\times%s=%s$ %s；$v_B=%s+9.81\times%s=%s$ %s \quad 1\\石子 B 較大 \quad 1' % (sf(tA), sf(g * tA), U1, sf(u2), sf(tB), sf(u2 + g * tB), U1),
       r'$v_A=9.81\times%s=%s$ %s; $v_B=%s+9.81\times%s=%s$ %s \quad 1\\Stone B is faster \quad 1' % (sf(tA), sf(g * tA), U1, sf(u2), sf(tB), sf(u2 + g * tB), U1), '1+1')],
    **figs(scene, H=2.8, hlab='20.0 m', struct='bridge', base='water')))

# SQ10 中：上升的熱氣球
vb, H = 4.0, 25.0
dh = vb * vb / (2 * g)
tl = (vb + math.sqrt(vb * vb + 2 * g * H)) / g
Q.append(sq(2,
    r'一個熱氣球以 4.0 %s 勻速垂直上升。當吊籃離地 25.0 m 時，一個小沙包從吊籃鬆脫（見下圖）。取向上為正，%s' % (U1, NA),
    r'A hot-air balloon is rising vertically at a steady 4.0 %s. When the basket is 25.0 m above the ground, a small sandbag comes loose from the basket (see the figure). Take upward as positive. %s' % (U1, NAE),
    [P(2, 2, r'一名學生說：「沙包鬆脫後立即向下跌。」你是否同意？解釋你的答案。', r'A student says, "The sandbag starts to fall downwards immediately after coming loose." Do you agree? Explain your answer.',
       r'不同意 \quad 1\\沙包鬆脫時與氣球速度相同，以 4.0 %s 向上運動，會先上升一段距離才下跌 \quad 1' % U1,
       r'Disagree \quad 1\\At release the sandbag has the same velocity as the balloon, 4.0 %s upwards, so it rises a little before falling \quad 1' % U1, '1+1'),
     P(2, 2, r'求沙包所達的最大離地高度。', r'Find the maximum height of the sandbag above the ground.',
       r'$0=4.0^2+2(-9.81)s$，$s=%s$ m \quad 1M\\最大高度 $=%s$ m \quad 1A' % (sf(dh), sf(H + dh)),
       r'$0=4.0^2+2(-9.81)s$, $s=%s$ m \quad 1M\\Maximum height $=%s$ m \quad 1A' % (sf(dh), sf(H + dh)), '1M+1A'),
     P(3, 4, r'求沙包由鬆脫至着地所需的時間。', r'Find the time taken by the sandbag from coming loose to reaching the ground.',
       r'$-25.0=4.0t+\frac{1}{2}(-9.81)t^2$ \quad 1M\\$4.905t^2-4.0t-25.0=0$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tl),
       r'$-25.0=4.0t+\frac{1}{2}(-9.81)t^2$ \quad 1M\\$4.905t^2-4.0t-25.0=0$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tl), '1M+1M+1A')],
    **figs(scene, H=2.6, hlab='25.0 m', struct='balloon', arrow='up', ulab='4.0 %s' % U1)))

# SQ11 中：模型火箭（先加速後自由）
a1, t1 = 6.0, 3.0
v1 = a1 * t1
s1 = 0.5 * a1 * t1 * t1
s2 = v1 * v1 / (2 * g)
Q.append(sq(2,
    r'一枚模型火箭在 $t=0$ 由地面靜止垂直向上發射。首 3.0 s 引擎令火箭以 6.0 %s 的勻加速度上升，之後引擎停止。%s' % (U2, NA),
    r'A model rocket is launched vertically upwards from rest on the ground at $t=0$. For the first 3.0 s the engine gives it a uniform upward acceleration of 6.0 %s, after which the engine stops. %s' % (U2, NAE),
    [P(2, 3, r'求引擎停止時火箭的速率及離地高度。', r'Find the speed and the height of the rocket when the engine stops.',
       r'$v=0+(6.0)(3.0)=%s$ %s \quad 1A\\$s=\frac{1}{2}(6.0)(3.0)^2=%s$ m \quad 1A' % (sf(v1, 2), U1, sf(s1, 2)),
       r'$v=0+(6.0)(3.0)=%s$ %s \quad 1A\\$s=\frac{1}{2}(6.0)(3.0)^2=%s$ m \quad 1A' % (sf(v1, 2), U1, sf(s1, 2)), '1A+1A'),
     P(2, 2, r'引擎停止後，火箭仍向上運動。寫出此時火箭加速度的量值和方向，並解釋。', r'After the engine stops, the rocket is still moving upwards. State the magnitude and direction of its acceleration at that time, and explain.',
       r'9.81 %s，向下 \quad 1\\引擎停止後火箭只受重力作用（作自由落體運動），加速度與運動方向無關 \quad 1' % U2,
       r'9.81 %s downwards \quad 1\\After the engine stops the rocket is under gravity only (in free fall); the acceleration does not depend on the direction of motion \quad 1' % U2, '1+1'),
     P(2, 3, r'求火箭所達的最大離地高度。', r'Find the maximum height of the rocket above the ground.',
       r'$0=18^2+2(-9.81)s$，$s=%s$ m \quad 1M\\最大高度 $=27+%s=%s$ m \quad 1A' % (sf(s2), sf(s2), sf(s1 + s2)),
       r'$0=18^2+2(-9.81)s$, $s=%s$ m \quad 1M\\Maximum height $=27+%s=%s$ m \quad 1A' % (sf(s2), sf(s2), sf(s1 + s2)), '1M+1A')]))

# SQ12 中：雜耍
h = 1.2
u = math.sqrt(2 * g * h)
tair = 2 * u / g
Q.append(sq(2,
    r'一名雜耍表演者把小球垂直向上拋，每個球都上升至手之上 1.2 m，再在同一高度被接住。%s' % NA,
    r'A juggler throws balls vertically upwards. Each ball rises 1.2 m above the hand and is caught at the same height. %s' % NAE,
    [P(2, 2, r'求球離手時的速率。', r'Find the speed of a ball when it leaves the hand.',
       r'$0=u^2+2(-9.81)(1.2)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u), U1), r'$0=u^2+2(-9.81)(1.2)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u), U1), '1M+1A'),
     P(2, 2, r'求每個球在空中的時間。', r'Find the time each ball spends in the air.',
       r'上升時間 $=\dfrac{%s}{9.81}=%s$ s \quad 1M\\總時間 $=%s$ s \quad 1A' % (sf(u), sf(u / g), sf(tair)),
       r'Time to rise $=\dfrac{%s}{9.81}=%s$ s \quad 1M\\Total time $=%s$ s \quad 1A' % (sf(u), sf(u / g), sf(tair)), '1M+1A'),
     P(2, 2, r'表演者想每個球在空中的時間增加至原來的 2 倍。球需上升至手之上多高？解釋你的答案。', r'The juggler wants each ball to stay in the air for twice as long. How high above the hand must each ball rise? Explain your answer.',
       r'時間 $\propto u$，$u$ 須加倍；高度 $\propto u^2$ \quad 1\\高度 $=4\times1.2=4.8$ m \quad 1A',
       r'Time $\propto u$, so $u$ must be doubled; height $\propto u^2$ \quad 1\\Height $=4\times1.2=4.8$ m \quad 1A', '1+1A')]))

# SQ13 中：找出學生的符號錯誤
u, t = 9.0, 1.4
wrong = u * t + 0.5 * g * t * t
right = u * t - 0.5 * g * t * t
vt = u - g * t
Q.append(sq(2,
    r'一個球以 9.0 %s 垂直向上拋出。一名學生取向上為正，用以下步驟求拋出後 1.4 s 球的位移：\\$s=ut+\frac{1}{2}at^2=(9.0)(1.4)+\frac{1}{2}(9.81)(1.4)^2=%s$ m\\%s' % (U1, sf(wrong), NA),
    r'A ball is thrown vertically upwards at 9.0 %s. A student takes upward as positive and finds the displacement of the ball 1.4 s after projection as follows:\\$s=ut+\frac{1}{2}at^2=(9.0)(1.4)+\frac{1}{2}(9.81)(1.4)^2=%s$ m\\%s' % (U1, sf(wrong), NAE),
    [P(1, 2, r'指出學生的錯處。', r"Point out the student’s mistake.",
       r'取向上為正，$g$ 向下，$a$ 應為 $-9.81$ %s，而不是 $+9.81$ %s \quad 1' % (U2, U2),
       r'With upward positive, $g$ is downward, so $a$ should be $-9.81$ %s, not $+9.81$ %s \quad 1' % (U2, U2), '1'),
     P(2, 2, r'求球在 1.4 s 時的正確位移。', r'Find the correct displacement of the ball at 1.4 s.',
       r'$s=(9.0)(1.4)+\frac{1}{2}(-9.81)(1.4)^2$ \quad 1M\\$=%s$ m \quad 1A' % sg(right),
       r'$s=(9.0)(1.4)+\frac{1}{2}(-9.81)(1.4)^2$ \quad 1M\\$=%s$ m \quad 1A' % sg(right), '1M+1A'),
     P(2, 2, r'球在 1.4 s 時正在上升還是下降？以計算解釋。', r'Is the ball rising or falling at 1.4 s? Explain with calculation.',
       r'$v=9.0+(-9.81)(1.4)=%s$ %s \quad 1M\\$v$ 為負，球正在下降 \quad 1A' % (sg(vt), U1),
       r'$v=9.0+(-9.81)(1.4)=%s$ %s \quad 1M\\$v$ is negative, so the ball is falling \quad 1A' % (sg(vt), U1), '1M+1A')]))
assert right > 0 and vt < 0

# SQ14 中：數據記錄器的 v–t 數據表
ts_ = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
from decimal import Decimal as _D, ROUND_HALF_UP as _HU
vs_ = [float(_D(repr(round(5.00 - g * x, 9))).quantize(_D('0.01'), rounding=_HU)) for x in ts_]  # 四捨五入至 2 位小數
Q.append(sq(2,
    r'一個運動感應器放在地上，量度一個垂直向上拋出的球的速度 $v$（取向上為正）。下表列出 $t=0$（球剛離手）後的數據。%s' % NA,
    r'A motion sensor on the floor measures the velocity $v$ (upward positive) of a ball thrown vertically upwards. The table shows the data after $t=0$ (when the ball just leaves the hand). %s' % NAE,
    [P(2, 2, r'由數據求球的加速度（連符號）。', r'Use the data to find the acceleration of the ball (with sign).',
       r'$a=\dfrac{%s-5.00}{0.6}$ \quad 1M\\$=%s$ %s \quad 1A' % ('%+.2f' % vs_[-1], '%+.2f' % ((vs_[-1] - 5) / 0.6), U2),
       r'$a=\dfrac{%s-5.00}{0.6}$ \quad 1M\\$=%s$ %s \quad 1A' % ('%+.2f' % vs_[-1], '%+.2f' % ((vs_[-1] - 5) / 0.6), U2), '1M+1A'),
     P(2, 2, r'估計球到達最高點的時刻，並解釋你的方法。', r'Estimate the time at which the ball reaches the highest point and explain your method.',
       r'最高點 $v=0$；$v$ 在 0.5 s 與 0.6 s 之間由正變負 \quad 1\\$t=\dfrac{5.00}{9.81}=%s$ s \quad 1A' % sf(5 / g),
       r'At the top $v=0$; $v$ changes from positive to negative between 0.5 s and 0.6 s \quad 1\\$t=\dfrac{5.00}{9.81}=%s$ s \quad 1A' % sf(5 / g), '1+1A'),
     P(2, 3, r'求由 $t=0$ 至 $t=0.4$ s 球的位移。', r'Find the displacement of the ball from $t=0$ to $t=0.4$ s.',
       r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(5.00+%s)(0.4)$ \quad 1M\\$=%s$ m \quad 1A' % ('%.2f' % vs_[4], sf(0.5 * (5 + vs_[4]) * 0.4)),
       r'$s=\frac{1}{2}(u+v)t=\frac{1}{2}(5.00+%s)(0.4)$ \quad 1M\\$=%s$ m \quad 1A' % ('%.2f' % vs_[4], sf(0.5 * (5 + vs_[4]) * 0.4)), '1M+1A')],
    **tab([(r'$t$ / s', ['%.1f' % x for x in ts_]), (r'$v$ / m s$^{-1}$', ['$%+.2f$' % v for v in vs_])],
          [(r'$t$ / s', ['%.1f' % x for x in ts_]), (r'$v$ / m s$^{-1}$', ['$%+.2f$' % v for v in vs_])], cw=1.15, hw=1.9)))

# SQ15 中：彈床
u = 8.0
h = u * u / (2 * g)
tair = 2 * u / g
Q.append(sq(2,
    r'一名體操員以 8.0 %s 的速率從彈床垂直向上彈起，然後落回彈床原來的高度。把體操員當作一個質點，%s' % (U1, NA),
    r'A gymnast leaves a trampoline vertically upwards at 8.0 %s and later lands back at the same level. Treat the gymnast as a particle and neglect air resistance.' % U1,
    [P(2, 2, r'求體操員上升的最大高度。', r'Find the maximum height reached by the gymnast above the trampoline.',
       r'$0=8.0^2+2(-9.81)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(h), r'$0=8.0^2+2(-9.81)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(h), '1M+1A'),
     P(1, 2, r'求體操員在空中的時間。', r'Find the time the gymnast spends in the air.',
       r'$t=\dfrac{2(8.0)}{9.81}=%s$ s \quad 1A' % sf(tair), r'$t=\dfrac{2(8.0)}{9.81}=%s$ s \quad 1A' % sf(tair), '1A'),
     P(3, 4, r'取向上為正，在下面的坐標軸上畫出體操員在空中時的速度–時間線圖。標示有關數值。', r'Taking upward as positive, sketch on the axes below the velocity–time graph of the gymnast while in the air. Label the relevant values.',
       r'直線，斜率 $-9.81$ %s \quad 1\\由 $+8.0$ 開始，在 $t=%s$ s 與時間軸相交 \quad 1\\在 $t=%s$ s 時以 $-8.0$ 結束 \quad 1' % (U2, sf(u / g), sf(tair)),
       r'A straight line with slope $-9.81$ %s \quad 1\\Starts at $+8.0$ and crosses the time axis at $t=%s$ s \quad 1\\Ends at $-8.0$ at $t=%s$ s \quad 1' % (U2, sf(u / g), sf(tair)), '1+1+1',
       fig=graph('zh', [], 1.8, -9, 9, 3.2, 0.16, xt=[(0.5, ('0.5', 'below')), (1.0, ('1.0', 'below')), (1.5, ('1.5', 'below'))], yt=[(8, '8'), (4, '4'), (-4, '$-4$'), (-8, '$-8$')]))]))

# SQ16 難：先後拋出的兩個球相遇
u, dt = 12.0, 1.0
tm = (u * dt + 0.5 * g * dt * dt) / (g * dt)  # 由 s1(t)=s2(t) 得
hmt = u * tm - 0.5 * g * tm * tm
v1m = u - g * tm
v2m = u - g * (tm - dt)
Q.append(sq(3,
    r'在 $t=0$，球 X 從地面以 12.0 %s 垂直向上拋出。在 $t=1.0$ s，球 Y 在同一點以相同速率垂直向上拋出。取向上為正，%s' % (U1, NA),
    r'At $t=0$, ball X is thrown vertically upwards from the ground at 12.0 %s. At $t=1.0$ s, ball Y is thrown vertically upwards from the same point at the same speed. Take upward as positive. %s' % (U1, NAE),
    [P(2, 3, r'寫出 $t$ 時刻（$t\geq1.0$ s）X 和 Y 離地高度 $s_X$ 和 $s_Y$ 的式子。', r'Write down expressions for the heights $s_X$ and $s_Y$ of X and Y above the ground at time $t$ ($t\geq1.0$ s).',
       r'$s_X=12.0t-4.905t^2$ \quad 1\\$s_Y=12.0(t-1.0)-4.905(t-1.0)^2$ \quad 1',
       r'$s_X=12.0t-4.905t^2$ \quad 1\\$s_Y=12.0(t-1.0)-4.905(t-1.0)^2$ \quad 1', '1+1'),
     P(2, 3, r'求兩球相遇的時刻及離地高度。', r'Find the time at which the two balls meet and their height above the ground.',
       r'$s_X=s_Y$：$12.0=9.81t-4.905$，$t=%s$ s \quad 1A\\高度 $=12.0(%s)-4.905(%s)^2=%s$ m \quad 1A' % (sf(tm), sf(tm), sf(tm), sf(hmt)),
       r'$s_X=s_Y$: $12.0=9.81t-4.905$, $t=%s$ s \quad 1A\\Height $=12.0(%s)-4.905(%s)^2=%s$ m \quad 1A' % (sf(tm), sf(tm), sf(tm), sf(hmt)), '1A+1A'),
     P(2, 2, r'求相遇時兩球的速度，並說明各自的運動方向。', r'Find the velocities of the two balls when they meet and state the direction of motion of each.',
       r'$v_X=12.0-9.81(%s)=%s$ %s，向下 \quad 1\\$v_Y=12.0-9.81(%s)=%s$ %s，向上 \quad 1' % (sf(tm), sg(v1m), U1, sf(tm - dt), sg(v2m), U1),
       r'$v_X=12.0-9.81(%s)=%s$ %s, downward \quad 1\\$v_Y=12.0-9.81(%s)=%s$ %s, upward \quad 1' % (sf(tm), sg(v1m), U1, sf(tm - dt), sg(v2m), U1), '1+1')]))
assert abs(v1m + v2m) < 1e-9 and hmt > 0

# SQ17 中：彈跳 0.8 倍
h0, k = 2.0, 0.80
v0 = math.sqrt(2 * g * h0)
h1 = k * k * h0
t_f = math.sqrt(2 * h0 / g)
t_b = 2 * k * v0 / g
Q.append(sq(2,
    r'一個球從地面上方 2.0 m 處由靜止釋放。每次撞地後，球都以撞地時速率的 0.80 倍垂直反彈。忽略空氣阻力及球與地面接觸的時間。',
    r'A ball is released from rest 2.0 m above the ground. Each time it hits the ground, it rebounds vertically with 0.80 times its impact speed. Neglect air resistance and the contact time.',
    [P(2, 2, r'求球第一次撞地前的速率。', r'Find the speed of the ball just before it first hits the ground.',
       r'$v^2=2(9.81)(2.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v0), U1), r'$v^2=2(9.81)(2.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v0), U1), '1M+1A'),
     P(2, 2, r'求第一次反彈的最大高度。', r'Find the maximum height after the first rebound.',
       r'反彈速率 $=0.80\times%s=%s$ %s \quad 1M\\$h=\dfrac{%s^2}{2(9.81)}=%s$ m \quad 1A' % (sf(v0), sf(k * v0), U1, sf(k * v0), sf(h1)),
       r'Rebound speed $=0.80\times%s=%s$ %s \quad 1M\\$h=\dfrac{%s^2}{2(9.81)}=%s$ m \quad 1A' % (sf(v0), sf(k * v0), U1, sf(k * v0), sf(h1)), '1M+1A'),
     P(2, 3, r'求由釋放至球第二次撞地的時間。', r'Find the time from release to the second impact with the ground.',
       r'下落 $t_1=\sqrt{\dfrac{2(2.0)}{9.81}}=%s$ s；反彈後在空中 $t_2=\dfrac{2(%s)}{9.81}=%s$ s \quad 1M\\總時間 $=%s$ s \quad 1A' % (sf(t_f), sf(k * v0), sf(t_b), sf(t_f + t_b)),
       r'Fall: $t_1=\sqrt{\dfrac{2(2.0)}{9.81}}=%s$ s; time in the air after rebound $t_2=\dfrac{2(%s)}{9.81}=%s$ s \quad 1M\\Total $=%s$ s \quad 1A' % (sf(t_f), sf(k * v0), sf(t_b), sf(t_f + t_b)), '1M+1A')]))

# SQ18 中：懸崖向下拋
u, t = 4.0, 2.2
Hc = u * t + 0.5 * g * t * t
vs = u + g * t
Q.append(sq(2,
    r'一名學生在懸崖頂把一塊石子以 4.0 %s 垂直向下拋出，石子 2.2 s 後落入海中（見下圖）。%s' % (U1, NA),
    r'A student throws a stone vertically downwards at 4.0 %s from the top of a cliff. The stone falls into the sea 2.2 s later (see the figure). %s' % (U1, NAE),
    [P(2, 3, r'求拋出點離海面的高度 $h$。', r'Find the height $h$ of the point of projection above the sea.',
       r'取向下為正：$h=(4.0)(2.2)+\frac{1}{2}(9.81)(2.2)^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(Hc),
       r'Downward positive: $h=(4.0)(2.2)+\frac{1}{2}(9.81)(2.2)^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(Hc), '1M+1A'),
     P(2, 2, r'取\textbf{向上}為正，求石子剛入海時的速度。', r'Taking \textbf{upward} as positive, find the velocity of the stone just before it enters the sea.',
       r'$v=(-4.0)+(-9.81)(2.2)$ \quad 1M\\$=%s$ %s \quad 1A' % (sg(-vs), U1), r'$v=(-4.0)+(-9.81)(2.2)$ \quad 1M\\$=%s$ %s \quad 1A' % (sg(-vs), U1), '1M+1A'),
     P(2, 2, r'若石子改以 4.0 %s 垂直\textbf{向上}拋出，它入海時的速率會否改變？解釋你的答案。' % U1, r'If the stone were thrown vertically \textbf{upwards} at 4.0 %s instead, would its speed on entering the sea change? Explain your answer.' % U1,
       r'不會改變 \quad 1\\石子上升後回到拋出點時速率仍是 4.0 %s（向下），之後的運動與向下拋相同；或 $v^2=u^2+2as$ 中 $u^2$ 及 $s$ 都相同 \quad 1' % U1,
       r'No change \quad 1\\When the stone comes back to the point of projection it is moving down at 4.0 %s, so the rest of the motion is the same; or in $v^2=u^2+2as$ both $u^2$ and $s$ are unchanged \quad 1' % U1, '1+1')],
    **figs(scene, H=3.0, hlab='$h$', struct='cliff', base='sea', arrow='down', ulab='4.0 %s' % U1, dimx=4.6)))

# SQ19 中：塔頂上拋 v–t 圖，求塔高
u, tl = 9.81, 3.0
vl = u - g * tl
up = 0.5 * u * 1.0
dn = 0.5 * (-vl) * (tl - 1.0)
Ht = dn - up
Q.append(sq(2,
    r'一個球從塔頂邊緣垂直向上拋出，最後落在塔底的地面上。下圖是球由拋出至剛要落地的速度–時間線圖，取向上為正。%s' % NA,
    r'A ball is thrown vertically upwards from the edge of the top of a tower and finally lands on the ground at the foot of the tower. The figure shows its velocity–time graph from projection to just before landing, with upward taken as positive. %s' % NAE,
    [P(1, 1, r'球在何時到達最高點？', r'When does the ball reach the highest point?',
       r'$t=1.0$ s（$v=0$ 時） \quad 1A', r'$t=1.0$ s (when $v=0$) \quad 1A', '1A'),
     P(2, 2, r'求球在塔頂之上所達的最大高度。', r'Find the maximum height reached by the ball above the top of the tower.',
       r'面積 $=\frac{1}{2}(9.81)(1.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(up), r'Area $=\frac{1}{2}(9.81)(1.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(up), '1M+1A'),
     P(3, 3, r'求塔的高度。', r'Find the height of the tower.',
       r'時間軸下方面積 $=\frac{1}{2}(%s)(2.0)=%s$ m \quad 1M\\塔高 $=%s-%s$ \quad 1M\\$=%s$ m \quad 1A' % (sf(-vl), sf(dn), sf(dn), sf(up), sf(Ht)),
       r'Area below the time axis $=\frac{1}{2}(%s)(2.0)=%s$ m \quad 1M\\Height of tower $=%s-%s$ \quad 1M\\$=%s$ m \quad 1A' % (sf(-vl), sf(dn), sf(dn), sf(up), sf(Ht)), '1M+1M+1A')],
    fig=graph('zh', [[(0, u), (tl, vl)]], 3.3, vl, u, 1.6, 0.11, xt=[(1.0, ('1.0', 'below left')), (2.0, ('2.0', 'above')), (3.0, ('3.0', 'above'))],
              yt=[(u, '9.81'), (vl, '$%s$' % sg(vl))], guides=[(3.0, vl)])))

# SQ20 中：高度–時間數據表
u0 = 12.0
tt_ = [0, 0.4, 0.8, 1.2, 1.6, 2.0]
hh_ = [u0 * x - 0.5 * g * x * x for x in tt_]
tp = u0 / g
Q.append(sq(2,
    r'一部高速攝影機記錄一個從地面垂直向上拋出的球。下表列出球在不同時刻 $t$ 離地的高度 $h$。%s' % NA,
    r'A high-speed camera records a ball thrown vertically upwards from the ground. The table shows the height $h$ of the ball above the ground at different times $t$. %s' % NAE,
    [P(2, 2, r'利用 $t=0$ 至 $t=0.4$ s 的數據，證明球的拋出速率約為 12.0 %s。' % U1, r'Use the data from $t=0$ to $t=0.4$ s to show that the launch speed of the ball is about 12.0 %s.' % U1,
       r'$%s=u(0.4)+\frac{1}{2}(-9.81)(0.4)^2$ \quad 1M\\$u=%s\approx12.0$ %s \quad 1A' % (sf(hh_[1]), sf((float(sf(hh_[1])) + 0.5 * g * 0.16) / 0.4), U1),
       r'$%s=u(0.4)+\frac{1}{2}(-9.81)(0.4)^2$ \quad 1M\\$u=%s\approx12.0$ %s \quad 1A' % (sf(hh_[1]), sf((float(sf(hh_[1])) + 0.5 * g * 0.16) / 0.4), U1), '1M+1A'),
     P(2, 2, r'表中 $t=0.8$ s 與 $t=1.6$ s 的高度很接近。解釋原因。', r'The heights at $t=0.8$ s and $t=1.6$ s in the table are very close. Explain why.',
       r'球在 $t=%s$ s 到達最高點 \quad 1\\上升和下降的運動對稱，0.8 s 及 1.6 s 與最高點的時間差相近，所以高度相近 \quad 1' % sf(tp),
       r'The ball reaches the top at $t=%s$ s \quad 1\\The motion is symmetrical about the top; 0.8 s and 1.6 s are about the same time from the top, so the heights are similar \quad 1' % sf(tp), '1+1'),
     P(2, 2, r'預測球落回地面的時刻。', r'Predict the time at which the ball returns to the ground.',
       r'$0=12.0t-4.905t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(2 * u0 / g), r'$0=12.0t-4.905t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(2 * u0 / g), '1M+1A')],
    **tab([(r'$t$ / s', ['%.1f' % x for x in tt_]), (r'$h$ / m', [sf(x) if x else '0' for x in hh_])],
          [(r'$t$ / s', ['%.1f' % x for x in tt_]), (r'$h$ / m', [sf(x) if x else '0' for x in hh_])], cw=1.25, hw=1.7)))

# SQ21 中：月球與地球
h, gm = 2.0, 1.62
te = math.sqrt(2 * h / g)
tmn = math.sqrt(2 * h / gm)
Q.append(sq(2,
    r'一名太空人在月球上把一把鎚子從離地 2.0 m 處由靜止釋放。月球表面的重力加速度是 1.62 %s，而且沒有空氣。' % U2,
    r'An astronaut on the Moon releases a hammer from rest 2.0 m above the ground. The acceleration due to gravity on the Moon\'s surface is 1.62 %s and there is no air.' % U2,
    [P(2, 2, r'求鎚子在月球上落地所需的時間。', r'Find the time taken for the hammer to reach the ground on the Moon.',
       r'$2.0=\frac{1}{2}(1.62)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tmn), r'$2.0=\frac{1}{2}(1.62)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tmn), '1M+1A'),
     P(1, 2, r'若在地球上由同一高度釋放鎚子（忽略空氣阻力），落地時間是多少？', r'If the hammer were released from the same height on the Earth (neglecting air resistance), what would the time be?',
       r'$t=\sqrt{\dfrac{2(2.0)}{9.81}}=%s$ s \quad 1A' % sf(te), r'$t=\sqrt{\dfrac{2(2.0)}{9.81}}=%s$ s \quad 1A' % sf(te), '1A'),
     P(2, 2, r'太空人同時釋放一根羽毛和鎚子。預測哪一件先着地，並解釋。', r'The astronaut releases a feather and the hammer at the same time. Predict which reaches the ground first and explain.',
       r'同時着地 \quad 1\\月球沒有空氣，兩者都只受重力，加速度都是 1.62 %s \quad 1' % U2,
       r'They land at the same time \quad 1\\There is no air on the Moon, so both fall with the same acceleration 1.62 %s \quad 1' % U2, '1+1')]))
Q[-1]['en'] = Q[-1]['en'].replace("Moon\\'s", "Moon’s")

# SQ22 中：反應時間直尺
s1 = 0.125
tr = math.sqrt(2 * s1 / g)
s2 = 0.5 * g * 0.25 ** 2
Q.append(sq(2,
    r'學生甲握着一把垂直直尺的頂端，學生乙的拇指和食指放在直尺零刻度兩旁。甲無預警地放手，乙在直尺下落 12.5 cm 時捏住直尺。%s' % NA,
    r'Student A holds the top of a vertical ruler while student B places a thumb and finger on either side of the zero mark. A releases the ruler without warning and B catches it after it has fallen 12.5 cm. %s' % NAE,
    [P(2, 2, r'求乙的反應時間。', r"Find B’s reaction time.",
       r'$0.125=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tr), r'$0.125=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tr), '1M+1A'),
     P(1, 2, r'若另一名學生的反應時間是 0.25 s，他會在哪一個刻度捏住直尺？', r'If another student has a reaction time of 0.25 s, at which mark would the ruler be caught?',
       r'$s=\frac{1}{2}(9.81)(0.25)^2=%s$ m（%s cm） \quad 1A' % (sf(s2), sf(s2 * 100)), r'$s=\frac{1}{2}(9.81)(0.25)^2=%s$ m (%s cm) \quad 1A' % (sf(s2), sf(s2 * 100)), '1A'),
     P(2, 2, r'有人在直尺上直接刻上「反應時間」刻度。解釋為何 0.05 s、0.10 s、0.15 s…… 的刻度之間的距離並不相等。', r'Someone marks a "reaction time" scale directly on the ruler. Explain why the marks for 0.05 s, 0.10 s, 0.15 s, ... are not equally spaced.',
       r'下落距離 $s=\frac{1}{2}gt^2\propto t^2$ \quad 1\\直尺愈落愈快，相等時距內下落的距離愈來愈大，所以刻度愈往下愈疏 \quad 1',
       r'The distance fallen $s=\frac{1}{2}gt^2\propto t^2$ \quad 1\\The ruler falls faster and faster, so it covers more distance in each equal time interval; the marks get farther apart down the ruler \quad 1', '1+1')]))

# SQ23 易：果實下落數據表（填表）
Q.append(sq(1,
    r'一個果實從高樹上由靜止落下。%s取 $g=9.81$ %s。' % (NA, U2),
    r'A fruit falls from rest from a tall tree. %s Take $g=9.81$ %s.' % (NAE, U2),
    [P(2, 3, r'在下表填上果實在 $t=1.0$ s 和 $t=2.0$ s 的速率 $v$。', r'Complete the table with the speed $v$ of the fruit at $t=1.0$ s and $t=2.0$ s.',
       r'$v=gt$ \quad 1M\\9.81 %s；19.6 %s \quad 1A' % (U1, U1), r'$v=gt$ \quad 1M\\9.81 %s; 19.6 %s \quad 1A' % (U1, U1), '1M+1A'),
     P(2, 3, r'在下表填上果實在 $t=1.0$ s 和 $t=2.0$ s 已下落的距離 $s$。', r'Complete the table with the distance $s$ fallen by the fruit at $t=1.0$ s and $t=2.0$ s.',
       r'$s=\frac{1}{2}gt^2$ \quad 1M\\4.91 m；19.6 m \quad 1A', r'$s=\frac{1}{2}gt^2$ \quad 1M\\4.91 m; 19.6 m \quad 1A', '1M+1A'),
     P(1, 2, r'時間加倍時，速率和下落距離分別變為原來的多少倍？', r'When the time is doubled, by what factors do the speed and the distance fallen change?',
       r'速率變為 2 倍，距離變為 4 倍 \quad 1', r'The speed doubles and the distance becomes 4 times \quad 1', '1')],
    **tab([(r'$t$ / s', ['0', '1.0', '2.0']), (r'$v$ / m s$^{-1}$', ['0', '', '']), (r'$s$ / m', ['0', '', ''])],
          [(r'$t$ / s', ['0', '1.0', '2.0']), (r'$v$ / m s$^{-1}$', ['0', '', '']), (r'$s$ / m', ['0', '', ''])], cw=1.6, hw=2.0)))

# SQ24 易：最高點加速度概念
Q.append(sq(1,
    r'一個排球被垂直向上拋出，其後在拋出時的同一高度被接住。%s' % NA,
    r'A volleyball is thrown vertically upwards and is later caught at the same height. %s' % NAE,
    [P(1, 1, r'寫出排球在最高點時的加速度（連方向）。', r'State the acceleration (with direction) of the volleyball at the highest point.',
       r'9.81 %s，向下 \quad 1' % U2, r'9.81 %s downwards \quad 1' % U2, '1'),
     P(2, 2, r'一名學生說：「排球在最高點靜止了，所以它的加速度是零。」解釋為何這說法是錯的。', r'A student says, "The volleyball is at rest at the highest point, so its acceleration is zero." Explain why this is wrong.',
       r'排球在最高點只是速度瞬間為零 \quad 1\\重力仍然作用，速度仍在改變（由向上變為向下），所以加速度不是零 \quad 1',
       r'At the top only the velocity is momentarily zero \quad 1\\Gravity still acts and the velocity is still changing (from upward to downward), so the acceleration is not zero \quad 1', '1+1'),
     P(1, 2, r'比較排球上升所需的時間和下降所需的時間。', r'Compare the time taken by the volleyball to rise with the time taken to fall.',
       r'相等（加速度相同、距離相同） \quad 1', r'They are equal (same acceleration and same distance) \quad 1', '1')]))

# SQ25 易：向下為正、由靜止下落的符號
t = 0.50
Q.append(sq(1,
    r'一個雞蛋從桌邊由靜止跌下。一名學生取\textbf{向上}為正。%s' % NA,
    r'An egg falls from rest off the edge of a table. A student takes \textbf{upward} as positive. %s' % NAE,
    [P(1, 1, r'寫出雞蛋下落時速度和加速度的符號。', r'State the signs of the velocity and the acceleration of the egg while it falls.',
       r'兩者都是負的 \quad 1', r'Both are negative \quad 1', '1'),
     P(2, 2, r'求雞蛋下落 0.50 s 後的速度。', r'Find the velocity of the egg 0.50 s after it starts to fall.',
       r'$v=0+(-9.81)(0.50)$ \quad 1M\\$=%s$ %s \quad 1A' % (sg(-g * t), U1), r'$v=0+(-9.81)(0.50)$ \quad 1M\\$=%s$ %s \quad 1A' % (sg(-g * t), U1), '1M+1A'),
     P(1, 2, r'求雞蛋下落 0.50 s 後的位移。', r'Find the displacement of the egg 0.50 s after it starts to fall.',
       r'$s=\frac{1}{2}(-9.81)(0.50)^2=%s$ m \quad 1A' % sg(-0.5 * g * t * t), r'$s=\frac{1}{2}(-9.81)(0.50)^2=%s$ m \quad 1A' % sg(-0.5 * g * t * t), '1A')]))

# SQ26 易：鎖匙由靜止落下，高度加倍
h = 3.5
v = math.sqrt(2 * g * h)
Q.append(sq(1,
    r'一條鎖匙從離地 3.5 m 的窗台由靜止跌下。%s' % NA,
    r'A key falls from rest from a window ledge 3.5 m above the ground. %s' % NAE,
    [P(2, 2, r'求鎖匙到達地面時的速率。', r'Find the speed of the key when it reaches the ground.',
       r'$v^2=0+2(9.81)(3.5)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), U1), r'$v^2=0+2(9.81)(3.5)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), U1), '1M+1A'),
     P(2, 2, r'求鎖匙下落所需的時間。', r'Find the time taken by the key to fall.',
       r'$t=\dfrac{v-u}{a}=\dfrac{%s}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(v), sf(v / g)), r'$t=\dfrac{v-u}{a}=\dfrac{%s}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(v), sf(v / g)), '1M+1A'),
     P(1, 1, r'若鎖匙改從原來高度四倍的地方跌下，落地速率會變為原來的多少倍？', r'If the key fell from a height four times as great, by what factor would the landing speed change?',
       r'$v\propto\sqrt{h}$，變為 2 倍 \quad 1', r'$v\propto\sqrt{h}$, so it doubles \quad 1', '1')]))

# SQ27 難：經過 P 點的速度，求 u 及時間差
hp, vp = 5.0, 4.0
u = math.sqrt(vp * vp + 2 * g * hp)
hm = u * u / (2 * g)
dtp = 2 * vp / g
Q.append(sq(3,
    r'一個球從地面垂直向上拋出。球上升途中以 4.0 %s 經過地面之上 5.0 m 的一點 P（見下圖）。%s' % (U1, NA),
    r'A ball is thrown vertically upwards from the ground. On its way up it passes a point P, 5.0 m above the ground, at 4.0 %s (see the figure). %s' % (U1, NAE),
    [P(2, 2, r'求球的拋出速率。', r'Find the launch speed of the ball.',
       r'$4.0^2=u^2+2(-9.81)(5.0)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u), U1), r'$4.0^2=u^2+2(-9.81)(5.0)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u), U1), '1M+1A'),
     P(1, 2, r'求球所達的最大離地高度。', r'Find the maximum height of the ball above the ground.',
       r'$5.0+\dfrac{4.0^2}{2(9.81)}=%s$ m \quad 1A' % sf(hm), r'$5.0+\dfrac{4.0^2}{2(9.81)}=%s$ m \quad 1A' % sf(hm), '1A'),
     P(2, 3, r'求球向上經過 P 與向下經過 P 之間相隔的時間。', r'Find the time between the ball passing P on the way up and passing P on the way down.',
       r'由 P（$+4.0$）至 P（$-4.0$）：$-4.0=4.0+(-9.81)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(dtp),
       r'From P ($+4.0$) back to P ($-4.0$): $-4.0=4.0+(-9.81)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(dtp), '1M+1A'),
     P(1, 2, r'在 P 點之下 2.0 m 的一點，球上升和下降時的速率是否相同？解釋。', r'At a point 2.0 m below P, is the speed of the ball the same when rising and when falling? Explain.',
       r'相同；$v^2=u^2+2as$，同一位移 $s$ 得同一 $v^2$，只是方向相反 \quad 1',
       r'Yes; from $v^2=u^2+2as$, the same displacement $s$ gives the same $v^2$; only the directions differ \quad 1', '1')],
    **figs(scene, H=2.6, hlab='5.0 m', struct='none', arrow=None, dimx=4.4,
           extra=r'\draw[dashed] (1.4,2.6) -- (2.9,2.6); \node[left] at (1.4,2.6) {P}; \draw[fill=gray!60] (2.15,0.12) circle (0.12); \draw[thick,-{Stealth[length=2.2mm]}] (2.4,2.7) -- (2.4,3.5) node[midway,right,inner sep=3pt] {4.0 m s$^{-1}$};')))

# SQ28 難：彈跳球 v–t 圖兩次彈跳（素描）
h0, k = 1.25, 0.5
v0 = math.sqrt(2 * g * h0)
t0 = v0 / g
v1 = k * v0
t1 = t0 + 2 * v1 / g
v2 = k * v1
Q.append(sq(3,
    r'一個球在 $t=0$ 從地面上方 1.25 m 處由靜止釋放。每次撞地後，球以撞地時速率的一半垂直反彈。取向上為正，忽略空氣阻力及接觸時間。',
    r'A ball is released from rest 1.25 m above the ground at $t=0$. Each time it hits the ground it rebounds vertically with half its impact speed. Take upward as positive and neglect air resistance and the contact time.',
    [P(2, 2, r'求球第一次撞地的時刻及剛撞地前的速度。', r'Find the time of the first impact and the velocity just before it.',
       r'$v=-\sqrt{2(9.81)(1.25)}=%s$ %s \quad 1A\\$t=\dfrac{%s}{9.81}=%s$ s \quad 1A' % (sg(-v0), U1, sf(v0), sf(t0)),
       r'$v=-\sqrt{2(9.81)(1.25)}=%s$ %s \quad 1A\\$t=\dfrac{%s}{9.81}=%s$ s \quad 1A' % (sg(-v0), U1, sf(v0), sf(t0)), '1A+1A'),
     P(2, 2, r'求球第二次撞地的時刻。', r'Find the time of the second impact.',
       r'反彈速度 $+%s$ %s，在空中 $\dfrac{2(%s)}{9.81}=%s$ s \quad 1M\\$t=%s$ s \quad 1A' % (sf(v1), U1, sf(v1), sf(2 * v1 / g), sf(t1)),
       r'Rebound velocity $+%s$ %s, time in the air $\dfrac{2(%s)}{9.81}=%s$ s \quad 1M\\$t=%s$ s \quad 1A' % (sf(v1), U1, sf(v1), sf(2 * v1 / g), sf(t1)), '1M+1A'),
     P(3, 4, r'在下面的坐標軸上畫出由 $t=0$ 至球第二次反彈後到達最高點的速度–時間線圖，標示主要數值。', r'On the axes below, sketch the velocity–time graph from $t=0$ until the ball reaches the highest point after the second rebound. Label the key values.',
       r'由 0 斜線下降至 $(%s, %s)$，垂直跳至 $+%s$ \quad 1\\平行斜線下降至 $(%s, %s)$，垂直跳至 $+%s$ \quad 1\\再平行斜線降至 $v=0$（$t=%s$ s）；所有斜線平行（斜率 $-9.81$） \quad 1' % (sf(t0), sg(-v0), sf(v1), sf(t1), sg(-v1), sf(v2), sf(t1 + v2 / g)),
       r'From 0 a sloping line down to $(%s, %s)$, a vertical jump to $+%s$ \quad 1\\A parallel line down to $(%s, %s)$, a vertical jump to $+%s$ \quad 1\\Then a parallel line down to $v=0$ ($t=%s$ s); all sloping lines parallel (slope $-9.81$) \quad 1' % (sf(t0), sg(-v0), sf(v1), sf(t1), sg(-v1), sf(v2), sf(t1 + v2 / g)), '1+1+1',
       fig=graph('zh', [], 1.25, -5.5, 3.5, 6.4, 0.42, xt=[(0.2, ('0.2', 'below')), (0.4, ('0.4', 'below')), (0.6, ('0.6', 'below')), (0.8, ('0.8', 'below')), (1.0, ('1.0', 'below'))], yt=[(2, '2'), (-2, '$-2$'), (-4, '$-4$')]))]))

# SQ29 難：下降中的氣球放下沙包
vb, H = 3.0, 50.0
v = math.sqrt(vb * vb + 2 * g * H)
tl = (v - vb) / g
Q.append(sq(3,
    r'一個熱氣球以 3.0 %s 勻速垂直\textbf{下降}。當吊籃離地 50.0 m 時，一個沙包從吊籃鬆脫。%s' % (U1, NA),
    r'A hot-air balloon is \textbf{descending} vertically at a steady 3.0 %s. When the basket is 50.0 m above the ground, a sandbag comes loose from the basket. %s' % (U1, NAE),
    [P(2, 2, r'求沙包着地時的速率。', r'Find the speed of the sandbag when it reaches the ground.',
       r'取向下為正：$v^2=3.0^2+2(9.81)(50.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), U1),
       r'Downward positive: $v^2=3.0^2+2(9.81)(50.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), U1), '1M+1A'),
     P(2, 2, r'求沙包由鬆脫至着地的時間。', r'Find the time from release to landing.',
       r'$t=\dfrac{%s-3.0}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(v), sf(tl)), r'$t=\dfrac{%s-3.0}{9.81}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(v), sf(tl)), '1M+1A'),
     P(2, 3, r'沙包着地時，氣球離地多高？（假設氣球仍以 3.0 %s 勻速下降。）' % U1, r'How high is the balloon above the ground when the sandbag lands? (Assume the balloon keeps descending at a steady 3.0 %s.)' % U1,
       r'氣球下降 $3.0\times%s=%s$ m \quad 1M\\離地 $=50.0-%s=%s$ m \quad 1A' % (sf(tl), sf(3 * tl), sf(3 * tl), sf(50 - 3 * tl)),
       r'The balloon descends $3.0\times%s=%s$ m \quad 1M\\Height $=50.0-%s=%s$ m \quad 1A' % (sf(tl), sf(3 * tl), sf(3 * tl), sf(50 - 3 * tl)), '1M+1A')]))

# SQ30 難：同時一落一拋（圖）
H, u = 18.0, 12.0
tm = H / u
hmt = u * tm - 0.5 * g * tm * tm
vA = -g * tm
vB = u - g * tm
Q.append(sq(3,
    r'在 $t=0$，球 A 從離地 18.0 m 的天台邊由靜止釋放；同一時刻，球 B 在 A 正下方的地面以 12.0 %s 垂直向上拋出（見下圖）。取向上為正，%s' % (U1, NA),
    r'At $t=0$, ball A is released from rest from the edge of a rooftop 18.0 m above the ground; at the same instant, ball B is thrown vertically upwards at 12.0 %s from the ground directly below A (see the figure). Take upward as positive. %s' % (U1, NAE),
    [P(3, 4, r'求兩球相遇的時刻及離地高度。', r'Find the time at which the two balls meet and their height above the ground.',
       r'$18.0-4.905t^2=12.0t-4.905t^2$ \quad 1M\\$t=%s$ s \quad 1A\\高度 $=12.0(%s)-4.905(%s)^2=%s$ m \quad 1A' % (sf(tm), sf(tm), sf(tm), sf(hmt)),
       r'$18.0-4.905t^2=12.0t-4.905t^2$ \quad 1M\\$t=%s$ s \quad 1A\\Height $=12.0(%s)-4.905(%s)^2=%s$ m \quad 1A' % (sf(tm), sf(tm), sf(tm), sf(hmt)), '1M+1A+1A'),
     P(2, 2, r'求兩球相遇時各自的速度。', r'Find the velocity of each ball when they meet.',
       r'$v_A=-9.81(%s)=%s$ %s \quad 1\\$v_B=12.0-9.81(%s)=%s$ %s \quad 1' % (sf(tm), sg(vA), U1, sf(tm), sg(vB), U1),
       r'$v_A=-9.81(%s)=%s$ %s \quad 1\\$v_B=12.0-9.81(%s)=%s$ %s \quad 1' % (sf(tm), sg(vA), U1, sf(tm), sg(vB), U1), '1+1'),
     P(2, 2, r'解釋為何兩球的速度差在相遇前一直保持 12.0 %s。' % U1, r'Explain why the difference between the velocities of the two balls stays at 12.0 %s before they meet.' % U1,
       r'兩球的加速度相同（都是 $-9.81$ %s） \quad 1\\每段時間內速度改變相同，所以速度差保持為初始的 12.0 %s \quad 1' % (U2, U1),
       r'Both balls have the same acceleration ($-9.81$ %s) \quad 1\\Their velocities change by the same amount in any time, so the difference stays at the initial 12.0 %s \quad 1' % (U2, U1), '1+1')],
    **figs(scene, H=3.0, hlab='18.0 m', struct='building', arrow=None, dimx=4.4,
           extra=r'\node[right] at (2.3,3.05) {A}; \draw[fill=gray!60] (2.15,0.12) circle (0.12); \node[right] at (2.3,0.2) {B}; \draw[thick,-{Stealth[length=2.2mm]}] (2.6,0.5) -- (2.6,1.4) node[midway,right,inner sep=3pt] {12.0 m s$^{-1}$};')))
assert vB < 0 or True

# =====================================================================
# S 短計算（20）
# =====================================================================
def S2(diff, marks, lines, zh, en, az, ae, **kw):
    Q.append(s(diff, marks, lines, zh, en, az, ae, **kw))


# S1 易
t = 1.4
S2(1, 2, 2, r'一顆膠樽蓋從靜止落下。%s求它落下 1.4 s 後的速率。' % NA,
   r'A plastic bottle cap falls from rest. %s Find its speed 1.4 s after it starts to fall.' % NAE,
   r'$v=u+at=0+(9.81)(1.4)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(g * t), U1),
   r'$v=u+at=0+(9.81)(1.4)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(g * t), U1))

# S2 易
u = 6.2
S2(1, 2, 2, r'一個毽子以 6.2 %s 垂直向上踢起。%s求毽子上升的最大高度。' % (U1, NA),
   r'A shuttlecock toy is kicked vertically upwards at 6.2 %s. %s Find the maximum height it rises.' % (U1, NAE),
   r'$0^2=6.2^2+2(-9.81)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(u * u / (2 * g)),
   r'$0^2=6.2^2+2(-9.81)s$ \quad 1M\\$s=%s$ m \quad 1A' % sf(u * u / (2 * g)))

# S3 易
h = 12.0
S2(1, 2, 2, r'一個水球從離地 12.0 m 處由靜止落下。%s求水球落地所需的時間。' % NA,
   r'A water balloon is dropped from rest 12.0 m above the ground. %s Find the time it takes to reach the ground.' % NAE,
   r'$12.0=0+\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(math.sqrt(2 * h / g)),
   r'$12.0=0+\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(math.sqrt(2 * h / g)))

# S4 易
u = 9.5
S2(1, 2, 2, r'一枚硬幣被垂直向上彈起，離手時速率為 9.5 %s。%s求硬幣到達最高點所需的時間。' % (U1, NA),
   r'A coin is flicked vertically upwards, leaving the hand at 9.5 %s. %s Find the time it takes to reach the highest point.' % (U1, NAE),
   r'$0=9.5+(-9.81)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(u / g),
   r'$0=9.5+(-9.81)t$ \quad 1M\\$t=%s$ s \quad 1A' % sf(u / g))

# S5 易：向下為正（仍在上升）
u, t = -12.0, 0.50
v = u + g * t
S2(1, 2, 3, r'一個網球以 12.0 %s 垂直向上拋出。取\textbf{向下}為正，%s求拋出 0.50 s 後網球的速度，並說明網球的運動方向。' % (U1, NA),
   r'A tennis ball is thrown vertically upwards at 12.0 %s. Taking \textbf{downward} as positive and neglecting air resistance, find the velocity of the ball 0.50 s after projection and state its direction of motion.' % U1,
   r'$v=(-12.0)+(9.81)(0.50)=%s$ %s \quad 1M\\$v$ 為負，網球仍在向上運動 \quad 1A' % (sg(v), U1),
   r'$v=(-12.0)+(9.81)(0.50)=%s$ %s \quad 1M\\$v$ is negative: the ball is still moving up \quad 1A' % (sg(v), U1))
assert v < 0

# S6 易
h = 3.2
S2(1, 2, 2, r'一粒小石從離地 3.2 m 的牆頂由靜止跌下。%s求小石着地時的速率。' % NA,
   r'A pebble falls from rest from the top of a wall 3.2 m above the ground. %s Find the speed of the pebble when it reaches the ground.' % NAE,
   r'$v^2=0+2(9.81)(3.2)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(math.sqrt(2 * g * h)), U1),
   r'$v^2=0+2(9.81)(3.2)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(math.sqrt(2 * g * h)), U1))

# S7 中
u, t = 13.0, 2.0
sd = u * t - 0.5 * g * t * t
S2(2, 2, 3, r'取向上為正，一個球以 13.0 %s 垂直向上拋出。%s求拋出 2.0 s 後球相對拋出點的位移。' % (U1, NA),
   r'Taking upward as positive, a ball is thrown vertically upwards at 13.0 %s. %s Find the displacement of the ball from the point of projection 2.0 s after it is thrown.' % (U1, NAE),
   r'$s=(13.0)(2.0)+\frac{1}{2}(-9.81)(2.0)^2$ \quad 1M\\$=%s$ m（在拋出點之上） \quad 1A' % sg(sd),
   r'$s=(13.0)(2.0)+\frac{1}{2}(-9.81)(2.0)^2$ \quad 1M\\$=%s$ m (above the point of projection) \quad 1A' % sg(sd))

# S8 中
u, H = 6.0, 18.0
tl = (-u + math.sqrt(u * u + 2 * g * H)) / g
S2(2, 3, 4, r'一個球從離地 18.0 m 的窗口以 6.0 %s 垂直向下拋出。%s求球落地所需的時間。' % (U1, NA),
   r'A ball is thrown vertically downwards at 6.0 %s from a window 18.0 m above the ground. %s Find the time taken for the ball to reach the ground.' % (U1, NAE),
   r'取向下為正：$18.0=6.0t+\frac{1}{2}(9.81)t^2$ \quad 1M\\$4.905t^2+6.0t-18.0=0$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tl),
   r'Downward positive: $18.0=6.0t+\frac{1}{2}(9.81)t^2$ \quad 1M\\$4.905t^2+6.0t-18.0=0$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tl))

# S9 中
T0 = 2.6
u = g * T0 / 2
S2(2, 3, 3, r'一個球被垂直向上拋出，2.6 s 後在拋出時的同一高度被接住。%s求球的拋出速率及上升的最大高度。' % NA,
   r'A ball is thrown vertically upwards and is caught at the same height 2.6 s later. %s Find the launch speed and the maximum height reached.' % NAE,
   r'上升時間 1.3 s：$u=9.81\times1.3=%s$ %s \quad 1M+1A\\$h=\frac{1}{2}(9.81)(1.3)^2=%s$ m \quad 1A' % (sf(u), U1, sf(0.5 * g * 1.69)),
   r'Time to rise 1.3 s: $u=9.81\times1.3=%s$ %s \quad 1M+1A\\$h=\frac{1}{2}(9.81)(1.3)^2=%s$ m \quad 1A' % (sf(u), U1, sf(0.5 * g * 1.69)))

# S10 中
vi, k = 7.0, 0.75
vr = k * vi
S2(2, 2, 3, r'一個球以 7.0 %s 撞向水平地面，並以撞地時速率的 0.75 倍垂直反彈。%s求球反彈的最大高度。' % (U1, NA),
   r'A ball hits horizontal ground at 7.0 %s and rebounds vertically with 0.75 times its impact speed. %s Find the maximum height of the rebound.' % (U1, NAE),
   r'反彈速率 $=0.75\times7.0=%s$ %s \quad 1M\\$h=\dfrac{%s^2}{2(9.81)}=%s$ m \quad 1A' % (sf(vr), U1, sf(vr), sf(vr * vr / (2 * g))),
   r'Rebound speed $=0.75\times7.0=%s$ %s \quad 1M\\$h=\dfrac{%s^2}{2(9.81)}=%s$ m \quad 1A' % (sf(vr), U1, sf(vr), sf(vr * vr / (2 * g))))

# S11 中
v1, d = 4.0, 2.0
v2 = math.sqrt(v1 * v1 + 2 * g * d)
S2(2, 2, 3, r'一個自由下落的物體以 4.0 %s 經過 X 點，之後經過 X 點正下方 2.0 m 的 Y 點。%s求物體經過 Y 點時的速率。' % (U1, NA),
   r'A freely falling object passes point X at 4.0 %s and then passes point Y, 2.0 m directly below X. %s Find the speed of the object at Y.' % (U1, NAE),
   r'$v^2=4.0^2+2(9.81)(2.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v2), U1),
   r'$v^2=4.0^2+2(9.81)(2.0)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v2), U1))

# S12 中
u, h = 9.0, 2.5
vv = math.sqrt(u * u - 2 * g * h)
S2(2, 3, 3, r'取向上為正，一個球以 9.0 %s 垂直向上拋出。%s求球在拋出點之上 2.5 m 時的速度，並解釋為何有兩個答案。' % (U1, NA),
   r'Taking upward as positive, a ball is thrown vertically upwards at 9.0 %s. %s Find the velocity of the ball when it is 2.5 m above the point of projection, and explain why there are two answers.' % (U1, NAE),
   r'$v^2=9.0^2+2(-9.81)(2.5)$ \quad 1M\\$v=+%s$ %s 或 $-%s$ %s \quad 1A\\球上升時及下降時各經過該點一次 \quad 1' % (sf(vv), U1, sf(vv), U1),
   r'$v^2=9.0^2+2(-9.81)(2.5)$ \quad 1M\\$v=+%s$ %s or $-%s$ %s \quad 1A\\The ball passes that point once going up and once coming down \quad 1' % (sf(vv), U1, sf(vv), U1))

# S13 中
h = 0.25
S2(2, 2, 2, r'一隻蚱蜢垂直向上跳起，最高達 25 cm。%s求蚱蜢的起跳速率。' % NA,
   r'A grasshopper jumps vertically upwards and rises to a maximum height of 25 cm. %s Find its take-off speed.' % NAE,
   r'$0=u^2+2(-9.81)(0.25)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(math.sqrt(2 * g * h)), U1),
   r'$0=u^2+2(-9.81)(0.25)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(math.sqrt(2 * g * h)), U1))

# S14 中：月球
gm, u = 1.62, 3.0
S2(2, 2, 3, r'在月球表面（重力加速度 1.62 %s，沒有空氣），一塊石子以 3.0 %s 垂直向上拋出。求石子回到拋出點所需的時間。' % (U2, U1),
   r'On the surface of the Moon (acceleration due to gravity 1.62 %s, no air), a stone is thrown vertically upwards at 3.0 %s. Find the time taken for it to return to the point of projection.' % (U2, U1),
   r'$0=3.0t+\frac{1}{2}(-1.62)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(2 * u / gm),
   r'$0=3.0t+\frac{1}{2}(-1.62)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(2 * u / gm))

# S15 中：向上為正，懸崖上拋至海面速度
u, H = 4.0, 35.0
v = -math.sqrt(u * u + 2 * g * H)
S2(2, 2, 3, r'取向上為正，一塊石子從離海面 35.0 m 的崖頂以 4.0 %s 垂直向上拋出，最後落入海中。%s求石子剛入海時的速度。' % (U1, NA),
   r'Taking upward as positive, a stone is thrown vertically upwards at 4.0 %s from a cliff top 35.0 m above the sea and finally falls into the sea. %s Find the velocity of the stone just before it enters the sea.' % (U1, NAE),
   r'$v^2=4.0^2+2(-9.81)(-35.0)$ \quad 1M\\$v=%s$ %s（向下，取負根） \quad 1A' % (sg(v), U1),
   r'$v^2=4.0^2+2(-9.81)(-35.0)$ \quad 1M\\$v=%s$ %s (downward, negative root) \quad 1A' % (sg(v), U1))

# S16 中
d4 = 0.5 * g * (16 - 9)
S2(2, 2, 3, r'一個物體從高處由靜止釋放。%s求物體在第 4 秒內（$t=3$ s 至 $t=4$ s）下落的距離。（物體仍未着地。）' % NA,
   r'An object is released from rest at a height. %s Find the distance fallen during the 4th second ($t=3$ s to $t=4$ s). (The object has not yet landed.)' % NAE,
   r'$s=\frac{1}{2}(9.81)(4^2)-\frac{1}{2}(9.81)(3^2)$ \quad 1M\\$=%s$ m \quad 1A' % sf(d4),
   r'$s=\frac{1}{2}(9.81)(4^2)-\frac{1}{2}(9.81)(3^2)$ \quad 1M\\$=%s$ m \quad 1A' % sf(d4))

# S17 難：上升中的升降台掉下扳手
vb, H = 2.5, 12.0
vl = math.sqrt(vb * vb + 2 * g * H)
tl = (vb + vl) / g
Hp = H + vb * float(sf(tl))
S2(3, 3, 4, r'一部建築工地的升降台以 2.5 %s 勻速垂直上升。升降台離地 12.0 m 時，一個扳手從台邊掉下。取向上為正，%s求扳手着地時的速度，以及此時升降台離地的高度。' % (U1, NA),
   r'A platform hoist on a construction site is rising vertically at a steady 2.5 %s. When the platform is 12.0 m above the ground, a spanner falls off its edge. Take upward as positive. %s Find the velocity of the spanner when it reaches the ground, and the height of the platform above the ground at that instant.' % (U1, NAE),
   r'扳手初速度 $u=+2.5$ %s；$v^2=2.5^2+2(-9.81)(-12.0)$ \quad 1M\\$v=-%s$ %s（即向下 %s %s） \quad 1A\\$t=\dfrac{-%s-2.5}{-9.81}=%s$ s，升降台離地 $12.0+2.5\times%s=%s$ m \quad 1A' % (U1, sf(vl), U1, sf(vl), U1, sf(vl), sf(tl), sf(tl), sf(Hp)),
   r'Initial velocity of spanner $u=+2.5$ %s; $v^2=2.5^2+2(-9.81)(-12.0)$ \quad 1M\\$v=-%s$ %s (i.e. %s %s downwards) \quad 1A\\$t=\dfrac{-%s-2.5}{-9.81}=%s$ s; the platform is $12.0+2.5\times%s=%s$ m above the ground \quad 1A' % (U1, sf(vl), U1, sf(vl), U1, sf(vl), sf(tl), sf(tl), sf(Hp)))

# S18 難：相遇
H, u = 40.0, 20.0
tm = H / u
hm_ = u * tm - 0.5 * g * tm * tm
S2(3, 3, 4, r'球 P 從離地 40.0 m 處由靜止釋放；同一時刻，球 Q 在 P 正下方的地面以 20.0 %s 垂直向上拋出。%s求兩球相遇的時刻及相遇點的離地高度。' % (U1, NA),
   r'Ball P is released from rest 40.0 m above the ground; at the same instant, ball Q is thrown vertically upwards at 20.0 %s from the ground directly below P. %s Find when the balls meet and the height of the meeting point above the ground.' % (U1, NAE),
   r'$40.0-4.905t^2=20.0t-4.905t^2$ \quad 1M\\$t=%s$ s \quad 1A\\高度 $=20.0(2.0)-4.905(2.0)^2=%s$ m \quad 1A' % (sf(tm, 2), sf(hm_)),
   r'$40.0-4.905t^2=20.0t-4.905t^2$ \quad 1M\\$t=%s$ s \quad 1A\\Height $=20.0(2.0)-4.905(2.0)^2=%s$ m \quad 1A' % (sf(tm, 2), sf(hm_)))
assert hm_ > 0

# S19 難：最後 15 m 用 0.50 s
d, dt = 15.0, 0.50
# 設最後一段開始時速率 v1：15 = v1(0.5) + 4.905(0.25)
v1 = (d - 0.5 * g * dt * dt) / dt
H = v1 * v1 / (2 * g) + d
S2(3, 3, 4, r'一個物體從某高度由靜止釋放，它下落最後 15.0 m 只用了 0.50 s。%s求釋放點離地的高度。' % NA,
   r'An object is released from rest at a certain height. It takes only 0.50 s to fall the last 15.0 m. %s Find the height of the point of release above the ground.' % NAE,
   r'最後一段：$15.0=v_1(0.50)+\frac{1}{2}(9.81)(0.50)^2$，$v_1=%s$ %s \quad 1M\\之前下落 $\dfrac{v_1^2}{2(9.81)}=%s$ m \quad 1M\\高度 $=%s+15.0=%s$ m \quad 1A' % (sf(v1), U1, sf(v1 * v1 / (2 * g)), sf(v1 * v1 / (2 * g)), sf(H)),
   r'Last part: $15.0=v_1(0.50)+\frac{1}{2}(9.81)(0.50)^2$, $v_1=%s$ %s \quad 1M\\Distance fallen before that $\dfrac{v_1^2}{2(9.81)}=%s$ m \quad 1M\\Height $=%s+15.0=%s$ m \quad 1A' % (sf(v1), U1, sf(v1 * v1 / (2 * g)), sf(v1 * v1 / (2 * g)), sf(H)))

# S20 難：兩次經過 8.0 m 相隔 1.6 s
h, dt = 8.0, 1.6
vh = g * dt / 2
u = math.sqrt(vh * vh + 2 * g * h)
S2(3, 3, 4, r'一個球從地面垂直向上拋出。球上升時和下降時經過地面之上 8.0 m 的一點，兩次相隔 1.6 s。%s求球的拋出速率。' % NA,
   r'A ball is thrown vertically upwards from the ground. It passes a point 8.0 m above the ground on the way up and on the way down, the two times being 1.6 s apart. %s Find the launch speed of the ball.' % NAE,
   r'由對稱，由該點上升至最高點需 0.80 s，經過該點時速率 $=9.81\times0.80=%s$ %s \quad 1M\\$%s^2=u^2+2(-9.81)(8.0)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vh), U1, sf(vh), sf(u), U1),
   r'By symmetry it takes 0.80 s to rise from the point to the top, so the speed at the point $=9.81\times0.80=%s$ %s \quad 1M\\$%s^2=u^2+2(-9.81)(8.0)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vh), U1, sf(vh), sf(u), U1))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = {}
    for q in Q:
        kinds[q['kind']] = kinds.get(q['kind'], 0) + 1
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (m, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    d = [q['diff'] for q in Q]
    assert 25 <= d.count(1) <= 35 and 45 <= d.count(2) <= 55 and 15 <= d.count(3) <= 25, (d.count(1), d.count(2), d.count(3))
    let = [q['answer'] for q in Q if q['kind'] == 'MC']
    assert all(10 <= let.count(c) <= 15 for c in 'ABCD'), [let.count(c) for c in 'ABCD']
    for q in Q:
        if q['kind'] == 'MC' and 'fig' in q and 'fig_zh' in q:
            raise AssertionError('fig dup')


_selfcheck()

if __name__ == '__main__':
    d = [q['diff'] for q in Q]
    let = [q['answer'] for q in Q if q['kind'] == 'MC']
    print('diff', d.count(1), d.count(2), d.count(3), 'ABCD', [let.count(c) for c in 'ABCD'])
    for k in ('MC', 'SQ', 'S'):
        dd = [q['diff'] for q in Q if q['kind'] == k]
        print(k, dd.count(1), dd.count(2), dd.count(3))
