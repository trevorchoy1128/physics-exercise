# A2 新題 批次 A2-b3：輻射（rad）及傳熱率與能量計算（rate）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math, random
from figlib import thermometer, bulb

TOPICS = {'rad': {'zh': '輻射', 'en': 'Radiation'},
          'rate': {'zh': '傳熱率與能量計算', 'en': 'Rate of energy transfer'}}


# ================= 數字格式 =================
def g(x, sf=3):
    """有效數字（保留尾 0，不用科學記數法）。"""
    if x == 0:
        return '0'
    e = math.floor(math.log10(abs(x)))
    d = sf - 1 - e
    v = round(x + (1e-9 if x > 0 else -1e-9) * 10 ** e, d)
    if v != 0 and math.floor(math.log10(abs(v))) != e:
        e += 1; d -= 1; v = round(x, d)
    return ('%.*f' % (d, v)) if d > 0 else '%d' % round(v)


def sci(x, sf=3):
    e = math.floor(math.log10(abs(x)))
    m = round(x / 10 ** e + 1e-12, sf - 1)
    if abs(m) >= 10:
        m /= 10; e += 1
    return ('%.*f' % (sf - 1, m)) + r'\times10^{%d}' % e


def S(x, sf=3):
    """$...$ 科學記數。"""
    return '$' + sci(x, sf) + '$'


# ================= 圖 =================
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'

W = {'zh': {'black': '啞黑色', 'silver': '光亮銀色', 'white': '啞白色', 'sblack': '光亮黑色', 'lamp': '紅外線燈',
            'mat': '隔熱墊', 'det': '紅外線探測器', 'meter': '電錶', 'water': '熱水', 'cube': '萊斯利立方體（俯視圖）',
            'heater': '電暖爐', 'time': '時間 / min', 'temp': '溫度 / °C', 'vac': '真空', 'pump': '接真空泵',
            'wall': '容器壁', 'thread': '絕緣線', 'bulbB': '塗黑的玻璃泡', 'bulbO': '普通玻璃泡', 'room': '室溫',
            'cold': '冷水', 'bench': '木桌', 'sun': '陽光', 'cloth_b': '黑布', 'cloth_w': '白布'},
     'en': {'black': 'matt black', 'silver': 'shiny silver', 'white': 'matt white', 'sblack': 'shiny black', 'lamp': 'infrared lamp',
            'mat': 'insulating mat', 'det': 'infrared detector', 'meter': 'meter', 'water': 'hot water', 'cube': 'Leslie cube (top view)',
            'heater': 'electric heater', 'time': 'time / min', 'temp': 'temperature / °C', 'vac': 'vacuum', 'pump': 'to vacuum pump',
            'wall': 'wall of container', 'thread': 'insulating thread', 'bulbB': 'blackened bulb', 'bulbO': 'ordinary bulb', 'room': 'room temperature',
            'cold': 'cold water', 'bench': 'wooden bench', 'sun': 'sunlight', 'cloth_b': 'black cloth', 'cloth_w': 'white cloth'}}


def T(body):
    return PIC + body + END


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def can(x, y, surf, lab, L, w=1.3, h=1.7, therm=True, lidded=True, level=0.5, sub=True, ylab=None):
    """側視金屬罐，罐底中心 (x,y)。surf: black/silver/white/sblack。溫度計穿過蓋插入水中。"""
    s = ''
    if therm:
        s += thermometer(x, y + 0.45, length=h + 0.75, level=level)
    if surf == 'black':
        s += r'\draw[line width=0.8pt,fill=black!75] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w / 2, y, x + w / 2, y + h)
    elif surf == 'sblack':
        s += r'\draw[line width=0.8pt,fill=black!75] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w / 2, y, x + w / 2, y + h)
        for k in (0.22, 0.34):
            s += r'\draw[white,line width=1pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - w / 2 + k, y + 0.25, x - w / 2 + k + 0.25, y + h - 0.25)
    elif surf == 'white':
        s += r'\draw[line width=0.8pt,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w / 2, y, x + w / 2, y + h)
        s += r'\fill[pattern=dots,pattern color=gray!60] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w / 2 + 0.03, y + 0.03, x + w / 2 - 0.03, y + h - 0.03)
    else:
        s += r'\draw[line width=0.8pt,fill=gray!8] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w / 2, y, x + w / 2, y + h)
        for k in (0.2, 0.32, 0.9):
            s += r'\draw[gray,line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - w / 2 + k, y + 0.3, x - w / 2 + k + 0.22, y + h - 0.3)
    if lidded:
        s += r'\draw[line width=1.2pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - w / 2 - 0.08, y + h + 0.03, x + w / 2 + 0.08, y + h + 0.03)
    yl = y - 0.05 if ylab is None else ylab
    if sub:
        s += r'\node[below,align=center,inner sep=2pt] at (%.3f,%.3f) {%s\\(%s)};' % (x, yl, lab, W[L][surf])
    else:
        s += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, yl, lab)
    return s


def fig_lamp_cans(L, s1='black', s2='silver', l1='X', l2='Y'):
    b = can(0, 0, s1, l1, L) + can(4.2, 0, s2, l2, L)
    b += bulb(2.1, 1.45, scale=1.1, rays=True)
    b += r'\draw[line width=0.8pt,fill=gray!30] (1.85,0) rectangle (2.35,0.08);'
    b += r'\draw[line width=1.4pt] (2.1,0.08) -- (2.1,%.3f);' % (1.45 - 0.97 * 1.1)
    b += r'\node[above,inner sep=3pt] at (2.1,2.25) {%s};' % W[L]['lamp']
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.65,0.3) -- (2.06,0.3) node[midway,above,inner sep=1pt] {$d$};'
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (2.14,0.3) -- (3.55,0.3) node[midway,above,inner sep=1pt] {$d$};'
    b += r'\draw[line width=0.8pt] (-1.2,0) -- (5.4,0);'
    return T(b)


def fig_cans_mat(L, items):
    """items: [(surf, label, level)]，罐放在隔熱墊上冷卻。"""
    b = ''
    n = len(items)
    for i, (sf_, lab, lv) in enumerate(items):
        b += can(2.3 * i, 0.15, sf_, lab, L, level=lv, ylab=-0.05)
    x0, x1 = -1.0, 2.3 * (n - 1) + 1.0
    b += r'\draw[line width=0.6pt,fill=gray!25] (%.3f,0) rectangle (%.3f,0.15);' % (x0, x1)
    b += r'\draw[gray] (%.3f,0.08) -- (%.3f,-0.25) node[right,black,inner sep=1pt] {%s};' % (x1 - 0.1, x1 + 0.2, W[L]['mat'])
    return T(b)


def fig_leslie(L, faces, det_face=0, d=True):
    """萊斯利立方體俯視圖。faces: 四個面的標籤（下、右、上、左）。探測器在第 det_face 面外（只支援右面 1）。"""
    b = r'\draw[line width=1pt,fill=gray!12] (0,0) rectangle (2,2);'
    b += r'\node[align=center,font=\footnotesize] at (1,1) {%s};' % W[L]['water']
    pos = [((1, -0.05), 'below'), ((2.05, 1), 'right'), ((1, 2.05), 'above'), ((-0.05, 1), 'left')]
    for i, f in enumerate(faces):
        if i == 1:
            continue
        (px, py), an = pos[i]
        b += r'\node[%s,inner sep=2pt] at (%.2f,%.2f) {%s};' % (an, px, py, f)
    b += r'\node[right,inner sep=2pt] at (2.0,1.0) {%s};' % faces[1]
    # 探測器
    b += r'\draw[line width=0.8pt,fill=white] (4.2,0.75) rectangle (5.1,1.25);'
    b += r'\draw[line width=0.8pt] (4.2,0.75) -- (3.75,0.6) -- (3.75,1.4) -- (4.2,1.25);'
    b += r'\node[above,inner sep=3pt] at (4.5,1.4) {%s};' % W[L]['det']
    if d:
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (2,0.25) -- (3.75,0.25) node[midway,below] {$d$};'
        b += r'\draw[gray] (3.75,0.55) -- (3.75,0.1);'
    b += r'\draw (5.1,1.0) -- (5.6,1.0) -- (5.6,-0.4); \draw (5.1,0.85) -- (5.4,0.85) -- (5.4,-0.4);'
    b += r'\draw[line width=0.8pt,fill=white] (5.5,-0.85) circle (0.42); \node at (5.5,-0.85) {mV};'
    b += r'\node[right,inner sep=4pt] at (5.92,-0.85) {%s};' % W[L]['meter']
    b += r'\node[below,inner sep=4pt] at (1,-0.45) {%s};' % W[L]['cube']
    return T(b)


def fig_two_therm(L, heater=True, la=None, lb=None):
    """兩支溫度計：P 玻璃泡塗黑、Q 普通玻璃泡，與電暖爐（燈泡圖像）距離相同。"""
    la = la or W[L]['bulbB']; lb = lb or W[L]['bulbO']
    b = r'\fill (0,0) circle (0.2);' + thermometer(0, 0, length=2.4, level=0.25)
    b += thermometer(2.6, 0, length=2.4, level=0.25)
    b += r'\node[left,inner sep=3pt] at (-0.2,0.6) {P}; \node[right,inner sep=3pt] at (2.75,0.6) {Q};'
    b += r'\node[below,inner sep=4pt] at (0,-0.2) {%s}; \node[below,inner sep=4pt] at (2.6,-0.2) {%s};' % (la, lb)
    if heater:
        b += bulb(1.3, -1.9, scale=1.0, rays=True)
        b += r'\node[below,inner sep=2pt] at (1.3,-2.9) {%s};' % W[L]['lamp']
    return T(b)


def fig_graph(L, curves, tmax, ylo, yhi, xstep, ystep, cell=0.5, xlab_every=1, ylab_every=1, labels=None, hline=None):
    """溫度–時間圖，方格為正方形（cell cm）。curves: [(pts, label, (lx,ly) 數據座標, anchor)]"""
    nx = round(tmax / xstep); ny = round((yhi - ylo) / ystep)
    W_, H_ = nx * cell, ny * cell
    X = lambda t: t / xstep * cell
    Y = lambda v: (v - ylo) / ystep * cell
    b = r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (cell, W_, H_)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[below left,inner sep=2pt,yshift=-12pt] {%s};' % (W_ + 0.4, W[L]['time'])
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (H_ + 0.4, W[L]['temp'])
    for i in range(0, nx + 1, xlab_every):
        b += r'\node[below,font=\footnotesize,inner sep=2pt] at (%.3f,0) {%s};' % (i * cell, g(i * xstep, 3) if (i * xstep) % 1 else '%d' % (i * xstep))
    for j in range(0, ny + 1, ylab_every):
        b += r'\node[left,font=\footnotesize,inner sep=2pt] at (0,%.3f) {%d};' % (j * cell, ylo + j * ystep)
    if hline is not None:
        b += r'\draw[dashed] (0,%.3f) -- (%.3f,%.3f);' % (Y(hline[0]), W_, Y(hline[0]))
        if hline[1]:
            b += r'\node[above left,font=\footnotesize,inner sep=1pt,fill=white] at (%.3f,%.3f) {%s};' % (W_, Y(hline[0]), hline[1])
    for pts, lab, lp, an in curves:
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (X(t), Y(v)) for t, v in pts)
        if lab:
            b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (an, X(lp[0]), Y(lp[1]), lab)
    return T(b)


def fig_vac(L):
    b = r'\draw[line width=1.2pt] (0,0) -- (0,3) -- (5,3) -- (5,0) -- cycle;'
    b += r'\draw[line width=0.8pt] (4.6,0) -- (4.6,-0.5) (4.8,0) -- (4.8,-0.5); \node[right] at (4.85,-0.35) {%s};' % W[L]['pump']
    for x, f, k in ((1.5, 'black!75', 'black'), (3.5, 'gray!8', 'silver')):
        b += r'\draw[line width=0.5pt] (%.2f,3) -- (%.2f,1.95);' % (x, x)
        b += r'\draw[line width=0.8pt,fill=%s] (%.2f,1.5) circle (0.45);' % (f, x)
        if k == 'silver':
            b += r'\draw[gray,line width=0.6pt] (3.25,1.6) arc[start angle=160,end angle=110,radius=0.35];'
        b += r'\node[below,inner sep=3pt] at (%.2f,1.05) {%s};' % (x, W[L][k])
    b += r'\draw[gray] (3.5,2.6) -- (5.3,3.2) node[right,black,inner sep=1pt] {%s};' % W[L]['thread']
    b += r'\node at (2.5,0.3) {%s};' % W[L]['vac']
    b += r'\draw[gray] (5,1.6) -- (5.5,1.9) node[right,black,inner sep=1pt] {%s};' % W[L]['wall']
    return T(b)


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


def ttab(L, times, series, unit_t='min'):
    """溫度–時間數據表：series [(name, [values])]。"""
    hdr = [r'時間 / min' if L == 'zh' else r'Time / min'] + ['%g' % t for t in times]
    rows = [hdr]
    for nm, vals in series:
        rows.append([nm] + ['%g' % v for v in vals])
    return tab(rows, '|l|' + 'c|' * len(times))


def cool(T0, Tr, k, times, nd=0):
    return [round(Tr + (T0 - Tr) * math.exp(-k * t), nd) if nd else int(round(Tr + (T0 - Tr) * math.exp(-k * t))) for t in times]


def warm(T0, Tf, k, times):
    return [int(round(Tf - (Tf - T0) * math.exp(-k * t))) for t in times]


# ================= 題目建構 =================
CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(2603)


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


def F(fn, *a, **k):
    """中英兩個版本的圖。"""
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


Q = []
NUM = {}   # 數值自檢

#@@QUESTIONS@@
# =====================================================================
# 課題 rad：輻射 —— MC 33
# =====================================================================
TP = 'rad'

# R1 易
Q.append(mc(1,
    r'一枚在太空中運行的人造衞星，面向太陽的一面變得很熱。能量主要以哪種方式由太陽傳到衞星？',
    r'A satellite orbiting in space becomes very hot on the side facing the Sun. By which process is energy mainly transferred from the Sun to the satellite?',
    ('輻射', 'radiation'), [('傳導', 'conduction'), ('對流', 'convection'), ('傳導和對流', 'conduction and convection')],
    r'太陽與衞星之間是真空，傳導和對流都需要介質，只有輻射（電磁波）可以在真空中傳播。@1、@2、@3 都需要介質。',
    r'There is a vacuum between the Sun and the satellite. Conduction and convection need a medium; only radiation (electromagnetic waves) can travel through a vacuum. @1, @2 and @3 all need a medium.'))

# R2 易
Q.append(mc(1,
    r'在室溫下的物體（例如桌子和人體）主要發射哪一種電磁輻射？',
    r'Which type of electromagnetic radiation is mainly emitted by objects at room temperature (e.g. a desk or a human body)?',
    ('紅外線', 'infrared'), [('紫外線', 'ultraviolet'), ('可見光', 'visible light'), ('X 射線', 'X-rays')],
    r'所有物體都會發射輻射，室溫的物體主要發射紅外線。@2：只有很熱的物體（如發紅的電熱絲）才明顯發出可見光；@1、@3 的能量太高，不是室溫物體的主要輻射。',
    r'All objects emit radiation; objects at room temperature mainly emit infrared. @2: only very hot objects (e.g. a red-hot filament) emit noticeable visible light; @1 and @3 are not the main radiation from objects at room temperature.'))

# R3 易
Q.append(mc(1,
    r'四塊相同的金屬板放在同一盞紅外線燈前相同距離處，它們的表面分別如下。哪一塊金屬板吸收紅外線最快？',
    r'Four identical metal plates are placed at the same distance in front of the same infrared lamp. Their surfaces are as follows. Which plate absorbs infrared radiation at the highest rate?',
    ('啞黑色粗糙表面', 'a dull, rough black surface'),
    [('光亮的黑色表面', 'a shiny black surface'), ('啞白色表面', 'a dull white surface'), ('光亮平滑的銀色表面', 'a shiny, smooth silver surface')],
    r'暗色及粗糙（啞）的表面是最好的輻射吸收體。@1 雖然是黑色，但光亮表面會反射部分紅外線；@2 淺色表面吸收較少；@3 光亮銀色表面反射大部分紅外線，吸收最少。',
    r'Dark and dull (rough) surfaces are the best absorbers of radiation. @1 is black but its shiny surface reflects some infrared; @2 is light-coloured and absorbs less; @3 is shiny silver, reflects most infrared and absorbs the least.'))

# R4 易
Q.append(mc(1,
    r'四個相同的金屬容器盛有相同溫度的熱水，外表面不同。在相同時間內，哪一個容器以輻射方式散失的能量最少？',
    r'Four identical metal containers hold hot water at the same temperature. Their outer surfaces are different. Which container loses the least energy by radiation in the same time?',
    ('光亮銀色的容器', 'the shiny silver one'),
    [('啞黑色的容器', 'the matt black one'), ('光亮黑色的容器', 'the shiny black one'), ('啞白色的容器', 'the matt white one')],
    r'在相同溫度下，光亮銀色的表面是最差的輻射發射體，所以以輻射散失的能量最少。@1 是最好的發射體；@2、@3 的發射能力介乎兩者之間。',
    r'At the same temperature, a shiny silver surface is the poorest emitter of radiation, so it loses the least energy by radiation. @1 is the best emitter; @2 and @3 are in between.'))

# R5 易
Q.append(mc(1,
    r'下列哪一項是輻射與傳導、對流的主要分別？',
    r'Which of the following is the main difference between radiation and conduction/convection?',
    ('輻射不需要介質也可以傳遞能量。', 'Radiation can transfer energy without a medium.'),
    [('輻射只可以由熱物體傳到冷物體，傳導和對流則沒有方向。', 'Radiation can only go from hot to cold objects, but conduction and convection have no direction.'),
     ('輻射只在固體中出現。', 'Radiation only occurs in solids.'),
     ('輻射只可以向上傳遞。', 'Radiation can only travel upwards.')],
    r'輻射以電磁波（紅外線）傳遞，可以在真空中傳播；傳導和對流都需要介質。@1：三種方式的淨熱傳遞都是由熱到冷；@2：輻射可以穿過真空、空氣等；@3：「只可以向上」是對流的特徵（熱流體上升），輻射向四方八面傳播。',
    r'Radiation travels as electromagnetic waves (infrared) and can pass through a vacuum; conduction and convection both need a medium. @1: the net heat flow of all three is from hot to cold; @2: radiation travels through a vacuum, air, etc.; @3: rising is a feature of convection, whereas radiation travels in all directions.'))

# R6 易
Q.append(mc(1,
    r'在晴天，兩塊相同的冰分別放在一張黑紙和一張白紙上，置於陽光下。哪一項正確？',
    r'On a sunny day, two identical ice cubes are placed on a sheet of black paper and a sheet of white paper respectively, under sunlight. Which of the following is correct?',
    ('黑紙上的冰較快熔化，因為黑紙吸收輻射較快。', 'The ice on the black paper melts faster because black paper absorbs radiation faster.'),
    [('白紙上的冰較快熔化，因為白紙吸收輻射較快。', 'The ice on the white paper melts faster because white paper absorbs radiation faster.'),
     ('黑紙上的冰較快熔化，因為黑紙反射輻射較多。', 'The ice on the black paper melts faster because black paper reflects more radiation.'),
     ('兩塊冰同時熔化，因為陽光照射到兩者的能量相同。', 'Both melt at the same time because they receive the same energy from sunlight.')],
    r'黑色表面吸收輻射較快，黑紙變暖得較快，再把能量傳給冰。@1：白紙反射較多；@2：黑色反射較少而吸收較多，理由錯；@3：照射到的能量相同，但吸收的比例不同。',
    r'A black surface absorbs radiation faster, so the black paper warms up faster and passes energy to the ice. @1: white paper reflects more; @2: black reflects less and absorbs more, so the reason is wrong; @3: the energy falling on them is the same but the fraction absorbed differs.'))

# R7 易
Q.append(mc(1,
    r'營火旁的一名學生把一塊光亮的鋁片擋在面前，面部立即感到不那麼熱。主要原因是',
    r'A student near a campfire holds a shiny aluminium sheet in front of his face, and his face immediately feels less hot. This is mainly because the sheet',
    ('鋁片把火發出的大部分紅外線反射回去。', 'reflects most of the infrared radiation from the fire.'),
    [('鋁片阻止了火的對流。', 'stops convection from the fire.'),
     ('鋁片是良好的導體，把熱傳走。', 'is a good conductor and conducts the heat away.'),
     ('鋁片吸收了所有紅外線。', 'absorbs all the infrared radiation.')],
    r'在營火旁面部變熱主要是因為輻射（熱空氣主要向上升）。光亮的鋁片是良好的反射體，把紅外線反射回去。@1：熱空氣向上升，並非主要原因；@2：鋁片的導熱與面部受熱無關；@3：光亮表面吸收很少。',
    r'The face is warmed mainly by radiation (hot air mainly rises). The shiny sheet is a good reflector and reflects the infrared back. @1: hot air rises, so convection is not the main cause; @2: conduction in the sheet is irrelevant; @3: a shiny surface absorbs very little.'))

# R8 易
Q.append(mcs(1,
    r'下列哪些物體會發射紅外線？\\(1) 一塊 $-10$ °C 的冰\\(2) 一杯 20 °C 的水\\(3) 一塊在陰影中的石頭',
    r'Which of the following objects emit infrared radiation?\\(1) an ice cube at $-10$ °C\\(2) a cup of water at 20 °C\\(3) a stone in the shade',
    '123', ['2', '12', '23'],
    r'所有物體（溫度高於 0 K）都會發射紅外線，溫度越高，發射得越快。$-10$ °C 的冰溫度仍遠高於 0 K；陰影中的石頭沒有受陽光照射，但本身仍會發射紅外線。所以 (1)、(2)、(3) 都正確。',
    r'All objects (above 0 K) emit infrared radiation; the hotter the object, the faster it emits. Ice at $-10$ °C is still far above 0 K, and a stone in the shade, though not in sunlight, still emits infrared itself. So (1), (2) and (3) are all correct.'))

# R9 中：萊斯利立方體讀數表
_rd = {'P': 3.8, 'Q': 1.1, 'R': 8.4, 'S': 6.9}
Q.append(mc(2,
    r'萊斯利立方體四個豎直的面 P、Q、R、S 分別是啞黑色、光亮黑色、啞白色和光亮銀色（次序不詳）。立方體注滿 85 °C 的熱水，紅外線探測器與每一面相距相同的距離，電錶讀數如下表。',
    r'The four vertical faces P, Q, R and S of a Leslie cube are matt black, shiny black, matt white and shiny silver (order unknown). The cube is filled with water at 85 °C. An infrared detector is placed at the same distance from each face in turn. The meter readings are shown in the table.',
    fig_zh=tab([['面', 'P', 'Q', 'R', 'S'], ['讀數 / mV'] + ['%.1f' % _rd[k] for k in 'PQRS']], '|l|c|c|c|c|'),
    fig_en=tab([['Face', 'P', 'Q', 'R', 'S'], ['Reading / mV'] + ['%.1f' % _rd[k] for k in 'PQRS']], '|l|c|c|c|c|'),
    zh_after=r'哪一面最可能是啞黑色，哪一面最可能是光亮銀色？',
    en_after=r'Which face is most likely matt black, and which face is most likely shiny silver?',
    correct=('啞黑色：R；光亮銀色：Q', 'matt black: R; shiny silver: Q'),
    wrong=[('啞黑色：Q；光亮銀色：R', 'matt black: Q; shiny silver: R'), ('啞黑色：S；光亮銀色：Q', 'matt black: S; shiny silver: Q'), ('啞黑色：R；光亮銀色：P', 'matt black: R; shiny silver: P')],
    why_zh=r'溫度相同時，啞黑色是最好的發射體，讀數最大（R，8.4 mV）；光亮銀色是最差的發射體，讀數最小（Q，1.1 mV）。@1 把兩者對調；@2 的 S 讀數次大，應是光亮黑色；@3 的 P 讀數不是最小。',
    why_en=r'At the same temperature, matt black is the best emitter, giving the largest reading (R, 8.4 mV); shiny silver is the poorest emitter, giving the smallest reading (Q, 1.1 mV). @1 swaps them; @2: S has the second largest reading (shiny black); @3: P is not the smallest reading.'))

# R10 中：萊斯利立方體 改變條件
Q.append(mcs(2,
    r'一名學生用萊斯利立方體及紅外線探測器比較不同表面發射輻射的能力。下列哪些改變會令每一面的電錶讀數都增大？\\(1) 把立方體內的水換成溫度較高的熱水。\\(2) 把探測器移近立方體（每一面的距離仍相同）。\\(3) 把探測器移遠立方體（每一面的距離仍相同）。',
    r'A student uses a Leslie cube and an infrared detector to compare how well different surfaces emit radiation. Which of the following changes would increase the meter reading for every face?\\(1) Replacing the water in the cube with hotter water.\\(2) Moving the detector closer to the cube (still the same distance from each face).\\(3) Moving the detector farther from the cube (still the same distance from each face).',
    '12', ['1', '13', '123'],
    r'(1) 正確：溫度越高，表面發射輻射越快。(2) 正確：探測器越近，每秒接收的輻射越多。(3) 錯誤：越遠，接收到的輻射越少，讀數變小。',
    r'(1) Correct: a hotter surface emits radiation faster. (2) Correct: a closer detector receives more radiation per second. (3) Wrong: a farther detector receives less radiation, so the reading decreases.'))

# R11 中：公平測試
Q.append(mcs(2,
    r'在萊斯利立方體實驗中，為了公平地比較四個面，下列哪些做法是需要的？\\(1) 探測器與每一面的距離保持相同。\\(2) 在短時間內完成四個讀數，使水溫差不多相同。\\(3) 四個面的顏色和質地要相同。',
    r'In a Leslie cube experiment, which of the following are needed for a fair comparison of the four faces?\\(1) Keeping the same distance between the detector and each face.\\(2) Taking the four readings within a short time so that the water temperature is about the same.\\(3) Making the four faces the same in colour and texture.',
    '12', ['1', '23', '123'],
    r'(1)、(2) 正確：距離和表面溫度都會影響讀數，必須保持不變。(3) 錯誤：表面的顏色和質地正是要探究的自變量，必須不同。',
    r'(1) and (2) are correct: distance and surface temperature both affect the reading and must be kept constant. (3) is wrong: the colour and texture of the surfaces are the independent variable being investigated, so they must be different.'))

# R12 中：燈在兩罐中間
Q.append(mc(2,
    r'兩個相同的金屬罐 X 和 Y 盛有相同質量、相同溫度的冷水。X 的外表面是啞黑色，Y 的外表面是光亮銀色。一盞紅外線燈放在兩罐正中，如圖所示。開燈 10 分鐘後，',
    r'Two identical metal cans X and Y contain the same mass of cold water at the same temperature. The outer surface of X is matt black and that of Y is shiny silver. An infrared lamp is placed midway between them, as shown. After the lamp has been switched on for 10 minutes,',
    ('X 的水溫上升較多，因為啞黑色表面吸收紅外線較快。', 'the water in X has a larger temperature rise because a matt black surface absorbs infrared faster.'),
    [('Y 的水溫上升較多，因為光亮表面把紅外線集中到水中。', 'the water in Y has a larger temperature rise because the shiny surface focuses infrared into the water.'),
     ('X 的水溫上升較多，因為啞黑色表面發射紅外線較快。', 'the water in X has a larger temperature rise because a matt black surface emits infrared faster.'),
     ('兩罐水溫上升相同，因為燈與兩罐的距離相同。', 'the two temperature rises are equal because the lamp is at the same distance from both cans.')],
    r'兩罐接收到的輻射相同，但啞黑色表面吸收較多、反射較少，所以 X 升溫較多。@1：光亮表面把紅外線反射走；@2：結論對但理由錯，升溫是因為吸收，不是發射；@3：距離相同只保證照射到的輻射相同，吸收的比例並不相同。',
    r'Both cans receive the same radiation, but the matt black surface absorbs more and reflects less, so X warms up more. @1: a shiny surface reflects infrared away; @2: right conclusion, wrong reason (warming is due to absorption, not emission); @3: equal distance only means the same radiation falls on each can; the fractions absorbed differ.',
    **F(fig_lamp_cans)))

# R13 中：冷卻數據表
_x = [80, 62]; _y = [80, 71]
Q.append(mc(2,
    r'兩個相同的金屬罐 M 和 N 盛有相同質量的 80 °C 熱水，放在隔熱墊上冷卻。一個罐的外表面是啞黑色，另一個是光亮銀色。10 分鐘後，M 的水溫是 %d °C，N 的水溫是 %d °C。下列哪一項正確？' % (_x[1], _y[1]),
    r'Two identical metal cans M and N each contain the same mass of hot water at 80 °C and are left to cool on an insulating mat. One can has a matt black outer surface and the other a shiny silver one. After 10 minutes the water in M is at %d °C and the water in N is at %d °C. Which of the following is correct?' % (_x[1], _y[1]),
    ('M 是啞黑色的，因為它以輻射散失能量較快。', 'M is matt black because it loses energy by radiation faster.'),
    [('N 是啞黑色的，因為它的水溫較高。', 'N is matt black because its water is hotter.'),
     ('M 是光亮銀色的，因為光亮表面反射熱較多。', 'M is shiny silver because a shiny surface reflects more heat.'),
     ('無法判斷，因為兩罐開始時溫度相同。', 'It cannot be decided because the cans started at the same temperature.')],
    r'M 的溫度下降 %d °C，N 只下降 %d °C。啞黑色是較好的發射體，散失能量較快，所以 M 是啞黑色。@1 把結論倒轉；@2：反射是指外來的輻射，與熱水向外發射無關；@3：正因為開始溫度相同，才可以比較下降多少。' % (_x[0] - _x[1], _y[0] - _y[1]),
    r'M falls by %d °C but N only by %d °C. Matt black is the better emitter and loses energy faster, so M is matt black. @1 reverses the conclusion; @2: reflection concerns incoming radiation, not radiation emitted by the hot water; @3: it is exactly because the starting temperatures are equal that the falls can be compared.' % (_x[0] - _x[1], _y[0] - _y[1])))

# R14 中：令熱板發射較快
Q.append(mcs(2,
    r'一塊熱的金屬板正以輻射散失能量。下列哪些改變會令它每秒以輻射散失的能量增加？\\(1) 把板塗成啞黑色。\\(2) 提高板的溫度。\\(3) 把板打磨至光亮。',
    r'A hot metal plate is losing energy by radiation. Which of the following changes would increase the energy it radiates per second?\\(1) Painting the plate matt black.\\(2) Raising the temperature of the plate.\\(3) Polishing the plate until it is shiny.',
    '12', ['1', '2', '123'],
    r'(1) 正確：啞黑色是較好的發射體。(2) 正確：溫度越高，發射越快。(3) 錯誤：光亮表面是較差的發射體，發射會減少。',
    r'(1) Correct: matt black is a better emitter. (2) Correct: a hotter surface emits faster. (3) Wrong: a shiny surface is a poorer emitter, so the rate decreases.'))

# R15 中：表面面積
Q.append(mc(2,
    r'兩個由同一種金屬造成、表面都塗上啞黑色的散熱器 P 和 Q，溫度相同。P 是一塊平板；Q 的底板與 P 相同，但多了許多薄片，總表面面積是 P 的三倍。下列哪一項正確？',
    r'Two heat sinks P and Q are made of the same metal, both painted matt black and at the same temperature. P is a flat plate; Q has the same base as P but with many thin fins, giving three times the total surface area of P. Which of the following is correct?',
    ('Q 每秒以輻射發射的能量較多，因為它的表面面積較大。', 'Q radiates more energy per second because it has a larger surface area.'),
    [('P 每秒以輻射發射的能量較多，因為平板較易發射。', 'P radiates more energy per second because a flat plate emits more easily.'),
     ('兩者每秒發射的能量相同，因為溫度和表面都相同。', 'Both radiate the same energy per second because their temperatures and surfaces are the same.'),
     ('Q 每秒以輻射發射的能量較少，因為薄片會互相阻擋。', 'Q radiates less energy per second because the fins block one another.')],
    r'在溫度及表面性質相同時，表面面積越大，每秒發射的輻射越多。@1 無根據；@2 漏了表面面積這個因素；@3：薄片之間有少量互相吸收，但總發射面積大得多，整體仍較快。',
    r'For the same temperature and type of surface, a larger surface area radiates more energy per second. @1 has no basis; @2 ignores surface area; @3: the fins absorb a little of one another’s radiation, but the much larger area still gives a higher overall rate.'))

# R16 中：輻射判斷
Q.append(mcs(2,
    r'下列有關熱輻射的敘述，哪些正確？\\(1) 一杯熱茶除了發射紅外線外，也會吸收周圍物體發出的紅外線。\\(2) 0 °C 以下的物體不會發射紅外線。\\(3) 良好的輻射吸收體也是良好的輻射發射體。',
    r'Which of the following statements about thermal radiation are correct?\\(1) A cup of hot tea absorbs infrared from its surroundings as well as emitting infrared.\\(2) Objects below 0 °C do not emit infrared.\\(3) A good absorber of radiation is also a good emitter of radiation.',
    '13', ['1', '3', '123'],
    r'(1) 正確：所有物體同時發射及吸收輻射，熱茶發射得比吸收快，所以淨散失能量。(2) 錯誤：0 °C 以下的物體也會發射紅外線，只是較慢。(3) 正確：例如啞黑色表面吸收及發射都最好。',
    r'(1) Correct: every object emits and absorbs radiation at the same time; the hot tea emits faster than it absorbs, so it loses energy overall. (2) Wrong: objects below 0 °C still emit infrared, only more slowly. (3) Correct: e.g. a matt black surface is the best absorber and the best emitter.'))

# R17 中：塗黑玻璃泡溫度計 升溫
Q.append(mc(2,
    r'兩支相同的溫度計 P 和 Q 放在一盞紅外線燈上方相同距離處，如圖所示。P 的玻璃泡塗上了啞黑色，Q 的玻璃泡沒有塗色。兩支溫度計開始時讀數相同。開燈後，',
    r'Two identical thermometers P and Q are held at the same distance above an infrared lamp, as shown. The bulb of P is painted matt black; the bulb of Q is not painted. Both read the same at the start. After the lamp is switched on,',
    ('P 的讀數上升較快。', 'the reading of P rises faster.'),
    [('Q 的讀數上升較快。', 'the reading of Q rises faster.'),
     ('兩者讀數上升一樣快，因為它們與燈的距離相同。', 'both readings rise equally fast because they are at the same distance from the lamp.'),
     ('兩者讀數都不變，因為紅外線看不見。', 'neither reading changes because infrared is invisible.')],
    r'塗黑的玻璃泡是較好的吸收體，吸收紅外線較快，所以 P 升溫較快。@1 倒轉；@2：照射到的輻射相同，但吸收比例不同；@3：紅外線看不見，但同樣攜帶能量。',
    r'The blackened bulb is a better absorber and absorbs infrared faster, so P warms up faster. @1 is reversed; @2: the same radiation falls on both but the fractions absorbed differ; @3: infrared is invisible but still carries energy.',
    **F(fig_two_therm)))

# R18 難：塗黑溫度計 冷卻
Q.append(mc(3,
    r'兩支相同的溫度計 P 和 Q 如圖所示，P 的玻璃泡塗上了啞黑色，Q 的玻璃泡沒有塗色。兩支溫度計先在一盞紅外線燈旁加熱至讀數相同，然後關掉燈，把它們移到一個較冷的房間（沒有其他熱源）。下列哪一項正確？',
    r'Two identical thermometers P and Q are shown in the figure. The bulb of P is painted matt black; the bulb of Q is not painted. Both are first warmed near an infrared lamp until they show the same reading. The lamp is then switched off and both thermometers are moved into a colder room with no other heat source. Which of the following is correct?',
    ('P 的讀數下降較快，因為塗黑的玻璃泡以輻射散失能量較快。', 'The reading of P falls faster because the blackened bulb loses energy by radiation faster.'),
    [('Q 的讀數下降較快，因為沒有塗色的玻璃泡吸收較少。', 'The reading of Q falls faster because the unpainted bulb absorbs less.'),
     ('P 的讀數下降較慢，因為黑色會保留熱。', 'The reading of P falls more slowly because black keeps the heat in.'),
     ('兩者讀數下降一樣快，因為房間只有一種溫度。', 'Both fall at the same rate because the room has only one temperature.')],
    r'良好的吸收體也是良好的發射體。塗黑的玻璃泡發射紅外線較快，所以在冷房間中 P 降溫較快。@1：理由與冷卻無關，而且結論錯；@2：「黑色保留熱」是常見誤解；@3：兩支溫度計的表面不同，散失能量的快慢不同。',
    r'A good absorber is also a good emitter. The blackened bulb emits infrared faster, so P cools faster in the cold room. @1: the reason is irrelevant to cooling and the conclusion is wrong; @2: "black keeps heat in" is a common misconception; @3: the surfaces differ, so the rates of energy loss differ.',
    **F(fig_two_therm, heater=False)))

# R19 中：太陽到地球時間
d_se = 1.5e11; c_ = 3.0e8; t_se = d_se / c_
NUM['t_se'] = t_se
Q.append(mc(2,
    r'太陽與地球相距約 $1.5\times10^{11}$ m。太陽的輻射以 $3.0\times10^{8}$ m s$^{-1}$ 穿過太空。輻射由太陽到達地球約需多少時間？',
    r'The Sun is about $1.5\times10^{11}$ m from the Earth. Radiation from the Sun travels through space at $3.0\times10^{8}$ m s$^{-1}$. About how long does the radiation take to reach the Earth?',
    '%s s' % g(t_se, 2), ['%s s' % g(t_se / 60, 2), S(d_se * c_, 2) + ' s', S(c_ / d_se, 2) + ' s'],
    r'$t=\dfrac{d}{v}=\dfrac{1.5\times10^{11}}{3.0\times10^{8}}=%s$ s（約 8.3 分鐘）。@1：把秒當作分鐘再除以 60；@2：把 $d$ 和 $v$ 相乘；@3：用 $v\div d$。' % g(t_se, 2),
    r'$t=\dfrac{d}{v}=\dfrac{1.5\times10^{11}}{3.0\times10^{8}}=%s$ s (about 8.3 minutes). @1: seconds wrongly divided by 60; @2: $d$ multiplied by $v$; @3: $v\div d$ used.' % g(t_se, 2)))

# R20 中：深色衣服
Q.append(mc(2,
    r'在寒冷但陽光充足的日子，一名學生穿深色外套比穿淺色外套感到較暖。下列哪一項是最好的解釋？',
    r'On a cold but sunny day, a student feels warmer in a dark jacket than in a light-coloured one. Which of the following is the best explanation?',
    ('深色外套吸收陽光中較多的輻射。', 'The dark jacket absorbs more of the radiation in sunlight.'),
    [('深色外套是較好的熱導體。', 'The dark jacket is a better conductor of heat.'),
     ('深色外套發射較少輻射。', 'The dark jacket emits less radiation.'),
     ('深色外套阻止了對流。', 'The dark jacket stops convection.')],
    r'深色表面是較好的輻射吸收體，在陽光下吸收較多能量。@1：顏色不影響傳導；@2：深色表面其實發射較多；@3：兩件外套同樣阻礙空氣流動，與顏色無關。',
    r'A dark surface is a better absorber of radiation and absorbs more energy in sunlight. @1: colour does not affect conduction; @2: a dark surface actually emits more; @3: both jackets trap air equally; this has nothing to do with colour.'))

# R21 中：熨斗下方
Q.append(mc(2,
    r'一個熱的熨斗底面向下放在架上，一名學生把手放在熨斗底面正下方約 5 cm 處（沒有接觸），感到手變暖。能量主要以哪種方式傳到手？',
    r'A hot iron is held with its base facing downwards. A student holds a hand about 5 cm directly below the base (without touching it) and feels the hand getting warm. By which process is energy mainly transferred to the hand?',
    ('輻射', 'radiation'), [('對流', 'convection'), ('傳導', 'conduction'), ('對流和傳導', 'convection and conduction')],
    r'受熱的空氣會上升，不會向下流到手，所以不是對流；空氣是不良導體，傳導極少；能量主要以紅外輻射向下傳到手。@1、@3：熱空氣向上，不會流向下方；@2：手與熨斗之間只有空氣，傳導很少。',
    r'Heated air rises, so it does not flow down to the hand: convection is not the cause. Air is a poor conductor, so conduction is negligible. Energy reaches the hand mainly by infrared radiation. @1, @3: hot air rises, not downwards; @2: only air lies between, so conduction is very small.'))

# R22 中：太陽能熱水器集熱板
Q.append(mc(2,
    r'太陽能熱水器的集熱板塗上啞黑色，主要是因為',
    r'The collector panel of a solar water heater is painted matt black mainly because',
    ('啞黑色表面是良好的輻射吸收體。', 'a matt black surface is a good absorber of radiation.'),
    [('啞黑色表面是良好的輻射反射體。', 'a matt black surface is a good reflector of radiation.'),
     ('啞黑色的油漆是良好的熱導體。', 'matt black paint is a good conductor of heat.'),
     ('啞黑色表面可以減少對流。', 'a matt black surface reduces convection.')],
    r'集熱板要盡量吸收陽光的輻射，啞黑色表面吸收最好。@1：黑色反射最少；@2：油漆的導熱與顏色無關，而且油漆不是良好導體；@3：顏色不影響對流。',
    r'The panel should absorb as much solar radiation as possible, and a matt black surface absorbs best. @1: black reflects the least; @2: the conduction of paint has nothing to do with its colour, and paint is not a good conductor; @3: colour does not affect convection.'))

# R23 中：救生毯
Q.append(mc(2,
    r'一名遇險者用一張光亮的鋁箔救生毯包裹身體，光亮的一面向着身體。這樣主要可以',
    r'A person in an emergency wraps a shiny aluminium-foil blanket around the body, with the shiny side facing the body. This mainly',
    ('把身體發出的紅外線反射回身體。', 'reflects the infrared radiation emitted by the body back to the body.'),
    [('吸收身體發出的紅外線，再傳到外面。', 'absorbs the infrared emitted by the body and passes it outside.'),
     ('產生熱能令身體變暖。', 'produces heat to warm the body.'),
     ('令身體發射較少紅外線。', 'makes the body emit less infrared.')],
    r'光亮表面是良好的反射體，把身體以輻射散失的能量反射回去，減少輻射散失。@1：光亮表面吸收很少，而且這樣會令散失增加；@2：救生毯本身不產生能量；@3：身體發射多少由皮膚溫度及表面決定，救生毯只是把它反射回來。',
    r'A shiny surface is a good reflector, so it reflects the energy radiated by the body back, reducing radiation loss. @1: a shiny surface absorbs very little, and passing energy outside would increase the loss; @2: the blanket produces no energy; @3: the body’s emission depends on the skin, the blanket only reflects it back.'))

# R24 難：與周圍同溫
Q.append(mcs(3,
    r'一塊啞黑色的金屬塊放在房間內很長時間，溫度與房間相同，並保持不變。下列哪些敘述正確？\\(1) 金屬塊仍在發射紅外線。\\(2) 金屬塊每秒吸收的輻射能量等於每秒發射的輻射能量。\\(3) 若換成同溫的光亮銀色金屬塊，它每秒發射的輻射會較少。',
    r'A matt black metal block has been in a room for a long time. Its temperature is equal to that of the room and stays constant. Which of the following statements are correct?\\(1) The block is still emitting infrared.\\(2) The energy the block absorbs by radiation per second equals the energy it emits per second.\\(3) A shiny silver block at the same temperature would emit less radiation per second.',
    '123', ['12', '13', '23'],
    r'(1) 正確：所有物體都會發射紅外線。(2) 正確：溫度不變，表示每秒吸收與發射的能量相等（沒有淨熱傳遞）。(3) 正確：光亮銀色是較差的發射體（它同時也吸收較少，所以也可保持同溫）。',
    r'(1) Correct: all objects emit infrared. (2) Correct: a constant temperature means energy absorbed per second equals energy emitted per second (no net heat transfer). (3) Correct: shiny silver is a poorer emitter (it also absorbs less, so it too can stay at room temperature).'))

# R25 難：真空中的球
Q.append(mcs(3,
    r'兩個相同的金屬球，一個是啞黑色，另一個是光亮銀色，都加熱至 60 °C，然後用絕緣線吊在一個真空容器的中央，容器壁保持在 20 °C。下列哪些敘述正確？\\(1) 兩球都只以輻射散失能量。\\(2) 啞黑色的球冷卻得較快。\\(3) 光亮銀色的球完全不會吸收容器壁發出的輻射。',
    r'Two identical metal spheres, one matt black and one shiny silver, are heated to 60 °C and hung by insulating threads in the middle of an evacuated container whose walls are kept at 20 °C. Which of the following statements are correct?\\(1) Both spheres lose energy by radiation only.\\(2) The matt black sphere cools faster.\\(3) The shiny silver sphere does not absorb any radiation from the walls.',
    '12', ['1', '2', '123'],
    r'(1) 正確：真空中沒有對流，絕緣線令傳導可以忽略，只剩輻射。(2) 正確：啞黑色是較好的發射體。(3) 錯誤：光亮表面吸收較少，但不是完全不吸收。',
    r'(1) Correct: there is no convection in a vacuum and the insulating thread makes conduction negligible, so only radiation remains. (2) Correct: matt black is the better emitter. (3) Wrong: a shiny surface absorbs less, but not zero.',
    **F(fig_vac)))

# R26 難：冷水罐在暖房
Q.append(mc(3,
    r'兩個相同的金屬罐，一個啞黑色，一個光亮銀色，盛有相同質量的 5 °C 冷水，蓋上蓋，放在 25 °C 的房間內的隔熱墊上（沒有陽光）。下列哪一項正確？',
    r'Two identical metal cans, one matt black and one shiny silver, contain the same mass of cold water at 5 °C. They are covered with lids and placed on an insulating mat in a room at 25 °C (no sunlight). Which of the following is correct?',
    ('啞黑色罐的水溫上升較快，因為它吸收房間內物體發出的紅外線較快。', 'The water in the matt black can warms up faster because the can absorbs infrared from objects in the room faster.'),
    [('光亮銀色罐的水溫上升較快，因為黑色只在陽光下才吸收輻射。', 'The water in the shiny silver can warms up faster because black only absorbs radiation in sunlight.'),
     ('啞黑色罐的水溫上升較慢，因為它發射輻射較快。', 'The water in the matt black can warms up more slowly because it emits radiation faster.'),
     ('兩罐水溫都不會上升，因為房間沒有熱源。', 'Neither warms up because there is no heat source in the room.')],
    r'房間內的牆、傢俬都在發射紅外線。冷的罐吸收的比發射的多，淨吸收能量；啞黑色是較好的吸收體，所以升溫較快。@1：黑色表面吸收任何來源的紅外線；@2：罐比房間冷，吸收的效應比發射大，淨吸收較快的是啞黑色罐；@3：溫度較高的房間本身就是熱源。',
    r'The walls and furniture emit infrared. The cold cans absorb more than they emit and gain energy overall; matt black is the better absorber, so it warms faster. @1: a black surface absorbs infrared from any source; @2: the cans are colder than the room, so absorption dominates and the black can gains energy faster overall; @3: the warmer room itself is the source.'))

# R27 難：三罐冷卻數據表
_tt = [0, 4, 8, 12]
_A = cool(78, 24, 0.040, _tt); _B = cool(78, 24, 0.016, _tt); _C = cool(78, 24, 0.028, _tt)
NUM['R27'] = (_A, _B, _C)
Q.append(mc(3,
    r'三個相同的金屬罐 A、B、C 盛有相同質量的熱水，蓋上相同的蓋，放在隔熱墊上冷卻。三個罐的外表面分別是啞黑色、啞白色和光亮銀色（次序不詳）。下表是水溫的紀錄。',
    r'Three identical metal cans A, B and C contain the same mass of hot water, have identical lids and are left to cool on an insulating mat. Their outer surfaces are matt black, matt white and shiny silver (order unknown). The table shows the water temperatures.',
    fig_zh=ttab('zh', _tt, [('A 的溫度 / °C', _A), ('B 的溫度 / °C', _B), ('C 的溫度 / °C', _C)]),
    fig_en=ttab('en', _tt, [('Temp. of A / °C', _A), ('Temp. of B / °C', _B), ('Temp. of C / °C', _C)]),
    zh_after=r'下列哪一項最可能正確？', en_after=r'Which of the following is most likely correct?',
    correct=('A：啞黑色；B：光亮銀色；C：啞白色', 'A: matt black; B: shiny silver; C: matt white'),
    wrong=[('A：光亮銀色；B：啞黑色；C：啞白色', 'A: shiny silver; B: matt black; C: matt white'),
           ('A：啞黑色；B：啞白色；C：光亮銀色', 'A: matt black; B: matt white; C: shiny silver'),
           ('A：啞白色；B：光亮銀色；C：啞黑色', 'A: matt white; B: shiny silver; C: matt black')],
    why_zh=r'12 分鐘內 A 下降 %d °C、C 下降 %d °C、B 只下降 %d °C。發射能力：啞黑色 > 啞白色 > 光亮銀色，所以 A 是啞黑色、C 是啞白色、B 是光亮銀色。@1 把冷卻最快與最慢對調；@2 把 B 和 C 對調；@3 把 A 和 C 對調。' % (_A[0] - _A[-1], _C[0] - _C[-1], _B[0] - _B[-1]),
    why_en=r'In 12 minutes A falls by %d °C, C by %d °C and B by only %d °C. Emitting ability: matt black > matt white > shiny silver, so A is matt black, C is matt white and B is shiny silver. @1 swaps the fastest and slowest; @2 swaps B and C; @3 swaps A and C.' % (_A[0] - _A[-1], _C[0] - _C[-1], _B[0] - _B[-1])))

# R28 中：紅外線熱影像
Q.append(mcs(2,
    r'在冬夜，用紅外線熱影像相機拍攝一間屋的外牆，影像中越光亮的位置表示該處發射的紅外線越多。窗戶的位置最光亮。下列哪些推論合理？\\(1) 窗戶的表面溫度較外牆其他位置高。\\(2) 屋內的能量經窗戶散失得較快。\\(3) 外牆其他位置的溫度是 0 K，所以完全沒有發射紅外線。',
    r'On a winter night, an infrared camera is used to photograph the outside walls of a house. The brighter a region in the image, the more infrared it emits. The windows appear brightest. Which of the following deductions are reasonable?\\(1) The surfaces of the windows are at a higher temperature than other parts of the walls.\\(2) Energy from inside the house escapes through the windows faster.\\(3) Other parts of the walls are at 0 K and emit no infrared at all.',
    '12', ['1', '2', '13'],
    r'(1) 合理：發射越多表示溫度越高（表面相近時）。(2) 合理：窗戶較暖，表示屋內能量經窗戶傳出得較快。(3) 不合理：所有物體都發射紅外線，較暗只表示發射較少。',
    r'(1) Reasonable: more emission means a higher temperature (for similar surfaces). (2) Reasonable: warmer windows show that energy from inside escapes through them faster. (3) Not reasonable: all objects emit infrared; a darker region only emits less.'))

# R29 中：吸收實驗的控制變量
Q.append(mcs(2,
    r'一名學生用一盞紅外線燈照射兩個外表面不同的金屬罐，比較哪一種表面吸收輻射較好。下列哪些量需要保持相同？\\(1) 燈與每個罐的距離\\(2) 罐內水的質量\\(3) 罐內水的初溫',
    r'A student uses an infrared lamp to shine on two metal cans with different outer surfaces, to compare which surface absorbs radiation better. Which of the following quantities must be kept the same?\\(1) the distance between the lamp and each can\\(2) the mass of water in each can\\(3) the initial temperature of the water in each can',
    '123', ['12', '13', '23'],
    r'(1) 距離影響照射到罐的輻射；(2) 水的質量影響吸收相同能量後的溫度上升；(3) 初溫影響罐與周圍的熱交換。三者都要相同，唯一改變的是表面。',
    r'(1) Distance affects how much radiation falls on each can; (2) the mass of water affects the temperature rise for the same energy absorbed; (3) the initial temperature affects heat exchange with the surroundings. All three must be the same; only the surface is changed.'))

# R30 難：錯誤結論
Q.append(mc(3,
    r'一名學生想比較啞黑色罐 X 和光亮銀色罐 Y 的冷卻快慢。他在 X 中倒入 90 °C 的熱水，在 Y 中倒入 60 °C 的熱水（質量相同），15 分鐘後，X 下降了 22 °C，Y 下降了 8 °C。他斷定「啞黑色表面散失能量較快」。下列哪一項是最恰當的評論？',
    r'A student wants to compare the cooling of a matt black can X and a shiny silver can Y. He pours water at 90 °C into X and water at 60 °C into Y (same mass). After 15 minutes X has fallen by 22 °C and Y by 8 °C. He concludes that "a matt black surface loses energy faster". Which of the following is the most appropriate comment?',
    ('測試不公平，因為 X 的初溫較高，即使表面相同也會冷卻得較快。', 'The test is unfair because X started hotter and would cool faster even with the same surface.'),
    [('結論可靠，因為 X 下降的溫度接近 Y 的三倍。', 'The conclusion is reliable because the fall in X is nearly three times that in Y.'),
     ('結論錯誤，光亮表面其實散失能量較快。', 'The conclusion is wrong: a shiny surface actually loses energy faster.'),
     ('測試不公平，因為兩罐的水質量相同。', 'The test is unfair because the masses of water are the same.')],
    r'物體與周圍的溫度差越大，散失能量越快。X 的初溫高得多，所以不能確定下降較多是因為表面還是因為溫度較高。兩罐應用相同初溫。@1 忽略了初溫不同；@2：結論本身合乎物理，但這個實驗不能證明；@3：質量相同是正確的控制。',
    r'The larger the temperature difference with the surroundings, the faster the energy loss. X started much hotter, so the larger fall could be due to the higher temperature rather than the surface. Both cans should start at the same temperature. @1 ignores the different starting temperatures; @2: the conclusion is physically true, but this experiment cannot show it; @3: equal mass is a correct control.'))

# R31 中：摩托車散熱片
Q.append(mc(2,
    r'有些摩托車引擎的散熱片塗上啞黑色，而且散熱片又多又薄。這兩個設計都是為了',
    r'The cooling fins on some motorcycle engines are painted matt black, and there are many thin fins. Both features are designed to',
    ('增加引擎以輻射散失能量的速率。', 'increase the rate at which the engine loses energy by radiation.'),
    [('增加引擎吸收陽光的速率。', 'increase the rate at which the engine absorbs sunlight.'),
     ('減少引擎以傳導散失能量的速率。', 'reduce the rate at which the engine loses energy by conduction.'),
     ('令散熱片反射較多紅外線。', 'make the fins reflect more infrared.')],
    r'啞黑色是良好的發射體，多而薄的散熱片令表面面積大增，兩者都令輻射散熱加快。@1：吸收陽光會令引擎更熱，不是設計目的；@2：散熱片要把熱傳走，不是減少；@3：黑色反射很少。',
    r'Matt black is a good emitter, and many thin fins greatly increase the surface area; both increase the rate of heat loss by radiation. @1: absorbing sunlight would make the engine hotter, which is not the aim; @2: the fins are meant to remove heat, not reduce heat loss; @3: black reflects very little.'))

# R32 易：反射
Q.append(mc(1,
    r'一名學生想把一個暖水壺的外殼處理成最能反射紅外線的表面。下列哪一種表面最適合？',
    r'A student wants to give the outer case of a vacuum flask the surface that reflects infrared radiation best. Which of the following surfaces is the most suitable?',
    ('光亮的鋁箔', 'shiny aluminium foil'),
    [('啞灰色油漆', 'dull grey paint'), ('粗糙的深藍色布', 'rough dark blue cloth'), ('光亮的深綠色油漆', 'shiny dark green paint')],
    r'光亮、淺色及平滑的表面反射紅外線最好，所以光亮的鋁箔最好。@1 啞面而且顏色不淺，反射較少；@2 深色而粗糙，吸收最多、反射最少；@3 雖然光亮，但顏色深，吸收較多。',
    r'Shiny, light-coloured, smooth surfaces are the best reflectors of infrared, so shiny aluminium foil is best. @1 is dull and not light-coloured, so it reflects less; @2 is dark and rough, so it absorbs the most and reflects the least; @3 is shiny but dark, so it absorbs more.'))

# R33 難：陽光下兩罐升溫至穩定
_tg = list(range(0, 41, 4))
_gb = [warm(22, 58, 0.075, [t])[0] for t in _tg]; _gs = [warm(22, 38, 0.075, [t])[0] for t in _tg]
_pb = [(t, 58 - 36 * math.exp(-0.1 * t)) for t in range(0, 41, 2)]
_ps = [(t, 38 - 16 * math.exp(-0.1 * t)) for t in range(0, 41, 2)]
NUM['R33'] = (_gb[-1], _gs[-1])
Q.append(mc(3,
    r'兩個相同的金屬罐 X 和 Y 盛有相同質量的室溫水，放在陽光下，一個是啞黑色，另一個是光亮銀色。圖中顯示兩罐水溫隨時間的變化。下列哪一項正確？',
    r'Two identical metal cans X and Y containing the same mass of water at room temperature are placed in sunlight. One is matt black and the other shiny silver. The graph shows how the water temperatures change with time. Which of the following is correct?',
    ('X 是啞黑色；最後溫度不再上升，是因為罐每秒吸收的能量等於每秒散失的能量。', 'X is matt black; the temperature finally stops rising because the energy absorbed per second equals the energy lost per second.'),
    [('X 是啞黑色；最後溫度不再上升，是因為罐不再吸收陽光。', 'X is matt black; the temperature finally stops rising because the can no longer absorbs sunlight.'),
     ('Y 是啞黑色；最後溫度不再上升，是因為罐每秒吸收的能量等於每秒散失的能量。', 'Y is matt black; the temperature finally stops rising because the energy absorbed per second equals the energy lost per second.'),
     ('Y 是啞黑色；最後溫度不再上升，是因為罐不再吸收陽光。', 'Y is matt black; the temperature finally stops rising because the can no longer absorbs sunlight.')],
    r'X 升溫較快而且最後溫度較高，所以 X 是較好的吸收體（啞黑色）。罐越熱，散失能量越快；當散失率增至與吸收率相同，溫度便保持不變。罐仍然在吸收陽光，所以 @1、@3 錯；@2、@3 把 X 和 Y 對調。',
    r'X warms faster and reaches a higher final temperature, so X is the better absorber (matt black). The hotter the can, the faster it loses energy; when the rate of loss rises to equal the rate of absorption, the temperature stays constant. The can is still absorbing sunlight, so @1 and @3 are wrong; @2 and @3 swap X and Y.',
    fig_zh=fig_graph('zh', [(_pb, 'X', (30, 57.2), 'above'), (_ps, 'Y', (30, 38.2), 'above')], 40, 20, 60, 4, 4, cell=0.45, xlab_every=1, ylab_every=1),
    fig_en=fig_graph('en', [(_pb, 'X', (30, 57.2), 'above'), (_ps, 'Y', (30, 38.2), 'above')], 40, 20, 60, 4, 4, cell=0.45, xlab_every=1, ylab_every=1)))

# =====================================================================
# 課題 rad：輻射 —— SQ 20
# =====================================================================
# RQ1 中：萊斯利立方體 + 讀數表
_lr = {'P': 2.4, 'Q': 7.9, 'R': 1.0, 'S': 5.2}
Q.append(sq(2,
    r'一名學生用圖示的裝置比較不同表面發射輻射的能力。萊斯利立方體的四個豎直面 P、Q、R、S 分別是光亮黑色、啞黑色、光亮銀色和啞白色（次序不詳）。立方體注滿 90 °C 的熱水，紅外線探測器輪流對着每一面，距離都是 $d$。讀數如下表。',
    r'A student uses the set-up shown to compare how well different surfaces emit radiation. The four vertical faces P, Q, R and S of a Leslie cube are shiny black, matt black, shiny silver and matt white (order unknown). The cube is filled with water at 90 °C, and an infrared detector faces each face in turn at the same distance $d$. The readings are shown in the table.',
    [P(2, 2, r'哪一面是啞黑色？用表中數據解釋你的答案。', r'Which face is matt black? Explain your answer using the data in the table.',
       r'Q \quad 1A\\ 它的讀數最大（7.9 mV），表示它發射紅外線最快，而啞黑色是最好的發射體。 \quad 1',
       r'Q \quad 1A\\ It gives the largest reading (7.9 mV), so it emits infrared fastest; matt black is the best emitter. \quad 1', '1A+1',
       fig_zh=tab([['面', 'P', 'Q', 'R', 'S'], ['讀數 / mV'] + ['%.1f' % _lr[k] for k in 'PQRS']], '|l|c|c|c|c|'),
       fig_en=tab([['Face', 'P', 'Q', 'R', 'S'], ['Reading / mV'] + ['%.1f' % _lr[k] for k in 'PQRS']], '|l|c|c|c|c|')),
     P(1, 1, r'哪一面是光亮銀色？', r'Which face is shiny silver?',
       r'R（讀數最小） \quad 1A', r'R (smallest reading) \quad 1A', '1A'),
     P(2, 2, r'為何用同一個立方體比較四個面，比用四個獨立的罐更好？', r'Why is it better to compare the four faces using one cube rather than four separate cans?',
       r'四個面的溫度相同（同一熱水），\quad 1\\ 所以讀數的差別只是由表面不同所致（公平測試）。 \quad 1',
       r'All four faces are at the same temperature (same hot water), \quad 1\\ so differences in reading are due only to the surfaces (fair test). \quad 1', '1+1'),
     P(1, 2, r'若把探測器與每一面的距離都增至 $2d$，預測讀數會怎樣改變。', r'Predict how the readings change if the distance between the detector and each face is increased to $2d$.',
       r'所有讀數都變小（但次序不變）。 \quad 1', r'All readings decrease (but their order is unchanged). \quad 1', '1')],
    **F(fig_leslie, ['P', 'Q', 'R', 'S'])))

# RQ2 中：燈照兩罐 + 數據表
_t2 = [0, 2, 4, 6, 8, 10]
_X2 = [21, 24, 27, 30, 33, 36]; _Y2 = [21, 22, 23, 25, 26, 27]
NUM['RQ2'] = (_X2[-1] - _X2[0], _Y2[-1] - _Y2[0])
Q.append(sq(2,
    r'兩個相同的金屬罐 X（啞黑色）和 Y（光亮銀色）盛有相同質量的水，蓋上蓋，放在一盞紅外線燈兩旁相同距離處，如圖所示。開燈後，每隔 2 分鐘記錄水溫。',
    r'Two identical metal cans X (matt black) and Y (shiny silver) contain the same mass of water, are covered with lids and placed at equal distances on either side of an infrared lamp, as shown. After switching on the lamp, the water temperatures are recorded every 2 minutes.',
    [P(2, 2, r'求 10 分鐘內兩罐水溫各上升了多少。', r'Find the temperature rise of the water in each can in the 10 minutes.',
       r'X：$%d-%d=%d$ °C \quad 1A\\ Y：$%d-%d=%d$ °C \quad 1A' % (_X2[-1], _X2[0], _X2[-1] - _X2[0], _Y2[-1], _Y2[0], _Y2[-1] - _Y2[0]),
       r'X: $%d-%d=%d$ °C \quad 1A\\ Y: $%d-%d=%d$ °C \quad 1A' % (_X2[-1], _X2[0], _X2[-1] - _X2[0], _Y2[-1], _Y2[0], _Y2[-1] - _Y2[0]), '1A+1A',
       fig_zh=ttab('zh', _t2, [('X 的溫度 / °C', _X2), ('Y 的溫度 / °C', _Y2)]),
       fig_en=ttab('en', _t2, [('Temp. of X / °C', _X2), ('Temp. of Y / °C', _Y2)])),
     P(2, 2, r'哪一種表面是較好的輻射吸收體？用 (a) 的結果解釋。', r'Which surface is the better absorber of radiation? Explain using your results in (a).',
       r'啞黑色（X） \quad 1A\\ 兩罐接收的輻射相同，X 的水溫上升較多，表示它吸收較多能量。 \quad 1',
       r'Matt black (X) \quad 1A\\ Both cans receive the same radiation, but X has the larger rise, so it absorbs more energy. \quad 1', '1A+1'),
     P(1, 2, r'為何燈要放在兩罐的正中？', r'Why must the lamp be placed midway between the cans?',
       r'令兩罐接收到相同的輻射（公平測試）。 \quad 1', r'So that both cans receive the same amount of radiation (fair test). \quad 1', '1')],
    **F(fig_lamp_cans)))

# RQ3 難：冷卻數據 平均下降率
_t3 = [0, 2, 4, 6, 8, 10, 12]
_B3 = cool(82, 25, 0.050, _t3); _S3 = cool(82, 25, 0.020, _t3)
rB3 = (_B3[0] - _B3[3]) / 6; rS3 = (_S3[0] - _S3[3]) / 6
rB3b = (_B3[3] - _B3[6]) / 6
NUM['RQ3'] = (_B3, _S3, rB3, rS3, rB3b)
Q.append(sq(3,
    r'兩個相同的鋁罐，一個外表面啞黑色，另一個光亮銀色，盛有相同質量的 82 °C 熱水，蓋上相同的蓋，放在隔熱墊上冷卻（室溫 25 °C）。結果如下表。',
    r'Two identical aluminium cans, one with a matt black outer surface and the other shiny silver, contain the same mass of water at 82 °C. They have identical lids and are left to cool on an insulating mat (room temperature 25 °C). The results are shown in the table.',
    [P(2, 3, r'求首 6 分鐘內兩罐水溫的平均下降率（以 °C min$^{-1}$ 表示）。', r'Find the average rate of fall of temperature of each can in the first 6 minutes (in °C min$^{-1}$).',
       r'啞黑色：$\dfrac{%d-%d}{6}=%s$ °C min$^{-1}$ \quad 1A\\ 光亮銀色：$\dfrac{%d-%d}{6}=%s$ °C min$^{-1}$ \quad 1A' % (_B3[0], _B3[3], g(rB3, 2), _S3[0], _S3[3], g(rS3, 2)),
       r'Matt black: $\dfrac{%d-%d}{6}=%s$ °C min$^{-1}$ \quad 1A\\ Shiny silver: $\dfrac{%d-%d}{6}=%s$ °C min$^{-1}$ \quad 1A' % (_B3[0], _B3[3], g(rB3, 2), _S3[0], _S3[3], g(rS3, 2)), '1A+1A'),
     P(2, 2, r'解釋為何啞黑色罐冷卻得較快。', r'Explain why the matt black can cools faster.',
       r'啞黑色表面是較好的輻射發射體，\quad 1\\ 每秒以輻射散失的能量較多。 \quad 1', r'A matt black surface is a better emitter of radiation, \quad 1\\ so it loses more energy per second by radiation. \quad 1', '1+1'),
     P(2, 3, r'啞黑色罐在 6 至 12 分鐘內的平均下降率是 %s °C min$^{-1}$，比首 6 分鐘小。解釋原因。' % g(rB3b, 2), r'The average rate of fall for the matt black can from 6 to 12 minutes is %s °C min$^{-1}$, smaller than in the first 6 minutes. Explain why.' % g(rB3b, 2),
       r'水溫下降後，與室溫的溫度差變小，\quad 1\\ 所以散失能量的速率減少。 \quad 1', r'As the water cools, its temperature difference with the room becomes smaller, \quad 1\\ so the rate of energy loss decreases. \quad 1', '1+1'),
     P(1, 2, r'為何兩罐都要蓋上相同的蓋？', r'Why do both cans have identical lids?',
       r'減少經蒸發／對流由頂部散失的能量，並使兩罐條件相同。 \quad 1', r'To reduce energy loss from the top by evaporation/convection and keep conditions the same for both cans. \quad 1', '1')],
    fig_zh=ttab('zh', _t3, [('啞黑色罐 / °C', _B3), ('光亮銀色罐 / °C', _S3)]),
    fig_en=ttab('en', _t3, [('Matt black / °C', _B3), ('Shiny silver / °C', _S3)])))

# RQ4 中：描述吸收實驗
Q.append(sq(2,
    r'一名學生要探究啞黑色表面和光亮銀色表面哪一種吸收輻射較好。她有以下器材：兩個相同的金屬罐（一個啞黑色、一個光亮銀色）、一盞紅外線燈、兩支溫度計、量筒、水、計時器及米尺。',
    r'A student wants to find out whether a matt black or a shiny silver surface absorbs radiation better. She has: two identical metal cans (one matt black, one shiny silver), an infrared lamp, two thermometers, a measuring cylinder, water, a timer and a metre rule.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the procedure.',
       r'用量筒在兩罐注入相同體積（質量）、相同溫度的水，記錄初溫。 \quad 1\\ 把燈放在兩罐正中，用米尺確保距離相同。 \quad 1\\ 開燈，一段相同時間（例如 10 分鐘）後記錄兩罐的水溫，比較溫度上升。 \quad 1',
       r'Use the measuring cylinder to put equal volumes (masses) of water at the same temperature into both cans; record the initial temperature. \quad 1\\ Place the lamp midway between the cans, using the metre rule to make the distances equal. \quad 1\\ Switch on the lamp and record both temperatures after the same time (e.g. 10 minutes); compare the rises. \quad 1', '1+1+1'),
     P(1, 2, r'預測實驗結果。', r'Predict the result.',
       r'啞黑色罐的水溫上升較多。 \quad 1', r'The water in the matt black can has the larger temperature rise. \quad 1', '1'),
     P(1, 2, r'寫出一個可以令結果更可靠的方法。', r'State one way to make the results more reliable.',
       r'重複實驗並取平均值／把兩罐對調位置再做一次／給罐加蓋。（任何一項） \quad 1', r'Repeat and take averages / swap the cans’ positions and repeat / put lids on the cans. (any one) \quad 1', '1')]))

# RQ5 難：塗黑溫度計 + 穩定
Q.append(sq(3,
    r'兩支相同的溫度計 P 和 Q 放在一盞紅外線燈上方相同距離處，如圖所示。P 的玻璃泡塗上啞黑色，Q 的沒有塗色。開燈前兩者讀數都是 24 °C。',
    r'Two identical thermometers P and Q are held at the same distance above an infrared lamp, as shown. The bulb of P is painted matt black; that of Q is not. Before the lamp is switched on, both read 24 °C.',
    [P(2, 2, r'開燈後，哪一支溫度計的讀數上升較快？解釋你的答案。', r'After the lamp is switched on, which thermometer’s reading rises faster? Explain.',
       r'P \quad 1A\\ 塗黑的玻璃泡是較好的吸收體，每秒吸收較多紅外線。 \quad 1', r'P \quad 1A\\ The blackened bulb is a better absorber and absorbs more infrared per second. \quad 1', '1A+1'),
     P(2, 3, r'一段長時間後，P 的讀數停在 41 °C 不再上升，雖然燈仍然亮着。解釋原因。', r'After a long time, the reading of P stays at 41 °C although the lamp is still on. Explain why.',
       r'溫度計越熱，向周圍散失能量越快。 \quad 1\\ 在 41 °C 時，每秒散失的能量等於每秒吸收的能量，所以溫度不變。 \quad 1',
       r'The hotter the thermometer, the faster it loses energy to the surroundings. \quad 1\\ At 41 °C the energy lost per second equals the energy absorbed per second, so the temperature stays constant. \quad 1', '1+1'),
     P(1, 2, r'Q 最後的穩定讀數會高於、等於還是低於 41 °C？', r'Will the final steady reading of Q be higher than, equal to or lower than 41 °C?',
       r'低於 41 °C \quad 1', r'Lower than 41 °C \quad 1', '1')],
    **F(fig_two_therm)))

# RQ6 中：雪櫃背後散熱管
Q.append(sq(2,
    r'雪櫃背後有一組彎曲的散熱管，管內的液體把雪櫃內的能量帶到散熱管，再散失到房間。散熱管塗上黑色，並裝有許多薄金屬片。',
    r'At the back of a refrigerator there is a set of bent cooling pipes. A liquid in the pipes carries energy from inside the refrigerator to the pipes, where it is lost to the room. The pipes are painted black and have many thin metal fins.',
    [P(2, 2, r'解釋為何散熱管塗上黑色。', r'Explain why the pipes are painted black.',
       r'黑色是良好的輻射發射體，\quad 1\\ 令散熱管以輻射散失能量較快。 \quad 1', r'Black is a good emitter of radiation, \quad 1\\ so the pipes lose energy by radiation faster. \quad 1', '1+1'),
     P(1, 2, r'裝上許多薄金屬片有甚麼作用？', r'What is the purpose of the many thin metal fins?',
       r'增加表面面積，令散失能量較快。 \quad 1', r'They increase the surface area so energy is lost faster. \quad 1', '1'),
     P(2, 2, r'說明為何雪櫃背後與牆之間要留有空隙。', r'Explain why there should be a gap between the back of the refrigerator and the wall.',
       r'散熱管附近的空氣受熱上升，冷空氣從下方補充，形成對流，\quad 1\\ 把能量帶走；沒有空隙便會阻礙對流。 \quad 1',
       r'Air near the pipes is heated and rises, cooler air moves in from below, forming convection currents \quad 1\\ that carry energy away; without a gap convection is hindered. \quad 1', '1+1')]))

# RQ7 中：冷飲 鋁箔 vs 黑色
_t7 = [0, 5, 10, 15, 20]
_F7 = [5, 7, 9, 10, 12]; _K7 = [5, 10, 14, 18, 21]
Q.append(sq(2,
    r'兩個相同的鋁罐盛有相同質量的 5 °C 冷飲，放在陽光下。罐 F 用光亮的鋁箔包住，罐 K 塗上啞黑色。水溫紀錄如下。',
    r'Two identical aluminium cans contain the same mass of cold drink at 5 °C and are placed in sunlight. Can F is wrapped in shiny aluminium foil and can K is painted matt black. The temperatures are recorded as follows.',
    [P(2, 2, r'求 20 分鐘內兩罐冷飲的溫度上升。', r'Find the temperature rise of each drink in 20 minutes.',
       r'F：$%d-%d=%d$ °C \quad 1A\\ K：$%d-%d=%d$ °C \quad 1A' % (_F7[-1], _F7[0], _F7[-1] - _F7[0], _K7[-1], _K7[0], _K7[-1] - _K7[0]),
       r'F: $%d-%d=%d$ °C \quad 1A\\ K: $%d-%d=%d$ °C \quad 1A' % (_F7[-1], _F7[0], _F7[-1] - _F7[0], _K7[-1], _K7[0], _K7[-1] - _K7[0]), '1A+1A'),
     P(2, 2, r'解釋為何 F 能使冷飲保持清涼較久。', r'Explain why F keeps the drink cool for longer.',
       r'光亮的鋁箔是良好的反射體，\quad 1\\ 把大部分陽光的輻射反射走，吸收較少能量。 \quad 1', r'Shiny foil is a good reflector, \quad 1\\ so it reflects most of the solar radiation and absorbs less energy. \quad 1', '1+1'),
     P(1, 2, r'有人說「黑色罐令冷飲變熱」。指出這句說法的不足之處。', r'Someone says "the black can makes the drink hot". Point out what is inaccurate about this statement.',
       r'黑色罐本身不產生能量，只是吸收陽光的輻射較快。 \quad 1', r'The black can produces no energy itself; it only absorbs solar radiation faster. \quad 1', '1')],
    fig_zh=ttab('zh', _t7, [('F 的溫度 / °C', _F7), ('K 的溫度 / °C', _K7)]),
    fig_en=ttab('en', _t7, [('Temp. of F / °C', _F7), ('Temp. of K / °C', _K7)])))

# RQ8 易：太陽輻射到地球
Q.append(sq(1,
    r'太陽的能量穿過太空到達地球。',
    r'Energy from the Sun travels through space to reach the Earth.',
    [P(1, 1, r'能量以哪種方式由太陽傳到地球？', r'By which process does the energy travel from the Sun to the Earth?',
       r'輻射 \quad 1', r'Radiation \quad 1', '1'),
     P(2, 2, r'解釋為何能量不能以傳導或對流由太陽傳到地球。', r'Explain why the energy cannot reach the Earth by conduction or convection.',
       r'太陽與地球之間的太空大部分是真空，\quad 1\\ 傳導和對流都需要介質（粒子），輻射則不需要。 \quad 1', r'The space between the Sun and the Earth is mostly a vacuum; \quad 1\\ conduction and convection need a medium (particles) but radiation does not. \quad 1', '1+1'),
     P(1, 1, r'寫出由太陽傳來、令我們感到溫暖的主要電磁輻射。', r'Name the main electromagnetic radiation from the Sun that makes us feel warm.',
       r'紅外線 \quad 1', r'Infrared \quad 1', '1')]))

# RQ9 難：升溫曲線
Q.append(sq(3,
    r'圖示兩個相同的金屬罐 X 和 Y 在陽光下的水溫–時間圖。兩罐盛有相同質量的水，一個啞黑色，一個光亮銀色。',
    r'The graph shows the water temperature against time for two identical metal cans X and Y in sunlight. They contain the same mass of water; one is matt black and the other shiny silver.',
    [P(2, 1, r'從圖中讀出 X 和 Y 最後的穩定溫度。', r'From the graph, read the final steady temperatures of X and Y.',
       r'X：約 57 °C（56–58 °C） \quad 1A\\ Y：約 38 °C（37–39 °C） \quad 1A', r'X: about 57 °C (56–58 °C) \quad 1A\\ Y: about 38 °C (37–39 °C) \quad 1A', '1A+1A'),
     P(1, 1, r'哪一個罐是啞黑色？', r'Which can is matt black?', r'X \quad 1', r'X \quad 1', '1'),
     P(2, 3, r'解釋為何 X 的溫度最後不再上升。', r'Explain why the temperature of X finally stops rising.',
       r'X 越熱，以輻射等方式散失能量越快；\quad 1\\ 最後每秒散失的能量等於每秒吸收的能量。 \quad 1', r'As X gets hotter it loses energy faster (by radiation etc.); \quad 1\\ finally the energy lost per second equals the energy absorbed per second. \quad 1', '1+1'),
     P(2, 2, r'若當天有雲，陽光較弱，預測 X 的曲線會怎樣改變。', r'If the day is cloudy and sunlight is weaker, predict how the curve for X would change.',
       r'升溫較慢（起初較不陡），\quad 1\\ 最後的穩定溫度較低。 \quad 1', r'It rises more slowly (less steep at first) \quad 1\\ and reaches a lower steady temperature. \quad 1', '1+1')],
    fig_zh=fig_graph('zh', [(_pb, 'X', (30, 57.2), 'above'), (_ps, 'Y', (30, 38.2), 'above')], 40, 20, 60, 4, 4, cell=0.45),
    fig_en=fig_graph('en', [(_pb, 'X', (30, 57.2), 'above'), (_ps, 'Y', (30, 38.2), 'above')], 40, 20, 60, 4, 4, cell=0.45)))

# RQ10 易：用手感受萊斯利立方體
Q.append(sq(1,
    r'一名學生把手背放在萊斯利立方體（盛有熱水）每一面前約 5 cm 處，比較感覺。立方體的四面是啞黑色、光亮黑色、啞白色和光亮銀色。',
    r'A student holds the back of her hand about 5 cm in front of each face of a Leslie cube filled with hot water and compares the feeling. The four faces are matt black, shiny black, matt white and shiny silver.',
    [P(1, 1, r'在哪一面前，手背感到最暖？', r'In front of which face does her hand feel warmest?', r'啞黑色 \quad 1', r'Matt black \quad 1', '1'),
     P(1, 2, r'為何手背不可以接觸立方體？', r'Why must her hand not touch the cube?', r'接觸時能量會以傳導傳到手，便不是只比較輻射。 \quad 1', r'If touching, energy would be conducted to the hand, so it would no longer compare radiation only. \quad 1', '1'),
     P(1, 2, r'為何用紅外線探測器比用手更好？', r'Why is an infrared detector better than a hand?', r'探測器給出數值讀數，比手的感覺客觀／準確。 \quad 1', r'The detector gives numerical readings, which are more objective/accurate than feeling. \quad 1', '1')]))

# RQ11 中：戶外暖爐
Q.append(sq(2,
    r'餐廳的戶外暖爐有一條很熱的發熱管，發熱管上方有一個傘形的光亮金屬反射罩。即使有風，坐在暖爐下的人仍感到溫暖。',
    r'An outdoor patio heater in a restaurant has a very hot heating tube with an umbrella-shaped shiny metal reflector above it. Even on a windy day, people sitting under the heater feel warm.',
    [P(2, 2, r'解釋為何反射罩要光亮。', r'Explain why the reflector is shiny.',
       r'光亮表面是良好的反射體，\quad 1\\ 把向上的紅外線反射向下，到達坐着的人。 \quad 1', r'A shiny surface is a good reflector, \quad 1\\ reflecting upward-going infrared down towards the people. \quad 1', '1+1'),
     P(2, 3, r'解釋為何有風時，人主要靠輻射而不是對流取暖。', r'Explain why, on a windy day, the people are warmed mainly by radiation rather than convection.',
       r'受熱的空氣會上升／被風吹走，不能到達下方的人；\quad 1\\ 紅外線則直接由發熱管射到人，不受空氣流動影響。 \quad 1',
       r'Heated air rises / is blown away and does not reach the people below; \quad 1\\ infrared travels directly from the tube to the people and is not affected by air movement. \quad 1', '1+1')]))

# RQ12 中：三色罐
_t12 = [24, 24, 24]; _f12 = [43, 30, 33]
Q.append(sq(2,
    r'一名學生把三個相同的金屬罐 J、K、L 分別塗上啞黑色、光亮銀色和啞白色，盛入相同質量、24 °C 的水，蓋上蓋，放在陽光下 15 分鐘。結果如下表。',
    r'A student paints three identical metal cans J, K and L matt black, shiny silver and matt white respectively. Each holds the same mass of water at 24 °C, has a lid and is left in sunlight for 15 minutes. The results are shown in the table.',
    [P(1, 1, r'按吸收輻射的能力，由好至差排列三個罐。', r'Arrange the three cans in order of their ability to absorb radiation, from best to poorest.',
       r'J、L、K \quad 1', r'J, L, K \quad 1', '1'),
     P(2, 2, r'該學生說「只有顏色會影響表面吸收輻射的能力」。用 K 和 L 的結果評論這句說法。', r'The student says "only colour affects how well a surface absorbs radiation". Comment on this using the results for K and L.',
       r'K（銀色）和 L（白色）都是淺色，但 K 吸收較少，\quad 1\\ 因為 K 光亮而 L 啞，所以表面的光亮程度（質地）也有影響，說法不正確。 \quad 1',
       r'K (silver) and L (white) are both light-coloured, but K absorbs less \quad 1\\ because K is shiny and L is dull, so the texture (shininess) also matters; the statement is incorrect. \quad 1', '1+1'),
     P(2, 2, r'寫出兩個在這實驗中要保持不變的量。', r'State two quantities that must be kept constant in this experiment.',
       r'水的質量、初溫、罐的大小／物料、放在陽光下的時間、罐的位置（同一地方）（任何兩項） \quad 1+1', r'Mass of water, initial temperature, size/material of can, time in sunlight, position (same place) (any two) \quad 1+1', '1+1')],
    fig_zh=tab([['罐', 'J（啞黑色）', 'K（光亮銀色）', 'L（啞白色）'], ['初溫 / °C'] + ['%d' % v for v in _t12], ['15 分鐘後的溫度 / °C'] + ['%d' % v for v in _f12]], '|l|c|c|c|'),
    fig_en=tab([['Can', 'J (matt black)', 'K (shiny silver)', 'L (matt white)'], ['Initial temp. / °C'] + ['%d' % v for v in _t12], ['Temp. after 15 min / °C'] + ['%d' % v for v in _f12]], '|l|c|c|c|')))

# RQ13 易：冰塊放在黑紙白紙上
_m13 = [6.5, 11.0]
Q.append(sq(1,
    r'兩塊相同的冰分別放在相同大小的黑紙和白紙上，放在同一盞紅外線燈下相同距離處。下表顯示冰完全熔化所需的時間。',
    r'Two identical ice cubes are placed on equal-sized sheets of black paper and white paper, at the same distance under the same infrared lamp. The table shows the time taken for each ice cube to melt completely.',
    [P(1, 1, r'哪一塊冰較快熔化？', r'Which ice cube melts faster?', r'黑紙上的冰 \quad 1', r'The one on the black paper \quad 1', '1'),
     P(2, 2, r'解釋 (a) 的結果。', r'Explain the result in (a).',
       r'黑紙是較好的輻射吸收體，吸收紅外線較快而變暖，\quad 1\\ 再以傳導把能量傳給冰。 \quad 1', r'Black paper is a better absorber, absorbs infrared faster and warms up, \quad 1\\ then conducts energy to the ice. \quad 1', '1+1'),
     P(1, 1, r'黑紙上的冰比白紙上的冰早熔化多少分鐘？', r'How many minutes earlier does the ice on the black paper melt?',
       r'$%s-%s=%s$ min \quad 1' % (g(_m13[1], 3), g(_m13[0], 2), g(_m13[1] - _m13[0], 2)), r'$%s-%s=%s$ min \quad 1' % (g(_m13[1], 3), g(_m13[0], 2), g(_m13[1] - _m13[0], 2)), '1')],
    fig_zh=tab([['紙', '黑紙', '白紙'], ['熔化時間 / min', g(_m13[0], 2), g(_m13[1], 3)]], '|l|c|c|'),
    fig_en=tab([['Paper', 'black', 'white'], ['Melting time / min', g(_m13[0], 2), g(_m13[1], 3)]], '|l|c|c|')))

# RQ14 中：白色屋頂
Q.append(sq(2,
    r'在一些炎熱的地方，人們把屋頂塗成白色，令屋內較涼。',
    r'In some hot places, people paint their roofs white to keep the houses cooler inside.',
    [P(2, 2, r'解釋為何白色屋頂可以令屋內在日間較涼。', r'Explain why a white roof keeps the house cooler during the day.',
       r'白色是較差的吸收體／較好的反射體，\quad 1\\ 反射大部分陽光的輻射，屋頂吸收的能量較少，傳入屋內的能量也較少。 \quad 1',
       r'White is a poorer absorber / better reflector, \quad 1\\ reflecting most solar radiation, so the roof absorbs less energy and less passes into the house. \quad 1', '1+1'),
     P(2, 2, r'在晚上，白色屋頂以輻射散失能量比黑色屋頂慢（溫度相同時）。這在寒冷的晚上有甚麼影響？解釋你的答案。', r'At night, a white roof loses energy by radiation more slowly than a black roof (at the same temperature). What is the effect of this on a cold night? Explain.',
       r'屋內散失能量較慢，所以晚上屋內較暖。 \quad 1\\ 因為白色是較差的發射體。 \quad 1', r'The house loses energy more slowly, so it stays warmer at night \quad 1\\ because white is a poorer emitter. \quad 1', '1+1')]))

# RQ15 難：真空中的球
Q.append(sq(3,
    r'兩個相同的金屬球，一個啞黑色，一個光亮銀色，加熱至 70 °C 後用絕緣線吊在一個已抽成真空的容器內，如圖所示。容器壁保持在 20 °C。',
    r'Two identical metal spheres, one matt black and one shiny silver, are heated to 70 °C and hung by insulating threads inside an evacuated container, as shown. The walls of the container are kept at 20 °C.',
    [P(2, 2, r'解釋為何兩球都只能以輻射散失能量。', r'Explain why both spheres can lose energy only by radiation.',
       r'容器內是真空，沒有空氣，所以沒有對流（及經空氣的傳導）；\quad 1\\ 絕緣線是不良導體，經線的傳導可以忽略。 \quad 1', r'The container is a vacuum with no air, so there is no convection (or conduction through air); \quad 1\\ the insulating thread is a poor conductor, so conduction along it is negligible. \quad 1', '1+1'),
     P(1, 1, r'哪一個球冷卻得較快？', r'Which sphere cools faster?', r'啞黑色的球 \quad 1', r'The matt black sphere \quad 1', '1'),
     P(2, 3, r'若容器壁改為保持在 70 °C，預測啞黑色球的溫度會怎樣，並解釋。', r'If the walls were kept at 70 °C instead, predict what happens to the temperature of the matt black sphere. Explain.',
       r'溫度保持在 70 °C 不變。 \quad 1\\ 球每秒吸收容器壁的輻射等於每秒發射的輻射，沒有淨能量轉移。 \quad 1', r'It stays at 70 °C. \quad 1\\ The radiation absorbed from the walls per second equals the radiation emitted per second, so there is no net energy transfer. \quad 1', '1+1')],
    **F(fig_vac)))

# RQ16 中：探測器距離數據
_d16 = [5, 10, 15, 20]; _r16 = [9.6, 4.1, 2.3, 1.4]
Q.append(sq(2,
    r'一名學生把紅外線探測器放在萊斯利立方體啞黑色的一面前不同距離 $d$ 處，記錄電錶讀數，如下表所示。',
    r'A student places an infrared detector at different distances $d$ in front of the matt black face of a Leslie cube and records the meter readings, as shown in the table.',
    [P(1, 1, r'描述讀數怎樣隨 $d$ 改變。', r'Describe how the reading changes with $d$.', r'$d$ 越大，讀數越小。 \quad 1', r'The reading decreases as $d$ increases. \quad 1', '1'),
     P(1, 2, r'在比較立方體四個面時，為何探測器與各面的距離要相同？', r'When comparing the four faces of the cube, why must the detector be at the same distance from each face?',
       r'距離本身會影響讀數，距離相同才可公平比較表面。 \quad 1', r'Distance itself affects the reading; only at equal distances can the surfaces be compared fairly. \quad 1', '1'),
     P(1, 1, r'若把探測器放在光亮銀色一面前 10 cm 處，讀數會大於、等於還是小於 4.1 mV？', r'If the detector is placed 10 cm in front of the shiny silver face, will the reading be greater than, equal to or less than 4.1 mV?',
       r'小於 4.1 mV \quad 1', r'Less than 4.1 mV \quad 1', '1')],
    fig_zh=tab([['$d$ / cm'] + ['%d' % v for v in _d16], ['讀數 / mV'] + ['%.1f' % v for v in _r16]], '|l|c|c|c|c|'),
    fig_en=tab([['$d$ / cm'] + ['%d' % v for v in _d16], ['Reading / mV'] + ['%.1f' % v for v in _r16]], '|l|c|c|c|c|')))

# RQ17 中：黑布白布包溫度計
_t17 = [0, 5, 10, 15]; _b17 = [25, 31, 35, 38]; _w17 = [25, 27, 29, 30]
Q.append(sq(2,
    r'兩支相同的溫度計，玻璃泡分別用黑布和白布包住，並排放在陽光下。讀數如下表。',
    r'Two identical thermometers have their bulbs wrapped in black cloth and white cloth respectively, and are placed side by side in sunlight. The readings are shown in the table.',
    [P(1, 1, r'15 分鐘後，兩支溫度計的讀數相差多少？', r'What is the difference between the two readings after 15 minutes?',
       r'$%d-%d=%d$ °C \quad 1' % (_b17[-1], _w17[-1], _b17[-1] - _w17[-1]), r'$%d-%d=%d$ °C \quad 1' % (_b17[-1], _w17[-1], _b17[-1] - _w17[-1]), '1'),
     P(2, 2, r'解釋為何用黑布包住的溫度計讀數較高。', r'Explain why the thermometer wrapped in black cloth reads higher.',
       r'黑布是較好的輻射吸收體，\quad 1\\ 每秒吸收較多陽光的能量。 \quad 1', r'Black cloth is a better absorber of radiation, \quad 1\\ absorbing more energy from sunlight per second. \quad 1', '1+1'),
     P(2, 2, r'日落後，哪一支溫度計的讀數下降較快？解釋。', r'After sunset, which thermometer’s reading falls faster? Explain.',
       r'用黑布包住的一支 \quad 1A\\ 黑布也是較好的發射體，以輻射散失能量較快（而且它開始時溫度較高）。 \quad 1', r'The one wrapped in black cloth \quad 1A\\ Black cloth is also a better emitter and loses energy by radiation faster (it also starts hotter). \quad 1', '1A+1')],
    fig_zh=ttab('zh', _t17, [('黑布 / °C', _b17), ('白布 / °C', _w17)]),
    fig_en=ttab('en', _t17, [('Black cloth / °C', _b17), ('White cloth / °C', _w17)])))

# RQ18 易：黑色及白色汽車
Q.append(sq(1,
    r'一輛黑色汽車和一輛白色汽車（型號相同）停在烈日下兩小時。',
    r'A black car and a white car (same model) are parked in strong sunlight for two hours.',
    [P(1, 1, r'哪一輛汽車的車廂較熱？', r'Which car has the hotter interior?', r'黑色汽車 \quad 1', r'The black car \quad 1', '1'),
     P(2, 2, r'解釋你的答案。', r'Explain your answer.',
       r'黑色車身是較好的輻射吸收體，\quad 1\\ 吸收較多陽光的能量，再傳入車廂。 \quad 1', r'The black body is a better absorber of radiation, \quad 1\\ absorbs more solar energy, which then passes into the interior. \quad 1', '1+1'),
     P(1, 2, r'建議一個減少車廂受熱的簡單方法。', r'Suggest a simple way to reduce heating of the interior.',
       r'在擋風玻璃後放光亮的反光遮陽板／停在陰影下（任何合理答案）。 \quad 1', r'Put a shiny reflective sunshade behind the windscreen / park in the shade (any reasonable answer). \quad 1', '1')]))

# RQ19 難：實驗設計評論
_t19 = [0, 10]; _x19 = [75, 60]; _y19 = [75, 66]
Q.append(sq(3,
    r'一名學生比較啞黑色罐 X 和光亮銀色罐 Y 散失能量的快慢。第一次實驗中，她把兩罐直接放在金屬枱面上，而且沒有加蓋，結果兩罐 10 分鐘後的溫度差不多。第二次實驗中，她作出改善，結果如下表。',
    r'A student compares how fast a matt black can X and a shiny silver can Y lose energy. In her first trial, she put both cans directly on a metal bench without lids, and the two temperatures after 10 minutes were nearly the same. In her second trial she improved the set-up, and the results are shown in the table.',
    [P(2, 2, r'解釋為何第一次實驗中把罐放在金屬枱面上會令兩罐結果相近。', r'Explain why placing the cans on a metal bench in the first trial made the results similar.',
       r'金屬是良好導體，大量能量經罐底以傳導散失，\quad 1\\ 掩蓋了兩罐以輻射散失能量的分別。 \quad 1', r'Metal is a good conductor, so much energy is lost by conduction through the base, \quad 1\\ masking the difference in radiation loss between the cans. \quad 1', '1+1'),
     P(2, 2, r'寫出第二次實驗中兩項合理的改善，並各說明作用。', r'State two reasonable improvements in the second trial and the purpose of each.',
       r'把罐放在隔熱墊上——減少傳導散失 \quad 1\\ 給罐加蓋——減少蒸發及對流散失 \quad 1', r'Put the cans on an insulating mat — reduces conduction loss \quad 1\\ Put lids on the cans — reduces evaporation and convection loss \quad 1', '1+1'),
     P(2, 2, r'根據下表，求 10 分鐘內 X 比 Y 多下降了多少 °C，並作出結論。', r'Using the table, find how many more °C X fell than Y in 10 minutes, and draw a conclusion.',
       r'$(%d-%d)-(%d-%d)=%d$ °C \quad 1A\\ 啞黑色表面以輻射散失能量較快。 \quad 1' % (_x19[0], _x19[1], _y19[0], _y19[1], (_x19[0] - _x19[1]) - (_y19[0] - _y19[1])),
       r'$(%d-%d)-(%d-%d)=%d$ °C \quad 1A\\ A matt black surface loses energy by radiation faster. \quad 1' % (_x19[0], _x19[1], _y19[0], _y19[1], (_x19[0] - _x19[1]) - (_y19[0] - _y19[1])), '1A+1',
       fig_zh=ttab('zh', _t19, [('X / °C', _x19), ('Y / °C', _y19)]),
       fig_en=ttab('en', _t19, [('X / °C', _x19), ('Y / °C', _y19)]))],
    **F(fig_cans_mat, [('black', 'X', 0.55), ('silver', 'Y', 0.7)])))

# RQ20 難：紅外線溫度計
Q.append(sq(3,
    r'紅外線溫度計（例如耳探溫度計）量度物體表面發出的紅外線，從而顯示溫度。',
    r'An infrared thermometer (e.g. an ear thermometer) measures the infrared emitted by the surface of an object and displays a temperature.',
    [P(1, 2, r'為何溫度越高，溫度計接收到的紅外線越多？', r'Why does the thermometer receive more infrared from a hotter object?',
       r'物體溫度越高，發射紅外線越快。 \quad 1', r'A hotter object emits infrared faster. \quad 1', '1'),
     P(2, 3, r'一名學生用紅外線溫度計量度兩個同為 80 °C 的水壺：一個啞黑色，一個光亮不銹鋼。光亮水壺的讀數低得多。解釋原因。', r'A student uses an infrared thermometer on two kettles, both at 80 °C: one matt black and one shiny stainless steel. The reading for the shiny kettle is much lower. Explain why.',
       r'光亮表面是較差的發射體，\quad 1\\ 在相同溫度下發出的紅外線較少，溫度計便顯示較低的溫度。 \quad 1', r'A shiny surface is a poorer emitter; \quad 1\\ at the same temperature it emits less infrared, so the thermometer shows a lower temperature. \quad 1', '1+1'),
     P(1, 2, r'建議一個方法，令紅外線溫度計量度光亮水壺時較準確。', r'Suggest a way to make the infrared thermometer reading for the shiny kettle more accurate.',
       r'在量度位置貼上一小塊啞黑色膠紙（或塗上啞黑色）再量度。 \quad 1', r'Stick a small piece of matt black tape (or paint a matt black patch) on the kettle and measure there. \quad 1', '1')]))

# =====================================================================
# 課題 rad：輻射 —— S 13
# =====================================================================
# RS1 易：火星
d_m = 2.3e11; t_m = d_m / c_
NUM['RS1'] = t_m
Q.append(s(1, 2, 3,
    r'太陽與火星相距約 $2.3\times10^{11}$ m。太陽的輻射以 $3.0\times10^{8}$ m s$^{-1}$ 在太空中傳播。求輻射由太陽到達火星所需的時間（以分鐘表示）。',
    r'The Sun is about $2.3\times10^{11}$ m from Mars. Radiation from the Sun travels through space at $3.0\times10^{8}$ m s$^{-1}$. Find the time taken for the radiation to reach Mars, in minutes.',
    r'$t=\dfrac{2.3\times10^{11}}{3.0\times10^{8}}=%s$ s \quad 1M\\ $=\dfrac{%s}{60}=%s$ min \quad 1A' % (g(t_m, 3), g(t_m, 3), g(t_m / 60, 3)),
    r'$t=\dfrac{2.3\times10^{11}}{3.0\times10^{8}}=%s$ s \quad 1M\\ $=\dfrac{%s}{60}=%s$ min \quad 1A' % (g(t_m, 3), g(t_m, 3), g(t_m / 60, 3))))

# RS2 易：平均升溫率
a2, b2, tm2 = 23, 51, 8
Q.append(s(1, 2, 2,
    r'一個啞黑色罐放在紅外線燈旁，罐內水溫在 %d 分鐘內由 %d °C 升至 %d °C。求水溫的平均上升率（以 °C min$^{-1}$ 表示）。' % (tm2, a2, b2),
    r'A matt black can is placed beside an infrared lamp. The water temperature in it rises from %d °C to %d °C in %d minutes. Find the average rate of rise of temperature in °C min$^{-1}$.' % (a2, b2, tm2),
    r'上升 $=%d-%d=%d$ °C \quad 1M\\ 平均上升率 $=\dfrac{%d}{%d}=%s$ °C min$^{-1}$ \quad 1A' % (b2, a2, b2 - a2, b2 - a2, tm2, g((b2 - a2) / tm2, 2)),
    r'Rise $=%d-%d=%d$ °C \quad 1M\\ Average rate $=\dfrac{%d}{%d}=%s$ °C min$^{-1}$ \quad 1A' % (b2, a2, b2 - a2, b2 - a2, tm2, g((b2 - a2) / tm2, 2))))

# RS3 易：倍數
xb, xs = 27, 9
Q.append(s(1, 2, 2,
    r'在同一盞燈下照射 15 分鐘後，啞黑色罐的水溫上升了 %d °C，光亮銀色罐（水的質量及初溫相同）只上升了 %d °C。啞黑色罐的溫度上升是光亮銀色罐的多少倍？兩罐的溫度上升相差多少？' % (xb, xs),
    r'After 15 minutes under the same lamp, the water in a matt black can rises by %d °C, while that in a shiny silver can (same mass and initial temperature) rises by only %d °C. How many times the rise of the silver can is the rise of the black can? What is the difference between the two rises?' % (xb, xs),
    r'$\dfrac{%d}{%d}=%d$ 倍 \quad 1A\\ 相差 $%d-%d=%d$ °C \quad 1A' % (xb, xs, xb // xs, xb, xs, xb - xs),
    r'$\dfrac{%d}{%d}=%d$ times \quad 1A\\ Difference $=%d-%d=%d$ °C \quad 1A' % (xb, xs, xb // xs, xb, xs, xb - xs)))

# RS4 中：太陽能板吸收
I4, A4, f4, t4 = 800, 1.5, 0.95, 10
E4 = f4 * I4 * A4 * t4 * 60
NUM['RS4'] = E4
Q.append(s(2, 3, 3,
    r'晴天時，陽光照射到太陽能熱水器集熱板的功率是每平方米 %d W。集熱板的面積是 %s m$^2$，表面啞黑色，吸收照射到它的輻射的 95\%%。求集熱板在 %d 分鐘內吸收的能量。' % (I4, g(A4, 2), t4),
    r'On a sunny day, solar radiation falls on the collector panel of a solar water heater at %d W per square metre. The panel has an area of %s m$^2$ and a matt black surface that absorbs 95\%% of the radiation falling on it. Find the energy absorbed by the panel in %d minutes.' % (I4, g(A4, 2), t4),
    r'吸收功率 $=0.95\times%d\times%s=%s$ W \quad 1M\\ $E=Pt=%s\times(%d\times60)$ \quad 1M\\ $=%s$ J \quad 1A' % (I4, g(A4, 2), g(f4 * I4 * A4, 3), g(f4 * I4 * A4, 3), t4, sci(E4, 3)),
    r'Power absorbed $=0.95\times%d\times%s=%s$ W \quad 1M\\ $E=Pt=%s\times(%d\times60)$ \quad 1M\\ $=%s$ J \quad 1A' % (I4, g(A4, 2), g(f4 * I4 * A4, 3), g(f4 * I4 * A4, 3), t4, sci(E4, 3))))

# RS5 中：救生毯反射
P5, f5, t5 = 110, 0.90, 30
E5 = P5 * f5 * t5 * 60
NUM['RS5'] = E5
Q.append(s(2, 2, 3,
    r'一名遇險者的身體以輻射方式向外發射能量的功率是 %d W。他用救生毯包住身體，救生毯光亮的一面把照射到它的輻射的 90\%% 反射回身體。求 %d 分鐘內救生毯反射回身體的能量。（假設身體發射的輻射全部照射到救生毯。）' % (P5, t5),
    r'A person in an emergency radiates energy from his body at %d W. He is wrapped in a survival blanket whose shiny side reflects 90\%% of the radiation falling on it back to the body. Find the energy reflected back to the body in %d minutes. (Assume all the radiation from the body falls on the blanket.)' % (P5, t5),
    r'反射功率 $=0.90\times%d=%s$ W \quad 1M\\ $E=%s\times%d\times60=%s$ J \quad 1A' % (P5, g(P5 * f5, 2), g(P5 * f5, 2), t5, sci(E5, 3)),
    r'Power reflected $=0.90\times%d=%s$ W \quad 1M\\ $E=%s\times%d\times60=%s$ J \quad 1A' % (P5, g(P5 * f5, 2), g(P5 * f5, 2), t5, sci(E5, 3))))

# RS6 中：紅外線燈
P6, f6, t6 = 250, 0.04, 5
E6 = P6 * f6 * t6 * 60
NUM['RS6'] = E6
Q.append(s(2, 2, 3,
    r'一盞 %d W 的紅外線燈放在一個啞黑色罐旁。罐只吸收了燈發出能量的 4\%%。求罐在 %d 分鐘內吸收的能量。' % (P6, t6),
    r'A %d W infrared lamp is placed beside a matt black can. The can absorbs only 4\%% of the energy given out by the lamp. Find the energy absorbed by the can in %d minutes.' % (P6, t6),
    r'吸收功率 $=0.04\times%d=%s$ W \quad 1M\\ $E=%s\times(%d\times60)=%s$ J \quad 1A' % (P6, g(P6 * f6, 2), g(P6 * f6, 2), t6, g(E6, 2)),
    r'Power absorbed $=0.04\times%d=%s$ W \quad 1M\\ $E=%s\times(%d\times60)=%s$ J \quad 1A' % (P6, g(P6 * f6, 2), g(P6 * f6, 2), t6, g(E6, 2))))

# RS7 易：萊斯利讀數比
rb7, rs7 = 9.6, 1.2
Q.append(s(1, 2, 2,
    r'在萊斯利立方體實驗中，探測器對着啞黑色面時讀數是 %s mV，對着光亮銀色面時是 %s mV（距離相同）。(i) 啞黑色面的讀數是光亮銀色面的多少倍？(ii) 哪一面是較好的發射體？' % (g(rb7, 2), g(rs7, 2)),
    r'In a Leslie cube experiment, the reading is %s mV when the detector faces the matt black face and %s mV when it faces the shiny silver face (same distance). (i) How many times the silver reading is the black reading? (ii) Which face is the better emitter?' % (g(rb7, 2), g(rs7, 2)),
    r'(i) $\dfrac{%s}{%s}=%s$ 倍 \quad 1A\\ (ii) 啞黑色面 \quad 1A' % (g(rb7, 2), g(rs7, 2), g(rb7 / rs7, 1)),
    r'(i) $\dfrac{%s}{%s}=%s$ times \quad 1A\\ (ii) The matt black face \quad 1A' % (g(rb7, 2), g(rs7, 2), g(rb7 / rs7, 1))))

# RS8 中：兩段時間平均下降率
_t8 = [0, 4, 8, 12]; _v8 = [80, 68, 60, 54]
r8a = (_v8[0] - _v8[1]) / 4; r8b = (_v8[2] - _v8[3]) / 4
Q.append(s(2, 3, 3,
    r'一個啞黑色罐內的熱水冷卻時的溫度紀錄如下：0 min：%d °C；4 min：%d °C；8 min：%d °C；12 min：%d °C。求 0–4 min 及 8–12 min 的平均下降率，並指出下降率怎樣改變。' % tuple(_v8),
    r'The temperature of hot water cooling in a matt black can is recorded: 0 min: %d °C; 4 min: %d °C; 8 min: %d °C; 12 min: %d °C. Find the average rates of fall for 0–4 min and 8–12 min, and state how the rate changes.' % tuple(_v8),
    r'0–4 min：$\dfrac{%d-%d}{4}=%s$ °C min$^{-1}$ \quad 1A\\ 8–12 min：$\dfrac{%d-%d}{4}=%s$ °C min$^{-1}$ \quad 1A\\ 下降率隨時間減小。 \quad 1' % (_v8[0], _v8[1], g(r8a, 2), _v8[2], _v8[3], g(r8b, 2)),
    r'0–4 min: $\dfrac{%d-%d}{4}=%s$ °C min$^{-1}$ \quad 1A\\ 8–12 min: $\dfrac{%d-%d}{4}=%s$ °C min$^{-1}$ \quad 1A\\ The rate of fall decreases with time. \quad 1' % (_v8[0], _v8[1], g(r8a, 2), _v8[2], _v8[3], g(r8b, 2))))

# RS9 中：多散失的能量
Pb9, Ps9, t9 = 15, 4, 20
E9 = (Pb9 - Ps9) * t9 * 60
NUM['RS9'] = E9
Q.append(s(2, 2, 3,
    r'兩個相同溫度的熱水罐，啞黑色罐以輻射散失能量的功率是 %d W，光亮銀色罐是 %d W。在 %d 分鐘內，啞黑色罐以輻射多散失了多少能量？（假設功率不變。）' % (Pb9, Ps9, t9),
    r'Two cans of hot water are at the same temperature. The matt black can loses energy by radiation at %d W and the shiny silver can at %d W. How much more energy does the matt black can lose by radiation in %d minutes? (Assume the powers stay constant.)' % (Pb9, Ps9, t9),
    r'相差功率 $=%d-%d=%d$ W \quad 1M\\ $E=%d\times%d\times60=%s$ J \quad 1A' % (Pb9, Ps9, Pb9 - Ps9, Pb9 - Ps9, t9, sci(E9, 3)),
    r'Difference in power $=%d-%d=%d$ W \quad 1M\\ $E=%d\times%d\times60=%s$ J \quad 1A' % (Pb9, Ps9, Pb9 - Ps9, Pb9 - Ps9, t9, sci(E9, 3))))

# RS10 難：太陽爐 時間
I10, A10, f10, E10 = 700, 0.80, 0.60, 2.0e5
P10 = I10 * A10 * f10; t10 = E10 / P10
NUM['RS10'] = (P10, t10)
Q.append(s(3, 3, 4,
    r'一個太陽爐的反射罩面積是 %s m$^2$，陽光照射到反射罩的功率是每平方米 %d W，其中 60\%% 被反射到啞黑色的鍋上並被吸收。鍋需要吸收 200 kJ 的能量。求所需時間（以分鐘表示）。' % (g(A10, 2), I10),
    r'A solar cooker has a reflector of area %s m$^2$. Solar radiation falls on it at %d W per square metre, and 60\%% of this is reflected onto a matt black pot and absorbed. The pot needs to absorb 200 kJ of energy. Find the time needed, in minutes.' % (g(A10, 2), I10),
    r'吸收功率 $=0.60\times%d\times%s=%s$ W \quad 1M\\ $t=\dfrac{E}{P}=\dfrac{200\times10^{3}}{%s}=%s$ s \quad 1M\\ $=%s$ min \quad 1A' % (I10, g(A10, 2), g(P10, 3), g(P10, 3), g(t10, 3), g(t10 / 60, 2)),
    r'Power absorbed $=0.60\times%d\times%s=%s$ W \quad 1M\\ $t=\dfrac{E}{P}=\dfrac{200\times10^{3}}{%s}=%s$ s \quad 1M\\ $=%s$ min \quad 1A' % (I10, g(A10, 2), g(P10, 3), g(P10, 3), g(t10, 3), g(t10 / 60, 2))))

# RS11 中：屋頂
I11, A11, fb, fw = 900, 50, 0.90, 0.30
dP11 = (fb - fw) * I11 * A11
NUM['RS11'] = dP11
Q.append(s(2, 3, 3,
    r'陽光照射到一個面積 %d m$^2$ 的屋頂的功率是每平方米 %d W。若屋頂是啞黑色，它吸收照射到的輻射的 90\%%；若塗成白色，只吸收 30\%%。把屋頂塗白後，屋頂吸收能量的功率減少了多少 kW？' % (A11, I11),
    r'Solar radiation falls on a roof of area %d m$^2$ at %d W per square metre. A matt black roof absorbs 90\%% of the radiation; if painted white, it absorbs only 30\%%. By how many kW is the power absorbed by the roof reduced after painting it white?' % (A11, I11),
    r'照射到屋頂的功率 $=%d\times%d=%s$ W \quad 1M\\ 減少 $=(0.90-0.30)\times%s$ \quad 1M\\ $=%s$ W $=%s$ kW \quad 1A' % (I11, A11, g(I11 * A11, 3), g(I11 * A11, 3), g(dP11, 3), g(dP11 / 1000, 2)),
    r'Power falling on the roof $=%d\times%d=%s$ W \quad 1M\\ Reduction $=(0.90-0.30)\times%s$ \quad 1M\\ $=%s$ W $=%s$ kW \quad 1A' % (I11, A11, g(I11 * A11, 3), g(I11 * A11, 3), g(dP11, 3), g(dP11 / 1000, 2))))

# RS12 中：衞星面板
I12, A12, f12 = 1360, 2.0, 0.25
P12 = I12 * A12 * f12; E12 = P12 * 3600
NUM['RS12'] = (P12, E12)
Q.append(s(2, 2, 3,
    r'在太空中，陽光照射到人造衞星一塊 %s m$^2$ 面板的功率是每平方米 %d W。面板包上光亮的金色薄膜，只吸收照射到它的輻射的 25\%%。求面板在 1 小時內吸收的能量。' % (g(A12, 2), I12),
    r'In space, sunlight falls on a %s m$^2$ panel of a satellite at %d W per square metre. The panel is covered with a shiny gold film and absorbs only 25\%% of the radiation falling on it. Find the energy absorbed by the panel in 1 hour.' % (g(A12, 2), I12),
    r'吸收功率 $=0.25\times%d\times%s=%s$ W \quad 1M\\ $E=%s\times3600=%s$ J \quad 1A' % (I12, g(A12, 2), g(P12, 3), g(P12, 3), sci(E12, 3)),
    r'Power absorbed $=0.25\times%d\times%s=%s$ W \quad 1M\\ $E=%s\times3600=%s$ J \quad 1A' % (I12, g(A12, 2), g(P12, 3), g(P12, 3), sci(E12, 3))))

# RS13 難：倍數比較冷卻時間
tb13, ts13 = 4.0, 9.5
Q.append(s(3, 3, 3,
    r'兩個相同的罐盛有相同質量的熱水，啞黑色罐的水溫由 70 °C 降至 60 °C 需時 %s min，光亮銀色罐需時 %s min。求兩罐在這段溫度範圍內的平均下降率，並計算啞黑色罐的平均下降率是光亮銀色罐的多少倍。' % (g(tb13, 2), g(ts13, 2)),
    r'Two identical cans contain the same mass of hot water. The water in the matt black can takes %s min to cool from 70 °C to 60 °C; that in the shiny silver can takes %s min. Find the average rate of fall of each can over this temperature range, and how many times the rate of the silver can is the rate of the black can.' % (g(tb13, 2), g(ts13, 2)),
    r'啞黑色：$\dfrac{10}{%s}=%s$ °C min$^{-1}$ \quad 1A\\ 光亮銀色：$\dfrac{10}{%s}=%s$ °C min$^{-1}$ \quad 1A\\ $\dfrac{%s}{%s}=%s$ 倍 \quad 1A' % (g(tb13, 2), g(10 / tb13, 3), g(ts13, 2), g(10 / ts13, 3), g(10 / tb13, 3), g(10 / ts13, 3), g(ts13 / tb13, 3)),
    r'Matt black: $\dfrac{10}{%s}=%s$ °C min$^{-1}$ \quad 1A\\ Shiny silver: $\dfrac{10}{%s}=%s$ °C min$^{-1}$ \quad 1A\\ $\dfrac{%s}{%s}=%s$ times \quad 1A' % (g(tb13, 2), g(10 / tb13, 3), g(ts13, 2), g(10 / ts13, 3), g(10 / tb13, 3), g(10 / ts13, 3), g(ts13 / tb13, 3))))

# =====================================================================
# 課題 rate：傳熱率與能量計算 —— MC 17
# =====================================================================
TP = 'rate'

# T1 易
Q.append(mc(1,
    r'下列哪一項等於 1 W？',
    r'Which of the following is equal to 1 W?',
    '1 J s$^{-1}$', ['1 J s', '1 J min$^{-1}$', '1 kJ s$^{-1}$'],
    r'功率是每秒轉移的能量，1 W $=$ 1 J s$^{-1}$。@1 是能量乘時間，不是功率單位；@2 是每分鐘 1 J，只有 $\frac{1}{60}$ W；@3 等於 1000 W。',
    r'Power is energy transferred per second: 1 W $=$ 1 J s$^{-1}$. @1 is energy multiplied by time, not a unit of power; @2 is 1 J per minute, only $\frac{1}{60}$ W; @3 equals 1000 W.'))

# T2 易
P2_, t2_ = 1.5e3, 20
E2_ = P2_ * t2_ * 60
NUM['T2'] = E2_
Q.append(mc(1,
    r'一部 1.5 kW 的電暖爐開了 %d 分鐘。它在這段時間內轉移了多少能量？' % t2_,
    r'A 1.5 kW electric heater is switched on for %d minutes. How much energy does it transfer in this time?' % t2_,
    S(E2_, 2) + ' J', [S(P2_ * t2_, 2) + ' J', S(1.5 * t2_ * 60, 2) + ' J', '30 J'],
    r'$E=Pt=1500\times(%d\times60)=%s$ J。@1：分鐘未轉為秒；@2：kW 未轉為 W；@3：兩者都沒有轉換。' % (t2_, sci(E2_, 2)),
    r'$E=Pt=1500\times(%d\times60)=%s$ J. @1: minutes not converted to seconds; @2: kW not converted to W; @3: neither converted.' % (t2_, sci(E2_, 2))))

# T3 易
E3_, t3_ = 54e3, 3
P3_ = E3_ / (t3_ * 60)
NUM['T3'] = P3_
Q.append(mc(1,
    r'一盞燈在 %d 分鐘內轉移了 54 kJ 的能量。它的功率是多少？' % t3_,
    r'A lamp transfers 54 kJ of energy in %d minutes. What is its power?' % t3_,
    '%s W' % g(P3_, 3), ['%s W' % g(E3_ / t3_, 3), '%s W' % g(54 / t3_, 2), '%s W' % g(54 / 180, 1)],
    r'$P=\dfrac{E}{t}=\dfrac{54000}{%d\times60}=%s$ W。@1：分鐘未轉為秒；@2：kJ 未轉為 J，分鐘也未轉為秒；@3：kJ 未轉為 J。' % (t3_, g(P3_, 3)),
    r'$P=\dfrac{E}{t}=\dfrac{54000}{%d\times60}=%s$ W. @1: minutes not converted to seconds; @2: neither kJ nor minutes converted; @3: kJ not converted to J.' % (t3_, g(P3_, 3))))

# T4 易：60 W 2 min
Q.append(mc(1,
    r'一盞 60 W 的紅外線燈開了 2 分鐘。它轉移了多少能量？',
    r'A 60 W infrared lamp is switched on for 2 minutes. How much energy does it transfer?',
    '%d J' % (60 * 120), ['120 J', '30 J', '%d J' % (60 * 60)],
    r'$E=Pt=60\times120=%d$ J。@1：分鐘未轉為秒；@2：把 $P$ 除以 $t$；@3：只計了 1 分鐘。' % (60 * 120),
    r'$E=Pt=60\times120=%d$ J. @1: minutes not converted; @2: $P$ divided by $t$; @3: only 1 minute counted.' % (60 * 120)))

# T5 中：表中平均下降率
_v5 = [90, 75]; t5_ = 5
r5 = (_v5[0] - _v5[1]) / t5_
Q.append(mc(2,
    r'一杯熱水的溫度在 %d 分鐘內由 %d °C 下降至 %d °C。這段時間內水溫的平均下降率是多少？' % (t5_, _v5[0], _v5[1]),
    r'The temperature of a cup of hot water falls from %d °C to %d °C in %d minutes. What is the average rate of fall of temperature in this period?' % (_v5[0], _v5[1], t5_),
    '%s °C min$^{-1}$' % g(r5, 2), ['%d °C min$^{-1}$' % (_v5[0] - _v5[1]), '%d °C min$^{-1}$' % (_v5[0] // t5_), '%s °C min$^{-1}$' % g(t5_ / (_v5[0] - _v5[1]), 2)],
    r'平均下降率 $=\dfrac{%d-%d}{%d}=%s$ °C min$^{-1}$。@1：沒有除以時間；@2：用了初溫除以時間；@3：把時間除以溫度變化。' % (_v5[0], _v5[1], t5_, g(r5, 2)),
    r'Average rate $=\dfrac{%d-%d}{%d}=%s$ °C min$^{-1}$. @1: not divided by time; @2: initial temperature divided by time; @3: time divided by temperature change.' % (_v5[0], _v5[1], t5_, g(r5, 2))))

# T6 中：散失功率
E6_, t6_ = 25.2e3, 7
P6_ = E6_ / (t6_ * 60)
NUM['T6'] = P6_
Q.append(mc(2,
    r'一壺熱水在 %d 分鐘內向周圍散失了 25.2 kJ 的能量。平均散失能量的功率是多少？' % t6_,
    r'A pot of hot water loses 25.2 kJ of energy to the surroundings in %d minutes. What is the average rate of energy loss?' % t6_,
    '%s W' % g(P6_, 2), ['%s W' % g(E6_ / t6_, 2), '%s W' % g(25.2 / 420, 2), S(E6_ * 420, 3) + ' W'],
    r'$P=\dfrac{25200}{%d\times60}=%s$ W。@1：分鐘未轉為秒；@2：kJ 未轉為 J；@3：把能量乘以時間。' % (t6_, g(P6_, 2)),
    r'$P=\dfrac{25200}{%d\times60}=%s$ W. @1: minutes not converted; @2: kJ not converted; @3: energy multiplied by time.' % (t6_, g(P6_, 2))))

# T7 中：真空瓶 6 小時
P7_, h7 = 2.5, 6
E7_ = P7_ * h7 * 3600
NUM['T7'] = E7_
Q.append(mc(2,
    r'一個真空瓶內的熱湯以平均 %s W 的功率散失能量。在 %d 小時內，熱湯散失了多少能量？' % (g(P7_, 2), h7),
    r'Hot soup in a vacuum flask loses energy at an average rate of %s W. How much energy does it lose in %d hours?' % (g(P7_, 2), h7),
    '%s kJ' % g(E7_ / 1000, 2), ['15 J', '900 J', '%s kJ' % g(E7_, 2)],
    r'$E=Pt=%s\times(%d\times3600)=%s$ J $=%s$ kJ。@1：時間沒有轉為秒；@2：只轉為分鐘（360 min）；@3：J 與 kJ 混淆。' % (g(P7_, 2), h7, g(E7_, 2), g(E7_ / 1000, 2)),
    r'$E=Pt=%s\times(%d\times3600)=%s$ J $=%s$ kJ. @1: time not converted to seconds; @2: converted only to minutes (360 min); @3: J and kJ confused.' % (g(P7_, 2), h7, g(E7_, 2), g(E7_ / 1000, 2))))

# T8 中：所需時間
P8_, E8_ = 2.0e3, 3.0e6
t8_ = E8_ / P8_
Q.append(mc(2,
    r'一部 2.0 kW 的電暖爐要轉移 3.0 MJ 的能量給房間，需時多少？',
    r'How long does a 2.0 kW electric heater take to transfer 3.0 MJ of energy to a room?',
    '%d min' % (t8_ / 60), ['%d min' % t8_, '1.5 min', '%s min' % g(t8_ / 3600, 2)],
    r'$t=\dfrac{E}{P}=\dfrac{3.0\times10^{6}}{2000}=%d$ s $=%d$ min。@1：把秒當作分鐘；@2：MJ 當作 kJ（$3000\div2000$）；@3：錯把秒數除以 3600 當作換算成分鐘。' % (t8_, t8_ / 60),
    r'$t=\dfrac{E}{P}=\dfrac{3.0\times10^{6}}{2000}=%d$ s $=%d$ min. @1: seconds taken as minutes; @2: MJ taken as kJ ($3000\div2000$); @3: seconds wrongly divided by 3600 to convert to minutes.' % (t8_, t8_ / 60)))

# T9 難：四個容器 初溫不同
_c9 = {'W': (90, 64), 'X': (82, 61), 'Y': (95, 71), 'Z': (85, 66)}
drops = {k: v[0] - v[1] for k, v in _c9.items()}
best = min(drops, key=drops.get)
NUM['T9'] = (drops, best)
Q.append(mc(3,
    r'一名學生用四個不同物料的杯 W、X、Y、Z 盛熱水（質量相同），放在同一房間 20 分鐘。由於倒水的時間不同，各杯的初溫不同。結果如下表。哪一個杯的保溫能力最好？',
    r'A student uses four cups W, X, Y and Z made of different materials to hold hot water (same mass) in the same room for 20 minutes. As the water was poured at different times, the initial temperatures differ. The results are shown in the table. Which cup keeps the water hot best?',
    'Z', ['W', 'X', 'Y'],
    r'比較溫度下降：W %d °C、X %d °C、Y %d °C、Z %d °C。Z 下降最少，而且它的初溫並非最低（初溫較高通常冷卻較快，X 初溫最低反而下降較多），所以 Z 保溫最好。@3：Y 的最後溫度最高，但它的初溫也最高，實際下降了 %d °C；@1 下降最多；@2 初溫最低，本應有利，但下降仍較多。' % (drops['W'], drops['X'], drops['Y'], drops['Z'], drops['Y']),
    r'Compare the falls: W %d °C, X %d °C, Y %d °C, Z %d °C. Z falls the least, and its initial temperature is not the lowest (a hotter start usually cools faster; X started lowest but still fell more), so Z keeps heat best. @3: Y has the highest final temperature, but it also started highest and actually fell by %d °C; @1 fell the most; @2 started lowest, which should help, yet fell more.' % (drops['W'], drops['X'], drops['Y'], drops['Z'], drops['Y']),
    letter='D',
    fig_zh=tab([['杯', 'W', 'X', 'Y', 'Z'], ['初溫 / °C'] + ['%d' % _c9[k][0] for k in 'WXYZ'], ['20 分鐘後 / °C'] + ['%d' % _c9[k][1] for k in 'WXYZ']], '|l|c|c|c|c|'),
    fig_en=tab([['Cup', 'W', 'X', 'Y', 'Z'], ['Initial temp. / °C'] + ['%d' % _c9[k][0] for k in 'WXYZ'], ['After 20 min / °C'] + ['%d' % _c9[k][1] for k in 'WXYZ']], '|l|c|c|c|c|')))

# 冷卻曲線（共用）
def _cc(T0, Tr, k, tmax, step=1):
    return [(t, Tr + (T0 - Tr) * math.exp(-k * t)) for t in range(0, tmax + 1, step)]


_c10 = _cc(90, 22, 0.08, 30)
GR10 = {L: fig_graph(L, [(_c10, '', (0, 0), 'above')], 30, 20, 90, 2, 10, cell=0.45, hline=(22, '')) for L in ('zh', 'en')}

# T10 中：冷卻曲線形狀
Q.append(mc(2,
    r'圖示一杯熱水在房間內冷卻時的溫度–時間圖。下列哪一項正確？',
    r'The graph shows the temperature–time graph of a cup of hot water cooling in a room. Which of the following is correct?',
    ('水溫下降得最快是在開始時，因為那時水與房間的溫度差最大。', 'The temperature falls fastest at the start because the temperature difference between the water and the room is largest then.'),
    [('水溫以均勻的速率下降，直至 0 °C。', 'The temperature falls at a steady rate until it reaches 0 °C.'),
     ('水溫下降得最快是在最後，因為水已經很少能量。', 'The temperature falls fastest at the end because the water has little energy left.'),
     ('曲線最後變平，是因為水停止發射紅外線。', 'The curve finally levels off because the water stops emitting infrared.')],
    r'曲線起初最陡，表示下降率最大；水溫越接近室溫（虛線，約 22 °C），溫度差越小，散失能量越慢，曲線變平。@1：下降率不均勻，而且最低只會降至室溫；@2 與曲線相反；@3：水仍發射紅外線，只是同時吸收的一樣多，淨轉移為零。',
    r'The curve is steepest at first, so the rate of fall is largest then; as the water approaches room temperature (dashed line, about 22 °C), the temperature difference becomes smaller, energy is lost more slowly and the curve levels off. @1: the rate is not steady and the water only cools to room temperature; @2 is the opposite of the graph; @3: the water still emits infrared but absorbs as much, so the net transfer is zero.',
    fig_zh=GR10['zh'], fig_en=GR10['en']))

# T11 中：兩條曲線 保溫較好
_c11a = _cc(85, 22, 0.035, 30); _c11b = _cc(85, 22, 0.085, 30)
Q.append(mc(2,
    r'兩個相同的杯盛有相同質量的 85 °C 熱水，杯 P 用棉花包住，杯 Q 沒有包住。圖中曲線 1 和曲線 2 顯示兩杯的水溫變化。下列哪一項正確？',
    r'Two identical cups contain the same mass of water at 85 °C. Cup P is wrapped in cotton wool and cup Q is not. Curves 1 and 2 in the graph show how the water temperatures change. Which of the following is correct?',
    ('曲線 1 屬於 P，因為棉花困住空氣，減少熱散失。', 'Curve 1 is for P because the cotton wool traps air and reduces heat loss.'),
    [('曲線 2 屬於 P，因為棉花吸收了水的熱。', 'Curve 2 is for P because the cotton wool absorbs heat from the water.'),
     ('曲線 1 屬於 Q，因為沒有包住的杯散熱較慢。', 'Curve 1 is for Q because an unwrapped cup loses heat more slowly.'),
     ('曲線 2 屬於 P，因為棉花令水較快到達室溫。', 'Curve 2 is for P because the cotton wool makes the water reach room temperature faster.')],
    r'曲線 1 下降較慢，所以是保溫較好的 P。棉花中困住的空氣是不良導體，又不能形成對流，減少熱散失。@1、@3 把曲線對調；@2 的理由也錯。',
    r'Curve 1 falls more slowly, so it belongs to P, which is better insulated. Air trapped in cotton wool is a poor conductor and cannot form convection currents, reducing heat loss. @1 and @3 swap the curves; @2 also has a wrong reason.',
    fig_zh=fig_graph('zh', [(_c11a, '1', (24, 50), 'above'), (_c11b, '2', (14, 30), 'above')], 30, 20, 90, 2, 10, cell=0.45),
    fig_en=fig_graph('en', [(_c11a, '1', (24, 50), 'above'), (_c11b, '2', (14, 30), 'above')], 30, 20, 90, 2, 10, cell=0.45)))

# T12 中：影響散熱快慢
Q.append(mcs(2,
    r'下列有關一杯熱水冷卻的敘述，哪些正確？\\(1) 同一杯水在 90 °C 時比在 50 °C 時散失能量較快。\\(2) 在較冷的房間內，水冷卻得較快。\\(3) 水溫以不變的速率下降。',
    r'Which of the following statements about a cup of hot water cooling are correct?\\(1) The same cup of water loses energy faster at 90 °C than at 50 °C.\\(2) The water cools faster in a colder room.\\(3) The temperature of the water falls at a constant rate.',
    '12', ['1', '2', '123'],
    r'散失能量的快慢取決於水與周圍的溫度差。(1) 90 °C 時溫度差較大，正確。(2) 房間較冷，溫度差較大，正確。(3) 錯誤：溫度差變小，下降率亦減少。',
    r'The rate of energy loss depends on the temperature difference with the surroundings. (1) At 90 °C the difference is larger: correct. (2) A colder room gives a larger difference: correct. (3) Wrong: as the difference decreases, the rate of fall decreases.'))

# T13 中：雙層玻璃節省
Pa13, Pb13, h13 = 3.6e3, 1.5e3, 8
E13 = (Pa13 - Pb13) * h13 * 3600
NUM['T13'] = E13
Q.append(mc(2,
    r'一間房的窗戶以 3.6 kW 的功率散失能量。換上雙層玻璃窗後，散失功率減至 1.5 kW。在 %d 小時內可以少散失多少能量？' % h13,
    r'The windows of a room lose energy at 3.6 kW. After double glazing is installed, the rate drops to 1.5 kW. How much less energy is lost in %d hours?' % h13,
    S(E13, 3) + ' J', [S((Pa13 - Pb13) * h13 * 60, 3) + ' J', S((Pa13 + Pb13) * h13 * 3600, 3) + ' J', S(Pb13 * h13 * 3600, 3) + ' J'],
    r'少散失的功率 $=3.6-1.5=2.1$ kW $=2100$ W；$E=2100\times(%d\times3600)=%s$ J。@1：小時只乘以 60；@2：把兩個功率相加；@3：只計了換窗後散失的能量。' % (h13, sci(E13, 3)),
    r'Reduction in power $=3.6-1.5=2.1$ kW $=2100$ W; $E=2100\times(%d\times3600)=%s$ J. @1: hours multiplied by 60 only; @2: the two powers added; @3: only the energy lost after double glazing.' % (h13, sci(E13, 3))))

# T14 難：兩部暖爐
PA, tA, PB, tB = 1.2e3, 15, 800, 25
EA, EB = PA * tA * 60, PB * tB * 60
NUM['T14'] = (EA, EB)
Q.append(mc(3,
    r'暖爐 A（1.2 kW）開了 %d 分鐘，暖爐 B（800 W）開了 %d 分鐘。下列哪一項正確？' % (tA, tB),
    r'Heater A (1.2 kW) is on for %d minutes and heater B (800 W) is on for %d minutes. Which of the following is correct?' % (tA, tB),
    ('B 轉移的能量較多，多 %s J。' % S(EB - EA, 2), 'B transfers more energy, by %s J.' % S(EB - EA, 2)),
    [('A 轉移的能量較多，多 %s J。' % S(EB - EA, 2), 'A transfers more energy, by %s J.' % S(EB - EA, 2)),
     ('B 轉移的能量較多，多 %s J。' % S(PB * tB - PA * tA, 2), 'B transfers more energy, by %s J.' % S(PB * tB - PA * tA, 2)),
     ('兩者轉移的能量相同。', 'Both transfer the same energy.')],
    r'$E_A=1200\times%d\times60=%s$ J，$E_B=800\times%d\times60=%s$ J，B 多 $%s$ J。@1：以為功率大的轉移較多；@2：分鐘未轉為秒；@3：功率和時間都不同，乘積並不相等。' % (tA, sci(EA, 2), tB, sci(EB, 2), sci(EB - EA, 2)),
    r'$E_A=1200\times%d\times60=%s$ J, $E_B=800\times%d\times60=%s$ J; B transfers $%s$ J more. @1: assumes the higher power transfers more; @2: minutes not converted to seconds; @3: power and time both differ and the products are not equal.' % (tA, sci(EA, 2), tB, sci(EB, 2), sci(EB - EA, 2))))

# T15 易：500 W 1 小時 kJ
Q.append(mc(1,
    r'一部 500 W 的電暖爐開了 1 小時。它轉移了多少 kJ 的能量？',
    r'A 500 W heater is on for 1 hour. How many kJ of energy does it transfer?',
    '1800 kJ', ['30 kJ', '500 kJ', S(1.8e6, 2) + ' kJ'],
    r'$E=500\times3600=1.8\times10^{6}$ J $=1800$ kJ。@1：用了 60 s；@2：以為 1 小時等於 1 s；@3：J 未轉為 kJ。',
    r'$E=500\times3600=1.8\times10^{6}$ J $=1800$ kJ. @1: 60 s used; @2: 1 hour taken as 1 s; @3: J not converted to kJ.'))

# T16 中：從圖讀平均下降率
_r16a = _c10[0][1]; _r16b = _c10[10][1]
r16 = (round(_r16a) - round(_r16b)) / 10
NUM['T16'] = (round(_r16a), round(_r16b), r16)
Q.append(mc(2,
    r'圖示一杯熱水的冷卻曲線。估計水溫在首 10 分鐘的平均下降率。',
    r'The graph shows the cooling curve of a cup of hot water. Estimate the average rate of fall of temperature in the first 10 minutes.',
    '%s °C min$^{-1}$' % g(r16, 2), ['%s °C min$^{-1}$' % g(round(_r16b) / 10, 2), '%s °C min$^{-1}$' % g(r16 / 60, 2), '%d °C min$^{-1}$' % (round(_r16a) - round(_r16b))],
    r'由圖讀出 0 min 時約 %d °C，10 min 時約 %d °C。平均下降率 $=\dfrac{%d-%d}{10}\approx%s$ °C min$^{-1}$。@1：用了 10 min 時的讀數除以時間；@2：再錯誤地除以 60；@3：沒有除以時間。' % (round(_r16a), round(_r16b), round(_r16a), round(_r16b), g(r16, 2)),
    r'From the graph: about %d °C at 0 min and about %d °C at 10 min. Average rate $=\dfrac{%d-%d}{10}\approx%s$ °C min$^{-1}$. @1: the reading at 10 min divided by time; @2: wrongly divided by 60 as well; @3: not divided by time.' % (round(_r16a), round(_r16b), round(_r16a), round(_r16b), g(r16, 2)),
    fig_zh=GR10['zh'], fig_en=GR10['en']))

# T17 難：暖爐令室溫穩定
Q.append(mcs(3,
    r'在冬天，一部 1.5 kW 的電暖爐開了很久後，房間的溫度保持在 20 °C 不變。下列哪些敘述正確？\\(1) 房間向外散失能量的功率約為 1.5 kW。\\(2) 若室外變得更冷，而暖爐功率不變，室溫會下降。\\(3) 室溫不變，表示暖爐已停止向房間轉移能量。',
    r'In winter, a 1.5 kW electric heater has been on for a long time and the room temperature stays constant at 20 °C. Which of the following statements are correct?\\(1) The room loses energy to the outside at about 1.5 kW.\\(2) If it becomes colder outside and the heater power is unchanged, the room temperature will fall.\\(3) The constant room temperature shows that the heater has stopped transferring energy to the room.',
    '12', ['1', '2', '123'],
    r'(1) 正確：溫度不變，表示每秒輸入的能量等於每秒散失的能量。(2) 正確：室外較冷，溫度差較大，散失加快，超過 1.5 kW，室溫便下降。(3) 錯誤：暖爐仍以 1.5 kW 供應能量，只是與散失率相等。',
    r'(1) Correct: a constant temperature means energy input per second equals energy lost per second. (2) Correct: a colder outside gives a larger temperature difference, so the loss exceeds 1.5 kW and the room cools. (3) Wrong: the heater still supplies 1.5 kW; it just equals the rate of loss.'))

# =====================================================================
# 課題 rate —— SQ 10
# =====================================================================
# TQ1 中：有蓋無蓋
_tq1 = [0, 2, 4, 6, 8, 10]
_L1 = cool(80, 23, 0.030, _tq1); _N1 = cool(80, 23, 0.055, _tq1)
NUM['TQ1'] = (_L1, _N1)
Q.append(sq(2,
    r'兩個相同的燒杯盛有相同質量的 80 °C 熱水，一個加蓋，一個沒有加蓋，放在同一房間冷卻。結果如下表。',
    r'Two identical beakers contain the same mass of water at 80 °C. One has a lid and the other has none. They cool in the same room. The results are shown in the table.',
    [P(2, 2, r'求 10 分鐘內兩杯水溫各下降了多少。', r'Find the fall in temperature of each beaker in 10 minutes.',
       r'有蓋：$%d-%d=%d$ °C \quad 1A\\ 沒有蓋：$%d-%d=%d$ °C \quad 1A' % (_L1[0], _L1[-1], _L1[0] - _L1[-1], _N1[0], _N1[-1], _N1[0] - _N1[-1]),
       r'With lid: $%d-%d=%d$ °C \quad 1A\\ Without lid: $%d-%d=%d$ °C \quad 1A' % (_L1[0], _L1[-1], _L1[0] - _L1[-1], _N1[0], _N1[-1], _N1[0] - _N1[-1]), '1A+1A'),
     P(1, 2, r'求有蓋燒杯在 10 分鐘內的平均下降率。', r'Find the average rate of fall for the beaker with a lid over the 10 minutes.',
       r'$\dfrac{%d}{10}=%s$ °C min$^{-1}$ \quad 1A' % (_L1[0] - _L1[-1], g((_L1[0] - _L1[-1]) / 10, 2)), r'$\dfrac{%d}{10}=%s$ °C min$^{-1}$ \quad 1A' % (_L1[0] - _L1[-1], g((_L1[0] - _L1[-1]) / 10, 2)), '1A'),
     P(2, 2, r'解釋為何加蓋可以減慢冷卻。', r'Explain why a lid slows down cooling.',
       r'蓋阻止熱的水蒸氣／熱空氣上升離開，減少對流散失；\quad 1\\ 也減少蒸發散失的能量。 \quad 1', r'The lid stops hot vapour/air rising away, reducing convection loss; \quad 1\\ it also reduces energy lost by evaporation. \quad 1', '1+1')],
    fig_zh=ttab('zh', _tq1, [('有蓋 / °C', _L1), ('沒有蓋 / °C', _N1)]),
    fig_en=ttab('en', _tq1, [('With lid / °C', _L1), ('Without lid / °C', _N1)])))

# TQ2 中：冷卻曲線讀圖
Q.append(sq(2,
    r'圖示一杯熱水在房間內冷卻的溫度–時間圖。',
    r'The graph shows the temperature–time graph of a cup of hot water cooling in a room.',
    [P(1, 1, r'讀出 4 分鐘時的水溫。', r'Read the water temperature at 4 minutes.', r'約 %d °C（±2 °C） \quad 1' % round(_c10[4][1]), r'About %d °C (±2 °C) \quad 1' % round(_c10[4][1]), '1'),
     P(1, 1, r'估計室溫。', r'Estimate the room temperature.', r'約 22 °C \quad 1', r'About 22 °C \quad 1', '1'),
     P(2, 3, r'解釋為何曲線越來越平。', r'Explain why the curve becomes less and less steep.',
       r'水溫越接近室溫，水與周圍的溫度差越小，\quad 1\\ 散失能量的速率越小，所以溫度下降越慢。 \quad 1', r'As the water approaches room temperature, the temperature difference becomes smaller, \quad 1\\ so the rate of energy loss decreases and the temperature falls more slowly. \quad 1', '1+1')],
    fig_zh=GR10['zh'], fig_en=GR10['en']))

# TQ3 易：電暖爐
P3q, t3q, E3q = 2.0e3, 30, 4.8e6
Q.append(sq(1,
    r'一部電暖爐的功率是 2.0 kW。',
    r'An electric heater has a power of 2.0 kW.',
    [P(2, 2, r'求電暖爐在 %d 分鐘內轉移的能量。' % t3q, r'Find the energy transferred by the heater in %d minutes.' % t3q,
       r'$E=Pt=2000\times(%d\times60)$ \quad 1M\\ $=%s$ J \quad 1A' % (t3q, sci(P3q * t3q * 60, 2)), r'$E=Pt=2000\times(%d\times60)$ \quad 1M\\ $=%s$ J \quad 1A' % (t3q, sci(P3q * t3q * 60, 2)), '1M+1A'),
     P(2, 2, r'電暖爐要轉移 4.8 MJ 的能量需時多少分鐘？', r'How many minutes does the heater take to transfer 4.8 MJ of energy?',
       r'$t=\dfrac{4.8\times10^{6}}{2000}=%d$ s \quad 1M\\ $=%d$ min \quad 1A' % (E3q / P3q, E3q / P3q / 60), r'$t=\dfrac{4.8\times10^{6}}{2000}=%d$ s \quad 1M\\ $=%d$ min \quad 1A' % (E3q / P3q, E3q / P3q / 60), '1M+1A')]))

# TQ4 難：四種隔熱物料
_m4 = {'J': (88, 70), 'K': (80, 66), 'L': (92, 69), 'M': (84, 72)}
dr4 = {k: v[0] - v[1] for k, v in _m4.items()}
b4 = min(dr4, key=dr4.get)
NUM['TQ4'] = (dr4, b4)
Q.append(sq(3,
    r'一名學生用四種物料 J、K、L、M 分別包住四個相同的燒杯，倒入相同質量的熱水，15 分鐘後再量水溫。結果如下表。',
    r'A student wraps four identical beakers with materials J, K, L and M, pours the same mass of hot water into each and measures the temperature again after 15 minutes. The results are shown in the table.',
    [P(2, 2, r'求每杯水在 15 分鐘內的溫度下降。', r'Find the fall in temperature of each beaker in 15 minutes.',
       r'J：%d °C；K：%d °C；L：%d °C；M：%d °C \quad 2A（全對 2 分，錯一個 1 分）' % (dr4['J'], dr4['K'], dr4['L'], dr4['M']), r'J: %d °C; K: %d °C; L: %d °C; M: %d °C \quad 2A (all correct 2, one wrong 1)' % (dr4['J'], dr4['K'], dr4['L'], dr4['M']), '2A'),
     P(1, 1, r'哪一種物料隔熱最好？', r'Which material is the best insulator?', r'%s（下降最少） \quad 1' % b4, r'%s (smallest fall) \quad 1' % b4, '1'),
     P(2, 3, r'該學生的實驗並不公平。指出問題所在，並解釋它怎樣影響結果。', r'The student’s experiment is not a fair test. Identify the problem and explain how it affects the results.',
       r'各杯水的初溫不同。 \quad 1\\ 初溫較高的水與室溫的溫度差較大，散失能量較快，即使物料相同也會下降較多。 \quad 1', r'The initial temperatures are different. \quad 1\\ Hotter water has a larger temperature difference with the room and loses energy faster, so it would fall more even with the same material. \quad 1', '1+1'),
     P(1, 2, r'寫出另一個要保持不變的量。', r'State one other quantity that must be kept constant.', r'物料的厚度／是否加蓋／燒杯放置的位置（任何一項） \quad 1', r'Thickness of material / whether there is a lid / position of the beaker (any one) \quad 1', '1')],
    fig_zh=tab([['物料', 'J', 'K', 'L', 'M'], ['初溫 / °C'] + ['%d' % _m4[k][0] for k in 'JKLM'], ['15 分鐘後 / °C'] + ['%d' % _m4[k][1] for k in 'JKLM']], '|l|c|c|c|c|'),
    fig_en=tab([['Material', 'J', 'K', 'L', 'M'], ['Initial temp. / °C'] + ['%d' % _m4[k][0] for k in 'JKLM'], ['After 15 min / °C'] + ['%d' % _m4[k][1] for k in 'JKLM']], '|l|c|c|c|c|')))

# TQ5 中：真空瓶 vs 普通杯
_tq5 = [0, 10, 20]; _V5 = [85, 83, 81]; _C5 = [85, 66, 53]
Pc5 = 12; Ec5 = Pc5 * 20 * 60
Q.append(sq(2,
    r'一個真空瓶和一個普通杯盛有相同質量的 85 °C 熱茶，結果如下表。',
    r'A vacuum flask and an ordinary cup contain the same mass of tea at 85 °C. The results are shown in the table.',
    [P(2, 2, r'求首 20 分鐘內兩者水溫的平均下降率。', r'Find the average rate of fall of temperature of each in the first 20 minutes.',
       r'真空瓶：$\dfrac{%d-%d}{20}=%s$ °C min$^{-1}$ \quad 1A\\ 普通杯：$\dfrac{%d-%d}{20}=%s$ °C min$^{-1}$ \quad 1A' % (_V5[0], _V5[-1], g((_V5[0] - _V5[-1]) / 20, 2), _C5[0], _C5[-1], g((_C5[0] - _C5[-1]) / 20, 2)),
       r'Flask: $\dfrac{%d-%d}{20}=%s$ °C min$^{-1}$ \quad 1A\\ Cup: $\dfrac{%d-%d}{20}=%s$ °C min$^{-1}$ \quad 1A' % (_V5[0], _V5[-1], g((_V5[0] - _V5[-1]) / 20, 2), _C5[0], _C5[-1], g((_C5[0] - _C5[-1]) / 20, 2)), '1A+1A'),
     P(2, 2, r'普通杯的熱茶在首 20 分鐘內平均以 %d W 散失能量。求這段時間散失的能量。' % Pc5, r'The tea in the cup loses energy at an average of %d W in the first 20 minutes. Find the energy lost in this time.' % Pc5,
       r'$E=Pt=%d\times(20\times60)$ \quad 1M\\ $=%s$ J \quad 1A' % (Pc5, sci(Ec5, 3)), r'$E=Pt=%d\times(20\times60)$ \quad 1M\\ $=%s$ J \quad 1A' % (Pc5, sci(Ec5, 3)), '1M+1A'),
     P(1, 2, r'真空瓶哪一部分主要減少以輻射散失的能量？', r'Which part of the vacuum flask mainly reduces energy loss by radiation?',
       r'鍍銀（光亮）的玻璃壁 \quad 1', r'The silvered (shiny) glass walls \quad 1', '1')],
    fig_zh=ttab('zh', _tq5, [('真空瓶 / °C', _V5), ('普通杯 / °C', _C5)]),
    fig_en=ttab('en', _tq5, [('Flask / °C', _V5), ('Cup / °C', _C5)])))

# TQ6 易：太陽能熱水器
I6q, A6q = 600, 2.5
P6q = I6q * A6q; E6q = P6q * 2 * 3600
NUM['TQ6'] = (P6q, E6q)
Q.append(sq(1,
    r'一個太陽能熱水器的集熱板面積是 %s m$^2$，每平方米吸收太陽輻射的功率是 %d W。' % (g(A6q, 2), I6q),
    r'The collector panel of a solar water heater has an area of %s m$^2$ and absorbs solar radiation at %d W per square metre.' % (g(A6q, 2), I6q),
    [P(1, 1, r'求集熱板吸收能量的總功率。', r'Find the total power absorbed by the panel.', r'$%d\times%s=%s$ W \quad 1A' % (I6q, g(A6q, 2), g(P6q, 3)), r'$%d\times%s=%s$ W \quad 1A' % (I6q, g(A6q, 2), g(P6q, 3)), '1A'),
     P(2, 2, r'求集熱板在 2 小時內吸收的能量，以 MJ 表示。', r'Find the energy absorbed in 2 hours, in MJ.',
       r'$E=%s\times(2\times3600)$ \quad 1M\\ $=%s$ J $=%s$ MJ \quad 1A' % (g(P6q, 3), sci(E6q, 3), g(E6q / 1e6, 3)), r'$E=%s\times(2\times3600)$ \quad 1M\\ $=%s$ J $=%s$ MJ \quad 1A' % (g(P6q, 3), sci(E6q, 3), g(E6q / 1e6, 3)), '1M+1A'),
     P(1, 2, r'為何集熱板塗上啞黑色？', r'Why is the panel painted matt black?', r'啞黑色是良好的輻射吸收體。 \quad 1', r'Matt black is a good absorber of radiation. \quad 1', '1')]))

# TQ7 難：屋子散熱
_h7 = {'roof': 1.2, 'walls': 0.9, 'win': 0.6, 'floor': 0.3}
Pt7 = sum(_h7.values()); h7q = 5
E7q = Pt7 * 1e3 * h7q * 3600; S7q = 0.6e3 * h7q * 3600
NUM['TQ7'] = (Pt7, E7q, S7q)
Q.append(sq(3,
    r'下表顯示在冬夜一間屋經各部分散失能量的功率。',
    r'The table shows the rates at which a house loses energy through its different parts on a winter night.',
    [P(1, 1, r'求散失能量的總功率。', r'Find the total rate of energy loss.', r'$1.2+0.9+0.6+0.3=%s$ kW \quad 1A' % g(Pt7, 2), r'$1.2+0.9+0.6+0.3=%s$ kW \quad 1A' % g(Pt7, 2), '1A'),
     P(2, 2, r'求 %d 小時內屋子散失的總能量。' % h7q, r'Find the total energy lost in %d hours.' % h7q,
       r'$E=%s\times10^{3}\times(%d\times3600)$ \quad 1M\\ $=%s$ J \quad 1A' % (g(Pt7, 2), h7q, sci(E7q, 3)), r'$E=%s\times10^{3}\times(%d\times3600)$ \quad 1M\\ $=%s$ J \quad 1A' % (g(Pt7, 2), h7q, sci(E7q, 3)), '1M+1A'),
     P(2, 2, r'在屋頂加裝隔熱層後，經屋頂散失的功率減半。求 %d 小時內節省的能量。' % h7q, r'After insulation is added to the roof, the loss through the roof is halved. Find the energy saved in %d hours.' % h7q,
       r'節省功率 $=\dfrac{1.2}{2}=0.6$ kW \quad 1M\\ $E=600\times(%d\times3600)=%s$ J \quad 1A' % (h7q, sci(S7q, 3)), r'Power saved $=\dfrac{1.2}{2}=0.6$ kW \quad 1M\\ $E=600\times(%d\times3600)=%s$ J \quad 1A' % (h7q, sci(S7q, 3)), '1M+1A'),
     P(1, 2, r'為何經屋頂散失的能量最多？', r'Why is the most energy lost through the roof?', r'屋內受熱的空氣上升（對流），聚集在屋頂附近。 \quad 1', r'Warm air inside rises (convection) and collects near the roof. \quad 1', '1')],
    fig_zh=tab([['部分', '屋頂', '牆', '窗', '地板'], ['散失功率 / kW', '1.2', '0.9', '0.6', '0.3']], '|l|c|c|c|c|'),
    fig_en=tab([['Part', 'roof', 'walls', 'windows', 'floor'], ['Rate of loss / kW', '1.2', '0.9', '0.6', '0.3']], '|l|c|c|c|c|')))

# TQ8 中：棉花包裹 曲線
Q.append(sq(2,
    r'兩個相同的杯盛有相同質量的 85 °C 熱水，杯 P 用棉花包住，杯 Q 沒有。圖中曲線 1 和曲線 2 顯示兩杯水溫的變化。',
    r'Two identical cups contain the same mass of water at 85 °C. Cup P is wrapped in cotton wool and cup Q is not. Curves 1 and 2 show how the water temperatures change.',
    [P(1, 1, r'哪一條曲線屬於 Q？', r'Which curve is for Q?', r'曲線 2 \quad 1', r'Curve 2 \quad 1', '1'),
     P(1, 1, r'從圖中讀出 10 分鐘時兩杯水溫的差。', r'From the graph, read the difference between the two temperatures at 10 minutes.',
       r'約 $%d-%d=%d$ °C（±3 °C） \quad 1' % (round(_c11a[10][1]), round(_c11b[10][1]), round(_c11a[10][1]) - round(_c11b[10][1])), r'About $%d-%d=%d$ °C (±3 °C) \quad 1' % (round(_c11a[10][1]), round(_c11b[10][1]), round(_c11a[10][1]) - round(_c11b[10][1])), '1'),
     P(2, 2, r'解釋棉花怎樣減少熱散失。', r'Explain how the cotton wool reduces heat loss.',
       r'棉花困住大量空氣，空氣是不良導體，減少傳導；\quad 1\\ 空氣被困住不能流動，減少對流。 \quad 1', r'Cotton wool traps a lot of air, a poor conductor, reducing conduction; \quad 1\\ the trapped air cannot move, reducing convection. \quad 1', '1+1')],
    fig_zh=fig_graph('zh', [(_c11a, '1', (24, 50), 'above'), (_c11b, '2', (14, 30), 'above')], 30, 20, 90, 2, 10, cell=0.45),
    fig_en=fig_graph('en', [(_c11a, '1', (24, 50), 'above'), (_c11b, '2', (14, 30), 'above')], 30, 20, 90, 2, 10, cell=0.45)))

# TQ9 易：爬蟲箱燈
P9q, h9q, P9b = 150, 10, 100
E9q = P9q * h9q * 3600; t9q = E9q / P9b / 3600
Q.append(sq(1,
    r'一盞 %d W 的紅外線燈裝在爬蟲箱上方，每天開 %d 小時。' % (P9q, h9q),
    r'A %d W infrared lamp is fitted above a reptile tank and is on for %d hours a day.' % (P9q, h9q),
    [P(2, 2, r'求燈每天轉移的能量，以 MJ 表示。', r'Find the energy transferred by the lamp each day, in MJ.',
       r'$E=%d\times(%d\times3600)=%s$ J \quad 1M\\ $=%s$ MJ \quad 1A' % (P9q, h9q, sci(E9q, 3), g(E9q / 1e6, 3)), r'$E=%d\times(%d\times3600)=%s$ J \quad 1M\\ $=%s$ MJ \quad 1A' % (P9q, h9q, sci(E9q, 3), g(E9q / 1e6, 3)), '1M+1A'),
     P(2, 2, r'若改用 %d W 的燈，要轉移相同能量，每天要開多少小時？' % P9b, r'If a %d W lamp is used instead, how many hours a day must it be on to transfer the same energy?' % P9b,
       r'$t=\dfrac{%s}{%d}=%s$ s \quad 1M\\ $=%s$ h \quad 1A' % (sci(E9q, 3), P9b, sci(E9q / P9b, 3), g(t9q, 2)), r'$t=\dfrac{%s}{%d}=%s$ s \quad 1M\\ $=%s$ h \quad 1A' % (sci(E9q, 3), P9b, sci(E9q / P9b, 3), g(t9q, 2)), '1M+1A')]))

# TQ10 中：兩段時間下降率
_tq10 = [0, 5, 20, 25]; _v10 = cool(88, 24, 0.05, _tq10)
ra10 = (_v10[0] - _v10[1]) / 5; rb10 = (_v10[2] - _v10[3]) / 5
NUM['TQ10'] = (_v10, ra10, rb10)
Q.append(sq(2,
    r'一杯熱水在 24 °C 的房間內冷卻，部分紀錄如下表。',
    r'A cup of hot water cools in a room at 24 °C. Some of the readings are shown in the table.',
    [P(2, 2, r'求 0–5 min 及 20–25 min 的平均下降率。', r'Find the average rates of fall for 0–5 min and 20–25 min.',
       r'0–5 min：$\dfrac{%d-%d}{5}=%s$ °C min$^{-1}$ \quad 1A\\ 20–25 min：$\dfrac{%d-%d}{5}=%s$ °C min$^{-1}$ \quad 1A' % (_v10[0], _v10[1], g(ra10, 2), _v10[2], _v10[3], g(rb10, 2)),
       r'0–5 min: $\dfrac{%d-%d}{5}=%s$ °C min$^{-1}$ \quad 1A\\ 20–25 min: $\dfrac{%d-%d}{5}=%s$ °C min$^{-1}$ \quad 1A' % (_v10[0], _v10[1], g(ra10, 2), _v10[2], _v10[3], g(rb10, 2)), '1A+1A'),
     P(2, 2, r'解釋為何後段的下降率較小。', r'Explain why the rate of fall is smaller later.',
       r'後段水溫較低，與室溫的溫度差較小，\quad 1\\ 散失能量較慢。 \quad 1', r'Later the water is cooler, so the temperature difference with the room is smaller \quad 1\\ and energy is lost more slowly. \quad 1', '1+1'),
     P(1, 2, r'若在 10 °C 的房間重做實驗，預測 0–5 min 的下降率會怎樣。', r'If the experiment is repeated in a room at 10 °C, predict how the rate of fall for 0–5 min would change.',
       r'較大（溫度差較大）。 \quad 1', r'Larger (larger temperature difference). \quad 1', '1')],
    fig_zh=ttab('zh', _tq10, [('溫度 / °C', _v10)]), fig_en=ttab('en', _tq10, [('Temperature / °C', _v10)])))

# =====================================================================
# 課題 rate —— S 7
# =====================================================================
P1s, t1s = 1.8e3, 45
Q.append(s(1, 2, 2,
    r'一部 1.8 kW 的電暖爐開了 %d 分鐘。求它轉移的能量。' % t1s,
    r'A 1.8 kW electric heater is on for %d minutes. Find the energy it transfers.' % t1s,
    r'$E=Pt=1800\times(%d\times60)$ \quad 1M\\ $=%s$ J \quad 1A' % (t1s, sci(P1s * t1s * 60, 3)),
    r'$E=Pt=1800\times(%d\times60)$ \quad 1M\\ $=%s$ J \quad 1A' % (t1s, sci(P1s * t1s * 60, 3))))

E2s, t2s = 72e3, 4
Q.append(s(1, 2, 2,
    r'一個熱水袋在 %d 分鐘內向床鋪轉移了 72 kJ 的能量。求平均轉移能量的功率。' % t2s,
    r'A hot-water bottle transfers 72 kJ of energy to a bed in %d minutes. Find the average rate of energy transfer.' % t2s,
    r'$P=\dfrac{E}{t}=\dfrac{72\times10^{3}}{%d\times60}$ \quad 1M\\ $=%s$ W \quad 1A' % (t2s, g(E2s / (t2s * 60), 3)),
    r'$P=\dfrac{E}{t}=\dfrac{72\times10^{3}}{%d\times60}$ \quad 1M\\ $=%s$ W \quad 1A' % (t2s, g(E2s / (t2s * 60), 3))))

P3s, E3s = 500, 0.24e6
Q.append(s(1, 2, 2,
    r'一盞 %d W 的紅外線燈要轉移 0.24 MJ 的能量，需時多少分鐘？' % P3s,
    r'How many minutes does a %d W infrared lamp take to transfer 0.24 MJ of energy?' % P3s,
    r'$t=\dfrac{0.24\times10^{6}}{%d}=%d$ s \quad 1M\\ $=%d$ min \quad 1A' % (P3s, E3s / P3s, E3s / P3s / 60),
    r'$t=\dfrac{0.24\times10^{6}}{%d}=%d$ s \quad 1M\\ $=%d$ min \quad 1A' % (P3s, E3s / P3s, E3s / P3s / 60)))

a4s, b4s, t4s = 85, 61, 8
Q.append(s(2, 2, 2,
    r'一碗湯在 %d 分鐘內由 %d °C 降至 %d °C，再過 %d 分鐘降至 47 °C。求兩段時間的平均下降率，並比較。' % (t4s, a4s, b4s, t4s),
    r'A bowl of soup cools from %d °C to %d °C in %d minutes, and then to 47 °C in the next %d minutes. Find the average rate of fall in each period and compare them.' % (a4s, b4s, t4s, t4s),
    r'第一段：$\dfrac{%d-%d}{%d}=%s$ °C min$^{-1}$；第二段：$\dfrac{%d-47}{%d}=%s$ °C min$^{-1}$ \quad 1A\\ 第二段較慢（溫度差較小）。 \quad 1' % (a4s, b4s, t4s, g((a4s - b4s) / t4s, 2), b4s, t4s, g((b4s - 47) / t4s, 2)),
    r'First: $\dfrac{%d-%d}{%d}=%s$ °C min$^{-1}$; second: $\dfrac{%d-47}{%d}=%s$ °C min$^{-1}$ \quad 1A\\ The second is slower (smaller temperature difference). \quad 1' % (a4s, b4s, t4s, g((a4s - b4s) / t4s, 2), b4s, t4s, g((b4s - 47) / t4s, 2))))

P5s, h5s = 450, 10
Q.append(s(2, 2, 3,
    r'一扇窗戶在晚上以 %d W 的功率散失能量。求 %d 小時內經窗戶散失的能量（以 MJ 表示）。' % (P5s, h5s),
    r'A window loses energy at %d W at night. Find the energy lost through the window in %d hours, in MJ.' % (P5s, h5s),
    r'$E=%d\times(%d\times3600)=%s$ J \quad 1M\\ $=%s$ MJ \quad 1A' % (P5s, h5s, sci(P5s * h5s * 3600, 3), g(P5s * h5s * 3600 / 1e6, 3)),
    r'$E=%d\times(%d\times3600)=%s$ J \quad 1M\\ $=%s$ MJ \quad 1A' % (P5s, h5s, sci(P5s * h5s * 3600, 3), g(P5s * h5s * 3600 / 1e6, 3))))

Pc6, Pf6, h6s = 18, 6, 2
E6s = (Pc6 - Pf6) * h6s * 3600
Q.append(s(3, 3, 3,
    r'普通杯中的熱湯以 %d W 散失能量，保溫壺中的熱湯以 %d W 散失能量（假設功率不變）。用保溫壺盛湯 %d 小時，可以少散失多少 kJ 的能量？' % (Pc6, Pf6, h6s),
    r'Hot soup in an ordinary cup loses energy at %d W; in an insulated flask it loses energy at %d W (assume constant). How many kJ less energy is lost if the soup is kept in the flask for %d hours?' % (Pc6, Pf6, h6s),
    r'相差功率 $=%d-%d=%d$ W \quad 1M\\ $E=%d\times(%d\times3600)=%s$ J \quad 1M\\ $=%s$ kJ \quad 1A' % (Pc6, Pf6, Pc6 - Pf6, Pc6 - Pf6, h6s, g(E6s, 3), g(E6s / 1000, 3)),
    r'Difference in power $=%d-%d=%d$ W \quad 1M\\ $E=%d\times(%d\times3600)=%s$ J \quad 1M\\ $=%s$ kJ \quad 1A' % (Pc6, Pf6, Pc6 - Pf6, Pc6 - Pf6, h6s, g(E6s, 3), g(E6s / 1000, 3))))

P7s, f7s, t7s = 2.5e3, 0.60, 15
E7s = P7s * f7s * t7s * 60
Q.append(s(2, 2, 3,
    r'一部 2.5 kW 的輻射式暖爐，有 60\%% 的輸出以輻射射向坐在前面的人。求 %d 分鐘內射向這些人的能量。' % t7s,
    r'A 2.5 kW radiant heater sends 60\%% of its output as radiation towards the people sitting in front of it. Find the energy sent towards them in %d minutes.' % t7s,
    r'功率 $=0.60\times2500=%d$ W \quad 1M\\ $E=%d\times(%d\times60)=%s$ J \quad 1A' % (P7s * f7s, P7s * f7s, t7s, sci(E7s, 3)),
    r'Power $=0.60\times2500=%d$ W \quad 1M\\ $E=%d\times(%d\times60)=%s$ J \quad 1A' % (P7s * f7s, P7s * f7s, t7s, sci(E7s, 3))))


# ================= 自檢 =================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('rad', 'MC'): 33, ('rad', 'SQ'): 20, ('rad', 'S'): 13,
                           ('rate', 'MC'): 17, ('rate', 'SQ'): 10, ('rate', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert '@' not in q['why_zh'] + q['why_en'], i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    for opts, cor, letter in CHECK:
        assert opts['ABCD'.index(letter)] == cor, (opts, cor, letter)
    # 數值重算
    assert abs(NUM['t_se'] - 500) < 1e-9
    assert abs(NUM['RS4'] - 684000) < 1e-6 and abs(NUM['RS5'] - 178200) < 1e-6 and abs(NUM['RS6'] - 3000) < 1e-9
    assert abs(NUM['RS9'] - 13200) < 1e-9 and abs(NUM['RS10'][0] - 336) < 1e-9 and abs(NUM['RS11'] - 27000) < 1e-6
    assert abs(NUM['T2'] - 1.8e6) < 1e-6 and abs(NUM['T3'] - 300) < 1e-9 and abs(NUM['T6'] - 60) < 1e-9
    assert abs(NUM['T7'] - 54000) < 1e-9 and abs(NUM['T13'] - 6.048e7) < 1 and NUM['T9'][1] == 'Z'
    assert NUM['TQ4'][1] == 'M' and abs(NUM['TQ7'][0] - 3.0) < 1e-9
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or any(p.get('fig_zh') for p in q['parts'])))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
