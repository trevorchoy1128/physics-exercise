# C4 新題（批次 C4-b6）：一段時間後的波形、橫波粒子運動
# 重點：畫一段時間後的波形、粒子行經路程計算
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math, random, re
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'later': {'zh': '一段時間後的波形', 'en': 'Waveforms after a time interval'},
    'tmotion': {'zh': '橫波粒子運動', 'en': 'Particle motion in transverse waves'},
}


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


def fm(x):
    """準確值（題目數據）的簡潔寫法：0.25、3、-1.5。"""
    x = float('%.10g' % x)
    if abs(x) < 1e-12:
        return '0'
    d = Decimal(repr(x)).normalize()
    s = format(d, 'f')
    return s


UV = r'm s$^{-1}$'
UVC = r'cm s$^{-1}$'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
DIR = {'zh': '傳播方向', 'en': 'direction of travel'}


def sinw(A, lam, ph=0.0, v=0.0, t=0.0, sign=1):
    """y = A sin(2π(x - sign·v·t)/λ + ph)；sign=+1 向右，-1 向左。"""
    return lambda x: A * math.sin(2 * math.pi * (x - sign * v * t) / lam + ph)


def tri(xc, w, h):
    """三角形脈衝：中心 xc、底闊 w、高 h。"""
    return lambda x: h * max(0.0, 1 - abs(x - xc) / (w / 2))


def poly(pts):
    """分段直線脈衝 pts=[(x,y),...]，範圍外為 0。"""
    def f(x):
        if x <= pts[0][0] or x >= pts[-1][0]:
            return 0.0
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if x1 <= x <= x2:
                return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
        return 0.0
    return f


def shift(f, d):
    """波形平移 d（正數向右）。"""
    return lambda x: f(x - d)


def _path(f, x0, x1, sx, sy, n=240, kinks=()):
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    xs = sorted(set(xs) | {k for k in kinks if x0 < k < x1})
    return ' -- '.join('(%.3f,%.3f)' % (x * sx, f(x) * sy) for x in xs)


def wavefig(L, curves, xmax, ymax, xg, yg, c=0.5, xlab=r'$x$ / m', ylab=r'$y$ / cm', xt=1, yt=1,
            pts=(), arrow=None, xmin=0.0, small=False, title=None, ticks=True, kinks=(), extra='', half=False):
    """位移–距離（或位移–時間）圖，正方形方格。
    curves: [(f, style), ...]（物理單位）；xg、yg：每格代表的數值；c：每格邊長 (cm)；
    xt、yt：每隔多少格寫刻度；pts: [(標籤, x, pos)]（點畫在第一條曲線上，pos 可為 None）；
    arrow: 'R'／'L' 在圖上方畫傳播方向。"""
    sx, sy = c / xg, c / yg
    nx0 = int(round(xmin / xg))
    nx = int(round(xmax / xg))
    ny = int(round(ymax / yg))
    X0, X1, Y1 = nx0 * c, nx * c, ny * c
    Ylo = 0.0 if half else -Y1
    fs = r'\footnotesize' if small else r'\small'
    b = PIC.replace(r'font=\small', 'font=' + fs)
    b += r'\draw[gray!45,line width=0.3pt] (%.3f,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (X0, Ylo, c, X1, Y1)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (%.3f,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (X0, X1 + 0.55, xlab)
    yax = max(X0, 0.0)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[above,inner sep=2pt] {%s};' % (yax, Ylo, yax, Y1 + 0.5, ylab)
    if ticks:
        for i in range(nx0, nx + 1, xt):
            b += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (i * c, Ylo, fm(i * xg))
        for j in range(0 if half else -ny, ny + 1, yt):
            b += r'\node[left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (yax, j * c, '$' + fm(j * yg) + '$' if j < 0 else fm(j * yg))
    for f, style in curves:
        b += r'\draw[%s] %s;' % (style, _path(f, nx0 * xg, xmax, sx, sy, kinks=kinks))
    f0 = curves[0][0] if curves else (lambda x: 0)
    for p in pts:
        lab, x = p[0], p[1]
        pos = p[2] if len(p) > 2 else None
        y = f0(x)
        b += r'\fill (%.3f,%.3f) circle (2pt);' % (x * sx, y * sy)
        if pos is None:
            hh = 1e-4 * xg
            m = (f0(x + hh) - f0(x - hh)) / (2 * hh) * sy / sx      # 圖上斜率
            nxv, nyv = -m, 1.0
            nn_ = math.hypot(nxv, nyv)
            nxv, nyv = nxv / nn_, nyv / nn_
            if y < -1e-9:
                nxv, nyv = -nxv, -nyv
            dd_ = 0.34
            if y * sy + dd_ * nyv < Ylo + 0.42 and not half:
                nxv, nyv = -nxv, -nyv
                dd_ = 0.3
            b += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (x * sx + dd_ * nxv, y * sy + dd_ * nyv, lab)
        else:
            b += r'\node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (pos, x * sx, y * sy, lab)
    if arrow:
        ay = Y1 + 0.35
        xa, xb = (X0 + 0.3, X0 + 2.1) if arrow == 'R' else (X0 + 2.1, X0 + 0.3)
        xm = (X0 + X1) / 2
        xa, xb = (xm - 0.9, xm + 0.9) if arrow == 'R' else (xm + 0.9, xm - 0.9)
        b += r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, ay, xb, ay)
        b += r'\node[right,inner sep=3pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (xm + 0.95, ay, DIR[L])
    if title:
        b += r'\node[above,font=\bfseries] at (%.3f,%.3f) {%s};' % ((X0 + X1) / 2, Y1 + 0.55, title)
    b += extra
    return b + END


def wave4(L, specs, xmax, ymax, xg, yg, c=0.3, xlab=r'$x$ / m', ylab=r'$y$ / cm', xt=2, yt=1, kinks=(), ref=None):
    """四幅小圖 A–D（2×2）。specs：每幅的函數 f。ref：每幅都以虛線畫的原本波形（可省略）。"""
    sx, sy = c / xg, c / yg
    nx, ny = int(round(xmax / xg)), int(round(ymax / yg))
    W, H = nx * c, ny * c
    b = PIC.replace(r'font=\small', r'font=\footnotesize')
    for k, f in enumerate(specs):
        ox = (k % 2) * (W + 2.6)
        oy = -(k // 2) * (2 * H + 1.6)
        b += r'\begin{scope}[shift={(%.3f,%.3f)}]' % (ox, oy)
        b += r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (-H, c, W, H)
        b += r'\draw[thick,-{Stealth[length=1.6mm]}] (0,0) -- (%.3f,0) node[right,inner sep=1pt] {%s};' % (W + 0.4, xlab)
        b += r'\draw[thick,-{Stealth[length=1.6mm]}] (0,%.3f) -- (0,%.3f) node[above,inner sep=1pt] {%s};' % (-H, H + 0.35, ylab)
        for i in range(xt, nx + 1, xt):
            b += r'\node[below,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (i * c, -H, fm(i * xg))
        b += r'\node[left,inner sep=1.5pt] at (0,0) {0};'
        for j in range(-ny, ny + 1, yt):
            if j:
                b += r'\node[left,inner sep=1.5pt] at (0,%.3f) {%s};' % (j * c, '$' + fm(j * yg) + '$' if j < 0 else fm(j * yg))
        if ref:
            b += r'\draw[thick,dashed,gray] %s;' % _path(ref, 0, xmax, sx, sy, kinks=kinks)
        b += r'\draw[very thick] %s;' % _path(f, 0, xmax, sx, sy, kinks=kinks)
        b += r'\node[font=\bfseries\small] at (%.3f,%.3f) {%s};' % (-0.75, H + 0.25, 'ABCD'[k])
        b += r'\end{scope}'
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目建構 ----------------
CHECK = []
Q = []
_rng = random.Random(4606)
_LET = list('ABCD' * 13)
_rng.shuffle(_LET)
_LET = _LET[:50]
_li = [0]


def _nextlet():
    l = _LET[_li[0]]
    _li[0] += 1
    return l


def _t(o, i):
    return o[i] if isinstance(o, tuple) else o


_NUMRE = re.compile(r'^\$?(?:x=)?(\d+(?:\.\d+)?)\$?(?: (mm|cm|m|s|Hz|m s\$\^\{-1\}\$))?$')


def _numeric(opts):
    return all(isinstance(o, str) and _NUMRE.match(o) for o in opts)


def _val(o):
    m_ = _NUMRE.match(o)
    return float(m_.group(1)) * {'cm': 0.01, 'mm': 0.001}.get(m_.group(2), 1.0)


def mc(topic, diff, zh, en, correct, wrong, ez, ee, fig=None, optfig=None, **kw):
    """wrong：[(選項, 成因中, 成因英), ...]；optfig(L, 依次序排好的四個選項規格) → 圖；
    此時選項文字為 A–D。字母由 _LET 序列決定。"""
    fixed = kw.pop('fixed', None)
    at = kw.pop('at', None)          # 指定答案字母（用以平衡答案分佈）
    if fixed:
        allo = list(fixed)
        pos = allo.index(correct)
        letter = 'ABCD'[pos]
        reasons = {}
        for w in wrong:
            reasons['ABCD'[allo.index(w[0])]] = w[1:]
    else:
        letter = _nextlet()
        if at:
            letter = at
        pos = 'ABCD'.index(letter)
        allo = [w[0] for w in wrong]
        allo.insert(pos, correct)
        reasons = {}
        k = 0
        for i, L in enumerate('ABCD'):
            if i == pos:
                continue
            reasons[L] = wrong[k][1:]
            k += 1
    if not optfig and _numeric(allo):
        # 數值選項由小至大排列，答案字母及成因跟着改
        items = [(o, reasons.get('ABCD'[i])) for i, o in enumerate(allo)]
        items.sort(key=lambda it: _val(it[0]))
        allo = [o for o, _ in items]
        reasons = {'ABCD'[i]: r for i, (_, r) in enumerate(items) if r is not None}
        pos = allo.index(correct)
        letter = 'ABCD'[pos]
    wz = '；'.join('%s：%s' % (L, reasons[L][0]) for L in 'ABCD' if L in reasons)
    we = '; '.join('%s: %s' % (L, reasons[L][1]) for L in 'ABCD' if L in reasons)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': ez + ('\\\\' + wz + '。' if wz else ''),
         'why_en': ee + ('\\\\' + we + '.' if we else '')}
    if optfig:
        d['opts'] = ['A', 'B', 'C', 'D']
        d['fig_zh'] = optfig('zh', allo)
        d['fig_en'] = optfig('en', allo)
        d['optfig'] = True
        CHECK.append((d['opts'], letter, letter))
        CHECK.append(([repr(x) for x in allo], repr(correct), letter))
    else:
        oz = [_t(o, 0) for o in allo]
        oe = [_t(o, 1) for o in allo]
        if oz == oe:
            d['opts'] = oz
        else:
            d['opts_zh'], d['opts_en'] = oz, oe
        CHECK.append((oz, _t(correct, 0), letter))
        CHECK.append((oe, _t(correct, 1), letter))
    if fig:
        d.update(fig)
    d.update(kw)
    Q.append(d)
    return d


def st(n):
    """判斷題選項 (中, 英)。"""
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(topic, diff, zh, en, parts, fig=None, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    if fig:
        d.update(fig)
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, az, ae, fig=None, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': az, 'ans_en': ae}
    if fig:
        d.update(fig)
    d.update(kw)
    Q.append(d)
    return d


def vel_dir(f, x, sign, h=1e-5):
    """橫波上 x 處粒子的運動方向：+1 向上，-1 向下，0 瞬時靜止。sign：波向右 +1。"""
    sl = (f(x + h) - f(x - h)) / (2 * h)
    v = -sign * sl
    return 0 if abs(v) < 1e-6 else (1 if v > 0 else -1)


def crests(f, x0, x1, n=4000):
    """f 在 [x0,x1] 的極大值位置（取正值）。"""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    out = []
    for i in range(1, n):
        if f(xs[i]) > 1e-9 and f(xs[i]) >= f(xs[i - 1]) and f(xs[i]) > f(xs[i + 1]):
            out.append(round(xs[i], 6))
    return out


def troughs(f, x0, x1):
    return crests(lambda x: -f(x), x0, x1)


DOWN = ('向下', 'downwards')
UP = ('向上', 'upwards')
REST = ('瞬時靜止', 'momentarily at rest')


# =====================================================================
# MC：一段時間後的波形（later）
# =====================================================================
LT = 'later'

# L1 易：波形移動距離 vs 粒子路程
f_, lam, A, t = 2.5, 0.80, 4, 0.60
v = f_ * lam
d = v * t
path = t * f_ * 4 * A / 100
mc(LT, 1,
   r'一列橫波沿一條長繩傳播，頻率為 2.5 Hz，波長為 0.80 m，振幅為 4 cm。在 0.60 s 內，波形沿繩移動了多少距離？',
   r'A transverse wave travels along a long rope. Its frequency is 2.5 Hz, its wavelength is 0.80 m and its amplitude is 4 cm. How far does the waveform move along the rope in 0.60 s?',
   sf(d, 2) + ' m',
   [(sf(path, 2) + ' m', r'這是繩上粒子在 0.60 s 內行經的路程（$1.5T\times4A$），不是波形移動的距離',
     r'this is the distance travelled by a particle of the rope in 0.60 s ($1.5T\times4A$), not the distance moved by the waveform'),
    (sf(lam * t, 2) + ' m', r'漏乘頻率，以 $d=\lambda t$ 計算', r'the frequency is left out, using $d=\lambda t$'),
    (sf(lam / f_ * t, 2) + ' m', r'誤用 $v=\dfrac{\lambda}{f}$', r'$v=\dfrac{\lambda}{f}$ is wrongly used')],
   r'$v=f\lambda=(2.5)(0.80)=%s$ %s；波形移動距離 $=vt=(%s)(0.60)=%s$ m。' % (sf(v, 2), UV, sf(v, 2), sf(d, 2)),
   r'$v=f\lambda=(2.5)(0.80)=%s$ %s; distance moved by the waveform $=vt=(%s)(0.60)=%s$ m.' % (sf(v, 2), UV, sf(v, 2), sf(d, 2)))

# L2 易：浮標路程
T, H, t = 4.0, 1.0, 10.0
A = H / 2
n = t / T
mc(LT, 1,
   r'海面上一個浮標隨海浪上下振動。浮標由平衡位置開始運動，它的最高點與最低點相距 1.0 m，海浪的周期為 4.0 s。在 10 s 內，浮標行經的總路程是多少？',
   r'A buoy on the sea oscillates up and down as sea waves pass. The buoy starts moving from its equilibrium position. The vertical distance between its highest and lowest points is 1.0 m and the period of the waves is 4.0 s. What is the total distance travelled by the buoy in 10 s?',
   sf(n * 4 * A, 2) + ' m',
   [(sf(n * 4 * H, 2) + ' m', r'把最高點與最低點的距離 1.0 m 當作振幅', r'the distance 1.0 m between the highest and lowest points is taken as the amplitude'),
    (sf(n * 2 * A, 2) + ' m', r'誤以為每個周期行經 $2A$', r'the distance per period is wrongly taken as $2A$'),
    ('0', r'這是浮標在 10 s 後的位移（$2.5T$ 後回到平衡位置），不是路程', r'this is the displacement of the buoy after 10 s (back at equilibrium after $2.5T$), not the distance travelled')],
   r'振幅 $A=\dfrac{1.0}{2}=0.50$ m；$\dfrac{t}{T}=\dfrac{10}{4.0}=2.5$；每個周期行經 $4A$，路程 $=2.5\times4\times0.50=%s$ m。' % sf(n * 4 * A, 2),
   r'Amplitude $A=\dfrac{1.0}{2}=0.50$ m; $\dfrac{t}{T}=\dfrac{10}{4.0}=2.5$; the buoy travels $4A$ in each period, so distance $=2.5\times4\times0.50=%s$ m.' % sf(n * 4 * A, 2))

# L3 易：向右傳播，T/4 後的波形（選項圖）
lam, A = 1.6, 3
f0 = sinw(A, lam, math.pi / 2)            # 波峰在 x = 0
mc(LT, 1,
   r'圖 (a) 顯示一列向右傳播的連續橫波在 $t=0$ 時的位移–距離關係線圖，周期為 $T$。下列哪一幅圖顯示 $t=\frac{1}{4}T$ 時的波形？',
   r'Figure (a) shows the displacement–distance graph of a continuous transverse wave travelling to the right at $t=0$. The period is $T$. Which graph shows the waveform at $t=\frac{1}{4}T$?',
   lam / 4,
   [(3 * lam / 4, r'波形向左移了 $\frac{1}{4}\lambda$，即當作波向左傳播', r'the waveform is moved $\frac{1}{4}\lambda$ to the left, as if the wave travelled to the left'),
    (lam / 2, r'波形移了 $\frac{1}{2}\lambda$（上下倒轉），是 $\frac{1}{2}T$ 後的波形', r'the waveform is moved $\frac{1}{2}\lambda$ (inverted), which is the waveform after $\frac{1}{2}T$'),
    (0.0, r'波形不變，是經過一個周期後的情況', r'the waveform is unchanged, which happens only after a whole period')],
   r'經過 $\frac{1}{4}T$，波形沿傳播方向（向右）移動 $\frac{1}{4}\lambda=0.4$ m，原本在 $x=0$ 的波峰移到 $x=0.4$ m。',
   r'In $\frac{1}{4}T$ the waveform moves $\frac{1}{4}\lambda=0.4$ m in the direction of travel (to the right); the crest at $x=0$ moves to $x=0.4$ m.',
   optfig=lambda L, o: wave4(L, [shift(f0, dd) for dd in o], 3.2, 4, 0.2, 2, xt=4))
Q[-1]['fig_zh'] = wavefig('zh', [(f0, 'very thick')], 3.2, 4, 0.2, 1, xt=4, yt=1, arrow='R', c=0.42).replace(END, r'\node[font=\bfseries] at (-0.9,2.2) {(a)};' + END) + r'\par\medskip ' + Q[-1]['fig_zh']
Q[-1]['fig_en'] = wavefig('en', [(f0, 'very thick')], 3.2, 4, 0.2, 1, xt=4, yt=1, arrow='R', c=0.42).replace(END, r'\node[font=\bfseries] at (-0.9,2.2) {(a)};' + END) + r'\par\medskip ' + Q[-1]['fig_en']

# L4 中：向左傳播 3T/4 等同哪一個平移
mc(LT, 2,
   r'一列連續橫波向左傳播，周期為 $T$，波長為 $\lambda$。經過 $\frac{3}{4}T$ 後的波形，與把原本波形作以下哪一個平移所得的波形相同？',
   r'A continuous transverse wave travels to the left. Its period is $T$ and its wavelength is $\lambda$. The waveform after $\frac{3}{4}T$ is the same as the waveform obtained by which of the following translations of the original waveform?',
   (r'向右移 $\frac{1}{4}\lambda$', r'moving it $\frac{1}{4}\lambda$ to the right'),
   [((r'向右移 $\frac{3}{4}\lambda$', r'moving it $\frac{3}{4}\lambda$ to the right'), r'方向錯了：波向左傳播，應向左移 $\frac{3}{4}\lambda$', r'wrong direction: the wave travels to the left, so the shift is $\frac{3}{4}\lambda$ to the left'),
    ((r'向左移 $\frac{1}{4}\lambda$', r'moving it $\frac{1}{4}\lambda$ to the left'), r'這是 $\frac{1}{4}T$ 後的波形', r'this is the waveform after $\frac{1}{4}T$'),
    ((r'向左移 $\frac{1}{2}\lambda$', r'moving it $\frac{1}{2}\lambda$ to the left'), r'這是 $\frac{1}{2}T$ 後的波形', r'this is the waveform after $\frac{1}{2}T$')],
   r'$\frac{3}{4}T$ 後波形向左移 $\frac{3}{4}\lambda$。連續波每移 $\lambda$ 波形便重複，向左移 $\frac{3}{4}\lambda$ 等同向左移 $\frac{3}{4}\lambda-\lambda=-\frac{1}{4}\lambda$，即向右移 $\frac{1}{4}\lambda$。',
   r'After $\frac{3}{4}T$ the waveform moves $\frac{3}{4}\lambda$ to the left. A continuous waveform repeats every $\lambda$, so moving $\frac{3}{4}\lambda$ to the left is the same as moving $\lambda-\frac{3}{4}\lambda=\frac{1}{4}\lambda$ to the right.')

# L5 易：不對稱脈衝向右移動（選項圖）
pk = [(1.2, 0), (1.4, 2), (2.0, 0)]
p0 = poly(pk)
v, t = 0.50, 2.0
dd = v * t


def _pul(o):
    k, mir, inv = o
    pts = pk
    if mir:
        c0 = (pk[0][0] + pk[-1][0]) / 2
        pts = sorted([(2 * c0 - x, y) for x, y in pk])
    pts = [(x + k, -y if inv else y) for x, y in pts]
    return poly(pts), [x for x, _ in pts]


def _pul4(L, opts):
    fs, ks = [], []
    for o in opts:
        fo, kx = _pul(o)
        fs.append(fo)
        ks += kx
    return wave4(L, fs, 3.2, 3, 0.2, 1, xt=4, yt=1, kinks=ks)


mc(LT, 1,
   r'一個脈衝以 0.50 %s 沿一條長繩向右移動。圖 (a) 顯示 $t=0$ 時繩子的形狀。下列哪一幅圖顯示 $t=2.0$ s 時繩子的形狀？' % UV,
   r'A pulse travels to the right along a long rope at 0.50 %s. Figure (a) shows the shape of the rope at $t=0$. Which graph shows the shape of the rope at $t=2.0$ s?' % UV,
   (dd, False, False),
   [((-dd, False, False), r'脈衝向左移，方向錯了', r'the pulse is moved to the left, the wrong direction'),
    ((dd, True, False), r'脈衝左右倒轉：脈衝移動時形狀不變，陡峭的一邊仍應在左面（後面）', r'the pulse is reversed left to right: the shape of the pulse does not change as it moves, so the steep side should still be on the left (the rear)'),
    ((dd, False, True), r'脈衝上下倒轉：在同一條繩上移動的脈衝不會倒轉', r'the pulse is turned upside down: a pulse travelling along the same rope is not inverted')],
   r'$d=vt=(0.50)(2.0)=1.0$ m。脈衝形狀不變，整個向右移 1.0 m：由 $x=1.2$–2.0 m 移到 $x=2.2$–3.0 m。',
   r'$d=vt=(0.50)(2.0)=1.0$ m. The shape is unchanged and the whole pulse moves 1.0 m to the right: from $x=1.2$–2.0 m to $x=2.2$–3.0 m.',
   optfig=_pul4)
for L in ('zh', 'en'):
    Q[-1]['fig_' + L] = (wavefig(L, [(p0, 'very thick')], 3.2, 3, 0.2, 1, xt=4, yt=1, arrow='R', c=0.42, kinks=[x for x, _ in pk])
                         .replace(END, r'\node[font=\bfseries] at (-0.9,1.6) {(a)};' + END) + r'\par\medskip ' + Q[-1]['fig_' + L])

# L6 中：T/4 後粒子 X 的位移及運動狀態
lam, A, v = 2.0, 5, 4.0
T = lam / v
f0 = sinw(A, lam, 0)
xX = 1.0
t = T / 4
yX = shift(f0, v * t)(xX)
assert abs(yX - 5) < 1e-9
mc(LT, 2,
   r'一列橫波以 4.0 %s 沿繩向右傳播。下圖顯示 $t=0$ 時繩子的波形，X 是繩上 $x=1.0$ m 處的粒子。在 $t=%s$ s 時，X 的位移及運動狀態是' % (UV, fm(t)),
   r'A transverse wave travels to the right along a rope at 4.0 %s. The figure shows the waveform of the rope at $t=0$. X is the particle at $x=1.0$ m. At $t=%s$ s, what are the displacement and the state of motion of X?' % (UV, fm(t)),
   (r'$+5$ cm，瞬時靜止', r'$+5$ cm, momentarily at rest'),
   [((r'$-5$ cm，瞬時靜止', r'$-5$ cm, momentarily at rest'), r'把波形向左移，方向錯了', r'the waveform is moved to the left, the wrong direction'),
    ((r'0，向上運動', r'0, moving upwards'), r'只描述了 X 在 $t=0$ 時的情況', r'this only describes X at $t=0$'),
    ((r'0，向下運動', r'0, moving downwards'), r'這是 $\frac{1}{2}T$ 後的情況（X 回到平衡位置並向下運動）', r'this is the situation after $\frac{1}{2}T$ (X back at equilibrium, moving downwards)')],
   r'$T=\dfrac{\lambda}{v}=\dfrac{2.0}{4.0}=0.5$ s，$t=%s$ s $=\frac{1}{4}T$。波形向右移 $\frac{1}{4}\lambda=0.5$ m，原本在 $x=0.5$ m 的波峰移到 X，所以 X 位於波峰，位移 $+5$ cm，瞬時靜止。' % fm(t),
   r'$T=\dfrac{\lambda}{v}=\dfrac{2.0}{4.0}=0.5$ s, so $t=%s$ s $=\frac{1}{4}T$. The waveform moves $\frac{1}{4}\lambda=0.5$ m to the right, so the crest at $x=0.5$ m reaches X. X is at a crest: displacement $+5$ cm and momentarily at rest.' % fm(t),
   fig=figs(wavefig, [(f0, 'very thick')], 4.0, 6, 0.25, 1, xt=2, yt=1, pts=[('X', xX)], arrow='R', c=0.38))

# L7 中：兩個時刻的波形求周期（向左）
lam, A, dt = 1.6, 2, 0.15
f0 = sinw(A, lam, 0)
f1 = shift(f0, -lam / 4)
Tc = dt / 0.25
mc(LT, 2,
   r'一列橫波向左傳播。下圖的實線顯示 $t=0$ 時的波形，虛線顯示 $t=0.15$ s 時的波形。已知 0.15 s 短於一個周期。該波的周期是多少？',
   r'A transverse wave travels to the left. In the figure, the solid line shows the waveform at $t=0$ and the dashed line shows the waveform at $t=0.15$ s. It is known that 0.15 s is shorter than one period. What is the period of the wave?',
   sf(Tc, 2) + ' s',
   [(sf(dt / 0.75, 2) + ' s', r'以為波向右傳播，即移動了 $\frac{3}{4}\lambda$', r'the wave is taken to travel to the right, i.e. moving $\frac{3}{4}\lambda$'),
    (sf(dt, 2) + ' s', r'把兩個時刻的時間差當作周期', r'the time interval is taken as the period'),
    (sf(dt / 0.5, 2) + ' s', r'誤以為波形移了半個波長', r'the waveform is wrongly taken to have moved half a wavelength')],
   r'向左傳播時，實線的波峰（$x=0.4$ m）移到虛線的波峰（$x=0$），移動 $0.4$ m $=\frac{1}{4}\lambda$。所以 $0.15$ s $=\frac{1}{4}T$，$T=%s$ s。' % sf(Tc, 2),
   r'For a wave travelling to the left, the crest of the solid line ($x=0.4$ m) moves to the crest of the dashed line ($x=0$), i.e. $0.4$ m $=\frac{1}{4}\lambda$. Hence $0.15$ s $=\frac{1}{4}T$ and $T=%s$ s.' % sf(Tc, 2),
   fig=figs(wavefig, [(f0, 'very thick'), (f1, 'thick,dashed')], 3.2, 3, 0.2, 1, xt=4, yt=1, arrow='L', c=0.4))

# L8 中：波源開始振動，某粒子的路程
fq, v, A, x1, t = 2.5, 1.5, 3, 1.2, 2.0
T = 1 / fq
ts = x1 / v
nn = (t - ts) / T
assert abs(nn - 3) < 1e-9
mc(LT, 2,
   r'在 $t=0$ 時，一名學生開始以 2.5 Hz 上下抖動一條長繩的一端，產生的橫波以 1.5 %s 沿繩傳播，振幅為 3 cm。在 $t=0$ 至 $t=2.0$ s 期間，繩上距離該端 1.2 m 的粒子行經的總路程是多少？' % UV,
   r'At $t=0$, a student starts to move one end of a long rope up and down at 2.5 Hz. The transverse wave produced travels along the rope at 1.5 %s with an amplitude of 3 cm. From $t=0$ to $t=2.0$ s, what is the total distance travelled by the particle of the rope 1.2 m from that end?' % UV,
   '%s cm' % fm(nn * 4 * A),
   [('%s cm' % fm(t / T * 4 * A), r'忽略了波需要 0.8 s 才傳到該粒子，以 2.0 s 全程計算', r'the 0.8 s needed for the wave to reach the particle is ignored'),
    ('%s cm' % fm(nn * 2 * A), r'誤以為每個周期行經 $2A$', r'the distance per period is wrongly taken as $2A$'),
    ('%s m' % sf(v * (t - ts), 2), r'這是波在 1.2 s 內移動的距離，不是粒子的路程', r'this is the distance moved by the wave in 1.2 s, not the distance travelled by the particle')],
   r'波傳到該粒子需時 $\dfrac{1.2}{1.5}=0.8$ s，所以粒子振動了 $2.0-0.8=1.2$ s。$T=\dfrac{1}{2.5}=0.4$ s，即振動了 3 個周期，路程 $=3\times4\times3=%s$ cm。' % fm(nn * 4 * A),
   r'The wave takes $\dfrac{1.2}{1.5}=0.8$ s to reach the particle, so the particle vibrates for $2.0-0.8=1.2$ s. $T=\dfrac{1}{2.5}=0.4$ s, i.e. 3 periods, so distance $=3\times4\times3=%s$ cm.' % fm(nn * 4 * A))

# L9 易：一個周期內（判斷題）
mc(LT, 1,
   r'一列連續橫波沿一條繩傳播，波長為 $\lambda$，振幅為 $A$。在一個周期內，以下哪些陳述是正確的？\\(1) 波形沿傳播方向移動 $\lambda$。\\(2) 繩上每個粒子行經的路程為 $4A$。\\(3) 繩上每個粒子沿傳播方向移動 $\lambda$。',
   r'A continuous transverse wave travels along a rope. Its wavelength is $\lambda$ and its amplitude is $A$. Which of the following statements about one period is/are correct?\\(1) The waveform moves $\lambda$ in the direction of travel.\\(2) Each particle of the rope travels a distance of $4A$.\\(3) Each particle of the rope moves $\lambda$ in the direction of travel.',
   st('12'),
   [(st('1'), r'漏了 (2)：粒子由平衡位置到波峰、回到平衡位置、到波谷再回到平衡位置，共 $4A$', r'(2) is also correct: a particle goes from equilibrium to crest, back, to trough and back again, a total of $4A$'),
    (st('13'), r'(3) 錯：粒子只在平衡位置附近上下振動，不會隨波前進', r'(3) is wrong: particles only vibrate up and down about their equilibrium positions and do not travel with the wave'),
    (st('123'), r'(3) 錯：波傳遞的是能量，不是介質', r'(3) is wrong: a wave transfers energy, not the medium')],
   r'一個周期內波形移動一個波長（$v=\dfrac{\lambda}{T}$），粒子完成一次全振動，路程為 $4A$，但沒有隨波移動。',
   r'In one period the waveform moves one wavelength ($v=\dfrac{\lambda}{T}$). Each particle completes one oscillation and travels $4A$, but it is not carried along with the wave.')

# L10 中：P 首次到達波峰的時間（向右）
lam, A, v = 0.8, 4, 0.5
f0 = sinw(A, lam, 0)        # 波峰在 x = 0.2, 1.0
xP = 0.7
tc = (xP - 0.2) / v
mc(LT, 2,
   r'一列橫波以 0.50 %s 沿繩向右傳播。下圖顯示 $t=0$ 時的波形，P 是繩上 $x=0.7$ m 處的粒子。P 最早在甚麼時候到達波峰？' % UV,
   r'A transverse wave travels to the right along a rope at 0.50 %s. The figure shows the waveform at $t=0$. P is the particle at $x=0.7$ m. When does P first reach a crest?' % UV,
   sf(tc, 2) + ' s',
   [(sf((1.0 - xP) / v, 2) + ' s', r'用了 P 右面的波峰（$x=1.0$ m），即當作波向左傳播', r'the crest on the right of P ($x=1.0$ m) is used, as if the wave travelled to the left'),
    (sf(lam / v, 2) + ' s', r'以為要經過一個周期', r'one whole period is wrongly assumed'),
    (sf(lam / v / 4, 2) + ' s', r'以為一定經過 $\frac{1}{4}T$', r'a quarter period is wrongly assumed')],
   r'波形向右移，P 左面最近的波峰（$x=0.2$ m）會先到達 P，要移 $0.7-0.2=0.5$ m。$t=\dfrac{0.5}{0.50}=%s$ s。' % sf(tc, 2),
   r'The waveform moves to the right, so the nearest crest on the left of P ($x=0.2$ m) reaches P first after moving $0.7-0.2=0.5$ m. $t=\dfrac{0.5}{0.50}=%s$ s.' % sf(tc, 2),
   fig=figs(wavefig, [(f0, 'very thick')], 1.6, 5, 0.1, 1, xt=2, yt=1, pts=[('P', xP)], arrow='R', c=0.42))

# L11 中：脈衝經過 R：R 運動多久
w, h, v = 0.6, 2, 0.3
pf = tri(0.7, w, h)        # 0.4–1.0 m
xR = 2.5
tm = w / v
mc(LT, 2,
   r'一個三角形脈衝以 0.30 %s 沿繩向右移動。下圖顯示 $t=0$ 時繩子的形狀，R 是繩上 $x=2.5$ m 處的粒子。由 R 開始運動至 R 回復靜止，共歷時多久？' % UV,
   r'A triangular pulse travels to the right along a rope at 0.30 %s. The figure shows the shape of the rope at $t=0$. R is the particle at $x=2.5$ m. How long does R stay in motion, from the moment it starts moving until it comes to rest again?' % UV,
   sf(tm, 2) + ' s',
   [(sf((xR - 1.0) / v, 2) + ' s', r'這是脈衝前端到達 R 的時刻', r'this is the time when the front of the pulse reaches R'),
    (sf((xR - 0.4) / v, 2) + ' s', r'這是脈衝後端離開 R 的時刻', r'this is the time when the rear of the pulse leaves R'),
    (sf((xR - 0.7) / v, 2) + ' s', r'這是脈衝最高點到達 R 的時刻', r'this is the time when the peak of the pulse reaches R')],
   r'脈衝闊 $1.0-0.4=0.6$ m。R 由脈衝前端到達時開始運動，至後端離開時停止，歷時 $\dfrac{0.6}{0.30}=%s$ s。' % sf(tm, 2),
   r'The pulse is $1.0-0.4=0.6$ m wide. R starts moving when the front arrives and stops when the rear leaves, i.e. for $\dfrac{0.6}{0.30}=%s$ s.' % sf(tm, 2),
   fig=figs(wavefig, [(pf, 'very thick')], 3.0, 3, 0.1, 1, xt=5, yt=1, pts=[('R', xR, 'above')], arrow='R', c=0.3, kinks=[0.4, 0.7, 1.0]))

# L12 易：弦線振動器 0.10 s 的路程
fq, A, t = 50, 2, 0.10
nn = fq * t
mc(LT, 1,
   r'一個振動器以 50 Hz 振動，在一條長弦線上產生振幅為 2 mm 的橫波。在 0.10 s 內，弦線上一個粒子行經的路程是多少？',
   r'A vibrator vibrating at 50 Hz produces a transverse wave of amplitude 2 mm on a long string. What distance does a particle of the string travel in 0.10 s?',
   '%s mm' % fm(nn * 4 * A),
   [('%s mm' % fm(nn * 2 * A), r'誤以為每個周期行經 $2A$', r'the distance per period is wrongly taken as $2A$'),
    ('%s mm' % fm(nn * A), r'誤以為每個周期行經 $A$', r'the distance per period is wrongly taken as $A$'),
    ('%s mm' % fm(4 * A), r'只計了一個周期', r'only one period is counted')],
   r'0.10 s 內振動次數 $=ft=(50)(0.10)=5$；路程 $=5\times4A=5\times4\times2=%s$ mm。' % fm(nn * 4 * A),
   r'Number of oscillations in 0.10 s $=ft=(50)(0.10)=5$; distance $=5\times4A=5\times4\times2=%s$ mm.' % fm(nn * 4 * A))

# L14 難：連續波的波前（選項圖）
lam, v, A = 0.8, 0.4, 2
T = lam / v
xf0, t = 1.2, 2.5
t0 = xf0 / v


def _src(tt, inv=False, xs=0.0, full=False):
    """由 x=0 的波源於時間 0 開始向上振動；tt 時刻的繩子形狀。"""
    sgn = -1 if inv else 1
    def f(x):
        xx = x - xs
        if not full and (xx > v * tt or xx < 0):
            return 0.0
        return sgn * A * math.sin(2 * math.pi * (tt - xx / v) / T)
    return f


cor = ('c', t0 + t)
mc(LT, 3,
   r'在 $x=0$ 處的波源使一條長繩產生一列向右傳播的連續橫波，波速為 0.40 %s。圖 (a) 顯示某時刻繩子的形狀，此時波的前端剛到達 $x=1.2$ m。下列哪一幅圖顯示 2.5 s 後繩子的形狀？' % UV,
   r'A source at $x=0$ produces a continuous transverse wave on a long rope, travelling to the right at 0.40 %s. Figure (a) shows the shape of the rope at a certain instant, when the front of the wave has just reached $x=1.2$ m. Which graph shows the shape of the rope 2.5 s later?' % UV,
   cor,
   [(('shift', t0), r'把原有波形當作脈衝整段右移 1.0 m，令 $x=0$ 至 1.0 m 一段變直：波源仍在振動，這段繩子應繼續有波', r'the original waveform is moved 1.0 m to the right like a pulse, leaving the rope straight from $x=0$ to 1.0 m: the source is still vibrating, so the wave should continue along this part'),
    (('inv', t0 + t), r'波形上下倒轉：前端附近的粒子剛開始振動，應與圖 (a) 前端附近的形狀相同（前端左面的位移為正）', r'the waveform is inverted: the particles near the front have just started to vibrate, so the shape near the front should be the same as in figure (a) (positive displacement just behind the front)'),
    (('full', t0 + t), r'整條繩都在振動：$x=2.2$ m 以外的粒子仍未受波影響，應保持靜止', r'the whole rope vibrates: beyond $x=2.2$ m the wave has not arrived yet, so the rope should be undisturbed')],
   r'$T=\dfrac{\lambda}{v}=2.0$ s，2.5 s $=1.25T$。前端移動 $vt=(0.40)(2.5)=1.0$ m，到達 $x=2.2$ m；原有波形整體右移 1.0 m，前端附近的形狀不變。',
   r'$T=\dfrac{\lambda}{v}=2.0$ s, so 2.5 s $=1.25T$. The front moves $vt=(0.40)(2.5)=1.0$ m to $x=2.2$ m; the whole waveform moves 1.0 m to the right and the shape near the front is unchanged.',
   optfig=lambda L, o: wave4(L, [_src(tt, inv=(k == 'inv'), full=(k == 'full'), xs=(v * t if k == 'shift' else 0.0)) for k, tt in o], 3.2, 3, 0.2, 1, xt=4, yt=1,
                             kinks=[0.0, v * t, v * (t0 + t)]))
for L in ('zh', 'en'):
    Q[-1]['fig_' + L] = (wavefig(L, [(_src(t0), 'very thick')], 3.2, 3, 0.2, 1, xt=4, yt=1, arrow='R', c=0.42, kinks=[xf0])
                         .replace(END, r'\node[font=\bfseries] at (-0.9,1.6) {(a)};' + END) + r'\par\medskip ' + Q[-1]['fig_' + L])

# L15 中：判斷題：波峰上的粒子經過 0.1 s
mc(LT, 2,
   r'一列頻率為 5 Hz、振幅為 3 cm、波長為 40 cm 的橫波沿一條繩傳播。在 $t=0$ 時，粒子 K 位於波峰。以下哪些有關 K 由 $t=0$ 至 $t=0.1$ s 的陳述是正確的？\\(1) 在 $t=0.1$ s 時，K 的位移是 $-3$ cm。\\(2) K 行經的路程是 6 cm。\\(3) K 沿波的傳播方向移動了 20 cm。',
   r'A transverse wave of frequency 5 Hz, amplitude 3 cm and wavelength 40 cm travels along a rope. At $t=0$, particle K is at a crest. Which of the following statements about K from $t=0$ to $t=0.1$ s is/are correct?\\(1) At $t=0.1$ s, the displacement of K is $-3$ cm.\\(2) The distance travelled by K is 6 cm.\\(3) K has moved 20 cm in the direction of travel of the wave.',
   st('12'),
   [(st('1'), r'漏了 (2)：半個周期內 K 由波峰到波谷，路程 $2A=6$ cm', r'(2) is also correct: in half a period K goes from crest to trough, a distance of $2A=6$ cm'),
    (st('13'), r'(3) 錯：20 cm 是波形在 0.1 s 內移動的距離，K 只會上下振動', r'(3) is wrong: 20 cm is the distance moved by the waveform in 0.1 s; K only moves up and down'),
    (st('123'), r'(3) 錯：粒子不會隨波前進', r'(3) is wrong: particles are not carried along by the wave')],
   r'$T=\dfrac{1}{5}=0.2$ s，0.1 s $=\frac{1}{2}T$。K 由波峰到達波谷：位移 $-3$ cm，路程 $2\times3=6$ cm。',
   r'$T=\dfrac{1}{5}=0.2$ s, so 0.1 s $=\frac{1}{2}T$. K moves from a crest to a trough: displacement $-3$ cm, distance $2\times3=6$ cm.')

# L16 中：向左傳播，T/4 後哪一粒子在波峰
lam, A = 1.2, 3
f0 = sinw(A, lam, 0)          # 0 處向上
ptsL = [('P', 0.3), ('Q', 0.6), ('R', 0.9), ('S', 1.2)]
# 向左：T/4 後 x 處的位移 = f0(x + λ/4)
aft = {k: f0(x + lam / 4) for k, x in ptsL}
assert abs(aft['S'] - 3) < 1e-9
mc(LT, 2,
   r'一列連續橫波向左傳播，周期為 $T$。下圖顯示 $t=0$ 時的波形，P、Q、R 和 S 是介質中的粒子。在 $t=\frac{1}{4}T$ 時，哪一粒子位於波峰？',
   r'A continuous transverse wave travels to the left. Its period is $T$. The figure shows the waveform at $t=0$. P, Q, R and S are particles in the medium. Which particle is at a crest at $t=\frac{1}{4}T$?',
   'S',
   [('P', r'P 現在位於波峰，$\frac{1}{4}T$ 後會到達平衡位置', r'P is at a crest now and will be at its equilibrium position after $\frac{1}{4}T$'),
    ('Q', r'Q 現正向下運動，$\frac{1}{4}T$ 後到達波谷', r'Q is now moving downwards and will be at a trough after $\frac{1}{4}T$'),
    ('R', r'R 現在位於波谷，$\frac{1}{4}T$ 後到達平衡位置', r'R is at a trough now and will be at its equilibrium position after $\frac{1}{4}T$')],
   r'波向左移 $\frac{1}{4}\lambda=0.3$ m，原本在 $x=1.5$ m 的波峰移到 $x=1.2$ m，即 S 的位置。（或：S 現時在平衡位置並向上運動，$\frac{1}{4}T$ 後到達波峰。）',
   r'The waveform moves $\frac{1}{4}\lambda=0.3$ m to the left, so the crest at $x=1.5$ m moves to $x=1.2$ m, the position of S. (Or: S is now at equilibrium moving upwards, so it reaches a crest after $\frac{1}{4}T$.)',
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 4, 0.1, 1, xt=3, yt=1, pts=ptsL, arrow='L', c=0.36), fixed=['P', 'Q', 'R', 'S'])

# L17 易：波形移動 1.5 m 需時
fq, lam, dd = 4, 0.5, 1.5
v = fq * lam
mc(LT, 1,
   r'一列橫波的頻率為 4 Hz，波長為 0.5 m。波形沿傳播方向移動 1.5 m 需時多少？',
   r'A transverse wave has a frequency of 4 Hz and a wavelength of 0.5 m. How long does it take for the waveform to move 1.5 m in the direction of travel?',
   sf(dd / v, 2) + ' s',
   [(sf(v / dd, 2) + ' s', r'把 $\dfrac{v}{d}$ 當作時間', r'$\dfrac{v}{d}$ is taken as the time'),
    (sf(dd * v, 2) + ' s', r'把 $vd$ 當作時間', r'$vd$ is taken as the time'),
    (sf(dd / (fq / lam), 2) + ' s', r'誤用 $v=\dfrac{f}{\lambda}$', r'$v=\dfrac{f}{\lambda}$ is wrongly used')],
   r'$v=f\lambda=(4)(0.5)=2$ %s；$t=\dfrac{d}{v}=\dfrac{1.5}{2}=%s$ s。' % (UV, sf(dd / v, 2)),
   r'$v=f\lambda=(4)(0.5)=2$ %s; $t=\dfrac{d}{v}=\dfrac{1.5}{2}=%s$ s.' % (UV, sf(dd / v, 2)))

# L18 中：波形移動 1.5 m 期間粒子路程
A, lam, dd = 2, 0.60, 1.5
nn = dd / lam
mc(LT, 2,
   r'一列振幅為 2 cm、波長為 60 cm 的連續橫波沿繩傳播。當波形移動了 1.5 m 時，繩上一個粒子行經的路程是多少？',
   r'A continuous transverse wave of amplitude 2 cm and wavelength 60 cm travels along a rope. When the waveform has moved 1.5 m, what distance has a particle of the rope travelled?',
   '%s cm' % fm(nn * 4 * A),
   [('150 cm', r'把波形移動的距離當作粒子的路程', r'the distance moved by the waveform is taken as the distance travelled by the particle'),
    ('%s cm' % fm(nn * 2 * A), r'誤以為每個周期行經 $2A$', r'the distance per period is wrongly taken as $2A$'),
    ('%s cm' % fm(nn * A), r'誤以為每個周期行經 $A$', r'the distance per period is wrongly taken as $A$')],
   r'波形每移動一個波長需時一個周期。$\dfrac{1.5}{0.60}=2.5$，即經過 $2.5T$；路程 $=2.5\times4\times2=%s$ cm。' % fm(nn * 4 * A),
   r'The waveform moves one wavelength in each period. $\dfrac{1.5}{0.60}=2.5$, i.e. $2.5T$ has passed; distance $=2.5\times4\times2=%s$ cm.' % fm(nn * 4 * A))

# L19 難：由路程求波速
pth, tt, A, lam = 48, 3.0, 4, 0.5
nn = pth / (4 * A)
T = tt / nn
v = lam / T
mc(LT, 3,
   r'一列振幅為 4 cm、波長為 0.50 m 的連續橫波沿繩傳播。繩上一個粒子在 3.0 s 內行經的路程為 48 cm。波速是多少？',
   r'A continuous transverse wave of amplitude 4 cm and wavelength 0.50 m travels along a rope. A particle of the rope travels 48 cm in 3.0 s. What is the wave speed?',
   sf(v, 2) + ' ' + UV,
   [(sf(lam / (tt / (pth / (2 * A))), 2) + ' ' + UV, r'以每周期 $2A$ 計算，得 6 個周期', r'using $2A$ per period, giving 6 periods'),
    (sf(lam / (tt / (pth / A)), 2) + ' ' + UV, r'以每周期 $A$ 計算，得 12 個周期', r'using $A$ per period, giving 12 periods'),
    (sf(pth / 100 / tt, 2) + ' ' + UV, r'把粒子的平均速率當作波速', r'the average speed of the particle is taken as the wave speed')],
   r'每個周期行經 $4A=16$ cm，$\dfrac{48}{16}=3$ 個周期，$T=\dfrac{3.0}{3}=1.0$ s；$v=\dfrac{\lambda}{T}=\dfrac{0.50}{1.0}=%s$ %s。' % (sf(v, 2), UV),
   r'Each period the particle travels $4A=16$ cm, so $\dfrac{48}{16}=3$ periods and $T=\dfrac{3.0}{3}=1.0$ s; $v=\dfrac{\lambda}{T}=\dfrac{0.50}{1.0}=%s$ %s.' % (sf(v, 2), UV))

# L20 中：兩個時刻的波形求頻率（向右，移 3λ/4）
lam, A, dt = 2.0, 4, 0.30
f0 = sinw(A, lam, 0)
f1 = shift(f0, 0.75 * lam)
fc = 0.75 / dt
mc(LT, 2,
   r'一列橫波向右傳播。下圖的實線顯示 $t=0$ 時的波形，虛線顯示 $t=0.30$ s 時的波形。已知 0.30 s 短於一個周期。該波的頻率是多少？',
   r'A transverse wave travels to the right. In the figure, the solid line shows the waveform at $t=0$ and the dashed line shows the waveform at $t=0.30$ s. It is known that 0.30 s is shorter than one period. What is the frequency of the wave?',
   sf(fc, 2) + ' Hz',
   [(sf(0.25 / dt, 2) + ' Hz', r'以為波形移了 $\frac{1}{4}\lambda$，即當作波向左傳播', r'the waveform is taken to have moved $\frac{1}{4}\lambda$, as if the wave travelled to the left'),
    (sf(1 / dt, 2) + ' Hz', r'把 0.30 s 當作周期', r'0.30 s is taken as the period'),
    (sf(dt / 0.75, 2) + ' Hz', r'把周期的數值當作頻率', r'the value of the period is given as the frequency')],
   r'向右傳播：實線在 $x=0.5$ m 的波峰移到虛線在 $x=2.0$ m 的波峰，移動 $1.5$ m $=\frac{3}{4}\lambda$。$0.30$ s $=\frac{3}{4}T$，$T=0.40$ s，$f=\dfrac{1}{T}=%s$ Hz。' % sf(fc, 2),
   r'Travelling to the right: the crest of the solid line at $x=0.5$ m moves to the crest of the dashed line at $x=2.0$ m, a distance of $1.5$ m $=\frac{3}{4}\lambda$. $0.30$ s $=\frac{3}{4}T$, $T=0.40$ s and $f=\dfrac{1}{T}=%s$ Hz.' % sf(fc, 2),
   fig=figs(wavefig, [(f0, 'very thick'), (f1, 'thick,dashed')], 4.0, 5, 0.25, 1, xt=2, yt=1, arrow='R', c=0.36))

# L21 難：方向未知，可能的波速（判斷題）
lam, A, dt = 1.2, 3, 0.20
f0 = sinw(A, lam, 0)
f1 = shift(f0, 0.3)
vR, vL = 0.3 / dt, 0.9 / dt
mc(LT, 3,
   r'下圖的實線顯示一列連續橫波在 $t=0$ 時的波形，虛線顯示 $t=0.20$ s 時的波形。已知 0.20 s 短於一個周期，但不知道波的傳播方向。以下哪些可能是該波的波速？\\(1) %s %s\\(2) %s %s\\(3) %s %s' % (sf(vR, 2), UV, sf(vL, 2), UV, sf(1.2 / dt, 2), UV),
   r'In the figure, the solid line shows the waveform of a continuous transverse wave at $t=0$ and the dashed line shows the waveform at $t=0.20$ s. It is known that 0.20 s is shorter than one period, but the direction of travel of the wave is not known. Which of the following could be the speed of the wave?\\(1) %s %s\\(2) %s %s\\(3) %s %s' % (sf(vR, 2), UV, sf(vL, 2), UV, sf(1.2 / dt, 2), UV),
   st('12'),
   [(st('1'), r'只考慮了向右傳播', r'only travel to the right is considered'),
    (st('2'), r'只考慮了向左傳播', r'only travel to the left is considered'),
    (st('123'), r'(3) 錯：波形移動一個波長需時一個周期，但 0.20 s 短於一個周期', r'(3) is wrong: the waveform moves one whole wavelength in one period, but 0.20 s is shorter than one period')],
   r'向右傳播：波形移 0.3 m，$v=\dfrac{0.3}{0.20}=%s$ %s；向左傳播：波形移 $1.2-0.3=0.9$ m，$v=\dfrac{0.9}{0.20}=%s$ %s。' % (sf(vR, 2), UV, sf(vL, 2), UV),
   r'To the right: the waveform moves 0.3 m, $v=\dfrac{0.3}{0.20}=%s$ %s; to the left: it moves $1.2-0.3=0.9$ m, $v=\dfrac{0.9}{0.20}=%s$ %s.' % (sf(vR, 2), UV, sf(vL, 2), UV),
   fig=figs(wavefig, [(f0, 'very thick'), (f1, 'thick,dashed')], 2.4, 4, 0.1, 1, xt=3, yt=1, c=0.36))

# L22 易：水波上的軟木塞
mc(LT, 1,
   r'水波槽中的直線水波的波長為 3.0 cm，頻率為 10 Hz。水面上一個小軟木塞在 $t=0$ 時位於波峰。在 $t=0.05$ s 時，軟木塞在哪裏？',
   r'Straight water waves in a ripple tank have a wavelength of 3.0 cm and a frequency of 10 Hz. A small cork on the water surface is at a crest at $t=0$. Where is the cork at $t=0.05$ s?',
   (r'在原本位置的正下方，位於波谷', r'directly below its original position, at a trough'),
   [((r'沿傳播方向移動了 1.5 cm，仍位於波峰', r'1.5 cm further along the direction of travel, still at a crest'), r'以為軟木塞隨波峰前進', r'the cork is wrongly thought to move along with the crest'),
    ((r'沿傳播方向移動了 1.5 cm，位於波谷', r'1.5 cm further along the direction of travel, at a trough'), r'波只傳遞能量，軟木塞不會隨波前進', r'a wave transfers energy only; the cork is not carried forward'),
    ((r'在原本位置，位於平衡位置', r'at its original position, at the equilibrium level'), r'這是 $\frac{1}{4}T$ 後的情況', r'this is the situation after $\frac{1}{4}T$')],
   r'$T=\dfrac{1}{10}=0.1$ s，0.05 s $=\frac{1}{2}T$。軟木塞只在原處上下振動，半個周期後由波峰到達波谷。',
   r'$T=\dfrac{1}{10}=0.1$ s, so 0.05 s $=\frac{1}{2}T$. The cork only moves up and down about the same position; after half a period it goes from a crest to a trough.', at='A')

# L23 中：向左，0.15 s 後的波形（選項圖）
lam, A, v, t = 0.40, 2, 2.0, 0.15
f0 = sinw(A, lam, 0)
dd = -v * t       # -0.30 m
mc(LT, 2,
   r'一列連續橫波以 2.0 %s 向左傳播。圖 (a) 顯示 $t=0$ 時的波形。下列哪一幅圖顯示 $t=0.15$ s 時的波形？' % UV,
   r'A continuous transverse wave travels to the left at 2.0 %s. Figure (a) shows the waveform at $t=0$. Which graph shows the waveform at $t=0.15$ s?' % UV,
   dd,
   [(-dd, r'把波形向右移 0.30 m，方向錯了', r'the waveform is moved 0.30 m to the right, the wrong direction'),
    (-0.2, r'波形移了 $\frac{1}{2}\lambda$（上下倒轉），即以為 0.15 s 是半個周期', r'the waveform is moved $\frac{1}{2}\lambda$ (inverted), as if 0.15 s were half a period'),
    (0.0, r'波形不變，以為 0.15 s 是周期的整數倍', r'the waveform is unchanged, as if 0.15 s were a whole number of periods')],
   r'波形移動 $vt=(2.0)(0.15)=0.30$ m $=\frac{3}{4}\lambda$（向左）。原本在 $x=0.5$ m 的波峰移到 $x=0.2$ m。',
   r'The waveform moves $vt=(2.0)(0.15)=0.30$ m $=\frac{3}{4}\lambda$ to the left. The crest at $x=0.5$ m moves to $x=0.2$ m.',
   optfig=lambda L, o: wave4(L, [shift(f0, q) for q in o], 0.8, 3, 0.05, 1, xt=4, yt=1))
for L in ('zh', 'en'):
    Q[-1]['fig_' + L] = (wavefig(L, [(f0, 'very thick')], 0.8, 3, 0.05, 1, xt=2, yt=1, arrow='L', c=0.42)
                         .replace(END, r'\node[font=\bfseries] at (-0.9,1.6) {(a)};' + END) + r'\par\medskip ' + Q[-1]['fig_' + L])

# L24 中：脈衝上的粒子 X 在 1.0 s 後
pk2 = [(0.4, 0), (0.8, 3), (1.0, 0)]
p2 = poly(pk2)
v, t, xX = 0.20, 1.0, 0.8
yX = shift(p2, v * t)(xX)
assert abs(yX - 1.5) < 1e-9 and vel_dir(shift(p2, v * t), xX, 1) == -1
mc(LT, 2,
   r'一個脈衝以 0.20 %s 沿繩向右移動。下圖顯示 $t=0$ 時繩子的形狀，粒子 X 此時位於脈衝的最高點。在 $t=1.0$ s 時，X 的位移及運動方向是' % UV,
   r'A pulse travels to the right along a rope at 0.20 %s. The figure shows the shape of the rope at $t=0$, when particle X is at the highest point of the pulse. At $t=1.0$ s, what are the displacement and the direction of motion of X?' % UV,
   (r'1.5 cm，向下', r'1.5 cm, downwards'),
   [((r'1.5 cm，向上', r'1.5 cm, upwards'), r'位移正確但方向錯：X 此時在脈衝的後半部，正回落到平衡位置', r'correct displacement but wrong direction: X is now on the rear part of the pulse and is falling back to equilibrium'),
    ((r'0，靜止', r'0, at rest'), r'把脈衝向左移，X 已離開脈衝', r'the pulse is moved to the left so that X is outside it'),
    ((r'3 cm，靜止', r'3 cm, at rest'), r'以為 X 隨脈衝最高點一起移動', r'X is wrongly thought to move along with the top of the pulse')],
   r'脈衝向右移 $vt=0.20$ m，原本在 $x=0.6$ m 處（位移 1.5 cm）的部分移到 X。此時 X 在脈衝後面較平緩的一邊，正向下回到平衡位置。',
   r'The pulse moves $vt=0.20$ m to the right, so the part originally at $x=0.6$ m (displacement 1.5 cm) reaches X. X is now on the gentler rear side of the pulse and is moving down towards equilibrium.',
   fig=figs(wavefig, [(p2, 'very thick')], 1.6, 4, 0.1, 1, xt=2, yt=1, pts=[('X', xX)], arrow='R', c=0.42, kinks=[0.4, 0.8, 1.0]))

# L25 難：波源先向下（選項圖）
fq, v, A, t = 2.5, 1.0, 2, 1.3
T = 1 / fq
lam = v * T


def _src2(kind):
    def f(x):
        if kind != 'full' and x > v * t:
            return 0.0
        y = -A * math.sin(2 * math.pi * (t - x / v) / T)
        if kind == 'inv':
            y = -y
        return y
    if kind == 'n3':          # 只計整數個周期（3T = 1.2 s）
        t3 = 3 * T
        return lambda x: -A * math.sin(2 * math.pi * (t3 - x / v) / T) if 0 <= x <= v * t3 else 0.0
    return f


mc(LT, 3,
   r'在 $t=0$ 時，一名學生開始以 2.5 Hz 上下抖動一條長繩的左端（$x=0$），該端首先\textbf{向下}運動。所產生的波以 1.0 %s 向右傳播，振幅為 2 cm。下列哪一幅圖顯示 $t=1.3$ s 時繩子的形狀？' % UV,
   r'At $t=0$, a student starts to move the left end ($x=0$) of a long rope up and down at 2.5 Hz. The end first moves \textbf{downwards}. The wave produced travels to the right at 1.0 %s with an amplitude of 2 cm. Which graph shows the shape of the rope at $t=1.3$ s?' % UV,
   'c',
   [('inv', r'前端附近的位移為正，即當作波源首先向上運動', r'the displacement just behind the front is positive, as if the end first moved upwards'),
    ('n3', r'只計了 3 個完整的周期（1.2 s），令波的前端只到達 $x=1.2$ m：1.3 s 內前端應到達 $x=vt=1.3$ m', r'only 3 complete periods (1.2 s) are counted, so the front reaches only $x=1.2$ m: in 1.3 s the front should reach $x=vt=1.3$ m'),
    ('full', r'整條繩都在振動：1.3 s 內波只傳到 $x=1.3$ m', r'the whole rope vibrates: in 1.3 s the wave only reaches $x=1.3$ m')],
   r'$\lambda=\dfrac{v}{f}=\dfrac{1.0}{2.5}=0.4$ m；前端位置 $vt=(1.0)(1.3)=1.3$ m，繩上共有 $\dfrac{1.3}{0.4}=3.25$ 個波。前端附近的粒子剛開始振動，與波源起初一樣向下運動，所以前端左面的位移為負。',
   r'$\lambda=\dfrac{v}{f}=\dfrac{1.0}{2.5}=0.4$ m; the front is at $vt=(1.0)(1.3)=1.3$ m, so there are $\dfrac{1.3}{0.4}=3.25$ waves on the rope. Particles near the front have just started to move and, like the source at the start, move downwards first, so the displacement just behind the front is negative.',
   optfig=lambda L, o: wave4(L, [_src2(k) for k in o], 2.0, 3, 0.1, 1, xt=5, yt=1, c=0.3, kinks=[0.0, 1.2, 1.3]))

# L27 易：某波峰 0.25 s 後的位置
mc(LT, 1,
   r'一列橫波以 0.80 %s 沿繩向左傳播。在 $t=0$ 時，某一波峰位於 $x=0.30$ m 處。在 $t=0.25$ s 時，這個波峰位於哪裏？' % UV,
   r'A transverse wave travels to the left along a rope at 0.80 %s. At $t=0$, a certain crest is at $x=0.30$ m. Where is this crest at $t=0.25$ s?' % UV,
   r'$x=0.10$ m',
   [(r'$x=0.50$ m', r'把波峰向右移，方向錯了', r'the crest is moved to the right, the wrong direction'),
    (r'$x=0.30$ m', r'以為波峰留在原處；留在原處的是粒子，不是波峰', r'the crest is thought to stay in place; it is the particles, not the crest, that stay'),
    (r'$x=0.20$ m', r'把移動距離 0.20 m 當作位置', r'the distance moved, 0.20 m, is taken as the position')],
   r'波峰隨波形移動：$d=vt=(0.80)(0.25)=0.20$ m，向左移，所以位於 $x=0.30-0.20=0.10$ m。',
   r'The crest moves with the waveform: $d=vt=(0.80)(0.25)=0.20$ m to the left, so it is at $x=0.30-0.20=0.10$ m.')

# L28 中：Q 首次瞬時靜止（向左）
lam, A, fq = 0.8, 4, 2.5
v = fq * lam
f0 = sinw(A, lam, 0)          # 波峰 0.2、1.0；波谷 0.6
xQ = 0.5
tc = (0.6 - xQ) / v
mc(LT, 2,
   r'一列頻率為 2.5 Hz 的橫波沿繩向左傳播。下圖顯示 $t=0$ 時的波形，Q 是繩上 $x=0.5$ m 處的粒子。Q 最早在甚麼時候瞬時靜止？',
   r'A transverse wave of frequency 2.5 Hz travels to the left along a rope. The figure shows the waveform at $t=0$. Q is the particle at $x=0.5$ m. When is Q first momentarily at rest?',
   sf(tc, 2) + ' s',
   [(sf((xQ - 0.2) / v, 2) + ' s', r'用了 Q 左面的波峰，即當作波向右傳播', r'the crest on the left of Q is used, as if the wave travelled to the right'),
    (sf((1.0 - xQ) / v, 2) + ' s', r'只考慮波峰到達 Q，忽略了波谷到達時 Q 也瞬時靜止', r'only the arrival of a crest is considered; Q is also momentarily at rest when a trough arrives'),
    (sf(1 / fq / 4, 2) + ' s', r'以為一定經過 $\frac{1}{4}T$；Q 不在平衡位置', r'a quarter period is wrongly assumed, but Q is not at its equilibrium position')],
   r'粒子在波峰或波谷時瞬時靜止。$v=f\lambda=(2.5)(0.8)=2.0$ %s。波向左移，Q 右面最近的波谷（$x=0.6$ m）會先到達 Q，需時 $\dfrac{0.6-0.5}{2.0}=%s$ s。' % (UV, sf(tc, 2)),
   r'A particle is momentarily at rest at a crest or a trough. $v=f\lambda=(2.5)(0.8)=2.0$ %s. The wave moves to the left, so the nearest trough on the right of Q ($x=0.6$ m) reaches Q first, after $\dfrac{0.6-0.5}{2.0}=%s$ s.' % (UV, sf(tc, 2)),
   fig=figs(wavefig, [(f0, 'very thick')], 1.6, 5, 0.1, 1, xt=2, yt=1, pts=[('Q', xQ)], arrow='L', c=0.42))

# L29 難：由路程求振幅
pth, dd, lam = 30, 2.5, 1.0
nn = dd / lam
Ac = pth / (4 * nn)
mc(LT, 3,
   r'一列波長為 1.0 m 的連續橫波沿繩傳播。當波形移動了 2.5 m 時，繩上一個粒子行經的路程為 30 cm。該波的振幅是多少？',
   r'A continuous transverse wave of wavelength 1.0 m travels along a rope. When the waveform has moved 2.5 m, a particle of the rope has travelled 30 cm. What is the amplitude of the wave?',
   '%s cm' % fm(Ac),
   [('%s cm' % fm(pth / (2 * nn)), r'以每周期 $2A$ 計算', r'using $2A$ per period'),
    ('%s cm' % fm(pth / nn), r'以每周期 $A$ 計算', r'using $A$ per period'),
    ('%s cm' % fm(pth / 4), r'以為只經過了一個周期', r'only one period is assumed')],
   r'波形移動 $\dfrac{2.5}{1.0}=2.5$ 個波長，即經過 $2.5T$。$2.5\times4A=30$ cm，$A=%s$ cm。' % fm(Ac),
   r'The waveform moves $\dfrac{2.5}{1.0}=2.5$ wavelengths, i.e. $2.5T$ has passed. $2.5\times4A=30$ cm, so $A=%s$ cm.' % fm(Ac))

# L30 中：判斷題：向右傳播，P 在波峰，T/4 後
mc(LT, 2,
   r'一列振幅為 $A$、波長為 $\lambda$、周期為 $T$ 的連續橫波向右傳播。在 $t=0$ 時，粒子 P 位於波峰。以下哪些有關 $t=\frac{1}{4}T$ 時的陳述是正確的？\\(1) P 位於平衡位置並向下運動。\\(2) 在 $t=0$ 時位於 P 的那個波峰已向右移動了 $\frac{1}{4}\lambda$。\\(3) P 在這段時間內行經的路程為 $A$。',
   r'A continuous transverse wave of amplitude $A$, wavelength $\lambda$ and period $T$ travels to the right. At $t=0$, particle P is at a crest. Which of the following statements about the situation at $t=\frac{1}{4}T$ is/are correct?\\(1) P is at its equilibrium position and is moving downwards.\\(2) The crest that was at P at $t=0$ has moved $\frac{1}{4}\lambda$ to the right.\\(3) The distance travelled by P during this time is $A$.',
   st('123'),
   [(st('12'), r'漏了 (3)：由波峰到平衡位置的路程正是 $A$', r'(3) is also correct: from a crest to equilibrium the distance is exactly $A$'),
    (st('13'), r'漏了 (2)：波形在 $\frac{1}{4}T$ 內移動 $\frac{1}{4}\lambda$', r'(2) is also correct: the waveform moves $\frac{1}{4}\lambda$ in $\frac{1}{4}T$'),
    (st('1'), r'(2)、(3) 都正確', r'(2) and (3) are also correct')],
   r'P 由波峰向下運動，$\frac{1}{4}T$ 後到達平衡位置並繼續向下，路程 $A$；同時波形（及那個波峰）向右移 $\frac{1}{4}\lambda$。',
   r'P moves down from the crest and after $\frac{1}{4}T$ reaches equilibrium, still moving down, having travelled $A$. Meanwhile the waveform (and that crest) moves $\frac{1}{4}\lambda$ to the right.')

# L31 難：通過平衡位置的次數
T, tt = 0.40, 1.25
times = [T / 4 + k * T / 2 for k in range(20) if T / 4 + k * T / 2 <= tt]
nc = len(times)
assert nc == 6
mc(LT, 3,
   r'一列周期為 0.40 s 的橫波沿繩傳播。在 $t=0$ 時，繩上粒子 M 位於波峰。由 $t=0$ 至 $t=1.25$ s，M 通過平衡位置多少次？',
   r'A transverse wave of period 0.40 s travels along a rope. At $t=0$, particle M of the rope is at a crest. How many times does M pass through its equilibrium position from $t=0$ to $t=1.25$ s?',
   str(nc),
   [('3', r'以為每個周期只通過平衡位置一次', r'M is wrongly thought to pass through equilibrium only once per period'),
    ('5', r'漏計了 $t=1.1$ s 那一次', r'the pass at $t=1.1$ s is missed'),
    ('7', r'把 $t=1.3$ s 那一次也計算在內，但它在 1.25 s 之後', r'the pass at $t=1.3$ s is also counted, but it is after 1.25 s')],
   r'M 每半個周期通過平衡位置一次，首次在 $\frac{1}{4}T=0.1$ s。通過的時刻為 0.1、0.3、0.5、0.7、0.9、1.1 s，共 %d 次。' % nc,
   r'M passes through equilibrium once every half period, the first time at $\frac{1}{4}T=0.1$ s. The passes are at 0.1, 0.3, 0.5, 0.7, 0.9 and 1.1 s, i.e. %d times.' % nc)

# L32 易：運動場人浪
v, t, H = 12, 5.0, 0.8
mc(LT, 1,
   r'運動場上的觀眾玩「人浪」：每名觀眾站起再坐下，頭部上升 0.8 m 後回到原本高度。人浪以 12 %s 沿看台傳播。在人浪傳播 5.0 s 期間，以下哪一項是正確的？' % UV,
   r'Spectators in a stadium make a ``Mexican wave": each spectator stands up and sits down again, so that the head rises 0.8 m and then returns to its original height. The wave travels along the stand at 12 %s. Which of the following is correct during the 5.0 s that the wave travels?' % UV,
   (r'人浪移動了 60 m，每名觀眾只在原位站起和坐下', r'The wave moves 60 m; each spectator only stands up and sits down at their own seat'),
   [((r'人浪移動了 60 m，每名觀眾也隨人浪移動了 60 m', r'The wave moves 60 m and each spectator also moves 60 m with the wave'), r'觀眾（介質）不會隨波前進', r'the spectators (the medium) do not travel with the wave'),
    ((r'人浪移動了 60 m；人浪是縱波，因為它沿看台傳播', r'The wave moves 60 m; it is a longitudinal wave because it travels along the stand'), r'判斷橫波或縱波要比較介質的振動方向與傳播方向：觀眾頭部上下移動，與沿看台的傳播方向垂直，所以人浪是橫波', r'whether a wave is transverse or longitudinal depends on how the medium vibrates relative to the direction of travel: the heads move up and down, perpendicular to the direction of travel along the stand, so the wave is transverse'),
    ((r'人浪移動了 60 m，每名觀眾的頭部移動了 60 m', r'The wave moves 60 m and the head of each spectator moves 60 m'), r'頭部只上下移動共 1.6 m，與波形移動的距離無關', r'each head only moves up and down a total of 1.6 m, unrelated to the distance moved by the wave')],
   r'人浪（波形）移動 $vt=(12)(5.0)=60$ m；每名觀眾只在原位上下運動，人浪傳遞的是「站起」這個動作，而不是觀眾本身。',
   r'The wave (waveform) moves $vt=(12)(5.0)=60$ m; each spectator only moves up and down at their own place. What travels is the pattern of standing up, not the spectators.')
Q[-1]['en'] = Q[-1]['en'].replace('``Mexican wave"', '‘Mexican wave’')

# L33 中：繩上完整波的數目
fq, v, t = 4.0, 2.0, 1.5
lam = v / fq
xf = v * t
nw = xf / lam
mc(LT, 2,
   r'在 $t=0$ 時，一個振動器開始以 4.0 Hz 振動一條很長的繩的一端，所產生的橫波以 2.0 %s 沿繩傳播。在 $t=1.5$ s 時，繩上共有多少個完整的波？' % UV,
   r'At $t=0$, a vibrator starts to vibrate one end of a very long rope at 4.0 Hz. The transverse wave produced travels along the rope at 2.0 %s. How many complete waves are there on the rope at $t=1.5$ s?' % UV,
   fm(nw),
   [(fm(xf), r'把波前移動的距離（3.0 m）當作波的數目', r'the distance moved by the front (3.0 m) is taken as the number of waves'),
    (fm(xf / (fq / v)), r'誤用 $\lambda=\dfrac{f}{v}=2$ m', r'$\lambda=\dfrac{f}{v}=2$ m is wrongly used'),
    (fm(2 * nw), r'把波峰和波谷分開計算成兩個波', r'crests and troughs are counted as separate waves')],
   r'振動器每秒產生 4 個波，1.5 s 內產生 $(4.0)(1.5)=%s$ 個波。（或：$\lambda=\dfrac{2.0}{4.0}=0.5$ m，波前已移 3.0 m，$\dfrac{3.0}{0.5}=%s$。）' % (fm(nw), fm(nw)),
   r'The vibrator produces 4 waves per second, so $(4.0)(1.5)=%s$ waves in 1.5 s. (Or: $\lambda=\dfrac{2.0}{4.0}=0.5$ m and the front has moved 3.0 m, $\dfrac{3.0}{0.5}=%s$.)' % (fm(nw), fm(nw)))

# L34 中：池塘中的鴨子
crest_n, tt, A = 30, 60, 0.05
fq = crest_n / tt
mc(LT, 2,
   r'池塘上有一隻玩具鴨，水波經過時它上下浮動，振幅為 5.0 cm。一名學生數到在 1 分鐘內有 30 個波峰經過玩具鴨。在這 1 分鐘內，玩具鴨行經的路程是多少？',
   r'A toy duck floats on a pond and moves up and down as water waves pass, with an amplitude of 5.0 cm. A student counts 30 crests passing the toy duck in 1 minute. What distance does the toy duck travel in this minute?',
   '%s m' % sf(crest_n * 4 * A, 2),
   [('%s m' % sf(crest_n * 2 * A, 2), r'誤以為每個周期行經 $2A$', r'the distance per period is wrongly taken as $2A$'),
    ('%s m' % sf(crest_n * 4 * A / 60, 2), r'只計算了 1 秒', r'only 1 second is counted'),
    ('%s m' % sf(crest_n * A, 2), r'誤以為每個周期行經 $A$', r'the distance per period is wrongly taken as $A$')],
   r'每經過一個波峰，玩具鴨完成一次振動。30 次振動的路程 $=30\times4\times0.050=%s$ m。' % sf(crest_n * 4 * A, 2),
   r'The duck completes one oscillation for each crest that passes. The distance for 30 oscillations $=30\times4\times0.050=%s$ m.' % sf(crest_n * 4 * A, 2))

# L35 中：2.75T 後粒子的狀態
T, tt = 0.40, 1.1
r_ = tt / T
assert abs(r_ - 2.75) < 1e-9
mc(LT, 2,
   r'一列周期為 0.40 s 的連續橫波沿繩傳播。在 $t=0$ 時，粒子 N 位於波峰。在 $t=1.1$ s 時，N 的位置及運動方向是',
   r'A continuous transverse wave of period 0.40 s travels along a rope. At $t=0$, particle N is at a crest. At $t=1.1$ s, what are the position and the direction of motion of N?',
   (r'在平衡位置，向上運動', r'at equilibrium, moving upwards'),
   [((r'在平衡位置，向下運動', r'at equilibrium, moving downwards'), r'這是 $\frac{1}{4}T$（或 $2.25T$）後的情況', r'this is the situation after $\frac{1}{4}T$ (or $2.25T$)'),
    ((r'在波谷，瞬時靜止', r'at a trough, momentarily at rest'), r'這是 $2.5T$ 後的情況', r'this is the situation after $2.5T$'),
    ((r'在波峰，瞬時靜止', r'at a crest, momentarily at rest'), r'以為 1.1 s 是周期的整數倍', r'1.1 s is wrongly taken as a whole number of periods')],
   r'$\dfrac{1.1}{0.40}=2.75$，即 $2T+\frac{3}{4}T$。N 由波峰出發：$\frac{1}{4}T$ 到平衡位置（向下），$\frac{1}{2}T$ 到波谷，$\frac{3}{4}T$ 回到平衡位置並向上運動。',
   r'$\dfrac{1.1}{0.40}=2.75$, i.e. $2T+\frac{3}{4}T$. Starting from a crest, N is at equilibrium (moving down) after $\frac{1}{4}T$, at a trough after $\frac{1}{2}T$, and back at equilibrium moving upwards after $\frac{3}{4}T$.')


# =====================================================================
# MC：橫波粒子運動（tmotion）
# =====================================================================
TM = 'tmotion'


def two(L, a, b):
    """兩幅圖並排（上下）。"""
    return a + r'\par\medskip ' + b


# T1 易：向左傳播，P 的運動方向
f0 = sinw(2, 0.8, 0)
xP = 0.3
assert vel_dir(f0, xP, -1) == -1
mc(TM, 1,
   r'一列橫波沿繩向左傳播。下圖顯示某一時刻繩子的波形。在這一時刻，繩上的粒子 P 正向哪個方向運動？',
   r'A transverse wave travels to the left along a rope. The figure shows the waveform of the rope at a certain instant. In which direction is particle P of the rope moving at this instant?',
   DOWN,
   [(UP, r'用了向右傳播的情況：波向左傳播，P 右面的粒子（較早振動）位置較低，所以 P 隨後向下', r'this is for a wave travelling to the right: for travel to the left, the particle just to the right of P (which leads P) is lower, so P moves down next'),
    (('向左', 'to the left'), r'橫波的粒子垂直於傳播方向振動，不會隨波向左移', r'particles in a transverse wave vibrate perpendicular to the direction of travel and do not move to the left with the wave'),
    (('向右', 'to the right'), r'橫波的粒子只會上下振動', r'particles in a transverse wave only move up and down')],
   r'把波形向左稍為平移：P 處的新位移比現在小，所以 P 正向下運動。',
   r'Shift the waveform slightly to the left: the new displacement at P is smaller than now, so P is moving downwards.',
   fig=figs(wavefig, [(f0, 'very thick')], 1.6, 3, 0.1, 1, xt=2, yt=1, pts=[('P', xP)], arrow='L', c=0.42))

# T2 易：哪一粒子瞬時靜止
f0 = sinw(3, 1.2, 0)
mc(TM, 1,
   r'一列橫波沿繩向右傳播。下圖顯示某一時刻繩子的波形，W、X、Y 和 Z 是繩上的粒子。在這一時刻，哪一粒子瞬時靜止？',
   r'A transverse wave travels to the right along a rope. The figure shows the waveform at a certain instant. W, X, Y and Z are particles of the rope. Which particle is momentarily at rest at this instant?',
   'X',
   [('W', r'W 不在波峰或波谷，正在運動', r'W is not at a crest or trough, so it is moving'),
    ('Y', r'Y 在平衡位置，速率最大', r'Y is at its equilibrium position, where its speed is maximum'),
    ('Z', r'Z 不在波峰或波谷，正在運動', r'Z is not at a crest or trough, so it is moving')],
   r'粒子在波峰或波谷時到達最大位移，瞬時靜止。X 位於波峰。',
   r'A particle is momentarily at rest at maximum displacement, i.e. at a crest or trough. X is at a crest.',
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 4, 0.1, 1, xt=3, yt=1, pts=[('W', 0.1), ('X', 0.3), ('Y', 0.6), ('Z', 1.0)], arrow='R', c=0.36),
   fixed=['W', 'X', 'Y', 'Z'])

# T3 中：哪一粒子以最高速率向上運動
f0 = sinw(4, 1.6, math.pi / 2)
pts3 = [('K', 0.4), ('L', 0.8), ('M', 1.2), ('N', 1.4)]
assert vel_dir(f0, 0.4, 1) == 1 and vel_dir(f0, 1.2, 1) == -1
mc(TM, 2,
   r'一列橫波沿繩向右傳播。下圖顯示某一時刻繩子的波形，K、L、M 和 N 是繩上的粒子。在這一時刻，哪一粒子正以最高速率向上運動？',
   r'A transverse wave travels to the right along a rope. The figure shows the waveform at a certain instant. K, L, M and N are particles of the rope. Which particle is moving upwards with the highest speed at this instant?',
   'K',
   [('L', r'L 在波谷，瞬時靜止', r'L is at a trough and is momentarily at rest'),
    ('M', r'M 的速率最高，但正向下運動', r'M has the highest speed but is moving downwards'),
    ('N', r'N 正向下運動，而且不在平衡位置，速率不是最高', r'N is moving downwards and, not being at equilibrium, does not have the highest speed')],
   r'平衡位置上的粒子速率最高，即 K 和 M。把波形向右稍為平移：K 處的位移變為正，所以 K 向上；M 處的位移變為負，所以 M 向下。',
   r'Particles at equilibrium have the highest speed, i.e. K and M. Shift the waveform slightly to the right: the displacement at K becomes positive, so K moves up; at M it becomes negative, so M moves down.',
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 5, 0.1, 1, xt=4, yt=1, pts=pts3, arrow='R', c=0.32),
   fixed=['K', 'L', 'M', 'N'])

# T4 中：由 X 的運動推斷（判斷題）
f0 = sinw(3, 1.2, 0)
assert vel_dir(f0, 0.2, 1) == -1 and vel_dir(f0, 0.7, 1) == 1
mc(TM, 2,
   r'下圖顯示一列橫波在某一時刻的波形，X、Y 和 Z 是介質中的粒子。已知 X 在這一時刻正向下運動。以下哪些陳述是正確的？\\(1) 該波向左傳播。\\(2) Y 正向上運動。\\(3) Z 瞬時靜止。',
   r'The figure shows the waveform of a transverse wave at a certain instant. X, Y and Z are particles in the medium. It is known that X is moving downwards at this instant. Which of the following statements is/are correct?\\(1) The wave travels to the left.\\(2) Y is moving upwards.\\(3) Z is momentarily at rest.',
   st('23'),
   [(st('12'), r'(1) 錯：若波向左傳播，X 會向上運動；而且 (3) 也正確', r'(1) is wrong: if the wave travelled to the left, X would move upwards; and (3) is also correct'),
    (st('3'), r'漏了 (2)：波向右傳播，Y 右面的粒子位置較高，Y 隨後向上', r'(2) is also correct: the wave travels to the right and the particle just ahead of Y is higher, so Y moves up next'),
    (st('123'), r'(1) 錯：X 向下表示波向右傳播', r'(1) is wrong: X moving down means the wave travels to the right')],
   r'X 在波峰左面，若 X 向下，則波形向右移（波峰離開 X），即波向右傳播。向右平移波形後 Y 處位移增大，Y 向上；Z 在波谷，瞬時靜止。',
   r'X is to the left of a crest. If X moves down, the waveform is moving to the right (the crest moves away from X), so the wave travels to the right. Shifting the waveform to the right raises the displacement at Y, so Y moves up; Z is at a trough and is momentarily at rest.',
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 4, 0.1, 1, xt=3, yt=1, pts=[('X', 0.2), ('Y', 0.7), ('Z', 0.9)], c=0.36))

# T5 中：速度與加速度方向
mc(TM, 1,
   r'一列橫波沿繩傳播。在某一時刻，繩上粒子 P 的位移為正（在平衡位置之上），並正向上運動。P 在這一時刻的速度方向和加速度方向分別是',
   r'A transverse wave travels along a rope. At a certain instant, particle P of the rope has a positive displacement (above its equilibrium position) and is moving upwards. What are the directions of the velocity and the acceleration of P at this instant?',
   (r'速度向上，加速度向下', r'velocity upwards, acceleration downwards'),
   [((r'速度向上，加速度向上', r'velocity upwards, acceleration upwards'), r'加速度不一定與速度同向：P 向上時正在減速', r'the acceleration need not be in the direction of the velocity: P is slowing down as it moves up'),
    ((r'速度向下，加速度向下', r'velocity downwards, acceleration downwards'), r'題目已說明 P 正向上運動', r'P is stated to be moving upwards'),
    ((r'速度向上，加速度為零', r'velocity upwards, acceleration zero'), r'只有在平衡位置時加速度才為零', r'the acceleration is zero only at the equilibrium position')],
   r'振動粒子的加速度總是指向平衡位置。P 在平衡位置之上，加速度向下；P 向上離開平衡位置，所以正在減速。',
   r'The acceleration of a vibrating particle always points towards its equilibrium position. P is above equilibrium, so its acceleration is downwards; P is moving up away from equilibrium and is slowing down.', at='A')

# T6 中：P 的運動方向及速率變化（向右）
f0 = sinw(3, 1.2, 0)
xP = 0.4
assert vel_dir(f0, xP, 1) == 1 and f0(xP) > 0
mc(TM, 2,
   r'一列橫波沿繩向右傳播。下圖顯示某一時刻繩子的波形，P 是繩上的粒子。以下哪一項正確描述 P 在這一時刻的運動？',
   r'A transverse wave travels to the right along a rope. The figure shows the waveform at a certain instant. P is a particle of the rope. Which of the following correctly describes the motion of P at this instant?',
   (r'向上運動，速率正在減小', r'moving upwards, with decreasing speed'),
   [((r'向上運動，速率正在增加', r'moving upwards, with increasing speed'), r'P 向上即離開平衡位置，速率減小', r'moving up, P moves away from equilibrium, so its speed decreases'),
    ((r'向下運動，速率正在增加', r'moving downwards, with increasing speed'), r'方向錯：這是波向左傳播的情況', r'wrong direction: this would be the case for a wave travelling to the left'),
    ((r'向下運動，速率正在減小', r'moving downwards, with decreasing speed'), r'方向和速率變化都錯', r'both the direction and the change of speed are wrong')],
   r'把波形向右稍為平移，P 處的位移增大，P 向上運動。P 在平衡位置之上並向波峰移動，加速度向下（與速度相反），所以速率減小。',
   r'Shifting the waveform slightly to the right increases the displacement at P, so P moves up. P is above equilibrium and heading for the crest; its acceleration is downwards (opposite to its velocity), so it is slowing down.',
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 4, 0.1, 1, xt=3, yt=1, pts=[('P', xP, 'above right')], arrow='R', c=0.36))

# T7 易：水面上的樹葉
mc(TM, 1,
   r'一列水波向岸邊傳播，水面上浮着一塊樹葉。不計風和水流，以下哪一項正確描述樹葉的運動？',
   r'Water waves travel towards the shore. A leaf floats on the water surface. Neglecting the wind and water currents, which of the following correctly describes the motion of the leaf?',
   (r'在原處附近上下振動，不會被波帶到岸邊', r'It moves up and down about its original position and is not carried to the shore by the waves'),
   [((r'以波速向岸邊移動', r'It moves towards the shore at the wave speed'), r'波傳遞的是能量，不是介質或浮在上面的物件', r'a wave transfers energy, not the medium or objects floating on it'),
    ((r'一邊上下振動，一邊以波速向岸邊移動', r'It moves up and down while moving towards the shore at the wave speed'), r'樹葉沒有隨波向前移', r'the leaf is not carried forward by the wave'),
    ((r'保持靜止，因為波只移動水面的形狀', r'It stays at rest because the wave only moves the shape of the water surface'), r'波經過時，水面粒子（及樹葉）會上下振動', r'as the wave passes, the surface water (and the leaf) moves up and down')],
   r'水波經過時，水面的水只在平衡位置附近振動，樹葉隨水面上下振動，不會被帶到岸邊。',
   r'As the wave passes, the surface water only vibrates about its equilibrium position; the leaf moves up and down with it and is not carried to the shore.')

# T8 中：向左移動的脈衝（判斷題）
pk8 = [(0.6, 0), (1.0, 2), (1.2, 0)]
p8 = poly(pk8)
assert vel_dir(p8, 0.8, -1) == 1 and vel_dir(p8, 1.1, -1) == -1
mc(TM, 2,
   r'一個脈衝沿繩向左移動。下圖顯示某一時刻繩子的形狀，A、B 和 C 是繩上的粒子，B 位於脈衝的最高點。以下哪些有關這一時刻的陳述是正確的？\\(1) A 正向上運動。\\(2) B 瞬時靜止。\\(3) C 正向上運動。',
   r'A pulse travels to the left along a rope. The figure shows the shape of the rope at a certain instant. A, B and C are particles of the rope; B is at the highest point of the pulse. Which of the following statements about this instant is/are correct?\\(1) A is moving upwards.\\(2) B is momentarily at rest.\\(3) C is moving upwards.',
   st('12'),
   [(st('1'), r'漏了 (2)：B 在最高點，位移最大，瞬時靜止', r'(2) is also correct: B is at the highest point and is momentarily at rest'),
    (st('23'), r'(1) 正確而 (3) 錯：脈衝向左移，前面（左邊）的粒子上升，後面的粒子下降', r'(1) is correct and (3) is wrong: as the pulse moves left, particles on the front (left) side rise and those on the rear side fall'),
    (st('123'), r'(3) 錯：C 在脈衝後面，正回落到平衡位置', r'(3) is wrong: C is on the rear side and is falling back to equilibrium')],
   r'把脈衝向左稍為平移：A 處的位移增大（向上）；C 處的位移減小（向下）；B 在最高點，瞬時靜止。',
   r'Shift the pulse slightly to the left: the displacement at A increases (moving up); at C it decreases (moving down); B is at the highest point and is momentarily at rest.',
   fig=figs(wavefig, [(p8, 'very thick')], 1.6, 3, 0.1, 1, xt=2, yt=1, pts=[('A', 0.8, 'above left'), ('B', 1.0), ('C', 1.1, 'above right')], arrow='L', c=0.42, kinks=[0.6, 1.0, 1.2]))

# T9 中：人浪（向右）
hump = poly([(1.0, 0), (2.0, 0.8), (3.0, 0)])
pts9 = [('E', 1.5, 'above left'), ('F', 2.0), ('G', 2.5, 'above right'), ('H', 3.5)]
assert vel_dir(hump, 2.5, 1) == 1 and vel_dir(hump, 1.5, 1) == -1
mc(TM, 2,
   r'運動場上的觀眾玩「人浪」，人浪沿看台向右傳播。下圖顯示某一時刻各觀眾頭部升高的高度 $h$ 與沿看台距離 $x$ 的關係，E、F、G 和 H 是四名觀眾。在這一時刻，哪一名觀眾正在站起來（頭部上升）？',
   r'Spectators in a stadium make a ‘Mexican wave’ that travels to the right along the stand. The figure shows how the height $h$ by which the spectators’ heads are raised varies with the distance $x$ along the stand at a certain instant. E, F, G and H are four spectators. Which spectator is standing up (head rising) at this instant?',
   'G',
   [('E', r'E 在人浪後面，正在坐下', r'E is on the rear side of the wave and is sitting down'),
    ('F', r'F 在最高點，頭部瞬時靜止', r'F is at the highest point; the head is momentarily at rest'),
    ('H', r'人浪仍未到達 H，H 保持靜止', r'the wave has not reached H yet, so H stays at rest')],
   r'人浪向右移，前面（右邊）的觀眾逐一站起：把圖形向右稍為平移，G 處的高度增加，所以 G 正在站起來。',
   r'The wave moves to the right, so spectators on the front (right) side stand up one after another: shifting the graph slightly to the right increases the height at G, so G is standing up.',
   fig=figs(wavefig, [(hump, 'very thick')], 4.0, 1.0, 0.25, 0.25, xt=4, yt=2, pts=pts9, arrow='R', c=0.4, xlab=r'$x$ / m', ylab=r'$h$ / m', kinks=[1.0, 2.0, 3.0], half=True),
   fixed=['E', 'F', 'G', 'H'])

# T10 中：P 的位移–時間線圖（選項圖）
lam, v, A = 0.40, 0.20, 2
T = lam / v
f0 = sinw(A, lam, 0)
xP = 0.2
assert vel_dir(f0, xP, 1) == 1
mc(TM, 2,
   r'一列橫波以 0.20 %s 沿繩向右傳播。圖 (a) 顯示 $t=0$ 時繩子的波形，P 是繩上的粒子。下列哪一幅圖顯示 P 由 $t=0$ 起的位移–時間關係？' % UV,
   r'A transverse wave travels to the right along a rope at 0.20 %s. Figure (a) shows the waveform of the rope at $t=0$. P is a particle of the rope. Which graph shows the displacement–time relationship of P from $t=0$?' % UV,
   ('s', 1),
   [(('s', -1), r'P 的起始方向錯了（這是波向左傳播的情況）', r'P starts in the wrong direction (this would be for a wave travelling to the left)'),
    (('c', 1), r'P 在 $t=0$ 時在平衡位置，位移應為零，不是在波峰', r'P is at equilibrium at $t=0$, so its displacement should be zero, not at a crest'),
    (('c', -1), r'P 在 $t=0$ 時的位移應為零，不是在波谷', r'the displacement of P at $t=0$ should be zero, not at a trough')],
   r'$T=\dfrac{\lambda}{v}=\dfrac{0.40}{0.20}=2.0$ s。$t=0$ 時 P 在平衡位置；把波形向右稍為平移，P 處位移變為正，所以 P 首先向上運動。',
   r'$T=\dfrac{\lambda}{v}=\dfrac{0.40}{0.20}=2.0$ s. At $t=0$ P is at equilibrium; shifting the waveform slightly to the right makes the displacement at P positive, so P first moves upwards.',
   optfig=lambda L, o: wave4(L, [(lambda k, sg: (lambda tt: sg * A * (math.sin(math.pi * tt) if k == 's' else math.cos(math.pi * tt))))(k, sg) for k, sg in o],
                             4.0, 3, 0.25, 1, xt=4, yt=1, xlab=r'$t$ / s'))
for L in ('zh', 'en'):
    Q[-1]['fig_' + L] = (wavefig(L, [(f0, 'very thick')], 0.8, 3, 0.05, 1, xt=2, yt=1, pts=[('P', xP)], arrow='R', c=0.42)
                         .replace(END, r'\node[font=\bfseries] at (-0.9,1.6) {(a)};' + END) + r'\par\medskip ' + Q[-1]['fig_' + L])

# T11 難：由位移–時間圖判斷傳播方向及波速
lam, A, T = 1.2, 3, 0.8
f0 = sinw(A, lam, 0)
xP = 0.6
yP = lambda tt: -A * math.sin(2 * math.pi * tt / T)
assert vel_dir(f0, xP, -1) == -1      # 向左傳播時 P 向下
vv = lam / T
figA = lambda L: wavefig(L, [(f0, 'very thick')], 2.4, 4, 0.1, 1, xt=3, yt=1, pts=[('P', xP)], c=0.36).replace(END, r'\node[font=\bfseries] at (-0.9,2.0) {(a)};' + END)
figB = lambda L: wavefig(L, [(yP, 'very thick')], 1.6, 4, 0.05, 1, xt=4, yt=1, c=0.36, xlab=r'$t$ / s').replace(END, r'\node[font=\bfseries] at (-0.9,2.0) {(b)};' + END)
mc(TM, 3,
   r'圖 (a) 顯示一列橫波在 $t=0$ 時的位移–距離關係線圖，P 是介質中的粒子。圖 (b) 顯示 P 的位移–時間關係線圖。該波的傳播方向及波速是',
   r'Figure (a) shows the displacement–distance graph of a transverse wave at $t=0$. P is a particle in the medium. Figure (b) shows the displacement–time graph of P. What are the direction of travel and the speed of the wave?',
   (r'向左，%s %s' % (sf(vv, 2), UV), r'to the left, %s %s' % (sf(vv, 2), UV)),
   [((r'向右，%s %s' % (sf(vv, 2), UV), r'to the right, %s %s' % (sf(vv, 2), UV)), r'方向錯：若波向右傳播，P 在 $t=0$ 後會向上運動', r'wrong direction: if the wave travelled to the right, P would move up after $t=0$'),
    ((r'向左，%s %s' % (sf(T / lam, 2), UV), r'to the left, %s %s' % (sf(T / lam, 2), UV)), r'誤用 $v=\dfrac{T}{\lambda}$', r'$v=\dfrac{T}{\lambda}$ is wrongly used'),
    ((r'向右，%s %s' % (sf(T / lam, 2), UV), r'to the right, %s %s' % (sf(T / lam, 2), UV)), r'方向錯，並誤用 $v=\dfrac{T}{\lambda}$', r'wrong direction, and $v=\dfrac{T}{\lambda}$ is wrongly used')],
   r'由圖 (b)，P 在 $t=0$ 後向下運動，$T=0.8$ s。在圖 (a) 中，P 右面的粒子位移為負；P 要向下，波形須向左移，所以波向左傳播。由圖 (a)，$\lambda=1.2$ m，$v=\dfrac{\lambda}{T}=\dfrac{1.2}{0.8}=%s$ %s。' % (sf(vv, 2), UV),
   r'From figure (b), P moves down after $t=0$ and $T=0.8$ s. In figure (a) the particles just to the right of P have negative displacement; for P to move down the waveform must move to the left, so the wave travels to the left. From figure (a), $\lambda=1.2$ m, so $v=\dfrac{\lambda}{T}=\dfrac{1.2}{0.8}=%s$ %s.' % (sf(vv, 2), UV),
   fig={'fig_zh': two('zh', figA('zh'), figB('zh')), 'fig_en': two('en', figA('en'), figB('en'))})

# T12 中：粒子在一個周期內的平均速率
fq, A, lam = 4.0, 5, 1.2
avs = 4 * A / 100 * fq
mc(TM, 2,
   r'一列頻率為 4.0 Hz、振幅為 5.0 cm、波長為 1.2 m 的橫波沿繩傳播。繩上一個粒子在一個周期內的平均速率是多少？',
   r'A transverse wave of frequency 4.0 Hz, amplitude 5.0 cm and wavelength 1.2 m travels along a rope. What is the average speed of a particle of the rope over one period?',
   sf(avs, 2) + ' ' + UV,
   [(sf(fq * lam, 2) + ' ' + UV, r'這是波速，不是粒子的速率', r'this is the wave speed, not the speed of a particle'),
    (sf(avs / 2, 2) + ' ' + UV, r'以每周期 $2A$ 計算路程', r'the distance per period is taken as $2A$'),
    ('0', r'這是一個周期內的平均速度（位移為零），不是平均速率', r'this is the average velocity over one period (zero displacement), not the average speed')],
   r'$T=\dfrac{1}{4.0}=0.25$ s；一個周期內路程 $=4A=0.20$ m。平均速率 $=\dfrac{0.20}{0.25}=%s$ %s。' % (sf(avs, 2), UV),
   r'$T=\dfrac{1}{4.0}=0.25$ s; distance in one period $=4A=0.20$ m. Average speed $=\dfrac{0.20}{0.25}=%s$ %s.' % (sf(avs, 2), UV))

# T13 中：位移為正而向上運動
f0 = sinw(3, 1.6, 0)
pts13 = [('P', 0.2), ('Q', 0.6), ('R', 1.0), ('S', 1.4)]
dirs = {k: vel_dir(f0, x, 1) for k, x in pts13}
assert dirs == {'P': -1, 'Q': 1, 'R': 1, 'S': -1}
mc(TM, 2,
   r'一列橫波沿繩向右傳播。下圖顯示某一時刻繩子的波形，P、Q、R 和 S 是繩上的粒子。取向上為正，在這一時刻，哪一粒子的位移為正而且正向上運動？',
   r'A transverse wave travels to the right along a rope. The figure shows the waveform at a certain instant. P, Q, R and S are particles of the rope. Taking upwards as positive, which particle has a positive displacement and is moving upwards at this instant?',
   'Q',
   [('P', r'P 的位移為正，但正向下運動', r'P has a positive displacement but is moving downwards'),
    ('R', r'R 正向上運動，但位移為負', r'R is moving upwards but its displacement is negative'),
    ('S', r'S 的位移為負，並正向下運動', r'S has a negative displacement and is moving downwards')],
   r'把波形向右稍為平移：P 和 S 處位移減小（向下），Q 和 R 處位移增大（向上）。位移為正的是 P 和 Q，所以答案是 Q。',
   r'Shift the waveform slightly to the right: the displacements at P and S decrease (moving down), while those at Q and R increase (moving up). P and Q have positive displacements, so the answer is Q.',
   fig=figs(wavefig, [(f0, 'very thick')], 3.2, 4, 0.1, 1, xt=4, yt=1, pts=pts13, arrow='R', c=0.3),
   fixed=['P', 'Q', 'R', 'S'])

# T14 易：在波谷的粒子
mc(TM, 1,
   r'一列橫波沿繩傳播。在某一時刻，粒子 R 位於波谷。R 在這一時刻的速度和加速度是',
   r'A transverse wave travels along a rope. At a certain instant, particle R is at a trough. What are the velocity and the acceleration of R at this instant?',
   (r'速度為零，加速度向上', r'zero velocity, acceleration upwards'),
   [((r'速度為零，加速度為零', r'zero velocity, zero acceleration'), r'R 瞬時靜止，但加速度最大，並非為零', r'R is momentarily at rest, but its acceleration is maximum, not zero'),
    ((r'速度為零，加速度向下', r'zero velocity, acceleration downwards'), r'加速度指向平衡位置，R 在平衡位置之下，所以向上', r'the acceleration points towards equilibrium, which is above R, so it is upwards'),
    ((r'速度最大，加速度為零', r'maximum velocity, zero acceleration'), r'這是粒子在平衡位置時的情況', r'this describes a particle at its equilibrium position')],
   r'R 在最大位移處，瞬時靜止；加速度指向平衡位置（向上），而且大小最大。',
   r'R is at maximum displacement and momentarily at rest; its acceleration points towards equilibrium (upwards) and has its maximum magnitude.')

# T15 中：向左傳播，Q 在平衡位置之下
f0 = sinw(3, 1.2, 0)
xQ = 1.0
assert f0(xQ) < 0 and vel_dir(f0, xQ, -1) == 1
mc(TM, 2,
   r'一列橫波沿繩向左傳播。下圖顯示某一時刻繩子的波形，Q 是繩上的粒子。在緊接這一時刻之後，Q 的運動方向及其位移的大小如何改變？',
   r'A transverse wave travels to the left along a rope. The figure shows the waveform at a certain instant. Q is a particle of the rope. Immediately after this instant, what are the direction of motion of Q and the change in the magnitude of its displacement?',
   (r'向上，位移的大小減小', r'upwards; the magnitude of displacement decreases'),
   [((r'向下，位移的大小增加', r'downwards; the magnitude of displacement increases'), r'方向錯：這是波向右傳播的情況', r'wrong direction: this would be for a wave travelling to the right'),
    ((r'向上，位移的大小增加', r'upwards; the magnitude of displacement increases'), r'Q 在平衡位置之下，向上即接近平衡位置，位移大小減小', r'Q is below equilibrium, so moving up brings it closer to equilibrium and its displacement decreases in magnitude'),
    ((r'向下，位移的大小減小', r'downwards; the magnitude of displacement decreases'), r'方向和位移變化都錯', r'both the direction and the change of displacement are wrong')],
   r'把波形向左稍為平移，Q 處的曲線升高，所以 Q 向上運動；Q 在平衡位置之下，向上即移向平衡位置，位移的大小減小。',
   r'Shifting the waveform slightly to the left raises the curve at Q, so Q moves upwards; Q is below equilibrium, so moving up brings it towards equilibrium and the magnitude of its displacement decreases.',
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 4, 0.1, 1, xt=3, yt=1, pts=[('Q', xQ, 'below right')], arrow='L', c=0.36))

# T16 難：判斷題：位移 +A/2 向上的粒子
mc(TM, 3,
   r'一列振幅為 $A$、波長為 $\lambda$ 的連續橫波沿繩向右傳播。在某一時刻，繩上粒子 K 的位移為 $+\frac{1}{2}A$，並正向上運動。以下哪些有關這一時刻的陳述是正確的？\\(1) K 的加速度向下。\\(2) K 的速率正在減小。\\(3) 在 K 右面相距 $\frac{1}{2}\lambda$ 的粒子，其位移也是 $+\frac{1}{2}A$。',
   r'A continuous transverse wave of amplitude $A$ and wavelength $\lambda$ travels to the right along a rope. At a certain instant, particle K of the rope has a displacement of $+\frac{1}{2}A$ and is moving upwards. Which of the following statements about this instant is/are correct?\\(1) The acceleration of K is downwards.\\(2) The speed of K is decreasing.\\(3) The particle $\frac{1}{2}\lambda$ to the right of K also has a displacement of $+\frac{1}{2}A$.',
   st('12'),
   [(st('1'), r'漏了 (2)：K 向上離開平衡位置，加速度與速度方向相反，正在減速', r'(2) is also correct: K moves up away from equilibrium with its acceleration opposite to its velocity, so it slows down'),
    (st('13'), r'(3) 錯：相距 $\frac{1}{2}\lambda$ 的兩粒子反相，位移是 $-\frac{1}{2}A$', r'(3) is wrong: particles $\frac{1}{2}\lambda$ apart are in antiphase, so the displacement is $-\frac{1}{2}A$'),
    (st('123'), r'(3) 錯：相距 $\frac{1}{2}\lambda$ 的粒子位移相反', r'(3) is wrong: particles $\frac{1}{2}\lambda$ apart have opposite displacements')],
   r'K 在平衡位置之上，加速度指向平衡位置（向下）；K 向上運動，速度與加速度反向，所以減速。相距 $\frac{1}{2}\lambda$ 的粒子反相，位移為 $-\frac{1}{2}A$。',
   r'K is above equilibrium, so its acceleration points towards equilibrium (downwards); K moves up with velocity opposite to acceleration, so it slows down. A particle $\frac{1}{2}\lambda$ away is in antiphase, with displacement $-\frac{1}{2}A$.')

# T17 難：梯形脈衝（判斷題）
pk17 = [(0.4, 0), (0.6, 2), (1.0, 2), (1.4, 0)]
p17 = poly(pk17)
assert vel_dir(p17, 1.2, 1) == 1 and vel_dir(p17, 0.8, 1) == 0 and vel_dir(p17, 0.5, 1) == -1
mc(TM, 3,
   r'一個梯形脈衝沿繩向右移動。下圖顯示某一時刻繩子的形狀，X、Y 和 Z 是繩上的粒子。以下哪些有關這一時刻的陳述是正確的？\\(1) X 正向上運動。\\(2) Y 是靜止的。\\(3) Z 正向下運動。',
   r'A trapezium-shaped pulse travels to the right along a rope. The figure shows the shape of the rope at a certain instant. X, Y and Z are particles of the rope. Which of the following statements about this instant is/are correct?\\(1) X is moving upwards.\\(2) Y is at rest.\\(3) Z is moving downwards.',
   st('123'),
   [(st('13'), r'漏了 (2)：脈衝平頂部分稍為平移後高度不變，Y 此刻不動', r'(2) is also correct: shifting the flat top slightly does not change the height at Y, so Y is not moving now'),
    (st('12'), r'漏了 (3)：Z 在脈衝後面，正回落', r'(3) is also correct: Z is on the rear side and is falling'),
    (st('1'), r'(2)、(3) 都正確', r'(2) and (3) are also correct')],
   r'把脈衝向右稍為平移：X（前面斜邊）處高度增加，向上；Y（平頂）處高度不變，靜止；Z（後面斜邊）處高度減小，向下。',
   r'Shift the pulse slightly to the right: the height at X (front slope) increases, so X moves up; at Y (flat top) it is unchanged, so Y is at rest; at Z (rear slope) it decreases, so Z moves down.',
   fig=figs(wavefig, [(p17, 'very thick')], 1.8, 3, 0.1, 1, xt=2, yt=1, pts=[('X', 1.2, 'above right'), ('Y', 0.8), ('Z', 0.5, 'above left')], arrow='R', c=0.42, kinks=[0.4, 0.6, 1.0, 1.4]))


# =====================================================================
# SQ：一段時間後的波形（later）
# =====================================================================
def _lst(xs):
    return '、'.join(fm(x) for x in xs), ', '.join(fm(x) for x in xs)


def desc(f, x0, x1, unit='m'):
    """描述波形：(中, 英)。"""
    c, t = crests(f, x0, x1), troughs(f, x0, x1)
    cz, ce = _lst(c)
    tz, te = _lst(t)
    y0 = f(x0)
    z = r'波峰位於 $x=$ %s %s，波谷位於 $x=$ %s %s；$x=%s$ 處位移為 $%s$ cm' % (cz, unit, tz, unit, fm(x0), fm(round(y0, 6)) if abs(y0) > 1e-9 else '0')
    e = r'crests at $x=$ %s %s, troughs at $x=$ %s %s; displacement at $x=%s$ is $%s$ cm' % (ce, unit, te, unit, fm(x0), fm(round(y0, 6)) if abs(y0) > 1e-9 else '0')
    return z, e


DRAW = ('（在圖上作答）', '(Answer on the figure.)')

# SQ-L1 易
lam, A, fq = 0.8, 4, 2.5
f0 = sinw(A, lam, 0)
v = fq * lam
f1 = shift(f0, lam / 4)
dz, de = desc(f1, 0, 1.6)
sq(LT, 1,
   r'一列頻率為 2.5 Hz 的橫波沿一條長繩向右傳播。下圖顯示 $t=0$ 時繩子的波形。',
   r'A transverse wave of frequency 2.5 Hz travels to the right along a long rope. The figure shows the waveform of the rope at $t=0$.',
   [P(2, 2, r'寫出該波的波長和振幅。', r'Write down the wavelength and the amplitude of the wave.',
      r'波長 $=0.8$ m \quad 1A\\振幅 $=4$ cm \quad 1A', r'Wavelength $=0.8$ m \quad 1A\\Amplitude $=4$ cm \quad 1A', '1A+1A'),
    P(2, 2, r'求波速。', r'Find the wave speed.',
      r'$v=f\lambda=(2.5)(0.8)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 2), UV), r'$v=f\lambda=(2.5)(0.8)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 2), UV), '1M+1A'),
    P(2, 0, r'在圖上畫出 $t=0.1$ s 時繩子的波形。' + DRAW[0], r'On the figure, draw the waveform of the rope at $t=0.1$ s. ' + DRAW[1],
      r'$T=0.4$ s，0.1 s $=\frac{1}{4}T$，波形向右移 $\frac{1}{4}\lambda=0.2$ m \quad 1M\\正確的正弦波形（振幅 4 cm）：%s \quad 1A' % dz,
      r'$T=0.4$ s, 0.1 s $=\frac{1}{4}T$, the waveform moves $\frac{1}{4}\lambda=0.2$ m to the right \quad 1M\\Correct sinusoidal waveform (amplitude 4 cm): %s \quad 1A' % de, '1M+1A')],
   fig=figs(wavefig, [(f0, 'very thick')], 1.6, 5, 0.1, 1, xt=2, yt=1, arrow='R', c=0.42))

# SQ-L2 中
lam, A, v = 1.2, 2, 0.60
f0 = sinw(A, lam, 0)
T = lam / v
t = 1.5
f1 = shift(f0, -v * t)
xP = 0.6
yP = f1(xP)
assert abs(yP - 2) < 1e-9 and vel_dir(f0, xP, -1) == -1
dz, de = desc(f1, 0, 2.4)
sq(LT, 2,
   r'一列橫波以 0.60 %s 沿繩向左傳播。下圖顯示 $t=0$ 時繩子的波形，P 是繩上 $x=0.6$ m 處的粒子。' % UV,
   r'A transverse wave travels to the left along a rope at 0.60 %s. The figure shows the waveform of the rope at $t=0$. P is the particle at $x=0.6$ m.' % UV,
   [P(2, 2, r'求該波的周期。', r'Find the period of the wave.',
      r'$\lambda=1.2$ m \quad 1A\\$T=\dfrac{\lambda}{v}=\dfrac{1.2}{0.60}=%s$ s \quad 1A' % sf(T, 2),
      r'$\lambda=1.2$ m \quad 1A\\$T=\dfrac{\lambda}{v}=\dfrac{1.2}{0.60}=%s$ s \quad 1A' % sf(T, 2), '1A+1A'),
    P(2, 0, r'在圖上畫出 $t=1.5$ s 時繩子的波形。' + DRAW[0], r'On the figure, draw the waveform of the rope at $t=1.5$ s. ' + DRAW[1],
      r'1.5 s $=\frac{3}{4}T$，波形向左移 $\frac{3}{4}\lambda=0.9$ m（即等同向右移 0.3 m） \quad 1M\\%s \quad 1A' % dz,
      r'1.5 s $=\frac{3}{4}T$, the waveform moves $\frac{3}{4}\lambda=0.9$ m to the left (same as 0.3 m to the right) \quad 1M\\%s \quad 1A' % de, '1M+1A'),
    P(2, 3, r'求 P 在 $t=1.5$ s 時的位移，以及 P 由 $t=0$ 至 $t=1.5$ s 行經的路程。', r'Find the displacement of P at $t=1.5$ s and the distance travelled by P from $t=0$ to $t=1.5$ s.',
      r'位移 $=+2$ cm（P 在波峰） \quad 1A\\路程 $=3A=6$ cm \quad 1A', r'Displacement $=+2$ cm (P at a crest) \quad 1A\\Distance $=3A=6$ cm \quad 1A', '1A+1A')],
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 3, 0.1, 1, xt=3, yt=1, pts=[('P', xP)], arrow='L', c=0.36))

# SQ-L3 中：三角形脈衝
pk = [(0.2, 0), (0.4, 2), (0.8, 0)]
p0 = poly(pk)
v, xR = 0.25, 2.0
t1 = 2.0
ts, te_ = (xR - 0.8) / v, (xR - 0.2) / v
sq(LT, 2,
   r'一個脈衝以 0.25 %s 沿繩向右移動。下圖顯示 $t=0$ 時繩子的形狀，R 是繩上 $x=2.0$ m 處的粒子。' % UV,
   r'A pulse travels to the right along a rope at 0.25 %s. The figure shows the shape of the rope at $t=0$. R is the particle at $x=2.0$ m.' % UV,
   [P(2, 0, r'在圖上畫出 $t=2.0$ s 時繩子的形狀。' + DRAW[0], r'On the figure, draw the shape of the rope at $t=2.0$ s. ' + DRAW[1],
      r'脈衝向右移 $vt=0.5$ m \quad 1M\\形狀不變：由 $x=0.7$ m 開始，在 $x=0.9$ m 達最高點 2 cm，在 $x=1.3$ m 回到零 \quad 1A',
      r'The pulse moves $vt=0.5$ m to the right \quad 1M\\Same shape: starting at $x=0.7$ m, peak of 2 cm at $x=0.9$ m, back to zero at $x=1.3$ m \quad 1A', '1M+1A'),
    P(2, 3, r'求 R 開始運動及停止運動的時刻。', r'Find the times at which R starts moving and stops moving.',
      r'開始：$t=\dfrac{2.0-0.8}{0.25}=%s$ s \quad 1A\\停止：$t=\dfrac{2.0-0.2}{0.25}=%s$ s \quad 1A' % (sf(ts, 2), sf(te_, 2)),
      r'Starts: $t=\dfrac{2.0-0.8}{0.25}=%s$ s \quad 1A\\Stops: $t=\dfrac{2.0-0.2}{0.25}=%s$ s \quad 1A' % (sf(ts, 2), sf(te_, 2)), '1A+1A'),
    P(2, 3, r'描述脈衝經過時 R 的運動，並求 R 行經的總路程。', r'Describe the motion of R as the pulse passes, and find the total distance travelled by R.',
      r'R 先向上升到 2 cm，再回落到平衡位置（不會沿繩移動） \quad 1A\\路程 $=2+2=4$ cm \quad 1A',
      r'R first rises to 2 cm and then falls back to equilibrium (it does not move along the rope) \quad 1A\\Distance $=2+2=4$ cm \quad 1A', '1A+1A')],
   fig=figs(wavefig, [(p0, 'very thick')], 2.4, 3, 0.1, 1, xt=4, yt=1, pts=[('R', xR, 'above')], arrow='R', c=0.36, kinks=[0.2, 0.4, 0.8]))

# SQ-L4 難：由靜止開始的繩
fq, v, A = 2.0, 0.8, 3
lam = v / fq
T = 1 / fq
t1 = 1.0
g = lambda x: A * math.sin(2 * math.pi * (t1 - x / v) / T) if 0 <= x <= v * t1 else 0.0
cz, ce = _lst(crests(g, 0, 0.8))
tz, te = _lst(troughs(g, 0, 0.8))
xY = 0.5
tY = xY / v
nY = (t1 - tY) / T
assert abs(nY - 0.75) < 1e-9
sq(LT, 3,
   r'一條長繩原本靜止並水平拉直。在 $t=0$ 時，一名學生開始以 2.0 Hz 上下抖動繩的左端（$x=0$），該端首先\textbf{向上}運動，振幅為 3 cm。所產生的波以 0.80 %s 向右傳播。' % UV,
   r'A long rope is initially at rest and stretched horizontally. At $t=0$, a student starts to move the left end ($x=0$) of the rope up and down at 2.0 Hz. The end first moves \textbf{upwards} with an amplitude of 3 cm. The wave produced travels to the right at 0.80 %s.' % UV,
   [P(1, 2, r'求該波的波長。', r'Find the wavelength of the wave.',
      r'$\lambda=\dfrac{v}{f}=\dfrac{0.80}{2.0}=%s$ m \quad 1A' % sf(lam, 2), r'$\lambda=\dfrac{v}{f}=\dfrac{0.80}{2.0}=%s$ m \quad 1A' % sf(lam, 2), '1A'),
    P(3, 0, r'在下圖中畫出 $t=1.0$ s 時繩子由 $x=0$ 至 $x=1.2$ m 的形狀。' + DRAW[0],
      r'In the figure below, sketch the shape of the rope from $x=0$ to $x=1.2$ m at $t=1.0$ s. ' + DRAW[1],
      r'波的前端在 $x=vt=0.8$ m，$x>0.8$ m 的繩子仍是直的 \quad 1A\\0 至 0.8 m 內有 2 個完整的波，振幅 3 cm \quad 1A\\前端左面的位移為正（與波源起初一樣向上）：波峰位於 $x=$ %s m，波谷位於 $x=$ %s m \quad 1A' % (cz, tz),
      r'The front is at $x=vt=0.8$ m; the rope beyond $x=0.8$ m is still straight \quad 1A\\Two complete waves between 0 and 0.8 m, amplitude 3 cm \quad 1A\\Displacement just behind the front is positive (moving up first like the source): crests at $x=$ %s m, troughs at $x=$ %s m \quad 1A' % (ce, te),
      '1A+1A+1A', fig_zh=wavefig('zh', [], 1.2, 4, 0.05, 1, xt=4, yt=1, c=0.36), fig_en=wavefig('en', [], 1.2, 4, 0.05, 1, xt=4, yt=1, c=0.36)),
    P(3, 4, r'Y 是繩上 $x=0.5$ m 處的粒子。求 Y 開始振動的時刻，以及 Y 由 $t=0$ 至 $t=1.0$ s 行經的路程。',
      r'Y is the particle of the rope at $x=0.5$ m. Find the time at which Y starts to vibrate, and the distance travelled by Y from $t=0$ to $t=1.0$ s.',
      r'$t=\dfrac{0.5}{0.80}=%s$ s \quad 1A\\Y 振動了 $1.0-%s=%s$ s $=\frac{3}{4}T$ \quad 1M\\路程 $=3A=9$ cm \quad 1A' % (sf(tY, 3), sf(tY, 3), sf(t1 - tY, 3)),
      r'$t=\dfrac{0.5}{0.80}=%s$ s \quad 1A\\Y vibrates for $1.0-%s=%s$ s $=\frac{3}{4}T$ \quad 1M\\Distance $=3A=9$ cm \quad 1A' % (sf(tY, 3), sf(tY, 3), sf(t1 - tY, 3)), '1A+1M+1A')])

# SQ-L5 中：兩時刻的波形
lam, A, dt = 0.8, 3, 0.5
f0 = sinw(A, lam, math.pi / 2)
f1 = shift(f0, lam / 4)
v = (lam / 4) / dt
T = lam / v
sq(LT, 2,
   r'一列橫波向右傳播。下圖的實線顯示 $t=0$ 時的波形，虛線顯示 $t=0.50$ s 時的波形。已知 0.50 s 短於一個周期。K 是介質中 $x=0$ 處的粒子。',
   r'A transverse wave travels to the right. In the figure, the solid line shows the waveform at $t=0$ and the dashed line shows the waveform at $t=0.50$ s. It is known that 0.50 s is shorter than one period. K is the particle in the medium at $x=0$.',
   [P(1, 1, r'寫出該波的波長。', r'Write down the wavelength of the wave.', r'$\lambda=0.8$ m \quad 1A', r'$\lambda=0.8$ m \quad 1A', '1A'),
    P(3, 4, r'求波速及周期。', r'Find the wave speed and the period.',
      r'波形向右移了 0.2 m（波峰由 $x=0$ 移到 $x=0.2$ m） \quad 1M\\$v=\dfrac{0.2}{0.50}=%s$ %s \quad 1A\\$T=\dfrac{\lambda}{v}=\dfrac{0.8}{%s}=%s$ s \quad 1A' % (sf(v, 2), UV, sf(v, 2), sf(T, 2)),
      r'The waveform has moved 0.2 m to the right (crest from $x=0$ to $x=0.2$ m) \quad 1M\\$v=\dfrac{0.2}{0.50}=%s$ %s \quad 1A\\$T=\dfrac{\lambda}{v}=\dfrac{0.8}{%s}=%s$ s \quad 1A' % (sf(v, 2), UV, sf(v, 2), sf(T, 2)), '1M+1A+1A'),
    P(2, 3, r'求 K 由 $t=0$ 至 $t=5.0$ s 行經的路程。', r'Find the distance travelled by K from $t=0$ to $t=5.0$ s.',
      r'$\dfrac{5.0}{%s}=2.5$ 個周期 \quad 1M\\路程 $=2.5\times4\times3=30$ cm \quad 1A' % sf(T, 2),
      r'$\dfrac{5.0}{%s}=2.5$ periods \quad 1M\\Distance $=2.5\times4\times3=30$ cm \quad 1A' % sf(T, 2), '1M+1A')],
   fig=figs(wavefig, [(f0, 'very thick'), (f1, 'thick,dashed')], 1.6, 4, 0.1, 1, xt=2, yt=1, pts=[('K', 0.0, 'above right')], arrow='R', c=0.42))

# SQ-L6 易：人浪
Ls, v, h = 300, 15, 0.6
sq(LT, 1,
   r'在一個運動場，觀眾玩「人浪」：每名觀眾輪流站起再坐下，頭部上升 0.6 m 後回到原本高度。人浪以 15 %s 沿一條長 300 m 的看台傳播。' % UV,
   r'In a stadium, spectators make a ‘Mexican wave’: each spectator in turn stands up and sits down again, so that the head rises 0.6 m and then returns to its original height. The wave travels at 15 %s along a stand 300 m long.' % UV,
   [P(2, 2, r'求人浪由看台一端傳到另一端所需的時間。', r'Find the time taken for the wave to travel from one end of the stand to the other.',
      r'$t=\dfrac{300}{15}$ \quad 1M\\$=20$ s \quad 1A', r'$t=\dfrac{300}{15}$ \quad 1M\\$=20$ s \quad 1A', '1M+1A'),
    P(1, 2, r'人浪經過一名觀眾時，該觀眾的頭部行經的總路程是多少？', r'As the wave passes a spectator, what is the total distance travelled by the spectator’s head?',
      r'$0.6+0.6=1.2$ m \quad 1A', r'$0.6+0.6=1.2$ m \quad 1A', '1A'),
    P(2, 3, r'沒有觀眾離開座位，為何仍可說「人浪」沿看台傳播？', r'No spectator leaves his or her seat. Why can we still say that the ‘wave’ travels along the stand?',
      r'各觀眾只在原位上下運動（介質不隨波移動） \quad 1\\移動的是「站起」這個擾動／波形（及能量），由一名觀眾依次傳給下一名 \quad 1',
      r'Each spectator only moves up and down at his or her own place (the medium does not travel) \quad 1\\What travels is the disturbance / pattern of standing up (and energy), passed from one spectator to the next \quad 1', '1+1')])

# SQ-L7 中：軟木塞的位移–時間圖
T, A, lam = 1.6, 4, 2.4
yc = lambda tt: A * math.sin(2 * math.pi * tt / T)
v = lam / T
n6 = 6.0 / T
assert abs(n6 - 3.75) < 1e-9
sq(LT, 2,
   r'水波在湖面上傳播，波長為 2.4 m。下圖顯示湖面上一個軟木塞的位移–時間關係線圖（向上為正）。',
   r'Water waves of wavelength 2.4 m travel across a lake. The figure shows the displacement–time graph of a cork floating on the lake (upwards positive).',
   [P(2, 2, r'寫出水波的振幅和周期。', r'Write down the amplitude and the period of the water waves.',
      r'振幅 $=4$ cm \quad 1A\\周期 $=1.6$ s \quad 1A', r'Amplitude $=4$ cm \quad 1A\\Period $=1.6$ s \quad 1A', '1A+1A'),
    P(2, 2, r'求水波的波速。', r'Find the speed of the water waves.',
      r'$v=\dfrac{\lambda}{T}=\dfrac{2.4}{1.6}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 2), UV), r'$v=\dfrac{\lambda}{T}=\dfrac{2.4}{1.6}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 2), UV), '1M+1A'),
    P(2, 3, r'求軟木塞由 $t=0$ 至 $t=6.0$ s 行經的路程。', r'Find the distance travelled by the cork from $t=0$ to $t=6.0$ s.',
      r'$\dfrac{6.0}{1.6}=3.75$ 個周期 \quad 1M\\路程 $=3.75\times4\times4=60$ cm \quad 1A', r'$\dfrac{6.0}{1.6}=3.75$ periods \quad 1M\\Distance $=3.75\times4\times4=60$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'在這 6.0 s 內，水波的波形移動了 9.0 m，但軟木塞沒有隨波漂走。解釋原因。', r'In these 6.0 s the waveform moves 9.0 m, but the cork is not carried away by the waves. Explain why.',
      r'波只傳遞能量，水（及軟木塞）只在平衡位置附近上下振動 \quad 1', r'A wave transfers energy only; the water (and the cork) just vibrates up and down about its equilibrium position \quad 1', '1')],
   fig=figs(wavefig, [(yc, 'very thick')], 4.0, 5, 0.2, 1, xt=4, yt=1, c=0.36, xlab=r'$t$ / s'))

# SQ-L8 中：P、Q 誰先到波峰
lam, A, v = 1.6, 3, 0.4
f0 = sinw(A, lam, 0)
xP, xQ = 0.8, 1.0
tP, tQ = (xP - 0.4) / v, (xQ - 0.4) / v
t2 = 2.0
yQ = shift(f0, v * t2)(xQ)
sq(LT, 2,
   r'一列橫波以 0.40 %s 沿繩向右傳播。下圖顯示 $t=0$ 時繩子的波形，P 和 Q 是繩上的粒子。' % UV,
   r'A transverse wave travels to the right along a rope at 0.40 %s. The figure shows the waveform of the rope at $t=0$. P and Q are particles of the rope.' % UV,
   [P(3, 4, r'P 和 Q 哪一粒子較早到達波峰？求該粒子到達波峰的時刻。', r'Which particle, P or Q, reaches a crest first? Find the time at which it does so.',
      r'P 左面的波峰（$x=0.4$ m）較近 P，所以 P 先到達 \quad 1A\\波峰要移 $0.8-0.4=0.4$ m \quad 1M\\$t=\dfrac{0.4}{0.40}=%s$ s \quad 1A' % sf(tP, 2),
      r'The crest on the left at $x=0.4$ m is closer to P, so P reaches a crest first \quad 1A\\The crest must move $0.8-0.4=0.4$ m \quad 1M\\$t=\dfrac{0.4}{0.40}=%s$ s \quad 1A' % sf(tP, 2), '1A+1M+1A'),
    P(2, 3, r'求 Q 在 $t=2.0$ s 時的位移。', r'Find the displacement of Q at $t=2.0$ s.',
      r'波形移了 $0.8$ m $=\frac{1}{2}\lambda$（即經過 $\frac{1}{2}T$），Q 的位移與現時相反 \quad 1M\\位移 $=+%s$ cm \quad 1A' % sf(yQ, 2),
      r'The waveform moves $0.8$ m $=\frac{1}{2}\lambda$ (i.e. $\frac{1}{2}T$), so the displacement of Q is reversed \quad 1M\\Displacement $=+%s$ cm \quad 1A' % sf(yQ, 2), '1M+1A')],
   fig=figs(wavefig, [(f0, 'very thick')], 3.2, 4, 0.1, 1, xt=4, yt=1, pts=[('P', xP), ('Q', xQ, 'below left')], arrow='R', c=0.3))

# SQ-L9 難：粒子路程與波形移動距離的比較
A, lam, fq, tt = 5, 40, 2, 3.0
dw = fq * lam / 100 * tt
dp = fq * tt * 4 * A / 100
sq(LT, 3,
   r'一列振幅為 $A$、波長為 $\lambda$ 的連續橫波沿繩傳播。',
   r'A continuous transverse wave of amplitude $A$ and wavelength $\lambda$ travels along a rope.',
   [P(2, 3, r'證明在任何整數個周期內，繩上一個粒子行經的路程與波形移動的距離之比為 $\dfrac{4A}{\lambda}$。', r'Show that, over any whole number of periods, the ratio of the distance travelled by a particle of the rope to the distance moved by the waveform is $\dfrac{4A}{\lambda}$.',
      r'$n$ 個周期內粒子路程 $=n(4A)$ \quad 1\\波形移動 $=n\lambda$，比 $=\dfrac{4nA}{n\lambda}=\dfrac{4A}{\lambda}$ \quad 1',
      r'In $n$ periods the particle travels $n(4A)$ \quad 1\\The waveform moves $n\lambda$, ratio $=\dfrac{4nA}{n\lambda}=\dfrac{4A}{\lambda}$ \quad 1', '1+1'),
    P(2, 3, r'若 $A=5$ cm、$\lambda=40$ cm、頻率為 2 Hz，求在 3.0 s 內波形移動的距離及粒子行經的路程。', r'If $A=5$ cm, $\lambda=40$ cm and the frequency is 2 Hz, find the distance moved by the waveform and the distance travelled by a particle in 3.0 s.',
      r'波形：$v=f\lambda=0.8$ %s，$d=(0.8)(3.0)=%s$ m \quad 1A\\粒子：$ft=6$ 個周期，路程 $=6\times4\times5=120$ cm $=%s$ m \quad 1A' % (UV, sf(dw, 2), sf(dp, 2)),
      r'Waveform: $v=f\lambda=0.8$ %s, $d=(0.8)(3.0)=%s$ m \quad 1A\\Particle: $ft=6$ periods, distance $=6\times4\times5=120$ cm $=%s$ m \quad 1A' % (UV, sf(dw, 2), sf(dp, 2)), '1A+1A'),
    P(2, 3, r'一名學生說：「粒子行經的路程一定比波形移動的距離短。」這說法是否正確？解釋你的答案。', r'A student says, ‘The distance travelled by a particle must be shorter than the distance moved by the waveform.’ Is this statement correct? Explain your answer.',
      r'不正確 \quad 1\\比值 $\dfrac{4A}{\lambda}$ 可以大於 1：若 $A>\dfrac{\lambda}{4}$（例如 $A=5$ cm、$\lambda=12$ cm），粒子的路程便較長 \quad 1',
      r'Not correct \quad 1\\The ratio $\dfrac{4A}{\lambda}$ can exceed 1: if $A>\dfrac{\lambda}{4}$ (e.g. $A=5$ cm, $\lambda=12$ cm) the particle travels farther \quad 1', '1+1')])

# SQ-L10 易
lam, A, T = 1.2, 3, 0.8
f0 = sinw(A, lam, 0)
t = 0.6
f1 = shift(f0, lam * t / T)
dz, de = desc(f1, 0, 2.4)
xP = 0.3
sq(LT, 1,
   r'一列周期為 0.80 s 的橫波沿繩向右傳播。下圖顯示 $t=0$ 時繩子的波形，P 是繩上位於波峰的粒子。',
   r'A transverse wave of period 0.80 s travels to the right along a rope. The figure shows the waveform of the rope at $t=0$. P is a particle of the rope at a crest.',
   [P(2, 2, r'寫出該波的波長和振幅。', r'Write down the wavelength and the amplitude of the wave.',
      r'波長 $=1.2$ m \quad 1A\\振幅 $=3$ cm \quad 1A', r'Wavelength $=1.2$ m \quad 1A\\Amplitude $=3$ cm \quad 1A', '1A+1A'),
    P(2, 0, r'在圖上畫出 $t=0.60$ s 時繩子的波形。' + DRAW[0], r'On the figure, draw the waveform of the rope at $t=0.60$ s. ' + DRAW[1],
      r'0.60 s $=\frac{3}{4}T$，波形向右移 $\frac{3}{4}\lambda=0.9$ m \quad 1M\\%s \quad 1A' % dz,
      r'0.60 s $=\frac{3}{4}T$, the waveform moves $\frac{3}{4}\lambda=0.9$ m to the right \quad 1M\\%s \quad 1A' % de, '1M+1A'),
    P(1, 1, r'寫出 P 在 $t=0.60$ s 時的位移。', r'Write down the displacement of P at $t=0.60$ s.',
      r'0（P 在平衡位置） \quad 1A', r'0 (P is at its equilibrium position) \quad 1A', '1A')],
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 4, 0.1, 1, xt=3, yt=1, pts=[('P', xP)], arrow='R', c=0.36))
assert abs(f1(xP)) < 1e-9

# SQ-L11 中：只需平移 0.75 m
fq, lam, A = 2.5, 1.0, 2
v = fq * lam
f0 = sinw(A, lam, math.pi)          # x=0 處向下斜
t = 1.1
d_ = v * t
f1 = shift(f0, -d_)
dz, de = desc(f1, 0, 2.0)
y0 = f1(0)
sq(LT, 2,
   r'一列頻率為 2.5 Hz 的連續橫波沿繩向左傳播。下圖顯示 $t=0$ 時繩子的波形。',
   r'A continuous transverse wave of frequency 2.5 Hz travels to the left along a rope. The figure shows the waveform of the rope at $t=0$.',
   [P(1, 2, r'求波速。', r'Find the wave speed.', r'$v=f\lambda=(2.5)(1.0)=%s$ %s \quad 1A' % (sf(v, 2), UV), r'$v=f\lambda=(2.5)(1.0)=%s$ %s \quad 1A' % (sf(v, 2), UV), '1A'),
    P(2, 3, r'在 $t=1.1$ s 時，波形已移動了 2.75 m。解釋為何只需把原本的波形向左移 0.75 m，便可得到 $t=1.1$ s 時的波形。',
      r'At $t=1.1$ s the waveform has moved 2.75 m. Explain why moving the original waveform only 0.75 m to the left gives the waveform at $t=1.1$ s.',
      r'波形每移動一個波長（1.0 m）便與原本完全相同 \quad 1\\$2.75=2\lambda+0.75$ m，所以只需移 0.75 m \quad 1',
      r'Each time the waveform moves one wavelength (1.0 m) it looks exactly the same \quad 1\\$2.75=2\lambda+0.75$ m, so a shift of 0.75 m is enough \quad 1', '1+1'),
    P(2, 0, r'在圖上畫出 $t=1.1$ s 時繩子的波形。' + DRAW[0], r'On the figure, draw the waveform of the rope at $t=1.1$ s. ' + DRAW[1],
      r'向左移 0.75 m（等同向右移 0.25 m） \quad 1M\\%s \quad 1A' % dz, r'Moved 0.75 m to the left (same as 0.25 m to the right) \quad 1M\\%s \quad 1A' % de, '1M+1A'),
    P(1, 1, r'寫出繩上 $x=0$ 處的粒子在 $t=1.1$ s 時的位移。', r'Write down the displacement of the particle at $x=0$ at $t=1.1$ s.',
      r'$+%s$ cm \quad 1A' % fm(round(y0, 6)), r'$+%s$ cm \quad 1A' % fm(round(y0, 6)), '1A')],
   fig=figs(wavefig, [(f0, 'very thick')], 2.0, 3, 0.125, 1, xt=2, yt=1, arrow='L', c=0.4))
assert abs(y0 - 2) < 1e-9

# SQ-L12 中：向左移動的脈衝
pk = [(1.0, 0), (1.2, 2), (1.8, 0)]
p0 = poly(pk)
v, t = 0.4, 1.5
xJ, xK, xL = 1.1, 1.5, 0.4
assert vel_dir(p0, xJ, -1) == 1 and vel_dir(p0, xK, -1) == -1
sq(LT, 2,
   r'一個脈衝以 0.40 %s 沿繩向左移動。下圖顯示 $t=0$ 時繩子的形狀，J、K 和 L 是繩上的粒子。' % UV,
   r'A pulse travels to the left along a rope at 0.40 %s. The figure shows the shape of the rope at $t=0$. J, K and L are particles of the rope.' % UV,
   [P(2, 0, r'在圖上畫出 $t=1.5$ s 時繩子的形狀。' + DRAW[0], r'On the figure, draw the shape of the rope at $t=1.5$ s. ' + DRAW[1],
      r'脈衝向左移 $vt=0.6$ m \quad 1M\\形狀不變：由 $x=0.4$ m 開始，在 $x=0.6$ m 達最高點 2 cm，在 $x=1.2$ m 回到零 \quad 1A',
      r'The pulse moves $vt=0.6$ m to the left \quad 1M\\Same shape: starting at $x=0.4$ m, peak of 2 cm at $x=0.6$ m, back to zero at $x=1.2$ m \quad 1A', '1M+1A'),
    P(2, 2, r'在 $t=0$ 時，J 和 K 各向哪個方向運動？', r'At $t=0$, in which direction is each of J and K moving?',
      r'J：向上 \quad 1A\\K：向下 \quad 1A', r'J: upwards \quad 1A\\K: downwards \quad 1A', '1A+1A'),
    P(2, 3, r'求 L 開始運動的時刻，以及整個脈衝經過 L 期間 L 行經的路程。', r'Find the time at which L starts to move, and the distance travelled by L while the whole pulse passes it.',
      r'$t=\dfrac{1.0-0.4}{0.40}=%s$ s \quad 1A\\路程 $=2\times2=4$ cm \quad 1A' % sf(0.6 / v, 2),
      r'$t=\dfrac{1.0-0.4}{0.40}=%s$ s \quad 1A\\Distance $=2\times2=4$ cm \quad 1A' % sf(0.6 / v, 2), '1A+1A')],
   fig=figs(wavefig, [(p0, 'very thick')], 2.4, 3, 0.1, 1, xt=4, yt=1, pts=[('J', xJ, 'above left'), ('K', xK, 'above right'), ('L', xL, 'above')], arrow='L', c=0.36, kinks=[1.0, 1.2, 1.8]))

# SQ-L13 難：位移–距離圖及 O 的位移–時間圖
lam, A, T = 0.6, 2, 0.4
f0 = sinw(A, lam, 0)            # O (x=0) 在平衡位置
yO = lambda tt: A * math.sin(2 * math.pi * tt / T)   # O 首先向上
assert vel_dir(f0, 0.0, -1) == 1       # 向左時 O 向上
v = lam / T
t3 = 0.1
f3 = shift(f0, -v * t3)
dz, de = desc(f3, 0, 1.2)
figA = lambda L: wavefig(L, [(f0, 'very thick')], 1.2, 3, 0.05, 1, xt=4, yt=1, pts=[('O', 0.0, 'below right')], c=0.36).replace(END, r'\node[font=\bfseries] at (-1.0,1.6) {(a)};' + END)
figB = lambda L: wavefig(L, [(yO, 'very thick')], 0.8, 3, 0.05, 1, xt=2, yt=1, c=0.36, xlab=r'$t$ / s').replace(END, r'\node[font=\bfseries] at (-1.0,1.6) {(b)};' + END)
sq(LT, 3,
   r'圖 (a) 顯示一列沿繩傳播的橫波在 $t=0$ 時的位移–距離關係線圖，O 是繩上 $x=0$ 處的粒子。圖 (b) 顯示 O 的位移–時間關係線圖。',
   r'Figure (a) shows the displacement–distance graph of a transverse wave travelling along a rope at $t=0$. O is the particle of the rope at $x=0$. Figure (b) shows the displacement–time graph of O.',
   [P(2, 2, r'寫出該波的波長和周期。', r'Write down the wavelength and the period of the wave.',
      r'$\lambda=0.6$ m \quad 1A\\$T=0.4$ s \quad 1A', r'$\lambda=0.6$ m \quad 1A\\$T=0.4$ s \quad 1A', '1A+1A'),
    P(3, 4, r'求波速，並判斷波的傳播方向。解釋你的答案。', r'Find the wave speed and determine the direction of travel of the wave. Explain your answer.',
      r'$v=\dfrac{\lambda}{T}=\dfrac{0.6}{0.4}=%s$ %s \quad 1A\\由圖 (b)，O 在 $t=0$ 後向上運動 \quad 1\\圖 (a) 中 O 右面的粒子位移為正，波形須向左移 O 才會上升，所以波向左傳播 \quad 1' % (sf(v, 2), UV),
      r'$v=\dfrac{\lambda}{T}=\dfrac{0.6}{0.4}=%s$ %s \quad 1A\\From figure (b), O moves upwards after $t=0$ \quad 1\\In figure (a) the particles just to the right of O have positive displacement; O rises only if the waveform moves to the left, so the wave travels to the left \quad 1' % (sf(v, 2), UV), '1A+1+1'),
    P(2, 0, r'在圖 (a) 上畫出 $t=0.1$ s 時的波形。' + DRAW[0], r'On figure (a), draw the waveform at $t=0.1$ s. ' + DRAW[1],
      r'0.1 s $=\frac{1}{4}T$，波形向左移 $\frac{1}{4}\lambda=0.15$ m \quad 1M\\%s \quad 1A' % dz,
      r'0.1 s $=\frac{1}{4}T$, the waveform moves $\frac{1}{4}\lambda=0.15$ m to the left \quad 1M\\%s \quad 1A' % de, '1M+1A')],
   fig={'fig_zh': figA('zh') + r'\par\medskip ' + figB('zh'), 'fig_en': figA('en') + r'\par\medskip ' + figB('en')})

# SQ-L14 中：實驗（量度繩上波速）
sq(LT, 2,
   r'一名學生想量度一條長繩上橫波的波速。他有一條長繩、一把米尺（或在地上貼好的刻度膠紙）及一部可逐格播放的手機攝錄機。他用手持續上下抖動繩的一端。',
   r'A student wants to measure the speed of a transverse wave on a long rope. He has a long rope, a metre rule (or a scale marked with tape on the floor) and a mobile phone camera that can play videos frame by frame. He keeps moving one end of the rope up and down by hand.',
   [P(3, 5, r'描述如何利用上述器材量度波速。', r'Describe how the wave speed can be measured with the above apparatus.',
      r'把繩子放在刻度旁，拍攝波沿繩移動的片段 \quad 1\\逐格播放，記錄某一個波峰在兩個時刻的位置（由影片的時間或格數求時間間隔 $t$） \quad 1\\波峰移動的距離 $d$，波速 $v=\dfrac{d}{t}$；重複並取平均值 \quad 1',
      r'Lay the rope beside the scale and video the wave moving along the rope \quad 1\\Play frame by frame and record the positions of one particular crest at two instants (time interval $t$ from the video time or frame count) \quad 1\\With $d$ the distance moved by the crest, $v=\dfrac{d}{t}$; repeat and take the average \quad 1', '1+1+1'),
    P(2, 3, r'另一名學生在繩上綁了一條絲帶，打算追蹤絲帶的移動來量度波速。解釋為何這方法不可行。', r'Another student ties a ribbon to the rope and plans to measure the wave speed by tracking the movement of the ribbon. Explain why this method does not work.',
      r'絲帶隨繩上該點只作上下振動，不會沿繩移動 \quad 1\\波速是波形（如波峰）移動的速率，要追蹤的是波峰而不是繩上某一點 \quad 1',
      r'The ribbon only moves up and down with that point of the rope; it does not move along the rope \quad 1\\The wave speed is the speed of the waveform (e.g. a crest), so a crest, not a point of the rope, must be tracked \quad 1', '1+1')])

# SQ-L15 易：海浪與浮標（文字）
dcr, T, H = 12, 4.0, 1.2
v = dcr / T
sq(LT, 1,
   r'海面上相鄰兩個波峰相距 12 m。一個浮標隨海浪上下振動，每 4.0 s 完成一次振動，最高點與最低點相距 1.2 m。',
   r'Adjacent crests of sea waves are 12 m apart. A buoy moves up and down with the waves, completing one oscillation every 4.0 s. Its highest and lowest points are 1.2 m apart.',
   [P(2, 2, r'求海浪的波速。', r'Find the speed of the sea waves.',
      r'$v=\dfrac{\lambda}{T}=\dfrac{12}{4.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 2), UV), r'$v=\dfrac{\lambda}{T}=\dfrac{12}{4.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 2), UV), '1M+1A'),
    P(2, 3, r'求在 1 分鐘內海浪波形移動的距離，以及浮標行經的路程。', r'Find the distance moved by the waveform of the sea waves and the distance travelled by the buoy in 1 minute.',
      r'波形：$(3.0)(60)=%s$ m \quad 1A\\浮標：$\dfrac{60}{4.0}=15$ 次振動，$15\times4\times0.6=%s$ m \quad 1A' % (fm(v * 60), fm(15 * 4 * 0.6)),
      r'Waveform: $(3.0)(60)=%s$ m \quad 1A\\Buoy: $\dfrac{60}{4.0}=15$ oscillations, $15\times4\times0.6=%s$ m \quad 1A' % (fm(v * 60), fm(15 * 4 * 0.6)), '1A+1A')])

# SQ-L16 中：向左，T/2 波形、T/4 時靜止的粒子、路程
lam, A, T = 0.8, 2, 0.2
f0 = sinw(A, lam, math.pi / 2)        # 波峰在 x = 0
ptsS = [('A', 0.2), ('B', 0.4), ('C', 0.6), ('D', 0.8)]
f1 = shift(f0, -lam / 2)
dz, de = desc(f1, 0, 1.6)
# T/4 時瞬時靜止：現時在平衡位置者
rest = [k for k, x in ptsS if abs(shift(f0, -lam / 4)(x)) > A - 1e-9]
assert rest == ['A', 'C']
sq(LT, 2,
   r'一列周期為 0.20 s 的橫波沿繩向左傳播。下圖顯示 $t=0$ 時繩子的波形，A、B、C 和 D 是繩上的粒子。',
   r'A transverse wave of period 0.20 s travels to the left along a rope. The figure shows the waveform of the rope at $t=0$. A, B, C and D are particles of the rope.',
   [P(2, 0, r'在圖上畫出 $t=0.10$ s 時繩子的波形。' + DRAW[0], r'On the figure, draw the waveform of the rope at $t=0.10$ s. ' + DRAW[1],
      r'0.10 s $=\frac{1}{2}T$，波形移 $\frac{1}{2}\lambda=0.4$ m（即上下倒轉） \quad 1M\\%s \quad 1A' % dz,
      r'0.10 s $=\frac{1}{2}T$, the waveform moves $\frac{1}{2}\lambda=0.4$ m (i.e. it is inverted) \quad 1M\\%s \quad 1A' % de, '1M+1A'),
    P(2, 2, r'在 $t=0.05$ s 時，A、B、C 和 D 中哪些粒子瞬時靜止？', r'At $t=0.05$ s, which of the particles A, B, C and D are momentarily at rest?',
      r'A 和 C（現時在平衡位置，$\frac{1}{4}T$ 後到達波峰或波谷） \quad 1A+1A', r'A and C (now at equilibrium, they reach a crest or trough after $\frac{1}{4}T$) \quad 1A+1A', '1A+1A'),
    P(2, 3, r'求 B 由 $t=0$ 至 $t=0.25$ s 行經的路程。', r'Find the distance travelled by B from $t=0$ to $t=0.25$ s.',
      r'$\dfrac{0.25}{0.20}=1.25$ 個周期，B 由波谷出發 \quad 1M\\路程 $=1.25\times4\times2=10$ cm \quad 1A', r'$\dfrac{0.25}{0.20}=1.25$ periods, B starting from a trough \quad 1M\\Distance $=1.25\times4\times2=10$ cm \quad 1A', '1M+1A')],
   fig=figs(wavefig, [(f0, 'very thick')], 1.6, 3, 0.1, 1, xt=2, yt=1, pts=ptsS, arrow='L', c=0.42))

# SQ-L17 難：最長可能周期
lam, A, t1 = 1.2, 3, 0.9
f0 = sinw(A, lam, 0)
f1 = shift(f0, 0.75 * lam)
Tmax = t1 / 0.75
T2 = t1 / 1.75
xP = 0.3
sq(LT, 3,
   r'一列連續橫波向右傳播。下圖的實線顯示 $t=0$ 時的波形，虛線顯示 $t=0.90$ s 時的波形。P 是介質中的粒子。',
   r'A continuous transverse wave travels to the right. In the figure, the solid line shows the waveform at $t=0$ and the dashed line shows the waveform at $t=0.90$ s. P is a particle in the medium.',
   [P(2, 3, r'由圖可知，在 0.90 s 內波形可能移動了 0.9 m。寫出另外兩個可能的距離，並解釋。', r'From the figure, the waveform may have moved 0.9 m in 0.90 s. Write down two other possible distances and explain.',
      r'2.1 m、3.3 m（或其他 $0.9+1.2n$ m） \quad 1A\\波形每再移動一個波長（1.2 m）會得到相同的虛線 \quad 1',
      r'2.1 m, 3.3 m (or any $0.9+1.2n$ m) \quad 1A\\Moving the waveform one more wavelength (1.2 m) gives the same dashed line \quad 1', '1A+1'),
    P(2, 3, r'求該波最長的可能周期。', r'Find the longest possible period of the wave.',
      r'移動 0.9 m $=\frac{3}{4}\lambda$ 時周期最長：$0.90=\frac{3}{4}T$ \quad 1M\\$T=%s$ s \quad 1A' % sf(Tmax, 2),
      r'The period is longest when the shift is 0.9 m $=\frac{3}{4}\lambda$: $0.90=\frac{3}{4}T$ \quad 1M\\$T=%s$ s \quad 1A' % sf(Tmax, 2), '1M+1A'),
    P(2, 2, r'若周期為 (b) 的答案，求 P 由 $t=0$ 至 $t=0.90$ s 行經的路程。', r'If the period is the answer to (b), find the distance travelled by P from $t=0$ to $t=0.90$ s.',
      r'0.90 s $=\frac{3}{4}T$，P 由波峰出發 \quad 1M\\路程 $=3A=9$ cm \quad 1A', r'0.90 s $=\frac{3}{4}T$, P starting from a crest \quad 1M\\Distance $=3A=9$ cm \quad 1A', '1M+1A')],
   fig=figs(wavefig, [(f0, 'very thick'), (f1, 'thick,dashed')], 2.4, 4, 0.1, 1, xt=3, yt=1, pts=[('P', xP)], arrow='R', c=0.36))

# SQ-L18 中：振動器開始振動
fq, v, A, xY, t2 = 5.0, 2.0, 1.5, 3.0, 2.5
tY = xY / v
nn = (t2 - tY) * fq
sq(LT, 1,
   r'在 $t=0$ 時，一個振動器開始以 5.0 Hz 上下振動一條很長的繩的一端，振幅為 1.5 cm。所產生的橫波以 2.0 %s 沿繩傳播。Y 是繩上距離振動器 3.0 m 的一點。' % UV,
   r'At $t=0$, a vibrator starts to move one end of a very long rope up and down at 5.0 Hz with an amplitude of 1.5 cm. The transverse wave produced travels along the rope at 2.0 %s. Y is a point on the rope 3.0 m from the vibrator.' % UV,
   [P(1, 2, r'求波到達 Y 的時刻。', r'Find the time at which the wave reaches Y.',
      r'$t=\dfrac{3.0}{2.0}=%s$ s \quad 1A' % sf(tY, 2), r'$t=\dfrac{3.0}{2.0}=%s$ s \quad 1A' % sf(tY, 2), '1A'),
    P(2, 2, r'到 $t=2.5$ s 時，Y 完成了多少次全振動？', r'By $t=2.5$ s, how many complete oscillations has Y made?',
      r'Y 振動了 $2.5-1.5=1.0$ s \quad 1M\\$(5.0)(1.0)=%s$ 次 \quad 1A' % fm(nn), r'Y has vibrated for $2.5-1.5=1.0$ s \quad 1M\\$(5.0)(1.0)=%s$ oscillations \quad 1A' % fm(nn), '1M+1A'),
    P(2, 3, r'求 Y 到 $t=2.5$ s 時行經的路程，以及此時波的前端與 Y 的距離。', r'Find the distance travelled by Y by $t=2.5$ s, and the distance between the front of the wave and Y at that time.',
      r'路程 $=5\times4\times1.5=%s$ cm \quad 1A\\前端在 $(2.0)(2.5)=5.0$ m，與 Y 相距 2.0 m \quad 1A' % fm(nn * 4 * A),
      r'Distance $=5\times4\times1.5=%s$ cm \quad 1A\\The front is at $(2.0)(2.5)=5.0$ m, i.e. 2.0 m beyond Y \quad 1A' % fm(nn * 4 * A), '1A+1A')])

# SQ-L19 易：P 在波谷
lam, A, T = 0.4, 2.5, 0.5
f0 = sinw(A, lam, 0)
xP = 0.3
assert abs(f0(xP) + A) < 1e-9
sq(LT, 1,
   r'一列周期為 0.50 s 的橫波沿繩向右傳播。下圖顯示 $t=0$ 時繩子的波形，P 是繩上的粒子。',
   r'A transverse wave of period 0.50 s travels to the right along a rope. The figure shows the waveform of the rope at $t=0$. P is a particle of the rope.',
   [P(1, 1, r'寫出該波的振幅。', r'Write down the amplitude of the wave.', r'2.5 cm \quad 1A', r'2.5 cm \quad 1A', '1A'),
    P(2, 3, r'描述 $t=0.50$ s 時繩子的波形，並寫出 P 此時的位置。', r'Describe the waveform of the rope at $t=0.50$ s and state the position of P at that time.',
      r'0.50 s 是一個周期，波形移了一個波長，與 $t=0$ 時的波形完全相同 \quad 1\\P 回到波谷（位移 $-2.5$ cm） \quad 1A',
      r'0.50 s is one period; the waveform has moved one wavelength and is exactly the same as at $t=0$ \quad 1\\P is back at a trough (displacement $-2.5$ cm) \quad 1A', '1+1A'),
    P(2, 2, r'求 P 由 $t=0$ 至 $t=1.0$ s 行經的路程。', r'Find the distance travelled by P from $t=0$ to $t=1.0$ s.',
      r'$\dfrac{1.0}{0.50}=2$ 個周期 \quad 1M\\路程 $=2\times4\times2.5=20$ cm \quad 1A', r'$\dfrac{1.0}{0.50}=2$ periods \quad 1M\\Distance $=2\times4\times2.5=20$ cm \quad 1A', '1M+1A')],
   fig=figs(wavefig, [(f0, 'very thick')], 0.8, 3, 0.05, 1, xt=2, yt=1, pts=[('P', xP)], arrow='R', c=0.42))

# SQ-L20 難：頻率加倍的預測
fq, v, A = 3.0, 1.2, 2
lam = v / fq
sq(LT, 2,
   r'一個振動器在一條長繩上產生頻率為 3.0 Hz、振幅為 2 cm 的橫波，波速為 1.2 %s。之後把振動器的頻率增至 6.0 Hz，振幅及繩的張力不變。' % UV,
   r'A vibrator produces a transverse wave of frequency 3.0 Hz and amplitude 2 cm on a long rope. The wave speed is 1.2 %s. The frequency of the vibrator is then increased to 6.0 Hz, with the amplitude and the tension of the rope unchanged.' % UV,
   [P(2, 2, r'求頻率增加前後的波長。', r'Find the wavelengths before and after the frequency is increased.',
      r'前：$\lambda=\dfrac{1.2}{3.0}=%s$ m \quad 1A\\後：波速由繩決定，不變，$\lambda=\dfrac{1.2}{6.0}=%s$ m \quad 1A' % (sf(lam, 2), sf(v / 6, 2)),
      r'Before: $\lambda=\dfrac{1.2}{3.0}=%s$ m \quad 1A\\After: the wave speed depends on the rope and is unchanged, $\lambda=\dfrac{1.2}{6.0}=%s$ m \quad 1A' % (sf(lam, 2), sf(v / 6, 2)), '1A+1A'),
    P(2, 3, r'預測在 1.0 s 內，頻率增加後 (i) 波形移動的距離，(ii) 繩上一個粒子行經的路程，與頻率增加前比較有何改變。', r'Predict how, after the frequency is increased, (i) the distance moved by the waveform and (ii) the distance travelled by a particle of the rope in 1.0 s compare with those before.',
      r'(i) 不變，都是 1.2 m（波速不變） \quad 1A\\(ii) 加倍：由 $3\times4\times2=24$ cm 增至 $6\times4\times2=48$ cm \quad 1A',
      r'(i) Unchanged, 1.2 m in both cases (same wave speed) \quad 1A\\(ii) Doubled: from $3\times4\times2=24$ cm to $6\times4\times2=48$ cm \quad 1A', '1A+1A'),
    P(1, 2, r'解釋為何 (b)(ii) 的路程會改變而 (b)(i) 的距離不變。', r'Explain why the distance in (b)(ii) changes while that in (b)(i) does not.',
      r'波形移動距離只由波速決定；粒子的路程取決於每秒的振動次數（頻率）及振幅 \quad 1',
      r'The distance moved by the waveform depends only on the wave speed; the distance travelled by a particle depends on the number of oscillations per second (frequency) and the amplitude \quad 1', '1')])


# =====================================================================
# SQ：橫波粒子運動（tmotion）
# =====================================================================
# SQ-T1 易
f0 = sinw(3, 1.6, 0)
ptsT1 = [('A', 0.0), ('B', 0.4), ('C', 0.6), ('D', 0.8), ('E', 1.2)]
dT1 = {k: vel_dir(f0, x, 1) for k, x in ptsT1}
assert dT1 == {'A': -1, 'B': 0, 'C': 1, 'D': 1, 'E': 0}
sq(TM, 1,
   r'一列橫波沿繩向右傳播。下圖顯示某一時刻繩子的波形，A、B、C、D 和 E 是繩上的粒子。',
   r'A transverse wave travels to the right along a rope. The figure shows the waveform of the rope at a certain instant. A, B, C, D and E are particles of the rope.',
   [P(1, 1, r'哪些粒子在這一時刻瞬時靜止？', r'Which particles are momentarily at rest at this instant?',
      r'B 和 E \quad 1A', r'B and E \quad 1A', '1A'),
    P(2, 2, r'哪些粒子在這一時刻正向上運動？', r'Which particles are moving upwards at this instant?',
      r'C 和 D（每個 1A；多答 A 扣 1 分） \quad 1A+1A', r'C and D (1A each; deduct 1 mark if A is included) \quad 1A+1A', '1A+1A'),
    P(1, 1, r'哪些粒子在這一時刻的速率最高？', r'Which particles have the highest speed at this instant?',
      r'A 和 D（在平衡位置） \quad 1A', r'A and D (at equilibrium) \quad 1A', '1A')],
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 4, 0.1, 1, xt=4, yt=1, pts=[('A', 0.0, 'below right')] + ptsT1[1:], arrow='R', c=0.36))

# SQ-T2 中：向左，下一刻方法、加速度、速率
f0 = sinw(4, 2.0, 0)
xP = 1.25
assert f0(xP) < 0 and vel_dir(f0, xP, -1) == -1
sq(TM, 2,
   r'一列橫波沿繩向左傳播。下圖顯示某一時刻繩子的波形，P 是繩上的粒子。',
   r'A transverse wave travels to the left along a rope. The figure shows the waveform of the rope at a certain instant. P is a particle of the rope.',
   [P(2, 3, r'P 在這一時刻正向哪個方向運動？解釋你的答案。', r'In which direction is P moving at this instant? Explain your answer.',
      r'向下 \quad 1A\\把波形向左稍為平移（下一刻的波形），P 處的位移變得更負（或：P 右面的粒子較早振動，位置較低） \quad 1',
      r'Downwards \quad 1A\\Shifting the waveform slightly to the left (the waveform a moment later) makes the displacement at P more negative (or: the particle just to the right of P leads P and is lower) \quad 1', '1A+1'),
    P(1, 1, r'P 在這一時刻的加速度方向是甚麼？', r'What is the direction of the acceleration of P at this instant?',
      r'向上（指向平衡位置） \quad 1A', r'Upwards (towards the equilibrium position) \quad 1A', '1A'),
    P(2, 2, r'P 的速率正在增加還是減小？解釋你的答案。', r'Is the speed of P increasing or decreasing? Explain your answer.',
      r'減小 \quad 1A\\P 正向下離開平衡位置，加速度與速度方向相反 \quad 1', r'Decreasing \quad 1A\\P is moving down away from equilibrium; its acceleration is opposite to its velocity \quad 1', '1A+1')],
   fig=figs(wavefig, [(f0, 'very thick')], 3.0, 5, 0.125, 1, xt=4, yt=1, pts=[('P', xP, 'below left')], arrow='L', c=0.32))

# SQ-T3 中：Q 的位移–時間圖推出波形
T, A, lam = 0.8, 2, 0.6
yQ = lambda tt: A * math.sin(2 * math.pi * tt / T)
v = lam / T
w0 = lambda x: yQ(-x / v)           # 向右傳播，t=0 的波形
cz, ce = _lst(crests(w0, 0, 0.6))
tz, te = _lst(troughs(w0, 0, 0.6))
sq(TM, 2,
   r'一列波長為 0.60 m 的橫波沿繩向右傳播。下圖顯示繩上 $x=0$ 處的粒子 Q 的位移–時間關係線圖。',
   r'A transverse wave of wavelength 0.60 m travels to the right along a rope. The figure shows the displacement–time graph of particle Q of the rope at $x=0$.',
   [P(2, 2, r'求該波的周期和波速。', r'Find the period and the speed of the wave.',
      r'$T=0.8$ s \quad 1A\\$v=\dfrac{0.60}{0.8}=%s$ %s \quad 1A' % (sf(v, 2), UV), r'$T=0.8$ s \quad 1A\\$v=\dfrac{0.60}{0.8}=%s$ %s \quad 1A' % (sf(v, 2), UV), '1A+1A'),
    P(1, 1, r'Q 在 $t=0.3$ s 時正向哪個方向運動？', r'In which direction is Q moving at $t=0.3$ s?',
      r'向下（線圖斜率為負） \quad 1A', r'Downwards (negative slope of the graph) \quad 1A', '1A'),
    P(2, 3, r'描述 $t=0$ 時繩子由 $x=0$ 至 $x=0.60$ m 的波形。', r'Describe the waveform of the rope from $x=0$ to $x=0.60$ m at $t=0$.',
      r'$t=0$ 時 Q 在平衡位置並將向上運動；波向右傳播，所以 Q 右面的粒子（較遲振動）位移為負 \quad 1\\一個完整的波：波谷位於 $x=$ %s m，波峰位於 $x=$ %s m，振幅 2 cm \quad 1A' % (tz, cz),
      r'At $t=0$ Q is at equilibrium about to move up; the wave travels to the right, so the particles just to the right of Q (which lag behind) have negative displacement \quad 1\\One complete wave: trough at $x=$ %s m, crest at $x=$ %s m, amplitude 2 cm \quad 1A' % (te, ce), '1+1A')],
   fig=figs(wavefig, [(yQ, 'very thick')], 1.6, 3, 0.1, 1, xt=2, yt=1, c=0.42, xlab=r'$t$ / s'))

# SQ-T4 難：梯形脈衝經過 M
pk = [(0.2, 0), (0.4, 3), (0.8, 3), (1.4, 0)]
p0 = poly(pk)
v, xM = 0.2, 2.0
t_a = (xM - 1.4) / v       # 開始上升
t_b = (xM - 0.8) / v       # 到達頂
t_c = (xM - 0.4) / v       # 開始下降
t_d = (xM - 0.2) / v       # 回到零
sq(TM, 3,
   r'一個脈衝以 0.20 %s 沿繩向右移動。下圖顯示 $t=0$ 時繩子的形狀，M 是繩上 $x=2.0$ m 處的粒子。' % UV,
   r'A pulse travels to the right along a rope at 0.20 %s. The figure shows the shape of the rope at $t=0$. M is the particle of the rope at $x=2.0$ m.' % UV,
   [P(2, 3, r'描述脈衝經過時 M 的運動。', r'Describe the motion of M as the pulse passes.',
      r'M 先以勻速率上升至 3 cm，在最高處靜止一段時間 \quad 1\\然後以較快的勻速率回落到平衡位置；M 不會沿繩移動 \quad 1',
      r'M first rises at a steady speed to 3 cm and stays at rest at the top for a while \quad 1\\It then falls back to equilibrium at a higher steady speed; M does not move along the rope \quad 1', '1+1'),
    P(3, 0, r'在下圖中畫出 M 由 $t=0$ 至 $t=10$ s 的位移–時間關係線圖。' + DRAW[0],
      r'In the figure below, sketch the displacement–time graph of M from $t=0$ to $t=10$ s. ' + DRAW[1],
      r'$t=0$ 至 %s s：位移為 0；%s s 至 %s s：由 0 直線上升至 3 cm \quad 1A\\%s s 至 %s s：保持 3 cm \quad 1A\\%s s 至 %s s：直線下降至 0，之後保持 0 \quad 1A' % (fm(t_a), fm(t_a), fm(t_b), fm(t_b), fm(t_c), fm(t_c), fm(t_d)),
      r'$t=0$ to %s s: zero; %s s to %s s: rises linearly from 0 to 3 cm \quad 1A\\%s s to %s s: stays at 3 cm \quad 1A\\%s s to %s s: falls linearly to 0, then stays at 0 \quad 1A' % (fm(t_a), fm(t_a), fm(t_b), fm(t_b), fm(t_c), fm(t_c), fm(t_d)),
      '1A+1A+1A', fig_zh=wavefig('zh', [], 10, 4, 0.5, 1, xt=4, yt=1, c=0.3, xlab=r'$t$ / s'), fig_en=wavefig('en', [], 10, 4, 0.5, 1, xt=4, yt=1, c=0.3, xlab=r'$t$ / s'))],
   fig=figs(wavefig, [(p0, 'very thick')], 2.4, 4, 0.1, 1, xt=4, yt=1, pts=[('M', xM, 'above')], arrow='R', c=0.36, kinks=[0.2, 0.4, 0.8, 1.4]))

# SQ-T5 中：波峰與平衡位置粒子的速度及加速度
f0 = sinw(2, 1.2, 0)
assert vel_dir(f0, 0.6, 1) == 1
sq(TM, 2,
   r'一列橫波沿繩向右傳播。下圖顯示某一時刻繩子的波形，S 位於波峰，U 位於平衡位置。',
   r'A transverse wave travels to the right along a rope. The figure shows the waveform of the rope at a certain instant. S is at a crest and U is at its equilibrium position.',
   [P(2, 2, r'寫出 S 在這一時刻的速度及加速度方向。', r'State the velocity of S and the direction of its acceleration at this instant.',
      r'速度為零 \quad 1A\\加速度向下 \quad 1A', r'Zero velocity \quad 1A\\Acceleration downwards \quad 1A', '1A+1A'),
    P(2, 2, r'寫出 U 在這一時刻的運動方向，並指出它的速率是否最高。', r'State the direction of motion of U at this instant, and whether its speed is the highest.',
      r'向上 \quad 1A\\是，平衡位置上的粒子速率最高 \quad 1A', r'Upwards \quad 1A\\Yes, a particle at equilibrium has the highest speed \quad 1A', '1A+1A'),
    P(1, 2, r'解釋為何粒子由波峰移向平衡位置時速率增加。', r'Explain why the speed of a particle increases as it moves from a crest towards its equilibrium position.',
      r'加速度指向平衡位置，與速度方向相同，所以粒子加速 \quad 1', r'The acceleration points towards equilibrium, in the same direction as the velocity, so the particle speeds up \quad 1', '1')],
   fig=figs(wavefig, [(f0, 'very thick')], 2.4, 3, 0.1, 1, xt=3, yt=1, pts=[('S', 0.3), ('U', 0.6)], arrow='R', c=0.36))

# SQ-T6 易：水面上的樹葉
f0 = sinw(1.5, 4.0, 0)
xL = 6.0
assert vel_dir(f0, xL, 1) == 1
sq(TM, 1,
   r'水波向右傳向岸邊。下圖顯示某一時刻水面的剖面（位移–距離關係線圖），一塊樹葉 L 浮在水面上。',
   r'Water waves travel to the right towards the shore. The figure shows a cross-section of the water surface (displacement–distance graph) at a certain instant. A leaf L floats on the water surface.',
   [P(1, 1, r'L 在這一時刻正向哪個方向運動？', r'In which direction is L moving at this instant?', r'向上 \quad 1A', r'Upwards \quad 1A', '1A'),
    P(1, 1, r'經過半個周期後，L 在哪裏？', r'Where is L after half a period?', r'在原本位置（$x=6$ m），仍在平衡位置，但向下運動 \quad 1A', r'At its original position ($x=6$ m), again at equilibrium but moving downwards \quad 1A', '1A'),
    P(2, 3, r'一名學生以為樹葉最終會被水波帶到岸邊。解釋為何這想法不正確（不計風和水流）。', r'A student thinks the leaf will eventually be carried to the shore by the water waves. Explain why this idea is incorrect (neglecting wind and water currents).',
      r'水波是傳遞能量的波，水粒子只在平衡位置附近上下振動 \quad 1\\樹葉隨水面上下振動，沒有沿傳播方向的淨位移 \quad 1',
      r'Water waves transfer energy; the water particles only vibrate up and down about their equilibrium positions \quad 1\\The leaf moves up and down with the surface and has no net displacement along the direction of travel \quad 1', '1+1')],
   fig=figs(wavefig, [(f0, 'very thick')], 12, 2, 0.5, 0.5, xt=4, yt=1, pts=[('L', xL, 'above right')], arrow='R', c=0.36, ylab=r'$y$ / m'))

# SQ-T7 中：人浪（向左）
hump = poly([(3.0, 0), (4.5, 1.0), (6.0, 0)])
pts7 = [('F', 3.5), ('G', 4.5), ('H', 5.5), ('I', 7.0)]
assert vel_dir(hump, 3.5, -1) == 1 and vel_dir(hump, 5.5, -1) == -1
vv, wd = 10, 3.0
sq(TM, 2,
   r'運動場上的觀眾玩「人浪」，人浪沿看台向左傳播。下圖顯示某一時刻觀眾頭部升高的高度 $h$ 與沿看台距離 $x$ 的關係，F、G、H 和 I 是四名觀眾。',
   r'Spectators in a stadium make a ‘Mexican wave’ that travels to the left along the stand. The figure shows how the height $h$ by which the spectators’ heads are raised varies with the distance $x$ along the stand at a certain instant. F, G, H and I are four spectators.',
   [P(1, 1, r'哪一名觀眾正在站起來？', r'Which spectator is standing up?', r'F \quad 1A', r'F \quad 1A', '1A'),
    P(1, 1, r'哪一名觀眾正在坐下？', r'Which spectator is sitting down?', r'H \quad 1A', r'H \quad 1A', '1A'),
    P(1, 1, r'哪一名觀眾的頭部瞬時靜止在最高處？', r'Which spectator’s head is momentarily at rest at its highest point?', r'G \quad 1A', r'G \quad 1A', '1A'),
    P(2, 2, r'若人浪以 10 %s 傳播，求每名觀眾離開座位的時間。' % UV, r'If the wave travels at 10 %s, find the time for which each spectator is off the seat.' % UV,
      r'人浪闊 $6.0-3.0=3.0$ m \quad 1M\\$t=\dfrac{3.0}{10}=%s$ s \quad 1A' % sf(wd / vv, 2), r'The wave is $6.0-3.0=3.0$ m wide \quad 1M\\$t=\dfrac{3.0}{10}=%s$ s \quad 1A' % sf(wd / vv, 2), '1M+1A')],
   fig=figs(wavefig, [(hump, 'very thick')], 8.0, 1.25, 0.5, 0.25, xt=2, yt=2, pts=[('F', 3.5, 'above left'), ('G', 4.5), ('H', 5.5, 'above right'), ('I', 7.0)], arrow='L', c=0.36, ylab=r'$h$ / m', kinks=[3.0, 4.5, 6.0], half=True))

# SQ-T8 難：短時間後的波形判斷方向
lam, A = 0.8, 3
f0 = sinw(A, lam, 0)
f1 = shift(f0, -0.1)
xP, xQ = 0.4, 0.6
assert vel_dir(f0, xP, -1) == -1 and vel_dir(f0, xQ, -1) == 0
v = 0.1 / 0.05
sq(TM, 3,
   r'下圖的實線顯示一列橫波在 $t=0$ 時的波形，虛線顯示 $t=0.05$ s 時的波形。在這 0.05 s 內，波形移動的距離少於 $\frac{1}{4}\lambda$。P 和 Q 是介質中的粒子。',
   r'In the figure, the solid line shows the waveform of a transverse wave at $t=0$ and the dashed line shows the waveform at $t=0.05$ s. In these 0.05 s the waveform moves less than $\frac{1}{4}\lambda$. P and Q are particles in the medium.',
   [P(2, 2, r'該波向哪一方向傳播？解釋你的答案。', r'In which direction does the wave travel? Explain your answer.',
      r'向左 \quad 1A\\移動少於 $\frac{1}{4}\lambda$，虛線的波峰在實線波峰左面 0.1 m（例如由 $x=0.2$ m 移到 $x=0.1$ m） \quad 1',
      r'To the left \quad 1A\\The shift is less than $\frac{1}{4}\lambda$; each dashed crest is 0.1 m to the left of a solid crest (e.g. from $x=0.2$ m to $x=0.1$ m) \quad 1', '1A+1'),
    P(2, 2, r'在 $t=0$ 時，P 和 Q 各自的運動情況是怎樣的？', r'At $t=0$, describe the motion of each of P and Q.',
      r'P 向下運動（速率最高） \quad 1A\\Q 在波谷，瞬時靜止 \quad 1A', r'P is moving downwards (with the highest speed) \quad 1A\\Q is at a trough and momentarily at rest \quad 1A', '1A+1A'),
    P(2, 3, r'求波速及頻率。', r'Find the wave speed and the frequency.',
      r'$v=\dfrac{0.1}{0.05}=%s$ %s \quad 1A\\$f=\dfrac{v}{\lambda}=\dfrac{%s}{0.8}=%s$ Hz \quad 1A' % (sf(v, 2), UV, sf(v, 2), sf(v / lam, 2)),
      r'$v=\dfrac{0.1}{0.05}=%s$ %s \quad 1A\\$f=\dfrac{v}{\lambda}=\dfrac{%s}{0.8}=%s$ Hz \quad 1A' % (sf(v, 2), UV, sf(v, 2), sf(v / lam, 2)), '1A+1A')],
   fig=figs(wavefig, [(f0, 'very thick'), (f1, 'thick,dashed')], 1.6, 4, 0.05, 1, xt=4, yt=1, pts=[('P', xP, 'above right'), ('Q', xQ, 'below right')], c=0.36))

# SQ-T9 中：粒子平均速率與波速
fq, A, lam = 5, 2, 0.6
vw = fq * lam
av = 4 * A / 100 * fq
sq(TM, 2,
   r'一列頻率為 5 Hz、振幅為 2 cm、波長為 0.60 m 的橫波沿繩傳播。',
   r'A transverse wave of frequency 5 Hz, amplitude 2 cm and wavelength 0.60 m travels along a rope.',
   [P(1, 2, r'求波速。', r'Find the wave speed.', r'$v=f\lambda=(5)(0.60)=%s$ %s \quad 1A' % (sf(vw, 2), UV), r'$v=f\lambda=(5)(0.60)=%s$ %s \quad 1A' % (sf(vw, 2), UV), '1A'),
    P(2, 3, r'求繩上一個粒子在一個周期內的平均速率。', r'Find the average speed of a particle of the rope over one period.',
      r'一個周期內路程 $=4A=0.08$ m，$T=0.2$ s \quad 1M\\平均速率 $=\dfrac{0.08}{0.2}=%s$ %s \quad 1A' % (sf(av, 2), UV),
      r'Distance in one period $=4A=0.08$ m, $T=0.2$ s \quad 1M\\Average speed $=\dfrac{0.08}{0.2}=%s$ %s \quad 1A' % (sf(av, 2), UV), '1M+1A'),
    P(2, 3, r'解釋為何 (a) 和 (b) 的答案不同。', r'Explain why the answers to (a) and (b) are different.',
      r'波速是波形（能量）沿繩傳播的速率，由繩（介質）決定 \quad 1\\粒子只在平衡位置附近上下振動，其速率取決於振幅和頻率 \quad 1',
      r'The wave speed is the speed at which the waveform (energy) travels along the rope, determined by the rope (medium) \quad 1\\A particle only vibrates up and down about its equilibrium position; its speed depends on the amplitude and frequency \quad 1', '1+1')])

# SQ-T10 易：繩上的絲帶
sq(TM, 1,
   r'一名學生在一條水平長繩中間綁上一條細絲帶，然後持續上下抖動繩的一端，使一列橫波沿繩傳播。',
   r'A student ties a small ribbon to the middle of a long horizontal rope and then keeps moving one end of the rope up and down, so that a transverse wave travels along the rope.',
   [P(1, 2, r'描述波經過時絲帶的運動。', r'Describe the motion of the ribbon as the wave passes.',
      r'絲帶在原處上下振動（不沿繩移動） \quad 1A', r'The ribbon vibrates up and down about the same place (it does not move along the rope) \quad 1A', '1A'),
    P(1, 1, r'絲帶的振動方向與波的傳播方向有何關係？', r'How is the direction of vibration of the ribbon related to the direction of travel of the wave?',
      r'互相垂直 \quad 1A', r'Perpendicular to each other \quad 1A', '1A'),
    P(1, 1, r'當絲帶到達最高點時，它的速率是多少？', r'What is the speed of the ribbon when it reaches its highest point?',
      r'零（瞬時靜止） \quad 1A', r'Zero (momentarily at rest) \quad 1A', '1A')])


# =====================================================================
# S：短計算
# =====================================================================
# S-L1 易
fq, lam, t = 12, 0.25, 0.50
v = fq * lam
s(LT, 1, 2, 3,
  r'一列水波的頻率為 12 Hz，波長為 0.25 m。求水波的波形在 0.50 s 內移動的距離。',
  r'A water wave has a frequency of 12 Hz and a wavelength of 0.25 m. Find the distance moved by the waveform in 0.50 s.',
  r'$v=f\lambda=(12)(0.25)=%s$ %s \quad 1M\\$d=vt=(%s)(0.50)=%s$ m \quad 1A' % (fm(v), UV, fm(v), sf(v * t, 2)),
  r'$v=f\lambda=(12)(0.25)=%s$ %s \quad 1M\\$d=vt=(%s)(0.50)=%s$ m \quad 1A' % (fm(v), UV, fm(v), sf(v * t, 2)))

# S-L2 易
T, A, t = 0.8, 1.5, 2.0
s(LT, 1, 2, 3,
  r'一列周期為 0.80 s、振幅為 1.5 cm 的水波經過一個浮標。浮標在 $t=0$ 時位於平衡位置。求浮標由 $t=0$ 至 $t=2.0$ s 行經的路程。',
  r'A water wave of period 0.80 s and amplitude 1.5 cm passes a float. The float is at its equilibrium position at $t=0$. Find the distance travelled by the float from $t=0$ to $t=2.0$ s.',
  r'$\dfrac{2.0}{0.80}=2.5$ 個周期 \quad 1M\\路程 $=2.5\times4\times1.5=%s$ cm \quad 1A' % fm(2.5 * 4 * A),
  r'$\dfrac{2.0}{0.80}=2.5$ periods \quad 1M\\Distance $=2.5\times4\times1.5=%s$ cm \quad 1A' % fm(2.5 * 4 * A))

# S-L3 中
v, fq, A, x1, t = 1.6, 4, 2, 2.4, 2.5
ts = x1 / v
nn = (t - ts) * fq
s(LT, 2, 3, 4,
  r'在 $t=0$ 時，一個振動器開始以 4 Hz 振動一條長繩的一端，產生振幅為 2 cm 的橫波，波速為 1.6 %s。求繩上距離振動器 2.4 m 的粒子由 $t=0$ 至 $t=2.5$ s 行經的路程。' % UV,
  r'At $t=0$, a vibrator starts to vibrate one end of a long rope at 4 Hz, producing a transverse wave of amplitude 2 cm and speed 1.6 %s. Find the distance travelled from $t=0$ to $t=2.5$ s by the particle of the rope 2.4 m from the vibrator.' % UV,
  r'波到達該粒子：$t=\dfrac{2.4}{1.6}=%s$ s \quad 1M\\振動時間 $=2.5-1.5=1.0$ s，即 $(4)(1.0)=%s$ 個周期 \quad 1M\\路程 $=%s\times4\times2=%s$ cm \quad 1A' % (sf(ts, 2), fm(nn), fm(nn), fm(nn * 4 * A)),
  r'The wave reaches the particle at $t=\dfrac{2.4}{1.6}=%s$ s \quad 1M\\It vibrates for $2.5-1.5=1.0$ s, i.e. $(4)(1.0)=%s$ periods \quad 1M\\Distance $=%s\times4\times2=%s$ cm \quad 1A' % (sf(ts, 2), fm(nn), fm(nn), fm(nn * 4 * A)))

# S-L4 中
lam, fq, dPQ = 0.5, 6, 1.8
v = fq * lam
s(LT, 2, 2, 3,
  r'一列波長為 0.50 m、頻率為 6.0 Hz 的橫波沿繩傳播。P 和 Q 是繩上相距 1.8 m 的兩點，波由 P 傳向 Q。某一波峰在 P 處，求這個波峰到達 Q 所需的時間。',
  r'A transverse wave of wavelength 0.50 m and frequency 6.0 Hz travels along a rope. P and Q are two points on the rope 1.8 m apart, and the wave travels from P towards Q. A certain crest is at P. Find the time taken for this crest to reach Q.',
  r'$v=f\lambda=(6.0)(0.50)=%s$ %s \quad 1M\\$t=\dfrac{1.8}{%s}=%s$ s \quad 1A' % (sf(v, 2), UV, sf(v, 2), sf(dPQ / v, 2)),
  r'$v=f\lambda=(6.0)(0.50)=%s$ %s \quad 1M\\$t=\dfrac{1.8}{%s}=%s$ s \quad 1A' % (sf(v, 2), UV, sf(v, 2), sf(dPQ / v, 2)))

# S-L5 中
pth, A, fq = 36, 3, 2.5
nn = pth / (4 * A)
s(LT, 2, 2, 3,
  r'一列頻率為 2.5 Hz、振幅為 3 cm 的連續橫波沿繩傳播。繩上一個粒子要行經 36 cm 的路程需時多少？',
  r'A continuous transverse wave of frequency 2.5 Hz and amplitude 3 cm travels along a rope. How long does it take a particle of the rope to travel a distance of 36 cm?',
  r'周期數 $=\dfrac{36}{4\times3}=%s$ \quad 1M\\$t=%s\times\dfrac{1}{2.5}=%s$ s \quad 1A' % (fm(nn), fm(nn), sf(nn / fq, 2)),
  r'Number of periods $=\dfrac{36}{4\times3}=%s$ \quad 1M\\$t=%s\times\dfrac{1}{2.5}=%s$ s \quad 1A' % (fm(nn), fm(nn), sf(nn / fq, 2)))

# S-L6 難
pth, tt, A, lam = 1.2, 5.0, 6, 0.9
nn = pth * 100 / (4 * A)
T = tt / nn
v = lam / T
s(LT, 3, 3, 4,
  r'一列振幅為 6 cm、波長為 0.90 m 的連續橫波沿繩傳播。繩上一個粒子在 5.0 s 內行經的路程為 1.2 m。求波速。',
  r'A continuous transverse wave of amplitude 6 cm and wavelength 0.90 m travels along a rope. A particle of the rope travels 1.2 m in 5.0 s. Find the wave speed.',
  r'周期數 $=\dfrac{120}{4\times6}=%s$ \quad 1M\\$T=\dfrac{5.0}{%s}=%s$ s \quad 1M\\$v=\dfrac{\lambda}{T}=\dfrac{0.90}{%s}=%s$ %s \quad 1A' % (fm(nn), fm(nn), sf(T, 2), sf(T, 2), sf(v, 2), UV),
  r'Number of periods $=\dfrac{120}{4\times6}=%s$ \quad 1M\\$T=\dfrac{5.0}{%s}=%s$ s \quad 1M\\$v=\dfrac{\lambda}{T}=\dfrac{0.90}{%s}=%s$ %s \quad 1A' % (fm(nn), fm(nn), sf(T, 2), sf(T, 2), sf(v, 2), UV))

# S-L7 中
w, h, v = 0.45, 3, 0.15
s(LT, 2, 2, 3,
  r'一個闊 0.45 m、高 3 cm 的脈衝以 0.15 %s 沿繩移動。求整個脈衝經過繩上某一點期間，該點的粒子 (i) 運動了多久，(ii) 行經的路程。' % UV,
  r'A pulse 0.45 m wide and 3 cm high travels along a rope at 0.15 %s. While the whole pulse passes a certain point of the rope, find for the particle at that point (i) how long it is in motion and (ii) the distance it travels.' % UV,
  r'(i) $t=\dfrac{0.45}{0.15}=%s$ s \quad 1A\\(ii) 路程 $=3+3=6$ cm \quad 1A' % sf(w / v, 2),
  r'(i) $t=\dfrac{0.45}{0.15}=%s$ s \quad 1A\\(ii) Distance $=3+3=6$ cm \quad 1A' % sf(w / v, 2))

# S-L8 易
T, t, lam = 0.8, 2.6, 1.6
r_ = t / T
s(LT, 1, 2, 3,
  r'一列周期為 0.80 s、波長為 1.6 m 的連續橫波向右傳播。要由 $t=0$ 的波形畫出 $t=2.6$ s 時的波形，最少只需把原本的波形向右平移多少？',
  r'A continuous transverse wave of period 0.80 s and wavelength 1.6 m travels to the right. To obtain the waveform at $t=2.6$ s from that at $t=0$, what is the smallest distance by which the original waveform needs to be moved to the right?',
  r'$\dfrac{2.6}{0.80}=3.25$，即 $3T+\frac{1}{4}T$ \quad 1M\\只需右移 $\frac{1}{4}\lambda=%s$ m \quad 1A' % sf(lam / 4, 2),
  r'$\dfrac{2.6}{0.80}=3.25$, i.e. $3T+\frac{1}{4}T$ \quad 1M\\Move only $\frac{1}{4}\lambda=%s$ m to the right \quad 1A' % sf(lam / 4, 2))
assert abs(r_ - 3.25) < 1e-9

# S-L9 中（有圖）
lam, A, v = 1.2, 3, 0.3
f0 = sinw(A, lam, 0)
xR, t = 0.9, 1.0
g = shift(f0, v * t)
assert abs(g(xR)) < 1e-9 and vel_dir(g, xR, 1) == 1
s(LT, 2, 2, 3,
  r'一列橫波以 0.30 %s 沿繩向右傳播。下圖顯示 $t=0$ 時繩子的波形，R 是繩上 $x=0.9$ m 處的粒子。寫出 R 在 $t=1.0$ s 時的位移及運動方向。' % UV,
  r'A transverse wave travels to the right along a rope at 0.30 %s. The figure shows the waveform of the rope at $t=0$. R is the particle at $x=0.9$ m. State the displacement and the direction of motion of R at $t=1.0$ s.' % UV,
  r'波形右移 $vt=0.3$ m $=\frac{1}{4}\lambda$，R 由波谷回到平衡位置：位移 $=0$ \quad 1A\\正向上運動 \quad 1A',
  r'The waveform moves $vt=0.3$ m $=\frac{1}{4}\lambda$ to the right; R goes from a trough back to equilibrium: displacement $=0$ \quad 1A\\Moving upwards \quad 1A',
  fig=figs(wavefig, [(f0, 'very thick')], 2.4, 4, 0.1, 1, xt=3, yt=1, pts=[('R', xR)], arrow='R', c=0.36))

# S-L10 難
T, tt = 0.25, 1.0
times = [T / 4 + k * T / 2 for k in range(40) if T / 4 + k * T / 2 <= tt + 1e-12]
s(LT, 3, 2, 3,
  r'一列周期為 0.25 s 的橫波沿繩傳播。在 $t=0$ 時，繩上粒子 W 位於平衡位置。由 $t=0$ 至 $t=1.0$ s，W 瞬時靜止多少次？',
  r'A transverse wave of period 0.25 s travels along a rope. At $t=0$, particle W of the rope is at its equilibrium position. How many times is W momentarily at rest from $t=0$ to $t=1.0$ s?',
  r'W 在波峰或波谷時瞬時靜止，每半個周期一次，首次在 $\frac{1}{4}T=0.0625$ s \quad 1M\\$1.0$ s $=4T$，共 %d 次 \quad 1A' % len(times),
  r'W is momentarily at rest at a crest or trough, once every half period, first at $\frac{1}{4}T=0.0625$ s \quad 1M\\$1.0$ s $=4T$, so %d times \quad 1A' % len(times))
assert len(times) == 8

# S-L11 中
v, dd, H = 20, 50, 0.5
s(LT, 2, 2, 3,
  r'「人浪」以 20 %s 沿看台傳播，每名觀眾站起時頭部上升 0.5 m。兩名觀眾沿看台相距 50 m。求人浪由第一名觀眾傳到第二名觀眾所需的時間，以及在這段時間內第一名觀眾頭部行經的路程（假設人浪只經過他一次）。' % UV,
  r'A ‘Mexican wave’ travels along a stand at 20 %s; each spectator’s head rises 0.5 m on standing up. Two spectators are 50 m apart along the stand. Find the time taken for the wave to travel from the first spectator to the second, and the distance travelled by the head of the first spectator during this time (assume the wave passes him only once).' % UV,
  r'$t=\dfrac{50}{20}=%s$ s \quad 1A\\頭部只上下各移動 0.5 m，路程 $=1.0$ m \quad 1A' % sf(dd / v, 2),
  r'$t=\dfrac{50}{20}=%s$ s \quad 1A\\The head only moves up and down 0.5 m each way, distance $=1.0$ m \quad 1A' % sf(dd / v, 2))

# S-L12 易
nos, tt, lam = 15, 20, 2.0
fq = nos / tt
s(LT, 1, 2, 3,
  r'一個魚浮隨水波上下振動，在 20 s 內完成 15 次全振動。水波的波長為 2.0 m。求水波的波速。',
  r'A fishing float moves up and down with water waves and completes 15 oscillations in 20 s. The wavelength of the water waves is 2.0 m. Find the speed of the water waves.',
  r'$f=\dfrac{15}{20}=%s$ Hz \quad 1M\\$v=f\lambda=(%s)(2.0)=%s$ %s \quad 1A' % (sf(fq, 2), sf(fq, 2), sf(fq * lam, 2), UV),
  r'$f=\dfrac{15}{20}=%s$ Hz \quad 1M\\$v=f\lambda=(%s)(2.0)=%s$ %s \quad 1A' % (sf(fq, 2), sf(fq, 2), sf(fq * lam, 2), UV))

# S-L13 難（有圖）
lam, A, dt = 0.8, 2, 0.10
f0 = sinw(A, lam, math.pi / 2)
f1 = shift(f0, 0.2)
fR = 0.2 / dt / lam
fL = 0.6 / dt / lam
s(LT, 3, 3, 4,
  r'下圖的實線顯示一列連續橫波在 $t=0$ 時的波形，虛線顯示 $t=0.10$ s 時的波形。已知 0.10 s 短於一個周期，但不知道波的傳播方向。求該波兩個可能的頻率。',
  r'In the figure, the solid line shows the waveform of a continuous transverse wave at $t=0$ and the dashed line shows the waveform at $t=0.10$ s. It is known that 0.10 s is shorter than one period, but the direction of travel is unknown. Find the two possible frequencies of the wave.',
  r'向右：移 0.2 m $=\frac{1}{4}\lambda$，$T=0.40$ s，$f=%s$ Hz \quad 1M+1A\\向左：移 0.6 m $=\frac{3}{4}\lambda$，$T=%s$ s，$f=%s$ Hz \quad 1A' % (sf(fR, 2), sf(1 / fL, 2), sf(fL, 2)),
  r'To the right: shift 0.2 m $=\frac{1}{4}\lambda$, $T=0.40$ s, $f=%s$ Hz \quad 1M+1A\\To the left: shift 0.6 m $=\frac{3}{4}\lambda$, $T=%s$ s, $f=%s$ Hz \quad 1A' % (sf(fR, 2), sf(1 / fL, 2), sf(fL, 2)),
  fig=figs(wavefig, [(f0, 'very thick'), (f1, 'thick,dashed')], 1.6, 3, 0.1, 1, xt=2, yt=1, c=0.42))

# S-T1 易
A, T = 4, 0.5
avs = 2 * A / 100 / (T / 2)
s(TM, 1, 2, 3,
  r'一列振幅為 4 cm、周期為 0.50 s 的橫波沿繩傳播。繩上一個粒子由波峰運動到波谷，求它在這段時間內的平均速率。',
  r'A transverse wave of amplitude 4 cm and period 0.50 s travels along a rope. A particle of the rope moves from a crest to a trough. Find its average speed during this time.',
  r'路程 $=2A=8$ cm，時間 $=\frac{1}{2}T=0.25$ s \quad 1M\\平均速率 $=\dfrac{0.08}{0.25}=%s$ %s \quad 1A' % (sf(avs, 2), UV),
  r'Distance $=2A=8$ cm, time $=\frac{1}{2}T=0.25$ s \quad 1M\\Average speed $=\dfrac{0.08}{0.25}=%s$ %s \quad 1A' % (sf(avs, 2), UV))

# S-T2 中
fq, A = 20, 0.5
s(TM, 2, 2, 3,
  r'一條弦線上的橫波頻率為 20 Hz，振幅為 0.5 cm。弦線上一個粒子現時位於波峰。求它最少需時多久才到達波谷，以及在此期間行經的路程。',
  r'A transverse wave on a string has a frequency of 20 Hz and an amplitude of 0.5 cm. A particle of the string is now at a crest. Find the shortest time for it to reach a trough, and the distance it travels during this time.',
  r'$t=\frac{1}{2}T=\dfrac{1}{2}\times\dfrac{1}{20}=%s$ s \quad 1A\\路程 $=2A=1.0$ cm \quad 1A' % sf(0.5 / fq, 2),
  r'$t=\frac{1}{2}T=\dfrac{1}{2}\times\dfrac{1}{20}=%s$ s \quad 1A\\Distance $=2A=1.0$ cm \quad 1A' % sf(0.5 / fq, 2))

# S-T3 中
T, A = 0.6, 2
s(TM, 2, 2, 3,
  r'一列周期為 0.60 s、振幅為 2 cm 的橫波沿繩傳播。在 $t=0$ 時，繩上粒子 V 位於平衡位置並向上運動。求 V 首次到達波谷的時刻，以及 V 由 $t=0$ 至該時刻行經的路程。',
  r'A transverse wave of period 0.60 s and amplitude 2 cm travels along a rope. At $t=0$, particle V of the rope is at its equilibrium position and moving upwards. Find the time at which V first reaches a trough, and the distance travelled by V from $t=0$ to that time.',
  r'V 先到波峰再回到平衡位置，然後到波谷：$t=\frac{3}{4}T=%s$ s \quad 1A\\路程 $=3A=6$ cm \quad 1A' % sf(0.75 * T, 2),
  r'V goes to a crest, back to equilibrium and then to a trough: $t=\frac{3}{4}T=%s$ s \quad 1A\\Distance $=3A=6$ cm \quad 1A' % sf(0.75 * T, 2))

# S-T4 中
A, lam = 1.5, 12
s(TM, 2, 2, 3,
  r'一列振幅為 1.5 cm、波長為 12 cm 的連續橫波沿繩傳播。求繩上粒子在一個周期內的平均速率與波速之比。',
  r'A continuous transverse wave of amplitude 1.5 cm and wavelength 12 cm travels along a rope. Find the ratio of the average speed of a particle of the rope over one period to the wave speed.',
  r'比 $=\dfrac{4A/T}{\lambda/T}=\dfrac{4A}{\lambda}$ \quad 1M\\$=\dfrac{4\times1.5}{12}=%s$ \quad 1A' % sf(4 * A / lam, 2),
  r'Ratio $=\dfrac{4A/T}{\lambda/T}=\dfrac{4A}{\lambda}$ \quad 1M\\$=\dfrac{4\times1.5}{12}=%s$ \quad 1A' % sf(4 * A / lam, 2))

# S-T5 難（有圖）
lam, A, v = 1.2, 2, 0.4
f0 = sinw(A, lam, 0)
xP = 0.5
assert vel_dir(f0, xP, 1) == 1
tc = (xP - 0.3) / v
s(TM, 3, 3, 4,
  r'一列橫波以 0.40 %s 沿繩傳播。下圖顯示某一時刻繩子的波形，此時繩上 $x=0.5$ m 處的粒子 P 正向上運動。判斷波的傳播方向，並求 P 下一次瞬時靜止前所經過的時間。' % UV,
  r'A transverse wave travels along a rope at 0.40 %s. The figure shows the waveform of the rope at a certain instant, when particle P at $x=0.5$ m is moving upwards. Determine the direction of travel of the wave, and find the time that passes before P is next momentarily at rest.' % UV,
  r'P 向上，表示 P 左面的波峰正移向 P，波向右傳播 \quad 1A\\P 將在波峰瞬時靜止，波峰須由 $x=0.3$ m 移到 $x=0.5$ m \quad 1M\\$t=\dfrac{0.2}{0.40}=%s$ s \quad 1A' % sf(tc, 2),
  r'P moving up means the crest on its left is approaching P, so the wave travels to the right \quad 1A\\P will next be at rest at a crest, which must move from $x=0.3$ m to $x=0.5$ m \quad 1M\\$t=\dfrac{0.2}{0.40}=%s$ s \quad 1A' % sf(tc, 2),
  fig=figs(wavefig, [(f0, 'very thick')], 1.2, 3, 0.05, 1, xt=2, yt=1, pts=[('P', xP, 'above right')], c=0.42))

# S-T6 易
nos, tt = 30, 1.5
s(TM, 1, 2, 3,
  r'一列橫波沿弦線傳播，弦線上一個粒子在 1.5 s 內完成 30 次全振動。求該波的頻率和周期。',
  r'A transverse wave travels along a string. A particle of the string completes 30 oscillations in 1.5 s. Find the frequency and the period of the wave.',
  r'$f=\dfrac{30}{1.5}=%s$ Hz \quad 1A\\$T=\dfrac{1}{%s}=%s$ s \quad 1A' % (fm(nos / tt), fm(nos / tt), sf(tt / nos, 2)),
  r'$f=\dfrac{30}{1.5}=%s$ Hz \quad 1A\\$T=\dfrac{1}{%s}=%s$ s \quad 1A' % (fm(nos / tt), fm(nos / tt), sf(tt / nos, 2)))

# S-T7 中
npass, tt, lam = 24, 3.0, 0.5
nper = npass / 2
fq = nper / tt
s(TM, 2, 3, 4,
  r'一列波長為 0.50 m 的橫波沿繩傳播。在 $t=0$ 時，繩上粒子 X 位於波峰。由 $t=0$ 至 $t=3.0$ s，X 恰好通過平衡位置 24 次，而在 $t=3.0$ s 時 X 再次位於波峰。求波速。',
  r'A transverse wave of wavelength 0.50 m travels along a rope. At $t=0$, particle X of the rope is at a crest. From $t=0$ to $t=3.0$ s, X passes through its equilibrium position exactly 24 times, and at $t=3.0$ s X is at a crest again. Find the wave speed.',
  r'每個周期通過平衡位置 2 次，共 $\dfrac{24}{2}=12$ 個周期 \quad 1M\\$f=\dfrac{12}{3.0}=%s$ Hz \quad 1A\\$v=f\lambda=(%s)(0.50)=%s$ %s \quad 1A' % (fm(fq), fm(fq), sf(fq * lam, 2), UV),
  r'X passes through equilibrium twice per period, so $\dfrac{24}{2}=12$ periods \quad 1M\\$f=\dfrac{12}{3.0}=%s$ Hz \quad 1A\\$v=f\lambda=(%s)(0.50)=%s$ %s \quad 1A' % (fm(fq), fm(fq), sf(fq * lam, 2), UV))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    tk = Counter((q['topic'], q['kind']) for q in Q)
    assert tk == {('later', 'MC'): 33, ('later', 'SQ'): 20, ('later', 'S'): 13,
                  ('tmotion', 'MC'): 17, ('tmotion', 'SQ'): 10, ('tmotion', 'S'): 7}, tk
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '上題' not in q[k] and '<br>' not in q[k]
    dc = Counter(q['diff'] for q in Q)
    n = len(Q)
    assert 0.25 <= dc[1] / n <= 0.35 and 0.45 <= dc[2] / n <= 0.55 and 0.15 <= dc[3] / n <= 0.25, dc
    return dc, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_selfcheck()
