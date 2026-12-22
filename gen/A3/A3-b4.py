# A3 新題 批次 A3-b4：溫度–時間線圖（graph）及比熱容量（shc）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math, random
from figlib import thermometer, bulb

TOPICS = {'graph': {'zh': '溫度–時間線圖', 'en': 'Temperature–time graphs'},
          'shc': {'zh': '比熱容量', 'en': 'Specific heat capacity'}}


# ================= 數字格式 =================
def g(x, sf=3):
    """有效數字（保留尾 0，不用科學記數法）。"""
    if x == 0:
        return '0'
    neg = x < 0
    x = abs(x)
    e = math.floor(math.log10(x))
    d = sf - 1 - e
    v = round(x * (1 + 1e-12), d)
    if v != 0 and math.floor(math.log10(v)) != e:
        e += 1; d -= 1; v = round(x, d)
    s = ('%.*f' % (d, v)) if d > 0 else '%d' % round(v)
    return ('$-$' if neg else '') + s


def sci(x, sf=3):
    e = math.floor(math.log10(abs(x)))
    m = round(x / 10 ** e * (1 + 1e-12), sf - 1)
    if abs(m) >= 10:
        m /= 10; e += 1
    return ('%.*f' % (sf - 1, m)) + r'\times10^{%d}' % e


def S(x, sf=3):
    return '$' + sci(x, sf) + '$'


UC = r'J kg$^{-1}$ °C$^{-1}$'
UH = r'J °C$^{-1}$'
UR = r'°C min$^{-1}$'
URS = r'°C s$^{-1}$'
CWZ = '（水的比熱容量 = 4200 ' + UC + '）'
CWE = ' (Specific heat capacity of water = 4200 ' + UC + '.)'
CW = 4200


# ================= 圖 =================
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def _f(v):
    v = round(v, 6)
    return ('%g' % v)


def graph(xmax, xmaj, ymin, ymax, ymaj, curves=(), xlab=r'$t$ / min', ylab=r'$\theta$ / °C', u=0.8, minor=5,
          extra=(), xe=1, ye=1, xmin=0):
    """方格線圖：兩軸每主刻度同為 u cm（正方形方格）；每主格分 minor 小格。
    curves: [dict(pts=[(x,y)], lab, at=(x,y), an='above', st='thick')]
    extra: ('ln', x1,y1,x2,y2, style) / ('tx', x,y, text, anchor) / ('pt', x,y)"""
    nx = round((xmax - xmin) / xmaj); ny = round((ymax - ymin) / ymaj)
    W_, H_ = nx * u, ny * u
    X = lambda v: (v - xmin) / xmaj * u
    Y = lambda v: (v - ymin) / ymaj * u
    b = PIC
    b += r'\draw[gray!28,line width=0.2pt] (0,0) grid[step=%.4f] (%.4f,%.4f);' % (u / minor, W_, H_)
    b += r'\draw[gray!60,line width=0.35pt] (0,0) grid[step=%.4f] (%.4f,%.4f);' % (u, W_, H_)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (W_ + 0.45, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (H_ + 0.45, ylab)
    for i in range(0, nx + 1, xe):
        if i == 0 and xmin == 0 and ymin == 0:
            continue
        b += r'\node[below,font=\footnotesize,inner sep=%s] at (%.3f,0) {%s};' % ('4pt' if i == 0 else '2pt', i * u, _f(xmin + i * xmaj))
    for j in range(0, ny + 1, ye):
        if j == 0 and xmin == 0 and ymin == 0:
            continue
        b += r'\node[left,font=\footnotesize,inner sep=%s] at (0,%.3f) {%s};' % ('4pt' if j == 0 else '2pt', j * u, _f(ymin + j * ymaj))
    if xmin == 0 and ymin == 0:
        b += r'\node[below left,font=\footnotesize,inner sep=2pt] at (0,0) {0};'
    for c in curves:
        pts = c['pts']
        b += r'\draw[%s] %s;' % (c.get('st', 'thick'), ' -- '.join('(%.3f,%.3f)' % (X(a), Y(v)) for a, v in pts))
        if c.get('lab'):
            ax, ay = c['at']
            b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (c.get('an', 'above'), X(ax), Y(ay), c['lab'])
    for e in extra:
        if e[0] == 'ln':
            b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (e[5], X(e[1]), Y(e[2]), X(e[3]), Y(e[4]))
        elif e[0] == 'tx':
            b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (e[4], X(e[1]), Y(e[2]), e[3])
        elif e[0] == 'pt':
            b += r'\fill (%.3f,%.3f) circle (1.6pt);' % (X(e[1]), Y(e[2]))
        elif e[0] == 'x':
            b += r'\draw[thick] (%.3f,%.3f) -- ++(0.09,0.09) (%.3f,%.3f) -- ++(-0.09,0.09) (%.3f,%.3f) -- ++(0.09,-0.09) (%.3f,%.3f) -- ++(-0.09,-0.09);' % ((X(e[1]), Y(e[2])) * 4)
    return b + END


def lin(t0, y0, t1, y1):
    return [(t0, y0), (t1, y1)]


def heat(th0, ths, s0, t1, t0=0.0, n=40):
    """有熱散失的加熱曲線：θ = θs − (θs − θ0)e^{−(t−t0)/τ}，起始斜率 s0。"""
    tau = (ths - th0) / s0
    return [(t0 + (t1 - t0) * i / n, ths - (ths - th0) * math.exp(-((t1 - t0) * i / n) / tau)) for i in range(n + 1)]


def cool(th0, thr, s0, t1, t0=0.0, n=40):
    """冷卻曲線：θ = θr + (θ0 − θr)e^{−t/τ}，起始斜率 −s0。"""
    tau = (th0 - thr) / s0
    return [(t0 + (t1 - t0) * i / n, thr + (th0 - thr) * math.exp(-((t1 - t0) * i / n) / tau)) for i in range(n + 1)]


W = {'zh': {'beaker': '燒杯', 'heater': '浸沒式電熱器', 'ps': '電源', 'stir': '攪拌器', 'therm': '溫度計',
            'lid': '蓋', 'jm': '焦耳計', 'block': '金屬塊', 'lag': '隔熱物料'},
     'en': {'beaker': 'beaker', 'heater': 'immersion heater', 'ps': 'power supply', 'stir': 'stirrer',
            'therm': 'thermometer', 'lid': 'lid', 'jm': 'joulemeter', 'block': 'metal block', 'lag': 'insulation'}}


def fig_beaker(L, liquid, lid=False, stir=True, jm=False):
    """燒杯 + 浸沒式電熱器 + 溫度計（+ 攪拌器），電熱器接電源（或經焦耳計）。"""
    t = W[L]
    b = r'\fill[gray!15] (0.04,0.04) rectangle (2.36,1.8);'
    b += r'\draw[line width=1.4pt] (0,2.6) -- (0,0) -- (2.4,0) -- (2.4,2.6);'
    if lid:
        b += r'\draw[line width=1.6pt] (-0.15,2.65) -- (2.55,2.65);'
        b += r'\draw[gray] (2.3,2.65) -- (2.9,2.95) node[right,black,inner sep=1pt] {%s};' % t['lid']
    b += r'\draw[line width=2.2pt] (0.55,3.5) -- (0.55,0.75);'
    zz = ' -- '.join('(%.3f,%.3f)' % (0.55 + (0.18 if i % 2 else -0.18), 0.75 - i * 0.09) for i in range(7))
    b += r'\draw[line width=0.9pt] (0.55,0.75) -- %s;' % zz
    b += r'\draw[line width=0.6pt] (0.5,3.5) -- (0.5,3.85) -- (3.7,3.85); \draw[line width=0.6pt] (0.6,3.5) -- (0.6,3.7) -- (3.7,3.7);'
    b += thermometer(1.3, 0.45, length=3.3, level=0.35)
    if stir:
        b += r'\draw[line width=0.8pt] (1.95,3.3) -- (1.95,0.3); \draw[line width=0.8pt] (1.7,0.3) -- (2.2,0.3);'
        b += r'\draw[gray] (1.95,2.55) -- (2.9,2.75) node[right,black,inner sep=1pt] {%s};' % t['stir']
    b += r'\node[below,inner sep=3pt] at (1.2,-0.05) {%s};' % t['beaker']
    b += r'\draw[gray] (2.4,1.1) -- (2.9,1.1) node[right,black,inner sep=1pt] {%s};' % liquid
    b += r'\draw[gray] (0.55,2.2) -- (-0.4,2.2) node[left,black,inner sep=1pt] {%s};' % t['heater']
    b += r'\draw[gray] (1.3,3.55) -- (1.3,4.25) node[above,black,inner sep=1pt] {%s};' % t['therm']
    if jm:
        b += r'\draw[line width=0.8pt,fill=white] (3.7,3.35) rectangle (5.7,4.25); \node at (4.7,3.8) {%s};' % t['jm']
        b += r'\draw[line width=0.6pt] (5.7,3.8) -- (6.2,3.8) -- (6.2,2.4); \draw[line width=0.6pt] (5.7,3.6) -- (6.0,3.6) -- (6.0,2.4);'
        b += r'\draw[line width=0.8pt,fill=white] (5.0,1.6) rectangle (7.2,2.4); \node at (6.1,2.0) {%s};' % t['ps']
    else:
        b += r'\draw[line width=0.6pt] (3.7,3.85) -- (4.2,3.85) -- (4.2,2.4); \draw[line width=0.6pt] (3.7,3.7) -- (4.0,3.7) -- (4.0,2.4);'
        b += r'\draw[line width=0.8pt,fill=white] (3.3,1.6) rectangle (4.9,2.4); \node at (4.1,2.0) {%s};' % t['ps']
    return PIC + b + END


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


def F(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ================= 題目建構 =================
CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(3404)


def _pick():
    m = min(CNT.values())
    return _rnd.choice([k for k in 'ABCD' if CNT[k] == m])


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """correct / wrong 可以是字串或 (中, 英)。why 內 @1 @2 @3 換成三個錯誤選項的字母。"""
    letter = letter or _pick()
    CNT[letter] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    wl = [c for c in 'ABCD' if c != letter]
    for i, c in enumerate(wl):
        why_zh = why_zh.replace('@%d' % (i + 1), c)
        why_en = why_en.replace('@%d' % (i + 1), c)
    d = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'answer': letter,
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


def mcfix(diff, zh, en, opts, letter, why_zh, why_en, **kw):
    """選項次序固定（例如「線 A」至「線 D」）。"""
    CNT[letter] += 1
    d = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
    else:
        d['opts'] = list(opts)
    CHECK.append((d.get('opts_zh', d.get('opts')), d.get('opts_zh', d.get('opts'))['ABCD'.index(letter)], letter))
    d.update(kw)
    return d


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
_ORD = ['1', '2', '3', '12', '13', '23', '123']


def mcs(diff, zh, en, cor, wrong, why_zh, why_en, **kw):
    keys = sorted([cor] + list(wrong), key=_ORD.index)
    letter = 'ABCD'[keys.index(cor)]
    CNT[letter] += 1
    opts = [ST[k] for k in keys]
    d = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en,
         'opts_zh': [o[0] for o in opts], 'opts_en': [o[1] for o in opts]}
    CHECK.append((d['opts_zh'], ST[cor][0], letter))
    CHECK.append((d['opts_en'], ST[cor][1], letter))
    d.update(kw)
    return d


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': TP, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 課題 graph：溫度–時間線圖 —— MC 33
# =====================================================================
TP = 'graph'
NLZ = '假設沒有熱散失。'
NLE = 'Assume no heat loss.'

# G1 易：由直線斜率求升溫率
Q.append(mc(1,
    r'用電熱器加熱一杯液體，線圖顯示液體溫度 $\theta$ 隨時間 $t$ 的變化。液體溫度上升的速率是多少？',
    r'A cup of liquid is heated by an electric heater. The graph shows how the temperature $\theta$ of the liquid varies with time $t$. What is the rate of rise in temperature of the liquid?',
    '5.0 ' + UR, ['7.5 ' + UR, '0.20 ' + UR, '40 ' + UR],
    r'斜率 $=\dfrac{\Delta\theta}{\Delta t}=\dfrac{60-20}{8-0}=5.0$ ' + UR + r'。@1 用末溫 60 °C 除以 8 min，沒有減去初溫；@2 把 $\dfrac{\Delta t}{\Delta\theta}$ 倒轉了；@3 只是溫度升幅，沒有除以時間。',
    r'Slope $=\dfrac{\Delta\theta}{\Delta t}=\dfrac{60-20}{8-0}=5.0$ ' + UR + '. @1 divides the final temperature 60 °C by 8 min without subtracting the initial temperature; @2 inverts the ratio; @3 is only the temperature rise, not divided by time.',
    fig=graph(8, 1, 0, 70, 10, [dict(pts=lin(0, 20, 8, 60))], u=0.65)))

# G2 易：由線圖求電熱器功率
_m, _a, _b, _t = 0.40, 18, 42, 4
_P = _m * CW * (_b - _a) / (_t * 60)
Q.append(mc(1,
    r'用一個浸沒式電熱器加熱 0.40 kg 水，線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。電熱器的功率是多少？' + NLZ + CWZ,
    r'0.40 kg of water is heated by an immersion heater. The graph shows how the water temperature $\theta$ varies with time $t$. What is the power of the heater? ' + NLE + CWE,
    g(_P) + ' W', [g(_m * CW * (_b - _a) / _t) + ' W', g(_m * CW * _b / (_t * 60)) + ' W', g(_m * CW * (_b - _a)) + ' W'],
    r'由圖，4 min 內 $\Delta\theta=42-18=24$ °C。$P=\dfrac{mc\Delta\theta}{t}=\dfrac{0.40\times4200\times24}{4\times60}=%s$ W。@1 沒有把 4 min 換成 240 s；@2 用末溫 42 °C 代替溫度差；@3 是水吸收的能量（J），沒有除以時間。' % g(_P),
    r'From the graph, $\Delta\theta=42-18=24$ °C in 4 min. $P=\dfrac{mc\Delta\theta}{t}=\dfrac{0.40\times4200\times24}{4\times60}=%s$ W. @1 does not convert 4 min into 240 s; @2 uses the final temperature 42 °C instead of the rise; @3 is the energy absorbed (J), not divided by time.' % g(_P),
    fig=graph(5, 1, 10, 50, 10, [dict(pts=lin(0, 18, 5, 48))], u=0.8, extra=[('ln', 4, 10, 4, 42, 'dashed'), ('ln', 0, 42, 4, 42, 'dashed'), ('pt', 4, 42)])))

# G3 易：兩液體同質量、同電熱器，比較比熱容量
Q.append(mc(1,
    r'用兩個相同的電熱器分別加熱質量相同的液體 X 和 Y，線圖顯示它們的溫度 $\theta$ 隨時間 $t$ 的變化。' + NLZ + '下列哪項正確？',
    r'Two identical heaters are used to heat liquids X and Y of the same mass separately. The graph shows how their temperatures $\theta$ vary with time $t$. ' + NLE + ' Which of the following is correct?',
    ('Y 的比熱容量較大，因為它的線斜率較小。', 'Y has a larger specific heat capacity because its line has a smaller slope.'),
    [('X 的比熱容量較大，因為它的線斜率較大。', 'X has a larger specific heat capacity because its line has a greater slope.'),
     ('X 和 Y 的比熱容量相同，因為它們由同一溫度開始加熱。', 'X and Y have the same specific heat capacity because they start at the same temperature.'),
     ('X 吸收能量的速率較大。', 'X absorbs energy at a greater rate.')],
    r'斜率 $\dfrac{\Delta\theta}{t}=\dfrac{P}{mc}$。$P$ 和 $m$ 相同，斜率與 $c$ 成反比，Y 的斜率較小，所以 Y 的 $c$ 較大。@1 把反比當作正比；@2 初溫相同與 $c$ 無關；@3 兩個電熱器相同，吸收能量的速率相同。',
    r'Slope $\dfrac{\Delta\theta}{t}=\dfrac{P}{mc}$. With the same $P$ and $m$, the slope is inversely proportional to $c$; Y has the smaller slope, so Y has the larger $c$. @1 treats the inverse proportion as a direct one; @2 the same initial temperature says nothing about $c$; @3 the heaters are identical, so energy is absorbed at the same rate.',
    fig=graph(6, 1, 0, 60, 10, [dict(pts=lin(0, 20, 6, 56), lab='X', at=(6, 56), an='right'),
                               dict(pts=lin(0, 20, 6, 38), lab='Y', at=(6, 38), an='right')], u=0.7)))

# G4 易：曲線變平的原因
Q.append(mc(1,
    r'用一個功率恆定的電熱器加熱一燒杯水，水的初溫等於室溫。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。為甚麼曲線的斜率隨時間減小？',
    r'A beaker of water, initially at room temperature, is heated by a heater of constant power. The graph shows how the water temperature $\theta$ varies with time $t$. Why does the slope of the curve decrease with time?',
    ('水溫愈高，水散失熱至周圍環境的速率愈大。', 'The higher the water temperature, the greater the rate of heat loss to the surroundings.'),
    [('電熱器的功率隨時間減小。', 'The power of the heater decreases with time.'),
     ('水的比熱容量隨溫度上升而增加。', 'The specific heat capacity of water increases as the temperature rises.'),
     ('水溫愈高，水吸收的能量愈多。', 'The higher the water temperature, the more energy the water absorbs.')],
    r'電熱器以恆定速率供給能量，但水溫高於室溫愈多，散失熱的速率愈大，用來令水升溫的淨功率愈小，所以斜率減小。@1 題目說功率恆定；@2 在這溫度範圍內水的比熱容量可視為不變；@3 正好相反，水溫高時用來升溫的能量較少。',
    r'The heater supplies energy at a constant rate, but the further the water is above room temperature, the faster it loses heat, so less power is left to raise its temperature and the slope decreases. @1 the power is stated to be constant; @2 the specific heat capacity of water can be taken as constant over this range; @3 it is the opposite: less energy goes into raising the temperature when the water is hot.',
    fig=graph(20, 4, 0, 80, 20, [dict(pts=heat(22, 76, 6, 20))], u=0.85, xe=1)))

# G5 中：同一液體、同一電熱器，比較質量
Q.append(mc(2,
    r'用同一個電熱器先後加熱兩份水 P 和 Q，兩份水的初溫相同。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。' + NLZ + 'P 和 Q 的質量之比 $m_P : m_Q$ 是多少？',
    r'The same heater is used to heat two portions of water, P and Q, one after the other. Both start at the same temperature. The graph shows how the water temperature $\theta$ varies with time $t$. ' + NLE + ' What is the ratio of masses $m_P : m_Q$?',
    '1 : 4', ['4 : 1', '1 : 2', '3 : 2'],
    r'P 的斜率 $=\dfrac{60-20}{5}=8$ ' + UR + r'，Q 的斜率 $=\dfrac{40-20}{10}=2$ ' + UR + r'。$P$ 和 $c$ 相同，斜率 $\propto\dfrac{1}{m}$，所以 $m_P:m_Q=2:8=1:4$。@1 把斜率之比當作質量之比；@2 比較的是 P 和 Q 末溫的升幅（40 °C 與 20 °C），沒有考慮時間不同；@3 是兩條線末溫之比 60 : 40。',
    r'Slope of P $=\dfrac{60-20}{5}=8$ ' + UR + r', slope of Q $=\dfrac{40-20}{10}=2$ ' + UR + r'. With the same $P$ and $c$, slope $\propto\dfrac{1}{m}$, so $m_P:m_Q=2:8=1:4$. @1 takes the ratio of slopes as the ratio of masses; @2 compares only the temperature rises (40 °C and 20 °C), ignoring the different times; @3 is the ratio of the final temperatures 60 : 40.',
    fig=graph(10, 1, 0, 70, 10, [dict(pts=lin(0, 20, 5, 60), lab='P', at=(5, 60), an='above'),
                                dict(pts=lin(0, 20, 10, 40), lab='Q', at=(10, 40), an='right')], u=0.6,
              extra=[('pt', 5, 60), ('pt', 10, 40)])))

# G6 中：由線圖求液體的比熱容量
_P, _m = 60, 0.30
_c = _P * 300 / (_m * 24)
Q.append(mc(2,
    r'用一個 60 W 的電熱器加熱 0.30 kg 某液體，線圖顯示液體溫度 $\theta$ 隨時間 $t$ 的變化。' + NLZ + '液體的比熱容量是多少？',
    r'0.30 kg of a liquid is heated by a 60 W heater. The graph shows how the temperature $\theta$ of the liquid varies with time $t$. ' + NLE + ' What is the specific heat capacity of the liquid?',
    g(_c) + ' ' + UC, [g(_P * 5 / (_m * 24)) + ' ' + UC, g(_P * 300 / (_m * 44)) + ' ' + UC, g(_P * 300 / (300 * 24)) + ' ' + UC],
    r'由圖，5 min 內 $\Delta\theta=44-20=24$ °C。$c=\dfrac{Pt}{m\Delta\theta}=\dfrac{60\times300}{0.30\times24}=%s$ ' % g(_c) + UC + r'。@1 沒有把 5 min 換成 300 s；@2 用末溫 44 °C 代替溫度差；@3 把質量寫成 300 g 而沒有換成 kg。',
    r'From the graph, $\Delta\theta=44-20=24$ °C in 5 min. $c=\dfrac{Pt}{m\Delta\theta}=\dfrac{60\times300}{0.30\times24}=%s$ ' % g(_c) + UC + r'. @1 does not convert 5 min into 300 s; @2 uses the final temperature 44 °C instead of the rise; @3 uses 300 g without converting to kg.',
    fig=graph(6, 1, 10, 50, 10, [dict(pts=lin(0, 20, 6, 48.8))], u=0.8, extra=[('ln', 5, 10, 5, 44, 'dashed'), ('ln', 0, 44, 5, 44, 'dashed'), ('pt', 5, 44)])))

# G7 中：質量加倍，選線
_L7 = _pick()
_sl = {'correct': 3, 'w': [12, 1.5, 4]}
_order = list(_sl['w'])
_order.insert('ABCD'.index(_L7), _sl['correct'])
_cur = [dict(pts=lin(0, 20, 5, 20 + 6 * 5), lab='X', at=(5, 50), an='right', st='very thick')]
for _i, _k in enumerate(_order):
    _end = min(5, 60 / _k)
    _cur.append(dict(pts=lin(0, 20, _end, 20 + _k * _end), lab='ABCD'[_i], at=(_end, 20 + _k * _end), an='right' if _end == 5 else 'above'))
Q.append(mcfix(2,
    r'用一個電熱器加熱 0.20 kg 水，線 X（粗線）顯示水溫 $\theta$ 隨時間 $t$ 的變化。若改用同一個電熱器加熱 0.40 kg、初溫相同的水，哪一條線最能代表新的結果？' + NLZ,
    r'0.20 kg of water is heated by a heater. Line X (thick line) shows how the water temperature $\theta$ varies with time $t$. If the same heater is used to heat 0.40 kg of water at the same initial temperature, which line best represents the new result? ' + NLE,
    [('線 A', 'Line A'), ('線 B', 'Line B'), ('線 C', 'Line C'), ('線 D', 'Line D')], _L7,
    r'X 的斜率 $=\dfrac{50-20}{5}=6$ ' + UR + r'。斜率 $=\dfrac{P}{mc}\propto\dfrac{1}{m}$，質量加倍，斜率減半為 3 ' + UR + '，即 5 min 時到達 35 °C 的線 %s。斜率 12 ' % _L7 + UR + ' 的線是誤以為斜率與質量成正比；斜率 1.5 ' + UR + ' 是減至四分之一；斜率 4 ' + UR + ' 沒有根據。',
    r'Slope of X $=\dfrac{50-20}{5}=6$ ' + UR + r'. Slope $=\dfrac{P}{mc}\propto\dfrac{1}{m}$; doubling the mass halves the slope to 3 ' + UR + ', i.e. line %s, which reaches 35 °C at 5 min. The line of slope 12 ' % _L7 + UR + ' wrongly takes the slope to be proportional to the mass; the line of slope 1.5 ' + UR + ' is a quarter of the slope; the line of slope 4 ' + UR + ' has no basis.',
    fig=graph(5, 1, 0, 80, 10, _cur, u=0.9, minor=5)))

# G8 中：θ–Q 線圖求比熱容量
_m = 0.50
_c = 18000 / (_m * 40)
Q.append(mc(2,
    r'一塊 0.50 kg 的金屬塊被加熱，線圖顯示金屬塊的溫度 $\theta$ 隨它吸收的能量 $E$ 的變化。金屬的比熱容量是多少？',
    r'A 0.50 kg metal block is heated. The graph shows how the temperature $\theta$ of the block varies with the energy $E$ it absorbs. What is the specific heat capacity of the metal?',
    g(_c) + ' ' + UC, [g(18000 / 40) + ' ' + UC, g(18000 / (_m * 60)) + ' ' + UC, g(18 / (_m * 40)) + ' ' + UC],
    r'由圖，吸收 18 kJ 時 $\Delta\theta=60-20=40$ °C。$c=\dfrac{E}{m\Delta\theta}=\dfrac{18000}{0.50\times40}=%s$ ' % g(_c) + UC + '。@1 是金屬塊的熱容量（沒有除以質量）；@2 用末溫 60 °C 代替溫度差；@3 沒有把 kJ 換成 J。',
    r'From the graph, $\Delta\theta=60-20=40$ °C when 18 kJ is absorbed. $c=\dfrac{E}{m\Delta\theta}=\dfrac{18000}{0.50\times40}=%s$ ' % g(_c) + UC + '. @1 is the heat capacity of the block (not divided by the mass); @2 uses the final temperature 60 °C instead of the rise; @3 does not convert kJ into J.',
    fig=graph(20, 4, 0, 70, 10, [dict(pts=lin(0, 20, 20, 20 + 40 / 18 * 20))], xlab=r'$E$ / kJ', u=0.8,
              extra=[('ln', 18, 0, 18, 60, 'dashed'), ('ln', 0, 60, 18, 60, 'dashed'), ('pt', 18, 60)])))

# G9 難：不同質量的兩種液體，比較比熱容量
_mX, _mY, _sX, _sY = 1.0, 2.0, 4, 3
_r = (_mY * _sY) / (_mX * _sX)
Q.append(mc(3,
    r'用兩個相同的電熱器分別加熱 1.0 kg 液體 X 和 2.0 kg 液體 Y，線圖顯示它們的溫度 $\theta$ 隨時間 $t$ 的變化。' + NLZ + 'X 與 Y 的比熱容量之比 $c_X : c_Y$ 是多少？',
    r'Two identical heaters heat 1.0 kg of liquid X and 2.0 kg of liquid Y separately. The graph shows how their temperatures $\theta$ vary with time $t$. ' + NLE + ' What is the ratio of specific heat capacities $c_X : c_Y$?',
    '3 : 2', ['2 : 3', '3 : 8', '8 : 3'],
    r'X 的斜率 $=\dfrac{60-20}{10}=4$ ' + UR + r'，Y 的斜率 $=\dfrac{50-20}{10}=3$ ' + UR + r'。$c=\dfrac{P}{m\times\text{斜率}}$，$P$ 相同：$\dfrac{c_X}{c_Y}=\dfrac{m_Y\times3}{m_X\times4}=\dfrac{2.0\times3}{1.0\times4}=\dfrac{3}{2}$。@1 把比例倒轉；@2 只考慮斜率之比 3 : 4 再除以質量比，把質量放錯位置；@3 是 @2 的倒數。',
    r'Slope of X $=\dfrac{60-20}{10}=4$ ' + UR + r', slope of Y $=\dfrac{50-20}{10}=3$ ' + UR + r'. $c=\dfrac{P}{m\times\text{slope}}$ with the same $P$: $\dfrac{c_X}{c_Y}=\dfrac{m_Y\times3}{m_X\times4}=\dfrac{2.0\times3}{1.0\times4}=\dfrac{3}{2}$. @1 inverts the ratio; @2 puts the masses on the wrong side (3 : 4 divided by the mass ratio); @3 is the reciprocal of @2.',
    fig=graph(10, 2, 0, 70, 10, [dict(pts=lin(0, 20, 10, 60), lab='X', at=(10, 60), an='right'),
                                 dict(pts=lin(0, 20, 10, 50), lab='Y', at=(10, 50), an='right')], u=0.65)))
assert abs(_r - 1.5) < 1e-9

# G10 中：冷卻曲線切線求散失熱的速率
_tau = 17.5
_th0 = 25 + 35 * math.exp(11 / _tau)
_rate = 0.25 * CW * 2 / 60
Q.append(mc(2,
    r'一杯 0.25 kg 的熱水放在室溫 25 °C 的房間內冷卻，線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化，虛線是曲線在 $\theta=60$ °C 時的切線。當水溫是 60 °C 時，水散失熱的速率是多少？杯的熱容量可忽略。' + CWZ,
    r'A cup of 0.25 kg of hot water cools in a room at 25 °C. The graph shows how the water temperature $\theta$ varies with time $t$. The dashed line is the tangent to the curve at $\theta=60$ °C. What is the rate of heat loss from the water when its temperature is 60 °C? The heat capacity of the cup is negligible.' + CWE,
    g(_rate) + ' W', [g(0.25 * CW * 2) + ' W', g(CW * 2 / 60) + ' W', g(250 * CW * 2 / 60) + ' W'],
    r'切線斜率 $=\dfrac{42-82}{20-0}=-2.0$ ' + UR + r'。散失熱的速率 $=mc\left|\dfrac{\Delta\theta}{\Delta t}\right|=0.25\times4200\times\dfrac{2.0}{60}=%s$ W。@1 沒有把 min 換成 s；@2 漏乘水的質量 0.25 kg（$4200\times\dfrac{2.0}{60}$）；@3' % g(_rate) + ' 用了 250 g 而沒有換成 kg。',
    r'Slope of tangent $=\dfrac{42-82}{20-0}=-2.0$ ' + UR + r'. Rate of heat loss $=mc\left|\dfrac{\Delta\theta}{\Delta t}\right|=0.25\times4200\times\dfrac{2.0}{60}=%s$ W. @1 does not convert min into s; @2 leaves out the mass 0.25 kg of the water ($4200\times\dfrac{2.0}{60}$); @3' % g(_rate) + ' uses 250 g without converting to kg.',
    fig=graph(30, 5, 20, 100, 10, [dict(pts=cool(_th0, 25, (_th0 - 25) / _tau, 30))], u=0.7,
              extra=[('ln', 0, 82, 20, 42, 'dashed'), ('pt', 11, 60), ('pt', 0, 82), ('pt', 20, 42)])))

# G11 中：初始切線求功率
_s0, _ths = 3.0, 70
_tau = (_ths - 25) / _s0
_th20 = _ths - (_ths - 25) * math.exp(-20 / _tau)
_P = 0.30 * CW * _s0 / 60
_Pavg = 0.30 * CW * (_th20 - 25) / (20 * 60)
Q.append(mc(2,
    r'用一個電熱器加熱 0.30 kg 水，水的初溫等於室溫 25 °C。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化，虛線是曲線在 $t=0$ 時的切線。電熱器的功率最接近多少？' + CWZ,
    r'0.30 kg of water, initially at room temperature 25 °C, is heated by a heater. The graph shows how the water temperature $\theta$ varies with time $t$. The dashed line is the tangent to the curve at $t=0$. What is the power of the heater closest to?' + CWE,
    g(_P, 2) + ' W', [g(0.30 * CW * _s0, 2) + ' W', g(_Pavg, 2) + ' W', g(CW * _s0 / 60, 2) + ' W'],
    r'在 $t=0$ 時水溫等於室溫，沒有熱散失，所以起始斜率 $=\dfrac{55-25}{10}=3.0$ ' + UR + r' 只由電熱器決定：$P=0.30\times4200\times\dfrac{3.0}{60}=%s$ W。@1 沒有把 min 換成 s；@2 用了 0 至 20 min 的平均斜率，已受熱散失影響；@3 漏乘水的質量 0.30 kg。' % g(_P, 2),
    r'At $t=0$ the water is at room temperature, so there is no heat loss and the initial slope $=\dfrac{55-25}{10}=3.0$ ' + UR + r' is due to the heater alone: $P=0.30\times4200\times\dfrac{3.0}{60}=%s$ W. @1 does not convert min into s; @2 uses the average slope from 0 to 20 min, which is affected by heat loss; @3 leaves out the mass 0.30 kg of the water.' % g(_P, 2),
    fig=graph(20, 4, 20, 80, 10, [dict(pts=heat(25, _ths, _s0, 20))], u=0.75,
              extra=[('ln', 0, 25, 11, 58, 'dashed'), ('pt', 10, 55)])))

# G12 難：穩定溫度（判斷題）
Q.append(mcs(3,
    r'用一個 40 W 的電熱器加熱一燒杯水，水的初溫等於室溫。一段時間後，水溫保持在 68 °C 不變（見線圖）。下列哪些敘述正確？\\(1) 當水溫是 68 °C 時，水散失熱至周圍環境的速率是 40 W。\\(2) 剛開始加熱時，水散失熱的速率接近零。\\(3) 若改用 80 W 的電熱器，水最後的穩定溫度仍然是 68 °C。',
    r'A beaker of water, initially at room temperature, is heated by a 40 W heater. After some time the water temperature stays constant at 68 °C (see the graph). Which of the following statements are correct?\\(1) When the water is at 68 °C, the rate of heat loss to the surroundings is 40 W.\\(2) At the start of heating, the rate of heat loss from the water is nearly zero.\\(3) If an 80 W heater is used instead, the final steady temperature is still 68 °C.',
    '12', ['1', '13', '123'],
    r'(1) 溫度不變時，供給的能量全部散失，散失熱的速率 = 40 W，正確。(2) 開始時水溫等於室溫，沒有溫度差，散失熱的速率接近零，正確。(3) 功率較大時，水溫要升得更高，散失熱的速率才可達到 80 W，所以穩定溫度較高，錯誤。',
    r'(1) When the temperature is steady, all the energy supplied is lost, so the rate of heat loss = 40 W: correct. (2) At the start the water is at room temperature, so there is no temperature difference and the rate of heat loss is nearly zero: correct. (3) With a larger power the water must be hotter before heat is lost at 80 W, so the steady temperature is higher: incorrect.',
    fig=graph(30, 5, 0, 80, 20, [dict(pts=heat(24, 68, 7, 30))], u=0.75, extra=[('ln', 0, 68, 30, 68, 'dashed'), ('tx', 16, 70, '68 °C', 'above')])))

# G13 中：關掉電熱器後溫度仍短暫上升
_pts = lin(0, 22, 6, 46) + [(6.3, 46.9), (6.7, 47.4), (7.2, 47.5), (7.8, 47.2)]
for _k in range(1, 12):
    _tt = 7.8 + _k * 0.65
    _pts.append((_tt, 25 + 22.2 * math.exp(-(_tt - 7.8) / 22)))
Q.append(mc(2,
    r'用浸沒式電熱器加熱一燒杯水，並不斷攪拌。在 $t=6$ min 時關掉電熱器（但仍留在水中），線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。為甚麼關掉電熱器後，水溫仍會短暫上升？',
    r'A beaker of water is heated by an immersion heater and stirred continuously. The heater is switched off at $t=6$ min (but left in the water). The graph shows how the water temperature $\theta$ varies with time $t$. Why does the water temperature continue to rise for a short time after the heater is switched off?',
    ('電熱器的發熱元件仍比水熱，繼續把熱傳給水。', 'The heating element is still hotter than the water and continues to transfer heat to it.'),
    [('水的比熱容量在關掉電熱器後變小。', 'The specific heat capacity of water decreases after the heater is switched off.'),
     ('關掉電熱器後，水不再散失熱至周圍環境。', 'After the heater is switched off, the water no longer loses heat to the surroundings.'),
     ('關掉電熱器後，水的質量增加。', 'The mass of water increases after the heater is switched off.')],
    r'關掉電源時，電熱器本身溫度比水高，仍會把儲存的熱傳給水，所以水溫短暫上升，直至電熱器與水溫度相近，之後水因散失熱而冷卻。@1 水的比熱容量不會因此改變；@2 水溫高於室溫，仍會散失熱；@3 水的質量沒有增加。',
    r'When switched off, the heater is hotter than the water and still transfers its stored heat to the water, so the temperature rises briefly until the heater and water are at about the same temperature; then the water cools because of heat loss. @1 the specific heat capacity of water does not change; @2 the water is above room temperature and still loses heat; @3 the mass of water does not increase.',
    fig=graph(15, 3, 20, 50, 10, [dict(pts=_pts)], u=0.8, minor=5, extra=[('ln', 6, 20, 6, 50, 'dotted')])))

# G14 易：直線外推求時間
Q.append(mc(1,
    r'用電熱器加熱一杯水，線圖顯示首 6 min 水溫 $\theta$ 隨時間 $t$ 的變化。若水溫繼續以相同速率上升，由開始加熱計起，水溫要多少時間才到達 75 °C？',
    r'A cup of water is heated by a heater. The graph shows how the water temperature $\theta$ varies with time $t$ in the first 6 min. If the temperature continues to rise at the same rate, how long after heating starts will the water reach 75 °C?',
    '12 min', ['15 min', '10 min', '6 min'],
    r'斜率 $=\dfrac{45-15}{6}=5$ ' + UR + r'。由 15 °C 升至 75 °C 需時 $\dfrac{75-15}{5}=12$ min。@1 用 $\dfrac{75}{5}$，沒有減去初溫；@2 用 $6\times\dfrac{75}{45}$，把溫度當作與時間成正比；@3 只計算由 45 °C 再升至 75 °C 所需的額外時間。',
    r'Slope $=\dfrac{45-15}{6}=5$ ' + UR + r'. Time to rise from 15 °C to 75 °C $=\dfrac{75-15}{5}=12$ min. @1 uses $\dfrac{75}{5}$ without subtracting the initial temperature; @2 uses $6\times\dfrac{75}{45}$, treating temperature as proportional to time; @3 is only the extra time from 45 °C to 75 °C.',
    fig=graph(8, 1, 0, 60, 10, [dict(pts=lin(0, 15, 6, 45))], u=0.7, extra=[('pt', 6, 45)])))

# G15 易：斜率的意義
Q.append(mc(1,
    r'在加熱液體的溫度–時間（$\theta$–$t$）線圖上，曲線上某點的斜率代表甚麼？',
    r'On a temperature–time ($\theta$–$t$) graph for a liquid being heated, what does the slope at a point on the curve represent?',
    ('該時刻液體溫度上升的速率，單位可以是 °C s$^{-1}$', 'the rate of rise in temperature of the liquid at that instant, which can be in °C s$^{-1}$'),
    [('電熱器供給能量的速率，單位是 W', 'the rate at which the heater supplies energy, in W'),
     ('液體的比熱容量，單位是 ' + UC, 'the specific heat capacity of the liquid, in ' + UC),
     ('液體在該時刻的溫度，單位是 °C', 'the temperature of the liquid at that instant, in °C')],
    r'斜率 $=\dfrac{\Delta\theta}{\Delta t}$，即溫度上升的速率，單位為 °C s$^{-1}$ 或 ' + UR + r'。@1 功率要乘以 $mc$ 才得到（沒有熱散失時 $P=mc\times$斜率）；@2 比熱容量與斜率成反比，並不等於斜率；@3 是縱軸的讀數，不是斜率。',
    r'Slope $=\dfrac{\Delta\theta}{\Delta t}$, the rate of rise in temperature, in °C s$^{-1}$ or ' + UR + r'. @1 the power needs a factor $mc$ ($P=mc\times$slope with no heat loss); @2 the specific heat capacity is inversely related to the slope, not equal to it; @3 is the reading on the vertical axis, not the slope.'))

# G16 中：功率及質量都加倍
Q.append(mc(2,
    r'線 X 顯示用 30 W 電熱器加熱 0.25 kg 水時，水溫 $\theta$ 隨時間 $t$ 的變化。若改用 60 W 電熱器加熱 0.50 kg、初溫相同的水，新的線與線 X 比較會怎樣？' + NLZ,
    r'Line X shows how the water temperature $\theta$ varies with time $t$ when 0.25 kg of water is heated by a 30 W heater. If 0.50 kg of water at the same initial temperature is heated by a 60 W heater instead, how does the new line compare with line X? ' + NLE,
    ('與線 X 重疊', 'It coincides with line X.'),
    [('斜率是線 X 的兩倍', 'Its slope is twice that of line X.'), ('斜率是線 X 的一半', 'Its slope is half that of line X.'),
     ('斜率是線 X 的四倍', 'Its slope is four times that of line X.')],
    r'斜率 $=\dfrac{P}{mc}$。$P$ 和 $m$ 都加倍，$\dfrac{P}{m}$ 不變，初溫相同，所以新線與線 X 重疊。@1 只考慮功率加倍；@2 只考慮質量加倍；@3 把兩個因素都當作令斜率增大。',
    r'Slope $=\dfrac{P}{mc}$. Both $P$ and $m$ are doubled, so $\dfrac{P}{m}$ is unchanged; with the same initial temperature, the new line coincides with X. @1 considers only the doubled power; @2 considers only the doubled mass; @3 treats both changes as increasing the slope.',
    fig=graph(6, 1, 0, 50, 10, [dict(pts=lin(0, 18, 6, 18 + 30 * 60 / (0.25 * CW) * 6), lab='X', at=(6, 18 + 30 * 60 / (0.25 * CW) * 6), an='right')], u=0.75)))

# G17 難：電熱水壺效率
_m, _P = 1.2, 2000
_E = _m * CW * 76
_eff = _E / (_P * 210)
Q.append(mc(3,
    r'一個 2000 W 的電熱水壺盛有 1.2 kg 水。線圖顯示開動水壺後水溫 $\theta$ 隨時間 $t$ 的變化，水在 $t=3.5$ min 時開始沸騰。水壺把電能轉為水的內能的效率是多少？' + CWZ,
    r'A 2000 W electric kettle contains 1.2 kg of water. The graph shows how the water temperature $\theta$ varies with time $t$ after the kettle is switched on. The water starts boiling at $t=3.5$ min. What is the efficiency of the kettle in converting electrical energy into internal energy of the water?' + CWE,
    g(_eff * 100) + r'\%', [g(_P * 210 / _E * 100) + r'\%', g(_m * CW * 100 / (_P * 210) * 100) + r'\%', g(_E / (_P * 240) * 100) + r'\%'],
    r'由圖，水由 24 °C 升至 100 °C，$\Delta\theta=76$ °C。有用能量 $=1.2\times4200\times76=%s$ J；供給的電能 $=2000\times210=%s$ J。效率 $=%s\%%$。@1 把分子分母倒轉；@2 用 100 °C 作溫度升幅；@3 把時間讀成 4 min。' % (sci(_E), sci(_P * 210), g(_eff * 100)),
    r'From the graph, the water rises from 24 °C to 100 °C, $\Delta\theta=76$ °C. Useful energy $=1.2\times4200\times76=%s$ J; electrical energy supplied $=2000\times210=%s$ J. Efficiency $=%s\%%$. @1 inverts the ratio; @2 uses 100 °C as the temperature rise; @3 reads the time as 4 min.' % (sci(_E), sci(_P * 210), g(_eff * 100)),
    fig=graph(5, 1, 0, 120, 20, [dict(pts=lin(0, 24, 3.5, 100) + [(5, 100)])], u=0.8,
              extra=[('ln', 3.5, 0, 3.5, 100, 'dashed'), ('pt', 3.5, 100), ('pt', 0, 24)])))

# G18 中：由斜率求熱容量
_C = 40 * 600 / 24
Q.append(mc(2,
    r'用一個 40 W 的電熱器加熱一塊金屬塊，線圖顯示金屬塊的溫度 $\theta$ 隨時間 $t$ 的變化。' + NLZ + '金屬塊的熱容量是多少？',
    r'A metal block is heated by a 40 W heater. The graph shows how the temperature $\theta$ of the block varies with time $t$. ' + NLE + ' What is the heat capacity of the block?',
    g(_C) + ' ' + UH, [g(40 * 10 / 24) + ' ' + UH, g(40 * 600 / 44) + ' ' + UH, '$' + sci(24 / 24000) + '$ ' + UH],
    r'10 min 內 $\Delta\theta=44-20=24$ °C。$C=\dfrac{Pt}{\Delta\theta}=\dfrac{40\times600}{24}=%s$ ' % g(_C) + UH + r'。@1 沒有把 10 min 換成 600 s；@2 用末溫 44 °C 代替溫度差；@3 把 $\dfrac{\Delta\theta}{E}$ 倒轉了。',
    r'In 10 min, $\Delta\theta=44-20=24$ °C. $C=\dfrac{Pt}{\Delta\theta}=\dfrac{40\times600}{24}=%s$ ' % g(_C) + UH + '. @1 does not convert 10 min into 600 s; @2 uses the final temperature 44 °C instead of the rise; @3 inverts the ratio.',
    fig=graph(12, 2, 10, 50, 10, [dict(pts=lin(0, 20, 12, 48.8))], u=0.75, extra=[('pt', 10, 44)])))

# G19 難：中途改變功率
_P1 = 105
_P2 = _P1 * 5 / 3
Q.append(mc(3,
    r'用一個 105 W 的電熱器加熱一杯水。在 $t=4$ min 時把它換成另一個功率較大的電熱器，線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。' + NLZ + '第二個電熱器的功率是多少？',
    r'A cup of water is heated by a 105 W heater. At $t=4$ min it is replaced by another heater of greater power. The graph shows how the water temperature $\theta$ varies with time $t$. ' + NLE + ' What is the power of the second heater?',
    g(_P2) + ' W', [g(_P1 * 3 / 5) + ' W', g(_P1 * 62 / 32) + ' W', g(_P1 * 4.2 / 3) + ' W'],
    r'首段斜率 $=\dfrac{32-20}{4}=3$ ' + UR + r'，第二段斜率 $=\dfrac{62-32}{10-4}=5$ ' + UR + r'。同一杯水 $mc$ 不變，$P\propto$ 斜率：$P_2=105\times\dfrac{5}{3}=%s$ W。@1 把比例倒轉；@2 用了兩段末溫之比 $\dfrac{62}{32}$；@3 用了 0 至 10 min 的平均斜率 4.2 ' % g(_P2) + UR + '。',
    r'Slope of first part $=\dfrac{32-20}{4}=3$ ' + UR + r', slope of second part $=\dfrac{62-32}{10-4}=5$ ' + UR + r'. For the same water $mc$ is unchanged and $P\propto$ slope: $P_2=105\times\dfrac{5}{3}=%s$ W. @1 inverts the ratio; @2 uses the ratio of end temperatures $\dfrac{62}{32}$; @3 uses the average slope 4.2 ' % g(_P2) + UR + ' from 0 to 10 min.',
    fig=graph(10, 2, 10, 70, 10, [dict(pts=[(0, 20), (4, 32), (10, 62)])], u=0.65, extra=[('pt', 4, 32), ('pt', 10, 62)])))

# G20 難：容器的熱容量
_Ct = 105 / (3 / 60)
_Cc = _Ct - 0.40 * CW
Q.append(mc(3,
    r'用一個 105 W 的電熱器加熱盛有 0.40 kg 水的金屬鍋，水和鍋的溫度時刻相同。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。' + NLZ + '金屬鍋的熱容量是多少？' + CWZ,
    r'A metal pot containing 0.40 kg of water is heated by a 105 W heater. The water and the pot are always at the same temperature. The graph shows how the water temperature $\theta$ varies with time $t$. ' + NLE + ' What is the heat capacity of the pot?' + CWE,
    g(_Cc) + ' ' + UH, [g(_Ct) + ' ' + UH, g(_Ct + 0.4 * CW) + ' ' + UH, g(0.4 * CW) + ' ' + UH],
    r'斜率 $=\dfrac{44-20}{8}=3$ ' + UR + r' $=0.05$ °C s$^{-1}$。總熱容量 $=\dfrac{105}{0.05}=%s$ ' % g(_Ct) + UH + r'；水的熱容量 $=0.40\times4200=1680$ ' + UH + r'；鍋的熱容量 $=%s-1680=%s$ ' % (g(_Ct), g(_Cc)) + UH + '。@1 是水和鍋的總熱容量；@2 把水的熱容量加上而不是減去；@3 只是水的熱容量。',
    r'Slope $=\dfrac{44-20}{8}=3$ ' + UR + r' $=0.05$ °C s$^{-1}$. Total heat capacity $=\dfrac{105}{0.05}=%s$ ' % g(_Ct) + UH + r'; heat capacity of water $=0.40\times4200=1680$ ' + UH + r'; pot $=%s-1680=%s$ ' % (g(_Ct), g(_Cc)) + UH + r'. @1 is the total for water and pot; @2 adds the heat capacity of the water instead of subtracting; @3 is the heat capacity of the water only.',
    fig=graph(10, 2, 10, 50, 10, [dict(pts=lin(0, 20, 10, 50))], u=0.75, extra=[('pt', 8, 44)])))

# G21 易：沒有熱散失時線圖的形狀
Q.append(mc(1,
    r'用一個功率恆定的電熱器加熱一杯液體。假設沒有熱散失，而液體的比熱容量不變。液體溫度 $\theta$ 隨時間 $t$ 變化的線圖會是怎樣的？',
    r'A cup of liquid is heated by a heater of constant power. Assume no heat loss and that the specific heat capacity of the liquid is constant. What does the graph of the liquid temperature $\theta$ against time $t$ look like?',
    ('一條斜率不變的直線，由初溫開始', 'a straight line of constant slope starting from the initial temperature'),
    [('一條斜率逐漸減小的曲線', 'a curve whose slope decreases gradually'),
     ('一條斜率逐漸增大的曲線', 'a curve whose slope increases gradually'),
     ('一條通過原點的直線', 'a straight line through the origin')],
    r'沒有熱散失時，$\dfrac{\Delta\theta}{\Delta t}=\dfrac{P}{mc}$ 不變，所以是直線，並由初溫開始。@1 是有熱散失時的形狀；@2 沒有根據；@3 $t=0$ 時溫度是初溫而不是 0 °C。',
    r'With no heat loss, $\dfrac{\Delta\theta}{\Delta t}=\dfrac{P}{mc}$ is constant, so the graph is a straight line starting from the initial temperature. @1 is the shape with heat loss; @2 has no basis; @3 at $t=0$ the temperature is the initial temperature, not 0 °C.'))

# G22 中：兩電熱器功率之比
Q.append(mc(2,
    r'兩個相同的燒杯各盛有 0.30 kg、初溫相同的水，分別用電熱器 P 和 Q 加熱。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。' + NLZ + 'P 和 Q 的功率之比是多少？',
    r'Two identical beakers each contain 0.30 kg of water at the same initial temperature. They are heated by heaters P and Q respectively. The graph shows how the water temperature $\theta$ varies with time $t$. ' + NLE + ' What is the ratio of the powers of P and Q?',
    '3 : 2', ['2 : 3', '14 : 11', '9 : 4'],
    r'P 的斜率 $=\dfrac{56-20}{6}=6$ ' + UR + r'，Q 的斜率 $=\dfrac{44-20}{6}=4$ ' + UR + r'。$m$、$c$ 相同，$P\propto$ 斜率，所以 $P_P:P_Q=6:4=3:2$。@1 把比例倒轉；@2 用了末溫之比 56 : 44；@3 把斜率之比平方了。',
    r'Slope of P $=\dfrac{56-20}{6}=6$ ' + UR + r', slope of Q $=\dfrac{44-20}{6}=4$ ' + UR + r'. With the same $m$ and $c$, $P\propto$ slope, so $P_P:P_Q=6:4=3:2$. @1 inverts the ratio; @2 uses the ratio of final temperatures 56 : 44; @3 squares the ratio of slopes.',
    fig=graph(6, 1, 10, 60, 10, [dict(pts=lin(0, 20, 6, 56), lab='P', at=(6, 56), an='right'),
                                dict(pts=lin(0, 20, 6, 44), lab='Q', at=(6, 44), an='right')], u=0.75)))

# G23 中：冷卻曲線比較比熱容量
Q.append(mc(2,
    r'兩個相同的杯子分別盛有 0.20 kg 液體 X 和 0.20 kg 液體 Y，兩者都由 80 °C 開始在同一房間內冷卻。線圖顯示它們的溫度 $\theta$ 隨時間 $t$ 的變化。下列哪項最能解釋 X 冷卻得較快？',
    r'Two identical cups contain 0.20 kg of liquid X and 0.20 kg of liquid Y respectively. Both start cooling from 80 °C in the same room. The graph shows how their temperatures $\theta$ vary with time $t$. Which of the following best explains why X cools faster?',
    ('X 的比熱容量較小。', 'X has a smaller specific heat capacity.'),
    [('X 的比熱容量較大。', 'X has a larger specific heat capacity.'),
     ('X 開始時含有較多內能。', 'X has more internal energy at the start.'),
     ('X 周圍的室溫較低。', 'The room temperature around X is lower.')],
    r'兩杯相同、溫度相同，開始時散失熱的速率相同。$\dfrac{\Delta\theta}{\Delta t}=\dfrac{\text{散失熱的速率}}{mc}$，$m$ 相同，X 降溫較快，所以 X 的 $c$ 較小。@1 正好相反；@2 比熱容量較小的 X 在 80 °C 時並不一定含較多內能，而且這不能解釋降溫較快；@3 兩杯放在同一房間內。',
    r'Identical cups at the same temperature lose heat at the same rate at the start. $\dfrac{\Delta\theta}{\Delta t}=\dfrac{\text{rate of heat loss}}{mc}$; with the same $m$, X cools faster, so X has the smaller $c$. @1 is the opposite; @2 does not explain the faster cooling; @3 both cups are in the same room.',
    fig=graph(20, 4, 20, 90, 10, [dict(pts=cool(80, 25, 5.5, 20), lab='X', at=(20, 25 + 55 * math.exp(-20 * 5.5 / 55)), an='right'),
                                  dict(pts=cool(80, 25, 2.75, 20), lab='Y', at=(20, 25 + 55 * math.exp(-20 * 2.75 / 55)), an='right')], u=0.7)))

# G24 難：穩定時關掉電熱器，起始降溫率
_r = 30 / (0.20 * CW)
Q.append(mc(3,
    r'一個 30 W 的電熱器令 0.20 kg 水的溫度保持在 60 °C 不變（室溫 25 °C）。然後關掉電熱器並立即取走。剛關掉電熱器時，水溫下降的速率是多少？' + CWZ,
    r'A 30 W heater keeps 0.20 kg of water at a steady temperature of 60 °C (room temperature 25 °C). The heater is then switched off and removed at once. At the moment the heater is switched off, at what rate does the water temperature fall?' + CWE,
    g(_r * 60) + ' ' + UR, ['0 ' + UR, g(_r) + ' ' + UR, g(_r * 3600) + ' ' + UR],
    r'溫度穩定時，散失熱的速率 = 供給能量的速率 = 30 W。剛關掉電熱器時水溫仍是 60 °C，散失熱的速率仍是 30 W：$\dfrac{\Delta\theta}{\Delta t}=\dfrac{30}{0.20\times4200}=%s$ °C s$^{-1}$ $=%s$ ' % (g(_r), g(_r * 60)) + UR + '。@1 以為溫度穩定就沒有熱散失；@2 是以 °C s$^{-1}$ 為單位的數值，沒有轉為 ' + UR + '；@3 乘了 3600 而不是 60。',
    r'At the steady temperature, rate of heat loss = rate of energy supply = 30 W. Just after switching off, the water is still at 60 °C and still loses heat at 30 W: $\dfrac{\Delta\theta}{\Delta t}=\dfrac{30}{0.20\times4200}=%s$ °C s$^{-1}$ $=%s$ ' % (g(_r), g(_r * 60)) + UR + '. @1 wrongly thinks there is no heat loss at a steady temperature; @2 is the value in °C s$^{-1}$, not converted to ' + UR + '; @3 multiplies by 3600 instead of 60.'))

# G25 中：初溫不同，用溫度升幅比較
Q.append(mc(2,
    r'用兩個相同的電熱器分別加熱 0.50 kg 液體 P 和 0.50 kg 液體 Q，線圖顯示它們的溫度 $\theta$ 隨時間 $t$ 的變化。' + NLZ + '比熱容量之比 $c_P : c_Q$ 是多少？',
    r'Two identical heaters heat 0.50 kg of liquid P and 0.50 kg of liquid Q separately. The graph shows how their temperatures $\theta$ vary with time $t$. ' + NLE + ' What is the ratio of specific heat capacities $c_P : c_Q$?',
    '4 : 3', ['3 : 4', '12 : 11', '11 : 12'],
    r'10 min 內 P 升溫 $60-30=30$ °C，Q 升溫 $55-15=40$ °C。$Pt$、$m$ 相同，$c\propto\dfrac{1}{\Delta\theta}$：$c_P:c_Q=40:30=4:3$。@1 把比例倒轉；@2 用末溫之比 60 : 55；@3 是 @2 的倒數。雖然 P 的末溫較高，但 Q 的升溫較多。',
    r'In 10 min, P rises by $60-30=30$ °C and Q by $55-15=40$ °C. With the same $Pt$ and $m$, $c\propto\dfrac{1}{\Delta\theta}$: $c_P:c_Q=40:30=4:3$. @1 inverts the ratio; @2 uses the final temperatures 60 : 55; @3 is the reciprocal of @2. Although P ends hotter, Q has the greater rise.',
    fig=graph(10, 2, 0, 70, 10, [dict(pts=lin(0, 30, 10, 60), lab='P', at=(10, 60), an='above'),
                                 dict(pts=lin(0, 15, 10, 55), lab='Q', at=(10, 55), an='right')], u=0.65)))

# G26 中：θ–E 線圖，不同質量
Q.append(mc(2,
    r'物體 X（質量 1.0 kg）和物體 Y（質量 2.0 kg）分別被加熱，線圖顯示它們的溫度 $\theta$ 隨吸收的能量 $E$ 的變化。X 與 Y 的比熱容量之比 $c_X : c_Y$ 是多少？',
    r'Object X (mass 1.0 kg) and object Y (mass 2.0 kg) are heated separately. The graph shows how their temperatures $\theta$ vary with the energy $E$ absorbed. What is the ratio of specific heat capacities $c_X : c_Y$?',
    '1 : 1', ['1 : 2', '2 : 1', '1 : 4'],
    r'吸收 16 kJ 時，X 升溫 40 °C，$C_X=\dfrac{16000}{40}=400$ ' + UH + '；Y 升溫 20 °C，$C_Y=800$ ' + UH + r'。$c_X=\dfrac{400}{1.0}=400$，$c_Y=\dfrac{800}{2.0}=400$ ' + UC + '，所以比例是 1 : 1。@1 是熱容量之比，沒有除以質量；@2 是升溫之比；@3 把質量比再乘一次。',
    r'For 16 kJ, X rises by 40 °C, $C_X=\dfrac{16000}{40}=400$ ' + UH + '; Y rises by 20 °C, $C_Y=800$ ' + UH + r'. $c_X=\dfrac{400}{1.0}=400$ and $c_Y=\dfrac{800}{2.0}=400$ ' + UC + ', so the ratio is 1 : 1. @1 is the ratio of heat capacities, not divided by the masses; @2 is the ratio of temperature rises; @3 multiplies by the mass ratio once more.',
    fig=graph(20, 4, 0, 70, 10, [dict(pts=lin(0, 20, 16, 60), lab='X', at=(16, 60), an='above'),
                                 dict(pts=lin(0, 20, 20, 45), lab='Y', at=(20, 45), an='right')], xlab=r'$E$ / kJ', u=0.8,
              extra=[('ln', 16, 0, 16, 60, 'dashed'), ('pt', 16, 60), ('pt', 16, 40)])))

# G27 難：有蓋與無蓋（判斷題）
Q.append(mcs(3,
    r'用同一個電熱器加熱同一燒杯水兩次，一次加上蓋（曲線 L），一次不加蓋（曲線 N），兩次水的質量和初溫（室溫）都相同。下列哪些敘述正確？\\(1) 兩條曲線在 $t=0$ 時的斜率相同。\\(2) 曲線 N 最後穩定在較低的溫度，因為不加蓋時散失熱較多（包括蒸發）。\\(3) 在相同的水溫下，曲線 L 的斜率比曲線 N 的大。',
    r'The same beaker of water is heated twice by the same heater, once with a lid (curve L) and once without (curve N). The mass and initial temperature (room temperature) of the water are the same each time. Which of the following statements are correct?\\(1) The two curves have the same slope at $t=0$.\\(2) Curve N levels off at a lower temperature because more heat is lost without a lid (including evaporation).\\(3) At the same water temperature, the slope of curve L is greater than that of curve N.',
    '123', ['12', '13', '2'],
    r'(1) 開始時水溫等於室溫，兩次都幾乎沒有熱散失，斜率 $=\dfrac{P}{mc}$ 相同，正確。(2) 沒有蓋時散失熱較快，散失熱的速率在較低溫度已等於功率，正確。(3) 同一水溫下，加蓋時散失熱較少，淨功率較大，斜率較大，正確。',
    r'(1) At the start the water is at room temperature, so heat loss is negligible in both runs and the slope $=\dfrac{P}{mc}$ is the same: correct. (2) Without a lid heat is lost faster, so the rate of loss equals the power at a lower temperature: correct. (3) At the same temperature, less heat is lost with the lid, so the net power and the slope are greater: correct.',
    fig=graph(30, 5, 0, 80, 20, [dict(pts=heat(22, 72, 6, 30), lab='L', at=(30, 72 - 50 * math.exp(-30 * 6 / 50)), an='right'),
                                 dict(pts=heat(22, 52, 6, 30), lab='N', at=(30, 52 - 30 * math.exp(-30 * 6 / 30)), an='right')], u=0.75)))

# G28 中：由線圖求水的質量
_m = 84 / (CW * 0.05)
Q.append(mc(2,
    r'用一個 84 W 的電熱器加熱一杯水，線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。' + NLZ + '杯中水的質量是多少？' + CWZ,
    r'A cup of water is heated by an 84 W heater. The graph shows how the water temperature $\theta$ varies with time $t$. ' + NLE + ' What is the mass of water in the cup?' + CWE,
    g(_m, 2) + ' kg', [g(84 / (CW * 3), 2) + ' kg', g(84 * 600 / (CW * 50), 2) + ' kg', g(CW * 3 / (84 * 60), 2) + ' kg'],
    r'斜率 $=\dfrac{50-20}{10}=3$ ' + UR + r' $=0.05$ °C s$^{-1}$。$m=\dfrac{P}{c\times\text{斜率}}=\dfrac{84}{4200\times0.05}=%s$ kg。@1 斜率沒有換成 °C s$^{-1}$；@2 用末溫 50 °C 代替溫度差；@3 把式子倒轉了。' % g(_m, 2),
    r'Slope $=\dfrac{50-20}{10}=3$ ' + UR + r' $=0.05$ °C s$^{-1}$. $m=\dfrac{P}{c\times\text{slope}}=\dfrac{84}{4200\times0.05}=%s$ kg. @1 does not convert the slope to °C s$^{-1}$; @2 uses the final temperature 50 °C instead of the rise; @3 inverts the expression.' % g(_m, 2),
    fig=graph(10, 2, 10, 60, 10, [dict(pts=lin(0, 20, 10, 50))], u=0.7, extra=[('pt', 10, 50)])))

# G29 易：甚麼令線更陡（判斷題）
Q.append(mcs(1,
    r'用電熱器加熱一杯液體。下列哪些改變會令溫度–時間線圖的斜率增大？（其他條件不變，假設沒有熱散失）\\(1) 改用功率較大的電熱器\\(2) 增加液體的質量\\(3) 改用比熱容量較小的液體',
    r'A cup of liquid is heated by a heater. Which of the following changes would increase the slope of the temperature–time graph? (Other conditions unchanged; assume no heat loss.)\\(1) using a heater of greater power\\(2) increasing the mass of the liquid\\(3) using a liquid of smaller specific heat capacity',
    '13', ['1', '12', '123'],
    r'斜率 $=\dfrac{P}{mc}$。(1) $P$ 增大，斜率增大，正確。(2) $m$ 增大，斜率減小，錯誤。(3) $c$ 減小，斜率增大，正確。',
    r'Slope $=\dfrac{P}{mc}$. (1) Larger $P$ gives a larger slope: correct. (2) Larger $m$ gives a smaller slope: incorrect. (3) Smaller $c$ gives a larger slope: correct.'))

# G30 易：水換成油
Q.append(mc(1,
    r'用一個電熱器加熱一杯水，水溫上升的速率是 3.0 ' + UR + '。若改用同一個電熱器加熱相同質量的食油，食油溫度上升的速率是多少？（水的比熱容量 = 4200 ' + UC + '，食油的比熱容量 = 2100 ' + UC + '，假設沒有熱散失）',
    r'A cup of water is heated by a heater and its temperature rises at 3.0 ' + UR + '. If the same heater heats the same mass of cooking oil instead, at what rate does the temperature of the oil rise? (Specific heat capacity of water = 4200 ' + UC + ', specific heat capacity of cooking oil = 2100 ' + UC + '. Assume no heat loss.)',
    '6.0 ' + UR, ['1.5 ' + UR, '3.0 ' + UR, '12 ' + UR],
    r'升溫率 $=\dfrac{P}{mc}\propto\dfrac{1}{c}$。食油的 $c$ 是水的一半，升溫率加倍：$3.0\times2=6.0$ ' + UR + '。@1 把反比當作正比；@2 以為升溫率只由電熱器決定；@3 乘了 4。',
    r'Rate of rise $=\dfrac{P}{mc}\propto\dfrac{1}{c}$. Oil has half the $c$ of water, so the rate doubles: $3.0\times2=6.0$ ' + UR + '. @1 treats the inverse proportion as direct; @2 thinks the rate depends only on the heater; @3 multiplies by 4.'))

# G31 中：由曲線求散失的熱
_s0 = 50 * 60 / (0.20 * CW)
_lo, _hi = 46, 400
for _ in range(200):
    _mid = (_lo + _hi) / 2
    _v = _mid - (_mid - 20) * math.exp(-10 * _s0 / (_mid - 20))
    if _v > 45:
        _hi = _mid
    else:
        _lo = _mid
_ths31 = (_lo + _hi) / 2
_Ea, _Es = 0.20 * CW * 25, 50 * 600
Q.append(mc(2,
    r'用一個 50 W 的電熱器加熱 0.20 kg 水，水的初溫是 20 °C。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。在首 10 min 內，散失至周圍環境的熱是多少？' + CWZ,
    r'0.20 kg of water at 20 °C is heated by a 50 W heater. The graph shows how the water temperature $\theta$ varies with time $t$. How much heat is lost to the surroundings in the first 10 min?' + CWE,
    g(_Es - _Ea) + ' J', [g(_Ea) + ' J', g(_Es) + ' J', g(50 * 10 - 0) + ' J'],
    r'供給的能量 $=50\times600=%s$ J；水吸收的能量 $=0.20\times4200\times(45-20)=%s$ J；散失的熱 $=%s$ J。@1 是水吸收的能量；@2 是電熱器供給的總能量；@3 是把時間當作 10 s 計算的電能。' % (g(_Es), g(_Ea), g(_Es - _Ea)),
    r'Energy supplied $=50\times600=%s$ J; energy absorbed by water $=0.20\times4200\times(45-20)=%s$ J; heat lost $=%s$ J. @1 is the energy absorbed by the water; @2 is the total energy supplied; @3 is the electrical energy with the time taken as 10 s.' % (g(_Es), g(_Ea), g(_Es - _Ea)),
    fig=graph(10, 2, 10, 60, 10, [dict(pts=heat(20, _ths31, _s0, 10))], u=0.7, extra=[('pt', 10, 45), ('ln', 0, 45, 10, 45, 'dashed')])))

# G32 易：哪段時間升溫最快
Q.append(mc(1,
    r'用一個功率恆定的電熱器加熱一燒杯水，水的初溫等於室溫。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。在下列哪段時間內，水溫上升得最多？',
    r'A beaker of water, initially at room temperature, is heated by a heater of constant power. The graph shows how the water temperature $\theta$ varies with time $t$. In which of the following time intervals does the water temperature rise the most?',
    '0 – 4 min', ['8 – 12 min', '16 – 20 min', ('三段時間的升幅相同', 'The rise is the same in all three intervals.')],
    r'曲線在開始時最陡。開始時水溫接近室溫，散失熱最少，大部分能量用來升溫；之後散失熱的速率增大，升溫逐漸減慢。所以 0 – 4 min 升溫最多。@3 只在沒有熱散失時才成立。',
    r'The curve is steepest at the start. The water is then close to room temperature and loses little heat, so most of the energy raises its temperature; later heat is lost faster and the rise slows down. So the rise is greatest in 0 – 4 min. @3 is true only with no heat loss.',
    fig=graph(20, 4, 0, 80, 20, [dict(pts=heat(25, 75, 5, 20))], u=0.85)))

# G33 中：湯的線圖求吸熱功率
_Pa = 0.80 * 3800 * 60 / 360
Q.append(mc(2,
    r'把 0.80 kg 湯放在電磁爐上加熱，線圖顯示湯的溫度 $\theta$ 隨時間 $t$ 的變化。湯吸收能量的平均速率是多少？（湯的比熱容量 = 3800 ' + UC + '）',
    r'0.80 kg of soup is heated on an induction cooker. The graph shows how the temperature $\theta$ of the soup varies with time $t$. What is the average rate at which the soup absorbs energy? (Specific heat capacity of soup = 3800 ' + UC + '.)',
    g(_Pa) + ' W', [g(0.8 * 3800 * 60 / 6) + ' W', g(0.8 * 3800 * 85 / 360) + ' W', g(0.8 * 3800 * 60 / 6 / 3600) + ' W'],
    r'6 min 內 $\Delta\theta=85-25=60$ °C。$P=\dfrac{mc\Delta\theta}{t}=\dfrac{0.80\times3800\times60}{360}=%s$ W。@1 沒有把 6 min 換成秒；@2 用末溫 85 °C 代替溫度差；@3 把 6 min 誤換成 21600 s。' % g(_Pa),
    r'In 6 min, $\Delta\theta=85-25=60$ °C. $P=\dfrac{mc\Delta\theta}{t}=\dfrac{0.80\times3800\times60}{360}=%s$ W. @1 does not convert 6 min into seconds; @2 uses the final temperature 85 °C instead of the rise; @3 wrongly converts 6 min into 21600 s.' % g(_Pa),
    fig=graph(7, 1, 0, 100, 20, [dict(pts=lin(0, 25, 6, 85) + [(7, 95)])], u=0.75, extra=[('pt', 0, 25), ('pt', 6, 85), ('ln', 6, 0, 6, 85, 'dashed'), ('ln', 0, 85, 6, 85, 'dashed')])))

# =====================================================================
# 課題 graph —— SQ 20
# =====================================================================

# GS1 易：讀圖求比熱容量
_P, _m = 80, 0.40
_E = _P * 360
_c = _E / (_m * 30)
Q.append(sq(1,
    r'用一個 80 W 的電熱器加熱 0.40 kg 某液體，線圖顯示液體溫度 $\theta$ 隨時間 $t$ 的變化。假設沒有熱散失。',
    r'0.40 kg of a liquid is heated by an 80 W heater. The graph shows how the temperature $\theta$ of the liquid varies with time $t$. Assume no heat loss.',
    [P(1, 1, r'由線圖，寫出首 6 min 內液體的溫度升幅。', r'From the graph, write down the temperature rise of the liquid in the first 6 min.',
       r'$\Delta\theta=50-20=30$ °C \quad 1A', r'$\Delta\theta=50-20=30$ °C \quad 1A', '1A'),
     P(2, 2, r'計算電熱器在首 6 min 內供給的能量。', r'Calculate the energy supplied by the heater in the first 6 min.',
       r'$E=Pt=80\times(6\times60)$ \quad 1M\\$=%s$ J \quad 1A' % g(_E), r'$E=Pt=80\times(6\times60)$ \quad 1M\\$=%s$ J \quad 1A' % g(_E), '1M+1A'),
     P(2, 2, r'求液體的比熱容量。', r'Find the specific heat capacity of the liquid.',
       r'$c=\dfrac{E}{m\Delta\theta}=\dfrac{%s}{0.40\times30}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_E), g(_c), UC),
       r'$c=\dfrac{E}{m\Delta\theta}=\dfrac{%s}{0.40\times30}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_E), g(_c), UC), '1M+1A')],
    fig=graph(8, 1, 0, 70, 10, [dict(pts=lin(0, 20, 8, 60))], u=0.65, extra=[('pt', 6, 50), ('ln', 6, 0, 6, 50, 'dashed'), ('ln', 0, 50, 6, 50, 'dashed')])))

# GS2 中：由線圖求水的質量，並判斷熱散失的影響
_m = 105 * 60 / (CW * 3)
Q.append(sq(2,
    r'一名學生用一個 105 W 的浸沒式電熱器加熱一燒杯水（燒杯沒有加蓋），線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。' + CWZ,
    r'A student heats a beaker of water (without a lid) with a 105 W immersion heater. The graph shows how the water temperature $\theta$ varies with time $t$.' + CWE,
    [P(1, 2, r'求水溫上升的速率，以 ' + UR + ' 為單位。', r'Find the rate of rise of the water temperature in ' + UR + '.',
       r'斜率 $=\dfrac{46-22}{8}=3.0$ ' + UR + r' \quad 1A', r'Slope $=\dfrac{46-22}{8}=3.0$ ' + UR + r' \quad 1A', '1A'),
     P(2, 3, r'假設沒有熱散失，計算燒杯中水的質量。', r'Assuming no heat loss, calculate the mass of water in the beaker.',
       r'$P=mc\dfrac{\Delta\theta}{\Delta t}$：$105=m\times4200\times\dfrac{3.0}{60}$ \quad 1M\\$m=%s$ kg \quad 1A' % g(_m, 2),
       r'$P=mc\dfrac{\Delta\theta}{\Delta t}$: $105=m\times4200\times\dfrac{3.0}{60}$ \quad 1M\\$m=%s$ kg \quad 1A' % g(_m, 2), '1M+1A'),
     P(2, 3, r'實際上水有熱散失。燒杯中水的實際質量比 (b) 的答案大還是小？解釋你的答案。', r'In fact, heat is lost from the water. Is the actual mass of water larger or smaller than the answer in (b)? Explain your answer.',
       r'有熱散失時，用來令水升溫的功率小於 105 W \quad 1\\所以實際質量 $=\dfrac{P_\text{淨}}{c\times\text{斜率}}$ 比 (b) 的答案小 \quad 1',
       r'With heat loss, the power used to raise the water temperature is less than 105 W \quad 1\\so the actual mass $=\dfrac{P_\text{net}}{c\times\text{slope}}$ is smaller than the answer in (b) \quad 1', '1+1')],
    fig=graph(10, 2, 10, 60, 10, [dict(pts=lin(0, 22, 10, 52))], u=0.7, extra=[('pt', 0, 22), ('pt', 8, 46)])))

# GS3 中：兩液體比較，冷卻劑
_cX = 60 * 60 / (0.30 * 8)
_cY = 60 * 60 / (0.30 * 4)
Q.append(sq(2,
    r'用兩個相同的 60 W 電熱器分別加熱 0.30 kg 液體 X 和 0.30 kg 液體 Y，線圖顯示它們的溫度 $\theta$ 隨時間 $t$ 的變化。假設沒有熱散失。',
    r'Two identical 60 W heaters heat 0.30 kg of liquid X and 0.30 kg of liquid Y separately. The graph shows how their temperatures $\theta$ vary with time $t$. Assume no heat loss.',
    [P(2, 3, r'哪一種液體的比熱容量較大？解釋你的答案。', r'Which liquid has the larger specific heat capacity? Explain your answer.',
       r'Y \quad 1\\兩者質量相同、每秒吸收的能量相同，Y 溫度上升較慢，即每 kg 升溫 1 °C 需要較多能量 \quad 1',
       r'Y \quad 1\\Both have the same mass and absorb energy at the same rate, but the temperature of Y rises more slowly, so more energy is needed to raise 1 kg of Y by 1 °C \quad 1', '1+1'),
     P(3, 4, r'計算 X 和 Y 的比熱容量。', r'Calculate the specific heat capacities of X and Y.',
       r'X 的斜率 $=\dfrac{60-20}{5}=8$ ' + UR + r'，Y 的斜率 $=\dfrac{40-20}{5}=4$ ' + UR + r' \quad 1M\\$c_X=\dfrac{60\times60}{0.30\times8}=%s$ %s \quad 1A\\$c_Y=\dfrac{60\times60}{0.30\times4}=%s$ %s \quad 1A' % (g(_cX), UC, g(_cY), UC),
       r'Slope of X $=\dfrac{60-20}{5}=8$ ' + UR + r', slope of Y $=\dfrac{40-20}{5}=4$ ' + UR + r' \quad 1M\\$c_X=\dfrac{60\times60}{0.30\times8}=%s$ %s \quad 1A\\$c_Y=\dfrac{60\times60}{0.30\times4}=%s$ %s \quad 1A' % (g(_cX), UC, g(_cY), UC), '1M+2A'),
     P(2, 3, r'若要選其中一種液體作汽車引擎的冷卻劑，應選哪一種？解釋你的答案。', r'If one of the liquids is to be used as the coolant of a car engine, which one should be chosen? Explain your answer.',
       r'Y \quad 1\\比熱容量較大，吸收相同的熱時溫度上升較少（每 kg 可帶走較多熱） \quad 1',
       r'Y \quad 1\\It has a larger specific heat capacity, so its temperature rises less for the same heat absorbed (each kg carries away more heat) \quad 1', '1+1')],
    fig=graph(6, 1, 0, 70, 10, [dict(pts=lin(0, 20, 6, 68), lab='X', at=(6, 68), an='right'),
                               dict(pts=lin(0, 20, 6, 44), lab='Y', at=(6, 44), an='right')], u=0.7, extra=[('pt', 5, 60), ('pt', 5, 40)])))

# GS4 中：冷卻曲線兩條切線
_tau = 15.0
_th0 = 25 + 45 * math.exp(5 / _tau)
_t40 = _tau * math.log(45 / 15) + 5
_r70 = 0.30 * CW * 3 / 60
_r40 = 0.30 * CW * 1 / 60
Q.append(sq(2,
    r'一杯 0.30 kg 的熱水放在室溫 25 °C 的房間內冷卻，線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。虛線 $L_1$ 和 $L_2$ 分別是曲線在 70 °C 和 40 °C 時的切線。杯的熱容量可忽略。' + CWZ,
    r'A cup of 0.30 kg of hot water cools in a room at 25 °C. The graph shows how the water temperature $\theta$ varies with time $t$. The dashed lines $L_1$ and $L_2$ are the tangents to the curve at 70 °C and 40 °C respectively. The heat capacity of the cup is negligible.' + CWE,
    [P(2, 3, r'利用 $L_1$，求水溫是 70 °C 時水散失熱的速率。', r'Using $L_1$, find the rate of heat loss from the water when it is at 70 °C.',
       r'$L_1$ 的斜率 $=\dfrac{55-85}{10-0}=-3.0$ ' + UR + r' \quad 1M\\速率 $=0.30\times4200\times\dfrac{3.0}{60}=%s$ W \quad 1A' % g(_r70),
       r'Slope of $L_1$ $=\dfrac{55-85}{10-0}=-3.0$ ' + UR + r' \quad 1M\\Rate $=0.30\times4200\times\dfrac{3.0}{60}=%s$ W \quad 1A' % g(_r70), '1M+1A'),
     P(1, 2, r'$L_2$ 的斜率約為 $-1.0$ ' + UR + '。求水溫是 40 °C 時水散失熱的速率。', r'The slope of $L_2$ is about $-1.0$ ' + UR + '. Find the rate of heat loss from the water when it is at 40 °C.',
       r'速率 $=0.30\times4200\times\dfrac{1.0}{60}=%s$ W \quad 1A' % g(_r40), r'Rate $=0.30\times4200\times\dfrac{1.0}{60}=%s$ W \quad 1A' % g(_r40), '1A'),
     P(2, 3, r'解釋為何 (a) 和 (b) 的答案不同。', r'Explain why the answers to (a) and (b) are different.',
       r'水溫愈高，水與周圍環境的溫度差愈大 \quad 1\\散失熱的速率愈大，所以 70 °C 時的速率較大 \quad 1',
       r'The higher the water temperature, the greater the temperature difference between the water and the surroundings \quad 1\\so heat is lost at a greater rate, which is larger at 70 °C \quad 1', '1+1')],
    fig=graph(30, 5, 20, 90, 10, [dict(pts=cool(_th0, 25, (_th0 - 25) / _tau, 30))], u=0.7,
              extra=[('ln', 0, 85, 10, 55, 'dashed'), ('ln', _t40 - 8, 48, _t40 + 8.5, 31.5, 'dashed'), ('pt', 5, 70), ('pt', _t40, 40),
                     ('pt', 0, 85), ('pt', 10, 55), ('ln', 8.5, 59.5, 14, 66, 'gray'), ('tx', 14, 66, '$L_1$', 'right'), ('tx', _t40 + 8.5, 31.5, '$L_2$', 'below')])))

# GS5 難：穩定溫度，關掉電熱器
_s0 = 24 * 60 / (0.15 * CW)
Q.append(sq(3,
    r'用一個 24 W 的電熱器加熱 0.15 kg 水，水的初溫等於室溫。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化，水溫最後保持在 56 °C。' + CWZ,
    r'0.15 kg of water, initially at room temperature, is heated by a 24 W heater. The graph shows how the water temperature $\theta$ varies with time $t$. The temperature finally stays at 56 °C.' + CWE,
    [P(2, 3, r'解釋為何水溫最後保持不變。', r'Explain why the water temperature finally stays constant.',
       r'水溫上升時，散失熱的速率增大 \quad 1\\在 56 °C 時散失熱的速率等於電熱器供給能量的速率（24 W），水的淨吸熱為零 \quad 1',
       r'As the water temperature rises, the rate of heat loss increases \quad 1\\At 56 °C the rate of heat loss equals the rate at which the heater supplies energy (24 W), so there is no net energy gain \quad 1', '1+1'),
     P(1, 1, r'水溫是 56 °C 時，水散失熱的速率是多少？', r'What is the rate of heat loss from the water when it is at 56 °C?',
       r'24 W \quad 1A', r'24 W \quad 1A', '1A'),
     P(2, 3, r'在水溫是 56 °C 時關掉電熱器並立即取走。求剛關掉電熱器時水溫下降的速率，以 ' + UR + ' 為單位。', r'The heater is switched off and removed at once when the water is at 56 °C. Find the rate at which the water temperature falls just after this, in ' + UR + '.',
       r'$\dfrac{\Delta\theta}{\Delta t}=\dfrac{24}{0.15\times4200}$ °C s$^{-1}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_s0), UR),
       r'$\dfrac{\Delta\theta}{\Delta t}=\dfrac{24}{0.15\times4200}$ °C s$^{-1}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_s0), UR), '1M+1A'),
     P(2, 3, r'若重做實驗時在燒杯上加蓋，最後的穩定溫度會怎樣改變？解釋你的答案。', r'If the experiment is repeated with a lid on the beaker, how would the final steady temperature change? Explain your answer.',
       r'穩定溫度較高 \quad 1\\加蓋減少熱散失（例如蒸發），水溫要更高，散失熱的速率才會等於 24 W \quad 1',
       r'The steady temperature is higher \quad 1\\The lid reduces heat loss (e.g. by evaporation), so the water must be hotter before heat is lost at 24 W \quad 1', '1+1')],
    fig=graph(40, 5, 20, 60, 10, [dict(pts=heat(25, 56, _s0, 40))], u=0.6, extra=[('ln', 0, 56, 40, 56, 'dashed')])))

# GS6 易：數據表
_P6 = 0.25 * CW * 2.0 / 60
_rows = [('$t$ / min', '0', '2', '4', '6', '8', '10'), (r'$\theta$ / °C', '21.0', '25.0', '29.0', '33.0', '36.5', '39.5')]
Q.append(sq(1,
    r'用一個電熱器加熱 0.25 kg 水，每 2 min 記錄一次水溫，結果如下表。' + CWZ,
    r'0.25 kg of water is heated by a heater. The water temperature is recorded every 2 min, as shown in the table.' + CWE,
    [P(1, 2, r'求首 6 min 內水溫上升的速率，以 ' + UR + ' 為單位。', r'Find the rate of rise of the water temperature in the first 6 min, in ' + UR + '.',
       r'$\dfrac{33.0-21.0}{6}=2.0$ ' + UR + r' \quad 1A', r'$\dfrac{33.0-21.0}{6}=2.0$ ' + UR + r' \quad 1A', '1A'),
     P(2, 3, r'假設首 6 min 內沒有熱散失，估算電熱器的功率。', r'Assuming no heat loss in the first 6 min, estimate the power of the heater.',
       r'$P=mc\dfrac{\Delta\theta}{\Delta t}=0.25\times4200\times\dfrac{2.0}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_P6),
       r'$P=mc\dfrac{\Delta\theta}{\Delta t}=0.25\times4200\times\dfrac{2.0}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_P6), '1M+1A'),
     P(2, 3, r'在 6 min 至 10 min 內，每 2 min 的溫度升幅較小。解釋原因。', r'Between 6 min and 10 min, the temperature rise in every 2 min is smaller. Explain why.',
       r'水溫較高，與周圍環境的溫度差較大 \quad 1\\散失熱的速率較大，用來令水升溫的能量較少 \quad 1',
       r'The water is hotter, so the temperature difference with the surroundings is larger \quad 1\\Heat is lost faster, so less energy goes into raising the water temperature \quad 1', '1+1')],
    zh_after=tab(_rows, '|c|c|c|c|c|c|c|'), en_after=tab(_rows, '|c|c|c|c|c|c|c|')))

# GS7 中：金屬塊實驗值偏高
_c7 = 50 * 600 / (1.0 * 32)
Q.append(sq(2,
    r'一名學生用一個 50 W 的電熱器加熱一塊 1.0 kg 的金屬塊，線圖顯示金屬塊的溫度 $\theta$ 隨時間 $t$ 的變化。',
    r'A student heats a 1.0 kg metal block with a 50 W heater. The graph shows how the temperature $\theta$ of the block varies with time $t$.',
    [P(2, 3, r'利用線圖，計算金屬的比熱容量。假設沒有熱散失。', r'Using the graph, calculate the specific heat capacity of the metal. Assume no heat loss.',
       r'10 min 內 $\Delta\theta=52-20=32$ °C；$c=\dfrac{50\times600}{1.0\times32}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c7), UC),
       r'In 10 min, $\Delta\theta=52-20=32$ °C; $c=\dfrac{50\times600}{1.0\times32}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c7), UC), '1M+1A'),
     P(2, 3, r'該金屬比熱容量的公認數值是 900 ' + UC + '。解釋為何 (a) 的答案比公認數值大。', r'The accepted value of the specific heat capacity of the metal is 900 ' + UC + '. Explain why the answer to (a) is larger than the accepted value.',
       r'金屬塊散失熱至周圍環境，實際吸收的能量少於 $Pt$ \quad 1\\計算時用了較大的能量 $Pt$，所以 $c$ 偏大 \quad 1',
       r'The block loses heat to the surroundings, so the energy it actually absorbs is less than $Pt$ \quad 1\\The larger value $Pt$ is used in the calculation, so $c$ is too large \quad 1', '1+1'),
     P(1, 2, r'建議一個改善實驗的方法。', r'Suggest one way to improve the experiment.',
       r'用隔熱物料包裹金屬塊／在電熱器的孔內加油以改善熱接觸（任何一項）\quad 1', r'Wrap the block with insulating material / put oil in the hole of the heater to improve thermal contact (any one) \quad 1', '1')],
    fig=graph(12, 2, 10, 60, 10, [dict(pts=lin(0, 20, 12, 58.4))], u=0.7, extra=[('pt', 10, 52)])))

# GS8 中：中途改變功率
_P1 = 0.5 * CW * 2 / 60
_P2 = 0.5 * CW * 5 / 60
_Et = _P1 * 240 + _P2 * 480
assert abs(_Et - 0.5 * CW * 48) < 1e-6
Q.append(sq(2,
    r'用電熱器 H$_1$ 加熱 0.50 kg 水 4 min，然後改用電熱器 H$_2$ 繼續加熱。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。假設沒有熱散失。' + CWZ,
    r'0.50 kg of water is heated by heater H$_1$ for 4 min, and then by heater H$_2$. The graph shows how the water temperature $\theta$ varies with time $t$. Assume no heat loss.' + CWE,
    [P(2, 3, r'求 H$_1$ 的功率。', r'Find the power of H$_1$.',
       r'斜率 $=\dfrac{28-20}{4}=2$ ' + UR + r'；$P_1=0.50\times4200\times\dfrac{2}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_P1),
       r'Slope $=\dfrac{28-20}{4}=2$ ' + UR + r'; $P_1=0.50\times4200\times\dfrac{2}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_P1), '1M+1A'),
     P(2, 3, r'求 H$_2$ 的功率。', r'Find the power of H$_2$.',
       r'斜率 $=\dfrac{68-28}{12-4}=5$ ' + UR + r' \quad 1M\\$P_2=0.50\times4200\times\dfrac{5}{60}=%s$ W \quad 1A' % g(_P2),
       r'Slope $=\dfrac{68-28}{12-4}=5$ ' + UR + r' \quad 1M\\$P_2=0.50\times4200\times\dfrac{5}{60}=%s$ W \quad 1A' % g(_P2), '1M+1A'),
     P(2, 3, r'計算 12 min 內兩個電熱器共供給多少能量。用另一個方法驗證你的答案。', r'Calculate the total energy supplied by the two heaters in 12 min. Check your answer by another method.',
       r'$%s\times240+%s\times480=%s$ J \quad 1A\\驗證：$mc\Delta\theta=0.50\times4200\times(68-20)=%s$ J \quad 1' % (g(_P1), g(_P2), g(_Et), g(_Et)),
       r'$%s\times240+%s\times480=%s$ J \quad 1A\\Check: $mc\Delta\theta=0.50\times4200\times(68-20)=%s$ J \quad 1' % (g(_P1), g(_P2), g(_Et), g(_Et)), '1A+1')],
    fig=graph(12, 2, 10, 80, 10, [dict(pts=[(0, 20), (4, 28), (12, 68)])], u=0.6, extra=[('pt', 4, 28), ('pt', 12, 68)])))

# GS9 難：兩次實驗求功率和容器熱容量
_Pk, _Ck = 84, 840
assert abs(_Pk / (0.30 * CW + _Ck) * 60 - 2.4) < 1e-9 and abs(_Pk / (0.60 * CW + _Ck) * 60 - 1.5) < 1e-9
Q.append(sq(3,
    r'用同一個電熱器先後加熱同一個金屬容器內的 0.30 kg 水（線 A）和 0.60 kg 水（線 B），兩次的初溫相同。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。容器與水的溫度時刻相同，假設沒有熱散失。設電熱器的功率為 $P$，容器的熱容量為 $C$。' + CWZ,
    r'The same heater is used to heat 0.30 kg of water (line A) and then 0.60 kg of water (line B) in the same metal container, with the same initial temperature. The graph shows how the water temperature $\theta$ varies with time $t$. The container and water are always at the same temperature. Assume no heat loss. Let the power of the heater be $P$ and the heat capacity of the container be $C$.' + CWE,
    [P(2, 3, r'由線圖求兩條線的斜率（以 °C s$^{-1}$ 為單位），並為每次實驗寫出一條包含 $P$ 和 $C$ 的方程。', r'Find the slopes of the two lines (in °C s$^{-1}$) and write an equation in $P$ and $C$ for each run.',
       r'A：$\dfrac{44-20}{600}=0.04$ °C s$^{-1}$；B：$\dfrac{35-20}{600}=0.025$ °C s$^{-1}$ \quad 1\\$P=(0.30\times4200+C)(0.04)$，$P=(0.60\times4200+C)(0.025)$ \quad 1',
       r'A: $\dfrac{44-20}{600}=0.04$ °C s$^{-1}$; B: $\dfrac{35-20}{600}=0.025$ °C s$^{-1}$ \quad 1\\$P=(0.30\times4200+C)(0.04)$, $P=(0.60\times4200+C)(0.025)$ \quad 1', '1+1'),
     P(3, 4, r'求 $P$ 和 $C$。', r'Find $P$ and $C$.',
       r'$0.04(1260+C)=0.025(2520+C)$ \quad 1M\\$C=%s$ %s \quad 1A\\$P=0.04\times(1260+%s)=%s$ W \quad 1A' % (g(_Ck), UH, g(_Ck), g(_Pk)),
       r'$0.04(1260+C)=0.025(2520+C)$ \quad 1M\\$C=%s$ %s \quad 1A\\$P=0.04\times(1260+%s)=%s$ W \quad 1A' % (g(_Ck), UH, g(_Ck), g(_Pk)), '1M+2A'),
     P(1, 2, r'為何兩次實驗的初溫都應等於室溫？', r'Why should the initial temperature in both runs be equal to room temperature?',
       r'開始時沒有溫度差，熱散失最少，令「沒有熱散失」的假設較合理 \quad 1', r'With no temperature difference at the start, heat loss is minimised, so the assumption of no heat loss is more reasonable \quad 1', '1')],
    fig=graph(10, 2, 10, 50, 10, [dict(pts=lin(0, 20, 10, 44), lab='A', at=(10, 44), an='right'),
                                  dict(pts=lin(0, 20, 10, 35), lab='B', at=(10, 35), an='right')], u=0.7)))

# GS10 易：電熱水壺效率
_E10 = 1.0 * CW * 80
_W10 = 1500 * 240
Q.append(sq(1,
    r'一個 1500 W 的電熱水壺盛有 1.0 kg 水。線圖顯示開動水壺後水溫 $\theta$ 隨時間 $t$ 的變化。' + CWZ,
    r'A 1500 W electric kettle contains 1.0 kg of water. The graph shows how the water temperature $\theta$ varies with time $t$ after the kettle is switched on.' + CWE,
    [P(2, 2, r'計算水由 20 °C 加熱至 100 °C 所吸收的能量。', r'Calculate the energy absorbed by the water when heated from 20 °C to 100 °C.',
       r'$E=mc\Delta\theta=1.0\times4200\times80$ \quad 1M\\$=%s$ J \quad 1A' % g(_E10), r'$E=mc\Delta\theta=1.0\times4200\times80$ \quad 1M\\$=%s$ J \quad 1A' % g(_E10), '1M+1A'),
     P(1, 2, r'由線圖讀出所需時間，並計算水壺在這段時間消耗的電能。', r'Read the time taken from the graph and calculate the electrical energy used by the kettle during this time.',
       r'4 min；$1500\times240=%s$ J \quad 1A' % g(_W10), r'4 min; $1500\times240=%s$ J \quad 1A' % g(_W10), '1A'),
     P(1, 2, r'計算水壺的效率。', r'Calculate the efficiency of the kettle.',
       r'$\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (g(_E10), g(_W10), g(_E10 / _W10 * 100)), r'$\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (g(_E10), g(_W10), g(_E10 / _W10 * 100)), '1A'),
     P(1, 2, r'指出一個令部分電能沒有轉為水的內能的原因。', r'State one reason why some electrical energy is not converted into internal energy of the water.',
       r'部分能量用來加熱水壺本身／熱散失至周圍空氣（任何一項）\quad 1', r'Some energy heats the kettle itself / is lost to the surrounding air (any one) \quad 1', '1')],
    fig=graph(5, 1, 0, 120, 20, [dict(pts=lin(0, 20, 4, 100) + [(5, 100)])], u=0.8, extra=[('pt', 4, 100), ('ln', 4, 0, 4, 100, 'dashed')])))

# GS11 中：θ–E 線圖辨認物料
_rows11 = [('物料', '鋁', '鐵', '銅', '鉛'), ('$c$ / ' + UC, '900', '450', '385', '130')]
_rows11e = [('material', 'aluminium', 'iron', 'copper', 'lead'), ('$c$ / ' + UC, '900', '450', '385', '130')]
Q.append(sq(2,
    r'兩塊金屬塊 A（0.50 kg）和 B（0.80 kg）分別被加熱，線圖顯示它們的溫度 $\theta$ 隨吸收的能量 $E$ 的變化。下表列出一些金屬的比熱容量。',
    r'Two metal blocks A (0.50 kg) and B (0.80 kg) are heated separately. The graph shows how their temperatures $\theta$ vary with the energy $E$ absorbed. The table lists the specific heat capacities of some metals.',
    [P(2, 3, r'求 A 和 B 的熱容量。', r'Find the heat capacities of A and B.',
       r'$C_A=\dfrac{18000}{60-20}=450$ ' + UH + r' \quad 1A\\$C_B=\dfrac{14400}{60-20}=360$ ' + UH + r' \quad 1A',
       r'$C_A=\dfrac{18000}{60-20}=450$ ' + UH + r' \quad 1A\\$C_B=\dfrac{14400}{60-20}=360$ ' + UH + r' \quad 1A', '2A'),
     P(2, 3, r'A 和 B 可能是由哪一種金屬造成的？列出計算。', r'Which metal could each of A and B be made of? Show your working.',
       r'$c_A=\dfrac{450}{0.50}=900$ ' + UC + r'，鋁 \quad 1\\$c_B=\dfrac{360}{0.80}=450$ ' + UC + r'，鐵 \quad 1',
       r'$c_A=\dfrac{450}{0.50}=900$ ' + UC + r', aluminium \quad 1\\$c_B=\dfrac{360}{0.80}=450$ ' + UC + r', iron \quad 1', '1+1'),
     P(1, 2, r'若 A 和 B 吸收相同的能量，哪一塊的溫度上升較多？', r'If A and B absorb the same amount of energy, which one has the greater temperature rise?',
       r'B（熱容量較小）\quad 1', r'B (smaller heat capacity) \quad 1', '1')],
    fig=graph(20, 4, 0, 80, 10, [dict(pts=lin(0, 20, 20, 20 + 40 / 18 * 20), lab='A', at=(20, 20 + 40 / 18 * 20), an='right'),
                                 dict(pts=lin(0, 20, 20, 20 + 40 / 14.4 * 20), lab='B', at=(20, 20 + 40 / 14.4 * 20), an='right')], xlab=r'$E$ / kJ', u=0.8,
              extra=[('ln', 0, 60, 18, 60, 'dashed'), ('pt', 18, 60), ('pt', 14.4, 60), ('ln', 14.4, 0, 14.4, 60, 'dashed'), ('ln', 18, 0, 18, 60, 'dashed')]),
    zh_after=tab(_rows11, '|l|c|c|c|c|'), en_after=tab(_rows11e, '|l|c|c|c|c|')))

# GS12 中：暖水袋
_tau12 = 2 / math.log(50 / 20)
_E12a = 1.2 * CW * 30
_E12b = 1.2 * CW * 12
Q.append(sq(2,
    r'一個暖水袋盛有 1.2 kg 熱水，放在室溫 20 °C 的房間內。線圖顯示袋中水溫 $\theta$ 隨時間 $t$ 的變化。暖水袋本身的熱容量可忽略。' + CWZ,
    r'A hot-water bottle contains 1.2 kg of hot water and is left in a room at 20 °C. The graph shows how the water temperature $\theta$ varies with time $t$. The heat capacity of the bottle itself is negligible.' + CWE,
    [P(2, 3, r'計算首 2 h 內水放出的熱。', r'Calculate the heat given out by the water in the first 2 h.',
       r'$\Delta\theta=70-40=30$ °C；$E=1.2\times4200\times30$ \quad 1M\\$=%s$ J \quad 1A' % g(_E12a),
       r'$\Delta\theta=70-40=30$ °C; $E=1.2\times4200\times30$ \quad 1M\\$=%s$ J \quad 1A' % g(_E12a), '1M+1A'),
     P(1, 2, r'求首 2 h 內水放出熱的平均速率。', r'Find the average rate at which the water gives out heat in the first 2 h.',
       r'$\dfrac{%s}{2\times3600}=%s$ W \quad 1A' % (g(_E12a), g(_E12a / 7200)), r'$\dfrac{%s}{2\times3600}=%s$ W \quad 1A' % (g(_E12a), g(_E12a / 7200)), '1A'),
     P(1, 2, r'計算 2 h 至 4 h 內水放出的熱。', r'Calculate the heat given out by the water between 2 h and 4 h.',
       r'$1.2\times4200\times(40-28)=%s$ J \quad 1A' % g(_E12b), r'$1.2\times4200\times(40-28)=%s$ J \quad 1A' % g(_E12b), '1A'),
     P(2, 3, r'解釋為何第二個 2 h 放出的熱比第一個 2 h 少。', r'Explain why less heat is given out in the second 2 h than in the first 2 h.',
       r'水溫下降後，與室溫的溫度差變小 \quad 1\\放熱的速率減小 \quad 1', r'As the water cools, its temperature difference with the room decreases \quad 1\\so the rate of heat loss decreases \quad 1', '1+1')],
    fig=graph(4, 1, 0, 80, 10, [dict(pts=cool(70, 20, 50 / _tau12, 4))], xlab=r'$t$ / h', u=0.75, minor=5,
              extra=[('pt', 0, 70), ('pt', 2, 40), ('pt', 4, 28)])))

# GS13 中：預測新斜率
Q.append(sq(2,
    r'用一個 42 W 的電熱器加熱 0.20 kg 水，線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。假設沒有熱散失。',
    r'0.20 kg of water is heated by a 42 W heater. The graph shows how the water temperature $\theta$ varies with time $t$. Assume no heat loss.',
    [P(1, 2, r'求線的斜率。', r'Find the slope of the line.',
       r'$\dfrac{50-20}{10}=3.0$ ' + UR + r' \quad 1A', r'$\dfrac{50-20}{10}=3.0$ ' + UR + r' \quad 1A', '1A'),
     P(3, 4, r'在下列各情況下（其他條件不變），新的線斜率是多少？\\(i) 水的質量增至 0.40 kg\\(ii) 改用 0.20 kg 比熱容量為 2100 ' + UC + r' 的油\\(iii) 改用 84 W 的電熱器，並把水的質量增至 0.40 kg',
       r'What is the new slope in each of the following cases (other conditions unchanged)?\\(i) The mass of water is increased to 0.40 kg.\\(ii) 0.20 kg of oil of specific heat capacity 2100 ' + UC + r' is used instead.\\(iii) An 84 W heater is used and the mass of water is increased to 0.40 kg.',
       r'(i) 1.5 ' + UR + r' \quad 1A\\(ii) 6.0 ' + UR + r' \quad 1A\\(iii) 3.0 ' + UR + r' \quad 1A',
       r'(i) 1.5 ' + UR + r' \quad 1A\\(ii) 6.0 ' + UR + r' \quad 1A\\(iii) 3.0 ' + UR + r' \quad 1A', '3A')],
    fig=graph(10, 2, 0, 60, 10, [dict(pts=lin(0, 20, 10, 50))], u=0.7, extra=[('pt', 10, 50)])))
assert abs(42 * 60 / (0.2 * CW) - 3) < 1e-9

# GS14 難：水與油，起始切線
_cO = 70 * 60 / (0.5 * 4.2)
Q.append(sq(3,
    r'用兩個相同的 70 W 電熱器分別加熱 0.50 kg 水和 0.50 kg 油，兩者初溫都等於室溫 25 °C。線圖顯示它們的溫度 $\theta$ 隨時間 $t$ 的變化，虛線是兩條曲線在 $t=0$ 時的切線。',
    r'Two identical 70 W heaters heat 0.50 kg of water and 0.50 kg of oil separately, both initially at room temperature 25 °C. The graph shows how their temperatures $\theta$ vary with time $t$. The dashed lines are the tangents to the two curves at $t=0$.',
    [P(1, 2, r'為何要用 $t=0$ 時的切線計算比熱容量？', r'Why are the tangents at $t=0$ used to find the specific heat capacity?',
       r'$t=0$ 時溫度等於室溫，沒有熱散失，電熱器的能量全部用來升溫 \quad 1', r'At $t=0$ the temperature equals room temperature, so there is no heat loss and all the energy raises the temperature \quad 1', '1'),
     P(2, 3, r'求油的比熱容量。', r'Find the specific heat capacity of the oil.',
       r'油的切線斜率 $=\dfrac{67-25}{10}=4.2$ ' + UR + r' \quad 1M\\$c=\dfrac{70\times60}{0.50\times4.2}=%s$ %s \quad 1A' % (g(_cO), UC),
       r'Slope of tangent for oil $=\dfrac{67-25}{10}=4.2$ ' + UR + r' \quad 1M\\$c=\dfrac{70\times60}{0.50\times4.2}=%s$ %s \quad 1A' % (g(_cO), UC), '1M+1A'),
     P(2, 3, r'油的曲線比水的曲線較快偏離它的切線。解釋原因。', r'The curve for oil departs from its tangent sooner than the curve for water does. Explain why.',
       r'油的溫度上升較快，較早便遠高於室溫 \quad 1\\散失熱的速率較早變得顯著，所以曲線較早變平 \quad 1',
       r'The oil heats up faster and soon becomes much hotter than the room \quad 1\\so heat loss becomes significant earlier and its curve flattens earlier \quad 1', '1+1')],
    fig=graph(20, 4, 20, 100, 10, [dict(pts=heat(25, 80, 2.0, 20), lab='水' , at=(20, 80 - 55 * math.exp(-20 * 2 / 55)), an='right'),
                                   dict(pts=heat(25, 92, 4.2, 20), lab='油', at=(20, 92 - 67 * math.exp(-20 * 4.2 / 67)), an='right')], u=0.7,
              extra=[('ln', 0, 25, 12, 49, 'dashed'), ('ln', 0, 25, 12, 75.4, 'dashed'), ('pt', 10, 45), ('pt', 10, 67)])))
Q[-1]['fig_zh'] = Q[-1].pop('fig')
Q[-1]['fig_en'] = Q[-1]['fig_zh'].replace('{水}', '{water}').replace('{油}', '{oil}')

# GS15 易：無熱散失時的預期溫度
_s15 = 100 * 60 / (0.25 * CW)
_lo, _hi = 36, 500
for _ in range(200):
    _mid = (_lo + _hi) / 2
    if _mid - (_mid - 20) * math.exp(-3 * _s15 / (_mid - 20)) > 35:
        _hi = _mid
    else:
        _lo = _mid
_ths15 = (_lo + _hi) / 2
_E15 = 100 * 180
_th15 = 20 + _E15 / (0.25 * CW)
Q.append(sq(1,
    r'用一個 100 W 的電熱器加熱 0.25 kg、20 °C 的水，線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。在 $t=3$ min 時，水溫是 35 °C。' + CWZ,
    r'0.25 kg of water at 20 °C is heated by a 100 W heater. The graph shows how the water temperature $\theta$ varies with time $t$. At $t=3$ min, the water temperature is 35 °C.' + CWE,
    [P(1, 1, r'計算電熱器在首 3 min 內供給的能量。', r'Calculate the energy supplied by the heater in the first 3 min.',
       r'$100\times180=%s$ J \quad 1A' % g(_E15), r'$100\times180=%s$ J \quad 1A' % g(_E15), '1A'),
     P(2, 3, r'若沒有熱散失，在 $t=3$ min 時水溫應是多少？', r'If there were no heat loss, what would the water temperature be at $t=3$ min?',
       r'$\Delta\theta=\dfrac{%s}{0.25\times4200}=%s$ °C \quad 1M\\水溫 $=20+%s=%s$ °C \quad 1A' % (g(_E15), g(_E15 / 1050), g(_E15 / 1050), g(_th15)),
       r'$\Delta\theta=\dfrac{%s}{0.25\times4200}=%s$ °C \quad 1M\\Temperature $=20+%s=%s$ °C \quad 1A' % (g(_E15), g(_E15 / 1050), g(_E15 / 1050), g(_th15)), '1M+1A'),
     P(1, 2, r'解釋為何實際水溫低於 (b) 的答案。', r'Explain why the actual temperature is lower than the answer to (b).',
       r'部分能量散失至周圍環境（或用來加熱容器），沒有令水升溫 \quad 1', r'Some energy is lost to the surroundings (or heats the container) and does not raise the water temperature \quad 1', '1')],
    fig=graph(6, 1, 10, 60, 10, [dict(pts=heat(20, _ths15, _s15, 6))], u=0.75, extra=[('pt', 3, 35), ('ln', 3, 10, 3, 35, 'dashed'), ('ln', 0, 35, 3, 35, 'dashed')])))

# GS16 中：關掉電熱器後的冷卻
_P16 = 0.40 * CW * 4 / 60
_L16 = 0.40 * CW * 0.5 / 60
Q.append(sq(2,
    r'用一個電熱器加熱 0.40 kg 水 5 min，然後關掉並取走電熱器。線圖顯示水溫 $\theta$ 隨時間 $t$ 的變化，虛線是曲線在剛關掉電熱器時（$t=5$ min）的切線。' + CWZ,
    r'0.40 kg of water is heated by a heater for 5 min; the heater is then switched off and removed. The graph shows how the water temperature $\theta$ varies with time $t$. The dashed line is the tangent to the curve just after the heater is switched off ($t=5$ min).' + CWE,
    [P(2, 3, r'假設加熱期間沒有熱散失，求電熱器的功率。', r'Assuming no heat loss during heating, find the power of the heater.',
       r'斜率 $=\dfrac{40-20}{5}=4$ ' + UR + r'；$P=0.40\times4200\times\dfrac{4}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_P16),
       r'Slope $=\dfrac{40-20}{5}=4$ ' + UR + r'; $P=0.40\times4200\times\dfrac{4}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_P16), '1M+1A'),
     P(2, 3, r'利用切線，求水溫是 40 °C 時水散失熱的速率。', r'Using the tangent, find the rate of heat loss from the water at 40 °C.',
       r'切線斜率 $=\dfrac{35-40}{15-5}=-0.5$ ' + UR + r' \quad 1M\\速率 $=0.40\times4200\times\dfrac{0.5}{60}=%s$ W \quad 1A' % g(_L16),
       r'Slope of tangent $=\dfrac{35-40}{15-5}=-0.5$ ' + UR + r' \quad 1M\\Rate $=0.40\times4200\times\dfrac{0.5}{60}=%s$ W \quad 1A' % g(_L16), '1M+1A'),
     P(1, 2, r'電熱器的實際功率比 (a) 的答案大還是小？', r'Is the actual power of the heater larger or smaller than the answer to (a)?',
       r'較大，因為加熱期間仍有少量熱散失（最多約 %s W）\quad 1' % g(_L16), r'Larger, because a little heat is still lost during heating (up to about %s W) \quad 1' % g(_L16), '1')],
    fig=graph(20, 5, 10, 50, 10, [dict(pts=lin(0, 20, 5, 40) + cool(40, 22, 0.5, 20, t0=5)[1:])], u=0.75,
              extra=[('ln', 5, 40, 17, 34, 'dashed'), ('pt', 5, 40), ('pt', 15, 35)])))

# GS17 中：太陽能熱水器
_E17 = 150 * CW * 28
_t17 = [(8, 22), (9, 24), (10, 29), (11, 35.5), (12, 42), (13, 48), (14, 52), (15, 51.5), (16, 49.5), (17, 47), (18, 44.5)]
Q.append(sq(2,
    r'一個太陽能熱水器的水缸盛有 150 kg 水。線圖顯示某天水缸內水溫 $\theta$ 隨時刻的變化（時刻以 24 小時制表示）。' + CWZ,
    r'The tank of a solar water heater contains 150 kg of water. The graph shows how the water temperature $\theta$ in the tank varies with the time of day on a certain day (24-hour clock).' + CWE,
    [P(2, 3, r'計算 9:00 至 14:00 內水吸收的能量。', r'Calculate the energy absorbed by the water between 9:00 and 14:00.',
       r'$\Delta\theta=52-24=28$ °C；$E=150\times4200\times28$ \quad 1M\\$=%s$ J \quad 1A' % sci(_E17),
       r'$\Delta\theta=52-24=28$ °C; $E=150\times4200\times28$ \quad 1M\\$=%s$ J \quad 1A' % sci(_E17), '1M+1A'),
     P(2, 3, r'求這段時間內水吸收能量的平均速率。', r'Find the average rate at which the water absorbs energy during this time.',
       r'$\dfrac{%s}{5\times3600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(_E17), g(_E17 / 18000)), r'$\dfrac{%s}{5\times3600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(_E17), g(_E17 / 18000)), '1M+1A'),
     P(1, 2, r'為何 14:00 後水溫下降？', r'Why does the water temperature fall after 14:00?',
       r'陽光減弱，水吸收能量的速率小於散失熱的速率 \quad 1', r'The sunlight weakens, so energy is absorbed more slowly than heat is lost \quad 1', '1')],
    fig=graph(18, 2, 20, 60, 10, [dict(pts=_t17)], xlab=r'時刻 / h', u=0.7, xmin=8, extra=[('pt', 9, 24), ('pt', 14, 52)])))
Q[-1]['fig_zh'] = Q[-1].pop('fig')
Q[-1]['fig_en'] = Q[-1]['fig_zh'].replace('{時刻 / h}', '{time of day / h}')

# GS18 中：由雪櫃取出的奶
_E18 = 0.15 * 3900 * 32
_s18 = 8.0
_lo, _hi = 38, 500
for _ in range(200):
    _mid = (_lo + _hi) / 2
    if _mid - (_mid - 5) * math.exp(-6 * _s18 / (_mid - 5)) > 37:
        _hi = _mid
    else:
        _lo = _mid
_ths18 = (_lo + _hi) / 2
Q.append(sq(2,
    r'把 0.15 kg 剛由雪櫃取出、溫度為 5 °C 的奶放進暖奶器加熱。線圖顯示奶的溫度 $\theta$ 隨時間 $t$ 的變化，奶在 $t=6$ min 時到達 37 °C。室溫是 25 °C。（奶的比熱容量 = 3900 ' + UC + '）',
    r'0.15 kg of milk at 5 °C, just taken out of a refrigerator, is heated in a milk warmer. The graph shows how the temperature $\theta$ of the milk varies with time $t$. The milk reaches 37 °C at $t=6$ min. Room temperature is 25 °C. (Specific heat capacity of milk = 3900 ' + UC + '.)',
    [P(2, 3, r'計算奶由 5 °C 升至 37 °C 所吸收的能量。', r'Calculate the energy absorbed by the milk as it warms from 5 °C to 37 °C.',
       r'$E=0.15\times3900\times(37-5)$ \quad 1M\\$=%s$ J \quad 1A' % g(_E18), r'$E=0.15\times3900\times(37-5)$ \quad 1M\\$=%s$ J \quad 1A' % g(_E18), '1M+1A'),
     P(1, 2, r'求奶吸收能量的平均速率。', r'Find the average rate at which the milk absorbs energy.',
       r'$\dfrac{%s}{360}=%s$ W \quad 1A' % (g(_E18), g(_E18 / 360)), r'$\dfrac{%s}{360}=%s$ W \quad 1A' % (g(_E18), g(_E18 / 360)), '1A'),
     P(2, 3, r'在奶的溫度低於 25 °C 期間，奶除了從暖奶器吸收能量外，還有甚麼能量來源？這對曲線的斜率有甚麼影響？', r'While the milk is below 25 °C, what other source of energy does it have besides the milk warmer? How does this affect the slope of the curve?',
       r'奶比周圍空氣冷，會從周圍環境吸收熱 \quad 1\\令這段時間曲線的斜率較大 \quad 1', r'The milk is colder than the surrounding air, so it gains heat from the surroundings \quad 1\\This makes the slope of the curve greater during this period \quad 1', '1+1')],
    fig=graph(8, 1, 0, 50, 10, [dict(pts=heat(5, _ths18, _s18, 8))], u=0.75, extra=[('pt', 6, 37), ('ln', 0, 25, 8, 25, 'dotted'), ('tx', 8, 25, '25', 'right')])))

# GS19 難：升溫率對 1/m 的線圖
_pts19 = [(2, 1.2), (4, 2.4), (6, 3.6), (8, 4.8), (10, 6.0)]
_P19 = 0.6 * CW / 60
Q.append(sq(3,
    r'一名學生用同一個電熱器加熱不同質量 $m$ 的水，每次量度水溫上升的速率 $R$（' + UR + r'），並繪畫 $R$ 對 $\dfrac{1}{m}$ 的線圖如下。每次的初溫都等於室溫，而 $R$ 由開始加熱的首 1 min 量得。' + CWZ,
    r'A student heats water of different masses $m$ with the same heater and measures the rate of temperature rise $R$ (' + UR + r') each time. A graph of $R$ against $\dfrac{1}{m}$ is plotted as shown. Each time the water starts at room temperature, and $R$ is measured in the first 1 min of heating.' + CWE,
    [P(1, 2, r'為何學生繪畫 $R$ 對 $\dfrac{1}{m}$ 而不是 $R$ 對 $m$ 的線圖？', r'Why does the student plot $R$ against $\dfrac{1}{m}$ instead of $R$ against $m$?',
       r'$R=\dfrac{P}{mc}\propto\dfrac{1}{m}$，所以 $R$ 對 $\dfrac{1}{m}$ 是通過原點的直線，容易求斜率 \quad 1', r'$R=\dfrac{P}{mc}\propto\dfrac{1}{m}$, so $R$ against $\dfrac{1}{m}$ is a straight line through the origin whose slope is easy to find \quad 1', '1'),
     P(2, 2, r'求線圖的斜率（連單位）。', r'Find the slope of the graph (with unit).',
       r'$\dfrac{6.0-0}{10-0}$ \quad 1M\\$=0.60$ °C min$^{-1}$ kg \quad 1A', r'$\dfrac{6.0-0}{10-0}$ \quad 1M\\$=0.60$ °C min$^{-1}$ kg \quad 1A', '1M+1A'),
     P(2, 3, r'求電熱器的功率。', r'Find the power of the heater.',
       r'斜率 $=\dfrac{P}{c}$（以 min 計）：$P=0.60\times4200\div60$ \quad 1M\\$=%s$ W \quad 1A' % g(_P19), r'Slope $=\dfrac{P}{c}$ (per min): $P=0.60\times4200\div60$ \quad 1M\\$=%s$ W \quad 1A' % g(_P19), '1M+1A')],
    fig=graph(10, 2, 0, 7, 1, [dict(pts=lin(0, 0, 10, 6.0))], xlab=r'$\frac{1}{m}$ / kg$^{-1}$', ylab=r'$R$ / ' + UR, u=0.75, extra=[('x', a, b) for a, b in _pts19])))

# GS20 易：兩塊金屬比較
Q.append(sq(1,
    r'兩塊質量同為 0.50 kg 的金屬塊 A 和 B，分別用兩個相同的 30 W 電熱器加熱，線圖顯示它們的溫度 $\theta$ 隨時間 $t$ 的變化。假設沒有熱散失。',
    r'Two metal blocks A and B, each of mass 0.50 kg, are heated separately by two identical 30 W heaters. The graph shows how their temperatures $\theta$ vary with time $t$. Assume no heat loss.',
    [P(1, 2, r'哪一塊金屬塊的熱容量較大？', r'Which block has the larger heat capacity?',
       r'B（相同能量下升溫較少）\quad 1', r'B (smaller temperature rise for the same energy) \quad 1', '1'),
     P(2, 3, r'求比熱容量之比 $c_A : c_B$。', r'Find the ratio of specific heat capacities $c_A : c_B$.',
       r'10 min 內 A 升溫 30 °C，B 升溫 15 °C \quad 1M\\$c_A:c_B=15:30=1:2$ \quad 1A', r'In 10 min, A rises by 30 °C and B by 15 °C \quad 1M\\$c_A:c_B=15:30=1:2$ \quad 1A', '1M+1A')],
    fig=graph(10, 2, 0, 60, 10, [dict(pts=lin(0, 20, 10, 50), lab='A', at=(10, 50), an='right'),
                                 dict(pts=lin(0, 20, 10, 35), lab='B', at=(10, 35), an='right')], u=0.7)))

# =====================================================================
# 課題 graph —— S 13
# =====================================================================

# GT1 易
_P = 0.60 * CW * 2.5 / 60
Q.append(s(1, 2, 3,
    r'一燒杯 0.60 kg 水的溫度–時間線圖是一條直線，斜率是 2.5 ' + UR + '。假設沒有熱散失，求加熱水的電熱器的功率。' + CWZ,
    r'The temperature–time graph of a beaker of 0.60 kg of water is a straight line of slope 2.5 ' + UR + '. Assuming no heat loss, find the power of the heater heating the water.' + CWE,
    r'$P=mc\dfrac{\Delta\theta}{\Delta t}=0.60\times4200\times\dfrac{2.5}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_P),
    r'$P=mc\dfrac{\Delta\theta}{\Delta t}=0.60\times4200\times\dfrac{2.5}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_P)))

# GT2 易
Q.append(s(1, 2, 2,
    r'加熱一杯油時，油溫在 5 min 內由 18 °C 均勻地升至 33 °C。求油溫上升的速率，以 °C s$^{-1}$ 為單位。',
    r'When a cup of oil is heated, its temperature rises uniformly from 18 °C to 33 °C in 5 min. Find the rate of temperature rise in °C s$^{-1}$.',
    r'$\dfrac{33-18}{5\times60}$ \quad 1M\\$=0.050$ °C s$^{-1}$ \quad 1A', r'$\dfrac{33-18}{5\times60}$ \quad 1M\\$=0.050$ °C s$^{-1}$ \quad 1A'))

# GT3 易
Q.append(s(1, 2, 3,
    r'一個物體的熱容量是 1500 ' + UH + '，用一個 60 W 的電熱器加熱。假設沒有熱散失，物體溫度–時間線圖的斜率是多少？以 ' + UR + ' 為單位。',
    r'An object of heat capacity 1500 ' + UH + ' is heated by a 60 W heater. Assuming no heat loss, what is the slope of its temperature–time graph in ' + UR + '?',
    r'$\dfrac{\Delta\theta}{\Delta t}=\dfrac{P}{C}=\dfrac{60}{1500}=0.040$ °C s$^{-1}$ \quad 1M\\$=2.4$ ' + UR + r' \quad 1A',
    r'$\dfrac{\Delta\theta}{\Delta t}=\dfrac{P}{C}=\dfrac{60}{1500}=0.040$ °C s$^{-1}$ \quad 1M\\$=2.4$ ' + UR + r' \quad 1A'))

# GT4 易
_c = 1 / (0.80 * 2.5 / 1000)
Q.append(s(1, 2, 3,
    r'一塊 0.80 kg 金屬塊的溫度 $\theta$ 對吸收能量 $E$ 的線圖是一條直線，斜率是 2.5 °C kJ$^{-1}$。求金屬的比熱容量。',
    r'The graph of temperature $\theta$ against energy absorbed $E$ for a 0.80 kg metal block is a straight line of slope 2.5 °C kJ$^{-1}$. Find the specific heat capacity of the metal.',
    r'吸收 1000 J 升溫 2.5 °C：$c=\dfrac{1000}{0.80\times2.5}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c), UC),
    r'1000 J gives a rise of 2.5 °C: $c=\dfrac{1000}{0.80\times2.5}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c), UC)))

# GT5 中
_r = 0.40 * CW * 1.8 / 60
Q.append(s(2, 2, 3,
    r'一杯 0.40 kg 熱水在冷卻，在冷卻曲線上水溫是 50 °C 的一點，切線的斜率是 $-1.8$ ' + UR + '。求這時水散失熱的速率。杯的熱容量可忽略。' + CWZ,
    r'A cup of 0.40 kg of hot water is cooling. On the cooling curve, the tangent at the point where the water is at 50 °C has a slope of $-1.8$ ' + UR + '. Find the rate of heat loss from the water at that moment. The heat capacity of the cup is negligible.' + CWE,
    r'速率 $=0.40\times4200\times\dfrac{1.8}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_r),
    r'Rate $=0.40\times4200\times\dfrac{1.8}{60}$ \quad 1M\\$=%s$ W \quad 1A' % g(_r)))

# GT6 中
_rr = 100 / (40 * CW) * 3600
Q.append(s(2, 3, 4,
    r'一個魚缸盛有 40 kg 水，一個 100 W 的電熱器令水溫保持在 26 °C 不變。若關掉電熱器，剛關掉時水溫下降的速率是多少？以 °C h$^{-1}$ 為單位。' + CWZ,
    r'A fish tank contains 40 kg of water. A 100 W heater keeps the water at a steady 26 °C. If the heater is switched off, at what rate does the water temperature fall just after that, in °C h$^{-1}$?' + CWE,
    r'溫度穩定時散失熱的速率 $=100$ W \quad 1\\$\dfrac{\Delta\theta}{\Delta t}=\dfrac{100}{40\times4200}$ °C s$^{-1}$ \quad 1M\\$=%s$ °C h$^{-1}$ \quad 1A' % g(_rr),
    r'At the steady temperature, rate of heat loss $=100$ W \quad 1\\$\dfrac{\Delta\theta}{\Delta t}=\dfrac{100}{40\times4200}$ °C s$^{-1}$ \quad 1M\\$=%s$ °C h$^{-1}$ \quad 1A' % g(_rr)))

# GT7 中
Q.append(s(2, 2, 3,
    r'用一個電熱器加熱 0.50 kg 液體，液體溫度上升的速率是 4.0 ' + UR + '。若用同一個電熱器加熱同一種液體，要令溫度上升的速率變為 2.5 ' + UR + '，液體的質量應是多少？假設沒有熱散失。',
    r'A heater heats 0.50 kg of a liquid and the temperature rises at 4.0 ' + UR + '. If the same heater heats the same liquid, what mass of liquid gives a rate of rise of 2.5 ' + UR + '? Assume no heat loss.',
    r'升溫率 $\propto\dfrac{1}{m}$：$m=0.50\times\dfrac{4.0}{2.5}$ \quad 1M\\$=0.80$ kg \quad 1A',
    r'Rate $\propto\dfrac{1}{m}$: $m=0.50\times\dfrac{4.0}{2.5}$ \quad 1M\\$=0.80$ kg \quad 1A'))

# GT8 中
_c = 45 * 60 / (0.30 * 3.0)
Q.append(s(2, 2, 3,
    r'用一個 45 W 的電熱器加熱 0.30 kg 液體，溫度–時間線圖是一條直線，斜率是 3.0 ' + UR + '。假設沒有熱散失，求液體的比熱容量。',
    r'0.30 kg of a liquid is heated by a 45 W heater. The temperature–time graph is a straight line of slope 3.0 ' + UR + '. Assuming no heat loss, find the specific heat capacity of the liquid.',
    r'$c=\dfrac{P}{m\times\text{斜率}}=\dfrac{45}{0.30\times\frac{3.0}{60}}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c), UC),
    r'$c=\dfrac{P}{m\times\text{slope}}=\dfrac{45}{0.30\times\frac{3.0}{60}}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c), UC)))

# GT9 中
_Es, _Ea = 60 * 480, 0.25 * CW * 22
Q.append(s(2, 3, 4,
    r'用一個 60 W 的電熱器加熱 0.25 kg 水 8 min，由溫度–時間線圖讀得水溫由 20 °C 升至 42 °C。求這段時間內散失的熱。' + CWZ,
    r'0.25 kg of water is heated by a 60 W heater for 8 min. From the temperature–time graph, the water temperature rises from 20 °C to 42 °C. Find the heat lost during this time.' + CWE,
    r'供給的能量 $=60\times480=%s$ J \quad 1M\\吸收的能量 $=0.25\times4200\times22=%s$ J \quad 1M\\散失的熱 $=%s$ J \quad 1A' % (g(_Es), g(_Ea), g(_Es - _Ea)),
    r'Energy supplied $=60\times480=%s$ J \quad 1M\\Energy absorbed $=0.25\times4200\times22=%s$ J \quad 1M\\Heat lost $=%s$ J \quad 1A' % (g(_Es), g(_Ea), g(_Es - _Ea))))

# GT10 中
_Ct = 120 / 0.04
Q.append(s(2, 3, 4,
    r'用一個 120 W 的電熱器加熱一個盛有 0.50 kg 水的鍋，溫度–時間線圖的斜率是 2.4 ' + UR + '。鍋與水的溫度時刻相同，假設沒有熱散失。求鍋的熱容量。' + CWZ,
    r'A pot containing 0.50 kg of water is heated by a 120 W heater. The slope of the temperature–time graph is 2.4 ' + UR + '. The pot and water are always at the same temperature. Assuming no heat loss, find the heat capacity of the pot.' + CWE,
    r'斜率 $=0.040$ °C s$^{-1}$；總熱容量 $=\dfrac{120}{0.040}=%s$ %s \quad 1M\\水的熱容量 $=0.50\times4200=2100$ %s \quad 1M\\鍋的熱容量 $=%s$ %s \quad 1A' % (g(_Ct), UH, UH, g(_Ct - 2100), UH),
    r'Slope $=0.040$ °C s$^{-1}$; total heat capacity $=\dfrac{120}{0.040}=%s$ %s \quad 1M\\Heat capacity of water $=0.50\times4200=2100$ %s \quad 1M\\Heat capacity of pot $=%s$ %s \quad 1A' % (g(_Ct), UH, UH, g(_Ct - 2100), UH)))

# GT11 難
_m = 56 * 60 / (CW * 2)
_s = 105 * 60 / (0.50 * CW)
Q.append(s(3, 3, 4,
    r'用一個 56 W 的電熱器加熱一杯水，溫度–時間線圖的斜率是 2.0 ' + UR + '。若在杯中再加入 0.10 kg 水，並改用 105 W 的電熱器，新的斜率是多少？假設沒有熱散失。' + CWZ,
    r'A cup of water is heated by a 56 W heater and the slope of the temperature–time graph is 2.0 ' + UR + '. If another 0.10 kg of water is added to the cup and a 105 W heater is used instead, what is the new slope? Assume no heat loss.' + CWE,
    r'原來的質量 $m=\dfrac{56\times60}{4200\times2.0}=%s$ kg \quad 1M\\新質量 $=0.40+0.10=0.50$ kg；新斜率 $=\dfrac{105}{0.50\times4200}$ °C s$^{-1}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_m, 2), g(_s, 2), UR),
    r'Original mass $m=\dfrac{56\times60}{4200\times2.0}=%s$ kg \quad 1M\\New mass $=0.40+0.10=0.50$ kg; new slope $=\dfrac{105}{0.50\times4200}$ °C s$^{-1}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_m, 2), g(_s, 2), UR)))

# GT12 難
_cY = 2000 * (0.30 * 5) / (0.50 * 2)
Q.append(s(3, 3, 4,
    r'用同一個電熱器先後加熱 0.30 kg 液體 X 和 0.50 kg 液體 Y。X 的溫度–時間線圖斜率是 5.0 ' + UR + '，Y 的是 2.0 ' + UR + '。X 的比熱容量是 2000 ' + UC + '。假設沒有熱散失，求 Y 的比熱容量。',
    r'The same heater is used to heat 0.30 kg of liquid X and then 0.50 kg of liquid Y. The slope of the temperature–time graph is 5.0 ' + UR + ' for X and 2.0 ' + UR + ' for Y. The specific heat capacity of X is 2000 ' + UC + '. Assuming no heat loss, find the specific heat capacity of Y.',
    r'$P=m_Xc_X\times5.0=m_Yc_Y\times2.0$（以 min 計）\quad 1M\\$c_Y=\dfrac{0.30\times2000\times5.0}{0.50\times2.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_cY), UC),
    r'$P=m_Xc_X\times5.0=m_Yc_Y\times2.0$ (per min) \quad 1M\\$c_Y=\dfrac{0.30\times2000\times5.0}{0.50\times2.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_cY), UC)))

# GT13 難
_th = 25 + 30 * 45 / 30
Q.append(s(3, 3, 4,
    r'一個 30 W 的電熱器令一杯水的溫度最後穩定在 55 °C，室溫是 25 °C。假設水散失熱的速率與水溫和室溫之差成正比。若改用 45 W 的電熱器，水最後的穩定溫度是多少？',
    r'A 30 W heater keeps a cup of water at a final steady temperature of 55 °C. Room temperature is 25 °C. Assume that the rate of heat loss is proportional to the difference between the water temperature and room temperature. If a 45 W heater is used instead, what is the final steady temperature of the water?',
    r'穩定時散失熱的速率 = 功率：$30\propto(55-25)$ \quad 1M\\$45\propto(\theta-25)$，$\theta-25=30\times\dfrac{45}{30}=45$ °C \quad 1M\\$\theta=%s$ °C \quad 1A' % g(_th, 2),
    r'At the steady state, rate of heat loss = power: $30\propto(55-25)$ \quad 1M\\$45\propto(\theta-25)$, $\theta-25=30\times\dfrac{45}{30}=45$ °C \quad 1M\\$\theta=%s$ °C \quad 1A' % g(_th, 2)))

# =====================================================================
# 課題 shc：比熱容量 —— MC 17
# =====================================================================
TP = 'shc'

# H1 易：花崗岩
_Q = 2.0 * 790 * 20
Q.append(mc(1,
    r'一塊 2.0 kg 的花崗岩在陽光下由 15 °C 升溫至 35 °C。花崗岩吸收了多少能量？（花崗岩的比熱容量 = 790 ' + UC + '）',
    r'A 2.0 kg block of granite warms up in sunlight from 15 °C to 35 °C. How much energy does the granite absorb? (Specific heat capacity of granite = 790 ' + UC + '.)',
    g(_Q) + ' J', [g(2.0 * 790 * 35) + ' J', g(790 * 20) + ' J', g(2.0 * 790 * 50) + ' J'],
    r'$Q=mc\Delta\theta=2.0\times790\times(35-15)=%s$ J。@1 用末溫 35 °C 作 $\Delta\theta$；@2 漏了質量；@3 把兩個溫度相加。' % g(_Q),
    r'$Q=mc\Delta\theta=2.0\times790\times(35-15)=%s$ J. @1 uses the final temperature 35 °C as $\Delta\theta$; @2 leaves out the mass; @3 adds the two temperatures.' % g(_Q)))

# H2 易：單位
Q.append(mc(1,
    r'下列哪一個是比熱容量的單位？',
    r'Which of the following is a unit of specific heat capacity?',
    r'J kg$^{-1}$ K$^{-1}$', [r'J K$^{-1}$', r'J kg$^{-1}$', r'J kg K$^{-1}$'],
    r'$c=\dfrac{Q}{m\Delta\theta}$，單位是 J kg$^{-1}$ K$^{-1}$（與 ' + UC + ' 相同）。@1 是熱容量的單位；@2 漏了溫度；@3 把質量放錯位置。',
    r'$c=\dfrac{Q}{m\Delta\theta}$, unit J kg$^{-1}$ K$^{-1}$ (same as ' + UC + '). @1 is the unit of heat capacity; @2 leaves out temperature; @3 puts the mass in the wrong place.'))

# H3 易：沙與水
_dt = 2 * CW / 800
Q.append(mc(1,
    r'1 kg 水和 1 kg 沙吸收相同的能量，水的溫度上升了 2.0 °C。沙的溫度上升了多少？（水的比熱容量 = 4200 ' + UC + '，沙的比熱容量 = 800 ' + UC + '）',
    r'1 kg of water and 1 kg of sand absorb the same amount of energy. The temperature of the water rises by 2.0 °C. By how much does the temperature of the sand rise? (Specific heat capacity of water = 4200 ' + UC + ', specific heat capacity of sand = 800 ' + UC + '.)',
    g(_dt) + ' °C', [g(2 * 800 / CW) + ' °C', '2.0 °C', g(CW / 800) + ' °C'],
    r'$Q=1\times4200\times2.0=8400$ J；$\Delta\theta_\text{沙}=\dfrac{8400}{1\times800}=%s$ °C。@1 把比例倒轉；@2 以為升溫相同；@3 漏了水的升溫 2.0 °C。' % g(_dt),
    r'$Q=1\times4200\times2.0=8400$ J; $\Delta\theta_\text{sand}=\dfrac{8400}{1\times800}=%s$ °C. @1 inverts the ratio; @2 assumes the same rise; @3 forgets the 2.0 °C rise of the water.' % g(_dt)))

# H4 易：甘油
_dt = 2400 / (0.25 * 2400)
Q.append(mc(1,
    r'250 g 甘油吸收了 2.4 kJ 能量。甘油的溫度上升了多少？（甘油的比熱容量 = 2400 ' + UC + '）',
    r'250 g of glycerine absorbs 2.4 kJ of energy. By how much does its temperature rise? (Specific heat capacity of glycerine = 2400 ' + UC + '.)',
    g(_dt, 2) + ' °C', [g(2400 / (250 * 2400), 2) + ' °C', g(2400 * 0.25 / 2400, 2) + ' °C', '1.0 °C'],
    r'$\Delta\theta=\dfrac{Q}{mc}=\dfrac{2400}{0.25\times2400}=%s$ °C。@1 沒有把 g 換成 kg；@2 把質量乘了而不是除；@3 漏了質量。' % g(_dt, 2),
    r'$\Delta\theta=\dfrac{Q}{mc}=\dfrac{2400}{0.25\times2400}=%s$ °C. @1 does not convert g into kg; @2 multiplies by the mass instead of dividing; @3 leaves out the mass.' % g(_dt, 2)))

# H5 易：哪一個需要最多能量
_it = [('0.5 kg 水升溫 10 °C', '0.5 kg of water warmed by 10 °C', 0.5 * CW * 10),
       ('2.0 kg 鋁升溫 10 °C', '2.0 kg of aluminium warmed by 10 °C', 2.0 * 900 * 10),
       ('1.0 kg 銅升溫 40 °C', '1.0 kg of copper warmed by 40 °C', 1.0 * 385 * 40),
       ('4.0 kg 鉛升溫 30 °C', '4.0 kg of lead warmed by 30 °C', 4.0 * 130 * 30)]
_best = max(_it, key=lambda x: x[2])
assert _best[2] == 21000
Q.append(mc(1,
    r'下列哪一項需要最多能量？（比熱容量：水 4200、鋁 900、銅 385、鉛 130，單位均為 ' + UC + '）',
    r'Which of the following needs the most energy? (Specific heat capacities: water 4200, aluminium 900, copper 385, lead 130, all in ' + UC + '.)',
    (_it[0][0], _it[0][1]), [(x[0], x[1]) for x in _it[1:]],
    r'$Q=mc\Delta\theta$：水 21000 J；鋁 18000 J；銅 15400 J；鉛 15600 J。所以水需要最多能量。',
    r'$Q=mc\Delta\theta$: water 21000 J; aluminium 18000 J; copper 15400 J; lead 15600 J. So the water needs the most energy.'))

# H6 中：K 與 °C
_Q = 0.60 * 2200 * 30
Q.append(mc(2,
    r'把 0.60 kg 石蠟的溫度提高 30 K。石蠟吸收了多少能量？（石蠟的比熱容量 = 2200 J kg$^{-1}$ K$^{-1}$）',
    r'The temperature of 0.60 kg of paraffin wax is raised by 30 K. How much energy does it absorb? (Specific heat capacity of paraffin wax = 2200 J kg$^{-1}$ K$^{-1}$.)',
    g(_Q) + ' J', [g(0.60 * 2200 * 303) + ' J', g(0.60 * 2200 * (30 - 273) * -1) + ' J', g(2200 * 30) + ' J'],
    r'溫度差 30 K 等於 30 °C。$Q=0.60\times2200\times30=%s$ J。@1 把 30 K 當作溫度而加上 273；@2 把 30 K 換成 $-243$ °C；@3 漏了質量。' % g(_Q),
    r'A temperature difference of 30 K equals 30 °C. $Q=0.60\times2200\times30=%s$ J. @1 adds 273 as if 30 K were a temperature; @2 converts 30 K into $-243$ °C; @3 leaves out the mass.' % g(_Q)))

# H7 中：末溫
_dt = 9240 / (0.80 * 385)
Q.append(mc(2,
    r'一塊 0.80 kg、25 °C 的銅塊吸收了 9.24 kJ 能量。銅塊的末溫是多少？（銅的比熱容量 = 385 ' + UC + '）',
    r'A 0.80 kg copper block at 25 °C absorbs 9.24 kJ of energy. What is its final temperature? (Specific heat capacity of copper = 385 ' + UC + '.)',
    g(25 + _dt, 2) + ' °C', [g(_dt, 2) + ' °C', g(25 - _dt, 2) + ' °C', g(25 + 9240 / 385, 2) + ' °C'],
    r'$\Delta\theta=\dfrac{9240}{0.80\times385}=%s$ °C；末溫 $=25+%s=%s$ °C。@1 只是溫度升幅；@2 把升幅減去；@3 漏了質量。' % (g(_dt, 2), g(_dt, 2), g(25 + _dt, 2)),
    r'$\Delta\theta=\dfrac{9240}{0.80\times385}=%s$ °C; final temperature $=25+%s=%s$ °C. @1 is only the rise; @2 subtracts the rise; @3 leaves out the mass.' % (g(_dt, 2), g(_dt, 2), g(25 + _dt, 2))))

# H8 中：鉛粒
_dt = 2600 / (0.50 * 130)
Q.append(mc(2,
    r'把 0.50 kg 鉛粒放進紙筒內，反覆翻轉紙筒，鉛粒得到 2.6 kJ 內能。假設沒有熱散失，鉛粒的溫度上升了多少？（鉛的比熱容量 = 130 ' + UC + '）',
    r'0.50 kg of lead shot is put in a cardboard tube and the tube is inverted many times, so that the lead gains 2.6 kJ of internal energy. Assuming no heat loss, by how much does the temperature of the lead rise? (Specific heat capacity of lead = 130 ' + UC + '.)',
    g(_dt, 2) + ' °C', [g(2600 / 130, 2) + ' °C', g(2.6 / (0.5 * 130), 2) + ' °C', g(2600 * 0.5 / 130, 2) + ' °C'],
    r'$\Delta\theta=\dfrac{2600}{0.50\times130}=%s$ °C。@1 漏了質量；@2 沒有把 kJ 換成 J；@3 把質量乘了而不是除。' % g(_dt, 2),
    r'$\Delta\theta=\dfrac{2600}{0.50\times130}=%s$ °C. @1 leaves out the mass; @2 does not convert kJ into J; @3 multiplies by the mass instead of dividing.' % g(_dt, 2)))
Q[-1]['opts'] = [o.replace('$-$', '') for o in Q[-1]['opts']]
CHECK[-1] = (Q[-1]['opts'], g(_dt, 2) + ' °C', Q[-1]['answer'])

# H9 中：比例
Q.append(mc(2,
    r'物體 X 的質量是 $2m$，比熱容量是 $c$；物體 Y 的質量是 $m$，比熱容量是 $3c$。兩者吸收相同的能量，溫度升幅之比 $\Delta\theta_X:\Delta\theta_Y$ 是多少？',
    r'Object X has mass $2m$ and specific heat capacity $c$; object Y has mass $m$ and specific heat capacity $3c$. They absorb the same energy. What is the ratio of temperature rises $\Delta\theta_X:\Delta\theta_Y$?',
    '3 : 2', ['2 : 3', '1 : 6', '6 : 1'],
    r'$\Delta\theta=\dfrac{Q}{mc}$：$\Delta\theta_X:\Delta\theta_Y=\dfrac{1}{2mc}:\dfrac{1}{3mc}=3:2$。@1 把比例倒轉；@2 和 @3 把質量比與比熱容量比相乘或相除時弄錯。',
    r'$\Delta\theta=\dfrac{Q}{mc}$: $\Delta\theta_X:\Delta\theta_Y=\dfrac{1}{2mc}:\dfrac{1}{3mc}=3:2$. @1 inverts the ratio; @2 and @3 combine the mass and specific heat capacity ratios wrongly.'))

# H10 中：判斷題
Q.append(mcs(2,
    r'下列有關鐵的敘述，哪些正確？\\(1) 鐵的比熱容量由物料決定，與鐵塊的大小無關。\\(2) 2 kg 鐵的比熱容量是 1 kg 鐵的兩倍。\\(3) 2 kg 鐵塊的熱容量是 1 kg 鐵塊的兩倍。',
    r'Which of the following statements about iron are correct?\\(1) The specific heat capacity of iron depends on the material, not on the size of the block.\\(2) The specific heat capacity of 2 kg of iron is twice that of 1 kg of iron.\\(3) The heat capacity of a 2 kg iron block is twice that of a 1 kg iron block.',
    '13', ['1', '12', '23'],
    r'(1) 正確。(2) 比熱容量是物料的特性，與質量無關，錯誤。(3) $C=mc$，質量加倍則熱容量加倍，正確。',
    r'(1) Correct. (2) Specific heat capacity is a property of the material, independent of mass: incorrect. (3) $C=mc$, so doubling the mass doubles the heat capacity: correct.'))

# H11 中：海水
_Q = 1030 * 3900 * 0.5
Q.append(mc(2,
    r'1.0 m$^3$ 海水的溫度上升了 0.50 °C，海水吸收了多少能量？（海水的密度 = 1030 kg m$^{-3}$，海水的比熱容量 = 3900 ' + UC + '）',
    r'The temperature of 1.0 m$^3$ of seawater rises by 0.50 °C. How much energy does it absorb? (Density of seawater = 1030 kg m$^{-3}$, specific heat capacity of seawater = 3900 ' + UC + '.)',
    S(_Q) + ' J', [S(3900 * 0.5) + ' J', S(1030 * 3900 / 0.5) + ' J', S(1.03 * 3900 * 0.5) + ' J'],
    r'$m=1030\times1.0=1030$ kg；$Q=1030\times3900\times0.50=%s$ J。@1 把 1.0 m$^3$ 當作 1 kg；@2 除以溫度升幅；@3 把密度當作 1.03 kg m$^{-3}$。' % sci(_Q),
    r'$m=1030\times1.0=1030$ kg; $Q=1030\times3900\times0.50=%s$ J. @1 takes 1.0 m$^3$ as 1 kg; @2 divides by the temperature rise; @3 takes the density as 1.03 kg m$^{-3}$.' % sci(_Q)))

# H12 中：求 c
_c = 1500 / (0.30 * 5)
Q.append(mc(2,
    r'300 g 某固體吸收 1.5 kJ 能量後溫度上升了 5.0 °C。固體的比熱容量是多少？',
    r'A 300 g solid absorbs 1.5 kJ of energy and its temperature rises by 5.0 °C. What is the specific heat capacity of the solid?',
    g(_c) + ' ' + UC, [g(1.5 / (0.30 * 5)) + ' ' + UC, g(1500 / (300 * 5), 2) + ' ' + UC, g(1500 / 5) + ' ' + UC],
    r'$c=\dfrac{1500}{0.30\times5.0}=%s$ ' % g(_c) + UC + '。@1 沒有把 kJ 換成 J；@2 沒有把 g 換成 kg；@3 漏了質量（這是熱容量）。',
    r'$c=\dfrac{1500}{0.30\times5.0}=%s$ ' % g(_c) + UC + '. @1 does not convert kJ into J; @2 does not convert g into kg; @3 leaves out the mass (this is the heat capacity).'))

# H13 中：熱水爐加熱時間（J 及功率）
_Q = 150 * CW * 30
_t = _Q / 3000 / 60
Q.append(mc(2,
    r'一個 3.0 kW 的熱水爐把 150 kg 水由 15 °C 加熱至 45 °C。假設沒有熱散失，需時多久？' + CWZ,
    r'A 3.0 kW water heater heats 150 kg of water from 15 °C to 45 °C. Assuming no heat loss, how long does it take?' + CWE,
    g(_t) + ' min', [g(150 * CW * 45 / 3000 / 60) + ' min', g(_Q / 3000, 2) + ' min', S(_Q / 3.0 / 60) + ' min'],
    r'$Q=150\times4200\times30=%s$ J；$t=\dfrac{Q}{P}=\dfrac{%s}{3000}=%s$ s $=%s$ min。@1 用末溫 45 °C 作溫度升幅；@2 是以秒計的數值，沒有換成 min；@3 沒有把 3.0 kW 換成 3000 W。' % (sci(_Q), sci(_Q), g(_Q / 3000, 2), g(_t)),
    r'$Q=150\times4200\times30=%s$ J; $t=\dfrac{Q}{P}=\dfrac{%s}{3000}=%s$ s $=%s$ min. @1 uses the final temperature 45 °C as the rise; @2 is the value in seconds, not converted into min; @3 does not convert 3.0 kW into 3000 W.' % (sci(_Q), sci(_Q), g(_Q / 3000, 2), g(_t))))

# H14 中：求質量
_m = 12600 / (CW * 15)
Q.append(mc(2,
    r'某份水吸收 12.6 kJ 能量後溫度上升了 15 °C。水的質量是多少？' + CWZ,
    r'A quantity of water absorbs 12.6 kJ of energy and its temperature rises by 15 °C. What is the mass of the water?' + CWE,
    g(_m, 2) + ' kg', [g(12.6 / (CW * 15), 2) + ' kg', g(_m * 15 * 15, 2) + ' kg', g(CW * 15 / 12600, 2) + ' kg'],
    r'$m=\dfrac{Q}{c\Delta\theta}=\dfrac{12600}{4200\times15}=%s$ kg。@1 沒有把 kJ 換成 J；@2 乘了 15 而不是除；@3 把式子倒轉。' % g(_m, 2),
    r'$m=\dfrac{Q}{c\Delta\theta}=\dfrac{12600}{4200\times15}=%s$ kg. @1 does not convert kJ into J; @2 multiplies by 15 instead of dividing; @3 inverts the expression.' % g(_m, 2)))

# H15 難：相同熱容量
_m = 0.30 * 900 / 385
Q.append(mc(3,
    r'一塊 0.30 kg 的鋁塊與一塊銅塊的熱容量相同。銅塊的質量是多少？（鋁的比熱容量 = 900 ' + UC + '，銅的比熱容量 = 385 ' + UC + '）',
    r'A 0.30 kg aluminium block and a copper block have the same heat capacity. What is the mass of the copper block? (Specific heat capacity of aluminium = 900 ' + UC + ', specific heat capacity of copper = 385 ' + UC + '.)',
    g(_m) + ' kg', [g(0.30 * 385 / 900) + ' kg', '0.300 kg', g(900 / 385) + ' kg'],
    r'$m_\text{銅}c_\text{銅}=m_\text{鋁}c_\text{鋁}$：$m=\dfrac{0.30\times900}{385}=%s$ kg。@1 把比例倒轉；@2 以為質量相同熱容量便相同；@3 漏了鋁的質量。' % g(_m),
    r'$m_\text{Cu}c_\text{Cu}=m_\text{Al}c_\text{Al}$: $m=\dfrac{0.30\times900}{385}=%s$ kg. @1 inverts the ratio; @2 assumes equal masses give equal heat capacities; @3 leaves out the mass of aluminium.' % g(_m)))

# H16 難：放熱後的末溫
_dt = 5400 / (0.60 * 450)
Q.append(mc(3,
    r'一塊 0.60 kg、80 °C 的鐵塊放出 5.4 kJ 熱。鐵塊的末溫是多少？（鐵的比熱容量 = 450 ' + UC + '）',
    r'A 0.60 kg iron block at 80 °C gives out 5.4 kJ of heat. What is its final temperature? (Specific heat capacity of iron = 450 ' + UC + '.)',
    g(80 - _dt, 2) + ' °C', [g(_dt, 2) + ' °C', g(80 + _dt, 3) + ' °C', g(80 - 5400 / 450, 2) + ' °C'],
    r'$\Delta\theta=\dfrac{5400}{0.60\times450}=%s$ °C；放熱令溫度下降，末溫 $=80-%s=%s$ °C。@1 只是溫度改變；@2 把下降當作上升；@3 漏了質量。' % (g(_dt, 2), g(_dt, 2), g(80 - _dt, 2)),
    r'$\Delta\theta=\dfrac{5400}{0.60\times450}=%s$ °C; giving out heat lowers the temperature, so the final temperature $=80-%s=%s$ °C. @1 is only the change; @2 treats the drop as a rise; @3 leaves out the mass.' % (g(_dt, 2), g(_dt, 2), g(80 - _dt, 2))))

# H17 難：比例推算
Q.append(mc(3,
    r'物質 X 吸收能量 $E$ 後溫度上升 12 °C。相同質量的物質 Y 的比熱容量是 X 的 1.5 倍。若 Y 吸收能量 $2E$，它的溫度會上升多少？',
    r'Substance X rises in temperature by 12 °C after absorbing energy $E$. The same mass of substance Y has a specific heat capacity 1.5 times that of X. If Y absorbs energy $2E$, by how much does its temperature rise?',
    '16 °C', ['36 °C', '24 °C', '9.0 °C'],
    r'$\Delta\theta\propto\dfrac{Q}{c}$：$\Delta\theta_Y=12\times\dfrac{2}{1.5}=16$ °C。@1 把 1.5 乘了而不是除；@2 只考慮能量加倍（$12\times2$），忘了 Y 的比熱容量較大；@3 把能量比放錯位置（$12\times\dfrac{1.5}{2}$）。',
    r'$\Delta\theta\propto\dfrac{Q}{c}$: $\Delta\theta_Y=12\times\dfrac{2}{1.5}=16$ °C. @1 multiplies by 1.5 instead of dividing; @2 considers only the doubled energy ($12\times2$) and forgets that Y has a larger specific heat capacity; @3 puts the ratios the wrong way ($12\times\dfrac{1.5}{2}$).'))

# =====================================================================
# 課題 shc —— SQ 10
# =====================================================================

# HS1 易：數據表
_rowsA = [('物質', '水', '酒精', '橄欖油', '水銀'), ('$c$ / ' + UC, '4200', '2400', '1970', '140')]
_rowsAe = [('substance', 'water', 'alcohol', 'olive oil', 'mercury'), ('$c$ / ' + UC, '4200', '2400', '1970', '140')]
_Q = 0.50 * 2400 * 20
Q.append(sq(1,
    r'下表列出一些液體的比熱容量。',
    r'The table lists the specific heat capacities of some liquids.',
    [P(1, 2, r'把質量相同的四種液體分別放在相同的電熱器上加熱，哪一種液體的溫度上升得最快？', r'Equal masses of the four liquids are heated by identical heaters. Which liquid has the fastest temperature rise?',
       r'水銀（比熱容量最小）\quad 1', r'Mercury (smallest specific heat capacity) \quad 1', '1'),
     P(2, 2, r'計算把 0.50 kg 酒精升溫 20 °C 所需的能量。', r'Calculate the energy needed to raise the temperature of 0.50 kg of alcohol by 20 °C.',
       r'$Q=0.50\times2400\times20$ \quad 1M\\$=%s$ J \quad 1A' % g(_Q), r'$Q=0.50\times2400\times20$ \quad 1M\\$=%s$ J \quad 1A' % g(_Q), '1M+1A')],
    zh_after=tab(_rowsA, '|l|c|c|c|c|'), en_after=tab(_rowsAe, '|l|c|c|c|c|')))

# HS2 易：煎鑊
_Qi = 1.2 * 450 * 155
_Qa = 1.2 * 900 * 155
Q.append(sq(1,
    r'一個 1.2 kg 的鐵鑊放在爐上，由 25 °C 加熱至 180 °C。（鐵的比熱容量 = 450 ' + UC + '，鋁的比熱容量 = 900 ' + UC + '）',
    r'A 1.2 kg iron wok on a stove is heated from 25 °C to 180 °C. (Specific heat capacity of iron = 450 ' + UC + ', specific heat capacity of aluminium = 900 ' + UC + '.)',
    [P(2, 2, r'計算鐵鑊吸收的能量。', r'Calculate the energy absorbed by the iron wok.',
       r'$Q=1.2\times450\times(180-25)$ \quad 1M\\$=%s$ J \quad 1A' % g(_Qi), r'$Q=1.2\times450\times(180-25)$ \quad 1M\\$=%s$ J \quad 1A' % g(_Qi), '1M+1A'),
     P(1, 2, r'若改用質量相同的鋁鑊，需要多少能量？', r'How much energy is needed if an aluminium wok of the same mass is used instead?',
       r'$1.2\times900\times155=%s$ J \quad 1A' % g(_Qa), r'$1.2\times900\times155=%s$ J \quad 1A' % g(_Qa), '1A'),
     P(2, 3, r'用同一個爐加熱，哪一個鑊較快到達 180 °C？解釋你的答案。', r'Using the same stove, which wok reaches 180 °C sooner? Explain your answer.',
       r'鐵鑊 \quad 1\\鐵鑊所需的能量只是鋁鑊的一半，爐供給能量的速率相同 \quad 1', r'The iron wok \quad 1\\It needs only half the energy of the aluminium wok, and the stove supplies energy at the same rate \quad 1', '1+1')]))

# HS3 中：泳池
_Q = 2.5e5 * CW * 1.5
_t = _Q / 60e3 / 3600
Q.append(sq(2,
    r'一個室內泳池盛有 $2.5\times10^5$ kg 水。水溫要由 25.0 °C 提高至 26.5 °C。' + CWZ,
    r'An indoor swimming pool contains $2.5\times10^5$ kg of water. The water temperature is to be raised from 25.0 °C to 26.5 °C.' + CWE,
    [P(2, 2, r'計算水需要吸收的能量。', r'Calculate the energy the water needs to absorb.',
       r'$Q=2.5\times10^5\times4200\times1.5$ \quad 1M\\$=%s$ J \quad 1A' % sci(_Q), r'$Q=2.5\times10^5\times4200\times1.5$ \quad 1M\\$=%s$ J \quad 1A' % sci(_Q), '1M+1A'),
     P(2, 3, r'泳池的加熱器以 60 kW 的速率把能量供給水。假設沒有熱散失，需時多少小時？', r'The pool heater supplies energy to the water at 60 kW. Assuming no heat loss, how many hours does it take?',
       r'$t=\dfrac{%s}{60\times10^3}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sci(_Q), sci(_Q / 60e3), g(_t)), r'$t=\dfrac{%s}{60\times10^3}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sci(_Q), sci(_Q / 60e3), g(_t)), '1M+1A')]))

# HS4 中：能量–溫度升幅數據
_rows4 = [('$E$ / kJ', '0', '4.5', '9.0', '13.5'), (r'$\Delta\theta$ / °C', '0', '10', '20', '30')]
Q.append(sq(2,
    r'一名學生加熱一塊 0.50 kg 的金屬塊，量度它吸收的能量 $E$ 及溫度升幅 $\Delta\theta$，結果如下表。假設沒有熱散失。',
    r'A student heats a 0.50 kg metal block and measures the energy absorbed $E$ and the temperature rise $\Delta\theta$, as shown in the table. Assume no heat loss.',
    [P(2, 2, r'求金屬塊的熱容量。', r'Find the heat capacity of the block.',
       r'$C=\dfrac{13500}{30}$ \quad 1M\\$=450$ ' + UH + r' \quad 1A', r'$C=\dfrac{13500}{30}$ \quad 1M\\$=450$ ' + UH + r' \quad 1A', '1M+1A'),
     P(1, 2, r'求金屬的比熱容量。', r'Find the specific heat capacity of the metal.',
       r'$c=\dfrac{450}{0.50}=900$ ' + UC + r' \quad 1A', r'$c=\dfrac{450}{0.50}=900$ ' + UC + r' \quad 1A', '1A'),
     P(1, 2, r'若用同一種金屬造成 1.5 kg 的金屬塊，使它升溫 10 °C 需要多少能量？', r'How much energy is needed to raise a 1.5 kg block of the same metal by 10 °C?',
       r'$1.5\times900\times10=13500$ J \quad 1A', r'$1.5\times900\times10=13500$ J \quad 1A', '1A')],
    zh_after=tab(_rows4, '|c|c|c|c|c|'), en_after=tab(_rows4, '|c|c|c|c|c|')))

# HS5 中：冷卻劑
_C5 = 6 * 3600
_dt5 = 30e3 * 10 / _C5
Q.append(sq(2,
    r'一部汽車引擎的冷卻系統盛有 6.0 kg 冷卻劑，冷卻劑的比熱容量是 3600 ' + UC + '。',
    r'The cooling system of a car engine contains 6.0 kg of coolant of specific heat capacity 3600 ' + UC + '.',
    [P(1, 1, r'求冷卻劑的熱容量。', r'Find the heat capacity of the coolant.',
       r'$C=6.0\times3600=%s$ %s \quad 1A' % (g(_C5), UH), r'$C=6.0\times3600=%s$ %s \quad 1A' % (g(_C5), UH), '1A'),
     P(2, 3, r'引擎以 30 kW 的速率把熱傳給冷卻劑。若散熱器失靈（冷卻劑不能散熱），10 s 內冷卻劑的溫度上升多少？', r'The engine transfers heat to the coolant at 30 kW. If the radiator fails (the coolant cannot lose heat), by how much does the coolant temperature rise in 10 s?',
       r'$\Delta\theta=\dfrac{30\times10^3\times10}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (g(_C5), g(_dt5)), r'$\Delta\theta=\dfrac{30\times10^3\times10}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (g(_C5), g(_dt5)), '1M+1A'),
     P(2, 3, r'解釋為何冷卻劑主要成分是水。', r'Explain why the coolant is mainly water.',
       r'水的比熱容量很大 \quad 1\\吸收大量的熱而溫度上升不多（每 kg 可帶走較多熱）\quad 1', r'Water has a high specific heat capacity \quad 1\\It absorbs a lot of heat with only a small temperature rise (each kg carries away more heat) \quad 1', '1+1')]))

# HS6 中：焦耳計實驗（有圖）
_c6 = 28800 / (0.40 * 30)
Q.append(sq(2,
    r'一名學生用下圖的裝置量度某液體的比熱容量。燒杯內有 0.40 kg 液體，加熱前焦耳計讀數是 0.0 kJ，液體溫度是 20 °C；加熱一段時間後，焦耳計讀數是 28.8 kJ，液體溫度是 50 °C。',
    r'A student uses the set-up shown to measure the specific heat capacity of a liquid. The beaker contains 0.40 kg of the liquid. Before heating, the joulemeter reading is 0.0 kJ and the liquid is at 20 °C; after heating for some time, the joulemeter reading is 28.8 kJ and the liquid is at 50 °C.',
    [P(2, 3, r'計算液體的比熱容量。', r'Calculate the specific heat capacity of the liquid.',
       r'$c=\dfrac{28800}{0.40\times(50-20)}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c6), UC), r'$c=\dfrac{28800}{0.40\times(50-20)}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c6), UC), '1M+1A'),
     P(1, 2, r'為何加熱期間要不斷攪拌液體？', r'Why should the liquid be stirred during heating?',
       r'令液體各部分溫度均勻，溫度計讀數代表整體溫度 \quad 1', r'To make the temperature uniform so that the thermometer reading represents the whole liquid \quad 1', '1'),
     P(2, 3, r'液體比熱容量的真正數值比 (a) 的答案大還是小？解釋你的答案。', r'Is the true specific heat capacity of the liquid larger or smaller than the answer to (a)? Explain your answer.',
       r'較小 \quad 1\\有熱散失（及燒杯吸熱），液體實際吸收的能量少於 28.8 kJ，所以 (a) 的答案偏大 \quad 1',
       r'Smaller \quad 1\\Heat is lost (and the beaker absorbs some), so the liquid absorbs less than 28.8 kJ and the answer to (a) is too large \quad 1', '1+1')],
    fig_zh=fig_beaker('zh', '液體', jm=True), fig_en=fig_beaker('en', 'liquid', jm=True)))

# HS7 中：熱石按摩
_Qs = 0.80 * 840 * 18
_Qw = 0.80 * CW * 18
Q.append(sq(2,
    r'按摩用的玄武岩石塊質量是 0.80 kg，加熱後放在皮膚上，由 55 °C 冷卻至 37 °C。（玄武岩的比熱容量 = 840 ' + UC + '）' + CWZ,
    r'A basalt massage stone of mass 0.80 kg is heated and placed on the skin, cooling from 55 °C to 37 °C. (Specific heat capacity of basalt = 840 ' + UC + '.)' + CWE,
    [P(2, 2, r'計算石塊放出的熱。', r'Calculate the heat given out by the stone.',
       r'$Q=0.80\times840\times(55-37)$ \quad 1M\\$=%s$ J \quad 1A' % g(_Qs), r'$Q=0.80\times840\times(55-37)$ \quad 1M\\$=%s$ J \quad 1A' % g(_Qs), '1M+1A'),
     P(2, 3, r'若改用 0.80 kg 水的暖水袋，同樣由 55 °C 冷卻至 37 °C，放出的熱是石塊的多少倍？這說明了甚麼？', r'If a hot-water bag containing 0.80 kg of water cools from 55 °C to 37 °C instead, how many times the heat of the stone does it give out? What does this show?',
       r'$\dfrac{4200}{840}=5$ 倍（%s J）\quad 1A\\水的比熱容量較大，相同質量和溫度改變時放出較多熱，保暖較持久 \quad 1' % g(_Qw),
       r'$\dfrac{4200}{840}=5$ times (%s J) \quad 1A\\Water has a larger specific heat capacity, so for the same mass and temperature change it gives out more heat and keeps warm longer \quad 1' % g(_Qw), '1A+1')]))

# HS8 難：兩物料儲熱
_cX = 9000 / (0.40 * 25)
_cY = 9000 / (0.60 * 10)
Q.append(sq(3,
    r'物料 X（0.40 kg）和物料 Y（0.60 kg）各吸收 9.0 kJ 能量，X 的溫度上升 25 °C，Y 的溫度上升 10 °C。',
    r'Material X (0.40 kg) and material Y (0.60 kg) each absorb 9.0 kJ of energy. The temperature of X rises by 25 °C and that of Y by 10 °C.',
    [P(3, 4, r'計算 X 和 Y 的比熱容量。', r'Calculate the specific heat capacities of X and Y.',
       r'$c=\dfrac{Q}{m\Delta\theta}$ \quad 1M\\$c_X=\dfrac{9000}{0.40\times25}=%s$ %s \quad 1A\\$c_Y=\dfrac{9000}{0.60\times10}=%s$ %s \quad 1A' % (g(_cX), UC, g(_cY), UC),
       r'$c=\dfrac{Q}{m\Delta\theta}$ \quad 1M\\$c_X=\dfrac{9000}{0.40\times25}=%s$ %s \quad 1A\\$c_Y=\dfrac{9000}{0.60\times10}=%s$ %s \quad 1A' % (g(_cX), UC, g(_cY), UC), '1M+2A'),
     P(1, 2, r'若 1.0 kg X 和 1.0 kg Y 吸收相同的能量，溫度升幅之比 $\Delta\theta_X:\Delta\theta_Y$ 是多少？', r'If 1.0 kg of X and 1.0 kg of Y absorb the same energy, what is the ratio of temperature rises $\Delta\theta_X:\Delta\theta_Y$?',
       r'$\Delta\theta\propto\dfrac{1}{c}$：$%s:%s=5:3$ \quad 1A' % (g(_cY), g(_cX)), r'$\Delta\theta\propto\dfrac{1}{c}$: $%s:%s=5:3$ \quad 1A' % (g(_cY), g(_cX)), '1A'),
     P(1, 2, r'哪一種物料較適合用來製造暖手墊的儲熱部分？', r'Which material is more suitable for the heat-storing part of a hand warmer?',
       r'Y，比熱容量較大，冷卻相同溫度時放出較多熱 \quad 1', r'Y, it has the larger specific heat capacity and gives out more heat when cooling by the same amount \quad 1', '1')]))
assert abs(_cY / _cX - 5 / 3) < 1e-9

# HS9 難：單位換算（牛奶）
_m9 = 750 * 1.03 / 1000
_Q9 = _m9 * 3900 * 56
Q.append(sq(3,
    r'把 750 cm$^3$ 牛奶由 4 °C 加熱至 60 °C。牛奶的密度是 1.03 g cm$^{-3}$，比熱容量是 3.9 J g$^{-1}$ °C$^{-1}$。',
    r'750 cm$^3$ of milk is heated from 4 °C to 60 °C. The density of milk is 1.03 g cm$^{-3}$ and its specific heat capacity is 3.9 J g$^{-1}$ °C$^{-1}$.',
    [P(1, 1, r'把比熱容量換成以 ' + UC + ' 為單位。', r'Convert the specific heat capacity into ' + UC + '.',
       r'$3.9\times1000=3900$ ' + UC + r' \quad 1A', r'$3.9\times1000=3900$ ' + UC + r' \quad 1A', '1A'),
     P(1, 2, r'求牛奶的質量（以 kg 為單位）。', r'Find the mass of the milk in kg.',
       r'$750\times1.03=772.5$ g $=%s$ kg \quad 1A' % g(_m9, 4), r'$750\times1.03=772.5$ g $=%s$ kg \quad 1A' % g(_m9, 4), '1A'),
     P(2, 3, r'計算牛奶吸收的能量。', r'Calculate the energy absorbed by the milk.',
       r'$Q=%s\times3900\times(60-4)$ \quad 1M\\$=%s$ J \quad 1A' % (g(_m9, 4), S(_Q9)), r'$Q=%s\times3900\times(60-4)$ \quad 1M\\$=%s$ J \quad 1A' % (g(_m9, 4), S(_Q9)), '1M+1A')]))
Q[-1]['parts'][2]['ms_zh'] = r'$Q=%s\times3900\times(60-4)$ \quad 1M\\$=%s$ J \quad 1A' % (g(_m9, 4), sci(_Q9))
Q[-1]['parts'][2]['ms_en'] = r'$Q=%s\times3900\times(60-4)$ \quad 1M\\$=%s$ J \quad 1A' % (g(_m9, 4), sci(_Q9))

# HS10 易：三個物體比較
_rows10 = [('物體', '質量 / kg', '$c$ / ' + UC, '溫度升幅 / °C'),
           ('P', '0.20', '4200', '15'), ('Q', '1.5', '450', '20'), ('R', '0.80', '900', '15')]
_rows10e = [('object', 'mass / kg', '$c$ / ' + UC, 'temperature rise / °C'),
            ('P', '0.20', '4200', '15'), ('Q', '1.5', '450', '20'), ('R', '0.80', '900', '15')]
_qs = [0.2 * CW * 15, 1.5 * 450 * 20, 0.8 * 900 * 15]
Q.append(sq(1,
    r'下表列出三個物體 P、Q、R 的資料。',
    r'The table gives data for three objects P, Q and R.',
    [P(3, 4, r'計算每個物體吸收的能量。', r'Calculate the energy absorbed by each object.',
       r'P：$0.20\times4200\times15=%s$ J \quad 1A\\Q：$1.5\times450\times20=%s$ J \quad 1A\\R：$0.80\times900\times15=%s$ J \quad 1A' % tuple(g(x) for x in _qs),
       r'P: $0.20\times4200\times15=%s$ J \quad 1A\\Q: $1.5\times450\times20=%s$ J \quad 1A\\R: $0.80\times900\times15=%s$ J \quad 1A' % tuple(g(x) for x in _qs), '3A'),
     P(1, 1, r'哪一個物體的熱容量最大？', r'Which object has the largest heat capacity?',
       r'P（$0.20\times4200=840$ %s，大於 Q 的 675 及 R 的 720）\quad 1' % UH, r'P ($0.20\times4200=840$ %s, more than 675 for Q and 720 for R) \quad 1' % UH, '1')],
    zh_after=tab(_rows10, '|c|c|c|c|'), en_after=tab(_rows10e, '|c|c|c|c|')))
assert max([0.2 * CW, 1.5 * 450, 0.8 * 900]) == 0.2 * CW

# =====================================================================
# 課題 shc —— S 7
# =====================================================================
_Q = 3.0 * 880 * 12
Q.append(s(1, 2, 2,
    r'一塊 3.0 kg 的混凝土板由 18 °C 升溫至 30 °C。求它吸收的能量。（混凝土的比熱容量 = 880 ' + UC + '）',
    r'A 3.0 kg concrete slab warms from 18 °C to 30 °C. Find the energy it absorbs. (Specific heat capacity of concrete = 880 ' + UC + '.)',
    r'$Q=3.0\times880\times(30-18)$ \quad 1M\\$=%s$ J \quad 1A' % g(_Q), r'$Q=3.0\times880\times(30-18)$ \quad 1M\\$=%s$ J \quad 1A' % g(_Q)))

Q.append(s(1, 2, 2,
    r'600 g 乙醇吸收了 7.2 kJ 能量。求乙醇的溫度升幅。（乙醇的比熱容量 = 2400 ' + UC + '）',
    r'600 g of ethanol absorbs 7.2 kJ of energy. Find its temperature rise. (Specific heat capacity of ethanol = 2400 ' + UC + '.)',
    r'$\Delta\theta=\dfrac{7200}{0.60\times2400}$ \quad 1M\\$=%s$ °C \quad 1A' % g(7200 / (0.6 * 2400), 2), r'$\Delta\theta=\dfrac{7200}{0.60\times2400}$ \quad 1M\\$=%s$ °C \quad 1A' % g(7200 / (0.6 * 2400), 2)))

_c = 4000 / (0.25 * 40)
Q.append(s(2, 2, 3,
    r'一塊 250 g 的金屬吸收 4.0 kJ 能量後，溫度由 20 °C 升至 60 °C。求金屬的比熱容量。',
    r'A 250 g piece of metal absorbs 4.0 kJ of energy and its temperature rises from 20 °C to 60 °C. Find the specific heat capacity of the metal.',
    r'$c=\dfrac{4000}{0.25\times(60-20)}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c), UC), r'$c=\dfrac{4000}{0.25\times(60-20)}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(_c), UC)))

_Q = 1.6 * CW * 80 / 1000
Q.append(s(2, 2, 3,
    r'一個水壺盛有 1.6 L 水（1 L 水的質量是 1 kg），把水由 20 °C 加熱至 100 °C。水吸收了多少能量？以 kJ 為單位。' + CWZ,
    r'A kettle contains 1.6 L of water (1 L of water has a mass of 1 kg). The water is heated from 20 °C to 100 °C. How much energy does it absorb, in kJ?' + CWE,
    r'$Q=1.6\times4200\times80$ J \quad 1M\\$=%s$ kJ \quad 1A' % g(_Q), r'$Q=1.6\times4200\times80$ J \quad 1M\\$=%s$ kJ \quad 1A' % g(_Q)))

_dt = 6 * CW / 385
Q.append(s(2, 2, 3,
    r'某能量可令 0.50 kg 水的溫度上升 6.0 °C。同一能量可令 0.50 kg 銅的溫度上升多少？（銅的比熱容量 = 385 ' + UC + '）' + CWZ,
    r'A certain amount of energy raises the temperature of 0.50 kg of water by 6.0 °C. By how much would the same energy raise the temperature of 0.50 kg of copper? (Specific heat capacity of copper = 385 ' + UC + '.)' + CWE,
    r'$m$ 相同，$\Delta\theta\propto\dfrac{1}{c}$：$\Delta\theta=6.0\times\dfrac{4200}{385}$ \quad 1M\\$=%s$ °C \quad 1A' % g(_dt),
    r'Same $m$, $\Delta\theta\propto\dfrac{1}{c}$: $\Delta\theta=6.0\times\dfrac{4200}{385}$ \quad 1M\\$=%s$ °C \quad 1A' % g(_dt)))

_dt = 49400 / (2.0 * 380)
Q.append(s(2, 3, 3,
    r'一塊 2.0 kg、95 °C 的黃銅塊冷卻時放出 49.4 kJ 熱。求黃銅塊的末溫。（黃銅的比熱容量 = 380 ' + UC + '）',
    r'A 2.0 kg brass block at 95 °C gives out 49.4 kJ of heat as it cools. Find its final temperature. (Specific heat capacity of brass = 380 ' + UC + '.)',
    r'$\Delta\theta=\dfrac{49400}{2.0\times380}$ \quad 1M\\$=%s$ °C \quad 1A\\末溫 $=95-%s=%s$ °C \quad 1A' % (g(_dt, 2), g(_dt, 2), g(95 - _dt, 2)),
    r'$\Delta\theta=\dfrac{49400}{2.0\times380}$ \quad 1M\\$=%s$ °C \quad 1A\\Final temperature $=95-%s=%s$ °C \quad 1A' % (g(_dt, 2), g(_dt, 2), g(95 - _dt, 2))))

_Qp, _Qw = 0.50 * 900 * 60, 1.0 * CW * 60
_f = _Qp / (_Qp + _Qw) * 100
Q.append(s(3, 3, 4,
    r'一個 0.50 kg 的鋁鍋盛有 1.0 kg 水，鍋和水一起由 20 °C 加熱至 80 °C。在供給鍋和水的總能量中，有多少百分比用來加熱鋁鍋？（鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
    r'A 0.50 kg aluminium pan contains 1.0 kg of water. The pan and water are heated together from 20 °C to 80 °C. What percentage of the total energy given to the pan and water is used to heat the pan? (Specific heat capacity of aluminium = 900 ' + UC + '.)' + CWE,
    r'鍋：$0.50\times900\times60=%s$ J；水：$1.0\times4200\times60=%s$ J \quad 1M\\百分比 $=\dfrac{%s}{%s+%s}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % (g(_Qp), g(_Qw), g(_Qp), g(_Qp), g(_Qw), g(_f)),
    r'Pan: $0.50\times900\times60=%s$ J; water: $1.0\times4200\times60=%s$ J \quad 1M\\Percentage $=\dfrac{%s}{%s+%s}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % (g(_Qp), g(_Qw), g(_Qp), g(_Qp), g(_Qw), g(_f))))


# ================= 自我檢查 =================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
            assert q['answer'] in 'ABCD'
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    from collections import Counter
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('graph', 'MC'): 33, ('graph', 'SQ'): 20, ('graph', 'S'): 13,
                             ('shc', 'MC'): 17, ('shc', 'SQ'): 10, ('shc', 'S'): 7}), kinds
    d = Counter(q['diff'] for q in Q)
    n = len(Q)
    assert 0.2 <= d[1] / n <= 0.4 and 0.4 <= d[2] / n <= 0.6 and 0.1 <= d[3] / n <= 0.3, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 4, a
    return d, a


_selfcheck()
