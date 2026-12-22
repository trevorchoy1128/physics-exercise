# A3 新題 批次 A3-b2：比熱容量（shc）及電熱器加熱（heater）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math, random
from figlib import thermometer, bulb

TOPICS = {'shc': {'zh': '比熱容量', 'en': 'Specific heat capacity'},
          'heater': {'zh': '電熱器加熱', 'en': 'Heating by an electric heater'}}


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


def T(body):
    return PIC + body + END


W = {'zh': {'cup': '發泡膠杯', 'lid': '蓋', 'heater': '浸沒式電熱器', 'jm': '焦耳計', 'ps': '電源', 'stir': '攪拌器',
            'therm': '溫度計', 'water': '水', 'lag': '隔熱物料', 'time_min': r'時間 $t$ / min', 'time_s': '時間 / s',
            'temp': r'溫度 $\theta$ / °C', 'in': '冷水流入', 'out': '熱水流出', 'elem': '發熱元件', 'kettle': '電熱水壺',
            'mass': r'質量 $m$ / kg', 'energy': r'能量 $Q$ / kJ', 'stove': '爐'},
     'en': {'cup': 'polystyrene cup', 'lid': 'lid', 'heater': 'immersion heater', 'jm': 'joulemeter', 'ps': 'power supply',
            'stir': 'stirrer', 'therm': 'thermometer', 'water': 'water', 'lag': 'insulation', 'time_min': r'time $t$ / min',
            'time_s': 'time / s', 'temp': r'temperature $\theta$ / °C', 'in': 'cold water in', 'out': 'hot water out',
            'elem': 'heating element', 'kettle': 'electric kettle', 'mass': r'mass $m$ / kg', 'energy': r'energy $Q$ / kJ',
            'stove': 'stove'}}


def fig_cup(L, liquid=None, jm=True, lid=True, stir=True, rating=None):
    """發泡膠杯 + 浸沒式電熱器 + 溫度計（+ 攪拌器）；電熱器接電源（可經焦耳計），電源在左上方。"""
    t = W[L]
    liquid = liquid or t['water']
    b = r'\fill[gray!15] (0.06,0.06) -- (-0.11,1.75) -- (2.31,1.75) -- (2.14,0.06) -- cycle;'
    b += r'\draw[line width=1.6pt] (-0.2,2.6) -- (0,0) -- (2.2,0) -- (2.4,2.6);'
    if lid:
        b += r'\draw[line width=1.6pt] (-0.3,2.65) -- (2.5,2.65);'
        b += r'\node[below left,inner sep=2pt] at (-0.3,2.65) {%s};' % t['lid']
    # 電熱器
    b += r'\draw[line width=2.2pt] (0.55,3.5) -- (0.55,0.75);'
    zz = ' -- '.join('(%.3f,%.3f)' % (0.55 + (0.18 if i % 2 else -0.18), 0.75 - i * 0.09) for i in range(7))
    b += r'\draw[line width=0.9pt] (0.55,0.75) -- %s;' % zz
    b += r'\draw[line width=0.6pt] (0.5,3.5) -- (0.5,3.95) -- (-1.0,3.95); \draw[line width=0.6pt] (0.6,3.5) -- (0.6,4.1) -- (-1.0,4.1);'
    # 溫度計
    b += thermometer(1.25, 0.45, length=3.3, level=0.35)
    if stir:
        b += r'\draw[line width=0.8pt] (1.85,3.3) -- (1.85,0.3); \draw[line width=0.8pt] (1.55,0.3) -- (2.1,0.3);'
        b += r'\draw[gray] (1.9,3.15) -- (2.7,3.4) node[right,black,inner sep=1pt] {%s};' % t['stir']
    b += r'\node[below,inner sep=3pt] at (1.1,-0.05) {%s};' % t['cup']
    b += r'\draw[gray] (2.2,1.1) -- (2.9,1.1) node[right,black,inner sep=1pt] {%s};' % liquid
    hl = t['heater'] + ((('（%s）' if L == 'zh' else ' (%s)') % rating) if rating else '')
    b += r'\draw[gray] (0.45,1.5) -- (-0.6,1.5) node[left,black,inner sep=1pt] {%s};' % hl
    b += r'\draw[gray] (1.32,3.55) -- (1.9,4.3) node[right,black,inner sep=1pt] {%s};' % t['therm']
    if jm:
        b += r'\draw[line width=0.8pt,fill=white] (-2.6,3.6) rectangle (-1.0,4.45); \node at (-1.8,4.025) {%s};' % t['jm']
        b += r'\draw[line width=0.6pt] (-2.6,3.95) -- (-3.0,3.95) (-2.6,4.1) -- (-3.0,4.1);'
        b += r'\draw[line width=0.8pt,fill=white] (-5.4,3.6) rectangle (-3.0,4.45); \node at (-4.2,4.025) {%s};' % t['ps']
    else:
        b += r'\draw[line width=0.8pt,fill=white] (-3.4,3.6) rectangle (-1.0,4.45); \node at (-2.2,4.025) {%s};' % t['ps']
    return T(b)


def fig_block(L, metal, rating=None):
    """金屬塊（側面及底包隔熱物料），上面兩個孔：溫度計（左）及電熱器（右）。"""
    t = W[L]
    b = r'\fill[pattern=north east lines,pattern color=gray!70] (-0.3,-0.3) rectangle (3.1,2.2);'
    b += r'\draw[line width=0.8pt] (-0.3,-0.3) rectangle (3.1,2.2);'
    b += r'\draw[line width=1pt,fill=gray!30] (0,0) rectangle (2.8,2.2);'
    b += r'\fill[white] (0.6,0.9) rectangle (0.9,2.2); \draw (0.6,2.2) -- (0.6,0.9) -- (0.9,0.9) -- (0.9,2.2);'
    b += r'\fill[white] (1.75,0.4) rectangle (2.15,2.2); \draw (1.75,2.2) -- (1.75,0.4) -- (2.15,0.4) -- (2.15,2.2);'
    b += r'\draw[line width=0.8pt,fill=gray!70] (1.83,0.45) rectangle (2.07,3.2);'
    b += thermometer(0.75, 1.12, length=2.9, level=0.3)
    b += r'\draw[line width=0.6pt] (1.9,3.2) -- (1.9,3.6) -- (4.2,3.6); \draw[line width=0.6pt] (2.0,3.2) -- (2.0,3.45) -- (4.2,3.45);'
    b += r'\draw[line width=0.8pt,fill=white] (4.2,3.1) rectangle (6.6,3.95); \node at (5.4,3.525) {%s};' % t['ps']
    hl = (t['heater'].replace('浸沒式', '') if L == 'zh' else 'heater') + (('（%s）' % rating if L == 'zh' else ' (%s)' % rating) if rating else '')
    b += r'\draw[gray] (2.07,2.7) -- (3.6,2.7) node[right,black,inner sep=1pt] {%s};' % hl
    b += r'\draw[gray] (2.3,1.4) -- (3.6,1.4) node[right,black,inner sep=1pt] {%s};' % metal
    b += r'\draw[gray] (3.0,0.2) -- (3.6,0.2) node[right,black,inner sep=1pt] {%s};' % t['lag']
    b += r'\draw[gray] (0.67,3.3) -- (-0.4,3.3) node[left,black,inner sep=1pt] {%s};' % t['therm']
    return T(b)


def fig_kettle(L, plate):
    """電熱水壺，旁邊有銘牌。plate: [行...]"""
    b = r'\draw[line width=1pt,fill=gray!8] (0,0.25) -- (0.2,2.4) -- (1.9,2.4) -- (2.1,0.25) -- cycle;'
    b += r'\draw[line width=1pt,fill=gray!40] (-0.25,0) rectangle (2.35,0.25);'
    b += r'\draw[line width=1pt] (0.2,2.4) -- (-0.45,2.85) -- (-0.35,2.95) -- (0.25,2.62);'
    b += r'\draw[line width=1pt] (1.9,2.2) .. controls (2.9,2.2) and (2.9,0.6) .. (2.05,0.6);'
    b += r'\draw[line width=1pt] (1.92,1.95) .. controls (2.55,1.95) and (2.55,0.85) .. (2.03,0.85);'
    b += r'\draw[line width=1.2pt] (0.15,2.45) -- (1.95,2.45);'
    b += r'\draw[line width=0.8pt,fill=white] (3.4,0.5) rectangle (6.2,%.2f);' % (0.5 + 0.45 * len(plate) + 0.2)
    for i, ln in enumerate(plate):
        b += r'\node at (4.8,%.2f) {%s};' % (0.5 + 0.45 * (len(plate) - i) - 0.08, ln)
    b += r'\draw[line width=0.6pt,fill=white] (0.75,1.15) rectangle (1.35,1.55);'
    b += r'\draw[gray] (1.35,1.35) -- (3.4,1.35);'
    b += r'\node[below,inner sep=3pt] at (1.05,-0.05) {%s};' % W[L]['kettle']
    return T(b)


def fig_jm(L, r1, r2, t1, t2):
    """兩個焦耳計讀數（單位 MJ，最後一格是小數）。"""
    b = ''
    for k, (r, tt) in enumerate(((r1, t1), (r2, t2))):
        x0 = 4.3 * k
        s = '%06.1f' % r
        digs = s.replace('.', '')
        b += r'\draw[line width=0.9pt] (%.2f,0) rectangle (%.2f,1.0);' % (x0, x0 + 3.65)
        for i, ch in enumerate(digs):
            xx = x0 + 0.25 + i * 0.5
            fill = 'gray!35' if i == len(digs) - 1 else 'white'
            b += r'\draw[fill=%s] (%.2f,0.2) rectangle (%.2f,0.8); \node at (%.2f,0.5) {\large %s};' % (fill, xx, xx + 0.45, xx + 0.225, ch)
        b += r'\fill (%.3f,0.25) circle (0.035); \node[right,font=\footnotesize,inner sep=1pt] at (%.2f,0.5) {MJ};' % (x0 + 2.25 - 0.025, x0 + 2.8)
        b += r'\node[below,inner sep=3pt] at (%.2f,0) {%s};' % (x0 + 1.8, tt)
    return T(b)


def fig_flow(L, tin, tout, power=None):
    """即熱式熱水器：水管經過發熱元件，入口及出口各有溫度計。"""
    t = W[L]
    b = r'\draw[line width=1pt] (0,0) -- (7,0) (0,0.5) -- (7,0.5);'
    b += r'\draw[line width=1pt,fill=gray!20] (2.4,-0.5) rectangle (4.6,1.0);'
    b += r'\fill[white] (2.4,0.02) rectangle (4.6,0.48);'
    zz = ' -- '.join('(%.3f,%.3f)' % (2.6 + i * 0.15, 0.1 if i % 2 else 0.4) for i in range(13))
    b += r'\draw[line width=0.9pt] %s;' % zz
    b += r'\node[above,inner sep=3pt] at (3.5,1.0) {%s%s};' % (t['elem'], ('（%s）' % power if L == 'zh' else ' (%s)' % power) if power else '')
    b += thermometer(1.2, 0.25, length=1.9, level=0.25) + thermometer(5.8, 0.25, length=1.9, level=0.6)
    b += r'\node[above,inner sep=2pt] at (1.2,2.15) {%s};' % tin
    b += r'\node[above,inner sep=2pt] at (5.8,2.15) {%s};' % tout
    b += r'\draw[-{Stealth[length=2mm]}] (-0.9,0.25) -- (-0.1,0.25); \node[below,inner sep=3pt] at (0.3,-0.05) {%s};' % t['in']
    b += r'\draw[-{Stealth[length=2mm]}] (7.1,0.25) -- (7.9,0.25); \node[below,inner sep=3pt] at (6.8,-0.05) {%s};' % t['out']
    return T(b)


def fig_graph(L, curves, xmax, ylo, yhi, xstep, ystep, xlab, ylab, cell=0.5, xlab_every=2, ylab_every=2,
              ylo_label=False, marks=None):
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
_rnd = random.Random(3302)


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
TP = 'shc'

# M1 易：Q = mcΔT，g→kg
_m, _c, _t1, _t2 = 0.45, 1970, 23, 63
_Q = _m * _c * (_t2 - _t1)
Q.append(mc(1,
    r'把 450 g 的橄欖油由 23 °C 加熱至 63 °C。橄欖油吸收了多少能量？（橄欖油的比熱容量 = 1970 ' + UC + '）',
    r'450 g of olive oil is heated from 23 °C to 63 °C. How much energy is absorbed by the olive oil? (Specific heat capacity of olive oil = 1970 ' + UC + ')',
    S(_Q) + ' J', [S(_m * _c * _t2) + ' J', S(450 * _c * (_t2 - _t1)) + ' J', S(_m * _c * _t1) + ' J'],
    r'$Q = mc\Delta T = 0.45\times1970\times(63-23) = %s$ J。@1 把末溫 63 °C 當作 $\Delta T$；@2 沒有把 450 g 換成 0.45 kg；@3 把初溫 23 °C 當作 $\Delta T$。' % sci(_Q),
    r'$Q = mc\Delta T = 0.45\times1970\times(63-23) = %s$ J. @1 uses the final temperature 63 °C as $\Delta T$; @2 does not convert 450 g into 0.45 kg; @3 uses the initial temperature 23 °C as $\Delta T$.' % sci(_Q)))

# M2 易：定義
Q.append(mc(1,
    r'某物質的比熱容量是',
    r'The specific heat capacity of a substance is the energy needed to',
    ('使 1 kg 該物質的溫度上升 1 °C 所需的能量。', 'raise the temperature of 1 kg of the substance by 1 °C.'),
    [('使該物質的溫度上升 1 °C 所需的能量。', 'raise the temperature of the substance by 1 °C.'),
     ('使 1 kg 該物質熔化所需的能量。', 'melt 1 kg of the substance.'),
     ('使 1 kg 該物質由 0 °C 加熱至 100 °C 所需的能量。', 'heat 1 kg of the substance from 0 °C to 100 °C.')],
    r'比熱容量 $c = \dfrac{Q}{m\Delta T}$，即每 1 kg 物質溫度上升 1 °C 所需的能量，單位是 ' + UC + '。@1 是熱容量的定義（沒有指定質量）；@2 與溫度改變無關；@3 的溫度改變是 100 °C 而不是 1 °C。',
    r'Specific heat capacity $c = \dfrac{Q}{m\Delta T}$, the energy needed to raise the temperature of 1 kg of the substance by 1 °C, in ' + UC + '. @1 is the definition of heat capacity (no mass specified); @2 has nothing to do with a temperature change; @3 is a temperature change of 100 °C, not 1 °C.'))

# M3 易：同質量、同能量，哪個升溫較多
Q.append(mc(1,
    r'質量相同的銅塊和鋁塊吸收相同的能量。銅的比熱容量是 385 ' + UC + '，鋁的比熱容量是 900 ' + UC + '。假設沒有熱散失，下列哪項正確？',
    r'A copper block and an aluminium block of the same mass absorb the same amount of energy. The specific heat capacity of copper is 385 ' + UC + ' and that of aluminium is 900 ' + UC + '. Assuming no heat loss, which of the following is correct?',
    ('銅塊的溫度上升較多，因為銅的比熱容量較小。', 'The copper block has a greater temperature rise because copper has a smaller specific heat capacity.'),
    [('鋁塊的溫度上升較多，因為鋁的比熱容量較大。', 'The aluminium block has a greater temperature rise because aluminium has a larger specific heat capacity.'),
     ('兩者的溫度上升相同，因為吸收的能量相同。', 'Both have the same temperature rise because they absorb the same energy.'),
     ('兩者的末溫必定相同。', 'Both must reach the same final temperature.')],
    r'$\Delta T = \dfrac{Q}{mc}$，$Q$ 和 $m$ 相同時 $\Delta T \propto \dfrac{1}{c}$，所以比熱容量較小的銅升溫較多。@1 把反比當作正比；@2 忽略了 $c$ 不同；@3 兩者初溫未必相同，而且升溫也不同。',
    r'$\Delta T = \dfrac{Q}{mc}$. With the same $Q$ and $m$, $\Delta T \propto \dfrac{1}{c}$, so copper (smaller $c$) has the greater rise. @1 treats the inverse proportion as a direct one; @2 ignores the different values of $c$; @3: the initial temperatures may differ, and the rises differ anyway.'))

# M4 易：放出能量
_Q = 2.5 * 450 * 80
Q.append(mc(1,
    r'一塊 2.5 kg 的鐵塊溫度下降了 80 °C。鐵塊放出了多少能量？（鐵的比熱容量 = 450 ' + UC + '）',
    r'The temperature of a 2.5 kg iron block falls by 80 °C. How much energy is given out by the iron block? (Specific heat capacity of iron = 450 ' + UC + ')',
    S(_Q) + ' J', [S(2.5 * 450 * (80 + 273)) + ' J', S(2.5 * 450) + ' J', S(450 * 80 / 2.5) + ' J'],
    r'$Q = mc\Delta T = 2.5\times450\times80 = %s$ J。溫度差 80 °C 等於 80 K，不用加 273。@1 把溫度差加了 273；@2 漏了 $\Delta T$；@3 把質量放在分母。' % sci(_Q),
    r'$Q = mc\Delta T = 2.5\times450\times80 = %s$ J. A temperature change of 80 °C equals 80 K, so do not add 273. @1 adds 273 to the temperature change; @2 leaves out $\Delta T$; @3 divides by the mass.' % sci(_Q)))

# M5 易：求 ΔT
Q.append(mc(1,
    r'6.3 kJ 的能量供給 150 g 的水。假設沒有熱散失，水的溫度上升多少？' + CWZ,
    r'6.3 kJ of energy is supplied to 150 g of water. Assuming no heat loss, by how much does the temperature of the water rise?' + CWE,
    '10 °C', ['0.010 °C', '42 °C', '1.5 °C'],
    r'$\Delta T = \dfrac{Q}{mc} = \dfrac{6300}{0.15\times4200} = 10$ °C。@1 用了 150 g 而不是 0.15 kg；@2 只計 $\dfrac{6300}{150}$，漏了 $c$；@3 漏了質量。',
    r'$\Delta T = \dfrac{Q}{mc} = \dfrac{6300}{0.15\times4200} = 10$ °C. @1 uses 150 g instead of 0.15 kg; @2 only calculates $\dfrac{6300}{150}$, leaving out $c$; @3 leaves out the mass.'))

# M6 中：求 c
_m, _Q, _t1, _t2 = 0.240, 1.08e4, 18.0, 37.5
_c = _Q / (_m * (_t2 - _t1))
Q.append(mc(2,
    r'一名學生把 1.08 $\times10^{4}$ J 的能量供給 0.240 kg 的某液體，液體的溫度由 18.0 °C 升至 37.5 °C。假設沒有熱散失，該液體的比熱容量是多少？',
    r'A student supplies 1.08 $\times10^{4}$ J of energy to 0.240 kg of a liquid. The temperature of the liquid rises from 18.0 °C to 37.5 °C. Assuming no heat loss, what is the specific heat capacity of the liquid?',
    g(_c) + ' ' + UC, [g(_Q / (_m * _t2)) + ' ' + UC, g(_Q / (_m * _t1)) + ' ' + UC, g(_Q / (240 * (_t2 - _t1))) + ' ' + UC],
    r'$c = \dfrac{Q}{m\Delta T} = \dfrac{10800}{0.240\times(37.5-18.0)} = %s$ ' % g(_c) + UC + r'。@1 用末溫 37.5 °C 作 $\Delta T$；@2 用初溫 18.0 °C 作 $\Delta T$；@3 用了 240 g。',
    r'$c = \dfrac{Q}{m\Delta T} = \dfrac{10800}{0.240\times(37.5-18.0)} = %s$ ' % g(_c) + UC + r'. @1 uses the final temperature 37.5 °C as $\Delta T$; @2 uses the initial temperature 18.0 °C as $\Delta T$; @3 uses 240 g.'))

# M7 中：比例
Q.append(mc(2,
    r'物體 X 的質量為 $3m$，比熱容量為 $c$；物體 Y 的質量為 $1.5m$，比熱容量為 $2c$。兩者吸收相同的能量。假設沒有熱散失，X 的溫度上升與 Y 的溫度上升之比是多少？',
    r'Object X has mass $3m$ and specific heat capacity $c$. Object Y has mass $1.5m$ and specific heat capacity $2c$. They absorb the same amount of energy. Assuming no heat loss, what is the ratio of the temperature rise of X to that of Y?',
    '1 : 1', ['1 : 2', '2 : 1', '1 : 4'],
    r'$\Delta T = \dfrac{Q}{mc}$。X：$mc = 3m\times c = 3mc$；Y：$mc = 1.5m\times2c = 3mc$。兩者的熱容量相同，所以 $\Delta T_X : \Delta T_Y = 1:1$。@1 只比較了比熱容量；@2 只比較了質量；@3 誤以為 $\Delta T \propto \dfrac{c}{m}$（X：$\dfrac{c}{3m}$，Y：$\dfrac{2c}{1.5m}$）。',
    r'$\Delta T = \dfrac{Q}{mc}$. X: $mc = 3m\times c = 3mc$; Y: $mc = 1.5m\times2c = 3mc$. Their heat capacities are equal, so $\Delta T_X : \Delta T_Y = 1:1$. @1 compares only the specific heat capacities; @2 compares only the masses; @3 wrongly takes $\Delta T \propto \dfrac{c}{m}$ (X: $\dfrac{c}{3m}$, Y: $\dfrac{2c}{1.5m}$).'))

# M8 中：開爾文
_Q = 0.80 * CW * 25
Q.append(mc(2,
    r'0.80 kg 的水的溫度由 293 K 升至 318 K。水吸收了多少能量？' + CWZ,
    r'The temperature of 0.80 kg of water rises from 293 K to 318 K. How much energy is absorbed by the water?' + CWE,
    S(_Q) + ' J', [S(0.80 * CW * 318) + ' J', S(0.80 * CW * 293) + ' J', S(0.80 * CW * (318 - 273)) + ' J'],
    r'溫度差 $318-293 = 25$ K，等於 25 °C。$Q = 0.80\times4200\times25 = %s$ J。@1 用了末溫 318；@2 用了初溫 293；@3 把 318 K 換成 45 °C 後當作溫度差。' % sci(_Q),
    r'The temperature change is $318-293 = 25$ K, which equals 25 °C. $Q = 0.80\times4200\times25 = %s$ J. @1 uses the final temperature 318; @2 uses the initial temperature 293; @3 converts 318 K to 45 °C and uses it as the change.' % sci(_Q)))

# M9 中：判斷題
Q.append(mcs(2,
    r'下列哪些有關比熱容量和熱容量的敍述正確？\par (1) 一種物質的比熱容量與該物質樣本的質量無關。\par (2) 比熱容量較大的物體，熱容量必定較大。\par (3) 2.0 kg 水的熱容量是 8400 ' + UH + '。' + CWZ,
    r'Which of the following statements about specific heat capacity and heat capacity are correct?\par (1) The specific heat capacity of a substance does not depend on the mass of the sample.\par (2) An object with a larger specific heat capacity must have a larger heat capacity.\par (3) The heat capacity of 2.0 kg of water is 8400 ' + UH + '.' + CWE,
    '13', ['1', '12', '23'],
    r'(1) 正確：比熱容量是物質的特性。(2) 錯誤：熱容量 $C = mc$，還取決於質量，例如一小杯水的熱容量可以比一大塊鐵小。(3) 正確：$C = mc = 2.0\times4200 = 8400$ ' + UH + '。',
    r'(1) Correct: specific heat capacity is a property of the substance. (2) Wrong: heat capacity $C = mc$ also depends on the mass, e.g. a small cup of water can have a smaller heat capacity than a large iron block. (3) Correct: $C = mc = 2.0\times4200 = 8400$ ' + UH + '.'))

# M10 中：末溫
_dT = 2.7e4 / (0.50 * 900)
Q.append(mc(2,
    r'一個 0.50 kg、溫度為 25 °C 的鋁鍋吸收了 2.7 $\times10^{4}$ J 的能量。假設沒有熱散失，鋁鍋的末溫是多少？（鋁的比熱容量 = 900 ' + UC + '）',
    r'An aluminium pan of mass 0.50 kg at 25 °C absorbs 2.7 $\times10^{4}$ J of energy. Assuming no heat loss, what is the final temperature of the pan? (Specific heat capacity of aluminium = 900 ' + UC + ')',
    g(25 + _dT, 2) + ' °C', [g(_dT, 2) + ' °C', g(_dT - 25, 2) + ' °C', '%.1f °C' % (25 + 2.7e4 / (500 * 900))],
    r'$\Delta T = \dfrac{Q}{mc} = \dfrac{27000}{0.50\times900} = %s$ °C，末溫 $= 25 + %s = %s$ °C。@1 是溫度上升，不是末溫；@2 把溫度上升減去初溫；@3 用了 500 g。' % (g(_dT, 2), g(_dT, 2), g(25 + _dT, 2)),
    r'$\Delta T = \dfrac{Q}{mc} = \dfrac{27000}{0.50\times900} = %s$ °C, so the final temperature $= 25 + %s = %s$ °C. @1 is the temperature rise, not the final temperature; @2 subtracts the initial temperature from the rise; @3 uses 500 g.' % (g(_dT, 2), g(_dT, 2), g(25 + _dT, 2))))

# M11 中：求質量
_m = 1.47e4 / (CW * 25)
Q.append(mc(2,
    r'一杯茶由 85 °C 冷卻至 60 °C，放出 1.47 $\times10^{4}$ J 的能量。茶的比熱容量為 4200 ' + UC + '。杯的熱容量可忽略。杯中茶的質量是多少？',
    r'A cup of tea cools from 85 °C to 60 °C and gives out 1.47 $\times10^{4}$ J of energy. The specific heat capacity of tea is 4200 ' + UC + '. The heat capacity of the cup is negligible. What is the mass of the tea in the cup?',
    g(_m * 1000) + ' g', [g(1.47e4 / (CW * 85) * 1000) + ' g', g(1.47e4 / (CW * 60) * 1000) + ' g', g(_m) + ' g'],
    r'$m = \dfrac{Q}{c\Delta T} = \dfrac{14700}{4200\times(85-60)} = %s$ kg $= %s$ g。@1 用了 85 °C；@2 用了 60 °C；@3 沒有把 kg 換成 g。' % (g(_m), g(_m * 1000)),
    r'$m = \dfrac{Q}{c\Delta T} = \dfrac{14700}{4200\times(85-60)} = %s$ kg $= %s$ g. @1 uses 85 °C; @2 uses 60 °C; @3 does not convert kg into g.' % (g(_m), g(_m * 1000))))

# M12 中：魚缸 L → kg
_Q = 45 * CW * 3.0
Q.append(mc(2,
    r'一個魚缸盛有 45 L 的水。晚上水溫下降了 3.0 °C。水放出了多少能量？（1 L 水的質量 = 1 kg）' + CWZ,
    r'A fish tank contains 45 L of water. At night, the water temperature falls by 3.0 °C. How much energy is given out by the water? (Mass of 1 L of water = 1 kg)' + CWE,
    g(_Q / 1000) + ' kJ', [S(_Q) + ' kJ', g(45 * CW / 1000) + ' kJ', g(_Q / 10000) + ' kJ'],
    r'$m = 45$ kg，$Q = mc\Delta T = 45\times4200\times3.0 = %s$ J $= %s$ kJ。@1 沒有把 J 換成 kJ；@2 漏了 $\Delta T$；@3 換算單位時多除了 10。' % (sci(_Q), g(_Q / 1000)),
    r'$m = 45$ kg, $Q = mc\Delta T = 45\times4200\times3.0 = %s$ J $= %s$ kJ. @1 does not convert J into kJ; @2 leaves out $\Delta T$; @3 divides by an extra factor of 10 when converting.' % (sci(_Q), g(_Q / 1000))))

# M13 中：比較水與沙
Q.append(mc(2,
    r'把質量相同的水和沙放在陽光下，兩者吸收的能量相同。一段時間後，水的溫度上升了 2.0 °C，沙的溫度上升了 10 °C。沙的比熱容量是多少？假設兩者都沒有失熱。' + CWZ,
    r'Equal masses of water and sand are placed under sunlight and absorb the same amount of energy. After some time, the temperature of the water has risen by 2.0 °C and that of the sand by 10 °C. What is the specific heat capacity of the sand? Assume that neither loses heat.' + CWE,
    '840 ' + UC, ['21 000 ' + UC, '8400 ' + UC, '4200 ' + UC],
    r'$Q$ 和 $m$ 相同，$c \propto \dfrac{1}{\Delta T}$：沙的比熱容量 $= 4200\times\dfrac{2.0}{10} = 840$ ' + UC + '。@1 把比例倒轉了；@2 只把 4200 乘 2.0，漏了除以沙的溫度上升 10 °C；@3 以為兩者的比熱容量相同。',
    r'With the same $Q$ and $m$, $c \propto \dfrac{1}{\Delta T}$: specific heat capacity of sand $= 4200\times\dfrac{2.0}{10} = 840$ ' + UC + '. @1 inverts the ratio; @2 only multiplies 4200 by 2.0 and forgets to divide by the rise of the sand, 10 °C; @3 assumes both have the same specific heat capacity.'))

# M14 中：表求 c（Q 對 ΔT）
_mc = 380.0
_dts = [5, 10, 15, 20]
Q.append(mc(2,
    r'一名學生把不同的能量 $Q$ 供給同一個 0.20 kg 的物料樣本，並記錄它的溫度上升 $\Delta T$，結果如下表。假設沒有熱散失。',
    r'A student supplies different amounts of energy $Q$ to the same 0.20 kg sample of a material and records its temperature rise $\Delta T$. The results are shown in the table. Assume no heat loss.',
    fig_zh=tab([[r'$\Delta T$ / °C'] + ['%d' % d for d in _dts], [r'$Q$ / kJ'] + [g(_mc * d / 1000, 2) for d in _dts]], '|l|c|c|c|c|'),
    fig_en=tab([[r'$\Delta T$ / °C'] + ['%d' % d for d in _dts], [r'$Q$ / kJ'] + [g(_mc * d / 1000, 2) for d in _dts]], '|l|c|c|c|c|'),
    zh_after=r'該物料的比熱容量是多少？',
    en_after=r'What is the specific heat capacity of the material?',
    correct=g(_mc / 0.20, 2) + ' ' + UC, wrong=['380 ' + UC, '76 ' + UC, '9500 ' + UC],
    why_zh=r'$Q$ 與 $\Delta T$ 成正比，$\dfrac{Q}{\Delta T} = \dfrac{1900}{5} = 380$ ' + UH + r'（熱容量 $mc$）。$c = \dfrac{380}{0.20} = 1900$ ' + UC + r'。@1 是熱容量，未除以質量；@2 把熱容量乘了 0.20；@3 用了 $\dfrac{Q}{m}$ 而漏了 $\Delta T$。',
    why_en=r'$Q$ is directly proportional to $\Delta T$: $\dfrac{Q}{\Delta T} = \dfrac{1900}{5} = 380$ ' + UH + r' (the heat capacity $mc$). $c = \dfrac{380}{0.20} = 1900$ ' + UC + r'. @1 is the heat capacity, not divided by the mass; @2 multiplies the heat capacity by 0.20; @3 uses $\dfrac{Q}{m}$ and leaves out $\Delta T$.'))

# M15 難：符號比例
Q.append(mc(3,
    r'物體 P 的質量為 $2m$，比熱容量為 $c$。物體 Q 的質量為 $m$，比熱容量為 $3c$。P 吸收能量 $E$ 後，溫度上升 $\Delta T$。若 Q 吸收能量 $3E$，它的溫度上升多少？假設沒有熱散失。',
    r'Object P has mass $2m$ and specific heat capacity $c$. Object Q has mass $m$ and specific heat capacity $3c$. When P absorbs energy $E$, its temperature rises by $\Delta T$. If Q absorbs energy $3E$, by how much does its temperature rise? Assume no heat loss.',
    r'$2\Delta T$', [r'$\Delta T$', r'$\dfrac{\Delta T}{2}$', r'$6\Delta T$'],
    r'P：$\Delta T = \dfrac{E}{2mc}$。Q：$\Delta T_Q = \dfrac{3E}{m\times3c} = \dfrac{E}{mc} = 2\Delta T$。@1 以為兩個 3 互相抵消後便與 P 相同，漏了質量的分別；@2 把質量的比倒轉；@3 忽略了比熱容量的分別（把 Q 的比熱容量當作 $c$，得 $\dfrac{3E}{mc} = 6\Delta T$）。',
    r'P: $\Delta T = \dfrac{E}{2mc}$. Q: $\Delta T_Q = \dfrac{3E}{m\times3c} = \dfrac{E}{mc} = 2\Delta T$. @1 thinks the two factors of 3 cancel so it is the same as P, ignoring the mass difference; @2 inverts the mass ratio; @3 ignores the difference in specific heat capacity (takes $c$ for Q, giving $\dfrac{3E}{mc} = 6\Delta T$).'))

# M16 難：逆推初溫
_dT = 7.11e4 / (3.0 * 790)
Q.append(mc(3,
    r'一塊 3.0 kg 的花崗岩在陽光下曬熱後移到陰涼處，冷卻至 22 °C，期間放出 7.11 $\times10^{4}$ J 的能量。花崗岩最初的溫度是多少？（花崗岩的比熱容量 = 790 ' + UC + '）',
    r'A 3.0 kg granite block warmed in the sun is moved into the shade. It cools to 22 °C and gives out 7.11 $\times10^{4}$ J of energy. What was the initial temperature of the granite? (Specific heat capacity of granite = 790 ' + UC + ')',
    g(22 + _dT, 2) + ' °C', [g(_dT, 2) + ' °C', g(22 - _dT, 1) + ' °C', '%.2f °C' % (22 + 7.11e4 / (3000 * 790))],
    r'$\Delta T = \dfrac{Q}{mc} = \dfrac{71100}{3.0\times790} = %s$ °C。冷卻時溫度下降，所以初溫 $= 22 + %s = %s$ °C。@1 只是溫度下降；@2 把溫度下降從末溫減去（當作加熱）；@3 用了 3000 g。' % (g(_dT, 2), g(_dT, 2), g(22 + _dT, 2)),
    r'$\Delta T = \dfrac{Q}{mc} = \dfrac{71100}{3.0\times790} = %s$ °C. The temperature falls on cooling, so the initial temperature $= 22 + %s = %s$ °C. @1 is only the fall in temperature; @2 subtracts the fall from the final temperature (treating it as heating); @3 uses 3000 g.' % (g(_dT, 2), g(_dT, 2), g(22 + _dT, 2))))

# M17 難：兩個比
Q.append(mc(3,
    r'兩種物質 X 和 Y 的質量之比 $m_X : m_Y = 2:3$。兩者吸收相同的能量後，溫度上升之比 $\Delta T_X : \Delta T_Y = 3:4$。假設沒有熱散失，它們的比熱容量之比 $c_X : c_Y$ 是多少？',
    r'The masses of two substances X and Y are in the ratio $m_X : m_Y = 2:3$. After absorbing the same amount of energy, their temperature rises are in the ratio $\Delta T_X : \Delta T_Y = 3:4$. Assuming no heat loss, what is the ratio of their specific heat capacities $c_X : c_Y$?',
    '2 : 1', ['1 : 2', '8 : 9', '9 : 8'],
    r'$c = \dfrac{Q}{m\Delta T}$，$Q$ 相同：$\dfrac{c_X}{c_Y} = \dfrac{m_Y\Delta T_Y}{m_X\Delta T_X} = \dfrac{3\times4}{2\times3} = 2$。@1 把比倒轉；@2 是 $\dfrac{m_X\Delta T_Y}{m_Y\Delta T_X}$，只倒轉了一個比；@3 是 $\dfrac{m_Y\Delta T_X}{m_X\Delta T_Y}$。',
    r'$c = \dfrac{Q}{m\Delta T}$ with the same $Q$: $\dfrac{c_X}{c_Y} = \dfrac{m_Y\Delta T_Y}{m_X\Delta T_X} = \dfrac{3\times4}{2\times3} = 2$. @1 inverts the ratio; @2 is $\dfrac{m_X\Delta T_Y}{m_Y\Delta T_X}$, inverting only one ratio; @3 is $\dfrac{m_Y\Delta T_X}{m_X\Delta T_Y}$.'))

# ---------------- shc SQ 10 ----------------

# SQ1 易：暖水袋
_m = 1.2
_Q1 = _m * CW * 35
_Q2 = _m * 2000 * 35
Q.append(sq(1,
    r'一個暖水袋盛有 1.2 kg、溫度為 70 °C 的熱水。數小時後，水溫下降至 35 °C。暖水袋本身的熱容量可忽略。' + CWZ,
    r'A hot-water bottle contains 1.2 kg of hot water at 70 °C. A few hours later, the water temperature has fallen to 35 °C. The heat capacity of the bottle itself is negligible.' + CWE,
    [P(2, 3, r'計算水在這段時間內放出的能量。', r'Calculate the energy given out by the water during this time.',
       r'$Q = mc\Delta T = 1.2\times4200\times(70-35)$ (1M) $= %s$ J (1A)' % sci(_Q1),
       r'$Q = mc\Delta T = 1.2\times4200\times(70-35)$ (1M) $= %s$ J (1A)' % sci(_Q1), '1M+1A'),
     P(2, 3, r'若改用 1.2 kg 的油（比熱容量 = 2000 ' + UC + '），由 70 °C 冷卻至 35 °C 會放出多少能量？',
       r'If 1.2 kg of oil (specific heat capacity = 2000 ' + UC + ') were used instead, how much energy would it give out when cooling from 70 °C to 35 °C?',
       r'$Q = 1.2\times2000\times35$ (1M) $= %s$ J (1A)' % sci(_Q2),
       r'$Q = 1.2\times2000\times35$ (1M) $= %s$ J (1A)' % sci(_Q2), '1M+1A'),
     P(1, 2, r'根據 (a) 和 (b) 的結果，解釋為何暖水袋用水而不用油。',
       r'Using the results of (a) and (b), explain why water rather than oil is used in hot-water bottles.',
       r'水的比熱容量較大，同質量、同溫度下降時放出的能量較多（約為油的兩倍），所以可以較長時間保持溫暖。(1)',
       r'Water has a larger specific heat capacity, so for the same mass and the same fall in temperature it gives out more energy (about twice that of oil) and keeps warm for longer. (1)', '1')]))

# SQ2 易：三種金屬（表）
_dts = {'X': 9000 / (0.5 * 385), 'Y': 9000 / (0.5 * 900), 'Z': 9000 / (0.5 * 450)}
_cX = 9000 / (0.5 * round(_dts['X'], 1))
_rows = lambda L: tab([['金屬' if L == 'zh' else 'Metal', 'X', 'Y', 'Z'],
                       ['溫度上升 / °C' if L == 'zh' else 'Temperature rise / °C'] + ['%.1f' % _dts[k] for k in 'XYZ']], '|l|c|c|c|')
Q.append(sq(1,
    r'一名學生把三塊金屬 X、Y、Z（每塊質量都是 0.50 kg）分別包上隔熱物料，並各自供給 9000 J 的能量。各金屬的溫度上升記錄在下表。假設沒有熱散失。',
    r'A student wraps three metal blocks X, Y and Z (each of mass 0.50 kg) in insulation and supplies 9000 J of energy to each of them. The temperature rise of each metal is recorded in the table. Assume no heat loss.',
    [P(2, 3, r'計算 X 的比熱容量。', r'Calculate the specific heat capacity of X.',
       r'$c = \dfrac{Q}{m\Delta T} = \dfrac{9000}{0.50\times%.1f}$ (1M) $= %s$ ' % (_dts['X'], g(_cX)) + UC + ' (1A)',
       r'$c = \dfrac{Q}{m\Delta T} = \dfrac{9000}{0.50\times%.1f}$ (1M) $= %s$ ' % (_dts['X'], g(_cX)) + UC + ' (1A)', '1M+1A'),
     P(2, 2, r'哪一種金屬的比熱容量最大？試解釋。', r'Which metal has the largest specific heat capacity? Explain.',
       r'Y。(1) 三者的質量和吸收的能量都相同，$c \propto \dfrac{1}{\Delta T}$，Y 的溫度上升最小。(1)',
       r'Y. (1) The masses and the energy absorbed are the same, so $c \propto \dfrac{1}{\Delta T}$, and Y has the smallest temperature rise. (1)', '1+1'),
     P(1, 2, r'若把 9000 J 的能量供給一塊 1.0 kg 的 Y，預測它的溫度上升。',
       r'If 9000 J of energy is supplied to a 1.0 kg block of Y, predict its temperature rise.',
       r'質量加倍，溫度上升減半：$\dfrac{%.1f}{2} = %.1f$ °C (1)' % (_dts['Y'], _dts['Y'] / 2),
       r'The mass is doubled, so the rise is halved: $\dfrac{%.1f}{2} = %.1f$ °C (1)' % (_dts['Y'], _dts['Y'] / 2), '1')],
    fig_zh=_rows('zh'), fig_en=_rows('en')))

# SQ3 易：泳池
_Q = 2.5e5 * CW * 2.0
_tp = _Q / 5.0e5
Q.append(sq(1,
    r'一個室內暖水泳池盛有 $2.5\times10^{5}$ kg 的水。晚上關掉加熱系統後，水溫下降了 2.0 °C。加熱系統的功率為 500 kW。' + CWZ,
    r'An indoor heated swimming pool contains $2.5\times10^{5}$ kg of water. After the heating system is switched off at night, the water temperature falls by 2.0 °C. The power of the heating system is 500 kW.' + CWE,
    [P(2, 3, r'計算水在晚上放出的能量。', r'Calculate the energy given out by the water during the night.',
       r'$Q = mc\Delta T = 2.5\times10^{5}\times4200\times2.0$ (1M) $= %s$ J (1A)' % sci(_Q, 2),
       r'$Q = mc\Delta T = 2.5\times10^{5}\times4200\times2.0$ (1M) $= %s$ J (1A)' % sci(_Q, 2), '1M+1A'),
     P(2, 2, r'早上要把水溫回復原來的溫度，加熱系統最少要開啟多久？答案以小時表示。',
       r'In the morning, what is the minimum time, in hours, for which the heating system must be switched on to bring the water back to its original temperature?',
       r'$t = \dfrac{%s}{5.0\times10^{5}} = %s$ s (1M) $= %s$ h (1A)' % (sci(_Q, 2), g(_tp), g(_tp / 3600)),
       r'$t = \dfrac{%s}{5.0\times10^{5}} = %s$ s (1M) $= %s$ h (1A)' % (sci(_Q, 2), g(_tp), g(_tp / 3600)), '1M+1A'),
     P(1, 2, r'放出了這麼多能量，水溫卻只下降 2.0 °C。試解釋。',
       r'So much energy is given out, yet the water temperature falls by only 2.0 °C. Explain.',
       r'水的質量很大，而且水的比熱容量大，所以熱容量很大，放出大量能量也只令溫度稍為下降。(1)',
       r'The mass of water is very large and water has a high specific heat capacity, so its heat capacity is very large; giving out a lot of energy only lowers its temperature slightly. (1)', '1')]))

# SQ4 中：Q–m 線圖
_c = 2400
_k = _c * 10 / 1000  # kJ per kg
_figQm = lambda L: fig_graph(L, [([(0, 0), (0.5, _k * 0.5)], None, None, None, False)], 0.5, 0, 14, 0.05, 1,
                             W[L]['mass'], W[L]['energy'], cell=0.5, xlab_every=2, ylab_every=2)
_Qp = 0.30 * _c * 20
Q.append(sq(2,
    r'一名學生量度把不同質量的某液體的溫度提高 10 °C 所需的能量 $Q$，並繪畫 $Q$ 對質量 $m$ 的線圖，如圖所示。假設沒有熱散失。',
    r'A student measures the energy $Q$ needed to raise the temperature of different masses of a liquid by 10 °C, and plots a graph of $Q$ against mass $m$, as shown. Assume no heat loss.',
    [P(2, 3, r'求線圖的斜率，並寫出單位。', r'Find the slope of the graph, including its unit.',
       r'斜率 $= \dfrac{12 - 0}{0.50 - 0}$ (1M) $= 24$ kJ kg$^{-1}$ (1A)',
       r'Slope $= \dfrac{12 - 0}{0.50 - 0}$ (1M) $= 24$ kJ kg$^{-1}$ (1A)', '1M+1A'),
     P(2, 3, r'由此求該液體的比熱容量。', r'Hence find the specific heat capacity of the liquid.',
       r'斜率 $= c\Delta T$，$c = \dfrac{24000}{10}$ (1M) $= 2400$ ' + UC + ' (1A)',
       r'Slope $= c\Delta T$, so $c = \dfrac{24000}{10}$ (1M) $= 2400$ ' + UC + ' (1A)', '1M+1A'),
     P(2, 3, r'預測把 0.30 kg 該液體的溫度提高 20 °C 所需的能量。',
       r'Predict the energy needed to raise the temperature of 0.30 kg of the liquid by 20 °C.',
       r'$Q = 0.30\times2400\times20$ (1M) $= %s$ J（= %s kJ）(1A)' % (sci(_Qp), g(_Qp / 1000)),
       r'$Q = 0.30\times2400\times20$ (1M) $= %s$ J (= %s kJ) (1A)' % (sci(_Qp), g(_Qp / 1000)), '1M+1A')],
    **F(_figQm)))

# SQ5 中：汽車冷卻劑
_Q = 6.0 * 3600 * 65
_dTw = _Q / (6.0 * CW)
Q.append(sq(2,
    r'汽車引擎的冷卻系統盛有 6.0 kg 的冷卻劑（比熱容量 = 3600 ' + UC + '）。引擎運作時，冷卻劑的溫度由 25 °C 升至 90 °C。' + CWZ,
    r'The cooling system of a car engine contains 6.0 kg of coolant (specific heat capacity = 3600 ' + UC + '). When the engine runs, the temperature of the coolant rises from 25 °C to 90 °C.' + CWE,
    [P(2, 3, r'計算冷卻劑吸收的能量。', r'Calculate the energy absorbed by the coolant.',
       r'$Q = 6.0\times3600\times(90-25)$ (1M) $= %s$ J (1A)' % sci(_Q),
       r'$Q = 6.0\times3600\times(90-25)$ (1M) $= %s$ J (1A)' % sci(_Q), '1M+1A'),
     P(2, 3, r'若改用 6.0 kg 的水吸收相同的能量，水的溫度會上升多少？',
       r'If 6.0 kg of water absorbed the same amount of energy instead, by how much would its temperature rise?',
       r'$\Delta T = \dfrac{%s}{6.0\times4200}$ (1M) $= %s$ °C (1A)' % (sci(_Q), g(_dTw)),
       r'$\Delta T = \dfrac{%s}{6.0\times4200}$ (1M) $= %s$ °C (1A)' % (sci(_Q), g(_dTw)), '1M+1A'),
     P(2, 3, r'解釋為何冷卻劑的比熱容量越大越好。', r'Explain why a coolant with a larger specific heat capacity is better.',
       r'比熱容量大，每 kg 冷卻劑升高 1 °C 可吸收較多能量。(1) 吸收引擎相同的能量時溫度上升較小，可帶走較多能量而不會過熱／沸騰。(1)',
       r'With a larger specific heat capacity, each kg of coolant absorbs more energy per °C rise. (1) For the same energy from the engine its temperature rise is smaller, so it can carry away more energy without overheating/boiling. (1)', '1+1')]))

# SQ6 中：不同質量（表）
_ms = [0.20, 0.25, 0.40, 0.50]
_c6 = 500
_dt6 = [5000 / (m * _c6) for m in _ms]
_t6 = lambda L: tab([[r'質量 $m$ / kg' if L == 'zh' else r'Mass $m$ / kg'] + ['%.2f' % m for m in _ms],
                     [r'溫度上升 $\Delta T$ / °C' if L == 'zh' else r'Temperature rise $\Delta T$ / °C'] + ['%.1f' % d for d in _dt6]], '|l|c|c|c|c|')
Q.append(sq(2,
    r'一名學生把 5.0 kJ 的能量分別供給四塊不同質量的同一種金屬，結果如下表。假設沒有熱散失。',
    r'A student supplies 5.0 kJ of energy to each of four blocks of the same metal with different masses. The results are shown in the table. Assume no heat loss.',
    [P(2, 3, r'利用表中數據，證明 $\Delta T$ 與 $m$ 成反比。', r'Using the data in the table, show that $\Delta T$ is inversely proportional to $m$.',
       r'計算每組的 $m\Delta T$：$0.20\times50.0 = 0.25\times40.0 = 0.40\times25.0 = 0.50\times20.0 = 10.0$ (1)，乘積是常數，所以 $\Delta T \propto \dfrac{1}{m}$。(1)',
       r'Calculate $m\Delta T$ for each set: $0.20\times50.0 = 0.25\times40.0 = 0.40\times25.0 = 0.50\times20.0 = 10.0$ (1). The product is constant, so $\Delta T \propto \dfrac{1}{m}$. (1)', '1+1'),
     P(2, 3, r'求該金屬的比熱容量。', r'Find the specific heat capacity of the metal.',
       r'$c = \dfrac{Q}{m\Delta T} = \dfrac{5000}{10.0}$ (1M) $= 500$ ' + UC + ' (1A)',
       r'$c = \dfrac{Q}{m\Delta T} = \dfrac{5000}{10.0}$ (1M) $= 500$ ' + UC + ' (1A)', '1M+1A'),
     P(1, 2, r'預測把 5.0 kJ 供給 0.80 kg 的同一種金屬時的溫度上升。',
       r'Predict the temperature rise when 5.0 kJ is supplied to 0.80 kg of the same metal.',
       r'$\Delta T = \dfrac{10.0}{0.80} = 12.5$ °C (1)', r'$\Delta T = \dfrac{10.0}{0.80} = 12.5$ °C (1)', '1')],
    fig_zh=_t6('zh'), fig_en=_t6('en')))

# SQ7 中：薄餅石
_C = 4.0 * 800
Q.append(sq(2,
    r'一塊 4.0 kg 的薄餅石（比熱容量 = 800 ' + UC + '）放在焗爐內，由 25 °C 加熱至 300 °C。',
    r'A 4.0 kg pizza stone (specific heat capacity = 800 ' + UC + ') is placed in an oven and heated from 25 °C to 300 °C.',
    [P(1, 2, r'求薄餅石的熱容量。', r'Find the heat capacity of the pizza stone.',
       r'$C = mc = 4.0\times800 = %d$ ' % _C + UH + ' (1)', r'$C = mc = 4.0\times800 = %d$ ' % _C + UH + ' (1)', '1'),
     P(2, 3, r'計算薄餅石吸收的能量。', r'Calculate the energy absorbed by the pizza stone.',
       r'$Q = C\Delta T = %d\times(300-25)$ (1M) $= %s$ J (1A)' % (_C, sci(_C * 275)),
       r'$Q = C\Delta T = %d\times(300-25)$ (1M) $= %s$ J (1A)' % (_C, sci(_C * 275)), '1M+1A'),
     P(2, 3, r'把一塊生薄餅放在石上烘焗，石的溫度降至 250 °C。石放出了多少能量？',
       r'A raw pizza is placed on the stone to bake, and the temperature of the stone falls to 250 °C. How much energy does the stone give out?',
       r'$Q = %d\times(300-250)$ (1M) $= %s$ J (1A)' % (_C, sci(_C * 50, 2)),
       r'$Q = %d\times(300-250)$ (1M) $= %s$ J (1A)' % (_C, sci(_C * 50, 2)), '1M+1A')]))

# SQ8 中：發燒
_Q = 60 * 3500 * 2.0
Q.append(sq(2,
    r'一名 60 kg 的病人發燒，體溫由 37.0 °C 升至 39.0 °C。人體的平均比熱容量約為 3500 ' + UC + '。',
    r'A patient of mass 60 kg has a fever, and his body temperature rises from 37.0 °C to 39.0 °C. The average specific heat capacity of the human body is about 3500 ' + UC + '.',
    [P(2, 3, r'估算身體因體溫上升而多吸收的能量。', r'Estimate the extra energy absorbed by the body for this temperature rise.',
       r'$Q = 60\times3500\times(39.0-37.0)$ (1M) $= %s$ J (1A)' % sci(_Q),
       r'$Q = 60\times3500\times(39.0-37.0)$ (1M) $= %s$ J (1A)' % sci(_Q), '1M+1A'),
     P(2, 3, r'若身體以 140 W 的速率額外產生熱，而沒有額外失熱，體溫升高 2.0 °C 需時多少分鐘？',
       r'If the body produces extra heat at a rate of 140 W with no extra heat loss, how many minutes does it take for the body temperature to rise by 2.0 °C?',
       r'$t = \dfrac{Q}{P} = \dfrac{%s}{140} = %s$ s (1M) $= %s$ min (1A)' % (sci(_Q), g(_Q / 140), g(_Q / 140 / 60, 2)),
       r'$t = \dfrac{Q}{P} = \dfrac{%s}{140} = %s$ s (1M) $= %s$ min (1A)' % (sci(_Q), g(_Q / 140), g(_Q / 140 / 60, 2)), '1M+1A')]))

# SQ9 難：鋁壺 + 水
_Ck, _Cw = 0.60 * 900, 1.5 * CW
_Ct = _Ck + _Cw
_Qt = _Ct * 80
_pct = _Ck / _Ct * 100
Q.append(sq(3,
    r'一個鋁製電熱水壺的壺身質量為 0.60 kg，壺內盛有 1.5 kg 的水。水壺和水的溫度都由 20 °C 加熱至 100 °C。（鋁的比熱容量 = 900 ' + UC + '）' + CWZ,
    r'An aluminium electric kettle with a body of mass 0.60 kg contains 1.5 kg of water. Both the kettle and the water are heated from 20 °C to 100 °C. (Specific heat capacity of aluminium = 900 ' + UC + ')' + CWE,
    [P(2, 3, r'求水壺和水的總熱容量。', r'Find the total heat capacity of the kettle and the water.',
       r'$C = 0.60\times900 + 1.5\times4200$ (1M) $= %d$ ' % _Ct + UH + ' (1A)',
       r'$C = 0.60\times900 + 1.5\times4200$ (1M) $= %d$ ' % _Ct + UH + ' (1A)', '1M+1A'),
     P(2, 3, r'計算所需的總能量。', r'Calculate the total energy needed.',
       r'$Q = %d\times(100-20)$ (1M) $= %s$ J (1A)' % (_Ct, sci(_Qt)),
       r'$Q = %d\times(100-20)$ (1M) $= %s$ J (1A)' % (_Ct, sci(_Qt)), '1M+1A'),
     P(2, 3, r'總能量中有百分之幾被水壺吸收？', r'What percentage of the total energy is absorbed by the kettle?',
       r'$\dfrac{%d}{%d}\times100\%%$ (1M) $= %s\%%$ (1A)' % (_Ck, _Ct, g(_pct)),
       r'$\dfrac{%d}{%d}\times100\%%$ (1M) $= %s\%%$ (1A)' % (_Ck, _Ct, g(_pct)), '1M+1A'),
     P(1, 2, r'一名學生計算時只考慮水。他求得的所需能量偏高還是偏低？', r'A student considers only the water in his calculation. Is his value of the energy needed too high or too low?',
       r'偏低，因為他漏了水壺升溫所需的能量。(1)', r'Too low, because he leaves out the energy needed to warm up the kettle. (1)', '1')],
    **F(lambda L: fig_kettle(L, ['鋁製壺身', '0.60 kg'] if L == 'zh' else ['aluminium body', '0.60 kg']))))

# SQ10 難：兩種液體（表）
_cP = 12000 / (0.30 * 19.0)
_cQ = 12000 / (0.25 * 16.0)
_t10 = lambda L: tab([['液體' if L == 'zh' else 'Liquid', 'P', 'Q'],
                      ['質量 / kg' if L == 'zh' else 'Mass / kg', '0.30', '0.25'],
                      ['吸收的能量 / kJ' if L == 'zh' else 'Energy absorbed / kJ', '12.0', '12.0'],
                      ['溫度上升 / °C' if L == 'zh' else 'Temperature rise / °C', '19.0', '16.0']], '|l|c|c|')
Q.append(sq(3,
    r'下表顯示兩種液體 P 和 Q 的實驗數據。假設沒有熱散失。',
    r'The table shows the experimental data for two liquids P and Q. Assume no heat loss.',
    [P(3, 4, r'計算 P 和 Q 的比熱容量。', r'Calculate the specific heat capacities of P and Q.',
       r'$c_P = \dfrac{12000}{0.30\times19.0}$ (1M) $= %s$ ' % g(_cP) + UC + r' (1A)；$c_Q = \dfrac{12000}{0.25\times16.0} = %s$ ' % g(_cQ, 2) + UC + ' (1A)',
       r'$c_P = \dfrac{12000}{0.30\times19.0}$ (1M) $= %s$ ' % g(_cP) + UC + r' (1A); $c_Q = \dfrac{12000}{0.25\times16.0} = %s$ ' % g(_cQ, 2) + UC + ' (1A)', '1M+2A'),
     P(2, 3, r'一名學生說：「吸收相同的能量時，溫度上升較小的液體，比熱容量一定較大。」評論這說法。',
       r'A student says, "When absorbing the same energy, the liquid with the smaller temperature rise must have the larger specific heat capacity." Comment on this statement.',
       r'這說法不一定正確。$c = \dfrac{Q}{m\Delta T}$，還要考慮質量。(1) 只有在質量相同時才成立；要比較的是 $m\Delta T$（P：5.7，Q：4.0）。(1)',
       r'The statement is not necessarily correct. $c = \dfrac{Q}{m\Delta T}$, so the mass must also be considered. (1) It holds only for equal masses; the quantity to compare is $m\Delta T$ (P: 5.7, Q: 4.0). (1)', '1+1'),
     P(1, 2, r'哪一種液體較適合作冷卻劑？', r'Which liquid is more suitable as a coolant?',
       r'Q，因為它的比熱容量較大。(1)', r'Q, because it has the larger specific heat capacity. (1)', '1')],
    fig_zh=_t10('zh'), fig_en=_t10('en')))

# ---------------- shc S 7 ----------------
_Q = 0.80 * 385 * 50
Q.append(s(1, 2, 3,
    r'把 800 g 的銅由 15 °C 加熱至 65 °C，需要多少能量？（銅的比熱容量 = 385 ' + UC + '）',
    r'How much energy is needed to heat 800 g of copper from 15 °C to 65 °C? (Specific heat capacity of copper = 385 ' + UC + ')',
    r'$Q = mc\Delta T = 0.80\times385\times(65-15)$ (1M) $= %s$ J (1A)' % sci(_Q),
    r'$Q = mc\Delta T = 0.80\times385\times(65-15)$ (1M) $= %s$ J (1A)' % sci(_Q)))

Q.append(s(1, 2, 3,
    r'3.0 kJ 的能量令 0.25 kg 的某液體溫度上升 6.0 °C。假設沒有熱散失，求該液體的比熱容量。',
    r'3.0 kJ of energy raises the temperature of 0.25 kg of a liquid by 6.0 °C. Assuming no heat loss, find the specific heat capacity of the liquid.',
    r'$c = \dfrac{Q}{m\Delta T} = \dfrac{3000}{0.25\times6.0}$ (1M) $= 2000$ ' + UC + ' (1A)',
    r'$c = \dfrac{Q}{m\Delta T} = \dfrac{3000}{0.25\times6.0}$ (1M) $= 2000$ ' + UC + ' (1A)'))

_Q = 0.50 * CW * 48
Q.append(s(2, 2, 3,
    r'500 cm$^{3}$ 的熱水由 90 °C 冷卻至 42 °C。求水放出的能量。（1 cm$^{3}$ 水的質量 = 1 g）' + CWZ,
    r'500 cm$^{3}$ of hot water cools from 90 °C to 42 °C. Find the energy given out by the water. (Mass of 1 cm$^{3}$ of water = 1 g)' + CWE,
    r'$m = 0.50$ kg；$Q = 0.50\times4200\times(90-42)$ (1M) $= %s$ J (1A)' % sci(_Q),
    r'$m = 0.50$ kg; $Q = 0.50\times4200\times(90-42)$ (1M) $= %s$ J (1A)' % sci(_Q)))

_C = 1.8 * 460
Q.append(s(2, 3, 4,
    r'一個 1.8 kg 的鋼鍋（鋼的比熱容量 = 460 ' + UC + '）由 20 °C 加熱至 180 °C。求鋼鍋的熱容量及它吸收的能量。',
    r'A 1.8 kg steel pan (specific heat capacity of steel = 460 ' + UC + ') is heated from 20 °C to 180 °C. Find the heat capacity of the pan and the energy it absorbs.',
    r'$C = mc = 1.8\times460 = %d$ ' % _C + UH + r' (1A)；$Q = C\Delta T = %d\times160$ (1M) $= %s$ J (1A)' % (_C, sci(_C * 160)),
    r'$C = mc = 1.8\times460 = %d$ ' % _C + UH + r' (1A); $Q = C\Delta T = %d\times160$ (1M) $= %s$ J (1A)' % (_C, sci(_C * 160))))

_dT = 4560 / (0.30 * 380)
Q.append(s(2, 2, 3,
    r'一塊 0.30 kg、溫度為 18 °C 的黃銅吸收了 4.56 kJ 的能量。假設沒有熱散失，求黃銅的末溫。（黃銅的比熱容量 = 380 ' + UC + '）',
    r'A 0.30 kg brass block at 18 °C absorbs 4.56 kJ of energy. Assuming no heat loss, find the final temperature of the brass. (Specific heat capacity of brass = 380 ' + UC + ')',
    r'$\Delta T = \dfrac{4560}{0.30\times380} = %s$ °C (1M)；末溫 $= 18 + %s = %s$ °C (1A)' % (g(_dT, 2), g(_dT, 2), g(18 + _dT, 2)),
    r'$\Delta T = \dfrac{4560}{0.30\times380} = %s$ °C (1M); final temperature $= 18 + %s = %s$ °C (1A)' % (g(_dT, 2), g(_dT, 2), g(18 + _dT, 2))))

Q.append(s(2, 2, 3,
    r'2.0 kg 的水和 2.0 kg 的沙吸收相同的能量，水的溫度上升 3.0 °C。沙的溫度上升多少？假設沒有熱散失。（沙的比熱容量 = 840 ' + UC + '）' + CWZ,
    r'2.0 kg of water and 2.0 kg of sand absorb the same amount of energy. The temperature of the water rises by 3.0 °C. By how much does the temperature of the sand rise? Assume no heat loss. (Specific heat capacity of sand = 840 ' + UC + ')' + CWE,
    r'質量和能量相同，$\Delta T \propto \dfrac{1}{c}$ (1M)；$\Delta T = 3.0\times\dfrac{4200}{840} = 15$ °C (1A)',
    r'Same mass and energy, so $\Delta T \propto \dfrac{1}{c}$ (1M); $\Delta T = 3.0\times\dfrac{4200}{840} = 15$ °C (1A)'))

_c = 6000 / (0.50 * 12)
_mB = 4500 / (_c * 18)
Q.append(s(3, 3, 4,
    r'兩塊由同一種物料造成的物體 A 和 B。A 的質量為 0.50 kg，吸收 6.0 kJ 後溫度上升 12 °C；B 吸收 4.5 kJ 後溫度上升 18 °C。假設沒有熱散失，求 B 的質量。',
    r'Two objects A and B are made of the same material. A has mass 0.50 kg and its temperature rises by 12 °C after absorbing 6.0 kJ. The temperature of B rises by 18 °C after absorbing 4.5 kJ. Assuming no heat loss, find the mass of B.',
    r'$c = \dfrac{6000}{0.50\times12} = %d$ ' % _c + UC + r' (1M+1A)；$m_B = \dfrac{4500}{%d\times18} = %s$ kg (1A)' % (_c, g(_mB, 2)),
    r'$c = \dfrac{6000}{0.50\times12} = %d$ ' % _c + UC + r' (1M+1A); $m_B = \dfrac{4500}{%d\times18} = %s$ kg (1A)' % (_c, g(_mB, 2))))

# =====================================================================
# 課題 heater：電熱器加熱 —— MC 33
# =====================================================================
TP = 'heater'

# H1 易：求時間
_Q = 0.80 * CW * 60
Q.append(mc(1,
    r'一個 1500 W 的電熱器把 0.80 kg 的水由 20 °C 加熱至 80 °C。假設沒有熱散失，所需的時間是多少？' + CWZ,
    r'A 1500 W heater heats 0.80 kg of water from 20 °C to 80 °C. Assuming no heat loss, how long does it take?' + CWE,
    g(_Q / 1500) + ' s', [g(0.80 * CW * 80 / 1500) + ' s', g(_Q / 1.5e6) + ' s', g(0.80 * CW * 20 / 1500) + ' s'],
    r'$Pt = mc\Delta T$，$t = \dfrac{0.80\times4200\times(80-20)}{1500} = %s$ s。@1 用了末溫 80 °C 作 $\Delta T$；@2 把功率當作 $1.5\times10^{6}$ W（kW 與 W 換算錯）；@3 用了初溫 20 °C 作 $\Delta T$。' % g(_Q / 1500),
    r'$Pt = mc\Delta T$, so $t = \dfrac{0.80\times4200\times(80-20)}{1500} = %s$ s. @1 uses the final temperature 80 °C as $\Delta T$; @2 takes the power as $1.5\times10^{6}$ W (wrong kW–W conversion); @3 uses the initial temperature 20 °C as $\Delta T$.' % g(_Q / 1500)))

# H2 易：電能
Q.append(mc(1,
    r'一個 750 W 的電熱器開啟了 4.0 分鐘。它供給的電能是多少？',
    r'A 750 W heater is switched on for 4.0 minutes. How much electrical energy does it supply?',
    S(750 * 240) + ' J', [S(750 * 4) + ' J', S(0.75 * 240) + ' J', g(750 / 240) + ' J'],
    r'$E = Pt = 750\times(4.0\times60) = %s$ J。@1 沒有把分鐘換成秒；@2 用了 0.75（kW）而不是 750 W；@3 把功率除以時間（$\dfrac{750}{240}$），而不是相乘。' % sci(750 * 240),
    r'$E = Pt = 750\times(4.0\times60) = %s$ J. @1 does not convert minutes into seconds; @2 uses 0.75 (kW) instead of 750 W; @3 divides the power by the time ($\dfrac{750}{240}$) instead of multiplying.' % sci(750 * 240)))

# H3 易：求功率
_P = 1.0 * CW * 75 / 210
Q.append(mc(1,
    r'一個電熱水壺用 3.5 分鐘把 1.0 kg 的水由 25 °C 加熱至 100 °C。假設沒有熱散失，電熱水壺的功率是多少？' + CWZ,
    r'An electric kettle takes 3.5 minutes to heat 1.0 kg of water from 25 °C to 100 °C. Assuming no heat loss, what is the power of the kettle?' + CWE,
    g(_P) + ' W', [g(1.0 * CW * 100 / 210) + ' W', S(1.0 * CW * 75 / 3.5) + ' W', g(1.0 * CW * 25 / 210) + ' W'],
    r'$P = \dfrac{mc\Delta T}{t} = \dfrac{1.0\times4200\times75}{3.5\times60} = %s$ W。@1 用了 100 °C 作 $\Delta T$；@2 沒有把分鐘換成秒；@3 用了 25 °C 作 $\Delta T$。' % g(_P),
    r'$P = \dfrac{mc\Delta T}{t} = \dfrac{1.0\times4200\times75}{3.5\times60} = %s$ W. @1 uses 100 °C as $\Delta T$; @2 does not convert minutes into seconds; @3 uses 25 °C as $\Delta T$.' % g(_P)))

# H4 易：末溫
_dT = 400 * 120 / (0.50 * CW)
Q.append(mc(1,
    r'一個 400 W 的浸沒式電熱器放入 0.50 kg、溫度為 18 °C 的水中，開啟 2.0 分鐘。假設沒有熱散失，水的末溫是多少？' + CWZ,
    r'A 400 W immersion heater is placed in 0.50 kg of water at 18 °C and switched on for 2.0 minutes. Assuming no heat loss, what is the final temperature of the water?' + CWE,
    '%.1f °C' % (18 + _dT), ['%.1f °C' % _dT, '%.1f °C' % (18 + 400 * 2 / (0.5 * CW)), '%.1f °C' % (18 + 400 * 120 / CW)],
    r'$\Delta T = \dfrac{Pt}{mc} = \dfrac{400\times120}{0.50\times4200} = %.1f$ °C，末溫 $= 18 + %.1f = %.1f$ °C。@1 只是溫度上升；@2 沒有把分鐘換成秒；@3 漏了質量。' % (_dT, _dT, 18 + _dT),
    r'$\Delta T = \dfrac{Pt}{mc} = \dfrac{400\times120}{0.50\times4200} = %.1f$ °C, so the final temperature $= 18 + %.1f = %.1f$ °C. @1 is only the rise; @2 does not convert minutes into seconds; @3 leaves out the mass.' % (_dT, _dT, 18 + _dT)))

# H5 易：效率定義
Q.append(mc(1,
    r'電熱器的效率是',
    r'The efficiency of a heater is',
    (r'$\dfrac{\text{被加熱物體吸收的能量}}{\text{電熱器消耗的電能}}\times100\%$', r'$\dfrac{\text{energy absorbed by the heated object}}{\text{electrical energy used by the heater}}\times100\%$'),
    [(r'$\dfrac{\text{電熱器消耗的電能}}{\text{被加熱物體吸收的能量}}\times100\%$', r'$\dfrac{\text{electrical energy used by the heater}}{\text{energy absorbed by the heated object}}\times100\%$'),
     (r'$\dfrac{\text{散失到周圍的能量}}{\text{電熱器消耗的電能}}\times100\%$', r'$\dfrac{\text{energy lost to the surroundings}}{\text{electrical energy used by the heater}}\times100\%$'),
     (r'$\dfrac{\text{被加熱物體吸收的能量}}{\text{散失到周圍的能量}}\times100\%$', r'$\dfrac{\text{energy absorbed by the heated object}}{\text{energy lost to the surroundings}}\times100\%$')],
    r'效率 = 有用的輸出能量 ÷ 總輸入能量 × 100%。對電熱器而言，有用能量是物體吸收的能量 $mc\Delta T$，總輸入是電能 $Pt$。@1 把分子分母倒轉（會大於 100%）；@2 是損失的百分比；@3 的分母不是總輸入能量。'.replace('%', r'\%'),
    r'Efficiency = useful energy output ÷ total energy input × 100%. For a heater, the useful energy is the energy absorbed by the object, $mc\Delta T$, and the total input is the electrical energy $Pt$. @1 inverts the fraction (it would exceed 100%); @2 is the percentage lost; @3 does not use the total input as the denominator.'.replace('%', r'\%')))

# H6 易：有用功率
Q.append(mc(1,
    r'一個 2200 W 的電熱水壺的效率是 80%。電熱水壺把能量傳給水的速率是多少？'.replace('%', r'\%'),
    r'A 2200 W electric kettle has an efficiency of 80%. At what rate does the kettle transfer energy to the water?'.replace('%', r'\%'),
    '1760 W', ['2750 W', '440 W', '2200 W'],
    r'有用功率 $= 80\%\times2200 = 1760$ W。@1 用 2200 除以 0.80；@2 是散失的功率（20%）；@3 忽略了效率。'.replace('20%', r'20\%'),
    r'Useful power $= 80\%\times2200 = 1760$ W. @1 divides 2200 by 0.80; @2 is the power wasted (20%); @3 ignores the efficiency.'.replace('20%', r'20\%')))

# H7 易：求效率
Q.append(mc(1,
    r'一個電熱器供給了 60 kJ 的電能，水只吸收了 51 kJ。電熱器的效率是多少？',
    r'A heater supplies 60 kJ of electrical energy, but the water absorbs only 51 kJ. What is the efficiency of the heater?',
    r'85\%', [r'15\%', r'118\%', r'51\%'],
    r'效率 $= \dfrac{51}{60}\times100\% = 85\%$。@1 是散失能量的百分比；@2 把分子分母倒轉；@3 誤把水吸收的能量（kJ）直接當作百分比。',
    r'Efficiency $= \dfrac{51}{60}\times100\% = 85\%$. @1 is the percentage of energy lost; @2 inverts the fraction; @3 takes the energy absorbed (in kJ) directly as a percentage.'))

# H8 易：kW 與 s
Q.append(mc(1,
    r'一個 2.5 kW 的電熱器開啟了 90 s。它供給的能量是多少？',
    r'A 2.5 kW heater is switched on for 90 s. How much energy does it supply?',
    '225 kJ', ['225 J', S(2500 * 90 * 60 / 1000) + ' kJ', S(2.25e5) + ' kJ'],
    r'$E = Pt = 2500\times90 = 225\,000$ J $= 225$ kJ。@1 kW 與 W 換算錯，少了 1000 倍；@2 誤把 90 s 當作 90 分鐘，多乘了 60（$2500\times90\times60 = 1.35\times10^{7}$ J $= 1.35\times10^{4}$ kJ）；@3 把以 J 為單位的數值當作 kJ。',
    r'$E = Pt = 2500\times90 = 225\,000$ J $= 225$ kJ. @1 mixes up kW and W; @2 takes 90 s as 90 minutes, multiplying by an extra 60 ($2500\times90\times60 = 1.35\times10^{7}$ J $= 1.35\times10^{4}$ kJ); @3 writes the value in J as kJ.'))

# H9 易：比例
Q.append(mc(1,
    r'一個電熱器在 3.0 分鐘內令一杯水的溫度上升 8.0 °C。用同一個電熱器把一半質量的水加熱 3.0 分鐘，水溫上升多少？假設沒有熱散失。',
    r'A heater raises the temperature of a cup of water by 8.0 °C in 3.0 minutes. The same heater is used to heat half the mass of water for 3.0 minutes. By how much does the water temperature rise? Assume no heat loss.',
    '16 °C', ['4.0 °C', '8.0 °C', '32 °C'],
    r'$\Delta T = \dfrac{Pt}{mc}$，$P$、$t$、$c$ 不變，$\Delta T \propto \dfrac{1}{m}$。質量減半，溫度上升加倍：$2\times8.0 = 16$ °C。@1 把反比當正比；@2 以為溫度上升與質量無關；@3 乘了兩次 2。',
    r'$\Delta T = \dfrac{Pt}{mc}$. With $P$, $t$ and $c$ unchanged, $\Delta T \propto \dfrac{1}{m}$. Halving the mass doubles the rise: $2\times8.0 = 16$ °C. @1 treats the inverse proportion as direct; @2 thinks the rise does not depend on the mass; @3 multiplies by 2 twice.'))

# H10 易：焦耳計
_dT = 12600 / (0.25 * CW)
Q.append(mc(1,
    r'用連接焦耳計的電熱器加熱 0.25 kg、溫度為 22 °C 的水。關掉電熱器時，焦耳計顯示供給了 12.6 kJ 的能量。假設沒有熱散失，水的末溫是多少？' + CWZ,
    r'A heater connected to a joulemeter heats 0.25 kg of water at 22 °C. When the heater is switched off, the joulemeter shows that 12.6 kJ of energy has been supplied. Assuming no heat loss, what is the final temperature of the water?' + CWE,
    g(22 + _dT, 2) + ' °C', [g(_dT, 2) + ' °C', '%.1f °C' % (22 + 12.6 / (0.25 * CW)), g(22 - _dT, 2) + ' °C'],
    r'$\Delta T = \dfrac{12600}{0.25\times4200} = %s$ °C，末溫 $= 22 + %s = %s$ °C。@1 只是溫度上升；@2 沒有把 kJ 換成 J；@3 把溫度上升從初溫減去。' % (g(_dT, 2), g(_dT, 2), g(22 + _dT, 2)),
    r'$\Delta T = \dfrac{12600}{0.25\times4200} = %s$ °C, so the final temperature $= 22 + %s = %s$ °C. @1 is only the rise; @2 does not convert kJ into J; @3 subtracts the rise from the initial temperature.' % (g(_dT, 2), g(_dT, 2), g(22 + _dT, 2))))

# H11 中：效率求時間
_Q = 1.7 * CW * 78
_t = _Q / (0.9 * 2000)
Q.append(mc(2,
    r'一個 2.0 kW 的電熱水壺的效率是 90%，用來把 1.7 kg 的水由 22 °C 加熱至 100 °C。所需的時間是多少？'.replace('%', r'\%') + CWZ,
    r'A 2.0 kW electric kettle with an efficiency of 90% is used to heat 1.7 kg of water from 22 °C to 100 °C. How long does it take?'.replace('%', r'\%') + CWE,
    g(_t) + ' s', [g(_Q / 2000) + ' s', g(_Q * 0.9 / 2000) + ' s', g(1.7 * CW * 100 / 1800) + ' s'],
    r'水吸收的能量 $= 1.7\times4200\times78 = %s$ J；有用功率 $= 0.90\times2000 = 1800$ W；$t = \dfrac{%s}{1800} = %s$ s。@1 忽略了效率；@2 把效率乘在能量上（應除）；@3 用了 100 °C 作 $\Delta T$。' % (sci(_Q), sci(_Q), g(_t)),
    r'Energy absorbed by water $= 1.7\times4200\times78 = %s$ J; useful power $= 0.90\times2000 = 1800$ W; $t = \dfrac{%s}{1800} = %s$ s. @1 ignores the efficiency; @2 multiplies the energy by the efficiency (it should divide); @3 uses 100 °C as $\Delta T$.' % (sci(_Q), sci(_Q), g(_t))))

# H12 中：熱水爐功率
_P = 40 * CW * 30 / 1500
Q.append(mc(2,
    r'一部儲水式熱水爐在 25 分鐘內把 40 kg 的水由 18 °C 加熱至 48 °C。假設沒有熱散失，熱水爐的功率是多少？' + CWZ,
    r'A storage water heater heats 40 kg of water from 18 °C to 48 °C in 25 minutes. Assuming no heat loss, what is the power of the water heater?' + CWE,
    g(_P / 1000) + ' kW', [g(40 * CW * 30 / 25 / 1000) + ' kW', g(40 * CW * 48 / 1500 / 1000) + ' kW', g(40 * CW * 18 / 1500 / 1000) + ' kW'],
    r'$P = \dfrac{mc\Delta T}{t} = \dfrac{40\times4200\times30}{25\times60} = %s$ W $= %s$ kW。@1 沒有把分鐘換成秒；@2 用了 48 °C；@3 用了 18 °C。' % (g(_P), g(_P / 1000)),
    r'$P = \dfrac{mc\Delta T}{t} = \dfrac{40\times4200\times30}{25\times60} = %s$ W $= %s$ kW. @1 does not convert minutes into seconds; @2 uses 48 °C; @3 uses 18 °C.' % (g(_P), g(_P / 1000))))

# H13 中：咖啡機效率
_use = 0.25 * CW * 72
_in = 1350 * 60
_e = _use / _in * 100
Q.append(mc(2,
    r'一部 1350 W 的咖啡機在 60 s 內把 0.25 kg 的水由 20 °C 加熱至 92 °C。咖啡機的效率是多少？' + CWZ,
    r'A 1350 W coffee machine heats 0.25 kg of water from 20 °C to 92 °C in 60 s. What is the efficiency of the coffee machine?' + CWE,
    g(_e) + r'\%', [g(_in / _use * 100) + r'\%', g(100 - _e) + r'\%', g(_use / (1350 * 3600) * 100) + r'\%'],
    r'有用能量 $= 0.25\times4200\times72 = %s$ J；輸入能量 $= 1350\times60 = %s$ J；效率 $= %s\%%$。@1 把分子分母倒轉；@2 是散失能量的百分比；@3 把 60 s 當作 60 min 計算。' % (g(_use), g(_in), g(_e)),
    r'Useful energy $= 0.25\times4200\times72 = %s$ J; input energy $= 1350\times60 = %s$ J; efficiency $= %s\%%$. @1 inverts the fraction; @2 is the percentage lost; @3 treats 60 s as 60 min.' % (g(_use), g(_in), g(_e))))

# H14 中：散熱速率
_ab = 1.0 * CW * 6.0 / 60
Q.append(mc(2,
    r'一個 500 W 的電熱器加熱 1.0 kg 的水，水溫以每分鐘 6.0 °C 的速率上升。水散失能量到周圍的速率是多少？' + CWZ,
    r'A 500 W heater heats 1.0 kg of water. The water temperature rises at a rate of 6.0 °C per minute. At what rate is energy lost from the water to the surroundings?' + CWE,
    g(500 - _ab, 2) + ' W', [g(_ab) + ' W', g(500 + _ab) + ' W', S((500 - _ab) * 60, 2) + ' W'],
    r'水吸收能量的速率 $= mc\dfrac{\Delta T}{t} = 1.0\times4200\times\dfrac{6.0}{60} = %s$ W；散失速率 $= 500 - %s = %s$ W。@1 是水吸收能量的速率；@2 把兩者相加；@3 是每分鐘散失的能量（J），不是功率。' % (g(_ab), g(_ab), g(500 - _ab, 2)),
    r'Rate of energy absorbed by water $= mc\dfrac{\Delta T}{t} = 1.0\times4200\times\dfrac{6.0}{60} = %s$ W; rate of loss $= 500 - %s = %s$ W. @1 is the rate absorbed by the water; @2 adds the two; @3 is the energy lost per minute (in J), not a power.' % (g(_ab), g(_ab), g(500 - _ab, 2))))

# H15 中：符號比例求時間
Q.append(mc(2,
    r'一個 600 W 的電熱器用時間 $t$ 把質量為 $m$ 的水的溫度提高 $\Delta T$。一個 900 W 的電熱器要把質量為 $3m$ 的水的溫度提高 $2\Delta T$，需時多久？假設沒有熱散失。',
    r'A 600 W heater takes time $t$ to raise the temperature of water of mass $m$ by $\Delta T$. How long does a 900 W heater take to raise the temperature of water of mass $3m$ by $2\Delta T$? Assume no heat loss.',
    r'$4t$', [r'$2t$', r'$9t$', r'$\dfrac{t}{4}$'],
    r'設所需時間為 $t_2$。$t \propto \dfrac{m\Delta T}{P}$：$\dfrac{t_2}{t} = \dfrac{3\times2}{900/600} = \dfrac{6}{1.5} = 4$。@1 漏了 $\Delta T$ 加倍；@2 把功率的比乘了上去；@3 把比倒轉。',
    r'Let the time needed be $t_2$. $t \propto \dfrac{m\Delta T}{P}$: $\dfrac{t_2}{t} = \dfrac{3\times2}{900/600} = \dfrac{6}{1.5} = 4$. @1 leaves out the doubling of $\Delta T$; @2 multiplies by the power ratio; @3 inverts the ratio.'))

# H16 中：判斷題（熱散失）
Q.append(mcs(2,
    r'一個功率為 $P$ 的電熱器把質量為 $m$、初溫為 $\theta_i$ 的水加熱，時間為 $t$。加熱期間有熱散失到周圍。下列哪些敍述正確？\par (1) 水的實際末溫低於 $\theta_i + \dfrac{Pt}{mc}$。\par (2) 電熱器的效率等於 $\dfrac{Pt}{mc\Delta T}\times100\%$，其中 $\Delta T$ 是實際的溫度上升。\par (3) 水溫比室溫高得越多，散失能量的速率越大。',
    r'A heater of power $P$ heats water of mass $m$ and initial temperature $\theta_i$ for time $t$. During heating, energy is lost to the surroundings. Which of the following statements are correct?\par (1) The actual final temperature of the water is lower than $\theta_i + \dfrac{Pt}{mc}$.\par (2) The efficiency of the heater equals $\dfrac{Pt}{mc\Delta T}\times100\%$, where $\Delta T$ is the actual temperature rise.\par (3) The more the water temperature is above room temperature, the greater the rate of energy loss.',
    '13', ['1', '12', '23'],
    r'(1) 正確：部分能量散失，水吸收的能量少於 $Pt$。(2) 錯誤：效率 $= \dfrac{mc\Delta T}{Pt}\times100\%$，題中的式子倒轉了，會大於 100%。(3) 正確：溫度差越大，散熱越快。'.replace('100%。', r'100\%。'),
    r'(1) Correct: some energy is lost, so the water absorbs less than $Pt$. (2) Wrong: efficiency $= \dfrac{mc\Delta T}{Pt}\times100\%$; the given expression is inverted and would exceed 100%. (3) Correct: the larger the temperature difference, the faster the heat loss.'.replace('100%.', r'100\%.')))

# H17 中：kW、分鐘與 J
_E = 3000 * 40 * 60
Q.append(mc(2,
    r'一個 3.0 kW 的熱水爐開啟了 40 分鐘。它消耗的電能是多少？',
    r'A 3.0 kW water heater is switched on for 40 minutes. How much electrical energy does it use?',
    S(_E, 2) + ' J',
    [S(3000 * 40, 2) + ' J', S(3000 * 40 * 3600, 2) + ' J', S(3.0 * 2400, 2) + ' J'],
    r'$E = Pt = 3000\times(40\times60) = %s$ J。@1 沒有把分鐘換成秒；@2 把 40 分鐘當作 40 小時（$3000\times40\times3600$）；@3 用了 3.0 而不是 3000 W。' % sci(_E, 2),
    r'$E = Pt = 3000\times(40\times60) = %s$ J. @1 does not convert minutes into seconds; @2 treats 40 minutes as 40 hours ($3000\times40\times3600$); @3 uses 3.0 instead of 3000 W.' % sci(_E, 2)))

# H18 中：效率求末溫
_u = 800 * 0.75 * 180
_dT = _u / (0.60 * 2000)
Q.append(mc(2,
    r'一個 800 W 的電熱器效率為 75%，用來加熱 0.60 kg、溫度為 25 °C 的食油 3.0 分鐘。食油的末溫是多少？（食油的比熱容量 = 2000 '.replace('%', r'\%') + UC + '）',
    r'An 800 W heater with an efficiency of 75% heats 0.60 kg of cooking oil at 25 °C for 3.0 minutes. What is the final temperature of the oil? (Specific heat capacity of cooking oil = 2000 '.replace('%', r'\%') + UC + ')',
    g(25 + _dT) + ' °C', [g(25 + 800 * 180 / 1200) + ' °C', g(_dT, 2) + ' °C', g(25 + 800 * 180 / 0.75 / 1200) + ' °C'],
    r'食油吸收的能量 $= 0.75\times800\times180 = %s$ J；$\Delta T = \dfrac{%s}{0.60\times2000} = %s$ °C；末溫 $= %s$ °C。@1 忽略了效率；@2 只是溫度上升；@3 把能量除以 0.75（應乘）。' % (g(_u), g(_u), g(_dT, 2), g(25 + _dT)),
    r'Energy absorbed by oil $= 0.75\times800\times180 = %s$ J; $\Delta T = \dfrac{%s}{0.60\times2000} = %s$ °C; final temperature $= %s$ °C. @1 ignores the efficiency; @2 is only the rise; @3 divides by 0.75 (it should multiply).' % (g(_u), g(_u), g(_dT, 2), g(25 + _dT))))

# H19 中：金屬塊
_dT = 50 * 600 / (1.2 * 900)
Q.append(mc(2,
    r'一個 50 W 的電熱器插入一塊包有隔熱物料、質量為 1.2 kg 的鋁塊中，開啟 10 分鐘。假設沒有熱散失，鋁塊的溫度上升多少？（鋁的比熱容量 = 900 ' + UC + '）',
    r'A 50 W heater is inserted into an insulated aluminium block of mass 1.2 kg and switched on for 10 minutes. Assuming no heat loss, by how much does the temperature of the block rise? (Specific heat capacity of aluminium = 900 ' + UC + ')',
    g(_dT) + ' °C', [g(50 * 10 / (1.2 * 900)) + ' °C', g(50 * 600 / 900) + ' °C', g(50 * 600 / (1.2 * CW)) + ' °C'],
    r'$\Delta T = \dfrac{Pt}{mc} = \dfrac{50\times600}{1.2\times900} = %s$ °C。@1 沒有把分鐘換成秒；@2 漏了質量；@3 誤用了水的比熱容量。' % g(_dT),
    r'$\Delta T = \dfrac{Pt}{mc} = \dfrac{50\times600}{1.2\times900} = %s$ °C. @1 does not convert minutes into seconds; @2 leaves out the mass; @3 wrongly uses the specific heat capacity of water.' % g(_dT)))

# H21 中：θ–t 圖求功率
_gr = lambda L: fig_graph(L, [([(0, 20), (8, 60)], None, None, None, False)], 8, 0, 70, 0.5, 5, W[L]['time_min'], W[L]['temp'],
                          cell=0.5, xlab_every=2, ylab_every=2)
_P = 0.40 * CW * 5.0 / 60
Q.append(mc(2,
    r'一個電熱器加熱 0.40 kg 的水，水溫 $\theta$ 隨時間 $t$ 的變化如圖所示。假設沒有熱散失，電熱器的功率是多少？' + CWZ,
    r'A heater heats 0.40 kg of water. The graph shows the variation of the water temperature $\theta$ with time $t$. Assuming no heat loss, what is the power of the heater?' + CWE,
    g(_P) + ' W', [g(_P * 60) + ' W', g(0.40 * CW * (60 / 8) / 60) + ' W', S(_P * 1000) + ' W'],
    r'斜率 $= \dfrac{60-20}{8} = 5.0$ °C min$^{-1}$ $= \dfrac{5.0}{60}$ °C s$^{-1}$；$P = mc\times\text{斜率} = 0.40\times4200\times\dfrac{5.0}{60} = %s$ W。@1 沒有把每分鐘換成每秒；@2 用了 $\dfrac{60}{8}$，忽略了初溫 20 °C；@3 用了 400 g。' % g(_P),
    r'Slope $= \dfrac{60-20}{8} = 5.0$ °C min$^{-1}$ $= \dfrac{5.0}{60}$ °C s$^{-1}$; $P = mc\times\text{slope} = 0.40\times4200\times\dfrac{5.0}{60} = %s$ W. @1 does not convert per minute into per second; @2 uses $\dfrac{60}{8}$, ignoring the initial 20 °C; @3 uses 400 g.' % g(_P),
    **F(_gr)))

# H22 中：兩條線求質量比
_gr2 = lambda L: fig_graph(L, [([(0, 20), (8, 52)], 'X', (6.2, 45), 'above left', False),
                               ([(0, 20), (8, 32)], 'Y', (6.5, 28.6), 'below', False)], 8, 0, 60, 0.5, 4, W[L]['time_min'], W[L]['temp'],
                           cell=0.5, xlab_every=2, ylab_every=2)
Q.append(mc(2,
    r'兩個相同的電熱器分別加熱兩杯水 X 和 Y，兩杯水的初溫相同。圖中顯示水溫 $\theta$ 隨時間 $t$ 的變化。假設沒有熱散失，X 與 Y 的質量之比 $m_X : m_Y$ 是多少？',
    r'Two identical heaters heat two cups of water X and Y, which have the same initial temperature. The graph shows how the water temperature $\theta$ varies with time $t$. Assuming no heat loss, what is the ratio of the masses $m_X : m_Y$?',
    '3 : 8', ['8 : 3', '1 : 1', '9 : 64'],
    r'X 的斜率 $= \dfrac{52-20}{8} = 4.0$ °C min$^{-1}$，Y 的斜率 $= \dfrac{32-20}{8} = 1.5$ °C min$^{-1}$。$P$ 和 $c$ 相同，斜率 $= \dfrac{P}{mc} \propto \dfrac{1}{m}$，所以 $m_X : m_Y = 1.5 : 4.0 = 3:8$。@1 以為斜率與質量成正比；@2 以為功率相同便質量相同；@3 把比平方了。',
    r'Slope of X $= \dfrac{52-20}{8} = 4.0$ °C min$^{-1}$; slope of Y $= \dfrac{32-20}{8} = 1.5$ °C min$^{-1}$. With the same $P$ and $c$, slope $= \dfrac{P}{mc} \propto \dfrac{1}{m}$, so $m_X : m_Y = 1.5 : 4.0 = 3:8$. @1 assumes the slope is proportional to the mass; @2 assumes the same power means the same mass; @3 squares the ratio.',
    **F(_gr2)))

# H23 中：散失能量
_in = 1000 * 300
_ab = 1.0 * CW * 60
Q.append(mc(2,
    r'一個 1.0 kW 的電熱器用 5.0 分鐘把 1.0 kg 的水由 20 °C 加熱至 80 °C。散失到周圍的能量是多少？' + CWZ,
    r'A 1.0 kW heater takes 5.0 minutes to heat 1.0 kg of water from 20 °C to 80 °C. How much energy is lost to the surroundings?' + CWE,
    S(_in - _ab, 2) + ' J', [S(_ab) + ' J', S(_in, 2) + ' J', S(_in + _ab) + ' J'],
    r'供給的能量 $= 1000\times300 = %s$ J；水吸收 $= 1.0\times4200\times60 = %s$ J；散失 $= %s$ J。@1 是水吸收的能量；@2 是供給的總能量；@3 把兩者相加。' % (sci(_in, 2), sci(_ab), sci(_in - _ab, 2)),
    r'Energy supplied $= 1000\times300 = %s$ J; energy absorbed by water $= 1.0\times4200\times60 = %s$ J; energy lost $= %s$ J. @1 is the energy absorbed by the water; @2 is the total supplied; @3 adds the two.' % (sci(_in, 2), sci(_ab), sci(_in - _ab, 2))))

# H24 中：逆求質量
_m = 0.85 * 1800 * 240 / (CW * 80)
Q.append(mc(2,
    r'一個 1.8 kW、效率為 85% 的電熱水壺用 4.0 分鐘把壺內的水由 20 °C 加熱至 100 °C。壺內水的質量是多少？'.replace('%', r'\%') + CWZ,
    r'A 1.8 kW electric kettle with an efficiency of 85% takes 4.0 minutes to heat the water in it from 20 °C to 100 °C. What is the mass of the water in the kettle?'.replace('%', r'\%') + CWE,
    g(_m) + ' kg', [g(1800 * 240 / (CW * 80)) + ' kg', g(_m * 0.85) + ' kg', g(0.85 * 1800 * 240 / (CW * 100)) + ' kg'],
    r'$0.85\times1800\times240 = m\times4200\times80$，$m = %s$ kg。@1 忽略了效率；@2 乘了兩次效率；@3 用了 100 °C 作 $\Delta T$。' % g(_m),
    r'$0.85\times1800\times240 = m\times4200\times80$, so $m = %s$ kg. @1 ignores the efficiency; @2 multiplies by the efficiency twice; @3 uses 100 °C as $\Delta T$.' % g(_m)))

# H26 中：兩個電熱水壺
_t2 = 4.0 * (2.0 / 1.5) / 1.5
Q.append(mc(2,
    r'電熱水壺 A 用 4.0 分鐘把 1.5 kg 的水的溫度提高 $\Delta T$。電熱水壺 B 的功率是 A 的 1.5 倍。B 把 2.0 kg 的水的溫度同樣提高 $\Delta T$ 需時多久？假設沒有熱散失。',
    r'Electric kettle A takes 4.0 minutes to raise the temperature of 1.5 kg of water by $\Delta T$. Kettle B has 1.5 times the power of A. How long does B take to raise the temperature of 2.0 kg of water by the same $\Delta T$? Assume no heat loss.',
    g(_t2) + ' min', [g(4.0 * 2.0 / 1.5) + ' min', g(4.0 * 2.0 / 1.5 * 1.5) + ' min', g(4.0 / 1.5) + ' min'],
    r'$t \propto \dfrac{m}{P}$：$t_B = 4.0\times\dfrac{2.0}{1.5}\times\dfrac{1}{1.5} = %s$ min。@1 忽略了功率較大；@2 把功率的比乘了上去；@3 忽略了質量較大。' % g(_t2),
    r'$t \propto \dfrac{m}{P}$: $t_B = 4.0\times\dfrac{2.0}{1.5}\times\dfrac{1}{1.5} = %s$ min. @1 ignores the larger power; @2 multiplies by the power ratio; @3 ignores the larger mass.' % g(_t2)))

# H27 中：保持水溫所需功率
_P = 60 * CW * 0.50 / 600
Q.append(mc(2,
    r'一個魚缸盛有 60 kg 的水。關掉電熱器時，水溫每 10 分鐘下降 0.50 °C。要令水溫保持不變，電熱器的功率最少要多少？' + CWZ,
    r'A fish tank contains 60 kg of water. When the heater is off, the water temperature falls by 0.50 °C every 10 minutes. What is the minimum power of the heater needed to keep the water temperature constant?' + CWE,
    g(_P) + ' W', [S(60 * CW * 0.50 / 60) + ' W', S(60 * CW * 0.50 / 10) + ' W', S(60 * CW * 0.50) + ' W'],
    r'散熱速率 $= \dfrac{mc\Delta T}{t} = \dfrac{60\times4200\times0.50}{10\times60} = %s$ W。電熱器供給能量的速率最少要等於散熱速率。@1 只除以 60 s；@2 只除以 10（分鐘沒有換成秒）；@3 是 10 分鐘內散失的能量（J），不是功率。' % g(_P),
    r'Rate of heat loss $= \dfrac{mc\Delta T}{t} = \dfrac{60\times4200\times0.50}{10\times60} = %s$ W. The heater must supply energy at least at this rate. @1 divides by 60 s only; @2 divides by 10 only (minutes not converted into seconds); @3 is the energy lost in 10 minutes (in J), not a power.' % g(_P)))

# H29 中：曲線變平（判斷題）
_pts = [(t / 2, 68 - 48 * math.exp(-0.35 * t / 2)) for t in range(0, 33)]
_gr3 = lambda L: fig_graph(L, [(_pts, None, None, None, True)], 16, 0, 80, 1, 5, W[L]['time_min'], W[L]['temp'],
                           cell=0.4, xlab_every=2, ylab_every=2)
Q.append(mcs(2,
    r'一個功率恆定的電熱器加熱一杯沒有蓋的水，水溫 $\theta$ 隨時間 $t$ 的變化如圖所示。',
    r'A heater of constant power heats a cup of water without a lid. The graph shows how the water temperature $\theta$ varies with time $t$.',
    '12', ['1', '13', '123'],
    r'(1) 正確：水溫越高，與室溫的溫度差越大，散熱越快，所以升溫越來越慢。(2) 正確：溫度不再上升時，水吸收的淨能量為零，即散熱速率等於電熱器的功率。(3) 錯誤：題目說明功率恆定，曲線變平是散熱增加所致。',
    r'(1) Correct: the higher the water temperature, the larger the difference from room temperature, so heat is lost faster and the temperature rises more and more slowly. (2) Correct: when the temperature stops rising, the net energy absorbed is zero, so the rate of loss equals the power of the heater. (3) Wrong: the power is constant; the curve levels off because the heat loss increases.',
    **F(_gr3)))
Q[-1]['zh_after'] = r'下列哪些敍述正確？\par (1) 曲線越來越平，因為水溫越高，散熱的速率越大。\par (2) 水溫保持在約 68 °C 時，散熱的速率等於電熱器的功率。\par (3) 曲線變平，因為電熱器的功率逐漸減小。'
Q[-1]['en_after'] = r'Which of the following statements are correct?\par (1) The curve becomes less steep because the higher the water temperature, the greater the rate of heat loss.\par (2) When the water temperature stays at about 68 °C, the rate of heat loss equals the power of the heater.\par (3) The curve levels off because the power of the heater gradually decreases.'

# H28 難：連鍋的熱容量
_C = 450 + 1.2 * CW
_t = _C * 75 / 600
Q.append(mc(3,
    r'一個 600 W 的電熱器把一個熱容量為 450 ' + UH + ' 的鍋及鍋內 1.2 kg 的水一起由 25 °C 加熱至 100 °C。假設沒有熱散失，所需的時間是多少？' + CWZ,
    r'A 600 W heater heats a pot of heat capacity 450 ' + UH + ' together with 1.2 kg of water in it from 25 °C to 100 °C. Assuming no heat loss, how long does it take?' + CWE,
    g(_t) + ' s', [g(1.2 * CW * 75 / 600) + ' s', g(450 * 75 / 600) + ' s', g(_C * 100 / 600) + ' s'],
    r'總熱容量 $= 450 + 1.2\times4200 = %d$ ' % _C + UH + r'；$t = \dfrac{%d\times75}{600} = %s$ s。@1 漏了鍋；@2 只計算了鍋；@3 用了 100 °C 作 $\Delta T$。' % (_C, g(_t)),
    r'Total heat capacity $= 450 + 1.2\times4200 = %d$ ' % _C + UH + r'; $t = \dfrac{%d\times75}{600} = %s$ s. @1 leaves out the pot; @2 considers the pot only; @3 uses 100 °C as $\Delta T$.' % (_C, g(_t))))

# H32 難：由兩次實驗求散熱速率
Q.append(mc(3,
    r'一名學生先後用兩個不同的電熱器，把同一杯水由相同的初溫加熱至相同的末溫。用 300 W 的電熱器需時 10 分鐘；用 500 W 的電熱器需時 5.0 分鐘。假設兩次實驗中散熱的平均速率相同，散熱的平均速率是多少？',
    r'A student uses two different heaters, one after the other, to heat the same cup of water from the same initial temperature to the same final temperature. The 300 W heater takes 10 minutes and the 500 W heater takes 5.0 minutes. Assuming the average rate of heat loss is the same in both experiments, what is the average rate of heat loss?',
    '100 W', ['200 W', '50 W', '33.3 W'],
    r'水吸收的能量相同：$(300 - L)\times600 = (500 - L)\times300$，$180\,000 - 600L = 150\,000 - 300L$，$L = 100$ W。@1 只把兩個功率相減；@2 把兩次輸入能量之差 $(180\,000-150\,000)$ J 除以 600 s；@3 把該能量差除以兩次加熱的總時間 900 s。',
    r'The water absorbs the same energy: $(300 - L)\times600 = (500 - L)\times300$, so $180\,000 - 600L = 150\,000 - 300L$ and $L = 100$ W. @1 just subtracts the two powers; @2 divides the difference in input energy $(180\,000-150\,000)$ J by 600 s; @3 divides this energy difference by the total heating time of 900 s.'))

# H33 難：效率 + 壺的熱容量求末溫
_u = 0.90 * 2400 * 90
_C = 300 + 0.80 * CW
Q.append(mc(3,
    r'一個 2.4 kW、效率為 90% 的電熱水壺盛有 0.80 kg、溫度為 20 °C 的水。壺身的熱容量為 300 '.replace('%', r'\%') + UH + '。電熱水壺開啟 90 s 後，水的溫度是多少？假設壺身和水的溫度時刻相同。' + CWZ,
    r'A 2.4 kW electric kettle with an efficiency of 90% contains 0.80 kg of water at 20 °C. The heat capacity of the kettle body is 300 '.replace('%', r'\%') + UH + '. What is the water temperature after the kettle has been on for 90 s? Assume the kettle body and the water are always at the same temperature.' + CWE,
    g(20 + _u / _C) + ' °C', [g(20 + _u / (0.80 * CW)) + ' °C', g(20 + 2400 * 90 / _C) + ' °C', g(20 + 2400 * 90 / (0.80 * CW)) + ' °C'],
    r'有用能量 $= 0.90\times2400\times90 = %s$ J；總熱容量 $= 300 + 0.80\times4200 = %d$ ' % (g(_u), _C) + UH + r'；$\Delta T = \dfrac{%s}{%d} = %s$ °C；水溫 $= %s$ °C。@1 漏了壺身；@2 忽略了效率；@3 兩者都忽略了。' % (g(_u), _C, g(_u / _C), g(20 + _u / _C)),
    r'Useful energy $= 0.90\times2400\times90 = %s$ J; total heat capacity $= 300 + 0.80\times4200 = %d$ ' % (g(_u), _C) + UH + r'; $\Delta T = \dfrac{%s}{%d} = %s$ °C; water temperature $= %s$ °C. @1 leaves out the kettle body; @2 ignores the efficiency; @3 ignores both.' % (g(_u), _C, g(_u / _C), g(20 + _u / _C))))

# H34 難：每小時可供應多少杯熱水
_cup = 0.25 * CW * 70
_avail = 0.90 * 600 * 3600
_n = _avail / _cup
Q.append(mc(3,
    r'一部飲水機的發熱元件功率為 600 W，效率為 90%。每杯熱水是 0.25 kg，須由 25 °C 加熱至 95 °C。飲水機在一小時內最多可以供應多少杯熱水？'.replace('%', r'\%') + CWZ,
    r'The heating element of a water dispenser has a power of 600 W and an efficiency of 90%. Each cup of hot water is 0.25 kg and must be heated from 25 °C to 95 °C. What is the maximum number of cups of hot water the dispenser can supply in one hour?'.replace('%', r'\%') + CWE,
    '%d' % math.floor(_n), ['%d' % math.floor(600 * 3600 / _cup), '%d' % math.floor(0.81 * 600 * 3600 / _cup), '%d' % math.floor(_avail / (0.25 * CW * 95))],
    r'每杯所需能量 $= 0.25\times4200\times70 = %s$ J；一小時的有用能量 $= 0.90\times600\times3600 = %s$ J；$\dfrac{%s}{%s} = %s$，最多 %d 杯（不足一杯的不計）。@1 忽略了效率；@2 乘了兩次效率；@3 用了 95 °C 作 $\Delta T$。' % (g(_cup), sci(_avail), sci(_avail), g(_cup), g(_n), math.floor(_n)),
    r'Energy per cup $= 0.25\times4200\times70 = %s$ J; useful energy in one hour $= 0.90\times600\times3600 = %s$ J; $\dfrac{%s}{%s} = %s$, so at most %d cups (an incomplete cup does not count). @1 ignores the efficiency; @2 multiplies by the efficiency twice; @3 uses 95 °C as $\Delta T$.' % (g(_cup), sci(_avail), sci(_avail), g(_cup), g(_n), math.floor(_n))))

# H35 難：兩次加熱求功率（容器吸熱）
_Cc = (CW * 1.0 * 7 - CW * 0.5 * 12) / (12 - 7)
_P = (_Cc + 0.5 * CW) * 12 / 120
Q.append(mc(3,
    r'一個電熱器放在一個容器內加熱水。容器內有 0.50 kg 水時，電熱器開啟 2.0 分鐘令水溫上升 12 °C；把水換成 1.0 kg（初溫相同）時，開啟 2.0 分鐘令水溫上升 7.0 °C。容器的溫度時刻與水相同，並假設沒有熱散失至周圍。電熱器的功率是多少？' + CWZ,
    r'A heater heats water in a container. With 0.50 kg of water in the container, switching on the heater for 2.0 minutes raises the water temperature by 12 °C. With 1.0 kg of water instead (same initial temperature), 2.0 minutes of heating raises the temperature by 7.0 °C. The container is always at the same temperature as the water, and no heat is lost to the surroundings. What is the power of the heater?' + CWE,
    g(_P) + ' W', [g(0.5 * CW * 12 / 120) + ' W', g(1.0 * CW * 7 / 120) + ' W', S((_Cc + 0.5 * CW) * 12 / 2) + ' W'],
    r'設容器的熱容量為 $C$：$(C + 2100)\times12 = (C + 4200)\times7$，$5C = 4200$，$C = %d$ ' % _Cc + UH + r'。$P = \dfrac{(%d + 2100)\times12}{120} = %s$ W。@1 和 @2 都漏了容器吸收的能量；@3 沒有把分鐘換成秒。' % (_Cc, g(_P)),
    r'Let the heat capacity of the container be $C$: $(C + 2100)\times12 = (C + 4200)\times7$, so $5C = 4200$ and $C = %d$ ' % _Cc + UH + r'. $P = \dfrac{(%d + 2100)\times12}{120} = %s$ W. @1 and @2 both leave out the energy absorbed by the container; @3 does not convert minutes into seconds.' % (_Cc, g(_P))))

# H36 難：功率、時間 + 效率求末溫
_u = 0.85 * 3000 * 1800
_dT = _u / (60 * CW)
Q.append(mc(3,
    r'一部 3.0 kW 的熱水爐加熱 60 kg、溫度為 20 °C 的水 30 分鐘，熱水爐的效率是 85%。水的末溫是多少？'.replace('85%', r'85\%') + CWZ,
    r'A 3.0 kW water heater heats 60 kg of water at 20 °C for 30 minutes. The efficiency of the heater is 85%. What is the final temperature of the water?'.replace('85%', r'85\%') + CWE,
    g(20 + _dT) + ' °C', [g(20 + 3000 * 1800 / (60 * CW)) + ' °C', g(20 + _dT / 0.85 ** 2) + ' °C', g(_dT) + ' °C'],
    r'輸入能量 $= 3000\times(30\times60) = 5.40\times10^{6}$ J；有用能量 $= 0.85\times5.40\times10^{6} = %s$ J；$\Delta T = \dfrac{%s}{60\times4200} = %s$ °C；末溫 $= %s$ °C。@1 忽略了效率；@2 把能量除以 0.85（應乘）；@3 只是溫度上升。' % (sci(_u), sci(_u), g(_dT), g(20 + _dT)),
    r'Input energy $= 3000\times(30\times60) = 5.40\times10^{6}$ J; useful energy $= 0.85\times5.40\times10^{6} = %s$ J; $\Delta T = \dfrac{%s}{60\times4200} = %s$ °C; final temperature $= %s$ °C. @1 ignores the efficiency; @2 divides the energy by 0.85 (it should multiply); @3 is only the rise.' % (sci(_u), sci(_u), g(_dT), g(20 + _dT))))

# H37 難：低溫慢煮機（平均散熱速率）
_Q = 5.0 * CW * 40
Q.append(mc(3,
    r'一部 800 W 的低溫慢煮機把 5.0 kg 的水由 20 °C 加熱至 60 °C。加熱期間，水平均以 150 W 的速率散熱到周圍。所需的時間約是多少？' + CWZ,
    r'An 800 W sous-vide cooker heats 5.0 kg of water from 20 °C to 60 °C. During heating, the water loses energy to the surroundings at an average rate of 150 W. About how long does the heating take?' + CWE,
    g(_Q / 650 / 60) + ' min', [g(_Q / 800 / 60) + ' min', g(_Q / 950 / 60) + ' min', g(5.0 * CW * 60 / 650 / 60) + ' min'],
    r'水吸收能量的淨速率 $= 800 - 150 = 650$ W；$t = \dfrac{5.0\times4200\times40}{650} = %s$ s $= %s$ min。@1 忽略了散熱；@2 把散熱速率加在功率上；@3 用了 60 °C 作 $\Delta T$。' % (g(_Q / 650), g(_Q / 650 / 60)),
    r'Net rate of energy absorbed $= 800 - 150 = 650$ W; $t = \dfrac{5.0\times4200\times40}{650} = %s$ s $= %s$ min. @1 ignores the heat loss; @2 adds the loss rate to the power; @3 uses 60 °C as $\Delta T$.' % (g(_Q / 650), g(_Q / 650 / 60))))

# ---------------- heater SQ 20 ----------------

# HQ1 易：電熱水壺
_Q = 1.2 * CW * 75
Q.append(sq(1,
    r'圖中的電熱水壺盛有 1.2 kg、溫度為 25 °C 的水，接通後把水加熱至 100 °C。' + CWZ,
    r'The electric kettle shown contains 1.2 kg of water at 25 °C. It is switched on and heats the water to 100 °C.' + CWE,
    [P(2, 3, r'計算水吸收的能量。', r'Calculate the energy absorbed by the water.',
       r'$Q = mc\Delta T = 1.2\times4200\times(100-25)$ (1M) $= %s$ J (1A)' % sci(_Q),
       r'$Q = mc\Delta T = 1.2\times4200\times(100-25)$ (1M) $= %s$ J (1A)' % sci(_Q), '1M+1A'),
     P(2, 3, r'求把水加熱至 100 °C 所需的最短時間。', r'Find the minimum time needed to heat the water to 100 °C.',
       r'$t = \dfrac{Q}{P} = \dfrac{%s}{2200}$ (1M) $= %s$ s (1A)' % (sci(_Q), g(_Q / 2200)),
       r'$t = \dfrac{Q}{P} = \dfrac{%s}{2200}$ (1M) $= %s$ s (1A)' % (sci(_Q), g(_Q / 2200)), '1M+1A'),
     P(1, 2, r'實際所需的時間比 (b) 的答案長。試提出一個原因。', r'The actual time needed is longer than the answer in (b). Suggest one reason.',
       r'部分能量被壺身吸收／散失到周圍的空氣中。(1)', r'Some energy is absorbed by the kettle body / lost to the surrounding air. (1)', '1')],
    **F(lambda L: fig_kettle(L, ['2200 W', '1.7 L']))))

# HQ2 易：發泡膠杯 60 W
_E = 60 * 300
_dT = _E / (0.30 * CW)
Q.append(sq(1,
    r'圖中的發泡膠杯盛有 0.30 kg 的水，杯內放了一個 60 W 的浸沒式電熱器。電熱器開啟了 5.0 分鐘。' + CWZ,
    r'The polystyrene cup shown contains 0.30 kg of water with a 60 W immersion heater in it. The heater is switched on for 5.0 minutes.' + CWE,
    [P(2, 2, r'計算電熱器供給的能量。', r'Calculate the energy supplied by the heater.',
       r'$E = Pt = 60\times(5.0\times60)$ (1M) $= %d$ J (1A)' % _E, r'$E = Pt = 60\times(5.0\times60)$ (1M) $= %d$ J (1A)' % _E, '1M+1A'),
     P(2, 3, r'假設沒有熱散失，求水的溫度上升。', r'Assuming no heat loss, find the temperature rise of the water.',
       r'$\Delta T = \dfrac{%d}{0.30\times4200}$ (1M) $= %s$ °C (1A)' % (_E, g(_dT)),
       r'$\Delta T = \dfrac{%d}{0.30\times4200}$ (1M) $= %s$ °C (1A)' % (_E, g(_dT)), '1M+1A'),
     P(1, 2, r'實際量得的溫度上升較 (b) 的答案小。試提出一個原因。', r'The measured temperature rise is smaller than the answer in (b). Suggest one reason.',
       r'有熱散失到周圍（例如經杯蓋、溫度計孔）／部分能量被電熱器、溫度計和杯吸收。(1)',
       r'Heat is lost to the surroundings (e.g. through the lid or the thermometer hole) / some energy is absorbed by the heater, thermometer and cup. (1)', '1')],
    **F(lambda L: fig_cup(L, jm=False, rating='60 W'))))

# HQ3 易：溫度–時間數據表
_tt = [0, 1, 2, 3, 4]
_th = [20.0 + 3.0 * t for t in _tt]
_tb3 = lambda L: tab([['時間 / min' if L == 'zh' else 'Time / min'] + ['%d' % t for t in _tt],
                      ['水溫 / °C' if L == 'zh' else 'Water temperature / °C'] + ['%.1f' % x for x in _th]], '|l|c|c|c|c|c|')
Q.append(sq(1,
    r'一個 210 W 的電熱器加熱一杯水，下表記錄了水溫隨時間的變化。假設沒有熱散失。' + CWZ,
    r'A 210 W heater heats a cup of water. The table records how the water temperature changes with time. Assume no heat loss.' + CWE,
    [P(1, 1, r'水溫在 4 分鐘內上升了多少？', r'By how much does the water temperature rise in 4 minutes?',
       r'$32.0 - 20.0 = 12.0$ °C (1)', r'$32.0 - 20.0 = 12.0$ °C (1)', '1'),
     P(2, 2, r'計算電熱器在 4 分鐘內供給的能量。', r'Calculate the energy supplied by the heater in 4 minutes.',
       r'$E = 210\times(4\times60)$ (1M) $= %d$ J (1A)' % (210 * 240), r'$E = 210\times(4\times60)$ (1M) $= %d$ J (1A)' % (210 * 240), '1M+1A'),
     P(2, 3, r'由此求杯中水的質量。', r'Hence find the mass of the water in the cup.',
       r'$m = \dfrac{%d}{4200\times12.0}$ (1M) $= %s$ kg (1A)' % (210 * 240, g(210 * 240 / (CW * 12), 2)),
       r'$m = \dfrac{%d}{4200\times12.0}$ (1M) $= %s$ kg (1A)' % (210 * 240, g(210 * 240 / (CW * 12), 2)), '1M+1A')],
    fig_zh=_tb3('zh'), fig_en=_tb3('en')))

# HQ4 易：焦耳計（MJ）
_mj = 21.6 - 12.6
_E = _mj * 1e6
Q.append(sq(1,
    r'某晚，一部電熱水爐經一個焦耳計接上電源。圖中顯示焦耳計在晚上 9:00 和 9:50 的讀數（單位：MJ）。' + CWZ,
    r'One evening, an electric water heater is connected to the supply through a joulemeter. The figure shows the readings of the joulemeter at 9:00 p.m. and 9:50 p.m. (unit: MJ)' + CWE,
    [P(2, 2, r'求這段時間內熱水爐消耗的電能，以 J 表示。', r'Find the electrical energy used by the water heater during this time, in J.',
       r'$21.6 - 12.6 = 9.0$ MJ (1)；$= %s$ J (1)' % sci(_E, 2),
       r'$21.6 - 12.6 = 9.0$ MJ (1); $= %s$ J (1)' % sci(_E, 2), '1+1'),
     P(2, 3, r'求熱水爐的平均功率。', r'Find the average power of the water heater.',
       r'$P = \dfrac{%s}{50\times60}$ (1M) $= %s$ W（= 3.0 kW）(1A)' % (sci(_E, 2), g(_E / 3000)),
       r'$P = \dfrac{%s}{50\times60}$ (1M) $= %s$ W (= 3.0 kW) (1A)' % (sci(_E, 2), g(_E / 3000)), '1M+1A'),
     P(2, 3, r'若這些能量全部被 80 kg 的水吸收，水溫會上升多少？', r'If all this energy were absorbed by 80 kg of water, by how much would the water temperature rise?',
       r'$\Delta T = \dfrac{%s}{80\times4200}$ (1M) $= %s$ °C (1A)' % (sci(_E, 2), g(_E / (80 * CW))),
       r'$\Delta T = \dfrac{%s}{80\times4200}$ (1M) $= %s$ °C (1A)' % (sci(_E, 2), g(_E / (80 * CW))), '1M+1A')],
    **F(lambda L: fig_jm(L, 12.6, 21.6, '晚上 9:00' if L == 'zh' else '9:00 p.m.', '晚上 9:50' if L == 'zh' else '9:50 p.m.'))))

# HQ5 易：暖奶器
_Q = 0.15 * 3900 * 31
Q.append(sq(1,
    r'一個 200 W 的暖奶器把一樽 0.15 kg 的奶由 6 °C 加熱至 37 °C。（奶的比熱容量 = 3900 ' + UC + '）假設奶吸收了暖奶器供給的全部能量，奶樽的熱容量可忽略。',
    r'A 200 W bottle warmer heats a bottle of 0.15 kg of milk from 6 °C to 37 °C. (Specific heat capacity of milk = 3900 ' + UC + ') Assume that the milk absorbs all the energy supplied by the warmer, and the heat capacity of the bottle is negligible.',
    [P(2, 3, r'計算奶吸收的能量。', r'Calculate the energy absorbed by the milk.',
       r'$Q = 0.15\times3900\times(37-6)$ (1M) $= %s$ J (1A)' % sci(_Q), r'$Q = 0.15\times3900\times(37-6)$ (1M) $= %s$ J (1A)' % sci(_Q), '1M+1A'),
     P(2, 3, r'求所需的時間。', r'Find the time needed.',
       r'$t = \dfrac{%s}{200}$ (1M) $= %s$ s (1A)' % (sci(_Q), g(_Q / 200)), r'$t = \dfrac{%s}{200}$ (1M) $= %s$ s (1A)' % (sci(_Q), g(_Q / 200)), '1M+1A'),
     P(1, 2, r'暖奶器有蓋。蓋有甚麼作用？', r'The bottle warmer has a lid. What is the purpose of the lid?',
       r'減少熱散失（減少對流及蒸發散熱），令加熱較快。(1)', r'To reduce heat loss (by convection and evaporation), so that heating is faster. (1)', '1')]))

# HQ6 易：飲水機規格表
_Q = 2.0 * CW * 75
_tb6 = lambda L: tab([['功率', '1500 W'], ['熱水缸容量', '2.0 L'], ['出水溫度', '95 °C']] if L == 'zh' else
                     [['Power', '1500 W'], ['Capacity of hot-water tank', '2.0 L'], ['Output water temperature', '95 °C']], '|l|c|')
Q.append(sq(1,
    r'下表是一部飲水機的規格。熱水缸注滿了 20 °C 的水後開始加熱。假設沒有熱散失。（1 L 水的質量 = 1 kg）' + CWZ,
    r'The table shows the specifications of a water dispenser. The hot-water tank is filled with water at 20 °C and heating starts. Assume no heat loss. (Mass of 1 L of water = 1 kg)' + CWE,
    [P(2, 3, r'計算把整缸水加熱至出水溫度所需的能量。', r'Calculate the energy needed to heat the whole tank of water to the output temperature.',
       r'$Q = 2.0\times4200\times(95-20)$ (1M) $= %s$ J (1A)' % sci(_Q), r'$Q = 2.0\times4200\times(95-20)$ (1M) $= %s$ J (1A)' % sci(_Q), '1M+1A'),
     P(2, 3, r'求所需的時間，以分鐘表示。', r'Find the time needed, in minutes.',
       r'$t = \dfrac{%s}{1500} = %d$ s (1M) $= %s$ min (1A)' % (sci(_Q), _Q / 1500, g(_Q / 1500 / 60, 2)),
       r'$t = \dfrac{%s}{1500} = %d$ s (1M) $= %s$ min (1A)' % (sci(_Q), _Q / 1500, g(_Q / 1500 / 60, 2)), '1M+1A')],
    fig_zh=_tb6('zh'), fig_en=_tb6('en')))

# HQ7 中：鋁塊效率
_E = 50 * 480
_ab = 1.0 * 900 * 23.5
Q.append(sq(2,
    r'圖中一塊 1.0 kg 的鋁塊包有隔熱物料，一個 50 W 的電熱器插入鋁塊的孔內，開啟 8.0 分鐘。鋁塊的溫度上升了 23.5 °C。（鋁的比熱容量 = 900 ' + UC + '）',
    r'In the figure, a 1.0 kg aluminium block is wrapped in insulation. A 50 W heater is inserted into a hole in the block and switched on for 8.0 minutes. The temperature of the block rises by 23.5 °C. (Specific heat capacity of aluminium = 900 ' + UC + ')',
    [P(1, 2, r'求電熱器供給的能量。', r'Find the energy supplied by the heater.',
       r'$E = 50\times480 = %d$ J (1)' % _E, r'$E = 50\times480 = %d$ J (1)' % _E, '1'),
     P(2, 2, r'求鋁塊吸收的能量。', r'Find the energy absorbed by the aluminium block.',
       r'$Q = 1.0\times900\times23.5$ (1M) $= %d$ J (1A)' % _ab, r'$Q = 1.0\times900\times23.5$ (1M) $= %d$ J (1A)' % _ab, '1M+1A'),
     P(2, 2, r'求這個加熱過程的效率。', r'Find the efficiency of this heating process.',
       r'$\dfrac{%d}{%d}\times100\%%$ (1M) $= %s\%%$ (1A)' % (_ab, _E, g(_ab / _E * 100)),
       r'$\dfrac{%d}{%d}\times100\%%$ (1M) $= %s\%%$ (1A)' % (_ab, _E, g(_ab / _E * 100)), '1M+1A'),
     P(1, 2, r'提出一個可以提高效率的方法。', r'Suggest one way to increase the efficiency.',
       r'在電熱器及溫度計的孔內加數滴油，改善熱接觸／加厚隔熱物料或在鋁塊頂部也加上隔熱物料。(1)',
       r'Add a few drops of oil into the holes for the heater and the thermometer to improve thermal contact / use thicker insulation or also insulate the top of the block. (1)', '1')],
    **F(lambda L: fig_block(L, '鋁塊' if L == 'zh' else 'aluminium block', rating='50 W'))))

# HQ8 中：θ–t 圖
_gr8 = lambda L: fig_graph(L, [([(0, 20), (8, 52)], None, None, None, False)], 8, 0, 56, 0.5, 4, W[L]['time_min'], W[L]['temp'],
                           cell=0.5, xlab_every=2, ylab_every=2)
_rate = 4.0 / 60
_P = 0.50 * CW * _rate
Q.append(sq(2,
    r'一個電熱器加熱 0.50 kg 的水，水溫 $\theta$ 隨時間 $t$ 的變化如圖所示。假設沒有熱散失。' + CWZ,
    r'A heater heats 0.50 kg of water. The graph shows how the water temperature $\theta$ varies with time $t$. Assume no heat loss.' + CWE,
    [P(2, 3, r'求水溫上升的速率，以 °C s$^{-1}$ 表示。', r'Find the rate of rise of the water temperature, in °C s$^{-1}$.',
       r'斜率 $= \dfrac{52-20}{8\times60}$ (1M) $= %s$ °C s$^{-1}$ (1A)' % g(_rate),
       r'Slope $= \dfrac{52-20}{8\times60}$ (1M) $= %s$ °C s$^{-1}$ (1A)' % g(_rate), '1M+1A'),
     P(2, 2, r'求電熱器的功率。', r'Find the power of the heater.',
       r'$P = mc\dfrac{\Delta T}{t} = 0.50\times4200\times%s$ (1M) $= %s$ W (1A)' % (g(_rate), g(_P)),
       r'$P = mc\dfrac{\Delta T}{t} = 0.50\times4200\times%s$ (1M) $= %s$ W (1A)' % (g(_rate), g(_P)), '1M+1A'),
     P(2, 3, r'若用同一個電熱器加熱 1.0 kg、初溫同樣為 20 °C 的水，預測 6.0 分鐘時的水溫。',
       r'If the same heater heats 1.0 kg of water, also starting at 20 °C, predict the water temperature at 6.0 minutes.',
       r'質量加倍，升溫速率減半，即 2.0 °C min$^{-1}$ (1)；水溫 $= 20 + 2.0\times6.0 = 32$ °C (1)',
       r'Doubling the mass halves the rate of rise to 2.0 °C min$^{-1}$ (1); temperature $= 20 + 2.0\times6.0 = 32$ °C (1)', '1+1')],
    **F(_gr8)))

# HQ9 中：即熱式熱水器
_ab = 0.10 * CW * 25
_f2 = _ab / (CW * 30)
Q.append(sq(2,
    r'圖中的即熱式熱水器的發熱元件功率為 12 kW。水以 0.10 kg s$^{-1}$ 的穩定流率流過，入水溫度為 15 °C，出水溫度為 40 °C。' + CWZ,
    r'The heating element of the instantaneous water heater shown has a power of 12 kW. Water flows through it at a steady rate of 0.10 kg s$^{-1}$. The inlet temperature is 15 °C and the outlet temperature is 40 °C.' + CWE,
    [P(2, 3, r'計算水每秒吸收的能量。', r'Calculate the energy absorbed by the water per second.',
       r'$0.10\times4200\times(40-15)$ (1M) $= %d$ J（即 %d W）(1A)' % (_ab, _ab),
       r'$0.10\times4200\times(40-15)$ (1M) $= %d$ J (i.e. %d W) (1A)' % (_ab, _ab), '1M+1A'),
     P(2, 2, r'求熱水器的效率。', r'Find the efficiency of the water heater.',
       r'$\dfrac{%d}{12\,000}\times100\%%$ (1M) $= %s\%%$ (1A)' % (_ab, g(_ab / 12000 * 100)),
       r'$\dfrac{%d}{12\,000}\times100\%%$ (1M) $= %s\%%$ (1A)' % (_ab, g(_ab / 12000 * 100)), '1M+1A'),
     P(2, 3, r'用家想出水溫度為 45 °C。若功率和效率不變，水的流率應調至多少？', r'The user wants an outlet temperature of 45 °C. If the power and efficiency are unchanged, what should the flow rate be adjusted to?',
       r'$%d = f\times4200\times(45-15)$ (1M)，$f = %s$ kg s$^{-1}$ (1A)' % (_ab, g(_f2)),
       r'$%d = f\times4200\times(45-15)$ (1M), $f = %s$ kg s$^{-1}$ (1A)' % (_ab, g(_f2)), '1M+1A')],
    **F(lambda L: fig_flow(L, '15 °C', '40 °C', '12 kW'))))

# HQ11 中：魚缸加熱及散熱
_Q = 30 * CW * 4
_t0 = _Q / 200
_t1 = _t0 + 3600
_L = 200 - _Q / _t1
Q.append(sq(2,
    r'一個魚缸盛有 30 kg 的水，用一個 200 W 的電熱器把水由 22 °C 加熱至 26 °C。' + CWZ,
    r'A fish tank contains 30 kg of water. A 200 W heater heats the water from 22 °C to 26 °C.' + CWE,
    [P(2, 3, r'假設沒有熱散失，求所需的時間，以分鐘表示。', r'Assuming no heat loss, find the time needed, in minutes.',
       r'$t = \dfrac{30\times4200\times4}{200}$ (1M) $= %d$ s $= %s$ min (1A)' % (_t0, g(_t0 / 60, 2)),
       r'$t = \dfrac{30\times4200\times4}{200}$ (1M) $= %d$ s $= %s$ min (1A)' % (_t0, g(_t0 / 60, 2)), '1M+1A'),
     P(3, 4, r'實際所需的時間比 (a) 的答案長 1.0 小時。求加熱期間散熱的平均速率。', r'The actual time is 1.0 hour longer than the answer in (a). Find the average rate of heat loss during heating.',
       r'實際時間 $= %d + 3600 = %d$ s (1M)；水吸收能量的平均速率 $= \dfrac{%s}{%d} = %s$ W (1M)；散熱速率 $= 200 - %s = %s$ W (1A)' % (_t0, _t1, sci(_Q), _t1, g(_Q / _t1), g(_Q / _t1), g(_L)),
       r'Actual time $= %d + 3600 = %d$ s (1M); average rate of energy absorbed $= \dfrac{%s}{%d} = %s$ W (1M); rate of heat loss $= 200 - %s = %s$ W (1A)' % (_t0, _t1, sci(_Q), _t1, g(_Q / _t1), g(_Q / _t1), g(_L)), '2M+1A'),
     P(1, 2, r'提出一個減少魚缸散熱的方法。', r'Suggest one way to reduce the heat loss from the fish tank.',
       r'在魚缸頂加蓋（減少蒸發及對流散熱）／在缸壁外加隔熱物料。(1)', r'Put a cover on top of the tank (reducing evaporation and convection) / insulate the sides of the tank. (1)', '1')]))

# HQ12 中：兩個電熱器比較（表）
_need = 0.60 * CW * 30
_tA, _tB = _need / (500 * 0.90), _need / (800 * 0.945)
_tb12 = lambda L: tab([['電熱器' if L == 'zh' else 'Heater', 'A', 'B'],
                       ['功率 / W' if L == 'zh' else 'Power / W', '500', '800'],
                       ['所需時間 / s' if L == 'zh' else 'Time taken / s', '%d' % round(_tA), '%d' % round(_tB)]], '|l|c|c|')
_eA, _eB = _need / (500 * round(_tA)) * 100, _need / (800 * round(_tB)) * 100
Q.append(sq(2,
    r'一名學生分別用電熱器 A 和 B，把兩杯相同的水（每杯 0.60 kg）的溫度提高 30 °C，所需的時間如下表。' + CWZ,
    r'A student uses heaters A and B to raise the temperature of two identical cups of water (0.60 kg each) by 30 °C. The times taken are shown in the table.' + CWE,
    [P(4, 5, r'計算兩個電熱器的效率。', r'Calculate the efficiency of each heater.',
       r'水吸收的能量 $= 0.60\times4200\times30 = %d$ J (1M)；A：$\dfrac{%d}{500\times%d} = %s\%%$ (1M+1A)；B：$\dfrac{%d}{800\times%d} = %s\%%$ (1A)' % (_need, _need, round(_tA), g(_eA), _need, round(_tB), g(_eB)),
       r'Energy absorbed by water $= 0.60\times4200\times30 = %d$ J (1M); A: $\dfrac{%d}{500\times%d} = %s\%%$ (1M+1A); B: $\dfrac{%d}{800\times%d} = %s\%%$ (1A)' % (_need, _need, round(_tA), g(_eA), _need, round(_tB), g(_eB)), '2M+2A'),
     P(2, 3, r'解釋為何功率較大的電熱器效率較高。', r'Explain why the heater with the greater power has a higher efficiency.',
       r'功率較大，加熱所需的時間較短。(1) 水在較短時間內散失到周圍的能量較少，所以有用能量所佔的比例較大。(1)',
       r'With greater power, the heating time is shorter. (1) Less energy is lost to the surroundings in the shorter time, so a larger fraction of the input energy is useful. (1)', '1+1')],
    fig_zh=_tb12('zh'), fig_en=_tb12('en')))

# HQ13 中：充油式電暖爐
_Q = 8.0 * 2000 * 50
Q.append(sq(2,
    r'一部 1.5 kW 的充油式電暖爐內有 8.0 kg 的油（比熱容量 = 2000 ' + UC + '）。發熱元件把油由 20 °C 加熱至 70 °C。',
    r'A 1.5 kW oil-filled radiator contains 8.0 kg of oil (specific heat capacity = 2000 ' + UC + '). The heating element heats the oil from 20 °C to 70 °C.',
    [P(2, 3, r'假設發熱元件供給的能量全部被油吸收，求所需的時間。', r'Assuming all the energy from the element is absorbed by the oil, find the time needed.',
       r'$t = \dfrac{8.0\times2000\times50}{1500}$ (1M) $= %s$ s (1A)' % g(_Q / 1500), r'$t = \dfrac{8.0\times2000\times50}{1500}$ (1M) $= %s$ s (1A)' % g(_Q / 1500), '1M+1A'),
     P(2, 3, r'若只有 80% 的能量被油吸收，所需的時間是多少？'.replace('%', r'\%'), r'If only 80% of the energy is absorbed by the oil, what is the time needed?'.replace('%', r'\%'),
       r'$t = \dfrac{%s}{0.80\times1500}$ (1M) $= %s$ s (1A)' % (sci(_Q, 2), g(_Q / 1200)), r'$t = \dfrac{%s}{0.80\times1500}$ (1M) $= %s$ s (1A)' % (sci(_Q, 2), g(_Q / 1200)), '1M+1A'),
     P(1, 2, r'關掉電暖爐後，它仍可以保持溫暖一段頗長的時間。試解釋。', r'After the radiator is switched off, it stays warm for quite a long time. Explain.',
       r'油的質量和比熱容量都頗大（熱容量大），溫度每下降 1 °C 都放出大量能量，所以冷卻得慢。(1)',
       r'The oil has a fairly large mass and specific heat capacity (large heat capacity), so it gives out a lot of energy for each 1 °C fall and cools slowly. (1)', '1')]))

# HQ15 中：電熱水壺效率
_Q = 0.75 * CW * 78
_e = _Q / (1850 * 180) * 100
Q.append(sq(2,
    r'一名學生用圖中的電熱水壺把 0.75 kg 的水由 22 °C 加熱至 100 °C。' + CWZ,
    r'A student uses the electric kettle shown to heat 0.75 kg of water from 22 °C to 100 °C.' + CWE,
    [P(2, 3, r'計算水吸收的能量。', r'Calculate the energy absorbed by the water.',
       r'$Q = 0.75\times4200\times(100-22)$ (1M) $= %s$ J (1A)' % sci(_Q), r'$Q = 0.75\times4200\times(100-22)$ (1M) $= %s$ J (1A)' % sci(_Q), '1M+1A'),
     P(2, 3, r'實際加熱需時 3.0 分鐘。求電熱水壺的效率。', r'The heating actually takes 3.0 minutes. Find the efficiency of the kettle.',
       r'$\dfrac{%s}{1850\times180}\times100\%%$ (1M) $= %s\%%$ (1A)' % (sci(_Q), g(_e)),
       r'$\dfrac{%s}{1850\times180}\times100\%%$ (1M) $= %s\%%$ (1A)' % (sci(_Q), g(_e)), '1M+1A'),
     P(2, 3, r'寫出兩個能量浪費的途徑。', r'State two ways in which energy is wasted.',
       r'任何兩項：壺身及發熱元件吸收能量；經壺身以傳導／對流／輻射散失到周圍；水蒸發帶走能量。(1+1)',
       r'Any two: energy absorbed by the kettle body and the heating element; heat lost to the surroundings through the body by conduction/convection/radiation; energy carried away by evaporation of water. (1+1)', '1+1')],
    **F(lambda L: fig_kettle(L, ['1850 W', '1.0 L']))))

# HQ16 中：電暖墊
_Q = 0.50 * 3200 * 35
_Pa = _Q / 360
Q.append(sq(2,
    r'一個電暖墊用 6.0 分鐘把墊內 0.50 kg 的凝膠（比熱容量 = 3200 ' + UC + '）由 20 °C 加熱至 55 °C。',
    r'An electric heating pad takes 6.0 minutes to heat 0.50 kg of gel inside it (specific heat capacity = 3200 ' + UC + ') from 20 °C to 55 °C.',
    [P(2, 3, r'計算凝膠吸收的能量。', r'Calculate the energy absorbed by the gel.',
       r'$Q = 0.50\times3200\times(55-20)$ (1M) $= %d$ J (1A)' % _Q, r'$Q = 0.50\times3200\times(55-20)$ (1M) $= %d$ J (1A)' % _Q, '1M+1A'),
     P(2, 2, r'求凝膠吸收能量的平均速率。', r'Find the average rate at which the gel absorbs energy.',
       r'$\dfrac{%d}{6.0\times60}$ (1M) $= %s$ W (1A)' % (_Q, g(_Pa)), r'$\dfrac{%d}{6.0\times60}$ (1M) $= %s$ W (1A)' % (_Q, g(_Pa)), '1M+1A'),
     P(2, 2, r'電暖墊的功率為 180 W。求它的效率。', r'The power of the heating pad is 180 W. Find its efficiency.',
       r'$\dfrac{%s}{180}\times100\%%$ (1M) $= %s\%%$ (1A)' % (g(_Pa), g(_Pa / 180 * 100)),
       r'$\dfrac{%s}{180}\times100\%%$ (1M) $= %s\%%$ (1A)' % (g(_Pa), g(_Pa / 180 * 100)), '1M+1A')]))

# HQ17 中：發泡膠杯 vs 玻璃燒杯
_E = 40 * 180
_dT = _E / (0.20 * CW)
Q.append(sq(2,
    r'一名學生用圖中的裝置，以一個 40 W 的浸沒式電熱器加熱發泡膠杯內 0.20 kg 的水 3.0 分鐘。' + CWZ,
    r'A student uses the set-up shown to heat 0.20 kg of water in a polystyrene cup for 3.0 minutes with a 40 W immersion heater.' + CWE,
    [P(1, 2, r'求電熱器供給的能量。', r'Find the energy supplied by the heater.',
       r'$E = 40\times180 = %d$ J (1)' % _E, r'$E = 40\times180 = %d$ J (1)' % _E, '1'),
     P(2, 3, r'假設沒有熱散失，求預期的溫度上升。', r'Assuming no heat loss, find the expected temperature rise.',
       r'$\Delta T = \dfrac{%d}{0.20\times4200}$ (1M) $= %s$ °C (1A)' % (_E, g(_dT)), r'$\Delta T = \dfrac{%d}{0.20\times4200}$ (1M) $= %s$ °C (1A)' % (_E, g(_dT)), '1M+1A'),
     P(2, 3, r'該學生改用沒有蓋的玻璃燒杯重做實驗，量得的溫度上升明顯較小。提出兩個原因。',
       r'The student repeats the experiment with an uncovered glass beaker, and the measured temperature rise is clearly smaller. Give two reasons.',
       r'玻璃是較好的熱導體，經杯壁傳導散失的熱較多；(1) 沒有蓋，經對流及蒸發散失的熱較多／玻璃燒杯本身吸收較多能量（熱容量較大）。(1)',
       r'Glass is a better conductor of heat, so more heat is lost by conduction through the wall; (1) without a lid, more heat is lost by convection and evaporation / the glass beaker itself absorbs more energy (larger heat capacity). (1)', '1+1')],
    **F(lambda L: fig_cup(L, jm=False, rating='40 W'))))

# HQ21 中：不同功率（表）
_Ps = [100, 150, 200, 300]
_Pt = 0.40 * 3000 * 15
_tb21 = lambda L: tab([[r'功率 $P$ / W' if L == 'zh' else r'Power $P$ / W'] + ['%d' % p for p in _Ps],
                       [r'所需時間 $t$ / s' if L == 'zh' else r'Time taken $t$ / s'] + ['%d' % (_Pt / p) for p in _Ps]], '|l|c|c|c|c|')
Q.append(sq(2,
    r'一名學生用不同功率的電熱器，每次把 0.40 kg 的同一種液體由室溫加熱，使其溫度上升 15 °C，所需的時間如下表。假設沒有熱散失。',
    r'A student uses heaters of different powers to heat 0.40 kg of the same liquid from room temperature, raising its temperature by 15 °C each time. The times taken are shown in the table. Assume no heat loss.',
    [P(2, 3, r'證明 $t$ 與 $P$ 成反比，並說明乘積 $Pt$ 代表甚麼。', r'Show that $t$ is inversely proportional to $P$, and state what the product $Pt$ represents.',
       r'$Pt = 100\times180 = 150\times120 = 200\times90 = 300\times60 = %d$ J，是常數 (1)；$Pt$ 是液體吸收的能量（使溫度上升 15 °C 所需）(1)' % _Pt,
       r'$Pt = 100\times180 = 150\times120 = 200\times90 = 300\times60 = %d$ J, a constant (1); $Pt$ is the energy absorbed by the liquid (needed for a 15 °C rise) (1)' % _Pt, '1+1'),
     P(2, 3, r'求該液體的比熱容量。', r'Find the specific heat capacity of the liquid.',
       r'$c = \dfrac{%d}{0.40\times15}$ (1M) $= 3000$ ' % _Pt + UC + ' (1A)', r'$c = \dfrac{%d}{0.40\times15}$ (1M) $= 3000$ ' % _Pt + UC + ' (1A)', '1M+1A'),
     P(1, 2, r'預測用 240 W 的電熱器所需的時間。', r'Predict the time needed with a 240 W heater.',
       r'$t = \dfrac{%d}{240} = %s$ s (1)' % (_Pt, g(_Pt / 240, 2)), r'$t = \dfrac{%d}{240} = %s$ s (1)' % (_Pt, g(_Pt / 240, 2)), '1')],
    fig_zh=_tb21('zh'), fig_en=_tb21('en')))

# HQ18 難：電熱水壺 t–m 數據（壺的熱容量）
_Pk, _Ck = 2000, 500
_ms = [0.5, 1.0, 1.5, 2.0]
_ts = [(_Ck + CW * m) * 80 / _Pk for m in _ms]
_tb18 = lambda L: tab([['水的質量 / kg' if L == 'zh' else 'Mass of water / kg'] + ['%.1f' % m for m in _ms],
                       ['所需時間 / s' if L == 'zh' else 'Time taken / s'] + ['%d' % round(t) for t in _ts]], '|l|c|c|c|c|')
_dt = _ts[1] - _ts[0]
Q.append(sq(3,
    r'一名學生用同一個電熱水壺，每次把不同質量的水由 20 °C 加熱至 100 °C，所需的時間如下表。每次開始時壺身的溫度都是 20 °C，壺身的溫度時刻與水相同。假設沒有熱散失至周圍。' + CWZ,
    r'A student uses the same electric kettle to heat different masses of water from 20 °C to 100 °C each time. The times taken are shown in the table. The kettle body starts at 20 °C each time and is always at the same temperature as the water. Assume no heat is lost to the surroundings.' + CWE,
    [P(1, 2, r'解釋為何把水的質量加倍，所需的時間卻不是加倍。', r'Explain why doubling the mass of water does not double the time taken.',
       r'壺身也要吸收能量升溫，這部分能量與水的質量無關。(1)', r'The kettle body also absorbs energy as it warms up, and this energy does not depend on the mass of water. (1)', '1'),
     P(3, 4, r'利用每多加 0.50 kg 水所增加的時間，求電熱水壺的功率。', r'Using the increase in time for each extra 0.50 kg of water, find the power of the kettle.',
       r'每多 0.50 kg 增加 $%d$ s (1)；$P\times%d = 0.50\times4200\times80$ (1M)；$P = %s$ W (1A)' % (round(_dt), round(_dt), g(_Pk)),
       r'Each extra 0.50 kg adds $%d$ s (1); $P\times%d = 0.50\times4200\times80$ (1M); $P = %s$ W (1A)' % (round(_dt), round(_dt), g(_Pk)), '1+1M+1A'),
     P(2, 3, r'求壺身的熱容量。', r'Find the heat capacity of the kettle body.',
       r'$%d\times%d = (C + 0.50\times4200)\times80$ (1M)；$C = %d$ ' % (_Pk, round(_ts[0]), _Ck) + UH + ' (1A)',
       r'$%d\times%d = (C + 0.50\times4200)\times80$ (1M); $C = %d$ ' % (_Pk, round(_ts[0]), _Ck) + UH + ' (1A)', '1M+1A')],
    fig_zh=_tb18('zh'), fig_en=_tb18('en')))

# HQ19 難：加熱後關掉（由冷卻估算散熱）
_pts = [(0, 20), (5, 35), (10, 32)]
_gr19 = lambda L: fig_graph(L, [(_pts, None, None, None, False)], 10, 18, 38, 0.5, 1, W[L]['time_min'], W[L]['temp'],
                            cell=0.4, xlab_every=2, ylab_every=2)
_P0 = 0.80 * CW * 3.0 / 60
_L = 0.80 * CW * 0.6 / 60
Q.append(sq(3,
    r'一名學生用電熱器加熱 0.80 kg 的水，在 $t = 5.0$ min 時關掉電熱器，並繼續記錄水溫。水溫 $\theta$ 隨時間 $t$ 的變化如圖所示。' + CWZ,
    r'A student heats 0.80 kg of water with a heater, switches the heater off at $t = 5.0$ min and continues to record the water temperature. The graph shows how the water temperature $\theta$ varies with time $t$.' + CWE,
    [P(2, 3, r'假設加熱期間沒有熱散失，由線圖估算電熱器的功率。', r'Assuming no heat loss during heating, estimate the power of the heater from the graph.',
       r'升溫速率 $= \dfrac{35-20}{5.0} = 3.0$ °C min$^{-1}$；$P = 0.80\times4200\times\dfrac{3.0}{60}$ (1M) $= %s$ W (1A)' % g(_P0),
       r'Rate of rise $= \dfrac{35-20}{5.0} = 3.0$ °C min$^{-1}$; $P = 0.80\times4200\times\dfrac{3.0}{60}$ (1M) $= %s$ W (1A)' % g(_P0), '1M+1A'),
     P(2, 3, r'求關掉電熱器後水散熱的速率。', r'Find the rate of heat loss from the water after the heater is switched off.',
       r'降溫速率 $= \dfrac{35-32}{5.0} = 0.60$ °C min$^{-1}$；散熱速率 $= 0.80\times4200\times\dfrac{0.60}{60}$ (1M) $= %s$ W (1A)' % g(_L),
       r'Rate of fall $= \dfrac{35-32}{5.0} = 0.60$ °C min$^{-1}$; rate of heat loss $= 0.80\times4200\times\dfrac{0.60}{60}$ (1M) $= %s$ W (1A)' % g(_L), '1M+1A'),
     P(2, 3, r'假設加熱期間散熱的速率與 (b) 的相同，估算電熱器的實際功率。', r'Assuming the rate of heat loss during heating is the same as in (b), estimate the actual power of the heater.',
       r'$P = %s + %s$ (1M) $= %s$ W (1A)' % (g(_P0), g(_L), g(_P0 + _L)), r'$P = %s + %s$ (1M) $= %s$ W (1A)' % (g(_P0), g(_L), g(_P0 + _L)), '1M+1A'),
     P(1, 2, r'(c) 的估算值偏高還是偏低？試解釋。', r'Is the estimate in (c) too high or too low? Explain.',
       r'偏高。加熱期間大部分時間水溫低於 35 °C，與室溫的溫度差較小，平均散熱速率小於 (b) 的值。(1)',
       r'Too high. For most of the heating time the water was below 35 °C, so its temperature difference from the room was smaller and the average rate of loss was less than the value in (b). (1)', '1')],
    **F(_gr19)))

# HQ20 難：太陽能熱水器 + 電熱器（表）
_M = 150
_Qs = _M * CW * 17
_Qe = _M * CW * 20
_te = _Qe / (0.90 * 3000)
_tb20 = lambda L: tab(([['水缸內水的質量', '150 kg'], ['早上水溫', '18 °C'], ['太陽能板加熱後的水溫', '35 °C'],
                        ['後備電熱器功率', '3.0 kW'], ['後備電熱器效率', r'90\%'], ['所需水溫', '55 °C']] if L == 'zh' else
                       [['Mass of water in tank', '150 kg'], ['Water temperature in the morning', '18 °C'], ['Temperature after solar heating', '35 °C'],
                        ['Power of backup heater', '3.0 kW'], ['Efficiency of backup heater', r'90\%'], ['Required water temperature', '55 °C']]), '|l|c|')
Q.append(sq(3,
    r'一個家庭使用太陽能熱水器，並附有一個後備電熱器。日間太陽能板先加熱水缸內的水，傍晚再用後備電熱器把水加熱至所需溫度。數據如下表。' + CWZ,
    r'A family uses a solar water heater with a backup electric heater. During the day the solar panel heats the water in the tank, and in the evening the backup heater heats the water to the required temperature. The data are shown in the table.' + CWE,
    [P(2, 3, r'計算水由太陽能板吸收的能量。', r'Calculate the energy absorbed by the water from the solar panel.',
       r'$Q = 150\times4200\times(35-18)$ (1M) $= %s$ J (1A)' % sci(_Qs), r'$Q = 150\times4200\times(35-18)$ (1M) $= %s$ J (1A)' % sci(_Qs), '1M+1A'),
     P(3, 4, r'求後備電熱器把水加熱至 55 °C 所需的時間，以分鐘表示。', r'Find the time, in minutes, for the backup heater to heat the water to 55 °C.',
       r'水需吸收 $150\times4200\times(55-35) = %s$ J (1M)；$0.90\times3000\times t = %s$ (1M)；$t = %s$ s $= %s$ min (1A)' % (sci(_Qe), sci(_Qe), g(_te), g(_te / 60)),
       r'Energy needed $= 150\times4200\times(55-35) = %s$ J (1M); $0.90\times3000\times t = %s$ (1M); $t = %s$ s $= %s$ min (1A)' % (sci(_Qe), sci(_Qe), g(_te), g(_te / 60)), '2M+1A'),
     P(2, 3, r'若沒有太陽能板，全部由後備電熱器把水由 18 °C 加熱至 55 °C，要多用多少電能？',
       r'Without the solar panel, how much more electrical energy would be needed for the backup heater to heat the water from 18 °C to 55 °C?',
       r'多用的電能 $= \dfrac{%s}{0.90}$ (1M) $= %s$ J (1A)' % (sci(_Qs), sci(_Qs / 0.9)),
       r'Extra electrical energy $= \dfrac{%s}{0.90}$ (1M) $= %s$ J (1A)' % (sci(_Qs), sci(_Qs / 0.9)), '1M+1A')],
    fig_zh=_tb20('zh'), fig_en=_tb20('en')))

# HQ22 難：選擇電熱器
_Q = 0.25 * CW * 60
_Pu = _Q / 120
Q.append(sq(3,
    r'一名學生要在 2.0 分鐘內把 0.25 kg 的水由 20 °C 加熱至 80 °C。他使用的電熱器效率都是 70%。'.replace('%', r'\%') + CWZ,
    r'A student wants to heat 0.25 kg of water from 20 °C to 80 °C within 2.0 minutes. The heaters he uses all have an efficiency of 70%.'.replace('%', r'\%') + CWE,
    [P(2, 3, r'求水吸收能量所需的最小速率。', r'Find the minimum rate at which the water must absorb energy.',
       r'$\dfrac{0.25\times4200\times60}{120}$ (1M) $= %s$ W (1A)' % g(_Pu), r'$\dfrac{0.25\times4200\times60}{120}$ (1M) $= %s$ W (1A)' % g(_Pu), '1M+1A'),
     P(2, 2, r'電熱器的額定功率最少要多少？', r'What is the minimum power rating of the heater?',
       r'$\dfrac{%s}{0.70}$ (1M) $= %s$ W (1A)' % (g(_Pu), g(_Pu / 0.7)), r'$\dfrac{%s}{0.70}$ (1M) $= %s$ W (1A)' % (g(_Pu), g(_Pu / 0.7)), '1M+1A'),
     P(2, 3, r'若改用 1500 W 的電熱器，需時多久？', r'If a 1500 W heater is used instead, how long does it take?',
       r'$t = \dfrac{%d}{0.70\times1500}$ (1M) $= %s$ s (1A)' % (_Q, g(_Q / 1050, 2)), r'$t = \dfrac{%d}{0.70\times1500}$ (1M) $= %s$ s (1A)' % (_Q, g(_Q / 1050, 2)), '1M+1A'),
     P(1, 2, r'水溫一到 80 °C 他便關掉電熱器，但溫度計的讀數仍繼續上升少許。試解釋。', r'He switches off the heater as soon as the water reaches 80 °C, but the thermometer reading still rises a little. Explain.',
       r'關掉時電熱器（發熱部分）的溫度仍高於水，會繼續把能量傳給水。(1)', r'When switched off, the heater (heating part) is still hotter than the water, so it continues to transfer energy to the water. (1)', '1')]))

# ---------------- heater S 13 ----------------
_dT = 900 * 150 / (1.5 * CW)
Q.append(s(1, 2, 3,
    r'一個 900 W 的電熱器加熱 1.5 kg 的水 2.5 分鐘。假設沒有熱散失，求水的溫度上升。' + CWZ,
    r'A 900 W heater heats 1.5 kg of water for 2.5 minutes. Assuming no heat loss, find the temperature rise of the water.' + CWE,
    r'$\Delta T = \dfrac{Pt}{mc} = \dfrac{900\times150}{1.5\times4200}$ (1M) $= %s$ °C (1A)' % g(_dT),
    r'$\Delta T = \dfrac{Pt}{mc} = \dfrac{900\times150}{1.5\times4200}$ (1M) $= %s$ °C (1A)' % g(_dT)))

_t = 0.60 * CW * 30 / 1200
Q.append(s(1, 2, 3,
    r'一個 1.2 kW 的電熱器把 0.60 kg 的水的溫度提高 30 °C。假設沒有熱散失，求所需的時間。' + CWZ,
    r'A 1.2 kW heater raises the temperature of 0.60 kg of water by 30 °C. Assuming no heat loss, find the time needed.' + CWE,
    r'$t = \dfrac{mc\Delta T}{P} = \dfrac{0.60\times4200\times30}{1200}$ (1M) $= %s$ s (1A)' % g(_t, 2),
    r'$t = \dfrac{mc\Delta T}{P} = \dfrac{0.60\times4200\times30}{1200}$ (1M) $= %s$ s (1A)' % g(_t, 2)))

Q.append(s(1, 2, 3,
    r'一個電熱器在 3.0 分鐘內把 0.40 kg 的食油的溫度提高 45 °C。假設沒有熱散失，求電熱器的功率。（食油的比熱容量 = 2000 ' + UC + '）',
    r'A heater raises the temperature of 0.40 kg of cooking oil by 45 °C in 3.0 minutes. Assuming no heat loss, find the power of the heater. (Specific heat capacity of cooking oil = 2000 ' + UC + ')',
    r'$P = \dfrac{0.40\times2000\times45}{3.0\times60}$ (1M) $= %s$ W (1A)' % g(0.4 * 2000 * 45 / 180),
    r'$P = \dfrac{0.40\times2000\times45}{3.0\times60}$ (1M) $= %s$ W (1A)' % g(0.4 * 2000 * 45 / 180)))

_u = 0.90 * CW * 55
Q.append(s(1, 3, 4,
    r'一個 1.0 kW 的電熱器開啟 4.0 分鐘，令 0.90 kg 的水溫度上升 55 °C。求電熱器的效率。' + CWZ,
    r'A 1.0 kW heater is switched on for 4.0 minutes and raises the temperature of 0.90 kg of water by 55 °C. Find the efficiency of the heater.' + CWE,
    r'水吸收的能量 $= 0.90\times4200\times55 = %d$ J (1M)；輸入 $= 1000\times240 = 240\,000$ J (1M)；效率 $= %s\%%$ (1A)' % (_u, g(_u / 2400)),
    r'Energy absorbed by water $= 0.90\times4200\times55 = %d$ J (1M); input $= 1000\times240 = 240\,000$ J (1M); efficiency $= %s\%%$ (1A)' % (_u, g(_u / 2400))))

_dT = 0.80 * 350 * 90 / (0.25 * CW)
Q.append(s(2, 3, 4,
    r'一個 350 W、效率為 80% 的電熱器加熱 0.25 kg、溫度為 19 °C 的水 90 s。求水的末溫。'.replace('%', r'\%') + CWZ,
    r'A 350 W heater with an efficiency of 80% heats 0.25 kg of water at 19 °C for 90 s. Find the final temperature of the water.'.replace('%', r'\%') + CWE,
    r'水吸收的能量 $= 0.80\times350\times90 = %d$ J (1M)；$\Delta T = \dfrac{%d}{0.25\times4200} = %s$ °C (1M)；末溫 $= %s$ °C (1A)' % (0.8 * 350 * 90, 0.8 * 350 * 90, g(_dT, 2), g(19 + _dT, 2)),
    r'Energy absorbed by water $= 0.80\times350\times90 = %d$ J (1M); $\Delta T = \dfrac{%d}{0.25\times4200} = %s$ °C (1M); final temperature $= %s$ °C (1A)' % (0.8 * 350 * 90, 0.8 * 350 * 90, g(_dT, 2), g(19 + _dT, 2))))

_m = 2500 * 180 / (CW * 80)
Q.append(s(2, 2, 3,
    r'一個 2.5 kW 的電熱水壺用 3.0 分鐘把壺內的水由 20 °C 加熱至 100 °C。假設沒有熱散失，且壺的熱容量可忽略，求壺內水的質量。' + CWZ,
    r'A 2.5 kW electric kettle takes 3.0 minutes to heat the water in it from 20 °C to 100 °C. Assuming no heat loss and that the heat capacity of the kettle is negligible, find the mass of the water.' + CWE,
    r'$2500\times180 = m\times4200\times80$ (1M)；$m = %s$ kg (1A)' % g(_m),
    r'$2500\times180 = m\times4200\times80$ (1M); $m = %s$ kg (1A)' % g(_m)))

_dT = 3000 * 540 / (25 * CW)
Q.append(s(2, 2, 3,
    r'一部 3.0 kW 的熱水爐開啟了 9.0 分鐘，消耗的電能全部用來加熱 25 kg 的水。求水的溫度上升。' + CWZ,
    r'A 3.0 kW water heater is switched on for 9.0 minutes, and all the electrical energy it uses is used to heat 25 kg of water. Find the temperature rise of the water.' + CWE,
    r'$E = 3000\times(9.0\times60) = %s$ J (1M)；$\Delta T = \dfrac{%s}{25\times4200} = %s$ °C (1A)' % (sci(3000 * 540), sci(3000 * 540), g(_dT)),
    r'$E = 3000\times(9.0\times60) = %s$ J (1M); $\Delta T = \dfrac{%s}{25\times4200} = %s$ °C (1A)' % (sci(3000 * 540), sci(3000 * 540), g(_dT))))

_in, _ab = 150 * 240, 0.50 * CW * 12
Q.append(s(2, 3, 4,
    r'一個 150 W 的電熱器用 4.0 分鐘令 0.50 kg 的水溫度上升 12 °C。求散熱的平均速率。' + CWZ,
    r'A 150 W heater takes 4.0 minutes to raise the temperature of 0.50 kg of water by 12 °C. Find the average rate of heat loss.' + CWE,
    r'供給 $= 150\times240 = %d$ J；吸收 $= 0.50\times4200\times12 = %d$ J (1M)；散失 $= %d$ J (1M)；速率 $= \dfrac{%d}{240} = %s$ W (1A)' % (_in, _ab, _in - _ab, _in - _ab, g((_in - _ab) / 240, 2)),
    r'Supplied $= 150\times240 = %d$ J; absorbed $= 0.50\times4200\times12 = %d$ J (1M); lost $= %d$ J (1M); rate $= \dfrac{%d}{240} = %s$ W (1A)' % (_in, _ab, _in - _ab, _in - _ab, g((_in - _ab) / 240, 2))))

_C = 600 + 2.0 * CW
_t = _C * 80 / 1000
Q.append(s(2, 3, 4,
    r'一個 1.0 kW 的電磁爐加熱一個熱容量為 600 ' + UH + ' 的鋼鍋及鍋內 2.0 kg 的水，由 20 °C 加熱至 100 °C。假設沒有熱散失，求所需的時間，以分鐘表示。' + CWZ,
    r'A 1.0 kW induction cooker heats a steel pot of heat capacity 600 ' + UH + ' and 2.0 kg of water in it from 20 °C to 100 °C. Assuming no heat loss, find the time needed in minutes.' + CWE,
    r'總熱容量 $= 600 + 2.0\times4200 = %d$ ' % _C + UH + r' (1M)；$t = \dfrac{%d\times80}{1000} = %d$ s (1M) $= %s$ min (1A)' % (_C, _t, g(_t / 60, 2)),
    r'Total heat capacity $= 600 + 2.0\times4200 = %d$ ' % _C + UH + r' (1M); $t = \dfrac{%d\times80}{1000} = %d$ s (1M) $= %s$ min (1A)' % (_C, _t, g(_t / 60, 2))))

Q.append(s(2, 2, 3,
    r'一個 600 W 的電熱器用 5.0 分鐘把一杯水加熱至某溫度。改用 1500 W 的電熱器把同一杯水由相同初溫加熱至相同末溫，需時多久？假設沒有熱散失。',
    r'A 600 W heater takes 5.0 minutes to heat a cup of water to a certain temperature. How long does a 1500 W heater take to heat the same cup of water from the same initial temperature to the same final temperature? Assume no heat loss.',
    r'所需能量相同，$t \propto \dfrac{1}{P}$ (1M)；$t = 5.0\times\dfrac{600}{1500} = 2.0$ min (1A)',
    r'The energy needed is the same, so $t \propto \dfrac{1}{P}$ (1M); $t = 5.0\times\dfrac{600}{1500} = 2.0$ min (1A)'))

_f = 0.95 * 9000 / (CW * 26)
Q.append(s(3, 3, 4,
    r'一部 9.0 kW、效率為 95% 的即熱式電熱水器，入水溫度為 14 °C。若要出水溫度達 40 °C，水的流率最大可以是每分鐘多少 kg？'.replace('%', r'\%') + CWZ,
    r'A 9.0 kW instantaneous electric water heater has an efficiency of 95%. The inlet water temperature is 14 °C. If the outlet temperature must reach 40 °C, what is the maximum flow rate of water in kg per minute?'.replace('%', r'\%') + CWE,
    r'每秒有用能量 $= 0.95\times9000 = 8550$ J (1M)；$8550 = f\times4200\times(40-14)$，$f = %s$ kg s$^{-1}$ (1M)；$= %s$ kg min$^{-1}$ (1A)' % (g(_f), g(_f * 60)),
    r'Useful energy per second $= 0.95\times9000 = 8550$ J (1M); $8550 = f\times4200\times(40-14)$, $f = %s$ kg s$^{-1}$ (1M); $= %s$ kg min$^{-1}$ (1A)' % (g(_f), g(_f * 60))))

_ab = 0.75 * CW * 2.4 / 60
Q.append(s(3, 3, 4,
    r'一個電熱器加熱 0.75 kg 的水，水溫以每分鐘 2.4 °C 的速率上升。此時水以 30 W 的速率散熱到周圍。求電熱器的功率。' + CWZ,
    r'A heater heats 0.75 kg of water, and the water temperature rises at 2.4 °C per minute. At this time the water loses energy to the surroundings at a rate of 30 W. Find the power of the heater.' + CWE,
    r'水吸收能量的速率 $= 0.75\times4200\times\dfrac{2.4}{60}$ (1M) $= %s$ W (1A)；$P = %s + 30 = %s$ W (1A)' % (g(_ab), g(_ab), g(_ab + 30)),
    r'Rate of energy absorbed $= 0.75\times4200\times\dfrac{2.4}{60}$ (1M) $= %s$ W (1A); $P = %s + 30 = %s$ W (1A)' % (g(_ab), g(_ab), g(_ab + 30))))

_u = 0.85 * 2000 * 180
_C = 1.5 * CW + 0.40 * 900
_dT = _u / _C
Q.append(s(3, 3, 4,
    r'一個 2.0 kW、效率為 85% 的鋁製電熱水壺（壺身質量 0.40 kg）盛有 1.5 kg、溫度為 15 °C 的水，開啟 3.0 分鐘。壺身與水的溫度時刻相同。求水的末溫。（鋁的比熱容量 = 900 '.replace('%', r'\%') + UC + '）' + CWZ,
    r'An aluminium electric kettle (body mass 0.40 kg) of power 2.0 kW and efficiency 85% contains 1.5 kg of water at 15 °C and is switched on for 3.0 minutes. The kettle body and the water are always at the same temperature. Find the final temperature of the water. (Specific heat capacity of aluminium = 900 '.replace('%', r'\%') + UC + ')' + CWE,
    r'有用能量 $= 0.85\times2000\times180 = %s$ J (1M)；總熱容量 $= 1.5\times4200 + 0.40\times900 = %d$ ' % (sci(_u), _C) + UH + r' (1M)；$\Delta T = %s$ °C，末溫 $= %s$ °C (1A)' % (g(_dT), g(15 + _dT)),
    r'Useful energy $= 0.85\times2000\times180 = %s$ J (1M); total heat capacity $= 1.5\times4200 + 0.40\times900 = %d$ ' % (sci(_u), _C) + UH + r' (1M); $\Delta T = %s$ °C, final temperature $= %s$ °C (1A)' % (g(_dT), g(15 + _dT))))


# ================= 自檢 =================
def _selfcheck():
    import re
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    def texts(q):
        for k in ('zh', 'en', 'zh_after', 'en_after', 'why_zh', 'why_en', 'ans_zh', 'ans_en'):
            if k in q: yield q[k]
        for k in ('opts', 'opts_zh', 'opts_en'):
            for o in q.get(k, []): yield o
        for p in q.get('parts', []):
            for k in ('zh', 'en', 'ms_zh', 'ms_en'): yield p[k]
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
            assert re.search('@[123]', q['why_zh'] + q['why_en']) is None
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for t_ in texts(q):
            assert re.search(r'(?<!\\)%', t_) is None, t_[:80]
            assert t_.count('$') % 2 == 0, t_[:80]
            assert '<br>' not in t_
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert (cnt[('shc', 'MC')], cnt[('shc', 'SQ')], cnt[('shc', 'S')]) == (17, 10, 7), cnt
    assert (cnt[('heater', 'MC')], cnt[('heater', 'SQ')], cnt[('heater', 'S')]) == (33, 20, 13), cnt
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 4, ans
    return dd, ans


_selfcheck()
