# B7 新題（批次 B7-b3）：力與動量變化率（force）、動量與動量改變（mom）
# focus：以 F = Δp/Δt 及安全設施解釋題為主。
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'force': {'zh': '力與動量變化率', 'en': 'Force as rate of change of momentum'},
    'mom': {'zh': '動量與動量改變', 'en': 'Momentum and change of momentum'},
}
g = 9.81
MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
KMS = r'kg m s$^{-1}$'
GT = r'（$g=9.81$ m s$^{-2}$，空氣阻力可略去不計）'
GTE = r'(Take $g=9.81$ m s$^{-2}$ and neglect air resistance.)'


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


def sci(x, n=3):
    """$a\\times10^{b}$（不含 $），四捨五入。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if abs(float(m)) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def S(x, n=3):
    """$...$ 形式：|x| ≥ 10^4 或 < 10^-3 用科學記數。"""
    if x != 0 and (abs(x) >= 1e4 or abs(x) < 1e-3):
        return '$%s$' % sci(x, n)
    return sf(x, n)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'


def arr(x1, y1, x2, y2, opt='thick'):
    return r'\draw[%s,->] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)


def hatch_v(x, y1, y2, right=True):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y1, x, y2)
    y = y1 + 0.1
    k = 1 if right else -1
    while y <= y2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + 0.15 * k, y - 0.15)
        y += 0.25
    return s


def hatch_h(x1, x2, y):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def ballwall(L, u, v):
    t = {'zh': ('碰撞前', '碰撞後', '牆'), 'en': ('before collision', 'after collision', 'wall')}[L]
    s = PIC
    for k, (lab, sp, d) in enumerate(((t[0], u, 1), (t[1], v, -1))):
        x0 = k * 5.2
        s += hatch_v(x0 + 3.8, 0, 1.6)
        s += r'\node[above] at (%.2f,1.6) {%s};' % (x0 + 3.9, t[2])
        s += r'\filldraw[fill=gray!30] (%.2f,0.6) circle (0.3);' % (x0 + 1.6)
        if d > 0:
            s += arr(x0 + 0.3, 1.2, x0 + 1.6, 1.2)
            s += r'\node[above,inner sep=2pt] at (%.2f,1.2) {%s};' % (x0 + 0.95, sp)
        else:
            s += arr(x0 + 2.9, 1.2, x0 + 1.6, 1.2)
            s += r'\node[above,inner sep=2pt] at (%.2f,1.2) {%s};' % (x0 + 2.25, sp)
        s += r'\node[below] at (%.2f,-0.1) {%s};' % (x0 + 2.0, lab)
    return s + END


def vbounce(L, h1, h2):
    t = {'zh': ('放手處', '反彈最高點', '地面'), 'en': ('released', 'highest point after bounce', 'floor')}[L]
    s = PIC + hatch_h(-0.8, 5.8, 0)
    s += r'\filldraw[fill=gray!30] (1.0,3.2) circle (0.22); \node[right,inner sep=4pt] at (1.22,3.2) {%s};' % t[0]
    s += r'\draw[dashed] (1.0,2.95) -- (1.0,0.25);' + r'\draw[thick,->] (1.0,2.3) -- (1.0,1.5);'
    s += r'\filldraw[fill=gray!30] (3.4,2.1) circle (0.22); \node[right,inner sep=4pt] at (3.62,2.1) {%s};' % t[1]
    s += r'\draw[dashed] (3.4,0.25) -- (3.4,1.85);' + r'\draw[thick,->] (3.4,0.7) -- (3.4,1.4);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.15,0) -- (0.15,3.2) node[midway,left,inner sep=2pt] {%s};' % h1
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (2.75,0) -- (2.75,2.1) node[midway,left,inner sep=2pt] {%s};' % h2
    s += r'\draw[gray] (0.05,3.2) -- (0.76,3.2) (2.65,2.1) -- (3.16,2.1);'
    s += r'\node[below,inner sep=4pt] at (2.5,-0.15) {%s};' % t[2]
    return s + END


def hose(L, vlab):
    t = {'zh': ('水管', '水柱，', '牆'), 'en': ('hose', 'water jet, ', 'wall')}[L]
    s = PIC + r'\draw[thick,fill=gray!20] (0,-0.25) rectangle (1.4,0.25); \draw[thick] (1.4,-0.15) -- (1.8,-0.09) -- (1.8,0.09) -- (1.4,0.15);'
    s += r'\node[below,inner sep=4pt] at (0.7,-0.25) {%s};' % t[0]
    for y in (-0.06, 0.0, 0.06):
        s += r'\draw[gray] (1.8,%.2f) -- (5.6,%.2f);' % (y, y)
    s += arr(3.0, 0, 4.0, 0)
    s += r'\node[above,inner sep=4pt] at (3.6,0.05) {%s%s};' % (t[1], vlab)
    s += hatch_v(5.6, -1.2, 1.2)
    s += r'\node[above] at (5.7,1.2) {%s};' % t[2]
    return s + END


def conveyor(L, ratelab, vlab, mat=('沙', 'sand')):
    t = {'zh': ('漏斗', mat[0], '輸送帶'), 'en': ('hopper', mat[1], 'conveyor belt')}[L]
    s = PIC + r'\draw[thick] (1.6,3.0) -- (2.4,2.2) -- (2.4,1.9) (3.6,3.0) -- (2.8,2.2) -- (2.8,1.9);'
    s += r'\node[left,inner sep=4pt] at (1.6,2.9) {%s};' % t[0]
    for (x, y) in ((2.5, 1.6), (2.65, 1.35), (2.55, 1.1), (2.7, 0.85), (2.5, 0.75)):
        s += r'\fill (%.2f,%.2f) circle (0.04);' % (x, y)
    s += r'\node[right,inner sep=4pt] at (2.9,1.3) {%s %s};' % (t[1], ratelab)
    s += r'\draw[thick] (0.5,0) circle (0.3) (5.5,0) circle (0.3); \draw[thick] (0.5,0.3) -- (5.5,0.3) (0.5,-0.3) -- (5.5,-0.3);'
    s += r'\fill (0.5,0) circle (0.05) (5.5,0) circle (0.05);'
    s += r'\fill[gray!60] (2.2,0.3) .. controls (2.6,0.62) .. (3.1,0.3) -- cycle;'
    s += arr(3.8, 0.55, 5.0, 0.55) + r'\node[above,inner sep=2pt] at (4.4,0.55) {%s};' % vlab
    s += r'\node[below,inner sep=4pt] at (3.0,-0.3) {%s};' % t[2]
    return s + END


def trolleys(L, la, lb, va, vb):
    """A 向右 va，B 向左 vb。"""
    t = {'zh': '光滑水平路軌', 'en': 'smooth horizontal track'}[L]
    s = PIC + hatch_h(-0.3, 7.3, 0)
    for x0, lab in ((0.6, la), (4.6, lb)):
        s += r'\draw[thick,fill=gray!15] (%.2f,0.25) rectangle (%.2f,1.05);' % (x0, x0 + 1.6)
        s += r'\draw[thick,fill=white] (%.2f,0.13) circle (0.12) (%.2f,0.13) circle (0.12);' % (x0 + 0.35, x0 + 1.25)
        s += r'\node at (%.2f,0.65) {%s};' % (x0 + 0.8, lab)
    s += arr(0.8, 1.45, 2.0, 1.45) + r'\node[above,inner sep=2pt] at (1.4,1.45) {%s};' % va
    s += arr(6.0, 1.45, 4.8, 1.45) + r'\node[above,inner sep=2pt] at (5.4,1.45) {%s};' % vb
    s += r'\node[below,inner sep=5pt] at (3.5,-0.15) {%s};' % t
    return s + END


def graph(segs, xmax, ymax, dx, dy, xt, yt, xl, yl, ymin=0, c=0.5, fmt=None, extra='', pts=None):
    """折線圖，方格為正方形（邊長 c）。segs：點列的列表（數據單位）；pts：[(x,y,標籤,位置)]。"""
    X = lambda x: x / dx * c
    Y = lambda y: y / dy * c
    s = PIC + r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (Y(ymin), c, X(xmax), Y(ymax))
    s += r'\draw[->,thick] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (Y(ymin), Y(ymax) + 0.6, yl)
    s += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (X(xmax) + 0.6, xl)
    f = fmt or (lambda v: ('%g' % v))
    k = 1
    yb = Y(ymin)
    while k * xt <= xmax + 1e-9:
        x = k * xt
        s += r'\draw (%.3f,0) -- ++(0,-0.08);' % X(x)
        s += r'\node[below,inner sep=2pt,font=\footnotesize,fill=white] at (%.3f,%.3f) {%s};' % (X(x), yb if ymin < 0 else 0, f(x))
        k += 1
    s += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    k = math.ceil(ymin / yt - 1e-9)
    while k * yt <= ymax + 1e-9:
        y = k * yt
        if abs(y) > 1e-9:
            s += r'\draw (0,%.3f) -- ++(-0.08,0);' % Y(y)
            s += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (Y(y), f(y) if y > 0 else '$-%s$' % f(-y))
        k += 1
    for seg in segs:
        s += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in seg) + ';'
    for (x, y, lab, pos) in (pts or []):
        s += r'\fill (%.3f,%.3f) circle (1.5pt) node[%s,inner sep=2pt] {%s};' % (X(x), Y(y), pos, lab)
    return s + extra + END


def fthumps(L):
    """兩條 F–t 曲線：P 高而窄，Q 低而闊（面積相同）。"""
    H, w = 3.2, 0.9
    s = PIC + r'\draw[->,thick] (0,0) -- (0,3.9) node[above,inner sep=2pt] {$F$}; \draw[->,thick] (0,0) -- (5.6,0) node[right,inner sep=2pt] {$t$};'
    s += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    for (hh, ww, lab, dash) in ((H, w, 'P', ''), (H / 3, 3 * w * 1.0, 'Q', 'dashed,')):
        pts = []
        for i in range(41):
            tt = ww * i / 40
            pts.append('(%.3f,%.3f)' % (0.3 + tt * 1.6, hh * math.sin(math.pi * tt / ww) ** 2))
        s += r'\draw[%svery thick] plot[smooth] coordinates {%s};' % (dash, ' '.join(pts))
    s += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {P};' % (0.3 + w * 1.6 * 0.78, H * 0.72)
    s += r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {Q};' % (0.3 + 3 * w * 1.6 * 0.72, H / 3 * 0.75)
    return s + END


def table(rows, cw=1.7, hw=3.0, rh=0.62):
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    Ht = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -Ht)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r, (hd, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, hd)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tfigs(rows_zh, rows_en, **k):
    return {'fig_zh': table(rows_zh, **k), 'fig_en': table(rows_en, **k)}


# ---------------- helper ----------------
CHECK = []
T = 'force'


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


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def SM(x, n=3):
    """數學模式內用（不含 $）。"""
    if x != 0 and (abs(x) >= 1e4 or abs(x) < 1e-3):
        return sci(x, n)
    return sf(x, n)


def U(x, n, unit):
    return '%s %s' % (S(x, n), unit)


Q = []
FD = r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{mv-mu}{t}$'

# =====================================================================
# force — MC（33）
# =====================================================================
T = 'force'

# F1 易：板球被接住
m, u, t = 0.16, 25, 0.080
F = m * u / t
Q.append(mc(1,
    r'一名外野手接住一個質量 0.16 kg、以 25 %s 飛來的板球。板球在 0.080 s 內停下。手對板球的平均力的量值是多少？' % MS,
    r'A fielder catches a cricket ball of mass 0.16 kg travelling at 25 %s. The ball is brought to rest in 0.080 s. What is the magnitude of the average force exerted by the hands on the ball?' % MS,
    U(F, 2, 'N'), [U(m * u, 2, 'N'), U(m * u * t, 2, 'N'), U(u / t, 3, 'N')], 'B',
    r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{0.16\times25}{0.080}=%s$ N。A：只計算動量改變 $%s$ N s，沒有除以時間；C：乘了時間；D：漏了質量。' % (sf(F, 2), sf(m * u, 2)),
    r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{0.16\times25}{0.080}=%s$ N. A: only the change of momentum $%s$ N s is found, not divided by the time; C: multiplied by the time; D: mass omitted.' % (sf(F, 2), sf(m * u, 2))))

# F2 易：牛頓第二定律的動量形式
Q.append(mc(1,
    r'根據牛頓第二定律，作用於一件物體的合力等於下列哪一個量？',
    r"According to Newton’s second law, the net force acting on an object is equal to which of the following quantities?",
    ('物體動量的變化率', 'the rate of change of momentum of the object'),
    [('物體的動量', 'the momentum of the object'),
     ('物體動量的改變', 'the change of momentum of the object'),
     ('物體的動量與作用時間的乘積', 'the product of the momentum of the object and the time of action')], 'C',
    r'牛頓第二定律：$F=\dfrac{\Delta p}{\Delta t}$，即合力等於動量的變化率（每單位時間的動量改變）。B 的「動量改變」等於衝量 $F\Delta t$，不是力。',
    r"Newton’s second law: $F=\dfrac{\Delta p}{\Delta t}$, i.e. the net force equals the rate of change of momentum (change of momentum per unit time). The change of momentum in B equals the impulse $F\Delta t$, not the force."))

# F3 易：氣袋原理
Q.append(mc(1,
    r'汽車撞車時，氣袋張開可以減少司機受傷。下列哪一項最能解釋氣袋的作用？',
    r'When a car crashes, an inflated airbag can reduce the injury to the driver. Which of the following best explains how the airbag works?',
    ('氣袋延長了司機停下所需的時間，令司機的動量變化率減小', 'The airbag lengthens the time for the driver to stop, so the rate of change of momentum of the driver is reduced'),
    [('氣袋減小了司機的動量改變', 'The airbag reduces the change of momentum of the driver'),
     ('氣袋令司機在較短時間內停下', 'The airbag stops the driver in a shorter time'),
     ('氣袋吸收了司機的動量，所以動量不守恆', 'The airbag absorbs the momentum of the driver, so momentum is not conserved')], 'A',
    r'司機由同一速率停下，動量改變相同（B 錯）。氣袋延長停下的時間 $\Delta t$，由 $F=\dfrac{\Delta p}{\Delta t}$，作用於司機的平均力較小。C 與事實相反；D：動量守恆只適用於不受外力的系統，與此無關。',
    r'The driver stops from the same speed, so the change of momentum is the same (B is wrong). The airbag lengthens the stopping time $\Delta t$; by $F=\dfrac{\Delta p}{\Delta t}$, the average force on the driver is smaller. C is the opposite of what happens; D: conservation of momentum applies to a system with no external force and is irrelevant here.'))

# F4 易：體操墊判斷
Q.append(mc(1,
    r'一名體操運動員由跳馬落下，落在厚軟墊上而不是硬地板上。與落在硬地板上比較（着地速率相同，着地後停下），下列哪些關於落在軟墊上的敍述是正確的？\\(1) 由着地至停下所需的時間較長。\\(2) 作用於運動員的衝量較小。\\(3) 運動員的平均減速度較小。',
    r'A gymnast lands on a thick soft mat instead of a hard floor after a vault. Compared with landing on the hard floor (same landing speed, and the gymnast comes to rest), which of the following statements about landing on the mat are correct?\\(1) The time from touching down to stopping is longer.\\(2) The impulse on the gymnast is smaller.\\(3) The average deceleration of the gymnast is smaller.',
    st('13'), [st('1'), st('12'), st('123')], 'D',
    r'着地速率相同、最後停下，所以動量改變（即衝量）相同，(2) 錯。軟墊延長停下的時間，所以平均力及平均減速度 $\dfrac{\Delta v}{\Delta t}$ 都較小，(1)、(3) 正確。',
    r'The landing speed is the same and the gymnast stops, so the change of momentum (i.e. the impulse) is the same; (2) is wrong. The mat lengthens the stopping time, so the average force and the average deceleration $\dfrac{\Delta v}{\Delta t}$ are both smaller; (1) and (3) are correct.'))

# F5 易：手機保護殼比例
F0, t0, t1 = 600, 2.0, 6.0
F1 = F0 * t0 / t1
Q.append(mc(1,
    r'一部手機跌落硬地面後停下而沒有反彈，撞擊時間為 2.0 ms，地面對手機的平均力為 600 N。為手機加上保護殼後，從同一高度跌下，撞擊時間變為 6.0 ms。地面對手機的平均力變為多少？',
    r'A mobile phone falls onto a hard floor and stops without bouncing. The impact time is 2.0 ms and the average force on the phone by the floor is 600 N. After a protective case is put on, the phone falls from the same height and the impact time becomes 6.0 ms. What does the average force on the phone by the floor become?',
    U(F1, 3, 'N'), [U(F0 * t1 / t0, 3, 'N'), U(F0, 3, 'N'), U(F0 / 9, 2, 'N')], 'A',
    r'動量改變相同，$F\propto\dfrac{1}{\Delta t}$：$F^{\prime}=600\times\dfrac{2.0}{6.0}=%s$ N。B：比例倒轉；C：誤以為力不變；D：誤以為 $F\propto\dfrac{1}{(\Delta t)^2}$。' % sf(F1, 3),
    r'The change of momentum is the same, so $F\propto\dfrac{1}{\Delta t}$: $F^{\prime}=600\times\dfrac{2.0}{6.0}=%s$ N. B: ratio inverted; C: force wrongly assumed unchanged; D: $F\propto\dfrac{1}{(\Delta t)^2}$ wrongly assumed.' % sf(F1, 3)))

# F6 易：單位
Q.append(mc(1,
    r'下列哪一個是「動量的變化率」的單位？',
    r'Which of the following is a unit of "rate of change of momentum"?',
    'N', ['N s', KMS, 'J'], 'A',
    r'動量的單位是 kg m s$^{-1}$，除以時間 (s) 得 kg m s$^{-2}$，即 N。N s（等於 kg m s$^{-1}$）是動量或衝量的單位；J 是能量的單位。',
    r'The unit of momentum is kg m s$^{-1}$; dividing by time (s) gives kg m s$^{-2}$, i.e. N. N s (equal to kg m s$^{-1}$) is the unit of momentum or impulse; J is the unit of energy.'))
# 修正答案位置令分佈平均：F6 用 'A'。

# F7 易：小球撞牆以相同速率反彈
m, u, v, t = 0.050, 6.0, 6.0, 0.020
F = m * (u + v) / t
Q.append(mc(1,
    r'一個質量 0.050 kg 的小球以 6.0 %s 垂直撞向一幅牆，並以 6.0 %s 沿原路反彈。球與牆接觸的時間為 0.020 s。牆對球的平均力的量值是多少？' % (MS, MS),
    r'A small ball of mass 0.050 kg hits a wall normally at 6.0 %s and rebounds along its original path at 6.0 %s. The ball is in contact with the wall for 0.020 s. What is the magnitude of the average force exerted by the wall on the ball?' % (MS, MS),
    U(F, 2, 'N'), ['0 N', U(m * u / t, 2, 'N'), U(m * (u + v), 2, 'N')], 'B',
    r'取離開牆為正：$\Delta p=0.050\times6.0-0.050\times(-6.0)=0.60$ N s；$F=\dfrac{0.60}{0.020}=%s$ N。A：誤以為速率相同動量改變為零；C：漏了反彈部分；D：沒有除以時間。' % sf(F, 2),
    r'Taking away from the wall as positive: $\Delta p=0.050\times6.0-0.050\times(-6.0)=0.60$ N s; $F=\dfrac{0.60}{0.020}=%s$ N. A: same speed wrongly taken as zero change of momentum; C: rebound ignored; D: not divided by the time.' % sf(F, 2)))

# F9 易：動量由 8000 增至 20000
p1, p2, t = 8000, 20000, 6.0
F = (p2 - p1) / t
Q.append(mc(1,
    r'一架汽車沿直路加速，它的動量在 6.0 s 內由 8000 %s 均勻增至 20000 %s。作用於汽車的合力是多少？' % (KMS, KMS),
    r'A car accelerates along a straight road. Its momentum increases uniformly from 8000 %s to 20000 %s in 6.0 s. What is the net force acting on the car?' % (KMS, KMS),
    U(F, 2, 'N'), [U(p2 / t, 3, 'N'), U(p1 / t, 3, 'N'), U((p2 - p1) * t, 2, 'N')], 'C',
    r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{20000-8000}{6.0}=%s$ N。A：用了末動量除以時間；B：用了初動量除以時間；D：乘了時間。' % sf(F, 2),
    r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{20000-8000}{6.0}=%s$ N. A: final momentum divided by time; B: initial momentum divided by time; D: multiplied by the time.' % sf(F, 2)))

# F10 易：哪一項設計是縮短撞擊時間以增大力
Q.append(mc(1,
    r'下列哪一項的設計是透過縮短撞擊時間來「增大」撞擊力？',
    r'Which of the following is designed to INCREASE the impact force by shortening the time of impact?',
    ('鐵鎚的鋼製鎚頭', 'the steel head of a hammer'),
    [('單車頭盔內的發泡膠', 'the foam inside a bicycle helmet'),
     ('跳彈床的彈床面', 'the bed of a trampoline'),
     ('包裝用的氣泡膠紙', 'bubble wrap used in packaging')], 'D',
    r'鋼製鎚頭堅硬、不易變形，打在釘上時在極短時間內停下，由 $F=\dfrac{\Delta p}{\Delta t}$ 產生很大的力把釘打入。其餘三項都是延長撞擊時間以減小力。',
    r'The steel head is hard and hardly deforms, so it stops in a very short time when it hits a nail. By $F=\dfrac{\Delta p}{\Delta t}$ a large force is produced to drive in the nail. The other three all lengthen the impact time to reduce the force.'))

# F26 易：氣袋數據
m, u, t = 5.0, 14, 0.070
F = m * u / t
Q.append(mc(1,
    r'撞車時，司機頭部（質量 5.0 kg）以 14 %s 撞向張開的氣袋，經 0.070 s 停下。氣袋對頭部的平均力是多少？' % MS,
    r'In a crash, the head of a driver (mass 5.0 kg) moves into an inflated airbag at 14 %s and stops in 0.070 s. What is the average force exerted by the airbag on the head?' % MS,
    U(F, 2, 'N'), [U(m * u, 2, 'N'), U(u / t, 2, 'N'), U(m * u * t, 2, 'N')], 'A',
    r'$F=\dfrac{mu}{t}=\dfrac{5.0\times14}{0.070}=%s$ N（即 $1.0\times10^{3}$ N）。B：只計動量；C：漏了質量；D：乘了時間。' % sf(F, 2),
    r'$F=\dfrac{mu}{t}=\dfrac{5.0\times14}{0.070}=%s$ N (i.e. $1.0\times10^{3}$ N). B: momentum only; C: mass omitted; D: multiplied by the time.' % sf(F, 2)))
Q[-1]['opts'][0] = r'$1.0\times10^{3}$ N'
CHECK[-1] = (Q[-1]['opts'], r'$1.0\times10^{3}$ N', 'A')

# ---------- 中 ----------
# F12 中：網球發球（ms）
m, v, t = 0.057, 50, 4.0e-3
F = m * v / t
Q.append(mc(2,
    r'網球員發球時，球拍把一個質量 0.057 kg、原本靜止的網球擊出，網球離開球拍時的速率為 50 %s。球與球拍接觸的時間為 4.0 ms。球拍對網球的平均力是多少？' % MS,
    r'When serving, a player hits a tennis ball of mass 0.057 kg, initially at rest, with a racket. The ball leaves the racket at 50 %s. The contact time between the ball and the racket is 4.0 ms. What is the average force exerted by the racket on the ball?' % MS,
    U(F, 3, 'N'), [U(m * v / 4.0, 3, 'N'), U(m * v / 0.4e-3, 3, 'N'), U(2 * F, 3, 'N')], 'D',
    r'$F=\dfrac{0.057\times50}{4.0\times10^{-3}}=%s$ N。A：沒有把 ms 換算成 s；B：把 4.0 ms 錯誤換算成 $4.0\times10^{-4}$ s；C：誤把平均力當作最大力的一半而乘 2。' % sf(F, 3),
    r'$F=\dfrac{0.057\times50}{4.0\times10^{-3}}=%s$ N. A: ms not converted to s; B: 4.0 ms wrongly converted to $4.0\times10^{-4}$ s; C: wrongly doubled.' % sf(F, 3)))
Q[-1]['opts'] = [U(m * v / 4.0, 3, 'N'), U(m * v / 0.4e-3, 3, 'N'), U(2 * F, 3, 'N'), U(F, 3, 'N')]
CHECK[-1] = (Q[-1]['opts'], U(F, 3, 'N'), 'D')
Q[-1]['why_zh'] = r'$F=\dfrac{0.057\times50}{4.0\times10^{-3}}=%s$ N。A：沒有把 ms 換算成 s；B：把 4.0 ms 錯誤換算成 $4.0\times10^{-4}$ s；C：誤把答案乘 2。' % sf(F, 3)
Q[-1]['why_en'] = r'$F=\dfrac{0.057\times50}{4.0\times10^{-3}}=%s$ N. A: ms not converted to s; B: 4.0 ms wrongly converted to $4.0\times10^{-4}$ s; C: answer wrongly doubled.' % sf(F, 3)

# F13 中：球豎直撞地反彈
m, u, v, t = 0.40, 8.0, 6.0, 0.050
F = m * (u + v) / t
Q.append(mc(2,
    r'一個質量 0.40 kg 的球豎直落下，以 8.0 %s 撞擊地面，然後以 6.0 %s 豎直向上反彈。球與地面接觸 0.050 s。在接觸期間，作用於球的平均合力是多少？' % (MS, MS),
    r'A ball of mass 0.40 kg falls vertically and hits the ground at 8.0 %s. It rebounds vertically upwards at 6.0 %s. The ball is in contact with the ground for 0.050 s. What is the average net force on the ball during the contact?' % (MS, MS),
    ('%s N，向上' % sf(F, 3), '%s N, upwards' % sf(F, 3)),
    [('%s N，向下' % sf(F, 3), '%s N, downwards' % sf(F, 3)),
     ('%s N，向上' % sf(m * (u - v) / t, 2), '%s N, upwards' % sf(m * (u - v) / t, 2)),
     ('%s N，向上' % sf(m * u / t, 2), '%s N, upwards' % sf(m * u / t, 2))], 'A',
    r'取向上為正：$\Delta p=0.40(6.0)-0.40(-8.0)=5.6$ N s；$F=\dfrac{5.6}{0.050}=%s$ N，向上。B：方向錯（動量改變向上）；C：速率相減；D：漏了反彈部分。' % sf(F, 3),
    r'Taking upwards as positive: $\Delta p=0.40(6.0)-0.40(-8.0)=5.6$ N s; $F=\dfrac{5.6}{0.050}=%s$ N, upwards. B: wrong direction (the change of momentum is upwards); C: speeds subtracted; D: rebound ignored.' % sf(F, 3)))

# F14 中：水柱射牆不反彈
r_, v = 1.5, 12
F = r_ * v
Q.append(mc(2,
    r'一條水管把水平水柱射向一幅牆。水以 12 %s 撞牆，每秒有 1.5 kg 的水撞到牆上，撞牆後水沿牆面流下（水平方向不反彈）。水對牆的平均水平力是多少？' % MS,
    r'A hose directs a horizontal jet of water at a wall. The water hits the wall at 12 %s and 1.5 kg of water hits the wall every second. After hitting the wall the water runs down the wall (no horizontal rebound). What is the average horizontal force exerted by the water on the wall?' % MS,
    U(F, 2, 'N'), [U(2 * F, 2, 'N'), U(0.5 * r_ * v ** 2, 3, 'N'), U(r_ / v, 3, 'N')], 'B',
    r'每秒水平動量改變 $=\dfrac{\Delta m}{\Delta t}v=1.5\times12=%s$ N。A：誤以為水反彈；C：計算了每秒的動能 $\frac{1}{2}\dfrac{\Delta m}{\Delta t}v^2$；D：把質量除以速率。' % sf(F, 2),
    r'Change of horizontal momentum per second $=\dfrac{\Delta m}{\Delta t}v=1.5\times12=%s$ N. A: water wrongly assumed to rebound; C: kinetic energy per second $\frac{1}{2}\dfrac{\Delta m}{\Delta t}v^2$ calculated; D: mass divided by speed.' % sf(F, 2)))
Q[-1]['opts'] = [U(2 * F, 2, 'N'), U(F, 2, 'N'), U(0.5 * r_ * v ** 2, 3, 'N'), U(r_ / v, 3, 'N')]
CHECK[-1] = (Q[-1]['opts'], U(F, 2, 'N'), 'B')

# F15 中：鎚釘
m, u, t = 0.80, 6.0, 2.0e-3
F = m * u / t
Q.append(mc(2,
    r'一個質量 0.80 kg 的鎚頭以 6.0 %s 打在一口釘上，並在 2.0 ms 內停下（不反彈）。釘對鎚頭的平均力的量值是多少？' % MS,
    r'A hammer head of mass 0.80 kg hits a nail at 6.0 %s and comes to rest in 2.0 ms (no rebound). What is the magnitude of the average force exerted by the nail on the hammer head?' % MS,
    r'$%s$ N' % sci(F, 2), [r'$%s$ N' % sci(F / 2, 2), '%s N' % sf(m * u / 2.0, 2), r'$%s$ N' % sci(2 * F, 2)], 'C',
    r'$F=\dfrac{0.80\times6.0}{2.0\times10^{-3}}=%s$ N。A：誤用平均速度 3.0 %s 代替初速；B：沒有把 ms 換算成 s；D：誤以為鎚頭反彈。' % (sci(F, 2), MS),
    r'$F=\dfrac{0.80\times6.0}{2.0\times10^{-3}}=%s$ N. A: average velocity 3.0 %s wrongly used instead of the initial velocity; B: ms not converted to s; D: hammer wrongly assumed to rebound.' % (sci(F, 2), MS)))

# F16 中：相同制動力、相同動量 → 相同時間
Q.append(mc(2,
    r'一架質量 1000 kg 的私家車以 20 %s 行駛，一架質量 4000 kg 的貨車以 5.0 %s 行駛。兩車受相同的恆定制動力而停下。下列哪一項正確比較兩車停下所需的時間？' % (MS, MS),
    r'A car of mass 1000 kg travels at 20 %s and a lorry of mass 4000 kg travels at 5.0 %s. Both are brought to rest by the same constant braking force. Which of the following correctly compares the times taken for them to stop?' % (MS, MS),
    ('兩車所需的時間相同', 'The times taken are the same'),
    [('私家車所需的時間較長', 'The car takes a longer time'),
     ('貨車所需的時間較長', 'The lorry takes a longer time'),
     ('資料不足，無法比較', 'They cannot be compared from the information given')], 'D',
    r'私家車動量 $=1000\times20=20000$ kg m s$^{-1}$；貨車動量 $=4000\times5.0=20000$ kg m s$^{-1}$。$\Delta t=\dfrac{\Delta p}{F}$，動量改變及力都相同，所以時間相同。B 只看速率；C 只看質量。',
    r'Momentum of car $=1000\times20=20000$ kg m s$^{-1}$; momentum of lorry $=4000\times5.0=20000$ kg m s$^{-1}$. $\Delta t=\dfrac{\Delta p}{F}$; both the change of momentum and the force are the same, so the times are equal. B considers speed only; C considers mass only.'))
Q[-1]['opts_zh'] = ['私家車所需的時間較長', '貨車所需的時間較長', '資料不足，無法比較', '兩車所需的時間相同']
Q[-1]['opts_en'] = ['The car takes a longer time', 'The lorry takes a longer time', 'They cannot be compared from the information given', 'The times taken are the same']
CHECK[-2] = (Q[-1]['opts_zh'], '兩車所需的時間相同', 'D')
CHECK[-1] = (Q[-1]['opts_en'], 'The times taken are the same', 'D')
Q[-1]['why_zh'] = r'私家車動量 $=1000\times20=20000$ kg m s$^{-1}$；貨車動量 $=4000\times5.0=20000$ kg m s$^{-1}$。$\Delta t=\dfrac{\Delta p}{F}$，動量改變及力都相同，所以時間相同。A 只看速率；B 只看質量。'
Q[-1]['why_en'] = r'Momentum of car $=1000\times20=20000$ kg m s$^{-1}$; momentum of lorry $=4000\times5.0=20000$ kg m s$^{-1}$. $\Delta t=\dfrac{\Delta p}{F}$; both the change of momentum and the force are the same, so the times are equal. A considers speed only; B considers mass only.'

# F17 中：蛋落在石屎與海綿，哪些相同
Q.append(mc(2,
    r'兩隻相同的蛋從同一高度由靜止落下，一隻落在石屎地上，另一隻落在海綿上，兩隻蛋着地後都停下而不反彈。在兩次撞擊中，下列哪些物理量相同？\\(1) 蛋的動量改變\\(2) 作用於蛋的衝量\\(3) 作用於蛋的平均力',
    r'Two identical eggs are dropped from rest from the same height. One lands on a concrete floor and the other on a sponge. Both eggs stop without bouncing. Which of the following quantities are the same in the two impacts?\\(1) the change of momentum of the egg\\(2) the impulse on the egg\\(3) the average force on the egg',
    st('12'), [st('1'), st('3'), st('123')], 'A',
    r'着地速率相同，末速都是零，所以動量改變相同；衝量等於動量改變，也相同。海綿延長撞擊時間，平均力較小，所以 (3) 不同。',
    r'The landing speeds are the same and both end at rest, so the changes of momentum are the same; the impulse equals the change of momentum and is also the same. The sponge lengthens the impact time, so the average force is smaller; (3) is different.'))

# F18 中：發球機
n, m, v = 2, 0.058, 30
F = n * m * v
Q.append(mc(2,
    r'一部網球發球機每秒把 2 個網球從靜止水平射出，每個網球質量 0.058 kg，射出時速率為 30 %s。網球作用於發球機的平均水平力是多少？' % MS,
    r'A tennis-ball machine fires 2 tennis balls horizontally every second from rest. Each ball has a mass of 0.058 kg and leaves at 30 %s. What is the average horizontal force exerted by the balls on the machine?' % MS,
    U(F, 3, 'N'), [U(m * v, 3, 'N'), U(m * v / n, 3, 'N'), U(n * 0.5 * m * v ** 2, 3, 'N')], 'B',
    r'每秒給予網球的動量 $=2\times0.058\times30=%s$ kg m s$^{-1}$，所以發球機對網球的平均力為 %s N；由牛頓第三定律，網球對發球機的力大小相同。A：只計一個網球；C：除以 2；D：計算了每秒的動能。' % (sf(F, 3), sf(F, 3)),
    r"Momentum given to the balls per second $=2\times0.058\times30=%s$ kg m s$^{-1}$, so the average force on the balls is %s N. By Newton’s third law, the force on the machine has the same magnitude. A: one ball only; C: divided by 2; D: kinetic energy per second calculated." % (sf(F, 3), sf(F, 3))))
Q[-1]['opts'] = [U(m * v, 3, 'N'), U(F, 3, 'N'), U(m * v / n, 3, 'N'), U(n * 0.5 * m * v ** 2, 3, 'N')]
CHECK[-1] = (Q[-1]['opts'], U(F, 3, 'N'), 'B')

# F19 中：p–t 圖斜率
F = (14 - 2) / 4
Q.append(mc(2,
    r'下圖顯示一件物體的動量 $p$ 隨時間 $t$ 的變化。作用於物體的合力是多少？',
    r'The graph shows how the momentum $p$ of an object varies with time $t$. What is the net force acting on the object?',
    U(F, 2, 'N'), [U(14 / 4, 2, 'N'), U(4 / 12, 2, 'N'), U(14 * 4 / 2, 2, 'N')], 'C',
    r'p–t 圖的斜率等於合力：$F=\dfrac{14-2}{4}=%s$ N。A：用了末動量除以時間，沒有減去初動量；B：斜率倒轉；D：計算了錯誤的「面積」。' % sf(F, 2),
    r'The slope of a p–t graph equals the net force: $F=\dfrac{14-2}{4}=%s$ N. A: final momentum divided by time without subtracting the initial momentum; B: slope inverted; D: a wrong "area" calculated.' % sf(F, 2),
    fig=graph([[(0, 2), (4, 14)]], 5, 16, 1, 2, 1, 2, r'$t$ / s', r'$p$ / kg m s$^{-1}$')))
Q[-1]['opts'] = [U(14 / 4, 2, 'N'), U(4 / 12, 2, 'N'), U(F, 2, 'N'), U(14 * 4 / 2, 2, 'N')]
CHECK[-1] = (Q[-1]['opts'], U(F, 2, 'N'), 'C')

# F20 中：p–t 圖三段判斷
Q.append(mc(2,
    r'下圖顯示一架沿直線運動的小車的動量 $p$ 隨時間 $t$ 的變化。下列哪些敍述是正確的？\\(1) 在 AB 段，作用於小車的合力為零。\\(2) 在 BC 段，合力的方向與在 OA 段的相反。\\(3) 在 AB 段，小車靜止。',
    r'The graph shows how the momentum $p$ of a trolley moving along a straight line varies with time $t$. Which of the following statements are correct?\\(1) In section AB, the net force on the trolley is zero.\\(2) In section BC, the direction of the net force is opposite to that in section OA.\\(3) In section AB, the trolley is at rest.',
    st('12'), [st('1'), st('13'), st('23')], 'D',
    r'合力 = p–t 圖的斜率。AB 段斜率為零，合力為零，(1) 正確；BC 段斜率為負，OA 段為正，方向相反，(2) 正確。AB 段動量不變但不為零，小車以勻速運動而不是靜止，(3) 錯。',
    r'Net force = slope of the p–t graph. In AB the slope is zero, so the net force is zero; (1) is correct. In BC the slope is negative while in OA it is positive, so the directions are opposite; (2) is correct. In AB the momentum is constant but not zero, so the trolley moves with uniform velocity rather than being at rest; (3) is wrong.',
    fig=graph([[(0, 0), (2, 8), (5, 8), (7, 0)]], 8, 10, 1, 2, 1, 2, r'$t$ / s', r'$p$ / kg m s$^{-1}$',
              pts=[(0, 0, 'O', 'above left'), (2, 8, 'A', 'above'), (5, 8, 'B', 'above'), (7, 0, 'C', 'above right')])))
Q[-1]['opts_zh'] = [st('1')[0], st('13')[0], st('23')[0], st('12')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('13')[1], st('23')[1], st('12')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('12')[0], 'D')
CHECK[-1] = (Q[-1]['opts_en'], st('12')[1], 'D')

# F21 中：排球扣殺
m, u, v, t = 0.27, 4.0, 18, 0.020
F = m * (u + v) / t
Q.append(mc(2,
    r'一個質量 0.27 kg 的排球以 4.0 %s 豎直向上運動時被球員扣殺，排球隨即以 18 %s 豎直向下運動。手與球接觸 0.020 s。手對排球的平均力的量值是多少？（排球的重量可略去不計）' % (MS, MS),
    r'A volleyball of mass 0.27 kg is moving vertically upwards at 4.0 %s when it is spiked by a player. The ball then moves vertically downwards at 18 %s. The hand is in contact with the ball for 0.020 s. What is the magnitude of the average force exerted by the hand on the ball? (Neglect the weight of the ball.)' % (MS, MS),
    U(F, 3, 'N'), [U(m * (v - u) / t, 3, 'N'), U(m * v / t, 3, 'N'), U(m * (u + v), 3, 'N')], 'A',
    r'取向下為正：$\Delta p=0.27(18)-0.27(-4.0)=%s$ N s；$F=\dfrac{%s}{0.020}=%s$ N。B：速度方向相反卻把速率相減；C：漏了初動量；D：沒有除以時間。' % (sf(m * (u + v), 3), sf(m * (u + v), 3), sf(F, 3)),
    r'Taking downwards as positive: $\Delta p=0.27(18)-0.27(-4.0)=%s$ N s; $F=\dfrac{%s}{0.020}=%s$ N. B: speeds subtracted although the directions are opposite; C: initial momentum omitted; D: not divided by the time.' % (sf(m * (u + v), 3), sf(m * (u + v), 3), sf(F, 3))))

# F22 中：撞毀區距離比
Q.append(mc(2,
    r'兩架相同的汽車 X 和 Y 以相同速率撞向一幅牆並停下。X 有撞毀區，車頭在撞擊期間被壓縮 0.60 m；Y 的車頭只被壓縮 0.15 m。假設兩車在撞擊期間均勻減速。X 與 Y 所受平均撞擊力之比是多少？',
    r'Two identical cars X and Y hit a wall at the same speed and stop. X has a crumple zone and its front is compressed by 0.60 m during the impact; the front of Y is compressed by only 0.15 m. Assume both cars decelerate uniformly during the impact. What is the ratio of the average impact force on X to that on Y?',
    '1 : 4', ['4 : 1', '1 : 16', '1 : 2'], 'B',
    r'均勻減速時平均速度 $=\dfrac{u}{2}$，相同，所以停下時間 $t=\dfrac{2s}{u}\propto s$：$t_X:t_Y=4:1$。動量改變相同，$F\propto\dfrac{1}{t}$，所以 $F_X:F_Y=1:4$。A：比例倒轉；C：誤以為 $F\propto\dfrac{1}{s^2}$；D：誤以為 $F\propto\dfrac{1}{\sqrt{s}}$。',
    r'For uniform deceleration the average velocity $=\dfrac{u}{2}$ is the same, so the stopping time $t=\dfrac{2s}{u}\propto s$: $t_X:t_Y=4:1$. The change of momentum is the same and $F\propto\dfrac{1}{t}$, so $F_X:F_Y=1:4$. A: ratio inverted; C: $F\propto\dfrac{1}{s^2}$ wrongly assumed; D: $F\propto\dfrac{1}{\sqrt{s}}$ wrongly assumed.'))
Q[-1]['opts'] = ['4 : 1', '1 : 4', '1 : 16', '1 : 2']
CHECK[-1] = (Q[-1]['opts'], '1 : 4', 'B')

# F23 中：彈床與地板比較
Q.append(mc(2,
    r'一個小孩以相同速率分別落在彈床和硬地板上，兩次都在着地後停下（不計反彈）。與落在硬地板上比較，落在彈床上時，下列哪一項正確？',
    r'A child lands at the same speed on a trampoline and on a hard floor, coming to rest each time (ignore any rebound). Compared with landing on the hard floor, which of the following is correct for landing on the trampoline?',
    ('動量改變相同，停下所需時間較長，平均力較小', 'Change of momentum is the same, stopping time is longer, average force is smaller'),
    [('動量改變較小，停下所需時間較長，平均力較小', 'Change of momentum is smaller, stopping time is longer, average force is smaller'),
     ('動量改變相同，停下所需時間較短，平均力較小', 'Change of momentum is the same, stopping time is shorter, average force is smaller'),
     ('動量改變相同，停下所需時間較長，平均力相同', 'Change of momentum is the same, stopping time is longer, average force is the same')], 'C',
    r'初速相同、末速為零，動量改變相同。彈床面下陷，延長停下時間，由 $F=\dfrac{\Delta p}{\Delta t}$，平均力較小。A：動量改變不會較小；B：時間應較長；D：時間較長則力較小。',
    r'Same initial speed and final speed zero, so the change of momentum is the same. The trampoline bed sinks and lengthens the stopping time; by $F=\dfrac{\Delta p}{\Delta t}$ the average force is smaller. A: the change of momentum is not smaller; B: the time is longer; D: a longer time means a smaller force.'))

# F24 中：v–t 圖（ms）求平均力
m = 0.10
F = m * (5 - (-3)) / 0.040
Q.append(mc(2,
    r'一個質量 0.10 kg 的球沿水平方向撞向一塊硬板後反彈。下圖顯示球的速度 $v$ 隨時間 $t$ 的變化（取球原本的運動方向為正）。在撞擊期間，硬板對球的平均力的量值是多少？',
    r'A ball of mass 0.10 kg moves horizontally, hits a hard board and rebounds. The graph shows how the velocity $v$ of the ball varies with time $t$ (the original direction of motion is taken as positive). What is the magnitude of the average force exerted by the board on the ball during the impact?',
    U(F, 2, 'N'), [U(m * 2 / 0.040, 2, 'N'), U(m * 8 / 0.050, 2, 'N'), U(m * 8 / 40, 3, 'N')], 'D',
    r'由圖：撞擊由 $t=10$ ms 至 $50$ ms，$\Delta t=0.040$ s；速度由 $+5$ 變為 $-3$ %s。$F=\dfrac{0.10\times8}{0.040}=%s$ N。A：把速度相減得 2 %s；B：時間誤用 50 ms；C：沒有把 ms 換算成 s。' % (MS, sf(F, 2), MS),
    r'From the graph: the impact lasts from $t=10$ ms to $50$ ms, so $\Delta t=0.040$ s; the velocity changes from $+5$ to $-3$ %s. $F=\dfrac{0.10\times8}{0.040}=%s$ N. A: velocities subtracted as 5 − 3 = 2 %s; B: 50 ms wrongly used as the time; C: ms not converted to s.' % (MS, sf(F, 2), MS),
    fig=graph([[(0, 5), (10, 5), (50, -3), (60, -3)]], 70, 6, 10, 1, 10, 1, r'$t$ / ms', r'$v$ / m s$^{-1}$', ymin=-4)))

# F27 中：黏土 vs 反彈
Q.append(mc(2,
    r'兩個質量相同的球 P 和 Q 以相同速率垂直撞向一幅牆。P 是黏土球，撞牆後黏在牆上；Q 是彈性球，以相同速率反彈。兩球與牆的接觸時間相同。牆對 Q 的平均力是牆對 P 的平均力的多少倍？',
    r'Two balls P and Q of the same mass hit a wall normally at the same speed. P is made of clay and sticks to the wall; Q is an elastic ball and rebounds at the same speed. Both are in contact with the wall for the same time. How many times is the average force on Q by the wall compared with that on P?',
    '2', ['1', '4', r'$\dfrac{1}{2}$'], 'B',
    r'P：$\Delta p=mu$；Q：$\Delta p=mu-m(-u)=2mu$。時間相同，所以力之比為 2。A：誤以為反彈不影響動量改變；C：誤以為力與速度改變的平方成正比（$2^2=4$）；D：比例倒轉。',
    r'P: $\Delta p=mu$; Q: $\Delta p=mu-m(-u)=2mu$. The times are the same, so the force ratio is 2. A: rebound wrongly thought not to affect the change of momentum; C: force wrongly taken as proportional to the square of the change in velocity ($2^2=4$); D: ratio inverted.'))

# F29 中：F–t 曲線（有／沒有氣袋）
Q.append(mc(2,
    r'在一次撞擊測試中，假人頭部以相同速率撞向擋風玻璃（沒有氣袋）或撞向張開的氣袋，兩次都停下。下圖的曲線 P 和 Q 顯示兩次撞擊中作用於頭部的力 $F$ 隨時間 $t$ 的變化，兩條曲線下的面積相等。下列哪些敍述是正確的？\\(1) 兩次撞擊中頭部的動量改變相同。\\(2) 曲線 P 代表撞向氣袋。\\(3) 撞向氣袋時頭部所受的平均力較小。',
    r'In a crash test, the head of a dummy hits either the windscreen (no airbag) or an inflated airbag at the same speed, and stops each time. Curves P and Q in the graph show how the force $F$ on the head varies with time $t$ in the two impacts; the areas under the two curves are equal. Which of the following statements are correct?\\(1) The change of momentum of the head is the same in both impacts.\\(2) Curve P represents hitting the airbag.\\(3) The average force on the head is smaller when it hits the airbag.',
    st('13'), [st('12'), st('2'), st('123')], 'A',
    r'F–t 圖下的面積 = 動量改變，面積相等，(1) 正確。氣袋延長撞擊時間、降低力，應是低而闊的 Q，(2) 錯。氣袋撞擊時間較長，平均力較小，(3) 正確。',
    r'Area under an F–t graph = change of momentum; the areas are equal, so (1) is correct. The airbag lengthens the impact time and lowers the force, so it is the low, wide curve Q; (2) is wrong. With the airbag the impact time is longer and the average force smaller; (3) is correct.',
    **figs(lambda L: fthumps(L))))
Q[-1].pop('fig_en'); Q[-1]['fig'] = Q[-1].pop('fig_zh')

# F33 中：最短停下時間
m, u, Fm = 6.0, 15, 4000
t = m * u / Fm
Q.append(mc(2,
    r'撞車時，假人頭部（質量 6.0 kg）以 15 %s 撞向氣袋並停下。若頭部所受的平均力不可超過 4000 N，氣袋最少要令頭部在多長時間內停下？' % MS,
    r'In a crash, the head of a dummy (mass 6.0 kg) moves into an airbag at 15 %s and stops. If the average force on the head must not exceed 4000 N, what is the minimum time over which the airbag must stop the head?' % MS,
    U(t, 3, 's'), [U(Fm / (m * u), 3, 's'), U(t / 2, 3, 's'), U(m * u ** 2 / Fm, 3, 's')], 'C',
    r'$\Delta t=\dfrac{\Delta p}{F}=\dfrac{6.0\times15}{4000}=%s$ s。A：比例倒轉；B：誤除以 2；D：用了 $mu^2$。' % sf(t, 3),
    r'$\Delta t=\dfrac{\Delta p}{F}=\dfrac{6.0\times15}{4000}=%s$ s. A: ratio inverted; B: wrongly halved; D: $mu^2$ used.' % sf(t, 3)))
Q[-1]['opts'] = [U(Fm / (m * u), 3, 's'), U(t / 2, 3, 's'), U(t, 3, 's'), U(m * u ** 2 / Fm, 3, 's')]
CHECK[-1] = (Q[-1]['opts'], U(t, 3, 's'), 'C')

# ---------- 難 ----------
# F11 難：黏土落地，地面平均力（含重量）
m, h, t = 0.20, 1.8, 0.030
u = math.sqrt(2 * g * h)
Fn = m * u / t
Ff = Fn + m * g
Q.append(mc(3,
    r'一團質量 0.20 kg 的黏土從 1.8 m 高處由靜止落下，落地後在 0.030 s 內停下，沒有反彈。地面對黏土的平均力是多少？' + GT,
    r'A lump of clay of mass 0.20 kg is dropped from rest from a height of 1.8 m. It hits the floor and stops in 0.030 s without bouncing. What is the average force exerted by the floor on the clay? ' + GTE,
    U(Ff, 3, 'N'), [U(Fn, 3, 'N'), U(Fn - m * g, 3, 'N'), U(m * 2 * g * h / t, 3, 'N')], 'D',
    r'着地速率 $u=\sqrt{2gh}=\sqrt{2(9.81)(1.8)}=%s$ %s。平均合力 $=\dfrac{0.20\times%s}{0.030}=%s$ N（向上）。合力 $=R-mg$，所以 $R=%s+%s=%s$ N。A：漏了重量（這是合力）；B：把重量減去；C：漏了開方。' % (sf(u, 3), MS, sf(u, 3), sf(Fn, 3), sf(Fn, 3), sf(m * g, 3), sf(Ff, 3)),
    r'Landing speed $u=\sqrt{2gh}=\sqrt{2(9.81)(1.8)}=%s$ %s. Average net force $=\dfrac{0.20\times%s}{0.030}=%s$ N (upwards). Net force $=R-mg$, so $R=%s+%s=%s$ N. A: weight omitted (this is the net force); B: weight subtracted; C: square root omitted.' % (sf(u, 3), MS, sf(u, 3), sf(Fn, 3), sf(Fn, 3), sf(m * g, 3), sf(Ff, 3))))
Q[-1]['opts'] = [U(Fn, 3, 'N'), U(Fn - m * g, 3, 'N'), U(m * 2 * g * h / t, 3, 'N'), U(Ff, 3, 'N')]
CHECK[-1] = (Q[-1]['opts'], U(Ff, 3, 'N'), 'D')

# F25 難：穀粒落在輸送帶
rate, v = 25, 1.2
F = rate * v
Q.append(mc(3,
    r'在一間米廠內，米粒以每秒 25 kg 的速率從料斗豎直落在一條以恆定速率 1.2 %s 水平移動的輸送帶上，米粒落下後隨即與輸送帶一起移動。為保持輸送帶的速率不變，需要額外施加的水平力是多少？' % MS,
    r'In a rice mill, grains of rice fall vertically from a hopper at a rate of 25 kg per second onto a conveyor belt moving horizontally at a constant speed of 1.2 %s. The rice immediately moves along with the belt. What extra horizontal force is needed to keep the speed of the belt constant?' % MS,
    U(F, 2, 'N'), [U(rate * v / 2, 2, 'N'), U(rate * v ** 2, 2, 'N'), '0 N'], 'A',
    r'每秒有 25 kg 的米粒由水平速度 0 增至 1.2 %s，每秒水平動量增加 $25\times1.2=%s$ kg m s$^{-1}$，所需的力 $F=\dfrac{\Delta p}{\Delta t}=%s$ N。B：誤用平均速度 0.60 %s；C：用了 $v^2$（與功率混淆）；D：誤以為輸送帶勻速所以不需要力。' % (MS, sf(F, 2), sf(F, 2), MS),
    r'Every second 25 kg of rice gains a horizontal velocity from 0 to 1.2 %s, so the horizontal momentum increases by $25\times1.2=%s$ kg m s$^{-1}$ per second; the force needed is $F=\dfrac{\Delta p}{\Delta t}=%s$ N. B: average velocity 0.60 %s wrongly used; C: $v^2$ used (confused with power); D: wrongly thought that no force is needed since the belt moves at constant speed.' % (MS, sf(F, 2), sf(F, 2), MS)))

# F28 難：撐竿跳落在泡沫墊
m, h, t = 60, 4.5, 0.80
u = math.sqrt(2 * g * h)
Fn = m * u / t
Ff = Fn + m * g
Q.append(mc(3,
    r'一名質量 60 kg 的撐竿跳運動員越過橫桿後，從離泡沫墊頂面 4.5 m 的高度由靜止落下，墊子在 0.80 s 內使他停下。泡沫墊對運動員的平均力是多少？' + GT,
    r'After clearing the bar, a pole vaulter of mass 60 kg falls from rest from a height of 4.5 m above the top of a foam mat. The mat brings him to rest in 0.80 s. What is the average force exerted by the mat on the vaulter? ' + GTE,
    U(Ff, 3, 'N'), [U(Fn, 3, 'N'), U(m * g, 3, 'N'), U(m * g * h / t, 3, 'N')], 'B',
    r'着地速率 $u=\sqrt{2(9.81)(4.5)}=%s$ %s；平均合力 $=\dfrac{60\times%s}{0.80}=%s$ N。墊子的力 $=%s+60(9.81)=%s$ N。A：漏了重量；C：只計重量；D：用了 $\dfrac{mgh}{t}$（功率，不是力）。' % (sf(u, 3), MS, sf(u, 3), sf(Fn, 3), sf(Fn, 3), sf(Ff, 3)),
    r'Landing speed $u=\sqrt{2(9.81)(4.5)}=%s$ %s; average net force $=\dfrac{60\times%s}{0.80}=%s$ N. Force by the mat $=%s+60(9.81)=%s$ N. A: weight omitted; C: weight only; D: $\dfrac{mgh}{t}$ used (a power, not a force).' % (sf(u, 3), MS, sf(u, 3), sf(Fn, 3), sf(Fn, 3), sf(Ff, 3))))
Q[-1]['opts'] = [U(Fn, 3, 'N'), U(Ff, 3, 'N'), U(m * g, 3, 'N'), U(m * g * h / t, 3, 'N')]
CHECK[-1] = (Q[-1]['opts'], U(Ff, 3, 'N'), 'B')

# F30 難：冰雹打在屋頂
n, m, u, v = 200, 0.010, 15, 5.0
F = n * m * (u + v)
Q.append(mc(3,
    r'一場冰雹中，每秒有 200 粒冰雹打在一塊平放的屋頂板上。每粒冰雹質量 0.010 kg，以 15 %s 豎直向下撞擊屋頂板，然後以 5.0 %s 豎直向上反彈。冰雹對屋頂板的平均力是多少？（冰雹的重量可略去不計）' % (MS, MS),
    r'During a hailstorm, 200 hailstones hit a horizontal roof panel every second. Each hailstone has a mass of 0.010 kg, hits the panel vertically downwards at 15 %s and rebounds vertically upwards at 5.0 %s. What is the average force exerted by the hailstones on the panel? (Neglect the weight of the hailstones.)' % (MS, MS),
    U(F, 2, 'N'), [U(n * m * (u - v), 2, 'N'), U(n * m * u, 2, 'N'), U(m * (u + v), 2, 'N')], 'C',
    r'每粒冰雹的動量改變 $=0.010\times(15+5.0)=0.20$ N s；每秒 200 粒：$F=200\times0.20=%s$ N。A：速率相減；B：漏了反彈；D：只計一粒冰雹。' % sf(F, 2),
    r'Change of momentum of each hailstone $=0.010\times(15+5.0)=0.20$ N s; 200 per second: $F=200\times0.20=%s$ N. A: speeds subtracted; B: rebound ignored; D: one hailstone only.' % sf(F, 2)))
Q[-1]['opts'] = [U(n * m * (u - v), 2, 'N'), U(n * m * u, 2, 'N'), U(F, 2, 'N'), U(m * (u + v), 2, 'N')]
CHECK[-1] = (Q[-1]['opts'], U(F, 2, 'N'), 'C')

# F31 難：動量均勻減少 → 停車距離
m, u, rate = 1500, 25, 6000
t = m * u / rate
d = u / 2 * t
Q.append(mc(3,
    r'一架質量 1500 kg 的汽車以 25 %s 行駛。司機剎車後，汽車的動量以每秒 6000 %s 的恆定速率減少，直至停下。汽車由開始剎車至停下行駛了多遠？' % (MS, KMS),
    r'A car of mass 1500 kg travels at 25 %s. After the driver brakes, the momentum of the car decreases at a constant rate of 6000 %s per second until it stops. How far does the car travel from the start of braking until it stops?' % (MS, KMS),
    U(d, 3, 'm'), [U(u * t, 3, 'm'), U(t, 3, 'm'), U(u / 2 * (rate / m), 3, 'm')], 'D',
    r'初動量 $=1500\times25=37500$ kg m s$^{-1}$；停下時間 $t=\dfrac{37500}{6000}=%s$ s。勻減速，距離 $=\dfrac{u+0}{2}t=\dfrac{25}{2}\times%s=%s$ m。A：用了 $ut$，沒有考慮減速；B：誤把時間當作距離；C：把 $\dfrac{6000}{1500}=4.0$（這是減速度 4.0 m s$^{-2}$）誤當作停下時間 4.0 s，得 $\dfrac{25}{2}\times4.0=50.0$ m。' % (sf(t, 3), sf(t, 3), sf(d, 3)),
    r'Initial momentum $=1500\times25=37500$ kg m s$^{-1}$; stopping time $t=\dfrac{37500}{6000}=%s$ s. With uniform deceleration, distance $=\dfrac{u+0}{2}t=\dfrac{25}{2}\times%s=%s$ m. A: $ut$ used, ignoring the deceleration; B: the time taken as the distance; C: $\dfrac{6000}{1500}=4.0$ (which is the deceleration, 4.0 m s$^{-2}$) wrongly taken as the stopping time 4.0 s, giving $\dfrac{25}{2}\times4.0=50.0$ m.' % (sf(t, 3), sf(t, 3), sf(d, 3))))

# F32 難：消防喉水柱（密度）
rho, A, v = 1000, 3.0e-4, 20
rate = rho * A * v
F = rate * v
Q.append(mc(3,
    r'消防喉噴出的水柱截面積為 3.0 cm$^2$，水以 20 %s 水平射向一幅牆，撞牆後不反彈。水的密度為 1000 kg m$^{-3}$。水柱對牆的平均力是多少？' % MS,
    r'A fire hose produces a water jet of cross-sectional area 3.0 cm$^2$. The water hits a wall horizontally at 20 %s and does not rebound. The density of water is 1000 kg m$^{-3}$. What is the average force exerted by the jet on the wall?' % MS,
    U(F, 2, 'N'), [U(rate, 2, 'N'), U(rho * 3.0e-2 * v * v, 2, 'N'), U(0.5 * rate * v, 2, 'N')], 'A',
    r'每秒射出的水的體積 $=Av=(3.0\times10^{-4})(20)=6.0\times10^{-3}$ m$^3$，質量 $=6.0$ kg。$F=\dfrac{\Delta m}{\Delta t}v=6.0\times20=%s$ N。B：只計每秒的質量；C：把 cm$^2$ 錯誤換算成 $3.0\times10^{-2}$ m$^2$；D：誤用平均速度 $\dfrac{v}{2}$。' % sf(F, 2),
    r'Volume of water per second $=Av=(3.0\times10^{-4})(20)=6.0\times10^{-3}$ m$^3$, mass $=6.0$ kg. $F=\dfrac{\Delta m}{\Delta t}v=6.0\times20=%s$ N. B: mass per second only; C: cm$^2$ wrongly converted to $3.0\times10^{-2}$ m$^2$; D: average speed $\dfrac{v}{2}$ wrongly used.' % sf(F, 2)))
Q[-1]['opts'] = [U(F, 2, 'N'), U(rate, 2, 'N'), U(rho * 3.0e-2 * v * v, 2, 'N'), U(0.5 * rate * v, 2, 'N')]
CHECK[-1] = (Q[-1]['opts'], U(F, 2, 'N'), 'A')

# F34 難：球落下反彈，地面平均力
m, h1, h2, t = 0.20, 1.25, 0.80, 0.025
u1, u2 = math.sqrt(2 * g * h1), math.sqrt(2 * g * h2)
Fn = m * (u1 + u2) / t
Ff = Fn + m * g
Q.append(mc(3,
    r'一個質量 0.20 kg 的球從 1.25 m 高處由靜止落下，撞地後反彈至最高 0.80 m。球與地面接觸 0.025 s。地面對球的平均力是多少？' + GT,
    r'A ball of mass 0.20 kg is dropped from rest from a height of 1.25 m. After hitting the floor it rebounds to a maximum height of 0.80 m. The ball is in contact with the floor for 0.025 s. What is the average force exerted by the floor on the ball? ' + GTE,
    U(Ff, 3, 'N'), [U(Fn, 3, 'N'), U(m * (u1 - u2) / t + m * g, 3, 'N'), U(m * u1 / t + m * g, 3, 'N')], 'B',
    r'着地速率 $=\sqrt{2(9.81)(1.25)}=%s$ %s，反彈速率 $=\sqrt{2(9.81)(0.80)}=%s$ %s。取向上為正，$\Delta p=0.20(%s+%s)=%s$ N s，平均合力 $=%s$ N。地面的力 $=%s+0.20(9.81)=%s$ N。A：漏了重量；C：速率相減；D：漏了反彈。' % (sf(u1, 3), MS, sf(u2, 3), MS, sf(u1, 3), sf(u2, 3), sf(m * (u1 + u2), 3), sf(Fn, 3), sf(Fn, 3), sf(Ff, 3)),
    r'Landing speed $=\sqrt{2(9.81)(1.25)}=%s$ %s, rebound speed $=\sqrt{2(9.81)(0.80)}=%s$ %s. Taking upwards as positive, $\Delta p=0.20(%s+%s)=%s$ N s and the average net force $=%s$ N. Force by the floor $=%s+0.20(9.81)=%s$ N. A: weight omitted; C: speeds subtracted; D: rebound ignored.' % (sf(u1, 3), MS, sf(u2, 3), MS, sf(u1, 3), sf(u2, 3), sf(m * (u1 + u2), 3), sf(Fn, 3), sf(Fn, 3), sf(Ff, 3))))
Q[-1]['opts'] = [U(Fn, 3, 'N'), U(Ff, 3, 'N'), U(m * (u1 - u2) / t + m * g, 3, 'N'), U(m * u1 / t + m * g, 3, 'N')]
CHECK[-1] = (Q[-1]['opts'], U(Ff, 3, 'N'), 'B')

# =====================================================================
# mom — MC（17）
# =====================================================================
T = 'mom'

# M1 易
m, v = 0.15, 40
Q.append(mc(1,
    r'一個質量 0.15 kg 的棒球以 40 %s 飛行。棒球的動量的量值是多少？' % MS,
    r'A baseball of mass 0.15 kg flies at 40 %s. What is the magnitude of the momentum of the baseball?' % MS,
    U(m * v, 2, KMS), [U(0.5 * m * v ** 2, 3, KMS), U(0.5 * m * v, 2, KMS), U(v / m, 3, KMS)], 'C',
    r'$p=mv=0.15\times40=%s$ kg m s$^{-1}$。A：計算了動能 $\frac{1}{2}mv^2$；B：多乘了 $\frac{1}{2}$；D：把速度除以質量。' % sf(m * v, 2),
    r'$p=mv=0.15\times40=%s$ kg m s$^{-1}$. A: kinetic energy $\frac{1}{2}mv^2$ calculated; B: an extra factor $\frac{1}{2}$; D: velocity divided by mass.' % sf(m * v, 2)))

# M2 易：向量
Q.append(mc(1,
    r'汽車 P（質量 1000 kg）以 10 %s 向東行駛，汽車 Q（質量 2000 kg）以 5.0 %s 向西行駛。下列哪些敍述是正確的？\\(1) 兩車動量的量值相同。\\(2) 兩車的動量相同。\\(3) 兩車的動能相同。' % (MS, MS),
    r'Car P (mass 1000 kg) travels east at 10 %s and car Q (mass 2000 kg) travels west at 5.0 %s. Which of the following statements are correct?\\(1) The magnitudes of the momenta of the two cars are the same.\\(2) The momenta of the two cars are the same.\\(3) The kinetic energies of the two cars are the same.' % (MS, MS),
    st('1'), [st('12'), st('13'), st('123')], 'B',
    r'P：$1000\times10=10000$ kg m s$^{-1}$ 向東；Q：$2000\times5.0=10000$ kg m s$^{-1}$ 向西。量值相同，但動量是向量，方向不同，所以動量不同，(2) 錯。動能：P 為 $\frac{1}{2}(1000)(10^2)=5.0\times10^4$ J，Q 為 $\frac{1}{2}(2000)(5.0^2)=2.5\times10^4$ J，(3) 錯。',
    r'P: $1000\times10=10000$ kg m s$^{-1}$ east; Q: $2000\times5.0=10000$ kg m s$^{-1}$ west. The magnitudes are equal, but momentum is a vector and the directions differ, so the momenta are not the same; (2) is wrong. KE: P has $\frac{1}{2}(1000)(10^2)=5.0\times10^4$ J and Q has $\frac{1}{2}(2000)(5.0^2)=2.5\times10^4$ J; (3) is wrong.'))

# M3 易：單位
Q.append(mc(1,
    r'下列哪一個單位與動量的單位 kg m s$^{-1}$ 相同？',
    r'Which of the following units is equivalent to kg m s$^{-1}$, the unit of momentum?',
    'N s', [r'N s$^{-1}$', 'J s', 'N m'], 'D',
    r'1 N = 1 kg m s$^{-2}$，所以 1 N s = 1 kg m s$^{-1}$。N s$^{-1}$ = kg m s$^{-3}$；J s = kg m$^2$ s$^{-1}$；N m = J 是能量的單位。',
    r'1 N = 1 kg m s$^{-2}$, so 1 N s = 1 kg m s$^{-1}$. N s$^{-1}$ = kg m s$^{-3}$; J s = kg m$^2$ s$^{-1}$; N m = J is the unit of energy.'))

# M4 易：反彈 Δp 正負
m, u, v = 0.50, 4.0, -3.0
dp = m * (v - u)
Q.append(mc(1,
    r'一個質量 0.50 kg 的球以 4.0 %s 向右運動，撞牆後以 3.0 %s 向左反彈。取向右為正，球的動量改變是多少？' % (MS, MS),
    r'A ball of mass 0.50 kg moves to the right at 4.0 %s. It hits a wall and rebounds to the left at 3.0 %s. Taking the direction to the right as positive, what is the change of momentum of the ball?' % (MS, MS),
    r'$-%s$ N s' % sf(-dp, 2), [r'$-0.50$ N s', r'$+0.50$ N s', r'$+%s$ N s' % sf(-dp, 2)], 'C',
    r'$\Delta p=mv-mu=0.50(-3.0)-0.50(4.0)=%s$ N s。A、B：反彈速度沒有加負號（$0.50\times(3.0-4.0)$），或正負號也弄錯；D：方向錯，動量改變指向左（離開牆）。' % ('-%s' % sf(-dp, 2)),
    r'$\Delta p=mv-mu=0.50(-3.0)-0.50(4.0)=%s$ N s. A, B: the minus sign of the rebound velocity is missed ($0.50\times(3.0-4.0)$), possibly with the sign also wrong; D: wrong direction, the change of momentum points to the left (away from the wall).' % ('-%s' % sf(-dp, 2))))

# M5 易：哪一個動量最大
Q.append(mc(1,
    r'下列哪一件物體的動量最大？',
    r'Which of the following objects has the largest momentum?',
    ('一名以 5.0 %s 跑步、質量 60 kg 的跑手' % MS, 'a runner of mass 60 kg running at 5.0 %s' % MS),
    [('一顆以 400 %s 飛行、質量 0.010 kg 的子彈' % MS, 'a bullet of mass 0.010 kg flying at 400 %s' % MS),
     ('一名以 3.0 %s 踏單車、連單車質量 75 kg 的人' % MS, 'a cyclist of total mass 75 kg (with bicycle) riding at 3.0 %s' % MS),
     ('一個以 30 %s 飛行、質量 0.40 kg 的足球' % MS, 'a football of mass 0.40 kg flying at 30 %s' % MS)], 'B',
    r'動量：子彈 $0.010\times400=4.0$；跑手 $60\times5.0=300$；單車 $75\times3.0=225$；足球 $0.40\times30=12$（單位 kg m s$^{-1}$）。跑手最大。注意子彈速率最高，動能 (800 J) 也比跑手 (750 J) 大，但動量很小。',
    r'Momenta: bullet $0.010\times400=4.0$; runner $60\times5.0=300$; cyclist $75\times3.0=225$; football $0.40\times30=12$ (in kg m s$^{-1}$). The runner has the largest. Note that the bullet has the highest speed and even a larger KE (800 J) than the runner (750 J), but its momentum is very small.'))

# M6 中：由動能求動量
m, K = 4.0, 18
v = math.sqrt(2 * K / m)
p = math.sqrt(2 * m * K)
Q.append(mc(2,
    r'一個質量 4.0 kg 的保齡球沿球道滾動，動能是 18 J。保齡球動量的量值是多少？',
    r'A bowling ball of mass 4.0 kg rolls along a lane with a kinetic energy of 18 J. What is the magnitude of its momentum?',
    U(p, 2, KMS), [U(m * K, 2, KMS), U(v, 2, KMS), U(math.sqrt(m * K), 2, KMS)], 'C',
    r'$\frac{1}{2}mv^2=18$，$v=\sqrt{\dfrac{2(18)}{4.0}}=%s$ %s；$p=mv=4.0\times%s=%s$ kg m s$^{-1}$（或 $p=\sqrt{2mK}$）。A：誤用 $p=mK$；B：只求了速率；D：漏了 2，用了 $\sqrt{mK}$。' % (sf(v, 2), MS, sf(v, 2), sf(p, 2)),
    r'$\frac{1}{2}mv^2=18$, $v=\sqrt{\dfrac{2(18)}{4.0}}=%s$ %s; $p=mv=4.0\times%s=%s$ kg m s$^{-1}$ (or $p=\sqrt{2mK}$). A: $p=mK$ wrongly used; B: only the speed found; D: factor 2 omitted, $\sqrt{mK}$ used.' % (sf(v, 2), MS, sf(v, 2), sf(p, 2))))

# M7 中：相同動量，動能比
Q.append(mc(2,
    r'物體 X 和 Y 的動量量值相同。X 與 Y 的質量之比為 1 : 4。X 與 Y 的動能之比是多少？',
    r'Objects X and Y have momenta of the same magnitude. The ratio of the mass of X to that of Y is 1 : 4. What is the ratio of the kinetic energy of X to that of Y?',
    '4 : 1', ['1 : 4', '2 : 1', '16 : 1'], 'D',
    r'$K=\dfrac{p^2}{2m}$，$p$ 相同，$K\propto\dfrac{1}{m}$，所以 $K_X:K_Y=4:1$。A：誤以為 $K\propto m$；B：誤以為 $K\propto\dfrac{1}{\sqrt{m}}$；C：誤以為 $K\propto\dfrac{1}{m^2}$。',
    r'$K=\dfrac{p^2}{2m}$; with the same $p$, $K\propto\dfrac{1}{m}$, so $K_X:K_Y=4:1$. A: $K\propto m$ wrongly assumed; B: $K\propto\dfrac{1}{\sqrt{m}}$ wrongly assumed; C: $K\propto\dfrac{1}{m^2}$ wrongly assumed.'))

# M8 中：速率加倍判斷
Q.append(mc(2,
    r'一件物體沿直線運動，速率由 $v$ 增至 $2v$，方向不變。下列哪些敍述是正確的？\\(1) 物體的動量加倍。\\(2) 物體的動能加倍。\\(3) 物體的動量改變等於它原本的動量。',
    r'An object moving along a straight line speeds up from $v$ to $2v$ without changing direction. Which of the following statements are correct?\\(1) The momentum of the object is doubled.\\(2) The kinetic energy of the object is doubled.\\(3) The change of momentum of the object equals its original momentum.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'$p=mv$，$p\propto v$，(1) 正確。$K=\frac{1}{2}mv^2$，速率加倍時動能變為 4 倍，(2) 錯。$\Delta p=m(2v)-mv=mv$，等於原本的動量，(3) 正確。',
    r'$p=mv$ and $p\propto v$, so (1) is correct. $K=\frac{1}{2}mv^2$; when the speed doubles, the KE becomes 4 times, so (2) is wrong. $\Delta p=m(2v)-mv=mv$, equal to the original momentum, so (3) is correct.'))

# M9 中：v–t 圖求 Δp
m = 3.0
dp = m * (-2 - 6)
Q.append(mc(2,
    r'一件質量 3.0 kg 的物體沿直線運動，下圖顯示它的速度 $v$ 隨時間 $t$ 的變化。由 $t=0$ 至 $t=4$ s，物體的動量改變是多少？',
    r'An object of mass 3.0 kg moves along a straight line. The graph shows how its velocity $v$ varies with time $t$. What is the change of momentum of the object from $t=0$ to $t=4$ s?',
    r'$-24$ N s', [r'$-12$ N s', r'$+24$ N s', r'$-6.0$ N s'], 'B',
    r'由圖，$u=+6$ %s，$v=-2$ %s。$\Delta p=3.0(-2)-3.0(6)=-24$ N s。A：末速沒有加負號（$3.0\times(2-6)$）；C：方向錯；D：除了時間，求得的是合力 $-6.0$ N。' % (MS, MS),
    r'From the graph, $u=+6$ %s and $v=-2$ %s. $\Delta p=3.0(-2)-3.0(6)=-24$ N s. A: minus sign of the final velocity missed ($3.0\times(2-6)$); C: wrong direction; D: divided by time, giving the net force $-6.0$ N.' % (MS, MS),
    fig=graph([[(0, 6), (4, -2), (5, -2)]], 6, 8, 1, 2, 1, 2, r'$t$ / s', r'$v$ / m s$^{-1}$', ymin=-4)))

# M10 中：落下至地面前的動量
m, h = 0.30, 2.0
u = math.sqrt(2 * g * h)
Q.append(mc(2,
    r'一個質量 0.30 kg 的球從 2.0 m 高處由靜止落下。球剛到達地面前的動量的量值是多少？' + GT,
    r'A ball of mass 0.30 kg is dropped from rest from a height of 2.0 m. What is the magnitude of the momentum of the ball just before it reaches the ground? ' + GTE,
    U(m * u, 3, KMS), [U(m * h, 3, KMS), U(m * g * h, 3, KMS), U(m * 2 * g * h, 3, KMS)], 'D',
    r'$v=\sqrt{2gh}=\sqrt{2(9.81)(2.0)}=%s$ %s；$p=0.30\times%s=%s$ kg m s$^{-1}$。A：把高度當作速度；B：計算了勢能 $mgh$；C：漏了開方。' % (sf(u, 3), MS, sf(u, 3), sf(m * u, 3)),
    r'$v=\sqrt{2gh}=\sqrt{2(9.81)(2.0)}=%s$ %s; $p=0.30\times%s=%s$ kg m s$^{-1}$. A: height used as the speed; B: potential energy $mgh$ calculated; C: square root omitted.' % (sf(u, 3), MS, sf(u, 3), sf(m * u, 3))))

# M12 中：三球 Δp 比較
Q.append(mc(2,
    r'三個質量相同的球 P、Q、R 以相同速率垂直撞向一幅牆。P 撞牆後停下；Q 以原來速率的一半反彈；R 以原來的速率反彈。下列哪一項正確比較三球動量改變的量值？',
    r'Three balls P, Q and R of the same mass hit a wall normally at the same speed. P stops after hitting the wall; Q rebounds at half its original speed; R rebounds at its original speed. Which of the following correctly compares the magnitudes of the changes of momentum of the three balls?',
    'R > Q > P', ['P > Q > R', 'P = Q = R', 'P > R > Q'], 'C',
    r'設原速率為 $u$：P：$mu$；Q：$mu+\frac{1}{2}mu=1.5mu$；R：$mu+mu=2mu$。所以 R > Q > P。A：誤以為反彈令動量改變較小；B：誤以為只與撞牆前的動量有關。',
    r'Let the original speed be $u$: P: $mu$; Q: $mu+\frac{1}{2}mu=1.5mu$; R: $mu+mu=2mu$. Hence R > Q > P. A: rebounding wrongly thought to give a smaller change; B: wrongly thought to depend only on the momentum before impact.'))

# M13 中：向西減速，取向東為正
m, u, v = 1200, -8.0, -3.0
dp = m * (v - u)
Q.append(mc(2,
    r'一架質量 1200 kg 的汽車以 8.0 %s 向西行駛，然後減速至 3.0 %s，仍向西行駛。取向東為正，汽車的動量改變是多少？' % (MS, MS),
    r'A car of mass 1200 kg travels west at 8.0 %s and then slows down to 3.0 %s, still moving west. Taking east as positive, what is the change of momentum of the car?' % (MS, MS),
    r'$+6000$ N s', [r'$-6000$ N s', r'$-13200$ N s', r'$+13200$ N s'], 'A',
    r'$u=-8.0$ %s，$v=-3.0$ %s。$\Delta p=1200(-3.0)-1200(-8.0)=+6000$ N s（向東）。汽車向西減速，動量改變（及合力）向東。B：只看到汽車向西就給負號；C、D：把速率相加。' % (MS, MS),
    r'$u=-8.0$ %s, $v=-3.0$ %s. $\Delta p=1200(-3.0)-1200(-8.0)=+6000$ N s (east). The car slows down while moving west, so the change of momentum (and the net force) is eastwards. B: negative sign given just because the car moves west; C, D: speeds added.' % (MS, MS)))
assert dp == 6000

# M14 中：km/h 換算
m, vk = 2.0e5, 72
v = vk / 3.6
Q.append(mc(2,
    r'一列質量 $2.0\times10^{5}$ kg 的火車以 72 km h$^{-1}$ 行駛。火車動量的量值是多少？',
    r'A train of mass $2.0\times10^{5}$ kg travels at 72 km h$^{-1}$. What is the magnitude of the momentum of the train?',
    r'$%s$ %s' % (sci(m * v, 2), KMS), [r'$%s$ %s' % (sci(m * vk, 3), KMS), r'$%s$ %s' % (sci(m * vk / 3.6 / 3.6, 3), KMS), r'$%s$ %s' % (sci(m * vk * 3.6, 3), KMS)], 'B',
    r'72 km h$^{-1}$ $=\dfrac{72}{3.6}=20$ %s；$p=(2.0\times10^{5})(20)=%s$ kg m s$^{-1}$。A：沒有換算單位；C：除了 3.6 兩次；D：乘了 3.6 而不是除。' % (MS, sci(m * v, 2)),
    r'72 km h$^{-1}$ $=\dfrac{72}{3.6}=20$ %s; $p=(2.0\times10^{5})(20)=%s$ kg m s$^{-1}$. A: unit not converted; C: divided by 3.6 twice; D: multiplied by 3.6 instead of dividing.' % (MS, sci(m * v, 2))))

# M15 中：由 p 和 K 求質量
p, K = 6.0, 9.0
mm = p ** 2 / (2 * K)
Q.append(mc(2,
    r'一件物體的動量量值為 6.0 %s，動能為 9.0 J。物體的質量是多少？' % KMS,
    r'An object has momentum of magnitude 6.0 %s and kinetic energy 9.0 J. What is the mass of the object?' % KMS,
    U(mm, 2, 'kg'), [U(K / p, 2, 'kg'), U(p ** 2 / K, 2, 'kg'), U(2 * K / p ** 2, 2, 'kg')], 'D',
    r'$K=\dfrac{p^2}{2m}$，$m=\dfrac{p^2}{2K}=\dfrac{36}{18}=%s$ kg（速率 $v=\dfrac{2K}{p}=3.0$ %s）。A：$\dfrac{K}{p}$；B：漏了 2；C：公式倒轉。' % (sf(mm, 2), MS),
    r'$K=\dfrac{p^2}{2m}$, so $m=\dfrac{p^2}{2K}=\dfrac{36}{18}=%s$ kg (speed $v=\dfrac{2K}{p}=3.0$ %s). A: $\dfrac{K}{p}$; B: factor 2 omitted; C: formula inverted.' % (sf(mm, 2), MS)))

# M11 難：反彈保留 60% 動能
m, u, f = 0.10, 5.0, 0.60
v = u * math.sqrt(f)
dp = m * (u + v)
Q.append(mc(3,
    r'一個質量 0.10 kg 的球以 5.0 %s 豎直向下撞擊地面，反彈時保留了撞擊前動能的 60%%。球在撞擊期間的動量改變是多少？' % MS,
    r'A ball of mass 0.10 kg hits the ground vertically downwards at 5.0 %s. When it rebounds it keeps 60%% of the kinetic energy it had before the impact. What is the change of momentum of the ball during the impact?' % MS,
    ('%s N s，向上' % sf(dp, 3), '%s N s, upwards' % sf(dp, 3)),
    [('%s N s，向上' % sf(m * (u + u * f), 3), '%s N s, upwards' % sf(m * (u + u * f), 3)),
     ('%s N s，向上' % sf(m * (u - v), 3), '%s N s, upwards' % sf(m * (u - v), 3)),
     ('%s N s，向下' % sf(dp, 3), '%s N s, downwards' % sf(dp, 3))], 'C',
    r'$\dfrac{v^2}{u^2}=0.60$，反彈速率 $v=5.0\sqrt{0.60}=%s$ %s。取向上為正：$\Delta p=0.10(%s)-0.10(-5.0)=%s$ N s，向上。A：誤把速率當作原來的 60%%（3.0 %s）；B：速率相減；D：方向錯。' % (sf(v, 3), MS, sf(v, 3), sf(dp, 3), MS),
    r'$\dfrac{v^2}{u^2}=0.60$, so the rebound speed $v=5.0\sqrt{0.60}=%s$ %s. Taking upwards as positive: $\Delta p=0.10(%s)-0.10(-5.0)=%s$ N s, upwards. A: speed wrongly taken as 60%% of the original (3.0 %s); B: speeds subtracted; D: wrong direction.' % (sf(v, 3), MS, sf(v, 3), sf(dp, 3), MS)))

# M16 難：質量 2 倍、動能一半 → 動量比
Q.append(mc(3,
    r'物體 X 的質量是物體 Y 的兩倍，而 Y 的動能是 X 的兩倍。X 與 Y 的動量量值之比是多少？',
    r'The mass of object X is twice that of object Y, while the kinetic energy of Y is twice that of X. What is the ratio of the magnitude of the momentum of X to that of Y?',
    '1 : 1', ['2 : 1', '1 : 2', r'$\sqrt{2}$ : 1'], 'A',
    r'$p=\sqrt{2mK}$。設 Y 的質量為 $m$、X 的動能為 $K$：$p_X=\sqrt{2(2m)K}=\sqrt{4mK}$，$p_Y=\sqrt{2m(2K)}=\sqrt{4mK}$，所以比為 1 : 1。B：只考慮質量；C：只考慮動能；D：只考慮質量而且開了方。',
    r'$p=\sqrt{2mK}$. Let the mass of Y be $m$ and the KE of X be $K$: $p_X=\sqrt{2(2m)K}=\sqrt{4mK}$, $p_Y=\sqrt{2m(2K)}=\sqrt{4mK}$, so the ratio is 1 : 1. B: mass only considered; C: KE only considered; D: mass only, square-rooted.'))

# M17 難：3.2 m 落下反彈至 1.8 m
m, h1, h2 = 0.25, 3.2, 1.8
u1, u2 = math.sqrt(2 * g * h1), math.sqrt(2 * g * h2)
dp = m * (u1 + u2)
Q.append(mc(3,
    r'一個質量 0.25 kg 的球從 3.2 m 高處由靜止落下，撞地後反彈至最高 1.8 m。球與地面碰撞期間的動量改變是多少？' + GT,
    r'A ball of mass 0.25 kg is dropped from rest from a height of 3.2 m. After hitting the ground it rebounds to a maximum height of 1.8 m. What is the change of momentum of the ball during its collision with the ground? ' + GTE,
    ('%s N s，向上' % sf(dp, 3), '%s N s, upwards' % sf(dp, 3)),
    [('%s N s，向上' % sf(m * (u1 - u2), 3), '%s N s, upwards' % sf(m * (u1 - u2), 3)),
     ('%s N s，向下' % sf(dp, 3), '%s N s, downwards' % sf(dp, 3)),
     ('%s N s，向上' % sf(m * u1, 3), '%s N s, upwards' % sf(m * u1, 3))], 'B',
    r'着地速率 $=\sqrt{2(9.81)(3.2)}=%s$ %s（向下），反彈速率 $=\sqrt{2(9.81)(1.8)}=%s$ %s（向上）。取向上為正：$\Delta p=0.25(%s)-0.25(-%s)=%s$ N s，向上。A：速率相減；C：方向錯；D：漏了反彈。' % (sf(u1, 3), MS, sf(u2, 3), MS, sf(u2, 3), sf(u1, 3), sf(dp, 3)),
    r'Landing speed $=\sqrt{2(9.81)(3.2)}=%s$ %s (downwards), rebound speed $=\sqrt{2(9.81)(1.8)}=%s$ %s (upwards). Taking upwards as positive: $\Delta p=0.25(%s)-0.25(-%s)=%s$ N s, upwards. A: speeds subtracted; C: wrong direction; D: rebound ignored.' % (sf(u1, 3), MS, sf(u2, 3), MS, sf(u2, 3), sf(u1, 3), sf(dp, 3))))

# =====================================================================
# force — SQ（20）
# =====================================================================
T = 'force'

# FS1 易：球撞牆（圖）
m, u, v, t = 0.060, 15, 10, 0.012
dp = m * (u + v)
F = dp / t
Q.append(sq(1,
    r'一個質量 0.060 kg 的球以 15 %s 水平垂直撞向一幅牆，然後以 10 %s 沿原路反彈，如下圖所示。球與牆接觸的時間為 0.012 s。取離開牆的方向為正。' % (MS, MS),
    r'A ball of mass 0.060 kg hits a wall horizontally and normally at 15 %s and rebounds along its original path at 10 %s, as shown below. The ball is in contact with the wall for 0.012 s. Take the direction away from the wall as positive.' % (MS, MS),
    [P(2, 3, r'求球的動量改變。', r'Find the change of momentum of the ball.',
       r'$\Delta p=mv-mu=0.060(10)-0.060(-15)$ \quad 1M\\$=+%s$ N s（離開牆） \quad 1A' % sf(dp, 2),
       r'$\Delta p=mv-mu=0.060(10)-0.060(-15)$ \quad 1M\\$=+%s$ N s (away from the wall) \quad 1A' % sf(dp, 2), '1M+1A'),
     P(2, 3, r'求牆對球的平均力。', r'Find the average force exerted by the wall on the ball.',
       r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{%s}{0.012}$ \quad 1M\\$=%s$ N（離開牆） \quad 1A' % (sf(dp, 2), sf(F, 3)),
       r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{%s}{0.012}$ \quad 1M\\$=%s$ N (away from the wall) \quad 1A' % (sf(dp, 2), sf(F, 3)), '1M+1A'),
     P(1, 2, r'寫出球對牆的平均力的量值和方向。', r'State the magnitude and direction of the average force exerted by the ball on the wall.',
       r'%s N，指向牆（牛頓第三定律） \quad 1A' % sf(F, 3),
       r"%s N, towards the wall (Newton’s third law) \quad 1A" % sf(F, 3), '1A')],
    **figs(ballwall, '15 m s$^{-1}$', '10 m s$^{-1}$')))

# FS2 易：電單車氣囊背心
m, u, t1, t0 = 75, 12, 0.12, 0.020
F1, F0 = m * u / t1, m * u / t0
Q.append(sq(1,
    r'有些電單車司機穿上「氣囊背心」。發生意外時，背心會在司機撞向路面前充氣。某次意外中，一名質量 75 kg 的司機以 12 %s 被拋出並撞向路面而停下。穿上氣囊背心時，司機在 0.12 s 內停下；沒有背心時則在 0.020 s 內停下。（只考慮司機撞向路面的過程）' % MS,
    r'Some motorcyclists wear an "airbag vest", which inflates before the rider hits the road in an accident. In an accident, a rider of mass 75 kg is thrown off at 12 %s and stops after hitting the road. With the airbag vest the rider stops in 0.12 s; without it the rider stops in 0.020 s. (Consider only the impact with the road.)' % MS,
    [P(2, 4, r'用動量的概念解釋氣囊背心為何可以減少司機受傷。', r'Using the idea of momentum, explain why the airbag vest can reduce the injury to the rider.',
       r'司機的動量改變相同（由 12 %s 至停下）。 \quad 1\\背心延長了停下的時間，由 $F=\dfrac{\Delta p}{\Delta t}$，司機所受的平均撞擊力較小。 \quad 1' % MS,
       r'The change of momentum of the rider is the same (from 12 %s to rest). \quad 1\\The vest lengthens the stopping time; by $F=\dfrac{\Delta p}{\Delta t}$ the average impact force on the rider is smaller. \quad 1' % MS, '1+1'),
     P(2, 3, r'求穿上氣囊背心時司機所受的平均撞擊力。', r'Find the average impact force on the rider with the airbag vest.',
       r'$F=\dfrac{75\times12}{0.12}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F1, 2),
       r'$F=\dfrac{75\times12}{0.12}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F1, 2), '1M+1A'),
     P(1, 2, r'沒有背心時的平均撞擊力是穿上背心時的多少倍？', r'How many times is the average impact force without the vest compared with that with the vest?',
       r'$\dfrac{0.12}{0.020}=%s$ 倍 \quad 1A' % sf(F0 / F1, 1),
       r'$\dfrac{0.12}{0.020}=%s$ times \quad 1A' % sf(F0 / F1, 1), '1A')]))

# FS3 易：着地表面（表）
m, u = 50, 4.0
ts = (0.010, 0.050, 0.25)
Fs = [m * u / t for t in ts]
Q.append(sq(1,
    r'一名質量 50 kg 的學生從矮牆跳下，以 4.0 %s 着地並停下。下表列出他落在三種不同表面時由着地至停下所需的時間。' % MS,
    r'A student of mass 50 kg jumps down from a low wall, lands at 4.0 %s and comes to rest. The table shows the time taken from touching down to stopping when he lands on three different surfaces.' % MS,
    [P(1, 2, r'求學生着地時的動量改變的量值。', r'Find the magnitude of the change of momentum of the student on landing.',
       r'$\Delta p=50\times4.0=%s$ N s \quad 1A' % sf(m * u, 3), r'$\Delta p=50\times4.0=%s$ N s \quad 1A' % sf(m * u, 3), '1A'),
     P(3, 4, r'求學生落在每種表面時所受的平均合力。', r'Find the average net force on the student for each surface.',
       r'$F=\dfrac{\Delta p}{\Delta t}$ \quad 1M\\石屎地：$%s$ N；草地：$%s$ N \quad 1A\\軟墊：%s N \quad 1A' % (sci(Fs[0], 2), sci(Fs[1], 2), sf(Fs[2], 2)),
       r'$F=\dfrac{\Delta p}{\Delta t}$ \quad 1M\\Concrete: $%s$ N; grass: $%s$ N \quad 1A\\Soft mat: %s N \quad 1A' % (sci(Fs[0], 2), sci(Fs[1], 2), sf(Fs[2], 2)), '1M+2A'),
     P(2, 3, r'落在哪一種表面最安全？解釋你的答案。', r'Which surface is the safest to land on? Explain your answer.',
       r'軟墊。 \quad 1\\軟墊令停下時間最長，動量改變相同，所以平均力最小，受傷機會最低。 \quad 1',
       r'The soft mat. \quad 1\\It gives the longest stopping time; with the same change of momentum, the average force is the smallest, so injury is least likely. \quad 1', '1+1')],
    **tfigs([('表面', ['石屎地', '草地', '軟墊']), ('停下所需時間 / s', ['0.010', '0.050', '0.25'])],
            [('Surface', ['concrete', 'grass', 'soft mat']), ('Stopping time / s', ['0.010', '0.050', '0.25'])], hw=3.4)))

# FS5 易：氣軌滑車撞橡皮筋緩衝器 v–t 圖
m, u, v, t1, t2 = 1.5, 0.80, -0.40, 0.10, 0.40
dt = t2 - t1
dp = m * (v - u)
F = dp / dt
Q.append(sq(1,
    r'一架質量 1.5 kg 的滑車在水平氣軌上撞向氣軌末端的橡皮筋緩衝器後反彈。下圖顯示滑車的速度 $v$ 隨時間 $t$ 的變化（取滑車原本的運動方向為正）。',
    r'A glider of mass 1.5 kg on a horizontal air track hits a rubber-band buffer at the end of the track and rebounds. The graph shows how the velocity $v$ of the glider varies with time $t$ (the original direction of motion is taken as positive).',
    [P(1, 2, r'由圖寫出滑車與緩衝器接觸的時間。', r'From the graph, state the time of contact between the glider and the buffer.',
       r'%s s（由 $t=%s$ s 至 $%s$ s） \quad 1A' % (sf(dt, 2), sf(t1, 2), sf(t2, 2)), r'%s s (from $t=%s$ s to $%s$ s) \quad 1A' % (sf(dt, 2), sf(t1, 2), sf(t2, 2)), '1A'),
     P(2, 3, r'求滑車的動量改變。', r'Find the change of momentum of the glider.',
       r'$\Delta p=1.5(-0.40)-1.5(0.80)$ \quad 1M\\$=-%s$ N s \quad 1A' % sf(-dp, 2),
       r'$\Delta p=1.5(-0.40)-1.5(0.80)$ \quad 1M\\$=-%s$ N s \quad 1A' % sf(-dp, 2), '1M+1A'),
     P(2, 3, r'求緩衝器對滑車的平均力，並寫出它的方向。', r'Find the average force exerted by the buffer on the glider and state its direction.',
       r'$F=\dfrac{-%s}{%s}=-%s$ N \quad 1M\\即 %s N，方向與滑車原本的運動方向相反 \quad 1A' % (sf(-dp, 2), sf(dt, 2), sf(-F, 2), sf(-F, 2)),
       r'$F=\dfrac{-%s}{%s}=-%s$ N \quad 1M\\i.e. %s N, opposite to the original direction of motion \quad 1A' % (sf(-dp, 2), sf(dt, 2), sf(-F, 2), sf(-F, 2)), '1M+1A')],
    fig=graph([[(0, u), (t1, u), (t2, v), (0.6, v)]], 0.6, 1.0, 0.1, 0.2, 0.1, 0.2, r'$t$ / s', r'$v$ / m s$^{-1}$', ymin=-0.6)))

# FS6 易：棒球捕手手套
m, u = 0.145, 35
p = m * u
F1, F2 = p / 0.0050, p / 0.020
Q.append(sq(1,
    r'棒球捕手接住一個質量 0.145 kg、以 35 %s 飛來的棒球，球被接住後停下。' % MS,
    r'A baseball catcher catches a ball of mass 0.145 kg travelling at 35 %s, and the ball comes to rest.' % MS,
    [P(1, 2, r'求棒球被接住前的動量。', r'Find the momentum of the ball before it is caught.',
       r'$p=0.145\times35=%s$ %s \quad 1A' % (sf(p, 3), KMS), r'$p=0.145\times35=%s$ %s \quad 1A' % (sf(p, 3), KMS), '1A'),
     P(2, 3, r'用一隻很薄的手套接球時，球在 0.0050 s 內停下；用一隻有厚襯墊的捕手手套時，球在 0.020 s 內停下。分別求兩種情況下球對手的平均力。',
       r'With a very thin glove, the ball stops in 0.0050 s; with a thickly padded catcher’s mitt, it stops in 0.020 s. Find the average force on the hand by the ball in each case.',
       r'薄手套：$F=\dfrac{%s}{0.0050}=%s$ N \quad 1A\\厚襯墊手套：$F=\dfrac{%s}{0.020}=%s$ N \quad 1A' % (sf(p, 3), SM(F1, 3), sf(p, 3), sf(F2, 3)),
       r'Thin glove: $F=\dfrac{%s}{0.0050}=%s$ N \quad 1A\\Padded mitt: $F=\dfrac{%s}{0.020}=%s$ N \quad 1A' % (sf(p, 3), SM(F1, 3), sf(p, 3), sf(F2, 3)), '1A+1A'),
     P(2, 3, r'捕手接球時通常把手套順着球的方向向後拉。解釋這樣做的好處。', r'When catching, the catcher usually pulls the mitt backwards along the direction of the ball. Explain the advantage of doing so.',
       r'把手向後拉延長了球停下的時間。 \quad 1\\球的動量改變不變，所以手所受的平均力較小（手較不痛）。 \quad 1',
       r'Pulling the hand back lengthens the time for the ball to stop. \quad 1\\The change of momentum of the ball is unchanged, so the average force on the hand is smaller (less painful). \quad 1', '1+1')]))

# FS20 易：安全帶
m, u, t1, t0 = 55, 16, 0.20, 0.012
F1, F0 = m * u / t1, m * u / t0
Q.append(sq(1,
    r'一名質量 55 kg 的乘客坐在一架以 16 %s 行駛的汽車內。汽車撞車後突然停下。' % MS,
    r'A passenger of mass 55 kg sits in a car travelling at 16 %s. The car crashes and stops suddenly.' % MS,
    [P(2, 3, r'乘客繫上安全帶，在 0.20 s 內停下。求安全帶對乘客的平均力。', r'The passenger wears a seat belt and stops in 0.20 s. Find the average force on the passenger by the seat belt.',
       r'$F=\dfrac{55\times16}{0.20}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F1, 2), r'$F=\dfrac{55\times16}{0.20}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F1, 2), '1M+1A'),
     P(1, 2, r'若乘客沒有繫上安全帶，他會撞向儀錶板並在 0.012 s 內停下。求儀錶板對他的平均力。', r'If the passenger does not wear a seat belt, he hits the dashboard and stops in 0.012 s. Find the average force on him by the dashboard.',
       r'$F=\dfrac{55\times16}{0.012}=$ $%s$ N \quad 1A' % sci(F0, 3), r'$F=\dfrac{55\times16}{0.012}=$ $%s$ N \quad 1A' % sci(F0, 3), '1A'),
     P(2, 3, r'安全帶的織帶在撞車時會稍為伸長。解釋為何撞車後要更換安全帶。', r'The webbing of a seat belt stretches slightly in a crash. Explain why the seat belt should be replaced after a crash.',
       r'織帶已被拉長（永久變形），在下次撞車時不能再伸長。 \quad 1\\不能延長乘客停下的時間，乘客所受的平均力會較大。 \quad 1',
       r'The webbing has been stretched (permanently deformed) and cannot stretch again in another crash. \quad 1\\It can no longer lengthen the stopping time, so the average force on the passenger would be larger. \quad 1', '1+1')]))

# FS4 中：遊樂場橡膠地墊
m, h = 25, 1.5
u = math.sqrt(2 * g * h)
Fr, Fc = m * u / 0.12, m * u / 0.0080
Q.append(sq(2,
    r'一名質量 25 kg 的小孩從遊樂場攀爬架上 1.5 m 高處由靜止跌下。' + GT,
    r'A child of mass 25 kg falls from rest from a height of 1.5 m on a climbing frame in a playground. ' + GTE,
    [P(2, 3, r'求小孩着地前一刻的速率。', r'Find the speed of the child just before reaching the ground.',
       r'$v=\sqrt{2gh}=\sqrt{2(9.81)(1.5)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(u, 3), MS),
       r'$v=\sqrt{2gh}=\sqrt{2(9.81)(1.5)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(u, 3), MS), '1M+1A'),
     P(2, 3, r'小孩落在橡膠地墊上時在 0.12 s 內停下；落在石屎地上時在 0.0080 s 內停下。分別求兩種情況下小孩所受的平均合力。',
       r'On a rubber mat the child stops in 0.12 s; on a concrete floor the child stops in 0.0080 s. Find the average net force on the child in each case.',
       r'橡膠地墊：$F=\dfrac{25\times%s}{0.12}=%s$ N \quad 1A\\石屎地：$F=\dfrac{25\times%s}{0.0080}=$ $%s$ N \quad 1A' % (sf(u, 3), sf(Fr, 3), sf(u, 3), sci(Fc, 3)),
       r'Rubber mat: $F=\dfrac{25\times%s}{0.12}=%s$ N \quad 1A\\Concrete: $F=\dfrac{25\times%s}{0.0080}=$ $%s$ N \quad 1A' % (sf(u, 3), sf(Fr, 3), sf(u, 3), sci(Fc, 3)), '1A+1A'),
     P(2, 3, r'解釋為何遊樂場的攀爬架下面要鋪上橡膠地墊。', r'Explain why rubber mats are laid under climbing frames in playgrounds.',
       r'橡膠地墊受壓變形，延長小孩停下的時間。 \quad 1\\動量改變相同，由 $F=\dfrac{\Delta p}{\Delta t}$，小孩所受的撞擊力較小，減少受傷。 \quad 1',
       r'The rubber mat deforms when compressed and lengthens the time for the child to stop. \quad 1\\With the same change of momentum, by $F=\dfrac{\Delta p}{\Delta t}$ the impact force on the child is smaller, reducing injury. \quad 1', '1+1')]))

# FS7 中：p–t 圖
Q.append(sq(2,
    r'一件質量 2.0 kg 的物體沿一條直線運動。下圖顯示它的動量 $p$ 隨時間 $t$ 的變化。',
    r'An object of mass 2.0 kg moves along a straight line. The graph shows how its momentum $p$ varies with time $t$.',
    [P(1, 2, r'求在 $t=0$ 至 $3$ s 期間作用於物體的合力。', r'Find the net force on the object from $t=0$ to $3$ s.',
       r'$F=$ 斜率 $=\dfrac{12-0}{3}=4.0$ N \quad 1A', r'$F=$ slope $=\dfrac{12-0}{3}=4.0$ N \quad 1A', '1A'),
     P(2, 3, r'求在 $t=6$ s 至 $8$ s 期間作用於物體的合力，並說明它的方向。', r'Find the net force on the object from $t=6$ s to $8$ s and state its direction.',
       r'$F=\dfrac{4-12}{8-6}=-4.0$ N \quad 1M\\量值 4.0 N，方向與物體的運動方向相反 \quad 1A',
       r'$F=\dfrac{4-12}{8-6}=-4.0$ N \quad 1M\\Magnitude 4.0 N, opposite to the direction of motion \quad 1A', '1M+1A'),
     P(2, 3, r'求物體在 $t=7$ s 時的速度。', r'Find the velocity of the object at $t=7$ s.',
       r'由圖，$t=7$ s 時 $p=8$ kg m s$^{-1}$ \quad 1M\\$v=\dfrac{p}{m}=\dfrac{8}{2.0}=4.0$ %s \quad 1A' % MS,
       r'From the graph, $p=8$ kg m s$^{-1}$ at $t=7$ s \quad 1M\\$v=\dfrac{p}{m}=\dfrac{8}{2.0}=4.0$ %s \quad 1A' % MS, '1M+1A'),
     P(1, 2, r'描述物體在 $t=3$ s 至 $6$ s 期間的運動。', r'Describe the motion of the object from $t=3$ s to $6$ s.',
       r'以 6.0 %s 的勻速運動（合力為零）。 \quad 1A' % MS, r'It moves with a uniform velocity of 6.0 %s (zero net force). \quad 1A' % MS, '1A')],
    fig=graph([[(0, 0), (3, 12), (6, 12), (8, 4), (9, 4)]], 9, 14, 1, 2, 1, 2, r'$t$ / s', r'$p$ / kg m s$^{-1}$')))

# FS8 中：水管射牆（圖）
rate, v, vb = 2.4, 15, 5.0
F = rate * v
F2 = rate * (v + vb)
Q.append(sq(2,
    r'一條水管把水平水柱垂直射向一幅牆，如下圖所示。水以 15 %s 撞牆，每秒有 2.4 kg 的水撞到牆上。撞牆後，水沿牆面流下，水平方向不反彈。' % MS,
    r'A hose directs a horizontal jet of water normally at a wall, as shown below. The water hits the wall at 15 %s and 2.4 kg of water hits the wall every second. After hitting the wall the water runs down the wall and does not rebound horizontally.' % MS,
    [P(2, 3, r'求水柱對牆的平均水平力。', r'Find the average horizontal force exerted by the water jet on the wall.',
       r'每秒水平動量改變 $=2.4\times15$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2),
       r'Change of horizontal momentum per second $=2.4\times15$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2), '1M+1A'),
     P(2, 3, r'若改用另一幅牆，水撞牆後以 5.0 %s 沿水平方向濺回，其他條件不變。求水柱對牆的新平均力，並解釋為何這個力較大。' % MS,
       r'If another wall is used and the water splashes back horizontally at 5.0 %s after hitting it, with other conditions unchanged, find the new average force on the wall and explain why this force is larger.' % MS,
       r'$F=2.4\times(15+5.0)=%s$ N \quad 1A\\每 kg 水的動量改變較大（速度反向），所以每秒動量改變較大。 \quad 1' % sf(F2, 2),
       r'$F=2.4\times(15+5.0)=%s$ N \quad 1A\\The change of momentum of each kg of water is larger (its velocity reverses), so the change of momentum per second is larger. \quad 1' % sf(F2, 2), '1A+1'),
     P(2, 3, r'消防員手持水管射水時會感到水管向後推。解釋原因。', r'A firefighter holding a hose feels the hose pushing backwards while spraying water. Explain why.',
       r'水管（噴嘴）向前推水，令水獲得向前的動量。 \quad 1\\由牛頓第三定律，水對水管施加一個大小相同、向後的力。 \quad 1',
       r"The hose (nozzle) pushes the water forwards, giving it forward momentum. \quad 1\\By Newton’s third law, the water exerts an equal and backward force on the hose. \quad 1", '1+1')],
    **figs(hose, '15 m s$^{-1}$')))

# FS9 中：雞蛋落下實驗（表）
m, h = 0.060, 0.80
u = math.sqrt(2 * g * h)
Fsp = m * u / 0.030
Q.append(sq(2,
    r'一名學生研究不同物料保護雞蛋的效果。他把一隻質量 0.060 kg 的雞蛋從 0.80 m 高處由靜止放下，落在不同物料上，並用高速攝影機量度雞蛋由觸及物料至停下的時間，結果如下表所示。雞蛋每次着地後都停下而沒有反彈。' + GT,
    r'A student investigates how well different materials protect an egg. He drops an egg of mass 0.060 kg from rest from a height of 0.80 m onto different materials and uses a high-speed camera to measure the time from the egg touching the material to stopping. The results are shown in the table. Each time the egg stops without bouncing. ' + GTE,
    [P(2, 3, r'證明雞蛋着地前一刻的速率約為 3.96 %s。' % MS, r'Show that the speed of the egg just before landing is about 3.96 %s.' % MS,
       r'$v=\sqrt{2gh}=\sqrt{2(9.81)(0.80)}$ \quad 1M\\$=%s\approx3.96$ %s \quad 1A' % (sf(u, 4), MS),
       r'$v=\sqrt{2gh}=\sqrt{2(9.81)(0.80)}$ \quad 1M\\$=%s\approx3.96$ %s \quad 1A' % (sf(u, 4), MS), '1M+1A'),
     P(2, 3, r'求雞蛋落在海綿上時所受的平均合力。', r'Find the average net force on the egg when it lands on the sponge.',
       r'$F=\dfrac{0.060\times3.96}{0.030}$ \quad 1M\\$=%s$ N \quad 1A' % sf(Fsp, 3),
       r'$F=\dfrac{0.060\times3.96}{0.030}$ \quad 1M\\$=%s$ N \quad 1A' % sf(Fsp, 3), '1M+1A'),
     P(2, 3, r'哪一種物料最能保護雞蛋？解釋你的答案。', r'Which material protects the egg best? Explain your answer.',
       r'氣泡膠紙。 \quad 1\\它令停下時間最長，動量改變相同，雞蛋所受的平均力最小。 \quad 1',
       r'Bubble wrap. \quad 1\\It gives the longest stopping time; with the same change of momentum, the average force on the egg is the smallest. \quad 1', '1+1'),
     P(2, 3, r'為使比較公平，寫出兩個在實驗中須保持不變的量。', r'For a fair comparison, state two quantities that should be kept constant in the experiment.',
       r'任何兩項：雞蛋的質量（用同類雞蛋）、放下的高度、物料的厚度、雞蛋着地的方向／部位 \quad 2',
       r'Any two: mass of the egg (same type of egg), dropping height, thickness of the material, orientation of the egg on landing \quad 2', '1+1')],
    **tfigs([('物料', ['棉花', '海綿', '氣泡膠紙']), ('停下所需時間 / s', ['0.012', '0.030', '0.045'])],
            [('Material', ['cotton wool', 'sponge', 'bubble wrap']), ('Stopping time / s', ['0.012', '0.030', '0.045'])], hw=3.4, cw=2.4)))

# FS10 中：撞擊測試 v–t（撞毀區）
m, u, tx, ty = 1600, 12, 0.12, 0.040
dp = m * u
Fx, Fy = dp / tx, dp / ty
sx = 0.5 * u * tx
Q.append(sq(2,
    r'在撞擊測試中，兩架質量都是 1600 kg 的汽車 X 和 Y 以 12 %s 撞向一幅固定的牆並停下。X 有撞毀區，Y 沒有。下圖顯示兩車在撞擊期間的速度 $v$ 隨時間 $t$ 的變化。' % MS,
    r'In crash tests, two cars X and Y, each of mass 1600 kg, hit a fixed wall at 12 %s and stop. X has a crumple zone while Y does not. The graph shows how the velocity $v$ of each car varies with time $t$ during the impact.' % MS,
    [P(1, 2, r'求每架汽車的動量改變的量值。', r'Find the magnitude of the change of momentum of each car.',
       r'$\Delta p=1600\times12=$ $%s$ N s（兩車相同） \quad 1A' % sci(dp, 3), r'$\Delta p=1600\times12=$ $%s$ N s (the same for both cars) \quad 1A' % sci(dp, 3), '1A'),
     P(2, 3, r'求牆對每架汽車的平均力。', r'Find the average force on each car by the wall.',
       r'X：$F=\dfrac{%s}{0.12}=$ $%s$ N \quad 1A\\Y：$F=\dfrac{%s}{0.040}=$ $%s$ N \quad 1A' % (sci(dp, 3), sci(Fx, 2), sci(dp, 3), sci(Fy, 2)),
       r'X: $F=\dfrac{%s}{0.12}=$ $%s$ N \quad 1A\\Y: $F=\dfrac{%s}{0.040}=$ $%s$ N \quad 1A' % (sci(dp, 3), sci(Fx, 2), sci(dp, 3), sci(Fy, 2)), '1A+1A'),
     P(2, 3, r'由圖求汽車 X 在撞擊期間移動的距離（即撞毀區被壓縮的長度）。', r'From the graph, find the distance moved by car X during the impact (i.e. the length by which the crumple zone is compressed).',
       r'距離 = 線下面積 $=\frac{1}{2}(12)(0.12)$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 2),
       r'Distance = area under the graph $=\frac{1}{2}(12)(0.12)$ \quad 1M\\$=%s$ m \quad 1A' % sf(sx, 2), '1M+1A'),
     P(2, 3, r'解釋撞毀區如何保護車內乘客。', r'Explain how the crumple zone protects the passengers in the car.',
       r'撞毀區被壓扁，延長了汽車（及乘客）停下的時間。 \quad 1\\動量改變相同，所以作用於汽車及乘客的平均力較小。 \quad 1',
       r'The crumple zone is crushed, lengthening the time for the car (and passengers) to stop. \quad 1\\The change of momentum is the same, so the average force on the car and the passengers is smaller. \quad 1', '1+1')],
    fig=graph([[(0, 12), (0.12, 0), (0.16, 0)], [(0, 12), (0.04, 0)]], 0.16, 14, 0.02, 2, 0.04, 2, r'$t$ / s', r'$v$ / m s$^{-1}$',
              extra=r'\node[above right,inner sep=2pt] at (1.6,1.45) {X}; \node[right,inner sep=3pt] at (0.95,0.75) {Y};')))

# FS11 中：鐵鎚與橡膠鎚
m, u = 0.60, 8.0
F1, F2 = m * u / 0.0040, m * u / 0.020
Q.append(sq(2,
    r'一名工人用鎚子工作。鎚頭的質量為 0.60 kg，打擊時的速率為 8.0 %s，打擊後鎚頭停下而不反彈。' % MS,
    r'A worker uses a hammer. The hammer head has a mass of 0.60 kg and strikes at 8.0 %s. After striking, the head stops without rebounding.' % MS,
    [P(2, 3, r'用鋼製鎚頭打釘時，鎚頭在 0.0040 s 內停下。求鎚頭對釘的平均力。', r'When a steel hammer head strikes a nail, it stops in 0.0040 s. Find the average force on the nail by the hammer head.',
       r'$F=\dfrac{0.60\times8.0}{0.0040}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F1, 2),
       r'$F=\dfrac{0.60\times8.0}{0.0040}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F1, 2), '1M+1A'),
     P(1, 2, r'鋪地磚時，工人改用質量及打擊速率相同的橡膠鎚，鎚頭在 0.020 s 內停下。求橡膠鎚對地磚的平均力。', r'When laying floor tiles, the worker uses a rubber mallet of the same mass and striking speed instead. The head stops in 0.020 s. Find the average force on the tile by the rubber mallet.',
       r'$F=\dfrac{0.60\times8.0}{0.020}=%s$ N \quad 1A' % sf(F2, 2), r'$F=\dfrac{0.60\times8.0}{0.020}=%s$ N \quad 1A' % sf(F2, 2), '1A'),
     P(2, 3, r'解釋為何鋪地磚要用橡膠鎚，而打釘要用鋼製鎚頭。', r'Explain why a rubber mallet is used for laying tiles but a steel hammer is used for driving nails.',
       r'橡膠受壓變形，撞擊時間較長，力較小，不會打碎地磚。 \quad 1\\鋼製鎚頭撞擊時間很短，產生很大的力，才能把釘打入木中。 \quad 1',
       r'Rubber deforms, so the impact time is longer and the force is smaller; the tile will not crack. \quad 1\\The steel head has a very short impact time and produces a large force, which is needed to drive the nail into the wood. \quad 1', '1+1')]))

# FS13 中：單車頭盔
m, u, Fm = 4.5, 6.0, 3000
t = m * u / Fm
Q.append(sq(2,
    r'單車頭盔有一層硬外殼，內有一層發泡膠。在一次意外中，騎單車人士的頭部連頭盔（總質量 4.5 kg）以 6.0 %s 撞向地面並停下。' % MS,
    r'A bicycle helmet has a hard outer shell and a layer of expanded foam inside. In an accident, the head of a cyclist together with the helmet (total mass 4.5 kg) hits the ground at 6.0 %s and stops.' % MS,
    [P(2, 4, r'解釋發泡膠如何減少頭部所受的力。', r'Explain how the foam reduces the force on the head.',
       r'發泡膠被壓扁，延長了頭部停下的時間。 \quad 1\\頭部的動量改變不變，由 $F=\dfrac{\Delta p}{\Delta t}$，頭部所受的平均力較小。 \quad 1',
       r'The foam is crushed, lengthening the time for the head to stop. \quad 1\\The change of momentum of the head is unchanged; by $F=\dfrac{\Delta p}{\Delta t}$, the average force on the head is smaller. \quad 1', '1+1'),
     P(2, 3, r'若頭部所受的平均力不可超過 3000 N，頭盔最少要令頭部在多長時間內停下？', r'If the average force on the head must not exceed 3000 N, what is the minimum time over which the helmet must stop the head?',
       r'$\Delta t=\dfrac{\Delta p}{F}=\dfrac{4.5\times6.0}{3000}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2),
       r'$\Delta t=\dfrac{\Delta p}{F}=\dfrac{4.5\times6.0}{3000}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2), '1M+1A'),
     P(1, 2, r'為何頭盔在受過一次嚴重撞擊後便要更換？', r'Why should a helmet be replaced after one serious impact?',
       r'發泡膠已被壓扁，不能再被壓縮以延長撞擊時間，保護作用大減。 \quad 1',
       r'The foam has been crushed and cannot be compressed again to lengthen the impact time, so it gives much less protection. \quad 1', '1')]))

# FS14 中：小車撞不同緩衝物（表）
m = 0.80
data = [(0.50, 0.40, 0.10), (0.50, 0.10, 0.25), (0.50, 0.0, 0.30)]
dps = [m * (a + b) for a, b, _ in data]
Fs = [d / c for d, (_, _, c) in zip(dps, data)]
Q.append(sq(2,
    r'一名學生讓一架質量 0.80 kg 的小車撞向固定在路軌末端的三種不同緩衝物，並量度小車撞擊前後的速率及接觸時間，結果如下表所示。小車每次撞擊後都沿原路反彈或停下。',
    r'A student lets a trolley of mass 0.80 kg hit three different buffers fixed at the end of a track. The speeds of the trolley before and after the impact and the contact time are measured, as shown in the table. Each time the trolley rebounds along its original path or stops.',
    [P(2, 3, r'求小車撞向每種緩衝物時的動量改變的量值。', r'Find the magnitude of the change of momentum of the trolley for each buffer.',
       r'彈簧：$0.80(0.50+0.40)=%s$ N s；海綿：%s N s \quad 1A\\黏土：%s N s \quad 1A' % (sf(dps[0], 2), sf(dps[1], 2), sf(dps[2], 2)),
       r'Spring: $0.80(0.50+0.40)=%s$ N s; foam: %s N s \quad 1A\\Plasticine: %s N s \quad 1A' % (sf(dps[0], 2), sf(dps[1], 2), sf(dps[2], 2)), '1A+1A'),
     P(2, 3, r'求每種緩衝物對小車的平均力。', r'Find the average force on the trolley by each buffer.',
       r'彈簧：%s N；海綿：%s N \quad 1A\\黏土：%s N \quad 1A' % (sf(Fs[0], 2), sf(Fs[1], 3), sf(Fs[2], 3)),
       r'Spring: %s N; foam: %s N \quad 1A\\Plasticine: %s N \quad 1A' % (sf(Fs[0], 2), sf(Fs[1], 3), sf(Fs[2], 3)), '1A+1A'),
     P(2, 3, r'有學生說：「彈簧緩衝物的力最大，只是因為接觸時間最短。」評論這說法。', r'A student says, "The force from the spring buffer is the largest only because its contact time is the shortest." Comment on this statement.',
       r'說法不完全正確。 \quad 1\\小車撞彈簧後反彈，動量改變也最大；力取決於動量改變及接觸時間兩者。 \quad 1',
       r'The statement is not entirely correct. \quad 1\\The trolley rebounds from the spring, so its change of momentum is also the largest; the force depends on both the change of momentum and the contact time. \quad 1', '1+1')],
    **tfigs([('緩衝物', ['彈簧', '海綿', '黏土']), ('撞擊前速率 / m s$^{-1}$', ['0.50', '0.50', '0.50']),
             ('反彈速率 / m s$^{-1}$', ['0.40', '0.10', '0（停下）']), ('接觸時間 / s', ['0.10', '0.25', '0.30'])],
            [('Buffer', ['spring', 'foam', 'plasticine']), ('Speed before / m s$^{-1}$', ['0.50', '0.50', '0.50']),
             ('Rebound speed / m s$^{-1}$', ['0.40', '0.10', '0 (stops)']), ('Contact time / s', ['0.10', '0.25', '0.30'])], hw=4.2, cw=2.0)))

# FS15 中：短跑起跑
m, v, t = 65, 6.5, 0.45
F = m * v / t
Q.append(sq(2,
    r'一名質量 65 kg 的短跑運動員用腳蹬起跑架起跑，在 0.45 s 內由靜止加速至 6.5 %s。' % MS,
    r'A sprinter of mass 65 kg pushes against the starting blocks and accelerates from rest to 6.5 %s in 0.45 s.' % MS,
    [P(2, 3, r'求這段時間內作用於運動員的平均水平合力。', r'Find the average horizontal net force on the sprinter during this time.',
       r'$F=\dfrac{65\times6.5-0}{0.45}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 3),
       r'$F=\dfrac{65\times6.5-0}{0.45}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 3), '1M+1A'),
     P(2, 3, r'運動員的腳向後蹬起跑架，他卻向前加速。用牛頓第三定律解釋。', r"The sprinter pushes backwards on the starting blocks, yet he accelerates forwards. Explain using Newton’s third law.",
       r'腳對起跑架施加向後的力，起跑架對腳施加大小相等、方向向前的反作用力。 \quad 1\\這個向前的力令運動員的動量向前增加。 \quad 1',
       r'The foot exerts a backward force on the blocks; the blocks exert an equal and opposite (forward) reaction force on the foot. \quad 1\\This forward force increases the forward momentum of the sprinter. \quad 1', '1+1'),
     P(1, 2, r'之後運動員以勻速跑步。這時作用於他的合力是多少？', r'Later the sprinter runs at a uniform velocity. What is the net force on him then?',
       r'零（動量不變） \quad 1A', r'Zero (momentum unchanged) \quad 1A', '1A')]))

# FS16 中：乒乓球（表）
m, u, v, t = 2.7e-3, -8.0, 12, 2.0e-3
dp = m * (v - u)
F = dp / t
Q.append(sq(2,
    r'乒乓球員用球拍把一個迎面飛來的乒乓球擊回。下表列出量度所得的數據（取球被擊回的方向為正）。',
    r'A table-tennis player hits back a ball flying towards the bat. The table shows the measured data (the direction in which the ball is hit back is taken as positive).',
    [P(2, 3, r'求乒乓球的動量改變。', r'Find the change of momentum of the ball.',
       r'$\Delta p=(2.7\times10^{-3})[12-(-8.0)]$ \quad 1M\\$=%s$ N s \quad 1A' % sf(dp, 2),
       r'$\Delta p=(2.7\times10^{-3})[12-(-8.0)]$ \quad 1M\\$=%s$ N s \quad 1A' % sf(dp, 2), '1M+1A'),
     P(2, 3, r'求球拍對乒乓球的平均力。', r'Find the average force on the ball by the bat.',
       r'$F=\dfrac{%s}{2.0\times10^{-3}}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(dp, 2), sf(F, 2)),
       r'$F=\dfrac{%s}{2.0\times10^{-3}}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(dp, 2), sf(F, 2)), '1M+1A'),
     P(2, 3, r'若改用表面膠皮較軟的球拍，而擊球前後的速度不變，預測接觸時間及平均力會怎樣改變。解釋你的答案。', r'If a bat with a softer rubber surface is used and the velocities before and after are unchanged, predict how the contact time and the average force would change. Explain your answer.',
       r'接觸時間較長，平均力較小。 \quad 1\\動量改變不變，$F=\dfrac{\Delta p}{\Delta t}$，$\Delta t$ 增大則 $F$ 減小。 \quad 1',
       r'The contact time is longer and the average force is smaller. \quad 1\\The change of momentum is unchanged; with $F=\dfrac{\Delta p}{\Delta t}$, a larger $\Delta t$ gives a smaller $F$. \quad 1', '1+1')],
    **tfigs([('乒乓球的質量', ['2.7 g']), ('擊球前的速度', [r'$-8.0$ m s$^{-1}$']), ('擊球後的速度', [r'$+12$ m s$^{-1}$']), ('接觸時間', ['2.0 ms'])],
            [('Mass of ball', ['2.7 g']), ('Velocity before', [r'$-8.0$ m s$^{-1}$']), ('Velocity after', [r'$+12$ m s$^{-1}$']), ('Contact time', ['2.0 ms'])], hw=3.6, cw=2.4)))

# FS12 難：球落下反彈（圖）
m, h1, h2, t = 0.15, 2.0, 1.25, 0.030
u1, u2 = math.sqrt(2 * g * h1), math.sqrt(2 * g * h2)
dp = m * (u1 + u2)
Fn = dp / t
Ff = Fn + m * g
Q.append(sq(3,
    r'一個質量 0.15 kg 的球從 2.0 m 高處由靜止落下，撞地後反彈至最高 1.25 m，如下圖所示。球與地面接觸 0.030 s。' + GT,
    r'A ball of mass 0.15 kg is dropped from rest from a height of 2.0 m. After hitting the floor it rebounds to a maximum height of 1.25 m, as shown below. The ball is in contact with the floor for 0.030 s. ' + GTE,
    [P(2, 3, r'求球剛撞地前及剛反彈後的速率。', r'Find the speeds of the ball just before hitting the floor and just after rebounding.',
       r'撞地前：$\sqrt{2(9.81)(2.0)}=%s$ %s \quad 1A\\反彈後：$\sqrt{2(9.81)(1.25)}=%s$ %s \quad 1A' % (sf(u1, 3), MS, sf(u2, 3), MS),
       r'Before: $\sqrt{2(9.81)(2.0)}=%s$ %s \quad 1A\\After: $\sqrt{2(9.81)(1.25)}=%s$ %s \quad 1A' % (sf(u1, 3), MS, sf(u2, 3), MS), '1A+1A'),
     P(2, 3, r'取向上為正，求球在撞擊期間的動量改變。', r'Taking upwards as positive, find the change of momentum of the ball during the impact.',
       r'$\Delta p=0.15(%s)-0.15(-%s)$ \quad 1M\\$=+%s$ N s \quad 1A' % (sf(u2, 3), sf(u1, 3), sf(dp, 3)),
       r'$\Delta p=0.15(%s)-0.15(-%s)$ \quad 1M\\$=+%s$ N s \quad 1A' % (sf(u2, 3), sf(u1, 3), sf(dp, 3)), '1M+1A'),
     P(2, 3, r'求地面對球的平均力。', r'Find the average force exerted by the floor on the ball.',
       r'平均合力 $=\dfrac{%s}{0.030}=%s$ N；$R-mg=%s$ \quad 1M\\$R=%s+0.15(9.81)=%s$ N（向上） \quad 1A' % (sf(dp, 3), sf(Fn, 3), sf(Fn, 3), sf(Fn, 3), sf(Ff, 3)),
       r'Average net force $=\dfrac{%s}{0.030}=%s$ N; $R-mg=%s$ \quad 1M\\$R=%s+0.15(9.81)=%s$ N (upwards) \quad 1A' % (sf(dp, 3), sf(Fn, 3), sf(Fn, 3), sf(Fn, 3), sf(Ff, 3)), '1M+1A'),
     P(1, 2, r'在撞擊期間，地面對球的最大力會比 (c) 的答案大還是小？簡單解釋。', r'During the impact, is the maximum force on the ball by the floor larger or smaller than the answer to (c)? Explain briefly.',
       r'較大；力在撞擊期間由零增至最大再減至零，平均值小於最大值。 \quad 1',
       r'Larger; the force rises from zero to a maximum and falls back to zero during the impact, so the average is less than the maximum. \quad 1', '1')],
    **figs(vbounce, '2.0 m', '1.25 m')))

# FS17 難：輸送帶（圖）
rate, v = 80, 0.50
F = rate * v
Pw = F * v
Kr = 0.5 * rate * v ** 2
Q.append(sq(3,
    r'在一個發電廠內，煤從漏斗以每秒 80 kg 的速率豎直落在一條水平輸送帶上，輸送帶以恆定速率 0.50 %s 移動，如下圖所示。煤落下後很快便與輸送帶一起移動。' % MS,
    r'In a power station, coal falls vertically from a hopper at a rate of 80 kg per second onto a horizontal conveyor belt moving at a constant speed of 0.50 %s, as shown below. The coal soon moves along with the belt.' % MS,
    [P(2, 3, r'求為保持輸送帶的速率不變，摩打須額外施加於輸送帶的水平力。', r'Find the extra horizontal force that the motor must exert on the belt to keep its speed constant.',
       r'每秒煤獲得的水平動量 $=80\times0.50$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2),
       r'Horizontal momentum gained by the coal per second $=80\times0.50$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2), '1M+1A'),
     P(1, 2, r'求摩打因此需要額外輸出的功率。', r'Find the extra power output of the motor needed for this.',
       r'$P=Fv=%s\times0.50=%s$ W \quad 1A' % (sf(F, 2), sf(Pw, 2)), r'$P=Fv=%s\times0.50=%s$ W \quad 1A' % (sf(F, 2), sf(Pw, 2)), '1A'),
     P(1, 2, r'求煤每秒獲得的動能。', r'Find the kinetic energy gained by the coal per second.',
       r'$\frac{1}{2}(80)(0.50)^2=%s$ J s$^{-1}$（%s W） \quad 1A' % (sf(Kr, 2), sf(Kr, 2)), r'$\frac{1}{2}(80)(0.50)^2=%s$ J s$^{-1}$ (%s W) \quad 1A' % (sf(Kr, 2), sf(Kr, 2)), '1A'),
     P(2, 3, r'比較 (b) 和 (c) 的答案，解釋兩者為何不同。', r'Compare the answers to (b) and (c) and explain why they are different.',
       r'摩打的額外功率是煤每秒所得動能的兩倍。 \quad 1\\煤落在輸送帶上時與帶面有相對滑動，部分能量因摩擦轉為內能（熱）及聲音。 \quad 1',
       r'The extra power of the motor is twice the KE gained by the coal per second. \quad 1\\The coal slides relative to the belt as it speeds up, so part of the energy is converted into internal energy (heat) and sound by friction. \quad 1', '1+1')],
    **figs(conveyor, '80 kg s$^{-1}$', '0.50 m s$^{-1}$', mat=('煤', 'coal'))))

# FS18 難：冰雹打在屋頂
m, u, v, n, A = 2.0e-3, 12, 4.0, 500, 20
dp1 = m * (u + v)
N = n * A
F = N * dp1
F2 = N * m * u
Q.append(sq(3,
    r'一場冰雹中，每秒每平方米有 500 粒冰雹打在一個面積 20 m$^2$ 的平頂屋頂上。每粒冰雹質量 2.0 g，以 12 %s 豎直向下撞擊屋頂，然後以 4.0 %s 豎直向上反彈。冰雹的重量可略去不計。' % (MS, MS),
    r'During a hailstorm, 500 hailstones hit each square metre of a flat roof of area 20 m$^2$ every second. Each hailstone has a mass of 2.0 g, hits the roof vertically downwards at 12 %s and rebounds vertically upwards at 4.0 %s. Neglect the weight of the hailstones.' % (MS, MS),
    [P(2, 3, r'求每粒冰雹的動量改變的量值。', r'Find the magnitude of the change of momentum of each hailstone.',
       r'$\Delta p=(2.0\times10^{-3})(12+4.0)$ \quad 1M\\$=%s$ N s \quad 1A' % sf(dp1, 2),
       r'$\Delta p=(2.0\times10^{-3})(12+4.0)$ \quad 1M\\$=%s$ N s \quad 1A' % sf(dp1, 2), '1M+1A'),
     P(2, 3, r'求冰雹對整個屋頂的平均力。', r'Find the average force exerted by the hailstones on the whole roof.',
       r'每秒撞擊屋頂的冰雹數目 $=500\times20=%d$ \quad 1M\\$F=%d\times%s=%s$ N \quad 1A' % (N, N, sf(dp1, 2), sf(F, 2)),
       r'Number of hailstones hitting the roof per second $=500\times20=%d$ \quad 1M\\$F=%d\times%s=%s$ N \quad 1A' % (N, N, sf(dp1, 2), sf(F, 2)), '1M+1A'),
     P(2, 3, r'若冰雹撞擊屋頂後不反彈而停在屋頂上（其他條件不變），預測平均力會增大還是減小，並計算新的平均力。', r'If the hailstones stop on the roof without rebounding (other conditions unchanged), predict whether the average force increases or decreases, and calculate the new average force.',
       r'減小，因為每粒冰雹的動量改變較小。 \quad 1\\$F=%d\times(2.0\times10^{-3})(12)=%s$ N \quad 1A' % (N, sf(F2, 2)),
       r'It decreases, because the change of momentum of each hailstone is smaller. \quad 1\\$F=%d\times(2.0\times10^{-3})(12)=%s$ N \quad 1A' % (N, sf(F2, 2)), '1+1A')]))

# FS19 難：攀石繩
m, h, t = 70, 6.0, 1.2
u = math.sqrt(2 * g * h)
Fn = m * u / t
Tn = Fn + m * g
Q.append(sq(3,
    r'一名質量 70 kg 的攀石者失足，自由下墜 6.0 m 後安全繩才開始拉緊。繩拉緊後經 1.2 s 使他停下。' + GT,
    r'A climber of mass 70 kg slips and falls freely through 6.0 m before the safety rope becomes taut. The rope then brings him to rest in 1.2 s. ' + GTE,
    [P(2, 3, r'求繩剛拉緊時攀石者的速率。', r'Find the speed of the climber when the rope just becomes taut.',
       r'$v=\sqrt{2(9.81)(6.0)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(u, 3), MS),
       r'$v=\sqrt{2(9.81)(6.0)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(u, 3), MS), '1M+1A'),
     P(2, 3, r'求繩使攀石者停下期間作用於他的平均合力。', r'Find the average net force on the climber while the rope brings him to rest.',
       r'$F=\dfrac{70\times%s}{1.2}$ \quad 1M\\$=%s$ N（向上） \quad 1A' % (sf(u, 3), sf(Fn, 3)),
       r'$F=\dfrac{70\times%s}{1.2}$ \quad 1M\\$=%s$ N (upwards) \quad 1A' % (sf(u, 3), sf(Fn, 3)), '1M+1A'),
     P(2, 3, r'求繩對攀石者的平均拉力。', r'Find the average tension in the rope acting on the climber.',
       r'$T-mg=%s$ \quad 1M\\$T=%s+70(9.81)=%s$ N \quad 1A' % (sf(Fn, 3), sf(Fn, 3), SM(Tn, 3)),
       r'$T-mg=%s$ \quad 1M\\$T=%s+70(9.81)=%s$ N \quad 1A' % (sf(Fn, 3), sf(Fn, 3), SM(Tn, 3)), '1M+1A'),
     P(2, 3, r'攀石用的安全繩有彈性，受拉時會伸長。解釋這設計的好處。', r'Climbing ropes are elastic and stretch when pulled. Explain the advantage of this design.',
       r'繩伸長，延長了攀石者停下的時間。 \quad 1\\動量改變相同，所以繩對攀石者的平均拉力較小，減少受傷（及繩斷的機會）。 \quad 1',
       r'The rope stretches, lengthening the time for the climber to stop. \quad 1\\The change of momentum is the same, so the average pull on the climber is smaller, reducing injury (and the chance of the rope breaking). \quad 1', '1+1')]))

# =====================================================================
# mom — SQ（10）
# =====================================================================
T = 'mom'

# MS1 易：兩車（圖）
ma, va, mb, vb = 0.50, 2.0, 1.5, -0.80
pa, pb = ma * va, mb * vb
Ka, Kb = 0.5 * ma * va ** 2, 0.5 * mb * vb ** 2
Q.append(sq(1,
    r'在一條光滑水平路軌上，質量 0.50 kg 的小車 A 以 2.0 %s 向右運動，質量 1.5 kg 的小車 B 以 0.80 %s 向左運動，如下圖所示。取向右為正。' % (MS, MS),
    r'On a smooth horizontal track, trolley A of mass 0.50 kg moves to the right at 2.0 %s and trolley B of mass 1.5 kg moves to the left at 0.80 %s, as shown below. Take the direction to the right as positive.' % (MS, MS),
    [P(2, 3, r'求 A 和 B 各自的動量。', r'Find the momentum of each of A and B.',
       r'$p_A=0.50\times2.0=+%s$ %s \quad 1A\\$p_B=1.5\times(-0.80)=-%s$ %s \quad 1A' % (sf(pa, 2), KMS, sf(-pb, 2), KMS),
       r'$p_A=0.50\times2.0=+%s$ %s \quad 1A\\$p_B=1.5\times(-0.80)=-%s$ %s \quad 1A' % (sf(pa, 2), KMS, sf(-pb, 2), KMS), '1A+1A'),
     P(1, 2, r'求兩車的總動量，並寫出它的方向。', r'Find the total momentum of the two trolleys and state its direction.',
       r'$%s+(-%s)=-%s$ %s，即 %s %s 向左 \quad 1A' % (sf(pa, 2), sf(-pb, 2), sf(-(pa + pb), 2), KMS, sf(-(pa + pb), 2), KMS),
       r'$%s+(-%s)=-%s$ %s, i.e. %s %s to the left \quad 1A' % (sf(pa, 2), sf(-pb, 2), sf(-(pa + pb), 2), KMS, sf(-(pa + pb), 2), KMS), '1A'),
     P(2, 3, r'哪一架小車的動能較大？試加以計算。', r'Which trolley has the greater kinetic energy? Show your calculation.',
       r'$K_A=\frac{1}{2}(0.50)(2.0)^2=%s$ J，$K_B=\frac{1}{2}(1.5)(0.80)^2=%s$ J \quad 1M\\A 的動能較大（雖然它的動量量值較小） \quad 1A' % (sf(Ka, 2), sf(Kb, 2)),
       r'$K_A=\frac{1}{2}(0.50)(2.0)^2=%s$ J, $K_B=\frac{1}{2}(1.5)(0.80)^2=%s$ J \quad 1M\\A has the greater KE (although the magnitude of its momentum is smaller) \quad 1A' % (sf(Ka, 2), sf(Kb, 2)), '1M+1A')],
    **figs(trolleys, 'A', 'B', '2.0 m s$^{-1}$', '0.80 m s$^{-1}$')))

# MS2 易：足球被踢回
m, u, v = 0.43, 6.0, 15
Q.append(sq(1,
    r'一個質量 0.43 kg 的足球以 6.0 %s 滾向一名球員，球員把它沿原路踢回，足球離腳時的速率為 15 %s。取足球被踢回的方向為正。' % (MS, MS),
    r'A football of mass 0.43 kg rolls towards a player at 6.0 %s. The player kicks it back along its original path, and the ball leaves the foot at 15 %s. Take the direction in which the ball is kicked back as positive.' % (MS, MS),
    [P(1, 2, r'求足球被踢前的動量。', r'Find the momentum of the ball before it is kicked.',
       r'$p=0.43\times(-6.0)=-%s$ %s \quad 1A' % (sf(m * u, 3), KMS), r'$p=0.43\times(-6.0)=-%s$ %s \quad 1A' % (sf(m * u, 3), KMS), '1A'),
     P(2, 3, r'求足球的動量改變。', r'Find the change of momentum of the ball.',
       r'$\Delta p=0.43(15)-0.43(-6.0)$ \quad 1M\\$=+%s$ N s \quad 1A' % sf(m * (u + v), 3),
       r'$\Delta p=0.43(15)-0.43(-6.0)$ \quad 1M\\$=+%s$ N s \quad 1A' % sf(m * (u + v), 3), '1M+1A'),
     P(2, 3, r'解釋為何把足球踢回所需的動量改變，比只把足球停下所需的大。', r'Explain why the change of momentum needed to kick the ball back is larger than that needed just to stop it.',
       r'停下足球只需移去它原有的動量（%s N s）。 \quad 1\\踢回時還要給它相反方向的動量（%s N s），所以動量改變是兩者之和。 \quad 1' % (sf(m * u, 3), sf(m * v, 3)),
       r'Stopping the ball only removes its original momentum (%s N s). \quad 1\\Kicking it back must also give it momentum in the opposite direction (%s N s), so the change of momentum is the sum of the two. \quad 1' % (sf(m * u, 3), sf(m * v, 3)), '1+1')]))

# MS3 易：表格比較動量與動能
objs = [(7.0, 3.0), (0.0050, 400), (0.058, 50), (80, 6.0)]
ps = [a * b for a, b in objs]
Ks = [0.5 * a * b * b for a, b in objs]
Q.append(sq(1,
    r'下表列出四件運動中物體的質量和速率。',
    r'The table shows the masses and speeds of four moving objects.',
    [P(2, 3, r'求每件物體的動量量值。', r'Find the magnitude of the momentum of each object.',
       r'保齡球 %s；子彈 %s \quad 1A\\網球 %s；單車連人 %s（單位：kg m s$^{-1}$） \quad 1A' % (sf(ps[0], 2), sf(ps[1], 2), sf(ps[2], 2), sf(ps[3], 2)),
       r'Bowling ball %s; bullet %s \quad 1A\\Tennis ball %s; cyclist %s (unit: kg m s$^{-1}$) \quad 1A' % (sf(ps[0], 2), sf(ps[1], 2), sf(ps[2], 2), sf(ps[3], 2)), '1A+1A'),
     P(2, 3, r'求保齡球和子彈各自的動能。', r'Find the kinetic energy of the bowling ball and of the bullet.',
       r'保齡球：$\frac{1}{2}(7.0)(3.0)^2=%s$ J \quad 1A\\子彈：$\frac{1}{2}(0.0050)(400)^2=%s$ J \quad 1A' % (sf(Ks[0], 3), sf(Ks[1], 2)),
       r'Bowling ball: $\frac{1}{2}(7.0)(3.0)^2=%s$ J \quad 1A\\Bullet: $\frac{1}{2}(0.0050)(400)^2=%s$ J \quad 1A' % (sf(Ks[0], 3), sf(Ks[1], 2)), '1A+1A'),
     P(1, 2, r'有人說：「動量較大的物體，動能也必定較大。」根據以上結果評論這說法。', r'Someone says, "An object with a larger momentum must also have a larger kinetic energy." Comment on this statement using the results above.',
       r'說法錯誤：保齡球的動量比子彈大，但子彈的動能遠大於保齡球。 \quad 1',
       r'The statement is wrong: the bowling ball has a larger momentum than the bullet, but the bullet has a much larger KE. \quad 1', '1')],
    **tfigs([('物體', ['保齡球', '子彈', '網球', '單車連人']), ('質量 / kg', ['7.0', '0.0050', '0.058', '80']), ('速率 / m s$^{-1}$', ['3.0', '400', '50', '6.0'])],
            [('Object', ['bowling ball', 'bullet', 'tennis ball', 'cyclist']), ('Mass / kg', ['7.0', '0.0050', '0.058', '80']), ('Speed / m s$^{-1}$', ['3.0', '400', '50', '6.0'])], hw=2.8, cw=2.2)))

# MS4 中：汽車 v–t（向量）
m = 1200
p6, p19 = m * 12, m * -6
Q.append(sq(2,
    r'一架質量 1200 kg 的汽車沿一條筆直的道路行駛。下圖顯示汽車的速度 $v$ 隨時間 $t$ 的變化。',
    r'A car of mass 1200 kg moves along a straight road. The graph shows how the velocity $v$ of the car varies with time $t$.',
    [P(1, 2, r'求汽車在 $t=6$ s 時的動量。', r'Find the momentum of the car at $t=6$ s.',
       r'$p=1200\times12=%s$ %s \quad 1A' % (sf(p6, 3), KMS), r'$p=1200\times12=%s$ %s \quad 1A' % (sf(p6, 3), KMS), '1A'),
     P(1, 2, r'求汽車在 $t=19$ s 時的動量。', r'Find the momentum of the car at $t=19$ s.',
       r'$p=1200\times(-6)=-%s$ %s \quad 1A' % (sf(-p19, 2), KMS), r'$p=1200\times(-6)=-%s$ %s \quad 1A' % (sf(-p19, 2), KMS), '1A'),
     P(2, 3, r'求由 $t=6$ s 至 $t=19$ s 汽車的動量改變。', r'Find the change of momentum of the car from $t=6$ s to $t=19$ s.',
       r'$\Delta p=-%s-%s$ \quad 1M\\$=-%s$ N s \quad 1A' % (sf(-p19, 2), sf(p6, 3), sf(-(p19 - p6), 3)),
       r'$\Delta p=-%s-%s$ \quad 1M\\$=-%s$ N s \quad 1A' % (sf(-p19, 2), sf(p6, 3), sf(-(p19 - p6), 3)), '1M+1A'),
     P(2, 3, r'寫出汽車動量為負值的時段，並說明負值的意思。', r'State the time interval in which the momentum of the car is negative, and explain what the negative value means.',
       r'$t=16$ s 至 $20$ s \quad 1A\\汽車向相反方向（倒後）行駛，動量方向與原本的相反。 \quad 1',
       r'From $t=16$ s to $20$ s \quad 1A\\The car moves in the opposite direction (reverses), so its momentum is in the opposite direction to the original. \quad 1', '1A+1')],
    fig=graph([[(0, 0), (4, 12), (10, 12), (16, 0), (18, -6), (20, -6)]], 20, 15, 2, 3, 4, 3, r'$t$ / s', r'$v$ / m s$^{-1}$', ymin=-9)))

# MS5 中：K = p²/2m
m3, K3 = 0.50, 16
p3 = math.sqrt(2 * m3 * K3)
Q.append(sq(2,
    r'物體的動量 $p$ 和動能 $K$ 之間有簡單的關係。',
    r'There is a simple relation between the momentum $p$ and the kinetic energy $K$ of an object.',
    [P(2, 3, r'由 $p=mv$ 及 $K=\frac{1}{2}mv^2$，證明 $K=\dfrac{p^2}{2m}$。', r'From $p=mv$ and $K=\frac{1}{2}mv^2$, show that $K=\dfrac{p^2}{2m}$.',
       r'$v=\dfrac{p}{m}$ \quad 1M\\$K=\frac{1}{2}m\left(\dfrac{p}{m}\right)^2=\dfrac{p^2}{2m}$ \quad 1',
       r'$v=\dfrac{p}{m}$ \quad 1M\\$K=\frac{1}{2}m\left(\dfrac{p}{m}\right)^2=\dfrac{p^2}{2m}$ \quad 1', '1M+1'),
     P(2, 3, r'物體 X 和 Y 的動能相同，X 與 Y 的質量之比為 1 : 9。求 X 與 Y 的動量量值之比。', r'Objects X and Y have the same kinetic energy. The ratio of the mass of X to that of Y is 1 : 9. Find the ratio of the magnitude of the momentum of X to that of Y.',
       r'$p=\sqrt{2mK}$，$K$ 相同，$p\propto\sqrt{m}$ \quad 1M\\$p_X:p_Y=1:3$ \quad 1A',
       r'$p=\sqrt{2mK}$; with the same $K$, $p\propto\sqrt{m}$ \quad 1M\\$p_X:p_Y=1:3$ \quad 1A', '1M+1A'),
     P(1, 2, r'一個質量 0.50 kg 的球的動能為 16 J。求它的動量量值。', r'A ball of mass 0.50 kg has a kinetic energy of 16 J. Find the magnitude of its momentum.',
       r'$p=\sqrt{2(0.50)(16)}=%s$ %s \quad 1A' % (sf(p3, 2), KMS), r'$p=\sqrt{2(0.50)(16)}=%s$ %s \quad 1A' % (sf(p3, 2), KMS), '1A')]))

# MS6 中：x–t 圖
m = 0.60
ta, sa, tb, sb = 1.5, 1.2, 3.0, 0.6
v1, v2 = sa / ta, (sb - sa) / (tb - ta)
dp = m * (v2 - v1)
K1, K2 = 0.5 * m * v1 ** 2, 0.5 * m * v2 ** 2
Q.append(sq(2,
    r'一輛質量 0.60 kg 的玩具車沿直線駛向牆邊的一塊膠墊，撞擊後沿原路反彈（撞擊時間極短）。下圖顯示玩具車的位移 $s$ 隨時間 $t$ 的變化。',
    r'A toy car of mass 0.60 kg moves in a straight line towards a rubber pad at the foot of a wall, hits it and rebounds along its original path (the impact time is very short). The graph shows how the displacement $s$ of the toy car varies with time $t$.',
    [P(2, 3, r'由圖求玩具車撞擊前及撞擊後的速度。', r'From the graph, find the velocities of the toy car before and after the impact.',
       r'撞擊前：斜率 $=\dfrac{1.2}{1.5}=+%s$ %s \quad 1A\\撞擊後：斜率 $=\dfrac{0.6-1.2}{3.0-1.5}=-%s$ %s \quad 1A' % (sf(v1, 2), MS, sf(-v2, 2), MS),
       r'Before: slope $=\dfrac{1.2}{1.5}=+%s$ %s \quad 1A\\After: slope $=\dfrac{0.6-1.2}{3.0-1.5}=-%s$ %s \quad 1A' % (sf(v1, 2), MS, sf(-v2, 2), MS), '1A+1A'),
     P(2, 3, r'求玩具車在撞擊期間的動量改變。', r'Find the change of momentum of the toy car during the impact.',
       r'$\Delta p=0.60(-%s)-0.60(%s)$ \quad 1M\\$=-%s$ N s \quad 1A' % (sf(-v2, 2), sf(v1, 2), sf(-dp, 2)),
       r'$\Delta p=0.60(-%s)-0.60(%s)$ \quad 1M\\$=-%s$ N s \quad 1A' % (sf(-v2, 2), sf(v1, 2), sf(-dp, 2)), '1M+1A'),
     P(2, 3, r'玩具車在撞擊中有沒有損失動能？試加以計算。', r'Does the toy car lose kinetic energy in the impact? Show your calculation.',
       r'撞擊前 $K=\frac{1}{2}(0.60)(%s)^2=%s$ J，撞擊後 $K=\frac{1}{2}(0.60)(%s)^2=%s$ J \quad 1M\\有，損失了 %s J \quad 1A' % (sf(v1, 2), sf(K1, 3), sf(-v2, 2), sf(K2, 3), sf(K1 - K2, 3)),
       r'Before: $K=\frac{1}{2}(0.60)(%s)^2=%s$ J; after: $K=\frac{1}{2}(0.60)(%s)^2=%s$ J \quad 1M\\Yes, %s J is lost \quad 1A' % (sf(v1, 2), sf(K1, 3), sf(-v2, 2), sf(K2, 3), sf(K1 - K2, 3)), '1M+1A')],
    fig=graph([[(0, 0), (ta, sa), (tb, sb), (4.0, sb + v2 * 1.0)]], 4.0, 1.4, 0.5, 0.2, 0.5, 0.2, r'$t$ / s', r'$s$ / m', fmt=lambda x: '%.1f' % x)))

# MS7 中：渡輪掉頭
m, u, v, t = 2.0e5, 4.0, -1.5, 50
p0 = m * u
dp = m * (v - u)
F = dp / t
Q.append(sq(2,
    r'一艘質量 $2.0\times10^{5}$ kg 的渡輪以 4.0 %s 向東航行。船長改變引擎推力，50 s 後渡輪以 1.5 %s 向西航行。取向東為正。' % (MS, MS),
    r'A ferry of mass $2.0\times10^{5}$ kg sails east at 4.0 %s. The captain changes the engine thrust, and 50 s later the ferry sails west at 1.5 %s. Take east as positive.' % (MS, MS),
    [P(1, 2, r'求渡輪原本的動量。', r'Find the original momentum of the ferry.',
       r'$p=(2.0\times10^{5})(4.0)=$ $%s$ %s \quad 1A' % (sci(p0, 2), KMS), r'$p=(2.0\times10^{5})(4.0)=$ $%s$ %s \quad 1A' % (sci(p0, 2), KMS), '1A'),
     P(2, 3, r'求渡輪在這 50 s 內的動量改變。', r'Find the change of momentum of the ferry in these 50 s.',
       r'$\Delta p=(2.0\times10^{5})(-1.5)-(2.0\times10^{5})(4.0)$ \quad 1M\\$=$ $-%s$ N s \quad 1A' % sci(-dp, 2),
       r'$\Delta p=(2.0\times10^{5})(-1.5)-(2.0\times10^{5})(4.0)$ \quad 1M\\$=$ $-%s$ N s \quad 1A' % sci(-dp, 2), '1M+1A'),
     P(1, 2, r'求作用於渡輪的平均合力。', r'Find the average net force on the ferry.',
       r'$F=\dfrac{\Delta p}{\Delta t}=$ $-%s$ N，即 $%s$ N 向西 \quad 1A' % (sci(-F, 2), sci(-F, 2)),
       r'$F=\dfrac{\Delta p}{\Delta t}=$ $-%s$ N, i.e. $%s$ N to the west \quad 1A' % (sci(-F, 2), sci(-F, 2)), '1A'),
     P(2, 3, r'有乘客說：「渡輪最後的速率比原本的小，所以動量改變的量值必定比原本的動量小。」評論這說法。', r'A passenger says, "The final speed of the ferry is smaller than the original speed, so the magnitude of the change of momentum must be smaller than the original momentum." Comment on this statement.',
       r'說法錯誤。 \quad 1\\動量是向量，渡輪改變了方向，動量改變 $=$ 原本動量的量值 $+$ 最後動量的量值，比原本的動量大。 \quad 1',
       r'The statement is wrong. \quad 1\\Momentum is a vector. The ferry reverses direction, so the magnitude of the change of momentum = original magnitude + final magnitude, which is larger than the original momentum. \quad 1', '1+1')]))

# MS8 中：光閘量度（表）
m, L, t1, t2 = 0.75, 0.050, 0.040, 0.0625
v1, v2 = L / t1, L / t2
dp = m * (-v2 - v1)
Q.append(sq(2,
    r'小車上裝有一塊長 5.0 cm 的卡紙。小車（連卡紙質量 0.75 kg）經過一個光閘後撞向一個彈簧緩衝器並反彈，再次經過同一個光閘。下表列出卡紙兩次遮擋光閘的時間。取小車原本的運動方向為正。',
    r'A card of length 5.0 cm is mounted on a trolley. The trolley (mass 0.75 kg including the card) passes through a light gate, hits a spring buffer, rebounds and passes through the same light gate again. The table shows the times for which the card blocks the light gate. Take the original direction of motion of the trolley as positive.',
    [P(2, 3, r'描述如何利用光閘的讀數求得小車的速率，並寫出一個假設。', r'Describe how the speed of the trolley is found from the light-gate readings, and state one assumption.',
       r'速率 = 卡紙長度 ÷ 卡紙遮擋光閘的時間。 \quad 1\\假設小車在卡紙經過光閘的短時間內速率不變（或卡紙垂直於光束）。 \quad 1',
       r'Speed = length of card ÷ time for which the card blocks the light gate. \quad 1\\Assume the speed is constant during the short time the card passes through the gate (or the card is perpendicular to the beam). \quad 1', '1+1'),
     P(2, 3, r'求小車撞擊前及撞擊後的速率。', r'Find the speeds of the trolley before and after the impact.',
       r'撞擊前：$\dfrac{0.050}{0.040}=%s$ %s \quad 1A\\撞擊後：$\dfrac{0.050}{0.0625}=%s$ %s \quad 1A' % (sf(v1, 3), MS, sf(v2, 2), MS),
       r'Before: $\dfrac{0.050}{0.040}=%s$ %s \quad 1A\\After: $\dfrac{0.050}{0.0625}=%s$ %s \quad 1A' % (sf(v1, 3), MS, sf(v2, 2), MS), '1A+1A'),
     P(2, 3, r'求小車的動量改變。', r'Find the change of momentum of the trolley.',
       r'$\Delta p=0.75(-%s)-0.75(%s)$ \quad 1M\\$=-%s$ N s \quad 1A' % (sf(v2, 2), sf(v1, 3), sf(-dp, 3)),
       r'$\Delta p=0.75(-%s)-0.75(%s)$ \quad 1M\\$=-%s$ N s \quad 1A' % (sf(v2, 2), sf(v1, 3), sf(-dp, 3)), '1M+1A')],
    **tfigs([('', ['撞擊前', '撞擊後']), ('遮擋時間 / s', ['0.040', '0.0625'])],
            [('', ['before impact', 'after impact']), ('Time blocked / s', ['0.040', '0.0625'])], hw=3.2, cw=2.4)))

# MS9 難：每次反彈損失 36% 動能
m, h = 0.40, 1.8
u = math.sqrt(2 * g * h)
v = u * math.sqrt(0.64)
dp = m * (u + v)
h2 = h * 0.64
Q.append(sq(3,
    r'一個質量 0.40 kg 的球從 1.8 m 高處由靜止落下。每次撞地時，球損失撞擊前動能的 36%。' + GT,
    r'A ball of mass 0.40 kg is dropped from rest from a height of 1.8 m. Each time it hits the ground, it loses 36% of the kinetic energy it had just before the impact. ' + GTE,
    [P(1, 2, r'求球第一次撞地前一刻的速率。', r'Find the speed of the ball just before it hits the ground for the first time.',
       r'$u=\sqrt{2(9.81)(1.8)}=%s$ %s \quad 1A' % (sf(u, 3), MS), r'$u=\sqrt{2(9.81)(1.8)}=%s$ %s \quad 1A' % (sf(u, 3), MS), '1A'),
     P(2, 3, r'求球第一次反彈時的速率。', r'Find the speed of the ball just after the first bounce.',
       r'餘下動能為 64%%，$\dfrac{v^2}{u^2}=0.64$ \quad 1M\\$v=0.80\times%s=%s$ %s \quad 1A' % (sf(u, 3), sf(v, 3), MS),
       r'64%% of the KE remains, $\dfrac{v^2}{u^2}=0.64$ \quad 1M\\$v=0.80\times%s=%s$ %s \quad 1A' % (sf(u, 3), sf(v, 3), MS), '1M+1A'),
     P(2, 3, r'求球在第一次撞地期間的動量改變。', r'Find the change of momentum of the ball during the first impact.',
       r'取向上為正：$\Delta p=0.40(%s)-0.40(-%s)$ \quad 1M\\$=%s$ N s，向上 \quad 1A' % (sf(v, 3), sf(u, 3), sf(dp, 3)),
       r'Taking upwards as positive: $\Delta p=0.40(%s)-0.40(-%s)$ \quad 1M\\$=%s$ N s, upwards \quad 1A' % (sf(v, 3), sf(u, 3), sf(dp, 3)), '1M+1A'),
     P(1, 2, r'求球第一次反彈後所達的最大高度。', r'Find the maximum height reached by the ball after the first bounce.',
       r'$h=0.64\times1.8=%s$ m \quad 1A' % sf(h2, 3), r'$h=0.64\times1.8=%s$ m \quad 1A' % sf(h2, 3), '1A')]))

# MS10 難：由 p 和 K 求 m、v，再反彈
p, K = 1.2, 3.6
v = 2 * K / p
mm = p / v
v2 = v * math.sqrt(0.25)
dp = mm * (v + v2)
Q.append(sq(3,
    r'一個球的動量量值為 1.2 %s，動能為 3.6 J。' % KMS,
    r'A ball has momentum of magnitude 1.2 %s and kinetic energy 3.6 J.' % KMS,
    [P(3, 4, r'求球的速率和質量。', r'Find the speed and the mass of the ball.',
       r'$K=\frac{1}{2}pv$ \quad 1M\\$v=\dfrac{2K}{p}=\dfrac{2(3.6)}{1.2}=%s$ %s \quad 1A\\$m=\dfrac{p}{v}=%s$ kg \quad 1A' % (sf(v, 2), MS, sf(mm, 2)),
       r'$K=\frac{1}{2}pv$ \quad 1M\\$v=\dfrac{2K}{p}=\dfrac{2(3.6)}{1.2}=%s$ %s \quad 1A\\$m=\dfrac{p}{v}=%s$ kg \quad 1A' % (sf(v, 2), MS, sf(mm, 2)), '1M+2A'),
     P(2, 3, r'球垂直撞向一幅牆，反彈時只保留原有動能的 25%。求球的動量改變的量值。', r'The ball hits a wall normally and rebounds with only 25% of its original kinetic energy. Find the magnitude of the change of momentum of the ball.',
       r'反彈速率 $=%s\times\sqrt{0.25}=%s$ %s \quad 1M\\$\Delta p=%s(%s+%s)=%s$ N s \quad 1A' % (sf(v, 2), sf(v2, 2), MS, sf(mm, 2), sf(v, 2), sf(v2, 2), sf(dp, 2)),
       r'Rebound speed $=%s\times\sqrt{0.25}=%s$ %s \quad 1M\\$\Delta p=%s(%s+%s)=%s$ N s \quad 1A' % (sf(v, 2), sf(v2, 2), MS, sf(mm, 2), sf(v, 2), sf(v2, 2), sf(dp, 2)), '1M+1A'),
     P(1, 2, r'雖然球反彈後變慢了，但 (b) 的動量改變仍大於球原有的動量。解釋原因。', r'Although the ball is slower after rebounding, the change of momentum in (b) is still larger than its original momentum. Explain why.',
       r'球的速度反向，動量改變 = 原有動量 + 反彈後動量（量值相加）。 \quad 1',
       r'The velocity reverses, so the change of momentum = original momentum + rebound momentum (magnitudes add). \quad 1', '1')]))

# =====================================================================
# force — S（13）
# =====================================================================
T = 'force'

def S1(diff, marks, zh, en, az, ae):
    Q.append(s(diff, marks, marks + 1, zh, en, az, ae))

m, u, v, t = 45, 2.0, 5.0, 3.0
F = m * (v - u) / t
S1(1, 2, r'一名玩滑板的人（連滑板質量 45 kg）在 3.0 s 內由 2.0 %s 加速至 5.0 %s。求作用於他的平均合力。' % (MS, MS),
   r'A skateboarder (total mass 45 kg with the board) speeds up from 2.0 %s to 5.0 %s in 3.0 s. Find the average net force on him.' % (MS, MS),
   r'$F=\dfrac{45(5.0)-45(2.0)}{3.0}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 2), r'$F=\dfrac{45(5.0)-45(2.0)}{3.0}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 2))

m, v, t = 0.046, 60, 0.50e-3
F = m * v / t
S1(1, 2, r'一個質量 0.046 kg 的靜止高爾夫球被球桿擊中，離開球桿時的速率為 60 %s。球與球桿接觸 0.50 ms。求球桿對球的平均力。' % MS,
   r'A golf ball of mass 0.046 kg at rest is struck by a club and leaves at 60 %s. The ball is in contact with the club for 0.50 ms. Find the average force on the ball by the club.' % MS,
   r'$F=\dfrac{0.046\times60}{0.50\times10^{-3}}$ \quad 1M\\$=%s$ N \quad 1A' % SM(F, 3), r'$F=\dfrac{0.046\times60}{0.50\times10^{-3}}$ \quad 1M\\$=%s$ N \quad 1A' % SM(F, 3))

m, u, t = 80, 5.0, 0.40
F = m * u / t
S1(1, 2, r'一名質量 80 kg（連裝備）的跳傘員以 5.0 %s 着地，屈膝後在 0.40 s 內停下。求他着地期間所受的平均合力。' % MS,
   r'A parachutist of mass 80 kg (with equipment) lands at 5.0 %s and, by bending his knees, stops in 0.40 s. Find the average net force on him during the landing.' % MS,
   r'$F=\dfrac{80\times5.0}{0.40}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 2), r'$F=\dfrac{80\times5.0}{0.40}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 2))

p, t = 3.6e6, 120
F = p / t
S1(1, 2, r'一列火車剎車時，它的動量在 120 s 內由 $3.6\times10^{6}$ %s 均勻減少至零。求作用於火車的平均制動力。' % KMS,
   r'When a train brakes, its momentum decreases uniformly from $3.6\times10^{6}$ %s to zero in 120 s. Find the average braking force on the train.' % KMS,
   r'$F=\dfrac{3.6\times10^{6}}{120}$ \quad 1M\\$=%s$ N \quad 1A' % SM(F, 2), r'$F=\dfrac{3.6\times10^{6}}{120}$ \quad 1M\\$=%s$ N \quad 1A' % SM(F, 2))

m, u, Fm = 0.20, 5.0, 400
t = m * u / Fm
S1(2, 2, r'一部質量 0.20 kg 的手機以 5.0 %s 撞向地面並停下。若手機所受的平均力超過 400 N 時屏幕便會破裂，撞擊時間最少要多長屏幕才不會破裂？' % MS,
   r'A mobile phone of mass 0.20 kg hits the ground at 5.0 %s and stops. The screen cracks if the average force on the phone exceeds 400 N. What is the minimum impact time for the screen not to crack?' % MS,
   r'$\Delta t=\dfrac{\Delta p}{F}=\dfrac{0.20\times5.0}{400}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2), r'$\Delta t=\dfrac{\Delta p}{F}=\dfrac{0.20\times5.0}{400}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2))

rate, v = 0.36, 25
F = rate * v
S1(2, 2, r'一部洗車機的高壓水槍每秒噴出 0.36 kg 的水，水以 25 %s 水平垂直射向車門，撞擊後沿車門流下（水平方向不反彈）。求水對車門的平均力。' % MS,
   r'The high-pressure water gun of a car-wash machine sprays 0.36 kg of water per second. The water hits a car door horizontally and normally at 25 %s and then runs down the door (no horizontal rebound). Find the average force on the door by the water.' % MS,
   r'每秒動量改變 $=0.36\times25$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2), r'Change of momentum per second $=0.36\times25$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2))

m, u, v, t = 0.17, 3.0, 2.4, 0.012
F = m * (u + v) / t
S1(2, 2, r'一個質量 0.17 kg 的桌球以 3.0 %s 垂直撞向球桌邊的軟邊，然後以 2.4 %s 沿原路反彈。球與軟邊接觸 0.012 s。求軟邊對球的平均力的量值。' % (MS, MS),
   r'A snooker ball of mass 0.17 kg hits the cushion of the table normally at 3.0 %s and rebounds along its original path at 2.4 %s. The ball is in contact with the cushion for 0.012 s. Find the magnitude of the average force on the ball by the cushion.' % (MS, MS),
   r'$\Delta p=0.17(3.0+2.4)=%s$ N s \quad 1M\\$F=\dfrac{%s}{0.012}=%s$ N \quad 1A' % (sf(m * (u + v), 3), sf(m * (u + v), 3), sf(F, 3)),
   r'$\Delta p=0.17(3.0+2.4)=%s$ N s \quad 1M\\$F=\dfrac{%s}{0.012}=%s$ N \quad 1A' % (sf(m * (u + v), 3), sf(m * (u + v), 3), sf(F, 3)))

m, u, Fb = 8000, 15, 12000
t = m * u / Fb
S1(2, 2, r'一架質量 8000 kg 的貨車以 15 %s 行駛。司機剎車，恆定的制動力為 12000 N。求貨車停下所需的時間。' % MS,
   r'A lorry of mass 8000 kg travels at 15 %s. The driver brakes with a constant braking force of 12000 N. Find the time taken for the lorry to stop.' % MS,
   r'$\Delta t=\dfrac{\Delta p}{F}=\dfrac{8000\times15}{12000}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2), r'$\Delta t=\dfrac{\Delta p}{F}=\dfrac{8000\times15}{12000}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2))

m, u, v, Fb = 0.16, 30, 40, 3500
dp = m * (u + v)
t = dp / Fb
S1(2, 3, r'一個質量 0.16 kg 的板球以 30 %s 飛向球棒，被球棒沿相反方向以 40 %s 擊回。球棒對球的平均力為 3500 N。求球與球棒接觸的時間。' % (MS, MS),
   r'A cricket ball of mass 0.16 kg flies towards a bat at 30 %s and is hit back in the opposite direction at 40 %s. The average force on the ball by the bat is 3500 N. Find the contact time between the ball and the bat.' % (MS, MS),
   r'$\Delta p=0.16(40+30)=%s$ N s \quad 1M\\$\Delta t=\dfrac{%s}{3500}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(dp, 3), sf(dp, 3), sf(t, 2)),
   r'$\Delta p=0.16(40+30)=%s$ N s \quad 1M\\$\Delta t=\dfrac{%s}{3500}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(dp, 3), sf(dp, 3), sf(t, 2)))

m, h, t = 55, 0.80, 0.30
u = math.sqrt(2 * g * h)
F = m * u / t
S1(2, 3, r'一名質量 55 kg 的學生從 0.80 m 高處由靜止跳下，着地時屈曲膝蓋，在 0.30 s 內停下。求着地期間作用於他的平均合力。' + GT,
   r'A student of mass 55 kg jumps down from rest from a height of 0.80 m. He bends his knees on landing and stops in 0.30 s. Find the average net force on him during the landing. ' + GTE,
   r'$u=\sqrt{2(9.81)(0.80)}=%s$ %s \quad 1M\\$F=\dfrac{55\times%s}{0.30}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(u, 3), MS, sf(u, 3), sf(F, 3)),
   r'$u=\sqrt{2(9.81)(0.80)}=%s$ %s \quad 1M\\$F=\dfrac{55\times%s}{0.30}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(u, 3), MS, sf(u, 3), sf(F, 3)))

m, u, d = 1000, 15, 0.75
t = 2 * d / u
F = m * u / t
S1(2, 3, r'一架質量 1000 kg 的汽車以 15 %s 撞向一幅牆，撞毀區被壓縮 0.75 m 後汽車停下。假設汽車均勻減速，求牆對汽車的平均力。' % MS,
   r'A car of mass 1000 kg hits a wall at 15 %s. The car stops after its crumple zone is compressed by 0.75 m. Assuming uniform deceleration, find the average force on the car by the wall.' % MS,
   r'$s=\dfrac{u+0}{2}t$，$t=\dfrac{2(0.75)}{15}=%s$ s \quad 1M\\$F=\dfrac{1000\times15}{%s}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(t, 2), sf(t, 2), SM(F, 2)),
   r'$s=\dfrac{u+0}{2}t$, $t=\dfrac{2(0.75)}{15}=%s$ s \quad 1M\\$F=\dfrac{1000\times15}{%s}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(t, 2), sf(t, 2), SM(F, 2)))

m, h, t = 0.50, 1.25, 0.020
u = math.sqrt(2 * g * h)
Fn = m * u / t
Ff = Fn + m * g
S1(3, 3, r'一團質量 0.50 kg 的黏土從 1.25 m 高處由靜止落下，落地後在 0.020 s 內停下，沒有反彈。求地面對黏土的平均力。' + GT,
   r'A lump of clay of mass 0.50 kg is dropped from rest from a height of 1.25 m. It stops in 0.020 s after hitting the floor, without bouncing. Find the average force on the clay by the floor. ' + GTE,
   r'$u=\sqrt{2(9.81)(1.25)}=%s$ %s；平均合力 $=\dfrac{0.50\times%s}{0.020}=%s$ N \quad 1M\\$R-mg=%s$ \quad 1M\\$R=%s+0.50(9.81)=%s$ N \quad 1A' % (sf(u, 3), MS, sf(u, 3), sf(Fn, 3), sf(Fn, 3), sf(Fn, 3), sf(Ff, 3)),
   r'$u=\sqrt{2(9.81)(1.25)}=%s$ %s; average net force $=\dfrac{0.50\times%s}{0.020}=%s$ N \quad 1M\\$R-mg=%s$ \quad 1M\\$R=%s+0.50(9.81)=%s$ N \quad 1A' % (sf(u, 3), MS, sf(u, 3), sf(Fn, 3), sf(Fn, 3), sf(Fn, 3), sf(Ff, 3)))

rate, h = 50, 1.8
u = math.sqrt(2 * g * h)
F = rate * u
S1(3, 3, r'一部機器把碎石從貨車車斗上方 1.8 m 處由靜止放下，每秒有 50 kg 碎石落在車斗底並停下。求碎石撞擊車斗底而產生的平均力（不包括車斗內碎石的重量）。' + GT,
   r'A machine releases gravel from rest 1.8 m above the floor of a lorry’s cargo bed. 50 kg of gravel lands on the floor and stops every second. Find the average force on the floor due to the impact of the falling gravel (excluding the weight of the gravel already in the bed). ' + GTE,
   r'碎石着地速率 $=\sqrt{2(9.81)(1.8)}=%s$ %s \quad 1M\\每秒動量改變 $=50\times%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(u, 3), MS, sf(u, 3), sf(F, 3)),
   r'Landing speed of gravel $=\sqrt{2(9.81)(1.8)}=%s$ %s \quad 1M\\Change of momentum per second $=50\times%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(u, 3), MS, sf(u, 3), sf(F, 3)))

# =====================================================================
# mom — S（7）
# =====================================================================
T = 'mom'
S1(1, 2, r'一個質量 7.0 kg 的保齡球以 3.0 %s 沿球道滾動。求保齡球的動量。' % MS,
   r'A bowling ball of mass 7.0 kg rolls along the lane at 3.0 %s. Find the momentum of the ball.' % MS,
   r'$p=mv=7.0\times3.0$ \quad 1M\\$=21$ %s（沿運動方向） \quad 1A' % KMS, r'$p=mv=7.0\times3.0$ \quad 1M\\$=21$ %s (along the direction of motion) \quad 1A' % KMS)

m, u, v = 0.30, 7.0, -5.0
dp = m * (v - u)
S1(1, 2, r'一個質量 0.30 kg 的球以 7.0 %s 垂直撞向一幅牆，然後以 5.0 %s 沿原路反彈。取指向牆的方向為正，求球的動量改變。' % (MS, MS),
   r'A ball of mass 0.30 kg hits a wall normally at 7.0 %s and rebounds along its original path at 5.0 %s. Taking the direction towards the wall as positive, find the change of momentum of the ball.' % (MS, MS),
   r'$\Delta p=0.30(-5.0)-0.30(7.0)$ \quad 1M\\$=-%s$ N s（即離開牆） \quad 1A' % sf(-dp, 2), r'$\Delta p=0.30(-5.0)-0.30(7.0)$ \quad 1M\\$=-%s$ N s (i.e. away from the wall) \quad 1A' % sf(-dp, 2))

m, vk = 1500, 54
p = m * vk / 3.6
S1(2, 2, r'一架質量 1500 kg 的私家車以 54 km h$^{-1}$ 行駛。求私家車的動量量值。',
   r'A car of mass 1500 kg travels at 54 km h$^{-1}$. Find the magnitude of the momentum of the car.',
   r'$v=\dfrac{54}{3.6}=15$ %s \quad 1M\\$p=1500\times15=%s$ %s \quad 1A' % (MS, SM(p, 3), KMS), r'$v=\dfrac{54}{3.6}=15$ %s \quad 1M\\$p=1500\times15=%s$ %s \quad 1A' % (MS, SM(p, 3), KMS))

m, K = 0.40, 20
p = math.sqrt(2 * m * K)
S1(2, 2, r'一個質量 0.40 kg 的球的動能為 20 J。求球的動量量值。',
   r'A ball of mass 0.40 kg has a kinetic energy of 20 J. Find the magnitude of the momentum of the ball.',
   r'$v=\sqrt{\dfrac{2(20)}{0.40}}=10$ %s \quad 1M\\$p=0.40\times10=%s$ %s \quad 1A' % (MS, sf(p, 2), KMS), r'$v=\sqrt{\dfrac{2(20)}{0.40}}=10$ %s \quad 1M\\$p=0.40\times10=%s$ %s \quad 1A' % (MS, sf(p, 2), KMS))

m, u = 800, -3.0
dp = m * (0 - u)
S1(2, 2, r'一部質量 800 kg 的升降機以 3.0 %s 向下運動，然後減速至停下。取向上為正，求升降機的動量改變。' % MS,
   r'A lift of mass 800 kg moves downwards at 3.0 %s and then slows down to rest. Taking upwards as positive, find the change of momentum of the lift.' % MS,
   r'$\Delta p=0-800(-3.0)$ \quad 1M\\$=+%s$ N s（向上） \quad 1A' % sf(dp, 2), r'$\Delta p=0-800(-3.0)$ \quad 1M\\$=+%s$ N s (upwards) \quad 1A' % sf(dp, 2))

h, p = 0.45, 0.60
u = math.sqrt(2 * g * h)
mm = p / u
S1(3, 3, r'一個球從 0.45 m 高處由靜止落下，剛到達地面前的動量量值為 0.60 %s。求球的質量。' % KMS + GT,
   r'A ball is dropped from rest from a height of 0.45 m. The magnitude of its momentum just before reaching the ground is 0.60 %s. Find the mass of the ball. ' % KMS + GTE,
   r'$v=\sqrt{2(9.81)(0.45)}$ \quad 1M\\$=%s$ %s \quad 1A\\$m=\dfrac{0.60}{%s}=%s$ kg \quad 1A' % (sf(u, 3), MS, sf(u, 3), sf(mm, 3)),
   r'$v=\sqrt{2(9.81)(0.45)}$ \quad 1M\\$=%s$ %s \quad 1A\\$m=\dfrac{0.60}{%s}=%s$ kg \quad 1A' % (sf(u, 3), MS, sf(u, 3), sf(mm, 3)))

m, u, dpm = 0.30, 4.0, 2.1
v = dpm / m - u
S1(3, 3, r'一個質量 0.30 kg 的球以 4.0 %s 向右運動，撞擊後沿原路向左反彈。球的動量改變的量值為 2.1 N s。求球反彈的速率。' % MS,
   r'A ball of mass 0.30 kg moves to the right at 4.0 %s. After an impact it rebounds to the left along its original path. The magnitude of the change of momentum of the ball is 2.1 N s. Find the rebound speed of the ball.' % MS,
   r'取向右為正：$\Delta p=0.30(-v)-0.30(4.0)=-2.1$ \quad 1M\\$0.30v=2.1-1.2=0.90$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS),
   r'Taking right as positive: $\Delta p=0.30(-v)-0.30(4.0)=-2.1$ \quad 1M\\$0.30v=2.1-1.2=0.90$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    alloc = Counter((q['topic'], q['kind']) for q in Q)
    assert alloc == {('force', 'MC'): 33, ('force', 'SQ'): 20, ('force', 'S'): 13,
                     ('mom', 'MC'): 17, ('mom', 'SQ'): 10, ('mom', 'S'): 7}, alloc
    for q in Q:
        if q['kind'] == 'MC':
            k = [x for x in ('opts', 'opts_zh', 'opts_en') if x in q]
            assert k
            for kk in k:
                assert len(q[kk]) == 4 and len(set(q[kk])) == 4, q[kk]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert abs(d[1] - 30) <= 3 and abs(d[2] - 50) <= 4 and abs(d[3] - 20) <= 3, d
    return d, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
