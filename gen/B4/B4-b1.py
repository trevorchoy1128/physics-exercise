# B4 新題 批次 B4-b1：力的合成（add）、力的分解（resolve）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from figlib import thermometer, bulb  # noqa: F401（本批次不需要溫度計／燈泡）

TOPICS = {'add': {'zh': '力的合成', 'en': 'Addition of forces'},
          'resolve': {'zh': '力的分解', 'en': 'Resolution of forces'}}
g = 9.81
rad = math.radians
deg = math.degrees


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
    """科學記數 a\\times10^{b}（不含 $），四捨五入。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def A(x, n=3):
    """角度：$36.9^\\circ$"""
    return r'$%s^\circ$' % sf(x, n)


MS2 = r'm s$^{-2}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARR = '-{Stealth[length=2.6mm]}'
LAB = {'zh': {'sq': '每格代表 %s', 'head': '前進方向', 'ground': '地面', 'water': '水面', 'track': '路軌',
              'O': 'O'},
       'en': {'sq': 'Each square represents %s.', 'head': 'direction of motion', 'ground': 'ground', 'water': 'water surface',
              'track': 'track', 'O': 'O'}}


def pol(a, r, x0=0.0, y0=0.0):
    return x0 + r * math.cos(rad(a)), y0 + r * math.sin(rad(a))


def arrow(x1, y1, x2, y2, opt='very thick'):
    return r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, ARR, x1, y1, x2, y2)


def arc(x0, y0, a1, a2, r, txt, tr=None):
    """以 (x0,y0) 為圓心，由 a1 畫到 a2 的角度弧，txt 放在弧中間外面。"""
    sx, sy = pol(a1, r, x0, y0)
    tx, ty = pol((a1 + a2) / 2, tr or r + 0.38, x0, y0)
    return (r'\draw (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (sx, sy, a1, a2, r) +
            r'\node[font=\footnotesize,inner sep=1pt] at (%.3f,%.3f) {%s};' % (tx, ty, txt))


def rmark(x0, y0, a, s=0.25):
    """直角記號：由方向 a 至 a+90。"""
    p1 = pol(a, s, x0, y0)
    p3 = pol(a + 90, s, x0, y0)
    p2 = (p1[0] + p3[0] - x0, p1[1] + p3[1] - y0)
    return r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (p1 + p2 + p3)


def forces_fig(L, items, arcs=(), north=False, ra=(), dashed=(), olab=True, extra=''):
    """點 O 受多個力。items: (角度, 長度, 標籤[, 標籤距離])；arcs: (a1,a2,r,文字)；dashed: (角度, 長度)。"""
    b = PIC
    for a, ln in dashed:
        x, y = pol(a, ln)
        b += r'\draw[dashed] (0,0) -- (%.3f,%.3f);' % (x, y)
    for it in items:
        a, ln, lab = it[:3]
        off = it[3] if len(it) > 3 else 0.5
        x, y = pol(a, ln)
        b += arrow(0, 0, x, y)
        lx, ly = pol(a, ln + off)
        b += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (lx, ly, lab)
    for a1, a2, r, t in arcs:
        b += arc(0, 0, a1, a2, r, t)
    for a in ra:
        b += rmark(0, 0, a)
    b += r'\fill (0,0) circle (2pt);'
    if olab:
        b += r'\node[below left,inner sep=2pt] at (0,0) {O};'
    if north:
        b += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.2f,%.2f) -- ++(0,0.9) node[above,inner sep=1pt] {N};' % north
    return b + extra + END


def grid_fig(L, nx, ny, O, vecs, per, u=0.6, extra=''):
    """方格（正方形）上的力。vecs: (起點x, 起點y, dx, dy, 標籤, anchor[, 'dashed'])，單位為格。"""
    b = PIC + r'\draw[gray!50,step=%.3f] (0,0) grid (%.3f,%.3f);' % (u, nx * u, ny * u)
    for v in vecs:
        sx, sy, dx, dy, lab, anc = v[:6]
        opt = 'very thick' + (',dashed' if len(v) > 6 and v[6] == 'dashed' else '')
        b += arrow(sx * u, sy * u, (sx + dx) * u, (sy + dy) * u, opt)
        if lab:
            b += r'\node[anchor=%s,fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (anc, (sx + dx) * u, (sy + dy) * u, lab)
    if O:
        b += r'\fill (%.3f,%.3f) circle (2pt); \node[below left,fill=white,inner sep=1.2pt] at (%.3f,%.3f) {O};' % (
            O[0] * u, O[1] * u, O[0] * u - 0.04, O[1] * u - 0.04)
    b += extra
    b += r'\node[below,font=\footnotesize] at (%.3f,-0.12) {%s};' % (nx * u / 2, LAB[L]['sq'] % per)
    return b + END


def ground(x1, x2, y=0.0):
    b = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x < x2 - 0.1:
        b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.2, y - 0.2)
        x += 0.35
    return b


def pull_fig(L, ang, flab, push=False, mlab='', surf='ground'):
    """箱子受斜拉（push=False，與水平成 ang 向上）或斜推（push=True，與水平成 ang 向下）。"""
    b = PIC
    if push:
        ex, ey = 1.6, 0.85
        sx, sy = ex - 2.4 * math.cos(rad(ang)), ey + 2.4 * math.sin(rad(ang))
        b += ground(min(sx, 0) - 0.6, 5.0)
        b += r'\draw[thick,fill=gray!20] (1.6,0) rectangle (3.4,1.1); \node at (2.5,0.55) {%s};' % mlab
        b += arrow(sx, sy, ex, ey)
        b += r'\draw[dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (ex, ey, ex - 1.7, ey)
        b += arc(ex, ey, 180 - ang, 180, 0.95, A(ang, 2), 1.4)
        b += r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (sx, sy, flab)
    else:
        b += ground(0.6, 6.2)
        b += r'\draw[thick,fill=gray!20] (1.6,0) rectangle (3.4,1.1); \node at (2.5,0.55) {%s};' % mlab
        ax, ay = 3.4, 0.75
        ex, ey = pol(ang, 2.4, ax, ay)
        b += arrow(ax, ay, ex, ey)
        b += r'\draw[dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (ax, ay, ax + 1.8, ay)
        b += arc(ax, ay, 0, ang, 0.95, A(ang, 2), 1.4)
        b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (ex, ey, flab)
    b += r'\node[below,font=\footnotesize] at (4.4,-0.28) {%s};' % LAB[L][surf]
    return b + END


def top_fig(L, ropes, shape='boat', mlab='', head=True, ra=None):
    """俯視圖：物體前端 (1.0,0) 受多條水平繩拉。ropes: (角度, 標籤, 角度文字或 None)。"""
    b = PIC
    if shape == 'boat':
        b += r'\draw[thick,fill=gray!15] (-1.6,-0.45) -- (0.5,-0.45) -- (1.0,0) -- (0.5,0.45) -- (-1.6,0.45) -- cycle;'
    else:
        b += r'\draw[thick,fill=gray!15] (-1.0,-0.5) rectangle (1.0,0.5);'
    b += r'\node at (-0.4,0) {%s};' % mlab
    if head:
        b += r'\draw[dashed] (1.0,0) -- (4.6,0); \node[right,font=\footnotesize] at (4.6,0) {%s};' % LAB[L]['head']
    for a, lab, at in ropes:
        ex, ey = pol(a, 3.0, 1.0, 0)
        b += arrow(1.0, 0, ex, ey)
        lx, ly = pol(a, 3.55, 1.0, 0)
        b += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (lx, ly, lab)
        if at:
            r = 1.15 if a > 0 else 1.45
            b += arc(1.0, 0, min(0, a), max(0, a), r, at, r + 0.45)
    if ra is not None:
        b += rmark(1.0, 0, ra, 0.28)
    return b + END


def table(L, rows, cw=1.5, hw=2.6):
    ncol = len(rows[0][1]) + 1
    rh = 0.62
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
_rng = random.Random(4417)
LETTERS = list('ABCD' * 13)[:50]
_rng.shuffle(LETTERS)
_li = [0]


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = LETTERS[_li[0]]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    wl = [L for L in 'ABCD' if L != letter]  # 錯誤選項按原次序所在字母
    for i in range(3):
        why_zh = why_zh.replace('<W%d>' % i, wl[i])
        why_en = why_en.replace('<W%d>' % i, wl[i])
    why_zh = why_zh.replace('<C>', letter)
    why_en = why_en.replace('<C>', letter)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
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


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def hyp(a, b):
    return math.hypot(a, b)


Q = []
T = 'add'
# =====================================================================
# MC：力的合成（33 題）
# =====================================================================
# 1 易：合力範圍
Q.append(mc(T, 1,
    r'兩個力的大小分別為 7.0 N 和 4.0 N，作用於同一點，兩力之間的角度可以是任何值。以下哪一個不可能是這兩個力的合力的大小？',
    r'Two forces of magnitudes 7.0 N and 4.0 N act at the same point. The angle between them can take any value. Which of the following CANNOT be the magnitude of their resultant?',
    '2.0 N', ['3.0 N', '8.0 N', '11 N'],
    r'合力的範圍：$7.0-4.0\le F\le7.0+4.0$，即 3.0 N 至 11 N。2.0 N 小於最小值，所以不可能。3.0 N（兩力反向）和 11 N（兩力同向）是兩個極端值；8.0 N 在範圍之內。',
    r'The resultant lies in the range $7.0-4.0\le F\le7.0+4.0$, i.e. 3.0 N to 11 N. 2.0 N is below the minimum, so it is impossible. 3.0 N (opposite directions) and 11 N (same direction) are the two extreme values; 8.0 N lies within the range.'))

# 2 中：最大、最小合力
mx2 = hyp(15, 9)
Q.append(mc(T, 2,
    r'兩個力的大小分別為 15 N 和 9.0 N。改變兩力之間的角度，它們的合力的最大值和最小值分別是多少？',
    r'Two forces have magnitudes 15 N and 9.0 N. The angle between them is varied. What are the maximum and minimum values of their resultant?',
    ('最大 24 N，最小 6.0 N', 'maximum 24 N, minimum 6.0 N'),
    [('最大 24 N，最小 0', 'maximum 24 N, minimum 0'), ('最大 %s N，最小 6.0 N' % sf(mx2, 2), 'maximum %s N, minimum 6.0 N' % sf(mx2, 2)),
     ('最大 15 N，最小 9.0 N', 'maximum 15 N, minimum 9.0 N')],
    r'兩力同向時合力最大：$15+9.0=24$ N；兩力反向時合力最小：$15-9.0=6.0$ N。<W0>：大小不同的兩個力不能互相抵消，合力不會是零；<W1>：誤以為兩力互相垂直時合力最大（$\sqrt{15^2+9.0^2}=%s$ N）；<W2>：誤以為合力介乎兩個力之間。' % sf(mx2, 3),
    r'The resultant is maximum when the forces are in the same direction: $15+9.0=24$ N, and minimum when they are opposite: $15-9.0=6.0$ N. <W0>: two forces of different magnitudes cannot cancel, so the resultant is never zero; <W1>: wrongly taking the perpendicular case ($\sqrt{15^2+9.0^2}=%s$ N) as the maximum; <W2>: wrongly thinking the resultant lies between the two forces.' % sf(mx2, 3)))

# 3 易：同一直線
Q.append(mc(T, 1,
    r'一輛玩具車受兩個水平力：25 N 向東和 10 N 向西。這兩個力的合力是多少？',
    r'A toy car is acted on by two horizontal forces: 25 N due east and 10 N due west. What is the resultant of these two forces?',
    ('15 N，向東', '15 N due east'), [('35 N，向東', '35 N due east'), ('15 N，向西', '15 N due west'), ('35 N，向西', '35 N due west')],
    r'取向東為正：$25+(-10)=15$ N，正值表示向東。<W0>：沒有考慮方向，把兩力直接相加；<W1>：方向錯誤；<W2>：大小和方向都錯。',
    r'Taking east as positive: $25+(-10)=15$ N; positive means due east. <W0>: the directions are ignored and the forces simply added; <W1>: wrong direction; <W2>: wrong magnitude and direction.'))

# 4 中：互相垂直
r4 = hyp(7, 24)
Q.append(mc(T, 2,
    r'兩個力作用於同一點：7.0 N 向東和 24 N 向北。合力的大小是多少？',
    r'Two forces act at the same point: 7.0 N due east and 24 N due north. What is the magnitude of the resultant?',
    sf(r4, 2) + ' N', ['31 N', '17 N', sf(math.sqrt(24 ** 2 - 7 ** 2), 3) + ' N'],
    r'兩力互相垂直，用畢氏定理：$F=\sqrt{7.0^2+24^2}=%s$ N。<W0>：直接相加 $7.0+24$；<W1>：直接相減 $24-7.0$；<W2>：誤寫成 $\sqrt{24^2-7.0^2}$。' % sf(r4, 2),
    r'The forces are perpendicular, so by Pythagoras’ theorem $F=\sqrt{7.0^2+24^2}=%s$ N. <W0>: simply adding $7.0+24$; <W1>: simply subtracting $24-7.0$; <W2>: wrongly using $\sqrt{24^2-7.0^2}$.' % sf(r4, 2)))

# 5 易：方格（每格 2 N）
Q.append(mc(T, 1,
    r'兩個力 $F_1$ 和 $F_2$ 作用於 O 點，畫在方格上，如下圖所示。$F_1$ 和 $F_2$ 的合力的大小是多少？',
    r'Two forces $F_1$ and $F_2$ acting at point O are drawn on a square grid as shown below. What is the magnitude of the resultant of $F_1$ and $F_2$?',
    '10 N', ['5.0 N', '14 N', '7.0 N'],
    r'$F_1$ 長 4 格 $=8.0$ N，$F_2$ 長 3 格 $=6.0$ N，兩者互相垂直：$F=\sqrt{8.0^2+6.0^2}=10$ N。<W0>：只數了格數（5 格），沒有乘以每格 2 N；<W1>：把 8.0 N 和 6.0 N 直接相加；<W2>：把格數 4 和 3 相加。',
    r'$F_1$ is 4 squares $=8.0$ N and $F_2$ is 3 squares $=6.0$ N, and they are perpendicular: $F=\sqrt{8.0^2+6.0^2}=10$ N. <W0>: only the number of squares (5) is counted, without multiplying by 2 N per square; <W1>: adding 8.0 N and 6.0 N directly; <W2>: adding the numbers of squares 4 and 3.',
    **figs(grid_fig, 6, 5, (1, 1), [(1, 1, 4, 0, '$F_1$', 'west'), (1, 1, 0, 3, '$F_2$', 'south')], '2 N',
           extra=r'')))
# 調整：F1 標籤放在箭咀右邊
for k in ('fig_zh', 'fig_en'):
    Q[-1][k] = Q[-1][k].replace(r'\node[anchor=west,fill=white,inner sep=1.5pt] at (3.000,0.600) {$F_1$};',
                                r'\node[anchor=south,fill=white,inner sep=1.5pt] at (2.700,0.650) {$F_1$};')
    Q[-1][k] = Q[-1][k].replace(r'\node[anchor=south,fill=white,inner sep=1.5pt] at (0.600,2.400) {$F_2$};',
                                r'\node[anchor=west,fill=white,inner sep=1.5pt] at (0.650,2.100) {$F_2$};')

# 6 易：比例尺
Q.append(mc(T, 1,
    r'一名學生用比例尺 1 cm : 20 N 作圖求兩個力的合力，量得代表合力的箭咀長 4.6 cm。合力的大小是多少？',
    r'A student finds the resultant of two forces by a scale drawing with a scale of 1 cm : 20 N. The arrow representing the resultant is 4.6 cm long. What is the magnitude of the resultant?',
    '92 N', ['0.23 N', sf(20 / 4.6, 2) + ' N', '920 N'],
    r'$4.6\times20=92$ N。<W0>：把 4.6 除以 20；<W1>：把 20 除以 4.6；<W2>：多乘了 10。',
    r'$4.6\times20=92$ N. <W0>: 4.6 divided by 20; <W1>: 20 divided by 4.6; <W2>: an extra factor of 10.'))

# 7 中：平行四邊形法 判斷題
Q.append(mc(T, 2,
    r'一名學生用平行四邊形法作圖，求作用於同一點的兩個力 $F_1$ 和 $F_2$ 的合力。以下哪些陳述是正確的？\\(1) 代表 $F_1$ 和 $F_2$ 的箭咀要由同一點開始畫，長度按同一比例尺。\\(2) 合力由兩個力的共同起點沿對角線畫出。\\(3) 平行四邊形的另一條對角線也代表合力。',
    r'A student uses the parallelogram method to find the resultant of two forces $F_1$ and $F_2$ acting at the same point. Which of the following statements are correct?\\(1) The arrows representing $F_1$ and $F_2$ are drawn from the same point, with lengths to the same scale.\\(2) The resultant is drawn along the diagonal starting from the common starting point of the two forces.\\(3) The other diagonal of the parallelogram also represents the resultant.',
    st('12'), [st('1'), st('13'), st('23')],
    r'(1)、(2) 正確。(3) 錯：另一條對角線連接兩個箭咀的末端，代表兩力之差（$F_1-F_2$ 或 $F_2-F_1$），不是合力。',
    r'(1) and (2) are correct. (3) is wrong: the other diagonal joins the heads of the two arrows and represents the difference of the forces ($F_1-F_2$ or $F_2-F_1$), not the resultant.'))

# 8 易：角度增加時合力的變化
Q.append(mc(T, 1,
    r'兩個大小固定的力作用於同一點。把兩力之間的角度由 $0^\circ$ 逐漸增加至 $180^\circ$，合力的大小會怎樣改變？',
    r'Two forces of fixed magnitudes act at the same point. The angle between them is gradually increased from $0^\circ$ to $180^\circ$. How does the magnitude of the resultant change?',
    ('一直減少', 'It decreases all the time.'),
    [('一直增加', 'It increases all the time.'), ('先增加，後減少', 'It first increases and then decreases.'), ('保持不變', 'It remains unchanged.')],
    r'角度為 $0^\circ$ 時兩力同向，合力最大（兩力之和）；角度越大，兩力互相抵消的部分越多；$180^\circ$ 時合力最小（兩力之差）。所以合力一直減少。',
    r'At $0^\circ$ the forces are in the same direction and the resultant is maximum (the sum). As the angle increases, more of the forces cancel each other. At $180^\circ$ the resultant is minimum (the difference). So the resultant decreases all the time.'))

# 9 中：合力方向
a9 = deg(math.atan(8 / 15))
Q.append(mc(T, 2,
    r'一個 8.0 N 的力和一個 15 N 的力作用於同一點，兩力互相垂直。合力與 15 N 的力所成的角是多少？',
    r'A force of 8.0 N and a force of 15 N act at the same point and are perpendicular to each other. What is the angle between the resultant and the 15 N force?',
    A(a9), [A(90 - a9), A(deg(math.asin(8 / 15))), A(deg(math.acos(8 / 15)))],
    r'$\tan\theta=\dfrac{8.0}{15}$，$\theta=%s$。<W0>：這是合力與 8.0 N 的力所成的角；<W1>：誤用 $\sin\theta=\dfrac{8.0}{15}$；<W2>：誤用 $\cos\theta=\dfrac{8.0}{15}$。' % A(a9)[1:-1],
    r'$\tan\theta=\dfrac{8.0}{15}$, $\theta=%s$. <W0>: this is the angle between the resultant and the 8.0 N force; <W1>: wrongly using $\sin\theta=\dfrac{8.0}{15}$; <W2>: wrongly using $\cos\theta=\dfrac{8.0}{15}$.' % A(a9)[1:-1]))

# 10 易：三個共線力
Q.append(mc(T, 1,
    r'三個水平力作用在一個木塊上：6.0 N 向東、10 N 向西和 3.0 N 向東。這三個力的合力是多少？',
    r'Three horizontal forces act on a block: 6.0 N due east, 10 N due west and 3.0 N due east. What is the resultant of the three forces?',
    ('1.0 N，向西', '1.0 N due west'), [('1.0 N，向東', '1.0 N due east'), ('19 N，向西', '19 N due west'), ('7.0 N，向西', '7.0 N due west')],
    r'取向東為正：$6.0-10+3.0=-1.0$ N，負號表示向西。<W0>：方向錯誤；<W1>：沒有考慮方向，把三個力直接相加；<W2>：漏了 6.0 N 的力。',
    r'Taking east as positive: $6.0-10+3.0=-1.0$ N; the negative sign means due west. <W0>: wrong direction; <W1>: adding all three magnitudes without considering directions; <W2>: the 6.0 N force is left out.'))

# 11 中：由合力求兩力夾角
Q.append(mc(T, 2,
    r'一個 30 N 的力和一個 40 N 的力作用於同一點，它們的合力為 50 N。兩力之間的角度是多少？',
    r'A 30 N force and a 40 N force act at the same point. Their resultant is 50 N. What is the angle between the two forces?',
    r'$90^\circ$', [r'$60^\circ$', r'$120^\circ$', r'$45^\circ$'],
    r'$30^2+40^2=50^2$，符合畢氏定理，所以兩力互相垂直，夾角為 $90^\circ$。夾角小於 $90^\circ$（如 $60^\circ$、$45^\circ$）時合力大於 50 N；夾角大於 $90^\circ$（如 $120^\circ$）時合力小於 50 N。',
    r'$30^2+40^2=50^2$ satisfies Pythagoras’ theorem, so the forces are perpendicular and the angle is $90^\circ$. For an angle smaller than $90^\circ$ (e.g. $60^\circ$, $45^\circ$) the resultant would exceed 50 N; for an angle larger than $90^\circ$ (e.g. $120^\circ$) it would be less than 50 N.'))

# 12 中：兩條繩各 200 N，夾角 60°
r12 = 2 * 200 * math.cos(rad(30))
Q.append(mc(T, 2,
    r'兩名工人各用一條繩以 200 N 的水平力拉一個木箱，兩條繩之間的角度為 $60^\circ$，如下圖（俯視圖）所示。兩個拉力的合力的大小是多少？',
    r'Two workers each pull a crate with a horizontal rope with a force of 200 N. The angle between the two ropes is $60^\circ$, as shown in the top view below. What is the magnitude of the resultant of the two pulls?',
    sf(r12) + ' N', ['200 N', '400 N', sf(200 * math.sqrt(2)) + ' N'],
    r'每條繩與中線成 $30^\circ$。垂直於中線的分量互相抵消，沿中線的分量相加：$F=2\times200\cos30^\circ=%s$ N。<W0>：誤以為等邊三角形，合力等於每個力；<W1>：直接相加；<W2>：誤當作兩力互相垂直。' % sf(r12),
    r'Each rope makes $30^\circ$ with the centre line. The components perpendicular to the centre line cancel; those along it add: $F=2\times200\cos30^\circ=%s$ N. <W0>: wrongly thinking of an equilateral triangle so that the resultant equals each force; <W1>: simply adding; <W2>: treating the forces as perpendicular.' % sf(r12),
    **figs(top_fig, [(30, '200 N', r'$30^\circ$'), (-30, '200 N', r'$30^\circ$')], shape='box', head=False)))

# 13 中：方格（每格 1.5 N）
f13a, f13b = hyp(4, 1) * 1.5, hyp(1, 3) * 1.5
Q.append(mc(T, 2,
    r'兩個力 $F_1$ 和 $F_2$ 作用於 O 點，畫在方格上，如下圖所示。$F_1$ 和 $F_2$ 的合力的大小是多少？',
    r'Two forces $F_1$ and $F_2$ acting at point O are drawn on a square grid as shown below. What is the magnitude of the resultant of $F_1$ and $F_2$?',
    '7.5 N', ['5.0 N', sf(f13a + f13b, 2) + ' N', '10.5 N'],
    r'用首尾相接法：合力的水平分量 $=4-1=3$ 格，豎直分量 $=1+3=4$ 格，合力長 $\sqrt{3^2+4^2}=5$ 格 $=5\times1.5=7.5$ N。<W0>：沒有乘以每格 1.5 N；<W1>：把兩個力的大小直接相加；<W2>：把分量的格數 3 和 4 相加。',
    r'Tip-to-tail: horizontal component of the resultant $=4-1=3$ squares, vertical component $=1+3=4$ squares, so the resultant is $\sqrt{3^2+4^2}=5$ squares $=5\times1.5=7.5$ N. <W0>: not multiplied by 1.5 N per square; <W1>: adding the magnitudes of the two forces directly; <W2>: adding the numbers of squares 3 and 4.',
    **figs(grid_fig, 7, 6, (2, 1), [(2, 1, 4, 1, '$F_1$', 'west'), (2, 1, -1, 3, '$F_2$', 'east')], '1.5 N')))

# 14 中：由合力範圍求兩力
Q.append(mc(T, 2,
    r'兩個力作用於同一點。改變兩力之間的角度時，合力的大小在 4.0 N 至 16 N 之間變化。這兩個力的大小是多少？',
    r'Two forces act at the same point. When the angle between them is varied, the magnitude of the resultant varies between 4.0 N and 16 N. What are the magnitudes of the two forces?',
    ('10 N 和 6.0 N', '10 N and 6.0 N'), [('16 N 和 4.0 N', '16 N and 4.0 N'), ('12 N 和 4.0 N', '12 N and 4.0 N'), ('8.0 N 和 8.0 N', '8.0 N and 8.0 N')],
    r'$F_1+F_2=16$，$F_1-F_2=4.0$，解得 $F_1=10$ N，$F_2=6.0$ N。<W0>：誤以為最大和最小值就是兩個力；<W1>：兩力之差是 8.0 N，最小合力不是 4.0 N；<W2>：兩個等大的力，最小合力是零。',
    r'$F_1+F_2=16$ and $F_1-F_2=4.0$, giving $F_1=10$ N and $F_2=6.0$ N. <W0>: wrongly taking the maximum and minimum as the two forces; <W1>: the difference would be 8.0 N, not 4.0 N; <W2>: two equal forces would give a minimum resultant of zero.'))

# 15 難：由合力及 F1 求 F2（方格每格 1 N）
r15 = hyp(5, 3)
Q.append(mc(T, 3,
    r'一個力 $F_1$ 和另一個力 $F_2$ 作用於 O 點。下圖的方格上畫出了 $F_1$ 及合力 $R$（$F_2$ 沒有畫出）。$F_2$ 的大小是多少？',
    r'A force $F_1$ and another force $F_2$ act at point O. $F_1$ and the resultant $R$ are drawn on the square grid below ($F_2$ is not drawn). What is the magnitude of $F_2$?',
    '5.0 N', [sf(hyp(7, 2), 2) + ' N', sf(r15 - hyp(2, 1), 2) + ' N', sf(r15, 2) + ' N'],
    r'$F_2=R-F_1$：水平分量 $=5-2=3$ 格，豎直分量 $=3-(-1)=4$ 格，$F_2=\sqrt{3^2+4^2}=5$ 格 $=5.0$ N。<W0>：把 $R$ 和 $F_1$ 相加；<W1>：把兩個大小直接相減；<W2>：這是 $R$ 的大小。',
    r'$F_2=R-F_1$: horizontal component $=5-2=3$ squares, vertical component $=3-(-1)=4$ squares, so $F_2=\sqrt{3^2+4^2}=5$ squares $=5.0$ N. <W0>: $R$ and $F_1$ added; <W1>: the magnitudes simply subtracted; <W2>: this is the magnitude of $R$.',
    **figs(grid_fig, 7, 6, (1, 2), [(1, 2, 2, -1, '$F_1$', 'west'), (1, 2, 5, 3, '$R$', 'south west')], '1 N')))

# 16 中：非直角，作圖或分量
x16, y16 = 12 + 9 * math.cos(rad(60)), 9 * math.sin(rad(60))
r16 = hyp(x16, y16)
r16w = math.sqrt(12 ** 2 + 9 ** 2 - 2 * 12 * 9 * math.cos(rad(60)))
Q.append(mc(T, 2,
    r'一個 12 N 的力向東，另一個 9.0 N 的力指向東偏北 $60^\circ$，兩力作用於同一點。用作圖法（或分量法）求合力，合力的大小最接近以下哪一個數值？',
    r'A 12 N force acts due east and a 9.0 N force acts $60^\circ$ north of east, both at the same point. Using a scale drawing (or components), the magnitude of the resultant is closest to',
    '%s N' % sf(r16, 2), ['21 N', '15 N', '%s N' % sf(r16w, 2)],
    r'水平分量 $=12+9.0\cos60^\circ=%s$ N，豎直分量 $=9.0\sin60^\circ=%s$ N，$F=\sqrt{%s^2+%s^2}=%s$ N $\approx%s$ N。<W0>：直接相加；<W1>：誤當作兩力互相垂直；<W2>：作圖時把 $60^\circ$ 畫成兩力的箭咀首尾之間的內角（即兩力夾角當作 $120^\circ$）。' % (sf(x16), sf(y16), sf(x16), sf(y16), sf(r16), sf(r16, 2)),
    r'Horizontal component $=12+9.0\cos60^\circ=%s$ N, vertical component $=9.0\sin60^\circ=%s$ N, $F=\sqrt{%s^2+%s^2}=%s$ N $\approx%s$ N. <W0>: simply adding; <W1>: treating the forces as perpendicular; <W2>: in the drawing, $60^\circ$ is wrongly used as the interior angle of the tip-to-tail triangle (i.e. the angle between the forces taken as $120^\circ$).' % (sf(x16), sf(y16), sf(x16), sf(y16), sf(r16), sf(r16, 2))))

# 17 中：判斷題 合力性質
Q.append(mc(T, 2,
    r'兩個力 $F_1$ 和 $F_2$ 作用於同一點，$F_1>F_2$。以下哪些陳述是正確的？\\(1) 合力可以比 $F_1$ 和 $F_2$ 都小。\\(2) 合力必定比 $F_1$ 大。\\(3) 只有當 $F_1$ 和 $F_2$ 大小相等、方向相反時，合力才會是零。',
    r'Two forces $F_1$ and $F_2$ act at the same point, with $F_1>F_2$. Which of the following statements are correct?\\(1) The resultant can be smaller than both $F_1$ and $F_2$.\\(2) The resultant must be larger than $F_1$.\\(3) The resultant can be zero only when $F_1$ and $F_2$ are equal in magnitude and opposite in direction.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 正確：例如兩力接近反向時，合力接近 $F_1-F_2$，可以比兩個力都小。(2) 錯：夾角大時合力可以小於 $F_1$。(3) 正確：題中 $F_1>F_2$，所以合力不可能是零；兩個力的合力要是零，兩力必須等大反向。',
    r'(1) correct: e.g. when the forces are nearly opposite, the resultant is close to $F_1-F_2$, which can be smaller than both. (2) wrong: for a large angle the resultant can be less than $F_1$. (3) correct: here $F_1>F_2$, so the resultant cannot be zero; for two forces to give zero resultant they must be equal and opposite.'))

# 18 易：比例圖中合力的長度
Q.append(mc(T, 1,
    r'一名學生用比例尺 1 cm : 5 N 作圖，求一個 30 N 的力和一個 40 N 的力的合力，兩力互相垂直。代表合力的箭咀應長多少？',
    r'A student uses a scale of 1 cm : 5 N to draw the resultant of a 30 N force and a 40 N force which are perpendicular to each other. How long should the arrow representing the resultant be?',
    '10 cm', ['14 cm', '50 cm', '2.0 cm'],
    r'合力 $=\sqrt{30^2+40^2}=50$ N，長度 $=\dfrac{50}{5}=10$ cm。<W0>：把兩力直接相加（70 N）；<W1>：這是合力的大小（以 N 計），沒有按比例尺換算；<W2>：把 10 cm 錯除 5。',
    r'Resultant $=\sqrt{30^2+40^2}=50$ N, length $=\dfrac{50}{5}=10$ cm. <W0>: the forces simply added (70 N); <W1>: this is the resultant in N, not converted by the scale; <W2>: wrongly dividing 10 cm by 5 again.'))

# 19 中：船兩條互相垂直的繩
a19 = deg(math.atan(300 / 400))
Q.append(mc(T, 2,
    r'兩條水平繩拉着一艘小船，繩的張力分別為 400 N 和 300 N，兩條繩互相垂直，如下圖（俯視圖）所示。兩個拉力的合力的大小及合力與 400 N 的繩所成的角是多少？',
    r'A small boat is pulled by two horizontal ropes with tensions 400 N and 300 N. The two ropes are perpendicular to each other, as shown in the top view below. What are the magnitude of the resultant of the two pulls and the angle between the resultant and the 400 N rope?',
    ('500 N，%s' % A(a19), '500 N, %s' % A(a19)), [('500 N，%s' % A(90 - a19), '500 N, %s' % A(90 - a19)), ('700 N，%s' % A(a19), '700 N, %s' % A(a19)),
                                                   ('700 N，%s' % A(90 - a19), '700 N, %s' % A(90 - a19))],
    r'$F=\sqrt{400^2+300^2}=500$ N；$\tan\theta=\dfrac{300}{400}$，$\theta=%s$（與 400 N 的繩所成的角）。%s 是合力與 300 N 的繩所成的角；700 N 是把兩力直接相加。' % (A(a19)[1:-1], A(90 - a19)),
    r'$F=\sqrt{400^2+300^2}=500$ N; $\tan\theta=\dfrac{300}{400}$, $\theta=%s$ (the angle with the 400 N rope). %s is the angle with the 300 N rope; 700 N comes from adding the forces directly.' % (A(a19)[1:-1], A(90 - a19)),
    **figs(top_fig, [(45, '400 N', None), (-45, '300 N', None)], ra=-45, head=False)))

# 20 易：等大垂直力的方向
r20 = 60 * math.sqrt(2)
Q.append(mc(T, 1,
    r'兩個 60 N 的力作用於同一點，一個向北，另一個向東。合力的大小和方向是怎樣的？',
    r'Two 60 N forces act at the same point, one due north and the other due east. What are the magnitude and direction of the resultant?',
    ('%s N，指向東北方' % sf(r20), '%s N, towards the north-east' % sf(r20)),
    [('120 N，指向東北方', '120 N, towards the north-east'), ('%s N，指向西南方' % sf(r20), '%s N, towards the south-west' % sf(r20)), ('0', '0')],
    r'$F=\sqrt{60^2+60^2}=%s$ N；兩力等大，合力在兩力正中，即指向東北方。<W0>：直接相加；<W1>：方向相反；<W2>：誤以為等大的力互相抵消（只有方向相反時才會）。' % sf(r20),
    r'$F=\sqrt{60^2+60^2}=%s$ N; the forces are equal, so the resultant lies midway between them, towards the north-east. <W0>: simply adding; <W1>: opposite direction; <W2>: wrongly thinking equal forces cancel (they do only if opposite).' % sf(r20)))

# 21 易：三個力
Q.append(mc(T, 1,
    r'三個 10 N 的力作用於同一點：一個向東、一個向北、一個向西。這三個力的合力是多少？',
    r'Three 10 N forces act at the same point: one due east, one due north and one due west. What is the resultant of the three forces?',
    ('10 N，向北', '10 N due north'), [('30 N，向北', '30 N due north'), ('%s N，指向東北方' % sf(10 * math.sqrt(2), 2), '%s N, towards the north-east' % sf(10 * math.sqrt(2), 2)), ('0', '0')],
    r'向東和向西的兩個力互相抵消，只餘下 10 N 向北。<W0>：把三個力直接相加；<W1>：漏了向西的力；<W2>：誤以為三個等大的力必定互相抵消。',
    r'The forces due east and due west cancel, leaving 10 N due north. <W0>: all three simply added; <W1>: the westward force is left out; <W2>: wrongly thinking three equal forces always cancel.'))

# 22 中：把其中一力反向
a22 = deg(math.atan(6 / 8))
Q.append(mc(T, 2,
    r'一個 8.0 N 的力向東，另一個 6.0 N 的力向北，作用於同一點。若把 6.0 N 的力的方向改為向南（大小不變），新的合力是多少？',
    r'An 8.0 N force due east and a 6.0 N force due north act at the same point. If the direction of the 6.0 N force is changed to due south (magnitude unchanged), what is the new resultant?',
    ('10 N，東偏南 %s' % A(a22), '10 N, %s south of east' % A(a22)),
    [('10 N，東偏北 %s' % A(a22), '10 N, %s north of east' % A(a22)), ('2.0 N，向東', '2.0 N due east'), ('10 N，東偏南 %s' % A(90 - a22), '10 N, %s south of east' % A(90 - a22))],
    r'兩力仍然互相垂直，大小 $\sqrt{8.0^2+6.0^2}=10$ N 不變；$\tan\theta=\dfrac{6.0}{8.0}$，$\theta=%s$，方向在東偏南。<W0>：這是原本的合力；<W1>：誤以為兩力反向而相減；<W2>：用錯了 $\tan\theta=\dfrac{8.0}{6.0}$。' % A(a22),
    r'The forces are still perpendicular, so the magnitude $\sqrt{8.0^2+6.0^2}=10$ N is unchanged; $\tan\theta=\dfrac{6.0}{8.0}$, $\theta=%s$, now south of east. <W0>: this is the original resultant; <W1>: wrongly subtracting as if the forces were opposite; <W2>: wrongly using $\tan\theta=\dfrac{8.0}{6.0}$.' % A(a22)))

# 23 中：由合力求另一力
Q.append(mc(T, 2,
    r'兩個互相垂直的力作用於同一點，合力為 13 N。其中一個力為 5.0 N，另一個力是多少？',
    r'Two perpendicular forces act at the same point and their resultant is 13 N. One of the forces is 5.0 N. What is the other force?',
    '12 N', ['8.0 N', '18 N', sf(hyp(13, 5), 2) + ' N'],
    r'$F=\sqrt{13^2-5.0^2}=12$ N。<W0>：$13-5.0$；<W1>：$13+5.0$；<W2>：誤用 $\sqrt{13^2+5.0^2}$。',
    r'$F=\sqrt{13^2-5.0^2}=12$ N. <W0>: $13-5.0$; <W1>: $13+5.0$; <W2>: wrongly using $\sqrt{13^2+5.0^2}$.'))

# 24 難：兩等大力合力為 1.2 倍
th24 = 2 * deg(math.acos(0.6))
Q.append(mc(T, 3,
    r'兩個大小同為 $F$ 的力作用於同一點，它們的合力大小為 $1.2F$。兩力之間的角度是多少？',
    r'Two forces, each of magnitude $F$, act at the same point. The magnitude of their resultant is $1.2F$. What is the angle between the two forces?',
    A(th24), [A(th24 / 2), A(2 * deg(math.asin(0.6))), A(deg(math.acos(0.6)) + 90)],
    r'合力沿兩力的角平分線，每個力與它成 $\dfrac{\theta}{2}$：$2F\cos\dfrac{\theta}{2}=1.2F$，$\cos\dfrac{\theta}{2}=0.6$，$\dfrac{\theta}{2}=%s$，$\theta=%s$。<W0>：忘記乘 2，只求得半角；<W1>：誤用 $\sin\dfrac{\theta}{2}=0.6$；<W2>：誤把半角加 $90^\circ$。' % (A(th24 / 2)[1:-1], A(th24)[1:-1]),
    r'The resultant lies along the bisector, each force making $\dfrac{\theta}{2}$ with it: $2F\cos\dfrac{\theta}{2}=1.2F$, $\cos\dfrac{\theta}{2}=0.6$, $\dfrac{\theta}{2}=%s$, $\theta=%s$. <W0>: forgetting to double, giving only the half-angle; <W1>: wrongly using $\sin\dfrac{\theta}{2}=0.6$; <W2>: wrongly adding $90^\circ$ to the half-angle.' % (A(th24 / 2)[1:-1], A(th24)[1:-1])))


# 25 易：平行四邊形圖
def para_fig(L):
    b = PIC
    O, Ap, Bp = (0, 0), (3.4, 0), (1.3, 2.0)
    C = (Ap[0] + Bp[0], Ap[1] + Bp[1])
    b += arrow(0, 0, *Ap) + arrow(0, 0, *Bp)
    b += r'\draw[dashed] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (Ap + C + Bp)
    b += r'\draw (0,0) -- (%.2f,%.2f); \draw (%.2f,%.2f) -- (%.2f,%.2f);' % (C + Ap + Bp)
    b += r'\node[below left] at (0,0) {O}; \node[below right] at (%.2f,%.2f) {A}; \node[above left] at (%.2f,%.2f) {B}; \node[above right] at (%.2f,%.2f) {C};' % (Ap + Bp + C)
    b += r'\node[below] at (1.7,0) {$F_1$}; \node[left] at (0.6,1.05) {$F_2$};'
    return b + END


Q.append(mc(T, 1,
    r'下圖中，OA 和 OB 分別代表作用於 O 點的兩個力 $F_1$ 和 $F_2$，OACB 是一個平行四邊形。哪一條線代表 $F_1$ 和 $F_2$ 的合力？',
    r'In the figure below, OA and OB represent two forces $F_1$ and $F_2$ acting at point O, and OACB is a parallelogram. Which line represents the resultant of $F_1$ and $F_2$?',
    ('OC（由 O 指向 C）', 'OC (from O to C)'), [('CO（由 C 指向 O）', 'CO (from C to O)'), ('AB（由 A 指向 B）', 'AB (from A to B)'), ('BA（由 B 指向 A）', 'BA (from B to A)')],
    r'合力是由兩個力的共同起點 O 出發的對角線 OC。<W0>：方向相反；<W1>、<W2>：另一條對角線代表兩力之差，不是合力。',
    r'The resultant is the diagonal OC starting from the common point O. <W0>: opposite direction; <W1>, <W2>: the other diagonal represents the difference of the forces, not the resultant.',
    **figs(para_fig)))


# 26 中：首尾相接三角形
def tri_fig(L):
    b = PIC
    p0, p1, p2 = (0, 0), (3.2, 0.7), (4.2, 2.6)
    b += arrow(*(p0 + p1)) + arrow(*(p1 + p2)) + arrow(*(p0 + p2))
    b += r'\node[below right] at (1.6,0.35) {$P$}; \node[right] at (3.7,1.65) {$Q$}; \node[above left] at (2.1,1.3) {$R$};'
    return b + END


Q.append(mc(T, 2,
    r'下圖顯示三個力 $P$、$Q$ 和 $R$ 的箭咀。以下哪一條式正確描述它們的關係？',
    r'The figure below shows the arrows of three forces $P$, $Q$ and $R$. Which equation correctly describes their relation?',
    '$R=P+Q$', ['$P=Q+R$', '$Q=P+R$', '$P+Q+R=0$'],
    r'$P$ 和 $Q$ 首尾相接，$R$ 由 $P$ 的起點指向 $Q$ 的末端，所以 $R$ 是 $P$ 和 $Q$ 的合力。<W2>：只有三個箭咀首尾相接、組成閉合三角形（方向繞一圈）時，三力之和才是零；圖中 $R$ 的方向與 $P$、$Q$ 不是繞一圈的。',
    r'$P$ and $Q$ are joined tip to tail, and $R$ goes from the tail of $P$ to the head of $Q$, so $R$ is the resultant of $P$ and $Q$. <W2>: the sum is zero only if all three arrows join tip to tail round a closed triangle; here $R$ does not follow round with $P$ and $Q$.',
    **figs(tri_fig)))

# 27 中：不可能的加速度
Q.append(mc(T, 2,
    r'一個 2.0 kg 的物體放在光滑水平面上，只受兩個水平力作用：6.0 N 和 10 N，兩力的方向可以改變。以下哪一個不可能是物體的加速度的大小？',
    r'A 2.0 kg object on a smooth horizontal surface is acted on by only two horizontal forces, 6.0 N and 10 N, whose directions can be changed. Which of the following CANNOT be the magnitude of the acceleration of the object?',
    '1.5 ' + MS2, ['2.5 ' + MS2, '5.0 ' + MS2, '8.0 ' + MS2],
    r'合力範圍 4.0 N 至 16 N，$a=\dfrac{F}{m}$ 的範圍為 $\dfrac{4.0}{2.0}=2.0$ %s 至 $\dfrac{16}{2.0}=8.0$ %s。1.5 %s 小於最小值，不可能。' % (MS2, MS2, MS2),
    r'The resultant ranges from 4.0 N to 16 N, so $a=\dfrac{F}{m}$ ranges from $\dfrac{4.0}{2.0}=2.0$ %s to $\dfrac{16}{2.0}=8.0$ %s. 1.5 %s is below the minimum, so it is impossible.' % (MS2, MS2, MS2)))

# 28 中：垂直力 + 牛頓第二定律
Q.append(mc(T, 2,
    r'一個 0.50 kg 的冰球放在光滑的冰面上，同時受兩個水平力：3.0 N 向東和 4.0 N 向北。冰球的加速度的大小是多少？',
    r'A 0.50 kg puck on smooth ice is acted on by two horizontal forces at the same time: 3.0 N due east and 4.0 N due north. What is the magnitude of the acceleration of the puck?',
    '10 ' + MS2, ['14 ' + MS2, '2.5 ' + MS2, '3.5 ' + MS2],
    r'合力 $=\sqrt{3.0^2+4.0^2}=5.0$ N，$a=\dfrac{5.0}{0.50}=10$ %s。<W0>：把兩力直接相加（7.0 N）；<W1>：把合力乘以質量；<W2>：把 7.0 N 除以 2。' % MS2,
    r'Resultant $=\sqrt{3.0^2+4.0^2}=5.0$ N, $a=\dfrac{5.0}{0.50}=10$ %s. <W0>: forces added directly (7.0 N); <W1>: resultant multiplied by the mass; <W2>: 7.0 N divided by 2.' % MS2))

# 29 難：合力垂直於 F1
r29 = math.sqrt(10 ** 2 - 6 ** 2)
Q.append(mc(T, 3,
    r'兩個力 $F_1=6.0$ N 和 $F_2=10$ N 作用於同一點。它們的合力與 $F_1$ 互相垂直。合力的大小是多少？',
    r'Two forces $F_1=6.0$ N and $F_2=10$ N act at the same point. Their resultant is perpendicular to $F_1$. What is the magnitude of the resultant?',
    '8.0 N', [sf(hyp(6, 10), 2) + ' N', '4.0 N', '16 N'],
    r'首尾相接：$F_1$ 和合力 $R$ 互相垂直，$F_2$ 是直角三角形的斜邊，所以 $R=\sqrt{10^2-6.0^2}=8.0$ N。<W0>：誤把 $F_2$ 當作與 $F_1$ 垂直；<W1>：$10-6.0$；<W2>：$10+6.0$。',
    r'Tip to tail: $F_1$ and the resultant $R$ are perpendicular, so $F_2$ is the hypotenuse of the right-angled triangle: $R=\sqrt{10^2-6.0^2}=8.0$ N. <W0>: wrongly taking $F_2$ perpendicular to $F_1$; <W1>: $10-6.0$; <W2>: $10+6.0$.'))

# 30 難：三力 5、7、9 N
Q.append(mc(T, 3,
    r'三個大小分別為 5.0 N、7.0 N 和 9.0 N 的力作用於同一點，各力的方向可以在同一平面內任意改變。以下哪些陳述是正確的？\\(1) 三個力的合力最大為 21 N。\\(2) 三個力的合力可以是零。\\(3) 5.0 N 和 7.0 N 兩個力的合力最小為 2.0 N。',
    r'Three forces of magnitudes 5.0 N, 7.0 N and 9.0 N act at the same point. Their directions can be changed freely in the same plane. Which of the following statements are correct?\\(1) The maximum resultant of the three forces is 21 N.\\(2) The resultant of the three forces can be zero.\\(3) The minimum resultant of the 5.0 N and 7.0 N forces is 2.0 N.',
    st('123'), [st('12'), st('23'), st('13')],
    r'(1) 三力同向：$5.0+7.0+9.0=21$ N，正確。(3) $7.0-5.0=2.0$ N，正確。(2) 5.0 N 和 7.0 N 的合力可以是 2.0 N 至 12 N 之間的任何值，包括 9.0 N；把這個 9.0 N 的合力與第三個力反向，總合力便是零，正確。',
    r'(1) All in the same direction: $5.0+7.0+9.0=21$ N, correct. (3) $7.0-5.0=2.0$ N, correct. (2) The resultant of 5.0 N and 7.0 N can be anything from 2.0 N to 12 N, including 9.0 N; making it opposite to the third force gives a total of zero, so correct.'))

# 31 難：方格三個力（每格 2 N）
m31 = (hyp(3, 2) + hyp(1, 2) + hyp(1, 1)) * 2
Q.append(mc(T, 3,
    r'三個力 $F_1$、$F_2$ 和 $F_3$ 作用於 O 點，畫在方格上，如下圖所示。三個力的合力的大小是多少？',
    r'Three forces $F_1$, $F_2$ and $F_3$ acting at point O are drawn on a square grid as shown below. What is the magnitude of the resultant of the three forces?',
    sf(hyp(3, 3) * 2, 2) + ' N', [sf(hyp(3, 3), 2) + ' N', '12 N', sf(m31, 2) + ' N'],
    r'水平分量：$3-1+1=3$ 格；豎直分量：$2+2-1=3$ 格。合力 $=\sqrt{3^2+3^2}\times2=%s$ N。<W0>：沒有乘以每格 2 N；<W1>：把分量 3 格和 3 格相加再乘 2；<W2>：把三個力的大小直接相加。' % sf(hyp(3, 3) * 2, 2),
    r'Horizontal: $3-1+1=3$ squares; vertical: $2+2-1=3$ squares. Resultant $=\sqrt{3^2+3^2}\times2=%s$ N. <W0>: not multiplied by 2 N per square; <W1>: the components 3 and 3 squares added, then multiplied by 2; <W2>: the magnitudes of the three forces added directly.' % sf(hyp(3, 3) * 2, 2),
    **figs(grid_fig, 7, 6, (3, 2), [(3, 2, 3, 2, '$F_1$', 'south west'), (3, 2, -1, 2, '$F_2$', 'south east'), (3, 2, 1, -1, '$F_3$', 'west')], '2 N')))

# 32 難：由最大最小求垂直時的合力
Q.append(mc(T, 3,
    r'兩個力作用於同一點。兩力之間的角度由 $0^\circ$ 變至 $180^\circ$ 時，合力由 17 N 減至 7.0 N。當兩力互相垂直時，合力的大小是多少？',
    r'Two forces act at the same point. As the angle between them changes from $0^\circ$ to $180^\circ$, the resultant decreases from 17 N to 7.0 N. What is the magnitude of the resultant when the two forces are perpendicular?',
    '13 N', ['12 N', sf(hyp(17, 7), 3) + ' N', sf(math.sqrt(17 * 7), 3) + ' N'],
    r'$F_1+F_2=17$，$F_1-F_2=7.0$，得 $F_1=12$ N、$F_2=5.0$ N。互相垂直時 $F=\sqrt{12^2+5.0^2}=13$ N。<W0>：17 和 7.0 的平均值；<W1>：誤用 $\sqrt{17^2+7.0^2}$；<W2>：誤用 $\sqrt{17\times7.0}$。',
    r'$F_1+F_2=17$ and $F_1-F_2=7.0$ give $F_1=12$ N and $F_2=5.0$ N. When perpendicular, $F=\sqrt{12^2+5.0^2}=13$ N. <W0>: the mean of 17 and 7.0; <W1>: wrongly using $\sqrt{17^2+7.0^2}$; <W2>: wrongly using $\sqrt{17\times7.0}$.'))

# 33 難：兩艘拖船 + 阻力 → 加速度
F33 = 2 * 600 * math.cos(rad(25))
a33 = (F33 - 800) / 500
Q.append(mc(T, 3,
    r'兩條水平繩拉着一艘 500 kg 的小船，每條繩的張力為 600 N，分別在船前進方向兩邊各成 $25^\circ$，如下圖（俯視圖）所示。水對船的阻力為 800 N，方向與前進方向相反。船的加速度是多少？',
    r'A 500 kg boat is pulled by two horizontal ropes, each with tension 600 N, making $25^\circ$ on either side of the direction of motion, as shown in the top view below. The water resistance on the boat is 800 N, opposite to the direction of motion. What is the acceleration of the boat?',
    sf(a33) + ' ' + MS2, ['0.800 ' + MS2, sf(F33 / 500) + ' ' + MS2, sf((F33 + 800) / 500) + ' ' + MS2],
    r'兩繩沿前進方向的分量：$2\times600\cos25^\circ=%s$ N；側向分量互相抵消。$a=\dfrac{%s-800}{500}=%s$ %s。<W0>：沒有分解，用 1200 N；<W1>：漏了阻力；<W2>：把阻力加上去。' % (sf(F33, 4), sf(F33, 4), sf(a33), MS2),
    r'Components along the direction of motion: $2\times600\cos25^\circ=%s$ N; the sideways components cancel. $a=\dfrac{%s-800}{500}=%s$ %s. <W0>: not resolved, using 1200 N; <W1>: resistance left out; <W2>: resistance added instead of subtracted.' % (sf(F33, 4), sf(F33, 4), sf(a33), MS2),
    **figs(top_fig, [(25, '600 N', r'$25^\circ$'), (-25, '600 N', r'$25^\circ$')])))

# =====================================================================
# MC：力的分解（17 題）
# =====================================================================
T = 'resolve'
# R1 易
Q.append(mc(T, 1,
    r'一名學生用一條繩拉一個木箱，繩的張力為 60 N，與水平成 $35^\circ$，如下圖所示。張力的水平分量是多少？',
    r'A student pulls a crate with a rope. The tension is 60 N, at $35^\circ$ to the horizontal, as shown below. What is the horizontal component of the tension?',
    sf(60 * math.cos(rad(35))) + ' N', [sf(60 * math.sin(rad(35))) + ' N', sf(60 / math.cos(rad(35))) + ' N', sf(60 / math.tan(rad(35))) + ' N'],
    r'水平分量 $=60\cos35^\circ=%s$ N。<W0>：用了 $\sin$（這是豎直分量）；<W1>：誤用 $\dfrac{60}{\cos35^\circ}$；<W2>：誤用 $\dfrac{60}{\tan35^\circ}$。' % sf(60 * math.cos(rad(35))),
    r'Horizontal component $=60\cos35^\circ=%s$ N. <W0>: $\sin$ used (this is the vertical component); <W1>: wrongly $\dfrac{60}{\cos35^\circ}$; <W2>: wrongly $\dfrac{60}{\tan35^\circ}$.' % sf(60 * math.cos(rad(35))),
    **figs(pull_fig, 35, '60 N')))

# R2 中：與豎直成角
Q.append(mc(T, 2,
    r'一個 90 N 的力斜向作用在一個物體上，力與豎直方向成 $20^\circ$。這個力的水平分量是多少？',
    r'A 90 N force acts on an object at $20^\circ$ to the vertical. What is the horizontal component of this force?',
    sf(90 * math.sin(rad(20))) + ' N', [sf(90 * math.cos(rad(20))) + ' N', sf(90 * math.tan(rad(20))) + ' N', sf(90 / math.sin(rad(20))) + ' N'],
    r'力與豎直成 $20^\circ$，所以與水平成 $70^\circ$。水平分量 $=90\sin20^\circ=90\cos70^\circ=%s$ N。<W0>：誤把 $20^\circ$ 當作與水平所成的角，這是豎直分量；<W1>：誤用 $\tan$；<W2>：誤用除法。' % sf(90 * math.sin(rad(20))),
    r'The force makes $20^\circ$ with the vertical, i.e. $70^\circ$ with the horizontal. Horizontal component $=90\sin20^\circ=90\cos70^\circ=%s$ N. <W0>: $20^\circ$ wrongly taken as the angle with the horizontal (this is the vertical component); <W1>: $\tan$ wrongly used; <W2>: wrongly dividing.' % sf(90 * math.sin(rad(20)))))

# R3 易：由分量求力
Q.append(mc(T, 1,
    r'一個力的水平分量為 1.2 N，豎直分量為 0.50 N。這個力的大小是多少？',
    r'A force has a horizontal component of 1.2 N and a vertical component of 0.50 N. What is the magnitude of the force?',
    '1.3 N', ['1.7 N', '0.70 N', sf(math.sqrt(1.2 ** 2 - 0.5 ** 2), 2) + ' N'],
    r'兩個分量互相垂直：$F=\sqrt{1.2^2+0.50^2}=1.3$ N。<W0>：把分量直接相加；<W1>：把分量直接相減；<W2>：誤用 $\sqrt{1.2^2-0.50^2}$。',
    r'The components are perpendicular: $F=\sqrt{1.2^2+0.50^2}=1.3$ N. <W0>: components added directly; <W1>: components subtracted; <W2>: wrongly $\sqrt{1.2^2-0.50^2}$.'))

# R4 中：哪個水平分量最大
cands = [(50, 60), (40, 30), (45, 45), (60, 70)]
hc = [F * math.cos(rad(a)) for F, a in cands]
assert max(hc) == hc[1]
Q.append(mc(T, 2,
    r'以下四條繩各斜向拉一個箱子。哪一條繩的張力的水平分量最大？',
    r'Each of the following ropes pulls a box at an angle. For which rope is the horizontal component of the tension the largest?',
    (r'張力 40 N，與水平成 $30^\circ$', r'tension 40 N at $30^\circ$ to the horizontal'),
    [(r'張力 50 N，與水平成 $60^\circ$', r'tension 50 N at $60^\circ$ to the horizontal'), (r'張力 45 N，與水平成 $45^\circ$', r'tension 45 N at $45^\circ$ to the horizontal'),
     (r'張力 60 N，與水平成 $70^\circ$', r'tension 60 N at $70^\circ$ to the horizontal')],
    r'水平分量 $F\cos\theta$：$50\cos60^\circ=%s$ N，$40\cos30^\circ=%s$ N，$45\cos45^\circ=%s$ N，$60\cos70^\circ=%s$ N。最大的是 40 N、$30^\circ$。張力最大不代表水平分量最大，還要看角度。' % tuple(sf(x) for x in [hc[0], hc[1], hc[2], hc[3]]),
    r'Horizontal component $F\cos\theta$: $50\cos60^\circ=%s$ N, $40\cos30^\circ=%s$ N, $45\cos45^\circ=%s$ N, $60\cos70^\circ=%s$ N. The largest is 40 N at $30^\circ$. The largest tension does not necessarily give the largest horizontal component; the angle matters.' % tuple(sf(x) for x in [hc[0], hc[1], hc[2], hc[3]])))

# R5 中：帆船的側向分量
Q.append(mc(T, 2,
    r'風施於一艘帆船的帆上的力為 800 N，方向與船的前進方向成 $50^\circ$，如下圖（俯視圖）所示。這個力垂直於前進方向的分量是多少？',
    r'The wind exerts a force of 800 N on the sail of a sailing boat, at $50^\circ$ to the direction of motion of the boat, as shown in the top view below. What is the component of this force perpendicular to the direction of motion?',
    sf(800 * math.sin(rad(50))) + ' N', [sf(800 * math.cos(rad(50))) + ' N', sf(800 * math.tan(rad(50))) + ' N', sf(800 / math.cos(rad(50))) + ' N'],
    r'垂直於前進方向的分量 $=800\sin50^\circ=%s$ N。<W0>：這是沿前進方向的分量 $800\cos50^\circ$；<W1>：誤用 $\tan$；<W2>：誤用 $\dfrac{800}{\cos50^\circ}$。' % sf(800 * math.sin(rad(50))),
    r'Component perpendicular to the motion $=800\sin50^\circ=%s$ N. <W0>: this is the forward component $800\cos50^\circ$; <W1>: $\tan$ wrongly used; <W2>: wrongly $\dfrac{800}{\cos50^\circ}$.' % sf(800 * math.sin(rad(50))),
    **figs(top_fig, [(-50, '800 N', r'$50^\circ$')])))

# R6 中：由豎直分量求張力
Q.append(mc(T, 2,
    r'一條繩與水平成 $28^\circ$ 斜向上拉一個物體，繩的張力的豎直分量為 30 N。繩的張力是多少？',
    r'A rope pulls an object upwards at $28^\circ$ to the horizontal. The vertical component of the tension is 30 N. What is the tension in the rope?',
    sf(30 / math.sin(rad(28))) + ' N', [sf(30 / math.cos(rad(28))) + ' N', sf(30 * math.sin(rad(28))) + ' N', sf(30 / math.tan(rad(28))) + ' N'],
    r'$T\sin28^\circ=30$，$T=\dfrac{30}{\sin28^\circ}=%s$ N。<W0>：誤用 $\cos$；<W1>：誤用乘法 $30\sin28^\circ$；<W2>：$\dfrac{30}{\tan28^\circ}$ 是水平分量。' % sf(30 / math.sin(rad(28))),
    r'$T\sin28^\circ=30$, so $T=\dfrac{30}{\sin28^\circ}=%s$ N. <W0>: $\cos$ wrongly used; <W1>: wrongly multiplied, $30\sin28^\circ$; <W2>: $\dfrac{30}{\tan28^\circ}$ is the horizontal component.' % sf(30 / math.sin(rad(28)))))

# R7 中：由分量求角
a7 = deg(math.acos(30 / 50))
Q.append(mc(T, 2,
    r'一個 50 N 的力的水平分量為 30 N。這個力與水平所成的角是多少？',
    r'A 50 N force has a horizontal component of 30 N. What angle does the force make with the horizontal?',
    A(a7), [A(90 - a7), A(deg(math.atan(30 / 50))), A(90 - deg(math.atan(30 / 50)))],
    r'$50\cos\theta=30$，$\cos\theta=0.6$，$\theta=%s$。<W0>：誤用 $\sin\theta=0.6$（這是與豎直所成的角）；<W1>：誤用 $\tan\theta=\dfrac{30}{50}$；<W2>：誤用 $\tan$ 再以 $90^\circ$ 減。' % A(a7)[1:-1],
    r'$50\cos\theta=30$, $\cos\theta=0.6$, $\theta=%s$. <W0>: wrongly $\sin\theta=0.6$ (the angle with the vertical); <W1>: wrongly $\tan\theta=\dfrac{30}{50}$; <W2>: wrongly using $\tan$ and subtracting from $90^\circ$.' % A(a7)[1:-1]))

# R8 中：斜拉加速度
a8 = 25 * math.cos(rad(40)) / 4
Q.append(mc(T, 2,
    r'一個 4.0 kg 的箱子放在光滑水平地面上，一條繩以 25 N 的力拉它，繩與水平成 $40^\circ$ 斜向上。箱子沒有離開地面。箱子的加速度是多少？',
    r'A 4.0 kg box rests on a smooth horizontal floor. A rope pulls it with a force of 25 N at $40^\circ$ above the horizontal. The box stays on the floor. What is the acceleration of the box?',
    sf(a8) + ' ' + MS2, [sf(25 * math.sin(rad(40)) / 4) + ' ' + MS2, sf(25 / 4) + ' ' + MS2, sf(25 * math.cos(rad(40))) + ' ' + MS2],
    r'只有水平分量令箱子沿地面加速：$a=\dfrac{25\cos40^\circ}{4.0}=%s$ %s。<W0>：用了豎直分量；<W1>：沒有分解；<W2>：忘記除以質量。' % (sf(a8), MS2),
    r'Only the horizontal component accelerates the box along the floor: $a=\dfrac{25\cos40^\circ}{4.0}=%s$ %s. <W0>: the vertical component used; <W1>: not resolved; <W2>: not divided by the mass.' % (sf(a8), MS2)))

# R10 中：法向力剛為零
F10 = 3.0 * g / math.sin(rad(37))
Q.append(mc(T, 2,
    r'一個 3.0 kg 的物體放在水平地面上，一條與水平成 $37^\circ$ 的繩斜向上拉它。繩的張力最少要多大，地面施於物體的法向力才會變成零？（$g=9.81$ %s）' % MS2,
    r'A 3.0 kg object rests on a horizontal floor and is pulled by a rope at $37^\circ$ above the horizontal. What is the minimum tension for the normal force from the floor on the object to become zero? ($g=9.81$ %s)' % MS2,
    sf(F10) + ' N', [sf(3.0 * g / math.cos(rad(37))) + ' N', sf(3.0 * g * math.sin(rad(37))) + ' N', sf(3.0 * g) + ' N'],
    r'法向力為零時，張力的豎直分量等於重量：$T\sin37^\circ=3.0\times9.81$，$T=%s$ N。<W0>：誤用 $\cos$；<W1>：誤用乘法；<W2>：誤以為張力等於重量（只有豎直拉時才是）。' % sf(F10),
    r'When the normal force is zero, the vertical component of the tension equals the weight: $T\sin37^\circ=3.0\times9.81$, $T=%s$ N. <W0>: $\cos$ wrongly used; <W1>: wrongly multiplied; <W2>: tension wrongly taken as equal to the weight (true only for a vertical pull).' % sf(F10)))

# R11 難：勻速，求法向力
T11 = 30 / math.cos(rad(25))
R11 = 10 * g - T11 * math.sin(rad(25))
Q.append(mc(T, 3,
    r'一名學生用一條與水平成 $25^\circ$ 的繩，拉一個 10 kg 的箱子沿粗糙水平地面以勻速移動。箱子受到的摩擦力為 30 N。地面施於箱子的法向力是多少？（$g=9.81$ %s）' % MS2,
    r'A student pulls a 10 kg box along a rough horizontal floor at constant velocity with a rope at $25^\circ$ to the horizontal. The friction on the box is 30 N. What is the normal force from the floor on the box? ($g=9.81$ %s)' % MS2,
    sf(R11) + ' N', [sf(10 * g + T11 * math.sin(rad(25))) + ' N', sf(10 * g) + ' N', sf(10 * g - 30) + ' N'],
    r'勻速，水平方向：$T\cos25^\circ=30$，$T=%s$ N。豎直方向：$R=mg-T\sin25^\circ=98.1-%s=%s$ N。<W0>：誤把豎直分量加上去（斜向下推時才是）；<W1>：忽略了張力的豎直分量；<W2>：誤把摩擦力從重量減去。' % (sf(T11), sf(T11 * math.sin(rad(25))), sf(R11)),
    r'Constant velocity, horizontally: $T\cos25^\circ=30$, $T=%s$ N. Vertically: $R=mg-T\sin25^\circ=98.1-%s=%s$ N. <W0>: vertical component wrongly added (that would be for a downward push); <W1>: vertical component of the tension ignored; <W2>: friction wrongly subtracted from the weight.' % (sf(T11), sf(T11 * math.sin(rad(25))), sf(R11))))

# R12 易：方格（每格 5 N）
Q.append(mc(T, 1,
    r'一個力 $F$ 作用於 O 點，畫在方格上，如下圖所示。$F$ 的水平分量是多少？',
    r'A force $F$ acting at point O is drawn on a square grid as shown below. What is the horizontal component of $F$?',
    '20 N', ['15 N', '25 N', '4.0 N'],
    r'$F$ 的水平分量為 4 格 $=4\times5=20$ N。<W0>：這是豎直分量（3 格）；<W1>：這是 $F$ 的大小（5 格）；<W2>：只數格數，沒有乘以每格 5 N。',
    r'The horizontal component of $F$ is 4 squares $=4\times5=20$ N. <W0>: this is the vertical component (3 squares); <W1>: this is the magnitude of $F$ (5 squares); <W2>: only the squares counted, not multiplied by 5 N.',
    **figs(grid_fig, 6, 5, (1, 1), [(1, 1, 4, 3, '$F$', 'south east')], '5 N')))

# R13 易：判斷題
Q.append(mc(T, 1,
    r'一個力 $F$ 與水平成 $\theta$。以下哪些陳述是正確的？\\(1) $F$ 的水平分量為 $F\cos\theta$。\\(2) $F$ 的豎直分量為 $F\sin\theta$。\\(3) $F$ 的水平分量與豎直分量的大小之和等於 $F$。',
    r'A force $F$ makes an angle $\theta$ with the horizontal. Which of the following statements are correct?\\(1) The horizontal component of $F$ is $F\cos\theta$.\\(2) The vertical component of $F$ is $F\sin\theta$.\\(3) The sum of the magnitudes of the horizontal and vertical components of $F$ equals $F$.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1)、(2) 正確。(3) 錯：兩個分量互相垂直，應該是 $(F\cos\theta)^2+(F\sin\theta)^2=F^2$；分量的大小之和一般大於 $F$。',
    r'(1) and (2) are correct. (3) is wrong: the components are perpendicular, so $(F\cos\theta)^2+(F\sin\theta)^2=F^2$; the sum of their magnitudes is in general larger than $F$.'))

# R14 中：彈簧秤拉小車
T14 = 1.2 * 0.5 / math.cos(rad(40))
Q.append(mc(T, 2,
    r'在實驗中，一名學生用彈簧秤拉一輛 1.2 kg 的小車沿光滑水平路軌前進，彈簧秤與路軌成 $40^\circ$。小車的加速度為 0.50 %s。彈簧秤的讀數是多少？' % MS2,
    r'In an experiment, a student uses a spring balance to pull a 1.2 kg trolley along a smooth horizontal track. The spring balance makes $40^\circ$ with the track. The acceleration of the trolley is 0.50 %s. What is the reading of the spring balance?' % MS2,
    sf(T14) + ' N', [sf(0.6 / math.sin(rad(40))) + ' N', '0.600 N', sf(0.6 * math.cos(rad(40))) + ' N'],
    r'沿路軌的合力 $=ma=1.2\times0.50=0.60$ N $=F\cos40^\circ$，$F=%s$ N。<W0>：誤用 $\sin$；<W1>：這只是沿路軌的分量；<W2>：誤把 0.60 N 乘以 $\cos40^\circ$。' % sf(T14),
    r'Net force along the track $=ma=1.2\times0.50=0.60$ N $=F\cos40^\circ$, so $F=%s$ N. <W0>: $\sin$ wrongly used; <W1>: this is only the component along the track; <W2>: 0.60 N wrongly multiplied by $\cos40^\circ$.' % sf(T14)))

# R15 中：角度改變，水平分量減少多少
h20, h50 = 40 * math.cos(rad(20)), 40 * math.cos(rad(50))
Q.append(mc(T, 2,
    r'一個 40 N 的力斜向上拉一個箱子。把力與水平所成的角由 $20^\circ$ 增加至 $50^\circ$（力的大小不變），力的水平分量減少了多少？',
    r'A 40 N force pulls a box upwards at an angle. The angle between the force and the horizontal is increased from $20^\circ$ to $50^\circ$ (magnitude unchanged). By how much does the horizontal component decrease?',
    sf(h20 - h50) + ' N', [sf(40 * math.sin(rad(50)) - 40 * math.sin(rad(20))) + ' N', sf(40 * math.cos(rad(30))) + ' N', sf(40 * (1 - math.cos(rad(30)))) + ' N'],
    r'$40\cos20^\circ-40\cos50^\circ=%s-%s=%s$ N。<W0>：這是豎直分量增加的數值；<W1>、<W2>：誤以角度之差 $30^\circ$ 直接計算，$\cos20^\circ-\cos50^\circ\ne1-\cos30^\circ$。' % (sf(h20), sf(h50), sf(h20 - h50)),
    r'$40\cos20^\circ-40\cos50^\circ=%s-%s=%s$ N. <W0>: this is the increase in the vertical component; <W1>, <W2>: wrongly working with the angle difference $30^\circ$; $\cos20^\circ-\cos50^\circ\ne1-\cos30^\circ$.' % (sf(h20), sf(h50), sf(h20 - h50))))

# R16 難：推 vs 拉
Q.append(mc(T, 3,
    r'一個箱子放在粗糙水平地面上。一名學生可以用大小為 $F$ 的力，斜向下 $30^\circ$ 推它，或斜向上 $30^\circ$ 拉它。以下哪些陳述是正確的？\\(1) 兩種方法中，$F$ 的水平分量相同。\\(2) 推箱子時，地面施於箱子的法向力較大。\\(3) 若摩擦力隨法向力增大而增大，拉箱子較容易令它移動。',
    r'A box rests on a rough horizontal floor. A student can either push it with a force $F$ directed $30^\circ$ below the horizontal, or pull it with a force $F$ directed $30^\circ$ above the horizontal. Which of the following statements are correct?\\(1) The horizontal component of $F$ is the same in both cases.\\(2) The normal force from the floor on the box is larger when pushing.\\(3) If friction increases with the normal force, pulling makes it easier to move the box.',
    st('123'), [st('12'), st('1'), st('23')],
    r'(1) 兩者的水平分量都是 $F\cos30^\circ$，正確。(2) 推時豎直分量向下，$R=mg+F\sin30^\circ$；拉時 $R=mg-F\sin30^\circ$，正確。(3) 拉時法向力較小，摩擦力較小，水平分量相同，所以較易移動，正確。',
    r'(1) Both horizontal components are $F\cos30^\circ$: correct. (2) Pushing gives a downward vertical component, $R=mg+F\sin30^\circ$; pulling gives $R=mg-F\sin30^\circ$: correct. (3) Pulling gives a smaller normal force and hence smaller friction, with the same horizontal component, so it is easier: correct.'))

# R17 易：拉線
Q.append(mc(T, 1,
    r'一條拉線把一支旗桿固定在地上，拉線與水平地面成 $60^\circ$，張力為 900 N。拉線的張力的水平分量是多少？',
    r'A guy wire holds a flagpole. The wire makes $60^\circ$ with the horizontal ground and its tension is 900 N. What is the horizontal component of the tension?',
    '450 N', [sf(900 * math.sin(rad(60))) + ' N', '1800 N', sf(900 / math.sqrt(3)) + ' N'],
    r'水平分量 $=900\cos60^\circ=450$ N。<W0>：這是豎直分量 $900\sin60^\circ$；<W1>：誤用 $\dfrac{900}{\cos60^\circ}$；<W2>：誤用 $\dfrac{900}{\tan60^\circ}$。',
    r'Horizontal component $=900\cos60^\circ=450$ N. <W0>: this is the vertical component $900\sin60^\circ$; <W1>: wrongly $\dfrac{900}{\cos60^\circ}$; <W2>: wrongly $\dfrac{900}{\tan60^\circ}$.'))

# R18 難：與運動方向成 120°
Q.append(mc(T, 3,
    r'一個物體沿直線向東移動。一個 100 N 的力作用在物體上，力的方向與向東方向成 $120^\circ$。這個力沿東西方向的分量是怎樣的？',
    r'An object moves due east along a straight line. A 100 N force acts on the object in a direction making $120^\circ$ with due east. What is the component of this force along the east–west direction?',
    ('50 N，向西', '50 N due west'), [('50 N，向東', '50 N due east'), ('%s N，向西' % sf(100 * math.sin(rad(60))), '%s N due west' % sf(100 * math.sin(rad(60)))),
                                      ('%s N，向東' % sf(100 * math.sin(rad(60))), '%s N due east' % sf(100 * math.sin(rad(60))))],
    r'$100\cos120^\circ=-50$ N，負號表示向西（與運動方向相反）。也可看成力與向西方向成 $60^\circ$：$100\cos60^\circ=50$ N 向西。<W0>：忽略了方向；<W1>、<W2>：用錯 $\sin$，那是南北方向的分量。',
    r'$100\cos120^\circ=-50$ N; the negative sign means due west (opposite to the motion). Equivalently, the force makes $60^\circ$ with due west: $100\cos60^\circ=50$ N due west. <W0>: direction ignored; <W1>, <W2>: $\sin$ wrongly used, which gives the north–south component.'))

# =====================================================================
# SQ：力的合成（20 題）
# =====================================================================
T = 'add'
# SA1 易
r = hyp(18, 24)
a = deg(math.atan(24 / 18))
r2 = hyp(18, 48)
Q.append(sq(T, 1,
    r'兩個力作用於 O 點：$F_1=18$ N 向東，$F_2=24$ N 向北，如下圖所示。',
    r'Two forces act at point O: $F_1=18$ N due east and $F_2=24$ N due north, as shown below.',
    [P(2, 2, r'求 $F_1$ 和 $F_2$ 的合力的大小。', r'Find the magnitude of the resultant of $F_1$ and $F_2$.',
       r'$F=\sqrt{18^2+24^2}$ \quad 1M\\$=30$ N \quad 1A', r'$F=\sqrt{18^2+24^2}$ \quad 1M\\$=30$ N \quad 1A', '1M+1A'),
     P(2, 2, r'求合力的方向（以與東方所成的角表示）。', r'Find the direction of the resultant (as an angle measured from due east).',
       r'$\tan\theta=\dfrac{24}{18}$ \quad 1M\\$\theta=%s$，即東偏北 %s \quad 1A' % (A(a)[1:-1], A(a)), r'$\tan\theta=\dfrac{24}{18}$ \quad 1M\\$\theta=%s$, i.e. %s north of east \quad 1A' % (A(a)[1:-1], A(a)), '1M+1A'),
     P(2, 2, r'若 $F_2$ 增加至原來的兩倍，合力的大小是否也變為原來的兩倍？試以計算說明。', r'If $F_2$ is doubled, is the magnitude of the resultant also doubled? Explain with a calculation.',
       r'新合力 $=\sqrt{18^2+48^2}=%s$ N \quad 1A\\不是 60 N，所以合力沒有變為兩倍。 \quad 1' % sf(r2), r'New resultant $=\sqrt{18^2+48^2}=%s$ N \quad 1A\\It is not 60 N, so the resultant is not doubled. \quad 1' % sf(r2), '1A+1')],
    **figs(forces_fig, [(0, 2.6, '$F_1=18$ N', 0.95), (90, 2.2, '$F_2=24$ N', 0.35)], ra=(0,), north=(-1.2, 1.0))))

# SA2 易
Q.append(sq(T, 1,
    r'兩個大小分別為 12 N 和 5.0 N 的力作用於同一點，兩力之間的角度可以改變。',
    r'Two forces of magnitudes 12 N and 5.0 N act at the same point. The angle between them can be changed.',
    [P(1, 1, r'寫出合力的最大值。', r'Write down the maximum value of the resultant.', r'17 N \quad 1A', r'17 N \quad 1A', '1A'),
     P(1, 1, r'寫出合力的最小值。', r'Write down the minimum value of the resultant.', r'7.0 N \quad 1A', r'7.0 N \quad 1A', '1A'),
     P(2, 2, r'求兩力互相垂直時合力的大小。', r'Find the magnitude of the resultant when the forces are perpendicular.',
       r'$F=\sqrt{12^2+5.0^2}$ \quad 1M\\$=13$ N \quad 1A', r'$F=\sqrt{12^2+5.0^2}$ \quad 1M\\$=13$ N \quad 1A', '1M+1A'),
     P(1, 2, r'一名學生說：「調整角度，合力可以是 20 N。」解釋為何這說法不正確。', r'A student says, ‘By adjusting the angle, the resultant can be 20 N.’ Explain why this is incorrect.',
       r'合力最大只有 17 N（兩力同向時），20 N 超出合力的範圍。 \quad 1', r'The maximum resultant is only 17 N (forces in the same direction); 20 N is outside the possible range. \quad 1', '1')]))

# SA3 中：作圖步驟 + 分量
x, y = 40 + 30 * math.cos(rad(70)), 30 * math.sin(rad(70))
r = hyp(x, y)
a = deg(math.atan(y / x))
Q.append(sq(T, 2,
    r'兩個力作用於 O 點：$F_1=40$ N 向東，$F_2=30$ N 指向東偏北 $70^\circ$，如下圖所示（不按比例）。',
    r'Two forces act at point O: $F_1=40$ N due east and $F_2=30$ N directed $70^\circ$ north of east, as shown below (not to scale).',
    [P(3, 4, r'描述如何用平行四邊形法作比例圖求合力。', r'Describe how to find the resultant by a scale drawing using the parallelogram method.',
       r'選用適當的比例尺，例如 1 cm : 10 N。 \quad 1\\由同一點畫 4.0 cm 向東及 3.0 cm 指向東偏北 $70^\circ$ 的線，並完成平行四邊形。 \quad 1\\由該點畫對角線，量度其長度並按比例尺換算成合力，用量角器量度它與東方所成的角。 \quad 1',
       r'Choose a suitable scale, e.g. 1 cm : 10 N. \quad 1\\From one point draw 4.0 cm due east and 3.0 cm at $70^\circ$ north of east, and complete the parallelogram. \quad 1\\Draw the diagonal from that point, measure its length and convert it with the scale; measure its angle from east with a protractor. \quad 1', '1+1+1'),
     P(3, 4, r'把 $F_2$ 分解成向東及向北的分量，從而求合力的大小及方向。', r'By resolving $F_2$ into components due east and due north, find the magnitude and direction of the resultant.',
       r'向東：$40+30\cos70^\circ=%s$ N；向北：$30\sin70^\circ=%s$ N \quad 1M\\$F=\sqrt{%s^2+%s^2}=%s$ N \quad 1A\\$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s$（東偏北） \quad 1A' % (sf(x), sf(y), sf(x), sf(y), sf(r), sf(y), sf(x), A(a)[1:-1]),
       r'East: $40+30\cos70^\circ=%s$ N; north: $30\sin70^\circ=%s$ N \quad 1M\\$F=\sqrt{%s^2+%s^2}=%s$ N \quad 1A\\$\tan\theta=\dfrac{%s}{%s}$, $\theta=%s$ (north of east) \quad 1A' % (sf(x), sf(y), sf(x), sf(y), sf(r), sf(y), sf(x), A(a)[1:-1]), '1M+1A+1A')],
    **figs(forces_fig, [(0, 2.8, '$F_1=40$ N', 0.95), (70, 2.2, '$F_2=30$ N', 0.55)], arcs=[(0, 70, 0.7, r'$70^\circ$')])))

# SA4 中：方格每格 0.5 N
r = hyp(3.0, 2.5)
a = deg(math.atan(2.5 / 3.0))
Q.append(sq(T, 2,
    r'兩個力 $F_1$ 和 $F_2$ 作用於 O 點，畫在方格上，如下圖所示。',
    r'Two forces $F_1$ and $F_2$ acting at point O are drawn on a square grid as shown below.',
    [P(2, 2, r'寫出 $F_1$ 和 $F_2$ 各自的水平分量及豎直分量（以 N 計）。', r'Write down the horizontal and vertical components (in N) of $F_1$ and of $F_2$.',
       r'$F_1$：水平 2.5 N，豎直 0.5 N \quad 1A\\$F_2$：水平 0.5 N，豎直 2.0 N \quad 1A', r'$F_1$: horizontal 2.5 N, vertical 0.5 N \quad 1A\\$F_2$: horizontal 0.5 N, vertical 2.0 N \quad 1A', '1A+1A'),
     P(2, 2, r'求合力的大小。', r'Find the magnitude of the resultant.',
       r'合力的分量：水平 3.0 N，豎直 2.5 N \quad 1M\\$F=\sqrt{3.0^2+2.5^2}=%s$ N \quad 1A' % sf(r), r'Components of resultant: horizontal 3.0 N, vertical 2.5 N \quad 1M\\$F=\sqrt{3.0^2+2.5^2}=%s$ N \quad 1A' % sf(r), '1M+1A'),
     P(1, 2, r'求合力與水平所成的角。', r'Find the angle between the resultant and the horizontal.',
       r'$\tan\theta=\dfrac{2.5}{3.0}$，$\theta=%s$ \quad 1A' % A(a)[1:-1], r'$\tan\theta=\dfrac{2.5}{3.0}$, $\theta=%s$ \quad 1A' % A(a)[1:-1], '1A')],
    **figs(grid_fig, 8, 7, (1, 1), [(1, 1, 5, 1, '$F_1$', 'west'), (1, 1, 1, 4, '$F_2$', 'south')], '0.5 N')))

# SA5 中：實驗（表）
r_t2 = 2 * 5.0 * math.cos(rad(30))
Q.append(sq(T, 2,
    r'一名學生用三個彈簧秤 A、B 和 C 拉一個小金屬環，環放在水平桌面上的白紙上並保持靜止。她記錄了彈簧秤 A 和 B 的讀數、兩者之間的角度及 C 的讀數，結果如下表所示。',
    r'A student uses three spring balances A, B and C to pull a small metal ring on a sheet of white paper on a horizontal table. The ring stays at rest. She records the readings of A and B, the angle between them, and the reading of C. The results are shown below.',
    [P(3, 4, r'描述她如何用作圖法，求 A 和 B 兩個拉力的合力。', r'Describe how she can find the resultant of the pulls of A and B by a scale drawing.',
       r'在白紙上沿每條繩的方向標記兩點，畫出 A 和 B 的拉力方向。 \quad 1\\選用比例尺，由環的位置沿兩個方向畫出代表兩力的線段。 \quad 1\\完成平行四邊形，量度對角線的長度並換算成力。 \quad 1',
       r'Mark two points along each string on the paper to record the directions of the pulls of A and B. \quad 1\\Choose a scale and draw lines representing the two forces from the position of the ring. \quad 1\\Complete the parallelogram, measure the diagonal and convert it to a force. \quad 1', '1+1+1'),
     P(1, 2, r'解釋為何 C 的讀數應等於 A 和 B 的拉力的合力的大小。', r'Explain why the reading of C should equal the magnitude of the resultant of the pulls of A and B.',
       r'環靜止，合力為零，所以 C 的拉力與 A、B 的合力大小相等、方向相反。 \quad 1', r'The ring is at rest, so the net force is zero; the pull of C is equal in magnitude and opposite in direction to the resultant of A and B. \quad 1', '1'),
     P(2, 3, r'以計算驗證第 2 次的結果是否符合 (b) 的說法。', r'Verify by calculation whether the result of Trial 2 agrees with the statement in (b).',
       r'A、B 等大，合力 $=2\times5.0\cos30^\circ$ \quad 1M\\$=%s$ N，與 C 的讀數 8.7 N 相符。 \quad 1A' % sf(r_t2), r'A and B are equal, resultant $=2\times5.0\cos30^\circ$ \quad 1M\\$=%s$ N, which agrees with the reading of C, 8.7 N. \quad 1A' % sf(r_t2), '1M+1A')],
    fig_zh=table('zh', [('次數', ['1', '2']), ('A 的讀數 / N', ['4.0', '5.0']), ('B 的讀數 / N', ['3.0', '5.0']), ('A 與 B 之間的角度', [r'$90^\circ$', r'$60^\circ$']), ('C 的讀數 / N', ['5.0', '8.7'])], hw=3.4),
    fig_en=table('en', [('Trial', ['1', '2']), ('reading of A / N', ['4.0', '5.0']), ('reading of B / N', ['3.0', '5.0']), ('angle between A and B', [r'$90^\circ$', r'$60^\circ$']), ('reading of C / N', ['5.0', '8.7'])], hw=3.9)))

# SA6 中：表 R 對 θ
R60 = math.sqrt(64 + 36 + 96 * 0.5)
R120 = math.sqrt(64 + 36 - 96 * 0.5)
Q.append(sq(T, 2,
    r'兩個力 8.0 N 和 6.0 N 作用於同一點，兩力之間的角度為 $\theta$。下表列出不同 $\theta$ 時合力 $R$ 的大小，部分數值未填上。',
    r'Two forces, 8.0 N and 6.0 N, act at the same point with an angle $\theta$ between them. The table below lists the magnitude of the resultant $R$ for different $\theta$; some values are missing.',
    [P(3, 3, r'求 X、Y 和 Z 的數值。', r'Find the values of X, Y and Z.',
       r'X $=8.0+6.0=14$ N \quad 1A\\Y $=\sqrt{8.0^2+6.0^2}=10$ N \quad 1A\\Z $=8.0-6.0=2.0$ N \quad 1A', r'X $=8.0+6.0=14$ N \quad 1A\\Y $=\sqrt{8.0^2+6.0^2}=10$ N \quad 1A\\Z $=8.0-6.0=2.0$ N \quad 1A', '1A+1A+1A'),
     P(1, 2, r'描述 $R$ 怎樣隨 $\theta$ 改變。', r'Describe how $R$ varies with $\theta$.',
       r'$\theta$ 越大，$R$ 越小（由 14 N 減至 2.0 N）。 \quad 1', r'As $\theta$ increases, $R$ decreases (from 14 N to 2.0 N). \quad 1', '1'),
     P(1, 2, r'解釋為何 $\theta=120^\circ$ 時合力比 8.0 N 還要小。', r'Explain why the resultant is smaller than 8.0 N when $\theta=120^\circ$.',
       r'夾角大於 $90^\circ$ 時，6.0 N 的力有一個分量與 8.0 N 的力方向相反，抵消了部分 8.0 N 的力。 \quad 1', r'For an angle larger than $90^\circ$, the 6.0 N force has a component opposite to the 8.0 N force, cancelling part of it. \quad 1', '1')],
    fig_zh=table('zh', [(r'$\theta$', [r'$0^\circ$', r'$60^\circ$', r'$90^\circ$', r'$120^\circ$', r'$180^\circ$']), (r'$R$ / N', ['X', sf(R60), 'Y', sf(R120), 'Z'])], cw=1.3, hw=1.6),
    fig_en=table('en', [(r'$\theta$', [r'$0^\circ$', r'$60^\circ$', r'$90^\circ$', r'$120^\circ$', r'$180^\circ$']), (r'$R$ / N', ['X', sf(R60), 'Y', sf(R120), 'Z'])], cw=1.3, hw=1.6)))

# SA7 易：拔河
Q.append(sq(T, 1,
    r'在一場拔河比賽中，甲隊三名隊員分別以 320 N、280 N 和 250 N 的力向左拉繩，乙隊兩名隊員分別以 400 N 和 420 N 的力向右拉繩。所有力都沿繩的方向。',
    r'In a tug-of-war, three members of Team X pull the rope to the left with forces of 320 N, 280 N and 250 N, while two members of Team Y pull to the right with forces of 400 N and 420 N. All forces are along the rope.',
    [P(2, 2, r'求繩所受的合力的大小和方向。', r'Find the magnitude and direction of the resultant force on the rope.',
       r'向左：$320+280+250=850$ N；向右：$400+420=820$ N \quad 1M\\合力 $=30$ N，向左 \quad 1A', r'Left: $320+280+250=850$ N; right: $400+420=820$ N \quad 1M\\Resultant $=30$ N to the left \quad 1A', '1M+1A'),
     P(1, 1, r'乙隊再加入一名隊員，以 50 N 的力向右拉。求新的合力。', r'Another member joins Team Y and pulls to the right with 50 N. Find the new resultant.',
       r'$870-850=20$ N，向右 \quad 1A', r'$870-850=20$ N to the right \quad 1A', '1A'),
     P(1, 2, r'寫出要使繩的合力為零，兩隊的拉力須符合的條件。', r'State the condition on the pulls of the two teams for the resultant force on the rope to be zero.',
       r'兩隊拉力的總和大小相等（方向相反）。 \quad 1', r'The total pulls of the two teams are equal in magnitude (and opposite in direction). \quad 1', '1')]))

# SA8 難：兩艘拖船（不對稱）
T1, T2, a1, a2 = 5.0e4, 4.0e4, 25, 35
fw = T1 * math.cos(rad(a1)) + T2 * math.cos(rad(a2))
sd = T1 * math.sin(rad(a1)) - T2 * math.sin(rad(a2))
rr = hyp(fw, sd)
ang = deg(math.atan(abs(sd) / fw))
T2n = T1 * math.sin(rad(a1)) / math.sin(rad(a2))
assert sd < 0
Q.append(sq(T, 3,
    r'兩艘拖船用水平繩拉一艘大船。繩 1 的張力 $T_1=5.0\times10^4$ N，在前進方向左邊 $25^\circ$；繩 2 的張力 $T_2=4.0\times10^4$ N，在前進方向右邊 $35^\circ$，如下圖（俯視圖）所示。',
    r'Two tugboats pull a ship with horizontal ropes. Rope 1 has tension $T_1=5.0\times10^4$ N at $25^\circ$ to the left of the direction of motion; rope 2 has tension $T_2=4.0\times10^4$ N at $35^\circ$ to the right, as shown in the top view below.',
    [P(2, 2, r'求兩條繩的張力沿前進方向的分量之和。', r'Find the sum of the components of the two tensions along the direction of motion.',
       r'$5.0\times10^4\cos25^\circ+4.0\times10^4\cos35^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sci(fw), r'$5.0\times10^4\cos25^\circ+4.0\times10^4\cos35^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sci(fw), '1M+1A'),
     P(2, 2, r'求兩條繩的張力垂直於前進方向的分量的淨值，並指出它向左還是向右。', r'Find the net component of the two tensions perpendicular to the direction of motion, and state whether it is to the left or right.',
       r'$5.0\times10^4\sin25^\circ-4.0\times10^4\sin35^\circ=%s$ N \quad 1M\\淨值 $%s$ N，向右 \quad 1A' % (sf(sd), sci(abs(sd))), r'$5.0\times10^4\sin25^\circ-4.0\times10^4\sin35^\circ=%s$ N \quad 1M\\Net $%s$ N, to the right \quad 1A' % (sf(sd), sci(abs(sd))), '1M+1A'),
     P(2, 2, r'求合力的大小及合力與前進方向所成的角。', r'Find the magnitude of the resultant and its angle with the direction of motion.',
       r'$F=\sqrt{(%s)^2+(%s)^2}=%s$ N \quad 1A\\$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s$ \quad 1A' % (sci(fw), sci(abs(sd)), sci(rr), sci(abs(sd)), sci(fw), A(ang)[1:-1]),
       r'$F=\sqrt{(%s)^2+(%s)^2}=%s$ N \quad 1A\\$\tan\theta=\dfrac{%s}{%s}$, $\theta=%s$ \quad 1A' % (sci(fw), sci(abs(sd)), sci(rr), sci(abs(sd)), sci(fw), A(ang)[1:-1]), '1A+1A'),
     P(2, 3, r'若要合力正好沿前進方向，$T_1$ 及兩條繩的方向不變，$T_2$ 應改為多少？', r'For the resultant to be exactly along the direction of motion, with $T_1$ and the directions of both ropes unchanged, what should $T_2$ be?',
       r'側向分量相消：$T_2\sin35^\circ=5.0\times10^4\sin25^\circ$ \quad 1M\\$T_2=%s$ N \quad 1A' % sci(T2n), r'Sideways components cancel: $T_2\sin35^\circ=5.0\times10^4\sin25^\circ$ \quad 1M\\$T_2=%s$ N \quad 1A' % sci(T2n), '1M+1A')],
    **figs(top_fig, [(25, '$T_1$', r'$25^\circ$'), (-35, '$T_2$', r'$35^\circ$')])))
# 修正：上面 (a) 的 sci 寫法
Q[-1]['parts'][1]['ms_zh'] = r'$5.0\times10^4\sin25^\circ-4.0\times10^4\sin35^\circ=%s$ N \quad 1M\\淨值 $%s$ N，向右 \quad 1A' % (sci(sd), sci(abs(sd)))
Q[-1]['parts'][1]['ms_en'] = r'$5.0\times10^4\sin25^\circ-4.0\times10^4\sin35^\circ=%s$ N \quad 1M\\Net $%s$ N, to the right \quad 1A' % (sci(sd), sci(abs(sd)))
Q[-1]['parts'][2]['ms_zh'] = r'$F=\sqrt{(%s)^2+(%s)^2}=%s$ N \quad 1A\\$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s$ \quad 1A' % (sci(fw), sci(abs(sd)), sci(rr), sci(abs(sd)), sci(fw), A(ang)[1:-1])

# SA9 難：兩等大力 2θ
R9 = 2 * 50 * math.cos(rad(50))
th = deg(math.acos(80 / 100))
Q.append(sq(T, 3,
    r'兩個大小同為 $F$ 的力作用於 O 點，分別在虛線兩邊各成 $\theta$，如下圖所示。',
    r'Two forces, each of magnitude $F$, act at point O, each making an angle $\theta$ with the dashed line on either side, as shown below.',
    [P(2, 3, r'證明兩力的合力的大小為 $2F\cos\theta$，並寫出它的方向。', r'Show that the magnitude of the resultant is $2F\cos\theta$, and state its direction.',
       r'垂直於虛線的分量 $F\sin\theta$ 互相抵消；沿虛線的分量相加：$F\cos\theta+F\cos\theta=2F\cos\theta$ \quad 1\\方向沿虛線（兩力的角平分線）。 \quad 1',
       r'The components $F\sin\theta$ perpendicular to the dashed line cancel; the components along it add: $F\cos\theta+F\cos\theta=2F\cos\theta$ \quad 1\\Direction: along the dashed line (the bisector of the two forces). \quad 1', '1+1'),
     P(2, 2, r'若 $F=50$ N，$\theta=50^\circ$，求合力的大小。', r'If $F=50$ N and $\theta=50^\circ$, find the magnitude of the resultant.',
       r'$2\times50\cos50^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R9), r'$2\times50\cos50^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R9), '1M+1A'),
     P(2, 2, r'若 $F=50$ N，要使合力為 80 N，求兩力之間的角度 $2\theta$。', r'If $F=50$ N, find the angle $2\theta$ between the two forces for the resultant to be 80 N.',
       r'$2(50)\cos\theta=80$，$\cos\theta=0.8$，$\theta=%s$ \quad 1M\\$2\theta=%s$ \quad 1A' % (A(th)[1:-1], A(2 * th)[1:-1]), r'$2(50)\cos\theta=80$, $\cos\theta=0.8$, $\theta=%s$ \quad 1M\\$2\theta=%s$ \quad 1A' % (A(th)[1:-1], A(2 * th)[1:-1]), '1M+1A')],
    **figs(forces_fig, [(35, 2.4, '$F$', 0.35), (-35, 2.4, '$F$', 0.35)], dashed=[(0, 3.2)], arcs=[(0, 35, 1.0, r'$\theta$'), (-35, 0, 1.0, r'$\theta$')])))

# SA10 易：冰球
r = hyp(2.4, 1.0)
a = deg(math.atan(1.0 / 2.4))
Q.append(sq(T, 1,
    r'一個 0.65 kg 的冰球放在光滑的水平冰面上，同時受兩個水平力：2.4 N 向東和 1.0 N 向北，如下圖（俯視圖）所示。',
    r'A 0.65 kg puck on smooth horizontal ice is acted on by two horizontal forces at the same time: 2.4 N due east and 1.0 N due north, as shown in the top view below.',
    [P(2, 2, r'求冰球所受的合力的大小。', r'Find the magnitude of the resultant force on the puck.',
       r'$F=\sqrt{2.4^2+1.0^2}$ \quad 1M\\$=2.6$ N \quad 1A', r'$F=\sqrt{2.4^2+1.0^2}$ \quad 1M\\$=2.6$ N \quad 1A', '1M+1A'),
     P(2, 2, r'求冰球的加速度的大小及方向。', r'Find the magnitude and direction of the acceleration of the puck.',
       r'$a=\dfrac{2.6}{0.65}=4.0$ %s \quad 1A\\$\tan\theta=\dfrac{1.0}{2.4}$，方向為東偏北 %s \quad 1A' % (MS2, A(a)), r'$a=\dfrac{2.6}{0.65}=4.0$ %s \quad 1A\\$\tan\theta=\dfrac{1.0}{2.4}$, direction %s north of east \quad 1A' % (MS2, A(a)), '1A+1A'),
     P(1, 1, r'若移去 1.0 N 的力，冰球的加速度變為多少？', r'If the 1.0 N force is removed, what does the acceleration of the puck become?',
       r'$\dfrac{2.4}{0.65}=%s$ %s，向東 \quad 1A' % (sf(2.4 / 0.65), MS2), r'$\dfrac{2.4}{0.65}=%s$ %s due east \quad 1A' % (sf(2.4 / 0.65), MS2), '1A')],
    **figs(forces_fig, [(0, 2.6, '2.4 N', 0.6), (90, 1.3, '1.0 N', 0.3)], ra=(0,), north=(-1.0, 0.6),
           extra=r'\draw[thick,fill=gray!20] (0,0) circle (0.28);\fill (0,0) circle (2pt);', olab=False)))

# SA11 難：由最大最小求兩力及加速度範圍
Q.append(sq(T, 3,
    r'兩個力作用於同一點。改變兩力之間的角度時，合力的最大值為 21 N，最小值為 3.0 N。',
    r'Two forces act at the same point. When the angle between them is varied, the maximum resultant is 21 N and the minimum is 3.0 N.',
    [P(2, 2, r'求兩個力的大小。', r'Find the magnitudes of the two forces.',
       r'$F_1+F_2=21$，$F_1-F_2=3.0$ \quad 1M\\$F_1=12$ N，$F_2=9.0$ N \quad 1A', r'$F_1+F_2=21$, $F_1-F_2=3.0$ \quad 1M\\$F_1=12$ N, $F_2=9.0$ N \quad 1A', '1M+1A'),
     P(2, 2, r'求兩力互相垂直時合力的大小。', r'Find the resultant when the two forces are perpendicular.',
       r'$\sqrt{12^2+9.0^2}$ \quad 1M\\$=15$ N \quad 1A', r'$\sqrt{12^2+9.0^2}$ \quad 1M\\$=15$ N \quad 1A', '1M+1A'),
     P(1, 2, r'合力可否是 2.0 N？解釋你的答案。', r'Can the resultant be 2.0 N? Explain your answer.',
       r'不可以，因為合力最小是 3.0 N（兩力反向時）。 \quad 1', r'No, because the minimum resultant is 3.0 N (when the forces are opposite). \quad 1', '1'),
     P(2, 2, r'這兩個力是作用在一個 3.0 kg 物體上僅有的水平力，物體放在光滑水平面上。求物體的加速度的可能範圍。', r'The two forces are the only horizontal forces on a 3.0 kg object on a smooth horizontal surface. Find the possible range of the acceleration of the object.',
       r'$a=\dfrac{F}{m}$：$\dfrac{3.0}{3.0}=1.0$ %s 至 $\dfrac{21}{3.0}=7.0$ %s \quad 1M+1A' % (MS2, MS2), r'$a=\dfrac{F}{m}$: from $\dfrac{3.0}{3.0}=1.0$ %s to $\dfrac{21}{3.0}=7.0$ %s \quad 1M+1A' % (MS2, MS2), '1M+1A')]))

# SA12 中：兩條垂直繩拖箱子 + 摩擦
a12 = deg(math.atan(120 / 160))
Q.append(sq(T, 2,
    r'兩名工人用兩條水平繩拖一個 50 kg 的木箱沿水平地面前進，兩條繩互相垂直，張力分別為 160 N 和 120 N，如下圖（俯視圖）所示。木箱受到 150 N 的摩擦力，方向與兩個拉力的合力相反。',
    r'Two workers drag a 50 kg crate along a horizontal floor with two horizontal ropes, which are perpendicular to each other with tensions 160 N and 120 N, as shown in the top view below. The friction on the crate is 150 N, opposite to the resultant of the two pulls.',
    [P(2, 2, r'求兩個拉力的合力的大小。', r'Find the magnitude of the resultant of the two pulls.',
       r'$\sqrt{160^2+120^2}$ \quad 1M\\$=200$ N \quad 1A', r'$\sqrt{160^2+120^2}$ \quad 1M\\$=200$ N \quad 1A', '1M+1A'),
     P(1, 1, r'求合力與 160 N 的繩所成的角。', r'Find the angle between the resultant and the 160 N rope.',
       r'$\tan\theta=\dfrac{120}{160}$，$\theta=%s$ \quad 1A' % A(a12)[1:-1], r'$\tan\theta=\dfrac{120}{160}$, $\theta=%s$ \quad 1A' % A(a12)[1:-1], '1A'),
     P(2, 2, r'求木箱的加速度。', r'Find the acceleration of the crate.',
       r'$a=\dfrac{200-150}{50}$ \quad 1M\\$=1.0$ %s \quad 1A' % MS2, r'$a=\dfrac{200-150}{50}$ \quad 1M\\$=1.0$ %s \quad 1A' % MS2, '1M+1A')],
    **figs(top_fig, [(45, '160 N', None), (-45, '120 N', None)], shape='box', head=False, ra=-45, mlab='50 kg')))

# SA13 中：方格三個力，求平衡力
r13 = hyp(2, 1)
a13 = deg(math.atan(1 / 2))
Q.append(sq(T, 2,
    r'三個力 $F_1$、$F_2$ 和 $F_3$ 作用於 O 點，畫在方格上，如下圖所示。',
    r'Three forces $F_1$, $F_2$ and $F_3$ acting at point O are drawn on a square grid as shown below.',
    [P(2, 2, r'求三個力的合力的水平分量及豎直分量。', r'Find the horizontal and vertical components of the resultant of the three forces.',
       r'水平：$3-2+1=2$ 格 $=2$ N（向右） \quad 1A\\豎直：$1+2-4=-1$ 格 $=1$ N（向下） \quad 1A', r'Horizontal: $3-2+1=2$ squares $=2$ N (to the right) \quad 1A\\Vertical: $1+2-4=-1$ square $=1$ N (downwards) \quad 1A', '1A+1A'),
     P(1, 1, r'求合力的大小。', r'Find the magnitude of the resultant.',
       r'$\sqrt{2^2+1^2}=%s$ N \quad 1A' % sf(r13), r'$\sqrt{2^2+1^2}=%s$ N \quad 1A' % sf(r13), '1A'),
     P(2, 2, r'要使 O 點的合力為零，須再加一個力。求這個力的大小，並描述它的方向。', r'An extra force is needed to make the resultant at O zero. Find its magnitude and describe its direction.',
       r'大小 %s N \quad 1A\\方向與合力相反：指向左上方，與水平成 %s \quad 1A' % (sf(r13), A(a13)), r'Magnitude %s N \quad 1A\\Opposite to the resultant: towards the upper left, at %s above the horizontal \quad 1A' % (sf(r13), A(a13)), '1A+1A')],
    **figs(grid_fig, 8, 9, (3, 5), [(3, 5, 3, 1, '$F_1$', 'west'), (3, 5, -2, 2, '$F_2$', 'south east'), (3, 5, 1, -4, '$F_3$', 'west')], '1 N')))

# SA14 中：學生畫錯圖
r14 = 5 * hyp(5, 2)
a14 = deg(math.atan(2 / 5))
Q.append(sq(T, 2,
    r'一名學生要求兩個力 $F_1$（向東）和 $F_2$（向北）的合力。他把兩個力由 O 點畫在方格上，然後由 $F_1$ 的末端畫一個箭咀到 $F_2$ 的末端，標為「合力」，如下圖所示。',
    r'A student wants to find the resultant of two forces $F_1$ (due east) and $F_2$ (due north). He draws both forces from O on a square grid, and then draws an arrow from the head of $F_1$ to the head of $F_2$, labelled ‘resultant’, as shown below.',
    [P(2, 2, r'指出他的錯誤，並說明正確的畫法。', r'Point out his mistake and state the correct way to draw the resultant.',
       r'他畫的是連接兩個箭咀末端的線，不是合力。 \quad 1\\應完成平行四邊形，由 O 沿對角線畫出合力（或把 $F_2$ 接在 $F_1$ 的末端，由 O 畫到 $F_2$ 的末端）。 \quad 1',
       r'The line joining the two arrow heads is not the resultant. \quad 1\\He should complete the parallelogram and draw the diagonal from O (or join $F_2$ to the head of $F_1$ and draw from O to the head of $F_2$). \quad 1', '1+1'),
     P(2, 2, r'求正確的合力的大小及它與東方所成的角。', r'Find the magnitude of the correct resultant and its angle from due east.',
       r'$F_1=25$ N，$F_2=10$ N，$F=\sqrt{25^2+10^2}=%s$ N \quad 1A\\$\tan\theta=\dfrac{10}{25}$，$\theta=%s$（東偏北） \quad 1A' % (sf(r14), A(a14)[1:-1]),
       r'$F_1=25$ N, $F_2=10$ N, $F=\sqrt{25^2+10^2}=%s$ N \quad 1A\\$\tan\theta=\dfrac{10}{25}$, $\theta=%s$ (north of east) \quad 1A' % (sf(r14), A(a14)[1:-1]), '1A+1A'),
     P(1, 2, r'他畫的箭咀其實代表甚麼？', r'What does the arrow he drew actually represent?',
       r'$F_2-F_1$（即 $F_2$ 與 $-F_1$ 的合力）。 \quad 1', r'$F_2-F_1$ (the resultant of $F_2$ and $-F_1$). \quad 1', '1')],
    fig_zh=grid_fig('zh', 7, 4, (1, 1), [(1, 1, 5, 0, '$F_1$', 'south'), (1, 1, 0, 2, '$F_2$', 'east'), (6, 1, -5, 2, '「合力」', 'south west', 'dashed')], '5 N'),
    fig_en=grid_fig('en', 7, 4, (1, 1), [(1, 1, 5, 0, '$F_1$', 'south'), (1, 1, 0, 2, '$F_2$', 'east'), (6, 1, -5, 2, '‘resultant’', 'south west', 'dashed')], '5 N')))
for k in ('fig_zh', 'fig_en'):
    Q[-1][k] = Q[-1][k].replace(r'\node[anchor=south,fill=white,inner sep=1.5pt] at (3.600,0.600) {$F_1$}', r'\node[anchor=north,fill=white,inner sep=1.5pt] at (2.400,0.540) {$F_1$}').replace('(0.600,1.800) {$F_2$}', '(0.640,1.500) {$F_2$}')
    Q[-1][k] = Q[-1][k].replace(r'\node[anchor=south west,fill=white,inner sep=1.5pt] at (0.600,1.800)',
                                r'\node[anchor=south west,fill=white,inner sep=1.5pt] at (2.300,1.300)')

# SA15 易：汽車共線力
Q.append(sq(T, 1,
    r'一輛 1200 kg 的汽車在水平路上行駛。驅動力為 3000 N 向前，空氣阻力為 800 N，路面摩擦力為 400 N，兩者都向後。',
    r'A 1200 kg car travels on a horizontal road. The driving force is 3000 N forwards; the air resistance is 800 N and the friction from the road is 400 N, both backwards.',
    [P(2, 2, r'求汽車所受的合力。', r'Find the resultant force on the car.',
       r'$3000-800-400$ \quad 1M\\$=1800$ N，向前 \quad 1A', r'$3000-800-400$ \quad 1M\\$=1800$ N forwards \quad 1A', '1M+1A'),
     P(2, 2, r'求汽車的加速度。', r'Find the acceleration of the car.',
       r'$a=\dfrac{1800}{1200}$ \quad 1M\\$=1.5$ %s \quad 1A' % MS2, r'$a=\dfrac{1800}{1200}$ \quad 1M\\$=1.5$ %s \quad 1A' % MS2, '1M+1A'),
     P(1, 2, r'汽車加速時，空氣阻力隨速率增加而增加。若驅動力不變，合力會怎樣改變？', r'As the car speeds up, the air resistance increases with speed. If the driving force is unchanged, how does the resultant force change?',
       r'合力減少（直至為零，汽車以勻速行駛）。 \quad 1', r'The resultant decreases (until it becomes zero and the car moves at constant velocity). \quad 1', '1')]))

# SA16 難：船的推力與水流
a16 = deg(math.atan(1500 / 2000))
b16 = deg(math.asin(1500 / 2000))
r16b = math.sqrt(2000 ** 2 - 1500 ** 2)
Q.append(sq(T, 3,
    r'一艘小船的引擎產生 2000 N 向北的推力，水流對船施加 1500 N 向東的力，如下圖（俯視圖）所示。忽略其他水平力。',
    r'The engine of a small boat produces a thrust of 2000 N due north, and the water current exerts a force of 1500 N due east on the boat, as shown in the top view below. Ignore other horizontal forces.',
    [P(3, 3, r'求船所受的合力的大小及方向。', r'Find the magnitude and direction of the resultant force on the boat.',
       r'$F=\sqrt{2000^2+1500^2}$ \quad 1M\\$=2500$ N \quad 1A\\$\tan\theta=\dfrac{1500}{2000}$，方向為北偏東 %s \quad 1A' % A(a16), r'$F=\sqrt{2000^2+1500^2}$ \quad 1M\\$=2500$ N \quad 1A\\$\tan\theta=\dfrac{1500}{2000}$, direction %s east of north \quad 1A' % A(a16), '1M+1A+1A'),
     P(2, 3, r'船長想合力正好向北。引擎推力的大小仍為 2000 N，但可以改變方向；水流的力不變。推力應指向哪個方向？', r'The captain wants the resultant to be due north. The thrust is still 2000 N but its direction can be changed; the force from the current is unchanged. In which direction should the thrust point?',
       r'推力向西的分量要抵消水流的力：$2000\sin\phi=1500$ \quad 1M\\$\phi=%s$，即北偏西 %s \quad 1A' % (A(b16)[1:-1], A(b16)), r'The westward component of the thrust must cancel the current: $2000\sin\phi=1500$ \quad 1M\\$\phi=%s$, i.e. %s west of north \quad 1A' % (A(b16)[1:-1], A(b16)), '1M+1A'),
     P(2, 2, r'求 (b) 中的合力的大小。', r'Find the magnitude of the resultant in (b).',
       r'$2000\cos%s^\circ$ 或 $\sqrt{2000^2-1500^2}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(b16), sf(r16b)), r'$2000\cos%s^\circ$ or $\sqrt{2000^2-1500^2}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(b16), sf(r16b)), '1M+1A')],
    **figs(forces_fig, [(90, 2.4, '2000 N', 0.35), (0, 1.8, '1500 N', 0.75)], ra=(0,), north=(-1.4, 1.2),
           extra=r'\draw[thick,fill=gray!15] (-0.35,-0.9) -- (-0.35,0.35) -- (0,0.85) -- (0.35,0.35) -- (0.35,-0.9) -- cycle; \fill (0,0) circle (2pt);', olab=False)))


# SA17 中：R–θ 線圖
def rgraph(L):
    u = 0.75
    b = PIC + r'\draw[gray!45,step=%.2f] (0,0) grid (%.2f,%.2f);' % (u, 6 * u, 7 * u)
    b += r'\draw[thick,-{Stealth[length=2.2mm]}] (0,0) -- (%.2f,0) node[right] {$\theta$ / $^\circ$};' % (6 * u + 0.5)
    b += r'\draw[thick,-{Stealth[length=2.2mm]}] (0,0) -- (0,%.2f) node[above] {$R$ / N};' % (7 * u + 0.5)
    for i in range(7):
        b += r'\node[below,font=\footnotesize] at (%.2f,0) {%d};' % (i * u, 30 * i)
    for j in range(8):
        b += r'\node[left,font=\footnotesize] at (0,%.2f) {%d};' % (j * u, 2 * j)
    pts = []
    for k in range(0, 181, 5):
        Rk = math.sqrt(100 + 96 * math.cos(rad(k)))
        pts.append('(%.3f,%.3f)' % (k / 30 * u, Rk / 2 * u))
    b += r'\draw[very thick] ' + ' -- '.join(pts) + ';'
    return b + END


Q.append(sq(T, 2,
    r'兩個力 $F_1$ 和 $F_2$（$F_1>F_2$）作用於同一點。下圖顯示合力 $R$ 的大小怎樣隨兩力之間的角度 $\theta$ 改變。',
    r'Two forces $F_1$ and $F_2$ ($F_1>F_2$) act at the same point. The graph below shows how the magnitude of the resultant $R$ varies with the angle $\theta$ between them.',
    [P(2, 2, r'由線圖求 $F_1$ 和 $F_2$。', r'Using the graph, find $F_1$ and $F_2$.',
       r'$\theta=0^\circ$：$F_1+F_2=14$；$\theta=180^\circ$：$F_1-F_2=2$ \quad 1M\\$F_1=8.0$ N，$F_2=6.0$ N \quad 1A', r'$\theta=0^\circ$: $F_1+F_2=14$; $\theta=180^\circ$: $F_1-F_2=2$ \quad 1M\\$F_1=8.0$ N, $F_2=6.0$ N \quad 1A', '1M+1A'),
     P(2, 2, r'計算 $\theta=90^\circ$ 時 $R$ 的值，並以線圖核對。', r'Calculate $R$ when $\theta=90^\circ$, and check it with the graph.',
       r'$R=\sqrt{8.0^2+6.0^2}=10$ N \quad 1A\\線圖在 $\theta=90^\circ$ 時亦讀得 10 N。 \quad 1', r'$R=\sqrt{8.0^2+6.0^2}=10$ N \quad 1A\\The graph also gives 10 N at $\theta=90^\circ$. \quad 1', '1A+1'),
     P(1, 2, r'解釋為何 $R$ 隨 $\theta$ 增大而減小。', r'Explain why $R$ decreases as $\theta$ increases.',
       r'$\theta$ 越大，兩力互相抵消的部分越多（$F_2$ 與 $F_1$ 反向的分量越大）。 \quad 1', r'The larger $\theta$, the more the forces cancel each other (the component of $F_2$ opposite to $F_1$ gets larger). \quad 1', '1')],
    **figs(rgraph)))

# SA18 中：兩繩拉車
R18 = 2 * 500 * math.cos(rad(20))
Q.append(sq(T, 2,
    r'兩名學生各用一條水平繩以 500 N 的力拉一輛陷在泥中的汽車，兩條繩之間的角度為 $40^\circ$，並對稱地分佈在汽車前進方向的兩邊，如下圖（俯視圖）所示。',
    r'Two students each pull a car stuck in mud with a horizontal rope with a force of 500 N. The angle between the ropes is $40^\circ$, and they are symmetrical about the forward direction of the car, as shown in the top view below.',
    [P(2, 2, r'求兩個拉力的合力的大小。', r'Find the magnitude of the resultant of the two pulls.',
       r'$2\times500\cos20^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R18), r'$2\times500\cos20^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R18), '1M+1A'),
     P(1, 2, r'解釋為何合力小於 1000 N。', r'Explain why the resultant is less than 1000 N.',
       r'兩個力不同向，各有一個側向分量，這兩個分量互相抵消，對合力沒有貢獻。 \quad 1', r'The forces are not in the same direction; each has a sideways component, and these cancel and do not contribute to the resultant. \quad 1', '1'),
     P(1, 2, r'在不改變拉力大小的情況下，建議一個方法增大合力。', r'Suggest a way to increase the resultant without changing the magnitudes of the pulls.',
       r'減小兩條繩之間的角度（兩人站得靠近一點）。 \quad 1', r'Reduce the angle between the ropes (the two students stand closer together). \quad 1', '1')],
    **figs(top_fig, [(20, '500 N', r'$20^\circ$'), (-20, '500 N', r'$20^\circ$')], shape='box')))

# SA19 易：表 哪組可得 10 N
Q.append(sq(T, 1,
    r'下表列出四組作用於同一點的兩個力，兩力之間的角度可以改變。',
    r'The table below lists four pairs of forces acting at the same point. The angle between each pair can be changed.',
    [P(2, 3, r'寫出每一組合力的最大值和最小值。', r'Write down the maximum and minimum resultant for each pair.',
       r'P：8 N、2 N；Q：12 N、4 N；R：12 N、0；S：19 N、11 N \quad 2（全對 2 分，錯一組扣 1 分）', r'P: 8 N, 2 N; Q: 12 N, 4 N; R: 12 N, 0; S: 19 N, 11 N \quad 2 (all correct 2, one wrong 1)', '2'),
     P(2, 2, r'哪些組合的合力可以是 10 N？解釋你的答案。', r'Which pairs can give a resultant of 10 N? Explain your answer.',
       r'Q 和 R \quad 1A\\因為 10 N 只在 Q（4 N 至 12 N）和 R（0 至 12 N）的範圍之內。 \quad 1', r'Q and R \quad 1A\\Because 10 N lies only within the ranges of Q (4 N to 12 N) and R (0 to 12 N). \quad 1', '1A+1')],
    fig_zh=table('zh', [('組合', ['P', 'Q', 'R', 'S']), ('第一個力 / N', ['3', '4', '6', '15']), ('第二個力 / N', ['5', '8', '6', '4'])], cw=1.1, hw=2.8),
    fig_en=table('en', [('Pair', ['P', 'Q', 'R', 'S']), ('first force / N', ['3', '4', '6', '15']), ('second force / N', ['5', '8', '6', '4'])], cw=1.1, hw=3.0)))

# SA20 中：F 與 2F
F20 = 45 / math.sqrt(5)
a20 = deg(math.atan(2))
Q.append(sq(T, 2,
    r'一個力 $F$ 向東，另一個力 $2F$ 向北，作用於同一點。兩力的合力為 45 N。',
    r'A force $F$ acts due east and another force $2F$ acts due north at the same point. Their resultant is 45 N.',
    [P(2, 2, r'求 $F$。', r'Find $F$.', r'$\sqrt{F^2+(2F)^2}=\sqrt{5}F=45$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F20), r'$\sqrt{F^2+(2F)^2}=\sqrt{5}F=45$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F20), '1M+1A'),
     P(1, 1, r'求合力與東方所成的角。', r'Find the angle between the resultant and due east.',
       r'$\tan\theta=\dfrac{2F}{F}=2$，$\theta=%s$（東偏北） \quad 1A' % A(a20)[1:-1], r'$\tan\theta=\dfrac{2F}{F}=2$, $\theta=%s$ (north of east) \quad 1A' % A(a20)[1:-1], '1A'),
     P(2, 2, r'若 $2F$ 的方向改為向南（大小不變），寫出新合力的大小和方向。', r'If the direction of $2F$ is changed to due south (magnitude unchanged), write down the magnitude and direction of the new resultant.',
       r'45 N \quad 1A\\東偏南 %s \quad 1A' % A(a20), r'45 N \quad 1A\\%s south of east \quad 1A' % A(a20), '1A+1A')]))

# =====================================================================
# SQ：力的分解（10 題）
# =====================================================================
T = 'resolve'
# SR1 易：玩具車
h, v = 35 * math.cos(rad(40)), 35 * math.sin(rad(40))
Rn = 6.0 * g - v
Q.append(sq(T, 1,
    r'一名小童用一條繩拉一輛 6.0 kg 的玩具車，拉力為 35 N，繩與水平成 $40^\circ$，如下圖所示。（$g=9.81$ %s）' % MS2,
    r'A child pulls a 6.0 kg toy wagon with a rope. The pull is 35 N and the rope makes $40^\circ$ with the horizontal, as shown below. ($g=9.81$ %s)' % MS2,
    [P(1, 1, r'求拉力的水平分量。', r'Find the horizontal component of the pull.', r'$35\cos40^\circ=%s$ N \quad 1A' % sf(h), r'$35\cos40^\circ=%s$ N \quad 1A' % sf(h), '1A'),
     P(1, 1, r'求拉力的豎直分量。', r'Find the vertical component of the pull.', r'$35\sin40^\circ=%s$ N \quad 1A' % sf(v), r'$35\sin40^\circ=%s$ N \quad 1A' % sf(v), '1A'),
     P(2, 2, r'求地面施於玩具車的法向力。', r'Find the normal force from the ground on the wagon.',
       r'$R=mg-35\sin40^\circ=6.0(9.81)-%s$ \quad 1M\\$=%s$ N \quad 1A' % (sf(v), sf(Rn)), r'$R=mg-35\sin40^\circ=6.0(9.81)-%s$ \quad 1M\\$=%s$ N \quad 1A' % (sf(v), sf(Rn)), '1M+1A')],
    **figs(pull_fig, 40, '35 N', mlab='6.0 kg')))

# SR2 中：斜推手推車
fwd = 90 * math.cos(rad(25))
dn = 90 * math.sin(rad(25))
a2_ = (fwd - 50) / 20
R2_ = 20 * g + dn
Q.append(sq(T, 2,
    r'一名學生沿把手方向以 90 N 的力推一部 20 kg 的手推車，力與水平成 $25^\circ$ 斜向下，如下圖所示。手推車受到 50 N 的阻力。（$g=9.81$ %s）' % MS2,
    r'A student pushes a 20 kg trolley along its handle with a force of 90 N directed $25^\circ$ below the horizontal, as shown below. The resistance on the trolley is 50 N. ($g=9.81$ %s)' % MS2,
    [P(1, 1, r'求推力的水平分量。', r'Find the horizontal component of the push.', r'$90\cos25^\circ=%s$ N \quad 1A' % sf(fwd), r'$90\cos25^\circ=%s$ N \quad 1A' % sf(fwd), '1A'),
     P(2, 2, r'求手推車的加速度。', r'Find the acceleration of the trolley.',
       r'$a=\dfrac{%s-50}{20}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(fwd), sf(a2_), MS2), r'$a=\dfrac{%s-50}{20}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(fwd), sf(a2_), MS2), '1M+1A'),
     P(2, 2, r'求地面施於手推車的法向力。', r'Find the normal force from the ground on the trolley.',
       r'$R=20(9.81)+90\sin25^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R2_), r'$R=20(9.81)+90\sin25^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R2_), '1M+1A'),
     P(1, 2, r'推力大小不變，若把手與水平所成的角減小，手推車的加速度會怎樣？解釋你的答案（假設阻力不變）。', r'With the same magnitude of push, how would the acceleration change if the angle between the handle and the horizontal were smaller? Explain (assume the resistance is unchanged).',
       r'加速度增大，因為推力的水平分量 $90\cos\theta$ 隨 $\theta$ 減小而增大。 \quad 1', r'The acceleration increases, because the horizontal component $90\cos\theta$ increases as $\theta$ decreases. \quad 1', '1')],
    **figs(pull_fig, 25, '90 N', push=True, mlab='20 kg')))

# SR3 易：方格（每格 4 N）
a3_ = deg(math.atan(4 / 3))
Q.append(sq(T, 1,
    r'一個力 $F$ 作用於 O 點，畫在方格上，如下圖所示。',
    r'A force $F$ acting at point O is drawn on a square grid as shown below.',
    [P(2, 2, r'寫出 $F$ 的水平分量及豎直分量的大小和方向。', r'Write down the magnitudes and directions of the horizontal and vertical components of $F$.',
       r'水平分量 $3\times4=12$ N，向右 \quad 1A\\豎直分量 $4\times4=16$ N，向下 \quad 1A', r'Horizontal component $3\times4=12$ N, to the right \quad 1A\\Vertical component $4\times4=16$ N, downwards \quad 1A', '1A+1A'),
     P(1, 1, r'求 $F$ 的大小。', r'Find the magnitude of $F$.', r'$\sqrt{12^2+16^2}=20$ N \quad 1A', r'$\sqrt{12^2+16^2}=20$ N \quad 1A', '1A'),
     P(1, 1, r'求 $F$ 與水平所成的角。', r'Find the angle between $F$ and the horizontal.',
       r'$\tan\theta=\dfrac{16}{12}$，$\theta=%s$（在水平之下） \quad 1A' % A(a3_)[1:-1], r'$\tan\theta=\dfrac{16}{12}$, $\theta=%s$ (below the horizontal) \quad 1A' % A(a3_)[1:-1], '1A')],
    **figs(grid_fig, 5, 6, (1, 5), [(1, 5, 3, -4, '$F$', 'west')], '4 N')))

# SR4 中：滑水
hz, vt = 600 * math.cos(rad(15)), 600 * math.sin(rad(15))


def ski_fig(L):
    b = PIC
    b += r'\draw[thick,decorate] (0,0) -- (6.2,0);'
    for i in range(9):
        b += r'\draw[gray] (%.2f,-0.12) .. controls (%.2f,-0.02) .. (%.2f,-0.12);' % (0.2 + 0.7 * i, 0.55 + 0.7 * i, 0.9 + 0.7 * i)
    b += r'\draw[thick,fill=gray!20] (0.7,0) rectangle (2.0,1.3); \node[font=\footnotesize] at (1.35,0.65) {%s};' % ('滑水者' if L == 'zh' else 'skier')
    ax, ay = 2.0, 0.9
    ex, ey = pol(15, 2.6, ax, ay)
    b += arrow(ax, ay, ex, ey)
    b += r'\draw[dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (ax, ay, ax + 2.2, ay)
    b += arc(ax, ay, 0, 15, 1.5, r'$15^\circ$', 1.95)
    b += r'\node[right] at (%.2f,%.2f) {600 N};' % (ex, ey)
    b += r'\node[below right,font=\footnotesize] at (3.6,-0.15) {%s};' % LAB[L]['water']
    return b + END


Q.append(sq(T, 2,
    r'一艘快艇用拖繩拉一名滑水者在水面上以勻速前進。拖繩的張力為 600 N，與水平成 $15^\circ$ 斜向上，如下圖所示。',
    r'A speedboat tows a water-skier across the water surface at constant velocity. The tension in the tow rope is 600 N, at $15^\circ$ above the horizontal, as shown below.',
    [P(1, 1, r'求張力的水平分量。', r'Find the horizontal component of the tension.', r'$600\cos15^\circ=%s$ N \quad 1A' % sf(hz), r'$600\cos15^\circ=%s$ N \quad 1A' % sf(hz), '1A'),
     P(1, 1, r'求張力的豎直分量。', r'Find the vertical component of the tension.', r'$600\sin15^\circ=%s$ N \quad 1A' % sf(vt), r'$600\sin15^\circ=%s$ N \quad 1A' % sf(vt), '1A'),
     P(2, 2, r'求水對滑水者的水平阻力，並解釋你的答案。', r'Find the horizontal resistance from the water on the skier, and explain your answer.',
       r'滑水者以勻速前進，水平方向的合力為零。 \quad 1\\水平阻力 $=%s$ N（向後） \quad 1A' % sf(hz), r'The skier moves at constant velocity, so the net horizontal force is zero. \quad 1\\Horizontal resistance $=%s$ N (backwards) \quad 1A' % sf(hz), '1+1A')],
    **figs(ski_fig)))

# SR5 中：表 a 與 θ
th5 = [0, 30, 45, 60]
a5 = [2.0 * math.cos(rad(t)) / 0.80 for t in th5]
a75 = 2.0 * math.cos(rad(75)) / 0.80
Q.append(sq(T, 2,
    r'一輛 0.80 kg 的小車放在光滑水平路軌上，一名學生用一個 2.0 N 的恆力拉它，力與路軌成 $\theta$（斜向上，小車不會離開路軌）。下表是不同 $\theta$ 時量得的加速度 $a$。',
    r'A 0.80 kg trolley is on a smooth horizontal track. A student pulls it with a constant force of 2.0 N at an angle $\theta$ above the track (the trolley stays on the track). The table shows the acceleration $a$ measured for different $\theta$.',
    [P(2, 2, r'求 $\theta=30^\circ$ 和 $\theta=60^\circ$ 時拉力沿路軌的分量。', r'Find the component of the pull along the track for $\theta=30^\circ$ and $\theta=60^\circ$.',
       r'$2.0\cos30^\circ=%s$ N \quad 1A\\$2.0\cos60^\circ=1.00$ N \quad 1A' % sf(2 * math.cos(rad(30))), r'$2.0\cos30^\circ=%s$ N \quad 1A\\$2.0\cos60^\circ=1.00$ N \quad 1A' % sf(2 * math.cos(rad(30))), '1A+1A'),
     P(2, 3, r'用表中數據說明 $a$ 與 $\cos\theta$ 成正比。', r'Use the data in the table to show that $a$ is directly proportional to $\cos\theta$.',
       r'計算 $\dfrac{a}{\cos\theta}$：各數值都約為 2.50 \quad 1M\\比值不變，所以 $a\propto\cos\theta$ \quad 1', r'Calculate $\dfrac{a}{\cos\theta}$: every value is about 2.50 \quad 1M\\The ratio is constant, so $a\propto\cos\theta$ \quad 1', '1M+1'),
     P(1, 1, r'預測 $\theta=75^\circ$ 時的加速度。', r'Predict the acceleration when $\theta=75^\circ$.',
       r'$2.50\cos75^\circ=%s$ %s \quad 1A' % (sf(a75), MS2), r'$2.50\cos75^\circ=%s$ %s \quad 1A' % (sf(a75), MS2), '1A'),
     P(1, 2, r'解釋為何拉力的豎直分量不影響小車的加速度。', r'Explain why the vertical component of the pull does not affect the acceleration of the trolley.',
       r'豎直分量垂直於運動方向（被重量及法向力平衡），沿路軌方向沒有分量。 \quad 1', r'The vertical component is perpendicular to the motion (balanced with the weight and the normal force) and has no component along the track. \quad 1', '1')],
    fig_zh=table('zh', [(r'$\theta$', [r'$0^\circ$', r'$30^\circ$', r'$45^\circ$', r'$60^\circ$']), (r'$a$ / %s' % MS2, [sf(x) for x in a5])], cw=1.3, hw=2.0),
    fig_en=table('en', [(r'$\theta$', [r'$0^\circ$', r'$30^\circ$', r'$45^\circ$', r'$60^\circ$']), (r'$a$ / %s' % MS2, [sf(x) for x in a5])], cw=1.3, hw=2.0)))

# SR6 中：帆船
fw6, sd6 = 1200 * math.cos(rad(60)), 1200 * math.sin(rad(60))
a6 = (fw6 - 450) / 400
Q.append(sq(T, 2,
    r'風施於一艘 400 kg 帆船的帆上的力為 1200 N，方向與船的前進方向成 $60^\circ$，如下圖（俯視圖）所示。',
    r'The wind exerts a force of 1200 N on the sail of a 400 kg sailing boat, at $60^\circ$ to the direction of motion of the boat, as shown in the top view below.',
    [P(1, 1, r'求這個力沿前進方向的分量。', r'Find the component of this force along the direction of motion.', r'$1200\cos60^\circ=600$ N \quad 1A', r'$1200\cos60^\circ=600$ N \quad 1A', '1A'),
     P(1, 1, r'求這個力垂直於前進方向的分量。', r'Find the component of this force perpendicular to the direction of motion.', r'$1200\sin60^\circ=%s$ N \quad 1A' % sf(sd6), r'$1200\sin60^\circ=%s$ N \quad 1A' % sf(sd6), '1A'),
     P(1, 2, r'帆船底部有一塊龍骨。解釋龍骨如何令帆船不會向側面加速。', r'The boat has a keel under it. Explain how the keel stops the boat from accelerating sideways.',
       r'水對龍骨施加側向的力，與風力的側向分量大小相等、方向相反，側向合力為零。 \quad 1', r'The water exerts a sideways force on the keel, equal and opposite to the sideways component of the wind force, so the net sideways force is zero. \quad 1', '1'),
     P(2, 2, r'水對帆船的阻力為 450 N，與前進方向相反。求帆船的加速度。', r'The water resistance on the boat is 450 N, opposite to the direction of motion. Find the acceleration of the boat.',
       r'$a=\dfrac{600-450}{400}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a6), MS2), r'$a=\dfrac{600-450}{400}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a6), MS2), '1M+1A')],
    **figs(top_fig, [(60, '1200 N', r'$60^\circ$')], mlab='400 kg')))

# SR7 難：拖拉機拖木材
m7, f7, a7_ = 300, 1200, 0.40
T7 = (f7 + m7 * a7_) / math.cos(rad(25))
R7 = m7 * g - T7 * math.sin(rad(25))
Q.append(sq(T, 3,
    r'一部拖拉機用一條鐵鏈拖一根 300 kg 的木材沿水平地面前進，鐵鏈與水平成 $25^\circ$，如下圖所示。木材受到 1200 N 的摩擦力，加速度為 0.40 %s。（$g=9.81$ %s）' % (MS2, MS2),
    r'A tractor drags a 300 kg log along horizontal ground with a chain at $25^\circ$ to the horizontal, as shown below. The friction on the log is 1200 N and its acceleration is 0.40 %s. ($g=9.81$ %s)' % (MS2, MS2),
    [P(1, 1, r'求木材所受的合力。', r'Find the resultant force on the log.', r'$F=ma=300\times0.40=120$ N \quad 1A', r'$F=ma=300\times0.40=120$ N \quad 1A', '1A'),
     P(2, 3, r'求鐵鏈的張力。', r'Find the tension in the chain.',
       r'$T\cos25^\circ-1200=120$ \quad 1M\\$T=%s$ N \quad 1A' % sf(T7), r'$T\cos25^\circ-1200=120$ \quad 1M\\$T=%s$ N \quad 1A' % sf(T7), '1M+1A'),
     P(2, 2, r'求地面施於木材的法向力。', r'Find the normal force from the ground on the log.',
       r'$R=300(9.81)-%s\sin25^\circ$ \quad 1M\\$=%s$ N \quad 1A' % (sf(T7), sf(R7)), r'$R=300(9.81)-%s\sin25^\circ$ \quad 1M\\$=%s$ N \quad 1A' % (sf(T7), sf(R7)), '1M+1A')],
    **figs(pull_fig, 25, '$T$', mlab='300 kg')))

# SR8 易
h8, v8 = 40 * math.cos(rad(30)), 40 * math.sin(rad(30))
Q.append(sq(T, 1,
    r'一個 40 N 的力作用於 O 點，與水平成 $30^\circ$，如下圖所示。',
    r'A 40 N force acts at point O at $30^\circ$ to the horizontal, as shown below.',
    [P(1, 1, r'求這個力的水平分量。', r'Find the horizontal component of the force.', r'$40\cos30^\circ=%s$ N \quad 1A' % sf(h8), r'$40\cos30^\circ=%s$ N \quad 1A' % sf(h8), '1A'),
     P(1, 1, r'求這個力的豎直分量。', r'Find the vertical component of the force.', r'$40\sin30^\circ=20.0$ N \quad 1A', r'$40\sin30^\circ=20.0$ N \quad 1A', '1A'),
     P(1, 2, r'以計算說明 (a) 和 (b) 的兩個分量合起來的效果與原來的力相同。', r'Show by calculation that the two components in (a) and (b) together have the same effect as the original force.',
       r'$\sqrt{%s^2+20.0^2}=40$ N，大小與原來的力相同（方向亦相同）。 \quad 1' % sf(h8), r'$\sqrt{%s^2+20.0^2}=40$ N, the same magnitude as the original force (and the same direction). \quad 1' % sf(h8), '1')],
    **figs(forces_fig, [(30, 2.8, '40 N', 0.55)], dashed=[(0, 3.0), (90, 1.7)], arcs=[(0, 30, 1.0, r'$30^\circ$')])))

# SR9 難：兩隻狗拉雪橇
T9 = 100 * math.sin(rad(30)) / math.sin(rad(45))
F9 = 100 * math.cos(rad(30)) + T9 * math.cos(rad(45))
a9_ = (F9 - 60) / 25
Q.append(sq(T, 3,
    r'兩隻狗用水平繩拉一架 25 kg 的雪橇。繩 A 的張力為 100 N，在前進方向左邊 $30^\circ$；繩 B 的張力為 $T$，在前進方向右邊 $45^\circ$，如下圖（俯視圖）所示。雪橇沿前進方向直線移動。',
    r'Two dogs pull a 25 kg sledge with horizontal ropes. Rope A has tension 100 N at $30^\circ$ to the left of the direction of motion; rope B has tension $T$ at $45^\circ$ to the right, as shown in the top view below. The sledge moves in a straight line along the direction of motion.',
    [P(2, 2, r'雪橇沒有側向加速。求 $T$。', r'The sledge has no sideways acceleration. Find $T$.',
       r'$T\sin45^\circ=100\sin30^\circ$ \quad 1M\\$T=%s$ N \quad 1A' % sf(T9), r'$T\sin45^\circ=100\sin30^\circ$ \quad 1M\\$T=%s$ N \quad 1A' % sf(T9), '1M+1A'),
     P(2, 2, r'求兩個拉力的合力。', r'Find the resultant of the two pulls.',
       r'$100\cos30^\circ+%s\cos45^\circ$ \quad 1M\\$=%s$ N（沿前進方向） \quad 1A' % (sf(T9), sf(F9)), r'$100\cos30^\circ+%s\cos45^\circ$ \quad 1M\\$=%s$ N (along the direction of motion) \quad 1A' % (sf(T9), sf(F9)), '1M+1A'),
     P(2, 2, r'雪橇受到 60 N 的摩擦力。求雪橇的加速度。', r'The friction on the sledge is 60 N. Find the acceleration of the sledge.',
       r'$a=\dfrac{%s-60}{25}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(F9), sf(a9_), MS2), r'$a=\dfrac{%s-60}{25}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(F9), sf(a9_), MS2), '1M+1A')],
    **figs(top_fig, [(30, '100 N', r'$30^\circ$'), (-45, '$T$', r'$45^\circ$')], shape='box', mlab='25 kg')))

# SR10 中：由分量求張力，再改角度
T10n = 32 / math.cos(rad(20))
V10n = 32 * math.tan(rad(20))
Q.append(sq(T, 2,
    r'一條繩斜向上拉一個箱子，張力的水平分量為 32 N，豎直分量為 24 N。',
    r'A rope pulls a box upwards at an angle. The horizontal component of the tension is 32 N and the vertical component is 24 N.',
    [P(1, 1, r'求繩的張力。', r'Find the tension in the rope.', r'$\sqrt{32^2+24^2}=40$ N \quad 1A', r'$\sqrt{32^2+24^2}=40$ N \quad 1A', '1A'),
     P(1, 1, r'求繩與水平所成的角。', r'Find the angle between the rope and the horizontal.',
       r'$\tan\theta=\dfrac{24}{32}$，$\theta=%s$ \quad 1A' % A(deg(math.atan(0.75)))[1:-1], r'$\tan\theta=\dfrac{24}{32}$, $\theta=%s$ \quad 1A' % A(deg(math.atan(0.75)))[1:-1], '1A'),
     P(2, 2, r'把繩與水平所成的角改為 $20^\circ$，但保持水平分量為 32 N。求新的張力及新的豎直分量。', r'The angle between the rope and the horizontal is changed to $20^\circ$, keeping the horizontal component at 32 N. Find the new tension and the new vertical component.',
       r'$T=\dfrac{32}{\cos20^\circ}=%s$ N \quad 1A\\豎直分量 $=%s\sin20^\circ=%s$ N \quad 1A' % (sf(T10n), sf(T10n), sf(V10n)), r'$T=\dfrac{32}{\cos20^\circ}=%s$ N \quad 1A\\Vertical component $=%s\sin20^\circ=%s$ N \quad 1A' % (sf(T10n), sf(T10n), sf(V10n)), '1A+1A')]))

# =====================================================================
# S：力的合成（13 題）
# =====================================================================
T = 'add'
a = deg(math.atan(1.5 / 2.0))
Q.append(s(T, 1, 3, 3,
    r'一個 2.0 N 的力向東，另一個 1.5 N 的力向北，作用於同一點。求合力的大小及它與東方所成的角。',
    r'A 2.0 N force due east and a 1.5 N force due north act at the same point. Find the magnitude of the resultant and its angle from due east.',
    r'$F=\sqrt{2.0^2+1.5^2}$ \quad 1M\\$=2.5$ N \quad 1A\\$\tan\theta=\dfrac{1.5}{2.0}$，$\theta=%s$（東偏北） \quad 1A' % A(a)[1:-1],
    r'$F=\sqrt{2.0^2+1.5^2}$ \quad 1M\\$=2.5$ N \quad 1A\\$\tan\theta=\dfrac{1.5}{2.0}$, $\theta=%s$ (north of east) \quad 1A' % A(a)[1:-1]))

Q.append(s(T, 1, 2, 2,
    r'兩個力分別為 45 N 和 28 N，作用於同一點，兩力之間的角度可以改變。求合力的最大值和最小值。',
    r'Two forces of 45 N and 28 N act at the same point, and the angle between them can be changed. Find the maximum and minimum values of the resultant.',
    r'最大 $=45+28=73$ N \quad 1A\\最小 $=45-28=17$ N \quad 1A', r'Maximum $=45+28=73$ N \quad 1A\\Minimum $=45-28=17$ N \quad 1A'))

Q.append(s(T, 1, 2, 2,
    r'兩個 80 N 的力作用於同一點，兩力互相垂直。求合力的大小。',
    r'Two 80 N forces act at the same point and are perpendicular to each other. Find the magnitude of the resultant.',
    r'$F=\sqrt{80^2+80^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(80 * math.sqrt(2)), r'$F=\sqrt{80^2+80^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(80 * math.sqrt(2))))

Q.append(s(T, 1, 2, 2,
    r'一名學生用比例尺 1 cm : 25 N 作圖求兩個力的合力，量得代表合力的線長 7.3 cm。求合力的大小。若他改用比例尺 1 cm : 50 N，代表合力的線應長多少？',
    r'A student uses a scale of 1 cm : 25 N to find the resultant of two forces by drawing. The line representing the resultant is 7.3 cm long. Find the magnitude of the resultant. If he uses a scale of 1 cm : 50 N instead, how long should the line be?',
    r'$7.3\times25=%s$ N \quad 1A\\$\dfrac{%s}{50}=%s$ cm \quad 1A' % (sf(7.3 * 25), sf(7.3 * 25), sf(7.3 * 25 / 50, 2)),
    r'$7.3\times25=%s$ N \quad 1A\\$\dfrac{%s}{50}=%s$ cm \quad 1A' % (sf(7.3 * 25), sf(7.3 * 25), sf(7.3 * 25 / 50, 2))))

Q.append(s(T, 2, 2, 2,
    r'兩個互相垂直的力作用於同一點，合力為 41 N，其中一個力為 9.0 N。求另一個力。',
    r'Two perpendicular forces act at the same point. Their resultant is 41 N and one of the forces is 9.0 N. Find the other force.',
    r'$F=\sqrt{41^2-9.0^2}$ \quad 1M\\$=40$ N \quad 1A', r'$F=\sqrt{41^2-9.0^2}$ \quad 1M\\$=40$ N \quad 1A'))

R = 2 * 150 * math.cos(rad(25))
Q.append(s(T, 2, 2, 3,
    r'兩條水平繩各以 150 N 的力拉一個箱子，兩條繩之間的角度為 $50^\circ$。求兩個拉力的合力的大小。',
    r'Two horizontal ropes each pull a box with a force of 150 N. The angle between the ropes is $50^\circ$. Find the magnitude of the resultant of the two pulls.',
    r'每條繩與角平分線成 $25^\circ$，合力 $=2\times150\cos25^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R),
    r'Each rope makes $25^\circ$ with the bisector; resultant $=2\times150\cos25^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R)))

Q.append(s(T, 2, 3, 3,
    r'一個 5.0 kg 的木塊放在光滑水平面上，受三個水平力：14 N 向右、6.0 N 向左和 3.0 N 向左。求木塊的加速度的大小及方向。',
    r'A 5.0 kg block on a smooth horizontal surface is acted on by three horizontal forces: 14 N to the right, 6.0 N to the left and 3.0 N to the left. Find the magnitude and direction of the acceleration of the block.',
    r'合力 $=14-6.0-3.0=5.0$ N，向右 \quad 1M\\$a=\dfrac{5.0}{5.0}$ \quad 1M\\$=1.0$ %s，向右 \quad 1A' % MS2,
    r'Resultant $=14-6.0-3.0=5.0$ N to the right \quad 1M\\$a=\dfrac{5.0}{5.0}$ \quad 1M\\$=1.0$ %s to the right \quad 1A' % MS2))

Q.append(s(T, 2, 2, 3,
    r'一個 0.80 kg 的冰球在光滑冰面上，同時受兩個互相垂直的水平力：0.60 N 和 0.80 N。求冰球的加速度的大小。',
    r'A 0.80 kg puck on smooth ice is acted on by two perpendicular horizontal forces, 0.60 N and 0.80 N, at the same time. Find the magnitude of the acceleration of the puck.',
    r'合力 $=\sqrt{0.60^2+0.80^2}=1.0$ N \quad 1M\\$a=\dfrac{1.0}{0.80}=1.25$ %s \quad 1A' % MS2,
    r'Resultant $=\sqrt{0.60^2+0.80^2}=1.0$ N \quad 1M\\$a=\dfrac{1.0}{0.80}=1.25$ %s \quad 1A' % MS2))

x9, y9 = 20 + 15 * math.cos(rad(60)), 15 * math.sin(rad(60))
R9s = hyp(x9, y9)
Q.append(s(T, 2, 3, 4,
    r'一個 20 N 的力向東，另一個 15 N 的力指向東偏北 $60^\circ$，作用於同一點。用分量法求合力的大小。',
    r'A 20 N force due east and a 15 N force directed $60^\circ$ north of east act at the same point. Use components to find the magnitude of the resultant.',
    r'向東：$20+15\cos60^\circ=%s$ N \quad 1M\\向北：$15\sin60^\circ=%s$ N \quad 1M\\$F=\sqrt{%s^2+%s^2}=%s$ N \quad 1A' % (sf(x9), sf(y9), sf(x9), sf(y9), sf(R9s)),
    r'East: $20+15\cos60^\circ=%s$ N \quad 1M\\North: $15\sin60^\circ=%s$ N \quad 1M\\$F=\sqrt{%s^2+%s^2}=%s$ N \quad 1A' % (sf(x9), sf(y9), sf(x9), sf(y9), sf(R9s))))

ang10 = 180 - deg(math.acos(5 / 13))
Q.append(s(T, 3, 3, 4,
    r'兩個力 $F_1=5.0$ N 和 $F_2=13$ N 作用於同一點，它們的合力與 $F_1$ 互相垂直。求合力的大小及 $F_1$ 和 $F_2$ 之間的角度。',
    r'Two forces $F_1=5.0$ N and $F_2=13$ N act at the same point, and their resultant is perpendicular to $F_1$. Find the magnitude of the resultant and the angle between $F_1$ and $F_2$.',
    r'首尾相接，$F_2$ 為斜邊：$R=\sqrt{13^2-5.0^2}=12$ N \quad 1M+1A\\$F_2$ 沿 $F_1$ 的分量要抵消 $F_1$：$\cos\phi=-\dfrac{5.0}{13}$，夾角 $\phi=%s$ \quad 1A' % A(ang10)[1:-1],
    r'Tip to tail, $F_2$ is the hypotenuse: $R=\sqrt{13^2-5.0^2}=12$ N \quad 1M+1A\\The component of $F_2$ along $F_1$ must cancel $F_1$: $\cos\phi=-\dfrac{5.0}{13}$, angle $\phi=%s$ \quad 1A' % A(ang10)[1:-1]))

F11 = 19 / math.sqrt(10)
Q.append(s(T, 2, 2, 3,
    r'兩個互相垂直的力 $F$ 和 $3F$ 作用於同一點，合力為 19 N。求 $F$。',
    r'Two perpendicular forces $F$ and $3F$ act at the same point. Their resultant is 19 N. Find $F$.',
    r'$\sqrt{F^2+(3F)^2}=\sqrt{10}F=19$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F11),
    r'$\sqrt{F^2+(3F)^2}=\sqrt{10}F=19$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F11)))

Q.append(s(T, 2, 2, 3,
    r'兩個力作用於同一點。改變兩力之間的角度，合力在 3.0 N 至 11 N 之間變化。求兩個力的大小。',
    r'Two forces act at the same point. As the angle between them is varied, the resultant varies between 3.0 N and 11 N. Find the magnitudes of the two forces.',
    r'$F_1+F_2=11$，$F_1-F_2=3.0$ \quad 1M\\$F_1=7.0$ N，$F_2=4.0$ N \quad 1A', r'$F_1+F_2=11$, $F_1-F_2=3.0$ \quad 1M\\$F_1=7.0$ N, $F_2=4.0$ N \quad 1A'))

x13 = 8 - 10 * math.cos(rad(45))
y13 = 6 - 10 * math.sin(rad(45))
R13 = hyp(x13, y13)
Q.append(s(T, 3, 3, 4,
    r'三個力作用於同一點：6.0 N 向北、8.0 N 向東和 10 N 指向西南方。求三個力的合力的大小。',
    r'Three forces act at the same point: 6.0 N due north, 8.0 N due east and 10 N towards the south-west. Find the magnitude of the resultant of the three forces.',
    r'向東：$8.0-10\cos45^\circ=%s$ N \quad 1M\\向北：$6.0-10\sin45^\circ=%s$ N \quad 1M\\$F=\sqrt{(%s)^2+(%s)^2}=%s$ N \quad 1A' % (sf(x13), sf(y13), sf(x13), sf(y13), sf(R13)),
    r'East: $8.0-10\cos45^\circ=%s$ N \quad 1M\\North: $6.0-10\sin45^\circ=%s$ N \quad 1M\\$F=\sqrt{(%s)^2+(%s)^2}=%s$ N \quad 1A' % (sf(x13), sf(y13), sf(x13), sf(y13), sf(R13))))

# =====================================================================
# S：力的分解（7 題）
# =====================================================================
T = 'resolve'
Q.append(s(T, 1, 2, 2,
    r'一個 85 N 的力與水平成 $25^\circ$ 斜向上。求它的水平分量和豎直分量。',
    r'An 85 N force acts at $25^\circ$ above the horizontal. Find its horizontal and vertical components.',
    r'水平：$85\cos25^\circ=%s$ N \quad 1A\\豎直：$85\sin25^\circ=%s$ N \quad 1A' % (sf(85 * math.cos(rad(25))), sf(85 * math.sin(rad(25)))),
    r'Horizontal: $85\cos25^\circ=%s$ N \quad 1A\\Vertical: $85\sin25^\circ=%s$ N \quad 1A' % (sf(85 * math.cos(rad(25))), sf(85 * math.sin(rad(25))))))

Q.append(s(T, 1, 2, 2,
    r'一條繩的張力為 48 N，繩與豎直方向成 $65^\circ$。求張力的水平分量。',
    r'The tension in a rope is 48 N and the rope makes $65^\circ$ with the vertical. Find the horizontal component of the tension.',
    r'與水平成 $25^\circ$，水平分量 $=48\sin65^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(48 * math.sin(rad(65))),
    r'The rope is at $25^\circ$ to the horizontal; horizontal component $=48\sin65^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(48 * math.sin(rad(65)))))

F3s = 30 / math.cos(rad(40))
Q.append(s(T, 2, 3, 3,
    r'一個力 $F$ 與水平成 $40^\circ$，它的水平分量為 30 N。求 $F$ 及它的豎直分量。',
    r'A force $F$ makes $40^\circ$ with the horizontal and its horizontal component is 30 N. Find $F$ and its vertical component.',
    r'$F\cos40^\circ=30$ \quad 1M\\$F=%s$ N \quad 1A\\豎直分量 $=%s\sin40^\circ=%s$ N \quad 1A' % (sf(F3s), sf(F3s), sf(30 * math.tan(rad(40)))),
    r'$F\cos40^\circ=30$ \quad 1M\\$F=%s$ N \quad 1A\\Vertical component $=%s\sin40^\circ=%s$ N \quad 1A' % (sf(F3s), sf(F3s), sf(30 * math.tan(rad(40))))))

a4s = 60 * math.cos(rad(30)) / 12
Q.append(s(T, 2, 2, 3,
    r'一個 12 kg 的箱子放在光滑水平地面上，一條繩以 60 N 的力拉它，繩與水平成 $30^\circ$ 斜向上，箱子沒有離開地面。求箱子的加速度。',
    r'A 12 kg box rests on a smooth horizontal floor. A rope pulls it with a force of 60 N at $30^\circ$ above the horizontal, and the box stays on the floor. Find the acceleration of the box.',
    r'$a=\dfrac{60\cos30^\circ}{12}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a4s), MS2), r'$a=\dfrac{60\cos30^\circ}{12}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a4s), MS2)))

R5s = 5.0 * g + 45 * math.sin(rad(35))
Q.append(s(T, 2, 2, 3,
    r'一名學生以 45 N 的力推一個 5.0 kg 的箱子，力與水平成 $35^\circ$ 斜向下，箱子放在水平地面上。求地面施於箱子的法向力。（$g=9.81$ %s）' % MS2,
    r'A student pushes a 5.0 kg box on a horizontal floor with a force of 45 N directed $35^\circ$ below the horizontal. Find the normal force from the floor on the box. ($g=9.81$ %s)' % MS2,
    r'$R=5.0(9.81)+45\sin35^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R5s), r'$R=5.0(9.81)+45\sin35^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(R5s)))

a6s = deg(math.asin(14 / 50))
h6s = math.sqrt(50 ** 2 - 14 ** 2)
Q.append(s(T, 2, 3, 3,
    r'一個 50 N 的力斜向上作用，它的豎直分量為 14 N。求這個力與水平所成的角及它的水平分量。',
    r'A 50 N force acts upwards at an angle, and its vertical component is 14 N. Find the angle between the force and the horizontal, and its horizontal component.',
    r'$50\sin\theta=14$ \quad 1M\\$\theta=%s$ \quad 1A\\水平分量 $=\sqrt{50^2-14^2}=%s$ N \quad 1A' % (A(a6s)[1:-1], sf(h6s)),
    r'$50\sin\theta=14$ \quad 1M\\$\theta=%s$ \quad 1A\\Horizontal component $=\sqrt{50^2-14^2}=%s$ N \quad 1A' % (A(a6s)[1:-1], sf(h6s))))

T7s = 40 / math.cos(rad(35))
R7s = 15 * g - T7s * math.sin(rad(35))
Q.append(s(T, 3, 3, 4,
    r'一名學生用一條與水平成 $35^\circ$ 的繩，拉一個 15 kg 的箱子沿水平地面以勻速移動，箱子受到 40 N 的摩擦力。求繩的張力及地面施於箱子的法向力。（$g=9.81$ %s）' % MS2,
    r'A student pulls a 15 kg box along a horizontal floor at constant velocity using a rope at $35^\circ$ to the horizontal. The friction on the box is 40 N. Find the tension in the rope and the normal force from the floor on the box. ($g=9.81$ %s)' % MS2,
    r'勻速：$T\cos35^\circ=40$ \quad 1M\\$T=%s$ N \quad 1A\\$R=15(9.81)-%s\sin35^\circ=%s$ N \quad 1A' % (sf(T7s), sf(T7s), sf(R7s)),
    r'Constant velocity: $T\cos35^\circ=40$ \quad 1M\\$T=%s$ N \quad 1A\\$R=15(9.81)-%s\sin35^\circ=%s$ N \quad 1A' % (sf(T7s), sf(T7s), sf(R7s))))


# ---------------- 修正：角度字串嵌入數學模式 ----------------
import re as _re


def _fix(o):
    if isinstance(o, str):
        o = _re.sub(r'=\$([0-9.]+\^\\circ)\$\$', r'=\1$', o)
        assert '$$' not in o, o
        return o
    if isinstance(o, list):
        return [_fix(x) for x in o]
    if isinstance(o, tuple):
        return tuple(_fix(x) for x in o)
    if isinstance(o, dict):
        return {k: _fix(v) for k, v in o.items()}
    return o


Q = [_fix(q) for q in Q]
CHECK = [(_fix(o), _fix(c), l) for o, c, l in CHECK]


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
            assert '<W' not in q['why_zh'] and '<W' not in q['why_en']
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:20], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = {}
    for q in Q:
        cnt[(q['topic'], q['kind'])] = cnt.get((q['topic'], q['kind']), 0) + 1
    assert cnt == {('add', 'MC'): 33, ('resolve', 'MC'): 17, ('add', 'SQ'): 20, ('resolve', 'SQ'): 10,
                   ('add', 'S'): 13, ('resolve', 'S'): 7}, cnt
    n = len(Q)
    dd = [sum(1 for q in Q if q['diff'] == d) for d in (1, 2, 3)]
    assert n == 100 and 25 <= dd[0] <= 35 and 45 <= dd[1] <= 55 and 15 <= dd[2] <= 25, dd
    let = [q['answer'] for q in Q if q['kind'] == 'MC']
    assert all(10 <= let.count(L) <= 15 for L in 'ABCD')
    return dd, {L: let.count(L) for L in 'ABCD'}


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC, sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))
