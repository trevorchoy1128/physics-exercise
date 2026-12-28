# B10 新題 批次 B10-b6：行星與天體比較（planet）＋ 衞星運動（sat）
# 焦點：由衞星數據求中心天體質量及比較行星。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'planet': {'zh': '行星與天體比較', 'en': 'Comparing planets and moons'},
    'sat': {'zh': '衞星運動', 'en': 'Satellite motion'},
}
T = 'planet'
G = 6.67e-11
ME = 5.97e24
RE = 6.37e6
G0 = 9.81
PI = math.pi
DAY = 86400.0
GZ = r'（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）'
GE = r'($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)'
EZ = r'（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$；地球質量 $=5.97\times10^{24}$ kg；地球半徑 $=6.37\times10^{6}$ m）'
EE = r'($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg; radius of the Earth $=6.37\times10^{6}$ m)'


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
    s = '%.*f' % (max(d, 0), v)
    if s.startswith('-'):
        s = '$-$' + s[1:]
    return s


def sci(x, n=3):
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def S(x, n=3):
    """數學模式內的數：大或小用科學記數，否則普通。"""
    if x != 0 and (abs(x) >= 1e5 or abs(x) < 1e-2):
        return sci(x, n)
    return sf(x, n)


def Mrt(r, t):
    return 4 * PI ** 2 * r ** 3 / (G * t ** 2)


U = {'kg': ' kg', 'v': r' m s$^{-1}$', 'a': r' m s$^{-2}$', 'N': ' N', 's': ' s', 'm': ' m', 'h': ' 小時',
     'd': ' 日', 'min': ' 分鐘', 'rho': r' kg m$^{-3}$', 'gN': r' N kg$^{-1}$', 'J': ' J', 'w': r' rad s$^{-1}$', '': ''}
UE = dict(U, h=' hours', d=' days', min=' minutes')


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARW = r'-{Stealth[length=2.2mm]}'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tx(L, zh, en):
    return zh if L == 'zh' else en


def fig_orbit(L, cen=('', ''), sat=('', ''), r='', h='', R='', Rp=0.75, Ro=2.8, ang=35, vel=True):
    """中心天體（灰色圓）及一個圓形軌道上的衞星（不按比例）。cen、sat=(中文, 英文)。"""
    b = PIC
    b += r'\draw[thick,fill=gray!30] (0,0) circle (%.2f);' % Rp
    b += r'\draw[dashed] (0,0) circle (%.2f);' % Ro
    b += r'\fill (0,0) circle (1.2pt);'
    a = math.radians(ang)
    sx, sy = Ro * math.cos(a), Ro * math.sin(a)
    b += r'\draw[fill=black] (%.3f,%.3f) circle (0.11);' % (sx, sy)
    if sat[0]:
        b += r'\node[right,inner sep=4pt] at (%.3f,%.3f) {%s};' % (sx + 0.08, sy - 0.05, tx(L, *sat))
    if vel:
        tvx, tvy = -math.sin(a), math.cos(a)
        b += r'\draw[thick,%s] (%.3f,%.3f) -- ++(%.3f,%.3f);' % (ARW, sx, sy, 0.85 * tvx, 0.85 * tvy)
    if cen[0]:
        if R:
            b += r'\node[above,inner sep=2pt] at (0,0.05) {%s};' % tx(L, *cen)
        else:
            b += r'\node[below,inner sep=2pt] at (0,-0.08) {%s};' % tx(L, *cen)
    if r:
        b += r'\draw (0,0) -- (%.3f,%.3f) node[pos=0.63,sloped,above,inner sep=2pt,font=\footnotesize] {%s};' % (sx * 0.955, sy * 0.955, r)
    if R:
        a3 = math.radians(215)
        c3, s3 = math.cos(a3), math.sin(a3)
        b += r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (%.3f,%.3f);' % (Rp * c3, Rp * s3)
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[below,inner sep=2pt,text=black] {%s};' % (0.55 * Rp * c3, 0.55 * Rp * s3, -2.2, -2.55, R)
    if h:
        a2 = math.radians(-35)
        c, s_ = math.cos(a2), math.sin(a2)
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (Rp * c, Rp * s_, Ro * c, Ro * s_)
        b += r'\node[right,inner sep=4pt] at (%.3f,%.3f) {%s};' % (Ro * c + 0.05, Ro * s_ - 0.05, h)
    b += r'\path (-3.0,%.2f) rectangle (%.2f,3.3);' % (-3.2 if R else -3.0, 4.6 if (sat[0] or h) else 2.9)
    return b + END


def fig_two(L, items, sats=False):
    """兩個或以上天體並排（不按比例）。items=[(半徑(cm), 標籤, 說明zh, 說明en), ...]"""
    b = PIC
    x = 0.0
    prev = 0.0
    for i, (rad, lab, dz, de) in enumerate(items):
        ext = rad + (0.55 if sats else 0)
        if i:
            x += prev + ext + 1.4
        b += r'\draw[thick,fill=gray!30] (%.2f,0) circle (%.2f);' % (x, rad)
        b += r'\node at (%.2f,0) {%s};' % (x, lab)
        if sats:
            b += r'\draw[dashed] (%.2f,0) circle (%.2f);' % (x, ext)
            b += r'\draw[fill=black] (%.2f,%.2f) circle (0.09);' % (x + ext * 0.7071, ext * 0.7071)
        b += r'\node[below,align=center,font=\footnotesize] at (%.2f,%.2f) {%s};' % (x, -ext - 0.1, tx(L, dz, de))
        prev = ext
    return b + END


def table(rows, cw=1.9, hw=3.4, rh=0.66):
    """數據表（TikZ）。rows=[(表頭, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r_ in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r_ * rh, W, -r_ * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def tabf(rows_zh, rows_en, **k):
    return {'fig_zh': table(rows_zh, **k), 'fig_en': table(rows_en, **k)}


def fig_graph(L, xlab, ylab, nx, ny, lines=(), pts=(), u=0.8, curve=None, xt=None, yt=None):
    """方格線圖（正方形格，每格 u cm）。lines=[(x1,y1,x2,y2,標籤)]（格單位），pts=[(x,y)]，curve=[(x,y)...]。"""
    b = PIC
    b += r'\draw[gray!45,very thin,step=%.3f] (0,0) grid (%.3f,%.3f);' % (u, nx * u, ny * u)
    b += r'\draw[thick,%s] (0,0) -- (%.3f,0) node[right] {%s};' % (ARW, nx * u + 0.4, tx(L, *xlab))
    b += r'\draw[thick,%s] (0,0) -- (0,%.3f) node[above] {%s};' % (ARW, ny * u + 0.4, tx(L, *ylab))
    for i in range(0, nx + 1):
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * u, xt(i) if xt else str(i))
    for j in range(1, ny + 1):
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * u, yt(j) if yt else str(j))
    for x1, y1, x2, y2, lab in lines:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) node[right,inner sep=2pt] {%s};' % (x1 * u, y1 * u, x2 * u, y2 * u, lab)
    for x, y in pts:
        b += r'\fill (%.3f,%.3f) circle (1.8pt);' % (x * u, y * u)
    if curve:
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (x * u, y * u) for x, y in curve)
    return b + END


# ---------------- MC／SQ／S helper ----------------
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


def fmt(v, unit, n=3, L='zh'):
    if v != 0 and (abs(v) >= 1e5 or abs(v) < 1e-2):
        s_ = r'$%s$' % sci(v, n)
    else:
        s_ = sf(v, n)
    return s_ + (U if L == 'zh' else UE)[unit]


def mcn(diff, zh, en, vals, unit, letter, why_zh, why_en, n=3, **kw):
    """數值 MC：vals[0] 為正確值，其餘為錯誤值。"""
    fz = [fmt(v, unit, n, 'zh') for v in vals]
    fe = [fmt(v, unit, n, 'en') for v in vals]
    if fz == fe:
        return mc(diff, zh, en, fz[0], fz[1:], letter, why_zh, why_en, **kw)
    return mc(diff, zh, en, (fz[0], fe[0]), list(zip(fz[1:], fe[1:])), letter, why_zh, why_en, **kw)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def mst(diff, zh, en, cor, wrong, letter, why_zh, why_en, **kw):
    return mc(diff, zh, en, st(cor), [st(w) for w in wrong], letter, why_zh, why_en, **kw)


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


Q = []

# =====================================================================
# planet 行星與天體比較：MC 33、SQ 20、S 13
# =====================================================================
T = 'planet'

# MC1 易 土衞六 → 土星質量
r, Td = 1.22e9, 15.9
t = Td * DAY
M = Mrt(r, t)
Q.append(mcn(1,
    r'土衞六（泰坦）以半徑 $1.22\times10^{9}$ m 的圓形軌道繞土星運行，周期為 15.9 日，如圖所示（不按比例）。土星的質量是多少？' + GZ,
    r'Titan moves around Saturn in a circular orbit of radius $1.22\times10^{9}$ m with a period of 15.9 days, as shown (not to scale). What is the mass of Saturn? ' + GE,
    [M, Mrt(r, Td), 4 * PI ** 2 * r ** 3 / (G * t), 4 * PI ** 2 * r ** 2 / (G * t ** 2)], 'kg', 'A',
    r'$T=15.9\times86400=%s$ s；$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.22\times10^{9})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg。B：周期沒有換成秒；C：$T$ 沒有平方；D：用了 $r^2$ 而不是 $r^3$。' % (S(t), S(t), sci(M)),
    r'$T=15.9\times86400=%s$ s; $M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.22\times10^{9})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg. B: period not converted to seconds; C: $T$ not squared; D: $r^2$ used instead of $r^3$.' % (S(t), S(t), sci(M)),
    **figs(fig_orbit, ('土星', 'Saturn'), ('土衞六', 'Titan'), r'$1.22\times10^{9}$ m')))

# MC2 易 由 v、r 求 M 的式子
Q.append(mc(1,
    r'一艘太空探測器以速率 $v$ 在半徑 $r$ 的圓形軌道上繞一顆行星運行。$G$ 為萬有引力常數。行星的質量是多少？',
    r'A space probe moves around a planet at speed $v$ in a circular orbit of radius $r$. $G$ is the universal gravitational constant. What is the mass of the planet?',
    r'$\dfrac{v^2r}{G}$', [r'$\dfrac{vr^2}{G}$', r'$\dfrac{v^2}{Gr}$', r'$\dfrac{Gv^2}{r}$'], 'B',
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$，所以 $M=\dfrac{v^2r}{G}$。A：$v$ 與 $r$ 的次方對調；C：$r$ 放錯位置；D：$G$ 放錯位置。',
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$, so $M=\dfrac{v^2r}{G}$. A: powers of $v$ and $r$ swapped; C: $r$ in the wrong place; D: $G$ in the wrong place.'))

# MC3 易 判斷：求行星質量需要的量
Q.append(mst(1,
    r'科學家想利用一顆天然衞星的圓形軌道求出它所環繞的行星的質量。除了萬有引力常數 $G$ 外，必須知道下列哪些物理量？\\(1) 衞星軌道的半徑\\(2) 衞星的周期\\(3) 衞星的質量',
    r'Scientists want to find the mass of a planet from the circular orbit of one of its moons. Apart from the universal gravitational constant $G$, which of the following quantities must be known?\\(1) the radius of the moon’s orbit\\(2) the period of the moon\\(3) the mass of the moon',
    '12', ['1', '13', '123'], 'C',
    r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$，衞星質量 $m$ 在兩邊消去，得 $M=\dfrac{4\pi^2r^3}{GT^2}$，只需要 $r$ 和 $T$。所以 (3) 不需要。',
    r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$; the mass $m$ of the moon cancels, giving $M=\dfrac{4\pi^2r^3}{GT^2}$. Only $r$ and $T$ are needed, so (3) is not required.'))

# MC4 易 行星 0.80M、0.90R（原為 0.50M、0.80R，與 B10-b2 重複，改數據）
gx = G0 * 0.8 / 0.9 ** 2
Q.append(mcn(1,
    r'行星 X 的質量是地球的 0.80 倍，半徑是地球的 0.90 倍。地球表面的重力加速度為 9.81 m s$^{-2}$。X 表面的重力加速度是多少？',
    r'The mass of planet X is 0.80 times that of the Earth and its radius is 0.90 times that of the Earth. The acceleration due to gravity on the Earth’s surface is 9.81 m s$^{-2}$. What is the acceleration due to gravity on the surface of X?',
    [gx, G0 * 0.8 / 0.9, G0 * 0.8 * 0.9 ** 2, G0 * 0.8], 'a', 'D',
    r'$g\propto\dfrac{M}{R^2}$：$g_X=9.81\times\dfrac{0.80}{0.90^2}=%s$ m s$^{-2}$。A：半徑沒有平方；B：把 $R^2$ 乘在分子；C：忽略了半徑的改變。' % sf(gx),
    r'$g\propto\dfrac{M}{R^2}$: $g_X=9.81\times\dfrac{0.80}{0.90^2}=%s$ m s$^{-2}$. A: radius not squared; B: $R^2$ put in the numerator; C: change in radius ignored.' % sf(gx)))

# MC5 易 水星上探測車的重量
W0 = 2400
k = 0.055 / 0.383 ** 2
Q.append(mcn(1,
    r'一部探測車在地球表面的重量為 2400 N。水星的質量是地球的 0.055 倍，半徑是地球的 0.383 倍。探測車在水星表面的重量是多少？',
    r'A rover weighs 2400 N on the Earth’s surface. The mass of Mercury is 0.055 times that of the Earth and its radius is 0.383 times that of the Earth. What is the weight of the rover on the surface of Mercury?',
    [W0 * k, W0 * 0.055 / 0.383, W0 * 0.055, W0 * 0.383 ** 2 / 0.055], 'N', 'A',
    r'$W\propto g\propto\dfrac{M}{R^2}$：$W=2400\times\dfrac{0.055}{0.383^2}=%s$ N。B：半徑沒有平方；C：忽略半徑；D：比例倒轉。' % sf(W0 * k),
    r'$W\propto g\propto\dfrac{M}{R^2}$: $W=2400\times\dfrac{0.055}{0.383^2}=%s$ N. B: radius not squared; C: radius ignored; D: ratio inverted.' % sf(W0 * k)))

# MC6 易 同一軌道半徑，行星質量 4 倍 → 速率比
Q.append(mc(1,
    r'衞星 P 繞行星 A 運行，衞星 Q 繞行星 B 運行，兩者的圓形軌道半徑相同。行星 B 的質量是行星 A 的 4 倍。Q 的速率與 P 的速率之比 $v_Q:v_P$ 是多少？',
    r'Satellite P orbits planet A and satellite Q orbits planet B. Their circular orbits have the same radius. The mass of planet B is 4 times that of planet A. What is the ratio of the speed of Q to that of P, $v_Q:v_P$?',
    '2 : 1', ['1 : 2', '4 : 1', '16 : 1'], 'B',
    r'$v=\sqrt{\dfrac{GM}{r}}\propto\sqrt{M}$（$r$ 相同）：$v_Q:v_P=\sqrt{4}:1=2:1$。A：比例倒轉；C：漏了開方；D：誤以為 $v\propto M^2$。',
    r'$v=\sqrt{\dfrac{GM}{r}}\propto\sqrt{M}$ (same $r$): $v_Q:v_P=\sqrt{4}:1=2:1$. A: ratio inverted; C: square root omitted; D: $v\propto M^2$ wrongly assumed.'))

# MC7 易 同一軌道半徑，行星質量 9 倍 → 周期比
Q.append(mc(1,
    r'兩顆探測器分別以相同半徑的圓形軌道繞行星 X 和行星 Y 運行。Y 的質量是 X 的 9 倍。繞 Y 運行的探測器的周期是繞 X 運行的探測器的多少倍？',
    r'Two probes move in circular orbits of the same radius around planet X and planet Y respectively. The mass of Y is 9 times that of X. The period of the probe orbiting Y is how many times that of the probe orbiting X?',
    r'$\dfrac{1}{3}$', ['3', r'$\dfrac{1}{9}$', '9'], 'C',
    r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}\propto\dfrac{1}{\sqrt{M}}$：$\dfrac{T_Y}{T_X}=\dfrac{1}{\sqrt{9}}=\dfrac{1}{3}$。質量越大，引力越大，探測器要走得越快，周期越短。A：比例倒轉；B：漏了開方；D：比例倒轉又漏了開方。',
    r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}\propto\dfrac{1}{\sqrt{M}}$: $\dfrac{T_Y}{T_X}=\dfrac{1}{\sqrt{9}}=\dfrac{1}{3}$. A larger mass gives a larger force, so the probe must move faster and the period is shorter. A: ratio inverted; B: square root omitted; D: ratio inverted and square root omitted.'))

# MC8 易 系外行星表面 g（原為金星，後改海王星，均與他檔重複，再改為系外行星 X）
Mn8, Rn8 = 4.80e25, 1.50e7
gv = G * Mn8 / Rn8 ** 2
Q.append(mcn(1,
    r'某系外行星 X 的質量為 $4.80\times10^{25}$ kg，半徑為 $1.50\times10^{7}$ m。X 表面的重力加速度是多少？' + GZ,
    r'An exoplanet X has a mass of $4.80\times10^{25}$ kg and a radius of $1.50\times10^{7}$ m. What is the acceleration due to gravity on the surface of X? ' + GE,
    [gv, G * Mn8 / Rn8, G * Mn8 / (2 * Rn8) ** 2, G * Mn8 / (Rn8 / 1e3) ** 2], 'a', 'D',
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(4.80\times10^{25})}{(1.50\times10^{7})^2}=%s$ m s$^{-2}$。A：$R$ 沒有平方；B：誤用了直徑 $2R$；C：把半徑以 km 代入。' % sf(gv),
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(4.80\times10^{25})}{(1.50\times10^{7})^2}=%s$ m s$^{-2}$. A: $R$ not squared; B: the diameter $2R$ used; C: radius substituted in km.' % sf(gv)))
Mv, Rv = 4.87e24, 6.05e6

# MC9 易 判斷：利用衞星軌道
Q.append(mst(1,
    r'一顆天然衞星以圓形軌道繞一顆行星運行。下列哪些有關利用此軌道求行星質量的陳述是正確的？\\(1) 行星對衞星的引力提供衞星所需的向心力。\\(2) 必須知道行星的半徑。\\(3) 衞星的質量在計算中消去。',
    r'A moon moves in a circular orbit around a planet. Which of the following statements about using this orbit to find the mass of the planet are correct?\\(1) The gravitational force of the planet on the moon provides the centripetal force needed by the moon.\\(2) The radius of the planet must be known.\\(3) The mass of the moon cancels out in the calculation.',
    '13', ['12', '23', '123'], 'B',
    r'$\dfrac{GMm}{r^2}=\dfrac{4\pi^2mr}{T^2}$：(1) 正確；(3) 正確，$m$ 消去。$r$ 是由行星中心量起的軌道半徑，不需要另外知道行星的半徑，所以 (2) 錯。',
    r'$\dfrac{GMm}{r^2}=\dfrac{4\pi^2mr}{T^2}$: (1) is correct; (3) is correct as $m$ cancels. $r$ is the orbital radius measured from the centre of the planet, so the radius of the planet itself is not needed; (2) is wrong.'))

# MC10 易 由地球公轉求太陽質量
r, t = 1.50e11, 365 * DAY
Ms = Mrt(r, t)
Q.append(mcn(1,
    r'地球以半徑 $1.50\times10^{11}$ m 的圓形軌道繞太陽運行，周期為 365 日。太陽的質量約是多少？' + GZ,
    r'The Earth moves around the Sun in a circular orbit of radius $1.50\times10^{11}$ m with a period of 365 days. What is the approximate mass of the Sun? ' + GE,
    [Ms, Mrt(r, 365 * 24), Mrt(r, 365), 2 * PI * r ** 3 / (G * t ** 2)], 'kg', 'C',
    r'$T=365\times86400=%s$ s；$M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg。A：周期以小時代入；B：周期以日代入；D：用了 $2\pi$ 而不是 $4\pi^2$。' % (S(t), sci(Ms)),
    r'$T=365\times86400=%s$ s; $M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg. A: period in hours; B: period in days; D: $2\pi$ used instead of $4\pi^2$.' % (S(t), sci(Ms))))

# MC11 中 木衞二 → 木星質量
r, Td = 6.71e8, 3.55
t = Td * DAY
M = Mrt(r, t)
Q.append(mcn(2,
    r'木衞二（歐羅巴）以半徑 $6.71\times10^{8}$ m 的圓形軌道繞木星運行，周期為 3.55 日。木星的質量是多少？' + GZ,
    r'Europa moves around Jupiter in a circular orbit of radius $6.71\times10^{8}$ m with a period of 3.55 days. What is the mass of Jupiter? ' + GE,
    [M, Mrt(r, Td * 24), Mrt(2 * r, t), r ** 3 / (G * t ** 2)], 'kg', 'D',
    r'$T=3.55\times86400=%s$ s；$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(6.71\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg。A：周期以小時代入；B：把軌道半徑當作直徑而加倍；C：漏了 $4\pi^2$。' % (S(t), S(t), sci(M)),
    r'$T=3.55\times86400=%s$ s; $M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(6.71\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg. A: period in hours; B: orbital radius doubled; C: $4\pi^2$ omitted.' % (S(t), S(t), sci(M))))

# MC12 中 火衞二 → 火星質量
r, Th = 2.35e7, 30.3
t = Th * 3600
M = Mrt(r, t)
Q.append(mcn(2,
    r'火衞二以半徑 $2.35\times10^{7}$ m 的圓形軌道繞火星運行，周期為 30.3 小時。火星的質量是多少？' + GZ,
    r'Deimos moves around Mars in a circular orbit of radius $2.35\times10^{7}$ m with a period of 30.3 hours. What is the mass of Mars? ' + GE,
    [M, 4 * PI ** 2 * r ** 3 / (G * t), Mrt(r, Th * 60), 4 * PI ** 2 * r ** 2 / (G * t ** 2)], 'kg', 'A',
    r'$T=30.3\times3600=%s$ s；$M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg。B：$T$ 沒有平方；C：小時錯誤地乘以 60 換算；D：用了 $r^2$。' % (S(t), sci(M)),
    r'$T=30.3\times3600=%s$ s; $M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg. B: $T$ not squared; C: hours wrongly multiplied by 60 only; D: $r^2$ used.' % (S(t), sci(M))))

# MC13 中 繞月探測器 → 月球質量
Rm, hm, Tmin = 1.74e6, 1.00e5, 118
r = Rm + hm
t = Tmin * 60
M = Mrt(r, t)
Q.append(mcn(2,
    r'一艘探測器在月球表面上空 100 km 處繞月球作圓周運動，周期為 118 分鐘。月球的半徑為 $1.74\times10^{6}$ m。月球的質量是多少？' + GZ,
    r'A probe moves in a circular orbit 100 km above the surface of the Moon with a period of 118 minutes. The radius of the Moon is $1.74\times10^{6}$ m. What is the mass of the Moon? ' + GE,
    [M, Mrt(Rm, t), Mrt(hm, t), Mrt(r, Tmin)], 'kg', 'B',
    r'$r=1.74\times10^{6}+1.00\times10^{5}=%s$ m，$T=118\times60=%s$ s；$M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg。A：只用月球半徑作 $r$；C：用高度作 $r$；D：周期以分鐘代入。' % (S(r), S(t), sci(M)),
    r'$r=1.74\times10^{6}+1.00\times10^{5}=%s$ m, $T=118\times60=%s$ s; $M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg. A: only the Moon’s radius used as $r$; C: the height used as $r$; D: period in minutes.' % (S(r), S(t), sci(M))))

# MC14 中 水星 g、R → M
gm, Rm2 = 3.70, 2.44e6
M = gm * Rm2 ** 2 / G
Q.append(mcn(2,
    r'水星表面的重力加速度為 3.70 m s$^{-2}$，水星的半徑為 $2.44\times10^{6}$ m。水星的質量是多少？' + GZ,
    r'The acceleration due to gravity on the surface of Mercury is 3.70 m s$^{-2}$ and the radius of Mercury is $2.44\times10^{6}$ m. What is the mass of Mercury? ' + GE,
    [M, gm * Rm2 / G, gm * Rm2 ** 2 * G, gm * (Rm2 / 1e3) ** 2 / G], 'kg', 'C',
    r'$g=\dfrac{GM}{R^2}$，$M=\dfrac{gR^2}{G}=\dfrac{3.70(2.44\times10^{6})^2}{6.67\times10^{-11}}=%s$ kg。A：$R$ 沒有平方；B：乘了 $G$ 而不是除以 $G$；D：半徑以 km 代入。' % sci(M),
    r'$g=\dfrac{GM}{R^2}$, $M=\dfrac{gR^2}{G}=\dfrac{3.70(2.44\times10^{6})^2}{6.67\times10^{-11}}=%s$ kg. A: $R$ not squared; B: multiplied by $G$ instead of dividing; D: radius in km.' % sci(M)))

# MC15 中 g 比例 A:B
Q.append(mc(2,
    r'行星 A 的質量為 $2M$，半徑為 $R$；行星 B 的質量為 $M$，半徑為 $0.5R$。A 表面與 B 表面的重力加速度之比 $g_A:g_B$ 是多少？',
    r'Planet A has mass $2M$ and radius $R$; planet B has mass $M$ and radius $0.5R$. What is the ratio of the acceleration due to gravity on the surface of A to that on the surface of B, $g_A:g_B$?',
    '1 : 2', ['2 : 1', '1 : 1', '4 : 1'], 'D',
    r'$g\propto\dfrac{M}{R^2}$：$g_A:g_B=\dfrac{2}{1^2}:\dfrac{1}{0.5^2}=2:4=1:2$。A：比例倒轉；B：半徑沒有平方（$2:2$）；C：只比較質量後再誤乘。',
    r'$g\propto\dfrac{M}{R^2}$: $g_A:g_B=\dfrac{2}{1^2}:\dfrac{1}{0.5^2}=2:4=1:2$. A: ratio inverted; B: radii not squared ($2:2$); C: wrong combination of the mass ratio.'))

# MC16 中 v 比例 √(3/2)
k = math.sqrt(3 / 2)
Q.append(mc(2,
    r'一顆人造衞星以半徑 $r$ 的圓形軌道繞地球運行，速率為 $v$。行星 X 的質量是地球的 3 倍。另一顆衞星以半徑 $2r$ 的圓形軌道繞 X 運行。它的速率是多少？',
    r'An artificial satellite moves around the Earth in a circular orbit of radius $r$ at speed $v$. Planet X has 3 times the mass of the Earth. Another satellite moves around X in a circular orbit of radius $2r$. What is its speed?',
    r'%s$v$' % sf(k), [r'%s$v$' % sf(1.5), r'%s$v$' % sf(math.sqrt(6)), r'%s$v$' % sf(math.sqrt(3 / 4))], 'A',
    r'$v=\sqrt{\dfrac{GM}{r}}$：$\dfrac{v_X}{v}=\sqrt{\dfrac{3}{2}}=%s$。B：漏了開方；C：誤用 $\sqrt{Mr}$；D：誤用 $r^2$（$\sqrt{3/4}$）。' % sf(k),
    r'$v=\sqrt{\dfrac{GM}{r}}$: $\dfrac{v_X}{v}=\sqrt{\dfrac{3}{2}}=%s$. B: square root omitted; C: $\sqrt{Mr}$ wrongly used; D: $r^2$ wrongly used ($\sqrt{3/4}$).' % sf(k)))

# MC17 中 海王星/地球質量比（由海衞一）
r, Td = 3.55e8, 5.88
t = Td * DAY
Mn = Mrt(r, t)
ratio = Mn / ME
Q.append(mcn(2,
    r'海衞一（特里同）以半徑 $3.55\times10^{8}$ m 的圓形軌道繞海王星運行，周期為 5.88 日。海王星的質量約是地球質量的多少倍？' + EZ,
    r'Triton moves around Neptune in a circular orbit of radius $3.55\times10^{8}$ m with a period of 5.88 days. The mass of Neptune is about how many times the mass of the Earth? ' + EE,
    [ratio, ratio / (4 * PI ** 2), ratio * 24 ** 2, math.sqrt(ratio)], '', 'B',
    r'$M_N=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(3.55\times10^{8})^3}{(6.67\times10^{-11})(5.88\times86400)^2}=%s$ kg；$\dfrac{M_N}{M_E}=\dfrac{%s}{5.97\times10^{24}}=%s$。A：漏了 $4\pi^2$；C：周期以小時代入；D：誤開方。' % (sci(Mn), sci(Mn), sf(ratio)),
    r'$M_N=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(3.55\times10^{8})^3}{(6.67\times10^{-11})(5.88\times86400)^2}=%s$ kg; $\dfrac{M_N}{M_E}=\dfrac{%s}{5.97\times10^{24}}=%s$. A: $4\pi^2$ omitted; C: period in hours; D: wrongly square-rooted.' % (sci(Mn), sci(Mn), sf(ratio))))

# MC18 中 兩行星的衞星數據 → 質量比
rP, TP, rQ, TQ = 4.0e8, 6.0, 2.0e8, 1.5
k = (rP / rQ) ** 3 * (TQ / TP) ** 2
Q.append(mc(2,
    r'行星 P 有一顆衞星以半徑 $4.0\times10^{8}$ m 的圓形軌道運行，周期為 6.0 日；行星 Q 有一顆衞星以半徑 $2.0\times10^{8}$ m 的圓形軌道運行，周期為 1.5 日。P 的質量與 Q 的質量之比 $M_P:M_Q$ 是多少？',
    r'A moon of planet P moves in a circular orbit of radius $4.0\times10^{8}$ m with a period of 6.0 days. A moon of planet Q moves in a circular orbit of radius $2.0\times10^{8}$ m with a period of 1.5 days. What is the ratio of the mass of P to that of Q, $M_P:M_Q$?',
    '1 : 2', ['2 : 1', '1 : 4', '128 : 1'], 'C',
    r'$M\propto\dfrac{r^3}{T^2}$：$\dfrac{M_P}{M_Q}=\left(\dfrac{4.0}{2.0}\right)^3\left(\dfrac{1.5}{6.0}\right)^2=8\times\dfrac{1}{16}=\dfrac{1}{2}$。A：$T$ 沒有平方（$8\times\frac{1}{4}=2$）；B：$r$ 只平方（$4\times\frac{1}{16}$）；D：周期比倒轉（$8\times16$）。',
    r'$M\propto\dfrac{r^3}{T^2}$: $\dfrac{M_P}{M_Q}=\left(\dfrac{4.0}{2.0}\right)^3\left(\dfrac{1.5}{6.0}\right)^2=8\times\dfrac{1}{16}=\dfrac{1}{2}$. A: $T$ not squared ($8\times\frac{1}{4}=2$); B: $r$ only squared ($4\times\frac{1}{16}$); D: period ratio inverted ($8\times16$).'))
assert abs(k - 0.5) < 1e-12

# MC19 中 T² 對 r³ 線圖 → 行星質量
slope = 3.0e11 / 5.0e26
M = 4 * PI ** 2 / (G * slope)
Q.append(mcn(2,
    r'下圖顯示行星 Y 的幾顆衞星的周期的平方 $T^2$ 與軌道半徑的立方 $r^3$ 的關係線圖（各衞星的軌道均為圓形）。由線圖求 Y 的質量。' + GZ,
    r'The graph shows how the square of the period $T^2$ varies with the cube of the orbital radius $r^3$ for several moons of planet Y (all orbits are circular). Find the mass of Y from the graph. ' + GE,
    [M, 1 / (G * slope), 2 * PI / (G * slope), 4 * PI ** 2 / (G * slope * 10)], 'kg', 'D',
    r'$T^2=\dfrac{4\pi^2}{GM}r^3$，斜率 $=\dfrac{3.0\times10^{11}}{5.0\times10^{26}}=%s$ s$^2$ m$^{-3}$；$M=\dfrac{4\pi^2}{G\times\text{斜率}}=%s$ kg。A：漏了 $4\pi^2$；B：用了 $2\pi$ 而不是 $4\pi^2$；C：把橫軸單位誤讀為 $10^{25}$ m$^3$，斜率大了 10 倍。' % (sci(slope, 2), sci(M)),
    r'$T^2=\dfrac{4\pi^2}{GM}r^3$, gradient $=\dfrac{3.0\times10^{11}}{5.0\times10^{26}}=%s$ s$^2$ m$^{-3}$; $M=\dfrac{4\pi^2}{G\times\text{gradient}}=%s$ kg. A: $4\pi^2$ omitted; B: $2\pi$ used instead of $4\pi^2$; C: the unit of the horizontal axis misread as $10^{25}$ m$^3$, making the gradient 10 times too large.' % (sci(slope, 2), sci(M)),
    **figs(fig_graph, (r'$r^3$ / $10^{26}$ m$^3$', r'$r^3$ / $10^{26}$ m$^3$'), (r'$T^2$ / $10^{11}$ s$^2$', r'$T^2$ / $10^{11}$ s$^2$'), 6, 4,
           lines=[(0, 0, 6, 3.6, '')], pts=[(5, 3)], u=0.9)))

# MC20 中 同密度、半徑 1.5 倍 → g
gy = G0 * 1.5
Q.append(mcn(2,
    r'行星 Y 的平均密度與地球相同，但半徑是地球的 1.5 倍。地球表面的重力加速度為 9.81 m s$^{-2}$。Y 表面的重力加速度是多少？',
    r'Planet Y has the same average density as the Earth, but its radius is 1.5 times that of the Earth. The acceleration due to gravity on the Earth’s surface is 9.81 m s$^{-2}$. What is the acceleration due to gravity on the surface of Y?',
    [gy, G0, G0 * 1.5 ** 3, G0 / 1.5 ** 2], 'a', 'A',
    r'$M=\rho\cdot\frac{4}{3}\pi R^3$，所以 $g=\dfrac{GM}{R^2}=\frac{4}{3}\pi G\rho R\propto R$（$\rho$ 相同）。$g_Y=1.5\times9.81=%s$ m s$^{-2}$。B：誤以為密度相同則 $g$ 相同；C：只考慮質量增至 $1.5^3$ 倍，忘了除以 $R^2$；D：只考慮半徑、忘了質量也增大。' % sf(gy),
    r'$M=\rho\cdot\frac{4}{3}\pi R^3$, so $g=\dfrac{GM}{R^2}=\frac{4}{3}\pi G\rho R\propto R$ (same $\rho$). $g_Y=1.5\times9.81=%s$ m s$^{-2}$. B: same density wrongly taken to give the same $g$; C: mass increased by $1.5^3$ but not divided by $R^2$; D: only the radius considered, the larger mass ignored.' % sf(gy)))

# MC21 中 質量與地球相同，g 為 1/4 → R
Q.append(mc(2,
    r'行星 Z 的質量與地球相同，但 Z 表面的重力加速度只有地球表面的 $\dfrac{1}{4}$。Z 的半徑是地球半徑 $R$ 的多少？',
    r'Planet Z has the same mass as the Earth, but the acceleration due to gravity on its surface is only $\dfrac{1}{4}$ of that on the Earth’s surface. What is the radius of Z in terms of the Earth’s radius $R$?',
    r'$2R$', [r'$4R$', r'$\dfrac{R}{2}$', r'$16R$'], 'B',
    r'$g\propto\dfrac{1}{R^2}$（$M$ 相同）：$\dfrac{1}{4}=\left(\dfrac{R}{R_Z}\right)^2$，$R_Z=2R$。A：誤以為 $g\propto\dfrac{1}{R}$；C：比例倒轉；D：把 4 平方。',
    r'$g\propto\dfrac{1}{R^2}$ (same $M$): $\dfrac{1}{4}=\left(\dfrac{R}{R_Z}\right)^2$, so $R_Z=2R$. A: $g\propto\dfrac{1}{R}$ wrongly assumed; C: ratio inverted; D: 4 squared instead of square-rooted.'))

# MC22 中 系外行星 → 恆星質量（以太陽質量計）
r, Td, Msun = 7.5e9, 4.2, 2.0e30
t = Td * DAY
Mst = Mrt(r, t)
q = Mst / Msun
Q.append(mcn(2,
    r'天文學家發現一顆系外行星以半徑 $7.5\times10^{9}$ m 的圓形軌道繞一顆恆星運行，周期為 4.2 日。這顆恆星的質量約是太陽質量的多少倍？（太陽質量 $=2.0\times10^{30}$ kg；$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）',
    r'Astronomers discover an exoplanet moving around a star in a circular orbit of radius $7.5\times10^{9}$ m with a period of 4.2 days. The mass of the star is about how many times the mass of the Sun? (mass of the Sun $=2.0\times10^{30}$ kg; $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)',
    [q, q * 2 * PI / (4 * PI ** 2), q / 4, q * 4], '', 'C',
    r'$T=4.2\times86400=%s$ s；$M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg；$\dfrac{M}{M_\odot}=\dfrac{%s}{2.0\times10^{30}}=%s$。A：用了 $2\pi$ 而不是 $4\pi^2$；B：周期多乘了 2（$T^2$ 多了 4 倍）；D：周期誤取一半。' % (S(t), sci(Mst), sci(Mst), sf(q, 2)),
    r'$T=4.2\times86400=%s$ s; $M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg; $\dfrac{M}{M_\odot}=\dfrac{%s}{2.0\times10^{30}}=%s$. A: $2\pi$ used instead of $4\pi^2$; B: period wrongly doubled ($T^2$ four times too big); D: period wrongly halved.' % (S(t), sci(Mst), sci(Mst), sf(q, 2)), n=2))

# MC23 中 金星與地球低軌道衞星速率比
hh = 3.0e5
vV = math.sqrt(G * Mv / (Rv + hh))
vE = math.sqrt(G * ME / (RE + hh))
rat = vV / vE
Q.append(mcn(2,
    r'兩顆衞星分別在金星表面及地球表面上空 300 km 處作圓周運動。金星的質量為 $4.87\times10^{24}$ kg，半徑為 $6.05\times10^{6}$ m；地球的質量為 $5.97\times10^{24}$ kg，半徑為 $6.37\times10^{6}$ m。繞金星的衞星的速率與繞地球的衞星的速率之比是多少？',
    r'Two satellites move in circular orbits 300 km above the surfaces of Venus and the Earth respectively. Venus has mass $4.87\times10^{24}$ kg and radius $6.05\times10^{6}$ m; the Earth has mass $5.97\times10^{24}$ kg and radius $6.37\times10^{6}$ m. What is the ratio of the speed of the satellite around Venus to that of the satellite around the Earth?',
    [rat, (Mv / ME) * (RE + hh) / (Rv + hh), math.sqrt(Mv / ME * hh / hh), math.sqrt(ME / Mv * (Rv + hh) / (RE + hh))], '', 'D',
    r'$v=\sqrt{\dfrac{GM}{r}}$，$r=R+h$：$\dfrac{v_V}{v_E}=\sqrt{\dfrac{4.87}{5.97}\times\dfrac{6.67\times10^{6}}{6.35\times10^{6}}}=%s$。A：漏了開方；B：只比較質量（忽略 $r$ 不同）；C：比例倒轉。' % sf(rat),
    r'$v=\sqrt{\dfrac{GM}{r}}$ with $r=R+h$: $\dfrac{v_V}{v_E}=\sqrt{\dfrac{4.87}{5.97}\times\dfrac{6.67\times10^{6}}{6.35\times10^{6}}}=%s$. A: square root omitted; B: only masses compared (different $r$ ignored); C: ratio inverted.' % sf(rat)))

# MC24 中 灶神星探測器 v、r → M
v, r = 170, 6.0e5
M = v ** 2 * r / G
Q.append(mcn(2,
    r'一艘探測器以 170 m s$^{-1}$ 的速率在半徑 $6.0\times10^{5}$ m 的圓形軌道上繞小行星灶神星運行。灶神星的質量是多少？' + GZ,
    r'A probe moves around the asteroid Vesta at a speed of 170 m s$^{-1}$ in a circular orbit of radius $6.0\times10^{5}$ m. What is the mass of Vesta? ' + GE,
    [M, v * r / G, v ** 2 / (G * r), v * r ** 2 / G], 'kg', 'A',
    r'$\dfrac{GM}{r^2}=\dfrac{v^2}{r}$，$M=\dfrac{v^2r}{G}=\dfrac{170^2(6.0\times10^{5})}{6.67\times10^{-11}}=%s$ kg。B：$v$ 沒有平方；C：$r$ 放錯位置；D：誤用 $vr^2$。' % sci(M, 2),
    r'$\dfrac{GM}{r^2}=\dfrac{v^2}{r}$, $M=\dfrac{v^2r}{G}=\dfrac{170^2(6.0\times10^{5})}{6.67\times10^{-11}}=%s$ kg. B: $v$ not squared; C: $r$ in the wrong place; D: $vr^2$ wrongly used.' % sci(M, 2), n=2))

# MC25 中 落體 → g → 行星質量
hd, td, Rx = 2.0, 0.80, 3.0e6
gx = 2 * hd / td ** 2
M = gx * Rx ** 2 / G
Q.append(mcn(2,
    r'一名太空人在行星 X 表面把一個小球從 2.0 m 高處由靜止釋放，小球經 0.80 s 到達地面（X 沒有大氣）。X 的半徑為 $3.0\times10^{6}$ m。X 的質量是多少？' + GZ,
    r'On the surface of planet X, an astronaut releases a small ball from rest at a height of 2.0 m. The ball reaches the ground after 0.80 s (X has no atmosphere). The radius of X is $3.0\times10^{6}$ m. What is the mass of X? ' + GE,
    [M, (hd / td ** 2) * Rx ** 2 / G, (2 * hd / td) * Rx ** 2 / G, gx * Rx / G], 'kg', 'B',
    r'$s=\frac{1}{2}gt^2$：$g=\dfrac{2(2.0)}{0.80^2}=%s$ m s$^{-2}$；$M=\dfrac{gR^2}{G}=\dfrac{%s(3.0\times10^{6})^2}{6.67\times10^{-11}}=%s$ kg。A：漏了 $\frac{1}{2}$（$g=s/t^2$）；C：$t$ 沒有平方；D：$R$ 沒有平方。' % (sf(gx), sf(gx), sci(M)),
    r'$s=\frac{1}{2}gt^2$: $g=\dfrac{2(2.0)}{0.80^2}=%s$ m s$^{-2}$; $M=\dfrac{gR^2}{G}=\dfrac{%s(3.0\times10^{6})^2}{6.67\times10^{-11}}=%s$ kg. A: $\frac{1}{2}$ omitted ($g=s/t^2$); C: $t$ not squared; D: $R$ not squared.' % (sf(gx), sf(gx), sci(M))))

# MC26 中 天衞三 → 天王星質量
r, Td = 4.36e8, 8.71
t = Td * DAY
M = Mrt(r, t)
Q.append(mcn(2,
    r'天衞三（泰坦妮亞）以半徑 $4.36\times10^{8}$ m 的圓形軌道繞天王星運行，周期為 8.71 日。天王星的質量是多少？' + GZ,
    r'Titania moves around Uranus in a circular orbit of radius $4.36\times10^{8}$ m with a period of 8.71 days. What is the mass of Uranus? ' + GE,
    [M, Mrt(r, t) / (4 * PI ** 2) * 2 * PI, Mrt(r / 2, t), Mrt(r, Td)], 'kg', 'C',
    r'$T=8.71\times86400=%s$ s；$M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg。A：用了 $2\pi$ 而不是 $4\pi^2$；B：誤把軌道半徑當作直徑而取一半；D：周期以日代入。' % (S(t), sci(M)),
    r'$T=8.71\times86400=%s$ s; $M=\dfrac{4\pi^2r^3}{GT^2}=%s$ kg. A: $2\pi$ used instead of $4\pi^2$; B: orbital radius wrongly halved; D: period in days.' % (S(t), sci(M))))

# MC27 中 木衞三與土衞六 → 木星/土星質量比
rG, TG, rT, TT = 1.07e9, 7.15, 1.22e9, 15.9
k = (rG / rT) ** 3 * (TT / TG) ** 2
Q.append(mcn(2,
    r'木衞三以半徑 $1.07\times10^{9}$ m、周期 7.15 日的圓形軌道繞木星運行；土衞六以半徑 $1.22\times10^{9}$ m、周期 15.9 日的圓形軌道繞土星運行。木星質量與土星質量之比約是多少？',
    r'Ganymede moves around Jupiter in a circular orbit of radius $1.07\times10^{9}$ m with a period of 7.15 days. Titan moves around Saturn in a circular orbit of radius $1.22\times10^{9}$ m with a period of 15.9 days. What is the approximate ratio of the mass of Jupiter to that of Saturn?',
    [k, (rG / rT) ** 3 * (TT / TG), (rG / rT) ** 2 * (TT / TG) ** 2, (rG / rT) ** 3 * (TG / TT) ** 2], '', 'C',
    r'$M\propto\dfrac{r^3}{T^2}$：$\dfrac{M_J}{M_S}=\left(\dfrac{1.07}{1.22}\right)^3\left(\dfrac{15.9}{7.15}\right)^2=%s$。A：周期比沒有平方；B：半徑比只平方；D：周期比倒轉。' % sf(k),
    r'$M\propto\dfrac{r^3}{T^2}$: $\dfrac{M_J}{M_S}=\left(\dfrac{1.07}{1.22}\right)^3\left(\dfrac{15.9}{7.15}\right)^2=%s$. A: period ratio not squared; B: radius ratio only squared; D: period ratio inverted.' % sf(k)))

# MC28 中 表列四個行星 → 哪個表面 g 最大
rows = [('A', 2.0, 1.5), ('B', 0.50, 0.70), ('C', 6.0, 2.6), ('D', 1.2, 1.0)]
gs = {n_: m_ / r_ ** 2 for n_, m_, r_ in rows}
best = max(gs, key=gs.get)
assert best == 'D'
Q.append(mc(2,
    r'下表列出四顆行星的質量及半徑（以地球的質量及半徑為單位）。哪一顆行星表面的重力加速度最大？',
    r'The table lists the masses and radii of four planets (in units of the Earth’s mass and radius). On which planet is the acceleration due to gravity at the surface the largest?',
    ('行星 D', 'Planet D'), [('行星 A', 'Planet A'), ('行星 B', 'Planet B'), ('行星 C', 'Planet C')], 'D',
    r'$g\propto\dfrac{M}{R^2}$：A：$\dfrac{2.0}{1.5^2}=%s$；B：$\dfrac{0.50}{0.70^2}=%s$；C：$\dfrac{6.0}{2.6^2}=%s$；D：$\dfrac{1.2}{1.0^2}=%s$。D 最大。只看質量會誤選 C；只看 $\dfrac{M}{R}$ 也會誤選 C（$6.0/2.6=2.3$）。' % tuple(sf(gs[x]) for x in 'ABCD'),
    r'$g\propto\dfrac{M}{R^2}$: A: $\dfrac{2.0}{1.5^2}=%s$; B: $\dfrac{0.50}{0.70^2}=%s$; C: $\dfrac{6.0}{2.6^2}=%s$; D: $\dfrac{1.2}{1.0^2}=%s$. D is the largest. Looking only at the mass, or using $\dfrac{M}{R}$ ($6.0/2.6=2.3$), would wrongly give C.' % tuple(sf(gs[x]) for x in 'ABCD'),
    **tabf([('行星', ['A', 'B', 'C', 'D']), ('質量 / $M_E$', ['2.0', '0.50', '6.0', '1.2']), ('半徑 / $R_E$', ['1.5', '0.70', '2.6', '1.0'])],
           [('Planet', ['A', 'B', 'C', 'D']), ('mass / $M_E$', ['2.0', '0.50', '6.0', '1.2']), ('radius / $R_E$', ['1.5', '0.70', '2.6', '1.0'])], cw=1.5, hw=2.6)))

# MC29 難 貼地軌道周期 → 密度
Th = 1.6
t = Th * 3600
rho = 3 * PI / (G * t ** 2)
Q.append(mcn(3,
    r'一艘探測器在一顆均勻球形行星表面附近作圓周運動（軌道半徑可視為等於行星半徑），周期為 1.6 小時。行星的平均密度是多少？（球體體積 $=\dfrac{4}{3}\pi R^3$）' + GZ,
    r'A probe moves in a circular orbit just above the surface of a uniform spherical planet (the orbital radius can be taken as the radius of the planet). The period is 1.6 hours. What is the average density of the planet? (Volume of a sphere $=\dfrac{4}{3}\pi R^3$.) ' + GE,
    [rho, 3 / (4 * PI * G * t ** 2), 4 * PI ** 2 / (G * t ** 2), 3 * PI / (G * t)], 'rho', 'A',
    r'$M=\dfrac{4\pi^2R^3}{GT^2}$，$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{3\pi}{GT^2}=\dfrac{3\pi}{(6.67\times10^{-11})(%s)^2}=%s$ kg m$^{-3}$（$R$ 消去）。B：體積公式用錯，得 $\dfrac{3}{4\pi GT^2}$；C：沒有除以體積的 $\frac{4}{3}\pi$；D：$T$ 沒有平方。' % (S(t), sf(rho)),
    r'$M=\dfrac{4\pi^2R^3}{GT^2}$, $\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{3\pi}{GT^2}=\dfrac{3\pi}{(6.67\times10^{-11})(%s)^2}=%s$ kg m$^{-3}$ ($R$ cancels). B: wrong volume factor, giving $\dfrac{3}{4\pi GT^2}$; C: the factor $\frac{4}{3}\pi$ of the volume not handled; D: $T$ not squared.' % (S(t), sf(rho))))

# MC30 難 貼地軌道周期比 √(8/9)
k = math.sqrt(2 ** 3 / 9)
Q.append(mcn(3,
    r'行星 X 的質量是地球的 9 倍，半徑是地球的 2 倍。衞星 P 在 X 表面附近作圓周運動，衞星 Q 在地球表面附近作圓周運動（兩者的軌道半徑都可視為等於所環繞天體的半徑）。P 的周期與 Q 的周期之比是多少？',
    r'Planet X has 9 times the mass of the Earth and twice its radius. Satellite P moves in a circular orbit just above the surface of X and satellite Q moves in a circular orbit just above the Earth’s surface (both orbital radii can be taken as the radius of the body being orbited). What is the ratio of the period of P to that of Q?',
    [k, math.sqrt(9 / 8), 2 / 3, 8 / 9], '', 'C',
    r'$T=2\pi\sqrt{\dfrac{R^3}{GM}}$：$\dfrac{T_P}{T_Q}=\sqrt{\dfrac{2^3}{9}}=%s$。A：比例倒轉；B：誤用 $\sqrt{\dfrac{R^2}{M}}$；D：漏了開方。' % sf(k),
    r'$T=2\pi\sqrt{\dfrac{R^3}{GM}}$: $\dfrac{T_P}{T_Q}=\sqrt{\dfrac{2^3}{9}}=%s$. A: ratio inverted; B: $\sqrt{\dfrac{R^2}{M}}$ wrongly used; D: square root omitted.' % sf(k)))

# MC31 難 由表面 g 及衞星軌道求行星半徑
gp, r, Td = 6.0, 1.5e8, 2.5
t = Td * DAY
GM = 4 * PI ** 2 * r ** 3 / t ** 2
R = math.sqrt(GM / gp)
Q.append(mcn(3,
    r'太空人在行星 W 表面量得重力加速度為 6.0 m s$^{-2}$。W 有一顆衞星以半徑 $1.5\times10^{8}$ m 的圓形軌道運行，周期為 2.5 日。W 的半徑是多少？',
    r'Astronauts measure the acceleration due to gravity on the surface of planet W to be 6.0 m s$^{-2}$. A moon of W moves in a circular orbit of radius $1.5\times10^{8}$ m with a period of 2.5 days. What is the radius of W?',
    [R, GM / gp, math.sqrt(GM / gp) * 2, math.sqrt(4 * PI ** 2 * r ** 3 / (Td * 24 * 3600) ** 2 / gp) / math.sqrt(4 * PI ** 2)], 'm', 'B',
    r'$GM=\dfrac{4\pi^2r^3}{T^2}=\dfrac{4\pi^2(1.5\times10^{8})^3}{(2.5\times86400)^2}=%s$ m$^3$ s$^{-2}$；$g=\dfrac{GM}{R^2}$，$R=\sqrt{\dfrac{GM}{g}}=%s$ m。A：忘了開方；C：誤把所得當作半徑的一半；D：漏了 $4\pi^2$。' % (sci(GM), sci(R)),
    r'$GM=\dfrac{4\pi^2r^3}{T^2}=\dfrac{4\pi^2(1.5\times10^{8})^3}{(2.5\times86400)^2}=%s$ m$^3$ s$^{-2}$; $g=\dfrac{GM}{R^2}$, $R=\sqrt{\dfrac{GM}{g}}=%s$ m. A: square root omitted; C: result wrongly doubled; D: $4\pi^2$ omitted.' % (sci(GM), sci(R))))

# MC32 難 判斷：行星 10M、4R
gX, vX, TX = 10 / 16, math.sqrt(10 / 4), math.sqrt(4 ** 3 / 10)
assert gX < 1 and vX > 1 and TX > 1
Q.append(mst(3,
    r'行星 X 的質量是地球的 10 倍，半徑是地球的 4 倍。比較 X 與地球，下列哪些陳述是正確的？\\(1) X 表面的重力加速度比地球表面的小。\\(2) 在 X 表面附近運行的衞星的速率比在地球表面附近運行的衞星的速率大。\\(3) 在 X 表面附近運行的衞星的周期比在地球表面附近運行的衞星的周期長。',
    r'Planet X has 10 times the mass of the Earth and 4 times its radius. Comparing X with the Earth, which of the following statements are correct?\\(1) The acceleration due to gravity on the surface of X is smaller than that on the Earth’s surface.\\(2) A satellite orbiting just above the surface of X has a greater speed than a satellite orbiting just above the Earth’s surface.\\(3) A satellite orbiting just above the surface of X has a longer period than a satellite orbiting just above the Earth’s surface.',
    '123', ['1', '12', '23'], 'D',
    r'(1) $\dfrac{g_X}{g_E}=\dfrac{10}{4^2}=%s<1$，正確。(2) $v=\sqrt{\dfrac{GM}{R}}$：$\dfrac{v_X}{v_E}=\sqrt{\dfrac{10}{4}}=%s>1$，正確。(3) $T=\dfrac{2\pi R}{v}$：$\dfrac{T_X}{T_E}=\dfrac{4}{%s}=%s>1$，正確。' % (sf(gX), sf(vX), sf(vX), sf(TX)),
    r'(1) $\dfrac{g_X}{g_E}=\dfrac{10}{4^2}=%s<1$, correct. (2) $v=\sqrt{\dfrac{GM}{R}}$: $\dfrac{v_X}{v_E}=\sqrt{\dfrac{10}{4}}=%s>1$, correct. (3) $T=\dfrac{2\pi R}{v}$: $\dfrac{T_X}{T_E}=\dfrac{4}{%s}=%s>1$, correct.' % (sf(gX), sf(vX), sf(vX), sf(TX))))

# MC33 難 兩條 T²-r³ 線 判斷
Q.append(mst(3,
    r'下圖顯示行星 P 和行星 Q 的天然衞星的 $T^2$ 與 $r^3$ 的關係線圖，其中 $T$ 為周期，$r$ 為圓形軌道的半徑。下列哪些陳述是正確的？\\(1) P 的質量比 Q 的小。\\(2) 若兩顆衞星分別繞 P 和 Q 運行而軌道半徑相同，繞 P 的衞星速率較大。\\(3) 若兩顆衞星分別繞 P 和 Q 運行而周期相同，繞 Q 的衞星軌道半徑較大。',
    r'The graph shows how $T^2$ varies with $r^3$ for the moons of planet P and planet Q, where $T$ is the period and $r$ is the radius of the circular orbit. Which of the following statements are correct?\\(1) The mass of P is smaller than that of Q.\\(2) If two moons orbit P and Q respectively with the same orbital radius, the moon orbiting P has the greater speed.\\(3) If two moons orbit P and Q respectively with the same period, the moon orbiting Q has the greater orbital radius.',
    '13', ['12', '23', '123'], 'A',
    r'$T^2=\dfrac{4\pi^2}{GM}r^3$，斜率 $=\dfrac{4\pi^2}{GM}$。P 的線較斜，所以 $M_P<M_Q$，(1) 正確。$v=\sqrt{\dfrac{GM}{r}}$，$r$ 相同時質量較小的 P 的衞星速率較小，(2) 錯。$T$ 相同時，$r^3=\dfrac{T^2}{\text{斜率}}$，Q 的斜率較小，$r$ 較大，(3) 正確。',
    r'$T^2=\dfrac{4\pi^2}{GM}r^3$, gradient $=\dfrac{4\pi^2}{GM}$. The line for P is steeper, so $M_P<M_Q$; (1) is correct. $v=\sqrt{\dfrac{GM}{r}}$: for the same $r$, the moon of the less massive P is slower; (2) is wrong. For the same $T$, $r^3=\dfrac{T^2}{\text{gradient}}$; Q has the smaller gradient so a larger $r$; (3) is correct.',
    **figs(fig_graph, ('$r^3$', '$r^3$'), ('$T^2$', '$T^2$'), 6, 4, lines=[(0, 0, 4.5, 3.6, 'P'), (0, 0, 6, 2.0, 'Q')], u=0.8,
           xt=lambda i: '0' if i == 0 else '', yt=lambda j: '')))

# =====================================================================
# sat 衞星運動：MC 17、SQ 10、S 7
# =====================================================================
T = 'sat'
GMe = G * ME

# sMC1 易 r = 1.45e7 速率（原為 9.5e6，與 B10-b3 重複，改數據）
r = 1.45e7
v = math.sqrt(GMe / r)
Q.append(mcn(1,
    r'一顆人造衞星以半徑 $1.45\times10^{7}$ m 的圓形軌道繞地球運行。衞星的速率是多少？' + EZ,
    r'An artificial satellite moves around the Earth in a circular orbit of radius $1.45\times10^{7}$ m. What is the speed of the satellite? ' + EE,
    [v, GMe / r, math.sqrt(GMe / (r + RE)), math.sqrt(2 * GMe / r)], 'v', 'A',
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$，$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{1.45\times10^{7}}}=%s$ m s$^{-1}$。B：忘了開方；C：誤把 $1.45\times10^{7}$ m 當作高度再加上地球半徑；D：多了因子 2。' % S(v),
    r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$, $v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{1.45\times10^{7}}}=%s$ m s$^{-1}$. B: square root omitted; C: $1.45\times10^{7}$ m wrongly taken as the height and the Earth’s radius added; D: an extra factor of 2.' % S(v)))

# sMC2 易 升至較高軌道
Q.append(mst(1,
    r'一顆衞星由一條圓形軌道移到另一條半徑較大的圓形軌道上運行。與原來比較，下列哪些物理量會增大？\\(1) 周期\\(2) 速率\\(3) 角速度',
    r'A satellite is moved from one circular orbit to another circular orbit of larger radius. Compared with before, which of the following quantities increase?\\(1) period\\(2) speed\\(3) angular speed',
    '1', ['12', '3', '23'], 'B',
    r'$v=\sqrt{\dfrac{GM}{r}}$：$r$ 增大，$v$ 減小。$T=2\pi\sqrt{\dfrac{r^3}{GM}}$：$T$ 增大。$\omega=\dfrac{2\pi}{T}$ 減小。所以只有周期增大。',
    r'$v=\sqrt{\dfrac{GM}{r}}$: as $r$ increases, $v$ decreases. $T=2\pi\sqrt{\dfrac{r^3}{GM}}$: $T$ increases. $\omega=\dfrac{2\pi}{T}$ decreases. So only the period increases.'))

# sMC3 易 周期式子
Q.append(mc(1,
    r'一顆衞星以半徑 $r$ 的圓形軌道繞質量為 $M$ 的行星運行。$G$ 為萬有引力常數。衞星的周期是多少？',
    r'A satellite moves around a planet of mass $M$ in a circular orbit of radius $r$. $G$ is the universal gravitational constant. What is the period of the satellite?',
    r'$2\pi\sqrt{\dfrac{r^3}{GM}}$', [r'$2\pi\sqrt{\dfrac{GM}{r^3}}$', r'$2\pi\sqrt{\dfrac{r^2}{GM}}$', r'$\dfrac{2\pi r^3}{GM}$'], 'C',
    r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$，$T^2=\dfrac{4\pi^2r^3}{GM}$，$T=2\pi\sqrt{\dfrac{r^3}{GM}}$。A：分子分母倒轉（這是 $\omega$ 乘 $2\pi$）；B：$r$ 的次方錯；D：漏了開方。',
    r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$, $T^2=\dfrac{4\pi^2r^3}{GM}$, $T=2\pi\sqrt{\dfrac{r^3}{GM}}$. A: fraction inverted; B: wrong power of $r$; D: square root omitted.'))

# sMC4 易 16r 的速率（原為 9r，與 B10-b4 重複，改數據）
Q.append(mc(1,
    r'衞星 X 以速率 $v$ 在半徑 $r$ 的圓形軌道上繞地球運行。衞星 Y 的圓形軌道半徑為 $16r$。Y 的速率是多少？',
    r'Satellite X moves around the Earth at speed $v$ in a circular orbit of radius $r$. Satellite Y moves in a circular orbit of radius $16r$. What is the speed of Y?',
    r'$\dfrac{v}{4}$', [r'$\dfrac{v}{16}$', r'$4v$', r'$\dfrac{v}{64}$'], 'D',
    r'$v\propto\dfrac{1}{\sqrt{r}}$：$v_Y=\dfrac{v}{\sqrt{16}}=\dfrac{v}{4}$。A：漏了開方；B：誤以為軌道越高速率越大；C：與周期的關係 $T\propto r^{3/2}$ 混淆（$16^{3/2}=64$）。',
    r'$v\propto\dfrac{1}{\sqrt{r}}$: $v_Y=\dfrac{v}{\sqrt{16}}=\dfrac{v}{4}$. A: square root omitted; B: a higher orbit wrongly taken to be faster; C: confused with $T\propto r^{3/2}$ ($16^{3/2}=64$).'))

# sMC5 易 概念：向心力來源
Q.append(mc(1,
    r'一顆人造衞星以勻速率繞地球作圓周運動，引擎沒有開動。下列哪一項陳述是正確的？',
    r'An artificial satellite moves around the Earth in uniform circular motion with its engines switched off. Which of the following statements is correct?',
    ('地球對衞星的引力提供衞星所需的向心力。', 'The gravitational force of the Earth on the satellite provides the centripetal force needed.'),
    [('衞星所受的合力為零，因為它的速率不變。', 'The net force on the satellite is zero because its speed is constant.'),
     ('衞星不受地球的引力，因為它在太空中。', 'The satellite is not attracted by the Earth because it is in space.'),
     ('衞星的引擎必須提供一個沿運動方向的力，衞星才能保持運動。', 'The engines must provide a force along the direction of motion to keep the satellite moving.')], 'A',
    r'衞星的速度方向不斷改變，有向心加速度，所以合力不為零，B 錯。這合力就是指向地心的引力，C 錯。勻速圓周運動沿運動方向不需要力，D 錯。',
    r'The direction of the velocity keeps changing, so there is a centripetal acceleration and the net force is not zero; B is wrong. This net force is the gravitational force towards the Earth’s centre; C is wrong. No force along the direction of motion is needed for uniform circular motion; D is wrong.'))

# sMC6 中 r = 1.10e7 周期（小時）
r = 1.10e7
t = 2 * PI * math.sqrt(r ** 3 / GMe)
t2 = 2 * PI * math.sqrt((r + RE) ** 3 / GMe)
Q.append(mcn(2,
    r'一顆衞星以半徑 $1.10\times10^{7}$ m 的圓形軌道繞地球運行。衞星的周期是多少小時？' + EZ,
    r'A satellite moves around the Earth in a circular orbit of radius $1.10\times10^{7}$ m. What is the period of the satellite in hours? ' + EE,
    [t / 3600, t2 / 3600, t / 3600 / (2 * PI), t / 60], 'h', 'B',
    r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}=2\pi\sqrt{\dfrac{(1.10\times10^{7})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}=%s$ s $=%s$ 小時。A：誤把 $r$ 當作高度再加上地球半徑；C：漏了 $2\pi$；D：把秒換成小時時只除以 60。' % (sf(t), sf(t / 3600)),
    r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}=2\pi\sqrt{\dfrac{(1.10\times10^{7})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}=%s$ s $=%s$ hours. A: $r$ wrongly taken as the height and the Earth’s radius added; C: $2\pi$ omitted; D: seconds divided by 60 only.' % (sf(t), sf(t / 3600))))

# sMC7 中 h = 1.20e6 速率
h = 1.20e6
r = RE + h
v = math.sqrt(GMe / r)
Q.append(mcn(2,
    r'一顆地球觀測衞星在地面上空 $1.20\times10^{6}$ m 處作圓周運動。衞星的速率是多少？' + EZ,
    r'An Earth-observation satellite moves in a circular orbit $1.20\times10^{6}$ m above the ground. What is the speed of the satellite? ' + EE,
    [v, math.sqrt(GMe / h), math.sqrt(GMe / RE), math.sqrt(GMe / r ** 2)], 'v', 'C',
    r'$r=6.37\times10^{6}+1.20\times10^{6}=%s$ m；$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$。A：用了高度作 $r$；B：用了地球半徑作 $r$；D：誤用 $\sqrt{GM/r^2}$。' % (S(r), S(v)),
    r'$r=6.37\times10^{6}+1.20\times10^{6}=%s$ m; $v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$. A: the height used as $r$; B: the Earth’s radius used as $r$; D: $\sqrt{GM/r^2}$ wrongly used.' % (S(r), S(v))))

# sMC8 中 開普勒比例 T_B
k = 2.5 ** 1.5
Q.append(mcn(2,
    r'一顆行星的兩顆衞星 A 和 B 以圓形軌道運行。A 的軌道半徑為 $2.0\times10^{8}$ m，周期為 4.0 日；B 的軌道半徑為 $5.0\times10^{8}$ m。B 的周期是多少？',
    r'Two moons A and B of a planet move in circular orbits. A has an orbital radius of $2.0\times10^{8}$ m and a period of 4.0 days. B has an orbital radius of $5.0\times10^{8}$ m. What is the period of B?',
    [4 * k, 4 * 2.5, 4 * 2.5 ** 2, 4 * 2.5 ** (2 / 3)], 'd', 'D',
    r'$T^2\propto r^3$：$T_B=4.0\times\left(\dfrac{5.0}{2.0}\right)^{3/2}=%s$ 日。A：誤以為 $T\propto r$；B：誤以為 $T\propto r^2$；C：次方倒轉，用了 $\frac{2}{3}$。' % sf(4 * k),
    r'$T^2\propto r^3$: $T_B=4.0\times\left(\dfrac{5.0}{2.0}\right)^{3/2}=%s$ days. A: $T\propto r$ wrongly assumed; B: $T\propto r^2$ wrongly assumed; C: power inverted ($\frac{2}{3}$ used).' % sf(4 * k)))

# sMC9 中 開普勒比例 r_B
k = 27 ** (2 / 3)
Q.append(mcn(2,
    r'土星的一顆小衞星 P 以半徑 $1.0\times10^{8}$ m 的圓形軌道運行，周期為 1.0 日。另一顆衞星 Q 的周期為 27 日。Q 的軌道半徑是多少？',
    r'A small moon P of Saturn moves in a circular orbit of radius $1.0\times10^{8}$ m with a period of 1.0 day. Another moon Q has a period of 27 days. What is the orbital radius of Q?',
    [1e8 * k, 1e8 * 27 ** 1.5, 1e8 * 27, 1e8 * math.sqrt(27)], 'm', 'A',
    r'$r^3\propto T^2$：$r_Q=1.0\times10^{8}\times27^{2/3}=1.0\times10^{8}\times9=%s$ m。B：次方倒轉，用了 $\frac{3}{2}$；C：誤以為 $r\propto T$；D：誤用 $r\propto\sqrt{T}$。' % sci(1e8 * k, 2),
    r'$r^3\propto T^2$: $r_Q=1.0\times10^{8}\times27^{2/3}=1.0\times10^{8}\times9=%s$ m. B: power inverted ($\frac{3}{2}$ used); C: $r\propto T$ wrongly assumed; D: $r\propto\sqrt{T}$ wrongly used.' % sci(1e8 * k, 2), n=2))

# sMC10 中 衞星動能
m, r = 500, 8.0e6
KE = GMe * m / (2 * r)
Q.append(mcn(2,
    r'一顆質量 500 kg 的衞星以半徑 $8.0\times10^{6}$ m 的圓形軌道繞地球運行。衞星的動能是多少？' + EZ,
    r'A satellite of mass 500 kg moves around the Earth in a circular orbit of radius $8.0\times10^{6}$ m. What is the kinetic energy of the satellite? ' + EE,
    [KE, 2 * KE, math.sqrt(GMe / r) * m / 2, GMe * m / (2 * (r + RE))], 'J', 'B',
    r'$v^2=\dfrac{GM}{r}$，$\text{KE}=\frac{1}{2}mv^2=\dfrac{GMm}{2r}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(500)}{2(8.0\times10^{6})}=%s$ J。A：漏了 $\frac{1}{2}$；C：$v$ 沒有平方；D：誤把 $r$ 當作高度再加地球半徑。' % sci(KE),
    r'$v^2=\dfrac{GM}{r}$, $\text{KE}=\frac{1}{2}mv^2=\dfrac{GMm}{2r}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(500)}{2(8.0\times10^{6})}=%s$ J. A: $\frac{1}{2}$ omitted; C: $v$ not squared; D: $r$ wrongly taken as the height and the Earth’s radius added.' % sci(KE)))

# sMC11 中 角速度
r = 7.5e6
w = math.sqrt(GMe / r ** 3)
Q.append(mcn(2,
    r'一顆衞星以半徑 $7.5\times10^{6}$ m 的圓形軌道繞地球運行。衞星的角速度是多少？' + EZ,
    r'A satellite moves around the Earth in a circular orbit of radius $7.5\times10^{6}$ m. What is the angular speed of the satellite? ' + EE,
    [w, math.sqrt(GMe / r ** 2), w / (2 * PI), w * 2 * PI], 'w', 'C',
    r'$\dfrac{GMm}{r^2}=mr\omega^2$，$\omega=\sqrt{\dfrac{GM}{r^3}}=%s$ rad s$^{-1}$。A：誤用 $\sqrt{GM/r^2}$；B：除了 $2\pi$（是每秒轉數）；D：多乘了 $2\pi$。' % sci(w),
    r'$\dfrac{GMm}{r^2}=mr\omega^2$, $\omega=\sqrt{\dfrac{GM}{r^3}}=%s$ rad s$^{-1}$. A: $\sqrt{GM/r^2}$ wrongly used; B: divided by $2\pi$ (revolutions per second); D: wrongly multiplied by $2\pi$.' % sci(w)))

# sMC12 中 每日繞地球圈數
r = 6.90e6
t = 2 * PI * math.sqrt(r ** 3 / GMe)
n1 = DAY / t
n2 = DAY / (2 * PI * math.sqrt((r + RE) ** 3 / GMe))
Q.append(mcn(2,
    r'一顆衞星以半徑 $6.90\times10^{6}$ m 的圓形軌道繞地球運行。衞星每日（24 小時）大約繞地球多少圈？' + EZ,
    r'A satellite moves around the Earth in a circular orbit of radius $6.90\times10^{6}$ m. About how many revolutions does it make around the Earth each day (24 hours)? ' + EE,
    [n1, n2, n1 * 2 * PI, 1.0], '', 'D',
    r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}=%s$ s；圈數 $=\dfrac{86400}{%s}=%s$。A：誤把 $r$ 當作高度再加地球半徑；B：漏了 $2\pi$；C：誤以為所有衞星都與地球自轉同步。' % (sf(t), sf(t), sf(n1)),
    r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}=%s$ s; number of revolutions $=\dfrac{86400}{%s}=%s$. A: $r$ wrongly taken as the height and the Earth’s radius added; B: $2\pi$ omitted; C: all satellites wrongly assumed to be synchronised with the Earth’s rotation.' % (sf(t), sf(t), sf(n1))))

# sMC13 中 h = 0.5R 的向心加速度（原為 h = R，與 B10-b5 一題數據相同，改為 0.5R）
Q.append(mcn(2,
    r'一顆衞星在離地面高度等於地球半徑一半處作圓周運動。地球表面的重力加速度為 9.81 m s$^{-2}$。衞星的向心加速度是多少？',
    r'A satellite moves in a circular orbit at a height above the ground equal to half the radius of the Earth. The acceleration due to gravity on the Earth’s surface is 9.81 m s$^{-2}$. What is the centripetal acceleration of the satellite?',
    [G0 / 1.5 ** 2, G0 / 1.5, G0 / 0.5 ** 2, 0.0], 'a', 'A',
    r'向心加速度 = 該處的重力加速度。$r=R+0.5R=1.5R$，$g\propto\dfrac{1}{r^2}$：$a=\dfrac{9.81}{1.5^2}=%s$ m s$^{-2}$。B：誤以為 $g\propto\dfrac{1}{r}$；C：誤用高度 $0.5R$ 作 $r$；D：誤以為衞星「失重」所以加速度為零。' % sf(G0 / 1.5 ** 2),
    r'The centripetal acceleration equals the acceleration due to gravity there. $r=R+0.5R=1.5R$ and $g\propto\dfrac{1}{r^2}$: $a=\dfrac{9.81}{1.5^2}=%s$ m s$^{-2}$. B: $g\propto\dfrac{1}{r}$ wrongly assumed; C: the height $0.5R$ wrongly used as $r$; D: “weightlessness” wrongly taken to mean zero acceleration.' % sf(G0 / 1.5 ** 2)))

# sMC14 中 周期 3.0 h 與 81 h → 半徑比（原為 1.5 h 與 12 h，與 B10-b3 重複，改數據）
k = (81 / 3.0) ** (2 / 3)
assert abs(k - 9) < 1e-9
Q.append(mc(2,
    r'衞星 A 和 B 以圓形軌道繞地球運行，周期分別為 3.0 小時和 81 小時。B 的軌道半徑是 A 的多少倍？',
    r'Satellites A and B move around the Earth in circular orbits with periods of 3.0 hours and 81 hours respectively. The orbital radius of B is how many times that of A?',
    '9', ['27', r'$3\sqrt{3}$', '729'], 'B',
    r'$r^3\propto T^2$：$\dfrac{r_B}{r_A}=\left(\dfrac{81}{3.0}\right)^{2/3}=27^{2/3}=9$。A：誤以為 $r\propto T$；C：誤用 $r\propto\sqrt{T}$；D：誤用 $r\propto T^2$。',
    r'$r^3\propto T^2$: $\dfrac{r_B}{r_A}=\left(\dfrac{81}{3.0}\right)^{2/3}=27^{2/3}=9$. A: $r\propto T$ wrongly assumed; C: $r\propto\sqrt{T}$ wrongly used; D: $r\propto T^2$ wrongly used.'))

# sMC15 難 速率減半 → 周期
Q.append(mc(3,
    r'一顆衞星以周期 $T$ 在圓形軌道上繞地球運行。若要把它移到另一條圓形軌道上，使它的速率變為原來的一半，新軌道上的周期是多少？',
    r'A satellite moves around the Earth in a circular orbit with period $T$. It is to be moved to another circular orbit in which its speed is half of the original. What is its period in the new orbit?',
    r'$8T$', [r'$2T$', r'$4T$', r'$\dfrac{T}{8}$'], 'C',
    r'$v\propto\dfrac{1}{\sqrt{r}}$：速率減半，$r$ 變為 $4r$。$T=\dfrac{2\pi r}{v}$：$T^\prime=\dfrac{2\pi(4r)}{v/2}=8T$（或用 $T\propto r^{3/2}=4^{3/2}=8$）。A：只考慮速率減半；B：只考慮半徑變為 4 倍；D：比例倒轉。',
    r'$v\propto\dfrac{1}{\sqrt{r}}$: halving the speed makes $r$ become $4r$. $T=\dfrac{2\pi r}{v}$: $T^\prime=\dfrac{2\pi(4r)}{v/2}=8T$ (or $T\propto r^{3/2}$: $4^{3/2}=8$). A: only the halved speed considered; B: only the 4 times radius considered; D: ratio inverted.'))

# sMC16 難 兩衞星再次對齊
TA = 2.0
TB = TA * 4 ** 1.5
tt = 1 / (1 / TA - 1 / TB)
Q.append(mcn(3,
    r'衞星 A 和 B 在同一平面上沿相同方向繞地球作圓周運動。A 的周期為 2.0 小時，B 的軌道半徑是 A 的 4 倍。在某一刻，A、B 和地心排成一直線，且 A 和 B 在地球的同一邊。A、B 和地心最少再經過多少時間才會再次以這樣的方式排成一直線？',
    r'Satellites A and B move around the Earth in circular orbits in the same plane and in the same direction. The period of A is 2.0 hours and the orbital radius of B is 4 times that of A. At a certain instant, A, B and the Earth’s centre are in a straight line with A and B on the same side of the Earth. What is the minimum time until they are next in a straight line in the same way?',
    [tt, TB - TA, 1 / (1 / TA + 1 / TB), TB], 'h', 'D',
    r'$T_B=2.0\times4^{3/2}=%s$ 小時。A 要比 B 多轉一圈：$\dfrac{t}{T_A}-\dfrac{t}{T_B}=1$，$t=\dfrac{1}{\frac{1}{2.0}-\frac{1}{16}}=%s$ 小時。A：把兩個周期相減；B：誤把角速度相加（兩者反向運動才適用）；C：誤以為要等 B 轉一圈。' % (sf(TB, 2), sf(tt)),
    r'$T_B=2.0\times4^{3/2}=%s$ hours. A must make one more revolution than B: $\dfrac{t}{T_A}-\dfrac{t}{T_B}=1$, $t=\dfrac{1}{\frac{1}{2.0}-\frac{1}{16}}=%s$ hours. A: periods subtracted; B: angular speeds added (only for opposite directions); C: waiting for B to make one revolution.' % (sf(TB, 2), sf(tt))))

# sMC17 難 判斷：2r 的動能、速率、周期
Q.append(mst(3,
    r'衞星 P 以半徑 $r$ 的圓形軌道繞地球運行，速率為 $v$，周期為 $T$，動能為 $E$。另一顆質量相同的衞星 Q 以半徑 $2r$ 的圓形軌道繞地球運行。下列哪些陳述是正確的？\\(1) Q 的動能為 $\dfrac{E}{2}$。\\(2) Q 的速率為 $\dfrac{v}{\sqrt{2}}$。\\(3) Q 的周期為 $2T$。',
    r'Satellite P moves around the Earth in a circular orbit of radius $r$ with speed $v$, period $T$ and kinetic energy $E$. Another satellite Q of the same mass moves around the Earth in a circular orbit of radius $2r$. Which of the following statements are correct?\\(1) The kinetic energy of Q is $\dfrac{E}{2}$.\\(2) The speed of Q is $\dfrac{v}{\sqrt{2}}$.\\(3) The period of Q is $2T$.',
    '12', ['2', '13', '123'], 'A',
    r'$v\propto\dfrac{1}{\sqrt{r}}$：$v_Q=\dfrac{v}{\sqrt{2}}$，(2) 正確。$\text{KE}=\frac{1}{2}mv^2\propto\dfrac{1}{r}$：$E_Q=\dfrac{E}{2}$，(1) 正確。$T\propto r^{3/2}$：$T_Q=2\sqrt{2}\,T$，(3) 錯。',
    r'$v\propto\dfrac{1}{\sqrt{r}}$: $v_Q=\dfrac{v}{\sqrt{2}}$; (2) is correct. $\text{KE}=\frac{1}{2}mv^2\propto\dfrac{1}{r}$: $E_Q=\dfrac{E}{2}$; (1) is correct. $T\propto r^{3/2}$: $T_Q=2\sqrt{2}\,T$; (3) is wrong.'))

# =====================================================================
# planet SQ（20）
# =====================================================================
T = 'planet'

# PQ1 易 土衞二 → 土星質量
r, Td = 2.38e8, 1.37
t = Td * DAY
M = Mrt(r, t)
v = 2 * PI * r / t
Q.append(sq(1,
    r'土衞二（恩克拉多斯）以半徑 $2.38\times10^{8}$ m 的圓形軌道繞土星運行，周期為 1.37 日，如圖所示（不按比例）。' + GZ,
    r'Enceladus moves around Saturn in a circular orbit of radius $2.38\times10^{8}$ m with a period of 1.37 days, as shown (not to scale). ' + GE,
    [P(1, 1, r'哪一個力為土衞二提供所需的向心力？', r'Which force provides the centripetal force needed by Enceladus?',
       r'土星對土衞二的引力。 \quad 1', r'The gravitational force of Saturn on Enceladus. \quad 1', '1'),
     P(3, 3, r'求土星的質量。', r'Find the mass of Saturn.',
       r'$T=1.37\times86400=%s$ s \quad 1M\\$\dfrac{GMm}{r^2}=\dfrac{4\pi^2mr}{T^2}$，$M=\dfrac{4\pi^2r^3}{GT^2}$ \quad 1M\\$M=\dfrac{4\pi^2(2.38\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg \quad 1A' % (S(t), S(t), sci(M)),
       r'$T=1.37\times86400=%s$ s \quad 1M\\$\dfrac{GMm}{r^2}=\dfrac{4\pi^2mr}{T^2}$, $M=\dfrac{4\pi^2r^3}{GT^2}$ \quad 1M\\$M=\dfrac{4\pi^2(2.38\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg \quad 1A' % (S(t), S(t), sci(M)), '2M+1A'),
     P(2, 2, r'求土衞二的速率。', r'Find the speed of Enceladus.',
       r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(2.38\times10^{8})}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (S(t), S(v)),
       r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(2.38\times10^{8})}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (S(t), S(v)), '1M+1A')],
    **figs(fig_orbit, ('土星', 'Saturn'), ('土衞二', 'Enceladus'), r'$2.38\times10^{8}$ m')))

# PQ2 易 表：木衞一、木衞三、土衞六的 g（原為水星、金星、火星，與 B10-b5 表列題重複，改用三顆衞星）
pl = [('木衞一', 'Io', 8.93e22, 1.82e6), ('木衞三', 'Ganymede', 1.48e23, 2.63e6), ('土衞六', 'Titan', 1.35e23, 2.57e6)]
gl = [G * m_ / r_ ** 2 for _, _, m_, r_ in pl]
ib = max(range(3), key=lambda i: gl[i])
Q.append(sq(1,
    r'下表列出木星及土星的三顆衞星的質量及半徑。' + GZ,
    r'The table lists the masses and radii of three moons of Jupiter and Saturn. ' + GE,
    [P(3, 4, r'求每顆衞星表面的重力加速度。', r'Find the acceleration due to gravity on the surface of each moon.',
       r'$g=\dfrac{GM}{R^2}$ \quad 1M\\木衞一：%s m s$^{-2}$；木衞三：%s m s$^{-2}$ \quad 1A\\土衞六：%s m s$^{-2}$ \quad 1A' % tuple(sf(x) for x in gl),
       r'$g=\dfrac{GM}{R^2}$ \quad 1M\\Io: %s m s$^{-2}$; Ganymede: %s m s$^{-2}$ \quad 1A\\Titan: %s m s$^{-2}$ \quad 1A' % tuple(sf(x) for x in gl), '1M+2A'),
     P(2, 2, r'一名質量 60 kg 的太空人在哪一顆衞星表面的重量最大？求這個重量。', r'On which moon’s surface would an astronaut of mass 60 kg have the greatest weight? Find this weight.',
       r'%s \quad 1\\$W=mg=60\times%s=%s$ N \quad 1A' % (pl[ib][0], sf(gl[ib]), sf(60 * gl[ib])),
       r'%s \quad 1\\$W=mg=60\times%s=%s$ N \quad 1A' % (pl[ib][1], sf(gl[ib]), sf(60 * gl[ib])), '1+1A')],
    **tabf([('衞星', [x[0] for x in pl]), ('質量 / kg', [r'$%s$' % sci(x[2]) for x in pl]), ('半徑 / m', [r'$%s$' % sci(x[3]) for x in pl])],
           [('Moon', [x[1] for x in pl]), ('mass / kg', [r'$%s$' % sci(x[2]) for x in pl]), ('radius / m', [r'$%s$' % sci(x[3]) for x in pl])], cw=2.4, hw=2.4)))

# PQ3 易 金星軌道器
Rv, hv = 6.05e6, 2.5e5
r = Rv + hv
Tm = float(sf(2 * PI * math.sqrt(r ** 3 / (G * 4.87e24)) / 60))
t = Tm * 60
M = Mrt(r, t)
gs_ = G * M / Rv ** 2
Q.append(sq(1,
    r'一艘探測器在金星表面上空 250 km 處繞金星作圓周運動，周期為 %s 分鐘。金星的半徑為 $6.05\times10^{6}$ m。' % sf(Tm) + GZ,
    r'A probe moves in a circular orbit 250 km above the surface of Venus with a period of %s minutes. The radius of Venus is $6.05\times10^{6}$ m. ' % sf(Tm) + GE,
    [P(1, 1, r'求探測器軌道的半徑。', r'Find the radius of the orbit of the probe.',
       r'$r=6.05\times10^{6}+2.5\times10^{5}=%s$ m \quad 1A' % S(r), r'$r=6.05\times10^{6}+2.5\times10^{5}=%s$ m \quad 1A' % S(r), '1A'),
     P(2, 3, r'求金星的質量。', r'Find the mass of Venus.',
       r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(%s)^3}{(6.67\times10^{-11})(%s\times60)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (S(r), sf(Tm), sci(M)),
       r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(%s)^3}{(6.67\times10^{-11})(%s\times60)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (S(r), sf(Tm), sci(M)), '1M+1A'),
     P(2, 2, r'求金星表面的重力加速度。', r'Find the acceleration due to gravity on the surface of Venus.',
       r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(%s)}{(6.05\times10^{6})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sci(M), sf(gs_)),
       r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(%s)}{(6.05\times10^{6})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sci(M), sf(gs_)), '1M+1A')],
    **figs(fig_orbit, ('金星', 'Venus'), ('探測器', 'probe'), '', '250 km', r'$6.05\times10^{6}$ m')))

# PQ4 易 地球與行星 Z
gz = G0 * 2.0 / 1.25 ** 2
Q.append(sq(1,
    r'行星 Z 的質量是地球的 2.0 倍，半徑是地球的 1.25 倍，如圖所示（不按比例）。地球表面的重力加速度為 9.81 m s$^{-2}$。',
    r'Planet Z has 2.0 times the mass of the Earth and 1.25 times its radius, as shown (not to scale). The acceleration due to gravity on the Earth’s surface is 9.81 m s$^{-2}$.',
    [P(2, 2, r'求 Z 表面的重力加速度。', r'Find the acceleration due to gravity on the surface of Z.',
       r'$g\propto\dfrac{M}{R^2}$：$g_Z=9.81\times\dfrac{2.0}{1.25^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gz),
       r'$g\propto\dfrac{M}{R^2}$: $g_Z=9.81\times\dfrac{2.0}{1.25^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gz), '1M+1A'),
     P(1, 1, r'一個質量 5.0 kg 的物體放在 Z 表面。求它的重量。', r'An object of mass 5.0 kg is placed on the surface of Z. Find its weight.',
       r'$W=5.0\times%s=%s$ N \quad 1A' % (sf(gz), sf(5 * gz)), r'$W=5.0\times%s=%s$ N \quad 1A' % (sf(gz), sf(5 * gz)), '1A'),
     P(2, 2, r'一名學生說：「物體在 Z 上比在地球上重，所以它在 Z 上的質量也較大。」這說法是否正確？試解釋。', r'A student says, “The object is heavier on Z than on the Earth, so its mass on Z is also larger.” Is this correct? Explain.',
       r'不正確。 \quad 1\\質量是物體所含物質的多少，不隨位置改變；重量 $mg$ 較大只是因為 Z 表面的 $g$ 較大。 \quad 1',
       r'Incorrect. \quad 1\\Mass is the amount of matter in the object and does not depend on location; the weight $mg$ is larger only because $g$ on Z is larger. \quad 1', '1+1')],
    **figs(fig_two, [(0.8, '', '地球\\\\質量 $M$，半徑 $R$', 'Earth\\\\mass $M$, radius $R$'),
                     (1.0, 'Z', '行星 Z\\\\質量 $2.0M$，半徑 $1.25R$', 'planet Z\\\\mass $2.0M$, radius $1.25R$')])))

# PQ5 易 冥衞一 → 冥王星質量
r, Td = 1.96e7, 6.39
t = Td * DAY
v = 2 * PI * r / t
M = v ** 2 * r / G
Q.append(sq(1,
    r'冥衞一（卡戎）以半徑 $1.96\times10^{7}$ m 的圓形軌道繞冥王星運行，周期為 6.39 日，如圖所示（不按比例）。' + GZ,
    r'Charon moves around Pluto in a circular orbit of radius $1.96\times10^{7}$ m with a period of 6.39 days, as shown (not to scale). ' + GE,
    [P(2, 2, r'求冥衞一的速率。', r'Find the speed of Charon.',
       r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(1.96\times10^{7})}{6.39\times86400}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % S(v),
       r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(1.96\times10^{7})}{6.39\times86400}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % S(v), '1M+1A'),
     P(2, 2, r'由此估算冥王星的質量。', r'Hence estimate the mass of Pluto.',
       r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$，$M=\dfrac{v^2r}{G}$ \quad 1M\\$M=\dfrac{(%s)^2(1.96\times10^{7})}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sf(v), sci(M)),
       r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$, $M=\dfrac{v^2r}{G}$ \quad 1M\\$M=\dfrac{(%s)^2(1.96\times10^{7})}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sf(v), sci(M)), '1M+1A'),
     P(1, 2, r'為甚麼用這方法不能求出冥衞一的質量？', r'Why can this method not find the mass of Charon?',
       r'冥衞一的質量 $m$ 在方程兩邊消去，結果與 $m$ 無關。 \quad 1', r'The mass $m$ of Charon cancels on both sides of the equation, so the result does not depend on $m$. \quad 1', '1')],
    **figs(fig_orbit, ('冥王星', 'Pluto'), ('冥衞一', 'Charon'), r'$1.96\times10^{7}$ m')))

# PQ6 中 T²–r³ 線圖
slope = 4.8e10 / 8e24
M = 4 * PI ** 2 / (G * slope)
t2 = 2.0 * DAY
r2 = (t2 ** 2 / slope) ** (1 / 3)
Q.append(sq(2,
    r'下圖顯示行星 K 的幾顆天然衞星的周期的平方 $T^2$ 與圓形軌道半徑的立方 $r^3$ 的關係。' + GZ,
    r'The graph shows how the square of the period $T^2$ varies with the cube of the circular orbital radius $r^3$ for several moons of planet K. ' + GE,
    [P(1, 2, r'線圖如何顯示 $T^2\propto r^3$？', r'How does the graph show that $T^2\propto r^3$?',
       r'線圖是一條穿過原點的直線。 \quad 1', r'The graph is a straight line passing through the origin. \quad 1', '1'),
     P(2, 2, r'求線圖的斜率。', r'Find the gradient of the graph.',
       r'斜率 $=\dfrac{4.8\times10^{10}}{8.0\times10^{24}}$ \quad 1M\\$=%s$ s$^2$ m$^{-3}$ \quad 1A' % sci(slope, 2),
       r'Gradient $=\dfrac{4.8\times10^{10}}{8.0\times10^{24}}$ \quad 1M\\$=%s$ s$^2$ m$^{-3}$ \quad 1A' % sci(slope, 2), '1M+1A'),
     P(2, 3, r'由此求 K 的質量。', r'Hence find the mass of K.',
       r'$T^2=\dfrac{4\pi^2}{GM}r^3$，斜率 $=\dfrac{4\pi^2}{GM}$ \quad 1M\\$M=\dfrac{4\pi^2}{(6.67\times10^{-11})(%s)}=%s$ kg \quad 1A' % (sci(slope, 2), sci(M)),
       r'$T^2=\dfrac{4\pi^2}{GM}r^3$, gradient $=\dfrac{4\pi^2}{GM}$ \quad 1M\\$M=\dfrac{4\pi^2}{(6.67\times10^{-11})(%s)}=%s$ kg \quad 1A' % (sci(slope, 2), sci(M)), '1M+1A'),
     P(2, 3, r'K 的另一顆衞星的周期為 2.0 日。求它的軌道半徑。', r'Another moon of K has a period of 2.0 days. Find its orbital radius.',
       r'$T^2=(2.0\times86400)^2=%s$ s$^2$；$r^3=\dfrac{T^2}{\text{斜率}}=%s$ m$^3$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(t2 ** 2), sci(t2 ** 2 / slope), sci(r2)),
       r'$T^2=(2.0\times86400)^2=%s$ s$^2$; $r^3=\dfrac{T^2}{\text{gradient}}=%s$ m$^3$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(t2 ** 2), sci(t2 ** 2 / slope), sci(r2)), '1M+1A')],
    **figs(fig_graph, (r'$r^3$ / $10^{24}$ m$^3$', r'$r^3$ / $10^{24}$ m$^3$'), (r'$T^2$ / $10^{10}$ s$^2$', r'$T^2$ / $10^{10}$ s$^2$'), 8, 5,
           lines=[(0, 0, 8, 4.8, '')], pts=[(2.5, 1.5), (5, 3.0), (7.5, 4.5)], u=0.8)))

# PQ7 中 系外行星系統（表）
rb, Tb, rc = 6.0e9, 3.0, 1.5e10
tb = Tb * DAY
Mst = Mrt(rb, tb)
Tc = Tb * (rc / rb) ** 1.5
q = Mst / 2.0e30
Q.append(sq(2,
    r'天文學家觀測到兩顆系外行星 b 和 c 以圓形軌道繞同一顆恆星運行，數據如下表所示。（太陽質量 $=2.0\times10^{30}$ kg；$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）',
    r'Astronomers observe two exoplanets b and c moving in circular orbits around the same star. The data are shown in the table. (mass of the Sun $=2.0\times10^{30}$ kg; $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)',
    [P(3, 3, r'利用行星 b 的數據，求恆星的質量。', r'Using the data of planet b, find the mass of the star.',
       r'$T=3.0\times86400=%s$ s \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(6.0\times10^{9})^3}{(6.67\times10^{-11})(%s)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (S(tb), S(tb), sci(Mst)),
       r'$T=3.0\times86400=%s$ s \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(6.0\times10^{9})^3}{(6.67\times10^{-11})(%s)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (S(tb), S(tb), sci(Mst)), '2M+1A'),
     P(1, 1, r'恆星的質量是太陽質量的多少倍？', r'The mass of the star is how many times the mass of the Sun?',
       r'$\dfrac{%s}{2.0\times10^{30}}=%s$ \quad 1A' % (sci(Mst), sf(q, 2)), r'$\dfrac{%s}{2.0\times10^{30}}=%s$ \quad 1A' % (sci(Mst), sf(q, 2)), '1A'),
     P(2, 2, r'求行星 c 的周期（以日為單位）。', r'Find the period of planet c in days.',
       r'$T^2\propto r^3$：$T_c=3.0\times\left(\dfrac{1.5\times10^{10}}{6.0\times10^{9}}\right)^{3/2}$ \quad 1M\\$=%s$ 日 \quad 1A' % sf(Tc),
       r'$T^2\propto r^3$: $T_c=3.0\times\left(\dfrac{1.5\times10^{10}}{6.0\times10^{9}}\right)^{3/2}$ \quad 1M\\$=%s$ days \quad 1A' % sf(Tc), '1M+1A')],
    **tabf([('行星', ['b', 'c']), ('軌道半徑 / m', [r'$6.0\times10^{9}$', r'$1.5\times10^{10}$']), ('周期 / 日', ['3.0', '?'])],
           [('Planet', ['b', 'c']), ('orbital radius / m', [r'$6.0\times10^{9}$', r'$1.5\times10^{10}$']), ('period / days', ['3.0', '?'])], cw=2.4, hw=3.4)))

# PQ8 中 木衞四 → 木星質量、g、密度
r, Td, RJ = 1.88e9, 16.7, 6.99e7
t = Td * DAY
MJ = Mrt(r, t)
gJ = G * MJ / RJ ** 2
rhoJ = MJ / (4 / 3 * PI * RJ ** 3)
Q.append(sq(2,
    r'木衞四（卡利斯托）以半徑 $1.88\times10^{9}$ m 的圓形軌道繞木星運行，周期為 16.7 日。木星的半徑為 $6.99\times10^{7}$ m。' + GZ,
    r'Callisto moves around Jupiter in a circular orbit of radius $1.88\times10^{9}$ m with a period of 16.7 days. The radius of Jupiter is $6.99\times10^{7}$ m. ' + GE,
    [P(2, 3, r'求木星的質量。', r'Find the mass of Jupiter.',
       r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.88\times10^{9})^3}{(6.67\times10^{-11})(16.7\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(MJ),
       r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.88\times10^{9})^3}{(6.67\times10^{-11})(16.7\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(MJ), '1M+1A'),
     P(2, 2, r'求木星「表面」（雲層頂部）的重力加速度。', r'Find the acceleration due to gravity at the “surface” (cloud tops) of Jupiter.',
       r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(%s)}{(6.99\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sci(MJ), sf(gJ)),
       r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(%s)}{(6.99\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sci(MJ), sf(gJ)), '1M+1A'),
     P(2, 2, r'把木星視為球體，求木星的平均密度。（球體體積 $=\dfrac{4}{3}\pi R^3$）', r'Treating Jupiter as a sphere, find its average density. (Volume of a sphere $=\dfrac{4}{3}\pi R^3$.)',
       r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{%s}{\frac{4}{3}\pi(6.99\times10^{7})^3}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % (sci(MJ), sf(rhoJ)),
       r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{%s}{\frac{4}{3}\pi(6.99\times10^{7})^3}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % (sci(MJ), sf(rhoJ)), '1M+1A')],
    **figs(fig_orbit, ('木星', 'Jupiter'), ('木衞四', 'Callisto'), r'$1.88\times10^{9}$ m')))

# PQ9 中 落體數據表 → g → M → 貼地速率
gp, Rp = 2.6, 2.5e6
hs = [0.50, 1.00, 1.50, 2.00]
ts = [math.sqrt(2 * h_ / gp) for h_ in hs]
tsr = [float(sf(x)) for x in ts]
gcal = 2 * hs[3] / tsr[3] ** 2
Mp = gcal * Rp ** 2 / G
vlow = math.sqrt(gcal * Rp)
Q.append(sq(2,
    r'太空人在一顆沒有大氣的行星表面，把一個小球從不同高度 $h$ 由靜止釋放，量度小球落地所需的時間 $t$。結果如下表所示。行星的半徑為 $2.5\times10^{6}$ m。' + GZ,
    r'On the surface of a planet with no atmosphere, an astronaut releases a small ball from rest at different heights $h$ and measures the time $t$ taken to reach the ground. The results are shown in the table. The radius of the planet is $2.5\times10^{6}$ m. ' + GE,
    [P(2, 2, r'利用 $h=2.00$ m 的數據，求行星表面的重力加速度。', r'Using the data for $h=2.00$ m, find the acceleration due to gravity on the surface of the planet.',
       r'$h=\frac{1}{2}gt^2$：$g=\dfrac{2(2.00)}{%s^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sf(tsr[3]), sf(gcal)),
       r'$h=\frac{1}{2}gt^2$: $g=\dfrac{2(2.00)}{%s^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sf(tsr[3]), sf(gcal)), '1M+1A'),
     P(2, 2, r'求行星的質量。', r'Find the mass of the planet.',
       r'$M=\dfrac{gR^2}{G}=\dfrac{%s(2.5\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(gcal), sci(Mp)),
       r'$M=\dfrac{gR^2}{G}=\dfrac{%s(2.5\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(gcal), sci(Mp)), '1M+1A'),
     P(2, 2, r'求在行星表面附近作圓周運動的衞星的速率。', r'Find the speed of a satellite moving in a circular orbit just above the surface of the planet.',
       r'$mg=\dfrac{mv^2}{R}$，$v=\sqrt{gR}=\sqrt{%s(2.5\times10^{6})}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(gcal), S(vlow)),
       r'$mg=\dfrac{mv^2}{R}$, $v=\sqrt{gR}=\sqrt{%s(2.5\times10^{6})}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(gcal), S(vlow)), '1M+1A')],
    **tabf([('$h$ / m', ['0.50', '1.00', '1.50', '2.00']), ('$t$ / s', [sf(x) for x in tsr])],
           [('$h$ / m', ['0.50', '1.00', '1.50', '2.00']), ('$t$ / s', [sf(x) for x in tsr])], cw=1.6, hw=1.8)))

# PQ10 中 冥王星：g 及上拋高度（原為火星 0.107、0.532，與 B10-b5 一題數據幾乎相同，改為冥王星）
gM = G0 * 0.0022 / 0.19 ** 2
hE = 1.5
hM = hE * G0 / gM
Q.append(sq(2,
    r'矮行星冥王星的質量是地球的 0.0022 倍，半徑是地球的 0.19 倍。地球表面的重力加速度為 9.81 m s$^{-2}$。不計空氣阻力。',
    r'The mass of the dwarf planet Pluto is 0.0022 times that of the Earth and its radius is 0.19 times that of the Earth. The acceleration due to gravity on the Earth’s surface is 9.81 m s$^{-2}$. Neglect air resistance.',
    [P(2, 2, r'求冥王星表面的重力加速度。', r'Find the acceleration due to gravity on the surface of Pluto.',
       r'$g_P=9.81\times\dfrac{0.0022}{0.19^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gM),
       r'$g_P=9.81\times\dfrac{0.0022}{0.19^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gM), '1M+1A'),
     P(2, 3, r'在地球上，一個球以某速率從地面豎直向上拋出，最高升至 1.5 m。若在冥王星上以相同的速率豎直向上拋出同一個球，球最高升至多高？', r'On the Earth, a ball is thrown vertically upwards from the ground with a certain speed and rises to a maximum height of 1.5 m. If the same ball is thrown vertically upwards with the same speed on Pluto, what is the maximum height reached?',
       r'$v^2=2gh$，$u$ 相同，$h\propto\dfrac{1}{g}$ \quad 1M\\$h_P=1.5\times\dfrac{9.81}{%s}=%s$ m \quad 1A' % (sf(gM), sf(hM)),
       r'$v^2=2gh$; with the same $u$, $h\propto\dfrac{1}{g}$ \quad 1M\\$h_P=1.5\times\dfrac{9.81}{%s}=%s$ m \quad 1A' % (sf(gM), sf(hM)), '1M+1A'),
     P(1, 2, r'球在冥王星上的質量與在地球上的質量是否相同？', r'Is the mass of the ball on Pluto the same as that on the Earth?',
       r'相同；質量不隨位置改變（改變的只是重量）。 \quad 1', r'Yes; mass does not change with location (only the weight changes). \quad 1', '1')],
    **figs(fig_two, [(1.0, '', '地球', 'Earth'), (0.19, '', '冥王星', 'Pluto')])))

# PQ11 中 金星及火星 r = 2R 的探測器（表）
data = [('金星', 'Venus', 4.87e24, 6.05e6), ('火星', 'Mars', 6.42e23, 3.39e6)]
vv = [math.sqrt(G * m_ / (2 * r_)) for _, _, m_, r_ in data]
tt_ = [2 * PI * 2 * r_ / v_ / 3600 for (_, _, m_, r_), v_ in zip(data, vv)]
Q.append(sq(2,
    r'太空機構計劃把兩艘探測器分別送到金星及火星上空，每艘探測器的圓形軌道半徑都等於所環繞行星半徑的 2 倍。兩顆行星的數據如下表所示。' + GZ,
    r'A space agency plans to send two probes to Venus and Mars respectively. The radius of the circular orbit of each probe is twice the radius of the planet it orbits. The data of the two planets are shown in the table. ' + GE,
    [P(3, 3, r'求兩艘探測器的速率。', r'Find the speeds of the two probes.',
       r'$v=\sqrt{\dfrac{GM}{2R}}$ \quad 1M\\金星：$v=%s$ m s$^{-1}$ \quad 1A\\火星：$v=%s$ m s$^{-1}$ \quad 1A' % (S(vv[0]), S(vv[1])),
       r'$v=\sqrt{\dfrac{GM}{2R}}$ \quad 1M\\Venus: $v=%s$ m s$^{-1}$ \quad 1A\\Mars: $v=%s$ m s$^{-1}$ \quad 1A' % (S(vv[0]), S(vv[1])), '1M+2A'),
     P(2, 3, r'求兩艘探測器的周期（以小時為單位）。', r'Find the periods of the two probes in hours.',
       r'$T=\dfrac{2\pi(2R)}{v}$ \quad 1M\\金星：%s 小時；火星：%s 小時 \quad 1A' % (sf(tt_[0]), sf(tt_[1])),
       r'$T=\dfrac{2\pi(2R)}{v}$ \quad 1M\\Venus: %s hours; Mars: %s hours \quad 1A' % (sf(tt_[0]), sf(tt_[1])), '1M+1A'),
     P(1, 2, r'兩艘探測器的軌道半徑都是行星半徑的 2 倍，為何速率不同？', r'Both orbital radii are twice the radius of the planet. Why are the speeds different?',
       r'$v=\sqrt{GM/r}$ 取決於行星質量及實際軌道半徑；兩者的 $M$ 和 $R$ 都不同（金星的 $M/R$ 較大），所以速率不同。 \quad 1',
       r'$v=\sqrt{GM/r}$ depends on the mass of the planet and the actual orbital radius; $M$ and $R$ of the two planets are different ($M/R$ of Venus is larger), so the speeds differ. \quad 1', '1')],
    **tabf([('行星', ['金星', '火星']), ('質量 / kg', [r'$4.87\times10^{24}$', r'$6.42\times10^{23}$']), ('半徑 / m', [r'$6.05\times10^{6}$', r'$3.39\times10^{6}$'])],
           [('Planet', ['Venus', 'Mars']), ('mass / kg', [r'$4.87\times10^{24}$', r'$6.42\times10^{23}$']), ('radius / m', [r'$6.05\times10^{6}$', r'$3.39\times10^{6}$'])], cw=2.4, hw=2.4)))

# PQ12 中 由金星軌道求太陽質量及火星年（原用地球軌道，與 B10-b6 MC10 重複，改用金星）
r, t = 1.08e11, 225 * DAY
vE = 2 * PI * r / t
Ms = Mrt(r, t)
TMa = 225 * (2.28e11 / r) ** 1.5
Q.append(sq(2,
    r'金星以半徑 $1.08\times10^{11}$ m 的圓形軌道繞太陽運行，周期為 225 日；火星的軌道半徑為 $2.28\times10^{11}$ m（假設亦為圓形）。' + GZ,
    r'Venus moves around the Sun in a circular orbit of radius $1.08\times10^{11}$ m with a period of 225 days. The orbital radius of Mars is $2.28\times10^{11}$ m (assume it is also circular). ' + GE,
    [P(2, 2, r'求金星繞太陽運行的速率。', r'Find the speed of Venus around the Sun.',
       r'$v=\dfrac{2\pi(1.08\times10^{11})}{225\times86400}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % S(vE),
       r'$v=\dfrac{2\pi(1.08\times10^{11})}{225\times86400}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % S(vE), '1M+1A'),
     P(2, 2, r'由此求太陽的質量。', r'Hence find the mass of the Sun.',
       r'$M=\dfrac{v^2r}{G}=\dfrac{(%s)^2(1.08\times10^{11})}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (S(vE), sci(Ms)),
       r'$M=\dfrac{v^2r}{G}=\dfrac{(%s)^2(1.08\times10^{11})}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (S(vE), sci(Ms)), '1M+1A'),
     P(2, 2, r'求火星繞太陽運行的周期（以日為單位）。', r'Find the period of Mars around the Sun in days.',
       r'$T^2\propto r^3$：$T=225\times\left(\dfrac{2.28}{1.08}\right)^{3/2}$ \quad 1M\\$=%s$ 日 \quad 1A' % sf(TMa),
       r'$T^2\propto r^3$: $T=225\times\left(\dfrac{2.28}{1.08}\right)^{3/2}$ \quad 1M\\$=%s$ days \quad 1A' % sf(TMa), '1M+1A')]))

# PQ13 中 火星密度 → 同密度行星的 g（原為地球數據，與 B10-b5 兩題重複，改為火星）
gMa13, RMa13, k13 = 3.71, 3.39e6, 2.5
Mg = gMa13 * RMa13 ** 2 / G
rhoE = Mg / (4 / 3 * PI * RMa13 ** 3)
g13 = gMa13 * k13
Q.append(sq(2,
    r'火星表面的重力加速度為 3.71 m s$^{-2}$，火星半徑為 $3.39\times10^{6}$ m。（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$；球體體積 $=\dfrac{4}{3}\pi R^3$）',
    r'The acceleration due to gravity on the surface of Mars is 3.71 m s$^{-2}$ and the radius of Mars is $3.39\times10^{6}$ m. ($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; volume of a sphere $=\dfrac{4}{3}\pi R^3$)',
    [P(2, 2, r'由這些數據求火星的質量。', r'Find the mass of Mars from these data.',
       r'$g=\dfrac{GM}{R^2}$，$M=\dfrac{3.71(3.39\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(Mg),
       r'$g=\dfrac{GM}{R^2}$, $M=\dfrac{3.71(3.39\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(Mg), '1M+1A'),
     P(2, 2, r'把火星視為球體，求火星的平均密度。', r'Treating Mars as a sphere, find its average density.',
       r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sf(rhoE),
       r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sf(rhoE), '1M+1A'),
     P(2, 3, r'某行星的平均密度與火星相同，但半徑是火星的 2.5 倍。求它表面的重力加速度。', r'A planet has the same average density as Mars but 2.5 times its radius. Find the acceleration due to gravity on its surface.',
       r'$g=\dfrac{G\rho\frac{4}{3}\pi R^3}{R^2}=\frac{4}{3}\pi G\rho R\propto R$ \quad 1M\\$g=3.71\times2.5=%s$ m s$^{-2}$ \quad 1A' % sf(g13),
       r'$g=\dfrac{G\rho\frac{4}{3}\pi R^3}{R^2}=\frac{4}{3}\pi G\rho R\propto R$ \quad 1M\\$g=3.71\times2.5=%s$ m s$^{-2}$ \quad 1A' % sf(g13), '1M+1A')]))

# PQ14 中 天衞四 → 天王星
r, Td, RU = 5.84e8, 13.5, 2.56e7
t = Td * DAY
MU = Mrt(r, t)
ac = 4 * PI ** 2 * r / t ** 2
gU = G * MU / RU ** 2
Q.append(sq(2,
    r'天衞四（奧伯倫）以半徑 $5.84\times10^{8}$ m 的圓形軌道繞天王星運行，周期為 13.5 日，如圖所示（不按比例）。天王星的半徑為 $2.56\times10^{7}$ m。' + GZ,
    r'Oberon moves around Uranus in a circular orbit of radius $5.84\times10^{8}$ m with a period of 13.5 days, as shown (not to scale). The radius of Uranus is $2.56\times10^{7}$ m. ' + GE,
    [P(2, 2, r'求天衞四的向心加速度。', r'Find the centripetal acceleration of Oberon.',
       r'$a=r\omega^2=\dfrac{4\pi^2r}{T^2}=\dfrac{4\pi^2(5.84\times10^{8})}{(13.5\times86400)^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sci(ac),
       r'$a=r\omega^2=\dfrac{4\pi^2r}{T^2}=\dfrac{4\pi^2(5.84\times10^{8})}{(13.5\times86400)^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sci(ac), '1M+1A'),
     P(2, 2, r'由此求天王星的質量。', r'Hence find the mass of Uranus.',
       r'$\dfrac{GM}{r^2}=a$，$M=\dfrac{ar^2}{G}=\dfrac{(%s)(5.84\times10^{8})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(ac), sci(MU)),
       r'$\dfrac{GM}{r^2}=a$, $M=\dfrac{ar^2}{G}=\dfrac{(%s)(5.84\times10^{8})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(ac), sci(MU)), '1M+1A'),
     P(2, 2, r'求天王星雲層頂部（距中心 $2.56\times10^{7}$ m）的重力加速度。', r'Find the acceleration due to gravity at the cloud tops of Uranus ($2.56\times10^{7}$ m from its centre).',
       r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(%s)}{(2.56\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sci(MU), sf(gU)),
       r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(%s)}{(2.56\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sci(MU), sf(gU)), '1M+1A')],
    **figs(fig_orbit, ('天王星', 'Uranus'), ('天衞四', 'Oberon'), r'$5.84\times10^{8}$ m')))

# PQ15 中 三顆衞星數據表：T²/r³ 相同
Mx = 5.0e26
rs = [2.0e8, 4.5e8, 8.0e8]
Ts = [2 * PI * math.sqrt(x ** 3 / (G * Mx)) / DAY for x in rs]
Tsr = [float(sf(x)) for x in Ts]
ks = [(T_ * DAY) ** 2 / x ** 3 for T_, x in zip(Tsr, rs)]
Mcal = 4 * PI ** 2 / (G * ks[0])
r4 = 1.2e9
T4 = Tsr[0] * (r4 / rs[0]) ** 1.5
Q.append(sq(2,
    r'行星 X 有三顆天然衞星 A、B 和 C，各以圓形軌道運行。它們的軌道半徑 $r$ 及周期 $T$ 如下表所示。' + GZ,
    r'Planet X has three moons A, B and C, each moving in a circular orbit. Their orbital radii $r$ and periods $T$ are shown in the table. ' + GE,
    [P(2, 3, r'計算 A 和 C 的 $\dfrac{T^2}{r^3}$（$T$ 以 s 為單位），並說明結果顯示甚麼。', r'Calculate $\dfrac{T^2}{r^3}$ for A and C (with $T$ in s) and state what the results show.',
       r'A：$%s$ s$^2$ m$^{-3}$；C：$%s$ s$^2$ m$^{-3}$ \quad 1A\\兩者（在誤差內）相等，顯示 $T^2\propto r^3$。 \quad 1' % (sci(ks[0]), sci(ks[2])),
       r'A: $%s$ s$^2$ m$^{-3}$; C: $%s$ s$^2$ m$^{-3}$ \quad 1A\\They are equal (within error), showing that $T^2\propto r^3$. \quad 1' % (sci(ks[0]), sci(ks[2])), '1A+1'),
     P(2, 2, r'求 X 的質量。', r'Find the mass of X.',
       r'$\dfrac{T^2}{r^3}=\dfrac{4\pi^2}{GM}$，$M=\dfrac{4\pi^2}{(6.67\times10^{-11})(%s)}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(ks[0]), sci(Mcal)),
       r'$\dfrac{T^2}{r^3}=\dfrac{4\pi^2}{GM}$, $M=\dfrac{4\pi^2}{(6.67\times10^{-11})(%s)}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(ks[0]), sci(Mcal)), '1M+1A'),
     P(2, 2, r'第四顆衞星 D 的軌道半徑為 $1.2\times10^{9}$ m。求 D 的周期（以日為單位）。', r'A fourth moon D has an orbital radius of $1.2\times10^{9}$ m. Find the period of D in days.',
       r'$T_D=%s\times\left(\dfrac{1.2\times10^{9}}{2.0\times10^{8}}\right)^{3/2}$ \quad 1M\\$=%s$ 日 \quad 1A' % (sf(Tsr[0]), sf(T4)),
       r'$T_D=%s\times\left(\dfrac{1.2\times10^{9}}{2.0\times10^{8}}\right)^{3/2}$ \quad 1M\\$=%s$ days \quad 1A' % (sf(Tsr[0]), sf(T4)), '1M+1A')],
    **tabf([('衞星', ['A', 'B', 'C']), ('$r$ / m', [r'$2.0\times10^{8}$', r'$4.5\times10^{8}$', r'$8.0\times10^{8}$']), ('$T$ / 日', [sf(x) for x in Tsr])],
           [('Moon', ['A', 'B', 'C']), ('$r$ / m', [r'$2.0\times10^{8}$', r'$4.5\times10^{8}$', r'$8.0\times10^{8}$']), ('$T$ / days', [sf(x) for x in Tsr])], cw=2.2, hw=2.0)))

# PQ16 難 由 g 及衞星求行星半徑及密度
gp, r, Td = 4.5, 2.2e8, 3.6
t = Td * DAY
GM = 4 * PI ** 2 * r ** 3 / t ** 2
R = math.sqrt(GM / gp)
M = GM / G
rho = M / (4 / 3 * PI * R ** 3)
Q.append(sq(3,
    r'一艘登陸器在行星 Y 表面量得重力加速度為 4.5 m s$^{-2}$。Y 有一顆天然衞星以半徑 $2.2\times10^{8}$ m 的圓形軌道運行，周期為 3.6 日。' + GZ,
    r'A lander measures the acceleration due to gravity on the surface of planet Y to be 4.5 m s$^{-2}$. A moon of Y moves in a circular orbit of radius $2.2\times10^{8}$ m with a period of 3.6 days. ' + GE,
    [P(2, 3, r'求 Y 的質量。', r'Find the mass of Y.',
       r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(2.2\times10^{8})^3}{(6.67\times10^{-11})(3.6\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M),
       r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(2.2\times10^{8})^3}{(6.67\times10^{-11})(3.6\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M), '1M+1A'),
     P(2, 2, r'求 Y 的半徑。', r'Find the radius of Y.',
       r'$g=\dfrac{GM}{R^2}$，$R=\sqrt{\dfrac{GM}{g}}=\sqrt{\dfrac{(6.67\times10^{-11})(%s)}{4.5}}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(M), sci(R)),
       r'$g=\dfrac{GM}{R^2}$, $R=\sqrt{\dfrac{GM}{g}}=\sqrt{\dfrac{(6.67\times10^{-11})(%s)}{4.5}}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(M), sci(R)), '1M+1A'),
     P(2, 2, r'把 Y 視為球體，求 Y 的平均密度，並與地球的平均密度（約 5500 kg m$^{-3}$）比較。（球體體積 $=\dfrac{4}{3}\pi R^3$）', r'Treating Y as a sphere, find its average density and compare it with that of the Earth (about 5500 kg m$^{-3}$). (Volume of a sphere $=\dfrac{4}{3}\pi R^3$.)',
       r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=%s$ kg m$^{-3}$ \quad 1A\\比地球的%s。 \quad 1' % (sf(rho), '小' if rho < 5500 else '大'),
       r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=%s$ kg m$^{-3}$ \quad 1A\\It is %s than that of the Earth. \quad 1' % (sf(rho), 'smaller' if rho < 5500 else 'larger'), '1A+1')]))

# PQ17 難 貼地軌道 → 密度
TA, TB = 1.4, 2.8
rA = 3 * PI / (G * (TA * 3600) ** 2)
Q.append(sq(3,
    r'探測器 P 在行星 A 表面附近作圓周運動，周期為 1.4 小時；探測器 Q 在行星 B 表面附近作圓周運動，周期為 2.8 小時。兩個探測器的軌道半徑都可視為等於所環繞行星的半徑，而行星都可視為均勻球體。（球體體積 $=\dfrac{4}{3}\pi R^3$）' + GZ,
    r'Probe P moves in a circular orbit just above the surface of planet A with a period of 1.4 hours. Probe Q moves in a circular orbit just above the surface of planet B with a period of 2.8 hours. The orbital radius of each probe can be taken as the radius of the planet it orbits, and both planets can be treated as uniform spheres. (Volume of a sphere $=\dfrac{4}{3}\pi R^3$.) ' + GE,
    [P(2, 3, r'證明行星的平均密度 $\rho=\dfrac{3\pi}{GT^2}$，其中 $T$ 為探測器的周期。', r'Show that the average density of a planet is $\rho=\dfrac{3\pi}{GT^2}$, where $T$ is the period of the probe.',
       r'$\dfrac{GMm}{R^2}=\dfrac{4\pi^2mR}{T^2}$，$M=\dfrac{4\pi^2R^3}{GT^2}$ \quad 1M\\$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{3\pi}{GT^2}$ \quad 1',
       r'$\dfrac{GMm}{R^2}=\dfrac{4\pi^2mR}{T^2}$, $M=\dfrac{4\pi^2R^3}{GT^2}$ \quad 1M\\$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{3\pi}{GT^2}$ \quad 1', '1M+1'),
     P(1, 2, r'求行星 A 的平均密度。', r'Find the average density of planet A.',
       r'$\rho_A=\dfrac{3\pi}{(6.67\times10^{-11})(1.4\times3600)^2}=%s$ kg m$^{-3}$ \quad 1A' % sf(rA),
       r'$\rho_A=\dfrac{3\pi}{(6.67\times10^{-11})(1.4\times3600)^2}=%s$ kg m$^{-3}$ \quad 1A' % sf(rA), '1A'),
     P(1, 1, r'求 A 與 B 的平均密度之比。', r'Find the ratio of the average density of A to that of B.',
       r'$\rho\propto\dfrac{1}{T^2}$：$\rho_A:\rho_B=\left(\dfrac{2.8}{1.4}\right)^2=4:1$ \quad 1A', r'$\rho\propto\dfrac{1}{T^2}$: $\rho_A:\rho_B=\left(\dfrac{2.8}{1.4}\right)^2=4:1$ \quad 1A', '1A'),
     P(2, 2, r'一名學生說：「行星越大，貼近表面運行的探測器的周期一定越長。」根據 (a) 的結果評論這說法。', r'A student says, “The larger the planet, the longer the period of a probe orbiting just above its surface must be.” Comment on this statement using the result of (a).',
       r'不正確。 \quad 1\\$T=\sqrt{\dfrac{3\pi}{G\rho}}$ 只取決於行星的密度，與半徑無關；密度相同的大、小行星，貼地探測器的周期相同。 \quad 1',
       r'Incorrect. \quad 1\\$T=\sqrt{\dfrac{3\pi}{G\rho}}$ depends only on the density of the planet, not on its radius; a large and a small planet of the same density give the same period. \quad 1', '1+1')]))

# PQ18 難 平拋 → g → M → 貼地速率
u, H, X, Rp = 5.0, 1.8, 4.2, 4.0e6
tf = X / u
gp = 2 * H / tf ** 2
Mp = gp * Rp ** 2 / G
vl = math.sqrt(gp * Rp)
Q.append(sq(3,
    r'太空人在行星 X 表面上，把一個小球從離地 1.8 m 處以 5.0 m s$^{-1}$ 水平拋出。小球落在拋出點正下方的地面位置以外 4.2 m 處。X 沒有大氣，半徑為 $4.0\times10^{6}$ m。' + GZ,
    r'On the surface of planet X, an astronaut throws a small ball horizontally at 5.0 m s$^{-1}$ from a height of 1.8 m above the ground. The ball lands 4.2 m from the point on the ground directly below the point of projection. X has no atmosphere and its radius is $4.0\times10^{6}$ m. ' + GE,
    [P(1, 1, r'求小球的飛行時間。', r'Find the time of flight of the ball.',
       r'$t=\dfrac{4.2}{5.0}=%s$ s \quad 1A' % sf(tf, 2), r'$t=\dfrac{4.2}{5.0}=%s$ s \quad 1A' % sf(tf, 2), '1A'),
     P(2, 2, r'求 X 表面的重力加速度。', r'Find the acceleration due to gravity on the surface of X.',
       r'$1.8=\frac{1}{2}g(%s)^2$ \quad 1M\\$g=%s$ m s$^{-2}$ \quad 1A' % (sf(tf, 2), sf(gp)),
       r'$1.8=\frac{1}{2}g(%s)^2$ \quad 1M\\$g=%s$ m s$^{-2}$ \quad 1A' % (sf(tf, 2), sf(gp)), '1M+1A'),
     P(2, 2, r'求 X 的質量。', r'Find the mass of X.',
       r'$M=\dfrac{gR^2}{G}=\dfrac{%s(4.0\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(gp), sci(Mp)),
       r'$M=\dfrac{gR^2}{G}=\dfrac{%s(4.0\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(gp), sci(Mp)), '1M+1A'),
     P(2, 2, r'太空人回程時，太空船先在 X 表面附近作圓周運動。求太空船所需的速率。', r'On the return journey, the spacecraft first moves in a circular orbit just above the surface of X. Find the speed required.',
       r'$mg=\dfrac{mv^2}{R}$，$v=\sqrt{gR}$ \quad 1M\\$v=\sqrt{%s(4.0\times10^{6})}=%s$ m s$^{-1}$ \quad 1A' % (sf(gp), S(vl)),
       r'$mg=\dfrac{mv^2}{R}$, $v=\sqrt{gR}$ \quad 1M\\$v=\sqrt{%s(4.0\times10^{6})}=%s$ m s$^{-1}$ \quad 1A' % (sf(gp), S(vl)), '1M+1A')]))

# PQ19 難 超級地球
gP = G0 * 5.0 / 1.6 ** 2
vr = math.sqrt(5.0 / 1.6)
Q.append(sq(3,
    r'一顆「超級地球」行星 P 的質量是地球的 5.0 倍，半徑是地球的 1.6 倍，如圖所示（不按比例）。地球表面的重力加速度為 9.81 m s$^{-2}$。',
    r'A “super-Earth” planet P has 5.0 times the mass of the Earth and 1.6 times its radius, as shown (not to scale). The acceleration due to gravity on the Earth’s surface is 9.81 m s$^{-2}$.',
    [P(2, 2, r'求 P 表面的重力加速度。', r'Find the acceleration due to gravity on the surface of P.',
       r'$g_P=9.81\times\dfrac{5.0}{1.6^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gP),
       r'$g_P=9.81\times\dfrac{5.0}{1.6^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gP), '1M+1A'),
     P(2, 2, r'衞星 S$_1$ 在 P 表面附近作圓周運動，衞星 S$_2$ 在地球表面附近作圓周運動。求 S$_1$ 與 S$_2$ 的速率之比。', r'Satellite S$_1$ moves in a circular orbit just above the surface of P and satellite S$_2$ moves in a circular orbit just above the Earth’s surface. Find the ratio of the speed of S$_1$ to that of S$_2$.',
       r'$v=\sqrt{\dfrac{GM}{R}}$ \quad 1M\\$\dfrac{v_1}{v_2}=\sqrt{\dfrac{5.0}{1.6}}=%s$ \quad 1A' % sf(vr),
       r'$v=\sqrt{\dfrac{GM}{R}}$ \quad 1M\\$\dfrac{v_1}{v_2}=\sqrt{\dfrac{5.0}{1.6}}=%s$ \quad 1A' % sf(vr), '1M+1A'),
     P(3, 3, r'一名學生說：「若一顆衞星繞 P 運行的軌道半徑與月球繞地球運行的軌道半徑相同，它的周期會是月球周期的 $\dfrac{1}{5}$。」這說法是否正確？試計算加以說明。', r'A student says, “If a moon orbits P with the same orbital radius as that of the Moon around the Earth, its period will be $\dfrac{1}{5}$ of the period of the Moon.” Is this correct? Support your answer with a calculation.',
       r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}\propto\dfrac{1}{\sqrt{M}}$（$r$ 相同） \quad 1M\\$\dfrac{T_P}{T_\text{月}}=\dfrac{1}{\sqrt{5.0}}=%s$ \quad 1A\\所以不正確，周期是月球的 %s 倍，不是 $\frac{1}{5}$。 \quad 1' % (sf(1 / math.sqrt(5)), sf(1 / math.sqrt(5))),
       r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}\propto\dfrac{1}{\sqrt{M}}$ (same $r$) \quad 1M\\$\dfrac{T_P}{T_\text{Moon}}=\dfrac{1}{\sqrt{5.0}}=%s$ \quad 1A\\So it is incorrect: the period is %s times that of the Moon, not $\frac{1}{5}$. \quad 1' % (sf(1 / math.sqrt(5)), sf(1 / math.sqrt(5))), '1M+1A+1')],
    **figs(fig_two, [(0.8, '', '地球\\\\質量 $M$，半徑 $R$', 'Earth\\\\mass $M$, radius $R$'), (1.28, 'P', '行星 P\\\\質量 $5.0M$，半徑 $1.6R$', 'planet P\\\\mass $5.0M$, radius $1.6R$')])))

# PQ20 難 地球與月球質量比
rm, Tmh = 1.94e6, 2.20
Mmoon = Mrt(rm, Tmh * 3600)
re_ = 1.20e7
Teh = float(sf(2 * PI * math.sqrt(re_ ** 3 / GMe) / 3600))
Mearth = Mrt(re_, Teh * 3600)
Q.append(sq(3,
    r'一艘繞月探測器以半徑 $1.94\times10^{6}$ m 的圓形軌道繞月球運行，周期為 2.20 小時；一顆人造衞星以半徑 $1.20\times10^{7}$ m 的圓形軌道繞地球運行，周期為 %s 小時。' % sf(Teh) + GZ,
    r'A lunar probe moves around the Moon in a circular orbit of radius $1.94\times10^{6}$ m with a period of 2.20 hours. An artificial satellite moves around the Earth in a circular orbit of radius $1.20\times10^{7}$ m with a period of %s hours. ' % sf(Teh) + GE,
    [P(2, 2, r'求月球的質量。', r'Find the mass of the Moon.',
       r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.94\times10^{6})^3}{(6.67\times10^{-11})(2.20\times3600)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(Mmoon),
       r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.94\times10^{6})^3}{(6.67\times10^{-11})(2.20\times3600)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(Mmoon), '1M+1A'),
     P(1, 2, r'求地球的質量。', r'Find the mass of the Earth.',
       r'$M=\dfrac{4\pi^2(1.20\times10^{7})^3}{(6.67\times10^{-11})(%s\times3600)^2}=%s$ kg \quad 1A' % (sf(Teh), sci(Mearth)),
       r'$M=\dfrac{4\pi^2(1.20\times10^{7})^3}{(6.67\times10^{-11})(%s\times3600)^2}=%s$ kg \quad 1A' % (sf(Teh), sci(Mearth)), '1A'),
     P(2, 2, r'不用 (a)、(b) 的答案，直接以比例求地球質量與月球質量之比。', r'Without using the answers to (a) and (b), find the ratio of the mass of the Earth to that of the Moon directly by proportion.',
       r'$M\propto\dfrac{r^3}{T^2}$：$\dfrac{M_E}{M_\text{月}}=\left(\dfrac{1.20\times10^{7}}{1.94\times10^{6}}\right)^3\left(\dfrac{2.20}{%s}\right)^2$ \quad 1M\\$=%s$ \quad 1A' % (sf(Teh), sf(Mearth / Mmoon)),
       r'$M\propto\dfrac{r^3}{T^2}$: $\dfrac{M_E}{M_\text{Moon}}=\left(\dfrac{1.20\times10^{7}}{1.94\times10^{6}}\right)^3\left(\dfrac{2.20}{%s}\right)^2$ \quad 1M\\$=%s$ \quad 1A' % (sf(Teh), sf(Mearth / Mmoon)), '1M+1A')]))

# =====================================================================
# sat SQ（10）
# =====================================================================
T = 'sat'

# TQ1 易 太空望遠鏡 h = 5.40e5
h = 5.40e5
r = RE + h
v = math.sqrt(GMe / r)
t = 2 * PI * r / v
Q.append(sq(1,
    r'一具太空望遠鏡在地面上空 $5.40\times10^{5}$ m 處繞地球作圓周運動，如圖所示（不按比例）。' + EZ,
    r'A space telescope moves in a circular orbit $5.40\times10^{5}$ m above the ground, as shown (not to scale). ' + EE,
    [P(1, 1, r'求望遠鏡軌道的半徑。', r'Find the radius of the orbit of the telescope.',
       r'$r=6.37\times10^{6}+5.40\times10^{5}=%s$ m \quad 1A' % S(r), r'$r=6.37\times10^{6}+5.40\times10^{5}=%s$ m \quad 1A' % S(r), '1A'),
     P(2, 2, r'求望遠鏡的速率。', r'Find the speed of the telescope.',
       r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{%s}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (S(r), S(v)),
       r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{%s}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (S(r), S(v)), '1M+1A'),
     P(2, 2, r'求望遠鏡的周期（以分鐘為單位）。', r'Find the period of the telescope in minutes.',
       r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(%s)}{%s}$ \quad 1M\\$=%s$ s $=%s$ 分鐘 \quad 1A' % (S(r), S(v), sf(t), sf(t / 60)),
       r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(%s)}{%s}$ \quad 1M\\$=%s$ s $=%s$ minutes \quad 1A' % (S(r), S(v), sf(t), sf(t / 60)), '1M+1A')],
    **figs(fig_orbit, ('地球', 'Earth'), ('望遠鏡', 'telescope'), '', r'$5.40\times10^{5}$ m', r'$6.37\times10^{6}$ m')))

# TQ2 易 兩顆衞星（表）
rA, rB = 8.0e6, 1.8e7
kv = math.sqrt(rB / rA)
kT = (rB / rA) ** 1.5
Q.append(sq(1,
    r'衞星 A 和 B 各以圓形軌道繞地球運行，軌道半徑如下表所示。',
    r'Satellites A and B move around the Earth in circular orbits. Their orbital radii are shown in the table.',
    [P(2, 2, r'哪一顆衞星的速率較大？試解釋。', r'Which satellite has the greater speed? Explain.',
       r'A \quad 1\\$v=\sqrt{\dfrac{GM}{r}}$，軌道半徑較小的衞星速率較大。 \quad 1', r'A \quad 1\\$v=\sqrt{\dfrac{GM}{r}}$, so the satellite with the smaller orbital radius moves faster. \quad 1', '1+1'),
     P(2, 2, r'求 A 與 B 的速率之比。', r'Find the ratio of the speed of A to that of B.',
       r'$\dfrac{v_A}{v_B}=\sqrt{\dfrac{r_B}{r_A}}=\sqrt{\dfrac{1.8\times10^{7}}{8.0\times10^{6}}}$ \quad 1M\\$=%s$ \quad 1A' % sf(kv),
       r'$\dfrac{v_A}{v_B}=\sqrt{\dfrac{r_B}{r_A}}=\sqrt{\dfrac{1.8\times10^{7}}{8.0\times10^{6}}}$ \quad 1M\\$=%s$ \quad 1A' % sf(kv), '1M+1A'),
     P(2, 2, r'B 的周期是 A 的多少倍？', r'The period of B is how many times that of A?',
       r'$T\propto r^{3/2}$：$\dfrac{T_B}{T_A}=\left(\dfrac{1.8\times10^{7}}{8.0\times10^{6}}\right)^{3/2}$ \quad 1M\\$=%s$ \quad 1A' % sf(kT),
       r'$T\propto r^{3/2}$: $\dfrac{T_B}{T_A}=\left(\dfrac{1.8\times10^{7}}{8.0\times10^{6}}\right)^{3/2}$ \quad 1M\\$=%s$ \quad 1A' % sf(kT), '1M+1A')],
    **tabf([('衞星', ['A', 'B']), ('軌道半徑 / m', [r'$8.0\times10^{6}$', r'$1.8\times10^{7}$'])],
           [('Satellite', ['A', 'B']), ('orbital radius / m', [r'$8.0\times10^{6}$', r'$1.8\times10^{7}$'])], cw=2.2, hw=3.4)))

# TQ3 易 推導
Q.append(sq(1,
    r'一顆質量為 $m$ 的衞星以速率 $v$ 在半徑 $r$ 的圓形軌道上繞質量為 $M$ 的行星運行。$G$ 為萬有引力常數。',
    r'A satellite of mass $m$ moves around a planet of mass $M$ at speed $v$ in a circular orbit of radius $r$. $G$ is the universal gravitational constant.',
    [P(1, 2, r'寫出一條方程，表示引力提供衞星所需的向心力。', r'Write an equation showing that the gravitational force provides the centripetal force needed by the satellite.',
       r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ \quad 1', r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ \quad 1', '1'),
     P(2, 3, r'由此證明衞星的周期 $T=2\pi\sqrt{\dfrac{r^3}{GM}}$。', r'Hence show that the period of the satellite is $T=2\pi\sqrt{\dfrac{r^3}{GM}}$.',
       r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1\\$T=\dfrac{2\pi r}{v}=2\pi r\sqrt{\dfrac{r}{GM}}=2\pi\sqrt{\dfrac{r^3}{GM}}$ \quad 1',
       r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1\\$T=\dfrac{2\pi r}{v}=2\pi r\sqrt{\dfrac{r}{GM}}=2\pi\sqrt{\dfrac{r^3}{GM}}$ \quad 1', '1+1'),
     P(1, 2, r'解釋為何在同一軌道上運行的兩顆衞星，即使質量不同，速率也相同。', r'Explain why two satellites in the same orbit have the same speed even if their masses are different.',
       r'方程兩邊都有 $m$，$m$ 消去，$v$ 只取決於 $M$ 和 $r$。 \quad 1', r'$m$ appears on both sides of the equation and cancels, so $v$ depends only on $M$ and $r$. \quad 1', '1')]))

# TQ4 中 極地軌道氣象衞星
h = 8.2e5
r = RE + h
t = 2 * PI * math.sqrt(r ** 3 / GMe)
n = DAY / t
Q.append(sq(2,
    r'一顆氣象衞星在地面上空 $8.2\times10^{5}$ m 處，沿經過南北兩極上空的圓形軌道（極地軌道）繞地球運行。' + EZ,
    r'A weather satellite moves around the Earth $8.2\times10^{5}$ m above the ground in a circular orbit passing over the North and South Poles (a polar orbit). ' + EE,
    [P(3, 3, r'求衞星的周期。', r'Find the period of the satellite.',
       r'$r=6.37\times10^{6}+8.2\times10^{5}=%s$ m \quad 1M\\$T=2\pi\sqrt{\dfrac{r^3}{GM}}=2\pi\sqrt{\dfrac{(%s)^3}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\$=%s$ s \quad 1A' % (S(r), S(r), sf(t)),
       r'$r=6.37\times10^{6}+8.2\times10^{5}=%s$ m \quad 1M\\$T=2\pi\sqrt{\dfrac{r^3}{GM}}=2\pi\sqrt{\dfrac{(%s)^3}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\$=%s$ s \quad 1A' % (S(r), S(r), sf(t)), '2M+1A'),
     P(1, 1, r'衞星每日大約繞地球多少圈？', r'About how many revolutions does the satellite make around the Earth each day?',
       r'$\dfrac{86400}{%s}=%s$ 圈 \quad 1A' % (sf(t), sf(n)), r'$\dfrac{86400}{%s}=%s$ revolutions \quad 1A' % (sf(t), sf(n)), '1A'),
     P(2, 3, r'解釋為何這顆衞星每日可以拍攝到地球上所有地方的天氣圖像。', r'Explain why this satellite can take weather images of every place on the Earth each day.',
       r'衞星經過兩極上空，每圈都掃過不同緯度。 \quad 1\\地球在衞星下面自轉，每次衞星經過時下方的經度都不同，所以一日內可經過所有地方上空。 \quad 1',
       r'The satellite passes over both poles, so each orbit sweeps across all latitudes. \quad 1\\The Earth rotates beneath the orbit, so each pass is over a different longitude; within a day the satellite passes over every place. \quad 1', '1+1')],
    **figs(fig_orbit, ('地球', 'Earth'), ('衞星', 'satellite'), '', r'$8.2\times10^{5}$ m', r'$6.37\times10^{6}$ m', ang=60)))

# TQ5 中 四顆衞星表 → 開普勒
rl = [7.0e6, 1.0e7, 1.5e7, 2.0e7]
Tl = [float(sf(2 * PI * math.sqrt(x ** 3 / GMe) / 60)) for x in rl]
k1 = (Tl[0] * 60) ** 2 / rl[0] ** 3
k4 = (Tl[3] * 60) ** 2 / rl[3] ** 3
r5 = 3.0e7
T5 = Tl[3] * (r5 / rl[3]) ** 1.5
Q.append(sq(2,
    r'下表列出四顆以圓形軌道繞地球運行的衞星的軌道半徑 $r$ 及周期 $T$。',
    r'The table lists the orbital radii $r$ and periods $T$ of four satellites moving around the Earth in circular orbits.',
    [P(2, 3, r'利用第一顆及第四顆衞星的數據，證明 $T^2\propto r^3$。', r'Using the data of the first and the fourth satellites, show that $T^2\propto r^3$.',
       r'$\dfrac{T^2}{r^3}$：第一顆 $=%s$ s$^2$ m$^{-3}$；第四顆 $=%s$ s$^2$ m$^{-3}$ \quad 1M\\兩者相等（在捨入誤差內），所以 $T^2\propto r^3$。 \quad 1' % (sci(k1), sci(k4)),
       r'$\dfrac{T^2}{r^3}$: first $=%s$ s$^2$ m$^{-3}$; fourth $=%s$ s$^2$ m$^{-3}$ \quad 1M\\They are equal (within rounding), so $T^2\propto r^3$. \quad 1' % (sci(k1), sci(k4)), '1M+1'),
     P(2, 2, r'另一顆衞星的軌道半徑為 $3.0\times10^{7}$ m。求它的周期。', r'Another satellite has an orbital radius of $3.0\times10^{7}$ m. Find its period.',
       r'$T=%s\times\left(\dfrac{3.0\times10^{7}}{2.0\times10^{7}}\right)^{3/2}$ \quad 1M\\$=%s$ 分鐘 \quad 1A' % (sf(Tl[3]), sf(T5)),
       r'$T=%s\times\left(\dfrac{3.0\times10^{7}}{2.0\times10^{7}}\right)^{3/2}$ \quad 1M\\$=%s$ minutes \quad 1A' % (sf(Tl[3]), sf(T5)), '1M+1A'),
     P(1, 2, r'表中沒有列出衞星的質量。為甚麼不需要衞星的質量也可以作出 (b) 的預測？', r'The masses of the satellites are not given in the table. Why can the prediction in (b) be made without them?',
       r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}$ 與衞星質量無關，只取決於地球質量及軌道半徑。 \quad 1', r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}$ does not depend on the mass of the satellite, only on the mass of the Earth and the orbital radius. \quad 1', '1')],
    **tabf([('$r$ / m', [r'$7.0\times10^{6}$', r'$1.0\times10^{7}$', r'$1.5\times10^{7}$', r'$2.0\times10^{7}$']), ('$T$ / 分鐘', [sf(x) for x in Tl])],
           [('$r$ / m', [r'$7.0\times10^{6}$', r'$1.0\times10^{7}$', r'$1.5\times10^{7}$', r'$2.0\times10^{7}$']), ('$T$ / minutes', [sf(x) for x in Tl])], cw=1.9, hw=2.3)))

# TQ6 中 升軌：速率及動能變化
m, r1, r2 = 800, 6.80e6, 1.02e7
v1, v2 = math.sqrt(GMe / r1), math.sqrt(GMe / r2)
dK = 0.5 * m * (v2 ** 2 - v1 ** 2)
Q.append(sq(2,
    r'一顆質量 800 kg 的衞星原本以半徑 $6.80\times10^{6}$ m 的圓形軌道繞地球運行，後來被移到半徑 $1.02\times10^{7}$ m 的圓形軌道上。' + EZ,
    r'A satellite of mass 800 kg originally moves around the Earth in a circular orbit of radius $6.80\times10^{6}$ m. It is later moved to a circular orbit of radius $1.02\times10^{7}$ m. ' + EE,
    [P(2, 3, r'求衞星在兩條軌道上的速率。', r'Find the speeds of the satellite in the two orbits.',
       r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1M\\$v_1=%s$ m s$^{-1}$，$v_2=%s$ m s$^{-1}$ \quad 1A' % (S(v1), S(v2)),
       r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1M\\$v_1=%s$ m s$^{-1}$, $v_2=%s$ m s$^{-1}$ \quad 1A' % (S(v1), S(v2)), '1M+1A'),
     P(2, 2, r'求衞星動能的改變。', r'Find the change in the kinetic energy of the satellite.',
       r'$\Delta\text{KE}=\frac{1}{2}(800)(v_2^2-v_1^2)$ \quad 1M\\$=%s$ J（減少 $%s$ J） \quad 1A' % (sci(dK), sci(-dK)),
       r'$\Delta\text{KE}=\frac{1}{2}(800)(v_2^2-v_1^2)$ \quad 1M\\$=%s$ J (a decrease of $%s$ J) \quad 1A' % (sci(dK), sci(-dK)), '1M+1A'),
     P(1, 2, r'一名學生說：「衞星升到較高的軌道後會走得較快。」這說法是否正確？', r'A student says, “After the satellite is raised to a higher orbit, it moves faster.” Is this correct?',
       r'不正確；較高軌道的 $r$ 較大，$v=\sqrt{GM/r}$ 較小，衞星走得較慢。 \quad 1', r'Incorrect; a higher orbit has a larger $r$, so $v=\sqrt{GM/r}$ is smaller and the satellite moves more slowly. \quad 1', '1')]))
Q[-1]['parts'][1]['ms_zh'] = Q[-1]['parts'][1]['ms_zh'].replace('$-$', '-')
Q[-1]['parts'][1]['ms_en'] = Q[-1]['parts'][1]['ms_en'].replace('$-$', '-')

# TQ7 中 導航衞星 r = 2.96e7
r = 2.96e7
v = math.sqrt(GMe / r)
t = 2 * PI * r / v
n10 = 10 * DAY / t
Q.append(sq(2,
    r'一顆導航衞星以半徑 $2.96\times10^{7}$ m 的圓形軌道繞地球運行，如圖所示（不按比例）。' + EZ,
    r'A navigation satellite moves around the Earth in a circular orbit of radius $2.96\times10^{7}$ m, as shown (not to scale). ' + EE,
    [P(2, 2, r'求衞星的速率。', r'Find the speed of the satellite.',
       r'$v=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.96\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % S(v),
       r'$v=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.96\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % S(v), '1M+1A'),
     P(2, 2, r'求衞星的周期（以小時為單位）。', r'Find the period of the satellite in hours.',
       r'$T=\dfrac{2\pi(2.96\times10^{7})}{%s}$ \quad 1M\\$=%s$ s $=%s$ 小時 \quad 1A' % (S(v), S(t), sf(t / 3600)),
       r'$T=\dfrac{2\pi(2.96\times10^{7})}{%s}$ \quad 1M\\$=%s$ s $=%s$ hours \quad 1A' % (S(v), S(t), sf(t / 3600)), '1M+1A'),
     P(1, 1, r'衞星在 10 日內繞地球多少圈？', r'How many revolutions does the satellite make around the Earth in 10 days?',
       r'$\dfrac{240}{%s}=%s$ 圈 \quad 1A' % (sf(t / 3600), sf(n10)), r'$\dfrac{240}{%s}=%s$ revolutions \quad 1A' % (sf(t / 3600), sf(n10)), '1A')],
    **figs(fig_orbit, ('地球', 'Earth'), ('衞星', 'satellite'), r'$2.96\times10^{7}$ m', Rp=0.6)))

# TQ8 中 以 g、R 表示 GM
gp, Rp = 8.0, 5.0e6
GMp = gp * Rp ** 2
v3 = math.sqrt(GMp / (3 * Rp))
t3 = 2 * PI * 3 * Rp / v3
Q.append(sq(2,
    r'行星 Q 的半徑 $R=5.0\times10^{6}$ m，表面的重力加速度為 8.0 m s$^{-2}$。一顆衞星以半徑 $3R$ 的圓形軌道繞 Q 運行。（不需要用到 $G$ 的數值。）',
    r'Planet Q has radius $R=5.0\times10^{6}$ m and the acceleration due to gravity on its surface is 8.0 m s$^{-2}$. A satellite moves around Q in a circular orbit of radius $3R$. (The value of $G$ is not needed.)',
    [P(2, 2, r'證明 $GM=gR^2$，其中 $M$ 為 Q 的質量，並求 $GM$ 的值。', r'Show that $GM=gR^2$, where $M$ is the mass of Q, and find the value of $GM$.',
       r'表面上 $mg=\dfrac{GMm}{R^2}$，所以 $GM=gR^2$ \quad 1\\$GM=8.0(5.0\times10^{6})^2=%s$ m$^3$ s$^{-2}$ \quad 1A' % sci(GMp, 2),
       r'At the surface $mg=\dfrac{GMm}{R^2}$, so $GM=gR^2$ \quad 1\\$GM=8.0(5.0\times10^{6})^2=%s$ m$^3$ s$^{-2}$ \quad 1A' % sci(GMp, 2), '1+1A'),
     P(2, 2, r'求衞星的速率。', r'Find the speed of the satellite.',
       r'$v=\sqrt{\dfrac{GM}{3R}}=\sqrt{\dfrac{%s}{1.5\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sci(GMp, 2), S(v3)),
       r'$v=\sqrt{\dfrac{GM}{3R}}=\sqrt{\dfrac{%s}{1.5\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sci(GMp, 2), S(v3)), '1M+1A'),
     P(2, 2, r'求衞星的周期（以小時為單位）。', r'Find the period of the satellite in hours.',
       r'$T=\dfrac{2\pi(1.5\times10^{7})}{%s}$ \quad 1M\\$=%s$ s $=%s$ 小時 \quad 1A' % (S(v3), S(t3), sf(t3 / 3600)),
       r'$T=\dfrac{2\pi(1.5\times10^{7})}{%s}$ \quad 1M\\$=%s$ s $=%s$ hours \quad 1A' % (S(v3), S(t3), sf(t3 / 3600)), '1M+1A')]))

# TQ9 難 兩顆衞星對齊
rA = 7.0e6
TA_ = 2 * PI * math.sqrt(rA ** 3 / GMe)
TB_ = TA_ * 3 ** 1.5
tsyn = 1 / (1 / TA_ - 1 / TB_)
topp = 1 / (1 / TA_ + 1 / TB_)
Q.append(sq(3,
    r'衞星 A 和 B 在同一平面上沿相同方向繞地球作圓周運動。A 的軌道半徑為 $7.0\times10^{6}$ m，B 的軌道半徑是 A 的 3 倍。在某一刻，A、B 與地心排成一直線，且 A 和 B 在地球的同一邊，如圖所示（不按比例）。' + EZ,
    r'Satellites A and B move around the Earth in circular orbits in the same plane and in the same direction. The orbital radius of A is $7.0\times10^{6}$ m and that of B is 3 times that of A. At a certain instant, A, B and the Earth’s centre are in a straight line with A and B on the same side of the Earth, as shown (not to scale). ' + EE,
    [P(2, 2, r'求 A 的周期。', r'Find the period of A.',
       r'$T_A=2\pi\sqrt{\dfrac{(7.0\times10^{6})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\$=%s$ s \quad 1A' % sf(TA_),
       r'$T_A=2\pi\sqrt{\dfrac{(7.0\times10^{6})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\$=%s$ s \quad 1A' % sf(TA_), '1M+1A'),
     P(1, 1, r'利用 $T^2\propto r^3$ 求 B 的周期。', r'Using $T^2\propto r^3$, find the period of B.',
       r'$T_B=T_A\times3^{3/2}=%s$ s \quad 1A' % S(TB_), r'$T_B=T_A\times3^{3/2}=%s$ s \quad 1A' % S(TB_), '1A'),
     P(2, 3, r'求 A、B 與地心最少再經過多少時間才會再次以同樣方式（A 和 B 在同一邊）排成一直線。', r'Find the minimum time until A, B and the Earth’s centre are next in a straight line in the same way (A and B on the same side).',
       r'A 比 B 多轉一圈：$\dfrac{t}{T_A}-\dfrac{t}{T_B}=1$ \quad 1M\\$t=\dfrac{1}{\frac{1}{%s}-\frac{1}{%s}}=%s$ s \quad 1A' % (sf(TA_), S(TB_), S(tsyn)),
       r'A makes one more revolution than B: $\dfrac{t}{T_A}-\dfrac{t}{T_B}=1$ \quad 1M\\$t=\dfrac{1}{\frac{1}{%s}-\frac{1}{%s}}=%s$ s \quad 1A' % (sf(TA_), S(TB_), S(tsyn)), '1M+1A'),
     P(2, 2, r'若 B 改為沿相反方向運行，答案會變為多少？', r'If B moved in the opposite direction instead, what would the answer become?',
       r'兩者合共轉一圈：$\dfrac{t}{T_A}+\dfrac{t}{T_B}=1$ \quad 1M\\$t=%s$ s \quad 1A' % S(topp),
       r'Together they complete one revolution: $\dfrac{t}{T_A}+\dfrac{t}{T_B}=1$ \quad 1M\\$t=%s$ s \quad 1A' % S(topp), '1M+1A')],
    fig=PIC + r'\draw[thick,fill=gray!30] (0,0) circle (0.6); \node at (0,0) {E}; \draw[dashed] (0,0) circle (1.1); \draw[dashed] (0,0) circle (2.3);'
        + r'\draw[fill=black] (1.1,0) circle (0.09) node[below right,inner sep=3pt] {A}; \draw[fill=black] (2.3,0) circle (0.09) node[below right,inner sep=2pt] {B};'
        + r'\draw[thick,%s] (1.1,0) -- ++(0,0.6); \draw[thick,%s] (2.3,0) -- ++(0,0.6);' % (ARW, ARW)
        + r'\draw[gray] (0.6,0) -- (2.3,0);' + END))

# TQ10 難 v–r 曲線
GMp = 1.6e14
xs = [1 + 0.25 * i for i in range(29)]
curve = [(x, math.sqrt(GMp / (x * 1e7)) / 1e3) for x in xs]
v4 = math.sqrt(GMp / 4e7)
Mp = v4 ** 2 * 4e7 / G
t4 = 2 * PI * 4e7 / v4
v16 = math.sqrt(GMp / 1.6e8)
Q.append(sq(3,
    r'下圖顯示繞行星 W 作圓周運動的衞星的速率 $v$ 與軌道半徑 $r$ 的關係。' + GZ,
    r'The graph shows how the speed $v$ of a satellite in a circular orbit around planet W varies with the orbital radius $r$. ' + GE,
    [P(2, 2, r'由線圖讀出 $r=4.0\times10^{7}$ m 時的速率，並由此求 W 的質量。', r'Read from the graph the speed when $r=4.0\times10^{7}$ m, and hence find the mass of W.',
       r'$v=2.0\times10^{3}$ m s$^{-1}$；$M=\dfrac{v^2r}{G}=\dfrac{(2.0\times10^{3})^2(4.0\times10^{7})}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(Mp),
       r'$v=2.0\times10^{3}$ m s$^{-1}$; $M=\dfrac{v^2r}{G}=\dfrac{(2.0\times10^{3})^2(4.0\times10^{7})}{6.67\times10^{-11}}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(Mp), '1M+1A'),
     P(2, 3, r'利用線圖上 $r=1.0\times10^{7}$ m 及 $r=4.0\times10^{7}$ m 兩點，證明 $v^2r$ 是常數。', r'Using the points $r=1.0\times10^{7}$ m and $r=4.0\times10^{7}$ m on the graph, show that $v^2r$ is a constant.',
       r'$(4.0\times10^{3})^2(1.0\times10^{7})=1.6\times10^{14}$ \quad 1\\$(2.0\times10^{3})^2(4.0\times10^{7})=1.6\times10^{14}$，兩者相等。 \quad 1',
       r'$(4.0\times10^{3})^2(1.0\times10^{7})=1.6\times10^{14}$ \quad 1\\$(2.0\times10^{3})^2(4.0\times10^{7})=1.6\times10^{14}$; they are equal. \quad 1', '1+1'),
     P(2, 2, r'求 $r=4.0\times10^{7}$ m 的衞星的周期（以小時為單位）。', r'Find the period, in hours, of the satellite with $r=4.0\times10^{7}$ m.',
       r'$T=\dfrac{2\pi(4.0\times10^{7})}{2.0\times10^{3}}$ \quad 1M\\$=%s$ s $=%s$ 小時 \quad 1A' % (S(t4), sf(t4 / 3600)),
       r'$T=\dfrac{2\pi(4.0\times10^{7})}{2.0\times10^{3}}$ \quad 1M\\$=%s$ s $=%s$ hours \quad 1A' % (S(t4), sf(t4 / 3600)), '1M+1A'),
     P(1, 2, r'預測 $r=1.6\times10^{8}$ m 的衞星的速率。', r'Predict the speed of a satellite with $r=1.6\times10^{8}$ m.',
       r'$v\propto\dfrac{1}{\sqrt{r}}$：$r$ 增至 4 倍，$v=\dfrac{2.0\times10^{3}}{2}=%s$ m s$^{-1}$ \quad 1A' % sci(v16, 2),
       r'$v\propto\dfrac{1}{\sqrt{r}}$: $r$ is 4 times larger, so $v=\dfrac{2.0\times10^{3}}{2}=%s$ m s$^{-1}$ \quad 1A' % sci(v16, 2), '1A')],
    **figs(fig_graph, (r'$r$ / $10^{7}$ m', r'$r$ / $10^{7}$ m'), (r'$v$ / $10^{3}$ m s$^{-1}$', r'$v$ / $10^{3}$ m s$^{-1}$'), 8, 5, curve=curve, pts=[(1, 4), (4, 2)], u=0.8)))

# =====================================================================
# planet S（13）
# =====================================================================
T = 'planet'

# PS1 易 土衞五 → 土星
r, Td = 5.27e8, 4.52
t = Td * DAY
M = Mrt(r, t)
Q.append(s(1, 2, 3,
    r'土衞五（瑞亞）以半徑 $5.27\times10^{8}$ m 的圓形軌道繞土星運行，周期為 4.52 日。求土星的質量。' + GZ,
    r'Rhea moves around Saturn in a circular orbit of radius $5.27\times10^{8}$ m with a period of 4.52 days. Find the mass of Saturn. ' + GE,
    r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(5.27\times10^{8})^3}{(6.67\times10^{-11})(4.52\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M),
    r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(5.27\times10^{8})^3}{(6.67\times10^{-11})(4.52\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M)))

# PS2 易 天王星 g
MU2, RU2 = 8.68e25, 2.56e7
gU2 = G * MU2 / RU2 ** 2
Q.append(s(1, 2, 2,
    r'天王星的質量為 $8.68\times10^{25}$ kg，半徑為 $2.56\times10^{7}$ m。求天王星雲層頂部的重力加速度。' + GZ,
    r'The mass of Uranus is $8.68\times10^{25}$ kg and its radius is $2.56\times10^{7}$ m. Find the acceleration due to gravity at the cloud tops of Uranus. ' + GE,
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(8.68\times10^{25})}{(2.56\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gU2),
    r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(8.68\times10^{25})}{(2.56\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(gU2)))

# PS3 易 80 kg 在 0.8M、0.95R 行星的重量
W = 80 * G0 * 0.80 / 0.95 ** 2
Q.append(s(1, 2, 2,
    r'某行星的質量是地球的 0.80 倍，半徑是地球的 0.95 倍。求一名質量 80 kg 的太空人在這行星表面的重量。（地球表面 $g=9.81$ m s$^{-2}$）',
    r'A planet has 0.80 times the mass of the Earth and 0.95 times its radius. Find the weight of an astronaut of mass 80 kg on the surface of this planet. ($g=9.81$ m s$^{-2}$ on the Earth’s surface)',
    r'$g=9.81\times\dfrac{0.80}{0.95^2}=%s$ m s$^{-2}$ \quad 1M\\$W=80\times%s=%s$ N \quad 1A' % (sf(G0 * 0.8 / 0.95 ** 2), sf(G0 * 0.8 / 0.95 ** 2), sf(W)),
    r'$g=9.81\times\dfrac{0.80}{0.95^2}=%s$ m s$^{-2}$ \quad 1M\\$W=80\times%s=%s$ N \quad 1A' % (sf(G0 * 0.8 / 0.95 ** 2), sf(G0 * 0.8 / 0.95 ** 2), sf(W))))

# PS4 易 艾女星 → 艾達小行星
r, Td = 1.08e5, 1.54
t = Td * DAY
M = Mrt(r, t)
Q.append(s(1, 2, 3,
    r'小行星艾達有一顆小衞星，以半徑 $1.08\times10^{5}$ m 的圓形軌道繞艾達運行，周期約為 1.54 日。估算艾達的質量。' + GZ,
    r'The asteroid Ida has a tiny moon moving around it in a circular orbit of radius $1.08\times10^{5}$ m with a period of about 1.54 days. Estimate the mass of Ida. ' + GE,
    r'$M=\dfrac{4\pi^2(1.08\times10^{5})^3}{(6.67\times10^{-11})(1.54\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M),
    r'$M=\dfrac{4\pi^2(1.08\times10^{5})^3}{(6.67\times10^{-11})(1.54\times86400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M)))

# PS5 中 兩行星 g 比
k = (3.0 / 2.0 ** 2) / (0.60 / 0.80 ** 2)
Q.append(s(2, 2, 3,
    r'行星 A 的質量是地球的 3.0 倍，半徑是地球的 2.0 倍；行星 B 的質量是地球的 0.60 倍，半徑是地球的 0.80 倍。求 A 表面與 B 表面的重力加速度之比。',
    r'Planet A has 3.0 times the mass of the Earth and 2.0 times its radius. Planet B has 0.60 times the mass of the Earth and 0.80 times its radius. Find the ratio of the acceleration due to gravity on the surface of A to that on the surface of B.',
    r'$g\propto\dfrac{M}{R^2}$：$\dfrac{g_A}{g_B}=\dfrac{3.0/2.0^2}{0.60/0.80^2}$ \quad 1M\\$=%s$ \quad 1A' % sf(k),
    r'$g\propto\dfrac{M}{R^2}$: $\dfrac{g_A}{g_B}=\dfrac{3.0/2.0^2}{0.60/0.80^2}$ \quad 1M\\$=%s$ \quad 1A' % sf(k)))

# PS6 中 系外行星：恆星質量（太陽質量）
r, Td = 1.2e10, 9.0
t = Td * DAY
M = Mrt(r, t)
Q.append(s(2, 3, 3,
    r'一顆系外行星以半徑 $1.2\times10^{10}$ m 的圓形軌道繞一顆恆星運行，周期為 9.0 日。求這顆恆星的質量，並以太陽質量（$2.0\times10^{30}$ kg）的倍數表示。' + GZ,
    r'An exoplanet moves around a star in a circular orbit of radius $1.2\times10^{10}$ m with a period of 9.0 days. Find the mass of the star and express it as a multiple of the mass of the Sun ($2.0\times10^{30}$ kg). ' + GE,
    r'$T=9.0\times86400=%s$ s \quad 1M\\$M=\dfrac{4\pi^2(1.2\times10^{10})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg \quad 1A\\$=%s$ 倍太陽質量 \quad 1A' % (S(t), S(t), sci(M, 2), sf(M / 2e30, 2)),
    r'$T=9.0\times86400=%s$ s \quad 1M\\$M=\dfrac{4\pi^2(1.2\times10^{10})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg \quad 1A\\$=%s$ times the mass of the Sun \quad 1A' % (S(t), S(t), sci(M, 2), sf(M / 2e30, 2))))

# PS7 中 同密度，半徑 2/3
gq = G0 * 2 / 3
Q.append(s(2, 2, 3,
    r'行星 Q 的平均密度與地球相同，半徑是地球的 $\dfrac{2}{3}$。求 Q 表面的重力加速度。（地球表面 $g=9.81$ m s$^{-2}$）',
    r'Planet Q has the same average density as the Earth and $\dfrac{2}{3}$ of its radius. Find the acceleration due to gravity on the surface of Q. ($g=9.81$ m s$^{-2}$ on the Earth’s surface)',
    r'$M\propto\rho R^3$，$g=\dfrac{GM}{R^2}\propto\rho R$ \quad 1M\\$g_Q=9.81\times\dfrac{2}{3}=%s$ m s$^{-2}$ \quad 1A' % sf(gq),
    r'$M\propto\rho R^3$, $g=\dfrac{GM}{R^2}\propto\rho R$ \quad 1M\\$g_Q=9.81\times\dfrac{2}{3}=%s$ m s$^{-2}$ \quad 1A' % sf(gq)))

# PS8 中 月球表面附近軌道速率
gm_, Rm_ = 1.62, 1.74e6
vlm = math.sqrt(gm_ * Rm_)
Q.append(s(2, 2, 3,
    r'月球表面的重力加速度為 1.62 m s$^{-2}$，月球半徑為 $1.74\times10^{6}$ m。求在月球表面附近作圓周運動的探測器的速率。',
    r'The acceleration due to gravity on the Moon’s surface is 1.62 m s$^{-2}$ and the radius of the Moon is $1.74\times10^{6}$ m. Find the speed of a probe moving in a circular orbit just above the Moon’s surface.',
    r'$mg=\dfrac{mv^2}{R}$，$v=\sqrt{gR}$ \quad 1M\\$v=\sqrt{1.62(1.74\times10^{6})}=%s$ m s$^{-1}$ \quad 1A' % S(vlm),
    r'$mg=\dfrac{mv^2}{R}$, $v=\sqrt{gR}$ \quad 1M\\$v=\sqrt{1.62(1.74\times10^{6})}=%s$ m s$^{-1}$ \quad 1A' % S(vlm)))

# PS9 中 土衞四 → 土星質量為地球的多少倍
r, Td = 3.77e8, 2.74
t = Td * DAY
M = Mrt(r, t)
Q.append(s(2, 3, 3,
    r'土衞四（狄俄涅）以半徑 $3.77\times10^{8}$ m 的圓形軌道繞土星運行，周期為 2.74 日。求土星的質量是地球質量的多少倍。' + EZ,
    r'Dione moves around Saturn in a circular orbit of radius $3.77\times10^{8}$ m with a period of 2.74 days. Find how many times the mass of the Earth the mass of Saturn is. ' + EE,
    r'$T=2.74\times86400=%s$ s \quad 1M\\$M=\dfrac{4\pi^2(3.77\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg \quad 1A\\$\dfrac{M}{5.97\times10^{24}}=%s$ \quad 1A' % (S(t), S(t), sci(M), sf(M / ME)),
    r'$T=2.74\times86400=%s$ s \quad 1M\\$M=\dfrac{4\pi^2(3.77\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}=%s$ kg \quad 1A\\$\dfrac{M}{5.97\times10^{24}}=%s$ \quad 1A' % (S(t), S(t), sci(M), sf(M / ME))))

# PS10 中 豎直上拋時間 → g → M
u, tt, Rp = 6.0, 7.5, 1.2e6
gp = 2 * u / tt
Mp = gp * Rp ** 2 / G
Q.append(s(2, 3, 3,
    r'太空人在一顆沒有大氣的矮行星表面，把一塊石頭以 6.0 m s$^{-1}$ 豎直向上拋出，石頭經 7.5 s 回到拋出點。矮行星的半徑為 $1.2\times10^{6}$ m。求矮行星的質量。' + GZ,
    r'On the surface of a dwarf planet with no atmosphere, an astronaut throws a stone vertically upwards at 6.0 m s$^{-1}$. The stone returns to the point of projection after 7.5 s. The radius of the dwarf planet is $1.2\times10^{6}$ m. Find the mass of the dwarf planet. ' + GE,
    r'上升時間 $=3.75$ s，$g=\dfrac{6.0}{3.75}=%s$ m s$^{-2}$ \quad 1M+1A\\$M=\dfrac{gR^2}{G}=\dfrac{%s(1.2\times10^{6})^2}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sf(gp, 2), sf(gp, 2), sci(Mp)),
    r'Time to rise $=3.75$ s, $g=\dfrac{6.0}{3.75}=%s$ m s$^{-2}$ \quad 1M+1A\\$M=\dfrac{gR^2}{G}=\dfrac{%s(1.2\times10^{6})^2}{6.67\times10^{-11}}=%s$ kg \quad 1A' % (sf(gp, 2), sf(gp, 2), sci(Mp))))

# PS11 中 同 r 繞火星及繞地球的周期比
MMa = 6.42e23
k = math.sqrt(ME / MMa)
Q.append(s(2, 2, 3,
    r'兩艘探測器以相同半徑的圓形軌道分別繞火星及地球運行。火星的質量為 $6.42\times10^{23}$ kg，地球的質量為 $5.97\times10^{24}$ kg。求繞火星的探測器的周期與繞地球的探測器的周期之比。',
    r'Two probes move in circular orbits of the same radius around Mars and the Earth respectively. The mass of Mars is $6.42\times10^{23}$ kg and the mass of the Earth is $5.97\times10^{24}$ kg. Find the ratio of the period of the probe around Mars to that of the probe around the Earth.',
    r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\$\dfrac{T_\text{火}}{T_\text{地}}=\sqrt{\dfrac{5.97\times10^{24}}{6.42\times10^{23}}}=%s$ \quad 1A' % sf(k),
    r'$T=2\pi\sqrt{\dfrac{r^3}{GM}}\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\$\dfrac{T_\text{Mars}}{T_\text{Earth}}=\sqrt{\dfrac{5.97\times10^{24}}{6.42\times10^{23}}}=%s$ \quad 1A' % sf(k)))

# PS12 難 貼地周期 → 密度
Tm = 110
rho = 3 * PI / (G * (Tm * 60) ** 2)
Q.append(s(3, 3, 4,
    r'一艘探測器在一顆小行星表面附近作圓周運動（軌道半徑可視為等於小行星半徑），周期為 110 分鐘。小行星可視為均勻球體。求小行星的平均密度。（球體體積 $=\dfrac{4}{3}\pi R^3$）' + GZ,
    r'A probe moves in a circular orbit just above the surface of a planet (the orbital radius can be taken as the radius of the planet), with a period of 110 minutes. The planet can be treated as a uniform sphere. Find the average density of the planet. (Volume of a sphere $=\dfrac{4}{3}\pi R^3$.) ' + GE,
    r'$M=\dfrac{4\pi^2R^3}{GT^2}$ \quad 1M\\$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{3\pi}{GT^2}$ \quad 1M\\$=\dfrac{3\pi}{(6.67\times10^{-11})(110\times60)^2}=%s$ kg m$^{-3}$ \quad 1A' % sf(rho),
    r'$M=\dfrac{4\pi^2R^3}{GT^2}$ \quad 1M\\$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{3\pi}{GT^2}$ \quad 1M\\$=\dfrac{3\pi}{(6.67\times10^{-11})(110\times60)^2}=%s$ kg m$^{-3}$ \quad 1A' % sf(rho)))
Q[-1]['zh'] = Q[-1]['zh'].replace('小行星', '行星')

# PS13 難 由 g 及衞星求半徑
gp, r, Td = 11.0, 6.0e8, 4.0
t = Td * DAY
GM = 4 * PI ** 2 * r ** 3 / t ** 2
R = math.sqrt(GM / gp)
Q.append(s(3, 3, 4,
    r'行星 V 表面的重力加速度為 11.0 m s$^{-2}$。V 的一顆衞星以半徑 $6.0\times10^{8}$ m 的圓形軌道運行，周期為 4.0 日。求 V 的半徑。（不需要用到 $G$ 的數值。）',
    r'The acceleration due to gravity on the surface of planet V is 11.0 m s$^{-2}$. A moon of V moves in a circular orbit of radius $6.0\times10^{8}$ m with a period of 4.0 days. Find the radius of V. (The value of $G$ is not needed.)',
    r'$GM=\dfrac{4\pi^2r^3}{T^2}=\dfrac{4\pi^2(6.0\times10^{8})^3}{(4.0\times86400)^2}=%s$ m$^3$ s$^{-2}$ \quad 1M\\$g=\dfrac{GM}{R^2}$ \quad 1M\\$R=\sqrt{\dfrac{%s}{11.0}}=%s$ m \quad 1A' % (sci(GM), sci(GM), sci(R)),
    r'$GM=\dfrac{4\pi^2r^3}{T^2}=\dfrac{4\pi^2(6.0\times10^{8})^3}{(4.0\times86400)^2}=%s$ m$^3$ s$^{-2}$ \quad 1M\\$g=\dfrac{GM}{R^2}$ \quad 1M\\$R=\sqrt{\dfrac{%s}{11.0}}=%s$ m \quad 1A' % (sci(GM), sci(GM), sci(R))))

# =====================================================================
# sat S（7）
# =====================================================================
T = 'sat'

r = 1.5e7
v = math.sqrt(GMe / r)
Q.append(s(1, 2, 2,
    r'一顆通訊衞星以半徑 $1.5\times10^{7}$ m 的圓形軌道繞地球運行。求衞星的速率。' + EZ,
    r'A communication satellite moves around the Earth in a circular orbit of radius $1.5\times10^{7}$ m. Find the speed of the satellite. ' + EE,
    r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{1.5\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % S(v),
    r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{1.5\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % S(v)))

Q.append(s(1, 2, 2,
    r'衞星 X 繞地球運行的周期為 3.0 小時。衞星 Y 的圓形軌道半徑是 X 的 4 倍。求 Y 的周期。',
    r'Satellite X moves around the Earth with a period of 3.0 hours. The radius of the circular orbit of satellite Y is 4 times that of X. Find the period of Y.',
    r'$T^2\propto r^3$：$T_Y=3.0\times4^{3/2}$ \quad 1M\\$=24$ 小時 \quad 1A',
    r'$T^2\propto r^3$: $T_Y=3.0\times4^{3/2}$ \quad 1M\\$=24$ hours \quad 1A'))

r = 1.3e7
a = GMe / r ** 2
Q.append(s(1, 2, 2,
    r'一顆衞星以半徑 $1.3\times10^{7}$ m 的圓形軌道繞地球運行。求衞星的向心加速度。' + EZ,
    r'A satellite moves around the Earth in a circular orbit of radius $1.3\times10^{7}$ m. Find the centripetal acceleration of the satellite. ' + EE,
    r'$ma=\dfrac{GMm}{r^2}$，$a=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(1.3\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(a),
    r'$ma=\dfrac{GMm}{r^2}$, $a=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(1.3\times10^{7})^2}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(a)))

h = 2.6e6  # 原為 2.0e6，與 B10-b4 重複，改數據
r = RE + h
t = 2 * PI * math.sqrt(r ** 3 / GMe)
Q.append(s(2, 3, 3,
    r'一顆衞星在地面上空 $2.6\times10^{6}$ m 處繞地球作圓周運動。求衞星的周期（以分鐘為單位）。' + EZ,
    r'A satellite moves in a circular orbit $2.6\times10^{6}$ m above the ground. Find the period of the satellite in minutes. ' + EE,
    r'$r=6.37\times10^{6}+2.6\times10^{6}=%s$ m \quad 1M\\$T=2\pi\sqrt{\dfrac{r^3}{GM}}=%s$ s \quad 1M\\$=%s$ 分鐘 \quad 1A' % (S(r), sf(t), sf(t / 60)),
    r'$r=6.37\times10^{6}+2.6\times10^{6}=%s$ m \quad 1M\\$T=2\pi\sqrt{\dfrac{r^3}{GM}}=%s$ s \quad 1M\\$=%s$ minutes \quad 1A' % (S(r), sf(t), sf(t / 60))))

t = 3.0 * 3600
r = (GMe * t ** 2 / (4 * PI ** 2)) ** (1 / 3)
Q.append(s(2, 3, 3,
    r'一顆衞星繞地球作圓周運動，周期為 3.0 小時。求衞星離地面的高度。' + EZ,
    r'A satellite moves around the Earth in a circular orbit with a period of 3.0 hours. Find the height of the satellite above the ground. ' + EE,
    r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(3.0\times3600)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A\\$h=r-R=%s$ m \quad 1A' % (sci(r), sci(r - RE)),
    r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(3.0\times3600)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A\\$h=r-R=%s$ m \quad 1A' % (sci(r), sci(r - RE))))

m, r = 1200, 9.0e6
KE = GMe * m / (2 * r)
Q.append(s(2, 2, 3,
    r'一顆質量 1200 kg 的衞星以半徑 $9.0\times10^{6}$ m 的圓形軌道繞地球運行。求衞星的動能。' + EZ,
    r'A satellite of mass 1200 kg moves around the Earth in a circular orbit of radius $9.0\times10^{6}$ m. Find the kinetic energy of the satellite. ' + EE,
    r'$v^2=\dfrac{GM}{r}$ \quad 1M\\$\text{KE}=\dfrac{GMm}{2r}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1200)}{2(9.0\times10^{6})}=%s$ J \quad 1A' % sci(KE),
    r'$v^2=\dfrac{GM}{r}$ \quad 1M\\$\text{KE}=\dfrac{GMm}{2r}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1200)}{2(9.0\times10^{6})}=%s$ J \quad 1A' % sci(KE)))

h = 3.2e6
v = RE * math.sqrt(G0 / (RE + h))
Q.append(s(3, 3, 4,
    r'只利用地球表面的重力加速度 $g=9.81$ m s$^{-2}$ 及地球半徑 $R=6.37\times10^{6}$ m，求在地面上空 $3.2\times10^{6}$ m 處作圓周運動的衞星的速率。',
    r'Using only the acceleration due to gravity on the Earth’s surface, $g=9.81$ m s$^{-2}$, and the radius of the Earth, $R=6.37\times10^{6}$ m, find the speed of a satellite moving in a circular orbit $3.2\times10^{6}$ m above the ground.',
    r'$GM=gR^2$ \quad 1M\\$v=\sqrt{\dfrac{gR^2}{R+h}}=\sqrt{\dfrac{9.81(6.37\times10^{6})^2}{%s}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (S(RE + h), S(v)),
    r'$GM=gR^2$ \quad 1M\\$v=\sqrt{\dfrac{gR^2}{R+h}}=\sqrt{\dfrac{9.81(6.37\times10^{6})^2}{%s}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (S(RE + h), S(v))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k_ in ('opts', 'opts_zh', 'opts_en'):
                if k_ in q:
                    assert len(set(q[k_])) == 4, q[k_]
    from collections import Counter
    c = Counter((q['topic'], q['kind']) for q in Q)
    want = {('planet', 'MC'): 33, ('planet', 'SQ'): 20, ('planet', 'S'): 13,
            ('sat', 'MC'): 17, ('sat', 'SQ'): 10, ('sat', 'S'): 7}
    assert dict(c) == want, c
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 42 <= d[2] <= 58 and 15 <= d[3] <= 25, d
    return d


_selfcheck()

if __name__ == '__main__':
    from collections import Counter
    print('diff', sorted(Counter(q['diff'] for q in Q).items()))
    print('ans', sorted(Counter(q['answer'] for q in Q if q['kind'] == 'MC').items()))
    print('fig', sum(1 for q in Q if any(k in q for k in ('fig', 'fig_zh'))))
    print('SQ fig', sum(1 for q in Q if q['kind'] == 'SQ' and any(k in q for k in ('fig', 'fig_zh'))))
