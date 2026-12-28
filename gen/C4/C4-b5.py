# C4 新題（批次 C4-b5）：縱波的密部與疏部
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'long': {'zh': '縱波的密部與疏部', 'en': 'Compressions and rarefactions'}}
T = 'long'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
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


# ---------------- 波的模型 ----------------
class Wave:
    """線圖 y(x) = sin(2π(x/λ + p))；pos='R' 表示線圖取向右為正（'L' 取向左為正）；dirn=+1 向右傳播、-1 向左傳播。
    x 以波長為單位。"""

    def __init__(self, p=0.0, pos='R', dirn=1):
        self.p, self.pos, self.dirn = p, pos, dirn

    def y(self, x):
        return math.sin(2 * math.pi * (x + self.p))

    def yp(self, x):
        return math.cos(2 * math.pi * (x + self.p))

    def D(self, x):  # 向右位移（正 = 向右）
        return self.y(x) * (1 if self.pos == 'R' else -1)

    def Dp(self, x):
        return self.yp(x) * (1 if self.pos == 'R' else -1)

    def kind(self, x):
        d, g = self.D(x), self.Dp(x)
        if abs(d) < 1e-6:
            return 'C' if g < 0 else 'R'
        if abs(g) < 1e-6:
            return 'mR' if d > 0 else 'mL'
        return 'o'

    def u(self, x):  # 粒子向右的速度（相對值）
        return -self.dirn * self.Dp(x)

    def vel(self, x):
        u = self.u(x)
        if abs(u) < 1e-6:
            return '0'
        return 'R' if u > 0 else 'L'

    def fast(self, x):
        return abs(abs(self.u(x)) - 1) < 1e-6

    def dens(self, x):  # 密度高於正常 (+)
        g = -self.Dp(x)
        return '+' if g > 1e-6 else ('-' if g < -1e-6 else '0')


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>=Stealth]'
END = r'\end{tikzpicture}'
ZD = {1: '右', -1: '左'}
ED = {1: 'right', -1: 'left'}
TXT = {'zh': {'dist': '距離', 'disp': '位移', 'dir': '波的傳播方向', 'eq': '平衡位置', 'now': '某一時刻的位置',
              'R': '（向右為正）', 'L': '（向左為正）', 'time': '時間'},
       'en': {'dist': 'distance', 'disp': 'displacement', 'dir': 'direction of travel', 'eq': 'equilibrium positions',
              'now': 'positions at an instant', 'R': ' (to the right +ve)', 'L': ' (to the left +ve)', 'time': 'time'}}


def dirarrow(L, x1, x2, y, dirn):
    a, b = (x1, x2) if dirn > 0 else (x2, x1)
    return (r'\draw[thick,->] (%.3f,%.3f) -- (%.3f,%.3f);' % (a, y, b, y) +
            r'\node[above,font=\footnotesize] at (%.3f,%.3f) {%s};' % ((x1 + x2) / 2, y + 0.02, TXT[L]['dir']))


def dxg(L, w, nlam=2.0, pts=(), arrow=True, ticks=None, xunit=None, top=False, W=8.0, yt=None, yunit=None,
        conv=True, A=1.0, dashed=None, x0=0.0):
    """位移–距離圖。pts=[(x(以λ計), 標籤)]；ticks=[(x, 文字)]；yt：振幅刻度文字。dashed：另一 Wave，以虛線畫。"""
    t = TXT[L]
    sx = W / nlam
    b = PIC
    n = int(nlam * 48)

    def curve(wv, opt):
        c = ' '.join('(%.3f,%.3f)' % (sx * (x0 + nlam * i / n), A * wv.y(x0 + nlam * i / n)) for i in range(n + 1))
        return r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, c)
    b += r'\draw[->] (0,0) -- (%.2f,0) node[right] {%s};' % (W + 0.4, t['dist'] + (' / ' + xunit if xunit else ''))
    yl = t['disp'] + (' / ' + yunit if yunit else '') + (t[w.pos] if conv else '')
    b += r'\draw[->] (0,%.2f) -- (0,%.2f) node[above right,inner sep=1pt,xshift=-4pt] {%s};' % (-A - 0.35, A + 0.55, yl)
    b += curve(w, 'thick')
    if dashed is not None:
        b += curve(dashed, 'thick,dashed')
    if yt:
        b += r'\draw (-0.08,%.2f) -- (0.08,%.2f) node[pos=0,left,inner sep=2pt] {%s};' % (A, A, yt)
        b += r'\draw (-0.08,%.2f) -- (0.08,%.2f) node[pos=0,left,inner sep=2pt] {$-$%s};' % (-A, -A, yt)
        b += r'\draw[gray,densely dotted] (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f);' % (A, W, A, -A, W, -A)
    lowy = -A - 0.15
    for x, s in (ticks or []):
        X = sx * (x - x0)
        b += r'\draw (%.3f,-0.07) -- (%.3f,0.07);' % (X, X)
        b += r'\draw[gray!70,densely dotted] (%.3f,0) -- (%.3f,%.3f);' % (X, X, lowy)
        b += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X, lowy, s)
    for x, s in pts:
        X = sx * (x - x0)
        b += r'\fill (%.3f,0) circle (1.5pt);' % X
        if top:
            b += r'\draw[gray,dashed] (%.3f,0) -- (%.3f,%.3f);' % (X, X, A + 0.15)
            b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X, A + 0.15, s)
        else:
            b += r'\draw[gray,dashed] (%.3f,0) -- (%.3f,%.3f);' % (X, X, -A - 0.15)
            b += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X, -A - 0.15, s)
    if arrow:
        y0 = A + (0.95 if top else 0.55)
        b += dirarrow(L, W - 2.3, W - 0.3, y0, w.dirn)
    return b + END


def prow(L, w, n=17, per=8, labels=None, arrow=True, sp=0.55, amp=0.5, x0=0.0):
    """粒子分布圖：上排平衡位置，下排某一時刻位置。粒子 i 在 x = x0 + i/per（以λ計）。labels={i: 字母}。"""
    t = TXT[L]
    b = PIC
    W = (n - 1) * sp
    for i in range(n):
        X = i * sp
        x = x0 + i / per
        Xn = X + amp * sp * w.D(x)
        b += r'\draw[gray!60,densely dashed] (%.3f,1.1) -- (%.3f,-0.2);' % (X, X)
        b += r'\fill (%.3f,1.1) circle (2pt); \fill (%.3f,0) circle (2pt);' % (X, Xn)
        if labels and i in labels:
            b += r'\node[above,inner sep=3pt] at (%.3f,1.1) {%s};' % (X, labels[i])
    b += r'\node[left,font=\footnotesize] at (-0.35,1.1) {%s};' % t['eq']
    b += r'\node[left,font=\footnotesize] at (-0.35,0) {%s};' % t['now']
    if arrow:
        b += dirarrow(L, W - 2.3, W, 1.95, w.dirn)
    return b + END


def spring(L, w, nlam=2.0, per=12, regions=(), dim=None, arrow=True, W=9.0, amp=1.2, x0=0.0, coils=None):
    """彈簧（線圈）圖：每條直線是一個線圈。regions=[(x, 字母)] 在下面標示；dim=(x1, x2, 文字) 在上面標示距離。
    coils={i: 字母} 把第 i 個線圈加粗並標示。"""
    b = PIC
    n = int(nlam * per)
    s = W / n
    for i in range(n + 1):
        x = x0 + i / per
        X = (i + amp * w.D(x)) * s
        if coils and i in coils:
            b += r'\draw[line width=1.6pt] (%.3f,0) -- (%.3f,0.9);' % (X, X)
            b += r'\node[above,inner sep=2pt] at (%.3f,0.9) {%s};' % (X, coils[i])
        else:
            b += r'\draw[line width=0.7pt] (%.3f,0) -- (%.3f,0.9);' % (X, X)
    b += r'\draw[thin] (%.3f,0.45) -- (%.3f,0.45);' % (amp * w.D(x0) * s, (n + amp * w.D(x0 + n / per)) * s)
    for x, lab in regions:
        X = (x - x0) * per * s
        b += r'\draw[->] (%.3f,-0.55) -- (%.3f,-0.08); \node[below,inner sep=1pt] at (%.3f,-0.55) {%s};' % (X, X, X, lab)
    if dim:
        x1, x2, lab = dim
        X1, X2 = (x1 - x0) * per * s, (x2 - x0) * per * s
        b += r'\draw[gray] (%.3f,0.95) -- (%.3f,1.45) (%.3f,0.95) -- (%.3f,1.45);' % (X1, X1, X2, X2)
        b += r'\draw[<->] (%.3f,1.35) -- (%.3f,1.35) node[midway,above,inner sep=2pt] {%s};' % (X1, X2, lab)
    if arrow:
        yy = 2.05 if dim else 1.4
        b += dirarrow(L, W - 2.3, W, yy, w.dirn)
    return b + END


def table(L, rows, cw=1.15, hw=2.6):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    rh = 0.62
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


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


def mcf(diff, zh, en, opts, correct, why_zh, why_en, **kw):
    """選項次序固定（例如字母 P、Q、R、S），答案由正確值決定。"""
    letter = 'ABCD'[opts.index(correct)]
    wrong = [o for o in opts if o != correct]
    return mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw)


def pick(w, pts, pred):
    """pts=[(x, 字母)]，回傳唯一符合 pred(w, x) 的字母。"""
    r = [s for x, s in pts if pred(w, x)]
    assert len(r) == 1, (r, pts)
    return r[0]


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


def G(w):
    return ('下圖顯示該波在某一時刻的位移–距離關係線圖（取向%s的位移為正）。' % ZD[1 if w.pos == 'R' else -1],
            'The figure shows the displacement–distance graph of the wave at a certain instant (displacement to the %s is taken as positive).' % ED[1 if w.pos == 'R' else -1])


# 解說用的共通句子
CZ = '密部中心：位移為零，而其左邊的粒子向右位移、右邊的粒子向左位移，粒子向該處集中。'
CE = 'Centre of compression: zero displacement, with particles on its left displaced to the right and particles on its right displaced to the left, so particles crowd together there.'
RZ = '疏部中心：位移為零，而其左邊的粒子向左位移、右邊的粒子向右位移，粒子從該處散開。'
RE = 'Centre of rarefaction: zero displacement, with particles on its left displaced to the left and particles on its right displaced to the right, so particles spread out from there.'
LZ = '注意線圖取向左為正，x 軸上方的部分表示粒子向左位移。'
LE = 'Note that displacement to the left is positive, so the part of the graph above the axis means particles are displaced to the left.'
VZ = '把線圖當作橫波，向傳播方向稍為移前畫出「下一刻波形」：線圖值增大的粒子向正方向運動，減小的向負方向運動。'
VE = 'Treat the graph like a transverse wave and shift it slightly in the direction of travel ("next-instant waveform"): a particle whose graph value increases moves in the positive direction, and one whose value decreases moves in the negative direction.'

Q = []

# =====================================================================
# MC（50 題）
# =====================================================================
L4 = lambda s, xs: list(zip(xs, s))

# MC1 易：概念
Q.append(mc(1,
    r'下列哪一項正確描述縱波中介質粒子的運動？',
    r'Which of the following correctly describes the motion of the particles of the medium in a longitudinal wave?',
    ('粒子沿波的傳播方向來回振動', 'The particles vibrate back and forth along the direction of travel of the wave'),
    [('粒子沿垂直於波的傳播方向上下振動', 'The particles vibrate perpendicular to the direction of travel of the wave'),
     ('粒子隨波一起向前移動', 'The particles move forward together with the wave'),
     ('粒子以圓形路徑運動', 'The particles move in circular paths')], 'B',
    r'縱波中粒子的振動方向與波的傳播方向平行，粒子只在平衡位置附近來回振動，不會隨波前進。A 是橫波；C 錯，波傳遞的是能量，不是介質。',
    r'In a longitudinal wave the particles vibrate parallel to the direction of travel and only oscillate about their equilibrium positions; they do not travel with the wave. A describes a transverse wave; C is wrong because a wave transfers energy, not the medium.'))

# MC2 易：彈簧圖找疏部
w = Wave(0, 'R', 1)
pts = L4('PQRS', [0.5, 0.75, 1.0, 1.5])
ans = pick(w, pts, lambda w, x: w.kind(x) == 'R')
Q.append(mcf(1,
    r'一列縱波沿一條長彈簧傳播。下圖顯示某一時刻彈簧的線圈（每條直線代表一個線圈）。箭咀所指的哪一處是疏部的中心？',
    r'A longitudinal wave travels along a long slinky spring. The figure shows the coils of the spring at a certain instant (each vertical line represents a coil). Which of the positions marked by the arrows is the centre of a rarefaction?',
    list('PQRS'), ans,
    r'疏部是線圈最疏落（相距最遠）的地方。P、S 處線圈最密，是密部的中心；Q 處的線圈疏密正常；R 處線圈相距最遠，是疏部的中心。',
    r'A rarefaction is where the coils are farthest apart. At P and S the coils are closest together (centres of compression); at Q the spacing is normal; at R the coils are farthest apart, so R is the centre of a rarefaction.',
    **figs(spring, w, regions=pts, arrow=False)))
assert ans == 'R'

# MC3 易：密部至疏部距離 → 波長
d = 0.30
Q.append(mc(1,
    r'一列縱波沿一條長彈簧傳播。下圖顯示某一時刻的彈簧線圈，圖中標示了一個密部中心與相鄰疏部中心之間的距離。這列波的波長是多少？',
    r'A longitudinal wave travels along a long slinky spring. The figure shows the coils at a certain instant, with the distance between the centre of a compression and the centre of the adjacent rarefaction marked. What is the wavelength of the wave?',
    sf(2 * d * 100, 2) + ' cm', [sf(d * 100, 2) + ' cm', sf(d * 100 / 2, 2) + ' cm', sf(4 * d * 100, 3) + ' cm'], 'A',
    r'密部中心與相鄰疏部中心相距半個波長：$\lambda=2\times30=%s$ cm。B：把該距離當作波長；C：當作一個波長的兩倍；D：誤以為相距 $\frac{1}{4}\lambda$。' % sf(2 * d * 100, 2),
    r'The centre of a compression and the centre of the adjacent rarefaction are half a wavelength apart: $\lambda=2\times30=%s$ cm. B: the distance taken as the wavelength; C: taken as twice the wavelength; D: wrongly taken as $\frac{1}{4}\lambda$.' % sf(2 * d * 100, 2),
    **figs(spring, Wave(0, 'R', 1), dim=(0.5, 1.0, '30 cm'), arrow=False)))

# MC4 易：位移–距離圖找密部（向右傳播，向右為正）
w = Wave(0.25, 'R', 1)
pts = L4('KLMN', [0.25, 0.5, 0.75, 1.0])
ans = pick(w, pts, lambda w, x: w.kind(x) == 'C')
g = G(w)
Q.append(mcf(1,
    r'一列縱波向右傳播。' + g[0] + r'K、L、M、N 為介質中一些粒子的平衡位置。此刻哪一點是密部的中心？',
    r'A longitudinal wave travels to the right. ' + g[1] + r' K, L, M and N are the equilibrium positions of some particles in the medium. Which point is the centre of a compression at this instant?',
    list('KLMN'), ans,
    CZ + r'K 左邊的線圖在 x 軸上方（向右位移），右邊在 x 軸下方（向左位移），所以 K 是密部中心。M 剛好相反，是疏部中心；L、N 的位移最大。',
    CE + r' Just left of K the graph is above the axis (displaced right) and just right of K it is below (displaced left), so K is a centre of compression. M is the opposite, a centre of rarefaction; L and N have maximum displacement.',
    **figs(dxg, w, pts=pts)))
assert ans == 'K'

# MC5 易：粒子分布圖找密部
w = Wave(0, 'R', 1)
lab = {2: 'W', 4: 'X', 6: 'Y', 8: 'Z'}
xs = {v: i / 8 for i, v in lab.items()}
ans = [k for k, x in xs.items() if w.kind(x) == 'C']
assert ans == ['X']
Q.append(mcf(1,
    r'一列縱波在介質中傳播。下圖上排顯示介質中一些粒子的平衡位置，下排顯示它們在某一時刻的位置。此刻平衡位置在哪一點的粒子位於密部的中心？',
    r'A longitudinal wave travels through a medium. In the figure, the upper row shows the equilibrium positions of some particles and the lower row shows their positions at a certain instant. Which particle (labelled by its equilibrium position) is at the centre of a compression at this instant?',
    list('WXYZ'), 'X',
    r'看下排：X 附近的粒子最密，而 X 的粒子本身沒有位移，左邊的粒子向右移、右邊的粒子向左移，所以 X 是密部的中心。Z 附近最疏，是疏部的中心；W、Y 的粒子位移最大。',
    r'In the lower row the particles are most crowded around X; the particle at X itself is not displaced, while those on its left are displaced to the right and those on its right to the left. So X is a centre of compression. Z is a centre of rarefaction; the particles at W and Y have maximum displacement.',
    **figs(prow, w, labels=lab, arrow=False)))

# MC6 易：密部中心粒子的位移
Q.append(mc(1,
    r'一列縱波在空氣中傳播。在某一時刻，空氣粒子 X 位於一個密部的中心。此刻粒子 X 的位移是',
    r'A longitudinal wave travels in air. At a certain instant, an air particle X is at the centre of a compression. At this instant, the displacement of X is',
    ('零。', 'zero.'),
    [('向波的傳播方向最大。', 'maximum along the direction of travel.'),
     ('向波的傳播方向的相反方向最大。', 'maximum opposite to the direction of travel.'),
     ('等於振幅的一半。', 'half of the amplitude.')], 'C',
    r'密部中心兩旁的粒子都向它靠攏，而中心的粒子本身在平衡位置，位移為零（此時它的速率最大）。位移最大的粒子位於密部與疏部之間，那處疏密正常。',
    r'Particles on both sides move towards the centre of a compression, while the particle at the centre is at its equilibrium position with zero displacement (and maximum speed). Particles with maximum displacement are midway between a compression and a rarefaction, where the spacing is normal.'))

# MC7 易：揚聲器紙盆向前
Q.append(mc(1,
    r'揚聲器的紙盆前後振動，在空氣中產生聲波。當紙盆向前（向外）移動時，緊貼紙盆前面的空氣會',
    r'The cone of a loudspeaker vibrates back and forth, producing a sound wave in air. When the cone moves forward (outward), the air just in front of the cone is',
    ('被壓縮，形成密部。', 'compressed, forming a compression.'),
    [('被拉疏，形成疏部。', 'spread out, forming a rarefaction.'),
     ('隨紙盆一直向前移動至聽者。', 'carried all the way forward to the listener.'),
     ('上下振動。', 'made to vibrate up and down.')], 'A',
    r'紙盆向前推，把前面的空氣粒子推近，空氣被壓縮形成密部；紙盆向後退時，前面的空氣變疏，形成疏部。空氣粒子只在原位前後振動，不會一直前進；聲波是縱波，粒子不是上下振動。',
    r'As the cone moves forward it pushes the air particles closer together, forming a compression; when it moves back, the air in front spreads out, forming a rarefaction. The air particles only vibrate back and forth about fixed positions; sound is longitudinal, so they do not vibrate up and down.'))

# MC8 易：密部中心與疏部中心的距離
lam = 1.6
Q.append(mc(1,
    r'一列縱波的波長為 1.6 m。一個密部的中心與最接近它的疏部中心相距多遠？',
    r'A longitudinal wave has a wavelength of 1.6 m. How far is the centre of a compression from the centre of the nearest rarefaction?',
    sf(lam / 2, 2) + ' m', [sf(lam / 4, 2) + ' m', sf(lam, 2) + ' m', sf(lam * 2, 2) + ' m'], 'B',
    r'相鄰的密部中心相距一個波長，疏部中心在兩個密部中心的正中間，所以密部中心與最接近的疏部中心相距 $\frac{1}{2}\lambda=%s$ m。A：誤以為 $\frac{1}{4}\lambda$（那是密部中心至位移最大的粒子的距離）。' % sf(lam / 2, 2),
    r'Adjacent centres of compression are one wavelength apart, and a centre of rarefaction lies midway between them, so the distance is $\frac{1}{2}\lambda=%s$ m. A: $\frac{1}{4}\lambda$ is the distance from a centre of compression to a particle of maximum displacement.' % sf(lam / 2, 2)))

# MC9 易：判斷句
Q.append(mc(1,
    r'下列有關縱波的陳述，哪些是正確的？\\(1) 縱波可以在氣體、液體及固體中傳播。\\(2) 縱波由一連串的密部和疏部組成。\\(3) 縱波傳播時，介質粒子由波源一直移動到遠處。',
    r'Which of the following statements about longitudinal waves are correct?\\(1) Longitudinal waves can travel in gases, liquids and solids.\\(2) A longitudinal wave consists of a series of compressions and rarefactions.\\(3) As a longitudinal wave travels, the particles of the medium move from the source all the way to distant places.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'(1) 對：例如聲波可在空氣、水及金屬中傳播。(2) 對。(3) 錯：粒子只在平衡位置附近來回振動，波傳遞的是能量。',
    r'(1) Correct: e.g. sound travels in air, water and metals. (2) Correct. (3) Wrong: the particles only vibrate about their equilibrium positions; the wave transfers energy.'))

# MC10 易：每秒產生的密部 → 波速
f, d = 4, 0.35
Q.append(mc(1,
    r'一名學生每秒把一條長彈簧的一端前後推拉 4 次，在彈簧上產生縱波。相鄰兩個密部中心相距 35 cm。波沿彈簧傳播的速率是多少？',
    r'A student pushes and pulls one end of a long slinky spring back and forth 4 times per second, producing a longitudinal wave along the spring. The centres of adjacent compressions are 35 cm apart. What is the speed of the wave along the spring?',
    sf(f * d, 2) + r' m\,s$^{-1}$', [sf(f * d / 2, 2) + r' m\,s$^{-1}$', sf(d / f, 2) + r' m\,s$^{-1}$', sf(2 * f * d, 2) + r' m\,s$^{-1}$'], 'C',
    r'頻率 $f=4$ Hz，波長 $\lambda=0.35$ m（相鄰密部中心的距離），$v=f\lambda=4\times0.35=%s$ m s$^{-1}$。A：把波長當作 $\frac{1}{2}\times35$ cm；B：用了 $\lambda/f$；D：把波長當作 70 cm。' % sf(f * d, 2),
    r'Frequency $f=4$ Hz and wavelength $\lambda=0.35$ m (distance between adjacent centres of compression), so $v=f\lambda=4\times0.35=%s$ m s$^{-1}$. A: wavelength taken as half of 35 cm; B: used $\lambda/f$; D: wavelength taken as 70 cm.' % sf(f * d, 2)))

# MC11 易：線圖中向左位移最大（向右為正）
w = Wave(0, 'R', -1)
pts = L4('EFGH', [0.25, 0.5, 1.0, 1.75])
ans = pick(w, pts, lambda w, x: w.kind(x) == 'mL')
g = G(w)
Q.append(mcf(1,
    r'一列縱波向左傳播。' + g[0] + r'E、F、G、H 為一些粒子的平衡位置。此刻哪一個粒子向左的位移最大？',
    r'A longitudinal wave travels to the left. ' + g[1] + r' E, F, G and H are the equilibrium positions of some particles. Which particle has the greatest displacement to the left at this instant?',
    list('EFGH'), ans,
    r'取向右為正，向左的位移最大即線圖的最低點（負值最大），即 H。E 向右的位移最大；F、G 的位移為零。',
    r'With displacement to the right positive, the greatest displacement to the left is the lowest point of the graph (most negative), i.e. H. E has the greatest displacement to the right; F and G have zero displacement.',
    **figs(dxg, w, pts=pts)))
assert ans == 'H'

# MC12 易：位移最大的粒子
Q.append(mc(1,
    r'一列縱波在介質中傳播。在某一時刻，粒子 Y 的位移最大。此刻粒子 Y',
    r'A longitudinal wave travels through a medium. At a certain instant, particle Y has its maximum displacement. At this instant, particle Y',
    ('瞬時靜止，位於密部與疏部之間。', 'is momentarily at rest and lies between a compression and a rarefaction.'),
    [('以最高速率運動，位於密部的中心。', 'moves with maximum speed and is at the centre of a compression.'),
     ('瞬時靜止，位於密部的中心。', 'is momentarily at rest and is at the centre of a compression.'),
     ('以最高速率運動，位於密部與疏部之間。', 'moves with maximum speed and lies between a compression and a rarefaction.')], 'D',
    r'粒子在位移最大時速度為零（瞬時靜止）。位移最大的粒子兩旁的粒子位移方向相同，疏密正常，所以它在密部與疏部之間。密部和疏部中心的粒子位移為零、速率最大。',
    r'A particle at maximum displacement has zero velocity (momentarily at rest). The particles on both sides of it are displaced in the same direction, so the spacing there is normal: it lies between a compression and a rarefaction. Particles at the centres of compressions and rarefactions have zero displacement and maximum speed.'))

# MC13 易：相鄰兩密部經過一點的時間間隔 → 頻率
t = 0.20
Q.append(mc(1,
    r'一列縱波沿一條金屬棒傳播。棒上某一點每當有一個密部經過後，相隔 0.20 s 便有下一個密部經過。這列波的頻率是多少？',
    r'A longitudinal wave travels along a metal rod. At a certain point on the rod, successive compressions pass at time intervals of 0.20 s. What is the frequency of the wave?',
    sf(1 / t, 2) + ' Hz', [sf(t, 2) + ' Hz', sf(2 / t, 2) + ' Hz', sf(1 / (2 * t), 2) + ' Hz'], 'A',
    r'相鄰兩個密部經過同一點的時間間隔就是周期 $T=0.20$ s，$f=\dfrac{1}{T}=\dfrac{1}{0.20}=%s$ Hz。B：把周期的數值當作頻率；C：誤以為相鄰兩密部相隔半個周期；D：誤以為相鄰兩密部相隔兩個周期。' % sf(1 / t, 2),
    r'The time interval between successive compressions passing the same point is the period, $T=0.20$ s, so $f=\dfrac{1}{T}=\dfrac{1}{0.20}=%s$ Hz. B: the value of the period given as the frequency; C: successive compressions wrongly taken to be half a period apart; D: wrongly taken to be two periods apart.' % sf(1 / t, 2)))

# MC14 易：縱波例子
Q.append(mc(1,
    r'下列哪些是縱波？\\(1) 在空氣中傳播的聲波\\(2) 前後推拉彈簧一端時沿彈簧傳播的波\\(3) 上下抖動繩的一端時沿繩傳播的波',
    r'Which of the following are longitudinal waves?\\(1) a sound wave travelling in air\\(2) the wave along a slinky spring when one end is pushed and pulled back and forth\\(3) the wave along a rope when one end is shaken up and down',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1)、(2) 中粒子的振動方向與傳播方向平行，是縱波。(3) 繩上粒子上下振動，與傳播方向垂直，是橫波。',
    r'In (1) and (2) the particles vibrate parallel to the direction of travel, so they are longitudinal. In (3) the rope particles move up and down, perpendicular to the direction of travel, so it is transverse.'))

# MC15 易：粒子分布圖找疏部
w = Wave(0.5, 'R', 1)
lab = {2: 'P', 4: 'Q', 8: 'R', 10: 'S'}
cand = {v: i / 8 for i, v in lab.items()}
ansl = [k for k, x in cand.items() if w.kind(x) == 'R']
assert ansl == ['Q'], ansl
Q.append(mcf(1,
    r'一列聲波在空氣中傳播。下圖上排顯示一些空氣粒子的平衡位置，下排顯示它們在某一時刻的位置。此刻平衡位置在哪一點的空氣粒子位於疏部的中心？',
    r'A sound wave travels in air. In the figure, the upper row shows the equilibrium positions of some air particles and the lower row shows their positions at a certain instant. Which air particle (labelled by its equilibrium position) is at the centre of a rarefaction at this instant?',
    list('PQRS'), 'Q',
    r'Q 的粒子沒有位移，而左邊的粒子向左移、右邊的粒子向右移，Q 附近的粒子最疏，所以 Q 是疏部的中心。R 是密部的中心；P、S 的粒子位移最大，那處疏密正常。',
    r'The particle at Q is not displaced, while particles on its left are displaced to the left and those on its right to the right, so the particles are most spread out around Q: Q is a centre of rarefaction. R is a centre of compression; the particles at P and S have maximum displacement, where the spacing is normal.',
    **figs(prow, w, labels=lab, arrow=False)))

# ---------------- MC 中 ----------------
# MC16 中：向右傳播，哪一粒子向左運動
w = Wave(0, 'R', 1)
pts = L4('PQRS', [0.25, 0.5, 0.75, 1.0])
ans = pick(w, pts, lambda w, x: w.vel(x) == 'L')
g = G(w)
Q.append(mcf(2,
    r'一列縱波沿一條長彈簧向右傳播。' + g[0] + r'P、Q、R、S 為一些線圈的平衡位置。此刻哪一個線圈正向左運動？',
    r'A longitudinal wave travels to the right along a long slinky spring. ' + g[1] + r' P, Q, R and S are the equilibrium positions of some coils. Which coil is moving to the left at this instant?',
    list('PQRS'), ans,
    VZ + r'波向右傳播，下一刻 S 的線圖值變為負，即 S 向左運動；Q 的線圖值變為正，向右運動；P、R 位移最大，瞬時靜止。（S 是疏部中心，疏部中心的粒子向傳播方向的相反方向運動。）',
    VE + r' As the wave moves right, the graph value at S becomes negative, so S moves left; at Q it becomes positive, so Q moves right; P and R are at maximum displacement and momentarily at rest. (S is a centre of rarefaction, where particles move opposite to the direction of travel.)',
    **figs(dxg, w, pts=pts)))
assert ans == 'S'

# MC17 中：向左傳播，密部中心粒子的運動
w = Wave(0.25, 'R', -1)
assert w.kind(1.25) == 'C' and w.vel(1.25) == 'L' and w.fast(1.25)
g = G(w)
Q.append(mc(2,
    r'一列縱波向左傳播。' + g[0] + r'X 為一個粒子的平衡位置。此刻粒子 X',
    r'A longitudinal wave travels to the left. ' + g[1] + r' X is the equilibrium position of a particle. At this instant, particle X',
    ('位於密部中心，正以最高速率向左運動。', 'is at the centre of a compression and is moving to the left with maximum speed.'),
    [('位於密部中心，正以最高速率向右運動。', 'is at the centre of a compression and is moving to the right with maximum speed.'),
     ('位於疏部中心，正以最高速率向左運動。', 'is at the centre of a rarefaction and is moving to the left with maximum speed.'),
     ('位於密部中心，瞬時靜止。', 'is at the centre of a compression and is momentarily at rest.')], 'C',
    CZ + r'X 符合這情況，是密部中心，位移為零，所以速率最大。波向左傳播，把線圖稍向左移，X 的線圖值變為負，即 X 向左運動。（密部中心的粒子向傳播方向運動。）',
    CE + r' X is such a point, so it is a centre of compression with zero displacement and hence maximum speed. Shifting the graph slightly to the left (direction of travel) makes the value at X negative, so X moves to the left. (Particles at a centre of compression move in the direction of travel.)',
    **figs(dxg, w, pts=[(1.25, 'X')])))

# MC18 中：取向左為正，找密部
w = Wave(0, 'L', 1)
pts = L4('JKLM', [0.25, 0.5, 1.0, 1.25])
ans = pick(w, pts, lambda w, x: w.kind(x) == 'C')
g = G(w)
Q.append(mcf(2,
    r'一列縱波向右傳播。' + g[0] + r'J、K、L、M 為一些粒子的平衡位置。此刻哪一點是密部的中心？',
    r'A longitudinal wave travels to the right. ' + g[1] + r' J, K, L and M are the equilibrium positions of some particles. Which point is the centre of a compression at this instant?',
    list('JKLM'), ans,
    LZ + r'L 左邊的線圖在 x 軸下方，即粒子向右位移；右邊在 x 軸上方，即粒子向左位移，粒子向 L 集中，所以 L 是密部中心。K 剛好相反，是疏部中心（若誤以為向右為正，便會選 K）。J、M 位移最大。',
    LE + r' Just left of L the graph is below the axis, i.e. particles displaced to the right; just right of L it is above, i.e. displaced to the left. Particles crowd towards L, so L is a centre of compression. K is the opposite, a centre of rarefaction (choosing K comes from assuming right is positive). J and M have maximum displacement.',
    **figs(dxg, w, pts=pts)))
assert ans == 'L'

# MC19 中：粒子分布圖，向右傳播，哪一粒子以最高速率向右運動
w = Wave(0.5, 'R', 1)
lab = {2: 'E', 4: 'F', 7: 'G', 8: 'H'}
cand = [(i / 8, v) for i, v in lab.items()]
ans = pick(w, cand, lambda w, x: w.vel(x) == 'R' and w.fast(x))
Q.append(mcf(2,
    r'一列縱波向右傳播。下圖上排顯示介質中一些粒子的平衡位置，下排顯示它們在某一時刻的位置。此刻平衡位置在哪一點的粒子正以最高速率向右運動？',
    r'A longitudinal wave travels to the right. In the figure, the upper row shows the equilibrium positions of some particles and the lower row shows their positions at a certain instant. Which particle (labelled by its equilibrium position) is moving to the right with the greatest speed at this instant?',
    list('EFGH'), ans,
    r'速率最大的粒子位移為零，即位於密部或疏部的中心。F 是疏部中心，H 是密部中心。密部中心的粒子向傳播方向（向右）運動，疏部中心的粒子向左運動，所以答案是 H。E 位移最大，瞬時靜止；G 的位移不為零，速率不是最大。',
    r'The fastest particles have zero displacement, i.e. they are at centres of compression or rarefaction. F is a centre of rarefaction and H is a centre of compression. Particles at a compression centre move in the direction of travel (right), while those at a rarefaction centre move left, so the answer is H. E is at maximum displacement (at rest); G is displaced, so its speed is not the greatest.',
    **figs(prow, w, labels=lab)))
assert ans == 'H'

# MC20 中：粒子分布圖，向左傳播，哪一粒子瞬時靜止
w = Wave(0.25, 'R', -1)
lab = {1: 'K', 4: 'L', 6: 'M', 10: 'N'}
cand = [(i / 8, v) for i, v in lab.items()]
ans = pick(w, cand, lambda w, x: w.vel(x) == '0')
Q.append(mcf(2,
    r'一列聲波在空氣中向左傳播。下圖上排顯示一些空氣粒子的平衡位置，下排顯示它們在某一時刻的位置。此刻平衡位置在哪一點的空氣粒子瞬時靜止？',
    r'A sound wave travels to the left in air. In the figure, the upper row shows the equilibrium positions of some air particles and the lower row shows their positions at a certain instant. Which air particle (labelled by its equilibrium position) is momentarily at rest at this instant?',
    list('KLMN'), ans,
    r'瞬時靜止的粒子位移最大，它兩旁的粒子位移方向相同。L 向左的位移最大，所以瞬時靜止。M 是疏部中心、N 是密部中心，兩者位移為零，速率最大；K 的位移不是最大，仍在運動。',
    r'A particle momentarily at rest has maximum displacement, and its neighbours are displaced in the same direction. L has the maximum displacement to the left, so it is momentarily at rest. M is a centre of rarefaction and N a centre of compression; both have zero displacement and maximum speed. K is not at maximum displacement, so it is moving.',
    **figs(prow, w, labels=lab)))
assert ans == 'L' and w.kind(6 / 8) == 'R' and w.kind(10 / 8) == 'C'

# MC21 中：判斷句（向右傳播、向右為正）
w = Wave(0.5, 'R', 1)
X, Y, Z = 0.5, 0.75, 1.0
assert w.kind(X) == 'R' and w.vel(Y) == '0' and w.vel(Z) == 'R' and w.kind(Z) == 'C'
g = G(w)
Q.append(mc(2,
    r'一列縱波向右傳播。' + g[0] + r'X、Y、Z 為一些粒子的平衡位置。在圖示時刻，下列哪些陳述是正確的？\\(1) X 是密部的中心。\\(2) 平衡位置在 Y 的粒子瞬時靜止。\\(3) 平衡位置在 Z 的粒子正向右運動。',
    r'A longitudinal wave travels to the right. ' + g[1] + r' X, Y and Z are the equilibrium positions of some particles. At the instant shown, which of the following statements are correct?\\(1) X is the centre of a compression.\\(2) The particle at Y is momentarily at rest.\\(3) The particle at Z is moving to the right.',
    st('23'), [st('1'), st('12'), st('3')], 'B',
    r'(1) 錯：X 左邊的粒子向左位移、右邊的向右位移，X 是疏部中心。(2) 對：Y 的位移最大，速度為零。(3) 對：Z 是密部中心，密部中心的粒子向傳播方向（向右）運動；亦可用下一刻波形法：線圖右移後 Z 的值變為正。',
    r'(1) Wrong: particles left of X are displaced left and those right of X are displaced right, so X is a centre of rarefaction. (2) Correct: Y has maximum displacement and zero velocity. (3) Correct: Z is a centre of compression, and particles there move in the direction of travel (right); by the next-instant method, shifting the graph right makes the value at Z positive.',
    **figs(dxg, w, pts=[(X, 'X'), (Y, 'Y'), (Z, 'Z')])))

# MC22 中：T/4 後的密部中心
w = Wave(0, 'R', 1)
pts = L4('EFGH', [0.25, 0.5, 0.75, 1.0])
assert w.kind(0.5) == 'C'
w2 = Wave(-0.25, 'R', 1)  # T/4 後（向右移 λ/4）
ans = pick(w2, pts, lambda w, x: w.kind(x) == 'C')
g = G(w)
Q.append(mcf(2,
    r'一列縱波向右傳播，周期為 $T$。' + g[0] + r'E、F、G、H 為一些粒子的平衡位置。經過 $\frac{1}{4}T$ 後，哪一點會是密部的中心？',
    r'A longitudinal wave of period $T$ travels to the right. ' + g[1] + r' E, F, G and H are the equilibrium positions of some particles. Which point will be the centre of a compression after $\frac{1}{4}T$?',
    list('EFGH'), ans,
    r'此刻 F 是密部中心。在 $\frac{1}{4}T$ 內波形向右移動 $\frac{1}{4}\lambda$，所以密部中心移到 G。E：誤以為向左移；F：誤以為密部不動；H：此刻是疏部中心，或誤以為移動了 $\frac{1}{2}\lambda$。',
    r'F is a centre of compression now. In $\frac{1}{4}T$ the waveform moves $\frac{1}{4}\lambda$ to the right, so the centre of compression moves to G. E: moved the wrong way; F: compression assumed not to move; H: this is a centre of rarefaction now, or a shift of $\frac{1}{2}\lambda$ was assumed.',
    **figs(dxg, w, pts=pts)))
assert ans == 'G'

# MC23 中：氣壓最低（取向左為正）
w = Wave(0.25, 'L', 1)
pts = L4('PQRS', [0.5, 0.75, 1.25, 1.5])
ans = pick(w, pts, lambda w, x: w.kind(x) == 'R')
g = G(w)
Q.append(mcf(2,
    r'一列聲波在空氣中向右傳播。' + g[0] + r'P、Q、R、S 為一些空氣粒子的平衡位置。此刻哪一處的氣壓最低？',
    r'A sound wave travels to the right in air. ' + g[1] + r' P, Q, R and S are the equilibrium positions of some air particles. At which position is the air pressure lowest at this instant?',
    list('PQRS'), ans,
    r'氣壓最低在疏部中心。' + LZ + r'R 左邊的線圖在 x 軸上方（粒子向左位移），右邊在 x 軸下方（粒子向右位移），粒子從 R 散開，所以 R 是疏部中心，氣壓最低。Q 是密部中心，氣壓最高；P、S 位移最大，氣壓正常。',
    r'The pressure is lowest at a centre of rarefaction. ' + LE + r' Just left of R the graph is above the axis (displaced left) and just right of R it is below (displaced right), so particles spread out from R: R is a centre of rarefaction, with the lowest pressure. Q is a centre of compression (highest pressure); P and S have maximum displacement (normal pressure).',
    **figs(dxg, w, pts=pts)))
assert ans == 'R'

# MC24 中：總是與密部中心粒子反向運動
w = Wave(0.5, 'R', 1)
pts = L4('PQRS', [0.5, 0.75, 1.25, 2.0])
assert w.kind(0.5) == 'R' and w.kind(2.0) == 'C'
Q.append(mcf(2,
    r'一列縱波向右傳播。' + G(w)[0] + r'P、Q、R、S 為一些粒子的平衡位置。此刻 S 是密部的中心。平衡位置在哪一點的粒子的運動方向總是與 S 的粒子相反？',
    r'A longitudinal wave travels to the right. ' + G(w)[1] + r' P, Q, R and S are the equilibrium positions of some particles. At this instant S is a centre of compression. The particle at which point always moves in the opposite direction to the particle at S?',
    list('PQRS'), 'P',
    r'與 S 相距 $\frac{1}{2}\lambda$ 的奇數倍的粒子與 S 反相，運動方向總是相反。P 與 S 相距 $1\frac{1}{2}\lambda$（P 此刻是疏部中心），所以答案是 P。Q、R 與 S 相距 $1\frac{1}{4}\lambda$ 及 $\frac{3}{4}\lambda$，它們此刻瞬時靜止，與 S 相差四分之一周期，並非總是反向。',
    r'Particles separated from S by an odd multiple of $\frac{1}{2}\lambda$ are in antiphase with S and always move in the opposite direction. P is $1\frac{1}{2}\lambda$ from S (P is a centre of rarefaction now), so the answer is P. Q and R are $1\frac{1}{4}\lambda$ and $\frac{3}{4}\lambda$ from S; they are momentarily at rest now and differ from S by a quarter of a period, so they do not always move oppositely.',
    **figs(dxg, w, pts=pts)))

# MC25 中：由刻度讀波長，求頻率
v = 340
lam = 0.80
f = v / lam
w = Wave(0, 'R', 1)
Q.append(mc(2,
    r'一列聲波在空氣中向右傳播，波速為 340 m s$^{-1}$。' + G(w)[0] + r'聲波的頻率是多少？',
    r'A sound wave travels to the right in air at 340 m s$^{-1}$. ' + G(w)[1] + r' What is the frequency of the sound?',
    sf(f, 3) + ' Hz', [sf(v / (lam / 2), 3) + ' Hz', sf(v / (2 * lam), 3) + ' Hz', sf(v / (lam * 1.5), 3) + ' Hz'], 'D',
    r'由線圖，一個完整波長佔 %s m（例如由 0.40 m 處的密部中心至 1.20 m 處的密部中心）。$f=\dfrac{v}{\lambda}=\dfrac{340}{%s}=%s$ Hz。A：把密部中心至疏部中心的距離當作波長；B：把圖中整段 %s m 當作波長；C：用了 %s m。' % (sf(lam, 2), sf(lam, 2), sf(f, 3), sf(2 * lam, 3), sf(1.5 * lam, 2)),
    r'From the graph one complete wavelength is %s m (e.g. from the centre of compression at 0.40 m to that at 1.20 m). $f=\dfrac{v}{\lambda}=\dfrac{340}{%s}=%s$ Hz. A: the compression-to-rarefaction distance taken as $\lambda$; B: the whole %s m taken as $\lambda$; C: %s m used.' % (sf(lam, 2), sf(lam, 2), sf(f, 3), sf(2 * lam, 3), sf(1.5 * lam, 2)),
    **figs(dxg, w, ticks=[(i * 0.25, sf(0.2 * i, 2)) for i in range(1, 9)], xunit='m', W=9.0)))
assert w.kind(0.5) == 'C' and w.kind(1.5) == 'C'

# MC26 中：由時間求密部中心與疏部中心的距離
L0, t0, f0 = 3.0, 0.50, 2.0
v0 = L0 / t0
lam0 = v0 / f0
Q.append(mc(2,
    r'一名學生以 2.0 Hz 的頻率前後推拉一條長 3.0 m 的彈簧的一端。每個密部由彈簧一端傳到另一端需時 0.50 s。一個密部中心與相鄰疏部中心的距離是多少？',
    r'A student pushes and pulls one end of a 3.0 m long slinky spring back and forth at a frequency of 2.0 Hz. Each compression takes 0.50 s to travel from one end of the spring to the other. What is the distance between the centre of a compression and the centre of the adjacent rarefaction?',
    sf(lam0 / 2, 2) + ' m', [sf(lam0, 2) + ' m', sf(lam0 / 4, 2) + ' m', sf(v0, 2) + ' m'], 'A',
    r'$v=\dfrac{3.0}{0.50}=%s$ m s$^{-1}$，$\lambda=\dfrac{v}{f}=\dfrac{%s}{2.0}=%s$ m，所求距離 $=\frac{1}{2}\lambda=%s$ m。B：答了波長；C：用了 $\frac{1}{4}\lambda$；D：答了波速的數值。' % (sf(v0, 2), sf(v0, 2), sf(lam0, 2), sf(lam0 / 2, 2)),
    r'$v=\dfrac{3.0}{0.50}=%s$ m s$^{-1}$, $\lambda=\dfrac{v}{f}=\dfrac{%s}{2.0}=%s$ m, so the distance $=\frac{1}{2}\lambda=%s$ m. B: the wavelength; C: $\frac{1}{4}\lambda$ used; D: the value of the wave speed.' % (sf(v0, 2), sf(v0, 2), sf(lam0, 2), sf(lam0 / 2, 2))))

# MC27 中：判斷句（密部移動與粒子速度）
Q.append(mc(2,
    r'一列縱波沿一條長彈簧向右傳播。下列哪些陳述是正確的？\\(1) 密部以波速向右移動。\\(2) 位於密部中心的線圈以波速向右移動。\\(3) 位於密部中心的線圈正向右運動。',
    r'A longitudinal wave travels to the right along a long slinky spring. Which of the following statements are correct?\\(1) The compressions move to the right at the wave speed.\\(2) The coil at the centre of a compression moves to the right at the wave speed.\\(3) The coil at the centre of a compression is moving to the right.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1) 對：密部是波形的一部分，隨波以波速前進。(2) 錯：線圈只在平衡位置附近振動，它的速率與波速無關。(3) 對：密部中心的線圈位移為零，正向傳播方向運動，速率最大。',
    r'(1) Correct: a compression is part of the waveform and moves with the wave speed. (2) Wrong: a coil only vibrates about its equilibrium position, and its speed is unrelated to the wave speed. (3) Correct: the coil at a centre of compression has zero displacement and moves in the direction of travel with maximum speed.'))

# MC28 中：哪一對都是疏部中心（向左傳播、向右為正）
w = Wave(0, 'R', -1)
lab5 = 'PQRST'
xs5 = [0.5, 0.75, 1.0, 1.25, 2.0]
Rs = [l for x, l in zip(xs5, lab5) if w.kind(x) == 'R']
Cs = [l for x, l in zip(xs5, lab5) if w.kind(x) == 'C']
assert Rs == ['R', 'T'] and Cs == ['P'], (Rs, Cs)
Q.append(mc(2,
    r'一列縱波向左傳播。' + G(w)[0] + r'P、Q、R、S、T 為一些粒子的平衡位置。此刻下列哪一對位置都是疏部的中心？',
    r'A longitudinal wave travels to the left. ' + G(w)[1] + r' P, Q, R, S and T are the equilibrium positions of some particles. Which pair of positions are both centres of rarefaction at this instant?',
    ('R 和 T', 'R and T'), [('P 和 R', 'P and R'), ('Q 和 S', 'Q and S'), ('P 和 T', 'P and T')], 'D',
    RZ + r'R、T 符合（左邊在 x 軸下方、右邊在上方）。P 是密部中心；Q、S 位移最大。疏密只由此刻的位移決定，與傳播方向無關。',
    RE + r' R and T satisfy this (graph below the axis on the left, above on the right). P is a centre of compression; Q and S have maximum displacement. Compressions and rarefactions depend only on the displacements at the instant, not on the direction of travel.',
    **figs(dxg, w, pts=list(zip(xs5, lab5)))))

# MC29 中：由粒子分布圖求波長
sp0 = 5.0
Q.append(mc(2,
    r'下圖上排顯示一些粒子的平衡位置，相鄰兩個平衡位置相距 5.0 cm；下排顯示一列縱波經過時它們在某一時刻的位置。這列縱波的波長是多少？',
    r'In the figure, the upper row shows the equilibrium positions of some particles, with adjacent equilibrium positions 5.0 cm apart; the lower row shows their positions at a certain instant as a longitudinal wave passes. What is the wavelength of the wave?',
    sf(8 * sp0, 2) + ' cm', [sf(4 * sp0, 2) + ' cm', sf(9 * sp0, 2) + ' cm', sf(16 * sp0, 2) + ' cm'], 'B',
    r'由下排可見，相鄰兩個密部中心之間有 8 個間距（例如左起第 5 個粒子與第 13 個粒子），$\lambda=8\times5.0=%s$ cm。A：把密部至疏部的距離當作波長；C：數了 9 個粒子而不是 8 個間距；D：把兩個波長當作一個。' % sf(8 * sp0, 2),
    r'From the lower row, adjacent centres of compression are 8 spacings apart (e.g. the 5th and the 13th particles from the left), so $\lambda=8\times5.0=%s$ cm. A: the compression-to-rarefaction distance taken as $\lambda$; C: 9 particles counted instead of 8 spacings; D: two wavelengths taken as one.' % sf(8 * sp0, 2),
    **figs(prow, Wave(0, 'R', 1), arrow=False)))

# MC30 中：彈簧線圖：哪一個線圈以最高速率向左運動（向右傳播）
w = Wave(0, 'R', 1)
per = 12
coils = {3: 'W', 6: 'X', 9: 'Y', 12: 'Z'}
cand = [(i / per, v) for i, v in coils.items()]
ans = pick(w, cand, lambda w, x: w.vel(x) == 'L' and w.fast(x))
Q.append(mcf(2,
    r'一列縱波沿一條長彈簧向右傳播。下圖顯示某一時刻的彈簧，每條直線代表一個線圈，W、X、Y、Z 是其中四個線圈。此刻哪一個線圈正以最高速率向左運動？',
    r'A longitudinal wave travels to the right along a long slinky spring. The figure shows the spring at a certain instant; each vertical line represents a coil, and W, X, Y and Z are four of the coils. Which coil is moving to the left with the greatest speed at this instant?',
    list('WXYZ'), ans,
    r'速率最大的線圈位於密部或疏部的中心。X 在密部中心，向傳播方向（右）運動；Z 在疏部中心，向左運動，所以答案是 Z。W、Y 在密部與疏部之間，位移最大，瞬時靜止。',
    r'Coils with the greatest speed are at centres of compression or rarefaction. X is at a centre of compression and moves in the direction of travel (right); Z is at a centre of rarefaction and moves left, so the answer is Z. W and Y lie between a compression and a rarefaction, at maximum displacement and momentarily at rest.',
    **figs(spring, w, per=per, coils=coils)))
assert ans == 'Z'

# MC31 中：水中聲波
D4, f4 = 0.90, 5000
lam4 = D4 / 3
v4 = f4 * lam4
Q.append(mc(2,
    r'一列頻率為 5.0 kHz 的聲波在水中傳播。在某一時刻，第 1 個與第 4 個密部中心相距 0.90 m。聲波在水中的速率是多少？',
    r'A sound wave of frequency 5.0 kHz travels in water. At a certain instant, the centres of the 1st and the 4th compressions are 0.90 m apart. What is the speed of the sound in water?',
    sf(v4, 3) + r' m\,s$^{-1}$', [sf(f4 * D4 / 4, 3) + r' m\,s$^{-1}$', sf(f4 * D4, 3) + r' m\,s$^{-1}$', sf(f4 * D4 / 6, 3) + r' m\,s$^{-1}$'], 'C',
    r'第 1 至第 4 個密部中心之間有 3 個波長：$\lambda=\dfrac{0.90}{3}=0.30$ m，$v=f\lambda=5000\times0.30=%s$ m s$^{-1}$。A：除以 4；B：把 0.90 m 當作波長；D：誤以為每個密部相距 $\frac{1}{2}\lambda$。' % sf(v4, 3),
    r'Between the 1st and 4th centres of compression there are 3 wavelengths: $\lambda=\dfrac{0.90}{3}=0.30$ m, $v=f\lambda=5000\times0.30=%s$ m s$^{-1}$. A: divided by 4; B: 0.90 m taken as the wavelength; D: compressions wrongly taken to be $\frac{1}{2}\lambda$ apart.' % sf(v4, 3)))

# MC32 中：空氣密度高於正常
w = Wave(0, 'R', 1)
pts = L4('KLMN', [0.125, 0.25, 0.625, 0.875])
ans = pick(w, pts, lambda w, x: w.dens(x) == '+')
Q.append(mcf(2,
    r'一列聲波在空氣中向右傳播。' + G(w)[0] + r'K、L、M、N 為一些空氣粒子的平衡位置。此刻哪一處的空氣密度高於正常？',
    r'A sound wave travels to the right in air. ' + G(w)[1] + r' K, L, M and N are the equilibrium positions of some air particles. At which position is the air density higher than normal at this instant?',
    list('KLMN'), ans,
    r'在 $\frac{1}{2}\lambda$ 處是密部中心（左邊向右位移、右邊向左位移）。密部的範圍是由一個位移最大（向右）的點至下一個位移最大（向左）的點，即 $\frac{1}{4}\lambda$ 至 $\frac{3}{4}\lambda$，只有 M 在此範圍內。K、N 在疏部範圍內，密度低於正常；L 位移最大，密度正常。',
    r'At $\frac{1}{2}\lambda$ there is a centre of compression (displaced right on the left, left on the right). The compression extends from the point of maximum displacement to the right to the next point of maximum displacement to the left, i.e. from $\frac{1}{4}\lambda$ to $\frac{3}{4}\lambda$; only M lies in this range. K and N lie in rarefactions (density below normal); L has maximum displacement (normal density).',
    **figs(dxg, w, pts=pts)))
assert ans == 'M'

# MC33 中：向右位移且向左運動
w = Wave(0, 'R', 1)
pts = L4('PQRS', [0.125, 0.375, 0.625, 0.875])
ans = pick(w, pts, lambda w, x: w.D(x) > 0 and w.vel(x) == 'L')
Q.append(mcf(2,
    r'一列縱波向右傳播。' + G(w)[0] + r'P、Q、R、S 為一些粒子的平衡位置。此刻平衡位置在哪一點的粒子的位移向右，而且正在向左運動？',
    r'A longitudinal wave travels to the right. ' + G(w)[1] + r' P, Q, R and S are the equilibrium positions of some particles. At this instant, which particle is displaced to the right and is moving to the left?',
    list('PQRS'), ans,
    r'位移向右即線圖在 x 軸上方：P、Q。' + VZ + r'線圖右移後，P 的值減小（向左運動），Q 的值增大（向右運動），所以答案是 P。R、S 的位移向左。',
    r'Displacement to the right means the graph is above the axis: P and Q. ' + VE + r' When the graph shifts right, the value at P decreases (moving left) and that at Q increases (moving right), so the answer is P. R and S are displaced to the left.',
    **figs(dxg, w, pts=pts)))
assert ans == 'P'

# MC34 中：疏部中心經 0.10 s 的位置
v5, lam5, t5 = 2.0, 0.80, 0.10
Q.append(mc(2,
    r'一列縱波沿一條長彈簧向右傳播，波速為 2.0 m s$^{-1}$，波長為 0.80 m。在某一時刻，疏部的中心位於彈簧上的 P 點。0.10 s 後，這個疏部的中心在哪裏？',
    r'A longitudinal wave travels to the right along a long slinky spring with speed 2.0 m s$^{-1}$ and wavelength 0.80 m. At a certain instant, the centre of a rarefaction is at point P on the spring. Where is the centre of this rarefaction 0.10 s later?',
    ('P 右方 0.20 m', '0.20 m to the right of P'),
    [('P 左方 0.20 m', '0.20 m to the left of P'), ('P 右方 0.40 m', '0.40 m to the right of P'), ('仍在 P', 'still at P')], 'B',
    r'疏部是波形的一部分，以波速向傳播方向移動：$2.0\times0.10=%s$ m，向右。A：方向錯（疏部中心的粒子向左運動，但疏部本身向右移）；C：誤以為移動 $\frac{1}{2}\lambda$；D：誤以為疏部不動。' % sf(v5 * t5, 2),
    r'A rarefaction is part of the waveform and moves at the wave speed in the direction of travel: $2.0\times0.10=%s$ m to the right. A: wrong direction (the particle at a rarefaction centre moves left, but the rarefaction itself moves right); C: a shift of $\frac{1}{2}\lambda$ assumed; D: the rarefaction assumed not to move.' % sf(v5 * t5, 2)))

# MC35 中：揚聲器 680 Hz
f6, v6 = 680, 340
lam6 = v6 / f6
Q.append(mc(2,
    r'一個揚聲器發出頻率為 680 Hz 的聲波，空氣中的聲速為 340 m s$^{-1}$。在某一時刻，一個密部中心與相鄰疏部中心相距多遠？',
    r'A loudspeaker emits a sound wave of frequency 680 Hz. The speed of sound in air is 340 m s$^{-1}$. At a certain instant, how far apart are the centre of a compression and the centre of the adjacent rarefaction?',
    sf(lam6 / 2, 2) + ' m', [sf(lam6, 2) + ' m', sf(lam6 / 4, 3) + ' m', sf(f6 / v6 / 2, 2) + ' m'], 'D',
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{680}=0.50$ m；密部中心與相鄰疏部中心相距 $\frac{1}{2}\lambda=%s$ m。A：答了波長；B：用了 $\frac{1}{4}\lambda$；C：把 $\lambda$ 算成 $\dfrac{f}{v}$。' % sf(lam6 / 2, 2),
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{680}=0.50$ m; the centres of a compression and the adjacent rarefaction are $\frac{1}{2}\lambda=%s$ m apart. A: the wavelength; B: $\frac{1}{4}\lambda$ used; C: $\lambda$ calculated as $\dfrac{f}{v}$.' % sf(lam6 / 2, 2)))

# MC36 中：讀位移（取向左為正）
w = Wave(0.25, 'L', 1)
assert abs(w.y(0.5) + 1) < 1e-9
Q.append(mc(2,
    r'一列縱波向右傳播。' + G(w)[0] + r'此刻平衡位置在 $x=30$ cm 的粒子的位移是多少？',
    r'A longitudinal wave travels to the right. ' + G(w)[1] + r' What is the displacement of the particle whose equilibrium position is at $x=30$ cm at this instant?',
    ('向右 3 mm', '3 mm to the right'), [('向左 3 mm', '3 mm to the left'), ('零', 'zero'), ('向右 6 mm', '6 mm to the right')], 'A',
    r'$x=30$ cm 處的線圖值為 $-3$ mm。線圖取向左為正，負值即向右，所以位移為向右 3 mm。B：忽略了正方向的約定；C：誤以為該處是密部或疏部中心；D：把峰至谷的距離當作位移。',
    r'At $x=30$ cm the graph reads $-3$ mm. Since displacement to the left is positive, a negative value means to the right, so the displacement is 3 mm to the right. B: sign convention ignored; C: point wrongly taken as a centre of compression or rarefaction; D: crest-to-trough distance used.',
    **figs(dxg, w, ticks=[(i * 0.25, str(15 * i)) for i in range(1, 9)], xunit='cm', yt='3', yunit='mm', W=8.5)))

# MC37 中：密部中心粒子 T/2 後
Q.append(mc(2,
    r'一列縱波在介質中傳播，周期為 $T$。在某一時刻，粒子 Y 位於密部的中心。經過 $\frac{1}{2}T$ 後，粒子 Y',
    r'A longitudinal wave of period $T$ travels through a medium. At a certain instant, particle Y is at the centre of a compression. After $\frac{1}{2}T$, particle Y',
    ('位於疏部的中心。', 'is at the centre of a rarefaction.'),
    [('仍位於密部的中心。', 'is still at the centre of a compression.'),
     ('位移最大，瞬時靜止。', 'has maximum displacement and is momentarily at rest.'),
     ('已隨密部向前移動了 $\\frac{1}{2}\\lambda$。', 'has moved forward $\\frac{1}{2}\\lambda$ together with the compression.')], 'C',
    r'經過 $\frac{1}{2}T$，波形移動 $\frac{1}{2}\lambda$，原來位於 Y 左方（或右方）$\frac{1}{2}\lambda$ 的疏部中心移到 Y，Y 位於疏部的中心。B：這是經過 $\frac{1}{4}T$ 的情況；D：粒子不會隨波前進。',
    r'After $\frac{1}{2}T$ the waveform has moved $\frac{1}{2}\lambda$, so the centre of rarefaction that was $\frac{1}{2}\lambda$ away from Y arrives at Y: Y is at a centre of rarefaction. B describes the situation after $\frac{1}{4}T$; D: particles do not travel with the wave.'))

# MC38 中：線圖疏部中心粒子的運動（取向左為正、向左傳播）
w = Wave(0, 'L', -1)
pts = L4('EFGH', [0.25, 0.5, 1.0, 1.75])
ans = pick(w, pts, lambda w, x: w.kind(x) == 'R')
assert ans == 'F' and w.vel(0.5) == 'R'
Q.append(mc(2,
    r'一列縱波向左傳播。' + G(w)[0] + r'E、F、G、H 為一些粒子的平衡位置。此刻哪一點是疏部的中心？該處的粒子向哪方運動？',
    r'A longitudinal wave travels to the left. ' + G(w)[1] + r' E, F, G and H are the equilibrium positions of some particles. Which point is the centre of a rarefaction at this instant, and in which direction is the particle there moving?',
    ('F，向右', 'F, to the right'), [('F，向左', 'F, to the left'), ('G，向右', 'G, to the right'), ('G，向左', 'G, to the left')], 'A',
    LZ + r'F 左邊的線圖在 x 軸上方（向左位移）、右邊在下方（向右位移），粒子從 F 散開，F 是疏部中心；G 是密部中心。疏部中心的粒子向傳播方向的相反方向運動，即向右。',
    LE + r' Just left of F the graph is above the axis (displaced left) and just right of F below (displaced right), so particles spread out from F: F is a centre of rarefaction, while G is a centre of compression. The particle at a rarefaction centre moves opposite to the direction of travel, i.e. to the right.',
    **figs(dxg, w, pts=pts)))

# MC39 中：每秒密部數及波長
f7, v7 = 25, 5000
Q.append(mc(2,
    r'用鎚敲擊一條長鋼軌的一端，在鋼軌中產生縱波。假設敲擊令鋼軌一端以 25 Hz 的頻率振動，縱波在鋼軌中的速率為 5000 m s$^{-1}$。在某一時刻，相鄰兩個疏部中心相距多遠？',
    r'A hammer strikes one end of a long steel rail, producing a longitudinal wave in the rail. Assume the end of the rail vibrates at 25 Hz and the longitudinal wave travels at 5000 m s$^{-1}$ in the rail. At a certain instant, how far apart are the centres of two adjacent rarefactions?',
    sf(v7 / f7, 3) + ' m', [sf(v7 / f7 / 2, 3) + ' m', sf(f7 / v7, 2) + ' m', sf(v7 / f7 * 2, 3) + ' m'], 'B',
    r'相鄰兩個疏部中心相距一個波長：$\lambda=\dfrac{5000}{25}=%s$ m。A：誤以為相距半個波長；C：計算了 $\dfrac{f}{v}$；D：誤以為相距兩個波長。' % sf(v7 / f7, 3),
    r'Adjacent centres of rarefaction are one wavelength apart: $\lambda=\dfrac{5000}{25}=%s$ m. A: half a wavelength assumed; C: $\dfrac{f}{v}$ calculated; D: two wavelengths assumed.' % sf(v7 / f7, 3)))

# MC40 中：密部中心與位移最大粒子
w = Wave(0.5, 'R', -1)
Q.append(mc(2,
    r'一列縱波沿一條長彈簧傳播。' + G(w)[0] + r'線圈 X 此刻的情況是怎樣的？',
    r'A longitudinal wave travels along a long slinky spring. ' + G(w)[1] + r' Which of the following describes coil X at this instant?',
    ('位移為零，位於密部的中心', 'Zero displacement, at the centre of a compression'),
    [('位移為零，位於疏部的中心', 'Zero displacement, at the centre of a rarefaction'),
     ('向右的位移最大，位於密部的中心', 'Maximum displacement to the right, at the centre of a compression'),
     ('向左的位移最大，位於疏部的中心', 'Maximum displacement to the left, at the centre of a rarefaction')], 'C',
    CZ + r'X 的位移為零，左邊的線圈向右位移（線圖在 x 軸上方），右邊的線圈向左位移，所以 X 在密部中心。位移最大的線圈不會在密部或疏部的中心。',
    CE + r' X has zero displacement, the coils on its left are displaced right (graph above the axis) and those on its right are displaced left, so X is at a centre of compression. Coils at maximum displacement are never at the centre of a compression or rarefaction.',
    **figs(dxg, w, pts=[(1.0, 'X')], arrow=False)))
assert w.kind(1.0) == 'C'

# ---------------- MC 難 ----------------
# MC41 難：由粒子運動推斷傳播方向
Q.append(mc(3,
    r'一列縱波在介質中傳播。在某一時刻，粒子 X 向右的位移最大；在 X 右方 $\frac{1}{4}\lambda$ 處的粒子 Y 位於密部的中心，並正向左運動。這列波向哪方傳播？',
    r'A longitudinal wave travels through a medium. At a certain instant, particle X has its maximum displacement to the right, and particle Y, $\frac{1}{4}\lambda$ to the right of X, is at the centre of a compression and is moving to the left. In which direction does the wave travel?',
    ('向左', 'To the left'), [('向右', 'To the right'), ('資料不足，不能確定', 'It cannot be determined from the information given'), ('波沒有傳播，這是駐波', 'It does not travel; it is a stationary wave')], 'D',
    r'密部中心的粒子總是向波的傳播方向運動（下一刻密部移到它前方，它要追上去）。Y 位於密部中心並向左運動，所以波向左傳播。X 的資料只說明 Y 處確是密部（X 向右位移、Y 右方的粒子向左位移），不能單憑它判斷方向。',
    r'The particle at a centre of compression always moves in the direction of travel of the wave. Y is at a centre of compression and moving left, so the wave travels to the left. The information about X only confirms that Y is a compression (X displaced right, particles right of Y displaced left); it alone cannot give the direction.'))
w = Wave(0.25, 'R', -1)  # X 在 0（向右最大），Y 在 0.25
assert w.kind(0.25) == 'C' and w.vel(0.25) == 'L' and w.kind(0) == 'mR'

# MC42 難：取向左為正、向左傳播，哪一粒子以最高速率向右運動
w = Wave(0.25, 'L', -1)
pts = L4('PQRS', [0.25, 0.5, 0.75, 1.0])
ans = pick(w, pts, lambda w, x: w.vel(x) == 'R' and w.fast(x))
Q.append(mcf(3,
    r'一列縱波向左傳播。' + G(w)[0] + r'P、Q、R、S 為一些粒子的平衡位置。此刻平衡位置在哪一點的粒子正以最高速率向右運動？',
    r'A longitudinal wave travels to the left. ' + G(w)[1] + r' P, Q, R and S are the equilibrium positions of some particles. Which particle is moving to the right with the greatest speed at this instant?',
    list('PQRS'), ans,
    LZ + r'速率最大的粒子位移為零：P、R。P 左邊向左位移、右邊向右位移，是疏部中心；R 是密部中心。密部中心的粒子向傳播方向（左）運動，疏部中心的粒子向右運動，所以答案是 P。也可用下一刻波形法：線圖左移後 P 的值變為負，負即向右。Q、S 位移最大，瞬時靜止。',
    LE + r' The fastest particles have zero displacement: P and R. Left of P particles are displaced left and right of P displaced right, so P is a centre of rarefaction; R is a centre of compression. Particles at a compression centre move in the direction of travel (left), and those at a rarefaction centre move right, so the answer is P. (Next-instant method: shifting the graph left makes the value at P negative, i.e. to the right.) Q and S are at maximum displacement, momentarily at rest.',
    **figs(dxg, w, pts=pts)))
assert ans == 'P' and w.kind(0.25) == 'R'

# MC43 難：判斷句（取向左為正、向右傳播）
w = Wave(0.75, 'L', 1)
X, Y, Z = 0.75, 1.25, 1.5
assert w.kind(X) == 'R' and w.kind(Y) == 'C' and w.vel(Y) == 'R' and w.fast(Y)
assert w.kind(Z) == 'mL' and w.y(Z) > 0 and w.vel(Z) == '0'
Q.append(mc(3,
    r'一列縱波向右傳播。' + G(w)[0] + r'X、Y、Z 為一些粒子的平衡位置。在圖示時刻，下列哪些陳述是正確的？\\(1) X 是疏部的中心。\\(2) 平衡位置在 Y 的粒子正以最高速率向右運動。\\(3) 平衡位置在 Z 的粒子向右的位移最大。',
    r'A longitudinal wave travels to the right. ' + G(w)[1] + r' X, Y and Z are the equilibrium positions of some particles. At the instant shown, which of the following statements are correct?\\(1) X is the centre of a rarefaction.\\(2) The particle at Y is moving to the right with maximum speed.\\(3) The particle at Z has its maximum displacement to the right.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    LZ + r'(1) 對：X 左邊的線圖在 x 軸上方（向左位移），右邊在下方（向右位移），粒子離開 X，X 是疏部中心。(2) 對：Y 左邊的粒子向右位移、右邊的向左位移，Y 是密部中心；密部中心的粒子位移為零、速率最高，並向傳播方向（向右）運動。(3) 錯：Z 處線圖最高，正值即向左，Z 的粒子向左的位移最大。',
    LE + r' (1) Correct: left of X the graph is above the axis (displaced left) and right of X it is below (displaced right), so particles move away from X and X is a centre of rarefaction. (2) Correct: particles left of Y are displaced right and those right of Y are displaced left, so Y is a centre of compression; the particle there has zero displacement and maximum speed, moving in the direction of travel (right). (3) Wrong: the graph is highest at Z; positive means to the left, so Z has maximum displacement to the left.',
    **figs(dxg, w, pts=[(X, 'X'), (Y, 'Y'), (Z, 'Z')])))

# MC44 難：密部中心粒子 3T/4 後
Q.append(mc(3,
    r'一列縱波向右傳播，周期為 $T$。在 $t=0$ 時，粒子 P 位於密部的中心。在 $t=\frac{3}{4}T$ 時，粒子 P',
    r'A longitudinal wave of period $T$ travels to the right. At $t=0$, particle P is at the centre of a compression. At $t=\frac{3}{4}T$, particle P',
    ('向左的位移最大，瞬時靜止。', 'has its maximum displacement to the left and is momentarily at rest.'),
    [('向右的位移最大，瞬時靜止。', 'has its maximum displacement to the right and is momentarily at rest.'),
     ('位於疏部的中心，正向左運動。', 'is at the centre of a rarefaction and is moving to the left.'),
     ('位於密部的中心，正向右運動。', 'is at the centre of a compression and is moving to the right.')], 'B',
    r'$t=0$：P 在密部中心，位移為零，向傳播方向（右）運動。$t=\frac{1}{4}T$：向右位移最大；$t=\frac{1}{2}T$：回到平衡位置，向左運動，位於疏部中心；$t=\frac{3}{4}T$：向左位移最大，瞬時靜止。A 是 $\frac{1}{4}T$ 的情況；C 是 $\frac{1}{2}T$ 的情況；D 是 $T$ 的情況。',
    r'$t=0$: P is at a compression centre with zero displacement, moving in the direction of travel (right). $t=\frac{1}{4}T$: maximum displacement to the right; $t=\frac{1}{2}T$: back at equilibrium moving left, at a rarefaction centre; $t=\frac{3}{4}T$: maximum displacement to the left, momentarily at rest. A is the situation at $\frac{1}{4}T$; C at $\frac{1}{2}T$; D at $T$.'))

# MC45 難：多久後成為疏部中心
v8, lam8, d8 = 2.0, 0.80, 0.60
# t=0 時密部中心在 P（x=0），疏部中心在 x = ±0.40, 1.20…；向右傳播，最先到達 x=0.60 的疏部中心由 x=0.40 出發
t8 = (d8 - lam8 / 2) / v8
Q.append(mc(3,
    r'一列縱波沿一條長彈簧向右傳播，波速為 2.0 m s$^{-1}$，波長為 0.80 m。在 $t=0$ 時，彈簧上的 P 點是一個密部的中心。Q 點在 P 右方 0.60 m。Q 點最早在甚麼時候成為疏部的中心？',
    r'A longitudinal wave travels to the right along a long slinky spring with speed 2.0 m s$^{-1}$ and wavelength 0.80 m. At $t=0$, point P on the spring is the centre of a compression. Point Q is 0.60 m to the right of P. When is the earliest time that Q becomes the centre of a rarefaction?',
    r'$t=%s$ s' % sf(t8, 2), [r'$t=%s$ s' % sf(d8 / v8, 2), r'$t=%s$ s' % sf((d8 + lam8 / 2) / v8, 2), r'$t=%s$ s' % sf(lam8 / 2 / v8, 2)], 'A',
    r'$t=0$ 時疏部中心位於 P 右方 0.40 m、1.20 m……及 P 左方 0.40 m……。波向右傳播，最先到達 Q 的是 P 右方 0.40 m 的疏部中心，它需移動 $0.60-0.40=0.20$ m：$t=\dfrac{0.20}{2.0}=%s$ s。B：計算 P 的密部到達 Q 的時間；C：用了 P 左方的疏部中心；D：計算了疏部中心移動 $\frac{1}{2}\lambda$ 的時間。' % sf(t8, 2),
    r'At $t=0$ the centres of rarefaction are 0.40 m, 1.20 m, … to the right of P and 0.40 m, … to the left. The wave moves right, so the first to reach Q is the one 0.40 m right of P, which must move $0.60-0.40=0.20$ m: $t=\dfrac{0.20}{2.0}=%s$ s. B: time for the compression at P to reach Q; C: the rarefaction centre left of P used; D: time for a shift of $\frac{1}{2}\lambda$.' % sf(t8, 2)))

# MC46 難：粒子分布圖，向左傳播，下一個成為密部中心的粒子
w = Wave(0, 'R', -1)
lab = {2: 'J', 3: 'K', 5: 'L', 6: 'M'}
assert w.kind(4 / 8) == 'C'
# 向左傳播：稍後密部中心移到 x < 0.5，最先到達的是 K（x=3/8）
Q.append(mcf(3,
    r'一列縱波向左傳播。下圖上排顯示介質中一些粒子的平衡位置，下排顯示它們在某一時刻的位置。J、K、L、M 是其中四個粒子的平衡位置。在 J、K、L、M 中，平衡位置在哪一點的粒子最先成為密部的中心？',
    r'A longitudinal wave travels to the left. In the figure, the upper row shows the equilibrium positions of some particles and the lower row shows their positions at a certain instant. J, K, L and M are the equilibrium positions of four of the particles. Among J, K, L and M, which particle will be the first to become a centre of compression?',
    list('JKLM'), 'K',
    r'此刻密部中心是 K 與 L 之間的粒子（它兩旁的粒子向它集中）。密部以波速向傳播方向（左）移動，所以最先到達的是緊接在它左方的 K。L、M 在它右方，要等下一個密部到達，需時較長；J 在 K 左方，較遲才到達。',
    r'At this instant the centre of compression is at the particle between K and L (particles on both sides crowd towards it). The compression moves in the direction of travel (left) at the wave speed, so it reaches K first, which is just to its left. L and M are to its right and must wait for the next compression; J is further left than K, so it is reached later.',
    **figs(prow, w, labels=lab)))

# MC47 難：兩個時刻的波形（虛線）
w0 = Wave(0, 'L', 1)
w1 = Wave(-0.125, 'L', 1)   # 0.02 s 後向右移了 λ/8
pts = L4('EFGH', [0.375, 0.625, 0.875, 1.125])
ans = pick(w1, pts, lambda w, x: w.kind(x) == 'C')
Q.append(mcf(3,
    r'一列縱波向右傳播。下圖的實線顯示該波在 $t=0$ 的位移–距離關係線圖，虛線顯示 $t=0.02$ s 的線圖（取向左的位移為正）。E、F、G、H 為一些粒子的平衡位置。在 $t=0.02$ s 時，哪一點是密部的中心？',
    r'A longitudinal wave travels to the right. In the figure, the solid curve is the displacement–distance graph at $t=0$ and the dashed curve is that at $t=0.02$ s (displacement to the left is taken as positive). E, F, G and H are the equilibrium positions of some particles. Which point is the centre of a compression at $t=0.02$ s?',
    list('EFGH'), ans,
    r'要看虛線。' + LZ + r'虛線在 H 左邊位於 x 軸下方（向右位移）、右邊位於上方（向左位移），粒子向 H 集中，所以 H 是密部中心。F 是虛線的疏部中心。若誤看實線，或誤以向右為正，便會選錯。',
    r'Use the dashed curve. ' + LE + r' The dashed curve is below the axis just left of H (displaced right) and above it just right of H (displaced left), so particles crowd towards H: H is a centre of compression. F is a centre of rarefaction on the dashed curve. Reading the solid curve or taking right as positive leads to a wrong choice.',
    **figs(dxg, w0, pts=pts, dashed=w1, arrow=True)))
assert ans == 'H' and w1.kind(0.625) == 'R'

# MC48 難：由疏部中心粒子的運動推斷傳播方向及另一粒子的運動
w = Wave(0, 'R', 1)
pts = [(0.5, 'P'), (1.0, 'Q')]
# 若 Q（疏部中心）向右運動，則波向左
wl = Wave(0, 'R', -1)
assert w.kind(1.0) == 'R' and wl.vel(1.0) == 'R' and wl.vel(0.5) == 'L'
Q.append(mc(3,
    r'一列縱波在介質中傳播。' + G(w)[0] + r'此刻平衡位置在 Q 的粒子正向右運動。下列哪一項正確？',
    r'A longitudinal wave travels through a medium. ' + G(w)[1] + r' At this instant the particle at Q is moving to the right. Which of the following is correct?',
    ('波向左傳播，P 的粒子正向左運動。', 'The wave travels to the left, and the particle at P is moving to the left.'),
    [('波向右傳播，P 的粒子正向左運動。', 'The wave travels to the right, and the particle at P is moving to the left.'),
     ('波向左傳播，P 的粒子正向右運動。', 'The wave travels to the left, and the particle at P is moving to the right.'),
     ('波向右傳播，P 的粒子正向右運動。', 'The wave travels to the right, and the particle at P is moving to the right.')], 'D',
    r'Q 左邊的粒子向左位移、右邊的向右位移，Q 是疏部中心。疏部中心的粒子向傳播方向的相反方向運動；Q 向右運動，所以波向左傳播。P 是密部中心，P 與 Q 相距 $\frac{1}{2}\lambda$，運動方向相反，P 向左運動（亦即向傳播方向運動）。',
    r'Particles left of Q are displaced left and those right of Q are displaced right, so Q is a centre of rarefaction. A particle at a rarefaction centre moves opposite to the direction of travel; Q moves right, so the wave travels left. P is a centre of compression, $\frac{1}{2}\lambda$ from Q, so it moves in the opposite direction to Q, i.e. to the left (the direction of travel).',
    **figs(dxg, w, pts=pts, arrow=False)))

# MC49 難：粒子行經路程 vs 密部移動距離
f9, A9, t9, v9 = 5.0, 2.0, 0.15, 3.0
T9 = 1 / f9
path = t9 / T9 * 4 * A9
Q.append(mc(3,
    r'一列頻率為 5.0 Hz 的縱波沿一條長彈簧向右傳播，波速為 3.0 m s$^{-1}$，線圈的振幅為 2.0 cm。在 $t=0$ 時，線圈 X 位於密部的中心。由 $t=0$ 至 $t=0.15$ s，線圈 X 行經的路程及密部移動的距離分別是多少？',
    r'A longitudinal wave of frequency 5.0 Hz travels to the right along a long slinky spring with speed 3.0 m s$^{-1}$. The amplitude of the coils is 2.0 cm. At $t=0$, coil X is at the centre of a compression. From $t=0$ to $t=0.15$ s, what are the distance travelled by coil X and the distance moved by the compression respectively?',
    ('%s cm，%s m' % (sf(path, 2), sf(v9 * t9, 2)), '%s cm, %s m' % (sf(path, 2), sf(v9 * t9, 2))),
    [('%s cm，%s m' % (sf(2 * A9, 2), sf(v9 * t9, 2)), '%s cm, %s m' % (sf(2 * A9, 2), sf(v9 * t9, 2))),
     ('%s cm，%s m' % (sf(path, 2), sf(v9 * t9 / 2, 3)), '%s cm, %s m' % (sf(path, 2), sf(v9 * t9 / 2, 3))),
     ('%s cm，%s m' % (sf(v9 * t9 * 100, 2), sf(v9 * t9, 2)), '%s cm, %s m' % (sf(v9 * t9 * 100, 2), sf(v9 * t9, 2)))], 'C',
    r'$T=\dfrac{1}{5.0}=0.20$ s，0.15 s $=\frac{3}{4}T$。每 $\frac{1}{4}T$ 線圈行經一個振幅，路程 $=3\times2.0=%s$ cm。密部隨波移動 $vt=3.0\times0.15=%s$ m。A：誤以為由密部中心至位移最大後回到中心只行 2 個振幅；B：密部移動距離算錯（只用一半時間）；D：誤以為線圈隨密部一起移動。' % (sf(path, 2), sf(v9 * t9, 2)),
    r'$T=\dfrac{1}{5.0}=0.20$ s, so 0.15 s $=\frac{3}{4}T$. The coil travels one amplitude every $\frac{1}{4}T$: distance $=3\times2.0=%s$ cm. The compression moves $vt=3.0\times0.15=%s$ m. A: only 2 amplitudes counted; B: compression distance wrong (half the time used); D: coil wrongly taken to move with the compression.' % (sf(path, 2), sf(v9 * t9, 2))))

# MC50 難：疏部範圍內、向右運動且位移向左
w = Wave(0.5, 'R', -1)
X1, X2, X3 = 0.125, 0.375, 0.625
info = [(w.dens(x), w.vel(x), w.D(x) > 0) for x in (X1, X2, X3)]
# (1) X1 處密度低於正常 (2) X2 的粒子向右運動 (3) X3 的粒子位移向右
c1 = w.dens(X1) == '-'
c2 = w.vel(X2) == 'R'
c3 = w.D(X3) > 0
assert (c1, c2, c3) == (False, True, True), info
Q.append(mc(3,
    r'一列聲波在空氣中向左傳播。' + G(w)[0] + r'X、Y、Z 為一些空氣粒子的平衡位置。在圖示時刻，下列哪些陳述是正確的？\\(1) X 處的空氣密度低於正常。\\(2) 平衡位置在 Y 的空氣粒子正向右運動。\\(3) 平衡位置在 Z 的空氣粒子的位移向右。',
    r'A sound wave travels to the left in air. ' + G(w)[1] + r' X, Y and Z are the equilibrium positions of some air particles. At the instant shown, which of the following statements are correct?\\(1) The air density at X is lower than normal.\\(2) The air particle at Y is moving to the right.\\(3) The air particle at Z is displaced to the right.',
    st('23'), [st('1'), st('12'), st('13')], 'A',
    r'(1) 錯：$\frac{1}{2}\lambda$ 處是疏部中心，$0$ 處是密部中心，X 在 $0$ 至 $\frac{1}{4}\lambda$ 之間，屬密部範圍，密度高於正常。(2) 對：' + VZ + r'線圖左移後 Y 的值增大，即向右運動。(3) 對：Z 處線圖在 x 軸上方，取向右為正，所以位移向右。',
    r'(1) Wrong: there is a rarefaction centre at $\frac{1}{2}\lambda$ and a compression centre at $0$; X lies between $0$ and $\frac{1}{4}\lambda$, within the compression, so the density is higher than normal. (2) Correct: ' + VE + r' Shifting the graph left increases the value at Y, so Y moves right. (3) Correct: the graph at Z is above the axis and right is positive, so Z is displaced to the right.',
    **figs(dxg, w, pts=[(X1, 'X'), (X2, 'Y'), (X3, 'Z')])))
assert w.kind(0.5) == 'R' and w.kind(0) == 'C'

# =====================================================================
# SQ（30 題）
# =====================================================================
# SQ1 易：彈簧圖
w = Wave(0, 'R', 1)
lam = 0.48
f = 2.5
Q.append(sq(1,
    r'一名學生以 2.5 Hz 的頻率前後推拉一條長彈簧的一端，產生一列向右傳播的縱波。下圖顯示某一時刻的彈簧，每條直線代表一個線圈。圖中標示了兩個相鄰密部中心之間的距離。',
    r'A student pushes and pulls one end of a long slinky spring back and forth at 2.5 Hz, producing a longitudinal wave travelling to the right. The figure shows the spring at a certain instant; each vertical line represents a coil. The distance between the centres of two adjacent compressions is marked.',
    [P(1, 1, r'箭咀 X 和 Y 所指的位置，哪一個是疏部的中心？', r'Which of the positions X and Y marked by the arrows is the centre of a rarefaction?',
       r'Y', r'Y', '1A'),
     P(1, 1, r'這列波的波長是多少？', r'What is the wavelength of the wave?',
       r'$\lambda=48$ cm（相鄰密部中心的距離）', r'$\lambda=48$ cm (distance between adjacent centres of compression)', '1A'),
     P(2, 2, r'求這列波沿彈簧傳播的速率。', r'Find the speed of the wave along the spring.',
       r'$v=f\lambda=2.5\times0.48$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(f * lam, 2),
       r'$v=f\lambda=2.5\times0.48$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(f * lam, 2), '1M+1A')],
    **figs(spring, w, regions=[(0.5, 'X'), (1.0, 'Y')], dim=(0.5, 1.5, '48 cm'))))
assert w.kind(1.0) == 'R' and w.kind(0.5) == 'C'

# SQ2 易：位移–距離圖找密部、疏部、靜止粒子
w = Wave(0.25, 'R', 1)
xs = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75]
labs = 'KLMNPQR'
pts = list(zip(xs, labs))
Cs = [l for x, l in pts if w.kind(x) == 'C']
Rs = [l for x, l in pts if w.kind(x) == 'R']
St = [l for x, l in pts if w.vel(x) == '0']
assert Cs == ['K', 'P'] and Rs == ['M', 'R'] and St == ['L', 'N', 'Q'], (Cs, Rs, St)
Q.append(sq(1,
    r'一列縱波向右傳播。' + G(w)[0] + r'K 至 R 為介質中一些粒子的平衡位置。',
    r'A longitudinal wave travels to the right. ' + G(w)[1] + r' K to R are the equilibrium positions of some particles in the medium.',
    [P(1, 1, r'寫出所有位於密部中心的點。', r'Write down all the points at centres of compression.',
       r'K 和 P', r'K and P', '1A'),
     P(1, 1, r'寫出所有位於疏部中心的點。', r'Write down all the points at centres of rarefaction.',
       r'M 和 R', r'M and R', '1A'),
     P(1, 1, r'此刻哪些粒子瞬時靜止？', r'Which particles are momentarily at rest at this instant?',
       r'L、N 和 Q（位移最大）', r'L, N and Q (maximum displacement)', '1A')],
    **figs(dxg, w, pts=pts)))

# SQ3 易：揚聲器（文字）
Q.append(sq(1,
    r'揚聲器的紙盆前後振動，在空氣中發出聲波。',
    r'The cone of a loudspeaker vibrates back and forth and sends out a sound wave in air.',
    [P(1, 1, r'聲波是橫波還是縱波？', r'Is the sound wave transverse or longitudinal?',
       r'縱波', r'Longitudinal', '1A'),
     P(2, 3, r'解釋紙盆的振動如何在空氣中產生密部和疏部。', r'Explain how the vibration of the cone produces compressions and rarefactions in the air.',
       r'紙盆向前移動時把前面的空氣粒子推近，形成密部。\quad 1\\紙盆向後移動時前面的空氣粒子散開，形成疏部。\quad 1',
       r'When the cone moves forward it pushes the air particles in front closer together, forming a compression. \quad 1\\When the cone moves backward the air particles in front spread out, forming a rarefaction. \quad 1', '1+1'),
     P(1, 2, r'一名學生說：「揚聲器前面的空氣被聲波一直推到聽者的耳朵。」這說法是否正確？解釋你的答案。', r'A student says, "The air in front of the loudspeaker is pushed all the way to the listener’s ear by the sound wave." Is this correct? Explain your answer.',
       r'不正確。空氣粒子只在平衡位置附近前後振動，聲波傳遞的是能量，不是空氣。', r'Incorrect. The air particles only vibrate back and forth about their equilibrium positions; the sound wave transfers energy, not air.', '1')]))

# SQ4 易：粒子分布圖，相鄰平衡位置相距 4.0 cm
w = Wave(0.5, 'R', 1)
lab = {2: 'a', 4: 'b', 6: 'c', 8: 'd'}
assert w.kind(4 / 8) == 'R' and w.kind(8 / 8) == 'C'
Q.append(sq(1,
    r'一列縱波在介質中傳播。下圖上排顯示一些粒子的平衡位置，相鄰兩個平衡位置相距 4.0 cm；下排顯示它們在某一時刻的位置。',
    r'A longitudinal wave travels through a medium. In the figure, the upper row shows the equilibrium positions of some particles, with adjacent positions 4.0 cm apart; the lower row shows their positions at a certain instant.',
    [P(1, 1, r'在 a、b、c、d 中，哪一個粒子位於密部的中心？', r'Among a, b, c and d, which particle is at the centre of a compression?',
       r'd', r'd', '1A'),
     P(1, 1, r'在 a、b、c、d 中，哪一個粒子位於疏部的中心？', r'Among a, b, c and d, which particle is at the centre of a rarefaction?',
       r'b', r'b', '1A'),
     P(2, 2, r'求這列波的波長。', r'Find the wavelength of the wave.',
       r'相鄰兩個密部中心相距 8 個間距 \quad 1M\\$\lambda=8\times4.0=%s$ cm \quad 1A' % sf(32, 2),
       r'Adjacent centres of compression are 8 spacings apart \quad 1M\\$\lambda=8\times4.0=%s$ cm \quad 1A' % sf(32, 2), '1M+1A')],
    **figs(prow, w, labels=lab, arrow=False)))

# SQ5 易：彈簧實驗描述
Q.append(sq(1,
    r'老師想在課堂上用一條長彈簧（slinky）示範縱波。彈簧放在光滑桌面上，一端固定，另一端由學生拿着。彈簧中間的一個線圈上綁了一條小絲帶。',
    r'A teacher wants to demonstrate a longitudinal wave in class with a long slinky spring. The spring lies on a smooth bench with one end fixed and the other end held by a student. A small ribbon is tied to one coil in the middle of the spring.',
    [P(1, 2, r'描述學生應怎樣移動手才能在彈簧上產生連續的縱波。', r'Describe how the student should move his hand to produce a continuous longitudinal wave on the spring.',
       r'沿彈簧的方向（前後）不斷推拉彈簧的一端。', r'Push and pull the end of the spring back and forth repeatedly along the length of the spring.', '1'),
     P(1, 2, r'描述波經過時絲帶的運動。', r'Describe the motion of the ribbon as the wave passes.',
       r'絲帶沿彈簧方向在原位置附近前後振動。', r'The ribbon vibrates back and forth along the spring about its original position.', '1'),
     P(2, 3, r'絲帶的運動如何顯示波傳遞能量，而不是傳遞介質？', r'How does the motion of the ribbon show that the wave transfers energy rather than the medium?',
       r'絲帶開始振動，表示能量傳到該處。\quad 1\\但絲帶沒有隨波前進，振動後仍留在原位置附近。\quad 1',
       r'The ribbon starts to vibrate, showing that energy reaches it. \quad 1\\But it does not travel with the wave; it stays near its original position. \quad 1', '1+1')]))

# SQ6 易：數據表
w = Wave(0, 'R', 1)
xs_cm = [0, 10, 20, 30, 40, 50, 60, 70, 80]
lam_cm = 80
amp = 3
vals = []
for xc in xs_cm:
    v = amp * w.D(xc / lam_cm)
    vals.append('0' if abs(v) < 1e-9 else ('%+.1f' % v).replace('+', '').replace('-', '$-$'))
assert w.kind(40 / 80) == 'C' and w.kind(0) == 'R'
Q.append(sq(1,
    r'一列縱波在一條長彈簧上傳播。下表列出某一時刻一些線圈的平衡位置 $x$ 及它們的位移 $s$（取向右的位移為正）。',
    r'A longitudinal wave travels along a long slinky spring. The table shows the equilibrium positions $x$ of some coils and their displacements $s$ at a certain instant (displacement to the right is positive).',
    [P(1, 1, r'在表中哪一個位置的線圈位於密部的中心？', r'At which position in the table is the coil at the centre of a compression?',
       r'$x=40$ cm', r'$x=40$ cm', '1A'),
     P(1, 1, r'在表中哪些位置的線圈位於疏部的中心？', r'At which positions in the table are the coils at centres of rarefaction?',
       r'$x=0$ 及 $x=80$ cm', r'$x=0$ and $x=80$ cm', '1A'),
     P(1, 1, r'這列波的波長是多少？', r'What is the wavelength of the wave?',
       r'80 cm', r'80 cm', '1A')],
    **figs(table, [(r'$x$ / cm', [str(v) for v in xs_cm]), (r'$s$ / mm', vals)], cw=0.95, hw=1.4)))

# SQ7 易：線圖讀振幅、波長
w = Wave(0, 'R', 1)
Q.append(sq(1,
    r'一列縱波向右傳播。' + G(w)[0],
    r'A longitudinal wave travels to the right. ' + G(w)[1],
    [P(1, 1, r'寫出這列波的振幅。', r'Write down the amplitude of the wave.', r'4 mm', r'4 mm', '1A'),
     P(1, 1, r'寫出這列波的波長。', r'Write down the wavelength of the wave.', r'1.2 m', r'1.2 m', '1A'),
     P(2, 2, r'求一個密部中心與最接近的疏部中心之間的距離，並寫出此刻其中一個密部中心的位置。', r'Find the distance between a centre of compression and the nearest centre of rarefaction, and write down the position of one centre of compression at this instant.',
       r'距離 $=\frac{1}{2}\lambda=0.6$ m \quad 1A\\密部中心在 0.6 m（或 1.8 m）處 \quad 1A',
       r'Distance $=\frac{1}{2}\lambda=0.6$ m \quad 1A\\A centre of compression is at 0.6 m (or 1.8 m) \quad 1A', '1A+1A')],
    **figs(dxg, w, ticks=[(i * 0.25, sf(0.3 * i, 2)) for i in range(1, 9)], xunit='m', yt='4', yunit='mm', W=8.5)))
assert w.kind(0.5) == 'C' and w.kind(1.5) == 'C'

# SQ8 易：解釋密部中心的位移
w = Wave(0, 'R', 1)
coils = {6: 'X', 9: 'Y'}
assert w.kind(6 / 12) == 'C' and w.vel(9 / 12) == '0'
Q.append(sq(1,
    r'一列縱波沿一條長彈簧向右傳播。下圖顯示某一時刻的彈簧，X 和 Y 是其中兩個線圈。',
    r'A longitudinal wave travels to the right along a long slinky spring. The figure shows the spring at a certain instant; X and Y are two of the coils.',
    [P(1, 1, r'線圈 X 位於密部還是疏部的中心？', r'Is coil X at the centre of a compression or a rarefaction?',
       r'密部的中心', r'Centre of a compression', '1A'),
     P(2, 2, r'線圈 X 此刻的位移是多少？解釋你的答案。', r'What is the displacement of coil X at this instant? Explain your answer.',
       r'零。\quad 1\\X 兩旁的線圈都向 X 靠攏（左邊的向右移、右邊的向左移），X 本身在平衡位置。\quad 1',
       r'Zero. \quad 1\\The coils on both sides move towards X (those on the left displaced right, those on the right displaced left), while X itself is at its equilibrium position. \quad 1', '1+1'),
     P(1, 1, r'線圈 Y 此刻是靜止還是運動中？', r'Is coil Y at rest or moving at this instant?',
       r'瞬時靜止（位移最大）', r'Momentarily at rest (maximum displacement)', '1A')],
    **figs(spring, w, coils=coils)))

# SQ9 易：v、f、λ
f, v = 425, 340
lam = v / f
Q.append(sq(1,
    r'一個音叉在空氣中發出頻率為 425 Hz 的聲波，空氣中的聲速為 340 m s$^{-1}$。',
    r'A tuning fork emits a sound wave of frequency 425 Hz in air. The speed of sound in air is 340 m s$^{-1}$.',
    [P(2, 2, r'求聲波的波長。', r'Find the wavelength of the sound wave.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{340}{425}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2),
       r'$\lambda=\dfrac{v}{f}=\dfrac{340}{425}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2), '1M+1A'),
     P(1, 1, r'在某一時刻，一個密部中心與相鄰疏部中心相距多遠？', r'At a certain instant, how far apart are the centre of a compression and the centre of the adjacent rarefaction?',
       r'$\frac{1}{2}\lambda=%s$ m' % sf(lam / 2, 2), r'$\frac{1}{2}\lambda=%s$ m' % sf(lam / 2, 2), '1A'),
     P(1, 1, r'每秒有多少個密部經過空氣中某一點？', r'How many compressions pass a point in the air each second?',
       r'425 個', r'425', '1A')]))

# ---------------- SQ 中 ----------------
# SQ10 中：向右傳播，密部、粒子運動
w = Wave(0.5, 'R', 1)
pts = list(zip([0.25, 0.5, 0.75, 1.0, 1.25, 1.5], 'PQRSTU'))
assert [l for x, l in pts if w.kind(x) == 'C'] == ['S']
assert [l for x, l in pts if w.kind(x) == 'R'] == ['Q', 'U']
assert w.vel(1.0) == 'R' and [l for x, l in pts if w.vel(x) == 'L'] == ['Q', 'U']
Q.append(sq(2,
    r'一列縱波向右傳播。' + G(w)[0] + r'P 至 U 為一些粒子的平衡位置。',
    r'A longitudinal wave travels to the right. ' + G(w)[1] + r' P to U are the equilibrium positions of some particles.',
    [P(1, 1, r'寫出此刻位於密部中心的點。', r'Write down the point at a centre of compression at this instant.',
       r'S', r'S', '1A'),
     P(2, 2, r'此刻平衡位置在 S 的粒子向哪方運動？解釋你的答案。', r'In which direction is the particle at S moving at this instant? Explain your answer.',
       r'向右。\quad 1A\\把線圖向右（傳播方向）稍移，S 的位移變為正（向右）；或：密部中心的粒子向傳播方向運動。\quad 1',
       r'To the right. \quad 1A\\Shifting the graph slightly to the right (direction of travel), the displacement at S becomes positive (to the right); or: particles at a compression centre move in the direction of travel. \quad 1', '1A+1'),
     P(1, 1, r'此刻平衡位置在哪些點的粒子正以最高速率向左運動？', r'Which particles are moving to the left with the greatest speed at this instant?',
       r'Q 和 U（疏部中心）', r'Q and U (centres of rarefaction)', '1A')],
    **figs(dxg, w, pts=pts)))

# SQ11 中：取向左為正、向左傳播
w = Wave(0.25, 'L', -1)
pts = list(zip([0.25, 0.5, 0.75, 1.0], 'WXYZ'))
assert w.kind(0.75) == 'C' and w.kind(0.25) == 'R' and w.vel(0.75) == 'L' and w.vel(0.5) == '0'
Q.append(sq(2,
    r'一列縱波沿一條長彈簧向左傳播。' + G(w)[0] + r'W、X、Y、Z 為一些線圈的平衡位置。',
    r'A longitudinal wave travels to the left along a long slinky spring. ' + G(w)[1] + r' W, X, Y and Z are the equilibrium positions of some coils.',
    [P(1, 1, r'在 W、X、Y、Z 中，哪一點是密部的中心？', r'Among W, X, Y and Z, which point is the centre of a compression?',
       r'Y', r'Y', '1A'),
     P(2, 3, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'線圖取向左為正。Y 左邊的線圈位移為負，即向右；\quad 1\\Y 右邊的線圈位移為正，即向左，線圈向 Y 集中。\quad 1',
       r'Displacement to the left is positive. Coils just left of Y have negative displacement, i.e. to the right; \quad 1\\coils just right of Y have positive displacement, i.e. to the left, so the coils crowd towards Y. \quad 1', '1+1'),
     P(2, 2, r'描述此刻平衡位置在 X 和 Y 的線圈的運動狀態。', r'Describe the state of motion of the coils at X and Y at this instant.',
       r'X：瞬時靜止（位移最大）。\quad 1\\Y：以最高速率向左運動。\quad 1',
       r'X: momentarily at rest (maximum displacement). \quad 1\\Y: moving to the left with maximum speed. \quad 1', '1+1')],
    **figs(dxg, w, pts=pts)))

# SQ12 中：粒子分布圖，向左傳播
w = Wave(0.25, 'R', -1)
lab = {2: 'J', 4: 'K', 6: 'L', 8: 'M', 10: 'N'}
k = {v: w.kind(i / 8) for i, v in lab.items()}
vv = {v: w.vel(i / 8) for i, v in lab.items()}
assert k == {'J': 'C', 'K': 'mL', 'L': 'R', 'M': 'mR', 'N': 'C'}, k
assert vv['J'] == 'L' and vv['L'] == 'R'
Q.append(sq(2,
    r'一列聲波在空氣中向左傳播。下圖上排顯示一些空氣粒子的平衡位置，下排顯示它們在某一時刻的位置。',
    r'A sound wave travels to the left in air. In the figure, the upper row shows the equilibrium positions of some air particles and the lower row shows their positions at a certain instant.',
    [P(1, 1, r'在 J 至 N 中，哪些粒子位於密部的中心？', r'Among J to N, which particles are at centres of compression?',
       r'J 和 N', r'J and N', '1A'),
     P(1, 1, r'在 J 至 N 中，哪一個粒子正以最高速率向右運動？', r'Among J to N, which particle is moving to the right with the greatest speed?',
       r'L（疏部中心，向傳播方向的相反方向運動）', r'L (centre of rarefaction; moves opposite to the direction of travel)', '1A'),
     P(2, 2, r'在 J 至 N 中，哪些粒子瞬時靜止？它們有甚麼共通點？', r'Among J to N, which particles are momentarily at rest? What do they have in common?',
       r'K 和 M \quad 1A\\它們的位移最大（位於密部與疏部之間）。\quad 1',
       r'K and M \quad 1A\\They are at maximum displacement (between a compression and a rarefaction). \quad 1', '1A+1')],
    **figs(prow, w, labels=lab)))

# SQ13 中：線圖連刻度、求 f、密部位置、T/4 後
w = Wave(0, 'R', 1)
v, lam = 330, 0.60
f = v / lam
Q.append(sq(2,
    r'一列聲波在空氣中向右傳播，聲速為 330 m s$^{-1}$。' + G(w)[0],
    r'A sound wave travels to the right in air at 330 m s$^{-1}$. ' + G(w)[1],
    [P(2, 2, r'求聲波的頻率。', r'Find the frequency of the sound.',
       r'$\lambda=0.60$ m \quad 1A\\$f=\dfrac{v}{\lambda}=\dfrac{330}{0.60}=%s$ Hz \quad 1A' % sf(f, 3),
       r'$\lambda=0.60$ m \quad 1A\\$f=\dfrac{v}{\lambda}=\dfrac{330}{0.60}=%s$ Hz \quad 1A' % sf(f, 3), '1A+1A'),
     P(1, 1, r'寫出此刻氣壓最高的位置（以距離表示）。', r'Write down the position(s) where the air pressure is highest at this instant (in terms of distance).',
       r'0.30 m 及 0.90 m（密部中心）', r'0.30 m and 0.90 m (centres of compression)', '1A'),
     P(2, 2, r'經過四分之一個周期後，在圖中範圍內哪些位置的氣壓最高？', r'After a quarter of a period, at which positions within the range of the graph is the air pressure highest?',
       r'密部向右移動 $\frac{1}{4}\lambda=0.15$ m \quad 1M\\0.45 m 及 1.05 m \quad 1A',
       r'The compressions move $\frac{1}{4}\lambda=0.15$ m to the right \quad 1M\\0.45 m and 1.05 m \quad 1A', '1M+1A')],
    **figs(dxg, w, ticks=[(i * 0.25, '%.2f' % (0.15 * i)) for i in range(1, 9)], xunit='m', W=8.5)))
assert w.kind(0.5) == 'C' and w.kind(1.5) == 'C'

# SQ14 中：預測頻率加倍
Q.append(sq(2,
    r'一名學生以頻率 $f$ 前後推拉一條長彈簧的一端，在彈簧上產生縱波。然後她把推拉的頻率增至 $2f$，彈簧的張力不變。',
    r'A student pushes and pulls one end of a long slinky spring back and forth at frequency $f$, producing a longitudinal wave on the spring. She then increases the frequency to $2f$, with the tension of the spring unchanged.',
    [P(1, 2, r'波沿彈簧傳播的速率會怎樣改變？解釋你的答案。', r'How does the speed of the wave along the spring change? Explain your answer.',
       r'不變，因為波速只由介質（彈簧）決定。', r'Unchanged, because the wave speed depends only on the medium (the spring).', '1'),
     P(2, 2, r'相鄰兩個密部中心的距離會怎樣改變？解釋你的答案。', r'How does the distance between adjacent centres of compression change? Explain your answer.',
       r'該距離是波長，$\lambda=\dfrac{v}{f}$ \quad 1\\$v$ 不變、$f$ 加倍，所以距離減半。\quad 1',
       r'The distance is the wavelength, $\lambda=\dfrac{v}{f}$ \quad 1\\$v$ is unchanged and $f$ is doubled, so the distance is halved. \quad 1', '1+1'),
     P(1, 1, r'每秒經過彈簧上某一點的密部數目會怎樣改變？', r'How does the number of compressions passing a point on the spring per second change?',
       r'加倍（等於頻率）', r'It doubles (equal to the frequency)', '1A')]))

# SQ15 中：活塞與空氣管
f, v = 200, 340
lam = v / f
Q.append(sq(2,
    r'一條長管內充滿空氣。管的一端有一個活塞，活塞沿管的方向以 200 Hz 的頻率前後振動，在管內產生聲波。空氣中的聲速為 340 m s$^{-1}$。',
    r'A long tube is filled with air. A piston at one end of the tube vibrates back and forth along the tube at 200 Hz, producing a sound wave in the tube. The speed of sound in air is 340 m s$^{-1}$.',
    [P(1, 2, r'解釋為何活塞向管內推進時，活塞前面形成密部。', r'Explain why a compression is formed in front of the piston when the piston moves into the tube.',
       r'活塞把前面的空氣粒子推近，空氣被壓縮，密度及氣壓高於正常。', r'The piston pushes the air particles in front closer together, so the air is compressed and its density and pressure are higher than normal.', '1'),
     P(2, 2, r'求管內相鄰兩個密部中心的距離。', r'Find the distance between adjacent centres of compression in the tube.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{340}{200}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2),
       r'$\lambda=\dfrac{v}{f}=\dfrac{340}{200}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2), '1M+1A'),
     P(1, 1, r'由活塞開始向前推進至它下一次開始向前推進，活塞前面最先形成的密部的中心前進了多遠？', r'From the moment the piston starts moving forward until it next starts moving forward, how far has the centre of the first compression formed in front of the piston travelled?',
       r'一個波長，即 %s m' % sf(lam, 2), r'One wavelength, i.e. %s m' % sf(lam, 2), '1A')]))

# SQ16 中：數據表（向右傳播）
w = Wave(0.25, 'R', 1)
xs_cm = [0, 15, 30, 45, 60, 75, 90, 105, 120]
lam_cm = 120
vals = []
for xc in xs_cm:
    v = 2.5 * w.D(xc / lam_cm)
    vals.append('0' if abs(v) < 1e-9 else ('%.1f' % v).replace('-', '$-$'))
assert w.kind(30 / 120) == 'C' and w.kind(90 / 120) == 'R' and w.vel(30 / 120) == 'R' and w.vel(0) == '0'
Q.append(sq(2,
    r'一列縱波在一條金屬棒中向右傳播。下表列出某一時刻棒中一些粒子的平衡位置 $x$ 及它們的位移 $s$（取向右的位移為正）。',
    r'A longitudinal wave travels to the right in a metal rod. The table shows the equilibrium positions $x$ of some particles in the rod and their displacements $s$ at a certain instant (displacement to the right is positive).',
    [P(1, 1, r'寫出此刻位於密部中心的粒子的平衡位置。', r'Write down the equilibrium position of the particle at a centre of compression at this instant.',
       r'$x=30$ cm', r'$x=30$ cm', '1A'),
     P(1, 1, r'寫出此刻位於疏部中心的粒子的平衡位置。', r'Write down the equilibrium position of the particle at a centre of rarefaction at this instant.',
       r'$x=90$ cm', r'$x=90$ cm', '1A'),
     P(2, 2, r'此刻平衡位置在 $x=30$ cm 及 $x=60$ cm 的粒子分別向哪方運動？', r'In which directions are the particles at $x=30$ cm and $x=60$ cm moving at this instant?',
       r'$x=30$ cm：向右（密部中心向傳播方向運動）\quad 1\\$x=60$ cm：瞬時靜止（位移最大）\quad 1',
       r'$x=30$ cm: to the right (compression centre moves in the direction of travel) \quad 1\\$x=60$ cm: momentarily at rest (maximum displacement) \quad 1', '1+1')],
    **figs(table, [(r'$x$ / cm', [str(v) for v in xs_cm]), (r'$s$ / mm', vals)], cw=0.95, hw=1.4)))
assert w.vel(60 / 120) == '0'

# SQ17 中：之後的密部位置
w = Wave(0.5, 'R', -1)
pts = list(zip([0.25, 0.5, 0.75, 1.0, 1.25], 'EFGHI'))
assert w.kind(1.0) == 'C' and w.kind(0.5) == 'R'
w4 = Wave(0.75, 'R', -1)  # T/4 後，向左移 λ/4
assert w4.kind(0.75) == 'C' and w4.kind(0.25) == 'R'
Q.append(sq(2,
    r'一列縱波向左傳播，周期為 $T$。' + G(w)[0] + r'E 至 I 為一些粒子的平衡位置。',
    r'A longitudinal wave of period $T$ travels to the left. ' + G(w)[1] + r' E to I are the equilibrium positions of some particles.',
    [P(1, 1, r'在 E 至 I 中，哪一點此刻是密部的中心？', r'Among E to I, which point is the centre of a compression at this instant?',
       r'H', r'H', '1A'),
     P(2, 2, r'經過 $\frac{1}{4}T$ 後，在 E 至 I 中哪一點會是密部的中心？解釋你的答案。', r'After $\frac{1}{4}T$, which point among E to I will be the centre of a compression? Explain your answer.',
       r'G \quad 1A\\波形在 $\frac{1}{4}T$ 內向左移動 $\frac{1}{4}\lambda$，密部中心由 H 移到 G。\quad 1',
       r'G \quad 1A\\In $\frac{1}{4}T$ the waveform moves $\frac{1}{4}\lambda$ to the left, so the compression centre moves from H to G. \quad 1', '1A+1'),
     P(1, 1, r'經過 $\frac{1}{2}T$ 後，平衡位置在 H 的粒子位於密部中心、疏部中心，還是兩者皆不是？', r'After $\frac{1}{2}T$, is the particle at H at a centre of compression, a centre of rarefaction, or neither?',
       r'疏部中心', r'Centre of rarefaction', '1A')],
    **figs(dxg, w, pts=pts)))

# SQ18 中：彈簧圖 + 時間
w = Wave(0.25, 'R', 1)
lam, f = 0.60, 1.5
v = f * lam
Lsp = 4.5
Q.append(sq(2,
    r'一列縱波沿一條長 4.5 m 的彈簧向右傳播。下圖顯示某一時刻的部分彈簧，圖中標示了一個密部中心與相鄰疏部中心之間的距離。波的頻率為 1.5 Hz。',
    r'A longitudinal wave travels to the right along a slinky spring 4.5 m long. The figure shows part of the spring at a certain instant, with the distance between the centre of a compression and the centre of the adjacent rarefaction marked. The frequency of the wave is 1.5 Hz.',
    [P(1, 1, r'求波長。', r'Find the wavelength.', r'$\lambda=2\times30=60$ cm', r'$\lambda=2\times30=60$ cm', '1A'),
     P(2, 2, r'求波速。', r'Find the wave speed.',
       r'$v=f\lambda=1.5\times0.60$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
       r'$v=f\lambda=1.5\times0.60$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 1, r'一個密部由彈簧一端傳到另一端需時多久？', r'How long does a compression take to travel from one end of the spring to the other?',
       r'$t=\dfrac{4.5}{%s}=%s$ s' % (sf(v, 2), sf(Lsp / v, 2)), r'$t=\dfrac{4.5}{%s}=%s$ s' % (sf(v, 2), sf(Lsp / v, 2)), '1A')],
    **figs(spring, w, dim=(0.25, 0.75, '30 cm'))))
assert w.kind(0.25) == 'C' and w.kind(0.75) == 'R'

# SQ19 中：同相、反相
Q.append(sq(2,
    r'一列縱波沿一條長彈簧傳播，波長為 0.80 m。在某一時刻，線圈 X 位於密部的中心。線圈 Y 的平衡位置在 X 的傳播方向前方 0.40 m，線圈 Z 的平衡位置在 X 前方 0.80 m。',
    r'A longitudinal wave of wavelength 0.80 m travels along a long slinky spring. At a certain instant, coil X is at the centre of a compression. Coil Y’s equilibrium position is 0.40 m ahead of X along the direction of travel, and coil Z’s is 0.80 m ahead of X.',
    [P(1, 1, r'此刻線圈 Y 位於密部中心、疏部中心，還是兩者皆不是？', r'At this instant, is coil Y at a centre of compression, a centre of rarefaction, or neither?',
       r'疏部中心（相距 $\frac{1}{2}\lambda$）', r'Centre of rarefaction ($\frac{1}{2}\lambda$ away)', '1A'),
     P(2, 2, r'比較線圈 X 與 Y 的運動方向，並解釋。', r'Compare the directions of motion of coils X and Y, and explain.',
       r'運動方向總是相反（反相）。\quad 1\\因為兩者相距半個波長。\quad 1',
       r'They always move in opposite directions (antiphase). \quad 1\\Because they are half a wavelength apart. \quad 1', '1+1'),
     P(1, 1, r'比較線圈 X 與 Z 的運動。', r'Compare the motions of coils X and Z.',
       r'兩者同相，運動完全相同（相距一個波長）。', r'They are in phase and move in exactly the same way (one wavelength apart).', '1A')]))

# SQ20 中：描述粒子在半個周期內的運動
w = Wave(0, 'R', 1)
assert w.kind(1.0) == 'R' and w.vel(1.0) == 'L'
Q.append(sq(2,
    r'一列縱波向右傳播，周期為 $T$。' + G(w)[0] + r'Z 為一個粒子的平衡位置。',
    r'A longitudinal wave of period $T$ travels to the right. ' + G(w)[1] + r' Z is the equilibrium position of a particle.',
    [P(1, 1, r'此刻 Z 位於密部中心還是疏部中心？', r'At this instant, is Z at a centre of compression or a centre of rarefaction?',
       r'疏部中心', r'Centre of rarefaction', '1A'),
     P(3, 4, r'描述平衡位置在 Z 的粒子在其後半個周期內的運動。', r'Describe the motion of the particle at Z during the next half period.',
       r'先向左運動，速率逐漸減小；\quad 1\\在 $\frac{1}{4}T$ 時到達向左的最大位移，瞬時靜止；\quad 1\\然後向右運動，在 $\frac{1}{2}T$ 時回到平衡位置（此時位於密部中心）。\quad 1',
       r'It first moves to the left with decreasing speed; \quad 1\\at $\frac{1}{4}T$ it reaches its maximum displacement to the left and is momentarily at rest; \quad 1\\it then moves to the right and returns to its equilibrium position at $\frac{1}{2}T$ (now at a centre of compression). \quad 1', '1+1+1')],
    **figs(dxg, w, pts=[(1.0, 'Z')])))

# SQ21 中：糾正錯誤說法
Q.append(sq(2,
    r'一名學生說：「在縱波中，位於密部中心的粒子位移最大，因為那裏的粒子最擠迫。」',
    r'A student says, "In a longitudinal wave, the particle at the centre of a compression has the largest displacement, because the particles are most crowded there."',
    [P(2, 3, r'解釋為何這說法不正確。', r'Explain why this statement is incorrect.',
       r'密部中心兩旁的粒子向它靠攏（左邊向右位移、右邊向左位移），\quad 1\\中心的粒子本身位移為零。\quad 1',
       r'The particles on both sides move towards the centre (those on the left displaced right, those on the right displaced left), \quad 1\\while the particle at the centre itself has zero displacement. \quad 1', '1+1'),
     P(1, 1, r'位移最大的粒子位於哪裏？', r'Where are the particles with the largest displacement located?',
       r'在密部中心與疏部中心的正中間（相距 $\frac{1}{4}\lambda$）', r'Midway between a centre of compression and a centre of rarefaction ($\frac{1}{4}\lambda$ from each)', '1A'),
     P(1, 1, r'位於密部中心的粒子此刻的速率是怎樣的？', r'What can be said about the speed of the particle at the centre of a compression at this instant?',
       r'速率最大', r'It is at its maximum', '1A')]))

# SQ22 中：刻度線圖 + 時間
w = Wave(0.5, 'R', 1)
lam = 2.0
f = 170
v = f * lam
Q.append(sq(2,
    r'一列縱波在一條長鋼軌中向右傳播，頻率為 170 Hz。' + G(w)[0],
    r'A longitudinal wave of frequency 170 Hz travels to the right in a long steel rail. ' + G(w)[1],
    [P(1, 1, r'寫出此刻在 $0<x<4.0$ m 範圍內密部中心的位置。', r'Write down the position of the centre of compression within $0<x<4.0$ m at this instant.',
       r'2.0 m', r'2.0 m', '1A'),
     P(2, 2, r'求波在鋼軌中的速率。', r'Find the speed of the wave in the rail.',
       r'$\lambda=2.0$ m \quad 1A\\$v=f\lambda=170\times2.0=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3),
       r'$\lambda=2.0$ m \quad 1A\\$v=f\lambda=170\times2.0=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), '1A+1A'),
     P(2, 2, r'求 (a) 中的密部中心到達鋼軌上 $x=3.5$ m 處所需的時間。', r'Find the time taken for the centre of compression in (a) to reach the point $x=3.5$ m on the rail.',
       r'距離 $=3.5-2.0=1.5$ m \quad 1M\\$t=\dfrac{1.5}{%s}=%s$ s \quad 1A' % (sf(v, 3), sf(1.5 / v, 3)),
       r'Distance $=3.5-2.0=1.5$ m \quad 1M\\$t=\dfrac{1.5}{%s}=%s$ s \quad 1A' % (sf(v, 3), sf(1.5 / v, 3)), '1M+1A')],
    **figs(dxg, w, nlam=2.0, ticks=[(i * 0.25, sf(0.5 * i, 2)) for i in range(1, 9)], xunit='m', W=8.5)))
assert w.kind(1.0) == 'C' and w.kind(0.5) == 'R' and w.kind(1.5) == 'R'

# SQ23 中：粒子分布圖求 λ 及 f
w = Wave(0.25, 'R', 1)
sp, v = 2.5, 0.80
lam = 8 * sp
f = v / (lam / 100)
Q.append(sq(2,
    r'一列縱波沿一條彈簧傳播，波速為 0.80 m s$^{-1}$。下圖上排顯示一些線圈的平衡位置，相鄰兩個平衡位置相距 2.5 cm；下排顯示它們在某一時刻的位置。',
    r'A longitudinal wave travels along a slinky spring at 0.80 m s$^{-1}$. In the figure, the upper row shows the equilibrium positions of some coils, with adjacent positions 2.5 cm apart; the lower row shows their positions at a certain instant.',
    [P(2, 2, r'求波長。', r'Find the wavelength.',
       r'相鄰密部中心相距 8 個間距 \quad 1M\\$\lambda=8\times2.5=%s$ cm \quad 1A' % sf(lam, 2),
       r'Adjacent centres of compression are 8 spacings apart \quad 1M\\$\lambda=8\times2.5=%s$ cm \quad 1A' % sf(lam, 2), '1M+1A'),
     P(2, 2, r'求波的頻率。', r'Find the frequency of the wave.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{0.80}{0.20}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2),
       r'$f=\dfrac{v}{\lambda}=\dfrac{0.80}{0.20}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2), '1M+1A')],
    **figs(prow, w, arrow=False)))

# SQ24 中：氣壓
w = Wave(0, 'L', 1)
pts = list(zip([0.25, 0.5, 0.75, 1.0], 'KLMN'))
assert w.kind(1.0) == 'C' and w.kind(0.5) == 'R' and w.vel(0.25) == '0'
Q.append(sq(2,
    r'一列聲波在空氣中向右傳播。' + G(w)[0] + r'K、L、M、N 為一些空氣粒子的平衡位置。',
    r'A sound wave travels to the right in air. ' + G(w)[1] + r' K, L, M and N are the equilibrium positions of some air particles.',
    [P(1, 1, r'在 K、L、M、N 中，哪一處的氣壓最高？', r'Among K, L, M and N, where is the air pressure highest?',
       r'N（密部中心）', r'N (centre of compression)', '1A'),
     P(1, 1, r'在 K、L、M、N 中，哪一處的氣壓最低？', r'Among K, L, M and N, where is the air pressure lowest?',
       r'L（疏部中心）', r'L (centre of rarefaction)', '1A'),
     P(2, 3, r'K 處的粒子位移最大。解釋為何 K 處的氣壓正常。', r'The particle at K has maximum displacement. Explain why the air pressure at K is normal.',
       r'K 兩旁的粒子位移方向相同、大小相若，\quad 1\\粒子之間的距離與平衡時差不多，密度正常，所以氣壓正常。\quad 1',
       r'The particles on both sides of K are displaced in the same direction by about the same amount, \quad 1\\so their separation is about the same as at equilibrium; the density, and hence the pressure, is normal. \quad 1', '1+1')],
    **figs(dxg, w, pts=pts)))

# ---------------- SQ 難 ----------------
# SQ25 難：實線 t=0、虛線 t=0.05 s
w0 = Wave(0, 'R', 1)
w1 = Wave(-0.25, 'R', 1)
lam, dt = 0.80, 0.05
v = (lam / 4) / dt
f = v / lam
assert w0.kind(0.5) == 'C' and w1.kind(0.75) == 'C' and w1.kind(1.75) == 'C'
assert abs(1 / f / 4 - dt) < 1e-12
Q.append(sq(3,
    r'一列縱波向右傳播。下圖的實線顯示 $t=0$ 時的位移–距離關係線圖，虛線顯示 $t=0.05$ s 時的線圖（取向右的位移為正）。已知在這 0.05 s 內波形移動的距離少於半個波長。',
    r'A longitudinal wave travels to the right. In the figure, the solid curve is the displacement–distance graph at $t=0$ and the dashed curve is that at $t=0.05$ s (displacement to the right is positive). It is known that the waveform moves less than half a wavelength in these 0.05 s.',
    [P(2, 2, r'求波速。', r'Find the wave speed.',
       r'波形向右移動 20 cm $=0.20$ m \quad 1M\\$v=\dfrac{0.20}{0.05}=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
       r'The waveform moves 20 cm $=0.20$ m to the right \quad 1M\\$v=\dfrac{0.20}{0.05}=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 1, r'求波的頻率。', r'Find the frequency of the wave.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{%s}{0.80}=%s$ Hz' % (sf(v, 2), sf(f, 2)), r'$f=\dfrac{v}{\lambda}=\dfrac{%s}{0.80}=%s$ Hz' % (sf(v, 2), sf(f, 2)), '1A'),
     P(1, 1, r'寫出 $t=0.05$ s 時圖中所有密部中心的位置。', r'Write down the positions of all the centres of compression shown in the graph at $t=0.05$ s.',
       r'60 cm 及 140 cm', r'60 cm and 140 cm', '1A'),
     P(2, 2, r'平衡位置在 40 cm 的粒子在 $t=0$ 時位於密部中心。描述它在 $t=0.05$ s 時的位移及運動狀態。', r'The particle with equilibrium position at 40 cm is at a centre of compression at $t=0$. Describe its displacement and state of motion at $t=0.05$ s.',
       r'0.05 s $=\frac{1}{4}T$，它向右的位移最大，\quad 1\\瞬時靜止。\quad 1',
       r'0.05 s $=\frac{1}{4}T$, so it has its maximum displacement to the right \quad 1\\and is momentarily at rest. \quad 1', '1+1')],
    **figs(dxg, w0, dashed=w1, ticks=[(i * 0.25, str(20 * i)) for i in range(1, 9)], xunit='cm', W=8.5)))
assert w1.D(0.5) > 0 and abs(w1.D(0.5) - 1) < 1e-9

# SQ26 難：由粒子運動推斷傳播方向
w = Wave(0.25, 'R', 1)
pts = list(zip([0.25, 0.5, 0.75, 1.0], 'PQRS'))
wl = Wave(0.25, 'R', -1)
assert w.kind(0.25) == 'C' and wl.vel(0.25) == 'L' and wl.kind(0.75) == 'R' and wl.vel(0.75) == 'R' and wl.fast(0.75)
Q.append(sq(3,
    r'一列縱波在介質中傳播。' + G(w)[0] + r'P、Q、R、S 為一些粒子的平衡位置。此刻平衡位置在 P 的粒子正向左運動。',
    r'A longitudinal wave travels through a medium. ' + G(w)[1] + r' P, Q, R and S are the equilibrium positions of some particles. At this instant the particle at P is moving to the left.',
    [P(1, 1, r'P 是密部中心還是疏部中心？', r'Is P a centre of compression or a centre of rarefaction?',
       r'密部中心', r'Centre of compression', '1A'),
     P(2, 3, r'這列波向哪方傳播？解釋你的答案。', r'In which direction does the wave travel? Explain your answer.',
       r'向左。\quad 1A\\密部中心的粒子向波的傳播方向運動（或用下一刻波形法：線圖向左移時 P 的值才會變為負）。\quad 1',
       r'To the left. \quad 1A\\The particle at a compression centre moves in the direction of travel (or by the next-instant method: only a leftward shift makes the value at P negative). \quad 1', '1A+1'),
     P(1, 1, r'在 Q、R、S 中，哪一個粒子此刻正以最高速率向右運動？', r'Among Q, R and S, which particle is moving to the right with the greatest speed at this instant?',
       r'R（疏部中心）', r'R (centre of rarefaction)', '1A')],
    **figs(dxg, w, pts=pts, arrow=False)))

# SQ27 難：時間計算
v, lam, dQ = 1.5, 0.60, 1.0
tC = (dQ - 1.5 * lam) / v
tR = (dQ - lam) / v
Q.append(sq(3,
    r'一列縱波沿一條長彈簧向右傳播，波速為 1.5 m s$^{-1}$，波長為 0.60 m。在 $t=0$ 時，彈簧上的 P 點是一個疏部的中心。Q 點在 P 右方 1.0 m。',
    r'A longitudinal wave travels to the right along a long slinky spring with speed 1.5 m s$^{-1}$ and wavelength 0.60 m. At $t=0$, point P on the spring is the centre of a rarefaction. Point Q is 1.0 m to the right of P.',
    [P(1, 1, r'在 $t=0$ 時，P 右方最接近 P 的密部中心距離 P 多遠？', r'At $t=0$, how far from P is the nearest centre of compression to the right of P?',
       r'$\frac{1}{2}\lambda=0.30$ m', r'$\frac{1}{2}\lambda=0.30$ m', '1A'),
     P(2, 2, r'求 Q 點最早在甚麼時候成為密部的中心。', r'Find the earliest time at which Q becomes a centre of compression.',
       r'$t=0$ 時密部中心在 P 右方 0.30 m、0.90 m……；最先到達 Q 的在 0.90 m 處，需移動 0.10 m \quad 1M\\$t=\dfrac{0.10}{1.5}=%s$ s \quad 1A' % sf(tC, 2),
       r'At $t=0$ compression centres are 0.30 m, 0.90 m, … right of P; the first to reach Q is at 0.90 m and must move 0.10 m \quad 1M\\$t=\dfrac{0.10}{1.5}=%s$ s \quad 1A' % sf(tC, 2), '1M+1A'),
     P(2, 2, r'求 Q 點最早在甚麼時候成為疏部的中心。', r'Find the earliest time at which Q becomes a centre of rarefaction.',
       r'最先到達 Q 的疏部中心在 P 右方 0.60 m，需移動 0.40 m \quad 1M\\$t=\dfrac{0.40}{1.5}=%s$ s \quad 1A' % sf(tR, 2),
       r'The first rarefaction centre to reach Q is 0.60 m right of P and must move 0.40 m \quad 1M\\$t=\dfrac{0.40}{1.5}=%s$ s \quad 1A' % sf(tR, 2), '1M+1A')]))

# SQ28 難：粒子路程與密部移動距離
f, A, v, t = 4.0, 1.5, 2.4, 0.625
T_ = 1 / f
path = t / T_ * 4 * A
Q.append(sq(3,
    r'一列頻率為 4.0 Hz 的縱波沿一條長彈簧傳播，波速為 2.4 m s$^{-1}$，線圈的振幅為 1.5 cm。',
    r'A longitudinal wave of frequency 4.0 Hz travels along a long slinky spring at 2.4 m s$^{-1}$. The amplitude of the coils is 1.5 cm.',
    [P(2, 2, r'求一個線圈在 0.625 s 內行經的總路程。', r'Find the total distance travelled by a coil in 0.625 s.',
       r'$T=\dfrac{1}{4.0}=0.25$ s，0.625 s $=2.5T$ \quad 1M\\路程 $=2.5\times4\times1.5=%s$ cm \quad 1A' % sf(path, 2),
       r'$T=\dfrac{1}{4.0}=0.25$ s, 0.625 s $=2.5T$ \quad 1M\\Distance $=2.5\times4\times1.5=%s$ cm \quad 1A' % sf(path, 2), '1M+1A'),
     P(1, 1, r'求一個密部在同一段時間內移動的距離。', r'Find the distance moved by a compression in the same time.',
       r'$vt=2.4\times0.625=%s$ m' % sf(v * t, 2), r'$vt=2.4\times0.625=%s$ m' % sf(v * t, 2), '1A'),
     P(2, 3, r'解釋為何 (a) 和 (b) 的答案相差很遠。', r'Explain why the answers to (a) and (b) are so different.',
       r'線圈只在平衡位置附近來回振動，不會隨波前進；\quad 1\\密部是波形，以波速不斷向前移動（波傳遞能量而非介質）。\quad 1',
       r'A coil only vibrates back and forth about its equilibrium position and does not travel with the wave; \quad 1\\a compression is part of the waveform and keeps moving forward at the wave speed (the wave transfers energy, not the medium). \quad 1', '1+1')]))

# SQ29 難：數據表 + 之後的密部位置
w = Wave(0, 'R', 1)
xs_cm = [0, 20, 40, 60, 80, 100, 120, 140, 160]
vals = []
for xc in xs_cm:
    v_ = 4 * w.D(xc / 160)
    vals.append('0' if abs(v_) < 1e-9 else ('%.1f' % v_).replace('-', '$-$'))
f = 2.0
lam = 1.60
assert w.kind(80 / 160) == 'C'
Q.append(sq(3,
    r'一列頻率為 2.0 Hz 的縱波沿一條長彈簧向右傳播。下表列出 $t=0$ 時一些線圈的平衡位置 $x$ 及它們的位移 $s$（取向右的位移為正）。',
    r'A longitudinal wave of frequency 2.0 Hz travels to the right along a long slinky spring. The table shows the equilibrium positions $x$ of some coils and their displacements $s$ at $t=0$ (displacement to the right is positive).',
    [P(1, 1, r'寫出 $t=0$ 時密部中心的位置。', r'Write down the position of the centre of compression at $t=0$.',
       r'$x=80$ cm', r'$x=80$ cm', '1A'),
     P(2, 2, r'求波速。', r'Find the wave speed.',
       r'$\lambda=160$ cm $=1.60$ m \quad 1A\\$v=f\lambda=2.0\times1.60=%s$ m s$^{-1}$ \quad 1A' % sf(f * lam, 2),
       r'$\lambda=160$ cm $=1.60$ m \quad 1A\\$v=f\lambda=2.0\times1.60=%s$ m s$^{-1}$ \quad 1A' % sf(f * lam, 2), '1A+1A'),
     P(2, 2, r'在 $t=0.125$ s 時，這個密部的中心在哪裏？', r'Where is this centre of compression at $t=0.125$ s?',
       r'移動距離 $=%s\times0.125=%s$ m \quad 1M\\在 $x=%s$ cm \quad 1A' % (sf(f * lam, 2), sf(f * lam * 0.125, 2), sf(80 + f * lam * 0.125 * 100, 3)),
       r'Distance moved $=%s\times0.125=%s$ m \quad 1M\\At $x=%s$ cm \quad 1A' % (sf(f * lam, 2), sf(f * lam * 0.125, 2), sf(80 + f * lam * 0.125 * 100, 3)), '1M+1A'),
     P(1, 1, r'在 $t=0.125$ s 時，平衡位置在 $x=80$ cm 的線圈的位移是多少？', r'What is the displacement of the coil with equilibrium position $x=80$ cm at $t=0.125$ s?',
       r'0.125 s $=\frac{1}{4}T$：向右 4.0 mm（向右的位移最大）', r'0.125 s $=\frac{1}{4}T$: 4.0 mm to the right (maximum displacement to the right)', '1A')],
    **figs(table, [(r'$x$ / cm', [str(v) for v in xs_cm]), (r'$s$ / mm', vals)], cw=0.95, hw=1.4)))
assert abs(80 + f * lam * 0.125 * 100 - 120) < 1e-9

# SQ30 難：正方向約定的錯誤
w = Wave(0.5, 'L', 1)
assert w.kind(1.0) == 'R' and w.vel(1.0) == 'L'
Q.append(sq(3,
    r'一列縱波向右傳播。' + G(w)[0] + r'X 為一個粒子的平衡位置。一名學生說：「線圖在 X 處由正值變為負值，所以 X 是密部的中心。」',
    r'A longitudinal wave travels to the right. ' + G(w)[1] + r' X is the equilibrium position of a particle. A student says, "The graph changes from positive to negative at X, so X is the centre of a compression."',
    [P(1, 1, r'X 實際上是密部中心還是疏部中心？', r'Is X actually a centre of compression or a centre of rarefaction?',
       r'疏部中心', r'Centre of rarefaction', '1A'),
     P(2, 3, r'指出該學生的錯誤，並解釋 (a) 的答案。', r'Point out the student’s mistake and explain your answer to (a).',
       r'線圖取向左為正，學生誤當向右為正。\quad 1\\X 左邊的粒子（正值）向左位移，右邊的粒子（負值）向右位移，粒子從 X 散開。\quad 1',
       r'The graph takes displacement to the left as positive, but the student assumed right is positive. \quad 1\\Particles left of X (positive) are displaced left and those right of X (negative) are displaced right, so particles spread out from X. \quad 1', '1+1'),
     P(1, 1, r'此刻平衡位置在 X 的粒子向哪方運動？', r'In which direction is the particle at X moving at this instant?',
       r'向左（疏部中心的粒子向傳播方向的相反方向運動）', r'To the left (a particle at a rarefaction centre moves opposite to the direction of travel)', '1A')],
    **figs(dxg, w, pts=[(1.0, 'X')])))

# =====================================================================
# S 短計算（20 題）
# =====================================================================
# S1 易
d, n = 2.4, 4
Q.append(s(1, 2, 3,
    r'一列縱波沿一條長彈簧傳播。在某一時刻，第 1 個密部中心與第 5 個密部中心相距 2.4 m。求波長。',
    r'A longitudinal wave travels along a long slinky spring. At a certain instant, the centres of the 1st and the 5th compressions are 2.4 m apart. Find the wavelength.',
    r'兩者之間有 4 個波長 \quad 1M\\$\lambda=\dfrac{2.4}{4}=%s$ m \quad 1A' % sf(d / n, 2),
    r'There are 4 wavelengths between them \quad 1M\\$\lambda=\dfrac{2.4}{4}=%s$ m \quad 1A' % sf(d / n, 2)))

# S2 易
d, f = 0.85, 200
Q.append(s(1, 2, 3,
    r'一個揚聲器發出頻率為 200 Hz 的聲波。在某一時刻，空氣中一個密部中心與相鄰疏部中心相距 0.85 m。求聲速。',
    r'A loudspeaker emits a sound wave of frequency 200 Hz. At a certain instant, the centre of a compression and the centre of the adjacent rarefaction in the air are 0.85 m apart. Find the speed of sound.',
    r'$\lambda=2\times0.85=1.70$ m \quad 1M\\$v=f\lambda=200\times1.70=%s$ m s$^{-1}$ \quad 1A' % sf(f * 2 * d, 3),
    r'$\lambda=2\times0.85=1.70$ m \quad 1M\\$v=f\lambda=200\times1.70=%s$ m s$^{-1}$ \quad 1A' % sf(f * 2 * d, 3)))

# S3 易
v, f = 1.2, 3.0
lam = v / f
Q.append(s(1, 2, 3,
    r'一列縱波沿一條彈簧傳播，波速為 1.2 m s$^{-1}$，頻率為 3.0 Hz。求相鄰兩個疏部中心之間的距離。',
    r'A longitudinal wave travels along a slinky spring with speed 1.2 m s$^{-1}$ and frequency 3.0 Hz. Find the distance between the centres of two adjacent rarefactions.',
    r'距離 $=\lambda=\dfrac{v}{f}=\dfrac{1.2}{3.0}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2),
    r'Distance $=\lambda=\dfrac{v}{f}=\dfrac{1.2}{3.0}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2)))

# S4 易：彈簧圖量度
w = Wave(0, 'R', 1)
d3 = 1.5
Q.append(s(1, 2, 3,
    r'一列縱波沿一條長彈簧傳播，頻率為 2.0 Hz。下圖顯示某一時刻的彈簧，圖中標示了兩個密部中心之間的距離。求波速。',
    r'A longitudinal wave of frequency 2.0 Hz travels along a long slinky spring. The figure shows the spring at a certain instant, with the distance between two centres of compression marked. Find the wave speed.',
    r'圖中兩個密部中心相距 2 個波長：$\lambda=\dfrac{1.5}{2}=0.75$ m \quad 1M\\$v=f\lambda=2.0\times0.75=%s$ m s$^{-1}$ \quad 1A' % sf(2.0 * d3 / 2, 2),
    r'The two compression centres are 2 wavelengths apart: $\lambda=\dfrac{1.5}{2}=0.75$ m \quad 1M\\$v=f\lambda=2.0\times0.75=%s$ m s$^{-1}$ \quad 1A' % sf(2.0 * d3 / 2, 2),
    **figs(spring, w, nlam=2.75, dim=(0.5, 2.5, '1.5 m'), arrow=False, per=8, W=10.0, amp=0.9)))
assert w.kind(0.5) == 'C' and w.kind(2.5) == 'C'

# S5 易
t, n = 2.0, 30
Q.append(s(1, 2, 3,
    r'一列縱波在水中傳播。水中某一點平均每秒有 15 個密部經過。若相鄰兩個密部中心相距 0.12 m，求波速。',
    r'A longitudinal wave travels in water. On average, 15 compressions pass a point in the water each second. If adjacent centres of compression are 0.12 m apart, find the wave speed.',
    r'每秒經過的密部數目即頻率：$f=15$ Hz \quad 1M\\$v=f\lambda=15\times0.12=%s$ m s$^{-1}$ \quad 1A' % sf(15 * 0.12, 2),
    r'The number of compressions passing per second is the frequency: $f=15$ Hz \quad 1M\\$v=f\lambda=15\times0.12=%s$ m s$^{-1}$ \quad 1A' % sf(15 * 0.12, 2)))

# S6 易：線圖讀數
w = Wave(0.25, 'R', 1)
Q.append(s(1, 2, 3,
    r'一列縱波向右傳播。' + G(w)[0] + r'求此刻相鄰的密部中心與疏部中心之間的距離。',
    r'A longitudinal wave travels to the right. ' + G(w)[1] + r' Find the distance between a centre of compression and the adjacent centre of rarefaction at this instant.',
    r'由圖，$\lambda=40$ cm（例如 10 cm 至 50 cm 的兩個密部中心）\quad 1A\\距離 $=\frac{1}{2}\lambda=20$ cm \quad 1A',
    r'From the graph, $\lambda=40$ cm (e.g. compression centres at 10 cm and 50 cm) \quad 1A\\Distance $=\frac{1}{2}\lambda=20$ cm \quad 1A',
    **figs(dxg, w, ticks=[(i * 0.25, str(10 * i)) for i in range(1, 9)], xunit='cm', W=8.5)))
assert w.kind(0.25) == 'C' and w.kind(1.25) == 'C' and w.kind(0.75) == 'R'

# S7 中：第 1 至第 7 個密部經過
n, t = 7, 1.5
T_ = t / (n - 1)
Q.append(s(2, 2, 3,
    r'一列縱波沿一條金屬棒傳播。由第 1 個密部經過棒上 P 點至第 7 個密部經過 P 點，共歷時 1.5 s。求波的頻率。',
    r'A longitudinal wave travels along a metal rod. The time from the 1st compression passing point P on the rod to the 7th compression passing P is 1.5 s. Find the frequency of the wave.',
    r'期間有 6 個周期：$T=\dfrac{1.5}{6}=%s$ s \quad 1M\\$f=\dfrac{1}{T}=%s$ Hz \quad 1A' % (sf(T_, 2), sf(1 / T_, 2)),
    r'There are 6 periods in this time: $T=\dfrac{1.5}{6}=%s$ s \quad 1M\\$f=\dfrac{1}{T}=%s$ Hz \quad 1A' % (sf(T_, 2), sf(1 / T_, 2))))

# S8 中
d, t, lam = 2.1, 0.75, 0.35
v = d / t
fq = v / lam
assert sf(v, 2) == '2.8' and sf(fq, 2) == '8.0'
Q.append(s(2, 2, 3,
    r'一個密部沿一條長彈簧在 %s s 內前進了 %s m。若相鄰兩個密部中心相距 %s m，求波的頻率。' % (sf(t, 2), sf(d, 2), sf(lam, 2)),
    r'A compression travels %s m along a long slinky spring in %s s. If adjacent centres of compression are %s m apart, find the frequency of the wave.' % (sf(d, 2), sf(t, 2), sf(lam, 2)),
    r'$v=\dfrac{%s}{%s}=%s$ m s$^{-1}$ \quad 1M\\$f=\dfrac{v}{\lambda}=\dfrac{%s}{%s}=%s$ Hz \quad 1A' % (sf(d, 2), sf(t, 2), sf(v, 2), sf(v, 2), sf(lam, 2), sf(fq, 2)),
    r'$v=\dfrac{%s}{%s}=%s$ m s$^{-1}$ \quad 1M\\$f=\dfrac{v}{\lambda}=\dfrac{%s}{%s}=%s$ Hz \quad 1A' % (sf(d, 2), sf(t, 2), sf(v, 2), sf(v, 2), sf(lam, 2), sf(fq, 2))))

# S9 中：粒子分布圖間距（每個波長 12 個間距）
w = Wave(0.25, 'R', 1)
sp, per, n_ = 2.5, 12, 19
assert w.kind(3 / per) == 'C' and w.kind(9 / per) == 'R' and w.kind(15 / per) == 'C'
k = per // 2
dist = k * sp
Q.append(s(2, 2, 3,
    r'下圖上排顯示一些粒子的平衡位置，相鄰兩個平衡位置相距 %s cm；下排顯示一列縱波經過時它們在某一時刻的位置。求密部中心與相鄰疏部中心之間的距離。' % sf(sp, 2),
    r'In the figure, the upper row shows the equilibrium positions of some particles, with adjacent positions %s cm apart; the lower row shows their positions at a certain instant as a longitudinal wave passes. Find the distance between a centre of compression and the adjacent centre of rarefaction.' % sf(sp, 2),
    r'密部中心（左起第 4 個粒子）與相鄰疏部中心（左起第 10 個粒子）相距 %d 個間距 \quad 1M\\距離 $=%d\times%s=%s$ cm \quad 1A' % (k, k, sf(sp, 2), sf(dist, 2)),
    r'A compression centre (the 4th particle from the left) and the adjacent rarefaction centre (the 10th particle from the left) are %d spacings apart \quad 1M\\Distance $=%d\times%s=%s$ cm \quad 1A' % (k, k, sf(sp, 2), sf(dist, 2)),
    **figs(prow, w, n=n_, per=per, sp=0.5, arrow=False)))

# S10 中：水中聲波
v, f = 1500, 2500
lam = v / f
Q.append(s(2, 2, 3,
    r'一列頻率為 2.5 kHz 的聲波在水中傳播，速率為 1500 m s$^{-1}$。在某一時刻，由某一密部中心（稱為第 1 個密部中心）起沿波的傳播方向數，依次是第 1 個疏部中心、第 2 個密部中心、第 2 個疏部中心……求第 1 個密部中心與第 3 個疏部中心之間的距離。',
    r'A sound wave of frequency 2.5 kHz travels in water at 1500 m s$^{-1}$. At a certain instant, counting along the direction of travel from a certain centre of compression (called the 1st compression centre), the centres that follow are the 1st rarefaction, the 2nd compression, the 2nd rarefaction, and so on. Find the distance between the centre of the 1st compression and the centre of the 3rd rarefaction.',
    r'$\lambda=\dfrac{1500}{2500}=%s$ m \quad 1M\\第 3 個疏部中心在第 1 個密部中心之後 $\frac{1}{2}\lambda+2\lambda$，距離 $=2.5\lambda=%s$ m \quad 1A' % (sf(lam, 2), sf(2.5 * lam, 2)),
    r'$\lambda=\dfrac{1500}{2500}=%s$ m \quad 1M\\The 3rd rarefaction centre is $\frac{1}{2}\lambda+2\lambda$ beyond the 1st compression centre: distance $=2.5\lambda=%s$ m \quad 1A' % (sf(lam, 2), sf(2.5 * lam, 2))))

# S11 中：密部中心粒子何時位移最大
f = 5.0
Q.append(s(2, 2, 3,
    r'一列頻率為 5.0 Hz 的縱波沿一條長彈簧向右傳播。在 $t=0$ 時，線圈 X 位於密部的中心。X 最早在甚麼時候第一次到達向右的最大位移？',
    r'A longitudinal wave of frequency 5.0 Hz travels to the right along a long slinky spring. At $t=0$, coil X is at the centre of a compression. When does X first reach its maximum displacement to the right?',
    r'X 此刻向右（傳播方向）運動，經 $\frac{1}{4}T$ 到達向右的最大位移 \quad 1M\\$t=\dfrac{1}{4}\times\dfrac{1}{5.0}=%s$ s \quad 1A' % sf(0.25 / f, 2),
    r'X is moving to the right (direction of travel) now and reaches its maximum displacement to the right after $\frac{1}{4}T$ \quad 1M\\$t=\dfrac{1}{4}\times\dfrac{1}{5.0}=%s$ s \quad 1A' % sf(0.25 / f, 2)))

# S12 中：線圖 + 波速求頻率
w = Wave(0.5, 'L', 1)
lam = 1.2
v = 4.8
Q.append(s(2, 3, 4,
    r'一列縱波沿一條長彈簧向左傳播，波速為 4.8 m s$^{-1}$。' + G(w)[0] + r'求波的頻率，並寫出此刻圖中密部中心的位置。',
    r'A longitudinal wave travels to the left along a long slinky spring at 4.8 m s$^{-1}$. ' + G(w)[1] + r' Find the frequency of the wave and write down the position of the centre of compression in the graph at this instant.',
    r'$\lambda=1.2$ m \quad 1A\\$f=\dfrac{4.8}{1.2}=%s$ Hz \quad 1A\\密部中心在 0.6 m 及 1.8 m 處（取向左為正）\quad 1A' % sf(v / lam, 2),
    r'$\lambda=1.2$ m \quad 1A\\$f=\dfrac{4.8}{1.2}=%s$ Hz \quad 1A\\Compression centres at 0.6 m and 1.8 m (left is positive) \quad 1A' % sf(v / lam, 2),
    **figs(dxg, w, ticks=[(i * 0.25, sf(0.3 * i, 2)) for i in range(1, 9)], xunit='m', W=8.5)))
assert w.kind(0.5) == 'C' and w.kind(1.5) == 'C' and w.kind(1.0) == 'R'

# S13 中：鋼軌
v, f = 5100, 1700
Q.append(s(2, 2, 3,
    r'縱波在一條鋼棒中的速率為 5100 m s$^{-1}$。棒的一端以 1700 Hz 的頻率振動。求棒中一個密部中心與相鄰疏部中心之間的距離。',
    r'A longitudinal wave travels in a steel bar at 5100 m s$^{-1}$. One end of the bar vibrates at 1700 Hz. Find the distance between a centre of compression and the adjacent centre of rarefaction in the bar.',
    r'$\lambda=\dfrac{5100}{1700}=%s$ m \quad 1M\\距離 $=\frac{1}{2}\lambda=%s$ m \quad 1A' % (sf(v / f, 2), sf(v / f / 2, 2)),
    r'$\lambda=\dfrac{5100}{1700}=%s$ m \quad 1M\\Distance $=\frac{1}{2}\lambda=%s$ m \quad 1A' % (sf(v / f, 2), sf(v / f / 2, 2))))

# S14 中：密部移動時間
v, d = 0.90, 2.7
Q.append(s(2, 2, 3,
    r'一列縱波沿一條長彈簧傳播，波長為 0.30 m，頻率為 3.0 Hz。一個密部由彈簧上的 A 點移到 B 點，A、B 相距 2.7 m。求所需時間。',
    r'A longitudinal wave of wavelength 0.30 m and frequency 3.0 Hz travels along a long slinky spring. A compression moves from point A to point B on the spring, 2.7 m apart. Find the time taken.',
    r'$v=f\lambda=3.0\times0.30=%s$ m s$^{-1}$ \quad 1M\\$t=\dfrac{2.7}{%s}=%s$ s \quad 1A' % (sf(v, 2), sf(v, 2), sf(d / v, 2)),
    r'$v=f\lambda=3.0\times0.30=%s$ m s$^{-1}$ \quad 1M\\$t=\dfrac{2.7}{%s}=%s$ s \quad 1A' % (sf(v, 2), sf(v, 2), sf(d / v, 2))))

# S15 中：每秒產生的密部
L_, n = 6.0, 5
f = 2.5
lam = L_ / n
Q.append(s(2, 2, 3,
    r'一名學生每秒把一條長彈簧的一端前後推拉 2.5 次。在某一時刻，彈簧上一段 6.0 m 長的部分剛好有 5 個完整波長。求波速。',
    r'A student pushes and pulls one end of a long slinky spring back and forth 2.5 times per second. At a certain instant, a 6.0 m section of the spring contains exactly 5 complete wavelengths. Find the wave speed.',
    r'$\lambda=\dfrac{6.0}{5}=%s$ m \quad 1M\\$v=f\lambda=2.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(lam, 2), sf(lam, 2), sf(f * lam, 2)),
    r'$\lambda=\dfrac{6.0}{5}=%s$ m \quad 1M\\$v=f\lambda=2.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(lam, 2), sf(lam, 2), sf(f * lam, 2))))

# S16 中：讀位移，取向左為正
w = Wave(0, 'L', 1)
Q.append(s(2, 2, 3,
    r'一列縱波向右傳播。' + G(w)[0] + r'寫出平衡位置在 $x=15$ cm 及 $x=45$ cm 的粒子此刻的位移（大小及方向）。',
    r'A longitudinal wave travels to the right. ' + G(w)[1] + r' Write down the displacements (magnitude and direction) of the particles with equilibrium positions $x=15$ cm and $x=45$ cm at this instant.',
    r'$x=15$ cm：向左 5 mm \quad 1A\\$x=45$ cm：向右 5 mm \quad 1A',
    r'$x=15$ cm: 5 mm to the left \quad 1A\\$x=45$ cm: 5 mm to the right \quad 1A',
    **figs(dxg, w, ticks=[(i * 0.25, str(15 * i)) for i in range(1, 9)], xunit='cm', yt='5', yunit='mm', W=8.5)))
assert w.y(0.25) == 1 and abs(w.y(0.75) + 1) < 1e-9

# S17 難：多久後成為密部中心（向左傳播）
v, lam, d = 3.0, 1.2, 1.0
t1 = d / v
Q.append(s(3, 3, 4,
    r'一列縱波沿一條長彈簧向左傳播，波速為 3.0 m s$^{-1}$，波長為 1.2 m。在 $t=0$ 時，P 點是一個密部的中心。Q 點在 P 左方 1.0 m。求 Q 點最早成為疏部中心的時間。',
    r'A longitudinal wave travels to the left along a long slinky spring with speed 3.0 m s$^{-1}$ and wavelength 1.2 m. At $t=0$, point P is the centre of a compression. Point Q is 1.0 m to the left of P. Find the earliest time at which Q becomes a centre of rarefaction.',
    r'$t=0$ 時疏部中心在 P 左方 0.6 m 及 P 右方 0.6 m…… \quad 1M\\波向左傳播，最先到達 Q 的是 P 左方 0.6 m 的疏部中心，需移動 $1.0-0.6=0.4$ m \quad 1M\\$t=\dfrac{0.4}{3.0}=%s$ s \quad 1A' % sf(0.4 / v, 2),
    r'At $t=0$ rarefaction centres are 0.6 m left of P and 0.6 m right of P, … \quad 1M\\The wave moves left, so the first to reach Q is the one 0.6 m left of P, which must move $1.0-0.6=0.4$ m \quad 1M\\$t=\dfrac{0.4}{3.0}=%s$ s \quad 1A' % sf(0.4 / v, 2)))

# S18 難：粒子路程
f, A, t = 8.0, 0.50, 0.375
path = t * f * 4 * A
Q.append(s(3, 2, 3,
    r'一列頻率為 8.0 Hz 的縱波沿一條長彈簧傳播，線圈的振幅為 0.50 cm。求一個線圈在 0.375 s 內行經的總路程。',
    r'A longitudinal wave of frequency 8.0 Hz travels along a long slinky spring. The amplitude of the coils is 0.50 cm. Find the total distance travelled by a coil in 0.375 s.',
    r'0.375 s 內有 $0.375\times8.0=3$ 個周期 \quad 1M\\每個周期行經 4 個振幅，路程 $=3\times4\times0.50=%s$ cm \quad 1A' % sf(path, 2),
    r'There are $0.375\times8.0=3$ periods in 0.375 s \quad 1M\\A coil travels 4 amplitudes per period: distance $=3\times4\times0.50=%s$ cm \quad 1A' % sf(path, 2)))

# S19 難：粒子分布圖 + 時間（向右傳播）
w = Wave(0, 'R', 1)
sp, v = 5.0, 0.40
lab = {4: 'X', 7: 'Y'}
assert w.kind(4 / 8) == 'C'
tY = (3 * sp / 100) / v
Q.append(s(3, 3, 4,
    r'一列縱波沿一條彈簧向右傳播，波速為 0.40 m s$^{-1}$。下圖上排顯示一些線圈的平衡位置，相鄰兩個平衡位置相距 5.0 cm；下排顯示它們在 $t=0$ 時的位置。求平衡位置在 Y 的線圈最早成為密部中心的時間。',
    r'A longitudinal wave travels to the right along a slinky spring at 0.40 m s$^{-1}$. In the figure, the upper row shows the equilibrium positions of some coils, with adjacent positions 5.0 cm apart; the lower row shows their positions at $t=0$. Find the earliest time at which the coil with equilibrium position Y becomes a centre of compression.',
    r'$t=0$ 時 X 是密部中心 \quad 1A\\密部向右移動 3 個間距 $=15$ cm $=0.15$ m 便到達 Y \quad 1M\\$t=\dfrac{0.15}{0.40}=%s$ s \quad 1A' % sf(tY, 2),
    r'At $t=0$, X is a centre of compression \quad 1A\\The compression must move 3 spacings $=15$ cm $=0.15$ m to the right to reach Y \quad 1M\\$t=\dfrac{0.15}{0.40}=%s$ s \quad 1A' % sf(tY, 2),
    **figs(prow, w, labels=lab)))

# S20 難：兩條線圖
w0 = Wave(0, 'R', -1)
w1 = Wave(0.125, 'R', -1)  # 向左移 λ/8
dt = 0.010
lam = 0.80
v = lam / 8 / dt
Q.append(s(3, 3, 4,
    r'一列縱波向左傳播。下圖的實線顯示 $t=0$ 時的位移–距離關係線圖，虛線顯示 $t=0.010$ s 時的線圖（取向右的位移為正）。在這段時間內，波形移動的距離少於半個波長。求波速及波的頻率。',
    r'A longitudinal wave travels to the left. In the figure, the solid curve is the displacement–distance graph at $t=0$ and the dashed curve is that at $t=0.010$ s (displacement to the right is positive). The waveform moves less than half a wavelength in this time. Find the wave speed and the frequency of the wave.',
    r'波形向左移動 10 cm（例如密部中心由 40 cm 移到 30 cm）\quad 1M\\$v=\dfrac{0.10}{0.010}=%s$ m s$^{-1}$ \quad 1A\\$\lambda=0.80$ m，$f=\dfrac{%s}{0.80}=%s$ Hz \quad 1A' % (sf(v, 2), sf(v, 2), sf(v / lam, 3)),
    r'The waveform moves 10 cm to the left (e.g. a compression centre moves from 40 cm to 30 cm) \quad 1M\\$v=\dfrac{0.10}{0.010}=%s$ m s$^{-1}$ \quad 1A\\$\lambda=0.80$ m, $f=\dfrac{%s}{0.80}=%s$ Hz \quad 1A' % (sf(v, 2), sf(v, 2), sf(v / lam, 3)),
    **figs(dxg, w0, dashed=w1, ticks=[(i * 0.125, str(10 * i) if i % 2 == 0 else '') for i in range(1, 17)], xunit='cm', W=9.0)))
assert w0.kind(0.5) == 'C' and w1.kind(0.375) == 'C'



# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    n = {'MC': 0, 'SQ': 0, 'S': 0}
    for q in Q:
        n[q['kind']] += 1
        assert q['topic'] == T
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    return n


_N = _selfcheck()
if __name__ == '__main__':
    from collections import Counter
    print(_N, Counter(q['diff'] for q in Q), Counter(q['answer'] for q in Q if q['kind'] == 'MC'),
          sum(1 for q in Q if any(k.startswith('fig') for k in q) or any(any(k.startswith('fig') for k in p) for p in q.get('parts', []))))
