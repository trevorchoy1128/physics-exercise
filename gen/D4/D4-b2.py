# D4 新題（批次 D4-b2）：保險絲與斷路器、多個電器同一插座（以選保險絲及總電流計算為主）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次圖為電路圖、表、插頭及拖板圖）

TOPICS = {'fuse': {'zh': '保險絲與斷路器', 'en': 'Fuses and circuit breakers'},
          'sockets': {'zh': '多個電器同一插座', 'en': 'Multiple appliances on one socket'}}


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


def A(x, n=3):
    return sf(x, n) + ' A'


def W_(x, n=3):
    return sf(x, n) + ' W'


def pick(I, ratings):
    """最合適的保險絲：額定值略高於正常電流（最小而又大於 I 者）。"""
    ok = [r for r in sorted(ratings) if r > I]
    assert ok, (I, ratings)
    assert all(abs(I - r) > 0.15 for r in ratings), (I, ratings)  # 不要太接近額定值
    return ok[0]


def frs(lst):
    return '、'.join('%g A' % r for r in lst[:-1]) + ' 和 %g A' % lst[-1]


def fre(lst):
    return ', '.join('%g A' % r for r in lst[:-1]) + ' and %g A' % lst[-1]


def fopt(lst):
    return ['%g A' % r for r in lst]


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line width=0.6pt]'
END = r'\end{tikzpicture}'


def dot(x, y):
    return r'\fill (%.3f,%.3f) circle (1.5pt);' % (x, y)


def branch(L, apps, fuse='', sw=False, x0=3.0, step=2.6, Ltxt=True, mainsw=False, pts=(), bfuse=None, extra=''):
    """家居分支電路：上線火線 L（左端接保險絲），下線中線 N；apps 並聯在兩線之間。
    apps：[(kind 'R'/'L', 標籤文字), ...]；sw=True 時每支路在火線側有開關；bfuse：每支路的保險絲標籤列表。
    pts：[(名, x, 'L'/'N')] 在線上標點。"""
    zh = L == 'zh'
    H = 3.0 if (sw or bfuse) else 2.2
    n = len(apps)
    xe = x0 + step * (n - 1) + 0.4
    s = PIC
    if Ltxt:
        s += r'\node[anchor=east] at (-0.1,%.2f) {%s};' % (H, '火線 L' if zh else 'live L')
        s += r'\node[anchor=east] at (-0.1,0) {%s};' % ('中線 N' if zh else 'neutral N')
    else:
        s += r'\node[anchor=east] at (-0.1,%.2f) {L};\node[anchor=east] at (-0.1,0) {N};' % H
    if fuse is not None:
        s += r'\draw (0,%.2f) to[fuse,l={%s}] (1.8,%.2f) -- (%.2f,%.2f);' % (H, fuse, H, xe, H)
    else:
        s += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (H, xe, H)
    s += r'\draw (0,0) -- (%.2f,0);' % xe
    for i, (k, lab) in enumerate(apps):
        x = x0 + step * i
        el = 'R' if k == 'R' else 'lamp'
        if bfuse:
            s += r'\draw (%.2f,%.2f) node[circ]{} to[fuse,l_={%s}] (%.2f,%.2f) to[%s] (%.2f,0) node[circ]{};' % (
                x, H, bfuse[i], x, H - 1.25, el, x)
            s += r'\node[anchor=west,align=left] at (%.2f,%.2f) {%s};' % (x + 0.45, (H - 1.25) / 2, lab)
        elif sw:
            s += r'\draw (%.2f,%.2f) node[circ]{} to[nos] (%.2f,%.2f) to[%s] (%.2f,0) node[circ]{};' % (x, H, x, H - 1.3, el, x)
            s += r'\node[anchor=west,align=left] at (%.2f,%.2f) {%s};' % (x + 0.45, (H - 1.3) / 2, lab)
        else:
            s += r'\draw (%.2f,%.2f) node[circ]{} to[%s] (%.2f,0) node[circ]{};' % (x, H, el, x)
            s += r'\node[anchor=west,align=left] at (%.2f,%.2f) {%s};' % (x + 0.45, H / 2, lab)
    for nm, x, w in pts:
        y = H if w == 'L' else 0
        s += dot(x, y) + r'\node[%s,inner sep=3pt] at (%.2f,%.2f) {%s};' % ('above' if w == 'L' else 'below', x, y, nm)
    return s + extra + END


def tabfig(head, rows, spec=None):
    spec = spec or ('|l|' + 'c|' * (len(head) - 1))
    t = r'\renewcommand{\arraystretch}{1.35}\begin{tabular}{%s}\hline ' % spec
    t += ' & '.join(head) + r'\\\hline '
    for r in rows:
        t += ' & '.join(r) + r'\\\hline '
    t += r'\end{tabular}'
    return PIC + r'\node[inner sep=0pt] {%s};' % t + END


def plate(lines):
    """電器的額定值標籤。"""
    return PIC + r'\node[draw,thick,rounded corners=3pt,align=center,inner sep=7pt] {%s};' % r'\\'.join(lines) + END


def plug(L, labs=('X', 'Y', 'Z'), fuse_lab=None, wires=None):
    """三腳插頭內部（從背面看，電線由下方進入）。labs：(上方插腳, 左下插腳, 右下插腳)。
    右下插腳連保險絲。wires：(上, 左, 右) 電線顏色文字。"""
    zh = L == 'zh'
    s = PIC + r'\draw[thick,rounded corners=10pt] (0,0) rectangle (5.0,5.6);'
    # 插腳（方塊）
    s += r'\draw[fill=gray!35] (2.15,4.2) rectangle (2.85,4.9);'
    s += r'\draw[fill=gray!35] (0.65,2.0) rectangle (1.35,2.7);'
    s += r'\draw[fill=gray!35] (3.65,2.0) rectangle (4.35,2.7);'
    s += r'\node[above right,inner sep=1pt] at (2.85,4.6) {%s};' % labs[0]
    s += r'\node[left,inner sep=2pt] at (0.65,2.35) {%s};' % labs[1]
    s += r'\node[right,inner sep=2pt] at (4.35,2.35) {%s};' % labs[2]
    # 保險絲（筒形）連右下插腳
    s += r'\draw[thick,fill=white,rounded corners=2pt] (3.75,2.8) rectangle (4.25,4.3);'
    s += r'\draw (3.75,3.05) -- (4.25,3.05) (3.75,4.05) -- (4.25,4.05);'
    if fuse_lab:
        s += r'\node[right,inner sep=2pt,align=left,font=\footnotesize] at (4.3,3.55) {%s};' % fuse_lab
    # 電線夾及電線
    s += r'\draw[thick] (1.9,0) -- (1.9,0.9) (3.1,0) -- (3.1,0.9); \draw[thick] (1.7,0.9) rectangle (3.3,1.2);'
    s += r'\draw[thick] (2.3,0.9) .. controls (2.3,2.5) and (2.5,3.0) .. (2.5,4.2);'
    s += r'\draw[thick] (2.1,0.9) .. controls (2.0,1.5) and (1.0,1.6) .. (1.0,2.0);'
    s += r'\draw[thick] (2.7,0.9) .. controls (2.9,1.5) and (4.0,1.4) .. (4.0,2.0);'
    s += r'\draw[thick] (4.0,2.7) -- (4.0,2.8);'
    if wires:
        s += r'\node[left,font=\footnotesize,inner sep=1pt] at (2.35,3.3) {%s};' % wires[0]
        s += r'\node[below left,font=\footnotesize,inner sep=1pt] at (1.55,1.75) {%s};' % wires[1]
        s += r'\node[below right,font=\footnotesize,inner sep=1pt] at (3.45,1.55) {%s};' % wires[2]
    s += r'\node[below,inner sep=3pt] at (2.5,0) {%s};' % ('電線' if zh else 'cable')
    return s + END


def board(L, items, fuse_lab='13 A', n=None):
    """拖板：items 為每個插位上的電器標籤（None 表示空位）。"""
    zh = L == 'zh'
    n = n or len(items)
    w = 2.3
    Wd = n * w + 0.4
    s = PIC + r'\draw[thick,rounded corners=4pt] (0,0) rectangle (%.2f,1.3);' % Wd
    for i in range(n):
        cx = 0.2 + w * (i + 0.5)
        s += r'\draw (%.3f,0.2) rectangle (%.3f,1.1);' % (cx - 0.45, cx + 0.45)
        s += r'\fill (%.3f,0.85) rectangle (%.3f,0.98);' % (cx - 0.06, cx + 0.06)
        s += r'\fill (%.3f,0.4) rectangle (%.3f,0.55) (%.3f,0.4) rectangle (%.3f,0.55);' % (cx - 0.3, cx - 0.17, cx + 0.17, cx + 0.3)
        it = items[i] if i < len(items) else None
        if it:
            s += r'\node[above,align=center,inner sep=3pt] at (%.3f,1.3) {%s};' % (cx, it)
    s += r'\draw[thick] (0,0.65) .. controls (-0.8,0.65) and (-0.8,-0.6) .. (-1.6,-0.6);'
    s += r'\draw[thick,fill=white,rounded corners=2pt] (-2.6,-0.95) rectangle (-1.6,-0.25);'
    s += r'\node[below,align=center,font=\footnotesize] at (-2.1,-0.95) {%s\\%s};' % (
        ('插頭' if zh else 'plug'), (('保險絲 ' if zh else 'fuse ') + fuse_lab) if fuse_lab else '')
    return s + END


def graph(xmax, ymax, nx, ny, xlab, ylab, pts, W=6.0, H=None, minor=2, extra='', step=True):
    """座標圖（正方形格）。step=True 時 pts 畫成階梯（水平線段）。"""
    H = H or W * ny / nx
    assert abs(W / nx - H / ny) < 1e-9
    sx, sy = W / xmax, H / ymax
    t = PIC
    for i in range(nx * minor + 1):
        t += r'\draw[gray!25,very thin] (%.3f,0) -- (%.3f,%.3f);' % (W * i / (nx * minor), W * i / (nx * minor), H)
    for j in range(ny * minor + 1):
        t += r'\draw[gray!25,very thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / (ny * minor), W, H * j / (ny * minor))
    for i in range(nx + 1):
        t += r'\draw[gray!60,thin] (%.3f,0) -- (%.3f,%.3f);' % (W * i / nx, W * i / nx, H)
    for j in range(ny + 1):
        t += r'\draw[gray!60,thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / ny, W, H * j / ny)
    t += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xlab)
    t += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, ylab)
    for i in range(1, nx + 1):
        t += r'\node[below] at (%.3f,0) {\footnotesize %g};' % (W * i / nx, xmax * i / nx)
    for j in range(1, ny + 1):
        t += r'\node[left] at (0,%.3f) {\footnotesize %g};' % (H * j / ny, ymax * j / ny)
    t += r'\node[below left] at (0,0) {\footnotesize 0};'
    if step:
        path = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            path += [(x1, y1), (x2, y1)]
            if x2 != pts[-1][0]:
                path.append((x2, y2))
        t += r'\draw[very thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in path)
    else:
        t += r'\draw[very thick] plot coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in pts)
    return t + extra + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- MC / SQ / S helper ----------------
_CNT = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
_ROT = [0]


def _num(o):
    import re
    m = re.search(r'-?\d+(\.\d+)?', o[0] if isinstance(o, tuple) else o)
    return float(m.group()) if m else 0


def mc(diff, topic, zh, en, correct, wrong=None, why_zh='', why_en='', opts=None, sort=False, letter=None, **kw):
    """opts 給出時：選項固定次序，答案字母由 correct 的位置決定。
    sort=True：四個數值選項由小至大排列。否則把 correct 插入最少用的字母位置。"""
    if opts is not None:
        o = list(opts)
    elif sort:
        o = sorted([correct] + list(wrong), key=_num)
    else:
        if letter is None:
            m = min(_CNT.values())
            cands = [L for L in 'ABCD' if _CNT[L] == m]
            letter = cands[_ROT[0] % len(cands)]
            _ROT[0] += 1
        o = list(wrong)
        o.insert('ABCD'.index(letter), correct)
    assert len(o) == 4
    letter = 'ABCD'[o.index(correct)]
    _CNT[letter] += 1
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(x, tuple) for x in o):
        d['opts_zh'] = [x[0] if isinstance(x, tuple) else x for x in o]
        d['opts_en'] = [x[1] if isinstance(x, tuple) else x for x in o]
        d['_chk'] = correct[0] if isinstance(correct, tuple) else correct
        d['_chk_en'] = correct[1] if isinstance(correct, tuple) else correct
    else:
        d['opts'] = o
        d['_chk'] = correct
    d.update(kw)
    return d


def st(k):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[k]


def stm(correct, wrong):
    return st(correct), [st(w) for w in wrong]


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 保險絲與斷路器：MC（33 題）
# =====================================================================
F = 'fuse'
V = 220

# F1 魚缸加熱器
p, fl = 600, [1, 3, 5, 13]
I = p / V; r = pick(I, fl)
Q.append(mc(1, F,
    r'一個魚缸加熱器的額定值為「220 V, %d W」。若有 %s 的保險絲，哪一個最適合裝在它的插頭內？' % (p, frs(fl)),
    r'An aquarium heater is rated ‘220 V, %d W’. Fuses of %s are available. Which one is the most suitable for its plug?' % (p, fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'正常工作電流 $I=\dfrac{P}{V}=\dfrac{%d}{220}=%s$ A。保險絲額定值應略高於正常電流，故選 %g A。1 A 會在正常使用時燒斷；5 A 和 13 A 太大，故障電流稍大時未必燒斷。' % (p, sf(I), r),
    why_en=r'Normal current $I=\dfrac{P}{V}=\dfrac{%d}{220}=%s$ A. The fuse rating should be slightly higher than the normal current, so %g A. A 1 A fuse would blow in normal use; 5 A and 13 A are too large to protect against a small excess current.' % (p, sf(I), r)))

# F2 氣炸鍋
p, fl = 1800, [3, 5, 10, 13]
I = p / V; r = pick(I, fl)
Q.append(mc(1, F,
    r'一部氣炸鍋接到 220 V 市電時的功率為 %d W。若有 %s 的保險絲，哪一個最適合？' % (p, frs(fl)),
    r'An air fryer has a power of %d W when connected to the 220 V mains. Fuses of %s are available. Which one is the most suitable?' % (p, fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'$I=\dfrac{%d}{220}=%s$ A，最合適是略高於 %s A 的 %g A。選 13 A 的同學沒有選「略高」的一個；選 3 A 或 5 A 的保險絲會在正常使用時燒斷。' % (p, sf(I), sf(I), r),
    why_en=r'$I=\dfrac{%d}{220}=%s$ A, so the best fuse is %g A, just above %s A. 13 A is not the one just above the normal current; 3 A or 5 A would blow in normal use.' % (p, sf(I), r, sf(I))))

# F3 保險絲接哪條線
Q.append(mc(1, F,
    r'一件電器的保險絲應接在哪裏？',
    r'Where should the fuse of an appliance be connected?',
    ('與電器串聯，接在火線上', 'in series with the appliance, in the live wire'),
    [('與電器串聯，接在中線上', 'in series with the appliance, in the neutral wire'),
     ('與電器並聯，接在火線和中線之間', 'in parallel with the appliance, between the live and neutral wires'),
     ('接在地線上', 'in the earth wire')],
    why_zh=r'保險絲必須與電器串聯，電流才會流經它；而且要接在火線上，燒斷後電器便與高電壓的火線斷開。接在中線上時，燒斷後電器仍與火線相連，仍有觸電危險。並聯會令火線和中線短路。地線在正常情況下沒有電流。',
    why_en=r'The fuse must be in series so that the current passes through it, and in the live wire so that the appliance is disconnected from the high voltage when it blows. In the neutral wire, the appliance would still be connected to the live wire after the fuse blows. In parallel it would short-circuit the supply. The earth wire carries no current normally.'))

# F4 保險絲線的特性
Q.append(mc(1, F,
    r'保險絲內的金屬線應具有以下哪一項特性？',
    r'Which property should the metal wire inside a fuse have?',
    ('熔點低', 'a low melting point'),
    [('熔點高', 'a high melting point'), ('電阻為零', 'zero resistance'), ('很粗，以承受很大電流', 'very thick so that it can carry a very large current')],
    why_zh=r'電流過大時，保險絲線因電流的熱效應溫度上升，熔點低才能迅速熔斷，把電路截斷。電阻為零便不會發熱；太粗則要很大電流才熔斷，失去保護作用。',
    why_en=r'When the current is too large, the fuse wire is heated by the heating effect of current; a low melting point lets it melt quickly and break the circuit. A wire of zero resistance would not be heated, and a very thick wire would need a huge current to melt, giving no protection.'))

# F5 110 V 國家的直髮夾
p, v2, fl = 1320, 110, [5, 10, 13, 15]
I = p / v2; I220 = p / V; r = pick(I, fl)
Q.append(mc(2, F,
    r'在一個市電電壓為 110 V 的國家，一個額定值為「110 V, %d W」的直髮夾正常運作。若有 %s 的保險絲，哪一個最適合？' % (p, frs(fl)),
    r'In a country where the mains voltage is 110 V, a hair straightener rated ‘110 V, %d W’ works normally. Fuses of %s are available. Which one is the most suitable?' % (p, fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'$I=\dfrac{%d}{110}=%s$ A，最合適是 %g A。若誤用 220 V 計算，會得 %s A 而選 10 A，這保險絲在正常使用時便會燒斷。' % (p, sf(I), r, sf(I220)),
    why_en=r'$I=\dfrac{%d}{110}=%s$ A, so %g A is the best. Using 220 V by mistake gives %s A and the choice 10 A, which would blow in normal use.' % (p, sf(I), r, sf(I220))))

# F6 汽車霧燈
pl, n, fl = 35, 2, [3, 5, 7.5, 10]
I = n * pl / 12; r = pick(I, fl)
Q.append(mc(2, F,
    r'一輛汽車的兩盞霧燈並聯接到 12 V 電池，每盞霧燈的額定值為「12 V, %d W」。兩盞燈共用一個保險絲。若有 %s 的保險絲，哪一個最適合？' % (pl, frs(fl)),
    r'The two fog lamps of a car are connected in parallel to a 12 V battery. Each lamp is rated ‘12 V, %d W’, and the two lamps share one fuse. Fuses of %s are available. Which one is the most suitable?' % (pl, fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'總功率 $=2\times%d=%d$ W，$I=\dfrac{%d}{12}=%s$ A，選 %g A。只計一盞燈會得 %s A 而選 3 A，正常使用時便會燒斷。' % (pl, n * pl, n * pl, sf(I), r, sf(pl / 12)),
    why_en=r'Total power $=2\times%d=%d$ W, $I=\dfrac{%d}{12}=%s$ A, so %g A. Counting only one lamp gives %s A and the choice 3 A, which would blow in normal use.' % (pl, n * pl, n * pl, sf(I), r, sf(pl / 12))))

# F7 230 V 地區，2 A 保險絲的最大功率
v3, fr = 230, 2
pm = v3 * fr
Q.append(mc(1, F,
    r'某地區的市電電壓為 %d V。一盞檯燈的插頭裝有 %d A 保險絲。檯燈的功率最大可以是多少，保險絲才不會燒斷？' % (v3, fr),
    r'The mains voltage in a region is %d V. The plug of a desk lamp is fitted with a %d A fuse. What is the maximum power of the lamp so that the fuse does not blow?' % (v3, fr),
    W_(pm), [W_(v3 / fr), W_(v3 / fr / 2), W_(v3 * fr * 2)], sort=True,
    why_zh=r'$P=VI=%d\times%d=%d$ W。%s W 是誤用 $V/I$；%s W 是誤用 $V/I^2$；%s W 是多乘了 2。' % (v3, fr, pm, sf(v3 / fr), sf(v3 / fr / 2), sf(v3 * fr * 2)),
    why_en=r'$P=VI=%d\times%d=%d$ W. %s W comes from $V/I$ by mistake; %s W comes from $V/I^2$; %s W has an extra factor of 2.' % (v3, fr, pm, sf(v3 / fr), sf(v3 / fr / 2), sf(v3 * fr * 2))))

# F8 電飯煲兩個模式
pc, pw, fl = 990, 66, [1, 3, 5, 13]
Ic, Iw = pc / V, pw / V; r = pick(Ic, fl)
Q.append(mc(2, F,
    r'一個電飯煲接 220 V 市電，「煮飯」時功率為 %d W，「保溫」時功率為 %d W。若有 %s 的保險絲，電飯煲的插頭應裝哪一個？' % (pc, pw, frs(fl)),
    r'A rice cooker on the 220 V mains has a power of %d W when ‘cooking’ and %d W when ‘keeping warm’. Fuses of %s are available. Which fuse should be fitted in its plug?' % (pc, pw, fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'要以最大電流選保險絲。煮飯時 $I=\dfrac{%d}{220}=%s$ A，故選 %g A。若以保溫時的 %s A 選 1 A，煮飯時保險絲便會燒斷。' % (pc, sf(Ic), r, sf(Iw)),
    why_en=r'Choose the fuse for the largest current. When cooking, $I=\dfrac{%d}{220}=%s$ A, so %g A. Choosing 1 A from the keep-warm current %s A would make the fuse blow during cooking.' % (pc, sf(Ic), r, sf(Iw))))

# F9 「13 A 保險絲」的意思
Q.append(mc(1, F,
    r'一個保險絲標示「13 A」。這表示',
    r'A fuse is marked ‘13 A’. This means that',
    ('流經它的電流超過 13 A 時，它便會熔斷。', 'it melts when the current through it exceeds 13 A.'),
    [('流經它的電流一定是 13 A。', 'the current through it is always 13 A.'),
     ('它會把電路中的電流限制在 13 A。', 'it limits the current in the circuit to 13 A.'),
     ('它只可以用於功率為 13 W 的電器。', 'it can only be used for an appliance of power 13 W.')],
    why_zh=r'額定值是保險絲可長時間通過而不熔斷的最大電流；電流超過額定值時它會熔斷。保險絲不會「限制」電流，電流由電器決定。',
    why_en=r'The rating is the largest current the fuse can carry without melting; it melts when the current exceeds this value. A fuse does not limit the current — the current is decided by the appliance.'))

# F10 保險絲的作用
Q.append(mc(1, F,
    r'家居電路中保險絲的主要作用是甚麼？',
    r'What is the main function of a fuse in a household circuit?',
    ('電流過大時截斷電路，防止電線過熱引致火警', 'to break the circuit when the current is too large, preventing the cables from overheating and causing a fire'),
    [('令電器的金屬外殼接地', 'to earth the metal case of the appliance'),
     ('把電路中的電流減小', 'to reduce the current in the circuit'),
     ('確保有人觸摸火線時不會觸電', 'to make sure that a person touching the live wire gets no electric shock')],
    why_zh=r'保險絲在電流超過額定值時熔斷，截斷電路，保護電線及電器免於過熱。人觸電時流經身體的電流通常遠小於保險絲的額定值，保險絲不會熔斷，故保險絲不能防止觸電。',
    why_en=r'A fuse melts when the current exceeds its rating and breaks the circuit, protecting cables and appliances from overheating. The current through a person getting a shock is usually far below the fuse rating, so a fuse cannot prevent electric shocks.'))

# F11 微型斷路器 (MCB) 判斷
c, w = stm('12', ['1', '13', '123'])
Q.append(mc(2, F,
    r'一些家居電路用微型斷路器代替保險絲。以下有關微型斷路器的陳述，哪些正確？\par (1) 電流超過它的額定值時，它會跳掣，截斷電路。\par (2) 排除故障後，可把它重新接上，不用更換。\par (3) 它應接在中線上。',
    r'Miniature circuit breakers (MCBs) are used instead of fuses in some household circuits. Which of the following statements about an MCB is/are correct? \par (1) It trips and breaks the circuit when the current exceeds its rating. \par (2) After the fault is cleared, it can be reset without replacement. \par (3) It should be connected in the neutral wire.',
    c, w,
    why_zh=r'(1)、(2) 正確。(3) 錯：斷路器與保險絲一樣要接在火線上，跳掣後電器才與火線斷開。',
    why_en=r'(1) and (2) are correct. (3) is wrong: like a fuse, a circuit breaker must be in the live wire so that the appliance is disconnected from the live wire when it trips.'))

# F12 漏電斷路器
pairs = [(13.00, 13.00), (5.20, 5.16), (2.00, 1.99), (8.50, 8.48)]
Q.append(mc(2, F,
    r'一個漏電斷路器在火線電流與中線電流相差 30 mA 或以上時跳掣。以下哪一組讀數會令它跳掣？',
    r'A residual current circuit breaker (RCCB) trips when the currents in the live and neutral wires differ by 30 mA or more. Which pair of readings would make it trip?',
    ('火線 5.20 A，中線 5.16 A', 'live 5.20 A, neutral 5.16 A'),
    opts=[('火線 13.00 A，中線 13.00 A', 'live 13.00 A, neutral 13.00 A'),
          ('火線 5.20 A，中線 5.16 A', 'live 5.20 A, neutral 5.16 A'),
          ('火線 2.00 A，中線 1.99 A', 'live 2.00 A, neutral 1.99 A'),
          ('火線 8.50 A，中線 8.48 A', 'live 8.50 A, neutral 8.48 A')],
    why_zh=r'漏電斷路器看的是兩線電流之差，不是電流大小。各組相差分別為 0、40 mA、10 mA、20 mA，只有 40 mA 達 30 mA。13.00 A 雖然大，但沒有漏電。',
    why_en=r'An RCCB responds to the difference between the two currents, not their size. The differences are 0, 40 mA, 10 mA and 20 mA; only 40 mA reaches 30 mA. 13.00 A is large but there is no leakage.'))

# F13 保險絲錯接中線
c, w = stm('12', ['1', '2', '123'])
Q.append(mc(3, F,
    r'一部電暖爐的保險絲錯誤地裝在中線上。電暖爐發生故障，電流過大，保險絲燒斷。以下哪些陳述正確？\par (1) 電暖爐停止運作。\par (2) 電暖爐的發熱元件與大地之間仍有約 220 V 的電壓。\par (3) 這時觸摸發熱元件是安全的。',
    r'The fuse of an electric heater is wrongly fitted in the neutral wire. A fault makes the current too large and the fuse blows. Which of the following statements is/are correct? \par (1) The heater stops working. \par (2) There is still a voltage of about 220 V between the heating element and the earth. \par (3) It is now safe to touch the heating element.',
    c, w,
    why_zh=r'中線斷開後沒有電流，電暖爐停止運作，(1) 正確。但發熱元件仍經火線連接市電，與大地之間仍有約 220 V，(2) 正確；觸摸它會有電流經人體流到大地，(3) 錯。',
    why_en=r'With the neutral broken there is no current, so the heater stops: (1) is correct. But the element is still connected to the live wire, about 220 V above earth: (2) is correct. Touching it lets current flow through the body to earth, so (3) is wrong.'))

# F14 一開動保險絲便燒斷的原因
c, w = stm('12', ['1', '2', '123'])
Q.append(mc(2, F,
    r'一部新買的電器一開動，插頭內的保險絲便燒斷。以下哪些可能是原因？\par (1) 保險絲的額定值低於電器的正常工作電流。\par (2) 電器內的火線和中線短路。\par (3) 電器的地線斷了。',
    r'The fuse in the plug of a new appliance blows as soon as the appliance is switched on. Which of the following could be the cause? \par (1) The fuse rating is lower than the normal working current of the appliance. \par (2) The live and neutral wires inside the appliance are short-circuited. \par (3) The earth wire of the appliance is broken.',
    c, w,
    why_zh=r'(1) 正常電流已超過額定值，保險絲會燒斷；(2) 短路時電阻極小，電流極大，保險絲會燒斷。(3) 地線斷了不影響正常運作時的電流，保險絲不會因此燒斷。',
    why_en=r'(1) The normal current already exceeds the rating, so the fuse blows. (2) A short circuit has a tiny resistance and a huge current, so the fuse blows. (3) A broken earth wire does not change the normal current, so it does not make the fuse blow.'))

# F15 分支保險絲與總保險絲
fz = branch('zh', [('L', '燈 X'), ('L', '燈 Y'), ('R', '電暖爐')], fuse='主保險絲 30 A',
            bfuse=['3 A', '3 A', '13 A'])
fe = branch('en', [('L', 'lamp X'), ('L', 'lamp Y'), ('R', 'heater')], fuse='main fuse 30 A',
            bfuse=['3 A', '3 A', '13 A'])
c, w = stm('123', ['1', '12', '13'])
Q.append(mc(3, F,
    r'圖示一個接 220 V 市電的電路。主保險絲的額定值為 30 A，每個支路另有自己的保險絲。燈 X 內部發生短路。以下哪些陳述正確？\par (1) 短路一刻，流經主保險絲和燈 X 支路保險絲的電流都很大。\par (2) 燈 X 支路的 3 A 保險絲會先燒斷。\par (3) 之後燈 Y 和電暖爐仍可正常運作。',
    r'The figure shows a circuit connected to the 220 V mains. The main fuse is rated 30 A and each branch has its own fuse. A short circuit occurs inside lamp X. Which of the following statements is/are correct? \par (1) At the moment of the short circuit, the currents through the main fuse and the fuse of lamp X’s branch are both very large. \par (2) The 3 A fuse in lamp X’s branch blows first. \par (3) Lamp Y and the heater can still work normally afterwards.',
    c, w, fig_zh=fz, fig_en=fe,
    why_zh=r'短路電流同時流經主保險絲及燈 X 的支路保險絲，(1) 正確。額定值較小的 3 A 保險絲較易熔斷，會先燒斷，(2) 正確。燈 X 支路斷開後，其他支路仍與市電並聯，可正常運作，(3) 正確。',
    why_en=r'The short-circuit current passes through both the main fuse and lamp X’s branch fuse: (1) is correct. The 3 A fuse has the smaller rating and melts first: (2) is correct. With lamp X’s branch cut off, the other branches are still connected in parallel to the mains: (3) is correct.'))

# F16 3 A 換成 13 A
p = 500
c, w = stm('123', ['1', '12', '23'])
Q.append(mc(2, F,
    r'一部額定值為「220 V, %d W」的攪拌機原本裝有 3 A 保險絲。保險絲燒斷後，有人換上一個 13 A 保險絲。以下哪些陳述正確？\par (1) 攪拌機仍可正常運作。\par (2) 若故障令電流增至 10 A，保險絲不會燒斷。\par (3) 攪拌機的電線可能過熱，甚至引致火警。' % p,
    r'A blender rated ‘220 V, %d W’ was fitted with a 3 A fuse. After the fuse blows, someone replaces it with a 13 A fuse. Which of the following statements is/are correct? \par (1) The blender still works normally. \par (2) If a fault increases the current to 10 A, the fuse will not blow. \par (3) The cable of the blender may overheat and may even cause a fire.' % p,
    c, w,
    why_zh=r'正常電流 $\dfrac{%d}{220}=%s$ A，遠低於 13 A，攪拌機正常運作，(1) 正確。10 A 低於 13 A，保險絲不會燒斷，(2) 正確；攪拌機的幼電線不能長時間承受 10 A，會過熱，(3) 正確。' % (p, sf(p / V)),
    why_en=r'Normal current $\dfrac{%d}{220}=%s$ A, far below 13 A, so it works normally: (1) is correct. 10 A is below 13 A, so the fuse does not blow: (2) is correct; the thin cable of the blender cannot carry 10 A for long and overheats: (3) is correct.' % (p, sf(p / V))))

# F17 照明電路六盞燈
n, pl, fl = 6, 60, [1, 2, 3, 5]
I = n * pl / V; r = pick(I, fl)
Q.append(mc(2, F,
    r'一個照明電路接 220 V 市電，電路上有 %d 盞並聯的「220 V, %d W」燈，全部亮着。若有 %s 的保險絲，哪一個最適合這個照明電路？' % (n, pl, frs(fl)),
    r'A lighting circuit on the 220 V mains has %d lamps rated ‘220 V, %d W’ connected in parallel, all switched on. Fuses of %s are available. Which one is the most suitable for this lighting circuit?' % (n, pl, fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'總功率 $%d\times%d=%d$ W，$I=\dfrac{%d}{220}=%s$ A，選 %g A。只計一盞燈得 %s A 而選 1 A，全部燈亮時便會燒斷；3 A、5 A 不是略高於正常電流的一個。' % (n, pl, n * pl, n * pl, sf(I), r, sf(pl / V)),
    why_en=r'Total power $%d\times%d=%d$ W, $I=\dfrac{%d}{220}=%s$ A, so %g A. Counting one lamp gives %s A and the choice 1 A, which blows when all lamps are on; 3 A and 5 A are not just above the normal current.' % (n, pl, n * pl, n * pl, sf(I), r, sf(pl / V))))

# F18 即熱式熱水爐
p, fl = 6000, [15, 20, 30, 45]
I = p / V; r = pick(I, fl)
Q.append(mc(1, F,
    r'一部即熱式電熱水爐的功率為 %s kW，以獨立電路接到 220 V 市電。電路的斷路器有 %s 可供選擇。哪一個最合適？' % (sf(p / 1000, 2), frs(fl)),
    r'An instantaneous electric water heater of power %s kW is connected to the 220 V mains by its own circuit. Circuit breakers of %s are available. Which one is the most suitable?' % (sf(p / 1000, 2), fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'$I=\dfrac{%d}{220}=%s$ A，略高於此值的是 %g A。若用 6.0 而不換算成 6000 W，會得極小的電流而誤選 15 A。' % (p, sf(I), r),
    why_en=r'$I=\dfrac{%d}{220}=%s$ A; the rating just above this is %g A. Using 6.0 instead of 6000 W gives a tiny current and the wrong choice 15 A.' % (p, sf(I), r)))

# F19 保險絲線的發熱
Rf, If = 0.020, 5.0
Pf = If ** 2 * Rf
Q.append(mc(2, F,
    r'一條保險絲線的電阻為 %s $\Omega$。電器正常運作時，流經它的電流為 %s A。保險絲線產生熱的功率是多少？' % (sf(Rf, 2), sf(If, 2)),
    r'A fuse wire has a resistance of %s $\Omega$. When the appliance works normally, the current through it is %s A. At what rate is heat produced in the fuse wire?' % (sf(Rf, 2), sf(If, 2)),
    W_(Pf, 2), [W_(If * Rf, 2), W_(If ** 2 / Rf, 2), W_(If / Rf, 2)], sort=True,
    why_zh=r'$P=I^2R=%s^2\times%s=%s$ W。%s W 是誤用 $IR$；%s W 和 %s W 分別是 $I^2/R$ 和 $I/R$。' % (sf(If, 2), sf(Rf, 2), sf(Pf, 2), sf(If * Rf, 2), sf(If ** 2 / Rf, 2), sf(If / Rf, 2)),
    why_en=r'$P=I^2R=%s^2\times%s=%s$ W. %s W comes from $IR$; %s W and %s W come from $I^2/R$ and $I/R$.' % (sf(If, 2), sf(Rf, 2), sf(Pf, 2), sf(If * Rf, 2), sf(If ** 2 / Rf, 2), sf(If / Rf, 2))))

# F20 由峰值電流選保險絲
Ip, fl = 13.5, [5, 10, 13, 20]
Irms = Ip / math.sqrt(2); r = pick(Irms, fl)
Q.append(mc(3, F,
    r'一個電熱水煲接 220 V 交流市電。用示波器量度，得知流經它的交流電的峰值為 %s A。保險絲額定值指的是方均根值。若有 %s 的保險絲，哪一個最適合？' % (sf(Ip), frs(fl)),
    r'An electric kettle is connected to the 220 V a.c. mains. Using an oscilloscope, the peak value of the alternating current through it is found to be %s A. Fuse ratings are r.m.s. values. Fuses of %s are available. Which one is the most suitable?' % (sf(Ip), fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'$I_{\mathrm{rms}}=\dfrac{I_0}{\sqrt2}=\dfrac{%s}{\sqrt2}=%s$ A，略高於此值的是 %g A。直接用峰值 %s A 會選 20 A，太大。' % (sf(Ip), sf(Irms), r, sf(Ip)),
    why_en=r'$I_{\mathrm{rms}}=\dfrac{I_0}{\sqrt2}=\dfrac{%s}{\sqrt2}=%s$ A; the rating just above is %g A. Using the peak value %s A directly gives 20 A, which is too large.' % (sf(Ip), sf(Irms), r, sf(Ip))))

# F21 保險絲位置（圖）
def fpos(L):
    zh = L == 'zh'
    s = PIC
    s += r'\node[anchor=east] at (-0.1,2.6) {%s};\node[anchor=east] at (-0.1,1.3) {%s};\node[anchor=east] at (-0.1,0) {%s};' % (
        ('火線', '中線', '地線') if zh else ('live', 'neutral', 'earth'))
    s += r'\draw (0,2.6) to[fuse,l=P] (1.6,2.6) -- (2.2,2.6) to[nos,l={%s}] (3.6,2.6) -- (5.2,2.6);' % ('開關' if zh else 'switch')
    s += r'\draw (0,1.3) to[fuse,l=Q] (1.6,1.3) -- (5.2,1.3);'
    s += r'\draw (0,0) to[fuse,l_=R] (1.6,0) -- (4.2,0);'
    s += r'\draw (5.2,2.6) to[R] (5.2,1.3);'
    s += r'\node[anchor=west] at (5.55,1.95) {%s};' % ('發熱元件' if zh else 'heating element')
    s += r'\draw[dashed,thick] (4.2,-0.5) rectangle (8.6,3.1);'
    s += r'\node[anchor=north] at (6.4,-0.5) {%s};' % ('金屬外殼' if zh else 'metal case')
    s += r'\draw (4.2,0) node[circ]{};'
    return s + END


Q.append(mc(1, F,
    r'圖示一個電熨斗的電路。P、Q、R 三個位置可以安裝保險絲。保險絲應裝在哪一個位置？',
    r'The figure shows the circuit of an electric iron. A fuse can be fitted at positions P, Q or R. At which position should the fuse be fitted?',
    ('只有 P', 'P only'),
    opts=[('只有 P', 'P only'), ('只有 Q', 'Q only'), ('只有 R', 'R only'), ('Q 和 R', 'Q and R')],
    why_zh=r'保險絲要接在火線上 (P)，燒斷後電熨斗便與火線斷開。接在中線 (Q) 時，燒斷後元件仍帶高電壓；地線 (R) 正常時沒有電流，而且在地線上裝保險絲會令接地保護失效。',
    why_en=r'The fuse must be in the live wire (P), so that the iron is disconnected from the live wire when it blows. In the neutral (Q), the element would still be at high voltage after the fuse blows; the earth wire (R) carries no current normally, and a fuse there could defeat the earthing protection.',
    fig_zh=fpos('zh'), fig_en=fpos('en')))

# F22 風筒兩個發熱元件
pe_, pm_, fl = 550, 110, [3, 5, 10, 13]
Ph = 2 * pe_ + pm_; Il = (pe_ + pm_) / V; Ih = Ph / V; r = pick(Ih, fl)
Q.append(mc(2, F,
    r'一個接 220 V 市電的風筒有兩個相同的發熱元件（每個 %d W）及一個 %d W 的摩打，三者並聯。在「低」檔時只有一個發熱元件及摩打工作；在「高」檔時兩個發熱元件及摩打都工作。若有 %s 的保險絲，哪一個最適合？' % (pe_, pm_, frs(fl)),
    r'A hair dryer on the 220 V mains has two identical heating elements (%d W each) and a %d W motor, all in parallel. At ‘low’, only one element and the motor work; at ‘high’, both elements and the motor work. Fuses of %s are available. Which one is the most suitable?' % (pe_, pm_, fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'以「高」檔計：$P=2\times%d+%d=%d$ W，$I=\dfrac{%d}{220}=%s$ A，選 %g A。以「低」檔的 %s A 選 3 A，用「高」檔時便會燒斷；5 A 也低於 %s A。' % (pe_, pm_, Ph, Ph, sf(Ih), r, sf(Il), sf(Ih)),
    why_en=r'Use the ‘high’ setting: $P=2\times%d+%d=%d$ W, $I=\dfrac{%d}{220}=%s$ A, so %g A. Choosing 3 A from the ‘low’ current %s A would blow at ‘high’; 5 A is also below %s A.' % (pe_, pm_, Ph, Ph, sf(Ih), r, sf(Il), sf(Ih))))

# F23 防觸電裝置
Q.append(mc(1, F,
    r'一名工人用電鑽時，意外地鑽穿了牆內的火線，有小電流經他的身體流到大地。以下哪一個裝置最能保護他免受嚴重電震？',
    r'A worker using an electric drill accidentally drills into a live wire in a wall, and a small current flows through his body to the earth. Which device can best protect him from a serious electric shock?',
    ('漏電斷路器', 'a residual current circuit breaker (RCCB)'),
    [('插頭內的 13 A 保險絲', 'a 13 A fuse in the plug'), ('30 A 微型斷路器', 'a 30 A miniature circuit breaker'), ('電鑽的開關', 'the switch of the drill')],
    why_zh=r'經人體流到大地的電流只有數十 mA，遠低於保險絲或微型斷路器的額定值，它們不會截斷電路。漏電斷路器偵測到火線與中線電流之差，會在極短時間內跳掣。',
    why_en=r'The current through the body to earth is only tens of mA, far below the rating of a fuse or an MCB, so they do not break the circuit. An RCCB detects the difference between the live and neutral currents and trips within a very short time.'))

# F24 為何只略高於正常電流
Q.append(mc(2, F,
    r'為甚麼保險絲的額定值應只略高於電器的正常工作電流，而不應高很多？',
    r'Why should the fuse rating be only slightly higher than the normal working current of the appliance, rather than much higher?',
    ('故障令電流稍為超過正常值時，保險絲便會熔斷，以免電線過熱', 'so that the fuse melts when a fault makes the current only a little larger than normal, before the cable overheats'),
    [('令電器得到較大的功率', 'so that the appliance gets a larger power'),
     ('令保險絲在正常使用時不會發熱', 'so that the fuse is not heated at all in normal use'),
     ('令流經電器的電流較穩定', 'so that the current through the appliance is steadier')],
    why_zh=r'額定值太高的話，故障電流雖已令電器的電線過熱，保險絲仍未熔斷，失去保護作用。保險絲不會改變電器的功率或電流；正常使用時保險絲仍會輕微發熱。',
    why_en=r'If the rating is too high, a fault current may overheat the cable while the fuse has still not melted, so there is no protection. A fuse does not change the power or current of the appliance, and it is still slightly heated in normal use.'))

# F25 保險絲不能防止觸電
Ib = 0.050
c, w = stm('12', ['1', '2', '13'])
Q.append(mc(3, F,
    r'一部電器的插頭裝有 13 A 保險絲，電路另裝有漏電斷路器，它在火線與中線電流相差 30 mA 或以上時跳掣。有人觸摸外露的火線，有 %s A 的電流經他的身體流到大地。以下哪些陳述正確？\par (1) 保險絲不會燒斷。\par (2) 漏電斷路器會跳掣。\par (3) 流經火線的電流減少了 %s A。' % (sf(Ib, 2), sf(Ib, 2)),
    r'The plug of an appliance is fitted with a 13 A fuse, and the circuit also has an RCCB, which trips when the live and neutral currents differ by 30 mA or more. A person touches an exposed live wire and a current of %s A flows through his body to the earth. Which of the following statements is/are correct? \par (1) The fuse does not blow. \par (2) The RCCB trips. \par (3) The current in the live wire decreases by %s A.' % (sf(Ib, 2), sf(Ib, 2)),
    c, w,
    why_zh=r'%s A 遠低於 13 A，保險絲不會燒斷，(1) 正確。經人體流走的電流不經中線返回，火線與中線電流相差 50 mA（超過 30 mA 的跳掣值），漏電斷路器跳掣，(2) 正確。經人體的電流是額外的，火線電流增加而不是減少，(3) 錯。' % sf(Ib, 2),
    why_en=r'%s A is far below 13 A, so the fuse does not blow: (1) is correct. The current through the body does not return by the neutral, so the live and neutral currents differ by 50 mA (above the 30 mA trip value) and the RCCB trips: (2) is correct. The body current is extra, so the live current increases, not decreases: (3) is wrong.' % sf(Ib, 2)))

# F26 粗細保險絲線
Q.append(mc(2, F,
    r'兩條保險絲線 X 和 Y 以相同物料製成，長度相同，但 X 較粗。以下哪一項正確？',
    r'Two fuse wires X and Y are made of the same material and have the same length, but X is thicker. Which of the following is correct?',
    ('X 的額定值較大，因為它的電阻較小，同一電流下發熱較少', 'X has a larger rating because its resistance is smaller, so less heat is produced for the same current'),
    [('X 的額定值較小，因為較粗的線較易熔斷', 'X has a smaller rating because a thicker wire melts more easily'),
     ('兩者的額定值相同，因為物料相同', 'They have the same rating because they are made of the same material'),
     ('X 的額定值較大，因為它的熔點較高', 'X has a larger rating because its melting point is higher')],
    why_zh=r'較粗的線電阻較小，同一電流下 $P=I^2R$ 較小，要更大的電流才會熔斷，故額定值較大。物料相同，熔點相同。',
    why_en=r'The thicker wire has a smaller resistance, so $P=I^2R$ is smaller for the same current and a larger current is needed to melt it: its rating is larger. The material, and hence the melting point, is the same.'))

# F27 由燒斷情況推算功率
Q.append(mc(2, F,
    r'一部電器接 220 V 市電。裝上 5 A 保險絲時，電器一開動保險絲便燒斷；改裝 10 A 保險絲後，電器正常運作。電器沒有故障。以下哪一個最可能是電器的功率？',
    r'An appliance is connected to the 220 V mains. With a 5 A fuse, the fuse blows as soon as the appliance is switched on; with a 10 A fuse, the appliance works normally. The appliance is not faulty. Which of the following is most likely the power of the appliance?',
    '1500 W', opts=['800 W', '1000 W', '1500 W', '2500 W'],
    why_zh=r'正常電流在 5 A 至 10 A 之間，功率在 $220\times5=1100$ W 至 $220\times10=2200$ W 之間，只有 1500 W 符合。800 W 和 1000 W 時 5 A 保險絲不會燒斷；2500 W 時 10 A 保險絲也會燒斷。',
    why_en=r'The normal current is between 5 A and 10 A, so the power is between $220\times5=1100$ W and $220\times10=2200$ W. Only 1500 W fits. At 800 W or 1000 W the 5 A fuse would not blow; at 2500 W the 10 A fuse would also blow.'))

# F28 電動車家用充電器
p, v3, fl = 7200, 230, [16, 25, 32, 40]
I = p / v3; r = pick(I, fl)
Q.append(mc(3, F,
    r'在市電電壓為 %d V 的地區，一部電動車家用充電器的功率為 %s kW，以獨立電路連接。電路的斷路器有 %s 可供選擇。哪一個最合適？' % (v3, sf(p / 1000, 2), frs(fl)),
    r'In a region where the mains voltage is %d V, a home charger for an electric car has a power of %s kW and is connected by its own circuit. Circuit breakers of %s are available. Which one is the most suitable?' % (v3, sf(p / 1000, 2), fre(fl)),
    '%g A' % r, opts=fopt(fl),
    why_zh=r'$I=\dfrac{%d}{%d}=%s$ A，略低於 32 A，故選 %g A。若誤用 220 V，得 %s A，比 32 A 略大，會誤選 40 A。16 A、25 A 都低於正常電流，正常使用時便會跳掣。' % (p, v3, sf(I), r, sf(p / V)),
    why_en=r'$I=\dfrac{%d}{%d}=%s$ A, just below 32 A, so choose %g A. Using 220 V by mistake gives %s A, slightly above 32 A, and leads to the wrong choice of 40 A. 16 A and 25 A are below the normal current and would trip in normal use.' % (p, v3, sf(I), r, sf(p / V))))

# F29 保險絲與電器的連接
Q.append(mc(1, F,
    r'以下哪一句正確描述保險絲在電器電路中的連接方式？',
    r'Which of the following correctly describes how a fuse is connected in the circuit of an appliance?',
    ('保險絲與電器串聯，所以流經兩者的電流相同。', 'The fuse is in series with the appliance, so the same current flows through both.'),
    [('保險絲與電器並聯，所以兩者的電壓相同。', 'The fuse is in parallel with the appliance, so both have the same voltage.'),
     ('保險絲與電器串聯，所以保險絲兩端的電壓是 220 V。', 'The fuse is in series with the appliance, so the voltage across the fuse is 220 V.'),
     ('保險絲與電器並聯，所以電器的電流有一部分流經保險絲。', 'The fuse is in parallel with the appliance, so part of the appliance current flows through it.')],
    why_zh=r'保險絲與電器串聯，流經電器的電流全部流經保險絲，電流過大時保險絲才會熔斷。保險絲電阻極小，兩端電壓接近零，不是 220 V。',
    why_en=r'The fuse is in series, so all the appliance current flows through it and it melts when the current is too large. Its resistance is very small, so the voltage across it is nearly zero, not 220 V.'))

# F30 插頭保險絲保護電線
c, w = stm('13', ['1', '3', '123'])
Q.append(mc(3, F,
    r'一盞「220 V, 40 W」的檯燈用幼電線連接插頭，插頭裝有 3 A 保險絲。插座所屬的環形電路裝有 30 A 微型斷路器。檯燈的幼電線內發生短路。以下哪些陳述正確？\par (1) 插頭內的 3 A 保險絲會燒斷。\par (2) 若插頭內沒有保險絲，30 A 微型斷路器亦一定會在幼電線過熱前跳掣。\par (3) 插頭內裝 3 A 保險絲主要是保護檯燈的幼電線。',
    r'A desk lamp rated ‘220 V, 40 W’ is connected to a plug by a thin cable, and the plug has a 3 A fuse. The ring circuit of the socket is protected by a 30 A MCB. A short circuit occurs in the thin cable of the lamp. Which of the following statements is/are correct? \par (1) The 3 A fuse in the plug blows. \par (2) Without a fuse in the plug, the 30 A MCB would surely trip before the thin cable overheats. \par (3) The 3 A fuse in the plug is mainly for protecting the thin cable of the lamp.',
    c, w,
    why_zh=r'短路電流很大，3 A 保險絲燒斷，(1) 正確。幼電線只能承受數安培，若電流介乎數安培至 30 A，幼電線已過熱但 30 A 斷路器仍未跳掣，(2) 錯。故插頭內用低額定值保險絲保護幼電線，(3) 正確。',
    why_en=r'The short-circuit current is large, so the 3 A fuse blows: (1) is correct. A thin cable can carry only a few amperes; a current between a few amperes and 30 A would overheat it without tripping the 30 A MCB, so (2) is wrong. Hence a low-rated fuse in the plug protects the thin cable: (3) is correct.'))

# F31 短路電流
Rl = 0.50
Isc = V / Rl
Q.append(mc(1, F,
    r'一部電器內的火線與中線意外地碰在一起。由市電經電線到短路點再返回的電路總電阻只有 %s $\Omega$。短路電流約是多少？' % sf(Rl, 2),
    r'The live and neutral wires inside an appliance accidentally touch each other. The total resistance of the path from the mains through the cables to the short circuit and back is only %s $\Omega$. What is the approximate short-circuit current?' % sf(Rl, 2),
    A(Isc), [A(Rl / V), A(V * Rl), '13 A'], sort=True,
    why_zh=r'$I=\dfrac{V}{R}=\dfrac{220}{%s}=%s$ A，遠超保險絲額定值，保險絲立即熔斷。%s A 是誤用 $VR$；13 A 是保險絲額定值，不是短路電流。' % (sf(Rl, 2), sf(Isc), sf(V * Rl)),
    why_en=r'$I=\dfrac{V}{R}=\dfrac{220}{%s}=%s$ A, far above any fuse rating, so the fuse melts at once. %s A comes from $VR$; 13 A is a fuse rating, not the short-circuit current.' % (sf(Rl, 2), sf(Isc), sf(V * Rl))))

# F32 表：三件電器的保險絲配對
ap = [('電腦', 'computer', 350), ('電熱毯', 'electric blanket', 100), ('洗碗機', 'dishwasher', 1900)]
fl = [1, 3, 5, 10, 13]
rr = [pick(p_ / V, fl) for *_, p_ in ap]
tz = tabfig(['電器', '功率／W'], [[a, '%d' % p_] for a, _, p_ in ap])
te = tabfig(['appliance', 'power / W'], [[b, '%d' % p_] for _, b, p_ in ap])
comb = lambda t: ' ; '.join('%d A' % x for x in t)
opts_ = [(3, 1, 10), (3, 3, 13), (1, 1, 10), (5, 1, 13)]
assert tuple(rr) == opts_[0]
Q.append(mc(2, F,
    r'下表列出三件接 220 V 市電的電器。可供選擇的保險絲有 %s。以下哪一組是電腦、電熱毯和洗碗機各自最合適的保險絲（依次序）？' % frs(fl),
    r'The table lists three appliances on the 220 V mains. Fuses of %s are available. Which set gives the most suitable fuse for the computer, the electric blanket and the dishwasher respectively?' % fre(fl),
    comb(opts_[0]), opts=[comb(t) for t in [opts_[2], opts_[0], opts_[3], opts_[1]]], fig_zh=tz, fig_en=te,
    why_zh=r'電流分別為 $\dfrac{350}{220}=%s$ A、$\dfrac{100}{220}=%s$ A、$\dfrac{1900}{220}=%s$ A，略高的額定值為 3 A、1 A、10 A。1 A 用於電腦會燒斷；13 A 用於洗碗機額定值過高。' % (sf(350 / V), sf(100 / V), sf(1900 / V)),
    why_en=r'The currents are $\dfrac{350}{220}=%s$ A, $\dfrac{100}{220}=%s$ A and $\dfrac{1900}{220}=%s$ A; the ratings just above are 3 A, 1 A and 10 A. 1 A for the computer would blow; 13 A for the dishwasher is too high.' % (sf(350 / V), sf(100 / V), sf(1900 / V))))

# F33 保險絲錯接中線，火線碰到已接地外殼
c, w = stm('13', ['1', '12', '3'])
Q.append(mc(3, F,
    r'一部金屬外殼已接地的焗爐，其保險絲錯誤地裝在中線上。焗爐內的火線意外地碰到金屬外殼。以下哪些陳述正確？\par (1) 很大的電流由火線經外殼及地線流到大地。\par (2) 焗爐的保險絲會燒斷，截斷電路。\par (3) 地線可能因長時間通過大電流而過熱。',
    r'An oven with an earthed metal case has its fuse wrongly fitted in the neutral wire. The live wire inside the oven accidentally touches the metal case. Which of the following statements is/are correct? \par (1) A very large current flows from the live wire through the case and the earth wire to the earth. \par (2) The fuse of the oven blows and breaks the circuit. \par (3) The earth wire may overheat as a large current flows through it for a long time.',
    c, w,
    why_zh=r'外殼接地，火線經外殼、地線到大地的電阻很小，電流很大，(1) 正確。但這電流不經中線，裝在中線上的保險絲不會燒斷，(2) 錯；大電流持續流經地線，地線可能過熱，(3) 正確。',
    why_en=r'The path live → case → earth wire → earth has a small resistance, so the current is very large: (1) is correct. This current does not pass through the neutral, so the fuse in the neutral does not blow: (2) is wrong. The large current keeps flowing in the earth wire, which may overheat: (3) is correct.'))

# =====================================================================
# 多個電器同一插座：MC（17 題）
# =====================================================================
K = 'sockets'

# K1 電飯煲 + 電水煲 總電流
p1, p2 = 700, 1500
It = (p1 + p2) / V
Q.append(mc(1, K,
    r'一個電飯煲 (%d W) 和一個電水煲 (%d W) 插在同一個拖板上，接 220 V 市電同時使用。流經拖板插頭的總電流是多少？' % (p1, p2),
    r'A rice cooker (%d W) and an electric kettle (%d W) are plugged into the same extension board and used at the same time on the 220 V mains. What is the total current through the plug of the board?' % (p1, p2),
    A(It), [A(p1 / V), A(p2 / V), A(V / (p1 + p2))], sort=True,
    why_zh=r'兩者並聯，$I=\dfrac{%d+%d}{220}=%s$ A。%s A 和 %s A 只是其中一件電器的電流；%s A 是誤用 $V/P$。' % (p1, p2, sf(It), sf(p1 / V), sf(p2 / V), sf(V / (p1 + p2))),
    why_en=r'They are in parallel: $I=\dfrac{%d+%d}{220}=%s$ A. %s A and %s A are the currents of one appliance only; %s A comes from $V/P$.' % (p1, p2, sf(It), sf(p1 / V), sf(p2 / V), sf(V / (p1 + p2)))))

# K2 為何並聯
Q.append(mc(1, K,
    r'家居電器都以並聯方式接到市電。以下哪一項是這樣做的原因？',
    r'Household appliances are all connected to the mains in parallel. Which of the following is a reason for this?',
    ('每件電器兩端都有 220 V，而且可以獨立開關', 'each appliance gets 220 V across it and can be switched on and off independently'),
    [('電路的總電阻較大，總電流較小', 'the total resistance of the circuit is larger, so the total current is smaller'),
     ('流經每件電器的電流相同', 'the same current flows through every appliance'),
     ('開動愈多電器，每件電器兩端的電壓愈大', 'the more appliances are switched on, the larger the voltage across each')],
    why_zh=r'並聯時每件電器兩端的電壓都等於市電電壓 220 V，關掉其中一件不影響其他電器。並聯令總電阻減小、總電流增大；各電器電流按其功率而不同。',
    why_en=r'In parallel, each appliance has the full 220 V mains voltage, and switching one off does not affect the others. Parallel connection makes the total resistance smaller and the total current larger; the current in each appliance depends on its power.'))

# K3 加開一件電器
Q.append(mc(1, K,
    r'拖板上已有兩件電器在運作。再開動第三件電器時，以下哪一個物理量會增加？',
    r'Two appliances on an extension board are working. When a third appliance is switched on, which of the following quantities increases?',
    ('拖板電線中的電流', 'the current in the cable of the board'),
    [('每件電器兩端的電壓', 'the voltage across each appliance'),
     ('拖板上電器的總電阻', 'the total resistance of the appliances on the board'),
     ('原來兩件電器的電流', 'the current in each of the first two appliances')],
    why_zh=r'並聯多一條支路，總電阻減小，總電流 = 各電器電流之和，故電線中的電流增加。每件電器兩端仍是 220 V，原來兩件電器的電流不變。',
    why_en=r'An extra parallel branch lowers the total resistance; the total current is the sum of the branch currents, so the cable current increases. Each appliance still has 220 V, so the currents in the first two do not change.'))

# K4 230 V 地區拖板可再加多少功率
v3, fr, pa, pb = 230, 10, 1150, 460
pmax = v3 * fr; pext = pmax - pa - pb
Q.append(mc(2, K,
    r'在市電電壓為 %d V 的地區，一個裝有 %d A 保險絲的拖板上有一部 %d W 的電暖爐和一部 %d W 的電視機在運作。最多可再加上多大總功率的電器，保險絲才不會燒斷？' % (v3, fr, pa, pb),
    r'In a region where the mains voltage is %d V, an extension board fitted with a %d A fuse supplies a %d W heater and a %d W television, both working. What is the maximum extra power of appliances that can be added without blowing the fuse?' % (v3, fr, pa, pb),
    W_(pext), [W_(pmax), W_(pa + pb), W_(V * fr - pa - pb)], sort=True,
    why_zh=r'最大總功率 $=%d\times%d=%d$ W，可再加 $%d-%d-%d=%d$ W。%s W 是用 220 V 計算；%d W 是未減去已用功率；%d W 是已用的功率。' % (v3, fr, pmax, pmax, pa, pb, pext, sf(V * fr - pa - pb), pmax, pa + pb),
    why_en=r'Maximum total power $=%d\times%d=%d$ W, so the extra power is $%d-%d-%d=%d$ W. %s W uses 220 V; %d W forgets to subtract the power in use; %d W is the power already in use.' % (v3, fr, pmax, pmax, pa, pb, pext, sf(V * fr - pa - pb), pmax, pa + pb)))

# K5 電腦室：最多幾部電腦
pc, fr = 350, 15
nmax = math.floor(fr * V / pc)
Q.append(mc(2, K,
    r'一間電腦室的一條分支電路接 220 V 市電，裝有 %d A 斷路器。每部電腦連顯示器的功率為 %d W。最多可同時開動多少部電腦，斷路器才不會跳掣？' % (fr, pc),
    r'A branch circuit in a computer room is on the 220 V mains and has a %d A circuit breaker. Each computer with its monitor has a power of %d W. What is the maximum number of computers that can be switched on at the same time without tripping the breaker?' % (fr, pc),
    '%d' % nmax, ['%d' % (nmax + 1), '%d' % math.floor(fr * V / pc / 1.5), '%d' % fr], sort=True,
    why_zh=r'$n\le\dfrac{%d\times220}{%d}=%s$，取整數 %d 部（%d 部時電流 $\dfrac{%d\times%d}{220}=%s$ A，超過 %d A）。' % (fr, pc, sf(fr * V / pc), nmax, nmax + 1, nmax + 1, pc, sf((nmax + 1) * pc / V), fr),
    why_en=r'$n\le\dfrac{%d\times220}{%d}=%s$, so %d computers (with %d, the current is $\dfrac{%d\times%d}{220}=%s$ A, above %d A).' % (fr, pc, sf(fr * V / pc), nmax, nmax + 1, nmax + 1, pc, sf((nmax + 1) * pc / V), fr)))

# K6 電流—時間圖讀第三件電器功率
gpts = [(0, 0), (1, 4.0), (3, 9.0), (5, 12.0), (8, 12.0)]
dI3 = 12.0 - 9.0
gz = graph(8, 14, 8, 7, '$t$ / min', r'$I$ / A', gpts, W=6.4, minor=2)
ge = gz
P3 = dI3 * V
Q.append(mc(2, K,
    r'圖示一個接 220 V 市電的拖板的總電流 $I$ 隨時間 $t$ 的變化。在 $t=1$ min、3 min 和 5 min 時，各有一件電器開動，之後一直運作。在 $t=5$ min 時開動的電器的功率是多少？',
    r'The graph shows how the total current $I$ in an extension board on the 220 V mains varies with time $t$. One appliance is switched on at each of $t=1$ min, 3 min and 5 min, and keeps working afterwards. What is the power of the appliance switched on at $t=5$ min?',
    W_(P3), [W_(12.0 * V), W_(9.0 * V), W_(5.0 * V)], sort=True, fig_zh=gz, fig_en=ge,
    why_zh=r'並聯時總電流是各電器電流之和。第三件電器令電流由 9.0 A 增至 12.0 A，其電流為 3.0 A，$P=220\times3.0=%s$ W。%s W 是用總電流計算；%s W 是用 9.0 A；%s W 是第二件電器的功率。' % (sf(P3), sf(12 * V), sf(9 * V), sf(5 * V)),
    why_en=r'In parallel the total current is the sum of the appliance currents. The third appliance raises the current from 9.0 A to 12.0 A, so its current is 3.0 A and $P=220\times3.0=%s$ W. %s W uses the total current; %s W uses 9.0 A; %s W is the power of the second appliance.' % (sf(P3), sf(12 * V), sf(9 * V), sf(5 * V))))

# K7 拖板電線發熱
Rc, Ic = 0.12, 12.0
Pc = Ic ** 2 * Rc
Q.append(mc(2, K,
    r'一個拖板的電線（來回兩條導線合計）電阻為 %s $\Omega$。拖板上的電器共抽取 %s A 電流。電線產生熱的功率是多少？' % (sf(Rc, 2), sf(Ic)),
    r'The cable of an extension board (both conductors together) has a resistance of %s $\Omega$. The appliances on the board draw a total current of %s A. At what rate is heat produced in the cable?' % (sf(Rc, 2), sf(Ic)),
    W_(Pc), [W_(Ic * Rc), W_(Ic / Rc), W_(Ic * V)], sort=True,
    why_zh=r'$P=I^2R=%s^2\times%s=%s$ W。%s W 是 $IR$（電線兩端的電壓，單位是 V）；%s W 是 $I/R$；%s W 是電器的總功率，不是電線的發熱功率。' % (sf(Ic), sf(Rc, 2), sf(Pc), sf(Ic * Rc), sf(Ic / Rc), sf(Ic * V)),
    why_en=r'$P=I^2R=%s^2\times%s=%s$ W. %s W is $IR$ (the voltage across the cable, in V); %s W is $I/R$; %s W is the total power of the appliances, not the heating in the cable.' % (sf(Ic), sf(Rc, 2), sf(Pc), sf(Ic * Rc), sf(Ic / Rc), sf(Ic * V))))

# K8 電流加倍時電線發熱
c, w = stm('13', ['1', '12', '123'])
Q.append(mc(2, K,
    r'拖板上的電器由一件增加至功率相同的兩件，同時使用。以下哪些陳述正確？\par (1) 拖板電線中的電流加倍。\par (2) 拖板電線產生熱的功率加倍。\par (3) 每件電器的功率不變。',
    r'The appliances on an extension board increase from one to two identical ones, used at the same time. Which of the following statements is/are correct? \par (1) The current in the cable of the board doubles. \par (2) The rate of heat produced in the cable of the board doubles. \par (3) The power of each appliance is unchanged.',
    c, w,
    why_zh=r'兩件相同電器並聯，總電流加倍，(1) 正確。電線發熱 $P=I^2R$，電流加倍時發熱變為 4 倍，(2) 錯。每件電器兩端仍是 220 V，功率不變，(3) 正確。',
    why_en=r'Two identical appliances in parallel double the total current: (1) is correct. The heating in the cable is $P=I^2R$, so doubling the current makes it 4 times: (2) is wrong. Each appliance still has 220 V, so its power is unchanged: (3) is correct.'))

# K9 雙位插座：哪一對可同時使用
pairs = [(('電暖爐', 'heater', 2000), ('熨斗', 'iron', 1200)),
         (('電水煲', 'kettle', 2200), ('多士爐', 'toaster', 750)),
         (('焗爐', 'oven', 1800), ('風筒', 'hair dryer', 1200)),
         (('電飯煲', 'rice cooker', 1100), ('吸塵機', 'vacuum cleaner', 1500))]
tot = [(a[2] + b[2]) / V for a, b in pairs]
ok = [i for i, t in enumerate(tot) if t < 13]
assert ok == [3], tot
optx = [('%s (%d W) 和%s (%d W)' % (a[0], a[2], b[0], b[2]), 'a %s (%d W) and a %s (%d W)' % (a[1], a[2], b[1], b[2])) for a, b in pairs]
Q.append(mc(2, K,
    r'一個雙位插座接 220 V 市電，其電路裝有 13 A 保險絲。以下哪一對電器可同時插在這個雙位插座上使用而保險絲不會燒斷？',
    r'A double socket on the 220 V mains is protected by a 13 A fuse. Which pair of appliances can be used together on this double socket without blowing the fuse?',
    optx[3], opts=optx,
    why_zh=r'總電流分別為 %s A、%s A、%s A 和 %s A，只有最後一對低於 13 A。' % tuple(sf(t) for t in tot),
    why_en=r'The total currents are %s A, %s A, %s A and %s A; only the last pair is below 13 A.' % tuple(sf(t) for t in tot)))

# K10 拖板上每件電器的電壓
Q.append(mc(1, K,
    r'三件電器插在同一個拖板上，接 220 V 市電同時使用。每件電器兩端的電壓是多少？',
    r'Three appliances are plugged into the same extension board and used together on the 220 V mains. What is the voltage across each appliance?',
    '220 V', opts=['73.3 V', '110 V', '220 V', '660 V'],
    why_zh=r'拖板上的插位並聯，每件電器兩端都是 220 V。73.3 V 是誤以為串聯而把 220 V 平分為三份。',
    why_en=r'The outlets of the board are in parallel, so each appliance has 220 V across it. 73.3 V comes from wrongly sharing 220 V among three appliances as if in series.'))

# K11 關掉其中一件
c, w = stm('23', ['2', '3', '123'])
Q.append(mc(2, K,
    r'一部電暖爐、一盞燈和一部電視機插在同一個拖板上同時使用。現在關掉電暖爐。以下哪些陳述正確？\par (1) 燈變暗，因為更多電流流經電視機。\par (2) 流經燈和電視機的電流不變。\par (3) 拖板插頭的總電流減少。',
    r'A heater, a lamp and a television are plugged into the same extension board and used together. The heater is now switched off. Which of the following statements is/are correct? \par (1) The lamp becomes dimmer because more current flows through the television. \par (2) The currents through the lamp and the television are unchanged. \par (3) The total current through the plug of the board decreases.',
    c, w,
    why_zh=r'各電器並聯，兩端電壓仍是 220 V，燈和電視機的電流不變，燈的亮度不變，(1) 錯、(2) 正確。總電流 = 各電器電流之和，少了電暖爐的電流，(3) 正確。',
    why_en=r'The appliances are in parallel and still have 220 V, so the currents in the lamp and TV are unchanged and the lamp’s brightness does not change: (1) is wrong, (2) is correct. The total current is the sum of the branch currents and loses the heater current: (3) is correct.'))

# K12 逐件插上，第幾件令保險絲燒斷
seq = [('電水煲', 'an electric kettle', 1800), ('多士爐', 'a toaster', 800), ('咖啡機', 'a coffee machine', 900)]
cum = []
s_ = 0
for *_, p_ in seq:
    s_ += p_; cum.append(s_ / V)
assert cum[1] < 13 < cum[2]
Q.append(mc(2, K,
    r'一個裝有 13 A 保險絲的拖板接 220 V 市電。一名學生依次開動%s (%d W)、%s (%d W) 和%s (%d W)，開動後一直使用。保險絲在何時燒斷？' % (seq[0][0], seq[0][2], seq[1][0], seq[1][2], seq[2][0], seq[2][2]),
    r'An extension board with a 13 A fuse is on the 220 V mains. A student switches on %s (%d W), %s (%d W) and %s (%d W) one after another, keeping each on. When does the fuse blow?' % (seq[0][1], seq[0][2], seq[1][1], seq[1][2], seq[2][1], seq[2][2]),
    ('開動%s時' % seq[2][0], 'when %s is switched on' % seq[2][1].replace('a ', 'the ', 1)),
    opts=[('開動%s時' % seq[0][0], 'when %s is switched on' % seq[0][1].replace('an ', 'the ', 1)),
          ('開動%s時' % seq[1][0], 'when %s is switched on' % seq[1][1].replace('a ', 'the ', 1)),
          ('開動%s時' % seq[2][0], 'when %s is switched on' % seq[2][1].replace('a ', 'the ', 1)),
          ('保險絲不會燒斷', 'The fuse does not blow.')],
    why_zh=r'總電流依次為 %s A、%s A、%s A。開動第三件電器後總電流超過 13 A，保險絲燒斷。單看每件電器的電流（都少於 13 A）會誤選「不會燒斷」。' % tuple(sf(x) for x in cum),
    why_en=r'The total current becomes %s A, %s A and then %s A. After the third appliance is switched on, the total exceeds 13 A and the fuse blows. Looking at each appliance alone (each below 13 A) leads to the wrong answer ‘does not blow’.' % tuple(sf(x) for x in cum)))

# K13 兩個拖板串插（daisy chain）
pA = [1200, 300]
pB = [900, 600, 150]
IA = sum(pA + pB) / V
IB = sum(pB) / V
Q.append(mc(3, K,
    r'拖板 B 的插頭插在拖板 A 的一個插位上，拖板 A 則插在 220 V 牆上插座。拖板 A 上另有 %d W 和 %d W 的電器；拖板 B 上有 %d W、%d W 和 %d W 的電器，全部同時使用。流經拖板 A 插頭的電流是多少？' % (pA[0], pA[1], pB[0], pB[1], pB[2]),
    r'The plug of extension board B is plugged into an outlet of extension board A, and A is plugged into a 220 V wall socket. Board A also supplies appliances of %d W and %d W; board B supplies appliances of %d W, %d W and %d W. All are used together. What is the current through the plug of board A?' % (pA[0], pA[1], pB[0], pB[1], pB[2]),
    A(IA), [A(IB), A(sum(pA) / V), A(sum(pA) / V + IB / 2)], sort=True,
    why_zh=r'拖板 B 所有電器的電流都經拖板 A 流過，$I=\dfrac{%d}{220}=%s$ A。%s A 只計拖板 B；%s A 只計拖板 A 上的電器。這樣串插拖板容易令拖板 A 超載。' % (sum(pA + pB), sf(IA), sf(IB), sf(sum(pA) / V)),
    why_en=r'All the current of board B passes through board A: $I=\dfrac{%d}{220}=%s$ A. %s A counts board B only; %s A counts only the appliances on board A. Chaining boards like this easily overloads board A.' % (sum(pA + pB), sf(IA), sf(IB), sf(sum(pA) / V))))

# K14 拖板 10 A 與牆插座 13 A
pl_ = [1500, 800]
It = sum(pl_) / V
c, w = stm('13', ['1', '2', '12'])
Q.append(mc(3, K,
    r'一個拖板的額定電流為 10 A，插在一個額定 13 A 的牆上插座（220 V）。拖板上同時使用一部 %d W 的電暖爐和一部 %d W 的雪櫃。以下哪些陳述正確？\par (1) 流經拖板的電流約為 %s A。\par (2) 由於牆上插座的額定值為 13 A，拖板可安全使用。\par (3) 拖板超載，其電線可能過熱。' % (pl_[0], pl_[1], sf(It)),
    r'An extension board rated 10 A is plugged into a 13 A wall socket (220 V). A %d W heater and a %d W refrigerator are used on the board together. Which of the following statements is/are correct? \par (1) The current through the board is about %s A. \par (2) Since the wall socket is rated 13 A, the board can be used safely. \par (3) The board is overloaded and its cable may overheat.' % (pl_[0], pl_[1], sf(It)),
    c, w,
    why_zh=r'$I=\dfrac{%d}{220}=%s$ A，(1) 正確。電流超過拖板的 10 A 額定值，拖板超載，電線可能過熱，(3) 正確；牆上插座 13 A 不代表拖板可承受 13 A，(2) 錯。' % (sum(pl_), sf(It)),
    why_en=r'$I=\dfrac{%d}{220}=%s$ A: (1) is correct. This exceeds the 10 A rating of the board, so it is overloaded and its cable may overheat: (3) is correct. A 13 A wall socket does not mean the board can carry 13 A: (2) is wrong.' % (sum(pl_), sf(It))))

# K15 表：各電器電流求總電流
cur = [('電視機', 'television', 0.55), ('電腦', 'computer', 1.20), ('電暖爐', 'heater', 6.80), ('燈', 'lamp', 0.25)]
Itot = sum(c_ for *_, c_ in cur)
tz = tabfig(['電器', '電流／A'], [[a, sf(c_)] for a, _, c_ in cur])
te = tabfig(['appliance', 'current / A'], [[b, sf(c_)] for _, b, c_ in cur])
Q.append(mc(1, K,
    r'下表列出插在同一個拖板上的四件電器各自的電流。四件電器同時使用時，拖板插頭的總電流是多少？',
    r'The table lists the current in each of four appliances plugged into the same extension board. What is the total current through the plug of the board when all four are used together?',
    A(Itot), [A(Itot / 4), A(6.80), A(Itot - 6.80)], sort=True, fig_zh=tz, fig_en=te,
    why_zh=r'並聯時總電流是各支路電流之和：$%s+%s+%s+%s=%s$ A。%s A 是平均值；6.80 A 只是電暖爐的電流；%s A 漏了電暖爐。' % (sf(0.55), sf(1.20), sf(6.80), sf(0.25), sf(Itot), sf(Itot / 4), sf(Itot - 6.80)),
    why_en=r'In parallel the total current is the sum: $%s+%s+%s+%s=%s$ A. %s A is the average; 6.80 A is the heater current only; %s A leaves out the heater.' % (sf(0.55), sf(1.20), sf(6.80), sf(0.25), sf(Itot), sf(Itot / 4), sf(Itot - 6.80))))

# K16 並聯總電阻
pk, ph = 2000, 1000
Rt = V ** 2 / (pk + ph)
Q.append(mc(3, K,
    r'一個電水煲 (%d W) 和一部電暖爐 (%d W) 插在同一個拖板上，接 220 V 市電同時使用。兩者合起來的等效電阻是多少？' % (pk, ph),
    r'An electric kettle (%d W) and a heater (%d W) are plugged into the same extension board and used together on the 220 V mains. What is their combined equivalent resistance?' % (pk, ph),
    r'%s $\Omega$' % sf(Rt), [r'%s $\Omega$' % sf(V ** 2 / pk + V ** 2 / ph), r'%s $\Omega$' % sf(V / (pk + ph)), r'%s $\Omega$' % sf(V ** 2 / pk)], sort=True,
    why_zh=r'總功率 3000 W，$R=\dfrac{V^2}{P}=\dfrac{220^2}{3000}=%s\ \Omega$。%s $\Omega$ 是誤把兩個電阻 (%s $\Omega$、%s $\Omega$) 相加；%s $\Omega$ 只是電水煲的電阻；%s $\Omega$ 是誤用 $V/P$。' % (sf(Rt), sf(V ** 2 / pk + V ** 2 / ph), sf(V ** 2 / pk), sf(V ** 2 / ph), sf(V ** 2 / pk), sf(V / (pk + ph))),
    why_en=r'Total power 3000 W, $R=\dfrac{V^2}{P}=\dfrac{220^2}{3000}=%s\ \Omega$. %s $\Omega$ wrongly adds the two resistances (%s $\Omega$ and %s $\Omega$); %s $\Omega$ is the kettle alone; %s $\Omega$ comes from $V/P$.' % (sf(Rt), sf(V ** 2 / pk + V ** 2 / ph), sf(V ** 2 / pk), sf(V ** 2 / ph), sf(V ** 2 / pk), sf(V / (pk + ph)))))

# K17 宿舍拖板（拖板圖）
dev = [('手提電腦', 'laptop', 65), ('手機充電器', 'phone charger', 20), ('電水煲', 'kettle', 1800), ('檯燈', 'desk lamp', 15)]
Id = sum(d_[2] for d_ in dev) / V
Id2 = (sum(d_[2] for d_ in dev) + 1000) / V
assert Id < 10 < Id2
bz = board('zh', ['%s\\\\%d W' % (a, p_) for a, _, p_ in dev], fuse_lab='10 A')
be = board('en', ['%s\\\\%d W' % (b, p_) for _, b, p_ in dev], fuse_lab='10 A')
c, w = stm('12', ['1', '2', '13'])
Q.append(mc(2, K,
    r'圖示一名學生宿舍內的拖板，拖板接 220 V 市電，插頭裝有 10 A 保險絲。四件電器同時使用。以下哪些陳述正確？\par (1) 總電流約為 %s A。\par (2) 若再在拖板上加一個 1000 W 的風筒同時使用，保險絲會燒斷。\par (3) 電水煲的電流比手提電腦的電流小，因為電水煲離插頭較遠。' % sf(Id),
    r'The figure shows an extension board in a student’s dormitory. The board is on the 220 V mains and its plug has a 10 A fuse. All four appliances are used together. Which of the following statements is/are correct? \par (1) The total current is about %s A. \par (2) If a 1000 W hair dryer is also used on the board, the fuse will blow. \par (3) The current in the kettle is smaller than that in the laptop because the kettle is farther from the plug.' % sf(Id),
    c, w, fig_zh=bz, fig_en=be,
    why_zh=r'總功率 1900 W，$I=\dfrac{1900}{220}=%s$ A，(1) 正確。加風筒後 $I=\dfrac{2900}{220}=%s$ A，超過 10 A，(2) 正確。各插位並聯，電流只由電器功率決定，電水煲功率最大，電流最大，(3) 錯。' % (sf(Id), sf(Id2)),
    why_en=r'Total power 1900 W, $I=\dfrac{1900}{220}=%s$ A: (1) is correct. With the hair dryer, $I=\dfrac{2900}{220}=%s$ A, above 10 A: (2) is correct. The outlets are in parallel; the current depends only on the power, and the kettle has the largest current: (3) is wrong.' % (sf(Id), sf(Id2))))

# =====================================================================
# 保險絲與斷路器：SQ（20 題）
# =====================================================================


def cunit(L, rows, main=None):
    """配電箱：左邊直線為火線母線，每行一個斷路器接到一個電路。rows：[(斷路器標籤, 電路名稱)]。"""
    zh = L == 'zh'
    n = len(rows)
    s = PIC
    top = 0.0
    bot = -1.1 * (n - 1)
    s += r'\draw (0,%.2f) -- (0,%.2f);' % (top + 0.9, bot)
    s += r'\node[above] at (0,%.2f) {%s};' % (top + 0.9, main or ('由市電火線' if zh else 'from mains live'))
    for i, (lab, nm) in enumerate(rows):
        y = -1.1 * i
        s += r'\draw (0,%.2f) node[circ]{} -- (0.5,%.2f) to[fuse,l={%s}] (2.3,%.2f) -- (3.2,%.2f);' % (y, y, lab, y, y)
        s += r'\node[anchor=west] at (3.25,%.2f) {%s};' % (y, nm)
    return s + END


def sine(L, Ip, T_ms, xmax, ymax, nx, ny, W=6.4):
    """示波器式交流電流圖（正方形格）。"""
    H = W * ny / nx
    sx = W / xmax; sy = (H / 2) / ymax
    t = PIC
    for i in range(nx * 2 + 1):
        x = W * i / (nx * 2)
        t += r'\draw[gray!25,very thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, -H / 2, x, H / 2)
    for j in range(ny * 2 + 1):
        y = -H / 2 + H * j / (ny * 2)
        t += r'\draw[gray!25,very thin] (0,%.3f) -- (%.3f,%.3f);' % (y, W, y)
    for i in range(nx + 1):
        t += r'\draw[gray!60,thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (W * i / nx, -H / 2, W * i / nx, H / 2)
    for j in range(ny + 1):
        y = -H / 2 + H * j / ny
        t += r'\draw[gray!60,thin] (0,%.3f) -- (%.3f,%.3f);' % (y, W, y)
    t += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {$t$ / ms};' % (W + 0.35)
    t += r'\draw[->,thick] (0,%.3f) -- (0,%.3f) node[above] {$I$ / A};' % (-H / 2, H / 2 + 0.35)
    for i in range(1, nx + 1):
        t += r'\node[below] at (%.3f,%.3f) {\footnotesize %g};' % (W * i / nx, -H / 2, xmax * i / nx)
    for j in range(ny + 1):
        val = -ymax + 2 * ymax * j / ny
        if abs(val) > 1e-9:
            t += r'\node[left] at (0,%.3f) {\footnotesize $%g$};' % (-H / 2 + H * j / ny, val)
    t += r'\node[left] at (0,0) {\footnotesize 0};\node[below] at (0,%.3f) {\footnotesize 0};' % (-H / 2)
    pts = ' '.join('(%.3f,%.3f)' % (x * sx, Ip * math.sin(2 * math.pi * x / T_ms) * sy)
                   for x in [xmax * k / 200 for k in range(201)])
    t += r'\draw[very thick] plot[smooth] coordinates {%s};' % pts
    return t + END


# FS1 電水煲額定值標籤
p, fl = 1350, [3, 5, 10, 13]
I = p / V; r = pick(I, fl)
Q.append(sq(1, F,
    r'圖示一個電水煲的額定值標籤。可供選擇的保險絲有 %s。' % frs(fl),
    r'The figure shows the rating label of an electric kettle. Fuses of %s are available.' % fre(fl),
    [P(2, 3, r'求電水煲正常運作時的電流。', r'Find the current in the kettle when it works normally.',
       r'$I=\dfrac{P}{V}=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (p, sf(I)),
       r'$I=\dfrac{P}{V}=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (p, sf(I)), '1M+1A'),
     P(2, 3, r'應選用哪一個保險絲？解釋你的答案。', r'Which fuse should be used? Explain your answer.',
       r'%g A \quad 1A\\額定值要略高於正常電流 %s A；5 A 會在正常使用時燒斷，13 A 則太大，故障時未必燒斷。\quad 1' % (r, sf(I)),
       r'%g A \quad 1A\\The rating should be slightly above the normal current %s A; 5 A would blow in normal use and 13 A is too large to blow in a fault. \quad 1' % (r, sf(I)), '1A+1')],
    fig=plate([r'220 V $\sim$ 50 Hz', '%d W' % p]), cap_zh='圖 1', cap_en='Figure 1'))

# FS2 插頭（圖）
p, fl = 2000, [3, 5, 10, 13]
I = p / V; r = pick(I, fl)
Q.append(sq(2, F,
    r'圖示一個三腳插頭的內部（從背面看）。X、Y、Z 是三隻插腳，其中一隻連着保險絲。插頭用於一部「220 V, %d W」的電暖爐。可供選擇的保險絲有 %s。' % (p, frs(fl)),
    r'The figure shows the inside of a three-pin plug (viewed from the back). X, Y and Z are the three pins, one of which is connected to the fuse. The plug is for a heater rated ‘220 V, %d W’. Fuses of %s are available.' % (p, fre(fl)),
    [P(1, 2, r'寫出連接 X 的電線名稱。', r'Name the wire connected to X.',
       r'地線 \quad 1A', r'earth wire \quad 1A', '1A'),
     P(2, 3, r'保險絲連着 Z。寫出 Z 所接電線的名稱，並解釋為何保險絲要接在這條線上。', r'The fuse is connected to Z. Name the wire connected to Z and explain why the fuse must be in this wire.',
       r'火線 \quad 1A\\保險絲燒斷後，電暖爐便與高電壓的火線斷開，不會帶電。\quad 1',
       r'live wire \quad 1A\\When the fuse blows, the heater is disconnected from the high-voltage live wire, so it is no longer live. \quad 1', '1A+1'),
     P(2, 3, r'應選用哪一個保險絲？列出計算。', r'Which fuse should be used? Show your working.',
       r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\選 %g A \quad 1A' % (p, sf(I), r),
       r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\%g A \quad 1A' % (p, sf(I), r), '1M+1A')],
    fig_zh=plug('zh'), fig_en=plug('en'), cap_zh='圖 2', cap_en='Figure 2'))

# FS3 保險絲錯接中線（圖）
def fneutral(L):
    zh = L == 'zh'
    s = PIC
    s += r'\node[anchor=east] at (-0.1,2.2) {%s};\node[anchor=east] at (-0.1,0) {%s};' % (('火線 L', '中線 N') if zh else ('live L', 'neutral N'))
    s += r'\draw (0,2.2) -- (1.0,2.2) to[nos,l={%s}] (2.6,2.2) -- (4.5,2.2);' % ('開關' if zh else 'switch')
    s += r'\draw (0,0) to[fuse,l_={%s}] (2.0,0) -- (4.5,0);' % ('保險絲' if zh else 'fuse')
    s += r'\draw (4.5,2.2) to[R] (4.5,0);'
    s += r'\node[anchor=west] at (4.85,1.1) {%s};' % ('發熱元件' if zh else 'heating element')
    s += dot(4.5, 1.85) + r'\node[anchor=east,inner sep=2pt] at (4.38,1.95) {P};'
    return s + END


Q.append(sq(2, F,
    r'一名學生替一部電暖爐接線時，錯誤地把保險絲裝在中線上，如圖所示。P 是發熱元件上近火線的一點。',
    r'When wiring a heater, a student wrongly fits the fuse in the neutral wire, as shown. P is a point on the heating element near the live wire.',
    [P(1, 2, r'開關閉合時，電暖爐能否正常運作？', r'Does the heater work normally when the switch is closed?',
       r'能，保險絲仍與電暖爐串聯。\quad 1', r'Yes, the fuse is still in series with the heater. \quad 1', '1'),
     P(2, 3, r'後來電流過大，保險絲燒斷，而開關仍閉合。解釋為何此時觸摸 P 仍會觸電。', r'Later the current becomes too large and the fuse blows while the switch is still closed. Explain why touching P can still give an electric shock.',
       r'P 仍經開關接到火線，與大地之間有約 220 V 電壓。\quad 1\\觸摸 P 時，電流經人體流到大地。\quad 1',
       r'P is still connected to the live wire through the switch, about 220 V above earth. \quad 1\\When P is touched, current flows through the body to earth. \quad 1', '1+1'),
     P(1, 2, r'應怎樣改正接線？', r'How should the wiring be corrected?',
       r'把保險絲改接在火線上。\quad 1', r'Move the fuse to the live wire. \quad 1', '1')],
    fig_zh=fneutral('zh'), fig_en=fneutral('en'), cap_zh='圖 3', cap_en='Figure 3'))

# FS4 110 V 版與 220 V 版
p, fl = 1500, [5, 10, 13, 15, 20]
I1, I2 = p / V, p / 110
r1, r2 = pick(I1, fl), pick(I2, fl)
Q.append(sq(2, F,
    r'某型號電熨斗的功率為 %d W，有兩個版本：一個在 220 V 下使用，另一個在 110 V 下使用。可供選擇的保險絲有 %s。' % (p, frs(fl)),
    r'A model of electric iron has a power of %d W and comes in two versions: one for 220 V and one for 110 V. Fuses of %s are available.' % (p, fre(fl)),
    [P(2, 3, r'求兩個版本正常運作時的電流。', r'Find the current in each version when it works normally.',
       r'220 V：$I=\dfrac{%d}{220}=%s$ A \quad 1A\\110 V：$I=\dfrac{%d}{110}=%s$ A \quad 1A' % (p, sf(I1), p, sf(I2)),
       r'220 V: $I=\dfrac{%d}{220}=%s$ A \quad 1A\\110 V: $I=\dfrac{%d}{110}=%s$ A \quad 1A' % (p, sf(I1), p, sf(I2)), '1A+1A'),
     P(2, 2, r'為每個版本選擇最合適的保險絲。', r'Choose the most suitable fuse for each version.',
       r'220 V 版：%g A \quad 1A\\110 V 版：%g A \quad 1A' % (r1, r2), r'220 V version: %g A \quad 1A\\110 V version: %g A \quad 1A' % (r1, r2), '1A+1A'),
     P(2, 3, r'解釋為何 110 V 版本的電線要較粗。', r'Explain why the 110 V version needs a thicker cable.',
       r'110 V 版本的電流較大（約為兩倍）。\quad 1\\較粗的電線電阻較小，電流大時 $I^2R$ 發熱不會太多，電線不會過熱。\quad 1',
       r'The current in the 110 V version is larger (about double). \quad 1\\A thicker cable has a smaller resistance, so the $I^2R$ heating is not too large and the cable does not overheat. \quad 1', '1+1')]))

# FS5 漏電斷路器讀數
IL, IN = 6.420, 6.385
dI = (IL - IN) * 1000
Q.append(sq(2, F,
    r'一部洗衣機經漏電斷路器接到 220 V 市電。漏電斷路器在火線與中線電流相差 30 mA 或以上時跳掣。因洗衣機內部受潮，量得火線電流為 %s A，中線電流為 %s A。洗衣機的插頭裝有 13 A 保險絲。' % ('%.3f' % IL, '%.3f' % IN),
    r'A washing machine is connected to the 220 V mains through an RCCB, which trips when the currents in the live and neutral wires differ by 30 mA or more. Because the inside of the machine is damp, the live current is %s A and the neutral current is %s A. The plug of the machine has a 13 A fuse.' % ('%.3f' % IL, '%.3f' % IN),
    [P(1, 2, r'求兩線電流之差（以 mA 為單位）。', r'Find the difference between the two currents in mA.',
       r'$%s-%s=0.035$ A $=%s$ mA \quad 1A' % ('%.3f' % IL, '%.3f' % IN, sf(dI, 2)), r'$%s-%s=0.035$ A $=%s$ mA \quad 1A' % ('%.3f' % IL, '%.3f' % IN, sf(dI, 2)), '1A'),
     P(1, 2, r'沒有返回中線的電流流到哪裏？', r'Where does the current that does not return by the neutral go?',
       r'經洗衣機的外殼／地線（或經人體）漏到大地。\quad 1', r'It leaks to the earth through the case / earth wire (or through a person). \quad 1', '1'),
     P(2, 3, r'漏電斷路器會否跳掣？保險絲會否燒斷？解釋你的答案。', r'Will the RCCB trip? Will the fuse blow? Explain your answers.',
       r'會跳掣，因為相差 35 mA，超過 30 mA。\quad 1\\保險絲不會燒斷，因為火線電流 %s A 低於 13 A。\quad 1' % ('%.3f' % IL),
       r'The RCCB trips because the difference, 35 mA, exceeds 30 mA. \quad 1\\The fuse does not blow because the live current %s A is below 13 A. \quad 1' % ('%.3f' % IL), '1+1')]))

# FS6 配電箱（圖）
pw_, fl = 4800, [16, 20, 25, 32]
Iw = pw_ / V; rw = pick(Iw, fl)
pl_, frl = 40, 6
nl = math.floor(frl * V / pl_)
rows_z = [('6 A', '照明電路'), ('32 A', '插座環形電路'), ('20 A', '冷氣機'), ('X', '電熱水爐 %s kW' % sf(pw_ / 1000, 2))]
rows_e = [('6 A', 'lighting circuit'), ('32 A', 'ring circuit for sockets'), ('20 A', 'air-conditioner'), ('X', 'water heater %s kW' % sf(pw_ / 1000, 2))]
Q.append(sq(2, F,
    r'圖示一個住宅配電箱，每個電路都有自己的微型斷路器 (MCB)。市電電壓為 220 V。',
    r'The figure shows the consumer unit of a flat. Each circuit has its own miniature circuit breaker (MCB). The mains voltage is 220 V.',
    [P(2, 3, r'寫出微型斷路器比保險絲優勝的兩個地方。', r'State two advantages of an MCB over a fuse.',
       r'跳掣後排除故障即可重新接上，不用更換。\quad 1\\反應較快／較易看出哪個電路出事（任何合理一點）。\quad 1',
       r'It can be reset after the fault is cleared, without replacement. \quad 1\\It acts faster / it is easy to see which circuit has tripped (any reasonable point). \quad 1', '1+1'),
     P(2, 3, r'可供選擇的斷路器有 %s。求電熱水爐的電流，並選出斷路器 X 的額定值。' % frs(fl), r'MCBs of %s are available. Find the current in the water heater and choose the rating of X.' % fre(fl),
       r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\X：%g A \quad 1A' % (pw_, sf(Iw), rw), r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\X: %g A \quad 1A' % (pw_, sf(Iw), rw), '1M+1A'),
     P(2, 3, r'照明電路上的燈全部是 %d W。最多可同時亮着多少盞燈，6 A 斷路器才不會跳掣？' % pl_, r'All the lamps on the lighting circuit are %d W. What is the maximum number of lamps that can be on at the same time without tripping the 6 A MCB?' % pl_,
       r'$n\le\dfrac{6\times220}{%d}=%s$ \quad 1M\\最多 %d 盞 \quad 1A' % (pl_, sf(frl * V / pl_), nl), r'$n\le\dfrac{6\times220}{%d}=%s$ \quad 1M\\at most %d lamps \quad 1A' % (pl_, sf(frl * V / pl_), nl), '1M+1A')],
    fig_zh=cunit('zh', rows_z), fig_en=cunit('en', rows_e), cap_zh='圖 4', cap_en='Figure 4'))

# FS7 短路
Rl = 0.30
Isc = V / Rl; Psc = V ** 2 / Rl
Q.append(sq(3, F,
    r'一部電器的電線絕緣層損壞，火線與中線碰在一起。由市電經電線到短路點再返回的電路總電阻為 %s $\Omega$。電路裝有 13 A 保險絲。' % sf(Rl, 2),
    r'The insulation of an appliance cable is damaged and the live and neutral wires touch. The total resistance of the path from the mains through the cables to the short circuit and back is %s $\Omega$. The circuit has a 13 A fuse.' % sf(Rl, 2),
    [P(2, 3, r'求短路電流。', r'Find the short-circuit current.',
       r'$I=\dfrac{220}{%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(Rl, 2), sf(Isc)), r'$I=\dfrac{220}{%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(Rl, 2), sf(Isc)), '1M+1A'),
     P(2, 3, r'若電路沒有保險絲，求電線產生熱的功率。', r'If there were no fuse, find the rate of heat produced in the cables.',
       r'$P=I^2R=%s^2\times%s$ \quad 1M\\$=%s$ W（約 $%s\times10^{5}$ W）\quad 1A' % (sf(Isc), sf(Rl, 2), sf(Psc), sf(Psc / 1e5)),
       r'$P=I^2R=%s^2\times%s$ \quad 1M\\$=%s$ W (about $%s\times10^{5}$ W) \quad 1A' % (sf(Isc), sf(Rl, 2), sf(Psc), sf(Psc / 1e5)), '1M+1A'),
     P(2, 3, r'解釋保險絲在這情況下的作用。', r'Explain the function of the fuse in this situation.',
       r'短路電流遠大於 13 A，保險絲線迅速熔斷，截斷電路。\quad 1\\電線不會長時間過熱，避免絕緣層熔化及火警。\quad 1',
       r'The short-circuit current is far above 13 A, so the fuse wire melts quickly and breaks the circuit. \quad 1\\The cables do not overheat for long, preventing melting of insulation and fire. \quad 1', '1+1')]))

# FS8 保險絲線熔斷時間實驗（表）
data = [('3.0', '不熔斷', 'did not melt'), ('4.0', '不熔斷', 'did not melt'), ('5.5', '42', '42'), ('7.0', '9', '9'), ('9.0', '2', '2')]
tz = tabfig(['電流／A', '熔斷所需時間／s'], [[a, b] for a, b, _ in data], spec='|c|c|')
te = tabfig(['current / A', 'time to melt / s'], [[a, c_] for a, _, c_ in data], spec='|c|c|')
Q.append(sq(2, F,
    r'一名學生在老師監督下，用可調電源把不同大小的電流通過一段保險絲線，量度保險絲線熔斷所需的時間（每次用一段新的保險絲線）。結果如下表。',
    r'Under a teacher’s supervision, a student passes different currents through a piece of fuse wire using a variable supply and measures the time taken for the wire to melt (a new piece of wire each time). The results are shown in the table.',
    [P(1, 2, r'這段保險絲線的額定值最可能是 3 A、5 A 還是 10 A？', r'Is the rating of this fuse wire most likely 3 A, 5 A or 10 A?',
       r'5 A（4.0 A 時不熔斷，5.5 A 時熔斷）\quad 1', r'5 A (it does not melt at 4.0 A but melts at 5.5 A) \quad 1', '1'),
     P(2, 3, r'解釋為何電流愈大，保險絲線熔斷所需的時間愈短。', r'Explain why the time to melt is shorter for a larger current.',
       r'保險絲線產生熱的功率 $P=I^2R$，電流愈大，發熱愈快。\quad 1\\溫度較快升至熔點，故熔斷時間較短。\quad 1',
       r'Heat is produced in the wire at a rate $P=I^2R$, which is larger for a larger current. \quad 1\\The wire reaches its melting point sooner, so it melts in a shorter time. \quad 1', '1+1'),
     P(1, 2, r'寫出這個實驗的一項安全措施。', r'State one safety precaution for this experiment.',
       r'把保險絲線放在耐熱墊上／用防護罩／戴護目鏡／用低電壓電源（任何一項）\quad 1',
       r'Place the wire on a heat-proof mat / use a safety screen / wear goggles / use a low-voltage supply (any one) \quad 1', '1')],
    fig_zh=tz, fig_en=te, cap_zh='表 1', cap_en='Table 1'))

# FS9 按摩椅
p, fl = 180, [1, 3, 5, 13]
I = p / V; r = pick(I, fl)
Q.append(sq(1, F,
    r'一張按摩椅的額定值為「220 V, %d W」。可供選擇的保險絲有 %s。' % (p, frs(fl)),
    r'A massage chair is rated ‘220 V, %d W’. Fuses of %s are available.' % (p, fre(fl)),
    [P(2, 3, r'求按摩椅正常運作時的電流。', r'Find the current in the chair when it works normally.',
       r'$I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (p, sf(I)), r'$I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (p, sf(I)), '1M+1A'),
     P(1, 2, r'應選用哪一個保險絲？', r'Which fuse should be used?',
       r'%g A \quad 1A' % r, r'%g A \quad 1A' % r, '1A'),
     P(1, 2, r'若裝上 13 A 保險絲，按摩椅能否運作？這樣做有甚麼問題？', r'If a 13 A fuse is fitted, will the chair work? What is the problem with doing so?',
       r'能運作，但故障令電流稍大時保險絲不會燒斷，電線可能過熱。\quad 1',
       r'It works, but the fuse will not blow when a fault makes the current somewhat larger, so the cable may overheat. \quad 1', '1')]))

# FS10 接地外殼 + 保險絲（圖）
Rp_ = 0.80
If_ = V / Rp_
def fcase(L):
    zh = L == 'zh'
    s = PIC
    s += r'\node[anchor=east] at (-0.1,2.6) {%s};\node[anchor=east] at (-0.1,1.3) {%s};\node[anchor=east] at (-0.1,0) {%s};' % (
        ('火線 L', '中線 N', '地線 E') if zh else ('live L', 'neutral N', 'earth E'))
    s += r'\draw (0,2.6) to[fuse,l={13 A}] (1.8,2.6) -- (6.6,2.6);'
    s += r'\draw (0,1.3) -- (6.6,1.3); \draw (0,0) -- (4.2,0) node[circ]{};'
    s += r'\draw (6.6,2.6) to[R] (6.6,1.3);'
    s += r'\node[anchor=west] at (6.95,1.95) {%s};' % ('發熱元件' if zh else 'heating element')
    s += r'\draw[dashed,thick] (4.2,-0.5) rectangle (9.6,3.2);'
    s += r'\node[anchor=north] at (6.9,-0.5) {%s};' % ('金屬外殼' if zh else 'metal case')
    s += r'\draw[thick,decorate,decoration={zigzag,amplitude=1.2pt,segment length=4pt}] (5.0,2.6) -- (4.25,1.95);'
    s += r'\node[anchor=west,font=\footnotesize] at (4.6,1.78) {%s};' % ('火線碰殼' if zh else 'fault')
    return s + END


Q.append(sq(3, F,
    r'圖示一部金屬外殼已接地的電焗爐的電路。因故障，火線碰到金屬外殼。由火線經外殼及地線返回的電路電阻為 %s $\Omega$。市電電壓為 220 V。' % sf(Rp_, 2),
    r'The figure shows the circuit of an electric oven with an earthed metal case. Because of a fault, the live wire touches the metal case. The resistance of the path from the live wire through the case and the earth wire is %s $\Omega$. The mains voltage is 220 V.' % sf(Rp_, 2),
    [P(2, 3, r'求故障時流經保險絲的電流（略去發熱元件的電流）。', r'Find the current through the fuse during the fault (neglect the current in the heating element).',
       r'$I=\dfrac{220}{%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(Rp_, 2), sf(If_)), r'$I=\dfrac{220}{%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(Rp_, 2), sf(If_)), '1M+1A'),
     P(2, 3, r'解釋地線和保險絲怎樣一起保護使用者。', r'Explain how the earth wire and the fuse together protect the user.',
       r'大電流經地線流到大地，令保險絲熔斷，截斷火線。\quad 1\\外殼不再帶電，有人觸摸也不會觸電。\quad 1',
       r'A large current flows through the earth wire to earth, which melts the fuse and cuts off the live wire. \quad 1\\The case is no longer live, so a person touching it gets no shock. \quad 1', '1+1'),
     P(2, 3, r'若地線斷了，火線碰到外殼後保險絲會否燒斷？有人觸摸外殼時會怎樣？', r'If the earth wire were broken, would the fuse blow after the live wire touches the case? What would happen if someone touched the case?',
       r'不會燒斷，因為沒有低電阻的路徑讓大電流流過。\quad 1\\外殼帶電，觸摸者會有電流經身體流到大地而觸電。\quad 1',
       r'No, because there is no low-resistance path for a large current. \quad 1\\The case is live; current flows through the person to earth and he gets a shock. \quad 1', '1+1')],
    fig_zh=fcase('zh'), fig_en=fcase('en'), cap_zh='圖 5', cap_en='Figure 5'))

# FS11 汽車電路
pr, ph_, fl = 24, 60, [10, 15, 20, 25]
Ir = pr / 12; Ih_ = 2 * ph_ / 12; Itot = Ir + Ih_; r = pick(Itot, fl)
Q.append(sq(2, F,
    r'一輛汽車的 12 V 電路中，一部 %d W 的收音機和兩盞各 %d W 的頭燈並聯，共用一個保險絲。可供選擇的保險絲有 %s。' % (pr, ph_, frs(fl)),
    r'In the 12 V circuit of a car, a %d W radio and two headlamps of %d W each are connected in parallel and share one fuse. Fuses of %s are available.' % (pr, ph_, fre(fl)),
    [P(2, 3, r'求三件電器同時運作時的總電流。', r'Find the total current when all three are working.',
       r'$I=\dfrac{%d+2\times%d}{12}$ \quad 1M\\$=%s$ A \quad 1A' % (pr, ph_, sf(Itot)), r'$I=\dfrac{%d+2\times%d}{12}$ \quad 1M\\$=%s$ A \quad 1A' % (pr, ph_, sf(Itot)), '1M+1A'),
     P(1, 2, r'應選用哪一個保險絲？', r'Which fuse should be used?',
       r'%g A \quad 1A' % r, r'%g A \quad 1A' % r, '1A'),
     P(2, 3, r'一部家用 220 V 電器的功率與這三件電器的總功率相同，但它的保險絲額定值卻小得多。解釋原因。', r'A 220 V household appliance has the same power as these three together, but its fuse rating is much smaller. Explain why.',
       r'$I=P/V$，功率相同時電壓愈高，電流愈小。\quad 1\\220 V 時電流只有 $\dfrac{%d}{220}=%s$ A，故保險絲額定值小得多。\quad 1' % (pr + 2 * ph_, sf((pr + 2 * ph_) / V)),
       r'$I=P/V$; for the same power, a higher voltage gives a smaller current. \quad 1\\At 220 V the current is only $\dfrac{%d}{220}=%s$ A, so the fuse rating is much smaller. \quad 1' % (pr + 2 * ph_, sf((pr + 2 * ph_) / V)), '1+1')]))

# FS12 照明電路（圖）
pl_, fr = 100, 5
nmax = math.floor(fr * V / pl_)
fz = branch('zh', [('L', '燈 1'), ('L', '燈 2'), ('L', '燈 3')], fuse='5 A', sw=True, step=2.4)
fe = branch('en', [('L', 'lamp 1'), ('L', 'lamp 2'), ('L', 'lamp 3')], fuse='5 A', sw=True, step=2.4)
Q.append(sq(2, F,
    r'圖示一個房間的照明電路，接 220 V 市電，裝有 5 A 保險絲。每盞燈的額定值為「220 V, %d W」，各有自己的開關。' % pl_,
    r'The figure shows the lighting circuit of a room on the 220 V mains, protected by a 5 A fuse. Each lamp is rated ‘220 V, %d W’ and has its own switch.' % pl_,
    [P(2, 3, r'求三盞燈全部亮着時流經保險絲的電流。', r'Find the current through the fuse when all three lamps are on.',
       r'$I=\dfrac{3\times%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (pl_, sf(3 * pl_ / V)), r'$I=\dfrac{3\times%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (pl_, sf(3 * pl_ / V)), '1M+1A'),
     P(2, 3, r'若電路再加裝相同的燈（全部亮着），最多可以共有多少盞燈，保險絲才不會燒斷？', r'If more identical lamps are added (all on), what is the maximum total number of lamps without blowing the fuse?',
       r'$n\le\dfrac{5\times220}{%d}=%s$ \quad 1M\\最多 %d 盞 \quad 1A' % (pl_, sf(fr * V / pl_), nmax), r'$n\le\dfrac{5\times220}{%d}=%s$ \quad 1M\\at most %d lamps \quad 1A' % (pl_, sf(fr * V / pl_), nmax), '1M+1A'),
     P(1, 2, r'為何開關和保險絲都接在火線上？', r'Why are the switches and the fuse both in the live wire?',
       r'開關斷開或保險絲燒斷時，燈便與火線斷開，更換燈泡時不會觸電。\quad 1',
       r'When a switch is open or the fuse blows, the lamp is disconnected from the live wire, so there is no shock when changing the bulb. \quad 1', '1')],
    fig_zh=fz, fig_en=fe, cap_zh='圖 6', cap_en='Figure 6'))

# FS13 示波器電流波形（圖）
Ip = 11.0; Tms = 20
Irms = Ip / math.sqrt(2); fl = [5, 10, 13]
r = pick(Irms, fl)
sg = sine('zh', Ip, Tms, 40, 12, 8, 6)
Q.append(sq(3, F,
    r'圖示流經一部接市電的電暖爐的交流電流 $I$ 隨時間 $t$ 的變化。保險絲的額定值指方均根值。可供選擇的保險絲有 %s。' % frs(fl),
    r'The graph shows how the alternating current $I$ through a heater on the mains varies with time $t$. Fuse ratings are r.m.s. values. Fuses of %s are available.' % fre(fl),
    [P(2, 3, r'由圖讀出電流的峰值及頻率。', r'From the graph, find the peak value and the frequency of the current.',
       r'峰值 $=%s$ A \quad 1A\\週期 $=20$ ms，$f=\dfrac{1}{0.020}=50$ Hz \quad 1A' % sf(Ip), r'Peak value $=%s$ A \quad 1A\\Period $=20$ ms, $f=\dfrac{1}{0.020}=50$ Hz \quad 1A' % sf(Ip), '1A+1A'),
     P(2, 3, r'求電流的方均根值。', r'Find the r.m.s. value of the current.',
       r'$I_{\mathrm{rms}}=\dfrac{%s}{\sqrt2}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(Ip), sf(Irms)), r'$I_{\mathrm{rms}}=\dfrac{%s}{\sqrt2}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(Ip), sf(Irms)), '1M+1A'),
     P(2, 2, r'應選用哪一個保險絲？一名學生說應選 13 A，因為電流最大可達 %s A。指出他的錯處。' % sf(Ip), r'Which fuse should be used? A student says 13 A should be chosen because the current reaches %s A. Point out his mistake.' % sf(Ip),
       r'%g A \quad 1A\\保險絲額定值要與方均根值 %s A 比較，不是峰值。\quad 1' % (r, sf(Irms)), r'%g A \quad 1A\\The fuse rating should be compared with the r.m.s. value %s A, not the peak value. \quad 1' % (r, sf(Irms)), '1A+1')],
    fig=sg, cap_zh='圖 7', cap_en='Figure 7'))

# FS14 保險絲原理
Q.append(sq(1, F,
    r'電器的插頭內通常裝有保險絲。',
    r'A fuse is usually fitted in the plug of an appliance.',
    [P(2, 3, r'描述保險絲怎樣運作。', r'Describe how a fuse works.',
       r'保險絲是一段熔點低的幼金屬線。\quad 1\\電流超過額定值時，它因電流的熱效應而熔斷，截斷電路。\quad 1',
       r'A fuse is a short, thin metal wire with a low melting point. \quad 1\\When the current exceeds the rating, it melts due to the heating effect of current and breaks the circuit. \quad 1', '1+1'),
     P(2, 3, r'為何保險絲要與電器串聯，並接在火線上？', r'Why must the fuse be in series with the appliance and in the live wire?',
       r'串聯時流經電器的電流全部流經保險絲。\quad 1\\接在火線上，燒斷後電器便與火線斷開，不帶電。\quad 1',
       r'In series, all the current in the appliance passes through the fuse. \quad 1\\In the live wire, the appliance is disconnected from the live wire when it blows, so it is not live. \quad 1', '1+1')]))

# FS15 錫紙代替保險絲
p, fr, Ifault, Rc = 800, 5, 12.0, 0.20
In_ = p / V
ratio = (Ifault / In_) ** 2
Q.append(sq(3, F,
    r'一個電焗爐的額定值為「220 V, %d W」，插頭裝有 5 A 保險絲。電焗爐的電線電阻為 %s $\Omega$。某次故障令電流增至 %s A。' % (p, sf(Rc, 2), sf(Ifault)),
    r'An oven rated ‘220 V, %d W’ has a 5 A fuse in its plug. The resistance of the oven’s cable is %s $\Omega$. A fault makes the current rise to %s A.' % (p, sf(Rc, 2), sf(Ifault)),
    [P(1, 2, r'5 A 保險絲會否燒斷？', r'Will the 5 A fuse blow?',
       r'會，因為 %s A 大於 5 A。\quad 1' % sf(Ifault), r'Yes, because %s A exceeds 5 A. \quad 1' % sf(Ifault), '1'),
     P(2, 3, r'求故障時與正常運作時，電線產生熱的功率之比。', r'Find the ratio of the rate of heating in the cable during the fault to that in normal operation.',
       r'正常電流 $=\dfrac{%d}{220}=%s$ A \quad 1M\\比 $=\left(\dfrac{%s}{%s}\right)^2=%s$ \quad 1A' % (p, sf(In_), sf(Ifault), sf(In_), sf(ratio)),
       r'Normal current $=\dfrac{%d}{220}=%s$ A \quad 1M\\Ratio $=\left(\dfrac{%s}{%s}\right)^2=%s$ \quad 1A' % (p, sf(In_), sf(Ifault), sf(In_), sf(ratio)), '1M+1A'),
     P(2, 3, r'有人用一張錫紙代替燒斷了的保險絲。解釋這樣做的危險。', r'Someone replaces the blown fuse with a piece of aluminium foil. Explain the danger of doing so.',
       r'錫紙要很大的電流才熔斷（或不會熔斷）。\quad 1\\故障時電路不會截斷，電線過熱，可引致火警。\quad 1',
       r'The foil needs a very large current to melt (or does not melt). \quad 1\\In a fault the circuit is not broken, so the cable overheats and may cause a fire. \quad 1', '1+1')]))

# FS16 浴室熱水爐
p, fl = 3200, [10, 16, 20, 32]
I = p / V; r = pick(I, fl)
Rb = 2000
Ib = V / Rb
Q.append(sq(3, F,
    r'浴室內一部 %s kW 的電熱水爐經一個微型斷路器和一個漏電斷路器接到 220 V 市電。漏電斷路器在漏電電流達 30 mA 時跳掣。' % sf(p / 1000, 2),
    r'A %s kW electric water heater in a bathroom is connected to the 220 V mains through an MCB and an RCCB. The RCCB trips when the leakage current reaches 30 mA.' % sf(p / 1000, 2),
    [P(2, 3, r'可供選擇的微型斷路器有 %s。選出最合適的一個，並列出計算。' % frs(fl), r'MCBs of %s are available. Choose the most suitable one, showing your working.' % fre(fl),
       r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\%g A \quad 1A' % (p, sf(I), r), r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\%g A \quad 1A' % (p, sf(I), r), '1M+1A'),
     P(2, 3, r'一名濕身的人觸摸了帶電部分，他身體與大地之間的電阻約為 %d $\Omega$。求流經他身體的電流，並判斷漏電斷路器會否跳掣。' % Rb, r'A wet person touches a live part. The resistance between his body and the earth is about %d $\Omega$. Find the current through his body and decide whether the RCCB trips.' % Rb,
       r'$I=\dfrac{220}{%d}=%s$ A $=%s$ mA \quad 1M\\大於 30 mA，漏電斷路器跳掣。\quad 1A' % (Rb, sf(Ib, 2), sf(Ib * 1000)),
       r'$I=\dfrac{220}{%d}=%s$ A $=%s$ mA \quad 1M\\It exceeds 30 mA, so the RCCB trips. \quad 1A' % (Rb, sf(Ib, 2), sf(Ib * 1000)), '1M+1A'),
     P(1, 2, r'解釋為何單靠微型斷路器不能保護這個人。', r'Explain why the MCB alone cannot protect this person.',
       r'%s A 遠小於微型斷路器的額定值 %g A，它不會跳掣。\quad 1' % (sf(Ib, 2), r), r'%s A is far below the MCB rating of %g A, so it does not trip. \quad 1' % (sf(Ib, 2), r), '1')]))

# FS17 兩個保險絲的發熱比較
R3, R13, Iu = 0.15, 0.010, 2.5
P3_, P13_ = Iu ** 2 * R3, Iu ** 2 * R13
Q.append(sq(2, F,
    r'一個 3 A 保險絲的電阻為 %s $\Omega$，一個 13 A 保險絲的電阻為 %s $\Omega$（兩者以相同物料製成）。一部電器的正常工作電流為 %s A。' % (sf(R3, 2), sf(R13, 2), sf(Iu, 2)),
    r'A 3 A fuse has a resistance of %s $\Omega$ and a 13 A fuse has a resistance of %s $\Omega$ (both made of the same material). An appliance has a normal working current of %s A.' % (sf(R3, 2), sf(R13, 2), sf(Iu, 2)),
    [P(2, 3, r'求電流為 %s A 時，每個保險絲產生熱的功率。' % sf(Iu, 2), r'Find the rate of heat produced in each fuse when the current is %s A.' % sf(Iu, 2),
       r'3 A：$P=%s^2\times%s=%s$ W \quad 1A\\13 A：$P=%s^2\times%s=%s$ W \quad 1A' % (sf(Iu, 2), sf(R3, 2), sf(P3_), sf(Iu, 2), sf(R13, 2), sf(P13_)),
       r'3 A: $P=%s^2\times%s=%s$ W \quad 1A\\13 A: $P=%s^2\times%s=%s$ W \quad 1A' % (sf(Iu, 2), sf(R3, 2), sf(P3_), sf(Iu, 2), sf(R13, 2), sf(P13_)), '1A+1A'),
     P(2, 3, r'由此解釋為何 3 A 保險絲的保險絲線較 13 A 的幼。', r'Hence explain why the wire of a 3 A fuse is thinner than that of a 13 A fuse.',
       r'幼線電阻較大，同一電流下發熱較多。\quad 1\\所以較小的電流已足以令它熔斷，額定值較小。\quad 1',
       r'A thinner wire has a larger resistance, so more heat is produced for the same current. \quad 1\\So a smaller current is enough to melt it, giving a smaller rating. \quad 1', '1+1')]))

# FS18 表：三件電器選保險絲
ap = [('抽濕機', 'dehumidifier', 280), ('電暖爐', 'heater', 2400), ('雪糕機', 'ice-cream maker', 150)]
fl = [1, 3, 5, 13]
rr = [pick(p_ / V, fl) for *_, p_ in ap]
tz = tabfig(['電器', '功率／W'], [[a, '%d' % p_] for a, _, p_ in ap])
te = tabfig(['appliance', 'power / W'], [[b, '%d' % p_] for _, b, p_ in ap])
Q.append(sq(1, F,
    r'下表列出三件接 220 V 市電的電器。可供選擇的保險絲有 %s。' % frs(fl),
    r'The table lists three appliances on the 220 V mains. Fuses of %s are available.' % fre(fl),
    [P(3, 4, r'求每件電器的正常工作電流，並為每件電器選出最合適的保險絲。', r'Find the normal current of each appliance and choose the most suitable fuse for each.',
       r'抽濕機：$%s$ A，%g A；電暖爐：$%s$ A，%g A；雪糕機：$%s$ A，%g A \quad 3×1' % (sf(280 / V), rr[0], sf(2400 / V), rr[1], sf(150 / V), rr[2]),
       r'Dehumidifier: $%s$ A, %g A; heater: $%s$ A, %g A; ice-cream maker: $%s$ A, %g A \quad 3×1' % (sf(280 / V), rr[0], sf(2400 / V), rr[1], sf(150 / V), rr[2]), '3×1'),
     P(1, 2, r'為何不應為三件電器都裝上 13 A 保險絲？', r'Why should a 13 A fuse not be fitted to all three appliances?',
       r'13 A 遠高於抽濕機和雪糕機的電流，故障時保險絲不會燒斷，電線可能過熱。\quad 1',
       r'13 A is far above the currents of the dehumidifier and the ice-cream maker; in a fault the fuse would not blow and the cable could overheat. \quad 1', '1')],
    fig_zh=tz, fig_en=te, cap_zh='表 2', cap_en='Table 2'))

# FS19 兩個發熱元件的電暖爐，5 A 保險絲
pA_, pB_, fr = 800, 1200, 5
IA_, IB_, IAB = pA_ / V, pB_ / V, (pA_ + pB_) / V
fl = [3, 5, 10, 13]
r = pick(IAB, fl)
Q.append(sq(3, F,
    r'一部接 220 V 市電的電暖爐有兩個並聯的發熱元件 A (%d W) 和 B (%d W)。用者可以只開 A、只開 B，或 A 和 B 同時開。插頭裝有 5 A 保險絲。可供選擇的保險絲有 %s。' % (pA_, pB_, frs(fl)),
    r'A heater on the 220 V mains has two heating elements A (%d W) and B (%d W) in parallel. The user can switch on A only, B only, or both. The plug has a 5 A fuse. Fuses of %s are available.' % (pA_, pB_, fre(fl)),
    [P(3, 4, r'求三種設定下的電流，並指出哪些設定會令 5 A 保險絲燒斷。', r'Find the current in each of the three settings and state which setting(s) would blow the 5 A fuse.',
       r'只開 A：$%s$ A；只開 B：$%s$ A \quad 1A\\A 和 B：$%s$ A \quad 1A\\「只開 B」和「A 和 B 同時開」的電流都大於 5 A，會令保險絲燒斷。\quad 1' % (sf(IA_), sf(IB_), sf(IAB)),
       r'A only: $%s$ A; B only: $%s$ A \quad 1A\\A and B: $%s$ A \quad 1A\\‘B only’ and ‘A and B together’ both give currents above 5 A and blow the fuse. \quad 1' % (sf(IA_), sf(IB_), sf(IAB)), '1A+1A+1'),
     P(1, 2, r'建議合適的保險絲額定值。', r'Suggest a suitable fuse rating.',
       r'%g A \quad 1A' % r, r'%g A \quad 1A' % r, '1A'),
     P(1, 2, r'有人建議改用 13 A 保險絲「以防萬一」。這建議是否恰當？解釋。', r'Someone suggests using a 13 A fuse ‘just in case’. Is this suitable? Explain.',
       r'不恰當。13 A 遠高於最大正常電流 %s A，電流稍大時保險絲不會燒斷，失去保護作用。\quad 1' % sf(IAB),
       r'No. 13 A is far above the maximum normal current %s A, so the fuse would not blow for a moderate excess current and gives no protection. \quad 1' % sf(IAB), '1')]))

# FS20 220 V 電暖爐誤用於 110 V
p = 1000
Rh = V ** 2 / p
I110 = 110 / Rh; P110 = 110 ** 2 / Rh
Q.append(sq(2, F,
    r'一部額定值為「220 V, %d W」的電暖爐裝有 5 A 保險絲。有人把它帶到市電電壓為 110 V 的國家使用。假設發熱元件的電阻不變。' % p,
    r'A heater rated ‘220 V, %d W’ is fitted with a 5 A fuse. Someone takes it to a country where the mains voltage is 110 V. Assume the resistance of the heating element is constant.' % p,
    [P(1, 2, r'求發熱元件的電阻。', r'Find the resistance of the heating element.',
       r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{%d}=%s\ \Omega$ \quad 1A' % (p, sf(Rh)), r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{%d}=%s\ \Omega$ \quad 1A' % (p, sf(Rh)), '1A'),
     P(2, 3, r'求電暖爐在 110 V 下的電流和功率。', r'Find the current and the power of the heater at 110 V.',
       r'$I=\dfrac{110}{%s}=%s$ A \quad 1A\\$P=VI=110\times%s=%s$ W \quad 1A' % (sf(Rh), sf(I110), sf(I110), sf(P110)),
       r'$I=\dfrac{110}{%s}=%s$ A \quad 1A\\$P=VI=110\times%s=%s$ W \quad 1A' % (sf(Rh), sf(I110), sf(I110), sf(P110)), '1A+1A'),
     P(1, 2, r'一名學生說：「在 110 V 下電流會加倍，所以要換 10 A 保險絲。」指出他的錯處。', r'A student says, ‘At 110 V the current doubles, so a 10 A fuse is needed.’ Point out his mistake.',
       r'電阻不變，電壓減半時電流也減半（%s A），5 A 保險絲不會燒斷，不用換。\quad 1' % sf(I110),
       r'With constant resistance, halving the voltage halves the current (%s A); the 5 A fuse will not blow and need not be changed. \quad 1' % sf(I110), '1')]))

# =====================================================================
# 多個電器同一插座：SQ（10 題）
# =====================================================================

# KS1 拖板（圖）+ 加熨斗
dev = [('電水煲', 'kettle', 1500), ('多士爐', 'toaster', 850), ('收音機', 'radio', 30)]
pt = sum(d_[2] for d_ in dev); It = pt / V
pi_ = 1000; It2 = (pt + pi_) / V
Q.append(sq(1, K,
    r'圖示一個接 220 V 市電的拖板，插頭裝有 13 A 保險絲。三件電器同時使用。',
    r'The figure shows an extension board on the 220 V mains. Its plug has a 13 A fuse. The three appliances are used at the same time.',
    [P(2, 3, r'求流經拖板插頭的總電流。', r'Find the total current through the plug of the board.',
       r'$I=\dfrac{%d+%d+%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (dev[0][2], dev[1][2], dev[2][2], sf(It)),
       r'$I=\dfrac{%d+%d+%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (dev[0][2], dev[1][2], dev[2][2], sf(It)), '1M+1A'),
     P(2, 3, r'可否在第四個插位插上一個 %d W 的熨斗同時使用？列出計算。' % pi_, r'Can a %d W iron be plugged into the fourth outlet and used at the same time? Show your working.' % pi_,
       r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\大於 13 A，保險絲會燒斷，故不可以。\quad 1A' % (pt + pi_, sf(It2)),
       r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\This exceeds 13 A, so the fuse would blow: no. \quad 1A' % (pt + pi_, sf(It2)), '1M+1A')],
    fig_zh=board('zh', ['%s\\\\%d W' % (a, p_) for a, _, p_ in dev] + [None], n=4),
    fig_en=board('en', ['%s\\\\%d W' % (b, p_) for _, b, p_ in dev] + [None], n=4), cap_zh='圖 8', cap_en='Figure 8'))

# KS2 廚房分支（圖）
ap = [('洗碗機', 'dishwasher', 1800), ('咖啡機', 'coffee machine', 1000), ('多士爐', 'toaster', 900)]
Ii = [p_ / V for *_, p_ in ap]; Itt = sum(Ii)
assert Itt > 15 and Ii[0] + Ii[1] < 15 and Ii[0] + Ii[2] < 15
fz = branch('zh', [('R', '%s\\\\%d W' % (a, p_)) for a, _, p_ in ap], fuse='15 A', step=3.5)
fe = branch('en', [('R', '%s\\\\%d W' % (b, p_)) for _, b, p_ in ap], fuse='15 A', step=3.5)
Q.append(sq(2, K,
    r'圖示一條廚房分支電路，接 220 V 市電，裝有 15 A 斷路器。',
    r'The figure shows a kitchen branch circuit on the 220 V mains, protected by a 15 A circuit breaker.',
    [P(2, 3, r'求每件電器正常運作時的電流。', r'Find the current in each appliance when working normally.',
       r'洗碗機 %s A、咖啡機 %s A、多士爐 %s A \quad 1M+1A' % tuple(sf(x) for x in Ii),
       r'dishwasher %s A, coffee machine %s A, toaster %s A \quad 1M+1A' % tuple(sf(x) for x in Ii), '1M+1A'),
     P(2, 3, r'三件電器可否同時使用？解釋。', r'Can all three be used at the same time? Explain.',
       r'總電流 $=%s$ A \quad 1\\大於 15 A，斷路器會跳掣，故不可以。\quad 1' % sf(Itt),
       r'Total current $=%s$ A \quad 1\\This exceeds 15 A, so the breaker trips: no. \quad 1' % sf(Itt), '1+1'),
     P(1, 2, r'洗碗機運作時，可以再同時使用哪一件電器？', r'While the dishwasher is working, which one other appliance can be used at the same time?',
       r'咖啡機或多士爐其中一件（總電流分別為 %s A 或 %s A，都少於 15 A）\quad 1' % (sf(Ii[0] + Ii[1]), sf(Ii[0] + Ii[2])),
       r'Either the coffee machine or the toaster (total %s A or %s A, both below 15 A) \quad 1' % (sf(Ii[0] + Ii[1]), sf(Ii[0] + Ii[2])), '1')],
    fig_zh=fz, fig_en=fe, cap_zh='圖 9', cap_en='Figure 9'))

# KS3 電流—時間圖（開及關）
gp = [(0, 2.0), (2, 8.0), (5, 15.0), (6, 9.0), (10, 9.0)]
_H = 6.0 * 8 / 10
gfig = graph(10, 16, 10, 8, '$t$ / min', r'$I$ / A', gp, W=6.0, minor=2,
             extra=r'\draw[dashed,thick] (0,%.3f) -- (6.0,%.3f);' % (13 * _H / 16, 13 * _H / 16))
dI2 = 8.0 - 2.0; P2 = dI2 * V
dI3 = 15.0 - 8.0; dIo = 15.0 - 9.0
Q.append(sq(2, K,
    r'一個拖板接 220 V 市電，插頭裝有 13 A 保險絲。圖示拖板總電流 $I$ 隨時間 $t$ 的變化（虛線表示 13 A）。$t=0$ 時只有一部雪櫃在運作；$t=2$ min 時開動一個電水煲；$t=5$ min 時再開動一部電暖爐；$t=6$ min 時關掉其中一件電器。',
    r'An extension board on the 220 V mains has a 13 A fuse in its plug. The graph shows how the total current $I$ in the board varies with time $t$ (the dashed line shows 13 A). At $t=0$ only a refrigerator is working; at $t=2$ min an electric kettle is switched on; at $t=5$ min a heater is also switched on; at $t=6$ min one of the appliances is switched off.',
    [P(2, 3, r'求電水煲的功率。', r'Find the power of the kettle.',
       r'電水煲的電流 $=8.0-2.0=6.0$ A \quad 1M\\$P=220\times6.0=%s$ W \quad 1A' % sf(P2),
       r'Current of kettle $=8.0-2.0=6.0$ A \quad 1M\\$P=220\times6.0=%s$ W \quad 1A' % sf(P2), '1M+1A'),
     P(2, 3, r'解釋為何在 $t=5$ min 至 6 min 期間的情況危險。', r'Explain why the situation between $t=5$ min and 6 min is dangerous.',
       r'總電流 15.0 A 超過 13 A，拖板超載。\quad 1\\電線發熱 ($I^2R$) 增加，可能過熱，甚至引致火警（電流只略高於 13 A，保險絲未必即時熔斷）。\quad 1',
       r'The total current 15.0 A exceeds 13 A, so the board is overloaded. \quad 1\\The heating ($I^2R$) in the cable increases and it may overheat, possibly causing a fire (the current is only a little above 13 A, so the fuse may not melt at once). \quad 1', '1+1'),
     P(2, 3, r'在 $t=6$ min 時被關掉的是哪一件電器？解釋。', r'Which appliance was switched off at $t=6$ min? Explain.',
       r'電流減少 $15.0-9.0=%s$ A。\quad 1\\電暖爐的電流為 $15.0-8.0=%s$ A，電水煲為 6.0 A，故被關掉的是電水煲。\quad 1' % (sf(dIo, 2), sf(dI3, 2)),
       r'The current falls by $15.0-9.0=%s$ A. \quad 1\\The heater draws $15.0-8.0=%s$ A and the kettle 6.0 A, so the kettle was switched off. \quad 1' % (sf(dIo, 2), sf(dI3, 2)), '1+1')],
    fig=gfig, cap_zh='圖 10', cap_en='Figure 10'))

# KS4 拖板電線發熱、捲線盤
Rw = 0.16
I1_, I2_ = 13.0, 20.0
H1, H2 = I1_ ** 2 * Rw, I2_ ** 2 * Rw
Q.append(sq(3, K,
    r'一個捲線式拖板（電線可捲在線轆上）的電線，火線和中線合計電阻為 %s $\Omega$，接 220 V 市電。' % sf(Rw, 2),
    r'A cable-reel extension board (the cable can be wound on a drum) has a cable whose live and neutral conductors together have a resistance of %s $\Omega$. It is on the 220 V mains.' % sf(Rw, 2),
    [P(2, 3, r'拖板的電器共抽取 %s A 時，求電線產生熱的功率。' % sf(I1_), r'Find the rate of heat produced in the cable when the appliances draw %s A in total.' % sf(I1_),
       r'$P=I^2R=%s^2\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sf(I1_), sf(Rw, 2), sf(H1)), r'$P=I^2R=%s^2\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sf(I1_), sf(Rw, 2), sf(H1)), '1M+1A'),
     P(2, 3, r'若拖板超載，電流增至 %s A，電線發熱的功率變為原來的多少倍？' % sf(I2_), r'If the board is overloaded and the current rises to %s A, how many times as large does the heating in the cable become?' % sf(I2_),
       r'$\dfrac{P_2}{P_1}=\left(\dfrac{%s}{%s}\right)^2$ \quad 1M\\$=%s$ 倍 \quad 1A' % (sf(I2_), sf(I1_), sf(H2 / H1)),
       r'$\dfrac{P_2}{P_1}=\left(\dfrac{%s}{%s}\right)^2$ \quad 1M\\$=%s$ times \quad 1A' % (sf(I2_), sf(I1_), sf(H2 / H1)), '1M+1A'),
     P(2, 3, r'說明書提醒用者：「使用大功率電器時，應把電線完全拉出線轆。」解釋原因。', r'The instructions say, ‘Unwind the cable completely from the drum when using high-power appliances.’ Explain why.',
       r'電流大時電線發熱多。\quad 1\\捲起的電線熱量不易散失，溫度會升得很高，絕緣層可能熔化，引致火警。\quad 1',
       r'With a large current, much heat is produced in the cable. \quad 1\\A wound cable cannot lose heat easily, so its temperature rises a lot and the insulation may melt, causing a fire. \quad 1', '1+1')]))

# KS5 若電器串聯
ph1 = 1100
Rh1 = V ** 2 / ph1
Is_ = V / (2 * Rh1); Ps_ = Is_ ** 2 * Rh1
Q.append(sq(2, K,
    r'家中插座的電器以並聯方式連接。一名學生想知道若兩部「220 V, %d W」的電暖爐串聯接到 220 V 市電會怎樣。假設電阻不變。' % ph1,
    r'Appliances on household sockets are connected in parallel. A student wonders what would happen if two heaters rated ‘220 V, %d W’ were connected in series to the 220 V mains. Assume constant resistance.' % ph1,
    [P(1, 2, r'求每部電暖爐的電阻。', r'Find the resistance of each heater.',
       r'$R=\dfrac{220^2}{%d}=%s\ \Omega$ \quad 1A' % (ph1, sf(Rh1)), r'$R=\dfrac{220^2}{%d}=%s\ \Omega$ \quad 1A' % (ph1, sf(Rh1)), '1A'),
     P(3, 4, r'求串聯時的電流及每部電暖爐的功率。', r'Find the current and the power of each heater when they are in series.',
       r'$I=\dfrac{220}{2\times%s}=%s$ A \quad 1M+1A\\$P=I^2R=%s^2\times%s=%s$ W \quad 1A' % (sf(Rh1), sf(Is_), sf(Is_), sf(Rh1), sf(Ps_)),
       r'$I=\dfrac{220}{2\times%s}=%s$ A \quad 1M+1A\\$P=I^2R=%s^2\times%s=%s$ W \quad 1A' % (sf(Rh1), sf(Is_), sf(Is_), sf(Rh1), sf(Ps_)), '1M+1A+1A'),
     P(2, 3, r'由此寫出家居電器以並聯方式連接的兩個好處。', r'Hence state two advantages of connecting household appliances in parallel.',
       r'每件電器兩端都有 220 V，以額定功率運作。\quad 1\\每件電器可獨立開關；一件壞了不影響其他。\quad 1',
       r'Each appliance has 220 V and works at its rated power. \quad 1\\Each can be switched on and off independently; one failing does not affect the others. \quad 1', '1+1')]))

# KS6 表：選拖板保險絲
ap = [('電視機', 'television', 150), ('遊戲機', 'game console', 200), ('音響', 'speakers', 80), ('座地燈', 'floor lamp', 40)]
pt = sum(p_ for *_, p_ in ap); It = pt / V
fl = [1, 3, 5, 13]
r = pick(It, fl)
tz = tabfig(['電器', '功率／W'], [[a, '%d' % p_] for a, _, p_ in ap])
te = tabfig(['appliance', 'power / W'], [[b, '%d' % p_] for _, b, p_ in ap])
Q.append(sq(1, K,
    r'下表列出客廳內插在同一個拖板上的四件電器，拖板接 220 V 市電。可供選擇的保險絲有 %s。' % frs(fl),
    r'The table lists four appliances in a living room plugged into the same extension board on the 220 V mains. Fuses of %s are available.' % fre(fl),
    [P(2, 3, r'求四件電器同時使用時的總電流。', r'Find the total current when all four are used together.',
       r'$P=%d$ W \quad 1M\\$I=\dfrac{%d}{220}=%s$ A \quad 1A' % (pt, pt, sf(It)), r'$P=%d$ W \quad 1M\\$I=\dfrac{%d}{220}=%s$ A \quad 1A' % (pt, pt, sf(It)), '1M+1A'),
     P(1, 2, r'若拖板只會用於這四件電器，它的插頭應裝哪一個保險絲？', r'If the board is used only for these four appliances, which fuse should its plug have?',
       r'%g A \quad 1A' % r, r'%g A \quad 1A' % r, '1A'),
     P(1, 2, r'把座地燈關掉，流經電視機的電流會怎樣改變？', r'If the floor lamp is switched off, how does the current in the television change?',
       r'不變，因為各電器並聯，電視機兩端仍是 220 V。\quad 1', r'It is unchanged, because the appliances are in parallel and the television still has 220 V. \quad 1', '1')],
    fig_zh=tz, fig_en=te, cap_zh='表 3', cap_en='Table 3'))

# KS7 辦公室：可加多少部暖爐
fr, pcopy, pprint, phe = 15, 1400, 500, 600
used = pcopy + pprint
nh = math.floor((fr * V - used) / phe)
Q.append(sq(2, K,
    r'辦公室一條分支電路接 220 V 市電，裝有 %d A 斷路器。分支上有一部 %d W 的影印機和一部 %d W 的打印機在運作。' % (fr, pcopy, pprint),
    r'An office branch circuit on the 220 V mains has a %d A circuit breaker. A %d W photocopier and a %d W printer on the branch are working.' % (fr, pcopy, pprint),
    [P(2, 3, r'求分支電路現時的電流。', r'Find the present current in the branch circuit.',
       r'$I=\dfrac{%d+%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (pcopy, pprint, sf(used / V)), r'$I=\dfrac{%d+%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (pcopy, pprint, sf(used / V)), '1M+1A'),
     P(2, 3, r'冬天時職員想在同一分支加開數部 %d W 的小型暖爐。最多可加多少部，斷路器才不會跳掣？' % phe, r'In winter, the staff want to add some %d W small heaters on the same branch. What is the maximum number that can be added without tripping the breaker?' % phe,
       r'可再用功率 $=%d\times220-%d=%d$ W \quad 1M\\$\dfrac{%d}{%d}=%s$，最多 %d 部 \quad 1A' % (fr, used, fr * V - used, fr * V - used, phe, sf((fr * V - used) / phe), nh),
       r'Spare power $=%d\times220-%d=%d$ W \quad 1M\\$\dfrac{%d}{%d}=%s$, so at most %d \quad 1A' % (fr, used, fr * V - used, fr * V - used, phe, sf((fr * V - used) / phe), nh), '1M+1A'),
     P(1, 2, r'為何把斷路器換成額定值更大的斷路器並不是好的解決方法？', r'Why is replacing the breaker with one of a higher rating not a good solution?',
       r'分支電線只能安全承受約 %d A，電流更大時電線會過熱，而較大的斷路器不會跳掣。\quad 1' % fr,
       r'The branch cable can safely carry only about %d A; a larger current would overheat it while the larger breaker would not trip. \quad 1' % fr, '1')]))

# KS8 多位轉插（萬能插）
ap = [('電暖爐', 'heater', 2000), ('熨斗', 'iron', 900)]
pt = sum(p_ for *_, p_ in ap); It = pt / V
Q.append(sq(2, K,
    r'一名學生用一個多位轉插把一部 %d W 的電暖爐和一個 %d W 的熨斗插在同一個 220 V、13 A 的牆上插座。' % (ap[0][2], ap[1][2]),
    r'A student uses a multi-way adaptor to connect a %d W heater and a %d W iron to the same 220 V, 13 A wall socket.' % (ap[0][2], ap[1][2]),
    [P(2, 3, r'求流經牆上插座的總電流。', r'Find the total current through the wall socket.',
       r'$I=\dfrac{%d+%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (ap[0][2], ap[1][2], sf(It)), r'$I=\dfrac{%d+%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (ap[0][2], ap[1][2], sf(It)), '1M+1A'),
     P(2, 3, r'過了一段時間，學生發覺轉插和插座變得很熱，但保險絲沒有燒斷。解釋原因。', r'After some time, the student finds that the adaptor and the socket become very hot, but no fuse has blown. Explain why.',
       r'每件電器插頭內的保險絲只通過該電器自己的電流（%s A 和 %s A），都不超過其額定值，故不會燒斷。\quad 1\\但流經轉插和插座的總電流 %s A 超過插座的 13 A 額定值，接觸點的電阻產生大量熱 ($I^2R$)。\quad 1' % (sf(ap[0][2] / V), sf(ap[1][2] / V), sf(It)),
       r'The fuse in each plug carries only the current of its own appliance (%s A and %s A), which does not exceed its rating, so no fuse blows. \quad 1\\But the total current %s A through the adaptor and the socket exceeds the 13 A rating of the socket, and the resistance of the contacts produces much heat ($I^2R$). \quad 1' % (sf(ap[0][2] / V), sf(ap[1][2] / V), sf(It)), '1+1'),
     P(1, 2, r'建議一個較安全的做法。', r'Suggest a safer practice.',
       r'把兩件電器分別插在不同的牆上插座（最好在不同電路），或不要同時使用。\quad 1',
       r'Plug the two appliances into separate wall sockets (preferably on different circuits), or do not use them at the same time. \quad 1', '1')]))

# KS9 露營車 24 V
fr, pf, ptv, pl_ = 10, 120, 48, 5
spare = fr * 24 - pf - ptv
nl = math.floor(spare / pl_)
Q.append(sq(2, K,
    r'一部露營車用 24 V 電池供電，電池輸出端裝有 %d A 保險絲。一部 %d W 的雪櫃和一部 %d W 的電視機並聯在電池上運作。車內另有一些「24 V, %d W」的 LED 燈可並聯接上。' % (fr, pf, ptv, pl_),
    r'A camper van is powered by a 24 V battery with a %d A fuse at its output. A %d W refrigerator and a %d W television are working in parallel across the battery. Some LED lamps rated ‘24 V, %d W’ can also be connected in parallel.' % (fr, pf, ptv, pl_),
    [P(2, 3, r'求雪櫃和電視機同時運作時，流經保險絲的電流。', r'Find the current through the fuse when the refrigerator and the television are working.',
       r'$I=\dfrac{%d+%d}{24}$ \quad 1M\\$=%s$ A \quad 1A' % (pf, ptv, sf((pf + ptv) / 24)), r'$I=\dfrac{%d+%d}{24}$ \quad 1M\\$=%s$ A \quad 1A' % (pf, ptv, sf((pf + ptv) / 24)), '1M+1A'),
     P(2, 3, r'最多可再接上多少盞 LED 燈，保險絲才不會燒斷？', r'What is the maximum number of LED lamps that can be added without blowing the fuse?',
       r'可再用功率 $=%d\times24-%d-%d=%d$ W \quad 1M\\$\dfrac{%d}{%d}=%s$，最多 %d 盞 \quad 1A' % (fr, pf, ptv, spare, spare, pl_, sf(spare / pl_), nl),
       r'Spare power $=%d\times24-%d-%d=%d$ W \quad 1M\\$\dfrac{%d}{%d}=%s$, so at most %d lamps \quad 1A' % (fr, pf, ptv, spare, spare, pl_, sf(spare / pl_), nl), '1M+1A')]))

# KS10 街市攤檔（表）+ 用電量
ap = [('雪櫃', 'refrigerator', 350, 1), ('燈泡', 'lamp', 60, 4), ('電子磅', 'electronic scale', 20, 1), ('電熱水壺', 'water boiler', 1500, 1)]
pt = sum(p_ * n_ for *_, p_, n_ in ap); It = pt / V
fr = 10
hours = 5
Ekwh = pt / 1000 * hours
tz = tabfig(['電器', '每件功率／W', '數目'], [[a, '%d' % p_, '%d' % n_] for a, _, p_, n_ in ap])
te = tabfig(['appliance', 'power of each / W', 'number'], [[b, '%d' % p_, '%d' % n_] for _, b, p_, n_ in ap])
assert It < fr
Q.append(sq(2, K,
    r'街市一個攤檔的電器都經一條 220 V 電路供電，電路裝有 %d A 斷路器。下表列出攤檔的電器，全部同時使用。' % fr,
    r'All the appliances of a market stall are supplied by one 220 V circuit with a %d A circuit breaker. The table lists the appliances, all used at the same time.' % fr,
    [P(2, 3, r'求電器的總功率及電路的總電流。', r'Find the total power of the appliances and the total current in the circuit.',
       r'$P=350+4\times60+20+1500=%d$ W \quad 1A\\$I=\dfrac{%d}{220}=%s$ A \quad 1A' % (pt, pt, sf(It)),
       r'$P=350+4\times60+20+1500=%d$ W \quad 1A\\$I=\dfrac{%d}{220}=%s$ A \quad 1A' % (pt, pt, sf(It)), '1A+1A'),
     P(2, 3, r'攤主想多加一部 %d W 的電熱水壺。這樣做可行嗎？列出計算。' % 1500, r'The stall owner wants to add another %d W water boiler. Is this possible? Show your working.' % 1500,
       r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\超過 %d A，斷路器會跳掣，不可行。\quad 1A' % (pt + 1500, sf((pt + 1500) / V), fr),
       r'$I=\dfrac{%d}{220}=%s$ A \quad 1M\\It exceeds %d A, so the breaker trips: not possible. \quad 1A' % (pt + 1500, sf((pt + 1500) / V), fr), '1M+1A'),
     P(2, 3, r'表中電器每日同時使用 %d 小時。求每日消耗的電能（以 kW h 為單位）。' % hours, r'The appliances in the table are used together for %d hours a day. Find the electrical energy used per day in kW h.' % hours,
       r'$E=Pt=%s\times%d$ \quad 1M\\$=%s$ kW h \quad 1A' % (sf(pt / 1000), hours, sf(Ekwh)),
       r'$E=Pt=%s\times%d$ \quad 1M\\$=%s$ kW h \quad 1A' % (sf(pt / 1000), hours, sf(Ekwh)), '1M+1A')],
    fig_zh=tz, fig_en=te, cap_zh='表 4', cap_en='Table 4'))

# =====================================================================
# 短計算 S：保險絲 13 題、多電器同一插座 7 題
# =====================================================================


def s2(diff, topic, marks, lines, zh, en, az, ae=None, **kw):
    Q.append(S(diff, topic, marks, lines, zh, en, az, ae if ae is not None else az, **kw))


# FSS1 蒸氣熨斗
p, fl = 2400, [3, 5, 10, 13]
I = p / V; r = pick(I, fl)
s2(1, F, 2, 3,
   r'一個蒸氣熨斗的額定值為「220 V, %d W」。求它正常運作時的電流，並從 %s 中選出最合適的保險絲。' % (p, frs(fl)),
   r'A steam iron is rated ‘220 V, %d W’. Find its current when working normally and choose the most suitable fuse from %s.' % (p, fre(fl)),
   r'$I=\dfrac{%d}{220}=%s$ A \quad 1A\\選 %g A \quad 1A' % (p, sf(I), r),
   r'$I=\dfrac{%d}{220}=%s$ A \quad 1A\\%g A \quad 1A' % (p, sf(I), r))

# FSS2 110 V，3 A 保險絲最大功率
s2(1, F, 2, 3,
   r'在市電電壓為 110 V 的國家，一件電器的插頭裝有 3 A 保險絲。電器的功率最大可以是多少，保險絲才不會燒斷？',
   r'In a country where the mains voltage is 110 V, the plug of an appliance has a 3 A fuse. What is the maximum power of the appliance so that the fuse does not blow?',
   r'$P=VI=110\times3$ \quad 1M\\$=330$ W \quad 1A')

# FSS3 汽車後窗除霧器
p, fl = 150, [10, 15, 20, 25]
I = p / 12; r = pick(I, fl)
s2(1, F, 2, 3,
   r'汽車的後窗除霧器接 12 V 電池，功率為 %d W。求它的電流，並從 %s 中選出最合適的保險絲。' % (p, frs(fl)),
   r'The rear-window demister of a car is connected to a 12 V battery and has a power of %d W. Find its current and choose the most suitable fuse from %s.' % (p, fre(fl)),
   r'$I=\dfrac{%d}{12}=%s$ A \quad 1A\\選 %g A \quad 1A' % (p, sf(I), r),
   r'$I=\dfrac{%d}{12}=%s$ A \quad 1A\\%g A \quad 1A' % (p, sf(I), r))

# FSS4 漏電斷路器
IL, IN = 9.000, 8.965
s2(1, F, 2, 3,
   r'一部熱水爐的火線電流為 %s A，中線電流為 %s A。電路的漏電斷路器在兩者相差 30 mA 或以上時跳掣。它會否跳掣？列出計算。' % ('%.3f' % IL, '%.3f' % IN),
   r'The live current of a water heater is %s A and the neutral current is %s A. The RCCB of the circuit trips when they differ by 30 mA or more. Will it trip? Show your working.' % ('%.3f' % IL, '%.3f' % IN),
   r'相差 $=%s-%s=0.035$ A $=35$ mA \quad 1M\\大於 30 mA，會跳掣。\quad 1A' % ('%.3f' % IL, '%.3f' % IN),
   r'Difference $=%s-%s=0.035$ A $=35$ mA \quad 1M\\It exceeds 30 mA, so it trips. \quad 1A' % ('%.3f' % IL, '%.3f' % IN))

# FSS5 短路電流與保險絲額定值比較
Rl = 0.25
Isc = V / Rl
s2(2, F, 2, 3,
   r'一條拖板電線內的火線和中線短路，電路的總電阻為 %s $\Omega$。求短路電流，並求它是 13 A 保險絲額定值的多少倍。' % sf(Rl, 2),
   r'The live and neutral wires in an extension cable are short-circuited; the total resistance of the circuit is %s $\Omega$. Find the short-circuit current and how many times the 13 A fuse rating it is.' % sf(Rl, 2),
   r'$I=\dfrac{220}{%s}=%s$ A \quad 1A\\$\dfrac{%s}{13}=%s$ 倍 \quad 1A' % (sf(Rl, 2), sf(Isc), sf(Isc), sf(Isc / 13)),
   r'$I=\dfrac{220}{%s}=%s$ A \quad 1A\\$\dfrac{%s}{13}=%s$ times \quad 1A' % (sf(Rl, 2), sf(Isc), sf(Isc), sf(Isc / 13)))

# FSS6 保險絲在額定電流時的發熱
Rf, If = 0.012, 13.0
s2(2, F, 2, 3,
   r'一個 13 A 保險絲的電阻為 %s $\Omega$。求電流剛好是 13 A 時保險絲產生熱的功率。' % sf(Rf, 2),
   r'A 13 A fuse has a resistance of %s $\Omega$. Find the rate of heat produced in it when the current is exactly 13 A.' % sf(Rf, 2),
   r'$P=I^2R=13^2\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Rf, 2), sf(If ** 2 * Rf)))

# FSS7 由方均根額定值求峰值
s2(2, F, 2, 3,
   r'一個 13 A 保險絲的額定值是方均根值。剛好達到額定值時，流經它的正弦交流電的峰值是多少？',
   r'The rating of a 13 A fuse is an r.m.s. value. When the current is exactly at the rating, what is the peak value of the sinusoidal alternating current through it?',
   r'$I_0=\sqrt2\,I_{\mathrm{rms}}=\sqrt2\times13$ \quad 1M\\$=%s$ A \quad 1A' % sf(13 * math.sqrt(2)))

# FSS8 由最合適保險絲反推功率範圍
fl8 = [3, 5, 10, 13]
Plo8, Phi8 = 3 * V, 5 * V
assert abs(Plo8 - 660) < 1e-9 and abs(Phi8 - 1100) < 1e-9
s2(2, F, 3, 4,
   r'一部接 220 V 市電的電器，從 %s 中選出的最合適保險絲是 5 A。求這部電器的功率可能在甚麼範圍內。' % frs(fl8),
   r'For an appliance on the 220 V mains, the most suitable fuse chosen from %s is 5 A. Find the range within which the power of the appliance may lie.' % fre(fl8),
   r'3 A 不合適，表示正常電流大於 3 A：$P>220\times3=%d$ W \quad 1M\\5 A 足夠，表示正常電流小於 5 A：$P<220\times5=%d$ W \quad 1M\\功率在 %d W 至 %d W 之間 \quad 1A' % (Plo8, Phi8, Plo8, Phi8),
   r'3 A is unsuitable, so the normal current exceeds 3 A: $P>220\times3=%d$ W \quad 1M\\5 A is enough, so the normal current is below 5 A: $P<220\times5=%d$ W \quad 1M\\The power lies between %d W and %d W \quad 1A' % (Plo8, Phi8, Plo8, Phi8))

# FSS9 照明電路 60 W 燈數目
fr, pl_ = 5, 60
n_ = math.floor(fr * V / pl_)
s2(2, F, 2, 3,
   r'一個照明電路接 220 V 市電，裝有 %d A 保險絲。最多可同時亮着多少盞「220 V, %d W」的燈，保險絲才不會燒斷？' % (fr, pl_),
   r'A lighting circuit on the 220 V mains has a %d A fuse. What is the maximum number of ‘220 V, %d W’ lamps that can be on together without blowing the fuse?' % (fr, pl_),
   r'$n\le\dfrac{%d\times220}{%d}=%s$ \quad 1M\\最多 %d 盞 \quad 1A' % (fr, pl_, sf(fr * V / pl_), n_),
   r'$n\le\dfrac{%d\times220}{%d}=%s$ \quad 1M\\at most %d lamps \quad 1A' % (fr, pl_, sf(fr * V / pl_), n_))

# FSS10 觸電電流
Rb = 4000
Ib = V / Rb
s2(2, F, 3, 4,
   r'一名站在地上的人觸摸了 220 V 的火線，他身體與大地之間的電阻為 %d $\Omega$。電路裝有 13 A 保險絲及一個 30 mA 漏電斷路器。求流經他身體的電流，並說明保險絲和漏電斷路器哪一個會截斷電路。' % Rb,
   r'A person standing on the ground touches a 220 V live wire. The resistance between his body and the earth is %d $\Omega$. The circuit has a 13 A fuse and a 30 mA RCCB. Find the current through his body and state which of the fuse and the RCCB breaks the circuit.' % Rb,
   r'$I=\dfrac{220}{%d}=%s$ A $=%s$ mA \quad 1M+1A\\大於 30 mA 但遠小於 13 A，只有漏電斷路器會跳掣。\quad 1' % (Rb, sf(Ib, 2), sf(Ib * 1000, 2)),
   r'$I=\dfrac{220}{%d}=%s$ A $=%s$ mA \quad 1M+1A\\It is above 30 mA but far below 13 A, so only the RCCB trips. \quad 1' % (Rb, sf(Ib, 2), sf(Ib * 1000, 2)))

# FSS11 電動車慢充 230 V
p, v3, fl = 3600, 230, [10, 16, 20, 32]
I = p / v3; r = pick(I, fl)
s2(2, F, 2, 3,
   r'在市電電壓為 %d V 的地區，一部電動車以 %s kW 慢充。從 %s 的斷路器中選出最合適的一個，並列出計算。' % (v3, sf(p / 1000, 2), frs(fl)),
   r'In a region where the mains voltage is %d V, an electric car is charged slowly at %s kW. Choose the most suitable circuit breaker from %s, showing your working.' % (v3, sf(p / 1000, 2), fre(fl)),
   r'$I=\dfrac{%d}{%d}=%s$ A \quad 1M\\選 %g A \quad 1A' % (p, v3, sf(I), r),
   r'$I=\dfrac{%d}{%d}=%s$ A \quad 1M\\%g A \quad 1A' % (p, v3, sf(I), r))

# FSS12 由峰值電流選保險絲
Ip, fl = 12.7, [5, 10, 13]
Irms = Ip / math.sqrt(2); r = pick(Irms, fl)
s2(3, F, 3, 4,
   r'流經一個電熱水煲的正弦交流電峰值為 %s A。保險絲額定值為方均根值。從 %s 中選出最合適的保險絲，並解釋為何不應選 13 A。' % (sf(Ip), frs(fl)),
   r'The peak value of the sinusoidal alternating current through an electric kettle is %s A. Fuse ratings are r.m.s. values. Choose the most suitable fuse from %s, and explain why 13 A should not be chosen.' % (sf(Ip), fre(fl)),
   r'$I_{\mathrm{rms}}=\dfrac{%s}{\sqrt2}=%s$ A \quad 1M\\選 %g A \quad 1A\\13 A 是以峰值選擇，額定值太高，故障時未必燒斷。\quad 1' % (sf(Ip), sf(Irms), r),
   r'$I_{\mathrm{rms}}=\dfrac{%s}{\sqrt2}=%s$ A \quad 1M\\%g A \quad 1A\\13 A would be chosen from the peak value; it is too high to blow in a fault. \quad 1' % (sf(Ip), sf(Irms), r))

# FSS13 發熱元件部分短路
p = 1000
In_ = p / V; If_ = In_ * 1.5
s2(3, F, 3, 4,
   r'一部「220 V, %d W」的電暖爐裝有 5 A 保險絲。發熱元件部分短路，令它的電阻減至原來的 $\dfrac{2}{3}$。電壓不變。求故障時的電流，並判斷保險絲會否燒斷。' % p,
   r'A heater rated ‘220 V, %d W’ has a 5 A fuse. Part of its heating element is short-circuited, reducing its resistance to $\dfrac{2}{3}$ of the original value. The voltage is unchanged. Find the current during the fault and decide whether the fuse blows.' % p,
   r'正常電流 $=\dfrac{%d}{220}=%s$ A \quad 1M\\$R$ 變為 $\dfrac{2}{3}$，$I$ 變為 $\dfrac{3}{2}$ 倍 $=%s$ A \quad 1A\\大於 5 A，保險絲會燒斷。\quad 1' % (p, sf(In_), sf(If_)),
   r'Normal current $=\dfrac{%d}{220}=%s$ A \quad 1M\\$R$ becomes $\dfrac{2}{3}$, so $I$ becomes $\dfrac{3}{2}$ times $=%s$ A \quad 1A\\It exceeds 5 A, so the fuse blows. \quad 1' % (p, sf(In_), sf(If_)))

# KSS1 拖板三件電器總電流
pp = [1200, 650, 90]
s2(1, K, 2, 3,
   r'一部電飯煲 (%d W)、一部微波爐 (%d W) 和一部抽油煙機 (%d W) 插在同一個拖板上，接 220 V 市電同時使用。求拖板插頭的總電流。' % tuple(pp),
   r'A rice cooker (%d W), a microwave oven (%d W) and a cooker hood (%d W) are plugged into the same extension board and used together on the 220 V mains. Find the total current through the plug of the board.' % tuple(pp),
   r'$I=\dfrac{%d+%d+%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (pp[0], pp[1], pp[2], sf(sum(pp) / V)))

# KSS2 可再加多少功率
fr, used = 13, 1600
s2(2, K, 2, 3,
   r'一個裝有 %d A 保險絲的拖板接 220 V 市電，拖板上的電器共用 %s kW。最多可再加上多大功率的電器，保險絲才不會燒斷？' % (fr, sf(used / 1000, 2)),
   r'An extension board with a %d A fuse is on the 220 V mains, and its appliances use %s kW in total. What is the maximum extra power that can be added without blowing the fuse?' % (fr, sf(used / 1000, 2)),
   r'最大功率 $=%d\times220=%d$ W \quad 1M\\可再加 $%d-%d=%d$ W \quad 1A' % (fr, fr * V, fr * V, used, fr * V - used),
   r'Maximum power $=%d\times220=%d$ W \quad 1M\\Extra power $=%d-%d=%d$ W \quad 1A' % (fr, fr * V, fr * V, used, fr * V - used))

# KSS3 環形電路暖爐數目
fr, ph = 30, 1200
n_ = math.floor(fr * V / ph)
s2(2, K, 2, 3,
   r'一個環形電路接 220 V 市電，裝有 %d A 微型斷路器。最多可同時使用多少部 %s kW 的電暖爐，斷路器才不會跳掣？' % (fr, sf(ph / 1000, 2)),
   r'A ring circuit on the 220 V mains has a %d A MCB. What is the maximum number of %s kW heaters that can be used together without tripping it?' % (fr, sf(ph / 1000, 2)),
   r'$n\le\dfrac{%d\times220}{%d}=%s$ \quad 1M\\最多 %d 部 \quad 1A' % (fr, ph, sf(fr * V / ph), n_),
   r'$n\le\dfrac{%d\times220}{%d}=%s$ \quad 1M\\at most %d heaters \quad 1A' % (fr, ph, sf(fr * V / ph), n_))

# KSS4 拖板電線發熱
Rc, Ic = 0.20, 10.0
s2(1, K, 2, 3,
   r'一個拖板的電線（火線和中線合計）電阻為 %s $\Omega$，拖板上的電器共抽取 %s A。求電線產生熱的功率。' % (sf(Rc, 2), sf(Ic)),
   r'The cable of an extension board (live and neutral together) has a resistance of %s $\Omega$, and the appliances draw %s A in total. Find the rate of heat produced in the cable.' % (sf(Rc, 2), sf(Ic)),
   r'$P=I^2R=%s^2\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Ic), sf(Rc, 2), sf(Ic ** 2 * Rc)))

# KSS5 等效電阻
pt = 2200
s2(3, K, 2, 3,
   r'數件電器插在同一個拖板上，接 220 V 市電，總功率為 %s kW。求這些電器合起來的等效電阻。' % sf(pt / 1000, 2),
   r'Several appliances on an extension board on the 220 V mains have a total power of %s kW. Find their combined equivalent resistance.' % sf(pt / 1000, 2),
   r'$I=\dfrac{%d}{220}=10.0$ A（或 $R=\dfrac{V^2}{P}$）\quad 1M\\$R=\dfrac{220}{10.0}=%s\ \Omega$ \quad 1A' % (pt, sf(V ** 2 / pt)),
   r'$I=\dfrac{%d}{220}=10.0$ A (or $R=\dfrac{V^2}{P}$) \quad 1M\\$R=\dfrac{220}{10.0}=%s\ \Omega$ \quad 1A' % (pt, sf(V ** 2 / pt)))

# KSS6 雙位插座另一件電器的最大功率
I1_ = 7.5
s2(1, K, 2, 3,
   r'一個雙位插座接 220 V 市電，電路裝有 13 A 保險絲。插座上一件電器抽取 %s A。另一件電器的功率最大可以是多少，保險絲才不會燒斷？' % sf(I1_, 2),
   r'A double socket on the 220 V mains is protected by a 13 A fuse. One appliance on it draws %s A. What is the maximum power of the other appliance so that the fuse does not blow?' % sf(I1_, 2),
   r'另一件電器的電流 $\le13-%s=%s$ A \quad 1M\\$P=220\times%s=%s$ W \quad 1A' % (sf(I1_, 2), sf(13 - I1_, 2), sf(13 - I1_, 2), sf((13 - I1_) * V)),
   r'Current of the other appliance $\le13-%s=%s$ A \quad 1M\\$P=220\times%s=%s$ W \quad 1A' % (sf(I1_, 2), sf(13 - I1_, 2), sf(13 - I1_, 2), sf((13 - I1_) * V)))

# KSS7 總功率與電能
pp = [800, 1200, 400]
hrs = 1.5
s2(2, K, 3, 4,
   r'一個拖板上的三件電器 (%d W、%d W、%d W) 接 220 V 市電同時使用了 %s 小時。求拖板插頭的總電流，以及三件電器共消耗的電能（以 kW h 為單位）。' % (pp[0], pp[1], pp[2], sf(hrs, 2)),
   r'Three appliances (%d W, %d W and %d W) on an extension board are used together on the 220 V mains for %s hours. Find the total current through the plug of the board and the total electrical energy used in kW h.' % (pp[0], pp[1], pp[2], sf(hrs, 2)),
   r'$I=\dfrac{%d}{220}=%s$ A \quad 1M+1A\\$E=%s\times%s=%s$ kW h \quad 1A' % (sum(pp), sf(sum(pp) / V), sf(sum(pp) / 1000, 2), sf(hrs, 2), sf(sum(pp) / 1000 * hrs)),
   r'$I=\dfrac{%d}{220}=%s$ A \quad 1M+1A\\$E=%s\times%s=%s$ kW h \quad 1A' % (sum(pp), sf(sum(pp) / V), sf(sum(pp) / 1000, 2), sf(hrs, 2), sf(sum(pp) / 1000 * hrs)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('fuse', 'MC'): 33, ('fuse', 'SQ'): 20, ('fuse', 'S'): 13,
                           ('sockets', 'MC'): 17, ('sockets', 'SQ'): 10, ('sockets', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            o = q.get('opts_zh') or q['opts']
            assert o[idx] == q['_chk'], (i, o[idx], q['_chk'])
            if '_chk_en' in q:
                assert q['opts_en'][idx] == q['_chk_en'], i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '<br>' not in txt and '上題' not in txt, i
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
