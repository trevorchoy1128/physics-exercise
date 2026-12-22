# A2 新題（批次 A2-b5）：傳熱率與能量計算（rate）及熱、溫度與內能（concept）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'rate': {'zh': '傳熱率與能量計算', 'en': 'Rate of energy transfer'},
    'concept': {'zh': '熱、溫度與內能', 'en': 'Heat, temperature and internal energy'},
}
T = 'rate'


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
    """科學記數 a\\times10^{b}（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if float(sf(m, n)) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def J(x, n=3):
    """能量（J），科學記數。"""
    return r'$%s$ J' % sci(x, n)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def graph(x0, x1, dx, y0, y1, dy, xl, yl, curves, c=0.4, xt=2, yt=2, lines=(), dots=(), xmarks=()):
    """方格線圖（方格為正方形，邊長 c cm）。
    curves：[(點列, tikz 選項, 標籤, 標籤位置(數據座標), anchor)]；lines：[(xa,ya,xb,yb,選項)]；
    dots：[(x,y,標籤,anchor)]；xmarks：[(x, 標籤)] 在 x 軸下另加的記號（不畫數字刻度時用）。"""
    nx, ny = round((x1 - x0) / dx), round((y1 - y0) / dy)
    W, H = nx * c, ny * c
    X = lambda v: (v - x0) / dx * c
    Y = lambda v: (v - y0) / dy * c
    b = PIC
    b += r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xl)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, yl)
    if xt:
        for i in range(0, nx + 1, xt):
            b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,inner sep=2pt] {\footnotesize %g};' % (i * c, x0 + i * dx)
    for j in range(0, ny + 1, yt):
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,inner sep=2pt] {\footnotesize %g};' % (j * c, y0 + j * dy)
    for xv, lab in xmarks:
        b += r'\draw (%.3f,0) -- ++(0,-0.1) node[below,inner sep=2pt] {%s};' % (X(xv), lab)
    for pts, opt, lab, lp, anc in curves:
        b += r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, ' '.join('(%.3f,%.3f)' % (X(p), Y(q)) for p, q in pts))
        if lab:
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc, X(lp[0]), Y(lp[1]), lab)
    for xa, ya, xb, yb, opt in lines:
        b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, X(xa), Y(ya), X(xb), Y(yb))
    for xv, yv, lab, anc in dots:
        b += r'\fill (%.3f,%.3f) circle (1.5pt);' % (X(xv), Y(yv))
        if lab:
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc, X(xv), Y(yv), lab)
    return b + END


def samp(f, a, b, n=60):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


def cool(th0, thr, tau):
    return lambda t: thr + (th0 - thr) * math.exp(-t / tau)


def heat(th0, thf, tau):
    return lambda t: thf - (thf - th0) * math.exp(-t / tau)


def TL(L):
    return (r'$t$ / min', r'$\theta$ / °C')


def table(rows, widths, rh=0.62):
    """rows：[[格1, 格2, ...], ...]，第一列為標題列。widths：各欄闊度。"""
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + w)
    W, H = xs[-1], rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-rh, W, -rh)
    for r in range(2, len(rows)):
        b += r'\draw[gray] (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for x in xs[1:-1]:
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, row in enumerate(rows):
        y = -(r + 0.5) * rh
        for c, v in enumerate(row):
            b += r'\node at (%.2f,%.2f) {%s};' % ((xs[c] + xs[c + 1]) / 2, y, v)
    return b + END


def beaker(x0, x1, y0, y1, wl, fill='gray!15'):
    b = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x0, y0, x1, wl)
    b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x0 - 0.1, y1, x0, y1 - 0.08, x0, y0, x1, y0) + \
        r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y0, x1, y1 - 0.08, x1 + 0.1, y1)
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, wl, x1, wl)
    return b


def fig_heater(L, lid=False):
    """燒杯內的水、浸沒式電熱器及溫度計。"""
    t = {'zh': ('水', '溫度計', '浸沒式電熱器', '接電源', '蓋'), 'en': ('water', 'thermometer', 'immersion heater', 'to power supply', 'lid')}[L]
    b = PIC + beaker(0, 3.7, 0, 3.0, 2.3)
    b += r'\node[above left,inner sep=2pt] at (3.65,0.05) {%s};' % t[0]
    if lid:
        b += r'\draw[fill=gray!40,line width=0.6pt] (-0.15,3.0) rectangle (3.85,3.15);'
        b += r'\node[right,inner sep=2pt] at (3.9,3.08) {%s};' % t[4]
    b += thermometer(0.8, 0.5, length=3.3, level=0.3)
    b += r'\draw[-{Stealth[length=1.6mm]}] (-0.9,3.5) node[left,inner sep=1pt] {%s} -- (0.72,3.3);' % t[1]
    # 浸沒式電熱器：金屬管
    b += r'\draw[fill=gray!55,line width=0.6pt] (2.05,0.35) rectangle (2.35,3.6);'
    b += r'\draw[fill=white,line width=0.6pt] (1.95,3.6) rectangle (2.45,4.0);'
    b += r'\draw[line width=0.6pt] (2.1,4.0) .. controls (2.1,4.4) and (2.6,4.5) .. (3.4,4.5) (2.4,4.0) .. controls (2.4,4.25) and (2.7,4.3) .. (3.4,4.3);'
    b += r'\node[right,inner sep=2pt] at (3.4,4.4) {%s};' % t[3]
    b += r'\draw[-{Stealth[length=1.6mm]}] (4.4,1.4) node[right,inner sep=1pt] {%s} -- (2.4,1.4);' % t[2]
    return b + END


def fig_blocks(L, tx='80 °C', ty='20 °C'):
    """隔熱盒內兩金屬塊 X、Y 互相緊貼。"""
    t = {'zh': ('隔熱物料', '金屬塊'), 'en': ('insulating material', 'metal blocks')}[L]
    b = PIC + r'\fill[gray!30] (0,0) rectangle (6,2.6); \fill[white] (0.4,0.4) rectangle (5.6,2.2);'
    b += r'\draw[line width=0.7pt] (0,0) rectangle (6,2.6) (0.4,0.4) rectangle (5.6,2.2);'
    b += r'\draw[fill=gray!10,line width=0.7pt] (1.3,0.4) rectangle (3.0,1.6) (3.0,0.4) rectangle (4.7,1.6);'
    b += r'\node at (2.15,1.15) {X}; \node at (2.15,0.75) {%s}; \node at (3.85,1.15) {Y}; \node at (3.85,0.75) {%s};' % (tx, ty)
    b += r'\draw[-{Stealth[length=1.6mm]}] (7.0,2.3) node[right,inner sep=1pt] {%s} -- (5.8,2.3);' % t[0]
    return b + END


def fig_cans(L, labs):
    """兩個相同的罐，加蓋，各插一支溫度計，放在木板上。labs：兩罐的 (標籤, 表面類型 'black'/'shiny')。"""
    t = {'zh': ('溫度計', '熱水', '木板'), 'en': ('thermometer', 'hot water', 'wooden board')}[L]
    b = PIC + r'\draw[fill=gray!20,line width=0.6pt] (-0.5,-0.25) rectangle (6.5,0);'
    b += r'\node[right,inner sep=3pt] at (6.5,-0.12) {%s};' % t[2]
    for i, (lab, kind) in enumerate(labs):
        x0 = 0.3 + i * 3.4
        fill = 'black!75' if kind == 'black' else 'white'
        b += r'\draw[fill=%s,line width=0.8pt] (%.2f,0) rectangle (%.2f,2.2);' % (fill, x0, x0 + 2.0)
        if kind == 'shiny':
            b += r'\draw[gray,line width=0.5pt] (%.2f,0.3) -- (%.2f,1.9) (%.2f,0.3) -- (%.2f,1.6);' % (x0 + 0.3, x0 + 0.3, x0 + 0.5, x0 + 0.5)
        b += r'\draw[fill=gray!50,line width=0.6pt] (%.2f,2.2) rectangle (%.2f,2.38);' % (x0 - 0.08, x0 + 2.08)
        b += r'\fill[white] (%.2f,2.18) rectangle (%.2f,2.4);' % (x0 + 0.92, x0 + 1.08)
        b += r'\fill[white] (%.3f,0.45) circle (0.15) (%.3f,0.5) rectangle (%.3f,3.55);' % (x0 + 1.0, x0 + 0.925, x0 + 1.075)
        b += thermometer(x0 + 1.0, 0.45, length=3.1, level=0.45)
        b += r'\node[below,inner sep=3pt] at (%.2f,-0.3) {%s};' % (x0 + 1.0, lab)
    b += r'\draw[-{Stealth[length=1.6mm]}] (7.0,3.2) node[right,inner sep=1pt] {%s} -- (4.78,3.2);' % t[0]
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


Q = []

# =====================================================================
# 傳熱率與能量計算（rate）MC × 33
# =====================================================================
T = 'rate'

# R1 易
P1, t1 = 1500, 5 * 60
E1 = P1 * t1
Q.append(mc(1,
    r'一個電暖爐的輸出功率為 1500 W。開啟電暖爐 5 分鐘，它供應多少能量？',
    r'An electric heater has an output power of 1500 W. How much energy does it supply when it is switched on for 5 minutes?',
    J(E1, 2), ['7500 J', '300 J', J(P1 * 5 * 3600, 2)], 'A',
    r'$E=Pt=1500\times(5\times60)=%s$ J。B：時間未由分鐘換算成秒；C：誤用 $\dfrac{P}{t}$；D：把 5 分鐘當作 5 小時換算。' % sci(E1, 2),
    r'$E=Pt=1500\times(5\times60)=%s$ J. B: time not converted from minutes to seconds; C: $\dfrac{P}{t}$ used wrongly; D: 5 minutes converted as if it were 5 hours.' % sci(E1, 2)))

# R2 易
E2, t2 = 360e3, 2.0 * 60
P2 = E2 / t2
assert P2 == 3000
Q.append(mc(1,
    r'一個電熱水壺在 2.0 分鐘內供應 360 kJ 能量給壺內的水。電熱水壺的功率是多少？',
    r'An electric kettle supplies 360 kJ of energy to the water inside in 2.0 minutes. What is the power of the kettle?',
    '3.0 kW', ['3.0 W', '180 kW', '720 kW'], 'B',
    r'$P=\dfrac{E}{t}=\dfrac{360\times10^{3}}{2.0\times60}=3000$ W $=3.0$ kW。A：kJ 未換算成 J；C：時間未換算成秒（$360\div2$）；D：誤把能量乘以時間。',
    r'$P=\dfrac{E}{t}=\dfrac{360\times10^{3}}{2.0\times60}=3000$ W $=3.0$ kW. A: kJ not converted to J; C: time not converted to seconds ($360\div2$); D: energy multiplied by time wrongly.'))

# R3 易
P3 = 250
E3 = P3 * 3600
Q.append(mc(1,
    r'冬天晚上，一扇窗以 250 W 的速率把能量由室內傳到室外。在 1 小時內，經這扇窗散失的能量是多少？',
    r'On a winter night, energy is transferred from the inside of a room to the outside through a window at a rate of 250 W. How much energy is lost through the window in 1 hour?',
    J(E3, 2), [J(P3 * 60, 2), '250 J', J(P3 * 1000 * 3600, 2)], 'C',
    r'$E=Pt=250\times3600=%s$ J。A：把 1 小時當作 60 s；B：以為 250 W 就是 1 小時內的能量；D：把 W 當作 kW。' % sci(E3, 2),
    r'$E=Pt=250\times3600=%s$ J. A: 1 hour taken as 60 s; B: 250 W wrongly taken as the energy in 1 hour; D: W treated as kW.' % sci(E3, 2)))

# R4 中
Q.append(mc(2,
    r'一個 2.0 kW 的電暖爐一直開着。一段長時間後，房間的溫度保持在 21 °C 不變。下列哪一項正確？',
    r'A 2.0 kW electric heater is kept switched on. After a long time, the temperature of the room stays constant at 21 °C. Which of the following is correct?',
    ('房間以約 2.0 kW 的速率把能量散失到室外。', 'The room loses energy to the outside at a rate of about 2.0 kW.'),
    [('房間沒有再散失能量，所以溫度不變。', 'The room no longer loses energy, so its temperature stays constant.'),
     ('房間內空氣的內能以 2.0 kW 的速率增加。', 'The internal energy of the air in the room increases at a rate of 2.0 kW.'),
     ('電暖爐已停止把能量傳給房間內的空氣。', 'The heater has stopped transferring energy to the air in the room.')], 'D',
    r'溫度不變表示房間的內能不變，即房間得到能量的速率等於散失能量的速率，所以房間以約 2.0 kW 的速率散失能量。A、C 錯：房間仍在散失能量，電暖爐也仍在供應能量；B 錯：溫度不變，內能沒有增加。',
    r'A constant temperature means the internal energy of the room is constant, so energy is lost at the same rate as it is supplied, about 2.0 kW. A and C are wrong: the room is still losing energy and the heater is still supplying energy. B is wrong: the temperature is constant, so the internal energy is not increasing.'))


# 冷卻曲線 1：85 °C → 室溫 25 °C，τ = 12 min
fc1 = cool(85, 25, 12)


def g_cool1(L, pts=True):
    d = [(2, fc1(2), 'P', 'above right'), (10, fc1(10), 'Q', 'above right'), (22, fc1(22), 'R', 'above right'), (40, fc1(40), 'S', 'above')] if pts else []
    return graph(0, 60, 5, 20, 90, 5, *TL(L), [(samp(fc1, 0, 60), 'thick', None, None, None)], c=0.42, xt=2, yt=2, dots=d)


# R5 易
Q.append(mc(1,
    r'一杯熱水放在桌上冷卻。線圖顯示水的溫度 $\theta$ 怎樣隨時間 $t$ 改變。在 P、Q、R、S 哪一點，水溫下降的速率最高？',
    r'A cup of hot water is left on a table to cool. The graph shows how the temperature $\theta$ of the water varies with time $t$. At which point, P, Q, R or S, is the rate of fall of temperature the greatest?',
    'P', ['Q', 'R', 'S'], 'A',
    r'溫度下降的速率等於線圖在該點的斜率（陡度）。P 點的曲線最陡，因為此時水與周圍的溫度差最大，散失能量最快。',
    r'The rate of fall of temperature is given by the slope (steepness) of the graph. The curve is steepest at P, because the temperature difference between the water and the surroundings is the largest there, so energy is lost fastest.',
    **figs(g_cool1)))

# R6 易
Q.append(mc(1,
    r'一杯熱湯放在房間內冷卻。湯的溫度下降得愈來愈慢，主要是因為',
    r'A bowl of hot soup is left to cool in a room. The temperature of the soup falls more and more slowly mainly because',
    ('湯與周圍空氣的溫度差愈來愈小。', 'the temperature difference between the soup and the surrounding air becomes smaller and smaller.'),
    [('湯內餘下的熱愈來愈少。', 'there is less and less heat left in the soup.'),
     ('周圍空氣的溫度不斷上升至與湯相同。', 'the temperature of the surrounding air keeps rising to that of the soup.'),
     ('湯的分子不再移動。', 'the molecules of the soup stop moving.')], 'B',
    r'能量轉移的速率取決於溫度差。湯冷卻時與周圍的溫度差減小，散失能量的速率下降，所以溫度下降得較慢。A 錯：物體不「含有」熱；C 錯：房間很大，室溫幾乎不變；D 錯：分子一直在運動。',
    r'The rate of energy transfer depends on the temperature difference. As the soup cools, the temperature difference with the surroundings decreases, so energy is lost more slowly and the temperature falls more slowly. A is wrong: an object does not "contain" heat. C is wrong: the room is large and its temperature hardly changes. D is wrong: molecules are always moving.'))

# 兩杯冷卻曲線
fX7, fY7 = cool(80, 20, 6), cool(80, 20, 16)


def g_two7(L):
    return graph(0, 40, 2, 20, 80, 5, *TL(L), [(samp(fX7, 0, 40), 'thick', 'X', (6, fX7(6)), 'below left'),
                                               (samp(fY7, 0, 40), 'thick', 'Y', (14, fY7(14)), 'above right')], c=0.38, xt=5, yt=2)


# R7 易
Q.append(mc(1,
    r'兩個以不同物料造成的杯 X 和 Y 大小相同，各盛有相同質量的 80 °C 熱水，放在同一房間內。線圖顯示兩杯水的溫度 $\theta$ 怎樣隨時間 $t$ 改變。哪一個杯的隔熱能力較好？',
    r'Two cups X and Y of the same size are made of different materials. Each contains the same mass of hot water at 80 °C and they are placed in the same room. The graph shows how the temperature $\theta$ of the water in each cup varies with time $t$. Which cup is the better thermal insulator?',
    ('Y', 'Y'), [('X', 'X'), ('兩者相同，因為最後溫度相同', 'Both are the same, as they reach the same final temperature'),
                 ('不能判斷，因為兩杯水的起始溫度相同', 'It cannot be told, because the initial temperatures are the same')], 'A',
    r'Y 的水溫下降得較慢，即經 Y 散失能量的速率較低，所以 Y 的隔熱能力較好。兩杯水最後都降至室溫，但比較隔熱能力要看冷卻的快慢。',
    r'The temperature of the water in Y falls more slowly, i.e. energy is lost through Y at a lower rate, so Y is the better insulator. Both eventually reach room temperature, but insulation is compared by how fast the water cools.',
    **figs(g_two7)))

# 切線圖：20 + 60 e^{-t/10}
fT8 = cool(80, 20, 10)
yT8 = fT8(10)
y0T8 = yT8 + (yT8 - 20) * 10 / 10   # 切線與 θ 軸交點
assert abs(y0T8 - 64) < 0.3


def g_tan8(L):
    return graph(0, 40, 2, 16, 80, 4, *TL(L), [(samp(fT8, 0, 40), 'thick', None, None, None)], c=0.36, xt=5, yt=2,
                 lines=[(0, y0T8, 20, 20, 'thick,dashed')], dots=[(10, yT8, 'K', 'above right'), (0, y0T8, None, None), (20, 20, None, None)])


r8 = (64 - 20) / 20
Q.append(mc(2,
    r'一杯熱水在房間內冷卻。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化，虛線是曲線在 K 點（$t=10$ min）的切線。K 點時水溫下降的速率是多少？',
    r'A cup of hot water cools in a room. The graph shows how the water temperature $\theta$ varies with time $t$. The dashed line is the tangent to the curve at point K ($t=10$ min). What is the rate of fall of the water temperature at K?',
    '%s °C min$^{-1}$' % sf(r8, 2), ['%s °C min$^{-1}$' % sf(yT8 / 10, 2), '%s °C min$^{-1}$' % sf(64 / 20, 2), '%s °C min$^{-1}$' % sf((yT8 - 20) / 20, 2)], 'C',
    r'由切線讀出：切線經過 (0 min, 64 °C) 及 (20 min, 20 °C)，斜率 $=\dfrac{64-20}{20-0}=%s$ °C min$^{-1}$。A：誤用 K 點的 $\dfrac{\theta}{t}$；B：誤用 $\dfrac{64}{20}$，沒有減去 20 °C；D：用了 K 點的溫度與 20 °C 之差，再除以整條切線的時間 20 min。' % sf(r8, 2),
    r'From the tangent: it passes through (0 min, 64 °C) and (20 min, 20 °C), slope $=\dfrac{64-20}{20-0}=%s$ °C min$^{-1}$. A: $\dfrac{\theta}{t}$ at K used wrongly; B: $\dfrac{64}{20}$ used without subtracting 20 °C; D: the difference between the temperature at K and 20 °C divided by the whole 20 min of the tangent.' % sf(r8, 2),
    **figs(g_tan8)))

# R9 易
Q.append(mc(1,
    r'一杯咖啡的溫度在 10 分鐘內由 80 °C 降至 50 °C。在這段時間內，咖啡溫度下降的平均速率是多少？',
    r'The temperature of a cup of coffee falls from 80 °C to 50 °C in 10 minutes. What is the average rate of fall of temperature of the coffee during this time?',
    '3.0 °C min$^{-1}$', ['8.0 °C min$^{-1}$', '5.0 °C min$^{-1}$', '13 °C min$^{-1}$'], 'D',
    r'平均速率 $=\dfrac{80-50}{10}=3.0$ °C min$^{-1}$。A：用了 $\dfrac{80}{10}$；B：用了 $\dfrac{50}{10}$；C：把兩個溫度相加（$\dfrac{130}{10}$）。',
    r'Average rate $=\dfrac{80-50}{10}=3.0$ °C min$^{-1}$. A: $\dfrac{80}{10}$ used; B: $\dfrac{50}{10}$ used; C: the two temperatures added ($\dfrac{130}{10}$).'))

# R10 中
k10, r10 = 4200, 2.0
P10 = k10 * r10 / 60
Q.append(mc(2,
    r'一燒杯熱水的溫度每下降 1 °C，便放出 4200 J 能量。某一刻，水溫以 2.0 °C min$^{-1}$ 的速率下降。在這一刻，水散失能量的速率是多少？',
    r'A beaker of hot water releases 4200 J of energy for every 1 °C fall in temperature. At a certain instant, the water temperature is falling at 2.0 °C min$^{-1}$. What is the rate of energy loss of the water at this instant?',
    '%s W' % sf(P10, 2), ['%s W' % sf(k10 * r10, 2), '%s W' % sf(k10 / r10, 2), '%s W' % sf(k10 / 60, 2)], 'B',
    r'每分鐘散失 $4200\times2.0=8400$ J，所以速率 $=\dfrac{8400}{60}=%s$ W。A：未把分鐘換算成秒；C：誤把 4200 除以 2.0；D：漏乘 2.0。' % sf(P10, 2),
    r'Energy lost per minute $=4200\times2.0=8400$ J, so the rate $=\dfrac{8400}{60}=%s$ W. A: minutes not converted to seconds; C: 4200 divided by 2.0 wrongly; D: the factor 2.0 omitted.' % sf(P10, 2)))

# R11 中：數據表
th11 = [60.0, 55.8, 52.0, 48.6]
k11 = 3000
dE11 = k11 * (th11[0] - th11[2])
P11 = dE11 / 240
assert abs(P11 - 100) < 1e-9


def t11(L):
    h = ('時間 / min', '水溫 / °C') if L == 'zh' else ('time / min', 'temperature / °C')
    return table([[h[0], '0', '2', '4', '6'], [h[1]] + ['%.1f' % v for v in th11]], [3.2, 1.3, 1.3, 1.3, 1.3])


Q.append(mc(2,
    r'一杯熱水放在桌上冷卻，下表記錄了水溫。水溫每下降 1 °C，水便放出 3000 J 能量。在首 4 分鐘內，水散失能量的平均速率是多少？',
    r'A cup of hot water cools on a table and its temperature is recorded in the table. The water releases 3000 J of energy for every 1 °C fall in temperature. What is the average rate of energy loss of the water in the first 4 minutes?',
    '%s W' % sf(P11, 3), ['%s W' % sf(dE11 / 4, 2), '%s W' % sf(k11 * 60 / 240, 3), '%s W' % sf(dE11 / 120, 3)], 'A',
    r'首 4 分鐘水溫下降 $60.0-52.0=8.0$ °C，散失能量 $=3000\times8.0=24\,000$ J；平均速率 $=\dfrac{24\,000}{4\times60}=%s$ W。B：時間以分鐘計；C：誤用起始溫度 60 °C 代替溫度下降；D：誤用 2 分鐘（120 s）作時間。' % sf(P11, 3),
    r'In the first 4 minutes the temperature falls by $60.0-52.0=8.0$ °C, energy lost $=3000\times8.0=24\,000$ J; average rate $=\dfrac{24\,000}{4\times60}=%s$ W. B: time in minutes; C: initial temperature 60 °C used instead of the fall; D: 2 minutes (120 s) used as the time.' % sf(P11, 3),
    **figs(t11)))

# R12 難
Ps, red = 600, 0.60
save = Ps * red * 8 * 3600
Q.append(mc(3,
    r'一扇單層玻璃窗以 600 W 的速率散失能量。換上雙層玻璃窗後，經窗散失能量的速率減少了 60\%（其他條件不變）。在一個晚上的 8 小時內，換窗可節省多少能量？',
    r'A single-glazed window loses energy at a rate of 600 W. After it is replaced by a double-glazed window, the rate of energy loss through the window is reduced by 60\% (other conditions unchanged). How much energy is saved in 8 hours of one night?',
    J(save, 3), [J(Ps * (1 - red) * 8 * 3600, 3), J(Ps * 8 * 3600, 3), J(Ps * red * 8 * 60, 3)], 'C',
    r'減少的速率 $=600\times60\%%=360$ W；節省的能量 $=360\times8\times3600=%s$ J。A：誤用雙層窗仍散失的 240 W；B：用了原來的 600 W；D：把小時換算成分鐘而非秒。' % sci(save, 3),
    r'Reduction in rate $=600\times60\%%=360$ W; energy saved $=360\times8\times3600=%s$ J. A: the 240 W still lost through the double-glazed window used; B: the original 600 W used; D: hours converted to minutes instead of seconds.' % sci(save, 3)))

# R13 中
Q.append(mc(2,
    r'兩個相同的金屬罐分別盛有相同質量、溫度為 70 °C 及 50 °C 的水，放在 20 °C 的房間內。下列哪些敘述正確？\\(1) 開始時，70 °C 的罐散失能量的速率較高。\\(2) 兩罐水都會冷卻至約 20 °C。\\(3) 開始時，50 °C 的罐的水溫下降得較快。',
    r'Two identical metal cans contain equal masses of water at 70 °C and 50 °C respectively. They are placed in a room at 20 °C. Which of the following statements are correct?\\(1) Initially, the 70 °C can loses energy at a higher rate.\\(2) The water in both cans will cool to about 20 °C.\\(3) Initially, the temperature of the water in the 50 °C can falls faster.',
    st('12'), [st('1'), st('23'), st('123')], 'B',
    r'70 °C 的罐與周圍的溫度差（50 °C）較 50 °C 的罐（30 °C）大，散失能量較快，水溫也下降得較快，所以 (1) 對、(3) 錯。兩罐水最後都與房間達至相同溫度，(2) 對。',
    r'The 70 °C can has a larger temperature difference with the surroundings (50 °C) than the 50 °C can (30 °C), so it loses energy faster and its temperature falls faster: (1) is correct and (3) is wrong. Both eventually reach the room temperature, so (2) is correct.'))

# R14 中
Q.append(mc(2,
    r'一個魚缸內裝有一個 80 W 的電熱器，電熱器一直開着。一段長時間後，水溫保持在 26 °C 不變。此時魚缸把能量傳到周圍的速率是多少？',
    r'An 80 W heater in a fish tank is kept switched on. After a long time, the water temperature stays constant at 26 °C. At this time, at what rate does the tank transfer energy to the surroundings?',
    ('80 W', '80 W'), [('0 W', '0 W'), ('少於 80 W', 'less than 80 W'), ('多於 80 W', 'more than 80 W')], 'B',
    r'水溫不變，表示水的內能不變：得到能量的速率（80 W）等於散失能量的速率，所以是 80 W。若少於 80 W，水溫會繼續上升；若多於 80 W，水溫會下降。',
    r'A constant temperature means the internal energy of the water is constant: the rate of gain (80 W) equals the rate of loss, i.e. 80 W. If the loss were less than 80 W the temperature would keep rising; if more, it would fall.'))

# R15 中
P15, eff, t15 = 2200, 0.85, 180
E15 = P15 * eff * t15
Q.append(mc(2,
    r'一個 2200 W 的電熱水壺把它供應的能量的 85\% 傳給壺內的水，其餘散失到周圍。電熱水壺開啟 3.0 分鐘，水得到多少能量？',
    r'A 2200 W electric kettle transfers 85\% of the energy it supplies to the water inside; the rest is lost to the surroundings. How much energy does the water gain when the kettle is switched on for 3.0 minutes?',
    J(E15, 3), [J(P15 * t15, 3), J(P15 * (1 - eff) * t15, 3), J(P15 * eff * 3, 3)], 'D',
    r'水得到的能量 $=0.85\times2200\times(3.0\times60)=%s$ J。A：沒有乘 85\%%；B：用了散失的 15\%%；C：時間未換算成秒。' % sci(E15, 3),
    r'Energy gained $=0.85\times2200\times(3.0\times60)=%s$ J. A: the 85\%% not applied; B: the 15\%% lost used; C: time not converted to seconds.' % sci(E15, 3)))

# R16 中
P16, d16a = 120, 22 - 2
d16b = 22 - (-13)
P16b = P16 * d16b / d16a
Q.append(mc(2,
    r'經一扇窗散失能量的速率與室內外的溫度差成正比。室內溫度為 22 °C、室外溫度為 2 °C 時，經窗散失能量的速率為 120 W。若室外溫度降至 $-13$ °C，而室內溫度保持 22 °C，經窗散失能量的速率是多少？',
    r'The rate of energy loss through a window is directly proportional to the temperature difference between indoors and outdoors. When the indoor temperature is 22 °C and the outdoor temperature is 2 °C, energy is lost through the window at 120 W. If the outdoor temperature falls to $-13$ °C while the indoor temperature stays at 22 °C, what is the rate of energy loss through the window?',
    '%s W' % sf(P16b, 3), ['%s W' % sf(P16 * d16a / d16b, 2), '120 W', '%s W' % sf(P16 * (22 - 13) / d16a, 2)], 'A',
    r'溫度差由 20 °C 增至 $22-(-13)=35$ °C：$P=120\times\dfrac{35}{20}=%s$ W。B：比例倒轉；C：誤以為速率不變；D：把溫度差算成 $22-13=9$ °C。' % sf(P16b, 3),
    r'The temperature difference increases from 20 °C to $22-(-13)=35$ °C: $P=120\times\dfrac{35}{20}=%s$ W. B: ratio inverted; C: rate assumed unchanged; D: temperature difference wrongly taken as $22-13=9$ °C.' % sf(P16b, 3)))

# R17 中
Q.append(mc(2,
    r'能量以傳導方式經一幅牆由室內傳到室外。下列哪些改變會令傳導的速率增加（其他條件不變）？\\(1) 牆的面積較大\\(2) 牆較厚\\(3) 室內外的溫度差較大',
    r'Energy is conducted through a wall from indoors to outdoors. Which of the following changes would increase the rate of conduction (other conditions unchanged)?\\(1) a larger area of wall\\(2) a thicker wall\\(3) a larger temperature difference between indoors and outdoors',
    st('13'), [st('12'), st('3'), st('123')], 'C',
    r'面積愈大，能量可經更多途徑傳遞；溫度差愈大，傳遞愈快，所以 (1)、(3) 對。牆愈厚，能量要經過的路徑愈長，傳導速率反而下降，所以 (2) 錯。',
    r'A larger area provides more paths for energy transfer, and a larger temperature difference gives faster transfer, so (1) and (3) are correct. A thicker wall gives a longer path, so the rate of conduction decreases: (2) is wrong.'))

# R18 易
P18 = 15
E18 = P18 * 6 * 3600
Q.append(mc(1,
    r'在炎熱的天氣，一個保冷箱以 15 W 的平均速率從周圍吸收能量。在 6.0 小時內，保冷箱吸收多少能量？',
    r'On a hot day, a cool box absorbs energy from the surroundings at an average rate of 15 W. How much energy does it absorb in 6.0 hours?',
    J(E18, 3), ['90 J', '5400 J', J(E18 * 60, 3)], 'D',
    r'$E=Pt=15\times(6.0\times3600)=%s$ J。A：時間以小時計；B：時間以分鐘計；C：多乘了 60。' % sci(E18, 3),
    r'$E=Pt=15\times(6.0\times3600)=%s$ J. A: time in hours; B: time in minutes; C: an extra factor of 60.' % sci(E18, 3)))

# R19 中
I19, A19, e19, t19 = 800, 2.5, 0.60, 30 * 60
E19 = I19 * A19 * e19 * t19
Q.append(mc(2,
    r'在晴天，陽光照射在太陽能熱水器的集熱板上，每 1 m$^2$ 集熱板每秒接收 800 J 輻射能量。集熱板的面積是 2.5 m$^2$，它把所接收能量的 60\% 傳給水。在 30 分鐘內，水得到多少能量？',
    r'On a sunny day, every 1 m$^2$ of the collector panel of a solar water heater receives 800 J of radiant energy per second. The panel has an area of 2.5 m$^2$ and transfers 60\% of the energy it receives to the water. How much energy does the water gain in 30 minutes?',
    J(E19, 3), [J(I19 * A19 * t19, 3), J(I19 * A19 * e19 * 30, 3), J(I19 * A19 * 0.4 * t19, 3)], 'A',
    r'傳給水的功率 $=800\times2.5\times0.60=1200$ W；$E=1200\times(30\times60)=%s$ J。B：沒有乘 60\%%；C：時間未換算成秒；D：誤用 40\%%。' % sci(E19, 3),
    r'Power to water $=800\times2.5\times0.60=1200$ W; $E=1200\times(30\times60)=%s$ J. B: the 60\%% not applied; C: time not converted to seconds; D: 40\%% used wrongly.' % sci(E19, 3)))

# R20 中
Q.append(mc(2,
    r'兩塊以同一種金屬造成的金屬塊 P 和 Q，表面都塗上相同的啞黑色，溫度都是 200 °C。P 的表面面積是 Q 的 3 倍。P 與 Q 每秒發射的輻射能量之比是多少？',
    r'Two blocks P and Q are made of the same metal and both are painted the same matt black. Both are at 200 °C. The surface area of P is 3 times that of Q. What is the ratio of the radiant energy emitted per second by P to that by Q?',
    '3 : 1', ['1 : 3', '9 : 1', '1 : 1'], 'B',
    r'表面相同、溫度相同時，每單位面積每秒發射的輻射相同，所以每秒發射的總能量與表面面積成正比：$3:1$。A：比例倒轉；C：誤以為與面積的平方成正比；D：以為只與溫度有關。',
    r'With the same surface and temperature, the radiation emitted per unit area per second is the same, so the total emitted per second is proportional to the surface area: $3:1$. A: ratio inverted; C: wrongly taken as proportional to the square of the area; D: wrongly thought to depend on temperature only.'))

# R21 易：暗黑及光亮罐冷卻
fJ21, fK21 = cool(90, 22, 10), cool(90, 22, 20)


def g_jk21(L):
    return graph(0, 40, 2, 20, 90, 5, *TL(L), [(samp(fJ21, 0, 40), 'thick', 'J', (6, fJ21(6)), 'below left'),
                                               (samp(fK21, 0, 40), 'thick', 'K', (16, fK21(16)), 'above right')], c=0.38, xt=5, yt=2)


Q.append(mc(1,
    r'兩個相同的金屬罐盛有相同質量的 90 °C 熱水，一個外表面是啞黑色，另一個是光亮的銀色。線圖顯示兩罐水溫 $\theta$ 隨時間 $t$ 的變化。哪一條曲線屬於啞黑色的罐？為甚麼？',
    r'Two identical metal cans contain equal masses of hot water at 90 °C. The outer surface of one can is matt black and that of the other is shiny silver. The graph shows how the water temperature $\theta$ in each can varies with time $t$. Which curve belongs to the matt black can, and why?',
    ('J，因為啞黑色表面是較好的輻射發射體', 'J, because a matt black surface is a better emitter of radiation'),
    [('K，因為啞黑色表面是較好的輻射吸收體', 'K, because a matt black surface is a better absorber of radiation'),
     ('J，因為啞黑色表面反射較多輻射', 'J, because a matt black surface reflects more radiation'),
     ('K，因為啞黑色表面發射的輻射較少', 'K, because a matt black surface emits less radiation')], 'C',
    r'啞黑色表面發射紅外輻射的能力較強，散失能量較快，水溫下降較快，所以是較陡的曲線 J。A：這裏比較的是散失能量，而且水比周圍熱，吸收能力不是原因；B：啞黑色表面反射較少；D：說法相反。',
    r'A matt black surface is a better emitter of infra-red radiation, so it loses energy faster and the water cools faster: the steeper curve J. A: energy loss is being compared and the water is hotter than the surroundings, so absorption is not the reason; B: a matt black surface reflects less; D: the opposite is true.',
    **figs(g_jk21)))

# R22 中：有蓋、無蓋
tN, tLd = 8, 14
fN22, fL22 = cool(80, 20, tN / math.log(2)), cool(80, 20, tLd / math.log(2))
assert abs(fN22(8) - 50) < 1e-9 and abs(fL22(14) - 50) < 1e-9


def g_lid22(L):
    t = ('無蓋', '有蓋') if L == 'zh' else ('no lid', 'with lid')
    return graph(0, 40, 2, 20, 80, 5, *TL(L), [(samp(fN22, 0, 40), 'thick', t[0], (5, fN22(5)), 'below left'),
                                               (samp(fL22, 0, 40), 'thick', t[1], (20, fL22(20)), 'above right')], c=0.38, xt=5, yt=2)


Q.append(mc(2,
    r'兩個相同的杯盛有相同質量的 80 °C 熱水，一杯加了蓋，另一杯沒有蓋。線圖顯示兩杯水溫 $\theta$ 隨時間 $t$ 的變化。加蓋令水由 80 °C 降至 50 °C 所需的時間延長了多少？',
    r'Two identical cups contain equal masses of hot water at 80 °C. One cup has a lid and the other has none. The graph shows how the water temperature $\theta$ in each cup varies with time $t$. By how much does the lid increase the time taken for the water to cool from 80 °C to 50 °C?',
    '6 min', ['14 min', '8 min', '22 min'], 'D',
    r'由線圖讀出：無蓋的杯需 8 min，有蓋的杯需 14 min，延長了 $14-8=6$ min。A、B：只讀了其中一條曲線；C：把兩個時間相加。',
    r'From the graph: the cup without a lid takes 8 min and the cup with a lid takes 14 min, an increase of $14-8=6$ min. A, B: only one curve read; C: the two times added.',
    **figs(g_lid22)))

# R23 中
E23, P23 = 9.0e5, 1.2e3
t23 = E23 / P23
assert t23 == 750
Q.append(mc(2,
    r'一個 1.2 kW 的電熱器要供應 $9.0\times10^{5}$ J 能量，需時多久？',
    r'How long does a 1.2 kW heater take to supply $9.0\times10^{5}$ J of energy?',
    '12.5 min', ['750 min', r'$1.25\times10^{4}$ min', '1.25 min'], 'A',
    r'$t=\dfrac{E}{P}=\dfrac{9.0\times10^{5}}{1.2\times10^{3}}=750$ s $=12.5$ min。B：把 750 s 誤寫成 750 min；C：kW 未換算成 W（$9.0\times10^{5}\div1.2=7.5\times10^{5}$ s）；D：秒換算成分鐘時錯了一個數位。',
    r'$t=\dfrac{E}{P}=\dfrac{9.0\times10^{5}}{1.2\times10^{3}}=750$ s $=12.5$ min. B: 750 s written as 750 min; C: kW not converted to W ($9.0\times10^{5}\div1.2=7.5\times10^{5}$ s); D: a place-value error in converting seconds to minutes.'))

# R24 中
E24 = 100 * 24 * 3600
Q.append(mc(2,
    r'一名靜坐的人以約 100 W 的速率把能量散失到周圍。若他一整天（24 小時）都以這速率散失能量，共散失多少能量？',
    r'A person sitting still loses energy to the surroundings at a rate of about 100 W. If he loses energy at this rate for a whole day (24 hours), how much energy is lost in total?',
    J(E24, 3), ['2400 J', J(100 * 24 * 60, 3), J(100 * 3600, 3)], 'B',
    r'$E=Pt=100\times(24\times3600)=%s$ J。A：時間以小時計；C：時間以分鐘計；D：只計了 1 小時。' % sci(E24, 3),
    r'$E=Pt=100\times(24\times3600)=%s$ J. A: time in hours; C: time in minutes; D: only 1 hour counted.' % sci(E24, 3)))

# R25 難：加熱至穩定
fH25 = heat(20, 65, 8)


def g_heat25(L):
    return graph(0, 40, 2, 0, 80, 5, *TL(L), [(samp(fH25, 0, 40), 'thick', None, None, None)], c=0.36, xt=5, yt=2)


Q.append(mc(3,
    r'一個 200 W 的浸沒式電熱器放在一燒杯水中，一直開着。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化，最後水溫保持在 65 °C。下列哪些敘述正確？\\(1) 水溫保持 65 °C 時，水把能量散失到周圍的速率約為 200 W。\\(2) 水溫仍在上升時，水散失能量的速率少於 200 W。\\(3) 若燒杯以隔熱物料包裹，最後的穩定水溫會高於 65 °C。',
    r'A 200 W immersion heater is placed in a beaker of water and kept switched on. The graph shows how the water temperature $\theta$ varies with time $t$. Finally the temperature stays at 65 °C. Which of the following statements are correct?\\(1) When the temperature stays at 65 °C, the water loses energy to the surroundings at about 200 W.\\(2) While the temperature is still rising, the rate of energy loss of the water is less than 200 W.\\(3) If the beaker were wrapped with an insulating material, the final steady temperature would be higher than 65 °C.',
    st('123'), [st('12'), st('1'), st('23')], 'A',
    r'溫度穩定時，散失速率等於供應速率 200 W，(1) 對。溫度上升，表示得到能量多於散失能量，(2) 對。包上隔熱物料後，在同一溫度下散失得較慢，要到更高溫度散失速率才等於 200 W，(3) 對。',
    r'At a steady temperature the rate of loss equals the rate of supply, 200 W: (1) is correct. A rising temperature means more energy is gained than lost: (2) is correct. With insulation, energy is lost more slowly at each temperature, so the water must reach a higher temperature before the loss rate equals 200 W: (3) is correct.',
    **figs(g_heat25)))

# R26 難
r26 = 3.0 * (40 - 20) / (70 - 20)
Q.append(mc(3,
    r'一杯熱水放在 20 °C 的房間內冷卻。假設水溫下降的速率與水和房間的溫度差成正比。水溫為 70 °C 時，下降速率為 3.0 °C min$^{-1}$。水溫為 40 °C 時，下降速率是多少？',
    r'A cup of hot water cools in a room at 20 °C. Assume that the rate of fall of the water temperature is directly proportional to the temperature difference between the water and the room. When the water is at 70 °C, the rate of fall is 3.0 °C min$^{-1}$. What is the rate of fall when the water is at 40 °C?',
    '%s °C min$^{-1}$' % sf(r26, 2), ['%s °C min$^{-1}$' % sf(3.0 * 40 / 70, 2), '%s °C min$^{-1}$' % sf(3.0 * 50 / 20, 2), '3.0 °C min$^{-1}$'], 'D',
    r'速率 $\propto(\theta-20)$：$3.0\times\dfrac{40-20}{70-20}=%s$ °C min$^{-1}$。A：用了水溫而非溫度差（$3.0\times\dfrac{40}{70}$）；B：比例倒轉；C：以為速率不變。' % sf(r26, 2),
    r'Rate $\propto(\theta-20)$: $3.0\times\dfrac{40-20}{70-20}=%s$ °C min$^{-1}$. A: water temperature used instead of the difference ($3.0\times\dfrac{40}{70}$); B: ratio inverted; C: rate assumed unchanged.' % sf(r26, 2)))

# R27 中
E27 = 25 * 12 * 2 * 3600
Q.append(mc(2,
    r'一條沒有包上隔熱物料的熱水管長 12 m，每 1 m 水管以 25 W 的速率散失能量。在 2.0 小時內，整條水管散失多少能量？',
    r'An uninsulated hot-water pipe is 12 m long. Each metre of the pipe loses energy at a rate of 25 W. How much energy is lost by the whole pipe in 2.0 hours?',
    J(E27, 3), [J(25 * 12 * 2 * 60, 3), J(25 * 2 * 3600, 3), J(E27 * 60, 3)], 'C',
    r'整條水管的散失速率 $=25\times12=300$ W；$E=300\times(2.0\times3600)=%s$ J。A：時間以分鐘計；B：只計了 1 m 水管；D：多乘了 60。' % sci(E27, 3),
    r'Rate of loss of the whole pipe $=25\times12=300$ W; $E=300\times(2.0\times3600)=%s$ J. A: time in minutes; B: only 1 m of pipe counted; D: an extra factor of 60.' % sci(E27, 3)))

# R28 易：三種物料數據
def t28(L):
    h = ('杯子的物料', '10 分鐘後的水溫 / °C') if L == 'zh' else ('material of cup', 'water temperature after 10 min / °C')
    return table([[h[0], h[1]], ['X', '62'], ['Y', '48'], ['Z', '55']], [3.2, 5.6])


Q.append(mc(1,
    r'一名學生把相同質量的 80 °C 熱水倒進三個大小、形狀相同而以不同物料 X、Y、Z 造成的杯內，放在同一房間，10 分鐘後量度水溫，結果如下表。哪一種物料的隔熱能力最好？',
    r'A student pours equal masses of hot water at 80 °C into three cups of the same size and shape made of different materials X, Y and Z. They are put in the same room and the water temperatures are measured after 10 minutes, as shown in the table. Which material is the best thermal insulator?',
    ('X', 'X'), [('Y', 'Y'), ('Z', 'Z'), ('不能判斷，因為三杯水最後都會降至室溫', 'It cannot be told, since all three will finally reach room temperature')], 'A',
    r'10 分鐘後 X 杯的水溫最高，即水溫下降最少，經 X 散失能量最慢，所以 X 的隔熱能力最好。Y 的水溫最低，隔熱能力最差。',
    r'After 10 minutes the water in X is the hottest, i.e. its temperature fell the least, so energy is lost most slowly through X: X is the best insulator. Y has the lowest temperature and is the worst insulator.',
    **figs(t28)))

# R29 中
Q.append(mc(2,
    r'冬天，一個 2.0 kW 的電暖爐在房間內開着。在某一刻，房間經牆和窗以 2.4 kW 的速率把能量散失到室外。在這一刻之後，房間的溫度會怎樣？',
    r'In winter, a 2.0 kW heater is switched on in a room. At a certain instant, the room loses energy through the walls and windows to the outside at a rate of 2.4 kW. What happens to the room temperature after this instant?',
    ('下降，直至散失能量的速率減至 2.0 kW', 'It falls until the rate of energy loss drops to 2.0 kW'),
    [('上升，因為電暖爐一直供應能量', 'It rises because the heater keeps supplying energy'),
     ('保持不變，因為電暖爐一直開着', 'It stays constant because the heater is kept on'),
     ('一直下降至與室外溫度相同', 'It keeps falling until it equals the outdoor temperature')], 'B',
    r'散失（2.4 kW）多於得到（2.0 kW），房間內能減少，溫度下降。溫度下降令室內外的溫度差減小，散失速率也減小，直至等於 2.0 kW，溫度便穩定。D 錯：電暖爐仍在供應能量，室溫會高於室外溫度。',
    r'Loss (2.4 kW) exceeds gain (2.0 kW), so the internal energy of the room decreases and the temperature falls. The smaller indoor–outdoor temperature difference reduces the rate of loss until it equals 2.0 kW, and the temperature becomes steady. D is wrong: the heater still supplies energy, so the room stays warmer than outside.'))

# R30 中
Q.append(mc(2,
    r'一碗熱湯放在 25 °C 的房間內冷卻。湯溫由 85 °C 降至 75 °C 需時 $t_1$，由 45 °C 降至 35 °C 需時 $t_2$。下列哪一項正確？',
    r'A bowl of hot soup cools in a room at 25 °C. It takes time $t_1$ for the soup to cool from 85 °C to 75 °C, and time $t_2$ to cool from 45 °C to 35 °C. Which of the following is correct?',
    ('$t_2>t_1$，因為湯溫較低時與房間的溫度差較小', '$t_2>t_1$, because the temperature difference with the room is smaller when the soup is cooler'),
    [('$t_2<t_1$，因為湯溫較低時湯所含的熱較少', '$t_2<t_1$, because the cooler soup contains less heat'),
     ('$t_2=t_1$，因為兩段的溫度下降相同', '$t_2=t_1$, because the falls in temperature are the same'),
     ('$t_2<t_1$，因為湯溫較低時散失能量較快', '$t_2<t_1$, because the cooler soup loses energy faster')], 'D',
    r'兩段的溫度下降都是 10 °C，散失的能量相同。湯溫較低時與房間的溫度差較小，散失能量的速率較低，所以需時較長，$t_2>t_1$。A 錯：物體不「含有」熱。',
    r'Both stages involve a 10 °C fall, so the same energy is lost. When the soup is cooler, the temperature difference with the room is smaller and energy is lost more slowly, so it takes longer: $t_2>t_1$. A is wrong: objects do not "contain" heat.'))

# R31 難：冷卻曲線判斷
Q.append(mc(3,
    r'一杯熱水放在房間內冷卻，最後降至室溫。下列哪些敘述正確？\\(1) 首 5 分鐘內水散失的能量多於隨後 5 分鐘內散失的能量。\\(2) 水溫降至室溫後，水與房間之間沒有淨能量轉移。\\(3) 若等待足夠長的時間，水溫會降至低於室溫。',
    r'A cup of hot water cools in a room and finally reaches room temperature. Which of the following statements are correct?\\(1) The water loses more energy in the first 5 minutes than in the next 5 minutes.\\(2) After the water reaches room temperature, there is no net energy transfer between the water and the room.\\(3) If one waits long enough, the water temperature will fall below room temperature.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'開始時溫度差最大，散失能量最快，所以首 5 分鐘水溫下降較多、散失能量較多，(1) 對。達至室溫後溫度相同，沒有淨能量轉移，(2) 對。水溫降至室溫後便不再下降，(3) 錯。',
    r'At the start the temperature difference is largest, so energy is lost fastest; the water loses more energy in the first 5 minutes: (1) is correct. At room temperature there is no temperature difference and no net energy transfer: (2) is correct. The water does not cool below room temperature: (3) is wrong.'))

# R32 難
k32 = 1500
P32 = k32 * (90 - 60) / (12 * 60)
Q.append(mc(3,
    r'一個熱水袋內的水，溫度每下降 1 °C 便放出 1500 J 能量。水溫在 12 分鐘內由 90 °C 降至 60 °C。在這段時間內，熱水袋散失能量的平均速率是多少？',
    r'The water in a hot-water bottle releases 1500 J of energy for every 1 °C fall in temperature. The water temperature falls from 90 °C to 60 °C in 12 minutes. What is the average rate of energy loss of the hot-water bottle during this time?',
    '%s W' % sf(P32, 3), ['%s W' % sf(k32 * 30 / 12, 3), '%s W' % sf(k32 * 90 / 720, 3), '%s W' % sf(k32 * 60 / 720, 3)], 'D',
    r'散失能量 $=1500\times(90-60)=45\,000$ J；平均速率 $=\dfrac{45\,000}{12\times60}=%s$ W。A：時間以分鐘計；B：誤用起始溫度 90 °C；C：誤用最後溫度 60 °C。' % sf(P32, 3),
    r'Energy lost $=1500\times(90-60)=45\,000$ J; average rate $=\dfrac{45\,000}{12\times60}=%s$ W. A: time in minutes; B: initial temperature 90 °C used wrongly; C: final temperature 60 °C used wrongly.' % sf(P32, 3)))

# R33 難
E33 = (500 - 120) * 240
Q.append(mc(3,
    r'一個 500 W 的電熱器加熱一塊金屬塊。某段時間內，金屬塊以平均 120 W 的速率把能量散失到周圍。在這段 4.0 分鐘的時間內，金屬塊的內能增加多少？',
    r'A 500 W heater heats a metal block. During a certain period, the block loses energy to the surroundings at an average rate of 120 W. By how much does the internal energy of the block increase during this period of 4.0 minutes?',
    J(E33, 3), [J(500 * 240, 3), J(120 * 240, 3), J(620 * 240, 3)], 'B',
    r'淨得到能量的速率 $=500-120=380$ W；內能增加 $=380\times240=%s$ J。A：沒有減去散失的能量；C：只計了散失的能量；D：把散失的速率加上去。' % sci(E33, 3),
    r'Net rate of gain $=500-120=380$ W; increase in internal energy $=380\times240=%s$ J. A: energy lost not subtracted; C: only the energy lost counted; D: the rate of loss added instead of subtracted.' % sci(E33, 3)))

# =====================================================================
# 熱、溫度與內能（concept）MC × 17
# =====================================================================
T = 'concept'

# C1 易
Q.append(mc(1,
    r'把一個 1000 W 的浸沒式電熱器放進一個隔熱杯內的水中，開啟 60 s。假設沒有能量散失，水的內能增加多少？',
    r'A 1000 W immersion heater is placed in the water in an insulated cup and switched on for 60 s. Assuming no energy loss, by how much does the internal energy of the water increase?',
    '60 kJ', ['1000 J', '16.7 J', '60 J'], 'C',
    r'沒有能量散失，電熱器供應的能量全部成為水的內能：$E=Pt=1000\times60=60\,000$ J $=60$ kJ。A：以為功率就是能量；B：誤用 $\dfrac{P}{t}$；D：kJ 與 J 混淆。',
    r'With no energy loss, all the energy supplied becomes internal energy of the water: $E=Pt=1000\times60=60\,000$ J $=60$ kJ. A: power taken as energy; B: $\dfrac{P}{t}$ used wrongly; D: kJ and J confused.'))

# C2 易
Q.append(mc(1,
    r'一塊 60 °C 的金屬塊 X 與一塊 20 °C 的金屬塊 Y 緊貼放在一個隔熱盒內（如圖所示）。淨能量由 X 轉移至 Y，直至',
    r'A metal block X at 60 °C and a metal block Y at 20 °C are put in contact inside an insulated box, as shown. Net energy is transferred from X to Y until',
    ('X 和 Y 的溫度相同。', 'X and Y are at the same temperature.'),
    [('X 和 Y 的內能相同。', 'X and Y have the same internal energy.'),
     ('X 的溫度降至 20 °C。', 'the temperature of X falls to 20 °C.'),
     ('Y 的溫度升至 60 °C。', 'the temperature of Y rises to 60 °C.')], 'D',
    r'熱是因溫度差而轉移的能量。當 X 和 Y 的溫度相同（達至熱平衡），便沒有淨能量轉移。最後溫度介乎 20 °C 與 60 °C 之間；內能不一定相同。',
    r'Heat is energy transferred because of a temperature difference. When X and Y reach the same temperature (thermal equilibrium), there is no net energy transfer. The final temperature lies between 20 °C and 60 °C; the internal energies need not be equal.',
    **figs(fig_blocks, '60 °C', '20 °C')))

# C3 中
Q.append(mc(2,
    r'一塊 80 °C 的金屬塊 X 與一塊 20 °C 的金屬塊 Y 緊貼放在一個隔熱盒內，如圖所示。直至達至熱平衡，X 共失去 3000 J 能量。下列哪些敘述正確？\\(1) Y 得到 3000 J 能量。\\(2) X 和 Y 的總內能不變。\\(3) X 的溫度下降必定等於 Y 的溫度上升。',
    r'A metal block X at 80 °C and a metal block Y at 20 °C are put in contact inside an insulated box, as shown. Until thermal equilibrium is reached, X loses 3000 J of energy in total. Which of the following statements are correct?\\(1) Y gains 3000 J of energy.\\(2) The total internal energy of X and Y is unchanged.\\(3) The fall in temperature of X must equal the rise in temperature of Y.',
    st('12'), [st('1'), st('123'), st('23')], 'A',
    r'盒子隔熱，沒有能量散失：X 失去的 3000 J 全部由 Y 得到，(1) 對；總內能不變，(2) 對。X 和 Y 的大小、物料可以不同，溫度改變不一定相等，(3) 錯。',
    r'The box is insulated, so no energy is lost: the 3000 J lost by X is all gained by Y, (1) is correct, and the total internal energy is unchanged, (2) is correct. X and Y may differ in size or material, so their temperature changes need not be equal: (3) is wrong.',
    **figs(fig_blocks)))

# C4 易
Q.append(mc(1,
    r'下列哪一項正確列出熱、溫度及內能的單位？',
    r'Which of the following correctly gives the units of heat, temperature and internal energy?',
    ('熱：J；溫度：°C 或 K；內能：J', 'heat: J; temperature: °C or K; internal energy: J'),
    [('熱：°C；溫度：J；內能：J', 'heat: °C; temperature: J; internal energy: J'),
     ('熱：J；溫度：°C 或 K；內能：°C', 'heat: J; temperature: °C or K; internal energy: °C'),
     ('熱：W；溫度：°C 或 K；內能：J', 'heat: W; temperature: °C or K; internal energy: J')], 'B',
    r'熱和內能都是能量，單位是 J；溫度的單位是 °C 或 K。W（J s$^{-1}$）是能量轉移速率的單位，不是熱的單位。',
    r'Heat and internal energy are both energy, measured in J; temperature is measured in °C or K. W (J s$^{-1}$) is the unit of rate of energy transfer, not of heat.'))

# C5 中
E5 = 300 * 120 * 0.85
Q.append(mc(2,
    r'一個 300 W 的電熱器放在一杯水中開啟 2.0 分鐘。它供應的能量中有 15\% 散失到周圍。水的內能增加多少？',
    r'A 300 W heater in a cup of water is switched on for 2.0 minutes. 15\% of the energy it supplies is lost to the surroundings. By how much does the internal energy of the water increase?',
    J(E5, 3), [J(300 * 120, 3), J(300 * 120 * 0.15, 3), '510 J'], 'D',
    r'供應的能量 $=300\times120=36\,000$ J；水得到 85\%%：$0.85\times36\,000=%s$ J。A：沒有減去散失的能量；B：用了散失的 15\%%；C：時間以分鐘計（$300\times2.0\times0.85$）。' % sci(E5, 3),
    r'Energy supplied $=300\times120=36\,000$ J; the water gains 85\%%: $0.85\times36\,000=%s$ J. A: the loss not subtracted; B: the 15\%% lost used; C: time in minutes ($300\times2.0\times0.85$).' % sci(E5, 3)))

# C6 中
Q.append(mc(2,
    r'一部馬達帶動一塊槳葉，在一個隔熱容器內不停攪拌水，水溫逐漸上升。下列哪些敘述正確？\\(1) 水分子的平均動能增加。\\(2) 水以熱的形式從槳葉得到能量。\\(3) 水的內能增加。',
    r'A motor drives a paddle which keeps stirring the water in an insulated container, and the water temperature rises gradually. Which of the following statements are correct?\\(1) The average kinetic energy of the water molecules increases.\\(2) The water gains energy from the paddle in the form of heat.\\(3) The internal energy of the water increases.',
    st('13'), [st('12'), st('3'), st('123')], 'A',
    r'水溫上升，分子平均動能增加，(1) 對；內能也增加，(3) 對。槳葉對水作功令內能增加，並非因溫度差而轉移能量，所以不是熱，(2) 錯。',
    r'The temperature rises, so the average KE of the molecules increases: (1) is correct; the internal energy also increases: (3) is correct. The paddle does work on the water; the energy is not transferred because of a temperature difference, so it is not heat: (2) is wrong.'))

# C7 易
Q.append(mc(1,
    r'一塊 2.0 kg 的銅塊和一塊 1.0 kg 的銅塊溫度都是 50 °C。下列哪一項正確？',
    r'A 2.0 kg copper block and a 1.0 kg copper block are both at 50 °C. Which of the following is correct?',
    ('兩塊銅內粒子的平均動能相同，但 2.0 kg 銅塊的內能較大。', 'The average KE of the particles is the same in both, but the 2.0 kg block has more internal energy.'),
    [('兩塊銅的內能相同，因為溫度相同。', 'Both blocks have the same internal energy because their temperatures are the same.'),
     ('2.0 kg 銅塊內粒子的平均動能是 1.0 kg 銅塊的兩倍。', 'The average KE of the particles in the 2.0 kg block is twice that in the 1.0 kg block.'),
     ('2.0 kg 銅塊所含的熱較多。', 'The 2.0 kg block contains more heat.')], 'B',
    r'溫度相同，粒子的平均動能相同。2.0 kg 銅塊的粒子數目多一倍，所有粒子的動能和勢能總和較大，所以內能較大。D 錯：物體不「含有」熱。',
    r'Same temperature means the same average KE of particles. The 2.0 kg block has twice as many particles, so the total KE and PE of all particles is greater: more internal energy. D is wrong: objects do not "contain" heat.'))


# C8 中：兩物體溫度曲線
fX8, fY8 = cool(80, 44, 2.0), heat(20, 44, 2.0)


def g_xy8(L):
    tl = TL(L)
    return graph(0, 14, 1, 0, 90, 10, tl[0], tl[1],
                 [(samp(fX8, 0, 14), 'thick', 'X', (1.2, fX8(1.2)), 'above right'),
                  (samp(fY8, 0, 14), 'thick', 'Y', (1.2, fY8(1.2)), 'below right')], c=0.42, xt=0, yt=1,
                 xmarks=[(1, '$t_1$'), (3, '$t_2$'), (9, '$t_3$'), (13, '$t_4$')],
                 lines=[(1, 0, 1, 90, 'gray,dashed'), (3, 0, 3, 90, 'gray,dashed'), (9, 0, 9, 90, 'gray,dashed'), (13, 0, 13, 90, 'gray,dashed')])


Q.append(mc(2,
    r'一塊熱的金屬塊 X 與一塊冷的金屬塊 Y 緊貼放在一個隔熱盒內。線圖顯示兩者的溫度 $\theta$ 隨時間 $t$ 的變化。由哪一刻起，X 與 Y 之間已大致沒有淨能量轉移？',
    r'A hot metal block X and a cold metal block Y are put in contact inside an insulated box. The graph shows how their temperatures $\theta$ vary with time $t$. From which instant onwards is there practically no net energy transfer between X and Y?',
    ('$t_3$', '$t_3$'), [('$t_1$', '$t_1$'), ('$t_2$', '$t_2$'), ('$t_4$', '$t_4$')], 'C',
    r'淨能量轉移在兩者溫度相同時停止。由線圖可見，到 $t_3$ 時兩條曲線已重合，溫度相同。$t_1$、$t_2$ 時 X 仍比 Y 熱，能量仍由 X 轉移至 Y；$t_4$ 雖然也沒有淨能量轉移，但不是開始的時刻。',
    r'Net energy transfer stops when the two temperatures are equal. The graph shows that by $t_3$ the two curves have met. At $t_1$ and $t_2$ X is still hotter than Y and energy still flows from X to Y; at $t_4$ there is also no net transfer, but it is not the instant from which this begins.',
    **figs(g_xy8)))

# C9 難
Q.append(mc(3,
    r'把一粒 60 °C 的玻璃彈珠拋進一個 15 °C 的大魚池內。魚池的水的內能遠大於彈珠的內能。下列哪些敘述正確？\\(1) 能量由彈珠轉移至池水。\\(2) 能量由池水轉移至彈珠，因為池水的內能較大。\\(3) 最後彈珠和池水的溫度都十分接近 15 °C。',
    r'A glass marble at 60 °C is dropped into a large fish pond at 15 °C. The internal energy of the pond water is much greater than that of the marble. Which of the following statements are correct?\\(1) Energy is transferred from the marble to the pond water.\\(2) Energy is transferred from the pond water to the marble because the water has more internal energy.\\(3) Finally the temperatures of the marble and the water are both very close to 15 °C.',
    st('13'), [st('1'), st('12'), st('23')], 'D',
    r'熱的轉移方向由溫度決定，不是由內能決定：能量由較熱的彈珠轉移至池水，(1) 對、(2) 錯。池水很多，得到彈珠的少量能量後溫度幾乎不變，所以最後溫度十分接近 15 °C，(3) 對。',
    r'The direction of heat flow depends on temperature, not internal energy: energy flows from the hotter marble to the water, so (1) is correct and (2) is wrong. The pond is very large, so its temperature hardly changes when it gains the small amount of energy from the marble; the final temperature is very close to 15 °C: (3) is correct.'))

# C10 中
Q.append(mc(2,
    r'一列火車由靜止加速至 100 km h$^{-1}$。車上一個密封水樽內的水溫一直保持 25 °C。在這段時間內，水的內能怎樣改變？',
    r'A train accelerates from rest to 100 km h$^{-1}$. The water in a sealed bottle on the train stays at 25 °C throughout. How does the internal energy of the water change during this time?',
    ('不變，因為水分子無規運動的能量沒有改變', 'It is unchanged, because the energy of the random motion of the water molecules does not change'),
    [('增加，因為整樽水的動能增加了', 'It increases, because the kinetic energy of the whole bottle of water increases'),
     ('增加，因為水分子的速率都增加了', 'It increases, because all the water molecules move faster'),
     ('減少，因為水的動能由內能轉化而來', 'It decreases, because the kinetic energy of the water comes from its internal energy')], 'A',
    r'內能是分子無規運動的動能及分子之間勢能的總和，不包括整個物體運動的動能。水溫不變，無規運動的平均動能不變；分子間距離不變，勢能也不變，所以內能不變。B、C：把整體的動能誤當作內能；D：火車的動能來自燃料或電能，不是水的內能。',
    r'Internal energy is the sum of the KE of the random motion of the molecules and the PE between them; it does not include the KE of the object moving as a whole. The temperature is constant, so the random KE is unchanged; the molecular separations are unchanged, so the PE is unchanged: internal energy unchanged. B, C: KE of the whole object mistaken for internal energy; D: the KE of the train comes from fuel or electrical energy, not the internal energy of the water.'))

# C11 易
Q.append(mc(1,
    r'下列哪一句正確地使用「熱」這個詞？',
    r'Which of the following sentences uses the word "heat" correctly?',
    ('暖爐的溫度比房間高，所以熱由暖爐轉移到房間的空氣。', 'The heater is hotter than the room, so heat is transferred from the heater to the air in the room.'),
    [('一壺沸水含有很多熱。', 'A pot of boiling water contains a lot of heat.'),
     ('冰塊把冷傳到汽水，所以汽水變冷。', 'The ice cube transfers coldness to the soft drink, so the drink becomes cold.'),
     ('兩塊物體的熱相同，所以它們之間沒有能量轉移。', 'The two objects have the same heat, so there is no energy transfer between them.')], 'C',
    r'熱是因溫度差而轉移的能量，只在轉移過程中出現。A：物體不「含有」熱，應說內能；B：沒有「冷」的轉移，是能量由汽水轉移到冰塊；D：應說「溫度相同」。',
    r'Heat is energy transferred because of a temperature difference; it exists only during the transfer. A: objects do not "contain" heat (internal energy is meant); B: there is no transfer of "coldness" — energy flows from the drink to the ice; D: it should be "the same temperature".'))

# C12 難：三塊金屬
Q.append(mc(3,
    r'三塊金屬 X、Y、Z 排成一行放在一個隔熱盒內，X 與 Y 緊貼，Y 與 Z 緊貼，X 與 Z 沒有接觸。開始時 X 是 70 °C，Y 和 Z 都是 30 °C。下列哪些敘述正確？\\(1) 開始的一刻，Y 與 Z 之間沒有淨能量轉移。\\(2) 一段時間後，Z 的溫度會上升。\\(3) 最後三塊金屬的溫度相同。',
    r'Three metal blocks X, Y and Z are placed in a row inside an insulated box: X touches Y and Y touches Z, but X does not touch Z. Initially X is at 70 °C, and Y and Z are both at 30 °C. Which of the following statements are correct?\\(1) At the very start, there is no net energy transfer between Y and Z.\\(2) After some time, the temperature of Z rises.\\(3) Finally all three blocks are at the same temperature.',
    st('123'), [st('23'), st('12'), st('3')], 'A',
    r'開始時 Y 和 Z 溫度相同，兩者之間沒有淨能量轉移，(1) 對。Y 從 X 得到能量後變得比 Z 熱，能量便由 Y 轉移至 Z，Z 溫度上升，(2) 對。盒子隔熱，最後三者達至熱平衡，溫度相同，(3) 對。',
    r'Initially Y and Z are at the same temperature, so there is no net transfer between them: (1) is correct. After Y gains energy from X it becomes hotter than Z, so energy then flows from Y to Z and Z warms up: (2) is correct. The box is insulated, so all three finally reach thermal equilibrium at the same temperature: (3) is correct.'))

# C13 難
E13 = 2000 * 30 * 60
Q.append(mc(3,
    r'一個 2.0 kW 的電暖爐在房間內開了 30 分鐘。在這段時間內，房間內空氣的溫度一直保持 22 °C。下列哪些敘述正確？\\(1) 電暖爐供應了 $%s$ J 能量。\\(2) 房間內空氣的內能增加了 $%s$ J。\\(3) 能量以平均約 2.0 kW 的速率由房間轉移到室外。' % (sci(E13, 2), sci(E13, 2)),
    r'A 2.0 kW heater is switched on in a room for 30 minutes. During this time, the temperature of the air in the room stays at 22 °C. Which of the following statements are correct?\\(1) The heater supplies $%s$ J of energy.\\(2) The internal energy of the air in the room increases by $%s$ J.\\(3) Energy is transferred from the room to the outside at an average rate of about 2.0 kW.' % (sci(E13, 2), sci(E13, 2)),
    st('13'), [st('12'), st('3'), st('123')], 'B',
    r'$E=Pt=2000\times1800=%s$ J，(1) 對。空氣溫度不變，內能不變，(2) 錯；供應的能量全部經牆、窗等散失到室外，平均速率約 2.0 kW，(3) 對。' % sci(E13, 2),
    r'$E=Pt=2000\times1800=%s$ J: (1) is correct. The air temperature is constant, so its internal energy is unchanged: (2) is wrong. All the energy supplied is lost through walls and windows at an average rate of about 2.0 kW: (3) is correct.' % sci(E13, 2)))

# C14 易
Q.append(mc(1,
    r'把一杯水由 20 °C 加熱至 40 °C。下列哪一項正確描述水分子的改變？',
    r'A cup of water is heated from 20 °C to 40 °C. Which of the following correctly describes the change in the water molecules?',
    ('水分子無規運動的平均動能增加', 'The average kinetic energy of the random motion of the water molecules increases'),
    [('水分子的數目增加', 'The number of water molecules increases'),
     ('每一粒水分子的動能都增加一倍', 'The kinetic energy of every water molecule is doubled'),
     ('水分子變大', 'The water molecules become larger')], 'D',
    r'溫度是分子無規運動平均動能的量度：溫度上升，平均動能增加。分子數目和大小不變；溫度由 20 °C 升至 40 °C 也不表示動能加倍，而且各分子的動能不同。',
    r'Temperature is a measure of the average KE of the random motion of the molecules: a rise in temperature means a larger average KE. The number and size of molecules are unchanged; a rise from 20 °C to 40 °C does not mean the KE doubles, and different molecules have different KE.'))

# C15 中
Q.append(mc(2,
    r'一煲水正在 100 °C 下沸騰，爐火繼續加熱。在沸騰期間，煲內的水（未變成水汽的部分）分子的平均動能和正在變成水汽的那部分水的內能怎樣改變？',
    r'A pot of water is boiling at 100 °C and the stove keeps heating it. During boiling, how do the average kinetic energy of the molecules of the water in the pot (still liquid) and the internal energy of the portion of water turning into steam change?',
    ('平均動能：不變；內能：增加', 'average KE: unchanged; internal energy: increases'),
    [('平均動能：增加；內能：增加', 'average KE: increases; internal energy: increases'),
     ('平均動能：不變；內能：不變', 'average KE: unchanged; internal energy: unchanged'),
     ('平均動能：增加；內能：不變', 'average KE: increases; internal energy: unchanged')], 'C',
    r'沸騰時溫度保持 100 °C，分子平均動能不變。變成水汽的水分子要克服分子間的吸引力，分子間距離增大，勢能增加，所以那部分水的內能增加。',
    r'During boiling the temperature stays at 100 °C, so the average KE is unchanged. Molecules turning into steam overcome the intermolecular attraction and move far apart, so their PE increases: the internal energy of that portion increases.'))

# C16 易
Q.append(mc(1,
    r'一杯熱茶和一個冷杯碟緊貼放在一起，最後達至熱平衡。在熱平衡時，下列哪一項正確？',
    r'A cup of hot tea and a cold saucer are in contact and finally reach thermal equilibrium. At thermal equilibrium, which of the following is correct?',
    ('茶和杯碟的溫度相同，兩者之間沒有淨能量轉移', 'The tea and the saucer are at the same temperature and there is no net energy transfer between them'),
    [('茶和杯碟的內能相同', 'The tea and the saucer have the same internal energy'),
     ('茶的分子停止運動', 'The molecules of the tea stop moving'),
     ('能量仍淨由茶轉移至杯碟', 'There is still a net energy transfer from the tea to the saucer')], 'B',
    r'熱平衡即兩者溫度相同，沒有淨能量轉移。內能還與質量及物料有關，不一定相同；分子一直在運動。',
    r'Thermal equilibrium means equal temperatures and no net energy transfer. Internal energy also depends on mass and material, so it need not be equal; molecules are always moving.'))

# C17 中
E17a, E17b = 800 * 5 * 60, 1200 * 3 * 60
Q.append(mc(2,
    r'兩個相同的隔熱水壺盛有相同質量的水。800 W 的電熱器 P 在第一個壺內開 5.0 分鐘；1.2 kW 的電熱器 Q 在第二個壺內開 3.0 分鐘。假設沒有能量散失，下列哪一項正確？',
    r'Two identical insulated flasks contain equal masses of water. An 800 W heater P is switched on in the first flask for 5.0 minutes; a 1.2 kW heater Q is switched on in the second for 3.0 minutes. Assuming no energy loss, which of the following is correct?',
    ('P 使水的內能增加較多，多 %s kJ' % sf((E17a - E17b) / 1000, 2), 'P increases the internal energy of the water more, by %s kJ' % sf((E17a - E17b) / 1000, 2)),
    [('Q 使水的內能增加較多，因為 Q 的功率較大', 'Q increases the internal energy more, because Q has a higher power'),
     ('兩者使水的內能增加相同', 'Both increase the internal energy by the same amount'),
     ('Q 使水的內能增加較多，多 %s kJ' % sf((E17a - E17b) / 1000, 2), 'Q increases the internal energy more, by %s kJ' % sf((E17a - E17b) / 1000, 2))], 'C',
    r'$E_P=800\times300=%s$ J，$E_Q=1200\times180=%s$ J。P 多 $%s$ J，即 %s kJ。功率較大不一定供應較多能量，還要看時間。' % (sci(E17a, 3), sci(E17b, 3), sci(E17a - E17b, 2), sf((E17a - E17b) / 1000, 2)),
    r'$E_P=800\times300=%s$ J, $E_Q=1200\times180=%s$ J. P supplies $%s$ J, i.e. %s kJ, more. A higher power does not necessarily supply more energy; the time also matters.' % (sci(E17a, 3), sci(E17b, 3), sci(E17a - E17b, 2), sf((E17a - E17b) / 1000, 2))))

# =====================================================================
# 傳熱率與能量計算（rate）SQ × 20
# =====================================================================
T = 'rate'

# SQ R1 中：冷卻曲線
t55 = 12 * math.log(2)
th10 = fc1(10)
r10a = (85 - round(th10)) / 10
Q.append(sq(2,
    r'一杯熱水放在桌上冷卻。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。',
    r'A cup of hot water is left on a table to cool. The graph shows how the water temperature $\theta$ varies with time $t$.',
    [P(1, 1, r'寫出水的起始溫度及室溫。', r'Write down the initial temperature of the water and the room temperature.',
       r'起始溫度 85 °C，室溫 25 °C \quad 1', r'Initial temperature 85 °C; room temperature 25 °C \quad 1', '1'),
     P(1, 1, r'水溫由 85 °C 降至 55 °C 需時多久？', r'How long does it take for the water to cool from 85 °C to 55 °C?',
       r'約 %d min（接受 7 min 至 10 min） \quad 1' % round(t55), r'About %d min (accept 7 min to 10 min) \quad 1' % round(t55), '1'),
     P(2, 3, r'求首 10 分鐘內水溫下降的平均速率。', r'Find the average rate of fall of the water temperature in the first 10 minutes.',
       r'$t=10$ min 時 $\theta\approx%d$ °C；平均速率 $=\dfrac{85-%d}{10}$ \quad 1M\\$\approx%s$ °C min$^{-1}$（接受 3.2 至 3.6） \quad 1A' % (round(th10), round(th10), sf(r10a, 2)),
       r'At $t=10$ min, $\theta\approx%d$ °C; average rate $=\dfrac{85-%d}{10}$ \quad 1M\\$\approx%s$ °C min$^{-1}$ (accept 3.2 to 3.6) \quad 1A' % (round(th10), round(th10), sf(r10a, 2)), '1M+1A'),
     P(2, 3, r'解釋為何曲線愈來愈平。', r'Explain why the curve becomes less and less steep.',
       r'水溫下降，水與周圍的溫度差減小 \quad 1\\散失能量的速率減小，所以水溫下降得愈來愈慢 \quad 1',
       r'As the water cools, the temperature difference between the water and the surroundings decreases \quad 1\\so energy is lost at a lower rate and the temperature falls more and more slowly \quad 1', '1+1')],
    **figs(g_cool1, pts=False)))

# SQ R2 中：發泡膠杯與金屬杯數據表
tt2 = [0, 2, 4, 6, 8, 10]
X2 = [round(20 + 60 * math.exp(-t / 110), 1) for t in tt2]
Y2 = [round(20 + 60 * math.exp(-t / 14), 1) for t in tt2]
rX2, rY2 = (X2[0] - X2[2]) / 4, (Y2[0] - Y2[2]) / 4


def t_r2(L):
    h = ('時間 / min', '杯 X 的水溫 / °C', '杯 Y 的水溫 / °C') if L == 'zh' else ('time / min', 'water in X / °C', 'water in Y / °C')
    return table([[h[0]] + ['%d' % t for t in tt2], [h[1]] + ['%.1f' % v for v in X2], [h[2]] + ['%.1f' % v for v in Y2]],
                 [3.3] + [1.05] * 6)


Q.append(sq(2,
    r'一名學生把相同質量的 80 °C 熱水分別倒進一個發泡膠杯 X 及一個大小相同的金屬杯 Y，每 2 分鐘記錄一次水溫，結果如下表。',
    r'A student pours equal masses of hot water at 80 °C into a polystyrene cup X and a metal cup Y of the same size, and records the water temperatures every 2 minutes, as shown in the table.',
    [P(1, 1, r'哪一杯的水冷卻得較快？', r'In which cup does the water cool faster?',
       r'Y \quad 1', r'Y \quad 1', '1'),
     P(2, 3, r'分別求首 4 分鐘內兩杯水溫下降的平均速率。', r'Find the average rate of fall of temperature of the water in each cup in the first 4 minutes.',
       r'X：$\dfrac{%.1f-%.1f}{4}=%s$ °C min$^{-1}$ \quad 1\\Y：$\dfrac{%.1f-%.1f}{4}=%s$ °C min$^{-1}$ \quad 1' % (X2[0], X2[2], sf(rX2, 2), Y2[0], Y2[2], sf(rY2, 2)),
       r'X: $\dfrac{%.1f-%.1f}{4}=%s$ °C min$^{-1}$ \quad 1\\Y: $\dfrac{%.1f-%.1f}{4}=%s$ °C min$^{-1}$ \quad 1' % (X2[0], X2[2], sf(rX2, 2), Y2[0], Y2[2], sf(rY2, 2)), '1+1'),
     P(2, 3, r'解釋為何兩杯水冷卻的快慢不同。', r'Explain why the water in the two cups cools at different rates.',
       r'金屬是熱的良導體，能量很快經杯壁傳導到外面 \quad 1\\發泡膠內困着空氣，是熱的不良導體，經杯壁傳導的能量較少 \quad 1',
       r'Metal is a good conductor of heat, so energy is conducted quickly through the wall of Y \quad 1\\Polystyrene traps air and is a poor conductor, so less energy is conducted through the wall of X \quad 1', '1+1'),
     P(2, 2, r'寫出這實驗中要保持相同的兩個因素（熱水的質量及起始溫度除外）。', r'State two factors, other than the mass and initial temperature of the water, that should be kept the same in this experiment.',
       r'任何兩項：杯的大小及形狀／杯壁厚度；是否加蓋；放置的位置及室溫；量度的時間 \quad 1+1',
       r'Any two: size and shape of the cups / wall thickness; whether a lid is used; position and room temperature; times of measurement \quad 1+1', '1+1')],
    **figs(t_r2)))

# SQ R3 中：魚缸
E3d = 60 * 86400
Q.append(sq(2,
    r'一個魚缸內裝有一個 60 W 的電熱器，電熱器一直開着。一段長時間後，水溫保持在 27 °C，比室溫高。',
    r'A 60 W heater in a fish tank is kept switched on. After a long time, the water temperature stays at 27 °C, which is above room temperature.',
    [P(2, 2, r'此時魚缸散失能量的速率是多少？解釋你的答案。', r'What is the rate of energy loss of the tank at this time? Explain your answer.',
       r'60 W \quad 1\\水溫不變，即內能不變，得到能量的速率等於散失能量的速率 \quad 1',
       r'60 W \quad 1\\The temperature is constant, so the internal energy is constant: rate of gain equals rate of loss \quad 1', '1+1'),
     P(2, 2, r'求電熱器一天（24 小時）供應的能量。', r'Find the energy supplied by the heater in one day (24 hours).',
       r'$E=60\times24\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E3d, 3), r'$E=60\times24\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E3d, 3), '1M+1A'),
     P(2, 3, r'建議一個方法，令電熱器只需較低功率便可把水溫保持在 27 °C，並加以解釋。', r'Suggest one way so that a lower heater power is enough to keep the water at 27 °C, and explain.',
       r'例如：在魚缸背面及側面貼上隔熱物料（如發泡膠）／加蓋 \quad 1\\減少經缸壁傳導（或經水面對流及蒸發）散失能量的速率，所以較低的功率已足以補償散失 \quad 1',
       r'e.g. stick insulating material (such as polystyrene) on the back and sides / cover the tank with a lid \quad 1\\This reduces the rate of energy loss by conduction through the walls (or convection and evaporation at the surface), so a lower power can balance the loss \quad 1', '1+1')]))

# SQ R4 難：切線
tau4, t4p = 10.0, 5.0
th4p = 20 + (76 - 20) / 1.5
th40 = 20 + (th4p - 20) * math.exp(t4p / tau4)
f4 = cool(th40, 20, tau4)
assert abs(f4(5) - th4p) < 1e-9
r4 = (76 - 20) / 15
k4 = 2520
P4 = k4 * r4 / 60


def g_tan4(L):
    return graph(0, 40, 2, 20, 84, 4, *TL(L), [(samp(f4, 0, 40), 'thick', None, None, None)], c=0.34, xt=5, yt=2,
                 lines=[(0, 76, 15, 20, 'thick,dashed')], dots=[(5, th4p, 'P', 'above right'), (0, 76, None, None), (15, 20, None, None)])


Q.append(sq(3,
    r'一燒杯熱水在房間內冷卻。水溫每下降 1 °C，水便放出 2520 J 能量。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化，虛線是曲線在 P 點（$t=5$ min）的切線。',
    r'A beaker of hot water cools in a room. The water releases 2520 J of energy for every 1 °C fall in temperature. The graph shows how the water temperature $\theta$ varies with time $t$. The dashed line is the tangent to the curve at P ($t=5$ min).',
    [P(2, 3, r'利用切線求 P 點時水溫下降的速率。', r'Use the tangent to find the rate of fall of the water temperature at P.',
       r'切線經過 (0 min, 76 °C) 及 (15 min, 20 °C)；斜率 $=\dfrac{76-20}{15-0}$ \quad 1M\\$=%s$ °C min$^{-1}$（接受 3.5 至 3.9） \quad 1A' % sf(r4, 3),
       r'The tangent passes through (0 min, 76 °C) and (15 min, 20 °C); slope $=\dfrac{76-20}{15-0}$ \quad 1M\\$=%s$ °C min$^{-1}$ (accept 3.5 to 3.9) \quad 1A' % sf(r4, 3), '1M+1A'),
     P(2, 3, r'求 P 點時水散失能量的速率。', r'Find the rate of energy loss of the water at P.',
       r'$\dfrac{2520\times%s}{60}$ \quad 1M\\$\approx%s$ W \quad 1A' % (sf(r4, 3), sf(P4, 3)),
       r'$\dfrac{2520\times%s}{60}$ \quad 1M\\$\approx%s$ W \quad 1A' % (sf(r4, 3), sf(P4, 3)), '1M+1A'),
     P(2, 3, r'在 $t=20$ min 時，水散失能量的速率比 P 點時高還是低？解釋你的答案。', r'At $t=20$ min, is the rate of energy loss higher or lower than at P? Explain your answer.',
       r'較低 \quad 1\\水溫較低，與周圍的溫度差較小（曲線在該處較平） \quad 1',
       r'Lower \quad 1\\The water is cooler, so the temperature difference with the surroundings is smaller (the curve is less steep there) \quad 1', '1+1')],
    **figs(g_tan4)))

# SQ R5 易：雙層玻璃
E5a = 450 * 3600
E5b = (450 - 180) * 10 * 3600
Q.append(sq(1,
    r'冬天，一扇單層玻璃窗以 450 W 的速率散失能量。若換上同樣大小的雙層玻璃窗（兩塊玻璃之間有一層密封的空氣），散失能量的速率會降至 180 W。',
    r'In winter, a single-glazed window loses energy at a rate of 450 W. If it is replaced by a double-glazed window of the same size (with a sealed layer of air between two panes of glass), the rate of energy loss falls to 180 W.',
    [P(2, 2, r'求 1.0 小時內經單層玻璃窗散失的能量。', r'Find the energy lost through the single-glazed window in 1.0 hour.',
       r'$E=450\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E5a, 3), r'$E=450\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E5a, 3), '1M+1A'),
     P(2, 2, r'換窗後，10 小時內可節省多少能量？', r'How much energy is saved in 10 hours after the window is replaced?',
       r'$(450-180)\times10\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E5b, 3), r'$(450-180)\times10\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E5b, 3), '1M+1A'),
     P(2, 3, r'解釋為何雙層玻璃窗可減少散失能量。', r'Explain why a double-glazed window reduces energy loss.',
       r'空氣是熱的不良導體，經空氣層傳導的能量很少 \quad 1\\空氣層很薄而且密封，不能形成對流 \quad 1',
       r'Air is a poor conductor of heat, so little energy is conducted across the air layer \quad 1\\The air layer is thin and sealed, so convection cannot occur \quad 1', '1+1')]))

# SQ R6 中：太陽能熱水器
P6 = 700 * 3.0 * 0.40
E6 = P6 * 5 * 3600
Q.append(sq(2,
    r'在晴天，每 1 m$^2$ 的太陽能集熱板每秒接收 700 J 太陽輻射能量。一塊集熱板的面積為 3.0 m$^2$，它把所接收能量的 40\% 傳給板內流動的水。',
    r'On a sunny day, every 1 m$^2$ of a solar collector panel receives 700 J of solar radiant energy per second. A panel has an area of 3.0 m$^2$ and transfers 40\% of the energy it receives to the water flowing in it.',
    [P(2, 2, r'求能量傳給水的速率。', r'Find the rate at which energy is transferred to the water.',
       r'$700\times3.0\times0.40$ \quad 1M\\$=%s$ W \quad 1A' % sf(P6, 3), r'$700\times3.0\times0.40$ \quad 1M\\$=%s$ W \quad 1A' % sf(P6, 3), '1M+1A'),
     P(2, 2, r'求 5.0 小時內水得到的能量。', r'Find the energy gained by the water in 5.0 hours.',
       r'$%s\times5.0\times3600$ \quad 1M\\$=%s$ J \quad 1A' % (sf(P6, 3), sci(E6, 3)), r'$%s\times5.0\times3600$ \quad 1M\\$=%s$ J \quad 1A' % (sf(P6, 3), sci(E6, 3)), '1M+1A'),
     P(1, 2, r'解釋為何集熱板塗上啞黑色。', r'Explain why the collector panel is painted matt black.',
       r'啞黑色表面是良好的輻射吸收體，能吸收較多太陽輻射 \quad 1', r'A matt black surface is a good absorber of radiation, so it absorbs more solar radiation \quad 1', '1'),
     P(1, 2, r'集熱板背面鋪有一層隔熱物料。說明它的作用。', r'There is a layer of insulating material behind the panel. State its function.',
       r'減少能量經集熱板背面以傳導散失 \quad 1', r'It reduces energy loss by conduction through the back of the panel \quad 1', '1')]))

# SQ R7 中：暗黑罐與光亮罐
fB7, fS7 = cool(95, 25, 12), cool(95, 25, 22)
d7 = round(fS7(20)) - round(fB7(20))


def g_bs7(L):
    return graph(0, 60, 5, 20, 100, 5, *TL(L), [(samp(fB7, 0, 60), 'thick', 'M', (8, fB7(8)), 'below left'),
                                                (samp(fS7, 0, 60), 'thick', 'N', (25, fS7(25)), 'above right')], c=0.36, xt=2, yt=2)


Q.append(sq(2,
    r'兩個相同的金屬罐 X 和 Y 盛有相同質量的 95 °C 熱水，加上蓋，並排放在木板上。X 的外表面是啞黑色，Y 的外表面是光亮的銀色，如圖所示。',
    r'Two identical metal cans X and Y contain equal masses of hot water at 95 °C. They are covered with lids and placed side by side on a wooden board. The outer surface of X is matt black and that of Y is shiny silver, as shown.',
    [dict(P(1, 1, r'線圖顯示兩罐水溫 $\theta$ 隨時間 $t$ 的變化。哪一條曲線屬於罐 X？', r'The graph shows how the water temperature $\theta$ in each can varies with time $t$. Which curve belongs to can X?',
            r'M \quad 1', r'M \quad 1', '1'), **figs(g_bs7)),
     P(2, 3, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'啞黑色表面是較好的輻射發射體 \quad 1\\X 散失能量較快，水溫下降較快，曲線較陡 \quad 1',
       r'A matt black surface is a better emitter of radiation \quad 1\\X loses energy faster, so its temperature falls faster and its curve is steeper \quad 1', '1+1'),
     P(1, 2, r'由線圖求 $t=20$ min 時兩罐水的溫度差。', r'From the graph, find the temperature difference between the water in the two cans at $t=20$ min.',
       r'約 $%d-%d=%d$ °C（接受 %d °C 至 %d °C） \quad 1' % (round(fS7(20)), round(fB7(20)), d7, d7 - 2, d7 + 2),
       r'About $%d-%d=%d$ °C (accept %d °C to %d °C) \quad 1' % (round(fS7(20)), round(fB7(20)), d7, d7 - 2, d7 + 2), '1'),
     P(1, 2, r'為何兩條曲線最後都趨向同一溫度？', r'Why do both curves finally approach the same temperature?',
       r'兩罐水最後都冷卻至室溫（約 25 °C），與周圍沒有溫度差，不再有淨能量轉移 \quad 1',
       r'Both cool to room temperature (about 25 °C); with no temperature difference there is no further net energy transfer \quad 1', '1')],
    **figs(fig_cans, [('X', 'black'), ('Y', 'shiny')])))

# SQ R8 難：加熱至穩定
P8, thr8, thf8, C8 = 150, 20, 70, 2000
k8 = P8 / (thf8 - thr8)
tau8 = C8 / k8 / 60
f8 = heat(20, 70, tau8)
L45 = k8 * (45 - 20)
rise45 = (P8 - L45) / C8 * 60


def g_h8(L):
    return graph(0, 60, 5, 0, 80, 5, *TL(L), [(samp(f8, 0, 60), 'thick', None, None, None)], c=0.36, xt=2, yt=2)


Q.append(sq(3,
    r'一個 150 W 的浸沒式電熱器放在一燒杯 20 °C 的水中，一直開着（如圖所示）。室溫為 20 °C。水溫最後保持在 70 °C。假設水散失能量的速率與水和室溫的溫度差成正比；水溫每上升 1 °C 需要 2000 J 能量。',
    r'A 150 W immersion heater is placed in a beaker of water at 20 °C and kept switched on (see the figure). The room temperature is 20 °C. Finally the water temperature stays at 70 °C. Assume that the rate of energy loss of the water is directly proportional to the temperature difference between the water and the room, and that 2000 J of energy is needed for each 1 °C rise in water temperature.',
    [dict(P(2, 3, r'線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。解釋為何水溫最後保持不變。', r'The graph shows how the water temperature $\theta$ varies with time $t$. Explain why the temperature finally stays constant.',
            r'水溫上升，與室溫的溫度差增大，散失能量的速率增加 \quad 1\\到 70 °C 時散失速率等於電熱器的功率 150 W，水的內能不再增加 \quad 1',
            r'As the water warms up, the temperature difference with the room increases, so the rate of energy loss increases \quad 1\\At 70 °C the rate of loss equals the heater power of 150 W, so the internal energy stops increasing \quad 1', '1+1'), **figs(g_h8)),
     P(2, 3, r'求水溫為 45 °C 時，水散失能量的速率。', r'Find the rate of energy loss of the water when its temperature is 45 °C.',
       r'$150\times\dfrac{45-20}{70-20}$ \quad 1M\\$=%s$ W \quad 1A' % sf(L45, 2), r'$150\times\dfrac{45-20}{70-20}$ \quad 1M\\$=%s$ W \quad 1A' % sf(L45, 2), '1M+1A'),
     P(2, 3, r'由此求水溫為 45 °C 時水溫上升的速率，以 °C min$^{-1}$ 表示。', r'Hence find the rate of rise of the water temperature at 45 °C, in °C min$^{-1}$.',
       r'淨得到能量的速率 $=150-%s=%s$ W \quad 1M\\上升速率 $=\dfrac{%s\times60}{2000}=%s$ °C min$^{-1}$ \quad 1A' % (sf(L45, 2), sf(P8 - L45, 2), sf(P8 - L45, 2), sf(rise45, 3)),
       r'Net rate of gain $=150-%s=%s$ W \quad 1M\\Rate of rise $=\dfrac{%s\times60}{2000}=%s$ °C min$^{-1}$ \quad 1A' % (sf(L45, 2), sf(P8 - L45, 2), sf(P8 - L45, 2), sf(rise45, 3)), '1M+1A')],
    **figs(fig_heater)))

# SQ R9 難：人體散熱表
sh9 = {'cd': 3, 'cv': 32, 'rd': 55, 'ev': 10}
assert sum(sh9.values()) == 100
P9 = 120
Prad9 = P9 * sh9['rd'] / 100
E9 = Prad9 * 2 * 3600


def t_r9(L):
    h = (('散失方式', '傳導', '對流', '輻射', '蒸發'), '所佔百分率') if L == 'zh' else (('process', 'conduction', 'convection', 'radiation', 'evaporation'), 'percentage')
    w = [2.4, 1.7, 1.7, 1.7, 1.8] if L == 'zh' else [2.4, 2.4, 2.4, 2.2, 2.5]
    return table([list(h[0]), [h[1]] + [r'%d\%%' % sh9[k] for k in ('cd', 'cv', 'rd', 'ev')]], w)


Q.append(sq(3,
    r'一名靜坐在室內的人以 120 W 的總速率散失能量。下表列出各種散失方式所佔的百分率。',
    r'A person sitting indoors loses energy at a total rate of 120 W. The table shows the percentage of the energy lost by each process.',
    [P(2, 3, r'求在 2.0 小時內以輻射方式散失的能量。', r'Find the energy lost by radiation in 2.0 hours.',
       r'輻射散失速率 $=120\times55\%%=%s$ W \quad 1M\\$E=%s\times2.0\times3600=%s$ J \quad 1A' % (sf(Prad9, 2), sf(Prad9, 2), sci(E9, 3)),
       r'Rate of loss by radiation $=120\times55\%%=%s$ W \quad 1M\\$E=%s\times2.0\times3600=%s$ J \quad 1A' % (sf(Prad9, 2), sf(Prad9, 2), sci(E9, 3)), '1M+1A'),
     P(2, 3, r'若這人走到有大風的戶外，哪一種散失方式所佔的百分率會明顯增加？解釋你的答案。', r'If the person goes outdoors on a windy day, which process would take up a clearly larger percentage? Explain your answer.',
       r'對流 \quad 1\\風不斷把皮膚旁被加熱的空氣帶走，換上冷空氣，皮膚與空氣的溫度差保持較大，以對流散失能量的速率增加 \quad 1',
       r'Convection \quad 1\\The wind keeps carrying away the warmed air next to the skin and replacing it with cold air, keeping a large temperature difference, so the rate of loss by convection increases \quad 1', '1+1'),
     P(2, 3, r'在戶外，這人散失能量的總速率增至 150 W，但他的身體只以 120 W 的速率產生能量。他的體溫會怎樣？解釋你的答案。', r'Outdoors, his total rate of energy loss rises to 150 W, but his body produces energy at only 120 W. What happens to his body temperature? Explain your answer.',
       r'體溫會下降 \quad 1\\散失能量的速率大於產生能量的速率，身體的內能減少 \quad 1',
       r'His body temperature falls \quad 1\\Energy is lost faster than it is produced, so the internal energy of the body decreases \quad 1', '1+1')],
    **figs(t_r9)))

# SQ R10 易：兩個保溫瓶
Pv = [90, 86, 82, 79]
Qv = [90, 78, 68, 59]
rQ10 = (Qv[0] - Qv[3]) / 3


def t_r10(L):
    h = ('時間 / h', '瓶 P 內湯的溫度 / °C', '瓶 Q 內湯的溫度 / °C') if L == 'zh' else ('time / h', 'soup in P / °C', 'soup in Q / °C')
    return table([[h[0], '0', '1', '2', '3'], [h[1]] + ['%d' % v for v in Pv], [h[2]] + ['%d' % v for v in Qv]], [3.9, 1.1, 1.1, 1.1, 1.1])


Q.append(sq(1,
    r'兩個保溫瓶 P 和 Q 盛有相同質量的 90 °C 熱湯，放在同一房間。下表記錄了湯在 3 小時內的溫度。',
    r'Two vacuum flasks P and Q contain equal masses of hot soup at 90 °C and are put in the same room. The table records the temperature of the soup over 3 hours.',
    [P(1, 1, r'哪一個保溫瓶的保溫效果較好？', r'Which flask keeps the soup hot better?',
       r'P \quad 1', r'P \quad 1', '1'),
     P(2, 2, r'求在 3 小時內瓶 Q 內湯溫下降的平均速率，以 °C h$^{-1}$ 表示。', r'Find the average rate of fall of temperature of the soup in Q over the 3 hours, in °C h$^{-1}$.',
       r'$\dfrac{90-59}{3}$ \quad 1M\\$=%s$ °C h$^{-1}$ \quad 1A' % sf(rQ10, 3), r'$\dfrac{90-59}{3}$ \quad 1M\\$=%s$ °C h$^{-1}$ \quad 1A' % sf(rQ10, 3), '1M+1A'),
     P(1, 2, r'瓶 Q 每小時的溫度下降愈來愈少。解釋原因。', r'The hourly temperature fall of the soup in Q becomes smaller and smaller. Explain why.',
       r'湯溫下降，與房間的溫度差減小，散失能量的速率減小 \quad 1', r'As the soup cools, the temperature difference with the room decreases, so the rate of energy loss decreases \quad 1', '1'),
     P(1, 2, r'兩個保溫瓶的外形相同。寫出瓶 Q 保溫效果較差的一個可能原因。', r'The two flasks look the same. Suggest one possible reason why Q keeps the soup hot less well.',
       r'例如：Q 的瓶塞沒有塞緊／Q 的雙層壁之間不是真空（有漏氣）／Q 的鍍銀層剝落 \quad 1',
       r'e.g. the stopper of Q is not tight / the space between the double walls of Q is not a vacuum (leaking) / the silvering of Q has come off \quad 1', '1')],
    **figs(t_r10)))

# SQ R11 中：有風扇與沒有風扇
fA11, fF11 = cool(80, 20, 15), cool(80, 20, 7)
a11, b11 = round(fA11(10)), round(fF11(10))
dE11 = 3150 * (a11 - b11)


def g_fan11(L):
    return graph(0, 30, 2, 20, 80, 5, *TL(L), [(samp(fA11, 0, 30), 'thick', 'A', (14, fA11(14)), 'above right'),
                                               (samp(fF11, 0, 30), 'thick', 'B', (4, fF11(4)), 'below left')], c=0.4, xt=5, yt=2)


Q.append(sq(2,
    r'兩個相同的燒杯盛有相同質量的 80 °C 熱水，放在同一房間。其中一杯旁邊有一部風扇向它吹風。線圖顯示兩杯水溫 $\theta$ 隨時間 $t$ 的變化。水溫每下降 1 °C，水便放出 3150 J 能量。',
    r'Two identical beakers contain equal masses of hot water at 80 °C in the same room. A fan blows air at one of them. The graph shows how the water temperature $\theta$ in each beaker varies with time $t$. The water releases 3150 J of energy for every 1 °C fall in temperature.',
    [P(2, 3, r'哪一條曲線屬於有風扇吹風的燒杯？解釋你的答案。', r'Which curve belongs to the beaker with the fan blowing at it? Explain your answer.',
       r'B \quad 1\\風扇把燒杯旁被加熱的空氣不斷吹走，換上冷空氣，以對流散失能量較快 \quad 1',
       r'B \quad 1\\The fan keeps blowing away the warmed air next to the beaker and replacing it with cool air, so energy is lost faster by convection \quad 1', '1+1'),
     P(3, 4, r'由線圖讀出 $t=10$ min 時兩杯的水溫，從而求在首 10 分鐘內有風扇的一杯比另一杯多散失的能量。', r'Read from the graph the water temperatures of the two beakers at $t=10$ min. Hence find how much more energy is lost by the beaker with the fan in the first 10 minutes.',
       r'A：約 %d °C；B：約 %d °C \quad 1\\多散失的能量 $=3150\times(%d-%d)$ \quad 1M\\$\approx%s$ J（接受 $4.7\times10^{4}$ 至 $6.0\times10^{4}$ J） \quad 1A' % (a11, b11, a11, b11, sci(dE11, 2)),
       r'A: about %d °C; B: about %d °C \quad 1\\Extra energy lost $=3150\times(%d-%d)$ \quad 1M\\$\approx%s$ J (accept $4.7\times10^{4}$ to $6.0\times10^{4}$ J) \quad 1A' % (a11, b11, a11, b11, sci(dE11, 2)), '1+1M+1A')],
    **figs(g_fan11)))

# SQ R12 中：水管隔熱
Lp = 15
Pu, Pi = 40 * Lp, 12 * Lp
E12 = (Pu - Pi) * 86400


def t_r12(L):
    h = ('水管', '每 1 m 水管散失能量的速率 / W') if L == 'zh' else ('pipe', 'rate of energy loss per metre / W')
    r = ('沒有包隔熱物料', '包上發泡膠') if L == 'zh' else ('uninsulated', 'lagged with foam')
    return table([[h[0], h[1]], [r[0], '40'], [r[1], '12']], [3.6, 6.2])


Q.append(sq(2,
    r'一條 15 m 長的熱水管穿過一個寒冷的貨倉。下表顯示水管包上發泡膠前後每 1 m 水管散失能量的速率。',
    r'A 15 m long hot-water pipe runs through a cold warehouse. The table shows the rate of energy loss per metre of the pipe before and after it is lagged with foam.',
    [P(2, 2, r'分別求包上發泡膠前後整條水管散失能量的速率。', r'Find the rate of energy loss of the whole pipe before and after lagging.',
       r'前：$40\times15=%d$ W \quad 1\\後：$12\times15=%d$ W \quad 1' % (Pu, Pi), r'Before: $40\times15=%d$ W \quad 1\\After: $12\times15=%d$ W \quad 1' % (Pu, Pi), '1+1'),
     P(2, 2, r'求包上發泡膠後，一天（24 小時）可節省多少能量。', r'Find the energy saved in one day (24 hours) after lagging.',
       r'$(%d-%d)\times24\times3600$ \quad 1M\\$=%s$ J \quad 1A' % (Pu, Pi, sci(E12, 3)), r'$(%d-%d)\times24\times3600$ \quad 1M\\$=%s$ J \quad 1A' % (Pu, Pi, sci(E12, 3)), '1M+1A'),
     P(2, 3, r'解釋發泡膠如何減少水管散失能量。', r'Explain how the foam reduces the energy loss from the pipe.',
       r'發泡膠內有很多困住的小氣泡，空氣是熱的不良導體，減少傳導 \quad 1\\空氣被困住不能流動，減少對流 \quad 1',
       r'Foam contains many small trapped air bubbles; air is a poor conductor, so conduction is reduced \quad 1\\The trapped air cannot move, so convection is reduced \quad 1', '1+1')],
    **figs(t_r12)))

# SQ R13 中：雪櫃
E13d = 35 * 86400
P13b = 35 * (33 - 4) / (23 - 4)
Q.append(sq(2,
    r'一部雪櫃內的溫度保持在 4 °C。室溫為 23 °C 時，能量以 35 W 的速率經櫃壁傳入雪櫃。假設能量傳入的速率與室內外的溫度差成正比。',
    r'The inside of a refrigerator is kept at 4 °C. When the room temperature is 23 °C, energy flows into the refrigerator through its walls at a rate of 35 W. Assume that this rate is directly proportional to the temperature difference between the room and the inside.',
    [P(2, 2, r'求一天（24 小時）內經櫃壁傳入雪櫃的能量。', r'Find the energy that flows into the refrigerator through its walls in one day (24 hours).',
       r'$35\times24\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E13d, 3), r'$35\times24\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E13d, 3), '1M+1A'),
     P(2, 3, r'在夏天，室溫升至 33 °C。求此時能量經櫃壁傳入的速率。', r'In summer the room temperature rises to 33 °C. Find the rate at which energy now flows in through the walls.',
       r'$35\times\dfrac{33-4}{23-4}$ \quad 1M\\$=%s$ W \quad 1A' % sf(P13b, 3), r'$35\times\dfrac{33-4}{23-4}$ \quad 1M\\$=%s$ W \quad 1A' % sf(P13b, 3), '1M+1A'),
     P(2, 3, r'雪櫃的櫃壁中間填有發泡膠。若改用較薄的發泡膠，雪櫃要把能量排出的速率會怎樣？解釋你的答案。', r'The walls of the refrigerator are filled with foam. If thinner foam were used, how would the rate at which the refrigerator must remove energy change? Explain your answer.',
       r'會增加 \quad 1\\發泡膠較薄，能量經櫃壁傳導入雪櫃的速率較高，要以相同速率排出能量才能保持 4 °C \quad 1',
       r'It would increase \quad 1\\With thinner foam, energy is conducted in through the walls at a higher rate, and energy must be removed at the same rate to keep the inside at 4 °C \quad 1', '1+1')]))

# SQ R14 中：設計實驗
Q.append(sq(2,
    r'一名學生想比較羊毛布和棉布的隔熱能力。他有兩個相同的燒杯、熱水、兩支溫度計、量筒、秒錶，以及大小相同、厚度相同的羊毛布和棉布各一塊。',
    r'A student wants to compare the insulating ability of wool cloth and cotton cloth. He has two identical beakers, hot water, two thermometers, a measuring cylinder, a stop-watch, and one piece each of wool and cotton cloth of the same size and thickness.',
    [P(3, 5, r'描述他應怎樣進行實驗。', r'Describe how he should carry out the experiment.',
       r'分別用羊毛布和棉布包住兩個燒杯 \quad 1\\用量筒把相同體積、相同起始溫度的熱水倒進兩杯，插入溫度計（加上相同的蓋） \quad 1\\每隔一段固定時間（例如每 2 分鐘）同時記錄兩杯的水溫，記錄一段時間（例如 20 分鐘） \quad 1',
       r'Wrap one beaker with wool and the other with cotton \quad 1\\Use the measuring cylinder to pour equal volumes of hot water at the same initial temperature into the beakers and insert the thermometers (with identical lids) \quad 1\\Record the water temperatures at regular intervals (e.g. every 2 minutes) for some time (e.g. 20 minutes) \quad 1', '1+1+1'),
     P(2, 2, r'寫出兩個應保持相同的因素，以確保這是公平測試。', r'State two factors that should be kept the same to make it a fair test.',
       r'任何兩項：水的體積（質量）；起始溫度；燒杯的大小；布的面積及厚度；放置的位置（室溫、風） \quad 1+1',
       r'Any two: volume (mass) of water; initial temperature; size of beaker; area and thickness of cloth; position (room temperature, draughts) \quad 1+1', '1+1'),
     P(1, 2, r'他怎樣由結果判斷哪一種布的隔熱能力較好？', r'How can he decide from the results which cloth is the better insulator?',
       r'在相同時間內水溫下降較少（冷卻曲線較平）的一杯，所包的布隔熱能力較好 \quad 1',
       r'The cloth around the beaker whose water temperature falls less in the same time (flatter cooling curve) is the better insulator \quad 1', '1')]))

# SQ R15 難：比例關係
rows15 = [(80, 3.0), (60, 2.0), (40, 1.0)]
kk15 = [r / (th - 20) for th, r in rows15]
assert max(kk15) - min(kk15) < 1e-12
r50 = kk15[0] * (50 - 20)
P50 = 4000 * r50 / 60


def t_r15(L):
    h = ('水溫 $\\theta$ / °C', '水溫下降的速率 / °C min$^{-1}$') if L == 'zh' else ('water temperature $\\theta$ / °C', 'rate of fall / °C min$^{-1}$')
    return table([[h[0]] + ['%d' % th for th, _ in rows15], [h[1]] + ['%.1f' % r for _, r in rows15]], [5.2, 1.3, 1.3, 1.3])


Q.append(sq(3,
    r'一燒杯熱水在 20 °C 的房間內冷卻。一名學生由冷卻曲線在不同水溫時畫切線，求得水溫下降的速率，如下表所示。',
    r'A beaker of hot water cools in a room at 20 °C. A student draws tangents to the cooling curve at different water temperatures and finds the rates of fall of temperature, as shown in the table.',
    [P(2, 3, r'證明水溫下降的速率與水和房間的溫度差成正比。', r'Show that the rate of fall of temperature is directly proportional to the temperature difference between the water and the room.',
       r'溫度差分別為 60 °C、40 °C、20 °C \quad 1\\$\dfrac{3.0}{60}=\dfrac{2.0}{40}=\dfrac{1.0}{20}=0.050$ min$^{-1}$，比值不變，所以成正比 \quad 1',
       r'The temperature differences are 60 °C, 40 °C and 20 °C \quad 1\\$\dfrac{3.0}{60}=\dfrac{2.0}{40}=\dfrac{1.0}{20}=0.050$ min$^{-1}$, a constant ratio, so they are directly proportional \quad 1', '1+1'),
     P(1, 2, r'預測水溫為 50 °C 時水溫下降的速率。', r'Predict the rate of fall of temperature when the water is at 50 °C.',
       r'$0.050\times(50-20)=%s$ °C min$^{-1}$ \quad 1' % sf(r50, 2), r'$0.050\times(50-20)=%s$ °C min$^{-1}$ \quad 1' % sf(r50, 2), '1'),
     P(2, 3, r'水溫每下降 1 °C，水便放出 4000 J 能量。求水溫為 50 °C 時水散失能量的速率。', r'The water releases 4000 J of energy for every 1 °C fall in temperature. Find the rate of energy loss of the water when it is at 50 °C.',
       r'$\dfrac{4000\times%s}{60}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(r50, 2), sf(P50, 3)), r'$\dfrac{4000\times%s}{60}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(r50, 2), sf(P50, 3)), '1M+1A')],
    **figs(t_r15)))

# SQ R16 易：電熱水壺
E16 = 1800 * 4 * 60
Q.append(sq(1,
    r'一個 1800 W 的電熱水壺開啟 4.0 分鐘把水煮沸，然後關掉電源，水在壺內慢慢冷卻。',
    r'An 1800 W electric kettle is switched on for 4.0 minutes to boil some water. It is then switched off and the water cools slowly in the kettle.',
    [P(2, 2, r'求電熱水壺在 4.0 分鐘內供應的能量。', r'Find the energy supplied by the kettle in 4.0 minutes.',
       r'$E=1800\times4.0\times60$ \quad 1M\\$=%s$ J \quad 1A' % sci(E16, 3), r'$E=1800\times4.0\times60$ \quad 1M\\$=%s$ J \quad 1A' % sci(E16, 3), '1M+1A'),
     P(2, 3, r'關掉電源後，水溫在開始時下降得最快。解釋原因。', r'After switching off, the water temperature falls fastest at the beginning. Explain why.',
       r'開始時水與周圍的溫度差最大 \quad 1\\散失能量的速率最高 \quad 1', r'At the beginning the temperature difference between the water and the surroundings is the largest \quad 1\\so the rate of energy loss is the highest \quad 1', '1+1'),
     P(1, 2, r'建議一個方法令壺內的水保持熱較長時間。', r'Suggest one way to keep the water in the kettle hot for a longer time.',
       r'例如：用隔熱布（保溫套）包住水壺／蓋緊壺蓋 \quad 1', r'e.g. wrap the kettle with an insulating cover / close the lid tightly \quad 1', '1')]))

# SQ R17 中：電腦處理器散熱片
E17 = 65 * 3600
Q.append(sq(2,
    r'一部電腦的處理器運作時以 65 W 的速率產生能量。處理器上裝有一塊有很多薄金屬片的鋁製散熱片，旁邊有一部風扇。處理器的溫度保持在約 60 °C。',
    r'The processor of a computer produces energy at a rate of 65 W when working. An aluminium heat sink with many thin metal fins is fixed on the processor, with a fan next to it. The processor temperature stays at about 60 °C.',
    [P(2, 2, r'求處理器在 1.0 小時內產生的能量。', r'Find the energy produced by the processor in 1.0 hour.',
       r'$65\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E17, 3), r'$65\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E17, 3), '1M+1A'),
     P(2, 3, r'解釋為何散熱片用鋁製造，並有很多薄金屬片。', r'Explain why the heat sink is made of aluminium and has many thin fins.',
       r'鋁是熱的良導體，能量很快由處理器傳導到金屬片 \quad 1\\很多薄金屬片令表面面積很大，以對流及輻射散失能量較快 \quad 1',
       r'Aluminium is a good conductor, so energy is conducted quickly from the processor to the fins \quad 1\\Many thin fins give a large surface area, so energy is lost faster by convection and radiation \quad 1', '1+1'),
     P(2, 3, r'若風扇壞了，處理器的溫度會怎樣改變？解釋你的答案。', r'If the fan breaks down, how would the processor temperature change? Explain your answer.',
       r'溫度會上升（至一個較高的溫度才穩定） \quad 1\\沒有風扇，對流較慢，在 60 °C 時散失能量的速率小於 65 W，內能增加，直至溫度差足夠大令散失速率回升至 65 W \quad 1',
       r'The temperature rises (and becomes steady at a higher value) \quad 1\\Without the fan, convection is slower, so at 60 °C the rate of loss is below 65 W; the internal energy increases until the temperature difference is large enough for the loss to be 65 W again \quad 1', '1+1')]))

# SQ R18 中：熱水袋
k18 = 6300
E18b = k18 * (70 - 40)
P18b = E18b / (3 * 3600)
Q.append(sq(2,
    r'一個熱水袋內的水，溫度每下降 1 °C 便放出 6300 J 能量。睡覺時，袋內的水在 3.0 小時內由 70 °C 降至 40 °C。',
    r'The water in a hot-water bottle releases 6300 J of energy for every 1 °C fall in temperature. During sleep, the water cools from 70 °C to 40 °C in 3.0 hours.',
    [P(1, 2, r'求在這 3.0 小時內熱水袋放出的能量。', r'Find the energy released by the hot-water bottle in these 3.0 hours.',
       r'$6300\times(70-40)=%s$ J \quad 1' % sci(E18b, 3), r'$6300\times(70-40)=%s$ J \quad 1' % sci(E18b, 3), '1'),
     P(2, 2, r'求熱水袋放出能量的平均速率。', r'Find the average rate at which the hot-water bottle releases energy.',
       r'$\dfrac{%s}{3.0\times3600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(E18b, 3), sf(P18b, 3)), r'$\dfrac{%s}{3.0\times3600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(E18b, 3), sf(P18b, 3)), '1M+1A'),
     P(2, 3, r'若用毛巾包住熱水袋，袋內的水冷卻得較快還是較慢？解釋你的答案。', r'If the hot-water bottle is wrapped in a towel, does the water cool faster or more slowly? Explain your answer.',
       r'較慢 \quad 1\\毛巾的纖維之間困着空氣，是熱的不良導體，減少以傳導及對流散失能量 \quad 1',
       r'More slowly \quad 1\\The towel traps air between its fibres; air is a poor conductor, so energy loss by conduction and convection is reduced \quad 1', '1+1')]))

# SQ R19 難：房間散熱與暖爐
kr = 1500 / (22 - 12)
P19b = kr * (22 - 2)
dT19 = 2000 / kr
th19 = 2 + dT19
Q.append(sq(3,
    r'一間房間經牆、窗和屋頂散失能量的速率與室內外的溫度差成正比。室內溫度為 22 °C、室外溫度為 12 °C 時，散失能量的速率為 1.5 kW。',
    r'The rate of energy loss of a room through its walls, windows and roof is directly proportional to the temperature difference between indoors and outdoors. When it is 22 °C indoors and 12 °C outdoors, the rate of energy loss is 1.5 kW.',
    [P(1, 2, r'室內外的溫度差每 1 °C，散失能量的速率是多少？', r'What is the rate of energy loss for each 1 °C of temperature difference?',
       r'$\dfrac{1500}{22-12}=%s$ W °C$^{-1}$ \quad 1' % sf(kr, 3), r'$\dfrac{1500}{22-12}=%s$ W °C$^{-1}$ \quad 1' % sf(kr, 3), '1'),
     P(2, 3, r'室外溫度降至 2 °C。要把室溫保持在 22 °C，暖爐的功率最少要多大？', r'The outdoor temperature falls to 2 °C. What minimum heater power is needed to keep the room at 22 °C?',
       r'$%s\times(22-2)$ \quad 1M\\$=%s$ W（即 %s kW） \quad 1A' % (sf(kr, 3), sf(P19b, 2), sf(P19b / 1000, 2)), r'$%s\times(22-2)$ \quad 1M\\$=%s$ W (i.e. %s kW) \quad 1A' % (sf(kr, 3), sf(P19b, 2), sf(P19b / 1000, 2)), '1M+1A'),
     P(3, 4, r'房間只有一個 2.0 kW 的暖爐，室外溫度仍是 2 °C。暖爐一直開着，求室溫最後穩定時的溫度。', r'The room has only a 2.0 kW heater and the outdoor temperature is still 2 °C. With the heater kept on, find the steady room temperature finally reached.',
       r'穩定時散失速率等於 2.0 kW \quad 1\\溫度差 $=\dfrac{2000}{%s}=%s$ °C \quad 1M\\室溫 $=2+%s=%s$ °C \quad 1A' % (sf(kr, 3), sf(dT19, 3), sf(dT19, 3), sf(th19, 3)),
       r'At steady state the rate of loss equals 2.0 kW \quad 1\\Temperature difference $=\dfrac{2000}{%s}=%s$ °C \quad 1M\\Room temperature $=2+%s=%s$ °C \quad 1A' % (sf(kr, 3), sf(dT19, 3), sf(dT19, 3), sf(th19, 3)), '1+1M+1A')]))

# SQ R20 易：冷卻數據
tt20 = [0, 5, 10, 15, 20]
v20 = [70, 58, 49, 42, 37]
dd20 = [v20[i] - v20[i + 1] for i in range(4)]


def t_r20(L):
    h = ('時間 / min', '水溫 / °C') if L == 'zh' else ('time / min', 'temperature / °C')
    return table([[h[0]] + ['%d' % t for t in tt20], [h[1]] + ['%d' % v for v in v20]], [3.2] + [1.1] * 5)


Q.append(sq(1,
    r'一名學生把一燒杯熱水放在桌上，每 5 分鐘記錄一次水溫，結果如下表。',
    r'A student leaves a beaker of hot water on a bench and records the water temperature every 5 minutes, as shown in the table.',
    [P(2, 2, r'求每 5 分鐘內水溫的下降。', r'Find the fall in water temperature in each 5-minute interval.',
       r'%d °C、%d °C、%d °C、%d °C \quad 2（全對 2 分，錯一個得 1 分）' % tuple(dd20), r'%d °C, %d °C, %d °C, %d °C \quad 2 (all correct 2 marks; one wrong 1 mark)' % tuple(dd20), '2'),
     P(1, 1, r'描述水溫下降的速率怎樣隨時間改變。', r'Describe how the rate of fall of temperature changes with time.',
       r'水溫下降的速率隨時間減小 \quad 1', r'The rate of fall of temperature decreases with time \quad 1', '1'),
     P(2, 3, r'解釋 (b) 的趨勢。', r'Explain the trend in (b).',
       r'水溫下降，與周圍的溫度差減小 \quad 1\\散失能量的速率減小 \quad 1', r'As the water cools, its temperature difference with the surroundings decreases \quad 1\\so the rate of energy loss decreases \quad 1', '1+1')],
    **figs(t_r20)))


# =====================================================================
# 熱、溫度與內能（concept）SQ × 10
# =====================================================================
T = 'concept'

# C-SQ1 易
Q.append(sq(1,
    r'一個 95 °C 的鐵球放進一個隔熱杯內 20 °C 的水中。',
    r'An iron ball at 95 °C is put into water at 20 °C in an insulated cup.',
    [P(1, 1, r'能量淨向哪個方向轉移？', r'In which direction is there a net transfer of energy?',
       r'由鐵球轉移至水 \quad 1', r'From the iron ball to the water \quad 1', '1'),
     P(1, 1, r'這種因溫度差而轉移的能量叫做甚麼？', r'What is the name of energy transferred because of a temperature difference?',
       r'熱 \quad 1', r'Heat \quad 1', '1'),
     P(1, 1, r'鐵球內粒子的平均動能怎樣改變？', r'How does the average kinetic energy of the particles in the iron ball change?',
       r'減少 \quad 1', r'It decreases \quad 1', '1'),
     P(1, 2, r'淨能量轉移在甚麼時候停止？', r'When does the net energy transfer stop?',
       r'當鐵球和水的溫度相同（達至熱平衡）時 \quad 1', r'When the ball and the water reach the same temperature (thermal equilibrium) \quad 1', '1')]))

# C-SQ2 中：浸沒式電熱器
Es2 = 250 * 240
dU2 = 5.1e4
loss2 = Es2 - dU2
Q.append(sq(2,
    r'一個 250 W 的浸沒式電熱器放在一燒杯水中，開啟 4.0 分鐘，如圖所示。',
    r'A 250 W immersion heater is placed in a beaker of water and switched on for 4.0 minutes, as shown.',
    [P(2, 2, r'求電熱器供應的能量。', r'Find the energy supplied by the heater.',
       r'$E=250\times4.0\times60$ \quad 1M\\$=%s$ J \quad 1A' % sci(Es2, 2), r'$E=250\times4.0\times60$ \quad 1M\\$=%s$ J \quad 1A' % sci(Es2, 2), '1M+1A'),
     P(2, 2, r'在這段時間內，水的內能只增加了 $5.1\times10^{4}$ J。求散失到周圍的能量佔供應能量的百分率。', r'During this time, the internal energy of the water increases by only $5.1\times10^{4}$ J. Find the percentage of the energy supplied that is lost to the surroundings.',
       r'散失 $=%s-5.1\times10^{4}=%s$ J \quad 1M\\百分率 $=%s\%%$ \quad 1A' % (sci(Es2, 2), sci(loss2, 2), sf(loss2 / Es2 * 100, 2)),
       r'Lost $=%s-5.1\times10^{4}=%s$ J \quad 1M\\Percentage $=%s\%%$ \quad 1A' % (sci(Es2, 2), sci(loss2, 2), sf(loss2 / Es2 * 100, 2)), '1M+1A'),
     P(2, 3, r'建議兩個方法減少散失的能量。', r'Suggest two ways to reduce the energy lost.',
       r'任何兩項：燒杯加蓋；用隔熱物料（如發泡膠）包住燒杯；把燒杯放在隔熱墊上；改用發泡膠杯 \quad 1+1',
       r'Any two: cover the beaker with a lid; wrap the beaker with insulating material (e.g. polystyrene); put it on an insulating mat; use a polystyrene cup instead \quad 1+1', '1+1')],
    **figs(fig_heater)))

# C-SQ3 中：兩物體溫度曲線
fXc, fYc = cool(90, 38, 1.5), heat(10, 38, 1.5)


def g_xy3(L):
    return graph(0, 10, 0.5, 0, 100, 5, *TL(L), [(samp(fXc, 0, 10), 'thick', 'X', (0.8, fXc(0.8)), 'above right'),
                                                 (samp(fYc, 0, 10), 'thick', 'Y', (0.8, fYc(0.8)), 'below right')], c=0.32, xt=4, yt=4)


Q.append(sq(2,
    r'一塊熱的金屬塊 X 與一塊冷的金屬塊 Y 緊貼放在一個隔熱盒內。線圖顯示兩者的溫度 $\theta$ 隨時間 $t$ 的變化。',
    r'A hot metal block X and a cold metal block Y are put in contact inside an insulated box. The graph shows how their temperatures $\theta$ vary with time $t$.',
    [P(1, 1, r'寫出兩者最後的溫度。', r'Write down their final temperature.',
       r'38 °C（接受 36 °C 至 40 °C） \quad 1', r'38 °C (accept 36 °C to 40 °C) \quad 1', '1'),
     P(2, 2, r'由開始至達至熱平衡，X 失去 9600 J 能量。Y 得到多少能量？解釋你的答案。', r'From the start until thermal equilibrium, X loses 9600 J of energy. How much energy does Y gain? Explain your answer.',
       r'9600 J \quad 1\\盒子隔熱，沒有能量散失到周圍，X 失去的能量全部由 Y 得到 \quad 1',
       r'9600 J \quad 1\\The box is insulated, so no energy is lost to the surroundings; all the energy lost by X is gained by Y \quad 1', '1+1'),
     P(2, 3, r'解釋為何兩條曲線愈來愈平，最後變成水平。', r'Explain why both curves become less and less steep and finally horizontal.',
       r'X 與 Y 的溫度差愈來愈小，能量轉移的速率減小 \quad 1\\兩者溫度相同時沒有淨能量轉移，溫度不再改變 \quad 1',
       r'The temperature difference between X and Y keeps decreasing, so the rate of energy transfer decreases \quad 1\\When they reach the same temperature there is no net energy transfer and the temperatures stop changing \quad 1', '1+1')],
    **figs(g_xy3)))

# C-SQ4 中：焊鐵與湯
Q.append(sq(2,
    r'一支焊鐵的尖端溫度為 350 °C，一煲 3.0 kg 的湯溫度為 60 °C。一名學生說：「焊鐵的尖端含有的熱比湯多。」',
    r'The tip of a soldering iron is at 350 °C and a 3.0 kg pot of soup is at 60 °C. A student says, "The tip of the soldering iron contains more heat than the soup."',
    [P(2, 3, r'指出這句說話的錯誤，並作出改正。', r'Point out the mistake in this statement and correct it.',
       r'物體不「含有」熱；熱是因溫度差而轉移的能量 \quad 1\\應說：焊鐵尖端的溫度較高（或比較兩者的內能） \quad 1',
       r'Objects do not "contain" heat; heat is energy transferred because of a temperature difference \quad 1\\It should say: the tip is at a higher temperature (or compare their internal energies) \quad 1', '1+1'),
     P(1, 1, r'哪一個物體內粒子的平均動能較大？', r'In which object do the particles have a greater average kinetic energy?',
       r'焊鐵尖端 \quad 1', r'The tip of the soldering iron \quad 1', '1'),
     P(2, 3, r'哪一個物體的內能可能較大？解釋你的答案。', r'Which object probably has more internal energy? Explain your answer.',
       r'湯 \quad 1\\內能是所有粒子的動能及勢能的總和；湯的質量大得多，粒子數目多得多 \quad 1',
       r'The soup \quad 1\\Internal energy is the total KE and PE of all the particles; the soup has a much greater mass and far more particles \quad 1', '1+1')]))

# C-SQ5 中：搖沙
Q.append(sq(2,
    r'一名學生把一些沙放進一個密封的隔熱膠樽內，用力搖動 3 分鐘，發現沙的溫度上升了 2 °C。',
    r'A student puts some sand into a sealed, insulated plastic bottle and shakes it vigorously for 3 minutes. The temperature of the sand rises by 2 °C.',
    [P(2, 3, r'沙的內能增加，是否因為沙以熱的形式得到能量？解釋你的答案。', r'Is the increase in internal energy of the sand due to the sand gaining energy as heat? Explain your answer.',
       r'不是 \quad 1\\學生搖動樽子時對沙作功（沙粒互相碰撞摩擦），能量不是因溫度差而轉移 \quad 1',
       r'No \quad 1\\The student does work on the sand by shaking (the grains collide and rub), so the energy is not transferred because of a temperature difference \quad 1', '1+1'),
     P(1, 1, r'沙粒的平均動能怎樣改變？', r'How does the average kinetic energy of the particles of sand change?',
       r'增加 \quad 1', r'It increases \quad 1', '1'),
     P(2, 3, r'停止搖動後打開樽子並放在桌上，沙慢慢冷卻至室溫。描述這過程中的能量轉移。', r'After shaking stops, the bottle is opened and left on a table, and the sand cools slowly to room temperature. Describe the energy transfer in this process.',
       r'沙比周圍熱，能量以熱的形式由沙轉移到周圍 \quad 1\\直至沙的溫度與室溫相同，沙的內能減少 \quad 1',
       r'The sand is hotter than the surroundings, so energy is transferred as heat from the sand to the surroundings \quad 1\\until the sand reaches room temperature; the internal energy of the sand decreases \quad 1', '1+1')]))

# C-SQ6 難：冰在果汁中熔化
Q.append(sq(3,
    r'把一些 0 °C 的冰塊放進一杯 25 °C 的果汁中。冰塊熔化期間，冰水的溫度一直保持 0 °C。',
    r'Some ice cubes at 0 °C are put into a glass of fruit juice at 25 °C. While the ice is melting, the temperature of the ice and meltwater stays at 0 °C.',
    [P(3, 4, r'冰塊熔化期間，冰的內能有沒有改變？試以分子的動能及勢能解釋。', r'Does the internal energy of the ice change while it is melting? Explain in terms of the kinetic and potential energy of the molecules.',
       r'內能增加 \quad 1\\溫度不變，分子的平均動能不變 \quad 1\\冰從果汁得到能量，分子克服互相之間的吸引力，勢能增加 \quad 1',
       r'The internal energy increases \quad 1\\The temperature is constant, so the average KE of the molecules is unchanged \quad 1\\The ice gains energy from the juice, which is used to overcome the attraction between molecules, so their PE increases \quad 1', '1+1+1'),
     P(2, 3, r'一名學生說：「冰的溫度沒有上升，所以冰沒有吸收能量。」評論這說法。', r'A student says, "The temperature of the ice does not rise, so the ice does not absorb any energy." Comment on this statement.',
       r'說法錯誤 \quad 1\\果汁比冰熱，能量以熱的形式不斷由果汁轉移到冰；這些能量增加了冰分子的勢能而非動能 \quad 1',
       r'The statement is wrong \quad 1\\The juice is hotter than the ice, so energy keeps flowing as heat from the juice to the ice; it increases the PE, not the KE, of the ice molecules \quad 1', '1+1'),
     P(1, 1, r'在這期間，果汁分子的平均動能怎樣改變？', r'During this time, how does the average kinetic energy of the juice molecules change?',
       r'減少（果汁溫度下降） \quad 1', r'It decreases (the juice cools) \quad 1', '1')]))

# C-SQ7 難：電熱毯
E7b = 60 * 8 * 3600
Q.append(sq(3,
    r'一張 60 W 的電熱毯鋪在牀上開了 8.0 小時。開啟約 30 分鐘後，電熱毯的溫度保持在約 35 °C 不變。',
    r'A 60 W electric blanket on a bed is switched on for 8.0 hours. About 30 minutes after it is switched on, the temperature of the blanket stays constant at about 35 °C.',
    [P(2, 2, r'求電熱毯在 8.0 小時內供應的能量。', r'Find the energy supplied by the blanket in 8.0 hours.',
       r'$60\times8.0\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E7b, 3), r'$60\times8.0\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(E7b, 3), '1M+1A'),
     P(2, 3, r'溫度保持不變後，電熱毯的內能有沒有增加？電熱毯以多大的速率把能量傳給周圍？', r'After its temperature becomes constant, is the internal energy of the blanket still increasing? At what rate does it transfer energy to its surroundings?',
       r'沒有增加（溫度不變，內能不變） \quad 1\\約 60 W \quad 1', r'No (constant temperature, so constant internal energy) \quad 1\\About 60 W \quad 1', '1+1'),
     P(2, 3, r'解釋為何在首 30 分鐘內電熱毯的溫度會上升。', r'Explain why the temperature of the blanket rises in the first 30 minutes.',
       r'開始時電熱毯與周圍的溫度差小，散失能量的速率少於 60 W \quad 1\\得到能量多於散失能量，內能增加，溫度上升 \quad 1',
       r'At first the temperature difference with the surroundings is small, so the rate of loss is less than 60 W \quad 1\\More energy is gained than lost, so the internal energy and temperature increase \quad 1', '1+1')]))

# C-SQ8 易：三個電熱器數據表
H8 = [('P', 200, 5.0, 12), ('Q', 300, 3.0, 9.0), ('R', 150, 8.0, 20)]
S8 = [p * t * 60 / 1000 for _, p, t, _ in H8]
U8 = [S8[i] - H8[i][3] for i in range(3)]
assert U8.index(max(U8)) == 2


def t_c8(L):
    h = ('燒杯', '電熱器的功率 / W', '開啟時間 / min', '散失的能量 / kJ') if L == 'zh' else ('beaker', 'heater power / W', 'time on / min', 'energy lost / kJ')
    return table([list(h)] + [[n, '%d' % p, '%.1f' % t, sf(l, 2)] for n, p, t, l in H8], [1.6, 3.4, 3.0, 3.2])


Q.append(sq(1,
    r'三燒杯水 P、Q、R 分別以不同的電熱器加熱。下表列出電熱器的功率、開啟時間及散失到周圍的能量。',
    r'Three beakers of water P, Q and R are heated by different heaters. The table lists the heater power, the time switched on and the energy lost to the surroundings.',
    [P(2, 3, r'分別求三個電熱器供應的能量。', r'Find the energy supplied by each heater.',
       r'P：%s kJ；Q：%s kJ；R：%s kJ \quad 2（全對 2 分，錯一個得 1 分）' % tuple(sf(x, 2) for x in S8),
       r'P: %s kJ; Q: %s kJ; R: %s kJ \quad 2 (all correct 2 marks; one wrong 1 mark)' % tuple(sf(x, 2) for x in S8), '2'),
     P(1, 2, r'分別求三燒杯水的內能增加。', r'Find the increase in internal energy of the water in each beaker.',
       r'P：%s kJ；Q：%s kJ；R：%s kJ \quad 1' % tuple(sf(x, 2) for x in U8), r'P: %s kJ; Q: %s kJ; R: %s kJ \quad 1' % tuple(sf(x, 2) for x in U8), '1'),
     P(1, 1, r'哪一燒杯水的內能增加最多？', r'In which beaker does the internal energy of the water increase the most?',
       r'R \quad 1', r'R \quad 1', '1')],
    **figs(t_c8)))

# C-SQ9 中：單車煞車
Q.append(sq(2,
    r'一輛單車由斜坡駛下，車手用煞車令單車減速。煞車片與車輪摩擦，溫度上升。單車停下後，煞車片慢慢冷卻。',
    r'A bicycle rides down a slope and the cyclist uses the brakes to slow it down. The brake pads rub against the wheel and their temperature rises. After the bicycle stops, the brake pads cool slowly.',
    [P(2, 3, r'煞車時，煞車片的內能增加是否因為得到熱？解釋你的答案。', r'During braking, is the increase in internal energy of the brake pads due to gaining heat? Explain your answer.',
       r'不是 \quad 1\\內能增加是因為摩擦力作功（單車的動能轉化為內能），不是因溫度差而轉移的能量 \quad 1',
       r'No \quad 1\\The internal energy increases because work is done by friction (KE of the bicycle converted to internal energy), not because of energy transfer due to a temperature difference \quad 1', '1+1'),
     P(1, 2, r'單車停下後，能量以甚麼形式由煞車片轉移到周圍？為甚麼？', r'After the bicycle stops, in what form is energy transferred from the brake pads to the surroundings? Why?',
       r'以熱的形式，因為煞車片比周圍熱 \quad 1', r'As heat, because the brake pads are hotter than the surroundings \quad 1', '1'),
     P(2, 2, r'煞車片冷卻期間，它的粒子的平均動能及它的內能怎樣改變？', r'While the brake pads cool, how do the average KE of their particles and their internal energy change?',
       r'平均動能減少 \quad 1\\內能減少 \quad 1', r'The average KE decreases \quad 1\\The internal energy decreases \quad 1', '1+1')]))


# C-SQ10 中：填表
def t_c10(L):
    if L == 'zh':
        rows = [['過程', '分子的平均動能', '內能'], ['(i) 一碗湯由 80 °C 冷卻至 40 °C', '', ''],
                ['(ii) 0 °C 的冰熔化成 0 °C 的水', '', ''], ['(iii) 一個鋼球由地面舉到桌上，溫度不變', '', '']]
    else:
        rows = [['process', 'average KE of molecules', 'internal energy'], ['(i) soup cools from 80 °C to 40 °C', '', ''],
                ['(ii) ice at 0 °C melts into water at 0 °C', '', ''], ['(iii) steel ball lifted onto a table, temperature unchanged', '', '']]
    return table(rows, [6.6, 3.6, 2.6] if L == 'zh' else [8.6, 4.3, 3.2], rh=0.7)


Q.append(sq(2,
    r'下表列出三個過程。',
    r'The table lists three processes.',
    [P(3, 3, r'在表內填寫「增加」、「減少」或「不變」，描述每個過程中物體分子的平均動能及物體內能的改變。', r'Complete the table with "increases", "decreases" or "unchanged" to describe the change in the average KE of the molecules and the internal energy of the object in each process.',
       r'(i) 減少；減少 \quad 1\\(ii) 不變；增加 \quad 1\\(iii) 不變；不變 \quad 1',
       r'(i) decreases; decreases \quad 1\\(ii) unchanged; increases \quad 1\\(iii) unchanged; unchanged \quad 1', '1+1+1'),
     P(2, 3, r'解釋為何過程 (iii) 中鋼球的內能不變，雖然鋼球的重力勢能增加了。', r'Explain why the internal energy of the steel ball is unchanged in process (iii), although its gravitational potential energy increases.',
       r'內能只包括粒子無規運動的動能及粒子之間的勢能 \quad 1\\鋼球的溫度不變，粒子間距離不變，所以內能不變；整個球的重力勢能不屬於內能 \quad 1',
       r'Internal energy only includes the KE of the random motion of the particles and the PE between particles \quad 1\\The temperature and particle separations are unchanged, so the internal energy is unchanged; the gravitational PE of the ball as a whole is not part of the internal energy \quad 1', '1+1')],
    **figs(t_c10)))

# =====================================================================
# 傳熱率與能量計算（rate）S × 13
# =====================================================================
T = 'rate'

E = 2000 * 15 * 60
Q.append(s(1, 2, 2,
    r'一個 2.0 kW 的電暖爐開啟 15 分鐘。求它供應的能量。',
    r'A 2.0 kW electric heater is switched on for 15 minutes. Find the energy it supplies.',
    r'$E=Pt=2000\times15\times60$ \quad 1M\\$=%s$ J \quad 1A' % sci(E, 2),
    r'$E=Pt=2000\times15\times60$ \quad 1M\\$=%s$ J \quad 1A' % sci(E, 2)))

Pw = 54e3 / 180
Q.append(s(1, 2, 2,
    r'一個電飯煲在 3.0 分鐘內供應 54 kJ 能量。求它的功率。',
    r'A rice cooker supplies 54 kJ of energy in 3.0 minutes. Find its power.',
    r'$P=\dfrac{E}{t}=\dfrac{54\times10^{3}}{3.0\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw, 3),
    r'$P=\dfrac{E}{t}=\dfrac{54\times10^{3}}{3.0\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw, 3)))

rr = (92 - 64) / 7.0
Q.append(s(1, 2, 2,
    r'一煲熱粥在 7.0 分鐘內由 92 °C 冷卻至 64 °C。求這段時間內粥溫下降的平均速率。',
    r'A pot of hot congee cools from 92 °C to 64 °C in 7.0 minutes. Find the average rate of fall of its temperature during this time.',
    r'平均速率 $=\dfrac{92-64}{7.0}$ \quad 1M\\$=%s$ °C min$^{-1}$ \quad 1A' % sf(rr, 2),
    r'Average rate $=\dfrac{92-64}{7.0}$ \quad 1M\\$=%s$ °C min$^{-1}$ \quad 1A' % sf(rr, 2)))

tt = 1.2e6 / 800
assert tt == 1500
Q.append(s(2, 2, 2,
    r'一個 800 W 的電熱器要供應 1.2 MJ 能量。需時多少分鐘？',
    r'An 800 W heater is to supply 1.2 MJ of energy. How many minutes does it take?',
    r'$t=\dfrac{E}{P}=\dfrac{1.2\times10^{6}}{800}=1500$ s \quad 1M\\$=25$ min \quad 1A',
    r'$t=\dfrac{E}{P}=\dfrac{1.2\times10^{6}}{800}=1500$ s \quad 1M\\$=25$ min \quad 1A'))

Pl = 3150 * 1.5 / 60
Q.append(s(2, 2, 3,
    r'一燒杯熱水的溫度每下降 1 °C 便放出 3150 J 能量。某一刻水溫以 1.5 °C min$^{-1}$ 的速率下降。求此刻水散失能量的速率。',
    r'A beaker of hot water releases 3150 J of energy for every 1 °C fall in temperature. At a certain instant its temperature falls at 1.5 °C min$^{-1}$. Find the rate of energy loss at this instant.',
    r'每分鐘散失 $3150\times1.5=%s$ J \quad 1M\\速率 $=\dfrac{%s}{60}=%s$ W \quad 1A' % (sf(3150 * 1.5, 4), sf(3150 * 1.5, 4), sf(Pl, 3)),
    r'Energy lost per minute $=3150\times1.5=%s$ J \quad 1M\\Rate $=\dfrac{%s}{60}=%s$ W \quad 1A' % (sf(3150 * 1.5, 4), sf(3150 * 1.5, 4), sf(Pl, 3))))

Pw6 = 120 * 0.80
E6s = Pw6 * 10 * 3600
Q.append(s(2, 3, 3,
    r'冬天晚上，一扇窗每 1 m$^2$ 以 120 W 的速率散失能量。窗的面積為 0.80 m$^2$。求 10 小時內經這扇窗散失的能量。',
    r'On a winter night, a window loses energy at 120 W for every 1 m$^2$. The window has an area of 0.80 m$^2$. Find the energy lost through the window in 10 hours.',
    r'散失速率 $=120\times0.80=%s$ W \quad 1M\\$E=%s\times10\times3600$ \quad 1M\\$=%s$ J \quad 1A' % (sf(Pw6, 2), sf(Pw6, 2), sci(E6s, 3)),
    r'Rate of loss $=120\times0.80=%s$ W \quad 1M\\$E=%s\times10\times3600$ \quad 1M\\$=%s$ J \quad 1A' % (sf(Pw6, 2), sf(Pw6, 2), sci(E6s, 3))))

E7s = (60 - 45) * 2 * 3600
Q.append(s(2, 2, 3,
    r'炎熱的天氣下，一隻狗以 45 W 的速率把能量散失到周圍。牠躺在一塊冰涼墊上後，散失能量的速率增至 60 W。求在 2.0 小時內，冰涼墊令狗多散失的能量。',
    r'On a hot day, a dog loses energy to its surroundings at 45 W. After it lies on a cooling mat, its rate of energy loss rises to 60 W. Find the extra energy the dog loses in 2.0 hours because of the mat.',
    r'多散失的速率 $=60-45=15$ W \quad 1M\\$E=15\times2.0\times3600=%s$ J \quad 1A' % sci(E7s, 3),
    r'Extra rate of loss $=60-45=15$ W \quad 1M\\$E=15\times2.0\times3600=%s$ J \quad 1A' % sci(E7s, 3)))

E8s = 50 * 86400
Q.append(s(1, 2, 2,
    r'一個 50 W 的魚缸電熱器一整天（24 小時）開着。求它供應的能量，以 MJ 表示。',
    r'A 50 W aquarium heater is on for a whole day (24 hours). Find the energy it supplies, in MJ.',
    r'$E=50\times24\times3600=%s$ J \quad 1M\\$=%s$ MJ \quad 1A' % (sci(E8s, 3), sf(E8s / 1e6, 3)),
    r'$E=50\times24\times3600=%s$ J \quad 1M\\$=%s$ MJ \quad 1A' % (sci(E8s, 3), sf(E8s / 1e6, 3))))

P9s = 1000 * 1.2 * 0.35
E9s = P9s * 3600
Q.append(s(2, 3, 3,
    r'陽光照射在一個太陽能爐的反光板上，每 1 m$^2$ 反光板每秒接收 1000 J 能量。反光板的面積為 1.2 m$^2$，鍋只得到其中 35\% 的能量。求在 1.0 小時內鍋得到的能量。',
    r'Sunlight falls on the reflector of a solar cooker; every 1 m$^2$ of reflector receives 1000 J of energy per second. The reflector has an area of 1.2 m$^2$ and the pot gains only 35\% of this energy. Find the energy gained by the pot in 1.0 hour.',
    r'接收的功率 $=1000\times1.2=1200$ W \quad 1M\\鍋得到的功率 $=0.35\times1200=%s$ W \quad 1M\\$E=%s\times3600=%s$ J \quad 1A' % (sf(P9s, 3), sf(P9s, 3), sci(E9s, 3)),
    r'Power received $=1000\times1.2=1200$ W \quad 1M\\Power gained by pot $=0.35\times1200=%s$ W \quad 1M\\$E=%s\times3600=%s$ J \quad 1A' % (sf(P9s, 3), sf(P9s, 3), sci(E9s, 3))))

P10s = 80 * (35 - 20) / (60 - 20)
E10s = P10s * 60
Q.append(s(3, 3, 3,
    r'一杯熱水散失能量的速率與水和室溫的溫度差成正比。室溫為 20 °C。水溫為 60 °C 時，散失速率為 80 W。求水溫為 35 °C 時的散失速率，以及若保持這速率，1.0 分鐘內散失的能量。',
    r'The rate of energy loss of a cup of hot water is directly proportional to the temperature difference between the water and the room. The room is at 20 °C. When the water is at 60 °C, the rate of loss is 80 W. Find the rate of loss when the water is at 35 °C, and the energy lost in 1.0 minute if this rate is maintained.',
    r'$P=80\times\dfrac{35-20}{60-20}$ \quad 1M\\$=%s$ W \quad 1A\\$E=%s\times60=%s$ J \quad 1A' % (sf(P10s, 2), sf(P10s, 2), sf(E10s, 2)),
    r'$P=80\times\dfrac{35-20}{60-20}$ \quad 1M\\$=%s$ W \quad 1A\\$E=%s\times60=%s$ J \quad 1A' % (sf(P10s, 2), sf(P10s, 2), sf(E10s, 2))))

t11s = 4.3e5 / 12
Q.append(s(3, 3, 3,
    r'一個保冷箱以 12 W 的平均速率從周圍吸收能量。箱內的冰袋最多可吸收 $4.3\times10^{5}$ J 能量，之後箱內的溫度便開始上升。求冰袋可維持多少小時。',
    r'A cool box absorbs energy from the surroundings at an average rate of 12 W. The ice packs inside can absorb at most $4.3\times10^{5}$ J of energy, after which the temperature inside begins to rise. Find how many hours the ice packs can last.',
    r'$t=\dfrac{E}{P}=\dfrac{4.3\times10^{5}}{12}$ \quad 1M\\$=%s$ s \quad 1A\\$=%s$ h \quad 1A' % (sci(t11s, 3), sf(t11s / 3600, 3)),
    r'$t=\dfrac{E}{P}=\dfrac{4.3\times10^{5}}{12}$ \quad 1M\\$=%s$ s \quad 1A\\$=%s$ h \quad 1A' % (sci(t11s, 3), sf(t11s / 3600, 3))))

P12s = 2.88e6 / (40 * 60)
Q.append(s(1, 2, 2,
    r'一個電油汀在 40 分鐘內供應 2.88 MJ 能量。求它的功率。',
    r'An oil-filled radiator supplies 2.88 MJ of energy in 40 minutes. Find its power.',
    r'$P=\dfrac{2.88\times10^{6}}{40\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(P12s, 3),
    r'$P=\dfrac{2.88\times10^{6}}{40\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(P12s, 3)))

E13s = 2100 * (75 - 51)
P13s = E13s / (8 * 60)
Q.append(s(3, 3, 3,
    r'一個暖水壺內的水溫每下降 1 °C 便放出 2100 J 能量。水溫在 8.0 分鐘內由 75 °C 降至 51 °C。求這段時間內暖水壺散失能量的平均速率，並說明在隨後的 8.0 分鐘內，平均速率會較高還是較低。',
    r'The water in a flask releases 2100 J of energy for every 1 °C fall in temperature. Its temperature falls from 75 °C to 51 °C in 8.0 minutes. Find the average rate of energy loss during this time, and state whether the average rate in the next 8.0 minutes would be higher or lower.',
    r'散失能量 $=2100\times(75-51)=%s$ J \quad 1M\\平均速率 $=\dfrac{%s}{8.0\times60}=%s$ W \quad 1A\\較低（水溫較低，與周圍的溫度差較小） \quad 1' % (sci(E13s, 3), sci(E13s, 3), sf(P13s, 3)),
    r'Energy lost $=2100\times(75-51)=%s$ J \quad 1M\\Average rate $=\dfrac{%s}{8.0\times60}=%s$ W \quad 1A\\Lower (the water is cooler, so the temperature difference is smaller) \quad 1' % (sci(E13s, 3), sci(E13s, 3), sf(P13s, 3))))

# =====================================================================
# 熱、溫度與內能（concept）S × 7
# =====================================================================
T = 'concept'

Q.append(s(1, 2, 2,
    r'一個 1200 W 的電熱器放在一個隔熱容器內的油中，開啟 50 s。假設沒有能量散失，求油的內能增加。',
    r'A 1200 W heater is placed in some oil in an insulated container and switched on for 50 s. Assuming no energy loss, find the increase in internal energy of the oil.',
    r'內能增加 $=Pt=1200\times50$ \quad 1M\\$=%s$ J \quad 1A' % sci(1200 * 50, 2),
    r'Increase in internal energy $=Pt=1200\times50$ \quad 1M\\$=%s$ J \quad 1A' % sci(1200 * 50, 2)))

Q.append(s(1, 2, 2,
    r'熱的金屬塊 X 與冷的金屬塊 Y 緊貼放在一個隔熱盒內。直至達至熱平衡，X 失去 4500 J 能量。寫出 Y 的內能改變及 X 和 Y 的總內能改變。',
    r'A hot metal block X and a cold metal block Y are in contact inside an insulated box. Until thermal equilibrium, X loses 4500 J of energy. State the change in internal energy of Y and the change in the total internal energy of X and Y.',
    r'Y 的內能增加 4500 J \quad 1\\總內能不變（改變為 0） \quad 1',
    r'The internal energy of Y increases by 4500 J \quad 1\\The total internal energy is unchanged (change $=0$) \quad 1'))

E3c = 600 * 300 * 0.75
Q.append(s(2, 2, 3,
    r'一個 600 W 的電熱器在一鍋水中開啟 5.0 分鐘。它供應的能量中有 25\% 散失到周圍。求水的內能增加。',
    r'A 600 W heater is switched on in a pot of water for 5.0 minutes. 25\% of the energy it supplies is lost to the surroundings. Find the increase in internal energy of the water.',
    r'供應能量 $=600\times5.0\times60=1.80\times10^{5}$ J \quad 1M\\內能增加 $=0.75\times1.80\times10^{5}=%s$ J \quad 1A' % sci(E3c, 3),
    r'Energy supplied $=600\times5.0\times60=1.80\times10^{5}$ J \quad 1M\\Increase in internal energy $=0.75\times1.80\times10^{5}=%s$ J \quad 1A' % sci(E3c, 3)))

Ea, Eb = 450 * 360, 900 * 150
Q.append(s(2, 3, 3,
    r'兩杯相同的水放在隔熱杯內。450 W 的電熱器 A 加熱第一杯 6.0 分鐘；900 W 的電熱器 B 加熱第二杯 2.5 分鐘。假設沒有能量散失，哪一杯水的內能增加較多？多多少？',
    r'Two identical cups of water are in insulated cups. A 450 W heater A heats the first cup for 6.0 minutes; a 900 W heater B heats the second for 2.5 minutes. Assuming no energy loss, which cup of water gains more internal energy, and by how much?',
    r'$E_A=450\times360=%s$ J \quad 1M\\$E_B=900\times150=%s$ J \quad 1M\\第一杯（A 加熱）多 $%s$ J \quad 1A' % (sci(Ea, 3), sci(Eb, 3), sci(Ea - Eb, 2)),
    r'$E_A=450\times360=%s$ J \quad 1M\\$E_B=900\times150=%s$ J \quad 1M\\The first cup (heated by A) gains $%s$ J more \quad 1A' % (sci(Ea, 3), sci(Eb, 3), sci(Ea - Eb, 2))))

Pm = 45e3 / 90
Q.append(s(2, 2, 2,
    r'一個隔熱杯內的湯在 1.5 分鐘內內能增加了 45 kJ。假設沒有能量散失，求加熱器的最小功率。',
    r'The internal energy of some soup in an insulated cup increases by 45 kJ in 1.5 minutes. Assuming no energy loss, find the minimum power of the heater.',
    r'$P=\dfrac{45\times10^{3}}{1.5\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pm, 3),
    r'$P=\dfrac{45\times10^{3}}{1.5\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pm, 3)))

Wm, Wh = 20 * 180, 100 * 180
Q.append(s(3, 3, 3,
    r'一個隔熱容器內的水同時被一個 100 W 的電熱器加熱，以及被一部以 20 W 功率對水作功的攪拌器攪拌，共 3.0 分鐘。求水的內能增加，並指出其中有多少能量是以熱的形式傳給水的。',
    r'The water in an insulated container is heated by a 100 W heater and at the same time stirred by a stirrer that does work on the water at 20 W, for 3.0 minutes. Find the increase in internal energy of the water, and state how much of this energy is transferred to the water as heat.',
    r'內能增加 $=(100+20)\times3.0\times60$ \quad 1M\\$=%s$ J \quad 1A\\以熱傳給水的是電熱器的 $100\times180=%s$ J（攪拌器的 %d J 是作功） \quad 1' % (sci(Wm + Wh, 3), sci(Wh, 2), Wm),
    r'Increase in internal energy $=(100+20)\times3.0\times60$ \quad 1M\\$=%s$ J \quad 1A\\The energy transferred as heat is that from the heater, $100\times180=%s$ J (the %d J from the stirrer is work done) \quad 1' % (sci(Wm + Wh, 3), sci(Wh, 2), Wm)))

E7c = 15 * 240
Q.append(s(2, 2, 2,
    r'在一個隔熱盒內，能量以 15 W 的平均速率由熱金屬塊 X 轉移至冷金屬塊 Y，歷時 4.0 分鐘。求轉移的能量，並寫出 X 的內能改變。',
    r'Inside an insulated box, energy is transferred from a hot metal block X to a cold metal block Y at an average rate of 15 W for 4.0 minutes. Find the energy transferred and state the change in internal energy of X.',
    r'$E=15\times4.0\times60=%d$ J \quad 1\\X 的內能減少 %d J \quad 1' % (E7c, E7c),
    r'$E=15\times4.0\times60=%d$ J \quad 1\\The internal energy of X decreases by %d J \quad 1' % (E7c, E7c)))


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
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (m, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    c = Counter((q['topic'], q['kind']) for q in Q)
    assert c == Counter({('rate', 'MC'): 33, ('rate', 'SQ'): 20, ('rate', 'S'): 13,
                         ('concept', 'MC'): 17, ('concept', 'SQ'): 10, ('concept', 'S'): 7}), c
    d = Counter(q['diff'] for q in Q)
    assert d[1] == 30 and d[2] == 50 and d[3] == 20, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    nf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q['parts'])))
    assert nf >= 15, nf


_selfcheck()
