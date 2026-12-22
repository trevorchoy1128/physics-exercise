# A1 新題 批次 A1-b7：綜合題及難題（固定點與定標、兩支溫度計互換、溫度計的設計）
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {
    'fix': {'zh': '固定點與定標', 'en': 'Fixed points and calibration'},
    'conv': {'zh': '兩支溫度計互換及非線性', 'en': 'Comparing two thermometers'},
    'design': {'zh': '溫度計的設計', 'en': 'Design of thermometers'},
}
T = 'fix'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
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


def f1(x):
    """一位小數（處理 -0.0）。"""
    s = '%.1f' % x
    return '0.0' if s == '-0.0' else s


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def _pick(L, s):
    if isinstance(s, tuple):
        return s[0] if L == 'zh' else s[1]
    return s


def thermo_ruler(L, items, rmax=20, k=0.3, cap=None):
    """每支溫度計左邊有一把米尺（cm），米尺 0 cm 對準泡頂。items: [(液柱頂讀數 cm, 下方標籤(中,英))]。"""
    b = PIC
    r, w = 0.15, 0.075
    for i, (val, lab) in enumerate(items):
        x = 1.2 + i * 3.0
        y = 0.0
        jy = y + math.sqrt(r * r - w * w)
        length = rmax * k + 0.7
        top = y + length
        level = (val * k - 0.2) / (top - jy - 0.45)
        b += thermometer(x, y, length=length, level=level)
        b += r'\fill[white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x + w + 0.0108, jy + 0.05, x + w + 0.14, top - w - 0.05)
        # 米尺
        xr = x - 0.2
        b += r'\draw[fill=gray!8] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xr - 0.75, jy - 0.25, xr, jy + rmax * k + 0.25)
        for c in range(rmax + 1):
            yy = jy + c * k
            ln = 0.25 if c % 5 == 0 else 0.15
            b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- ++(%.3f,0);' % (xr, yy, -ln)
            if c % 2 == 0:
                b += r'\node[left,font=\scriptsize,inner sep=1pt] at (%.3f,%.3f) {%d};' % (xr - 0.27, yy, c)
        b += r'\node[above,font=\scriptsize] at (%.3f,%.3f) {cm};' % (xr - 0.38, jy + rmax * k + 0.25)
        if lab:
            b += r'\node[below,align=center,font=\footnotesize,text width=2.6cm] at (%.3f,%.3f) {%s};' % (x - 0.3, y - 0.3, _pick(L, lab))
    return b + END


def table(L, rows, hw=2.6, cw=1.6, rh=0.62):
    """rows: [(標題, [值...]), ...]；標題/值可為 (中,英)。"""
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for rr in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-rr * rh, W, -rr * rh)
    for c in range(ncol - 1):
        xx = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (xx, xx, -H)
    for rr, (h, vals) in enumerate(rows):
        y = -(rr + 0.5) * rh
        b += r'\node[align=center] at (%.2f,%.2f) {%s};' % (hw / 2, y, _pick(L, h))
        for c, v in enumerate(vals):
            b += r'\node[align=center] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, _pick(L, v))
    return b + END


def graph(L, xlab, ylab, xmax, xcell, ymax, ycell, cell, curves, xevery=2, yevery=2, ynum=True, extra='', ymin=0):
    """方格紙線圖（正方形格）。curves: [(點列表, 樣式, 標籤或 None)]。"""
    nx, ny = round(xmax / xcell), round((ymax - ymin) / ycell)
    W, H = nx * cell, ny * cell
    X = lambda v: v / xcell * cell
    Y = lambda v: (v - ymin) / ycell * cell
    b = PIC + r'\draw[gray!45,line width=0.25pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (cell, W, H)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.4, _pick(L, xlab))
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.4, _pick(L, ylab))
    for i in range(0, nx + 1, xevery):
        b += r'\node[below,font=\scriptsize] at (%.3f,0) {%s};' % (i * cell, ('%g' % (i * xcell)))
    if ynum:
        for j in range(0, ny + 1, yevery):
            if j == 0 and ymin == 0:
                continue
            b += r'\node[left,font=\scriptsize] at (0,%.3f) {%s};' % (j * cell, ('%g' % round(ymin + j * ycell, 6)))
    for pts, style, lab in curves:
        cs = ' '.join('(%.3f,%.3f)' % (X(p), Y(q)) for p, q in pts)
        if len(pts) > 2:
            b += r'\draw[%s] plot[smooth] coordinates {%s};' % (style, cs)
        else:
            b += r'\draw[%s] %s;' % (style, ' -- '.join('(%.3f,%.3f)' % (X(p), Y(q)) for p, q in pts))
        if lab:
            p, q = pts[-1]
            b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (X(p), Y(q), _pick(L, lab))
    return b + extra.replace('@X', '').replace('@Y', '') + END


def bores(L):
    """兩支溫度計毛細管的截面（放大圖）。"""
    b = PIC
    for i, (nm, rb) in enumerate((('P', 0.09), ('Q', 0.18))):
        x = i * 3.2
        b += r'\draw[fill=gray!25] (%.2f,0) circle (0.75);' % x
        b += r'\draw[fill=white] (%.2f,0) circle (%.2f);' % (x, rb)
        b += r'\node[below] at (%.2f,-0.85) {%s};' % (x, (('溫度計 %s' if L == 'zh' else 'thermometer %s') % nm))
    b += r'\draw[-{Stealth[length=1.6mm]}] (4.6,0.9) -- (3.3,0.12);'
    b += r'\node[right,font=\footnotesize] at (4.6,0.9) {%s};' % ('毛細管' if L == 'zh' else 'capillary bore')
    b += r'\node[font=\footnotesize] at (1.6,1.15) {%s};' % ('截面（放大圖）' if L == 'zh' else 'cross-sections (enlarged)')
    return b + END


def clinical(L):
    """臨床溫度計（直立），刻度 35–42 °C，玻璃泡上方有收縮處。"""
    r, w = 0.15, 0.075
    x, y = 2.0, 0.0
    length = 5.6
    top = y + length
    jy = y + math.sqrt(r * r - w * w)
    b = PIC + thermometer(x, y, length=length, level=0.5)
    b += r'\fill[white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x + w + 0.0108, jy + 0.05, x + w + 0.14, top - w - 0.05)
    # 收縮處
    yc = jy + 0.45
    b += r'\fill[white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w - 0.02, yc - 0.12, x - 0.031, yc + 0.12)
    b += r'\fill[white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x + 0.031, yc - 0.12, x + w + 0.02, yc + 0.12)
    b += r'\draw[line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x - w, yc - 0.12, x - 0.034, yc, x - w, yc + 0.12)
    b += r'\draw[line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x + w, yc - 0.12, x + 0.034, yc, x + w, yc + 0.12)
    b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 1.0, yc, x + w + 0.08, yc)
    b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x + 1.0, yc, '收縮處' if L == 'zh' else 'constriction')
    # 刻度 35–42
    y35, y42 = jy + 1.2, top - 0.35
    k = (y42 - y35) / 7
    for i in range(71):
        yy = y35 + i * k / 10
        ln = 0.2 if i % 10 == 0 else (0.13 if i % 5 == 0 else 0.07)
        b += r'\draw[line width=0.3pt] (%.3f,%.3f) -- ++(%.3f,0);' % (x + w, yy, ln)
        if i % 10 == 0:
            b += r'\node[right,font=\scriptsize,inner sep=1pt] at (%.3f,%.3f) {%d};' % (x + w + 0.22, yy, 35 + i // 10)
    b += r'\node[right,font=\scriptsize] at (%.3f,%.3f) {°C};' % (x + w + 0.2, y42 + 0.3)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
STORD = ['1', '2', '3', '12', '13', '23', '123']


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


def mcst(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    keys = sorted([correct] + list(wrong), key=STORD.index)
    letter = 'ABCD'[keys.index(correct)]
    d = mc(diff, zh, en, ST[correct], [ST[x] for x in keys if x != correct], letter, why_zh, why_en, **kw)
    return d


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


FL = r'$\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C'
FR = r'$\theta=\dfrac{R-R_0}{R_{100}-R_0}\times100$ °C'
C = ' °C'
Q = []

# =====================================================================
# 課題 fix：固定點與定標
# =====================================================================
T = 'fix'

# F1 易
L0, L1, Lx = 3.0, 18.0, 9.6
th = (Lx - L0) / (L1 - L0) * 100
Q.append(mc(1,
    r'一支掛在溫室內的液柱溫度計，在熔化中的純冰中液柱長 3.0 cm，在標準大氣壓下沸水上方的蒸汽中液柱長 18.0 cm。某天中午液柱長 9.6 cm。溫室內的溫度是多少？',
    r'A liquid-in-glass thermometer hangs in a greenhouse. Its liquid column is 3.0 cm long in pure melting ice and 18.0 cm long in the steam above boiling water at standard atmospheric pressure. One noon the column is 9.6 cm long. What is the temperature in the greenhouse?',
    sf(th) + C, [sf(Lx / L1 * 100) + C, sf(Lx / (L1 - L0) * 100) + C, sf((L1 - Lx) / (L1 - L0) * 100) + C], 'A',
    r'%s $=\dfrac{9.6-3.0}{18.0-3.0}\times100=%s$ °C。B：忘記減 $L_0$（$\frac{9.6}{18.0}$）；C：分子漏減 $L_0$；D：由上固定點向下量度。' % (FL, sf(th)),
    r'%s $=\dfrac{9.6-3.0}{18.0-3.0}\times100=%s$ °C. B: $L_0$ not subtracted ($\frac{9.6}{18.0}$); C: $L_0$ not subtracted in the numerator; D: measured downwards from the upper fixed point.' % (FL, sf(th))))
assert sf(th) == '44.0'

# F2 易
R0, R1, th = 48.0, 66.0, 35
R = R0 + th / 100 * (R1 - R0)
Q.append(mc(1,
    r'一個金屬電阻溫度計在冰點的電阻為 48.0 $\Omega$，在汽點的電阻為 66.0 $\Omega$。假設電阻隨溫度線性改變，溫度為 35 °C 時電阻是多少？',
    r'A metal resistance thermometer has a resistance of 48.0 $\Omega$ at the ice point and 66.0 $\Omega$ at the steam point. Assuming that the resistance varies linearly with temperature, what is its resistance at 35 °C?',
    sf(R) + r' $\Omega$', [sf(0.35 * R1) + r' $\Omega$', sf(0.35 * (R1 - R0), 2) + r' $\Omega$', sf(R1 - 0.35 * (R1 - R0)) + r' $\Omega$'], 'D',
    r'$R=R_0+\dfrac{\theta}{100}(R_{100}-R_0)=48.0+0.35\times18.0=%s\ \Omega$。A：$0.35\times66.0$；B：只計電阻的增加，忘記加 $R_0$；C：由 $R_{100}$ 向下減。' % sf(R),
    r'$R=R_0+\dfrac{\theta}{100}(R_{100}-R_0)=48.0+0.35\times18.0=%s\ \Omega$. A: $0.35\times66.0$; B: only the increase is found, $R_0$ not added; C: subtracted from $R_{100}$.' % sf(R)))

# F3 易
sep, a, b2 = 16.0, 25, 40
dL = sep / 100 * (b2 - a)
Q.append(mc(1,
    r'一支溫度計上 0 °C 與 100 °C 的刻度相距 16.0 cm。溫度由 25 °C 升至 40 °C 時，液柱頂上升多少？',
    r'On a thermometer the 0 °C and 100 °C marks are 16.0 cm apart. By how much does the top of the liquid column rise when the temperature increases from 25 °C to 40 °C?',
    sf(dL) + ' cm', [sf(sep / 100 * b2) + ' cm', sf(sep / 100 * a) + ' cm', sf((b2 - a) / sep, 2) + ' cm'], 'C',
    r'每 1 °C 對應 $\dfrac{16.0}{100}=0.16$ cm；升高 15 °C，液柱頂上升 $15\times0.16=%s$ cm。A：用 40 °C 計；B：用 25 °C 計；D：把 15 除以 16.0。' % sf(dL),
    r'Each 1 °C corresponds to $\dfrac{16.0}{100}=0.16$ cm; a rise of 15 °C gives $15\times0.16=%s$ cm. A: used 40 °C; B: used 25 °C; D: 15 divided by 16.0.' % sf(dL)))

# F4 易
L0, L1, th = 4.0, 24.0, 35
Lt = L0 + th / 100 * (L1 - L0)
Q.append(mc(1,
    r'一名學生為一支未刻度的溫度計加上刻度。0 °C 的記號在泡頂以上 4.0 cm，100 °C 的記號在泡頂以上 24.0 cm。35 °C 的記號應刻在泡頂以上多遠？',
    r'A student marks a scale on an unmarked thermometer. The 0 °C mark is 4.0 cm above the top of the bulb and the 100 °C mark is 24.0 cm above the top of the bulb. How far above the top of the bulb should the 35 °C mark be made?',
    sf(Lt) + ' cm', [sf(th / 100 * (L1 - L0), 2) + ' cm', sf(th / 100 * L1, 2) + ' cm', sf(L0 + th / 100 * L1) + ' cm'], 'B',
    r'$L=L_0+\dfrac{35}{100}(L_{100}-L_0)=4.0+0.35\times20.0=%s$ cm。A：漏加 $L_0$；C：$0.35\times24.0$；D：$4.0+0.35\times24.0$（用了 $L_{100}$ 而非 $L_{100}-L_0$）。' % sf(Lt),
    r'$L=L_0+\dfrac{35}{100}(L_{100}-L_0)=4.0+0.35\times20.0=%s$ cm. A: $L_0$ not added; C: $0.35\times24.0$; D: $4.0+0.35\times24.0$ ($L_{100}$ used instead of $L_{100}-L_0$).' % sf(Lt)))

# F5 易
Q.append(mc(1,
    r'一名學生定標溫度計的下固定點時，把剛從冷凍庫取出（約 −10 °C）的冰塊放在溫度計玻璃泡四周，然後立即在液柱頂刻下「0 °C」。與正確位置比較，這個記號會怎樣？',
    r'When marking the lower fixed point of a thermometer, a student surrounds the bulb with ice cubes just taken out of a freezer (at about −10 °C) and immediately marks “0 °C” at the top of the liquid column. Compared with the correct position, this mark is',
    ('偏低，因為冰仍低於 0 °C，液柱比在 0 °C 時短', 'too low, because the ice is still below 0 °C and the column is shorter than at 0 °C'),
    [('偏高，因為冰仍低於 0 °C，液柱比在 0 °C 時長', 'too high, because the ice is still below 0 °C and the column is longer than at 0 °C'),
     ('位置正確，因為冰最終都會熔化', 'correct, because the ice will melt eventually'),
     ('位置正確，因為玻璃泡已被冰完全包圍', 'correct, because the bulb is completely surrounded by ice')], 'A',
    r'下固定點是熔化中的純冰（0 °C）。冰剛從冷凍庫取出時低於 0 °C，液體收縮得更多，液柱比 0 °C 時短，記號偏低。應用熔化中的冰（冰水混合物），並等液柱長度穩定才刻記號。',
    r'The lower fixed point is pure melting ice (0 °C). Ice straight from a freezer is below 0 °C, so the liquid contracts more and the column is shorter than at 0 °C: the mark is too low. Melting ice (ice–water mixture) should be used and the mark made only when the column is steady.'))

# F6 中
tb = 96
rd = 50
tt = rd / 100 * tb
Q.append(mc(2,
    r'一名學生在一個高山營地為一支溫度計定標。那裏的水在 96 °C 沸騰，但他把沸水上方蒸汽中的液柱位置刻作「100 °C」。0 °C 的記號刻得正確。之後這支溫度計讀 50 °C 時，真正的溫度是多少？',
    r'A student calibrates a thermometer at a mountain camp, where water boils at 96 °C. He marks the column position in the steam above the boiling water as “100 °C”. The 0 °C mark is correct. Later, when the thermometer reads 50 °C, what is the actual temperature?',
    sf(tt) + C, [sf(rd * 100 / tb) + C, sf(rd - 4, 2) + C, '50.0' + C], 'C',
    r'刻作「100」的位置其實是 96 °C，所以讀數 50（剛好在兩記號正中）對應 $0.50\times96=%s$ °C。A：比例倒轉（$50\div0.96$）；B：直接減 4 °C；D：忽略定標錯誤。' % sf(tt),
    r'The mark labelled “100” is really 96 °C, so a reading of 50 (halfway between the marks) corresponds to $0.50\times96=%s$ °C. A: ratio inverted ($50\div0.96$); B: simply subtracted 4 °C; D: calibration error ignored.' % sf(tt)))

# F7 中
lo, rd = -4.0, 40
tt = lo + rd / 100 * (100 - lo)
Q.append(mc(2,
    r'一名學生定標下固定點時誤把溫度計放在加了鹽的冰水中（溫度為 −4.0 °C），並把液柱位置刻作「0 °C」。上固定點刻得正確。這支溫度計讀 40 °C 時，真正的溫度是多少？',
    r'When marking the lower fixed point, a student wrongly puts the thermometer in salted ice water (at −4.0 °C) and marks the column position as “0 °C”. The upper fixed point is marked correctly. When this thermometer reads 40 °C, what is the actual temperature?',
    sf(tt) + C, [sf(rd + lo, 2) + C, sf(rd * 1.04) + C, sf(rd / 1.04) + C], 'B',
    r'記號「0」和「100」之間實際是 −4.0 °C 至 100 °C，共 104 °C。讀數 40 即兩記號間的 40%%：$-4.0+0.40\times104=%s$ °C。A：只減 4 °C；C：漏了起點 −4.0 °C；D：比例倒轉。' % sf(tt),
    r'The marks “0” and “100” are really at −4.0 °C and 100 °C, a span of 104 °C. A reading of 40 is 40%% of the way: $-4.0+0.40\times104=%s$ °C. A: only 4 °C subtracted; C: the starting value −4.0 °C omitted; D: ratio inverted.' % sf(tt)))

# F8 中
p0, p1, p = 98.0, 133.0, 112.0
th = (p - p0) / (p1 - p0) * 100
Q.append(mc(2,
    r'一個定容氣體溫度計的氣體壓強在冰點為 98.0 kPa，在汽點為 133.0 kPa。把它放進一缸溫水中，壓強為 112.0 kPa。水的溫度是多少？',
    r'The gas pressure of a constant-volume gas thermometer is 98.0 kPa at the ice point and 133.0 kPa at the steam point. When it is placed in a tank of warm water, the pressure is 112.0 kPa. What is the temperature of the water?',
    sf(th) + C, [sf(p / p1 * 100) + C, sf((p - p0) / p1 * 100) + C, sf((p1 - p) / (p1 - p0) * 100) + C], 'D',
    r'$\theta=\dfrac{112.0-98.0}{133.0-98.0}\times100=%s$ °C。A：$\frac{p}{p_{100}}$；B：分母漏減 $p_0$；C：由汽點向下計。' % sf(th),
    r'$\theta=\dfrac{112.0-98.0}{133.0-98.0}\times100=%s$ °C. A: $\frac{p}{p_{100}}$; B: $p_0$ not subtracted in the denominator; C: counted down from the steam point.' % sf(th)))

# F9 中
L0, L1, below = 2.4, 22.4, 1.0
th = -below / (L1 - L0) * 100
Q.append(mc(2,
    r'一支溫度計的 0 °C 記號在泡頂以上 2.4 cm，100 °C 記號在泡頂以上 22.4 cm。把它放進一個冷藏櫃，液柱頂停在 0 °C 記號以下 1.0 cm。冷藏櫃內的溫度是多少？',
    r'On a thermometer the 0 °C mark is 2.4 cm above the top of the bulb and the 100 °C mark is 22.4 cm above it. When it is put in a chiller, the top of the liquid column stops 1.0 cm below the 0 °C mark. What is the temperature inside the chiller?',
    f1(th) + C, ['+5.0' + C, sf((L0 - below) / L1 * 100, 2) + C, f1(-below / L1 * 100) + C], 'A',
    r'每 1 °C 對應 $\dfrac{22.4-2.4}{100}=0.20$ cm；在 0 °C 以下 1.0 cm，即 $-\dfrac{1.0}{0.20}=%s$ °C。B：漏了負號；C：用 $\frac{L}{L_{100}}$ 計 $L=1.4$ cm；D：除以 22.4 cm 而非 20.0 cm。' % f1(th),
    r'Each 1 °C corresponds to $\dfrac{22.4-2.4}{100}=0.20$ cm; 1.0 cm below the 0 °C mark gives $-\dfrac{1.0}{0.20}=%s$ °C. B: negative sign missed; C: $\frac{L}{L_{100}}$ used with $L=1.4$ cm; D: divided by 22.4 cm instead of 20.0 cm.' % f1(th)))

# F10 中
rate, t1, Lt1 = 0.25, 30, 10.5
L100 = Lt1 + (100 - t1) * rate
Q.append(mc(2,
    r'一支液柱溫度計的液柱長度隨溫度均勻改變，每升高 1 °C 液柱伸長 0.25 cm。在 30 °C 時液柱長 10.5 cm。在汽點時液柱長多少？',
    r'The column length of a liquid-in-glass thermometer changes uniformly with temperature; it increases by 0.25 cm for each 1 °C rise. At 30 °C the column is 10.5 cm long. How long is the column at the steam point?',
    sf(L100) + ' cm', [sf(Lt1 + 100 * rate) + ' cm', sf(100 * rate) + ' cm', sf(Lt1 / t1 * 100) + ' cm'], 'B',
    r'由 30 °C 升至 100 °C，升高 70 °C：$L_{100}=10.5+70\times0.25=%s$ cm。A：誤以為由 0 °C 開始升 100 °C；C：當作 $L_0=0$；D：誤以為液柱長度與溫度成正比。' % sf(L100),
    r'From 30 °C to 100 °C is a rise of 70 °C: $L_{100}=10.5+70\times0.25=%s$ cm. A: taken as a rise of 100 °C from 30 °C; C: $L_0=0$ assumed; D: column length wrongly taken as proportional to temperature.' % sf(L100)))

# F11 難 判斷
Q.append(mcst(3,
    r'下列哪些定標錯誤會令一支液柱溫度計在 50 °C 時的讀數偏低？\par (1) 刻下 0 °C 記號時，液柱仍在下降。\par (2) 刻下 100 °C 記號時，液柱仍在上升。\par (3) 在壓力鍋內（氣壓高於標準大氣壓）的沸水上方蒸汽中刻下 100 °C 記號。',
    r'Which of the following calibration errors would make a liquid-in-glass thermometer read too low at 50 °C?\par (1) The 0 °C mark is made while the liquid column is still falling.\par (2) The 100 °C mark is made while the liquid column is still rising.\par (3) The 100 °C mark is made in the steam above boiling water inside a pressure cooker (pressure above standard atmospheric pressure).',
    '13', ['12', '23', '123'],
    r'(1) 液柱仍在下降，記號比真正 0 °C 位置高；液柱要到更高位置才讀 0，讀數偏低。(2) 液柱仍在上升，100 °C 記號偏低，兩記號間距變短，每格代表的溫度較小，讀數偏高。(3) 壓力鍋內水的沸點高於 100 °C，記號偏高，間距變長，讀數偏低。',
    r'(1) The column is still falling, so the mark is above the true 0 °C position; readings are too low. (2) The column is still rising, so the 100 °C mark is too low; the marks are too close and readings are too high. (3) In a pressure cooker water boils above 100 °C, so the mark is too high; the marks are too far apart and readings are too low.'))

# F12 中
t1, R1_, t2, R2_ = 20, 30.0, 60, 36.0
k = (R2_ - R1_) / (t2 - t1)
R0 = R1_ - k * t1
Q.append(mc(2,
    r'一個電阻溫度計的電阻隨溫度線性改變。在 20 °C 時電阻為 30.0 $\Omega$，在 60 °C 時電阻為 36.0 $\Omega$。在冰點時電阻是多少？',
    r'The resistance of a resistance thermometer varies linearly with temperature. It is 30.0 $\Omega$ at 20 °C and 36.0 $\Omega$ at 60 °C. What is its resistance at the ice point?',
    sf(R0) + r' $\Omega$', [sf(R1_ - (R2_ - R1_)) + r' $\Omega$', '30.0' + r' $\Omega$', sf(R1_ + k * t1) + r' $\Omega$'], 'C',
    r'每 1 °C 電阻增加 $\dfrac{36.0-30.0}{60-20}=0.15\ \Omega$；$R_0=30.0-20\times0.15=%s\ \Omega$。A：以為 0 °C 至 20 °C 的改變與 20 °C 至 60 °C 的相同；B：當 20 °C 為冰點；D：符號錯誤，加了 3.0 $\Omega$。' % sf(R0),
    r'The resistance increases by $\dfrac{36.0-30.0}{60-20}=0.15\ \Omega$ per °C; $R_0=30.0-20\times0.15=%s\ \Omega$. A: the change from 0 °C to 20 °C taken as equal to that from 20 °C to 60 °C; B: 20 °C taken as the ice point; D: sign error, 3.0 $\Omega$ added.' % sf(R0)))

# F13 難
L0, Lw, tw, Lx = 4.0, 7.6, 36, 12.1
k = (Lw - L0) / tw
th = (Lx - L0) / k
Q.append(mc(3,
    r'一支未刻度溫度計的液柱在熔化中的純冰中長 4.0 cm。把它放進 36 °C 的溫水中，液柱長 7.6 cm。之後把它放進一杯熱湯中，液柱長 12.1 cm。假設液柱長度隨溫度均勻改變，湯的溫度是多少？',
    r'The liquid column of an unmarked thermometer is 4.0 cm long in pure melting ice. In warm water at 36 °C the column is 7.6 cm long. It is then put in a bowl of hot soup and the column is 12.1 cm long. Assuming the column length changes uniformly with temperature, what is the temperature of the soup?',
    sf(th) + C, [sf(Lx / Lw * tw) + C, sf((Lx - Lw) / k) + C, sf(Lx / k) + C], 'D',
    r'每 1 °C 液柱伸長 $\dfrac{7.6-4.0}{36}=0.10$ cm；$\theta=\dfrac{12.1-4.0}{0.10}=%s$ °C。A：誤以為液柱長度與溫度成正比；B：由 36 °C 的位置起計卻沒有加回 36 °C；C：漏減 $L_0$。' % sf(th),
    r'The column extends by $\dfrac{7.6-4.0}{36}=0.10$ cm per °C; $\theta=\dfrac{12.1-4.0}{0.10}=%s$ °C. A: column length wrongly taken as proportional to temperature; B: measured from the 36 °C position without adding back 36 °C; C: $L_0$ not subtracted.' % sf(th)))

# F14 中 圖
L0, L1, Lx = 2.0, 17.0, 11.0
th = (Lx - L0) / (L1 - L0) * 100
Q.append(mc(2,
    r'一支溫度計的 0 °C 記號在泡頂以上 2.0 cm，100 °C 記號在泡頂以上 17.0 cm。下圖顯示這支溫度計放在一杯溫水中，旁邊米尺的 0 cm 對準泡頂（溫度計上的刻度沒有畫出）。水的溫度是多少？',
    r'On a thermometer the 0 °C mark is 2.0 cm above the top of the bulb and the 100 °C mark is 17.0 cm above it. The figure shows the thermometer in a cup of warm water, with the 0 cm mark of a rule level with the top of the bulb (the scale of the thermometer is not shown). What is the temperature of the water?',
    sf(th) + C, [sf(Lx / L1 * 100) + C, sf(Lx / (L1 - L0) * 100) + C, sf((L1 - Lx) / (L1 - L0) * 100) + C], 'A',
    r'由圖讀得液柱頂在 11.0 cm。%s $=\dfrac{11.0-2.0}{17.0-2.0}\times100=%s$ °C。B：$\frac{11.0}{17.0}$；C：分子漏減 2.0 cm；D：由 100 °C 記號向下量。' % (FL, sf(th)),
    r'From the figure, the column top is at 11.0 cm. %s $=\dfrac{11.0-2.0}{17.0-2.0}\times100=%s$ °C. B: $\frac{11.0}{17.0}$; C: 2.0 cm not subtracted in the numerator; D: measured down from the 100 °C mark.' % (FL, sf(th)),
    **figs(thermo_ruler, [(11.0, ('溫水', 'warm water'))], rmax=20)))

# F15 中
t1, L1_, t2, L2_ = 20, 6.0, 80, 15.0
k = (L2_ - L1_) / (t2 - t1)
Q.append(mc(2,
    r'一支液柱溫度計在 20 °C 時液柱長 6.0 cm，在 80 °C 時液柱長 15.0 cm。假設液柱長度隨溫度均勻改變，這支溫度計上 0 °C 與 100 °C 的記號相距多遠？',
    r'The column of a liquid-in-glass thermometer is 6.0 cm long at 20 °C and 15.0 cm long at 80 °C. Assuming the column length changes uniformly with temperature, how far apart are the 0 °C and 100 °C marks of this thermometer?',
    sf(100 * k) + ' cm', [sf(L2_ - L1_, 2) + ' cm', sf(L2_ / t2 * 100) + ' cm', sf((L2_ - L1_) / t2 * 100) + ' cm'], 'C',
    r'每 1 °C 液柱伸長 $\dfrac{15.0-6.0}{80-20}=0.15$ cm，所以 100 °C 的距離為 $100\times0.15=%s$ cm。A：只是 20 °C 至 80 °C 之間的距離；B：誤以為液柱長度與溫度成正比；D：除以 80 而非 60。' % sf(100 * k),
    r'The column extends by $\dfrac{15.0-6.0}{80-20}=0.15$ cm per °C, so 100 °C corresponds to $100\times0.15=%s$ cm. A: only the distance between 20 °C and 80 °C; B: column length wrongly taken as proportional to temperature; D: divided by 80 instead of 60.' % sf(100 * k)))

# F16 難
t1, L1_, L100 = 25.0, 9.0, 24.0
k = (L100 - L1_) / (100 - t1)
L0 = L1_ - k * t1
Q.append(mc(3,
    r'一支溫度計在 25.0 °C 的水中液柱長 9.0 cm，在汽點時液柱長 24.0 cm。假設液柱長度隨溫度均勻改變，在冰點時液柱長多少？',
    r'The liquid column of a thermometer is 9.0 cm long in water at 25.0 °C and 24.0 cm long at the steam point. Assuming the column length changes uniformly with temperature, how long is the column at the ice point?',
    sf(L0, 2) + ' cm', [sf(L1_ - 0.25 * L100, 2) + ' cm', sf(L1_ - 0.25 * (L100 - L1_), 2) + ' cm', sf(0.25 * L100, 2) + ' cm'], 'A',
    r'25 °C 至 100 °C 相差 75 °C，每 1 °C 伸長 $\dfrac{24.0-9.0}{75}=0.20$ cm；$L_0=9.0-25\times0.20=%s$ cm。B：減去 $L_{100}$ 的 25%%；C：減去 15.0 cm 的 25%%（以為 15.0 cm 對應 100 °C）；D：$L_{100}$ 的 25%%。' % sf(L0, 2),
    r'From 25 °C to 100 °C is 75 °C, so the column extends by $\dfrac{24.0-9.0}{75}=0.20$ cm per °C; $L_0=9.0-25\times0.20=%s$ cm. B: subtracted 25%% of $L_{100}$; C: subtracted 25%% of 15.0 cm (as if 15.0 cm corresponded to 100 °C); D: 25%% of $L_{100}$.' % sf(L0, 2)))

# F17 難
tb, tt = 104, 52
rd = tt / tb * 100
Q.append(mc(3,
    r'一名學生在壓力鍋內沸水上方的蒸汽中（溫度為 104 °C）為一支溫度計刻下「100 °C」記號，0 °C 記號刻得正確。把這支溫度計放進 52 °C 的水中，它的讀數是多少？',
    r'A student marks “100 °C” on a thermometer in the steam above boiling water inside a pressure cooker (temperature 104 °C). The 0 °C mark is correct. What does this thermometer read when it is placed in water at 52 °C?',
    sf(rd) + C, [sf(tt * tb / 100) + C, sf(tt - 4, 2) + C, '52.0' + C], 'B',
    r'記號「100」其實是 104 °C，所以每「1 度」代表 1.04 °C。52 °C 的讀數為 $\dfrac{52}{104}\times100=%s$。A：比例倒轉（$52\times1.04$）；C：直接減 4；D：忽略定標錯誤。' % sf(rd),
    r'The mark “100” is really 104 °C, so each scale “degree” is 1.04 °C. At 52 °C the reading is $\dfrac{52}{104}\times100=%s$. A: ratio inverted ($52\times1.04$); C: simply subtracted 4; D: calibration error ignored.' % sf(rd)))

# ---------------- fix SQ ----------------
# FS1 易 表
L0, L1, Lx, tq = 2.8, 20.8, 12.4, 30
th = (Lx - L0) / (L1 - L0) * 100
Lq = L0 + tq / 100 * (L1 - L0)
Q.append(sq(1,
    r'一名學生把一支未刻度的液柱溫度計放在不同地方，量度液柱長度（由泡頂量起），結果如下表。',
    r'A student places an unmarked liquid-in-glass thermometer in different places and measures the length of the liquid column (from the top of the bulb). The results are shown below.',
    [P(2, 3, r'求液體 X 的溫度。', r'Find the temperature of liquid X.',
       r'$\theta=\dfrac{12.4-2.8}{20.8-2.8}\times100$ (1M) $=%s$ °C (1A)' % sf(th),
       r'$\theta=\dfrac{12.4-2.8}{20.8-2.8}\times100$ (1M) $=%s$ °C (1A)' % sf(th), '1M+1A'),
     P(2, 3, r'在 30 °C 時液柱長多少？', r'How long is the column at 30 °C?',
       r'$L=2.8+0.30\times(20.8-2.8)$ (1M) $=%s$ cm (1A)' % sf(Lq),
       r'$L=2.8+0.30\times(20.8-2.8)$ (1M) $=%s$ cm (1A)' % sf(Lq), '1M+1A')],
    **figs(table, [(('放置地方', 'Place'), [('熔化中的純冰', 'pure melting ice'), ('沸水上方的蒸汽', 'steam above boiling water'), ('液體 X', 'liquid X')]),
                   (('液柱長度 / cm', 'Column length / cm'), ['2.8', '20.8', '12.4'])], hw=3.4, cw=4.3)))

# FS2 易
R0, R1, Rx = 120.0, 162.0, 143.1
k = (R1 - R0) / 100
th = (Rx - R0) / (R1 - R0) * 100
Q.append(sq(1,
    r'一個鉑電阻溫度計在冰點的電阻為 120.0 $\Omega$，在汽點的電阻為 162.0 $\Omega$。假設電阻隨溫度線性改變。',
    r'A platinum resistance thermometer has a resistance of 120.0 $\Omega$ at the ice point and 162.0 $\Omega$ at the steam point. Assume that the resistance varies linearly with temperature.',
    [P(1, 2, r'溫度每升高 1 °C，電阻增加多少？', r'By how much does the resistance increase for each 1 °C rise in temperature?',
       r'$\dfrac{162.0-120.0}{100}=%s\ \Omega$ (1A)' % sf(k, 2), r'$\dfrac{162.0-120.0}{100}=%s\ \Omega$ (1A)' % sf(k, 2), '1A'),
     P(2, 3, r'把溫度計放進一個焗爐，電阻為 143.1 $\Omega$。求焗爐內的溫度。', r'The thermometer is put into an oven and its resistance is 143.1 $\Omega$. Find the temperature in the oven.',
       r'$\theta=\dfrac{143.1-120.0}{0.42}$ (1M) $=%s$ °C (1A)' % sf(th), r'$\theta=\dfrac{143.1-120.0}{0.42}$ (1M) $=%s$ °C (1A)' % sf(th), '1M+1A'),
     P(1, 2, r'量度冰點的電阻時，應注意甚麼？寫出一項。', r'State one precaution when measuring the resistance at the ice point.',
       r'用熔化中的純冰（冰水混合物）包圍探頭／等讀數穩定才記錄（任何一項）(1)', r'Surround the probe with pure melting ice (ice–water mixture) / wait until the reading is steady before recording (any one) (1)', '1')]))
assert sf(th) == '55.0'

# FS3 易 圖：兩支溫度計
L0, L1, Lx = 3.0, 19.0, 10.2
th = (Lx - L0) / (L1 - L0) * 100
Q.append(sq(1,
    r'下圖顯示同一支未刻度的液柱溫度計分別放在熔化中的純冰及標準大氣壓下沸水上方的蒸汽中。每支溫度計旁米尺的 0 cm 都對準泡頂。',
    r'The figure shows the same unmarked liquid-in-glass thermometer placed in pure melting ice and in the steam above boiling water at standard atmospheric pressure. The 0 cm mark of the rule beside it is level with the top of the bulb in each case.',
    [P(2, 2, r'由圖讀出 $L_0$ 及 $L_{100}$。', r'Read $L_0$ and $L_{100}$ from the figure.',
       r'$L_0=3.0$ cm (1)，$L_{100}=19.0$ cm (1)', r'$L_0=3.0$ cm (1), $L_{100}=19.0$ cm (1)', '1+1'),
     P(2, 3, r'把溫度計放進一杯果汁中，液柱長 10.2 cm。求果汁的溫度。', r'The thermometer is put into a glass of juice and the column is 10.2 cm long. Find the temperature of the juice.',
       r'$\theta=\dfrac{10.2-3.0}{19.0-3.0}\times100$ (1M) $=%s$ °C (1A)' % sf(th), r'$\theta=\dfrac{10.2-3.0}{19.0-3.0}\times100$ (1M) $=%s$ °C (1A)' % sf(th), '1M+1A')],
    **figs(thermo_ruler, [(3.0, ('熔化中的純冰', 'pure melting ice')), (19.0, ('沸水上方的蒸汽', 'steam above boiling water'))], rmax=20)))
assert sf(th) == '45.0'

# FS4 中 高山定標
tb, rd = 95, 60
tt = rd / 100 * tb
Q.append(sq(2,
    r'一名學生在一個高山營地為一支液柱溫度計定標。那裏的氣壓低於標準大氣壓，水在 95 °C 沸騰。他正確地刻下 0 °C 記號，然後把沸水上方蒸汽中的液柱位置刻作「100 °C」。',
    r'A student calibrates a liquid-in-glass thermometer at a mountain camp, where the pressure is below standard atmospheric pressure and water boils at 95 °C. He marks the 0 °C point correctly, then marks the column position in the steam above the boiling water as “100 °C”.',
    [P(2, 3, r'他的「100 °C」記號比正確的 100 °C 位置高還是低？解釋你的答案。', r'Is his “100 °C” mark higher or lower than the correct 100 °C position? Explain your answer.',
       r'較低 (1)。蒸汽只有 95 °C，液體膨脹較少，液柱比 100 °C 時短 (1)。', r'Lower (1). The steam is only at 95 °C, so the liquid expands less and the column is shorter than at 100 °C (1).', '1+1'),
     P(2, 3, r'後來這支溫度計讀 60 °C。求真正的溫度。', r'Later the thermometer reads 60 °C. Find the actual temperature.',
       r'記號「0」至「100」其實是 0 °C 至 95 °C；$\theta=0.60\times95$ (1M) $=%s$ °C (1A)' % sf(tt),
       r'The marks “0” to “100” are really 0 °C to 95 °C; $\theta=0.60\times95$ (1M) $=%s$ °C (1A)' % sf(tt), '1M+1A'),
     P(1, 2, r'在哪一個溫度，這支溫度計的讀數才正確？', r'At what temperature is the reading of this thermometer correct?',
       r'0 °C (1)', r'0 °C (1)', '1')]))

# FS5 中 兩個水浴定標
t1, L1_, t2, L2_, Lx = 20.0, 7.0, 70.0, 16.0, 12.4
k = (L2_ - L1_) / (t2 - t1)
L0 = L1_ - k * t1
L100 = L0 + 100 * k
th = (Lx - L0) / k
Q.append(sq(2,
    r'實驗室沒有冰，一名學生把一支未刻度的液柱溫度計放進兩個水浴，並用一支已刻度的溫度計量度水浴的溫度。結果如下表。假設液柱長度隨溫度均勻改變。',
    r'There is no ice in the laboratory. A student puts an unmarked liquid-in-glass thermometer into two water baths and measures the temperatures of the baths with a calibrated thermometer. The results are shown below. Assume that the column length changes uniformly with temperature.',
    [P(1, 2, r'溫度每升高 1 °C，液柱伸長多少？', r'By how much does the column extend for each 1 °C rise in temperature?',
       r'$\dfrac{16.0-7.0}{70.0-20.0}=%s$ cm (1A)' % sf(k, 2), r'$\dfrac{16.0-7.0}{70.0-20.0}=%s$ cm (1A)' % sf(k, 2), '1A'),
     P(2, 3, r'求這支溫度計的 $L_0$ 及 $L_{100}$。', r'Find $L_0$ and $L_{100}$ of this thermometer.',
       r'$L_0=7.0-20\times0.18=%s$ cm (1A)；$L_{100}=%s+100\times0.18=%s$ cm (1A)' % (sf(L0, 2), sf(L0, 2), sf(L100)),
       r'$L_0=7.0-20\times0.18=%s$ cm (1A); $L_{100}=%s+100\times0.18=%s$ cm (1A)' % (sf(L0, 2), sf(L0, 2), sf(L100)), '1A+1A'),
     P(2, 3, r'把溫度計放進一杯熱茶中，液柱長 12.4 cm。求熱茶的溫度。', r'The thermometer is put into a cup of hot tea and the column is 12.4 cm long. Find the temperature of the tea.',
       r'$\theta=\dfrac{12.4-%s}{0.18}$ (1M) $=%s$ °C (1A)' % (sf(L0, 2), sf(th)), r'$\theta=\dfrac{12.4-%s}{0.18}$ (1M) $=%s$ °C (1A)' % (sf(L0, 2), sf(th)), '1M+1A'),
     P(1, 2, r'一般定標溫度計時，為甚麼用冰點及汽點作固定點，而不用這兩個水浴？', r'Why are the ice point and the steam point normally used as fixed points for calibration instead of two water baths like these?',
       r'冰點和汽點的溫度容易準確地重複得到，不需依賴另一支溫度計 (1)', r'The ice point and steam point can be reproduced easily and accurately, without relying on another thermometer (1)', '1')],
    **figs(table, [(('', ''), [('水浴 1', 'Bath 1'), ('水浴 2', 'Bath 2')]),
                   (('已刻度溫度計讀數 / °C', 'Reading of calibrated\\\\thermometer / °C'), ['20.0', '70.0']),
                   (('液柱長度 / cm', 'Column length / cm'), ['7.0', '16.0'])], hw=4.4, cw=2.2, rh=0.95)))
assert sf(th) == '50.0'

# FS6 中 氣體溫度計 表
p0, p1, px, tn = 92.0, 125.6, 104.6, -20
k = (p1 - p0) / 100
th = (px - p0) / k
pn = p0 + k * tn
Q.append(sq(2,
    r'一個定容氣體溫度計以氣體的壓強量度溫度。下表顯示它在不同地方的壓強讀數。',
    r'A constant-volume gas thermometer measures temperature by the pressure of a gas. The table shows its pressure readings in different places.',
    [P(2, 3, r'求水缸中水的溫度。', r'Find the temperature of the water in the tank.',
       r'$\theta=\dfrac{104.6-92.0}{125.6-92.0}\times100$ (1M) $=%s$ °C (1A)' % sf(th),
       r'$\theta=\dfrac{104.6-92.0}{125.6-92.0}\times100$ (1M) $=%s$ °C (1A)' % sf(th), '1M+1A'),
     P(2, 3, r'預測把它放進 −20 °C 的冷凍庫時的壓強。', r'Predict the pressure when it is put into a freezer at −20 °C.',
       r'每 1 °C 改變 0.336 kPa；$p=92.0-20\times0.336$ (1M) $=%s$ kPa (1A)' % sf(pn),
       r'The pressure changes by 0.336 kPa per °C; $p=92.0-20\times0.336$ (1M) $=%s$ kPa (1A)' % sf(pn), '1M+1A'),
     P(1, 2, r'為甚麼氣體的壓強是一個合適的測溫性質？', r'Why is the pressure of a gas a suitable thermometric property?',
       r'氣體壓強隨溫度連續而明顯地改變（每個壓強只對應一個溫度）(1)', r'The gas pressure changes continuously and noticeably with temperature (each pressure corresponds to only one temperature) (1)', '1')],
    **figs(table, [(('放置地方', 'Place'), [('熔化中的純冰', 'pure melting ice'), ('沸水上方的蒸汽', 'steam above boiling water'), ('水缸中的水', 'water in a tank')]),
                   (('壓強 / kPa', 'Pressure / kPa'), ['92.0', '125.6', '104.6'])], hw=3.0, cw=4.3)))
assert sf(th) == '37.5'

# FS7 中 圖：茶
L0, L1, Lx, t2 = 2.0, 18.0, 14.0, 45
th = (Lx - L0) / (L1 - L0) * 100
drop = (th - t2) * (L1 - L0) / 100
Q.append(sq(2,
    r'一支溫度計的 0 °C 記號在泡頂以上 2.0 cm，100 °C 記號在泡頂以上 18.0 cm。下圖顯示它放在一杯熱茶中，旁邊米尺的 0 cm 對準泡頂（溫度計的刻度沒有畫出）。',
    r'On a thermometer the 0 °C mark is 2.0 cm above the top of the bulb and the 100 °C mark is 18.0 cm above it. The figure shows it in a cup of hot tea, with the 0 cm mark of a rule level with the top of the bulb (the scale of the thermometer is not shown).',
    [P(2, 3, r'由圖求茶的溫度。', r'Use the figure to find the temperature of the tea.',
       r'液柱頂在 14.0 cm；$\theta=\dfrac{14.0-2.0}{18.0-2.0}\times100$ (1M) $=%s$ °C (1A)' % sf(th),
       r'The column top is at 14.0 cm; $\theta=\dfrac{14.0-2.0}{18.0-2.0}\times100$ (1M) $=%s$ °C (1A)' % sf(th), '1M+1A'),
     P(2, 3, r'茶冷卻至 45 °C。液柱頂會下降多少？', r'The tea cools to 45 °C. By how much will the top of the column fall?',
       r'下降 $(75-45)\times0.16$ (1M) $=%s$ cm (1A)' % sf(drop, 2), r'Fall $=(75-45)\times0.16$ (1M) $=%s$ cm (1A)' % sf(drop, 2), '1M+1A'),
     P(1, 2, r'把溫度計放進茶中後，為甚麼要等一會才讀數？', r'Why should one wait for a while after putting the thermometer into the tea before taking the reading?',
       r'要讓溫度計與茶達到熱平衡（液柱停止移動）(1)', r'To let the thermometer reach thermal equilibrium with the tea (the column stops moving) (1)', '1')],
    **figs(thermo_ruler, [(14.0, ('熱茶', 'hot tea'))], rmax=20)))
assert sf(th) == '75.0'

# FS8 中 下固定點刻錯
Lw, Lt0, L1, tt = 3.4, 3.0, 23.0, 50
Ltrue = Lt0 + tt / 100 * (L1 - Lt0)
rd = (Ltrue - Lw) / (L1 - Lw) * 100
Q.append(sq(2,
    r'一支液柱溫度計在 0 °C 時液柱長 3.0 cm，在 100 °C 時長 23.0 cm，液柱長度隨溫度均勻改變。一名學生為它刻度時，在液柱仍在下降、長 3.4 cm 時便刻下「0 °C」。他的「100 °C」記號刻在 23.0 cm，是正確的。',
    r'The column of a liquid-in-glass thermometer is 3.0 cm long at 0 °C and 23.0 cm long at 100 °C, and its length changes uniformly with temperature. When marking its scale, a student marks “0 °C” while the column is still falling and is 3.4 cm long. His “100 °C” mark at 23.0 cm is correct.',
    [P(1, 2, r'他的「0 °C」記號比正確位置高還是低？', r'Is his “0 °C” mark higher or lower than the correct position?',
       r'較高（3.4 cm > 3.0 cm）(1)', r'Higher (3.4 cm > 3.0 cm) (1)', '1'),
     P(3, 4, r'把溫度計放進 50 °C 的水中。求液柱長度及溫度計的讀數。', r'The thermometer is put into water at 50 °C. Find the column length and the reading of the thermometer.',
       r'$L=3.0+0.50\times20.0=%s$ cm (1A)；讀數 $=\dfrac{13.0-3.4}{23.0-3.4}\times100$ (1M) $=%s$ °C (1A)' % (sf(Ltrue), sf(rd)),
       r'$L=3.0+0.50\times20.0=%s$ cm (1A); reading $=\dfrac{13.0-3.4}{23.0-3.4}\times100$ (1M) $=%s$ °C (1A)' % (sf(Ltrue), sf(rd)), '1A+1M+1A'),
     P(1, 2, r'建議一個方法，避免這個錯誤。', r'Suggest a way to avoid this error.',
       r'攪拌冰水混合物，等液柱長度不再改變才刻記號 (1)', r'Stir the ice–water mixture and wait until the column length stops changing before marking (1)', '1')]))

# FS9 難 mm 刻度 + 高山
r0, tw, rw, rx, tb = 25, 40.0, 89, 113, 97
k = (rw - r0) / tw
thx = (rx - r0) / k
r100 = r0 + 100 * k
rb = r0 + tb * k
rdx = (rx - r0) / (rb - r0) * 100
Q.append(sq(3,
    r'一支未刻度溫度計旁貼有一把以 mm 刻度的尺。溫度計放在熔化中的純冰中時，液柱頂對準 25 mm；放在 40.0 °C 的水中時對準 89 mm；放在液體 Y 中時對準 113 mm。假設液柱長度隨溫度均勻改變。',
    r'A scale marked in mm is fixed beside an unmarked thermometer. The column top is at 25 mm in pure melting ice, at 89 mm in water at 40.0 °C, and at 113 mm in liquid Y. Assume that the column length changes uniformly with temperature.',
    [P(2, 3, r'求液體 Y 的溫度。', r'Find the temperature of liquid Y.',
       r'每 1 °C 對應 $\dfrac{89-25}{40.0}=1.6$ mm (1M)；$\theta=\dfrac{113-25}{1.6}=%s$ °C (1A)' % sf(thx),
       r'Each 1 °C corresponds to $\dfrac{89-25}{40.0}=1.6$ mm (1M); $\theta=\dfrac{113-25}{1.6}=%s$ °C (1A)' % sf(thx), '1M+1A'),
     P(1, 2, r'在汽點時液柱頂對準多少 mm？', r'At what reading (in mm) is the column top at the steam point?',
       r'$25+100\times1.6=%d$ mm (1A)' % round(r100), r'$25+100\times1.6=%d$ mm (1A)' % round(r100), '1A'),
     P(2, 3, r'另一名學生在一處水在 97 °C 沸騰的地方，把沸水上方蒸汽中的液柱位置刻作「100 °C」，並正確刻下 0 °C。以他的刻度量度液體 Y，讀數是多少？',
       r'Another student, at a place where water boils at 97 °C, marks the column position in the steam above boiling water as “100 °C” and marks 0 °C correctly. Using his scale, what is the reading for liquid Y?',
       r'他的「100」記號在 $25+97\times1.6=%s$ mm (1M)；讀數 $=\dfrac{113-25}{%s-25}\times100=%s$ °C (1A)' % (sf(rb, 4), sf(rb, 4), sf(rdx)),
       r'His “100” mark is at $25+97\times1.6=%s$ mm (1M); reading $=\dfrac{113-25}{%s-25}\times100=%s$ °C (1A)' % (sf(rb, 4), sf(rb, 4), sf(rdx)), '1M+1A')]))
assert sf(thx) == '55.0'

# FS10 難 電阻 + 解像度
t1, R1_, t2, R2_, Rx, res = 25, 21.0, 75, 25.0, 23.4, 0.1
k = (R2_ - R1_) / (t2 - t1)
R0 = R1_ - k * t1
R100 = R0 + 100 * k
th = (Rx - R0) / (R100 - R0) * 100
dt = res / k
Q.append(sq(3,
    r'一個銅線電阻溫度計的電阻隨溫度線性改變。下表顯示它在兩個水浴中的電阻。',
    r'The resistance of a copper-wire resistance thermometer varies linearly with temperature. The table shows its resistance in two water baths.',
    [P(2, 3, r'求它在冰點及汽點的電阻 $R_0$ 及 $R_{100}$。', r'Find its resistances $R_0$ and $R_{100}$ at the ice point and the steam point.',
       r'每 1 °C 增加 $\dfrac{25.0-21.0}{50}=0.08\ \Omega$；$R_0=21.0-25\times0.08=%s\ \Omega$ (1A)；$R_{100}=%s\ \Omega$ (1A)' % (sf(R0), sf(R100)),
       r'Increase per °C $=\dfrac{25.0-21.0}{50}=0.08\ \Omega$; $R_0=21.0-25\times0.08=%s\ \Omega$ (1A); $R_{100}=%s\ \Omega$ (1A)' % (sf(R0), sf(R100)), '1A+1A'),
     P(2, 3, r'電阻為 23.4 $\Omega$ 時溫度是多少？', r'What is the temperature when the resistance is 23.4 $\Omega$?',
       r'$\theta=\dfrac{23.4-%s}{%s-%s}\times100$ (1M) $=%s$ °C (1A)' % (sf(R0), sf(R100), sf(R0), sf(th)),
       r'$\theta=\dfrac{23.4-%s}{%s-%s}\times100$ (1M) $=%s$ °C (1A)' % (sf(R0), sf(R100), sf(R0), sf(th)), '1M+1A'),
     P(1, 2, r'所用的歐姆計最小可讀出 0.1 $\Omega$ 的改變。這個溫度計最少可量度多少溫度改變？', r'The ohmmeter used can detect a change of 0.1 $\Omega$ at the smallest. What is the smallest temperature change this thermometer can detect?',
       r'$\dfrac{0.1}{0.08}=%s$ °C (1A)' % sf(dt, 2), r'$\dfrac{0.1}{0.08}=%s$ °C (1A)' % sf(dt, 2), '1A')],
    **figs(table, [(('水浴溫度 / °C', 'Bath temperature / °C'), ['25', '75']), (('電阻 / $\\Omega$', 'Resistance / $\\Omega$'), ['21.0', '25.0'])], hw=3.6, cw=1.8)))
assert sf(th) == '55.0'

# ---------------- fix S ----------------
L0, L1, Lx = 1.5, 16.5, 7.5
th = (Lx - L0) / (L1 - L0) * 100
Q.append(s(1, 2, 3,
    r'一支溫度計在冰點時液柱長 1.5 cm，在汽點時長 16.5 cm。在一間課室內液柱長 7.5 cm。求課室的溫度。',
    r'The liquid column of a thermometer is 1.5 cm long at the ice point and 16.5 cm long at the steam point. In a classroom the column is 7.5 cm long. Find the temperature of the classroom.',
    r'$\theta=\dfrac{7.5-1.5}{16.5-1.5}\times100$ (1M) $=%s$ °C (1A)' % sf(th),
    r'$\theta=\dfrac{7.5-1.5}{16.5-1.5}\times100$ (1M) $=%s$ °C (1A)' % sf(th)))
R0, R1, th = 75.0, 105.0, 64
R = R0 + th / 100 * (R1 - R0)
Q.append(s(1, 2, 3,
    r'一個電阻溫度計在冰點的電阻為 75.0 $\Omega$，在汽點為 105.0 $\Omega$，電阻隨溫度線性改變。求它在 64 °C 時的電阻。',
    r'A resistance thermometer has a resistance of 75.0 $\Omega$ at the ice point and 105.0 $\Omega$ at the steam point, and its resistance varies linearly with temperature. Find its resistance at 64 °C.',
    r'$R=75.0+0.64\times(105.0-75.0)$ (1M) $=%s\ \Omega$ (1A)' % sf(R),
    r'$R=75.0+0.64\times(105.0-75.0)$ (1M) $=%s\ \Omega$ (1A)' % sf(R)))
sep, below = 12.5, 2.5
th = 50 - below / (sep / 100)
Q.append(s(2, 2, 3,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 12.5 cm，刻度均勻。某時液柱頂在 50 °C 記號以下 2.5 cm。求當時的溫度。',
    r'On a thermometer with a uniform scale, the 0 °C and 100 °C marks are 12.5 cm apart. At one moment the top of the column is 2.5 cm below the 50 °C mark. Find the temperature at that moment.',
    r'每 1 °C 對應 0.125 cm；$\theta=50-\dfrac{2.5}{0.125}$ (1M) $=%s$ °C (1A)' % sf(th),
    r'Each 1 °C corresponds to 0.125 cm; $\theta=50-\dfrac{2.5}{0.125}$ (1M) $=%s$ °C (1A)' % sf(th)))
t1, L1_, t2, L2_ = 15, 6.5, 85, 20.5
k = (L2_ - L1_) / (t2 - t1)
L0 = L1_ - k * t1
Q.append(s(2, 2, 3,
    r'一支液柱溫度計在 15 °C 時液柱長 6.5 cm，在 85 °C 時長 20.5 cm。假設液柱長度隨溫度均勻改變，求在冰點時液柱的長度。',
    r'The column of a liquid-in-glass thermometer is 6.5 cm long at 15 °C and 20.5 cm long at 85 °C. Assuming the column length changes uniformly with temperature, find the column length at the ice point.',
    r'每 1 °C 伸長 $\dfrac{20.5-6.5}{70}=0.20$ cm (1M)；$L_0=6.5-15\times0.20=%s$ cm (1A)' % sf(L0, 2),
    r'Extension per °C $=\dfrac{20.5-6.5}{70}=0.20$ cm (1M); $L_0=6.5-15\times0.20=%s$ cm (1A)' % sf(L0, 2)))
p0, kp, p = 100.0, 0.366, 118.3
th = (p - p0) / kp
Q.append(s(2, 2, 3,
    r'一個定容氣體溫度計在冰點的壓強為 100.0 kPa，溫度每升高 1 °C 壓強增加 0.366 kPa。壓強為 118.3 kPa 時溫度是多少？',
    r'A constant-volume gas thermometer reads 100.0 kPa at the ice point, and its pressure increases by 0.366 kPa for each 1 °C rise in temperature. What is the temperature when the pressure is 118.3 kPa?',
    r'$\theta=\dfrac{118.3-100.0}{0.366}$ (1M) $=%s$ °C (1A)' % sf(th),
    r'$\theta=\dfrac{118.3-100.0}{0.366}$ (1M) $=%s$ °C (1A)' % sf(th)))
tb, rd = 102, 75
tt = rd / 100 * tb
Q.append(s(2, 2, 3,
    r'一名學生把溫度計浸在加了鹽的沸水中（溫度為 102 °C），並把液柱位置刻作「100 °C」。0 °C 記號正確。這支溫度計讀 75 °C 時，真正的溫度是多少？',
    r'A student dips a thermometer in salted boiling water (at 102 °C) and marks the column position as “100 °C”. The 0 °C mark is correct. When this thermometer reads 75 °C, what is the actual temperature?',
    r'記號「0」至「100」實際是 0 °C 至 102 °C；$\theta=0.75\times102$ (1M) $=%s$ °C (1A)' % sf(tt),
    r'The marks “0” to “100” are really 0 °C to 102 °C; $\theta=0.75\times102$ (1M) $=%s$ °C (1A)' % sf(tt)))
L0, L1 = 2.0, 17.0
L20 = L0 + 0.2 * (L1 - L0)
Lx = 2.5 * L20
th = (Lx - L0) / (L1 - L0) * 100
Q.append(s(3, 3, 4,
    r'一支溫度計在冰點時液柱長 2.0 cm，在汽點時長 17.0 cm，液柱長度隨溫度均勻改變。在某溫度時，液柱長度是 20 °C 時的 2.5 倍。求這個溫度。',
    r'The column of a thermometer is 2.0 cm long at the ice point and 17.0 cm long at the steam point, and its length changes uniformly with temperature. At a certain temperature the column is 2.5 times as long as at 20 °C. Find this temperature.',
    r'$L_{20}=2.0+0.20\times15.0=%s$ cm (1M)；$L=2.5\times%s=%s$ cm (1M)；$\theta=\dfrac{%s-2.0}{15.0}\times100=%s$ °C (1A)' % (sf(L20, 2), sf(L20, 2), sf(Lx), sf(Lx), sf(th)),
    r'$L_{20}=2.0+0.20\times15.0=%s$ cm (1M); $L=2.5\times%s=%s$ cm (1M); $\theta=\dfrac{%s-2.0}{15.0}\times100=%s$ °C (1A)' % (sf(L20, 2), sf(L20, 2), sf(Lx), sf(Lx), sf(th))))
assert sf(th) == '70.0'

# =====================================================================
# 課題 conv：兩支溫度計互換及非線性
# =====================================================================
T = 'conv'

# C1 易
Q.append(mc(1,
    r'一支水銀溫度計和一個電阻溫度計都以冰點及汽點定標，並假設各自的測溫性質隨溫度線性改變。下列哪一項正確？',
    r'A mercury thermometer and a resistance thermometer are both calibrated at the ice point and the steam point, each assuming that its thermometric property varies linearly with temperature. Which of the following is correct?',
    ('兩者在 0 °C 和 100 °C 的讀數必定相同，但在其他溫度的讀數可能不同', 'They must give the same readings at 0 °C and 100 °C, but may give different readings at other temperatures'),
    [('兩者在任何溫度的讀數都必定相同', 'They must give the same reading at any temperature'),
     ('兩者只在 50 °C 的讀數必定相同', 'They must give the same reading only at 50 °C'),
     ('電阻溫度計的讀數必定較準確', 'The resistance thermometer must be more accurate')], 'C',
    r'兩支溫度計都在冰點和汽點定標，所以在這兩點讀數必定相同。不同的測溫性質隨溫度的改變不一定同樣線性，所以在中間溫度讀數可以不同。',
    r'Both are calibrated at the ice and steam points, so their readings must agree there. Different thermometric properties need not vary with temperature in the same linear way, so the readings may differ in between.'))

# C2 易
x0, x1, th = 10, 60, 30
xr = x0 + (x1 - x0) / 100 * th
Q.append(mc(1,
    r'一支溫度計刻有任意的 X 刻度，在冰點讀 10 X，在汽點讀 60 X，刻度均勻。溫度為 30 °C 時，它的讀數是多少？',
    r'A thermometer has an arbitrary uniform X scale. It reads 10 X at the ice point and 60 X at the steam point. What does it read at 30 °C?',
    '%g X' % xr, ['%g X' % (th / 2), '%g X' % (x0 + th), '%g X' % (x0 + 0.6 * th)], 'B',
    r'冰點至汽點相差 50 X，即每 1 °C 對應 0.5 X；讀數 $=10+0.5\times30=%g$ X。A：漏加 10 X；C：誤以為 1 °C 對應 1 X；D：用 $\frac{60}{100}$ 作比例，漏減 10。' % xr,
    r'The ice and steam points differ by 50 X, so 1 °C corresponds to 0.5 X; reading $=10+0.5\times30=%g$ X. A: 10 X not added; C: 1 °C taken as 1 X; D: $\frac{60}{100}$ used as the ratio, 10 not subtracted.' % xr))

# C3 易
x0, x1, xr = 20, 180, 100
th = (xr - x0) / (x1 - x0) * 100
Q.append(mc(1,
    r'一支溫度計刻有均勻的 X 刻度，在冰點讀 20 X，在汽點讀 180 X。它讀 100 X 時，溫度是多少？',
    r'A thermometer has a uniform X scale. It reads 20 X at the ice point and 180 X at the steam point. What is the temperature when it reads 100 X?',
    sf(th) + C, [sf(xr / x1 * 100) + C, sf(xr / (x1 - x0) * 100) + C, sf(xr - x0, 2) + C], 'A',
    r'$\theta=\dfrac{100-20}{180-20}\times100=%s$ °C。B：$\frac{100}{180}$；C：分子漏減 20；D：以為 1 X 等於 1 °C。' % sf(th),
    r'$\theta=\dfrac{100-20}{180-20}\times100=%s$ °C. B: $\frac{100}{180}$; C: 20 not subtracted in the numerator; D: 1 X taken as 1 °C.' % sf(th)))

# C4 易
Q.append(mc(1,
    r'一支酒精溫度計和一個熱敏電阻溫度計都以冰點及汽點定標。把兩者放進同一杯充分攪拌的溫水中，等讀數穩定後，酒精溫度計讀 40.0 °C，熱敏電阻溫度計讀 46.5 °C。下列哪一項最能解釋這個差異？',
    r'An alcohol thermometer and a thermistor thermometer are both calibrated at the ice point and the steam point. Both are placed in the same cup of well-stirred warm water. When the readings are steady, the alcohol thermometer reads 40.0 °C and the thermistor thermometer reads 46.5 °C. Which of the following best explains the difference?',
    ('兩支溫度計的測溫性質隨溫度改變的方式不同', 'The thermometric properties of the two thermometers vary with temperature in different ways'),
    [('熱敏電阻溫度計一定已損壞', 'The thermistor thermometer must be faulty'),
     ('水的溫度不均勻', 'The temperature of the water is not uniform'),
     ('酒精溫度計還未達到熱平衡', 'The alcohol thermometer has not yet reached thermal equilibrium')], 'D',
    r'兩者都以同樣的固定點定標，但酒精的體積和熱敏電阻的電阻隨溫度改變的方式不同（並非都同樣線性），所以在中間溫度讀數不同。題目已說明水已充分攪拌、讀數穩定，所以 B、C 不成立。',
    r'Both use the same fixed points, but the volume of alcohol and the resistance of a thermistor do not vary with temperature in the same (linear) way, so the readings differ between the fixed points. The water is well stirred and the readings are steady, so B and C do not apply.'))

# C5 易
y0, y1, th = -30, 220, 28
k5 = (y1 - y0) / 100
yr = y0 + k5 * th
Q.append(mc(1,
    r'一支自製溫度計刻有均勻的 Y 刻度，在冰點讀 −30 Y，在汽點讀 220 Y。溫度為 28 °C 時它的讀數是多少？',
    r'A home-made thermometer has a uniform Y scale. It reads −30 Y at the ice point and 220 Y at the steam point. What does it read at 28 °C?',
    '%g Y' % yr, ['%g Y' % (k5 * th), '%g Y' % (y0 + th), '%g Y' % (th / 100 * y1)], 'C',
    r'冰點至汽點相差 250 Y，每 1 °C 對應 2.5 Y；讀數 $=-30+2.5\times28=%g$ Y。A：漏加 −30；B：以為 1 °C 對應 1 Y；D：取 220 Y 的 28%%。' % yr,
    r'The ice and steam points differ by 250 Y, so 1 °C corresponds to 2.5 Y; reading $=-30+2.5\times28=%g$ Y. A: −30 not added; B: 1 °C taken as 1 Y; D: 28%% of 220 Y.' % yr))
assert '%g' % yr == '40'

# C6 中
R0, R1, Rx = 30.0, 46.0, 37.2
rd = (Rx - R0) / (R1 - R0) * 100
Q.append(mc(2,
    r'一個電阻溫度計在冰點的電阻為 30.0 $\Omega$，在汽點為 46.0 $\Omega$，並假設電阻隨溫度線性改變而刻度。把它放進一缸水中，一個標準氣體溫度計顯示水溫為 50.0 °C，而電阻溫度計的電阻為 37.2 $\Omega$。電阻溫度計的讀數是多少？',
    r'A resistance thermometer has a resistance of 30.0 $\Omega$ at the ice point and 46.0 $\Omega$ at the steam point, and its scale assumes that the resistance varies linearly with temperature. It is put into a tank of water. A standard gas thermometer shows that the water is at 50.0 °C, and the resistance of the resistance thermometer is 37.2 $\Omega$. What is the reading of the resistance thermometer?',
    sf(rd) + C, ['50.0' + C, sf(Rx / R1 * 100) + C, sf(100 - rd) + C], 'B',
    r'電阻溫度計按自己的刻度計：$\dfrac{37.2-30.0}{46.0-30.0}\times100=%s$ °C，比氣體溫度計低，因為電阻並非隨氣體溫標的溫度線性改變。A：把氣體溫度計的讀數當作答案；C：$\frac{37.2}{46.0}$；D：由汽點向下計。' % sf(rd),
    r'Using its own scale: $\dfrac{37.2-30.0}{46.0-30.0}\times100=%s$ °C, lower than the gas thermometer because the resistance does not vary linearly with the gas-scale temperature. A: gas thermometer reading taken; C: $\frac{37.2}{46.0}$; D: counted down from the steam point.' % sf(rd)))

# C7 中 圖：曲線在弦下
cur = [(0, 2.0), (25, 2.6), (50, 3.4), (75, 4.4), (100, 5.6)]
Q.append(mc(2,
    r'下圖實線顯示某測溫性質 $X$ 與溫度 $\theta$（以標準氣體溫度計量度）的關係，虛線連接 0 °C 和 100 °C 的兩點。以 $X$ 製成的溫度計在冰點及汽點定標，並假設 $X$ 隨溫度線性改變。當真正溫度為 50 °C 時，這支溫度計的讀數會怎樣？',
    r'In the figure, the solid curve shows how a thermometric property $X$ varies with temperature $\theta$ (measured by a standard gas thermometer). The dashed line joins the points at 0 °C and 100 °C. A thermometer using $X$ is calibrated at the ice and steam points, assuming that $X$ varies linearly with temperature. When the actual temperature is 50 °C, the reading of this thermometer is',
    ('低於 50 °C', 'lower than 50 °C'),
    [('高於 50 °C', 'higher than 50 °C'), ('等於 50 °C', 'equal to 50 °C'), ('無法判斷，因為沒有 $X$ 的數值', 'impossible to tell, because no values of $X$ are given')], 'A',
    r'在 50 °C，實線上的 $X$ 低於虛線（線性定標假設的值）。溫度計把這個較小的 $X$ 換算成溫度，便得出低於 50 °C 的讀數。不需要 $X$ 的數值，比較曲線與虛線即可。',
    r'At 50 °C the value of $X$ on the curve is below the dashed line (the value assumed by the linear scale). The thermometer converts this smaller $X$ into a temperature below 50 °C. No values of $X$ are needed; comparing the curve with the dashed line is enough.',
    **figs(graph, (r'$\theta$ / °C', r'$\theta$ / °C'), ('$X$', '$X$'), 100, 10, 6, 0.5, 0.42, [(cur, 'thick', None), ([(0, 2.0), (100, 5.6)], 'dashed', None)], xevery=5, ynum=False)))

# C8 中
p0_, p1_, q0, q1, pr = 12, 62, -20, 180, 37
th = (pr - p0_) / (p1_ - p0_) * 100
qr = q0 + (q1 - q0) / 100 * th
Q.append(mc(2,
    r'溫度計 P 在冰點讀 12 P、在汽點讀 62 P；溫度計 Q 在冰點讀 −20 Q、在汽點讀 180 Q。兩者刻度都均勻。P 讀 37 P 時，同一溫度下 Q 的讀數是多少？',
    r'Thermometer P reads 12 P at the ice point and 62 P at the steam point; thermometer Q reads −20 Q at the ice point and 180 Q at the steam point. Both scales are uniform. When P reads 37 P, what does Q read at the same temperature?',
    '%g Q' % qr, ['%s Q' % sf(q0 + pr / p1_ * (q1 - q0)), '%g Q' % (pr * 4 - 20), '%g Q' % (q0 + 2 * pr)], 'D',
    r'$\theta=\dfrac{37-12}{62-12}\times100=%g$ °C；Q 的讀數 $=-20+\dfrac{%g}{100}\times200=%g$ Q。A：用 $\frac{37}{62}$；B：把 1 P 當作 4 Q（漏減 12）；C：把 1 P 當作 2 Q（漏減 12）。' % (th, th, qr),
    r'$\theta=\dfrac{37-12}{62-12}\times100=%g$ °C; Q reads $-20+\dfrac{%g}{100}\times200=%g$ Q. A: $\frac{37}{62}$ used; B: 1 P taken as 4 Q (12 not subtracted); C: 1 P taken as 2 Q (12 not subtracted).' % (th, th, qr)))

# C9 中
x0, x1 = 25, 175
kx = (x1 - x0) / 100
th = -x0 / (kx - 1)
Q.append(mc(2,
    r'一支溫度計刻有均勻的 X 刻度，在冰點讀 25 X，在汽點讀 175 X。在甚麼溫度時，它以 X 表示的讀數與以 °C 表示的數值相同？',
    r'A thermometer has a uniform X scale. It reads 25 X at the ice point and 175 X at the steam point. At what temperature is its reading in X numerically equal to the temperature in °C?',
    sf(th) + C, [sf(-th) + C, '-25.0' + C, sf(x0 / kx) + C], 'B',
    r'讀數 $X=25+1.5\theta$。令 $X=\theta$：$25+1.5\theta=\theta$，$\theta=-\dfrac{25}{0.5}=%s$ °C。A：符號錯誤；C：只取冰點讀數；D：$\frac{25}{1.5}$。' % sf(th),
    r'Reading $X=25+1.5\theta$. Setting $X=\theta$: $25+1.5\theta=\theta$, $\theta=-\dfrac{25}{0.5}=%s$ °C. A: sign error; C: ice-point reading only; D: $\frac{25}{1.5}$.' % sf(th)))

# C10 中
R0, R1, Rx = 5.00, 0.40, 1.50
rd = (R0 - Rx) / (R0 - R1) * 100
Q.append(mc(2,
    r'一個熱敏電阻的電阻隨溫度上升而下降。它在冰點的電阻為 5.00 k$\Omega$，在汽點為 0.40 k$\Omega$。以它製成的溫度計在這兩點定標，並假設電阻隨溫度線性改變。在真正溫度為 50 °C 時，它的電阻為 1.50 k$\Omega$。此時溫度計的讀數是多少？',
    r'The resistance of a thermistor decreases as temperature rises. It is 5.00 k$\Omega$ at the ice point and 0.40 k$\Omega$ at the steam point. A thermometer using it is calibrated at these two points, assuming that the resistance varies linearly with temperature. At an actual temperature of 50 °C, its resistance is 1.50 k$\Omega$. What does the thermometer read?',
    sf(rd) + C, ['50.0' + C, sf((Rx - R1) / (R0 - R1) * 100) + C, sf(Rx / R0 * 100) + C], 'C',
    r'電阻由 5.00 k$\Omega$ 下降，$\theta=\dfrac{5.00-1.50}{5.00-0.40}\times100=%s$ °C，比真正溫度高很多，因為熱敏電阻的電阻隨溫度的改變很不線性。A：真正溫度；B：方向倒轉（由汽點計起）；D：$\frac{1.50}{5.00}$。' % sf(rd),
    r'The resistance falls from 5.00 k$\Omega$: $\theta=\dfrac{5.00-1.50}{5.00-0.40}\times100=%s$ °C, much higher than the actual temperature because a thermistor is highly non-linear. A: the actual temperature; B: direction reversed (counted from the steam point); D: $\frac{1.50}{5.00}$.' % sf(rd)))

# C11 中 判斷
Q.append(mcst(2,
    r'兩支溫度計以不同的測溫性質製成，都以冰點及汽點定標，並假設各自的測溫性質隨溫度線性改變。下列哪些敍述正確？\par (1) 兩者在冰點的讀數相同。\par (2) 兩者在汽點的讀數相同。\par (3) 若兩者的測溫性質都與標準氣體溫度計的溫度成線性關係，兩者在任何溫度的讀數都相同。',
    r'Two thermometers use different thermometric properties. Both are calibrated at the ice point and the steam point, each assuming that its property varies linearly with temperature. Which of the following statements are correct?\par (1) They give the same reading at the ice point.\par (2) They give the same reading at the steam point.\par (3) If both properties vary linearly with the temperature on a standard gas thermometer, they give the same reading at any temperature.',
    '123', ['12', '13', '3'],
    r'(1)(2) 兩者都在這兩點定標，讀數必定相同。(3) 若兩個測溫性質都與同一溫標成線性關係，線性內插便給出正確溫度，兩者在任何溫度都相同。',
    r'(1)(2) Both are calibrated at these points, so they must agree. (3) If both properties are linear with the same temperature scale, linear interpolation gives the correct temperature for both, so they agree at all temperatures.'))

# C12 中
pL0, pL1, qL0, qL1, pL = 2.0, 22.0, 3.0, 15.0, 12.0
th = (pL - pL0) / (pL1 - pL0) * 100
qL = qL0 + th / 100 * (qL1 - qL0)
Q.append(mc(2,
    r'溫度計 P 的 $L_0=2.0$ cm、$L_{100}=22.0$ cm；溫度計 Q 的 $L_0=3.0$ cm、$L_{100}=15.0$ cm。兩者的液柱長度都隨溫度均勻改變。把兩者放進同一杯水中，P 的液柱長 12.0 cm。Q 的液柱長多少？',
    r'Thermometer P has $L_0=2.0$ cm and $L_{100}=22.0$ cm; thermometer Q has $L_0=3.0$ cm and $L_{100}=15.0$ cm. The column lengths of both change uniformly with temperature. Both are put into the same cup of water and the column of P is 12.0 cm long. How long is the column of Q?',
    sf(qL, 2) + ' cm', [sf(qL1 / 2, 2) + ' cm', '12.0 cm', sf(th / 100 * (qL1 - qL0), 2) + ' cm'], 'A',
    r'由 P：$\theta=\dfrac{12.0-2.0}{20.0}\times100=50$ °C。Q：$L=3.0+0.50\times12.0=%s$ cm。B：$\frac{15.0}{2}$，漏了 $L_0$；C：以為兩者液柱一樣長；D：漏加 Q 的 $L_0$。' % sf(qL, 2),
    r'From P: $\theta=\dfrac{12.0-2.0}{20.0}\times100=50$ °C. For Q: $L=3.0+0.50\times12.0=%s$ cm. B: $\frac{15.0}{2}$, $L_0$ ignored; C: both columns assumed equal in length; D: $L_0$ of Q not added.' % sf(qL, 2)))

# C13 中 圖：Y 曲線
Yf = lambda t: 10 + 0.25 * t + 0.0025 * t * t
pts = [(t, Yf(t)) for t in range(0, 101, 10)]
Y40 = Yf(40)
rd = (Y40 - Yf(0)) / (Yf(100) - Yf(0)) * 100
Q.append(mc(2,
    r'下圖顯示某測溫性質 $Y$ 與溫度 $\theta$（以標準氣體溫度計量度）的關係。一支溫度計以 $Y$ 量度溫度，在冰點及汽點定標，並假設 $Y$ 隨溫度線性改變。真正溫度為 40 °C 時，這支溫度計的讀數是多少？',
    r'The figure shows how a thermometric property $Y$ varies with temperature $\theta$ (measured by a standard gas thermometer). A thermometer measures temperature using $Y$. It is calibrated at the ice and steam points, assuming that $Y$ varies linearly with temperature. What does this thermometer read when the actual temperature is 40 °C?',
    sf(rd) + C, ['40.0' + C, sf(Y40 / 50 * 100) + C, sf((Yf(100) - Y40) / (Yf(100) - Yf(0)) * 100) + C], 'D',
    r'由圖：$Y_0=10$，$Y_{100}=60$，40 °C 時 $Y=%g$。讀數 $=\dfrac{%g-10}{60-10}\times100=%s$ °C。A：真正溫度；B：漏減 $Y_0$；C：由汽點向下計。' % (Y40, Y40, sf(rd)),
    r'From the graph: $Y_0=10$, $Y_{100}=60$, and $Y=%g$ at 40 °C. Reading $=\dfrac{%g-10}{60-10}\times100=%s$ °C. A: the actual temperature; B: $Y_0$ not subtracted; C: counted down from the steam point.' % (Y40, Y40, sf(rd)),
    **figs(graph, (r'$\theta$ / °C', r'$\theta$ / °C'), ('$Y$', '$Y$'), 100, 5, 60, 2, 0.24, [(pts, 'thick', None)], xevery=4, yevery=5)))
assert Y40 == 24

# C14 難
R0, R1, rd, tg = 4.00, 0.80, 75.0, 52.0
R = R0 - rd / 100 * (R0 - R1)
Q.append(mc(3,
    r'一個熱敏電阻溫度計在冰點的電阻為 4.00 k$\Omega$，在汽點為 0.80 k$\Omega$，並假設電阻隨溫度線性改變而刻度。把它和一個標準氣體溫度計放進同一缸水中，熱敏電阻溫度計讀 75.0 °C，氣體溫度計讀 52.0 °C。熱敏電阻此時的電阻是多少？',
    r'A thermistor thermometer has a resistance of 4.00 k$\Omega$ at the ice point and 0.80 k$\Omega$ at the steam point, and its scale assumes that the resistance varies linearly with temperature. It is put into a tank of water together with a standard gas thermometer. The thermistor thermometer reads 75.0 °C and the gas thermometer reads 52.0 °C. What is the resistance of the thermistor at this moment?',
    sf(R) + r' k$\Omega$', [sf(R0 - tg / 100 * (R0 - R1)) + r' k$\Omega$', sf(R1 + rd / 100 * (R0 - R1)) + r' k$\Omega$', sf(R0 * 0.75) + r' k$\Omega$'], 'A',
    r'熱敏電阻溫度計的讀數由它自己的電阻按線性刻度得出：$R=4.00-0.750\times(4.00-0.80)=%s$ k$\Omega$。B：誤用氣體溫度計的讀數；C：方向倒轉（電阻應隨溫度下降）；D：$0.75\times4.00$。' % sf(R),
    r'The reading of the thermistor thermometer comes from its own resistance on its linear scale: $R=4.00-0.750\times(4.00-0.80)=%s$ k$\Omega$. B: the gas thermometer reading used; C: direction reversed (resistance should fall as temperature rises); D: $0.75\times4.00$.' % sf(R)))

# C15 難 表
A = (10.0, 15.5, 20.0)
Bv = (2.00, 2.90, 4.00)
ra = (A[1] - A[0]) / (A[2] - A[0]) * 100
rb = (Bv[1] - Bv[0]) / (Bv[2] - Bv[0]) * 100
Q.append(mc(3,
    r'下表列出兩個測溫性質 A 和 B 在不同溫度（以標準氣體溫度計量度）的數值。兩支溫度計分別以 A 和 B 量度溫度，都在冰點及汽點定標，並假設測溫性質隨溫度線性改變。真正溫度為 50 °C 時，兩支溫度計的讀數分別是多少？',
    r'The table lists the values of two thermometric properties A and B at different temperatures (measured by a standard gas thermometer). Two thermometers use A and B respectively. Both are calibrated at the ice and steam points, assuming that the property varies linearly with temperature. When the actual temperature is 50 °C, what are the readings of the two thermometers?',
    ('以 A：%g °C；以 B：%g °C' % (ra, rb), 'using A: %g °C; using B: %g °C' % (ra, rb)),
    [('以 A：%g °C；以 B：%g °C' % (rb, ra), 'using A: %g °C; using B: %g °C' % (rb, ra)),
     ('以 A：50 °C；以 B：50 °C', 'using A: 50 °C; using B: 50 °C'),
     ('以 A：%g °C；以 B：50 °C' % ra, 'using A: %g °C; using B: 50 °C' % ra)], 'C',
    r'A：$\dfrac{15.5-10.0}{20.0-10.0}\times100=%g$ °C；B：$\dfrac{2.90-2.00}{4.00-2.00}\times100=%g$ °C。A 在 50 °C 的值高於線性中點 15.0，讀數偏高；B 的值低於中點 3.00，讀數偏低。' % (ra, rb),
    r'A: $\dfrac{15.5-10.0}{20.0-10.0}\times100=%g$ °C; B: $\dfrac{2.90-2.00}{4.00-2.00}\times100=%g$ °C. At 50 °C, A is above its linear mid-value 15.0 so it reads high; B is below its mid-value 3.00 so it reads low.' % (ra, rb),
    **figs(table, [(('溫度 / °C', 'Temperature / °C'), ['0', '50', '100']), (('A', 'A'), ['10.0', '15.5', '20.0']), (('B', 'B'), ['2.00', '2.90', '4.00'])], hw=2.8, cw=1.6)))
assert abs(ra - 55) < 1e-9 and abs(rb - 45) < 1e-9

# C16 難
x0, x1, y0, y1 = 10, 60, -20, 130
kx, ky = (x1 - x0) / 100, (y1 - y0) / 100
th = (x0 - y0) / (ky - kx)
rr = x0 + kx * th
Q.append(mc(3,
    r'溫度計 X 在冰點讀 10 X、在汽點讀 60 X；溫度計 Y 在冰點讀 −20 Y、在汽點讀 130 Y。兩者刻度都均勻。把兩者放在同一溫度下，在甚麼讀數時兩者顯示相同的數字？',
    r'Thermometer X reads 10 X at the ice point and 60 X at the steam point; thermometer Y reads −20 Y at the ice point and 130 Y at the steam point. Both scales are uniform. When both are at the same temperature, at what reading do they show the same number?',
    '%g' % rr, ['%g' % th, '%g' % (y1 - x1 - 30), '%g' % (x1 - 5)], 'B',
    r'X $=10+0.5\theta$，Y $=-20+1.5\theta$。令兩者相等：$10+0.5\theta=-20+1.5\theta$，$\theta=%g$ °C，讀數 $=10+0.5\times%g=%g$。A：答了溫度而非讀數；C、D：沒有列方程。' % (th, th, rr),
    r'X $=10+0.5\theta$ and Y $=-20+1.5\theta$. Setting them equal: $10+0.5\theta=-20+1.5\theta$, $\theta=%g$ °C, and the reading is $10+0.5\times%g=%g$. A: the temperature was given instead of the reading; C, D: no equation set up.' % (th, th, rr)))

# C17 難 判斷
Q.append(mcst(3,
    r'某液體受熱時，溫度愈高，每升高 1 °C 膨脹得愈多。以這液體製成的液柱溫度計在冰點及汽點定標，刻度均勻。下列哪些敍述正確？（真正溫度以標準氣體溫度計量度。）\par (1) 真正溫度為 50 °C 時，讀數低於 50 °C。\par (2) 讀數為 50 °C 時，真正溫度低於 50 °C。\par (3) 在冰點及汽點的讀數都正確。',
    r'A liquid expands more for each 1 °C rise at higher temperatures. A liquid-in-glass thermometer using this liquid is calibrated at the ice and steam points with a uniform scale. Which of the following statements are correct? (Actual temperatures are measured by a standard gas thermometer.)\par (1) When the actual temperature is 50 °C, the reading is below 50 °C.\par (2) When the reading is 50 °C, the actual temperature is below 50 °C.\par (3) The readings at the ice and steam points are both correct.',
    '13', ['1', '12', '23'],
    r'液體在低溫時膨脹得少，所以真正 50 °C 時液柱未到兩固定點正中（50 °C 記號），讀數低於 50 °C，(1) 正確。液柱到達 50 °C 記號時需要更高的真正溫度，所以 (2) 錯。兩固定點是定標點，讀數正確，(3) 正確。',
    r'The liquid expands less at low temperatures, so at an actual 50 °C the column has not reached the midpoint (the 50 °C mark): the reading is below 50 °C, (1) correct. To reach the 50 °C mark a higher actual temperature is needed, so (2) is wrong. The fixed points are the calibration points, so (3) is correct.'))

# ---------------- conv SQ ----------------
# CS1 中
x0, x1, xr, th2 = 12, 92, 44, 50
k = (x1 - x0) / 100
th = (xr - x0) / k
xb = x0 + k * th2
teq = x0 / (1 - k)
Q.append(sq(2,
    r'一支溫度計刻有均勻的 X 刻度，在冰點讀 12 X，在汽點讀 92 X。',
    r'A thermometer has a uniform X scale. It reads 12 X at the ice point and 92 X at the steam point.',
    [P(2, 3, r'它讀 44 X 時，溫度是多少 °C？', r'What is the temperature in °C when it reads 44 X?',
       r'$\theta=\dfrac{44-12}{92-12}\times100$ (1M) $=%s$ °C (1A)' % sf(th), r'$\theta=\dfrac{44-12}{92-12}\times100$ (1M) $=%s$ °C (1A)' % sf(th), '1M+1A'),
     P(2, 3, r'溫度為 50 °C 時，它的讀數是多少？', r'What does it read at 50 °C?',
       r'$12+0.80\times50$ (1M) $=%g$ X (1A)' % xb, r'$12+0.80\times50$ (1M) $=%g$ X (1A)' % xb, '1M+1A'),
     P(2, 3, r'在甚麼溫度時，它以 X 表示的讀數與以 °C 表示的數值相同？', r'At what temperature is its reading in X numerically equal to the temperature in °C?',
       r'$12+0.80\theta=\theta$ (1M)，$\theta=%g$ °C (1A)' % teq, r'$12+0.80\theta=\theta$ (1M), $\theta=%g$ °C (1A)' % teq, '1M+1A')]))

# CS2 易 表
pL = (2.5, 17.5, 10.0)
qR = (60.0, 84.0, 70.8)
tp = (pL[2] - pL[0]) / (pL[1] - pL[0]) * 100
tq = (qR[2] - qR[0]) / (qR[1] - qR[0]) * 100
Q.append(sq(1,
    r'一名學生用液柱溫度計 P 和電阻溫度計 Q 量度同一杯水的溫度。兩支溫度計都以冰點及汽點定標，並假設測溫性質隨溫度線性改變。下表列出量得的數據。',
    r'A student measures the temperature of the same cup of water with a liquid-in-glass thermometer P and a resistance thermometer Q. Both are calibrated at the ice point and the steam point, assuming that the thermometric property varies linearly with temperature. The table lists the data.',
    [P(2, 3, r'求溫度計 P 所量得水的溫度。', r'Find the temperature of the water measured by thermometer P.',
       r'$\dfrac{10.0-2.5}{17.5-2.5}\times100$ (1M) $=%s$ °C (1A)' % sf(tp), r'$\dfrac{10.0-2.5}{17.5-2.5}\times100$ (1M) $=%s$ °C (1A)' % sf(tp), '1M+1A'),
     P(2, 3, r'求溫度計 Q 所量得水的溫度。', r'Find the temperature of the water measured by thermometer Q.',
       r'$\dfrac{70.8-60.0}{84.0-60.0}\times100$ (1M) $=%s$ °C (1A)' % sf(tq), r'$\dfrac{70.8-60.0}{84.0-60.0}\times100$ (1M) $=%s$ °C (1A)' % sf(tq), '1M+1A'),
     P(2, 3, r'兩支溫度計都定標正確，但讀數不同。解釋原因。', r'Both thermometers are correctly calibrated, but their readings are different. Explain why.',
       r'液柱長度與電阻隨溫度改變的方式不同（並非都同樣線性）(1)；兩者只在定標的固定點讀數必定相同 (1)', r'The column length and the resistance do not vary with temperature in the same (linear) way (1); the readings must agree only at the fixed points used for calibration (1)', '1+1')],
    **figs(table, [(('', ''), [('冰點', 'ice point'), ('汽點', 'steam point'), ('水', 'water')]),
                   (('P 的液柱長度 / cm', 'Column length of P / cm'), ['2.5', '17.5', '10.0']),
                   (('Q 的電阻 / $\\Omega$', 'Resistance of Q / $\\Omega$'), ['60.0', '84.0', '70.8'])], hw=4.4, cw=2.1, rh=0.68)))
assert sf(tp) == '50.0' and sf(tq) == '45.0'

# CS3 易
e1, ex = 4.00, 1.80
th = ex / e1 * 100
Q.append(sq(1,
    r'一個熱電偶的冷接點保持在 0 °C。熱接點在冰點時電動勢為 0 mV，在汽點時為 4.00 mV。熱電偶溫度計假設電動勢隨溫度線性改變。',
    r'The cold junction of a thermocouple is kept at 0 °C. The e.m.f. is 0 mV with the hot junction at the ice point and 4.00 mV at the steam point. The thermocouple thermometer assumes that the e.m.f. varies linearly with temperature.',
    [P(2, 3, r'把熱接點放進一杯熱水中，電動勢為 1.80 mV。求熱電偶溫度計的讀數。', r'The hot junction is put into a cup of hot water and the e.m.f. is 1.80 mV. Find the reading of the thermocouple thermometer.',
       r'$\theta=\dfrac{1.80}{4.00}\times100$ (1M) $=%s$ °C (1A)' % sf(th), r'$\theta=\dfrac{1.80}{4.00}\times100$ (1M) $=%s$ °C (1A)' % sf(th), '1M+1A'),
     P(1, 2, r'放在同一杯水中的水銀溫度計讀 46.2 °C。這顯示熱電偶的電動勢或水銀的體積隨溫度的改變有甚麼特點？', r'A mercury thermometer in the same cup reads 46.2 °C. What does this show about how the e.m.f. of the thermocouple or the volume of mercury varies with temperature?',
       r'兩者之中最少有一個並非隨溫度線性改變（兩者改變方式不同）(1)', r'At least one of them does not vary linearly with temperature (they vary in different ways) (1)', '1'),
     P(1, 2, r'一名學生說：「水銀溫度計的讀數一定較準確。」你同意嗎？簡單解釋。', r'A student says, “The mercury thermometer reading must be more accurate.” Do you agree? Explain briefly.',
       r'不同意；不能單憑兩者判斷，要與標準溫度計（如氣體溫度計）比較才知道哪個較接近真正溫度 (1)', r'Disagree; we cannot tell from these two alone. They must be compared with a standard thermometer (e.g. a gas thermometer) (1)', '1')]))

# CS4 中 圖：熱敏電阻曲線
tpts = [(0, 6.0), (10, 5.0), (20, 4.2), (30, 3.55), (40, 3.0), (50, 2.5), (60, 2.1), (70, 1.8), (80, 1.5), (90, 1.25), (100, 1.0)]
R0, R1, R50 = 6.0, 1.0, 2.5
rd50 = (R0 - R50) / (R0 - R1) * 100
rd2 = 60
Rr = R0 - rd2 / 100 * (R0 - R1)
Q.append(sq(2,
    r'下圖顯示一個熱敏電阻的電阻 $R$ 與溫度 $\theta$（以標準氣體溫度計量度）的關係。以這熱敏電阻製成的溫度計在冰點及汽點定標，並假設 $R$ 隨溫度線性改變。',
    r'The figure shows how the resistance $R$ of a thermistor varies with temperature $\theta$ (measured by a standard gas thermometer). A thermometer using this thermistor is calibrated at the ice and steam points, assuming that $R$ varies linearly with temperature.',
    [P(1, 2, r'由圖讀出 50 °C 時熱敏電阻的電阻。', r'Read from the graph the resistance of the thermistor at 50 °C.',
       r'2.5 k$\Omega$ (1A)', r'2.5 k$\Omega$ (1A)', '1A'),
     P(2, 3, r'真正溫度為 50 °C 時，溫度計的讀數是多少？', r'What does the thermometer read when the actual temperature is 50 °C?',
       r'$\dfrac{6.0-2.5}{6.0-1.0}\times100$ (1M) $=%s$ °C (1A)' % sf(rd50), r'$\dfrac{6.0-2.5}{6.0-1.0}\times100$ (1M) $=%s$ °C (1A)' % sf(rd50), '1M+1A'),
     P(2, 3, r'溫度計讀 60 °C。利用線圖求真正溫度。', r'The thermometer reads 60 °C. Use the graph to find the actual temperature.',
       r'$R=6.0-0.60\times5.0=%s$ k$\Omega$ (1M)；由線圖，$\theta=40$ °C (1A)' % sf(Rr, 2), r'$R=6.0-0.60\times5.0=%s$ k$\Omega$ (1M); from the graph, $\theta=40$ °C (1A)' % sf(Rr, 2), '1M+1A')],
    **figs(graph, (r'$\theta$ / °C', r'$\theta$ / °C'), (r'$R$ / k$\Omega$', r'$R$ / k$\Omega$'), 100, 10, 6.5, 0.5, 0.42, [(tpts, 'thick', None)], xevery=1, yevery=2)))
assert sf(rd50) == '70.0'

# CS5 中 表
tb_ = [0, 25, 50, 75, 100]
Rb = [100.0, 109.6, 119.4, 129.4, 139.6]
r50 = (Rb[2] - Rb[0]) / (Rb[4] - Rb[0]) * 100
r25 = (Rb[1] - Rb[0]) / (Rb[4] - Rb[0]) * 100
Rlin25 = Rb[0] + 0.25 * (Rb[4] - Rb[0])
Q.append(sq(2,
    r'下表列出一個電阻溫度計的電阻 $R$ 在不同溫度（以標準氣體溫度計量度）的數值。電阻溫度計在冰點及汽點定標，並假設 $R$ 隨溫度線性改變。',
    r'The table lists the resistance $R$ of a resistance thermometer at different temperatures (measured by a standard gas thermometer). The resistance thermometer is calibrated at the ice and steam points, assuming that $R$ varies linearly with temperature.',
    [P(2, 3, r'真正溫度為 50 °C 時，電阻溫度計的讀數是多少？', r'What does the resistance thermometer read when the actual temperature is 50 °C?',
       r'$\dfrac{119.4-100.0}{139.6-100.0}\times100$ (1M) $=%s$ °C (1A)' % sf(r50), r'$\dfrac{119.4-100.0}{139.6-100.0}\times100$ (1M) $=%s$ °C (1A)' % sf(r50), '1M+1A'),
     P(2, 3, r'真正溫度為 25 °C 時，電阻溫度計的讀數高於還是低於 25 °C？試加以解釋。', r'When the actual temperature is 25 °C, is the reading of the resistance thermometer higher or lower than 25 °C? Explain.',
       r'若 $R$ 為線性，25 °C 時 $R$ 應為 %s $\Omega$，但實際只有 109.6 $\Omega$ (1)，所以讀數低於 25 °C（讀數為 %s °C）(1)' % (sf(Rlin25, 4), sf(r25)),
       r'If $R$ were linear it would be %s $\Omega$ at 25 °C, but it is only 109.6 $\Omega$ (1), so the reading is lower than 25 °C (it reads %s °C) (1)' % (sf(Rlin25, 4), sf(r25)), '1+1'),
     P(1, 2, r'在 0 °C 至 100 °C 之間，在哪一個溫度附近，這溫度計的讀數與真正溫度相差最大？', r'Between 0 °C and 100 °C, near which temperature does the reading differ most from the actual temperature?',
       r'約 50 °C（兩固定點正中附近）(1)', r'About 50 °C (near the middle of the two fixed points) (1)', '1')],
    **figs(table, [(('溫度 / °C', 'Temperature / °C'), [str(t) for t in tb_]), (('$R$ / $\\Omega$', '$R$ / $\\Omega$'), ['%.1f' % r for r in Rb])], hw=2.8, cw=1.5)))
assert sf(r50) == '49.0'

# CS6 中
p0_, p1_, q0, q1, Lp, Lq_act = 3.0, 23.0, 4.0, 20.0, 14.0, 12.5
th = (Lp - p0_) / (p1_ - p0_) * 100
Lq = q0 + th / 100 * (q1 - q0)
tq = (Lq_act - q0) / (q1 - q0) * 100
Q.append(sq(2,
    r'水銀溫度計 P 的 $L_0=3.0$ cm、$L_{100}=23.0$ cm；酒精溫度計 Q 的 $L_0=4.0$ cm、$L_{100}=20.0$ cm。兩者刻度均勻。把兩者放進同一杯水中，P 的液柱長 14.0 cm。',
    r'Mercury thermometer P has $L_0=3.0$ cm and $L_{100}=23.0$ cm; alcohol thermometer Q has $L_0=4.0$ cm and $L_{100}=20.0$ cm. Both have uniform scales. Both are put into the same cup of water and the column of P is 14.0 cm long.',
    [P(2, 3, r'求 P 的讀數。', r'Find the reading of P.',
       r'$\dfrac{14.0-3.0}{20.0}\times100$ (1M) $=%s$ °C (1A)' % sf(th), r'$\dfrac{14.0-3.0}{20.0}\times100$ (1M) $=%s$ °C (1A)' % sf(th), '1M+1A'),
     P(2, 3, r'若 Q 的讀數與 P 相同，Q 的液柱應長多少？', r'If Q gave the same reading as P, how long would the column of Q be?',
       r'$L=4.0+0.55\times16.0$ (1M) $=%s$ cm (1A)' % sf(Lq), r'$L=4.0+0.55\times16.0$ (1M) $=%s$ cm (1A)' % sf(Lq), '1M+1A'),
     P(2, 3, r'實際上 Q 的液柱長 12.5 cm。求 Q 的讀數，並解釋為何與 P 不同。', r'In fact the column of Q is 12.5 cm long. Find the reading of Q and explain why it differs from that of P.',
       r'$\dfrac{12.5-4.0}{16.0}\times100=%s$ °C (1A)；水銀和酒精的體積隨溫度改變的方式不同（並非同樣線性）(1)' % sf(tq),
       r'$\dfrac{12.5-4.0}{16.0}\times100=%s$ °C (1A); mercury and alcohol do not expand with temperature in the same (linear) way (1)' % sf(tq), '1A+1')]))

# CS7 易
w0, w1, tb2 = -10, 140, 36.0
k = (w1 - w0) / 100
wr = w0 + k * tb2
Q.append(sq(1,
    r'一支溫度計刻有均勻的 W 刻度，在冰點讀 −10 W，在汽點讀 140 W。',
    r'A thermometer has a uniform W scale. It reads −10 W at the ice point and 140 W at the steam point.',
    [P(2, 3, r'溫度為 36.0 °C 時，它的讀數是多少？', r'What does it read at 36.0 °C?',
       r'每 1 °C 對應 1.5 W (1M)；$-10+1.5\times36.0=%s$ W (1A)' % sf(wr), r'1 °C corresponds to 1.5 W (1M); $-10+1.5\times36.0=%s$ W (1A)' % sf(wr), '1M+1A'),
     P(1, 2, r'溫度升高 1.5 °C 時，讀數改變多少？', r'By how much does the reading change when the temperature rises by 1.5 °C?',
       r'$1.5\times1.5=%s$ W (1A)' % sf(1.5 * k), r'$1.5\times1.5=%s$ W (1A)' % sf(1.5 * k), '1A'),
     P(1, 2, r'在甚麼溫度時讀數為 0 W？', r'At what temperature is the reading 0 W?',
       r'$\dfrac{10}{1.5}=%s$ °C (1A)' % sf(10 / k), r'$\dfrac{10}{1.5}=%s$ °C (1A)' % sf(10 / k), '1A')]))

# CS8 中
e1, e50, rd2 = 4.25, 2.00, 60.0
r50 = e50 / e1 * 100
e60 = rd2 / 100 * e1
Q.append(sq(2,
    r'一個熱電偶溫度計的冷接點保持在 0 °C。電動勢在冰點為 0 mV，在汽點為 4.25 mV，溫度計假設電動勢隨溫度線性改變。以標準氣體溫度計量度，熱接點在 50 °C 時電動勢實際為 2.00 mV。',
    r'The cold junction of a thermocouple thermometer is kept at 0 °C. The e.m.f. is 0 mV at the ice point and 4.25 mV at the steam point, and the thermometer assumes that the e.m.f. varies linearly with temperature. Measured with a standard gas thermometer, the e.m.f. is actually 2.00 mV when the hot junction is at 50 °C.',
    [P(2, 3, r'真正溫度為 50 °C 時，熱電偶溫度計的讀數是多少？', r'What does the thermocouple thermometer read when the actual temperature is 50 °C?',
       r'$\dfrac{2.00}{4.25}\times100$ (1M) $=%s$ °C (1A)' % sf(r50), r'$\dfrac{2.00}{4.25}\times100$ (1M) $=%s$ °C (1A)' % sf(r50), '1M+1A'),
     P(2, 3, r'熱電偶溫度計讀 60.0 °C。求電動勢。', r'The thermocouple thermometer reads 60.0 °C. Find the e.m.f.',
       r'$0.600\times4.25$ (1M) $=%s$ mV (1A)' % sf(e60), r'$0.600\times4.25$ (1M) $=%s$ mV (1A)' % sf(e60), '1M+1A'),
     P(1, 2, r'電動勢與溫度的線圖在 0 °C 至 100 °C 之間是直線嗎？由題目數據說明。', r'Is the graph of e.m.f. against temperature a straight line between 0 °C and 100 °C? Use the data to explain.',
       r'不是；若為直線，50 °C 時應為 2.125 mV，但實際只有 2.00 mV (1)', r'No; if it were straight the e.m.f. at 50 °C would be 2.125 mV, but it is only 2.00 mV (1)', '1')]))

# CS9 難 表
R0, R1, L0, L1, rx, ry, tg = 20.0, 28.0, 2.0, 22.0, 40.0, 44.0, 42.0
Rk = R0 + rx / 100 * (R1 - R0)
Lk = L0 + ry / 100 * (L1 - L0)
Q.append(sq(3,
    r'電阻溫度計 X 和液柱溫度計 Y 都以冰點及汽點定標，刻度均勻。下表列出它們的定標數據。把兩者放進水浴 K 中，X 讀 40.0 °C，Y 讀 44.0 °C。',
    r'A resistance thermometer X and a liquid-in-glass thermometer Y are both calibrated at the ice and steam points with uniform scales. The table lists their calibration data. Both are put into water bath K; X reads 40.0 °C and Y reads 44.0 °C.',
    [P(2, 3, r'求 X 在水浴 K 中的電阻及 Y 的液柱長度。', r'Find the resistance of X and the column length of Y in bath K.',
       r'$R=20.0+0.400\times8.0=%s\ \Omega$ (1A)；$L=2.0+0.440\times20.0=%s$ cm (1A)' % (sf(Rk), sf(Lk)),
       r'$R=20.0+0.400\times8.0=%s\ \Omega$ (1A); $L=2.0+0.440\times20.0=%s$ cm (1A)' % (sf(Rk), sf(Lk)), '1A+1A'),
     P(1, 2, r'一支標準氣體溫度計顯示水浴 K 為 42.0 °C。X 和 Y 的讀數各是偏高還是偏低？', r'A standard gas thermometer shows that bath K is at 42.0 °C. Is the reading of each of X and Y too high or too low?',
       r'X 偏低，Y 偏高（兩者都要答對）(1)', r'X is too low and Y is too high (both needed) (1)', '1'),
     P(2, 3, r'一名學生說：「若把水浴加熱至沸騰（標準大氣壓），X 的讀數仍然會比 Y 低 4 °C。」評論這說法。', r'A student says, “If the bath is heated until it boils (at standard atmospheric pressure), X will still read 4 °C lower than Y.” Comment on this statement.',
       r'說法錯誤 (1)；汽點是兩者的定標點，在 100 °C 時兩者的讀數都是 100 °C (1)', r'The statement is wrong (1); the steam point is a calibration point of both, so both read 100 °C there (1)', '1+1')],
    **figs(table, [(('', ''), [('冰點', 'ice point'), ('汽點', 'steam point')]),
                   (('X 的電阻 / $\\Omega$', 'Resistance of X / $\\Omega$'), ['20.0', '28.0']),
                   (('Y 的液柱長度 / cm', 'Column length of Y / cm'), ['2.0', '22.0'])], hw=4.4, cw=2.1, rh=0.68)))

# CS10 難
th = 45
pr = 20 + th
qr = 0.5 * th
teq = -20 / 0.5
Q.append(sq(3,
    r'溫度計 P 在冰點讀 20 P、在汽點讀 120 P；溫度計 Q 在冰點讀 0 Q、在汽點讀 50 Q。兩者刻度均勻。',
    r'Thermometer P reads 20 P at the ice point and 120 P at the steam point; thermometer Q reads 0 Q at the ice point and 50 Q at the steam point. Both scales are uniform.',
    [P(2, 3, r'P 讀 65 P 時，溫度是多少 °C？此時 Q 的讀數是多少？', r'When P reads 65 P, what is the temperature in °C? What does Q read at this temperature?',
       r'$\theta=65-20=%g$ °C (1A)；Q 讀 $0.5\times45=%s$ Q (1A)' % (th, sf(qr)), r'$\theta=65-20=%g$ °C (1A); Q reads $0.5\times45=%s$ Q (1A)' % (th, sf(qr)), '1A+1A'),
     P(2, 3, r'證明在任何溫度，P 的讀數都比 Q 讀數的兩倍大 20。', r'Show that at any temperature, the reading of P is 20 more than twice the reading of Q.',
       r'P $=20+\theta$，Q $=0.5\theta$ (1M)；所以 P $-2$Q $=20+\theta-\theta=20$ (1)', r'P $=20+\theta$ and Q $=0.5\theta$ (1M); so P $-$ 2Q $=20+\theta-\theta=20$ (1)', '1M+1'),
     P(2, 3, r'在甚麼溫度時，兩支溫度計的讀數數值相同？', r'At what temperature do the two thermometers show the same number?',
       r'$20+\theta=0.5\theta$ (1M)，$\theta=%g$ °C（讀數為 −20）(1A)' % teq, r'$20+\theta=0.5\theta$ (1M), $\theta=%g$ °C (reading −20) (1A)' % teq, '1M+1A')]))

# ---------------- conv S ----------------
x0, x1, xr = 30, 130, 72
th = (xr - x0) / (x1 - x0) * 100
Q.append(s(1, 2, 3,
    r'一支溫度計刻有均勻的 X 刻度，在冰點讀 30 X，在汽點讀 130 X。它讀 72 X 時，溫度是多少 °C？',
    r'A thermometer has a uniform X scale. It reads 30 X at the ice point and 130 X at the steam point. What is the temperature in °C when it reads 72 X?',
    r'$\theta=\dfrac{72-30}{130-30}\times100$ (1M) $=%s$ °C (1A)' % sf(th), r'$\theta=\dfrac{72-30}{130-30}\times100$ (1M) $=%s$ °C (1A)' % sf(th)))
y0, y1, th = -5, 95, 60
Q.append(s(1, 2, 3,
    r'一支溫度計刻有均勻的 Y 刻度，在冰點讀 −5 Y，在汽點讀 95 Y。溫度為 60 °C 時，它的讀數是多少？',
    r'A thermometer has a uniform Y scale. It reads −5 Y at the ice point and 95 Y at the steam point. What does it read at 60 °C?',
    r'每 1 °C 對應 1 Y (1M)；$-5+60=%g$ Y (1A)' % (y0 + th), r'1 °C corresponds to 1 Y (1M); $-5+60=%g$ Y (1A)' % (y0 + th)))
R0, R1, Rx = 50.0, 65.0, 57.2
rd = (Rx - R0) / (R1 - R0) * 100
Q.append(s(2, 2, 3,
    r'一個電阻溫度計在冰點的電阻為 50.0 $\Omega$，在汽點為 65.0 $\Omega$，並假設電阻隨溫度線性改變而刻度。在真正溫度為 50 °C 時，電阻為 57.2 $\Omega$。求此時溫度計的讀數。',
    r'A resistance thermometer has a resistance of 50.0 $\Omega$ at the ice point and 65.0 $\Omega$ at the steam point, and its scale assumes that the resistance varies linearly with temperature. At an actual temperature of 50 °C its resistance is 57.2 $\Omega$. Find the reading of the thermometer at this moment.',
    r'$\dfrac{57.2-50.0}{65.0-50.0}\times100$ (1M) $=%s$ °C (1A)' % sf(rd), r'$\dfrac{57.2-50.0}{65.0-50.0}\times100$ (1M) $=%s$ °C (1A)' % sf(rd)))
pL0, pL1, qL0, qL1, pL = 2.0, 17.0, 3.5, 23.5, 8.0
th = (pL - pL0) / (pL1 - pL0) * 100
qL = qL0 + th / 100 * (qL1 - qL0)
Q.append(s(2, 2, 3,
    r'溫度計 P 的 $L_0=2.0$ cm、$L_{100}=17.0$ cm；溫度計 Q 的 $L_0=3.5$ cm、$L_{100}=23.5$ cm，兩者刻度均勻。P 的液柱長 8.0 cm 時，若 Q 在同一溫度下讀數與 P 相同，Q 的液柱長多少？',
    r'Thermometer P has $L_0=2.0$ cm and $L_{100}=17.0$ cm; thermometer Q has $L_0=3.5$ cm and $L_{100}=23.5$ cm. Both have uniform scales. When the column of P is 8.0 cm long, how long is the column of Q at the same temperature if Q gives the same reading as P?',
    r'$\theta=\dfrac{8.0-2.0}{15.0}\times100=%g$ °C (1M)；$L=3.5+0.40\times20.0=%s$ cm (1A)' % (th, sf(qL)),
    r'$\theta=\dfrac{8.0-2.0}{15.0}\times100=%g$ °C (1M); $L=3.5+0.40\times20.0=%s$ cm (1A)' % (th, sf(qL))))
x0, x1 = 10, 210
k = (x1 - x0) / 100
th = x0 / (3 - k)
Q.append(s(2, 2, 3,
    r'一支溫度計刻有均勻的 X 刻度，在冰點讀 10 X，在汽點讀 210 X。在甚麼溫度時，它以 X 表示的讀數是以 °C 表示數值的 3 倍？',
    r'A thermometer has a uniform X scale. It reads 10 X at the ice point and 210 X at the steam point. At what temperature is its reading in X three times the temperature in °C?',
    r'$X=10+2\theta=3\theta$ (1M)，$\theta=%g$ °C (1A)' % th, r'$X=10+2\theta=3\theta$ (1M), $\theta=%g$ °C (1A)' % th))
R0, R1, rd = 3.20, 0.40, 25
R = R0 - rd / 100 * (R0 - R1)
Q.append(s(2, 2, 3,
    r'一個熱敏電阻溫度計在冰點的電阻為 3.20 k$\Omega$，在汽點為 0.40 k$\Omega$，並假設電阻隨溫度線性改變而刻度。溫度計讀 25 °C 時，熱敏電阻的電阻是多少？',
    r'A thermistor thermometer has a resistance of 3.20 k$\Omega$ at the ice point and 0.40 k$\Omega$ at the steam point, and its scale assumes that the resistance varies linearly with temperature. What is the resistance of the thermistor when the thermometer reads 25 °C?',
    r'$R=3.20-0.25\times(3.20-0.40)$ (1M) $=%s$ k$\Omega$ (1A)' % sf(R), r'$R=3.20-0.25\times(3.20-0.40)$ (1M) $=%s$ k$\Omega$ (1A)' % sf(R)))
a0, a1, b0, b1 = 10, 110, -30, 170
ka, kb = (a1 - a0) / 100, (b1 - b0) / 100
th = (a0 - b0) / (kb - ka)
rr = a0 + ka * th
Q.append(s(3, 3, 4,
    r'溫度計 A 在冰點讀 10 A、在汽點讀 110 A；溫度計 B 在冰點讀 −30 B、在汽點讀 170 B，兩者刻度均勻。在甚麼溫度時兩者的讀數數值相同？那時的讀數是多少？',
    r'Thermometer A reads 10 A at the ice point and 110 A at the steam point; thermometer B reads −30 B at the ice point and 170 B at the steam point. Both scales are uniform. At what temperature do they show the same number, and what is that reading?',
    r'A $=10+\theta$，B $=-30+2\theta$ (1M)；$10+\theta=-30+2\theta$，$\theta=%g$ °C (1A)；讀數 $=%g$ (1A)' % (th, rr),
    r'A $=10+\theta$, B $=-30+2\theta$ (1M); $10+\theta=-30+2\theta$, $\theta=%g$ °C (1A); reading $=%g$ (1A)' % (th, rr)))

# =====================================================================
# 課題 design：溫度計的設計
# =====================================================================
T = 'design'

# D1 易
Q.append(mc(1,
    r'下列哪一項改動可以提高液柱溫度計的靈敏度（每 1 °C 液柱移動較長的距離）？',
    r'Which of the following changes would increase the sensitivity of a liquid-in-glass thermometer (so that the column moves a longer distance for each 1 °C)?',
    ('用較幼的毛細管', 'using a narrower capillary bore'),
    [('用較厚的玻璃泡壁', 'using a thicker glass wall for the bulb'), ('用較小的玻璃泡', 'using a smaller bulb'), ('用較短的玻璃管', 'using a shorter glass tube')], 'D',
    r'液體膨脹的體積相同時，毛細管愈幼，液柱移動愈長，靈敏度愈高。較小的玻璃泡液體較少，膨脹體積較小，靈敏度降低；玻璃壁厚度只影響反應快慢；管長只影響量程。',
    r'For the same increase in volume, a narrower bore gives a longer movement of the column, so the sensitivity is higher. A smaller bulb holds less liquid and expands less, lowering the sensitivity; wall thickness affects only how fast it responds; tube length affects only the range.'))

# D2 易
Q.append(mc(1,
    r'在南極洲，氣溫可低至 −60 °C。為甚麼量度那裏的氣溫時要用酒精溫度計而不用水銀溫度計？（水銀的凝固點約為 −39 °C，酒精的凝固點約為 −114 °C。）',
    r'In Antarctica the air temperature can fall to −60 °C. Why is an alcohol thermometer, rather than a mercury thermometer, used to measure the air temperature there? (The freezing point of mercury is about −39 °C and that of alcohol is about −114 °C.)',
    ('水銀在 −60 °C 已凝固，不能隨溫度膨脹或收縮', 'Mercury is solid at −60 °C and cannot expand or contract with temperature'),
    [('酒精是不透明的，容易看見', 'Alcohol is opaque and easy to see'), ('水銀在低溫時會沸騰', 'Mercury boils at low temperatures'), ('酒精溫度計反應較慢，讀數較穩定', 'An alcohol thermometer responds more slowly, so the reading is steadier')], 'A',
    r'−60 °C 低於水銀的凝固點 −39 °C，水銀會凝固，不能作測溫液體；酒精在 −114 °C 才凝固，仍是液體。B：酒精是無色透明的，要加顏料；C：低溫不會令液體沸騰；D：反應慢不是優點。',
    r'−60 °C is below the freezing point of mercury (−39 °C), so mercury would solidify; alcohol freezes only at −114 °C and stays liquid. B: alcohol is colourless and needs a dye; C: low temperatures do not make a liquid boil; D: a slow response is not an advantage.'))

# D3 易
Q.append(mc(1,
    r'臨床溫度計的玻璃泡上方有一個收縮處。它的作用是甚麼？',
    r'A clinical thermometer has a constriction just above the bulb. What is its purpose?',
    ('把溫度計從口中取出後，阻止水銀流回玻璃泡，令讀數保持不變', 'to stop the mercury flowing back into the bulb after the thermometer is taken out of the mouth, so that the reading stays'),
    [('令溫度計更快達到熱平衡', 'to make the thermometer reach thermal equilibrium faster'), ('擴大溫度計的量程', 'to increase the range of the thermometer'), ('防止玻璃泡破裂', 'to prevent the bulb from breaking')], 'C',
    r'溫度計從口中取出後，玻璃泡內的水銀冷卻收縮，水銀柱在收縮處斷開，上面的水銀留在管內，所以可以慢慢讀數。使用前要把水銀甩回玻璃泡。',
    r'When the thermometer is taken out, the mercury in the bulb cools and contracts. The thread breaks at the constriction and the mercury above stays in the tube, so the reading can be taken later. The mercury must be shaken back before the next use.'))

# D4 易
Q.append(mc(1,
    r'為甚麼一些溫度計的玻璃泡壁造得很薄？',
    r'Why are the glass walls of the bulbs of some thermometers made very thin?',
    ('令熱較快傳到液體，溫度計反應較快', 'so that heat is conducted to the liquid faster and the thermometer responds faster'),
    [('令每 1 °C 的液柱移動較長', 'so that the column moves farther for each 1 °C'), ('令溫度計可量度較高的溫度', 'so that the thermometer can measure higher temperatures'), ('令液體不易凝固', 'so that the liquid does not freeze easily')], 'B',
    r'玻璃是熱的不良導體，泡壁薄可以令熱較快傳到液體，溫度計較快達到熱平衡。靈敏度主要由玻璃泡大小和毛細管粗幼決定；量程由液體的凝固點和沸點決定。',
    r'Glass is a poor conductor of heat, so a thin wall lets heat reach the liquid faster and the thermometer reaches thermal equilibrium sooner. Sensitivity depends mainly on bulb size and bore width; the range depends on the freezing and boiling points of the liquid.'))

# D5 易
Q.append(mc(1,
    r'臨床溫度計的刻度只由 35 °C 至 42 °C。這樣設計主要是為了甚麼？',
    r'The scale of a clinical thermometer runs only from 35 °C to 42 °C. What is the main reason for this design?',
    ('令每 1 °C 佔較長的刻度，可以讀到 0.1 °C', 'so that each 1 °C takes up a longer part of the scale and readings to 0.1 °C can be made'),
    [('令水銀不會凝固', 'so that the mercury does not freeze'), ('令溫度計反應較快', 'so that the thermometer responds faster'), ('令收縮處可以發揮作用', 'so that the constriction can work')], 'C',
    r'人體溫度只在約 35 °C 至 42 °C 之間變化，量程窄，在一支不太長的溫度計上每 1 °C 也可以佔很長的距離，所以可以準確讀到 0.1 °C。',
    r'Body temperature only varies between about 35 °C and 42 °C. With such a narrow range, each 1 °C can take up a long distance on a thermometer of reasonable length, so readings to 0.1 °C are possible.'))

# D6 中
sep, ratio = 18.0, 2 / 3
new = sep / ratio
Q.append(mc(2,
    r'一支液柱溫度計的 0 °C 與 100 °C 記號相距 18.0 cm。若改用截面面積為原來 $\frac{2}{3}$ 的毛細管，而玻璃泡和液體都不變，新溫度計的 0 °C 與 100 °C 記號相距多遠？',
    r'The 0 °C and 100 °C marks of a liquid-in-glass thermometer are 18.0 cm apart. If a capillary tube with $\frac{2}{3}$ of the original cross-sectional area is used, with the same bulb and liquid, how far apart are the 0 °C and 100 °C marks of the new thermometer?',
    sf(new) + ' cm', [sf(sep * ratio) + ' cm', sf(sep) + ' cm', sf(sep / ratio ** 2) + ' cm'], 'D',
    r'液體膨脹的體積相同，液柱長度與截面面積成反比：$18.0\div\frac{2}{3}=%s$ cm。A：誤以為成正比；B：以為不變；C：把面積比例平方。' % sf(new),
    r'The increase in volume is the same, so the column length is inversely proportional to the cross-sectional area: $18.0\div\frac{2}{3}=%s$ cm. A: taken as directly proportional; B: assumed unchanged; C: the area ratio squared.' % sf(new)))

# D7 中
sep = 12.0
new = sep * 4
Q.append(mc(2,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 12.0 cm。若玻璃泡不變，而毛細管的直徑減為原來的一半，0 °C 與 100 °C 記號會相距多遠？',
    r'The 0 °C and 100 °C marks of a thermometer are 12.0 cm apart. If the bulb is unchanged but the diameter of the capillary bore is halved, how far apart will the 0 °C and 100 °C marks be?',
    sf(new) + ' cm', [sf(sep * 2) + ' cm', sf(sep / 2, 2) + ' cm', sf(sep / 4, 2) + ' cm'], 'B',
    r'直徑減半，截面面積變為 $\frac{1}{4}$；膨脹體積相同，液柱長度變為 4 倍：$4\times12.0=%s$ cm。A：誤以為長度與直徑成反比；C、D：誤以為成正比。' % sf(new),
    r'Halving the diameter makes the cross-sectional area $\frac{1}{4}$; for the same volume increase the column is 4 times as long: $4\times12.0=%s$ cm. A: length wrongly taken as inversely proportional to diameter; C, D: taken as directly proportional.' % sf(new)))

# D8 中
Q.append(mc(2,
    r'兩支液柱溫度計 P 和 Q 用同一種液體。Q 的玻璃泡容積是 P 的兩倍，Q 的毛細管截面面積也是 P 的兩倍。下列哪一項正確？',
    r'Two liquid-in-glass thermometers P and Q use the same liquid. The bulb volume of Q is twice that of P, and the cross-sectional area of the bore of Q is also twice that of P. Which of the following is correct?',
    ('兩者的靈敏度相同（每 1 °C 液柱移動的距離相同）', 'They have the same sensitivity (the column moves the same distance per 1 °C)'),
    [('Q 的靈敏度是 P 的兩倍', 'Q is twice as sensitive as P'), ('Q 的靈敏度是 P 的四倍', 'Q is four times as sensitive as P'), ('Q 的靈敏度是 P 的一半', 'Q is half as sensitive as P')], 'A',
    r'每 1 °C 液柱移動的距離 $\propto\dfrac{\text{玻璃泡容積}}{\text{截面面積}}$。兩者都加倍，比例不變，靈敏度相同。B 只考慮玻璃泡；C 把兩個因素相乘；D 只考慮截面面積。',
    r'The distance moved per 1 °C $\propto\dfrac{\text{bulb volume}}{\text{bore area}}$. Both are doubled, so the ratio and the sensitivity are unchanged. B considers only the bulb; C multiplies the two factors; D considers only the bore area.'))

# D9 中
sep, rd = 25.0, 0.1
dt = rd / (sep / 100)
Q.append(mc(2,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 25.0 cm，刻度均勻。若可以讀到液柱頂位置最接近的 1 mm，這支溫度計最少可以分辨多少溫度改變？',
    r'The 0 °C and 100 °C marks of a thermometer with a uniform scale are 25.0 cm apart. If the position of the column top can be read to the nearest 1 mm, what is the smallest temperature change this thermometer can distinguish?',
    sf(dt, 1) + C, ['0.25' + C, '4' + C, '2.5' + C], 'C',
    r'每 1 °C 對應 $\dfrac{25.0}{100}=0.25$ cm $=2.5$ mm；1 mm 對應 $\dfrac{1}{2.5}=%s$ °C。A：以為 1 mm 對應 0.25 °C（把 0.25 cm 當作溫度）；B：1 mm 換算錯誤；D：把 2.5 mm 當作答案。' % sf(dt, 1),
    r'Each 1 °C corresponds to $\dfrac{25.0}{100}=0.25$ cm $=2.5$ mm; 1 mm corresponds to $\dfrac{1}{2.5}=%s$ °C. A: 0.25 cm taken as a temperature; B: conversion of 1 mm wrong; D: 2.5 mm given as the answer.' % sf(dt, 1)))

# D10 中
sep, top = 20.0, 26.0
tmax = top / (sep / 100)
Q.append(mc(2,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 20.0 cm，刻度均勻。毛細管的頂端在 0 °C 記號以上 26.0 cm。這支溫度計最高可量度多少度？',
    r'The 0 °C and 100 °C marks of a thermometer with a uniform scale are 20.0 cm apart. The top of the capillary bore is 26.0 cm above the 0 °C mark. What is the highest temperature this thermometer can measure?',
    sf(tmax) + C, [sf(100 + top) + C, sf(sep / top * 100) + C, sf(100 + top - sep, 3) + C], 'A',
    r'每 1 °C 對應 0.20 cm；26.0 cm 對應 $\dfrac{26.0}{0.20}=%s$ °C。B：把 26.0 cm 當作 26 °C 加上 100 °C；C：比例倒轉；D：以為 100 °C 以上每 1 cm 對應 1 °C。' % sf(tmax),
    r'Each 1 °C corresponds to 0.20 cm; 26.0 cm corresponds to $\dfrac{26.0}{0.20}=%s$ °C. B: 26.0 cm taken as 26 °C above 100 °C; C: ratio inverted; D: 1 cm above the 100 °C mark taken as 1 °C.' % sf(tmax)))

# D11 中 判斷
Q.append(mcst(2,
    r'下列哪些有關水銀溫度計和酒精溫度計的敍述正確？\par (1) 每升高 1 °C，酒精膨脹的比例比水銀大，所以在大小相同的溫度計中酒精液柱移動較長。\par (2) 水銀不透明，液柱容易看見。\par (3) 酒精溫度計適合量度沸水的溫度。',
    r'Which of the following statements about mercury and alcohol thermometers are correct?\par (1) Alcohol expands by a larger fraction than mercury for each 1 °C rise, so in thermometers of the same size the alcohol column moves farther.\par (2) Mercury is opaque, so the column is easy to see.\par (3) An alcohol thermometer is suitable for measuring the temperature of boiling water.',
    '12', ['1', '2', '123'],
    r'(1) 酒精的膨脹比水銀明顯，靈敏度較高。(2) 水銀是銀色不透明的液體，容易看見；酒精要加顏料。(3) 錯：酒精約在 78 °C 沸騰，不能量度 100 °C。',
    r'(1) Alcohol expands much more than mercury, giving higher sensitivity. (2) Mercury is a shiny opaque liquid and easy to see; alcohol needs a dye. (3) Wrong: alcohol boils at about 78 °C, so it cannot measure 100 °C.'))

# D12 中
Q.append(mc(2,
    r'一名工程師要設計一支液柱溫度計，要求靈敏度高而且反應快。下列哪一個設計最合適？',
    r'An engineer wants to design a liquid-in-glass thermometer that is both highly sensitive and quick to respond. Which of the following designs is the most suitable?',
    ('薄壁玻璃泡，毛細管很幼', 'a thin-walled bulb with a very narrow bore'),
    [('厚壁玻璃泡，毛細管很粗', 'a thick-walled bulb with a wide bore'), ('厚壁玻璃泡，毛細管很幼', 'a thick-walled bulb with a very narrow bore'), ('薄壁玻璃泡，毛細管很粗', 'a thin-walled bulb with a wide bore')], 'D',
    r'毛細管幼：同樣的膨脹令液柱移動較長，靈敏度高。泡壁薄：熱較快傳到液體，反應快。A 兩者都不合；B 反應慢；C 靈敏度低。',
    r'A narrow bore makes the column move farther for the same expansion (high sensitivity). A thin wall lets heat reach the liquid quickly (fast response). A fails both; B responds slowly; C has low sensitivity.'))

# D13 中
Q.append(mc(2,
    r'一名護士用臨床溫度計量得第一名病人的體溫為 38.5 °C。她沒有把水銀甩回玻璃泡，便用同一支溫度計量度第二名病人（真正體溫為 36.8 °C）。溫度計的讀數會是多少？',
    r'A nurse measures the temperature of a first patient as 38.5 °C with a clinical thermometer. Without shaking the mercury back into the bulb, she uses the same thermometer on a second patient whose actual temperature is 36.8 °C. What will the thermometer read?',
    ('38.5 °C', '38.5 °C'),
    [('36.8 °C', '36.8 °C'), ('37.7 °C', '37.7 °C'), ('35.0 °C', '35.0 °C')], 'B',
    r'收縮處阻止水銀流回玻璃泡，所以水銀柱仍停在 38.5 °C。第二名病人體溫較低，水銀不會上升，也不會下降，讀數仍是 38.5 °C。C：兩個體溫的平均值；D：刻度最低值。',
    r'The constriction stops the mercury from flowing back, so the thread stays at 38.5 °C. The second patient is cooler, so the mercury neither rises nor falls: the reading is still 38.5 °C. C: the average of the two; D: the lowest value on the scale.'))

# D14 難
need, lo, hi = 2.0, -10, 110
Lmin = (hi - lo) * need / 10
Q.append(mc(3,
    r'一支溫度計要量度 −10 °C 至 110 °C，而且每 1 °C 最少要佔 2.0 mm 的刻度。刻度部分最少要有多長？',
    r'A thermometer is to measure from −10 °C to 110 °C, and each 1 °C must take up at least 2.0 mm of the scale. What is the minimum length of the scale?',
    sf(Lmin) + ' cm', [sf(hi * need / 10) + ' cm', sf(100 * need / 10) + ' cm', sf((hi - lo) * need / 100) + ' cm'], 'C',
    r'量程為 $110-(-10)=120$ °C；長度 $=120\times2.0=240$ mm $=%s$ cm。A：只計 0 °C 至 110 °C；B：只計 100 °C；D：mm 換算 cm 時錯了 10 倍。' % sf(Lmin),
    r'The range is $110-(-10)=120$ °C; length $=120\times2.0=240$ mm $=%s$ cm. A: only 0 °C to 110 °C counted; B: only 100 °C counted; D: mm-to-cm conversion wrong by a factor of 10.' % sf(Lmin)))

# D15 難
sep, vb, dd = 10.0, 1.5, 0.8
new = sep * vb / dd ** 2
Q.append(mc(3,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 10.0 cm。新設計把玻璃泡容積增至原來的 1.5 倍，並把毛細管直徑減至原來的 0.8 倍，液體不變。新溫度計的 0 °C 與 100 °C 記號相距多遠？',
    r'The 0 °C and 100 °C marks of a thermometer are 10.0 cm apart. A new design increases the bulb volume to 1.5 times the original and reduces the bore diameter to 0.8 times the original, using the same liquid. How far apart are the 0 °C and 100 °C marks of the new thermometer?',
    sf(new) + ' cm', [sf(sep * vb / dd) + ' cm', sf(sep * vb * dd ** 2) + ' cm', sf(sep * vb) + ' cm'], 'A',
    r'液柱長度 $\propto\dfrac{\text{玻璃泡容積}}{\text{截面面積}}$，截面面積 $\propto$ 直徑$^2$：$10.0\times\dfrac{1.5}{0.8^2}=%s$ cm。B：用直徑而非面積；C：把面積比例乘了；D：漏了毛細管的改變。' % sf(new),
    r'Column length $\propto\dfrac{\text{bulb volume}}{\text{bore area}}$ and area $\propto$ diameter$^2$: $10.0\times\dfrac{1.5}{0.8^2}=%s$ cm. B: diameter used instead of area; C: area ratio multiplied; D: change of bore ignored.' % sf(new)))

# D16 難 判斷
Q.append(mcst(3,
    r'電子溫度計以一個細小的熱敏電阻作探頭。下列哪些是正確的？\par (1) 熱敏電阻的電阻隨溫度改變並不線性，所以溫度計的電路要在多於兩個溫度定標才能在整個量程內準確。\par (2) 探頭的質量很小，所以反應很快。\par (3) 讀數可以直接輸入數據記錄器作連續記錄。',
    r'An electronic thermometer uses a tiny thermistor as its probe. Which of the following are correct?\par (1) The resistance of a thermistor does not vary linearly with temperature, so the circuit must be calibrated at more than two temperatures to be accurate over the whole range.\par (2) The probe has a very small mass, so it responds quickly.\par (3) The readings can be fed directly into a data-logger for continuous recording.',
    '123', ['12', '13', '23'],
    r'(1) 熱敏電阻很不線性，只用兩個固定點作線性定標，中間溫度誤差很大，所以要多點定標。(2) 質量小，熱容量小，很快達到熱平衡。(3) 輸出是電訊號，可以接駁數據記錄器。',
    r'(1) A thermistor is highly non-linear; linear calibration at two fixed points gives large errors in between, so more calibration points are needed. (2) Small mass means small heat capacity, so it reaches thermal equilibrium quickly. (3) The output is electrical and can be connected to a data-logger.'))

# ---------------- design SQ ----------------
# DS1 中 圖：截面
sepP = 10.0
sepQ = sepP / 4
Q.append(sq(2,
    r'溫度計 P 和 Q 的玻璃泡相同，載有相同的液體。下圖顯示它們毛細管的截面（放大圖）：Q 的毛細管直徑是 P 的兩倍。',
    r'Thermometers P and Q have identical bulbs containing the same liquid. The figure shows the cross-sections of their capillary bores (enlarged): the bore diameter of Q is twice that of P.',
    [P(2, 3, r'哪一支溫度計的靈敏度較高？解釋你的答案。', r'Which thermometer is more sensitive? Explain your answer.',
       r'P (1)。溫度升高相同時，兩者液體膨脹的體積相同；P 的毛細管較幼，液柱移動較長 (1)。', r'P (1). For the same temperature rise the liquids expand by the same volume; the bore of P is narrower, so its column moves farther (1).', '1+1'),
     P(2, 3, r'P 的 0 °C 與 100 °C 記號相距 10.0 cm。求 Q 的 0 °C 與 100 °C 記號的距離。', r'The 0 °C and 100 °C marks of P are 10.0 cm apart. Find the distance between the 0 °C and 100 °C marks of Q.',
       r'Q 的截面面積是 P 的 4 倍 (1M)；距離 $=\dfrac{10.0}{4}=%s$ cm (1A)' % sf(sepQ, 2), r'The bore area of Q is 4 times that of P (1M); distance $=\dfrac{10.0}{4}=%s$ cm (1A)' % sf(sepQ, 2), '1M+1A'),
     P(1, 2, r'若兩支溫度計的玻璃管一樣長，寫出 P 的一個缺點。', r'If the glass tubes of the two thermometers are equally long, state one disadvantage of P.',
       r'量程較小／液柱很幼，較難看見（任何一項）(1)', r'Smaller range / the thin thread is harder to see (any one) (1)', '1')],
    **figs(bores)))

# DS2 易 圖：臨床溫度計
Q.append(sq(1,
    r'下圖顯示一支臨床溫度計。',
    r'The figure shows a clinical thermometer.',
    [P(1, 2, r'說明收縮處的作用。', r'State the purpose of the constriction.',
       r'取出溫度計後，水銀柱在收縮處斷開，不能流回玻璃泡，讀數保持不變 (1)', r'After the thermometer is taken out, the mercury thread breaks at the constriction and cannot flow back to the bulb, so the reading stays (1)', '1'),
     P(2, 3, r'一名學生想用這支溫度計量度一杯沸水的溫度。你是否同意？解釋你的答案。', r'A student wants to measure the temperature of a cup of boiling water with this thermometer. Do you agree? Explain your answer.',
       r'不同意 (1)；刻度最高只到 42 °C，100 °C 遠超量程，水銀會膨脹至超出毛細管，可能令溫度計破裂 (1)', r'Disagree (1); the scale only goes up to 42 °C, far below 100 °C, so the mercury would expand beyond the bore and might break the thermometer (1)', '1+1'),
     P(1, 2, r'使用前為甚麼要把溫度計甩幾下？', r'Why should the thermometer be shaken before use?',
       r'把上次留在管內的水銀甩回玻璃泡（否則讀數不會下降）(1)', r'To send the mercury left in the tube from the last use back into the bulb (otherwise the reading cannot fall) (1)', '1')],
    **figs(clinical)))

# DS3 易 表
Q.append(sq(1,
    r'下表列出三種液體的凝固點和沸點（標準大氣壓下）。',
    r'The table lists the freezing points and boiling points (at standard atmospheric pressure) of three liquids.',
    [P(1, 2, r'哪一種液體適合用來量度約 200 °C 的熱油？', r'Which liquid is suitable for measuring hot oil at about 200 °C?',
       r'水銀 (1)', r'Mercury (1)', '1'),
     P(1, 2, r'哪一種液體適合用來量度 −50 °C 的冷凍庫？', r'Which liquid is suitable for measuring a freezer at −50 °C?',
       r'酒精 (1)', r'Alcohol (1)', '1'),
     P(2, 3, r'寫出兩個水不適合作為液柱溫度計測溫液體的原因。', r'State two reasons why water is not suitable as the liquid in a liquid-in-glass thermometer.',
       r'量程窄（0 °C 凝固、100 °C 沸騰）／水在 0 °C 至 4 °C 之間的膨脹不規則／水透明，難以看見／水會沾濕玻璃管（任何兩項）(1+1)', r'Small range (freezes at 0 °C, boils at 100 °C) / water expands irregularly between 0 °C and 4 °C / water is transparent and hard to see / water wets the glass (any two) (1+1)', '1+1')],
    **figs(table, [(('液體', 'Liquid'), [('水銀', 'mercury'), ('酒精', 'alcohol'), ('水', 'water')]),
                   (('凝固點 / °C', 'Freezing point / °C'), ['−39', '−114', '0']),
                   (('沸點 / °C', 'Boiling point / °C'), ['357', '78', '100'])], hw=3.6, cw=1.8)))

# DS4 中
sep, A0, A1_, top = 15.0, 0.020, 0.012, 30.0
k0 = sep / 100
sep1 = sep * A0 / A1_
tmax = top / (sep1 / 100)
Q.append(sq(2,
    r'一支液柱溫度計的 0 °C 與 100 °C 記號相距 15.0 cm，毛細管的截面面積為 0.020 mm$^2$。',
    r'The 0 °C and 100 °C marks of a liquid-in-glass thermometer are 15.0 cm apart, and the cross-sectional area of its bore is 0.020 mm$^2$.',
    [P(1, 2, r'溫度每升高 1 °C，液柱伸長多少？', r'By how much does the column extend for each 1 °C rise?',
       r'$\dfrac{15.0}{100}=%s$ cm (1A)' % sf(k0, 2), r'$\dfrac{15.0}{100}=%s$ cm (1A)' % sf(k0, 2), '1A'),
     P(2, 3, r'若改用截面面積為 0.012 mm$^2$ 的毛細管（玻璃泡和液體不變），0 °C 與 100 °C 記號相距多遠？', r'If a bore of cross-sectional area 0.012 mm$^2$ is used instead (same bulb and liquid), how far apart are the 0 °C and 100 °C marks?',
       r'長度與面積成反比 (1M)；$15.0\times\dfrac{0.020}{0.012}=%s$ cm (1A)' % sf(sep1), r'Length is inversely proportional to area (1M); $15.0\times\dfrac{0.020}{0.012}=%s$ cm (1A)' % sf(sep1), '1M+1A'),
     P(2, 3, r'新溫度計的毛細管頂端在 0 °C 記號以上 30.0 cm。它最高可量度多少度？', r'The top of the bore of the new thermometer is 30.0 cm above the 0 °C mark. What is the highest temperature it can measure?',
       r'每 1 °C 對應 0.25 cm (1M)；$\dfrac{30.0}{0.25}=%s$ °C (1A)' % sf(tmax), r'Each 1 °C corresponds to 0.25 cm (1M); $\dfrac{30.0}{0.25}=%s$ °C (1A)' % sf(tmax), '1M+1A'),
     P(1, 2, r'除改變毛細管外，寫出另一個可以提高靈敏度的方法。', r'Apart from changing the bore, state another way to increase the sensitivity.',
       r'用較大的玻璃泡／用膨脹較大的液體（任何一項）(1)', r'Use a larger bulb / use a liquid that expands more (any one) (1)', '1')]))

assert sf(sep1) == '25.0' and sf(tmax) == '120'

# DS5 易 表：反應時間
tA = ['20', '45', '56', '59', '60', '60']
tB = ['20', '32', '42', '49', '54', '57']
Q.append(sq(1,
    r'兩支溫度計 A 和 B 除玻璃泡壁的厚度外完全相同：A 的泡壁薄，B 的泡壁厚。兩者原本在室溫，在 $t=0$ 時同時放進 60 °C 的熱水中。下表列出它們的讀數。',
    r'Two thermometers A and B are identical except for the thickness of the bulb wall: A has a thin wall and B a thick wall. Both are initially at room temperature and are put into hot water at 60 °C at $t=0$. The table lists their readings.',
    [P(1, 2, r'哪一支溫度計反應較快？', r'Which thermometer responds faster?',
       r'A (1)', r'A (1)', '1'),
     P(2, 3, r'解釋為甚麼泡壁較厚會令溫度計反應較慢。', r'Explain why a thicker bulb wall makes the thermometer respond more slowly.',
       r'玻璃是熱的不良導體 (1)；泡壁厚，熱要較長時間才傳到液體（玻璃本身也要吸收較多熱）(1)', r'Glass is a poor conductor of heat (1); with a thick wall heat takes longer to reach the liquid (and the glass itself absorbs more heat) (1)', '1+1'),
     P(1, 2, r'由表估計 A 在甚麼時候與熱水達到熱平衡。', r'From the table, estimate when A reaches thermal equilibrium with the water.',
       r'約 $t=20$ s（讀數不再改變）(1)', r'At about $t=20$ s (the reading stops changing) (1)', '1'),
     P(1, 2, r'預測等待足夠時間後 B 的讀數。', r'Predict the reading of B after waiting long enough.',
       r'60 °C（與 A 相同）(1)', r'60 °C (the same as A) (1)', '1')],
    **figs(table, [(('時間 $t$ / s', 'Time $t$ / s'), ['0', '5', '10', '15', '20', '25']), (('A 的讀數 / °C', 'Reading of A / °C'), tA), (('B 的讀數 / °C', 'Reading of B / °C'), tB)], hw=3.4, cw=1.0)))

# DS6 中
L0m, L100m, top = 3.0, 18.0, 24.0
k = (L100m - L0m) / 100
tmax = (top - L0m) / k
need = (top - L0m) / 200 * 100
fac = (L100m - L0m) / need
Q.append(sq(2,
    r'一支水銀溫度計的 0 °C 記號在泡頂以上 3.0 cm，100 °C 記號在泡頂以上 18.0 cm。毛細管的頂端在泡頂以上 24.0 cm。',
    r'On a mercury thermometer the 0 °C mark is 3.0 cm above the top of the bulb and the 100 °C mark is 18.0 cm above it. The top of the bore is 24.0 cm above the top of the bulb.',
    [P(2, 3, r'這支溫度計最高可量度多少度？', r'What is the highest temperature this thermometer can measure?',
       r'每 1 °C 對應 0.15 cm (1M)；$\dfrac{24.0-3.0}{0.15}=%s$ °C (1A)' % sf(tmax), r'Each 1 °C corresponds to 0.15 cm (1M); $\dfrac{24.0-3.0}{0.15}=%s$ °C (1A)' % sf(tmax), '1M+1A'),
     P(2, 3, r'要用同樣長度的玻璃管（0 °C 記號仍在泡頂以上 3.0 cm）量度至 200 °C，0 °C 與 100 °C 記號最多可相距多遠？', r'To measure up to 200 °C with a tube of the same length (0 °C mark still 3.0 cm above the bulb), what is the maximum distance between the 0 °C and 100 °C marks?',
       r'200 °C 佔 $24.0-3.0=21.0$ cm (1M)；100 °C 佔 $%s$ cm (1A)' % sf(need), r'200 °C takes up $24.0-3.0=21.0$ cm (1M); 100 °C takes up $%s$ cm (1A)' % sf(need), '1M+1A'),
     P(2, 3, r'若只改變毛細管，截面面積最少要增至原來的多少倍？', r'If only the bore is changed, by at least what factor must its cross-sectional area be increased?',
       r'長度與面積成反比 (1M)；$\dfrac{15.0}{10.5}=%s$ 倍 (1A)' % sf(fac), r'Length is inversely proportional to area (1M); $\dfrac{15.0}{10.5}=%s$ times (1A)' % sf(fac), '1M+1A')]))

# DS7 中 表：熱敏電阻
tt7 = [0, 20, 40, 60, 80, 100]
RR7 = [32.7, 12.5, 5.3, 2.5, 1.26, 0.68]
d7 = [RR7[i] - RR7[i + 1] for i in range(5)]
Q.append(sq(2,
    r'一支電子溫度計以熱敏電阻作探頭。下表列出熱敏電阻在不同溫度的電阻。',
    r'An electronic thermometer uses a thermistor as its probe. The table lists the resistance of the thermistor at different temperatures.',
    [P(2, 3, r'利用表中數據，說明熱敏電阻的電阻並非隨溫度線性改變。', r'Use the data to show that the resistance of the thermistor does not vary linearly with temperature.',
       r'每升高 20 °C，電阻分別下降 %s、%s、%s…k$\Omega$ (1)，下降量不是常數，所以不是線性 (1)' % (sf(d7[0]), sf(d7[1], 2), sf(d7[2], 2)),
       r'For each 20 °C rise the resistance falls by %s, %s, %s, … k$\Omega$ (1); the decrease is not constant, so it is not linear (1)' % (sf(d7[0]), sf(d7[1], 2), sf(d7[2], 2)), '1+1'),
     P(1, 2, r'在哪一個溫度範圍，這溫度計的靈敏度最高？', r'In which temperature range is this thermometer most sensitive?',
       r'0 °C 至 20 °C（電阻改變最大）(1)', r'0 °C to 20 °C (the largest change in resistance) (1)', '1'),
     P(2, 3, r'解釋為甚麼熱敏電阻探頭比水銀溫度計的玻璃泡反應快。', r'Explain why the thermistor probe responds faster than the bulb of a mercury thermometer.',
       r'探頭質量很小，熱容量小 (1)；只需吸收少量熱便達到熱平衡 (1)', r'The probe has a very small mass and heat capacity (1); it needs to absorb only a little heat to reach thermal equilibrium (1)', '1+1')],
    **figs(table, [(('溫度 / °C', 'Temperature / °C'), [str(t) for t in tt7]), (('電阻 / k$\\Omega$', 'Resistance / k$\\Omega$'), ['%g' % r for r in RR7])], hw=3.4, cw=1.2)))

# DS8 中
span, length = 7, 7.0
k = length / span
k2 = k / 4
Q.append(sq(2,
    r'一支臨床溫度計的刻度由 35 °C 至 42 °C，這段刻度長 7.0 cm。',
    r'The scale of a clinical thermometer runs from 35 °C to 42 °C, and this part of the scale is 7.0 cm long.',
    [P(1, 2, r'每 0.1 °C 佔多長？', r'What length does each 0.1 °C take up?',
       r'$\dfrac{7.0}{7}\times0.1=0.10$ cm $=1.0$ mm (1A)', r'$\dfrac{7.0}{7}\times0.1=0.10$ cm $=1.0$ mm (1A)', '1A'),
     P(2, 3, r'一支實驗室溫度計的玻璃泡和液體與這支臨床溫度計相同，但毛細管截面面積是它的 4 倍。求這支實驗室溫度計上 0 °C 至 100 °C 的刻度長度。', r'A laboratory thermometer has the same bulb and liquid as this clinical thermometer, but its bore area is 4 times as large. Find the length of the 0 °C to 100 °C scale on the laboratory thermometer.',
       r'每 1 °C 佔 $\dfrac{1.0}{4}=0.25$ cm (1M)；$100\times0.25=%s$ cm (1A)' % sf(100 * k2), r'Each 1 °C takes up $\dfrac{1.0}{4}=0.25$ cm (1M); $100\times0.25=%s$ cm (1A)' % sf(100 * k2), '1M+1A'),
     P(2, 3, r'若臨床溫度計要有 0 °C 至 100 °C 的量程，而每 1 °C 仍佔 1.0 cm，會有甚麼問題？由此解釋臨床溫度計的設計。', r'If the clinical thermometer had a range of 0 °C to 100 °C with each 1 °C still taking up 1.0 cm, what problem would there be? Hence explain the design of the clinical thermometer.',
       r'刻度要長 100 cm，太長不切實際 (1)；人體溫度只在 35–42 °C，用窄量程便可在短溫度計上讀到 0.1 °C (1)', r'The scale would be 100 cm long, which is impractical (1); body temperature is only 35–42 °C, so a narrow range allows readings to 0.1 °C on a short thermometer (1)', '1+1')]))

# DS9 難 表
lo, hi, per = -20, 120, 0.2
Lmin = (hi - lo) * per
sep0 = 15.0
fac = sep0 / (100 * per)
Q.append(sq(3,
    r'一名學生要設計一支液柱溫度計，要求如下：量度範圍為 −20 °C 至 120 °C；讀數要準確至 0.5 °C，而液柱頂的位置只能讀到最接近的 1 mm。下表列出兩種液體的資料。',
    r'A student is to design a liquid-in-glass thermometer with these requirements: range −20 °C to 120 °C; readings accurate to 0.5 °C, while the position of the column top can only be read to the nearest 1 mm. The table gives data for two liquids.',
    [P(2, 3, r'應選用哪一種液體？解釋你的選擇。', r'Which liquid should be used? Explain your choice.',
       r'水銀 (1)；酒精在 78 °C 沸騰，不能量度至 120 °C；水銀在 −20 °C 至 120 °C 都是液體 (1)', r'Mercury (1); alcohol boils at 78 °C and cannot measure up to 120 °C, while mercury is liquid from −20 °C to 120 °C (1)', '1+1'),
     P(2, 3, r'求刻度部分的最短長度。', r'Find the minimum length of the scale.',
       r'0.5 °C 至少佔 1 mm，即每 1 °C 至少 2 mm (1M)；$140\times2=280$ mm $=%s$ cm (1A)' % sf(Lmin), r'0.5 °C must take up at least 1 mm, i.e. at least 2 mm per °C (1M); $140\times2=280$ mm $=%s$ cm (1A)' % sf(Lmin), '1M+1A'),
     P(2, 3, r'該學生的原型溫度計 0 °C 與 100 °C 記號相距 15.0 cm。若只改變毛細管，截面面積最多應為原來的多少倍？', r'In the student’s prototype, the 0 °C and 100 °C marks are 15.0 cm apart. If only the bore is changed, at most what fraction of the original should its cross-sectional area be?',
       r'需要 0 °C 至 100 °C 至少相距 20.0 cm (1M)；面積 $\le\dfrac{15.0}{20.0}=%s$ 倍 (1A)' % sf(fac, 2), r'The 0 °C and 100 °C marks must be at least 20.0 cm apart (1M); area $\le\dfrac{15.0}{20.0}=%s$ times the original (1A)' % sf(fac, 2), '1M+1A'),
     P(1, 2, r'為甚麼毛細管不可以無限地造得更幼？寫出一個原因。', r'Why can the bore not be made narrower without limit? State one reason.',
       r'液柱太幼難以看見／溫度計會太長，不便使用（任何一項）(1)', r'The thread would be too thin to see / the thermometer would become too long to use (any one) (1)', '1')],
    **figs(table, [(('液體', 'Liquid'), [('水銀', 'mercury'), ('酒精', 'alcohol')]),
                   (('凝固點 / °C', 'Freezing point / °C'), ['−39', '−114']),
                   (('沸點 / °C', 'Boiling point / °C'), ['357', '78'])], hw=3.6, cw=1.9)))

# DS10 難
sepP, rv, ra = 12.0, 3, 2
ratio = rv / ra
sepQ = sepP * ratio
dQ30 = sepQ * 0.30
Q.append(sq(3,
    r'溫度計 P 和 Q 用同一種液體。Q 的玻璃泡容積是 P 的 3 倍，而 Q 的毛細管截面面積是 P 的 2 倍。兩者的玻璃泡壁厚度相同。',
    r'Thermometers P and Q use the same liquid. The bulb volume of Q is 3 times that of P, and the bore area of Q is 2 times that of P. Their bulb walls are equally thick.',
    [P(2, 3, r'求 Q 與 P 的靈敏度之比（每 1 °C 液柱移動的距離之比）。', r'Find the ratio of the sensitivity of Q to that of P (the ratio of the distances moved by the columns per 1 °C).',
       r'靈敏度 $\propto\dfrac{\text{容積}}{\text{面積}}$ (1M)；$\dfrac{3}{2}=%s$ (1A)' % sf(ratio, 2), r'Sensitivity $\propto\dfrac{\text{volume}}{\text{area}}$ (1M); $\dfrac{3}{2}=%s$ (1A)' % sf(ratio, 2), '1M+1A'),
     P(1, 2, r'P 的 0 °C 與 100 °C 記號相距 12.0 cm。Q 的相距多遠？', r'The 0 °C and 100 °C marks of P are 12.0 cm apart. How far apart are those of Q?',
       r'$1.5\times12.0=%s$ cm (1A)' % sf(sepQ), r'$1.5\times12.0=%s$ cm (1A)' % sf(sepQ), '1A'),
     P(1, 2, r'把 Q 由冰水移到 30 °C 的水中，液柱伸長多少？', r'Q is moved from ice water into water at 30 °C. By how much does its column extend?',
       r'$0.30\times%s=%s$ cm (1A)' % (sf(sepQ), sf(dQ30, 2)), r'$0.30\times%s=%s$ cm (1A)' % (sf(sepQ), sf(dQ30, 2)), '1A'),
     P(2, 3, r'哪一支溫度計反應較快？解釋你的答案。', r'Which thermometer responds faster? Explain your answer.',
       r'P (1)；P 的玻璃泡較小，液體較少，只需較少熱便達到熱平衡 (1)', r'P (1); P has a smaller bulb with less liquid, so it needs less heat to reach thermal equilibrium (1)', '1+1')]))

# ---------------- design S ----------------
sep, rise = 14.0, 3.5
dT = rise / (sep / 100)
Q.append(s(1, 2, 3,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 14.0 cm，刻度均勻。液柱頂上升了 3.5 cm，溫度升高了多少？',
    r'The 0 °C and 100 °C marks of a thermometer with a uniform scale are 14.0 cm apart. The top of the column rises by 3.5 cm. By how much has the temperature risen?',
    r'每 1 °C 對應 0.14 cm (1M)；$\dfrac{3.5}{0.14}=%s$ °C (1A)' % sf(dT), r'Each 1 °C corresponds to 0.14 cm (1M); $\dfrac{3.5}{0.14}=%s$ °C (1A)' % sf(dT)))
sl = 8.4
Q.append(s(1, 2, 3,
    r'一支臨床溫度計由 35 °C 至 42 °C 的刻度長 8.4 cm。每 0.1 °C 佔多少 mm？',
    r'On a clinical thermometer the scale from 35 °C to 42 °C is 8.4 cm long. How many mm does each 0.1 °C take up?',
    r'每 1 °C 佔 $\dfrac{84}{7}=12$ mm (1M)；每 0.1 °C 佔 %s mm (1A)' % sf(84 / 7 / 10, 2), r'Each 1 °C takes up $\dfrac{84}{7}=12$ mm (1M); each 0.1 °C takes up %s mm (1A)' % sf(84 / 7 / 10, 2)))
sep, r_ = 9.0, 0.40
Q.append(s(2, 2, 3,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 9.0 cm。若玻璃泡不變，把毛細管的截面面積減至原來的 40%，0 °C 與 100 °C 記號會相距多遠？',
    r'The 0 °C and 100 °C marks of a thermometer are 9.0 cm apart. If the bulb is unchanged and the bore area is reduced to 40% of the original, how far apart will the 0 °C and 100 °C marks be?',
    r'長度與截面面積成反比 (1M)；$\dfrac{9.0}{0.40}=%s$ cm (1A)' % sf(sep / r_), r'Length is inversely proportional to bore area (1M); $\dfrac{9.0}{0.40}=%s$ cm (1A)' % sf(sep / r_)))
sep, dd = 18.0, 1.5
Q.append(s(2, 2, 3,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 18.0 cm。若玻璃泡不變，而毛細管的直徑增至原來的 1.5 倍，0 °C 與 100 °C 記號會相距多遠？',
    r'The 0 °C and 100 °C marks of a thermometer are 18.0 cm apart. If the bulb is unchanged and the bore diameter is increased to 1.5 times the original, how far apart will the 0 °C and 100 °C marks be?',
    r'截面面積變為 $1.5^2=2.25$ 倍 (1M)；$\dfrac{18.0}{2.25}=%s$ cm (1A)' % sf(sep / dd ** 2, 2), r'The bore area becomes $1.5^2=2.25$ times (1M); $\dfrac{18.0}{2.25}=%s$ cm (1A)' % sf(sep / dd ** 2, 2)))
sep, rr_ = 12.5, 0.5
Q.append(s(2, 2, 3,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 12.5 cm，刻度均勻。若液柱頂的位置可以讀到最接近的 0.5 mm，溫度計最少可以分辨多少溫度改變？',
    r'The 0 °C and 100 °C marks of a thermometer with a uniform scale are 12.5 cm apart. If the position of the column top can be read to the nearest 0.5 mm, what is the smallest temperature change it can distinguish?',
    r'每 1 °C 對應 1.25 mm (1M)；$\dfrac{0.5}{1.25}=%s$ °C (1A)' % sf(rr_ / 1.25, 1), r'Each 1 °C corresponds to 1.25 mm (1M); $\dfrac{0.5}{1.25}=%s$ °C (1A)' % sf(rr_ / 1.25, 1)))
sep, need, top = 20.0, 3.0, 36.0
fac = need * 100 / 10 / sep
tmax = top / (need / 10)
Q.append(s(3, 3, 4,
    r'一支溫度計的 0 °C 與 100 °C 記號相距 20.0 cm。新設計要求每 1 °C 最少佔 3.0 mm，只可改變玻璃泡的容積。(i) 玻璃泡容積最少要增至原來的多少倍？(ii) 若新溫度計的毛細管頂端在 0 °C 記號以上 36.0 cm，它最高可量度多少度？',
    r'The 0 °C and 100 °C marks of a thermometer are 20.0 cm apart. A new design requires each 1 °C to take up at least 3.0 mm, and only the bulb volume can be changed. (i) By at least what factor must the bulb volume be increased? (ii) If the top of the bore of the new thermometer is 36.0 cm above the 0 °C mark, what is the highest temperature it can measure?',
    r'(i) 現時每 1 °C 佔 2.0 mm，需要 3.0 mm (1M)；容積增至 $\dfrac{3.0}{2.0}=%s$ 倍 (1A)\par (ii) $\dfrac{360}{3.0}=%s$ °C (1A)' % (sf(fac, 2), sf(tmax)),
    r'(i) Now each 1 °C takes up 2.0 mm and 3.0 mm is needed (1M); volume factor $=\dfrac{3.0}{2.0}=%s$ (1A)\par (ii) $\dfrac{360}{3.0}=%s$ °C (1A)' % (sf(fac, 2), sf(tmax))))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr, (opts, corr, letter)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    want = {('fix', 'MC'): 17, ('fix', 'SQ'): 10, ('fix', 'S'): 7, ('conv', 'MC'): 17, ('conv', 'SQ'): 10, ('conv', 'S'): 7,
            ('design', 'MC'): 16, ('design', 'SQ'): 10, ('design', 'S'): 6}
    assert dict(cnt) == want, cnt
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert min(a.values()) >= 10, a
    return d, a


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
