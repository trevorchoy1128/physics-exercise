# D5 新題（批次 D5-b4）：兩導線的合磁場（以合磁場及零磁場位置為主）＋長直導線的磁場
# 只用 A、B、C 冊及 D1–D5 內容：不用電勢、磁場量度儀器（老師要求不出）、
# 電磁感應、變壓器、發電機、磁力 F = BIl。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有溫度計及燈泡圖）

TOPICS = {'combine': {'zh': '兩導線的合磁場', 'en': 'Combined fields of two wires'},
          'wire': {'zh': '長直導線的磁場', 'en': 'Field of a long straight wire'}}
K = 2e-7  # μ0/(2π)


# ---------------- 物理（全部用向量計，核對方向） ----------------
def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def Bf(wires, P):
    """wires: [((x,y,z) cm, (dx,dy,dz) 單位向量, I)]；P (x,y,z) cm → B 向量 (T)。"""
    B = [0.0, 0.0, 0.0]
    for p0, d, I in wires:
        r = [(P[i] - p0[i]) / 100 for i in range(3)]
        dot = sum(r[i] * d[i] for i in range(3))
        rp = [r[i] - dot * d[i] for i in range(3)]
        r2 = sum(v * v for v in rp)
        c = cross(d, rp)
        for i in range(3):
            B[i] += K * I * c[i] / r2
    return B


def X(x, y, s, I):
    """垂直紙面的導線：s=+1 出紙，-1 入紙。"""
    return ((x, y, 0), (0, 0, s), I)


def mag(B):
    return math.sqrt(sum(v * v for v in B))


def dn(B):
    """主方向名稱（其他分量必須近乎零）。"""
    m = mag(B)
    names = {(1, 0, 0): 'right', (-1, 0, 0): 'left', (0, 1, 0): 'up', (0, -1, 0): 'down', (0, 0, 1): 'out', (0, 0, -1): 'in'}
    for v, n in names.items():
        if sum(B[i] * v[i] for i in range(3)) > 0.999999 * m:
            return n
    raise ValueError(B)


DW = {'up': ('向上', 'upwards'), 'down': ('向下', 'downwards'), 'left': ('向左', 'to the left'),
      'right': ('向右', 'to the right'), 'out': ('出紙', 'out of the paper'), 'in': ('入紙', 'into the paper')}
CMP = {'N': ('北', 'north'), 'S': ('南', 'south'), 'E': ('東', 'east'), 'W': ('西', 'west')}


def cmpd(B):
    """俯視或地理座標：x=東、y=北、z=向上。"""
    m = mag(B)
    for v, n in {(1, 0, 0): 'E', (-1, 0, 0): 'W', (0, 1, 0): 'N', (0, -1, 0): 'S'}.items():
        if sum(B[i] * v[i] for i in range(3)) > 0.999999 * m:
            return n
    raise ValueError(B)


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


def sci(x, n=2):
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def Tt(x, n=2):
    return '$%s$ T' % sci(x, n)


def uT(x, n=2):
    return r'%s $\mu$T' % sf(x * 1e6, n)


MUZ = r'（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）'
MUE = r' ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)'
BF = r'$B=\dfrac{\mu_0 I}{2\pi r}$'


def SUB(I, r):
    return r'\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}' % (I, r)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line width=0.6pt]'
END = r'\end{tikzpicture}'


def wsym(x, y, d, r=0.2):
    """出紙 ⊙／入紙 ⊗ 符號（TikZ 畫）。d = 'out' / 'in'。"""
    s = r'\draw[line width=0.8pt,fill=white] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    if d == 'out':
        s += r'\fill (%.3f,%.3f) circle (%.3f);' % (x, y, r * 0.28)
    else:
        k = r * 0.7
        s += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
            x - k, y - k, x + k, y + k, x - k, y + k, x + k, y - k)
    return s


def wlab(x, y, d, lab, pos='above', r=0.2):
    s = wsym(x, y, d, r)
    if lab:
        off = {'above': (0, 1), 'below': (0, -1), 'left': (-1, 0), 'right': (1, 0), 'above left': (-0.71, 0.71),
               'above right': (0.71, 0.71), 'below left': (-0.71, -0.71), 'below right': (0.71, -0.71)}[pos]
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x + off[0] * r, y + off[1] * r, lab)
    return s


def pt(x, y, lab, pos='above'):
    return r'\fill (%.3f,%.3f) circle (1.6pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)


def dim(x1, y1, x2, y2, lab, pos='below'):
    return (r'\draw[gray!70!black,{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) '
            r'node[midway,%s,inner sep=2pt,text=black] {%s};' % (x1, y1, x2, y2, pos, lab))


def wline(x1, y1, x2, y2, lab='', pos='left', at=0.55):
    """紙面上的導線，箭咀在線中間。"""
    return (r'\draw[line width=1.3pt,postaction={decorate},decoration={markings,mark=at position %.2f with '
            r'{\arrow{Stealth[length=2.6mm,width=2.2mm]}}}] (%.3f,%.3f) -- (%.3f,%.3f);' % (at, x1, y1, x2, y2) +
            (r'\node[%s,inner sep=4pt] at (%.3f,%.3f) {%s};' % (pos, (x1 + x2) / 2, (y1 + y2) / 2, lab) if lab else ''))


def arrow(x1, y1, x2, y2, lab=None, pos='right'):
    s = r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x2, y2, lab)
    return s


def northarrow(x, y, L, length=0.8):
    return r'\draw[->,>=Stealth,thick] (%.2f,%.2f) -- (%.2f,%.2f) node[above,inner sep=2pt] {%s};' % (
        x, y, x, y + length, '北' if L == 'zh' else 'N')


def ground(x1, x2, y=0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    n = int((x2 - x1) / 0.3)
    for i in range(n):
        xx = x1 + 0.25 + 0.3 * i
        s += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (xx, y, xx - 0.2, y - 0.2)
    return s


def two(xw, yw, labs=('X', 'Y'), pts=(), dims=(), sc=1.0, line=True, extra=''):
    """兩條（或多條）垂直紙面的導線在同一水平線上。xw: [(x, 'out'/'in')]（單位：圖上 cm）。"""
    b = PIC
    xs = [x for x, _ in xw] + [p[0] for p in pts]
    if line:
        b += r'\draw[gray,dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (min(xs) - 0.8, yw, max(xs) + 0.8, yw)
    for (x, d), lab in zip(xw, labs):
        b += wlab(x, yw, d, lab)
    for p in pts:
        b += pt(*p)
    for dd in dims:
        b += dim(*dd)
    return b + extra + END


def tabfig(head, rows, spec=None):
    spec = spec or ('|l|' + 'c|' * (len(head) - 1))
    t = r'\renewcommand{\arraystretch}{1.35}\begin{tabular}{%s}\hline ' % spec
    t += ' & '.join(head) + r'\\\hline '
    for r in rows:
        t += ' & '.join(r) + r'\\\hline '
    t += r'\end{tabular}'
    return PIC + r'\node[inner sep=0pt] {%s};' % t + END


def graph(nx, ny, cell, xt, yt, xlab, ylab, line=None, pts=()):
    """正方形方格圖。nx, ny 格數；xt=(每幾格一個刻度, 每格數值)；line=(x1,y1,x2,y2) 以數值表示。"""
    W, H = nx * cell, ny * cell
    sx, sy = cell / xt[1], cell / yt[1]
    b = PIC + r'\draw[gray!45,line width=0.3pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (cell, W, H)
    b += r'\draw[thick,->,>=Stealth] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.4, xlab)
    b += r'\draw[thick,->,>=Stealth] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.4, ylab)
    for i in range(xt[0], nx + 1, xt[0]):
        v = i * xt[1]
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below] {%s};' % (i * cell, i * cell, ('%g' % v))
    for j in range(yt[0], ny + 1, yt[0]):
        v = j * yt[1]
        b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left] {%s};' % (j * cell, j * cell, ('%g' % v))
    b += r'\node[below left] at (0,0) {0};'
    if line:
        x1, y1, x2, y2 = line
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 * sx, y1 * sy, x2 * sx, y2 * sy)
    for x, y in pts:
        b += r'\node at (%.3f,%.3f) {$\times$};' % (x * sx, y * sy)
    return b + END


# ---------------- MC / SQ / S helper ----------------
CHECK = []
Q = []
T = 'wire'


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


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
    Q.append(d)


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def DIRS(order):
    return [DW[k] for k in order]


# =====================================================================
#  長直導線的磁場（wire）：MC 17、SQ 10、S 7
# =====================================================================
T = 'wire'

# W-MC1 易：入紙導線左方一點的方向
B = Bf([X(0, 0, -1, 1)], (-2, 0, 0))
assert dn(B) == 'up'
mc(1, r'下圖顯示一條垂直於紙面的長直導線，導線中的電流入紙。P 是紙面上位於導線左方的一點。導線電流在 P 點所產生的磁場方向為何？',
   r'The figure shows a long straight wire perpendicular to the paper. The current in the wire flows into the paper. P is a point on the paper to the left of the wire. What is the direction of the magnetic field at P due to the current?',
   DW['up'], DIRS(['down', 'left', 'right']), 'B',
   r'用右手握拳定則：拇指指向電流方向（入紙），四指彎曲方向即磁場方向——由紙面看是順時針。在導線左方，順時針的圓形磁場線方向向上。A：方向相反（電流出紙時才向下）；C、D：磁場方向沿圓的切線，不會沿 P 與導線的連線。',
   r'Right-hand grip rule: thumb along the current (into the paper); the curled fingers give the field, which is clockwise as seen on the paper. To the left of the wire a clockwise circle points upwards. A: opposite direction (this would be for an out-of-paper current); C, D: the field is along the tangent to the circle, not along the line joining P and the wire.',
   fig=PIC + wlab(0, 0, 'in', '', 'above') + pt(-2.2, 0, 'P', 'left') + r'\draw[gray,dashed] (-2.2,0) -- (-0.2,0);' + END)

# W-MC2 易：B = μ0I/(2πr)
I, r = 8.0, 0.05
B = K * I / r
mc(1, r'一條長直導線載有 8.0 A 的電流。在距離導線 5.0 cm 的一點，電流所產生的磁場強度是多少？' + MUZ,
   r'A long straight wire carries a current of 8.0 A. What is the magnetic field strength at a point 5.0 cm from the wire due to the current?' + MUE,
   Tt(B), [Tt(K * I / 5), Tt(4 * math.pi * 1e-7 * I / r), Tt(4 * math.pi * 1e-7 * I / (2 * r))], 'A',
   r'$B=\dfrac{\mu_0 I}{2\pi r}=%s=%s$ T。B：5.0 cm 沒有換算成 0.05 m；C：漏了分母的 $2\pi$；D：誤用 $\dfrac{\mu_0 I}{2r}$。' % (SUB('8.0', '0.05'), sci(B)),
   r'$B=\dfrac{\mu_0 I}{2\pi r}=%s=%s$ T. B: 5.0 cm not converted to 0.05 m; C: $2\pi$ in the denominator omitted; D: $\dfrac{\mu_0 I}{2r}$ wrongly used.' % (SUB('8.0', '0.05'), sci(B)))

# W-MC3 易：磁場線圖樣
mc(1, r'一條豎直的長直導線穿過一張水平卡紙，導線載有穩定電流。在卡紙上撒上鐵粉並輕敲卡紙。下列哪一項最能描述鐵粉所顯示的磁場線圖樣？',
   r'A long straight vertical wire passes through a horizontal card and carries a steady current. Iron filings are sprinkled on the card and the card is tapped gently. Which of the following best describes the magnetic field pattern shown by the iron filings?',
   ('以導線為圓心的同心圓，離導線愈遠，相鄰圓之間的距離愈大', 'concentric circles centred on the wire, with the spacing between adjacent circles increasing with distance from the wire'),
   [('以導線為圓心的同心圓，相鄰圓之間的距離相等', 'concentric circles centred on the wire, equally spaced'),
    ('由導線向外輻射的直線', 'straight lines radiating outwards from the wire'),
    ('與卡紙上某一方向平行的直線', 'parallel straight lines along one direction on the card')], 'C',
   r'長直導線的磁場線是以導線為圓心的同心圓。$B\propto\dfrac{1}{r}$，離導線愈遠磁場愈弱，磁場線愈疏，所以相鄰圓的距離愈大。A：間距相等表示磁場強度處處相同，不正確；B、D 不是圓形。',
   r'The field lines of a long straight wire are concentric circles centred on the wire. Since $B\propto\dfrac{1}{r}$, the field is weaker farther away and the lines are more widely spaced. A: equal spacing would mean a uniform field strength; B, D are not circles.')

# W-MC4 易：比例
B1, r1, r2 = 12, 3.0, 9.0
B2 = B1 * r1 / r2
mc(1, r'一條長直導線載有穩定電流。在距離導線 3.0 cm 的一點，磁場強度為 12 $\mu$T。在距離導線 9.0 cm 的一點，磁場強度是多少？',
   r'A long straight wire carries a steady current. The magnetic field strength at a point 3.0 cm from the wire is 12 $\mu$T. What is the field strength at a point 9.0 cm from the wire?',
   sf(B2, 2) + r' $\mu$T', [sf(B1 * r2 / r1, 2) + r' $\mu$T', sf(B1 * (r1 / r2) ** 2, 2) + r' $\mu$T', sf(B1 * math.sqrt(r1 / r2), 2) + r' $\mu$T'], 'D',
   r'$B\propto\dfrac{1}{r}$：距離增至 3 倍，磁場變為 $\dfrac{1}{3}$：$12\times\dfrac{3.0}{9.0}=%s\ \mu$T。A：比例倒轉；B：誤以為 $B\propto\dfrac{1}{r^2}$；C：誤以為 $B\propto\dfrac{1}{\sqrt r}$。' % sf(B2, 2),
   r'$B\propto\dfrac{1}{r}$: the distance is tripled, so the field becomes $\dfrac{1}{3}$: $12\times\dfrac{3.0}{9.0}=%s\ \mu$T. A: ratio inverted; B: $B\propto\dfrac{1}{r^2}$ wrongly assumed; C: $B\propto\dfrac{1}{\sqrt r}$ wrongly assumed.' % sf(B2, 2))

# W-MC5 易：紙面上的導線，下方一點
B = Bf([((0, 0, 0), (1, 0, 0), 1)], (0, -1, 0))
assert dn(B) == 'in'
mc(1, r'下圖中，一條長直導線放在紙面上，電流向右。P 是紙面上位於導線下方的一點。導線電流在 P 點所產生的磁場方向為何？',
   r'In the figure, a long straight wire lies on the paper and the current flows to the right. P is a point on the paper below the wire. What is the direction of the magnetic field at P due to the current?',
   DW['in'], DIRS(['out', 'right', 'down']), 'B',
   r'右手拇指指向右（電流方向），四指在導線下方由紙外向紙內彎曲，所以 P 點的磁場入紙。A：導線上方的磁場才是出紙；C、D：磁場與導線及 P 點所在的平面垂直，不會在紙面上。',
   r'With the thumb pointing to the right (current), the fingers curl into the paper below the wire, so the field at P is into the paper. A: out of the paper is the field above the wire; C, D: the field is perpendicular to the plane containing the wire and P, so it is not in the plane of the paper.',
   fig=PIC + wline(-2, 0, 2, 0, '$I$', 'above') + pt(0.5, -1.0, 'P', 'right') + END)

# W-MC6 易：俯視圖，電流向上，指南針在北方
B = Bf([X(0, 0, -1, 1)], (0, -2, 0))
assert cmpd(B) == 'W' and cmpd(Bf([X(0, 0, 1, 1)], (0, -2, 0))) == 'E'


def fig_w6(L):
    b = PIC + r'\draw (-2,-1.6) rectangle (2,1.6);' + wlab(0, 0, 'in', '', 'above') + pt(0, -1.0, 'P', 'right')
    b += northarrow(2.6, 0.2, L)
    b += r'\node[below,font=\footnotesize] at (0,-1.6) {%s};' % ('俯視圖' if L == 'zh' else 'top view')
    return b + END


mc(1, r'一條豎直的長直導線穿過一張水平卡紙，導線載有很大的向下電流。下圖是俯視圖。一個小指南針放在卡紙上導線正南面的 P 點。忽略地球磁場。指南針的 N 極指向哪方？',
   r'A long straight vertical wire passes through a horizontal card and carries a large downward current. The figure shows the top view. A small compass is placed at P on the card, due south of the wire. Neglect the Earth’s magnetic field. In which direction does the N-pole of the compass point?',
   CMP['W'], [CMP['N'], CMP['S'], CMP['E']], 'D',
   r'俯視時向下的電流離開觀看者（入紙），磁場線沿順時針方向。在導線南面（圖中下方），順時針的圓形磁場線指向西，所以 N 極指向西。C：是電流向上時的方向；A、B：磁場線是圓形，在 P 點不會沿南北方向。',
   r'Seen from above, the downward current points away from the viewer (into the paper) and the field lines are clockwise. South of the wire (bottom of the figure), the clockwise circle points west, so the N-pole points west. C: this would be the case for an upward current; A, B: the circular field at P is not along the north–south line.',
   **figs(fig_w6))

# W-MC7 中：求電流
Bv, r = 50e-6, 0.020
I = Bv * r / K
mc(2, r'在距離一條長直導線 2.0 cm 的一點，導線電流所產生的磁場強度為 50 $\mu$T。導線中的電流是多少？' + MUZ,
   r'The magnetic field strength due to the current in a long straight wire is 50 $\mu$T at a point 2.0 cm from the wire. What is the current in the wire?' + MUE,
   sf(I, 2) + ' A', [sf(Bv * 2.0 / K, 2) + ' A', sf(Bv * r / (4 * math.pi * 1e-7), 2) + ' A', sf(Bv * 0.01 / K, 2) + ' A'], 'C',
   r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.020)(50\times10^{-6})}{4\pi\times10^{-7}}=%s$ A。A：2.0 cm 沒有換算成 m；B：漏了 $2\pi$；D：把 2.0 cm 當作直徑，用了 $r=1.0$ cm。' % sf(I, 2),
   r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.020)(50\times10^{-6})}{4\pi\times10^{-7}}=%s$ A. A: 2.0 cm not converted to m; B: $2\pi$ omitted; D: 2.0 cm wrongly taken as a diameter, using $r=1.0$ cm.' % sf(I, 2))

# W-MC8 中：兩側兩點求距離
dXY = 9.0
rX = dXY / 3
rX_sq = dXY / (1 + math.sqrt(2))
mc(2, r'一條豎直的長直導線穿過一張水平卡紙，載有穩定電流。X 和 Y 是卡紙上的兩點，導線位於 X 和 Y 的連線上、在兩點之間，X 與 Y 相距 9.0 cm。電流在 X 所產生的磁場強度是在 Y 所產生的 2 倍。X 與導線的距離是多少？',
   r'A vertical long straight wire passes through a horizontal card and carries a steady current. X and Y are two points on the card; the wire lies on the line joining X and Y, between the two points, and X and Y are 9.0 cm apart. The field strength due to the current at X is 2 times that at Y. What is the distance of X from the wire?',
   sf(rX, 2) + ' cm', [sf(2 * rX, 2) + ' cm', sf(dXY / 2, 2) + ' cm', sf(rX_sq, 2) + ' cm'], 'A',
   r'$B\propto\dfrac1r$，$B_X=2B_Y$，所以 $r_Y=2r_X$；$r_X+2r_X=9.0$ cm，$r_X=%s$ cm。B：把 X 和 Y 調轉（%s cm 是 Y 的距離）；C：以為導線在中點；D：誤用 $B\propto\dfrac{1}{r^2}$，得 $r_Y=\sqrt2\,r_X$。' % (sf(rX, 2), sf(2 * rX, 2)),
   r'$B\propto\dfrac1r$ and $B_X=2B_Y$, so $r_Y=2r_X$; $r_X+2r_X=9.0$ cm, giving $r_X=%s$ cm. B: X and Y swapped (%s cm is the distance of Y); C: assumes the wire is at the midpoint; D: wrongly uses $B\propto\dfrac{1}{r^2}$, giving $r_Y=\sqrt2\,r_X$.' % (sf(rX, 2), sf(2 * rX, 2)))

# W-MC9 中：B–I 圖求距離
slope = 50e-6 / 10
r = K / slope
mc(2, r'下圖顯示一條長直導線附近某一點 P 的磁場強度 $B$ 如何隨導線中的電流 $I$ 改變。P 與導線的距離保持不變。P 與導線的距離是多少？' + MUZ,
   r'The figure shows how the magnetic field strength $B$ at a point P near a long straight wire varies with the current $I$ in the wire. The distance between P and the wire is kept constant. What is the distance between P and the wire?' + MUE,
   sf(r * 100, 2) + ' cm', [sf(r * 10, 2) + ' cm', sf(slope / K, 2) + ' cm', sf(r * 1000, 2) + ' cm'], 'B',
   r'斜率 $=\dfrac{B}{I}=\dfrac{50\times10^{-6}}{10}=5.0\times10^{-6}$ T A$^{-1}=\dfrac{\mu_0}{2\pi r}$，所以 $r=\dfrac{2\times10^{-7}}{5.0\times10^{-6}}=%s$ m $=%s$ cm。A、D：單位換算錯誤；C：把 $r$ 和斜率的關係倒轉。' % (sf(r, 2), sf(r * 100, 2)),
   r'Slope $=\dfrac{B}{I}=\dfrac{50\times10^{-6}}{10}=5.0\times10^{-6}$ T A$^{-1}=\dfrac{\mu_0}{2\pi r}$, so $r=\dfrac{2\times10^{-7}}{5.0\times10^{-6}}=%s$ m $=%s$ cm. A, D: unit conversion errors; C: relation between $r$ and the slope inverted.' % (sf(r, 2), sf(r * 100, 2)),
   fig=graph(10, 12, 0.5, (2, 1), (2, 5), '$I$ / A', r'$B$ / $\mu$T', line=(0, 0, 10, 50)))

# W-MC10 中：判斷題
mc(2, r'一條長直導線載有穩定電流。P 是導線附近的一點。下列哪些描述正確？\\(1) 若電流加倍，P 點的磁場強度加倍。\\(2) 若 P 與導線的距離加倍，P 點的磁場強度變為原來的四分之一。\\(3) 若電流反向，P 點的磁場方向反轉，但強度不變。',
   r'A long straight wire carries a steady current. P is a point near the wire. Which of the following statements are correct?\\(1) If the current is doubled, the field strength at P is doubled.\\(2) If the distance between P and the wire is doubled, the field strength at P becomes one quarter of the original.\\(3) If the current is reversed, the field direction at P is reversed but the field strength is unchanged.',
   st('13'), [st('1'), st('12'), st('123')], 'C',
   r'$B=\dfrac{\mu_0 I}{2\pi r}$：$B\propto I$，(1) 正確；$B\propto\dfrac{1}{r}$，距離加倍磁場減半，不是四分之一，(2) 錯；電流反向只令磁場反向，(3) 正確。',
   r'$B=\dfrac{\mu_0 I}{2\pi r}$: $B\propto I$, so (1) is correct; $B\propto\dfrac{1}{r}$, so doubling the distance halves the field, not a quarter: (2) is wrong; reversing the current only reverses the field direction: (3) is correct.')

# W-MC11 中：南北走向電纜，電流向南，正上方一點
B = Bf([((0, 0, 0), (0, -1, 0), 1)], (0, 0, 1))
assert cmpd(B) == 'W'
mc(2, r'一條長直電纜沿南北方向水平放置，電流由北流向南。電纜電流在電纜正上方一點所產生的磁場方向為何？',
   r'A long straight cable lies horizontally along the north–south direction. The current flows from north to south. What is the direction of the magnetic field due to the current at a point directly above the cable?',
   CMP['W'], [CMP['E'], CMP['N'], CMP['S']], 'A',
   r'右手拇指指向南，四指在電纜上方由東彎向西，所以正上方的磁場指向西（電纜正下方則指向東）。C、D：磁場與電流方向垂直，不會沿南北方向。',
   r'With the thumb pointing south, the fingers curl from east to west above the cable, so the field directly above points west (and east directly below). C, D: the field is perpendicular to the current, so it cannot be along north–south.')

# W-MC12 中：由一點推另一點（大小及方向）
B_P = 30  # μT
B_Q = B_P * 4 / 6
assert dn(Bf([X(0, 0, 1, 1)], (4, 0, 0))) == 'up' and dn(Bf([X(0, 0, 1, 1)], (0, 6, 0))) == 'left'
mc(2, r'下圖中，一條垂直於紙面的長直導線 W 載有出紙的電流。P 在 W 右方 4.0 cm，Q 在 W 上方 6.0 cm。P 點的磁場強度為 30 $\mu$T，方向向上。Q 點的磁場強度及方向是甚麼？',
   r'In the figure, a long straight wire W perpendicular to the paper carries a current out of the paper. P is 4.0 cm to the right of W and Q is 6.0 cm above W. The field at P is 30 $\mu$T upwards. What are the magnitude and direction of the field at Q?',
   ('%s $\\mu$T，向左' % sf(B_Q, 2), '%s $\\mu$T, to the left' % sf(B_Q, 2)),
   [('%s $\\mu$T，向右' % sf(B_Q, 2), '%s $\\mu$T, to the right' % sf(B_Q, 2)),
    ('%s $\\mu$T，向左' % sf(B_P * 6 / 4, 2), '%s $\\mu$T, to the left' % sf(B_P * 6 / 4, 2)),
    ('%s $\\mu$T，向左' % sf(B_P * 16 / 36, 2), '%s $\\mu$T, to the left' % sf(B_P * 16 / 36, 2))], 'B',
   r'$B\propto\dfrac{1}{r}$：$B_Q=30\times\dfrac{4.0}{6.0}=%s\ \mu$T。出紙電流的磁場線沿逆時針方向：在 W 右方向上（與題目相符），在 W 上方則向左。A：方向錯；C：比例倒轉；D：誤用 $\dfrac{1}{r^2}$。' % sf(B_Q, 2),
   r'$B\propto\dfrac{1}{r}$: $B_Q=30\times\dfrac{4.0}{6.0}=%s\ \mu$T. The field lines of an out-of-paper current are anticlockwise: upwards to the right of W (as given) and to the left above W. A: wrong direction; C: ratio inverted; D: $\dfrac{1}{r^2}$ wrongly used.' % sf(B_Q, 2),
   fig=PIC + wlab(0, 0, 'out', 'W', 'below left') + pt(2.4, 0, 'P', 'right') + pt(0, 3.6, 'Q', 'right')
   + r'\draw[gray,dashed] (0.2,0) -- (2.4,0) (0,0.2) -- (0,3.6);' + dim(0, -0.55, 2.4, -0.55, '4.0 cm') + dim(-0.6, 0, -0.6, 3.6, '6.0 cm', 'left') + END)

# W-MC13 中：同時改 I 和 r
B0 = 20
B1 = B0 * (5.0 / 2.0) / (4.0 / 2.0)
mc(2, r'一條長直導線載有 2.0 A 的電流時，在距離導線 2.0 cm 的一點，磁場強度為 20 $\mu$T。若電流增至 5.0 A，在距離導線 4.0 cm 的一點，磁場強度是多少？',
   r'When a long straight wire carries a current of 2.0 A, the field strength at a point 2.0 cm from the wire is 20 $\mu$T. If the current is increased to 5.0 A, what is the field strength at a point 4.0 cm from the wire?',
   sf(B1, 2) + r' $\mu$T', [sf(B0 * 2.5 * 2, 2) + r' $\mu$T', sf(B0 * 2.5 / 4, 2) + r' $\mu$T', sf(B0 * 2 / 2.5, 2) + r' $\mu$T'], 'D',
   r'$B\propto\dfrac{I}{r}$：$B=20\times\dfrac{5.0}{2.0}\times\dfrac{2.0}{4.0}=%s\ \mu$T。A：把距離加倍誤當作令磁場加倍；B：誤以為 $B\propto\dfrac{1}{r^2}$；C：電流及距離的比例都倒轉。' % sf(B1, 2),
   r'$B\propto\dfrac{I}{r}$: $B=20\times\dfrac{5.0}{2.0}\times\dfrac{2.0}{4.0}=%s\ \mu$T. A: doubling the distance wrongly taken to double the field; B: $B\propto\dfrac{1}{r^2}$ wrongly assumed; C: both the current ratio and the distance ratio inverted.' % sf(B1, 2))

# W-MC14 中：閃電
I, r = 40e3, 250
B = K * I / r
mc(2, r'一次閃電中，一道豎直的閃電電流為 40 kA，可視為一條長直導線。在距離閃電 250 m 的一點，閃電電流所產生的磁場強度是多少？' + MUZ,
   r'In a lightning stroke, the vertical lightning current is 40 kA and can be treated as a long straight wire. What is the magnetic field strength due to the lightning current at a point 250 m from it?' + MUE,
   Tt(B), [Tt(K * 40 / r), Tt(4 * math.pi * 1e-7 * I / r), Tt(K * I / 500)], 'A',
   r'$B=\dfrac{\mu_0 I}{2\pi r}=%s=%s$ T。B：40 kA 沒有換算成 $4.0\times10^{4}$ A；C：漏了 $2\pi$；D：把 250 m 誤當作直徑，用了 500 m。' % (SUB(r'4.0\times10^{4}', '250'), sci(B)),
   r'$B=\dfrac{\mu_0 I}{2\pi r}=%s=%s$ T. B: 40 kA not converted to $4.0\times10^{4}$ A; C: $2\pi$ omitted; D: 500 m used instead of 250 m.' % (SUB(r'4.0\times10^{4}', '250'), sci(B)))

# W-MC15 難：指南針偏轉角
I, d, BE = 8.0, 0.05, 4.0e-5
Bw = K * I / d
assert cmpd(Bf([((0, 0, 0), (0, 1, 0), 1)], (0, 0, -1))) == 'W'
th = math.degrees(math.atan(Bw / BE))
a1, a2, a3 = sf(th, 2), sf(90 - th, 2), sf(math.degrees(math.asin(Bw / BE)), 2)
mc(3, r'一條長直導線沿南北方向水平放在一個指南針正上方 5.0 cm 處，導線載有由南流向北的 8.0 A 電流。地球磁場的水平分量為 $4.0\times10^{-5}$ T，指向北。指南針靜止時，其 N 極指向哪方？' + MUZ,
   r'A long straight wire lies horizontally along the north–south direction, 5.0 cm directly above a compass. The wire carries a current of 8.0 A from south to north. The horizontal component of the Earth’s magnetic field is $4.0\times10^{-5}$ T, pointing north. In which direction does the N-pole of the compass point when it comes to rest?' + MUE,
   ('北偏西 $%s^\\circ$' % a1, 'N $%s^\\circ$ W' % a1),
   [('北偏東 $%s^\\circ$' % a1, 'N $%s^\\circ$ E' % a1), ('北偏西 $%s^\\circ$' % a2, 'N $%s^\\circ$ W' % a2), ('北偏西 $%s^\\circ$' % a3, 'N $%s^\\circ$ W' % a3)], 'A',
   r'導線在其正下方產生的磁場：右手拇指指向北，導線下方的磁場指向西，$B_w=%s=%s$ T。指南針沿合磁場方向：$\tan\theta=\dfrac{B_w}{B_E}=\dfrac{3.2}{4.0}$，$\theta=%s^\circ$（北偏西）。B：方向判斷錯誤；C：角度由西方量起；D：誤用 $\sin\theta=\dfrac{B_w}{B_E}$。' % (SUB('8.0', '0.05'), sci(Bw), a1),
   r'Directly below the wire: with the thumb pointing north, the field below the wire points west, $B_w=%s=%s$ T. The compass lies along the resultant field: $\tan\theta=\dfrac{B_w}{B_E}=\dfrac{3.2}{4.0}$, $\theta=%s^\circ$ (west of north). B: wrong direction; C: angle measured from west; D: $\sin\theta=\dfrac{B_w}{B_E}$ wrongly used.' % (SUB('8.0', '0.05'), sci(Bw), a1))

# W-MC16 難：B_P = 3 B_Q，PQ = 8.0 cm
rP = 8.0 / (3 - 1)
assert abs(3 * rP - rP - 8.0) < 1e-9
mc(3, r'P 和 Q 位於一條長直導線的同一方，並與導線在同一條垂直於導線的直線上。P 較接近導線，PQ = 8.0 cm。P 點的磁場強度是 Q 點的 3 倍。P 與導線的距離是多少？',
   r'P and Q are on the same side of a long straight wire, on a line perpendicular to the wire. P is nearer to the wire and PQ = 8.0 cm. The field strength at P is 3 times that at Q. What is the distance of P from the wire?',
   sf(rP, 2) + ' cm', [sf(8.0 / 3, 2) + ' cm', sf(8.0 / 4, 2) + ' cm', sf(3 * rP, 2) + ' cm'], 'C',
   r'$B\propto\dfrac{1}{r}$，所以 $r_Q=3r_P$。$r_Q-r_P=2r_P=8.0$ cm，$r_P=%s$ cm。A：誤以為 $r_P=\dfrac{PQ}{3}$；B：把 P、Q 當作位於導線兩旁（$r_P+r_Q=8.0$ cm）；D：是 Q 與導線的距離。' % sf(rP, 2),
   r'$B\propto\dfrac{1}{r}$, so $r_Q=3r_P$. $r_Q-r_P=2r_P=8.0$ cm, giving $r_P=%s$ cm. A: $r_P=\dfrac{PQ}{3}$ wrongly assumed; B: P and Q taken to be on opposite sides ($r_P+r_Q=8.0$ cm); D: this is the distance of Q.' % sf(rP, 2))

# W-MC17 難：中性點（地磁）
I, BE = 9.0, 3.6e-5
r = K * I / BE
Bw_w = Bf([X(0, 0, 1, 1)], (-1, 0, 0))  # 俯視：x 東、y 北，向上電流 = 出紙
assert cmpd(Bw_w) == 'S'
mc(3, r'一條豎直的長直導線載有 9.0 A 向上的電流。地球磁場的水平分量為 $3.6\times10^{-5}$ T，指向北。在與導線同一水平面上，哪一點的水平合磁場為零？' + MUZ,
   r'A long straight vertical wire carries an upward current of 9.0 A. The horizontal component of the Earth’s magnetic field is $3.6\times10^{-5}$ T, pointing north. At which point in a horizontal plane through the wire is the resultant horizontal magnetic field zero?' + MUE,
   ('導線正西面 %s cm' % sf(r * 100, 2), '%s cm due west of the wire' % sf(r * 100, 2)),
   [('導線正東面 %s cm' % sf(r * 100, 2), '%s cm due east of the wire' % sf(r * 100, 2)),
    ('導線正南面 %s cm' % sf(r * 100, 2), '%s cm due south of the wire' % sf(r * 100, 2)),
    ('導線正西面 %s cm' % sf(r * 50, 2), '%s cm due west of the wire' % sf(r * 50, 2))], 'D',
   r'合磁場為零的點，導線磁場必須指向南，大小等於 $B_E$。俯視時向上電流的磁場線沿逆時針方向，在導線西面指向南。$r=\dfrac{\mu_0 I}{2\pi B_E}=\dfrac{(4\pi\times10^{-7})(9.0)}{2\pi(3.6\times10^{-5})}=%s$ m。A：東面的導線磁場指向北，與地磁場相加；B：南面的導線磁場指向東，不能抵消；C：漏了數值計算中的因數 2。' % sf(r, 2),
   r'At the neutral point the wire’s field must point south with magnitude $B_E$. Seen from above, the upward current gives anticlockwise field lines, which point south on the west side of the wire. $r=\dfrac{\mu_0 I}{2\pi B_E}=\dfrac{(4\pi\times10^{-7})(9.0)}{2\pi(3.6\times10^{-5})}=%s$ m. A: east of the wire the field points north and adds to the Earth’s field; B: south of the wire the field points east and cannot cancel it; C: a factor of 2 lost in the calculation.' % sf(r, 2))

# ---------------- wire SQ ----------------


def fig_wq1(L):
    b = PIC + r'\draw (-2.2,-1.8) rectangle (2.2,1.8);' + wlab(0, 0, 'in', '', 'above')
    b += pt(0, 1.2, 'P', 'right') + pt(-1.3, 0, 'Q', 'above')
    b += northarrow(2.8, 0.0, L)
    b += r'\node[below,font=\footnotesize] at (0,-1.8) {%s};' % ('俯視圖' if L == 'zh' else 'top view')
    return b + END


assert cmpd(Bf([X(0, 0, -1, 1)], (0, 1.2, 0))) == 'E' and cmpd(Bf([X(0, 0, -1, 1)], (-1.3, 0, 0))) == 'N'
sq(1, r'一條豎直的長直導線穿過一張水平卡紙，載有向下的穩定電流。下圖是卡紙的俯視圖；P 在導線正北面，Q 在導線正西面。忽略地球磁場。',
   r'A long straight vertical wire passes through a horizontal card and carries a steady downward current. The figure shows the top view of the card. P is due north of the wire and Q is due west of the wire. Neglect the Earth’s magnetic field.',
   [P(1, 2, r'描述卡紙上磁場線的形狀。', r'Describe the shape of the magnetic field lines on the card.',
      r'以導線為圓心的同心圓（離導線愈遠，圓愈疏）。', r'Concentric circles centred on the wire (more widely spaced farther from the wire).', '1'),
    P(2, 2, r'把小指南針分別放在 P 和 Q，指南針的 N 極各指向哪方？', r'A small compass is placed at P and then at Q. In which direction does the N-pole point at each point?',
      r'俯視時向下電流的磁場線沿順時針方向。P：指向東；Q：指向北。', r'Seen from above, the downward current gives clockwise field lines. P: east; Q: north.', '1+1'),
    P(1, 1, r'若導線中的電流反向，放在 P 的指南針會有甚麼改變？', r'If the current in the wire is reversed, what happens to the compass at P?',
      r'指南針轉動 $180^\circ$，N 極改為指向西。', r'The compass turns through $180^\circ$; its N-pole now points west.', '1')],
   **figs(fig_wq1))

I = 10.0
B2, B4 = K * I / 0.02, K * I / 0.04
assert dn(Bf([X(0, 0, -1, 1)], (-2, 0, 0))) == 'up'
sq(1, r'一條垂直於紙面的長直導線載有 10 A 入紙的電流。P 在導線左方 2.0 cm，R 在導線左方 4.0 cm。' + MUZ,
   r'A long straight wire perpendicular to the paper carries a current of 10 A into the paper. P is 2.0 cm to the left of the wire and R is 4.0 cm to the left of the wire.' + MUE,
   [P(2, 3, r'計算 P 點的磁場強度。', r'Calculate the magnetic field strength at P.',
      r'$B_P=%s$（1M）$=%s$ T（1A）' % (SUB('10', '0.020'), sci(B2)), r'$B_P=%s$ (1M) $=%s$ T (1A)' % (SUB('10', '0.020'), sci(B2)), '1M+1A'),
    P(1, 2, r'不用公式重新計算，寫出 R 點的磁場強度，並說明理由。', r'Without using the formula again, write down the field strength at R and give a reason.',
      r'$B_R=%s$ T，因為 $B\propto\dfrac{1}{r}$，距離加倍，磁場減半。' % sci(B4), r'$B_R=%s$ T, because $B\propto\dfrac{1}{r}$: doubling the distance halves the field.' % sci(B4), '1'),
    P(1, 1, r'P 點的磁場方向為何？（以紙面上的方向表示）', r'What is the direction of the field at P? (Give the direction on the paper.)',
      r'向上（入紙電流的磁場線沿順時針方向）。', r'Upwards (the field lines of an into-paper current are clockwise).', '1')],
   fig=PIC + wlab(0, 0, 'in', '', 'above') + pt(-2.0, 0, 'P', 'above') + pt(-4.0, 0, 'R', 'above')
   + r'\draw[gray,dashed] (-4.0,0) -- (-0.2,0);' + dim(-2.0, -0.5, 0, -0.5, '2.0 cm') + dim(-4.0, -1.1, 0, -1.1, '4.0 cm') + END)

assert dn(Bf([((0, 0, 0), (0, -1, 0), 1)], (-1.5, 0, 0))) == 'in' and dn(Bf([((0, 0, 0), (0, -1, 0), 1)], (6, 0, 0))) == 'out'
sq(1, r'一條長直導線放在紙面上，載有向下的電流。P 在導線左方 1.5 cm，Q 在導線右方 6.0 cm，兩點都在紙面上。',
   r'A long straight wire lies on the paper and carries a downward current. P is 1.5 cm to the left of the wire and Q is 6.0 cm to the right of the wire. Both points are on the paper.',
   [P(2, 2, r'P 和 Q 的磁場方向各為何（出紙或入紙）？', r'What is the direction of the field at P and at Q (out of or into the paper)?',
      r'P：入紙（1）；Q：出紙（1）', r'P: into the paper (1); Q: out of the paper (1)', '1+1'),
    P(1, 2, r'求 P 點與 Q 點的磁場強度之比 $B_P:B_Q$。', r'Find the ratio of the field strengths $B_P:B_Q$.',
      r'$B\propto\dfrac{1}{r}$：$B_P:B_Q=6.0:1.5=4:1$', r'$B\propto\dfrac{1}{r}$: $B_P:B_Q=6.0:1.5=4:1$', '1')],
   fig=PIC + wline(0, 1.6, 0, -1.6, '$I$', 'right', 0.6) + pt(-0.9, 0.3, 'P', 'above') + pt(3.6, 0.3, 'Q', 'above')
   + dim(-0.9, -1.95, 0, -1.95, '1.5 cm') + dim(0, -1.95, 3.6, -1.95, '6.0 cm') + END)

# WQ4 中：數據表
rs = [1.0, 2.5, 3.0, 5.0]
I = 7.5
Bs = [K * I / (x / 100) * 1e6 for x in rs]
assert [sf(b, 2) for b in Bs] == ['150', '60', '50', '30']
Br = Bs[0] * rs[0]
sq(2, r'下表列出一條長直導線的電流在距離導線 $r$ 處所產生的磁場強度 $B$，導線中的電流保持不變。' + MUZ,
   r'The table lists the magnetic field strength $B$ due to the current in a long straight wire at distance $r$ from the wire. The current in the wire is kept constant.' + MUE,
   [P(2, 3, r'利用表中數據，證明 $B$ 與 $r$ 成反比。', r'Using the data in the table, show that $B$ is inversely proportional to $r$.',
      r'每組數據的 $Br$ 都等於 $%s\ \mu$T cm（1，最少計算三組）；$Br$ 為常數，所以 $B\propto\dfrac{1}{r}$（1）' % sf(Br, 3),
      r'For every pair of data, $Br=%s\ \mu$T cm (1, at least three pairs); $Br$ is constant, so $B\propto\dfrac{1}{r}$ (1)' % sf(Br, 3), '1+1'),
    P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
      r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.010)(150\times10^{-6})}{4\pi\times10^{-7}}$（1M）$=%s$ A（1A）' % sf(I, 2),
      r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.010)(150\times10^{-6})}{4\pi\times10^{-7}}$ (1M) $=%s$ A (1A)' % sf(I, 2), '1M+1A'),
    P(1, 1, r'預測距離導線 6.0 cm 處的磁場強度。', r'Predict the field strength at 6.0 cm from the wire.',
      r'$B=\dfrac{%s}{6.0}=%s\ \mu$T' % (sf(Br, 3), sf(Br / 6, 2)), r'$B=\dfrac{%s}{6.0}=%s\ \mu$T' % (sf(Br, 3), sf(Br / 6, 2)), '1')],
   fig=tabfig(['$r$ / cm'] + [sf(x, 2) for x in rs], [[r'$B$ / $\mu$T'] + [sf(b, 2) for b in Bs]]))

# WQ5 中：直流電纜
I, h, BE = 600, 12, 4.0e-5
B = K * I / h
assert cmpd(Bf([((0, 0, 0), (1, 0, 0), 1)], (0, 0, -12))) == 'N'
sq(2, r'一條沿東西方向水平架設的長直流電纜，離地面 12 m，載有 600 A 由西流向東的電流。地球磁場的水平分量約為 $4.0\times10^{-5}$ T。' + MUZ,
   r'A long horizontal d.c. cable runs east–west, 12 m above the ground, and carries a current of 600 A from west to east. The horizontal component of the Earth’s magnetic field is about $4.0\times10^{-5}$ T.' + MUE,
   [P(2, 3, r'計算電纜電流在電纜正下方地面上一點所產生的磁場強度。', r'Calculate the magnetic field strength due to the cable current at a point on the ground directly below the cable.',
      r'$B=%s$（1M）$=%s$ T（1A）' % (SUB('600', '12'), sci(B)), r'$B=%s$ (1M) $=%s$ T (1A)' % (SUB('600', '12'), sci(B)), '1M+1A'),
    P(1, 1, r'該點的磁場方向為何？', r'What is the direction of this field at that point?',
      r'指向北。', r'North.', '1'),
    P(2, 2, r'有人擔心在電纜下方的地面使用指南針會令指南針指錯方向。你同意嗎？解釋你的答案。', r'Someone worries that a compass used on the ground below the cable will point in a wrong direction. Do you agree? Explain your answer.',
      r'不同意。電纜磁場在該處指向北，與地磁場水平分量方向相同（1）；合磁場仍指向北，指南針仍指向北，只是合磁場較強（1）。',
      r'No. The cable’s field there points north, in the same direction as the horizontal component of the Earth’s field (1); the resultant still points north, so the compass still points north, only the field is stronger (1).', '1+1')])

# WQ6 中：中性點（電流向下）
I, BE = 4.0, 4.0e-5
r = K * I / BE
assert cmpd(Bf([X(0, 0, -1, 1)], (1, 0, 0))) == 'S' and cmpd(Bf([X(0, 0, 1, 1)], (-1, 0, 0))) == 'S'


def fig_wq6(L):
    b = PIC + r'\draw (-2.2,-1.8) rectangle (2.2,1.8);' + wlab(0, 0, 'in', '', 'above')
    for (x, y, lab, p) in [(1.3, 0, 'E', 'right'), (-1.3, 0, 'W', 'left'), (0, 1.2, 'N', 'right'), (0, -1.2, 'S', 'right')]:
        b += pt(x, y, {'E': '東', 'W': '西', 'N': '北', 'S': '南'}[lab] if L == 'zh' else lab, p)
    b += northarrow(2.8, 0.0, L)
    b += r'\node[below,font=\footnotesize] at (0,-1.8) {%s};' % ('俯視圖' if L == 'zh' else 'top view')
    return b + END


sq(2, r'一條豎直的長直導線載有 4.0 A 向下的電流。下圖是俯視圖，圖中標示了導線東、南、西、北四面與導線距離相同的四點。地球磁場的水平分量為 $4.0\times10^{-5}$ T，指向北。' + MUZ,
   r'A long straight vertical wire carries a downward current of 4.0 A. The figure is a top view showing four points due east, south, west and north of the wire, all at the same distance from it. The horizontal component of the Earth’s magnetic field is $4.0\times10^{-5}$ T, pointing north.' + MUE,
   [P(2, 3, r'在這四點中，哪一點有可能出現水平合磁場為零的情況？解釋你的答案。', r'At which of the four points is it possible for the resultant horizontal field to be zero? Explain your answer.',
      r'俯視時向下電流的磁場沿順時針方向（1）；只有在東面一點，導線的磁場指向南，與地磁場方向相反，可以互相抵消（1）。',
      r'Seen from above, the downward current gives clockwise field lines (1); only at the point due east does the wire’s field point south, opposite to the Earth’s field, so they can cancel (1).', '1+1'),
    P(2, 3, r'計算中性點與導線的距離。', r'Calculate the distance of the neutral point from the wire.',
      r'$\dfrac{\mu_0 I}{2\pi r}=B_E$（1M）；$r=\dfrac{(4\pi\times10^{-7})(4.0)}{2\pi(4.0\times10^{-5})}=%s$ m（1A）' % sf(r, 2),
      r'$\dfrac{\mu_0 I}{2\pi r}=B_E$ (1M); $r=\dfrac{(4\pi\times10^{-7})(4.0)}{2\pi(4.0\times10^{-5})}=%s$ m (1A)' % sf(r, 2), '1M+1A'),
    P(1, 2, r'若導線中的電流改為向上（大小不變），中性點在哪裏？', r'If the current in the wire is changed to upwards (same size), where will the neutral point be?',
      r'在導線正西面，與導線相距 %s m（向上電流的磁場線沿逆時針方向，西面指向南）' % sf(r, 2), r'Due west of the wire, %s m from it (an upward current gives anticlockwise field lines, pointing south on the west side)' % sf(r, 2), '1')],
   **figs(fig_wq6))

# WQ7 中：指南針 45°
BE, d = 3.0e-5, 0.020
I = BE * d / K
sq(2, r'一個指南針放在水平桌面上，靜止時指向北。一條長直導線沿南北方向水平放在指南針正上方 2.0 cm 處。地球磁場的水平分量為 $3.0\times10^{-5}$ T。導線通電後，電流由南流向北。' + MUZ,
   r'A compass on a horizontal bench points north. A long straight wire is placed horizontally along the north–south direction, 2.0 cm directly above the compass. The horizontal component of the Earth’s magnetic field is $3.0\times10^{-5}$ T. When switched on, the current in the wire flows from south to north.' + MUE,
   [P(1, 1, r'導線電流在指南針處所產生的磁場方向為何？', r'What is the direction of the field due to the wire at the compass?',
      r'指向西。', r'West.', '1'),
    P(2, 3, r'要令指南針偏轉 $45^\circ$，導線中的電流應為多少？', r'What current is needed to deflect the compass by $45^\circ$?',
      r'偏轉 $45^\circ$ 時 $B_w=B_E=3.0\times10^{-5}$ T（1M）；$I=\dfrac{2\pi(0.020)(3.0\times10^{-5})}{4\pi\times10^{-7}}=%s$ A（1A）' % sf(I, 2),
      r'For $45^\circ$, $B_w=B_E=3.0\times10^{-5}$ T (1M); $I=\dfrac{2\pi(0.020)(3.0\times10^{-5})}{4\pi\times10^{-7}}=%s$ A (1A)' % sf(I, 2), '1M+1A'),
    P(1, 2, r'解釋為何導線要沿南北方向放置，而不是沿東西方向放置。', r'Explain why the wire is placed along north–south rather than east–west.',
      r'導線沿南北方向時，其磁場在指南針處指向東西，與地磁場垂直，指南針會偏轉；若沿東西方向，導線磁場沿南北方向，只改變合磁場大小，指南針不偏轉。',
      r'With the wire along north–south, its field at the compass is east–west, perpendicular to the Earth’s field, so the compass is deflected. Along east–west, the wire’s field would be along north–south and would only change the size of the resultant field, so no deflection would be seen.', '1')])

# WQ8 中：B–1/r 圖
I = 4.0
xs = [20, 40, 60, 80, 100]
ys = [K * I * x * 1e6 for x in xs]
assert [sf(y, 2) for y in ys] == ['16', '32', '48', '64', '80']
r50 = K * I / 50e-6
sq(2, r'下圖顯示一條長直導線的電流在不同距離 $r$ 處所產生的磁場強度 $B$ 對 $\dfrac{1}{r}$ 的線圖。導線中的電流保持不變。' + MUZ,
   r'The figure shows the graph of the magnetic field strength $B$ due to the current in a long straight wire against $\dfrac{1}{r}$, where $r$ is the distance from the wire. The current in the wire is kept constant.' + MUE,
   [P(1, 2, r'線圖顯示 $B$ 與 $r$ 有甚麼關係？', r'What relationship between $B$ and $r$ does the graph show?',
      r'線圖是一條穿過原點的直線，所以 $B\propto\dfrac{1}{r}$（$B$ 與 $r$ 成反比）。', r'The graph is a straight line through the origin, so $B\propto\dfrac{1}{r}$ ($B$ is inversely proportional to $r$).', '1'),
    P(2, 3, r'由線圖的斜率求導線中的電流。', r'Use the slope of the graph to find the current in the wire.',
      r'斜率 $=\dfrac{80\times10^{-6}}{100}=8.0\times10^{-7}$ T m $=\dfrac{\mu_0 I}{2\pi}$（1M）；$I=\dfrac{8.0\times10^{-7}}{2\times10^{-7}}=%s$ A（1A）' % sf(I, 2),
      r'Slope $=\dfrac{80\times10^{-6}}{100}=8.0\times10^{-7}$ T m $=\dfrac{\mu_0 I}{2\pi}$ (1M); $I=\dfrac{8.0\times10^{-7}}{2\times10^{-7}}=%s$ A (1A)' % sf(I, 2), '1M+1A'),
    P(1, 2, r'在距離導線多遠處，磁場強度為 50 $\mu$T？', r'At what distance from the wire is the field strength 50 $\mu$T?',
      r'由線圖，$\dfrac{1}{r}=62.5$ m$^{-1}$，$r=%s$ m $=%s$ cm' % (sf(r50, 2), sf(r50 * 100, 2)), r'From the graph, $\dfrac{1}{r}=62.5$ m$^{-1}$, $r=%s$ m $=%s$ cm' % (sf(r50, 2), sf(r50 * 100, 2)), '1')],
   fig=graph(10, 8, 0.6, (2, 10), (2, 10), r'$\dfrac{1}{r}$ / m$^{-1}$', r'$B$ / $\mu$T', line=(0, 0, 100, 80), pts=list(zip(xs, ys))))

# WQ9 難：兩次量度求 r 和 I
B1, ratio, dd = 40e-6, 0.6, 3.0
rP = ratio * dd / (1 - ratio)
I = B1 * rP / 100 / K
assert abs(rP - 4.5) < 1e-9
sq(3, r'一條長直導線的電流在其附近一點 P 所產生的磁場強度為 40 $\mu$T。在 P 點再沿垂直於導線的方向遠離導線 3.0 cm 的一點 Q，電流所產生的磁場強度是 P 點的 0.60 倍。' + MUZ,
   r'The magnetic field strength due to the current in a long straight wire is 40 $\mu$T at a point P near the wire. At point Q, 3.0 cm farther from the wire than P along a line perpendicular to the wire, the field strength due to the current is 0.60 times that at P.' + MUE,
   [P(2, 3, r'證明 P 與導線的距離為 4.5 cm。', r'Show that the distance of P from the wire is 4.5 cm.',
      r'$B\propto\dfrac{1}{r}$：$\dfrac{r}{r+3.0}=0.60$（1M）；$r=0.60r+1.8$，$r=4.5$ cm（1）',
      r'$B\propto\dfrac{1}{r}$: $\dfrac{r}{r+3.0}=0.60$ (1M); $r=0.60r+1.8$, $r=4.5$ cm (1)', '1M+1'),
    P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
      r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.045)(40\times10^{-6})}{4\pi\times10^{-7}}$（1M）$=%s$ A（1A）' % sf(I, 2),
      r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.045)(40\times10^{-6})}{4\pi\times10^{-7}}$ (1M) $=%s$ A (1A)' % sf(I, 2), '1M+1A'),
    P(1, 2, r'在導線另一方、與導線相距 9.0 cm 的一點，磁場強度是多少？磁場方向與 P 點的相比有何不同？', r'What is the field strength at a point on the other side of the wire, 9.0 cm from it? How does the field direction compare with that at P?',
      r'$40\times\dfrac{4.5}{9.0}=%s\ \mu$T，方向與 P 點的相反。' % sf(40 * 4.5 / 9, 2), r'$40\times\dfrac{4.5}{9.0}=%s\ \mu$T; the direction is opposite to that at P.' % sf(40 * 4.5 / 9, 2), '1')])

# WQ10 難：指南針偏轉角
BE, r1, th = 4.0e-5, 0.04, 35
Bw = BE * math.tan(math.radians(th))
I = Bw * r1 / K
th2 = math.degrees(math.atan(math.tan(math.radians(th)) / 2))
sq(3, r'一條豎直的長直導線穿過一張水平卡紙。一個小指南針放在卡紙上導線正北面 4.0 cm 處。導線未通電時，指南針指向北。導線通電後，指南針轉動，並靜止於北偏西 $35^\circ$。地球磁場的水平分量為 $4.0\times10^{-5}$ T。' + MUZ,
   r'A long straight vertical wire passes through a horizontal card. A small compass is placed on the card 4.0 cm due north of the wire. With no current, the compass points north. When the current is switched on, the compass turns and comes to rest pointing N $35^\circ$ W. The horizontal component of the Earth’s magnetic field is $4.0\times10^{-5}$ T.' + MUE,
   [P(2, 3, r'導線電流在指南針處所產生的磁場指向哪方？由此推斷導線中電流的方向。', r'In which direction is the field due to the wire at the compass? Hence deduce the direction of the current in the wire.',
      r'合磁場偏向西，所以導線磁場指向西（1）。在導線北面磁場指向西，俯視時磁場線沿逆時針方向，所以電流向上（1）。',
      r'The resultant is turned towards west, so the wire’s field points west (1). A west-pointing field on the north side means anticlockwise field lines seen from above, so the current flows upwards (1).', '1+1'),
    P(2, 3, r'計算導線中的電流。', r'Calculate the current in the wire.',
      r'$B_w=B_E\tan35^\circ=%s$ T（1M）；$I=\dfrac{2\pi rB_w}{\mu_0}=\dfrac{2\pi(0.040)(%s)}{4\pi\times10^{-7}}=%s$ A（1A）' % (sci(Bw), sci(Bw), sf(I, 2)),
      r'$B_w=B_E\tan35^\circ=%s$ T (1M); $I=\dfrac{2\pi rB_w}{\mu_0}=\dfrac{2\pi(0.040)(%s)}{4\pi\times10^{-7}}=%s$ A (1A)' % (sci(Bw), sci(Bw), sf(I, 2)), '1M+1A'),
    P(1, 2, r'若把指南針移到導線正北面 8.0 cm 處，指南針會靜止於哪個方向？', r'If the compass is moved to 8.0 cm due north of the wire, in which direction will it come to rest?',
      r'$B_w$ 減半，$\tan\theta=\dfrac{\tan35^\circ}{2}$，$\theta=%s^\circ$，即北偏西 $%s^\circ$' % (sf(th2, 2), sf(th2, 2)),
      r'$B_w$ is halved: $\tan\theta=\dfrac{\tan35^\circ}{2}$, $\theta=%s^\circ$, i.e. N $%s^\circ$ W' % (sf(th2, 2), sf(th2, 2)), '1')])
assert cmpd(Bf([X(0, 0, 1, 1)], (0, 4, 0))) == 'W'

# ---------------- wire S ----------------
I, r = 12, 0.030
s(1, 2, 3, r'一條長直導線載有 12 A 的電流。計算在距離導線 3.0 cm 處，電流所產生的磁場強度。' + MUZ,
  r'A long straight wire carries a current of 12 A. Calculate the magnetic field strength due to the current at 3.0 cm from the wire.' + MUE,
  r'$B=%s$（1M）$=%s$ T（1A）' % (SUB('12', '0.030'), sci(K * I / r)), r'$B=%s$ (1M) $=%s$ T (1A)' % (SUB('12', '0.030'), sci(K * I / r)))

Bv, r = 2.5e-5, 0.040
s(1, 2, 3, r'在距離一條長直導線 4.0 cm 處，導線電流所產生的磁場強度為 $2.5\times10^{-5}$ T。計算導線中的電流。' + MUZ,
  r'The magnetic field strength due to the current in a long straight wire is $2.5\times10^{-5}$ T at 4.0 cm from the wire. Calculate the current in the wire.' + MUE,
  r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.040)(2.5\times10^{-5})}{4\pi\times10^{-7}}$（1M）$=%s$ A（1A）' % sf(Bv * r / K, 2),
  r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(0.040)(2.5\times10^{-5})}{4\pi\times10^{-7}}$ (1M) $=%s$ A (1A)' % sf(Bv * r / K, 2))

I, h, BE = 720, 9.0, 5.0e-5
B = K * I / h
s(2, 3, 4, r'一條直流架空電纜載有 720 A 的電流，離地面 9.0 m。計算電纜電流在電纜正下方地面所產生的磁場強度，並以百分比表示它是地球磁場（$5.0\times10^{-5}$ T）的多少。' + MUZ,
  r'An overhead d.c. cable carries a current of 720 A at 9.0 m above the ground. Calculate the field strength due to the cable on the ground directly below it, and express it as a percentage of the Earth’s magnetic field ($5.0\times10^{-5}$ T).' + MUE,
  r'$B=%s$（1M）$=%s$ T（1A）；$\dfrac{%s}{5.0\times10^{-5}}\times100\%%=%s\%%$（1A）' % (SUB('720', '9.0'), sci(B), sci(B), sf(B / BE * 100, 2)),
  r'$B=%s$ (1M) $=%s$ T (1A); $\dfrac{%s}{5.0\times10^{-5}}\times100\%%=%s\%%$ (1A)' % (SUB('720', '9.0'), sci(B), sci(B), sf(B / BE * 100, 2)))

I = 6.0
B15 = K * I / 0.015
r2 = K * I / 2.0e-5
s(2, 3, 4, r'一條長直導線載有 6.0 A 的電流。(i) 計算距離導線 1.5 cm 處的磁場強度。(ii) 在距離導線多遠處，磁場強度為 $2.0\times10^{-5}$ T？' + MUZ,
  r'A long straight wire carries a current of 6.0 A. (i) Calculate the field strength at 1.5 cm from the wire. (ii) At what distance from the wire is the field strength $2.0\times10^{-5}$ T?' + MUE,
  r'(i) $B=%s=%s$ T（1M+1A）\\(ii) $B\propto\dfrac{1}{r}$，磁場變為 $\dfrac{1}{4}$，$r=4\times1.5=%s$ cm（1A）' % (SUB('6.0', '0.015'), sci(B15), sf(r2 * 100, 2)),
  r'(i) $B=%s=%s$ T (1M+1A)\\(ii) $B\propto\dfrac{1}{r}$; the field becomes $\dfrac{1}{4}$, so $r=4\times1.5=%s$ cm (1A)' % (SUB('6.0', '0.015'), sci(B15), sf(r2 * 100, 2)))

B31 = K * 5.0 / 0.010
r31 = K * 5.0 / 2.0e-5
assert abs(B31 - 1.0e-4) < 1e-15 and abs(r31 - 0.050) < 1e-12
s(2, 3, 4, r'一個直流電路裝有一個 5 A 的保險絲，電流超過 5.0 A 時保險絲便會熔斷。電路中有一段導線可當作長直導線。(i) 求電流在距離這段導線 1.0 cm 處所能產生的最大磁場強度。(ii) 在距離導線多遠以外，電流所產生的磁場強度必定小於 $2.0\times10^{-5}$ T？' + MUZ,
  r'A d.c. circuit is fitted with a 5 A fuse, which blows when the current exceeds 5.0 A. A section of wire in the circuit can be treated as a long straight wire. (i) Find the maximum field strength that the current can produce at 1.0 cm from this wire. (ii) Beyond what distance from the wire must the field strength due to the current be less than $2.0\times10^{-5}$ T?' + MUE,
  r'(i) 最大電流 5.0 A：$B=%s=%s$ T（1M+1A）\\(ii) $r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(5.0)}{2\pi(2.0\times10^{-5})}=%s$ m，即 %s cm 以外（1A）' % (SUB('5.0', '0.010'), sci(B31), sf(r31, 2), sf(r31 * 100, 2)),
  r'(i) Maximum current 5.0 A: $B=%s=%s$ T (1M+1A)\\(ii) $r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(5.0)}{2\pi(2.0\times10^{-5})}=%s$ m, i.e. beyond %s cm (1A)' % (SUB('5.0', '0.010'), sci(B31), sf(r31, 2), sf(r31 * 100, 2)))

I, BE = 6.0, 4.0e-5
r = K * I / BE
assert cmpd(Bf([X(0, 0, 1, 1)], (-1, 0, 0))) == 'S'
s(2, 3, 4, r'一條豎直的長直導線載有 6.0 A 向上的電流。地球磁場的水平分量為 $4.0\times10^{-5}$ T，指向北。求水平合磁場為零的點與導線的距離，並指出該點在導線的哪一面。' + MUZ,
  r'A long straight vertical wire carries an upward current of 6.0 A. The horizontal component of the Earth’s magnetic field is $4.0\times10^{-5}$ T, pointing north. Find the distance from the wire of the point where the resultant horizontal field is zero, and state on which side of the wire it lies.' + MUE,
  r'$\dfrac{\mu_0 I}{2\pi r}=B_E$，$r=\dfrac{(4\pi\times10^{-7})(6.0)}{2\pi(4.0\times10^{-5})}$（1M）$=%s$ m（1A）；在導線正西面（該處導線磁場指向南）（1A）' % sf(r, 2),
  r'$\dfrac{\mu_0 I}{2\pi r}=B_E$, $r=\dfrac{(4\pi\times10^{-7})(6.0)}{2\pi(4.0\times10^{-5})}$ (1M) $=%s$ m (1A); due west of the wire (where the wire’s field points south) (1A)' % sf(r, 2))

BE, d = 3.5e-5, 0.025
Bw = BE * math.tan(math.radians(40))
I = Bw * d / K
s(3, 3, 4, r'一個指南針放在一條南北走向的水平長直導線正下方 2.5 cm 處。導線通電後，指南針由指向北轉至北偏西 $40^\circ$。地球磁場的水平分量為 $3.5\times10^{-5}$ T。計算導線中的電流。' + MUZ,
  r'A compass is placed 2.5 cm directly below a long straight horizontal wire running north–south. When the current is switched on, the compass turns from north to N $40^\circ$ W. The horizontal component of the Earth’s magnetic field is $3.5\times10^{-5}$ T. Calculate the current in the wire.' + MUE,
  r'$B_w=B_E\tan40^\circ=%s$ T（1M）；$I=\dfrac{2\pi rB_w}{\mu_0}=\dfrac{2\pi(0.025)(%s)}{4\pi\times10^{-7}}$（1M）$=%s$ A（1A）' % (sci(Bw, 3), sci(Bw, 3), sf(I, 2)),
  r'$B_w=B_E\tan40^\circ=%s$ T (1M); $I=\dfrac{2\pi rB_w}{\mu_0}=\dfrac{2\pi(0.025)(%s)}{4\pi\times10^{-7}}$ (1M) $=%s$ A (1A)' % (sci(Bw, 3), sci(Bw, 3), sf(I, 2)))


# =====================================================================
#  兩導線的合磁場（combine）：MC 33、SQ 20、S 13
# =====================================================================
T = 'combine'
SYM = {1: 'out', -1: 'in'}


def tw(sx, sy, Ix, Iy, d):
    """X 在 0、Y 在 d（cm），s=+1 出紙。"""
    return [X(0, 0, sx, Ix), X(d, 0, sy, Iy)]


# C-MC1 易：同向等電流，中點
B = Bf(tw(-1, -1, 1, 1, 4), (2, 0, 0))
assert mag(B) < 1e-15
mc(1, r'下圖中，兩條平行長直導線 X 和 Y 垂直於紙面，載有大小相等、方向都是入紙的電流。M 是 XY 的中點。M 點的合磁場為何？',
   r'In the figure, two parallel long straight wires X and Y are perpendicular to the paper and carry equal currents, both into the paper. M is the mid-point of XY. What is the resultant magnetic field at M?',
   ('零', 'zero'), [('向上', 'upwards'), ('向下', 'downwards'), ('向右', 'to the right')], 'A',
   r'X 在 M 點（X 右方）的磁場向下；Y 在 M 點（Y 左方）的磁場向上。兩者距離相等、電流相等，大小相同、方向相反，合磁場為零。',
   r'At M (to the right of X) the field due to X is downwards; at M (to the left of Y) the field due to Y is upwards. With equal currents and equal distances, they are equal and opposite, so the resultant is zero.',
   fig=two([(0, 'in'), (4, 'in')], 0, pts=[(2, 0, 'M', 'above')]))

# C-MC2 易：反向等電流，中點方向
B = Bf(tw(1, -1, 1, 1, 4), (2, 0, 0))
assert dn(B) == 'up'
mc(1, r'下圖中，兩條平行長直導線 X 和 Y 垂直於紙面，載有大小相等的電流：X 的電流出紙，Y 的電流入紙。M 是 XY 的中點。M 點的合磁場方向為何？',
   r'In the figure, two parallel long straight wires X and Y are perpendicular to the paper and carry equal currents: out of the paper in X and into the paper in Y. M is the mid-point of XY. What is the direction of the resultant field at M?',
   DW['up'], [DW['down'], DW['right'], ('合磁場為零', 'The resultant field is zero')], 'B',
   r'X（出紙）的磁場線沿逆時針方向，在 X 右方向上；Y（入紙）的磁場線沿順時針方向，在 Y 左方也向上。兩者同向相加，合磁場向上。D：只有電流同向時中點的合磁場才為零。',
   r'X (out) gives anticlockwise field lines, upwards to the right of X; Y (in) gives clockwise field lines, also upwards to the left of Y. They add, so the resultant is upwards. D: the mid-point field is zero only for currents in the same direction.',
   fig=two([(0, 'out'), (4, 'in')], 0, pts=[(2, 0, 'M', 'above')]))

# C-MC3 易：同向電流零點在哪
mc(1, r'兩條平行長直導線載有方向相同的電流。在垂直於導線、並穿過兩導線的直線上，合磁場可能在哪裏為零？',
   r'Two parallel long straight wires carry currents in the same direction. On the line perpendicular to the wires and passing through both of them, where may the resultant field be zero?',
   ('兩導線之間', 'between the two wires'),
   [('兩導線外面，在電流較大的一方', 'outside the wires, on the side of the larger current'),
    ('兩導線外面，兩方都有', 'outside the wires, on both sides'),
    ('這條直線上沒有合磁場為零的點', 'nowhere on this line')], 'C',
   r'電流同向時，兩導線之間的兩個磁場方向相反，所以零點在兩導線之間；在兩導線外面，兩個磁場同向相加，不會為零。',
   r'For currents in the same direction, the two fields are opposite between the wires, so the neutral point lies between them. Outside the wires the two fields are in the same direction and add, so they cannot cancel.')

# C-MC4 易：各 10 μT，反向
mc(1, r'兩條平行長直導線載有大小相等、方向相反的電流。在兩導線連線的中點，每條導線各自產生的磁場強度為 10 $\mu$T。中點的合磁場強度是多少？',
   r'Two parallel long straight wires carry equal currents in opposite directions. At the mid-point of the line joining them, the field strength due to each wire alone is 10 $\mu$T. What is the resultant field strength at the mid-point?',
   r'20 $\mu$T', ['0', r'10 $\mu$T', r'40 $\mu$T'], 'C',
   r'電流反向時，兩導線在中點的磁場方向相同，合磁場 $=10+10=20\ \mu$T。A：是電流同向時的答案；D：多乘了 2。',
   r'For opposite currents the two fields at the mid-point are in the same direction, so the resultant is $10+10=20\ \mu$T. A: this is for currents in the same direction; D: an extra factor of 2.')

# C-MC5 易：同向，Y 右方一點
B = Bf(tw(-1, -1, 1, 1, 4), (6, 0, 0))
assert dn(B) == 'down'
mc(1, r'下圖中，兩條平行長直導線 X 和 Y 垂直於紙面，都載有入紙的電流。P 在 Y 的右方。P 點的合磁場方向為何？',
   r'In the figure, two parallel long straight wires X and Y are perpendicular to the paper and both carry currents into the paper. P is to the right of Y. What is the direction of the resultant field at P?',
   DW['down'], [DW['up'], DW['left'], ('合磁場為零', 'The resultant field is zero')], 'A',
   r'入紙電流的磁場線沿順時針方向，在導線右方向下。P 在兩條導線的右方，兩個磁場都向下，同向相加，合磁場向下，不會為零。',
   r'An into-paper current gives clockwise field lines, which point downwards to the right of the wire. P is to the right of both wires, so both fields are downwards and add; the resultant is downwards and cannot be zero.',
   fig=two([(0, 'in'), (3, 'in')], 0, pts=[(5, 0, 'P', 'above')]))

# C-MC6 易：I_X > I_Y 同向，零點較近 Y
mc(1, r'兩條平行長直導線 X 和 Y 載有方向相同的電流，X 的電流比 Y 的大。兩導線之間有一點 N 的合磁場為零。N 的位置在哪裏？',
   r'Two parallel long straight wires X and Y carry currents in the same direction. The current in X is larger than that in Y. Between the wires there is a point N where the resultant field is zero. Where is N?',
   ('較接近 Y', 'nearer to Y'), [('較接近 X', 'nearer to X'), ('在 XY 的中點', 'at the mid-point of XY'), ('不能確定，要知道兩導線的距離', 'cannot be decided without the separation of the wires')], 'B',
   r'在 N 點 $\dfrac{I_X}{r_X}=\dfrac{I_Y}{r_Y}$。$I_X>I_Y$，所以 $r_X>r_Y$，N 較接近電流較小的 Y。',
   r'At N, $\dfrac{I_X}{r_X}=\dfrac{I_Y}{r_Y}$. Since $I_X>I_Y$, $r_X>r_Y$, so N is nearer to Y, the wire with the smaller current.')

# C-MC7 易：紙面上兩條平行導線，電流同向，上方一點
w2 = [((0, 1, 0), (1, 0, 0), 1), ((0, -1, 0), (1, 0, 0), 1)]
assert dn(Bf(w2, (0, 2.5, 0))) == 'out'
mc(1, r'下圖中，兩條平行長直導線放在紙面上，都載有向右的電流。P 是紙面上位於兩條導線上方的一點。P 點的合磁場方向為何？',
   r'In the figure, two parallel long straight wires lie on the paper and both carry currents to the right. P is a point on the paper above both wires. What is the direction of the resultant field at P?',
   DW['out'], [DW['in'], DW['up'], ('合磁場為零', 'The resultant field is zero')], 'D',
   r'右手拇指指向右，兩條導線上方的磁場都是出紙，同向相加，所以合磁場出紙。A：方向錯（導線下方的磁場才是入紙）；B：磁場與紙面垂直，不在紙面上；C：P 在兩條導線的同一方，兩個磁場同向相加，不會抵消。',
   r'With the thumb to the right, the field above each wire is out of the paper. The two fields add, so the resultant is out of the paper. A: wrong direction (into the paper is below the wires); B: the field is perpendicular to the paper, not in it; C: P is on the same side of both wires, so the fields add and cannot cancel.',
   fig=PIC + wline(-2, 0.6, 2, 0.6, '$I$', 'above', 0.5) + wline(-2, -0.6, 2, -0.6, '$I$', 'below', 0.5) + pt(0.6, 1.6, 'P', 'right') + END)

# C-MC9 易：哪一點零
B = Bf(tw(1, 1, 1, 1, 4), (2, 0, 0))
assert mag(B) < 1e-15
mc(1, r'兩條平行長直導線 X 和 Y 垂直於紙面，載有大小相等、方向都是出紙的電流。P、Q、R 和 S 是在 XY 連線上的點（見下圖），R 是 XY 的中點。在哪一點合磁場為零？',
   r'Two parallel long straight wires X and Y are perpendicular to the paper and carry equal currents, both out of the paper. P, Q, R and S are points on the line XY (see figure). R is the mid-point of XY. At which point is the resultant field zero?',
   'R', ['P', 'Q', 'S'], 'C',
   r'電流同向時，零點在兩導線之間；電流相等，零點與兩導線等距，即中點 R。P 和 S 在兩導線外面，兩個磁場同向相加；Q 較接近 X，X 的磁場較強。',
   r'For currents in the same direction, the neutral point is between the wires; with equal currents it is equidistant from both, i.e. the mid-point R. At P and S (outside) the fields add; at Q (nearer X) the field of X is stronger.',
   fig=two([(0, 'out'), (4, 'out')], 0, pts=[(-1.5, 0, 'P', 'above'), (1.0, 0, 'Q', 'above'), (2, 0, 'R', 'above'), (5.5, 0, 'S', 'above')]))

# C-MC35 易：哪種安排令中點合磁場為零
mc(1, r'兩條平行長直導線相距一段距離。下列哪一種安排會令兩導線連線中點的合磁場為零？',
   r'Two parallel long straight wires are some distance apart. Which of the following arrangements gives a zero resultant field at the mid-point of the line joining them?',
   ('電流大小相等、方向相同', 'equal currents in the same direction'),
   [('電流大小相等、方向相反', 'equal currents in opposite directions'),
    ('電流大小不等、方向相同', 'unequal currents in the same direction'),
    ('電流大小不等、方向相反', 'unequal currents in opposite directions')], 'A',
   r'中點與兩導線等距。要合磁場為零，兩個磁場必須大小相等（電流相等）及方向相反（電流同向）。B：中點兩個磁場同向相加；C：大小不等；D：同向而且大小不等。',
   r'The mid-point is equidistant from the wires. For a zero resultant, the two fields must be equal in size (equal currents) and opposite in direction (currents in the same direction). B: the fields add at the mid-point; C: the fields are unequal; D: the fields add and are unequal.')

# C-MC10 中：反向電流中點數值
d, I = 0.08, 6.0
B1 = K * I / (d / 2)
assert abs(mag(Bf(tw(1, -1, I, I, 8), (4, 0, 0))) - 2 * B1) < 1e-12
mc(2, r'兩條平行長直導線相距 8.0 cm，各載有 6.0 A 的電流，方向相反。兩導線連線中點的合磁場強度是多少？' + MUZ,
   r'Two parallel long straight wires 8.0 cm apart each carry a current of 6.0 A in opposite directions. What is the resultant field strength at the mid-point of the line joining them?' + MUE,
   Tt(2 * B1), ['0', Tt(K * I / d), Tt(B1)], 'D',
   r'每條導線在中點：$B=%s=%s$ T。電流反向，兩者同向相加：$2B=%s$ T。A：是電流同向時的答案；B：誤用 $r=8.0$ cm；C：只計算了一條導線。' % (SUB('6.0', '0.040'), sci(B1), sci(2 * B1)),
   r'Each wire at the mid-point: $B=%s=%s$ T. The currents are opposite, so the fields add: $2B=%s$ T. A: for currents in the same direction; B: $r=8.0$ cm wrongly used; C: only one wire considered.' % (SUB('6.0', '0.040'), sci(B1), sci(2 * B1)))

# C-MC11 中：同向不等電流，零點
Ix, Iy, d = 4.0, 2.0, 12
x = d * Ix / (Ix + Iy)
assert mag(Bf(tw(-1, -1, Ix, Iy, d), (x, 0, 0))) < 1e-15
x_sq = d * math.sqrt(Ix) / (math.sqrt(Ix) + math.sqrt(Iy))
mc(2, r'兩條平行長直導線 X 和 Y 相距 12 cm，分別載有 4.0 A 和 2.0 A 的電流，方向相同。在 XY 連線上合磁場為零的點與 X 相距多遠？',
   r'Two parallel long straight wires X and Y, 12 cm apart, carry currents of 4.0 A and 2.0 A respectively in the same direction. How far from X is the point on line XY where the resultant field is zero?',
   sf(x, 2) + ' cm', [sf(d - x, 2) + ' cm', sf(d / 2, 2) + ' cm', sf(x_sq, 2) + ' cm'], 'B',
   r'零點在兩導線之間：$\dfrac{4.0}{x}=\dfrac{2.0}{12-x}$，$x=%s$ cm。A：是零點與 Y 的距離；C：誤以為零點在中點；D：誤用 $B\propto\dfrac{1}{r^2}$。' % sf(x, 2),
   r'The neutral point is between the wires: $\dfrac{4.0}{x}=\dfrac{2.0}{12-x}$, $x=%s$ cm. A: this is the distance from Y; C: the neutral point wrongly taken as the mid-point; D: $B\propto\dfrac{1}{r^2}$ wrongly used.' % sf(x, 2))

# C-MC12 中：反向不等電流，零點在外
Ix, Iy, d = 6.0, 2.0, 10
y = Iy * d / (Ix - Iy)
assert mag(Bf(tw(1, -1, Ix, Iy, d), (d + y, 0, 0))) < 1e-15
xin = d * Ix / (Ix + Iy)
mc(2, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 10 cm。X 載有 6.0 A 出紙的電流，Y 載有 2.0 A 入紙的電流（見下圖）。在 XY 連線上（包括延長線）合磁場為零的點在哪裏？',
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 10 cm apart. X carries a current of 6.0 A out of the paper and Y carries 2.0 A into the paper (see figure). Where is the point on line XY (including its extensions) at which the resultant field is zero?',
   ('Y 的右方 %s cm' % sf(y, 2), '%s cm to the right of Y' % sf(y, 2)),
   [('X 的左方 %s cm' % sf(y, 2), '%s cm to the left of X' % sf(y, 2)),
    ('X、Y 之間，與 X 相距 %s cm' % sf(xin, 2), 'between X and Y, %s cm from X' % sf(xin, 2)),
    ('Y 的右方 %s cm' % sf(d + y, 2), '%s cm to the right of Y' % sf(d + y, 2))], 'A',
   r'電流反向時，零點在兩導線外面、較接近電流較小的 Y 一方。設該點在 Y 右方 $y$：$\dfrac{6.0}{10+y}=\dfrac{2.0}{y}$，$y=%s$ cm。B：零點不會在電流較大的一方；C：是電流同向時的答案；D：%s cm 是該點與 X 的距離。' % (sf(y, 2), sf(d + y, 2)),
   r'For opposite currents the neutral point is outside the wires, on the side of the smaller current Y. Let it be $y$ to the right of Y: $\dfrac{6.0}{10+y}=\dfrac{2.0}{y}$, $y=%s$ cm. B: it cannot be on the side of the larger current; C: this would be for currents in the same direction; D: %s cm is its distance from X.' % (sf(y, 2), sf(d + y, 2)),
   fig=two([(0, 'out'), (3.5, 'in')], 0, dims=[(0, -0.6, 3.5, -0.6, '10 cm')]))

# C-MC13 中：同向，外點數值及方向
ws = tw(-1, -1, 5, 5, 6)
B = Bf(ws, (9, 0, 0))
assert dn(B) == 'down'
b1, b2 = K * 5 / 0.09, K * 5 / 0.03
mc(2, r'下圖中，兩條平行長直導線 X 和 Y 垂直於紙面，相距 6.0 cm，各載有 5.0 A 入紙的電流。P 在 XY 的延長線上，位於 Y 右方 3.0 cm。P 點的合磁場是多少？' + MUZ,
   r'In the figure, two parallel long straight wires X and Y, perpendicular to the paper and 6.0 cm apart, each carry a current of 5.0 A into the paper. P is on the extension of XY, 3.0 cm to the right of Y. What is the resultant field at P?' + MUE,
   ('%s，向下' % Tt(b1 + b2), '%s, downwards' % Tt(b1 + b2)),
   [('%s，向下' % Tt(b2 - b1), '%s, downwards' % Tt(b2 - b1)), ('%s，向上' % Tt(b1 + b2), '%s, upwards' % Tt(b1 + b2)), ('%s，向下' % Tt(b2), '%s, downwards' % Tt(b2))], 'D',
   r'X 在 P（$r=0.090$ m）：$%s$ T；Y 在 P（$r=0.030$ m）：$%s$ T。P 在兩導線右方，兩個磁場都向下，相加：$%s$ T，向下。A：誤把兩者相減；B：方向錯；C：只計算了 Y。' % (sci(b1), sci(b2), sci(b1 + b2)),
   r'X at P ($r=0.090$ m): $%s$ T; Y at P ($r=0.030$ m): $%s$ T. P is to the right of both wires, so both fields are downwards and add: $%s$ T, downwards. A: fields subtracted; B: wrong direction; C: only Y considered.' % (sci(b1), sci(b2), sci(b1 + b2)),
   fig=two([(0, 'in'), (3, 'in')], 0, pts=[(4.5, 0, 'P', 'above')], dims=[(0, -0.6, 3, -0.6, '6.0 cm'), (3, -0.6, 4.5, -0.6, '3.0 cm')]))

# C-MC14 中：反向，外點
ws = tw(1, -1, 5, 5, 6)
B = Bf(ws, (9, 0, 0))
assert dn(B) == 'down' and abs(mag(B) - (b2 - b1)) < 1e-12
mc(2, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 6.0 cm，各載有 5.0 A 的電流：X 出紙，Y 入紙。P 在 XY 的延長線上，位於 Y 右方 3.0 cm（X 在左、Y 在右）。P 點的合磁場是多少？' + MUZ,
   r'Two parallel long straight wires X and Y, perpendicular to the paper and 6.0 cm apart, each carry a current of 5.0 A: out of the paper in X and into the paper in Y. P is on the extension of XY, 3.0 cm to the right of Y (X on the left, Y on the right). What is the resultant field at P?' + MUE,
   ('%s，向下' % Tt(b2 - b1), '%s, downwards' % Tt(b2 - b1)),
   [('%s，向上' % Tt(b2 - b1), '%s, upwards' % Tt(b2 - b1)), ('%s，向下' % Tt(b1 + b2), '%s, downwards' % Tt(b1 + b2)), ('%s，向上' % Tt(b1), '%s, upwards' % Tt(b1))], 'C',
   r'X（出紙）在其右方的磁場向上：$%s$ T；Y（入紙）在其右方的磁場向下：$%s$ T。Y 較近，磁場較強，合磁場 $=%s$ T，向下。A：方向取了較弱的一方；B：誤把兩者相加；D：只計算了 X。' % (sci(b1), sci(b2), sci(b2 - b1)),
   r'X (out) gives an upward field to its right: $%s$ T; Y (in) gives a downward field to its right: $%s$ T. Y is nearer and its field is stronger, so the resultant is $%s$ T downwards. A: direction of the weaker field taken; B: fields added; D: only X considered.' % (sci(b1), sci(b2), sci(b2 - b1)))

# C-MC15 中：判斷題（反向電流）
mc(2, r'兩條平行長直導線 X 和 Y 載有方向相反的電流。下列哪些描述正確？\\(1) X 和 Y 之間沒有合磁場為零的點。\\(2) 在 XY 的中點，合磁場與 XY 連線垂直。\\(3) 若兩電流大小不等，XY 延長線上有一點合磁場為零，該點較接近電流較小的導線。',
   r'Two parallel long straight wires X and Y carry currents in opposite directions. Which of the following statements are correct?\\(1) There is no point between X and Y where the resultant field is zero.\\(2) At the mid-point of XY, the resultant field is perpendicular to the line XY.\\(3) If the currents are unequal, there is a point on the extension of XY where the resultant field is zero, and it is nearer to the wire with the smaller current.',
   st('123'), [st('12'), st('13'), st('23')], 'D',
   r'(1) 電流反向時，兩導線之間的兩個磁場同向相加，不會為零。(2) 每個磁場都與到導線的連線垂直，所以中點的合磁場與 XY 垂直。(3) 在外面兩個磁場反向；要大小相等，該點必須較接近電流較小的導線。',
   r'(1) For opposite currents, the two fields between the wires are in the same direction and add, so they cannot cancel. (2) Each field is perpendicular to the line to its wire, so the resultant at the mid-point is perpendicular to XY. (3) Outside, the fields are opposite; to be equal in size the point must be nearer to the wire with the smaller current.')

# C-MC16 中：紙面上兩平行導線，反向電流，中點
I, sep = 3.0, 0.10
w2 = [((0, 5, 0), (1, 0, 0), I), ((0, -5, 0), (-1, 0, 0), I)]
B = Bf(w2, (0, 0, 0))
assert dn(B) == 'in' and abs(mag(B) - 2 * K * I / 0.05) < 1e-12
Bm = mag(B)
mc(2, r'下圖中，兩條平行長直導線放在紙面上，相距 10 cm，各載有 3.0 A 的電流：上面的導線電流向右，下面的導線電流向左。M 是兩導線之間正中的一點。M 點的合磁場是多少？' + MUZ,
   r'In the figure, two parallel long straight wires lie on the paper 10 cm apart, each carrying a current of 3.0 A: to the right in the upper wire and to the left in the lower wire. M is the point midway between the wires. What is the resultant field at M?' + MUE,
   ('%s，入紙' % Tt(Bm), '%s, into the paper' % Tt(Bm)),
   [('%s，出紙' % Tt(Bm), '%s, out of the paper' % Tt(Bm)), ('零', 'zero'), ('%s，入紙' % Tt(Bm / 2), '%s, into the paper' % Tt(Bm / 2))], 'B',
   r'上面的導線（電流向右）在其下方的磁場入紙；下面的導線（電流向左）在其上方的磁場也入紙。每個 $=%s=%s$ T，合磁場 $=%s$ T，入紙。A：方向錯；C：誤以為兩個磁場抵消；D：只計算了一條導線。' % (SUB('3.0', '0.050'), sci(Bm / 2), sci(Bm)),
   r'The upper wire (current to the right) gives a field into the paper below it; the lower wire (current to the left) also gives a field into the paper above it. Each is $%s=%s$ T, so the resultant is $%s$ T into the paper. A: wrong direction; C: fields wrongly taken to cancel; D: only one wire considered.' % (SUB('3.0', '0.050'), sci(Bm / 2), sci(Bm)),
   fig=PIC + wline(-2.2, 1.0, 2.2, 1.0, '$I$', 'above', 0.5) + wline(2.2, -1.0, -2.2, -1.0, '$I$', 'below', 0.5)
   + pt(0, 0, 'M', 'right') + dim(-2.7, -1.0, -2.7, 1.0, '10 cm', 'left') + END)

# C-MC17 中：求 Y 的電流使 P 為零
Ix, rx, ry = 3.0, 2, 6
Iy = Ix * ry / rx
assert mag(Bf(tw(-1, -1, Ix, Iy, 8), (2, 0, 0))) < 1e-15
mc(2, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 8.0 cm。X 載有 3.0 A 入紙的電流。P 是 XY 上的一點，與 X 相距 2.0 cm。若 P 點的合磁場為零，Y 中的電流是多少？',
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 8.0 cm apart. X carries a current of 3.0 A into the paper. P is a point on XY, 2.0 cm from X. If the resultant field at P is zero, what is the current in Y?',
   ('%s A，入紙' % sf(Iy, 2), '%s A, into the paper' % sf(Iy, 2)),
   [('%s A，出紙' % sf(Iy, 2), '%s A, out of the paper' % sf(Iy, 2)), ('%s A，入紙' % sf(Ix * rx / ry, 2), '%s A, into the paper' % sf(Ix * rx / ry, 2)), ('%s A，出紙' % sf(Ix * rx / ry, 2), '%s A, out of the paper' % sf(Ix * rx / ry, 2))], 'A',
   r'P 在兩導線之間，要合磁場為零，兩個磁場須反向，所以 Y 的電流與 X 同向（入紙）。$\dfrac{3.0}{2.0}=\dfrac{I_Y}{6.0}$，$I_Y=%s$ A。C、D：比例倒轉；B：方向錯，兩導線之間的磁場會相加。' % sf(Iy, 2),
   r'P is between the wires, so the two fields must be opposite: Y’s current is in the same direction as X’s (into the paper). $\dfrac{3.0}{2.0}=\dfrac{I_Y}{6.0}$, $I_Y=%s$ A. C, D: ratio inverted; B: wrong direction, the fields between the wires would add.' % sf(Iy, 2))

# C-MC18 中：使延長線上一點為零的電流
Ix, d, R = 2.0, 10, 15
Iy = Ix * (R - d) / R
ws = tw(1, -1, Ix, Iy, d)
assert mag(Bf(ws, (R, 0, 0))) < 1e-15
mc(2, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 10 cm。X 載有 2.0 A 出紙的電流。R 在 XY 的延長線上，位於 Y 外側，與 X 相距 15 cm。若 R 點的合磁場為零，Y 中的電流是多少？',
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 10 cm apart. X carries a current of 2.0 A out of the paper. R is on the extension of XY beyond Y, 15 cm from X. If the resultant field at R is zero, what is the current in Y?',
   ('%s A，入紙' % sf(Iy, 2), '%s A, into the paper' % sf(Iy, 2)),
   [('%s A，出紙' % sf(Iy, 2), '%s A, out of the paper' % sf(Iy, 2)),
    ('%s A，入紙' % sf(Ix * d / R, 2), '%s A, into the paper' % sf(Ix * d / R, 2)),
    ('%s A，入紙' % sf(Ix * R / (R - d), 2), '%s A, into the paper' % sf(Ix * R / (R - d), 2))], 'B',
   r'R 在兩導線外面，要兩個磁場反向，Y 的電流須與 X 反向（入紙）。R 與 Y 相距 5 cm：$\dfrac{2.0}{15}=\dfrac{I_Y}{5}$，$I_Y=%s$ A。A：方向錯；C：誤用 XY 的距離 10 cm；D：比例倒轉。' % sf(Iy, 2),
   r'R is outside the wires, so the two fields must be opposite: Y’s current is opposite to X’s (into the paper). R is 5 cm from Y: $\dfrac{2.0}{15}=\dfrac{I_Y}{5}$, $I_Y=%s$ A. A: wrong direction; C: the separation 10 cm wrongly used; D: ratio inverted.' % sf(Iy, 2))

# C-MC19 中：同向與反向的中點磁場之比
mc(2, r'兩條平行長直導線分別載有電流 $3I$ 和 $I$。若兩電流方向相同，兩導線連線中點的合磁場強度為 $B_1$；若把電流 $I$ 反向，中點的合磁場強度為 $B_2$。$B_1:B_2$ 是多少？',
   r'Two parallel long straight wires carry currents $3I$ and $I$. When the currents are in the same direction, the resultant field strength at the mid-point of the line joining them is $B_1$. When the current $I$ is reversed, the resultant field strength at the mid-point is $B_2$. What is $B_1:B_2$?',
   '1 : 2', ['2 : 1', '1 : 3', '1 : 4'], 'D',
   r'中點與兩導線等距，$B\propto$ 電流。同向時兩磁場反向：$B_1\propto 3I-I=2I$；反向時兩磁場同向：$B_2\propto 3I+I=4I$。$B_1:B_2=2:4=1:2$。A：比例倒轉；B：只取了電流之比；C：誤把 $B_1\propto I$。',
   r'The mid-point is equidistant from the wires, so $B\propto$ current. Same direction: the fields are opposite, $B_1\propto 3I-I=2I$; opposite currents: the fields add, $B_2\propto 3I+I=4I$. $B_1:B_2=2:4=1:2$. A: ratio inverted; B: only the ratio of currents taken; C: $B_1\propto I$ wrongly assumed.')

# C-MC24 中：由中點移向 X
mc(2, r'兩條平行長直導線 X 和 Y 載有大小相等、方向相同的電流。一點 P 由 XY 的中點開始，沿 XY 慢慢移向 X（未到達 X）。P 點的合磁場強度如何改變？',
   r'Two parallel long straight wires X and Y carry equal currents in the same direction. A point P starts at the mid-point of XY and moves slowly along XY towards X (without reaching X). How does the resultant field strength at P change?',
   ('由零開始，不斷增大', 'It starts from zero and keeps increasing.'),
   [('由最大值開始，不斷減小', 'It starts from a maximum and keeps decreasing.'),
    ('一直保持為零', 'It stays at zero.'),
    ('先增大，然後減小至零', 'It first increases and then decreases to zero.')], 'C',
   r'中點的兩個磁場大小相等、方向相反，合磁場為零。移向 X 時，X 的磁場增大、Y 的磁場減小，兩者之差不斷增大，所以合磁場由零開始不斷增大。',
   r'At the mid-point the two fields are equal and opposite, so the resultant is zero. Moving towards X, the field of X increases and that of Y decreases, so their difference keeps increasing: the resultant rises from zero.')

# C-MC26 中：兩導線之間非中點
ws = tw(-1, 1, 4.0, 2.0, 10)
B = Bf(ws, (4, 0, 0))
bx, by = K * 4.0 / 0.04, K * 2.0 / 0.06
assert dn(B) == 'down' and abs(mag(B) - bx - by) < 1e-12
mc(2, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 10 cm，X 在左、Y 在右。X 載有 4.0 A 入紙的電流，Y 載有 2.0 A 出紙的電流。P 在 XY 上，與 X 相距 4.0 cm。P 點的合磁場是多少？' + MUZ,
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 10 cm apart, with X on the left and Y on the right. X carries 4.0 A into the paper and Y carries 2.0 A out of the paper. P is on XY, 4.0 cm from X. What is the resultant field at P?' + MUE,
   ('%s，向下' % Tt(bx + by), '%s, downwards' % Tt(bx + by)),
   [('%s，向下' % Tt(bx - by), '%s, downwards' % Tt(bx - by)), ('%s，向上' % Tt(bx + by), '%s, upwards' % Tt(bx + by)), ('%s，向下' % Tt(bx), '%s, downwards' % Tt(bx))], 'B',
   r'X（入紙）在其右方的磁場向下：$%s$ T；Y（出紙）在其左方的磁場也向下：$\dfrac{(4\pi\times10^{-7})(2.0)}{2\pi(0.060)}=%s$ T。合磁場 $=%s$ T，向下。A：誤把兩者相減；C：方向錯；D：只計算了 X。' % (sci(bx), sci(by), sci(bx + by)),
   r'X (in) gives a downward field to its right: $%s$ T; Y (out) gives a downward field to its left as well: $\dfrac{(4\pi\times10^{-7})(2.0)}{2\pi(0.060)}=%s$ T. Resultant $=%s$ T, downwards. A: fields subtracted; C: wrong direction; D: only X considered.' % (sci(bx), sci(by), sci(bx + by)),
   fig=two([(0, 'in'), (5, 'out')], 0, pts=[(2, 0, 'P', 'above')], dims=[(0, -0.6, 2, -0.6, '4.0 cm'), (0, -1.2, 5, -1.2, '10 cm')]))

# C-MC27 中：距離減半
mc(2, r'兩條平行長直導線載有大小相等、方向相反的電流，兩導線連線中點的合磁場強度為 $B_0$。若電流不變，把兩導線的距離減半，新的中點合磁場強度是多少？',
   r'Two parallel long straight wires carry equal currents in opposite directions. The resultant field strength at the mid-point of the line joining them is $B_0$. If the currents are unchanged and the separation of the wires is halved, what is the new resultant field strength at the mid-point?',
   r'$2B_0$', [r'$\dfrac{B_0}{2}$', r'$B_0$', r'$4B_0$'], 'D',
   r'中點與每條導線的距離也減半，$B\propto\dfrac{1}{r}$，每個磁場加倍，合磁場也加倍：$2B_0$。A：比例倒轉；B：誤以為與距離無關；C：誤用 $\dfrac{1}{r^2}$。',
   r'The distance from the mid-point to each wire is also halved. Since $B\propto\dfrac{1}{r}$, each field doubles and so does the resultant: $2B_0$. A: ratio inverted; B: wrongly taken as independent of distance; C: $\dfrac{1}{r^2}$ wrongly used.')

# C-MC28 中：增加 I_Y，零點移動
mc(2, r'兩條平行長直導線 X 和 Y 載有方向相同的電流，兩者之間有一點 N 的合磁場為零。若只增加 Y 中的電流，N 會怎樣移動？',
   r'Two parallel long straight wires X and Y carry currents in the same direction, and there is a point N between them where the resultant field is zero. If only the current in Y is increased, how will N move?',
   ('移向 X', 'towards X'), [('移向 Y', 'towards Y'), ('不動', 'It does not move.'), ('移到兩導線外面', 'to a position outside the wires')], 'A',
   r'在 N 點 $\dfrac{I_X}{r_X}=\dfrac{I_Y}{r_Y}$。$I_Y$ 增大後，在原來的 N 點 Y 的磁場較強，零點要移到較遠離 Y、較接近 X 的地方。D：電流同向時兩導線外面的磁場相加，零點一定在兩導線之間。',
   r'At N, $\dfrac{I_X}{r_X}=\dfrac{I_Y}{r_Y}$. When $I_Y$ increases, Y’s field at the old N becomes stronger, so the neutral point moves farther from Y, i.e. towards X. D: outside the wires the fields add for currents in the same direction, so N must stay between the wires.')

# C-MC36 中：紙面上兩條豎直導線，P 在右方
w2 = [((0, 0, 0), (0, 1, 0), 3.0), ((4, 0, 0), (0, 1, 0), 3.0)]
B = Bf(w2, (6, 0, 0))
b1, b2 = K * 3 / 0.06, K * 3 / 0.02
assert dn(B) == 'in' and abs(mag(B) - b1 - b2) < 1e-12
mc(2, r'下圖中，兩條平行長直導線放在紙面上，各載有 3.0 A 向上的電流。P 是紙面上的一點，在右邊導線的右方 2.0 cm、左邊導線的右方 6.0 cm。P 點的合磁場是多少？' + MUZ,
   r'In the figure, two parallel long straight wires lie on the paper, each carrying an upward current of 3.0 A. P is a point on the paper, 2.0 cm to the right of the right-hand wire and 6.0 cm to the right of the left-hand wire. What is the resultant field at P?' + MUE,
   ('%s，入紙' % Tt(b1 + b2), '%s, into the paper' % Tt(b1 + b2)),
   [('%s，入紙' % Tt(b2 - b1), '%s, into the paper' % Tt(b2 - b1)), ('%s，出紙' % Tt(b1 + b2), '%s, out of the paper' % Tt(b1 + b2)), ('%s，入紙' % Tt(b2), '%s, into the paper' % Tt(b2))], 'C',
   r'電流向上時，導線右方的磁場入紙。P 在兩條導線右方，兩個磁場都入紙：$%s+%s=%s$ T。A：誤把兩者相減；B：方向錯；D：只計算了較近的導線。' % (sci(b1), sci(b2), sci(b1 + b2)),
   r'For an upward current the field to the right of the wire is into the paper. P is to the right of both wires, so both fields are into the paper: $%s+%s=%s$ T. A: fields subtracted; B: wrong direction; D: only the nearer wire considered.' % (sci(b1), sci(b2), sci(b1 + b2)),
   fig=PIC + wline(0, -1.5, 0, 1.5, '$I$', 'left', 0.6) + wline(3.0, -1.5, 3.0, 1.5, '$I$', 'left', 0.6) + pt(4.5, 0, 'P', 'right')
   + dim(3.0, -1.0, 4.5, -1.0, '2.0 cm') + dim(0, -1.9, 4.5, -1.9, '6.0 cm') + END)

# C-MC37 中：由零點求距離
Ia, Ib, ra = 2.0, 6.0, 3.0
d = ra + ra * Ib / Ia
assert mag(Bf(tw(1, 1, Ia, Ib, d), (ra, 0, 0))) < 1e-15
mc(2, r'兩條平行長直導線 X 和 Y 分別載有 2.0 A 和 6.0 A 的電流，方向相同。在 XY 上與 X 相距 3.0 cm 的一點，兩電流所產生的合磁場為零。兩導線的距離是多少？',
   r'Two parallel long straight wires X and Y carry currents of 2.0 A and 6.0 A respectively in the same direction. The resultant field due to the two currents is zero at a point on XY 3.0 cm from X. What is the separation of the wires?',
   sf(d, 2) + ' cm', [sf(d - ra, 2) + ' cm', sf(ra + ra * Ia / Ib, 2) + ' cm', sf(2 * ra, 2) + ' cm'], 'B',
   r'$\dfrac{2.0}{3.0}=\dfrac{6.0}{r_Y}$，$r_Y=9.0$ cm，所以距離 $=3.0+9.0=%s$ cm。A：只是該點與 Y 的距離；C：比例倒轉；D：誤以為該點是中點。' % sf(d, 2),
   r'$\dfrac{2.0}{3.0}=\dfrac{6.0}{r_Y}$, $r_Y=9.0$ cm, so the separation is $3.0+9.0=%s$ cm. A: only the distance from Y; C: ratio inverted; D: the point wrongly taken as the mid-point.' % sf(d, 2))

# C-MC38 中：外點，反向，距離 20 cm
I, d = 10, 0.20
bx, by = K * I / 0.10, K * I / 0.30
assert abs(mag(Bf(tw(1, -1, I, I, 20), (-10, 0, 0))) - (bx - by)) < 1e-12
mc(2, r'兩條平行長直導線 X 和 Y 相距 20 cm，各載有 10 A 的電流，方向相反。P 在 YX 的延長線上，位於 X 外側 10 cm（即與 Y 相距 30 cm）。P 點的合磁場強度是多少？' + MUZ,
   r'Two parallel long straight wires X and Y are 20 cm apart and each carries a current of 10 A, in opposite directions. P is on the extension of YX, 10 cm beyond X (i.e. 30 cm from Y). What is the resultant field strength at P?' + MUE,
   Tt(bx - by), [Tt(bx + by), Tt(bx), Tt(by)], 'D',
   r'P 在兩導線外面，電流反向，兩個磁場方向相反：$B=\dfrac{\mu_0 I}{2\pi}\left(\dfrac{1}{0.10}-\dfrac{1}{0.30}\right)=%s$ T。A：誤把兩者相加；B：只計算了 X；C：只計算了 Y。' % sci(bx - by),
   r'P is outside the wires and the currents are opposite, so the two fields are opposite: $B=\dfrac{\mu_0 I}{2\pi}\left(\dfrac{1}{0.10}-\dfrac{1}{0.30}\right)=%s$ T. A: fields added; B: only X considered; C: only Y considered.' % sci(bx - by))

# C-MC20 難：不在連線上的一點，選箭咀
ws = tw(1, -1, 1, 1, 4)
B = Bf(ws, (4, 3, 0))
ang = math.degrees(math.atan2(B[1], B[0]))
assert abs(ang - 36.87) < 0.01


def fig_c20():
    sc = 0.8
    px, py = 4 * sc, 3 * sc
    b = PIC + wlab(0, 0, 'out', 'X', 'below') + wlab(4 * sc, 0, 'in', 'Y', 'below')
    b += r'\draw[gray,dashed] (0.2,0) -- (%.2f,0) (%.2f,0.2) -- (%.2f,%.2f) (0.16,0.12) -- (%.2f,%.2f);' % (4 * sc - 0.2, 4 * sc, 4 * sc, py, px, py)
    b += pt(px, py, 'P', 'left')
    L = 1.1
    for k, a in [(1, 36.87), (2, -36.87), (3, 0), (4, 126.87)]:
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        pos = {1: 'above right', 2: 'below right', 3: 'right', 4: 'above left'}[k]
        b += arrow(px, py, px + L * c, py + L * s_, '(%d)' % k, pos)
    b += dim(0, -0.9, 4 * sc, -0.9, '4.0 cm')
    return b + END


mc(3, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 4.0 cm，載有大小相等的電流：X 出紙，Y 入紙。P 在 Y 正上方 3.0 cm（見下圖）。圖中哪一個箭咀最能表示 P 點合磁場的方向？',
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 4.0 cm apart. They carry equal currents: out of the paper in X and into the paper in Y. P is 3.0 cm directly above Y (see figure). Which arrow in the figure best represents the direction of the resultant field at P?',
   ('箭咀 (1)', 'arrow (1)'), [('箭咀 (2)', 'arrow (2)'), ('箭咀 (3)', 'arrow (3)'), ('箭咀 (4)', 'arrow (4)')], 'A',
   r'Y（入紙）在 P 的磁場向右，大小 $\propto\dfrac{1}{3.0}$；XP $=5.0$ cm，X（出紙）在 P 的磁場與 XP 垂直，指向左上，大小 $\propto\dfrac{1}{5.0}$。把 X 的磁場分解：向左分量 $\propto\dfrac{1}{5.0}\times0.6=0.12$，向上分量 $\propto\dfrac{1}{5.0}\times0.8=0.16$。合磁場：向右 $0.33-0.12=0.21$、向上 $0.16$，指向右上，即箭咀 (1)。(3)：只考慮 Y；(4)：只考慮 X；(2)：X 的磁場方向判斷錯誤。',
   r'Y (in) gives a field at P to the right, of size $\propto\dfrac{1}{3.0}$. XP $=5.0$ cm, and X (out) gives a field at P perpendicular to XP, pointing up and to the left, of size $\propto\dfrac{1}{5.0}$. Resolving X’s field: leftward $\propto\dfrac{1}{5.0}\times0.6=0.12$, upward $\propto\dfrac{1}{5.0}\times0.8=0.16$. Resultant: rightward $0.33-0.12=0.21$, upward $0.16$, i.e. up and to the right: arrow (1). (3): only Y; (4): only X; (2): wrong direction for X’s field.',
   fig=fig_c20())

# C-MC22 難：反轉 Y 後的中點磁場
B0 = 8.0
per = B0 / (5 - 3)
mc(3, r'兩條平行長直導線 X 和 Y 分別載有 5.0 A 和 3.0 A 方向相同的電流。兩導線連線中點的合磁場強度為 8.0 $\mu$T。若把 Y 中的電流反向（大小不變），中點的合磁場強度變為多少？',
   r'Two parallel long straight wires X and Y carry currents of 5.0 A and 3.0 A respectively in the same direction. The resultant field strength at the mid-point of the line joining them is 8.0 $\mu$T. If the current in Y is reversed (same size), what does the resultant field strength at the mid-point become?',
   sf(per * 8, 2) + r' $\mu$T', [sf(B0 * 2, 2) + r' $\mu$T', sf(B0 * 5 / 3, 2) + r' $\mu$T', sf(B0, 2) + r' $\mu$T'], 'B',
   r'中點與兩導線等距，每安培電流產生相同的磁場 $b$。同向時：$(5.0-3.0)b=8.0$，$b=%s\ \mu$T A$^{-1}$。反向後兩磁場相加：$(5.0+3.0)b=%s\ \mu$T。A：誤以為只是加倍；C：誤用 $\dfrac{5.0}{3.0}$；D：誤以為不變。' % (sf(per, 2), sf(per * 8, 2)),
   r'The mid-point is equidistant from both wires, so each ampere gives the same field $b$ there. Same direction: $(5.0-3.0)b=8.0$, $b=%s\ \mu$T A$^{-1}$. After reversal the fields add: $(5.0+3.0)b=%s\ \mu$T. A: wrongly just doubled; C: ratio $\dfrac{5.0}{3.0}$ wrongly used; D: wrongly unchanged.' % (sf(per, 2), sf(per * 8, 2)))

# C-MC29 難：判斷題
mc(3, r'兩條平行長直導線 X 和 Y 載有電流。考慮在垂直於導線、並穿過兩導線的直線上的點。下列哪些描述正確？\\(1) 若兩電流大小相等、方向相同，合磁場只在 XY 的中點為零。\\(2) 若兩電流方向相反、大小不等，合磁場為零的點在兩導線之外，位於電流較大的導線一方。\\(3) 若兩電流大小相等、方向相反，這條直線上沒有合磁場為零的點。',
   r'Two parallel long straight wires X and Y carry currents. Consider points on the line perpendicular to the wires and passing through both of them. Which of the following statements are correct?\\(1) If the currents are equal and in the same direction, the resultant field is zero only at the mid-point of XY.\\(2) If the currents are opposite and unequal, the point of zero resultant field is outside the wires, on the side of the wire with the larger current.\\(3) If the currents are equal and opposite, there is no point on this line where the resultant field is zero.',
   st('13'), [st('1'), st('12'), st('123')], 'C',
   r'(1) 正確：同向時零點在兩導線之間，電流相等即在中點；在外面兩磁場相加。(2) 錯：零點須較接近電流較小的導線，兩個磁場才可能相等。(3) 正確：兩導線之間磁場相加；在外面較近的導線磁場永遠較強，不能抵消。',
   r'(1) Correct: for the same direction the zero is between the wires, at the mid-point for equal currents; outside the fields add. (2) Wrong: the point must be nearer to the wire with the smaller current for the two fields to be equal. (3) Correct: between the wires the fields add; outside, the nearer wire always gives the stronger field, so they cannot cancel.')

# C-MC31 難：由零點推電流比
d, yN = 6, 2
ratio = (d + yN) / yN
assert mag(Bf(tw(1, -1, ratio, 1, d), (d + yN, 0, 0))) < 1e-15
mc(3, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 6.0 cm。在 XY 的延長線上、Y 外側 2.0 cm 的一點 N，合磁場為零。下列哪一項正確描述 X、Y 中電流的大小之比 $I_X:I_Y$ 及電流的方向？',
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 6.0 cm apart. At point N on the extension of XY, 2.0 cm beyond Y, the resultant field is zero. Which of the following correctly describes the ratio of the currents $I_X:I_Y$ and their directions?',
   ('4 : 1，方向相反', '4 : 1, in opposite directions'),
   [('4 : 1，方向相同', '4 : 1, in the same direction'), ('1 : 4，方向相反', '1 : 4, in opposite directions'), ('3 : 1，方向相反', '3 : 1, in opposite directions')], 'D',
   r'零點在兩導線外面，表示兩電流方向相反（同向時外面的磁場相加）。N 與 X 相距 8.0 cm，與 Y 相距 2.0 cm：$\dfrac{I_X}{8.0}=\dfrac{I_Y}{2.0}$，$I_X:I_Y=4:1$。A：方向錯；B：比例倒轉；C：誤用 XY 的距離 6.0 cm。',
   r'The neutral point is outside the wires, so the currents are opposite (for the same direction the fields outside add). N is 8.0 cm from X and 2.0 cm from Y: $\dfrac{I_X}{8.0}=\dfrac{I_Y}{2.0}$, $I_X:I_Y=4:1$. A: wrong direction; B: ratio inverted; C: the separation 6.0 cm wrongly used.')

# C-MC32 難：中垂線上的點，反向電流
I, a, h = 6.5, 5, 12
ws = [X(-a, 0, 1, I), X(a, 0, -1, I)]
B = Bf(ws, (0, h, 0))
r = math.hypot(a, h)
b1 = K * I / (r / 100)
assert abs(b1 - 1.0e-5) < 1e-12 and dn(B) == 'up'
mc(3, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 10 cm，各載有 6.5 A 的電流，X 出紙、Y 入紙。P 與 X、Y 的距離相等，與 XY 中點相距 12 cm（見下圖）。P 點的合磁場強度是多少？' + MUZ,
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 10 cm apart. Each carries a current of 6.5 A, out of the paper in X and into the paper in Y. P is equidistant from X and Y and is 12 cm from the mid-point of XY (see figure). What is the resultant field strength at P?' + MUE,
   Tt(mag(B)), [Tt(2 * b1 * h / r), Tt(2 * b1), '0'], 'B',
   r'XP = YP = 13 cm，每個磁場 $=\dfrac{(4\pi\times10^{-7})(6.5)}{2\pi(0.13)}=1.0\times10^{-5}$ T，與各自的半徑垂直。兩個磁場的水平分量抵消，豎直分量相加：$B=2(1.0\times10^{-5})\times\dfrac{5}{13}=%s$ T。A：分量取錯（用了 $\dfrac{12}{13}$）；C：把兩個磁場直接相加；D：誤以為抵消。' % sci(mag(B)),
   r'XP = YP = 13 cm, so each field is $\dfrac{(4\pi\times10^{-7})(6.5)}{2\pi(0.13)}=1.0\times10^{-5}$ T, perpendicular to its radius. The horizontal components cancel and the vertical components add: $B=2(1.0\times10^{-5})\times\dfrac{5}{13}=%s$ T. A: wrong component ($\dfrac{12}{13}$ used); C: the two fields simply added; D: wrongly taken to cancel.' % sci(mag(B)),
   fig=PIC + wlab(-1.25, 0, 'out', 'X', 'below') + wlab(1.25, 0, 'in', 'Y', 'below') + pt(0, 3.0, 'P', 'above')
   + r'\draw[gray,dashed] (-1.05,0) -- (1.05,0) (0,0) -- (0,3.0) (-1.12,0.15) -- (0,3.0) -- (1.12,0.15);'
   + r'\draw[gray] (0.1,3.0) -- (1.9,3.0) (1.45,0) -- (1.9,0);' + dim(1.8, 0, 1.8, 3.0, '12 cm', 'right') + dim(-1.25, -0.95, 1.25, -0.95, '10 cm') + END)

# C-MC33 難：由合磁場求 Y 的電流及方向
ws_ok = tw(-1, -1, 4.0, 3.0, 5)
B = Bf(ws_ok, (2, 0, 0))
assert dn(B) == 'down' and abs(mag(B) - 2.0e-5) < 1e-12
mc(3, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 5.0 cm，X 在左、Y 在右。X 載有 4.0 A 入紙的電流。P 在 XY 上，與 X 相距 2.0 cm。P 點的合磁場為 $2.0\times10^{-5}$ T，向下。Y 中的電流是多少？' + MUZ,
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 5.0 cm apart, X on the left and Y on the right. X carries 4.0 A into the paper. P is on XY, 2.0 cm from X. The resultant field at P is $2.0\times10^{-5}$ T downwards. What is the current in Y?' + MUE,
   ('3.0 A，入紙', '3.0 A, into the paper'),
   [('3.0 A，出紙', '3.0 A, out of the paper'), ('9.0 A，入紙', '9.0 A, into the paper'), ('9.0 A，出紙', '9.0 A, out of the paper')], 'C',
   r'X 在 P（右方 2.0 cm）的磁場向下：$%s=4.0\times10^{-5}$ T。合磁場是 $2.0\times10^{-5}$ T 向下，所以 Y 在 P 須產生 $2.0\times10^{-5}$ T 向上的磁場。P 在 Y 左方，向上表示 Y 的電流入紙：$I_Y=\dfrac{2\pi(0.030)(2.0\times10^{-5})}{4\pi\times10^{-7}}=3.0$ A。A：忽略了 X，把合磁場當作 Y 的磁場；B：Y 產生 $6.0\times10^{-5}$ T 向上，合磁場會是 $2.0\times10^{-5}$ T 向上；D：合磁場會是 $1.0\times10^{-4}$ T 向下。' % SUB('4.0', '0.020'),
   r'X at P (2.0 cm to its right) gives $%s=4.0\times10^{-5}$ T downwards. The resultant is $2.0\times10^{-5}$ T downwards, so Y must give $2.0\times10^{-5}$ T upwards at P. P is to the left of Y, so an upward field means Y’s current is into the paper: $I_Y=\dfrac{2\pi(0.030)(2.0\times10^{-5})}{4\pi\times10^{-7}}=3.0$ A. A: X ignored and the resultant taken as Y’s field; B: Y would give $6.0\times10^{-5}$ T upwards and the resultant would be $2.0\times10^{-5}$ T upwards; D: the resultant would be $1.0\times10^{-4}$ T downwards.' % SUB('4.0', '0.020'))
assert dn(Bf(tw(-1, 1, 4.0, 3.0, 5), (2, 0, 0))) == 'down'
assert dn(Bf(tw(-1, -1, 4.0, 9.0, 5), (2, 0, 0))) == 'up' and abs(mag(Bf(tw(-1, -1, 4.0, 9.0, 5), (2, 0, 0))) - 2e-5) < 1e-12

# C-MC34 難：正方形兩個頂點
a, I = 5, 5.0
ws = [X(0, 0, -1, I), X(a, a, 1, I)]
B = Bf(ws, (a, 0, 0))
b1 = K * I / 0.05
assert abs(mag(B) - math.sqrt(2) * b1) < 1e-12
mc(3, r'PQRS 是邊長 5.0 cm 的正方形，位於紙面上。兩條長直導線垂直於紙面，分別穿過 P 和 R，各載有 5.0 A 的電流：P 的電流入紙，R 的電流出紙（見下圖）。Q 點的合磁場強度是多少？' + MUZ,
   r'PQRS is a square of side 5.0 cm on the paper. Two long straight wires perpendicular to the paper pass through P and R, each carrying a current of 5.0 A: into the paper at P and out of the paper at R (see figure). What is the resultant field strength at Q?' + MUE,
   Tt(mag(B)), [Tt(2 * b1), '0', Tt(b1)], 'A',
   r'PQ = RQ = 5.0 cm，每條導線在 Q 的磁場 $=%s=2.0\times10^{-5}$ T。P（入紙）在 Q（P 右方）的磁場向下；R（出紙）在 Q（R 下方）的磁場向右。兩者互相垂直：$B=\sqrt{2}\times2.0\times10^{-5}=%s$ T。B：誤把兩者直接相加；C：誤以為抵消；D：只計算了一條導線。' % (SUB('5.0', '0.050'), sci(mag(B))),
   r'PQ = RQ = 5.0 cm, so each wire gives $%s=2.0\times10^{-5}$ T at Q. P (in) gives a downward field at Q (to its right); R (out) gives a field to the right at Q (below it). They are perpendicular: $B=\sqrt{2}\times2.0\times10^{-5}=%s$ T. B: simply added; C: wrongly taken to cancel; D: only one wire considered.' % (SUB('5.0', '0.050'), sci(mag(B))),
   fig=PIC + r'\draw[gray] (0,0) rectangle (2.5,2.5);' + wlab(0, 0, 'in', 'P', 'below left') + wlab(2.5, 2.5, 'out', 'R', 'above right')
   + pt(2.5, 0, 'Q', 'below right') + pt(0, 2.5, 'S', 'above left') + dim(0, -0.55, 2.5, -0.55, '5.0 cm') + END)

# ---------------- combine SQ ----------------
# CQ1 易
ws = tw(-1, -1, 1, 1, 8)
assert dn(Bf(ws, (-2, 0, 0))) == 'up' and dn(Bf(ws, (10, 0, 0))) == 'down' and mag(Bf(ws, (4, 0, 0))) < 1e-15
sq(1, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 8.0 cm，載有大小相等、都是入紙的電流。P 在 X 的左方，M 是 XY 的中點，R 在 Y 的右方（見下圖）。',
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 8.0 cm apart. They carry equal currents, both into the paper. P is to the left of X, M is the mid-point of XY and R is to the right of Y (see figure).',
   [P(2, 2, r'P 點和 R 點的合磁場方向各為何？', r'What is the direction of the resultant field at P and at R?',
      r'P：向上（1）；R：向下（1）', r'P: upwards (1); R: downwards (1)', '1+1'),
    P(2, 3, r'M 點的合磁場是多少？解釋你的答案。', r'What is the resultant field at M? Explain your answer.',
      r'零。M 與兩導線距離相等、電流相等，兩個磁場大小相等（1）；X 在 M 的磁場向下，Y 在 M 的磁場向上，方向相反，互相抵消（1）。',
      r'Zero. M is equidistant from two equal currents, so the two fields are equal in size (1); X’s field at M is downwards and Y’s is upwards, so they are opposite and cancel (1).', '1+1')],
   fig=two([(0, 'in'), (4, 'in')], 0, pts=[(-1.5, 0, 'P', 'above'), (2, 0, 'M', 'above'), (5.5, 0, 'R', 'above')], dims=[(0, -0.6, 4, -0.6, '8.0 cm')]))

# CQ2 易
I, d = 2.5, 0.040
b1 = K * I / (d / 2)
ws = tw(1, -1, I, I, 4)
assert dn(Bf(ws, (2, 0, 0))) == 'up' and abs(mag(Bf(ws, (2, 0, 0))) - 2 * b1) < 1e-12
sq(1, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 4.0 cm，各載有 2.5 A 的電流：X 出紙，Y 入紙。M 是 XY 的中點（見下圖）。' + MUZ,
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 4.0 cm apart. Each carries a current of 2.5 A: out of the paper in X and into the paper in Y. M is the mid-point of XY (see figure).' + MUE,
   [P(1, 1, r'M 點的合磁場方向為何？', r'What is the direction of the resultant field at M?', r'向上', r'Upwards', '1'),
    P(2, 3, r'計算 M 點的合磁場強度。', r'Calculate the resultant field strength at M.',
      r'每條導線：$B=%s=%s$ T（1M）；合磁場 $=2B=%s$ T（1A）' % (SUB('2.5', '0.020'), sci(b1), sci(2 * b1)),
      r'Each wire: $B=%s=%s$ T (1M); resultant $=2B=%s$ T (1A)' % (SUB('2.5', '0.020'), sci(b1), sci(2 * b1)), '1M+1A'),
    P(1, 1, r'若把 Y 中的電流反向，M 點的合磁場變為多少？', r'If the current in Y is reversed, what does the resultant field at M become?',
      r'零（兩個磁場大小相等、方向相反）', r'Zero (the two fields are equal and opposite)', '1')],
   fig=two([(0, 'out'), (4, 'in')], 0, pts=[(2, 0, 'M', 'above')], dims=[(0, -0.6, 4, -0.6, '4.0 cm')]))

# CQ3 易：紙面上兩條同向導線
w2 = [((0, 1, 0), (1, 0, 0), 1), ((0, -1, 0), (1, 0, 0), 1)]
assert dn(Bf(w2, (0, 2.5, 0))) == 'out' and dn(Bf(w2, (0, -2.5, 0))) == 'in' and mag(Bf(w2, (0, 0, 0))) < 1e-15
sq(1, r'兩條平行長直導線 L$_1$ 和 L$_2$ 放在紙面上，載有大小相等、都是向右的電流。A 在 L$_1$ 上方，B 在兩導線之間正中，C 在 L$_2$ 下方，三點都在紙面上（見下圖）。',
   r'Two parallel long straight wires L$_1$ and L$_2$ lie on the paper and carry equal currents, both to the right. A is above L$_1$, B is midway between the wires and C is below L$_2$; all three points are on the paper (see figure).',
   [P(2, 2, r'寫出 L$_1$ 和 L$_2$ 各自在 B 點所產生的磁場方向（出紙或入紙）。', r'Write down the direction (out of or into the paper) of the field at B due to L$_1$ and due to L$_2$.',
      r'L$_1$：入紙（1）；L$_2$：出紙（1）', r'L$_1$: into the paper (1); L$_2$: out of the paper (1)', '1+1'),
    P(1, 2, r'B 點的合磁場是多少？說明理由。', r'What is the resultant field at B? Give a reason.',
      r'零：兩個磁場大小相等（距離及電流相等）、方向相反。', r'Zero: the two fields are equal in size (equal currents and distances) and opposite in direction.', '1'),
    P(2, 2, r'A 點和 C 點的合磁場方向各為何？', r'What is the direction of the resultant field at A and at C?',
      r'A：出紙（1）；C：入紙（1）', r'A: out of the paper (1); C: into the paper (1)', '1+1')],
   fig=PIC + wline(-2.2, 0.6, 2.2, 0.6, '', 'above', 0.5) + r'\node[right] at (2.2,0.6) {L$_1$};'
   + wline(-2.2, -0.6, 2.2, -0.6, '', 'below', 0.5) + r'\node[right] at (2.2,-0.6) {L$_2$};'
   + pt(0.8, 1.5, 'A', 'right') + pt(0.8, 0, 'B', 'right') + pt(0.8, -1.5, 'C', 'right') + END)

# CQ4 易：雙芯電線
sq(1, r'一部直流電器的電線內有兩條互相貼近、平行的導線，分別把電流送往電器及送回電源，兩條導線中的電流大小相等。P 是遠離電線的一點，P 與電線的距離比兩導線的間距大得多。',
   r'The flex of a d.c. appliance contains two parallel conductors lying close together, one carrying current to the appliance and the other carrying it back to the supply. The currents in the two conductors are equal. P is a point far from the flex, at a distance much larger than the separation of the conductors.',
   [P(1, 1, r'兩條導線中的電流方向有甚麼關係？', r'How are the directions of the currents in the two conductors related?',
      r'方向相反。', r'They are opposite.', '1'),
    P(2, 3, r'解釋為何在 P 點的合磁場非常弱。', r'Explain why the resultant field at P is very weak.',
      r'兩導線與 P 的距離差不多相等，電流相等，所以兩個磁場的大小差不多相等（1）；電流方向相反，兩個磁場在 P 點方向相反，差不多完全抵消（1）。',
      r'The two conductors are at almost the same distance from P and carry equal currents, so the two fields are almost equal in size (1); the currents are opposite, so the fields at P are opposite and almost cancel (1).', '1+1'),
    P(1, 2, r'若電器只用一條導線接駁，電流經另一條遠處的導線流回電源，P 點的磁場會有甚麼不同？', r'If the appliance were connected by a single conductor, with the current returning through another conductor far away, how would the field at P differ?',
      r'P 點的磁場會強得多（沒有反向磁場抵消）。', r'The field at P would be much stronger (no opposite field to cancel it).', '1')])

# CQ5 易
Ix, Iy, d = 6.0, 3.0, 12
x = d * Ix / (Ix + Iy)
assert mag(Bf(tw(1, 1, Ix, Iy, d), (x, 0, 0))) < 1e-15
sq(1, r'兩條平行長直導線 X 和 Y 相距 12 cm，分別載有 6.0 A 和 3.0 A 的電流，方向相同。',
   r'Two parallel long straight wires X and Y are 12 cm apart and carry currents of 6.0 A and 3.0 A respectively in the same direction.',
   [P(1, 2, r'在 XY 連線上（包括延長線），合磁場為零的點在兩導線之間還是之外？它較接近哪一條導線？', r'On line XY (including its extensions), is the point of zero resultant field between or outside the wires? Which wire is it nearer to?',
      r'在兩導線之間，較接近 Y。', r'Between the wires, nearer to Y.', '1'),
    P(2, 3, r'求該點與 X 的距離。', r'Find its distance from X.',
      r'$\dfrac{6.0}{x}=\dfrac{3.0}{12-x}$（1M）；$x=%s$ cm（1A）' % sf(x, 2), r'$\dfrac{6.0}{x}=\dfrac{3.0}{12-x}$ (1M); $x=%s$ cm (1A)' % sf(x, 2), '1M+1A'),
    P(1, 1, r'若兩條導線的電流都加倍，該點的位置會否改變？', r'If both currents are doubled, does the position of the point change?',
      r'不會，兩電流之比不變。', r'No, the ratio of the currents is unchanged.', '1')])

# CQ6 易：卡紙上兩條豎直導線
I, d = 2.0, 6
bP = K * I * (1 / 0.01 - 1 / 0.05)
assert abs(mag(Bf(tw(1, 1, I, I, d), (1, 0, 0))) - bP) < 1e-12
sq(1, r'兩條豎直的平行長直導線 X 和 Y 穿過一張水平卡紙，相距 6.0 cm，各載有 2.0 A 向上的電流。M 是 XY 的中點，P 在 XY 上，與 X 相距 1.0 cm（下圖為俯視圖）。' + MUZ,
   r'Two vertical parallel long straight wires X and Y pass through a horizontal card, 6.0 cm apart, each carrying an upward current of 2.0 A. M is the mid-point of XY and P is on XY, 1.0 cm from X (the figure is a top view).' + MUE,
   [P(1, 1, r'電流所產生的合磁場在 M 點是多少？', r'What is the resultant field due to the currents at M?', r'零', r'Zero', '1'),
    P(2, 3, r'計算電流在 P 點所產生的合磁場強度。', r'Calculate the resultant field strength due to the currents at P.',
      r'$B=\dfrac{\mu_0 I}{2\pi}\left(\dfrac{1}{0.010}-\dfrac{1}{0.050}\right)$（1M）$=%s$ T（1A）' % sci(bP),
      r'$B=\dfrac{\mu_0 I}{2\pi}\left(\dfrac{1}{0.010}-\dfrac{1}{0.050}\right)$ (1M) $=%s$ T (1A)' % sci(bP), '1M+1A'),
    P(1, 2, r'把一個小指南針放在 M 點，其 N 極指向哪方？說明理由。', r'A small compass is placed at M. In which direction does its N-pole point? Give a reason.',
      r'指向北：兩電流在 M 點的合磁場為零，指南針只受地球磁場影響。', r'North: the resultant field of the currents at M is zero, so the compass responds only to the Earth’s field.', '1')],
   fig=PIC + r'\draw (-1.2,-1.3) rectangle (4.2,1.3);' + wlab(0, 0, 'out', 'X', 'above') + wlab(3, 0, 'out', 'Y', 'above')
   + r'\draw[gray,dashed] (0.2,0) -- (2.8,0);' + pt(1.5, 0, 'M', 'above') + pt(0.5, 0, 'P', 'below') + dim(0, -0.85, 3, -0.85, '6.0 cm') + END)

# CQ7 中：反向不等電流
Ix, Iy, d = 5.0, 2.0, 9
y = Iy * d / (Ix - Iy)
ws = tw(1, -1, Ix, Iy, d)
assert mag(Bf(ws, (d + y, 0, 0))) < 1e-15 and dn(Bf(ws, (4.5, 0, 0))) == 'up'
sq(2, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 9.0 cm。X 載有 5.0 A 出紙的電流，Y 載有 2.0 A 入紙的電流（見下圖）。',
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 9.0 cm apart. X carries 5.0 A out of the paper and Y carries 2.0 A into the paper (see figure).',
   [P(2, 3, r'解釋為何 X 和 Y 之間沒有合磁場為零的點。', r'Explain why there is no point between X and Y where the resultant field is zero.',
      r'在 X、Y 之間，X 的磁場向上（1），Y 的磁場也向上，兩者同向相加，不能抵消（1）。',
      r'Between X and Y, X’s field is upwards (1) and Y’s field is also upwards, so they add and cannot cancel (1).', '1+1'),
    P(2, 3, r'求合磁場為零的點的位置。', r'Find the position of the point where the resultant field is zero.',
      r'該點在 Y 右方 $y$：$\dfrac{5.0}{9.0+y}=\dfrac{2.0}{y}$（1M）；$y=%s$ cm，即 Y 右方 %s cm（1A）' % (sf(y, 2), sf(y, 2)),
      r'Let it be $y$ to the right of Y: $\dfrac{5.0}{9.0+y}=\dfrac{2.0}{y}$ (1M); $y=%s$ cm, i.e. %s cm to the right of Y (1A)' % (sf(y, 2), sf(y, 2)), '1M+1A'),
    P(1, 1, r'XY 中點的合磁場方向為何？', r'What is the direction of the resultant field at the mid-point of XY?', r'向上', r'Upwards', '1')],
   fig=two([(0, 'out'), (3.6, 'in')], 0, dims=[(0, -0.6, 3.6, -0.6, '9.0 cm')]))

# CQ8 中
I = 3.0
ws = tw(1, -1, I, I, 4)
bX, bY = K * I / 0.02, K * I / 0.06
assert dn(Bf([ws[0]], (-2, 0, 0))) == 'down' and dn(Bf([ws[1]], (-2, 0, 0))) == 'up'
BP = Bf(ws, (-2, 0, 0))
BM = Bf(ws, (2, 0, 0))
assert dn(BP) == 'down' and abs(mag(BP) - (bX - bY)) < 1e-12 and abs(mag(BM) - 2 * K * I / 0.02) < 1e-12
sq(2, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 4.0 cm，各載有 3.0 A 的電流：X 出紙，Y 入紙。P 在 X 左方 2.0 cm，M 是 XY 的中點（見下圖）。' + MUZ,
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 4.0 cm apart. Each carries 3.0 A: out of the paper in X and into the paper in Y. P is 2.0 cm to the left of X and M is the mid-point of XY (see figure).' + MUE,
   [P(2, 2, r'寫出 X 和 Y 各自在 P 點所產生的磁場方向。', r'Write down the direction of the field at P due to X and due to Y.',
      r'X：向下（1）；Y：向上（1）', r'X: downwards (1); Y: upwards (1)', '1+1'),
    P(2, 4, r'計算 P 點的合磁場的大小及方向。', r'Calculate the magnitude and direction of the resultant field at P.',
      r'$B_X=%s$ T，$B_Y=%s$ T（1M）；合磁場 $=%s$ T，向下（1A）' % (sci(bX), sci(bY), sci(bX - bY)),
      r'$B_X=%s$ T, $B_Y=%s$ T (1M); resultant $=%s$ T, downwards (1A)' % (sci(bX), sci(bY), sci(bX - bY)), '1M+1A'),
    P(1, 2, r'計算 M 點的合磁場強度。', r'Calculate the resultant field strength at M.',
      r'$2\times%s=%s$ T（向上）' % (sci(bX), sci(mag(BM))), r'$2\times%s=%s$ T (upwards)' % (sci(bX), sci(mag(BM))), '1')],
   fig=two([(0, 'out'), (2, 'in')], 0, pts=[(-1, 0, 'P', 'above'), (1, 0, 'M', 'above')], dims=[(-1, -0.6, 0, -0.6, '2.0 cm'), (0, -1.2, 2, -1.2, '4.0 cm')]))

# CQ9 中
Ix, d, R = 4.0, 6, 9
Iy = Ix * (R - d) / R
ws = tw(-1, 1, Ix, Iy, d)
assert dn(Bf([ws[0]], (R, 0, 0))) == 'down' and mag(Bf(ws, (R, 0, 0))) < 1e-15
sq(2, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 6.0 cm。X 載有 4.0 A 入紙的電流。R 在 XY 的延長線上，位於 Y 外側 3.0 cm（見下圖）。調節 Y 中的電流，使 R 點的合磁場為零。',
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 6.0 cm apart. X carries 4.0 A into the paper. R is on the extension of XY, 3.0 cm beyond Y (see figure). The current in Y is adjusted so that the resultant field at R is zero.',
   [P(1, 1, r'X 在 R 點所產生的磁場方向為何？', r'What is the direction of the field at R due to X?', r'向下', r'Downwards', '1'),
    P(1, 1, r'Y 中的電流應是出紙還是入紙？', r'Should the current in Y be out of or into the paper?', r'出紙', r'Out of the paper', '1'),
    P(2, 3, r'求 Y 中的電流大小。', r'Find the size of the current in Y.',
      r'$\dfrac{4.0}{9.0}=\dfrac{I_Y}{3.0}$（1M）；$I_Y=%s$ A（1A）' % sf(Iy, 2), r'$\dfrac{4.0}{9.0}=\dfrac{I_Y}{3.0}$ (1M); $I_Y=%s$ A (1A)' % sf(Iy, 2), '1M+1A'),
    P(1, 2, r'在 XY 的連線上（包括延長線），還有沒有其他合磁場為零的點？說明理由。', r'Is there any other point on line XY (including its extensions) where the resultant field is zero? Give a reason.',
      r'沒有：兩導線之間兩個磁場同向相加；在 X 外側，X 較近而且電流較大，其磁場永遠較強。', r'No: between the wires the two fields add; beyond X, X is nearer and carries the larger current, so its field is always stronger.', '1')],
   fig=two([(0, 'in'), (3, 'out')], 0, labs=('X', 'Y'), pts=[(4.5, 0, 'R', 'above')], dims=[(0, -0.6, 3, -0.6, '6.0 cm'), (3, -0.6, 4.5, -0.6, '3.0 cm')]))
# Y 的符號在圖中不應給出答案：重畫成只有圓圈
Q[-1]['fig'] = PIC + r'\draw[gray,dashed] (-0.8,0) -- (5.3,0);' + wlab(0, 0, 'in', 'X', 'above') \
    + r'\draw[line width=0.8pt,fill=white] (3,0) circle (0.2); \node[above,inner sep=2pt] at (3,0.2) {Y};' \
    + pt(4.5, 0, 'R', 'above') + dim(0, -0.6, 3, -0.6, '6.0 cm') + dim(3, -0.6, 4.5, -0.6, '3.0 cm') + END

# CQ10 中：紙面上兩條反向導線
w2 = [((0, 4, 0), (1, 0, 0), 6.0), ((0, -4, 0), (-1, 0, 0), 2.0)]
Bm = Bf(w2, (0, 0, 0))
yN = 2.0 * 8 / (6.0 - 2.0)
assert dn(Bm) == 'in' and abs(mag(Bm) - K * 8 / 0.04) < 1e-12 and mag(Bf(w2, (0, -4 - yN, 0))) < 1e-15
sq(2, r'兩條平行長直導線 L$_1$ 和 L$_2$ 放在紙面上，相距 8.0 cm。L$_1$ 在上，載有 6.0 A 向右的電流；L$_2$ 在下，載有 2.0 A 向左的電流（見下圖）。' + MUZ,
   r'Two parallel long straight wires L$_1$ and L$_2$ lie on the paper 8.0 cm apart. L$_1$ (upper) carries 6.0 A to the right and L$_2$ (lower) carries 2.0 A to the left (see figure).' + MUE,
   [P(1, 1, r'兩導線之間正中一點 M 的合磁場方向為何？', r'What is the direction of the resultant field at M, the point midway between the wires?', r'入紙', r'Into the paper', '1'),
    P(2, 3, r'計算 M 點的合磁場強度。', r'Calculate the resultant field strength at M.',
      r'$B=\dfrac{\mu_0}{2\pi(0.040)}(6.0+2.0)$（1M）$=%s$ T（1A）' % sci(mag(Bm)), r'$B=\dfrac{\mu_0}{2\pi(0.040)}(6.0+2.0)$ (1M) $=%s$ T (1A)' % sci(mag(Bm)), '1M+1A'),
    P(2, 3, r'在紙面上，合磁場為零的點在哪裏？', r'Where on the paper is the resultant field zero?',
      r'在 L$_2$ 下方 $y$：$\dfrac{6.0}{8.0+y}=\dfrac{2.0}{y}$（1M）；$y=%s$ cm，即 L$_2$ 下方 %s cm 的一條與導線平行的直線上（1A）' % (sf(yN, 2), sf(yN, 2)),
      r'At $y$ below L$_2$: $\dfrac{6.0}{8.0+y}=\dfrac{2.0}{y}$ (1M); $y=%s$ cm, i.e. along a line parallel to the wires %s cm below L$_2$ (1A)' % (sf(yN, 2), sf(yN, 2)), '1M+1A')],
   fig=PIC + wline(-2.2, 1.0, 2.2, 1.0, '6.0 A', 'above', 0.5) + r'\node[right] at (2.2,1.0) {L$_1$};'
   + wline(2.2, -1.0, -2.2, -1.0, '2.0 A', 'below', 0.5) + r'\node[right] at (2.2,-1.0) {L$_2$};'
   + pt(0.8, 0, 'M', 'right') + dim(-2.7, -1.0, -2.7, 1.0, '8.0 cm', 'left') + END)

# CQ11 中
I, d = 5.0, 4
B_a = K * I * (1 / 0.02 + 1 / 0.06)
B_c = K * I * (1 / 0.02 - 1 / 0.06)
assert abs(mag(Bf(tw(-1, -1, I, I, d), (-2, 0, 0))) - B_a) < 1e-12 and abs(mag(Bf(tw(-1, 1, I, I, d), (-2, 0, 0))) - B_c) < 1e-12
sq(2, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 4.0 cm，各載有 5.0 A 入紙的電流。P 在 YX 的延長線上，位於 X 外側 2.0 cm（見下圖）。只考慮兩電流所產生的磁場。' + MUZ,
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 4.0 cm apart, each carrying 5.0 A into the paper. P is on the extension of YX, 2.0 cm beyond X (see figure). Consider only the fields due to the two currents.' + MUE,
   [P(2, 3, r'計算 P 點的合磁場強度。', r'Calculate the resultant field strength at P.',
      r'$B=\dfrac{\mu_0 I}{2\pi}\left(\dfrac{1}{0.020}+\dfrac{1}{0.060}\right)$（1M）$=%s$ T（1A）' % sci(B_a),
      r'$B=\dfrac{\mu_0 I}{2\pi}\left(\dfrac{1}{0.020}+\dfrac{1}{0.060}\right)$ (1M) $=%s$ T (1A)' % sci(B_a), '1M+1A'),
    P(1, 2, r'若把 Y 移到很遠的地方，P 點的磁場強度變為多少？', r'If Y is moved very far away, what does the field strength at P become?',
      r'只餘 X：$%s$ T' % sci(K * I / 0.02), r'X only: $%s$ T' % sci(K * I / 0.02), '1'),
    P(1, 2, r'若 Y 留在原位，但其電流反向，P 點的合磁場強度變為多少？', r'If Y stays in place but its current is reversed, what does the resultant field strength at P become?',
      r'$B=\dfrac{\mu_0 I}{2\pi}\left(\dfrac{1}{0.020}-\dfrac{1}{0.060}\right)=%s$ T' % sci(B_c), r'$B=\dfrac{\mu_0 I}{2\pi}\left(\dfrac{1}{0.020}-\dfrac{1}{0.060}\right)=%s$ T' % sci(B_c), '1')],
   fig=two([(0, 'in'), (3, 'in')], 0, pts=[(-1.5, 0, 'P', 'above')], dims=[(-1.5, -0.6, 0, -0.6, '2.0 cm'), (0, -0.6, 3, -0.6, '4.0 cm')]))

# CQ13 中：I 與 3I
d = 16
xs_ = d / 4
xo = d / (3 - 1)
assert mag(Bf(tw(1, 1, 1, 3, d), (xs_, 0, 0))) < 1e-15 and mag(Bf(tw(1, -1, 1, 3, d), (-xo, 0, 0))) < 1e-15
sq(2, r'兩條平行長直導線 X 和 Y 相距 $d$，分別載有電流 $I$ 和 $3I$，方向相同。',
   r'Two parallel long straight wires X and Y are a distance $d$ apart and carry currents $I$ and $3I$ respectively in the same direction.',
   [P(2, 3, r'證明 XY 上合磁場為零的點與 X 相距 $\dfrac{d}{4}$。', r'Show that the point on XY where the resultant field is zero is $\dfrac{d}{4}$ from X.',
      r'$\dfrac{I}{x}=\dfrac{3I}{d-x}$（1M）；$d-x=3x$，$x=\dfrac{d}{4}$（1）', r'$\dfrac{I}{x}=\dfrac{3I}{d-x}$ (1M); $d-x=3x$, $x=\dfrac{d}{4}$ (1)', '1M+1'),
    P(1, 1, r'若 $d=16$ cm，該點與 Y 相距多遠？', r'If $d=16$ cm, how far is this point from Y?',
      r'$16-4.0=%s$ cm' % sf(d - xs_, 2), r'$16-4.0=%s$ cm' % sf(d - xs_, 2), '1'),
    P(2, 3, r'若把 Y 中的電流反向（$d=16$ cm），求新的零點位置。', r'If the current in Y is reversed ($d=16$ cm), find the new position of the neutral point.',
      r'零點在 X 外側 $x$：$\dfrac{I}{x}=\dfrac{3I}{x+16}$（1M）；$x=%s$ cm，即在 X 外側（遠離 Y 的一方）%s cm（1A）' % (sf(xo, 2), sf(xo, 2)),
      r'The neutral point is $x$ beyond X: $\dfrac{I}{x}=\dfrac{3I}{x+16}$ (1M); $x=%s$ cm, i.e. %s cm beyond X on the side away from Y (1A)' % (sf(xo, 2), sf(xo, 2)), '1M+1A')])

# CQ14 中：電車架空電纜及路軌（側視）
I = 300
wires = [((0, 0, 500), (1, 0, 0), I), ((0, 0, 0), (-1, 0, 0), I)]
BP = Bf(wires, (0, 0, 100))
BQ = Bf(wires, (0, 0, 600))
assert cmpd(Bf([wires[0]], (0, 0, 100))) == 'N' and cmpd(Bf([wires[1]], (0, 0, 100))) == 'N'
assert cmpd(BP) == 'N' and cmpd(BQ) == 'S'


def fig_cq14(L):
    t = {'zh': ('架空電纜', '路軌', '地面', '（向東望）'), 'en': ('overhead cable', 'rail', 'ground', '(looking east)')}[L]
    b = PIC + ground(-2.2, 2.2, 0) + r'\node[below,font=\footnotesize] at (-1.4,-0.25) {%s};' % t[2]
    b += wlab(0, 2.5, 'in', '', 'right') + r'\node[right,inner sep=3pt] at (0.22,2.5) {%s};' % t[0]
    b += wlab(0, 0.2, 'out', '', 'right') + r'\node[right,inner sep=3pt] at (0.22,0.2) {%s};' % t[1]
    b += pt(0, 0.7, 'P', 'left') + pt(0, 3.0, 'Q', 'left')
    b += dim(-1.9, 0.0, -1.9, 2.5, '5.0 m', 'left') + dim(-0.6, 0.0, -0.6, 0.7, '1.0 m', 'left')
    b += r'\draw[->,>=Stealth,thick] (2.6,1.6) -- (1.8,1.6) node[left,inner sep=2pt] {%s};' % ('北' if L == 'zh' else 'N')
    b += r'\node[font=\footnotesize] at (2.3,3.3) {%s};' % t[3]
    return b + END


sq(2, r'電車的架空電纜離地面 5.0 m，載有 300 A 向東的電流；電流經地面的路軌向西流回，路軌電流也是 300 A。電纜及路軌都可視為長直導線。下圖是向東望的側視圖：電纜電流入紙，路軌電流出紙。P 在電纜正下方、離地面 1.0 m；Q 在電纜正上方 1.0 m。' + MUZ,
   r'The overhead cable of a tram system is 5.0 m above the ground and carries 300 A eastwards. The current returns westwards through a rail on the ground, also 300 A. The cable and the rail can be treated as long straight wires. The figure is a side view looking east: the cable current is into the paper and the rail current is out of the paper. P is directly below the cable, 1.0 m above the ground; Q is 1.0 m directly above the cable.' + MUE,
   [P(2, 2, r'寫出電纜和路軌各自在 P 點所產生的磁場方向（以東、南、西、北或向上、向下表示）。', r'Write down the direction of the field at P due to the cable and due to the rail (give north, south, east, west, up or down).',
      r'電纜：指向北（1）；路軌：指向北（1）', r'Cable: north (1); rail: north (1)', '1+1'),
    P(2, 3, r'計算 P 點的合磁場強度。', r'Calculate the resultant field strength at P.',
      r'$B=\dfrac{\mu_0(300)}{2\pi}\left(\dfrac{1}{4.0}+\dfrac{1}{1.0}\right)$（1M）$=%s$ T（1A）' % sci(mag(BP)),
      r'$B=\dfrac{\mu_0(300)}{2\pi}\left(\dfrac{1}{4.0}+\dfrac{1}{1.0}\right)$ (1M) $=%s$ T (1A)' % sci(mag(BP)), '1M+1A'),
    P(2, 3, r'計算 Q 點的合磁場的大小及方向。', r'Calculate the magnitude and direction of the resultant field at Q.',
      r'電纜在 Q：$\dfrac{\mu_0(300)}{2\pi(1.0)}=6.0\times10^{-5}$ T，指向南；路軌在 Q：$\dfrac{\mu_0(300)}{2\pi(6.0)}=1.0\times10^{-5}$ T，指向北（1M）；合磁場 $=%s$ T，指向南（1A）' % sci(mag(BQ)),
      r'Cable at Q: $\dfrac{\mu_0(300)}{2\pi(1.0)}=6.0\times10^{-5}$ T, south; rail at Q: $\dfrac{\mu_0(300)}{2\pi(6.0)}=1.0\times10^{-5}$ T, north (1M); resultant $=%s$ T, south (1A)' % sci(mag(BQ)), '1M+1A')],
   **figs(fig_cq14))

# CQ15 中：數據表
Ix, Iy, d = 2.0, 8.0, 10
xs_t = [1, 2, 3, 4, 6]
vals = [K * (Ix / (x / 100) - Iy / ((d - x) / 100)) * 1e6 for x in xs_t]
vs = [sf(v, 2) if abs(v) > 1e-9 else '0' for v in vals]
vs = ['$%s$' % v for v in vs]
assert vs[1] == '$0$'
sq(2, r'兩條豎直的平行長直導線 X 和 Y 相距 10 cm，載有電流。下表列出兩電流在 XY 連線上、與 X 相距 $x$ 的各點所產生的合磁場（正值表示磁場指向某一方向，負值表示相反方向）。已知 X 中的電流為 2.0 A。',
   r'Two vertical parallel long straight wires X and Y are 10 cm apart and carry currents. The table lists the resultant field due to the two currents at points on line XY at distance $x$ from X (positive values mean the field points one way, negative values the opposite way). The current in X is 2.0 A.',
   [P(1, 1, r'合磁場為零的點與 X 相距多遠？', r'How far from X is the point of zero resultant field?', r'2.0 cm', r'2.0 cm', '1'),
    P(1, 2, r'兩導線中的電流方向相同還是相反？說明理由。', r'Are the currents in the two wires in the same or opposite directions? Give a reason.',
      r'相同：零點在兩導線之間，兩個磁場在該處方向相反。', r'The same: the neutral point is between the wires, where the two fields are opposite.', '1'),
    P(2, 3, r'求 Y 中的電流。', r'Find the current in Y.',
      r'$\dfrac{2.0}{2.0}=\dfrac{I_Y}{8.0}$（1M）；$I_Y=%s$ A（1A）' % sf(Iy, 2), r'$\dfrac{2.0}{2.0}=\dfrac{I_Y}{8.0}$ (1M); $I_Y=%s$ A (1A)' % sf(Iy, 2), '1M+1A'),
    P(1, 2, r'用 (c) 的答案驗證表中 $x=6$ cm 的數據。', r'Use your answer to (c) to verify the value at $x=6$ cm in the table.',
      r'$B=\dfrac{\mu_0}{2\pi}\left(\dfrac{2.0}{0.06}-\dfrac{8.0}{0.04}\right)=%s\ \mu$T，與表中數據相符。' % sf(vals[-1], 2),
      r'$B=\dfrac{\mu_0}{2\pi}\left(\dfrac{2.0}{0.06}-\dfrac{8.0}{0.04}\right)=%s\ \mu$T, which agrees with the table.' % sf(vals[-1], 2), '1')],
   fig=tabfig(['$x$ / cm'] + [str(x) for x in xs_t], [[r'$B$ / $\mu$T'] + vs]))

# CQ17 中：設計中點磁場
Bt, d = 1.0e-4, 0.04
I = Bt / 2 * (d / 2) / K
sq(2, r'一名學生要用兩條相距 4.0 cm 的平行長直導線，在兩導線連線的中點產生 $1.0\times10^{-4}$ T 的磁場。兩導線載有大小相等、方向相反的電流。' + MUZ,
   r'A student wants to use two parallel long straight wires 4.0 cm apart to produce a field of $1.0\times10^{-4}$ T at the mid-point of the line joining them. The wires carry equal currents in opposite directions.' + MUE,
   [P(2, 3, r'解釋為何兩個電流要方向相反。', r'Explain why the two currents should be in opposite directions.',
      r'電流反向時，兩導線在中點的磁場方向相同（1），互相加強；若電流同向，兩個磁場會抵消，中點磁場為零（1）。',
      r'With opposite currents, the two fields at the mid-point are in the same direction (1) and reinforce each other; with currents in the same direction they would cancel and give zero (1).', '1+1'),
    P(2, 3, r'計算所需的電流。', r'Calculate the current needed.',
      r'每條導線須產生 $5.0\times10^{-5}$ T：$5.0\times10^{-5}=%s$（1M）；$I=%s$ A（1A）' % (SUB('I', '0.020'), sf(I, 2)),
      r'Each wire must give $5.0\times10^{-5}$ T: $5.0\times10^{-5}=%s$ (1M); $I=%s$ A (1A)' % (SUB('I', '0.020'), sf(I, 2)), '1M+1A'),
    P(2, 2, r'提出兩個可以令中點磁場加倍的方法。', r'Suggest two ways to double the field at the mid-point.',
      r'把兩條導線的電流都加倍（1）；把兩導線的距離減半（1）。', r'Double both currents (1); halve the separation of the wires (1).', '1+1')])

# CQ19 中
b = K * (3.0 - 1.0) / 0.04
sq(2, r'一名學生說：「兩條平行長直導線連線的中點，合磁場一定是零。」',
   r'A student says, ‘The resultant field at the mid-point of the line joining two parallel long straight wires must be zero.’',
   [P(2, 3, r'說明在甚麼情況下這說法才正確，並解釋。', r'State under what conditions this statement is correct, and explain.',
      r'兩電流大小相等、方向相同（1）；中點與兩導線等距，兩個磁場大小相等、方向相反而抵消（1）。',
      r'The currents are equal and in the same direction (1); the mid-point is equidistant from the wires, so the two fields are equal and opposite and cancel (1).', '1+1'),
    P(2, 3, r'兩導線相距 8.0 cm，分別載有 3.0 A 和 1.0 A 方向相同的電流。計算中點的合磁場強度。' + MUZ, r'The wires are 8.0 cm apart and carry 3.0 A and 1.0 A in the same direction. Calculate the resultant field strength at the mid-point.' + MUE,
      r'$B=\dfrac{\mu_0}{2\pi(0.040)}(3.0-1.0)$（1M）$=%s$ T（1A）' % sci(b), r'$B=\dfrac{\mu_0}{2\pi(0.040)}(3.0-1.0)$ (1M) $=%s$ T (1A)' % sci(b), '1M+1A')])

# CQ12 難：指南針在兩條豎直導線之間（俯視）
I, d, BE = 3.0, 6, 3.0e-5
ws = [X(0, 0, 1, I), X(0, d, -1, I)]  # X 在南（向上電流），Y 在北（向下電流）
BM = Bf(ws, (0, d / 2, 0))
assert cmpd(BM) == 'W'
th = math.degrees(math.atan(mag(BM) / BE))


def fig_cq12(L):
    b = PIC + r'\draw (-2.0,-0.8) rectangle (2.6,3.8);'
    b += wlab(0, 0, 'out', 'X', 'right') + wlab(0, 3.0, 'in', 'Y', 'right') + r'\draw[gray,dashed] (0,0.2) -- (0,2.8);'
    b += pt(0, 1.5, 'M', 'left') + dim(1.0, 0, 1.0, 3.0, '6.0 cm', 'right')
    b += northarrow(3.2, 1.2, L)
    b += r'\node[below,font=\footnotesize] at (0,-0.8) {%s};' % ('俯視圖' if L == 'zh' else 'top view')
    return b + END


sq(3, r'兩條豎直的平行長直導線 X 和 Y 穿過一張水平卡紙，各載有 3.0 A 的電流：X 的電流向上，Y 的電流向下。X 在 Y 正南面 6.0 cm。一個小指南針放在 XY 的中點 M（下圖為俯視圖）。地球磁場的水平分量為 $3.0\times10^{-5}$ T，指向北。' + MUZ,
   r'Two vertical parallel long straight wires X and Y pass through a horizontal card, each carrying 3.0 A: upwards in X and downwards in Y. X is 6.0 cm due south of Y. A small compass is placed at M, the mid-point of XY (the figure is a top view). The horizontal component of the Earth’s magnetic field is $3.0\times10^{-5}$ T, pointing north.' + MUE,
   [P(2, 2, r'X 和 Y 各自在 M 點所產生的磁場指向哪方？', r'In which direction does the field at M due to X, and that due to Y, point?',
      r'X：指向西（1）；Y：指向西（1）', r'X: west (1); Y: west (1)', '1+1'),
    P(2, 3, r'計算兩條導線在 M 點所產生的合磁場強度。', r'Calculate the resultant field strength at M due to the two wires.',
      r'每條：$%s=%s$ T（1M）；合磁場 $=%s$ T（1A）' % (SUB('3.0', '0.030'), sci(K * I / 0.03), sci(mag(BM))),
      r'Each: $%s=%s$ T (1M); resultant $=%s$ T (1A)' % (SUB('3.0', '0.030'), sci(K * I / 0.03), sci(mag(BM))), '1M+1A'),
    P(2, 3, r'指南針靜止時，其 N 極指向哪方？', r'In which direction does the N-pole of the compass point when it comes to rest?',
      r'$\tan\theta=\dfrac{%s}{3.0\times10^{-5}}$（1M）；$\theta=%s^\circ$，即北偏西 $%s^\circ$（1A）' % (sci(mag(BM)), sf(th, 2), sf(th, 2)),
      r'$\tan\theta=\dfrac{%s}{3.0\times10^{-5}}$ (1M); $\theta=%s^\circ$, i.e. N $%s^\circ$ W (1A)' % (sci(mag(BM)), sf(th, 2), sf(th, 2)), '1M+1A')],
   **figs(fig_cq12))

# CQ18 難：互相垂直的兩條導線（紙面上）
w1 = ((0, 0, 0), (1, 0, 0), 1)
w2v = ((0, 0, 0), (0, 1, 0), 1)
assert mag(Bf([w1, w2v], (2, 2, 0))) < 1e-15 and mag(Bf([w1, w2v], (-2, -2, 0))) < 1e-15
assert dn(Bf([w1, w2v], (-2, 2, 0))) == 'out' and dn(Bf([w1, w2v], (2, -2, 0))) == 'in'
assert mag(Bf([w1, ((0, 0, 0), (0, 1, 0), 2)], (2, 1, 0))) < 1e-15
sq(3, r'兩條長直導線 L$_1$ 和 L$_2$ 放在紙面上，互相垂直並在 O 點交叉（兩導線互相絕緣）。L$_1$ 的電流向右，L$_2$ 的電流向上。兩導線把紙面分成 I、II、III、IV 四個區域（見下圖）。',
   r'Two long straight wires L$_1$ and L$_2$ lie on the paper, perpendicular to each other and crossing at O (they are insulated from each other). The current in L$_1$ is to the right and that in L$_2$ is upwards. The wires divide the paper into four regions I, II, III and IV (see figure).',
   [P(2, 3, r'兩導線的電流相等。在哪些區域內合磁場可能為零？解釋你的答案。', r'The two currents are equal. In which regions may the resultant field be zero? Explain your answer.',
      r'區域 I 和 III（1）。在這兩個區域，L$_1$ 和 L$_2$ 的磁場一個出紙、一個入紙，方向相反；在 II 和 IV 兩者同向（1）。',
      r'Regions I and III (1). There, the fields of L$_1$ and L$_2$ are one out of and one into the paper, i.e. opposite; in II and IV they are in the same direction (1).', '1+1'),
    P(1, 2, r'描述合磁場為零的點的位置。', r'Describe the positions of the points where the resultant field is zero.',
      r'與兩導線距離相等的點，即在區域 I 和 III 內，穿過 O、與兩導線成 $45^\circ$ 的直線上。', r'Points equidistant from the two wires, i.e. on the line through O at $45^\circ$ to both wires, in regions I and III.', '1'),
    P(2, 3, r'若 L$_2$ 的電流加倍，在區域 I 內一點合磁場為零，求該點與 L$_2$ 的距離和與 L$_1$ 的距離之比。', r'If the current in L$_2$ is doubled, a point in region I has zero resultant field. Find the ratio of its distance from L$_2$ to its distance from L$_1$.',
      r'$\dfrac{I}{r_1}=\dfrac{2I}{r_2}$（1M）；$r_2:r_1=2:1$（1A）', r'$\dfrac{I}{r_1}=\dfrac{2I}{r_2}$ (1M); $r_2:r_1=2:1$ (1A)', '1M+1A')],
   fig=PIC + wline(-2.2, 0, 2.2, 0, '', 'above', 0.78) + r'\node[right] at (2.2,0) {L$_1$};'
   + wline(0, -1.8, 0, 1.8, '', 'left', 0.78) + r'\node[above] at (0,1.8) {L$_2$};' + r'\node[below left] at (0,0) {O};'
   + r'\node at (1.2,0.9) {I}; \node at (-1.2,0.9) {II}; \node at (-1.2,-0.9) {III}; \node at (1.2,-0.9) {IV};' + END)

# CQ20 難：由兩個中點磁場值求兩個電流
d = 0.10
per = K / (d / 2)
Bs, Bo = 2.4e-5, 5.6e-5
Ix_ = (Bs + Bo) / 2 / per
Iy_ = (Bo - Bs) / 2 / per
assert abs(Ix_ - 10) < 1e-9 and abs(Iy_ - 4) < 1e-9
sq(3, r'兩條平行長直導線 X 和 Y 相距 10 cm，分別載有電流 $I_X$ 和 $I_Y$（$I_X>I_Y$）。兩電流方向相同時，兩導線連線中點的合磁場強度為 $2.4\times10^{-5}$ T；把 Y 的電流反向（大小不變）後，中點的合磁場強度為 $5.6\times10^{-5}$ T。' + MUZ,
   r'Two parallel long straight wires X and Y are 10 cm apart and carry currents $I_X$ and $I_Y$ ($I_X>I_Y$). With the currents in the same direction, the resultant field strength at the mid-point of the line joining them is $2.4\times10^{-5}$ T. When the current in Y is reversed (same size), the resultant field strength at the mid-point is $5.6\times10^{-5}$ T.' + MUE,
   [P(1, 2, r'解釋為何把 Y 的電流反向後中點的磁場增強。', r'Explain why the field at the mid-point increases when the current in Y is reversed.',
      r'反向前兩個磁場在中點方向相反而互相削弱；反向後兩者方向相同而相加。', r'Before reversal the two fields at the mid-point are opposite and partly cancel; after reversal they are in the same direction and add.', '1'),
    P(2, 3, r'以 $I_X$ 和 $I_Y$ 寫出兩條方程。', r'Write down two equations in $I_X$ and $I_Y$.',
      r'$\dfrac{\mu_0}{2\pi(0.050)}(I_X-I_Y)=2.4\times10^{-5}$（1）；$\dfrac{\mu_0}{2\pi(0.050)}(I_X+I_Y)=5.6\times10^{-5}$（1）',
      r'$\dfrac{\mu_0}{2\pi(0.050)}(I_X-I_Y)=2.4\times10^{-5}$ (1); $\dfrac{\mu_0}{2\pi(0.050)}(I_X+I_Y)=5.6\times10^{-5}$ (1)', '1+1'),
    P(2, 3, r'求 $I_X$ 和 $I_Y$。', r'Find $I_X$ and $I_Y$.',
      r'$I_X-I_Y=6.0$ A，$I_X+I_Y=14$ A（1M）；$I_X=%s$ A，$I_Y=%s$ A（1A）' % (sf(Ix_, 2), sf(Iy_, 2)),
      r'$I_X-I_Y=6.0$ A, $I_X+I_Y=14$ A (1M); $I_X=%s$ A, $I_Y=%s$ A (1A)' % (sf(Ix_, 2), sf(Iy_, 2)), '1M+1A')])

# CQ22 難：由零點位置推斷
Ix, d, xN = 2.0, 6, 4
Iy = Ix * (xN + d) / xN
ws = tw(1, -1, Ix, Iy, d)
assert mag(Bf(ws, (-xN, 0, 0))) < 1e-15
Bm = K * (Ix + Iy) / 0.03
assert abs(mag(Bf(ws, (3, 0, 0))) - Bm) < 1e-12
sq(3, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 6.0 cm，Y 在 X 的右方。X 載有 2.0 A 的電流。一名學生發現，在 X 左方 4.0 cm 的一點 N，合磁場為零（見下圖）。' + MUZ,
   r'Two parallel long straight wires X and Y are perpendicular to the paper and 6.0 cm apart, with Y to the right of X. X carries a current of 2.0 A. A student finds that the resultant field is zero at point N, 4.0 cm to the left of X (see figure).' + MUE,
   [P(2, 3, r'兩電流的方向相同還是相反？哪一條導線的電流較大？解釋你的答案。', r'Are the two currents in the same or opposite directions? Which wire carries the larger current? Explain your answer.',
      r'相反：零點在兩導線外面，同向電流在外面的磁場會相加（1）。Y 的電流較大：N 離 X 較近，X 的電流必須較小，兩個磁場才可能相等（1）。',
      r'Opposite: the neutral point is outside the wires, where fields of same-direction currents would add (1). Y carries the larger current: N is nearer to X, so X’s current must be smaller for the fields to be equal (1).', '1+1'),
    P(2, 3, r'求 Y 中的電流。', r'Find the current in Y.',
      r'$\dfrac{2.0}{4.0}=\dfrac{I_Y}{10}$（1M）；$I_Y=%s$ A（1A）' % sf(Iy, 2), r'$\dfrac{2.0}{4.0}=\dfrac{I_Y}{10}$ (1M); $I_Y=%s$ A (1A)' % sf(Iy, 2), '1M+1A'),
    P(2, 3, r'計算 XY 中點的合磁場強度。', r'Calculate the resultant field strength at the mid-point of XY.',
      r'兩磁場在中點同向：$B=\dfrac{\mu_0}{2\pi(0.030)}(2.0+%s)$（1M）$=%s$ T（1A）' % (sf(Iy, 2), sci(Bm)),
      r'The fields add at the mid-point: $B=\dfrac{\mu_0}{2\pi(0.030)}(2.0+%s)$ (1M) $=%s$ T (1A)' % (sf(Iy, 2), sci(Bm)), '1M+1A')],
   fig=PIC + r'\draw[gray,dashed] (-2.4,0) -- (3.8,0);' + r'\draw[line width=0.8pt,fill=white] (0,0) circle (0.2); \node[above,inner sep=2pt] at (0,0.2) {X};'
   + r'\draw[line width=0.8pt,fill=white] (3,0) circle (0.2); \node[above,inner sep=2pt] at (3,0.2) {Y};'
   + pt(-2, 0, 'N', 'above') + dim(-2, -0.6, 0, -0.6, '4.0 cm') + dim(0, -0.6, 3, -0.6, '6.0 cm') + END)

# ---------------- combine S ----------------
I, d = 4.0, 0.10
b1 = K * I / 0.05
s(1, 2, 3, r'兩條平行長直導線相距 10 cm，各載有 4.0 A 的電流，方向相反。計算兩導線連線中點的合磁場強度。' + MUZ,
  r'Two parallel long straight wires 10 cm apart each carry 4.0 A in opposite directions. Calculate the resultant field strength at the mid-point of the line joining them.' + MUE,
  r'每條：$%s=%s$ T（1M）；兩者同向，合磁場 $=%s$ T（1A）' % (SUB('4.0', '0.050'), sci(b1), sci(2 * b1)),
  r'Each: $%s=%s$ T (1M); they add, resultant $=%s$ T (1A)' % (SUB('4.0', '0.050'), sci(b1), sci(2 * b1)))

b = K * (5.0 - 2.0) / 0.05
s(1, 2, 3, r'兩條平行長直導線相距 10 cm，分別載有 5.0 A 和 2.0 A 的電流，方向相同。計算兩導線連線中點的合磁場強度。' + MUZ,
  r'Two parallel long straight wires 10 cm apart carry 5.0 A and 2.0 A in the same direction. Calculate the resultant field strength at the mid-point of the line joining them.' + MUE,
  r'兩磁場反向：$B=\dfrac{\mu_0}{2\pi(0.050)}(5.0-2.0)$（1M）$=%s$ T（1A）' % sci(b),
  r'The fields are opposite: $B=\dfrac{\mu_0}{2\pi(0.050)}(5.0-2.0)$ (1M) $=%s$ T (1A)' % sci(b))

x = 9.0 * 3.0 / 9.0
s(1, 2, 3, r'兩條平行長直導線相距 9.0 cm，分別載有 3.0 A 和 6.0 A 方向相同的電流。求兩導線之間合磁場為零的點與 3.0 A 導線的距離。',
  r'Two parallel long straight wires 9.0 cm apart carry 3.0 A and 6.0 A in the same direction. Find the distance from the 3.0 A wire of the point between the wires where the resultant field is zero.',
  r'$\dfrac{3.0}{x}=\dfrac{6.0}{9.0-x}$（1M）；$x=%s$ cm（1A）' % sf(x, 2), r'$\dfrac{3.0}{x}=\dfrac{6.0}{9.0-x}$ (1M); $x=%s$ cm (1A)' % sf(x, 2))
assert mag(Bf(tw(1, 1, 3.0, 6.0, 9), (x, 0, 0))) < 1e-15

w2 = [((0, 3, 0), (1, 0, 0), 1.5), ((0, -3, 0), (-1, 0, 0), 1.5)]
Bm = Bf(w2, (0, 0, 0))
assert dn(Bm) == 'in'
s(1, 2, 3, r'兩條平行長直導線放在紙面上，相距 6.0 cm，各載有 1.5 A 的電流：上面的導線電流向右，下面的導線電流向左。計算兩導線之間正中一點的合磁場強度，並寫出其方向。' + MUZ,
  r'Two parallel long straight wires lie on the paper 6.0 cm apart, each carrying 1.5 A: to the right in the upper wire and to the left in the lower wire. Calculate the resultant field strength at the point midway between them and state its direction.' + MUE,
  r'$B=2\times%s$（1M）$=%s$ T，入紙（1A）' % (SUB('1.5', '0.030'), sci(mag(Bm))), r'$B=2\times%s$ (1M) $=%s$ T, into the paper (1A)' % (SUB('1.5', '0.030'), sci(mag(Bm))))

y = 2.0 * 6 / (5.0 - 2.0)
assert mag(Bf(tw(1, -1, 5.0, 2.0, 6), (6 + y, 0, 0))) < 1e-15
s(2, 3, 4, r'兩條平行長直導線相距 6.0 cm，分別載有 2.0 A 和 5.0 A 方向相反的電流。在兩導線所在、垂直於導線的直線上，求合磁場為零的點的位置。',
  r'Two parallel long straight wires 6.0 cm apart carry 2.0 A and 5.0 A in opposite directions. On the line perpendicular to the wires through both of them, find the position of the point where the resultant field is zero.',
  r'零點在兩導線外面，靠近 2.0 A 導線一方（1）；$\dfrac{2.0}{y}=\dfrac{5.0}{y+6.0}$（1M）；$y=%s$ cm，即在 2.0 A 導線外側 %s cm（1A）' % (sf(y, 2), sf(y, 2)),
  r'The point is outside the wires, on the side of the 2.0 A wire (1); $\dfrac{2.0}{y}=\dfrac{5.0}{y+6.0}$ (1M); $y=%s$ cm, i.e. %s cm beyond the 2.0 A wire (1A)' % (sf(y, 2), sf(y, 2)))

Ix, d, R = 3.0, 6, 10
Iy = Ix * (R - d) / R
assert mag(Bf(tw(1, -1, Ix, Iy, d), (R, 0, 0))) < 1e-15
s(2, 3, 4, r'兩條平行長直導線 X 和 Y 相距 6.0 cm，X 載有 3.0 A 的電流。R 在 XY 的延長線上，位於 Y 外側，與 X 相距 10 cm。若 R 點的合磁場為零，求 Y 中的電流大小，並說明其方向與 X 的電流方向有何關係。',
  r'Two parallel long straight wires X and Y are 6.0 cm apart and X carries 3.0 A. R is on the extension of XY beyond Y, 10 cm from X. If the resultant field at R is zero, find the size of the current in Y and state how its direction is related to that of the current in X.',
  r'$\dfrac{3.0}{10}=\dfrac{I_Y}{4.0}$（1M）；$I_Y=%s$ A（1A）；與 X 的電流方向相反（1A）' % sf(Iy, 2),
  r'$\dfrac{3.0}{10}=\dfrac{I_Y}{4.0}$ (1M); $I_Y=%s$ A (1A); opposite to the current in X (1A)' % sf(Iy, 2))

d = 2.0 + 2.0 * 8.0 / 2.0
assert mag(Bf(tw(1, 1, 2.0, 8.0, d), (2, 0, 0))) < 1e-15
s(2, 2, 3, r'兩條平行長直導線分別載有 2.0 A 和 8.0 A 方向相同的電流。兩導線之間合磁場為零的點與 2.0 A 導線相距 2.0 cm。求兩導線的距離。',
  r'Two parallel long straight wires carry 2.0 A and 8.0 A in the same direction. The point between them where the resultant field is zero is 2.0 cm from the 2.0 A wire. Find the separation of the wires.',
  r'$\dfrac{2.0}{2.0}=\dfrac{8.0}{r}$，$r=8.0$ cm（1M）；距離 $=2.0+8.0=%s$ cm（1A）' % sf(d, 2), r'$\dfrac{2.0}{2.0}=\dfrac{8.0}{r}$, $r=8.0$ cm (1M); separation $=2.0+8.0=%s$ cm (1A)' % sf(d, 2))

x = 8 * 3.0 / 4.0
w2 = [((0, 0, 0), (1, 0, 0), 3.0), ((0, -8, 0), (1, 0, 0), 1.0)]
assert mag(Bf(w2, (0, -x, 0))) < 1e-15
s(2, 2, 3, r'兩條平行長直導線放在紙面上，相距 8.0 cm，分別載有 3.0 A 和 1.0 A 的電流，兩者都向右。求紙面上合磁場為零的點與 3.0 A 導線的距離。',
  r'Two parallel long straight wires lie on the paper 8.0 cm apart, carrying 3.0 A and 1.0 A, both to the right. Find the distance from the 3.0 A wire of the points on the paper where the resultant field is zero.',
  r'零點在兩導線之間：$\dfrac{3.0}{x}=\dfrac{1.0}{8.0-x}$（1M）；$x=%s$ cm（1A）' % sf(x, 2), r'Between the wires: $\dfrac{3.0}{x}=\dfrac{1.0}{8.0-x}$ (1M); $x=%s$ cm (1A)' % sf(x, 2))

I = 3.0
b = K * I * (1 / 0.03 - 1 / 0.09)
assert abs(mag(Bf(tw(1, -1, I, I, 6), (-3, 0, 0))) - b) < 1e-12
s(2, 3, 4, r'兩條平行長直導線 X 和 Y 相距 6.0 cm，各載有 3.0 A 方向相反的電流。P 在 YX 的延長線上，位於 X 外側 3.0 cm。計算 P 點的合磁場強度。' + MUZ,
  r'Two parallel long straight wires X and Y are 6.0 cm apart, each carrying 3.0 A in opposite directions. P is on the extension of YX, 3.0 cm beyond X. Calculate the resultant field strength at P.' + MUE,
  r'P 與 X 相距 0.030 m、與 Y 相距 0.090 m，兩磁場反向（1）；$B=\dfrac{\mu_0(3.0)}{2\pi}\left(\dfrac{1}{0.030}-\dfrac{1}{0.090}\right)$（1M）$=%s$ T（1A）' % sci(b),
  r'P is 0.030 m from X and 0.090 m from Y; the fields are opposite (1); $B=\dfrac{\mu_0(3.0)}{2\pi}\left(\dfrac{1}{0.030}-\dfrac{1}{0.090}\right)$ (1M) $=%s$ T (1A)' % sci(b))

Bt, d = 4.8e-5, 0.05
I = Bt / 2 * (d / 2) / K
s(2, 2, 3, r'兩條平行長直導線相距 5.0 cm，載有大小相等、方向相反的電流。兩導線連線中點的合磁場強度為 $4.8\times10^{-5}$ T。求每條導線中的電流。' + MUZ,
  r'Two parallel long straight wires 5.0 cm apart carry equal currents in opposite directions. The resultant field strength at the mid-point of the line joining them is $4.8\times10^{-5}$ T. Find the current in each wire.' + MUE,
  r'每條導線在中點：$2.4\times10^{-5}=%s$（1M）；$I=%s$ A（1A）' % (SUB('I', '0.025'), sf(I, 2)),
  r'Each wire at the mid-point: $2.4\times10^{-5}=%s$ (1M); $I=%s$ A (1A)' % (SUB('I', '0.025'), sf(I, 2)))

# CS9 難：3-4-5
I = 6.0
Xp, Yp, Pp = (0, 0, 0), (5, 0, 0), (1.8, 2.4, 0)
ws = [((Xp), (0, 0, 1), I), ((Yp), (0, 0, 1), I)]
B = Bf(ws, Pp)
assert abs(mag(B) - 5.0e-5) < 1e-12
s(3, 3, 4, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 5.0 cm，各載有 6.0 A 出紙的電流。P 與 X 相距 3.0 cm、與 Y 相距 4.0 cm（見下圖）。計算 P 點的合磁場強度。' + MUZ,
  r'Two parallel long straight wires X and Y are perpendicular to the paper and 5.0 cm apart, each carrying 6.0 A out of the paper. P is 3.0 cm from X and 4.0 cm from Y (see figure). Calculate the resultant field strength at P.' + MUE,
  r'$B_X=%s=4.0\times10^{-5}$ T，$B_Y=%s=3.0\times10^{-5}$ T（1M）；$3^2+4^2=5^2$，XP 與 YP 互相垂直，所以兩個磁場也互相垂直（1）；$B=\sqrt{(4.0)^2+(3.0)^2}\times10^{-5}=%s$ T（1A）' % (SUB('6.0', '0.030'), SUB('6.0', '0.040'), sci(mag(B))),
  r'$B_X=%s=4.0\times10^{-5}$ T, $B_Y=%s=3.0\times10^{-5}$ T (1M); since $3^2+4^2=5^2$, XP is perpendicular to YP, so the two fields are perpendicular too (1); $B=\sqrt{(4.0)^2+(3.0)^2}\times10^{-5}=%s$ T (1A)' % (SUB('6.0', '0.030'), SUB('6.0', '0.040'), sci(mag(B))),
  fig=PIC + wlab(0, 0, 'out', 'X', 'below left') + wlab(3.0, 0, 'out', 'Y', 'below right') + pt(1.08, 1.44, 'P', 'above')
  + r'\draw[gray,dashed] (0.12,0.16) -- (1.08,1.44) -- (2.84,0.12) (0.2,0) -- (2.8,0);'
  + r'\node[above left,inner sep=1pt] at (0.54,0.72) {3.0 cm}; \node[above right,inner sep=1pt] at (2.04,0.72) {4.0 cm};'
  + dim(0, -0.75, 3.0, -0.75, '5.0 cm') + END)

# CS11 難：交叉導線
I = 6.0
w1 = ((0, 0, 0), (1, 0, 0), I)
w2v = ((0, 0, 0), (0, 1, 0), I)
B = Bf([w1, w2v], (4, 3, 0))
assert dn(B) == 'out' and abs(mag(B) - 1.0e-5) < 1e-12
s(3, 3, 4, r'兩條長直導線 L$_1$ 和 L$_2$ 放在紙面上，互相垂直並在 O 點交叉（互相絕緣），各載有 6.0 A 的電流：L$_1$ 向右，L$_2$ 向上。P 在紙面上，位於 L$_1$ 上方 3.0 cm、L$_2$ 右方 4.0 cm（見下圖）。計算 P 點的合磁場的大小，並寫出其方向。' + MUZ,
  r'Two long straight wires L$_1$ and L$_2$ lie on the paper, perpendicular to each other and crossing at O (insulated from each other). Each carries 6.0 A: to the right in L$_1$ and upwards in L$_2$. P is on the paper, 3.0 cm above L$_1$ and 4.0 cm to the right of L$_2$ (see figure). Calculate the magnitude of the resultant field at P and state its direction.' + MUE,
  r'L$_1$ 在 P：$%s=4.0\times10^{-5}$ T，出紙；L$_2$ 在 P：$%s=3.0\times10^{-5}$ T，入紙（1M）；合磁場 $=%s$ T（1A），出紙（1A）' % (SUB('6.0', '0.030'), SUB('6.0', '0.040'), sci(mag(B))),
  r'L$_1$ at P: $%s=4.0\times10^{-5}$ T, out of the paper; L$_2$ at P: $%s=3.0\times10^{-5}$ T, into the paper (1M); resultant $=%s$ T (1A), out of the paper (1A)' % (SUB('6.0', '0.030'), SUB('6.0', '0.040'), sci(mag(B))),
  fig=PIC + wline(-1.6, 0, 3.0, 0, '', 'above', 0.6) + r'\node[right] at (3.0,0) {L$_1$};'
  + wline(0, -1.2, 0, 2.4, '', 'left', 0.2) + r'\node[above] at (0,2.4) {L$_2$};' + r'\node[below left] at (0,0) {O};'
  + pt(2.0, 1.5, 'P', 'above right') + r'\draw[gray,dashed] (2.0,0) -- (2.0,1.5) -- (0,1.5);'
  + dim(2.4, 0, 2.4, 1.5, '3.0 cm', 'right') + dim(0, 1.95, 2.0, 1.95, '4.0 cm', 'above') + END)

# CS14 難：由合磁場求 Y 的電流
Ix = 6.0
bX = K * Ix / 0.03
need = bX - 1.6e-5
Iy = need * 0.05 / K
ws = tw(1, 1, Ix, Iy, 8)
B = Bf(ws, (3, 0, 0))
assert dn(B) == 'up' and abs(mag(B) - 1.6e-5) < 1e-12
s(3, 3, 4, r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 8.0 cm，X 在左、Y 在右。X 載有 6.0 A 出紙的電流。P 在 XY 上，與 X 相距 3.0 cm。P 點的合磁場為 $1.6\times10^{-5}$ T，向上。求 Y 中的電流大小及方向。' + MUZ,
  r'Two parallel long straight wires X and Y are perpendicular to the paper and 8.0 cm apart, X on the left and Y on the right. X carries 6.0 A out of the paper. P is on XY, 3.0 cm from X. The resultant field at P is $1.6\times10^{-5}$ T upwards. Find the size and direction of the current in Y.' + MUE,
  r'X 在 P：$%s=4.0\times10^{-5}$ T，向上（1M）；Y 在 P 須產生 $4.0\times10^{-5}-1.6\times10^{-5}=2.4\times10^{-5}$ T 向下的磁場，P 在 Y 左方，所以 Y 的電流出紙（1A）；$I_Y=\dfrac{2\pi(0.050)(2.4\times10^{-5})}{4\pi\times10^{-7}}=%s$ A（1A）' % (SUB('6.0', '0.030'), sf(Iy, 2)),
  r'X at P: $%s=4.0\times10^{-5}$ T upwards (1M); Y must give $4.0\times10^{-5}-1.6\times10^{-5}=2.4\times10^{-5}$ T downwards at P; P is to the left of Y, so Y’s current is out of the paper (1A); $I_Y=\dfrac{2\pi(0.050)(2.4\times10^{-5})}{4\pi\times10^{-7}}=%s$ A (1A)' % (SUB('6.0', '0.030'), sf(Iy, 2)))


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
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('combine', 'MC'): 33, ('combine', 'SQ'): 20, ('combine', 'S'): 13,
                           ('wire', 'MC'): 17, ('wire', 'SQ'): 10, ('wire', 'S'): 7}), cnt
    return cnt, Counter(q['diff'] for q in Q), Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_r = _selfcheck()
if __name__ == '__main__':
    print(_r)
    print('有圖', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))
