# B7 新題 批次 B7-b7：動量守恆（cons）、彈性與非彈性碰撞（coll）、衝量與 F–t 圖（impulse）
# focus：綜合題及難題——實驗（光閘、數據記錄器）數據分析、多段過程、v–t 圖。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from figlib import thermometer, bulb  # noqa: F401（本批次不需要溫度計／燈泡）

TOPICS = {'cons': {'zh': '動量守恆', 'en': 'Conservation of momentum'},
          'coll': {'zh': '彈性與非彈性碰撞', 'en': 'Elastic and inelastic collisions'},
          'impulse': {'zh': '衝量與 F–t 圖', 'en': 'Impulse and F–t graphs'}}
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


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
KMS = r'kg m s$^{-1}$'
GZ = r'（取 $g=9.81$ m s$^{-2}$。）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARR = '-{Stealth[length=2.4mm]}'
LAB = {'zh': {'v': '速度 / m s$^{-1}$', 'sp': '速率 / m s$^{-1}$', 't': '時間 / s', 'tms': '時間 / ms', 'F': '力 / N',
              'x': '位置 / m', 'gate': '光閘', 'track': '軌道', 'smooth': '光滑水平面', 'wood': '木塊',
              'bullet': '子彈', 'ramp': '光滑彎軌', 'start': '由靜止釋放', 'ball': '鋼球', 'floor': '地面',
              'hard': '硬地', 'soft': '軟墊', 'sensor': '力感應器', 'table': '光滑桌面', 'spring': '彈簧'},
       'en': {'v': 'velocity / m s$^{-1}$', 'sp': 'speed / m s$^{-1}$', 't': 'time / s', 'tms': 'time / ms', 'F': 'force / N',
              'x': 'position / m', 'gate': 'light gate', 'track': 'track', 'smooth': 'smooth horizontal surface',
              'wood': 'wooden block', 'bullet': 'bullet', 'ramp': 'smooth curved track', 'start': 'released from rest',
              'ball': 'steel ball', 'floor': 'floor', 'hard': 'hard floor', 'soft': 'soft mat', 'sensor': 'force sensor',
              'table': 'smooth table', 'spring': 'spring'}}


def P2(x, y):
    return '(%.3f,%.3f)' % (x, y)


def gfmt(v):
    s = '%.6g' % round(v, 6)
    return '0' if s in ('0', '-0') else s


def dfmt(step):
    s = ('%.6f' % step).rstrip('0')
    dec = len(s.split('.')[1]) if '.' in s else 0

    def f(v):
        if abs(v) < 1e-12:
            return '0'
        t = '%.*f' % (dec, abs(v))
        return ('$-$' + t) if v < 0 else t
    return f


def graph(L, xr, yr, xl, yl, series, u=0.45, xe=1, ye=1, xfmt=None, yfmt=None, extra='', notes=()):
    """方格線圖（每格為正方形）。xr=(xmax, xstep)；yr=(ymin, ymax, ystep)。
    series: [(點列, 標籤, (x, y, anchor) 或 None, 線型)]。notes: [(x, y, 文字, anchor)]（數據座標）。"""
    xmax, xs = xr
    ymin, ymax, ys = yr
    nx = int(round(xmax / xs))
    ny = int(round((ymax - ymin) / ys))
    X = lambda x: x / xs * u
    Y = lambda y: (y - ymin) / ys * u
    y0 = Y(0)
    W, H = nx * u, ny * u
    xfmt = xfmt or dfmt(xs * xe)
    yfmt = yfmt or dfmt(ys * ye)
    b = PIC + r'\draw[gray!40,line width=0.3pt] (0,0) grid[step=%.3f] %s;' % (u, P2(W, H))
    b += r'\draw[thick,%s] %s -- %s;' % (ARR, P2(0, y0), P2(W + 0.45, y0))
    b += r'\draw[thick,%s] %s -- %s;' % (ARR, P2(0, 0), P2(0, H + 0.45))
    for i in range(0, nx + 1, xe):
        if i == 0:
            continue
        b += r'\draw %s -- ++(0,-0.08);' % P2(X(i * xs), y0)
        b += r'\node[below,font=\footnotesize,inner sep=2pt] at %s {%s};' % (P2(X(i * xs), 0 if ymin < 0 else y0), xfmt(i * xs))
    for j in range(0, ny + 1, ye):
        v = ymin + j * ys
        b += r'\node[left,font=\footnotesize,inner sep=2pt] at %s {%s};' % (P2(0, Y(v)), yfmt(v))
    if ymin >= 0:
        pass
    b += r'\node[right,font=\footnotesize] at %s {%s};' % (P2(W + 0.45, y0), xl)
    b += r'\node[above,font=\footnotesize] at %s {%s};' % (P2(0, H + 0.45), yl)
    for pts, lab, lp, opt in series:
        b += r'\draw[%s] ' % (opt or 'very thick') + ' -- '.join(P2(X(x), Y(y)) for x, y in pts) + ';'
        if lab and lp:
            b += r'\node[%s,font=\small,fill=white,inner sep=1.5pt] at %s {%s};' % (lp[2], P2(X(lp[0]), Y(lp[1])), lab)
    for x, y, txt, anc in notes:
        b += r'\node[%s,font=\footnotesize,fill=white,inner sep=1.5pt] at %s {%s};' % (anc, P2(X(x), Y(y)), txt)
    return b + extra + END


def hatch(x1, x2, y=0.0):
    b = r'\draw[thick] %s -- %s;' % (P2(x1, y), P2(x2, y))
    x = x1 + 0.15
    while x < x2 - 0.05:
        b += r'\draw[gray] %s -- %s;' % (P2(x, y), P2(x - 0.2, y - 0.2))
        x += 0.3
    return b


def zig(x1, x2, y, n=6, a=0.13):
    pts = [(x1, y)]
    L = x2 - x1
    for i in range(n):
        pts.append((x1 + L * (i + 0.5) / n, y + (a if i % 2 == 0 else -a)))
    pts.append((x2, y))
    return r'\draw[thick] ' + ' -- '.join(P2(*p) for p in pts) + ';'


def cart(x, w, lab, card=False, vel=None, spring=None, sub=None):
    """小車：中心 x，寬 w。vel=(文字, 'r'/'l')；spring='r'/'l'；sub：車身下方標籤（例如質量）。"""
    b = r'\draw[thick,fill=gray!15] %s rectangle %s;' % (P2(x - w / 2, 0.22), P2(x + w / 2, 0.82))
    b += r'\node[font=\small] at %s {%s};' % (P2(x, 0.52), lab)
    for dx in (-w / 3, w / 3):
        b += r'\draw[thick,fill=white] %s circle (0.11);' % P2(x + dx, 0.11)
    if card:
        b += r'\draw[fill=gray!55] %s rectangle %s;' % (P2(x - 0.35, 0.82), P2(x + 0.35, 1.12))
    if spring:
        if spring == 'r':
            b += zig(x + w / 2, x + w / 2 + 0.55, 0.52) + r'\draw[thick] %s -- ++(0,0.3);' % P2(x + w / 2 + 0.55, 0.37)
        else:
            b += zig(x - w / 2 - 0.55, x - w / 2, 0.52) + r'\draw[thick] %s -- ++(0,0.3);' % P2(x - w / 2 - 0.55, 0.37)
    if vel:
        t, d = vel
        y = 1.45
        if d == 'r':
            b += r'\draw[very thick,%s] %s -- %s;' % (ARR, P2(x - 0.4, y), P2(x + 0.6, y))
        else:
            b += r'\draw[very thick,%s] %s -- %s;' % (ARR, P2(x + 0.4, y), P2(x - 0.6, y))
        b += r'\node[above,inner sep=2pt] at %s {%s};' % (P2(x + (0.1 if d == 'r' else -0.1), y + 0.1), t)
    if sub:
        b += r'\node[below,font=\footnotesize,inner sep=2pt] at %s {%s};' % (P2(x, -0.25), sub)
    return b


def gate(x, lab):
    b = r'\draw[thick,fill=gray!35] %s rectangle %s;' % (P2(x - 0.22, 1.25), P2(x + 0.22, 1.6))
    b += r'\draw[dashed] %s -- %s;' % (P2(x, 1.25), P2(x, 0.86))
    b += r'\node[above,font=\footnotesize,inner sep=2pt] at %s {%s};' % (P2(x, 1.6), lab)
    return b


def track(L, items, x0=0.0, x1=10.0, gates=(), extra='', lab=None):
    b = PIC + hatch(x0, x1)
    if lab:
        b += r'\node[below right,font=\footnotesize] at %s {%s};' % (P2(x0, -0.25), lab)
    for gx, gl in gates:
        b += gate(gx, gl)
    for it in items:
        b += it
    return b + extra + END


def table(rows, cw=1.6, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...]。"""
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
        b += r'\node[font=\small] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[font=\small] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def ramp_fig(L, hlab, A, B):
    """光滑彎軌：A 由高處釋放，B 靜止在水平面上。"""
    t = LAB[L]
    b = PIC + hatch(-0.6, 9.4)
    b += r'\fill[gray!12] (0,0) -- (0,2.4) .. controls (0.4,0.5) and (1.2,0.02) .. (3.0,0) -- cycle;'
    b += r'\draw[thick] (0,2.4) .. controls (0.4,0.5) and (1.2,0.02) .. (3.0,0) -- (9.4,0);'
    b += r'\draw[thick] (0,0) -- (0,2.4);'
    b += r'\draw[thick,fill=gray!30] (0.05,2.4) rectangle (0.55,2.85); \node[font=\footnotesize] at (0.3,2.62) {%s};' % A
    b += r'\node[right,font=\footnotesize] at (0.65,2.65) {%s};' % t['start']
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (-0.35,0) -- (-0.35,2.4) node[midway,left] {%s};' % hlab
    b += r'\draw[gray] (-0.5,2.4) -- (0,2.4);'
    b += r'\draw[thick,fill=gray!30] (7.4,0) rectangle (8.4,0.6); \node[font=\footnotesize] at (7.9,0.3) {%s};' % B
    b += r'\node[above,font=\footnotesize] at (4.9,0.05) {%s};' % t['smooth']
    return b + END


def pend_fig(L, hlab, blab, mlab):
    """衝擊擺：子彈射入用兩條繩懸掛的木塊，木塊上升高度 h。"""
    t = LAB[L]
    b = PIC + r'\fill[gray!30] (2.2,3.2) rectangle (7.0,3.4); \draw[thick] (2.2,3.2) -- (7.0,3.2);'
    b += r'\draw[thick] (3.4,3.2) -- (3.4,1.2) (4.6,3.2) -- (4.6,1.2);'
    b += r'\draw[thick,fill=gray!20] (3.1,0.6) rectangle (4.9,1.2); \node[font=\footnotesize] at (4.0,0.9) {%s};' % mlab
    b += r'\draw[dashed] (3.4,3.2) -- (4.85,1.8) (4.6,3.2) -- (6.05,1.8);'
    b += r'\draw[dashed] (4.55,1.2) rectangle (6.35,1.8);'
    b += r'\draw[gray] (4.9,0.6) -- (6.95,0.6) (6.35,1.2) -- (6.95,1.2);'
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (6.8,0.6) -- (6.8,1.2) node[midway,right] {%s};' % hlab
    b += r'\fill (1.0,0.9) ellipse (0.16 and 0.06);'
    b += r'\draw[very thick,%s] (1.3,0.9) -- (2.5,0.9);' % ARR
    b += r'\node[above] at (1.6,0.95) {%s};' % blab
    b += r'\node[below,font=\footnotesize] at (1.0,0.75) {%s};' % t['bullet']
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題型 helper ----------------
CHECK = []
_LET = list('A' * 13 + 'B' * 13 + 'C' * 12 + 'D' * 12)
random.Random(20261222).shuffle(_LET)
_NMC = [0]


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    """答案字母按預設次序；why 內 @1 @2 @3 代表 wrong[0..2] 的字母，@0 代表答案字母。"""
    letter = _LET[_NMC[0]]
    _NMC[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    wl = [c for c in 'ABCD' if c != letter]
    for i in range(3):
        why_zh = why_zh.replace('@%d' % (i + 1), wl[i])
        why_en = why_en.replace('@%d' % (i + 1), wl[i])
    why_zh = why_zh.replace('@0', letter)
    why_en = why_en.replace('@0', letter)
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


def U(x, n=3, u=MS):
    return sf(x, n) + ' ' + u


Q = []

# =====================================================================
# 動量守恆 cons：MC 17
# =====================================================================
T = 'cons'


def gl(L, i):
    return ('光閘 %d' if L == 'zh' else 'light gate %d') % i


# C-MC1 易：光閘，黏合後通過第二個光閘的時間
mA, mB, d, t1 = 0.80, 1.20, 0.100, 0.0500
u = d / t1
v = mA * u / (mA + mB)
t2 = d / v
w1 = d / (mA * u / mB)
w3 = d / (mB * u / (mA + mB))
Q.append(mc(T, 1,
    r'小車 A（質量 0.80 kg）頂部裝有長 10.0 cm 的卡紙，在已補償摩擦的軌道上向右運動，卡紙通過光閘 1 需時 0.0500 s。A 隨後撞向靜止的小車 B（質量 1.20 kg），兩車黏在一起，再一同通過光閘 2。卡紙通過光閘 2 需時多少？',
    r'Trolley A (mass 0.80 kg) carries a card of length 10.0 cm and moves to the right on a friction-compensated track. The card takes 0.0500 s to pass light gate 1. A then hits a stationary trolley B (mass 1.20 kg); they stick together and pass light gate 2 together. How long does the card take to pass light gate 2?',
    '%s s' % sf(t2), ['%s s' % sf(w1), '%s s' % sf(t1), '%s s' % sf(w3)],
    r'$u=\dfrac{0.100}{0.0500}=%s$ %s；$0.80\times%s=(0.80+1.20)v$，$v=%s$ %s；$t=\dfrac{0.100}{%s}=%s$ s。@1：以 B 的質量代替總質量；@2：誤以為速度不變；@3：把 A、B 質量對調。' % (sf(u), MS, sf(u), sf(v), MS, sf(v), sf(t2)),
    r'$u=\dfrac{0.100}{0.0500}=%s$ %s; $0.80\times%s=(0.80+1.20)v$, $v=%s$ %s; $t=\dfrac{0.100}{%s}=%s$ s. @1: mass of B used instead of the total mass; @2: speed wrongly taken as unchanged; @3: masses of A and B swapped.' % (sf(u), MS, sf(u), sf(v), MS, sf(v), sf(t2)),
    **{'fig_' + L: track(L, [cart(0.9, 1.4, 'A', card=True, vel=('', 'r'), sub='0.80 kg'),
                             cart(5.0, 1.4, 'B', sub='1.20 kg')], 0, 9.4, gates=[(2.4, gl(L, 1)), (8.2, gl(L, 2))])
       for L in ('zh', 'en')}))

# C-MC2 易：判斷（黏合碰撞）
Q.append(mc(T, 1,
    r'在光滑水平軌道上，一輛運動中的小車撞向一輛靜止的小車，碰撞後兩車黏在一起運動。下列哪些描述正確？\\(1) 碰撞前後兩車的總動量不變。\\(2) 碰撞前後兩車的總動能不變。\\(3) 靜止小車獲得的動量等於運動小車失去的動量。',
    r'On a smooth horizontal track, a moving trolley hits a stationary trolley and they move off together. Which of the following statements are correct?\\(1) The total momentum of the two trolleys is the same before and after the collision.\\(2) The total kinetic energy of the two trolleys is the same before and after the collision.\\(3) The momentum gained by the stationary trolley equals the momentum lost by the moving trolley.',
    st('13'), [st('1'), st('12'), st('123')],
    r'沒有外力，總動量守恆，所以 (1) 對；總動量不變即一車失去的動量等於另一車獲得的動量，(3) 對。兩車黏合是完全非彈性碰撞，有動能轉為內能及聲能，(2) 錯。@1 漏了 (3)；@2、@3 誤以為動能守恆。',
    r'There is no external force, so the total momentum is conserved: (1) is correct. Since the total is unchanged, the momentum lost by one trolley equals that gained by the other: (3) is correct. Sticking together is a perfectly inelastic collision; some KE becomes internal energy and sound, so (2) is wrong. @1 misses (3); @2 and @3 wrongly assume KE is conserved.'))

# C-MC3 易：守恆條件
Q.append(mc(T, 1,
    r'在甚麼情況下，一個由多個物體組成的系統的總動量必定守恆？',
    r'Under what condition must the total momentum of a system of several objects be conserved?',
    ('系統不受淨外力', 'No net external force acts on the system'),
    [('物體之間的碰撞是彈性碰撞', 'The collisions between the objects are elastic'),
     ('物體碰撞後黏在一起', 'The objects stick together after colliding'),
     ('物體之間沒有互相作用的力', 'There are no forces between the objects')],
    r'動量守恆的條件是系統不受淨外力；物體之間的內力成對出現（大小相等、方向相反），不會改變總動量。@1、@2：動量守恆與碰撞是否彈性或是否黏合無關；@3：碰撞時物體之間一定有力，但這些內力不影響總動量。',
    r'Momentum is conserved when no net external force acts on the system. Internal forces between the objects come in equal and opposite pairs and do not change the total momentum. @1, @2: conservation of momentum does not depend on whether the collision is elastic or whether the objects stick; @3: there are always forces between colliding objects, but these internal forces do not change the total momentum.'))

# C-MC4 中：數據記錄器 v–t 圖（黏合）求 mB
mA, uA, vC = 0.50, 0.90, 0.30
mB = mA * (uA - vC) / vC
Q.append(mc(T, 2,
    r'小車 A（質量 0.50 kg）在已補償摩擦的軌道上撞向靜止的小車 B，碰撞後兩車黏在一起。數據記錄器記錄了 A 的速度，所得的 $v$–$t$ 圖如下。B 的質量是多少？',
    r'Trolley A (mass 0.50 kg) on a friction-compensated track hits a stationary trolley B and they stick together. A data logger records the velocity of A and gives the $v$–$t$ graph below. What is the mass of B?',
    '%s kg' % sf(mB), ['%s kg' % sf(mA * uA / vC), '%s kg' % sf(mA * vC / uA), '%s kg' % sf(mA * uA / (uA - vC))],
    r'由圖：碰撞前 $u=0.90$ %s，碰撞後 $v=0.30$ %s。$0.50\times0.90=(0.50+m_B)\times0.30$，$m_B=%s$ kg。@1：$\dfrac{0.50\times0.90}{0.30}$ 是總質量，未減去 A；@2：比例倒轉；@3：以速度改變作分母。' % (MS, MS, sf(mB)),
    r'From the graph: before the collision $u=0.90$ %s, after the collision $v=0.30$ %s. $0.50\times0.90=(0.50+m_B)\times0.30$, $m_B=%s$ kg. @1: $\dfrac{0.50\times0.90}{0.30}$ is the total mass (A not subtracted); @2: ratio inverted; @3: change in velocity used as the denominator.' % (MS, MS, sf(mB)),
    **{'fig_' + L: graph(L, (1.0, 0.1), (0, 1.0, 0.1), LAB[L]['t'], LAB[L]['v'],
                         [([(0, 0.9), (0.4, 0.9), (0.5, 0.3), (1.0, 0.3)], None, None, None)], ye=2, xe=2)
       for L in ('zh', 'en')}))

# C-MC5 中：兩車 v–t 圖求 mB
mA, uA, vA, vB = 0.60, 0.80, 0.20, 0.40
mB = mA * (uA - vA) / vB
Q.append(mc(T, 2,
    r'在已補償摩擦的軌道上，小車 A（質量 0.60 kg）撞向靜止的小車 B。數據記錄器同時記錄了兩車的速度，所得的 $v$–$t$ 圖如下。B 的質量是多少？',
    r'On a friction-compensated track, trolley A (mass 0.60 kg) hits a stationary trolley B. A data logger records the velocities of both trolleys and gives the $v$–$t$ graph below. What is the mass of B?',
    '%s kg' % sf(mB), ['%s kg' % sf(mA * vB / (uA - vA)), '%s kg' % sf(mA * vA / vB), '%s kg' % sf(mA * uA / vB)],
    r'A 的動量改變 $=0.60\times(0.80-0.20)=0.36$ %s，等於 B 獲得的動量：$m_B\times0.40=0.36$，$m_B=%s$ kg。@1：比例倒轉；@2：只用了 A 碰撞後的動量；@3：忽略了 A 碰撞後仍有動量。' % (KMS, sf(mB)),
    r'Change in momentum of A $=0.60\times(0.80-0.20)=0.36$ %s, which equals the momentum gained by B: $m_B\times0.40=0.36$, $m_B=%s$ kg. @1: ratio inverted; @2: only the momentum of A after the collision used; @3: ignores that A still has momentum after the collision.' % (KMS, sf(mB)),
    **{'fig_' + L: graph(L, (1.0, 0.1), (0, 1.0, 0.1), LAB[L]['t'], LAB[L]['v'],
                         [([(0, 0.8), (0.4, 0.8), (0.5, 0.2), (1.0, 0.2)], 'A', (0.2, 0.8, 'above'), None),
                          ([(0, 0), (0.4, 0), (0.5, 0.4), (1.0, 0.4)], 'B', (0.8, 0.4, 'above'), 'very thick,dashed')],
                         ye=2, xe=2)
       for L in ('zh', 'en')}))

# C-MC6 易：滑板接球
M, m, uu = 45.0, 0.60, 12.0
v = m * uu / (M + m)
Q.append(mc(T, 1,
    r'一名學生站在靜止於光滑地面的滑板上，學生連滑板的總質量為 45 kg。他接住一個以 12 m s$^{-1}$ 水平飛來、質量 0.60 kg 的球。接球後學生（連滑板和球）的速率是多少？',
    r'A student stands on a skateboard at rest on smooth ground. The total mass of the student and the skateboard is 45 kg. He catches a ball of mass 0.60 kg moving horizontally at 12 m s$^{-1}$. What is the speed of the student (with the skateboard and the ball) after the catch?',
    U(v), [U(m * uu / M), U(2 * v), U(math.sqrt(m * uu ** 2 / (M + m)))],
    r'$0.60\times12=(45+0.60)v$，$v=%s$ %s。@1：漏了球接住後也一同運動；@2：誤以為球反彈（動量改變加倍）；@3：誤用動能守恆。' % (sf(v), MS),
    r'$0.60\times12=(45+0.60)v$, $v=%s$ %s. @1: ignores that the ball moves with the student after the catch; @2: treats the ball as rebounding (change in momentum doubled); @3: KE conservation wrongly used.' % (sf(v), MS)))

# C-MC7 易：膠泥塊垂直落在運動中的小車上
M, uu, m = 2.0, 1.5, 0.50
v = M * uu / (M + m)
Q.append(mc(T, 1,
    r'質量 2.0 kg 的小車在光滑水平軌道上以 1.5 m s$^{-1}$ 運動。一塊質量 0.50 kg 的膠泥從小車正上方很近的位置由靜止釋放，落在小車上並黏住。之後小車的速率是多少？',
    r'A trolley of mass 2.0 kg moves at 1.5 m s$^{-1}$ on a smooth horizontal track. A lump of plasticine of mass 0.50 kg is released from rest just above the trolley; it lands on the trolley and sticks. What is the speed of the trolley afterwards?',
    U(v), [U(uu), U(uu * (M + m) / M), U(uu * math.sqrt(M / (M + m)))],
    r'膠泥落下時水平動量為零，水平方向不受外力，水平動量守恆：$2.0\times1.5=(2.0+0.50)v$，$v=%s$ %s。@1：誤以為垂直落下的物體不影響速率；@2：比例倒轉；@3：誤用動能守恆。' % (sf(v), MS),
    r'The plasticine has no horizontal momentum, and there is no horizontal external force, so horizontal momentum is conserved: $2.0\times1.5=(2.0+0.50)v$, $v=%s$ %s. @1: an object falling vertically is wrongly assumed not to affect the speed; @2: ratio inverted; @3: KE conservation wrongly used.' % (sf(v), MS)))

# C-MC8 中：漏沙小車
Q.append(mc(T, 2,
    r'一輛載有沙的小車在光滑水平軌道上運動。車底有一個小孔，沙從孔中相對小車垂直地漏出。在沙漏出的過程中，小車的速率會怎樣？',
    r'A trolley carrying sand moves along a smooth horizontal track. Sand leaks out vertically (relative to the trolley) through a small hole in its base. How does the speed of the trolley change while the sand leaks out?',
    ('保持不變', 'It remains unchanged'),
    [('增加，因為小車的質量減少', 'It increases because the mass of the trolley decreases'),
     ('減少，因為漏出的沙帶走了動量', 'It decreases because the leaking sand carries momentum away'),
     ('先增加後減少', 'It increases first and then decreases')],
    r'沙漏出時與小車有相同的水平速度，小車與漏出的沙之間沒有水平作用力，所以小車的速率不變（漏出的沙帶走的動量正好是它本身的那一份）。@1：誤以為總動量全留給餘下的小車；@2：沙帶走自己的動量，但沒有對小車施水平力；@3：沒有根據。',
    r'The leaking sand has the same horizontal velocity as the trolley, so there is no horizontal force between the trolley and the sand; the speed of the trolley stays the same (the sand only carries away its own share of momentum). @1: the total momentum is wrongly assumed to stay with the remaining trolley; @2: the sand carries away its own momentum but exerts no horizontal force on the trolley; @3: no basis.'))

# C-MC9 難：彎軌滑下再黏合
m1, m2, h = 0.40, 1.20, 0.80
v0 = math.sqrt(2 * g * h)
v = m1 * v0 / (m1 + m2)
Q.append(mc(T, 3,
    r'如圖所示，木塊 X（質量 0.40 kg）在光滑彎軌上離水平面 0.80 m 的高度由靜止釋放，滑到光滑水平面後撞向靜止的木塊 Y（質量 1.20 kg），兩者黏在一起。碰撞後它們的速率是多少？' + GZ,
    r'As shown, block X (mass 0.40 kg) is released from rest on a smooth curved track at a height of 0.80 m above the horizontal surface. It slides onto the smooth horizontal surface and hits a stationary block Y (mass 1.20 kg); they stick together. What is their speed after the collision? ' + GE,
    U(v), [U(m1 * v0 / m2), U(m1 * math.sqrt(g * h) / (m1 + m2)), U(m1 * 2 * g * h / (m1 + m2))],
    r'機械能守恆：$v_0=\sqrt{2gh}=\sqrt{2(9.81)(0.80)}=%s$ %s。動量守恆：$0.40\times%s=1.60v$，$v=%s$ %s。@1：只用 Y 的質量；@2：誤用 $v_0=\sqrt{gh}$；@3：漏了開方。' % (sf(v0), MS, sf(v0), sf(v), MS),
    r'Conservation of mechanical energy: $v_0=\sqrt{2gh}=\sqrt{2(9.81)(0.80)}=%s$ %s. Conservation of momentum: $0.40\times%s=1.60v$, $v=%s$ %s. @1: mass of Y only used; @2: $v_0=\sqrt{gh}$ wrongly used; @3: square root omitted.' % (sf(v0), MS, sf(v0), sf(v), MS),
    **figs(ramp_fig, '0.80 m', 'X', 'Y')))

# C-MC10 難：交通意外重組
m1, m2, f, sd = 1200.0, 800.0, 1.2e4, 5.0
a = f / (m1 + m2)
vc = math.sqrt(2 * a * sd)
u1 = (m1 + m2) * vc / m1
aw = f / m1
vw = math.sqrt(2 * aw * sd)
Q.append(mc(T, 3,
    r'一輛質量 1200 kg 的汽車撞向一輛停定、質量 800 kg 的汽車，碰撞後兩車扣在一起，在水平路面上滑行 5.0 m 後停下。滑行時路面對兩車的總摩擦力為 $1.2\times10^{4}$ N（恆定）。碰撞前第一輛汽車的速率是多少？',
    r'A car of mass 1200 kg crashes into a stationary car of mass 800 kg. After the collision the two cars lock together and skid 5.0 m along a horizontal road before stopping. The total friction from the road on the cars during the skid is $1.2\times10^{4}$ N (constant). What was the speed of the first car before the collision?',
    U(u1), [U((m1 + m2) * vw / m1), U(vc), U((m1 + m2) * math.sqrt(a * sd) / m1)],
    r'滑行時 $a=\dfrac{1.2\times10^{4}}{2000}=%s$ %s；$v^2=2as$，$v=\sqrt{2(%s)(5.0)}=%s$ %s。動量守恆：$1200u=2000\times%s$，$u=%s$ %s。@1：減速度只用 1200 kg 計算；@2：忘記用動量守恆，把碰撞後速率當作答案；@3：誤用 $v^2=as$。' % (sf(a, 2), MS2, sf(a, 2), sf(vc), MS, sf(vc), sf(u1), MS),
    r'During the skid $a=\dfrac{1.2\times10^{4}}{2000}=%s$ %s; $v^2=2as$, $v=\sqrt{2(%s)(5.0)}=%s$ %s. Momentum conservation: $1200u=2000\times%s$, $u=%s$ %s. @1: deceleration found using 1200 kg only; @2: momentum conservation not applied (speed after the collision given); @3: $v^2=as$ wrongly used.' % (sf(a, 2), MS2, sf(a, 2), sf(vc), MS, sf(vc), sf(u1), MS)))

# C-MC11 易：相向黏合，方向
mP, uP, mQ, uQ = 1.5, 2.0, 1.0, -4.0
v = (mP * uP + mQ * uQ) / (mP + mQ)
vw = (mP * uP - mQ * uQ) / (mP + mQ)
Q.append(mc(T, 1,
    r'在光滑水平面上，小車 P（質量 1.5 kg）以 2.0 m s$^{-1}$ 向右運動，小車 Q（質量 1.0 kg）以 4.0 m s$^{-1}$ 向左運動。兩車正面相撞後黏在一起。碰撞後兩車的速度是多少？',
    r'On a smooth horizontal surface, trolley P (mass 1.5 kg) moves to the right at 2.0 m s$^{-1}$ and trolley Q (mass 1.0 kg) moves to the left at 4.0 m s$^{-1}$. They collide head-on and stick together. What is their velocity after the collision?',
    ('%s %s，向左' % (sf(-v, 2), MS), '%s %s to the left' % (sf(-v, 2), MS)),
    [('%s %s，向右' % (sf(-v, 2), MS), '%s %s to the right' % (sf(-v, 2), MS)),
     ('%s %s，向左' % (sf(vw, 2), MS), '%s %s to the left' % (sf(vw, 2), MS)),
     ('%s %s，向右' % (sf(vw, 2), MS), '%s %s to the right' % (sf(vw, 2), MS))],
    r'取向右為正：$1.5(2.0)+1.0(-4.0)=2.5v$，$v=%s$ %s，負號表示向左。@1：方向錯；@2、@3：忘記 Q 的速度要加負號。' % (sf(v, 2), MS),
    r'Taking rightwards as positive: $1.5(2.0)+1.0(-4.0)=2.5v$, $v=%s$ %s; the negative sign means to the left. @1: wrong direction; @2, @3: the negative sign of Q’s velocity is omitted.' % (sf(v, 2), MS),
    **{'fig_' + L: track(L, [cart(2.0, 1.4, 'P', vel=('2.0 ' + MS, 'r'), sub='1.5 kg'),
                             cart(6.0, 1.4, 'Q', vel=('4.0 ' + MS, 'l'), sub='1.0 kg')], 0, 8.0)
       for L in ('zh', 'en')}))

# C-MC12 中：光閘數據（不黏合）求 A 碰撞後速度
mA, mB, d = 0.50, 0.75, 0.050
tA, tB = 0.0250, 0.0400
uA, vB = d / tA, d / tB
vA = (mA * uA - mB * vB) / mA
Q.append(mc(T, 2,
    r'小車 A（質量 0.50 kg）及小車 B（質量 0.75 kg）頂部各裝有長 5.0 cm 的卡紙。A 在已補償摩擦的軌道上向右運動，其卡紙通過光閘 1 需時 0.0250 s，然後撞向靜止的 B。碰撞後 B 向右運動，其卡紙通過光閘 2 需時 0.0400 s。碰撞後 A 的速度是多少？',
    r'Trolleys A (mass 0.50 kg) and B (mass 0.75 kg) each carry a card of length 5.0 cm. A moves to the right on a friction-compensated track; its card takes 0.0250 s to pass light gate 1. A then hits the stationary B. After the collision B moves to the right and its card takes 0.0400 s to pass light gate 2. What is the velocity of A after the collision?',
    ('%s %s，向右' % (sf(vA), MS), '%s %s to the right' % (sf(vA), MS)),
    [('%s %s，向左' % (sf(vA), MS), '%s %s to the left' % (sf(vA), MS)),
     ('%s %s，向右' % (sf((mA * uA + mB * vB) / mA), MS), '%s %s to the right' % (sf((mA * uA + mB * vB) / mA), MS)),
     ('%s %s，向右' % (sf(vB), MS), '%s %s to the right' % (sf(vB), MS))],
    r'$u_A=\dfrac{0.050}{0.0250}=%s$ %s，$v_B=\dfrac{0.050}{0.0400}=%s$ %s。$0.50(%s)=0.50v_A+0.75(%s)$，$v_A=%s$ %s（正值，向右）。@1：方向錯；@2：把 B 的動量加上而不是減去；@3：誤以為兩車碰撞後速度相同。' % (sf(uA), MS, sf(vB), MS, sf(uA), sf(vB), sf(vA), MS),
    r'$u_A=\dfrac{0.050}{0.0250}=%s$ %s, $v_B=\dfrac{0.050}{0.0400}=%s$ %s. $0.50(%s)=0.50v_A+0.75(%s)$, $v_A=%s$ %s (positive: to the right). @1: wrong direction; @2: B’s momentum added instead of subtracted; @3: both trolleys wrongly assumed to have the same velocity afterwards.' % (sf(uA), MS, sf(vB), MS, sf(uA), sf(vB), sf(vA), MS)))

# C-MC13 中：磁鐵小車吸住迎面滾來的鋼球
M, uM, m, um = 0.60, 1.5, 0.20, -2.4
v = (M * uM + m * um) / (M + m)
Q.append(mc(T, 2,
    r'一輛前端裝有磁鐵、質量 0.60 kg 的小車在光滑水平軌道上以 1.5 m s$^{-1}$ 向東運動。一個質量 0.20 kg 的鋼球沿軌道以 2.4 m s$^{-1}$ 向西迎面滾來，被磁鐵吸住後與小車一同運動。之後小車的速率是多少？',
    r'A trolley of mass 0.60 kg with a magnet at its front moves east at 1.5 m s$^{-1}$ on a smooth horizontal track. A steel ball of mass 0.20 kg rolls west at 2.4 m s$^{-1}$ along the track towards it, is caught by the magnet and then moves with the trolley. What is the speed of the trolley afterwards?',
    U(v), [U((M * uM - m * um) / (M + m)), U((M * uM + m * um) / M), U(M * uM / (M + m))],
    r'取向東為正：$0.60(1.5)+0.20(-2.4)=0.80v$，$v=%s$ %s（向東）。@1：鋼球速度沒有加負號；@2：漏了鋼球之後一同運動；@3：漏了鋼球原有的動量。' % (sf(v), MS),
    r'Taking east as positive: $0.60(1.5)+0.20(-2.4)=0.80v$, $v=%s$ %s (east). @1: negative sign of the ball’s velocity omitted; @2: ignores that the ball moves with the trolley afterwards; @3: initial momentum of the ball ignored.' % (sf(v), MS)))

# C-MC14 難：彈簧緩衝 v–t 圖（兩線相交）求 mB
mA = 0.80
mB = mA * (1.2 - (-0.4)) / 0.8
Q.append(mc(T, 3,
    r'小車 A（質量 0.80 kg）前端裝有輕彈簧，在光滑軌道上撞向靜止的小車 B。數據記錄器記錄了兩車的速度，所得的 $v$–$t$ 圖如下（取 A 原來的運動方向為正）。B 的質量是多少？',
    r'Trolley A (mass 0.80 kg) has a light spring fixed to its front and hits a stationary trolley B on a smooth track. A data logger records the velocities of both trolleys and gives the $v$–$t$ graph below (the original direction of motion of A is taken as positive). What is the mass of B?',
    '%s kg' % sf(mB), ['%s kg' % sf(mA * 0.8 / 0.8), '%s kg' % sf(mA * 1.2 / 0.4), '%s kg' % sf(mA * 1.2 / 0.8)],
    r'A 的速度由 $+1.2$ 變為 $-0.4$ %s，動量改變 $=0.80(-0.4-1.2)=-1.28$ %s；B 獲得 $+1.28$ %s：$m_B(0.8)=1.28$，$m_B=%s$ kg（亦可用兩線交點：$0.80(1.2)=(0.80+m_B)(0.4)$）。@1：忽略 A 末速度的負號；@2：在交點只計 B 的動量；@3：漏了 A 碰撞後的動量。' % (MS, KMS, KMS, sf(mB)),
    r'The velocity of A changes from $+1.2$ to $-0.4$ %s, so its change in momentum $=0.80(-0.4-1.2)=-1.28$ %s; B gains $+1.28$ %s: $m_B(0.8)=1.28$, $m_B=%s$ kg (or use the intersection: $0.80(1.2)=(0.80+m_B)(0.4)$). @1: negative sign of A’s final velocity ignored; @2: only B’s momentum counted at the intersection; @3: A’s momentum after the collision ignored.' % (MS, KMS, KMS, sf(mB)),
    **{'fig_' + L: graph(L, (1.0, 0.1), (-0.6, 1.4, 0.2), LAB[L]['t'], LAB[L]['v'],
                         [([(0, 1.2), (0.3, 1.2), (0.7, -0.4), (1.0, -0.4)], 'A', (0.15, 1.2, 'above'), None),
                          ([(0, 0), (0.3, 0), (0.7, 0.8), (1.0, 0.8)], 'B', (0.88, 0.8, 'above'), 'very thick,dashed')],
                         xe=2)
       for L in ('zh', 'en')}))
assert abs(mB - 1.6) < 1e-9

# C-MC15 中：位置–時間圖（運動感應器）求 mB
mA = 0.40
uA, vC = 0.60, 0.20
mB = mA * (uA - vC) / vC
Q.append(mc(T, 2,
    r'運動感應器記錄了小車 A（質量 0.40 kg）的位置，所得的位置–時間圖如下。A 在 $t=1.0$ s 時撞向一輛靜止的小車 B，兩車黏在一起。B 的質量是多少？',
    r'A motion sensor records the position of trolley A (mass 0.40 kg) and gives the position–time graph below. At $t=1.0$ s, A hits a stationary trolley B and they stick together. What is the mass of B?',
    '%s kg' % sf(mB), ['%s kg' % sf(mA * uA / vC), '%s kg' % sf(mA * vC / (uA - vC)), '%s kg' % sf(mA * (uA - vC) / uA)],
    r'圖的斜率是速度：碰撞前 $u=\dfrac{0.60}{1.0}=0.60$ %s，碰撞後 $v=\dfrac{0.80-0.60}{1.0}=0.20$ %s。$0.40(0.60)=(0.40+m_B)(0.20)$，$m_B=%s$ kg。@1：未減去 A 的質量；@2：比例倒轉；@3：以碰撞前速度作分母。' % (MS, MS, sf(mB)),
    r'The slope gives the velocity: before $u=\dfrac{0.60}{1.0}=0.60$ %s, after $v=\dfrac{0.80-0.60}{1.0}=0.20$ %s. $0.40(0.60)=(0.40+m_B)(0.20)$, $m_B=%s$ kg. @1: mass of A not subtracted; @2: ratio inverted; @3: initial velocity used as the denominator.' % (MS, MS, sf(mB)),
    **{'fig_' + L: graph(L, (2.0, 0.2), (0, 1.0, 0.1), LAB[L]['t'], LAB[L]['x'],
                         [([(0, 0), (1.0, 0.6), (2.0, 0.8)], None, None, None)], xe=2, ye=2)
       for L in ('zh', 'en')}))

# C-MC16 中：判斷（p–t 圖的意義）
Q.append(mc(T, 2,
    r'兩輛小車 A 和 B 在光滑水平軌道上碰撞。數據記錄器記錄了碰撞期間兩車各自的動量隨時間的變化。下列哪些描述正確？\\(1) 在碰撞期間任何時刻，兩車動量之和不變。\\(2) A 的動量–時間線圖的斜率等於 A 所受的力。\\(3) 在碰撞期間任何時刻，A 對 B 的力與 B 對 A 的力大小相等、方向相反。',
    r'Two trolleys A and B collide on a smooth horizontal track. A data logger records how the momentum of each trolley varies with time during the collision. Which of the following statements are correct?\\(1) At any instant during the collision, the sum of the momenta of the two trolleys is constant.\\(2) The slope of the momentum–time graph of A equals the force acting on A.\\(3) At any instant during the collision, the force of A on B and the force of B on A are equal in magnitude and opposite in direction.',
    st('123'), [st('12'), st('13'), st('3')],
    r'(1) 沒有外力，總動量守恆。(2) $F=\dfrac{\Delta p}{\Delta t}$，所以 $p$–$t$ 圖的斜率是力。(3) 牛頓第三定律：作用力與反作用力大小相等、方向相反。三項都正確。',
    r'(1) No external force, so the total momentum is conserved. (2) $F=\dfrac{\Delta p}{\Delta t}$, so the slope of a $p$–$t$ graph is the force. (3) Newton’s third law: action and reaction are equal in magnitude and opposite in direction. All three are correct.'))

# C-MC17 難：連續兩次黏合碰撞
mA, mB, mC, uA = 2.0, 1.0, 1.0, 2.4
v1 = mA * uA / (mA + mB)
v2 = mA * uA / (mA + mB + mC)
K0 = 0.5 * mA * uA ** 2
K1 = 0.5 * (mA + mB) * v1 ** 2
K2 = 0.5 * (mA + mB + mC) * v2 ** 2
assert (K0 - K1) > (K1 - K2)
Q.append(mc(T, 3,
    r'在光滑水平軌道上，小車 A（2.0 kg）以 2.4 m s$^{-1}$ 撞向靜止的小車 B（1.0 kg），兩車黏在一起；它們之後再撞向靜止的小車 C（1.0 kg），三車黏在一起。下列哪些描述正確？\\(1) 三車最後的速率是 %s m s$^{-1}$。\\(2) 若 A 先撞 C 再撞 B（每次都黏合），三車最後的速率不變。\\(3) 第二次碰撞損失的動能比第一次碰撞的多。' % sf(v2, 2),
    r'On a smooth horizontal track, trolley A (2.0 kg) moving at 2.4 m s$^{-1}$ hits a stationary trolley B (1.0 kg) and they stick together; they then hit a stationary trolley C (1.0 kg) and all three stick together. Which of the following statements are correct?\\(1) The final speed of the three trolleys is %s m s$^{-1}$.\\(2) If A hit C first and then B (sticking each time), the final speed would be the same.\\(3) More kinetic energy is lost in the second collision than in the first.' % sf(v2, 2),
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 總動量 $2.0\times2.4=4.0v$，$v=%s$ %s。(2) 最後三車一同運動，只由總動量和總質量決定，與次序無關。(3) 錯：第一次後 $v_1=%s$ %s，動能由 %s J 減至 %s J（損失 %s J）；第二次減至 %s J（損失 %s J），第一次損失較多。' % (sf(v2, 2), MS, sf(v1, 2), MS, sf(K0, 3), sf(K1, 3), sf(K0 - K1, 3), sf(K2, 3), sf(K1 - K2, 3)),
    r'(1) Total momentum $2.0\times2.4=4.0v$, $v=%s$ %s. (2) The final common velocity depends only on the total momentum and total mass, not on the order. (3) Wrong: after the first collision $v_1=%s$ %s and the KE drops from %s J to %s J (loss %s J); the second collision brings it to %s J (loss %s J), so more is lost in the first.' % (sf(v2, 2), MS, sf(v1, 2), MS, sf(K0, 3), sf(K1, 3), sf(K0 - K1, 3), sf(K2, 3), sf(K1 - K2, 3))))

# ---------------- 動量守恆 cons：SQ 10 ----------------
T = 'cons'

# C-SQ1 中：光閘實驗驗證動量守恆
mA, mB, d, t1, t2 = 0.60, 0.60, 0.100, 0.0800, 0.165
u = d / t1
v = d / t2
p0, p1 = mA * u, (mA + mB) * v
pc = (p0 - p1) / p0 * 100
Q.append(sq(T, 2,
    r'學生用下圖的裝置研究動量守恆。小車 A（質量 0.60 kg）頂部裝有長 10.0 cm 的卡紙。A 被輕推後通過光閘 1，撞向靜止的小車 B（質量 0.60 kg），兩車以魔術貼黏在一起，再一同通過光閘 2。計時器記錄卡紙通過光閘 1 及光閘 2 的時間分別為 0.0800 s 及 0.165 s。',
    r'Students use the set-up below to study conservation of momentum. Trolley A (mass 0.60 kg) carries a card of length 10.0 cm. A is given a gentle push, passes light gate 1 and hits a stationary trolley B (mass 0.60 kg). The trolleys stick together with Velcro and pass light gate 2 together. The timer records that the card takes 0.0800 s to pass light gate 1 and 0.165 s to pass light gate 2.',
    [P(2, 3, r'實驗前，學生把軌道一端稍為墊高。解釋這樣做的原因，並說明怎樣檢查已調整妥當。',
       r'Before the experiment, the students raise one end of the track slightly. Explain the purpose of this and state how to check that it has been adjusted properly.',
       r'使小車重量沿軌道的分量抵消摩擦，令小車不受淨外力（摩擦補償） \quad 1\\輕推小車後，卡紙通過兩個光閘的時間相同（小車勻速運動） \quad 1',
       r'The component of the trolley’s weight along the track balances friction, so there is no net external force (friction-compensated) \quad 1\\After a gentle push, the card takes the same time to pass both light gates (the trolley moves at constant velocity) \quad 1',
       '1+1'),
     P(3, 4, r'計算碰撞前及碰撞後兩車的總動量。',
       r'Calculate the total momentum of the trolleys before and after the collision.',
       r'$u=\dfrac{0.100}{0.0800}=%s$ %s，$v=\dfrac{0.100}{0.165}=%s$ %s \quad 1M\\碰撞前：$0.60\times%s=%s$ %s \quad 1A\\碰撞後：$1.20\times%s=%s$ %s \quad 1A' % (sf(u), MS, sf(v), MS, sf(u), sf(p0), KMS, sf(v), sf(p1), KMS),
       r'$u=\dfrac{0.100}{0.0800}=%s$ %s, $v=\dfrac{0.100}{0.165}=%s$ %s \quad 1M\\Before: $0.60\times%s=%s$ %s \quad 1A\\After: $1.20\times%s=%s$ %s \quad 1A' % (sf(u), MS, sf(v), MS, sf(u), sf(p0), KMS, sf(v), sf(p1), KMS),
       '1M+2A'),
     P(2, 3, r'結果是否支持動量守恆？試說明碰撞後總動量略小的一個可能原因。',
       r'Do the results support conservation of momentum? Suggest one possible reason why the total momentum after the collision is slightly smaller.',
       r'支持：兩者相差只約 %s%%，在實驗誤差之內 \quad 1\\摩擦未完全補償／空氣阻力，令小車在兩光閘之間減速 \quad 1' % sf(pc, 2),
       r'Yes: they differ by only about %s%%, within experimental error \quad 1\\Friction not fully compensated / air resistance slows the trolleys between the gates \quad 1' % sf(pc, 2),
       '1+1')],
    **{'fig_' + L: track(L, [cart(0.9, 1.4, 'A', card=True, sub='0.60 kg'), cart(5.2, 1.4, 'B', sub='0.60 kg')],
                         0, 9.4, gates=[(2.4, gl(L, 1)), (8.2, gl(L, 2))]) for L in ('zh', 'en')}))

# C-SQ2 易：v–t 圖（黏合）
mA, mB, uA, vC = 0.40, 0.60, 1.00, 0.40
dt = 0.10
FB = mB * vC / dt
Q.append(sq(T, 1,
    r'小車 A（質量 0.40 kg）在已補償摩擦的軌道上撞向靜止的小車 B（質量 0.60 kg），碰撞後兩車黏在一起。數據記錄器記錄了兩車的速度，所得的 $v$–$t$ 圖如下。',
    r'Trolley A (mass 0.40 kg) on a friction-compensated track hits a stationary trolley B (mass 0.60 kg) and they stick together. A data logger records the velocities of both trolleys and gives the $v$–$t$ graph below.',
    [P(2, 3, r'計算碰撞前及碰撞後兩車的總動量。', r'Calculate the total momentum of the trolleys before and after the collision.',
       r'碰撞前：$0.40\times1.00=0.400$ %s \quad 1A\\碰撞後：$(0.40+0.60)\times0.40=0.400$ %s \quad 1A' % (KMS, KMS),
       r'Before: $0.40\times1.00=0.400$ %s \quad 1A\\After: $(0.40+0.60)\times0.40=0.400$ %s \quad 1A' % (KMS, KMS), '2A'),
     P(1, 2, r'(a) 的結果說明了甚麼？', r'What does the result of (a) show?',
       r'總動量守恆（碰撞前後總動量相同） \quad 1', r'Total momentum is conserved (same before and after the collision) \quad 1', '1'),
     P(2, 3, r'由圖找出碰撞所需的時間，並計算碰撞期間 A 對 B 的平均力。',
       r'From the graph, find the duration of the collision and calculate the average force exerted by A on B during the collision.',
       r'碰撞時間 $=0.40-0.30=0.10$ s \quad 1A\\$F=\dfrac{\Delta p}{\Delta t}=\dfrac{0.60\times0.40}{0.10}=%s$ N \quad 1A' % sf(FB, 2),
       r'Duration $=0.40-0.30=0.10$ s \quad 1A\\$F=\dfrac{\Delta p}{\Delta t}=\dfrac{0.60\times0.40}{0.10}=%s$ N \quad 1A' % sf(FB, 2), '2A')],
    **{'fig_' + L: graph(L, (0.8, 0.1), (0, 1.2, 0.1), LAB[L]['t'], LAB[L]['v'],
                         [([(0, 1.0), (0.3, 1.0), (0.4, 0.4), (0.8, 0.4)], 'A', (0.15, 1.0, 'above'), None),
                          ([(0, 0), (0.3, 0), (0.4, 0.4), (0.8, 0.4)], 'B', (0.15, 0.0, 'above'), 'very thick,dashed')],
                         xe=2, ye=2, notes=[(0.62, 0.4, 'A, B', 'above')]) for L in ('zh', 'en')}))

# C-SQ3 難：衝擊擺
m, M, h = 0.012, 1.50, 0.18
v = math.sqrt(2 * g * h)
u = (m + M) * v / m
frac = (1 - m / (m + M)) * 100
Q.append(sq(T, 3,
    r'一粒質量 12 g 的子彈水平射入一塊用兩條輕繩懸掛、質量 1.50 kg 的靜止木塊，並留在木塊內。木塊（連子彈）隨即擺起，最高點比原來位置高 0.18 m（見下圖）。' + GZ,
    r'A bullet of mass 12 g is fired horizontally into a stationary wooden block of mass 1.50 kg hung by two light strings, and stays inside the block. The block (with the bullet) then swings up to a highest point 0.18 m above its original position (see the figure). ' + GE,
    [P(2, 3, r'求木塊（連子彈）在子彈射入後瞬間的速率。', r'Find the speed of the block (with the bullet) just after the bullet enters it.',
       r'$\frac{1}{2}(m+M)v^2=(m+M)gh$ \quad 1M\\$v=\sqrt{2(9.81)(0.18)}=%s$ %s \quad 1A' % (sf(v), MS),
       r'$\frac{1}{2}(m+M)v^2=(m+M)gh$ \quad 1M\\$v=\sqrt{2(9.81)(0.18)}=%s$ %s \quad 1A' % (sf(v), MS), '1M+1A'),
     P(2, 3, r'求子彈射入木塊前的速率。', r'Find the speed of the bullet before it enters the block.',
       r'$0.012u=(0.012+1.50)(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(v), sf(u), MS),
       r'$0.012u=(0.012+1.50)(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(v), sf(u), MS), '1M+1A'),
     P(2, 3, r'子彈原有的動能有多少百分比在射入過程中轉為其他形式？', r'What percentage of the bullet’s initial kinetic energy is converted into other forms when it enters the block?',
       r'動能比 $=\dfrac{\frac{1}{2}(1.512)v^2}{\frac{1}{2}(0.012)u^2}=\dfrac{0.012}{1.512}$ \quad 1M\\轉為其他形式的百分比 $=%s\%%$ \quad 1A' % sf(frac),
       r'KE ratio $=\dfrac{\frac{1}{2}(1.512)v^2}{\frac{1}{2}(0.012)u^2}=\dfrac{0.012}{1.512}$ \quad 1M\\Percentage converted $=%s\%%$ \quad 1A' % sf(frac), '1M+1A'),
     P(1, 2, r'解釋為何不能直接用「子彈的動能 = 木塊上升所得的勢能」求子彈的速率。',
       r'Explain why the bullet’s speed cannot be found directly by equating its kinetic energy to the potential energy gained by the block.',
       r'子彈射入木塊是非彈性碰撞，大部分動能轉為內能（熱）及聲能，機械能不守恆 \quad 1',
       r'The bullet entering the block is an inelastic collision; most KE becomes internal energy (heat) and sound, so mechanical energy is not conserved \quad 1', '1')],
    **figs(pend_fig, '0.18 m', '', '1.50 kg')))

# C-SQ4 中：火車卡接合後煞停
mX, mY, uX, sd = 1.5e4, 1.0e4, 2.4, 18.0
v = mX * uX / (mX + mY)
a = v ** 2 / (2 * sd)
Fb = (mX + mY) * a
Q.append(sq(T, 2,
    r'在水平路軌上，質量 $1.5\times10^{4}$ kg 的火車卡 X 以 2.4 m s$^{-1}$ 撞向靜止、質量 $1.0\times10^{4}$ kg 的火車卡 Y，兩卡扣在一起。之後兩卡以均勻減速度煞停，煞停距離為 18 m。（忽略碰撞期間路軌的摩擦。）',
    r'On a horizontal railway track, wagon X of mass $1.5\times10^{4}$ kg moving at 2.4 m s$^{-1}$ hits a stationary wagon Y of mass $1.0\times10^{4}$ kg and the two couple together. They are then brought to rest with uniform deceleration over a distance of 18 m. (Neglect friction from the track during the collision.)',
    [P(2, 3, r'求兩卡扣在一起後瞬間的速率。', r'Find the speed of the wagons just after they couple together.',
       r'$(1.5\times10^{4})(2.4)=(2.5\times10^{4})v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS),
       r'$(1.5\times10^{4})(2.4)=(2.5\times10^{4})v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS), '1M+1A'),
     P(2, 3, r'求兩卡的減速度。', r'Find the deceleration of the wagons.',
       r'$0=%s^2-2a(18)$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(v), sf(a), MS2),
       r'$0=%s^2-2a(18)$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(v), sf(a), MS2), '1M+1A'),
     P(1, 2, r'求煞停期間作用於兩卡的平均阻力。', r'Find the average resistive force on the wagons while they are being stopped.',
       r'$F=ma=(2.5\times10^{4})(%s)=%s$ N \quad 1A' % (sf(a), sf(Fb)),
       r'$F=ma=(2.5\times10^{4})(%s)=%s$ N \quad 1A' % (sf(a), sf(Fb)), '1A')],
    **{'fig_' + L: track(L, [cart(2.0, 2.2, 'X', vel=('2.4 ' + MS, 'r'), sub=r'$1.5\times10^{4}$ kg'),
                             cart(6.0, 2.2, 'Y', sub=r'$1.0\times10^{4}$ kg')], 0, 8.0) for L in ('zh', 'en')}))

# C-SQ5 中：溜冰者拉住對方後滑行
mA, mB, uA, f = 60.0, 40.0, 4.0, 25.0
v = mA * uA / (mA + mB)
a = f / (mA + mB)
tt = v / a
Q.append(sq(T, 2,
    r'溜冰者甲（60 kg）以 4.0 m s$^{-1}$ 滑向靜止的溜冰者乙（40 kg），並拉住乙，兩人之後一同滑行。一同滑行時，冰面對兩人的總摩擦力為 25 N（恆定）。',
    r'Skater P (60 kg) glides at 4.0 m s$^{-1}$ towards a stationary skater Q (40 kg) and grabs Q; the two then glide together. While they glide together, the total friction from the ice on them is 25 N (constant).',
    [P(2, 3, r'求兩人一同滑行時的初速率。', r'Find the initial speed of the two skaters when they glide together.',
       r'$60(4.0)=(60+40)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS),
       r'$60(4.0)=(60+40)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS), '1M+1A'),
     P(2, 3, r'求兩人由開始一同滑行至停下所需的時間。', r'Find the time taken for the two skaters to stop after they start gliding together.',
       r'$a=\dfrac{25}{100}=%s$ %s \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(a, 2), MS2, sf(v, 2), sf(a, 2), sf(tt, 2)),
       r'$a=\dfrac{25}{100}=%s$ %s \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(a, 2), MS2, sf(v, 2), sf(a, 2), sf(tt, 2)), '1M+1A'),
     P(1, 2, r'兩人一同滑行時，總動量不斷減少。這是否違反動量守恆定律？解釋你的答案。',
       r'While the skaters glide together, their total momentum keeps decreasing. Does this violate the law of conservation of momentum? Explain.',
       r'不違反：摩擦力是外力，動量守恆只適用於不受淨外力的系統 \quad 1',
       r'No: friction is an external force, and conservation of momentum applies only when no net external force acts \quad 1', '1')]))

# C-SQ6 易：包裹垂直落在小車上
M, uu, m = 4.0, 2.5, 1.0
v = M * uu / (M + m)
K0, K1 = 0.5 * M * uu ** 2, 0.5 * (M + m) * v ** 2
Q.append(sq(T, 1,
    r'質量 4.0 kg 的小車在光滑水平面上以 2.5 m s$^{-1}$ 向右運動。一個質量 1.0 kg 的包裹從小車正上方很近的位置由靜止釋放，落在小車上並與小車一同運動。',
    r'A trolley of mass 4.0 kg moves to the right at 2.5 m s$^{-1}$ on a smooth horizontal surface. A parcel of mass 1.0 kg is released from rest just above the trolley; it lands on the trolley and moves with it.',
    [P(1, 2, r'解釋為何小車與包裹在水平方向的總動量守恆。', r'Explain why the total horizontal momentum of the trolley and the parcel is conserved.',
       r'水平方向沒有外力（重力和法向反作用力都是垂直的） \quad 1', r'There is no horizontal external force (weight and normal reaction are vertical) \quad 1', '1'),
     P(2, 3, r'求包裹落在小車上後小車的速率。', r'Find the speed of the trolley after the parcel lands on it.',
       r'$4.0(2.5)+1.0(0)=5.0v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS),
       r'$4.0(2.5)+1.0(0)=5.0v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS), '1M+1A'),
     P(2, 3, r'計算過程中（水平運動的）動能的損失。', r'Calculate the loss in kinetic energy (of the horizontal motion) in the process.',
       r'前：$\frac{1}{2}(4.0)(2.5)^2=%s$ J；後：$\frac{1}{2}(5.0)(%s)^2=%s$ J \quad 1M\\損失 $=%s$ J \quad 1A' % (sf(K0), sf(v, 2), sf(K1), sf(K0 - K1, 2)),
       r'Before: $\frac{1}{2}(4.0)(2.5)^2=%s$ J; after: $\frac{1}{2}(5.0)(%s)^2=%s$ J \quad 1M\\Loss $=%s$ J \quad 1A' % (sf(K0), sf(v, 2), sf(K1), sf(K0 - K1, 2)), '1M+1A'),
     P(1, 2, r'損失的動能變成了甚麼？', r'What has the lost kinetic energy become?',
       r'內能（熱）及聲能（包裹與小車之間的摩擦及撞擊） \quad 1', r'Internal energy (heat) and sound (friction and impact between parcel and trolley) \quad 1', '1')],
    **{'fig_' + L: track(L, [cart(2.5, 2.0, '4.0 kg', vel=('2.5 ' + MS, 'r'))], 0, 6.0,
                         extra=r'\draw[thick,fill=gray!30] (3.4,2.3) rectangle (4.5,2.85); \node[font=\footnotesize] at (3.95,2.575) {1.0 kg};'
                         r'\draw[thick,dashed,%s] (3.95,2.25) -- (3.95,1.75);' % ARR) for L in ('zh', 'en')}))

# C-SQ7 難：交通意外重組（附車速限制）
mP, mQ, f, sd = 1500.0, 2500.0, 2.4e4, 4.5
a = f / (mP + mQ)
vc = math.sqrt(2 * a * sd)
uP = (mP + mQ) * vc / mP
kmh = uP * 3.6
Q.append(sq(T, 3,
    r'一輛質量 1500 kg 的私家車 P 撞向一輛在交通燈前停定、質量 2500 kg 的客貨車 Q。碰撞後兩車扣在一起，沿水平路面滑行 4.5 m 後停下。警方估計滑行時路面對兩車的總摩擦力為 $2.4\times10^{4}$ N（恆定）。該路段的車速限制為 50 km h$^{-1}$。',
    r'A car P of mass 1500 kg crashes into a van Q of mass 2500 kg which is stationary at a traffic light. After the collision the two vehicles lock together and skid 4.5 m along a horizontal road before stopping. The police estimate that the total friction from the road on the vehicles during the skid is $2.4\times10^{4}$ N (constant). The speed limit of the road is 50 km h$^{-1}$.',
    [P(1, 2, r'求兩車滑行時的減速度。', r'Find the deceleration of the vehicles during the skid.',
       r'$a=\dfrac{2.4\times10^{4}}{4000}=%s$ %s \quad 1A' % (sf(a, 2), MS2),
       r'$a=\dfrac{2.4\times10^{4}}{4000}=%s$ %s \quad 1A' % (sf(a, 2), MS2), '1A'),
     P(2, 3, r'求兩車在碰撞後瞬間的速率。', r'Find the speed of the vehicles just after the collision.',
       r'$0=v^2-2(%s)(4.5)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(a, 2), sf(vc), MS),
       r'$0=v^2-2(%s)(4.5)$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(a, 2), sf(vc), MS), '1M+1A'),
     P(2, 3, r'求 P 在碰撞前的速率。', r'Find the speed of P before the collision.',
       r'$1500u=4000(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vc), sf(uP), MS),
       r'$1500u=4000(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vc), sf(uP), MS), '1M+1A'),
     P(1, 2, r'P 在碰撞前有否超速？試以計算支持你的答案。', r'Was P speeding before the collision? Support your answer with a calculation.',
       r'$%s\times3.6=%s$ km h$^{-1}>50$ km h$^{-1}$，有超速 \quad 1' % (sf(uP), sf(kmh)),
       r'$%s\times3.6=%s$ km h$^{-1}>50$ km h$^{-1}$, so P was speeding \quad 1' % (sf(uP), sf(kmh)), '1')]))

# C-SQ8 中：運動感應器數據表
mA = 0.60
ts = [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2]
xs = [0.10, 0.26, 0.42, 0.58, 0.62, 0.66, 0.70]
uA = (xs[3] - xs[0]) / 0.6
vC = (xs[6] - xs[3]) / 0.6
mB = mA * (uA - vC) / vC
v2 = mA * uA / (mA + mB + 0.60)
Q.append(sq(T, 2,
    r'運動感應器每隔 0.2 s 記錄小車 A（質量 0.60 kg）的位置，結果如下表。A 在 $t=0.6$ s 時撞向一輛靜止的小車 B，兩車黏在一起。軌道已補償摩擦。',
    r'A motion sensor records the position of trolley A (mass 0.60 kg) every 0.2 s, as shown in the table. At $t=0.6$ s, A hits a stationary trolley B and they stick together. The track is friction-compensated.',
    [P(2, 3, r'由表中數據求 A 在碰撞前的速率及兩車在碰撞後的速率。', r'Use the data to find the speed of A before the collision and the speed of the trolleys after the collision.',
       r'碰撞前：$\dfrac{0.58-0.10}{0.6}=%s$ %s \quad 1A\\碰撞後：$\dfrac{0.70-0.58}{0.6}=%s$ %s \quad 1A' % (sf(uA, 2), MS, sf(vC, 2), MS),
       r'Before: $\dfrac{0.58-0.10}{0.6}=%s$ %s \quad 1A\\After: $\dfrac{0.70-0.58}{0.6}=%s$ %s \quad 1A' % (sf(uA, 2), MS, sf(vC, 2), MS), '2A'),
     P(2, 3, r'求 B 的質量。', r'Find the mass of B.',
       r'$0.60(%s)=(0.60+m_B)(%s)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % (sf(uA, 2), sf(vC, 2), sf(mB, 2)),
       r'$0.60(%s)=(0.60+m_B)(%s)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % (sf(uA, 2), sf(vC, 2), sf(mB, 2)), '1M+1A'),
     P(2, 3, r'若在 B 上加放 0.60 kg 的砝碼，再以相同速率讓 A 撞向 B（兩車黏合），預測碰撞後的速率。',
       r'A 0.60 kg mass is placed on B and A hits B at the same speed as before (the trolleys stick together). Predict the speed after the collision.',
       r'$0.60(%s)=(0.60+%s+0.60)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(uA, 2), sf(mB, 2), sf(v2), MS),
       r'$0.60(%s)=(0.60+%s+0.60)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(uA, 2), sf(mB, 2), sf(v2), MS), '1M+1A')],
    **{'fig_' + L: table([((r'$t$ / s'), ['%.1f' % t for t in ts]),
                          ((r'A 的位置 / m' if L == 'zh' else r'position of A / m'), ['%.2f' % x for x in xs])],
                         cw=1.05, hw=3.0) for L in ('zh', 'en')}))

# C-SQ9 中：跳上滑板
m, M, uu, tt = 50.0, 2.5, 3.0, 0.30
v = m * uu / (m + M)
Fav = M * v / tt
v3 = (m * uu - M * 1.0) / (m + M)
Q.append(sq(T, 2,
    r'一名質量 50 kg 的學生以 3.0 m s$^{-1}$ 水平跑動，然後跳上一塊靜止在光滑地面、質量 2.5 kg 的滑板，與滑板一同前進。',
    r'A student of mass 50 kg runs horizontally at 3.0 m s$^{-1}$ and jumps onto a skateboard of mass 2.5 kg at rest on smooth ground. The student and the skateboard then move off together.',
    [P(2, 3, r'求學生與滑板一同前進的速率。', r'Find the speed at which the student and the skateboard move off together.',
       r'$50(3.0)=(50+2.5)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS), r'$50(3.0)=(50+2.5)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS), '1M+1A'),
     P(2, 3, r'滑板由靜止加速至 (a) 的速率需時 0.30 s。求學生對滑板的平均水平力。',
       r'The skateboard takes 0.30 s to speed up from rest to the speed in (a). Find the average horizontal force exerted by the student on the skateboard.',
       r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{2.5(%s)}{0.30}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(v), sf(Fav)),
       r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{2.5(%s)}{0.30}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(v), sf(Fav)), '1M+1A'),
     P(2, 3, r'若滑板原本以 1.0 m s$^{-1}$ 迎面駛向學生，學生以同樣速率跳上滑板，求兩者一同運動的速度。',
       r'If the skateboard were initially moving towards the student at 1.0 m s$^{-1}$ and the student jumped on at the same speed, find their common velocity.',
       r'$50(3.0)+2.5(-1.0)=52.5v$ \quad 1M\\$v=%s$ %s，沿學生原來的方向 \quad 1A' % (sf(v3), MS),
       r'$50(3.0)+2.5(-1.0)=52.5v$ \quad 1M\\$v=%s$ %s, in the student’s original direction \quad 1A' % (sf(v3), MS), '1M+1A')]))

# C-SQ10 易：膠泥射入小車後小車上斜坡
m, M, uu = 0.10, 0.90, 8.0
v = m * uu / (m + M)
hh = v ** 2 / (2 * g)
Q.append(sq(T, 1,
    r'一團質量 0.10 kg 的膠泥以 8.0 m s$^{-1}$ 水平撞向一輛靜止在光滑水平軌道上、質量 0.90 kg 的小車，並黏在車上。小車其後駛上一段光滑斜坡（見下圖）。' + GZ,
    r'A lump of plasticine of mass 0.10 kg moving horizontally at 8.0 m s$^{-1}$ hits a stationary trolley of mass 0.90 kg on a smooth horizontal track and sticks to it. The trolley then runs up a smooth slope (see the figure). ' + GE,
    [P(2, 3, r'求小車（連膠泥）在碰撞後的速率。', r'Find the speed of the trolley (with the plasticine) after the collision.',
       r'$0.10(8.0)=(0.10+0.90)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS), r'$0.10(8.0)=(0.10+0.90)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS), '1M+1A'),
     P(2, 3, r'求小車在斜坡上可升到的最大高度。', r'Find the maximum height the trolley can reach on the slope.',
       r'$\frac{1}{2}mv^2=mgh$，$h=\dfrac{%s^2}{2(9.81)}$ \quad 1M\\$h=%s$ m \quad 1A' % (sf(v, 2), sf(hh)),
       r'$\frac{1}{2}mv^2=mgh$, $h=\dfrac{%s^2}{2(9.81)}$ \quad 1M\\$h=%s$ m \quad 1A' % (sf(v, 2), sf(hh)), '1M+1A'),
     P(1, 2, r'寫出小車駛上斜坡時的能量轉換。', r'State the energy conversion as the trolley runs up the slope.',
       r'動能轉為重力勢能 \quad 1', r'Kinetic energy is converted into gravitational potential energy \quad 1', '1')],
    **{'fig_' + L: track(L, [cart(4.0, 1.4, '0.90 kg')], 0, 6.2,
                         extra=r'\fill (1.2,0.55) circle (0.16); \node[left,font=\footnotesize] at (1.0,0.55) {0.10 kg};'
                         r'\draw[very thick,%s] (1.5,0.55) -- (2.6,0.55); \node[above] at (2.05,0.6) {8.0 %s};' % (ARR, MS) +
                         r'\draw[thick,fill=gray!12] (6.2,0) -- (9.2,1.6) -- (9.2,0) -- cycle;') for L in ('zh', 'en')}))

# ---------------- 動量守恆 cons：S 7 ----------------
# C-S1 易：光閘求 mB
mA, d, t1, t2 = 0.30, 0.040, 0.0200, 0.0500
u, v = d / t1, d / t2
mB = mA * (u - v) / v
Q.append(s(T, 1, 2, 3,
    r'小車 A（質量 0.30 kg）頂部裝有長 4.0 cm 的卡紙，卡紙通過光閘 1 需時 0.0200 s。A 隨後撞向靜止的小車 B 並黏在一起，卡紙通過光閘 2 需時 0.0500 s。軌道已補償摩擦。求 B 的質量。',
    r'Trolley A (mass 0.30 kg) carries a card of length 4.0 cm, which takes 0.0200 s to pass light gate 1. A then hits a stationary trolley B and they stick together; the card takes 0.0500 s to pass light gate 2. The track is friction-compensated. Find the mass of B.',
    r'$u=\dfrac{0.040}{0.0200}=%s$ %s，$v=\dfrac{0.040}{0.0500}=%s$ %s；$0.30(%s)=(0.30+m_B)(%s)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % (sf(u, 2), MS, sf(v, 2), MS, sf(u, 2), sf(v, 2), sf(mB, 2)),
    r'$u=\dfrac{0.040}{0.0200}=%s$ %s, $v=\dfrac{0.040}{0.0500}=%s$ %s; $0.30(%s)=(0.30+m_B)(%s)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % (sf(u, 2), MS, sf(v, 2), MS, sf(u, 2), sf(v, 2), sf(mB, 2))))

# C-S2 易：相向黏合
mc_, uc, mk, uk = 0.50, -2.0, 0.25, 6.0
v = (mc_ * uc + mk * uk) / (mc_ + mk)
Q.append(s(T, 1, 2, 3,
    r'質量 0.50 kg 的小車在光滑水平面上以 2.0 m s$^{-1}$ 向左運動。一團質量 0.25 kg 的膠泥以 6.0 m s$^{-1}$ 向右水平撞向小車並黏住。求碰撞後小車的速度。',
    r'A trolley of mass 0.50 kg moves to the left at 2.0 m s$^{-1}$ on a smooth horizontal surface. A lump of plasticine of mass 0.25 kg moving horizontally to the right at 6.0 m s$^{-1}$ hits the trolley and sticks to it. Find the velocity of the trolley after the collision.',
    r'取向右為正：$0.25(6.0)+0.50(-2.0)=0.75v$ \quad 1M\\$v=%s$ %s，向右 \quad 1A' % (sf(v), MS),
    r'Taking rightwards as positive: $0.25(6.0)+0.50(-2.0)=0.75v$ \quad 1M\\$v=%s$ %s, to the right \quad 1A' % (sf(v), MS)))

# C-S3 中：加煤減速
M, u0, v1 = 1500.0, 4.0, 2.5
mcoal = M * u0 / v1 - M
Q.append(s(T, 2, 2, 3,
    r'一輛質量 1500 kg 的空貨卡在光滑水平路軌上以 4.0 m s$^{-1}$ 滑行。煤從上方的漏斗垂直落入貨卡。要使貨卡的速率減至 2.5 m s$^{-1}$，需要落入多少煤？',
    r'An empty wagon of mass 1500 kg coasts at 4.0 m s$^{-1}$ along a smooth horizontal track. Coal falls vertically into the wagon from a hopper above. What mass of coal must fall in for the speed of the wagon to drop to 2.5 m s$^{-1}$?',
    r'$1500(4.0)=(1500+m)(2.5)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(mcoal),
    r'$1500(4.0)=(1500+m)(2.5)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(mcoal)))

# C-S4 難：滑下彎軌、黏合、再升上另一彎軌
m1, m2, h = 0.30, 0.60, 0.90
v0 = math.sqrt(2 * g * h)
v = m1 * v0 / (m1 + m2)
h2 = v ** 2 / (2 * g)
assert abs(h2 - 0.1) < 1e-9
Q.append(s(T, 3, 3, 5,
    r'木塊 X（0.30 kg）在光滑彎軌上離水平面 0.90 m 高處由靜止釋放，滑下後在光滑水平面上撞向靜止的木塊 Y（0.60 kg），兩者黏在一起，再滑上另一條光滑彎軌。求兩木塊在第二條彎軌上可升到的最大高度。' + GZ,
    r'Block X (0.30 kg) is released from rest on a smooth curved track 0.90 m above a horizontal surface. It slides down and hits a stationary block Y (0.60 kg) on the smooth horizontal surface; they stick together and slide up another smooth curved track. Find the maximum height the blocks reach on the second track. ' + GE,
    r'$v_0=\sqrt{2(9.81)(0.90)}=%s$ %s \quad 1M\\$0.30(%s)=0.90v$，$v=%s$ %s \quad 1M\\$h=\dfrac{v^2}{2g}=%s$ m（即 $0.90\times(\frac{1}{3})^2$） \quad 1A' % (sf(v0), MS, sf(v0), sf(v), MS, sf(h2)),
    r'$v_0=\sqrt{2(9.81)(0.90)}=%s$ %s \quad 1M\\$0.30(%s)=0.90v$, $v=%s$ %s \quad 1M\\$h=\dfrac{v^2}{2g}=%s$ m (i.e. $0.90\times(\frac{1}{3})^2$) \quad 1A' % (sf(v0), MS, sf(v0), sf(v), MS, sf(h2))))

# C-S5 中：v–t 圖求 mB
mA, uA, vC = 1.2, 0.75, 0.45
mB = mA * (uA - vC) / vC
Q.append(s(T, 2, 2, 3,
    r'小車 A（質量 1.2 kg）在已補償摩擦的軌道上撞向靜止的小車 B，兩車黏在一起。下圖是數據記錄器所得 A 的 $v$–$t$ 圖。求 B 的質量。',
    r'Trolley A (mass 1.2 kg) hits a stationary trolley B on a friction-compensated track and they stick together. The figure shows the $v$–$t$ graph of A obtained by a data logger. Find the mass of B.',
    r'由圖：$u=0.75$ %s，$v=0.45$ %s；$1.2(0.75)=(1.2+m_B)(0.45)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % (MS, MS, sf(mB, 2)),
    r'From the graph: $u=0.75$ %s, $v=0.45$ %s; $1.2(0.75)=(1.2+m_B)(0.45)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % (MS, MS, sf(mB, 2)),
    **{'fig_' + L: graph(L, (1.2, 0.1), (0, 0.9, 0.05), LAB[L]['t'], LAB[L]['v'],
                         [([(0, 0.75), (0.5, 0.75), (0.6, 0.45), (1.2, 0.45)], None, None, None)], u=0.36, xe=2, ye=3)
       for L in ('zh', 'en')}))

# C-S6 中：追撞黏合
m1, u1, m2, u2 = 1000.0, 15.0, 1500.0, 5.0
v = (m1 * u1 + m2 * u2) / (m1 + m2)
Q.append(s(T, 2, 2, 3,
    r'一輛質量 1000 kg、速率 15 m s$^{-1}$ 的汽車從後追撞一輛同方向行駛、質量 1500 kg、速率 5.0 m s$^{-1}$ 的汽車，兩車扣在一起。求兩車在碰撞後瞬間的速率。',
    r'A car of mass 1000 kg moving at 15 m s$^{-1}$ crashes into the back of a car of mass 1500 kg moving in the same direction at 5.0 m s$^{-1}$. The two cars lock together. Find their speed just after the collision.',
    r'$1000(15)+1500(5.0)=2500v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS),
    r'$1000(15)+1500(5.0)=2500v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v), MS)))

# C-S7 難：子彈穿過木塊
mb, M, u1, u2 = 0.015, 1.2, 360.0, 120.0
V = mb * (u1 - u2) / M
dK = 0.5 * mb * (u1 ** 2 - u2 ** 2) - 0.5 * M * V ** 2
Q.append(s(T, 3, 3, 4,
    r'一粒質量 0.015 kg 的子彈以 360 m s$^{-1}$ 水平射穿一塊靜止在光滑水平面上、質量 1.2 kg 的木塊，穿出後速率為 120 m s$^{-1}$。求木塊的速率，以及過程中系統損失的動能。',
    r'A bullet of mass 0.015 kg moving horizontally at 360 m s$^{-1}$ passes through a wooden block of mass 1.2 kg resting on a smooth horizontal surface, and emerges at 120 m s$^{-1}$. Find the speed of the block and the kinetic energy lost by the system in the process.',
    r'$0.015(360)=0.015(120)+1.2V$，$V=%s$ %s \quad 1A\\動能損失 $=\frac{1}{2}(0.015)(360^2-120^2)-\frac{1}{2}(1.2)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(V, 2), MS, sf(V, 2), sf(dK)),
    r'$0.015(360)=0.015(120)+1.2V$, $V=%s$ %s \quad 1A\\KE lost $=\frac{1}{2}(0.015)(360^2-120^2)-\frac{1}{2}(1.2)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(V, 2), MS, sf(V, 2), sf(dK))))

# =====================================================================
# 彈性與非彈性碰撞 coll：MC 17
# =====================================================================
T = 'coll'


def KE(m, v):
    return 0.5 * m * v ** 2


# L-MC1 易：由數據判斷彈性
K0, K1 = KE(4.0, 1.5), KE(4.0, 0.5) + KE(2.0, 2.0)
assert abs(K0 - K1) < 1e-9 and abs(4.0 * 1.5 - (4.0 * 0.5 + 2.0 * 2.0)) < 1e-9
Q.append(mc(T, 1,
    r'小車 A（4.0 kg）以 1.5 m s$^{-1}$ 撞向靜止的小車 B（2.0 kg）。碰撞後 A 以 0.50 m s$^{-1}$、B 以 2.0 m s$^{-1}$ 沿 A 原來的方向運動。下列哪項描述正確？',
    r'Trolley A (4.0 kg) moving at 1.5 m s$^{-1}$ hits a stationary trolley B (2.0 kg). After the collision, A moves at 0.50 m s$^{-1}$ and B at 2.0 m s$^{-1}$, both in A’s original direction. Which statement is correct?',
    ('是彈性碰撞，因為碰撞前後總動能相同', 'It is elastic because the total KE is the same before and after the collision'),
    [('是非彈性碰撞，因為 A 的速率減少了', 'It is inelastic because the speed of A has decreased'),
     ('是非彈性碰撞，因為兩車碰撞後的速度不同', 'It is inelastic because the two trolleys have different velocities afterwards'),
     ('無法判斷，因為不知道碰撞所需的時間', 'It cannot be decided because the duration of the collision is unknown')],
    r'碰撞前總動能 $=\frac{1}{2}(4.0)(1.5)^2=4.5$ J；碰撞後 $=\frac{1}{2}(4.0)(0.50)^2+\frac{1}{2}(2.0)(2.0)^2=4.5$ J，總動能不變，是彈性碰撞。@1、@2：判斷彈性與否要比較總動能，不是看個別速率；@3：不需要碰撞時間。',
    r'Total KE before $=\frac{1}{2}(4.0)(1.5)^2=4.5$ J; after $=\frac{1}{2}(4.0)(0.50)^2+\frac{1}{2}(2.0)(2.0)^2=4.5$ J. The total KE is unchanged, so the collision is elastic. @1, @2: elasticity is decided by comparing the total KE, not individual speeds; @3: the duration is not needed.'))

# L-MC2 易：完全非彈性碰撞判斷
Q.append(mc(T, 1,
    r'兩個物體發生完全非彈性碰撞。下列哪些描述正確？\\(1) 碰撞後兩物體以相同的速度運動。\\(2) 兩物體的總動量不守恆。\\(3) 部分動能轉為其他形式的能量。',
    r'Two objects undergo a perfectly inelastic collision. Which of the following statements are correct?\\(1) The two objects move with the same velocity after the collision.\\(2) The total momentum of the objects is not conserved.\\(3) Some kinetic energy is converted into other forms of energy.',
    st('13'), [st('1'), st('3'), st('123')],
    r'完全非彈性碰撞：兩物體碰撞後黏在一起（速度相同），動能損失最多，所以 (1)、(3) 對。只要沒有淨外力，任何碰撞的總動量都守恆，(2) 錯。',
    r'In a perfectly inelastic collision the objects stick together (same velocity) and the loss of KE is the greatest, so (1) and (3) are correct. Total momentum is conserved in any collision without a net external force, so (2) is wrong.'))

# L-MC3 易：黏合後動能損失
v = 1.0 * 4.0 / 4.0
dK = KE(1.0, 4.0) - KE(4.0, v)
Q.append(mc(T, 1,
    r'在光滑水平面上，質量 1.0 kg 的小車以 4.0 m s$^{-1}$ 撞向一輛靜止、質量 3.0 kg 的小車，兩車黏在一起。碰撞中損失了多少動能？',
    r'On a smooth horizontal surface, a trolley of mass 1.0 kg moving at 4.0 m s$^{-1}$ hits a stationary trolley of mass 3.0 kg and they stick together. How much kinetic energy is lost in the collision?',
    '%s J' % sf(dK, 2), ['%s J' % sf(KE(4.0, v), 2), '%s J' % sf(KE(1.0, 4.0), 2), '%s J' % sf(KE(1.0, 4.0 - v), 2)],
    r'$1.0(4.0)=4.0v$，$v=1.0$ %s。動能由 $\frac{1}{2}(1.0)(4.0)^2=8.0$ J 減至 $\frac{1}{2}(4.0)(1.0)^2=2.0$ J，損失 $6.0$ J。@1：碰撞後的動能；@2：誤以為全部動能損失；@3：以速度差計算動能。' % MS,
    r'$1.0(4.0)=4.0v$, $v=1.0$ %s. KE drops from $\frac{1}{2}(1.0)(4.0)^2=8.0$ J to $\frac{1}{2}(4.0)(1.0)^2=2.0$ J, a loss of $6.0$ J. @1: the KE after the collision; @2: all the KE wrongly taken as lost; @3: KE calculated from the difference in speeds.' % MS))

# L-MC4 中：完全非彈性碰撞損失動能的比例
Q.append(mc(T, 2,
    r'質量為 $m$ 的物體以速率 $u$ 撞向一個靜止、質量為 $4m$ 的物體，兩者黏在一起。損失的動能佔原有動能的比例是多少？',
    r'An object of mass $m$ moving at speed $u$ hits a stationary object of mass $4m$ and they stick together. What fraction of the original kinetic energy is lost?',
    r'$\dfrac{4}{5}$', [r'$\dfrac{1}{5}$', r'$\dfrac{1}{2}$', r'$\dfrac{24}{25}$'],
    r'$v=\dfrac{u}{5}$；碰撞後動能 $=\frac{1}{2}(5m)\left(\dfrac{u}{5}\right)^2=\dfrac{1}{5}\left(\frac{1}{2}mu^2\right)$，所以損失 $\dfrac{4}{5}$。@1：碰撞後餘下的比例；@2：誤以為動能損失一半；@3：只把速度變為 $\dfrac{1}{5}$ 再平方，漏了質量變為 5 倍。',
    r'$v=\dfrac{u}{5}$; KE after $=\frac{1}{2}(5m)\left(\dfrac{u}{5}\right)^2=\dfrac{1}{5}\left(\frac{1}{2}mu^2\right)$, so $\dfrac{4}{5}$ is lost. @1: the fraction remaining; @2: half the KE wrongly taken as lost; @3: only the speed reduced to $\dfrac{1}{5}$ and squared, ignoring that the mass becomes 5 times.'))

# L-MC5 中：光閘數據（時間及判斷彈性）
mA, mB, d = 0.40, 0.60, 0.050
uA, vA = d / 0.0250, d / 0.100
vB = (mA * uA - mA * vA) / mB
tB = d / vB
tw = d / (mA * uA / mB)
K0, K1 = KE(mA, uA), KE(mA, vA) + KE(mB, vB)
Q.append(mc(T, 2,
    r'小車 A（0.40 kg）及小車 B（0.60 kg）頂部各裝有長 5.0 cm 的卡紙。A 的卡紙通過光閘 1 需時 0.0250 s，然後撞向靜止的 B。碰撞後兩車都向前運動，A 的卡紙通過光閘 2 需時 0.100 s。B 的卡紙通過光閘 2 需時多少？這次碰撞是否彈性碰撞？（軌道已補償摩擦。）',
    r'Trolleys A (0.40 kg) and B (0.60 kg) each carry a card of length 5.0 cm. A’s card takes 0.0250 s to pass light gate 1; A then hits the stationary B. After the collision both trolleys move forwards, and A’s card takes 0.100 s to pass light gate 2. How long does B’s card take to pass light gate 2, and is the collision elastic? (The track is friction-compensated.)',
    ('%s s；非彈性碰撞' % sf(tB), '%s s; inelastic' % sf(tB)),
    [('%s s；彈性碰撞' % sf(tB), '%s s; elastic' % sf(tB)),
     ('%s s；非彈性碰撞' % sf(tw), '%s s; inelastic' % sf(tw)),
     ('%s s；彈性碰撞' % sf(tw), '%s s; elastic' % sf(tw))],
    r'$u_A=%s$ %s，$v_A=%s$ %s；$0.40(%s)=0.40(%s)+0.60v_B$，$v_B=%s$ %s，$t=\dfrac{0.050}{%s}=%s$ s。動能：碰撞前 %s J，碰撞後 %s J，總動能減少，是非彈性碰撞。@2、@3：漏了 A 碰撞後的動量。' % (sf(uA), MS, sf(vA), MS, sf(uA), sf(vA), sf(vB), MS, sf(vB), sf(tB), sf(K0), sf(K1)),
    r'$u_A=%s$ %s, $v_A=%s$ %s; $0.40(%s)=0.40(%s)+0.60v_B$, $v_B=%s$ %s, $t=\dfrac{0.050}{%s}=%s$ s. KE: %s J before, %s J after; the total KE decreases, so it is inelastic. @2, @3: A’s momentum after the collision ignored.' % (sf(uA), MS, sf(vA), MS, sf(uA), sf(vA), sf(vB), MS, sf(vB), sf(tB), sf(K0), sf(K1))))

# L-MC6 易：相同質量彈性正碰
Q.append(mc(T, 1,
    r'小車 A 以 3.0 m s$^{-1}$ 撞向一輛靜止、完全相同的小車 B，發生彈性正面碰撞。下列哪項是碰撞後兩車的運動？',
    r'Trolley A moving at 3.0 m s$^{-1}$ makes an elastic head-on collision with an identical stationary trolley B. Which of the following describes their motion after the collision?',
    ('A 靜止；B 以 3.0 m s$^{-1}$ 向前', 'A at rest; B moves forwards at 3.0 m s$^{-1}$'),
    [('A 和 B 都以 1.5 m s$^{-1}$ 向前', 'A and B both move forwards at 1.5 m s$^{-1}$'),
     ('A 以 3.0 m s$^{-1}$ 反彈；B 靜止', 'A rebounds at 3.0 m s$^{-1}$; B at rest'),
     ('A 以 1.5 m s$^{-1}$ 反彈；B 以 1.5 m s$^{-1}$ 向前', 'A rebounds at 1.5 m s$^{-1}$; B moves forwards at 1.5 m s$^{-1}$')],
    r'設質量為 $m$。正確選項：動量 $m(3.0)=m(0)+m(3.0)$，動能也相同，符合彈性碰撞。@1：動量守恆但動能減半（非彈性）；@2、@3：總動量不守恆。',
    r'Let the mass be $m$. The correct option: momentum $m(3.0)=m(0)+m(3.0)$ and the KE is also unchanged, so it fits an elastic collision. @1: momentum conserved but KE halved (inelastic); @2, @3: total momentum not conserved.'))

# L-MC7 易：損失的動能去向
Q.append(mc(T, 1,
    r'兩輛小車發生非彈性碰撞，損失了部分動能。損失的動能可能轉為下列哪些形式？\\(1) 小車的內能\\(2) 聲能\\(3) 系統的動量',
    r'Two trolleys undergo an inelastic collision and some kinetic energy is lost. Into which of the following forms may the lost kinetic energy be converted?\\(1) internal energy of the trolleys\\(2) sound energy\\(3) momentum of the system',
    st('12'), [st('1'), st('13'), st('123')],
    r'損失的動能主要變為內能（令小車變形、溫度上升）及聲能。動量不是能量的一種形式，而且總動量守恆，所以 (3) 錯。',
    r'The lost KE mainly becomes internal energy (deformation, temperature rise) and sound. Momentum is not a form of energy, and total momentum is conserved anyway, so (3) is wrong.'))

# L-MC8 中：彈簧緩衝最大彈性勢能
mA, uA, mB = 0.50, 2.0, 1.50
v = mA * uA / (mA + mB)
Emax = KE(mA, uA) - KE(mA + mB, v)
Q.append(mc(T, 2,
    r'如圖所示，小車 A（0.50 kg）前端裝有輕彈簧，在光滑軌道上以 2.0 m s$^{-1}$ 駛向靜止的小車 B（1.50 kg）。碰撞期間彈簧儲存的最大彈性勢能是多少？',
    r'As shown, trolley A (0.50 kg) with a light spring at its front moves at 2.0 m s$^{-1}$ on a smooth track towards a stationary trolley B (1.50 kg). What is the maximum elastic potential energy stored in the spring during the collision?',
    '%s J' % sf(Emax, 2), ['%s J' % sf(KE(mA, uA), 3), '%s J' % sf(KE(mA + mB, v), 2), '%s J' % sf(KE(mA, uA - v), 3)],
    r'彈簧壓縮最多時兩車速度相同：$0.50(2.0)=2.0v$，$v=%s$ %s。最大彈性勢能 $=\frac{1}{2}(0.50)(2.0)^2-\frac{1}{2}(2.0)(%s)^2=%s$ J。@1：誤以為 A 的動能全部儲存；@2：該時刻兩車的總動能；@3：以速度差計算。' % (sf(v, 2), MS, sf(v, 2), sf(Emax, 2)),
    r'At maximum compression the trolleys have the same velocity: $0.50(2.0)=2.0v$, $v=%s$ %s. Maximum elastic PE $=\frac{1}{2}(0.50)(2.0)^2-\frac{1}{2}(2.0)(%s)^2=%s$ J. @1: all of A’s KE wrongly assumed to be stored; @2: the total KE at that instant; @3: calculated with the difference in speeds.' % (sf(v, 2), MS, sf(v, 2), sf(Emax, 2)),
    **{'fig_' + L: track(L, [cart(1.6, 1.4, 'A', vel=('2.0 ' + MS, 'r'), spring='r', sub='0.50 kg'),
                             cart(5.6, 1.4, 'B', sub='1.50 kg')], 0, 7.2) for L in ('zh', 'en')}))

# L-MC9 中：判斷（反彈 + 彈性）
Q.append(mc(T, 2,
    r'在光滑水平面上，物體 A（2.0 kg）以 4.0 m s$^{-1}$ 正面撞向靜止的物體 B（6.0 kg），碰撞後 A 以 2.0 m s$^{-1}$ 反彈。下列哪些描述正確？\\(1) 碰撞後 B 的速率是 2.0 m s$^{-1}$。\\(2) 這是彈性碰撞。\\(3) A 的動量改變的量值是 12 kg m s$^{-1}$。',
    r'On a smooth horizontal surface, object A (2.0 kg) moving at 4.0 m s$^{-1}$ hits a stationary object B (6.0 kg) head-on, and A rebounds at 2.0 m s$^{-1}$. Which of the following statements are correct?\\(1) The speed of B after the collision is 2.0 m s$^{-1}$.\\(2) The collision is elastic.\\(3) The magnitude of the change in momentum of A is 12 kg m s$^{-1}$.',
    st('123'), [st('12'), st('13'), st('2')],
    r'(1) $2.0(4.0)=2.0(-2.0)+6.0v_B$，$v_B=2.0$ %s。(2) 動能：前 16 J，後 $4.0+12=16$ J，彈性。(3) $\Delta p=2.0(-2.0-4.0)=-12$ %s，量值 12。三項都正確；若漏了反彈的負號，便會誤以為 (1)、(3) 錯。' % (MS, KMS),
    r'(1) $2.0(4.0)=2.0(-2.0)+6.0v_B$, $v_B=2.0$ %s. (2) KE: 16 J before, $4.0+12=16$ J after: elastic. (3) $\Delta p=2.0(-2.0-4.0)=-12$ %s, magnitude 12. All three are correct; omitting the negative sign of the rebound would wrongly make (1) and (3) look wrong.' % (MS, KMS)))

# L-MC10 中：v–t 圖求碰撞後總動能
mA, mB = 0.60, 0.40
uA, vA, vB = 1.0, 0.2, 1.2
K1 = KE(mA, vA) + KE(mB, vB)
assert abs(mA * uA - mA * vA - mB * vB) < 1e-9
Q.append(mc(T, 2,
    r'在光滑軌道上，小車 A（0.60 kg）撞向靜止的小車 B（0.40 kg）。下圖是數據記錄器所得兩車的 $v$–$t$ 圖。碰撞後兩車的總動能是多少？',
    r'On a smooth track, trolley A (0.60 kg) hits a stationary trolley B (0.40 kg). The figure shows the $v$–$t$ graphs of both trolleys obtained by a data logger. What is the total kinetic energy of the trolleys after the collision?',
    '%s J' % sf(K1), ['%s J' % sf(KE(mB, vB)), '%s J' % sf(KE(mA, vA)), '%s J' % sf(KE(mB, vB) - KE(mA, vA))],
    r'碰撞後：$\frac{1}{2}(0.60)(0.2)^2+\frac{1}{2}(0.40)(1.2)^2=0.012+0.288=%s$ J（與碰撞前的 $\frac{1}{2}(0.60)(1.0)^2=0.300$ J 相同，是彈性碰撞）。@1：只計 B；@2：只計 A；@3：把兩者相減。' % sf(K1),
    r'After: $\frac{1}{2}(0.60)(0.2)^2+\frac{1}{2}(0.40)(1.2)^2=0.012+0.288=%s$ J (equal to the initial $\frac{1}{2}(0.60)(1.0)^2=0.300$ J, so the collision is elastic). @1: B only; @2: A only; @3: the two subtracted.' % sf(K1),
    **{'fig_' + L: graph(L, (1.0, 0.1), (0, 1.4, 0.1), LAB[L]['t'], LAB[L]['v'],
                         [([(0, 1.0), (0.4, 1.0), (0.5, 0.2), (1.0, 0.2)], 'A', (0.2, 1.0, 'above'), None),
                          ([(0, 0), (0.4, 0), (0.5, 1.2), (1.0, 1.2)], 'B', (0.8, 1.2, 'above'), 'very thick,dashed')],
                         u=0.4, xe=2, ye=2) for L in ('zh', 'en')}))

# L-MC11 中：落地反彈損失動能百分比
h0, h1 = 2.00, 1.10
loss = (1 - h1 / h0) * 100
Q.append(mc(T, 2,
    r'一個球從 2.00 m 高處由靜止落下，撞地後反彈至 1.10 m 高。撞地期間損失了原有動能的百分之幾？（忽略空氣阻力。）',
    r'A ball is dropped from rest from a height of 2.00 m. After hitting the ground it rebounds to a height of 1.10 m. What percentage of its kinetic energy is lost during the impact? (Neglect air resistance.)',
    sf(loss, 2) + '%', [sf(100 - loss, 2) + '%', sf((1 - math.sqrt(h1 / h0)) * 100, 2) + '%', sf(math.sqrt(h1 / h0) * 100, 2) + '%'],
    r'撞地前動能 $=mg(2.00)$，撞地後動能 $=mg(1.10)$。損失比例 $=\dfrac{2.00-1.10}{2.00}=%s\%%$。@1：餘下的比例；@2：以速率比計算（$1-\sqrt{0.55}$）；@3：速率比。' % sf(loss, 2),
    r'KE just before impact $=mg(2.00)$, just after $=mg(1.10)$. Fraction lost $=\dfrac{2.00-1.10}{2.00}=%s\%%$. @1: the fraction remaining; @2: calculated from the speed ratio ($1-\sqrt{0.55}$); @3: the speed ratio.' % sf(loss, 2)))

# L-MC12 難：連續反彈
h2 = 2.00 * 0.64 ** 2
Q.append(mc(T, 3,
    r'一個球從 2.00 m 高處由靜止落下。每次撞地，球都損失撞地前動能的 36%。球第二次撞地後可反彈至多高？（忽略空氣阻力。）',
    r'A ball is dropped from rest from a height of 2.00 m. Each time it hits the ground, it loses 36% of the kinetic energy it had just before the impact. To what height does it rebound after the second impact? (Neglect air resistance.)',
    '%s m' % sf(h2), ['%s m' % sf(2.00 - 0.72 * 2), '%s m' % sf(2.00 * 0.64), '%s m' % sf(2.00 * 0.36 ** 2)],
    r'反彈高度與撞地後動能成正比，每次變為原來的 64%%：$h=2.00\times0.64^2=%s$ m。@1：誤以為每次減少相同高度（0.72 m）；@2：只計第一次反彈；@3：誤把 36%% 當作餘下的比例。' % sf(h2),
    r'The rebound height is proportional to the KE after impact, which becomes 64%% each time: $h=2.00\times0.64^2=%s$ m. @1: the same height (0.72 m) wrongly assumed to be lost each time; @2: first rebound only; @3: 36%% wrongly taken as the fraction remaining.' % sf(h2)))

# L-MC13 中：牛頓擺
Q.append(mc(T, 2,
    r'牛頓擺由五個相同的鋼球並排懸掛組成。把一端的一個鋼球拉起再放手，它以速率 $v$ 撞向其餘鋼球，結果只有另一端的一個鋼球以速率約 $v$ 彈出，而不是兩個鋼球各以 $\dfrac{v}{2}$ 彈出。下列哪項是最佳解釋？',
    r'A Newton’s cradle consists of five identical steel balls hanging side by side. One ball at one end is pulled aside and released; it hits the others at speed $v$, and only one ball at the other end swings out at about speed $v$, rather than two balls each at $\dfrac{v}{2}$. Which of the following is the best explanation?',
    ('兩個鋼球各以 $\\dfrac{v}{2}$ 彈出雖然符合動量守恆，但總動能會減半，而鋼球之間的碰撞近乎彈性', 'Two balls at $\\dfrac{v}{2}$ would conserve momentum, but the total KE would be halved, whereas collisions between steel balls are nearly elastic'),
    [('兩個鋼球各以 $\\dfrac{v}{2}$ 彈出會令總動量減半', 'Two balls at $\\dfrac{v}{2}$ would halve the total momentum'),
     ('兩個鋼球各以 $\\dfrac{v}{2}$ 彈出會違反牛頓第三定律', 'Two balls at $\\dfrac{v}{2}$ would violate Newton’s third law'),
     ('兩個鋼球的總質量太大，撞擊的鋼球不能推動它們', 'The total mass of two balls is too large for the incoming ball to move them')],
    r'兩球各以 $\dfrac{v}{2}$：動量 $2m\left(\dfrac{v}{2}\right)=mv$，守恆；動能 $\frac{1}{2}(2m)\left(\dfrac{v}{2}\right)^2=\dfrac{1}{2}\left(\frac{1}{2}mv^2\right)$，只有原來一半。鋼球碰撞近乎彈性，動能幾乎不變，所以只有一個球以 $v$ 彈出。@1：動量其實守恆；@2、@3：與牛頓第三定律或推不動無關。',
    r'Two balls at $\dfrac{v}{2}$: momentum $2m\left(\dfrac{v}{2}\right)=mv$, conserved; KE $\frac{1}{2}(2m)\left(\dfrac{v}{2}\right)^2=\dfrac{1}{2}\left(\frac{1}{2}mv^2\right)$, only half. Collisions between steel balls are nearly elastic, so the KE is almost unchanged and only one ball leaves at $v$. @1: momentum would actually be conserved; @2, @3: not related to Newton’s third law or inability to move the balls.'))

# L-MC14 難：迎面相撞黏合的動能損失
m1, u1, m2, u2 = 1000.0, 20.0, 3000.0, -10.0
v = (m1 * u1 + m2 * u2) / (m1 + m2)
dK = KE(m1, u1) + KE(m2, u2) - KE(m1 + m2, v)
vw = (m1 * u1 - m2 * u2) / (m1 + m2)
dKw = KE(m1, u1) + KE(m2, u2) - KE(m1 + m2, vw)
Q.append(mc(T, 3,
    r'一輛質量 1000 kg 的私家車以 20 m s$^{-1}$ 向東行駛，與一輛以 10 m s$^{-1}$ 向西行駛、質量 3000 kg 的貨車迎面相撞，兩車扣在一起。碰撞中損失了多少動能？',
    r'A car of mass 1000 kg travelling east at 20 m s$^{-1}$ collides head-on with a lorry of mass 3000 kg travelling west at 10 m s$^{-1}$. The two vehicles lock together. How much kinetic energy is lost in the collision?',
    r'$%s$ J' % sci(dK), [r'$%s$ J' % sci(KE(m1, u1) + KE(m2, u2)), r'$%s$ J' % sci(dKw), r'$%s$ J' % sci(KE(m1 + m2, v))],
    r'取向東為正：$1000(20)+3000(-10)=4000v$，$v=%s$ %s（向西）。動能：前 $%s$ J，後 $\frac{1}{2}(4000)(2.5)^2=%s$ J，損失 $%s$ J。@1：誤以為全部動能損失；@2：貨車速度沒有加負號；@3：碰撞後的動能。' % (sf(v, 2), MS, sci(KE(m1, u1) + KE(m2, u2)), sci(KE(m1 + m2, v)), sci(dK)),
    r'Taking east as positive: $1000(20)+3000(-10)=4000v$, $v=%s$ %s (west). KE: $%s$ J before, $\frac{1}{2}(4000)(2.5)^2=%s$ J after, loss $%s$ J. @1: all KE wrongly taken as lost; @2: negative sign of the lorry’s velocity omitted; @3: the KE after the collision.' % (sf(v, 2), MS, sci(KE(m1, u1) + KE(m2, u2)), sci(KE(m1 + m2, v)), sci(dK))))

# L-MC15 易：不一定守恆的量
Q.append(mc(T, 1,
    r'兩個物體在不受淨外力的情況下碰撞。下列哪個量在碰撞前後不一定相同？',
    r'Two objects collide with no net external force acting on them. Which of the following quantities is NOT necessarily the same before and after the collision?',
    ('兩物體的總動能', 'The total kinetic energy of the objects'),
    [('兩物體的總動量', 'The total momentum of the objects'),
     ('兩物體的總能量', 'The total energy of the objects'),
     ('兩物體的總質量', 'The total mass of the objects')],
    r'不受淨外力時總動量必定守恆，總能量及總質量也不變；只有彈性碰撞的總動能才不變，非彈性碰撞的部分動能會轉為內能、聲能等。',
    r'With no net external force the total momentum is always conserved, and total energy and total mass are unchanged too. Total KE is unchanged only in an elastic collision; in an inelastic collision some KE becomes internal energy, sound, etc.'))

# L-MC16 難：碰撞後動能增加（彈簧觸發）
K0, K1 = KE(1.0, 1.0), KE(1.0, 0.5) + KE(1.0, 1.5)
assert abs(1.0 - (-0.5 + 1.5)) < 1e-9
Q.append(mc(T, 3,
    r'小車 A（1.0 kg）上裝有一條已壓縮並鎖住的彈簧。A 以 1.0 m s$^{-1}$ 撞向靜止的小車 B（1.0 kg），撞擊時鎖扣被觸發，被壓縮的彈簧隨即伸展，把兩車推開。碰撞後 A 以 0.50 m s$^{-1}$ 反彈，B 以 1.5 m s$^{-1}$ 向前運動。下列哪項正確？',
    r'Trolley A (1.0 kg) carries a spring that has been compressed and locked. A moves at 1.0 m s$^{-1}$ and hits a stationary trolley B (1.0 kg); the impact triggers the catch, and the compressed spring is released and pushes the trolleys apart. After the collision, A rebounds at 0.50 m s$^{-1}$ and B moves forwards at 1.5 m s$^{-1}$. Which of the following is correct?',
    ('總動能增加了 %s J，額外的能量來自彈簧的彈性勢能' % sf(K1 - K0, 2), 'The total KE increases by %s J; the extra energy comes from the elastic PE of the spring' % sf(K1 - K0, 2)),
    [('總動能增加了 %s J，違反能量守恆，數據一定有誤' % sf(K1 - K0, 2), 'The total KE increases by %s J, which violates conservation of energy, so the data must be wrong' % sf(K1 - K0, 2)),
     ('總動能減少了 %s J，是非彈性碰撞' % sf(K1 - K0, 2), 'The total KE decreases by %s J, so the collision is inelastic' % sf(K1 - K0, 2)),
     ('總動量增加了，所以總動能也增加', 'The total momentum increases, so the total KE also increases')],
    r'動量：前 $1.0$，後 $1.0(-0.50)+1.0(1.5)=1.0$ %s，守恆。動能：前 %s J，後 $\frac{1}{2}(1.0)(0.50)^2+\frac{1}{2}(1.0)(1.5)^2=%s$ J，增加 %s J，由彈簧儲存的彈性勢能轉來，沒有違反能量守恆。@1：忽略了彈簧的能量；@2：計算方向錯；@3：總動量其實不變。' % (KMS, sf(K0, 2), sf(K1, 3), sf(K1 - K0, 2)),
    r'Momentum: $1.0$ before, $1.0(-0.50)+1.0(1.5)=1.0$ %s after: conserved. KE: %s J before, $\frac{1}{2}(1.0)(0.50)^2+\frac{1}{2}(1.0)(1.5)^2=%s$ J after, an increase of %s J supplied by the elastic PE stored in the spring; energy is still conserved. @1: the spring’s energy ignored; @2: wrong sign; @3: the total momentum is actually unchanged.' % (KMS, sf(K0, 2), sf(K1, 3), sf(K1 - K0, 2))))

# L-MC17 中：氣墊軌滑車
mA, uA, vB = 0.30, 0.80, 0.60
mB = mA * uA / vB
K0, K1 = KE(mA, uA), KE(mB, vB)
mw = mA * uA ** 2 / vB ** 2
Q.append(mc(T, 2,
    r'在水平氣墊軌上，滑車 A（0.30 kg）以 0.80 m s$^{-1}$ 撞向靜止的滑車 B。碰撞後 A 靜止，B 以 0.60 m s$^{-1}$ 運動。B 的質量是多少？這次碰撞是否彈性碰撞？',
    r'On a horizontal air track, glider A (0.30 kg) moving at 0.80 m s$^{-1}$ hits a stationary glider B. After the collision A is at rest and B moves at 0.60 m s$^{-1}$. What is the mass of B, and is the collision elastic?',
    ('%s kg；非彈性碰撞' % sf(mB, 2), '%s kg; inelastic' % sf(mB, 2)),
    [('%s kg；彈性碰撞' % sf(mB, 2), '%s kg; elastic' % sf(mB, 2)),
     ('%s kg；彈性碰撞' % sf(mA, 2), '%s kg; elastic' % sf(mA, 2)),
     ('%s kg；非彈性碰撞' % sf(mw), '%s kg; inelastic' % sf(mw))],
    r'$0.30(0.80)=m_B(0.60)$，$m_B=%s$ kg。動能：前 %s J，後 %s J，減少了，是非彈性碰撞。@1：沒有計算動能；@2：誤以為 A 停下表示兩者質量相同；@3：用動能相等求質量。' % (sf(mB, 2), sf(K0), sf(K1)),
    r'$0.30(0.80)=m_B(0.60)$, $m_B=%s$ kg. KE: %s J before, %s J after; it decreases, so the collision is inelastic. @1: KE not checked; @2: A stopping wrongly taken to mean equal masses; @3: mass found by equating KE.' % (sf(mB, 2), sf(K0), sf(K1))))

# ---------------- 碰撞 coll：SQ 10 ----------------
T = 'coll'

# L-SQ1 中：氣墊軌 + 光閘，判斷是否彈性
mA, mB, d = 0.20, 0.30, 0.100
t1, t2, t3 = 0.0500, 0.0650, 0.278
uA, vB, vA = d / t1, d / t2, -d / t3
p0, p1 = mA * uA, mA * vA + mB * vB
K0, K1 = KE(mA, uA), KE(mA, vA) + KE(mB, vB)
Q.append(sq(T, 2,
    r'學生在水平氣墊軌上研究兩架滑車的碰撞。滑車 A（0.20 kg）及滑車 B（0.30 kg）頂部各裝有長 10.0 cm 的卡紙。A 向右通過光閘 1 後撞向靜止的 B；碰撞後 B 向右通過光閘 2，A 則反彈向左，再次通過光閘 1。計時器的讀數如下表。',
    r'Students study a collision between two gliders on a horizontal air track. Glider A (0.20 kg) and glider B (0.30 kg) each carry a card of length 10.0 cm. A passes light gate 1 moving to the right and hits the stationary B. After the collision B passes light gate 2 moving to the right, while A rebounds to the left and passes light gate 1 again. The timer readings are shown in the table.',
    [P(2, 3, r'計算 A 碰撞前的速度，以及 A、B 碰撞後的速度（取向右為正）。', r'Calculate the velocity of A before the collision and the velocities of A and B after the collision (take rightwards as positive).',
       r'碰撞前 $u_A=\dfrac{0.100}{%s}=%s$ %s \quad 1A\\碰撞後 $v_A=%s$ %s，$v_B=%s$ %s \quad 1A' % (sf(t1), sf(uA), MS, sf(vA), MS, sf(vB), MS),
       r'Before: $u_A=\dfrac{0.100}{%s}=%s$ %s \quad 1A\\After: $v_A=%s$ %s, $v_B=%s$ %s \quad 1A' % (sf(t1), sf(uA), MS, sf(vA), MS, sf(vB), MS), '2A'),
     P(2, 3, r'計算碰撞前後的總動量，並作評論。', r'Calculate the total momentum before and after the collision, and comment.',
       r'前：$0.20(%s)=%s$ %s；後：$0.20(%s)+0.30(%s)=%s$ %s \quad 1A\\兩者相差很少，總動量大致守恆 \quad 1' % (sf(uA), sf(p0), KMS, sf(vA), sf(vB), sf(p1), KMS),
       r'Before: $0.20(%s)=%s$ %s; after: $0.20(%s)+0.30(%s)=%s$ %s \quad 1A\\They are nearly equal, so momentum is approximately conserved \quad 1' % (sf(uA), sf(p0), KMS, sf(vA), sf(vB), sf(p1), KMS), '1A+1'),
     P(2, 3, r'計算碰撞前後的總動能，並判斷碰撞是否完全彈性。', r'Calculate the total kinetic energy before and after the collision, and decide whether the collision is perfectly elastic.',
       r'前：%s J；後：$\frac{1}{2}(0.20)(%s)^2+\frac{1}{2}(0.30)(%s)^2=%s$ J \quad 1A\\總動能減少約 %s%%，明顯大於動量的差異（約 %s%%），所以不是完全彈性碰撞（屬非彈性碰撞，但接近彈性） \quad 1' % (sf(K0), sf(-vA), sf(vB), sf(K1), sf((K0 - K1) / K0 * 100, 2), sf((p0 - p1) / p0 * 100, 2)),
       r'Before: %s J; after: $\frac{1}{2}(0.20)(%s)^2+\frac{1}{2}(0.30)(%s)^2=%s$ J \quad 1A\\The total KE decreases by about %s%%, clearly more than the discrepancy in momentum (about %s%%), so it is not perfectly elastic (it is inelastic, though nearly elastic) \quad 1' % (sf(K0), sf(-vA), sf(vB), sf(K1), sf((K0 - K1) / K0 * 100, 2), sf((p0 - p1) / p0 * 100, 2)), '1A+1'),
     P(1, 2, r'說明使用氣墊軌的好處。', r'State the advantage of using an air track.',
       r'滑車與軌道之間的摩擦極小，可忽略外力 \quad 1', r'Friction between the gliders and the track is negligible, so external forces can be ignored \quad 1', '1')],
    **{'fig_' + L: table([(('讀數' if L == 'zh' else 'reading'), ['A (1)', 'B (2)', 'A (1)']),
                          (('時間 / s' if L == 'zh' else 'time / s'), [sf(t1), sf(t2), sf(t3)]),
                          (('碰撞前／後' if L == 'zh' else 'before/after'), (['前', '後', '後'] if L == 'zh' else ['before', 'after', 'after']))],
                         cw=1.7, hw=2.6) for L in ('zh', 'en')},
    zh_after=r'表中「A (1)」表示 A 的卡紙通過光閘 1，「B (2)」表示 B 的卡紙通過光閘 2。',
    en_after=r'In the table, “A (1)” means A’s card passing light gate 1 and “B (2)” means B’s card passing light gate 2.'))

# L-SQ2 易：迎面相撞黏合後停下
m1, u1, m2, u2 = 900.0, 14.0, 1400.0, -9.0
v = (m1 * u1 + m2 * u2) / (m1 + m2)
dK = KE(m1, u1) + KE(m2, u2)
assert abs(v) < 1e-12
Q.append(sq(T, 1,
    r'一輛質量 900 kg 的汽車以 14 m s$^{-1}$ 向東行駛，與一輛以 9.0 m s$^{-1}$ 向西行駛、質量 1400 kg 的汽車迎面相撞，兩車扣在一起。',
    r'A car of mass 900 kg travelling east at 14 m s$^{-1}$ collides head-on with a car of mass 1400 kg travelling west at 9.0 m s$^{-1}$. The two cars lock together.',
    [P(2, 3, r'求兩車碰撞後瞬間的速度。', r'Find the velocity of the cars just after the collision.',
       r'取向東為正：$900(14)+1400(-9.0)=2300v$ \quad 1M\\$v=0$（兩車停下） \quad 1A',
       r'Taking east as positive: $900(14)+1400(-9.0)=2300v$ \quad 1M\\$v=0$ (the cars stop) \quad 1A', '1M+1A'),
     P(2, 3, r'計算碰撞中損失的動能。', r'Calculate the kinetic energy lost in the collision.',
       r'$\frac{1}{2}(900)(14)^2+\frac{1}{2}(1400)(9.0)^2$ \quad 1M\\$=%s$ J（全部損失） \quad 1A' % sci(dK),
       r'$\frac{1}{2}(900)(14)^2+\frac{1}{2}(1400)(9.0)^2$ \quad 1M\\$=%s$ J (all lost) \quad 1A' % sci(dK), '1M+1A'),
     P(1, 2, r'損失的動能主要轉為甚麼形式的能量？', r'Into what forms is the lost kinetic energy mainly converted?',
       r'內能（車身變形、溫度上升）及聲能 \quad 1', r'Internal energy (deformation of the car bodies, temperature rise) and sound \quad 1', '1')]))

# L-SQ3 中：彈簧緩衝 v–t 圖
mA, mB, uA = 0.50, 1.0, 0.90
vc = mA * uA / (mA + mB)
vA, vB = (mA - mB) / (mA + mB) * uA, 2 * mA / (mA + mB) * uA
Em = KE(mA, uA) - KE(mA + mB, vc)
Q.append(sq(T, 2,
    r'小車 A（0.50 kg）前端裝有輕彈簧，在光滑軌道上撞向靜止的小車 B（1.0 kg）。數據記錄器記錄了兩車的速度，所得的 $v$–$t$ 圖如下（取 A 原來的運動方向為正）。',
    r'Trolley A (0.50 kg) has a light spring fixed to its front and hits a stationary trolley B (1.0 kg) on a smooth track. A data logger records the velocities of both trolleys and gives the $v$–$t$ graph below (the original direction of motion of A is taken as positive).',
    [P(2, 3, r'在哪一時刻彈簧被壓縮得最多？解釋你的答案。', r'At what time is the spring most compressed? Explain your answer.',
       r'$t=0.40$ s \quad 1\\此時兩車速度相同，之前 A 比 B 快（兩車距離縮短），之後 B 比 A 快 \quad 1',
       r'$t=0.40$ s \quad 1\\The two trolleys have the same velocity then; before it A is faster than B (they get closer), after it B is faster \quad 1', '1+1'),
     P(2, 3, r'求彈簧儲存的最大彈性勢能。', r'Find the maximum elastic potential energy stored in the spring.',
       r'$\frac{1}{2}(0.50)(0.90)^2-\frac{1}{2}(1.5)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vc, 1), sf(Em)),
       r'$\frac{1}{2}(0.50)(0.90)^2-\frac{1}{2}(1.5)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vc, 1), sf(Em)), '1M+1A'),
     P(2, 3, r'以計算說明這次碰撞是彈性碰撞。', r'Show by calculation that the collision is elastic.',
       r'碰撞前動能 $=\frac{1}{2}(0.50)(0.90)^2=%s$ J \quad 1A\\碰撞後 $=\frac{1}{2}(0.50)(0.3)^2+\frac{1}{2}(1.0)(0.6)^2=%s$ J，相同，所以是彈性碰撞 \quad 1' % (sf(KE(mA, uA)), sf(KE(mA, vA) + KE(mB, vB))),
       r'KE before $=\frac{1}{2}(0.50)(0.90)^2=%s$ J \quad 1A\\KE after $=\frac{1}{2}(0.50)(0.3)^2+\frac{1}{2}(1.0)(0.6)^2=%s$ J, the same, so the collision is elastic \quad 1' % (sf(KE(mA, uA)), sf(KE(mA, vA) + KE(mB, vB))), '1A+1')],
    **{'fig_' + L: graph(L, (0.9, 0.1), (-0.4, 1.0, 0.1), LAB[L]['t'], LAB[L]['v'],
                         [([(0, 0.9), (0.2, 0.9), (0.6, -0.3), (0.9, -0.3)], 'A', (0.1, 0.9, 'above'), None),
                          ([(0, 0), (0.2, 0), (0.6, 0.6), (0.9, 0.6)], 'B', (0.78, 0.6, 'above'), 'very thick,dashed')],
                         u=0.42, xe=2, ye=2) for L in ('zh', 'en')}))
assert abs(vc - 0.3) < 1e-9 and abs(vA + 0.3) < 1e-9 and abs(vB - 0.6) < 1e-9

# L-SQ4 難：彈跳球 v–t 圖
v1, r1 = 6.0, 4.8
t1 = v1 / g
t2 = t1 + 2 * r1 / g
r2 = r1 * r1 / v1
loss = (1 - (r1 / v1) ** 2) * 100
hr = r1 ** 2 / (2 * g)
r3 = v1 * (r1 / v1) ** 3
h3 = r3 ** 2 / (2 * g)
pts = [(0, 0), (t1, -v1), (t1, r1), (t2, -r1), (t2, r2), (2.0, r2 - g * (2.0 - t2))]
Q.append(sq(T, 3,
    r'一個球由靜止落下，在地面上多次反彈。運動感應器記錄了球的速度，所得的 $v$–$t$ 圖如下（取向上為正）。忽略空氣阻力，並忽略球與地面接觸的時間。' + GZ,
    r'A ball is released from rest and bounces several times on the ground. A motion sensor records the velocity of the ball and gives the $v$–$t$ graph below (upwards taken as positive). Neglect air resistance and the time of contact with the ground. ' + GE,
    [P(2, 3, r'球第一次撞地時，損失了撞地前動能的百分之幾？', r'What percentage of the ball’s kinetic energy just before the first impact is lost in that impact?',
       r'$\dfrac{\frac{1}{2}m(4.8)^2}{\frac{1}{2}m(6.0)^2}=0.64$ \quad 1M\\損失 $%s\%%$ \quad 1A' % sf(loss, 2),
       r'$\dfrac{\frac{1}{2}m(4.8)^2}{\frac{1}{2}m(6.0)^2}=0.64$ \quad 1M\\Loss $=%s\%%$ \quad 1A' % sf(loss, 2), '1M+1A'),
     P(2, 3, r'求球第一次反彈後上升的最大高度。', r'Find the maximum height reached by the ball after the first bounce.',
       r'$h=\dfrac{v^2}{2g}=\dfrac{4.8^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % sf(hr),
       r'$h=\dfrac{v^2}{2g}=\dfrac{4.8^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % sf(hr), '1M+1A'),
     P(2, 3, r'假設每次撞地損失的動能百分比相同，預測球第三次撞地後可上升的最大高度。', r'Assuming the same percentage of KE is lost at every impact, predict the maximum height reached after the third impact.',
       r'每次反彈速率變為 0.8 倍：$v_3=6.0\times0.8^3=%s$ %s \quad 1M\\$h=\dfrac{%s^2}{2(9.81)}=%s$ m \quad 1A' % (sf(r3), MS, sf(r3), sf(h3)),
       r'The rebound speed becomes 0.8 times each time: $v_3=6.0\times0.8^3=%s$ %s \quad 1M\\$h=\dfrac{%s^2}{2(9.81)}=%s$ m \quad 1A' % (sf(r3), MS, sf(r3), sf(h3)), '1M+1A'),
     P(1, 2, r'解釋為何圖中所有斜線的斜率都相同。', r'Explain why all the sloping lines in the graph have the same slope.',
       r'斜率是加速度；球在空中只受重力，加速度都是 $g$（向下） \quad 1', r'The slope is the acceleration; in the air the ball is acted on by gravity only, so the acceleration is always $g$ (downwards) \quad 1', '1')],
    **{'fig_' + L: graph(L, (2.0, 0.1), (-7.0, 6.0, 1.0), LAB[L]['t'], LAB[L]['v'],
                         [(pts, None, None, None)], u=0.34, xe=5, ye=1,
                         notes=[(t1, -v1, r'$-6.0$', 'left'), (t1, r1, '4.8', 'left')]) for L in ('zh', 'en')}))

# L-SQ5 中：子彈射入連彈簧的木塊
mb, M, ub = 0.010, 0.990, 200.0
v = mb * ub / (mb + M)
dK = KE(mb, ub) - KE(mb + M, v)


def spring_block(L):
    t = LAB[L]
    b = PIC + hatch(-0.2, 7.0)
    b += r'\fill[gray!30] (7.0,0) rectangle (7.25,2.0); \draw[thick] (7.0,0) -- (7.0,2.0);'
    b += r'\draw[thick,fill=gray!20] (3.0,0) rectangle (4.6,1.0); \node[font=\footnotesize] at (3.8,0.5) {0.990 kg};'
    b += zig(4.6, 7.0, 0.5, n=10)
    b += r'\fill (0.6,0.5) ellipse (0.16 and 0.06); \draw[very thick,%s] (0.9,0.5) -- (2.3,0.5);' % ARR
    b += r'\node[above] at (1.6,0.55) {200 %s}; \node[left,font=\footnotesize] at (0.4,0.5) {%s};' % (MS, t['bullet'])
    b += r'\node[below right,font=\footnotesize] at (2.6,-0.25) {%s};' % t['smooth']
    return b + END


Q.append(sq(T, 2,
    r'一粒質量 0.010 kg 的子彈以 200 m s$^{-1}$ 水平射入一塊靜止在光滑水平面上、質量 0.990 kg 的木塊，並留在木塊內。木塊連着一條輕彈簧，彈簧另一端固定在牆上（見下圖）。',
    r'A bullet of mass 0.010 kg moving horizontally at 200 m s$^{-1}$ is fired into a wooden block of mass 0.990 kg at rest on a smooth horizontal surface, and stays inside the block. The block is attached to a light spring whose other end is fixed to a wall (see the figure).',
    [P(2, 3, r'求子彈射入後瞬間木塊的速率。', r'Find the speed of the block just after the bullet enters it.',
       r'$0.010(200)=(0.010+0.990)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS), r'$0.010(200)=(0.010+0.990)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS), '1M+1A'),
     P(2, 3, r'求子彈射入木塊時損失的動能。', r'Find the kinetic energy lost when the bullet enters the block.',
       r'$\frac{1}{2}(0.010)(200)^2-\frac{1}{2}(1.0)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(v, 2), sf(dK)),
       r'$\frac{1}{2}(0.010)(200)^2-\frac{1}{2}(1.0)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(v, 2), sf(dK)), '1M+1A'),
     P(1, 2, r'求彈簧儲存的最大彈性勢能。', r'Find the maximum elastic potential energy stored in the spring.',
       r'木塊停下時動能全部轉為彈性勢能：$\frac{1}{2}(1.0)(%s)^2=%s$ J \quad 1A' % (sf(v, 2), sf(KE(1.0, v), 2)),
       r'When the block stops, all its KE has become elastic PE: $\frac{1}{2}(1.0)(%s)^2=%s$ J \quad 1A' % (sf(v, 2), sf(KE(1.0, v), 2)), '1A')],
    **figs(spring_block)))

# L-SQ6 易：桌球
m, u = 0.17, 2.4
K0 = KE(m, u)
v2 = u - 0.4
K1 = KE(m, 0.4) + KE(m, v2)
Q.append(sq(T, 1,
    r'質量 0.17 kg 的白球以 2.4 m s$^{-1}$ 正面撞向一個靜止、質量相同的紅球。碰撞後白球停下，紅球以 2.4 m s$^{-1}$ 向前運動。（忽略桌面的摩擦。）',
    r'A cue ball of mass 0.17 kg moving at 2.4 m s$^{-1}$ hits a stationary red ball of the same mass head-on. After the collision the cue ball stops and the red ball moves forwards at 2.4 m s$^{-1}$. (Neglect friction from the table.)',
    [P(1, 2, r'證明碰撞前後總動量守恆。', r'Show that the total momentum is conserved.',
       r'前：$0.17(2.4)=0.408$ %s；後：$0+0.17(2.4)=0.408$ %s \quad 1' % (KMS, KMS), r'Before: $0.17(2.4)=0.408$ %s; after: $0+0.17(2.4)=0.408$ %s \quad 1' % (KMS, KMS), '1'),
     P(2, 3, r'這是哪一類碰撞？以計算支持你的答案。', r'What type of collision is this? Support your answer with a calculation.',
       r'前後總動能都是 $\frac{1}{2}(0.17)(2.4)^2=%s$ J \quad 1A\\總動能不變，是彈性碰撞 \quad 1' % sf(K0),
       r'Total KE is $\frac{1}{2}(0.17)(2.4)^2=%s$ J both before and after \quad 1A\\Total KE unchanged: elastic collision \quad 1' % sf(K0), '1A+1'),
     P(2, 3, r'在另一次撞擊中，白球以同樣速率撞向紅球後以 0.40 m s$^{-1}$ 繼續向前。求紅球的速率，並判斷這次碰撞是否彈性碰撞。',
       r'In another shot, the cue ball hits the red ball at the same speed and continues forwards at 0.40 m s$^{-1}$ afterwards. Find the speed of the red ball and decide whether this collision is elastic.',
       r'$0.17(2.4)=0.17(0.40)+0.17v$，$v=%s$ %s \quad 1A\\碰撞後總動能 $=%s$ J $<$ %s J，是非彈性碰撞 \quad 1' % (sf(v2, 2), MS, sf(K1), sf(K0)),
       r'$0.17(2.4)=0.17(0.40)+0.17v$, $v=%s$ %s \quad 1A\\Total KE after $=%s$ J $<$ %s J, so it is inelastic \quad 1' % (sf(v2, 2), MS, sf(K1), sf(K0)), '1A+1')]))

# L-SQ7 中：擺錘撞木塊
mA, mB, hA, hR = 0.20, 0.60, 0.20, 0.050
uA = math.sqrt(2 * g * hA)
vA = math.sqrt(2 * g * hR)
vB = (mA * uA + mA * vA) / mB
K0, K1 = KE(mA, uA), KE(mA, vA) + KE(mB, vB)


def pend_ball(L):
    t = LAB[L]
    b = PIC + r'\fill[gray!30] (0.6,3.4) rectangle (3.2,3.6); \draw[thick] (0.6,3.4) -- (3.2,3.4);'
    b += r'\draw[thick] (2.0,3.4) -- (2.0,0.75); \draw[thick,fill=gray!50] (2.0,0.55) circle (0.2);'
    b += r'\draw[dashed] (2.0,3.4) -- (0.36,1.6); \draw[dashed,fill=gray!15] (0.22,1.45) circle (0.2);'
    b += r'\node[above,font=\footnotesize] at (0.22,1.65) {A};'
    b += r'\draw[thick,fill=gray!20] (2.2,0.35) rectangle (3.6,1.05); \node[font=\footnotesize] at (2.9,0.7) {B};'
    b += hatch(-0.6, 5.0, 0.35)
    b += r'\draw[gray] (-0.5,1.45) -- (0.0,1.45) (-0.5,0.55) -- (1.8,0.55);'
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (-0.35,0.55) -- (-0.35,1.45) node[midway,left] {0.20 m};'
    b += r'\node[below right,font=\footnotesize] at (3.6,0.3) {%s};' % t['table']
    return b + END


Q.append(sq(T, 2,
    r'鋼球 A（0.20 kg）用輕繩懸掛。把 A 拉至比最低點高 0.20 m 的位置，由靜止釋放；A 在最低點正面撞向靜止在光滑桌面上的木塊 B（0.60 kg）。碰撞後 A 反彈，最高升至比最低點高 0.050 m 的位置。' + GZ,
    r'Steel ball A (0.20 kg) hangs from a light string. A is pulled aside to a position 0.20 m above its lowest point and released from rest. At the lowest point it hits block B (0.60 kg) head-on; B is at rest on a smooth table. After the collision A rebounds and rises to at most 0.050 m above the lowest point. ' + GE,
    [P(2, 3, r'求 A 撞擊前及撞擊後瞬間的速率。', r'Find the speed of A just before and just after the collision.',
       r'撞擊前：$\sqrt{2(9.81)(0.20)}=%s$ %s \quad 1A\\撞擊後：$\sqrt{2(9.81)(0.050)}=%s$ %s \quad 1A' % (sf(uA), MS, sf(vA), MS),
       r'Before: $\sqrt{2(9.81)(0.20)}=%s$ %s \quad 1A\\After: $\sqrt{2(9.81)(0.050)}=%s$ %s \quad 1A' % (sf(uA), MS, sf(vA), MS), '2A'),
     P(2, 3, r'求碰撞後 B 的速率。', r'Find the speed of B after the collision.',
       r'取 A 原來方向為正：$0.20(%s)=0.20(-%s)+0.60v_B$ \quad 1M\\$v_B=%s$ %s \quad 1A' % (sf(uA), sf(vA), sf(vB), MS),
       r'Taking A’s original direction as positive: $0.20(%s)=0.20(-%s)+0.60v_B$ \quad 1M\\$v_B=%s$ %s \quad 1A' % (sf(uA), sf(vA), sf(vB), MS), '1M+1A'),
     P(2, 3, r'判斷這次碰撞是否彈性碰撞。', r'Decide whether the collision is elastic.',
       r'前：$\frac{1}{2}(0.20)(%s)^2=%s$ J；後：$\frac{1}{2}(0.20)(%s)^2+\frac{1}{2}(0.60)(%s)^2=%s$ J \quad 1M\\兩者相同，是彈性碰撞 \quad 1A' % (sf(uA), sf(K0), sf(vA), sf(vB), sf(K1)),
       r'Before: $\frac{1}{2}(0.20)(%s)^2=%s$ J; after: $\frac{1}{2}(0.20)(%s)^2+\frac{1}{2}(0.60)(%s)^2=%s$ J \quad 1M\\They are equal, so the collision is elastic \quad 1A' % (sf(uA), sf(K0), sf(vA), sf(vB), sf(K1)), '1M+1A')],
    **figs(pend_ball)))
assert abs(K0 - K1) < 1e-9

# L-SQ8 中：冰壺
m, u, vA, vB, f = 19.0, 2.0, 0.40, 1.6, 2.8
K0, K1 = KE(m, u), KE(m, vA) + KE(m, vB)
pc = (K0 - K1) / K0 * 100
dist = KE(m, vB) / f
Q.append(sq(T, 2,
    r'冰壺甲（19 kg）以 2.0 m s$^{-1}$ 正面撞向靜止的冰壺乙（19 kg）。碰撞後甲以 0.40 m s$^{-1}$、乙以 1.6 m s$^{-1}$ 沿甲原來的方向運動。',
    r'Curling stone P (19 kg) moving at 2.0 m s$^{-1}$ hits a stationary curling stone Q (19 kg) head-on. After the collision P moves at 0.40 m s$^{-1}$ and Q at 1.6 m s$^{-1}$, both in P’s original direction.',
    [P(1, 2, r'證明碰撞前後總動量守恆。', r'Show that the total momentum is conserved.',
       r'前：$19(2.0)=38$ %s；後：$19(0.40)+19(1.6)=38$ %s \quad 1' % (KMS, KMS), r'Before: $19(2.0)=38$ %s; after: $19(0.40)+19(1.6)=38$ %s \quad 1' % (KMS, KMS), '1'),
     P(2, 3, r'碰撞中損失了原有動能的百分之幾？', r'What percentage of the original kinetic energy is lost in the collision?',
       r'前 %s J，後 $\frac{1}{2}(19)(0.40^2+1.6^2)=%s$ J \quad 1M\\損失 $%s\%%$ \quad 1A' % (sf(K0, 2), sf(K1), sf(pc)),
       r'%s J before, $\frac{1}{2}(19)(0.40^2+1.6^2)=%s$ J after \quad 1M\\Loss $=%s\%%$ \quad 1A' % (sf(K0, 2), sf(K1), sf(pc)), '1M+1A'),
     P(2, 3, r'碰撞後乙在冰面上滑行，冰面對乙的摩擦力為 2.8 N（恆定）。求乙停下前滑行的距離。', r'After the collision Q slides on the ice, which exerts a friction of 2.8 N (constant) on it. Find the distance Q slides before stopping.',
       r'$fs=\frac{1}{2}mv^2$：$2.8s=\frac{1}{2}(19)(1.6)^2$ \quad 1M\\$s=%s$ m \quad 1A' % sf(dist),
       r'$fs=\frac{1}{2}mv^2$: $2.8s=\frac{1}{2}(19)(1.6)^2$ \quad 1M\\$s=%s$ m \quad 1A' % sf(dist), '1M+1A')]))

# L-SQ9 難：位置–時間圖判斷彈性
mA, mB = 0.40, 0.60
uA, vA, vB = 1.0, -0.2, 0.8
assert abs(mA * uA - mA * vA - mB * vB) < 1e-9
Q.append(sq(T, 3,
    r'兩架滑車 A（0.40 kg）及 B（0.60 kg）在水平氣墊軌上碰撞。運動感應器記錄了兩車的位置，所得的位置–時間圖如下。B 原本靜止，兩車在 $t=0.6$ s 時相撞。',
    r'Two gliders A (0.40 kg) and B (0.60 kg) collide on a horizontal air track. Motion sensors record their positions and give the position–time graphs below. B is initially at rest, and the gliders collide at $t=0.6$ s.',
    [P(2, 3, r'由圖求 A 碰撞前的速度，以及 A、B 碰撞後的速度。', r'From the graph, find the velocity of A before the collision and the velocities of A and B after the collision.',
       r'碰撞前 $u_A=\dfrac{0.60}{0.6}=1.0$ %s \quad 1A\\碰撞後 $v_A=\dfrac{0.48-0.60}{0.6}=-0.20$ %s，$v_B=\dfrac{1.08-0.60}{0.6}=0.80$ %s \quad 1A' % (MS, MS, MS),
       r'Before: $u_A=\dfrac{0.60}{0.6}=1.0$ %s \quad 1A\\After: $v_A=\dfrac{0.48-0.60}{0.6}=-0.20$ %s, $v_B=\dfrac{1.08-0.60}{0.6}=0.80$ %s \quad 1A' % (MS, MS, MS), '2A'),
     P(2, 3, r'證明總動量守恆。', r'Show that the total momentum is conserved.',
       r'前：$0.40(1.0)=0.40$ %s \quad 1\\後：$0.40(-0.20)+0.60(0.80)=0.40$ %s \quad 1' % (KMS, KMS),
       r'Before: $0.40(1.0)=0.40$ %s \quad 1\\After: $0.40(-0.20)+0.60(0.80)=0.40$ %s \quad 1' % (KMS, KMS), '1+1'),
     P(2, 3, r'判斷碰撞是否彈性碰撞。', r'Decide whether the collision is elastic.',
       r'前：$\frac{1}{2}(0.40)(1.0)^2=0.20$ J；後：$\frac{1}{2}(0.40)(0.20)^2+\frac{1}{2}(0.60)(0.80)^2=0.20$ J \quad 1M\\總動能不變，是彈性碰撞 \quad 1A',
       r'Before: $\frac{1}{2}(0.40)(1.0)^2=0.20$ J; after: $\frac{1}{2}(0.40)(0.20)^2+\frac{1}{2}(0.60)(0.80)^2=0.20$ J \quad 1M\\Total KE unchanged: elastic \quad 1A', '1M+1A'),
     P(1, 2, r'若兩車碰撞後黏在一起，描述 $t=0.6$ s 之後兩車的位置–時間圖。', r'If the gliders stuck together after the collision, describe their position–time graph after $t=0.6$ s.',
       r'兩車同一條直線，斜率為 $\dfrac{0.40}{1.0}=0.40$ %s（比原來 A 的斜率小） \quad 1' % MS,
       r'A single straight line for both, with slope $\dfrac{0.40}{1.0}=0.40$ %s (less steep than A’s original line) \quad 1' % MS, '1')],
    **{'fig_' + L: graph(L, (1.2, 0.1), (0, 1.2, 0.1), LAB[L]['t'], LAB[L]['x'],
                         [([(0, 0), (0.6, 0.6), (1.2, 0.48)], 'A', (1.1, 0.5, 'below'), None),
                          ([(0, 0.6), (0.6, 0.6), (1.2, 1.08)], 'B', (1.1, 1.0, 'above left'), 'very thick,dashed')],
                         u=0.38, xe=2, ye=2) for L in ('zh', 'en')}))

# L-SQ10 易：魔術貼 vs 磁鐵
m, u = 1.0, 0.60
v = m * u / (2 * m)
dK = KE(m, u) - KE(2 * m, v)
Q.append(sq(T, 1,
    r'小車 A 和 B 的質量都是 1.0 kg。在光滑軌道上，A 以 0.60 m s$^{-1}$ 駛向靜止的 B。學生做了兩次實驗：第一次兩車相對的一端貼上魔術貼；第二次改為裝上互相排斥的磁鐵，兩車不會接觸。',
    r'Trolleys A and B each have a mass of 1.0 kg. On a smooth track, A moves at 0.60 m s$^{-1}$ towards a stationary B. Two trials are done: in the first, the facing ends of the trolleys carry Velcro; in the second, they carry magnets that repel each other, so the trolleys never touch.',
    [P(2, 3, r'第一次實驗中兩車黏在一起。求碰撞後的速率及損失的動能。', r'In the first trial the trolleys stick together. Find their speed after the collision and the kinetic energy lost.',
       r'$1.0(0.60)=2.0v$，$v=%s$ %s \quad 1A\\損失 $=\frac{1}{2}(1.0)(0.60)^2-\frac{1}{2}(2.0)(%s)^2=%s$ J \quad 1A' % (sf(v, 2), MS, sf(v, 2), sf(dK, 2)),
       r'$1.0(0.60)=2.0v$, $v=%s$ %s \quad 1A\\Loss $=\frac{1}{2}(1.0)(0.60)^2-\frac{1}{2}(2.0)(%s)^2=%s$ J \quad 1A' % (sf(v, 2), MS, sf(v, 2), sf(dK, 2)), '2A'),
     P(2, 3, r'第二次實驗中，A 最後停下，B 以 0.60 m s$^{-1}$ 前進。以計算說明這是彈性碰撞。', r'In the second trial, A finally stops and B moves forwards at 0.60 m s$^{-1}$. Show by calculation that this is an elastic collision.',
       r'碰撞前動能 $=\frac{1}{2}(1.0)(0.60)^2=%s$ J \quad 1\\碰撞後動能 $=\frac{1}{2}(1.0)(0.60)^2=%s$ J，相同，是彈性碰撞 \quad 1' % (sf(KE(m, u), 2), sf(KE(m, u), 2)),
       r'KE before $=\frac{1}{2}(1.0)(0.60)^2=%s$ J \quad 1\\KE after $=\frac{1}{2}(1.0)(0.60)^2=%s$ J, the same, so it is elastic \quad 1' % (sf(KE(m, u), 2), sf(KE(m, u), 2)), '1+1'),
     P(1, 2, r'哪一次實驗是完全非彈性碰撞？', r'Which trial is a perfectly inelastic collision?',
       r'第一次（魔術貼，兩車黏在一起） \quad 1', r'The first trial (Velcro: the trolleys stick together) \quad 1', '1')]))

# ---------------- 碰撞 coll：S 7 ----------------
# L-S1 易：子彈射入木塊的動能損失
mb, M, ub = 0.010, 1.99, 300.0
v = mb * ub / (mb + M)
dK = KE(mb, ub) - KE(mb + M, v)
Q.append(s(T, 1, 2, 3,
    r'一粒質量 0.010 kg 的子彈以 300 m s$^{-1}$ 水平射入一塊靜止在光滑水平面上、質量 1.99 kg 的木塊，並留在木塊內。求碰撞中損失的動能。',
    r'A bullet of mass 0.010 kg moving horizontally at 300 m s$^{-1}$ is fired into a wooden block of mass 1.99 kg at rest on a smooth horizontal surface, and stays inside. Find the kinetic energy lost in the collision.',
    r'$0.010(300)=2.00v$，$v=%s$ %s \quad 1M\\損失 $=\frac{1}{2}(0.010)(300)^2-\frac{1}{2}(2.00)(%s)^2=%s$ J \quad 1A' % (sf(v, 2), MS, sf(v, 2), sf(dK)),
    r'$0.010(300)=2.00v$, $v=%s$ %s \quad 1M\\Loss $=\frac{1}{2}(0.010)(300)^2-\frac{1}{2}(2.00)(%s)^2=%s$ J \quad 1A' % (sf(v, 2), MS, sf(v, 2), sf(dK))))

# L-S2 中：由數據判斷彈性
mA, uA, vA, mB, vB = 0.40, 1.5, -0.30, 0.60, 1.2
K0, K1 = KE(mA, uA), KE(mA, vA) + KE(mB, vB)
assert abs(mA * uA - (mA * vA + mB * vB)) < 1e-9 and abs(K0 - K1) < 1e-9
Q.append(s(T, 2, 3, 4,
    r'小車 A（0.40 kg）以 1.5 m s$^{-1}$ 撞向靜止的小車 B（0.60 kg）。碰撞後 A 以 0.30 m s$^{-1}$ 反彈，B 以 1.2 m s$^{-1}$ 向前運動。證明總動量守恆，並判斷這是否彈性碰撞。',
    r'Trolley A (0.40 kg) moving at 1.5 m s$^{-1}$ hits a stationary trolley B (0.60 kg). After the collision A rebounds at 0.30 m s$^{-1}$ and B moves forwards at 1.2 m s$^{-1}$. Show that the total momentum is conserved and decide whether the collision is elastic.',
    r'動量：前 $0.40(1.5)=0.60$，後 $0.40(-0.30)+0.60(1.2)=0.60$ %s \quad 1\\動能：前 $\frac{1}{2}(0.40)(1.5)^2=%s$ J，後 $\frac{1}{2}(0.40)(0.30)^2+\frac{1}{2}(0.60)(1.2)^2=%s$ J \quad 1M\\總動能不變，是彈性碰撞 \quad 1A' % (KMS, sf(K0, 2), sf(K1, 2)),
    r'Momentum: before $0.40(1.5)=0.60$, after $0.40(-0.30)+0.60(1.2)=0.60$ %s \quad 1\\KE: before $\frac{1}{2}(0.40)(1.5)^2=%s$ J, after $\frac{1}{2}(0.40)(0.30)^2+\frac{1}{2}(0.60)(1.2)^2=%s$ J \quad 1M\\Total KE unchanged: elastic \quad 1A' % (KMS, sf(K0, 2), sf(K1, 2))))

# L-S3 中：相向運動的彈簧緩衝
mA, uA, mB, uB = 2.5, 2.0, 1.5, -2.0
vc = (mA * uA + mB * uB) / (mA + mB)
Em = KE(mA, uA) + KE(mB, uB) - KE(mA + mB, vc)
Q.append(s(T, 2, 3, 4,
    r'在光滑軌道上，小車 A（2.5 kg）以 2.0 m s$^{-1}$ 向右運動，小車 B（1.5 kg）以 2.0 m s$^{-1}$ 向左運動。兩車之間有一條輕彈簧緩衝。求彈簧儲存的最大彈性勢能。',
    r'On a smooth track, trolley A (2.5 kg) moves to the right at 2.0 m s$^{-1}$ and trolley B (1.5 kg) moves to the left at 2.0 m s$^{-1}$. A light spring between them acts as a buffer. Find the maximum elastic potential energy stored in the spring.',
    r'壓縮最多時速度相同：$2.5(2.0)+1.5(-2.0)=4.0v$，$v=%s$ %s \quad 1M\\前：$\frac{1}{2}(2.5)(2.0)^2+\frac{1}{2}(1.5)(2.0)^2=%s$ J；此時：$\frac{1}{2}(4.0)(%s)^2=%s$ J \quad 1M\\最大彈性勢能 $=%s$ J \quad 1A' % (sf(vc, 2), MS, sf(KE(mA, uA) + KE(mB, uB)), sf(vc, 2), sf(KE(mA + mB, vc), 2), sf(Em)),
    r'Same velocity at maximum compression: $2.5(2.0)+1.5(-2.0)=4.0v$, $v=%s$ %s \quad 1M\\Initial: $\frac{1}{2}(2.5)(2.0)^2+\frac{1}{2}(1.5)(2.0)^2=%s$ J; at that instant: $\frac{1}{2}(4.0)(%s)^2=%s$ J \quad 1M\\Maximum elastic PE $=%s$ J \quad 1A' % (sf(vc, 2), MS, sf(KE(mA, uA) + KE(mB, uB)), sf(vc, 2), sf(KE(mA + mB, vc), 2), sf(Em))))

# L-S4 易：撞牆反彈的動能損失
u, v = 6.0, 4.5
pc = (1 - (v / u) ** 2) * 100
Q.append(s(T, 1, 2, 3,
    r'一個球以 6.0 m s$^{-1}$ 垂直撞向牆壁，以 4.5 m s$^{-1}$ 反彈。撞擊中損失了原有動能的百分之幾？',
    r'A ball hits a wall perpendicularly at 6.0 m s$^{-1}$ and rebounds at 4.5 m s$^{-1}$. What percentage of its original kinetic energy is lost in the impact?',
    r'$\dfrac{\frac{1}{2}m(4.5)^2}{\frac{1}{2}m(6.0)^2}=%s$ \quad 1M\\損失 $%s\%%$ \quad 1A' % (sf((v / u) ** 2, 4), sf(pc)),
    r'$\dfrac{\frac{1}{2}m(4.5)^2}{\frac{1}{2}m(6.0)^2}=%s$ \quad 1M\\Loss $=%s\%%$ \quad 1A' % (sf((v / u) ** 2, 4), sf(pc))))

# L-S5 難：子彈射入木塊後在粗糙面滑行
mb, M, ub, f = 0.015, 2.485, 250.0, 6.0
v = mb * ub / (mb + M)
dist = KE(mb + M, v) / f
Q.append(s(T, 3, 3, 4,
    r'一粒質量 0.015 kg 的子彈以 250 m s$^{-1}$ 水平射入一塊靜止在水平桌面上、質量 2.485 kg 的木塊，並留在木塊內。之後木塊在桌面上滑行，所受的摩擦力為 6.0 N（恆定）。求木塊滑行的距離。',
    r'A bullet of mass 0.015 kg moving horizontally at 250 m s$^{-1}$ is fired into a wooden block of mass 2.485 kg at rest on a horizontal table, and stays inside. The block then slides on the table against a constant friction of 6.0 N. Find the distance the block slides.',
    r'$0.015(250)=2.50v$，$v=%s$ %s \quad 1M\\$6.0s=\frac{1}{2}(2.50)(%s)^2$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(v, 2), MS, sf(v, 2), sf(dist)),
    r'$0.015(250)=2.50v$, $v=%s$ %s \quad 1M\\$6.0s=\frac{1}{2}(2.50)(%s)^2$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(v, 2), MS, sf(v, 2), sf(dist))))

# L-S6 中：光閘求 mB 並證明彈性
mA, d, t = 0.20, 0.050, 0.0250
u = d / t
Q.append(s(T, 2, 3, 4,
    r'滑車 A（0.20 kg）及滑車 B 頂部各裝有長 5.0 cm 的卡紙。A 的卡紙通過光閘 1 需時 0.0250 s，然後撞向靜止的 B。碰撞後 A 停下，B 的卡紙通過光閘 2 需時 0.0250 s。求 B 的質量，並證明這是彈性碰撞。（忽略摩擦。）',
    r'Gliders A (0.20 kg) and B each carry a card of length 5.0 cm. A’s card takes 0.0250 s to pass light gate 1; A then hits the stationary B. After the collision A stops and B’s card takes 0.0250 s to pass light gate 2. Find the mass of B and show that the collision is elastic. (Neglect friction.)',
    r'$u_A=v_B=\dfrac{0.050}{0.0250}=%s$ %s \quad 1A\\$0.20(%s)=m_B(%s)$，$m_B=0.20$ kg \quad 1A\\動能：前後都是 $\frac{1}{2}(0.20)(%s)^2=%s$ J，彈性碰撞 \quad 1' % (sf(u, 2), MS, sf(u, 2), sf(u, 2), sf(u, 2), sf(KE(mA, u), 2)),
    r'$u_A=v_B=\dfrac{0.050}{0.0250}=%s$ %s \quad 1A\\$0.20(%s)=m_B(%s)$, $m_B=0.20$ kg \quad 1A\\KE is $\frac{1}{2}(0.20)(%s)^2=%s$ J both before and after: elastic \quad 1' % (sf(u, 2), MS, sf(u, 2), sf(u, 2), sf(u, 2), sf(KE(mA, u), 2))))

# L-S7 中：完全非彈性碰撞的動能損失百分比
m1, u1, m2 = 1000.0, 20.0, 1500.0
v = m1 * u1 / (m1 + m2)
pc = (1 - KE(m1 + m2, v) / KE(m1, u1)) * 100
Q.append(s(T, 2, 2, 3,
    r'一輛質量 1000 kg 的汽車以 20 m s$^{-1}$ 撞向一輛停定、質量 1500 kg 的汽車，兩車扣在一起。碰撞中損失了原有動能的百分之幾？',
    r'A car of mass 1000 kg moving at 20 m s$^{-1}$ crashes into a stationary car of mass 1500 kg and the two lock together. What percentage of the original kinetic energy is lost?',
    r'$1000(20)=2500v$，$v=%s$ %s \quad 1M\\損失 $=\dfrac{\frac{1}{2}(1000)(20)^2-\frac{1}{2}(2500)(%s)^2}{\frac{1}{2}(1000)(20)^2}=%s\%%$ \quad 1A' % (sf(v, 2), MS, sf(v, 2), sf(pc, 2)),
    r'$1000(20)=2500v$, $v=%s$ %s \quad 1M\\Loss $=\dfrac{\frac{1}{2}(1000)(20)^2-\frac{1}{2}(2500)(%s)^2}{\frac{1}{2}(1000)(20)^2}=%s\%%$ \quad 1A' % (sf(v, 2), MS, sf(v, 2), sf(pc, 2))))

# =====================================================================
# 衝量與 F–t 圖 impulse：MC 16
# =====================================================================
T = 'impulse'
NS = 'N s'


def Ft(L, xr, yr, series, ms=False, **k):
    return graph(L, xr, yr, LAB[L]['tms' if ms else 't'], LAB[L]['F'], series, **k)


# I-MC1 易：三角形 F–t 圖面積
Imp = 0.5 * 400 * 0.020
Q.append(mc(T, 1,
    r'下圖顯示一個物體在撞擊期間所受的力 $F$ 隨時間 $t$ 的變化。物體所受的衝量是多少？',
    r'The figure shows how the force $F$ acting on an object varies with time $t$ during an impact. What is the impulse on the object?',
    '%s N s' % sf(Imp, 2), ['%s N s' % sf(2 * Imp, 2), '%s N s' % sf(Imp / 2, 2), '%s N s' % sf(0.5 * 400 * 20, 2)],
    r'衝量 = 圖下面積 $=\frac{1}{2}(400)(20\times10^{-3})=%s$ N s。@1：漏了 $\frac{1}{2}$；@2：多除了 2；@3：ms 沒有換算為 s。' % sf(Imp, 2),
    r'Impulse = area under the graph $=\frac{1}{2}(400)(20\times10^{-3})=%s$ N s. @1: the $\frac{1}{2}$ omitted; @2: divided by 2 again; @3: ms not converted to s.' % sf(Imp, 2),
    **{'fig_' + L: Ft(L, (24, 2), (0, 500, 50), [([(0, 0), (10, 400), (20, 0), (24, 0)], None, None, None)], ms=True, xe=2, ye=2)
       for L in ('zh', 'en')}))

# I-MC2 易：衝量的單位
Q.append(mc(T, 1,
    r'衝量的單位 N s 與下列哪一個單位相同？',
    r'The unit of impulse, N s, is equivalent to which of the following units?',
    r'kg m s$^{-1}$', [r'kg m s$^{-2}$', r'N s$^{-1}$', r'J s'],
    r'$1\text{ N}=1\text{ kg m s}^{-2}$，所以 $1\text{ N s}=1\text{ kg m s}^{-1}$，即動量的單位（衝量 = 動量改變）。@1 是力的單位；@2、@3 不是衝量的單位。',
    r'$1\text{ N}=1\text{ kg m s}^{-2}$, so $1\text{ N s}=1\text{ kg m s}^{-1}$, the unit of momentum (impulse = change in momentum). @1 is the unit of force; @2 and @3 are not units of impulse.'))

# I-MC3 中：梯形 F–t 圖求末速
m = 0.50
Imp = 0.5 * 0.1 * 6 + 0.2 * 6 + 0.5 * 0.1 * 6
v = Imp / m
Q.append(mc(T, 2,
    r'一輛質量 0.50 kg 的小車原本靜止在光滑水平軌道上。數據記錄器的力感應器量度推動小車的力，所得的 $F$–$t$ 圖如下。推力停止後小車的速率是多少？',
    r'A trolley of mass 0.50 kg is initially at rest on a smooth horizontal track. A force sensor connected to a data logger measures the pushing force on the trolley and gives the $F$–$t$ graph below. What is the speed of the trolley after the push?',
    U(v, 2), [U(6 * 0.4 / m, 2), U(Imp, 2), U(6 * 0.2 / m, 2)],
    r'衝量 = 梯形面積 $=\frac{1}{2}(0.10)(6.0)+(0.20)(6.0)+\frac{1}{2}(0.10)(6.0)=%s$ N s；$v=\dfrac{%s}{0.50}=%s$ %s。@1：把整段當作 6.0 N 的長方形；@2：把衝量數值當作速率；@3：只計中間的長方形。' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    r'Impulse = area of the trapezium $=\frac{1}{2}(0.10)(6.0)+(0.20)(6.0)+\frac{1}{2}(0.10)(6.0)=%s$ N s; $v=\dfrac{%s}{0.50}=%s$ %s. @1: whole duration treated as a 6.0 N rectangle; @2: the value of the impulse taken as the speed; @3: only the middle rectangle counted.' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    **{'fig_' + L: Ft(L, (0.5, 0.05), (0, 8, 1), [([(0, 0), (0.1, 6), (0.3, 6), (0.4, 0), (0.5, 0)], None, None, None)], xe=2)
       for L in ('zh', 'en')}))

# I-MC4 中：反彈求最大力
m, u, v, tc = 0.20, 8.0, 6.0, 0.040
dp = m * (u + v)
F0 = 2 * dp / tc
Q.append(mc(T, 2,
    r'一個質量 0.20 kg 的球以 8.0 m s$^{-1}$ 垂直撞牆，以 6.0 m s$^{-1}$ 反彈。球與牆接觸 0.040 s，期間牆對球的力隨時間的變化可視為一個三角形（由零升至最大值再跌回零）。這個力的最大值是多少？',
    r'A ball of mass 0.20 kg hits a wall perpendicularly at 8.0 m s$^{-1}$ and rebounds at 6.0 m s$^{-1}$. The ball is in contact with the wall for 0.040 s, and the force of the wall on the ball varies with time as a triangle (rising from zero to a maximum and falling back to zero). What is the maximum value of this force?',
    '%s N' % sf(F0), ['%s N' % sf(dp / tc), '%s N' % sf(2 * m * (u - v) / tc), '%s N' % sf(m * (u - v) / tc)],
    r'$\Delta p=0.20[6.0-(-8.0)]=%s$ N s。三角形面積 $=\frac{1}{2}F_0(0.040)=%s$，$F_0=%s$ N。@1：平均力（漏了三角形的 $\frac{1}{2}$）；@2：反彈速度沒有加負號；@3：兩個錯誤都犯了。' % (sf(dp, 2), sf(dp, 2), sf(F0)),
    r'$\Delta p=0.20[6.0-(-8.0)]=%s$ N s. Triangle area $=\frac{1}{2}F_0(0.040)=%s$, $F_0=%s$ N. @1: the average force (the $\frac{1}{2}$ of the triangle omitted); @2: the sign of the rebound velocity omitted; @3: both mistakes made.' % (sf(dp, 2), sf(dp, 2), sf(F0))))

# I-MC5 中：反方向衝量後的速度
m, u = 0.40, -3.0
Imp = 0.5 * 40 * 0.10
v = (m * u + Imp) / m
Q.append(mc(T, 2,
    r'一個質量 0.40 kg 的冰球在光滑冰面上以 3.0 m s$^{-1}$ 向左滑行。球棍對冰球施加一個向右的力，力隨時間的變化如下圖所示。之後冰球的速度是多少？',
    r'An ice puck of mass 0.40 kg slides to the left at 3.0 m s$^{-1}$ on smooth ice. A hockey stick exerts a force to the right on the puck, which varies with time as shown. What is the velocity of the puck afterwards?',
    ('%s %s，向右' % (sf(v, 2), MS), '%s %s to the right' % (sf(v, 2), MS)),
    [('%s %s，向右' % (sf((Imp - m * u) / m, 2), MS), '%s %s to the right' % (sf((Imp - m * u) / m, 2), MS)),
     ('%s %s，向右' % (sf(Imp / m, 2), MS), '%s %s to the right' % (sf(Imp / m, 2), MS)),
     ('%s %s，向左' % (sf(v, 2), MS), '%s %s to the left' % (sf(v, 2), MS))],
    r'取向右為正。衝量 $=\frac{1}{2}(40)(0.10)=%s$ N s。$0.40v-0.40(-3.0)=%s$，$v=%s$ %s（向右）。@1：初速沒有加負號；@2：忽略了冰球原有的動量；@3：方向錯。' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    r'Take rightwards as positive. Impulse $=\frac{1}{2}(40)(0.10)=%s$ N s. $0.40v-0.40(-3.0)=%s$, $v=%s$ %s (to the right). @1: negative sign of the initial velocity omitted; @2: the initial momentum ignored; @3: wrong direction.' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    **{'fig_' + L: Ft(L, (0.12, 0.01), (0, 50, 5), [([(0, 0), (0.05, 40), (0.10, 0), (0.12, 0)], None, None, None)], xe=2, ye=2)
       for L in ('zh', 'en')}))

# I-MC6 難：落在力板上反彈求平均力（含重量）
m, h1, h2, tc = 0.058, 1.80, 1.25, 0.012
v1, v2 = math.sqrt(2 * g * h1), math.sqrt(2 * g * h2)
Fnet = m * (v1 + v2) / tc
F = Fnet + m * g
Q.append(mc(T, 3,
    r'一個質量 0.058 kg 的網球從 1.80 m 高處由靜止落在力板上，反彈至 1.25 m 高。網球與力板接觸 0.012 s。接觸期間力板對網球的平均力是多少？（忽略空氣阻力。）' + GZ,
    r'A tennis ball of mass 0.058 kg is dropped from rest from a height of 1.80 m onto a force plate and rebounds to a height of 1.25 m. The ball is in contact with the plate for 0.012 s. What is the average force exerted by the plate on the ball during the contact? (Neglect air resistance.) ' + GE,
    '%s N' % sf(F), ['%s N' % sf(Fnet), '%s N' % sf(Fnet - m * g), '%s N' % sf(m * (v1 - v2) / tc + m * g)],
    r'$v_1=\sqrt{2g(1.80)}=%s$ %s（向下），$v_2=\sqrt{2g(1.25)}=%s$ %s（向上）。淨力 $=\dfrac{0.058(%s+%s)}{0.012}=%s$ N（向上）。淨力 $=F-mg$，$F=%s+%s=%s$ N。@1：漏了重量（這是淨力）；@2：把重量減去；@3：反彈速度沒有改號。' % (sf(v1), MS, sf(v2), MS, sf(v1), sf(v2), sf(Fnet), sf(Fnet), sf(m * g), sf(F)),
    r'$v_1=\sqrt{2g(1.80)}=%s$ %s (down), $v_2=\sqrt{2g(1.25)}=%s$ %s (up). Net force $=\dfrac{0.058(%s+%s)}{0.012}=%s$ N (up). Net force $=F-mg$, so $F=%s+%s=%s$ N. @1: weight omitted (this is the net force); @2: weight subtracted; @3: the sign of the rebound velocity not changed.' % (sf(v1), MS, sf(v2), MS, sf(v1), sf(v2), sf(Fnet), sf(Fnet), sf(m * g), sf(F))))

# I-MC7 中：撞硬牆反彈與撞軟墊停下的 F–t 圖
HW = {'zh': ('硬牆', '軟墊'), 'en': ('hard wall', 'soft pad')}
Q.append(mc(T, 2,
    r'兩個相同、質量 0.20 kg 的球各以 10 m s$^{-1}$ 水平撞向牆壁：一個撞向硬牆後以相同速率反彈，另一個撞向牆上的軟墊後停下。下圖顯示兩球所受的力 $F$ 隨時間 $t$ 的變化。下列哪些描述正確？\\(1) 撞向硬牆的球的線圖下面積是另一條線圖的兩倍。\\(2) 撞向軟墊的球所受的最大力較小。\\(3) 撞向軟墊的球所受的衝量較大。',
    r'Two identical balls, each of mass 0.20 kg, move horizontally at 10 m s$^{-1}$ towards a wall. One hits a hard wall and rebounds at the same speed; the other hits a soft pad on the wall and stops. The figure shows how the force $F$ on each ball varies with time $t$. Which of the following statements are correct?\\(1) The area under the graph for the ball hitting the hard wall is twice that of the other graph.\\(2) The maximum force on the ball hitting the soft pad is smaller.\\(3) The impulse on the ball hitting the soft pad is larger.',
    st('12'), [st('1'), st('2'), st('123')],
    r'撞硬牆：$\Delta p=0.20[10-(-10)]=4.0$ N s；撞軟墊：$\Delta p=0.20(10)=2.0$ N s。由圖：$\frac{1}{2}(800)(0.010)=4.0$ N s，$\frac{1}{2}(100)(0.040)=2.0$ N s，面積是兩倍，(1) 對；撞軟墊的球所受的衝量較小，(3) 錯。軟墊延長了撞擊時間，最大力較小，(2) 對。',
    r'Hard wall: $\Delta p=0.20[10-(-10)]=4.0$ N s; soft pad: $\Delta p=0.20(10)=2.0$ N s. From the graph: $\frac{1}{2}(800)(0.010)=4.0$ N s and $\frac{1}{2}(100)(0.040)=2.0$ N s, so the area is twice as large: (1) is correct; the impulse on the ball hitting the pad is smaller, so (3) is wrong. The pad lengthens the impact time, so the maximum force is smaller: (2) is correct.',
    **{'fig_' + L: Ft(L, (45, 5), (0, 900, 100), [([(0, 0), (5, 800), (10, 0)], HW[L][0], (6.5, 760, 'right'), None),
                                                  ([(0, 0), (20, 100), (40, 0), (45, 0)], HW[L][1], (20, 100, 'above'), 'very thick,dashed')],
                     ms=True, xe=2, ye=2) for L in ('zh', 'en')}))

# I-MC8 易：由 v–t 圖求衝量
m = 1200.0
Imp = m * (25 - 10)
Q.append(mc(T, 1,
    r'一輛質量 1200 kg 的汽車煞車，其 $v$–$t$ 圖如下。煞車期間汽車所受衝量的量值是多少？',
    r'A car of mass 1200 kg brakes. Its $v$–$t$ graph is shown below. What is the magnitude of the impulse on the car during braking?',
    r'$%s$ N s' % sci(Imp, 2), [r'$%s$ N s' % sci(m * 25, 2), r'$%s$ N s' % sci(m * 10, 2), r'$%s$ N s' % sci(Imp / 5, 2)],
    r'衝量 = 動量改變 $=1200(25-10)=%s$ N s。@1：用了初速；@2：用了末速；@3：再除以時間，得出的是平均力。' % sci(Imp, 2),
    r'Impulse = change in momentum $=1200(25-10)=%s$ N s. @1: initial speed used; @2: final speed used; @3: divided by the time, giving the average force.' % sci(Imp, 2),
    **{'fig_' + L: graph(L, (8, 1), (0, 30, 5), LAB[L]['t'], LAB[L]['v'], [([(0, 25), (1, 25), (6, 10), (8, 10)], None, None, None)], u=0.5)
       for L in ('zh', 'en')}))

# I-MC9 中：高爾夫球最大力
m, v, tc = 0.045, 70.0, 0.60e-3
dp = m * v
F0 = 2 * dp / tc
Q.append(mc(T, 2,
    r'一個質量 0.045 kg 的高爾夫球原本靜止，被球桿擊中後以 70 m s$^{-1}$ 飛出。球與球桿接觸 0.60 ms，期間的 $F$–$t$ 圖可視為一個三角形。球桿對球的最大力約為多少？',
    r'A golf ball of mass 0.045 kg, initially at rest, leaves the club at 70 m s$^{-1}$. The ball is in contact with the club for 0.60 ms, and the $F$–$t$ graph during the contact may be taken as a triangle. What is the maximum force of the club on the ball?',
    r'$%s$ N' % sci(F0), [r'$%s$ N' % sci(dp / tc), '%s N' % sf(2 * dp / 0.60), '%s N' % sf(dp)],
    r'$\Delta p=0.045(70)=%s$ N s；$\frac{1}{2}F_0(0.60\times10^{-3})=%s$，$F_0=%s$ N。@1：平均力；@2：ms 沒有換算；@3：把衝量當作力。' % (sf(dp), sf(dp), sci(F0)),
    r'$\Delta p=0.045(70)=%s$ N s; $\frac{1}{2}F_0(0.60\times10^{-3})=%s$, $F_0=%s$ N. @1: the average force; @2: ms not converted; @3: the impulse taken as the force.' % (sf(dp), sf(dp), sci(F0))))

# I-MC10 中：正負兩段力
m = 1.5
Imp = 6 * 0.5 - 3 * 0.4
v = Imp / m
Q.append(mc(T, 2,
    r'一輛質量 1.5 kg 的小車原本靜止在光滑水平軌道上，受到一個沿軌道的力，力隨時間的變化如下圖所示（正值表示向前）。$t=0.9$ s 時小車的速度是多少？',
    r'A trolley of mass 1.5 kg is initially at rest on a smooth horizontal track. A force along the track acts on it and varies with time as shown (positive means forwards). What is the velocity of the trolley at $t=0.9$ s?',
    ('%s %s，向前' % (sf(v, 2), MS), '%s %s forwards' % (sf(v, 2), MS)),
    [('%s %s，向前' % (sf((6 * 0.5 + 3 * 0.4) / m, 2), MS), '%s %s forwards' % (sf((6 * 0.5 + 3 * 0.4) / m, 2), MS)),
     ('%s %s，向前' % (sf(6 * 0.5 / m, 2), MS), '%s %s forwards' % (sf(6 * 0.5 / m, 2), MS)),
     ('%s %s，向後' % (sf(v, 2), MS), '%s %s backwards' % (sf(v, 2), MS))],
    r'淨衝量 $=6(0.5)+(-3)(0.4)=%s$ N s（橫軸下方的面積是負值）；$v=\dfrac{%s}{1.5}=%s$ %s，向前。@1：把負面積當作正值相加；@2：只計第一段；@3：方向錯。' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    r'Net impulse $=6(0.5)+(-3)(0.4)=%s$ N s (area below the time axis is negative); $v=\dfrac{%s}{1.5}=%s$ %s forwards. @1: the negative area added as positive; @2: first part only; @3: wrong direction.' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    **{'fig_' + L: Ft(L, (1.0, 0.1), (-4, 8, 1), [([(0, 6), (0.5, 6), (0.5, -3), (0.9, -3), (0.9, 0), (1.0, 0)], None, None, None)], u=0.38, xe=2, ye=2)
       for L in ('zh', 'en')}))

# I-MC11 中：彈跳球 v–t 圖求動量改變
m = 0.80
ta = 5.0 / g
pts = [(0, 0), (ta, -5.0), (ta + 0.04, 4.0), (1.0, 4.0 - g * (1.0 - ta - 0.04))]
dp = m * (4.0 + 5.0)
Q.append(mc(T, 2,
    r'一個質量 0.80 kg 的球由靜止落下，撞地後反彈。運動感應器記錄了球的速度，所得的 $v$–$t$ 圖如下（取向上為正）。球與地面接觸期間，球的動量改變的量值是多少？',
    r'A ball of mass 0.80 kg is released from rest and rebounds from the ground. A motion sensor records its velocity and gives the $v$–$t$ graph below (upwards positive). What is the magnitude of the change in momentum of the ball during its contact with the ground?',
    '%s N s' % sf(dp, 2), ['%s N s' % sf(m * 1.0, 2), '%s N s' % sf(m * 5.0, 2), '%s N s' % sf(m * 4.0, 2)],
    r'由圖：撞地前 $-5.0$ %s，撞地後 $+4.0$ %s。$\Delta p=0.80[4.0-(-5.0)]=%s$ N s。@1：速度沒有考慮方向（$5.0-4.0$）；@2、@3：只用了一個速度。' % (MS, MS, sf(dp, 2)),
    r'From the graph: $-5.0$ %s before, $+4.0$ %s after. $\Delta p=0.80[4.0-(-5.0)]=%s$ N s. @1: directions ignored ($5.0-4.0$); @2, @3: only one velocity used.' % (MS, MS, sf(dp, 2)),
    **{'fig_' + L: graph(L, (1.0, 0.1), (-6, 5, 1), LAB[L]['t'], LAB[L]['v'], [(pts, None, None, None)], u=0.38, xe=2)
       for L in ('zh', 'en')}))

# I-MC12 中：網球拍判斷
Q.append(mc(T, 2,
    r'一個質量 0.060 kg 的網球以 20 m s$^{-1}$ 向左飛向球拍，被擊回後以 30 m s$^{-1}$ 向右飛出。下列哪些描述正確？\\(1) 球拍給網球的衝量向右。\\(2) 球拍給網球的衝量的量值是 0.60 N s。\\(3) 網球給球拍的衝量與球拍給網球的衝量大小相等、方向相反。',
    r'A tennis ball of mass 0.060 kg moves to the left at 20 m s$^{-1}$ towards a racket and is hit back to the right at 30 m s$^{-1}$. Which of the following statements are correct?\\(1) The impulse of the racket on the ball is to the right.\\(2) The magnitude of the impulse of the racket on the ball is 0.60 N s.\\(3) The impulse of the ball on the racket is equal in magnitude and opposite in direction to the impulse of the racket on the ball.',
    st('13'), [st('1'), st('12'), st('123')],
    r'取向右為正：衝量 $=0.060[30-(-20)]=+3.0$ N s，向右，(1) 對、(2) 錯（0.60 N s 是漏了負號的結果）。兩者之間的力是作用力與反作用力，作用時間相同，衝量大小相等、方向相反，(3) 對。',
    r'Taking rightwards as positive: impulse $=0.060[30-(-20)]=+3.0$ N s, to the right, so (1) is correct and (2) is wrong (0.60 N s results from omitting the negative sign). The forces between them are an action–reaction pair acting for the same time, so the impulses are equal and opposite: (3) is correct.'))

# I-MC13 難：曲線 F–t 圖數方格
F0, Tt = 4.0, 0.30
area = 2 / 3 * F0 * Tt
cpts = [(Tt * i / 40, F0 * (1 - (2 * i / 40 - 1) ** 2)) for i in range(41)]
Q.append(mc(T, 3,
    r'力感應器量度踢球時腳對一個小球的力，所得的 $F$–$t$ 圖如下。估計腳對球的衝量，最接近下列哪個數值？',
    r'A force sensor measures the force of a foot on a small ball during a kick and gives the $F$–$t$ graph below. Estimate the impulse of the foot on the ball. Which value is the closest?',
    '%s N s' % sf(area, 2), ['%s N s' % sf(0.5 * F0 * Tt, 2), '%s N s' % sf(F0 * Tt, 2), '%s N s' % sf(area / 2, 2)],
    r'數曲線下的方格：每小格代表 $0.5\times0.02=0.01$ N s，曲線下約有 80 格，衝量約 %s N s。@1：把曲線當作三角形（低估）；@2：把曲線當作長方形（高估）；@3：只計一半的方格。' % sf(area, 2),
    r'Count the squares under the curve: each small square represents $0.5\times0.02=0.01$ N s and there are about 80 squares, so the impulse is about %s N s. @1: curve treated as a triangle (underestimate); @2: curve treated as a rectangle (overestimate); @3: only half the squares counted.' % sf(area, 2),
    **{'fig_' + L: Ft(L, (0.32, 0.02), (0, 5, 0.5), [(cpts + [(0.32, 0)], None, None, None)], u=0.36, xe=5, ye=2)
       for L in ('zh', 'en')}))

# I-MC14 易：恆力衝量求速率
F, tt, m = 25.0, 0.40, 5.0
v = F * tt / m
Q.append(mc(T, 1,
    r'一架質量 5.0 kg 的雪橇原本靜止在光滑冰面上。一名學生以 25 N 的水平恆力推它 0.40 s。推完後雪橇的速率是多少？',
    r'A sledge of mass 5.0 kg is initially at rest on smooth ice. A student pushes it with a constant horizontal force of 25 N for 0.40 s. What is the speed of the sledge after the push?',
    U(v, 2), [U(F * tt, 2), U(F / (m * tt), 3), U(tt / m, 2)],
    r'$Ft=mv$：$25(0.40)=5.0v$，$v=%s$ %s。@1：把衝量數值當作速率；@2：$\dfrac{F}{mt}$ 的式子錯誤；@3：漏了力。' % (sf(v, 2), MS),
    r'$Ft=mv$: $25(0.40)=5.0v$, $v=%s$ %s. @1: the value of the impulse taken as the speed; @2: wrong expression $\dfrac{F}{mt}$; @3: the force left out.' % (sf(v, 2), MS)))

# I-MC15 中：踢球後的動能
m = 0.43
Imp = 0.5 * 900 * 0.010
v = Imp / m
Kc = 0.5 * m * v ** 2
vw = 2 * Imp / m
Q.append(mc(T, 2,
    r'一個質量 0.43 kg 的足球原本靜止，被踢時所受的力如下圖所示。足球離開腳時的動能是多少？',
    r'A football of mass 0.43 kg is initially at rest. The force on it during a kick is shown below. What is the kinetic energy of the ball when it leaves the foot?',
    '%s J' % sf(Kc), ['%s J' % sf(0.5 * m * vw ** 2), '%s J' % sf(m * v ** 2), '%s J' % sf(0.5 * m * v)],
    r'衝量 $=\frac{1}{2}(900)(0.010)=%s$ N s；$v=\dfrac{%s}{0.43}=%s$ %s；$E_k=\frac{1}{2}(0.43)(%s)^2=%s$ J。@1：計面積時漏了 $\frac{1}{2}$；@2：動能漏了 $\frac{1}{2}$；@3：速率沒有平方。' % (sf(Imp, 2), sf(Imp, 2), sf(v), MS, sf(v), sf(Kc)),
    r'Impulse $=\frac{1}{2}(900)(0.010)=%s$ N s; $v=\dfrac{%s}{0.43}=%s$ %s; $E_k=\frac{1}{2}(0.43)(%s)^2=%s$ J. @1: the $\frac{1}{2}$ of the triangle omitted; @2: the $\frac{1}{2}$ in KE omitted; @3: speed not squared.' % (sf(Imp, 2), sf(Imp, 2), sf(v), MS, sf(v), sf(Kc)),
    **{'fig_' + L: Ft(L, (12, 1), (0, 1000, 100), [([(0, 0), (5, 900), (10, 0), (12, 0)], None, None, None)], ms=True, u=0.4, xe=2, ye=2)
       for L in ('zh', 'en')}))

# I-MC16 難：撞向力感應器反彈並判斷彈性
m, u = 0.75, 0.80
Imp = 0.5 * 12 * 0.15
v = Imp / m - u
K0, K1 = KE(m, u), KE(m, v)
Q.append(mc(T, 3,
    r'一輛質量 0.75 kg 的小車以 0.80 m s$^{-1}$ 撞向固定在牆上的力感應器後反彈。力感應器所得的 $F$–$t$ 圖如下。小車反彈的速率是多少？這次碰撞是否彈性碰撞？',
    r'A trolley of mass 0.75 kg moving at 0.80 m s$^{-1}$ hits a force sensor fixed to a wall and rebounds. The force sensor gives the $F$–$t$ graph below. What is the rebound speed of the trolley, and is the collision elastic?',
    ('%s %s；非彈性碰撞' % (sf(v, 2), MS), '%s %s; inelastic' % (sf(v, 2), MS)),
    [('%s %s；彈性碰撞' % (sf(v, 2), MS), '%s %s; elastic' % (sf(v, 2), MS)),
     ('%s %s；彈性碰撞' % (sf(Imp / m, 2), MS), '%s %s; elastic' % (sf(Imp / m, 2), MS)),
     ('%s %s；非彈性碰撞' % (sf(Imp / m + u, 2), MS), '%s %s; inelastic' % (sf(Imp / m + u, 2), MS))],
    r'衝量 $=\frac{1}{2}(12)(0.15)=%s$ N s（向外）。取向外為正：$0.75v-0.75(-0.80)=%s$，$v=%s$ %s。動能由 %s J 減至 %s J，是非彈性碰撞。@1：沒有比較動能；@2：忽略了原有的動量；@3：把初動量加錯方向。' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS, sf(K0, 2), sf(K1, 2)),
    r'Impulse $=\frac{1}{2}(12)(0.15)=%s$ N s (away from the wall). Taking away from the wall as positive: $0.75v-0.75(-0.80)=%s$, $v=%s$ %s. KE drops from %s J to %s J, so it is inelastic. @1: KE not compared; @2: initial momentum ignored; @3: initial momentum added in the wrong direction.' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS, sf(K0, 2), sf(K1, 2)),
    **{'fig_' + L: Ft(L, (0.2, 0.025), (0, 14, 2), [([(0, 0), (0.075, 12), (0.15, 0), (0.2, 0)], None, None, None)], u=0.5, xe=2)
       for L in ('zh', 'en')}))

# ---------------- 衝量 impulse：SQ 10 ----------------
T = 'impulse'

# I-SQ1 易：三角形 F–t 圖
m = 0.25
Imp = 0.5 * 15 * 0.040
v = Imp / m
Q.append(sq(T, 1,
    r'一個質量 0.25 kg 的冰球原本靜止在光滑冰面上。力感應器量度球棍對冰球的力，所得的 $F$–$t$ 圖如下。',
    r'An ice puck of mass 0.25 kg is initially at rest on smooth ice. A force sensor measures the force of a hockey stick on the puck and gives the $F$–$t$ graph below.',
    [P(2, 3, r'求球棍對冰球的衝量。', r'Find the impulse of the stick on the puck.',
       r'衝量 = 面積 $=\frac{1}{2}(15)(40\times10^{-3})$ \quad 1M\\$=%s$ N s \quad 1A' % sf(Imp, 2),
       r'Impulse = area $=\frac{1}{2}(15)(40\times10^{-3})$ \quad 1M\\$=%s$ N s \quad 1A' % sf(Imp, 2), '1M+1A'),
     P(2, 3, r'求冰球被擊後的速率。', r'Find the speed of the puck after being hit.',
       r'$%s=0.25v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Imp, 2), sf(v, 2), MS), r'$%s=0.25v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Imp, 2), sf(v, 2), MS), '1M+1A'),
     P(1, 2, r'解釋為何 $F$–$t$ 圖下的面積等於冰球的動量改變。', r'Explain why the area under the $F$–$t$ graph equals the change in momentum of the puck.',
       r'在很短時間 $\Delta t$ 內 $F\Delta t=\Delta p$，面積是所有 $F\Delta t$ 之和，即總動量改變 \quad 1',
       r'In a short time $\Delta t$, $F\Delta t=\Delta p$; the area is the sum of all $F\Delta t$, i.e. the total change in momentum \quad 1', '1')],
    **{'fig_' + L: Ft(L, (50, 5), (0, 20, 2), [([(0, 0), (20, 15), (40, 0), (50, 0)], None, None, None)], ms=True, xe=2, ye=2)
       for L in ('zh', 'en')}))

# I-SQ2 中：發球
m = 0.057
Imp = 0.5 * 600 * 4.0e-3
v = Imp / m
Fav = Imp / 4.0e-3
F2 = 2 * Imp / 6.0e-3
Q.append(sq(T, 2,
    r'網球員發球時，球拍擊中一個原本差不多靜止、質量 0.057 kg 的網球。球拍對球的力隨時間的變化如下圖所示。',
    r'When a tennis player serves, the racket hits a ball of mass 0.057 kg which is almost at rest. The force of the racket on the ball varies with time as shown.',
    [P(2, 3, r'求球拍對球的衝量。', r'Find the impulse of the racket on the ball.',
       r'$\frac{1}{2}(600)(4.0\times10^{-3})$ \quad 1M\\$=%s$ N s \quad 1A' % sf(Imp, 2), r'$\frac{1}{2}(600)(4.0\times10^{-3})$ \quad 1M\\$=%s$ N s \quad 1A' % sf(Imp, 2), '1M+1A'),
     P(1, 2, r'求網球離開球拍時的速率。', r'Find the speed of the ball as it leaves the racket.',
       r'$v=\dfrac{%s}{0.057}=%s$ %s \quad 1A' % (sf(Imp, 2), sf(v), MS), r'$v=\dfrac{%s}{0.057}=%s$ %s \quad 1A' % (sf(Imp, 2), sf(v), MS), '1A'),
     P(1, 2, r'求球拍對球的平均力。', r'Find the average force of the racket on the ball.',
       r'$\bar{F}=\dfrac{%s}{4.0\times10^{-3}}=%s$ N \quad 1A' % (sf(Imp, 2), sf(Fav)), r'$\bar{F}=\dfrac{%s}{4.0\times10^{-3}}=%s$ N \quad 1A' % (sf(Imp, 2), sf(Fav)), '1A'),
     P(2, 3, r'球員換上拉得較鬆的球拍，接觸時間增至 6.0 ms，而網球得到相同的衝量。假設 $F$–$t$ 圖仍是三角形，求新的最大力。',
       r'The player uses a racket with looser strings. The contact time increases to 6.0 ms and the ball receives the same impulse. Assuming the $F$–$t$ graph is still a triangle, find the new maximum force.',
       r'$\frac{1}{2}F_0(6.0\times10^{-3})=%s$ \quad 1M\\$F_0=%s$ N \quad 1A' % (sf(Imp, 2), sf(F2)),
       r'$\frac{1}{2}F_0(6.0\times10^{-3})=%s$ \quad 1M\\$F_0=%s$ N \quad 1A' % (sf(Imp, 2), sf(F2)), '1M+1A')],
    **{'fig_' + L: Ft(L, (5, 0.5), (0, 700, 100), [([(0, 0), (2, 600), (4, 0), (5, 0)], None, None, None)], ms=True, xe=2)
       for L in ('zh', 'en')}))

# I-SQ3 難：力板跳高
W = 600.0
m = W / g
A = 0.5 * (600 + 1200) * 0.1 + 1200 * 0.2 + 0.5 * 1200 * 0.1
Jnet = A - W * 0.4
v = Jnet / m
hh = v ** 2 / (2 * g)
Q.append(sq(T, 3,
    r'一名重 600 N 的學生站在力板上，然後垂直向上起跳。力板量度地面對學生的力 $F$，所得的 $F$–$t$ 圖如下；$t=0.40$ s 時學生離開力板。' + GZ,
    r'A student of weight 600 N stands on a force plate and then jumps vertically upwards. The force plate measures the force $F$ of the ground on the student and gives the $F$–$t$ graph below; the student leaves the plate at $t=0.40$ s. ' + GE,
    [P(1, 2, r'求學生的質量。', r'Find the mass of the student.',
       r'$m=\dfrac{600}{9.81}=%s$ kg \quad 1A' % sf(m), r'$m=\dfrac{600}{9.81}=%s$ kg \quad 1A' % sf(m), '1A'),
     P(2, 3, r'求由 $t=0$ 至 $t=0.40$ s 期間學生所受的淨衝量。', r'Find the net impulse on the student from $t=0$ to $t=0.40$ s.',
       r'$F$ 的面積 $=\frac{1}{2}(600+1200)(0.10)+1200(0.20)+\frac{1}{2}(1200)(0.10)=%s$ N s \quad 1M\\淨衝量 $=%s-600(0.40)=%s$ N s（向上） \quad 1A' % (sf(A), sf(A), sf(Jnet)),
       r'Area under $F$ $=\frac{1}{2}(600+1200)(0.10)+1200(0.20)+\frac{1}{2}(1200)(0.10)=%s$ N s \quad 1M\\Net impulse $=%s-600(0.40)=%s$ N s (upwards) \quad 1A' % (sf(A), sf(A), sf(Jnet)), '1M+1A'),
     P(1, 2, r'求學生離開力板時的速率。', r'Find the speed of the student when leaving the plate.',
       r'$v=\dfrac{%s}{%s}=%s$ %s \quad 1A' % (sf(Jnet), sf(m), sf(v), MS), r'$v=\dfrac{%s}{%s}=%s$ %s \quad 1A' % (sf(Jnet), sf(m), sf(v), MS), '1A'),
     P(2, 3, r'求學生離開力板後重心可再上升的高度。', r'Find the height through which the student’s centre of gravity rises after leaving the plate.',
       r'$h=\dfrac{v^2}{2g}=\dfrac{%s^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(v), sf(hh)),
       r'$h=\dfrac{v^2}{2g}=\dfrac{%s^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(v), sf(hh)), '1M+1A')],
    **{'fig_' + L: Ft(L, (0.5, 0.05), (0, 1400, 100), [([(0, 600), (0.1, 1200), (0.3, 1200), (0.4, 0), (0.5, 0)], None, None, None),
                                                      ([(0, 600), (0.5, 600)], None, None, 'thick,dashed')],
                      u=0.32, xe=2, ye=2, notes=[(0.5, 600, ('重量' if L == 'zh' else 'weight'), 'right')]) for L in ('zh', 'en')}))

# I-SQ4 中：彈跳球求地面平均力
m, v1, v2, tc = 0.15, 4.0, 3.0, 0.050
ta = v1 / g
pts = [(0, 0), (ta, -v1), (ta + tc, v2), (1.0, v2 - g * (1.0 - ta - tc))]
dp = m * (v1 + v2)
Fn = dp / tc
Ff = Fn + m * g
Q.append(sq(T, 2,
    r'一個質量 0.15 kg 的球由靜止落下，撞地後反彈。運動感應器記錄了球的速度，所得的 $v$–$t$ 圖如下（取向上為正）。球與地面接觸的時間為 0.050 s。' + GZ,
    r'A ball of mass 0.15 kg is released from rest and rebounds from the floor. A motion sensor records its velocity and gives the $v$–$t$ graph below (upwards positive). The ball is in contact with the floor for 0.050 s. ' + GE,
    [P(2, 3, r'求球與地面接觸期間的動量改變。', r'Find the change in momentum of the ball during its contact with the floor.',
       r'$\Delta p=0.15[3.0-(-4.0)]$ \quad 1M\\$=%s$ N s，向上 \quad 1A' % sf(dp, 3), r'$\Delta p=0.15[3.0-(-4.0)]$ \quad 1M\\$=%s$ N s upwards \quad 1A' % sf(dp, 3), '1M+1A'),
     P(1, 2, r'求接觸期間球所受的平均淨力。', r'Find the average net force on the ball during the contact.',
       r'$\dfrac{%s}{0.050}=%s$ N（向上） \quad 1A' % (sf(dp, 3), sf(Fn)), r'$\dfrac{%s}{0.050}=%s$ N (upwards) \quad 1A' % (sf(dp, 3), sf(Fn)), '1A'),
     P(2, 3, r'求接觸期間地面對球的平均力。', r'Find the average force of the floor on the ball during the contact.',
       r'$R-mg=%s$ \quad 1M\\$R=%s+0.15(9.81)=%s$ N \quad 1A' % (sf(Fn), sf(Fn), sf(Ff)),
       r'$R-mg=%s$ \quad 1M\\$R=%s+0.15(9.81)=%s$ N \quad 1A' % (sf(Fn), sf(Fn), sf(Ff)), '1M+1A')],
    **{'fig_' + L: graph(L, (1.0, 0.05), (-5, 4, 1), LAB[L]['t'], LAB[L]['v'], [(pts, None, None, None)], u=0.32, xe=4)
       for L in ('zh', 'en')}))

# I-SQ5 易：長方形 F–t 圖（已有初速）
m, u, F, tt = 0.80, 0.50, 2.4, 0.50
Imp = F * tt
v = u + Imp / m
a = F / m
Q.append(sq(T, 1,
    r'一輛質量 0.80 kg 的小車在光滑水平軌道上以 0.50 m s$^{-1}$ 運動。一個沿運動方向的推力作用於小車，力感應器所得的 $F$–$t$ 圖如下。',
    r'A trolley of mass 0.80 kg moves at 0.50 m s$^{-1}$ on a smooth horizontal track. A push along its direction of motion acts on it, and a force sensor gives the $F$–$t$ graph below.',
    [P(1, 2, r'求推力的衝量。', r'Find the impulse of the push.',
       r'$2.4\times0.50=%s$ N s \quad 1A' % sf(Imp, 2), r'$2.4\times0.50=%s$ N s \quad 1A' % sf(Imp, 2), '1A'),
     P(2, 3, r'用衝量求推力停止後小車的速率。', r'Use the impulse to find the speed of the trolley after the push.',
       r'$0.80v-0.80(0.50)=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Imp, 2), sf(v, 2), MS), r'$0.80v-0.80(0.50)=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Imp, 2), sf(v, 2), MS), '1M+1A'),
     P(2, 3, r'改用 $F=ma$ 及運動方程驗證 (b) 的答案。', r'Verify your answer to (b) using $F=ma$ and an equation of motion.',
       r'$a=\dfrac{2.4}{0.80}=%s$ %s \quad 1M\\$v=u+at=0.50+%s(0.50)=%s$ %s \quad 1A' % (sf(a, 2), MS2, sf(a, 2), sf(v, 2), MS),
       r'$a=\dfrac{2.4}{0.80}=%s$ %s \quad 1M\\$v=u+at=0.50+%s(0.50)=%s$ %s \quad 1A' % (sf(a, 2), MS2, sf(a, 2), sf(v, 2), MS), '1M+1A')],
    **{'fig_' + L: Ft(L, (0.8, 0.1), (0, 3, 0.5), [([(0, 0), (0.1, 0), (0.1, 2.4), (0.6, 2.4), (0.6, 0), (0.8, 0)], None, None, None)], xe=2, ye=1)
       for L in ('zh', 'en')}))

# I-SQ6 中：接球兩種方法
m, u = 0.40, 15.0
dp = m * u
F2 = 2 * dp / 0.12
Q.append(sq(T, 2,
    r'一名學生接住一個以 15 m s$^{-1}$ 水平飛來、質量 0.40 kg 的球，球在手中停下。第一次他雙手不動地接球，手對球的力如下圖所示。第二次他接球時雙手順勢向後移，接觸時間延長至 0.12 s，而 $F$–$t$ 圖仍可視為三角形。',
    r'A student catches a ball of mass 0.40 kg moving horizontally at 15 m s$^{-1}$, and the ball stops in his hands. In the first catch he keeps his hands still, and the force of his hands on the ball is shown below. In the second catch he moves his hands backwards with the ball, so the contact time increases to 0.12 s; the $F$–$t$ graph can still be taken as a triangle.',
    [P(1, 2, r'求球的動量改變的量值。', r'Find the magnitude of the change in momentum of the ball.',
       r'$0.40(15)=%s$ N s \quad 1A' % sf(dp, 2), r'$0.40(15)=%s$ N s \quad 1A' % sf(dp, 2), '1A'),
     P(1, 2, r'證明圖中的面積與 (a) 的答案相符。', r'Show that the area under the graph agrees with your answer to (a).',
       r'$\frac{1}{2}(300)(0.040)=6.0$ N s \quad 1', r'$\frac{1}{2}(300)(0.040)=6.0$ N s \quad 1', '1'),
     P(2, 3, r'求第二次接球時手對球的最大力。', r'Find the maximum force of the hands on the ball in the second catch.',
       r'$\frac{1}{2}F_0(0.12)=6.0$ \quad 1M\\$F_0=%s$ N \quad 1A' % sf(F2, 2), r'$\frac{1}{2}F_0(0.12)=6.0$ \quad 1M\\$F_0=%s$ N \quad 1A' % sf(F2, 2), '1M+1A'),
     P(1, 2, r'解釋為何第二種接球方法令手較不痛。', r'Explain why the second method hurts the hands less.',
       r'動量改變相同，延長接觸時間令手與球之間的力（$F=\dfrac{\Delta p}{\Delta t}$）較小 \quad 1',
       r'The change in momentum is the same; a longer contact time makes the force ($F=\dfrac{\Delta p}{\Delta t}$) between hands and ball smaller \quad 1', '1')],
    **{'fig_' + L: Ft(L, (0.14, 0.01), (0, 350, 50), [([(0, 0), (0.02, 300), (0.04, 0), (0.14, 0)], None, None, None)], u=0.4, xe=4, ye=1)
       for L in ('zh', 'en')}))

# I-SQ7 中：先推後拉的 F–t 圖
m, u = 2.0, 1.0
v1 = u + 4 * 1.0 / m
v2 = v1 - 2 * 2.0 / m
Q.append(sq(T, 2,
    r'一輛質量 2.0 kg 的小車在光滑水平軌道上以 1.0 m s$^{-1}$ 向前運動。由 $t=0$ 開始，一個沿軌道的力作用於小車，力隨時間的變化如下圖所示（正值表示向前）。',
    r'A trolley of mass 2.0 kg moves forwards at 1.0 m s$^{-1}$ on a smooth horizontal track. From $t=0$, a force along the track acts on it and varies with time as shown (positive means forwards).',
    [P(2, 3, r'求 $t=1.0$ s 時小車的速度。', r'Find the velocity of the trolley at $t=1.0$ s.',
       r'$2.0v-2.0(1.0)=4(1.0)$ \quad 1M\\$v=%s$ %s（向前） \quad 1A' % (sf(v1, 2), MS), r'$2.0v-2.0(1.0)=4(1.0)$ \quad 1M\\$v=%s$ %s (forwards) \quad 1A' % (sf(v1, 2), MS), '1M+1A'),
     P(2, 3, r'求 $t=3.0$ s 時小車的速度。', r'Find the velocity of the trolley at $t=3.0$ s.',
       r'$2.0v-2.0(%s)=(-2)(2.0)$ \quad 1M\\$v=%s$ %s（向前） \quad 1A' % (sf(v1, 2), sf(v2, 2), MS), r'$2.0v-2.0(%s)=(-2)(2.0)$ \quad 1M\\$v=%s$ %s (forwards) \quad 1A' % (sf(v1, 2), sf(v2, 2), MS), '1M+1A'),
     P(1, 2, r'小車在甚麼時刻的速率最大？解釋你的答案。', r'At what time is the speed of the trolley greatest? Explain your answer.',
       r'$t=1.0$ s：之前力向前令小車加速，之後力向後令小車減速 \quad 1', r'$t=1.0$ s: before it the force is forwards and speeds the trolley up; after it the force is backwards and slows it down \quad 1', '1')],
    **{'fig_' + L: Ft(L, (3.5, 0.5), (-3, 5, 1), [([(0, 4), (1.0, 4), (1.0, -2), (3.0, -2), (3.0, 0), (3.5, 0)], None, None, None)], u=0.45, xe=2)
       for L in ('zh', 'en')}))

# I-SQ8 難：擊打壘球
m, u, v, tc = 0.18, 25.0, 35.0, 1.5e-3
dp = m * (u + v)
F0 = 2 * dp / tc
W = 0.5 * m * (v ** 2 - u ** 2)
Q.append(sq(T, 3,
    r'一個質量 0.18 kg 的壘球以 25 m s$^{-1}$ 水平飛向球棒，被擊中後以 35 m s$^{-1}$ 沿相反方向飛出。球與球棒接觸 1.5 ms，期間的 $F$–$t$ 圖可視為一個三角形。',
    r'A softball of mass 0.18 kg moving horizontally at 25 m s$^{-1}$ towards a bat is hit back in the opposite direction at 35 m s$^{-1}$. The ball is in contact with the bat for 1.5 ms, and the $F$–$t$ graph during the contact may be taken as a triangle.',
    [P(2, 3, r'求壘球動量改變的量值。', r'Find the magnitude of the change in momentum of the ball.',
       r'取離開球棒的方向為正：$\Delta p=0.18[35-(-25)]$ \quad 1M\\$=%s$ N s \quad 1A' % sf(dp), r'Taking the direction away from the bat as positive: $\Delta p=0.18[35-(-25)]$ \quad 1M\\$=%s$ N s \quad 1A' % sf(dp), '1M+1A'),
     P(2, 3, r'求球棒對球的最大力。', r'Find the maximum force of the bat on the ball.',
       r'$\frac{1}{2}F_0(1.5\times10^{-3})=%s$ \quad 1M\\$F_0=%s$ N \quad 1A' % (sf(dp), sci(F0)),
       r'$\frac{1}{2}F_0(1.5\times10^{-3})=%s$ \quad 1M\\$F_0=%s$ N \quad 1A' % (sf(dp), sci(F0)), '1M+1A'),
     P(2, 3, r'球的動能增加了多少？', r'By how much does the kinetic energy of the ball increase?',
       r'$\frac{1}{2}(0.18)(35^2-25^2)$ \quad 1M\\$=%s$ J \quad 1A' % sf(W), r'$\frac{1}{2}(0.18)(35^2-25^2)$ \quad 1M\\$=%s$ J \quad 1A' % sf(W), '1M+1A'),
     P(1, 2, r'教練說擊球時「跟進揮棒」可延長接觸時間。若平均力不變，這對球飛出的速率有何影響？解釋你的答案。',
       r'A coach says that “following through” extends the contact time. If the average force is unchanged, how does this affect the speed at which the ball leaves the bat? Explain.',
       r'速率較大：衝量 $=\bar{F}t$ 增大，球的動量改變較大 \quad 1', r'The speed is larger: the impulse $\bar{F}t$ increases, so the change in momentum of the ball is larger \quad 1', '1')]))

# I-SQ9 中：煞車力線性下降
m = 1200.0
Imp = 0.5 * 6000 * 4.0
u = Imp / m
Fav = Imp / 4.0
Q.append(sq(T, 2,
    r'一輛質量 1200 kg 的汽車在水平路面上煞車。煞車力隨時間的變化如下圖所示；$t=4.0$ s 時汽車剛好停下。（忽略其他阻力。）',
    r'A car of mass 1200 kg brakes on a horizontal road. The braking force varies with time as shown; the car just stops at $t=4.0$ s. (Neglect other resistive forces.)',
    [P(1, 2, r'求煞車力的衝量。', r'Find the impulse of the braking force.',
       r'$\frac{1}{2}(6000)(4.0)=%s$ N s \quad 1A' % sci(Imp, 2), r'$\frac{1}{2}(6000)(4.0)=%s$ N s \quad 1A' % sci(Imp, 2), '1A'),
     P(2, 3, r'求汽車開始煞車時的速率。', r'Find the speed of the car when it starts braking.',
       r'$1200u=%s$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(Imp), sf(u, 2), MS), r'$1200u=%s$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(Imp), sf(u, 2), MS), '1M+1A'),
     P(1, 2, r'求煞車期間的平均煞車力。', r'Find the average braking force.',
       r'$\dfrac{%s}{4.0}=%s$ N \quad 1A' % (sf(Imp), sf(Fav)), r'$\dfrac{%s}{4.0}=%s$ N \quad 1A' % (sf(Imp), sf(Fav)), '1A'),
     P(1, 2, r'汽車煞車期間的 $v$–$t$ 圖是否一條直線？解釋你的答案。', r'Is the $v$–$t$ graph of the car during braking a straight line? Explain.',
       r'不是：煞車力逐漸減少，減速度也逐漸減少，$v$–$t$ 圖的斜率愈來愈平 \quad 1', r'No: the braking force decreases, so the deceleration decreases and the slope of the $v$–$t$ graph becomes less steep \quad 1', '1')],
    **{'fig_' + L: Ft(L, (5, 0.5), (0, 7000, 1000), [([(0, 6000), (4.0, 0), (5, 0)], None, None, None)], u=0.45, xe=2)
       for L in ('zh', 'en')}))

# I-SQ10 易：球撞牆反彈
m, u, v, tc = 0.50, 10.0, -6.0, 0.080
dp = m * (v - u)
F0 = 2 * abs(dp) / tc
Q.append(sq(T, 1,
    r'一個質量 0.50 kg 的球以 10 m s$^{-1}$ 向右垂直撞向牆壁，以 6.0 m s$^{-1}$ 向左反彈。球與牆接觸 0.080 s。',
    r'A ball of mass 0.50 kg moving to the right at 10 m s$^{-1}$ hits a wall perpendicularly and rebounds to the left at 6.0 m s$^{-1}$. The ball is in contact with the wall for 0.080 s.',
    [P(2, 3, r'求球的動量改變（寫出方向）。', r'Find the change in momentum of the ball (state its direction).',
       r'取向右為正：$\Delta p=0.50(-6.0-10)$ \quad 1M\\$=%s$ N s，即 %s N s 向左 \quad 1A' % (sf(dp, 2), sf(-dp, 2)),
       r'Taking rightwards as positive: $\Delta p=0.50(-6.0-10)$ \quad 1M\\$=%s$ N s, i.e. %s N s to the left \quad 1A' % (sf(dp, 2), sf(-dp, 2)), '1M+1A'),
     P(1, 2, r'寫出牆對球的衝量（量值及方向）。', r'State the impulse of the wall on the ball (magnitude and direction).',
       r'%s N s，向左 \quad 1' % sf(-dp, 2), r'%s N s to the left \quad 1' % sf(-dp, 2), '1'),
     P(2, 3, r'若牆對球的力隨時間的變化是一個三角形，求這個力的最大值。', r'If the force of the wall on the ball varies with time as a triangle, find the maximum value of this force.',
       r'$\frac{1}{2}F_0(0.080)=%s$ \quad 1M\\$F_0=%s$ N \quad 1A' % (sf(-dp, 2), sf(F0)), r'$\frac{1}{2}F_0(0.080)=%s$ \quad 1M\\$F_0=%s$ N \quad 1A' % (sf(-dp, 2), sf(F0)), '1M+1A')]))

# ---------------- 衝量 impulse：S 6 ----------------
# I-S1 易
m = 0.30
Imp = 0.5 * 50 * 0.060
v = Imp / m
Q.append(s(T, 1, 2, 3,
    r'一個質量 0.30 kg 的冰球原本靜止，被擊中時所受的力如下圖所示。求冰球被擊後的速率。',
    r'An ice puck of mass 0.30 kg is initially at rest. The force on it when it is hit is shown below. Find the speed of the puck after being hit.',
    r'衝量 $=\frac{1}{2}(50)(0.060)=%s$ N s \quad 1M\\$v=\dfrac{%s}{0.30}=%s$ %s \quad 1A' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    r'Impulse $=\frac{1}{2}(50)(0.060)=%s$ N s \quad 1M\\$v=\dfrac{%s}{0.30}=%s$ %s \quad 1A' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    **{'fig_' + L: Ft(L, (0.08, 0.01), (0, 60, 10), [([(0, 0), (0.03, 50), (0.06, 0), (0.08, 0)], None, None, None)], u=0.45, xe=2)
       for L in ('zh', 'en')}))

# I-S2 易
m, u, tt = 0.16, 25.0, 0.10
Imp = m * u
Q.append(s(T, 1, 2, 3,
    r'一名板球員接住一個以 25 m s$^{-1}$ 飛來、質量 0.16 kg 的板球，球在 0.10 s 內停下。求手對球的衝量及平均力。',
    r'A cricketer catches a ball of mass 0.16 kg moving at 25 m s$^{-1}$, and the ball stops in 0.10 s. Find the impulse and the average force of the hands on the ball.',
    r'衝量 $=0.16(25)=%s$ N s（與球原來的運動方向相反） \quad 1A\\平均力 $=\dfrac{%s}{0.10}=%s$ N \quad 1A' % (sf(Imp, 2), sf(Imp, 2), sf(Imp / tt, 2)),
    r'Impulse $=0.16(25)=%s$ N s (opposite to the ball’s original motion) \quad 1A\\Average force $=\dfrac{%s}{0.10}=%s$ N \quad 1A' % (sf(Imp, 2), sf(Imp, 2), sf(Imp / tt, 2))))

# I-S3 中：梯形 F–t 圖求反彈速率
m, u = 0.25, 12.0
Imp = 0.5 * 600 * 0.002 * 2 + 600 * 0.004
v = Imp / m - u
Q.append(s(T, 2, 3, 4,
    r'一個質量 0.25 kg 的球以 12 m s$^{-1}$ 垂直撞牆後反彈。牆對球的力隨時間的變化如下圖所示。求球反彈的速率。',
    r'A ball of mass 0.25 kg hits a wall perpendicularly at 12 m s$^{-1}$ and rebounds. The force of the wall on the ball varies with time as shown. Find the rebound speed of the ball.',
    r'衝量 $=\frac{1}{2}(600)(0.002)\times2+600(0.004)=%s$ N s \quad 1A\\取離牆方向為正：$0.25v-0.25(-12)=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    r'Impulse $=\frac{1}{2}(600)(0.002)\times2+600(0.004)=%s$ N s \quad 1A\\Taking away from the wall as positive: $0.25v-0.25(-12)=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Imp, 2), sf(Imp, 2), sf(v, 2), MS),
    **{'fig_' + L: Ft(L, (10, 1), (0, 700, 100), [([(0, 0), (2, 600), (6, 600), (8, 0), (10, 0)], None, None, None)], ms=True, u=0.45, xe=2)
       for L in ('zh', 'en')}))

# I-S4 難：膠泥落地停下求地面平均力
m, h, tc = 0.30, 2.0, 0.025
v = math.sqrt(2 * g * h)
Fn = m * v / tc
R = Fn + m * g
Q.append(s(T, 3, 3, 4,
    r'一團質量 0.30 kg 的膠泥從 2.0 m 高處由靜止落下，撞地後在 0.025 s 內停下，沒有反彈。求撞地期間地面對膠泥的平均力。（忽略空氣阻力。）' + GZ,
    r'A lump of plasticine of mass 0.30 kg is dropped from rest from a height of 2.0 m. It hits the ground and stops in 0.025 s without bouncing. Find the average force of the ground on the plasticine during the impact. (Neglect air resistance.) ' + GE,
    r'$v=\sqrt{2(9.81)(2.0)}=%s$ %s \quad 1M\\淨力 $=\dfrac{0.30(%s)}{0.025}=%s$ N \quad 1M\\$R=%s+0.30(9.81)=%s$ N（向上） \quad 1A' % (sf(v), MS, sf(v), sf(Fn), sf(Fn), sf(R)),
    r'$v=\sqrt{2(9.81)(2.0)}=%s$ %s \quad 1M\\Net force $=\dfrac{0.30(%s)}{0.025}=%s$ N \quad 1M\\$R=%s+0.30(9.81)=%s$ N (upwards) \quad 1A' % (sf(v), MS, sf(v), sf(Fn), sf(Fn), sf(R))))

# I-S5 中：v–t 圖求衝量及平均力
m = 0.50
Imp = m * (0.80 - 0.20)
Q.append(s(T, 2, 2, 3,
    r'一輛質量 0.50 kg 的小車在已補償摩擦的軌道上被磁鐵減速。數據記錄器所得的 $v$–$t$ 圖如下。求磁力對小車的衝量的量值，以及磁力的平均值。',
    r'A trolley of mass 0.50 kg on a friction-compensated track is slowed down by a magnet. The data logger gives the $v$–$t$ graph below. Find the magnitude of the impulse of the magnetic force on the trolley and the average magnetic force.',
    r'衝量 $=0.50(0.80-0.20)=%s$ N s \quad 1A\\平均力 $=\dfrac{%s}{0.40}=%s$ N \quad 1A' % (sf(Imp, 2), sf(Imp, 2), sf(Imp / 0.40, 2)),
    r'Impulse $=0.50(0.80-0.20)=%s$ N s \quad 1A\\Average force $=\dfrac{%s}{0.40}=%s$ N \quad 1A' % (sf(Imp, 2), sf(Imp, 2), sf(Imp / 0.40, 2)),
    **{'fig_' + L: graph(L, (1.2, 0.1), (0, 1.0, 0.1), LAB[L]['t'], LAB[L]['v'], [([(0, 0.8), (0.3, 0.8), (0.7, 0.2), (1.2, 0.2)], None, None, None)], u=0.4, xe=2, ye=2)
       for L in ('zh', 'en')}))

# I-S6 中：線性上升的力
m, v, tt = 2.0, 1.5, 0.20
F0 = 2 * m * v / tt
Q.append(s(T, 2, 2, 3,
    r'一個質量 2.0 kg 的物體原本靜止在光滑水平面上。一個水平力由零均勻增加至 $F_0$，歷時 0.20 s，然後突然消失。之後物體的速率是 1.5 m s$^{-1}$。求 $F_0$。',
    r'An object of mass 2.0 kg is initially at rest on a smooth horizontal surface. A horizontal force increases uniformly from zero to $F_0$ over 0.20 s and then suddenly stops acting. The object then moves at 1.5 m s$^{-1}$. Find $F_0$.',
    r'$\frac{1}{2}F_0(0.20)=2.0(1.5)$ \quad 1M\\$F_0=%s$ N \quad 1A' % sf(F0, 2),
    r'$\frac{1}{2}F_0(0.20)=2.0(1.5)$ \quad 1M\\$F_0=%s$ N \quad 1A' % sf(F0, 2)))

# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        assert q['kind'] in ('MC', 'SQ', 'S')
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k, v in q.items():
            if isinstance(v, str):
                assert '<br>' not in v and '@' not in v, (k, v[:60])
    return {
        'n': len(Q),
        'kind': {k: sum(1 for q in Q if q['kind'] == k) for k in ('MC', 'SQ', 'S')},
        'diff': {d: sum(1 for q in Q if q['diff'] == d) for d in (1, 2, 3)},
        'ans': {c: sum(1 for q in Q if q.get('answer') == c) for c in 'ABCD'},
        'topic': {t: {k: sum(1 for q in Q if q['topic'] == t and q['kind'] == k) for k in ('MC', 'SQ', 'S')} for t in TOPICS},
    }


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
