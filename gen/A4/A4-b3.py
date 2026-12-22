# A4 新題（批次 A4-b3）：多段加熱計算（由功率求各段時間；冰、水、蒸汽）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'multi': {'zh': '多段加熱計算', 'en': 'Multi-stage heating'}}
T = 'multi'
CI, CW, CS, LF, LV = 2100, 4200, 2000, 3.34e5, 2.26e6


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
    if round(m, n - 1) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def ns(x, n=3):
    """數值文字：0.01 ≤ |x| < 10^4 用普通寫法，否則用科學記數（含 $）。"""
    if x != 0 and (abs(x) >= 1e4 or abs(x) < 0.01):
        return '$' + sci(x, n) + '$'
    return sf(x, n)


def nm(x, n=3):
    """數學模式內用（不含 $）。"""
    if x != 0 and (abs(x) >= 1e4 or abs(x) < 0.01):
        return sci(x, n)
    return sf(x, n)


def J(x, n=3):
    return ns(x, n) + ' J'


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


# ---------------- 已知數據 ----------------
_DZ = {'ci': r'冰的比熱容量 = 2100 J kg$^{-1}$ °C$^{-1}$',
       'cw': r'水的比熱容量 = 4200 J kg$^{-1}$ °C$^{-1}$',
       'cs': r'蒸汽的比熱容量 = 2000 J kg$^{-1}$ °C$^{-1}$',
       'lf': r'冰的熔解比潛熱 = $3.34\times10^{5}$ J kg$^{-1}$',
       'lv': r'水的汽化比潛熱 = $2.26\times10^{6}$ J kg$^{-1}$'}
_DE = {'ci': r'specific heat capacity of ice $=2100$ J kg$^{-1}$ °C$^{-1}$',
       'cw': r'specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$',
       'cs': r'specific heat capacity of steam $=2000$ J kg$^{-1}$ °C$^{-1}$',
       'lf': r'specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$',
       'lv': r'specific latent heat of vaporization of water $=2.26\times10^{6}$ J kg$^{-1}$'}


def DZ(keys):
    return r'\\已知：' + '；'.join(_DZ[k] for k in keys.split()) + '。'


def DE(keys):
    return r'\\Given: ' + '; '.join(_DE[k] for k in keys.split()) + '.'


NOLOSS = ('假設沒有能量損失。', 'Assume no energy loss.')

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def curve(L, pts, x1, dx, y0, y1, dy, c=0.45, xt=1, yt=1, labs=(), xunit='min', xl=None, dash=()):
    """溫度–時間線圖（正方形方格，每格 c cm）。pts：折線點；labs：[(x,y,文字,anchor)]；dash：[(x,y)] 由點畫虛線到兩軸。"""
    nx, ny = round(x1 / dx), round((y1 - y0) / dy)
    W, H = nx * c, ny * c
    X = lambda v: v / dx * c
    Y = lambda v: (v - y0) / dy * c
    if xl is None:
        xl = r'$t$ / %s' % xunit
    yl = r'$\theta$ / °C'
    if L == 'zh':
        xl = xl.replace('$t$', '時間 $t$').replace('$E$', '能量 $E$')
        yl = r'溫度 $\theta$ / °C'
    b = PIC
    b += r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xl)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, yl)
    for i in range(0, nx + 1, xt):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,inner sep=2pt] {\footnotesize %s};' % (i * c, g(i * dx))
    for j in range(0, ny + 1, yt):
        v = y0 + j * dy
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,inner sep=2pt] {\footnotesize %s};' % (j * c, ('$-%s$' % g(-v)) if v < 0 else g(v))
    b += r'\draw[line width=1.1pt] %s;' % ' -- '.join('(%.3f,%.3f)' % (X(p), Y(q)) for p, q in pts)
    for xv, yv in dash:
        b += r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f);' % (X(xv), X(xv), Y(yv))
    for xv, yv, t, anc in labs:
        b += r'\fill (%.3f,%.3f) circle (1.4pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(xv), Y(yv), anc, X(xv), Y(yv), t)
    return b + END


def table(rows, widths, rh=0.62):
    """rows：[[格1, 格2, ...], ...]，第一列為標題列。"""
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
    return b


def fig_setup(L, ice=True, power=None, level=0.25):
    """燒杯內的碎冰（或水）、浸沒式電熱器及溫度計；電熱器接電源。"""
    t = {'zh': ('碎冰', '水', '溫度計', '浸沒式電熱器', '接電源'),
         'en': ('crushed ice', 'water', 'thermometer', 'immersion heater', 'to power supply')}[L]
    b = PIC + beaker(0, 3.7, 0, 3.0, 2.3, 'gray!8' if ice else 'gray!15')
    if ice:
        import random
        rnd = random.Random(7)
        for i in range(9):
            for j in range(4):
                x = 0.12 + i * 0.4 + rnd.uniform(-0.03, 0.03)
                y = 0.1 + j * 0.52 + rnd.uniform(-0.03, 0.03)
                if 0.5 < x < 1.15 or 1.85 < x < 2.55 or (x > 2.5 and j == 0):
                    continue
                b += r'\draw[line width=0.4pt,fill=white,rotate around={%d:(%.3f,%.3f)}] (%.3f,%.3f) rectangle ++(0.3,0.3);' % (rnd.randint(-20, 20), x + 0.15, y + 0.15, x, y)
    b += r'\node[above left,inner sep=2pt,fill=white] at (3.65,0.05) {%s};' % (t[0] if ice else t[1])
    b += thermometer(0.8, 0.5, length=3.3, level=level)
    b += r'\draw[-{Stealth[length=1.6mm]}] (-0.9,3.5) node[left,inner sep=1pt] {%s} -- (0.72,3.3);' % t[2]
    b += r'\draw[fill=gray!55,line width=0.6pt] (2.05,0.35) rectangle (2.35,3.6);'
    b += r'\draw[fill=white,line width=0.6pt] (1.95,3.6) rectangle (2.45,4.0);'
    b += r'\draw[line width=0.6pt] (2.1,4.0) .. controls (2.1,4.4) and (2.6,4.5) .. (3.4,4.5) (2.4,4.0) .. controls (2.4,4.25) and (2.7,4.3) .. (3.4,4.3);'
    b += r'\node[right,inner sep=2pt] at (3.4,4.4) {%s};' % t[4]
    lab = t[3] + ('（%s）' % power if L == 'zh' else ' (%s)' % power) if power else t[3]
    b += r'\draw[-{Stealth[length=1.6mm]}] (4.4,1.4) node[right,inner sep=1pt] {%s} -- (2.4,1.4);' % lab
    return b + END


def fig_kettle(L, reading, power):
    """放在電子天平上的電熱水壺，水沸騰中。"""
    t = {'zh': ('電熱水壺', '蒸汽', '電子天平', '沸水'), 'en': ('electric kettle', 'steam', 'electronic balance', 'boiling water')}[L]
    b = PIC
    b += r'\draw[line width=0.8pt,fill=gray!20] (-0.6,-0.6) rectangle (3.6,0);'
    b += r'\draw[fill=white] (1.9,-0.5) rectangle (3.4,-0.1); \node[font=\small\ttfamily] at (2.65,-0.3) {%s};' % reading
    b += r'\node[left,inner sep=3pt] at (-0.6,-0.3) {%s};' % t[2]
    b += r'\fill[gray!15] (0.3,0.12) rectangle (2.7,1.6);'
    b += r'\draw[line width=0.8pt] (0.2,2.2) -- (0.2,0) -- (2.8,0) -- (2.8,2.2);'
    b += r'\draw[line width=0.8pt] (0.1,2.2) -- (2.9,2.2); \draw[line width=0.8pt] (2.8,1.9) -- (3.5,2.6);'
    b += r'\draw[line width=0.8pt] (0.2,1.9) .. controls (-0.5,1.8) and (-0.5,0.6) .. (0.2,0.5);'
    for x in (0.8, 1.4, 2.0):
        b += r'\draw (%.2f,0.5) circle (0.08) (%.2f,0.95) circle (0.06) (%.2f,1.3) circle (0.05);' % (x, x + 0.15, x - 0.1)
    b += r'\node[right,inner sep=2pt] at (2.85,1.0) {%s};' % t[3]
    b += r'\draw[gray,line width=0.6pt] (3.55,2.7) .. controls (3.4,3.0) and (3.8,3.2) .. (3.6,3.5) (3.75,2.75) .. controls (3.6,3.05) and (4.0,3.25) .. (3.8,3.55);'
    b += r'\node[right,inner sep=2pt] at (3.9,3.3) {%s};' % t[1]
    b += r'\node[above,inner sep=2pt] at (1.5,2.2) {%s（%s）};' % (t[0], power) if L == 'zh' else r'\node[above,inner sep=2pt] at (1.5,2.2) {%s (%s)};' % (t[0], power)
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


def chk(a, b, tol=1e-3):
    assert abs(a - b) <= tol * max(1, abs(b)), (a, b)


Q = []

# =====================================================================
# MC（50）
# =====================================================================
# MC1 易：0 °C 冰熔化時間
m, Pw = 0.20, 500
t = m * LF / Pw
Q.append(mc(1,
    r'一個 500 W 的浸沒式電熱器放進 0.20 kg、0 °C 的碎冰中。冰全部熔化需時多久？' + NOLOSS[0] + DZ('lf lv'),
    r'A 500 W immersion heater is placed in 0.20 kg of crushed ice at 0 °C. How long does it take for all the ice to melt? ' + NOLOSS[1] + DE('lf lv'),
    sf(t) + ' s', [sf(t / 60) + ' s', sf(m * LV / Pw) + ' s', '$%s$ s' % sci(200 * LF / Pw)], 'B',
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.20\times3.34\times10^{5}}{500}=%s$ s。A：再除以 60，實為以 min 計；C：誤用汽化比潛熱；D：質量用 200 g 代入，未轉為 kg。' % sf(t),
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.20\times3.34\times10^{5}}{500}=%s$ s. A: divided by 60 again (that is the value in min); C: latent heat of vaporization used; D: 200 g substituted without converting to kg.' % sf(t)))

# MC2 易：水 20 °C → 全部變成蒸汽
m = 0.50
E = m * CW * 80 + m * LV
Q.append(mc(1,
    r'把 0.50 kg、20 °C 的水加熱至沸騰，並使它全部變成 100 °C 的蒸汽。所需的能量是多少？' + DZ('cw lv'),
    r'0.50 kg of water at 20 °C is heated to its boiling point and then completely changed into steam at 100 °C. How much energy is needed?' + DE('cw lv'),
    J(E), [J(m * LV), J(m * CW * 80), J(m * CW * 100 + m * LV)], 'D',
    r'$E=mc\Delta T+ml_v=0.50(4200)(80)+0.50(2.26\times10^{6})=%s$ J。A：只計汽化；B：只計升溫；C：溫度變化誤用 100 °C。' % sci(E),
    r'$E=mc\Delta T+ml_v=0.50(4200)(80)+0.50(2.26\times10^{6})=%s$ J. A: only vaporization counted; B: only heating counted; C: temperature change wrongly taken as 100 °C.' % sci(E)))

# MC3 易：冰 −15 °C → 0 °C（未熔化）
m = 0.30
E = m * CI * 15
Q.append(mc(1,
    r'把 0.30 kg、$-15$ °C 的冰加熱，直至它剛到達 0 °C（仍未開始熔化）。冰吸收了多少能量？' + DZ('ci cw lf'),
    r'0.30 kg of ice at $-15$ °C is heated until it just reaches 0 °C (it has not started to melt). How much energy is absorbed by the ice?' + DE('ci cw lf'),
    J(E), [J(m * CW * 15), J(E + m * LF), '$%s$ J' % sci(300 * CI * 15)], 'A',
    r'$E=mc_\text{冰}\Delta T=0.30(2100)(15)=%s$ J。B：誤用水的比熱容量；C：多加了熔解所需能量，但冰仍未熔化；D：質量未轉為 kg。' % sf(E),
    r'$E=mc_\text{ice}\Delta T=0.30(2100)(15)=%s$ J. B: specific heat capacity of water used; C: energy for melting added, but the ice has not melted; D: mass not converted to kg.' % sf(E)))

# MC4 易：100 °C 水沸騰所需時間
m, Pw = 0.25, 1200
t = m * LV / Pw
Q.append(mc(1,
    r'一個 1200 W 的電熱器把 0.25 kg、100 °C 的水全部變成 100 °C 的蒸汽。所需時間是多少？' + NOLOSS[0] + DZ('cw lf lv'),
    r'A 1200 W heater changes 0.25 kg of water at 100 °C completely into steam at 100 °C. How long does this take? ' + NOLOSS[1] + DE('cw lf lv'),
    sf(t) + ' s', [sf(m * LF / Pw) + ' s', sf((m * CW * 100 + m * LV) / Pw) + ' s', '$%s$ s' % sci(250 * LV / Pw)], 'C',
    r'$t=\dfrac{ml_v}{P}=\dfrac{0.25\times2.26\times10^{6}}{1200}=%s$ s。A：誤用熔解比潛熱；B：水已在 100 °C，不應再計 $mc\Delta T$；D：質量未轉為 kg。' % sf(t),
    r'$t=\dfrac{ml_v}{P}=\dfrac{0.25\times2.26\times10^{6}}{1200}=%s$ s. A: latent heat of fusion used; B: the water is already at 100 °C, so no $mc\Delta T$ term; D: mass not converted to kg.' % sf(t)))

# MC5 易：蒸汽凝結並冷卻
m = 0.040
E1, E2 = m * LV, m * CW * 70
Q.append(mc(1,
    r'0.040 kg、100 °C 的蒸汽凝結成水，再冷卻至 30 °C。共放出多少能量？' + DZ('cw lv'),
    r'0.040 kg of steam at 100 °C condenses into water, which then cools to 30 °C. How much energy is released in total?' + DE('cw lv'),
    J(E1 + E2), [J(E1), J(E2), J(E1 - E2)], 'B',
    r'凝結：$ml_v=%s$ J；冷卻：$mc\Delta T=0.040(4200)(70)=%s$ J；合共 $%s$ J。A：只計凝結；C：只計冷卻；D：把兩段相減。' % (sci(E1), sf(E2), sci(E1 + E2)),
    r'Condensing: $ml_v=%s$ J; cooling: $mc\Delta T=0.040(4200)(70)=%s$ J; total $%s$ J. A: condensing only; C: cooling only; D: the two terms subtracted.' % (sci(E1), sf(E2), sci(E1 + E2))))

# MC6 易：同一加熱器，沸騰時間 ÷ 熔化時間
r = LV / LF
Q.append(mc(1,
    r'用同一個功率恆定的電熱器，先把一塊 0 °C 的冰全部熔化，之後（在另一次實驗中）把等質量、100 °C 的水全部變成蒸汽。後者所需時間是前者的多少倍？' + NOLOSS[0] + DZ('lf lv'),
    r'Using the same heater of constant power, a piece of ice at 0 °C is completely melted. In another experiment, the same mass of water at 100 °C is completely changed into steam. How many times as long as the first process does the second process take? ' + NOLOSS[1] + DE('lf lv'),
    sf(r), [sf(1 / r), '2.00', '1.00'], 'D',
    r'$t=\dfrac{ml}{P}$，$m$ 及 $P$ 相同，$\dfrac{t_v}{t_f}=\dfrac{l_v}{l_f}=\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$。A：比例倒轉；B：誤用比熱容量之比；C：以為時間只取決於質量。' % sf(r),
    r'$t=\dfrac{ml}{P}$ with the same $m$ and $P$, so $\dfrac{t_v}{t_f}=\dfrac{l_v}{l_f}=\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$. A: ratio inverted; B: ratio of specific heat capacities used; C: assumes time depends on mass only.' % sf(r)))

# MC7 易：冷凍格凝固時間
m, Pw = 0.36, 150
t = m * LF / Pw
Q.append(mc(1,
    r'雪櫃的冷凍格以 150 W 的穩定速率從 0.36 kg、0 °C 的水中移走熱。水全部凝固成 0 °C 的冰需時多久？' + DZ('cw lf lv'),
    r'The freezer of a refrigerator removes heat at a steady rate of 150 W from 0.36 kg of water at 0 °C. How long does it take for all the water to freeze into ice at 0 °C?' + DE('cw lf lv'),
    sf(t / 60) + ' min', [sf(t / 3600) + ' min', sf(m * LV / Pw / 60) + ' min', sf(t) + ' min'], 'A',
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.36\times3.34\times10^{5}}{150}=%s$ s $=%s$ min。B：多除了一次 60；C：誤用汽化比潛熱；D：以秒計的數值寫成 min。' % (sf(t), sf(t / 60)),
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.36\times3.34\times10^{5}}{150}=%s$ s $=%s$ min. B: divided by 60 twice; C: latent heat of vaporization used; D: the value in seconds given the unit min.' % (sf(t), sf(t / 60))))

# MC8 易：冰 −20 °C → 0 °C 水
m = 0.10
E1, E2 = m * CI * 20, m * LF
Q.append(mc(1,
    r'把 0.10 kg、$-20$ °C 的冰變成 0 °C 的水，所需的能量是多少？' + DZ('ci cw lf'),
    r'How much energy is needed to change 0.10 kg of ice at $-20$ °C into water at 0 °C?' + DE('ci cw lf'),
    J(E1 + E2), [J(E2), J(m * CW * 20 + E2), J(E1)], 'C',
    r'升溫：$0.10(2100)(20)=%s$ J；熔解：$0.10(3.34\times10^{5})=%s$ J；合共 $%s$ J。A：漏了冰升溫一段；B：冰升溫誤用水的比熱容量；D：漏了熔解。' % (sf(E1), sf(E2), sci(E1 + E2)),
    r'Warming: $0.10(2100)(20)=%s$ J; melting: $0.10(3.34\times10^{5})=%s$ J; total $%s$ J. A: warming of the ice omitted; B: $c$ of water used for ice; D: melting omitted.' % (sf(E1), sf(E2), sci(E1 + E2))))

# MC9 易：判斷題：總時間減半
Q.append(mc(1,
    r'用電熱器把一些 $-10$ °C 的冰加熱，直至全部變成 100 °C 的蒸汽。假設沒有能量損失。下列哪些改變會令所需的總時間減半？\\(1) 改用功率加倍的電熱器\\(2) 冰的質量減半\\(3) 冰的初溫改為 $-5$ °C',
    r'Some ice at $-10$ °C is heated by a heater until it all becomes steam at 100 °C. Assume no energy loss. Which of the following changes would halve the total time needed?\\(1) using a heater of double the power\\(2) halving the mass of the ice\\(3) changing the initial temperature of the ice to $-5$ °C',
    st('12'), [st('1'), st('123'), st('3')], 'B',
    r'總能量 $E=m(c_\text{冰}\Delta T+l_f+c_\text{水}\Delta T+l_v)$，$t=E/P$。功率加倍或質量減半都令 $t$ 減半。(3) 只令冰升溫一段的能量減半，這段只佔總能量很小部分，總時間只稍為減少。',
    r'Total energy $E=m(c_\text{ice}\Delta T+l_f+c_\text{water}\Delta T+l_v)$ and $t=E/P$. Doubling $P$ or halving $m$ halves $t$. (3) only halves the energy for warming the ice, which is a very small part of the total, so the total time decreases only slightly.'))

# MC10 易：加熱曲線哪段用 mc_水ΔT
pts = [(0, -20), (1, 0), (5, 0), (8, 100), (12, 100)]
fcur = lambda L: curve(L, pts, 13, 1, -40, 120, 20, labs=[(0, -20, 'P', 'right'), (1, 0, 'Q', 'above left'), (5, 0, 'R', 'below right'), (8, 100, 'S', 'above left'), (12, 100, 'U', 'above')], xt=1, yt=1)
Q.append(mc(1,
    r'一些冰由 $-20$ °C 開始以恆定速率加熱，其溫度–時間線圖如下。計算線圖中哪一段所吸收的能量時，應使用 $E=mc_\text{水}\Delta T$？（$c_\text{水}$ 為水的比熱容量）',
    r'Some ice initially at $-20$ °C is heated at a constant rate. Its temperature–time graph is shown below. For which part of the graph should the energy absorbed be calculated using $E=mc_\text{water}\Delta T$? ($c_\text{water}$ is the specific heat capacity of water.)',
    'RS', ['PQ', 'QR', 'SU'], 'C',
    r'PQ：冰升溫，用 $c_\text{冰}$；QR：熔解，用 $ml_f$；RS：水由 0 °C 升至 100 °C，用 $mc_\text{水}\Delta T$；SU：沸騰，用 $ml_v$。',
    r'PQ: ice warming, use $c_\text{ice}$; QR: melting, use $ml_f$; RS: water heated from 0 °C to 100 °C, use $mc_\text{water}\Delta T$; SU: boiling, use $ml_v$.',
    **figs(fcur)))

# MC11 中：水壺加熱並煲走部分水
m, mb, Pw = 0.80, 0.10, 2000
E1, E2 = m * CW * 75, mb * LV
t = (E1 + E2) / Pw
Q.append(mc(2,
    r'一個 2000 W 的電熱水壺盛有 0.80 kg、25 °C 的水。水壺的自動開關壞了，水沸騰後仍繼續加熱，直至有 0.10 kg 的水變成蒸汽。由開始加熱計，共需時多久？' + NOLOSS[0] + DZ('cw lv'),
    r'A 2000 W electric kettle contains 0.80 kg of water at 25 °C. Its automatic switch is faulty, so heating continues after the water boils until 0.10 kg of water has changed into steam. How long does this take from the start of heating? ' + NOLOSS[1] + DE('cw lv'),
    sf(t) + ' s', [sf(E1 / Pw) + ' s', sf(E2 / Pw) + ' s', sf((E1 + m * LV) / Pw) + ' s'], 'D',
    r'升溫：$0.80(4200)(75)=%s$ J；汽化：$0.10(2.26\times10^{6})=%s$ J；$t=\dfrac{%s}{2000}=%s$ s。A：只計升溫；B：只計汽化；C：把全部 0.80 kg 水汽化。' % (sci(E1), sci(E2), sci(E1 + E2), sf(t)),
    r'Heating: $0.80(4200)(75)=%s$ J; vaporization: $0.10(2.26\times10^{6})=%s$ J; $t=\dfrac{%s}{2000}=%s$ s. A: heating only; B: vaporization only; C: all 0.80 kg vaporized.' % (sci(E1), sci(E2), sci(E1 + E2), sf(t))))

# MC12 中：0 °C 冰 → 100 °C 蒸汽
m = 0.050
E = m * (LF + CW * 100 + LV)
Q.append(mc(2,
    r'把 0.050 kg、0 °C 的冰全部變成 100 °C 的蒸汽，所需的總能量是多少？' + DZ('ci cw lf lv'),
    r'What is the total energy needed to change 0.050 kg of ice at 0 °C completely into steam at 100 °C?' + DE('ci cw lf lv'),
    J(E), [J(m * (CW * 100 + LV)), J(m * (LF + LV)), J(m * (LF + CI * 100 + LV))], 'A',
    r'$E=m(l_f+c_\text{水}\Delta T+l_v)=0.050(3.34\times10^{5}+4200\times100+2.26\times10^{6})=%s$ J。B：漏了熔解；C：漏了水升溫；D：水升溫誤用冰的比熱容量。' % sci(E),
    r'$E=m(l_f+c_\text{water}\Delta T+l_v)=0.050(3.34\times10^{5}+4200\times100+2.26\times10^{6})=%s$ J. B: melting omitted; C: heating of water omitted; D: $c$ of ice used for water.' % sci(E)))

# MC13 中：0 °C 水 → −18 °C 冰
m = 0.25
E1, E2 = m * LF, m * CI * 18
Q.append(mc(2,
    r'把 0.25 kg、0 °C 的水放入冷凍格，最後變成 $-18$ °C 的冰。冷凍格從中移走了多少熱？' + DZ('ci cw lf'),
    r'0.25 kg of water at 0 °C is put in a freezer and finally becomes ice at $-18$ °C. How much heat is removed by the freezer?' + DE('ci cw lf'),
    J(E1 + E2), [J(E1), J(E1 + m * CW * 18), J(E1 - E2)], 'D',
    r'凝固：$ml_f=%s$ J；冰降溫：$0.25(2100)(18)=%s$ J；合共 $%s$ J。A：漏了冰降溫；B：冰降溫誤用水的比熱容量；C：兩段相減。' % (sf(E1), sf(E2), sci(E1 + E2)),
    r'Freezing: $ml_f=%s$ J; cooling of ice: $0.25(2100)(18)=%s$ J; total $%s$ J. A: cooling of ice omitted; B: $c$ of water used for ice; C: the two terms subtracted.' % (sf(E1), sf(E2), sci(E1 + E2))))

# MC14 易：熔化後升溫至 40 °C 的時間
m, Pw = 0.15, 400
E1, E2 = m * LF, m * CW * 40
t = (E1 + E2) / Pw
Q.append(mc(1,
    r'一個 400 W 的電熱器把 0.15 kg、0 °C 的冰熔化，再把熔成的水加熱至 40 °C。共需時多久？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A 400 W heater melts 0.15 kg of ice at 0 °C and then heats the melted water to 40 °C. How long does this take altogether? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(t) + ' s', [sf(E1 / Pw) + ' s', sf(E2 / Pw) + ' s', sf((E1 + m * CI * 40) / Pw) + ' s'], 'A',
    r'$E=ml_f+mc_\text{水}\Delta T=%s+%s=%s$ J，$t=\dfrac{E}{P}=%s$ s。B：只計熔解；C：只計升溫；D：熔成的水升溫誤用冰的比熱容量。' % (sf(E1), sf(E2), sf(E1 + E2), sf(t)),
    r'$E=ml_f+mc_\text{water}\Delta T=%s+%s=%s$ J, $t=\dfrac{E}{P}=%s$ s. B: melting only; C: heating only; D: $c$ of ice used for the melted water.' % (sf(E1), sf(E2), sf(E1 + E2), sf(t))))

# MC15 中：0→100 °C 水的時間 ÷ 熔化時間
r = CW * 100 / LF
Q.append(mc(2,
    r'用同一個功率恆定的電熱器加熱一塊 0 °C 的冰，直至它變成 100 °C 的水（仍未沸騰）。水由 0 °C 升至 100 °C 所需的時間是冰熔化所需時間的多少倍？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A piece of ice at 0 °C is heated by a heater of constant power until it becomes water at 100 °C (not yet boiling). How many times as long as the melting stage is the time taken for the water to rise from 0 °C to 100 °C? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(r), [sf(1 / r), sf(CI * 100 / LF), sf(LV / LF)], 'B',
    r'$\dfrac{t_2}{t_1}=\dfrac{mc_\text{水}(100)}{ml_f}=\dfrac{4200\times100}{3.34\times10^{5}}=%s$。A：比例倒轉；C：誤用冰的比熱容量；D：誤把沸騰階段當作第二段。' % sf(r),
    r'$\dfrac{t_2}{t_1}=\dfrac{mc_\text{water}(100)}{ml_f}=\dfrac{4200\times100}{3.34\times10^{5}}=%s$. A: ratio inverted; C: $c$ of ice used; D: the boiling stage was taken as the second stage.' % sf(r)))

# MC16 中：冰 −10 → 0 °C 水，1000 W
m, Pw = 0.30, 1000
E1, E2 = m * CI * 10, m * LF
t = (E1 + E2) / Pw
Q.append(mc(2,
    r'一個 1000 W 的電熱器把 0.30 kg、$-10$ °C 的冰變成 0 °C 的水。所需時間是多少？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A 1000 W heater changes 0.30 kg of ice at $-10$ °C into water at 0 °C. How long does this take? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(t) + ' s', [sf(E2 / Pw) + ' s', sf((m * CW * 10 + E2) / Pw) + ' s', sf(E1 / Pw) + ' s'], 'C',
    r'$E=0.30(2100)(10)+0.30(3.34\times10^{5})=%s$ J，$t=%s$ s。A：漏了冰升溫；B：冰升溫誤用水的比熱容量；D：漏了熔解。' % (sci(E1 + E2), sf(t)),
    r'$E=0.30(2100)(10)+0.30(3.34\times10^{5})=%s$ J, $t=%s$ s. A: warming of ice omitted; B: $c$ of water used for ice; D: melting omitted.' % (sci(E1 + E2), sf(t))))

# MC17 中：由線圖求功率，再求煲走部分水的時間
m = 0.20
Pw = m * CW * 80 / 120
mb = 0.050
t = mb * LV / Pw
pts = [(0, 20), (2, 100), (6, 100)]
fcur = lambda L: curve(L, pts, 6, 0.5, 0, 120, 10, xt=2, yt=2, labs=[(2, 100, '', 'above')], dash=[(2, 100)])
Q.append(mc(2,
    r'一個功率恆定的電熱器把 0.20 kg、20 °C 的水加熱，水的溫度–時間線圖如下。水沸騰後，再要多久才有 0.050 kg 的水變成蒸汽？' + NOLOSS[0] + DZ('cw lf lv'),
    r'A heater of constant power heats 0.20 kg of water from 20 °C. The temperature–time graph of the water is shown below. After the water starts to boil, how much longer does it take for 0.050 kg of the water to change into steam? ' + NOLOSS[1] + DE('cw lf lv'),
    sf(t / 60) + ' min', [sf(m * LV / Pw / 60) + ' min', sf(mb * LF / Pw / 60) + ' min', sf(mb * LV / (m * CW * 100 / 120) / 60) + ' min'], 'A',
    r'由線圖，水在 2.0 min 內由 20 °C 升至 100 °C：$P=\dfrac{0.20(4200)(80)}{120}=%s$ W。$t=\dfrac{0.050(2.26\times10^{6})}{%s}=%s$ s $=%s$ min。B：把 0.20 kg 全部汽化；C：誤用熔解比潛熱；D：求 $P$ 時溫度變化誤用 100 °C。' % (sf(Pw), sf(Pw), sf(t), sf(t / 60)),
    r'From the graph, the water rises from 20 °C to 100 °C in 2.0 min: $P=\dfrac{0.20(4200)(80)}{120}=%s$ W. $t=\dfrac{0.050(2.26\times10^{6})}{%s}=%s$ s $=%s$ min. B: all 0.20 kg vaporized; C: latent heat of fusion used; D: temperature change taken as 100 °C when finding $P$.' % (sf(Pw), sf(Pw), sf(t), sf(t / 60)),
    **figs(fcur)))

# MC18 中：冷凍格：25 °C 水 → 0 °C 冰
m, Pw = 0.20, 90
E1, E2 = m * CW * 25, m * LF
t = (E1 + E2) / Pw
Q.append(mc(2,
    r'把 0.20 kg、25 °C 的水放入冷凍格。冷凍格以 90 W 的穩定速率從水中移走熱。由放入起計，要多久水才全部變成 0 °C 的冰？' + DZ('ci cw lf'),
    r'0.20 kg of water at 25 °C is put in a freezer, which removes heat from it at a steady rate of 90 W. How long after it is put in does the water become ice at 0 °C completely?' + DE('ci cw lf'),
    sf(t / 60) + ' min', [sf(E2 / Pw / 60) + ' min', sf(E1 / Pw / 60) + ' min', sf((m * CI * 25 + E2) / Pw / 60) + ' min'], 'C',
    r'水降溫：$0.20(4200)(25)=%s$ J；凝固：$0.20(3.34\times10^{5})=%s$ J；$t=\dfrac{%s}{90}=%s$ s $=%s$ min。A：只計凝固；B：只計降溫；D：水降溫誤用冰的比熱容量。' % (sf(E1), sf(E2), sf(E1 + E2), sf(t), sf(t / 60)),
    r'Cooling of water: $0.20(4200)(25)=%s$ J; freezing: $0.20(3.34\times10^{5})=%s$ J; $t=\dfrac{%s}{90}=%s$ s $=%s$ min. A: freezing only; B: cooling only; D: $c$ of ice used for water.' % (sf(E1), sf(E2), sf(E1 + E2), sf(t), sf(t / 60))))

# MC19 中：判斷題：各段能量比較
Q.append(mc(2,
    r'考慮把等質量的冰或水作下列各項變化。下列哪些陳述是正確的？\\(1) 把 100 °C 的水全部變成蒸汽所需的能量，多於把 0 °C 的冰全部熔化所需的能量。\\(2) 把 0 °C 的水加熱至 100 °C 所需的能量，多於把 0 °C 的冰全部熔化所需的能量。\\(3) 把冰由 $-10$ °C 加熱至 0 °C 所需的能量，多於把水由 0 °C 加熱至 10 °C 所需的能量。' + DZ('ci cw lf lv'),
    r'Consider the following changes for equal masses of ice or water. Which of the following statements are correct?\\(1) The energy needed to change water at 100 °C completely into steam is greater than that needed to melt ice at 0 °C completely.\\(2) The energy needed to heat water from 0 °C to 100 °C is greater than that needed to melt ice at 0 °C completely.\\(3) The energy needed to heat ice from $-10$ °C to 0 °C is greater than that needed to heat water from 0 °C to 10 °C.' + DE('ci cw lf lv'),
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'每 kg：(1) $l_v=2.26\times10^{6}$ J $>l_f=3.34\times10^{5}$ J，正確；(2) $c_\text{水}\times100=4.20\times10^{5}$ J $>3.34\times10^{5}$ J，正確；(3) $2100\times10=2.10\times10^{4}$ J $<4200\times10=4.20\times10^{4}$ J，錯誤。',
    r'Per kg: (1) $l_v=2.26\times10^{6}$ J $>l_f=3.34\times10^{5}$ J, correct; (2) $c_\text{water}\times100=4.20\times10^{5}$ J $>3.34\times10^{5}$ J, correct; (3) $2100\times10=2.10\times10^{4}$ J $<4200\times10=4.20\times10^{4}$ J, incorrect.'))

# MC20 中：120 °C 蒸汽冷卻並凝結
m = 0.020
E1, E2 = m * CS * 20, m * LV
Q.append(mc(2,
    r'0.020 kg、120 °C 的蒸汽冷卻，最後全部凝結成 100 °C 的水。共放出多少能量？' + DZ('cs cw lv'),
    r'0.020 kg of steam at 120 °C cools and finally condenses completely into water at 100 °C. How much energy is released in total?' + DE('cs cw lv'),
    J(E1 + E2), [J(E2), J(m * CW * 20 + E2), J(E1)], 'B',
    r'蒸汽降溫：$0.020(2000)(20)=%s$ J；凝結：$0.020(2.26\times10^{6})=%s$ J；合共 $%s$ J。A：漏了蒸汽降溫；C：蒸汽降溫誤用水的比熱容量；D：漏了凝結。' % (sf(E1), sf(E2), sci(E1 + E2)),
    r'Cooling of steam: $0.020(2000)(20)=%s$ J; condensing: $0.020(2.26\times10^{6})=%s$ J; total $%s$ J. A: cooling of steam omitted; C: $c$ of water used for steam; D: condensing omitted.' % (sf(E1), sf(E2), sci(E1 + E2))))

# MC21 中：由總時間求功率
m, tt = 0.40, 360
E1, E2 = m * LF, m * CW * 50
Pw = (E1 + E2) / tt
Q.append(mc(2,
    r'一個電熱器在 6.0 min 內把 0.40 kg、0 °C 的冰全部熔化，並把熔成的水加熱至 50 °C。電熱器的功率是多少？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A heater melts 0.40 kg of ice at 0 °C completely and then heats the melted water to 50 °C in 6.0 min. What is the power of the heater? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(Pw) + ' W', [sf(E1 / tt) + ' W', sf(E2 / tt) + ' W', '$%s$ W' % sci((E1 + E2) / 6)], 'D',
    r'$E=0.40(3.34\times10^{5})+0.40(4200)(50)=%s$ J；$P=\dfrac{E}{t}=\dfrac{%s}{360}=%s$ W。A：只計熔解；B：只計升溫；C：時間未轉為 s。' % (sci(E1 + E2), sci(E1 + E2), sf(Pw)),
    r'$E=0.40(3.34\times10^{5})+0.40(4200)(50)=%s$ J; $P=\dfrac{E}{t}=\dfrac{%s}{360}=%s$ W. A: melting only; B: heating only; C: time not converted to s.' % (sci(E1 + E2), sci(E1 + E2), sf(Pw))))

# MC22 中：由時間求冰的質量
Pw, tt = 800, 300
per = LF + CW * 20
m = Pw * tt / per
Q.append(mc(2,
    r'一個 800 W 的電熱器在 5.0 min 內把一些 0 °C 的冰變成 20 °C 的水。冰的質量是多少？' + NOLOSS[0] + DZ('ci cw lf'),
    r'An 800 W heater changes some ice at 0 °C into water at 20 °C in 5.0 min. What is the mass of the ice? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(m) + ' kg', [sf(Pw * tt / LF) + ' kg', sf(Pw * tt / (CW * 20)) + ' kg', '$%s$ kg' % sci(Pw * 5 / per)], 'B',
    r'$Pt=m(l_f+c_\text{水}\Delta T)$：$800(300)=m(3.34\times10^{5}+4200\times20)$，$m=%s$ kg。A：漏了升溫；C：漏了熔解；D：時間未轉為 s。' % sf(m),
    r'$Pt=m(l_f+c_\text{water}\Delta T)$: $800(300)=m(3.34\times10^{5}+4200\times20)$, $m=%s$ kg. A: heating omitted; C: melting omitted; D: time not converted to s.' % sf(m)))

# MC23 中：蒸汽凝結放出的能量可熔多少冰
ms = 0.10
mi = ms * LV / LF
Q.append(mc(2,
    r'0.10 kg、100 °C 的蒸汽凝結成 100 °C 的水時放出的能量，最多可以把多少 0 °C 的冰熔成 0 °C 的水？' + DZ('lf lv'),
    r'The energy released when 0.10 kg of steam at 100 °C condenses into water at 100 °C is used to melt ice at 0 °C into water at 0 °C. What is the maximum mass of ice that can be melted?' + DE('lf lv'),
    sf(mi) + ' kg', [sf(ms * LF / LV) + ' kg', sf(ms * LV / (LF + CW * 100)) + ' kg', sf(ms * (LV + CW * 100) / LF) + ' kg'], 'C',
    r'$m_\text{冰}l_f=m_\text{汽}l_v$，$m_\text{冰}=\dfrac{0.10\times2.26\times10^{6}}{3.34\times10^{5}}=%s$ kg。A：比例倒轉；B：多計了冰水升溫至 100 °C（題目只要求熔成 0 °C 的水）；D：多計了凝結成的水由 100 °C 冷卻至 0 °C 放出的能量（題目只計凝結）。' % sf(mi),
    r'$m_\text{ice}l_f=m_\text{steam}l_v$, $m_\text{ice}=\dfrac{0.10\times2.26\times10^{6}}{3.34\times10^{5}}=%s$ kg. A: ratio inverted; B: also heats the melted water to 100 °C, which is not required; D: also counts the energy released as the condensed water cools from 100 °C to 0 °C (only condensation is involved).' % sf(mi)))

# MC24 易：哪一段時間最短
Q.append(mc(1,
    r'一個功率恆定的電熱器把一些 $-40$ °C 的冰加熱，直至全部變成 100 °C 的蒸汽。下列哪一段所需的時間最短？' + NOLOSS[0] + DZ('ci cw lf lv'),
    r'A heater of constant power heats some ice at $-40$ °C until it all becomes steam at 100 °C. Which of the following stages takes the shortest time? ' + NOLOSS[1] + DE('ci cw lf lv'),
    ('冰由 $-40$ °C 升至 0 °C', 'the ice warming from $-40$ °C to 0 °C'),
    [('冰在 0 °C 熔化', 'the ice melting at 0 °C'), ('水由 0 °C 升至 100 °C', 'the water warming from 0 °C to 100 °C'), ('水在 100 °C 沸騰', 'the water boiling at 100 °C')], 'A',
    r'每 kg 所需能量：冰升溫 $2100\times40=8.40\times10^{4}$ J；熔化 $3.34\times10^{5}$ J；水升溫 $4.20\times10^{5}$ J；沸騰 $2.26\times10^{6}$ J。$P$ 恆定，能量最少的一段時間最短。',
    r'Energy per kg: ice warming $2100\times40=8.40\times10^{4}$ J; melting $3.34\times10^{5}$ J; water warming $4.20\times10^{5}$ J; boiling $2.26\times10^{6}$ J. With constant $P$, the stage needing the least energy takes the shortest time.'))

# MC25 難：冰 −10 °C 至一半水汽化
m, Pw = 0.20, 1500
E = m * CI * 10 + m * LF + m * CW * 100 + 0.5 * m * LV
t = E / Pw
Q.append(mc(3,
    r'一個 1500 W 的電熱器把 0.20 kg、$-10$ °C 的冰加熱。由開始加熱起計，要多久才有一半的水變成蒸汽？' + NOLOSS[0] + DZ('ci cw lf lv'),
    r'A 1500 W heater heats 0.20 kg of ice at $-10$ °C. How long after heating starts has half of the water changed into steam? ' + NOLOSS[1] + DE('ci cw lf lv'),
    sf(t) + ' s', [sf((E + 0.5 * m * LV) / Pw) + ' s', sf((E - m * CI * 10) / Pw) + ' s', sf((E - 0.5 * m * LV) / Pw) + ' s'], 'D',
    r'$E=0.20[2100(10)+3.34\times10^{5}+4200(100)]+0.10(2.26\times10^{6})=%s$ J，$t=%s$ s。A：全部水都汽化；B：漏了冰升溫；C：漏了汽化。' % (sci(E), sf(t)),
    r'$E=0.20[2100(10)+3.34\times10^{5}+4200(100)]+0.10(2.26\times10^{6})=%s$ J, $t=%s$ s. A: all the water vaporized; B: warming of ice omitted; C: vaporization omitted.' % (sci(E), sf(t))))

# MC26 難：熔化後再加熱一半時間
dT = LF / (2 * CW)
Q.append(mc(3,
    r'一個功率恆定的電熱器把一塊 0 °C 的冰全部熔化，需時 4.0 min。熔成的水（0 °C）再用同一電熱器加熱 2.0 min。水的末溫是多少？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A heater of constant power takes 4.0 min to melt a piece of ice at 0 °C completely. The melted water (at 0 °C) is then heated by the same heater for another 2.0 min. What is the final temperature of the water? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(dT) + ' °C', [sf(2 * dT) + ' °C', sf(dT / 2) + ' °C', '100 °C'], 'A',
    r'熔化：$P(240)=ml_f$；升溫：$P(120)=mc_\text{水}\Delta T$。兩式相除：$\Delta T=\dfrac{l_f}{2c_\text{水}}=\dfrac{3.34\times10^{5}}{2(4200)}=%s$ °C。B：忽略了加熱時間只有熔化時間的一半；C：時間比誤用 1:4；D：以為能量足以令水沸騰。' % sf(dT),
    r'Melting: $P(240)=ml_f$; heating: $P(120)=mc_\text{water}\Delta T$. Dividing: $\Delta T=\dfrac{l_f}{2c_\text{water}}=\dfrac{3.34\times10^{5}}{2(4200)}=%s$ °C. B: ignores that the heating time is only half the melting time; C: time ratio wrongly taken as 1:4; D: assumed the water would reach boiling.' % sf(dT)))

# MC27 難：水壺開 5.0 min，煲走多少水
m, Pw, tt = 1.5, 2200, 300
E = Pw * tt
Eh = m * CW * 82
mb = (E - Eh) / LV
Q.append(mc(3,
    r'一個 2200 W 的電熱水壺盛有 1.5 kg、18 °C 的水。水壺開動了 5.0 min（水沸騰後沒有自動關掉）。在這段時間內，有多少水變成蒸汽？' + NOLOSS[0] + DZ('cw lf lv'),
    r'A 2200 W electric kettle contains 1.5 kg of water at 18 °C. The kettle is switched on for 5.0 min (it does not switch off after the water boils). What mass of water changes into steam during this time? ' + NOLOSS[1] + DE('cw lf lv'),
    sf(mb * 1000) + ' g', [sf(E / LV * 1000) + ' g', sf((E - Eh) / LF * 1000) + ' g', sf((E - m * CW * 100) / LV * 1000) + ' g'], 'C',
    r'總能量 $2200(300)=%s$ J；升溫至 100 °C：$1.5(4200)(82)=%s$ J；餘下 $%s$ J 用於汽化：$m=\dfrac{%s}{2.26\times10^{6}}=%s$ kg $=%s$ g。A：沒有扣除升溫所需能量；B：誤用熔解比潛熱；D：溫度變化誤用 100 °C。' % (sci(E), sci(Eh), sci(E - Eh), sci(E - Eh), sf(mb), sf(mb * 1000)),
    r'Total energy $2200(300)=%s$ J; heating to 100 °C: $1.5(4200)(82)=%s$ J; the remaining $%s$ J vaporizes water: $m=\dfrac{%s}{2.26\times10^{6}}=%s$ kg $=%s$ g. A: energy for heating not subtracted; B: latent heat of fusion used; D: temperature change taken as 100 °C.' % (sci(E), sci(Eh), sci(E - Eh), sci(E - Eh), sf(mb), sf(mb * 1000))))

# MC28 中：由冷凍格取出的冰完全熔化時間
m, Pw = 0.050, 200
E1, E2 = m * CI * 16, m * LF
t = (E1 + E2) / Pw
Q.append(mc(2,
    r'一塊 0.050 kg 的冰從冷凍格取出時溫度為 $-16$ °C。用一個 200 W 的電熱器加熱它，要多久冰才全部熔化？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A 0.050 kg ice cube is taken out of a freezer at $-16$ °C. It is heated by a 200 W heater. How long does it take for the ice to melt completely? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(t) + ' s', [sf(E2 / Pw) + ' s', sf((m * CW * 16 + E2) / Pw) + ' s', sf(E1 / Pw) + ' s'], 'B',
    r'$E=0.050(2100)(16)+0.050(3.34\times10^{5})=%s$ J，$t=%s$ s。A：漏了冰升溫；C：冰升溫誤用水的比熱容量；D：只計至冰剛開始熔化。' % (sf(E1 + E2), sf(t)),
    r'$E=0.050(2100)(16)+0.050(3.34\times10^{5})=%s$ J, $t=%s$ s. A: warming of ice omitted; C: $c$ of water used for ice; D: only up to the moment the ice starts to melt.' % (sf(E1 + E2), sf(t))))

# MC29 中：冰熔化時間是冰升溫時間的多少倍
r = LF / (CI * 20)
Q.append(mc(2,
    r'用功率恆定的電熱器加熱一塊 $-20$ °C 的冰。冰在 0 °C 熔化所需的時間，是冰由 $-20$ °C 升至 0 °C 所需時間的多少倍？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A piece of ice at $-20$ °C is heated by a heater of constant power. How many times as long as the time for the ice to warm from $-20$ °C to 0 °C is the time for it to melt at 0 °C? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(r), [sf(LF / (CW * 20)), sf(1 / r), sf(2 * r)], 'C',
    r'$\dfrac{t_\text{熔}}{t_\text{升}}=\dfrac{ml_f}{mc_\text{冰}\Delta T}=\dfrac{3.34\times10^{5}}{2100\times20}=%s$。A：誤用水的比熱容量；B：比例倒轉；D：多乘 2。' % sf(r),
    r'$\dfrac{t_\text{melt}}{t_\text{warm}}=\dfrac{ml_f}{mc_\text{ice}\Delta T}=\dfrac{3.34\times10^{5}}{2100\times20}=%s$. A: $c$ of water used; B: ratio inverted; D: multiplied by 2 wrongly.' % sf(r)))

# MC30 中：蒸汽燙傷 vs 沸水
r = (LV + CW * 63) / (CW * 63)
Q.append(mc(2,
    r'5.0 g、100 °C 的蒸汽落在皮膚上，凝結後冷卻至 37 °C。另 5.0 g、100 °C 的沸水落在皮膚上，冷卻至 37 °C。蒸汽放出的能量是沸水的多少倍？' + DZ('cw lv'),
    r'5.0 g of steam at 100 °C lands on the skin, condenses and cools to 37 °C. Another 5.0 g of boiling water at 100 °C lands on the skin and cools to 37 °C. How many times as much energy does the steam release as the boiling water?' + DE('cw lv'),
    sf(r), [sf(LV / (CW * 63)), sf(LV / (CW * 100)), sf((LV + CW * 63) / (CW * 37))], 'D',
    r'$\dfrac{ml_v+mc(63)}{mc(63)}=\dfrac{2.26\times10^{6}+4200(63)}{4200(63)}=%s$。A：蒸汽一方漏了冷卻一段；B：溫度變化誤用 100 °C 並漏了冷卻；C：溫度變化誤用 37 °C。' % sf(r),
    r'$\dfrac{ml_v+mc(63)}{mc(63)}=\dfrac{2.26\times10^{6}+4200(63)}{4200(63)}=%s$. A: cooling of the condensed steam omitted; B: $\Delta T$ taken as 100 °C and cooling omitted; C: $\Delta T$ taken as 37 °C.' % sf(r)))

# MC31 中：焦耳計讀數
m = 0.080
E = m * CI * 5 + m * LF + m * CW * 15
Q.append(mc(2,
    r'把 0.080 kg、$-5$ °C 的冰變成 15 °C 的水，電熱器所接的焦耳計讀數最少要增加多少？' + DZ('ci cw lf'),
    r'0.080 kg of ice at $-5$ °C is changed into water at 15 °C by a heater connected to a joulemeter. What is the minimum increase in the joulemeter reading?' + DE('ci cw lf'),
    J(E), [J(E - m * CI * 5), J(m * CW * 5 + m * LF + m * CW * 15), J(m * CI * 5 + m * CW * 15)], 'A',
    r'$E=0.080[2100(5)+3.34\times10^{5}+4200(15)]=%s$ J。B：漏了冰升溫；C：冰升溫誤用水的比熱容量；D：漏了熔解。' % sci(E),
    r'$E=0.080[2100(5)+3.34\times10^{5}+4200(15)]=%s$ J. B: warming of ice omitted; C: $c$ of water used for ice; D: melting omitted.' % sci(E)))

# MC32 易：水 60 °C → 全部汽化
m = 0.20
E = m * CW * 40 + m * LV
Q.append(mc(1,
    r'把 0.20 kg、60 °C 的水加熱，直至全部變成 100 °C 的蒸汽。所需的能量是多少？' + DZ('cw lv'),
    r'0.20 kg of water at 60 °C is heated until it all becomes steam at 100 °C. How much energy is needed?' + DE('cw lv'),
    J(E), [J(m * LV), J(m * CW * 100 + m * LV), J(m * CW * 40)], 'B',
    r'$E=0.20(4200)(40)+0.20(2.26\times10^{6})=%s$ J。A：只計汽化；C：溫度變化誤用 100 °C；D：只計升溫。' % sci(E),
    r'$E=0.20(4200)(40)+0.20(2.26\times10^{6})=%s$ J. A: vaporization only; C: temperature change taken as 100 °C; D: heating only.' % sci(E)))

# MC33 易：10 °C 水 → 0 °C 冰
m = 0.50
E1, E2 = m * CW * 10, m * LF
Q.append(mc(1,
    r'把 0.50 kg、10 °C 的水變成 0 °C 的冰，需要從水中移走多少熱？' + DZ('ci cw lf'),
    r'How much heat must be removed from 0.50 kg of water at 10 °C to change it into ice at 0 °C?' + DE('ci cw lf'),
    J(E1 + E2), [J(E2), J(E1), J(E2 - E1)], 'C',
    r'降溫：$0.50(4200)(10)=%s$ J；凝固：$0.50(3.34\times10^{5})=%s$ J；合共 $%s$ J。A：只計凝固；B：只計降溫；D：兩段相減。' % (sf(E1), sci(E2), sci(E1 + E2)),
    r'Cooling: $0.50(4200)(10)=%s$ J; freezing: $0.50(3.34\times10^{5})=%s$ J; total $%s$ J. A: freezing only; B: cooling only; D: the two terms subtracted.' % (sf(E1), sci(E2), sci(E1 + E2))))

# MC34 易：哪一項數據不需要
Q.append(mc(1,
    r'一名學生要計算一個電熱器把一些 $-5$ °C 的冰變成 30 °C 的水所需的時間。他已知道冰的質量。下列哪一項數據是他不需要的？',
    r'A student wants to calculate the time needed for a heater to change some ice at $-5$ °C into water at 30 °C. The mass of the ice is known. Which of the following data is NOT needed?',
    ('水的汽化比潛熱', 'the specific latent heat of vaporization of water'),
    [('冰的比熱容量', 'the specific heat capacity of ice'), ('冰的熔解比潛熱', 'the specific latent heat of fusion of ice'), ('電熱器的功率', 'the power of the heater')], 'D',
    r'過程包括冰升溫（$c_\text{冰}$）、熔解（$l_f$）及水升溫（$c_\text{水}$），再用 $t=E/P$。水沒有沸騰，所以不需要汽化比潛熱。',
    r'The process involves warming the ice ($c_\text{ice}$), melting ($l_f$) and warming the water ($c_\text{water}$), then $t=E/P$. The water does not boil, so the latent heat of vaporization is not needed.'))

# MC35 中：由熔化時間推算沸騰時間
t1 = 200
t2 = t1 * LV / LF
Q.append(mc(2,
    r'一個功率恆定的電熱器把一些 0 °C 的冰全部熔化，需時 200 s。若用同一電熱器把等質量、100 °C 的水全部變成蒸汽，需時多久？' + NOLOSS[0] + DZ('cw lf lv'),
    r'A heater of constant power takes 200 s to melt some ice at 0 °C completely. How long would the same heater take to change the same mass of water at 100 °C completely into steam? ' + NOLOSS[1] + DE('cw lf lv'),
    '$%s$ s' % sci(t2), [sf(t1 * LF / LV) + ' s', sf(t1 * CW * 100 / LF) + ' s', '$%s$ s' % sci(t1 + t2)], 'B',
    r'$t\propto l$：$t_v=200\times\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$ s。A：比例倒轉；C：求的是水由 0 °C 升至 100 °C 的時間；D：把熔化時間也加了進去。' % sci(t2),
    r'$t\propto l$: $t_v=200\times\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$ s. A: ratio inverted; C: that is the time to heat the water from 0 °C to 100 °C; D: the melting time was added as well.' % sci(t2)))

# MC36 中：冰升溫 30 s，求熔化時間
t1 = 30
t2 = t1 * LF / (CI * 10)
Q.append(mc(2,
    r'用功率恆定的電熱器加熱一塊 $-10$ °C 的冰，冰需時 30 s 升至 0 °C。冰之後全部熔化還需要多少時間？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A piece of ice at $-10$ °C is heated by a heater of constant power. It takes 30 s to reach 0 °C. How much more time is needed for the ice to melt completely? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(t2) + ' s', [sf(t1 * LF / (CW * 10)) + ' s', sf(t1 * CI * 10 / LF) + ' s', sf(t1 + t2) + ' s'], 'C',
    r'$\dfrac{t_2}{t_1}=\dfrac{ml_f}{mc_\text{冰}\Delta T}$：$t_2=30\times\dfrac{3.34\times10^{5}}{2100\times10}=%s$ s。A：誤用水的比熱容量；B：比例倒轉；D：題目問「還需要」的時間，不應加上首 30 s。' % sf(t2),
    r'$\dfrac{t_2}{t_1}=\dfrac{ml_f}{mc_\text{ice}\Delta T}$: $t_2=30\times\dfrac{3.34\times10^{5}}{2100\times10}=%s$ s. A: $c$ of water used; B: ratio inverted; D: the question asks for the extra time, so the first 30 s should not be added.' % sf(t2)))

# MC37 中：有 25% 能量損失
m, Pw, eff = 0.30, 1000, 0.75
E = m * LF + m * CW * 20
t = E / (Pw * eff)
Q.append(mc(2,
    r'一個 1000 W 的電熱器所供給的能量中，只有 75% 被冰（或冰熔成的水）吸收。用它把 0.30 kg、0 °C 的冰變成 20 °C 的水，需時多久？' + DZ('ci cw lf'),
    r'Only 75% of the energy supplied by a 1000 W heater is absorbed by the ice (or the melted water). How long does it take to change 0.30 kg of ice at 0 °C into water at 20 °C?' + DE('ci cw lf'),
    sf(t) + ' s', [sf(E / Pw) + ' s', sf(E / (Pw * 1.25)) + ' s', sf(m * LF / (Pw * eff)) + ' s'], 'A',
    r'$E=0.30(3.34\times10^{5})+0.30(4200)(20)=%s$ J；有用功率 $=0.75\times1000=750$ W；$t=%s$ s。B：沒有考慮能量損失；C：把功率乘以 1.25；D：漏了熔成的水升溫。' % (sci(E), sf(t)),
    r'$E=0.30(3.34\times10^{5})+0.30(4200)(20)=%s$ J; useful power $=0.75\times1000=750$ W; $t=%s$ s. B: energy loss ignored; C: power multiplied by 1.25; D: heating of the melted water omitted.' % (sci(E), sf(t))))

# MC38 中：等時間：熔冰 vs 加熱水
mi = 0.30
mw = mi * LF / (CW * 80)
Q.append(mc(2,
    r'同一個電熱器把 0.30 kg、0 °C 的冰全部熔化所需的時間，與把 $m$ kg、20 °C 的水加熱至 100 °C（未沸騰）所需的時間相同。$m$ 是多少？' + NOLOSS[0] + DZ('ci cw lf'),
    r'The time taken by a heater to melt 0.30 kg of ice at 0 °C completely is the same as the time it takes to heat $m$ kg of water from 20 °C to 100 °C (not boiling). What is $m$? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(mw), [sf(mi * LF / (CW * 100)), sf(mi * CW * 80 / LF), sf(mi * LF / (CI * 80))], 'D',
    r'$m_\text{冰}l_f=m c_\text{水}\Delta T$：$m=\dfrac{0.30(3.34\times10^{5})}{4200(80)}=%s$。A：溫度變化誤用 100 °C；B：比例倒轉；C：誤用冰的比熱容量。' % sf(mw),
    r'$m_\text{ice}l_f=mc_\text{water}\Delta T$: $m=\dfrac{0.30(3.34\times10^{5})}{4200(80)}=%s$. A: $\Delta T$ taken as 100 °C; B: ratio inverted; C: $c$ of ice used.' % sf(mw)))

# MC39 中：0 °C 冰 → 100 °C 蒸汽，以 min 計
m, Pw = 0.25, 1500
E = m * (LF + CW * 100 + LV)
t = E / Pw
Q.append(mc(2,
    r'一個 1.5 kW 的電熱器把 0.25 kg、0 °C 的冰加熱，直至全部變成 100 °C 的蒸汽。所需時間是多少？' + NOLOSS[0] + DZ('ci cw lf lv'),
    r'A 1.5 kW heater heats 0.25 kg of ice at 0 °C until it all becomes steam at 100 °C. How long does this take? ' + NOLOSS[1] + DE('ci cw lf lv'),
    sf(t / 60) + ' min', [sf(m * LV / Pw / 60) + ' min', sf(m * (LF + CW * 100) / Pw / 60) + ' min', sf(t) + ' min'], 'A',
    r'$E=0.25(3.34\times10^{5}+4200\times100+2.26\times10^{6})=%s$ J；$t=\dfrac{%s}{1500}=%s$ s $=%s$ min。B：只計汽化；C：漏了汽化；D：以秒計的數值寫成 min。' % (sci(E), sci(E), sf(t), sf(t / 60)),
    r'$E=0.25(3.34\times10^{5}+4200\times100+2.26\times10^{6})=%s$ J; $t=\dfrac{%s}{1500}=%s$ s $=%s$ min. B: vaporization only; C: vaporization omitted; D: the value in seconds given the unit min.' % (sci(E), sci(E), sf(t), sf(t / 60))))

# MC40 中：由線圖求 l_f
pts = [(0, -20), (1, 0), (9, 0), (11, 20)]
rr = 2100 * 20 * 8
fcur = lambda L: curve(L, pts, 12, 1, -30, 30, 10, labs=[(1, 0, 'Q', 'above left'), (9, 0, 'R', 'below right')], dash=[(9, 0)])
Q.append(mc(2,
    r'一塊冰由 $-20$ °C 開始用功率恆定的電熱器加熱，其溫度–時間線圖如下。由線圖可求得冰的熔解比潛熱是多少？' + NOLOSS[0] + DZ('ci'),
    r'A piece of ice initially at $-20$ °C is heated by a heater of constant power. Its temperature–time graph is shown below. What is the specific latent heat of fusion of ice deduced from the graph? ' + NOLOSS[1] + DE('ci'),
    r'$%s$ J kg$^{-1}$' % sci(rr), [r'$%s$ J kg$^{-1}$' % sci(4200 * 20 * 8), r'$%s$ J kg$^{-1}$' % sci(2100 * 20 * 9), r'$%s$ J kg$^{-1}$' % sci(2100 * 20)], 'B',
    r'冰升溫用 1 min，熔化（QR）用 8 min。$\dfrac{ml_f}{mc_\text{冰}(20)}=\dfrac{8}{1}$，$l_f=8\times2100\times20=%s$ J kg$^{-1}$。A：誤用水的比熱容量；C：熔化時間誤讀為 9 min；D：沒有乘以時間比。' % sci(rr),
    r'Warming the ice takes 1 min and melting (QR) takes 8 min. $\dfrac{ml_f}{mc_\text{ice}(20)}=\dfrac{8}{1}$, $l_f=8\times2100\times20=%s$ J kg$^{-1}$. A: $c$ of water used; C: melting time misread as 9 min; D: the time ratio not applied.' % sci(rr),
    **figs(fcur)))

# MC41 中：沸騰所佔能量百分比
pct = LV / (LF + CW * 100 + LV) * 100
Q.append(mc(2,
    r'把一些 0 °C 的冰變成 100 °C 的蒸汽。沸騰階段所需的能量約佔總能量的百分之幾？' + DZ('cw lf lv'),
    r'Some ice at 0 °C is changed into steam at 100 °C. About what percentage of the total energy is needed for the boiling stage?' + DE('cw lf lv'),
    sf(pct) + '%', [sf(LF / (LF + CW * 100 + LV) * 100) + '%', sf(CW * 100 / (LF + CW * 100 + LV) * 100) + '%', sf(LV / (LF + LV) * 100) + '%'], 'C',
    r'每 kg：$3.34\times10^{5}+4.20\times10^{5}+2.26\times10^{6}=3.014\times10^{6}$ J；沸騰佔 $\dfrac{2.26\times10^{6}}{3.014\times10^{6}}=%s\%%$。A：熔解所佔百分比；B：水升溫所佔百分比；D：漏了水升溫一段。' % sf(pct),
    r'Per kg: $3.34\times10^{5}+4.20\times10^{5}+2.26\times10^{6}=3.014\times10^{6}$ J; boiling takes $\dfrac{2.26\times10^{6}}{3.014\times10^{6}}=%s\%%$. A: percentage for melting; B: percentage for heating the water; D: heating of water omitted.' % sf(pct)))

# MC42 中：冰段與水段斜率之比
Q.append(mc(2,
    r'一些冰由 $-30$ °C 開始用功率恆定的電熱器加熱至 50 °C 的水。在溫度–時間線圖中，冰升溫一段的斜率是水升溫一段的斜率的多少倍？' + NOLOSS[0] + DZ('ci cw'),
    r'Some ice initially at $-30$ °C is heated by a heater of constant power until it becomes water at 50 °C. On the temperature–time graph, how many times the gradient of the water-warming part is the gradient of the ice-warming part? ' + NOLOSS[1] + DE('ci cw'),
    '2', ['0.5', '1', '0.6'], 'D',
    r'斜率 $=\dfrac{\Delta T}{t}=\dfrac{P}{mc}$，$P$、$m$ 相同，斜率 $\propto\dfrac{1}{c}$：$\dfrac{c_\text{水}}{c_\text{冰}}=\dfrac{4200}{2100}=2$。A：比例倒轉；B：以為斜率相同；C：誤用溫度變化之比 30:50。',
    r'Gradient $=\dfrac{\Delta T}{t}=\dfrac{P}{mc}$. With the same $P$ and $m$, gradient $\propto\dfrac{1}{c}$: $\dfrac{c_\text{water}}{c_\text{ice}}=\dfrac{4200}{2100}=2$. A: ratio inverted; B: assumes equal gradients; C: ratio of temperature changes 30:50 used.'))

# MC43 中：由 −20 °C 升溫所用 50 s 推算熔化及升溫
# （改為：已知熔化 4.0 min，求水由 0 升至 100 °C 的時間）
t1 = 4.0
t2 = t1 * CW * 100 / LF
Q.append(mc(2,
    r'一個功率恆定的電熱器把一些 0 °C 的冰全部熔化需時 4.0 min。熔成的水由 0 °C 升至 100 °C 需時多久？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A heater of constant power takes 4.0 min to melt some ice at 0 °C completely. How long does the melted water take to rise from 0 °C to 100 °C? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(t2) + ' min', [sf(t1 * LF / (CW * 100)) + ' min', sf(t1 * CI * 100 / LF) + ' min', sf(t1 + t2) + ' min'], 'D',
    r'$\dfrac{t_2}{t_1}=\dfrac{c_\text{水}(100)}{l_f}$：$t_2=4.0\times\dfrac{4200\times100}{3.34\times10^{5}}=%s$ min。A：比例倒轉；B：誤用冰的比熱容量；C：加上了熔化時間。' % sf(t2),
    r'$\dfrac{t_2}{t_1}=\dfrac{c_\text{water}(100)}{l_f}$: $t_2=4.0\times\dfrac{4200\times100}{3.34\times10^{5}}=%s$ min. A: ratio inverted; B: $c$ of ice used; C: the melting time was added.' % sf(t2)))

# MC44 難：加熱 3.0 min 後的狀態
m, Pw, tt = 0.20, 500, 180
E = Pw * tt
E1, E2 = m * CI * 10, m * LF
T1 = (E - E1 - E2) / (m * CW)
Q.append(mc(3,
    r'一個 500 W 的電熱器把 0.20 kg、$-10$ °C 的冰加熱 3.0 min。之後冰（或冰熔成的水）的溫度是多少？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A 500 W heater heats 0.20 kg of ice at $-10$ °C for 3.0 min. What is then the temperature of the ice (or the melted water)? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(T1) + ' °C', [sf((E - E2) / (m * CW)) + ' °C', sf((E - m * CW * 10 - E2) / (m * CW)) + ' °C', ('0 °C（仍有冰未熔化）', '0 °C (some ice not yet melted)')], 'B',
    r'供給 $500(180)=%s$ J。冰升溫需 $%s$ J，熔解需 $%s$ J，餘下 $%s$ J 令水升溫：$\Delta T=\dfrac{%s}{0.20(4200)}=%s$ °C。A：漏了冰升溫；C：冰升溫誤用水的比熱容量；D：能量其實足以熔掉全部冰。' % (sci(E), sf(E1), sf(E2), sf(E - E1 - E2), sf(E - E1 - E2), sf(T1)),
    r'Energy supplied $500(180)=%s$ J. Warming the ice needs $%s$ J and melting needs $%s$ J, leaving $%s$ J to heat the water: $\Delta T=\dfrac{%s}{0.20(4200)}=%s$ °C. A: warming of ice omitted; C: $c$ of water used for ice; D: there is in fact enough energy to melt all the ice.' % (sci(E), sf(E1), sf(E2), sf(E - E1 - E2), sf(E - E1 - E2), sf(T1))))

# MC45 難：80% 效率，0 °C 冰 → 100 °C 水
m, Pw, eff = 0.50, 1500, 0.80
E = m * (LF + CW * 100)
t = E / (Pw * eff)
Q.append(mc(3,
    r'一個 1500 W 的電熱器的效率是 80%。用它把 0.50 kg、0 °C 的冰變成 100 °C 的水（剛到達沸點），需時多久？' + DZ('ci cw lf lv'),
    r'A 1500 W heater has an efficiency of 80%. How long does it take to change 0.50 kg of ice at 0 °C into water at 100 °C (just reaching the boiling point)?' + DE('ci cw lf lv'),
    sf(t) + ' s', [sf(E / Pw) + ' s', sf(E * eff / Pw) + ' s', '$%s$ s' % sci((E + m * LV) / (Pw * eff))], 'C',
    r'$E=0.50(3.34\times10^{5}+4200\times100)=%s$ J；有用功率 $=0.80\times1500=1200$ W；$t=%s$ s。A：沒有考慮效率；B：把能量乘以 0.80（方向錯）；D：多計了把水全部汽化。' % (sci(E), sf(t)),
    r'$E=0.50(3.34\times10^{5}+4200\times100)=%s$ J; useful power $=0.80\times1500=1200$ W; $t=%s$ s. A: efficiency ignored; B: energy multiplied by 0.80 (wrong way round); D: vaporizing all the water was added.' % (sci(E), sf(t))))

# MC46 難：沸騰時散熱 60 W
m, Pw, loss = 0.050, 300, 60
t = m * LV / (Pw - loss)
Q.append(mc(3,
    r'一個 300 W 的電熱器浸在 100 °C 的沸水中。沸騰時，水以 60 W 的穩定速率把熱散失到周圍。要多久才有 0.050 kg 的水變成蒸汽？' + DZ('cw lv'),
    r'A 300 W heater is immersed in boiling water at 100 °C. While boiling, the water loses heat to the surroundings at a steady rate of 60 W. How long does it take for 0.050 kg of water to change into steam?' + DE('cw lv'),
    sf(t) + ' s', [sf(m * LV / Pw) + ' s', sf(m * LV / (Pw + loss)) + ' s', sf(m * LV / (Pw - 2 * loss)) + ' s'], 'D',
    r'用於汽化的功率 $=300-60=240$ W；$t=\dfrac{0.050(2.26\times10^{6})}{240}=%s$ s。A：沒有扣除散熱；B：把散熱加到功率上；C：散熱扣了兩次。' % sf(t),
    r'Power used for vaporization $=300-60=240$ W; $t=\dfrac{0.050(2.26\times10^{6})}{240}=%s$ s. A: heat loss not subtracted; B: heat loss added to the power; C: heat loss subtracted twice.' % sf(t)))

# MC47 難：−20 °C 冰 → 120 °C 蒸汽
m, Pw = 0.10, 1000
parts = [m * CI * 20, m * LF, m * CW * 100, m * LV, m * CS * 20]
t = sum(parts) / Pw
Q.append(mc(3,
    r'一個 1000 W 的電熱器把 0.10 kg、$-20$ °C 的冰加熱，直至全部變成 120 °C 的蒸汽。所需時間是多少？' + NOLOSS[0] + DZ('ci cw cs lf lv'),
    r'A 1000 W heater heats 0.10 kg of ice at $-20$ °C until it all becomes steam at 120 °C. How long does this take? ' + NOLOSS[1] + DE('ci cw cs lf lv'),
    sf(t) + ' s', [sf((sum(parts) - parts[4]) / Pw) + ' s', sf((sum(parts) - parts[4] + m * CW * 20) / Pw) + ' s', sf((sum(parts) - parts[3]) / Pw) + ' s'], 'A',
    r'五段能量：冰升溫 %s J、熔解 %s J、水升溫 %s J、沸騰 %s J、蒸汽升溫 %s J，合共 %s J；$t=%s$ s。B：漏了蒸汽升溫；C：蒸汽升溫誤用水的比熱容量；D：漏了沸騰。' % tuple([ns(p) for p in parts] + [ns(sum(parts)), sf(t)]),
    r'Five stages: warming ice %s J, melting %s J, warming water %s J, boiling %s J, warming steam %s J; total %s J; $t=%s$ s. B: warming of steam omitted; C: $c$ of water used for steam; D: boiling omitted.' % tuple([ns(p) for p in parts] + [ns(sum(parts)), sf(t)])))

# MC48 難：由升溫時間推算全部煲乾的時間
t1 = 140
t2 = t1 * LV / (CW * 80)
Q.append(mc(3,
    r'一個電熱水壺把一些 20 °C 的水加熱至 100 °C，需時 140 s。若水壺沒有自動關掉，水沸騰後還要多久才會全部煲乾？' + NOLOSS[0] + DZ('cw lf lv'),
    r'An electric kettle takes 140 s to heat some water from 20 °C to 100 °C. If the kettle does not switch off, how much longer after the water starts boiling will it take for all the water to boil away? ' + NOLOSS[1] + DE('cw lf lv'),
    sf(t2) + ' s', [sf(t1 * LV / (CW * 100)) + ' s', '$%s$ s' % sci(t1 + t2), sf(t1 * LF / (CW * 80)) + ' s'], 'B',
    r'功率及質量相同：$\dfrac{t_2}{t_1}=\dfrac{ml_v}{mc(80)}$，$t_2=140\times\dfrac{2.26\times10^{6}}{4200\times80}=%s$ s。A：溫度變化誤用 100 °C；C：加上了首 140 s；D：誤用熔解比潛熱。' % sf(t2),
    r'Same power and mass: $\dfrac{t_2}{t_1}=\dfrac{ml_v}{mc(80)}$, $t_2=140\times\dfrac{2.26\times10^{6}}{4200\times80}=%s$ s. A: $\Delta T$ taken as 100 °C; C: the first 140 s was added; D: latent heat of fusion used.' % sf(t2)))

# MC49 難：冰與水同時加熱
frac = CW * 60 / LF * 100
Q.append(mc(3,
    r'燒杯 X 盛有 0 °C 的冰，燒杯 Y 盛有等質量、0 °C 的水。兩杯用相同的電熱器同時加熱。當 Y 的水升至 60 °C 時，X 的情況如何？' + NOLOSS[0] + DZ('ci cw lf'),
    r'Beaker X contains ice at 0 °C and beaker Y contains the same mass of water at 0 °C. They are heated at the same time by identical heaters. When the water in Y reaches 60 °C, what is the situation in X? ' + NOLOSS[1] + DE('ci cw lf'),
    ('溫度仍是 0 °C，約有 %s%% 的冰已熔化' % sf(frac, 2), 'still at 0 °C, with about %s%% of the ice melted' % sf(frac, 2)),
    [('溫度仍是 0 °C，約有 %s%% 的冰已熔化' % sf(100 - frac, 2), 'still at 0 °C, with about %s%% of the ice melted' % sf(100 - frac, 2)),
     ('溫度仍是 0 °C，冰仍未開始熔化', 'still at 0 °C, and none of the ice has melted yet'),
     ('冰已全部熔化，水溫是 60 °C', 'all the ice has melted and the water is at 60 °C')], 'A',
    r'每 kg 吸收的能量 $=4200\times60=2.52\times10^{5}$ J $<l_f=3.34\times10^{5}$ J，所以冰未全部熔化，溫度保持 0 °C；已熔化的比例 $=\dfrac{2.52\times10^{5}}{3.34\times10^{5}}=%s\%%$。B：比例取了未熔化的部分；C：以為溫度沒有上升即冰沒有吸收能量，其實吸收的能量正用於熔解；D：以為冰會像 Y 的水一樣升溫，忽略了熔解需要潛熱。' % sf(frac, 2),
    r'Energy absorbed per kg $=4200\times60=2.52\times10^{5}$ J $<l_f=3.34\times10^{5}$ J, so not all the ice melts and the temperature stays at 0 °C; fraction melted $=\dfrac{2.52\times10^{5}}{3.34\times10^{5}}=%s\%%$. B: the unmelted fraction; C: assumes that no rise in temperature means no energy absorbed, but the energy absorbed is being used for melting; D: assumes the ice warms up like the water in Y, ignoring the latent heat needed for melting.' % sf(frac, 2)))

# MC50 難：由冰升溫 40 s 求到達 50 °C 的總時間
t1 = 40
k = CI * 20 / t1  # P/m
tm, tw = LF / k, CW * 50 / k
tot = t1 + tm + tw
Q.append(mc(3,
    r'用功率恆定的電熱器加熱一塊 $-20$ °C 的冰，冰需時 40 s 升至 0 °C。由開始加熱起計，要多久冰熔成的水才升至 50 °C？' + NOLOSS[0] + DZ('ci cw lf'),
    r'A piece of ice at $-20$ °C is heated by a heater of constant power. It takes 40 s to reach 0 °C. How long after heating starts does the melted water reach 50 °C? ' + NOLOSS[1] + DE('ci cw lf'),
    sf(tot) + ' s', [sf(tm + tw) + ' s', sf(t1 + tm) + ' s', sf(t1 + tm + CI * 50 / k) + ' s'], 'C',
    r'$\dfrac{P}{m}=\dfrac{2100(20)}{40}=%s$ W kg$^{-1}$。熔化 $=\dfrac{3.34\times10^{5}}{%s}=%s$ s；水升溫 $=\dfrac{4200(50)}{%s}=%s$ s。總時間 $=40+%s+%s=%s$ s。A：沒有加首 40 s；B：漏了水升溫；D：水升溫誤用冰的比熱容量。' % (sf(k), sf(k), sf(tm), sf(k), sf(tw), sf(tm), sf(tw), sf(tot)),
    r'$\dfrac{P}{m}=\dfrac{2100(20)}{40}=%s$ W kg$^{-1}$. Melting $=\dfrac{3.34\times10^{5}}{%s}=%s$ s; heating water $=\dfrac{4200(50)}{%s}=%s$ s. Total $=40+%s+%s=%s$ s. A: the first 40 s not added; B: heating of water omitted; D: $c$ of ice used for water.' % (sf(k), sf(k), sf(tm), sf(k), sf(tw), sf(tm), sf(tw), sf(tot))))


def fig_pair(L, labs=('X', 'Y'), power='200 W'):
    """兩個相同的燒杯：左杯冰、右杯水，各有浸沒式電熱器及溫度計。"""
    a = fig_setup(L, ice=True, power=power)
    b = fig_setup(L, ice=False, power=power)
    strip = lambda f: f[len(PIC):-len(END)]
    out = PIC + r'\begin{scope}[shift={(0,0)}]' + strip(a) + r'\node[below] at (1.85,-0.15) {%s};\end{scope}' % labs[0]
    out += r'\begin{scope}[shift={(8.2,0)}]' + strip(b) + r'\node[below] at (1.85,-0.15) {%s};\end{scope}' % labs[1]
    return out + END


# =====================================================================
# SQ（30）
# =====================================================================
# SQ1 易：碎冰 + 125 W 電熱器
m, Pw = 0.15, 125
t1 = m * LF / Pw
t2 = m * CW * 20 / Pw
Q.append(sq(1,
    r'一名學生把一個 125 W 的浸沒式電熱器放進 0.15 kg、0 °C 的碎冰中，並用溫度計量度溫度，如下圖所示。假設冰（及冰熔成的水）與周圍沒有熱交換，電熱器的能量全部被冰（或水）吸收。' + DZ('cw lf'),
    r'A student places a 125 W immersion heater in 0.15 kg of crushed ice at 0 °C and measures the temperature with a thermometer, as shown below. Assume there is no heat exchange between the ice (and the melted water) and the surroundings, and all the energy from the heater is absorbed by the ice (or water).' + DE('cw lf'),
    [P(2, 3, r'在冰熔化期間，溫度計的讀數是多少？解釋為何這段時間內溫度保持不變。',
       r'What is the thermometer reading while the ice is melting? Explain why the temperature stays constant during this time.',
       r'0 °C \quad 1A\\吸收的能量用來增加分子的勢能（分開分子），分子的平均動能不變，所以溫度不變。 \quad 1',
       r'0 °C \quad 1A\\The energy absorbed increases the potential energy of the molecules (separating them); the average kinetic energy of the molecules is unchanged, so the temperature is constant. \quad 1',
       '1A+1'),
     P(2, 3, r'求冰全部熔化所需的時間。', r'Find the time needed for all the ice to melt.',
       r'$t=\dfrac{ml_f}{P}=\dfrac{0.15(3.34\times10^{5})}{125}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1),
       r'$t=\dfrac{ml_f}{P}=\dfrac{0.15(3.34\times10^{5})}{125}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1), '1M+1A'),
     P(2, 3, r'冰全部熔化後，電熱器繼續加熱。再要多久水溫才升至 20 °C？', r'After all the ice has melted, the heater continues to heat. How much longer does it take for the water to reach 20 °C?',
       r'$t=\dfrac{mc\Delta T}{P}=\dfrac{0.15(4200)(20)}{125}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t2),
       r'$t=\dfrac{mc\Delta T}{P}=\dfrac{0.15(4200)(20)}{125}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t2), '1M+1A')],
    **figs(fig_setup, ice=True, power='125 W')))

# SQ2 易：加熱曲線（0.10 kg 冰，−20 °C 起）
m = 0.10
Ea = m * CI * 20
Pw = Ea / 60
pts = [(0, -20), (1, 0), (9, 0), (13, 40)]
fcur = lambda L: curve(L, pts, 14, 1, -30, 50, 10, labs=[(0, -20, 'A', 'right'), (1, 0, 'B', 'above left'), (9, 0, 'C', 'below right'), (13, 40, 'D', 'left')], c=0.42)
Q.append(sq(1,
    r'0.10 kg、$-20$ °C 的冰用一個功率恆定的電熱器加熱，其溫度–時間線圖如下。假設沒有能量損失。' + DZ('ci cw lf'),
    r'0.10 kg of ice at $-20$ °C is heated by a heater of constant power. Its temperature–time graph is shown below. Assume no energy loss.' + DE('ci cw lf'),
    [P(2, 2, r'寫出在 AB、BC 和 CD 三段中物質所處的物態。', r'State the physical state(s) of the substance in each of the parts AB, BC and CD.',
       r'AB：固態；BC：固態和液態並存；CD：液態 \quad 2（全對 2 分，答對兩項 1 分）',
       r'AB: solid; BC: solid and liquid together; CD: liquid \quad 2 (all correct: 2; two correct: 1)', '2'),
     P(2, 2, r'求 AB 段內冰吸收的能量。', r'Find the energy absorbed by the ice in part AB.',
       r'$E=mc_\text{冰}\Delta T=0.10(2100)(20)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Ea),
       r'$E=mc_\text{ice}\Delta T=0.10(2100)(20)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Ea), '1M+1A'),
     P(2, 2, r'由此求電熱器的功率。', r'Hence find the power of the heater.',
       r'AB 段歷時 1 min $=60$ s \quad 1M\\$P=\dfrac{%s}{60}=%s$ W \quad 1A' % (sf(Ea), sf(Pw)),
       r'Part AB lasts 1 min $=60$ s \quad 1M\\$P=\dfrac{%s}{60}=%s$ W \quad 1A' % (sf(Ea), sf(Pw)), '1M+1A')],
    **figs(fcur)))

# SQ3 易：1800 W 水壺
m, Pw = 1.0, 1800
t1 = m * CW * 80 / Pw
t2 = 0.20 * LV / Pw
Q.append(sq(1,
    r'一個 1800 W 的電熱水壺盛有 1.0 kg、20 °C 的水。' + NOLOSS[0] + DZ('cw lv'),
    r'An 1800 W electric kettle contains 1.0 kg of water at 20 °C. ' + NOLOSS[1] + DE('cw lv'),
    [P(2, 3, r'求水壺把水加熱至沸點所需的時間。', r'Find the time taken by the kettle to heat the water to its boiling point.',
       r'$t=\dfrac{mc\Delta T}{P}=\dfrac{1.0(4200)(80)}{1800}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1),
       r'$t=\dfrac{mc\Delta T}{P}=\dfrac{1.0(4200)(80)}{1800}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1), '1M+1A'),
     P(2, 3, r'水壺的自動開關失靈，水沸騰後繼續加熱。再要多久才有 0.20 kg 的水變成蒸汽？', r'The automatic switch of the kettle fails, so heating continues after the water boils. How much longer does it take for 0.20 kg of water to change into steam?',
       r'$t=\dfrac{ml_v}{P}=\dfrac{0.20(2.26\times10^{6})}{1800}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t2),
       r'$t=\dfrac{ml_v}{P}=\dfrac{0.20(2.26\times10^{6})}{1800}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t2), '1M+1A'),
     P(1, 2, r'實際所需的時間比 (a) 的答案長。試提出一個原因。', r'The actual time needed is longer than the answer to (a). Suggest one reason.',
       r'有熱散失到周圍／水壺本身也吸收能量。 \quad 1', r'Heat is lost to the surroundings / the kettle itself also absorbs energy. \quad 1', '1')]))

# SQ4 易：冷凍格 20 °C 水 → −10 °C 冰
m, Pw = 0.30, 120
E1, E2, E3 = m * CW * 20, m * LF, m * CI * 10
tt = (E1 + E2 + E3) / Pw
Q.append(sq(1,
    r'把 0.30 kg、20 °C 的水放入冷凍格。冷凍格以 120 W 的穩定速率從中移走熱，直至水變成 $-10$ °C 的冰。' + DZ('ci cw lf'),
    r'0.30 kg of water at 20 °C is put in a freezer, which removes heat from it at a steady rate of 120 W until it becomes ice at $-10$ °C.' + DE('ci cw lf'),
    [P(3, 4, r'求下列每一段移走的熱：(i) 水由 20 °C 冷卻至 0 °C；(ii) 水在 0 °C 凝固；(iii) 冰由 0 °C 冷卻至 $-10$ °C。',
       r'Find the heat removed in each of the following stages: (i) the water cooling from 20 °C to 0 °C; (ii) the water freezing at 0 °C; (iii) the ice cooling from 0 °C to $-10$ °C.',
       r'(i) $0.30(4200)(20)=%s$ J \quad 1A\\(ii) $0.30(3.34\times10^{5})=%s$ J \quad 1A\\(iii) $0.30(2100)(10)=%s$ J \quad 1A' % (sf(E1), nm(E2), sf(E3)),
       r'(i) $0.30(4200)(20)=%s$ J \quad 1A\\(ii) $0.30(3.34\times10^{5})=%s$ J \quad 1A\\(iii) $0.30(2100)(10)=%s$ J \quad 1A' % (sf(E1), nm(E2), sf(E3)), '3A'),
     P(2, 3, r'求整個過程所需的時間，答案以 min 表示。', r'Find the time needed for the whole process, in min.',
       r'$t=\dfrac{%s}{120}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (nm(E1 + E2 + E3), sf(tt), sf(tt / 60)),
       r'$t=\dfrac{%s}{120}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (nm(E1 + E2 + E3), sf(tt), sf(tt / 60)), '1M+1A')]))

# SQ5 易：表格（各段公式及能量）
m, Pw = 0.20, 2500
E = [m * CI * 10, m * LF, m * CW * 100, m * LV]
tt = sum(E) / Pw
rz = [[r'\textbf{階段}', r'\textbf{公式}', r'\textbf{能量 / J}'],
      [r'冰由 $-10$ °C 升至 0 °C', r'$mc_\text{冰}\Delta T$', sf(E[0])],
      [r'冰在 0 °C 熔化', '(i)', '(ii)'],
      [r'水由 0 °C 升至 100 °C', r'$mc_\text{水}\Delta T$', '(iii)'],
      [r'水在 100 °C 沸騰', r'$ml_v$', '$%s$' % sci(E[3])]]
re_ = [[r'\textbf{Stage}', r'\textbf{Formula}', r'\textbf{Energy / J}'],
       [r'ice from $-10$ °C to 0 °C', r'$mc_\text{ice}\Delta T$', sf(E[0])],
       [r'ice melting at 0 °C', '(i)', '(ii)'],
       [r'water from 0 °C to 100 °C', r'$mc_\text{water}\Delta T$', '(iii)'],
       [r'water boiling at 100 °C', r'$ml_v$', '$%s$' % sci(E[3])]]
Q.append(sq(1,
    r'把 0.20 kg、$-10$ °C 的冰加熱，直至全部變成 100 °C 的蒸汽。下表列出各階段的計算，其中部分未完成。' + DZ('ci cw lf lv'),
    r'0.20 kg of ice at $-10$ °C is heated until it all becomes steam at 100 °C. The table below shows the calculation for each stage, part of which is incomplete.' + DE('ci cw lf lv'),
    [P(3, 3, r'寫出表中 (i)、(ii) 和 (iii) 的內容。', r'Write down the entries (i), (ii) and (iii) in the table.',
       r'(i) $ml_f$ \quad 1A\\(ii) $0.20(3.34\times10^{5})=%s$ \quad 1A\\(iii) $0.20(4200)(100)=%s$ \quad 1A' % (sf(E[1]), sf(E[2])),
       r'(i) $ml_f$ \quad 1A\\(ii) $0.20(3.34\times10^{5})=%s$ \quad 1A\\(iii) $0.20(4200)(100)=%s$ \quad 1A' % (sf(E[1]), sf(E[2])), '3A'),
     P(2, 3, r'若用一個 2500 W 的電熱器加熱，求整個過程所需的時間。假設沒有能量損失。', r'If a 2500 W heater is used, find the time needed for the whole process. Assume no energy loss.',
       r'總能量 $=%s$ J \quad 1M\\$t=\dfrac{%s}{2500}=%s$ s \quad 1A' % (nm(sum(E)), nm(sum(E)), sf(tt)),
       r'Total energy $=%s$ J \quad 1M\\$t=\dfrac{%s}{2500}=%s$ s \quad 1A' % (nm(sum(E)), nm(sum(E)), sf(tt)), '1M+1A')],
    fig_zh=table(rz, [3.6, 2.4, 2.2]), fig_en=table(re_, [4.0, 2.6, 2.2])))

# SQ6 易：蒸汽燙傷
m = 0.010
E1, E2 = m * LV, m * CW * 65
Q.append(sq(1,
    r'0.010 kg、100 °C 的蒸汽噴到一名廚師的手上，凝結成水，再冷卻至 35 °C。' + DZ('cw lv'),
    r'0.010 kg of steam at 100 °C spurts onto the hand of a cook, condenses into water and then cools to 35 °C.' + DE('cw lv'),
    [P(1, 2, r'求蒸汽凝結成 100 °C 的水時放出的能量。', r'Find the energy released when the steam condenses into water at 100 °C.',
       r'$ml_v=0.010(2.26\times10^{6})=%s$ J \quad 1A' % nm(E1), r'$ml_v=0.010(2.26\times10^{6})=%s$ J \quad 1A' % nm(E1), '1A'),
     P(1, 2, r'求凝結成的水由 100 °C 冷卻至 35 °C 時放出的能量。', r'Find the energy released when the condensed water cools from 100 °C to 35 °C.',
       r'$mc\Delta T=0.010(4200)(65)=%s$ J \quad 1A' % sf(E2), r'$mc\Delta T=0.010(4200)(65)=%s$ J \quad 1A' % sf(E2), '1A'),
     P(2, 3, r'解釋為何被 100 °C 的蒸汽燙傷，比被等質量 100 °C 的沸水燙傷嚴重。', r'Explain why a scald by steam at 100 °C is more serious than a scald by the same mass of boiling water at 100 °C.',
       r'蒸汽先凝結，放出大量潛熱（%s J），然後才像沸水一樣冷卻放熱 \quad 1\\所以蒸汽傳給皮膚的能量比沸水多得多（約 %s 倍）。 \quad 1' % (ns(E1), sf((E1 + E2) / E2, 2)),
       r'The steam first condenses and releases a large amount of latent heat (%s J) before cooling like boiling water \quad 1\\so the steam gives much more energy to the skin than boiling water (about %s times). \quad 1' % (ns(E1), sf((E1 + E2) / E2, 2)), '1+1')]))

# SQ7 易：冰格
n_, mc_ = 12, 0.025
m = n_ * mc_
Pw = 100
E = [m * CW * 15, m * LF, m * CI * 18]
tt = sum(E) / Pw
Q.append(sq(1,
    r'一名學生在冰格的 12 格中各注入 25 g、15 °C 的水，放入冷凍格，最後全部變成 $-18$ °C 的冰。冷凍格以 100 W 的穩定速率從水（及冰）中移走熱。' + DZ('ci cw lf'),
    r'A student fills each of the 12 compartments of an ice-cube tray with 25 g of water at 15 °C and puts it in a freezer. All the water finally becomes ice at $-18$ °C. The freezer removes heat from the water (and ice) at a steady rate of 100 W.' + DE('ci cw lf'),
    [P(1, 1, r'水的總質量是多少 kg？', r'What is the total mass of the water in kg?',
       r'$12\times0.025=0.30$ kg \quad 1A', r'$12\times0.025=0.30$ kg \quad 1A', '1A'),
     P(3, 4, r'求冷凍格從水中移走的總熱量。', r'Find the total heat removed by the freezer.',
       r'水冷卻 $0.30(4200)(15)=%s$ J；凝固 $0.30(3.34\times10^{5})=%s$ J；冰冷卻 $0.30(2100)(18)=%s$ J \quad 2M（漏一段扣 1 分）\\總熱量 $=%s$ J \quad 1A' % (sf(E[0]), nm(E[1]), sf(E[2]), nm(sum(E))),
       r'Water cooling $0.30(4200)(15)=%s$ J; freezing $0.30(3.34\times10^{5})=%s$ J; ice cooling $0.30(2100)(18)=%s$ J \quad 2M (deduct 1 for each stage missing)\\Total heat $=%s$ J \quad 1A' % (sf(E[0]), nm(E[1]), sf(E[2]), nm(sum(E))), '2M+1A'),
     P(2, 2, r'求整個過程所需的時間，答案以 min 表示。', r'Find the time for the whole process, in min.',
       r'$t=\dfrac{%s}{100}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (nm(sum(E)), sf(tt), sf(tt / 60)),
       r'$t=\dfrac{%s}{100}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (nm(sum(E)), sf(tt), sf(tt / 60)), '1M+1A')]))

# SQ8 易：電子天平上的水壺
Pw, r0, r1 = 1000, 1.250, 1.165
dm = r0 - r1
E = dm * LV
tt = E / Pw
Q.append(sq(1,
    r'一個 1000 W 的電熱水壺放在電子天平上，壺內的水正在沸騰（如下圖）。水開始沸騰時天平的讀數是 1.250 kg；一段時間後讀數變為 1.165 kg。' + NOLOSS[0] + DZ('lv'),
    r'A 1000 W electric kettle is placed on an electronic balance and the water in it is boiling (see the figure). When the water starts boiling, the balance reads 1.250 kg; some time later, the reading becomes 1.165 kg. ' + NOLOSS[1] + DE('lv'),
    [P(1, 1, r'有多少水變成了蒸汽？', r'What mass of water has changed into steam?',
       r'$1.250-1.165=%s$ kg \quad 1A' % sf(dm, 2), r'$1.250-1.165=%s$ kg \quad 1A' % sf(dm, 2), '1A'),
     P(2, 2, r'求這些水汽化所吸收的能量。', r'Find the energy absorbed in vaporizing this water.',
       r'$E=ml_v=%s(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % (sf(dm, 2), nm(E)),
       r'$E=ml_v=%s(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % (sf(dm, 2), nm(E)), '1M+1A'),
     P(2, 2, r'求天平讀數由 1.250 kg 降至 1.165 kg 所經過的時間。', r'Find the time taken for the reading to fall from 1.250 kg to 1.165 kg.',
       r'$t=\dfrac{E}{P}=\dfrac{%s}{1000}$ \quad 1M\\$=%s$ s \quad 1A' % (nm(E), sf(tt)),
       r'$t=\dfrac{E}{P}=\dfrac{%s}{1000}$ \quad 1M\\$=%s$ s \quad 1A' % (nm(E), sf(tt)), '1M+1A')],
    **figs(fig_kettle, '1.250 kg', '1000 W')))

# SQ9 中：加熱曲線預測沸騰時間
pts = [(0, -40), (1, 0), (5, 0), (10, 100), (13, 100)]
tb = 5 * LV / (CW * 100)
fcur = lambda L: curve(L, pts, 14, 1, -40, 120, 20, labs=[(1, 0, 'P', 'above left'), (5, 0, 'Q', 'below right'), (10, 100, 'R', 'above left')], c=0.42)
Q.append(sq(2,
    r'一些 $-40$ °C 的冰用功率恆定的電熱器加熱，其溫度–時間線圖的開首部分如下圖所示（13 min 後的部分沒有畫出）。假設沒有能量損失。' + DZ('ci cw lf lv'),
    r'Some ice at $-40$ °C is heated by a heater of constant power. The first part of its temperature–time graph is shown below (the part after 13 min is not shown). Assume no energy loss.' + DE('ci cw lf lv'),
    [P(1, 1, r'寫出在 $t=3$ min 時物質的物態。', r'State the physical state(s) of the substance at $t=3$ min.',
       r'固態和液態並存（冰正在熔化） \quad 1A', r'solid and liquid together (the ice is melting) \quad 1A', '1A'),
     P(2, 3, r'用分子運動論解釋為何 PQ 段溫度保持不變。', r'Use the kinetic theory to explain why the temperature stays constant in part PQ.',
       r'吸收的能量用來克服分子間的吸引力，增加分子的勢能 \quad 1\\分子的平均動能不變，所以溫度不變 \quad 1',
       r'The energy absorbed is used to overcome the attractive forces between molecules, increasing their potential energy \quad 1\\The average kinetic energy of the molecules is unchanged, so the temperature is constant \quad 1', '1+1'),
     P(3, 4, r'利用線圖 QR 段的資料，預測水在 100 °C 沸騰的一段（直至全部水變成蒸汽）會歷時多久。',
       r'Using the data of part QR, predict how long the boiling stage at 100 °C (until all the water has become steam) will last.',
       r'QR：水升溫 100 °C 用 5 min，$P(5)=mc(100)$ \quad 1M\\沸騰：$Pt=ml_v$，$\dfrac{t}{5}=\dfrac{l_v}{c(100)}$ \quad 1M\\$t=5\times\dfrac{2.26\times10^{6}}{4200\times100}=%s$ min \quad 1A' % sf(tb),
       r'QR: the water rises by 100 °C in 5 min, $P(5)=mc(100)$ \quad 1M\\Boiling: $Pt=ml_v$, $\dfrac{t}{5}=\dfrac{l_v}{c(100)}$ \quad 1M\\$t=5\times\dfrac{2.26\times10^{6}}{4200\times100}=%s$ min \quad 1A' % sf(tb), '1M+1M+1A')],
    **figs(fcur)))

# SQ10 中：由線圖求 P、l_f
m = 0.25
Pw = m * CI * 20 / 120
lf_m = Pw * 960 / m
pts = [(0, -20), (2, 0), (18, 0), (22, 20)]
fcur = lambda L: curve(L, pts, 24, 2, -30, 30, 10, labs=[(0, -20, 'A', 'right'), (2, 0, 'B', 'above left'), (18, 0, 'C', 'below right'), (22, 20, 'D', 'left')], c=0.5)
Q.append(sq(2,
    r'0.25 kg、$-20$ °C 的冰用一個功率恆定的電熱器加熱，其溫度–時間線圖如下。假設沒有能量損失。' + DZ('ci cw'),
    r'0.25 kg of ice at $-20$ °C is heated by a heater of constant power. Its temperature–time graph is shown below. Assume no energy loss.' + DE('ci cw'),
    [P(2, 3, r'利用 AB 段求電熱器的功率。', r'Use part AB to find the power of the heater.',
       r'$P=\dfrac{mc_\text{冰}\Delta T}{t}=\dfrac{0.25(2100)(20)}{2\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw),
       r'$P=\dfrac{mc_\text{ice}\Delta T}{t}=\dfrac{0.25(2100)(20)}{2\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw), '1M+1A'),
     P(2, 3, r'利用 BC 段求冰的熔解比潛熱。', r'Use part BC to find the specific latent heat of fusion of ice.',
       r'BC 歷時 16 min：$l_f=\dfrac{Pt}{m}=\dfrac{%s(16\times60)}{0.25}$ \quad 1M\\$=%s$ J kg$^{-1}$ \quad 1A' % (sf(Pw), nm(lf_m)),
       r'BC lasts 16 min: $l_f=\dfrac{Pt}{m}=\dfrac{%s(16\times60)}{0.25}$ \quad 1M\\$=%s$ J kg$^{-1}$ \quad 1A' % (sf(Pw), nm(lf_m)), '1M+1A'),
     P(2, 3, r'CD 段的斜率比 AB 段的小。解釋原因。', r'The gradient of part CD is smaller than that of part AB. Explain why.',
       r'斜率 $=\dfrac{\Delta T}{t}=\dfrac{P}{mc}$，$P$ 及 $m$ 相同 \quad 1\\水的比熱容量（4200）比冰的（2100）大，所以水升溫較慢。 \quad 1',
       r'Gradient $=\dfrac{\Delta T}{t}=\dfrac{P}{mc}$ with the same $P$ and $m$ \quad 1\\Water has a larger specific heat capacity (4200) than ice (2100), so it warms up more slowly. \quad 1', '1+1')],
    **figs(fcur)))

# SQ11 中：水壺在天平上：加熱及沸騰
m, Pw = 0.90, 1500
t1 = m * CW * 75 / Pw
dm = Pw * 120 / LV
Q.append(sq(2,
    r'一個 1500 W 的電熱水壺盛有 0.90 kg、25 °C 的水，放在電子天平上。開始時天平讀數是 1.650 kg（包括水壺），如下圖所示。水壺沒有自動關掉的裝置。' + NOLOSS[0] + DZ('cw lv'),
    r'A 1500 W electric kettle containing 0.90 kg of water at 25 °C is placed on an electronic balance. Initially the balance reads 1.650 kg (including the kettle), as shown below. The kettle has no automatic switch-off. ' + NOLOSS[1] + DE('cw lv'),
    [P(2, 3, r'求水開始沸騰前所需的加熱時間。', r'Find the heating time before the water starts to boil.',
       r'$t=\dfrac{0.90(4200)(75)}{1500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1),
       r'$t=\dfrac{0.90(4200)(75)}{1500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1), '1M+1A'),
     P(2, 3, r'水沸騰 2.0 min 後，天平的讀數是多少？（假設水沸騰前沒有水蒸發）', r'What is the balance reading 2.0 min after the water starts boiling? (Assume no water evaporates before boiling.)',
       r'汽化的質量 $=\dfrac{1500(120)}{2.26\times10^{6}}=%s$ kg \quad 1M\\讀數 $=1.650-%s=%s$ kg \quad 1A' % (sf(dm), sf(dm), sf(1.650 - dm, 4)),
       r'Mass vaporized $=\dfrac{1500(120)}{2.26\times10^{6}}=%s$ kg \quad 1M\\Reading $=1.650-%s=%s$ kg \quad 1A' % (sf(dm), sf(dm), sf(1.650 - dm, 4)), '1M+1A'),
     P(1, 2, r'實際上天平讀數下降得比 (b) 的計算少。試解釋。', r'In practice the balance reading falls by less than calculated in (b). Explain.',
       r'部分能量散失到周圍（或被水壺吸收），用來汽化的能量較少，所以汽化的水較少。 \quad 1',
       r'Some energy is lost to the surroundings (or absorbed by the kettle), so less energy is used for vaporization and less water is vaporized. \quad 1', '1')],
    **figs(fig_kettle, '1.650 kg', '1500 W')))

# SQ12 中：500 W 加熱 −8 °C 冰
m, Pw = 0.25, 500
E1, E2 = m * CI * 8, m * LF
t1 = E1 / Pw
t2 = (E1 + E2) / Pw
T3 = (Pw * 180 - E1 - E2) / (m * CW)
Q.append(sq(2,
    r'一個 500 W 的電熱器把 0.25 kg、$-8$ °C 的冰加熱。' + NOLOSS[0] + DZ('ci cw lf'),
    r'A 500 W heater heats 0.25 kg of ice at $-8$ °C. ' + NOLOSS[1] + DE('ci cw lf'),
    [P(2, 2, r'加熱開始後多久，冰才開始熔化？', r'How long after heating starts does the ice begin to melt?',
       r'$t=\dfrac{0.25(2100)(8)}{500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1),
       r'$t=\dfrac{0.25(2100)(8)}{500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1), '1M+1A'),
     P(2, 3, r'加熱開始後多久，冰全部熔化？', r'How long after heating starts has all the ice melted?',
       r'$t=\dfrac{%s+0.25(3.34\times10^{5})}{500}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(E1), sf(t2)),
       r'$t=\dfrac{%s+0.25(3.34\times10^{5})}{500}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(E1), sf(t2)), '1M+1A'),
     P(2, 3, r'求加熱開始後 3.0 min 時水的溫度。', r'Find the temperature of the water 3.0 min after heating starts.',
       r'$500(180)-%s=0.25(4200)\Delta T$ \quad 1M\\$\Delta T=%s$ °C，即溫度為 %s °C \quad 1A' % (sf(E1 + E2), sf(T3), sf(T3)),
       r'$500(180)-%s=0.25(4200)\Delta T$ \quad 1M\\$\Delta T=%s$ °C, so the temperature is %s °C \quad 1A' % (sf(E1 + E2), sf(T3), sf(T3)), '1M+1A')]))

# SQ13 中：數據表求 P、熔化完結時間、l_f
m, Pw = 0.20, 105
ts = [0, 2, 4, 6, 8, 10, 12, 14, 16]
t_ice = m * CI * 15 / Pw            # s
t_melt = m * LF / Pw
t_end = t_ice + t_melt              # s
def temp_at(tm):
    t = tm * 60
    if t <= t_ice:
        return -15 + 15 * t / t_ice
    if t <= t_end:
        return 0.0
    return Pw * (t - t_end) / (m * CW)
vals = [round(temp_at(x), 1) for x in ts]
chk(t_ice, 60)
rate = (vals[-1] - vals[-3]) / 240
Pm = m * CW * rate
tz = 12 - vals[6] / (rate * 60)
lfm = Pm * (tz - 1.0) * 60 / m
fmt = lambda v: ('$-%s$' % g(round(-v, 1))) if v < 0 else ('%.1f' % v if v else '0')
rz = [[r'$t$ / min'] + [str(x) for x in ts], [r'$\theta$ / °C'] + [fmt(v) for v in vals]]
Q.append(sq(2,
    r'一名學生用一個功率恆定的電熱器加熱 0.20 kg、$-15$ °C 的碎冰，每 2 min 記錄一次溫度，結果如下表。冰在 $t=1.0$ min 時開始熔化。假設沒有能量損失。' + DZ('cw'),
    r'A student heats 0.20 kg of crushed ice at $-15$ °C with a heater of constant power and records the temperature every 2 min. The results are shown in the table. The ice starts to melt at $t=1.0$ min. Assume no energy loss.' + DE('cw'),
    [P(3, 4, r'利用 $t=12$ min 至 $t=16$ min 的讀數，求水溫上升的速率（以 °C s$^{-1}$ 表示），並由此求電熱器的功率。',
       r'Using the readings from $t=12$ min to $t=16$ min, find the rate of rise of the water temperature (in °C s$^{-1}$) and hence the power of the heater.',
       r'速率 $=\dfrac{%s-%s}{4\times60}=%s$ °C s$^{-1}$ \quad 1M+1A\\$P=mc\times\text{速率}=0.20(4200)(%s)=%s$ W \quad 1A' % (fmt(vals[-1]), fmt(vals[-3]), sf(rate), sf(rate), sf(Pm)),
       r'Rate $=\dfrac{%s-%s}{4\times60}=%s$ °C s$^{-1}$ \quad 1M+1A\\$P=mc\times\text{rate}=0.20(4200)(%s)=%s$ W \quad 1A' % (fmt(vals[-1]), fmt(vals[-3]), sf(rate), sf(rate), sf(Pm)), '1M+1A+1A'),
     P(2, 3, r'在 $t=12$ min 時水溫是 %s °C。求冰剛好全部熔化的時刻。' % fmt(vals[6]), r'At $t=12$ min the water temperature is %s °C. Find the time at which the ice has just completely melted.' % fmt(vals[6]),
       r'升 %s °C 需時 $\dfrac{%s}{%s}=%s$ s $=%s$ min \quad 1M\\熔化完結於 $t=12-%s=%s$ min \quad 1A' % (fmt(vals[6]), fmt(vals[6]), sf(rate), sf(vals[6] / rate), sf(vals[6] / rate / 60, 2), sf(vals[6] / rate / 60, 2), sf(tz)),
       r'Rising %s °C takes $\dfrac{%s}{%s}=%s$ s $=%s$ min \quad 1M\\Melting ends at $t=12-%s=%s$ min \quad 1A' % (fmt(vals[6]), fmt(vals[6]), sf(rate), sf(vals[6] / rate), sf(vals[6] / rate / 60, 2), sf(vals[6] / rate / 60, 2), sf(tz)), '1M+1A'),
     P(2, 3, r'由此求冰的熔解比潛熱。', r'Hence find the specific latent heat of fusion of ice.',
       r'熔化歷時 $%s-1.0=%s$ min \quad 1M\\$l_f=\dfrac{%s(%s\times60)}{0.20}=%s$ J kg$^{-1}$ \quad 1A' % (sf(tz), sf(tz - 1), sf(Pm), sf(tz - 1), nm(lfm)),
       r'Melting lasts $%s-1.0=%s$ min \quad 1M\\$l_f=\dfrac{%s(%s\times60)}{0.20}=%s$ J kg$^{-1}$ \quad 1A' % (sf(tz), sf(tz - 1), sf(Pm), sf(tz - 1), nm(lfm)), '1M+1A')],
    fig_zh=table([[r'時間 ' + rz[0][0]] + rz[0][1:], [r'溫度 ' + rz[1][0]] + rz[1][1:]], [2.6] + [1.0] * 9),
    fig_en=table(rz, [1.5] + [1.0] * 9)))

# SQ14 中：蒸魚
m, Pw = 0.50, 800
t1 = m * CW * 75 / Pw
mb = Pw * 600 / LV
tdry = m * LV / Pw
Q.append(sq(2,
    r'一名廚師在鑊中放入 0.50 kg、25 °C 的水，用 800 W 的電磁爐加熱，水沸騰後放入魚蒸煮。假設電磁爐的能量全部被水吸收。' + DZ('cw lv'),
    r'A cook puts 0.50 kg of water at 25 °C in a wok and heats it on an 800 W induction cooker. After the water boils, a fish is put in to be steamed. Assume all the energy from the cooker is absorbed by the water.' + DE('cw lv'),
    [P(2, 2, r'求水開始沸騰所需的時間。', r'Find the time taken for the water to start boiling.',
       r'$t=\dfrac{0.50(4200)(75)}{800}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1),
       r'$t=\dfrac{0.50(4200)(75)}{800}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1), '1M+1A'),
     P(2, 2, r'蒸煮 10 min 期間，有多少水變成蒸汽？', r'What mass of water changes into steam during 10 min of steaming?',
       r'$m=\dfrac{800(600)}{2.26\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mb),
       r'$m=\dfrac{800(600)}{2.26\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mb), '1M+1A'),
     P(2, 3, r'若水沸騰後要蒸煮 30 min，鑊中的水會否煲乾？以計算支持你的答案。', r'If the steaming lasts 30 min after the water boils, will the wok boil dry? Support your answer with a calculation.',
       r'全部 0.50 kg 水汽化需時 $\dfrac{0.50(2.26\times10^{6})}{800}=%s$ s $=%s$ min \quad 1M\\%s min $<$ 30 min，所以水會在約 %s min 時煲乾。 \quad 1A' % (sf(tdry), sf(tdry / 60), sf(tdry / 60), sf(tdry / 60)),
       r'Time to vaporize all 0.50 kg: $\dfrac{0.50(2.26\times10^{6})}{800}=%s$ s $=%s$ min \quad 1M\\%s min $<$ 30 min, so the wok boils dry after about %s min. \quad 1A' % (sf(tdry), sf(tdry / 60), sf(tdry / 60), sf(tdry / 60)), '1M+1A')]))

# SQ15 中：水壺效率
m, Pw, ta = 1.2, 2000, 230
Eu = m * CW * 80
eff = Eu / (Pw * ta)
t2 = 0.30 * LV / (Pw * eff)
Q.append(sq(2,
    r'一個 2000 W 的電熱水壺把 1.2 kg、20 °C 的水加熱至沸點，實際需時 230 s。' + DZ('cw lv'),
    r'A 2000 W electric kettle actually takes 230 s to heat 1.2 kg of water from 20 °C to its boiling point.' + DE('cw lv'),
    [P(1, 2, r'求水吸收的能量。', r'Find the energy absorbed by the water.',
       r'$1.2(4200)(80)=%s$ J \quad 1A' % nm(Eu), r'$1.2(4200)(80)=%s$ J \quad 1A' % nm(Eu), '1A'),
     P(2, 2, r'求水壺的效率。', r'Find the efficiency of the kettle.',
       r'效率 $=\dfrac{%s}{2000(230)}$ \quad 1M\\$=%s\%%$ \quad 1A' % (nm(Eu), sf(eff * 100)),
       r'Efficiency $=\dfrac{%s}{2000(230)}$ \quad 1M\\$=%s\%%$ \quad 1A' % (nm(Eu), sf(eff * 100)), '1M+1A'),
     P(2, 3, r'水沸騰後水壺沒有關掉。假設效率不變，求再有 0.30 kg 水變成蒸汽所需的時間。', r'The kettle is not switched off after the water boils. Assuming the efficiency is unchanged, find the time for another 0.30 kg of water to change into steam.',
       r'$t=\dfrac{0.30(2.26\times10^{6})}{%s\times2000}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(eff, 3), sf(t2)),
       r'$t=\dfrac{0.30(2.26\times10^{6})}{%s\times2000}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(eff, 3), sf(t2)), '1M+1A')]))

# SQ16 中：冷卻曲線（冷凍格）
m = 0.15
Pr = m * CW * 20 / 240
tf = m * LF / Pr
pts = [(0, 20), (4, 0), (12, 0)]
fcur = lambda L: curve(L, pts, 13, 1, -10, 30, 10, labs=[(4, 0, 'X', 'above right')], c=0.45)
Q.append(sq(2,
    r'把 0.15 kg、20 °C 的水放入冷凍格，冷凍格以恆定速率從水中移走熱。下圖顯示首 12 min 的溫度–時間線圖。' + DZ('ci cw lf'),
    r'0.15 kg of water at 20 °C is put in a freezer, which removes heat from it at a constant rate. The figure shows the temperature–time graph for the first 12 min.' + DE('ci cw lf'),
    [P(2, 3, r'求冷凍格移走熱的速率。', r'Find the rate at which the freezer removes heat.',
       r'$\dfrac{0.15(4200)(20)}{4\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pr),
       r'$\dfrac{0.15(4200)(20)}{4\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pr), '1M+1A'),
     P(2, 3, r'預測在甚麼時刻（由 $t=0$ 起計）水會全部凝固。', r'Predict the time (from $t=0$) at which all the water will have frozen.',
       r'凝固歷時 $\dfrac{0.15(3.34\times10^{5})}{%s}=%s$ s $=%s$ min \quad 1M\\時刻 $=4+%s=%s$ min \quad 1A' % (sf(Pr), sf(tf), sf(tf / 60), sf(tf / 60), sf(4 + tf / 60)),
       r'Freezing lasts $\dfrac{0.15(3.34\times10^{5})}{%s}=%s$ s $=%s$ min \quad 1M\\Time $=4+%s=%s$ min \quad 1A' % (sf(Pr), sf(tf), sf(tf / 60), sf(tf / 60), sf(4 + tf / 60)), '1M+1A'),
     P(2, 3, r'全部凝固後，冰會繼續降溫。冰降溫一段的斜率會比 $t=0$ 至 4 min 一段的陡還是平？解釋你的答案。', r'After freezing is complete, the ice continues to cool. Will the graph for the cooling of the ice be steeper or less steep than the part from $t=0$ to 4 min? Explain your answer.',
       r'較陡 \quad 1A\\移走熱的速率及質量相同，冰的比熱容量是水的一半，所以每秒降溫是水的兩倍。 \quad 1',
       r'Steeper \quad 1A\\The rate of heat removal and the mass are the same, and the specific heat capacity of ice is half that of water, so the ice cools twice as fast. \quad 1', '1A+1')],
    **figs(fcur)))

# SQ17 中：平線長短及質量加倍
r = LV / LF
Q.append(sq(2,
    r'用一個功率恆定的電熱器加熱一些 0 °C 的冰，直至全部變成 100 °C 的蒸汽。在溫度–時間線圖中有兩段平線：0 °C 一段及 100 °C 一段。假設沒有能量損失。' + DZ('cw lf lv'),
    r'Some ice at 0 °C is heated by a heater of constant power until it all becomes steam at 100 °C. The temperature–time graph has two flat parts: one at 0 °C and one at 100 °C. Assume no energy loss.' + DE('cw lf lv'),
    [P(2, 3, r'解釋為何 100 °C 一段平線比 0 °C 一段長得多。', r'Explain why the flat part at 100 °C is much longer than the flat part at 0 °C.',
       r'水的汽化比潛熱比冰的熔解比潛熱大得多 \quad 1\\功率恆定，所需能量愈多，時間愈長（汽化時分子要完全分開，所需能量較多）。 \quad 1',
       r'The specific latent heat of vaporization of water is much larger than the specific latent heat of fusion of ice \quad 1\\With constant power, more energy means a longer time (in vaporization the molecules must be separated completely, which needs more energy). \quad 1', '1+1'),
     P(2, 2, r'求 100 °C 一段平線的長度是 0 °C 一段的多少倍。', r'Find how many times as long as the flat part at 0 °C the flat part at 100 °C is.',
       r'$\dfrac{t_v}{t_f}=\dfrac{l_v}{l_f}=\dfrac{2.26\times10^{6}}{3.34\times10^{5}}$ \quad 1M\\$=%s$ \quad 1A' % sf(r),
       r'$\dfrac{t_v}{t_f}=\dfrac{l_v}{l_f}=\dfrac{2.26\times10^{6}}{3.34\times10^{5}}$ \quad 1M\\$=%s$ \quad 1A' % sf(r), '1M+1A'),
     P(2, 2, r'若改用質量加倍的冰，其他條件不變，兩段平線的溫度及長度會怎樣改變？', r'If ice of double the mass is used, with other conditions unchanged, how would the temperatures and lengths of the two flat parts change?',
       r'兩段平線的溫度不變（仍為 0 °C 及 100 °C） \quad 1\\兩段的長度都加倍 \quad 1',
       r'The temperatures of the flat parts are unchanged (still 0 °C and 100 °C) \quad 1\\Both flat parts become twice as long \quad 1', '1+1')]))

# SQ18 中：兩杯：冰與水
m, Pw, tt = 0.20, 200, 240
E = Pw * tt
TY = E / (m * CW)
mmelt = E / LF
Q.append(sq(2,
    r'燒杯 X 盛有 0.20 kg、0 °C 的碎冰；燒杯 Y 盛有 0.20 kg、0 °C 的水。兩杯各用一個 200 W 的浸沒式電熱器同時加熱 4.0 min（如下圖）。假設沒有能量損失，並且杯內物質不斷攪拌。' + DZ('cw lf'),
    r'Beaker X contains 0.20 kg of crushed ice at 0 °C; beaker Y contains 0.20 kg of water at 0 °C. Each is heated by a 200 W immersion heater at the same time for 4.0 min (see the figure). Assume no energy loss and that the contents are stirred continuously.' + DE('cw lf'),
    [P(2, 2, r'求 4.0 min 後 Y 的水溫。', r'Find the temperature of the water in Y after 4.0 min.',
       r'$200(240)=0.20(4200)\Delta T$ \quad 1M\\$\Delta T=%s$ °C，水溫 $=%s$ °C \quad 1A' % (sf(TY), sf(TY)),
       r'$200(240)=0.20(4200)\Delta T$ \quad 1M\\$\Delta T=%s$ °C, temperature $=%s$ °C \quad 1A' % (sf(TY), sf(TY)), '1M+1A'),
     P(3, 4, r'證明 4.0 min 後 X 內仍有冰，並求剩下的冰的質量。', r'Show that there is still ice in X after 4.0 min, and find the mass of ice remaining.',
       r'熔掉全部冰需 $0.20(3.34\times10^{5})=%s$ J $>%s$ J，所以仍有冰 \quad 1\\已熔化 $=\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\剩下 $0.20-%s=%s$ kg \quad 1A' % (sf(m * LF), sf(E), sf(E), sf(mmelt), sf(mmelt), sf(m - mmelt)),
       r'Melting all the ice needs $0.20(3.34\times10^{5})=%s$ J $>%s$ J, so some ice remains \quad 1\\Mass melted $=\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\Remaining $0.20-%s=%s$ kg \quad 1A' % (sf(m * LF), sf(E), sf(E), sf(mmelt), sf(mmelt), sf(m - mmelt)), '1+1M+1A'),
     P(1, 1, r'4.0 min 後 X 的溫度是多少？', r'What is the temperature in X after 4.0 min?',
       r'0 °C（冰水混合物） \quad 1A', r'0 °C (ice–water mixture) \quad 1A', '1A')],
    **figs(fig_pair)))

# SQ19 中：110 °C 蒸汽冷卻至 40 °C 水
m, Pr = 0.050, 250
E = [m * CS * 10, m * LV, m * CW * 60]
tt = sum(E) / Pr
Q.append(sq(2,
    r'0.050 kg、110 °C 的蒸汽在一個密封容器中被冷卻，最後變成 40 °C 的水。' + DZ('cs cw lv'),
    r'0.050 kg of steam at 110 °C is cooled in a sealed container and finally becomes water at 40 °C.' + DE('cs cw lv'),
    [P(3, 4, r'求下列每一段放出的能量：(i) 蒸汽由 110 °C 冷卻至 100 °C；(ii) 蒸汽在 100 °C 凝結；(iii) 水由 100 °C 冷卻至 40 °C。',
       r'Find the energy released in each stage: (i) the steam cooling from 110 °C to 100 °C; (ii) the steam condensing at 100 °C; (iii) the water cooling from 100 °C to 40 °C.',
       r'(i) $0.050(2000)(10)=%s$ J \quad 1A\\(ii) $0.050(2.26\times10^{6})=%s$ J \quad 1A\\(iii) $0.050(4200)(60)=%s$ J \quad 1A' % (sf(E[0]), nm(E[1]), nm(E[2])),
       r'(i) $0.050(2000)(10)=%s$ J \quad 1A\\(ii) $0.050(2.26\times10^{6})=%s$ J \quad 1A\\(iii) $0.050(4200)(60)=%s$ J \quad 1A' % (sf(E[0]), nm(E[1]), nm(E[2])), '3A'),
     P(2, 3, r'若容器以 250 W 的穩定速率向周圍散熱，整個過程需時多久？', r'If the container loses heat to the surroundings at a steady rate of 250 W, how long does the whole process take?',
       r'$t=\dfrac{%s}{250}$ \quad 1M\\$=%s$ s \quad 1A' % (nm(sum(E)), sf(tt)),
       r'$t=\dfrac{%s}{250}$ \quad 1M\\$=%s$ s \quad 1A' % (nm(sum(E)), sf(tt)), '1M+1A'),
     P(1, 2, r'在 (a) 三段之中，哪一段所需的時間最長？', r'Which of the three stages in (a) takes the longest time?',
       r'(ii) 蒸汽凝結（放出的能量最多） \quad 1A', r'(ii) condensing of the steam (most energy released) \quad 1A', '1A')]))

# SQ20 中：兩檔功率
m = 0.32
lo, hi = 400, 1200
t1 = m * LF / lo
t2 = m * CW * 100 / hi
t3 = (m * LF + m * CW * 100) / hi
rz = [[r'\textbf{檔位}', r'\textbf{功率}'], ['低', '400 W'], ['高', '1200 W']]
re_ = [[r'\textbf{Setting}', r'\textbf{Power}'], ['low', '400 W'], ['high', '1200 W']]
Q.append(sq(2,
    r'一個電熱器有兩個檔位，功率如下表。一名學生先用「低」檔把 0.32 kg、0 °C 的冰全部熔化，再轉用「高」檔把水加熱至 100 °C。' + NOLOSS[0] + DZ('cw lf'),
    r'A heater has two settings, with powers shown in the table. A student first uses the "low" setting to melt 0.32 kg of ice at 0 °C completely, and then switches to the "high" setting to heat the water to 100 °C. ' + NOLOSS[1] + DE('cw lf'),
    [P(2, 2, r'求熔冰所需的時間。', r'Find the time needed to melt the ice.',
       r'$t=\dfrac{0.32(3.34\times10^{5})}{400}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1),
       r'$t=\dfrac{0.32(3.34\times10^{5})}{400}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1), '1M+1A'),
     P(2, 2, r'求把水加熱至 100 °C 所需的時間。', r'Find the time needed to heat the water to 100 °C.',
       r'$t=\dfrac{0.32(4200)(100)}{1200}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t2),
       r'$t=\dfrac{0.32(4200)(100)}{1200}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t2), '1M+1A'),
     P(2, 3, r'若全程都用「高」檔，可節省多少時間？', r'How much time would be saved if the "high" setting were used throughout?',
       r'全程高檔：$\dfrac{%s+%s}{1200}=%s$ s \quad 1M\\節省 $%s+%s-%s=%s$ s \quad 1A' % (sf(m * LF), sf(m * CW * 100), sf(t3), sf(t1), sf(t2), sf(t3), sf(t1 + t2 - t3)),
       r'All on high: $\dfrac{%s+%s}{1200}=%s$ s \quad 1M\\Time saved $=%s+%s-%s=%s$ s \quad 1A' % (sf(m * LF), sf(m * CW * 100), sf(t3), sf(t1), sf(t2), sf(t3), sf(t1 + t2 - t3)), '1M+1A')],
    fig_zh=table(rz, [1.8, 1.8]), fig_en=table(re_, [1.8, 1.8])))

# SQ21 中：指出同學計算的錯處
m = 0.20
E = [m * CI * 10, m * LF, m * CW * 30]
Q.append(sq(2,
    r'題目：「求把 200 g、$-10$ °C 的冰變成 30 °C 的水所需的能量。」一名學生的答案如下：\\$E=200\times2100\times40+200\times3.34\times10^{5}$' + DZ('ci cw lf'),
    r'Question: "Find the energy needed to change 200 g of ice at $-10$ °C into water at 30 °C." A student\'s answer is as follows:\\$E=200\times2100\times40+200\times3.34\times10^{5}$' + DE('ci cw lf'),
    [P(2, 3, r'指出這名學生的兩個錯處。', r'Point out two mistakes in the student\'s answer.',
       r'質量 200 g 沒有轉為 0.20 kg \quad 1\\把冰由 $-10$ °C 至水 30 °C 當作一段，用冰的比熱容量乘 40 °C；應分開冰升溫 10 °C（$c_\text{冰}$）及水升溫 30 °C（$c_\text{水}$）\quad 1',
       r'The mass 200 g is not converted to 0.20 kg \quad 1\\The change from ice at $-10$ °C to water at 30 °C is treated as one stage using $c$ of ice over 40 °C; it should be split into the ice warming by 10 °C ($c_\text{ice}$) and the water warming by 30 °C ($c_\text{water}$) \quad 1', '1+1'),
     P(3, 4, r'求正確的答案。', r'Find the correct answer.',
       r'$E=0.20(2100)(10)+0.20(3.34\times10^{5})+0.20(4200)(30)$ \quad 2M\\$=%s+%s+%s=%s$ J \quad 1A' % (sf(E[0]), nm(E[1]), nm(E[2]), nm(sum(E))),
       r'$E=0.20(2100)(10)+0.20(3.34\times10^{5})+0.20(4200)(30)$ \quad 2M\\$=%s+%s+%s=%s$ J \quad 1A' % (sf(E[0]), nm(E[1]), nm(E[2]), nm(sum(E))), '2M+1A')]))

# SQ22 中：溫度–能量線圖
m = 0.050
ci_m = 2000 / (m * 20)
lf_m = 17000 / m
pts = [(0, -20), (2, 0), (19, 0), (25.3, 30)]
fcur = lambda L: curve(L, pts, 28, 1, -30, 40, 5, labs=[(2, 0, 'P', 'above left'), (19, 0, 'Q', 'below right')], c=0.3, xt=2, yt=2, xl=r'$E$ / kJ', dash=[(19, 0)])
Q.append(sq(2,
    r'一名學生加熱 0.050 kg、$-20$ °C 的冰，並以焦耳計記錄供給的能量 $E$。下圖顯示溫度與 $E$ 的關係。假設供給的能量全部被冰（或水）吸收。',
    r'A student heats 0.050 kg of ice at $-20$ °C and records the energy $E$ supplied using a joulemeter. The figure shows how the temperature varies with $E$. Assume all the energy supplied is absorbed by the ice (or water).',
    [P(2, 3, r'由線圖求冰的比熱容量。', r'Find the specific heat capacity of ice from the graph.',
       r'冰升溫 20 °C 吸收 2 kJ：$c=\dfrac{2000}{0.050(20)}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % sf(ci_m),
       r'The ice absorbs 2 kJ in warming by 20 °C: $c=\dfrac{2000}{0.050(20)}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % sf(ci_m), '1M+1A'),
     P(2, 3, r'由線圖求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice from the graph.',
       r'PQ：$19-2=17$ kJ \quad 1M\\$l_f=\dfrac{17000}{0.050}=%s$ J kg$^{-1}$ \quad 1A' % nm(lf_m),
       r'PQ: $19-2=17$ kJ \quad 1M\\$l_f=\dfrac{17000}{0.050}=%s$ J kg$^{-1}$ \quad 1A' % nm(lf_m), '1M+1A'),
     P(2, 3, r'在這幅線圖中，Q 點之後的線的斜率代表甚麼？寫出它與水的比熱容量 $c$ 的關係。', r'In this graph, what does the gradient of the line after Q represent? Write down its relation with the specific heat capacity $c$ of water.',
       r'斜率代表每供給 1 J 能量的溫度升幅 \quad 1\\斜率 $=\dfrac{\Delta T}{E}=\dfrac{1}{mc}$ \quad 1',
       r'The gradient is the temperature rise per joule of energy supplied \quad 1\\Gradient $=\dfrac{\Delta T}{E}=\dfrac{1}{mc}$ \quad 1', '1+1')],
    **figs(fcur)))

# SQ23 中：蒸汽加濕器
m, Pw = 0.80, 300
t1 = m * CW * 80 / Pw
mh = Pw * 3600 / LV
tt = (m * CW * 80 + m * LV) / Pw
Q.append(sq(2,
    r'一部蒸汽加濕器的水箱盛有 0.80 kg、20 °C 的水，以一個 300 W 的電熱器把水煮沸，產生的蒸汽送到房間中。' + NOLOSS[0] + DZ('cw lv'),
    r'The tank of a steam humidifier holds 0.80 kg of water at 20 °C. A 300 W heater boils the water and the steam produced is sent into the room. ' + NOLOSS[1] + DE('cw lv'),
    [P(2, 2, r'開機後多久才開始產生蒸汽（沸騰）？', r'How long after switching on does it start to produce steam (boiling)?',
       r'$t=\dfrac{0.80(4200)(80)}{300}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1),
       r'$t=\dfrac{0.80(4200)(80)}{300}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t1), '1M+1A'),
     P(2, 2, r'水沸騰時，加濕器每小時產生多少 kg 蒸汽？', r'While the water is boiling, what mass of steam does the humidifier produce per hour?',
       r'$m=\dfrac{300(3600)}{2.26\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mh),
       r'$m=\dfrac{300(3600)}{2.26\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mh), '1M+1A'),
     P(2, 3, r'由開機起計，求水箱的水全部變成蒸汽所需的時間，答案以小時表示。', r'Find the time from switching on until all the water in the tank has become steam, in hours.',
       r'$t=\dfrac{0.80(4200)(80)+0.80(2.26\times10^{6})}{300}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sf(tt), sf(tt / 3600)),
       r'$t=\dfrac{0.80(4200)(80)+0.80(2.26\times10^{6})}{300}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sf(tt), sf(tt / 3600)), '1M+1A')]))

# SQ24 難：實驗數據表：l_f、c、l_v 及誤差
m, Pw = 0.12, 300
tm, tw, tb, mb = 130, 175, 160, 0.020
lfm, cwm, lvm = Pw * tm / m, Pw * tw / (m * 100), Pw * tb / mb
rz = [[r'\textbf{階段}', r'\textbf{量得的數據}'],
      [r'0.12 kg、0 °C 的冰全部熔化', '歷時 130 s'],
      [r'水由 0 °C 升至 100 °C', '歷時 175 s'],
      [r'水在 100 °C 沸騰', '160 s 內有 0.020 kg 水汽化']]
re_ = [[r'\textbf{Stage}', r'\textbf{Data measured}'],
       [r'0.12 kg of ice at 0 °C melting completely', 'takes 130 s'],
       [r'water warming from 0 °C to 100 °C', 'takes 175 s'],
       [r'water boiling at 100 °C', '0.020 kg vaporized in 160 s']]
Q.append(sq(3,
    r'一名學生用一個 300 W 的浸沒式電熱器加熱 0.12 kg、0 °C 的碎冰，直至水沸騰，量得的數據如下表。實驗在室溫 25 °C 下進行。',
    r'A student heats 0.12 kg of crushed ice at 0 °C with a 300 W immersion heater until the water boils. The data measured are shown in the table. The experiment is done at a room temperature of 25 °C.',
    [P(2, 2, r'由數據求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice from the data.',
       r'$l_f=\dfrac{300(130)}{0.12}$ \quad 1M\\$=%s$ J kg$^{-1}$ \quad 1A' % nm(lfm),
       r'$l_f=\dfrac{300(130)}{0.12}$ \quad 1M\\$=%s$ J kg$^{-1}$ \quad 1A' % nm(lfm), '1M+1A'),
     P(2, 2, r'由數據求水的比熱容量。', r'Find the specific heat capacity of water from the data.',
       r'$c=\dfrac{300(175)}{0.12(100)}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % sf(cwm),
       r'$c=\dfrac{300(175)}{0.12(100)}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % sf(cwm), '1M+1A'),
     P(1, 2, r'由數據求水的汽化比潛熱。', r'Find the specific latent heat of vaporization of water from the data.',
       r'$l_v=\dfrac{300(160)}{0.020}=%s$ J kg$^{-1}$ \quad 1A' % nm(lvm),
       r'$l_v=\dfrac{300(160)}{0.020}=%s$ J kg$^{-1}$ \quad 1A' % nm(lvm), '1A'),
     P(2, 3, r'標準值為 $l_f=3.34\times10^{5}$ J kg$^{-1}$、$c=4200$ J kg$^{-1}$ °C$^{-1}$、$l_v=2.26\times10^{6}$ J kg$^{-1}$。解釋為何量得的 $l_f$ 比標準值小，而量得的 $c$ 和 $l_v$ 卻比標準值大。',
       r'The standard values are $l_f=3.34\times10^{5}$ J kg$^{-1}$, $c=4200$ J kg$^{-1}$ °C$^{-1}$ and $l_v=2.26\times10^{6}$ J kg$^{-1}$. Explain why the measured $l_f$ is smaller than the standard value, while the measured $c$ and $l_v$ are larger.',
       r'冰（0 °C）低於室溫，會從周圍吸熱，熔化所需的電能較少，所以 $l_f$ 偏小 \quad 1\\水升溫至高於室溫及沸騰時會散熱到周圍，所需電能較多，所以 $c$ 和 $l_v$ 偏大 \quad 1',
       r'The ice (0 °C) is below room temperature and gains heat from the surroundings, so less electrical energy is needed for melting and $l_f$ is too small \quad 1\\When the water is above room temperature and boiling, it loses heat to the surroundings, so more electrical energy is needed and $c$ and $l_v$ are too large \quad 1', '1+1')],
    fig_zh=table(rz, [4.8, 4.6]), fig_en=table(re_, [6.4, 5.0])))

# SQ25 難：加熱指定時間後的狀態
m, Pw = 0.15, 400
E1, E2 = m * CI * 20, m * LF
ta = E1 / Pw
tb_ = (E1 + E2) / Pw
Ea = Pw * 60
mmelt = (Ea - E1) / LF
Eb = Pw * 180
Tb = (Eb - E1 - E2) / (m * CW)
Q.append(sq(3,
    r'一個 400 W 的電熱器把 0.15 kg、$-20$ °C 的冰加熱，冰（及水）不斷被攪拌。' + NOLOSS[0] + DZ('ci cw lf'),
    r'A 400 W heater heats 0.15 kg of ice at $-20$ °C, and the ice (and water) is stirred continuously. ' + NOLOSS[1] + DE('ci cw lf'),
    [P(3, 4, r'描述加熱 1.0 min 後的情況：寫出溫度，並求已熔化的冰的質量。', r'Describe the situation after 1.0 min of heating: state the temperature and find the mass of ice melted.',
       r'供給 $400(60)=%s$ J；冰升溫需 $0.15(2100)(20)=%s$ J \quad 1M\\餘下 $%s$ J $<0.15(3.34\times10^{5})=%s$ J，所以溫度是 0 °C，冰只熔化了一部分 \quad 1\\已熔化 $=\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1A' % (nm(Ea), sf(E1), nm(Ea - E1), nm(E2), nm(Ea - E1), sf(mmelt)),
       r'Energy supplied $400(60)=%s$ J; warming the ice needs $0.15(2100)(20)=%s$ J \quad 1M\\The remaining $%s$ J $<0.15(3.34\times10^{5})=%s$ J, so the temperature is 0 °C and only part of the ice has melted \quad 1\\Mass melted $=\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1A' % (nm(Ea), sf(E1), nm(Ea - E1), nm(E2), nm(Ea - E1), sf(mmelt)), '1M+1+1A'),
     P(2, 3, r'求加熱 3.0 min 後水的溫度。', r'Find the temperature of the water after 3.0 min of heating.',
       r'$400(180)-%s-%s=0.15(4200)\Delta T$ \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(E1), nm(E2), sf(Tb)),
       r'$400(180)-%s-%s=0.15(4200)\Delta T$ \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(E1), nm(E2), sf(Tb)), '1M+1A'),
     P(3, 5, r'描繪首 3.0 min 的溫度–時間線圖的形狀，並在圖上標示冰開始熔化及完全熔化的時刻（需計算）。', r'Sketch the shape of the temperature–time graph for the first 3.0 min, marking the times at which the ice starts to melt and finishes melting (calculation required).',
       r'開始熔化：$t=\dfrac{%s}{400}=%s$ s；完全熔化：$t=\dfrac{%s}{400}=%s$ s \quad 1M+1A\\線圖：由 $-20$ °C 斜線升至 0 °C（%s s），0 °C 平線至 %s s，之後以較小斜率（冰段的一半）升至 %s °C（180 s） \quad 1' % (sf(E1), sf(ta), nm(E1 + E2), sf(tb_), sf(ta), sf(tb_), sf(Tb)),
       r'Melting starts: $t=\dfrac{%s}{400}=%s$ s; melting ends: $t=\dfrac{%s}{400}=%s$ s \quad 1M+1A\\Graph: rises from $-20$ °C to 0 °C (%s s), flat at 0 °C until %s s, then rises with a smaller gradient (half that for ice) to %s °C (180 s) \quad 1' % (sf(E1), sf(ta), nm(E1 + E2), sf(tb_), sf(ta), sf(tb_), sf(Tb)), '1M+1A+1')]))

# SQ26 難：量度 l_v 及散熱速率
Pw, tt, dm = 200, 600, 0.0425
lvm = Pw * tt / dm
Pu = dm * LV / tt
Q.append(sq(3,
    r'一名學生用一個 200 W 的浸沒式電熱器使燒杯內的水保持沸騰，裝置如下圖所示。燒杯放在電子天平上（圖中沒有畫出天平），10 min 內天平讀數下降了 0.0425 kg。' + DZ('lv'),
    r'A student uses a 200 W immersion heater to keep the water in a beaker boiling; the set-up is shown in the figure. The beaker is placed on an electronic balance (not shown in the figure), and the reading falls by 0.0425 kg in 10 min.' + DE('lv'),
    [P(2, 3, r'由實驗數據求水的汽化比潛熱。', r'Find the specific latent heat of vaporization of water from the data.',
       r'$l_v=\dfrac{Pt}{m}=\dfrac{200(600)}{0.0425}$ \quad 1M\\$=%s$ J kg$^{-1}$ \quad 1A' % nm(lvm),
       r'$l_v=\dfrac{Pt}{m}=\dfrac{200(600)}{0.0425}$ \quad 1M\\$=%s$ J kg$^{-1}$ \quad 1A' % nm(lvm), '1M+1A'),
     P(3, 4, r'所得結果比標準值大。假設差異全因燒杯向周圍散熱，求散熱的平均速率。', r'The result is larger than the standard value. Assuming the difference is due entirely to heat lost from the beaker to the surroundings, find the average rate of heat loss.',
       r'用於汽化的功率 $=\dfrac{0.0425(2.26\times10^{6})}{600}$ \quad 1M\\$=%s$ W \quad 1A\\散熱速率 $=200-%s=%s$ W \quad 1A' % (sf(Pu), sf(Pu), sf(Pw - Pu)),
       r'Power used for vaporization $=\dfrac{0.0425(2.26\times10^{6})}{600}$ \quad 1M\\$=%s$ W \quad 1A\\Rate of heat loss $=200-%s=%s$ W \quad 1A' % (sf(Pu), sf(Pu), sf(Pw - Pu)), '1M+1A+1A'),
     P(1, 2, r'提出一個改善方法，以減少這項誤差。', r'Suggest one improvement to reduce this error.',
       r'用隔熱物料（如發泡膠）包裹燒杯／加上有孔的蓋。 \quad 1', r'Wrap the beaker with insulating material (e.g. polystyrene) / use a lid with a hole. \quad 1', '1')],
    **figs(fig_setup, ice=False, power='200 W', level=0.85)))

# SQ27 難：五段時間（含蒸汽）
m, Pw = 0.050, 500
E = [m * CI * 30, m * LF, m * CW * 100, m * LV, m * CS * 10]
ts_ = [e / Pw for e in E]
tot = sum(ts_)
rz = [[r'\textbf{質量}', r'\textbf{初態}', r'\textbf{末態}', r'\textbf{電熱器功率}'], ['0.050 kg', r'$-30$ °C 的冰', '110 °C 的蒸汽', '500 W']]
re_ = [[r'\textbf{Mass}', r'\textbf{Initial state}', r'\textbf{Final state}', r'\textbf{Heater power}'], ['0.050 kg', r'ice at $-30$ °C', 'steam at 110 °C', '500 W']]
Q.append(sq(3,
    r'在一個密封容器中加熱一些冰，有關資料如下表。假設沒有能量損失，且蒸汽不會逸出。' + DZ('ci cw cs lf lv'),
    r'Some ice is heated in a sealed container. The information is given in the table. Assume no energy loss and that no steam escapes.' + DE('ci cw cs lf lv'),
    [P(4, 5, r'求下列每一段所需的時間：(i) 冰升溫至 0 °C；(ii) 熔化；(iii) 水升溫至 100 °C；(iv) 沸騰；(v) 蒸汽升溫至 110 °C。',
       r'Find the time needed for each stage: (i) the ice warming to 0 °C; (ii) melting; (iii) the water warming to 100 °C; (iv) boiling; (v) the steam warming to 110 °C.',
       r'(i) $\dfrac{0.050(2100)(30)}{500}=%s$ s；(ii) $\dfrac{0.050(3.34\times10^{5})}{500}=%s$ s \quad 1A+1A\\(iii) $\dfrac{0.050(4200)(100)}{500}=%s$ s；(iv) $\dfrac{0.050(2.26\times10^{6})}{500}=%s$ s \quad 1A\\(v) $\dfrac{0.050(2000)(10)}{500}=%s$ s \quad 1A' % tuple(sf(x) for x in ts_),
       r'(i) $\dfrac{0.050(2100)(30)}{500}=%s$ s; (ii) $\dfrac{0.050(3.34\times10^{5})}{500}=%s$ s \quad 1A+1A\\(iii) $\dfrac{0.050(4200)(100)}{500}=%s$ s; (iv) $\dfrac{0.050(2.26\times10^{6})}{500}=%s$ s \quad 1A\\(v) $\dfrac{0.050(2000)(10)}{500}=%s$ s \quad 1A' % tuple(sf(x) for x in ts_), '4A'),
     P(1, 1, r'求總時間。', r'Find the total time.', r'%s s \quad 1A' % sf(tot), r'%s s \quad 1A' % sf(tot), '1A'),
     P(2, 3, r'若改用質量加倍的冰，並把電熱器功率減半，總時間變為多少？解釋你的答案。', r'If the mass of ice is doubled and the heater power is halved, what will the total time be? Explain your answer.',
       r'每段所需能量加倍，而功率減半，所以每段時間變為 4 倍 \quad 1\\總時間 $=4\times%s=%s$ s \quad 1A' % (sf(tot), sf(4 * tot)),
       r'The energy for each stage doubles while the power halves, so each stage takes 4 times as long \quad 1\\Total time $=4\times%s=%s$ s \quad 1A' % (sf(tot), sf(4 * tot)), '1+1A')],
    fig_zh=table(rz, [1.8, 2.7, 2.7, 2.4]), fig_en=table(re_, [1.8, 2.8, 2.8, 2.6])))

# SQ28 難：所需電熱器的額定功率
m, tt, eff = 0.60, 300, 0.70
E = m * (CI * 10 + LF + CW * 60)
Pu = E / tt
Pr = Pu / eff
Q.append(sq(3,
    r'一間食物工廠要在 5.0 min 內把 0.60 kg、$-10$ °C 的冰塊變成 60 °C 的水。所用電熱器的效率是 70%。' + DZ('ci cw lf'),
    r'A food factory needs to change 0.60 kg of ice at $-10$ °C into water at 60 °C within 5.0 min. The heater used has an efficiency of 70%.' + DE('ci cw lf'),
    [P(3, 4, r'求冰（及水）需要吸收的總能量。', r'Find the total energy that the ice (and water) must absorb.',
       r'$0.60(2100)(10)+0.60(3.34\times10^{5})+0.60(4200)(60)$ \quad 2M\\$=%s$ J \quad 1A' % nm(E),
       r'$0.60(2100)(10)+0.60(3.34\times10^{5})+0.60(4200)(60)$ \quad 2M\\$=%s$ J \quad 1A' % nm(E), '2M+1A'),
     P(1, 2, r'求冰（及水）吸收能量的最低平均速率。', r'Find the minimum average rate at which the ice (and water) must absorb energy.',
       r'$\dfrac{%s}{300}=%s$ W \quad 1A' % (nm(E), sf(Pu)), r'$\dfrac{%s}{300}=%s$ W \quad 1A' % (nm(E), sf(Pu)), '1A'),
     P(2, 2, r'求電熱器所需的最低額定功率。', r'Find the minimum power rating of the heater required.',
       r'$P=\dfrac{%s}{0.70}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Pu), sf(Pr)),
       r'$P=\dfrac{%s}{0.70}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Pu), sf(Pr)), '1M+1A')]))

# SQ29 難：兩個樣本的加熱曲線
TA = 10 * 9  # A 的水在 9 min 內以 10 °C/min 升溫
ptsA = [(0, -20), (1, 0), (9, 0), (11, 20)]
ptsB = [(0, -20), (2, 0), (18, 0), (20, 10)]
lfA = CI * 20 * 8


def fig29(L):
    """A、B 分開兩幅圖（上 A 下 B），用相同刻度，避免 0 °C 平線重疊。"""
    c = 0.36
    strip = lambda f: f[len(PIC):-len(END)]
    nm_ = {'zh': ('樣本 A', '樣本 B'), 'en': ('Sample A', 'Sample B')}[L]
    a = curve(L, ptsA, 21, 1, -20, 30, 5, c=c, xt=2, yt=2, dash=[(1, 0), (9, 0)])
    b = curve(L, ptsB, 21, 1, -20, 30, 5, c=c, xt=2, yt=2, dash=[(2, 0), (18, 0)])
    out = PIC + r'\begin{scope}[shift={(0,5.6)}]' + strip(a) + r'\node[font=\small\bfseries,fill=white,inner sep=2pt] at (5.2,3.3) {%s};\end{scope}' % nm_[0]
    out += r'\begin{scope}[shift={(0,0)}]' + strip(b) + r'\node[font=\small\bfseries,fill=white,inner sep=2pt] at (5.2,3.3) {%s};\end{scope}' % nm_[1]
    return out + END


Q.append(sq(3,
    r'兩個冰樣本 A 和 B 的初溫都是 $-20$ °C，用兩個相同的電熱器同時加熱，它們的溫度–時間線圖如下（上圖為 A，下圖為 B，兩圖刻度相同）。假設沒有能量損失。' + DZ('ci cw'),
    r'Two ice samples A and B, both initially at $-20$ °C, are heated at the same time by two identical heaters. Their temperature–time graphs are shown below (upper graph: A; lower graph: B; both graphs have the same scales). Assume no energy loss.' + DE('ci cw'),
    [P(2, 2, r'哪一個樣本的質量較大？它的質量是另一個的多少倍？', r'Which sample has the larger mass? How many times the mass of the other is it?',
       r'B \quad 1A\\B 升溫至 0 °C 的時間是 A 的 2 倍，所以質量是 A 的 2 倍 \quad 1A',
       r'B \quad 1A\\B takes twice as long as A to reach 0 °C, so its mass is twice that of A \quad 1A', '1A+1A'),
     P(2, 3, r'利用 A 的線圖，求冰的熔解比潛熱。', r'Using the graph of A, find the specific latent heat of fusion of ice.',
       r'A：冰升溫 1 min，熔化 8 min；$\dfrac{l_f}{c_\text{冰}(20)}=\dfrac{8}{1}$ \quad 1M\\$l_f=8(2100)(20)=%s$ J kg$^{-1}$ \quad 1A' % nm(lfA),
       r'A: warming 1 min, melting 8 min; $\dfrac{l_f}{c_\text{ice}(20)}=\dfrac{8}{1}$ \quad 1M\\$l_f=8(2100)(20)=%s$ J kg$^{-1}$ \quad 1A' % nm(lfA), '1M+1A'),
     P(3, 4, r'當 B 剛好全部熔化時（$t=18$ min），A 的溫度是多少？假設 A 的水仍未沸騰。', r'When B has just melted completely ($t=18$ min), what is the temperature of A? Assume the water of A has not yet boiled.',
       r'A 的冰升溫速率為 20 °C min$^{-1}$；水的比熱容量是冰的 2 倍，所以水升溫速率為 10 °C min$^{-1}$ \quad 1M+1A\\A 在 $t=9$ min 熔完，至 18 min 升溫 $9\times10=%d$ °C，溫度為 %d °C \quad 1A' % (TA, TA),
       r'A\'s ice warms at 20 °C min$^{-1}$; water has twice the specific heat capacity of ice, so the water warms at 10 °C min$^{-1}$ \quad 1M+1A\\A finishes melting at $t=9$ min, and by 18 min it has risen by $9\times10=%d$ °C, so its temperature is %d °C \quad 1A' % (TA, TA), '1M+1A+1A')],
    **figs(fig29)))

# SQ30 難：由時間反推冰的初溫
t1, t2 = 50, 400
dT = LF * t1 / (t2 * CI)
t3 = t2 * CW * 30 / LF
Q.append(sq(3,
    r'一塊冰從冷凍格取出後立即用功率恆定的電熱器加熱。冰需時 50 s 升至 0 °C，之後再需 400 s 才全部熔化。' + NOLOSS[0] + DZ('ci cw lf'),
    r'A piece of ice is taken out of a freezer and immediately heated by a heater of constant power. It takes 50 s to reach 0 °C and a further 400 s to melt completely. ' + NOLOSS[1] + DE('ci cw lf'),
    [P(3, 4, r'求冰的初溫。', r'Find the initial temperature of the ice.',
       r'$P(50)=mc_\text{冰}\Delta T$，$P(400)=ml_f$ \quad 1M\\$\Delta T=\dfrac{50}{400}\times\dfrac{3.34\times10^{5}}{2100}=%s$ °C \quad 1A\\初溫 $=-%s$ °C \quad 1A' % (sf(dT), sf(dT)),
       r'$P(50)=mc_\text{ice}\Delta T$, $P(400)=ml_f$ \quad 1M\\$\Delta T=\dfrac{50}{400}\times\dfrac{3.34\times10^{5}}{2100}=%s$ °C \quad 1A\\Initial temperature $=-%s$ °C \quad 1A' % (sf(dT), sf(dT)), '1M+1A+1A'),
     P(2, 3, r'冰全部熔化後，再要多久水溫才升至 30 °C？', r'After all the ice has melted, how much longer does it take for the water to reach 30 °C?',
       r'$\dfrac{t}{400}=\dfrac{c_\text{水}(30)}{l_f}$ \quad 1M\\$t=400\times\dfrac{4200\times30}{3.34\times10^{5}}=%s$ s \quad 1A' % sf(t3),
       r'$\dfrac{t}{400}=\dfrac{c_\text{water}(30)}{l_f}$ \quad 1M\\$t=400\times\dfrac{4200\times30}{3.34\times10^{5}}=%s$ s \quad 1A' % sf(t3), '1M+1A')]))

# =====================================================================
# S（20）
# =====================================================================
def S2(diff, marks, lines, zh, en, work_zh, work_en, **kw):
    Q.append(s(diff, marks, lines, zh, en, work_zh, work_en, **kw))


# S1 易
m = 0.30
E = m * LF + m * CW * 25
S2(1, 2, 3, r'求把 0.30 kg、0 °C 的冰變成 25 °C 的水所需的能量。' + DZ('cw lf'),
   r'Find the energy needed to change 0.30 kg of ice at 0 °C into water at 25 °C.' + DE('cw lf'),
   r'$E=0.30(3.34\times10^{5})+0.30(4200)(25)$ \quad 1M\\$=%s$ J \quad 1A' % nm(E),
   r'$E=0.30(3.34\times10^{5})+0.30(4200)(25)$ \quad 1M\\$=%s$ J \quad 1A' % nm(E))

# S2 易
m = 0.12
E = m * CW * 60 + m * LV
S2(1, 2, 3, r'求把 0.12 kg、40 °C 的水加熱至全部變成 100 °C 的蒸汽所需的能量。' + DZ('cw lv'),
   r'Find the energy needed to heat 0.12 kg of water at 40 °C until it all becomes steam at 100 °C.' + DE('cw lv'),
   r'$E=0.12(4200)(60)+0.12(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % nm(E),
   r'$E=0.12(4200)(60)+0.12(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % nm(E))

# S3 易
m, Pw = 0.25, 900
t = m * LF / Pw
S2(1, 2, 2, r'一個 900 W 的電熱器把 0.25 kg、0 °C 的冰全部熔化。' + NOLOSS[0] + '求所需的時間。' + DZ('lf'),
   r'A 900 W heater melts 0.25 kg of ice at 0 °C completely. ' + NOLOSS[1] + ' Find the time needed.' + DE('lf'),
   r'$t=\dfrac{0.25(3.34\times10^{5})}{900}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t),
   r'$t=\dfrac{0.25(3.34\times10^{5})}{900}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t))

# S4 易
m = 0.40
E = m * LF + m * CI * 5
S2(1, 2, 3, r'求把 0.40 kg、0 °C 的水變成 $-5$ °C 的冰需要移走的熱。' + DZ('ci lf'),
   r'Find the heat that must be removed to change 0.40 kg of water at 0 °C into ice at $-5$ °C.' + DE('ci lf'),
   r'$E=0.40(3.34\times10^{5})+0.40(2100)(5)$ \quad 1M\\$=%s$ J \quad 1A' % nm(E),
   r'$E=0.40(3.34\times10^{5})+0.40(2100)(5)$ \quad 1M\\$=%s$ J \quad 1A' % nm(E))

# S5 易
m = 0.025
E = m * LV + m * CW * 40
S2(1, 2, 3, r'0.025 kg、100 °C 的蒸汽凝結成水，再冷卻至 60 °C。求共放出的能量。' + DZ('cw lv'),
   r'0.025 kg of steam at 100 °C condenses into water, which then cools to 60 °C. Find the total energy released.' + DE('cw lv'),
   r'$E=0.025(2.26\times10^{6})+0.025(4200)(40)$ \quad 1M\\$=%s$ J \quad 1A' % nm(E),
   r'$E=0.025(2.26\times10^{6})+0.025(4200)(40)$ \quad 1M\\$=%s$ J \quad 1A' % nm(E))

# S6 易
m = 0.15
E = m * CI * 12 + m * LF
S2(1, 2, 3, r'求把 0.15 kg、$-12$ °C 的冰變成 0 °C 的水所需的能量。' + DZ('ci lf'),
   r'Find the energy needed to change 0.15 kg of ice at $-12$ °C into water at 0 °C.' + DE('ci lf'),
   r'$E=0.15(2100)(12)+0.15(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % nm(E),
   r'$E=0.15(2100)(12)+0.15(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % nm(E))

# S7 易
m, mb, Pw = 0.60, 0.050, 2400
E = m * CW * 70 + mb * LV
t = E / Pw
S2(1, 3, 3, r'一個 2400 W 的電熱水壺把 0.60 kg、30 °C 的水加熱至沸騰，並再使其中 0.050 kg 的水變成蒸汽。' + NOLOSS[0] + '求所需的總時間。' + DZ('cw lv'),
   r'A 2400 W kettle heats 0.60 kg of water at 30 °C to boiling and then changes 0.050 kg of it into steam. ' + NOLOSS[1] + ' Find the total time needed.' + DE('cw lv'),
   r'$E=0.60(4200)(70)+0.050(2.26\times10^{6})=%s$ J \quad 1M+1A\\$t=\dfrac{%s}{2400}=%s$ s \quad 1A' % (nm(E), nm(E), sf(t)),
   r'$E=0.60(4200)(70)+0.050(2.26\times10^{6})=%s$ J \quad 1M+1A\\$t=\dfrac{%s}{2400}=%s$ s \quad 1A' % (nm(E), nm(E), sf(t)))

# S8 中：求功率
m, tt = 0.18, 240
E = m * LF + m * CW * 30
Pw = E / tt
S2(2, 2, 3, r'一個電熱器在 4.0 min 內把 0.18 kg、0 °C 的冰變成 30 °C 的水。' + NOLOSS[0] + '求電熱器的功率。' + DZ('cw lf'),
   r'A heater changes 0.18 kg of ice at 0 °C into water at 30 °C in 4.0 min. ' + NOLOSS[1] + ' Find the power of the heater.' + DE('cw lf'),
   r'$P=\dfrac{0.18(3.34\times10^{5})+0.18(4200)(30)}{4.0\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw),
   r'$P=\dfrac{0.18(3.34\times10^{5})+0.18(4200)(30)}{4.0\times60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw))

# S9 中：求質量
Pw, tt = 1200, 600
m = Pw * tt / (CW * 30 + LV)
S2(2, 2, 3, r'一個 1200 W 的電熱水壺盛有一些 70 °C 的水。水壺開動 10 min 後，水剛好全部煲乾。' + NOLOSS[0] + '求壺內原有水的質量。' + DZ('cw lv'),
   r'A 1200 W kettle contains some water at 70 °C. After the kettle has been on for 10 min, the water has just all boiled away. ' + NOLOSS[1] + ' Find the original mass of water in the kettle.' + DE('cw lv'),
   r'$1200(600)=m[4200(30)+2.26\times10^{6}]$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m),
   r'$1200(600)=m[4200(30)+2.26\times10^{6}]$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m))

# S10 中：冷凍格
m, Pr = 0.25, 80
E = m * CW * 12 + m * LF
t = E / Pr
S2(2, 3, 3, r'冷凍格以 80 W 的穩定速率從 0.25 kg、12 °C 的水中移走熱。求水全部變成 0 °C 的冰所需的時間，答案以 min 表示。' + DZ('cw lf'),
   r'A freezer removes heat at a steady rate of 80 W from 0.25 kg of water at 12 °C. Find the time needed for the water to become ice at 0 °C completely, in min.' + DE('cw lf'),
   r'$E=0.25(4200)(12)+0.25(3.34\times10^{5})=%s$ J \quad 1M\\$t=\dfrac{%s}{80}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (nm(E), nm(E), sf(t), sf(t / 60)),
   r'$E=0.25(4200)(12)+0.25(3.34\times10^{5})=%s$ J \quad 1M\\$t=\dfrac{%s}{80}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (nm(E), nm(E), sf(t), sf(t / 60)))

# S11 中：沸騰時間 ÷ 加熱時間
r = LV / (CW * 80)
S2(2, 2, 3, r'用一個功率恆定的電熱器把一些 20 °C 的水加熱至沸騰，再繼續加熱直至全部水變成蒸汽。' + NOLOSS[0] + '沸騰階段所需的時間是加熱至沸騰所需時間的多少倍？' + DZ('cw lv'),
   r'Some water at 20 °C is heated by a heater of constant power to boiling, and heating continues until all the water has become steam. ' + NOLOSS[1] + ' How many times as long as the time to reach boiling is the boiling stage?' + DE('cw lv'),
   r'$\dfrac{t_v}{t_1}=\dfrac{ml_v}{mc(80)}=\dfrac{2.26\times10^{6}}{4200(80)}$ \quad 1M\\$=%s$ \quad 1A' % sf(r),
   r'$\dfrac{t_v}{t_1}=\dfrac{ml_v}{mc(80)}=\dfrac{2.26\times10^{6}}{4200(80)}$ \quad 1M\\$=%s$ \quad 1A' % sf(r))

# S12 中：加熱 2.0 min 後的溫度
m, Pw = 0.20, 600
E = Pw * 120
T1 = (E - m * LF) / (m * CW)
S2(2, 3, 4, r'一個 600 W 的電熱器加熱 0.20 kg、0 °C 的冰 2.0 min。' + NOLOSS[0] + '求 2.0 min 後水的溫度。' + DZ('cw lf'),
   r'A 600 W heater heats 0.20 kg of ice at 0 °C for 2.0 min. ' + NOLOSS[1] + ' Find the temperature of the water after 2.0 min.' + DE('cw lf'),
   r'供給 $600(120)=%s$ J；熔冰需 $0.20(3.34\times10^{5})=%s$ J，冰全部熔化 \quad 1M\\$%s-%s=0.20(4200)\Delta T$ \quad 1M\\$\theta=%s$ °C \quad 1A' % (nm(E), nm(m * LF), nm(E), nm(m * LF), sf(T1)),
   r'Energy supplied $600(120)=%s$ J; melting needs $0.20(3.34\times10^{5})=%s$ J, so all the ice melts \quad 1M\\$%s-%s=0.20(4200)\Delta T$ \quad 1M\\$\theta=%s$ °C \quad 1A' % (nm(E), nm(m * LF), nm(E), nm(m * LF), sf(T1)))

# S13 中：−25 °C 冰 → 100 °C 蒸汽
m = 0.050
E = m * (CI * 25 + LF + CW * 100 + LV)
S2(2, 3, 4, r'求把 0.050 kg、$-25$ °C 的冰全部變成 100 °C 的蒸汽所需的總能量。' + DZ('ci cw lf lv'),
   r'Find the total energy needed to change 0.050 kg of ice at $-25$ °C completely into steam at 100 °C.' + DE('ci cw lf lv'),
   r'$E=0.050[2100(25)+3.34\times10^{5}+4200(100)+2.26\times10^{6}]$ \quad 2M（漏一段扣 1 分）\\$=%s$ J \quad 1A' % nm(E),
   r'$E=0.050[2100(25)+3.34\times10^{5}+4200(100)+2.26\times10^{6}]$ \quad 2M (deduct 1 for each stage missing)\\$=%s$ J \quad 1A' % nm(E))

# S14 中：效率 85%
m, Pw, eff = 0.40, 1000, 0.85
E = m * LF + m * CW * 10
t = E / (Pw * eff)
S2(2, 3, 3, r'一個 1000 W 的電熱器效率為 85%。求它把 0.40 kg、0 °C 的冰變成 10 °C 的水所需的時間。' + DZ('cw lf'),
   r'A 1000 W heater has an efficiency of 85%. Find the time it takes to change 0.40 kg of ice at 0 °C into water at 10 °C.' + DE('cw lf'),
   r'$E=0.40(3.34\times10^{5})+0.40(4200)(10)=%s$ J \quad 1M\\有用功率 $=0.85(1000)=850$ W \quad 1M\\$t=%s$ s \quad 1A' % (nm(E), sf(t)),
   r'$E=0.40(3.34\times10^{5})+0.40(4200)(10)=%s$ J \quad 1M\\Useful power $=0.85(1000)=850$ W \quad 1M\\$t=%s$ s \quad 1A' % (nm(E), sf(t)))

# S15 中：105 °C 蒸汽 → 100 °C 水
m = 0.010
E = m * CS * 5 + m * LV
S2(2, 2, 3, r'0.010 kg、105 °C 的蒸汽冷卻，並全部凝結成 100 °C 的水。求放出的總能量。' + DZ('cs lv'),
   r'0.010 kg of steam at 105 °C cools and condenses completely into water at 100 °C. Find the total energy released.' + DE('cs lv'),
   r'$E=0.010(2000)(5)+0.010(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % nm(E),
   r'$E=0.010(2000)(5)+0.010(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % nm(E))

# S16 中：由冰升溫時間求熔化時間
t1 = 20
t2 = t1 * LF / (CI * 15)
S2(2, 2, 3, r'用功率恆定的電熱器加熱一塊 $-15$ °C 的冰，冰需時 20 s 升至 0 °C。' + NOLOSS[0] + '冰之後全部熔化還需要多少時間？' + DZ('ci lf'),
   r'A piece of ice at $-15$ °C is heated by a heater of constant power. It takes 20 s to reach 0 °C. ' + NOLOSS[1] + ' How much more time is needed for the ice to melt completely?' + DE('ci lf'),
   r'$\dfrac{t}{20}=\dfrac{l_f}{c_\text{冰}(15)}$ \quad 1M\\$t=20\times\dfrac{3.34\times10^{5}}{2100(15)}=%s$ s \quad 1A' % sf(t2),
   r'$\dfrac{t}{20}=\dfrac{l_f}{c_\text{ice}(15)}$ \quad 1M\\$t=20\times\dfrac{3.34\times10^{5}}{2100(15)}=%s$ s \quad 1A' % sf(t2))

# S17 中：煲走至剩 0.25 kg
m0, m1, Pw = 1.0, 0.25, 1500
t = (m0 - m1) * LV / Pw
S2(2, 2, 3, r'一個 1500 W 的電熱水壺內有 1.0 kg、100 °C 的沸水，水壺沒有自動關掉。' + NOLOSS[0] + '要多久壺內只剩下 0.25 kg 水？' + DZ('lv'),
   r'A 1500 W kettle contains 1.0 kg of boiling water at 100 °C and does not switch off. ' + NOLOSS[1] + ' How long does it take until only 0.25 kg of water is left?' + DE('lv'),
   r'汽化的質量 $=0.75$ kg；$t=\dfrac{0.75(2.26\times10^{6})}{1500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t),
   r'Mass vaporized $=0.75$ kg; $t=\dfrac{0.75(2.26\times10^{6})}{1500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t))

# S18 難：5.0 min 後的狀態
m, Pw = 0.30, 300
E = Pw * 300
E1, E2 = m * CI * 10, m * LF
mm = (E - E1) / LF
S2(3, 3, 4, r'一個 300 W 的電熱器把 0.30 kg、$-10$ °C 的冰加熱 5.0 min。' + NOLOSS[0] + '5.0 min 後還剩下多少冰？' + DZ('ci lf'),
   r'A 300 W heater heats 0.30 kg of ice at $-10$ °C for 5.0 min. ' + NOLOSS[1] + ' What mass of ice is left after 5.0 min?' + DE('ci lf'),
   r'供給 $300(300)=%s$ J；冰升溫需 $0.30(2100)(10)=%s$ J \quad 1M\\熔化的質量 $=\dfrac{%s-%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\剩下 $0.30-%s=%s$ kg \quad 1A' % (nm(E), sf(E1), nm(E), sf(E1), sf(mm), sf(mm), sf(m - mm)),
   r'Energy supplied $300(300)=%s$ J; warming the ice needs $0.30(2100)(10)=%s$ J \quad 1M\\Mass melted $=\dfrac{%s-%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\Left: $0.30-%s=%s$ kg \quad 1A' % (nm(E), sf(E1), nm(E), sf(E1), sf(mm), sf(mm), sf(m - mm)))

# S19 難：求冰的質量
Pw, tt = 700, 240
m = Pw * tt / (CI * 20 + LF + CW * 10)
S2(3, 3, 3, r'一個 700 W 的電熱器在 4.0 min 內把一些 $-20$ °C 的冰變成 10 °C 的水。' + NOLOSS[0] + '求冰的質量。' + DZ('ci cw lf'),
   r'A 700 W heater changes some ice at $-20$ °C into water at 10 °C in 4.0 min. ' + NOLOSS[1] + ' Find the mass of the ice.' + DE('ci cw lf'),
   r'$700(240)=m[2100(20)+3.34\times10^{5}+4200(10)]$ \quad 2M\\$m=%s$ kg \quad 1A' % sf(m),
   r'$700(240)=m[2100(20)+3.34\times10^{5}+4200(10)]$ \quad 2M\\$m=%s$ kg \quad 1A' % sf(m))

# S20 難：沸騰時散熱速率
Pw, tt, mb = 500, 300, 0.060
Pu = mb * LV / tt
S2(3, 3, 3, r'一個 500 W 的電熱器使燒杯內的水保持沸騰，5.0 min 內有 0.060 kg 的水變成蒸汽。求燒杯向周圍散熱的平均速率。' + DZ('lv'),
   r'A 500 W heater keeps the water in a beaker boiling, and 0.060 kg of water changes into steam in 5.0 min. Find the average rate at which the beaker loses heat to the surroundings.' + DE('lv'),
   r'用於汽化的功率 $=\dfrac{0.060(2.26\times10^{6})}{300}$ \quad 1M\\$=%s$ W \quad 1A\\散熱速率 $=500-%s=%s$ W \quad 1A' % (sf(Pu), sf(Pu), sf(Pw - Pu)),
   r'Power used for vaporization $=\dfrac{0.060(2.26\times10^{6})}{300}$ \quad 1M\\$=%s$ W \quad 1A\\Rate of heat loss $=500-%s=%s$ W \quad 1A' % (sf(Pu), sf(Pu), sf(Pw - Pu)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= len(q['parts']) <= 4 and 2 <= tot <= 8, (q['zh'][:30], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert abs(d[1] - 30) <= 3 and abs(d[2] - 50) <= 3 and abs(d[3] - 20) <= 3, d
    # 重算幾個關鍵答案
    chk(0.2 * LF / 500, 133.6)
    chk(0.5 * CW * 80 + 0.5 * LV, 1.298e6)
    chk((90000 - 4200 - 66800) / 840, 22.619, 1e-3)
    chk(0.1 * CI * 20 + 0.1 * LF + 0.1 * CW * 100 + 0.1 * LV + 0.1 * CS * 20, 309600)


_selfcheck()
