# D3 新題（批次 D3-b7）：分壓器／電動勢與內阻／斷路與短路
# focus：綜合題及難題：多步電路分析、逆向求電阻、設計電路。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'divider': {'zh': '分壓器', 'en': 'Potential dividers'},
    'emf': {'zh': '電動勢與內阻', 'en': 'E.m.f. and internal resistance'},
    'fault': {'zh': '斷路與短路', 'en': 'Open and short circuits'},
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


def fm(s_, **k):
    """以 <<名>> 代入數值。"""
    for a, b in k.items():
        s_ = s_.replace('<<' + a + '>>', str(b))
    assert '<<' not in s_, s_
    return s_


KO = r'k$\Omega$'
OM = r'$\Omega$'


# ---------------- 題目建構 ----------------
CHECK = []
Q = []


def mcn(diff, tp, zh, en, cor, wrong, unit, why_zh, why_en, n=3, fmt=None, desc=False, **kw):
    """數值選項：由小至大（desc=True 由大至小）排列，答案字母自動找出。"""
    if isinstance(unit, tuple):
        unit, n = unit
        if n == 'int':
            fmt = lambda v: '%d' % v
    f = fmt or (lambda v: sf(v, n))
    vals = sorted([cor] + list(wrong), reverse=desc)
    opts = [f(v) + ((' ' + unit) if unit else '') for v in vals]
    cs = f(cor) + ((' ' + unit) if unit else '')
    let = 'ABCD'[opts.index(cs)]
    CHECK.append((opts, cs, let))
    d = {'kind': 'MC', 'diff': diff, 'topic': tp, 'zh': zh, 'en': en, 'opts': opts, 'answer': let,
         'why_zh': why_zh, 'why_en': why_en}
    d.update(kw)
    Q.append(d)


def mct(diff, tp, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    """文字選項：correct/wrong 為 (中, 英) 或字串；correct 放在 letter。"""
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': tp, 'zh': zh, 'en': en, 'answer': letter,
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
    Q.append(d)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, tp, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': tp, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, tp, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': tp, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)


# ---------------- 電路圖（circuitikz，HKDSE 符號） ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
KIND = {'R': 'R', 'L': 'lamp', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V', 'S': 'nos', 'T': 'thermistor',
        'D': 'phR', 'VR': 'vR', 'B': 'battery1', 'A1': 'rmeter,t={A$_1$}', 'A2': 'rmeter,t={A$_2$}',
        'V1': 'rmeter,t={V$_1$}', 'V2': 'rmeter,t={V$_2$}'}
EW = 1.5


def el(kind, a, b, lab=None, side='l'):
    k = KIND.get(kind, kind)
    opt = k + ((',%s={%s}' % (side, lab)) if lab else '')
    return r'\draw (%g,%g) to[%s] (%g,%g);' % (a[0], a[1], opt, b[0], b[1])


def W(*p):
    return r'\draw ' + ' -- '.join('(%g,%g)' % q for q in p) + ';'


def dots(*p):
    return ''.join(r'\fill (%g,%g) circle (1.5pt);' % q for q in p)


def term(p, lab=None, pos='right'):
    t = r'\draw[fill=white] (%g,%g) circle (2pt);' % p
    if lab:
        t += r'\node[%s] at (%g,%g) {%s};' % (pos, p[0], p[1], lab)
    return t


def node(p, t, pos='above'):
    return r'\node[%s] at (%g,%g) {%s};' % (pos, p[0], p[1], t)


def C(*body):
    return PIC + ''.join(body) + END


def cwidth(items):
    w = 0
    for it in items:
        if it[0] == 'w':
            w += it[1]
        elif it[0] == 'par':
            w += max(cwidth(b) for b in it[1]) + 1.4
        elif it[0] == 'cellr':
            w += 3.0
        else:
            w += EW
    return w


def chain(items, x, y, Pd, side='l'):
    """由 (x,y) 向右畫一串元件。items：('R'/'L'/…, 標籤[, 名]) ／ ('w', 長) ／
    ('par', [支路...], 名[, dy]) ／ ('cellr', 文字, 名)。Pd 記錄各元件位置 (xa, xb, y頂)。"""
    c = ''
    for it in items:
        if it[0] == 'w':
            c += W((x, y), (x + it[1], y))
            x += it[1]
        elif it[0] == 'par':
            br = it[1]
            nm = it[2] if len(it) > 2 else None
            dy = it[3] if len(it) > 3 else 1.3
            n = len(br)
            ws = [cwidth(b) for b in br]
            inner = max(ws)
            xa, xb = x + 0.3, x + 0.3 + inner + 0.8
            ys = [y + dy * ((n - 1) / 2 - k) for k in range(n)]
            c += W((x, y), (xa, y)) + W((xa, ys[0]), (xa, ys[-1])) + W((xb, ys[0]), (xb, ys[-1]))
            for b, yy, w in zip(br, ys, ws):
                pad = (inner - w) / 2
                c += W((xa, yy), (xa + 0.4 + pad, yy))
                cc, xe = chain(b, xa + 0.4 + pad, yy, Pd, side)
                c += cc + W((xe, yy), (xb, yy))
            c += W((xb, y), (xb + 0.3, y)) + dots((xa, y), (xb, y))
            if nm:
                Pd[nm] = (xa, xb, ys[0])
            x = xb + 0.3
        elif it[0] == 'cellr':
            c += el('B', (x + 0.1, y), (x + 1.4, y)) + W((x, y), (x + 0.1, y))
            c += el('R', (x + 1.4, y), (x + 2.9, y)) + W((x + 2.9, y), (x + 3.0, y))
            c += r'\draw[dashed,gray] (%g,%g) rectangle (%g,%g);' % (x + 0.05, y - 0.42, x + 2.95, y + 0.42)
            c += r'\node[below,inner sep=2pt] at (%g,%g) {%s};' % (x + 1.5, y - 0.42, it[1])
            Pd[it[2] if len(it) > 2 else 'cell'] = (x, x + 3.0, y)
            x += 3.0
        else:
            kind, lab = it[0], it[1]
            nm = it[2] if len(it) > 2 else (lab or kind)
            c += el(kind, (x, y), (x + EW, y), lab, side)
            Pd[nm] = (x, x + EW, y)
            x += EW
    return c, x


def loop(top, bottom, vm=(), H=2.4, extra=''):
    """矩形電路：top 為頂部一串元件，bottom 為底部一串元件（置中）。
    vm：[(元件名, 方向 'up'/'down', 電錶字)] 在該元件兩端接伏特計。"""
    Pd = {}
    wt, wb = cwidth(top), cwidth(bottom)
    Wt = max(wt + 1.2, wb + 1.6)
    xt = (Wt - wt) / 2
    c, xe = chain(top, xt, H, Pd)
    c = W((0, H), (xt, H)) + c + W((xe, H), (Wt, H))
    xs = (Wt - wb) / 2
    c += W((0, H), (0, 0), (xs, 0))
    cb, xbe = chain(bottom, xs, 0, Pd, side='l_')
    c += cb + W((xbe, 0), (Wt, 0), (Wt, H))
    for v in vm:
        nm, d = v[0], v[1]
        t = v[2] if len(v) > 2 else 'V'
        xa, xb, yt = Pd[nm]
        yy = yt + 1.3 if d == 'up' else yt - 1.5
        if t == 'wire':
            c += W((xa, yt), (xa, yt + 0.95), (xb, yt + 0.95), (xb, yt))
        else:
            c += W((xa, yt), (xa, yy)) + el('rmeter,t={%s}' % t, (xa, yy), (xb, yy)) + W((xb, yy), (xb, yt))
        c += dots((xa, yt), (xb, yt))
    return C(c, extra)


def div_fig(top, bot, cell, out='term', load=None, olab=r'$V_\text{out}$', tag=None, extra=''):
    """垂直分壓器：左邊電池，右邊 top（上）及 bot（下）。out='term' 輸出端；'V' 伏特計跨 bot；None。
    load=(kind, 標籤) 接在輸出端。tag=(上標記, 中標記, 下標記)。"""
    c = el('B', (0, 0), (0, 3), cell, 'l') + W((0, 3), (2.5, 3)) + W((0, 0), (2.5, 0))
    c += el(top[0], (2.5, 3), (2.5, 1.5), top[1], 'l_') + el(bot[0], (2.5, 1.5), (2.5, 0), bot[1], 'l_')
    x = 2.5
    if load:
        c += W((2.5, 1.5), (4.0, 1.5)) + W((2.5, 0), (4.0, 0)) + el(load[0], (4.0, 1.5), (4.0, 0), load[1], 'l')
        c += dots((2.5, 1.5), (2.5, 0))
        x = 4.0
    if out == 'term':
        c += W((x, 1.5), (x + 1.3, 1.5)) + W((x, 0), (x + 1.3, 0)) + term((x + 1.3, 1.5)) + term((x + 1.3, 0))
        c += r'\draw[-{Stealth[length=1.8mm]}] (%g,0.12) -- (%g,1.38);' % (x + 1.3, x + 1.3)
        c += node((x + 1.4, 0.75), olab, 'right')
        if not load:
            c += dots((2.5, 1.5), (2.5, 0))
    elif out == 'V':
        c += W((x, 1.5), (x + 1.3, 1.5)) + W((x, 0), (x + 1.3, 0)) + el('V', (x + 1.3, 1.5), (x + 1.3, 0))
        if not load:
            c += dots((2.5, 1.5), (2.5, 0))
    if tag:
        for (t, yy) in zip(tag, (3, 1.5, 0)):
            if t:
                c += node((2.5, yy), t, 'above left' if yy == 3 else ('left' if yy == 1.5 else 'below left'))
    return C(c, extra)


def bridge_fig(lt, lb, rt, rb, cell, meter='V'):
    """兩個分壓器並聯，P、Q 為中點，伏特計接 P、Q。"""
    c = el('B', (0, 0), (0, 3), cell, 'l') + W((0, 3), (5.0, 3)) + W((0, 0), (5.0, 0))
    c += el(lt[0], (2.0, 3), (2.0, 1.5), lt[1], 'l_') + el(lb[0], (2.0, 1.5), (2.0, 0), lb[1], 'l_')
    c += el(rt[0], (5.0, 3), (5.0, 1.5), rt[1], 'l') + el(rb[0], (5.0, 1.5), (5.0, 0), rb[1], 'l')
    c += dots((2.0, 3), (2.0, 0), (2.0, 1.5), (5.0, 1.5))
    if meter:
        c += W((2.0, 1.5), (2.7, 1.5)) + el(meter, (2.7, 1.5), (4.3, 1.5)) + W((4.3, 1.5), (5.0, 1.5))
    c += node((2.0, 1.5), 'P', 'above right') + node((5.0, 1.5), 'Q', 'above left')
    return C(c)


def table(rows, hw=2.4, cw=1.25, rh=0.62):
    """rows: [(標題, [值...]), ...]（橫向表）。"""
    ncol = len(rows[0][1])
    Wd = hw + ncol * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def F2(fz, fe=None):
    return {'fig_zh': fz, 'fig_en': fe if fe is not None else fz}

# =====================================================================
# 分壓器（divider）MC 17：易 5、中 8、難 4
# =====================================================================
TP = 'divider'

# MC-D1 易：基本分壓
V, R1, R2 = 12.0, 3.3, 6.8
vo = V * R2 / (R1 + R2)
mcn(1, TP,
    r'圖示一個分壓器，由一個 12 V 電池（內阻可略去不計）、一個 3.3 k$\Omega$ 電阻器和一個 6.8 k$\Omega$ 電阻器組成。輸出電壓 $V_\text{out}$ 是多少？',
    r'The figure shows a potential divider made up of a 12 V battery (negligible internal resistance), a 3.3 k$\Omega$ resistor and a 6.8 k$\Omega$ resistor. What is the output voltage $V_\text{out}$?',
    vo, [V * R1 / (R1 + R2), V * R1 / R2, V / 2], 'V',
    fm(r'$V_\text{out}=\dfrac{R_2}{R_1+R_2}V=\dfrac{6.8}{3.3+6.8}\times12=<<v>>$ V。3.92 V 是 3.3 k$\Omega$ 電阻器兩端的電壓（取錯電阻器）；5.82 V 誤用 $\dfrac{R_1}{R_2}V$；6.00 V 誤以為兩個電阻器平分電壓。', v=sf(vo)),
    fm(r'$V_\text{out}=\dfrac{R_2}{R_1+R_2}V=\dfrac{6.8}{3.3+6.8}\times12=<<v>>$ V. 3.92 V is the voltage across the 3.3 k$\Omega$ resistor (wrong resistor); 5.82 V uses $\dfrac{R_1}{R_2}V$ wrongly; 6.00 V assumes the voltage is shared equally.', v=sf(vo)),
    **F2(div_fig(('R', r'3.3 k$\Omega$'), ('R', r'6.8 k$\Omega$'), '12 V')))

# MC-D2 易：熱敏電阻升溫
mct(1, TP,
    r'圖示一個由定值電阻器 R 和熱敏電阻器 T 組成的分壓器，輸出電壓 $V_\text{out}$ 取自 T 的兩端。若 T 的溫度上升，下列哪項正確？',
    r'The figure shows a potential divider made up of a fixed resistor R and a thermistor T. The output voltage $V_\text{out}$ is taken across T. If the temperature of T rises, which of the following is correct?',
    ('T 的電阻減小，$V_\text{out}$ 減小', 'The resistance of T decreases and $V_\text{out}$ decreases.'),
    [('T 的電阻減小，$V_\text{out}$ 增大', 'The resistance of T decreases and $V_\text{out}$ increases.'),
     ('T 的電阻增大，$V_\text{out}$ 增大', 'The resistance of T increases and $V_\text{out}$ increases.'),
     ('T 的電阻增大，$V_\text{out}$ 減小', 'The resistance of T increases and $V_\text{out}$ decreases.')], 'D',
    r'熱敏電阻器的電阻隨溫度上升而減小。串聯電路中電壓按電阻比例分配，T 的電阻佔總電阻的比例減小，所以 T 兩端的 $V_\text{out}$ 減小。A：誤以為電阻減小時電壓增大（那是 R 兩端的電壓）。',
    r'The resistance of a thermistor decreases as temperature rises. In a series circuit the voltage is shared in proportion to resistance, so T takes a smaller share and $V_\text{out}$ across T decreases. A: that would be the voltage across R.',
    **F2(div_fig(('R', 'R'), ('T', 'T'), '6.0 V')))

# MC-D3 易：光敏電阻器變暗
mct(1, TP,
    r'在圖示的電路中，光敏電阻器 (LDR) 與一個定值電阻器 R 串聯，伏特計接在 R 的兩端。若房間的燈關掉，四周變暗，電路中的電流及伏特計的讀數會怎樣改變？',
    r'In the circuit shown, a light-dependent resistor (LDR) is connected in series with a fixed resistor R. A voltmeter is connected across R. If the room light is switched off and it becomes dark, how will the current in the circuit and the voltmeter reading change?',
    ('電流減小，讀數減小', 'current decreases, reading decreases'),
    [('電流增大，讀數增大', 'current increases, reading increases'),
     ('電流減小，讀數增大', 'current decreases, reading increases'),
     ('電流增大，讀數減小', 'current increases, reading decreases')], 'C',
    r'變暗時 LDR 的電阻增大，總電阻增大，電流減小。R 是定值電阻器，$V_R=IR$ 隨電流減小而減小（也可看成 LDR 分得較多電壓）。',
    r'In the dark the resistance of the LDR increases, so the total resistance increases and the current decreases. R is fixed, so $V_R=IR$ decreases (the LDR now takes a larger share of the voltage).',
    **F2(div_fig(('D', 'LDR'), ('R', 'R'), '9.0 V', out='V')))

# MC-D4 易：逆向求 R2
V, R1, vo = 9.0, 4.0, 6.0
R2 = R1 * vo / (V - vo)
mcn(1, TP,
    r'一個電動勢為 9.0 V 的電池（內阻可略去不計）與一個 4.0 k$\Omega$ 電阻器及另一個電阻器 X 串聯。要令 X 兩端的電壓為 6.0 V，X 的電阻應為多少？',
    r'A battery of e.m.f. 9.0 V (negligible internal resistance) is connected in series with a 4.0 k$\Omega$ resistor and another resistor X. What should the resistance of X be so that the voltage across X is 6.0 V?',
    R2, [R1 * (V - vo) / vo, R1 * vo / V, R1 * V / (V - vo)], r'k$\Omega$',
    fm(r'4.0 k$\Omega$ 電阻器兩端的電壓 $=9.0-6.0=3.0$ V。串聯電流相同，電壓與電阻成正比：$\dfrac{R_X}{4.0}=\dfrac{6.0}{3.0}$，$R_X=<<r>>$ k$\Omega$。2.00 k$\Omega$：比例倒轉；2.67 k$\Omega$：誤用 $\dfrac{6.0}{9.0}\times4.0$；12.0 k$\Omega$：誤用 $\dfrac{9.0}{3.0}\times4.0$。', r=sf(R2)),
    fm(r'Voltage across the 4.0 k$\Omega$ resistor $=9.0-6.0=3.0$ V. The current is the same, so voltage is proportional to resistance: $\dfrac{R_X}{4.0}=\dfrac{6.0}{3.0}$, $R_X=<<r>>$ k$\Omega$. 2.00 k$\Omega$: ratio inverted; 2.67 k$\Omega$: $\dfrac{6.0}{9.0}\times4.0$ used; 12.0 k$\Omega$: $\dfrac{9.0}{3.0}\times4.0$ used.', r=sf(R2)))

# MC-D5 易：電位器
V, frac = 6.0, 0.30
mcn(1, TP,
    r'一個電位器的電阻軌兩端 X 和 Y 接到一個 6.0 V 電池（內阻可略去不計）。滑動觸點 S 與 Y 端之間的電阻是整條電阻軌電阻的 30\%。S 與 Y 之間的電壓是多少？（沒有負載接在 S 與 Y 之間。）',
    r'The two ends X and Y of the track of a potentiometer are connected to a 6.0 V battery (negligible internal resistance). The resistance between the sliding contact S and end Y is 30\% of the resistance of the whole track. What is the voltage between S and Y? (No load is connected between S and Y.)',
    V * frac, [V * (1 - frac), V / 3, V / 2], ('V', 2),
    r'電位器是一個分壓器：$V_{SY}=0.30\times6.0=1.8$ V。4.2 V 是 X 與 S 之間的電壓；2.0 V 誤把 30\% 當作三分之一；3.0 V 誤以為平分。',
    r'A potentiometer is a potential divider: $V_{SY}=0.30\times6.0=1.8$ V. 4.2 V is the voltage between X and S; 2.0 V takes 30\% as one third; 3.0 V assumes equal sharing.')

# MC-D6 中：接上負載
V, R1, R2, RL = 12.0, 10.0, 10.0, 20.0
Rp = R2 * RL / (R2 + RL)
vo = V * Rp / (R1 + Rp)
mcn(2, TP,
    r'在圖示的分壓器中，兩個 10 k$\Omega$ 電阻器串聯，接到一個 12 V 電池（內阻可略去不計）。把一個 20 k$\Omega$ 的負載接在下面的電阻器兩端後，輸出電壓 $V_\text{out}$ 是多少？',
    r'In the potential divider shown, two 10 k$\Omega$ resistors are connected in series to a 12 V battery (negligible internal resistance). A 20 k$\Omega$ load is connected across the lower resistor. What is the output voltage $V_\text{out}$?',
    vo, [V / 2, V * RL / (R1 + RL), V * 5 / 15], 'V',
    fm(r'下部並聯電阻 $=\dfrac{10\times20}{10+20}=<<rp>>$ k$\Omega$；$V_\text{out}=\dfrac{<<rp>>}{10+<<rp>>}\times12=<<v>>$ V。6.00 V：忽略負載；8.00 V：誤把負載與 10 k$\Omega$ 串聯；4.00 V：誤把並聯電阻當作 5 k$\Omega$（以為兩個相同電阻並聯）。', rp=sf(Rp), v=sf(vo)),
    fm(r'Lower parallel resistance $=\dfrac{10\times20}{10+20}=<<rp>>$ k$\Omega$; $V_\text{out}=\dfrac{<<rp>>}{10+<<rp>>}\times12=<<v>>$ V. 6.00 V: load ignored; 8.00 V: load wrongly put in series with 10 k$\Omega$; 4.00 V: parallel resistance wrongly taken as 5 k$\Omega$ (as for two equal resistors).', rp=sf(Rp), v=sf(vo)),
    **F2(div_fig(('R', r'10 k$\Omega$'), ('R', r'10 k$\Omega$'), '12 V', load=('R', r'20 k$\Omega$'))))

# MC-D7 中：熱敏電阻由 20 °C 升至 60 °C
V, R = 6.0, 3.0
Ra, Rb = 5.0, 1.2
va, vb = V * R / (R + Ra), V * R / (R + Rb)
dv = vb - va
mct(2, TP,
    r'在圖示的電路中，熱敏電阻器 T 與一個 3.0 k$\Omega$ 電阻器串聯，接到一個 6.0 V 電池（內阻可略去不計），輸出電壓 $V_\text{out}$ 取自 3.0 k$\Omega$ 電阻器的兩端。T 在 20 °C 時的電阻為 5.0 k$\Omega$，在 60 °C 時為 1.2 k$\Omega$。當 T 由 20 °C 加熱至 60 °C，$V_\text{out}$ 如何改變？',
    r'In the circuit shown, a thermistor T is connected in series with a 3.0 k$\Omega$ resistor to a 6.0 V battery (negligible internal resistance). The output voltage $V_\text{out}$ is taken across the 3.0 k$\Omega$ resistor. The resistance of T is 5.0 k$\Omega$ at 20 °C and 1.2 k$\Omega$ at 60 °C. How does $V_\text{out}$ change when T is heated from 20 °C to 60 °C?',
    ('增加 %s V' % sf(dv), 'increases by %s V' % sf(dv)),
    [('減少 %s V' % sf(dv), 'decreases by %s V' % sf(dv)),
     ('增加 %s V' % sf(vb), 'increases by %s V' % sf(vb)),
     ('增加 %s V' % sf(V * Rb / (R + Rb)), 'increases by %s V' % sf(V * Rb / (R + Rb)))], 'D',
    fm(r'20 °C：$V_\text{out}=\dfrac{3.0}{3.0+5.0}\times6.0=<<a>>$ V；60 °C：$V_\text{out}=\dfrac{3.0}{3.0+1.2}\times6.0=<<b>>$ V。所以增加 $<<b>>-<<a>>=<<d>>$ V。A：那是 T 兩端電壓的改變（減少）；B：只計算了 60 °C 的輸出電壓；C：<<c>> V 是 60 °C 時 T 兩端的電壓。', a=sf(va), b=sf(vb), d=sf(dv), c=sf(V * Rb / (R + Rb))),
    fm(r'At 20 °C: $V_\text{out}=\dfrac{3.0}{3.0+5.0}\times6.0=<<a>>$ V; at 60 °C: $V_\text{out}=\dfrac{3.0}{3.0+1.2}\times6.0=<<b>>$ V. So it increases by $<<b>>-<<a>>=<<d>>$ V. A: that is the change of voltage across T (a decrease); B: only the output at 60 °C; C: <<c>> V is the voltage across T at 60 °C.', a=sf(va), b=sf(vb), d=sf(dv), c=sf(V * Rb / (R + Rb))),
    **F2(div_fig(('T', 'T'), ('R', r'3.0 k$\Omega$'), '6.0 V')))

# MC-D8 中：設計夜燈
mct(2, TP,
    r'一名學生用一個光敏電阻器 (LDR) 和一個定值電阻器組成分壓器，把分壓器的輸出接到一個控制電路。當輸入電壓高於 3.0 V 時，控制電路便亮起一盞燈。他想燈在天黑時自動亮起。下列哪項設計及理由正確？',
    r'A student makes a potential divider from a light-dependent resistor (LDR) and a fixed resistor. The output of the divider is connected to a control circuit, which switches on a lamp when its input voltage is higher than 3.0 V. He wants the lamp to switch on automatically when it is dark. Which of the following designs and reasons is correct?',
    ('輸入取自 LDR 的兩端，因為天黑時 LDR 的電阻增大', 'Take the input across the LDR, because the resistance of the LDR increases in the dark.'),
    [('輸入取自定值電阻器的兩端，因為天黑時 LDR 的電阻增大', 'Take the input across the fixed resistor, because the resistance of the LDR increases in the dark.'),
     ('輸入取自 LDR 的兩端，因為天黑時 LDR 的電阻減小', 'Take the input across the LDR, because the resistance of the LDR decreases in the dark.'),
     ('輸入取自定值電阻器的兩端，因為天黑時 LDR 的電阻減小', 'Take the input across the fixed resistor, because the resistance of the LDR decreases in the dark.')], 'A',
    r'天黑時 LDR 的電阻增大，在串聯電路中分得較大比例的電壓，所以 LDR 兩端的電壓上升，可超過 3.0 V 令燈亮起；定值電阻器兩端的電壓則下降。C、D：LDR 的電阻在黑暗中是增大而不是減小。',
    r'In the dark the resistance of the LDR increases, so it takes a larger share of the voltage in the series circuit. The voltage across the LDR rises above 3.0 V and switches on the lamp, while the voltage across the fixed resistor falls. C, D: the resistance of an LDR increases, not decreases, in the dark.')

# MC-D9 中：兩個分壓器之間的伏特計
V = 12.0
vp = V * 4.0 / 6.0
vq = V * 3.0 / 9.0
mcn(2, TP,
    r'在圖示的電路中，兩個分壓器並聯，接到一個 12 V 電池（內阻可略去不計）。理想伏特計接在 P 和 Q 之間。伏特計的讀數是多少？',
    r'In the circuit shown, two potential dividers are connected in parallel to a 12 V battery (negligible internal resistance). An ideal voltmeter is connected between P and Q. What is the reading of the voltmeter?',
    vp - vq, [vp, vp + vq, V / 2], ('V', 2),
    fm(r'左邊：4.0 k$\Omega$ 兩端電壓 $=\dfrac{4.0}{6.0}\times12=<<p>>$ V；右邊：3.0 k$\Omega$ 兩端電壓 $=\dfrac{3.0}{9.0}\times12=<<q>>$ V。兩者都由底部導線量起，所以 P、Q 之間的電壓 $=<<p>>-<<q>>=<<d>>$ V。8.0 V 只計算了左邊；12 V 誤把兩個電壓相加；6.0 V 誤以為每個分壓器都平分電壓。', p=sf(vp, 2), q=sf(vq, 2), d=sf(vp - vq, 2)),
    fm(r'Left: voltage across 4.0 k$\Omega$ $=\dfrac{4.0}{6.0}\times12=<<p>>$ V; right: voltage across 3.0 k$\Omega$ $=\dfrac{3.0}{9.0}\times12=<<q>>$ V. Both are measured from the bottom wire, so the voltage between P and Q $=<<p>>-<<q>>=<<d>>$ V. 8.0 V: left side only; 12 V: the two voltages added; 6.0 V: each divider assumed to share equally.', p=sf(vp, 2), q=sf(vq, 2), d=sf(vp - vq, 2)),
    **F2(bridge_fig(('R', r'2.0 k$\Omega$'), ('R', r'4.0 k$\Omega$'), ('R', r'6.0 k$\Omega$'), ('R', r'3.0 k$\Omega$'), '12 V')))

# MC-D10 中：由伏特計讀數求熱敏電阻器電阻
V, R, vt = 9.0, 2.2, 3.6
Rt = R * vt / (V - vt)
mcn(2, TP,
    r'在圖示的電路中，熱敏電阻器 T 與一個 2.2 k$\Omega$ 電阻器串聯，接到一個 9.0 V 電池（內阻可略去不計）。接在 T 兩端的理想伏特計的讀數為 3.6 V。T 此時的電阻是多少？',
    r'In the circuit shown, a thermistor T is connected in series with a 2.2 k$\Omega$ resistor to a 9.0 V battery (negligible internal resistance). An ideal voltmeter across T reads 3.6 V. What is the resistance of T at this moment?',
    Rt, [R * (V - vt) / vt, R * vt / V, R * V / vt], r'k$\Omega$',
    fm(r'2.2 k$\Omega$ 兩端電壓 $=9.0-3.6=5.4$ V，電流 $I=\dfrac{5.4}{2.2\times10^3}$ A；$R_T=\dfrac{3.6}{I}=2.2\times\dfrac{3.6}{5.4}=<<r>>$ k$\Omega$。3.30 k$\Omega$：比例倒轉；0.880 k$\Omega$：誤用 $\dfrac{3.6}{9.0}\times2.2$；5.50 k$\Omega$：誤用 $\dfrac{9.0}{3.6}\times2.2$。', r=sf(Rt)),
    fm(r'Voltage across 2.2 k$\Omega$ $=9.0-3.6=5.4$ V, current $I=\dfrac{5.4}{2.2\times10^3}$ A; $R_T=\dfrac{3.6}{I}=2.2\times\dfrac{3.6}{5.4}=<<r>>$ k$\Omega$. 3.30 k$\Omega$: ratio inverted; 0.880 k$\Omega$: $\dfrac{3.6}{9.0}\times2.2$ used; 5.50 k$\Omega$: $\dfrac{9.0}{3.6}\times2.2$ used.', r=sf(Rt)),
    **F2(div_fig(('R', r'2.2 k$\Omega$'), ('T', 'T'), '9.0 V', out='V')))


def fig_d11():
    c = el('B', (0, 0), (0, 4.5), '12 V', 'l') + W((0, 4.5), (2.5, 4.5)) + W((0, 0), (5.2, 0))
    c += el('R', (2.5, 4.5), (2.5, 3.0), r'R$_1$', 'l_') + el('R', (2.5, 3.0), (2.5, 1.5), r'R$_2$', 'l_')
    c += el('R', (2.5, 1.5), (2.5, 0), r'R$_3$', 'l_')
    c += W((2.5, 1.5), (3.7, 1.5)) + el('S', (3.7, 1.5), (3.7, 0), 'S', 'l')
    c += W((2.5, 3.0), (5.2, 3.0)) + term((5.2, 3.0)) + term((5.2, 0))
    c += r'\draw[-{Stealth[length=1.8mm]}] (5.2,0.12) -- (5.2,2.88);' + node((5.3, 1.5), r'$V_\text{out}$', 'right')
    c += dots((2.5, 3.0), (2.5, 1.5), (2.5, 0), (3.7, 0))
    return C(c)


# MC-D11 中：開關把 R3 短路
V, r1, r2, r3 = 12.0, 2.0, 3.0, 1.0
v0 = V * (r2 + r3) / (r1 + r2 + r3)
v1 = V * r2 / (r1 + r2)
mcn(2, TP,
    r'在圖示的電路中，$R_1=2.0$ k$\Omega$、$R_2=3.0$ k$\Omega$、$R_3=1.0$ k$\Omega$，電池的電動勢為 12 V（內阻可略去不計）。開關 S 原本斷開。把 S 閉合後，輸出電壓 $V_\text{out}$ 是多少？',
    r'In the circuit shown, $R_1=2.0$ k$\Omega$, $R_2=3.0$ k$\Omega$ and $R_3=1.0$ k$\Omega$. The battery has e.m.f. 12 V (negligible internal resistance). Switch S is initially open. What is the output voltage $V_\text{out}$ after S is closed?',
    v1, [v0, V * r2 / (r1 + r2 + r3), V * r1 / (r1 + r2)], ('V', 2),
    fm(r'S 閉合後 R$_3$ 被短路，電路只餘 R$_1$ 與 R$_2$ 串聯；$V_\text{out}$ 是 R$_2$ 兩端的電壓 $=\dfrac{3.0}{2.0+3.0}\times12=<<v>>$ V。8.0 V：S 斷開時的讀數；6.0 V：忘記總電阻已改變，仍除以 6.0 k$\Omega$；4.8 V：那是 R$_1$ 兩端的電壓。', v=sf(v1, 2)),
    fm(r'With S closed, R$_3$ is short-circuited, leaving R$_1$ and R$_2$ in series; $V_\text{out}$ is the voltage across R$_2$ $=\dfrac{3.0}{2.0+3.0}\times12=<<v>>$ V. 8.0 V: the value with S open; 6.0 V: the total resistance still taken as 6.0 k$\Omega$; 4.8 V: the voltage across R$_1$.', v=sf(v1, 2)),
    **F2(fig_d11()))

# MC-D12 中：電位器判斷
mct(2, TP,
    r'一個電位器的電阻軌兩端接到一個內阻可略去不計的電池，輸出電壓取自滑動觸點與電阻軌其中一端之間。下列哪些陳述正確？\par (1) 移動滑動觸點，輸出電壓可由零調至電池的電動勢。\par (2) 滑動觸點不在電阻軌兩端時，在輸出端接上一個負載後，輸出電壓會比接上前小。\par (3) 把電阻軌換成電阻較大的電阻軌，可令最大輸出電壓增大。',
    r'The two ends of the track of a potentiometer are connected to a battery of negligible internal resistance. The output voltage is taken between the sliding contact and one end of the track. Which of the following statements are correct?\par (1) By moving the sliding contact, the output voltage can be varied from zero to the e.m.f. of the battery.\par (2) When the sliding contact is not at either end of the track, connecting a load to the output makes the output voltage smaller than before.\par (3) Replacing the track with one of larger resistance increases the maximum output voltage.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 對：觸點在一端時輸出為零，在另一端時輸出等於整個電池的電壓。(2) 對：負載與下部電阻軌並聯，令下部電阻減小，分得的電壓減小。(3) 錯：最大輸出電壓等於電池的電動勢，與電阻軌的電阻無關。',
    r'(1) Correct: the output is zero with the contact at one end and equals the battery voltage at the other end. (2) Correct: the load is in parallel with the lower part of the track, reducing its resistance and hence its share of the voltage. (3) Wrong: the maximum output equals the e.m.f. of the battery, whatever the resistance of the track.')

# MC-D13 中：火警警報（由表求溫度）
V, R, vtrig = 6.0, 2.0, 4.0
Rt = R * (V - vtrig) / vtrig
Ts = [20, 40, 60, 80, 100]
Rs = [4.0, 3.0, 2.0, 1.0, 0.70]
I13 = vtrig / R  # mA
assert Rs[Ts.index(40)] == V / I13 and Rs[Ts.index(60)] == vtrig / I13 and Rs[Ts.index(20)] == R * vtrig / (V - vtrig)
assert Rs[Ts.index(80)] == Rt
tblD13 = {
    'zh': table([('溫度 / °C', [str(t) for t in Ts]), (r'T 的電阻 / k$\Omega$', [sf(r, 2) for r in Rs])]),
    'en': table([('temperature / °C', [str(t) for t in Ts]), (r'resistance of T / k$\Omega$', [sf(r, 2) for r in Rs])], hw=3.4),
}
mcn(2, TP,
    r'一個火警警報器的感應電路由熱敏電阻器 T 與一個 2.0 k$\Omega$ 電阻器串聯而成，接到一個 6.0 V 電源（內阻可略去不計）。當 2.0 k$\Omega$ 電阻器兩端的電壓達到 4.0 V 時，警報器便會響起。下表列出 T 在不同溫度時的電阻。警報器在哪個溫度響起？',
    r'The sensing circuit of a fire alarm consists of a thermistor T in series with a 2.0 k$\Omega$ resistor, connected to a 6.0 V supply (negligible internal resistance). The alarm sounds when the voltage across the 2.0 k$\Omega$ resistor reaches 4.0 V. The table shows the resistance of T at different temperatures. At which temperature does the alarm sound?',
    80, [20, 40, 60], ('°C', 'int'),
    r'T 兩端電壓 $=6.0-4.0=2.0$ V；電流相同，$\dfrac{R_T}{2.0}=\dfrac{2.0}{4.0}$，$R_T=1.0$ k$\Omega$，由表得 80 °C。20 °C（4.0 k$\Omega$）：誤把 4.0 V 當作 T 兩端的電壓；40 °C（3.0 k$\Omega$）：電流 $=\dfrac{4.0}{2.0}=2.0$ mA，誤把總電阻 $\dfrac{6.0}{2.0}=3.0$ k$\Omega$ 當作 T 的電阻；60 °C（2.0 k$\Omega$）：誤用 $\dfrac{4.0}{2.0}=2.0$ k$\Omega$，即以 4.0 V 除以電流求 T 的電阻。',
    r'Voltage across T $=6.0-4.0=2.0$ V; with the same current, $\dfrac{R_T}{2.0}=\dfrac{2.0}{4.0}$, so $R_T=1.0$ k$\Omega$, i.e. 80 °C from the table. 20 °C (4.0 k$\Omega$): 4.0 V taken as the voltage across T; 40 °C (3.0 k$\Omega$): the current is $\dfrac{4.0}{2.0}=2.0$ mA, and the total resistance $\dfrac{6.0}{2.0}=3.0$ k$\Omega$ is wrongly taken as the resistance of T; 60 °C (2.0 k$\Omega$): $\dfrac{4.0}{2.0}=2.0$ k$\Omega$ used, i.e. 4.0 V divided by the current to find the resistance of T.',
    fig_zh=tblD13['zh'], fig_en=tblD13['en'])

# MC-D14 難：負載的最小電阻
V, R1, R2, vmin = 9.0, 12.0, 12.0, 4.0
Rp = vmin * R1 / (V - vmin)
RL = 1 / (1 / Rp - 1 / R2)
assert abs(Rp - 9.6) < 1e-9 and abs(RL - 48) < 1e-9
mcn(3, TP,
    r'一個分壓器由兩個 12 k$\Omega$ 電阻器串聯而成，接到一個 9.0 V 電池（內阻可略去不計）。一個電子裝置接在下面的電阻器兩端，它必須得到最少 4.0 V 才能正常運作。這個裝置的電阻最小可以是多少？',
    r'A potential divider consists of two 12 k$\Omega$ resistors in series connected to a 9.0 V battery (negligible internal resistance). An electronic device is connected across the lower resistor. It needs at least 4.0 V to work properly. What is the minimum resistance of the device?',
    RL, [Rp, R1 - Rp, 1 / (1 / (vmin / V * (R1 + R2)) - 1 / R2)], (r'k$\Omega$', 2),
    r'上面的電阻器兩端電壓 $=9.0-4.0=5.0$ V，電流 $=\dfrac{5.0}{12}$ mA；下部並聯電阻 $R_p=\dfrac{4.0}{5.0/12}=9.6$ k$\Omega$。$\dfrac{1}{R_p}=\dfrac{1}{12}+\dfrac{1}{R}$，$R=48$ k$\Omega$。裝置電阻愈小，並聯電阻愈小，輸出電壓愈低，所以 48 k$\Omega$ 是最小值。9.6 k$\Omega$ 是並聯後的電阻，不是裝置的電阻；2.4 k$\Omega$：誤把並聯當作串聯，以 $12-9.6$ 求裝置的電阻；96 k$\Omega$：誤以為總電阻仍為 24 k$\Omega$，以 $\dfrac{4.0}{9.0}\times24=10.7$ k$\Omega$ 作並聯電阻。',
    r'Voltage across the upper resistor $=9.0-4.0=5.0$ V, current $=\dfrac{5.0}{12}$ mA; lower parallel resistance $R_p=\dfrac{4.0}{5.0/12}=9.6$ k$\Omega$. $\dfrac{1}{R_p}=\dfrac{1}{12}+\dfrac{1}{R}$ gives $R=48$ k$\Omega$. A smaller device resistance gives a smaller parallel resistance and a lower output, so 48 k$\Omega$ is the minimum. 9.6 k$\Omega$ is the combined resistance, not the device resistance; 2.4 k$\Omega$: parallel treated as series, using $12-9.6$; 96 k$\Omega$: the total resistance wrongly kept at 24 k$\Omega$, giving a parallel resistance of $\dfrac{4.0}{9.0}\times24=10.7$ k$\Omega$.')

# MC-D15 難：兩次讀數，逆向求熱敏電阻器的電阻
R, Rt1, v1, v2 = 1.0, 3.0, 1.5, 3.0
V = v1 * (R + Rt1) / R
Rt2 = R * (V - v2) / v2
assert abs(V - 6.0) < 1e-9 and abs(Rt2 - 1.0) < 1e-9
mcn(3, TP,
    r'熱敏電阻器 T 與一個 1.0 k$\Omega$ 電阻器串聯，接到一個電壓未知、內阻可略去不計的電源。理想伏特計接在 1.0 k$\Omega$ 電阻器的兩端。T 的電阻為 3.0 k$\Omega$ 時，伏特計讀數為 1.5 V。T 受熱後，讀數變為 3.0 V。T 受熱後的電阻是多少？',
    r'A thermistor T is connected in series with a 1.0 k$\Omega$ resistor to a supply of unknown voltage and negligible internal resistance. An ideal voltmeter is connected across the 1.0 k$\Omega$ resistor. When the resistance of T is 3.0 k$\Omega$, the voltmeter reads 1.5 V. After T is heated, the reading becomes 3.0 V. What is the resistance of T after heating?',
    Rt2, [1.5, 0.5, 2.0], (r'k$\Omega$', 2),
    r'第一次：電流 $=\dfrac{1.5}{1.0}=1.5$ mA，電源電壓 $=1.5\times(1.0+3.0)=6.0$ V。第二次：T 兩端電壓 $=6.0-3.0=3.0$ V，與 1.0 k$\Omega$ 相同，所以 $R_T=1.0$ k$\Omega$。1.5 k$\Omega$：誤以為讀數加倍則 T 的電阻減半；0.50 k$\Omega$：誤把電源電壓當作 $1.5+3.0=4.5$ V；2.0 k$\Omega$：誤以為 T 兩端的電壓是整個電源電壓 6.0 V（$\dfrac{6.0}{3.0}=2.0$）。',
    r'First: current $=\dfrac{1.5}{1.0}=1.5$ mA, supply voltage $=1.5\times(1.0+3.0)=6.0$ V. Second: voltage across T $=6.0-3.0=3.0$ V, the same as across 1.0 k$\Omega$, so $R_T=1.0$ k$\Omega$. 1.5 k$\Omega$: assumes doubling the reading halves the resistance of T; 0.50 k$\Omega$: supply voltage wrongly taken as $1.5+3.0=4.5$ V; 2.0 k$\Omega$: the whole supply voltage 6.0 V wrongly taken as the voltage across T ($\dfrac{6.0}{3.0}=2.0$).')

# MC-D16 難：選擇定值電阻器令輸出改變最大
V, Rc, Rh = 6.0, 8.0, 2.0
cands = [1.0, 4.0, 8.0, 16.0]
dV = {R: V * (R / (R + Rh) - R / (R + Rc)) for R in cands}
best = max(dV, key=dV.get)
assert best == 4.0
mcn(3, TP,
    r'一個溫度感應器由熱敏電阻器與一個定值電阻器 R 串聯而成，接到一個 6.0 V 電池（內阻可略去不計），輸出電壓取自 R 的兩端。熱敏電阻器在 10 °C 時的電阻為 8.0 k$\Omega$，在 50 °C 時為 2.0 k$\Omega$。R 應選用下列哪一個值，才能令溫度由 10 °C 升至 50 °C 時，輸出電壓的改變最大？',
    r'A temperature sensor consists of a thermistor in series with a fixed resistor R, connected to a 6.0 V battery (negligible internal resistance). The output voltage is taken across R. The resistance of the thermistor is 8.0 k$\Omega$ at 10 °C and 2.0 k$\Omega$ at 50 °C. Which value of R gives the largest change in output voltage when the temperature rises from 10 °C to 50 °C?',
    best, [x for x in cands if x != best], (r'k$\Omega$', 2),
    fm(r'改變 $=6.0\left(\dfrac{R}{R+2.0}-\dfrac{R}{R+8.0}\right)$。$R=1.0$：<<a>> V；$R=4.0$：<<b>> V；$R=8.0$：<<c>> V；$R=16$：<<d>> V。所以 4.0 k$\Omega$ 最好。R 太小或太大時，兩個溫度的輸出都接近 0 或接近 6.0 V，改變很小。', a=sf(dV[1.0]), b=sf(dV[4.0]), c=sf(dV[8.0]), d=sf(dV[16.0])),
    fm(r'Change $=6.0\left(\dfrac{R}{R+2.0}-\dfrac{R}{R+8.0}\right)$. $R=1.0$: <<a>> V; $R=4.0$: <<b>> V; $R=8.0$: <<c>> V; $R=16$: <<d>> V. So 4.0 k$\Omega$ is best. If R is too small or too large, the outputs at both temperatures are close to 0 or close to 6.0 V and the change is small.', a=sf(dV[1.0]), b=sf(dV[4.0]), c=sf(dV[8.0]), d=sf(dV[16.0])))

# MC-D17 難：兩個相同的熱敏電阻器
mct(3, TP,
    r'圖示一個分壓器，X 和 Y 是兩個相同的熱敏電阻器，輸出電壓 $V_\text{out}$ 取自 Y 的兩端，電池的內阻可略去不計。下列哪些陳述正確？\par (1) 若 X 和 Y 的溫度相同，$V_\text{out}$ 等於電池電壓的一半，與溫度高低無關。\par (2) 若只把 Y 加熱，$V_\text{out}$ 會減小。\par (3) 若把 X 和 Y 同時加熱至相同的較高溫度，電路中的電流會增大。',
    r'The figure shows a potential divider in which X and Y are two identical thermistors. The output voltage $V_\text{out}$ is taken across Y. The internal resistance of the battery is negligible. Which of the following statements are correct?\par (1) If X and Y are at the same temperature, $V_\text{out}$ is half of the battery voltage, whatever the temperature.\par (2) If only Y is heated, $V_\text{out}$ decreases.\par (3) If X and Y are both heated to the same higher temperature, the current in the circuit increases.',
    st('123'), [st('12'), st('13'), st('2')], 'D',
    r'(1) 對：兩者電阻相同，平分電壓。(2) 對：Y 的電阻減小，分得的電壓減小。(3) 對：兩者電阻都減小，總電阻減小，電流增大（但 $V_\text{out}$ 仍是一半）。',
    r'(1) Correct: equal resistances share the voltage equally. (2) Correct: the resistance of Y decreases, so its share of the voltage decreases. (3) Correct: both resistances decrease, so the total resistance decreases and the current increases (while $V_\text{out}$ stays at one half).',
    **F2(div_fig(('T', 'X'), ('T', 'Y'), '6.0 V')))

# =====================================================================
# 分壓器 SQ 10：易 3、中 5、難 2
# =====================================================================
# SQ-D1 易：LDR 光暗輸出
V, R, Rb, Rd, vt = 6.0, 1.0, 0.20, 20.0, 3.0
vb, vd = V * Rb / (R + Rb), V * Rd / (R + Rd)
sq(1, TP,
    r'圖示一個由 1.0 k$\Omega$ 電阻器和光敏電阻器 (LDR) 組成的分壓器，接到一個 6.0 V 電池（內阻可略去不計），輸出電壓 $V_\text{out}$ 取自 LDR 的兩端。LDR 在光亮時的電阻為 200 $\Omega$，在黑暗時為 20 k$\Omega$。',
    r'The figure shows a potential divider made up of a 1.0 k$\Omega$ resistor and a light-dependent resistor (LDR), connected to a 6.0 V battery (negligible internal resistance). The output voltage $V_\text{out}$ is taken across the LDR. The resistance of the LDR is 200 $\Omega$ in bright light and 20 k$\Omega$ in the dark.',
    [P(2, 3, r'求光亮時的 $V_\text{out}$。', r'Find $V_\text{out}$ in bright light.',
       fm(r'$V_\text{out}=\dfrac{0.20}{1.0+0.20}\times6.0$ (1M) $=<<v>>$ V (1A)', v=sf(vb)),
       fm(r'$V_\text{out}=\dfrac{0.20}{1.0+0.20}\times6.0$ (1M) $=<<v>>$ V (1A)', v=sf(vb)), '1M+1A'),
     P(1, 2, r'求黑暗時的 $V_\text{out}$。', r'Find $V_\text{out}$ in the dark.',
       fm(r'$V_\text{out}=\dfrac{20}{1.0+20}\times6.0=<<v>>$ V (1A)', v=sf(vd)),
       fm(r'$V_\text{out}=\dfrac{20}{1.0+20}\times6.0=<<v>>$ V (1A)', v=sf(vd)), '1A'),
     P(2, 3, r'把輸出接到一個控制電路，當輸入電壓高於 3.0 V 時，控制電路便亮起一盞燈。這盞燈在光亮時還是黑暗時亮起？試加以解釋。',
       r'The output is connected to a control circuit which switches on a lamp when its input voltage is higher than 3.0 V. Does the lamp light up in bright light or in the dark? Explain.',
       fm(r'黑暗時亮起 (1)。黑暗時 $V_\text{out}=<<d>>$ V，高於 3.0 V；光亮時只有 <<b>> V，低於 3.0 V (1)。', d=sf(vd), b=sf(vb)),
       fm(r'In the dark (1). In the dark $V_\text{out}=<<d>>$ V, above 3.0 V; in bright light it is only <<b>> V, below 3.0 V (1).', d=sf(vd), b=sf(vb)), '1+1')],
    **F2(div_fig(('R', r'1.0 k$\Omega$'), ('D', 'LDR'), '6.0 V')))

# SQ-D2 易：定值電阻器與可變電阻器
V, R1, Rmax, vt = 12.0, 2.0, 10.0, 6.0
vmax = V * Rmax / (R1 + Rmax)
sq(1, TP,
    r'圖示一個 2.0 k$\Omega$ 電阻器與一個可變電阻器 X 串聯，接到一個 12 V 電池（內阻可略去不計）。X 的電阻可由 0 調至 10 k$\Omega$，輸出電壓 $V_\text{out}$ 取自 X 的兩端。',
    r'The figure shows a 2.0 k$\Omega$ resistor in series with a variable resistor X, connected to a 12 V battery (negligible internal resistance). The resistance of X can be varied from 0 to 10 k$\Omega$. The output voltage $V_\text{out}$ is taken across X.',
    [P(2, 3, r'求 $V_\text{out}$ 的最小值和最大值。', r'Find the minimum and maximum values of $V_\text{out}$.',
       fm(r'最小值：X $=0$ 時 $V_\text{out}=0$ (1)；最大值：$\dfrac{10}{2.0+10}\times12=<<v>>$ V (1)', v=sf(vmax)),
       fm(r'Minimum: when X $=0$, $V_\text{out}=0$ (1); maximum: $\dfrac{10}{2.0+10}\times12=<<v>>$ V (1)', v=sf(vmax)), '1+1A'),
     P(2, 3, r'要令 $V_\text{out}=6.0$ V，X 的電阻應調至多少？', r'To what resistance should X be set so that $V_\text{out}=6.0$ V?',
       r'2.0 k$\Omega$ 兩端電壓 $=12-6.0=6.0$ V，與 X 相同 (1M)，所以 $R_X=2.0$ k$\Omega$ (1A)',
       r'Voltage across 2.0 k$\Omega$ $=12-6.0=6.0$ V, equal to that across X (1M), so $R_X=2.0$ k$\Omega$ (1A)', '1M+1A'),
     P(1, 2, r'把 X 的電阻由 2.0 k$\Omega$ 逐漸增大，$V_\text{out}$ 如何改變？試加以解釋。', r'As the resistance of X is increased gradually from 2.0 k$\Omega$, how does $V_\text{out}$ change? Explain.',
       r'$V_\text{out}$ 增大，因為 X 佔總電阻的比例增大，分得較多電壓 (1)。',
       r'$V_\text{out}$ increases, because X takes a larger fraction of the total resistance and so a larger share of the voltage (1).', '1')],
    **F2(div_fig(('R', r'2.0 k$\Omega$'), ('VR', 'X'), '12 V')))

# SQ-D3 易：熱敏電阻器數據表
Ts3 = [0, 25, 50, 75]
Rs3 = [30.0, 10.0, 4.0, 1.6]
V, R = 5.0, 10.0
v25 = V * R / (R + 10.0)
v75 = V * R / (R + 1.6)
tbl3 = {
    'zh': table([('溫度 / °C', [str(t) for t in Ts3]), (r'電阻 / k$\Omega$', [sf(r, 2) for r in Rs3])]),
    'en': table([('temperature / °C', [str(t) for t in Ts3]), (r'resistance / k$\Omega$', [sf(r, 2) for r in Rs3])], hw=3.0),
}
sq(1, TP,
    r'熱敏電阻器 T 與一個 10 k$\Omega$ 電阻器串聯，接到一個 5.0 V 電池（內阻可略去不計），輸出電壓 $V_\text{out}$ 取自 10 k$\Omega$ 電阻器的兩端（見圖 1）。T 在不同溫度時的電阻見圖 2 的表。',
    r'A thermistor T is connected in series with a 10 k$\Omega$ resistor to a 5.0 V battery (negligible internal resistance). The output voltage $V_\text{out}$ is taken across the 10 k$\Omega$ resistor (see Figure 1). The resistance of T at different temperatures is given in the table in Figure 2.',
    [P(2, 3, r'求 25 °C 時的 $V_\text{out}$。', r'Find $V_\text{out}$ at 25 °C.',
       fm(r'$V_\text{out}=\dfrac{10}{10+10}\times5.0$ (1M) $=<<v>>$ V (1A)', v=sf(v25, 2)),
       fm(r'$V_\text{out}=\dfrac{10}{10+10}\times5.0$ (1M) $=<<v>>$ V (1A)', v=sf(v25, 2)), '1M+1A',
       fig_zh=tbl3['zh'], fig_en=tbl3['en'], cap_zh='圖 2', cap_en='Figure 2'),
     P(2, 3, r'求 75 °C 時的 $V_\text{out}$。', r'Find $V_\text{out}$ at 75 °C.',
       fm(r'$V_\text{out}=\dfrac{10}{10+1.6}\times5.0$ (1M) $=<<v>>$ V (1A)', v=sf(v75)),
       fm(r'$V_\text{out}=\dfrac{10}{10+1.6}\times5.0$ (1M) $=<<v>>$ V (1A)', v=sf(v75)), '1M+1A'),
     P(2, 3, r'描述並解釋溫度由 0 °C 升至 75 °C 時 $V_\text{out}$ 的變化。', r'Describe and explain how $V_\text{out}$ changes as the temperature rises from 0 °C to 75 °C.',
       r'$V_\text{out}$ 增大 (1)。T 的電阻隨溫度上升而減小，10 k$\Omega$ 電阻器佔總電阻的比例增大，分得較多電壓 (1)。',
       r'$V_\text{out}$ increases (1). The resistance of T decreases as temperature rises, so the 10 k$\Omega$ resistor takes a larger fraction of the total resistance and a larger share of the voltage (1).', '1+1')],
    **F2(div_fig(('T', 'T'), ('R', r'10 k$\Omega$'), '5.0 V')), cap_zh='圖 1', cap_en='Figure 1')

# SQ-D4 中：負載效應
V, R1, R2, RL = 12.0, 6.0, 6.0, 3.0
Rp = R2 * RL / (R2 + RL)
vL = V * Rp / (R1 + Rp)
sq(2, TP,
    r'兩個 6.0 k$\Omega$ 電阻器 R$_1$ 和 R$_2$ 串聯，接到一個 12 V 電池（內阻可略去不計）。一個電阻為 3.0 k$\Omega$ 的裝置 X 接在 R$_2$ 的兩端，如圖所示。',
    r'Two 6.0 k$\Omega$ resistors R$_1$ and R$_2$ are connected in series to a 12 V battery (negligible internal resistance). A device X of resistance 3.0 k$\Omega$ is connected across R$_2$, as shown.',
    [P(1, 2, r'在 X 未接上前，R$_2$ 兩端的電壓是多少？', r'What is the voltage across R$_2$ before X is connected?',
       r'6.0 V (1A)', r'6.0 V (1A)', '1A'),
     P(3, 4, r'求接上 X 後 X 兩端的電壓。', r'Find the voltage across X after it is connected.',
       fm(r'並聯電阻 $=\dfrac{6.0\times3.0}{6.0+3.0}=<<rp>>$ k$\Omega$ (1M)；$V=\dfrac{<<rp>>}{6.0+<<rp>>}\times12$ (1M) $=<<v>>$ V (1A)', rp=sf(Rp, 2), v=sf(vL, 2)),
       fm(r'Parallel resistance $=\dfrac{6.0\times3.0}{6.0+3.0}=<<rp>>$ k$\Omega$ (1M); $V=\dfrac{<<rp>>}{6.0+<<rp>>}\times12$ (1M) $=<<v>>$ V (1A)', rp=sf(Rp, 2), v=sf(vL, 2)), '2M+1A'),
     P(2, 3, r'X 接上後，若要 X 兩端的電壓回復至 6.0 V，R$_1$ 應換成多大的電阻器？', r'With X connected, what resistance should replace R$_1$ so that the voltage across X returns to 6.0 V?',
       fm(r'X 兩端與 R$_1$ 兩端的電壓須相等 (1M)，所以 R$_1$ 應等於並聯電阻 $<<rp>>$ k$\Omega$ (1A)', rp=sf(Rp, 2)),
       fm(r'The voltages across X and across R$_1$ must be equal (1M), so R$_1$ should equal the parallel resistance, $<<rp>>$ k$\Omega$ (1A)', rp=sf(Rp, 2)), '1M+1A')],
    **F2(div_fig(('R', r'R$_1$'), ('R', r'R$_2$'), '12 V', out=None, load=('R', 'X'))))
assert abs(vL - 3.0) < 1e-9

# SQ-D5 中：溫度感應電橋
V = 9.0
Rt2 = 1.5
vP2 = V * Rt2 / (3.0 + Rt2)
vQ = V / 2
vP3 = vQ - 2.0
Rt3 = 3.0 * vP3 / (V - vP3)
sq(2, TP,
    r'在圖示的電路中，電池的電動勢為 9.0 V（內阻可略去不計）。左邊是一個 3.0 k$\Omega$ 電阻器與熱敏電阻器 T 串聯，右邊是兩個 3.0 k$\Omega$ 電阻器串聯。理想伏特計接在 P 和 Q 之間。',
    r'In the circuit shown, the battery has e.m.f. 9.0 V (negligible internal resistance). On the left, a 3.0 k$\Omega$ resistor is in series with a thermistor T; on the right, two 3.0 k$\Omega$ resistors are in series. An ideal voltmeter is connected between P and Q.',
    [P(2, 3, r'在 30 °C 時，T 的電阻為 3.0 k$\Omega$。解釋為何伏特計讀數為零。', r'At 30 °C, the resistance of T is 3.0 k$\Omega$. Explain why the voltmeter reading is zero.',
       r'T 兩端電壓 $=\dfrac{3.0}{6.0}\times9.0=4.5$ V；右邊下面的電阻器兩端也是 4.5 V (1)。P、Q 之間沒有電壓差，讀數為零 (1)。',
       r'Voltage across T $=\dfrac{3.0}{6.0}\times9.0=4.5$ V; the lower resistor on the right also has 4.5 V (1). There is no voltage between P and Q, so the reading is zero (1).', '1+1'),
     P(2, 3, r'在 60 °C 時，T 的電阻為 1.5 k$\Omega$。求伏特計的讀數。', r'At 60 °C, the resistance of T is 1.5 k$\Omega$. Find the voltmeter reading.',
       fm(r'T 兩端電壓 $=\dfrac{1.5}{3.0+1.5}\times9.0=<<p>>$ V (1M)；讀數 $=4.5-<<p>>=<<d>>$ V (1A)', p=sf(vP2, 2), d=sf(vQ - vP2, 2)),
       fm(r'Voltage across T $=\dfrac{1.5}{3.0+1.5}\times9.0=<<p>>$ V (1M); reading $=4.5-<<p>>=<<d>>$ V (1A)', p=sf(vP2, 2), d=sf(vQ - vP2, 2)), '1M+1A'),
     P(2, 4, r'溫度再升高，伏特計讀數變為 2.0 V。求 T 此時的電阻。', r'At a higher temperature the voltmeter reads 2.0 V. Find the resistance of T at this temperature.',
       fm(r'T 兩端電壓 $=4.5-2.0=2.5$ V，3.0 k$\Omega$ 兩端 $=6.5$ V (1M)；$R_T=3.0\times\dfrac{2.5}{6.5}=<<r>>$ k$\Omega$ (1A)', r=sf(Rt3)),
       fm(r'Voltage across T $=4.5-2.0=2.5$ V, across 3.0 k$\Omega$ $=6.5$ V (1M); $R_T=3.0\times\dfrac{2.5}{6.5}=<<r>>$ k$\Omega$ (1A)', r=sf(Rt3)), '1M+1A')],
    **F2(bridge_fig(('R', r'3.0 k$\Omega$'), ('T', 'T'), ('R', r'3.0 k$\Omega$'), ('R', r'3.0 k$\Omega$'), '9.0 V')))


def fig_street(L):
    box = {'zh': '控制電路', 'en': 'control circuit'}[L]
    lamp = {'zh': '街燈', 'en': 'street lamp'}[L]
    c = el('B', (0, 0), (0, 3), '6.0 V', 'l') + W((0, 3), (2.5, 3)) + W((0, 0), (2.5, 0))
    c += el('R', (2.5, 3), (2.5, 1.5), 'R', 'l_') + el('D', (2.5, 1.5), (2.5, 0), 'LDR', 'l_')
    c += W((2.5, 1.5), (4.3, 1.5)) + W((2.5, 0), (4.3, 0)) + dots((2.5, 1.5), (2.5, 0))
    c += r'\draw[thick] (4.3,-0.4) rectangle (6.7,1.9); \node[align=center] at (5.5,0.75) {%s};' % box
    c += W((6.7, 1.45), (7.5, 1.45)) + r'\draw (7.5,1.45) to[lamp] (7.5,0.05);' + W((7.5, 0.05), (6.7, 0.05))
    c += node((7.75, 0.75), lamp, 'right')
    return C(c)


# SQ-D6 中：設計街燈
V, vt, Rdusk, Rdark = 6.0, 3.0, 15.0, 30.0
sq(2, TP,
    r'圖示一個自動街燈的設計。電阻器 R 與光敏電阻器 (LDR) 組成分壓器，接到一個 6.0 V 電池（內阻可略去不計）。LDR 兩端的電壓輸入控制電路；當輸入電壓達到 3.0 V 時，控制電路便亮起街燈。控制電路從分壓器取得的電流可略去不計。',
    r'The figure shows the design of an automatic street lamp. A resistor R and a light-dependent resistor (LDR) form a potential divider connected to a 6.0 V battery (negligible internal resistance). The voltage across the LDR is fed to a control circuit, which switches on the street lamp when its input voltage reaches 3.0 V. The current drawn by the control circuit from the divider is negligible.',
    [P(2, 3, r'解釋為何這個設計會在天黑時亮起街燈。', r'Explain why this design switches on the street lamp when it gets dark.',
       r'天黑時 LDR 的電阻增大 (1)，LDR 分得的電壓增大，達到 3.0 V 時街燈便亮起 (1)。',
       r'When it gets dark the resistance of the LDR increases (1), so the voltage across the LDR increases and the lamp switches on when it reaches 3.0 V (1).', '1+1'),
     P(2, 3, r'黃昏時 LDR 的電阻為 15 k$\Omega$。要街燈在黃昏時亮起，R 的電阻應為多少？', r'At dusk the resistance of the LDR is 15 k$\Omega$. What should the resistance of R be so that the lamp switches on at dusk?',
       r'LDR 兩端 3.0 V，R 兩端 $6.0-3.0=3.0$ V (1M)；電流相同，所以 $R=15$ k$\Omega$ (1A)',
       r'3.0 V across the LDR and $6.0-3.0=3.0$ V across R (1M); same current, so $R=15$ k$\Omega$ (1A)', '1M+1A'),
     P(2, 3, r'工程師想街燈在更暗（LDR 的電阻為 30 k$\Omega$）時才亮起。R 應增大還是減小？求 R 的新數值。', r'The engineer wants the lamp to switch on only when it is darker (resistance of the LDR $=30$ k$\Omega$). Should R be increased or decreased? Find the new value of R.',
       r'增大 (1)。LDR 兩端仍須為 3.0 V，即 R 須等於 LDR 的電阻，$R=30$ k$\Omega$ (1)。',
       r'Increased (1). The voltage across the LDR must still be 3.0 V, so R must equal the resistance of the LDR: $R=30$ k$\Omega$ (1).', '1+1')],
    fig_zh=fig_street('zh'), fig_en=fig_street('en'))


def fig_calib(L):
    t = {'zh': ('水', '溫度計', '熱敏電阻器', '分壓器\\\\及伏特計', '攪拌器'),
         'en': ('water', 'thermometer', 'thermistor', 'divider circuit\\\\and voltmeter', 'stirrer')}[L]
    c = r'\draw[thick] (0,3.0) -- (0,0) -- (3.6,0) -- (3.6,3.0);'
    c += r'\fill[gray!15] (0.03,0.03) rectangle (3.57,2.2); \draw[gray] (0,2.2) -- (3.6,2.2);'
    c += node((3.5, 0.08), t[0], 'above left')
    c += thermometer(0.7, 0.6, length=3.0, level=0.45)
    c += r'\draw[gray] (0.78,3.1) -- (-0.4,3.4);' + node((-0.4, 3.4), t[1], 'left')
    c += r'\draw[thick] (1.6,0.35) -- (1.6,3.7) (1.35,0.35) -- (1.85,0.35);' + node((1.6, 3.7), t[4], 'above')
    c += r'\fill (2.7,0.9) ellipse (0.13 and 0.18);'
    c += r'\draw (2.65,1.05) -- (2.65,3.5) -- (4.6,3.5); \draw (2.75,1.05) -- (2.75,3.3) -- (4.6,3.3);'
    c += r'\draw[gray] (2.85,0.85) -- (4.1,0.6);' + node((4.1, 0.6), t[2], 'right')
    c += r'\draw[thick] (4.6,2.8) rectangle (7.0,4.0); \node[align=center,font=\footnotesize] at (5.8,3.4) {%s};' % t[3]
    return C(c)


# SQ-D7 中：校準熱敏電阻溫度計（實驗）
sq(2, TP,
    r'一名學生想用熱敏電阻器和一個定值電阻器組成的分壓器製作一個電子溫度計。他把熱敏電阻器和一支玻璃液體溫度計放進一杯水中，如圖所示，並用伏特計量度熱敏電阻器兩端的輸出電壓。',
    r'A student wants to make an electronic thermometer using a potential divider made up of a thermistor and a fixed resistor. He places the thermistor and a liquid-in-glass thermometer in a beaker of water, as shown, and measures the output voltage across the thermistor with a voltmeter.',
    [P(3, 5, r'描述他應如何得到一條可用來讀取溫度的校準曲線。', r'Describe how he should obtain a calibration curve for reading temperatures.',
       r'把水逐步加熱（或加入熱水／冰）得到不同溫度 (1)；每次攪拌後同時記錄溫度計讀數及伏特計讀數 (1)；畫出輸出電壓對溫度的線圖，即為校準曲線 (1)。',
       r'Heat the water step by step (or add hot water / ice) to obtain different temperatures (1); after stirring each time, record the thermometer reading and the voltmeter reading together (1); plot a graph of output voltage against temperature as the calibration curve (1).', '1+1+1'),
     P(1, 2, r'為何每次讀數前都要攪拌水並稍等片刻？', r'Why should the water be stirred and a short time allowed before each reading?',
       r'令水溫均勻，並令熱敏電阻器與溫度計都達到水的溫度 (1)。',
       r'So that the water temperature is uniform and both the thermistor and the thermometer reach the temperature of the water (1).', '1'),
     P(1, 2, r'校準曲線並不是一條直線。這對使用這個溫度計有甚麼影響？', r'The calibration curve is not a straight line. How does this affect the use of this thermometer?',
       r'溫度與輸出電壓不成正比，不能只用兩個定點把刻度平均劃分，必須由校準曲線讀取溫度 (1)。',
       r'Temperature is not proportional to the output voltage, so the scale cannot be divided evenly from two fixed points; temperatures must be read from the calibration curve (1).', '1')],
    fig_zh=fig_calib('zh'), fig_en=fig_calib('en'))


def fig_sqd8():
    c = el('B', (0, 0), (0, 4.5), '12 V', 'l') + W((0, 4.5), (2.5, 4.5)) + W((0, 0), (6.6, 0))
    c += el('R', (2.5, 4.5), (2.5, 3.0), r'R$_1$', 'l_') + el('R', (2.5, 3.0), (2.5, 1.5), r'R$_2$', 'l_')
    c += el('R', (2.5, 1.5), (2.5, 0), r'R$_3$', 'l_')
    c += W((2.5, 3.0), (3.0, 3.0)) + el('S', (3.0, 3.0), (4.5, 3.0), 'S', 'l') + el('R', (4.5, 3.0), (4.5, 1.5), r'R$_4$', 'l')
    c += W((4.5, 1.5), (2.5, 1.5)) + W((4.5, 1.5), (6.6, 1.5))
    c += term((6.6, 1.5)) + term((6.6, 0))
    c += r'\draw[-{Stealth[length=1.8mm]}] (6.6,0.12) -- (6.6,1.38);' + node((6.7, 0.75), r'$V_\text{out}$', 'right')
    c += dots((2.5, 3.0), (2.5, 1.5), (2.5, 0), (4.5, 1.5))
    return C(c)


# SQ-D8 中：開關接入並聯電阻器
V = 12.0
v0 = V * 4 / 12
v1 = V * 4 / (4 + 2 + 4)
sq(2, TP,
    r'在圖示的電路中，R$_1$、R$_2$、R$_3$ 和 R$_4$ 的電阻都是 4.0 k$\Omega$，電池的電動勢為 12 V（內阻可略去不計）。輸出電壓 $V_\text{out}$ 取自 R$_3$ 的兩端。R$_4$ 與開關 S 串聯後接在 R$_2$ 的兩端。',
    r'In the circuit shown, R$_1$, R$_2$, R$_3$ and R$_4$ each have resistance 4.0 k$\Omega$. The battery has e.m.f. 12 V (negligible internal resistance). The output voltage $V_\text{out}$ is taken across R$_3$. R$_4$, in series with switch S, is connected across R$_2$.',
    [P(1, 2, r'S 斷開時，$V_\text{out}$ 是多少？', r'What is $V_\text{out}$ when S is open?',
       r'$V_\text{out}=\dfrac{4.0}{12}\times12=4.0$ V (1A)', r'$V_\text{out}=\dfrac{4.0}{12}\times12=4.0$ V (1A)', '1A'),
     P(2, 3, r'把 S 閉合，求 $V_\text{out}$。', r'S is closed. Find $V_\text{out}$.',
       fm(r'R$_2$ 與 R$_4$ 並聯 $=2.0$ k$\Omega$，總電阻 $=10$ k$\Omega$ (1M)；$V_\text{out}=\dfrac{4.0}{10}\times12=<<v>>$ V (1A)', v=sf(v1, 2)),
       fm(r'R$_2$ and R$_4$ in parallel $=2.0$ k$\Omega$, total resistance $=10$ k$\Omega$ (1M); $V_\text{out}=\dfrac{4.0}{10}\times12=<<v>>$ V (1A)', v=sf(v1, 2)), '1M+1A'),
     P(2, 3, r'S 斷開。若只更換 R$_3$，要令 $V_\text{out}=6.0$ V，R$_3$ 應為多少？', r'S is open. If only R$_3$ is replaced, what should its resistance be so that $V_\text{out}=6.0$ V?',
       r'R$_3$ 兩端須與 R$_1$、R$_2$ 合共兩端的電壓相等 (1M)，$R_3=4.0+4.0=8.0$ k$\Omega$ (1A)',
       r'The voltage across R$_3$ must equal that across R$_1$ and R$_2$ together (1M), so $R_3=4.0+4.0=8.0$ k$\Omega$ (1A)', '1M+1A')],
    **F2(fig_sqd8()))

# SQ-D9 難：兩次讀數求 R 及電源電壓
Ra, va, Rb, vb, Rc = 6.0, 2.0, 1.0, 4.5, 2.0
k = vb / va
Rf = (Ra - k * Rb) / (k - 1)
Vs = va * (Rf + Ra) / Rf
vc = Vs * Rf / (Rf + Rc)
assert abs(Rf - 3.0) < 1e-9 and abs(Vs - 6.0) < 1e-9
sq(3, TP,
    r'熱敏電阻器 T 與一個電阻未知的定值電阻器 R 串聯，接到一個電壓 $V$ 未知、內阻可略去不計的電源。理想伏特計接在 R 的兩端，如圖所示。T 在 20 °C 時的電阻為 6.0 k$\Omega$，伏特計讀數為 2.0 V；在 80 °C 時 T 的電阻為 1.0 k$\Omega$，讀數為 4.5 V。',
    r'A thermistor T is connected in series with a fixed resistor R of unknown resistance to a supply of unknown voltage $V$ and negligible internal resistance. An ideal voltmeter is connected across R, as shown. At 20 °C the resistance of T is 6.0 k$\Omega$ and the voltmeter reads 2.0 V; at 80 °C the resistance of T is 1.0 k$\Omega$ and the reading is 4.5 V.',
    [P(2, 3, r'以 $V$ 和 $R$（以 k$\Omega$ 計）寫出兩條方程。', r'Write down two equations in terms of $V$ and $R$ (in k$\Omega$).',
       r'$2.0=\dfrac{R}{R+6.0}V$ (1)；$4.5=\dfrac{R}{R+1.0}V$ (1)', r'$2.0=\dfrac{R}{R+6.0}V$ (1); $4.5=\dfrac{R}{R+1.0}V$ (1)', '1+1'),
     P(2, 4, r'求 $R$。', r'Find $R$.',
       r'兩式相除：$\dfrac{4.5}{2.0}=\dfrac{R+6.0}{R+1.0}$ (1M)，$2.25R+2.25=R+6.0$，$R=3.0$ k$\Omega$ (1A)',
       r'Dividing: $\dfrac{4.5}{2.0}=\dfrac{R+6.0}{R+1.0}$ (1M), $2.25R+2.25=R+6.0$, $R=3.0$ k$\Omega$ (1A)', '1M+1A'),
     P(1, 2, r'求 $V$。', r'Find $V$.', r'$V=2.0\times\dfrac{3.0+6.0}{3.0}=6.0$ V (1A)', r'$V=2.0\times\dfrac{3.0+6.0}{3.0}=6.0$ V (1A)', '1A'),
     P(1, 2, r'在 50 °C 時 T 的電阻為 2.0 k$\Omega$。預測伏特計的讀數。', r'At 50 °C the resistance of T is 2.0 k$\Omega$. Predict the voltmeter reading.',
       fm(r'$\dfrac{3.0}{3.0+2.0}\times6.0=<<v>>$ V (1A)', v=sf(vc, 2)), fm(r'$\dfrac{3.0}{3.0+2.0}\times6.0=<<v>>$ V (1A)', v=sf(vc, 2)), '1A')],
    **F2(div_fig(('T', 'T'), ('R', 'R'), '$V$', out='V')))

# SQ-D10 難：設計分壓器供電給裝置
V, Vd, Id = 12.0, 6.0, 0.10
Rd = Vd / Id
R2 = 120.0
Rp = R2 * Rd / (R2 + Rd)
vbad = V * Rp / (R2 + Rp)
R1 = Rp
assert abs(Rd - 60) < 1e-9 and abs(Rp - 40) < 1e-9 and abs(vbad - 3.0) < 1e-9
sq(3, TP,
    r'一個裝置 X 在 6.0 V 下正常運作時，流經它的電流為 0.10 A。一名學生想用兩個電阻器 R$_1$ 和 R$_2$ 組成分壓器，從一個 12 V 電池（內阻可略去不計）供電給 X，X 接在 R$_2$ 的兩端，如圖所示。假設 X 的電阻不變。',
    r'A device X takes a current of 0.10 A when working normally at 6.0 V. A student wants to supply X from a 12 V battery (negligible internal resistance) using a potential divider made up of two resistors R$_1$ and R$_2$, with X connected across R$_2$ as shown. Assume that the resistance of X is constant.',
    [P(1, 2, r'求 X 的電阻。', r'Find the resistance of X.', r'$R_X=\dfrac{6.0}{0.10}=60\ \Omega$ (1A)', r'$R_X=\dfrac{6.0}{0.10}=60\ \Omega$ (1A)', '1A'),
     P(2, 3, r'學生選用 $R_1=R_2=120\ \Omega$。求 X 兩端的電壓。', r'The student chooses $R_1=R_2=120\ \Omega$. Find the voltage across X.',
       r'R$_2$ 與 X 並聯 $=\dfrac{120\times60}{120+60}=40\ \Omega$ (1M)；$V_X=\dfrac{40}{120+40}\times12=3.0$ V (1A)',
       r'R$_2$ in parallel with X $=\dfrac{120\times60}{120+60}=40\ \Omega$ (1M); $V_X=\dfrac{40}{120+40}\times12=3.0$ V (1A)', '1M+1A'),
     P(2, 3, r'保留 $R_2=120\ \Omega$，R$_1$ 應改為多少才能令 X 正常運作？', r'Keeping $R_2=120\ \Omega$, what should R$_1$ be changed to so that X works normally?',
       r'X 兩端須為 6.0 V，即 R$_1$ 兩端也是 6.0 V (1M)，所以 $R_1=40\ \Omega$ (1A)',
       r'X must have 6.0 V, so R$_1$ also has 6.0 V (1M); hence $R_1=40\ \Omega$ (1A)', '1M+1A'),
     P(1, 2, r'解釋學生原來的設計為何失敗。', r'Explain why the student’s original design failed.',
       r'X 與 R$_2$ 並聯令下部的電阻減小，下部分得的電壓少於一半 (1)。',
       r'X in parallel with R$_2$ reduces the resistance of the lower part, so the lower part takes less than half of the voltage (1).', '1')],
    **F2(div_fig(('R', r'R$_1$'), ('R', r'R$_2$'), '12 V', out=None, load=('R', 'X'))))

# =====================================================================
# 分壓器 S 7：易 2、中 4、難 1
# =====================================================================
V, a, b = 15.0, 1.2, 1.8
s(1, TP, 2, 3,
  r'一個 1.2 k$\Omega$ 電阻器與一個 1.8 k$\Omega$ 電阻器串聯，接到一個 15 V 電源（內阻可略去不計）。求 1.8 k$\Omega$ 電阻器兩端的電壓。',
  r'A 1.2 k$\Omega$ resistor and a 1.8 k$\Omega$ resistor are connected in series to a 15 V supply (negligible internal resistance). Find the voltage across the 1.8 k$\Omega$ resistor.',
  fm(r'$V=\dfrac{1.8}{1.2+1.8}\times15$ (1M) $=<<v>>$ V (1A)', v=sf(V * b / (a + b), 2)),
  fm(r'$V=\dfrac{1.8}{1.2+1.8}\times15$ (1M) $=<<v>>$ V (1A)', v=sf(V * b / (a + b), 2)))

s(1, TP, 2, 3,
  r'一個 5.0 V 電池（內阻可略去不計）與電阻器 R$_1$ 及一個 3.0 k$\Omega$ 電阻器串聯。3.0 k$\Omega$ 電阻器兩端的電壓為 2.0 V。求 R$_1$ 的電阻。',
  r'A 5.0 V battery (negligible internal resistance) is connected in series with a resistor R$_1$ and a 3.0 k$\Omega$ resistor. The voltage across the 3.0 k$\Omega$ resistor is 2.0 V. Find the resistance of R$_1$.',
  r'R$_1$ 兩端電壓 $=5.0-2.0=3.0$ V；$\dfrac{R_1}{3.0}=\dfrac{3.0}{2.0}$ (1M)，$R_1=4.5$ k$\Omega$ (1A)',
  r'Voltage across R$_1$ $=5.0-2.0=3.0$ V; $\dfrac{R_1}{3.0}=\dfrac{3.0}{2.0}$ (1M), $R_1=4.5$ k$\Omega$ (1A)')
assert abs(3.0 * 3.0 / 2.0 - 4.5) < 1e-9

V, R, Rb, Rd = 6.0, 4.0, 0.80, 40.0
vb, vd = V * Rb / (R + Rb), V * Rd / (R + Rd)
s(2, TP, 3, 4,
  r'一個光敏電阻器 (LDR) 與一個 4.0 k$\Omega$ 電阻器串聯，接到一個 6.0 V 電池（內阻可略去不計），輸出電壓取自 LDR 的兩端。LDR 在光亮時的電阻為 0.80 k$\Omega$，在黑暗時為 40 k$\Omega$。由光亮變為黑暗時，輸出電壓改變了多少？',
  r'A light-dependent resistor (LDR) is connected in series with a 4.0 k$\Omega$ resistor to a 6.0 V battery (negligible internal resistance). The output voltage is taken across the LDR. The resistance of the LDR is 0.80 k$\Omega$ in bright light and 40 k$\Omega$ in the dark. By how much does the output voltage change from bright to dark?',
  fm(r'光亮：$\dfrac{0.80}{4.0+0.80}\times6.0=<<a>>$ V (1M)；黑暗：$\dfrac{40}{4.0+40}\times6.0=<<b>>$ V (1M)；增加 $<<d>>$ V (1A)', a=sf(vb), b=sf(vd), d=sf(vd - vb)),
  fm(r'Bright: $\dfrac{0.80}{4.0+0.80}\times6.0=<<a>>$ V (1M); dark: $\dfrac{40}{4.0+40}\times6.0=<<b>>$ V (1M); an increase of $<<d>>$ V (1A)', a=sf(vb), b=sf(vd), d=sf(vd - vb)))

V, Rtr, Rlow, RL = 9.0, 20.0, 5.0, 5.0
Rp = Rlow * RL / (Rlow + RL)
vo = V * Rp / (Rtr - Rlow + Rp)
s(2, TP, 3, 4,
  r'一個電位器的電阻軌總電阻為 20 k$\Omega$，兩端接到一個 9.0 V 電池（內阻可略去不計）。滑動觸點與電阻軌下端之間的電阻為 5.0 k$\Omega$。一個 5.0 k$\Omega$ 的負載接在滑動觸點與下端之間。求負載兩端的電壓。',
  r'The track of a potentiometer has a total resistance of 20 k$\Omega$ and its ends are connected to a 9.0 V battery (negligible internal resistance). The resistance between the sliding contact and the lower end of the track is 5.0 k$\Omega$. A 5.0 k$\Omega$ load is connected between the sliding contact and the lower end. Find the voltage across the load.',
  fm(r'下部並聯電阻 $=2.5$ k$\Omega$，上部 $=15$ k$\Omega$ (1M)；$V=\dfrac{2.5}{15+2.5}\times9.0$ (1M) $=<<v>>$ V (1A)', v=sf(vo)),
  fm(r'Lower parallel resistance $=2.5$ k$\Omega$, upper part $=15$ k$\Omega$ (1M); $V=\dfrac{2.5}{15+2.5}\times9.0$ (1M) $=<<v>>$ V (1A)', v=sf(vo)))

V, R, I = 12.0, 5.0, 1.5e-3
Rt = V / I / 1e3 - R
vt = I * Rt * 1e3
s(2, TP, 3, 4,
  r'一個熱敏電阻器與一個 5.0 k$\Omega$ 電阻器串聯，接到一個 12 V 電池（內阻可略去不計）。電路中的電流為 1.5 mA。求熱敏電阻器的電阻及其兩端的電壓。',
  r'A thermistor is connected in series with a 5.0 k$\Omega$ resistor to a 12 V battery (negligible internal resistance). The current in the circuit is 1.5 mA. Find the resistance of the thermistor and the voltage across it.',
  fm(r'總電阻 $=\dfrac{12}{1.5\times10^{-3}}=8000\ \Omega=8.0$ k$\Omega$ (1M)；$R_T=8.0-5.0=<<r>>$ k$\Omega$ (1A)；$V_T=(1.5\times10^{-3})(3.0\times10^3)=<<v>>$ V (1A)', r=sf(Rt, 2), v=sf(vt, 2)),
  fm(r'Total resistance $=\dfrac{12}{1.5\times10^{-3}}=8000\ \Omega=8.0$ k$\Omega$ (1M); $R_T=8.0-5.0=<<r>>$ k$\Omega$ (1A); $V_T=(1.5\times10^{-3})(3.0\times10^3)=<<v>>$ V (1A)', r=sf(Rt, 2), v=sf(vt, 2)))

V = 6.0
vp, vq = V * 2 / 3, V * 1 / 3
s(2, TP, 2, 3,
  r'在圖示的電路中，電池的電動勢為 6.0 V（內阻可略去不計）。求接在 P 和 Q 之間的理想伏特計的讀數。',
  r'In the circuit shown, the battery has e.m.f. 6.0 V (negligible internal resistance). Find the reading of the ideal voltmeter connected between P and Q.',
  fm(r'2.0 k$\Omega$（左下）兩端 $=\dfrac{2}{3}\times6.0=<<p>>$ V；1.0 k$\Omega$（右下）兩端 $=\dfrac{1}{3}\times6.0=<<q>>$ V (1M)；讀數 $=<<d>>$ V (1A)', p=sf(vp, 2), q=sf(vq, 2), d=sf(vp - vq, 2)),
  fm(r'Across 2.0 k$\Omega$ (lower left) $=\dfrac{2}{3}\times6.0=<<p>>$ V; across 1.0 k$\Omega$ (lower right) $=\dfrac{1}{3}\times6.0=<<q>>$ V (1M); reading $=<<d>>$ V (1A)', p=sf(vp, 2), q=sf(vq, 2), d=sf(vp - vq, 2)),
  **F2(bridge_fig(('R', r'1.0 k$\Omega$'), ('R', r'2.0 k$\Omega$'), ('R', r'2.0 k$\Omega$'), ('R', r'1.0 k$\Omega$'), '6.0 V')))

V, R1, R2, vo = 10.0, 2.0, 3.0, 5.0
Rp = R1 * vo / (V - vo)
RL = 1 / (1 / Rp - 1 / R2)
assert abs(RL - 6.0) < 1e-9
s(3, TP, 3, 4,
  r'一個 2.0 k$\Omega$ 電阻器（上）與一個 3.0 k$\Omega$ 電阻器（下）串聯，接到一個 10 V 電池（內阻可略去不計）。把一個負載接在 3.0 k$\Omega$ 電阻器兩端後，負載兩端的電壓為 5.0 V。求負載的電阻。',
  r'A 2.0 k$\Omega$ resistor (upper) and a 3.0 k$\Omega$ resistor (lower) are connected in series to a 10 V battery (negligible internal resistance). After a load is connected across the 3.0 k$\Omega$ resistor, the voltage across the load is 5.0 V. Find the resistance of the load.',
  r'2.0 k$\Omega$ 兩端也是 5.0 V，所以下部並聯電阻 $=2.0$ k$\Omega$ (1M)；$\dfrac{1}{2.0}=\dfrac{1}{3.0}+\dfrac{1}{R}$ (1M)，$R=6.0$ k$\Omega$ (1A)',
  r'The 2.0 k$\Omega$ resistor also has 5.0 V, so the lower parallel resistance $=2.0$ k$\Omega$ (1M); $\dfrac{1}{2.0}=\dfrac{1}{3.0}+\dfrac{1}{R}$ (1M), $R=6.0$ k$\Omega$ (1A)')

# =====================================================================
# 電動勢與內阻（emf）MC 17：易 5、中 8、難 4
# =====================================================================
TP = 'emf'
EPS = r'$\varepsilon$'


def O(v):
    return r'%s $\Omega$' % v


# MC-E1 易
e, r, R = 6.0, 0.50, 2.5
I = e / (R + r)
mcn(1, TP,
    r'一個電動勢為 6.0 V、內阻為 0.50 $\Omega$ 的電池接到一個 2.5 $\Omega$ 電阻器。電池的端電壓是多少？',
    r'A battery of e.m.f. 6.0 V and internal resistance 0.50 $\Omega$ is connected to a 2.5 $\Omega$ resistor. What is the terminal voltage of the battery?',
    I * R, [e, I * r, e - r], ('V', 2),
    fm(r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{6.0}{2.5+0.50}=<<i>>$ A；$V=IR=<<v>>$ V。6.0 V：忽略內阻；1.0 V：那是內阻上損失的電壓 $Ir$；5.5 V：誤把 $\varepsilon-r$ 當作端電壓。', i=sf(I, 2), v=sf(I * R, 2)),
    fm(r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{6.0}{2.5+0.50}=<<i>>$ A; $V=IR=<<v>>$ V. 6.0 V: internal resistance ignored; 1.0 V: the lost volts $Ir$; 5.5 V: $\varepsilon-r$ wrongly taken as the terminal voltage.', i=sf(I, 2), v=sf(I * R, 2)))

# MC-E2 易
e, V, R = 1.5, 1.2, 2.0
I = V / R
r = (e - V) / I
mcn(1, TP,
    r'把一個理想伏特計直接接在一個電池的兩端，讀數為 1.5 V。把一個 2.0 $\Omega$ 電阻器接到電池後，伏特計讀數降至 1.2 V。電池的內阻是多少？',
    r'An ideal voltmeter connected directly across a cell reads 1.5 V. When a 2.0 $\Omega$ resistor is connected to the cell, the voltmeter reading falls to 1.2 V. What is the internal resistance of the cell?',
    r, [e / I, R, (e - V) / V], (OM, 2),
    fm(r'$I=\dfrac{1.2}{2.0}=0.60$ A；$r=\dfrac{\varepsilon-V}{I}=\dfrac{0.30}{0.60}=<<r>>\ \Omega$。2.5 $\Omega$：$\dfrac{1.5}{0.60}$ 是總電阻；2.0 $\Omega$ 是外電阻；0.25 $\Omega$：誤用 $\dfrac{0.30}{1.2}$。', r=sf(r, 2)),
    fm(r'$I=\dfrac{1.2}{2.0}=0.60$ A; $r=\dfrac{\varepsilon-V}{I}=\dfrac{0.30}{0.60}=<<r>>\ \Omega$. 2.5 $\Omega$: $\dfrac{1.5}{0.60}$ is the total resistance; 2.0 $\Omega$ is the external resistance; 0.25 $\Omega$: $\dfrac{0.30}{1.2}$ used.', r=sf(r, 2)))

# MC-E3 易：概念判斷
mct(1, TP,
    r'下列有關電池的電動勢 $\varepsilon$ 和端電壓 $V$ 的陳述，哪些正確？\par (1) $\varepsilon$ 是電池給予每單位電荷的能量。\par (2) 電池沒有電流輸出時，$V=\varepsilon$。\par (3) 外電阻減小時，$V$ 會增大。',
    r'Which of the following statements about the e.m.f. $\varepsilon$ and the terminal voltage $V$ of a battery are correct?\par (1) $\varepsilon$ is the energy given by the battery to each unit of charge.\par (2) $V=\varepsilon$ when the battery delivers no current.\par (3) $V$ increases when the external resistance decreases.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'(1) 對：電動勢的定義。(2) 對：$V=\varepsilon-Ir$，$I=0$ 時 $V=\varepsilon$。(3) 錯：外電阻減小，電流增大，內阻上損失的電壓 $Ir$ 增大，$V$ 減小。',
    r'(1) Correct: this is the definition of e.m.f. (2) Correct: $V=\varepsilon-Ir$; when $I=0$, $V=\varepsilon$. (3) Wrong: a smaller external resistance gives a larger current, so the lost volts $Ir$ increase and $V$ decreases.')

# MC-E4 易：相同電池串聯
mct(1, TP,
    r'三個相同的電池串聯（正極接負極），每個電池的電動勢為 2.0 V、內阻為 0.30 $\Omega$。這個電池組的電動勢和內阻是多少？',
    r'Three identical cells, each of e.m.f. 2.0 V and internal resistance 0.30 $\Omega$, are connected in series (positive to negative). What are the e.m.f. and the internal resistance of the battery?',
    (r'6.0 V，0.90 $\Omega$', r'6.0 V, 0.90 $\Omega$'),
    [(r'2.0 V，0.10 $\Omega$', r'2.0 V, 0.10 $\Omega$'), (r'6.0 V，0.10 $\Omega$', r'6.0 V, 0.10 $\Omega$'),
     (r'2.0 V，0.90 $\Omega$', r'2.0 V, 0.90 $\Omega$')], 'D',
    r'串聯時電動勢相加：$3\times2.0=6.0$ V；內阻也相加：$3\times0.30=0.90\ \Omega$。A 是三個電池並聯的結果；B、C 把串聯和並聯的規則混淆。',
    r'In series the e.m.f.s add: $3\times2.0=6.0$ V; the internal resistances also add: $3\times0.30=0.90\ \Omega$. A is the result for three cells in parallel; B and C mix up the series and parallel rules.')

# MC-E5 易：短路電流
e, r = 6.0, 0.30
mcn(1, TP,
    r'一個電動勢為 6.0 V、內阻為 0.30 $\Omega$ 的電池被一條電阻可略去不計的粗導線直接接通（短路）。流經導線的電流是多少？',
    r'A battery of e.m.f. 6.0 V and internal resistance 0.30 $\Omega$ is connected directly by a thick wire of negligible resistance (short circuit). What is the current in the wire?',
    e / r, [0.0, r / e, e * r], ('A', 2),
    r'外電阻為零，$I=\dfrac{\varepsilon}{r}=\dfrac{6.0}{0.30}=20$ A。0：誤以為沒有電阻便沒有電流；0.050 A：比例倒轉；1.8 A：誤用 $\varepsilon r$。',
    r'With zero external resistance, $I=\dfrac{\varepsilon}{r}=\dfrac{6.0}{0.30}=20$ A. 0: wrongly thinks no resistance means no current; 0.050 A: ratio inverted; 1.8 A: $\varepsilon r$ used.')

# MC-E6 中：相同電池並聯
e, r, R = 1.5, 1.0, 2.5
I = e / (R + r / 2)
mcn(2, TP,
    r'兩個相同的電池並聯，每個的電動勢為 1.5 V、內阻為 1.0 $\Omega$。這個組合接到一個 2.5 $\Omega$ 電阻器。流經電阻器的電流是多少？',
    r'Two identical cells, each of e.m.f. 1.5 V and internal resistance 1.0 $\Omega$, are connected in parallel. The combination is connected to a 2.5 $\Omega$ resistor. What is the current through the resistor?',
    I, [2 * e / (R + 2 * r), e / R, e / (R + r)], 'A',
    fm(r'並聯：電動勢仍為 1.5 V，內阻 $=\dfrac{1.0}{2}=0.50\ \Omega$；$I=\dfrac{1.5}{2.5+0.50}=<<i>>$ A。0.667 A：當作串聯；0.600 A：忽略內阻；0.429 A：內阻沒有減半。', i=sf(I)),
    fm(r'In parallel: e.m.f. is still 1.5 V, internal resistance $=\dfrac{1.0}{2}=0.50\ \Omega$; $I=\dfrac{1.5}{2.5+0.50}=<<i>>$ A. 0.667 A: treated as series; 0.600 A: internal resistance ignored; 0.429 A: internal resistance not halved.', i=sf(I)))

# MC-E7 中：兩組數據求電動勢
R1, I1, R2, I2 = 2.0, 1.5, 6.0, 0.75
r = (I2 * R2 - I1 * R1) / (I1 - I2)
e = I1 * (R1 + r)
assert abs(r - 2.0) < 1e-9 and abs(e - 6.0) < 1e-9
mcn(2, TP,
    r'一個電池接到一個 2.0 $\Omega$ 電阻器時，電流為 1.5 A；改接一個 6.0 $\Omega$ 電阻器時，電流為 0.75 A。電池的電動勢是多少？',
    r'When a battery is connected to a 2.0 $\Omega$ resistor, the current is 1.5 A. When it is connected to a 6.0 $\Omega$ resistor instead, the current is 0.75 A. What is the e.m.f. of the battery?',
    e, [I1 * R1, I2 * R2, I1 * R1 + I2 * R2], ('V', 2),
    r'$\varepsilon=1.5(2.0+r)=0.75(6.0+r)$，$3.0+1.5r=4.5+0.75r$，$r=2.0\ \Omega$；$\varepsilon=1.5\times4.0=6.0$ V。3.0 V、4.5 V：分別用 $IR$ 而忽略內阻；7.5 V：誤把兩個 $IR$ 相加。',
    r'$\varepsilon=1.5(2.0+r)=0.75(6.0+r)$, $3.0+1.5r=4.5+0.75r$, $r=2.0\ \Omega$; $\varepsilon=1.5\times4.0=6.0$ V. 3.0 V, 4.5 V: $IR$ alone with internal resistance ignored; 7.5 V: the two $IR$ values added.')

# MC-E8 中：外電阻增大
mct(2, TP,
    r'一個有內阻的電池接到一個可變電阻器。若把可變電阻器的電阻增大，電路中的電流 $I$ 及電池的端電壓 $V$ 會怎樣改變？',
    r'A battery with internal resistance is connected to a rheostat. If the resistance of the rheostat is increased, how will the current $I$ in the circuit and the terminal voltage $V$ of the battery change?',
    (r'$I$ 減小，$V$ 增大', r'$I$ decreases, $V$ increases'),
    [(r'$I$ 減小，$V$ 減小', r'$I$ decreases, $V$ decreases'), (r'$I$ 增大，$V$ 增大', r'$I$ increases, $V$ increases'),
     (r'$I$ 減小，$V$ 不變', r'$I$ decreases, $V$ unchanged')], 'D',
    r'總電阻增大，$I=\dfrac{\varepsilon}{R+r}$ 減小；內阻上損失的電壓 $Ir$ 減小，所以 $V=\varepsilon-Ir$ 增大。C：只有內阻為零時 $V$ 才不變。',
    r'The total resistance increases, so $I=\dfrac{\varepsilon}{R+r}$ decreases. The lost volts $Ir$ decrease, so $V=\varepsilon-Ir$ increases. C: $V$ would be unchanged only if the internal resistance were zero.')

# MC-E9 中：汽車起動
e, r, I = 12.0, 0.020, 150.0
mcn(2, TP,
    r'一個汽車電池的電動勢為 12 V，內阻為 0.020 $\Omega$。起動汽車時，起動馬達從電池取得 150 A 的電流。此時電池的端電壓是多少？',
    r'A car battery has e.m.f. 12 V and internal resistance 0.020 $\Omega$. When the car is started, the starter motor draws a current of 150 A from the battery. What is the terminal voltage of the battery at this moment?',
    e - I * r, [I * r, e, e + I * r], ('V', 2),
    r'$V=\varepsilon-Ir=12-150\times0.020=12-3.0=9.0$ V。3.0 V 是損失的電壓；12 V：忽略內阻；15 V：把 $Ir$ 加上去（正負號錯誤）。',
    r'$V=\varepsilon-Ir=12-150\times0.020=12-3.0=9.0$ V. 3.0 V is the lost volts; 12 V: internal resistance ignored; 15 V: $Ir$ added (sign error).')

# MC-E10 中：有內阻的並聯電路
e, r = 12.0, 1.0
Rp = 6.0 * 3.0 / 9.0
I = e / (Rp + r)
I6 = I * Rp / 6.0
mcn(2, TP,
    r'在圖示的電路中，電池的電動勢為 12 V，內阻為 1.0 $\Omega$。流經 6.0 $\Omega$ 電阻器的電流是多少？',
    r'In the circuit shown, the battery has e.m.f. 12 V and internal resistance 1.0 $\Omega$. What is the current through the 6.0 $\Omega$ resistor?',
    I6, [e / 6.0, e / 7.0, I - I6], 'A',
    fm(r'並聯電阻 $=\dfrac{6.0\times3.0}{6.0+3.0}=2.0\ \Omega$；$I=\dfrac{12}{2.0+1.0}=4.0$ A；端電壓 $=4.0\times2.0=8.0$ V；$I_6=\dfrac{8.0}{6.0}=<<i>>$ A。2.00 A：用 12 V 除以 6.0 $\Omega$（忽略內阻及分流）；1.71 A：誤用 $\dfrac{12}{6.0+1.0}$；2.67 A 是流經 3.0 $\Omega$ 的電流。', i=sf(I6)),
    fm(r'Parallel resistance $=\dfrac{6.0\times3.0}{6.0+3.0}=2.0\ \Omega$; $I=\dfrac{12}{2.0+1.0}=4.0$ A; terminal voltage $=4.0\times2.0=8.0$ V; $I_6=\dfrac{8.0}{6.0}=<<i>>$ A. 2.00 A: 12 V divided by 6.0 $\Omega$; 1.71 A: $\dfrac{12}{6.0+1.0}$ used; 2.67 A is the current in the 3.0 $\Omega$ resistor.', i=sf(I6)),
    **F2(loop([('par', [[('R', O('6.0'))], [('R', O('3.0'))]], 'p')], [('cellr', r'12 V, 1.0 $\Omega$', 'cell')])))

# MC-E11 中：閉合開關後伏特計讀數
e, r = 4.5, 1.5
v0 = e * 3.0 / (3.0 + r)
v1 = e * 1.5 / (1.5 + r)
mct(2, TP,
    r'在圖示的電路中，電池的電動勢為 4.5 V，內阻為 1.5 $\Omega$，兩個電阻器都是 3.0 $\Omega$，伏特計是理想的。開關 S 原本斷開。把 S 閉合後，伏特計的讀數如何改變？',
    r'In the circuit shown, the battery has e.m.f. 4.5 V and internal resistance 1.5 $\Omega$. Both resistors are 3.0 $\Omega$ and the voltmeter is ideal. Switch S is initially open. How does the voltmeter reading change when S is closed?',
    ('由 %s V 減至 %s V' % (sf(v0), sf(v1)), 'decreases from %s V to %s V' % (sf(v0), sf(v1))),
    [('由 4.50 V 減至 %s V' % sf(v1), 'decreases from 4.50 V to %s V' % sf(v1)),
     ('保持 4.50 V 不變', 'remains at 4.50 V'),
     ('保持 %s V 不變' % sf(v0), 'remains at %s V' % sf(v0))], 'A',
    fm(r'S 斷開：$V=\dfrac{3.0}{3.0+1.5}\times4.5=<<a>>$ V。S 閉合：外電阻 $=1.5\ \Omega$，$V=\dfrac{1.5}{1.5+1.5}\times4.5=<<b>>$ V。外電阻減小，電流增大，內阻上損失的電壓增大，端電壓下降。B：S 斷開時誤以為讀數等於電動勢；C、D：誤以為端電壓不變。', a=sf(v0), b=sf(v1)),
    fm(r'S open: $V=\dfrac{3.0}{3.0+1.5}\times4.5=<<a>>$ V. S closed: external resistance $=1.5\ \Omega$, $V=\dfrac{1.5}{1.5+1.5}\times4.5=<<b>>$ V. A smaller external resistance gives a larger current and larger lost volts, so the terminal voltage falls. B: reading with S open wrongly taken as the e.m.f.; C, D: terminal voltage wrongly assumed constant.', a=sf(v0), b=sf(v1)),
    **F2(loop([('par', [[('R', O('3.0'))], [('S', 'S'), ('R', O('3.0'))]], 'p')], [('cellr', r'4.5 V, 1.5 $\Omega$', 'cell')],
              vm=[('p', 'up')])))

# MC-E12 中：逆向求外電阻
e, r, V = 6.0, 0.80, 4.8
I = (e - V) / r
R = V / I
mcn(2, TP,
    r'一個電動勢為 6.0 V、內阻為 0.80 $\Omega$ 的電池接到一個電阻器 R。若電池的端電壓為 4.8 V，R 的電阻是多少？',
    r'A battery of e.m.f. 6.0 V and internal resistance 0.80 $\Omega$ is connected to a resistor R. If the terminal voltage of the battery is 4.8 V, what is the resistance of R?',
    R, [e / I, V / (V / r), V / (e / r)], (OM, 2),
    fm(r'損失的電壓 $=6.0-4.8=1.2$ V，$I=\dfrac{1.2}{0.80}=1.5$ A；$R=\dfrac{4.8}{1.5}=<<r>>\ \Omega$。4.0 $\Omega$：$\dfrac{6.0}{1.5}$ 是總電阻；0.80 $\Omega$：誤用 $I=\dfrac{4.8}{0.80}$；0.64 $\Omega$：誤用 $I=\dfrac{6.0}{0.80}$。', r=sf(R, 2)),
    fm(r'Lost volts $=6.0-4.8=1.2$ V, $I=\dfrac{1.2}{0.80}=1.5$ A; $R=\dfrac{4.8}{1.5}=<<r>>\ \Omega$. 4.0 $\Omega$: $\dfrac{6.0}{1.5}$ is the total resistance; 0.80 $\Omega$: $I=\dfrac{4.8}{0.80}$ used; 0.64 $\Omega$: $I=\dfrac{6.0}{0.80}$ used.', r=sf(R, 2)))

# MC-E13 中：其中一個電池接反
mct(2, TP,
    r'四個相同的電池串聯，每個的電動勢為 1.5 V、內阻為 0.25 $\Omega$，但其中一個電池接反了。這個電池組的電動勢和內阻是多少？',
    r'Four identical cells, each of e.m.f. 1.5 V and internal resistance 0.25 $\Omega$, are connected in series, but one of them is connected the wrong way round. What are the e.m.f. and the internal resistance of the battery?',
    (r'3.0 V，1.0 $\Omega$', r'3.0 V, 1.0 $\Omega$'),
    [(r'6.0 V，1.0 $\Omega$', r'6.0 V, 1.0 $\Omega$'), (r'4.5 V，0.75 $\Omega$', r'4.5 V, 0.75 $\Omega$'),
     (r'3.0 V，0.50 $\Omega$', r'3.0 V, 0.50 $\Omega$')], 'C',
    r'接反的電池的電動勢與其他三個相反：$3\times1.5-1.5=3.0$ V。內阻不論方向都是串聯，仍然相加：$4\times0.25=1.0\ \Omega$。B：把接反的電池當作移除；D：誤以為接反的電池內阻也互相抵消；A：忽略了有一個電池接反。',
    r'The reversed cell opposes the other three: $3\times1.5-1.5=3.0$ V. The internal resistances are still in series whatever the direction: $4\times0.25=1.0\ \Omega$. B: the reversed cell treated as removed; D: the internal resistances wrongly taken to cancel as well; A: the reversal ignored.')

# MC-E14 難：由兩次讀數預測第三次
e, V1, R1, R2 = 9.0, 7.5, 5.0, 2.5
I1 = V1 / R1
r = (e - V1) / I1
I2 = e / (R2 + r)
V2 = I2 * R2
mcn(3, TP,
    r'一個理想伏特計接在一個電池的兩端。電池沒有接上負載時，讀數為 9.0 V；接上一個 5.0 $\Omega$ 電阻器後，讀數為 7.5 V。若把 5.0 $\Omega$ 電阻器換成一個 2.5 $\Omega$ 電阻器，伏特計的讀數是多少？',
    r'An ideal voltmeter is connected across a battery. With no load connected, it reads 9.0 V. With a 5.0 $\Omega$ resistor connected, it reads 7.5 V. If the 5.0 $\Omega$ resistor is replaced by a 2.5 $\Omega$ resistor, what is the voltmeter reading?',
    V2, [V1 / 2, e - I1 * 2, V1], 'V',
    fm(r'$I=\dfrac{7.5}{5.0}=1.5$ A，$r=\dfrac{9.0-7.5}{1.5}=1.0\ \Omega$。換成 2.5 $\Omega$：$I=\dfrac{9.0}{2.5+1.0}=<<i>>$ A，$V=<<i>>\times2.5=<<v>>$ V。3.75 V：誤以為讀數與外電阻成正比；6.00 V：誤以為電流加倍至 3.0 A；7.50 V：誤以為端電壓不變。', i=sf(I2), v=sf(V2)),
    fm(r'$I=\dfrac{7.5}{5.0}=1.5$ A, $r=\dfrac{9.0-7.5}{1.5}=1.0\ \Omega$. With 2.5 $\Omega$: $I=\dfrac{9.0}{2.5+1.0}=<<i>>$ A, $V=<<i>>\times2.5=<<v>>$ V. 3.75 V: reading assumed proportional to the external resistance; 6.00 V: current assumed to double to 3.0 A; 7.50 V: terminal voltage assumed unchanged.', i=sf(I2), v=sf(V2)))

# MC-E15 難：兩個不同電池串聯
eA, rA, eB, rB, R = 6.0, 1.0, 3.0, 0.50, 3.0
I = (eA + eB) / (rA + rB + R)
VB = eB - I * rB
mcn(3, TP,
    r'電池 A（電動勢 6.0 V，內阻 1.0 $\Omega$）與電池 B（電動勢 3.0 V，內阻 0.50 $\Omega$）串聯，兩者的電動勢方向相同，並接到一個 3.0 $\Omega$ 電阻器。電池 B 兩端的電壓是多少？',
    r'Battery A (e.m.f. 6.0 V, internal resistance 1.0 $\Omega$) and battery B (e.m.f. 3.0 V, internal resistance 0.50 $\Omega$) are connected in series with their e.m.f.s in the same direction, and connected to a 3.0 $\Omega$ resistor. What is the voltage across the terminals of battery B?',
    VB, [I * rB, eB, eA - I * rA], ('V', 2),
    fm(r'$I=\dfrac{6.0+3.0}{1.0+0.50+3.0}=<<i>>$ A；$V_B=\varepsilon_B-Ir_B=3.0-<<i>>\times0.50=<<v>>$ V。1.0 V 是 B 內阻上損失的電壓；3.0 V：忽略內阻；4.0 V 是電池 A 兩端的電壓。', i=sf(I, 2), v=sf(VB, 2)),
    fm(r'$I=\dfrac{6.0+3.0}{1.0+0.50+3.0}=<<i>>$ A; $V_B=\varepsilon_B-Ir_B=3.0-<<i>>\times0.50=<<v>>$ V. 1.0 V is the lost volts in B; 3.0 V: internal resistance ignored; 4.0 V is the voltage across battery A.', i=sf(I, 2), v=sf(VB, 2)))

# MC-E16 難：比較兩個電池
mct(3, TP,
    r'電池 X 和電池 Y 的電動勢相同，但 Y 的內阻是 X 的兩倍。下列哪些陳述正確？\par (1) 接上相同的外電阻時，流經 X 的電流較大。\par (2) X 的短路電流是 Y 的兩倍。\par (3) 沒有接上負載時，X 的端電壓較大。',
    r'Batteries X and Y have the same e.m.f., but the internal resistance of Y is twice that of X. Which of the following statements are correct?\par (1) When connected to the same external resistance, the current from X is larger.\par (2) The short-circuit current of X is twice that of Y.\par (3) With no load connected, the terminal voltage of X is larger.',
    st('12'), [st('1'), st('23'), st('123')], 'D',
    r'(1) 對：$I=\dfrac{\varepsilon}{R+r}$，$r$ 較小則 $I$ 較大。(2) 對：短路電流 $=\dfrac{\varepsilon}{r}$，與 $r$ 成反比。(3) 錯：沒有電流時端電壓等於電動勢，兩者相同。',
    r'(1) Correct: $I=\dfrac{\varepsilon}{R+r}$, a smaller $r$ gives a larger $I$. (2) Correct: short-circuit current $=\dfrac{\varepsilon}{r}$, inversely proportional to $r$. (3) Wrong: with no current the terminal voltage equals the e.m.f., which is the same for both.')

# MC-E17 難：所需電池數目
e, r, R, I = 1.5, 0.50, 4.0, 2.0
n = I * R / (e - I * r)
assert abs(n - 16) < 1e-9
assert abs(e * 6 - I * (R + r)) < 1e-9 and abs(1.5 * 4 - (I / 2 * R + I / 2 * 4 * r)) < 1e-9
mcn(3, TP,
    r'若干個相同的電池串聯，每個的電動勢為 1.5 V、內阻為 0.50 $\Omega$。要令流經一個 4.0 $\Omega$ 電阻器的電流恰好為 2.0 A，需要多少個電池？',
    r'A number of identical cells, each of e.m.f. 1.5 V and internal resistance 0.50 $\Omega$, are connected in series. How many cells are needed so that the current through a 4.0 $\Omega$ resistor is exactly 2.0 A?',
    16, [4, 6, 8], ('', 'int'),
    r'$n$ 個電池：$1.5n=2.0(4.0+0.50n)$，$1.5n=8.0+n$，$n=16$。4：方程中漏了乘電流 2.0 A（$1.5n=4.0+0.50n$）；6：誤以為電池組的內阻仍為 0.50 $\Omega$（$1.5n=2.0\times(4.0+0.50)$）；8：漏了把內阻乘以電流（$1.5n=8.0+0.50n$）。',
    r'With $n$ cells: $1.5n=2.0(4.0+0.50n)$, $1.5n=8.0+n$, $n=16$. 4: the current 2.0 A left out of the equation ($1.5n=4.0+0.50n$); 6: the internal resistance of the battery wrongly kept at 0.50 $\Omega$ ($1.5n=2.0\times(4.0+0.50)$); 8: internal resistance not multiplied by the current ($1.5n=8.0+0.50n$).')

# =====================================================================
# 電動勢 SQ 10：易 3、中 5、難 2
# =====================================================================
e, V, R = 1.60, 1.20, 4.0
I = V / R
r = (e - V) / I
sq(1, TP,
    r'在圖示的電路中，一個電池（電動勢 $\varepsilon$，內阻 $r$）經開關 S 接到一個 4.0 $\Omega$ 電阻器，理想伏特計接在電池的兩端。S 斷開時，伏特計讀數為 1.60 V；S 閉合時，讀數為 1.20 V。',
    r'In the circuit shown, a cell (e.m.f. $\varepsilon$, internal resistance $r$) is connected through switch S to a 4.0 $\Omega$ resistor. An ideal voltmeter is connected across the cell. With S open the voltmeter reads 1.60 V; with S closed it reads 1.20 V.',
    [P(1, 2, r'寫出 $\varepsilon$ 的值，並說明原因。', r'State the value of $\varepsilon$ and give a reason.',
       r'$\varepsilon=1.60$ V，因為 S 斷開時沒有電流，端電壓等於電動勢 (1)。', r'$\varepsilon=1.60$ V, because with S open there is no current, so the terminal voltage equals the e.m.f. (1).', '1'),
     P(2, 3, r'求 S 閉合時電路中的電流。', r'Find the current in the circuit when S is closed.',
       fm(r'$I=\dfrac{V}{R}=\dfrac{1.20}{4.0}$ (1M) $=<<i>>$ A (1A)', i=sf(I, 2)), fm(r'$I=\dfrac{V}{R}=\dfrac{1.20}{4.0}$ (1M) $=<<i>>$ A (1A)', i=sf(I, 2)), '1M+1A'),
     P(2, 3, r'求 $r$。', r'Find $r$.',
       fm(r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{1.60-1.20}{0.30}$ (1M) $=<<r>>\ \Omega$ (1A)', r=sf(r)), fm(r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{1.60-1.20}{0.30}$ (1M) $=<<r>>\ \Omega$ (1A)', r=sf(r)), '1M+1A')],
    **F2(loop([('R', O('4.0')), ('S', 'S')], [('cellr', r'$\varepsilon$, $r$', 'cell')], vm=[('cell', 'down')])))

n, e1, r1, R = 4, 1.5, 0.10, 5.6
E, Rr = n * e1, n * r1
I = E / (R + Rr)
sq(1, TP,
    r'一支電筒內有四個相同的電池串聯，每個電池的電動勢為 1.5 V、內阻為 0.10 $\Omega$。電筒燈泡的電阻為 5.6 $\Omega$。',
    r'A torch contains four identical cells in series, each of e.m.f. 1.5 V and internal resistance 0.10 $\Omega$. The resistance of the torch bulb is 5.6 $\Omega$.',
    [P(2, 3, r'求電池組的總電動勢和總內阻。', r'Find the total e.m.f. and total internal resistance of the battery.',
       r'$\varepsilon=4\times1.5=6.0$ V (1)；$r=4\times0.10=0.40\ \Omega$ (1)', r'$\varepsilon=4\times1.5=6.0$ V (1); $r=4\times0.10=0.40\ \Omega$ (1)', '1+1'),
     P(2, 3, r'求流經燈泡的電流。', r'Find the current through the bulb.',
       fm(r'$I=\dfrac{6.0}{5.6+0.40}$ (1M) $=<<i>>$ A (1A)', i=sf(I, 2)), fm(r'$I=\dfrac{6.0}{5.6+0.40}$ (1M) $=<<i>>$ A (1A)', i=sf(I, 2)), '1M+1A'),
     P(1, 2, r'求燈泡兩端的電壓。', r'Find the voltage across the bulb.',
       fm(r'$V=1.0\times5.6=<<v>>$ V (1A)', v=sf(I * R, 2)), fm(r'$V=1.0\times5.6=<<v>>$ V (1A)', v=sf(I * R, 2)), '1A')])

e, rn, ro, R = 3.0, 0.20, 2.2, 4.8
In, Io = e / (R + rn), e / (R + ro)
sq(1, TP,
    r'一支電筒用電動勢為 3.0 V 的電池，燈泡的電阻為 4.8 $\Omega$。新電池的內阻為 0.20 $\Omega$；用了一段長時間後，電池的內阻增至 2.2 $\Omega$，但電動勢大致不變。',
    r'A torch uses a battery of e.m.f. 3.0 V and its bulb has resistance 4.8 $\Omega$. A new battery has internal resistance 0.20 $\Omega$. After long use, the internal resistance rises to 2.2 $\Omega$ while the e.m.f. stays roughly the same.',
    [P(2, 3, r'求用新電池時流經燈泡的電流。', r'Find the current through the bulb with the new battery.',
       fm(r'$I=\dfrac{3.0}{4.8+0.20}$ (1M) $=<<i>>$ A (1A)', i=sf(In)), fm(r'$I=\dfrac{3.0}{4.8+0.20}$ (1M) $=<<i>>$ A (1A)', i=sf(In)), '1M+1A'),
     P(2, 3, r'求用舊電池時燈泡兩端的電壓。', r'Find the voltage across the bulb with the old battery.',
       fm(r'$I=\dfrac{3.0}{4.8+2.2}=<<i>>$ A (1M)；$V=<<i>>\times4.8=<<v>>$ V (1A)', i=sf(Io), v=sf(Io * R)),
       fm(r'$I=\dfrac{3.0}{4.8+2.2}=<<i>>$ A (1M); $V=<<i>>\times4.8=<<v>>$ V (1A)', i=sf(Io), v=sf(Io * R)), '1M+1A'),
     P(1, 2, r'解釋為何用舊電池時燈泡較暗。', r'Explain why the bulb is dimmer with the old battery.',
       r'內阻較大，電流較小，損失在內阻上的電壓較大，燈泡兩端的電壓較小，所以燈泡較暗 (1)。',
       r'The larger internal resistance gives a smaller current and larger lost volts, so the voltage across the bulb is smaller and it is dimmer (1).', '1')])

Ia, Va, Ib, Vb_ = 0.50, 5.5, 1.5, 4.5
r = (Va - Vb_) / (Ib - Ia)
e = Va + Ia * r
Vc = e - 2.5 * r
tblE4 = {
    'zh': table([('安培計讀數 / A', ['0.50', '1.5']), ('伏特計讀數 / V', ['5.5', '4.5'])], hw=3.0),
    'en': table([('ammeter reading / A', ['0.50', '1.5']), ('voltmeter reading / V', ['5.5', '4.5'])], hw=3.6),
}
sq(2, TP,
    r'在圖示的電路中，伏特計接在電池的兩端，安培計量度電路中的電流，兩者都是理想的。調校可變電阻器 R 至兩個不同數值，記錄得下表的讀數。',
    r'In the circuit shown, the voltmeter is connected across the battery and the ammeter measures the current in the circuit; both meters are ideal. The rheostat R is set to two different values and the readings are recorded in the table.',
    [P(2, 3, r'求電池的內阻 $r$。', r'Find the internal resistance $r$ of the battery.',
       fm(r'$5.5=\varepsilon-0.50r$，$4.5=\varepsilon-1.5r$ (1M)；相減得 $1.0=1.0r$，$r=<<r>>\ \Omega$ (1A)', r=sf(r, 2)),
       fm(r'$5.5=\varepsilon-0.50r$, $4.5=\varepsilon-1.5r$ (1M); subtracting, $1.0=1.0r$, $r=<<r>>\ \Omega$ (1A)', r=sf(r, 2)), '1M+1A',
       fig_zh=tblE4['zh'], fig_en=tblE4['en']),
     P(1, 2, r'求電池的電動勢 $\varepsilon$。', r'Find the e.m.f. $\varepsilon$ of the battery.',
       fm(r'$\varepsilon=5.5+0.50\times1.0=<<e>>$ V (1A)', e=sf(e, 2)), fm(r'$\varepsilon=5.5+0.50\times1.0=<<e>>$ V (1A)', e=sf(e, 2)), '1A'),
     P(1, 2, r'把 R 調至令安培計讀數為 2.5 A。預測伏特計的讀數。', r'R is adjusted so that the ammeter reads 2.5 A. Predict the voltmeter reading.',
       fm(r'$V=6.0-2.5\times1.0=<<v>>$ V (1A)', v=sf(Vc, 2)), fm(r'$V=6.0-2.5\times1.0=<<v>>$ V (1A)', v=sf(Vc, 2)), '1A'),
     P(1, 2, r'解釋為何電流愈大，伏特計讀數愈小。', r'Explain why the voltmeter reading is smaller when the current is larger.',
       r'電流愈大，內阻上損失的電壓 $Ir$ 愈大，端電壓 $V=\varepsilon-Ir$ 愈小 (1)。',
       r'A larger current gives larger lost volts $Ir$ across the internal resistance, so the terminal voltage $V=\varepsilon-Ir$ is smaller (1).', '1')],
    **F2(loop([('A', None, 'A'), ('w', 0.4), ('VR', 'R')], [('cellr', r'$\varepsilon$, $r$', 'cell')], vm=[('cell', 'down')])))

e, r1, R = 1.5, 0.60, 1.2
I = e / (R + r1 / 2)
I1 = e / (R + r1)
sq(2, TP,
    r'兩個相同的電池 X 和 Y 並聯，每個的電動勢為 1.5 V、內阻為 0.60 $\Omega$，接到一盞電阻為 1.2 $\Omega$ 的燈泡 L，如圖所示。',
    r'Two identical cells X and Y, each of e.m.f. 1.5 V and internal resistance 0.60 $\Omega$, are connected in parallel to a lamp L of resistance 1.2 $\Omega$, as shown.',
    [P(2, 3, r'寫出這個電池組合的等效電動勢和等效內阻。', r'Write down the equivalent e.m.f. and equivalent internal resistance of the combination.',
       r'電動勢 $=1.5$ V (1)；內阻 $=\dfrac{0.60}{2}=0.30\ \Omega$ (1)', r'e.m.f. $=1.5$ V (1); internal resistance $=\dfrac{0.60}{2}=0.30\ \Omega$ (1)', '1+1'),
     P(1, 2, r'求流經 L 的電流。', r'Find the current through L.',
       fm(r'$I=\dfrac{1.5}{1.2+0.30}=<<i>>$ A (1A)', i=sf(I, 2)), fm(r'$I=\dfrac{1.5}{1.2+0.30}=<<i>>$ A (1A)', i=sf(I, 2)), '1A'),
     P(1, 2, r'流經電池 X 的電流是多少？', r'What is the current through cell X?',
       r'兩個電池相同，各提供一半：0.50 A (1A)', r'The cells are identical and each supplies half: 0.50 A (1A)', '1A'),
     P(2, 3, r'若只用一個電池接 L，流經 L 的電流是多少？由此說明把電池並聯的好處。', r'If only one cell is connected to L, what is the current through L? Hence state an advantage of connecting the cells in parallel.',
       fm(r'$I=\dfrac{1.5}{1.2+0.60}=<<i>>$ A (1A)；並聯令內阻減小，燈泡得到較大的電流（每個電池的電流也較小，用得較久）(1)', i=sf(I1)),
       fm(r'$I=\dfrac{1.5}{1.2+0.60}=<<i>>$ A (1A); in parallel the internal resistance is smaller, so the lamp gets a larger current (and each cell supplies less current, lasting longer) (1)', i=sf(I1)), '1A+1')],
    **F2(loop([('L', 'L')], [('par', [[('B', 'X')], [('B', 'Y')]], 'cells')], H=2.2)))

e, r, R1 = 9.0, 0.50, 2.5
Rp = 2.0
Rt = R1 + Rp + r
I = e / Rt
Vt = e - I * r
Vp = I * Rp
I6 = Vp / 6.0
sq(2, TP,
    r'在圖示的電路中，電池的電動勢為 9.0 V，內阻為 0.50 $\Omega$。',
    r'In the circuit shown, the battery has e.m.f. 9.0 V and internal resistance 0.50 $\Omega$.',
    [P(1, 2, r'求電路的總電阻（包括內阻）。', r'Find the total resistance of the circuit (including the internal resistance).',
       r'$2.5+\dfrac{6.0\times3.0}{6.0+3.0}+0.50=5.0\ \Omega$ (1A)', r'$2.5+\dfrac{6.0\times3.0}{6.0+3.0}+0.50=5.0\ \Omega$ (1A)', '1A'),
     P(1, 2, r'求電池輸出的電流。', r'Find the current delivered by the battery.',
       fm(r'$I=\dfrac{9.0}{5.0}=<<i>>$ A (1A)', i=sf(I, 2)), fm(r'$I=\dfrac{9.0}{5.0}=<<i>>$ A (1A)', i=sf(I, 2)), '1A'),
     P(1, 2, r'求電池的端電壓。', r'Find the terminal voltage of the battery.',
       fm(r'$V=9.0-1.8\times0.50=<<v>>$ V (1A)', v=sf(Vt, 2)), fm(r'$V=9.0-1.8\times0.50=<<v>>$ V (1A)', v=sf(Vt, 2)), '1A'),
     P(2, 3, r'求流經 6.0 $\Omega$ 電阻器的電流。', r'Find the current through the 6.0 $\Omega$ resistor.',
       fm(r'並聯部分的電壓 $=1.8\times2.0=<<vp>>$ V (1M)；$I=\dfrac{<<vp>>}{6.0}=<<i>>$ A (1A)', vp=sf(Vp, 2), i=sf(I6, 2)),
       fm(r'Voltage across the parallel part $=1.8\times2.0=<<vp>>$ V (1M); $I=\dfrac{<<vp>>}{6.0}=<<i>>$ A (1A)', vp=sf(Vp, 2), i=sf(I6, 2)), '1M+1A')],
    **F2(loop([('R', O('2.5')), ('par', [[('R', O('6.0'))], [('R', O('3.0'))]], 'p')], [('cellr', r'9.0 V, 0.50 $\Omega$', 'cell')])))

e, r, RL = 12.0, 2.0, 6.0
I1 = e / (RL + r)
I2 = e / (RL / 2 + r)
sq(2, TP,
    r'在圖示的電路中，電池的電動勢為 12 V，內阻為 2.0 $\Omega$。燈泡 P 和 Q 相同，電阻都是 6.0 $\Omega$（假設不變）。開關 S 原本斷開。',
    r'In the circuit shown, the battery has e.m.f. 12 V and internal resistance 2.0 $\Omega$. Lamps P and Q are identical, each of resistance 6.0 $\Omega$ (assumed constant). Switch S is initially open.',
    [P(2, 3, r'求 S 斷開時電池的端電壓。', r'Find the terminal voltage of the battery when S is open.',
       fm(r'$I=\dfrac{12}{6.0+2.0}=<<i>>$ A (1M)；$V=<<i>>\times6.0=<<v>>$ V (1A)', i=sf(I1, 2), v=sf(I1 * RL, 2)),
       fm(r'$I=\dfrac{12}{6.0+2.0}=<<i>>$ A (1M); $V=<<i>>\times6.0=<<v>>$ V (1A)', i=sf(I1, 2), v=sf(I1 * RL, 2)), '1M+1A'),
     P(2, 3, r'把 S 閉合，求電池的端電壓。', r'S is closed. Find the terminal voltage of the battery.',
       fm(r'外電阻 $=3.0\ \Omega$，$I=\dfrac{12}{3.0+2.0}=<<i>>$ A (1M)；$V=<<i>>\times3.0=<<v>>$ V (1A)', i=sf(I2, 2), v=sf(I2 * 3.0, 2)),
       fm(r'External resistance $=3.0\ \Omega$, $I=\dfrac{12}{3.0+2.0}=<<i>>$ A (1M); $V=<<i>>\times3.0=<<v>>$ V (1A)', i=sf(I2, 2), v=sf(I2 * 3.0, 2)), '1M+1A'),
     P(2, 3, r'解釋為何閉合 S 後燈泡 P 變暗。', r'Explain why lamp P becomes dimmer after S is closed.',
       r'閉合 S 後外電阻減小，總電流增大 (1)，內阻上損失的電壓增大，端電壓（即 P 兩端的電壓）由 9.0 V 降至 7.2 V，所以 P 變暗 (1)。',
       r'Closing S reduces the external resistance and increases the total current (1). The lost volts increase, so the terminal voltage (the voltage across P) falls from 9.0 V to 7.2 V and P becomes dimmer (1).', '1+1')],
    **F2(loop([('par', [[('L', 'P')], [('S', 'S'), ('L', 'Q')]], 'p')], [('cellr', r'12 V, 2.0 $\Omega$', 'cell')])))

e1, r1, RL = 1.5, 0.50, 3.0
Ia = 4 * e1 / (RL + 4 * r1)
Ib = 2 * e1 / (RL + r1)
sq(2, TP,
    r'一名學生有四個相同的電池，每個的電動勢為 1.5 V、內阻為 0.50 $\Omega$。他要用這些電池供電給一個 3.0 $\Omega$ 的電阻器，並比較兩種接法。',
    r'A student has four identical cells, each of e.m.f. 1.5 V and internal resistance 0.50 $\Omega$. He wants to use them to supply a 3.0 $\Omega$ resistor and compares two arrangements.',
    [P(2, 3, r'接法 I：四個電池全部串聯。求流經電阻器的電流。', r'Arrangement I: all four cells in series. Find the current through the resistor.',
       fm(r'$\varepsilon=6.0$ V，$r=2.0\ \Omega$ (1M)；$I=\dfrac{6.0}{3.0+2.0}=<<i>>$ A (1A)', i=sf(Ia, 2)),
       fm(r'$\varepsilon=6.0$ V, $r=2.0\ \Omega$ (1M); $I=\dfrac{6.0}{3.0+2.0}=<<i>>$ A (1A)', i=sf(Ia, 2)), '1M+1A'),
     P(2, 3, r'接法 II：兩個電池串聯成一組，再把兩組並聯。求流經電阻器的電流。', r'Arrangement II: two cells in series form a set, and the two sets are connected in parallel. Find the current through the resistor.',
       fm(r'每組 3.0 V、1.0 $\Omega$；兩組並聯：$\varepsilon=3.0$ V，$r=0.50\ \Omega$ (1M)；$I=\dfrac{3.0}{3.0+0.50}=<<i>>$ A (1A)', i=sf(Ib)),
       fm(r'Each set: 3.0 V, 1.0 $\Omega$; two sets in parallel: $\varepsilon=3.0$ V, $r=0.50\ \Omega$ (1M); $I=\dfrac{3.0}{3.0+0.50}=<<i>>$ A (1A)', i=sf(Ib)), '1M+1A'),
     P(1, 2, r'哪種接法令電阻器得到較大的電流？', r'Which arrangement gives a larger current through the resistor?',
       r'接法 I (1)', r'Arrangement I (1)', '1')])

e, r, Rh, Im = 12.0, 0.030, 2.4, 120.0
I0 = e / (Rh + r)
V0 = I0 * Rh
V1 = (e - Im * r) / (1 + r / Rh)
sq(3, TP,
    r'一個汽車電池的電動勢為 12.0 V，內阻為 0.030 $\Omega$。車頭燈的總電阻為 2.4 $\Omega$（假設不變）。起動馬達與車頭燈並聯，起動時馬達從電池取得 120 A 的電流。',
    r'A car battery has e.m.f. 12.0 V and internal resistance 0.030 $\Omega$. The total resistance of the headlights is 2.4 $\Omega$ (assumed constant). The starter motor is connected in parallel with the headlights and draws 120 A from the battery when the engine is being started.',
    [P(2, 3, r'只開車頭燈時，求電池的端電壓。', r'Find the terminal voltage of the battery when only the headlights are on.',
       fm(r'$I=\dfrac{12.0}{2.4+0.030}=<<i>>$ A (1M)；$V=<<i>>\times2.4=<<v>>$ V (1A)', i=sf(I0), v=sf(V0)),
       fm(r'$I=\dfrac{12.0}{2.4+0.030}=<<i>>$ A (1M); $V=<<i>>\times2.4=<<v>>$ V (1A)', i=sf(I0), v=sf(V0)), '1M+1A'),
     P(3, 5, r'車頭燈開着時起動馬達。求此時電池的端電壓 $V$。', r'The starter motor is switched on while the headlights are on. Find the terminal voltage $V$ of the battery at this moment.',
       fm(r'總電流 $=120+\dfrac{V}{2.4}$ (1M)；$V=12.0-0.030\left(120+\dfrac{V}{2.4}\right)$ (1M)；$1.0125V=8.4$，$V=<<v>>$ V (1A)', v=sf(V1)),
       fm(r'Total current $=120+\dfrac{V}{2.4}$ (1M); $V=12.0-0.030\left(120+\dfrac{V}{2.4}\right)$ (1M); $1.0125V=8.4$, $V=<<v>>$ V (1A)', v=sf(V1)), '2M+1A'),
     P(1, 2, r'由此解釋起動汽車時車頭燈為何變暗。', r'Hence explain why the headlights dim when the engine is being started.',
       r'馬達的大電流令內阻上損失的電壓大增，端電壓（車頭燈兩端的電壓）下降，所以車頭燈變暗 (1)。',
       r'The large motor current greatly increases the lost volts in the internal resistance, so the terminal voltage (the voltage across the headlights) falls and they dim (1).', '1')])
assert abs(1.0125 * V1 - 8.4) < 1e-9

e, V1, R1, V2 = 6.0, 4.8, 4.0, 4.0
I1 = V1 / R1
r = (e - V1) / I1
I2 = (e - V2) / r
Rx = V2 / I2
Rp = R1 * Rx / (R1 + Rx)
I3 = e / (Rp + r)
V3 = I3 * Rp
assert abs(r - 1.0) < 1e-9 and abs(Rx - 2.0) < 1e-9
sq(3, TP,
    r'在圖示的電路中，理想伏特計接在電池的兩端。只閉合 S$_1$ 時，讀數為 4.8 V；只閉合 S$_2$ 時，讀數為 4.0 V；兩個開關都斷開時，讀數為 6.0 V。',
    r'In the circuit shown, an ideal voltmeter is connected across the battery. With only S$_1$ closed, the reading is 4.8 V; with only S$_2$ closed, the reading is 4.0 V; with both switches open, the reading is 6.0 V.',
    [P(2, 3, r'求電池的內阻 $r$。', r'Find the internal resistance $r$ of the battery.',
       r'$\varepsilon=6.0$ V；只閉合 S$_1$：$I=\dfrac{4.8}{4.0}=1.2$ A (1M)；$r=\dfrac{6.0-4.8}{1.2}=1.0\ \Omega$ (1A)',
       r'$\varepsilon=6.0$ V; with only S$_1$ closed: $I=\dfrac{4.8}{4.0}=1.2$ A (1M); $r=\dfrac{6.0-4.8}{1.2}=1.0\ \Omega$ (1A)', '1M+1A'),
     P(2, 3, r'求 $R_x$。', r'Find $R_x$.',
       r'$I=\dfrac{6.0-4.0}{1.0}=2.0$ A (1M)；$R_x=\dfrac{4.0}{2.0}=2.0\ \Omega$ (1A)', r'$I=\dfrac{6.0-4.0}{1.0}=2.0$ A (1M); $R_x=\dfrac{4.0}{2.0}=2.0\ \Omega$ (1A)', '1M+1A'),
     P(2, 3, r'把 S$_1$ 和 S$_2$ 同時閉合，求伏特計的讀數。', r'Both S$_1$ and S$_2$ are closed. Find the voltmeter reading.',
       fm(r'外電阻 $=\dfrac{4.0\times2.0}{4.0+2.0}=<<rp>>\ \Omega$ (1M)；$V=\dfrac{<<rp>>}{<<rp>>+1.0}\times6.0=<<v>>$ V (1A)', rp=sf(Rp), v=sf(V3)),
       fm(r'External resistance $=\dfrac{4.0\times2.0}{4.0+2.0}=<<rp>>\ \Omega$ (1M); $V=\dfrac{<<rp>>}{<<rp>>+1.0}\times6.0=<<v>>$ V (1A)', rp=sf(Rp), v=sf(V3)), '1M+1A')],
    **F2(loop([('par', [[('S', r'S$_1$'), ('R', O('4.0'))], [('S', r'S$_2$'), ('R', r'$R_x$')]], 'p')],
              [('cellr', r'$\varepsilon$, $r$', 'cell')], vm=[('cell', 'down')])))

# =====================================================================
# 電動勢 S 7：易 2、中 4、難 1
# =====================================================================
s(1, TP, 2, 3,
  r'一個電動勢為 6.0 V、內阻為 0.40 $\Omega$ 的電池輸出 1.5 A 的電流。求電池的端電壓。',
  r'A battery of e.m.f. 6.0 V and internal resistance 0.40 $\Omega$ delivers a current of 1.5 A. Find the terminal voltage of the battery.',
  fm(r'$V=\varepsilon-Ir=6.0-1.5\times0.40$ (1M) $=<<v>>$ V (1A)', v=sf(6.0 - 1.5 * 0.40, 2)),
  fm(r'$V=\varepsilon-Ir=6.0-1.5\times0.40$ (1M) $=<<v>>$ V (1A)', v=sf(6.0 - 1.5 * 0.40, 2)))

s(1, TP, 2, 3,
  r'一個電動勢為 12.0 V 的電池輸出 3.0 A 的電流時，端電壓為 11.4 V。求電池的內阻。',
  r'When a battery of e.m.f. 12.0 V delivers a current of 3.0 A, its terminal voltage is 11.4 V. Find the internal resistance of the battery.',
  fm(r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{12.0-11.4}{3.0}$ (1M) $=<<r>>\ \Omega$ (1A)', r=sf(0.6 / 3.0, 2)),
  fm(r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{12.0-11.4}{3.0}$ (1M) $=<<r>>\ \Omega$ (1A)', r=sf(0.6 / 3.0, 2)))

e, r, R = 1.5, 0.30, 1.2
I = e / (R + r)
s(2, TP, 3, 4,
  r'一個電動勢為 1.5 V、內阻為 0.30 $\Omega$ 的電池接到一個 1.2 $\Omega$ 電阻器。求電路中的電流及電阻器兩端的電壓。',
  r'A cell of e.m.f. 1.5 V and internal resistance 0.30 $\Omega$ is connected to a 1.2 $\Omega$ resistor. Find the current in the circuit and the voltage across the resistor.',
  fm(r'$I=\dfrac{1.5}{1.2+0.30}$ (1M) $=<<i>>$ A (1A)；$V=<<i>>\times1.2=<<v>>$ V (1A)', i=sf(I, 2), v=sf(I * R, 2)),
  fm(r'$I=\dfrac{1.5}{1.2+0.30}$ (1M) $=<<i>>$ A (1A); $V=<<i>>\times1.2=<<v>>$ V (1A)', i=sf(I, 2), v=sf(I * R, 2)))

n, e1, r1, R = 6, 2.0, 0.15, 9.1
I = n * e1 / (R + n * r1)
s(2, TP, 3, 4,
  r'六個相同的電池串聯，每個的電動勢為 2.0 V、內阻為 0.15 $\Omega$。這個電池組接到一個 9.1 $\Omega$ 電阻器。求流經電阻器的電流。',
  r'Six identical cells, each of e.m.f. 2.0 V and internal resistance 0.15 $\Omega$, are connected in series. The battery is connected to a 9.1 $\Omega$ resistor. Find the current through the resistor.',
  fm(r'$\varepsilon=12$ V，$r=0.90\ \Omega$ (1M)；$I=\dfrac{12}{9.1+0.90}$ (1M) $=<<i>>$ A (1A)', i=sf(I, 2)),
  fm(r'$\varepsilon=12$ V, $r=0.90\ \Omega$ (1M); $I=\dfrac{12}{9.1+0.90}$ (1M) $=<<i>>$ A (1A)', i=sf(I, 2)))

e, r, V = 9.0, 1.5, 7.5
I = (e - V) / r
s(2, TP, 2, 3,
  r'一個電動勢為 9.0 V、內阻為 1.5 $\Omega$ 的電池接到一個電阻器 R，端電壓為 7.5 V。求 R 的電阻。',
  r'A battery of e.m.f. 9.0 V and internal resistance 1.5 $\Omega$ is connected to a resistor R. The terminal voltage is 7.5 V. Find the resistance of R.',
  fm(r'$I=\dfrac{9.0-7.5}{1.5}=<<i>>$ A (1M)；$R=\dfrac{7.5}{<<i>>}=<<r>>\ \Omega$ (1A)', i=sf(I, 2), r=sf(V / I, 2)),
  fm(r'$I=\dfrac{9.0-7.5}{1.5}=<<i>>$ A (1M); $R=\dfrac{7.5}{<<i>>}=<<r>>\ \Omega$ (1A)', i=sf(I, 2), r=sf(V / I, 2)))

I1, R1, I2, R2 = 0.50, 5.0, 0.30, 9.0
r = (I2 * R2 - I1 * R1) / (I1 - I2)
e = I1 * (R1 + r)
assert abs(r - 1.0) < 1e-9 and abs(e - 3.0) < 1e-9
s(2, TP, 3, 5,
  r'一個電池接到一個 5.0 $\Omega$ 電阻器時，電流為 0.50 A；接到一個 9.0 $\Omega$ 電阻器時，電流為 0.30 A。求電池的電動勢和內阻。',
  r'When a battery is connected to a 5.0 $\Omega$ resistor, the current is 0.50 A; when connected to a 9.0 $\Omega$ resistor, the current is 0.30 A. Find the e.m.f. and internal resistance of the battery.',
  r'$\varepsilon=0.50(5.0+r)=0.30(9.0+r)$ (1M)；$0.20r=0.20$，$r=1.0\ \Omega$ (1A)；$\varepsilon=0.50\times6.0=3.0$ V (1A)',
  r'$\varepsilon=0.50(5.0+r)=0.30(9.0+r)$ (1M); $0.20r=0.20$, $r=1.0\ \Omega$ (1A); $\varepsilon=0.50\times6.0=3.0$ V (1A)')

e, Isc, R = 3.0, 15.0, 0.80
r = e / Isc
I = e / (R + r)
s(3, TP, 3, 4,
  r'一個電池沒有接上負載時，兩端電壓為 3.0 V；把它短路時，電流為 15 A。若把它接到一個 0.80 $\Omega$ 電阻器，端電壓是多少？',
  r'With no load connected, the voltage across a battery is 3.0 V. When it is short-circuited, the current is 15 A. If it is connected to a 0.80 $\Omega$ resistor, what is the terminal voltage?',
  fm(r'$\varepsilon=3.0$ V，$r=\dfrac{3.0}{15}=0.20\ \Omega$ (1M)；$I=\dfrac{3.0}{0.80+0.20}=3.0$ A (1M)；$V=3.0\times0.80=<<v>>$ V (1A)', v=sf(I * R, 2)),
  fm(r'$\varepsilon=3.0$ V, $r=\dfrac{3.0}{15}=0.20\ \Omega$ (1M); $I=\dfrac{3.0}{0.80+0.20}=3.0$ A (1M); $V=3.0\times0.80=<<v>>$ V (1A)', v=sf(I * R, 2)))

# =====================================================================
# 斷路與短路（fault）MC 16：易 5、中 8、難 3
# =====================================================================
TP = 'fault'


def f_xyz(cell='6.0 V', vm=(), amm=False, cellr=None, labs=('X', 'Y', 'Z')):
    top = ([('A', None, 'A'), ('w', 0.3)] if amm else []) + [('L', labs[0]), ('w', 0.3),
                                                           ('par', [[('L', labs[1])], [('L', labs[2])]], 'p')]
    bot = [('cellr', cellr, 'cell')] if cellr else [('B', cell, 'cell')]
    return loop(top, bot, vm=vm)


SAME = r'假設燈泡的電阻不變。'
SAME_E = r'Assume that the resistances of the lamps are constant.'

# MC-F1 易（改：X 與 Y 串聯後與 Z 並聯，避免與 D3-b3 同一電路重複）
mct(1, TP,
    r'圖示三個相同的燈泡 X、Y 和 Z 接到一個內阻可略去不計的電池：X 和 Y 串聯後與 Z 並聯。若 Y 的燈絲燒斷，X 和 Z 的亮度會怎樣改變？' + SAME,
    r'The figure shows three identical lamps X, Y and Z connected to a battery of negligible internal resistance: X and Y are in series, and this combination is in parallel with Z. If the filament of Y breaks, how will the brightness of X and Z change? ' + SAME_E,
    ('X 熄滅，Z 亮度不變', 'X goes out, Z unchanged'),
    [('X 熄滅，Z 變亮', 'X goes out, Z brighter'), ('X 和 Z 都變暗', 'X and Z both dimmer'),
     ('X 和 Z 都熄滅', 'X and Z both go out')], 'A',
    r'Y 斷路後，X 和 Y 所在的支路沒有電流，所以 X 熄滅。Z 直接接在電池兩端，兩端電壓仍等於電池電壓，流經 Z 的電流不變，所以 Z 亮度不變。B：誤以為原本流經 X 的電流轉到 Z；C：誤以為總電阻增大會令所有燈泡變暗；D：Z 的支路仍然完整，仍有電流。',
    r'With Y open, there is no current in the branch containing X and Y, so X goes out. Z is connected directly across the battery, so the voltage across it is still the battery voltage and its current is unchanged: Z is unchanged in brightness. B: wrongly thinks the current that flowed through X is diverted to Z; C: wrongly thinks a larger total resistance makes every lamp dimmer; D: the branch of Z is still complete and carries current.',
    **F2(loop([('par', [[('L', 'X'), ('w', 0.3), ('L', 'Y')], [('L', 'Z')]], 'p')], [('B', '6.0 V')])))

# MC-F2 易
mct(1, TP,
    r'兩盞相同的燈泡並聯，接到一個內阻可略去不計的電池。若其中一盞燈泡的燈絲燒斷，另一盞燈泡的亮度及流經電池的電流會怎樣改變？',
    r'Two identical lamps are connected in parallel to a battery of negligible internal resistance. If the filament of one lamp breaks, how will the brightness of the other lamp and the current through the battery change?',
    ('亮度不變，電流減半', 'brightness unchanged, current halved'),
    [('變亮，電流不變', 'brighter, current unchanged'), ('變暗，電流減半', 'dimmer, current halved'),
     ('亮度不變，電流不變', 'brightness unchanged, current unchanged')], 'A',
    r'並聯支路兩端的電壓等於電池電壓，不受另一支路影響，所以亮度不變。總電流只剩一條支路的電流，即減半。',
    r'The voltage across each parallel branch equals the battery voltage and is not affected by the other branch, so the brightness is unchanged. The total current is now that of one branch only, i.e. halved.')

# MC-F3 易
mct(1, TP,
    r'三盞相同的燈泡 P、Q 和 R 串聯，接到一個內阻可略去不計的電池。一條電阻可略去不計的導線被意外接在 Q 的兩端，如圖所示。下列哪項描述正確？' + SAME,
    r'Three identical lamps P, Q and R are connected in series to a battery of negligible internal resistance. A wire of negligible resistance is accidentally connected across Q, as shown. Which of the following is correct? ' + SAME_E,
    ('Q 熄滅，P 和 R 變亮', 'Q goes out; P and R become brighter'),
    [('三盞燈泡都熄滅', 'All three lamps go out'), ('Q 熄滅，P 和 R 的亮度不變', 'Q goes out; P and R are unchanged'),
     ('Q 變亮，P 和 R 變暗', 'Q becomes brighter; P and R become dimmer')], 'C',
    r'導線把 Q 短路，電流經導線繞過 Q，Q 熄滅。總電阻由 $3R$ 減至 $2R$，電流增大，P 和 R 各分得一半電壓（原本三分之一），所以變亮。',
    r'The wire short-circuits Q: the current bypasses Q through the wire and Q goes out. The total resistance falls from $3R$ to $2R$, the current increases, and P and R each get half of the voltage instead of one third, so they become brighter.',
    **F2(loop([('L', 'P'), ('L', 'Q'), ('L', 'R')], [('B', '6.0 V')], vm=[('Q', 'up', 'wire')])))

# MC-F4 易
mct(1, TP,
    r'在圖示的電路中，三盞相同的燈泡 X、Y 和 Z 與一個安培計串聯，接到一個 4.5 V 電池（內阻可略去不計），理想伏特計接在 Y 的兩端。若 Y 的燈絲燒斷，安培計和伏特計的讀數是多少？',
    r'In the circuit shown, three identical lamps X, Y and Z are connected in series with an ammeter to a 4.5 V battery (negligible internal resistance). An ideal voltmeter is connected across Y. If the filament of Y breaks, what are the readings of the ammeter and the voltmeter?',
    ('安培計：0；伏特計：4.5 V', 'ammeter: 0; voltmeter: 4.5 V'),
    [('安培計：0；伏特計：0', 'ammeter: 0; voltmeter: 0'), ('安培計：讀數不變；伏特計：0', 'ammeter: unchanged; voltmeter: 0'),
     ('安培計：0；伏特計：1.5 V', 'ammeter: 0; voltmeter: 1.5 V')], 'D',
    r'Y 斷路後，電路沒有電流，安培計讀數為零，X 和 Z 兩端都沒有電壓。理想伏特計經 X、Z 和安培計接到電池兩端，所以讀數等於電池電壓 4.5 V。A：誤以為沒有電流便沒有讀數；B：串聯電路一處斷開，安培計便沒有電流；C：1.5 V 是正常時 Y 兩端的電壓。',
    r'With Y open there is no current, so the ammeter reads zero and there is no voltage across X or Z. The ideal voltmeter is connected to the battery through X, Z and the ammeter, so it reads the battery voltage, 4.5 V. A: wrongly thinks no current means no reading; B: a break anywhere in a series circuit stops the current through the ammeter; C: 1.5 V is the normal voltage across Y.',
    **F2(loop([('A', None, 'A'), ('w', 0.3), ('L', 'X'), ('w', 0.3), ('L', 'Y'), ('w', 0.3), ('L', 'Z')], [('B', '4.5 V')], vm=[('Y', 'up')])))

# MC-F5 易
mct(1, TP,
    r'三盞燈泡並聯，接到一個電池。若一條粗導線被意外接在其中一盞燈泡的兩端，會出現甚麼情況？',
    r'Three lamps are connected in parallel to a battery. If a thick wire is accidentally connected across one of the lamps, what will happen?',
    ('所有燈泡都熄滅，流經電池的電流很大', 'All the lamps go out and a very large current flows through the battery.'),
    [('只有該燈泡熄滅，其他燈泡亮度不變', 'Only that lamp goes out; the others are unchanged.'),
     ('只有該燈泡熄滅，其他燈泡變亮', 'Only that lamp goes out; the others become brighter.'),
     ('所有燈泡都熄滅，電路中沒有電流', 'All the lamps go out and there is no current in the circuit.')], 'B',
    r'導線與所有並聯支路並聯，等於把電池短路。所有燈泡兩端的電壓變為零而熄滅，電池只受內阻限制，輸出很大的電流，可能發熱甚至損壞。',
    r'The wire is in parallel with every branch, so it short-circuits the battery. The voltage across every lamp becomes zero and all go out. The current is limited only by the internal resistance, so a very large current flows and the battery may overheat or be damaged.')

# MC-F6 中：Z 被短路
mct(2, TP,
    r'圖示三個相同的燈泡 X、Y 和 Z 接到一個內阻可略去不計的電池。若一條導線被接在 Z 的兩端，X 和 Y 會怎樣？' + SAME,
    r'The figure shows three identical lamps X, Y and Z connected to a battery of negligible internal resistance. If a wire is connected across Z, what will happen to X and Y? ' + SAME_E,
    ('X 變亮，Y 熄滅', 'X brighter, Y goes out'),
    [('X 變亮，Y 變亮', 'X brighter, Y brighter'), ('X 變暗，Y 熄滅', 'X dimmer, Y goes out'),
     ('X 不變，Y 熄滅', 'X unchanged, Y goes out')], 'A',
    r'導線接在 Z 兩端，也同時接在與 Z 並聯的 Y 兩端，所以 Y 和 Z 都被短路而熄滅。電路只餘 X，X 兩端的電壓由 $\dfrac{2}{3}$ 增至全部電池電壓，X 變亮。B：誤以為只有 Z 被短路。',
    r'The wire across Z is also across Y (which is in parallel with Z), so both Y and Z are short-circuited and go out. Only X remains; its voltage rises from $\dfrac{2}{3}$ of the battery voltage to the full voltage, so X becomes brighter. B: wrongly assumes only Z is shorted.',
    **F2(f_xyz('4.5 V')))

# MC-F7 中：由伏特計讀數判斷故障
mct(2, TP,
    r'在圖示的電路中，開關 S 閉合後，相同的燈泡 L$_1$ 和 L$_2$ 都不亮。用理想伏特計量度，L$_1$ 兩端的讀數為 0，L$_2$ 兩端的讀數為 6.0 V。電池的電動勢為 6.0 V（內阻可略去不計）。故障最可能是甚麼？',
    r'In the circuit shown, after switch S is closed, neither of the identical lamps L$_1$ and L$_2$ lights up. With an ideal voltmeter, the reading across L$_1$ is 0 and the reading across L$_2$ is 6.0 V. The battery has e.m.f. 6.0 V (negligible internal resistance). What is the most likely fault?',
    ('L$_2$ 斷路', 'L$_2$ is open-circuited'),
    [('L$_1$ 斷路', 'L$_1$ is open-circuited'), ('L$_1$ 短路', 'L$_1$ is short-circuited'),
     ('L$_2$ 短路', 'L$_2$ is short-circuited')], 'B',
    r'沒有電流，所以 L$_1$ 兩端電壓為零；斷開之處兩端便有整個電池的電壓，所以 L$_2$ 斷路。若 L$_1$ 短路，L$_2$ 仍會發亮；若 L$_2$ 短路，L$_1$ 會發亮且 L$_2$ 兩端讀數為零。',
    r'There is no current, so the voltage across L$_1$ is zero; the full battery voltage appears across the break, so L$_2$ is open. If L$_1$ were shorted, L$_2$ would still light; if L$_2$ were shorted, L$_1$ would light and the reading across L$_2$ would be zero.',
    **F2(loop([('S', 'S'), ('w', 0.3), ('L', r'L$_1$'), ('w', 0.3), ('L', r'L$_2$')], [('B', '6.0 V')])))

# MC-F8 中：有內阻時一盞燈燒斷
mct(2, TP,
    r'兩盞相同的燈泡 P 和 Q 並聯，接到一個內阻不可略去的電池。若 Q 的燈絲燒斷，P 的亮度會怎樣改變？下列哪項描述及原因正確？',
    r'Two identical lamps P and Q are connected in parallel to a battery whose internal resistance is not negligible. If the filament of Q breaks, how will the brightness of P change? Which of the following descriptions and reasons is correct?',
    ('變亮，因為電池的端電壓增大', 'P becomes brighter because the terminal voltage of the battery increases.'),
    [('不變，因為並聯支路兩端的電壓相同', 'P is unchanged because parallel branches have the same voltage.'),
     ('變暗，因為總電流減小', 'P becomes dimmer because the total current decreases.'),
     ('變亮，因為流經 P 的電流等於原來的總電流', 'P becomes brighter because the current through P equals the original total current.')], 'A',
    r'Q 斷路後外電阻增大，總電流減小，內阻上損失的電壓 $Ir$ 減小，端電壓（即 P 兩端的電壓）增大，所以 P 變亮。B 只在內阻為零時才成立；D：總電流已經減小，P 的電流雖增大但小於原來的總電流。',
    r'With Q open the external resistance increases, the total current decreases and the lost volts $Ir$ decrease, so the terminal voltage (the voltage across P) increases and P becomes brighter. B holds only for zero internal resistance; D: the total current has decreased; P’s current increases but is less than the original total.')

# MC-F9 中：R3 斷路後安培計讀數
V, R = 12.0, 6.0
I0 = V / (R + R / 2)
I1 = V / (2 * R)
mcn(2, TP,
    r'在圖示的電路中，R$_1$、R$_2$ 和 R$_3$ 都是 6.0 $\Omega$，電池的電動勢為 12 V（內阻可略去不計）。若 R$_3$ 斷路，安培計的讀數是多少？',
    r'In the circuit shown, R$_1$, R$_2$ and R$_3$ are each 6.0 $\Omega$. The battery has e.m.f. 12 V (negligible internal resistance). If R$_3$ becomes open-circuited, what is the ammeter reading?',
    I1, [I0, V / R, I0 / 2], 'A',
    fm(r'R$_3$ 斷路後，R$_1$ 與 R$_2$ 串聯，總電阻 $=12\ \Omega$，$I=\dfrac{12}{12}=<<i>>$ A。1.33 A 是故障前的讀數；2.00 A：只計 R$_1$；0.667 A 是故障前流經 R$_2$ 的電流。', i=sf(I1)),
    fm(r'With R$_3$ open, R$_1$ and R$_2$ are in series, total resistance $=12\ \Omega$, $I=\dfrac{12}{12}=<<i>>$ A. 1.33 A is the reading before the fault; 2.00 A: R$_1$ only; 0.667 A is the current through R$_2$ before the fault.', i=sf(I1)),
    **F2(loop([('A', None, 'A'), ('w', 0.3), ('R', r'R$_1$'), ('w', 0.2), ('par', [[('R', r'R$_2$')], [('R', r'R$_3$')]], 'p')], [('B', '12 V')])))

# MC-F10 中：Z 燒斷後伏特計讀數
V = 12.0
v0, v1 = V / 3, V / 2
mct(2, TP,
    r'在圖示的電路中，X、Y 和 Z 是三個相同的燈泡，電池的電動勢為 12 V（內阻可略去不計），理想伏特計接在 Y 和 Z 的並聯組合兩端。若 Z 的燈絲燒斷，伏特計的讀數如何改變？' + SAME,
    r'In the circuit shown, X, Y and Z are three identical lamps. The battery has e.m.f. 12 V (negligible internal resistance). An ideal voltmeter is connected across the parallel combination of Y and Z. If the filament of Z breaks, how does the voltmeter reading change? ' + SAME_E,
    ('由 %s V 增至 %s V' % (sf(v0, 2), sf(v1, 2)), 'increases from %s V to %s V' % (sf(v0, 2), sf(v1, 2))),
    [('由 %s V 減至 0' % sf(v0, 2), 'decreases from %s V to 0' % sf(v0, 2)),
     ('由 %s V 增至 12 V' % sf(v0, 2), 'increases from %s V to 12 V' % sf(v0, 2)),
     ('保持 %s V 不變' % sf(v0, 2), 'remains at %s V' % sf(v0, 2))], 'C',
    r'故障前：Y、Z 並聯電阻 $=\dfrac{R}{2}$，佔總電阻 $1.5R$ 的 $\dfrac{1}{3}$，讀數 $=4.0$ V。Z 斷路後：X 與 Y 串聯，各分一半，讀數 $=6.0$ V。A：Y 仍有電流，讀數不為零；B：只有 Y 也斷路時讀數才等於 12 V；D：並聯部分的電阻已改變。',
    r'Before: Y and Z in parallel give $\dfrac{R}{2}$, which is $\dfrac{1}{3}$ of the total $1.5R$, so the reading $=4.0$ V. After Z breaks: X and Y in series share equally, reading $=6.0$ V. A: Y still carries current, so the reading is not zero; B: 12 V would be read only if Y were also open; D: the resistance of the parallel part has changed.',
    **F2(f_xyz('12 V', vm=[('p', 'up')])))

# MC-F11 中：串聯燈泡其中一盞短路
mct(2, TP,
    r'三盞相同的燈泡串聯，接到一個內阻可略去不計的電池。其中一盞燈泡被短路。下列哪些陳述正確？' + SAME + r'\par (1) 電路中的電流增大。\par (2) 其餘每盞燈泡兩端的電壓由電池電壓的 $\dfrac{1}{3}$ 增至 $\dfrac{1}{2}$。\par (3) 流經被短路燈泡的電流增大。',
    r'Three identical lamps are connected in series to a battery of negligible internal resistance. One of the lamps is short-circuited. Which of the following statements are correct? ' + SAME_E + r'\par (1) The current in the circuit increases.\par (2) The voltage across each of the other lamps rises from $\dfrac{1}{3}$ to $\dfrac{1}{2}$ of the battery voltage.\par (3) The current through the short-circuited lamp increases.',
    st('12'), [st('1'), st('23'), st('123')], 'A',
    r'(1) 對：總電阻由 $3R$ 減至 $2R$。(2) 對：兩盞燈泡平分電池電壓。(3) 錯：電流經電阻可略去的短路路徑通過，被短路的燈泡兩端電壓為零，沒有電流。',
    r'(1) Correct: total resistance falls from $3R$ to $2R$. (2) Correct: the two lamps share the battery voltage equally. (3) Wrong: the current passes through the short-circuit path of negligible resistance; the shorted lamp has zero voltage and no current.')

# MC-F12 中：(A∥B) 串聯 (C∥D)，A 燒斷
mct(2, TP,
    r'圖示四盞相同的燈泡 A、B、C 和 D 接到一個內阻可略去不計的電池。若 A 的燈絲燒斷，B 和 C 的亮度會怎樣改變？' + SAME,
    r'The figure shows four identical lamps A, B, C and D connected to a battery of negligible internal resistance. If the filament of A breaks, how will the brightness of B and C change? ' + SAME_E,
    ('B 變亮，C 變暗', 'B brighter, C dimmer'),
    [('B 變亮，C 不變', 'B brighter, C unchanged'), ('B 不變，C 變暗', 'B unchanged, C dimmer'),
     ('B 變暗，C 變亮', 'B dimmer, C brighter')], 'A',
    r'原本兩組並聯各為 $\dfrac{R}{2}$，各分一半電壓。A 斷路後，左組變為 $R$，右組仍為 $\dfrac{R}{2}$：B 分得 $\dfrac{2}{3}$ 電壓（變亮），C、D 只分得 $\dfrac{1}{3}$（變暗）。',
    r'Originally each parallel pair is $\dfrac{R}{2}$ and takes half the voltage. With A open, the left group becomes $R$ while the right stays $\dfrac{R}{2}$: B gets $\dfrac{2}{3}$ of the voltage (brighter) and C, D get only $\dfrac{1}{3}$ (dimmer).',
    **F2(loop([('par', [[('L', 'A')], [('L', 'B')]], 'p1'), ('w', 0.3), ('par', [[('L', 'C')], [('L', 'D')]], 'p2')], [('B', '6.0 V')])))

# MC-F13 中：有內阻，一支路斷路後伏特計讀數
e, r, R = 6.0, 1.0, 4.0
v0 = e * (R / 2) / (R / 2 + r)
v1 = e * R / (R + r)
mcn(2, TP,
    r'在圖示的電路中，電池的電動勢為 6.0 V，內阻為 1.0 $\Omega$，兩個電阻器都是 4.0 $\Omega$，理想伏特計接在電池的兩端。若其中一個電阻器斷路，伏特計的讀數變為多少？',
    r'In the circuit shown, the battery has e.m.f. 6.0 V and internal resistance 1.0 $\Omega$. Both resistors are 4.0 $\Omega$ and an ideal voltmeter is connected across the battery. If one of the resistors becomes open-circuited, what will the voltmeter reading become?',
    v1, [v0, e, v0 / 2], ('V', 2),
    fm(r'故障前外電阻 $=2.0\ \Omega$，$V=\dfrac{2.0}{3.0}\times6.0=<<a>>$ V。故障後外電阻 $=4.0\ \Omega$，$V=\dfrac{4.0}{5.0}\times6.0=<<b>>$ V。4.0 V：誤以為讀數不變；6.0 V：忽略內阻；2.0 V：誤以為電流減半，讀數也減半。', a=sf(v0, 2), b=sf(v1, 2)),
    fm(r'Before: external resistance $=2.0\ \Omega$, $V=\dfrac{2.0}{3.0}\times6.0=<<a>>$ V. After: external resistance $=4.0\ \Omega$, $V=\dfrac{4.0}{5.0}\times6.0=<<b>>$ V. 4.0 V: reading assumed unchanged; 6.0 V: internal resistance ignored; 2.0 V: reading assumed to halve with the current.', a=sf(v0, 2), b=sf(v1, 2)),
    **F2(loop([('par', [[('R', O('4.0'))], [('R', O('4.0'))]], 'p')], [('cellr', r'6.0 V, 1.0 $\Omega$', 'cell')], vm=[('cell', 'down')])))

# MC-F14 難：由現象推斷故障
mct(3, TP,
    r'圖示三個相同的燈泡 X、Y 和 Z 接到一個內阻可略去不計的電池。閉合電路後，發現 X 和 Y 亮度相同，Z 不亮。下列哪一項最可能是故障的原因？',
    r'The figure shows three identical lamps X, Y and Z connected to a battery of negligible internal resistance. When the circuit is switched on, X and Y are found to be equally bright while Z does not light. Which of the following is most likely to be the fault?',
    ('Z 斷路', 'Z is open-circuited'),
    [('Z 短路', 'Z is short-circuited'), ('Y 短路', 'Y is short-circuited'), ('X 短路', 'X is short-circuited')], 'C',
    r'Z 斷路時，X 與 Y 串聯，電流相同，亮度相同，Z 不亮，符合觀察。Z 或 Y 短路時，Y 和 Z 都會熄滅，只有 X 亮；X 短路時 X 不亮。',
    r'If Z is open, X and Y are in series with the same current, so they are equally bright and Z is off, as observed. If Z or Y were shorted, both Y and Z would go out and only X would light; if X were shorted, X would not light.',
    **F2(f_xyz('6.0 V')))

# MC-F15 難：短路後功率比
V, R = 12.0, 8.0
I0 = V / (1.5 * R)
I1 = V / R
ratio = (I1 / I0) ** 2
mcn(3, TP,
    r'圖示三個相同的燈泡 X、Y 和 Z，每個電阻為 8.0 $\Omega$，接到一個 12 V 電池（內阻可略去不計）。若一條導線被接在 Z 的兩端，X 的功率變為原來的多少倍？' + SAME,
    r'The figure shows three identical lamps X, Y and Z, each of resistance 8.0 $\Omega$, connected to a 12 V battery (negligible internal resistance). If a wire is connected across Z, by what factor does the power of X change? ' + SAME_E,
    ratio, [I1 / I0, I1 ** 2 * R, 1 / ratio], ('', 3),
    fm(r'故障前：總電阻 $=8.0+4.0=12\ \Omega$，$I_X=1.0$ A，$P=I^2R=8.0$ W。Y、Z 被短路後：$I_X=\dfrac{12}{8.0}=1.5$ A，$P=18$ W。倍數 $=\dfrac{18}{8.0}=<<k>>$。1.50：只考慮電流的倍數；18.0：誤把短路後的功率 18 W 當作倍數；0.444：倍數倒轉（$\dfrac{8.0}{18}$）。', k=sf(ratio)),
    fm(r'Before: total resistance $=8.0+4.0=12\ \Omega$, $I_X=1.0$ A, $P=I^2R=8.0$ W. With Y and Z shorted: $I_X=\dfrac{12}{8.0}=1.5$ A, $P=18$ W. Factor $=\dfrac{18}{8.0}=<<k>>$. 1.50: ratio of currents only; 18.0: the new power 18 W taken as the factor; 0.444: ratio inverted ($\dfrac{8.0}{18}$).', k=sf(ratio)),
    **F2(f_xyz('12 V')))

# MC-F16 難：有內阻，Y 燒斷
mct(3, TP,
    r'圖示三個相同的燈泡 X、Y 和 Z 接到一個內阻不可略去的電池。若 Y 的燈絲燒斷，下列哪些陳述正確？' + SAME + r'\par (1) X 變暗。\par (2) Z 變亮。\par (3) 電池的端電壓增大。',
    r'The figure shows three identical lamps X, Y and Z connected to a battery whose internal resistance is not negligible. If the filament of Y breaks, which of the following statements are correct? ' + SAME_E + r'\par (1) X becomes dimmer.\par (2) Z becomes brighter.\par (3) The terminal voltage of the battery increases.',
    st('123'), [st('12'), st('13'), st('3')], 'D',
    r'外電阻增大，總電流減小，X 變暗 (1)；內阻上損失的電壓減小，端電壓增大 (3)。Z 兩端電壓 $=$ 端電壓 $-$ X 兩端電壓，端電壓增大而 X 兩端電壓減小，所以 Z 兩端電壓增大，Z 變亮 (2)。',
    r'The external resistance increases and the total current decreases, so X becomes dimmer (1). The lost volts decrease, so the terminal voltage increases (3). Voltage across Z $=$ terminal voltage $-$ voltage across X; the first increases and the second decreases, so the voltage across Z increases and Z becomes brighter (2).',
    **F2(f_xyz(cellr=r'$\varepsilon$, $r$')))

# =====================================================================
# 斷路與短路 SQ 10：易 3、中 5、難 2
# =====================================================================
V, R = 9.0, 18.0
sq(1, TP,
    r'在圖示的電路中，三盞相同的燈泡 X、Y 和 Z 並聯，接到一個 9.0 V 電池（內阻可略去不計）。每盞燈泡的電阻為 18 $\Omega$（假設不變）。',
    r'In the circuit shown, three identical lamps X, Y and Z are connected in parallel to a 9.0 V battery (negligible internal resistance). Each lamp has resistance 18 $\Omega$ (assumed constant).',
    [P(2, 3, r'求安培計的讀數。', r'Find the ammeter reading.',
       r'每盞 $I=\dfrac{9.0}{18}=0.50$ A (1M)；讀數 $=3\times0.50=1.5$ A (1A)', r'Each lamp: $I=\dfrac{9.0}{18}=0.50$ A (1M); reading $=3\times0.50=1.5$ A (1A)', '1M+1A'),
     P(1, 2, r'若 Z 的燈絲燒斷，安培計的讀數變為多少？', r'If the filament of Z breaks, what will the ammeter reading become?',
       r'$2\times0.50=1.0$ A (1A)', r'$2\times0.50=1.0$ A (1A)', '1A'),
     P(2, 3, r'Z 燒斷後，X 的亮度有否改變？試加以解釋。', r'After Z breaks, does the brightness of X change? Explain.',
       r'不變 (1)。X 兩端的電壓仍等於電池電壓 9.0 V，流經 X 的電流不變 (1)。', r'No (1). The voltage across X is still the battery voltage, 9.0 V, so the current through X is unchanged (1).', '1+1')],
    **F2(loop([('A', None, 'A'), ('w', 0.3), ('par', [[('L', 'X')], [('L', 'Y')], [('L', 'Z')]], 'p', 1.1)], [('B', '9.0 V')], H=2.6)))

sq(1, TP,
    r'在圖示的電路中，兩盞相同的燈泡 L$_1$ 和 L$_2$ 串聯，接到一個 3.0 V 電池（內阻可略去不計）。理想伏特計 V$_1$ 和 V$_2$ 分別接在 L$_1$ 和 L$_2$ 的兩端。',
    r'In the circuit shown, two identical lamps L$_1$ and L$_2$ are connected in series to a 3.0 V battery (negligible internal resistance). Ideal voltmeters V$_1$ and V$_2$ are connected across L$_1$ and L$_2$ respectively.',
    [P(1, 2, r'兩盞燈泡正常發亮時，V$_1$ 和 V$_2$ 的讀數是多少？', r'What are the readings of V$_1$ and V$_2$ when both lamps light normally?',
       r'兩者都是 1.5 V (1A)', r'Both are 1.5 V (1A)', '1A'),
     P(2, 3, r'若 L$_1$ 的燈絲燒斷，V$_1$ 和 V$_2$ 的讀數是多少？', r'If the filament of L$_1$ breaks, what are the readings of V$_1$ and V$_2$?',
       r'V$_1$ $=3.0$ V (1)；V$_2$ $=0$ (1)', r'V$_1$ $=3.0$ V (1); V$_2$ $=0$ (1)', '1+1'),
     P(2, 3, r'若 L$_1$ 被短路（L$_1$ 沒有燒斷），V$_1$ 和 V$_2$ 的讀數是多少？L$_2$ 的亮度會怎樣？', r'If L$_1$ is short-circuited instead (L$_1$ not broken), what are the readings of V$_1$ and V$_2$? What happens to the brightness of L$_2$?',
       r'V$_1$ $=0$，V$_2$ $=3.0$ V (1)；L$_2$ 變亮 (1)', r'V$_1$ $=0$, V$_2$ $=3.0$ V (1); L$_2$ becomes brighter (1)', '1+1')],
    **F2(loop([('L', r'L$_1$'), ('w', 0.6), ('L', r'L$_2$')], [('B', '3.0 V')], vm=[(r'L$_1$', 'up', r'V$_1$'), (r'L$_2$', 'up', r'V$_2$')])))

N, V = 20, 12.0
v1 = V / (N - 1)
sq(1, TP,
    r'一串裝飾燈由 20 盞相同的小燈泡串聯而成，接到一個 12 V 電源（內阻可略去不計）。' + SAME,
    r'A string of decorative lights consists of 20 identical small lamps connected in series to a 12 V supply (negligible internal resistance). ' + SAME_E,
    [P(1, 2, r'解釋為何其中一盞燈泡的燈絲燒斷時，所有燈泡都會熄滅。', r'Explain why all the lamps go out when the filament of one lamp breaks.',
       r'串聯電路只有一條電流路徑，一處斷路便沒有電流流過任何燈泡 (1)。', r'A series circuit has only one current path; a break anywhere stops the current through every lamp (1).', '1'),
     P(2, 3, r'有些裝飾燈泡在燈絲燒斷時會自動變成短路。若有一盞這樣的燈泡燒斷，求其餘每盞燈泡兩端的電壓。', r'Some decorative lamps become short circuits automatically when their filaments break. If one such lamp breaks, find the voltage across each of the remaining lamps.',
       fm(r'餘下 19 盞平分 12 V (1M)：$\dfrac{12}{19}=<<v>>$ V (1A)', v=sf(v1)), fm(r'The remaining 19 lamps share 12 V (1M): $\dfrac{12}{19}=<<v>>$ V (1A)', v=sf(v1)), '1M+1A'),
     P(2, 3, r'其餘燈泡的亮度會怎樣？若再有多盞燈泡這樣燒斷，可能會出現甚麼問題？', r'What happens to the brightness of the remaining lamps? What problem may arise if more lamps break in this way?',
       r'其餘燈泡變亮 (1)。燒斷的燈泡愈多，其餘每盞的電壓和電流愈大，可能過熱而更快燒斷 (1)。',
       r'The remaining lamps become brighter (1). The more lamps break, the larger the voltage and current in each remaining lamp, which may overheat and burn out sooner (1).', '1+1')])

V, R = 12.0, 8.0
Ix = V / (1.5 * R)
I2 = V / (2 * R)
sq(2, TP,
    r'在圖示的電路中，X、Y 和 Z 是三盞相同的燈泡，每盞的電阻為 8.0 $\Omega$（假設不變），電池的電動勢為 12 V（內阻可略去不計）。',
    r'In the circuit shown, X, Y and Z are three identical lamps, each of resistance 8.0 $\Omega$ (assumed constant). The battery has e.m.f. 12 V (negligible internal resistance).',
    [P(2, 3, r'求流經 X 和 Y 的電流。', r'Find the currents through X and Y.',
       fm(r'總電阻 $=8.0+4.0=12\ \Omega$，$I_X=\dfrac{12}{12}=<<a>>$ A (1)；$I_Y=\dfrac{<<a>>}{2}=<<b>>$ A (1)', a=sf(Ix, 2), b=sf(Ix / 2, 2)),
       fm(r'Total resistance $=8.0+4.0=12\ \Omega$, $I_X=\dfrac{12}{12}=<<a>>$ A (1); $I_Y=\dfrac{<<a>>}{2}=<<b>>$ A (1)', a=sf(Ix, 2), b=sf(Ix / 2, 2)), '1+1'),
     P(2, 3, r'若 Y 的燈絲燒斷，求流經 X 和 Z 的電流。', r'If the filament of Y breaks, find the currents through X and Z.',
       fm(r'X 與 Z 串聯，總電阻 $=16\ \Omega$ (1M)；$I_X=I_Z=\dfrac{12}{16}=<<i>>$ A (1A)', i=sf(I2, 2)),
       fm(r'X and Z in series, total resistance $=16\ \Omega$ (1M); $I_X=I_Z=\dfrac{12}{16}=<<i>>$ A (1A)', i=sf(I2, 2)), '1M+1A'),
     P(2, 3, r'由此描述 Y 燒斷後 X 和 Z 亮度的改變。', r'Hence describe how the brightness of X and Z changes after Y breaks.',
       r'X 的電流由 1.0 A 減至 0.75 A，變暗 (1)；Z 的電流由 0.50 A 增至 0.75 A，變亮 (1)。',
       r'The current in X falls from 1.0 A to 0.75 A, so X is dimmer (1); the current in Z rises from 0.50 A to 0.75 A, so Z is brighter (1).', '1+1')],
    **F2(f_xyz('12 V')))

e, r, R = 6.0, 2.0, 8.0
I0 = e / (R / 2 + r)
I1 = e / (R + r)
sq(2, TP,
    r'在圖示的電路中，兩盞相同的燈泡 P 和 Q 並聯，接到一個電動勢為 6.0 V、內阻為 2.0 $\Omega$ 的電池。每盞燈泡的電阻為 8.0 $\Omega$（假設不變）。',
    r'In the circuit shown, two identical lamps P and Q are connected in parallel to a battery of e.m.f. 6.0 V and internal resistance 2.0 $\Omega$. Each lamp has resistance 8.0 $\Omega$ (assumed constant).',
    [P(2, 3, r'求電池的端電壓。', r'Find the terminal voltage of the battery.',
       fm(r'外電阻 $=4.0\ \Omega$，$I=\dfrac{6.0}{4.0+2.0}=<<i>>$ A (1M)；$V=<<i>>\times4.0=<<v>>$ V (1A)', i=sf(I0, 2), v=sf(I0 * 4.0, 2)),
       fm(r'External resistance $=4.0\ \Omega$, $I=\dfrac{6.0}{4.0+2.0}=<<i>>$ A (1M); $V=<<i>>\times4.0=<<v>>$ V (1A)', i=sf(I0, 2), v=sf(I0 * 4.0, 2)), '1M+1A'),
     P(2, 3, r'若 Q 的燈絲燒斷，求電池的端電壓。', r'If the filament of Q breaks, find the terminal voltage of the battery.',
       fm(r'$I=\dfrac{6.0}{8.0+2.0}=<<i>>$ A (1M)；$V=<<i>>\times8.0=<<v>>$ V (1A)', i=sf(I1, 2), v=sf(I1 * R, 2)),
       fm(r'$I=\dfrac{6.0}{8.0+2.0}=<<i>>$ A (1M); $V=<<i>>\times8.0=<<v>>$ V (1A)', i=sf(I1, 2), v=sf(I1 * R, 2)), '1M+1A'),
     P(1, 2, r'Q 燒斷後，P 變亮了。試解釋。', r'After Q breaks, P becomes brighter. Explain.',
       r'總電流減小，內阻上損失的電壓減小，P 兩端的電壓（端電壓）由 4.0 V 增至 4.8 V (1)。',
       r'The total current decreases, so the lost volts decrease and the voltage across P (the terminal voltage) rises from 4.0 V to 4.8 V (1).', '1')],
    **F2(loop([('par', [[('L', 'P')], [('L', 'Q')]], 'p')], [('cellr', r'6.0 V, 2.0 $\Omega$', 'cell')])))

V = 4.5
tblF6 = {
    'zh': table([('伏特計接在', ['A', 'B', 'C']), ('讀數 / V', ['0', '4.5', '0'])], hw=2.4, cw=1.1),
    'en': table([('voltmeter across', ['A', 'B', 'C']), ('reading / V', ['0', '4.5', '0'])], hw=2.8, cw=1.1),
}
sq(2, TP,
    r'在圖示的電路中，三盞相同的燈泡 A、B 和 C 串聯，接到一個 4.5 V 電池（內阻可略去不計）。閉合開關 S 後，三盞燈泡都不亮。一名學生用理想伏特計逐一量度每盞燈泡兩端的電壓，結果見下表。',
    r'In the circuit shown, three identical lamps A, B and C are connected in series to a 4.5 V battery (negligible internal resistance). When switch S is closed, none of the lamps lights. A student measures the voltage across each lamp in turn with an ideal voltmeter. The results are shown in the table.',
    [P(2, 3, r'指出故障所在，並加以解釋。', r'Identify the fault and explain.',
       r'B 斷路 (1)。沒有電流，A、C 兩端沒有電壓；斷開處（B）兩端有整個電池的電壓 4.5 V (1)。',
       r'B is open-circuited (1). There is no current, so there is no voltage across A and C; the full battery voltage of 4.5 V appears across the break at B (1).', '1+1',
       fig_zh=tblF6['zh'], fig_en=tblF6['en']),
     P(2, 3, r'若故障改為 B 被短路，預測伏特計接在 A、B、C 兩端的讀數。', r'If the fault were instead that B is short-circuited, predict the readings across A, B and C.',
       r'A：2.25 V，C：2.25 V (1)；B：0 (1)', r'A: 2.25 V, C: 2.25 V (1); B: 0 (1)', '1+1'),
     P(1, 2, r'在 (b) 的情況下，A 的亮度與正常時比較有何不同？', r'In the situation of (b), how does the brightness of A compare with normal?',
       r'較亮，因為 A 兩端的電壓由 1.5 V 增至 2.25 V (1)。', r'Brighter, because the voltage across A rises from 1.5 V to 2.25 V (1).', '1')],
    **F2(loop([('S', 'S'), ('w', 0.3), ('L', 'A'), ('L', 'B'), ('L', 'C')], [('B', '4.5 V')])))

V, R1, R2, R3 = 12.0, 2.0, 3.0, 6.0
Rp = R2 * R3 / (R2 + R3)
I = V / (R1 + Rp)
I3 = I * Rp / R3
Ib = V / (R1 + R3)
Ic1, Ic2 = V / Rp, V / R3
sq(2, TP,
    r'在圖示的電路中，$R_1=2.0\ \Omega$、$R_2=3.0\ \Omega$、$R_3=6.0\ \Omega$，電池的電動勢為 12 V（內阻可略去不計），安培計是理想的。',
    r'In the circuit shown, $R_1=2.0\ \Omega$, $R_2=3.0\ \Omega$ and $R_3=6.0\ \Omega$. The battery has e.m.f. 12 V (negligible internal resistance) and the ammeters are ideal.',
    [P(2, 3, r'求 A$_1$ 和 A$_2$ 的讀數。', r'Find the readings of A$_1$ and A$_2$.',
       fm(r'並聯 $=2.0\ \Omega$，總電阻 $=4.0\ \Omega$，A$_1$ $=<<a>>$ A (1)；並聯部分電壓 $=6.0$ V，A$_2$ $=\dfrac{6.0}{6.0}=<<b>>$ A (1)', a=sf(I, 2), b=sf(I3, 2)),
       fm(r'Parallel $=2.0\ \Omega$, total $=4.0\ \Omega$, A$_1$ $=<<a>>$ A (1); voltage across parallel part $=6.0$ V, A$_2$ $=\dfrac{6.0}{6.0}=<<b>>$ A (1)', a=sf(I, 2), b=sf(I3, 2)), '1+1'),
     P(2, 3, r'若 R$_2$ 斷路，A$_1$ 和 A$_2$ 的讀數變為多少？', r'If R$_2$ becomes open-circuited, what will the readings of A$_1$ and A$_2$ become?',
       fm(r'R$_1$ 與 R$_3$ 串聯，總電阻 $=8.0\ \Omega$ (1M)；兩者都是 $\dfrac{12}{8.0}=<<i>>$ A (1A)', i=sf(Ib, 2)),
       fm(r'R$_1$ and R$_3$ in series, total $=8.0\ \Omega$ (1M); both read $\dfrac{12}{8.0}=<<i>>$ A (1A)', i=sf(Ib, 2)), '1M+1A'),
     P(2, 3, r'若改為 R$_1$ 被一條導線短路（R$_2$ 正常），A$_1$ 和 A$_2$ 的讀數變為多少？', r'If instead R$_1$ is short-circuited by a wire (R$_2$ normal), what will the readings of A$_1$ and A$_2$ become?',
       fm(r'並聯部分兩端為 12 V：A$_1$ $=\dfrac{12}{2.0}=<<a>>$ A (1)；A$_2$ $=\dfrac{12}{6.0}=<<b>>$ A (1)', a=sf(Ic1, 2), b=sf(Ic2, 2)),
       fm(r'The parallel part now has 12 V: A$_1$ $=\dfrac{12}{2.0}=<<a>>$ A (1); A$_2$ $=\dfrac{12}{6.0}=<<b>>$ A (1)', a=sf(Ic1, 2), b=sf(Ic2, 2)), '1+1')],
    **F2(loop([('A1', None, 'A1'), ('w', 0.3), ('R', r'R$_1$'), ('w', 0.2), ('par', [[('R', r'R$_2$')], [('A2', None, 'A2'), ('w', 0.3), ('R', r'R$_3$')]], 'p')], [('B', '12 V')])))

e, r, R = 9.0, 0.45, 8.55
sq(2, TP,
    r'一個電動勢為 9.0 V、內阻為 0.45 $\Omega$ 的電池用來點亮一盞電阻為 8.55 $\Omega$ 的燈泡。一名學生不小心用一條電阻可略去不計的導線把電池的兩極直接接通。',
    r'A battery of e.m.f. 9.0 V and internal resistance 0.45 $\Omega$ is used to light a lamp of resistance 8.55 $\Omega$. A student accidentally connects the two terminals of the battery directly with a wire of negligible resistance.',
    [P(1, 2, r'求正常時流經燈泡的電流。', r'Find the current through the lamp under normal conditions.',
       fm(r'$I=\dfrac{9.0}{8.55+0.45}=<<i>>$ A (1A)', i=sf(e / (R + r), 2)), fm(r'$I=\dfrac{9.0}{8.55+0.45}=<<i>>$ A (1A)', i=sf(e / (R + r), 2)), '1A'),
     P(2, 3, r'求短路時流經導線的電流，以及此時燈泡兩端的電壓。', r'Find the current in the wire during the short circuit, and the voltage across the lamp at that time.',
       fm(r'$I=\dfrac{9.0}{0.45}=<<i>>$ A (1)；燈泡兩端電壓為 0（燈泡熄滅）(1)', i=sf(e / r, 2)),
       fm(r'$I=\dfrac{9.0}{0.45}=<<i>>$ A (1); the voltage across the lamp is 0 (the lamp goes out) (1)', i=sf(e / r, 2)), '1+1'),
     P(1, 2, r'為何短路是危險的？', r'Why is a short circuit dangerous?',
       r'短路電流很大，電池和導線會迅速發熱，可能損壞電池甚至引致火警 (1)。', r'The short-circuit current is very large, so the battery and wire heat up quickly, which may damage the battery or even cause a fire (1).', '1')])

V, R = 6.0, 4.0
sq(3, TP,
    r'在圖示的電路中，四盞相同的燈泡 A、B、C 和 D，每盞的電阻為 4.0 $\Omega$（假設不變），接到一個 6.0 V 電池（內阻可略去不計）。',
    r'In the circuit shown, four identical lamps A, B, C and D, each of resistance 4.0 $\Omega$ (assumed constant), are connected to a 6.0 V battery (negligible internal resistance).',
    [P(2, 3, r'求正常時流經每盞燈泡的電流。', r'Find the current through each lamp under normal conditions.',
       r'總電阻 $=2.0+2.0=4.0\ \Omega$，總電流 $=1.5$ A (1M)；每盞 $0.75$ A (1A)', r'Total resistance $=2.0+2.0=4.0\ \Omega$, total current $=1.5$ A (1M); each lamp $0.75$ A (1A)', '1M+1A'),
     P(2, 3, r'若 A 的燈絲燒斷，求流經 B 和 C 的電流。', r'If the filament of A breaks, find the currents through B and C.',
       r'總電阻 $=4.0+2.0=6.0\ \Omega$，$I=1.0$ A (1M)；$I_B=1.0$ A，$I_C=0.50$ A (1A)', r'Total resistance $=4.0+2.0=6.0\ \Omega$, $I=1.0$ A (1M); $I_B=1.0$ A, $I_C=0.50$ A (1A)', '1M+1A'),
     P(2, 3, r'若改為一條導線接在 A 的兩端（A 沒有燒斷），求流經 B 和 C 的電流。', r'If instead a wire is connected across A (A not broken), find the currents through B and C.',
       r'導線同時把 A 和 B 短路，$I_B=0$ (1)；總電阻 $=2.0\ \Omega$，總電流 $=3.0$ A，$I_C=1.5$ A (1)',
       r'The wire short-circuits both A and B, so $I_B=0$ (1); total resistance $=2.0\ \Omega$, total current $=3.0$ A, $I_C=1.5$ A (1)', '1+1')],
    **F2(loop([('par', [[('L', 'A')], [('L', 'B')]], 'p1'), ('w', 0.3), ('par', [[('L', 'C')], [('L', 'D')]], 'p2')], [('B', '6.0 V')])))

e, R, I = 6.0, 3.0, 1.0
r = e / I - 1.5 * R
I2 = e / (2 * R + r)
assert abs(r - 1.5) < 1e-9 and abs(I2 - 0.8) < 1e-9
sq(3, TP,
    r'在圖示的電路中，X、Y 和 Z 是三盞相同的燈泡，每盞的電阻為 3.0 $\Omega$（假設不變）。電池的電動勢為 6.0 V，內阻 $r$ 未知。安培計（理想）的讀數為 1.0 A。',
    r'In the circuit shown, X, Y and Z are three identical lamps, each of resistance 3.0 $\Omega$ (assumed constant). The battery has e.m.f. 6.0 V and unknown internal resistance $r$. The (ideal) ammeter reads 1.0 A.',
    [P(2, 3, r'求 $r$。', r'Find $r$.',
       r'外電阻 $=3.0+1.5=4.5\ \Omega$ (1M)；$6.0=1.0(4.5+r)$，$r=1.5\ \Omega$ (1A)', r'External resistance $=3.0+1.5=4.5\ \Omega$ (1M); $6.0=1.0(4.5+r)$, $r=1.5\ \Omega$ (1A)', '1M+1A'),
     P(2, 3, r'若 Y 的燈絲燒斷，求安培計的讀數及 Z 兩端的電壓。', r'If the filament of Y breaks, find the ammeter reading and the voltage across Z.',
       fm(r'$I=\dfrac{6.0}{3.0+3.0+1.5}=<<i>>$ A (1)；$V_Z=<<i>>\times3.0=<<v>>$ V (1)', i=sf(I2, 2), v=sf(I2 * R, 2)),
       fm(r'$I=\dfrac{6.0}{3.0+3.0+1.5}=<<i>>$ A (1); $V_Z=<<i>>\times3.0=<<v>>$ V (1)', i=sf(I2, 2), v=sf(I2 * R, 2)), '1+1'),
     P(1, 2, r'Y 燒斷後，Z 變亮還是變暗？試以數據支持。', r'After Y breaks, does Z become brighter or dimmer? Support your answer with figures.',
       r'變亮：Z 兩端電壓由 $1.0\times1.5=1.5$ V 增至 2.4 V (1)。', r'Brighter: the voltage across Z rises from $1.0\times1.5=1.5$ V to 2.4 V (1).', '1')],
    **F2(f_xyz(amm=True, cellr=r'6.0 V, $r$')))

# =====================================================================
# 斷路與短路 S 6：易 2、中 3、難 1
# =====================================================================
s(1, TP, 2, 3,
  r'三盞相同的燈泡串聯，接到一個 9.0 V 電池（內阻可略去不計），每盞燈泡的電阻為 3.0 $\Omega$。若其中一盞燈泡被短路，求電路中的電流。' + SAME,
  r'Three identical lamps, each of resistance 3.0 $\Omega$, are connected in series to a 9.0 V battery (negligible internal resistance). If one lamp is short-circuited, find the current in the circuit. ' + SAME_E,
  r'總電阻 $=2\times3.0=6.0\ \Omega$ (1M)；$I=\dfrac{9.0}{6.0}=1.5$ A (1A)', r'Total resistance $=2\times3.0=6.0\ \Omega$ (1M); $I=\dfrac{9.0}{6.0}=1.5$ A (1A)')

s(1, TP, 2, 3,
  r'兩個 10 $\Omega$ 電阻器並聯，接到一個 5.0 V 電池（內阻可略去不計）。若其中一個電阻器斷路，流經電池的電流變為多少？',
  r'Two 10 $\Omega$ resistors are connected in parallel to a 5.0 V battery (negligible internal resistance). If one of the resistors becomes open-circuited, what will the current through the battery become?',
  r'只餘一個 10 $\Omega$ 電阻器 (1M)；$I=\dfrac{5.0}{10}=0.50$ A (1A)', r'Only one 10 $\Omega$ resistor remains (1M); $I=\dfrac{5.0}{10}=0.50$ A (1A)')

V, R = 12.0, 9.0
vx0 = V * R / (1.5 * R)
vx1 = V / 2
s(2, TP, 3, 4,
  r'燈泡 X 與兩盞並聯的燈泡 Y、Z 串聯，接到一個 12 V 電池（內阻可略去不計）。三盞燈泡相同，每盞的電阻為 9.0 $\Omega$。求 Z 斷路前後 X 兩端的電壓。' + SAME,
  r'Lamp X is connected in series with lamps Y and Z, which are in parallel, to a 12 V battery (negligible internal resistance). The three lamps are identical, each of resistance 9.0 $\Omega$. Find the voltage across X before and after Z becomes open-circuited. ' + SAME_E,
  fm(r'之前：並聯部分 $=4.5\ \Omega$，$V_X=\dfrac{9.0}{9.0+4.5}\times12$ (1M) $=<<a>>$ V (1A)；之後：X 與 Y 平分，$V_X=<<b>>$ V (1A)', a=sf(vx0, 2), b=sf(vx1, 2)),
  fm(r'Before: parallel part $=4.5\ \Omega$, $V_X=\dfrac{9.0}{9.0+4.5}\times12$ (1M) $=<<a>>$ V (1A); after: X and Y share equally, $V_X=<<b>>$ V (1A)', a=sf(vx0, 2), b=sf(vx1, 2)))

e, r, R = 3.0, 0.50, 3.0
V1 = e * (R / 2) / (R / 2 + r)
s(2, TP, 3, 4,
  r'三盞相同的燈泡並聯，接到一個電動勢為 3.0 V、內阻為 0.50 $\Omega$ 的電池，每盞燈泡的電阻為 3.0 $\Omega$。若其中一盞燈泡的燈絲燒斷，求電池的端電壓。' + SAME,
  r'Three identical lamps, each of resistance 3.0 $\Omega$, are connected in parallel to a battery of e.m.f. 3.0 V and internal resistance 0.50 $\Omega$. If the filament of one lamp breaks, find the terminal voltage of the battery. ' + SAME_E,
  fm(r'外電阻 $=1.5\ \Omega$ (1M)；$I=\dfrac{3.0}{1.5+0.50}=1.5$ A (1M)；$V=1.5\times1.5=<<v>>$ V (1A)', v=sf(V1)),
  fm(r'External resistance $=1.5\ \Omega$ (1M); $I=\dfrac{3.0}{1.5+0.50}=1.5$ A (1M); $V=1.5\times1.5=<<v>>$ V (1A)', v=sf(V1)))

s(2, TP, 2, 3,
  r'一個 2.0 $\Omega$ 電阻器與一個 4.0 $\Omega$ 電阻器串聯，接到一個 12 V 電池（內阻可略去不計）。一條電阻可略去不計的導線被意外接在 2.0 $\Omega$ 電阻器的兩端。求此時電路中的電流及 4.0 $\Omega$ 電阻器兩端的電壓。',
  r'A 2.0 $\Omega$ resistor and a 4.0 $\Omega$ resistor are connected in series to a 12 V battery (negligible internal resistance). A wire of negligible resistance is accidentally connected across the 2.0 $\Omega$ resistor. Find the current in the circuit and the voltage across the 4.0 $\Omega$ resistor.',
  r'$I=\dfrac{12}{4.0}=3.0$ A (1A)；4.0 $\Omega$ 兩端 $=12$ V (1A)', r'$I=\dfrac{12}{4.0}=3.0$ A (1A); across 4.0 $\Omega$ $=12$ V (1A)')

e, r, R = 6.0, 1.0, 6.0
I0 = e / (2 * R + r)
I1 = e / (R + r)
s(3, TP, 3, 4,
  r'兩盞相同的燈泡串聯，接到一個電動勢為 6.0 V、內阻為 1.0 $\Omega$ 的電池，每盞燈泡的電阻為 6.0 $\Omega$。若其中一盞燈泡被短路，求另一盞燈泡兩端的電壓，並與短路前比較。' + SAME,
  r'Two identical lamps, each of resistance 6.0 $\Omega$, are connected in series to a battery of e.m.f. 6.0 V and internal resistance 1.0 $\Omega$. If one lamp is short-circuited, find the voltage across the other lamp and compare it with that before the short circuit. ' + SAME_E,
  fm(r'之後：$I=\dfrac{6.0}{6.0+1.0}=<<i>>$ A (1M)，$V=<<i>>\times6.0=<<v>>$ V (1A)；之前：$I=\dfrac{6.0}{13}$ A，$V=<<v0>>$ V，所以電壓增大 (1A)', i=sf(I1), v=sf(I1 * R), v0=sf(I0 * R)),
  fm(r'After: $I=\dfrac{6.0}{6.0+1.0}=<<i>>$ A (1M), $V=<<i>>\times6.0=<<v>>$ V (1A); before: $I=\dfrac{6.0}{13}$ A, $V=<<v0>>$ V, so the voltage increases (1A)', i=sf(I1), v=sf(I1 * R), v0=sf(I0 * R)))


# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
                    for o in q[k]:
                        assert 'e+' not in o and not __import__('re').search(r'\d\.\d{5,}', o), o
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], m)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    alloc = {'divider': {'MC': 17, 'SQ': 10, 'S': 7}, 'emf': {'MC': 17, 'SQ': 10, 'S': 7}, 'fault': {'MC': 16, 'SQ': 10, 'S': 6}}
    for tp, a in alloc.items():
        for k, n in a.items():
            got = sum(1 for q in Q if q['topic'] == tp and q['kind'] == k)
            assert got == n, (tp, k, got, n)
    assert len(Q) == 100
    dd = [sum(1 for q in Q if q['diff'] == i) for i in (1, 2, 3)]
    assert 25 <= dd[0] <= 35 and 45 <= dd[1] <= 55 and 15 <= dd[2] <= 25, dd
    sqfig = sum(1 for q in Q if q['kind'] == 'SQ' and (any(k in q for k in ('fig', 'fig_zh')) or any('fig' in p or 'fig_zh' in p for p in q['parts'])))
    return dd, sqfig


_DD = _selfcheck()

if __name__ == '__main__':
    print('diff', _DD, 'answers', {L: sum(1 for q in Q if q.get('answer') == L) for L in 'ABCD'},
          'figs', sum(1 for q in Q if any(k in q for k in ('fig', 'fig_zh')) or any('fig' in p or 'fig_zh' in p for p in q.get('parts', []))))
