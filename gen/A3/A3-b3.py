# A3 新題 批次 A3-b3：混合與熱平衡（mix）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math, random
from figlib import thermometer, bulb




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
CWZ = '（水的比熱容量 = 4200 ' + UC + '）'
CWE = ' (Specific heat capacity of water = 4200 ' + UC + '.)'
NLZ = '假設沒有熱散失。'
NLE = 'Assume no heat loss.'
CW = 4200


def cz(name, c):
    return '%s的比熱容量 = %s %s' % (name, c, UC)


def ce(name, c):
    return 'specific heat capacity of %s = %s %s' % (name, c, UC)


# ================= 圖 =================
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
def fig_graph(L, curves, xmax, ylo, yhi, xstep, ystep, xlab, ylab, cell=0.5, xlab_every=2, ylab_every=2,
              ylo_label=True, marks=None):
    """方格（正方形）線圖。curves: [(pts, label, (lx,ly), anchor, smooth)]"""
    nx = round(xmax / xstep); ny = round((yhi - ylo) / ystep)
    W_, H_ = nx * cell, ny * cell
    X = lambda v: v / xstep * cell
    Y = lambda v: (v - ylo) / ystep * cell
    b = r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (cell, W_, H_)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (W_ + 0.4, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (H_ + 0.4, ylab)
    for i in range(0, nx + 1, xlab_every):
        v = i * xstep
        b += r'\node[below,font=\footnotesize,inner sep=2pt] at (%.3f,0) {%s};' % (i * cell, ('%g' % v))
    for j in range(0, ny + 1, ylab_every):
        if j == 0 and not ylo_label:
            continue
        b += r'\node[left,font=\footnotesize,inner sep=2pt] at (0,%.3f) {%g};' % (j * cell, ylo + j * ystep)
    for pts, lab, lp, an, sm in curves:
        b += r'\draw[thick] plot%s coordinates {%s};' % ('[smooth]' if sm else '', ' '.join('(%.3f,%.3f)' % (X(a), Y(v)) for a, v in pts))
        if lab:
            b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (an, X(lp[0]), Y(lp[1]), lab)
    return T(b)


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
_rnd = random.Random(3303)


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


Q = []

#@@QUESTIONS@@
# =====================================================================
# 課題 shc：比熱容量 —— MC 17
# =====================================================================

TOPICS = {'mix': {'zh': '混合與熱平衡', 'en': 'Mixing and thermal equilibrium'}}
TP = 'mix'


def mixT(*b):
    """b: (熱容量 mc 或 C, 初溫)。無熱散失時的末溫。"""
    return sum(C * t for C, t in b) / sum(C for C, _ in b)


def d(x, sf=3):
    """整數照寫，否則取 sf 位有效數字。"""
    if abs(x - round(x)) < 1e-9:
        return '%d' % round(x)
    return g(x, sf)


def tC(x, sf=3):
    return d(x, sf) + ' °C'


def J(x, sf=3):
    return '$' + sci(x, sf) + '$ J'


# ================= 本批的圖 =================
M = {'zh': {'poly': '發泡膠杯', 'al': '鋁杯', 'steel': '鋼杯', 'cu': '銅量熱器', 'glass': '玻璃杯',
            'water': '水', 'boil': '沸水', 'plate': '電熱板', 'move': '迅速轉移', 'block': '金屬塊',
            'mixed': '混合後', 'tf': '末溫 = ?', 'valve': '混合閥', 'hot': '熱水', 'cold': '冷水', 'warm': '溫水',
            'time': '時間 / min', 'temp': '溫度 / °C', 'thread': '線'},
     'en': {'poly': 'polystyrene cup', 'al': 'aluminium cup', 'steel': 'steel cup', 'cu': 'copper calorimeter',
            'glass': 'glass cup', 'water': 'water', 'boil': 'boiling water', 'plate': 'hot plate',
            'move': 'transfer quickly', 'block': 'metal block', 'mixed': 'after mixing', 'tf': 'final temp. = ?',
            'valve': 'mixing valve', 'hot': 'hot water', 'cold': 'cold water', 'warm': 'warm water',
            'time': 'time / min', 'temp': 'temperature / °C', 'thread': 'thread'}}
W = {'zh': {'lid': '蓋', 'stir': '攪拌器', 'therm': '溫度計'}, 'en': {'lid': 'lid', 'stir': 'stirrer', 'therm': 'thermometer'}}
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def T(body):
    return PIC + body + END


def stand(xr, ybase, yarm, xend, base=0.45):
    """鐵架：底座、直杆、夾及橫臂（橫臂由 xr 伸到 xend）。"""
    b = r'\fill[gray!35] (%.2f,%.2f) rectangle (%.2f,%.2f); \draw[line width=0.7pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (
        xr - base, ybase - 0.12, xr + base, ybase, xr - base, ybase - 0.12, xr + base, ybase)
    b += r'\draw[line width=1.3pt] (%.2f,%.2f) -- (%.2f,%.2f);' % (xr, ybase, xr, yarm + 0.35)
    b += r'\draw[line width=1.1pt] (%.2f,%.2f) -- (%.2f,%.2f);' % (xr, yarm, xend, yarm)
    b += r'\draw[line width=0.6pt,fill=gray!60] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (xr - 0.09, yarm - 0.09, xr + 0.09, yarm + 0.09)
    return b


def cup_body(L, liquid=None, block=None, lid=True, stir=True, cup='poly', blocklab=True, ball=False):
    t = M[L]
    liquid = liquid or t['water']
    b = r'\fill[gray!15] (0.06,0.06) -- (-0.11,1.75) -- (2.31,1.75) -- (2.14,0.06) -- cycle;'
    b += r'\draw[line width=1.6pt] (-0.2,2.6) -- (0,0) -- (2.2,0) -- (2.4,2.6);'
    if lid:
        b += r'\draw[line width=1.6pt] (-0.3,2.65) -- (2.5,2.65);'
        b += r'\node[above,inner sep=2pt] at (-0.1,2.7) {%s};' % W[L]['lid']
    if block:
        if ball:
            b += r'\draw[line width=0.8pt,fill=gray!55] (0.55,0.45) circle (0.3);'
        else:
            b += r'\draw[line width=0.8pt,fill=gray!55] (0.22,0.15) rectangle (0.88,0.75);'
        b += r'\draw[line width=0.4pt] (0.55,0.75) -- (0.55,3.45);'
        b += stand(-0.85, 0.0, 3.45, 0.7)
        if blocklab:
            b += r'\draw[gray] (0.22,0.45) -- (-1.25,0.45) node[left,black,inner sep=1pt] {%s};' % block
    b += thermometer(1.3, 0.45, length=3.3, level=0.35)
    b += r'\draw[gray] (1.3,3.75) -- (1.3,4.15) node[above,black,inner sep=1pt] {%s};' % W[L]['therm']
    if stir:
        b += r'\draw[line width=0.8pt] (1.85,3.3) -- (1.85,0.3); \draw[line width=0.8pt] (1.6,0.3) -- (2.08,0.3);'
        b += r'\draw[gray] (1.9,3.15) -- (2.7,3.4) node[right,black,inner sep=1pt] {%s};' % W[L]['stir']
    b += r'\draw[gray] (2.2,1.1) -- (2.9,1.1) node[right,black,inner sep=1pt] {%s};' % liquid
    b += r'\node[below,inner sep=3pt] at (1.1,-0.05) {%s};' % t[cup]
    return b


def fig_cup(L, **k):
    return T(cup_body(L, **k))


def fig_method(L, metal=None, liquid=None, cup='poly'):
    """左：金屬塊在沸水中加熱；右：迅速轉移到杯中的水。"""
    t = M[L]
    metal = metal or t['block']
    b = r'\fill[gray!15] (0.05,0.05) rectangle (2.15,1.7);'
    b += r'\draw[line width=1.4pt] (0,2.4) -- (0,0) -- (2.2,0) -- (2.2,2.4);'
    for (x, y, r) in ((1.0, 1.2, 0.07), (1.15, 0.5, 0.05), (1.9, 0.9, 0.06), (1.75, 1.45, 0.05), (0.4, 1.4, 0.05)):
        b += r'\draw[line width=0.4pt] (%.2f,%.2f) circle (%.2f);' % (x, y, r)
    b += r'\draw[line width=0.8pt,fill=gray!40] (-0.3,-0.45) rectangle (2.5,0);'
    b += r'\node[below,inner sep=3pt] at (1.1,-0.45) {%s};' % t['plate']
    b += r'\draw[line width=0.8pt,fill=gray!55] (0.3,0.25) rectangle (0.9,0.8);'
    b += r'\draw[line width=0.4pt] (0.6,0.8) -- (0.6,4.45);'
    b += stand(2.85, -0.45, 4.45, 0.45, base=0.3)
    b += thermometer(1.5, 0.45, length=3.0, level=0.8)
    b += r'\draw[gray] (1.5,3.45) -- (1.5,3.8) node[above,black,inner sep=1pt] {%s};' % W[L]['therm']
    b += r'\draw[gray] (0.3,0.5) -- (-0.55,0.5) node[left,black,inner sep=1pt] {%s};' % metal
    b += r'\draw[gray] (0.1,1.35) -- (-0.55,1.35) node[left,black,inner sep=1pt] {%s};' % t['boil']
    b += r'\draw[-{Stealth[length=2.4mm]},thick] (3.35,1.8) -- (4.75,1.8) node[midway,above,inner sep=3pt] {%s};' % t['move']
    b += r'\begin{scope}[shift={(6.1,-0.2)}]' + cup_body(L, liquid=liquid, block=metal, cup=cup, blocklab=False) + r'\end{scope}'
    return T(b)


def fig_pour(L, a, bb, cup='poly'):
    """a, bb: (名稱, 質量字串, 溫度字串)。兩杯液體倒在一起。"""
    t = M[L]

    def beaker(x0, lines):
        s = r'\fill[gray!15] (%.2f,0.05) rectangle (%.2f,1.1);' % (x0 + 0.05, x0 + 1.35)
        s += r'\draw[line width=1.2pt] (%.2f,1.6) -- (%.2f,0) -- (%.2f,0) -- (%.2f,1.6);' % (x0, x0, x0 + 1.4, x0 + 1.4)
        s += r'\node[below,align=center,inner sep=3pt] at (%.2f,-0.05) {%s};' % (x0 + 0.7, r'\\'.join(lines))
        return s
    b = beaker(0, a) + r'\node at (2.05,0.8) {\Large $+$};' + beaker(2.7, bb)
    b += r'\draw[-{Stealth[length=2.4mm]},thick] (4.4,0.8) -- (5.5,0.8);'
    b += beaker(5.9, [t['mixed'], t['tf']]).replace('1.1);', '1.35);', 1)
    return T(b)


def fig_valve(L, th, tc, to):
    t = M[L]
    b = r'\draw[line width=0.8pt] (0,1.8) -- (3,1.8) (0,1.4) -- (3,1.4) (0,-0.2) -- (3,-0.2) (0,-0.6) -- (3,-0.6);'
    b += r'\draw[line width=0.8pt] (4.4,0.8) -- (8.4,0.8) (4.4,0.4) -- (8.4,0.4);'
    b += r'\draw[line width=1pt,fill=gray!20] (3,-0.9) rectangle (4.4,2.1); \node[align=center] at (3.7,0.6) {%s};' % t['valve'].replace(' ', r'\\')
    b += r'\draw[-{Stealth[length=2mm]}] (1.0,1.6) -- (2.0,1.6); \draw[-{Stealth[length=2mm]}] (1.0,-0.4) -- (2.0,-0.4);'
    b += r'\draw[-{Stealth[length=2mm]}] (5.9,0.6) -- (6.9,0.6);'
    b += r'\node[above,inner sep=3pt] at (1.5,1.8) {%s};' % th
    b += r'\node[below,inner sep=3pt] at (1.5,-0.6) {%s};' % tc
    b += r'\node[above,align=center,inner sep=3pt] at (6.4,0.8) {%s};' % to
    return T(b)


def curve(T0, Tf, tau, t0=0.0, xmax=8.0, step=0.25):
    pts = []
    tt = 0.0
    while tt <= xmax + 1e-9:
        if tt < t0:
            pts.append((tt, T0))
        else:
            pts.append((tt, Tf + (T0 - Tf) * math.exp(-(tt - t0) / tau)))
        tt += step
    return pts


Q = []

# =====================================================================
# MC 50
# =====================================================================
UCW = UC

# ---- M1 易：等質量水混合
Q.append(mc(1,
    r'把 0.30 kg、75 °C 的水與 0.30 kg、15 °C 的水混合。假設沒有熱散失，混合後的溫度是多少？',
    r'0.30 kg of water at 75 °C is mixed with 0.30 kg of water at 15 °C. Assuming no heat loss, what is the temperature of the mixture?',
    '45 °C', ['30 °C', '60 °C', '90 °C'],
    r'質量相同的水，熱水下降的溫度 = 冷水上升的溫度，末溫 $= \dfrac{75+15}{2} = 45$ °C。@1 是溫度差的一半；@2 是溫度差 $75-15$；@3 是把兩個溫度相加。',
    r'For equal masses of water, the fall in temperature of the hot water equals the rise of the cold water, so $T = \dfrac{75+15}{2} = 45$ °C. @1 is half the temperature difference; @2 is the difference $75-15$; @3 adds the two temperatures.'))

# ---- M2 易：不等質量水混合
_T = mixT((0.40, 70), (0.20, 10))
Q.append(mc(1,
    r'把 0.40 kg、70 °C 的熱水倒入 0.20 kg、10 °C 的冷水中。假設沒有熱散失，混合後的溫度是多少？',
    r'0.40 kg of hot water at 70 °C is poured into 0.20 kg of cold water at 10 °C. Assuming no heat loss, what is the final temperature?',
    tC(_T), ['40 °C', '30 °C', '60 °C'],
    r'$0.40\times4200\times(70-T) = 0.20\times4200\times(T-10)$，$T = %s$ °C。@1 是簡單平均，沒有考慮質量；@2 是把兩個質量對調；@3 是溫度差。' % d(_T),
    r'$0.40\times4200\times(70-T) = 0.20\times4200\times(T-10)$, so $T = %s$ °C. @1 is the simple average, ignoring the masses; @2 swaps the two masses; @3 is the temperature difference.' % d(_T)))

# ---- M3 易：熱平衡概念
Q.append(mc(1,
    r'把一塊熱金屬放入一杯冷水中。當金屬與水達到熱平衡時，以下哪項必定正確？',
    r'A hot metal block is put into a cup of cold water. When the metal and the water reach thermal equilibrium, which of the following must be true?',
    ('金屬與水的溫度相同', 'The metal and the water are at the same temperature.'),
    [('金屬與水的內能相同', 'The metal and the water have the same internal energy.'),
     ('金屬與水的溫度改變相同', 'The metal and the water have the same change in temperature.'),
     ('金屬與水的熱容量相同', 'The metal and the water have the same heat capacity.')],
    r'熱平衡時兩者之間沒有淨能量轉移，即兩者溫度相同。內能、溫度改變和熱容量都與質量及物料有關，一般不相同（@1、@2、@3）。',
    r'At thermal equilibrium there is no net energy transfer between them, i.e. they are at the same temperature. Internal energy, change in temperature and heat capacity depend on mass and material and are generally different (@1, @2, @3).'))

# ---- M4 易：句子判斷
Q.append(mcs(1,
    r'把質量不同的熱水和冷水混合。假設沒有熱散失，以下哪些敍述是正確的？\par (1) 熱水放出的能量等於冷水吸收的能量。\par (2) 熱水溫度的下降一定等於冷水溫度的上升。\par (3) 混合後的溫度介乎兩者的初溫之間。',
    r'Hot water and cold water of different masses are mixed. Assuming no heat loss, which of the following statements are correct?\par (1) The energy given out by the hot water equals the energy absorbed by the cold water.\par (2) The fall in temperature of the hot water must equal the rise in temperature of the cold water.\par (3) The final temperature lies between the two initial temperatures.',
    '13', ['1', '12', '123'],
    r'(1) 正確（能量守恆）。(2) 錯誤：$m_1\Delta T_1 = m_2\Delta T_2$，質量不同時溫度改變不同。(3) 正確：熱水降溫、冷水升溫，直至溫度相同。',
    r'(1) is correct (conservation of energy). (2) is wrong: $m_1\Delta T_1 = m_2\Delta T_2$, so the temperature changes differ when the masses differ. (3) is correct: the hot water cools and the cold water warms until they are at the same temperature.'))

# ---- M5 易：能量流動方向
Q.append(mc(1,
    r'把一枚 90 °C 的小鐵釘放入一大桶 30 °C 的水中。以下哪項描述正確？',
    r'A small iron nail at 90 °C is dropped into a large tank of water at 30 °C. Which of the following is correct?',
    ('能量由鐵釘轉移到水，因為鐵釘的溫度較高', 'Energy is transferred from the nail to the water because the nail is at a higher temperature.'),
    [('能量由水轉移到鐵釘，因為水的內能較多', 'Energy is transferred from the water to the nail because the water has more internal energy.'),
     ('沒有能量轉移，因為水的熱容量很大', 'No energy is transferred because the water has a very large heat capacity.'),
     ('能量由水轉移到鐵釘，直至兩者的內能相等', 'Energy is transferred from the water to the nail until their internal energies are equal.')],
    r'熱（能量）總是由溫度較高的物體轉移到溫度較低的物體，與內能多少無關。@1、@3 把內能與溫度混淆；@2：水的熱容量大只表示水溫上升很少，鐵釘仍會把能量傳給水。',
    r'Heat (energy) always flows from the hotter body to the colder body, regardless of which has more internal energy. @1 and @3 confuse internal energy with temperature; @2: a large heat capacity only means the water temperature rises very little — the nail still gives energy to the water.'))

# ---- M6 易：熱水放出的能量（g → kg）
_Q = 0.25 * CW * 45
Q.append(mc(1,
    r'在混合實驗中，250 g 的熱水由 80 °C 冷卻至 35 °C。熱水放出了多少能量？' + CWZ,
    r'In a mixing experiment, 250 g of hot water cools from 80 °C to 35 °C. How much energy is given out by the hot water?' + CWE,
    J(_Q), [J(0.25 * CW * 35), J(0.25 * CW * 80), J(250 * CW * 45)],
    r'$Q = mc\Delta T = 0.25\times4200\times(80-35) = %s$ J。@1 把末溫 35 °C 當作溫度改變；@2 用了初溫 80 °C；@3 沒有把 g 轉為 kg。' % sci(_Q),
    r'$Q = mc\Delta T = 0.25\times4200\times(80-35) = %s$ J. @1 uses the final temperature 35 °C as the temperature change; @2 uses the initial temperature 80 °C; @3 does not convert g to kg.' % sci(_Q)))

# ---- M7 易：熱容量物體放出的能量
Q.append(mc(1,
    r'一個熱容量為 250 ' + UH + r' 的物體放入冷水中，溫度由 85 °C 下降至 25 °C。物體放出了多少能量？',
    r'An object of heat capacity 250 ' + UH + r' is put into cold water. Its temperature falls from 85 °C to 25 °C. How much energy does the object give out?',
    '15 000 J', ['6250 J', '21 250 J', '27 500 J'],
    r'$Q = C\Delta T = 250\times(85-25) = 15\,000$ J。@1 用了 25 °C；@2 用了 85 °C；@3 把兩個溫度相加。',
    r'$Q = C\Delta T = 250\times(85-25) = 15\,000$ J. @1 uses 25 °C; @2 uses 85 °C; @3 adds the two temperatures.'))

# ---- M8 易：比熱容量不同的液體，末溫靠近哪一邊
Q.append(mc(1,
    r'把質量相同的液體 P（80 °C）和液體 Q（20 °C）混合。P 的比熱容量比 Q 的大。假設沒有熱散失，混合後的溫度',
    r'Equal masses of liquid P (at 80 °C) and liquid Q (at 20 °C) are mixed. The specific heat capacity of P is greater than that of Q. Assuming no heat loss, the final temperature is',
    ('高於 50 °C。', 'higher than 50 °C.'),
    [('等於 50 °C。', 'equal to 50 °C.'), ('低於 50 °C。', 'lower than 50 °C.'),
     ('不能確定，因為不知道比熱容量的數值。', 'undetermined because the values of the specific heat capacities are not known.')],
    r'$mc_P\Delta T_P = mc_Q\Delta T_Q$，$c_P > c_Q$，所以 $\Delta T_P < \Delta T_Q$：P 的溫度下降較少，末溫較接近 80 °C，即高於 50 °C。@1 只適用於比熱容量相同；@2 方向相反；@3：只需知道哪一個較大便可判斷。',
    r'$mc_P\Delta T_P = mc_Q\Delta T_Q$ and $c_P > c_Q$, so $\Delta T_P < \Delta T_Q$: P cools less and the final temperature is closer to 80 °C, i.e. above 50 °C. @1 holds only for equal specific heat capacities; @2 is the wrong way round; @3: knowing which is larger is enough.'))

# ---- M9 易：等質量水，溫度改變相同
Q.append(mc(1,
    r'把質量相同的熱水與冷水混合。混合後熱水的溫度下降了 20 °C。假設沒有熱散失，冷水的溫度上升了多少？',
    r'Equal masses of hot water and cold water are mixed. The temperature of the hot water falls by 20 °C. Assuming no heat loss, by how much does the temperature of the cold water rise?',
    '20 °C', ['10 °C', '40 °C', ('不能確定，因為不知道初溫', 'cannot be determined as the initial temperatures are not given')],
    r'$mc\Delta T_1 = mc\Delta T_2$，質量和比熱容量相同，所以 $\Delta T_2 = \Delta T_1 = 20$ °C。@1、@2 誤以為要減半或加倍；@3：溫度改變與初溫無關。',
    r'$mc\Delta T_1 = mc\Delta T_2$ with the same mass and specific heat capacity, so $\Delta T_2 = \Delta T_1 = 20$ °C. @1 and @2 wrongly halve or double it; @3: the temperature change does not depend on the initial temperatures.'))

# ---- M10 易：末溫公式
Q.append(mc(1,
    r'把質量 $m_1$、溫度 $T_1$ 的水與質量 $m_2$、溫度 $T_2$ 的水混合（$T_1 > T_2$）。假設沒有熱散失，末溫 $T$ 是',
    r'Water of mass $m_1$ at temperature $T_1$ is mixed with water of mass $m_2$ at temperature $T_2$ ($T_1 > T_2$). Assuming no heat loss, the final temperature $T$ is',
    r'$\dfrac{m_1T_1+m_2T_2}{m_1+m_2}$',
    [r'$\dfrac{m_1T_2+m_2T_1}{m_1+m_2}$', r'$\dfrac{T_1+T_2}{2}$', r'$\dfrac{m_1T_1-m_2T_2}{m_1-m_2}$'],
    r'$m_1c(T_1-T) = m_2c(T-T_2)$，整理得 $T = \dfrac{m_1T_1+m_2T_2}{m_1+m_2}$。@1 把質量與溫度配錯；@2 只在 $m_1 = m_2$ 時成立；@3 符號錯誤。',
    r'$m_1c(T_1-T) = m_2c(T-T_2)$ gives $T = \dfrac{m_1T_1+m_2T_2}{m_1+m_2}$. @1 pairs the masses with the wrong temperatures; @2 holds only when $m_1 = m_2$; @3 has a sign error.'))

# ---- M11 易：所需冷水質量
_m = 0.30 * 50 / 25
Q.append(mc(1,
    r'要把 0.30 kg、90 °C 的熱水冷卻至 40 °C，需要加入多少 15 °C 的冷水？假設沒有熱散失。',
    r'What mass of cold water at 15 °C must be added to 0.30 kg of hot water at 90 °C to bring the mixture to 40 °C? Assume no heat loss.',
    '%s kg' % d(_m, 2), ['0.15 kg', '0.20 kg', '0.80 kg'],
    r'$0.30\times(90-40) = m\times(40-15)$，$m = %s$ kg。@1 把兩個溫度差對調；@2 用了 $90-15$ 作冷水的溫度改變；@3 用了讀數 40 °C 和 15 °C 而非溫度差。' % d(_m, 2),
    r'$0.30\times(90-40) = m\times(40-15)$, so $m = %s$ kg. @1 swaps the two temperature changes; @2 uses $90-15$ as the change for the cold water; @3 uses the readings 40 °C and 15 °C instead of temperature changes.' % d(_m, 2)))

# ---- M12 易：溫度改變不同，能量相同
Q.append(mc(1,
    r'把一塊熱金屬放入一杯冷水中。達到熱平衡時，金屬的溫度下降了 60 °C，而水的溫度只上升了 5 °C。假設沒有熱散失，以下哪項正確？',
    r'A hot metal block is put into a cup of cold water. At thermal equilibrium, the temperature of the metal has fallen by 60 °C while that of the water has risen by only 5 °C. Assuming no heat loss, which of the following is correct?',
    ('金屬放出的能量等於水吸收的能量', 'The energy given out by the metal equals the energy absorbed by the water.'),
    [('金屬放出的能量是水吸收的能量的 12 倍', 'The energy given out by the metal is 12 times the energy absorbed by the water.'),
     ('水吸收的能量是金屬放出的能量的 12 倍', 'The energy absorbed by the water is 12 times the energy given out by the metal.'),
     ('金屬的熱容量比水的大', 'The heat capacity of the metal is greater than that of the water.')],
    r'沒有熱散失，金屬放出的能量 = 水吸收的能量（@1、@2 錯）。$C_\text{金屬}\times60 = C_\text{水}\times5$，金屬的熱容量只是水的 $\dfrac{1}{12}$（@3 錯）。',
    r'With no heat loss, energy given out by the metal = energy absorbed by the water (@1, @2 wrong). $C_\text{metal}\times60 = C_\text{water}\times5$, so the heat capacity of the metal is only $\dfrac{1}{12}$ of that of the water (@3 wrong).'))

# ---- M13 中：哪一組末溫最高
_c = [mixT((0.1, 90), (0.1, 10)), mixT((0.2, 60), (0.1, 30)), mixT((0.1, 80), (0.3, 30)), mixT((0.3, 70), (0.1, 10))]
Q.append(mc(2,
    r'以下每組都是把兩份水混合。假設沒有熱散失，哪一組混合後的溫度最高？',
    r'In each option below, two portions of water are mixed. Assuming no heat loss, which mixture has the highest final temperature?',
    ('0.30 kg、70 °C 與 0.10 kg、10 °C', '0.30 kg at 70 °C with 0.10 kg at 10 °C'),
    [('0.10 kg、90 °C 與 0.10 kg、10 °C', '0.10 kg at 90 °C with 0.10 kg at 10 °C'),
     ('0.20 kg、60 °C 與 0.10 kg、30 °C', '0.20 kg at 60 °C with 0.10 kg at 30 °C'),
     ('0.10 kg、80 °C 與 0.30 kg、30 °C', '0.10 kg at 80 °C with 0.30 kg at 30 °C')],
    r'$T = \dfrac{m_1T_1+m_2T_2}{m_1+m_2}$：正確答案 $= \dfrac{21+1}{0.4} = %s$ °C；@1 $= %s$ °C；@2 $= %s$ °C；@3 $= %s$ °C。只看最高初溫（@1 的 90 °C）會選錯。' % (d(_c[3]), d(_c[0]), d(_c[1]), d(_c[2])),
    r'$T = \dfrac{m_1T_1+m_2T_2}{m_1+m_2}$: correct answer $= \dfrac{21+1}{0.4} = %s$ °C; @1 $= %s$ °C; @2 $= %s$ °C; @3 $= %s$ °C. Looking only at the highest initial temperature (90 °C in @1) gives the wrong choice.' % (d(_c[3]), d(_c[0]), d(_c[1]), d(_c[2]))))

# ---- M14 易：冷水吸收的能量
_Q = 0.50 * CW * 8
Q.append(mc(1,
    r'把一塊熱銅放入 0.50 kg、18 °C 的水中，水溫最後升至 26 °C。水吸收了多少能量？' + CWZ,
    r'A hot copper block is put into 0.50 kg of water at 18 °C. The water temperature finally rises to 26 °C. How much energy is absorbed by the water?' + CWE,
    J(_Q), [J(0.5 * CW * 26), J(0.5 * CW * 18), J(0.5 * CW * 44)],
    r'$Q = 0.50\times4200\times(26-18) = %s$ J。@1 用了末溫 26 °C；@2 用了初溫 18 °C；@3 把兩個溫度相加。' % sci(_Q),
    r'$Q = 0.50\times4200\times(26-18) = %s$ J. @1 uses the final temperature 26 °C; @2 uses the initial temperature 18 °C; @3 adds the two temperatures.' % sci(_Q)))

# ---- M15 易：銅塊放出的能量
_Q = 0.40 * 385 * 72
Q.append(mc(1,
    r'把一塊 0.40 kg、100 °C 的銅放入一杯冷水中，最後溫度為 28 °C。銅放出了多少能量？（銅的比熱容量 = 385 ' + UC + '）',
    r'A 0.40 kg copper block at 100 °C is put into a cup of cold water. The final temperature is 28 °C. How much energy is given out by the copper? (Specific heat capacity of copper = 385 ' + UC + ')',
    J(_Q), [J(0.4 * 385 * 28), J(0.4 * 385 * 100), J(0.4 * 385 * 128)],
    r'$Q = 0.40\times385\times(100-28) = %s$ J。@1 用了末溫；@2 用了初溫；@3 把兩個溫度相加。' % sci(_Q),
    r'$Q = 0.40\times385\times(100-28) = %s$ J. @1 uses the final temperature; @2 uses the initial temperature; @3 adds the two temperatures.' % sci(_Q)))

# ---- M16 中：銅放入水，求末溫
_T = mixT((0.5 * 385, 100), (0.4 * CW, 20))
_w1 = mixT((0.5, 100), (0.4, 20)); _w3 = mixT((385, 100), (CW, 20))
Q.append(mc(2,
    r'把一塊 0.50 kg、100 °C 的銅放入 0.40 kg、20 °C 的水中。假設沒有熱散失，最終溫度是多少？（銅的比熱容量 = 385 ' + UC + '）' + CWZ,
    r'A 0.50 kg copper block at 100 °C is put into 0.40 kg of water at 20 °C. Assuming no heat loss, what is the final temperature? (Specific heat capacity of copper = 385 ' + UC + ')' + CWE,
    tC(_T), [tC(_w1), '60 °C', tC(_w3)],
    r'$0.50\times385\times(100-T) = 0.40\times4200\times(T-20)$，$T = %s$ °C。@1 當銅的比熱容量與水相同；@2 是簡單平均；@3 沒有計入質量。' % d(_T),
    r'$0.50\times385\times(100-T) = 0.40\times4200\times(T-20)$, so $T = %s$ °C. @1 treats copper as having the same specific heat capacity as water; @2 is the simple average; @3 ignores the masses.' % d(_T)))

# ---- M17 中：求金屬比熱容量
_c = 0.5 * CW * 6 / (0.3 * 76)
Q.append(mc(2,
    r'把一塊 0.30 kg、100 °C 的金屬放入 0.50 kg、18 °C 的水中，最終溫度為 24 °C。假設沒有熱散失，該金屬的比熱容量是多少？' + CWZ,
    r'A 0.30 kg metal block at 100 °C is put into 0.50 kg of water at 18 °C. The final temperature is 24 °C. Assuming no heat loss, what is the specific heat capacity of the metal?' + CWE,
    g(_c) + ' ' + UC, [g(0.5 * CW * 6 / (0.3 * 82)) + ' ' + UC, g(0.5 * CW * 24 / (0.3 * 76)) + ' ' + UC, g(0.3 * CW * 6 / (0.5 * 76)) + ' ' + UC],
    r'$0.30\,c\,(100-24) = 0.50\times4200\times(24-18)$，$c = %s$ %s。@1 用了 $100-18$ 作金屬的溫度改變；@2 用了 24 °C 作水的溫度改變；@3 把兩個質量對調。' % (g(_c), UC),
    r'$0.30\,c\,(100-24) = 0.50\times4200\times(24-18)$, so $c = %s$ %s. @1 uses $100-18$ as the change for the metal; @2 uses 24 °C as the change for the water; @3 swaps the two masses.' % (g(_c), UC)))

# ---- M18 中：鋁杯 + 冷水 + 熱水
_T = mixT((0.10 * 900, 20), (0.20 * CW, 20), (0.15 * CW, 80))
_w1 = mixT((0.20, 20), (0.15, 80)); _w2 = mixT((90, 80), (840, 20), (630, 80))
Q.append(mc(2,
    r'一個 0.10 kg 的鋁杯盛有 0.20 kg 的水，兩者溫度均為 20 °C。把 0.15 kg、80 °C 的熱水倒入杯中。假設沒有熱散失到周圍，最終溫度是多少？（鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
    r'An aluminium cup of mass 0.10 kg contains 0.20 kg of water, both at 20 °C. 0.15 kg of hot water at 80 °C is poured into the cup. Assuming no heat loss to the surroundings, what is the final temperature? (Specific heat capacity of aluminium = 900 ' + UC + ')' + CWE,
    tC(_T), [tC(_w1), tC(_w2), '50 °C'],
    r'$0.15\times4200\times(80-T) = (0.10\times900 + 0.20\times4200)(T-20)$，$T = %s$ °C。@1 沒有計入鋁杯吸收的能量；@2 錯把鋁杯當作 80 °C；@3 是簡單平均。' % d(_T),
    r'$0.15\times4200\times(80-T) = (0.10\times900 + 0.20\times4200)(T-20)$, so $T = %s$ °C. @1 ignores the energy absorbed by the cup; @2 wrongly takes the cup to be at 80 °C; @3 is the simple average.' % d(_T)))

# ---- M19 中：液體 X 與水
_T = mixT((0.40 * 2100, 70), (0.25 * CW, 10))
Q.append(mc(2,
    r'把 0.40 kg、70 °C 的液體 X 與 0.25 kg、10 °C 的水混合。假設沒有熱散失，最終溫度是多少？（X 的比熱容量 = 2100 ' + UC + '）' + CWZ,
    r'0.40 kg of liquid X at 70 °C is mixed with 0.25 kg of water at 10 °C. Assuming no heat loss, what is the final temperature? (Specific heat capacity of X = 2100 ' + UC + ')' + CWE,
    tC(_T), [tC(mixT((0.4, 70), (0.25, 10))), tC(mixT((2100, 70), (CW, 10))), '40 °C'],
    r'$0.40\times2100\times(70-T) = 0.25\times4200\times(T-10)$，$T = %s$ °C。@1 當 X 的比熱容量與水相同；@2 沒有計入質量；@3 是簡單平均。' % d(_T),
    r'$0.40\times2100\times(70-T) = 0.25\times4200\times(T-10)$, so $T = %s$ °C. @1 treats X as having the same specific heat capacity as water; @2 ignores the masses; @3 is the simple average.' % d(_T)))

# ---- M20 中：熱水與冷水的質量比
Q.append(mc(2,
    r'要用 90 °C 的熱水和 15 °C 的冷水調出 40 °C 的溫水。假設沒有熱散失，所需熱水與冷水的質量比是多少？',
    r'Warm water at 40 °C is to be made by mixing hot water at 90 °C with cold water at 15 °C. Assuming no heat loss, what is the ratio of the mass of hot water to the mass of cold water?',
    '1 : 2', ['2 : 1', '1 : 1', '3 : 8'],
    r'$m_h(90-40) = m_c(40-15)$，$m_h : m_c = 25 : 50 = 1 : 2$。@1 把比例倒轉；@2 誤以為 40 °C 是兩者的平均；@3 用了溫度讀數 15 : 40。',
    r'$m_h(90-40) = m_c(40-15)$, so $m_h : m_c = 25 : 50 = 1 : 2$. @1 inverts the ratio; @2 wrongly treats 40 °C as the average; @3 uses the readings 15 : 40.'))

# ---- M21 中：浴缸所需熱水
_mh = 120 * 24 / 47
Q.append(mc(2,
    r'要在浴缸中調出 120 kg、42 °C 的熱水，用的是 65 °C 的熱水和 18 °C 的冷水。假設沒有熱散失，需要多少熱水？',
    r'120 kg of bath water at 42 °C is to be prepared using hot water at 65 °C and cold water at 18 °C. Assuming no heat loss, what mass of hot water is needed?',
    '%s kg' % g(_mh), ['%s kg' % g(120 * 23 / 47), '60.0 kg', '%s kg' % g(120 * 42 / 65)],
    r'設熱水質量 $m$：$m(65-42) = (120-m)(42-18)$，$47m = 2880$，$m = %s$ kg。@1 把兩個溫度差對調；@2 誤以為各佔一半；@3 錯用 $120\times\dfrac{42}{65}$。' % g(_mh),
    r'Let the mass of hot water be $m$: $m(65-42) = (120-m)(42-18)$, $47m = 2880$, $m = %s$ kg. @1 swaps the temperature changes; @2 wrongly assumes half each; @3 wrongly uses $120\times\dfrac{42}{65}$.' % g(_mh)))

# ---- M22 中：杯的熱容量
_C = 0.3 * CW * 6 / 44
Q.append(mc(2,
    r'一個 20 °C 的杯中倒入 0.30 kg、70 °C 的熱水，杯和水最後的溫度為 64 °C。假設沒有熱散失到周圍，杯的熱容量是多少？' + CWZ,
    r'0.30 kg of hot water at 70 °C is poured into a cup at 20 °C. The final temperature of the cup and water is 64 °C. Assuming no heat loss to the surroundings, what is the heat capacity of the cup?' + CWE,
    g(_C) + ' ' + UH, [g(0.3 * CW * 6 / 64) + ' ' + UH, g(0.3 * CW * 44 / 6) + ' ' + UH, g(0.3 * CW * 6 / 20) + ' ' + UH],
    r'$0.30\times4200\times(70-64) = C(64-20)$，$C = %s$ %s。@1 用了末溫 64 °C；@2 把兩個溫度差對調；@3 用了杯的初溫 20 °C。' % (g(_C), UH),
    r'$0.30\times4200\times(70-64) = C(64-20)$, so $C = %s$ %s. @1 uses the final temperature 64 °C; @2 swaps the two temperature changes; @3 uses the initial temperature 20 °C of the cup.' % (g(_C), UH)))

# ---- M23 中：比熱容量之比
Q.append(mc(2,
    r'把質量相同的液體 X（90 °C）與液體 Y（10 °C）混合，最終溫度為 30 °C。假設沒有熱散失，X 與 Y 的比熱容量之比 $c_X : c_Y$ 是多少？',
    r'Equal masses of liquid X (at 90 °C) and liquid Y (at 10 °C) are mixed. The final temperature is 30 °C. Assuming no heat loss, what is the ratio of their specific heat capacities $c_X : c_Y$?',
    '1 : 3', ['3 : 1', '1 : 1', '1 : 4'],
    r'$mc_X(90-30) = mc_Y(30-10)$，$c_X : c_Y = 20 : 60 = 1 : 3$。@1 把比例倒轉；@2 誤以為質量相同便比熱容量相同；@3 用了 $(30-10) : (90-10)$。',
    r'$mc_X(90-30) = mc_Y(30-10)$, so $c_X : c_Y = 20 : 60 = 1 : 3$. @1 inverts the ratio; @2 wrongly assumes equal masses means equal specific heat capacities; @3 uses $(30-10) : (90-10)$.'))

# ---- M24 中：熱散失對結果的影響（句子）
Q.append(mcs(2,
    r'以混合法量度一種金屬的比熱容量：把沸水中的金屬塊放入杯中的冷水。實驗期間有能量散失到周圍。以下哪些敍述是正確的？\par (1) 量得的最終溫度比沒有熱散失時低。\par (2) 計算所得的比熱容量比真實值小。\par (3) 金屬放出的能量少於水吸收的能量。',
    r'The specific heat capacity of a metal is measured by the method of mixtures: a metal block from boiling water is put into cold water in a cup. Some energy is lost to the surroundings during the experiment. Which of the following statements are correct?\par (1) The measured final temperature is lower than it would be without heat loss.\par (2) The calculated specific heat capacity is smaller than the true value.\par (3) The energy given out by the metal is less than the energy absorbed by the water.',
    '12', ['1', '13', '123'],
    r'(1) 正確。(2) 正確：$c = \dfrac{m_wc_w(T-T_w)}{m(100-T)}$，$T$ 偏低令分子變小、分母變大，$c$ 偏小。(3) 錯誤：金屬放出的能量一部分散失，所以水吸收的能量較少。',
    r'(1) is correct. (2) is correct: $c = \dfrac{m_wc_w(T-T_w)}{m(100-T)}$; a lower $T$ makes the numerator smaller and the denominator larger, so $c$ is too small. (3) is wrong: part of the energy given out by the metal is lost, so the water absorbs less.'))

# ---- M25 中：轉移時金屬冷卻
Q.append(mc(2,
    r'以混合法量度金屬的比熱容量時，一名學生把金屬塊由沸水轉移到冷水的過程太慢，金屬塊在空氣中冷卻了一些。他計算時仍把金屬的初溫當作 100 °C，其他讀數準確。計算所得的比熱容量會',
    r'In measuring the specific heat capacity of a metal by the method of mixtures, a student transfers the metal block from boiling water to the cold water too slowly, so the block cools a little in air. In the calculation he still takes the initial temperature of the metal as 100 °C; all other readings are accurate. The calculated specific heat capacity will be',
    ('比真實值小。', 'smaller than the true value.'),
    [('比真實值大。', 'greater than the true value.'), ('等於真實值。', 'equal to the true value.'),
     ('偏大或偏小，視乎水的質量。', 'either larger or smaller, depending on the mass of water.')],
    r'$c = \dfrac{\text{水吸收的能量}}{m(100-T)}$。金屬實際的初溫低於 100 °C，用 100 °C 令分母（金屬的溫度改變）偏大，所以 $c$ 偏小。@1 方向相反；@2 忽略了錯誤的初溫；@3：結論與水的質量無關。',
    r'$c = \dfrac{\text{energy absorbed by water}}{m(100-T)}$. The actual initial temperature is below 100 °C, so using 100 °C makes the denominator (the temperature change of the metal) too large and $c$ too small. @1 is the wrong way round; @2 ignores the wrong initial temperature; @3: the conclusion does not depend on the mass of water.'))

# ---- M26 中：罐裝飲品放入冷水
_T = mixT((0.35 * 3900, 30), (2.0 * CW, 8))
Q.append(mc(2,
    r'把一罐 0.35 kg、30 °C 的飲品（比熱容量 = 3900 ' + UC + r'）放入保溫箱內 2.0 kg、8 °C 的冷水中。忽略罐和保溫箱吸收的能量，並假設沒有熱散失，最終溫度是多少？' + CWZ,
    r'A 0.35 kg can of drink (specific heat capacity = 3900 ' + UC + r') at 30 °C is put into 2.0 kg of cold water at 8 °C in a cool box. Ignore the energy absorbed by the can and the box, and assume no heat loss. What is the final temperature?' + CWE,
    tC(_T), ['19 °C', tC(mixT((3900, 30), (CW, 8))), tC(mixT((0.35 * 3900, 8), (2.0 * CW, 30)))],
    r'$0.35\times3900\times(30-T) = 2.0\times4200\times(T-8)$，$T = %s$ °C。@1 是簡單平均；@2 沒有計入質量；@3 把兩個初溫對調。' % d(_T),
    r'$0.35\times3900\times(30-T) = 2.0\times4200\times(T-8)$, so $T = %s$ °C. @1 is the simple average; @2 ignores the masses; @3 swaps the two initial temperatures.' % d(_T)))

# ---- M27 中：溫度–時間線圖，求液體 P 的比熱容量
_cP = 0.3 * CW * 25 / (0.5 * 35)


def _g27(L):
    return fig_graph(L, [(curve(80, 45, 1.1), ('液體 P' if L == 'zh' else 'liquid P'), (2.2, 62), 'above right', True),
                         (curve(20, 45, 1.1), ('水' if L == 'zh' else 'water'), (2.2, 33), 'below right', True)],
                     8, 10, 90, 0.5, 5, M[L]['time'], M[L]['temp'], cell=0.4, xlab_every=2, ylab_every=2)


Q.append(mc(2,
    r'把 0.50 kg 的熱液體 P 與 0.30 kg 的冷水分別放在兩個以薄銅片相隔的隔熱容器中，兩者的溫度隨時間的變化如圖所示。假設沒有熱散失到周圍，並忽略銅片吸收的能量，P 的比熱容量是多少？' + CWZ,
    r'0.50 kg of hot liquid P and 0.30 kg of cold water are placed in two insulated compartments separated by a thin copper sheet. The graph shows how their temperatures vary with time. Assume no heat loss to the surroundings and ignore the energy absorbed by the copper sheet. What is the specific heat capacity of P?' + CWE,
    d(_cP) + ' ' + UC, [d(0.5 * CW * 25 / (0.3 * 35)) + ' ' + UC, d(0.3 * CW * 35 / (0.5 * 25)) + ' ' + UC, d(CW * 25 / 35) + ' ' + UC],
    r'由圖：P 由 80 °C 降至 45 °C，水由 20 °C 升至 45 °C。$0.50\,c_P\times35 = 0.30\times4200\times25$，$c_P = %s$ %s。@1 把兩個質量對調；@2 把兩個溫度改變對調；@3 沒有計入質量。' % (d(_cP), UC),
    r'From the graph: P falls from 80 °C to 45 °C and the water rises from 20 °C to 45 °C. $0.50\,c_P\times35 = 0.30\times4200\times25$, so $c_P = %s$ %s. @1 swaps the masses; @2 swaps the temperature changes; @3 ignores the masses.' % (d(_cP), UC),
    fig_zh=_g27('zh'), fig_en=_g27('en')))

# ---- M28 易：兩塊金屬，比較比熱容量
Q.append(mc(1,
    r'兩塊質量相同的金屬 A 和 B 都由 100 °C 的沸水中取出，分別放入兩杯相同的 20 °C 冷水中（水的質量相同）。達到熱平衡時，放 A 的杯溫度為 30 °C，放 B 的杯溫度為 25 °C。假設沒有熱散失，以下哪項正確？',
    r'Two metal blocks A and B of equal mass are taken out of boiling water at 100 °C and put separately into two identical cups of cold water at 20 °C (equal masses of water). At thermal equilibrium, the cup with A is at 30 °C and the cup with B is at 25 °C. Assuming no heat loss, which of the following is correct?',
    ('A 的比熱容量較大', 'A has the greater specific heat capacity.'),
    [('B 的比熱容量較大', 'B has the greater specific heat capacity.'), ('A 和 B 的比熱容量相同', 'A and B have the same specific heat capacity.'),
     ('不能判斷，因為不知道水的質量', 'It cannot be decided since the mass of water is not known.')],
    r'放 A 的水溫度上升較多，所以 A 放出較多能量，而 A 的溫度下降（70 °C）比 B（75 °C）還要少。$c = \dfrac{Q}{m\Delta T}$，A 的 $Q$ 較大、$\Delta T$ 較小，所以 A 的比熱容量較大。@3：兩杯水相同，不需要知道質量。',
    r'The water with A rises more, so A gives out more energy, even though A falls by less (70 °C) than B (75 °C). $c = \dfrac{Q}{m\Delta T}$: A has the larger $Q$ and the smaller $\Delta T$, so A has the greater specific heat capacity. @3: the two cups of water are identical, so the mass is not needed.'))

# ---- M29 中：三份水混合
_T = mixT((0.1, 80), (0.2, 50), (0.3, 20))
Q.append(mc(2,
    r'把 0.10 kg、80 °C，0.20 kg、50 °C 和 0.30 kg、20 °C 的水倒在一起。假設沒有熱散失，最終溫度是多少？',
    r'0.10 kg of water at 80 °C, 0.20 kg of water at 50 °C and 0.30 kg of water at 20 °C are poured together. Assuming no heat loss, what is the final temperature?',
    tC(_T), ['50 °C', tC(mixT((0.3, 80), (0.2, 50), (0.1, 20))), tC(mixT((0.1, 80), (0.3, 20)))],
    r'$T = \dfrac{0.10\times80+0.20\times50+0.30\times20}{0.60} = %s$ °C。@1 是三個溫度的簡單平均；@2 把質量與溫度配錯；@3 漏了 50 °C 的水。' % d(_T),
    r'$T = \dfrac{0.10\times80+0.20\times50+0.30\times20}{0.60} = %s$ °C. @1 is the simple average of the three temperatures; @2 pairs the masses with the wrong temperatures; @3 leaves out the water at 50 °C.' % d(_T)))

# ---- M30 中：保溫壺
_T = mixT((120, 25), (0.4 * CW, 90))
Q.append(mc(2,
    r'把 0.40 kg、90 °C 的熱水倒入一個 25 °C 的保溫壺內。保溫壺的熱容量為 120 ' + UH + r'。假設沒有熱散失到周圍，壺內水的最終溫度是多少？' + CWZ,
    r'0.40 kg of hot water at 90 °C is poured into a vacuum flask at 25 °C. The heat capacity of the flask is 120 ' + UH + r'. Assuming no heat loss to the surroundings, what is the final temperature of the water?' + CWE,
    tC(_T), ['90 °C', '57.5 °C', tC(mixT((120, 90), (0.4 * CW, 25)))],
    r'$0.40\times4200\times(90-T) = 120(T-25)$，$T = %s$ °C。@1 忽略了保溫壺吸收的能量；@2 是簡單平均；@3 把兩個初溫對調。' % d(_T),
    r'$0.40\times4200\times(90-T) = 120(T-25)$, so $T = %s$ °C. @1 ignores the energy absorbed by the flask; @2 is the simple average; @3 swaps the two initial temperatures.' % d(_T)))

# ---- M31 中：所需銅的質量
_m = CW * 10 / (385 * 170)
Q.append(mc(2,
    r'把一塊 200 °C 的銅放入 1.0 kg、20 °C 的水中，要令水溫升至 30 °C。假設沒有熱散失，銅的質量應是多少？（銅的比熱容量 = 385 ' + UC + '）' + CWZ,
    r'A copper block at 200 °C is put into 1.0 kg of water at 20 °C to raise the water temperature to 30 °C. Assuming no heat loss, what should the mass of the copper be? (Specific heat capacity of copper = 385 ' + UC + ')' + CWE,
    '%s kg' % g(_m), ['%s kg' % g(CW * 10 / (385 * 200)), '%s kg' % g(CW * 10 / (385 * 180)), '%s kg' % g(CW * 10 / (385 * 30))],
    r'$m\times385\times(200-30) = 1.0\times4200\times(30-20)$，$m = %s$ kg。@1 用了 200 °C 作銅的溫度改變；@2 用了 $200-20$；@3 用了 30 °C。' % g(_m),
    r'$m\times385\times(200-30) = 1.0\times4200\times(30-20)$, so $m = %s$ kg. @1 uses 200 °C as the change for copper; @2 uses $200-20$; @3 uses 30 °C.' % g(_m)))

# ---- M32 中：估計火爐溫度
_dT = 0.8 * CW * 12 / (0.1 * 450)
Q.append(mc(2,
    r'為估計火爐的溫度，把一塊 0.10 kg 的鋼放在爐中一段長時間，然後迅速放入 0.80 kg、20 °C 的水中，水溫最後升至 32 °C。假設沒有熱散失，火爐的溫度約為多少？（鋼的比熱容量 = 450 ' + UC + '）' + CWZ,
    r'To estimate the temperature of a furnace, a 0.10 kg steel block is left in the furnace for a long time and then quickly put into 0.80 kg of water at 20 °C. The water temperature finally rises to 32 °C. Assuming no heat loss, what is the approximate temperature of the furnace? (Specific heat capacity of steel = 450 ' + UC + ')' + CWE,
    tC(32 + _dT), [tC(_dT), tC(20 + _dT), tC(_dT - 32)],
    r'$0.10\times450\times(T-32) = 0.80\times4200\times(32-20)$，$T - 32 = %s$，$T = %s$ °C。@1 只是鋼的溫度改變，忘了加 32 °C；@2 加了水的初溫 20 °C 而非末溫；@3 減去而非加上 32 °C。' % (d(_dT), d(32 + _dT)),
    r'$0.10\times450\times(T-32) = 0.80\times4200\times(32-20)$, $T - 32 = %s$, so $T = %s$ °C. @1 is only the temperature change of the steel (forgetting to add 32 °C); @2 adds the initial water temperature 20 °C instead of the final one; @3 subtracts 32 °C instead of adding it.' % (d(_dT), d(32 + _dT))))

# ---- M33 中：熱水質量加倍
_T = mixT((0.4, 80), (0.2, 20))
Q.append(mc(2,
    r'把 0.20 kg、80 °C 的熱水與 0.20 kg、20 °C 的冷水混合，末溫為 50 °C。若把熱水的質量改為 0.40 kg，其他不變，末溫會是多少？假設沒有熱散失。',
    r'0.20 kg of hot water at 80 °C is mixed with 0.20 kg of cold water at 20 °C and the final temperature is 50 °C. If the mass of hot water is changed to 0.40 kg with everything else unchanged, what will the final temperature be? Assume no heat loss.',
    tC(_T), ['80 °C', '50 °C', '65 °C'],
    r'$0.40(80-T) = 0.20(T-20)$，$T = %s$ °C。@1 誤以為冷水的溫度上升加倍（$20+2\times30$）；@2 誤以為末溫不變；@3 誤以為熱水的溫度下降減半（$80-15$）。' % d(_T),
    r'$0.40(80-T) = 0.20(T-20)$, so $T = %s$ °C. @1 wrongly doubles the rise of the cold water ($20+2\times30$); @2 wrongly assumes no change; @3 wrongly halves the fall of the hot water ($80-15$).' % d(_T)))

# ---- M34 中：奶茶
_T = mixT((0.20 * CW, 85), (0.030 * 3900, 5))
Q.append(mc(2,
    r'把 0.030 kg、5 °C 的鮮奶（比熱容量 = 3900 ' + UC + r'）加入 0.20 kg、85 °C 的茶（比熱容量 = 4200 ' + UC + r'）中。假設沒有熱散失，奶茶的溫度是多少？',
    r'0.030 kg of fresh milk (specific heat capacity = 3900 ' + UC + r') at 5 °C is added to 0.20 kg of tea (specific heat capacity = 4200 ' + UC + r') at 85 °C. Assuming no heat loss, what is the temperature of the milk tea?',
    tC(_T), ['45 °C', tC(mixT((CW, 85), (3900, 5))), tC(mixT((0.2 * CW, 5), (0.03 * 3900, 85)))],
    r'$0.20\times4200\times(85-T) = 0.030\times3900\times(T-5)$，$T = %s$ °C。@1 是簡單平均；@2 沒有計入質量；@3 把兩個初溫對調。' % d(_T),
    r'$0.20\times4200\times(85-T) = 0.030\times3900\times(T-5)$, so $T = %s$ °C. @1 is the simple average; @2 ignores the masses; @3 swaps the two initial temperatures.' % d(_T)))

# ---- M35 中：玻璃杯吸熱
_T = mixT((0.15 * 840, 22), (0.25 * CW, 90))
Q.append(mc(2,
    r'把 0.25 kg、90 °C 的熱水倒入一個 0.15 kg、22 °C 的玻璃杯中。假設沒有熱散失到周圍，水的最終溫度是多少？（玻璃的比熱容量 = 840 ' + UC + '）' + CWZ,
    r'0.25 kg of hot water at 90 °C is poured into a 0.15 kg glass cup at 22 °C. Assuming no heat loss to the surroundings, what is the final temperature of the water? (Specific heat capacity of glass = 840 ' + UC + ')' + CWE,
    tC(_T), ['90 °C', '56 °C', tC(mixT((0.15, 22), (0.25, 90)))],
    r'$0.25\times4200\times(90-T) = 0.15\times840\times(T-22)$，$T = %s$ °C。@1 忽略了杯吸收的能量；@2 是簡單平均；@3 當玻璃的比熱容量與水相同。' % d(_T),
    r'$0.25\times4200\times(90-T) = 0.15\times840\times(T-22)$, so $T = %s$ °C. @1 ignores the energy absorbed by the glass; @2 is the simple average; @3 treats glass as having the specific heat capacity of water.' % d(_T)))

# ---- M36 中：兩塊不同金屬同時放入水
_T = mixT((0.2 * 900, 100), (0.2 * 385, 100), (0.5 * CW, 20))
Q.append(mc(2,
    r'把 0.20 kg 的鋁塊和 0.20 kg 的銅塊同時由沸水（100 °C）中取出，一起放入 0.50 kg、20 °C 的水中。假設沒有熱散失，最終溫度是多少？（鋁的比熱容量 = 900 ' + UC + '，銅的比熱容量 = 385 ' + UC + '）' + CWZ,
    r'A 0.20 kg aluminium block and a 0.20 kg copper block are taken out of boiling water (100 °C) and put together into 0.50 kg of water at 20 °C. Assuming no heat loss, what is the final temperature? (Specific heat capacities: aluminium = 900 ' + UC + ', copper = 385 ' + UC + ')' + CWE,
    tC(_T), [tC(mixT((180, 100), (2100, 20))), tC(mixT((0.4, 100), (0.5, 20))), '60 °C'],
    r'$(0.20\times900+0.20\times385)(100-T) = 0.50\times4200\times(T-20)$，$T = %s$ °C。@1 漏了銅塊；@2 當兩塊金屬的比熱容量與水相同；@3 是簡單平均。' % d(_T),
    r'$(0.20\times900+0.20\times385)(100-T) = 0.50\times4200\times(T-20)$, so $T = %s$ °C. @1 leaves out the copper block; @2 treats the metals as having the specific heat capacity of water; @3 is the simple average.' % d(_T)))

# ---- M37 中：所需熱水溫度
_dT = 1.5 * 14 / 0.5
Q.append(mc(2,
    r'把 0.50 kg 的熱水加入 1.5 kg、16 °C 的水中，要令混合後的溫度為 30 °C。假設沒有熱散失，熱水的溫度應是多少？',
    r'0.50 kg of hot water is added to 1.5 kg of water at 16 °C so that the mixture is at 30 °C. Assuming no heat loss, what should the temperature of the hot water be?',
    tC(30 + _dT), [tC(_dT), tC(16 + _dT), tC(30 + 0.5 * 14 / 1.5)],
    r'$0.50(T-30) = 1.5(30-16)$，$T - 30 = %s$，$T = %s$ °C。@1 忘了加 30 °C；@2 加了 16 °C 而非 30 °C；@3 把兩個質量對調。' % (d(_dT), d(30 + _dT)),
    r'$0.50(T-30) = 1.5(30-16)$, $T - 30 = %s$, so $T = %s$ °C. @1 forgets to add 30 °C; @2 adds 16 °C instead of 30 °C; @3 swaps the two masses.' % (d(_dT), d(30 + _dT))))

# ---- M38 中：金屬杯（句子）
Q.append(mcs(2,
    r'一個金屬杯盛有 20 °C 的冷水（杯也是 20 °C），把 80 °C 的熱水倒入杯中。假設沒有熱散失到周圍，以下哪些敍述是正確的？\par (1) 金屬杯吸收了能量。\par (2) 最終溫度比用同樣的水但改用發泡膠杯時低。\par (3) 熱水放出的能量等於冷水吸收的能量。',
    r'A metal cup contains cold water at 20 °C (the cup is also at 20 °C). Hot water at 80 °C is poured into the cup. Assuming no heat loss to the surroundings, which of the following statements are correct?\par (1) The metal cup absorbs energy.\par (2) The final temperature is lower than when the same water is used in a polystyrene cup.\par (3) The energy given out by the hot water equals the energy absorbed by the cold water.',
    '12', ['1', '13', '123'],
    r'(1) 正確：杯的溫度由 20 °C 上升。(2) 正確：熱水放出的能量有一部分給了杯，所以末溫較低（發泡膠杯的熱容量可忽略）。(3) 錯誤：熱水放出的能量 = 冷水吸收的能量 + 杯吸收的能量。',
    r'(1) is correct: the temperature of the cup rises from 20 °C. (2) is correct: part of the energy from the hot water goes to the cup, so the final temperature is lower (a polystyrene cup has negligible heat capacity). (3) is wrong: energy given out by hot water = energy absorbed by cold water + energy absorbed by the cup.'))

# ---- M39 中：熱容量之比
Q.append(mc(2,
    r'把一個 80 °C 的物體 X 放入 20 °C 的水中，最終溫度為 30 °C。假設沒有熱散失，X 的熱容量與水的熱容量之比是多少？',
    r'An object X at 80 °C is put into water at 20 °C. The final temperature is 30 °C. Assuming no heat loss, what is the ratio of the heat capacity of X to that of the water?',
    '1 : 5', ['5 : 1', '3 : 8', '1 : 6'],
    r'$C_X(80-30) = C_w(30-20)$，$C_X : C_w = 10 : 50 = 1 : 5$。@1 把比例倒轉；@2 用了溫度讀數 30 : 80；@3 用了 $(30-20) : (80-20)$。',
    r'$C_X(80-30) = C_w(30-20)$, so $C_X : C_w = 10 : 50 = 1 : 5$. @1 inverts the ratio; @2 uses the readings 30 : 80; @3 uses $(30-20) : (80-20)$.'))

# ---- M40 中：鋁塊由沸水放入水（有圖）
_T = mixT((0.12 * 900, 100), (0.50 * CW, 20))
Q.append(mc(2,
    r'圖中，一塊 0.12 kg 的鋁塊在沸水中加熱一段時間後，迅速轉移到發泡膠杯內 0.50 kg、20 °C 的水中。假設沒有熱散失，杯中水的最終溫度是多少？（鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
    r'In the figure, a 0.12 kg aluminium block is heated in boiling water for some time and then quickly transferred into 0.50 kg of water at 20 °C in a polystyrene cup. Assuming no heat loss, what is the final temperature of the water? (Specific heat capacity of aluminium = 900 ' + UC + ')' + CWE,
    tC(_T), [tC(mixT((900, 100), (CW, 20))), tC(mixT((0.12, 100), (0.5, 20))), '60 °C'],
    r'$0.12\times900\times(100-T) = 0.50\times4200\times(T-20)$，$T = %s$ °C。@1 沒有計入質量；@2 當鋁的比熱容量與水相同；@3 是簡單平均。' % d(_T),
    r'$0.12\times900\times(100-T) = 0.50\times4200\times(T-20)$, so $T = %s$ °C. @1 ignores the masses; @2 treats aluminium as having the specific heat capacity of water; @3 is the simple average.' % d(_T),
    fig_zh=fig_method('zh', '鋁塊'), fig_en=fig_method('en', 'aluminium block')))

# ---- M41 難：熱散失百分比
_Th = 0.2 * CW * 39; _Tc = 0.3 * CW * 21; _lost = _Th - _Tc
Q.append(mc(3,
    r'把 0.20 kg、80 °C 的熱水倒入 0.30 kg、20 °C 的冷水中，量得最終溫度為 41 °C。熱水放出的能量中，約有百分之幾散失到周圍？' + CWZ,
    r'0.20 kg of hot water at 80 °C is poured into 0.30 kg of cold water at 20 °C. The measured final temperature is 41 °C. Roughly what percentage of the energy given out by the hot water is lost to the surroundings?' + CWE,
    g(_lost / _Th * 100) + r'\%', [g(_lost / _Tc * 100) + r'\%', g(3 / 44 * 100, 2) + r'\%', g(3 / 24 * 100) + r'\%'],
    r'熱水放出 $0.20\times4200\times39 = %d$ J；冷水吸收 $0.30\times4200\times21 = %d$ J；散失 $%d$ J，佔 $\dfrac{%d}{%d} = %s\%%$。@1 除以冷水吸收的能量；@2、@3 只比較溫度（沒有熱散失時末溫應為 44 °C）。' % (_Th, _Tc, _lost, _lost, _Th, g(_lost / _Th * 100)),
    r'Hot water gives out $0.20\times4200\times39 = %d$ J; cold water absorbs $0.30\times4200\times21 = %d$ J; $%d$ J is lost, i.e. $\dfrac{%d}{%d} = %s\%%$. @1 divides by the energy absorbed by the cold water; @2 and @3 only compare temperatures (without heat loss the final temperature would be 44 °C).' % (_Th, _Tc, _lost, _lost, _Th, g(_lost / _Th * 100))))

# ---- M42 難：有量熱器，求金屬比熱容量
_c = (0.08 * 900 + 0.15 * CW) * 10 / (0.2 * 70)
Q.append(mc(3,
    r'把一塊 0.20 kg、100 °C 的金屬放入一個 0.080 kg 的鋁杯中，杯內有 0.15 kg 的水，杯和水的溫度均為 20 °C。最終溫度為 30 °C。假設沒有熱散失到周圍，該金屬的比熱容量是多少？（鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
    r'A 0.20 kg metal block at 100 °C is put into an aluminium cup of mass 0.080 kg containing 0.15 kg of water. The cup and the water are both at 20 °C. The final temperature is 30 °C. Assuming no heat loss to the surroundings, what is the specific heat capacity of the metal? (Specific heat capacity of aluminium = 900 ' + UC + ')' + CWE,
    d(_c) + ' ' + UC, [d(0.15 * CW * 10 / 14) + ' ' + UC, d(702 * 10 / 20) + ' ' + UC, d(0.23 * CW * 10 / 14) + ' ' + UC],
    r'$0.20\,c\,(100-30) = (0.080\times900+0.15\times4200)(30-20)$，$c = \dfrac{7020}{14} = %s$ %s。@1 忽略了鋁杯；@2 用了 100 °C 作金屬的溫度改變；@3 把鋁杯當作水。' % (d(_c), UC),
    r'$0.20\,c\,(100-30) = (0.080\times900+0.15\times4200)(30-20)$, so $c = \dfrac{7020}{14} = %s$ %s. @1 ignores the aluminium cup; @2 uses 100 °C as the change for the metal; @3 treats the cup as water.' % (d(_c), UC)))

# ---- M43 難：先後放入兩杯水
_C = 0.5 * 385; _W = 0.2 * CW
_T1 = mixT((_C, 100), (_W, 20)); _T2 = mixT((_C, _T1), (_W, 20))
Q.append(mc(3,
    r'把一塊 0.50 kg、100 °C 的銅放入杯 A 內 0.20 kg、20 °C 的水中，達到熱平衡後，立即把銅塊轉移到杯 B 內另外 0.20 kg、20 °C 的水中。假設沒有熱散失，杯 B 的水的最終溫度是多少？（銅的比熱容量 = 385 ' + UC + '）' + CWZ,
    r'A 0.50 kg copper block at 100 °C is put into 0.20 kg of water at 20 °C in cup A. After thermal equilibrium is reached, the block is immediately transferred into another 0.20 kg of water at 20 °C in cup B. Assuming no heat loss, what is the final temperature of the water in cup B? (Specific heat capacity of copper = 385 ' + UC + ')' + CWE,
    tC(_T2), [tC(_T1), tC(mixT((_C, 100), (2 * _W, 20))), tC(20 + (_T1 - 20) / 2)],
    r'杯 A：$192.5(100-T_1) = 840(T_1-20)$，$T_1 = %s$ °C。杯 B：$192.5(%s-T_2) = 840(T_2-20)$，$T_2 = %s$ °C。@1 是杯 A 的末溫；@2 是把銅一次放入 0.40 kg 水的末溫；@3 誤以為杯 B 的溫度上升是杯 A 的一半。' % (g(_T1), g(_T1), g(_T2)),
    r'Cup A: $192.5(100-T_1) = 840(T_1-20)$, $T_1 = %s$ °C. Cup B: $192.5(%s-T_2) = 840(T_2-20)$, $T_2 = %s$ °C. @1 is the final temperature in cup A; @2 is the result of putting the copper into 0.40 kg of water at once; @3 wrongly takes the rise in cup B as half that in cup A.' % (g(_T1), g(_T1), g(_T2))))

# ---- M44 難：求杯的熱容量（冷水在杯中）
_C = 0.1 * CW * 42 / 18 - 0.2 * CW
Q.append(mc(3,
    r'一個杯盛有 0.20 kg、20 °C 的水。把 0.10 kg、80 °C 的熱水倒入杯中，最終溫度為 38 °C。假設沒有熱散失到周圍，杯的熱容量是多少？' + CWZ,
    r'A cup contains 0.20 kg of water at 20 °C. 0.10 kg of hot water at 80 °C is poured into the cup and the final temperature is 38 °C. Assuming no heat loss to the surroundings, what is the heat capacity of the cup?' + CWE,
    d(_C) + ' ' + UH, [d(0.1 * CW * 42 / 18) + ' ' + UH, d(0.1 * CW * 42 / 18 + 0.2 * CW) + ' ' + UH, d(0.1 * CW * 42 / 18 - 0.1 * CW) + ' ' + UH],
    r'$0.10\times4200\times(80-38) = (0.20\times4200 + C)(38-20)$，$980 = 840 + C$，$C = %s$ %s。@1 是杯和冷水的總熱容量；@2 加上而非減去冷水的熱容量；@3 錯用了熱水的質量 0.10 kg。' % (d(_C), UH),
    r'$0.10\times4200\times(80-38) = (0.20\times4200 + C)(38-20)$, $980 = 840 + C$, so $C = %s$ %s. @1 is the total heat capacity of the cup and cold water; @2 adds instead of subtracting the heat capacity of the cold water; @3 wrongly uses the mass of hot water 0.10 kg.' % (d(_C), UH)))

# ---- M45 難：液體 X 與杯中的水
_c = (0.2 * CW + 100) * 15 / (0.3 * 30)
Q.append(mc(3,
    r'一個熱容量為 100 ' + UH + r' 的杯盛有 0.20 kg、15 °C 的水。把 0.30 kg、60 °C 的液體 X 倒入杯中，最終溫度為 30 °C。假設沒有熱散失到周圍，X 的比熱容量是多少？' + CWZ,
    r'A cup of heat capacity 100 ' + UH + r' contains 0.20 kg of water at 15 °C. 0.30 kg of liquid X at 60 °C is poured into the cup and the final temperature is 30 °C. Assuming no heat loss to the surroundings, what is the specific heat capacity of X?' + CWE,
    g(_c) + ' ' + UC, [d(0.2 * CW * 15 / 9) + ' ' + UC, d(940 * 15 / (0.3 * 45)) + ' ' + UC, d(940 * 30 / (0.3 * 15)) + ' ' + UC],
    r'$0.30\,c_X(60-30) = (0.20\times4200+100)(30-15)$，$c_X = \dfrac{14\,100}{9} = %s$ %s。@1 忽略了杯；@2 用了 $60-15$ 作 X 的溫度改變；@3 把兩個溫度改變對調。' % (g(_c), UC),
    r'$0.30\,c_X(60-30) = (0.20\times4200+100)(30-15)$, so $c_X = \dfrac{14\,100}{9} = %s$ %s. @1 ignores the cup; @2 uses $60-15$ as the change for X; @3 swaps the two temperature changes.' % (g(_c), UC)))

# ---- M46 難：代數式
Q.append(mc(3,
    r'把一塊質量 $m$、比熱容量 $c$、溫度 $\theta_1$ 的金屬放入質量 $M$、溫度 $\theta_2$ 的水中（水的比熱容量為 $c_w$，$\theta_1 > \theta_2$）。假設沒有熱散失，最終溫度是',
    r'A metal block of mass $m$, specific heat capacity $c$ and temperature $\theta_1$ is put into water of mass $M$ at temperature $\theta_2$ (specific heat capacity of water $= c_w$, $\theta_1 > \theta_2$). Assuming no heat loss, the final temperature is',
    r'$\dfrac{mc\theta_1+Mc_w\theta_2}{mc+Mc_w}$',
    [r'$\dfrac{m\theta_1+M\theta_2}{m+M}$', r'$\dfrac{mc\theta_2+Mc_w\theta_1}{mc+Mc_w}$', r'$\dfrac{mc\theta_1-Mc_w\theta_2}{mc-Mc_w}$'],
    r'$mc(\theta_1-\theta) = Mc_w(\theta-\theta_2)$，整理得 $\theta = \dfrac{mc\theta_1+Mc_w\theta_2}{mc+Mc_w}$。@1 漏了比熱容量；@2 把溫度配錯；@3 符號錯誤。',
    r'$mc(\theta_1-\theta) = Mc_w(\theta-\theta_2)$ gives $\theta = \dfrac{mc\theta_1+Mc_w\theta_2}{mc+Mc_w}$. @1 leaves out the specific heat capacities; @2 pairs the temperatures wrongly; @3 has a sign error.'))

# ---- M47 難：分兩次加熱水，杯有熱容量
_T1 = mixT((0.2 * CW, 20), (200, 20), (0.1 * CW, 80)); _T2 = mixT((0.3 * CW + 200, _T1), (0.1 * CW, 80))
Q.append(mc(3,
    r'一個熱容量為 200 ' + UH + r' 的杯盛有 0.20 kg、20 °C 的水。先把 0.10 kg、80 °C 的熱水倒入杯中，達到熱平衡後，再倒入另外 0.10 kg、80 °C 的熱水。假設沒有熱散失到周圍，最終溫度是多少？' + CWZ,
    r'A cup of heat capacity 200 ' + UH + r' contains 0.20 kg of water at 20 °C. 0.10 kg of hot water at 80 °C is poured in; after thermal equilibrium, another 0.10 kg of hot water at 80 °C is poured in. Assuming no heat loss to the surroundings, what is the final temperature?' + CWE,
    tC(_T2), ['50 °C', tC(_T1), tC(20 + 2 * (_T1 - 20))],
    r'第一次：$420(80-T_1) = (840+200)(T_1-20)$，$T_1 = %s$ °C。第二次：$420(80-T_2) = (1260+200)(T_2-%s)$，$T_2 = %s$ °C。（亦可一次過計：$420\times2\times(80-T) = 1040(T-20)$。）@1 忽略了杯；@2 只計了第一次；@3 誤以為溫度上升加倍。' % (g(_T1), g(_T1), g(_T2)),
    r'First pour: $420(80-T_1) = (840+200)(T_1-20)$, $T_1 = %s$ °C. Second pour: $420(80-T_2) = (1260+200)(T_2-%s)$, $T_2 = %s$ °C. (Or in one step: $420\times2\times(80-T) = 1040(T-20)$.) @1 ignores the cup; @2 is only the first pour; @3 wrongly doubles the rise.' % (g(_T1), g(_T1), g(_T2))))

# ---- M48 難：句子（溫度改變與能量）
Q.append(mcs(3,
    r'杯 X 盛有 0.10 kg、80 °C 的水，杯 Y 盛有 0.30 kg、20 °C 的水。把兩杯水倒在一起。假設沒有熱散失，以下哪些敍述是正確的？\par (1) 最終溫度為 35 °C。\par (2) X 中的水溫度的下降是 Y 中的水溫度上升的 3 倍。\par (3) X 中的水放出的能量是 Y 中的水吸收的能量的 3 倍。',
    r'Cup X contains 0.10 kg of water at 80 °C and cup Y contains 0.30 kg of water at 20 °C. The two portions of water are poured together. Assuming no heat loss, which of the following statements are correct?\par (1) The final temperature is 35 °C.\par (2) The fall in temperature of the water from X is 3 times the rise in temperature of the water from Y.\par (3) The energy given out by the water from X is 3 times the energy absorbed by the water from Y.',
    '12', ['1', '2', '123'],
    r'(1) 正確：$T = \dfrac{0.10\times80+0.30\times20}{0.40} = 35$ °C。(2) 正確：X 下降 45 °C，Y 上升 15 °C。(3) 錯誤：沒有熱散失，兩者的能量相等。',
    r'(1) is correct: $T = \dfrac{0.10\times80+0.30\times20}{0.40} = 35$ °C. (2) is correct: X falls by 45 °C and Y rises by 15 °C. (3) is wrong: with no heat loss the two energies are equal.'))

# ---- M49 難：球半徑加倍（質量 8 倍）
_k = 5 / 75
_T = (8 * _k * 100 + 20) / (8 * _k + 1)
Q.append(mc(3,
    r'把一個 100 °C 的實心銅球放入一杯 20 °C 的水中，最終溫度為 25 °C。若改用一個半徑是原來 2 倍、同樣是 100 °C 的實心銅球，放入另一杯相同（20 °C、質量相同）的水中，最終溫度約為多少？假設沒有熱散失。',
    r'A solid copper sphere at 100 °C is put into a cup of water at 20 °C and the final temperature is 25 °C. If instead a solid copper sphere of twice the radius, also at 100 °C, is put into an identical cup of water (20 °C, same mass), what is the approximate final temperature? Assume no heat loss.',
    tC(_T), ['60 °C', '30 °C', '25 °C'],
    r'第一次：$C_\text{球}\times75 = C_w\times5$，$C_\text{球} = \dfrac{C_w}{15}$。半徑 2 倍，體積及質量是 8 倍：$\dfrac{8C_w}{15}(100-T) = C_w(T-20)$，$T = %s$ °C。@1 誤以為溫度上升也是 8 倍；@2 只把質量當作 2 倍；@3 誤以為末溫不變。' % g(_T),
    r'First case: $C_\text{sphere}\times75 = C_w\times5$, so $C_\text{sphere} = \dfrac{C_w}{15}$. Twice the radius means 8 times the volume and mass: $\dfrac{8C_w}{15}(100-T) = C_w(T-20)$, $T = %s$ °C. @1 wrongly makes the rise 8 times as large; @2 treats the mass as only doubled; @3 wrongly assumes no change.' % g(_T)))

# ---- M50 難：哪一項不能解釋末溫偏低
Q.append(mc(3,
    r'一名學生把沸水中的金屬塊放入杯中的冷水，量得的最高溫度比他用數據計算的理論末溫低。以下哪一項\textbf{不能}解釋這個結果？',
    r'A student puts a metal block from boiling water into cold water in a cup. The highest temperature he measures is lower than the theoretical final temperature calculated from his data. Which of the following can \textbf{NOT} explain this result?',
    ('杯中水的實際質量比記錄的少', 'The actual mass of water in the cup was less than the recorded value.'),
    [('混合期間有能量散失到周圍', 'Energy was lost to the surroundings during mixing.'),
     ('金屬塊在轉移時在空氣中冷卻了', 'The metal block cooled in air during the transfer.'),
     ('杯本身吸收了一部分能量', 'The cup itself absorbed some of the energy.')],
    r'@1、@2、@3 都令水實際得到的能量比計算時少，所以末溫偏低。若水的實際質量比記錄的少，水溫應上升得比計算值更多，量得的溫度會偏高，所以不能解釋結果。',
    r'@1, @2 and @3 all make the water receive less energy than assumed, so the final temperature is lower. If the actual mass of water were less than recorded, the water would warm up more than calculated and the measured temperature would be higher, so this cannot explain the result.'))

# =====================================================================
# SQ 30
# =====================================================================

# ---- SQ1 易：兩杯水倒在一起（圖）
_T = mixT((0.15, 85), (0.35, 15))


def _f1(L):
    if L == 'zh':
        return fig_pour(L, ['熱水', '0.15 kg', '85 °C'], ['冷水', '0.35 kg', '15 °C'])
    return fig_pour(L, ['hot water', '0.15 kg', '85 °C'], ['cold water', '0.35 kg', '15 °C'])


Q.append(sq(1,
    r'如圖所示，把一杯熱水倒入另一杯冷水中，然後放在發泡膠杯中攪拌。' + CWZ,
    r'As shown in the figure, a cup of hot water is poured into a cup of cold water and the mixture is stirred in a polystyrene cup.' + CWE,
    [P(1, 2, r'假設沒有熱散失，寫出熱水與冷水之間的能量關係。',
       r'Assuming no heat loss, state the relation between the energies of the hot water and the cold water.',
       r'熱水放出的能量 = 冷水吸收的能量 (1)', r'Energy given out by the hot water = energy absorbed by the cold water (1)', '1'),
     P(2, 3, r'計算混合後的溫度。', r'Calculate the final temperature of the mixture.',
       r'$0.15\times4200\times(85-T) = 0.35\times4200\times(T-15)$ (1M)；$T = %s$ °C (1A)' % d(_T),
       r'$0.15\times4200\times(85-T) = 0.35\times4200\times(T-15)$ (1M); $T = %s$ °C (1A)' % d(_T), '1M+1A'),
     P(1, 2, r'實際量得的溫度比 (b) 的答案低。提出一個原因。',
       r'The measured temperature is lower than the answer in (b). Suggest one reason.',
       r'有能量散失到周圍（或杯／溫度計吸收了能量）。(1)', r'Some energy is lost to the surroundings (or absorbed by the cup / thermometer). (1)', '1')],
    fig_zh=_f1('zh'), fig_en=_f1('en')))

# ---- SQ2 易：混合法量度黃銅比熱容量（圖）
_Tm = 24.7
_Qw = 0.30 * CW * (_Tm - 19.0)
_c = _Qw / (0.25 * (100 - _Tm))
Q.append(sq(1,
    r'圖中，一塊 0.25 kg 的黃銅塊在沸水中加熱，然後迅速轉移到發泡膠杯內 0.30 kg、19.0 °C 的水中。攪拌後，水的最高溫度為 24.7 °C。' + CWZ,
    r'In the figure, a 0.25 kg brass block is heated in boiling water and then quickly transferred into 0.30 kg of water at 19.0 °C in a polystyrene cup. After stirring, the highest temperature of the water is 24.7 °C.' + CWE,
    [P(1, 2, r'為甚麼要讓黃銅塊留在沸水中幾分鐘才取出？', r'Why should the brass block be left in the boiling water for a few minutes before it is taken out?',
       r'使黃銅塊整塊達到沸水的溫度（100 °C）。(1)', r'So that the whole block reaches the temperature of the boiling water (100 °C). (1)', '1'),
     P(2, 3, r'計算水吸收的能量。', r'Calculate the energy absorbed by the water.',
       r'$Q = 0.30\times4200\times(24.7-19.0)$ (1M) $= %s$ J (1A)' % sci(_Qw),
       r'$Q = 0.30\times4200\times(24.7-19.0)$ (1M) $= %s$ J (1A)' % sci(_Qw), '1M+1A'),
     P(2, 3, r'假設沒有熱散失，求黃銅的比熱容量。', r'Assuming no heat loss, find the specific heat capacity of brass.',
       r'$0.25\,c\,(100-24.7) = %s$ (1M)；$c = %s$ %s (1A)' % (d(_Qw, 4), g(_c), UC),
       r'$0.25\,c\,(100-24.7) = %s$ (1M); $c = %s$ %s (1A)' % (d(_Qw, 4), g(_c), UC), '1M+1A'),
     P(1, 2, r'為甚麼轉移黃銅塊時要迅速？', r'Why must the block be transferred quickly?',
       r'減少黃銅塊在空氣中散失的能量（令它進入水時仍接近 100 °C）。(1)', r'To reduce the energy lost by the block to the air (so it is still close to 100 °C when it enters the water). (1)', '1')],
    fig_zh=fig_method('zh', '黃銅塊'), fig_en=fig_method('en', 'brass block')))

# ---- SQ3 中：改變冷水質量（表）
_ms = [0.10, 0.20, 0.30, 0.40]
_Ts = [mixT((0.2, 70), (m, 20)) for m in _ms]
_rows = [[r'冷水質量 $m$ / kg', '0.10', '0.20', '0.30', '0.40'], [r'末溫 / °C', g(_Ts[0]), d(_Ts[1]), '?', g(_Ts[3])]]
_rowe = [[r'mass of cold water $m$ / kg', '0.10', '0.20', '0.30', '0.40'], [r'final temperature / °C', g(_Ts[0]), d(_Ts[1]), '?', g(_Ts[3])]]
Q.append(sq(2,
    r'一名學生每次把 0.20 kg、70 °C 的熱水加入質量為 $m$、20 °C 的冷水中，並記錄末溫。假設沒有熱散失，結果如下表：',
    r'Each time, a student adds 0.20 kg of hot water at 70 °C to cold water of mass $m$ at 20 °C and records the final temperature. Assuming no heat loss, the results are shown in the table:',
    [P(2, 3, r'計算 $m$ = 0.30 kg 時的末溫。', r'Calculate the final temperature when $m$ = 0.30 kg.',
       r'$0.20(70-T) = 0.30(T-20)$ (1M)；$T = %s$ °C (1A)' % d(_Ts[2]), r'$0.20(70-T) = 0.30(T-20)$ (1M); $T = %s$ °C (1A)' % d(_Ts[2]), '1M+1A'),
     P(2, 3, r'描述並解釋末溫隨 $m$ 的變化。', r'Describe and explain how the final temperature varies with $m$.',
       r'$m$ 越大，末溫越低。(1) 熱水放出的能量要分給較多冷水，每 kg 冷水得到的能量較少，冷水溫度上升較少。(1)',
       r'The larger $m$, the lower the final temperature. (1) The energy from the hot water is shared by more cold water, so each kg gains less energy and its temperature rises less. (1)', '1+1'),
     P(1, 2, r'一名同學說：「只要 $m$ 夠大，末溫便會等於 20 °C。」評論這說法。',
       r'A classmate says, "If $m$ is large enough, the final temperature will equal 20 °C." Comment on this statement.',
       r'不正確：末溫會越來越接近 20 °C，但熱水總會放出能量令冷水溫度上升，所以末溫總是高於 20 °C。(1)',
       r'Incorrect: the final temperature gets closer and closer to 20 °C, but the hot water always gives some energy to the cold water, so it is always above 20 °C. (1)', '1')],
    zh_after=tab(_rows, '|l|c|c|c|c|'), en_after=tab(_rowe, '|l|c|c|c|c|')))

# ---- SQ4 中：浴缸（表）
_mh = 90 * 23 / 45
Q.append(sq(2,
    r'一名家長要為浴缸注入 90 kg、40 °C 的水，資料如下表。假設沒有熱散失。',
    r'A parent wants to fill a bathtub with 90 kg of water at 40 °C. The data are given in the table. Assume no heat loss.',
    [P(3, 4, r'計算所需熱水的質量。', r'Calculate the mass of hot water needed.',
       r'設熱水質量 $m$：$m(62-40) = (90-m)(40-17)$ (1M)；$45m = 2070$ (1M)；$m = %s$ kg (1A)' % d(_mh),
       r'Let the mass of hot water be $m$: $m(62-40) = (90-m)(40-17)$ (1M); $45m = 2070$ (1M); $m = %s$ kg (1A)' % d(_mh), '2M+1A'),
     P(1, 2, r'熱水龍頭每分鐘流出 6.0 kg 熱水。開熱水龍頭需時多久？', r'The hot tap delivers 6.0 kg of hot water per minute. How long must the hot tap be on?',
       r'$t = \dfrac{%s}{6.0} = %s$ min (1)' % (d(_mh), g(_mh / 6)), r'$t = \dfrac{%s}{6.0} = %s$ min (1)' % (d(_mh), g(_mh / 6)), '1'),
     P(2, 3, r'實際上浴缸會吸收能量，水亦會散失能量到空氣中。需要的熱水比 (a) 的答案多還是少？解釋你的答案。',
       r'In practice the bathtub absorbs energy and the water loses energy to the air. Is more or less hot water needed than the answer in (a)? Explain your answer.',
       r'較多。(1) 熱水放出的能量有部分被浴缸吸收或散失，要用較多熱水才能令水溫達 40 °C。(1)',
       r'More. (1) Part of the energy from the hot water is absorbed by the tub or lost, so more hot water is needed to reach 40 °C. (1)', '1+1')],
    zh_after=tab([['', '溫度 / °C'], ['熱水龍頭', '62'], ['冷水龍頭', '17'], ['所需溫水', '40']], '|l|c|'),
    en_after=tab([['', 'temperature / °C'], ['hot tap', '62'], ['cold tap', '17'], ['water required', '40']], '|l|c|')))

# ---- SQ5 中：鋁杯（圖）
_Ccup = 0.12 * 900
_T = mixT((_Ccup, 18), (0.25 * CW, 18), (0.20 * CW, 75))
_T0 = mixT((0.25 * CW, 18), (0.20 * CW, 75))
Q.append(sq(2,
    r'圖中，一個 0.12 kg 的鋁杯盛有 0.25 kg 的水，杯和水的溫度均為 18 °C。把 0.20 kg、75 °C 的熱水倒入杯中並攪拌。假設沒有熱散失到周圍。（鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
    r'In the figure, an aluminium cup of mass 0.12 kg contains 0.25 kg of water, both at 18 °C. 0.20 kg of hot water at 75 °C is poured into the cup and stirred. Assume no heat loss to the surroundings. (Specific heat capacity of aluminium = 900 ' + UC + ')' + CWE,
    [P(1, 2, r'求鋁杯的熱容量。', r'Find the heat capacity of the aluminium cup.',
       r'$C = 0.12\times900 = %d$ %s (1)' % (_Ccup, UH), r'$C = 0.12\times900 = %d$ %s (1)' % (_Ccup, UH), '1'),
     P(3, 4, r'計算最終溫度。', r'Calculate the final temperature.',
       r'$0.20\times4200\times(75-T) = (108 + 0.25\times4200)(T-18)$ (1M+1M)；$T = %s$ °C (1A)' % g(_T),
       r'$0.20\times4200\times(75-T) = (108 + 0.25\times4200)(T-18)$ (1M+1M); $T = %s$ °C (1A)' % g(_T), '2M+1A'),
     P(2, 3, r'若改用熱容量可忽略的發泡膠杯，最終溫度會較高還是較低？解釋你的答案。',
       r'If a polystyrene cup of negligible heat capacity is used instead, will the final temperature be higher or lower? Explain your answer.',
       r'較高（約 %s °C）。(1) 熱水放出的能量不用分給杯，全部給冷水。(1)' % g(_T0),
       r'Higher (about %s °C). (1) None of the energy from the hot water goes to the cup; it all goes to the cold water. (1)' % g(_T0), '1+1')],
    fig_zh=fig_cup('zh', block=None, cup='al'), fig_en=fig_cup('en', block=None, cup='al')))

# ---- SQ6 難：銅量熱器 + 百分誤差（圖）
_E = (0.10 * 385 + 0.20 * CW) * 11
_c = _E / (0.30 * 69)
_c2 = 0.20 * CW * 11 / (0.30 * 69)
_err = (_c2 - _c) / _c * 100
Q.append(sq(3,
    r'一塊 0.30 kg、100 °C 的金屬放入一個 0.10 kg 的銅量熱器中，量熱器內有 0.20 kg 的水，量熱器和水的初溫均為 20.0 °C。最終溫度為 31.0 °C。假設沒有熱散失到周圍。（銅的比熱容量 = 385 ' + UC + '）' + CWZ,
    r'A 0.30 kg metal block at 100 °C is put into a copper calorimeter of mass 0.10 kg containing 0.20 kg of water. The calorimeter and water are initially at 20.0 °C. The final temperature is 31.0 °C. Assume no heat loss to the surroundings. (Specific heat capacity of copper = 385 ' + UC + ')' + CWE,
    [P(2, 3, r'計算水和量熱器吸收的總能量。', r'Calculate the total energy absorbed by the water and the calorimeter.',
       r'$Q = (0.10\times385 + 0.20\times4200)(31.0-20.0)$ (1M) $= %s$ J (1A)' % sci(_E), r'$Q = (0.10\times385 + 0.20\times4200)(31.0-20.0)$ (1M) $= %s$ J (1A)' % sci(_E), '1M+1A'),
     P(2, 3, r'求金屬的比熱容量。', r'Find the specific heat capacity of the metal.',
       r'$0.30\,c\,(100-31.0) = %s$ (1M)；$c = %s$ %s (1A)' % (d(_E, 5), g(_c), UC), r'$0.30\,c\,(100-31.0) = %s$ (1M); $c = %s$ %s (1A)' % (d(_E, 5), g(_c), UC), '1M+1A'),
     P(2, 3, r'一名學生計算時忽略了量熱器。求他所得的比熱容量，以及與 (b) 答案相比的百分誤差。',
       r'A student ignores the calorimeter in his calculation. Find the specific heat capacity he obtains and its percentage error compared with the answer in (b).',
       r'$c_1 = \dfrac{0.20\times4200\times11.0}{0.30\times69.0} = %s$ %s (1)；百分誤差 $= \dfrac{%s-%s}{%s}\times100\%% = %s\%%$（偏小約 %s\%%）(1)' % (g(_c2), UC, g(_c2), g(_c), g(_c), '-' + g(-_err, 2), g(-_err, 2)),
       r'$c_1 = \dfrac{0.20\times4200\times11.0}{0.30\times69.0} = %s$ %s (1); percentage error $= \dfrac{%s-%s}{%s}\times100\%% = %s\%%$ (about %s\%% too small) (1)' % (g(_c2), UC, g(_c2), g(_c), g(_c), '-' + g(-_err, 2), g(-_err, 2)), '1+1')],
    fig_zh=fig_cup('zh', block='金屬塊', cup='cu'), fig_en=fig_cup('en', block='metal block', cup='cu')))

# ---- SQ7 中：T–t 線圖求液體 Y 比熱容量
_cY = 0.25 * CW * 25 / (0.4 * 35)


def _g7(L):
    return fig_graph(L, [(curve(75, 40, 1.0), ('液體 Y' if L == 'zh' else 'liquid Y'), (2.0, 57), 'above right', True),
                         (curve(15, 40, 1.0), ('水' if L == 'zh' else 'water'), (2.0, 27), 'below right', True)],
                     8, 10, 80, 0.5, 5, M[L]['time'], M[L]['temp'], cell=0.4, xlab_every=2, ylab_every=2)


Q.append(sq(2,
    r'0.40 kg 的熱液體 Y 與 0.25 kg 的冷水放在一個隔熱容器內，兩者以一塊薄金屬片相隔（金屬片吸收的能量可忽略）。圖顯示兩者的溫度隨時間的變化。假設沒有熱散失到周圍。' + CWZ,
    r'0.40 kg of hot liquid Y and 0.25 kg of cold water are kept in an insulated container, separated by a thin metal sheet (energy absorbed by the sheet is negligible). The graph shows how their temperatures vary with time. Assume no heat loss to the surroundings.' + CWE,
    [P(1, 2, r'由線圖讀出兩者的最終溫度。', r'Read the final temperature of the two liquids from the graph.', r'40 °C (1)', r'40 °C (1)', '1'),
     P(2, 3, r'計算水吸收的能量。', r'Calculate the energy absorbed by the water.',
       r'$Q = 0.25\times4200\times(40-15)$ (1M) $= %s$ J (1A)' % sci(0.25 * CW * 25), r'$Q = 0.25\times4200\times(40-15)$ (1M) $= %s$ J (1A)' % sci(0.25 * CW * 25), '1M+1A'),
     P(2, 3, r'求液體 Y 的比熱容量。', r'Find the specific heat capacity of liquid Y.',
       r'$0.40\,c_Y(75-40) = %d$ (1M)；$c_Y = %s$ %s (1A)' % (0.25 * CW * 25, d(_cY), UC), r'$0.40\,c_Y(75-40) = %d$ (1M); $c_Y = %s$ %s (1A)' % (0.25 * CW * 25, d(_cY), UC), '1M+1A'),
     P(1, 2, r'解釋為甚麼兩條線最後都變成水平並重合。', r'Explain why the two curves finally become horizontal and meet.',
       r'兩者達到熱平衡，溫度相同，之間不再有淨能量轉移，所以溫度不再改變。(1)', r'They reach thermal equilibrium at the same temperature, so there is no more net energy transfer and the temperatures stop changing. (1)', '1')],
    fig_zh=_g7('zh'), fig_en=_g7('en')))

# ---- SQ8 易：咖啡加奶
_T = mixT((0.18 * CW, 88), (0.040 * 3900, 6))
Q.append(sq(1,
    r'一名學生把 0.040 kg、6 °C 的牛奶加入 0.18 kg、88 °C 的咖啡中。咖啡的比熱容量 = 4200 ' + UC + '，牛奶的比熱容量 = 3900 ' + UC + '。假設沒有熱散失。',
    r'A student adds 0.040 kg of milk at 6 °C to 0.18 kg of coffee at 88 °C. Specific heat capacity of coffee = 4200 ' + UC + ', specific heat capacity of milk = 3900 ' + UC + '. Assume no heat loss.',
    [P(1, 2, r'設最終溫度為 $T$，寫出咖啡放出的能量的表達式。', r'Let the final temperature be $T$. Write an expression for the energy given out by the coffee.',
       r'$0.18\times4200\times(88-T)$ (1)', r'$0.18\times4200\times(88-T)$ (1)', '1'),
     P(3, 4, r'求 $T$。', r'Find $T$.',
       r'$0.18\times4200\times(88-T) = 0.040\times3900\times(T-6)$ (1M+1M)；$T = %s$ °C (1A)' % g(_T),
       r'$0.18\times4200\times(88-T) = 0.040\times3900\times(T-6)$ (1M+1M); $T = %s$ °C (1A)' % g(_T), '2M+1A'),
     P(1, 2, r'提出一個方法，令加奶後的咖啡溫度更低。', r'Suggest one way to make the coffee cooler after adding milk.',
       r'加入較多牛奶／用溫度較低的牛奶。(1)', r'Add more milk / use colder milk. (1)', '1')]))

# ---- SQ9 中：保溫壺的熱容量
_Q9 = 0.5 * CW * 6
_C9 = _Q9 / 65
Q.append(sq(2,
    r'把 0.50 kg、95 °C 的熱水倒入一個 24 °C 的空保溫壺內，蓋好後壺內的水溫降至 89 °C 並保持穩定。假設沒有熱散失到周圍。' + CWZ,
    r'0.50 kg of hot water at 95 °C is poured into an empty vacuum flask at 24 °C. After the lid is closed, the water temperature falls to 89 °C and stays steady. Assume no heat loss to the surroundings.' + CWE,
    [P(2, 3, r'計算熱水放出的能量。', r'Calculate the energy given out by the hot water.',
       r'$Q = 0.50\times4200\times(95-89)$ (1M) $= %s$ J (1A)' % sci(_Q9), r'$Q = 0.50\times4200\times(95-89)$ (1M) $= %s$ J (1A)' % sci(_Q9), '1M+1A'),
     P(2, 3, r'求保溫壺的熱容量。', r'Find the heat capacity of the flask.',
       r'$C(89-24) = %d$ (1M)；$C = %s$ %s (1A)' % (_Q9, g(_C9), UH), r'$C(89-24) = %d$ (1M); $C = %s$ %s (1A)' % (_Q9, g(_C9), UH), '1M+1A'),
     P(1, 2, r'有人建議先用熱水把保溫壺「暖壺」，倒掉後才注入熱水。解釋這樣做的好處。',
       r'Someone suggests warming the flask with some hot water first, pouring it away, and then filling it. Explain the advantage of doing so.',
       r'保溫壺已接近熱水的溫度，再注入的熱水不需把能量給壺，溫度下降較少。(1)', r'The flask is already near the temperature of the hot water, so the new hot water gives little energy to the flask and its temperature falls less. (1)', '1')]))

# ---- SQ10 中：估計火焰溫度
_Q10 = 0.40 * CW * 11
_Tf = 29 + _Q10 / (0.050 * 450)
Q.append(sq(2,
    r'為估計本生燈火焰的溫度，一名學生用鉗把一顆 0.050 kg 的鋼螺栓放在火焰中加熱數分鐘，然後迅速把它放入 0.40 kg、18 °C 的水中，水溫最後升至 29 °C。（鋼的比熱容量 = 450 ' + UC + '）' + CWZ,
    r'To estimate the temperature of a Bunsen flame, a student holds a 0.050 kg steel bolt in the flame with tongs for a few minutes, then quickly drops it into 0.40 kg of water at 18 °C. The water temperature finally rises to 29 °C. (Specific heat capacity of steel = 450 ' + UC + ')' + CWE,
    [P(2, 3, r'計算水吸收的能量。', r'Calculate the energy absorbed by the water.',
       r'$Q = 0.40\times4200\times(29-18)$ (1M) $= %s$ J (1A)' % sci(_Q10), r'$Q = 0.40\times4200\times(29-18)$ (1M) $= %s$ J (1A)' % sci(_Q10), '1M+1A'),
     P(2, 3, r'假設沒有熱散失，估計火焰的溫度。', r'Assuming no heat loss, estimate the temperature of the flame.',
       r'$0.050\times450\times(T-29) = %d$ (1M)；$T = %s$ °C (1A)' % (_Q10, g(_Tf)), r'$0.050\times450\times(T-29) = %d$ (1M); $T = %s$ °C (1A)' % (_Q10, g(_Tf)), '1M+1A'),
     P(2, 3, r'火焰的真實溫度比 (b) 的估計值高還是低？解釋你的答案。', r'Is the true temperature of the flame higher or lower than the estimate in (b)? Explain your answer.',
       r'較高。(1) 螺栓在轉移時散失能量，放入水時亦有能量散失到周圍，水吸收的能量比螺栓放出的少，所以估計值偏低。(1)',
       r'Higher. (1) The bolt loses energy during the transfer and some energy is lost when it enters the water, so the water absorbs less than the bolt gives out and the estimate is too low. (1)', '1+1')]))

# ---- SQ11 難：兩次實驗（液體 P）
_cP = CW * 16 / 44
_T2 = mixT((0.4 * _cP, 80), (0.2 * CW, 20))
Q.append(sq(3,
    r'實驗一：把 0.20 kg、80 °C 的液體 P 與 0.20 kg、20 °C 的水混合，末溫為 36 °C。假設沒有熱散失。' + CWZ,
    r'Experiment 1: 0.20 kg of liquid P at 80 °C is mixed with 0.20 kg of water at 20 °C. The final temperature is 36 °C. Assume no heat loss.' + CWE,
    [P(2, 3, r'求 P 的比熱容量。', r'Find the specific heat capacity of P.',
       r'$0.20\,c_P(80-36) = 0.20\times4200\times(36-20)$ (1M)；$c_P = %s$ %s (1A)' % (g(_cP), UC),
       r'$0.20\,c_P(80-36) = 0.20\times4200\times(36-20)$ (1M); $c_P = %s$ %s (1A)' % (g(_cP), UC), '1M+1A'),
     P(2, 3, r'實驗二：把 0.40 kg、80 °C 的 P 與 0.20 kg、20 °C 的水混合。預測末溫。',
       r'Experiment 2: 0.40 kg of P at 80 °C is mixed with 0.20 kg of water at 20 °C. Predict the final temperature.',
       r'$0.40\times%s\times(80-T) = 0.20\times4200\times(T-20)$ (1M)；$T = %s$ °C (1A)' % (g(_cP), g(_T2)),
       r'$0.40\times%s\times(80-T) = 0.20\times4200\times(T-20)$ (1M); $T = %s$ °C (1A)' % (g(_cP), g(_T2)), '1M+1A'),
     P(2, 3, r'一名學生說：「P 的質量加倍，水的溫度上升也會加倍。」利用你的答案評論這說法，並解釋原因。',
       r'A student says, "Doubling the mass of P doubles the temperature rise of the water." Comment on this statement using your answer, and explain why.',
       r'不正確：水的溫度上升由 16 °C 變為 %s °C，少於 32 °C。(1) 末溫升高後，P 的溫度下降（$80-T$）變小，所以 P 放出的能量不足原來的 2 倍。(1)' % g(_T2 - 20),
       r'Incorrect: the rise of the water changes from 16 °C to %s °C, less than 32 °C. (1) As the final temperature is higher, the fall of P ($80-T$) is smaller, so P gives out less than twice the original energy. (1)' % g(_T2 - 20), '1+1')]))

# ---- SQ12 易：湯包放入熱水
_T = mixT((0.40 * 3800, 4), (1.5 * CW, 70))
Q.append(sq(1,
    r'把一包 0.40 kg、4 °C 的冷藏湯包（比熱容量 = 3800 ' + UC + r'）放入一鍋 1.5 kg、70 °C 的熱水中翻熱。忽略鍋和膠袋吸收的能量。' + CWZ,
    r'A 0.40 kg chilled soup pack (specific heat capacity = 3800 ' + UC + r') at 4 °C is put into a pot of 1.5 kg of hot water at 70 °C to warm it up. Ignore the energy absorbed by the pot and the plastic bag.' + CWE,
    [P(3, 4, r'假設沒有熱散失，求湯包最後的溫度。', r'Assuming no heat loss, find the final temperature of the soup pack.',
       r'$0.40\times3800\times(T-4) = 1.5\times4200\times(70-T)$ (1M+1M)；$T = %s$ °C (1A)' % g(_T),
       r'$0.40\times3800\times(T-4) = 1.5\times4200\times(70-T)$ (1M+1M); $T = %s$ °C (1A)' % g(_T), '2M+1A'),
     P(2, 3, r'實際的溫度比 (a) 的答案低。提出兩個原因。', r'The actual temperature is lower than the answer in (a). Suggest two reasons.',
       r'任何兩項：鍋吸收能量；熱水向空氣散失能量（例如蒸發）；膠袋吸收能量；未達到熱平衡便量度。(1+1)',
       r'Any two: the pot absorbs energy; the hot water loses energy to the air (e.g. evaporation); the bag absorbs energy; the reading is taken before equilibrium. (1+1)', '1+1')]))

# ---- SQ13 易：鋼珠放入水（圖）
_T = mixT((0.050 * 450, 90), (0.50 * CW, 20))
Q.append(sq(1,
    r'圖中，把一顆 0.050 kg、90 °C 的鋼珠放入發泡膠杯內 0.50 kg、20 °C 的水中。（鋼的比熱容量 = 450 ' + UC + '）' + CWZ,
    r'In the figure, a 0.050 kg steel ball at 90 °C is put into 0.50 kg of water at 20 °C in a polystyrene cup. (Specific heat capacity of steel = 450 ' + UC + ')' + CWE,
    [P(1, 2, r'能量向哪個方向轉移？', r'In which direction is energy transferred?',
       r'由鋼珠轉移到水。(1)', r'From the steel ball to the water. (1)', '1'),
     P(1, 2, r'「熱平衡」是甚麼意思？', r'What is meant by "thermal equilibrium"?',
       r'兩者溫度相同，之間沒有淨能量轉移。(1)', r'The two bodies are at the same temperature and there is no net energy transfer between them. (1)', '1'),
     P(2, 3, r'假設沒有熱散失，計算最終溫度。', r'Assuming no heat loss, calculate the final temperature.',
       r'$0.050\times450\times(90-T) = 0.50\times4200\times(T-20)$ (1M)；$T = %s$ °C (1A)' % g(_T),
       r'$0.050\times450\times(90-T) = 0.50\times4200\times(T-20)$ (1M); $T = %s$ °C (1A)' % g(_T), '1M+1A'),
     P(2, 3, r'解釋為甚麼最終溫度十分接近水的初溫。', r'Explain why the final temperature is very close to the initial temperature of the water.',
       r'水的熱容量（$mc = 2100$ ' + UH + r'）遠大於鋼珠的熱容量（22.5 ' + UH + r'）。(1) 同樣的能量只令水溫度改變很少。(1)',
       r'The heat capacity of the water ($mc = 2100$ ' + UH + r') is much larger than that of the ball (22.5 ' + UH + r'). (1) The same energy changes the water temperature only slightly. (1)', '1+1')],
    fig_zh=fig_cup('zh', block='鋼珠', lid=False, ball=True), fig_en=fig_cup('en', block='steel ball', lid=False, ball=True)))

# ---- SQ14 中：描述混合法實驗（圖）
Q.append(sq(2,
    r'一名學生要用圖中的裝置，以混合法量度一種金屬的比熱容量。',
    r'A student uses the set-up in the figure to measure the specific heat capacity of a metal by the method of mixtures.',
    [P(2, 3, r'列出需要量度的物理量。', r'List the quantities that must be measured.',
       r'金屬塊的質量及水的質量 (1)；水的初溫、金屬的初溫（沸水溫度）及最高（最終）溫度 (1)',
       r'Mass of the metal block and mass of water (1); initial temperature of the water, initial temperature of the metal (boiling water) and the highest (final) temperature (1)', '1+1'),
     P(3, 5, r'描述實驗步驟。', r'Describe the experimental procedure.',
       r'把金屬塊放在沸水中數分鐘，使它達 100 °C (1)；量度杯中冷水的初溫，然後迅速把金屬塊轉移到杯中並蓋上蓋 (1)；攪拌，記錄最高溫度 (1)',
       r'Leave the block in boiling water for a few minutes so that it reaches 100 °C (1); measure the initial temperature of the cold water, then quickly transfer the block into the cup and put on the lid (1); stir and record the highest temperature (1)', '1+1+1'),
     P(2, 3, r'寫出兩項減少誤差的措施。', r'State two precautions to reduce errors.',
       r'任何兩項：用發泡膠杯並加蓋；迅速轉移；把金屬塊上的熱水抖掉；不停攪拌；讀數時視線與液柱頂部成水平。(1+1)',
       r'Any two: use a polystyrene cup with a lid; transfer quickly; shake off hot water clinging to the block; stir continuously; read the thermometer at eye level. (1+1)', '1+1')],
    fig_zh=fig_method('zh'), fig_en=fig_method('en')))

# ---- SQ15 難：先後放入兩杯水
_C = 0.60 * 450; _W = 0.30 * CW
_T1 = mixT((_C, 90), (_W, 15)); _T2 = mixT((_C, _T1), (_W, 15))
_Eseq = _W * (_T1 - 15) + _W * (_T2 - 15)
_Tone = mixT((_C, 90), (2 * _W, 15)); _Eone = 2 * _W * (_Tone - 15)
Q.append(sq(3,
    r'一塊 0.60 kg、90 °C 的鐵放入杯 A 內 0.30 kg、15 °C 的水中。達到熱平衡後，立即把鐵轉移到杯 B 內另外 0.30 kg、15 °C 的水中。假設沒有熱散失。（鐵的比熱容量 = 450 ' + UC + '）' + CWZ,
    r'A 0.60 kg iron block at 90 °C is put into 0.30 kg of water at 15 °C in cup A. After thermal equilibrium, the block is immediately transferred into another 0.30 kg of water at 15 °C in cup B. Assume no heat loss. (Specific heat capacity of iron = 450 ' + UC + ')' + CWE,
    [P(2, 3, r'求杯 A 的最終溫度 $T_A$。', r'Find the final temperature $T_A$ in cup A.',
       r'$270(90-T_A) = 1260(T_A-15)$ (1M)；$T_A = %s$ °C (1A)' % g(_T1), r'$270(90-T_A) = 1260(T_A-15)$ (1M); $T_A = %s$ °C (1A)' % g(_T1), '1M+1A'),
     P(2, 3, r'求杯 B 的最終溫度 $T_B$。', r'Find the final temperature $T_B$ in cup B.',
       r'$270(%s-T_B) = 1260(T_B-15)$ (1M)；$T_B = %s$ °C (1A)' % (g(_T1), g(_T2)), r'$270(%s-T_B) = 1260(T_B-15)$ (1M); $T_B = %s$ °C (1A)' % (g(_T1), g(_T2)), '1M+1A'),
     P(3, 4, r'若把鐵一次過放入 0.60 kg、15 °C 的水中，水共吸收的能量會比 (a)、(b) 兩杯水吸收的總能量多還是少？計算並解釋。',
       r'If the block were put into 0.60 kg of water at 15 °C in one go, would the water absorb more or less energy in total than the two cups in (a) and (b)? Calculate and explain.',
       r'一次過：$T = %s$ °C，水吸收 $%s$ J (1)；分兩杯：$%s$ J (1)。一次過較少，因為鐵最後停在較高溫度（%s °C 比 %s °C 高），放出的能量較少。(1)' % (g(_Tone), sci(_Eone), sci(_Eseq), g(_Tone), g(_T2)),
       r'In one go: $T = %s$ °C, energy absorbed $= %s$ J (1); in two cups: $%s$ J (1). One go gives less, because the iron ends at a higher temperature (%s °C vs %s °C) and so gives out less energy. (1)' % (g(_Tone), sci(_Eone), sci(_Eseq), g(_Tone), g(_T2)), '1+1+1')]))

# ---- SQ16 中：鋁與銅（表）
_TA = mixT((0.2 * 900, 100), (0.3 * CW, 20)); _TB = mixT((0.2 * 385, 100), (0.3 * CW, 20))
Q.append(sq(2,
    r'兩塊質量同為 0.20 kg 的金屬塊 A 和 B 在沸水（100 °C）中加熱，然後分別放入兩個相同的發泡膠杯中，每杯有 0.30 kg、20 °C 的水。資料如下表。假設沒有熱散失。' + CWZ,
    r'Two metal blocks A and B, each of mass 0.20 kg, are heated in boiling water (100 °C) and then put separately into two identical polystyrene cups, each containing 0.30 kg of water at 20 °C. Data are given in the table. Assume no heat loss.' + CWE,
    [P(2, 3, r'不用計算，預測哪一杯的最終溫度較高，並解釋。', r'Without calculation, predict which cup reaches the higher final temperature, and explain.',
       r'放 A 的杯。(1) A 的比熱容量較大，同質量、同溫度下降時放出較多能量。(1)', r'The cup with A. (1) A has the larger specific heat capacity, so for the same mass and temperature fall it gives out more energy. (1)', '1+1'),
     P(2, 3, r'計算放 A 的杯的最終溫度。', r'Calculate the final temperature of the cup with A.',
       r'$0.20\times900\times(100-T) = 0.30\times4200\times(T-20)$ (1M)；$T = %s$ °C (1A)' % g(_TA),
       r'$0.20\times900\times(100-T) = 0.30\times4200\times(T-20)$ (1M); $T = %s$ °C (1A)' % g(_TA), '1M+1A'),
     P(1, 2, r'計算放 B 的杯的最終溫度。', r'Calculate the final temperature of the cup with B.',
       r'$0.20\times385\times(100-T) = 0.30\times4200\times(T-20)$，$T = %s$ °C (1)' % g(_TB),
       r'$0.20\times385\times(100-T) = 0.30\times4200\times(T-20)$, $T = %s$ °C (1)' % g(_TB), '1')],
    zh_after=tab([['金屬塊', r'物料', r'比熱容量 / ' + UC], ['A', '鋁', '900'], ['B', '銅', '385']], '|c|c|c|'),
    en_after=tab([['block', 'material', r'specific heat capacity / ' + UC], ['A', 'aluminium', '900'], ['B', 'copper', '385']], '|c|c|c|')))

# ---- SQ17 易：表中兩份水
_T = mixT((0.24, 66), (0.36, 21))
_E = 0.36 * CW * (_T - 21)
Q.append(sq(1,
    r'把下表中的兩份水在發泡膠杯中混合。假設沒有熱散失。' + CWZ,
    r'The two portions of water in the table are mixed in a polystyrene cup. Assume no heat loss.' + CWE,
    [P(2, 3, r'計算混合後的溫度。', r'Calculate the final temperature.',
       r'$0.24(66-T) = 0.36(T-21)$ (1M)；$T = %s$ °C (1A)' % d(_T), r'$0.24(66-T) = 0.36(T-21)$ (1M); $T = %s$ °C (1A)' % d(_T), '1M+1A'),
     P(2, 3, r'計算冷水吸收的能量。', r'Calculate the energy absorbed by the cold water.',
       r'$Q = 0.36\times4200\times(%s-21)$ (1M) $= %s$ J (1A)' % (d(_T), sci(_E)), r'$Q = 0.36\times4200\times(%s-21)$ (1M) $= %s$ J (1A)' % (d(_T), sci(_E)), '1M+1A'),
     P(1, 2, r'若兩份水的質量都加倍（溫度不變），混合後的溫度會怎樣？', r'If both masses are doubled (same temperatures), what happens to the final temperature?',
       r'不變（仍為 %s °C），因為質量之比不變。(1)' % d(_T), r'It is unchanged (still %s °C) since the ratio of masses is the same. (1)' % d(_T), '1')],
    zh_after=tab([['', '質量 / kg', '溫度 / °C'], ['熱水', '0.24', '66'], ['冷水', '0.36', '21']], '|l|c|c|'),
    en_after=tab([['', 'mass / kg', 'temperature / °C'], ['hot water', '0.24', '66'], ['cold water', '0.36', '21']], '|l|c|c|')))

# ---- SQ18 中：油浴淬火
_Coil = 20 * 2000 + 8000
_T = mixT((1.2 * 450, 850), (_Coil, 30))
Q.append(sq(2,
    r'工廠把一件 1.2 kg、850 °C 的鋼製零件放入一個鋼油槽內冷卻。油槽內有 20 kg、30 °C 的油（比熱容量 = 2000 ' + UC + r'），油槽本身的熱容量為 8000 ' + UH + r'，初溫亦為 30 °C。（鋼的比熱容量 = 450 ' + UC + '）假設沒有熱散失到周圍。',
    r'In a factory, a 1.2 kg steel part at 850 °C is cooled in a steel oil tank. The tank contains 20 kg of oil (specific heat capacity = 2000 ' + UC + r') at 30 °C, and the tank itself has a heat capacity of 8000 ' + UH + r', also at 30 °C. (Specific heat capacity of steel = 450 ' + UC + ') Assume no heat loss to the surroundings.',
    [P(1, 2, r'求油和油槽的總熱容量。', r'Find the total heat capacity of the oil and the tank.',
       r'$20\times2000 + 8000 = %d$ %s (1)' % (_Coil, UH), r'$20\times2000 + 8000 = %d$ %s (1)' % (_Coil, UH), '1'),
     P(3, 4, r'計算最終溫度。', r'Calculate the final temperature.',
       r'$1.2\times450\times(850-T) = %d(T-30)$ (1M+1M)；$T = %s$ °C (1A)' % (_Coil, g(_T)),
       r'$1.2\times450\times(850-T) = %d(T-30)$ (1M+1M); $T = %s$ °C (1A)' % (_Coil, g(_T)), '2M+1A'),
     P(1, 2, r'為甚麼零件放入後要攪動油？', r'Why should the oil be stirred after the part is put in?',
       r'使能量均勻分佈，零件四周的油不會局部過熱，全槽溫度一致。(1)', r'To spread the energy evenly so that the oil near the part does not overheat locally and the whole tank is at one temperature. (1)', '1')]))

# ---- SQ19 難：熱散失百分比（表）
_Tp = mixT((0.30, 85), (0.50, 15))
_El = 0.30 * CW * (85 - 39.5); _Eg = 0.50 * CW * (39.5 - 15)
Q.append(sq(3,
    r'一名學生把 0.30 kg、85 °C 的熱水倒入發泡膠杯內 0.50 kg、15 °C 的冷水中，量得的最高溫度為 39.5 °C。' + CWZ,
    r'A student pours 0.30 kg of hot water at 85 °C into 0.50 kg of cold water at 15 °C in a polystyrene cup. The highest temperature measured is 39.5 °C.' + CWE,
    [P(2, 3, r'假設沒有熱散失，預測最終溫度。', r'Assuming no heat loss, predict the final temperature.',
       r'$0.30(85-T) = 0.50(T-15)$ (1M)；$T = %s$ °C (1A)' % g(_Tp), r'$0.30(85-T) = 0.50(T-15)$ (1M); $T = %s$ °C (1A)' % g(_Tp), '1M+1A'),
     P(2, 3, r'利用量得的溫度，計算熱水放出的能量和冷水吸收的能量。', r'Using the measured temperature, calculate the energy given out by the hot water and the energy absorbed by the cold water.',
       r'放出：$0.30\times4200\times45.5 = %s$ J (1)；吸收：$0.50\times4200\times24.5 = %s$ J (1)' % (sci(_El), sci(_Eg)),
       r'Given out: $0.30\times4200\times45.5 = %s$ J (1); absorbed: $0.50\times4200\times24.5 = %s$ J (1)' % (sci(_El), sci(_Eg)), '1+1'),
     P(1, 2, r'熱水放出的能量中，百分之幾散失了？', r'What percentage of the energy given out by the hot water is lost?',
       r'$\dfrac{%d-%d}{%d}\times100\%% = %s\%%$ (1)' % (_El, _Eg, _El, g((_El - _Eg) / _El * 100)), r'$\dfrac{%d-%d}{%d}\times100\%% = %s\%%$ (1)' % (_El, _Eg, _El, g((_El - _Eg) / _El * 100)), '1'),
     P(2, 3, r'提出兩個減少熱散失的方法。', r'Suggest two ways to reduce the heat loss.',
       r'任何兩項：加蓋；把兩個杯疊起或用隔熱物料包裹；迅速倒水並攪拌；令冷水初溫低於室溫而末溫高於室溫的幅度相若。(1+1)',
       r'Any two: use a lid; use two nested cups or wrap with insulation; pour quickly and stir; start the cold water as far below room temperature as the final temperature will be above it. (1+1)', '1+1')]))

# ---- SQ20 中：石頭的熱容量
_Cs = 0.60 * CW * 6 / 74
_T = mixT((_Cs, 100), (1.0 * CW, 20))
Q.append(sq(2,
    r'一塊石頭在沸水中加熱至 100 °C，然後放入 0.60 kg、20 °C 的水中，最終溫度為 26 °C。假設沒有熱散失。' + CWZ,
    r'A stone is heated in boiling water to 100 °C and then put into 0.60 kg of water at 20 °C. The final temperature is 26 °C. Assume no heat loss.' + CWE,
    [P(2, 3, r'求石頭的熱容量。', r'Find the heat capacity of the stone.',
       r'$C(100-26) = 0.60\times4200\times(26-20)$ (1M)；$C = %s$ %s (1A)' % (g(_Cs), UH),
       r'$C(100-26) = 0.60\times4200\times(26-20)$ (1M); $C = %s$ %s (1A)' % (g(_Cs), UH), '1M+1A'),
     P(2, 3, r'把石頭再加熱至 100 °C，放入 1.0 kg、20 °C 的水中。求最終溫度。', r'The stone is heated to 100 °C again and put into 1.0 kg of water at 20 °C. Find the final temperature.',
       r'$%s(100-T) = 1.0\times4200\times(T-20)$ (1M)；$T = %s$ °C (1A)' % (g(_Cs), g(_T)),
       r'$%s(100-T) = 1.0\times4200\times(T-20)$ (1M); $T = %s$ °C (1A)' % (g(_Cs), g(_T)), '1M+1A'),
     P(1, 2, r'為甚麼這裏求的是石頭的熱容量，而不是比熱容量？', r'Why is the heat capacity of the stone found here instead of its specific heat capacity?',
       r'題目沒有提供石頭的質量；$C = mc$，不知道 $m$ 便不能求 $c$。(1)', r'The mass of the stone is not given; since $C = mc$, $c$ cannot be found without $m$. (1)', '1')]))

# ---- SQ21 易：鍋湯放在水槽中冷卻
_T = mixT((2.5 * 4000, 90), (8.0 * CW, 18))
Q.append(sq(1,
    r'一鍋 2.5 kg、90 °C 的湯（比熱容量 = 4000 ' + UC + r'）連鍋放入盛有 8.0 kg、18 °C 冷水的水槽中冷卻。忽略鍋吸收的能量，並假設沒有熱散失到周圍。' + CWZ,
    r'A pot of 2.5 kg of soup (specific heat capacity = 4000 ' + UC + r') at 90 °C is placed in a sink containing 8.0 kg of cold water at 18 °C. Ignore the energy absorbed by the pot and assume no heat loss to the surroundings.' + CWE,
    [P(3, 4, r'求湯和水最後的溫度。', r'Find the final temperature of the soup and the water.',
       r'$2.5\times4000\times(90-T) = 8.0\times4200\times(T-18)$ (1M+1M)；$T = %s$ °C (1A)' % g(_T),
       r'$2.5\times4000\times(90-T) = 8.0\times4200\times(T-18)$ (1M+1M); $T = %s$ °C (1A)' % g(_T), '2M+1A'),
     P(1, 2, r'提出一個方法，令湯冷卻到更低的溫度。', r'Suggest one way to cool the soup to a lower temperature.',
       r'用較多冷水／中途換冷水／用溫度較低的水。(1)', r'Use more cold water / replace the water with fresh cold water / use colder water. (1)', '1')]))

# ---- SQ22 中：水族箱加熱水
_m = 40 * 6 / 36
Q.append(sq(2,
    r'一個水族箱內有 40 kg、18 °C 的水。飼主要加入 60 °C 的熱水，令水溫升至 24 °C。忽略水族箱吸收的能量，並假設沒有熱散失。',
    r'An aquarium contains 40 kg of water at 18 °C. The owner adds hot water at 60 °C to raise the water temperature to 24 °C. Ignore the energy absorbed by the tank and assume no heat loss.',
    [P(2, 3, r'求所需熱水的質量。', r'Find the mass of hot water needed.',
       r'$m(60-24) = 40(24-18)$ (1M)；$m = %s$ kg (1A)' % g(_m), r'$m(60-24) = 40(24-18)$ (1M); $m = %s$ kg (1A)' % g(_m), '1M+1A'),
     P(2, 3, r'為甚麼熱水要慢慢加入，並同時攪動箱內的水？', r'Why should the hot water be added slowly while the tank water is stirred?',
       r'避免局部水溫過高傷害魚 (1)；令能量均勻分佈，整箱水溫度一致 (1)', r'To avoid a local region of very hot water that harms the fish (1); to spread the energy so that the whole tank is at one temperature (1)', '1+1'),
     P(1, 2, r'實際需要的熱水會比 (a) 的答案多還是少？', r'Will the actual mass of hot water needed be more or less than the answer in (a)?',
       r'較多，因為水族箱吸收能量／有熱散失。(1)', r'More, because the tank absorbs energy / there is heat loss. (1)', '1')]))

# ---- SQ23 中：混合後的溫度–時間線圖（有冷卻）
_cm = 0.40 * CW * 9 / (0.25 * 69)
_pts0 = [(0, 22), (1, 22)]
_pts = [(1, 22), (1.25, 25.6), (1.5, 28.2), (1.75, 29.8), (2.0, 30.6), (2.5, 31.0), (3, 30.9), (4, 30.6), (5, 30.3), (6, 30.0), (7, 29.7), (8, 29.4)]


def _g23(L):
    b = fig_graph(L, [(_pts0, '', (0, 0), 'above', False), (_pts, '', (0, 0), 'above', True)], 8, 20, 34, 0.5, 1, M[L]['time'], M[L]['temp'], cell=0.4, xlab_every=2, ylab_every=2)
    return b


Q.append(sq(2,
    r'一名學生把一塊 0.25 kg、100 °C 的金屬在 $t$ = 1.0 min 時放入發泡膠杯內 0.40 kg、22 °C 的水中，並記錄水溫，所得線圖如下。' + CWZ,
    r'A student puts a 0.25 kg metal block at 100 °C into 0.40 kg of water at 22 °C in a polystyrene cup at $t$ = 1.0 min and records the water temperature. The graph obtained is shown.' + CWE,
    [P(1, 2, r'由線圖讀出水的最高溫度。', r'Read the highest water temperature from the graph.', r'31 °C (1)', r'31 °C (1)', '1'),
     P(2, 3, r'利用最高溫度，求金屬的比熱容量。', r'Using the highest temperature, find the specific heat capacity of the metal.',
       r'$0.25\,c\,(100-31) = 0.40\times4200\times(31-22)$ (1M)；$c = %s$ %s (1A)' % (g(_cm), UC),
       r'$0.25\,c\,(100-31) = 0.40\times4200\times(31-22)$ (1M); $c = %s$ %s (1A)' % (g(_cm), UC), '1M+1A'),
     P(2, 3, r'線圖在 $t$ = 2.5 min 後慢慢下降。這表示 (b) 的答案比真實值大還是小？解釋你的答案。',
       r'The graph falls slowly after $t$ = 2.5 min. Does this mean the answer in (b) is larger or smaller than the true value? Explain your answer.',
       r'偏小。(1) 水在升溫期間已向周圍散失能量，最高溫度比沒有熱散失時低，令計算所得的 $c$ 偏小。(1)',
       r'Smaller. (1) The water was already losing energy to the surroundings while warming up, so the highest temperature is lower than without heat loss, making the calculated $c$ too small. (1)', '1+1')],
    fig_zh=_g23('zh'), fig_en=_g23('en')))

# ---- SQ24 難：銅鍋 + 熱水 + 冷水
_Cp = 0.80 * 385
_T = mixT((_Cp, 90), (1.0 * CW, 90), (0.5 * CW, 15))
_T0 = mixT((1.0, 90), (0.5, 15))
_m = (_Cp + 1.0 * CW) * 40 / (CW * 35)
Q.append(sq(3,
    r'一個 0.80 kg 的銅鍋盛有 1.0 kg 的水，鍋和水的溫度均為 90 °C。把 0.50 kg、15 °C 的冷水倒入鍋中。（銅的比熱容量 = 385 ' + UC + '）假設沒有熱散失到周圍。' + CWZ,
    r'A copper pot of mass 0.80 kg contains 1.0 kg of water; both are at 90 °C. 0.50 kg of cold water at 15 °C is poured into the pot. (Specific heat capacity of copper = 385 ' + UC + ') Assume no heat loss to the surroundings.' + CWE,
    [P(3, 4, r'計算最終溫度。', r'Calculate the final temperature.',
       r'$(0.80\times385 + 1.0\times4200)(90-T) = 0.50\times4200\times(T-15)$ (1M+1M)；$T = %s$ °C (1A)' % g(_T),
       r'$(0.80\times385 + 1.0\times4200)(90-T) = 0.50\times4200\times(T-15)$ (1M+1M); $T = %s$ °C (1A)' % g(_T), '2M+1A'),
     P(2, 3, r'若忽略銅鍋，所得的最終溫度是多少？解釋為甚麼這個值較低。', r'What would the final temperature be if the pot were ignored? Explain why this value is lower.',
       r'$T = \dfrac{1.0\times90+0.50\times15}{1.5} = %s$ °C (1)。熱的銅鍋也會放出能量給冷水，忽略它便少計了能量。(1)' % d(_T0),
       r'$T = \dfrac{1.0\times90+0.50\times15}{1.5} = %s$ °C (1). The hot pot also gives energy to the cold water; ignoring it leaves out that energy. (1)' % d(_T0), '1+1'),
     P(2, 3, r'要令最終溫度為 50 °C，原本應加入多少 15 °C 的冷水？', r'What mass of cold water at 15 °C should have been added to give a final temperature of 50 °C?',
       r'$%d\times(90-50) = m\times4200\times(50-15)$ (1M)；$m = %s$ kg (1A)' % (_Cp + CW, g(_m)),
       r'$%d\times(90-50) = m\times4200\times(50-15)$ (1M); $m = %s$ kg (1A)' % (_Cp + CW, g(_m)), '1M+1A')]))

# ---- SQ25 易：鋁塊放入水（圖）
_El = 0.40 * 900 * (95 - 27.2); _Eg = 0.80 * CW * (27.2 - 20)
Q.append(sq(1,
    r'圖中，一塊 0.40 kg、95 °C 的鋁塊放入發泡膠杯內 0.80 kg、20.0 °C 的水中，攪拌後最高溫度為 27.2 °C。（鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
    r'In the figure, a 0.40 kg aluminium block at 95 °C is put into 0.80 kg of water at 20.0 °C in a polystyrene cup. After stirring, the highest temperature is 27.2 °C. (Specific heat capacity of aluminium = 900 ' + UC + ')' + CWE,
    [P(2, 3, r'計算鋁塊放出的能量。', r'Calculate the energy given out by the aluminium block.',
       r'$Q = 0.40\times900\times(95-27.2)$ (1M) $= %s$ J (1A)' % sci(_El), r'$Q = 0.40\times900\times(95-27.2)$ (1M) $= %s$ J (1A)' % sci(_El), '1M+1A'),
     P(2, 3, r'計算水吸收的能量。', r'Calculate the energy absorbed by the water.',
       r'$Q = 0.80\times4200\times(27.2-20.0)$ (1M) $= %s$ J (1A)' % sci(_Eg), r'$Q = 0.80\times4200\times(27.2-20.0)$ (1M) $= %s$ J (1A)' % sci(_Eg), '1M+1A'),
     P(1, 2, r'比較 (a) 和 (b) 的答案，並解釋兩者的差異。', r'Compare the answers in (a) and (b) and explain the difference.',
       r'水吸收的能量較少，因為有部分能量散失到周圍（或被杯／溫度計吸收）。(1)', r'The water absorbs less, because some energy is lost to the surroundings (or absorbed by the cup / thermometer). (1)', '1')],
    fig_zh=fig_cup('zh', block='鋁塊'), fig_en=fig_cup('en', block='aluminium block')))

# ---- SQ26 中：鋼杯 vs 發泡膠杯（圖）
_T = mixT((0.2 * CW, 80), (0.2 * CW, 20), (0.15 * 460, 20))
Q.append(sq(2,
    r'圖中的鋼杯（質量 0.15 kg）盛有 0.20 kg、20 °C 的水，杯亦為 20 °C。把 0.20 kg、80 °C 的熱水倒入杯中。假設沒有熱散失到周圍。（鋼的比熱容量 = 460 ' + UC + '）' + CWZ,
    r'The steel cup in the figure (mass 0.15 kg) contains 0.20 kg of water at 20 °C; the cup is also at 20 °C. 0.20 kg of hot water at 80 °C is poured in. Assume no heat loss to the surroundings. (Specific heat capacity of steel = 460 ' + UC + ')' + CWE,
    [P(1, 2, r'若改用發泡膠杯（熱容量可忽略），最終溫度是多少？', r'If a polystyrene cup (negligible heat capacity) were used, what would the final temperature be?',
       r'50 °C (1)', r'50 °C (1)', '1'),
     P(3, 4, r'計算用鋼杯時的最終溫度。', r'Calculate the final temperature with the steel cup.',
       r'$0.20\times4200\times(80-T) = (0.20\times4200 + 0.15\times460)(T-20)$ (1M+1M)；$T = %s$ °C (1A)' % g(_T),
       r'$0.20\times4200\times(80-T) = (0.20\times4200 + 0.15\times460)(T-20)$ (1M+1M); $T = %s$ °C (1A)' % g(_T), '2M+1A'),
     P(1, 2, r'混合實驗中，為甚麼通常用發泡膠杯而不用鋼杯？', r'Why is a polystyrene cup usually used instead of a steel cup in mixing experiments?',
       r'發泡膠是不良導熱體而且熱容量很小，吸收及散失的能量都很少。(1)', r'Polystyrene is a poor conductor with a very small heat capacity, so it absorbs and loses very little energy. (1)', '1')],
    fig_zh=fig_cup('zh', cup='steel', lid=False), fig_en=fig_cup('en', cup='steel', lid=False)))

# ---- SQ27 中：用熱水量度液體 X 的比熱容量（圖）
_E = 0.15 * CW * 29
_cX = _E / (0.30 * 23)
Q.append(sq(2,
    r'圖中，發泡膠杯內有 0.30 kg、18 °C 的液體 X。把 0.15 kg、70 °C 的熱水倒入杯中並攪拌，最終溫度為 41 °C（X 與水不起反應）。假設沒有熱散失。' + CWZ,
    r'In the figure, a polystyrene cup contains 0.30 kg of liquid X at 18 °C. 0.15 kg of hot water at 70 °C is poured in and stirred; the final temperature is 41 °C (X does not react with water). Assume no heat loss.' + CWE,
    [P(2, 3, r'計算熱水放出的能量。', r'Calculate the energy given out by the hot water.',
       r'$Q = 0.15\times4200\times(70-41)$ (1M) $= %s$ J (1A)' % sci(_E), r'$Q = 0.15\times4200\times(70-41)$ (1M) $= %s$ J (1A)' % sci(_E), '1M+1A'),
     P(2, 3, r'求 X 的比熱容量。', r'Find the specific heat capacity of X.',
       r'$0.30\,c_X(41-18) = %d$ (1M)；$c_X = %s$ %s (1A)' % (_E, g(_cX), UC), r'$0.30\,c_X(41-18) = %d$ (1M); $c_X = %s$ %s (1A)' % (_E, g(_cX), UC), '1M+1A'),
     P(1, 2, r'為甚麼讀取最終溫度前要攪拌？', r'Why should the mixture be stirred before the final temperature is read?',
       r'使混合物各處溫度一致，溫度計讀數代表整體溫度。(1)', r'So that the mixture is at a uniform temperature and the reading represents the whole mixture. (1)', '1')],
    fig_zh=fig_cup('zh', liquid='液體 X + 水'), fig_en=fig_cup('en', liquid='liquid X + water')))

# ---- SQ28 難：兩次實驗求比熱容量及爐溫
_c = 0.5 * CW * 3 / (0.2 * 77)
_T = 41 + 0.5 * CW * 21 / (0.2 * _c)
Q.append(sq(3,
    r'一名學生用同一塊 0.20 kg 的金屬做兩次實驗，每次都放入發泡膠杯內 0.50 kg、20 °C 的水中。假設沒有熱散失。' + CWZ + r'\par 實驗一：金屬由沸水（100 °C）取出，最終溫度為 23.0 °C。\par 實驗二：金屬由焗爐取出，最終溫度為 41.0 °C。',
    r'A student does two experiments with the same 0.20 kg metal block, each time putting it into 0.50 kg of water at 20 °C in a polystyrene cup. Assume no heat loss.' + CWE + r'\par Experiment 1: the block is taken from boiling water (100 °C); the final temperature is 23.0 °C.\par Experiment 2: the block is taken from an oven; the final temperature is 41.0 °C.',
    [P(2, 3, r'由實驗一求金屬的比熱容量。', r'From Experiment 1, find the specific heat capacity of the metal.',
       r'$0.20\,c\,(100-23.0) = 0.50\times4200\times3.0$ (1M)；$c = %s$ %s (1A)' % (g(_c), UC), r'$0.20\,c\,(100-23.0) = 0.50\times4200\times3.0$ (1M); $c = %s$ %s (1A)' % (g(_c), UC), '1M+1A'),
     P(3, 4, r'由實驗二求焗爐的溫度。', r'From Experiment 2, find the temperature of the oven.',
       r'水吸收 $0.50\times4200\times21.0 = 44\,100$ J (1M)；$0.20\times%s\times(T-41.0) = 44\,100$ (1M)；$T = %s$ °C (1A)' % (g(_c), g(_T)),
       r'Water absorbs $0.50\times4200\times21.0 = 44\,100$ J (1M); $0.20\times%s\times(T-41.0) = 44\,100$ (1M); $T = %s$ °C (1A)' % (g(_c), g(_T)), '2M+1A'),
     P(1, 2, r'寫出 (b) 的計算中所作的一個假設（除沒有熱散失外）。', r'State one assumption made in the calculation in (b) (other than no heat loss).',
       r'金屬的比熱容量在高溫時不變（或金屬取出時與焗爐溫度相同）。(1)', r'The specific heat capacity of the metal does not change at high temperatures (or the block is at the oven temperature when taken out). (1)', '1')]))

# ---- SQ29 易：基本混合
Q.append(sq(1,
    r'杯中有 0.60 kg、25 °C 的水。把 0.20 kg、85 °C 的熱水倒入杯中。忽略杯吸收的能量，並假設沒有熱散失。',
    r'A cup contains 0.60 kg of water at 25 °C. 0.20 kg of hot water at 85 °C is poured in. Ignore the energy absorbed by the cup and assume no heat loss.',
    [P(1, 2, r'哪一份水放出能量？', r'Which portion of water gives out energy?', r'85 °C 的熱水。(1)', r'The hot water at 85 °C. (1)', '1'),
     P(1, 2, r'設最終溫度為 $T$，寫出能量守恆的方程。', r'Let the final temperature be $T$. Write an equation for conservation of energy.',
       r'$0.20\times4200\times(85-T) = 0.60\times4200\times(T-25)$ (1)', r'$0.20\times4200\times(85-T) = 0.60\times4200\times(T-25)$ (1)', '1'),
     P(2, 3, r'求 $T$。', r'Find $T$.',
       r'$17 - 0.20T = 0.60T - 15$ (1M)；$T = %s$ °C (1A)' % d(mixT((0.2, 85), (0.6, 25))), r'$17 - 0.20T = 0.60T - 15$ (1M); $T = %s$ °C (1A)' % d(mixT((0.2, 85), (0.6, 25))), '1M+1A')]))

# ---- SQ30 中：混合閥（圖）
_r = 23 / 22
_fh = 8.0 * 23 / 45


def _f30(L):
    if L == 'zh':
        return fig_valve(L, '熱水 60 °C', '冷水 15 °C', r'溫水\\38 °C，8.0 kg/min')
    return fig_valve(L, 'hot water 60 °C', 'cold water 15 °C', r'warm water\\38 °C, 8.0 kg/min')


Q.append(sq(2,
    r'圖中的淋浴混合閥把 60 °C 的熱水與 15 °C 的冷水混合，每分鐘流出 8.0 kg、38 °C 的溫水。假設沒有熱散失。',
    r'The shower mixing valve in the figure mixes hot water at 60 °C with cold water at 15 °C and delivers 8.0 kg of warm water at 38 °C per minute. Assume no heat loss.',
    [P(2, 3, r'求每分鐘流入的熱水質量與冷水質量之比。', r'Find the ratio of the mass of hot water to the mass of cold water flowing in per minute.',
       r'$m_h(60-38) = m_c(38-15)$ (1M)；$m_h : m_c = 23 : 22$ (1A)', r'$m_h(60-38) = m_c(38-15)$ (1M); $m_h : m_c = 23 : 22$ (1A)', '1M+1A'),
     P(1, 2, r'求每分鐘流入的熱水質量。', r'Find the mass of hot water flowing in per minute.',
       r'$8.0\times\dfrac{23}{45} = %s$ kg (1)' % g(_fh), r'$8.0\times\dfrac{23}{45} = %s$ kg (1)' % g(_fh), '1'),
     P(2, 3, r'若熱水供應的溫度降至 55 °C，要保持 38 °C 及總流量不變，熱水的流量應增加還是減少？解釋你的答案。',
       r'If the hot water supply drops to 55 °C, should the flow of hot water be increased or decreased to keep 38 °C and the same total flow? Explain your answer.',
       r'增加。(1) 每 kg 熱水降至 38 °C 時放出的能量減少（$55-38 < 60-38$），要較多熱水才能提供冷水升溫所需的能量。(1)',
       r'Increased. (1) Each kg of hot water now gives out less energy in cooling to 38 °C ($55-38 < 60-38$), so more hot water is needed to supply the energy for warming the cold water. (1)', '1+1')],
    fig_zh=_f30('zh'), fig_en=_f30('en')))

# =====================================================================
# S 20
# =====================================================================


def _s(diff, marks, zh, en, az, ae, lines=3):
    Q.append(s(diff, marks, lines, zh, en, az, ae))


# S1 易
_T = mixT((0.45, 72), (0.15, 12))
_s(1, 2, r'把 0.45 kg、72 °C 的熱水與 0.15 kg、12 °C 的冷水混合。假設沒有熱散失，求混合後的溫度。',
   r'0.45 kg of hot water at 72 °C is mixed with 0.15 kg of cold water at 12 °C. Assuming no heat loss, find the final temperature.',
   r'$0.45(72-T) = 0.15(T-12)$ (1M)；$T = %s$ °C (1A)' % d(_T), r'$0.45(72-T) = 0.15(T-12)$ (1M); $T = %s$ °C (1A)' % d(_T))

# S2 易
_Q = 0.25 * CW * (37 - 16)
_s(1, 2, r'在混合實驗中，250 g 的冷水由 16 °C 升溫至 37 °C。求冷水吸收的能量。' + CWZ,
   r'In a mixing experiment, 250 g of cold water warms from 16 °C to 37 °C. Find the energy absorbed by the cold water.' + CWE,
   r'$Q = 0.25\times4200\times(37-16)$ (1M) $= %s$ J (1A)' % sci(_Q), r'$Q = 0.25\times4200\times(37-16)$ (1M) $= %s$ J (1A)' % sci(_Q))

# S3 易
_m = 0.5 * 35 / 50
_s(1, 2, r'要把 0.50 kg、95 °C 的熱水冷卻至 60 °C，需要加入多少 10 °C 的冷水？假設沒有熱散失。',
   r'What mass of cold water at 10 °C must be added to 0.50 kg of hot water at 95 °C to cool it to 60 °C? Assume no heat loss.',
   r'$0.50(95-60) = m(60-10)$ (1M)；$m = %s$ kg (1A)' % d(_m, 2), r'$0.50(95-60) = m(60-10)$ (1M); $m = %s$ kg (1A)' % d(_m, 2))

# S4 易
_Q = 0.80 * 460 * 85
_s(1, 2, r'把一塊 0.80 kg、120 °C 的鋼放入水中，鋼的溫度降至 35 °C。求鋼放出的能量。（鋼的比熱容量 = 460 ' + UC + '）',
   r'A 0.80 kg steel block at 120 °C is put into water and its temperature falls to 35 °C. Find the energy given out by the steel. (Specific heat capacity of steel = 460 ' + UC + ')',
   r'$Q = 0.80\times460\times(120-35)$ (1M) $= %s$ J (1A)' % sci(_Q), r'$Q = 0.80\times460\times(120-35)$ (1M) $= %s$ J (1A)' % sci(_Q))

# S5 易
_dT = 0.20 * 30 / 0.50
_s(1, 2, r'把 0.20 kg 的熱水與 0.50 kg 的冷水混合，熱水的溫度下降了 30 °C。假設沒有熱散失，冷水的溫度上升了多少？',
   r'0.20 kg of hot water is mixed with 0.50 kg of cold water. The temperature of the hot water falls by 30 °C. Assuming no heat loss, by how much does the temperature of the cold water rise?',
   r'$0.20\times30 = 0.50\,\Delta T$ (1M)；$\Delta T = %s$ °C (1A)' % d(_dT), r'$0.20\times30 = 0.50\,\Delta T$ (1M); $\Delta T = %s$ °C (1A)' % d(_dT))

# S6 易
_T = mixT((300, 80), (0.5 * CW, 20))
_s(1, 2, r'把一個熱容量為 300 ' + UH + r'、80 °C 的物體放入 0.50 kg、20 °C 的水中。假設沒有熱散失，求最終溫度。' + CWZ,
   r'An object of heat capacity 300 ' + UH + r' at 80 °C is put into 0.50 kg of water at 20 °C. Assuming no heat loss, find the final temperature.' + CWE,
   r'$300(80-T) = 0.50\times4200\times(T-20)$ (1M)；$T = %s$ °C (1A)' % d(_T), r'$300(80-T) = 0.50\times4200\times(T-20)$ (1M); $T = %s$ °C (1A)' % d(_T))

# S7 中
_c = 0.20 * CW * 6 / (0.15 * 73)
_s(2, 2, r'把一塊 150 g、100 °C 的金屬放入 200 g、21 °C 的水中，最終溫度為 27 °C。假設沒有熱散失，求金屬的比熱容量。' + CWZ,
   r'A 150 g metal block at 100 °C is put into 200 g of water at 21 °C. The final temperature is 27 °C. Assuming no heat loss, find the specific heat capacity of the metal.' + CWE,
   r'$0.15\,c\,(100-27) = 0.20\times4200\times(27-21)$ (1M)；$c = %s$ %s (1A)' % (g(_c), UC), r'$0.15\,c\,(100-27) = 0.20\times4200\times(27-21)$ (1M); $c = %s$ %s (1A)' % (g(_c), UC))

# S8 中
_T = mixT((0.30 * 2500, 65), (0.20 * CW, 20))
_s(2, 2, r'把 0.30 kg、65 °C 的液體（比熱容量 = 2500 ' + UC + r'）與 0.20 kg、20 °C 的水混合。假設沒有熱散失，求最終溫度。' + CWZ,
   r'0.30 kg of a liquid (specific heat capacity = 2500 ' + UC + r') at 65 °C is mixed with 0.20 kg of water at 20 °C. Assuming no heat loss, find the final temperature.' + CWE,
   r'$0.30\times2500\times(65-T) = 0.20\times4200\times(T-20)$ (1M)；$T = %s$ °C (1A)' % g(_T), r'$0.30\times2500\times(65-T) = 0.20\times4200\times(T-20)$ (1M); $T = %s$ °C (1A)' % g(_T))

# S9 中
_T = mixT((0.05 * 900, 22), (0.10 * CW, 22), (0.10 * CW, 70))
_s(2, 3, r'一個 0.050 kg 的鋁杯盛有 0.10 kg 的水，杯和水均為 22 °C。把 0.10 kg、70 °C 的熱水倒入杯中。假設沒有熱散失到周圍，求最終溫度。（鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
   r'An aluminium cup of mass 0.050 kg contains 0.10 kg of water, both at 22 °C. 0.10 kg of hot water at 70 °C is poured in. Assuming no heat loss to the surroundings, find the final temperature. (Specific heat capacity of aluminium = 900 ' + UC + ')' + CWE,
   r'$0.10\times4200\times(70-T) = (0.050\times900 + 0.10\times4200)(T-22)$ (1M+1M)；$T = %s$ °C (1A)' % g(_T),
   r'$0.10\times4200\times(70-T) = (0.050\times900 + 0.10\times4200)(T-22)$ (1M+1M); $T = %s$ °C (1A)' % g(_T), 4)

# S10 中
_T = mixT((0.060 * 3200, 95), (0.40 * CW, 15))
_s(2, 2, r'把一隻 0.060 kg、95 °C 的熟雞蛋（比熱容量 = 3200 ' + UC + r'）放入 0.40 kg、15 °C 的冷水中。假設沒有熱散失，求最終溫度。' + CWZ,
   r'A 0.060 kg boiled egg (specific heat capacity = 3200 ' + UC + r') at 95 °C is put into 0.40 kg of cold water at 15 °C. Assuming no heat loss, find the final temperature.' + CWE,
   r'$0.060\times3200\times(95-T) = 0.40\times4200\times(T-15)$ (1M)；$T = %s$ °C (1A)' % g(_T), r'$0.060\times3200\times(95-T) = 0.40\times4200\times(T-15)$ (1M); $T = %s$ °C (1A)' % g(_T))

# S11 中
_s(2, 2, r'把質量相同的液體 A（70 °C）與液體 B（10 °C）混合，最終溫度為 50 °C。假設沒有熱散失，求 A 與 B 的比熱容量之比。',
   r'Equal masses of liquid A (at 70 °C) and liquid B (at 10 °C) are mixed. The final temperature is 50 °C. Assuming no heat loss, find the ratio of the specific heat capacities of A and B.',
   r'$mc_A(70-50) = mc_B(50-10)$ (1M)；$c_A : c_B = 40 : 20 = 2 : 1$ (1A)', r'$mc_A(70-50) = mc_B(50-10)$ (1M); $c_A : c_B = 40 : 20 = 2 : 1$ (1A)')

# S12 中
_m = 30 * 15 / 35
_s(2, 2, r'浴缸內有 30 kg、20 °C 的水。要加入多少 70 °C 的熱水，才能令水溫升至 35 °C？忽略浴缸吸收的能量，並假設沒有熱散失。',
   r'A bathtub contains 30 kg of water at 20 °C. What mass of hot water at 70 °C must be added to raise the temperature to 35 °C? Ignore the energy absorbed by the tub and assume no heat loss.',
   r'$m(70-35) = 30(35-20)$ (1M)；$m = %s$ kg (1A)' % g(_m), r'$m(70-35) = 30(35-20)$ (1M); $m = %s$ kg (1A)' % g(_m))

# S13 中
_C = 0.2 * CW * 6 / 57
_s(2, 2, r'把 0.20 kg、85 °C 的熱水倒入一個 22 °C 的杯中，最終溫度為 79 °C。假設沒有熱散失到周圍，求杯的熱容量。' + CWZ,
   r'0.20 kg of hot water at 85 °C is poured into a cup at 22 °C. The final temperature is 79 °C. Assuming no heat loss to the surroundings, find the heat capacity of the cup.' + CWE,
   r'$C(79-22) = 0.20\times4200\times(85-79)$ (1M)；$C = %s$ %s (1A)' % (g(_C), UH), r'$C(79-22) = 0.20\times4200\times(85-79)$ (1M); $C = %s$ %s (1A)' % (g(_C), UH))

# S14 中
_T0 = 26 + 0.3 * CW * 6 / (0.2 * 385)
_s(2, 2, r'把一塊 0.20 kg 的熱銅放入 0.30 kg、20 °C 的水中，最終溫度為 26 °C。假設沒有熱散失，求銅的初溫。（銅的比熱容量 = 385 ' + UC + '）' + CWZ,
   r'A hot 0.20 kg copper block is put into 0.30 kg of water at 20 °C. The final temperature is 26 °C. Assuming no heat loss, find the initial temperature of the copper. (Specific heat capacity of copper = 385 ' + UC + ')' + CWE,
   r'$0.20\times385\times(T-26) = 0.30\times4200\times(26-20)$ (1M)；$T = %s$ °C (1A)' % g(_T0), r'$0.20\times385\times(T-26) = 0.30\times4200\times(26-20)$ (1M); $T = %s$ °C (1A)' % g(_T0))

# S15 中
_m = 2.0 * CW * 10 / (450 * 275)
_s(2, 2, r'要用一塊 300 °C 的鐵把 2.0 kg 的水由 15 °C 加熱至 25 °C，鐵的質量應是多少？假設沒有熱散失。（鐵的比熱容量 = 450 ' + UC + '）' + CWZ,
   r'An iron block at 300 °C is used to heat 2.0 kg of water from 15 °C to 25 °C. What should the mass of the iron be? Assume no heat loss. (Specific heat capacity of iron = 450 ' + UC + ')' + CWE,
   r'$m\times450\times(300-25) = 2.0\times4200\times(25-15)$ (1M)；$m = %s$ kg (1A)' % g(_m), r'$m\times450\times(300-25) = 2.0\times4200\times(25-15)$ (1M); $m = %s$ kg (1A)' % g(_m))

# S16 中
_dT = 0.60 * CW * 4.5 / (0.30 * 900)
_s(2, 2, r'把一塊 0.30 kg 的熱鋁塊放入 0.60 kg 的冷水中，水的溫度上升了 4.5 °C。假設沒有熱散失，鋁塊的溫度下降了多少？（鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
   r'A hot 0.30 kg aluminium block is put into 0.60 kg of cold water and the water temperature rises by 4.5 °C. Assuming no heat loss, by how much does the temperature of the block fall? (Specific heat capacity of aluminium = 900 ' + UC + ')' + CWE,
   r'$0.30\times900\times\Delta T = 0.60\times4200\times4.5$ (1M)；$\Delta T = %s$ °C (1A)' % d(_dT), r'$0.30\times900\times\Delta T = 0.60\times4200\times4.5$ (1M); $\Delta T = %s$ °C (1A)' % d(_dT))

# S17 難
_T = mixT((0.10 * 385, 100), (0.10 * 900, 100), (0.25 * CW, 20), (0.05 * 900, 20))
_s(3, 3, r'把 0.10 kg 的銅和 0.10 kg 的鋁同時由沸水（100 °C）中取出，放入一個 0.050 kg 的鋁杯中，杯內有 0.25 kg 的水，杯和水均為 20 °C。假設沒有熱散失到周圍，求最終溫度。（銅的比熱容量 = 385 ' + UC + '，鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
   r'0.10 kg of copper and 0.10 kg of aluminium are taken out of boiling water (100 °C) together and put into an aluminium cup of mass 0.050 kg containing 0.25 kg of water; the cup and water are at 20 °C. Assuming no heat loss to the surroundings, find the final temperature. (Specific heat capacities: copper = 385 ' + UC + ', aluminium = 900 ' + UC + ')' + CWE,
   r'$(38.5 + 90)(100-T) = (0.25\times4200 + 0.050\times900)(T-20)$ (1M+1M)；$T = %s$ °C (1A)' % g(_T),
   r'$(38.5 + 90)(100-T) = (0.25\times4200 + 0.050\times900)(T-20)$ (1M+1M); $T = %s$ °C (1A)' % g(_T), 4)

# S18 難
_c = (0.1 * CW * 34 - 150 * 26) / (0.2 * 26)
_s(3, 3, r'一個熱容量為 150 ' + UH + r' 的杯盛有 0.20 kg、20 °C 的液體。把 0.10 kg、80 °C 的熱水倒入杯中，最終溫度為 46 °C（液體與水不起反應）。假設沒有熱散失到周圍，求該液體的比熱容量。' + CWZ,
   r'A cup of heat capacity 150 ' + UH + r' contains 0.20 kg of a liquid at 20 °C. 0.10 kg of hot water at 80 °C is poured in and the final temperature is 46 °C (the liquid does not react with water). Assuming no heat loss to the surroundings, find the specific heat capacity of the liquid.' + CWE,
   r'$0.10\times4200\times(80-46) = (0.20\,c + 150)(46-20)$ (1M+1M)；$c = %s$ %s (1A)' % (sci(_c), UC),
   r'$0.10\times4200\times(80-46) = (0.20\,c + 150)(46-20)$ (1M+1M); $c = %s$ %s (1A)' % (sci(_c), UC), 4)

# S19 難
_El = 0.25 * CW * 42; _Eg = 0.25 * CW * 38
_s(3, 3, r'把 0.25 kg、90 °C 的熱水與 0.25 kg、10 °C 的冷水混合，量得最終溫度為 48 °C。求熱水放出的能量中散失到周圍的百分比。' + CWZ,
   r'0.25 kg of hot water at 90 °C is mixed with 0.25 kg of cold water at 10 °C. The measured final temperature is 48 °C. Find the percentage of the energy given out by the hot water that is lost to the surroundings.' + CWE,
   r'放出 $= 0.25\times4200\times42 = %d$ J，吸收 $= 0.25\times4200\times38 = %d$ J (1M)；散失 $= %d$ J (1M)；百分比 $= %s\%%$ (1A)' % (_El, _Eg, _El - _Eg, g((_El - _Eg) / _El * 100)),
   r'Given out $= 0.25\times4200\times42 = %d$ J, absorbed $= 0.25\times4200\times38 = %d$ J (1M); lost $= %d$ J (1M); percentage $= %s\%%$ (1A)' % (_El, _Eg, _El - _Eg, g((_El - _Eg) / _El * 100)), 4)

# S20 難
_Cb = 0.40 * CW * 10 / 70
_T = mixT((_Cb, 100), (0.80 * CW, 20))
_s(3, 3, r'把一塊 100 °C 的金屬放入 0.40 kg、20 °C 的水中，水溫升至 30 °C。把同一塊金屬再加熱至 100 °C，放入 0.80 kg、20 °C 的水中。假設沒有熱散失，求第二次的最終溫度。' + CWZ,
   r'A metal block at 100 °C is put into 0.40 kg of water at 20 °C and the water temperature rises to 30 °C. The same block is heated to 100 °C again and put into 0.80 kg of water at 20 °C. Assuming no heat loss, find the final temperature in the second case.' + CWE,
   r'$C(100-30) = 0.40\times4200\times10$，$C = %d$ %s (1M)；$%d(100-T) = 0.80\times4200\times(T-20)$ (1M)；$T = %s$ °C (1A)' % (_Cb, UH, _Cb, g(_T)),
   r'$C(100-30) = 0.40\times4200\times10$, $C = %d$ %s (1M); $%d(100-T) = 0.80\times4200\times(T-20)$ (1M); $T = %s$ °C (1A)' % (_Cb, UH, _Cb, g(_T)), 4)


# =====================================================================
def _selfcheck():
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == Counter({'MC': 50, 'SQ': 30, 'S': 20}), kinds
    for opts, cor, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == cor, (opts, cor, letter)
    for q in Q:
        assert q['topic'] == 'mix'
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert q['marks'] in (2, 3)
    df = Counter(q['diff'] for q in Q)
    assert abs(df[1] - 30) <= 4 and abs(df[2] - 50) <= 5 and abs(df[3] - 20) <= 4, df
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nfig = sum(1 for q in Q if 'fig' in q or 'fig_zh' in q)
    sqv = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig_zh' in q or 'zh_after' in q))
    assert sqv >= 15, sqv
    return kinds, df, ans, nfig, sqv


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
