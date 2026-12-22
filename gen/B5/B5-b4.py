# B5 新題批次 B5-b4：兩個平衡條件（two）——以兩個平衡條件求支持力，著重選支點
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'two': {'zh': '兩個平衡條件', 'en': 'Two conditions for equilibrium'}}
T = 'two'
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


def f3(x):
    """3 位有效數字；整數（≥10）不加小數。"""
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x))) if abs(x) >= 10 else '%d.0' % int(round(x))
    return sf(x, 3)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'
WD = {'zh': {'wall': '牆', 'ceil': '天花板', 'scale': '磅', 'front': '前', 'back': '後', 'head': '頭', 'foot': '腳',
             'post': '門柱', 'gate': '閘門', 'ground': '地面'},
      'en': {'wall': 'wall', 'ceil': 'ceiling', 'scale': 'scale', 'front': 'front', 'back': 'back', 'head': 'head', 'foot': 'feet',
             'post': 'post', 'gate': 'gate', 'ground': 'ground'}}


def hatch_h(x1, x2, y, down=True):
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    k = -1 if down else 1
    x = x1 + 0.12
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x - 0.15, y + 0.15 * k)
        x += 0.25
    return s


def wallv(x, y1, y2, side='left'):
    k = -1 if side == 'left' else 1
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)
    y = y1 + 0.12
    while y <= y2 + 1e-9:
        s += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x + 0.15 * k, y - 0.15)
        y += 0.25
    return s


def bfig(L, length, sups=(), loads=(), dims=(), pts=(), width=8.0, extra='', ceil=None, G=None):
    """水平桿（長 length m，畫成 width 單位）。
    sups: (種類, x[m], 標籤)；種類 'tri' 三角支架、'rope' 豎直繩連天花板、'scale' 磅、'up' 向上箭咀（人手／肩）、
          'hinge' 左端或右端鉸鏈連牆、'bolt' 螺栓（小圓點及 × ）。
    loads: (種類, x[m], 標籤)；'d' 向下箭咀、'box' 放在桿上的方塊、'hang' 吊在桿下的方塊、'upf' 向上的力（在桿上方拉）。
    dims: (x1, x2, 標籤, 行)；行 1、2 在下方，-1 在上方。pts: (x, 標籤) 桿上點的名稱（標在桿上方）。G: 重心 x。"""
    k = width / length
    X = lambda x: x * k
    h = 0.16
    s = PIC
    low = any(sp[0] in ('up', 'scale') for sp in sups)
    hasrope = any(sp[0] == 'rope' for sp in sups)
    if hasrope:
        s += hatch_h(-0.3, width + 0.3, 1.9, down=False)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0,%.3f) rectangle (%.3f,%.3f);' % (-h / 2, width, h / 2)
    for sp in sups:
        kd, x, lab = sp
        xx = X(x)
        if kd == 'tri':
            s += r'\filldraw[fill=gray!30,draw=black,thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
                xx, -h / 2, xx - 0.25, -h / 2 - 0.45, xx + 0.25, -h / 2 - 0.45)
            s += hatch_h(xx - 0.45, xx + 0.45, -h / 2 - 0.45)
            if lab:
                s += r'\node[left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xx - 0.2, -h / 2 - 0.22, lab)
        elif kd == 'rope':
            s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,1.9);' % (xx, h / 2, xx)
            if lab:
                s += r'\node[right,inner sep=2pt] at (%.3f,1.05) {%s};' % (xx, lab)
        elif kd == 'scale':
            s += r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xx - 0.45, -h / 2, xx + 0.45, -h / 2 - 0.6)
            s += r'\node at (%.3f,%.3f) {%s};' % (xx, -h / 2 - 0.3, lab)
            s += hatch_h(xx - 0.65, xx + 0.65, -h / 2 - 0.6)
        elif kd == 'up':
            s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xx, -1.0, xx, -h / 2)
            if lab:
                s += r'\node[below,inner sep=2pt] at (%.3f,-1.0) {%s};' % (xx, lab)
        elif kd == 'hinge':
            side = 'left' if x == 0 else 'right'
            s += wallv(xx, -1.1, 1.1, side)
            s += r'\draw[thick,fill=white] (%.3f,0) circle (0.09);' % xx
            if lab:
                s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % ('above right' if side == 'left' else 'above left', xx, h / 2, lab)
        elif kd == 'bolt':
            s += r'\draw[thick,fill=white] (%.3f,0) circle (0.07); \draw (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
                xx, xx - 0.05, -0.05, xx + 0.05, 0.05, xx - 0.05, 0.05, xx + 0.05, -0.05)
            if lab:
                s += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (xx, h / 2, lab)
    for ld in loads:
        kd, x, lab = ld[:3]
        hw = ld[3] if len(ld) > 3 else 0.5
        xx = X(x)
        if kd == 'd':
            s += r'\draw[->,very thick] (%.3f,1.15) -- (%.3f,%.3f);' % (xx, xx, h / 2)
            s += r'\node[above,inner sep=2pt] at (%.3f,1.15) {%s};' % (xx, lab)
        elif kd == 'upf':
            s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,1.15);' % (xx, h / 2, xx)
            s += r'\node[above,inner sep=2pt] at (%.3f,1.15) {%s};' % (xx, lab)
        elif kd == 'box':
            s += r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xx - hw, h / 2, xx + hw, h / 2 + 0.55)
            if hw >= 0.5:
                s += r'\node at (%.3f,%.3f) {%s};' % (xx, h / 2 + 0.275, lab)
            else:
                s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xx, h / 2 + 0.55, lab)
        elif kd == 'hang':
            s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,-0.75);' % (xx, -h / 2, xx)
            s += r'\draw[thick,fill=white] (%.3f,-0.75) rectangle (%.3f,-1.3);' % (xx - 0.5, xx + 0.5)
            s += r'\node at (%.3f,-1.025) {%s};' % (xx, lab)
    for p in pts:
        x, lab = p[:2]
        pos = p[2] if len(p) > 2 else 'above'
        s += r'\fill (%.3f,0) circle (1.5pt); \node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (X(x), pos, X(x), h / 2 if 'above' in pos else -h / 2, lab)
    if G is not None:
        s += r'\fill (%.3f,0) circle (1.8pt); \node[above,inner sep=3pt] at (%.3f,%.3f) {G};' % (X(G), X(G), h / 2)
    base = -1.6 if low else (-1.75 if any(ld[0] == 'hang' for ld in loads) else -1.0)
    for d in dims:
        x1, x2, lab, row = d
        if row > 0:
            y = base - 0.6 * (row - 1)
            pos = 'below'
        else:
            y = 0.75 if not hasrope else -1.0
            pos = 'above' if not hasrope else 'below'
        if pos == 'below':
            s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x1), y - 0.04, X(x1), y + 0.22, X(x2), y - 0.04, X(x2), y + 0.22)
        else:
            s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x1), y - 0.22, X(x1), y + 0.04, X(x2), y - 0.22, X(x2), y + 0.04)
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (X(x1), y, X(x2), y, pos, lab)
    return s + extra + END


def figs(fn, *a, **kw):
    return {'fig_zh': fn('zh', *a, **kw), 'fig_en': fn('en', *a, **kw)}


def bf(*a, **kw):
    return figs(bfig, *a, **kw)


def table(rows, cw=1.5, hw=3.0, rh=0.62):
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (hd, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, hd)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- 題目 helper ----------------
_LET = list('ABCD' * 13)
random.Random(54).shuffle(_LET)
_LET = _LET[:50]
_li = [0]
CHECK = []


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = _LET[_li[0]]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en}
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


def N(x):
    return f3(x) + ' N'


def kN(x):
    return f3(x) + ' kN'


def m_(x):
    return f3(x) + ' m'


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s_(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []
RA, RB = r'$R_\text{A}$', r'$R_\text{B}$'

# =====================================================================
# MC 易（15）
# =====================================================================
# MC1 輕木板兩端支架，求 R_B
Lb, Wt, x = 2.4, 360, 0.6
rb = Wt * x / Lb
ra = Wt - rb
Q.append(mc(1,
    r'一塊長 2.4 m 的輕木板水平放在兩個支架 A 和 B 上，A、B 分別在木板兩端。一個重 360 N 的箱子放在離 A 0.6 m 處，如圖所示。支架 B 對木板的作用力是多少？',
    r'A light plank 2.4 m long rests horizontally on two supports A and B at its two ends. A box of weight 360 N is placed 0.6 m from A, as shown. What is the force exerted by support B on the plank?',
    N(rb), [N(ra), N(Wt / 2), N(Wt * x / (Lb - x))],
    r'對 A 取力矩（$R_\text{A}$ 的力矩為零）：$R_\text{B}\times2.4=360\times0.6$，$R_\text{B}=%s$ N。%s N 是 A 的作用力；180 N 誤以為兩支架平分；%s N 錯把 1.8 m 當作 $R_\text{B}$ 的力臂。' % (f3(rb), f3(ra), f3(Wt * x / (Lb - x))),
    r'Take moments about A (the moment of $R_\text{A}$ is zero): $R_\text{B}\times2.4=360\times0.6$, $R_\text{B}=%s$ N. %s N is the force by A; 180 N wrongly assumes the supports share equally; %s N wrongly uses 1.8 m as the moment arm of $R_\text{B}$.' % (f3(rb), f3(ra), f3(Wt * x / (Lb - x))),
    **bf(Lb, sups=[('tri', 0, 'A'), ('tri', Lb, 'B')], loads=[('box', x, '360 N')], dims=[(0, x, '0.6 m', 1), (0, Lb, '2.4 m', 2)])))

# MC2 概念：兩支持力之和
Q.append(mc(1,
    r'一條輕橫樑水平放在兩個支架 X 和 Y 上。一個 200 N 的重物和一個 300 N 的重物放在橫樑上兩支架之間的不同位置，橫樑保持靜止。X 和 Y 對橫樑的作用力之和是多少？',
    r'A light beam rests horizontally on two supports X and Y. A 200 N load and a 300 N load are placed at different positions on the beam between the supports. The beam remains at rest. What is the sum of the forces exerted by X and Y on the beam?',
    ('500 N', '500 N'), [('250 N', '250 N'), ('100 N', '100 N'), ('要知道兩個重物的位置才可求出', 'It cannot be found without the positions of the loads')],
    r'橫樑平衡，合力為零：向上的力之和 = 向下的力之和 $=200+300=500$ N，與重物位置無關。重物的位置只影響兩個支持力如何分配。',
    r'The beam is in equilibrium, so the net force is zero: total upward force = total downward force $=200+300=500$ N, whatever the positions. The positions only affect how the total is shared between X and Y.'))

# MC3 選支點：鉸鏈桿、繩不在末端
Q.append(mc(1,
    r'一條均勻桿的左端以鉸鏈連接牆上 H 點，桿上的 P 點以一條豎直的繩吊着，桿的右端 Q 掛着一個重物，桿保持水平，如圖所示。鉸鏈對桿的作用力未知。一名學生想只用一條力矩方程求出繩的張力，他應對哪一點取力矩？',
    r'A uniform rod is hinged to a wall at H at its left end. Point P of the rod is held by a vertical string and a load hangs from the right end Q. The rod stays horizontal, as shown. The force by the hinge on the rod is unknown. A student wants to find the tension in the string using a single moment equation. About which point should he take moments?',
    ('H', 'H'), [('P', 'P'), ('Q', 'Q'), ('桿的中點', 'the mid-point of the rod')],
    r'鉸鏈的作用力未知。對 H 取力矩，這個未知力的力臂為零，方程中只餘張力一個未知數。對 P 取力矩會消去張力，對 Q 或中點取力矩則方程中同時有張力和鉸鏈的力。',
    r'The hinge force is unknown. Taking moments about H makes its moment arm zero, leaving the tension as the only unknown. Taking moments about P eliminates the tension instead, and about Q or the mid-point both the tension and the hinge force appear.',
    **figs(lambda L: bfig(L, 2.0, sups=[('hinge', 0, 'H'), ('rope', 1.4, None)], loads=[('hang', 2.0, 'W')], pts=[(1.4, 'P', 'below'), (2.0, 'Q', 'above left')], width=6.5))))

# MC4 蹺蹺板支點的作用力
ms, m1, m2 = 18, 32, 40
Fp = (ms + m1 + m2) * g
Q.append(mc(1,
    r'一塊質量 18 kg 的均勻蹺蹺板在中點以支點承托。質量 32 kg 和 40 kg 的兩名小孩坐在支點兩邊，蹺蹺板保持水平。支點對蹺蹺板的作用力是多少？（取 $g=9.81$ N kg$^{-1}$）',
    r'A uniform see-saw of mass 18 kg is supported at its mid-point by a pivot. Two children of masses 32 kg and 40 kg sit on opposite sides of the pivot and the see-saw stays horizontal. What is the force exerted by the pivot on the see-saw? (Take $g=9.81$ N kg$^{-1}$.)',
    N(Fp), [N((m1 + m2) * g), N(Fp / 2), N(ms * g)],
    r'蹺蹺板平衡，合力為零：支點的力 = 總重量 $=(18+32+40)\times9.81=%s$ N。%s N 漏了蹺蹺板本身的重量；%s N 誤把總重量平分；%s N 只計蹺蹺板的重量。' % (f3(Fp), f3((m1 + m2) * g), f3(Fp / 2), f3(ms * g)),
    r'The see-saw is in equilibrium, so the net force is zero: force by pivot = total weight $=(18+32+40)\times9.81=%s$ N. %s N omits the weight of the see-saw; %s N wrongly halves the total; %s N includes only the see-saw.' % (f3(Fp), f3((m1 + m2) * g), f3(Fp / 2), f3(ms * g))))

# MC5 扁擔：肩膊的力
w1, w2 = 120, 180
Q.append(mc(1,
    r'一名小販用一枝輕身扁擔挑起兩籮貨物，左籮重 120 N，右籮重 180 N，分別掛在扁擔兩端。扁擔擱在他的肩膊上保持水平。肩膊對扁擔的作用力是多少？',
    r'A hawker carries two baskets with a light shoulder pole. The left basket weighs 120 N and the right basket weighs 180 N; they hang from the two ends of the pole. The pole rests on his shoulder and stays horizontal. What is the force exerted by his shoulder on the pole?',
    N(w1 + w2), [N(w2 - w1), N(w2), N((w1 + w2) / 2)],
    r'扁擔只受三個力：兩籮的重量（向下）及肩膊的力（向上）。合力為零，肩膊的力 $=120+180=300$ N。60 N 是兩者之差；180 N 只計較重的一籮；150 N 誤把總重量平分。',
    r'The pole is acted on by only three forces: the two weights (down) and the force from the shoulder (up). For zero net force, the shoulder force $=120+180=300$ N. 60 N is the difference; 180 N counts only the heavier basket; 150 N wrongly halves the total.'))

# MC6 扁擔：肩膊位置
Lp, w1, w2 = 1.6, 150, 250
xs = w2 * Lp / (w1 + w2)
Q.append(mc(1,
    r'一枝長 1.6 m 的輕身扁擔兩端分別掛着 150 N 和 250 N 的貨物。要令扁擔在肩膊上保持水平，肩膊應離 150 N 那一端多遠？',
    r'A light shoulder pole 1.6 m long carries loads of 150 N and 250 N at its two ends. How far from the 150 N end should the shoulder be placed so that the pole stays horizontal on it?',
    sf(xs, 2) + ' m', [sf(Lp - xs, 2) + ' m', sf(Lp / 2, 2) + ' m', sf(Lp * w1 / w2, 2) + ' m'],
    r'對肩膊取力矩：$150x=250(1.6-x)$，$x=%s$ m。肩膊應較近較重的一端。%s m 是離 250 N 一端的距離；0.80 m 是中點；%s m 錯把比例寫成 $1.6\times\frac{150}{250}$。' % (sf(xs, 2), sf(Lp - xs, 2), sf(Lp * w1 / w2, 2)),
    r'Take moments about the shoulder: $150x=250(1.6-x)$, $x=%s$ m. The shoulder must be nearer the heavier end. %s m is the distance from the 250 N end; 0.80 m is the mid-point; %s m wrongly uses $1.6\times\frac{150}{250}$.' % (sf(xs, 2), sf(Lp - xs, 2), sf(Lp * w1 / w2, 2))))

# MC7 書架層板
Lb, Wt, x = 1.0, 24, 0.25
rl = Wt * (Lb - x) / Lb
Q.append(mc(1,
    r'一塊長 1.0 m 的輕身書架層板由兩端的支架承托。一個重 24 N 的喇叭放在離左端 0.25 m 處。左端支架對層板的作用力是多少？',
    r'A light bookshelf board 1.0 m long is supported by brackets at its two ends. A speaker of weight 24 N is placed 0.25 m from the left end. What is the force exerted by the left bracket on the board?',
    N(rl), [N(Wt - rl), N(Wt / 2), N(Wt)],
    r'對右端支架取力矩：$R_\text{左}\times1.0=24\times0.75$，$R_\text{左}=%s$ N。喇叭較近左端，所以左端支架承受較大的力。%s N 是右端支架的力；12 N 誤以為平分。' % (f3(rl), f3(Wt - rl)),
    r'Take moments about the right bracket: $R_\text{left}\times1.0=24\times0.75$, $R_\text{left}=%s$ N. The speaker is nearer the left end, so the left bracket takes the larger force. %s N is the force by the right bracket; 12 N wrongly assumes equal sharing.' % (f3(rl), f3(Wt - rl))))

# MC8 比例
Q.append(mc(1,
    r'一條輕橫樑放在兩端的支架 A 和 B 上。一個重物放在 AB 上離 A 的距離等於 AB 長度的 $\dfrac{1}{4}$ 處。A 和 B 對橫樑的作用力之比 $R_\text{A}:R_\text{B}$ 是多少？',
    r'A light beam rests on supports A and B at its ends. A load is placed on AB at a distance of $\dfrac{1}{4}$ of the length AB from A. What is the ratio $R_\text{A}:R_\text{B}$ of the forces exerted by A and B on the beam?',
    '3 : 1', ['1 : 3', '1 : 1', '4 : 1'],
    r'設 AB 長 $L$，重物 $W$。對 B 取力矩：$R_\text{A}L=W\cdot\frac{3}{4}L$，$R_\text{A}=\frac{3}{4}W$；所以 $R_\text{B}=\frac{1}{4}W$，比例 3 : 1。較近重物的支架承受較大的力；1 : 3 把比例倒轉。',
    r'Let AB $=L$ and the load be $W$. Moments about B: $R_\text{A}L=W\cdot\frac{3}{4}L$, $R_\text{A}=\frac{3}{4}W$; so $R_\text{B}=\frac{1}{4}W$ and the ratio is 3 : 1. The support nearer the load takes more; 1 : 3 is the inverted ratio.'))

# MC9 擔架
Ls, Wp, xf = 2.0, 700, 0.8
Fb = Wp * xf / Ls
Ff = Wp - Fb
Q.append(mc(1,
    r'兩名救護員用一副長 2.0 m 的輕身擔架抬起一名重 700 N 的傷者，兩人分別在擔架兩端施加豎直向上的力。傷者的重心離前面的救護員 0.8 m，如圖所示。後面的救護員施加的力是多少？',
    r'Two ambulance workers carry an injured person of weight 700 N on a light stretcher 2.0 m long. They apply vertical upward forces at the two ends. The centre of gravity of the person is 0.8 m from the front worker, as shown. What force is applied by the back worker?',
    N(Fb), [N(Ff), N(Wp / 2), N(Wp * xf)],
    r'對前面救護員的施力點取力矩：$F_\text{後}\times2.0=700\times0.8$，$F_\text{後}=%s$ N。%s N 是前面救護員的力；350 N 誤以為平分；560 N 漏了除以 2.0 m。' % (f3(Fb), f3(Ff)),
    r'Take moments about the front worker: $F_\text{back}\times2.0=700\times0.8$, $F_\text{back}=%s$ N. %s N is the force by the front worker; 350 N wrongly assumes equal sharing; 560 N forgets to divide by 2.0 m.' % (f3(Fb), f3(Ff)),
    **figs(lambda L: bfig(L, Ls, sups=[('up', 0, r'$F_\text{%s}$' % WD[L]['back']), ('up', Ls, r'$F_\text{%s}$' % WD[L]['front'])],
                         loads=[('d', Ls - xf, '700 N')], dims=[(Ls - xf, Ls, '0.8 m', 1), (0, Ls, '2.0 m', 2)]))))

# MC10 均勻木板中間放重物
Q.append(mc(1,
    r'一塊長 4.0 m、重 200 N 的均勻木板放在兩端的支架上。一個重 400 N 的箱子放在木板的中點。每個支架對木板的作用力是多少？',
    r'A uniform plank 4.0 m long and of weight 200 N rests on supports at its two ends. A box of weight 400 N is placed at the mid-point of the plank. What is the force exerted by each support on the plank?',
    '300 N', ['200 N', '400 N', '600 N'],
    r'所有重量都作用於中點，情況對稱，兩支架的力相等。合力為零：$2R=200+400$，$R=300$ N。200 N 漏了木板重量；400 N 只計木板重量加一半？不正確；600 N 是總重量。',
    r'All the weights act at the mid-point, so by symmetry the two forces are equal. Zero net force: $2R=200+400$, $R=300$ N. 200 N omits the weight of the plank; 400 N and 600 N do not share the total weight equally between the two supports.'))
Q[-1]['why_zh'] = r'所有重量都作用於中點，情況對稱，兩支架的力相等。合力為零：$2R=200+400$，$R=300$ N。200 N 漏了木板的重量；400 N 及 600 N 沒有把總重量平分給兩個支架。'

# MC11 火車車廂
Wc, Lg, xg = 400, 15, 7
fr = Wc * (Lg - xg) / Lg
Q.append(mc(1,
    r'一卡重 400 kN 的火車車廂由前後兩組轉向架承托，兩組轉向架相距 15 m。車廂的重心在前轉向架後 7 m 處。前轉向架對車廂的作用力是多少？',
    r'A railway carriage of weight 400 kN is supported by a front bogie and a rear bogie 15 m apart. The centre of gravity of the carriage is 7 m behind the front bogie. What is the force exerted by the front bogie on the carriage?',
    kN(fr), [kN(Wc - fr), '200 kN', kN(Wc * xg / (Lg - xg))],
    r'對後轉向架取力矩：$F_\text{前}\times15=400\times(15-7)$，$F_\text{前}=%s$ kN。重心較近前轉向架，所以前轉向架承受較大的力。%s kN 是後轉向架的力；200 kN 誤以為平分；%s kN 錯把 7 m 和 8 m 之比當作力與總重量之比。' % (f3(fr), f3(Wc - fr), f3(Wc * xg / (Lg - xg))),
    r'Take moments about the rear bogie: $F_\text{front}\times15=400\times(15-7)$, $F_\text{front}=%s$ kN. The centre of gravity is nearer the front bogie, so it takes the larger force. %s kN is the force by the rear bogie; 200 kN wrongly assumes equal sharing; %s kN wrongly uses the ratio of 7 m to 8 m.' % (f3(fr), f3(Wc - fr), f3(Wc * xg / (Lg - xg)))))

# MC12 吊飾：繩的張力
Q.append(mc(1,
    r'一個吊飾由一條輕桿和一條繩組成。一個 0.80 N 的飾物掛在桿的左端，一個 1.20 N 的飾物掛在桿的右端，繩繫在桿上某點把桿吊起，桿保持水平。繩的張力是多少？',
    r'A mobile consists of a light rod and a string. An ornament of 0.80 N hangs from the left end of the rod and one of 1.20 N hangs from the right end. The string is tied to a point on the rod and holds it up; the rod stays horizontal. What is the tension in the string?',
    '2.00 N', ['0.40 N', '1.00 N', '1.20 N'],
    r'桿受三個豎直力：兩個飾物的重量及繩的張力。合力為零：$T=0.80+1.20=2.00$ N，與繩的位置無關。0.40 N 是兩者之差；1.00 N 是平均值；1.20 N 只計較重的飾物。',
    r'The rod is acted on by three vertical forces: the two weights and the tension. For zero net force, $T=0.80+1.20=2.00$ N, whatever the position of the string. 0.40 N is the difference; 1.00 N is the average; 1.20 N counts only the heavier ornament.'))

# MC13 畫框兩條繩
Wf, d, xg = 30, 0.80, 0.20
tl = Wf * (d - xg) / d
Q.append(mc(1,
    r'一個重 30 N 的畫框以兩條豎直的繩吊起，兩條繩相距 0.80 m。畫框的重心不在中間，而在左繩右面 0.20 m 處。左繩的張力是多少？',
    r'A picture frame of weight 30 N hangs from two vertical strings 0.80 m apart. Its centre of gravity is not at the middle but 0.20 m to the right of the left string. What is the tension in the left string?',
    N(tl), [N(Wf - tl), '15.0 N', N(Wf * xg / (d - xg))],
    r'對右繩取力矩：$T_\text{左}\times0.80=30\times0.60$，$T_\text{左}=%s$ N。重心較近左繩，左繩的張力較大。%s N 是右繩的張力；15.0 N 誤以為平分；%s N 錯用 0.20 m 作重量的力臂、0.60 m 作張力的力臂。' % (f3(tl), f3(Wf - tl), f3(Wf * xg / (d - xg))),
    r'Take moments about the right string: $T_\text{left}\times0.80=30\times0.60$, $T_\text{left}=%s$ N. The centre of gravity is nearer the left string, so its tension is larger. %s N is the tension in the right string; 15.0 N wrongly assumes equal sharing; %s N mixes up the moment arms (0.20 m for the weight, 0.60 m for the tension).' % (f3(tl), f3(Wf - tl), f3(Wf * xg / (d - xg)))))

# MC14 對重心取力矩消去甚麼
Q.append(mc(1,
    r'一條均勻木條放在兩個支架 P 和 Q 上，木條上放了一個重物，木條保持靜止。一名學生對木條的中點（重心）取力矩。哪一個力不會出現在他的力矩方程中？',
    r'A uniform wooden bar rests on two supports P and Q, with a load on it. The bar is at rest. A student takes moments about the mid-point (centre of gravity) of the bar. Which force will NOT appear in his moment equation?',
    ('木條的重量', 'the weight of the bar'), [('P 對木條的作用力', 'the force by P on the bar'), ('Q 對木條的作用力', 'the force by Q on the bar'), ('重物的重量', 'the weight of the load')],
    r'均勻木條的重量作用於中點，對中點的力臂為零，所以力矩為零，不會出現在方程中。其餘三個力的作用線都不穿過中點。',
    r'The weight of a uniform bar acts at its mid-point, so its moment arm about the mid-point is zero and it does not appear. The other three forces do not act through the mid-point.'))

# MC15 輕桿兩條繩吊起
Lr, Wt, x = 1.0, 50, 0.3
tq = Wt * x / Lr
Q.append(mc(1,
    r'一條長 1.0 m 的輕桿 PQ 以兩條豎直的繩分別在 P 和 Q 吊起。一個重 50 N 的物體掛在離 P 0.3 m 處，如圖所示。Q 端繩的張力是多少？',
    r'A light rod PQ 1.0 m long is held up by two vertical strings at P and Q. An object of weight 50 N hangs 0.3 m from P, as shown. What is the tension in the string at Q?',
    N(tq), [N(Wt - tq), N(Wt / 2), N(Wt)],
    r'對 P 取力矩：$T_\text{Q}\times1.0=50\times0.3$，$T_\text{Q}=%s$ N。%s N 是 P 端的張力；25 N 誤以為平分。' % (f3(tq), f3(Wt - tq)),
    r'Take moments about P: $T_\text{Q}\times1.0=50\times0.3$, $T_\text{Q}=%s$ N. %s N is the tension at P; 25 N wrongly assumes equal sharing.' % (f3(tq), f3(Wt - tq)),
    **bf(Lr, sups=[('rope', 0, None), ('rope', Lr, None)], loads=[('hang', x, '50 N')], pts=[(0, 'P', 'above right'), (Lr, 'Q', 'above left')],
         dims=[(0, x, '0.3 m', 1), (0, Lr, '1.0 m', 2)], width=6.0)))

# =====================================================================
# MC 中（25）
# =====================================================================
# MC16 均勻木板＋油漆工人
Lb, Wb, Wm, x = 4.0, 150, 650, 1.2
rb = (Wb * Lb / 2 + Wm * x) / Lb
ra = Wb + Wm - rb
ra_w = Wm * (Lb - x) / Lb
Q.append(mc(2,
    r'一塊長 4.0 m、重 150 N 的均勻木板放在兩端的支架 A 和 B 上。一名重 650 N 的油漆工人站在離 A 1.2 m 處，如圖所示。支架 A 對木板的作用力是多少？',
    r'A uniform plank 4.0 m long and of weight 150 N rests on supports A and B at its two ends. A painter of weight 650 N stands 1.2 m from A, as shown. What is the force exerted by support A on the plank?',
    N(ra), [N(rb), N(ra_w), N(ra_w + Wb)],
    r'對 B 取力矩：$R_\text{A}\times4.0=150\times2.0+650\times2.8$，$R_\text{A}=%s$ N（或先求 $R_\text{B}=%s$ N，再用 $R_\text{A}=800-R_\text{B}$）。%s N 是 $R_\text{B}$；%s N 漏了木板重量；%s N 把整塊木板的重量都加在 A 上。' % (f3(ra), f3(rb), f3(rb), f3(ra_w), f3(ra_w + Wb)),
    r'Moments about B: $R_\text{A}\times4.0=150\times2.0+650\times2.8$, $R_\text{A}=%s$ N (or find $R_\text{B}=%s$ N first, then $R_\text{A}=800-R_\text{B}$). %s N is $R_\text{B}$; %s N omits the weight of the plank; %s N puts the whole weight of the plank on A.' % (f3(ra), f3(rb), f3(rb), f3(ra_w), f3(ra_w + Wb)),
    **bf(Lb, sups=[('tri', 0, 'A'), ('tri', Lb, 'B')], loads=[('d', x, '650 N')], dims=[(0, x, '1.2 m', 1), (0, Lb, '4.0 m', 2)])))
assert abs(ra + rb - 800) < 1e-9

# MC17 伸出部分：A 的力向下
Lb, a, Wt = 3.0, 2.0, 600
rb = Wt * Lb / a
ra = rb - Wt
Q.append(mc(2,
    r'一枝長 3.0 m 的輕金屬桿水平放置，左端 A 以螺栓固定，桿在離 A 2.0 m 的 B 點擱在一個支架上。一個重 600 N 的燈箱掛在桿的右端，如圖所示。螺栓 A 對桿的作用力是多少？',
    r'A light metal bar 3.0 m long is horizontal. Its left end A is fixed by a bolt and the bar rests on a support at B, 2.0 m from A. A lamp box of weight 600 N hangs from the right end, as shown. What is the force exerted by bolt A on the bar?',
    ('%s N，向下' % f3(ra), '%s N downwards' % f3(ra)),
    [('%s N，向上' % f3(ra), '%s N upwards' % f3(ra)), ('%s N，向上' % f3(rb), '%s N upwards' % f3(rb)), ('%s N，向下' % f3(Wt), '%s N downwards' % f3(Wt))],
    r'對 B 取力矩：燈箱的順時針力矩 $600\times1.0$ 須由 A 的力平衡，A 在 B 的左面，所以 A 的力向下：$R_\text{A}\times2.0=600\times1.0$，$R_\text{A}=300$ N。（對 A 取力矩：$R_\text{B}=600\times3.0/2.0=900$ N 向上，合力為零亦得 $900-600=300$ N 向下。）',
    r'Moments about B: the clockwise moment $600\times1.0$ of the box must be balanced by the force at A, which is to the left of B, so it acts downwards: $R_\text{A}\times2.0=600\times1.0$, $R_\text{A}=300$ N. (Moments about A give $R_\text{B}=600\times3.0/2.0=900$ N upwards; zero net force then gives $900-600=300$ N downwards.)',
    **bf(Lb, sups=[('bolt', 0, 'A'), ('tri', a, 'B')], loads=[('hang', Lb, '600 N')], dims=[(0, a, '2.0 m', 1), (0, Lb, '3.0 m', 2)], width=7.0)))

# MC18 均勻橫樑：支架 A 不在端點，重物在左端
Lb, Wb, Wl = 6.0, 300, 450
ra = (Wb * 3.0 + Wl * 6.0) / 5.0
rb = Wb + Wl - ra
Q.append(mc(2,
    r'一條長 6.0 m、重 300 N 的均勻橫樑由兩個支架承托：支架 A 在離左端 1.0 m 處，支架 B 在右端。一個 450 N 的重物掛在橫樑的左端，如圖所示。支架 B 對橫樑的作用力是多少？',
    r'A uniform beam 6.0 m long and of weight 300 N is supported by two supports: support A is 1.0 m from the left end and support B is at the right end. A load of 450 N hangs from the left end of the beam, as shown. What is the force exerted by support B on the beam?',
    N(rb), [N(ra), N((Wb + Wl) / 2), N(Wb * 2.0 / 5.0)],
    r'要求 $R_\text{B}$，對 A 取力矩（消去 $R_\text{A}$）：$R_\text{B}\times5.0+450\times1.0=300\times2.0$，$R_\text{B}=%s$ N。或對 B 取力矩得 $R_\text{A}=%s$ N，再用合力為零。%s N 是 $R_\text{A}$；375 N 誤以為平分；120 N 漏了重物。' % (f3(rb), f3(ra), f3(ra)),
    r'To find $R_\text{B}$, take moments about A (eliminating $R_\text{A}$): $R_\text{B}\times5.0+450\times1.0=300\times2.0$, $R_\text{B}=%s$ N. Or take moments about B to get $R_\text{A}=%s$ N and use zero net force. %s N is $R_\text{A}$; 375 N wrongly assumes equal sharing; 120 N ignores the load.' % (f3(rb), f3(ra), f3(ra)),
    **bf(Lb, sups=[('tri', 1.0, 'A'), ('tri', Lb, 'B')], loads=[('hang', 0, '450 N')], dims=[(0, 1.0, '1.0 m', 1), (0, Lb, '6.0 m', 2)])))
assert abs(rb - 30) < 1e-9

# MC19（放後面難題）

# MC20 車過橋：R_A 隨 x 的變化
Q.append(mc(2,
    r'一條輕身行人橋兩端由橋墩 A 和 B 承托。一部重 $W$ 的電動車由 A 端勻速駛向 B 端。設 $x$ 為電動車與 A 的距離。下列哪一項正確描述橋墩 A 對橋的作用力 $R_\text{A}$ 怎樣隨 $x$ 改變？',
    r'A light footbridge is supported by piers A and B at its two ends. An electric cart of weight $W$ moves at constant speed from end A to end B. Let $x$ be the distance of the cart from A. Which of the following correctly describes how the force $R_\text{A}$ exerted by pier A on the bridge varies with $x$?',
    ('$R_\\text{A}$ 由 $W$ 隨 $x$ 均勻地減至零', '$R_\\text{A}$ decreases uniformly with $x$ from $W$ to zero'),
    [('$R_\\text{A}$ 由零隨 $x$ 均勻地增至 $W$', '$R_\\text{A}$ increases uniformly with $x$ from zero to $W$'),
     ('$R_\\text{A}$ 保持 $\\frac{W}{2}$ 不變', '$R_\\text{A}$ stays constant at $\\frac{W}{2}$'),
     ('$R_\\text{A}$ 與 $x$ 成反比', '$R_\\text{A}$ is inversely proportional to $x$')],
    r'設橋長 $L$。對 B 取力矩：$R_\text{A}L=W(L-x)$，$R_\text{A}=W-\dfrac{W}{L}x$，是 $x$ 的一次函數：$x=0$ 時 $R_\text{A}=W$，$x=L$ 時 $R_\text{A}=0$。$R_\text{A}+R_\text{B}=W$ 保持不變，只是分配改變。',
    r'Let the length be $L$. Moments about B: $R_\text{A}L=W(L-x)$, $R_\text{A}=W-\dfrac{W}{L}x$, a linear function of $x$: $R_\text{A}=W$ at $x=0$ and $R_\text{A}=0$ at $x=L$. The sum $R_\text{A}+R_\text{B}=W$ stays constant; only the sharing changes.'))

# MC21 求鉸鏈的力：對繩的繫點取力矩
Q.append(mc(2,
    r'一條均勻桿 HQ 的左端 H 以鉸鏈連接牆壁，桿上的 P 點以一條豎直的繩吊着，桿保持水平。桿的重量已知，繩的張力未知。一名學生想只用一條方程求出鉸鏈對桿的豎直作用力。下列哪一個方法正確？',
    r'A uniform rod HQ is hinged to a wall at its left end H. Point P of the rod is held by a vertical string and the rod stays horizontal. The weight of the rod is known but the tension in the string is unknown. A student wants to find the vertical force by the hinge on the rod with a single equation. Which of the following methods is correct?',
    ('對 P 取力矩', 'take moments about P'),
    [('對 H 取力矩', 'take moments about H'), ('對桿的中點取力矩', 'take moments about the mid-point of the rod'), ('令豎直方向的合力為零', 'set the net vertical force to zero')],
    r'對 P 取力矩，未知的張力的力臂為零，方程只有鉸鏈的力一個未知數。對 H 取力矩會消去鉸鏈的力本身；對中點取力矩及用合力為零，方程都同時有張力和鉸鏈的力兩個未知數。',
    r'Taking moments about P removes the unknown tension (zero moment arm), leaving only the hinge force. Moments about H eliminate the hinge force itself; moments about the mid-point and zero net force each contain both unknowns.'))

# MC22 飛機起落架
Wp, Lw, xg = 500, 12, 1.2
fn = Wp * xg / Lw
fm = Wp - fn
Q.append(mc(2,
    r'一架重 500 kN 的飛機停在停機坪上，由鼻輪和主輪承托。鼻輪在主輪前面 12 m，飛機的重心在主輪前面 1.2 m。主輪對飛機的總作用力是多少？',
    r'An aircraft of weight 500 kN is parked on an apron, supported by its nose wheel and main wheels. The nose wheel is 12 m in front of the main wheels and the centre of gravity of the aircraft is 1.2 m in front of the main wheels. What is the total force exerted by the main wheels on the aircraft?',
    kN(fm), [kN(fn), '250 kN', kN(Wp - Wp * xg / (Lw - xg))],
    r'對主輪取力矩：$F_\text{鼻}\times12=500\times1.2$，$F_\text{鼻}=%s$ kN；合力為零：$F_\text{主}=500-%s=%s$ kN。%s kN 是鼻輪的力；250 kN 誤以為平分；%s kN 錯把鼻輪的力臂當作 $12-1.2$ m。' % (f3(fn), f3(fn), f3(fm), f3(fn), f3(Wp - Wp * xg / (Lw - xg))),
    r'Moments about the main wheels: $F_\text{nose}\times12=500\times1.2$, $F_\text{nose}=%s$ kN; zero net force: $F_\text{main}=500-%s=%s$ kN. %s kN is the nose-wheel force; 250 kN wrongly assumes equal sharing; %s kN wrongly takes the moment arm of the nose wheel as $12-1.2$ m.' % (f3(fn), f3(fn), f3(fm), f3(fn), f3(Wp - Wp * xg / (Lw - xg)))))

# MC23 反應板求重心
Lb, rh, rf = 2.0, 380, 300
Wp = rh + rf
xc = rh * Lb / Wp
Q.append(mc(2,
    r'一名學生平躺在一塊長 2.0 m 的輕木板上，木板兩端分別擱在兩個磅上，如圖所示。頭端的磅讀數為 380 N，腳端的磅讀數為 300 N。學生的重心離腳端多遠？',
    r'A student lies flat on a light board 2.0 m long. The two ends of the board rest on two scales, as shown. The scale at the head end reads 380 N and the scale at the feet end reads 300 N. How far is the centre of gravity of the student from the feet end?',
    m_(xc), [m_(Lb - xc), '1.00 m', m_(rf * Lb / rh)],
    r'學生重量 $=380+300=680$ N（合力為零）。對腳端取力矩：$380\times2.0=680x$，$x=%s$ m。%s m 是重心離頭端的距離；1.00 m 是中點；%s m 錯把兩個讀數之比當作距離之比。' % (f3(xc), f3(Lb - xc), f3(rf * Lb / rh)),
    r'Weight of student $=380+300=680$ N (zero net force). Moments about the feet end: $380\times2.0=680x$, $x=%s$ m. %s m is the distance from the head end; 1.00 m is the mid-point; %s m wrongly uses the ratio of the readings as the distance.' % (f3(xc), f3(Lb - xc), f3(rf * Lb / rh)),
    **figs(lambda L: bfig(L, Lb, sups=[('scale', 0.15, WD[L]['scale']), ('scale', 1.85, WD[L]['scale'])],                          dims=[(0.15, 1.85, '2.0 m', 1)], pts=[(0.15, WD[L]['foot']), (1.85, WD[L]['head'])]))))
Q[-1]['zh'] = r'一名學生平躺在一塊輕木板上，木板兩端擱在兩個磅上，兩個支承點相距 2.0 m，如圖所示。頭端的磅讀數為 380 N，腳端的磅讀數為 300 N。學生的重心離腳端的支承點多遠？'
Q[-1]['en'] = r'A student lies flat on a light board whose two ends rest on two scales. The two points of support are 2.0 m apart, as shown. The scale at the head end reads 380 N and the scale at the feet end reads 300 N. How far is the centre of gravity of the student from the point of support at the feet end?'

# MC25 兩人抬梯子（後面的人不在端點）
Ll, Wl, Wbx, xb, xback = 4.0, 120, 300, 1.5, 3.5
Fbk = (Wl * 2.0 + Wbx * xb) / xback
Ffr = Wl + Wbx - Fbk
Fbk_w = (Wl * 2.0 + Wbx * xb) / Ll
Q.append(mc(2,
    r'兩名工人用肩膊抬起一把長 4.0 m、重 120 N 的均勻鋁梯，梯子保持水平。一個重 300 N 的工具箱掛在離梯子前端 1.5 m 處。前面的工人在梯子前端承托，後面的工人在離梯子後端 0.5 m 處承托。前面的工人施加的力是多少？',
    r'Two workers carry a uniform aluminium ladder 4.0 m long and of weight 120 N on their shoulders; the ladder stays horizontal. A toolbox of weight 300 N hangs 1.5 m from the front end. The front worker supports the front end and the back worker supports the ladder 0.5 m from the back end. What force is exerted by the front worker?',
    N(Ffr), [N(Fbk), N(Wl + Wbx - Fbk_w), '210 N'],
    r'對後面工人的承托點取力矩（離前端 3.5 m）：$F_\text{前}\times3.5=120\times1.5+300\times2.0$，$F_\text{前}=%s$ N。%s N 是後面工人的力；%s N 誤以為後面工人在梯子的後端；210 N 誤以為平分。' % (f3(Ffr), f3(Fbk), f3(Wl + Wbx - Fbk_w)),
    r'Take moments about the back worker (3.5 m from the front end): $F_\text{front}\times3.5=120\times1.5+300\times2.0$, $F_\text{front}=%s$ N. %s N is the force by the back worker; %s N wrongly places the back worker at the back end; 210 N wrongly assumes equal sharing.' % (f3(Ffr), f3(Fbk), f3(Wl + Wbx - Fbk_w))))
assert abs(Ffr - (Wl * 1.5 + Wbx * 2.0) / 3.5) < 1e-9

# MC26 米尺兩刀口，伸出端掛重物
Wr, w = 1.2, 0.50
r80 = (Wr * 0.40 + w * 0.85) / 0.70
r10 = Wr + w - r80
Q.append(mc(2,
    r'一把重 1.2 N 的均勻米尺放在 10 cm 和 80 cm 刻度處的兩個刀口上。一個 0.50 N 的砝碼掛在 95 cm 刻度處，米尺保持水平。10 cm 刻度處的刀口對米尺的作用力是多少？',
    r'A uniform metre rule of weight 1.2 N rests on two knife-edges at the 10 cm and 80 cm marks. A 0.50 N mass hangs at the 95 cm mark and the rule stays horizontal. What is the force exerted by the knife-edge at the 10 cm mark on the rule?',
    N(r10), [N(r80), N((Wr + w) / 2), N(Wr * 0.30 / 0.70)],
    r'對 80 cm 刀口取力矩：$R_{10}\times0.70+0.50\times0.15=1.2\times0.30$，$R_{10}=%s$ N。%s N 是 80 cm 刀口的力；0.850 N 誤以為平分；%s N 漏了砝碼。' % (f3(r10), f3(r80), f3(Wr * 0.30 / 0.70)),
    r'Moments about the 80 cm knife-edge: $R_{10}\times0.70+0.50\times0.15=1.2\times0.30$, $R_{10}=%s$ N. %s N is the force at 80 cm; 0.850 N wrongly assumes equal sharing; %s N ignores the mass.' % (f3(r10), f3(r80), f3(Wr * 0.30 / 0.70))))
assert abs(r10 - (1.2 * 0.30 - 0.5 * 0.15) / 0.70) < 1e-9

# MC27 判斷題：伸出端
Q.append(mc(2,
    r'一條輕桿以兩個支承點 X 和 Y 保持水平，一個重物掛在 Y 外側的伸出部分（不在 X 和 Y 之間）。下列哪些陳述正確？\\(1) X 對桿的作用力向下。\\(2) Y 對桿的作用力大於重物的重量。\\(3) 把重物移離 Y 更遠，X 和 Y 的作用力都會增大。',
    r'A light rod is held horizontal by two points of support X and Y. A load hangs from the part of the rod beyond Y (not between X and Y). Which of the following statements are correct?\\(1) The force by X on the rod is downwards.\\(2) The force by Y on the rod is greater than the weight of the load.\\(3) If the load is moved farther from Y, the forces by X and Y both increase.',
    st('123'), [st('12'), st('13'), st('2')],
    r'(1) 對 Y 取力矩：重物產生的力矩須由 X 的力平衡，X 在 Y 的另一邊，所以 X 的力向下。(2) 合力為零：$R_\text{Y}=W+R_\text{X}>W$。(3) 重物離 Y 愈遠，對 Y 的力矩愈大，$R_\text{X}$ 增大，$R_\text{Y}=W+R_\text{X}$ 亦增大。',
    r'(1) Moments about Y: the moment of the load must be balanced by the force at X, which is on the other side of Y, so it acts downwards. (2) Zero net force: $R_\text{Y}=W+R_\text{X}>W$. (3) Moving the load farther from Y increases its moment about Y, so $R_\text{X}$ increases and so does $R_\text{Y}=W+R_\text{X}$.'))

# MC28 由支持力求重物位置
Lb, Wt, ra = 3.0, 900, 600
xa = (Wt - ra) * Lb / Wt
Q.append(mc(2,
    r'一條長 3.0 m 的輕橫樑放在兩端的支架 A 和 B 上。一個重 900 N 的重物放在橫樑上後，支架 A 對橫樑的作用力為 600 N。重物離 A 多遠？',
    r'A light beam 3.0 m long rests on supports A and B at its ends. When a load of 900 N is placed on the beam, the force exerted by support A on the beam is 600 N. How far is the load from A?',
    m_(xa), [m_(Lb - xa), '1.50 m', m_((Wt - ra) / Wt)],
    r'合力為零：$R_\text{B}=900-600=300$ N。對 A 取力矩：$300\times3.0=900x$，$x=%s$ m。$R_\text{A}$ 較大，重物較近 A。%s m 是重物離 B 的距離；1.50 m 是中點；0.333 m 錯把 $\dfrac{R_\text{B}}{W}$ 當作距離（漏乘 3.0 m）。' % (f3(xa), f3(Lb - xa)),
    r'Zero net force: $R_\text{B}=900-600=300$ N. Moments about A: $300\times3.0=900x$, $x=%s$ m. $R_\text{A}$ is larger, so the load is nearer A. %s m is its distance from B; 1.50 m is the mid-point; 0.333 m takes $\dfrac{R_\text{B}}{W}$ as the distance (forgetting to multiply by 3.0 m).' % (f3(xa), f3(Lb - xa))))

# MC29 由支持力求重物重量
d, x, rbv = 1.2, 0.3, 45
Wv = rbv * d / x
Q.append(mc(2,
    r'一塊輕身層板由相距 1.2 m 的兩個支架 A 和 B 承托。一個重 $W$ 的花盆放在 A、B 之間離 A 0.3 m 處，支架 B 對層板的作用力為 45 N。$W$ 是多少？',
    r'A light shelf is supported by two brackets A and B 1.2 m apart. A flower pot of weight $W$ is placed between A and B, 0.3 m from A. The force exerted by bracket B on the shelf is 45 N. What is $W$?',
    N(Wv), [N(rbv * d / (d - x)), N(Wv - rbv), N(rbv * 2)],
    r'對 A 取力矩：$45\times1.2=W\times0.3$，$W=%s$ N。%s N 錯用 0.9 m 作花盆的力臂；%s N 是支架 A 的力；90 N 誤以為兩支架平分。' % (f3(Wv), f3(rbv * d / (d - x)), f3(Wv - rbv)),
    r'Moments about A: $45\times1.2=W\times0.3$, $W=%s$ N. %s N wrongly uses 0.9 m as the moment arm of the pot; %s N is the force by bracket A; 90 N wrongly assumes equal sharing.' % (f3(Wv), f3(rbv * d / (d - x)), f3(Wv - rbv))))

# MC31 鉸鏈＋豎直繩（不在末端），鉸鏈的力向上
Lr, Wr, xr, Wl = 2.0, 60, 1.5, 30
Tt = (Wr * 1.0 + Wl * 2.0) / xr
Fh = Wr + Wl - Tt
Q.append(mc(2,
    r'一條長 2.0 m、重 60 N 的均勻桿左端以鉸鏈連接牆上 H 點，一條豎直的繩繫在離 H 1.5 m 處，一個 30 N 的重物掛在桿的右端，桿保持水平，如圖所示。鉸鏈對桿的作用力是多少？',
    r'A uniform rod 2.0 m long and of weight 60 N is hinged to a wall at H at its left end. A vertical string is tied 1.5 m from H and a 30 N load hangs from the right end. The rod stays horizontal, as shown. What is the force exerted by the hinge on the rod?',
    ('%s N，向上' % f3(Fh), '%s N upwards' % f3(Fh)),
    [('%s N，向下' % f3(Fh), '%s N downwards' % f3(Fh)), ('%s N，向上' % f3(Tt), '%s N upwards' % f3(Tt)), ('%s N，向上' % f3(Wr + Wl), '%s N upwards' % f3(Wr + Wl))],
    r'對 H 取力矩求張力：$T\times1.5=60\times1.0+30\times2.0$，$T=%s$ N。合力為零：$F_\text{H}=60+30-%s=%s$ N，結果為正，即向上。（亦可直接對繩的繫點取力矩：$F_\text{H}\times1.5+30\times0.5=60\times0.5$。）' % (f3(Tt), f3(Tt), f3(Fh)),
    r'Moments about H give the tension: $T\times1.5=60\times1.0+30\times2.0$, $T=%s$ N. Zero net force: $F_\text{H}=60+30-%s=%s$ N, positive, i.e. upwards. (Or take moments about the string: $F_\text{H}\times1.5+30\times0.5=60\times0.5$.)' % (f3(Tt), f3(Tt), f3(Fh)),
    **bf(Lr, sups=[('hinge', 0, 'H'), ('rope', xr, None)], loads=[('hang', Lr, '30 N')], dims=[(0, xr, '1.5 m', 1), (0, Lr, '2.0 m', 2)], width=6.5)))
assert abs(Fh - 10) < 1e-9

# MC32 輕桿鉸鏈的力向下
Lr, xr, Wl = 1.0, 0.4, 50
Tt = Wl * Lr / xr
Fh = Tt - Wl
Q.append(mc(2,
    r'一條長 1.0 m 的輕桿左端以鉸鏈連接牆上 H 點，一條豎直的繩繫在離 H 0.4 m 處把桿吊起，一個 50 N 的重物掛在桿的右端，桿保持水平。鉸鏈對桿的作用力是多少？',
    r'A light rod 1.0 m long is hinged to a wall at H at its left end. A vertical string tied 0.4 m from H holds the rod up and a 50 N load hangs from the right end. The rod stays horizontal. What is the force exerted by the hinge on the rod?',
    ('%s N，向下' % f3(Fh), '%s N downwards' % f3(Fh)),
    [('%s N，向上' % f3(Fh), '%s N upwards' % f3(Fh)), ('%s N，向上' % f3(Tt), '%s N upwards' % f3(Tt)), ('%s N，向下' % f3(Wl), '%s N downwards' % f3(Wl))],
    r'對 H 取力矩：$T\times0.4=50\times1.0$，$T=%s$ N。向上的張力大於重物，合力為零要求鉸鏈的力向下：$F_\text{H}=%s-50=%s$ N。' % (f3(Tt), f3(Tt), f3(Fh)),
    r'Moments about H: $T\times0.4=50\times1.0$, $T=%s$ N. The upward tension exceeds the load, so for zero net force the hinge force must be downwards: $F_\text{H}=%s-50=%s$ N.' % (f3(Tt), f3(Tt), f3(Fh))))

# MC33 鏟沙
Ls, dh, Wsd = 1.2, 0.4, 40
Ffh = Wsd * Ls / dh
Frh = Ffh - Wsd
Q.append(mc(2,
    r'一名工人用一把輕身鏟子鏟起重 40 N 的沙，鏟子保持水平。他的後手在手柄末端，前手在離後手 0.4 m 處，沙的重心離後手 1.2 m。兩手只施加豎直的力。後手施加的力是多少？',
    r'A worker holds a light shovel horizontally with 40 N of sand on it. His rear hand is at the end of the handle and his front hand is 0.4 m from the rear hand. The centre of gravity of the sand is 1.2 m from the rear hand. Both hands apply vertical forces only. What force does the rear hand apply?',
    ('%s N，向下' % f3(Frh), '%s N downwards' % f3(Frh)),
    [('%s N，向上' % f3(Frh), '%s N upwards' % f3(Frh)), ('%s N，向下' % f3(Ffh), '%s N downwards' % f3(Ffh)), ('40 N，向上', '40 N upwards')],
    r'對後手取力矩：$F_\text{前}\times0.4=40\times1.2$，$F_\text{前}=%s$ N（向上）。合力為零：後手的力 $=%s-40=%s$ N，向下。后手壓下手柄，前手作支點承托。' % (f3(Ffh), f3(Ffh), f3(Frh)),
    r'Moments about the rear hand: $F_\text{front}\times0.4=40\times1.2$, $F_\text{front}=%s$ N (up). Zero net force: rear-hand force $=%s-40=%s$ N, downwards. The rear hand presses down while the front hand acts as the support.' % (f3(Ffh), f3(Ffh), f3(Frh))))
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('后手', '後手')

# MC34 符號題
Q.append(mc(2,
    r'一條長 $L$ 的輕橫樑放在兩端的支架 A 和 B 上。一個重 $W$ 的重物放在離 A 的距離為 $x$ 處。支架 A 對橫樑的作用力是多少？',
    r'A light beam of length $L$ rests on supports A and B at its ends. A load of weight $W$ is placed at a distance $x$ from A. What is the force exerted by support A on the beam?',
    r'$\dfrac{W(L-x)}{L}$', [r'$\dfrac{Wx}{L}$', r'$\dfrac{WL}{x}$', r'$\dfrac{Wx}{L-x}$'],
    r'對 B 取力矩：$R_\text{A}L=W(L-x)$，$R_\text{A}=\dfrac{W(L-x)}{L}$。$\dfrac{Wx}{L}$ 是 $R_\text{B}$；其餘兩項的單位雖然正確，但力臂用錯。',
    r'Moments about B: $R_\text{A}L=W(L-x)$, $R_\text{A}=\dfrac{W(L-x)}{L}$. $\dfrac{Wx}{L}$ is $R_\text{B}$; the other two use the wrong moment arms.'))

# MC35 枱面伸出部分放電視
Lt, Wt_, Wtv = 2.0, 150, 90
ra = (Wt_ * 0.7 + Wtv * 1.6) / 1.4
rb = Wt_ + Wtv - ra
rb_w = (Wt_ * 1.0 + Wtv * 0.1) / 2.0
Q.append(mc(2,
    r'一張長 2.0 m 的長枱，枱面均勻、重 150 N，由兩組枱腳 A 和 B 承托，A、B 分別在離左端和右端 0.3 m 處。一部重 90 N 的電視機放在離左端 0.1 m 處（A 的外側），如圖所示。不計枱腳的重量。B 對枱面的作用力是多少？',
    r'A long table has a uniform top 2.0 m long of weight 150 N, supported by legs A and B located 0.3 m from the left and right ends respectively. A television of weight 90 N is placed 0.1 m from the left end (outside A), as shown. Ignore the weight of the legs. What is the force exerted by B on the table top?',
    N(rb), [N(ra), '120 N', N(rb_w)],
    r'對 A 取力矩（消去 $R_\text{A}$）：$R_\text{B}\times1.4+90\times0.2=150\times0.7$，$R_\text{B}=%s$ N。%s N 是 $R_\text{A}$；120 N 誤以為平分；%s N 誤以為枱腳在枱面兩端。' % (f3(rb), f3(ra), f3(rb_w)),
    r'Moments about A (eliminating $R_\text{A}$): $R_\text{B}\times1.4+90\times0.2=150\times0.7$, $R_\text{B}=%s$ N. %s N is $R_\text{A}$; 120 N wrongly assumes equal sharing; %s N wrongly places the legs at the ends.' % (f3(rb), f3(ra), f3(rb_w)),
    **bf(Lt, sups=[('tri', 0.3, 'A'), ('tri', 1.7, 'B')], loads=[('box', 0.1, '90 N', 0.4)],
         dims=[(0, 0.3, '0.3 m', 1), (1.7, 2.0, '0.3 m', 1), (0, 2.0, '2.0 m', 2)])))
assert abs(rb - (150 * 0.7 - 90 * 0.2) / 1.4) < 1e-9

# MC36 不均勻木頭：抬兩端的力
F1, F2 = 600, 400
Q.append(mc(2,
    r'一條不均勻的木頭平放在地上。把較粗的一端稍為抬離地面，須施加 600 N 的豎直向上的力；把較幼的一端稍為抬離地面，須施加 400 N 的豎直向上的力。木頭的重量是多少？',
    r'A non-uniform log lies on the ground. To just lift the thick end off the ground, a vertical upward force of 600 N is needed; to just lift the thin end, a vertical upward force of 400 N is needed. What is the weight of the log?',
    '1000 N', ['500 N', '200 N', '1200 N'],
    r'設木頭長 $L$，重心離粗端 $x$。抬粗端時對幼端取力矩：$600L=W(L-x)$；抬幼端時對粗端取力矩：$400L=Wx$。兩式相加：$1000L=WL$，$W=1000$ N。500 N 是平均值；200 N 是差；1200 N 誤把較大的力加倍。',
    r'Let the length be $L$ and the centre of gravity be $x$ from the thick end. Lifting the thick end, moments about the thin end: $600L=W(L-x)$; lifting the thin end, moments about the thick end: $400L=Wx$. Adding: $1000L=WL$, $W=1000$ N. 500 N is the average; 200 N is the difference; 1200 N doubles the larger force.'))

# MC37 有人在木板上向上拉
Lb, Wb, Fu, xu = 4.0, 200, 50, 1.0
ra = (Wb * 2.0 - Fu * 3.0) / Lb
rb = Wb - Fu - ra
Q.append(mc(2,
    r'一塊長 4.0 m、重 200 N 的均勻木板放在兩端的支架 A 和 B 上。一名學生在離 A 1.0 m 處用一個 50 N 的豎直向上的力拉木板，木板仍然擱在兩個支架上，如圖所示。支架 A 對木板的作用力是多少？',
    r'A uniform plank 4.0 m long and of weight 200 N rests on supports A and B at its ends. A student pulls the plank vertically upwards with a force of 50 N at 1.0 m from A; the plank still rests on both supports, as shown. What is the force exerted by support A on the plank?',
    N(ra), [N(rb), N(Wb / 2 - Fu / 2), N(Wb / 2 + Fu * 3 / 4)],
    r'對 B 取力矩：$R_\text{A}\times4.0+50\times3.0=200\times2.0$，$R_\text{A}=%s$ N。合力為零：$R_\text{B}=200-50-%s=%s$ N。75 N 誤以為向上的拉力平均分擔；%s N 把拉力當作向下。' % (f3(ra), f3(ra), f3(rb), f3(Wb / 2 + Fu * 3 / 4)),
    r'Moments about B: $R_\text{A}\times4.0+50\times3.0=200\times2.0$, $R_\text{A}=%s$ N. Zero net force: $R_\text{B}=200-50-%s=%s$ N. 75 N wrongly shares the pull equally; %s N treats the pull as downwards.' % (f3(ra), f3(ra), f3(rb), f3(Wb / 2 + Fu * 3 / 4)),
    **bf(Lb, sups=[('tri', 0, 'A'), ('tri', Lb, 'B')], loads=[('upf', xu, '50 N')], dims=[(0, xu, '1.0 m', 1), (0, Lb, '4.0 m', 2)])))
assert abs(ra - 62.5) < 1e-9

# MC38 兩件相同包裹
Lb, rav = 2.0, 315
Wp = rav * Lb / 2.5
Q.append(mc(2,
    r'一條長 2.0 m 的輕橫樑放在兩端的支架 A 和 B 上。兩件相同的包裹（每件重 $W$）分別放在離 A 0.5 m 和 1.0 m 處，支架 A 對橫樑的作用力為 315 N。$W$ 是多少？',
    r'A light beam 2.0 m long rests on supports A and B at its ends. Two identical parcels, each of weight $W$, are placed 0.5 m and 1.0 m from A. The force exerted by support A on the beam is 315 N. What is $W$?',
    N(Wp), [N(rav / 2), N(rav * Lb / 1.5), N(rav * Lb / 1.0)],
    r'對 B 取力矩（兩件包裹離 B 1.5 m 及 1.0 m）：$315\times2.0=W\times1.5+W\times1.0$，$W=%s$ N。157.5 N 誤以為兩件包裹的重量全由 A 承托；%s N 錯用離 A 的距離作力臂；%s N 漏了離 A 0.5 m 的包裹。' % (f3(Wp), f3(rav * Lb / 1.5), f3(rav * Lb / 1.0)),
    r'Moments about B (the parcels are 1.5 m and 1.0 m from B): $315\times2.0=W\times1.5+W\times1.0$, $W=%s$ N. 157.5 N wrongly puts both parcels entirely on A; %s N wrongly uses the distances from A as moment arms; %s N ignores the parcel 0.5 m from A.' % (f3(Wp), f3(rav * Lb / 1.5), f3(rav * Lb / 1.0))))
Q[-1]['opts'] = [o if o != N(rav / 2) else '158 N' for o in Q[-1]['opts']]
CHECK[-1] = (Q[-1]['opts'], N(Wp), Q[-1]['answer'])
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('157.5 N', '158 N')
Q[-1]['why_en'] = Q[-1]['why_en'].replace('157.5 N', '158 N')

# MC39 蹺蹺板支點不在中點（均勻板）
Lb, mb, mc_, xp = 4.0, 30, 25, 1.8
# 左端小孩 25 kg（離支點 1.8 m），板重心離支點 0.2 m（在右邊），右邊小孩 m 坐在右端（離支點 2.2 m）
mR = (mc_ * 1.8 - mb * 0.2) / 2.2
FpR = (mb + mc_ + mR) * g
Q.append(mc(2,
    r'一塊長 4.0 m、質量 20 kg 的均勻木板以離左端 1.6 m 的支點承托。一個 30 kg 的沙包放在左端，一個 10 kg 的沙包放在右端，木板保持水平。支點對木板的作用力是多少？（取 $g=9.81$ N kg$^{-1}$）',
    r'A uniform plank 4.0 m long and of mass 20 kg is supported by a pivot 1.6 m from its left end. A 30 kg sandbag is placed at the left end and a 10 kg sandbag at the right end; the plank stays horizontal. What is the force exerted by the pivot on the plank? (Take $g=9.81$ N kg$^{-1}$.)',
    N(60 * g), [N(40 * g), N(20 * g), N(60 * g / 2)],
    r'先檢查平衡：對支點，逆時針 $30g\times1.6=48g$；順時針 $20g\times0.4+10g\times2.4=32g$，不平衡！',
    r'check'))
# 上題數據不平衡，改用平衡數據
Q.pop(); CHECK.pop(); _li[0] -= 1
mb, ml, xp_ = 20, 30, 1.6
mr = (ml * xp_ - mb * (2.0 - xp_)) / (4.0 - xp_)
assert abs(mr - 50 / 3) < 1e-9
mb, ml, xp_ = 20, 24, 1.6
mr = (ml * xp_ - mb * (2.0 - xp_)) / (4.0 - xp_)
assert abs(mr - 12.666666666666666) < 1e-6
# 用：板 20 kg、長 4.0 m、支點離左端 1.5 m；左端 m_L，右端 10 kg；求 m_L 不需要。直接求支點力（已知平衡）
mb, mr_, xp_ = 20, 10, 1.5
ml = (mb * (2.0 - xp_) + mr_ * (4.0 - xp_)) / xp_
assert abs(ml - 23.333333333333332) < 1e-9
Q.append(mc(2,
    r'一塊長 4.0 m、質量 20 kg 的均勻木板以離左端 1.5 m 的支點承托。一個 10 kg 的沙包放在右端，另一個沙包放在左端，木板剛好保持水平。支點對木板的作用力是多少？（取 $g=9.81$ N kg$^{-1}$）',
    r'A uniform plank 4.0 m long and of mass 20 kg is supported by a pivot 1.5 m from its left end. A 10 kg sandbag is placed at the right end and another sandbag at the left end, so that the plank is just horizontal. What is the force exerted by the pivot on the plank? (Take $g=9.81$ N kg$^{-1}$.)',
    N((mb + mr_ + ml) * g), [N((mb + mr_) * g), N((mr_ + ml) * g), N((mb + mr_ + mr_) * g)],
    r'先對支點取力矩求左邊沙包的質量：$m\times1.5=20\times0.5+10\times2.5$，$m=%s$ kg。合力為零：支點的力 $=(20+10+%s)\times9.81=%s$ N。%s N 漏了左邊沙包；%s N 漏了木板；%s N 誤以為左邊沙包也是 10 kg。' % (sf(ml, 3), sf(ml, 3), f3((mb + mr_ + ml) * g), f3((mb + mr_) * g), f3((mr_ + ml) * g), f3((mb + 2 * mr_) * g)),
    r'First take moments about the pivot to find the mass of the left sandbag: $m\times1.5=20\times0.5+10\times2.5$, $m=%s$ kg. Zero net force: force by pivot $=(20+10+%s)\times9.81=%s$ N. %s N omits the left sandbag; %s N omits the plank; %s N wrongly takes the left sandbag as 10 kg.' % (sf(ml, 3), sf(ml, 3), f3((mb + mr_ + ml) * g), f3((mb + mr_) * g), f3((mr_ + ml) * g), f3((mb + 2 * mr_) * g))))

# MC40 招牌以兩條鏈吊起，燈在右端
Ls, Ws, Wl = 2.4, 180, 30
# 鏈在離兩端 0.3 m：P 在 0.3，Q 在 2.1
tq = (Ws * (1.2 - 0.3) + Wl * (2.4 - 0.3)) / 1.8
tp = Ws + Wl - tq
Q.append(mc(2,
    r'一塊長 2.4 m、重 180 N 的均勻招牌以兩條豎直的鏈 P 和 Q 吊起，P、Q 分別繫在離招牌左端和右端 0.3 m 處。一盞重 30 N 的燈掛在招牌的右端，招牌保持水平，如圖所示。鏈 Q 的張力是多少？',
    r'A uniform signboard 2.4 m long and of weight 180 N hangs from two vertical chains P and Q, attached 0.3 m from the left and right ends respectively. A 30 N lamp hangs from the right end of the signboard, which stays horizontal, as shown. What is the tension in chain Q?',
    N(tq), [N(tp), '105 N', N(Ws / 2 + Wl)],
    r'對 P 取力矩：$T_\text{Q}\times1.8=180\times0.9+30\times2.1$，$T_\text{Q}=%s$ N。%s N 是 P 的張力；105 N 誤以為平分；120 N 把燈的重量全加在 Q 上（忽略了燈在 Q 外側的力矩）。' % (f3(tq), f3(tp)),
    r'Moments about P: $T_\text{Q}\times1.8=180\times0.9+30\times2.1$, $T_\text{Q}=%s$ N. %s N is the tension in P; 105 N wrongly assumes equal sharing; 120 N simply adds the lamp to Q (ignoring its moment outside Q).' % (f3(tq), f3(tp)),
    **bf(Ls, sups=[('rope', 0.3, 'P'), ('rope', 2.1, 'Q')], loads=[('hang', 2.4, '30 N')], dims=[(0, 0.3, '0.3 m', 1), (2.1, 2.4, '0.3 m', 1), (0, 2.4, '2.4 m', 2)], width=7.0)))

# MC42 活板門以繩吊在中間
wd, Wd, xr = 0.90, 120, 0.60
Tt = Wd * (wd / 2) / xr
Fh = Wd - Tt
Q.append(mc(2,
    r'一道闊 0.90 m、重 120 N 的均勻活板門一邊以鉸鏈 H 連接地面，門以一條豎直的繩繫在離 H 0.60 m 處，使門保持水平。鉸鏈對門的作用力是多少？',
    r'A uniform trapdoor 0.90 m wide and of weight 120 N is hinged to the floor at H along one edge. A vertical rope tied 0.60 m from H holds the door horizontal. What is the force exerted by the hinge on the door?',
    ('%s N，向上' % f3(Fh), '%s N upwards' % f3(Fh)),
    [('%s N，向上' % f3(Tt), '%s N upwards' % f3(Tt)), ('%s N，向下' % f3(Fh), '%s N downwards' % f3(Fh)), ('60.0 N，向上', '60.0 N upwards')],
    r'對 H 取力矩：$T\times0.60=120\times0.45$，$T=%s$ N。合力為零：$F_\text{H}=120-%s=%s$ N，向上。60.0 N 誤以為鉸鏈與繩平分重量。' % (f3(Tt), f3(Tt), f3(Fh)),
    r'Moments about H: $T\times0.60=120\times0.45$, $T=%s$ N. Zero net force: $F_\text{H}=120-%s=%s$ N, upwards. 60.0 N wrongly assumes the hinge and the rope share equally.' % (f3(Tt), f3(Tt), f3(Fh))))

# MC43 判斷題：選支點
Q.append(mc(2,
    r'一條均勻橫樑放在兩個支架 A 和 B 上，橫樑上放了一個已知重量的箱子。一名學生要求 A 和 B 的作用力。下列哪些方法可以求出兩個作用力？\\(1) 對 A 取力矩求 $R_\text{B}$，再用合力為零求 $R_\text{A}$。\\(2) 對 A 取力矩求 $R_\text{B}$，再對 B 取力矩求 $R_\text{A}$。\\(3) 只用合力為零的條件。',
    r'A uniform beam rests on two supports A and B, with a box of known weight on it. A student wants to find the forces by A and B. Which of the following methods can give both forces?\\(1) Take moments about A to find $R_\text{B}$, then use zero net force to find $R_\text{A}$.\\(2) Take moments about A to find $R_\text{B}$, then take moments about B to find $R_\text{A}$.\\(3) Use the condition of zero net force only.',
    st('12'), [st('1'), st('123'), st('13')],
    r'(1)、(2) 都正確：對其中一個支架取力矩可消去該處的未知力。(3) 錯：合力為零只給出 $R_\text{A}+R_\text{B}=W_\text{總}$ 一條方程，有兩個未知數，不能求出各自的值。',
    r'(1) and (2) both work: taking moments about one support eliminates the unknown force there. (3) is wrong: zero net force gives only one equation, $R_\text{A}+R_\text{B}=W_\text{total}$, with two unknowns.'))

# MC44 一端抬起均勻燈柱：地面的力
Lp, Wp_, Fu = 5.0, 600, None
Q.append(mc(2,
    r'一條重 800 N 的均勻木條平放在地上。一名工人在木條的一端施加豎直向上的力，把這一端稍為抬離地面，另一端仍在地上。此時地面對木條的作用力是多少？（假設地面對木條的力是豎直的。）',
    r'A uniform wooden pole of weight 800 N lies on the ground. A worker applies a vertical upward force at one end and just lifts that end off the ground, while the other end stays on the ground. What is the force exerted by the ground on the pole at this moment? (Assume the force from the ground is vertical.)',
    '400 N', ['800 N', '0 N', '1600 N'],
    r'對着地的一端取力矩：$F\times L=800\times\frac{L}{2}$，$F=400$ N。合力為零：地面的力 $=800-400=400$ N。800 N 漏了工人的力；0 N 誤以為整條木條由工人承托；1600 N 錯把力臂比例倒轉。',
    r'Moments about the end on the ground: $F\times L=800\times\frac{L}{2}$, $F=400$ N. Zero net force: ground force $=800-400=400$ N. 800 N ignores the worker; 0 N wrongly assumes the worker supports everything; 1600 N inverts the ratio of moment arms.'))

# =====================================================================
# MC 難（10）
# =====================================================================
# MC45 兩支架，人走向伸出端：翻側
Lb, Wb, Wm = 3.0, 240, 600
xmax = Wb * 1.0 / Wm
Q.append(mc(3,
    r'一塊長 3.0 m、重 240 N 的均勻木板由兩個支架 A 和 B 承托，A、B 分別在離左端和右端 0.5 m 處，如圖所示。一名重 600 N 的工人由中點慢慢向右行，越過 B。他最多可走到 B 右面多遠，木板仍不會翻側？',
    r'A uniform plank 3.0 m long and of weight 240 N is supported by two supports A and B, 0.5 m from the left and right ends respectively, as shown. A worker of weight 600 N walks slowly from the mid-point to the right, past B. How far to the right of B can he go before the plank tips?',
    m_(xmax), ['0.500 m', '0.200 m', '0.600 m'],
    r'剛要翻側時，木板開始離開 A，$R_\text{A}=0$。對 B 取力矩：$600x=240\times1.0$，$x=%s$ m。0.500 m 是木板的右端，但工人未到端點木板已翻側；0.200 m 錯用 0.5 m 作木板重量的力臂；0.600 m 錯用 1.5 m（重心至木板右端）作木板重量的力臂。' % f3(xmax),
    r'When the plank is about to tip it leaves A, so $R_\text{A}=0$. Moments about B: $600x=240\times1.0$, $x=%s$ m. 0.500 m is the right end, but the plank tips before he gets there; 0.200 m uses 0.5 m as the moment arm of the plank’s weight; 0.600 m uses 1.5 m (centre of gravity to the right end) as that moment arm.' % f3(xmax),
    **bf(Lb, sups=[('tri', 0.5, 'A'), ('tri', 2.5, 'B')], dims=[(0, 0.5, '0.5 m', 1), (2.5, 3.0, '0.5 m', 1), (0, 3.0, '3.0 m', 2)], G=1.5)))
assert sf(xmax, 3) == '0.400'
Q[-1]['opts'] = ['0.500 m' if o == '0.500 m' else o for o in Q[-1]['opts']]
CHECK[-1] = (Q[-1]['opts'], m_(xmax), Q[-1]['answer'])

# MC46 反應板，板有重量
Lb, Wb, rh, rf = 2.0, 250, 520, 330
Wp = rh + rf - Wb
xc = (rh * Lb - Wb * 1.0) / Wp
xw = rh * Lb / (rh + rf)
Q.append(mc(3,
    r'一塊長 2.0 m、重 250 N 的均勻木板兩端擱在兩個磅上。一名學生平躺在木板上，頭端的磅讀數為 520 N，腳端的磅讀數為 330 N。學生的重心離腳端多遠？',
    r'A uniform board 2.0 m long and of weight 250 N rests with its ends on two scales. A student lies flat on the board. The scale at the head end reads 520 N and the scale at the feet end reads 330 N. How far is the centre of gravity of the student from the feet end?',
    m_(xc), [m_(xw), m_(rh * Lb / Wp), m_(Lb - xc)],
    r'學生重量 $=520+330-250=%s$ N。對腳端取力矩：$520\times2.0=250\times1.0+%s\,x$，$x=%s$ m。%s m 漏了木板重量；%s m 漏了木板的力矩；%s m 是離頭端的距離。' % (f3(Wp), f3(Wp), f3(xc), f3(xw), f3(rh * Lb / Wp), f3(Lb - xc)),
    r'Weight of student $=520+330-250=%s$ N. Moments about the feet end: $520\times2.0=250\times1.0+%s\,x$, $x=%s$ m. %s m ignores the board; %s m omits the moment of the board; %s m is the distance from the head end.' % (f3(Wp), f3(Wp), f3(xc), f3(xw), f3(rh * Lb / Wp), f3(Lb - xc))))

# MC47 吊船的繩有最大張力
Lb, Wb, Wm, Tmax = 6.0, 400, 800, 900
xmin = Lb - (Tmax - Wb / 2) * Lb / Wm
Q.append(mc(3,
    r'一個長 6.0 m、重 400 N 的均勻吊船平台以兩端的兩條豎直繩 A 和 B 吊起。每條繩最多只能承受 900 N 的張力。一名重 800 N 的抹窗工人站在平台上。他最近可站在離 A 端多遠處，而繩不會斷？',
    r'A uniform gondola platform 6.0 m long and of weight 400 N hangs from two vertical ropes A and B at its ends. Each rope can withstand a tension of at most 900 N. A window cleaner of weight 800 N stands on the platform. What is the closest distance from end A at which he can stand without breaking a rope?',
    m_(xmin), ['5.25 m', '0 m', '2.25 m'],
    r'A 端張力 $T_\text{A}$ 最大為 900 N。對 B 取力矩：$T_\text{A}\times6.0=400\times3.0+800(6.0-x)$。令 $T_\text{A}=900$：$5400=1200+800(6.0-x)$，$x=%s$ m。5.25 m 是離 B 端的距離；0 m 忽略了繩的限制；2.25 m 誤把平台的全部重量加在繩 A 上。' % f3(xmin),
    r'The tension $T_\text{A}$ is at most 900 N. Moments about B: $T_\text{A}\times6.0=400\times3.0+800(6.0-x)$. Setting $T_\text{A}=900$: $5400=1200+800(6.0-x)$, $x=%s$ m. 5.25 m is the distance from end B; 0 m ignores the limit on the rope; 2.25 m wrongly puts the whole weight of the platform on rope A.' % f3(xmin)))
assert abs(xmin - 0.75) < 1e-9

# MC48 支架位置令兩支持力相等
Lb, Wb, Wl = 4.0, 200, 100
xB = Wb * 2.0 / ((Wb + Wl) / 2)
Q.append(mc(3,
    r'一條長 4.0 m、重 200 N 的均勻橫樑，左端 A 擱在一個支架上，一個 100 N 的重物掛在左端 A。另一個支架 B 應放在離 A 多遠處，兩個支架對橫樑的作用力才相等？',
    r'A uniform beam 4.0 m long and of weight 200 N rests with its left end A on a support, and a 100 N load hangs from end A. How far from A should the second support B be placed so that the two supports exert equal forces on the beam?',
    m_(xB), ['2.00 m', m_((Wb * 2.0 + Wl * 0) / (Wb + Wl)), '4.00 m'],
    r'合力為零：$R_\text{A}+R_\text{B}=300$ N，兩者相等即各 150 N。對 A 取力矩（重物在 A，力矩為零）：$150x=200\times2.0$，$x=%s$ m。2.00 m 是中點；%s m 錯用 300 N 作 $R_\text{B}$；4.00 m 是右端。' % (f3(xB), f3((Wb * 2.0) / (Wb + Wl))),
    r'Zero net force: $R_\text{A}+R_\text{B}=300$ N, so each is 150 N. Moments about A (the load at A has no moment): $150x=200\times2.0$, $x=%s$ m. 2.00 m is the mid-point; %s m wrongly uses 300 N as $R_\text{B}$; 4.00 m is the right end.' % (f3(xB), f3((Wb * 2.0) / (Wb + Wl)))))

# MC49 流動吊機支腳：最大吊重
Wc, xa, dAB, xl = 200, 2.0, 5.0, 8.0
Lmax = Wc * (dAB - xa) / (xl - dAB)
Q.append(mc(3,
    r'一部重 200 kN 的流動吊機以兩個支腳 A 和 B 承托在地上，A、B 相距 5.0 m。吊機（不包括貨物）的重心在 A、B 之間，離 A 2.0 m。吊臂把貨物吊在 B 的外側，貨物與 A 的水平距離為 8.0 m。吊機不翻側的情況下，可吊起的貨物最重是多少？',
    r'A mobile crane of weight 200 kN stands on two outrigger pads A and B, 5.0 m apart. The centre of gravity of the crane (without load) lies between A and B, 2.0 m from A. The jib holds a load beyond B, at a horizontal distance of 8.0 m from A. What is the maximum load the crane can lift without tipping over?',
    kN(Lmax), [kN(Wc * xa / (xl - dAB)), kN(Wc * xa / xl), kN(Wc * (dAB - xa) / xl)],
    r'剛要翻側時吊機繞 B 轉動，A 的作用力為零。對 B 取力矩：$W\times(8.0-5.0)=200\times(5.0-2.0)$，$W=%s$ kN。其餘答案取錯力臂（例如對 A 取力矩而忽略了 B 的力，或把力臂量到 A）。' % f3(Lmax),
    r'When about to tip, the crane turns about B and the force at A becomes zero. Moments about B: $W\times(8.0-5.0)=200\times(5.0-2.0)$, $W=%s$ kN. The other options use the wrong moment arms (e.g. taking moments about A while ignoring the force at B, or measuring distances from A).' % f3(Lmax)))

# MC50 不均勻樹幹求重心
Ll, F1, F2 = 6.0, 700, 500
Wl = F1 + F2
xg = F2 * Ll / Wl
Q.append(mc(3,
    r'一段長 6.0 m 的不均勻樹幹平放在地上。把較粗的一端稍為抬離地面須施加 700 N 的豎直向上的力，把較幼的一端稍為抬離地面須施加 500 N 的豎直向上的力。樹幹的重心離較粗的一端多遠？',
    r'A non-uniform tree trunk 6.0 m long lies on the ground. A vertical upward force of 700 N is needed to just lift the thick end off the ground, and 500 N to just lift the thin end. How far is the centre of gravity of the trunk from the thick end?',
    m_(xg), [m_(Ll - xg), sf(Ll / 2, 3) + ' m', m_(Ll * F2 / F1)],
    r'兩次抬起的力之和 = 重量 $=%d$ N。抬幼端時對粗端取力矩：$500\times6.0=%dx$，$x=%s$ m（重心較近粗端，合理）。%s m 是離幼端的距離；%s m 是中點；%s m 錯用兩個力之比。' % (Wl, Wl, f3(xg), f3(Ll - xg), sf(Ll / 2, 3), f3(Ll * F2 / F1)),
    r'The two lifting forces add up to the weight $=%d$ N. Lifting the thin end, moments about the thick end: $500\times6.0=%dx$, $x=%s$ m (nearer the thick end, as expected). %s m is the distance from the thin end; %s m is the mid-point; %s m uses the ratio of the two forces.' % (Wl, Wl, f3(xg), f3(Ll - xg), sf(Ll / 2, 3), f3(Ll * F2 / F1))))
assert (m_(xg), m_(Ll - xg), sf(Ll / 2, 3), m_(Ll * F2 / F1)) == ('2.50 m', '3.50 m', '3.00', '4.29 m'), (m_(xg), m_(Ll - xg), sf(Ll / 2, 3), m_(Ll * F2 / F1))

# MC51 支架 B 移近中點：判斷
Q.append(mc(3,
    r'一塊均勻木板放在兩個支架 A 和 B 上，A 在左端，B 起初在右端。木板上沒有其他物體。現把支架 B 慢慢移向木板的中點（仍在中點右面）。下列哪些陳述正確？\\(1) $R_\text{A}$ 減小。\\(2) $R_\text{B}$ 增大。\\(3) $R_\text{A}+R_\text{B}$ 保持不變。',
    r'A uniform plank rests on two supports A and B. A is at the left end and B is initially at the right end. Nothing else is on the plank. Support B is now moved slowly towards the mid-point (staying to the right of it). Which of the following statements are correct?\\(1) $R_\text{A}$ decreases.\\(2) $R_\text{B}$ increases.\\(3) $R_\text{A}+R_\text{B}$ stays constant.',
    st('123'), [st('3'), st('12'), st('23')],
    r'設木板長 $L$、重 $W$，B 離 A $x$。對 A 取力矩：$R_\text{B}x=W\frac{L}{2}$，$R_\text{B}=\dfrac{WL}{2x}$，$x$ 減小時 $R_\text{B}$ 增大；$R_\text{A}=W-R_\text{B}$ 減小。合力為零，兩者之和恆等於 $W$。',
    r'Let the plank have length $L$ and weight $W$, with B at distance $x$ from A. Moments about A: $R_\text{B}x=W\frac{L}{2}$, $R_\text{B}=\dfrac{WL}{2x}$, which increases as $x$ decreases; $R_\text{A}=W-R_\text{B}$ decreases. By zero net force, the sum always equals $W$.'))

# MC52 伸出端：螺栓的最大拉力限制
Lb, Wb, a, Fmax = 3.0, 200, 1.0, 1200
# 均勻板，A 螺栓在左端，支架 B 在離 A 1.0 m；人站在右端外側 x 處（離 A）。限制：螺栓向下拉力 ≤ 1200 N
# 對 B：F_A*1.0 + 200*0.5 = W*(3.0-1.0)（人在右端）-> W = (1200+100)/2
Wmax = (Fmax * a + Wb * (Lb / 2 - a)) / (Lb - a)
Q.append(mc(3,
    r'一塊長 3.0 m、重 200 N 的均勻跳板左端以螺栓固定於 A，並在離 A 1.0 m 處擱在支架 B 上。螺栓最多可向跳板施加 1200 N 的向下拉力。站在跳板右端的人最重可以是多少？',
    r'A uniform diving board 3.0 m long and of weight 200 N is fixed by a bolt at its left end A and rests on a support B 1.0 m from A. The bolt can exert a downward pull of at most 1200 N on the board. What is the maximum weight of a person standing at the right end of the board?',
    N(Wmax), [N(Fmax * a / (Lb - a)), N((Fmax * a - Wb * (Lb / 2 - a)) / (Lb - a)), N(Fmax * a / Lb)],
    r'對 B 取力矩（消去 B 的力）：$1200\times1.0+200\times0.5=W\times2.0$，$W=%s$ N。跳板的重心在 B 右面 0.5 m，與人同樣產生順時針力矩，所以人的最大重量較小，但兩者的力矩之和須等於螺栓的力矩：600 N 漏了跳板；550 N 把跳板的力矩方向弄錯；400 N 錯用 3.0 m 作人的力臂。' % f3(Wmax),
    r'Moments about B (eliminating the force at B): $1200\times1.0+200\times0.5=W\times2.0$, $W=%s$ N. Hmm' % f3(Wmax)))
# 修正：板重心在 B 右面 0.5 m，與人同向，故 1200×1.0 = 200×0.5 + W×2.0
Wmax = (Fmax * a - Wb * (Lb / 2 - a)) / (Lb - a)
Q[-1]['opts'] = None
Q.pop(); CHECK.pop(); _li[0] -= 1
Q.append(mc(3,
    r'一塊長 3.0 m、重 200 N 的均勻跳板左端以螺栓固定於 A，並在離 A 1.0 m 處擱在支架 B 上。螺栓最多可向跳板施加 1200 N 的向下拉力。站在跳板右端的人最重可以是多少？',
    r'A uniform diving board 3.0 m long and of weight 200 N is fixed by a bolt at its left end A and rests on a support B 1.0 m from A. The bolt can exert a downward pull of at most 1200 N on the board. What is the maximum weight of a person standing at the right end of the board?',
    N(Wmax), [N(Fmax * a / (Lb - a)), N((Fmax * a + Wb * (Lb / 2 - a)) / (Lb - a)), N(Fmax * a / Lb)],
    r'對 B 取力矩（消去 B 的力）：螺栓的力在 B 左面 1.0 m，產生逆時針力矩；跳板重心及人都在 B 右面，產生順時針力矩。$1200\times1.0=200\times0.5+W\times2.0$，$W=%s$ N。600 N 漏了跳板的重量；650 N 把跳板的力矩放錯一邊；400 N 漏了跳板的重量，又錯用 3.0 m 作人的力臂。' % f3(Wmax),
    r'Moments about B (eliminating the force at B): the bolt force, 1.0 m left of B, gives an anticlockwise moment; the board’s weight and the person, both right of B, give clockwise moments. $1200\times1.0=200\times0.5+W\times2.0$, $W=%s$ N. 600 N ignores the board; 650 N puts the board’s moment on the wrong side; 400 N ignores the board and also uses 3.0 m as the person’s moment arm.' % f3(Wmax),
    **bf(Lb, sups=[('bolt', 0, 'A'), ('tri', a, 'B')], loads=[('d', Lb, '$W$')], dims=[(0, a, '1.0 m', 1), (0, Lb, '3.0 m', 2)], width=7.0)))
assert f3(Wmax) == '550'

# MC53 兩個未知重物
Lb, ra_, rb_ = 3.0, 500, 400
# 重物 P 在離 A 1.0 m，重物 Q 在離 A 2.5 m
# R_B*3 = P*1 + Q*2.5 ; P + Q = 900
Qw = (rb_ * Lb - (ra_ + rb_) * 1.0) / 1.5
Pw = ra_ + rb_ - Qw
Q.append(mc(3,
    r'一條長 3.0 m 的輕橫樑放在兩端的支架 A 和 B 上。兩個重量未知的箱子 X 和 Y 分別放在離 A 1.0 m 和 2.5 m 處。量得 A 和 B 對橫樑的作用力分別為 500 N 和 400 N。箱子 Y 的重量是多少？',
    r'A light beam 3.0 m long rests on supports A and B at its ends. Two boxes X and Y of unknown weights are placed 1.0 m and 2.5 m from A respectively. The forces by A and B on the beam are measured to be 500 N and 400 N. What is the weight of box Y?',
    N(Qw), [N(Pw), '450 N', N(rb_ * Lb / 2.5)],
    r'合力為零：$X+Y=900$ N。對 A 取力矩：$400\times3.0=1.0X+2.5Y$。代入 $X=900-Y$：$1200=900+1.5Y$，$Y=%s$ N，$X=%s$ N。450 N 誤以為兩箱相同；480 N 漏了 X 的力矩。' % (f3(Qw), f3(Pw)),
    r'Zero net force: $X+Y=900$ N. Moments about A: $400\times3.0=1.0X+2.5Y$. Substituting $X=900-Y$: $1200=900+1.5Y$, $Y=%s$ N and $X=%s$ N. 450 N assumes equal boxes; 480 N ignores the moment of X.' % (f3(Qw), f3(Pw))))

# MC54 閘門兩個門鉸：上門鉸的水平力
def gatefig(L, wlab='1.2 m', hlab='1.5 m', w=1.2, hsep=1.5):
    t = WD[L]
    k = 2.6
    Wd, hs = w * k, hsep * k
    y1, y2 = 0.45, 0.45 + hs
    top = y2 + 0.3
    s = PIC + wallv(0, -0.1, top + 0.4, 'left')
    s += r'\node[above,inner sep=3pt] at (0,%.2f) {%s};' % (top + 0.4, t['post'])
    s += r'\draw[thick] (0.12,0.15) rectangle (%.2f,%.2f);' % (Wd, top)
    for f in (0.3, 0.5, 0.7):
        yy = 0.15 + f * (top - 0.15)
        s += r'\draw (0.12,%.2f) -- (%.2f,%.2f);' % (yy, Wd, yy)
    s += r'\draw (0.12,0.15) -- (%.2f,%.2f);' % (Wd, top)
    s += r'\filldraw[fill=white,thick] (0.06,%.2f) circle (0.09) (0.06,%.2f) circle (0.09);' % (y1, y2)
    ul, ll = ('上門鉸', '下門鉸') if L == 'zh' else ('upper hinge', 'lower hinge')
    s += r'\draw[gray] (0.1,%.2f) -- (-0.7,%.2f); \node[left,inner sep=2pt] at (-0.7,%.2f) {%s};' % (y2, y2 + 0.25, y2 + 0.25, ul)
    s += r'\draw[gray] (0.1,%.2f) -- (-0.7,%.2f); \node[left,inner sep=2pt] at (-0.7,%.2f) {%s};' % (y1, y1 - 0.25, y1 - 0.25, ll)
    gx, gy = Wd / 2 + 0.06, (0.15 + top) / 2
    s += r'\fill (%.2f,%.2f) circle (1.8pt); \node[below right,inner sep=2pt,fill=white] at (%.2f,%.2f) {G};' % (gx, gy, gx + 0.05, gy - 0.05)
    s += r'\draw[gray] (0,-0.05) -- (0,-0.6) (%.2f,0.1) -- (%.2f,-0.6);' % (Wd, Wd)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,-0.45) -- (%.2f,-0.45) node[midway,below,inner sep=2pt] {%s};' % (Wd, wlab)
    s += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (Wd + 0.15, y1, Wd + 0.8, y1, Wd + 0.15, y2, Wd + 0.8, y2)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,right,inner sep=2pt] {%s};' % (Wd + 0.65, y1, Wd + 0.65, y2, hlab)
    return s + END


Wg, wg, hh = 300, 1.2, 1.5
Ft = Wg * (wg / 2) / hh
Q.append(mc(3,
    r'一道重 300 N 的均勻閘門闊 1.2 m，以上、下兩個門鉸連接豎直的門柱，兩個門鉸相距 1.5 m，如圖所示。閘門的全部重量由下門鉸承托，上門鉸只對閘門施加水平的力。上門鉸對閘門的水平作用力是多少？',
    r'A uniform gate of weight 300 N and width 1.2 m is attached to a vertical post by an upper hinge and a lower hinge 1.5 m apart, as shown. The whole weight of the gate is supported by the lower hinge, and the upper hinge exerts only a horizontal force on the gate. What is the horizontal force exerted by the upper hinge on the gate?',
    N(Ft), [N(Wg * wg / hh), N(Wg * hh / (wg / 2)), '150 N'],
    r'對下門鉸取力矩（消去下門鉸的豎直及水平力）：$F\times1.5=300\times0.6$，$F=%s$ N（上門鉸把閘門拉向門柱）。240 N 錯用 1.2 m 作重量的力臂；750 N 把力臂倒轉；150 N 誤以為重量平分。' % f3(Ft),
    r'Moments about the lower hinge (eliminating both components of its force): $F\times1.5=300\times0.6$, $F=%s$ N (the upper hinge pulls the gate towards the post). 240 N uses 1.2 m as the moment arm of the weight; 750 N inverts the arms; 150 N wrongly halves the weight.' % f3(Ft),
    **figs(gatefig)))

# =====================================================================
# SQ（30）：易 9、中 15、難 6
# =====================================================================
# SQ1 易：扁擔
Lp, w1, w2 = 1.8, 160, 200
xs = w2 * Lp / (w1 + w2)
Q.append(sq(1,
    r'一名菜販用一枝長 1.8 m 的輕身扁擔挑起兩籮菜。左籮重 160 N，右籮重 200 N，分別掛在扁擔的兩端 P 和 Q。扁擔擱在肩膊上保持水平，如圖所示。',
    r'A vegetable seller carries two baskets with a light shoulder pole 1.8 m long. The left basket weighs 160 N and the right basket weighs 200 N; they hang from the ends P and Q of the pole. The pole rests on his shoulder and stays horizontal, as shown.',
    [P(1, 2, r'求肩膊對扁擔的作用力。', r'Find the force exerted by the shoulder on the pole.',
       r'合力為零：$F=160+200=360$ N (1A)', r'Zero net force: $F=160+200=360$ N (1A)', '1A'),
     P(2, 3, r'求肩膊與 P 的距離。', r'Find the distance between the shoulder and P.',
       r'對肩膊取力矩：$160x=200(1.8-x)$ (1M)\\$x=%s$ m (1A)' % f3(xs), r'Moments about the shoulder: $160x=200(1.8-x)$ (1M)\\$x=%s$ m (1A)' % f3(xs), '1M+1A'),
     P(1, 2, r'若右籮的菜賣去一部分，菜販應把肩膊移向 P 還是 Q，扁擔才可再保持水平？', r'If some vegetables in the right basket are sold, should he move his shoulder towards P or towards Q to keep the pole horizontal?',
       r'移向 P。右籮變輕，肩膊要移近較重的一端（P），兩邊的力矩才相等。(1)', r'Towards P. The right basket becomes lighter, so the shoulder must move nearer the heavier end (P) for the moments to balance. (1)', '1')],
    **bf(Lp, sups=[('up', xs, r'$F$')], loads=[('hang', 0, '160 N'), ('hang', Lp, '200 N')], pts=[(0, 'P', 'above right'), (Lp, 'Q', 'above left')], dims=[(0, Lp, '1.8 m', 1)], width=7.0)))
Q[-1]['fig_zh'] = Q[-1]['fig_en'] = bfig('zh', Lp, loads=[('hang', 0, '160 N'), ('hang', Lp, '200 N')], pts=[(0, 'P', 'above right'), (Lp, 'Q', 'above left')], dims=[(0, Lp, '1.8 m', 1)], width=7.0,
                                        extra=r'\draw[->,very thick] (%.3f,1.3) -- (%.3f,0.08); \node[above,inner sep=2pt] at (%.3f,1.3) {?};' % (xs * 7 / Lp, xs * 7 / Lp, xs * 7 / Lp) if False else '')

# SQ2 易：層板兩支架兩件物件
Lb, wA, xA, wB, xB = 1.5, 40, 0.3, 25, 1.2
rb = (wA * xA + wB * xB) / Lb
ra = wA + wB - rb
Q.append(sq(1,
    r'一塊長 1.5 m 的輕身層板由兩端的支架 A 和 B 承托。一部重 40 N 的打印機放在離 A 0.3 m 處，一疊重 25 N 的紙放在離 A 1.2 m 處，如圖所示。',
    r'A light shelf 1.5 m long is supported by brackets A and B at its two ends. A printer of weight 40 N is placed 0.3 m from A and a stack of paper of weight 25 N is placed 1.2 m from A, as shown.',
    [P(2, 3, r'對 A 取力矩，求支架 B 對層板的作用力 $R_\text{B}$。', r'By taking moments about A, find the force $R_\text{B}$ exerted by bracket B on the shelf.',
       r'$R_\text{B}\times1.5=40\times0.3+25\times1.2$ (1M)\\$R_\text{B}=%s$ N (1A)' % f3(rb), r'$R_\text{B}\times1.5=40\times0.3+25\times1.2$ (1M)\\$R_\text{B}=%s$ N (1A)' % f3(rb), '1M+1A'),
     P(1, 2, r'求支架 A 對層板的作用力 $R_\text{A}$。', r'Find the force $R_\text{A}$ exerted by bracket A on the shelf.',
       r'$R_\text{A}=40+25-%s=%s$ N (1A)' % (f3(rb), f3(ra)), r'$R_\text{A}=40+25-%s=%s$ N (1A)' % (f3(rb), f3(ra)), '1A'),
     P(1, 2, r'解釋為何在 (a) 中選擇對 A 取力矩。', r'Explain why moments are taken about A in (a).',
       r'$R_\text{A}$ 未知，它對 A 的力臂為零，方程中便只有 $R_\text{B}$ 一個未知數。(1)', r'$R_\text{A}$ is unknown; its moment arm about A is zero, so $R_\text{B}$ is the only unknown in the equation. (1)', '1')],
    **bf(Lb, sups=[('tri', 0, 'A'), ('tri', Lb, 'B')], loads=[('box', xA, '40 N'), ('box', xB, '25 N')], dims=[(0, xA, '0.3 m', 1), (0, xB, '1.2 m', 2), (0, Lb, '1.5 m', 3)])))

# SQ3 易：列出力及兩個條件
Q.append(sq(1,
    r'一塊均勻木板放在兩個木馬 X 和 Y 上，一隻貓坐在木板上，木板保持靜止。',
    r'A uniform plank rests on two trestles X and Y. A cat sits on the plank, which remains at rest.',
    [P(2, 3, r'列出作用於木板的所有力，並寫出每個力的方向。', r'List all the forces acting on the plank and state the direction of each.',
       r'木板的重量（向下）；貓對木板的力（向下）；X、Y 對木板的支持力（向上）。（全對 2，漏一項 1）', r'Weight of the plank (down); force by the cat on the plank (down); supporting forces by X and Y on the plank (up). (all correct 2, one missing 1)', '2'),
     P(2, 3, r'木板處於平衡，寫出它必須滿足的兩個條件。', r'The plank is in equilibrium. State the two conditions it must satisfy.',
       r'合力為零（向上的力之和 = 向下的力之和）(1)\\對任何一點，順時針力矩之和 = 逆時針力矩之和（合力矩為零）(1)', r'The net force is zero (total upward force = total downward force) (1)\\About any point, total clockwise moment = total anticlockwise moment (net moment zero) (1)', '1+1')]))

# SQ4 易：輕身長凳
Lb, Wm, x = 1.8, 540, 0.6
rb = Wm * x / Lb
Q.append(sq(1,
    r'公園一張長 1.8 m 的輕身長凳由兩端的凳腳 A 和 B 承托。一名重 540 N 的老人坐在離 A 0.6 m 處，如圖所示。',
    r'A light park bench 1.8 m long is supported by legs A and B at its two ends. An elderly man of weight 540 N sits 0.6 m from A, as shown.',
    [P(2, 3, r'求凳腳 B 對長凳的作用力。', r'Find the force exerted by leg B on the bench.',
       r'對 A 取力矩：$R_\text{B}\times1.8=540\times0.6$ (1M)\\$R_\text{B}=%s$ N (1A)' % f3(rb), r'Moments about A: $R_\text{B}\times1.8=540\times0.6$ (1M)\\$R_\text{B}=%s$ N (1A)' % f3(rb), '1M+1A'),
     P(1, 2, r'求凳腳 A 對長凳的作用力。', r'Find the force exerted by leg A on the bench.',
       r'$R_\text{A}=540-%s=%s$ N (1A)' % (f3(rb), f3(Wm - rb)), r'$R_\text{A}=540-%s=%s$ N (1A)' % (f3(rb), f3(Wm - rb)), '1A'),
     P(1, 2, r'老人移到長凳的中點坐下。寫出兩個凳腳的作用力。', r'The man moves to sit at the mid-point of the bench. State the forces exerted by the two legs.',
       r'兩者相等，各 270 N。(1)', r'They are equal, 270 N each. (1)', '1')],
    **bf(Lb, sups=[('tri', 0, 'A'), ('tri', Lb, 'B')], loads=[('d', x, '540 N')], dims=[(0, x, '0.6 m', 1), (0, Lb, '1.8 m', 2)])))

# SQ5 易：反應板（輕）
Lb, rh, rf = 1.8, 410, 290
Wp = rh + rf
xc = rh * Lb / Wp
Q.append(sq(1,
    r'一名學生用以下方法找出自己的重心位置：把一塊輕木板的兩端擱在兩個磅上（兩個支承點相距 1.8 m），然後平躺在木板上。頭端的磅讀數為 410 N，腳端的磅讀數為 290 N，如圖所示。',
    r'A student locates his centre of gravity as follows: the two ends of a light board rest on two scales (the points of support are 1.8 m apart) and he lies flat on the board. The scale at the head end reads 410 N and that at the feet end reads 290 N, as shown.',
    [P(1, 2, r'求學生的重量。', r'Find the weight of the student.',
       r'$W=410+290=700$ N (1A)', r'$W=410+290=700$ N (1A)', '1A'),
     P(2, 3, r'求學生的重心與腳端支承點的距離。', r'Find the distance of his centre of gravity from the point of support at the feet end.',
       r'對腳端取力矩：$410\times1.8=700x$ (1M)\\$x=%s$ m (1A)' % f3(xc), r'Moments about the feet end: $410\times1.8=700x$ (1M)\\$x=%s$ m (1A)' % f3(xc), '1M+1A'),
     P(1, 2, r'量度期間，學生為何要保持靜止？', r'Why must the student keep still during the measurement?',
       r'他移動時重心位置改變（或木板未處於平衡），磅的讀數會改變，不能用平衡條件計算。(1)', r'If he moves, his centre of gravity shifts (or the board is not in equilibrium), the readings change and the equilibrium conditions cannot be applied. (1)', '1')],
    **figs(lambda L: bfig(L, Lb, sups=[('scale', 0.1, WD[L]['scale']), ('scale', 1.7, WD[L]['scale'])], pts=[(0.1, WD[L]['foot']), (1.7, WD[L]['head'])], dims=[(0.1, 1.7, '1.8 m', 1)]))))

# SQ6 易：兩人抬輕棒
Lb, Wt, xf = 2.0, 300, 0.8
Fb = Wt * xf / Lb
Q.append(sq(1,
    r'兩名學生用一枝長 2.0 m 的輕棒抬起一桶重 300 N 的水，兩人分別在棒的兩端施加豎直向上的力。水桶掛在離前面學生 0.8 m 處。',
    r'Two students carry a bucket of water of weight 300 N on a light pole 2.0 m long. They apply vertical upward forces at the two ends. The bucket hangs 0.8 m from the front student.',
    [P(2, 3, r'求後面的學生施加的力。', r'Find the force applied by the back student.',
       r'對前面學生取力矩：$F_\text{後}\times2.0=300\times0.8$ (1M)\\$F_\text{後}=%s$ N (1A)' % f3(Fb), r'Moments about the front student: $F_\text{back}\times2.0=300\times0.8$ (1M)\\$F_\text{back}=%s$ N (1A)' % f3(Fb), '1M+1A'),
     P(1, 2, r'求前面的學生施加的力。', r'Find the force applied by the front student.',
       r'$300-%s=%s$ N (1A)' % (f3(Fb), f3(Wt - Fb)), r'$300-%s=%s$ N (1A)' % (f3(Fb), f3(Wt - Fb)), '1A'),
     P(1, 2, r'水桶應掛在哪裏，兩人才施加相同的力？', r'Where should the bucket hang so that both students apply equal forces?',
       r'棒的中點（離兩端各 1.0 m）。(1)', r'At the mid-point of the pole (1.0 m from each end). (1)', '1')]))

# SQ7 易：彈簧秤吊米尺
Wr, w, xw = 1.0, 2.0, 0.20
# 彈簧秤 S1 在 0 cm，S2 在 100 cm
s2 = (Wr * 0.5 + w * xw) / 1.0
s1 = Wr + w - s2
Q.append(sq(1,
    r'一把重 1.0 N 的均勻米尺以兩個豎直的彈簧秤 S$_1$ 和 S$_2$ 吊起，S$_1$ 繫在 0 cm 刻度處，S$_2$ 繫在 100 cm 刻度處。一個 2.0 N 的砝碼掛在 20 cm 刻度處，米尺保持水平，如圖所示。',
    r'A uniform metre rule of weight 1.0 N hangs from two vertical spring balances S$_1$ and S$_2$, attached at the 0 cm and 100 cm marks. A 2.0 N mass hangs at the 20 cm mark and the rule stays horizontal, as shown.',
    [P(2, 3, r'求 S$_2$ 的讀數。', r'Find the reading of S$_2$.',
       r'對 0 cm 處取力矩：$S_2\times1.00=1.0\times0.50+2.0\times0.20$ (1M)\\$S_2=%s$ N (1A)' % sf(s2, 2), r'Moments about the 0 cm mark: $S_2\times1.00=1.0\times0.50+2.0\times0.20$ (1M)\\$S_2=%s$ N (1A)' % sf(s2, 2), '1M+1A'),
     P(1, 2, r'求 S$_1$ 的讀數。', r'Find the reading of S$_1$.',
       r'$S_1=3.0-%s=%s$ N (1A)' % (sf(s2, 2), sf(s1, 2)), r'$S_1=3.0-%s=%s$ N (1A)' % (sf(s2, 2), sf(s1, 2)), '1A')],
    **bf(1.0, sups=[('rope', 0, r'S$_1$'), ('rope', 1.0, r'S$_2$')], loads=[('hang', xw, '2.0 N')], dims=[(0, xw, '20 cm', 1), (0, 1.0, '100 cm', 2)], width=7.0)))

# SQ8 易：蹺蹺板
mA, dA, mB = 28, 1.5, 35
dB = mA * dA / mB
Q.append(sq(1,
    r'一塊均勻蹺蹺板質量為 15 kg，以中點的支點承托。質量 28 kg 的小孩 A 坐在支點左面 1.5 m 處，質量 35 kg 的小孩 B 坐在支點右面，蹺蹺板保持水平。（取 $g=9.81$ N kg$^{-1}$）',
    r'A uniform see-saw of mass 15 kg is supported by a pivot at its mid-point. Child A of mass 28 kg sits 1.5 m to the left of the pivot and child B of mass 35 kg sits to the right of the pivot; the see-saw stays horizontal. (Take $g=9.81$ N kg$^{-1}$.)',
    [P(2, 3, r'求 B 與支點的距離。', r'Find the distance between B and the pivot.',
       r'對支點取力矩（蹺蹺板的重量通過支點）：$28g\times1.5=35g\,d$ (1M)\\$d=%s$ m (1A)' % f3(dB), r'Moments about the pivot (the see-saw’s weight acts through it): $28g\times1.5=35g\,d$ (1M)\\$d=%s$ m (1A)' % f3(dB), '1M+1A'),
     P(2, 3, r'求支點對蹺蹺板的作用力。', r'Find the force exerted by the pivot on the see-saw.',
       r'$F=(15+28+35)\times9.81$ (1M)\\$=%s$ N (1A)' % f3(78 * g), r'$F=(15+28+35)\times9.81$ (1M)\\$=%s$ N (1A)' % f3(78 * g), '1M+1A')]))

# SQ9 易：輕桿鉸鏈＋末端豎直繩
Lr, Wl, x = 1.2, 90, 0.8
Tt = Wl * x / Lr
Q.append(sq(1,
    r'一枝長 1.2 m 的輕桿左端以鉸鏈連接牆上 H 點，右端以一條豎直的繩吊着，桿保持水平。一個重 90 N 的花籃掛在離 H 0.8 m 處，如圖所示。',
    r'A light rod 1.2 m long is hinged to a wall at H at its left end and held by a vertical string at its right end; the rod stays horizontal. A flower basket of weight 90 N hangs 0.8 m from H, as shown.',
    [P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
       r'對 H 取力矩：$T\times1.2=90\times0.8$ (1M)\\$T=%s$ N (1A)' % f3(Tt), r'Moments about H: $T\times1.2=90\times0.8$ (1M)\\$T=%s$ N (1A)' % f3(Tt), '1M+1A'),
     P(2, 3, r'求鉸鏈對桿的作用力的大小，並寫出其方向。', r'Find the magnitude of the force exerted by the hinge on the rod and state its direction.',
       r'$F_\text{H}=90-%s=%s$ N (1A)，向上 (1)' % (f3(Tt), f3(Wl - Tt)), r'$F_\text{H}=90-%s=%s$ N (1A), upwards (1)' % (f3(Tt), f3(Wl - Tt)), '1A+1')],
    **bf(Lr, sups=[('hinge', 0, 'H'), ('rope', Lr, None)], loads=[('hang', x, '90 N')], dims=[(0, x, '0.8 m', 1), (0, Lr, '1.2 m', 2)], width=6.5)))

# ---------------- SQ 中（15） ----------------
# SQ10 中：油漆工人＋油漆罐，均勻木板
Lb, Wb, Wm, xm, Wc, xc_ = 5.0, 260, 720, 1.5, 90, 4.2
rb = (Wb * 2.5 + Wm * xm + Wc * xc_) / Lb
ra = Wb + Wm + Wc - rb
Q.append(sq(2,
    r'一塊長 5.0 m、重 260 N 的均勻木板放在兩端的木馬 A 和 B 上。一名重 720 N 的油漆工人站在離 A 1.5 m 處，一罐重 90 N 的油漆放在離 A 4.2 m 處，如圖所示。',
    r'A uniform plank 5.0 m long and of weight 260 N rests on trestles A and B at its two ends. A painter of weight 720 N stands 1.5 m from A and a can of paint of weight 90 N is placed 4.2 m from A, as shown.',
    [P(2, 3, r'求木馬 B 對木板的作用力。', r'Find the force exerted by trestle B on the plank.',
       r'對 A 取力矩：$R_\text{B}\times5.0=260\times2.5+720\times1.5+90\times4.2$ (1M)\\$R_\text{B}=%s$ N (1A)' % f3(rb), r'Moments about A: $R_\text{B}\times5.0=260\times2.5+720\times1.5+90\times4.2$ (1M)\\$R_\text{B}=%s$ N (1A)' % f3(rb), '1M+1A'),
     P(2, 3, r'求木馬 A 對木板的作用力。', r'Find the force exerted by trestle A on the plank.',
       r'$R_\text{A}=260+720+90-%s$ (1M)\\$=%s$ N (1A)' % (f3(rb), f3(ra)), r'$R_\text{A}=260+720+90-%s$ (1M)\\$=%s$ N (1A)' % (f3(rb), f3(ra)), '1M+1A'),
     P(2, 3, r'工人提起油漆罐，慢慢走向 B。描述 $R_\text{A}$ 和 $R_\text{B}$ 的變化，並解釋。', r'The painter picks up the paint can and walks slowly towards B. Describe how $R_\text{A}$ and $R_\text{B}$ change, and explain.',
       r'$R_\text{A}$ 減小，$R_\text{B}$ 增大 (1)；總重量不變，兩者之和不變，但工人對 A 的力矩增大，所以 B 承受較多 (1)。', r'$R_\text{A}$ decreases and $R_\text{B}$ increases (1); the total weight is unchanged so the sum is constant, but the moment of the painter about A increases, so B takes more (1).', '1+1')],
    **bf(Lb, sups=[('tri', 0, 'A'), ('tri', Lb, 'B')], loads=[('d', xm, '720 N'), ('box', xc_, '90 N')], dims=[(0, xm, '1.5 m', 1), (0, xc_, '4.2 m', 2), (0, Lb, '5.0 m', 3)])))

# SQ11 中：伸出部分，螺栓
Lb, a, Wt = 2.5, 1.0, 400
rb = Wt * Lb / a
ra = rb - Wt
Q.append(sq(2,
    r'一枝長 2.5 m 的輕鐵枝水平伸出露台，A 端以螺栓固定在露台地面，鐵枝在離 A 1.0 m 的 B 點擱在露台的欄杆頂上。一盆重 400 N 的盆栽掛在鐵枝的末端，如圖所示。',
    r'A light iron bar 2.5 m long sticks out horizontally from a balcony. End A is bolted to the balcony floor and the bar rests on top of the railing at B, 1.0 m from A. A potted plant of weight 400 N hangs from the free end, as shown.',
    [P(2, 3, r'求欄杆在 B 點對鐵枝的作用力。', r'Find the force exerted by the railing on the bar at B.',
       r'對 A 取力矩：$R_\text{B}\times1.0=400\times2.5$ (1M)\\$R_\text{B}=%s$ N（向上）(1A)' % f3(rb), r'Moments about A: $R_\text{B}\times1.0=400\times2.5$ (1M)\\$R_\text{B}=%s$ N (upwards) (1A)' % f3(rb), '1M+1A'),
     P(2, 3, r'求螺栓在 A 點對鐵枝的作用力的大小，並寫出其方向。', r'Find the magnitude of the force exerted by the bolt on the bar at A and state its direction.',
       r'$R_\text{A}=%s-400=%s$ N (1A)，向下 (1)' % (f3(rb), f3(ra)), r'$R_\text{A}=%s-400=%s$ N (1A), downwards (1)' % (f3(rb), f3(ra)), '1A+1'),
     P(1, 2, r'解釋為何 A 端一定要用螺栓固定，不能只擱在地面上。', r'Explain why end A must be bolted and cannot simply rest on the floor.',
       r'A 須向鐵枝施加向下的拉力以平衡盆栽對 B 的力矩；地面只能向上推，不能向下拉，否則鐵枝會繞 B 翻側。(1)', r'A must pull the bar downwards to balance the moment of the plant about B; a floor can only push up, not pull down, so the bar would tip about B. (1)', '1')],
    **bf(Lb, sups=[('bolt', 0, 'A'), ('tri', a, 'B')], loads=[('hang', Lb, '400 N')], dims=[(0, a, '1.0 m', 1), (0, Lb, '2.5 m', 2)], width=7.0)))

# SQ12 中：飛機貨物
Wp, Lw, xg, Wcg, xcg = 600, 14, 1.4, 50, 6.0
fn0 = Wp * xg / Lw
fn1 = (Wp * xg + Wcg * xcg) / Lw
Q.append(sq(2,
    r'一架重 600 kN 的貨機停在地上，由鼻輪和主輪承托，鼻輪在主輪前面 14 m。貨機（不計貨物）的重心在主輪前面 1.4 m。',
    r'A cargo aircraft of weight 600 kN stands on the ground, supported by its nose wheel and main wheels. The nose wheel is 14 m in front of the main wheels. The centre of gravity of the aircraft (without cargo) is 1.4 m in front of the main wheels.',
    [P(2, 3, r'求鼻輪及主輪對飛機的作用力。', r'Find the forces exerted by the nose wheel and by the main wheels on the aircraft.',
       r'對主輪取力矩：$F_\text{鼻}\times14=600\times1.4$，$F_\text{鼻}=%s$ kN (1A)\\$F_\text{主}=600-%s=%s$ kN (1A)' % (f3(fn0), f3(fn0), f3(Wp - fn0)),
       r'Moments about the main wheels: $F_\text{nose}\times14=600\times1.4$, $F_\text{nose}=%s$ kN (1A)\\$F_\text{main}=600-%s=%s$ kN (1A)' % (f3(fn0), f3(fn0), f3(Wp - fn0)), '1A+1A'),
     P(2, 3, r'把重 50 kN 的貨物放在主輪前面 6.0 m 處，求鼻輪的新作用力。', r'A cargo of weight 50 kN is loaded 6.0 m in front of the main wheels. Find the new force exerted by the nose wheel.',
       r'$F_\text{鼻}\times14=600\times1.4+50\times6.0$ (1M)\\$F_\text{鼻}=%s$ kN (1A)' % f3(fn1), r'$F_\text{nose}\times14=600\times1.4+50\times6.0$ (1M)\\$F_\text{nose}=%s$ kN (1A)' % f3(fn1), '1M+1A'),
     P(1, 2, r'若把同一件貨物改放在主輪後面，鼻輪的作用力會增大、減小還是不變？解釋你的答案。', r'If the same cargo is placed behind the main wheels instead, will the force by the nose wheel increase, decrease or stay the same? Explain your answer.',
       r'減小：貨物對主輪產生相反方向的力矩，抵消部分飛機重量的力矩，鼻輪所需的力矩較小。(1)', r'Decrease: the cargo’s moment about the main wheels is in the opposite sense and cancels part of the aircraft’s moment, so the nose wheel needs to provide less. (1)', '1')]))

# SQ13 中：車過橋
Lb, Wc = 12, 15
xs_ = [0, 3, 6, 9, 12]
Q.append(sq(2,
    r'一條長 12 m 的輕身行車橋兩端由橋墩 A 和 B 承托。一輛重 15 kN 的小貨車由 A 駛向 B。設 $x$ 為小貨車（的重心）與 A 的距離，如圖所示。',
    r'A light road bridge 12 m long is supported by piers A and B at its ends. A van of weight 15 kN travels from A to B. Let $x$ be the distance of (the centre of gravity of) the van from A, as shown.',
    [P(2, 3, r'當 $x=4.0$ m，求 A 和 B 對橋的作用力。', r'When $x=4.0$ m, find the forces exerted by A and B on the bridge.',
       r'對 A 取力矩：$R_\text{B}\times12=15\times4.0$，$R_\text{B}=%s$ kN (1A)\\$R_\text{A}=15-%s=%s$ kN (1A)' % (f3(5.0), f3(5.0), f3(10.0)),
       r'Moments about A: $R_\text{B}\times12=15\times4.0$, $R_\text{B}=%s$ kN (1A)\\$R_\text{A}=15-%s=%s$ kN (1A)' % (f3(5.0), f3(5.0), f3(10.0)), '1A+1A'),
     P(2, 3, r'證明 $R_\text{A}=15-1.25x$（$R_\text{A}$ 以 kN、$x$ 以 m 計）。', r'Show that $R_\text{A}=15-1.25x$ ($R_\text{A}$ in kN, $x$ in m).',
       r'對 B 取力矩：$R_\text{A}\times12=15(12-x)$ (1M)\\$R_\text{A}=15-\dfrac{15}{12}x=15-1.25x$ (1)', r'Moments about B: $R_\text{A}\times12=15(12-x)$ (1M)\\$R_\text{A}=15-\dfrac{15}{12}x=15-1.25x$ (1)', '1M+1'),
     P(1, 2, r'描述 $R_\text{A}$ 對 $x$ 的線圖的形狀。', r'Describe the shape of the graph of $R_\text{A}$ against $x$.',
       r'一條向下傾斜的直線，由 $x=0$ 時的 15 kN 降至 $x=12$ m 時的零。(1)', r'A straight line sloping downwards, from 15 kN at $x=0$ to zero at $x=12$ m. (1)', '1')],
    **bf(Lb, sups=[('tri', 0, 'A'), ('tri', Lb, 'B')], loads=[('box', 4.0, '15 kN')], dims=[(0, 4.0, '$x$', 1), (0, Lb, '12 m', 2)])))

# SQ14 中：均勻桿，鉸鏈＋豎直繩不在末端，預測
Lr, Wr, xr, Wl = 1.6, 40, 1.0, 60
Tt = (Wr * 0.8 + Wl * 1.6) / xr
Fh = Tt - Wr - Wl
Q.append(sq(2,
    r'一枝長 1.6 m、重 40 N 的均勻桿左端以鉸鏈連接牆上 H 點，一條豎直的繩繫在離 H 1.0 m 處把桿吊起，一盞重 60 N 的燈掛在桿的右端，桿保持水平，如圖所示。',
    r'A uniform rod 1.6 m long and of weight 40 N is hinged to a wall at H at its left end. A vertical rope tied 1.0 m from H holds the rod up and a lamp of weight 60 N hangs from the right end. The rod stays horizontal, as shown.',
    [P(2, 3, r'求繩的張力。', r'Find the tension in the rope.',
       r'對 H 取力矩：$T\times1.0=40\times0.8+60\times1.6$ (1M)\\$T=%s$ N (1A)' % f3(Tt), r'Moments about H: $T\times1.0=40\times0.8+60\times1.6$ (1M)\\$T=%s$ N (1A)' % f3(Tt), '1M+1A'),
     P(2, 3, r'求鉸鏈對桿的作用力的大小，並寫出其方向。', r'Find the magnitude of the force exerted by the hinge on the rod and state its direction.',
       r'$F_\text{H}=%s-40-60=%s$ N (1A)，向下 (1)' % (f3(Tt), f3(Fh)), r'$F_\text{H}=%s-40-60=%s$ N (1A), downwards (1)' % (f3(Tt), f3(Fh)), '1A+1'),
     P(2, 3, r'把燈移到繩的繫點正下方，鉸鏈的作用力會變成怎樣？解釋你的答案。', r'The lamp is moved to directly below the point where the rope is tied. What happens to the force exerted by the hinge? Explain your answer.',
       r'對繩的繫點取力矩：燈的力矩為零，只餘桿的重量（在繫點左面 0.2 m）產生力矩，須由鉸鏈向上的力平衡 (1)。$F_\text{H}\times1.0=40\times0.2$，$F_\text{H}=8.0$ N，向上 (1)。', r'Take moments about the rope: the lamp now has no moment; only the rod’s weight (0.2 m left of the rope) does, which must be balanced by an upward hinge force (1). $F_\text{H}\times1.0=40\times0.2$, $F_\text{H}=8.0$ N upwards (1).', '1+1')],
    **bf(Lr, sups=[('hinge', 0, 'H'), ('rope', xr, None)], loads=[('hang', Lr, '60 N')], dims=[(0, xr, '1.0 m', 1), (0, Lr, '1.6 m', 2)], width=6.5)))

# SQ15 中：鏟子
Ls, dh, Wsd = 1.3, 0.5, 35
Ff = Wsd * Ls / dh
Fr = Ff - Wsd
Q.append(sq(2,
    r'一名園丁用一把輕身鏟子托起重 35 N 的泥土，鏟子保持水平。後手在手柄末端 R，前手在離 R 0.5 m 的 F 點，泥土的重心離 R 1.3 m，如圖所示。兩手只施加豎直的力。',
    r'A gardener holds a light spade horizontally with 35 N of soil on it. His rear hand is at the end R of the handle and his front hand is at F, 0.5 m from R. The centre of gravity of the soil is 1.3 m from R, as shown. Both hands apply vertical forces only.',
    [P(2, 3, r'求前手施加的力。', r'Find the force applied by the front hand.',
       r'對 R 取力矩：$F_\text{F}\times0.5=35\times1.3$ (1M)\\$F_\text{F}=%s$ N（向上）(1A)' % f3(Ff), r'Moments about R: $F_\text{F}\times0.5=35\times1.3$ (1M)\\$F_\text{F}=%s$ N (upwards) (1A)' % f3(Ff), '1M+1A'),
     P(2, 3, r'求後手施加的力的大小，並寫出其方向。', r'Find the magnitude of the force applied by the rear hand and state its direction.',
       r'$%s-35=%s$ N (1A)，向下 (1)' % (f3(Ff), f3(Fr)), r'$%s-35=%s$ N (1A), downwards (1)' % (f3(Ff), f3(Fr)), '1A+1'),
     P(1, 2, r'園丁把前手移近鏟頭。這樣做對兩手所需的力有甚麼影響？', r'The gardener moves his front hand nearer the blade. How does this affect the forces needed from his hands?',
       r'前手的力臂增大，泥土對前手的力矩減小，兩手所需的力都減小（較省力）。(1)', r'The moment arm of the front hand increases (and the soil is nearer it), so both hand forces decrease. (1)', '1')],
    **bf(1.5, sups=[('up', dh, r'$F_\text{F}$')], loads=[('d', Ls, '35 N')], pts=[(0, 'R', 'below right'), (dh, 'F', 'above')], dims=[(0, dh, '0.5 m', 1), (0, Ls, '1.3 m', 2)], width=7.5)))

# SQ16 中：長枱，電視機伸出，翻側
Lt, Wtt = 2.2, 180
xA, xB = 0.3, 1.9
# 電視 120 N 放在左端 0.1 m
Wtv, xtv = 120, 0.1
rb = (Wtt * (1.1 - xA) - Wtv * (xA - xtv)) / (xB - xA)
ra = Wtt + Wtv - rb
# 翻側：R_B = 0；最重電視（放在 0 處左端）
Wmax = Wtt * (1.1 - xA) / (xA - 0)
Q.append(sq(2,
    r'一張長枱的枱面長 2.2 m、重 180 N，均勻，由枱腳 A 和 B 承托，A、B 分別在離左端和右端 0.3 m 處。一部重 120 N 的電視機放在離左端 0.1 m 處，如圖所示。不計枱腳的重量。',
    r'A long table has a uniform top 2.2 m long of weight 180 N, supported by legs A and B located 0.3 m from the left and right ends respectively. A television of weight 120 N is placed 0.1 m from the left end, as shown. Ignore the weight of the legs.',
    [P(2, 3, r'對 A 取力矩，求 B 對枱面的作用力。', r'By taking moments about A, find the force exerted by B on the table top.',
       r'$R_\text{B}\times1.6+120\times0.2=180\times0.8$ (1M)\\$R_\text{B}=%s$ N (1A)' % f3(rb), r'$R_\text{B}\times1.6+120\times0.2=180\times0.8$ (1M)\\$R_\text{B}=%s$ N (1A)' % f3(rb), '1M+1A'),
     P(1, 2, r'求 A 對枱面的作用力。', r'Find the force exerted by A on the table top.',
       r'$R_\text{A}=300-%s=%s$ N (1A)' % (f3(rb), f3(ra)), r'$R_\text{A}=300-%s=%s$ N (1A)' % (f3(rb), f3(ra)), '1A'),
     P(2, 3, r'移走電視機後，把一件較重的物件放在枱面的左端，長枱可能會繞 A 翻側。求不會令長枱翻側的物件的最大重量。', r'The television is removed and a heavier object is placed at the left end of the top, so the table may tip about A. Find the maximum weight of the object that will not make the table tip.',
       r'剛要翻側時 $R_\text{B}=0$ (1M)\\對 A：$W\times0.3=180\times0.8$，$W=%s$ N (1A)' % f3(Wmax), r'About to tip: $R_\text{B}=0$ (1M)\\About A: $W\times0.3=180\times0.8$, $W=%s$ N (1A)' % f3(Wmax), '1M+1A')],
    **bf(Lt, sups=[('tri', xA, 'A'), ('tri', xB, 'B')], loads=[('box', xtv, '120 N', 0.4)], dims=[(0, xA, '0.3 m', 1), (xB, Lt, '0.3 m', 1), (0, Lt, '2.2 m', 2)])))

# SQ17 中：不均勻木頭
Ll, F1, F2 = 4.0, 750, 450
Wlog = F1 + F2
xg = F2 * Ll / Wlog
Q.append(sq(2,
    r'一條長 4.0 m 的不均勻木頭平放在地上。工人在粗端 P 施加豎直向上的力，剛好把 P 抬離地面時，力為 750 N。他改在幼端 Q 施加豎直向上的力，剛好把 Q 抬離地面時，力為 450 N。（假設地面對木頭的力是豎直的。）',
    r'A non-uniform log 4.0 m long lies on the ground. A worker applies a vertical upward force at the thick end P; the force needed to just lift P off the ground is 750 N. He then applies a vertical upward force at the thin end Q; the force needed to just lift Q is 450 N. (Assume the force from the ground on the log is vertical.)',
    [P(2, 3, r'設木頭的重量為 $W$，重心 G 與 P 相距 $x$。分別寫出兩次抬起時的力矩方程。', r'Let the weight of the log be $W$ and its centre of gravity G be at a distance $x$ from P. Write down the moment equation for each lift.',
       r'抬 P，對 Q 取力矩：$750\times4.0=W(4.0-x)$ (1)\\抬 Q，對 P 取力矩：$450\times4.0=Wx$ (1)', r'Lifting P, moments about Q: $750\times4.0=W(4.0-x)$ (1)\\Lifting Q, moments about P: $450\times4.0=Wx$ (1)', '1+1'),
     P(2, 3, r'求 $W$ 及 $x$。', r'Find $W$ and $x$.',
       r'兩式相加：$W=750+450=%s$ N (1A)\\$x=\dfrac{450\times4.0}{%s}=%s$ m (1A)' % (f3(Wlog), f3(Wlog), f3(xg)), r'Adding: $W=750+450=%s$ N (1A)\\$x=\dfrac{450\times4.0}{%s}=%s$ m (1A)' % (f3(Wlog), f3(Wlog), f3(xg)), '1A+1A'),
     P(1, 2, r'抬起 P 時，地面對 Q 的作用力是多少？', r'When P is being lifted, what is the force exerted by the ground on Q?',
       r'$%s-750=%s$ N (1A)' % (f3(Wlog), f3(Wlog - F1)), r'$%s-750=%s$ N (1A)' % (f3(Wlog), f3(Wlog - F1)), '1A')]))

# SQ18 中：實驗——米尺兩個彈簧秤，數據表
Wr = 1.5
xs_ = [0.10, 0.30, 0.50, 0.70, 0.90]
w = 2.0
rows_s1 = [Wr * 0.5 + w * (1 - x) for x in xs_]  # 以 S2 為支點：S1×1.0 = ...
rows_s1 = [(Wr * 0.5 + w * (1.0 - x)) / 1.0 for x in xs_]
rows_s2 = [Wr + w - v for v in rows_s1]
Q.append(sq(2,
    r'一名學生用兩個豎直的彈簧秤 S$_1$ 和 S$_2$ 在 0 cm 和 100 cm 刻度處吊起一把均勻米尺，再把一個 2.0 N 的砝碼掛在米尺上不同的位置 $x$（由 0 cm 量起），記錄兩個彈簧秤的讀數，結果如下表。',
    r'A student hangs a uniform metre rule from two vertical spring balances S$_1$ and S$_2$ at the 0 cm and 100 cm marks. A 2.0 N mass is hung at different positions $x$ (measured from the 0 cm mark) and the readings of the balances are recorded as shown in the table.',
    [P(2, 3, r'由表中數據，求米尺的重量。解釋你的方法。', r'Using the data in the table, find the weight of the metre rule. Explain your method.',
       r'合力為零：$S_1+S_2=2.0+W_\text{尺}$ (1)\\每組讀數之和都是 3.5 N，所以 $W_\text{尺}=1.5$ N (1A)', r'Zero net force: $S_1+S_2=2.0+W_\text{rule}$ (1)\\Each pair of readings adds up to 3.5 N, so $W_\text{rule}=1.5$ N (1A)', '1+1A'),
     P(2, 3, r'對 0 cm 刻度處取力矩，證明 $S_2=0.75+2.0x$（$S_2$ 以 N、$x$ 以 m 計）。', r'By taking moments about the 0 cm mark, show that $S_2=0.75+2.0x$ ($S_2$ in N, $x$ in m).',
       r'$S_2\times1.00=1.5\times0.50+2.0x$ (1M)\\$S_2=0.75+2.0x$ (1)', r'$S_2\times1.00=1.5\times0.50+2.0x$ (1M)\\$S_2=0.75+2.0x$ (1)', '1M+1'),
     P(1, 2, r'表中哪一組 S$_2$ 的讀數與 (b) 的關係不符？', r'Which reading of S$_2$ in the table does not agree with the relation in (b)?',
       r'$x=0.70$ m 那一組（應為 2.15 N，表中為 2.35 N）。(1)', r'The one at $x=0.70$ m (should be 2.15 N but is recorded as 2.35 N). (1)', '1')],
    fig=table([(r'$x$ / m', ['%.2f' % x for x in xs_]), (r'S$_1$ 讀數 / N' if True else '', ['%.2f' % v for v in rows_s1]),
               (r'S$_2$ 讀數 / N', ['%.2f' % (v + (0.2 if abs(x - 0.7) < 1e-9 else 0)) for v, x in zip(rows_s2, xs_)])])))
Q[-1].pop('fig')
_tz = table([(r'$x$ / m', ['%.2f' % x for x in xs_]), (r'S$_1$ 讀數 / N', ['%.2f' % v for v in rows_s1]),
             (r'S$_2$ 讀數 / N', ['%.2f' % (v + (0.2 if abs(x - 0.7) < 1e-9 else 0)) for v, x in zip(rows_s2, xs_)])])
_te = table([(r'$x$ / m', ['%.2f' % x for x in xs_]), (r'reading of S$_1$ / N', ['%.2f' % v for v in rows_s1]),
             (r'reading of S$_2$ / N', ['%.2f' % (v + (0.2 if abs(x - 0.7) < 1e-9 else 0)) for v, x in zip(rows_s2, xs_)])], hw=3.4)
Q[-1]['fig_zh'], Q[-1]['fig_en'] = _tz, _te
assert abs(rows_s2[3] - 2.15) < 1e-9
# 修正：(a) 的「每組讀數之和都是 3.5 N」與故意寫錯的一組不符 → 改為「除 x = 0.70 m 一組外」
Q[-1]['parts'][0]['ms_zh'] = r'合力為零：$S_1+S_2=2.0+W_\text{尺}$ (1)\\各組讀數之和都是 3.5 N（$x=0.70$ m 一組除外），所以 $W_\text{尺}=1.5$ N (1A)'
Q[-1]['parts'][0]['ms_en'] = r'Zero net force: $S_1+S_2=2.0+W_\text{rule}$ (1)\\The readings add up to 3.5 N (except at $x=0.70$ m), so $W_\text{rule}=1.5$ N (1A)'

# SQ19 中：招牌兩條鏈＋燈
Ls, Ws, Wl = 3.0, 240, 60
xP, xQ = 0.5, 2.5
tq = (Ws * (1.5 - xP) + Wl * (Ls - xP)) / (xQ - xP)
tp = Ws + Wl - tq
xe = (150 * (xQ - xP) - Ws * (1.5 - xP)) / Wl + xP  # 令 T_Q = 150 N 時燈的位置（離左端）
Q.append(sq(2,
    r'一塊長 3.0 m、重 240 N 的均勻招牌以兩條豎直的鏈 P 和 Q 吊在店舖外，P、Q 分別繫在離左端和右端 0.5 m 處。一盞重 60 N 的射燈掛在招牌的右端，招牌保持水平，如圖所示。',
    r'A uniform signboard 3.0 m long and of weight 240 N hangs outside a shop from two vertical chains P and Q, attached 0.5 m from the left and right ends respectively. A spotlight of weight 60 N hangs from the right end of the signboard, which stays horizontal, as shown.',
    [P(2, 3, r'求鏈 Q 的張力。', r'Find the tension in chain Q.',
       r'對 P 取力矩：$T_\text{Q}\times2.0=240\times1.0+60\times2.5$ (1M)\\$T_\text{Q}=%s$ N (1A)' % f3(tq), r'Moments about P: $T_\text{Q}\times2.0=240\times1.0+60\times2.5$ (1M)\\$T_\text{Q}=%s$ N (1A)' % f3(tq), '1M+1A'),
     P(1, 2, r'求鏈 P 的張力。', r'Find the tension in chain P.',
       r'$T_\text{P}=300-%s=%s$ N (1A)' % (f3(tq), f3(tp)), r'$T_\text{P}=300-%s=%s$ N (1A)' % (f3(tq), f3(tp)), '1A'),
     P(2, 3, r'店主想令兩條鏈的張力相等，應把射燈移到哪裏？', r'The shop owner wants the two chains to have equal tensions. Where should the spotlight be moved to?',
       r'各鏈 150 N；兩條鏈對稱於招牌的重心，射燈必須在重心之下 (1M)，即招牌的中點（離左端 1.5 m）(1A)。', r'Each chain takes 150 N. The chains are symmetrical about the centre of gravity, so the spotlight must be directly below it (1M), i.e. at the mid-point of the signboard (1.5 m from the left end) (1A).', '1M+1A')],
    **bf(Ls, sups=[('rope', xP, 'P'), ('rope', xQ, 'Q')], loads=[('hang', Ls, '60 N')], dims=[(0, xP, '0.5 m', 1), (xQ, Ls, '0.5 m', 1), (0, Ls, '3.0 m', 2)], width=7.0)))
assert abs(xe - 1.5) < 1e-9

# SQ20 中：吊機兩條吊索吊鋼樑
Lb, Wb, x1, x2 = 9.0, 7200, 1.0, 6.0
t1 = Wb * (x2 - 4.5) / (x2 - x1)
t2 = Wb - t1
x2e = 2 * 4.5 - x1
Q.append(sq(2,
    r'一部吊機用兩條豎直的吊索 X 和 Y 吊起一條長 9.0 m、重 7200 N 的均勻鋼樑，鋼樑保持水平。X 繫在離鋼樑左端 1.0 m 處，Y 繫在離左端 6.0 m 處。',
    r'A crane lifts a uniform steel beam 9.0 m long and of weight 7200 N using two vertical slings X and Y; the beam stays horizontal. X is attached 1.0 m from the left end of the beam and Y is attached 6.0 m from the left end.',
    [P(2, 3, r'對 Y 取力矩，求 X 的張力。', r'By taking moments about Y, find the tension in X.',
       r'$T_\text{X}\times5.0=7200\times1.5$ (1M)\\$T_\text{X}=%s$ N (1A)' % f3(t1), r'$T_\text{X}\times5.0=7200\times1.5$ (1M)\\$T_\text{X}=%s$ N (1A)' % f3(t1), '1M+1A'),
     P(1, 2, r'求 Y 的張力。', r'Find the tension in Y.',
       r'$T_\text{Y}=7200-%s=%s$ N (1A)' % (f3(t1), f3(t2)), r'$T_\text{Y}=7200-%s=%s$ N (1A)' % (f3(t1), f3(t2)), '1A'),
     P(2, 3, r'X 的位置不變。Y 應繫在離左端多遠處，兩條吊索的張力才相等？解釋你的答案。', r'X stays where it is. How far from the left end should Y be attached so that the two slings have equal tensions? Explain your answer.',
       r'張力相等時，對重心取力矩，兩條吊索與重心的距離必須相等 (1)；重心離左端 4.5 m，X 在其左面 3.5 m，所以 Y 在離左端 8.0 m 處 (1A)。', r'For equal tensions, taking moments about the centre of gravity shows the slings must be equally far from it (1). G is 4.5 m from the left end and X is 3.5 m to its left, so Y must be 8.0 m from the left end (1A).', '1+1A')]))
assert abs(x2e - 8.0) < 1e-9

# SQ21 中：火車車廂乘客擠在一端
Wc, Lg, xg, Wpp, xpp = 350, 16, 8, 60, 2
ff = (Wc * (Lg - xg) + Wpp * (Lg - xpp)) / Lg
fr = Wc + Wpp - ff
Q.append(sq(2,
    r'一卡重 350 kN 的空地鐵車廂由前、後兩組轉向架承托，兩組轉向架相距 16 m，車廂的重心在兩者的中間。',
    r'An empty MTR carriage of weight 350 kN is supported by a front bogie and a rear bogie 16 m apart. Its centre of gravity is midway between them.',
    [P(1, 2, r'求每組轉向架對空車廂的作用力。', r'Find the force exerted by each bogie on the empty carriage.',
       r'$\dfrac{350}{2}=175$ kN (1A)', r'$\dfrac{350}{2}=175$ kN (1A)', '1A'),
     P(3, 4, r'繁忙時間，總重 60 kN 的乘客擠在車廂前端，他們的重心在前轉向架後 2 m。求前、後轉向架的作用力。', r'At rush hour, passengers of total weight 60 kN crowd near the front of the carriage, with their centre of gravity 2 m behind the front bogie. Find the forces exerted by the front and rear bogies.',
       r'對後轉向架取力矩：$F_\text{前}\times16=350\times8+60\times14$ (1M)\\$F_\text{前}=%s\approx%s$ kN (1A)\\$F_\text{後}=410-%s=%s$ kN (1A)' % (sf(ff, 4), f3(ff), sf(ff, 4), f3(fr)),
       r'Moments about the rear bogie: $F_\text{front}\times16=350\times8+60\times14$ (1M)\\$F_\text{front}=%s\approx%s$ kN (1A)\\$F_\text{rear}=410-%s=%s$ kN (1A)' % (sf(ff, 4), f3(ff), sf(ff, 4), f3(fr)), '1M+1A+1A'),
     P(1, 2, r'解釋為何後轉向架的作用力亦有增加，雖然乘客較近前轉向架。', r'Explain why the force exerted by the rear bogie also increases, even though the passengers are nearer the front bogie.',
       r'乘客在兩組轉向架之間，他們的重量由兩組轉向架分擔，只是前轉向架分擔較多。(1)', r'The passengers are between the bogies, so their weight is shared by both bogies; the front bogie just takes the larger share. (1)', '1')]))

# SQ22 中：均勻木板伸出木馬外，人站在末端
Lb, Wb, Wm = 4.0, 300, 500
xA, xB = 0.0, 3.0
# 人站在右端（伸出 1.0 m）
ra = (Wb * (xB - 2.0) - Wm * (Lb - xB)) / (xB - xA)
Wm2 = 250
ra2 = (Wb * 1.0 - Wm2 * 1.0) / 3.0
rb2 = Wb + Wm2 - ra2
Q.append(sq(2,
    r'一塊長 4.0 m、重 300 N 的均勻木板放在兩個木馬上：木馬 A 在左端，木馬 B 在離左端 3.0 m 處，木板有 1.0 m 伸出 B 外，如圖所示。',
    r'A uniform plank 4.0 m long and of weight 300 N rests on two trestles: trestle A is at the left end and trestle B is 3.0 m from the left end, so 1.0 m of the plank sticks out beyond B, as shown.',
    [P(3, 4, r'一個重 250 N 的小孩站在木板的右端。求 A 和 B 對木板的作用力。', r'A child of weight 250 N stands at the right end of the plank. Find the forces exerted by A and B on the plank.',
       r'對 B 取力矩：$R_\text{A}\times3.0+250\times1.0=300\times1.0$ (1M)\\$R_\text{A}=%s$ N (1A)\\$R_\text{B}=550-%s=%s$ N (1A)' % (f3(ra2), f3(ra2), f3(rb2)),
       r'Moments about B: $R_\text{A}\times3.0+250\times1.0=300\times1.0$ (1M)\\$R_\text{A}=%s$ N (1A)\\$R_\text{B}=550-%s=%s$ N (1A)' % (f3(ra2), f3(ra2), f3(rb2)), '1M+1A+1A'),
     P(2, 3, r'一名重 500 N 的成年人想站在木板的右端。解釋為何木板會翻側。', r'An adult of weight 500 N wants to stand at the right end of the plank. Explain why the plank will tip over.',
       r'對 B：成年人的順時針力矩 $500\times1.0=500$ N m，大於木板重量的逆時針力矩 $300\times1.0=300$ N m (1)。A 只能向上推，不能提供所需的向下的力，所以木板會繞 B 翻側 (1)。', r'About B: the clockwise moment of the adult, $500\times1.0=500$ N m, exceeds the anticlockwise moment of the plank, $300\times1.0=300$ N m (1). A can only push up and cannot provide the downward force needed, so the plank tips about B (1).', '1+1')],
    **bf(Lb, sups=[('tri', xA, 'A'), ('tri', xB, 'B')], dims=[(0, xB, '3.0 m', 1), (xB, Lb, '1.0 m', 1), (0, Lb, '4.0 m', 2)], G=2.0)))
assert ra < 0

# SQ23 中：槓鈴擱在架上
Lbar, Wbar, Wpl = 2.2, 200, 250
# 架鉤 X、Y 在離兩端 0.4 m；左邊有 250 N 槓片在離左端 0.2 m；右邊沒有槓片
xX, xY = 0.4, 1.8
ry = (Wbar * (1.1 - xX) - Wpl * (xX - 0.2)) / (xY - xX)
rx = Wbar + Wpl - ry
Q.append(sq(2,
    r'一枝長 2.2 m、重 200 N 的均勻槓鈴桿水平擱在兩個架鉤 X 和 Y 上，X、Y 分別在離桿左端和右端 0.4 m 處。一名學生只在桿的左面套上一塊重 250 N 的槓片，槓片的重心離左端 0.2 m，右面還未套上槓片，如圖所示。',
    r'A uniform barbell bar 2.2 m long and of weight 200 N rests horizontally on two hooks X and Y of a rack, 0.4 m from the left and right ends respectively. A student has loaded a 250 N plate on the left side only, with its centre of gravity 0.2 m from the left end; the right side has no plate yet, as shown.',
    [P(2, 3, r'對 X 取力矩，求 Y 對桿的作用力。', r'By taking moments about X, find the force exerted by Y on the bar.',
       r'$R_\text{Y}\times1.4+250\times0.2=200\times0.7$ (1M)\\$R_\text{Y}=%s$ N (1A)' % f3(ry), r'$R_\text{Y}\times1.4+250\times0.2=200\times0.7$ (1M)\\$R_\text{Y}=%s$ N (1A)' % f3(ry), '1M+1A'),
     P(1, 2, r'求 X 對桿的作用力。', r'Find the force exerted by X on the bar.',
       r'$R_\text{X}=450-%s=%s$ N (1A)' % (f3(ry), f3(rx)), r'$R_\text{X}=450-%s=%s$ N (1A)' % (f3(ry), f3(rx)), '1A'),
     P(2, 3, r'若左面的槓片重 700 N（位置不變），解釋會發生甚麼事。', r'If the plate on the left weighed 700 N instead (same position), explain what would happen.',
       r'對 X：槓片的逆時針力矩 $700\times0.2=140$ N m，等於桿重量的順時針力矩 $200\times0.7=140$ N m (1)，$R_\text{Y}=0$，桿剛好要繞 X 翻起（右端離開 Y），稍重一點便會翻側 (1)。', r'About X: the plate’s moment $700\times0.2=140$ N m equals the bar’s moment $200\times0.7=140$ N m (1), so $R_\text{Y}=0$ and the bar is just about to tip about X (right end lifting off Y); any heavier and it tips (1).', '1+1')],
    **bf(Lbar, sups=[('tri', xX, 'X'), ('tri', xY, 'Y')], loads=[('box', 0.2, '250 N', 0.35)], dims=[(0, xX, '0.4 m', 1), (xY, Lbar, '0.4 m', 1), (0, Lbar, '2.2 m', 2)])))
assert abs(ry - 64.28571428571429) < 1e-6

# SQ24 中：活板門，繩的位置
wd, Wd = 1.0, 150
x1 = 0.75
T1 = Wd * 0.5 / x1
F1 = Wd - T1
Q.append(sq(2,
    r'一道闊 1.0 m、重 150 N 的均勻活板門一邊以鉸鏈 H 連接地面。一條豎直的繩繫在門上離 H 的距離為 $d$ 處，把門吊至水平。',
    r'A uniform trapdoor 1.0 m wide and of weight 150 N is hinged to the floor at H along one edge. A vertical rope tied at a distance $d$ from H holds the door horizontal.',
    [P(3, 4, r'當 $d=0.75$ m，求繩的張力及鉸鏈對門的作用力（寫出方向）。', r'When $d=0.75$ m, find the tension in the rope and the force exerted by the hinge on the door (state its direction).',
       r'對 H 取力矩：$T\times0.75=150\times0.50$ (1M)\\$T=%s$ N (1A)\\$F_\text{H}=150-%s=%s$ N，向上 (1A)' % (f3(T1), f3(T1), f3(F1)),
       r'Moments about H: $T\times0.75=150\times0.50$ (1M)\\$T=%s$ N (1A)\\$F_\text{H}=150-%s=%s$ N, upwards (1A)' % (f3(T1), f3(T1), f3(F1)), '1M+1A+1A'),
     P(2, 3, r'$d$ 等於多少時，鉸鏈對門的作用力為零？解釋你的答案。', r'For what value of $d$ is the force exerted by the hinge on the door zero? Explain your answer.',
       r'$d=0.50$ m (1A)。繩在門的重心正上方時，張力與重量大小相等、作用線相同，對任何一點的合力矩都為零，不需要鉸鏈施力 (1)。', r'$d=0.50$ m (1A). With the rope directly above the centre of gravity, the tension and the weight are equal and act along the same line, so the net moment is zero and no hinge force is needed (1).', '1A+1')]))

# ---------------- SQ 難（6） ----------------
# SQ25 難：閘門兩個門鉸
Wg, wg, hh = 360, 1.6, 1.2
Ft = Wg * (wg / 2) / hh
Q.append(sq(3,
    r'一道重 360 N、闊 1.6 m 的均勻閘門以上、下兩個門鉸連接豎直的門柱，兩個門鉸相距 1.2 m，如圖所示。閘門的全部重量由下門鉸承托，上門鉸只施加水平的力。',
    r'A uniform gate of weight 360 N and width 1.6 m is attached to a vertical post by an upper hinge and a lower hinge 1.2 m apart, as shown. The whole weight of the gate is supported by the lower hinge, and the upper hinge exerts only a horizontal force.',
    [P(2, 3, r'對下門鉸取力矩，求上門鉸對閘門的水平作用力，並寫出它指向門柱還是離開門柱。', r'By taking moments about the lower hinge, find the horizontal force exerted by the upper hinge on the gate, and state whether it points towards or away from the post.',
       r'$F\times1.2=360\times0.8$ (1M)\\$F=%s$ N，指向門柱（把閘門拉向門柱）(1A)' % f3(Ft), r'$F\times1.2=360\times0.8$ (1M)\\$F=%s$ N, towards the post (pulling the gate towards it) (1A)' % f3(Ft), '1M+1A'),
     P(2, 3, r'寫出下門鉸對閘門的作用力的豎直分量和水平分量（包括方向）。', r'State the vertical and horizontal components (with directions) of the force exerted by the lower hinge on the gate.',
       r'豎直：360 N，向上 (1)\\水平：%s N，離開門柱（合力為零）(1)' % f3(Ft), r'Vertical: 360 N upwards (1)\\Horizontal: %s N away from the post (zero net force) (1)' % f3(Ft), '1+1'),
     P(2, 3, r'解釋為何兩個門鉸相距愈遠，門鉸受的水平力愈小。', r'Explain why the horizontal forces on the hinges are smaller when the hinges are farther apart.',
       r'閘門重量對下門鉸的力矩不變 (1)；兩個門鉸相距愈遠，上門鉸水平力的力臂愈大，所需的水平力愈小（下門鉸的水平分量亦相應減小）(1)。', r'The moment of the gate’s weight about the lower hinge is unchanged (1); a larger separation gives the horizontal hinge force a larger moment arm, so a smaller force is needed (and the lower hinge’s horizontal component falls too) (1).', '1+1')],
    **figs(gatefig, '1.6 m', '1.2 m', 1.6, 1.2)))

# SQ26 難：流動吊機
Wc, dAB, xg_, xl = 240, 6.0, 2.5, 10.0
Wload = 30
# 對 B 取力矩：R_A*6 + W*(10-6) = 240*(6-2.5)
ra = (Wc * (dAB - xg_) - Wload * (xl - dAB)) / dAB
rb = Wc + Wload - ra
Lmax = Wc * (dAB - xg_) / (xl - dAB)
def cranefig(L):
    s = PIC + hatch_h(-0.5, 9.5, -0.6)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0,0) rectangle (5.4,0.9);'
    s += r'\draw[thick] (0.2,-0.6) -- (0.2,0) (5.2,-0.6) -- (5.2,0);'
    s += r'\filldraw[fill=gray!40,draw=black] (-0.05,-0.6) rectangle (0.45,-0.45) (4.95,-0.6) rectangle (5.45,-0.45);'
    s += r'\node[left,inner sep=3pt] at (0.0,-0.3) {A}; \node[right,inner sep=3pt] at (5.4,-0.3) {B};'
    s += r'\draw[line width=2.5pt] (3.8,0.9) -- (8.6,3.4);'
    s += r'\draw[thick] (8.6,3.4) -- (8.6,1.4); \draw[thick,fill=white] (8.2,0.8) rectangle (9.0,1.4); \node at (8.6,1.1) {%s};' % ('貨物' if L == 'zh' else 'load')
    s += r'\fill (2.28,0.45) circle (1.8pt); \node[right,inner sep=3pt] at (2.28,0.45) {G};'
    s += r'\draw[gray] (0.2,-1.15) -- (0.2,-1.55) (2.28,-0.75) -- (2.28,-1.55) (5.2,-1.15) -- (5.2,-1.55); \draw[gray,dashed] (8.6,0.8) -- (8.6,-1.55);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.2,-1.35) -- (2.28,-1.35) node[midway,below,inner sep=2pt] {2.5 m};'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.2,-2.05) -- (5.2,-2.05) node[midway,below,inner sep=2pt] {6.0 m};'
    s += r'\draw[gray] (0.2,-1.55) -- (0.2,-2.25) (5.2,-1.55) -- (5.2,-2.25);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.2,-2.75) -- (8.6,-2.75) node[midway,below,inner sep=2pt] {10.0 m};'
    s += r'\draw[gray] (0.2,-2.25) -- (0.2,-2.95) (8.6,-1.55) -- (8.6,-2.95);'
    return s + END
Q.append(sq(3,
    r'一部重 240 kN 的流動吊機停在地上，以兩個支腳 A 和 B 承托，A、B 相距 6.0 m。吊機（不計貨物）的重心 G 與 A 的水平距離為 2.5 m。吊機吊起一件貨物，貨物與 A 的水平距離為 10.0 m，如圖所示（不按比例）。',
    r'A mobile crane of weight 240 kN stands on two outrigger pads A and B, 6.0 m apart. The horizontal distance between its centre of gravity G (without load) and A is 2.5 m. The crane lifts a load at a horizontal distance of 10.0 m from A, as shown (not to scale).',
    [P(3, 4, r'貨物重 30 kN。求 A 和 B 對吊機的作用力。', r'The load weighs 30 kN. Find the forces exerted by A and B on the crane.',
       r'對 B 取力矩：$R_\text{A}\times6.0+30\times4.0=240\times3.5$ (1M)\\$R_\text{A}=%s$ kN (1A)\\$R_\text{B}=270-%s=%s$ kN (1A)' % (f3(ra), f3(ra), f3(rb)),
       r'Moments about B: $R_\text{A}\times6.0+30\times4.0=240\times3.5$ (1M)\\$R_\text{A}=%s$ kN (1A)\\$R_\text{B}=270-%s=%s$ kN (1A)' % (f3(ra), f3(ra), f3(rb)), '1M+1A+1A'),
     P(3, 4, r'求吊機在這個位置可吊起的最重貨物，並解釋你所用的條件。', r'Find the maximum load the crane can lift in this position and explain the condition you use.',
       r'剛要翻側時吊機繞 B 轉動，A 離開地面，$R_\text{A}=0$ (1)\\$W\times4.0=240\times3.5$ (1M)\\$W=%s$ kN (1A)' % f3(Lmax), r'When about to tip, the crane turns about B and A leaves the ground, so $R_\text{A}=0$ (1)\\$W\times4.0=240\times3.5$ (1M)\\$W=%s$ kN (1A)' % f3(Lmax), '1+1M+1A'),
     P(1, 2, r'建議一個方法，令吊機可吊起更重的貨物而不翻側。', r'Suggest one way to let the crane lift a heavier load without tipping.',
       r'把支腳 B 伸得更遠（或在吊機後部加上平衡重、把貨物吊近一點）。(1)', r'Extend pad B farther out (or add a counterweight at the rear, or bring the load closer). (1)', '1')],
    **figs(cranefig)))

# SQ27 難：吊船繩的限制
Lb, Wb, Wm, Tmax = 5.0, 500, 750, 950
# T_A = 250 + 750(5-x)/5 ≤ 950 → x ≥ ; T_B = 250 + 750x/5 ≤ 950 → x ≤
xmin = Lb - (Tmax - Wb / 2) * Lb / Wm
xmax = (Tmax - Wb / 2) * Lb / Wm
Q.append(sq(3,
    r'一個長 5.0 m、重 500 N 的均勻吊船平台以兩端的豎直繩 A 和 B 吊在大廈外牆。每條繩最多只能承受 950 N 的張力。一名重 750 N 的工人站在平台上離 A 端 $x$ 處。',
    r'A uniform gondola platform 5.0 m long and of weight 500 N hangs outside a building from vertical ropes A and B at its ends. Each rope can withstand a tension of at most 950 N. A worker of weight 750 N stands on the platform at a distance $x$ from end A.',
    [P(2, 3, r'對 B 取力矩，證明繩 A 的張力 $T_\text{A}=1000-150x$（$T_\text{A}$ 以 N、$x$ 以 m 計）。', r'By taking moments about B, show that the tension in rope A is $T_\text{A}=1000-150x$ ($T_\text{A}$ in N, $x$ in m).',
       r'$T_\text{A}\times5.0=500\times2.5+750(5.0-x)$ (1M)\\$T_\text{A}=250+750-150x=1000-150x$ (1)', r'$T_\text{A}\times5.0=500\times2.5+750(5.0-x)$ (1M)\\$T_\text{A}=250+750-150x=1000-150x$ (1)', '1M+1'),
     P(2, 3, r'寫出 $T_\text{B}$ 以 $x$ 表示的式子。', r'Write down an expression for $T_\text{B}$ in terms of $x$.',
       r'合力為零：$T_\text{B}=1250-T_\text{A}$ (1M)\\$=250+150x$ (1A)', r'Zero net force: $T_\text{B}=1250-T_\text{A}$ (1M)\\$=250+150x$ (1A)', '1M+1A'),
     P(2, 3, r'求工人可以安全站立的範圍。', r'Find the range of positions where the worker can stand safely.',
       r'$1000-150x\le950$，$x\ge%s$ m；$250+150x\le950$，$x\le%s$ m (1M)\\工人須站在離 A 端 %s m 至 %s m 之間 (1A)' % (sf(xmin, 2), sf(xmax, 2), sf(xmin, 2), sf(xmax, 2)),
       r'$1000-150x\le950$, $x\ge%s$ m; $250+150x\le950$, $x\le%s$ m (1M)\\He must stand between %s m and %s m from end A (1A)' % (sf(xmin, 2), sf(xmax, 2), sf(xmin, 2), sf(xmax, 2)), '1M+1A')]))
assert abs(xmin - 1 / 3) < 1e-9 and abs(xmax - 14 / 3) < 1e-9
Q[-1]['parts'][2]['ms_zh'] = r'$1000-150x\le950$，$x\ge0.333$ m；$250+150x\le950$，$x\le4.67$ m (1M)\\工人須站在離 A 端 0.333 m 至 4.67 m 之間 (1A)'
Q[-1]['parts'][2]['ms_en'] = r'$1000-150x\le950$, $x\ge0.333$ m; $250+150x\le950$, $x\le4.67$ m (1M)\\He must stand between 0.333 m and 4.67 m from end A (1A)'

# SQ28 難：實驗——兩個磅，砝碼移動
Lb = 2.0
Wb_, Wm_ = 80, 200  # 木板 80 N，重物 200 N
xs_ = [0.4, 0.8, 1.2, 1.6]
rbs = [(Wb_ * 1.0 + Wm_ * x) / Lb for x in xs_]
ras = [Wb_ + Wm_ - v for v in rbs]
def tab28(L):
    if L == 'zh':
        return table([(r'$x$ / m', ['%.1f' % x for x in xs_]), (r'磅 A 讀數 / N', [f3(v) for v in ras]), (r'磅 B 讀數 / N', [f3(v) for v in rbs])], cw=1.3, hw=3.0)
    return table([(r'$x$ / m', ['%.1f' % x for x in xs_]), (r'reading of A / N', [f3(v) for v in ras]), (r'reading of B / N', [f3(v) for v in rbs])], cw=1.3, hw=3.4)
Q.append(sq(3,
    r'一塊長 2.0 m 的均勻木板兩端分別擱在磅 A 和磅 B 上。一名學生把一個重物放在木板上離 A 的距離為 $x$ 處，記錄兩個磅的讀數，結果如下表。木板的重量和重物的重量都未知。',
    r'A uniform board 2.0 m long rests with its ends on scales A and B. A student places a load on the board at a distance $x$ from A and records the readings of the two scales, as shown in the table. The weights of the board and of the load are unknown.',
    [P(2, 3, r'解釋為何每一組讀數之和都相同，並寫出木板和重物的總重量。', r'Explain why each pair of readings has the same sum, and state the total weight of the board and the load.',
       r'木板平衡，合力為零，兩個磅的力之和等於總重量，與重物位置無關 (1)。總重量 = 280 N (1A)', r'The board is in equilibrium, so the two scale forces add up to the total weight whatever the position of the load (1). Total weight = 280 N (1A)', '1+1A'),
     P(2, 3, r'由表中讀數，求重物的重量。', r'Using the readings, find the weight of the load.',
       r'$x$ 每增加 0.4 m，B 的讀數增加 40 N (1M)\\對 A 取力矩：$\Delta R_\text{B}\times2.0=W\Delta x$，$W=\dfrac{40\times2.0}{0.4}=200$ N (1A)', r'For every 0.4 m increase in $x$, the reading of B rises by 40 N (1M)\\Moments about A: $\Delta R_\text{B}\times2.0=W\Delta x$, $W=\dfrac{40\times2.0}{0.4}=200$ N (1A)', '1M+1A'),
     P(2, 3, r'求木板的重量，並用 $x=0.4$ m 的一組讀數驗證你的答案。', r'Find the weight of the board and verify your answer with the readings at $x=0.4$ m.',
       r'木板重量 $=280-200=80$ N (1A)\\對 A 取力矩：$R_\text{B}\times2.0=80\times1.0+200\times0.4=160$，$R_\text{B}=80$ N，與表中讀數相符 (1)', r'Weight of board $=280-200=80$ N (1A)\\Moments about A: $R_\text{B}\times2.0=80\times1.0+200\times0.4=160$, $R_\text{B}=80$ N, agreeing with the table (1)', '1A+1')],
    **figs(tab28)))
assert [f3(v) for v in rbs] == ['80', '120', '160', '200']

# SQ29 難：兩個未知重物＋預測
Lb, ra_, rb_ = 4.0, 560, 640
# 箱 X 在離 A 1.0 m，箱 Y 在離 A 3.0 m
Yw = (rb_ * Lb - (ra_ + rb_) * 1.0) / 2.0
Xw = ra_ + rb_ - Yw
ra_new = (Xw * (Lb - 1.0) + Yw * (Lb - 2.0)) / Lb
Q.append(sq(3,
    r'一條長 4.0 m 的輕橫樑放在兩端的支架 A 和 B 上。兩個重量未知的箱子 X 和 Y 分別放在離 A 1.0 m 和 3.0 m 處。量得 A 和 B 對橫樑的作用力分別為 560 N 和 640 N。',
    r'A light beam 4.0 m long rests on supports A and B at its ends. Two boxes X and Y of unknown weights are placed 1.0 m and 3.0 m from A respectively. The forces exerted by A and B on the beam are measured to be 560 N and 640 N.',
    [P(4, 5, r'利用兩個平衡條件，求 X 和 Y 的重量。', r'Using the two conditions for equilibrium, find the weights of X and Y.',
       r'合力為零：$X+Y=1200$ (1M)\\對 A 取力矩：$640\times4.0=1.0X+3.0Y$ (1M)\\$2560=1200+2.0Y$，$Y=%s$ N (1A)\\$X=%s$ N (1A)' % (f3(Yw), f3(Xw)),
       r'Zero net force: $X+Y=1200$ (1M)\\Moments about A: $640\times4.0=1.0X+3.0Y$ (1M)\\$2560=1200+2.0Y$, $Y=%s$ N (1A)\\$X=%s$ N (1A)' % (f3(Yw), f3(Xw)), '1M+1M+1A+1A'),
     P(2, 3, r'把 Y 移到離 A 2.0 m 處，求 A 的新作用力。', r'Y is moved to 2.0 m from A. Find the new force exerted by A.',
       r'對 B 取力矩：$R_\text{A}\times4.0=%s\times3.0+%s\times2.0$ (1M)\\$R_\text{A}=%s$ N (1A)' % (f3(Xw), f3(Yw), f3(ra_new)),
       r'Moments about B: $R_\text{A}\times4.0=%s\times3.0+%s\times2.0$ (1M)\\$R_\text{A}=%s$ N (1A)' % (f3(Xw), f3(Yw), f3(ra_new)), '1M+1A')],
    **bf(Lb, sups=[('tri', 0, 'A'), ('tri', Lb, 'B')], loads=[('box', 1.0, 'X'), ('box', 3.0, 'Y')], dims=[(0, 1.0, '1.0 m', 1), (0, 3.0, '3.0 m', 2), (0, Lb, '4.0 m', 3)])))
assert f3(Yw) == '680' and f3(Xw) == '520'

# SQ30 難：跳板螺栓的力隨人位置改變
Lb, Wb, a, Fmax = 3.6, 240, 1.2, 1000
# 人重 600 N 離 A x（x > 1.2）；對 B：F_A*1.2 = 240*(1.8-1.2) + 600(x-1.2)
Wp = 600
FA_end = (Wb * (Lb / 2 - a) + Wp * (Lb - a)) / a
xlim = (Fmax * a - Wb * (Lb / 2 - a)) / Wp + a
Q.append(sq(3,
    r'一塊長 3.6 m、重 240 N 的均勻跳板左端以螺栓固定於 A，並在離 A 1.2 m 處擱在支架 B 上。一名重 600 N 的跳水員由 B 走向跳板的右端，如圖所示。',
    r'A uniform diving board 3.6 m long and of weight 240 N is fixed by a bolt at its left end A and rests on a support B 1.2 m from A. A diver of weight 600 N walks from B towards the right end, as shown.',
    [P(3, 4, r'跳水員站在跳板的右端。求螺栓 A 及支架 B 對跳板的作用力（寫出方向）。', r'The diver stands at the right end. Find the forces exerted by bolt A and support B on the board (state their directions).',
       r'對 B 取力矩：$F_\text{A}\times1.2=240\times0.6+600\times2.4$ (1M)\\$F_\text{A}=%s$ N，向下 (1A)\\$F_\text{B}=%s+240+600=%s$ N，向上 (1A)' % (f3(FA_end), f3(FA_end), f3(FA_end + Wb + Wp)),
       r'Moments about B: $F_\text{A}\times1.2=240\times0.6+600\times2.4$ (1M)\\$F_\text{A}=%s$ N downwards (1A)\\$F_\text{B}=%s+240+600=%s$ N upwards (1A)' % (f3(FA_end), f3(FA_end), f3(FA_end + Wb + Wp)), '1M+1A+1A'),
     P(3, 4, r'螺栓最多只可承受 1000 N 的拉力。一名重 600 N 的跳水員可安全走到離 A 多遠處？', r'The bolt can withstand a pull of at most 1000 N. How far from A can a 600 N diver walk safely?',
       r'$1000\times1.2=240\times0.6+600(x-1.2)$ (1M)\\$x-1.2=%s$ (1M)\\$x=%s$ m（未到跳板末端）(1A)' % (f3(xlim - a), f3(xlim)),
       r'$1000\times1.2=240\times0.6+600(x-1.2)$ (1M)\\$x-1.2=%s$ (1M)\\$x=%s$ m (short of the end) (1A)' % (f3(xlim - a), f3(xlim)), '1M+1M+1A')],
    **bf(Lb, sups=[('bolt', 0, 'A'), ('tri', a, 'B')], loads=[('d', 2.8, '600 N')], dims=[(0, a, '1.2 m', 1), (0, Lb, '3.6 m', 2)], width=7.0)))
assert abs(xlim - 2.96) < 1e-9 and abs(FA_end - 1320) < 1e-9

# =====================================================================
# S（20）：易 6、中 10、難 4
# =====================================================================
def S2(diff, marks, lines, zh, en, az, ae, **kw):
    Q.append(s_(diff, marks, lines, zh, en, az, ae, **kw))


# S1 易：窗簾路軌
Lr, Wc, x = 2.0, 30, 0.5
rr = Wc * x / Lr
S2(1, 2, 3,
   r'一條長 2.0 m 的輕身窗簾路軌由兩端的支架承托。拉埋在一邊的窗簾重 30 N，重心在離左端 0.5 m 處。求左、右兩個支架對路軌的作用力。',
   r'A light curtain rail 2.0 m long is supported by brackets at its two ends. The curtain, drawn to one side, weighs 30 N with its centre of gravity 0.5 m from the left end. Find the forces exerted by the left and right brackets on the rail.',
   r'對左支架取力矩：$R_\text{右}\times2.0=30\times0.5$，$R_\text{右}=%s$ N (1A)\\$R_\text{左}=30-%s=%s$ N (1A)' % (f3(rr), f3(rr), f3(Wc - rr)),
   r'Moments about the left bracket: $R_\text{right}\times2.0=30\times0.5$, $R_\text{right}=%s$ N (1A)\\$R_\text{left}=30-%s=%s$ N (1A)' % (f3(rr), f3(rr), f3(Wc - rr)))

# S2 易：蹺蹺板支點的力
S2(1, 2, 2,
   r'一塊質量 25 kg 的均勻蹺蹺板在中點以支點承托。質量 20 kg 和 22 kg 的兩名小孩坐在蹺蹺板上，蹺蹺板保持水平。求支點對蹺蹺板的作用力。（取 $g=9.81$ N kg$^{-1}$）',
   r'A uniform see-saw of mass 25 kg is supported at its mid-point by a pivot. Two children of masses 20 kg and 22 kg sit on it and it stays horizontal. Find the force exerted by the pivot on the see-saw. (Take $g=9.81$ N kg$^{-1}$.)',
   r'合力為零：$F=(25+20+22)\times9.81$ (1M)\\$=%s$ N (1A)' % f3(67 * g),
   r'Zero net force: $F=(25+20+22)\times9.81$ (1M)\\$=%s$ N (1A)' % f3(67 * g))

# S3 易：獨木舟
Lc, Wc, xg = 4.8, 360, 2.0
Fb = Wc * xg / Lc
S2(1, 2, 3,
   r'兩名學生用肩膊在兩端抬起一隻長 4.8 m、重 360 N 的獨木舟，獨木舟保持水平。獨木舟的重心離前端 2.0 m。求兩名學生各自施加的力。',
   r'Two students carry a canoe 4.8 m long and of weight 360 N on their shoulders at its two ends; the canoe stays horizontal. Its centre of gravity is 2.0 m from the front end. Find the force applied by each student.',
   r'對前端取力矩：$F_\text{後}\times4.8=360\times2.0$，$F_\text{後}=%s$ N (1A)\\$F_\text{前}=360-%s=%s$ N (1A)' % (f3(Fb), f3(Fb), f3(Wc - Fb)),
   r'Moments about the front end: $F_\text{back}\times4.8=360\times2.0$, $F_\text{back}=%s$ N (1A)\\$F_\text{front}=360-%s=%s$ N (1A)' % (f3(Fb), f3(Fb), f3(Wc - Fb)))

# S4 易：燈籠吊桿（附圖）
Lr, Wl, x = 1.5, 45, 0.5
tr = Wl * x / Lr
S2(1, 2, 3,
   r'一條長 1.5 m 的輕桿以兩端的豎直繩 P 和 Q 吊起，一個重 45 N 的燈籠掛在離 P 0.5 m 處，如圖所示。求兩條繩的張力。',
   r'A light rod 1.5 m long hangs from vertical strings P and Q at its ends. A lantern of weight 45 N hangs 0.5 m from P, as shown. Find the tensions in the two strings.',
   r'對 P 取力矩：$T_\text{Q}\times1.5=45\times0.5$，$T_\text{Q}=%s$ N (1A)\\$T_\text{P}=45-%s=%s$ N (1A)' % (f3(tr), f3(tr), f3(Wl - tr)),
   r'Moments about P: $T_\text{Q}\times1.5=45\times0.5$, $T_\text{Q}=%s$ N (1A)\\$T_\text{P}=45-%s=%s$ N (1A)' % (f3(tr), f3(tr), f3(Wl - tr)),
   **bf(Lr, sups=[('rope', 0, 'P'), ('rope', Lr, 'Q')], loads=[('hang', x, '45 N')], dims=[(0, x, '0.5 m', 1), (0, Lr, '1.5 m', 2)], width=6.0))

# S5 易：扁擔位置
Lp, w1, w2 = 1.2, 90, 150
xs = w2 * Lp / (w1 + w2)
S2(1, 2, 3,
   r'一枝長 1.2 m 的輕身扁擔兩端分別掛着 90 N 和 150 N 的水桶。肩膊應離 90 N 那一端多遠，扁擔才保持水平？',
   r'A light shoulder pole 1.2 m long carries buckets of 90 N and 150 N at its two ends. How far from the 90 N end should the shoulder be for the pole to stay horizontal?',
   r'對肩膊取力矩：$90x=150(1.2-x)$ (1M)\\$x=%s$ m (1A)' % f3(xs),
   r'Moments about the shoulder: $90x=150(1.2-x)$ (1M)\\$x=%s$ m (1A)' % f3(xs))

# S6 易：輕桿鉸鏈＋末端繩
Lr, Wl, x = 1.0, 70, 0.3
Tt = Wl * x / Lr
S2(1, 2, 3,
   r'一枝長 1.0 m 的輕桿左端以鉸鏈連接牆壁，右端以一條豎直的繩吊着，桿保持水平。一個重 70 N 的物件掛在離鉸鏈 0.3 m 處。求繩的張力及鉸鏈對桿的作用力。',
   r'A light rod 1.0 m long is hinged to a wall at its left end and held by a vertical string at its right end; the rod stays horizontal. An object of weight 70 N hangs 0.3 m from the hinge. Find the tension in the string and the force exerted by the hinge on the rod.',
   r'對鉸鏈取力矩：$T\times1.0=70\times0.3$，$T=%s$ N (1A)\\鉸鏈的力 $=70-%s=%s$ N（向上）(1A)' % (f3(Tt), f3(Tt), f3(Wl - Tt)),
   r'Moments about the hinge: $T\times1.0=70\times0.3$, $T=%s$ N (1A)\\Hinge force $=70-%s=%s$ N (upwards) (1A)' % (f3(Tt), f3(Tt), f3(Wl - Tt)))

# S7 中：均勻橫樑＋重物（附圖）
Lb, Wb, Wt, x = 3.0, 120, 300, 1.0
rb = (Wb * 1.5 + Wt * x) / Lb
S2(2, 3, 4,
   r'一條長 3.0 m、重 120 N 的均勻橫樑放在兩端的支架 A 和 B 上。一個重 300 N 的重物放在離 A 1.0 m 處，如圖所示。求 A 和 B 對橫樑的作用力。',
   r'A uniform beam 3.0 m long and of weight 120 N rests on supports A and B at its ends. A load of 300 N is placed 1.0 m from A, as shown. Find the forces exerted by A and B on the beam.',
   r'對 A 取力矩：$R_\text{B}\times3.0=120\times1.5+300\times1.0$ (1M)\\$R_\text{B}=%s$ N (1A)\\$R_\text{A}=420-%s=%s$ N (1A)' % (f3(rb), f3(rb), f3(Wb + Wt - rb)),
   r'Moments about A: $R_\text{B}\times3.0=120\times1.5+300\times1.0$ (1M)\\$R_\text{B}=%s$ N (1A)\\$R_\text{A}=420-%s=%s$ N (1A)' % (f3(rb), f3(rb), f3(Wb + Wt - rb)),
   **bf(Lb, sups=[('tri', 0, 'A'), ('tri', Lb, 'B')], loads=[('box', x, '300 N')], dims=[(0, x, '1.0 m', 1), (0, Lb, '3.0 m', 2)]))

# S8 中：均勻桿鉸鏈＋末端繩，求鉸鏈的力
Lr, Wr, Wl, x = 2.0, 80, 50, 0.5
Tt = (Wr * 1.0 + Wl * x) / Lr
S2(2, 3, 4,
   r'一枝長 2.0 m、重 80 N 的均勻桿左端以鉸鏈連接牆壁，右端以一條豎直的繩吊着，桿保持水平。一個 50 N 的重物掛在離鉸鏈 0.5 m 處。求鉸鏈對桿的作用力。',
   r'A uniform rod 2.0 m long and of weight 80 N is hinged to a wall at its left end and held by a vertical string at its right end; the rod stays horizontal. A 50 N load hangs 0.5 m from the hinge. Find the force exerted by the hinge on the rod.',
   r'對鉸鏈取力矩：$T\times2.0=80\times1.0+50\times0.5$ (1M)\\$T=%s$ N (1A)\\鉸鏈的力 $=130-%s=%s$ N，向上 (1A)' % (f3(Tt), f3(Tt), f3(Wr + Wl - Tt)),
   r'Moments about the hinge: $T\times2.0=80\times1.0+50\times0.5$ (1M)\\$T=%s$ N (1A)\\Hinge force $=130-%s=%s$ N upwards (1A)' % (f3(Tt), f3(Tt), f3(Wr + Wl - Tt)))
Q[-1]['ans_zh'] = r'對繩的繫點取力矩（消去 $T$）：$F_\text{H}\times2.0=80\times1.0+50\times1.5$ (1M)\\$F_\text{H}=%s$ N (1A)，向上 (1A)' % f3((80 + 75) / 2)
Q[-1]['ans_en'] = r'Take moments about the string (eliminating $T$): $F_\text{H}\times2.0=80\times1.0+50\times1.5$ (1M)\\$F_\text{H}=%s$ N (1A), upwards (1A)' % f3((80 + 75) / 2)
assert abs((80 + 75) / 2 - (Wr + Wl - Tt)) < 1e-9

# S9 中：伸出部分
Lb, a, Wt = 1.8, 0.6, 50
rb = Wt * Lb / a
S2(2, 3, 4,
   r'一塊長 1.8 m 的輕木板水平伸出窗台，A 端以釘固定，木板在離 A 0.6 m 的 B 點擱在窗台邊上。一盆重 50 N 的花放在木板的末端。求 B 對木板的作用力，以及釘在 A 對木板的作用力（寫出方向）。',
   r'A light board 1.8 m long sticks out horizontally from a window sill. End A is nailed down and the board rests on the edge of the sill at B, 0.6 m from A. A flower pot of weight 50 N is placed at the free end. Find the force exerted by B on the board and the force exerted by the nail at A (state its direction).',
   r'對 A 取力矩：$R_\text{B}\times0.6=50\times1.8$，$R_\text{B}=%s$ N（向上）(1M+1A)\\$R_\text{A}=%s-50=%s$ N，向下 (1A)' % (f3(rb), f3(rb), f3(rb - Wt)),
   r'Moments about A: $R_\text{B}\times0.6=50\times1.8$, $R_\text{B}=%s$ N (upwards) (1M+1A)\\$R_\text{A}=%s-50=%s$ N downwards (1A)' % (f3(rb), f3(rb), f3(rb - Wt)))

# S10 中：反應板
Lb, rh, rf = 2.2, 450, 370
Wp = rh + rf
xc = rh * Lb / Wp
S2(2, 3, 4,
   r'一名運動員平躺在一塊輕木板上，木板兩端擱在兩個磅上，兩個支承點相距 2.2 m。頭端的磅讀數為 450 N，腳端的磅讀數為 370 N。求運動員的重量及他的重心與腳端支承點的距離。',
   r'An athlete lies flat on a light board whose ends rest on two scales; the points of support are 2.2 m apart. The scale at the head end reads 450 N and that at the feet end reads 370 N. Find the weight of the athlete and the distance of his centre of gravity from the point of support at the feet end.',
   r'$W=450+370=820$ N (1A)\\對腳端取力矩：$450\times2.2=820x$ (1M)\\$x=%s$ m (1A)' % f3(xc),
   r'$W=450+370=820$ N (1A)\\Moments about the feet end: $450\times2.2=820x$ (1M)\\$x=%s$ m (1A)' % f3(xc))

# S11 中：不均勻木頭
Ll, Wlog, Fthin = 6.0, 900, 350
Fthick = Wlog - Fthin
xg = Fthin * Ll / Wlog
S2(2, 3, 4,
   r'一條長 6.0 m、重 900 N 的不均勻木頭平放在地上。把幼端稍為抬離地面須施加 350 N 的豎直向上的力。求 (i) 把粗端稍為抬離地面所需的豎直向上的力；(ii) 木頭的重心與粗端的距離。',
   r'A non-uniform log 6.0 m long and of weight 900 N lies on the ground. A vertical upward force of 350 N is needed to just lift the thin end off the ground. Find (i) the vertical upward force needed to just lift the thick end off the ground; (ii) the distance of the centre of gravity of the log from the thick end.',
   r'(i) 兩次抬起的力之和等於重量：$900-350=%s$ N (1A)\\(ii) 抬幼端時對粗端取力矩：$350\times6.0=900x$ (1M)，$x=%s$ m (1A)' % (f3(Fthick), f3(xg)),
   r'(i) The two lifting forces add up to the weight: $900-350=%s$ N (1A)\\(ii) Lifting the thin end, moments about the thick end: $350\times6.0=900x$ (1M), $x=%s$ m (1A)' % (f3(Fthick), f3(xg)))

# S12 中：行人橋兩人
Lb, w1, x1, w2, x2 = 8.0, 650, 2.0, 750, 5.0
rb = (w1 * x1 + w2 * x2) / Lb
S2(2, 3, 4,
   r'一條長 8.0 m 的輕身行人橋兩端由橋墩 A 和 B 承托。一名重 650 N 的行人站在離 A 2.0 m 處，另一名重 750 N 的行人站在離 A 5.0 m 處。求兩個橋墩對橋的作用力。',
   r'A light footbridge 8.0 m long is supported by piers A and B at its ends. A pedestrian of weight 650 N stands 2.0 m from A and another of weight 750 N stands 5.0 m from A. Find the forces exerted by the two piers on the bridge.',
   r'對 A 取力矩：$R_\text{B}\times8.0=650\times2.0+750\times5.0$ (1M)\\$R_\text{B}=%s$ N (1A)\\$R_\text{A}=1400-%s=%s$ N (1A)' % (f3(rb), f3(rb), f3(1400 - rb)),
   r'Moments about A: $R_\text{B}\times8.0=650\times2.0+750\times5.0$ (1M)\\$R_\text{B}=%s$ N (1A)\\$R_\text{A}=1400-%s=%s$ N (1A)' % (f3(rb), f3(rb), f3(1400 - rb)))
assert f3(rb) == '631' and f3(1400 - rb) == '769'

# S13 中：鋼琴兩部手推車
Wp_, d, xg = 2400, 1.4, 0.5
Fb = Wp_ * xg / d
S2(2, 3, 4,
   r'搬運工人把一部重 2400 N 的鋼琴放在兩部小手推車上搬運，兩部手推車與鋼琴的接觸點相距 1.4 m。鋼琴的重心與前面手推車的接觸點的水平距離為 0.5 m。求兩部手推車對鋼琴的作用力。',
   r'Removal workers move a piano of weight 2400 N on two small dollies. The points where the dollies touch the piano are 1.4 m apart. The horizontal distance between the centre of gravity of the piano and the front dolly is 0.5 m. Find the forces exerted by the two dollies on the piano.',
   r'對前面手推車取力矩：$F_\text{後}\times1.4=2400\times0.5$ (1M)\\$F_\text{後}=%s$ N (1A)\\$F_\text{前}=2400-%s=%s$ N (1A)' % (f3(Fb), f3(Fb), f3(Wp_ - Fb)),
   r'Moments about the front dolly: $F_\text{back}\times1.4=2400\times0.5$ (1M)\\$F_\text{back}=%s$ N (1A)\\$F_\text{front}=2400-%s=%s$ N (1A)' % (f3(Fb), f3(Fb), f3(Wp_ - Fb)))

# S14 中：書枱＋電腦屏幕（附圖）
Lb, Wb, Wm, x = 1.6, 120, 60, 0.4
rr = (Wb * 0.8 + Wm * x) / Lb
S2(2, 3, 4,
   r'一張書枱的枱面長 1.6 m、重 120 N，均勻，由兩端的枱腳 P 和 Q 承托。一部重 60 N 的電腦屏幕放在離 P 0.4 m 處，如圖所示。不計枱腳的重量。求 P 和 Q 對枱面的作用力。',
   r'A desk has a uniform top 1.6 m long of weight 120 N, supported by legs P and Q at its two ends. A computer monitor of weight 60 N is placed 0.4 m from P, as shown. Ignore the weight of the legs. Find the forces exerted by P and Q on the top.',
   r'對 P 取力矩：$R_\text{Q}\times1.6=120\times0.8+60\times0.4$ (1M)\\$R_\text{Q}=%s$ N (1A)\\$R_\text{P}=180-%s=%s$ N (1A)' % (f3(rr), f3(rr), f3(180 - rr)),
   r'Moments about P: $R_\text{Q}\times1.6=120\times0.8+60\times0.4$ (1M)\\$R_\text{Q}=%s$ N (1A)\\$R_\text{P}=180-%s=%s$ N (1A)' % (f3(rr), f3(rr), f3(180 - rr)),
   **bf(Lb, sups=[('tri', 0, 'P'), ('tri', Lb, 'Q')], loads=[('box', x, '60 N')], dims=[(0, x, '0.4 m', 1), (0, Lb, '1.6 m', 2)]))

# S15 中：輕型飛機求重心
Wa, d, Fn = 12, 2.0, 1.5
xg = Fn * d / Wa
S2(2, 2, 3,
   r'一架重 12 kN 的輕型飛機停在地上，鼻輪在主輪前面 2.0 m。鼻輪對飛機的作用力為 1.5 kN。求飛機的重心在主輪前面多遠。',
   r'A light aircraft of weight 12 kN stands on the ground with its nose wheel 2.0 m in front of the main wheels. The force exerted by the nose wheel on the aircraft is 1.5 kN. Find how far in front of the main wheels the centre of gravity of the aircraft is.',
   r'對主輪取力矩：$1.5\times2.0=12x$ (1M)\\$x=%s$ m (1A)' % f3(xg),
   r'Moments about the main wheels: $1.5\times2.0=12x$ (1M)\\$x=%s$ m (1A)' % f3(xg))

# S16 中：兩人抬均勻竹竿，後面的人不在端點
Lp, Wp_, d = 3.0, 150, 2.0
Fb = Wp_ * 1.5 / d
S2(2, 3, 4,
   r'兩名工人抬起一枝長 3.0 m、重 150 N 的均勻竹竿，竹竿保持水平。前面的工人在竹竿的前端，後面的工人在離竹竿後端 1.0 m 處，兩人都施加豎直向上的力。求兩人各自施加的力。',
   r'Two workers carry a uniform bamboo pole 3.0 m long and of weight 150 N; the pole stays horizontal. The front worker holds the front end and the back worker holds the pole 1.0 m from the back end. Both apply vertical upward forces. Find the force applied by each worker.',
   r'後面工人離前端 2.0 m。對前端取力矩：$F_\text{後}\times2.0=150\times1.5$ (1M)\\$F_\text{後}=%s$ N (1A)\\$F_\text{前}=150-%s=%s$ N (1A)' % (f3(Fb), f3(Fb), f3(Wp_ - Fb)),
   r'The back worker is 2.0 m from the front end. Moments about the front end: $F_\text{back}\times2.0=150\times1.5$ (1M)\\$F_\text{back}=%s$ N (1A)\\$F_\text{front}=150-%s=%s$ N (1A)' % (f3(Fb), f3(Fb), f3(Wp_ - Fb)))
assert f3(Fb) == '113' and f3(Wp_ - Fb) == '37.5'

# S17 難：越過支架會翻側
Lb, Wb, xB, Wm = 5.0, 400, 3.5, 600
xm = Wb * (xB - 2.5) / Wm
S2(3, 3, 4,
   r'一塊長 5.0 m、重 400 N 的均勻木板由兩個支架承托：支架 A 在左端，支架 B 在離左端 3.5 m 處。一名重 600 N 的工人由 A 走向木板的右端。他最多可走到 B 右面多遠，木板仍不會翻側？',
   r'A uniform plank 5.0 m long and of weight 400 N is supported by support A at its left end and support B 3.5 m from the left end. A worker of weight 600 N walks from A towards the right end. How far beyond B can he walk before the plank tips?',
   r'剛要翻側時 $R_\text{A}=0$ (1M)\\對 B 取力矩：$600x=400\times1.0$ (1M)\\$x=%s$ m（小於伸出部分的 1.5 m，所以會在到達末端前翻側）(1A)' % f3(xm),
   r'When about to tip, $R_\text{A}=0$ (1M)\\Moments about B: $600x=400\times1.0$ (1M)\\$x=%s$ m (less than the 1.5 m overhang, so the plank tips before he reaches the end) (1A)' % f3(xm))

# S18 難：支架位置令兩支持力相等
Lb, Wb, Wl = 6.0, 300, 150
xB = Wb * 3.0 / ((Wb + Wl) / 2)
S2(3, 3, 4,
   r'一條長 6.0 m、重 300 N 的均勻鋼管左端 A 擱在一個支架上，一個 150 N 的工具袋掛在 A 端。另一個支架 B 應放在離 A 多遠處，兩個支架對鋼管的作用力才相等？',
   r'A uniform steel pipe 6.0 m long and of weight 300 N rests with its left end A on a support, and a 150 N tool bag hangs from end A. How far from A should a second support B be placed so that the two supports exert equal forces on the pipe?',
   r'合力為零，兩力相等：各 $\dfrac{300+150}{2}=225$ N (1M)\\對 A 取力矩：$225x=300\times3.0$ (1M)\\$x=%s$ m (1A)' % f3(xB),
   r'Zero net force with equal forces: each $\dfrac{300+150}{2}=225$ N (1M)\\Moments about A: $225x=300\times3.0$ (1M)\\$x=%s$ m (1A)' % f3(xB))

# S19 難：吊船繩的限制
Lb, Wb, Wm, Tmax = 4.0, 300, 700, 800
xmin = Lb - (Tmax - Wb / 2) * Lb / Wm
S2(3, 3, 4,
   r'一個長 4.0 m、重 300 N 的均勻吊船平台以兩端的豎直繩 A 和 B 吊起，每條繩最多只能承受 800 N 的張力。一名重 700 N 的工人站在平台上。他最近可站在離 A 端多遠處？',
   r'A uniform gondola platform 4.0 m long and of weight 300 N hangs from vertical ropes A and B at its ends. Each rope can withstand a tension of at most 800 N. A worker of weight 700 N stands on the platform. How close to end A can he stand?',
   r'對 B 取力矩：$T_\text{A}\times4.0=300\times2.0+700(4.0-x)$ (1M)\\令 $T_\text{A}=800$：$3200=600+700(4.0-x)$ (1M)\\$x=%s$ m (1A)' % f3(xmin),
   r'Moments about B: $T_\text{A}\times4.0=300\times2.0+700(4.0-x)$ (1M)\\Setting $T_\text{A}=800$: $3200=600+700(4.0-x)$ (1M)\\$x=%s$ m (1A)' % f3(xmin))
assert f3(xmin) == '0.286'

# S20 難：兩個未知重物
Lb, ra_, rb_ = 2.4, 500, 300
Qw = (rb_ * Lb - (ra_ + rb_) * 0.6) / 1.2
Pw = ra_ + rb_ - Qw
S2(3, 3, 4,
   r'一條長 2.4 m 的輕橫樑放在兩端的支架 A 和 B 上。兩件重量未知的貨物 P 和 Q 分別放在離 A 0.6 m 和 1.8 m 處。A 和 B 對橫樑的作用力分別為 500 N 和 300 N。求 P 和 Q 的重量。',
   r'A light beam 2.4 m long rests on supports A and B at its ends. Two goods P and Q of unknown weights are placed 0.6 m and 1.8 m from A respectively. The forces exerted by A and B on the beam are 500 N and 300 N. Find the weights of P and Q.',
   r'合力為零：$P+Q=800$ (1M)\\對 A 取力矩：$300\times2.4=0.6P+1.8Q$ (1M)\\$Q=%s$ N，$P=%s$ N (1A)' % (f3(Qw), f3(Pw)),
   r'Zero net force: $P+Q=800$ (1M)\\Moments about A: $300\times2.4=0.6P+1.8Q$ (1M)\\$Q=%s$ N, $P=%s$ N (1A)' % (f3(Qw), f3(Pw)))
assert f3(Qw) == '200' and f3(Pw) == '600'


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('two', 'MC'): 50, ('two', 'SQ'): 30, ('two', 'S'): 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        for L in ('zh', 'en'):
            assert '上題' not in q[L] and 'previous question' not in q[L]
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
                assert not any(x.startswith('-') for x in o), (i, o)
            assert q['answer'] in 'ABCD'
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    d = Counter(q['diff'] for q in Q)
    assert d == Counter({1: 30, 2: 50, 3: 20}), d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert sqf >= 15
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
