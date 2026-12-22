# B1 新題（批次 B1-b6）：距離與位移、二維位移與速度、速率與速度（生活情境：跑道、行山、航班）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math

TOPICS = {'dist': {'zh': '距離與位移', 'en': 'Distance and displacement'},
          'vec2d': {'zh': '二維位移與速度', 'en': 'Displacement in two dimensions'},
          'speed': {'zh': '速率與速度', 'en': 'Speed and velocity'}}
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


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


MS = r'm s$^{-1}$'
KH = r'km h$^{-1}$'
MSm = r'\text{ m s}^{-1}'
KHm = r'\text{ km h}^{-1}'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'


def arrow_mid(x1, y1, x2, y2, opt='thick'):
    """直線，箭咀在中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.3) (%.3f,%.3f) -- ++(0,0.3);' % (x1, y - 0.15, x2, y - 0.15))


def road(pts, dims=(), trips=(), north=None, east=None, width=None):
    """直路：pts=[(x, 標籤)]；dims=[(x1,x2,文字)] 畫在路下；trips=[(x1,x2,層,文字)] 在路上方畫行程箭咀（箭咀在中間）。
    east=文字 → 右邊加「東」方向箭咀。"""
    xs = [p[0] for p in pts]
    x0, x1 = min(xs) - 0.6, max(xs) + 0.6
    b = PIC + r'\draw[line width=1pt] (%.2f,0) -- (%.2f,0);' % (x0, x1)
    for x, lab in pts:
        b += r'\fill (%.3f,0) circle (1.8pt); \node[above,inner sep=3pt] at (%.3f,0.02) {%s};' % (x, x, lab)
    for x1_, x2_, lab in dims:
        b += dimh(x1_, x2_, -0.55, lab)
    for a1, a2, lev, lab in trips:
        y = 0.75 + 0.55 * lev
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (a1, y - 0.12, a1, y + 0.12)
        b += arrow_mid(a1, y, a2, y, 'semithick')
        if lab:
            b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % ((a1 + a2) / 2, y, lab)
    if east:
        b += r'\draw[%s] (%.2f,-1.35) -- ++(0.8,0) node[right] {%s};' % (AR, x1 - 0.9, east)
    return b + END


def grid(nx, ny, path, labels, unit, s=0.7):
    """正方形方格，path=[(i,j)...] 粗線箭咀在每段中間；labels={(i,j):(文字,方位)}；unit 文字放下方。右上角畫 N 箭咀。"""
    b = PIC + r'\draw[gray!55,step=%.2f] (0,0) grid (%.2f,%.2f);' % (s, nx * s, ny * s)
    for (i1, j1), (i2, j2) in zip(path[:-1], path[1:]):
        b += arrow_mid(i1 * s, j1 * s, i2 * s, j2 * s, 'very thick')
    for (i, j), (lab, pos) in labels.items():
        b += r'\fill (%.3f,%.3f) circle (1.9pt); \node[%s,inner sep=2.5pt,fill=white] at (%.3f,%.3f) {%s};' % (i * s, j * s, pos, i * s, j * s, lab)
    b += r'\draw[%s,thick] (%.2f,%.2f) -- ++(0,0.8) node[above] {N};' % (AR, nx * s + 0.55, ny * s - 0.9)
    if unit:
        b += r'\node[below,font=\footnotesize] at (%.2f,-0.12) {%s};' % (nx * s / 2, unit)
    return b + END


def track(r, a0, a1, lab0, lab1=None, rlab=None, ccw=True, extra=None):
    """圓形跑道（俯視），由角度 a0 走到 a1（度），弧上畫箭咀。rlab 標半徑。"""
    R = 1.6
    b = PIC + r'\draw[line width=0.9pt] (0,0) circle (%.2f); \fill (0,0) circle (1.3pt); \node[below left,inner sep=1pt] at (0,0) {O};' % R
    b += r'\draw[very thick] ([shift=(%d:%.2f)]0,0) arc (%d:%d:%.2f);' % (a0, R + 0.25, a0, a1, R + 0.25)
    am = (a0 + a1) / 2
    d = 1 if a1 > a0 else -1
    b += r'\draw[very thick,%s] ([shift=(%.1f:%.2f)]0,0) arc (%.1f:%.1f:%.2f);' % (AR, am - 4 * d, R + 0.25, am - 4 * d, am + 2 * d, R + 0.25)
    def pt(a, lab):
        x, y = R * math.cos(math.radians(a)), R * math.sin(math.radians(a))
        lx, ly = (R - 0.4) * math.cos(math.radians(a)), (R - 0.4) * math.sin(math.radians(a))
        return r'\fill (%.3f,%.3f) circle (1.9pt); \node at (%.3f,%.3f) {%s};' % (x, y, lx, ly, lab)
    b += pt(a0, lab0)
    if lab1:
        b += pt(a1, lab1)
    if rlab:
        b += r'\draw[dashed] (0,0) -- (%.3f,%.3f) node[midway,above,sloped,inner sep=1pt,font=\footnotesize] {%s};' % (R * math.cos(math.radians(rlab[1])), R * math.sin(math.radians(rlab[1])), rlab[0])
    if extra:
        b += extra
    return b + END



def poly(path, labels, sides, outline=None, north=True):
    """路線圖：path=[(x,y)] 粗線（箭咀在每段中間）；labels={(x,y):(文字,方位)}；sides=[(x,y,文字,方位)]；outline=[(x,y)] 虛線外框。"""
    b = PIC
    if outline:
        b += r'\draw[gray,dashed] ' + ' -- '.join('(%.3f,%.3f)' % p for p in outline) + ' -- cycle;'
    for (x1, y1), (x2, y2) in zip(path[:-1], path[1:]):
        b += arrow_mid(x1, y1, x2, y2, 'very thick')
    for (x, y), (lab, pos) in labels.items():
        b += r'\fill (%.3f,%.3f) circle (1.9pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)
    for x, y, lab, pos in sides:
        b += r'\node[%s,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    if north:
        xs = [p[0] for p in (outline or path)]; ys = [p[1] for p in (outline or path)]
        b += r'\draw[%s,thick] (%.2f,%.2f) -- ++(0,0.8) node[above] {N};' % (AR, max(xs) + 0.8, max(ys) - 0.8)
    return b + END



def tab(rows, colfmt=None):
    n = len(rows[0])
    cf = colfmt or '|' + 'c|' * n
    body = r' \\ \hline '.join(' & '.join(r) for r in rows)
    return r'\begin{tabular}{%s}\hline %s \\ \hline\end{tabular}' % (cf, body)


def tabs(rz, re_):
    return {'fig_zh': tab(rz), 'fig_en': tab(re_)}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- helper ----------------
CHECK = []


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def u(v, unit):
    return '%s %s' % (v, unit)


def pair(a, b, unit):
    """平均速率、平均速度 選項 (中, 英)。"""
    return ('%s %s，%s %s' % (a, unit, b, unit), '%s %s, %s %s' % (a, unit, b, unit))



# ---------------- 本批次 helper ----------------
CHECK = []
import random as _rnd
_L = list('A' * 13 + 'B' * 12 + 'C' * 13 + 'D' * 12)
_rnd.Random(66).shuffle(_L)
_LI = [0]


def peek():
    return _L[_LI[0]]


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    """答案字母自動分配（平均分佈）。why 以數值/描述指出錯誤選項，不寫字母。"""
    letter = _L[_LI[0]]; _LI[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        opts = [o if isinstance(o, tuple) else (o, o) for o in opts]
        d['opts_zh'] = [o[0] for o in opts]
        d['opts_en'] = [o[1] for o in opts]
        c = correct if isinstance(correct, tuple) else (correct, correct)
        CHECK.append((d['opts_zh'], c[0], letter))
        CHECK.append((d['opts_en'], c[1], letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    return d


def two(a, b):
    """兩項並列的選項：(中, 英)。a、b 可為 (中, 英) 或字串。"""
    a = a if isinstance(a, tuple) else (a, a)
    b = b if isinstance(b, tuple) else (b, b)
    return ('%s，%s' % (a[0], b[0]), '%s, %s' % (a[1], b[1]))


DIRS = {'N': ('向北', 'north'), 'S': ('向南', 'south'), 'E': ('向東', 'east'), 'W': ('向西', 'west')}


def dv(v, unit, d):
    """帶方向的量：('1.5 km 向北', '1.5 km north')。d 可為 DIRS 的 key 或 (中, 英)。"""
    z, e = DIRS[d] if d in DIRS else d
    return ('%s %s %s' % (v, unit, z), '%s %s %s' % (v, unit, e))


def brg(a, b, ang):
    """方位：brg('N','E',36.9) → ('北偏東 36.9°', 'N36.9°E')。"""
    zn = {'N': '北', 'S': '南', 'E': '東', 'W': '西'}
    return ('%s偏%s %s°' % (zn[a], zn[b], ang), '%s%s°%s' % (a, ang, b))


def mag_dir(v, unit, bz):
    return ('%s %s，%s' % (v, unit, bz[0]), '%s %s, %s' % (v, unit, bz[1]))


def addto(fig, extra):
    return fig.replace(END, extra + END)


def trackpts(pts, arc=None, rlab=None, R=1.6, inside=True, extra=''):
    """圓形跑道（俯視）。pts=[(角度, 標籤)]；arc=(a0, a1) 逆時針畫行程弧（箭咀在中間）；rlab=(文字, 角度)。"""
    b = PIC + r'\draw[line width=0.9pt] (0,0) circle (%.2f); \fill (0,0) circle (1.3pt); \node[below left,inner sep=1pt] at (0,0) {O};' % R
    if arc:
        a0, a1 = arc
        b += r'\draw[very thick] ([shift=(%d:%.2f)]0,0) arc (%d:%d:%.2f);' % (a0, R + 0.25, a0, a1, R + 0.25)
        am = (a0 + a1) / 2
        b += r'\draw[very thick,%s] ([shift=(%.1f:%.2f)]0,0) arc (%.1f:%.1f:%.2f);' % (AR, am - 4, R + 0.25, am - 4, am + 2, R + 0.25)
    for a, lab in pts:
        x, y = R * math.cos(math.radians(a)), R * math.sin(math.radians(a))
        rr = R - 0.38 if inside else R + 0.62
        lx, ly = rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a))
        b += r'\fill (%.3f,%.3f) circle (1.9pt); \node at (%.3f,%.3f) {%s};' % (x, y, lx, ly, lab)
    if rlab:
        b += r'\draw[dashed] (0,0) -- (%.3f,%.3f) node[midway,above,sloped,inner sep=1pt,font=\footnotesize] {%s};' % (
            R * math.cos(math.radians(rlab[1])), R * math.sin(math.radians(rlab[1])), rlab[0])
    return b + extra + END


def stdtrack(L):
    """400 m 標準跑道（俯視，不按比例的近似）：兩段 100 m 直道、兩段 100 m 半圓彎道。P 為彎道起點。"""
    t = {'zh': ('直道 100 m', '彎道 100 m', '跑步方向'), 'en': ('straight 100 m', 'bend 100 m', 'direction of running')}[L]
    w, r = 3.0, 0.955
    b = PIC + r'\draw[line width=1pt] (0,0) -- (%.3f,0) arc (-90:90:%.3f) -- (0,%.3f) arc (90:270:%.3f);' % (w, r, 2 * r, r)
    b += r'\fill (%.3f,0) circle (1.9pt) node[below right,inner sep=2pt] {P};' % w
    b += r'\fill (%.3f,%.3f) circle (1.9pt) node[above right,inner sep=2pt] {Q};' % (w, 2 * r)
    b += r'\fill (0,%.3f) circle (1.9pt) node[above left,inner sep=2pt] {R};' % (2 * r)
    b += r'\fill (0,0) circle (1.9pt) node[below left,inner sep=2pt] {S};'
    b += r'\node[below,font=\footnotesize] at (%.3f,-0.05) {%s};' % (w / 2, t[0])
    b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (w + r + 0.05, r, t[1])
    b += r'\draw[%s,thick] ([shift=(-30:%.3f)]%.3f,%.3f) arc (-30:20:%.3f);' % (AR, r - 0.3, w, r, r - 0.3)
    b += r'\node[left,font=\footnotesize] at (%.3f,%.3f) {%s};' % (w + r - 0.4, r, t[2])
    return b + END


def grid2(nx, ny, routes, labels, unit, s=0.6, north=True):
    """正方形方格；routes=[(點列, 線型, 標籤或 None)]，每段箭咀在中間。"""
    b = PIC + r'\draw[gray!55,step=%.2f] (0,0) grid (%.2f,%.2f);' % (s, nx * s, ny * s)
    for pts, sty, lab in routes:
        for (i1, j1), (i2, j2) in zip(pts[:-1], pts[1:]):
            b += arrow_mid(i1 * s, j1 * s, i2 * s, j2 * s, sty)
        if lab:
            (i, j), pos, txt = lab
            b += r'\node[%s,font=\footnotesize,fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (pos, i * s, j * s, txt)
    for (i, j), (lab, pos) in labels.items():
        b += r'\fill (%.3f,%.3f) circle (1.9pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (i * s, j * s, pos, i * s, j * s, lab)
    if north:
        b += r'\draw[%s,thick] (%.2f,%.2f) -- ++(0,0.8) node[above] {N};' % (AR, nx * s + 0.55, ny * s - 0.9)
    if unit:
        b += r'\node[below,font=\footnotesize] at (%.2f,-0.5) {%s};' % (nx * s / 2, unit)
    return b + END


def vecpanels(letter):
    """四個小圖 A–D：s1 向東、s2 向北，虛線為所示的「合位移 s」。正確圖放在 letter。"""
    def panel(kind):
        b = ''
        if kind == 'ok':      # 頭接尾，s 由 s1 的尾指向 s2 的頭
            b += arrow_mid(0, 0, 1.6, 0) + arrow_mid(1.6, 0, 1.6, 1.2)
            b += r'\draw[dashed,thick,%s] (0,0) -- (1.6,1.2);' % AR
            b += r'\node[below] at (0.8,0) {$s_1$}; \node[right] at (1.6,0.6) {$s_2$}; \node[above left,inner sep=1pt] at (0.8,0.6) {$s$};'
        elif kind == 'rev':   # s 方向倒轉
            b += arrow_mid(0, 0, 1.6, 0) + arrow_mid(1.6, 0, 1.6, 1.2)
            b += r'\draw[dashed,thick,%s] (1.6,1.2) -- (0,0);' % AR
            b += r'\node[below] at (0.8,0) {$s_1$}; \node[right] at (1.6,0.6) {$s_2$}; \node[above left,inner sep=1pt] at (0.8,0.6) {$s$};'
        elif kind == 'tail':  # 尾接尾，s 連兩箭頭
            b += arrow_mid(0, 0, 1.6, 0) + arrow_mid(0, 0, 0, 1.2)
            b += r'\draw[dashed,thick,%s] (0,1.2) -- (1.6,0);' % AR
            b += r'\node[below] at (0.8,0) {$s_1$}; \node[left] at (0,0.6) {$s_2$}; \node[above right,inner sep=1pt] at (0.8,0.6) {$s$};'
        else:                 # 頭接尾但 s2 向南
            b += arrow_mid(0, 1.2, 1.6, 1.2) + arrow_mid(1.6, 1.2, 1.6, 0)
            b += r'\draw[dashed,thick,%s] (0,1.2) -- (1.6,0);' % AR
            b += r'\node[above] at (0.8,1.2) {$s_1$}; \node[right] at (1.6,0.6) {$s_2$}; \node[below left,inner sep=1pt] at (0.8,0.6) {$s$};'
        return b
    kinds = ['rev', 'tail', 'south']
    kinds.insert('ABCD'.index(letter), 'ok')
    b = PIC
    for i, k in enumerate(kinds):
        b += r'\begin{scope}[shift={(%.2f,0)}]' % (i * 3.0) + panel(k) + r'\node[font=\bfseries] at (0.8,-0.75) {%s};' % 'ABCD'[i] + r'\end{scope}'
    return b + END


Q = []

# =====================================================================
# 距離與位移 dist：MC 17
T = 'dist'

# D1 易：行山徑來回
a, b_ = 2.4, 0.9
Q.append(mc(1,
    r'一名行山人士沿一條筆直的南北向山徑，由起點向北走 %s km 到達涼亭，然後向南走 %s km 到達觀景台。她由起點到觀景台走過的距離和位移分別是' % (g(a), g(b_)),
    r'A hiker walks along a straight north-south trail. She walks %s km north from the start to a pavilion and then %s km south to a viewing point. The distance travelled and her displacement from the start to the viewing point are respectively' % (g(a), g(b_)),
    two('%s km' % g(a + b_), dv(g(a - b_), 'km', 'N')),
    [two('%s km' % g(a - b_), dv(g(a + b_), 'km', 'N')),
     two('%s km' % g(a + b_), dv(g(a + b_), 'km', 'N')),
     two('%s km' % g(a + b_), dv(g(a - b_), 'km', 'S'))],
    r'距離 $=%s+%s=%s$ km；位移 $=%s-%s=%s$ km，觀景台仍在起點以北，所以位移向北。把距離和位移倒轉、把位移當作兩段相加，或寫錯方向（向南）都不對。' % (g(a), g(b_), g(a + b_), g(a), g(b_), g(a - b_)),
    r'Distance $=%s+%s=%s$ km; displacement $=%s-%s=%s$ km, and the viewing point is still north of the start, so the displacement is northward. Swapping the two quantities, adding the two legs for displacement, or giving the direction as south are all wrong.' % (g(a), g(b_), g(a + b_), g(a), g(b_), g(a - b_))))

# D2 易：判斷題
Q.append(mc(1,
    r'下列哪些關於距離和位移的敘述是正確的？\par (1) 距離只有大小，沒有方向。\par (2) 物體的位移可以是負值。\par (3) 物體走過的距離可以小於它的位移的大小。',
    r'Which of the following statements about distance and displacement are correct?\par (1) Distance has magnitude only and no direction.\par (2) The displacement of an object can be negative.\par (3) The distance travelled by an object can be smaller than the magnitude of its displacement.',
    st('12'), [st('1'), st('23'), st('123')],
    r'(1) 正確：距離是標量。(2) 正確：選定正方向後，向相反方向的位移是負值。(3) 錯誤：位移是起點到終點的直線，任何路徑的長度都不會短於這條直線，所以距離 $\ge$ 位移的大小。',
    r'(1) Correct: distance is a scalar. (2) Correct: once a positive direction is chosen, a displacement in the opposite direction is negative. (3) Wrong: displacement is the straight line from start to end, and no path is shorter than it, so distance $\ge$ magnitude of displacement.'))

# D3 易：航班來回
dAB = 810
Q.append(mc(1,
    r'一架客機由甲城飛往 %d km 外的乙城，然後沿同一航線飛回甲城。就整段來回航程而言，客機飛過的距離和位移的大小分別是' % dAB,
    r'An airliner flies from city P to city Q, %d km away, and then flies back to P along the same route. For the whole round trip, the distance flown and the magnitude of the displacement of the airliner are respectively' % dAB,
    two('%d km' % (2 * dAB), '0'),
    [two('0', '%d km' % (2 * dAB)), two('%d km' % dAB, '0'), two('%d km' % (2 * dAB), '%d km' % (2 * dAB))],
    r'距離 $=2\times%d=%d$ km；客機回到起點，位移為零。只計單程（%d km）或把來回的位移當作 %d km 都錯。' % (dAB, 2 * dAB, dAB, 2 * dAB),
    r'Distance $=2\times%d=%d$ km; the airliner returns to its starting point, so the displacement is zero. Counting only one way (%d km) or taking the displacement as %d km is wrong.' % (dAB, 2 * dAB, dAB, 2 * dAB)))

# D4 中：25 m 泳池 7 個池長
Lp, n = 25, 7
Q.append(mc(2,
    r'一名泳手在長 %d m 的泳池中，由 X 端出發，在 X 端和 Y 端之間來回游泳，共游了 %d 個池長後停下。她游過的距離和位移的大小分別是' % (Lp, n),
    r'A swimmer in a %d m pool starts at end X and swims to and fro between ends X and Y. She stops after swimming %d lengths. The distance she swam and the magnitude of her displacement are respectively' % (Lp, n),
    two('%d m' % (n * Lp), '%d m' % Lp),
    [two('%d m' % (n * Lp), '0'), two('%d m' % (n * Lp), '%d m' % (n * Lp)), two('%d m' % ((n - 1) * Lp), '%d m' % Lp)],
    r'距離 $=%d\times%d=%d$ m。游奇數個池長後停在 Y 端，位移的大小 $=%d$ m（由 X 指向 Y）。以為回到 X（位移為零）、把位移當作距離，或少計一個池長都錯。' % (n, Lp, n * Lp, Lp),
    r'Distance $=%d\times%d=%d$ m. After an odd number of lengths she is at end Y, so the magnitude of displacement is %d m (from X towards Y). Assuming she is back at X (zero displacement), equating displacement with distance, or missing one length are wrong.' % (n, Lp, n * Lp, Lp)))

# D5 中：海濱長廊里程標
x0, x1, x2 = 200, 1200, 500
Q.append(mc(2,
    r'一條筆直的海濱長廊每隔 100 m 有一個里程標（0 m、100 m、200 m……）。一名緩步跑者由「%d m」標出發，跑到「%d m」標，然後轉身跑到「%d m」標停下。取里程標讀數增加的方向為正。跑者走過的距離和位移分別是' % (x0, x1, x2),
    r'A straight promenade has a distance marker every 100 m (0 m, 100 m, 200 m, ...). A jogger starts at the "%d m" marker, runs to the "%d m" marker, then turns and runs to the "%d m" marker, where he stops. Take the direction of increasing marker reading as positive. The distance travelled and the displacement of the jogger are respectively' % (x0, x1, x2),
    two('%d m' % ((x1 - x0) + (x1 - x2)), '$+%d$ m' % (x2 - x0)),
    [two('%d m' % ((x1 - x0) + (x1 - x2)), '$+%d$ m' % x2), two('%d m' % (x2 - x0), '$+%d$ m' % (x2 - x0)),
     two('%d m' % ((x1 - x0) + (x1 - x2)), '$-%d$ m' % (x2 - x0))],
    r'距離 $=(%d-%d)+(%d-%d)=%d$ m；位移 $=%d-%d=+%d$ m。把終點讀數 %d m 當作位移（忘了起點不是 0）、把位移當距離，或正負號弄錯都不對。' % (x1, x0, x1, x2, (x1 - x0) + (x1 - x2), x2, x0, x2 - x0, x2),
    r'Distance $=(%d-%d)+(%d-%d)=%d$ m; displacement $=%d-%d=+%d$ m. Taking the final reading %d m as the displacement (forgetting the start is not at 0), equating distance with displacement, or using the wrong sign are wrong.' % (x1, x0, x1, x2, (x1 - x0) + (x1 - x2), x2, x0, x2 - x0, x2)))

# D6 中：穿梭跑
Ls, n = 20, 11
Q.append(mc(2,
    r'在體育課的穿梭跑中，線 A 和線 B 相距 %d m。一名學生由線 A 出發，在兩線之間來回跑，跑完 %d 段（每段由一條線跑到另一條線）後停下。他跑過的距離和位移分別是' % (Ls, n),
    r'In a shuttle run in a PE lesson, lines A and B are %d m apart. A student starts at line A and runs to and fro between the lines. He stops after completing %d runs (each run is from one line to the other). The distance he ran and his displacement are respectively' % (Ls, n),
    two('%d m' % (n * Ls), ('%d m，由 A 指向 B' % Ls, '%d m from A towards B' % Ls)),
    [two('%d m' % (n * Ls), '0'), two('%d m' % ((n - 1) * Ls), ('%d m，由 A 指向 B' % Ls, '%d m from A towards B' % Ls)),
     two('%d m' % (n * Ls), ('%d m，由 B 指向 A' % Ls, '%d m from B towards A' % Ls))],
    r'距離 $=%d\times%d=%d$ m；跑了奇數段，停在線 B，位移 $=%d$ m，由 A 指向 B。誤以為回到 A、少計一段，或方向弄反都錯。' % (n, Ls, n * Ls, Ls),
    r'Distance $=%d\times%d=%d$ m; after an odd number of runs he is at line B, so the displacement is %d m from A towards B. Assuming he is back at A, missing one run, or reversing the direction are wrong.' % (n, Ls, n * Ls, Ls)))

# D7 中：圓形跑道四分三圈
r = 40
dd, ss = 1.5 * math.pi * r, math.sqrt(2) * r
Q.append(mc(2,
    r'圖中所示為一條半徑 %d m 的圓形跑道（俯視圖），圓心為 O。一名跑手由 P 出發，沿逆時針方向跑了四分之三圈到達 Q。跑手走過的距離和位移的大小分別是' % r,
    r'The figure shows the top view of a circular track of radius %d m with centre O. A runner starts at P and runs three-quarters of a lap anticlockwise to Q. The distance travelled and the magnitude of the displacement of the runner are respectively' % r,
    two('%s m' % sf(dd), '%s m' % sf(ss)),
    [two('%s m' % sf(ss), '%s m' % sf(dd)), two('%s m' % sf(dd), '%s m' % sf(2 * r)), two('%s m' % sf(math.pi * r), '%s m' % sf(ss))],
    r'距離 $=\dfrac{3}{4}\times2\pi(%d)=%s$ m。P 和 Q 與 O 的連線互相垂直，位移 $=\sqrt{%d^2+%d^2}=%s$ m。%s m 是直徑（半圈時的位移）；%s m 只是半個圓周。' % (r, sf(dd), r, r, sf(ss), sf(2 * r), sf(math.pi * r)),
    r'Distance $=\dfrac{3}{4}\times2\pi(%d)=%s$ m. OP and OQ are perpendicular, so displacement $=\sqrt{%d^2+%d^2}=%s$ m. %s m is the diameter (displacement after half a lap); %s m is only half the circumference.' % (r, sf(dd), r, r, sf(ss), sf(2 * r), sf(math.pi * r)),
    fig=trackpts([(0, 'P'), (270, 'Q')], arc=(0, 270), rlab=('%d m' % r, 135))))

# D8 中：判斷題 圓形跑道一圈
Q.append(mc(2,
    r'一名跑手由圓形跑道上的 P 點出發，沿跑道跑了剛好一圈。下列哪些敘述是正確的？\par (1) 跑完一圈時，跑手的位移為零。\par (2) 跑了半圈時，跑手的位移的大小比其他時刻都大。\par (3) 跑了四分之一圈時的位移的大小，等於跑了四分之三圈時的位移的大小。',
    r'A runner starts at point P on a circular track and runs exactly one lap. Which of the following statements are correct?\par (1) At the end of the lap, the displacement of the runner is zero.\par (2) After half a lap, the magnitude of the displacement is greater than at any other moment.\par (3) The magnitude of the displacement after a quarter of a lap equals that after three-quarters of a lap.',
    st('123'), [st('1'), st('12'), st('13')],
    r'(1) 回到 P，位移為零。(2) 半圈時在直徑另一端，與 P 的直線距離最大（等於直徑）。(3) 兩點對 P 對稱，位移大小都是 $\sqrt2\,r$（方向不同）。三句都對。',
    r'(1) Back at P, so the displacement is zero. (2) After half a lap the runner is at the other end of a diameter, the farthest point from P. (3) The two points are symmetric about the diameter through P; both displacements have magnitude $\sqrt2\,r$ (different directions). All three are correct.'))

# D9 難：逆向：由距離求位移
L1, dtot = 3.6, 5.0
back = dtot - L1
Q.append(mc(3,
    r'一名行山人士沿一條筆直的山徑由營地走向 %s km 外的瀑布，到達後立即沿原路走回營地。當她走過的總距離是 %s km 時，她相對營地的位移是' % (g(L1), g(dtot)),
    r'A hiker walks along a straight trail from a campsite to a waterfall %s km away. On arrival she immediately walks back towards the campsite along the same trail. When the total distance she has walked is %s km, her displacement from the campsite is' % (g(L1), g(dtot)),
    ('%s km，指向瀑布' % g(L1 - back), '%s km towards the waterfall' % g(L1 - back)),
    [('%s km，指向瀑布' % g(back), '%s km towards the waterfall' % g(back)),
     ('%s km，指向瀑布' % g(dtot), '%s km towards the waterfall' % g(dtot)),
     ('%s km，背向瀑布' % g(L1 - back), '%s km in the direction away from the waterfall' % g(L1 - back))],
    r'回程走了 $%s-%s=%s$ km，所以她在營地與瀑布之間、離營地 $%s-%s=%s$ km，位移指向瀑布。%s km 只是回程的距離；%s km 是總距離；她仍在營地往瀑布的一方，位移不會「背向瀑布」。' % (g(dtot), g(L1), g(back), g(L1), g(back), g(L1 - back), g(back), g(dtot)),
    r'She has walked $%s-%s=%s$ km on the way back, so she is $%s-%s=%s$ km from the campsite, on the waterfall side; the displacement points towards the waterfall. %s km is only the return distance; %s km is the total distance; she is still on the waterfall side of the campsite, so the displacement cannot point away from the waterfall.' % (g(dtot), g(L1), g(back), g(L1), g(back), g(L1 - back), g(back), g(dtot))))
# D10 中：取向西為正
Q.append(mc(2,
    r'一名速遞員在一條東西向的筆直道路上送貨。取向西為正。某段時間內，他的位移是 $-350$ m。這表示',
    r'A courier delivers parcels along a straight east-west road. West is taken as positive. Over a certain period, his displacement is $-350$ m. This means that',
    ('他的終點在起點以東 350 m', 'his final position is 350 m east of his starting point'),
    [('他的終點在起點以西 350 m', 'his final position is 350 m west of his starting point'),
     ('他在這段時間內走過的距離是 350 m', 'the distance he travelled in this period was 350 m'),
     ('他在這段時間內一直向東走', 'he walked eastwards throughout this period')],
    r'取向西為正，負號表示位移向東，即終點在起點以東 350 m。位移不等於距離（他可能來回走過更長的路），也不能推斷他一直向東走。把負號當作向西是常見錯誤。',
    r'With west positive, the negative sign means the displacement is eastward: the final position is 350 m east of the start. Displacement is not distance (he may have walked further, back and forth), and we cannot conclude that he walked east all the time. Reading the negative sign as west is a common error.'))

# D11 易：機場自動行人道
f1, b1 = 60, 15
Q.append(mc(1,
    r'在機場客運大樓內，一名旅客沿一條筆直的走廊向前走了 %d m，然後發現遺下了背包，於是向後走了 %d m 取回背包。旅客走過的距離和位移的大小分別是' % (f1, b1),
    r'In an airport terminal, a passenger walks %d m forward along a straight corridor. She then realises she has left her backpack behind and walks %d m back to get it. The distance travelled and the magnitude of her displacement are respectively' % (f1, b1),
    two('%d m' % (f1 + b1), '%d m' % (f1 - b1)),
    [two('%d m' % (f1 - b1), '%d m' % (f1 + b1)), two('%d m' % (f1 + b1), '%d m' % (f1 + b1)), two('%d m' % f1, '%d m' % (f1 - b1))],
    r'距離 $=%d+%d=%d$ m；位移的大小 $=%d-%d=%d$ m（向前）。距離和位移倒轉、位移也相加，或漏計回頭的 %d m 都錯。' % (f1, b1, f1 + b1, f1, b1, f1 - b1, b1),
    r'Distance $=%d+%d=%d$ m; magnitude of displacement $=%d-%d=%d$ m (forward). Swapping the two, adding for displacement as well, or ignoring the %d m walked back are wrong.' % (f1, b1, f1 + b1, f1, b1, f1 - b1, b1)))

# D12 中：懸崖拋石
up, down = 5.0, 25
Q.append(mc(2,
    r'一名行山人士站在海邊懸崖頂，把一塊石頭豎直向上拋出。石頭上升至比她的手高 %s m 的最高點，然後落下，跌在比她的手低 %d m 的沙灘上。由拋出至落在沙灘，石頭走過的距離和位移分別是' % (sf(up, 2), down),
    r'A hiker standing at the top of a seaside cliff throws a stone vertically upwards. The stone rises to a highest point %s m above her hand, then falls and lands on the beach %d m below her hand. From leaving her hand to landing on the beach, the distance travelled and the displacement of the stone are respectively' % (sf(up, 2), down),
    two('%s m' % g(up * 2 + down), dv('%d' % down, 'm', ('向下', 'downwards'))),
    [two('%s m' % g(up + down), dv('%d' % down, 'm', ('向下', 'downwards'))),
     two('%s m' % g(up * 2 + down), dv(g(up + down), 'm', ('向下', 'downwards'))),
     two('%s m' % g(up * 2 + down), dv('%d' % down, 'm', ('向上', 'upwards')))],
    r'距離 $=%s+(%s+%d)=%s$ m（上升 %s m，再落下 %s m）。位移只看起點和終點：$%d$ m 向下。%s m 漏了由最高點落回手的高度那一段；%s m 是由最高點量起的位移。' % (g(up), g(up), down, g(2 * up + down), g(up), g(up + down), down, g(up + down), g(up + down)),
    r'Distance $=%s+(%s+%d)=%s$ m (up %s m, then down %s m). Displacement depends only on the start and end points: %d m downwards. %s m misses the extra fall from the highest point back to hand level; %s m is the displacement measured from the highest point.' % (g(up), g(up), down, g(2 * up + down), g(up), g(up + down), down, g(up + down), g(up + down))))

# D13 中：航班折返
pq, qr = 1200, 500
Q.append(mc(2,
    r'城市甲、乙、丙位於一條東西向的直線上。一架貨機由甲向東飛 %d km 到達乙，因天氣惡劣，再向西飛 %d km 到達丙降落。貨機由甲至丙的位移是' % (pq, qr),
    r'Cities P, Q and R lie on a straight east-west line. A cargo plane flies %d km east from P to Q. Because of bad weather, it then flies %d km west to R and lands there. The displacement of the cargo plane from P to R is' % (pq, qr),
    dv('%d' % (pq - qr), 'km', 'E'),
    [dv('%d' % (pq + qr), 'km', 'E'), dv('%d' % (pq - qr), 'km', 'W'), dv('%d' % qr, 'km', 'W')],
    r'取向東為正：位移 $=+%d+(-%d)=+%d$ km，即 %d km 向東（丙仍在甲以東）。%d km 是距離；向西 %d km 方向錯；%d km 向西只是第二段的位移。' % (pq, qr, pq - qr, pq - qr, pq + qr, pq - qr, qr),
    r'Take east as positive: displacement $=+%d+(-%d)=+%d$ km, i.e. %d km east (R is still east of P). %d km is the distance; %d km west has the wrong direction; %d km west is only the displacement of the second leg.' % (pq, qr, pq - qr, pq - qr, pq + qr, pq - qr, qr)))

# D14 中：位置表
xs = [0, 150, 300, 200, 50]
dist14 = sum(abs(b2 - a2) for a2, b2 in zip(xs[:-1], xs[1:]))
tb_z = [['時間 / min', '0', '1', '2', '3', '4'], ['位置 / m'] + ['$%+d$' % x if x else '0' for x in xs]]
tb_e = [['Time / min', '0', '1', '2', '3', '4'], ['Position / m'] + ['$%+d$' % x if x else '0' for x in xs]]
Q.append(mc(2,
    r'一名緩步跑者在一條筆直的跑步徑上跑步。下表記錄她每分鐘的位置（取起點為 0，向北為正）。假設她在相鄰兩次記錄之間只沿一個方向跑。由 0 至 4 min，她跑過的距離和位移分別是',
    r'A jogger runs along a straight running path. The table records her position every minute (start at 0, north positive). Assume that she runs in one direction only between successive readings. From 0 to 4 min, the distance she ran and her displacement are respectively',
    two('%d m' % dist14, '$+%d$ m' % xs[-1]),
    [two('%d m' % sum(xs), '$+%d$ m' % xs[-1]), two('%d m' % xs[-1], '$+%d$ m' % xs[-1]), two('%d m' % dist14, '$+%d$ m' % max(xs))],
    r'距離 $=150+150+100+150=%d$ m（每段取變化的大小）；位移 $=%d-0=+%d$ m。%d m 是把各個位置讀數相加；$+%d$ m 是她離起點最遠時的位置，不是最終位移。' % (dist14, xs[-1], xs[-1], sum(xs), max(xs)),
    r'Distance $=150+150+100+150=%d$ m (sum of the sizes of the changes); displacement $=%d-0=+%d$ m. %d m is the sum of the position readings; $+%d$ m is her farthest position, not the final displacement.' % (dist14, xs[-1], xs[-1], sum(xs), max(xs)),
    **tabs(tb_z, tb_e)))

# D15 難：圓形跑道 5/6 圈
r = 32
d15 = 5 / 6 * 2 * math.pi * r
Q.append(mc(3,
    r'一名跑手由半徑 %d m 的圓形跑道上的 P 點出發，沿跑道跑了 $\dfrac{5}{6}$ 圈到達 Q 點（見圖）。跑手走過的距離和位移的大小分別是' % r,
    r'A runner starts at point P on a circular track of radius %d m and runs $\dfrac{5}{6}$ of a lap to point Q (see the figure). The distance travelled and the magnitude of the displacement of the runner are respectively' % r,
    two('%s m' % sf(d15), '%s m' % sf(r)),
    [two('%s m' % sf(d15), '%s m' % sf(math.sqrt(3) * r)), two('%s m' % sf(d15), '0'), two('%s m' % sf(2 * math.pi * r), '%s m' % sf(r))],
    r'距離 $=\dfrac56\times2\pi(%d)=%s$ m。$\angle$POQ $=360^\circ-300^\circ=60^\circ$，OP $=$ OQ，所以 $\triangle$OPQ 是等邊三角形，PQ $=r=%d$ m。%s m 是 $\angle$POQ $=120^\circ$ 時的弦長；零是跑完整圈的情況；%s m 是整個圓周。' % (r, sf(d15), r, sf(math.sqrt(3) * r), sf(2 * math.pi * r)),
    r'Distance $=\dfrac56\times2\pi(%d)=%s$ m. $\angle$POQ $=360^\circ-300^\circ=60^\circ$ and OP $=$ OQ, so triangle OPQ is equilateral and PQ $=r=%d$ m. %s m is the chord for $\angle$POQ $=120^\circ$; zero is for a full lap; %s m is the whole circumference.' % (r, sf(d15), r, sf(math.sqrt(3) * r), sf(2 * math.pi * r)),
    fig=trackpts([(0, 'P'), (300, 'Q')], arc=(0, 300), rlab=('%d m' % r, 150))))

# D16 易：公園環迴跑
Q.append(mc(1,
    r'一名市民沿公園內一條環迴跑步徑跑了一圈，回到出發點。就這一圈而言，下列哪一個量必定是零？',
    r'A resident runs one lap of a loop running trail in a park and returns to the starting point. For this lap, which of the following quantities must be zero?',
    ('他的位移', 'his displacement'),
    [('他走過的距離', 'the distance he travelled'), ('他在途中離出發點最遠的距離', 'his greatest distance from the starting point during the run'),
     ('跑步徑的長度', 'the length of the trail')],
    r'位移由起點指向終點；回到出發點，位移為零。走過的距離和跑步徑長度都不為零；途中他曾離開出發點，最遠距離也不為零。',
    r'Displacement points from the start to the end; back at the start, it is zero. The distance travelled and the trail length are not zero; he did move away from the start during the run, so his greatest distance from it is not zero either.'))

# D17 難：半馬拉松折返
tot, quit_ = 21.1, 15.0
turn = tot / 2
disp17 = turn - (quit_ - turn)
Q.append(mc(3,
    r'一場半馬拉松在一條筆直的海濱公路上舉行，全程 %s km：跑手由起點跑到折返點，再沿原路跑回起點。一名跑手跑了 %s km 後退出比賽。他退出時相對起點的位移的大小是多少？' % (sf(tot), sf(quit_)),
    r'A half marathon of %s km is held on a straight coastal road: runners run from the start to a turning point and then return to the start along the same road. A runner drops out after running %s km. What is the magnitude of his displacement from the start when he drops out?' % (sf(tot), sf(quit_)),
    '%s km' % sf(disp17, 3), ['%s km' % sf(quit_), '%s km' % sf(quit_ - turn), '%s km' % g(turn)],
    r'折返點離起點 $\dfrac{%s}{2}=%s$ km。回程已跑 $%s-%s=%s$ km，所以離起點 $%s-%s=%s$ km。%s km 是距離；%s km 是回程跑了多遠；%s km 是折返點的位置。' % (sf(tot), g(turn), sf(quit_), g(turn), g(quit_ - turn), g(turn), g(quit_ - turn), sf(disp17, 3), sf(quit_), sf(quit_ - turn), g(turn)),
    r'The turning point is $\dfrac{%s}{2}=%s$ km from the start. He has run $%s-%s=%s$ km on the way back, so he is $%s-%s=%s$ km from the start. %s km is the distance; %s km is how far he ran on the way back; %s km is the position of the turning point.' % (sf(tot), g(turn), sf(quit_), g(turn), g(quit_ - turn), g(turn), g(quit_ - turn), sf(disp17, 3), sf(quit_), sf(quit_ - turn), g(turn))))

# ---------------- dist：SQ 10 ----------------
T = 'dist'

# SQd1 中：山脊徑（圖）
SP, PQ_, QR_ = 1.8, 1.2, 0.8
SQd, SRd = SP + PQ_, SP + PQ_ - QR_
sc = 2.0
def ridge(L):
    return road([(0, 'S'), (SP * sc, 'P'), ((SP + PQ_) * sc, 'Q'), (SRd * sc, 'R')],
                dims=[(0, SP * sc, '%s km' % g(SP)), (SP * sc, (SP + PQ_) * sc, '%s km' % g(PQ_))],
                trips=[(0, (SP + PQ_) * sc, 0, ''), ((SP + PQ_) * sc, SRd * sc, 1, '')],
                east={'zh': '東', 'en': 'E'}[L])
Q.append(sq(2,
    r'一條筆直的東西向山脊徑上有起點 S、涼亭 P、山頂 Q 和觀景台 R（見圖）。R 在 Q 以西 %s km。一名行山人士由 S 向東走到 Q，然後折返向西走到 R 休息。' % g(QR_),
    r'Along a straight east-west ridge trail are the start S, a pavilion P, the peak Q and a viewing point R (see the figure). R is %s km west of Q. A hiker walks east from S to Q, then turns back and walks west to R for a rest.' % g(QR_),
    [P(1, 2, r'求行山人士由 S 到 R 走過的距離。', r'Find the distance the hiker travels from S to R.',
       r'距離 $=%s+%s=%s$ km' % (sf(SQd, 2), g(QR_), sf(SQd + QR_, 2)), r'Distance $=%s+%s=%s$ km' % (sf(SQd, 2), g(QR_), sf(SQd + QR_, 2)), '1A'),
     P(2, 2, r'求行山人士由 S 到 R 的位移。', r'Find the displacement of the hiker from S to R.',
       r'位移 $=%s-%s=%s$ km（1M），向東（1A，須有方向）' % (sf(SQd, 2), g(QR_), sf(SRd, 2)), r'Displacement $=%s-%s=%s$ km (1M), east (1A, direction required)' % (sf(SQd, 2), g(QR_), sf(SRd, 2)), '1M+1A'),
     P(2, 3, r'行山人士休息後由 R 沿山徑走回 S。求他由出發至回到 S 的總距離和位移。', r'After the rest, the hiker walks back from R to S along the trail. Find the total distance and the displacement from setting out to returning to S.',
       r'總距離 $=%s+%s=%s$ km（1A）；回到起點，位移 $=0$（1A）' % (sf(SQd + QR_, 2), sf(SRd, 2), sf(SQd + QR_ + SRd, 2)), r'Total distance $=%s+%s=%s$ km (1A); back at the start, displacement $=0$ (1A)' % (sf(SQd + QR_, 2), sf(SRd, 2), sf(SQd + QR_ + SRd, 2)), '1A+1A')],
    fig_zh=ridge('zh'), fig_en=ridge('en')))

# SQd2 易：400 m 自由泳
Lp = 50
Q.append(sq(1,
    r'一名泳手在長 %d m 的泳池參加 400 m 自由泳比賽。她由泳池的 X 端出發，在 X 端和 Y 端之間來回游泳。' % Lp,
    r'A swimmer takes part in a 400 m freestyle race in a %d m pool. She starts at end X of the pool and swims to and fro between ends X and Y.' % Lp,
    [P(1, 1, r'比賽共有多少個池長？', r'How many lengths of the pool are there in the race?', r'$\dfrac{400}{%d}=8$ 個池長' % Lp, r'$\dfrac{400}{%d}=8$ lengths' % Lp, '1A'),
     P(1, 1, r'她完成比賽時的位移是多少？', r'What is her displacement when she finishes the race?', r'8 是偶數，她回到 X 端，位移 $=0$', r'8 is even, so she is back at end X; displacement $=0$', '1A'),
     P(2, 2, r'求她游完 5 個池長時游過的距離和位移。', r'Find the distance she has swum and her displacement after 5 lengths.',
       r'距離 $=5\times%d=%d$ m（1A）；位移 $=%d$ m，由 X 指向 Y（1A）' % (Lp, 5 * Lp, Lp), r'Distance $=5\times%d=%d$ m (1A); displacement $=%d$ m from X towards Y (1A)' % (Lp, 5 * Lp, Lp), '1A+1A'),
     P(1, 2, r'一名同學說：「比賽期間，她的位移的大小從不超過 %d m。」這句話是否正確？解釋你的答案。' % Lp, r'A classmate says, "During the race, the magnitude of her displacement is never more than %d m." Is this correct? Explain your answer.' % Lp,
       r'正確：她一直在泳池內，離 X 端最遠是 Y 端，即 %d m。' % Lp, r'Correct: she is always in the pool, and the farthest point from X is end Y, %d m away.' % Lp, '1')]))

# SQd3 中：圓形跑道 P Q R S
r = 36
def trk3(L):
    return trackpts([(0, 'P'), (90, 'Q'), (180, 'R'), (270, 'S')], arc=(0, 180), rlab=('%d m' % r, 315))
Q.append(sq(2,
    r'圖中所示為一條半徑 %d m 的圓形跑道（俯視圖），圓心為 O。P、Q、R、S 把跑道分成四等份。一名跑手由 P 出發，沿逆時針方向跑步。' % r,
    r'The figure shows the top view of a circular track of radius %d m with centre O. P, Q, R and S divide the track into four equal parts. A runner starts at P and runs anticlockwise.' % r,
    [P(1, 2, r'求跑手由 P 跑到 R 走過的距離。', r'Find the distance travelled by the runner from P to R.',
       r'距離 $=\pi r=\pi(%d)=%s$ m' % (r, sf(math.pi * r)), r'Distance $=\pi r=\pi(%d)=%s$ m' % (r, sf(math.pi * r)), '1A'),
     P(2, 2, r'求跑手由 P 跑到 R 的位移。', r'Find the displacement of the runner from P to R.',
       r'位移的大小 $=2r=%d$ m（1A），方向由 P 指向 R（沿直徑）（1A）' % (2 * r), r'Magnitude $=2r=%d$ m (1A), directed from P to R (along the diameter) (1A)' % (2 * r), '1A+1A'),
     P(2, 2, r'求跑手由 P 跑到 Q 的位移的大小。', r'Find the magnitude of the displacement of the runner from P to Q.',
       r'$\sqrt{%d^2+%d^2}$（1M）$=%s$ m（1A）' % (r, r, sf(math.sqrt(2) * r)), r'$\sqrt{%d^2+%d^2}$ (1M) $=%s$ m (1A)' % (r, r, sf(math.sqrt(2) * r)), '1M+1A'),
     P(1, 2, r'跑手繼續跑，經 S 回到 P。解釋為何跑手在 R 時的位移的大小比在跑道上任何其他位置都大。', r'The runner continues through S back to P. Explain why the magnitude of the displacement at R is greater than at any other position on the track.',
       r'位移是 P 到跑手位置的直線距離（弦）；圓上最長的弦是直徑，而 R 是 P 的對徑點。', r'Displacement is the straight-line distance (chord) from P; the longest chord of a circle is a diameter, and R is diametrically opposite P.', '1')],
    fig_zh=trk3('zh'), fig_en=trk3('en')))

# SQd4 中：輕鐵/鐵路 站位置表
stz = ['A', 'B', 'C', 'D', 'E']
pos = [0, 2.4, 5.1, 7.9, 9.6]
dist4 = pos[4] + (pos[4] - pos[2])
Q.append(sq(2,
    r'一條筆直的鐵路沿線有五個車站。下表列出各站與 A 站的距離（各站都在 A 站以東）。一列列車由 A 站向東駛往 E 站，然後掉頭向西行駛，在 C 站停下。取向東為正。',
    r'Five stations lie along a straight railway. The table shows the distance of each station from station A (all stations are east of A). A train travels east from A to E, then reverses and travels west, stopping at C. Take east as positive.',
    [P(2, 2, r'求列車走過的總距離。', r'Find the total distance travelled by the train.',
       r'$%s+(%s-%s)$（1M）$=%s$ km（1A）' % (g(pos[4]), g(pos[4]), g(pos[2]), g(dist4)), r'$%s+(%s-%s)$ (1M) $=%s$ km (1A)' % (g(pos[4]), g(pos[4]), g(pos[2]), g(dist4)), '1M+1A'),
     P(2, 2, r'求列車由 A 站至停在 C 站的位移。', r'Find the displacement of the train from A to where it stops at C.',
       r'位移 $=%s-0=+%s$ km（1A），即 %s km 向東（1A）' % (g(pos[2]), g(pos[2]), g(pos[2])), r'Displacement $=%s-0=+%s$ km (1A), i.e. %s km east (1A)' % (g(pos[2]), g(pos[2]), g(pos[2])), '1A+1A'),
     P(1, 1, r'一名乘客在回程時由 D 站上車，在 C 站下車。求這名乘客的位移。', r'A passenger boards at D on the return trip and gets off at C. Find the displacement of this passenger.',
       r'$%s-%s=-%s$ km（即 %s km 向西）' % (g(pos[2]), g(pos[3]), g(pos[3] - pos[2]), g(pos[3] - pos[2])), r'$%s-%s=-%s$ km (i.e. %s km west)' % (g(pos[2]), g(pos[3]), g(pos[3] - pos[2]), g(pos[3] - pos[2])), '1A'),
     P(1, 2, r'在 (c) 的答案中，負號表示甚麼？', r'In your answer to (c), what does the negative sign mean?',
       r'位移的方向與所取的正方向相反，即向西。', r'The displacement is opposite to the chosen positive direction, i.e. westward.', '1')],
    **tabs([['車站', 'A', 'B', 'C', 'D', 'E'], ['與 A 站的距離 / km'] + [g(p) for p in pos]],
           [['Station', 'A', 'B', 'C', 'D', 'E'], ['Distance from A / km'] + [g(p) for p in pos]])))

# SQd5 中：攀石牆（表）
c1, sl, c2 = 12.0, 1.5, 4.5
top = c1 - sl + c2
Q.append(sq(2,
    r'一名學生在高 %s m 的攀石牆上攀爬。下表記錄她的運動。到達牆頂後，她用繩索豎直下降回到地面的出發點。' % sf(top),
    r'A student climbs a climbing wall of height %s m. The table records her motion. After reaching the top, she abseils vertically down to her starting point on the ground.' % sf(top),
    [P(2, 2, r'求她由出發至回到地面走過的總距離。', r'Find the total distance she travels from setting out to returning to the ground.',
       r'$%s+%s+%s+%s$（1M）$=%s$ m（1A）' % (sf(c1), sf(sl, 2), sf(c2, 2), sf(top), sf(c1 + sl + c2 + top)), r'$%s+%s+%s+%s$ (1M) $=%s$ m (1A)' % (sf(c1), sf(sl, 2), sf(c2, 2), sf(top), sf(c1 + sl + c2 + top)), '1M+1A'),
     P(1, 1, r'她剛到達牆頂時的位移是多少？', r'What is her displacement when she just reaches the top?', r'%s m 向上' % sf(top), r'%s m upwards' % sf(top), '1A'),
     P(1, 1, r'她回到地面時的位移是多少？', r'What is her displacement when she is back on the ground?', r'0（回到出發點）', r'0 (back at the starting point)', '1A'),
     P(1, 1, r'若取向下為正，寫出「滑下」那一段的位移。', r'If downward is taken as positive, write down the displacement for the "slips down" stage.', r'$+%s$ m' % sf(sl, 2), r'$+%s$ m' % sf(sl, 2), '1A')],
    **tabs([['階段', '運動'], ['1', '向上攀 %s m' % sf(c1)], ['2', '向下滑 %s m' % sf(sl, 2)], ['3', '向上攀 %s m 到達牆頂' % sf(c2, 2)]],
           [['Stage', 'Motion'], ['1', 'climbs up %s m' % sf(c1)], ['2', 'slips down %s m' % sf(sl, 2)], ['3', 'climbs up %s m to the top' % sf(c2, 2)]])))

# SQd6 難：400 m 標準跑道
st_, bend = 100, 100
rr = bend / math.pi
sep = 2 * rr
dR = math.hypot(st_, sep)
Q.append(sq(3,
    r'圖中所示為一條 400 m 跑道的俯視圖（不按比例）。跑道由兩段長 %d m 的平行直道和兩段長 %d m 的半圓形彎道組成。一名跑手由彎道起點 P 出發，沿 P → Q → R → S → P 的方向跑一圈。' % (st_, bend),
    r'The figure shows the top view of a 400 m track (not to scale). The track consists of two parallel straights of length %d m and two semicircular bends of length %d m. A runner starts at P, the beginning of a bend, and runs one lap in the order P → Q → R → S → P.' % (st_, bend),
    [P(2, 3, r'證明兩段直道相距約 %s m。' % sf(sep), r'Show that the two straights are about %s m apart.' % sf(sep),
       r'$\pi r=%d$（1M），$r=%s$ m，相距 $=2r=%s$ m（1A）' % (bend, sf(rr), sf(sep)), r'$\pi r=%d$ (1M), $r=%s$ m, separation $=2r=%s$ m (1A)' % (bend, sf(rr), sf(sep)), '1M+1A'),
     P(1, 1, r'求跑手到達 Q 時的位移的大小。', r'Find the magnitude of the displacement of the runner when reaching Q.',
       r'PQ $=%s$ m' % sf(sep), r'PQ $=%s$ m' % sf(sep), '1A'),
     P(2, 3, r'求跑手到達 R 時的位移的大小。', r'Find the magnitude of the displacement of the runner when reaching R.',
       r'$\sqrt{%d^2+%s^2}$（1M）$=%s$ m（1A）' % (st_, sf(sep), sf(dR)), r'$\sqrt{%d^2+%s^2}$ (1M) $=%s$ m (1A)' % (st_, sf(sep), sf(dR)), '1M+1A'),
     P(1, 2, r'跑手到達 R 時走過的距離是多少？解釋為何這個數值比 (c) 的答案大。', r'What is the distance travelled when the runner reaches R? Explain why it is larger than the answer to (c).',
       r'%d m；距離是沿彎曲跑道量度的路徑長度，位移是 P 到 R 的直線，直線最短。' % (st_ + bend), r'%d m; distance is the length of the curved path, while displacement is the straight line from P to R, which is the shortest.' % (st_ + bend), '1')],
    fig_zh=stdtrack('zh'), fig_en=stdtrack('en')))

# SQd7 易：露台落球
h0, b1_, b2_ = 6.0, 2.4, 1.0
dist7 = h0 + 2 * b1_ + b2_
Q.append(sq(1,
    r'一名小童在離地 %s m 的露台把一個球由靜止釋放。球落地後豎直反彈至離地 %s m 的最高點，再落地，第二次反彈至離地 %s m 時被地面上的人接住（剛好在最高點）。' % (sf(h0, 2), sf(b1_, 2), sf(b2_, 2)),
    r'A child releases a ball from rest on a balcony %s m above the ground. The ball hits the ground and rebounds vertically to a highest point %s m above the ground, falls again and, after the second rebound, is caught by a person on the ground at its highest point %s m above the ground.' % (sf(h0, 2), sf(b1_, 2), sf(b2_, 2)),
    [P(2, 2, r'求球由釋放至被接住走過的距離。', r'Find the distance travelled by the ball from release until it is caught.',
       r'$%s+2(%s)+%s$（1M）$=%s$ m（1A）' % (sf(h0, 2), sf(b1_, 2), sf(b2_, 2), sf(dist7)), r'$%s+2(%s)+%s$ (1M) $=%s$ m (1A)' % (sf(h0, 2), sf(b1_, 2), sf(b2_, 2), sf(dist7)), '1M+1A'),
     P(2, 2, r'求球在這段時間內的位移。', r'Find the displacement of the ball during this time.',
       r'$%s-%s=%s$ m（1A），向下（1A）' % (sf(h0, 2), sf(b2_, 2), sf(h0 - b2_, 2)), r'$%s-%s=%s$ m (1A), downwards (1A)' % (sf(h0, 2), sf(b2_, 2), sf(h0 - b2_, 2)), '1A+1A'),
     P(1, 2, r'解釋為何球走過的距離只會增加，但球的位移的大小可以減少。', r'Explain why the distance travelled by the ball can only increase, but the magnitude of its displacement can decrease.',
       r'距離把每一段路徑的長度加起來，不論方向；位移只看現在位置與起點的直線，球回升時更接近起點，位移的大小便減少。', r'Distance adds up the length of every part of the path regardless of direction; displacement depends only on the straight line from the start to the present position, which shortens when the ball moves back up towards the start.', '1')]))

# SQd8 中：取向西為正（圖）
xX, xY = 300, 450
def ewroad(L):
    t = {'zh': ('學校 X', '巴士站 O', '公園 Y', '東'), 'en': ('school X', 'bus stop O', 'park Y', 'E')}[L]
    return road([(0, t[1]), (xX / 100.0, t[0]), (-xY / 100.0, t[2])],
                dims=[(0, xX / 100.0, '%d m' % xX), (-xY / 100.0, 0, '%d m' % xY)], east=t[3])
Q.append(sq(2,
    r'一條筆直的東西向道路上有學校 X、巴士站 O 和公園 Y（見圖）。一名學生由 O 走到 X，再由 X 走到 Y。取 O 為原點、向西為正。',
    r'A school X, a bus stop O and a park Y lie on a straight east-west road (see the figure). A student walks from O to X, and then from X to Y. Take O as the origin and west as positive.',
    [P(2, 2, r'寫出 X 和 Y 的位置（用正負號表示）。', r'Write down the positions of X and Y (using signs).',
       r'X：$-%d$ m（1A）；Y：$+%d$ m（1A）' % (xX, xY), r'X: $-%d$ m (1A); Y: $+%d$ m (1A)' % (xX, xY), '1A+1A'),
     P(1, 1, r'求學生由 X 到 Y 的位移。', r'Find the displacement of the student from X to Y.',
       r'$%d-(-%d)=+%d$ m（即 %d m 向西）' % (xY, xX, xX + xY, xX + xY), r'$%d-(-%d)=+%d$ m (i.e. %d m west)' % (xY, xX, xX + xY, xX + xY), '1A'),
     P(1, 1, r'求學生由 O 經 X 到 Y 走過的距離。', r'Find the distance travelled by the student from O via X to Y.', r'$%d+%d=%d$ m' % (xX, xX + xY, 2 * xX + xY), r'$%d+%d=%d$ m' % (xX, xX + xY, 2 * xX + xY), '1A'),
     P(1, 2, r'若改取向東為正，(b) 的答案會怎樣改變？', r'If east is taken as positive instead, how will the answer to (b) change?',
       r'數值相同，正負號改變：$-%d$ m；實際方向仍是向西。' % (xX + xY), r'Same size but opposite sign: $-%d$ m; the actual direction is still west.' % (xX + xY), '1')],
    fig_zh=ewroad('zh'), fig_en=ewroad('en')))

# SQd9 中：機場登機閘口（圖）
gap = 45
g1, g2, g3 = 12, 19, 15
def gates(L):
    t = {'zh': '閘口 ', 'en': 'Gate '}[L]
    sc_ = 0.75
    return road([((k - g1) * sc_, t + str(k) if k in (g1, g3, g2) else '') for k in range(g1, g2 + 1)],
                trips=[(0, (g2 - g1) * sc_, 0, ''), ((g2 - g1) * sc_, (g3 - g1) * sc_, 1, '')])
d9 = (g2 - g1) * gap + (g2 - g3) * gap
Q.append(sq(2,
    r'機場客運大樓內的登機閘口沿一條筆直的走廊排列，相鄰兩個閘口（例如 12 號與 13 號）相距 %d m。一名旅客由 %d 號閘口走到 %d 號閘口，發現登機閘口已改為 %d 號，於是走回 %d 號閘口（見圖，只標出有關閘口）。' % (gap, g1, g2, g3, g3),
    r'The boarding gates in an airport terminal are arranged along a straight corridor, with adjacent gates (e.g. Gates 12 and 13) %d m apart. A passenger walks from Gate %d to Gate %d, finds that the boarding gate has been changed to Gate %d, and walks back to Gate %d (see the figure; only the relevant gates are labelled).' % (gap, g1, g2, g3, g3),
    [P(2, 2, r'求旅客走過的距離。', r'Find the distance travelled by the passenger.',
       r'$(%d-%d)\times%d+(%d-%d)\times%d$（1M）$=%d$ m（1A）' % (g2, g1, gap, g2, g3, gap, d9), r'$(%d-%d)\times%d+(%d-%d)\times%d$ (1M) $=%d$ m (1A)' % (g2, g1, gap, g2, g3, gap, d9), '1M+1A'),
     P(2, 2, r'求旅客由 %d 號閘口至 %d 號閘口的位移。' % (g1, g3), r'Find the displacement of the passenger from Gate %d to Gate %d.' % (g1, g3),
       r'$(%d-%d)\times%d=%d$ m（1A），由 %d 號閘口指向 %d 號閘口的方向（1A）' % (g3, g1, gap, (g3 - g1) * gap, g1, g2), r'$(%d-%d)\times%d=%d$ m (1A), in the direction from Gate %d towards Gate %d (1A)' % (g3, g1, gap, (g3 - g1) * gap, g1, g2), '1A+1A')],
    fig_zh=gates('zh'), fig_en=gates('en')))

# SQd10 難：越野跑折返
Tk, early = 8.0, 0.6
Q.append(sq(3,
    r'一場越野跑在一條筆直的山徑上舉行：跑手由起點跑到 %s km 外的折返點 T，再沿原路跑回起點。跑手甲在 T 折返；跑手乙錯誤地在 T 之前 %s km 處折返。兩人最後都回到起點。' % (sf(Tk, 2), sf(early, 1)),
    r'A trail race is held on a straight mountain path: runners run from the start to a turning point T %s km away and then back to the start along the same path. Runner A turns at T; runner B mistakenly turns %s km before T. Both finally return to the start.' % (sf(Tk, 2), sf(early, 1)),
    [P(2, 2, r'分別求甲和乙跑完全程走過的距離。', r'Find the distance travelled by A and by B for the whole race.',
       r'甲：$2\times%s=%s$ km（1A）；乙：$2\times%s=%s$ km（1A）' % (sf(Tk, 2), sf(2 * Tk), sf(Tk - early, 2), sf(2 * (Tk - early))), r'A: $2\times%s=%s$ km (1A); B: $2\times%s=%s$ km (1A)' % (sf(Tk, 2), sf(2 * Tk), sf(Tk - early, 2), sf(2 * (Tk - early))), '1A+1A'),
     P(1, 1, r'兩人跑完全程時的位移分別是多少？', r'What are the displacements of the two runners when they finish?', r'兩人都回到起點，位移都是 0。', r'Both are back at the start, so both displacements are 0.', '1A'),
     P(2, 3, r'在回程某一刻，兩人都在起點與 T 之間、離起點 5.0 km 的同一位置。求此刻兩人各自走過的距離。', r'At one moment on the return leg, both runners are at the same place, 5.0 km from the start between the start and T. Find the distance each runner has travelled at that moment.',
       r'甲：$%s+(%s-5.0)=%s$ km（1A）；乙：$%s+(%s-5.0)=%s$ km（1A）' % (sf(Tk, 2), sf(Tk, 2), sf(2 * Tk - 5), sf(Tk - early, 2), sf(Tk - early, 2), sf(2 * (Tk - early) - 5, 2)),
       r'A: $%s+(%s-5.0)=%s$ km (1A); B: $%s+(%s-5.0)=%s$ km (1A)' % (sf(Tk, 2), sf(Tk, 2), sf(2 * Tk - 5), sf(Tk - early, 2), sf(Tk - early, 2), sf(2 * (Tk - early) - 5, 2)), '1A+1A'),
     P(1, 2, r'大會只用起點的計時晶片記錄位置。解釋為何大會不能單憑跑手完賽時的位移，判斷乙是否跑足全程。', r'The organisers only record positions with a timing chip at the start. Explain why they cannot tell whether B ran the full course from the displacements of the runners at the finish alone.',
       r'兩人完賽時位移都是零，位移不反映途中走過的路徑長度，要知道距離才可分辨。', r'Both runners have zero displacement at the finish; displacement does not show the length of the path covered, so the distance is needed to tell them apart.', '1')]))


# ---------------- dist：S 7 ----------------
Q.append(s(1, 2, 3,
    r'一名市民在 400 m 跑道上跑了 4 圈，然後沿跑道再步行 200 m 作緩和運動。求他走過的總距離。',
    r'A resident runs 4 laps on a 400 m track and then walks another 200 m along the track to cool down. Find the total distance he travels.',
    r'距離 $=4\times400+200$（1M）$=1800$ m（1A）', r'Distance $=4\times400+200$ (1M) $=1800$ m (1A)'))
e1, w1 = 3.6, 5.1
Q.append(s(1, 2, 3,
    r'一列火車沿一條東西向的直路軌先向東行駛 %s km，再向西行駛 %s km。求火車的位移。' % (g(e1), g(w1)),
    r'A train on a straight east-west track travels %s km east and then %s km west. Find the displacement of the train.' % (g(e1), g(w1)),
    r'取向東為正：$%s+(-%s)=-%s$ km（1M）；即 %s km 向西（1A）' % (g(e1), g(w1), g(w1 - e1), g(w1 - e1)), r'Take east as positive: $%s+(-%s)=-%s$ km (1M); i.e. %s km west (1A)' % (g(e1), g(w1), g(w1 - e1), g(w1 - e1))))
r = 25
Q.append(s(2, 3, 4,
    r'一名跑手沿一條半徑 %d m 的圓形跑道跑了半圈。求跑手走過的距離和位移的大小。' % r,
    r'A runner runs half a lap of a circular track of radius %d m. Find the distance travelled and the magnitude of the displacement of the runner.' % r,
    r'距離 $=\pi(%d)$（1M）$=%s$ m（1A）；位移的大小 $=2(%d)=%d$ m（1A）' % (r, sf(math.pi * r), r, 2 * r), r'Distance $=\pi(%d)$ (1M) $=%s$ m (1A); magnitude of displacement $=2(%d)=%d$ m (1A)' % (r, sf(math.pi * r), r, 2 * r)))
L30, n30 = 15, 8
Q.append(s(1, 2, 3,
    r'體育課做穿梭跑：兩條線相距 %d m，一名學生由A 線出發，在兩條線之間來回跑了 %d 趟（每趟由一條線跑到另一條線）後停下。求她跑過的距離和位移的大小。' % (L30, n30),
    r'In a PE lesson, a student does a shuttle run between two lines %d m apart. She starts at line A and runs %d legs to and fro (each leg from one line to the other) before stopping. Find the distance she ran and the magnitude of her displacement.' % (L30, n30),
    r'距離 $=%d\times%d=%d$ m（1A）；%d 是雙數，她回到A 線，位移的大小 $=0$（1A）' % (n30, L30, n30 * L30, n30), r'Distance $=%d\times%d=%d$ m (1A); %d is even, so she is back at line A: magnitude of displacement $=0$ (1A)' % (n30, L30, n30 * L30, n30)))
u5, d5 = 3.2, 18
Q.append(s(2, 2, 3,
    r'一塊石頭由懸崖頂被豎直向上拋出，上升 %s m 到達最高點，然後落在比拋出點低 %d m 的崖底。求石頭由拋出至落地走過的距離及位移。' % (g(u5), d5),
    r'A stone is thrown vertically upwards from the top of a cliff. It rises %s m to its highest point and then lands at the foot of the cliff, %d m below the point of projection. Find the distance travelled and the displacement of the stone from projection to landing.' % (g(u5), d5),
    r'距離 $=%s+(%s+%d)=%s$ m（1A）；位移 $=%d$ m 向下（1A）' % (g(u5), g(u5), d5, g(2 * u5 + d5), d5), r'Distance $=%s+(%s+%d)=%s$ m (1A); displacement $=%d$ m downwards (1A)' % (g(u5), g(u5), d5, g(2 * u5 + d5), d5)))
Q.append(s(1, 2, 3,
    r'取向東為正。一輛巴士在一條東西向的直路上由位置 $x=+120$ m 駛到 $x=-45$ m。求巴士的位移。',
    r'Take east as positive. A bus on a straight east-west road moves from position $x=+120$ m to $x=-45$ m. Find the displacement of the bus.',
    r'位移 $=(-45)-(+120)$（1M）$=-165$ m，即 165 m 向西（1A）', r'Displacement $=(-45)-(+120)$ (1M) $=-165$ m, i.e. 165 m west (1A)'))
ab, tb = 950, 380
Q.append(s(3, 3, 4,
    r'一架客機由機場甲起飛，沿直線航道飛往 %d km 外的機場乙。飛了 %d km 後，因天氣惡劣沿原航道飛回甲降落。天氣好轉後，客機再由甲沿同一航道直飛乙。求整段過程中客機飛過的總距離及最終位移。' % (ab, tb),
    r'An airliner takes off from airport P and flies along a straight route towards airport Q, %d km away. After flying %d km, it returns to P along the same route because of bad weather. When the weather improves, it flies directly from P to Q along the same route. Find the total distance flown and the final displacement of the airliner for the whole process.' % (ab, tb),
    r'總距離 $=2\times%d+%d$（1M）$=%d$ km（1A）；最終位移 $=%d$ km，由甲指向乙（1A）' % (tb, ab, 2 * tb + ab, ab), r'Total distance $=2\times%d+%d$ (1M) $=%d$ km (1A); final displacement $=%d$ km from P towards Q (1A)' % (tb, ab, 2 * tb + ab, ab)))

# =====================================================================
# 二維位移 vec2d：MC 17
T = 'vec2d'
D = lambda x: math.degrees(x)

# V1 易
e, n = 1.6, 1.2
R_ = math.hypot(e, n); th = D(math.atan(n / e))
Q.append(mc(1,
    r'一名行山人士由營地向東走 %s km，再向北走 %s km 到達山頂。她由營地到山頂的位移是' % (g(e), g(n)),
    r'A hiker walks %s km east from a campsite and then %s km north to a peak. Her displacement from the campsite to the peak is' % (g(e), g(n)),
    mag_dir(sf(R_, 2), 'km', ('東偏北 %s°' % sf(th), '%s° north of east' % sf(th))),
    [mag_dir(sf(e + n, 2), 'km', ('東偏北 %s°' % sf(th), '%s° north of east' % sf(th))),
     mag_dir(sf(R_, 2), 'km', ('東偏北 %s°' % sf(90 - th), '%s° north of east' % sf(90 - th))),
     mag_dir(sf(R_, 2), 'km', ('西偏南 %s°' % sf(th), '%s° south of west' % sf(th)))],
    r'大小 $=\sqrt{%s^2+%s^2}=%s$ km；$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s^\circ$（東偏北）。%s km 是把兩段直接相加；%s° 是與北方的夾角；「西偏南」是由山頂指向營地的方向。' % (g(e), g(n), sf(R_, 2), g(n), g(e), sf(th), sf(e + n, 2), sf(90 - th)),
    r'Magnitude $=\sqrt{%s^2+%s^2}=%s$ km; $\tan\theta=\dfrac{%s}{%s}$, $\theta=%s^\circ$ north of east. %s km simply adds the legs; %s° is the angle from north; "south of west" is the direction from the peak back to the campsite.' % (g(e), g(n), sf(R_, 2), g(n), g(e), sf(th), sf(e + n, 2), sf(90 - th))))

# V2 易：飛機西後南
w, s_ = 360, 150
Q.append(mc(1,
    r'一架小型飛機先向正西飛行 %d km，再向正南飛行 %d km。飛機的位移的大小是多少？' % (w, s_),
    r'A light aircraft flies %d km due west and then %d km due south. What is the magnitude of the displacement of the aircraft?' % (w, s_),
    '%s km' % sf(math.hypot(w, s_)), ['%d km' % (w + s_), '%s km' % sf(math.sqrt(w * w - s_ * s_)), '%d km' % (w - s_)],
    r'$\sqrt{%d^2+%d^2}=%s$ km。%d km 是距離；%s km 是誤把平方相減；%d km 是把兩段當作反方向。' % (w, s_, sf(math.hypot(w, s_)), w + s_, sf(math.sqrt(w * w - s_ * s_)), w - s_),
    r'$\sqrt{%d^2+%d^2}=%s$ km. %d km is the distance; %s km subtracts the squares; %d km treats the legs as opposite.' % (w, s_, sf(math.hypot(w, s_)), w + s_, sf(math.sqrt(w * w - s_ * s_)), w - s_)))

# V3 中：分量 S40°E
dd, a = 12, 40
south = dd * math.cos(math.radians(a)); east = dd * math.sin(math.radians(a))
Q.append(mc(2,
    r'一艘遊艇由碼頭出發後，相對碼頭的位移是 %d km，方向為 S%d°E（南偏東 %d°）。遊艇在碼頭以南多遠？' % (dd, a, a),
    r'After leaving a pier, the displacement of a yacht from the pier is %d km in the direction S%d°E. How far south of the pier is the yacht?' % (dd, a),
    '%s km' % sf(south), ['%s km' % sf(east), '%s km' % sf(dd / math.cos(math.radians(a))), '%s km' % sf(dd)],
    r'S%d°E 表示由正南向東偏 %d°，向南分量 $=%d\cos%d^\circ=%s$ km。%s km 是向東分量（sin 和 cos 調亂）；%s km 是誤用 $\dfrac{%d}{\cos%d^\circ}$；%s km 是整個位移的大小。' % (a, a, dd, a, sf(south), sf(east), sf(dd / math.cos(math.radians(a))), dd, a, sf(dd)),
    r'S%d°E means %d° east of due south, so the southward component $=%d\cos%d^\circ=%s$ km. %s km is the eastward component (sin and cos mixed up); %s km wrongly uses $\dfrac{%d}{\cos%d^\circ}$; %s km is the whole magnitude.' % (a, a, dd, a, sf(south), sf(east), sf(dd / math.cos(math.radians(a))), dd, a, sf(dd))))

# V4 中：方格行山路線
sq_ = 200
pts = [(0, 0), (4, 0), (4, 3), (1, 3)]
dx, dy = 1, 3
mag = math.hypot(dx, dy) * sq_
Q.append(mc(2,
    r'圖中的方格地圖顯示一名行山人士的路線 O → A → B → C，每個小方格代表 %d m × %d m。他由 O 至 C 的位移的大小是多少？' % (sq_, sq_),
    r'The grid map shows the route O → A → B → C of a hiker. Each small square represents %d m × %d m. What is the magnitude of his displacement from O to C?' % (sq_, sq_),
    '%s m' % sf(mag), ['%d m' % (10 * sq_), '%d m' % ((dx + dy) * sq_), '%s m' % sf(math.hypot(4, 3) * sq_)],
    r'C 在 O 以東 1 格、以北 3 格：$\sqrt{1^2+3^2}\times%d=%s$ m。%d m 是走過的距離（10 格）；%d m 是把兩個分量直接相加；%s m 是 O 到 B 的位移。' % (sq_, sf(mag), 10 * sq_, (dx + dy) * sq_, sf(math.hypot(4, 3) * sq_)),
    r'C is 1 square east and 3 squares north of O: $\sqrt{1^2+3^2}\times%d=%s$ m. %d m is the distance travelled (10 squares); %d m adds the components directly; %s m is the displacement from O to B.' % (sq_, sf(mag), 10 * sq_, (dx + dy) * sq_, sf(math.hypot(4, 3) * sq_)),
    fig=grid2(6, 4, [(pts, 'very thick', None)], {(0, 0): ('O', 'below left'), (4, 0): ('A', 'below right'), (4, 3): ('B', 'above right'), (1, 3): ('C', 'above left')}, None)))

# V5 中：判斷題 可能的合位移
Q.append(mc(2,
    r'一名學生先後有兩段位移，大小分別是 5 km 和 3 km，方向未知。下列哪些可能是她的合位移的大小？\par (1) 2 km\par (2) 5 km\par (3) 9 km',
    r'A student makes two successive displacements of magnitudes 5 km and 3 km, in unknown directions. Which of the following could be the magnitude of her resultant displacement?\par (1) 2 km\par (2) 5 km\par (3) 9 km',
    st('12'), [st('1'), st('2'), st('123')],
    r'合位移的大小介乎 $5-3=2$ km（反方向）與 $5+3=8$ km（同方向）之間，所以 2 km 和 5 km 都可能，9 km 不可能。',
    r'The resultant lies between $5-3=2$ km (opposite directions) and $5+3=8$ km (same direction), so 2 km and 5 km are possible, but 9 km is not.'))

# V6 易：飛機北後東
k = 500
Q.append(mc(1,
    r'一架飛機由機場向正北飛行 %d km，再向正東飛行 %d km。飛機相對機場的位移是' % (k, k),
    r'An aircraft flies %d km due north from an airport and then %d km due east. Its displacement from the airport is' % (k, k),
    mag_dir(sf(math.sqrt(2) * k), 'km', brg('N', 'E', 45)),
    [mag_dir('%d' % (2 * k), 'km', brg('N', 'E', 45)), mag_dir(sf(math.sqrt(2) * k), 'km', brg('S', 'W', 45)), mag_dir('%d' % k, 'km', brg('N', 'E', 45))],
    r'$\sqrt{%d^2+%d^2}=%s$ km；兩段相等，方向為北偏東 45°（N45°E）。%d km 是距離；南偏西 45° 方向相反；%d km 只是一段。' % (k, k, sf(math.sqrt(2) * k), 2 * k, k),
    r'$\sqrt{%d^2+%d^2}=%s$ km; the legs are equal, so the direction is N45°E. %d km is the distance; S45°W is the opposite direction; %d km is just one leg.' % (k, k, sf(math.sqrt(2) * k), 2 * k, k)))

# V7 難：互相垂直的兩段航程（方位）
l1, l2 = 400, 300
phi = D(math.atan(l2 / l1))
Q.append(mc(3,
    r'一架飛機先沿 N30°E（北偏東 30°）飛行 %d km，然後轉向沿 S60°E（南偏東 60°）飛行 %d km。飛機的合位移是' % (l1, l2),
    r'An aircraft flies %d km in the direction N30°E and then turns to fly %d km in the direction S60°E. The resultant displacement of the aircraft is' % (l1, l2),
    mag_dir('%d' % math.hypot(l1, l2), 'km', brg('N', 'E', sf(30 + phi))),
    [mag_dir('%d' % (l1 + l2), 'km', brg('N', 'E', sf(30 + phi))), mag_dir('%d' % math.hypot(l1, l2), 'km', brg('N', 'E', sf(phi))),
     mag_dir('%d' % math.hypot(l1, l2), 'km', brg('N', 'E', sf(90 - phi)))],
    r'N30°E（方位角 030°）與 S60°E（方位角 120°）相差 90°，兩段互相垂直。大小 $=\sqrt{%d^2+%d^2}=%d$ km。合位移偏離第一段 $\tan^{-1}\dfrac{%d}{%d}=%s^\circ$（向東一方），方位 $=30^\circ+%s^\circ=%s^\circ$，即 N%s°E。%s° 忘了加上第一段的 30°；%s° 是把對邊和鄰邊調亂（$\tan^{-1}\dfrac{%d}{%d}$）；%d km 是距離。' % (l1, l2, math.hypot(l1, l2), l2, l1, sf(phi), sf(phi), sf(30 + phi), sf(30 + phi), sf(phi), sf(90 - phi), l1, l2, l1 + l2),
    r'N30°E (bearing 030°) and S60°E (bearing 120°) differ by 90°, so the legs are perpendicular. Magnitude $=\sqrt{%d^2+%d^2}=%d$ km. The resultant is $\tan^{-1}\dfrac{%d}{%d}=%s^\circ$ from the first leg (towards the east), so the bearing is $30^\circ+%s^\circ=%s^\circ$, i.e. N%s°E. %s° forgets to add the 30° of the first leg; %s° swaps the opposite and adjacent sides ($\tan^{-1}\dfrac{%d}{%d}$); %d km is the distance.' % (l1, l2, math.hypot(l1, l2), l2, l1, sf(phi), sf(phi), sf(30 + phi), sf(30 + phi), sf(phi), sf(90 - phi), l1, l2, l1 + l2)))

# V8 中：長方形運動場（圖）
W8, H8, back8 = 80, 60, 40
d8 = math.hypot(W8 - back8, H8)
def field8(L):
    s_ = 0.04
    return poly([(0, 0), (W8 * s_, 0), (W8 * s_, H8 * s_), ((W8 - back8) * s_, H8 * s_)],
                {(0, 0): ('P', 'below left'), (W8 * s_, 0): ('Q', 'below right'), (W8 * s_, H8 * s_): ('R', 'above right'), ((W8 - back8) * s_, H8 * s_): ('S', 'above')},
                [(W8 * s_ / 2, 0, '%d m' % W8, 'below'), (W8 * s_, H8 * s_ / 2, '%d m' % H8, 'right'), (0, H8 * s_ / 2, '', 'left')],
                outline=[(0, 0), (W8 * s_, 0), (W8 * s_, H8 * s_), (0, H8 * s_)])
Q.append(mc(2,
    r'一個長方形運動場長 %d m、闊 %d m（見圖）。一名學生由角落 P 出發，向東跑到 Q，向北跑到 R，再向西跑到 S 點。S 是 R 以西 %d m 的位置（即運動場北邊的中點）。學生由 P 至 S 的位移的大小是多少？' % (W8, H8, back8),
    r'A rectangular sports field is %d m long and %d m wide (see the figure). A student starts at corner P, runs east to Q, north to R and then west to point S, which is %d m west of R (the midpoint of the northern side). What is the magnitude of the displacement of the student from P to S?' % (W8, H8, back8),
    '%s m' % sf(d8), ['%d m' % (W8 + H8 + back8), '%d m' % math.hypot(W8, H8), '%d m' % H8],
    r'S 在 P 以東 $%d-%d=%d$ m、以北 %d m：$\sqrt{%d^2+%d^2}=%s$ m。%d m 是距離；%d m 是 P 到 R 的位移；%d m 只計向北的分量。' % (W8, back8, W8 - back8, H8, W8 - back8, H8, sf(d8), W8 + H8 + back8, math.hypot(W8, H8), H8),
    r'S is $%d-%d=%d$ m east and %d m north of P: $\sqrt{%d^2+%d^2}=%s$ m. %d m is the distance; %d m is the displacement from P to R; %d m is only the northward component.' % (W8, back8, W8 - back8, H8, W8 - back8, H8, sf(d8), W8 + H8 + back8, math.hypot(W8, H8), H8),
    fig=field8('zh')))

# V9 中：哪幅圖正確（圖選項）
let9 = peek()
Q.append(mc(2,
    r'一部航拍機先有向東的位移 $s_1$，再有向北的位移 $s_2$。下列哪一幅圖正確顯示它的合位移 $s$（虛線）？',
    r'A drone makes a displacement $s_1$ to the east and then a displacement $s_2$ to the north. Which diagram correctly shows its resultant displacement $s$ (dashed line)?',
    'A' if let9 == 'A' else ('B' if let9 == 'B' else ('C' if let9 == 'C' else 'D')),
    [x for x in 'ABCD' if x != let9],
    r'向量相加要「頭接尾」：$s_2$ 的尾接在 $s_1$ 的頭，合位移由 $s_1$ 的尾指向 $s_2$ 的頭。虛線方向倒轉的圖表示 $-s$；兩向量尾接尾而連接兩個箭頭的圖表示 $s_1-s_2$；$s_2$ 指向南的圖與題意不符。',
    r'Vectors add "head to tail": the tail of $s_2$ is placed at the head of $s_1$, and the resultant runs from the tail of $s_1$ to the head of $s_2$. The diagram with the dashed arrow reversed shows $-s$; the diagram with the vectors tail to tail and the dashed line joining their heads shows $s_1-s_2$; the diagram with $s_2$ pointing south does not match the question.',
    fig=vecpanels(let9)))

# V10 易：四段
Q.append(mc(1,
    r'一名定向越野參加者先向北走 2.0 km，再向東走 2.0 km，然後向南走 2.0 km，最後向東走 1.0 km。她的位移是',
    r'An orienteer walks 2.0 km north, 2.0 km east, 2.0 km south and finally 1.0 km east. Her displacement is',
    dv('3.0', 'km', 'E'), [dv('7.0', 'km', 'E'), dv(sf(math.hypot(3, 2), 2), 'km', ('東偏北 33.7°', '33.7° north of east')), dv('1.0', 'km', 'E')],
    r'向北和向南的 2.0 km 互相抵消；向東共 $2.0+1.0=3.0$ km。7.0 km 是距離；%s km 是漏減向南的一段；1.0 km 只計最後一段。' % sf(math.hypot(3, 2), 2),
    r'The 2.0 km north and 2.0 km south cancel; total east $=2.0+1.0=3.0$ km. 7.0 km is the distance; %s km forgets the southward leg; 1.0 km counts only the last leg.' % sf(math.hypot(3, 2), 2)))
Q[-1]['opts_zh'] = [o.replace('km 東偏北 33.7°', 'km，東偏北 33.7°') for o in Q[-1]['opts_zh']]
Q[-1]['opts_en'] = [o.replace('km 33.7° north of east', 'km, 33.7° north of east') for o in Q[-1]['opts_en']]
CHECK[-2] = (Q[-1]['opts_zh'], '3.0 km 向東', Q[-1]['answer'])
CHECK[-1] = (Q[-1]['opts_en'], '3.0 km east', Q[-1]['answer'])

# V11 難：返回營地的方向
e11, n11 = 2.5, 1.8
a11 = D(math.atan(e11 / n11))
Q.append(mc(3,
    r'一名行山人士由營地向東走 %s km，再向北走 %s km。她想沿直線直接走回營地，應朝哪個方向走？' % (g(e11), g(n11)),
    r'A hiker walks %s km east from a campsite and then %s km north. She wants to walk straight back to the campsite. In which direction should she walk?' % (g(e11), g(n11)),
    brg('S', 'W', sf(a11)), [brg('S', 'W', sf(90 - a11)), brg('N', 'E', sf(a11)), brg('N', 'E', sf(90 - a11))],
    r'營地在她的西南方：要向南走 %s km、向西走 %s km。由正南量起，$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s^\circ$，即 S%s°W。N%s°E 是營地指向她的方向（相反）；%s° 是把對邊和鄰邊調亂。' % (g(n11), g(e11), g(e11), g(n11), sf(a11), sf(a11), sf(a11), sf(90 - a11)),
    r'The campsite is to her south-west: she must go %s km south and %s km west. Measured from due south, $\tan\theta=\dfrac{%s}{%s}$, $\theta=%s^\circ$, i.e. S%s°W. N%s°E is the direction from the campsite to her (opposite); %s° comes from swapping the opposite and adjacent sides.' % (g(n11), g(e11), g(e11), g(n11), sf(a11), sf(a11), sf(a11), sf(90 - a11))))

# V12 中：比例圖
scl, a12, b12 = 0.5, 3.0, 2.0
lr = math.hypot(a12, b12) / scl
Q.append(mc(2,
    r'一名學生用比例圖求一艘小艇的合位移。小艇先向東划 %s km，再向北划 %s km。比例為 1 cm 代表 %s km。圖中代表合位移的線段應長約' % (g(a12), g(b12), g(scl)),
    r'A student uses a scale drawing to find the resultant displacement of a small boat, which rows %s km east and then %s km north. The scale is 1 cm to %s km. The line representing the resultant displacement in the drawing should be about' % (g(a12), g(b12), g(scl)),
    '%s cm' % sf(lr, 2), ['%s cm' % sf((a12 + b12) / scl, 2), '%s cm' % sf(math.hypot(a12, b12), 2), '%s cm' % sf(math.hypot(a12, b12) * scl, 2)],
    r'合位移 $=\sqrt{%s^2+%s^2}=%s$ km，按比例 $\dfrac{%s}{%s}=%s$ cm。%s cm 是把兩段直接相加；%s cm 忘了比例；%s cm 是把比例乘錯方向。' % (g(a12), g(b12), sf(math.hypot(a12, b12)), sf(math.hypot(a12, b12)), g(scl), sf(lr, 2), sf((a12 + b12) / scl, 2), sf(math.hypot(a12, b12), 2), sf(math.hypot(a12, b12) * scl, 2)),
    r'Resultant $=\sqrt{%s^2+%s^2}=%s$ km, so on the drawing $\dfrac{%s}{%s}=%s$ cm. %s cm adds the legs directly; %s cm ignores the scale; %s cm applies the scale the wrong way.' % (g(a12), g(b12), sf(math.hypot(a12, b12)), sf(math.hypot(a12, b12)), g(scl), sf(lr, 2), sf((a12 + b12) / scl, 2), sf(math.hypot(a12, b12), 2), sf(math.hypot(a12, b12) * scl, 2))))

# V13 中：航拍機 上升後水平
up13, h13 = 35, 84
m13 = math.hypot(up13, h13); a13 = D(math.atan(up13 / h13))
Q.append(mc(2,
    r'一部航拍機由地面豎直上升 %d m，然後水平飛行 %d m。航拍機相對起飛點的位移的大小，以及位移與水平的夾角分別是' % (up13, h13),
    r'A drone rises vertically %d m from the ground and then flies %d m horizontally. The magnitude of its displacement from the take-off point, and the angle between the displacement and the horizontal, are respectively' % (up13, h13),
    two('%d m' % m13, '%s°' % sf(a13)),
    [two('%d m' % (up13 + h13), '%s°' % sf(a13)), two('%d m' % m13, '%s°' % sf(90 - a13)), two('%s m' % sf(math.sqrt(h13 ** 2 - up13 ** 2)), '%s°' % sf(a13))],
    r'$\sqrt{%d^2+%d^2}=%d$ m；$\tan\theta=\dfrac{%d}{%d}$，$\theta=%s^\circ$。%d m 是距離；%s° 是與豎直方向的夾角；%s m 是誤把平方相減。' % (up13, h13, m13, up13, h13, sf(a13), up13 + h13, sf(90 - a13), sf(math.sqrt(h13 ** 2 - up13 ** 2))),
    r'$\sqrt{%d^2+%d^2}=%d$ m; $\tan\theta=\dfrac{%d}{%d}$, $\theta=%s^\circ$. %d m is the distance; %s° is the angle with the vertical; %s m subtracts the squares.' % (up13, h13, m13, up13, h13, sf(a13), up13 + h13, sf(90 - a13), sf(math.sqrt(h13 ** 2 - up13 ** 2)))))
assert m13 == 91

# V14 難：高爾夫兩桿（非垂直）
s1, s2, a14 = 180, 120, 60
E14 = s2 * math.sin(math.radians(a14)); N14 = s1 + s2 * math.cos(math.radians(a14))
m14 = math.hypot(E14, N14)
Q.append(mc(3,
    r'一名高爾夫球手擊球兩次。第一桿使球向正北移動 %d m；第二桿使球沿 N%d°E（北偏東 %d°）方向移動 %d m。球的合位移的大小是多少？' % (s1, a14, a14, s2),
    r'A golfer hits a ball twice. The first stroke moves the ball %d m due north; the second moves it %d m in the direction N%d°E. What is the magnitude of the resultant displacement of the ball?' % (s1, s2, a14),
    '%s m' % sf(m14), ['%d m' % (s1 + s2), '%s m' % sf(math.hypot(s1, s2)), '%s m' % sf(N14)],
    r'第二桿：向東 $%d\sin%d^\circ=%s$ m，向北 $%d\cos%d^\circ=%s$ m。總向北 $=%d+%s=%s$ m。大小 $=\sqrt{%s^2+%s^2}=%s$ m。%d m 是距離；%s m 誤當兩桿互相垂直；%s m 只計向北分量。' % (s2, a14, sf(E14), s2, a14, sf(s2 * 0.5), s1, sf(s2 * 0.5), sf(N14), sf(E14), sf(N14), sf(m14), s1 + s2, sf(math.hypot(s1, s2)), sf(N14)),
    r'Second stroke: east $%d\sin%d^\circ=%s$ m, north $%d\cos%d^\circ=%s$ m. Total north $=%d+%s=%s$ m. Magnitude $=\sqrt{%s^2+%s^2}=%s$ m. %d m is the distance; %s m wrongly treats the strokes as perpendicular; %s m is only the northward component.' % (s2, a14, sf(E14), s2, a14, sf(s2 * 0.5), s1, sf(s2 * 0.5), sf(N14), sf(E14), sf(N14), sf(m14), s1 + s2, sf(math.hypot(s1, s2)), sf(N14))))

# V15 易：控制點坐標
e15, s15 = 300, 400
a15 = D(math.atan(e15 / s15))
Q.append(mc(1,
    r'在一次定向越野活動中，控制點 K 位於起點以東 %d m、以南 %d m。由起點到 K 的位移是' % (e15, s15),
    r'In an orienteering event, control point K is %d m east and %d m south of the start. The displacement from the start to K is' % (e15, s15),
    mag_dir('%d' % math.hypot(e15, s15), 'm', brg('S', 'E', sf(a15))),
    [mag_dir('%d' % (e15 + s15), 'm', brg('S', 'E', sf(a15))), mag_dir('%d' % math.hypot(e15, s15), 'm', brg('S', 'E', sf(90 - a15))), mag_dir('%d' % math.hypot(e15, s15), 'm', brg('N', 'W', sf(a15)))],
    r'大小 $=\sqrt{%d^2+%d^2}=%d$ m；由正南量起，$\tan\theta=\dfrac{%d}{%d}$，$\theta=%s^\circ$，即 S%s°E。%d m 是分量相加；%s° 是對邊和鄰邊調亂；N%s°W 是由 K 指向起點。' % (e15, s15, math.hypot(e15, s15), e15, s15, sf(a15), sf(a15), e15 + s15, sf(90 - a15), sf(a15)),
    r'Magnitude $=\sqrt{%d^2+%d^2}=%d$ m; measured from due south, $\tan\theta=\dfrac{%d}{%d}$, $\theta=%s^\circ$, i.e. S%s°E. %d m adds the components; %s° swaps opposite and adjacent; N%s°W points from K back to the start.' % (e15, s15, math.hypot(e15, s15), e15, s15, sf(a15), sf(a15), e15 + s15, sf(90 - a15), sf(a15))))

# V16 中：三角航線
a16, b16 = 600, 800
c16 = math.hypot(a16, b16)
Q.append(mc(2,
    r'一架測量飛機由機場向正東飛行 %d km，再向正北飛行 %d km，然後沿直線飛回機場。整段航程中，飛機飛過的距離和位移的大小分別是' % (a16, b16),
    r'A survey aircraft flies %d km due east from an airport, then %d km due north, and then flies in a straight line back to the airport. For the whole flight, the distance flown and the magnitude of the displacement are respectively' % (a16, b16),
    two('%d km' % (a16 + b16 + c16), '0'),
    [two('%d km' % (a16 + b16), '0'), two('%d km' % (a16 + b16 + c16), '%d km' % c16), two('%d km' % (2 * (a16 + b16)), '0')],
    r'回程 $=\sqrt{%d^2+%d^2}=%d$ km；距離 $=%d+%d+%d=%d$ km；回到機場，位移為零。%d km 漏了回程；%d km 是回程前的位移；%d km 誤以為沿原路返回。' % (a16, b16, c16, a16, b16, c16, a16 + b16 + c16, a16 + b16, c16, 2 * (a16 + b16)),
    r'Return leg $=\sqrt{%d^2+%d^2}=%d$ km; distance $=%d+%d+%d=%d$ km; back at the airport, so the displacement is zero. %d km misses the return leg; %d km is the displacement before returning; %d km assumes it retraces its route.' % (a16, b16, c16, a16, b16, c16, a16 + b16 + c16, a16 + b16, c16, 2 * (a16 + b16))))

# V17 中：判斷題 向量相加
Q.append(mc(2,
    r'下列哪些關於兩段位移相加的敘述是正確的？\par (1) 把兩段位移的先後次序對調，合位移不變。\par (2) 兩段互相垂直的位移（大小都不為零），其合位移的大小必定大於任何一段的大小。\par (3) 合位移的大小必定小於兩段位移大小之和。',
    r'Which of the following statements about adding two displacements are correct?\par (1) Swapping the order of the two displacements does not change the resultant.\par (2) For two perpendicular displacements (both non-zero), the magnitude of the resultant must be greater than that of either one.\par (3) The magnitude of the resultant must be smaller than the sum of the two magnitudes.',
    st('12'), [st('2'), st('13'), st('123')],
    r'(1) 正確：向量相加次序不影響結果。(2) 正確：$\sqrt{a^2+b^2}$ 大於 $a$ 和 $b$。(3) 錯誤：兩段同方向時，合位移的大小等於兩者之和。',
    r'(1) Correct: the order of vector addition does not matter. (2) Correct: $\sqrt{a^2+b^2}$ is greater than both $a$ and $b$. (3) Wrong: if the two are in the same direction, the resultant equals the sum.'))

# ---------------- vec2d：SQ 10 ----------------
T = 'vec2d'

# SQv1 中：行山方格地圖
u1 = 0.5
pts1 = [(0, 0), (3, 0), (3, 4), (6, 4)]
dB = math.hypot(3, 4) * u1; aB = D(math.atan(3 / 4))
dC = math.hypot(6, 4) * u1; aC = D(math.atan(6 / 4))
def map1(L):
    return grid2(7, 5, [(pts1, 'very thick', None)], {(0, 0): ('O', 'below left'), (3, 0): ('A', 'below right'), (3, 4): ('B', 'above left'), (6, 4): ('C', 'above right')},
                 {'zh': '每個小方格代表 0.5 km × 0.5 km', 'en': 'each small square represents 0.5 km × 0.5 km'}[L])
Q.append(sq(2,
    r'圖中的方格地圖顯示一名行山人士的路線 O → A → B → C。',
    r'The grid map shows the route O → A → B → C of a hiker.',
    [P(1, 1, r'求她走過的總距離。', r'Find the total distance she walks.', r'$(3+4+3)\times0.5=5.0$ km', r'$(3+4+3)\times0.5=5.0$ km', '1A'),
     P(2, 3, r'求她由 O 至 B 的位移（大小和方向）。', r'Find her displacement from O to B (magnitude and direction).',
       r'$\sqrt{1.5^2+2.0^2}=%s$ km（1A）；$\tan\theta=\dfrac{1.5}{2.0}$，方向 N%s°E（北偏東 %s°）（1A）' % (sf(dB, 2), sf(aB), sf(aB)), r'$\sqrt{1.5^2+2.0^2}=%s$ km (1A); $\tan\theta=\dfrac{1.5}{2.0}$, direction N%s°E (1A)' % (sf(dB, 2), sf(aB)), '1A+1A'),
     P(3, 4, r'求她由 O 至 C 的位移（大小和方向）。', r'Find her displacement from O to C (magnitude and direction).',
       r'C 在 O 以東 3.0 km、以北 2.0 km（1M）；大小 $=\sqrt{3.0^2+2.0^2}=%s$ km（1A）；$\tan\theta=\dfrac{3.0}{2.0}$，N%s°E（1A）' % (sf(dC), sf(aC), ), r'C is 3.0 km east and 2.0 km north of O (1M); magnitude $=\sqrt{3.0^2+2.0^2}=%s$ km (1A); $\tan\theta=\dfrac{3.0}{2.0}$, N%s°E (1A)' % (sf(dC), sf(aC)), '1M+1A+1A')],
    fig_zh=map1('zh'), fig_en=map1('en')))

# SQv2 中：航班 P→Q→R（圖）
pq2, qr2 = 450, 600
m2 = math.hypot(pq2, qr2); a2 = D(math.atan(pq2 / qr2))
def fl2(L):
    s_ = 0.005
    return poly([(0, 0), (pq2 * s_, 0), (pq2 * s_, qr2 * s_)], {(0, 0): ('P', 'below left'), (pq2 * s_, 0): ('Q', 'below right'), (pq2 * s_, qr2 * s_): ('R', 'above')},
                [(pq2 * s_ / 2, 0, '%d km' % pq2, 'below'), (pq2 * s_, qr2 * s_ / 2, '%d km' % qr2, 'right')])
Q.append(sq(2,
    r'一架客機由機場 P 向正東飛行 %d km 到達 Q，再向正北飛行 %d km 到達 R（見圖）。' % (pq2, qr2),
    r'An airliner flies %d km due east from airport P to Q, and then %d km due north to R (see the figure).' % (pq2, qr2),
    [P(2, 3, r'求客機由 P 至 R 的位移（大小和方向）。', r'Find the displacement of the airliner from P to R (magnitude and direction).',
       r'$\sqrt{%d^2+%d^2}=%d$ km（1A）；N%s°E（1A）' % (pq2, qr2, m2, sf(a2)), r'$\sqrt{%d^2+%d^2}=%d$ km (1A); N%s°E (1A)' % (pq2, qr2, m2, sf(a2)), '1A+1A'),
     P(2, 2, r'客機其後由 R 沿直線直飛回 P。寫出這段航程的位移。', r'The airliner then flies in a straight line directly from R back to P. Write down the displacement for this leg.',
       r'%d km（1A），S%s°W（南偏西 %s°）（1A）' % (m2, sf(a2), sf(a2)), r'%d km (1A), S%s°W (1A)' % (m2, sf(a2)), '1A+1A'),
     P(1, 1, r'求整段航程 P → Q → R → P 飛過的距離。', r'Find the distance flown for the whole trip P → Q → R → P.', r'$%d+%d+%d=%d$ km' % (pq2, qr2, m2, pq2 + qr2 + m2), r'$%d+%d+%d=%d$ km' % (pq2, qr2, m2, pq2 + qr2 + m2), '1A')],
    fig_zh=fl2('zh'), fig_en=fl2('en')))

# SQv3 中：定向越野控制點（表）
K1 = (240, 320); K2 = (-160, 620)
d1 = math.hypot(*K1); a1 = D(math.atan(K1[0] / K1[1]))
dK = (K2[0] - K1[0], K2[1] - K1[1]); d12 = math.hypot(*dK); a12 = D(math.atan(-dK[0] / dK[1]))
Q.append(sq(2,
    r'在一次定向越野活動中，參加者由起點 O 出發，依次到達控制點 K$_1$ 和 K$_2$。下表列出兩個控制點相對 O 的位置（負值表示在 O 以西）。',
    r'In an orienteering event, a participant starts at O and visits control points K$_1$ and K$_2$ in turn. The table gives the positions of the control points relative to O (negative values mean west of O).',
    [P(2, 3, r'求由 O 到 K$_1$ 的位移（大小和方向）。', r'Find the displacement from O to K$_1$ (magnitude and direction).',
       r'$\sqrt{%d^2+%d^2}=%d$ m（1A）；N%s°E（1A）' % (K1[0], K1[1], d1, sf(a1)), r'$\sqrt{%d^2+%d^2}=%d$ m (1A); N%s°E (1A)' % (K1[0], K1[1], d1, sf(a1)), '1A+1A'),
     P(2, 3, r'求由 K$_1$ 到 K$_2$ 的位移（大小和方向）。', r'Find the displacement from K$_1$ to K$_2$ (magnitude and direction).',
       r'向西 %d m、向北 %d m（1M）；$\sqrt{%d^2+%d^2}=%d$ m，N%s°W（1A）' % (-dK[0], dK[1], -dK[0], dK[1], d12, sf(a12)), r'%d m west and %d m north (1M); $\sqrt{%d^2+%d^2}=%d$ m, N%s°W (1A)' % (-dK[0], dK[1], -dK[0], dK[1], d12, sf(a12)), '1M+1A'),
     P(1, 2, r'參加者說：「我走過的距離是 %d m。」解釋為何她實際走過的距離可能比這個數值大。' % (d1 + d12), r'The participant says, "The distance I travelled was %d m." Explain why the actual distance she travelled may be greater than this.' % (d1 + d12),
       r'%d m 假設每段都沿直線走；實際路徑可能彎曲（繞過樹木、山坡），距離 $\ge$ 位移的大小。' % (d1 + d12), r'%d m assumes each leg is a straight line; the actual path may be curved (around trees or slopes), and distance $\ge$ magnitude of displacement.' % (d1 + d12), '1')],
    **tabs([['控制點', '在 O 以東 / m', '在 O 以北 / m'], ['K$_1$', str(K1[0]), str(K1[1])], ['K$_2$', '$%d$' % K2[0], str(K2[1])]],
           [['Control point', 'East of O / m', 'North of O / m'], ['K$_1$', str(K1[0]), str(K1[1])], ['K$_2$', '$%d$' % K2[0], str(K2[1])]])))

# SQv4 難：比例圖 + 分量
L1v, a4, L2v = 5.0, 40, 3.0
E4 = L1v * math.sin(math.radians(a4)) + L2v; N4 = L1v * math.cos(math.radians(a4))
m4 = math.hypot(E4, N4); b4 = D(math.atan(E4 / N4))
Q.append(sq(3,
    r'一艘帆船由碼頭 O 出發，先沿 N%d°E（北偏東 %d°）航行 %s km，再向正東航行 %s km 到達浮標 B。' % (a4, a4, sf(L1v, 2), sf(L2v, 2)),
    r'A sailing boat leaves pier O. It sails %s km in the direction N%d°E and then %s km due east to buoy B.' % (sf(L1v, 2), a4, sf(L2v, 2)),
    [P(3, 4, r'描述如何用比例圖求帆船由 O 至 B 的位移。', r'Describe how to find the displacement of the boat from O to B using a scale drawing.',
       r'選合適比例（例如 1 cm 代表 0.5 km）並畫出北方向（1）；由 O 畫一條與北方成 %d° 的線，長度按比例代表 %s km，再由線的末端向東畫代表 %s km 的線（頭接尾）（1）；連接 O 與 B，量度線長再按比例換算大小，用量角器量度與北方的夾角（1）' % (a4, sf(L1v, 2), sf(L2v, 2)),
       r'Choose a suitable scale (e.g. 1 cm to 0.5 km) and draw the north direction (1); from O draw a line at %d° to north whose length represents %s km, then from its end draw an eastward line representing %s km (head to tail) (1); join O to B, measure its length and convert using the scale, and measure its angle from north with a protractor (1)' % (a4, sf(L1v, 2), sf(L2v, 2)), '1+1+1'),
     P(3, 4, r'用計算求帆船由 O 至 B 的位移（大小和方向）。', r'By calculation, find the displacement of the boat from O to B (magnitude and direction).',
       r'向東 $=%s\sin%d^\circ+%s=%s$ km，向北 $=%s\cos%d^\circ=%s$ km（1M）；大小 $=\sqrt{%s^2+%s^2}=%s$ km（1A）；$\tan\theta=\dfrac{%s}{%s}$，N%s°E（1A）' % (sf(L1v, 2), a4, sf(L2v, 2), sf(E4), sf(L1v, 2), a4, sf(N4), sf(E4), sf(N4), sf(m4), sf(E4), sf(N4), sf(b4)),
       r'East $=%s\sin%d^\circ+%s=%s$ km, north $=%s\cos%d^\circ=%s$ km (1M); magnitude $=\sqrt{%s^2+%s^2}=%s$ km (1A); $\tan\theta=\dfrac{%s}{%s}$, N%s°E (1A)' % (sf(L1v, 2), a4, sf(L2v, 2), sf(E4), sf(L1v, 2), a4, sf(N4), sf(E4), sf(N4), sf(m4), sf(E4), sf(N4), sf(b4)), '1M+1A+1A')]))

# SQv5 中：航拍機豎直平面（圖）
u5_, h5, d5_ = 30, 72, 12
net = u5_ - d5_
m5 = math.hypot(h5, net); a5 = D(math.atan(net / h5))
def drone5(L):
    s_ = 0.05
    t = {'zh': '地面', 'en': 'ground'}[L]
    f = poly([(0, 0), (0, u5_ * s_), (h5 * s_, u5_ * s_), (h5 * s_, net * s_)],
             {(0, 0): ('O', 'above left'), (h5 * s_, net * s_): ('X', 'below')},
             [(0, u5_ * s_ / 2, '%d m' % u5_, 'left'), (h5 * s_ / 2, u5_ * s_, '%d m' % h5, 'above'), (h5 * s_, (u5_ + net) * s_ / 2, '%d m' % d5_, 'right')], north=False)
    return addto(f, r'\draw[line width=1pt] (-0.6,0) -- (%.2f,0);' % (h5 * s_ + 0.8) + ''.join(r'\draw[gray] (%.2f,-0.18) -- (%.2f,0);' % (x / 4 - 0.6, x / 4 - 0.42) for x in range(int((h5 * s_ + 1.2) * 4))) + r'\node[below right,font=\footnotesize] at (1.2,-0.18) {%s};' % t)
Q.append(sq(2,
    r'一部航拍機由地面 O 點豎直上升 %d m，然後水平向東飛行 %d m，再豎直下降 %d m 到達 X 點（見圖）。' % (u5_, h5, d5_),
    r'A drone rises vertically %d m from point O on the ground, flies %d m horizontally east, and then descends vertically %d m to point X (see the figure).' % (u5_, h5, d5_),
    [P(1, 1, r'求航拍機走過的距離。', r'Find the distance travelled by the drone.', r'$%d+%d+%d=%d$ m' % (u5_, h5, d5_, u5_ + h5 + d5_), r'$%d+%d+%d=%d$ m' % (u5_, h5, d5_, u5_ + h5 + d5_), '1A'),
     P(2, 3, r'求航拍機由 O 至 X 的位移的大小。', r'Find the magnitude of the displacement of the drone from O to X.',
       r'X 在 O 以東 %d m、離地 $%d-%d=%d$ m（1M）；$\sqrt{%d^2+%d^2}=%s$ m（1A）' % (h5, u5_, d5_, net, h5, net, sf(m5)), r'X is %d m east of O and $%d-%d=%d$ m above the ground (1M); $\sqrt{%d^2+%d^2}=%s$ m (1A)' % (h5, u5_, d5_, net, h5, net, sf(m5)), '1M+1A'),
     P(2, 2, r'求位移與水平的夾角。', r'Find the angle between the displacement and the horizontal.',
       r'$\tan\theta=\dfrac{%d}{%d}$（1M），$\theta=%s^\circ$（在水平以上，向東）（1A）' % (net, h5, sf(a5)), r'$\tan\theta=\dfrac{%d}{%d}$ (1M), $\theta=%s^\circ$ (above the horizontal, towards the east) (1A)' % (net, h5, sf(a5)), '1M+1A')],
    fig_zh=drone5('zh'), fig_en=drone5('en')))

# SQv6 中：長方形草地一圈
W6, H6 = 100, 60
mR = math.hypot(W6, H6); aR = D(math.atan(H6 / W6))
def field6(L):
    s_ = 0.035
    return poly([(0, 0), (W6 * s_, 0), (W6 * s_, H6 * s_), (0, H6 * s_), (0, 0)],
                {(0, 0): ('P', 'below left'), (W6 * s_, 0): ('Q', 'below right'), (W6 * s_, H6 * s_): ('R', 'above right'), (0, H6 * s_): ('S', 'above left')},
                [(W6 * s_ / 2, 0, '%d m' % W6, 'below'), (W6 * s_, H6 * s_ / 2, '%d m' % H6, 'right')])
Q.append(sq(2,
    r'一名學生沿一塊長方形草地 PQRS 的邊緣跑步，PQ = %d m（向東），QR = %d m（向北）（見圖）。他由 P 出發，沿 P → Q → R → S → P 跑一圈。' % (W6, H6),
    r'A student runs along the edge of a rectangular lawn PQRS, where PQ = %d m (east) and QR = %d m (north) (see the figure). He starts at P and runs one lap P → Q → R → S → P.' % (W6, H6),
    [P(2, 3, r'求他到達 R 時的位移（大小和方向）。', r'Find his displacement when he reaches R (magnitude and direction).',
       r'$\sqrt{%d^2+%d^2}=%s$ m（1A）；東偏北 %s°（1A）' % (W6, H6, sf(mR), sf(aR)), r'$\sqrt{%d^2+%d^2}=%s$ m (1A); %s° north of east (1A)' % (W6, H6, sf(mR), sf(aR)), '1A+1A'),
     P(1, 1, r'求他到達 S 時的位移。', r'Find his displacement when he reaches S.', r'%d m 向北' % H6, r'%d m north' % H6, '1A'),
     P(1, 1, r'求他到達 S 時走過的距離。', r'Find the distance travelled when he reaches S.', r'$%d+%d+%d=%d$ m' % (W6, H6, W6, 2 * W6 + H6), r'$%d+%d+%d=%d$ m' % (W6, H6, W6, 2 * W6 + H6), '1A'),
     P(1, 2, r'解釋為何在這一圈中，他在 R 時的位移的大小最大。', r'Explain why, during this lap, the magnitude of his displacement is greatest at R.',
       r'R 是長方形中離 P 最遠的點；P 到 R 是對角線，比 P 到邊上任何其他點的直線都長。', r'R is the point of the rectangle farthest from P; PR is the diagonal, longer than the straight line from P to any other point on the edge.', '1')],
    fig_zh=field6('zh'), fig_en=field6('en')))

# SQv7 難：高爾夫兩桿（圖）
s7a, s7b, a7 = 210, 95, 50
W7 = s7b * math.sin(math.radians(a7)); N7 = s7a + s7b * math.cos(math.radians(a7))
m7 = math.hypot(W7, N7); b7 = D(math.atan(W7 / N7))
def golf7(L):
    s_ = 0.016
    x1, y1 = 0, s7a * s_
    x2, y2 = -W7 * s_, N7 * s_
    t = {'zh': '球座 T', 'en': 'tee T'}[L]
    f = poly([(0, 0), (x1, y1), (x2, y2)], {(0, 0): (t, 'below'), (x1, y1): ('A', 'right'), (x2, y2): ('B', 'above left')},
             [(0, y1 / 2, '%d m' % s7a, 'right')], north=True)
    f = addto(f, r'\draw[densely dashed,gray] (0,%.3f) -- (0,%.3f); \draw (0,%.3f) ++(90:0.5) arc (90:%d:0.5); \node[font=\footnotesize] at (%.3f,%.3f) {%d°};' % (y1, y1 + 1.3, y1, 90 + a7, 0.8 * math.cos(math.radians(90 + a7 / 2)), y1 + 0.8 * math.sin(math.radians(90 + a7 / 2)), a7))
    f = addto(f, r'\node[below left,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%d m};' % (x2 / 2, (y1 + y2) / 2, s7b))
    return f
Q.append(sq(3,
    r'一名高爾夫球手由球座 T 擊球。第一桿使球向正北移動 %d m 到達 A；第二桿使球由 A 沿 N%d°W（北偏西 %d°）移動 %d m 到達 B（見圖）。' % (s7a, a7, a7, s7b),
    r'A golfer hits a ball from tee T. The first stroke moves the ball %d m due north to A; the second moves it %d m from A in the direction N%d°W to B (see the figure).' % (s7a, s7b, a7),
    [P(2, 2, r'求第二桿位移向北和向西的分量。', r'Find the northward and westward components of the displacement in the second stroke.',
       r'向北 $=%d\cos%d^\circ=%s$ m（1A）；向西 $=%d\sin%d^\circ=%s$ m（1A）' % (s7b, a7, sf(s7b * math.cos(math.radians(a7))), s7b, a7, sf(W7)), r'North $=%d\cos%d^\circ=%s$ m (1A); west $=%d\sin%d^\circ=%s$ m (1A)' % (s7b, a7, sf(s7b * math.cos(math.radians(a7))), s7b, a7, sf(W7)), '1A+1A'),
     P(2, 3, r'求球由 T 至 B 的位移的大小。', r'Find the magnitude of the displacement of the ball from T to B.',
       r'向北共 $%d+%s=%s$ m（1M）；$\sqrt{%s^2+%s^2}=%s$ m（1A）' % (s7a, sf(s7b * math.cos(math.radians(a7))), sf(N7), sf(N7), sf(W7), sf(m7)), r'Total north $=%d+%s=%s$ m (1M); $\sqrt{%s^2+%s^2}=%s$ m (1A)' % (s7a, sf(s7b * math.cos(math.radians(a7))), sf(N7), sf(N7), sf(W7), sf(m7)), '1M+1A'),
     P(1, 2, r'求這個位移的方向。', r'Find the direction of this displacement.', r'$\tan\theta=\dfrac{%s}{%s}$，N%s°W' % (sf(W7), sf(N7), sf(b7)), r'$\tan\theta=\dfrac{%s}{%s}$, N%s°W' % (sf(W7), sf(N7), sf(b7)), '1A')],
    fig_zh=golf7('zh'), fig_en=golf7('en')))

# SQv8 難：方位角航行
l8a, l8b = 24, 10
m8 = math.hypot(l8a, l8b); ph8 = D(math.atan(l8b / l8a)); bear8 = 300 + ph8
Q.append(sq(3,
    r'一艘漁船由港口出發，先沿方位角 300°（即 N60°W）航行 %d km，再沿方位角 030°（即 N30°E）航行 %d km。' % (l8a, l8b),
    r'A fishing boat leaves a harbour. It sails %d km on a bearing of 300° (i.e. N60°W), and then %d km on a bearing of 030° (i.e. N30°E).' % (l8a, l8b),
    [P(1, 2, r'證明兩段航程互相垂直。', r'Show that the two legs are perpendicular.', r'$360^\circ-300^\circ+30^\circ=90^\circ$，兩個方向相差 90°。', r'$360^\circ-300^\circ+30^\circ=90^\circ$; the two directions differ by 90°.', '1'),
     P(2, 2, r'求漁船的合位移的大小。', r'Find the magnitude of the resultant displacement of the boat.', r'$\sqrt{%d^2+%d^2}$（1M）$=%d$ km（1A）' % (l8a, l8b, m8), r'$\sqrt{%d^2+%d^2}$ (1M) $=%d$ km (1A)' % (l8a, l8b, m8), '1M+1A'),
     P(2, 3, r'求合位移的方位角，並以 N__°W 的形式表示。', r'Find the bearing of the resultant displacement and express it in the form N__°W.',
       r'$\tan\phi=\dfrac{%d}{%d}$，$\phi=%s^\circ$（由第一段順時針偏向北）（1M）；方位角 $=300^\circ+%s^\circ=%s^\circ$，即 N%s°W（1A）' % (l8b, l8a, sf(ph8), sf(ph8), sf(bear8, 4), sf(360 - bear8)),
       r'$\tan\phi=\dfrac{%d}{%d}$, $\phi=%s^\circ$ (clockwise from the first leg, towards north) (1M); bearing $=300^\circ+%s^\circ=%s^\circ$, i.e. N%s°W (1A)' % (l8b, l8a, sf(ph8), sf(ph8), sf(bear8, 4), sf(360 - bear8)), '1M+1A')]))
assert m8 == 26

# SQv9 難：山谷 + 斜坡（圖）
h9, sl9, a9 = 800, 500, 30
H9 = h9 + sl9 * math.cos(math.radians(a9)); V9 = sl9 // 2  # sin30° = 0.5
m9 = math.hypot(H9, V9); b9 = D(math.atan(V9 / H9))
def hill9(L):
    s_ = 0.003
    x1 = h9 * s_; x2 = H9 * s_; y2 = V9 * s_
    t = {'zh': ('山谷', '斜坡'), 'en': ('valley', 'slope')}[L]
    f = PIC + r'\fill[gray!15] (-0.3,0) -- (%.3f,0) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,-0.3) -- (-0.3,-0.3) -- cycle;' % (x1, x2, y2, x2 + 0.5, y2, x2 + 0.5)
    f += arrow_mid(0, 0, x1, 0, 'very thick') + arrow_mid(x1, 0, x2, y2, 'very thick')
    f += r'\fill (0,0) circle (1.9pt) node[above left] {O}; \fill (%.3f,%.3f) circle (1.9pt) node[above] {Y};' % (x2, y2)
    f += r'\node[above] at (%.3f,0) {%d m};' % (x1 / 2, h9) + r'\node[below,font=\footnotesize] at (%.3f,-0.02) {%s};' % (x1 / 2, t[0])
    f += r'\node[above left,inner sep=1pt] at (%.3f,%.3f) {%d m};' % ((x1 + x2) / 2, y2 / 2 + 0.05, sl9)
    f += r'\draw[densely dashed,gray] (%.3f,0) -- (%.3f,0); \draw (%.3f,0) ++(0:0.55) arc (0:%d:0.55); \node[font=\footnotesize] at (%.3f,%.3f) {%d°};' % (x1, x1 + 1.0, x1, a9, x1 + 0.8 * math.cos(math.radians(a9 / 2)), 0.8 * math.sin(math.radians(a9 / 2)), a9)
    f += r'\draw[%s] (%.3f,%.3f) -- ++(0.8,0) node[right,font=\footnotesize] {%s};' % (AR, -0.2, 0.9, {'zh': '東', 'en': 'E'}[L])
    return f + END
Q.append(sq(3,
    r'一名行山人士由 O 點沿一條水平山谷向東走 %d m，然後沿一條筆直的斜坡向東上行 %d m 到達 Y 點。斜坡與水平成 %d°（見圖，圖為豎直平面的側視圖）。' % (h9, sl9, a9),
    r'A hiker walks %d m east along a horizontal valley from point O, and then walks %d m up a straight slope, also towards the east, to point Y. The slope makes %d° with the horizontal (see the figure, a side view in a vertical plane).' % (h9, sl9, a9),
    [P(2, 2, r'求斜坡上那一段位移的水平分量和豎直分量。', r'Find the horizontal and vertical components of the displacement along the slope.',
       r'水平 $=%d\cos%d^\circ=%s$ m（1A）；豎直 $=%d\sin%d^\circ=%d$ m（1A）' % (sl9, a9, sf(sl9 * math.cos(math.radians(a9))), sl9, a9, V9), r'Horizontal $=%d\cos%d^\circ=%s$ m (1A); vertical $=%d\sin%d^\circ=%d$ m (1A)' % (sl9, a9, sf(sl9 * math.cos(math.radians(a9))), sl9, a9, V9), '1A+1A'),
     P(2, 3, r'求行山人士由 O 至 Y 的位移的大小。', r'Find the magnitude of the displacement of the hiker from O to Y.',
       r'水平共 $%d+%s=%s$ m（1M）；$\sqrt{%s^2+%d^2}=%s$ m（1A）' % (h9, sf(sl9 * math.cos(math.radians(a9))), sf(H9, 4), sf(H9, 4), V9, sf(m9)), r'Total horizontal $=%d+%s=%s$ m (1M); $\sqrt{%s^2+%d^2}=%s$ m (1A)' % (h9, sf(sl9 * math.cos(math.radians(a9))), sf(H9, 4), sf(H9, 4), V9, sf(m9)), '1M+1A'),
     P(1, 2, r'求這個位移與水平的夾角。', r'Find the angle between this displacement and the horizontal.', r'$\tan\theta=\dfrac{%d}{%s}$，$\theta=%s^\circ$' % (V9, sf(H9, 4), sf(b9)), r'$\tan\theta=\dfrac{%d}{%s}$, $\theta=%s^\circ$' % (V9, sf(H9, 4), sf(b9)), '1A')],
    fig_zh=hill9('zh'), fig_en=hill9('en')))

# SQv10 中：的士兩條路線（方格）
blk = 150
r1 = [(0, 0), (4, 0), (4, 3)]
r2 = [(0, 0), (2, 0), (2, 4), (4, 4), (4, 3)]
m10 = 5 * blk; a10 = D(math.atan(4 / 3))
def city10(L):
    t = {'zh': ('路線 1', '路線 2', '每個小方格代表一個 150 m × 150 m 的街區'), 'en': ('route 1', 'route 2', 'each small square is a 150 m × 150 m block')}[L]
    return grid2(5, 5, [(r1, 'very thick', ((4.1, 1.0), 'right', t[0])), (r2, 'thick,densely dashed', ((2, 2.4), 'left', t[1]))],
                 {(0, 0): ('X', 'below left'), (4, 3): ('Y', 'right')}, t[2])
Q.append(sq(2,
    r'圖中的方格顯示市區的街道，一輛的士由 X 駛往 Y，可選路線 1（實線）或路線 2（虛線）。',
    r'The grid shows the streets of a city district. A taxi travels from X to Y by either route 1 (solid line) or route 2 (dashed line).',
    [P(2, 2, r'分別求兩條路線的行車距離。', r'Find the travelling distance for each route.',
       r'路線 1：$7\times%d=%d$ m（1A）；路線 2：$9\times%d=%d$ m（1A）' % (blk, 7 * blk, blk, 9 * blk), r'Route 1: $7\times%d=%d$ m (1A); route 2: $9\times%d=%d$ m (1A)' % (blk, 7 * blk, blk, 9 * blk), '1A+1A'),
     P(2, 3, r'求由 X 至 Y 的位移（大小和方向）。', r'Find the displacement from X to Y (magnitude and direction).',
       r'向東 %d m、向北 %d m：$\sqrt{%d^2+%d^2}=%d$ m（1A）；N%s°E（1A）' % (4 * blk, 3 * blk, 4 * blk, 3 * blk, m10, sf(a10)), r'%d m east and %d m north: $\sqrt{%d^2+%d^2}=%d$ m (1A); N%s°E (1A)' % (4 * blk, 3 * blk, 4 * blk, 3 * blk, m10, sf(a10)), '1A+1A'),
     P(1, 2, r'解釋為何兩條路線的位移相同。', r'Explain why the displacements for the two routes are the same.', r'位移只取決於起點和終點的位置，與所走的路徑無關；兩條路線起點和終點相同。', r'Displacement depends only on the start and end positions, not on the path taken; both routes have the same start and end.', '1')],
    fig_zh=city10('zh'), fig_en=city10('en')))


# ---------------- vec2d：S 7 ----------------
a, b = 9.0, 12
Q.append(s(1, 3, 4,
    r'一名行山人士先向南走 %s km，再向西走 %d km。求她的位移（大小和方向）。' % (sf(a, 2), b),
    r'A hiker walks %s km south and then %d km west. Find her displacement (magnitude and direction).' % (sf(a, 2), b),
    r'$\sqrt{%s^2+%d^2}$（1M）$=%d$ km（1A）；$\tan\theta=\dfrac{%d}{%s}$，S%s°W（1A）' % (sf(a, 2), b, math.hypot(a, b), b, sf(a, 2), sf(D(math.atan(b / a)))),
    r'$\sqrt{%s^2+%d^2}$ (1M) $=%d$ km (1A); $\tan\theta=\dfrac{%d}{%s}$, S%s°W (1A)' % (sf(a, 2), b, math.hypot(a, b), b, sf(a, 2), sf(D(math.atan(b / a))))))
dd, a = 7.5, 40
Q.append(s(2, 2, 3,
    r'一艘渡輪相對碼頭的位移是 %s km，方向為 N%d°W（北偏西 %d°）。求渡輪在碼頭以北多遠及以西多遠。' % (sf(dd, 2), a, a),
    r'The displacement of a ferry from its pier is %s km in the direction N%d°W. Find how far north and how far west of the pier the ferry is.' % (sf(dd, 2), a),
    r'以北 $=%s\cos%d^\circ=%s$ km（1A）；以西 $=%s\sin%d^\circ=%s$ km（1A）' % (sf(dd, 2), a, sf(dd * math.cos(math.radians(a))), sf(dd, 2), a, sf(dd * math.sin(math.radians(a)))),
    r'North $=%s\cos%d^\circ=%s$ km (1A); west $=%s\sin%d^\circ=%s$ km (1A)' % (sf(dd, 2), a, sf(dd * math.cos(math.radians(a))), sf(dd, 2), a, sf(dd * math.sin(math.radians(a))))))
a, b = 120, 35
Q.append(s(1, 2, 3,
    r'一部送貨無人機由貨倉向東飛 %d m，再向北飛 %d m。求它的位移的大小。' % (a, b),
    r'A delivery drone flies %d m east from a warehouse and then %d m north. Find the magnitude of its displacement.' % (a, b),
    r'$\sqrt{%d^2+%d^2}$（1M）$=%d$ m（1A）' % (a, b, math.hypot(a, b)), r'$\sqrt{%d^2+%d^2}$ (1M) $=%d$ m (1A)' % (a, b, math.hypot(a, b))))
k = 250
Q.append(s(1, 3, 4,
    r'一架直升機由醫院天台向正北飛 %d km，再向正西飛 %d km。求直升機的位移（大小和方向）。' % (k, k),
    r'A helicopter flies %d km due north from a hospital rooftop and then %d km due west. Find the displacement of the helicopter (magnitude and direction).' % (k, k),
    r'$\sqrt{%d^2+%d^2}$（1M）$=%s$ km（1A）；N45°W（西北方）（1A）' % (k, k, sf(math.sqrt(2) * k)), r'$\sqrt{%d^2+%d^2}$ (1M) $=%s$ km (1A); N45°W (north-west) (1A)' % (k, k, sf(math.sqrt(2) * k))))
Q.append(s(2, 3, 4,
    r'一名行山人士先向北走 1.5 km，再向東走 2.0 km，然後向南走 3.5 km。求她的位移（大小和方向）。',
    r'A hiker walks 1.5 km north, then 2.0 km east, then 3.5 km south. Find her displacement (magnitude and direction).',
    r'淨向南 $3.5-1.5=2.0$ km，向東 2.0 km（1M）；$\sqrt{2.0^2+2.0^2}=%s$ km（1A）；S45°E（東南方）（1A）' % sf(math.sqrt(8)),
    r'Net south $3.5-1.5=2.0$ km, east 2.0 km (1M); $\sqrt{2.0^2+2.0^2}=%s$ km (1A); S45°E (south-east) (1A)' % sf(math.sqrt(8))))
Q.append(s(1, 2, 2,
    r'一名學生用比例圖求一艘船的位移，比例為 1 cm 代表 2 km。她量得代表合位移的線段長 6.3 cm。合位移的大小是多少？',
    r'A student finds the displacement of a ship with a scale drawing using a scale of 1 cm to 2 km. The line representing the resultant displacement measures 6.3 cm. What is the magnitude of the resultant displacement?',
    r'$6.3\times2$（1M）$=12.6$ km，約 13 km（1A）', r'$6.3\times2$ (1M) $=12.6$ km, about 13 km (1A)'))
a, b = 90, 40
Q.append(s(1, 2, 3,
    r'一名跑手沿一個長方形球場的邊緣，由一角向東跑 %d m，再向北跑 %d m。求他的位移的大小。' % (a, b),
    r'A runner runs along the edge of a rectangular pitch: %d m east from one corner and then %d m north. Find the magnitude of his displacement.' % (a, b),
    r'$\sqrt{%d^2+%d^2}$（1M）$=%s$ m（1A）' % (a, b, sf(math.hypot(a, b))), r'$\sqrt{%d^2+%d^2}$ (1M) $=%s$ m (1A)' % (a, b, sf(math.hypot(a, b)))))

# =====================================================================
# 速率與速度 speed：MC 16
T = 'speed'

# P1 易：100 m → km/h
v1 = 100 / 12.5
Q.append(mc(1,
    r'一名短跑運動員用 12.5 s 跑完 100 m。他的平均速率是多少？',
    r'A sprinter runs 100 m in 12.5 s. What is his average speed?',
    u(sf(v1 * 3.6), KH), [u(sf(v1 / 3.6), KH), u(sf(v1 * 60 / 1000, 2), KH), u(sf(v1), KH)],
    r'$v=\dfrac{100}{12.5}=8.00%s=8.00\times3.6=%s%s$。%s 是除以 3.6（換算方向錯）；%s 是把每秒當作每分鐘；%s 只是 m s$^{-1}$ 的數值配錯單位。' % (MSm, sf(v1 * 3.6), KHm, u(sf(v1 / 3.6), KH), u(sf(v1 * 60 / 1000, 2), KH), u(sf(v1), KH)),
    r'$v=\dfrac{100}{12.5}=8.00%s=8.00\times3.6=%s%s$. %s divides by 3.6 (wrong way); %s treats seconds as minutes; %s is the m s$^{-1}$ value with the wrong unit.' % (MSm, sf(v1 * 3.6), KHm, u(sf(v1 / 3.6), KH), u(sf(v1 * 60 / 1000, 2), KH), u(sf(v1), KH))))

# P2 易：航班平均速率
d2, t2 = 1350, 2.25
Q.append(mc(1,
    r'一架客機用 2 小時 15 分鐘飛行了 %d km。客機的平均速率是多少？' % d2,
    r'An airliner flies %d km in 2 hours 15 minutes. What is its average speed?' % d2,
    u('%d' % (d2 / t2), KH), [u(sf(d2 / 2.15), KH), u(sf(d2 / 2.15 / 3.6), MS), u('%d' % (d2 / 2), KH)],
    r'2 小時 15 分鐘 $=2.25$ h，$v=\dfrac{%d}{2.25}=%d%s$。%s 是把 2 小時 15 分鐘寫成 2.15 h；%s 再錯誤換算；%s 漏了 15 分鐘。' % (d2, d2 / t2, KHm, u(sf(d2 / 2.15), KH), u(sf(d2 / 2.15 / 3.6), MS), u('%d' % (d2 / 2), KH)),
    r'2 h 15 min $=2.25$ h, $v=\dfrac{%d}{2.25}=%d%s$. %s writes 2 h 15 min as 2.15 h; %s converts that wrong value; %s ignores the 15 minutes.' % (d2, d2 / t2, KHm, u(sf(d2 / 2.15), KH), u(sf(d2 / 2.15 / 3.6), MS), u('%d' % (d2 / 2), KH))))

# P3 中：上山下山
L3, vu, vd = 3.0, 2.0, 6.0
vav = 2 * L3 / (L3 / vu + L3 / vd)
Q.append(mc(2,
    r'一名行山人士沿一條 %s km 長的山徑以平均速率 %s %s 上山，然後沿原路以平均速率 %s %s 下山回到起點。就整段來回行程而言，她的平均速率和平均速度的大小分別是' % (sf(L3, 2), sf(vu, 2), KH, sf(vd, 2), KH),
    r'A hiker walks up a %s km trail at an average speed of %s %s and then returns down the same trail to the start at an average speed of %s %s. For the whole round trip, her average speed and the magnitude of her average velocity are respectively' % (sf(L3, 2), sf(vu, 2), KH, sf(vd, 2), KH),
    pair(sf(vav, 2), '0', KH), [pair(sf((vu + vd) / 2, 2), '0', KH), pair(sf(vav, 2), sf(vav, 2), KH), pair(sf((vu + vd) / 2, 2), sf((vu + vd) / 2, 2), KH)],
    r'上山 $\dfrac{3.0}{2.0}=1.5$ h，下山 $\dfrac{3.0}{6.0}=0.5$ h；平均速率 $=\dfrac{6.0}{2.0}=%s%s$。回到起點，平均速度為零。%s 是把兩個速率直接平均（錯誤）；平均速度不等於平均速率。' % (sf(vav, 2), KHm, u(sf((vu + vd) / 2, 2), KH)),
    r'Up: $\dfrac{3.0}{2.0}=1.5$ h, down: $\dfrac{3.0}{6.0}=0.5$ h; average speed $=\dfrac{6.0}{2.0}=%s%s$. She returns to the start, so the average velocity is zero. %s is the simple mean of the two speeds (wrong); average velocity is not average speed.' % (sf(vav, 2), KHm, u(sf((vu + vd) / 2, 2), KH))))

# P4 易：400 m 一圈
t4 = 64
Q.append(mc(1,
    r'一名運動員用 %d s 沿 400 m 跑道跑了剛好一圈，回到起點。她的平均速率和平均速度的大小分別是' % t4,
    r'An athlete runs exactly one lap of a 400 m track in %d s and returns to the starting point. Her average speed and the magnitude of her average velocity are respectively' % t4,
    pair(sf(400 / t4), '0', MS), [pair('0', sf(400 / t4), MS), pair(sf(400 / t4), sf(400 / t4), MS), pair(sf(200 / t4), '0', MS)],
    r'平均速率 $=\dfrac{400}{%d}=%s%s$；位移為零，平均速度為零。%s 只用了半圈。' % (t4, sf(400 / t4), MSm, u(sf(200 / t4), MS)),
    r'Average speed $=\dfrac{400}{%d}=%s%s$; the displacement is zero, so the average velocity is zero. %s uses only half a lap.' % (t4, sf(400 / t4), MSm, u(sf(200 / t4), MS))))

# P5 中：圓形跑道半圈
r5, t5 = 30, 12
Q.append(mc(2,
    r'一名跑手用 %d s 沿半徑 %d m 的圓形跑道跑了半圈。他的平均速率和平均速度的大小分別是' % (t5, r5),
    r'A runner runs half a lap of a circular track of radius %d m in %d s. His average speed and the magnitude of his average velocity are respectively' % (r5, t5),
    pair(sf(math.pi * r5 / t5), sf(2 * r5 / t5, 2), MS),
    [pair(sf(2 * r5 / t5, 2), sf(math.pi * r5 / t5), MS), pair(sf(2 * math.pi * r5 / t5), sf(2 * r5 / t5, 2), MS), pair(sf(math.pi * r5 / t5), sf(r5 / t5, 2), MS)],
    r'距離 $=\pi(%d)=%s$ m，平均速率 $=%s%s$；位移 $=2(%d)=%d$ m，平均速度 $=\dfrac{%d}{%d}=%s%s$。%s 用了整個圓周；%s 把位移當作半徑。' % (r5, sf(math.pi * r5), sf(math.pi * r5 / t5), MSm, r5, 2 * r5, 2 * r5, t5, sf(2 * r5 / t5, 2), MSm, u(sf(2 * math.pi * r5 / t5), MS), u(sf(r5 / t5, 2), MS)),
    r'Distance $=\pi(%d)=%s$ m, average speed $=%s%s$; displacement $=2(%d)=%d$ m, average velocity $=\dfrac{%d}{%d}=%s%s$. %s uses the whole circumference; %s takes the displacement as the radius.' % (r5, sf(math.pi * r5), sf(math.pi * r5 / t5), MSm, r5, 2 * r5, 2 * r5, t5, sf(2 * r5 / t5, 2), MSm, u(sf(2 * math.pi * r5 / t5), MS), u(sf(r5 / t5, 2), MS))))

# P6 中：航班轉機
a6, ta6, w6, b6, tb6 = 900, 1.5, 1.0, 1200, 2.5
good = (a6 + b6) / (ta6 + w6 + tb6)
Q.append(mc(2,
    r'一架貨機由城市甲飛往城市乙，%s h 內飛行 %d km；在乙停留 %s h 卸貨後，再用 %s h 飛行 %d km 到達城市丙。由甲出發至到達丙，貨機的平均速率是多少？' % (sf(ta6, 2), a6, sf(w6, 2), sf(tb6, 2), b6),
    r'A cargo plane flies %d km from city P to city Q in %s h. After a %s h stop at Q for unloading, it flies %d km to city R in %s h. What is the average speed of the plane from leaving P to arriving at R?' % (a6, sf(ta6, 2), sf(w6, 2), b6, sf(tb6, 2)),
    u('%d' % good, KH), [u('%d' % ((a6 + b6) / (ta6 + tb6)), KH), u('%d' % ((a6 / ta6 + b6 / tb6) / 2), KH), u(sf((a6 / ta6 + b6 / tb6 + 0) / 3), KH)],
    r'總距離 $=%d$ km，總時間 $=%s+%s+%s=%s$ h（包括停留），平均速率 $=\dfrac{%d}{%s}=%d%s$。%s 漏了停留時間；%s 是把兩段速率直接平均；%s 是把停留當作速率為零的一段再「平均三個速率」。' % (a6 + b6, g(ta6), g(w6), g(tb6), g(ta6 + w6 + tb6), a6 + b6, g(ta6 + w6 + tb6), good, KHm, u('%d' % ((a6 + b6) / (ta6 + tb6)), KH), u('%d' % ((a6 / ta6 + b6 / tb6) / 2), KH), u(sf((a6 / ta6 + b6 / tb6) / 3), KH)),
    r'Total distance $=%d$ km, total time $=%s+%s+%s=%s$ h (including the stop), average speed $=\dfrac{%d}{%s}=%d%s$. %s ignores the stop; %s is the simple mean of the two speeds; %s "averages three speeds" with the stop counted as zero speed.' % (a6 + b6, g(ta6), g(w6), g(tb6), g(ta6 + w6 + tb6), a6 + b6, g(ta6 + w6 + tb6), good, KHm, u('%d' % ((a6 + b6) / (ta6 + tb6)), KH), u('%d' % ((a6 / ta6 + b6 / tb6) / 2), KH), u(sf((a6 / ta6 + b6 / tb6) / 3), KH))))
assert good == 420

# P7 易：車速錶
Q.append(mc(1,
    r'一輛旅遊巴士的車速錶某一刻顯示「70 km/h」。這個讀數表示巴士',
    "At a certain moment, the speedometer of a coach reads \"70 km/h\". This reading shows the coach's",
    ('在那一刻的瞬時速率', 'instantaneous speed at that moment'),
    [('在整段行程的平均速率', 'average speed for the whole journey'), ('在那一刻的速度（包括方向）', 'velocity (including direction) at that moment'),
     ('在那一小時內走過的距離必定是 70 km', 'distance travelled in that hour, which must be 70 km')],
    r'車速錶顯示當刻的速率（瞬時速率），不包括方向，所以不是速度；它也不是平均速率，不能推斷之後一小時剛好走 70 km。',
    r'A speedometer shows the speed at that instant (instantaneous speed). It gives no direction, so it is not velocity; nor is it the average speed, and we cannot conclude that exactly 70 km is covered in the next hour.'))

# P8 中：半馬拉松完成時間
d8, v8 = 21.1, 12.0
t8 = d8 / v8
mins = t8 * 60
Q.append(mc(2,
    r'一名跑手估計自己可以平均速率 %s %s 跑完 %s km 的半馬拉松。他大約需要多少時間？' % (sf(v8), KH, sf(d8)),
    r'A runner estimates that he can complete a %s km half marathon at an average speed of %s %s. About how long will he take?' % (sf(d8), sf(v8), KH),
    ('1 小時 %d 分鐘' % round(mins - 60), '1 h %d min' % round(mins - 60)),
    [('1 小時 %d 分鐘' % 76, '1 h %d min' % 76), ('2 小時 %d 分鐘' % round(d8 / 10 * 60 - 120), '2 h %d min' % round(d8 / 10 * 60 - 120)), ('%d 分鐘' % round(v8 / d8 * 60), '%d min' % round(v8 / d8 * 60))],
    r'$t=\dfrac{%s}{%s}=%s$ h；$0.%s\ldots\times60\approx%d$ 分鐘，即約 1 小時 %d 分鐘。「1 小時 76 分鐘」是把 1.76 h 誤讀為 1 小時 76 分鐘；「%d 分鐘」是把速率除以距離。' % (sf(d8), sf(v8), sf(t8), sf(t8)[2:], round(mins - 60), round(mins - 60), round(v8 / d8 * 60)),
    r'$t=\dfrac{%s}{%s}=%s$ h; $0.%s\ldots\times60\approx%d$ min, i.e. about 1 h %d min. "1 h 76 min" misreads 1.76 h; "%d min" divides speed by distance.' % (sf(d8), sf(v8), sf(t8), sf(t8)[2:], round(mins - 60), round(mins - 60), round(v8 / d8 * 60))))
assert round(mins - 60) == 46
# 第三個錯誤選項（2 小時多）來自用 10 km/h 計算
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('即約 1 小時 %d 分鐘。' % 46, '即約 1 小時 46 分鐘。「2 小時 7 分鐘」是誤用 10 %s 計算；' % KH)
Q[-1]['why_en'] = Q[-1]['why_en'].replace('i.e. about 1 h 46 min.', 'i.e. about 1 h 46 min. "2 h 7 min" wrongly uses 10 %s;' % KH)
assert round(d8 / 10 * 60 - 120) == 7

# P9 難：距離分段
f1, va, vb = 2 / 3, 4.0, 6.0
v9 = 1 / (f1 / va + (1 - f1) / vb)
Q.append(mc(3,
    r'一名越野跑手以 %s %s 跑完全程的首三分之二距離，再以 %s %s 跑完餘下的三分之一距離。他在全程的平均速率是多少？' % (sf(va, 2), MS, sf(vb, 2), MS),
    r'A cross-country runner runs the first two-thirds of the distance at %s %s and the remaining one-third at %s %s. What is his average speed for the whole race?' % (sf(va, 2), MS, sf(vb, 2), MS),
    u(sf(v9, 2), MS), [u(sf((va + vb) / 2, 2), MS), u(sf(f1 * va + (1 - f1) * vb), MS), u(sf((1 - f1) * va + f1 * vb), MS)],
    r'設全程 $3d$：時間 $=\dfrac{2d}{4.0}+\dfrac{d}{6.0}=\dfrac{2d}{3}$，平均速率 $=\dfrac{3d}{2d/3}=%s%s$。%s 是直接平均；%s 是按距離加權平均速率（只有按時間加權才對）；%s 把比例倒轉。' % (sf(v9, 2), MSm, u(sf((va + vb) / 2, 2), MS), u(sf(f1 * va + (1 - f1) * vb), MS), u(sf((1 - f1) * va + f1 * vb), MS)),
    r'Let the whole distance be $3d$: time $=\dfrac{2d}{4.0}+\dfrac{d}{6.0}=\dfrac{2d}{3}$, average speed $=\dfrac{3d}{2d/3}=%s%s$. %s is the simple mean; %s weights the speeds by distance (only weighting by time is valid); %s swaps the fractions.' % (sf(v9, 2), MSm, u(sf((va + vb) / 2, 2), MS), u(sf(f1 * va + (1 - f1) * vb), MS), u(sf((1 - f1) * va + f1 * vb), MS))))

# P10 難：跑道上追及
v1_, v2_ = 6.0, 5.0
tc = 400 / (v1_ - v2_)
Q.append(mc(3,
    r'甲、乙兩名跑手同時由 400 m 跑道上的同一點出發，沿同一方向跑步，速率分別保持在 %s %s 和 %s %s。甲第一次追上乙（即比乙多跑一圈）需時多少？' % (sf(v1_, 2), MS, sf(v2_, 2), MS),
    r'Runners A and B start at the same point on a 400 m track at the same time and run in the same direction at constant speeds of %s %s and %s %s respectively. How long does it take for A to catch up with B for the first time (i.e. to be one lap ahead)?' % (sf(v1_, 2), MS, sf(v2_, 2), MS),
    '%d s' % tc, ['%s s' % sf(400 / v1_, 2), '%s s' % sf(400 / (v1_ + v2_), 2), '%s s' % sf(400 / v2_, 2)],
    r'甲每秒比乙多跑 $%s-%s=1.0$ m，要多跑 400 m：$t=\dfrac{400}{1.0}=%d$ s。%s s 是甲跑一圈的時間；%s s 誤把速率相加（相向而行的情況）；%s s 是乙跑一圈的時間。' % (sf(v1_, 2), sf(v2_, 2), tc, sf(400 / v1_, 2), sf(400 / (v1_ + v2_), 2), sf(400 / v2_, 2)),
    r'A gains $%s-%s=1.0$ m every second and must gain 400 m: $t=\dfrac{400}{1.0}=%d$ s. %s s is the time for A to run one lap; %s s adds the speeds (as if running towards each other); %s s is the time for B to run one lap.' % (sf(v1_, 2), sf(v2_, 2), tc, sf(400 / v1_, 2), sf(400 / (v1_ + v2_), 2), sf(400 / v2_, 2))))

# P11 中：判斷題
Q.append(mc(2,
    r'下列哪些敘述是正確的？\par (1) 物體在某段時間內的平均速率必定大於或等於其平均速度的大小。\par (2) 速率保持不變的物體，其速度也必定保持不變。\par (3) 汽車的車速錶顯示的是瞬時速率。',
    r'Which of the following statements are correct?\par (1) For any time interval, the average speed of an object must be greater than or equal to the magnitude of its average velocity.\par (2) If the speed of an object is constant, its velocity must also be constant.\par (3) The speedometer of a car shows its instantaneous speed.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 正確：距離 $\ge$ 位移的大小，時間相同。(2) 錯誤：例如在圓形跑道上以恆定速率跑步，方向一直改變，速度也在改變。(3) 正確。',
    r'(1) Correct: distance $\ge$ magnitude of displacement for the same time. (2) Wrong: e.g. running round a circular track at constant speed, the direction keeps changing, so the velocity changes. (3) Correct.'))

# P12 易：km/h → m/s
v12 = 90
Q.append(mc(1,
    r'一列城際列車以 %d %s 行駛。這個速率相等於' % (v12, KH),
    r'An intercity train travels at %d %s. This speed is equal to' % (v12, KH),
    u('%d' % (v12 / 3.6), MS), [u(sf(v12 * 3.6), MS), u(sf(v12 / 60, 2), MS), u('%d' % (v12 * 1000 / 60), MS)],
    r'$%d%s=\dfrac{%d\times1000\text{ m}}{3600\text{ s}}=%d%s$。%s 是乘了 3.6；%s 是只除以 60；%s 是把小時當作分鐘。' % (v12, KHm, v12, v12 / 3.6, MSm, u(sf(v12 * 3.6), MS), u(sf(v12 / 60, 2), MS), u('%d' % (v12 * 1000 / 60), MS)),
    r'$%d%s=\dfrac{%d\times1000\text{ m}}{3600\text{ s}}=%d%s$. %s multiplies by 3.6; %s only divides by 60; %s treats hours as minutes.' % (v12, KHm, v12, v12 / 3.6, MSm, u(sf(v12 * 3.6), MS), u(sf(v12 / 60, 2), MS), u('%d' % (v12 * 1000 / 60), MS))))

# P13 難：由平均速率逆推回程速率
L13, vo, rest, vavg = 6.0, 4.0, 0.5, 2.4
tt = 2 * L13 / vavg; tb13 = tt - L13 / vo - rest; vb13 = L13 / tb13
wrong_norest = L13 / (tt - L13 / vo)
Q.append(mc(3,
    r'一名行山人士由起點沿一條 %s km 長的山徑以 %s %s 走到山頂，在山頂休息 30 分鐘，然後沿原路走回起點。若他在整段行程（包括休息）的平均速率是 %s %s，他下山時的平均速率是多少？' % (sf(L13, 2), sf(vo, 2), KH, sf(vavg, 2), KH),
    r'A hiker walks along a %s km trail from the start to a peak at %s %s, rests at the peak for 30 minutes, and then walks back to the start along the same trail. If his average speed for the whole trip (including the rest) is %s %s, what is his average speed on the way down?' % (sf(L13, 2), sf(vo, 2), KH, sf(vavg, 2), KH),
    u(sf(vb13, 2), KH), [u(sf(wrong_norest, 2), KH), u(sf(2 * vavg - vo, 2), KH), u(sf(vavg, 2), KH)],
    r'總時間 $=\dfrac{12}{%s}=%s$ h；上山 $\dfrac{%s}{%s}=1.5$ h，休息 0.5 h，下山 $=%s-1.5-0.5=%s$ h，速率 $=\dfrac{%s}{%s}=%s%s$。%s 漏了休息時間；%s 是誤以為平均速率是兩個速率的平均；%s 只是全程的平均速率。' % (sf(vavg, 2), sf(tt, 2), sf(L13, 2), sf(vo, 2), sf(tt, 2), sf(tb13, 2), sf(L13, 2), sf(tb13, 2), sf(vb13, 2), KHm, u(sf(wrong_norest, 2), KH), u(sf(2 * vavg - vo, 2), KH), u(sf(vavg, 2), KH)),
    r'Total time $=\dfrac{12}{%s}=%s$ h; up: $\dfrac{%s}{%s}=1.5$ h, rest 0.5 h, so down $=%s-1.5-0.5=%s$ h and speed $=\dfrac{%s}{%s}=%s%s$. %s ignores the rest; %s assumes the average speed is the mean of the two speeds; %s is just the overall average speed.' % (sf(vavg, 2), sf(tt, 2), sf(L13, 2), sf(vo, 2), sf(tt, 2), sf(tb13, 2), sf(L13, 2), sf(tb13, 2), sf(vb13, 2), KHm, u(sf(wrong_norest, 2), KH), u(sf(2 * vavg - vo, 2), KH), u(sf(vavg, 2), KH))))

# P14 中：列車駛過月台
Lt, tpost, Lp14 = 160, 8.0, 240
v14 = Lt / tpost; t14 = (Lt + Lp14) / v14
Q.append(mc(2,
    r'一列長 %d m 的列車以恆定速率行駛，車頭到車尾駛過路旁一根訊號燈柱需時 %s s。這列列車由車頭到達一個長 %d m 的月台起點，至車尾離開月台末端，需時多少？' % (Lt, sf(tpost, 2), Lp14),
    r'A train %d m long moves at constant speed and takes %s s to pass a signal post by the track (from its front to its rear). How long does it take from the moment its front reaches the start of a %d m platform until its rear leaves the end of the platform?' % (Lt, sf(tpost, 2), Lp14),
    '%d s' % t14, ['%d s' % (Lp14 / v14), '%s s' % sf(tpost, 2), '%d s' % ((Lp14 - Lt) / v14)],
    r'速率 $=\dfrac{%d}{%s}=%d%s$。列車要走過「月台長度 + 列車長度」$=%d$ m：$t=\dfrac{%d}{%d}=%d$ s。%d s 漏了列車本身的長度；%d s 是把月台長度減去列車長度。' % (Lt, sf(tpost, 2), v14, MSm, Lt + Lp14, Lt + Lp14, v14, t14, Lp14 / v14, (Lp14 - Lt) / v14),
    r'Speed $=\dfrac{%d}{%s}=%d%s$. The train must travel "platform length + train length" $=%d$ m: $t=\dfrac{%d}{%d}=%d$ s. %d s ignores the length of the train; %d s subtracts the train length from the platform length.' % (Lt, sf(tpost, 2), v14, MSm, Lt + Lp14, Lt + Lp14, v14, t14, Lp14 / v14, (Lp14 - Lt) / v14)))

# P15 中：比較速率
cands = [('28 %s' % MS, 28 * 3.6), ('100 %s' % KH, 100.0), ('1.6 km min$^{-1}$', 1.6 * 60), ('1700 m min$^{-1}$', 1.7 * 60)]
best = max(cands, key=lambda c: c[1])
Q.append(mc(2,
    r'下列哪一個速率最大？',
    r'Which of the following speeds is the greatest?',
    best[0], [c[0] for c in cands if c is not best],
    r'全部換成 %s：28 %s $=%s$；100；1.6 km min$^{-1}=%s$；1700 m min$^{-1}=%s$。所以 1700 m min$^{-1}$ 最大。只看數值大小或忘了換算單位會選錯。' % (KH, MS, sf(28 * 3.6, 4), g(1.6 * 60), g(1.7 * 60)),
    r'Convert all to %s: 28 %s $=%s$; 100; 1.6 km min$^{-1}=%s$; 1700 m min$^{-1}=%s$. So 1700 m min$^{-1}$ is the greatest. Comparing the numbers without converting units leads to the wrong choice.' % (KH, MS, sf(28 * 3.6, 4), g(1.6 * 60), g(1.7 * 60))))

# P16 中：航班 二維平均速度
e16, te, n16, tn = 300, 0.5, 400, 0.75
T16 = te + tn
Q.append(mc(2,
    r'一架飛機用 30 分鐘向正東飛行 %d km，再用 45 分鐘向正北飛行 %d km。飛機在這 75 分鐘內的平均速率和平均速度的大小分別是' % (e16, n16),
    r'An aircraft flies %d km due east in 30 minutes and then %d km due north in 45 minutes. Its average speed and the magnitude of its average velocity during these 75 minutes are respectively' % (e16, n16),
    pair('%d' % ((e16 + n16) / T16), '%d' % (math.hypot(e16, n16) / T16), KH),
    [pair('%d' % (math.hypot(e16, n16) / T16), '%d' % ((e16 + n16) / T16), KH), pair('%d' % ((e16 + n16) / T16), '%d' % ((e16 + n16) / T16), KH),
     pair('%s' % sf((e16 + n16) / 1.75), '%s' % sf(math.hypot(e16, n16) / 1.75), KH)],
    r'距離 $=%d$ km，位移 $=\sqrt{%d^2+%d^2}=%d$ km，時間 $=1.25$ h。平均速率 $=\dfrac{%d}{1.25}=%d%s$；平均速度 $=\dfrac{%d}{1.25}=%d%s$。兩者倒轉、把平均速度也用距離計算，或把 75 分鐘當作 1.75 h 都錯。' % (e16 + n16, e16, n16, math.hypot(e16, n16), e16 + n16, (e16 + n16) / T16, KHm, math.hypot(e16, n16), math.hypot(e16, n16) / T16, KHm),
    r'Distance $=%d$ km, displacement $=\sqrt{%d^2+%d^2}=%d$ km, time $=1.25$ h. Average speed $=\dfrac{%d}{1.25}=%d%s$; average velocity $=\dfrac{%d}{1.25}=%d%s$. Swapping them, using the distance for velocity too, or taking 75 min as 1.75 h are wrong.' % (e16 + n16, e16, n16, math.hypot(e16, n16), e16 + n16, (e16 + n16) / T16, KHm, math.hypot(e16, n16), math.hypot(e16, n16) / T16, KHm)))

# ---------------- speed：SQ 10 ----------------
T = 'speed'

# SQp1 中：400 m 分段時間（表）
cum = [0, 12.4, 24.6, 37.8, 52.0]
seg = [b - a for a, b in zip(cum[:-1], cum[1:])]
Q.append(sq(2,
    r'一名運動員在 400 m 跑道上跑 400 m 賽（剛好一圈）。下表記錄她跑到不同距離時的時間。',
    r'An athlete runs a 400 m race (exactly one lap) on a 400 m track. The table records the time when she reaches different distances.',
    [P(1, 1, r'求她在首 100 m 的平均速率。', r'Find her average speed in the first 100 m.', r'$\dfrac{100}{12.4}=%s%s$' % (sf(100 / seg[0]), MSm), r'$\dfrac{100}{12.4}=%s%s$' % (sf(100 / seg[0]), MSm), '1A'),
     P(2, 3, r'哪一段 100 m 她跑得最慢？求該段的平均速率。', r'In which 100 m section was she slowest? Find her average speed in that section.',
       r'最後 100 m（300 m 至 400 m），用時 $52.0-37.8=%s$ s（1A）；$\dfrac{100}{%s}=%s%s$（1A）' % (sf(seg[3]), sf(seg[3]), sf(100 / seg[3]), MSm), r'The last 100 m (300 m to 400 m), taking $52.0-37.8=%s$ s (1A); $\dfrac{100}{%s}=%s%s$ (1A)' % (sf(seg[3]), sf(seg[3]), sf(100 / seg[3]), MSm), '1A+1A'),
     P(1, 1, r'求她在全程的平均速率。', r'Find her average speed for the whole race.', r'$\dfrac{400}{52.0}=%s%s$' % (sf(400 / 52), MSm), r'$\dfrac{400}{52.0}=%s%s$' % (sf(400 / 52), MSm), '1A'),
     P(1, 1, r'她在全程的平均速度是多少？', r'What is her average velocity for the whole race?', r'0（回到起點，位移為零）', r'0 (back at the start, zero displacement)', '1A')],
    **tabs([['距離 / m', '0', '100', '200', '300', '400'], ['時間 / s'] + [sf(c) if c else '0' for c in cum]],
           [['Distance / m', '0', '100', '200', '300', '400'], ['Time / s'] + [sf(c) if c else '0' for c in cum]])))

# SQp2 中：行山行程（表）
legs = [(4.2, 1.2), (3.0, 1.5), (5.8, 1.3)]
rest2 = 0.5
Dt = sum(l[0] for l in legs); Tt = sum(l[1] for l in legs) + rest2
sp = [l[0] / l[1] for l in legs]
Q.append(sq(2,
    r'一隊學生參加行山活動，行程分三段，第一段與第二段之間休息了 %s h。下表列出各段的距離和所需時間。' % sf(rest2, 1),
    r'A group of students goes hiking. The route has three sections, with a %s h rest between sections 1 and 2. The table shows the distance and time for each section.' % sf(rest2, 1),
    [P(1, 1, r'求第二段的平均速率。', r'Find the average speed for section 2.', r'$\dfrac{3.0}{1.5}=2.0%s$' % KHm, r'$\dfrac{3.0}{1.5}=2.0%s$' % KHm, '1A'),
     P(2, 2, r'求整段行程（包括休息）的平均速率。', r'Find the average speed for the whole trip (including the rest).',
       r'$\dfrac{%s}{%s}$（1M）$=%s%s$（1A）' % (sf(Dt), sf(Tt, 2), sf(Dt / Tt), KHm), r'$\dfrac{%s}{%s}$ (1M) $=%s%s$ (1A)' % (sf(Dt), sf(Tt, 2), sf(Dt / Tt), KHm), '1M+1A'),
     P(2, 3, r'一名學生把三段的平均速率相加再除以 3，得 %s %s。解釋為何這個方法不正確。' % (sf(sum(sp) / 3), KH), r'A student adds the average speeds of the three sections and divides by 3, obtaining %s %s. Explain why this method is incorrect.' % (sf(sum(sp) / 3), KH),
       r'各段所用時間不同，不能把速率直接平均（1）；而且這方法沒有計及休息的時間；平均速率應等於總距離除以總時間（1）', r'The sections take different times, so the speeds cannot simply be averaged (1); the method also ignores the rest time; average speed must be total distance divided by total time (1)', '1+1')],
    **tabs([['段', '距離 / km', '時間 / h'], ['1', sf(legs[0][0], 2), sf(legs[0][1], 2)], ['2', sf(legs[1][0], 2), sf(legs[1][1], 2)], ['3', sf(legs[2][0], 2), sf(legs[2][1], 2)]],
           [['Section', 'Distance / km', 'Time / h'], ['1', sf(legs[0][0], 2), sf(legs[0][1], 2)], ['2', sf(legs[1][0], 2), sf(legs[1][1], 2)], ['3', sf(legs[2][0], 2), sf(legs[2][1], 2)]])))

# SQp3 中：航班時間表
dist3 = 1800
tf = 2 + 20 / 60
Q.append(sq(2,
    r'一班客機在 10:45 由機場甲起飛，在 13:05 於機場乙降落（兩地時間相同）。航線全長 %d km。' % dist3,
    r'An airliner takes off from airport P at 10:45 and lands at airport Q at 13:05 (same local time). The route is %d km long.' % dist3,
    [P(1, 1, r'求飛行時間，以小時表示。', r'Find the flight time in hours.', r'2 小時 20 分鐘 $=%s$ h' % sf(tf), r'2 h 20 min $=%s$ h' % sf(tf), '1A'),
     P(2, 2, r'求客機在這段航程的平均速率。', r'Find the average speed of the airliner for this flight.', r'$\dfrac{%d}{140/60}$（1M）$=%s%s$（1A）' % (dist3, sf(dist3 / tf), KHm), r'$\dfrac{%d}{140/60}$ (1M) $=%s%s$ (1A)' % (dist3, sf(dist3 / tf), KHm), '1M+1A'),
     P(2, 3, r'機長廣播說客機的巡航速率是 850 %s。解釋為何 (b) 的答案比巡航速率小。' % KH, r'The captain announces that the cruising speed is 850 %s. Explain why the answer to (b) is smaller than the cruising speed.' % KH,
       r'起飛後爬升及降落前下降時速率較低（1）；平均速率包括整段時間，所以比巡航時的瞬時速率小（1）', r'The speed is lower while climbing after take-off and descending before landing (1); the average speed covers the whole time, so it is lower than the instantaneous cruising speed (1)', '1+1')]))

# SQp4 中：圓形跑道四分一圈（圖）
r4, t4 = 45, 11
d4 = math.pi * r4 / 2; s4 = math.sqrt(2) * r4
Q.append(sq(2,
    r'圖中所示為一條半徑 %d m 的圓形跑道（俯視圖），圓心為 O。一名跑手用 %d s 由 P 沿逆時針方向跑了四分之一圈到達 Q。' % (r4, t4),
    r'The figure shows the top view of a circular track of radius %d m with centre O. A runner runs a quarter of a lap anticlockwise from P to Q in %d s.' % (r4, t4),
    [P(1, 1, r'求跑手走過的距離。', r'Find the distance travelled by the runner.', r'$\dfrac{2\pi(%d)}{4}=%s$ m' % (r4, sf(d4)), r'$\dfrac{2\pi(%d)}{4}=%s$ m' % (r4, sf(d4)), '1A'),
     P(1, 1, r'求跑手的平均速率。', r'Find the average speed of the runner.', r'$\dfrac{%s}{%d}=%s%s$' % (sf(d4), t4, sf(d4 / t4), MSm), r'$\dfrac{%s}{%d}=%s%s$' % (sf(d4), t4, sf(d4 / t4), MSm), '1A'),
     P(3, 3, r'求跑手的平均速度（大小和方向）。', r'Find the average velocity of the runner (magnitude and direction).',
       r'位移 $=\sqrt{%d^2+%d^2}=%s$ m（1M）；平均速度 $=\dfrac{%s}{%d}=%s%s$（1A）；方向由 P 指向 Q（1A）' % (r4, r4, sf(s4), sf(s4), t4, sf(s4 / t4), MSm), r'Displacement $=\sqrt{%d^2+%d^2}=%s$ m (1M); average velocity $=\dfrac{%s}{%d}=%s%s$ (1A); directed from P to Q (1A)' % (r4, r4, sf(s4), sf(s4), t4, sf(s4 / t4), MSm), '1M+1A+1A')],
    fig=trackpts([(0, 'P'), (90, 'Q')], arc=(0, 90), rlab=('%d m' % r4, 300))))

# SQp5 中：量度單車速率實驗
Lp5, t5 = 50.0, 8.4
v5 = Lp5 / t5
def lamp5(L):
    t = {'zh': ('燈柱 X', '燈柱 Y', '單車徑'), 'en': ('lamp post X', 'lamp post Y', 'cycle track')}[L]
    b = PIC + r'\fill[gray!15] (-0.8,-0.35) rectangle (6.8,0.35); \node[font=\footnotesize] at (6.1,0) {%s};' % t[2]
    for x, lab in ((0, t[0]), (5.0, t[1])):
        b += r'\draw[line width=1.2pt] (%.2f,0.45) -- (%.2f,1.6) -- (%.2f,1.6); \fill (%.2f,1.5) circle (2pt); \node[above] at (%.2f,1.6) {%s};' % (x, x, x + 0.25, x + 0.25, x, lab)
    b += dimh(0, 5.0, -0.75, '50.0 m')
    b += arrow_mid(1.5, 0, 3.5, 0, 'thick')
    return b + END
Q.append(sq(2,
    r'一名學生想量度單車徑上單車的速率。單車徑旁有兩根相距 50.0 m 的燈柱 X 和 Y（見圖），他另有一個秒錶。',
    r'A student wants to measure the speeds of bicycles on a cycle track. Two lamp posts X and Y, 50.0 m apart, stand beside the track (see the figure). He also has a stopwatch.',
    [P(3, 4, r'描述他應如何量度一輛單車的平均速率。', r'Describe how he should measure the average speed of a bicycle.',
       r'站在 X 和 Y 之間的中央附近，看清兩根燈柱（1）；單車前輪經過 X 時啟動秒錶，經過 Y 時停止秒錶，記下時間 $t$（1）；平均速率 $=\dfrac{50.0}{t}$（1）',
       r'Stand near the middle between X and Y so that both posts can be seen (1); start the stopwatch when the front wheel passes X and stop it when it passes Y, recording time $t$ (1); average speed $=\dfrac{50.0}{t}$ (1)', '1+1+1'),
     P(2, 2, r'某單車用了 %s s 由 X 到 Y。求它的平均速率，以 %s 表示。' % (sf(t5, 2), KH), r'A bicycle takes %s s from X to Y. Find its average speed in %s.' % (sf(t5, 2), KH),
       r'$\dfrac{50.0}{%s}=%s%s$（1M）$=%s%s$（1A）' % (sf(t5, 2), sf(v5), MSm, sf(v5 * 3.6), KHm), r'$\dfrac{50.0}{%s}=%s%s$ (1M) $=%s%s$ (1A)' % (sf(t5, 2), sf(v5), MSm, sf(v5 * 3.6), KHm), '1M+1A'),
     P(2, 3, r'他的反應時間會影響量得的時間。提出一個方法減少這個誤差的影響，並解釋。', r'His reaction time affects the measured time. Suggest one way to reduce the effect of this error, and explain.',
       r'把兩根燈柱的距離增加（例如用相距 100 m 的燈柱）（1）；所量時間較長，反應時間造成的誤差所佔的百分比較小（1）', r'Use posts farther apart (e.g. 100 m) (1); the measured time is longer, so the reaction-time error is a smaller percentage of it (1)', '1+1')],
    fig_zh=lamp5('zh'), fig_en=lamp5('en')))

# SQp6 中：單車往返
L6, vo6, vb6 = 9.0, 18, 27
to, tb = L6 / vo6, L6 / vb6
va6 = 2 * L6 / (to + tb)
Q.append(sq(2,
    r'一名單車手沿一條筆直的單車徑由起點騎往 %s km 外的涼亭，逆風時平均速率是 %d %s；然後順風沿原路騎回起點，平均速率是 %d %s。' % (sf(L6, 2), vo6, KH, vb6, KH),
    r'A cyclist rides along a straight cycle track from the start to a pavilion %s km away at an average speed of %d %s against the wind, and then rides back to the start along the same track with the wind at an average speed of %d %s.' % (sf(L6, 2), vo6, KH, vb6, KH),
    [P(2, 2, r'分別求去程和回程所需的時間。', r'Find the time taken for the outward trip and for the return trip.',
       r'去程 $\dfrac{%s}{%d}=%s$ h（1A）；回程 $\dfrac{%s}{%d}=%s$ h（1A）' % (sf(L6, 2), vo6, sf(to, 2), sf(L6, 2), vb6, sf(tb)), r'Out: $\dfrac{%s}{%d}=%s$ h (1A); back: $\dfrac{%s}{%d}=%s$ h (1A)' % (sf(L6, 2), vo6, sf(to, 2), sf(L6, 2), vb6, sf(tb)), '1A+1A'),
     P(2, 2, r'求來回全程的平均速率。', r'Find the average speed for the whole round trip.', r'$\dfrac{18.0}{%s+%s}$（1M）$=%s%s$（1A）' % (sf(to, 2), sf(tb), sf(va6), KHm), r'$\dfrac{18.0}{%s+%s}$ (1M) $=%s%s$ (1A)' % (sf(to, 2), sf(tb), sf(va6), KHm), '1M+1A'),
     P(1, 2, r'解釋為何答案不是 $\dfrac{%d+%d}{2}=%s%s$。' % (vo6, vb6, sf((vo6 + vb6) / 2), KHm), r'Explain why the answer is not $\dfrac{%d+%d}{2}=%s%s$.' % (vo6, vb6, sf((vo6 + vb6) / 2), KHm),
       r'兩段距離相同但時間不同；較慢的去程用了較長時間，平均速率偏向較低的速率。', r'The two trips have equal distances but different times; the slower outward trip takes longer, so the average is closer to the lower speed.', '1'),
     P(1, 1, r'求來回全程的平均速度。', r'Find the average velocity for the whole round trip.', r'0（回到起點）', r'0 (back at the start)', '1A')]))

# SQp7 中：區間測速（圖）
d7, t7 = 4.2, 150
v7 = d7 * 1000 / t7
def cams(L):
    t = {'zh': ('攝影機 1', '攝影機 2', '10:15:20', '10:17:50', '行車方向'), 'en': ('camera 1', 'camera 2', '10:15:20', '10:17:50', 'direction of travel')}[L]
    b = PIC + r'\draw[line width=1pt] (-0.6,0) -- (7.6,0); \draw[line width=1pt] (-0.6,0.9) -- (7.6,0.9); \draw[dashed,gray] (-0.6,0.45) -- (7.6,0.45);'
    for x, lab, tm in ((0.5, t[0], t[2]), (6.5, t[1], t[3])):
        b += r'\draw[thick] (%.2f,0.9) -- (%.2f,1.7); \draw[thick,fill=white] (%.2f,1.6) rectangle (%.2f,1.95);' % (x, x, x - 0.25, x + 0.25)
        b += r'\node[above,font=\footnotesize] at (%.2f,1.95) {%s}; \node[below,font=\footnotesize] at (%.2f,-0.05) {%s};' % (x, lab, x, tm)
    b += dimh(0.5, 6.5, -0.85, '4.2 km')
    b += r'\draw[%s,thick] (2.6,0.22) -- (4.4,0.22) node[right,font=\footnotesize] {%s};' % (AR, t[4])
    return b + END
Q.append(sq(2,
    r'一條筆直的高速公路設有區間平均速度系統：兩部攝影機相距 %s km，分別記錄車輛經過的時刻（見圖）。該路段的速度限制是 100 %s。某汽車經過兩部攝影機的時刻如圖所示。' % (sf(d7, 2), KH),
    r'A straight expressway has an average-speed camera system: two cameras %s km apart record the time each vehicle passes (see the figure). The speed limit on this section is 100 %s. The times at which a car passes the two cameras are shown in the figure.' % (sf(d7, 2), KH),
    [P(1, 1, r'汽車由攝影機 1 駛到攝影機 2 用了多少時間？', r'How long does the car take from camera 1 to camera 2?', r'2 分 30 秒 $=150$ s', r'2 min 30 s $=150$ s', '1A'),
     P(2, 2, r'求汽車在這路段的平均速率，以 %s 表示。' % KH, r'Find the average speed of the car on this section in %s.' % KH,
       r'$\dfrac{4200}{150}=%s%s$（1M）$=%s%s$（1A）' % (sf(v7, 2), MSm, sf(v7 * 3.6, 4), KHm), r'$\dfrac{4200}{150}=%s%s$ (1M) $=%s%s$ (1A)' % (sf(v7, 2), MSm, sf(v7 * 3.6, 4), KHm), '1M+1A'),
     P(2, 3, r'司機說：「我經過兩部攝影機時，車速錶都顯示 95 %s，所以我沒有超速。」解釋這個說法為何不能成立。' % KH, r'The driver says, "My speedometer read 95 %s as I passed both cameras, so I was not speeding." Explain why this claim does not hold.' % KH,
       r'車速錶只顯示經過攝影機那一刻的瞬時速率（1）；平均速率大於 100 %s，表示期間某些時候的速率必定超過 100 %s（1）' % (KH, KH), r'The speedometer only shows the instantaneous speed at the moments of passing the cameras (1); since the average speed exceeds 100 %s, the speed must have been above 100 %s at some time in between (1)' % (KH, KH), '1+1')],
    fig_zh=cams('zh'), fig_en=cams('en')))

# SQp8 難：跑道上「套圈」
va8, vb8 = 6.4, 5.6
t8a = 400 / va8; tl = 400 / (va8 - vb8)
Q.append(sq(3,
    r'甲、乙兩名跑手同時由 400 m 跑道上的起點出發，沿同一方向跑步，速率分別保持在 %s %s 和 %s %s。' % (sf(va8, 2), MS, sf(vb8, 2), MS),
    r'Runners A and B start together from the start line of a 400 m track and run in the same direction at constant speeds of %s %s and %s %s respectively.' % (sf(va8, 2), MS, sf(vb8, 2), MS),
    [P(1, 1, r'甲跑一圈需時多少？', r'How long does A take to run one lap?', r'$\dfrac{400}{%s}=%s$ s' % (sf(va8, 2), sf(t8a)), r'$\dfrac{400}{%s}=%s$ s' % (sf(va8, 2), sf(t8a)), '1A'),
     P(2, 3, r'甲第一次追上乙（比乙多跑一圈）需時多少？', r'How long does it take for A to catch up with B for the first time (one lap ahead)?',
       r'甲每秒多跑 $%s-%s=0.8$ m（1M）；$t=\dfrac{400}{0.8}=%d$ s（1A）' % (sf(va8, 2), sf(vb8, 2), tl), r'A gains $%s-%s=0.8$ m each second (1M); $t=\dfrac{400}{0.8}=%d$ s (1A)' % (sf(va8, 2), sf(vb8, 2), tl), '1M+1A'),
     P(2, 2, r'求那一刻兩人各自跑過的距離。', r'Find the distance each runner has run at that moment.',
       r'甲：$%s\times%d=%d$ m（1A）；乙：$%s\times%d=%d$ m（1A）' % (sf(va8, 2), tl, va8 * tl, sf(vb8, 2), tl, vb8 * tl), r'A: $%s\times%d=%d$ m (1A); B: $%s\times%d=%d$ m (1A)' % (sf(va8, 2), tl, va8 * tl, sf(vb8, 2), tl, vb8 * tl), '1A+1A'),
     P(1, 1, r'那一刻兩人的位移是否相同？', r'Are the displacements of the two runners the same at that moment?', r'相同：兩人在跑道上同一點。', r'Yes: they are at the same point on the track.', '1A')]))

# SQp9 中：半馬拉松分段時間（表）
km = [0, 5, 10, 15, 21.1]
ts = [0, 23 * 60 + 40, 47 * 60 + 50, 73 * 60 + 10, 106 * 60 + 30]
segt = [b - a for a, b in zip(ts[:-1], ts[1:])]
def hms(x):
    h, r_ = divmod(x, 3600); m_, s_ = divmod(r_, 60)
    return ('%d:%02d:%02d' % (h, m_, s_)) if h else ('%d:%02d' % (m_, s_))
Q.append(sq(2,
    r'下表顯示一名跑手在一場 21.1 km 半馬拉松中，經過不同距離標記時計時器的讀數（時:分:秒 或 分:秒）。',
    r'The table shows the timer readings (h:min:s or min:s) when a runner passes different distance markers in a 21.1 km half marathon.',
    [P(2, 2, r'求她在首 5 km 的平均速率，以 %s 表示。' % MS, r'Find her average speed in the first 5 km in %s.' % MS,
       r'23 分 40 秒 $=%d$ s（1M）；$\dfrac{5000}{%d}=%s%s$（1A）' % (ts[1], ts[1], sf(5000 / ts[1]), MSm), r'23 min 40 s $=%d$ s (1M); $\dfrac{5000}{%d}=%s%s$ (1A)' % (ts[1], ts[1], sf(5000 / ts[1]), MSm), '1M+1A'),
     P(1, 2, r'在首三段 5 km 之中，哪一段她跑得最快？', r'Of the first three 5 km sections, in which was she fastest?',
       r'首 5 km：三段用時分別為 %d s、%d s、%d s，首段最短。' % tuple(segt[:3]), r'The first 5 km: the sections take %d s, %d s and %d s, and the first is the shortest.' % tuple(segt[:3]), '1A'),
     P(2, 2, r'求她在全程的平均速率，以 %s 表示。' % KH, r'Find her average speed for the whole race in %s.' % KH,
       r'1:46:30 $=%s$ h（1M）；$\dfrac{21.1}{%s}=%s%s$（1A）' % (sf(ts[4] / 3600, 4), sf(ts[4] / 3600, 4), sf(21.1 / (ts[4] / 3600)), KHm), r'1:46:30 $=%s$ h (1M); $\dfrac{21.1}{%s}=%s%s$ (1A)' % (sf(ts[4] / 3600, 4), sf(ts[4] / 3600, 4), sf(21.1 / (ts[4] / 3600)), KHm), '1M+1A')],
    **tabs([['距離標記 / km'] + [g(k) for k in km], ['計時器讀數'] + ['0'] + [hms(x) for x in ts[1:]]],
           [['Distance marker / km'] + [g(k) for k in km], ['Timer reading'] + ['0'] + [hms(x) for x in ts[1:]]])))

# SQp10 難：航拍機 二維平均速度（圖）
e10, te10, hov, n10, tn10 = 160, 20, 10, 120, 20
T10 = te10 + hov + tn10
m10 = math.hypot(e10, n10); a10 = D(math.atan(e10 / n10))
def dr10(L):
    s_ = 0.018
    return poly([(0, 0), (e10 * s_, 0), (e10 * s_, n10 * s_)], {(0, 0): ('O', 'below left'), (e10 * s_, 0): ('A', 'below right'), (e10 * s_, n10 * s_): ('B', 'above')},
                [(e10 * s_ / 2, 0, '%d m' % e10, 'below'), (e10 * s_, n10 * s_ / 2, '%d m' % n10, 'right')])
Q.append(sq(3,
    r'一部航拍機在同一高度飛行：它用 %d s 由 O 向東飛 %d m 到達 A，在 A 懸停 %d s，再用 %d s 向北飛 %d m 到達 B（見圖，俯視圖）。' % (te10, e10, hov, tn10, n10),
    r'A drone flies at a fixed height: it flies %d m east from O to A in %d s, hovers at A for %d s, and then flies %d m north to B in %d s (see the figure, top view).' % (e10, te10, hov, n10, tn10),
    [P(2, 2, r'求航拍機由 O 至 B 的平均速率。', r'Find the average speed of the drone from O to B.',
       r'$\dfrac{%d+%d}{%d+%d+%d}$（1M）$=%s%s$（1A）' % (e10, n10, te10, hov, tn10, sf((e10 + n10) / T10, 2), MSm), r'$\dfrac{%d+%d}{%d+%d+%d}$ (1M) $=%s%s$ (1A)' % (e10, n10, te10, hov, tn10, sf((e10 + n10) / T10, 2), MSm), '1M+1A'),
     P(3, 3, r'求航拍機由 O 至 B 的平均速度（大小和方向）。', r'Find the average velocity of the drone from O to B (magnitude and direction).',
       r'位移 $=\sqrt{%d^2+%d^2}=%d$ m（1M）；$\dfrac{%d}{%d}=%s%s$（1A）；N%s°E（1A）' % (e10, n10, m10, m10, T10, sf(m10 / T10, 2), MSm, sf(a10)), r'Displacement $=\sqrt{%d^2+%d^2}=%d$ m (1M); $\dfrac{%d}{%d}=%s%s$ (1A); N%s°E (1A)' % (e10, n10, m10, m10, T10, sf(m10 / T10, 2), MSm, sf(a10)), '1M+1A+1A'),
     P(1, 2, r'解釋為何 (a) 的答案比 (b) 中平均速度的大小大。', r'Explain why the answer to (a) is greater than the magnitude of the average velocity in (b).',
       r'時間相同，但走過的距離（%d m）大於位移的大小（%d m），因路徑不是一條直線。' % (e10 + n10, m10), r'The time is the same, but the distance travelled (%d m) is greater than the magnitude of the displacement (%d m) because the path is not a straight line.' % (e10 + n10, m10), '1')],
    fig_zh=dr10('zh'), fig_en=dr10('en')))


# ---------------- speed：S 6 ----------------
Q.append(s(1, 2, 3,
    r'一名學生用 25 分鐘跑了 5.0 km。求她的平均速率，以 %s 表示。' % MS,
    r'A student runs 5.0 km in 25 minutes. Find her average speed in %s.' % MS,
    r'$\dfrac{5000}{25\times60}$（1M）$=%s%s$（1A）' % (sf(5000 / 1500), MSm), r'$\dfrac{5000}{25\times60}$ (1M) $=%s%s$ (1A)' % (sf(5000 / 1500), MSm)))
Q.append(s(1, 2, 3,
    r'一架客機以平均速率 820 %s 飛行了 2.5 h。求它飛過的距離。' % KH,
    r'An airliner flies at an average speed of 820 %s for 2.5 h. Find the distance it flies.' % KH,
    r'$820\times2.5$（1M）$=2050$ km（1A）', r'$820\times2.5$ (1M) $=2050$ km (1A)'))
Q.append(s(2, 3, 4,
    r'一名長者用 12 分鐘沿 400 m 跑道步行了剛好 3 圈。求他的平均速率和平均速度。',
    r'An elderly man walks exactly 3 laps of a 400 m track in 12 minutes. Find his average speed and his average velocity.',
    r'平均速率 $=\dfrac{1200}{720}$（1M）$=%s%s$（1A）；回到起點，平均速度 $=0$（1A）' % (sf(1200 / 720), MSm), r'Average speed $=\dfrac{1200}{720}$ (1M) $=%s%s$ (1A); back at the start, average velocity $=0$ (1A)' % (sf(1200 / 720), MSm)))
Q.append(s(1, 2, 3,
    r'一條郊遊徑全長 12 km。一隊行山人士估計平均速率是 3.2 %s。他們大約需要多少時間走完全程？答案以小時和分鐘表示。' % KH,
    r'A country trail is 12 km long. A hiking group estimates its average speed to be 3.2 %s. About how long will they take to complete the trail? Give the answer in hours and minutes.' % KH,
    r'$t=\dfrac{12}{3.2}=3.75$ h（1M）$=3$ 小時 45 分鐘（1A）', r'$t=\dfrac{12}{3.2}=3.75$ h (1M) $=3$ h 45 min (1A)'))
Q.append(s(1, 2, 3,
    r'一輛巴士在高速公路上以 72 %s 的恆定速率行駛。求巴士在 15 s 內走過的距離。' % KH,
    r'A bus travels at a constant speed of 72 %s on an expressway. Find the distance it travels in 15 s.' % KH,
    r'$72%s=\dfrac{72}{3.6}=20%s$（1M）；$20\times15=300$ m（1A）' % (KHm, MSm), r'$72%s=\dfrac{72}{3.6}=20%s$ (1M); $20\times15=300$ m (1A)' % (KHm, MSm)))
Q.append(s(3, 3, 4,
    r'一名小孩用 10 s 沿一條半徑 20 m 的半圓形小徑，由直徑的一端走到另一端。求他的平均速率和平均速度的大小。',
    r'A child walks along a semicircular path of radius 20 m from one end of the diameter to the other in 10 s. Find his average speed and the magnitude of his average velocity.',
    r'平均速率 $=\dfrac{\pi(20)}{10}=%s%s$（1A）；位移 $=40$ m（1M）；平均速度 $=\dfrac{40}{10}=4.0%s$（1A）' % (sf(math.pi * 2), MSm, MSm), r'Average speed $=\dfrac{\pi(20)}{10}=%s%s$ (1A); displacement $=40$ m (1M); average velocity $=\dfrac{40}{10}=4.0%s$ (1A)' % (sf(math.pi * 2), MSm, MSm)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr, (opts, corr, letter)
    import re
    for q in Q:
        for k in ('zh', 'en', 'why_zh', 'why_en', 'ans_zh', 'ans_en'):
            v = q.get(k, '')
            assert not re.search(r'\d\.\d{5,}', v), (k, v[:80])
        for o in q.get('opts', []) + q.get('opts_zh', []) + q.get('opts_en', []):
            assert not re.search(r'\d\.\d{4,}', o), o
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('dist', 'MC'): 17, ('dist', 'SQ'): 10, ('dist', 'S'): 7, ('vec2d', 'MC'): 17, ('vec2d', 'SQ'): 10, ('vec2d', 'S'): 7,
            ('speed', 'MC'): 16, ('speed', 'SQ'): 10, ('speed', 'S'): 6}
    assert dict(kinds) == want, kinds
    for q in Q:
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], m)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    return Counter(q['diff'] for q in Q), Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_DIFF, _ANS = _selfcheck()
if __name__ == '__main__':
    print(len(Q), 'diff', sorted(_DIFF.items()), 'ans', sorted(_ANS.items()))
