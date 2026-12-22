# B1 新題（批次 B1-b1）：距離與位移、標量與向量
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'dist': {'zh': '距離與位移', 'en': 'Distance and displacement'},
          'scalar': {'zh': '標量與向量、物理量及單位', 'en': 'Scalars, vectors and units'}}
T = 'dist'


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
    """科學記數：a\\times10^{b}（不含 $）。"""
    e = math.floor(math.log10(abs(x)) + 1e-12)
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def g(x):
    """簡單數字（去尾 0）；放在 $...$ 內。"""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def g1(x):
    """一位小數。"""
    s = '%.1f' % x
    return '0.0' if s == '-0.0' else s


MS = r'm s$^{-1}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>=Stealth]'
END = r'\end{tikzpicture}'


def midarrow(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def numline(L, lo, hi, step, sc, pts=None, unit='m', pos=None, path=None, cones=None, lab_every=1, ptdown=False):
    """水平數線。pts={標籤: x}；pos=(zh, en) 正方向文字；path=[x0,x1,...] 在上方畫分段箭嘴。"""
    X = lambda v: (v - lo) * sc
    W = X(hi)
    b = PIC + r'\draw[thick] (%.3f,0) -- (%.3f,0);' % (-0.3, W + 0.3)
    n = int(round((hi - lo) / step))
    for i in range(n + 1):
        v = lo + i * step
        b += r'\draw (%.3f,-0.1) -- (%.3f,0.1);' % (X(v), X(v))
        if i % lab_every == 0:
            b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,-0.1) {$%s$};' % (X(v), g(v))
    b += r'\node[right,font=\footnotesize] at (%.3f,-0.35) {(%s)};' % (W + 0.3, unit)
    if pts:
        for k, v in pts.items():
            b += r'\fill (%.3f,0) circle (2pt);' % X(v)
            if ptdown:
                b += r'\node[below,inner sep=2pt] at (%.3f,-0.5) {%s};' % (X(v), k)
            else:
                b += r'\node[above,inner sep=3pt] at (%.3f,0.05) {%s};' % (X(v), k)
    if cones:
        for v in cones:
            b += r'\filldraw[fill=gray!40] (%.3f,0) -- (%.3f,0.42) -- (%.3f,0) -- cycle;' % (X(v) - 0.15, X(v), X(v) + 0.15)
    if path:
        y = 0.75
        for i in range(len(path) - 1):
            b += r'\draw[thick,->] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(path[i]), y, X(path[i + 1]), y)
            b += r'\draw[densely dotted,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(path[i + 1]), y, X(path[i + 1]), y + 0.35)
            y += 0.35
    if pos:
        t = pos[0] if L == 'zh' else pos[1]
        yy = 0.75 + (0.35 * (len(path) - 1) + 0.3 if path else 0.25)
        b += r'\draw[thick,->] (%.3f,%.3f) -- (%.3f,%.3f) node[right] {%s};' % (W - 1.2, yy, W - 0.2, yy, t)
    return b + END


def vaxis(lo, hi, step, sc, right=None, left=None, path=None, unit='m', ground=None, lab_every=1):
    """豎直刻度。right={y: 文字}（右邊）、left={文字: y}（左邊點）；path=[y0,y1,..] 在右邊畫分段箭嘴。"""
    Y = lambda v: (v - lo) * sc
    b = PIC + r'\draw[thick] (0,%.3f) -- (0,%.3f);' % (-0.3, Y(hi) + 0.3)
    n = int(round((hi - lo) / step))
    for i in range(n + 1):
        v = lo + i * step
        b += r'\draw (-0.1,%.3f) -- (0.1,%.3f);' % (Y(v), Y(v))
        if i % lab_every == 0:
            b += r'\node[left,inner sep=2pt,font=\footnotesize] at (-0.1,%.3f) {$%s$};' % (Y(v), g(v))
    b += r'\node[above,font=\footnotesize] at (0,%.3f) {(%s)};' % (Y(hi) + 0.3, unit)
    if ground is not None:
        b += r'\draw[pattern=north east lines,draw=none] (-1.6,%.3f) rectangle (3.6,%.3f);' % (Y(ground) - 0.18, Y(ground))
        b += r'\draw (-1.6,%.3f) -- (3.6,%.3f);' % (Y(ground), Y(ground))
    if right:
        for v, t in right.items():
            b += r'\draw[densely dotted] (0.1,%.3f) -- (0.6,%.3f);' % (Y(v), Y(v))
            b += r'\node[right,inner sep=2pt] at (0.6,%.3f) {%s};' % (Y(v), t)
    if left:
        for t, v in left.items():
            b += r'\fill (0,%.3f) circle (2pt);' % Y(v)
    if path:
        x = 3.7
        for i in range(len(path) - 1):
            b += r'\draw[thick,->] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, Y(path[i]), x, Y(path[i + 1]))
            x += 0.35
    return b + END


def north(x, y, L):
    return r'\draw[thick,->] (%.3f,%.3f) -- ++(0,0.8) node[above,inner sep=1pt] {%s};' % (x, y, '北' if L == 'zh' else 'N')


def circ(L, r, rlab, pts, ccw=True, arc=None, comp=True):
    """圓形路徑。pts=[(標籤, 角度)]；arc=(a0,a1) 加粗並畫箭嘴的弧段。"""
    b = PIC + r'\draw[thick] (0,0) circle (%.3f);' % r
    b += r'\fill (0,0) circle (1.5pt); \node[below left,inner sep=1pt] at (0,0) {O};'
    b += r'\draw[dashed] (0,0) -- (%.3f,0) node[midway,above,inner sep=2pt] {%s};' % (r * math.cos(math.radians(30)) * 0 + r, rlab)
    for lab, a in pts:
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        b += r'\fill (%.3f,%.3f) circle (2pt);' % (r * c, r * s_)
        b += r'\node at (%.3f,%.3f) {%s};' % ((r + 0.35) * c, (r + 0.35) * s_, lab)
    if arc:
        a0, a1 = arc
        b += r'\draw[very thick] (%.3f,%.3f) arc[start angle=%g,end angle=%g,radius=%.3f];' % (
            r * math.cos(math.radians(a0)), r * math.sin(math.radians(a0)), a0, a1, r)
        am = a0 + (a1 - a0) * 0.35
        d = 1 if a1 > a0 else -1
        p1 = (r * math.cos(math.radians(am - 3 * d)), r * math.sin(math.radians(am - 3 * d)))
        p2 = (r * math.cos(math.radians(am + 3 * d)), r * math.sin(math.radians(am + 3 * d)))
        b += r'\draw[very thick,-{Stealth[length=2.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (p1 + p2)
    if comp:
        b += north(r + 1.0, -0.4, L)
    return b + END


def table(rows, cw=1.45, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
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


def tfigs(rows_zh, rows_en, **k):
    return {'fig_zh': table(rows_zh, **k), 'fig_en': table(rows_en, **k)}


# ---------------- 題目 helper ----------------
CHECK = []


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


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sts(correct, wrongs, letter):
    return st(correct), [st(w) for w in wrongs], letter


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


def pair(a, b, za='距離', zb='位移', ea='distance', eb='displacement'):
    """(距離, 位移) 選項。"""
    return ('%s：%s；%s：%s' % (za, a[0], zb, b[0]), '%s: %s; %s: %s' % (ea, a[1], eb, b[1]))


Q = []

# =====================================================================
# 距離與位移 MC（33 題）
# =====================================================================
T = 'dist'

# D-MC1 易：拋球回到手
h = 3.2
Q.append(mc(1,
    r'一名學生把一個球豎直向上拋出，球上升 %s m 後落回她的手中（拋出點與接球點相同）。由拋出至接住球，球走過的距離和球的位移分別是' % g1(h),
    r'A student throws a ball vertically upwards. The ball rises %s m and falls back into her hand (it is caught at the point of projection). From the throw to the catch, what are the distance travelled by the ball and its displacement?' % g1(h),
    pair(('$%s$ m' % g1(2 * h), '$%s$ m' % g1(2 * h)), ('0', '0')),
    [pair(('$%s$ m' % g1(h), '$%s$ m' % g1(h)), ('0', '0')),
     pair(('$%s$ m' % g1(2 * h), '$%s$ m' % g1(2 * h)), ('向上 $%s$ m' % g1(2 * h), '$%s$ m upwards' % g1(2 * h))),
     pair(('0', '0'), ('向上 $%s$ m' % g1(2 * h), '$%s$ m upwards' % g1(2 * h)))],
    'A',
    r'距離 $=%s+%s=%s$ m；球回到起點，位移 $=0$。B 只計上升一段；C、D 把距離當成位移。' % (g1(h), g1(h), g1(2 * h)),
    r'Distance $=%s+%s=%s$ m; the ball returns to its starting point, so displacement $=0$. B counts only the upward trip; C and D confuse distance with displacement.' % (g1(h), g1(h), g1(2 * h))))

# D-MC2 易：數線圖 P→Q
pP, pQ = -4, 6
Q.append(mc(1,
    r'圖中顯示一條沿東西方向的直路上的位置，取向東為正。一部玩具車由 P 駛到 Q。玩具車的位移是',
    r'The figure shows positions along a straight east–west road, taking east as positive. A toy car moves from P to Q. What is the displacement of the toy car?',
    '$+%s$ m' % g(pQ - pP), ['$+%s$ m' % g(pQ + pP), '$-%s$ m' % g(pQ - pP), '$+%s$ m' % g(pQ)], 'C',
    r'位移 $=x_\text{末}-x_\text{初}=(+6)-(-4)=+10$ m。A 用 $6+(-4)$；B 方向相反；D 只讀 Q 的位置。',
    r'Displacement $=x_\text{final}-x_\text{initial}=(+6)-(-4)=+10$ m. A uses $6+(-4)$; B has the wrong sign; D only reads the position of Q.',
    **figs(numline, -6, 8, 2, 0.62, pts={'P': pP, 'Q': pQ}, pos=('東 (+)', 'east (+)'))))

# D-MC3 易：判斷題
Q.append(mc(1,
    r'以下哪些陳述是正確的？\\(1) 位移可以是負數。\\(2) 走過的距離可以是負數。\\(3) 位移的大小不會大於走過的距離。',
    r'Which of the following statements is/are correct?\\(1) Displacement can be negative.\\(2) Distance travelled can be negative.\\(3) The magnitude of displacement is never greater than the distance travelled.',
    *sts('13', ['1', '12', '23'], 'B'),
    r'(1) 對：負號表示方向與正方向相反。(2) 錯：距離是路徑長度，不會是負數。(3) 對：兩點之間直線最短。',
    r'(1) Correct: the negative sign shows the direction is opposite to the positive direction. (2) Wrong: distance is a path length and is never negative. (3) Correct: the straight line is the shortest path between two points.'))

# D-MC4 易：走廊來回
a1, a2, a3 = 25, 40, 10
disp = a1 - a2 + a3
Q.append(mc(1,
    r'取向北為正。一名清潔工人在一條南北向的直走廊上先向北走 %d m，再向南走 %d m，然後向北走 %d m。她的位移是' % (a1, a2, a3),
    r'Take north as positive. A cleaner in a straight north–south corridor walks %d m north, then %d m south, and then %d m north. What is her displacement?' % (a1, a2, a3),
    '$%s$ m' % g(disp), ['$+%s$ m' % g(-disp), '$+%s$ m' % g(a1 + a2 + a3), '$-%s$ m' % g(a2 - a1)], 'D',
    r'位移 $=(+%d)+(-%d)+(+%d)=%s$ m，即向南 %d m。A 方向錯；B 是距離；C 漏了最後一段。' % (a1, a2, a3, g(disp), -disp),
    r'Displacement $=(+%d)+(-%d)+(+%d)=%s$ m, i.e. %d m south. A has the wrong sign; B is the distance; C misses the last part.' % (a1, a2, a3, g(disp), -disp)))

# D-MC5 中：升降機（地庫）
fh, f0, f1, f2 = 3.2, 4, -2, 7
dist = (abs(f1 - f0) + abs(f2 - f1)) * fh
disp = (f2 - f0) * fh
Q.append(mc(2,
    r'一幢大廈每層相距 %s m。一部升降機由 4 樓下降到地庫 2 層（比地面低兩層），然後上升到 7 樓。取向上為正。在整段過程中，升降機走過的距離和位移分別是' % g1(fh),
    r'The floors of a building are %s m apart. A lift goes down from the 4th floor to Basement 2 (two floors below the ground floor) and then up to the 7th floor. Take upwards as positive. For the whole trip, what are the distance travelled by the lift and its displacement?' % g1(fh),
    pair(('$%s$ m' % sf(dist, 3), '$%s$ m' % sf(dist, 3)), ('$+%s$ m' % g1(disp), '$+%s$ m' % g1(disp))),
    [pair(('$%s$ m' % sf((2 + 7) * fh, 3), '$%s$ m' % sf((2 + 7) * fh, 3)), ('$+%s$ m' % g1(disp), '$+%s$ m' % g1(disp))),
     pair(('$%s$ m' % sf(dist, 3), '$%s$ m' % sf(dist, 3)), ('$+%s$ m' % g1(7 * fh), '$+%s$ m' % g1(7 * fh))),
     pair(('$%s$ m' % g1(disp), '$%s$ m' % g1(disp)), ('$+%s$ m' % sf(dist, 3), '$+%s$ m' % sf(dist, 3)))],
    'B',
    r'下降 $4-(-2)=6$ 層，上升 $7-(-2)=9$ 層。距離 $=(6+9)\times%s=%s$ m；位移 $=(7-4)\times%s=+%s$ m。A 只用樓層編號 2 和 7 相加（$(2+7)\times%s$），誤把樓層編號當作移動的層數；C 由地面起計位移；D 把兩者對調。' % (g1(fh), sf(dist, 3), g1(fh), g1(disp), g1(fh)),
    r'It goes down $4-(-2)=6$ floors and up $7-(-2)=9$ floors. Distance $=(6+9)\times%s=%s$ m; displacement $=(7-4)\times%s=+%s$ m. A just adds the floor numbers 2 and 7 ($(2+7)\times%s$), mistaking floor numbers for the numbers of floors moved; C measures from the ground floor; D swaps the two.' % (g1(fh), sf(dist, 3), g1(fh), g1(disp), g1(fh))))

# D-MC6 易：樓梯
ns, hs, nd = 120, 0.15, 40
Q.append(mc(1,
    r'一名運動員沿樓梯跑上 %d 級，然後走下 %d 級。每級高 %s m。運動員豎直方向的位移的大小是多少？' % (ns, nd, '0.15'),
    r'An athlete runs up %d steps and then walks down %d steps. Each step is %s m high. What is the magnitude of the vertical displacement of the athlete?' % (ns, nd, '0.15'),
    '$%s$ m' % g((ns - nd) * hs), ['$%s$ m' % g((ns + nd) * hs), '$%s$ m' % g(ns * hs), '$%s$ m' % g(nd * hs)], 'A',
    r'豎直位移 $=(%d-%d)\times0.15=%s$ m（向上）。B 是豎直方向走過的距離；C 只計上樓；D 只計下樓。' % (ns, nd, g((ns - nd) * hs)),
    r'Vertical displacement $=(%d-%d)\times0.15=%s$ m (upwards). B is the vertical distance travelled; C counts only the climb; D counts only the descent.' % (ns, nd, g((ns - nd) * hs))))

# D-MC7 中：風扇葉尖 3/4 轉
r = 0.40
dsp = math.sqrt(2) * r
Q.append(mc(2,
    r'一把座地風扇的扇葉長 %s m（由轉軸至葉尖）。扇葉轉了 $\dfrac{3}{4}$ 圈。葉尖的位移的大小是多少？' % '0.40',
    r'The blade of a fan is %s m long (from the axle to the tip). The blade turns through $\dfrac{3}{4}$ of a revolution. What is the magnitude of the displacement of the tip?' % '0.40',
    '$%s$ m' % sf(dsp, 3), ['$%s$ m' % sf(1.5 * math.pi * r, 3), '$%s$ m' % sf(2 * r, 2), '$%s$ m' % sf(0.75 * r, 2)], 'C',
    r'轉 $\dfrac{3}{4}$ 圈後，葉尖與起點和圓心成直角，位移 $=\sqrt{r^2+r^2}=\sqrt{2}\times0.40=%s$ m。A 是弧長（距離）；B 是轉半圈的位移；D 是把分數乘半徑。' % sf(dsp, 3),
    r'After $\dfrac{3}{4}$ of a revolution, the start and end positions make a right angle at the centre, so displacement $=\sqrt{r^2+r^2}=\sqrt{2}\times0.40=%s$ m. A is the arc length (distance); B is the displacement for half a revolution; D just multiplies the fraction by the radius.' % sf(dsp, 3)))

# D-MC8 中：1.5 圈圓形跑道
r = 40
Q.append(mc(2,
    r'一名單車手沿半徑 %d m 的圓形單車場踏了 1.5 圈。他走過的距離和位移的大小分別是' % r,
    r'A cyclist rides 1.5 laps round a circular track of radius %d m. What are the distance travelled and the magnitude of his displacement?' % r,
    pair(('$%s$ m' % sf(3 * math.pi * r, 3), '$%s$ m' % sf(3 * math.pi * r, 3)), ('$%d$ m' % (2 * r), '$%d$ m' % (2 * r)), zb='位移的大小', eb='magnitude of displacement'),
    [pair(('$%s$ m' % sf(1.5 * math.pi * r, 3), '$%s$ m' % sf(1.5 * math.pi * r, 3)), ('$%d$ m' % (2 * r), '$%d$ m' % (2 * r)), zb='位移的大小', eb='magnitude of displacement'),
     pair(('$%s$ m' % sf(3 * math.pi * r, 3), '$%s$ m' % sf(3 * math.pi * r, 3)), ('0', '0'), zb='位移的大小', eb='magnitude of displacement'),
     pair(('$%s$ m' % sf(3 * math.pi * r, 3), '$%s$ m' % sf(3 * math.pi * r, 3)), ('$%d$ m' % r, '$%d$ m' % r), zb='位移的大小', eb='magnitude of displacement')],
    'D',
    r'距離 $=1.5\times2\pi(%d)=%s$ m；1.5 圈後在直徑另一端，位移大小 $=2r=%d$ m。A 用 $\pi r$ 當一圈；B 以為整數圈才算；C 用半徑。' % (r, sf(3 * math.pi * r, 3), 2 * r),
    r'Distance $=1.5\times2\pi(%d)=%s$ m; after 1.5 laps he is at the opposite end of a diameter, so the displacement is $2r=%d$ m. A uses $\pi r$ for one lap; B treats it as whole laps; C uses the radius.' % (r, sf(3 * math.pi * r, 3), 2 * r)))

# D-MC9 易：兩人取不同正方向
Q.append(mc(1,
    r'學生甲取向東為正，學生乙取向西為正。兩人記錄同一部單車的位移。甲記錄為 $+30$ m，乙應記錄為',
    r'Student X takes east as positive and student Y takes west as positive. Both record the displacement of the same bicycle. X records $+30$ m. Y should record',
    '$-30$ m', ['$+30$ m', '0', ('不能確定，因為不知道單車的起點', 'cannot be determined because the starting point is not known')], 'A',
    r'位移是向東 30 m；乙以西為正，所以寫 $-30$ m。所取的正方向只改變正負號，不改變大小；位移與起點的位置無關。',
    r'The displacement is 30 m east; Y takes west as positive and writes $-30$ m. The choice of positive direction only changes the sign, not the magnitude. The starting point is not needed.'))

# D-MC10 難：立方體邊
a = 5.0
Q.append(mc(3,
    r'一隻螞蟻沿一個邊長 %s cm 的正立方體的邊爬行，由頂點 P 經三條邊爬到對角的頂點 Q，如圖所示。螞蟻的位移的大小是多少？' % g1(a),
    r'An ant crawls along the edges of a cube of side %s cm. It goes from corner P to the opposite corner Q along three edges, as shown. What is the magnitude of the displacement of the ant?' % g1(a),
    '$%s$ cm' % sf(math.sqrt(3) * a, 3), ['$%s$ cm' % sf(3 * a, 3), '$%s$ cm' % sf(math.sqrt(2) * a, 3), '$%s$ cm' % sf(2 * a, 3)], 'D',
    r'位移是 P 至 Q 的直線（體對角線）：$\sqrt{5.0^2+5.0^2+5.0^2}=%s$ cm。A 是走過的距離；B 是一個面的對角線；C 把兩條邊相加。' % sf(math.sqrt(3) * a, 3),
    r'The displacement is the straight line from P to Q (the body diagonal): $\sqrt{5.0^2+5.0^2+5.0^2}=%s$ cm. A is the distance travelled; B is the diagonal of one face; C adds two edges.' % sf(math.sqrt(3) * a, 3),
    fig=PIC + r'\draw[thick] (0,0) rectangle (2,2); \draw[thick] (2,0) -- (2.8,0.6) -- (2.8,2.6) -- (2,2); \draw[thick] (0,2) -- (0.8,2.6) -- (2.8,2.6);'
        r'\draw[dashed] (0,0) -- (0.8,0.6) -- (2.8,0.6) (0.8,0.6) -- (0.8,2.6);'
        r'\draw[very thick,->] (0,0) -- (1.0,0); \draw[very thick] (1.0,0) -- (2,0); \draw[very thick,->] (2,0) -- (2.4,0.3); \draw[very thick] (2.4,0.3) -- (2.8,0.6);'
        r'\draw[very thick,->] (2.8,0.6) -- (2.8,1.6); \draw[very thick] (2.8,1.6) -- (2.8,2.6);'
        r'\fill (0,0) circle (2pt) node[below left] {P}; \fill (2.8,2.6) circle (2pt) node[above right] {Q};'
        r'\node[below] at (1,0) {%s cm};' % g1(a) + END))

# D-MC11 中：彈跳球，取向下為正
h0, h1, h2 = 1.6, 1.0, 0.6
dist = h0 + 2 * h1 + h2
Q.append(mc(2,
    r'一個球由離地 %s m 高處靜止釋放，第一次反彈升到離地 %s m，落回地面後第二次反彈升到離地 %s m 時被接住。取向下為正。由釋放至被接住，球走過的距離和位移分別是' % (g1(h0), g1(h1), g1(h2)),
    r'A ball is released from rest %s m above the ground. After the first bounce it rises to %s m above the ground; it falls back and after the second bounce it is caught at its highest point, %s m above the ground. Take downwards as positive. From release to catch, what are the distance travelled and the displacement of the ball?' % (g1(h0), g1(h1), g1(h2)),
    pair(('$%s$ m' % g1(dist), '$%s$ m' % g1(dist)), ('$+%s$ m' % g1(h0 - h2), '$+%s$ m' % g1(h0 - h2))),
    [pair(('$%s$ m' % g1(h0 + h1 + h2), '$%s$ m' % g1(h0 + h1 + h2)), ('$+%s$ m' % g1(h0 - h2), '$+%s$ m' % g1(h0 - h2))),
     pair(('$%s$ m' % g1(dist), '$%s$ m' % g1(dist)), ('$-%s$ m' % g1(h0 - h2), '$-%s$ m' % g1(h0 - h2))),
     pair(('$%s$ m' % g1(dist), '$%s$ m' % g1(dist)), ('$+%s$ m' % g1(h2), '$+%s$ m' % g1(h2)))],
    'B',
    r'距離 $=1.6+1.0+1.0+0.6=%s$ m（第一次反彈有上有落）。球最後在起點下方 $1.6-0.6=1.0$ m，向下為正，位移 $=+1.0$ m。A 漏了第一次反彈落下的一段；C 正負號錯；D 把最後高度當位移。' % g1(dist),
    r'Distance $=1.6+1.0+1.0+0.6=%s$ m (the first rebound goes up and comes down). The ball ends $1.6-0.6=1.0$ m below its starting point; with downwards positive the displacement is $+1.0$ m. A misses the fall after the first rebound; C has the wrong sign; D uses the final height as the displacement.' % g1(dist)))

# D-MC12 中：位置表求距離
xs = [0, 2.0, 5.0, 1.0, -3.0]
dist = sum(abs(xs[i + 1] - xs[i]) for i in range(4))
Q.append(mc(2,
    r'一部玩具車沿直軌道運動，取向東為正。下表列出它在不同時刻的位置（以起點為原點），期間它只在表中的時刻改變運動方向。由 $t=0$ 至 $t=4$ s，玩具車走過的距離是多少？',
    r'A toy car moves along a straight track, taking east as positive. The table shows its position (origin at the starting point) at different times. It changes direction only at the times listed. What is the distance travelled by the car from $t=0$ to $t=4$ s?',
    '$%s$ m' % g1(dist), ['$%s$ m' % g1(3.0), '$%s$ m' % g1(2 + 5 + 1 + 3), '$%s$ m' % g1(2.0 + 3.0 + 4.0)], 'C',
    r'各段：2.0 + 3.0 + 4.0 + 4.0 = %s m。A 是位移大小；B 把各位置的數值相加（不是距離）；D 漏了最後一段。' % g1(dist),
    r'Each stage: 2.0 + 3.0 + 4.0 + 4.0 = %s m. A is the magnitude of the displacement; B adds the magnitudes of the positions (not distances); D misses the last stage.' % g1(dist),
    **tfigs([('$t$ / s', ['0', '1', '2', '3', '4']), ('位置 / m', ['$0$', '$+2.0$', '$+5.0$', '$+1.0$', '$-3.0$'])],
            [('$t$ / s', ['0', '1', '2', '3', '4']), ('position / m', ['$0$', '$+2.0$', '$+5.0$', '$+1.0$', '$-3.0$'])], cw=1.2, hw=2.2)))

# D-MC13 中：位移為零的判斷
Q.append(mc(2,
    r'一物體沿一條直線運動一段時間。在這段時間的終結時，它的位移為零。以下哪些陳述必定正確？\\(1) 物體在這段時間的終結時位於起點。\\(2) 物體走過的距離為零。\\(3) 若物體曾經移動，它最少改變過一次運動方向。',
    r'An object moves along a straight line for some time. At the end of this time its displacement is zero. Which of the following statements must be correct?\\(1) The object is at its starting point at the end of this time.\\(2) The distance travelled by the object is zero.\\(3) If the object has moved, it must have reversed its direction at least once.',
    *sts('13', ['1', '2', '123'], 'C'),
    r'(1) 對：位移為零即回到起點。(2) 錯：物體可以來回移動，距離不為零。(3) 對：在直線上要回到起點，必須掉頭。',
    r'(1) Correct: zero displacement means it is back at the starting point. (2) Wrong: it may have moved back and forth, so the distance is not zero. (3) Correct: on a straight line it must turn back to return to the start.'))

# D-MC14 中：穿梭跑
Lr, n = 20, 7
Q.append(mc(2,
    r'在一項穿梭跑測試中，A 線與 B 線相距 %d m。一名學生由 A 線出發，在兩線之間來回跑，每由一條線跑到另一條線計為一程。她完成第 %d 程時停下。她走過的距離和位移的大小分別是' % (Lr, n),
    r'In a shuttle-run test, lines A and B are %d m apart. A student starts at line A and runs back and forth between the lines; running from one line to the other counts as one length. She stops after completing her %dth length. What are the distance travelled and the magnitude of her displacement?' % (Lr, n),
    pair(('$%d$ m' % (Lr * n), '$%d$ m' % (Lr * n)), ('$%d$ m' % Lr, '$%d$ m' % Lr), zb='位移的大小', eb='magnitude of displacement'),
    [pair(('$%d$ m' % (Lr * n), '$%d$ m' % (Lr * n)), ('0', '0'), zb='位移的大小', eb='magnitude of displacement'),
     pair(('$%d$ m' % (Lr * n), '$%d$ m' % (Lr * n)), ('$%d$ m' % (Lr * n), '$%d$ m' % (Lr * n)), zb='位移的大小', eb='magnitude of displacement'),
     pair(('$%d$ m' % (2 * Lr * n), '$%d$ m' % (2 * Lr * n)), ('$%d$ m' % Lr, '$%d$ m' % Lr), zb='位移的大小', eb='magnitude of displacement')],
    'A',
    r'距離 $=%d\times%d=%d$ m。單數程後她在 B 線，位移大小 $=%d$ m。B 以為回到起點；C 把距離當位移；D 把每一程當作來回。' % (n, Lr, Lr * n, Lr),
    r'Distance $=%d\times%d=%d$ m. After an odd number of lengths she is at line B, so the magnitude of displacement is %d m. B assumes she is back at the start; C uses the distance as displacement; D counts each length as a round trip.' % (n, Lr, Lr * n, Lr)))

# D-MC15 易：哪句描述位移
Q.append(mc(1,
    r'以下哪一句描述的是位移（而不只是距離）？',
    r'Which of the following describes a displacement (and not just a distance)?',
    ('巴士總站在學校以東 2 km。', 'The bus terminus is 2 km east of the school.'),
    [('的士的咪錶顯示行車里數增加了 2 km。', 'The taxi meter shows that the distance covered has increased by 2 km.'),
     ('一名跑手沿山徑跑了 2 km。', 'A runner ran 2 km along a hill trail.'),
     ('這條圓形單車徑長 2 km。', 'This circular cycle track is 2 km long.')],
    'D',
    r'位移要有大小和方向，並由一點指向另一點。只有「學校以東 2 km」寫明方向。其餘三句只說路徑長度，是距離。',
    r'A displacement has both magnitude and direction from one point to another. Only "2 km east of the school" gives a direction. The other three only state path lengths, i.e. distances.'))

# D-MC16 易：速度正負號
Q.append(mc(1,
    r'取向下為正。一個球以 5.0 %s 的速率豎直向上運動。球的速度是' % MS,
    r'Take downwards as positive. A ball moves vertically upwards at a speed of 5.0 %s. The velocity of the ball is' % MS,
    '$-5.0$ %s' % MS, ['$+5.0$ %s' % MS, '0', ('$-5.0$ %s 向下' % MS, '$-5.0$ %s downwards' % MS)], 'B',
    r'向上與所取的正方向（向下）相反，所以速度為 $-5.0$ %s。D 的「$-$」和「向下」重複並自相矛盾。' % MS,
    r'Upwards is opposite to the chosen positive direction (downwards), so the velocity is $-5.0$ %s. D uses both a minus sign and "downwards", which contradict each other.' % MS))

# D-MC17 中：速度改變（取向左為正）
u, v = 4.0, 3.0
Q.append(mc(2,
    r'取向左為正。一個膠球以 %s %s 向右滾向一幅牆，撞牆後以 %s %s 向左沿原路滾回。球的速度改變是' % (g1(u), MS, g1(v), MS),
    r'Take left as positive. A plastic ball rolls to the right towards a wall at %s %s and rolls back to the left along the same line at %s %s after hitting the wall. The change in velocity of the ball is' % (g1(u), MS, g1(v), MS),
    ('向左 %s %s' % (g1(u + v), MS), '%s %s to the left' % (g1(u + v), MS)),
    [('向左 %s %s' % (g1(u - v), MS), '%s %s to the left' % (g1(u - v), MS)),
     ('向右 %s %s' % (g1(u + v), MS), '%s %s to the right' % (g1(u + v), MS)),
     ('向右 %s %s' % (g1(u - v), MS), '%s %s to the right' % (g1(u - v), MS))],
    'A',
    r'初速度 $u=-4.0$、末速度 $v=+3.0$（%s）。$\Delta v=v-u=(+3.0)-(-4.0)=+7.0$ %s，即向左 7.0 %s。B、D 把速率直接相減；C 方向錯。' % (MS, MS, MS),
    r'Initial velocity $u=-4.0$, final velocity $v=+3.0$ (%s). $\Delta v=v-u=(+3.0)-(-4.0)=+7.0$ %s, i.e. 7.0 %s to the left. B and D subtract the speeds; C has the wrong direction.' % (MS, MS, MS)))

# D-MC18 中：相對位置
xa, xb = 300, -200
Q.append(mc(2,
    r'兩部汽車由同一路口出發，沿一條東西向的直路行駛。一段時間後，汽車甲在路口以東 %d m，汽車乙在路口以西 %d m。取向東為正。汽車乙相對於汽車甲的位置是' % (xa, -xb),
    r'Two cars start from the same junction and travel along a straight east–west road. Some time later, car X is %d m east of the junction and car Y is %d m west of it. Take east as positive. The position of car Y relative to car X is' % (xa, -xb),
    '$-%d$ m' % (xa - xb), ['$+%d$ m' % (xa - xb), '$-%d$ m' % (xa + xb), '$+%d$ m' % (xa + xb)], 'C',
    r'以甲為參考點：$x_\text{乙}-x_\text{甲}=(-200)-(+300)=-500$ m，即乙在甲以西 500 m。A 方向錯；B、D 把兩個位置相加。',
    r'Using X as the reference point: $x_Y-x_X=(-200)-(+300)=-500$ m, i.e. Y is 500 m west of X. A has the wrong sign; B and D add the two positions.'))

# D-MC19 難：時針 12→4
r = 6.0
dsp = 2 * r * math.sin(math.radians(60))
Q.append(mc(3,
    r'一個時鐘的時針長 %s cm。時針尖端由指着「12」轉到指着「4」。時針尖端的位移的大小是多少？' % g1(r),
    r'The hour hand of a clock is %s cm long. Its tip turns from pointing at "12" to pointing at "4". What is the magnitude of the displacement of the tip?' % g1(r),
    '$%s$ cm' % sf(dsp, 3), ['$%s$ cm' % sf(2 * math.pi * r / 3, 3), '$%s$ cm' % sf(r, 2), '$%s$ cm' % sf(2 * r * math.sin(math.radians(30)) * math.sqrt(2), 3)], 'B',
    r'由「12」到「4」轉了 $\dfrac{4}{12}\times360^\circ=120^\circ$。位移是弦長 $=2r\sin60^\circ=2(6.0)\sin60^\circ=%s$ cm。C 是弧長（距離）；D（$%s$ cm）是轉 $90^\circ$ 的位移；A 是轉 $60^\circ$ 的位移。' % (sf(dsp, 3), sf(math.sqrt(2) * r, 3)),
    r'From "12" to "4" the hand turns $\dfrac{4}{12}\times360^\circ=120^\circ$. The displacement is the chord: $2r\sin60^\circ=2(6.0)\sin60^\circ=%s$ cm. C is the arc length (distance); D ($%s$ cm) is the displacement for $90^\circ$; A is for $60^\circ$.' % (sf(dsp, 3), sf(math.sqrt(2) * r, 3))))
# 選項次序：A=6.0（轉 60°）、B=正確、C=弧長、D=90°
Q[-1]['opts'] = ['$%s$ cm' % sf(r, 2), '$%s$ cm' % sf(dsp, 3), '$%s$ cm' % sf(2 * math.pi * r / 3, 3), '$%s$ cm' % sf(math.sqrt(2) * r, 3)]
CHECK[-1] = (Q[-1]['opts'], '$%s$ cm' % sf(dsp, 3), 'B')

# D-MC20 易：數線圖 P→Q→R
pP, pQ, pR = 10, 40, -20
Q.append(mc(1,
    r'取向東為正。一名跑手在一條東西向的直路上由 P 跑到 Q，然後轉身跑到 R，如圖所示。跑手由 P 至 R 的位移是',
    r'Take east as positive. A runner on a straight east–west road runs from P to Q and then turns and runs to R, as shown. What is the displacement of the runner from P to R?',
    '$-%d$ m' % (pP - pR), ['$+%d$ m' % (pP - pR), '$-%d$ m' % (-pR), '$%d$ m' % (abs(pQ - pP) + abs(pR - pQ))], 'D',
    r'位移 $=x_R-x_P=(-20)-(+10)=-30$ m（向西 30 m）。A 方向錯；B 由原點起計；C 是距離。',
    r'Displacement $=x_R-x_P=(-20)-(+10)=-30$ m (30 m west). A has the wrong sign; B is measured from the origin; C is the distance.',
    **figs(numline, -30, 50, 10, 0.14, pts={'R': pR, 'P': pP, 'Q': pQ}, pos=('東 (+)', 'east (+)'), path=[pP, pQ, pR])))

# D-MC21 中：跳水
hp, dd = 10, 3.0
Q.append(mc(2,
    r'一名跳水運動員由水面上 %d m 高的跳台跳下，在水中豎直下沉至水面下 %s m，然後豎直上升回到水面。取向上為正。由跳台至回到水面，運動員豎直方向的位移和走過的距離分別是' % (hp, g1(dd)),
    r'A diver jumps from a platform %d m above the water surface, sinks vertically to %s m below the surface and then rises vertically back to the surface. Take upwards as positive. From the platform back to the surface, what are the vertical displacement and the distance travelled by the diver?' % (hp, g1(dd)),
    pair(('$-%d$ m' % hp, '$-%d$ m' % hp), ('$%s$ m' % g1(hp + 2 * dd), '$%s$ m' % g1(hp + 2 * dd)), za='位移', zb='距離', ea='displacement', eb='distance'),
    [pair(('$+%d$ m' % hp, '$+%d$ m' % hp), ('$%s$ m' % g1(hp + 2 * dd), '$%s$ m' % g1(hp + 2 * dd)), za='位移', zb='距離', ea='displacement', eb='distance'),
     pair(('$-%s$ m' % g1(hp + dd), '$-%s$ m' % g1(hp + dd)), ('$%s$ m' % g1(hp + dd), '$%s$ m' % g1(hp + dd)), za='位移', zb='距離', ea='displacement', eb='distance'),
     pair(('$-%d$ m' % hp, '$-%d$ m' % hp), ('$%s$ m' % g1(hp + dd), '$%s$ m' % g1(hp + dd)), za='位移', zb='距離', ea='displacement', eb='distance')],
    'C',
    r'最後在跳台下 %d m，向上為正，位移 $=-%d$ m；距離 $=10+3.0+3.0=%s$ m。A 正負號錯；B 停在水底時的位移和距離；D 漏了上升一段。' % (hp, hp, g1(hp + 2 * dd)),
    r'The diver ends %d m below the platform; with upwards positive, displacement $=-%d$ m. Distance $=10+3.0+3.0=%s$ m. A has the wrong sign; B is for the lowest point; D misses the rise.' % (hp, hp, g1(hp + 2 * dd))))

# D-MC22 易：正方向的影響
Q.append(mc(1,
    r'一名學生量度一部手推車在直軌道上的運動。他把正方向由「向右」改為「向左」。以下哪些量會改變？\\(1) 手推車位移的正負號\\(2) 手推車走過的距離\\(3) 手推車位移的大小',
    r'A student studies the motion of a trolley on a straight track. He changes the positive direction from "to the right" to "to the left". Which of the following will change?\\(1) the sign of the displacement of the trolley\\(2) the distance travelled by the trolley\\(3) the magnitude of the displacement of the trolley',
    *sts('1', ['2', '12', '13'], 'A'),
    r'改變正方向只令位移的正負號相反；距離是標量，位移的大小也不受影響。',
    r'Changing the positive direction only reverses the sign of the displacement. Distance is a scalar, and the magnitude of the displacement is unaffected.'))

# D-MC23 易：火車
d1, d2 = 12, 4.5
Q.append(mc(1,
    r'車站 X 與車站 Y 由一條長 %d km 的直路軌連接。一列火車由 X 駛到 Y，然後向 X 方向駛回 %s km 後停下。火車的位移是' % (d1, g1(d2)),
    r'Stations X and Y are joined by a straight track %d km long. A train travels from X to Y and then travels %s km back towards X and stops. The displacement of the train is' % (d1, g1(d2)),
    ('由 X 向 Y 方向 %s km' % g1(d1 - d2), '%s km from X in the direction of Y' % g1(d1 - d2)),
    [('由 X 向 Y 方向 %s km' % g1(d1 + d2), '%s km from X in the direction of Y' % g1(d1 + d2)),
     ('由 Y 向 X 方向 %s km' % g1(d2), '%s km from Y in the direction of X' % g1(d2)),
     ('%s km（沒有方向）' % g1(d1 - d2), '%s km (no direction)' % g1(d1 - d2))],
    'B',
    r'位移 $=12-4.5=7.5$ km，方向由 X 指向 Y。A 是距離；C 只計回程（以 Y 為起點）；D 沒有方向，不是位移。',
    r'Displacement $=12-4.5=7.5$ km, directed from X towards Y. A is the distance; C only describes the return trip (from Y); D has no direction, so it is not a displacement.'))

# D-MC24 中：直線上兩段位移的可能大小
Q.append(mc(2,
    r'一名學生沿一條直路先走 30 m，然後再走 50 m（兩段的方向沒有說明，但都沿這條直路）。以下哪些可能是他的位移的大小？\\(1) 20 m\\(2) 50 m\\(3) 80 m',
    r'A student walks 30 m and then 50 m along a straight road (the directions are not given, but both are along this road). Which of the following could be the magnitude of his displacement?\\(1) 20 m\\(2) 50 m\\(3) 80 m',
    *sts('13', ['2', '3', '123'], 'B'),
    r'同方向：$30+50=80$ m；相反方向：$50-30=20$ m。在直線上只有這兩個可能，50 m 不可能。',
    r'Same direction: $30+50=80$ m; opposite directions: $50-30=20$ m. On a straight line these are the only possibilities, so 50 m is impossible.'))
Q[-1]['opts_zh'] = [st('2')[0], st('13')[0], st('3')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('2')[1], st('13')[1], st('3')[1], st('123')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('13')[0], 'B')
CHECK[-1] = (Q[-1]['opts_en'], st('13')[1], 'B')

# D-MC25 易：松鼠爬樹
u1, d1_, u2 = 4.5, 1.2, 2.0
Q.append(mc(1,
    r'取向上為正。一隻松鼠沿樹幹豎直向上爬 %s m，滑下 %s m，再向上爬 %s m。松鼠的位移是' % (g1(u1), g1(d1_), g1(u2)),
    r'Take upwards as positive. A squirrel climbs %s m vertically up a tree trunk, slides down %s m and then climbs up %s m. The displacement of the squirrel is' % (g1(u1), g1(d1_), g1(u2)),
    '$+%s$ m' % g1(u1 - d1_ + u2), ['$+%s$ m' % g1(u1 + d1_ + u2), '$-%s$ m' % g1(u1 - d1_ + u2), '$+%s$ m' % g1(u1 - d1_)], 'D',
    r'位移 $=(+4.5)+(-1.2)+(+2.0)=+5.3$ m。A 是距離；B 正負號錯；C 漏了最後一段。',
    r'Displacement $=(+4.5)+(-1.2)+(+2.0)=+5.3$ m. A is the distance; B has the wrong sign; C misses the last part.'))
Q[-1]['opts'] = ['$+%s$ m' % g1(u1 + d1_ + u2), '$-%s$ m' % g1(u1 - d1_ + u2), '$+%s$ m' % g1(u1 - d1_), '$+%s$ m' % g1(u1 - d1_ + u2)]
CHECK[-1] = (Q[-1]['opts'], '$+%s$ m' % g1(u1 - d1_ + u2), 'D')

# D-MC26 難：距離與位移之比 = π/2
Q.append(mc(3,
    r'一名單車手由 P 點出發，沿一條圓形路徑以同一方向踏單車。當他走過的距離與他的位移的大小之比等於 $\dfrac{\pi}{2}$ 時，他已經踏了',
    r'A cyclist starts from point P and rides in one direction round a circular path. When the ratio of the distance travelled to the magnitude of his displacement equals $\dfrac{\pi}{2}$, he has ridden',
    ('半圈', 'half a lap'), [('$\\dfrac{1}{4}$ 圈', '$\\dfrac{1}{4}$ of a lap'), ('一圈', 'one lap'), ('$1\\dfrac{1}{2}$ 圈', '$1\\dfrac{1}{2}$ laps')], 'C',
    r'半圈：距離 $=\pi r$，位移 $=2r$，比 $=\dfrac{\pi}{2}$。$\dfrac{1}{4}$ 圈：$\dfrac{\pi r/2}{\sqrt{2}r}=%s$；一圈位移為零，比值不存在；$1\dfrac{1}{2}$ 圈：$\dfrac{3\pi r}{2r}=\dfrac{3\pi}{2}$。' % sf(math.pi / 2 / math.sqrt(2), 3),
    r'Half a lap: distance $=\pi r$, displacement $=2r$, ratio $=\dfrac{\pi}{2}$. $\dfrac{1}{4}$ lap: $\dfrac{\pi r/2}{\sqrt{2}r}=%s$; one lap gives zero displacement, so the ratio is undefined; $1\dfrac{1}{2}$ laps: $\dfrac{3\pi r}{2r}=\dfrac{3\pi}{2}$.' % sf(math.pi / 2 / math.sqrt(2), 3)))

# D-MC27 中：位置與速度的正負號
Q.append(mc(2,
    r'取地面為原點、向上為正。一部升降機正位於地面以下 12 m 處，並向上運動。升降機的位置和速度的正負號分別是',
    r'Take the ground floor as the origin and upwards as positive. A lift is 12 m below the ground floor and is moving upwards. What are the signs of the position and the velocity of the lift?',
    pair(('負', 'negative'), ('正', 'positive'), za='位置', zb='速度', ea='position', eb='velocity'),
    [pair(('正', 'positive'), ('正', 'positive'), za='位置', zb='速度', ea='position', eb='velocity'),
     pair(('負', 'negative'), ('負', 'negative'), za='位置', zb='速度', ea='position', eb='velocity'),
     pair(('正', 'positive'), ('負', 'negative'), za='位置', zb='速度', ea='position', eb='velocity')],
    'A',
    r'升降機在原點下方，位置為負（$-12$ m）；它向上（正方向）運動，速度為正。位置和速度的正負號互不相關。',
    r'The lift is below the origin, so its position is negative ($-12$ m); it moves upwards (the positive direction), so its velocity is positive. The signs of position and velocity are independent.'))

# D-MC28 中：天台拋球
hr, up = 15, 5.0
Q.append(mc(2,
    r'一名工人在離地 %d m 高的天台邊把一個球豎直向上拋出。球上升 %s m 後落下，在天台旁經過並落到地面。取拋出點為原點、向上為正。由拋出至球到達地面，球的位移和走過的距離分別是' % (hr, g1(up)),
    r'A worker at the edge of a roof %d m above the ground throws a ball vertically upwards. The ball rises %s m, then falls past the roof and lands on the ground. Take the point of projection as the origin and upwards as positive. From projection until the ball reaches the ground, what are the displacement and the distance travelled by the ball?' % (hr, g1(up)),
    pair(('$-%d$ m' % hr, '$-%d$ m' % hr), ('$%d$ m' % (hr + 2 * up), '$%d$ m' % (hr + 2 * up)), za='位移', zb='距離', ea='displacement', eb='distance'),
    [pair(('$-%d$ m' % (hr + up), '$-%d$ m' % (hr + up)), ('$%d$ m' % (hr + up), '$%d$ m' % (hr + up)), za='位移', zb='距離', ea='displacement', eb='distance'),
     pair(('$-%d$ m' % hr, '$-%d$ m' % hr), ('$%d$ m' % (hr + up), '$%d$ m' % (hr + up)), za='位移', zb='距離', ea='displacement', eb='distance'),
     pair(('$+%d$ m' % hr, '$+%d$ m' % hr), ('$%d$ m' % (hr + 2 * up), '$%d$ m' % (hr + 2 * up)), za='位移', zb='距離', ea='displacement', eb='distance')],
    'D',
    r'球最後在拋出點下方 %d m：位移 $=-%d$ m。距離 $=5.0+5.0+15=%d$ m。A 由最高點起計；B 漏了上升一段；C 正負號錯。' % (hr, hr, hr + 2 * up),
    r'The ball ends %d m below the point of projection: displacement $=-%d$ m. Distance $=5.0+5.0+15=%d$ m. A measures from the highest point; B misses the upward trip; C has the wrong sign.' % (hr, hr, hr + 2 * up)))

# D-MC29 易：活塞
st_, nc = 8.0, 2.5
Q.append(mc(2,
    r'一個引擎的活塞沿直線上下移動，最高點與最低點相距 %s cm。活塞由最高點出發，完成 %s 次全循環（每次全循環為由最高點到最低點再回到最高點）。活塞走過的距離和位移分別是' % (g1(st_), g1(nc)),
    r'A piston in an engine moves up and down along a straight line. Its highest and lowest points are %s cm apart. Starting from the highest point, it completes %s cycles (one cycle is from the highest point to the lowest point and back to the highest point). What are the distance travelled by the piston and its displacement?' % (g1(st_), g1(nc)),
    pair(('$%d$ cm' % (2 * st_ * nc), '$%d$ cm' % (2 * st_ * nc)), ('向下 $%s$ cm' % g1(st_), '$%s$ cm downwards' % g1(st_))),
    [pair(('$%d$ cm' % (st_ * nc), '$%d$ cm' % (st_ * nc)), ('向下 $%s$ cm' % g1(st_), '$%s$ cm downwards' % g1(st_))),
     pair(('$%d$ cm' % (2 * st_ * nc), '$%d$ cm' % (2 * st_ * nc)), ('0', '0')),
     pair(('$%d$ cm' % (2 * st_ * nc), '$%d$ cm' % (2 * st_ * nc)), ('向上 $%s$ cm' % g1(st_), '$%s$ cm upwards' % g1(st_)))],
    'C',
    r'每次全循環走 $2\times8.0=16$ cm，$2.5$ 次走 $40$ cm。$2.5$ 次循環後活塞在最低點，位移為向下 8.0 cm。A 每次循環只計 8.0 cm；B 以為回到起點；D 方向錯。',
    r'Each cycle covers $2\times8.0=16$ cm, so 2.5 cycles cover 40 cm. After 2.5 cycles the piston is at the lowest point, so the displacement is 8.0 cm downwards. A counts only 8.0 cm per cycle; B assumes it is back at the start; D has the wrong direction.'))

# D-MC30 難：賽車 2.25 圈
C = 3.2
r = C / (2 * math.pi)
Q.append(mc(3,
    r'一條圓形賽道的周長是 %s km。一部賽車由起點出發，沿賽道行駛了 2.25 圈。賽車的位移的大小是多少？' % g1(C),
    r'A circular race track has a circumference of %s km. A racing car starts from the starting line and travels 2.25 laps round the track. What is the magnitude of the displacement of the car?' % g1(C),
    '$%s$ km' % sf(math.sqrt(2) * r, 3), ['$%s$ km' % sf(2.25 * C, 3), '$%s$ km' % sf(2 * r, 3), '$%s$ km' % sf(0.25 * C, 3)], 'A',
    r'半徑 $r=\dfrac{3.2}{2\pi}=%s$ km。2.25 圈的位移等於 $\dfrac{1}{4}$ 圈的位移：$\sqrt{2}r=%s$ km。B 是距離；C 是半圈的位移；D 是 $\dfrac{1}{4}$ 圈的弧長。' % (sf(r, 3), sf(math.sqrt(2) * r, 3)),
    r'Radius $r=\dfrac{3.2}{2\pi}=%s$ km. The displacement after 2.25 laps equals that after $\dfrac{1}{4}$ lap: $\sqrt{2}r=%s$ km. B is the distance; C is the displacement after half a lap; D is the arc length of $\dfrac{1}{4}$ lap.' % (sf(r, 3), sf(math.sqrt(2) * r, 3))))

# D-MC31 中：位置–時間表
ts = [0, 2, 4, 6, 8]
xs = [-6.0, 0.0, 9.0, 4.0, -2.0]
Q.append(mc(2,
    r'一隻機械蟹沿一條直線移動，取向右為正。下表列出它在不同時刻相對於一塊石頭的位置。由 $t=2$ s 至 $t=8$ s，機械蟹的位移是',
    r'A robot crab moves along a straight line, taking right as positive. The table shows its position relative to a rock at different times. What is the displacement of the crab from $t=2$ s to $t=8$ s?',
    '$-2.0$ m', ['$+4.0$ m', '$+2.0$ m', '$-8.0$ m'], 'B',
    r'位移 $=x(8)-x(2)=(-2.0)-(0.0)=-2.0$ m。A 由 $t=0$ 起計（$-2.0-(-6.0)$）；C 正負號錯；D 用 $t=6$ s 至 8 s 的數據再乘錯（$-2.0-(+6.0)$ 誤讀）。',
    r'Displacement $=x(8)-x(2)=(-2.0)-(0.0)=-2.0$ m. A measures from $t=0$ ($-2.0-(-6.0)$); C has the wrong sign; D misreads the table.',
    **tfigs([('$t$ / s', [str(t) for t in ts]), ('位置 / m', ['$%s$' % ('%+.1f' % x if x else '0.0') for x in xs])],
            [('$t$ / s', [str(t) for t in ts]), ('position / m', ['$%s$' % ('%+.1f' % x if x else '0.0') for x in xs])], cw=1.2, hw=2.2)))
Q[-1]['opts'] = ['$+4.0$ m', '$-2.0$ m', '$+2.0$ m', '$-6.0$ m']
CHECK[-1] = (Q[-1]['opts'], '$-2.0$ m', 'B')
Q[-1]['why_zh'] = r'位移 $=x(8)-x(2)=(-2.0)-(0.0)=-2.0$ m。A 由 $t=0$ 起計（$-2.0-(-6.0)=+4.0$）；C 正負號錯；D 只計 $t=6$ s 至 $t=8$ s（$-2.0-(+4.0)=-6.0$）。'
Q[-1]['why_en'] = r'Displacement $=x(8)-x(2)=(-2.0)-(0.0)=-2.0$ m. A measures from $t=0$ ($-2.0-(-6.0)=+4.0$); C has the wrong sign; D uses only $t=6$ s to $t=8$ s ($-2.0-(+4.0)=-6.0$).'

# D-MC32 中：反向求距離
e1, fin = 60, -20
w = e1 - fin
Q.append(mc(2,
    r'一名學生在一條東西向的直路上先向東走 60 m，然後轉身向西走一段距離後停下。這時他的位移是向西 20 m。他走過的總距離是多少？',
    r'A student on a straight east–west road walks 60 m east, then turns round and walks some distance west before stopping. His displacement is now 20 m west. What is the total distance he has walked?',
    '$%d$ m' % (e1 + w), ['$%d$ m' % w, '$%d$ m' % (e1 - 20), '$%d$ m' % (e1 + 40)], 'D',
    r'向西一段 $=60+20=80$ m，總距離 $=60+80=140$ m。A 只計向西一段；B 把 $60-20$ 當距離；C 用 $60-20=40$ m 當向西一段。',
    r'The westward part $=60+20=80$ m, so the total distance $=60+80=140$ m. A counts only the westward part; B uses $60-20$ as the distance; C uses $60-20=40$ m for the westward part.'))

# D-MC33 難：由距離和位移反推 PQ
tot, west = 260, 40
x = (tot - west) / 2
Q.append(mc(3,
    r'一名跑手在一條東西向的直路上由 P 點向東跑到 Q 點，然後轉身向西跑，經過 P 點後在 R 點停下。他走過的總距離是 %d m，R 點在 P 點以西 %d m。PQ 的長度是多少？' % (tot, west),
    r'On a straight east–west road, a runner runs east from point P to point Q, then turns and runs west past P and stops at point R. The total distance he runs is %d m and R is %d m west of P. What is the length of PQ?' % (tot, west),
    '$%d$ m' % x, ['$%d$ m' % (tot / 2), '$%d$ m' % ((tot - 2 * west) / 2), '$%d$ m' % (tot - west)], 'A',
    r'設 PQ $=x$，則 QR $=x+40$。$x+(x+40)=260$，$x=%d$ m。B 用 $260\div2$；C 減了兩次 40 m；D 把 $260-40$ 當 PQ。' % x,
    r'Let PQ $=x$, so QR $=x+40$. $x+(x+40)=260$, giving $x=%d$ m. B uses $260\div2$; C subtracts 40 m twice; D takes $260-40$ as PQ.' % x))

# =====================================================================
# 距離與位移 SQ（20 題）
# =====================================================================
T = 'dist'

# D-SQ1 易：小狗在數線上
xA, xB, xC = 12, -6, 4
dist = abs(xA) + abs(xB - xA) + abs(xC - xB)
Q.append(sq(1,
    r'取向東為正。一隻小狗在一條東西向的直路上由 O 點出發，先跑到 A，然後轉身跑到 B，最後再轉身跑到 C 停下，如圖所示。',
    r'Take east as positive. A dog on a straight east–west road starts from point O, runs to A, turns and runs to B, and finally turns again and runs to C, where it stops, as shown.',
    [P(2, 2, r'求小狗走過的總距離。', r'Find the total distance travelled by the dog.',
       r'$12+18+10$ \quad 1M\\$=%d$ m \quad 1A' % dist, r'$12+18+10$ \quad 1M\\$=%d$ m \quad 1A' % dist, '1M+1A'),
     P(2, 2, r'求小狗由 O 至 C 的位移。', r'Find the displacement of the dog from O to C.',
       r'$+%d$ m \quad 1A\\即向東 %d m（須有方向） \quad 1A' % (xC, xC), r'$+%d$ m \quad 1A\\i.e. %d m east (direction needed) \quad 1A' % (xC, xC), '1A+1A'),
     P(1, 1, r'在 A、B、C 三點中，小狗在哪一點時離 O 最遠？', r'At which of the points A, B and C is the dog farthest from O?',
       r'A（離 O 12 m） \quad 1A', r'A (12 m from O) \quad 1A', '1A')],
    **figs(numline, -10, 15, 5, 0.42, pts={'O': 0, 'A': xA, 'B': xB, 'C': xC}, pos=('東 (+)', 'east (+)'), path=[0, xA, xB, xC])))

# D-SQ2 中：升降機（豎直圖）
fh = 3.0
Q.append(sq(2,
    r'一幢大廈有地庫 3 層（B1 至 B3），相鄰兩層相距 3.0 m。一部升降機由地面（G 樓）出發，先上升到 12 樓，然後下降到地庫 3 層（B3）。取地面為原點、向上為正。',
    r'A building has three basement levels (B1 to B3). Adjacent floors are 3.0 m apart. A lift starts from the ground floor (G/F), goes up to the 12th floor and then goes down to Basement 3 (B3). Take the ground floor as the origin and upwards as positive.',
    [P(2, 2, r'寫出 12 樓及 B3 層的位置。', r'Write down the positions of the 12th floor and B3.',
       r'12 樓：$+36$ m \quad 1A\\B3：$-9.0$ m \quad 1A', r'12th floor: $+36$ m \quad 1A\\B3: $-9.0$ m \quad 1A', '1A+1A'),
     P(2, 2, r'求升降機走過的總距離。', r'Find the total distance travelled by the lift.',
       r'$36+(36+9.0)$ \quad 1M\\$=81$ m \quad 1A', r'$36+(36+9.0)$ \quad 1M\\$=81$ m \quad 1A', '1M+1A'),
     P(1, 1, r'求升降機的位移。', r'Find the displacement of the lift.',
       r'$-9.0$ m（向下 9.0 m） \quad 1A', r'$-9.0$ m (9.0 m downwards) \quad 1A', '1A'),
     P(1, 2, r'解釋為何升降機位移的大小比它走過的距離小。', r'Explain why the magnitude of the displacement of the lift is smaller than the distance travelled.',
       r'升降機曾改變運動方向（先上後下），位移只取決於起點和終點的直線距離。 \quad 1', r'The lift reversed its direction (up then down); displacement depends only on the straight-line separation of the start and end points. \quad 1', '1')],
    fig_zh=vaxis(-9, 36, 3, 0.11, right={36: '12 樓', 0: 'G 樓（原點）', -9: 'B3'}, path=[0, 36, -9], lab_every=3),
    fig_en=vaxis(-9, 36, 3, 0.11, right={36: '12/F', 0: 'G/F (origin)', -9: 'B3'}, path=[0, 36, -9], lab_every=3)))

# D-SQ3 中：圓形跑道四分點
r = 50
Q.append(sq(2,
    r'圖中顯示一條半徑 50 m 的圓形跑道，P、Q、R、S 把跑道分成四等份，P 在圓心 O 的正東。一名跑手由 P 出發，沿逆時針方向經 Q 跑到 R。',
    r'The figure shows a circular track of radius 50 m. P, Q, R and S divide the track into four equal parts; P is due east of the centre O. A runner starts from P and runs anticlockwise through Q to R.',
    [P(2, 2, r'求跑手由 P 至 R 走過的距離。', r'Find the distance travelled by the runner from P to R.',
       r'$\pi r=\pi(50)$ \quad 1M\\$=%s$ m \quad 1A' % sf(math.pi * r, 3), r'$\pi r=\pi(50)$ \quad 1M\\$=%s$ m \quad 1A' % sf(math.pi * r, 3), '1M+1A'),
     P(2, 2, r'求跑手由 P 至 R 的位移。', r'Find the displacement of the runner from P to R.',
       r'100 m \quad 1A\\向西 \quad 1A', r'100 m \quad 1A\\due west \quad 1A', '1A+1A'),
     P(2, 2, r'跑手繼續跑到 S。求他由 P 至 S 的位移的大小。', r'The runner continues to S. Find the magnitude of his displacement from P to S.',
       r'$\sqrt{50^2+50^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(math.sqrt(2) * r, 3), r'$\sqrt{50^2+50^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(math.sqrt(2) * r, 3), '1M+1A')],
    **figs(circ, 1.7, '50 m', [('P', 0), ('Q', 90), ('R', 180), ('S', 270)], arc=(0, 180))))

# D-SQ4 中：遙控車位置表
ts = [0, 2, 4, 6, 8, 10]
xs = [0, 3.0, 7.5, 7.5, 2.0, -1.5]
d4 = abs(xs[2] - xs[0])
dtot = sum(abs(xs[i + 1] - xs[i]) for i in range(5))
Q.append(sq(2,
    r'一部遙控車沿一條直路移動，取向前為正。下表列出它在不同時刻相對於起點的位置。它只在表中的時刻改變運動方向（或停下）。',
    r'A remote-controlled car moves along a straight road, taking forwards as positive. The table shows its position relative to its starting point at different times. It changes direction (or stops) only at the times listed.',
    [P(1, 1, r'在哪一段時間內遙控車是靜止的？', r'During which time interval is the car at rest?',
       r'$t=4$ s 至 $t=6$ s \quad 1A', r'From $t=4$ s to $t=6$ s \quad 1A', '1A'),
     P(2, 2, r'求遙控車在首 10 s 內走過的總距離。', r'Find the total distance travelled by the car in the first 10 s.',
       r'$7.5+0+(7.5+1.5)$ \quad 1M\\$=%s$ m \quad 1A' % g1(dtot), r'$7.5+0+(7.5+1.5)$ \quad 1M\\$=%s$ m \quad 1A' % g1(dtot), '1M+1A'),
     P(2, 2, r'求遙控車在 $t=4$ s 至 $t=10$ s 期間的位移。', r'Find the displacement of the car from $t=4$ s to $t=10$ s.',
       r'$(-1.5)-(+7.5)$ \quad 1M\\$=-9.0$ m（即向後 9.0 m） \quad 1A', r'$(-1.5)-(+7.5)$ \quad 1M\\$=-9.0$ m (i.e. 9.0 m backwards) \quad 1A', '1M+1A')],
    **tfigs([('$t$ / s', [str(t) for t in ts]), ('位置 / m', ['$0$', '$+3.0$', '$+7.5$', '$+7.5$', '$+2.0$', '$-1.5$'])],
            [('$t$ / s', [str(t) for t in ts]), ('position / m', ['$0$', '$+3.0$', '$+7.5$', '$+7.5$', '$+2.0$', '$-1.5$'])], cw=1.15, hw=2.2)))

# D-SQ5 難：多次反彈
h0, k = 2.0, 0.60
h1 = h0 * k; h2 = h1 * k
dist = h0 + 2 * h1 + h2
Q.append(sq(3,
    r'一個網球由離地 %s m 高處靜止釋放。每次撞地後，它反彈的最大高度是上一次最大高度的 60\%%。網球第二次反彈升到最高點時被接住。取向下為正。' % g1(h0),
    r'A tennis ball is released from rest %s m above the ground. After each impact with the ground, it rebounds to 60\%% of its previous maximum height. The ball is caught at the top of its second rebound. Take downwards as positive.' % g1(h0),
    [P(2, 2, r'求第一次及第二次反彈的最大高度。', r'Find the maximum heights of the first and the second rebounds.',
       r'第一次：$2.0\times0.60=%s$ m \quad 1A\\第二次：$%s\times0.60=%s$ m \quad 1A' % (sf(h1, 2), sf(h1, 2), sf(h2, 2)),
       r'First: $2.0\times0.60=%s$ m \quad 1A\\Second: $%s\times0.60=%s$ m \quad 1A' % (sf(h1, 2), sf(h1, 2), sf(h2, 2)), '1A+1A'),
     P(2, 2, r'求網球由釋放至被接住走過的距離。', r'Find the distance travelled by the ball from release to catch.',
       r'$2.0+2(%s)+%s$ \quad 1M\\$=%s$ m \quad 1A' % (sf(h1, 2), sf(h2, 2), sf(dist, 3)), r'$2.0+2(%s)+%s$ \quad 1M\\$=%s$ m \quad 1A' % (sf(h1, 2), sf(h2, 2), sf(dist, 3)), '1M+1A'),
     P(2, 2, r'求網球的位移。', r'Find the displacement of the ball.',
       r'$2.0-%s$ \quad 1M\\$=+%s$ m（向下） \quad 1A' % (sf(h2, 2), sf(h0 - h2, 2)), r'$2.0-%s$ \quad 1M\\$=+%s$ m (downwards) \quad 1A' % (sf(h2, 2), sf(h0 - h2, 2)), '1M+1A'),
     P(1, 2, r'一名學生說：「若網球反彈很多次才被接住，它的位移可以大於 2.0 m。」這說法是否正確？解釋你的答案。', r'A student says, "If the ball bounces many times before it is caught, its displacement can be greater than 2.0 m." Is this correct? Explain.',
       r'不正確。網球最低只到地面，起點與終點的距離最多是 2.0 m，與反彈次數無關。 \quad 1', r'No. The ball can never go below the ground, so the separation of its start and end points is at most 2.0 m, however many times it bounces. \quad 1', '1')]))

# D-SQ6 易：走廊
e, w = 45, 15
Q.append(sq(1,
    r'一名學生在一條東西向的直走廊上，由課室門口先向東走 %d m 到校務處，然後向西走 %d m 到飲水機。' % (e, w),
    r'In a straight east–west corridor, a student walks %d m east from the classroom door to the school office and then %d m west to the water fountain.' % (e, w),
    [P(1, 1, r'求他走過的距離。', r'Find the distance he walks.',
       r'$45+15=%d$ m \quad 1A' % (e + w), r'$45+15=%d$ m \quad 1A' % (e + w), '1A'),
     P(2, 2, r'取向東為正，求他由課室門口至飲水機的位移。', r'Taking east as positive, find his displacement from the classroom door to the water fountain.',
       r'$(+45)+(-15)$ \quad 1M\\$=+%d$ m \quad 1A' % (e - w), r'$(+45)+(-15)$ \quad 1M\\$=+%d$ m \quad 1A' % (e - w), '1M+1A'),
     P(1, 1, r'另一名學生把答案寫成「位移 $=30$ m」。指出這答案欠缺甚麼。', r'Another student writes "displacement $=30$ m". State what is missing in this answer.',
       r'欠缺方向（應寫向東 30 m 或 $+30$ m 並說明向東為正）。 \quad 1A', r'The direction is missing (it should be 30 m east, or $+30$ m with east taken as positive). \quad 1A', '1A')]))

# D-SQ7 中：羽毛球速度改變
u, v = 18, 25
Q.append(sq(2,
    r'一個羽毛球以 %d %s 水平飛向一名球員，被球拍以 %d %s 沿原路水平打回。取羽毛球被打回後的方向為正。' % (u, MS, v, MS),
    r'A shuttlecock flies horizontally towards a player at %d %s. It is hit back horizontally along the same line at %d %s. Take the direction of the shuttlecock after the hit as positive.' % (u, MS, v, MS),
    [P(2, 2, r'寫出羽毛球被打中前後的速度。', r'Write down the velocities of the shuttlecock before and after it is hit.',
       r'之前：$-%d$ %s \quad 1A\\之後：$+%d$ %s \quad 1A' % (u, MS, v, MS), r'Before: $-%d$ %s \quad 1A\\After: $+%d$ %s \quad 1A' % (u, MS, v, MS), '1A+1A'),
     P(2, 2, r'求羽毛球的速度改變。', r'Find the change in velocity of the shuttlecock.',
       r'$\Delta v=(+25)-(-18)$ \quad 1M\\$=+%d$ %s（沿打回的方向） \quad 1A' % (u + v, MS), r'$\Delta v=(+25)-(-18)$ \quad 1M\\$=+%d$ %s (in the direction of the return) \quad 1A' % (u + v, MS), '1M+1A'),
     P(1, 2, r'羽毛球的速率只改變了 %d %s。解釋為何速度改變的大小比速率的改變大得多。' % (v - u, MS), r'The speed of the shuttlecock changes by only %d %s. Explain why the magnitude of the change in velocity is much larger than the change in speed.' % (v - u, MS),
       r'速度是向量；羽毛球的運動方向反轉，計算速度改變時要考慮方向，兩個速度的大小相加。 \quad 1', r'Velocity is a vector; the direction of motion is reversed, so the direction must be considered and the two magnitudes add up. \quad 1', '1')]))

# D-SQ8 難：停車場螺旋坡道
lv, per, nl = 3.2, 45, 4
Q.append(sq(3,
    r'一個多層停車場以螺旋形坡道連接各層。汽車每沿坡道行駛一整圈（路程 %d m）便上升一層，回到坡道入口的正上方。相鄰兩層相距 %s m。一部汽車由地面入口沿坡道上到 4 樓（即上升 4 層）。' % (per, g1(lv)),
    r'A multi-storey car park has a spiral ramp. Each complete turn of the ramp (a path length of %d m) raises a car by one storey and brings it directly above the ramp entrance. Adjacent storeys are %s m apart. A car drives up the ramp from the ground-level entrance to the 4th storey (i.e. 4 storeys up).' % (per, g1(lv)),
    [P(1, 1, r'求汽車在坡道上走過的距離。', r'Find the distance travelled by the car on the ramp.',
       r'$4\times45=%d$ m \quad 1A' % (nl * per), r'$4\times45=%d$ m \quad 1A' % (nl * per), '1A'),
     P(2, 2, r'求汽車的位移。', r'Find the displacement of the car.',
       r'$4\times3.2=%s$ m \quad 1A\\豎直向上 \quad 1A' % g1(nl * lv), r'$4\times3.2=%s$ m \quad 1A\\vertically upwards \quad 1A' % g1(nl * lv), '1A+1A'),
     P(2, 2, r'汽車在坡道上走了 2.5 圈時，它與入口的水平距離是 18 m。求這時汽車相對入口的位移的大小。', r'When the car has gone 2.5 turns up the ramp, it is 18 m horizontally from the entrance. Find the magnitude of its displacement from the entrance at this moment.',
       r'豎直：$2.5\times3.2=%s$ m \quad 1M\\$\sqrt{18^2+%s^2}=%s$ m \quad 1A' % (g1(2.5 * lv), g1(2.5 * lv), sf(math.hypot(18, 2.5 * lv), 3)),
       r'Vertical: $2.5\times3.2=%s$ m \quad 1M\\$\sqrt{18^2+%s^2}=%s$ m \quad 1A' % (g1(2.5 * lv), g1(2.5 * lv), sf(math.hypot(18, 2.5 * lv), 3)), '1M+1A')]))

# D-SQ9 中：鐵路站表
stn = [('A', 0), ('B', 4.2), ('C', 9.6), ('D', 15.0)]
Q.append(sq(2,
    r'一條筆直的鐵路線上有四個車站，下表列出各站與 A 站的距離（各站依次向東排列）。一列火車由 B 站開出，向東駛到 D 站，然後向西駛回 C 站。取向東為正。',
    r'Four stations lie on a straight railway line. The table gives the distance of each station from station A (the stations are in order towards the east). A train leaves station B, travels east to station D, and then travels west back to station C. Take east as positive.',
    [P(2, 2, r'求火車走過的距離。', r'Find the distance travelled by the train.',
       r'$(15.0-4.2)+(15.0-9.6)$ \quad 1M\\$=%s$ km \quad 1A' % g1(15.0 - 4.2 + 15.0 - 9.6), r'$(15.0-4.2)+(15.0-9.6)$ \quad 1M\\$=%s$ km \quad 1A' % g1(15.0 - 4.2 + 15.0 - 9.6), '1M+1A'),
     P(2, 2, r'求火車的位移。', r'Find the displacement of the train.',
       r'$9.6-4.2$ \quad 1M\\$=+%s$ km（向東） \quad 1A' % g1(9.6 - 4.2), r'$9.6-4.2$ \quad 1M\\$=+%s$ km (east) \quad 1A' % g1(9.6 - 4.2), '1M+1A'),
     P(1, 2, r'若改為取向西為正，(a) 及 (b) 的答案會怎樣改變？', r'If west is taken as positive instead, how would the answers to (a) and (b) change?',
       r'距離不變；位移變為 $-5.4$ km（大小不變、正負號相反）。 \quad 1', r'The distance is unchanged; the displacement becomes $-5.4$ km (same magnitude, opposite sign). \quad 1', '1')],
    **tfigs([('車站', [x[0] for x in stn]), ('與 A 站的距離 / km', [g1(x[1]) if x[1] else '0' for x in stn])],
            [('station', [x[0] for x in stn]), ('distance from A / km', [g1(x[1]) if x[1] else '0' for x in stn])], cw=1.3, hw=3.6)))

# D-SQ10 中：兩人相遇
xb0, xm = 240, 90
Q.append(sq(2,
    r'在一條東西向的直路上，取路燈 L 為原點、向東為正。小明由 $x=0$ 向東走，小美同時由 $x=+%d$ m 向西走，兩人在 $x=+%d$ m 處相遇。相遇後，小明繼續向東走到 $x=+%d$ m，小美則轉身陪小明一起向東走到同一點。' % (xb0, xm, xb0),
    r'On a straight east–west road, take lamp post L as the origin and east as positive. Ming walks east from $x=0$ while Mei walks west at the same time from $x=+%d$ m. They meet at $x=+%d$ m. After meeting, Ming continues east to $x=+%d$ m, and Mei turns round and walks east with him to the same point.' % (xb0, xm, xb0),
    [P(2, 2, r'求兩人在相遇時各自的位移（由出發點起計）。', r'Find the displacement of each person (from his/her starting point) when they meet.',
       r'小明：$+%d$ m \quad 1A\\小美：$%d-%d=-%d$ m \quad 1A' % (xm, xm, xb0, xb0 - xm), r'Ming: $+%d$ m \quad 1A\\Mei: $%d-%d=-%d$ m \quad 1A' % (xm, xm, xb0, xb0 - xm), '1A+1A'),
     P(2, 2, r'求小美走過的總距離及她的總位移。', r'Find the total distance walked by Mei and her total displacement.',
       r'距離 $=150+150=300$ m \quad 1A\\位移 $=0$ \quad 1A', r'Distance $=150+150=300$ m \quad 1A\\Displacement $=0$ \quad 1A', '1A+1A'),
     P(1, 2, r'兩人最後在同一點。他們的總位移是否相同？解釋。', r'They finish at the same point. Are their total displacements the same? Explain.',
       r'不相同。位移由各自的起點量度，小明是 $+240$ m，小美是 0。 \quad 1', r'No. Displacement is measured from each person’s own starting point: Ming’s is $+240$ m, Mei’s is 0. \quad 1', '1')]))

# D-SQ11 中：直路加半圓
AB, rr = 40, 15
dist = AB + math.pi * rr
dfin = AB - 2 * rr


def fig_sq11(L):
    sc = 0.11
    b = PIC
    xA, xB = 0, AB * sc
    xC = (AB - 2 * rr) * sc
    R = rr * sc
    b += midarrow(xA, 0, xB, 0)
    b += r'\draw[thick] (%.3f,0) arc[start angle=0,end angle=180,radius=%.3f];' % (xB, R)
    b += r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (xB - R + 0.05, R, xB - R - 0.05, R)
    b += r'\draw[dashed] (%.3f,0) -- (%.3f,0);' % (xC, xB)
    for lab, x, pos in (('A', xA, 'below'), ('B', xB, 'below'), ('C', xC, 'below')):
        b += r'\fill (%.3f,0) circle (2pt); \node[%s] at (%.3f,0) {%s};' % (x, pos, x, lab)
    b += r'\fill (%.3f,0) circle (1.2pt);' % (xB - R)
    b += r'\draw[gray] (%.3f,0) -- (%.3f,%.3f) node[midway,right,font=\footnotesize] {15 m};' % (xB - R, xB - R + R * 0.707, R * 0.707)
    b += r'\draw[<->] (0,-0.75) -- (%.3f,-0.75) node[midway,below] {40 m};' % xB
    b += north(xB + 1.0, 0.2, L)
    return b + END


Q.append(sq(2,
    r'一名緩步跑者由 A 點沿一條直路向東跑 %d m 到 B 點，然後沿一條半徑 %d m 的半圓形小徑跑到 C 點，C 點在 AB 線上，如圖所示（圖中半圓的直徑 BC 沿 AB 線）。' % (AB, rr),
    r'A jogger runs %d m due east along a straight path from point A to point B, and then along a semicircular path of radius %d m to point C on line AB, as shown (the diameter BC of the semicircle lies along AB).' % (AB, rr),
    [P(2, 2, r'求跑者由 A 至 C 走過的距離。', r'Find the distance travelled by the jogger from A to C.',
       r'$40+\pi(15)$ \quad 1M\\$=%s$ m \quad 1A' % sf(dist, 3), r'$40+\pi(15)$ \quad 1M\\$=%s$ m \quad 1A' % sf(dist, 3), '1M+1A'),
     P(2, 2, r'求跑者由 A 至 C 的位移。', r'Find the displacement of the jogger from A to C.',
       r'$40-2(15)=%d$ m \quad 1A\\向東 \quad 1A' % dfin, r'$40-2(15)=%d$ m \quad 1A\\due east \quad 1A' % dfin, '1A+1A'),
     P(2, 2, r'跑者其後沿直路由 C 跑回 A。求他整段行程（A → B → C → A）走過的距離和位移。', r'The jogger then runs along the straight path from C back to A. Find the distance travelled and the displacement for the whole trip (A → B → C → A).',
       r'距離 $=%s+%d=%s$ m \quad 1A\\位移 $=0$ \quad 1A' % (sf(dist, 3), dfin, sf(dist + dfin, 3)), r'Distance $=%s+%d=%s$ m \quad 1A\\Displacement $=0$ \quad 1A' % (sf(dist, 3), dfin, sf(dist + dfin, 3)), '1A+1A')],
    **figs(fig_sq11)))

# D-SQ12 易：定義及例子
Q.append(sq(1,
    r'距離和位移都用來描述物體的移動。',
    r'Distance and displacement are both used to describe the movement of an object.',
    [P(2, 2, r'分別寫出距離和位移的意思。', r'State the meaning of distance and of displacement.',
       r'距離：物體實際走過的路徑的總長度 \quad 1\\位移：由起點指向終點的直線距離及方向 \quad 1', r'Distance: the total length of the actual path travelled \quad 1\\Displacement: the straight-line distance from the start point to the end point, together with its direction \quad 1', '1+1'),
     P(1, 1, r'在甚麼情況下，物體走過的距離等於它的位移的大小？', r'Under what condition is the distance travelled by an object equal to the magnitude of its displacement?',
       r'物體沿直線運動而不改變方向。 \quad 1', r'The object moves along a straight line without changing direction. \quad 1', '1'),
     P(1, 1, r'舉出一個「距離不為零但位移為零」的日常例子。', r'Give an everyday example in which the distance travelled is not zero but the displacement is zero.',
       r'例如：沿跑道跑一圈回到起點（任何回到起點的例子）。 \quad 1', r'e.g. running one lap of a track back to the start (any example of returning to the starting point). \quad 1', '1')]))

# D-SQ13 難：反推兩段路程
tot, back = 18, 4
x = (tot - back) / 2
Q.append(sq(3,
    r'一部掃地機械人沿一條直線先向前移動一段距離，然後掉頭沿同一直線移動另一段距離後停下。它走過的總距離是 %d m，停下時在起點後方 %d m。' % (tot, back),
    r'A robot vacuum cleaner moves forwards along a straight line, then turns round and moves along the same line before stopping. The total distance it travels is %d m and it stops %d m behind its starting point.' % (tot, back),
    [P(2, 2, r'設機械人向前移動了 $x$ m。寫出 $x$ 須符合的方程。', r'Let the forward distance be $x$ m. Write down an equation that $x$ must satisfy.',
       r'掉頭後移動 $x+4$ m \quad 1M\\$x+(x+4)=18$ \quad 1A', r'The backward distance is $x+4$ m \quad 1M\\$x+(x+4)=18$ \quad 1A', '1M+1A'),
     P(1, 1, r'求兩段移動各自的距離。', r'Find the distance of each of the two movements.',
       r'向前 %d m，掉頭後 %d m \quad 1A' % (x, x + back), r'Forwards %d m, backwards %d m \quad 1A' % (x, x + back), '1A'),
     P(2, 2, r'在整段過程中，機械人離起點最遠是多少？在哪一方？解釋。', r'During the whole motion, what is the greatest distance of the robot from its starting point, and on which side? Explain.',
       r'前方 %d m 處（掉頭點） \quad 1A\\因為後方最遠只有 %d m，小於 %d m \quad 1' % (x, back, x), r'%d m in front, at the turning point \quad 1A\\because the farthest point behind is only %d m, less than %d m \quad 1' % (x, back, x), '1A+1')]))

# D-SQ14 中：井（豎直圖）
Q.append(sq(2,
    r'取地面為原點、向上為正。一個水桶由地面上 1.2 m 處被放下，豎直下降至地面下 6.5 m 的水面，盛水後被豎直拉起至地面下 2.0 m 處，如圖所示。',
    r'Take ground level as the origin and upwards as positive. A bucket is lowered vertically from 1.2 m above the ground down to the water surface 6.5 m below the ground. After filling with water it is pulled up vertically to 2.0 m below the ground, as shown.',
    [P(1, 1, r'寫出水面的位置。', r'Write down the position of the water surface.',
       r'$-6.5$ m \quad 1A', r'$-6.5$ m \quad 1A', '1A'),
     P(2, 2, r'求水桶的位移。', r'Find the displacement of the bucket.',
       r'$(-2.0)-(+1.2)$ \quad 1M\\$=-3.2$ m（向下 3.2 m） \quad 1A', r'$(-2.0)-(+1.2)$ \quad 1M\\$=-3.2$ m (3.2 m downwards) \quad 1A', '1M+1A'),
     P(2, 2, r'求水桶走過的距離。', r'Find the distance travelled by the bucket.',
       r'$(1.2+6.5)+(6.5-2.0)$ \quad 1M\\$=%s$ m \quad 1A' % g1(7.7 + 4.5), r'$(1.2+6.5)+(6.5-2.0)$ \quad 1M\\$=%s$ m \quad 1A' % g1(7.7 + 4.5), '1M+1A')],
    fig_zh=vaxis(-7, 2, 1, 0.42, right={1.2: '起點', 0: '地面', -2.0: '終點', -6.5: '水面'}, path=[1.2, -6.5, -2.0]),
    fig_en=vaxis(-7, 2, 1, 0.42, right={1.2: 'start', 0: 'ground', -2.0: 'end', -6.5: 'water surface'}, path=[1.2, -6.5, -2.0])))

# D-SQ15 中：旋轉門
r = 1.5
Q.append(sq(2,
    r'一道旋轉門的門扇長 1.5 m（由中軸至外緣）。門扇外緣的一點 X 由 P 點開始，隨門轉動，如圖所示（俯視圖）。',
    r'A wing of a revolving door is 1.5 m long (from the central axis to its outer edge). Point X on the outer edge starts at P and moves as the door turns, as shown (top view).',
    [P(2, 2, r'門轉了 $90^\circ$ 後，X 到達 Q。求 X 走過的距離。', r'After the door turns through $90^\circ$, X reaches Q. Find the distance travelled by X.',
       r'$\dfrac{1}{4}\times2\pi(1.5)$ \quad 1M\\$=%s$ m \quad 1A' % sf(0.5 * math.pi * r, 3), r'$\dfrac{1}{4}\times2\pi(1.5)$ \quad 1M\\$=%s$ m \quad 1A' % sf(0.5 * math.pi * r, 3), '1M+1A'),
     P(2, 2, r'求 X 由 P 至 Q 的位移的大小。', r'Find the magnitude of the displacement of X from P to Q.',
       r'$\sqrt{1.5^2+1.5^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(math.sqrt(2) * r, 3), r'$\sqrt{1.5^2+1.5^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(math.sqrt(2) * r, 3), '1M+1A'),
     P(2, 2, r'門由 P 開始共轉了 $270^\circ$。求 X 的位移的大小，並說明它與 (b) 的答案的關係。', r'The door turns through a total of $270^\circ$ from P. Find the magnitude of the displacement of X and state how it compares with the answer to (b).',
       r'$%s$ m \quad 1A\\與 (b) 相同（終點與 P 同樣相隔 $90^\circ$），但方向不同 \quad 1' % sf(math.sqrt(2) * r, 3), r'$%s$ m \quad 1A\\Same as (b) (the end point is again $90^\circ$ from P) but in a different direction \quad 1' % sf(math.sqrt(2) * r, 3), '1A+1')],
    **figs(circ, 1.5, '1.5 m', [('P', 0), ('Q', 90)], arc=(0, 90), comp=False)))

# D-SQ16 中：不同原點
Q.append(sq(2,
    r'一條筆直的東西向道路上有學校、車站和公園，位置如圖所示（以學校為原點、向東為正）。一部巴士由車站駛到公園。',
    r'A school, a bus station and a park are on a straight east–west road, at the positions shown (with the school as the origin and east as positive). A bus travels from the station to the park.',
    [P(2, 2, r'以學校為原點，寫出車站和公園的位置，並求巴士的位移。', r'With the school as the origin, write down the positions of the station and the park, and find the displacement of the bus.',
       r'車站 $-1.5$ km，公園 $+2.5$ km \quad 1A\\位移 $=2.5-(-1.5)=+4.0$ km \quad 1A', r'Station $-1.5$ km, park $+2.5$ km \quad 1A\\Displacement $=2.5-(-1.5)=+4.0$ km \quad 1A', '1A+1A'),
     P(2, 2, r'改以車站為原點（仍取向東為正），重做 (a)。', r'Repeat (a) using the station as the origin (east still positive).',
       r'車站 0，公園 $+4.0$ km \quad 1A\\位移 $=+4.0$ km \quad 1A', r'Station 0, park $+4.0$ km \quad 1A\\Displacement $=+4.0$ km \quad 1A', '1A+1A'),
     P(1, 2, r'根據 (a) 及 (b)，原點的選擇會否影響位置和位移？', r'From (a) and (b), does the choice of origin affect the positions and the displacement?',
       r'位置會改變，但位移不變。 \quad 1', r'The positions change but the displacement does not. \quad 1', '1')],
    fig_zh='', fig_en=''))
Q[-1]['fig_zh'] = numline('zh', -2, 3, 0.5, 2.0, pts={'車站': -1.5, '學校': 0, '公園': 2.5}, unit='km', pos=('東 (+)', 'east (+)'), lab_every=2)
Q[-1]['fig_en'] = numline('en', -2, 3, 0.5, 2.0, pts={'station': -1.5, 'school': 0, 'park': 2.5}, unit='km', pos=('東 (+)', 'east (+)'), lab_every=2)

# D-SQ17 難：穿梭跑（錐筒）
cones = [0, 5, 10, 15]
dist = 2 * (5 + 10 + 15)
Q.append(sq(3,
    r'在一項穿梭跑中，四個錐筒放在一條直線上，與起點的距離分別是 0 m、5 m、10 m 和 15 m（如圖）。一名學生由 0 m 的錐筒出發，跑到 5 m 錐筒後跑回起點，再跑到 10 m 錐筒後跑回起點，最後跑到 15 m 錐筒後跑回起點。取離開起點的方向為正。',
    r'In a shuttle run, four cones are placed along a straight line at 0 m, 5 m, 10 m and 15 m from the start (see figure). A student starts at the 0 m cone, runs to the 5 m cone and back to the start, then to the 10 m cone and back, and finally to the 15 m cone and back to the start. Take the direction away from the start as positive.',
    [P(2, 2, r'求學生走過的總距離。', r'Find the total distance run by the student.',
       r'$2(5+10+15)$ \quad 1M\\$=%d$ m \quad 1A' % dist, r'$2(5+10+15)$ \quad 1M\\$=%d$ m \quad 1A' % dist, '1M+1A'),
     P(2, 2, r'求學生剛觸及 15 m 錐筒時已走過的距離及其位移。', r'Find the distance run and the displacement of the student at the moment he touches the 15 m cone.',
       r'距離 $=10+20+15=45$ m \quad 1A\\位移 $=+15$ m \quad 1A', r'Distance $=10+20+15=45$ m \quad 1A\\Displacement $=+15$ m \quad 1A', '1A+1A'),
     P(2, 3, r'解釋為何在整段穿梭跑中，學生走過的距離一直增加，但他的位移卻時增時減。', r'Explain why the distance run keeps increasing during the whole shuttle run, but the displacement sometimes increases and sometimes decreases.',
       r'距離是路徑的總長度，每走一步都會增加 \quad 1\\位移只看與起點的直線距離及方向；跑回起點時與起點的距離減少，位移減少 \quad 1', r'Distance is the total path length, which increases with every step \quad 1\\Displacement depends only on the straight-line separation from the start; when running back towards the start this decreases \quad 1', '1+1')],
    **figs(numline, 0, 15, 5, 0.6, cones=cones, pos=('正方向', 'positive'), ptdown=False)))

# D-SQ18 易：倒車
Q.append(sq(1,
    r'取汽車車頭所向的方向為正。一部汽車在直路上以 2.0 %s 的速率倒後行駛了 6.0 m。' % MS,
    r'Take the direction in which the front of a car points as positive. The car reverses along a straight road at a speed of 2.0 %s and moves 6.0 m.' % MS,
    [P(1, 1, r'寫出汽車倒後時的速度。', r'Write down the velocity of the car while reversing.',
       r'$-2.0$ %s \quad 1A' % MS, r'$-2.0$ %s \quad 1A' % MS, '1A'),
     P(1, 1, r'寫出汽車的位移。', r'Write down the displacement of the car.',
       r'$-6.0$ m \quad 1A', r'$-6.0$ m \quad 1A', '1A'),
     P(1, 1, r'寫出汽車走過的距離。', r'Write down the distance travelled by the car.',
       r'6.0 m（距離不會是負數） \quad 1A', r'6.0 m (distance is never negative) \quad 1A', '1A')]))

# D-SQ19 中：航拍機高度表
ts = [0, 10, 20, 30, 40]
hs = [0, 25, 60, 40, 15]
up = sum(max(0, hs[i + 1] - hs[i]) for i in range(4))
dn = sum(max(0, hs[i] - hs[i + 1]) for i in range(4))
Q.append(sq(2,
    r'一部航拍機只沿豎直方向升降。下表列出它離地的高度。航拍機只在表中的時刻改變運動方向。取向上為正。',
    r'A drone moves only vertically. The table shows its height above the ground. It changes direction only at the times listed. Take upwards as positive.',
    [P(2, 2, r'求航拍機在 40 s 內走過的距離。', r'Find the distance travelled by the drone in the 40 s.',
       r'$60+(60-15)$ \quad 1M\\$=%d$ m \quad 1A' % (up + dn), r'$60+(60-15)$ \quad 1M\\$=%d$ m \quad 1A' % (up + dn), '1M+1A'),
     P(1, 1, r'求航拍機在 40 s 內的位移。', r'Find the displacement of the drone in the 40 s.',
       r'$+15$ m（向上 15 m） \quad 1A', r'$+15$ m (15 m upwards) \quad 1A', '1A'),
     P(2, 2, r'一名學生只看 $t=0$ 和 $t=40$ s 兩個讀數來計算走過的距離。解釋為何這方法不正確。', r'A student calculates the distance travelled using only the readings at $t=0$ and $t=40$ s. Explain why this method is incorrect.',
       r'航拍機在中途改變了運動方向（20 s 後下降） \quad 1\\首尾讀數只可求位移，距離要把每段的路程加起來 \quad 1', r'The drone changed direction on the way (it descended after 20 s) \quad 1\\The first and last readings give only the displacement; the distance is the sum of the lengths of all stages \quad 1', '1+1')],
    **tfigs([('$t$ / s', [str(t) for t in ts]), ('高度 / m', [str(h) for h in hs])],
            [('$t$ / s', [str(t) for t in ts]), ('height / m', [str(h) for h in hs])], cw=1.2, hw=2.2)))

# D-SQ20 中：量度彎曲路軌的距離及位移（實驗）
Q.append(sq(2,
    r'一部玩具車在實驗桌上沿一條彎曲的膠路軌由 X 端行駛到 Y 端。實驗室提供一條幼繩、一把米尺和一支記號筆。',
    r'A toy car runs along a curved plastic track on a bench from end X to end Y. A piece of thin string, a metre rule and a marker pen are provided.',
    [P(3, 4, r'描述如何量度玩具車由 X 至 Y 走過的距離。', r'Describe how to measure the distance travelled by the toy car from X to Y.',
       r'把幼繩沿着路軌由 X 緊貼鋪到 Y \quad 1\\用記號筆在繩上標記 X 和 Y 的位置 \quad 1\\拉直幼繩，用米尺量度兩標記之間的長度 \quad 1', r'Lay the string closely along the track from X to Y \quad 1\\Mark the positions of X and Y on the string with the marker pen \quad 1\\Straighten the string and measure the length between the marks with the metre rule \quad 1', '1+1+1'),
     P(2, 2, r'描述如何求玩具車由 X 至 Y 的位移。', r'Describe how to find the displacement of the toy car from X to Y.',
       r'用米尺量度 X 與 Y 之間的直線距離 \quad 1\\並寫出由 X 指向 Y 的方向 \quad 1', r'Measure the straight-line distance between X and Y with the metre rule \quad 1\\and state the direction from X to Y \quad 1', '1+1'),
     P(1, 1, r'預測 (a) 和 (b) 所得長度的大小關係。', r'Predict how the lengths obtained in (a) and (b) compare.',
       r'(a) 的距離大於 (b) 的位移大小。 \quad 1', r'The distance in (a) is greater than the magnitude of the displacement in (b). \quad 1', '1')]))

# =====================================================================
# 距離與位移 S（13 題）
# =====================================================================
n_, s_ = 450, 720
Q.append(s(1, 2, 2,
    r'取向北為正。一名行山人士沿一條南北向的直路先向北走 %d m，再向南走 %d m。求她走過的距離和位移。' % (n_, s_),
    r'Take north as positive. A hiker on a straight north–south path walks %d m north and then %d m south. Find the distance she walks and her displacement.' % (n_, s_),
    r'距離 $=450+720=%d$ m \quad 1A\\位移 $=450-720=-%d$ m（向南 %d m） \quad 1A' % (n_ + s_, s_ - n_, s_ - n_),
    r'Distance $=450+720=%d$ m \quad 1A\\Displacement $=450-720=-%d$ m (%d m south) \quad 1A' % (n_ + s_, s_ - n_, s_ - n_)))

hb, nb = 0.90, 12
Q.append(s(1, 2, 2,
    r'一名籃球員原地拍球。球每次由手中豎直落下 %s m 到地面，再反彈 %s m 回到手中。球共落下和反彈了 %d 次（每次一落一彈），最後回到手中。求球走過的距離和位移。' % ('0.90', '0.90', nb),
    r'A basketball player dribbles a ball on the spot. Each time, the ball falls vertically %s m from the hand to the floor and rebounds %s m back to the hand. This happens %d times (each a fall and a rebound), and the ball ends in the hand. Find the distance travelled and the displacement of the ball.' % ('0.90', '0.90', nb),
    r'距離 $=12\times2\times0.90=%s$ m \quad 1A\\位移 $=0$ \quad 1A' % g1(nb * 2 * hb),
    r'Distance $=12\times2\times0.90=%s$ m \quad 1A\\Displacement $=0$ \quad 1A' % g1(nb * 2 * hb)))

r = 36
Q.append(s(2, 2, 3,
    r'一名跑手沿半徑 %d m 的圓形跑道跑了 $\dfrac{3}{4}$ 圈。求他走過的距離和位移的大小。' % r,
    r'A runner runs $\dfrac{3}{4}$ of a lap round a circular track of radius %d m. Find the distance travelled and the magnitude of his displacement.' % r,
    r'距離 $=\dfrac{3}{4}\times2\pi(36)=%s$ m \quad 1A\\位移 $=\sqrt{36^2+36^2}=%s$ m \quad 1A' % (sf(1.5 * math.pi * r, 3), sf(math.sqrt(2) * r, 3)),
    r'Distance $=\dfrac{3}{4}\times2\pi(36)=%s$ m \quad 1A\\Displacement $=\sqrt{36^2+36^2}=%s$ m \quad 1A' % (sf(1.5 * math.pi * r, 3), sf(math.sqrt(2) * r, 3))))

fh = 3.4
Q.append(s(2, 2, 2,
    r'一幢大廈相鄰兩層相距 %s m。一部升降機由地庫 2 層（B2，比地面低兩層）上升到 15 樓。取向上為正，求升降機的位移。' % g1(fh),
    r'Adjacent floors of a building are %s m apart. A lift goes up from Basement 2 (B2, two floors below the ground floor) to the 15th floor. Taking upwards as positive, find the displacement of the lift.' % g1(fh),
    r'共上升 $15-(-2)=17$ 層 \quad 1M\\位移 $=17\times3.4=+%s$ m \quad 1A' % g1(17 * fh),
    r'It rises $15-(-2)=17$ floors \quad 1M\\Displacement $=17\times3.4=+%s$ m \quad 1A' % g1(17 * fh)))

Q.append(s(2, 3, 3,
    r'一個球由離地 3.0 m 高處靜止釋放，撞地後豎直反彈至離地 1.8 m 的最高點，然後落下，在離地 0.50 m 處被接住。求球走過的距離和位移。',
    r'A ball is released from rest 3.0 m above the ground. It rebounds vertically to a maximum height of 1.8 m above the ground, then falls and is caught 0.50 m above the ground. Find the distance travelled and the displacement of the ball.',
    r'距離 $=3.0+1.8+(1.8-0.50)$ \quad 1M\\$=%s$ m \quad 1A\\位移 $=3.0-0.50=2.5$ m 向下 \quad 1A' % g1(3.0 + 1.8 + 1.3),
    r'Distance $=3.0+1.8+(1.8-0.50)$ \quad 1M\\$=%s$ m \quad 1A\\Displacement $=3.0-0.50=2.5$ m downwards \quad 1A' % g1(3.0 + 1.8 + 1.3)))

Q.append(s(2, 2, 2,
    r'取向上為正。一個膠球以 7.5 %s 豎直向下撞擊彈床，然後以 5.0 %s 豎直向上彈起。求膠球的速度改變。' % (MS, MS),
    r'Take upwards as positive. A rubber ball hits a trampoline vertically downwards at 7.5 %s and bounces vertically upwards at 5.0 %s. Find the change in velocity of the ball.' % (MS, MS),
    r'$\Delta v=(+5.0)-(-7.5)$ \quad 1M\\$=+12.5$ %s（向上） \quad 1A' % MS,
    r'$\Delta v=(+5.0)-(-7.5)$ \quad 1M\\$=+12.5$ %s (upwards) \quad 1A' % MS))

a = 0.9 + 1.5
Q.append(s(3, 3, 3,
    r'一名遠足人士在一條東西向的直路上先向東走一段距離，然後向西走 1.5 km。這時他的位移是向東 0.9 km。求他向東走了多遠，以及他走過的總距離。',
    r'A hiker on a straight east–west path walks some distance east and then 1.5 km west. His displacement is now 0.9 km east. Find how far he walked east and the total distance he walked.',
    r'向東一段 $=0.9+1.5$ \quad 1M\\$=%s$ km \quad 1A\\總距離 $=2.4+1.5=%s$ km \quad 1A' % (g1(a), g1(a + 1.5)),
    r'Eastward part $=0.9+1.5$ \quad 1M\\$=%s$ km \quad 1A\\Total distance $=2.4+1.5=%s$ km \quad 1A' % (g1(a), g1(a + 1.5))))

r = 25
Q.append(s(2, 2, 2,
    r'一名小孩沿一個半徑 %d m 的半圓形花園的弧形邊緣，由直徑的一端走到另一端，然後沿直徑走回出發點。求她走過的距離和位移。' % r,
    r'A child walks along the curved edge of a semicircular garden of radius %d m from one end of the diameter to the other, and then walks back along the diameter to the starting point. Find the distance travelled and the displacement.' % r,
    r'距離 $=\pi(25)+2(25)=%s$ m \quad 1A\\位移 $=0$ \quad 1A' % sf(math.pi * r + 2 * r, 3),
    r'Distance $=\pi(25)+2(25)=%s$ m \quad 1A\\Displacement $=0$ \quad 1A' % sf(math.pi * r + 2 * r, 3)))

Q.append(s(2, 2, 2,
    r'一名泳手在長 25 m 的泳池中由一端出發，共游了 325 m（每游一個池長便轉身）。求他最後的位移的大小。',
    r'A swimmer starts at one end of a 25 m pool and swims a total of 325 m (turning at the end of each length). Find the magnitude of his final displacement.',
    r'池長數 $=\dfrac{325}{25}=13$（單數） \quad 1M\\他在另一端，位移大小 $=25$ m \quad 1A',
    r'Number of lengths $=\dfrac{325}{25}=13$ (odd) \quad 1M\\He is at the other end, so the displacement is 25 m \quad 1A'))

Q.append(s(2, 2, 2,
    r'取向右為正。一顆珠子在一條直線上先後經過 $x=-3.5$ m、$x=+6.0$ m 及 $x=+1.5$ m 三點（只在這三點改變方向）。求珠子由第一點至第三點走過的距離和位移。',
    r'Take right as positive. A bead moves along a straight line, passing $x=-3.5$ m, then $x=+6.0$ m and then $x=+1.5$ m (changing direction only at these points). Find the distance travelled and the displacement of the bead from the first point to the third point.',
    r'距離 $=9.5+4.5=%s$ m \quad 1A\\位移 $=1.5-(-3.5)=+5.0$ m \quad 1A' % g1(14.0),
    r'Distance $=9.5+4.5=%s$ m \quad 1A\\Displacement $=1.5-(-3.5)=+5.0$ m \quad 1A' % g1(14.0)))

r = 1.8
Q.append(s(3, 3, 3,
    r'一個時鐘的秒針長 1.8 cm。求秒針尖端在 20 s 內走過的距離和位移的大小。',
    r'The second hand of a clock is 1.8 cm long. Find the distance travelled and the magnitude of the displacement of its tip in 20 s.',
    r'20 s 轉 $\dfrac{20}{60}\times360^\circ=120^\circ$ \quad 1M\\距離 $=\dfrac{1}{3}\times2\pi(1.8)=%s$ cm \quad 1A\\位移 $=2(1.8)\sin60^\circ=%s$ cm \quad 1A' % (sf(2 * math.pi * r / 3, 3), sf(2 * r * math.sin(math.radians(60)), 3)),
    r'In 20 s it turns $\dfrac{20}{60}\times360^\circ=120^\circ$ \quad 1M\\Distance $=\dfrac{1}{3}\times2\pi(1.8)=%s$ cm \quad 1A\\Displacement $=2(1.8)\sin60^\circ=%s$ cm \quad 1A' % (sf(2 * math.pi * r / 3, 3), sf(2 * r * math.sin(math.radians(60)), 3))))

Q.append(s(2, 2, 2,
    r'碼頭甲和碼頭乙相距 2.4 km。一艘渡輪由甲沿直線駛到乙，再駛回甲，然後駛到甲乙之間的中點停下。求渡輪走過的距離和位移。',
    r'Pier X and pier Y are 2.4 km apart. A ferry sails in a straight line from X to Y, back to X, and then to the midpoint between X and Y, where it stops. Find the distance travelled and the displacement of the ferry.',
    r'距離 $=2.4+2.4+1.2=%s$ km \quad 1A\\位移 $=1.2$ km，由甲指向乙 \quad 1A' % g1(6.0),
    r'Distance $=2.4+2.4+1.2=%s$ km \quad 1A\\Displacement $=1.2$ km, directed from X towards Y \quad 1A' % g1(6.0)))

Q.append(s(1, 2, 2,
    r'取向南為正。一部汽車沿一條南北向的直路向北行駛了 3.0 km。寫出汽車的位移和走過的距離。',
    r'Take south as positive. A car travels 3.0 km north along a straight north–south road. Write down the displacement of the car and the distance it travels.',
    r'位移 $=-3.0$ km \quad 1A\\距離 $=3.0$ km \quad 1A',
    r'Displacement $=-3.0$ km \quad 1A\\Distance $=3.0$ km \quad 1A'))

# =====================================================================
# 標量與向量、物理量及單位 MC（17 題）
# =====================================================================
T = 'scalar'

Q.append(mc(1,
    r'以下哪一個物理量是向量？',
    r'Which of the following physical quantities is a vector?',
    ('位移', 'displacement'), [('距離', 'distance'), ('時間', 'time'), ('質量', 'mass')], 'C',
    r'位移有大小和方向，是向量。距離、時間和質量只有大小，是標量。',
    r'Displacement has both magnitude and direction, so it is a vector. Distance, time and mass have magnitude only; they are scalars.'))

Q.append(mc(1,
    r'以下哪一個物理量是標量？',
    r'Which of the following physical quantities is a scalar?',
    ('溫度', 'temperature'), [('位移', 'displacement'), ('速度', 'velocity'), ('速度的改變', 'change in velocity')], 'D',
    r'溫度只有大小（雖然可以是負數，例如 $-5\ ^\circ$C），沒有方向，是標量。其餘三個都有方向。',
    r'Temperature has magnitude only (it can be negative, e.g. $-5\ ^\circ$C, but it has no direction), so it is a scalar. The other three have directions.'))

Q.append(mc(1,
    r'以下哪一個不是國際單位制（SI）的基本單位？',
    r'Which of the following is NOT an SI base unit?',
    ('焦耳（J）', 'joule (J)'), [('千克（kg）', 'kilogram (kg)'), ('秒（s）', 'second (s)'), ('安培（A）', 'ampere (A)')], 'D',
    r'焦耳是能量的單位，是由基本單位組成的導出單位。kg、s、A 都是 SI 基本單位。',
    r'The joule is the unit of energy, a derived unit made up of base units. kg, s and A are all SI base units.'))

Q.append(mc(1,
    r'2.5 km 等於',
    r'2.5 km is equal to',
    r'$2.5\times10^{3}$ m', [r'$2.5\times10^{6}$ m', r'$2.5\times10^{-3}$ m', r'$2.5\times10^{2}$ m'], 'A',
    r'k（千）$=10^{3}$，所以 $2.5$ km $=2.5\times10^{3}$ m。B 把 k 當成 M（$10^6$）；C 方向倒轉；D 只乘 100。',
    r'k (kilo) $=10^{3}$, so $2.5$ km $=2.5\times10^{3}$ m. B treats k as M ($10^6$); C converts the wrong way; D multiplies by 100 only.'))

Q.append(mc(2,
    r'一枚螺絲長 36 mm。以 m 為單位，它的長度是',
    r'A screw is 36 mm long. Its length in metres is',
    r'$3.6\times10^{-2}$ m', [r'$3.6\times10^{-3}$ m', r'$3.6\times10^{-1}$ m', r'$3.6\times10^{4}$ m'], 'B',
    r'$36$ mm $=36\times10^{-3}$ m $=3.6\times10^{-2}$ m。A 寫成科學記數時多移了一位；C 把 mm 當 cm；D 方向倒轉。',
    r'$36$ mm $=36\times10^{-3}$ m $=3.6\times10^{-2}$ m. A shifts one place too many when writing in scientific notation; C treats mm as cm; D converts the wrong way.'))
Q[-1]['opts'] = [r'$3.6\times10^{-3}$ m', r'$3.6\times10^{-2}$ m', r'$3.6\times10^{-1}$ m', r'$3.6\times10^{4}$ m']
CHECK[-1] = (Q[-1]['opts'], r'$3.6\times10^{-2}$ m', 'B')

Q.append(mc(2,
    r'一部相機的快門打開了 450 $\mu$s。以 s 為單位，這時間是',
    r'The shutter of a camera opens for 450 $\mu$s. In seconds, this time is',
    r'$4.5\times10^{-4}$ s', [r'$4.5\times10^{-1}$ s', r'$4.5\times10^{-7}$ s', r'$4.5\times10^{-6}$ s'], 'C',
    r'$\mu=10^{-6}$：$450\times10^{-6}=4.5\times10^{-4}$ s。A 把 $\mu$ 當 m（$10^{-3}$）；B 把 $\mu$ 當 n（$10^{-9}$）；D 忘了 450 本身是 $4.5\times10^{2}$。',
    r'$\mu=10^{-6}$: $450\times10^{-6}=4.5\times10^{-4}$ s. A treats $\mu$ as m ($10^{-3}$); B treats $\mu$ as n ($10^{-9}$); D forgets that 450 itself is $4.5\times10^{2}$.'))
Q[-1]['opts'] = [r'$4.5\times10^{-1}$ s', r'$4.5\times10^{-7}$ s', r'$4.5\times10^{-4}$ s', r'$4.5\times10^{-6}$ s']
CHECK[-1] = (Q[-1]['opts'], r'$4.5\times10^{-4}$ s', 'C')

Q.append(mc(2,
    r'密度的定義是「質量 ÷ 體積」。以 SI 基本單位表示，密度的單位是',
    r'Density is defined as mass ÷ volume. In SI base units, the unit of density is',
    r'kg m$^{-3}$', [r'kg m$^{3}$', r'g cm$^{-3}$', r'm$^{3}$ kg$^{-1}$'], 'D',
    r'質量單位 kg，體積單位 m$^{3}$，所以密度單位 $=$ kg ÷ m$^{3}$ $=$ kg m$^{-3}$。A 把除號當乘號；B 的 g 和 cm 不是 SI 基本單位；C 是體積 ÷ 質量。',
    r'Mass is in kg and volume in m$^{3}$, so the unit of density is kg ÷ m$^{3}$ $=$ kg m$^{-3}$. A multiplies instead of divides; B uses g and cm, which are not SI base units; C is volume ÷ mass.'))
Q[-1]['opts'] = [r'kg m$^{3}$', r'g cm$^{-3}$', r'm$^{3}$ kg$^{-1}$', r'kg m$^{-3}$']
CHECK[-1] = (Q[-1]['opts'], r'kg m$^{-3}$', 'D')

Q.append(mc(2,
    r'以下哪些陳述是正確的？\\(1) 速率是標量，速度是向量。\\(2) 物體的平均速率必定等於其平均速度的大小。\\(3) 質量是標量。',
    r'Which of the following statements is/are correct?\\(1) Speed is a scalar and velocity is a vector.\\(2) The average speed of an object must be equal to the magnitude of its average velocity.\\(3) Mass is a scalar.',
    *sts('13', ['1', '2', '123'], 'A'),
    r'(1) 對。(2) 錯：平均速率用距離，平均速度用位移；物體改變方向時兩者不同。(3) 對：質量只有大小。',
    r'(1) Correct. (2) Wrong: average speed uses distance, average velocity uses displacement; they differ when the object changes direction. (3) Correct: mass has magnitude only.'))
Q[-1]['opts_zh'] = [st('13')[0], st('1')[0], st('2')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('13')[1], st('1')[1], st('2')[1], st('123')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('13')[0], 'A')
CHECK[-1] = (Q[-1]['opts_en'], st('13')[1], 'A')

Q.append(mc(2,
    r'一枚郵票的面積是 3.2 cm$^{2}$。以 m$^{2}$ 為單位，它的面積是',
    r'The area of a stamp is 3.2 cm$^{2}$. In m$^{2}$, its area is',
    r'$3.2\times10^{-4}$ m$^{2}$', [r'$3.2\times10^{-2}$ m$^{2}$', r'$3.2\times10^{-6}$ m$^{2}$', r'$3.2\times10^{2}$ m$^{2}$'], 'B',
    r'1 cm $=10^{-2}$ m，所以 1 cm$^{2}=(10^{-2})^{2}=10^{-4}$ m$^{2}$；$3.2$ cm$^{2}=3.2\times10^{-4}$ m$^{2}$。A 忘了平方；C 把 cm 當 mm；D 方向倒轉。',
    r'1 cm $=10^{-2}$ m, so 1 cm$^{2}=(10^{-2})^{2}=10^{-4}$ m$^{2}$; $3.2$ cm$^{2}=3.2\times10^{-4}$ m$^{2}$. A forgets to square; C treats cm as mm; D converts the wrong way.'))
Q[-1]['opts'] = [r'$3.2\times10^{-2}$ m$^{2}$', r'$3.2\times10^{-4}$ m$^{2}$', r'$3.2\times10^{-6}$ m$^{2}$', r'$3.2\times10^{2}$ m$^{2}$']
CHECK[-1] = (Q[-1]['opts'], r'$3.2\times10^{-4}$ m$^{2}$', 'B')

Q.append(mc(2,
    r'一杯水的體積是 250 cm$^{3}$。以 m$^{3}$ 為單位，它的體積是',
    r'A cup of water has a volume of 250 cm$^{3}$. In m$^{3}$, its volume is',
    r'$2.5\times10^{-4}$ m$^{3}$', [r'$2.5\times10^{-1}$ m$^{3}$', r'$2.5\times10^{-2}$ m$^{3}$', r'$2.5\times10^{-6}$ m$^{3}$'], 'D',
    r'1 cm$^{3}=(10^{-2})^{3}=10^{-6}$ m$^{3}$；$250\times10^{-6}=2.5\times10^{-4}$ m$^{3}$。A 用了 $10^{-3}$（把 cm$^{3}$ 當 L）；B 只平方而沒有立方（$10^{-4}$）；C 忘了 250 是 $2.5\times10^{2}$。',
    r'1 cm$^{3}=(10^{-2})^{3}=10^{-6}$ m$^{3}$; $250\times10^{-6}=2.5\times10^{-4}$ m$^{3}$. A uses $10^{-3}$ (treating cm$^{3}$ as litres); B squares instead of cubing ($10^{-4}$); C forgets that 250 is $2.5\times10^{2}$.'))

Q.append(mc(1,
    r'一條頭髮的直徑是 80 $\mu$m。以 mm 為單位，它的直徑是',
    r'The diameter of a hair is 80 $\mu$m. In millimetres, its diameter is',
    '0.080 mm', ['0.80 mm', '8.0 mm', '0.0080 mm'], 'A',
    r'1 $\mu$m $=10^{-3}$ mm，$80\ \mu$m $=80\times10^{-3}=0.080$ mm。B、D 小數點移錯位置；C 方向錯。',
    r'1 $\mu$m $=10^{-3}$ mm, so $80\ \mu$m $=80\times10^{-3}=0.080$ mm. B and D move the decimal point wrongly; C converts the wrong way.'))

Q.append(mc(2,
    r'以下哪些陳述是正確的？\\(1) 距離和位移的 SI 單位相同。\\(2) 一個標量可以是負數。\\(3) 一個向量的大小可以是負數。',
    r'Which of the following statements is/are correct?\\(1) Distance and displacement have the same SI unit.\\(2) A scalar quantity can be negative.\\(3) The magnitude of a vector can be negative.',
    *sts('12', ['1', '13', '23'], 'C'),
    r'(1) 對：兩者都用 m。(2) 對：例如溫度 $-18\ ^\circ$C。(3) 錯：大小不會是負數；向量的負號只表示方向。',
    r'(1) Correct: both are in m. (2) Correct: e.g. a temperature of $-18\ ^\circ$C. (3) Wrong: a magnitude is never negative; the minus sign of a vector only shows direction.'))

d_sun, c = 1.5e11, 3.0e8
Q.append(mc(2,
    r'太陽與地球相距 $1.5\times10^{11}$ m，光的速率是 $3.0\times10^{8}$ %s。光由太陽到達地球需時多少？' % MS,
    r'The Sun is $1.5\times10^{11}$ m from the Earth and the speed of light is $3.0\times10^{8}$ %s. How long does light take to travel from the Sun to the Earth?' % MS,
    r'$%s$ s' % sci(d_sun / c, 2), [r'$%s$ s' % sci(c / d_sun, 2), r'$%s$ s' % sci(d_sun * c, 2), r'$%s$ s' % sci(d_sun / c * 10, 2)], 'C',
    r'時間 $=\dfrac{\text{距離}}{\text{速率}}=\dfrac{1.5\times10^{11}}{3.0\times10^{8}}=5.0\times10^{2}$ s。A 倒轉相除；B 相乘；D 指數相減時出錯。',
    r'Time $=\dfrac{\text{distance}}{\text{speed}}=\dfrac{1.5\times10^{11}}{3.0\times10^{8}}=5.0\times10^{2}$ s. A divides the wrong way; B multiplies; D subtracts the powers wrongly.'))
Q[-1]['opts'] = [r'$%s$ s' % sci(c / d_sun, 2), r'$%s$ s' % sci(d_sun * c, 2), r'$%s$ s' % sci(d_sun / c, 2), r'$%s$ s' % sci(d_sun / c * 10, 2)]
CHECK[-1] = (Q[-1]['opts'], r'$%s$ s' % sci(d_sun / c, 2), 'C')

Q.append(mc(2,
    r'以下哪一條式子兩邊的單位一致？',
    r'For which of the following equations are the units on both sides consistent?',
    ('距離 $=$ 速率 $\\times$ 時間', 'distance $=$ speed $\\times$ time'),
    [('距離 $=$ 速率 ÷ 時間', 'distance $=$ speed ÷ time'),
     ('時間 $=$ 速率 $\\times$ 距離', 'time $=$ speed $\\times$ distance'),
     ('速率 $=$ 距離 $\\times$ 時間', 'speed $=$ distance $\\times$ time')],
    'B',
    r'速率 $\times$ 時間：(m s$^{-1}$)(s) $=$ m，與距離單位一致。A 得 m s$^{-2}$；C 得 m$^{2}$ s$^{-1}$；D 得 m s。',
    r'Speed $\times$ time: (m s$^{-1}$)(s) $=$ m, matching the unit of distance. A gives m s$^{-2}$; C gives m$^{2}$ s$^{-1}$; D gives m s.'))
Q[-1]['why_zh'] = r'速率 $\times$ 時間：(m s$^{-1}$)(s) $=$ m，與距離單位一致。A 得 m s$^{-2}$；C 得 m$^{2}$ s$^{-1}$（不是 s）；D 得 m s（不是 m s$^{-1}$）。'
Q[-1]['why_en'] = r'Speed $\times$ time: (m s$^{-1}$)(s) $=$ m, matching the unit of distance. A gives m s$^{-2}$; C gives m$^{2}$ s$^{-1}$ (not s); D gives m s (not m s$^{-1}$).'

dd_, tt = 6.0e3, 20e-6
v = dd_ / tt
Q.append(mc(3,
    r'一個訊號在 20 $\mu$s 內沿光纖傳送了 6.0 km。訊號的平均速率是多少？',
    r'A signal travels 6.0 km along an optical fibre in 20 $\mu$s. What is the average speed of the signal?',
    r'$%s$ %s' % (sci(v, 2), MS), [r'$%s$ %s' % (sci(6.0 / tt, 2), MS), r'$%s$ %s' % (sci(6.0 / 20e-3, 2), MS), r'$%s$ %s' % (sci(6.0e3 / 20e-9, 2), MS)], 'A',
    r'$v=\dfrac{6.0\times10^{3}}{20\times10^{-6}}=%s$ %s。B 忘了把 km 化成 m；C 既忘了化 km，又把 $\mu$ 當 m（$10^{-3}$）；D 把 $\mu$ 當 n（$10^{-9}$）。' % (sci(v, 2), MS),
    r'$v=\dfrac{6.0\times10^{3}}{20\times10^{-6}}=%s$ %s. B forgets to change km to m; C forgets km and also treats $\mu$ as m ($10^{-3}$); D treats $\mu$ as n ($10^{-9}$).' % (sci(v, 2), MS)))

Q.append(mc(3,
    r'一個人先後拿起質量 5 kg 和 3 kg 的兩袋米；另一個人在直路上先後走了 5 m 和 3 m。以下哪些陳述必定正確？\\(1) 兩袋米的總質量是 8 kg。\\(2) 走路的人的位移大小是 8 m。\\(3) 走路的人走過的距離是 8 m。',
    r'A person picks up two bags of rice of masses 5 kg and 3 kg. Another person walks 5 m and then 3 m along a straight road. Which of the following statements must be correct?\\(1) The total mass of the two bags is 8 kg.\\(2) The magnitude of the walker’s displacement is 8 m.\\(3) The distance walked is 8 m.',
    *sts('13', ['1', '12', '123'], 'D'),
    r'(1) 對：質量是標量，直接相加。(2) 錯：位移是向量，兩段方向相反時只有 2 m。(3) 對：距離是標量，$5+3=8$ m。',
    r'(1) Correct: mass is a scalar and adds directly. (2) Wrong: displacement is a vector; if the two parts are in opposite directions it is only 2 m. (3) Correct: distance is a scalar, $5+3=8$ m.'))
Q[-1]['opts_zh'] = [st('1')[0], st('12')[0], st('123')[0], st('13')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('12')[1], st('123')[1], st('13')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('13')[0], 'D')
CHECK[-1] = (Q[-1]['opts_en'], st('13')[1], 'D')

rho = 13.6
Q.append(mc(3,
    r'水銀的密度是 13.6 g cm$^{-3}$。以 kg m$^{-3}$ 為單位，水銀的密度是',
    r'The density of mercury is 13.6 g cm$^{-3}$. In kg m$^{-3}$, the density of mercury is',
    r'$1.36\times10^{4}$ kg m$^{-3}$', [r'$1.36\times10^{1}$ kg m$^{-3}$', r'$1.36\times10^{-2}$ kg m$^{-3}$', r'$1.36\times10^{7}$ kg m$^{-3}$'], 'B',
    r'$1$ g cm$^{-3}=\dfrac{10^{-3}\text{ kg}}{10^{-6}\text{ m}^{3}}=10^{3}$ kg m$^{-3}$；$13.6\times10^{3}=1.36\times10^{4}$ kg m$^{-3}$。A 沒有轉換；C 只轉換了質量；D 只轉換了體積。',
    r'$1$ g cm$^{-3}=\dfrac{10^{-3}\text{ kg}}{10^{-6}\text{ m}^{3}}=10^{3}$ kg m$^{-3}$; $13.6\times10^{3}=1.36\times10^{4}$ kg m$^{-3}$. A does not convert; C converts only the mass; D converts only the volume.'))
Q[-1]['opts'] = [r'$1.36\times10^{1}$ kg m$^{-3}$', r'$1.36\times10^{4}$ kg m$^{-3}$', r'$1.36\times10^{-2}$ kg m$^{-3}$', r'$1.36\times10^{7}$ kg m$^{-3}$']
CHECK[-1] = (Q[-1]['opts'], r'$1.36\times10^{4}$ kg m$^{-3}$', 'B')

# =====================================================================
# 標量與向量 SQ（10 題）
# =====================================================================
Q.append(sq(1,
    r'下表列出六個物理量。',
    r'The table lists six physical quantities.',
    [P(3, 2, r'把每個物理量分類為標量或向量。', r'Classify each quantity as a scalar or a vector.',
       r'標量：距離、時間、溫度、質量 \quad 1A+1A\\向量：位移、速度 \quad 1A', r'Scalars: distance, time, temperature, mass \quad 1A+1A\\Vectors: displacement, velocity \quad 1A', '1A+1A+1A（全對 3 分，錯一個扣 1 分）'),
     P(1, 2, r'寫出標量與向量的分別。', r'State the difference between a scalar and a vector.',
       r'標量只有大小；向量有大小及方向。 \quad 1', r'A scalar has magnitude only; a vector has both magnitude and direction. \quad 1', '1')],
    **tfigs([('物理量', ['標量／向量'])] + [(x, ['']) for x in ['距離', '位移', '時間', '速度', '溫度', '質量']],
            [('quantity', ['scalar / vector'])] + [(x, ['']) for x in ['distance', 'displacement', 'time', 'velocity', 'temperature', 'mass']], cw=3.0, hw=2.6, rh=0.55)))

Q.append(sq(2,
    r'把下表中的量轉換為表中所示的 SI 單位，答案以科學記數法表示。',
    r'Convert the quantities in the table into the SI units shown. Give the answers in scientific notation.',
    [P(2, 2, r'(i) 3.5 mm \quad (ii) 820 g', r'(i) 3.5 mm \quad (ii) 820 g',
       r'(i) $3.5\times10^{-3}$ m \quad 1A\\(ii) $8.2\times10^{-1}$ kg \quad 1A', r'(i) $3.5\times10^{-3}$ m \quad 1A\\(ii) $8.2\times10^{-1}$ kg \quad 1A', '1A+1A'),
     P(1, 1, r'2.4 min', r'2.4 min',
       r'$2.4\times60=1.44\times10^{2}$ s \quad 1A', r'$2.4\times60=1.44\times10^{2}$ s \quad 1A', '1A'),
     P(2, 2, r'45 cm$^{2}$', r'45 cm$^{2}$',
       r'$45\times(10^{-2})^{2}$ \quad 1M\\$=4.5\times10^{-3}$ m$^{2}$ \quad 1A', r'$45\times(10^{-2})^{2}$ \quad 1M\\$=4.5\times10^{-3}$ m$^{2}$ \quad 1A', '1M+1A')],
    **tfigs([('量', ['3.5 mm', '820 g', '2.4 min', '45 cm$^{2}$']), ('SI 單位', ['m', 'kg', 's', 'm$^{2}$'])],
            [('quantity', ['3.5 mm', '820 g', '2.4 min', '45 cm$^{2}$']), ('SI unit', ['m', 'kg', 's', 'm$^{2}$'])], cw=1.6, hw=2.4)))

Q.append(sq(2,
    r'國際單位制（SI）有七個基本單位，其他單位都由基本單位組成。',
    r'The SI has seven base units; all other units are made up of base units.',
    [P(2, 2, r'寫出長度、質量和時間的 SI 基本單位（名稱及符號）。', r'Write down the SI base units (names and symbols) of length, mass and time.',
       r'米 m、千克 kg、秒 s（全對 2 分，對兩個 1 分） \quad 2', r'metre m, kilogram kg, second s (all correct 2 marks; two correct 1 mark) \quad 2', '2'),
     P(1, 1, r'以基本單位寫出速率的單位。', r'Write down the unit of speed in base units.',
       r'm s$^{-1}$ \quad 1A', r'm s$^{-1}$ \quad 1A', '1A'),
     P(2, 2, r'一個長方體木塊的質量為 0.30 kg，體積為 $4.0\times10^{-4}$ m$^{3}$。求木塊的密度，並寫出單位。', r'A rectangular wooden block has a mass of 0.30 kg and a volume of $4.0\times10^{-4}$ m$^{3}$. Find its density, with unit.',
       r'$\dfrac{0.30}{4.0\times10^{-4}}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % g(0.30 / 4.0e-4), r'$\dfrac{0.30}{4.0\times10^{-4}}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % g(0.30 / 4.0e-4), '1M+1A')]))

n_sh, th = 500, 5.0
t1 = th / 100 / n_sh
Q.append(sq(2,
    r'一疊 500 張相同的影印紙厚 5.0 cm。',
    r'A stack of 500 identical sheets of photocopy paper is 5.0 cm thick.',
    [P(2, 2, r'求一張紙的厚度，以 m 為單位，用科學記數法表示。', r'Find the thickness of one sheet in metres, in scientific notation.',
       r'$\dfrac{5.0\times10^{-2}}{500}$ \quad 1M\\$=%s$ m \quad 1A' % sci(t1, 2), r'$\dfrac{5.0\times10^{-2}}{500}$ \quad 1M\\$=%s$ m \quad 1A' % sci(t1, 2), '1M+1A'),
     P(1, 1, r'把 (a) 的答案以 $\mu$m 表示。', r'Express the answer to (a) in $\mu$m.',
       r'$%s\ \mu$m \quad 1A' % g(t1 * 1e6), r'$%s\ \mu$m \quad 1A' % g(t1 * 1e6), '1A'),
     P(1, 2, r'解釋為何量度一疊紙的厚度，比直接量度一張紙的厚度好。', r'Explain why measuring the thickness of a stack is better than measuring one sheet directly.',
       r'一張紙太薄，比直尺的最小刻度（1 mm）還小，無法準確量度；量一疊再除以張數可減少百分誤差。 \quad 1', r'One sheet is thinner than the smallest division of a rule (1 mm) and cannot be measured accurately; measuring a stack and dividing reduces the percentage error. \quad 1', '1')]))

Q.append(sq(3,
    r'小明說：「標量可以直接相加，向量也一樣。」為測試這句說話，他在一條東西向的直路上先向東走 70 m，再向西走 25 m，用了 90 s。圖中 S 為起點。',
    r'Ming says, "Scalars can simply be added, and so can vectors." To test this, he walks 70 m east and then 25 m west along a straight road, taking 90 s. In the figure, S is the starting point.',
    [P(1, 1, r'求他走過的距離。', r'Find the distance he walks.',
       r'$70+25=95$ m \quad 1A', r'$70+25=95$ m \quad 1A', '1A'),
     P(2, 2, r'求他的位移。', r'Find his displacement.',
       r'$(+70)+(-25)$（取向東為正） \quad 1M\\$=+45$ m，即向東 45 m \quad 1A', r'$(+70)+(-25)$ (east positive) \quad 1M\\$=+45$ m, i.e. 45 m east \quad 1A', '1M+1A'),
     P(2, 2, r'以 (a) 及 (b) 的結果，評論小明的說法。', r'Using the results of (a) and (b), comment on Ming’s statement.',
       r'距離（標量）可以直接相加：$70+25=95$ m \quad 1\\位移（向量）相加時要考慮方向，$70+25\ne45$，所以小明的說法不正確 \quad 1', r'Distances (scalars) add directly: $70+25=95$ m \quad 1\\Displacements (vectors) must be added with their directions: $70+25\ne45$, so Ming is wrong \quad 1', '1+1'),
     P(1, 1, r'他的時間 90 s 是標量還是向量？', r'Is his time of 90 s a scalar or a vector?',
       r'標量 \quad 1A', r'Scalar \quad 1A', '1A')],
    **figs(numline, 0, 80, 10, 0.12, pts={'S': 0}, pos=('東 (+)', 'east (+)'), path=[0, 70, 45])))

dem = 3.84e8
Q.append(sq(2,
    r'地球與月球的平均距離約為 $3.84\times10^{8}$ m。',
    r'The average distance between the Earth and the Moon is about $3.84\times10^{8}$ m.',
    [P(1, 1, r'以 km 表示這距離。', r'Express this distance in km.',
       r'$3.84\times10^{5}$ km \quad 1A', r'$3.84\times10^{5}$ km \quad 1A', '1A'),
     P(1, 1, r'以 Mm（兆米）表示這距離。', r'Express this distance in Mm (megametres).',
       r'$384$ Mm \quad 1A', r'$384$ Mm \quad 1A', '1A'),
     P(2, 2, r'無線電波以 $3.0\times10^{8}$ %s 傳播。求無線電訊號由地球傳到月球再傳回地球所需的時間。' % MS, r'Radio waves travel at $3.0\times10^{8}$ %s. Find the time for a radio signal to travel from the Earth to the Moon and back.' % MS,
       r'$\dfrac{2\times3.84\times10^{8}}{3.0\times10^{8}}$ \quad 1M\\$=%s$ s \quad 1A' % sf(2 * dem / 3e8, 3), r'$\dfrac{2\times3.84\times10^{8}}{3.0\times10^{8}}$ \quad 1M\\$=%s$ s \quad 1A' % sf(2 * dem / 3e8, 3), '1M+1A')]))

Q.append(sq(3,
    r'檢查式子兩邊的單位是否一致，可以幫助找出錯誤。',
    r'Checking whether the units on both sides of an equation agree can help to find mistakes.',
    [P(2, 2, r'用單位證明「距離 $=$ 速率 $\times$ 時間」兩邊單位一致。', r'Use units to show that "distance $=$ speed $\times$ time" is consistent.',
       r'右邊：(m s$^{-1}$)(s) \quad 1M\\$=$ m，與左邊距離的單位相同 \quad 1A', r'Right side: (m s$^{-1}$)(s) \quad 1M\\$=$ m, the same as the unit of distance on the left \quad 1A', '1M+1A'),
     P(2, 2, r'一名學生寫出一個邊長 $a$ 的正立方體的體積為 $V=6a^{2}$。用單位說明這式子必定錯誤。', r'A student writes the volume of a cube of side $a$ as $V=6a^{2}$. Use units to show that this must be wrong.',
       r'右邊單位是 m$^{2}$ \quad 1\\體積單位是 m$^{3}$，兩邊不一致 \quad 1', r'The right side has unit m$^{2}$ \quad 1\\Volume has unit m$^{3}$, so the two sides do not agree \quad 1', '1+1'),
     P(1, 2, r'單位一致的式子是否必定正確？舉例說明。', r'Is an equation with consistent units necessarily correct? Give an example.',
       r'不一定，例如 $V=6a^{3}$ 單位一致但數值錯誤（應為 $V=a^{3}$）。 \quad 1', r'Not necessarily, e.g. $V=6a^{3}$ has consistent units but is wrong (it should be $V=a^{3}$). \quad 1', '1')]))

Q.append(sq(2,
    r'一部汽車的速率計顯示 60 km h$^{-1}$，同時車上的衞星導航顯示汽車正向北行駛。',
    r'The speedometer of a car reads 60 km h$^{-1}$ and, at the same time, its satellite navigator shows that the car is heading north.',
    [P(1, 1, r'速率計顯示的是標量還是向量？', r'Does the speedometer show a scalar or a vector?',
       r'標量（速率） \quad 1A', r'A scalar (speed) \quad 1A', '1A'),
     P(1, 1, r'完整寫出汽車在這一刻的速度。', r'Write down the velocity of the car at this moment in full.',
       r'60 km h$^{-1}$ 向北 \quad 1A', r'60 km h$^{-1}$ north \quad 1A', '1A'),
     P(2, 2, r'汽車在路口轉彎後以同一速率向東行駛。它的速度有沒有改變？解釋。', r'After turning at a junction, the car travels east at the same speed. Has its velocity changed? Explain.',
       r'有改變 \quad 1\\速度是向量，方向由向北變為向東，即使大小不變，速度也改變了 \quad 1', r'Yes \quad 1\\Velocity is a vector; its direction changed from north to east, so the velocity changed even though its magnitude did not \quad 1', '1+1')]))

Q.append(sq(1,
    r'下表列出一些 SI 詞頭。',
    r'The table lists some SI prefixes.',
    [P(2, 2, r'寫出表中每個詞頭的符號。', r'Write down the symbol of each prefix in the table.',
       r'k、M、m、$\mu$、n（全對 2 分，錯一個扣 1 分） \quad 2', r'k, M, m, $\mu$, n (all correct 2 marks; one mistake 1 mark) \quad 2', '2'),
     P(2, 2, r'寫出表中每個詞頭所代表的 10 的冪。', r'Write down the power of ten that each prefix represents.',
       r'$10^{3}$、$10^{6}$、$10^{-3}$、$10^{-6}$、$10^{-9}$（全對 2 分，錯一個扣 1 分） \quad 2', r'$10^{3}$, $10^{6}$, $10^{-3}$, $10^{-6}$, $10^{-9}$ (all correct 2 marks; one mistake 1 mark) \quad 2', '2')],
    **tfigs([('詞頭', ['千', '兆', '毫', '微', '納']), ('符號', ['', '', '', '', '']), ('10 的冪', ['', '', '', '', ''])],
            [('prefix', ['kilo', 'mega', 'milli', 'micro', 'nano']), ('symbol', ['', '', '', '', '']), ('power of ten', ['', '', '', '', ''])], cw=1.3, hw=2.4)))

dcell = 7.5e-6
ncell = 1.0e-2 / dcell
side = 2.0e-3
Q.append(sq(3,
    r'人類紅血球的直徑約為 7.5 $\mu$m。',
    r'The diameter of a human red blood cell is about 7.5 $\mu$m.',
    [P(2, 2, r'以 m 表示紅血球的直徑，用科學記數法。', r'Express the diameter of a red blood cell in m, in scientific notation.',
       r'$7.5\times10^{-6}$ m \quad 1M+1A', r'$7.5\times10^{-6}$ m \quad 1M+1A', '1M+1A'),
     P(2, 2, r'若把紅血球排成一直線，需要多少個紅血球才可排成 1.0 cm 長？', r'How many red blood cells placed in a line would make a length of 1.0 cm?',
       r'$\dfrac{1.0\times10^{-2}}{7.5\times10^{-6}}$ \quad 1M\\$\approx%s$ 個 \quad 1A' % sci(ncell, 3), r'$\dfrac{1.0\times10^{-2}}{7.5\times10^{-6}}$ \quad 1M\\$\approx%s$ \quad 1A' % sci(ncell, 3), '1M+1A'),
     P(2, 2, r'一粒正立方體形的鹽粒邊長 2.0 mm。求它的體積，以 m$^{3}$ 為單位。', r'A cubic grain of salt has sides of 2.0 mm. Find its volume in m$^{3}$.',
       r'$(2.0\times10^{-3})^{3}$ \quad 1M\\$=%s$ m$^{3}$ \quad 1A' % sci(side ** 3, 2), r'$(2.0\times10^{-3})^{3}$ \quad 1M\\$=%s$ m$^{3}$ \quad 1A' % sci(side ** 3, 2), '1M+1A')]))

# =====================================================================
# 標量與向量 S（7 題）
# =====================================================================
Q.append(s(1, 2, 2,
    r'把 0.0072 km 轉換為 mm，答案用科學記數法表示。',
    r'Convert 0.0072 km into mm. Give the answer in scientific notation.',
    r'$0.0072\times10^{3}=7.2$ m \quad 1M\\$=7.2\times10^{3}$ mm \quad 1A',
    r'$0.0072\times10^{3}=7.2$ m \quad 1M\\$=7.2\times10^{3}$ mm \quad 1A'))

Q.append(s(1, 2, 2,
    r'一個電子訊號用了 5.6 ns 通過一段電線。以 s 為單位寫出這段時間（用科學記數法），並寫出它是標量還是向量。',
    r'An electronic signal takes 5.6 ns to pass along a wire. Write this time in seconds (in scientific notation) and state whether it is a scalar or a vector.',
    r'$5.6\times10^{-9}$ s \quad 1A\\標量 \quad 1A',
    r'$5.6\times10^{-9}$ s \quad 1A\\Scalar \quad 1A'))

Q.append(s(2, 2, 2,
    r'一張書桌桌面的面積是 1.5 m$^{2}$。以 cm$^{2}$ 表示這面積。',
    r'The top of a desk has an area of 1.5 m$^{2}$. Express this area in cm$^{2}$.',
    r'1 m$^{2}=(10^{2})^{2}$ cm$^{2}=10^{4}$ cm$^{2}$ \quad 1M\\$1.5$ m$^{2}=1.5\times10^{4}$ cm$^{2}$ \quad 1A',
    r'1 m$^{2}=(10^{2})^{2}$ cm$^{2}=10^{4}$ cm$^{2}$ \quad 1M\\$1.5$ m$^{2}=1.5\times10^{4}$ cm$^{2}$ \quad 1A'))

Q.append(s(2, 2, 2,
    r'已知 1 L $=1000$ cm$^{3}$。一個水樽的容量是 2.5 L。以 m$^{3}$ 表示這容量。',
    r'Given that 1 L $=1000$ cm$^{3}$. A bottle has a capacity of 2.5 L. Express this capacity in m$^{3}$.',
    r'$2.5$ L $=2500$ cm$^{3}=2500\times10^{-6}$ m$^{3}$ \quad 1M\\$=2.5\times10^{-3}$ m$^{3}$ \quad 1A',
    r'$2.5$ L $=2500$ cm$^{3}=2500\times10^{-6}$ m$^{3}$ \quad 1M\\$=2.5\times10^{-3}$ m$^{3}$ \quad 1A'))

Q.append(s(2, 2, 2,
    r'水的密度是 1000 kg m$^{-3}$。求 $2.0\times10^{-4}$ m$^{3}$ 水的質量。',
    r'The density of water is 1000 kg m$^{-3}$. Find the mass of $2.0\times10^{-4}$ m$^{3}$ of water.',
    r'質量 $=$ 密度 $\times$ 體積 $=1000\times2.0\times10^{-4}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(1000 * 2.0e-4, 2),
    r'Mass $=$ density $\times$ volume $=1000\times2.0\times10^{-4}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(1000 * 2.0e-4, 2)))

vv = 9.0e-2 / 1.5e-9
Q.append(s(2, 2, 2,
    r'一個電訊號在 1.5 ns 內沿一條電路板線路移動了 9.0 cm。求訊號的平均速率，以 %s 為單位。' % MS,
    r'An electrical signal travels 9.0 cm along a track on a circuit board in 1.5 ns. Find the average speed of the signal in %s.' % MS,
    r'$\dfrac{9.0\times10^{-2}}{1.5\times10^{-9}}$ \quad 1M\\$=%s$ %s \quad 1A' % (sci(vv, 2), MS),
    r'$\dfrac{9.0\times10^{-2}}{1.5\times10^{-9}}$ \quad 1M\\$=%s$ %s \quad 1A' % (sci(vv, 2), MS)))

hg = 0.35e-3 / 86400
Q.append(s(3, 3, 3,
    r'頭髮每天約長 0.35 mm。以 %s 為單位求頭髮生長的平均速率，答案用科學記數法表示（1 天 $=24$ 小時）。' % MS,
    r'Hair grows about 0.35 mm per day. Find the average rate of growth of hair in %s, in scientific notation (1 day $=24$ hours).' % MS,
    r'0.35 mm $=3.5\times10^{-4}$ m；1 天 $=24\times3600=86\,400$ s \quad 1M\\速率 $=\dfrac{3.5\times10^{-4}}{86\,400}$ \quad 1M\\$=%s$ %s \quad 1A' % (sci(hg, 3), MS),
    r'0.35 mm $=3.5\times10^{-4}$ m; 1 day $=24\times3600=86\,400$ s \quad 1M\\Rate $=\dfrac{3.5\times10^{-4}}{86\,400}$ \quad 1M\\$=%s$ %s \quad 1A' % (sci(hg, 3), MS)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('dist', 'MC'): 33, ('dist', 'SQ'): 20, ('dist', 'S'): 13,
                           ('scalar', 'MC'): 17, ('scalar', 'SQ'): 10, ('scalar', 'S'): 7}), cnt
    dif = Counter(q['diff'] for q in Q)
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert 25 <= dif[1] <= 35 and 45 <= dif[2] <= 55 and 15 <= dif[3] <= 25, dif
    assert all(10 <= ans[k] <= 15 for k in 'ABCD'), ans
    return dif, ans


_R = _selfcheck()
if __name__ == '__main__':
    print(len(Q), _R)
